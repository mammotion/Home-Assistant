"""Local live path: mTLS WebSocket to the mower LAN API."""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any

from homeassistant.components.persistent_notification import (
    async_create,
    async_dismiss,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.translation import async_get_translations

from robotmower_sdk import (
    LocalTlsConfig,
    MammotionSDK,
    local_host_from_oauth_payload,
    work_data_from_extracted_dir,
)

from robotmower_sdk.core.exceptions import (
    DeviceNotBoundError,
    DiscoveryError,
    SDKConnectionError,
)
from robotmower_sdk.transport.local.lan_ticket import guess_lan_ipv4
from robotmower_sdk.transport.local.cert_fetch import (
    CertFetchError,
    clear_all_client_tls,
    clear_client_tls,
    fetch_client_cert,
    stored_client_tls,
)
from robotmower_sdk.transport.local.map_upload import read_map_hash_file

from .cloud_work_reports import (
    incorporate_local_work_report,
    load_local_work_report_baseline,
    raw_work_payload_from_dir,
    reset_local_work_report_baseline,
)
from .data_paths import (
    events_dir,
    is_safe_device_component,
    maps_dir,
    task_reports_dir,
    work_tasks_dir,
)
from .const import (
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_CLIENT_IP,
    CONF_LOCAL_DEVICE_REGISTRY,
    CONNECTION_MODE_LOCAL,
    DOMAIN,
    DEFAULT_LOCAL_PORT,
    SSE_SETUP_WAIT_SECONDS,
    connection_mode_from_data,
)
from .local_fleet import has_local_client
from .panel_local_registry import normalize_local_device_registry
from .push_bridge import apply_local_state_to_coordinator
from .utils import with_timeout
from .local_auth_errors import async_auth_failure_message
from .reauth import async_request_reauth

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)


def _local_connect_failed(sdk: MammotionSDK, device_id: str) -> bool:
    """True when the SDK stopped the local link for a non-reachability failure.

    getattr keeps this working with an older installed SDK that lacks the method.
    """
    check = getattr(sdk, "local_connect_failed", None)
    return bool(check(device_id=device_id)) if callable(check) else False


def _mark_local_connect_failed(coordinator, device_id: str) -> None:
    """Show "connection failed" (no auto retry); the panel asks to change the network."""
    coordinator.live_connected = False
    coordinator.live_connect_pending = False
    coordinator.update_local_connection_status(device_id, "failed")
    coordinator.async_notify_entities(device_id)


async def _prompt_local_relogin(hass, coordinator, device_id) -> None:
    """New ticket still failed. Stop showing reconnect and ask the user to sign in."""
    coordinator.live_connected = False
    coordinator.live_connect_pending = False
    coordinator.update_local_connection_status(device_id, "disconnected")
    coordinator.async_notify_entities(device_id)
    await _show_local_auth_notification(hass, coordinator, device_id, "relogin")
    await async_request_reauth(
        hass,
        coordinator.config_entry,
        reason="local_ticket_rejected",
    )


async def _show_local_auth_notification(hass, coordinator, device_id, code):
    _dismiss_local_network_notification(hass, coordinator, device_id)
    async_create(
        hass,
        await async_auth_failure_message(hass, code),
        title="Mammotion",
        notification_id=_local_network_notification_id(coordinator.config_entry.entry_id, device_id),
    )


def _local_network_notification_id(entry_id: str, device_id: str) -> str:
    return f"{DOMAIN}_{entry_id}_local_network_{device_id}"


def _local_network_issue_id(entry_id: str, device_id: str) -> str:
    return f"{entry_id}_local_network_{device_id}"


async def _show_local_network_notification(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
    host: str,
) -> None:
    """Legacy hook: unreachable LAN is normal; status is shown on the panel sensor."""
    _LOGGER.debug(
        "Local mower %s at %s not reachable yet; background retry continues",
        device_id,
        host,
    )


def _dismiss_local_network_notification(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
) -> None:
    async_dismiss(
        hass,
        _local_network_notification_id(coordinator.config_entry.entry_id, device_id),
    )
    ir.async_delete_issue(
        hass,
        DOMAIN,
        _local_network_issue_id(coordinator.config_entry.entry_id, device_id),
    )


# Per-device client certificate cache: <config>/.storage/mammotion/local_certs/<deviceName>/
# .storage is included in HA backups and is not shipped with the integration code, and
# users rarely upload it as a whole, so it is a good place for the private key.
LOCAL_CERT_STORE = ("mammotion", "local_certs")


def local_cert_store(hass: HomeAssistant) -> Path:
    """Per-device client certificate cache under the HA config directory."""
    return Path(hass.config.path(".storage")).joinpath(*LOCAL_CERT_STORE)


async def async_cached_local_tls(
    hass: HomeAssistant, device_name: str | None
) -> LocalTlsConfig | None:
    """This mower's cached certificate, or None. Never contacts the cloud.

    Probes that have no signed-in SDK (LAN admission check, discovery) use this. Without a
    cached certificate they cannot complete TLS, because the mower only accepts its own.
    """
    name = str(device_name or "").strip()
    if not name:
        return None
    return await hass.async_add_executor_job(
        stored_client_tls, local_cert_store(hass), name
    )


async def async_local_tls_config(
    hass: HomeAssistant, sdk: MammotionSDK, device_name: str
) -> LocalTlsConfig:
    """Resolve this mower's client certificate: the cache first, then the cloud.

    One key per mower: each mower uses only its own certificate. Without a cached one (or
    when it is about to expire) it is fetched from the developer service with the signed-in
    account; if that fails the local connection stays unavailable instead of falling back
    to the shared client-cert.pem / client-key.pem, so the shared private key is no longer used.
    """
    cached = await async_cached_local_tls(hass, device_name)
    if cached is not None:
        return cached
    token = getattr(getattr(sdk, "auth_manager", None), "access_token", None)
    if not token or sdk.session is None:
        raise ConfigEntryNotReady(
            "Local WSS needs a client certificate for this mower; sign in to "
            "Mammotion so it can be fetched"
        )
    try:
        tls = await fetch_client_cert(
            sdk.session,
            base_url=sdk.oauth_api_url,
            access_token=token,
            device_name=device_name,
            base_dir=local_cert_store(hass),
        )
    except CertFetchError as err:
        raise ConfigEntryNotReady(
            f"Local WSS client certificate could not be fetched: {err}"
        ) from err
    _LOGGER.info("Fetched local client certificate for %s", device_name)
    return tls


async def async_drop_local_cert(hass: HomeAssistant, device_name: str | None) -> None:
    """Forget this mower's cached certificate; the next connect fetches a new one.

    Called when the mower refused the TLS handshake: the cloud may have re-issued or
    revoked the certificate (e.g. Local Access was switched off and on), and the cache
    would otherwise keep presenting the old one until it nears expiry.
    """
    name = str(device_name or "").strip()
    if not name:
        return
    await hass.async_add_executor_job(clear_client_tls, local_cert_store(hass), name)
    _LOGGER.info("Dropped cached local client certificate for %s", name)


async def async_clear_local_certs(hass: HomeAssistant) -> None:
    """Forget every cached certificate (new account login, last entry removed)."""
    await hass.async_add_executor_job(clear_all_client_tls, local_cert_store(hass))


def local_cert_rejected(sdk: MammotionSDK, device_id: str) -> bool:
    """True when the link failed at TLS / WebSocket upgrade, not at ticket auth.

    The mower checks the client certificate during the handshake, so a refused cached
    certificate shows up as a connect failure with no device auth code. A ticket or
    subnet refusal carries an auth code and is not a certificate problem.
    """
    if not _local_connect_failed(sdk, device_id):
        return False
    if isinstance(sdk.local_api_auth_error(device_id=device_id), str):
        return False
    # Connect failures without an auth code also include a refused LAN ticket, a refused
    # WebSocket upgrade (the IP is not a mower) and other errors before auth. None of
    # those is about the certificate, so dropping it there only forced a needless cloud
    # re-fetch. Only a TLS failure (the SDK keeps the exception chain in the failure
    # text, e.g. "ClientOSError ... caused by SSLError ...") points at the certificate.
    failure = str(sdk.local_api_wait_failure(device_id=device_id) or "")
    return "SSL" in failure


# Entry data a panel switch writes, and so the only keys a failed switch puts back.
_PANEL_SWITCH_KEYS = (
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_CLIENT_IP,
    CONF_LOCAL_DEVICE_REGISTRY,
)


async def async_switch_panel_local_device(
    hass: HomeAssistant,
    entry: ConfigEntry,
    selected: dict[str, str | None],
    *,
    client_ip: str,
) -> dict[str, str]:
    """Panel device picker: update config, tear down old WSS, connect to the new mower."""
    new_id = str(selected["device_id"])
    new_name = str(selected["device_name"])
    new_host = str(selected["host"])
    update_data = {
        **entry.data,
        CONF_LOCAL_DEVICE_ID: new_id,
        CONF_LOCAL_DEVICE_NAME: new_name,
        CONF_LOCAL_DEVICE_HOST: new_host,
        CONF_LOCAL_CLIENT_IP: client_ip,
    }
    registry_patch = selected.get(CONF_LOCAL_DEVICE_REGISTRY)
    if isinstance(registry_patch, dict) and registry_patch:
        from .panel_local_registry import normalize_local_device_registry

        merged = {
            **normalize_local_device_registry(entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)),
            **normalize_local_device_registry(registry_patch),
        }
        update_data[CONF_LOCAL_DEVICE_REGISTRY] = merged
    title = (
        "Mammotion Local"
        if connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL
        else entry.title or "Mammotion Cloud"
    )

    if connection_mode_from_data(entry.data) != CONNECTION_MODE_LOCAL:
        hass.config_entries.async_update_entry(entry, title=title, data=update_data)
        await hass.config_entries.async_reload(entry.entry_id)
        return {"device_id": new_id, "device_name": new_name}

    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not entry_data:
        hass.config_entries.async_update_entry(entry, title=title, data=update_data)
        await hass.config_entries.async_reload(entry.entry_id)
        return {"device_id": new_id, "device_name": new_name}

    sdk: MammotionSDK = entry_data["sdk"]
    coordinator: MammotionDataUpdateCoordinator = entry_data["coordinator"]

    # Kept so a failed switch can put the entry (focus mower, its host, saved IPs) back.
    previous_title = entry.title
    previous_selection = {
        key: entry.data[key] for key in _PANEL_SWITCH_KEYS if key in entry.data
    }

    # Local mode keeps a session per mower. Switching only changes the mower the panel
    # shows; the other mowers stay connected. Only the chosen mower is (re)connected,
    # when it has no session yet, its address changed, or its link is down.
    _LOGGER.info(
        "Panel focus local mower old_id=%s new_id=%s new_name=%s new_host=%s",
        entry.data.get(CONF_LOCAL_DEVICE_ID),
        new_id,
        new_name,
        new_host,
    )
    hass.config_entries.async_update_entry(entry, title=title, data=update_data)

    existing = coordinator.devices.get(new_id)
    status = (coordinator.get_device_store(new_id) or {}).get("local_connection_status")
    if (
        existing is not None
        and str(getattr(existing, "local_host", "") or "") == new_host
        and status in ("connected", "connecting", "reconnecting")
    ):
        coordinator.async_update_listeners()
        return {"device_id": new_id, "device_name": new_name}

    from .local_fleet import _stop_local_device

    added = existing is None
    old_host = "" if added else str(getattr(existing, "local_host", "") or "")
    try:
        if added:
            device_info = sdk.register_local_device(new_id, new_name, new_host)
            reset_local_work_report_baseline([new_id])
            await coordinator.async_add_discovered_device(device_info)
        else:
            await _stop_local_device(sdk, new_id)
            existing.local_host = new_host

        await async_start_local_websockets_safe(
            hass, sdk, coordinator, context="panel_switch", device_ids=[new_id]
        )
        if added:
            await asyncio.gather(
                coordinator._oauth_update_device_plans(new_id),
                load_local_work_report_baseline(hass, sdk, coordinator, [new_id]),
                return_exceptions=True,
            )
        coordinator.async_update_listeners()
        status = (coordinator.get_device_store(new_id) or {}).get("local_connection_status")
        if status == "failed":
            # The mower refused this HA (ticket, TLS). The panel shows the error; the
            # mower keeps its device and its "connection failed" state.
            raise RuntimeError("Local WebSocket reconnect failed after device switch")
        if has_local_client(sdk, new_id) and sdk.local_session_held(device_id=new_id):
            # The mower still pushed ticket_invalid enable=0: Local Access is off, so the
            # session stopped instead of retrying. Raise so the dialog shows the reason and
            # the previous focus is restored; the row is blocked again by the live flag.
            raise RuntimeError("local_access_disabled")
    except Exception:
        # The entry was saved before connecting. Without this the panel would stay on a
        # mower (or an IP) that never connected, and the previous working choice is lost.
        await _async_rollback_panel_switch(
            hass,
            entry,
            sdk,
            coordinator,
            previous_title=previous_title,
            previous_selection=previous_selection,
            device_id=new_id,
            old_host=old_host,
            new_host=new_host,
        )
        raise
    _LOGGER.info("Local mower focus complete device_id=%s host=%s", new_id, new_host)
    return {"device_id": new_id, "device_name": new_name}


async def _async_rollback_panel_switch(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    *,
    previous_title: str,
    previous_selection: dict[str, Any],
    device_id: str,
    old_host: str,
    new_host: str,
) -> None:
    """Undo a failed panel switch: restore the saved selection and the mower's old address.

    Only the keys the switch wrote go back. Connecting can refresh the OAuth token, and
    writing the whole old data back would replace it with a refresh token already used.

    A mower added by the switch keeps its device and its "connection failed" state (Local
    mode lists every mower); only the panel focus goes back. A mower that was moved to a
    new IP is reconnected at its old IP, since the switch had stopped that session.
    """
    _LOGGER.warning(
        "Panel switch to %s failed; restoring the previous mower selection", device_id
    )
    hass.config_entries.async_update_entry(
        entry,
        title=previous_title,
        data={
            **{
                key: value
                for key, value in entry.data.items()
                if key not in _PANEL_SWITCH_KEYS
            },
            **previous_selection,
        },
    )
    device = coordinator.devices.get(device_id)
    if device is not None and old_host and old_host != new_host:
        from .local_fleet import _stop_local_device

        try:
            await _stop_local_device(sdk, device_id)
            device.local_host = old_host
            await async_start_local_websockets_safe(
                hass, sdk, coordinator, context="panel_switch_rollback", device_ids=[device_id]
            )
        except Exception:
            # Best effort: the entry is already restored; the next reload reconnects.
            _LOGGER.warning(
                "Could not reconnect %s at its previous address", device_id, exc_info=True
            )
    coordinator.async_update_listeners()


async def start_local_websockets(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    device_ids: list[str] | None = None,
) -> None:
    """Open wss://host:7681/ with mamotion_ha; prefer cloud LAN short ticket when OAuth AT is present."""
    device_hosts: dict[str, str] = {}
    skipped_unbound = False
    registry = normalize_local_device_registry(
        coordinator.config_entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)
    )
    for device_id, device in coordinator.devices.items():
        if device_ids is not None and device_id not in device_ids:
            continue
        if coordinator.is_device_unbound(device_id):
            # 50501 means the account no longer owns this mower. Do not open WSS.
            skipped_unbound = True
            _LOGGER.info("Skip local WebSocket for unbound device %s", device_id)
            continue
        # The host each mower was registered with (setup list, or the switch dialog's IP),
        # then the saved per-mower address. Only without either is the cloud asked.
        known_host = str(
            getattr(device, "local_host", None)
            or (registry.get(device_id) or {}).get("host")
            or ""
        ).strip()
        if known_host:
            device_hosts[device_id] = known_host
            continue
        try:
            details = await sdk.get_device_details(device_id, quiet=True) or {}
        except DeviceNotBoundError:
            skipped_unbound = True
            _LOGGER.info("Skip local WebSocket for unbound device %s", device_id)
            continue
        except DiscoveryError as err:
            _LOGGER.warning(
                "Open API device details skipped for %s (%s); using local host fallback",
                device_id,
                err,
            )
            details = {}
        host = local_host_from_oauth_payload(details) or getattr(
            device, "local_host", None
        )
        if host:
            device_hosts[device_id] = host

    if not device_hosts:
        targeted = [
            device_id
            for device_id in coordinator.devices
            if device_ids is None or device_id in device_ids
        ]
        # No mower to connect (none has Local Access on yet) is a valid Local mode:
        # the panel lists the mowers and why each one is not connectable.
        if skipped_unbound or not targeted:
            return
        raise ConfigEntryNotReady(
            "No local device IP configured. Enter the mower IP in integration options "
            "(or ensure a reachable wifiIp/host was selected)."
        )

    # One HA LAN IP for ticket ``ip``; prefer an explicit host-visible address
    # when HA runs behind a Docker bridge.
    first_host = next(iter(device_hosts.values()), None)
    def _resolve_client_ip() -> str:
        override = str(
            coordinator.config_entry.data.get(CONF_LOCAL_CLIENT_IP, "")
        ).strip()
        return override or guess_lan_ipv4(first_host)

    client_ip = await hass.async_add_executor_job(_resolve_client_ip)
    if client_ip:
        _LOGGER.debug("LAN ticket client_ip (HA LAN)=%s toward=%s", client_ip, first_host)
    else:
        _LOGGER.warning(
            "Could not determine HA LAN IPv4 for lan-ticket; sending empty ip"
        )

    async def _start_one(device_id: str, host: str) -> bool:
        """Open one mower's session. Returns True once it is authenticated."""
        # Security: device_id becomes a folder under mammotion_data (reports / plans / maps)
        # that is extracted into and pruned below. A path-like id from the cloud list or a
        # stored entry (e.g. "/config/.storage") would make that cleanup delete HA config.
        # Skip only that device; real ids are plain names and never hit this.
        if not is_safe_device_component(device_id):
            _LOGGER.error(
                "Skipping local connection for device id %r: not a valid folder name",
                device_id,
            )
            return False

        async def _sink(message, *, _device_id=device_id):
            await apply_local_state_to_coordinator(
                coordinator, _device_id, message.sdk_state
            )

        def _cert_name(target_id: str) -> str:
            # Each mower signs in with its own name, so the certificate cache key is the
            # device name, never the device id.
            device = coordinator.devices.get(target_id)
            return str(getattr(device, "device_name", None) or target_id).strip()

        async def _refresh_local_cert(refetch, *, _device_id=device_id):
            """Drop this mower's cached certificate; fetch a new one when asked.

            The SDK calls this after a refused TLS handshake (``refetch``) or when the
            mower pushed enable=0 (drop only). Returning None makes the SDK stop the
            loop instead of retrying with a certificate it no longer has.
            """
            name = _cert_name(_device_id)
            await async_drop_local_cert(hass, name)
            if not refetch:
                return None
            try:
                return await async_local_tls_config(hass, sdk, name)
            except Exception as err:  # noqa: BLE001 - the connect stops and reports it
                _LOGGER.warning(
                    "Could not fetch a new local client certificate for %s: %s",
                    name,
                    err,
                )
                return None

        async def _on_connection_state(connected: bool, *, _device_id=device_id):
            if connected:
                coordinator.mark_local_session_connected(_device_id)
                _dismiss_local_network_notification(hass, coordinator, _device_id)
            elif not has_local_client(sdk, _device_id):
                # The session was closed. The SDK would answer for another mower below.
                coordinator.update_local_connection_status(_device_id, "disconnected")
                return
            elif sdk.local_session_held(device_id=_device_id):
                # Local control is off and the ticket was dropped. Do not show this as reconnecting.
                coordinator.live_connected = False
                coordinator.live_connect_pending = False
                # The mower pushed enable=0: record it so the switch dialog shows
                # "Local Access Disabled" instead of a plain LAN failure.
                coordinator.set_local_access_disabled(_device_id, True)
                coordinator.update_local_connection_status(_device_id, "disconnected")
                # The mower pushed enable=0, i.e. it revoked this Home Assistant's Local
                # Access, and the certificate was issued for that access. Keeping the cached
                # copy makes the next attempt present the same refused fingerprint, so drop
                # it next to the ticket the SDK already discarded.
                await async_drop_local_cert(hass, _cert_name(_device_id))
            elif sdk.local_login_required(device_id=_device_id):
                await _prompt_local_relogin(hass, coordinator, _device_id)
            elif _local_connect_failed(sdk, _device_id):
                # Not an IP/port problem: the SDK stopped retrying on purpose.
                _mark_local_connect_failed(coordinator, _device_id)
                if local_cert_rejected(sdk, _device_id):
                    # The handshake itself was refused (TLS alert, no auth code), which is
                    # what a re-issued or revoked certificate looks like. Drop the cached one
                    # so the next attempt fetches a fresh certificate instead of looping.
                    await async_drop_local_cert(hass, _cert_name(_device_id))
            else:
                coordinator.mark_local_reconnecting()
                # Link dropped but the SDK listen loop is retrying; show reconnecting, not disconnected.
                coordinator.update_local_connection_status(_device_id, "reconnecting")
            if not sdk.local_login_required(device_id=_device_id):
                auth_code = sdk.local_api_auth_error(device_id=_device_id)
                if isinstance(auth_code, str):
                    await _show_local_auth_notification(hass, coordinator, _device_id, auth_code)

        report_dir = task_reports_dir(hass) / device_id
        work_task_dir = work_tasks_dir(hass) / device_id
        map_dir = maps_dir(hass) / device_id
        map_hashes = await hass.async_add_executor_job(
            read_map_hash_file, map_dir / "map_hash.json"
        )

        async def _on_report(record, *, _device_id=device_id):
            extracted_dir = record.get("extracted_dir") if isinstance(record, dict) else None
            if extracted_dir:
                detail = await hass.async_add_executor_job(
                    work_data_from_extracted_dir,
                    Path(extracted_dir),
                    hass.config.time_zone,
                )
                if detail:
                    record = {**record, "work_data": detail}
            coordinator.record_task_report(_device_id, record)
            coordinator.async_notify_entities(_device_id)
            if extracted_dir:
                raw_payload = await hass.async_add_executor_job(
                    raw_work_payload_from_dir, Path(extracted_dir)
                )
                if isinstance(raw_payload, dict):
                    await incorporate_local_work_report(
                        hass, coordinator, _device_id, raw_payload
                    )

        async def _on_work_task(record, *, _device_id=device_id):
            coordinator.record_work_tasks(_device_id, record)

        async def _on_map(record, *, _device_id=device_id):
            coordinator.record_map_file(_device_id, record)

        async def _on_map_hash(payload, *, _device_id=device_id):
            coordinator.record_map_hash(_device_id, payload.get("kinds") or {})

        async def _on_map_progress(payload, *, _device_id=device_id):
            coordinator.record_map_upload(_device_id, payload)

        async def _on_map_error(payload, *, _device_id=device_id):
            coordinator.record_map_upload(_device_id, payload)

        coordinator.update_local_connection_status(device_id, "connecting")
        device = coordinator.devices.get(device_id)
        # Each mower signs in with its own name (ticket deviceName and certificate).
        device_name = str(getattr(device, "device_name", None) or device_id).strip()
        # One key per mower: each mower has its own client certificate, resolved per device.
        tls = await async_local_tls_config(hass, sdk, str(device_name))
        ssl_context = await hass.async_add_executor_job(tls.ssl_context)
        await with_timeout(
            sdk.start_local_api(
                host,
                port=DEFAULT_LOCAL_PORT,
                device_id=device_id,
                device_name=str(device_name),
                client_ip=client_ip,
                sink=_sink,
                tls=tls,
                ssl_context=ssl_context,
                task_report_dir=str(report_dir),
                on_task_report=_on_report,
                work_task_dir=str(work_task_dir),
                on_work_task=_on_work_task,
                map_dir=str(map_dir),
                on_map=_on_map,
                on_map_hash=_on_map_hash,
                on_map_progress=_on_map_progress,
                on_map_error=_on_map_error,
                map_hashes=map_hashes,
                on_connection_state=_on_connection_state,
                refresh_client_cert=_refresh_local_cert,
            ),
            20.0,
            f"local WebSocket start ({device_id})",
            _LOGGER,
        )
        product_key = sdk.local_api_product_key(device_id=device_id)
        if product_key and product_key != "Unknown" and device is not None:
            device.product_key = product_key
            coordinator.async_notify_entities(device_id)
        await hass.async_add_executor_job(
            coordinator.load_task_reports_from_dir, device_id, report_dir
        )
        await hass.async_add_executor_job(
            coordinator.load_work_tasks_from_dir, device_id, work_task_dir
        )
        await hass.async_add_executor_job(
            coordinator.load_maps_from_dir, device_id, map_dir
        )
        event_path = events_dir(hass) / f"{device_id}.json"
        if await hass.async_add_executor_job(
            coordinator.load_event_codes, device_id, event_path
        ):
            coordinator.async_notify_entities(device_id)

        connected = await with_timeout(
            sdk.wait_for_local_api_connected(
                timeout=SSE_SETUP_WAIT_SECONDS, device_id=device_id
            ),
            SSE_SETUP_WAIT_SECONDS + 1.0,
            f"local WebSocket connection ({device_id})",
            _LOGGER,
        )
        if not has_local_client(sdk, device_id):
            # Closed while waiting (unbound, removed); ``connected`` is another mower's answer.
            coordinator.update_local_connection_status(device_id, "disconnected")
            return False
        if connected:
            coordinator.mark_local_session_connected(device_id)
            coordinator.async_notify_entities(device_id)
            _dismiss_local_network_notification(hass, coordinator, device_id)
            return True
        if sdk.local_login_required(device_id=device_id):
            detail = sdk.local_api_wait_failure(device_id=device_id) or "sign in again"
            _LOGGER.info(
                "Local mower %s connection failed (%s); sign in again",
                device_id,
                detail,
            )
            await _prompt_local_relogin(hass, coordinator, device_id)
        elif _local_connect_failed(sdk, device_id):
            _LOGGER.info(
                "Local mower %s connection failed (%s); not retrying, change the network in the switch dialog",
                device_id,
                sdk.local_api_wait_failure(device_id=device_id),
            )
            if local_cert_rejected(sdk, device_id):
                # The handshake was refused: the cached certificate may have been re-issued
                # or revoked. Drop it so the next connect (switch dialog, reload) fetches anew.
                await async_drop_local_cert(hass, str(device_name))
            _mark_local_connect_failed(coordinator, device_id)
            auth_code = sdk.local_api_auth_error(device_id=device_id)
            if isinstance(auth_code, str):
                await _show_local_auth_notification(hass, coordinator, device_id, auth_code)
        else:
            # Only this mower is pending; other mowers' sessions are left alone.
            coordinator.update_local_connection_status(device_id, "disconnected")
            coordinator.async_notify_entities(device_id)
            detail = sdk.local_api_wait_failure(device_id=device_id) or (
                f"timed out waiting for wss://{host}:{DEFAULT_LOCAL_PORT}/"
            )
            _LOGGER.info(
                "Local mower %s not connected yet (%s); background retry continues",
                device_id,
                detail,
            )
            auth_code = sdk.local_api_auth_error(device_id=device_id)
            if isinstance(auth_code, str):
                await _show_local_auth_notification(hass, coordinator, device_id, auth_code)
            _schedule_local_connect_watch(hass, sdk, coordinator, device_id)
        return False

    async def _start_isolated(device_id: str, host: str) -> bool:
        # One mower failing (ticket refused, timeout, TLS) must not stop the others.
        try:
            return await _start_one(device_id, host)
        except SDKConnectionError as err:
            # The cloud could not be reached (e.g. for the LAN ticket): a network condition.
            _LOGGER.warning("Local WebSocket start error for %s: %s", device_id, err)
            coordinator.update_local_connection_status(device_id, "disconnected")
            _schedule_local_connect_watch(hass, sdk, coordinator, device_id)
        except Exception as err:  # noqa: BLE001 - isolate each mower
            _LOGGER.warning(
                "Local WebSocket start error for %s: %s", device_id, err, exc_info=True
            )
            # e.g. the cloud refused the LAN ticket. Nothing retries this on its own,
            # so show "connection failed" instead of a disconnected state that never moves.
            _mark_local_connect_failed(coordinator, device_id)
        return False

    # Mowers connect in parallel: each one may wait up to the setup timeout.
    results = await asyncio.gather(
        *(_start_isolated(device_id, host) for device_id, host in device_hosts.items())
    )
    started = sum(1 for ok in results if ok)
    if started == 0:
        _LOGGER.info(
            "Local WebSocket pending after setup; integration loaded with background retry"
        )


def _local_ws_setup_notification_id(entry_id: str) -> str:
    return f"{DOMAIN}_{entry_id}_local_ws_setup"


def _dismiss_local_ws_setup_failure_notification(
    hass: HomeAssistant, entry_id: str
) -> None:
    async_dismiss(hass, _local_ws_setup_notification_id(entry_id))


async def _show_local_ws_setup_failure_notification(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    detail: str,
) -> None:
    """Persistent notice when local WSS cannot start (TLS, ticket, timeout, etc.)."""
    entry_id = coordinator.config_entry.entry_id
    translations = await async_get_translations(
        hass,
        hass.config.language,
        "common",
        integrations=[DOMAIN],
    )
    title = translations.get(
        f"component.{DOMAIN}.common.notification_local_ws_setup_failed_title",
        "Mammotion local connection",
    )
    message_template = translations.get(
        f"component.{DOMAIN}.common.notification_local_ws_setup_failed_message",
        (
            "Could not open a local WebSocket to the mower ({detail}). "
            "The integration stays loaded and will keep retrying in the background."
        ),
    )
    async_create(
        hass,
        message_template.format(detail=detail),
        title=title,
        notification_id=_local_ws_setup_notification_id(entry_id),
    )


async def async_require_local_websockets_at_setup(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
) -> None:
    """Manual IP setup: fail config entry load unless authenticated local WSS connects."""
    entry = coordinator.config_entry
    device_id = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
    host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST) or "")
    # A successful details call inside start must not start a second WebSocket.
    coordinator.local_connect_in_progress = True
    try:
        await start_local_websockets(hass, sdk, coordinator)
    except ConfigEntryNotReady:
        raise
    except Exception as err:
        raise ConfigEntryNotReady(
            f"Cannot connect to the mower at {host}. "
            "Verify it is bound to your Mammotion account and reachable on the LAN."
        ) from err
    finally:
        coordinator.local_connect_in_progress = False
    if not device_id:
        raise ConfigEntryNotReady("Manual local setup is missing device_id")
    connected = await sdk.wait_for_local_api_connected(
        timeout=SSE_SETUP_WAIT_SECONDS,
        device_id=device_id,
    )
    if connected:
        _dismiss_local_ws_setup_failure_notification(hass, entry.entry_id)
        return
    auth_code = sdk.local_api_auth_error(device_id=device_id)
    if isinstance(auth_code, str):
        message = await async_auth_failure_message(hass, auth_code)
        raise ConfigEntryNotReady(message)
    detail = sdk.local_api_wait_failure(device_id=device_id) or (
        f"timed out waiting for wss://{host}:{DEFAULT_LOCAL_PORT}/"
    )
    raise ConfigEntryNotReady(
        f"Cannot connect to the mower at {host} ({detail}). "
        "The device may be unbound, blocked, or on another network."
    )


async def async_start_local_websockets_safe(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    *,
    context: str = "setup",
    device_ids: list[str] | None = None,
) -> bool:
    """Start local WSS without failing config entry setup or panel API handlers.

    ``device_ids`` limits the start to those mowers (a mower added or reconnected
    from the panel); the other mowers' sessions are not touched.
    """
    entry_id = coordinator.config_entry.entry_id
    targets = [
        device_id
        for device_id in (device_ids if device_ids is not None else list(coordinator.devices))
        if device_id in coordinator.devices
    ]
    for device_id in list(targets):
        if coordinator.is_device_unbound(device_id):
            coordinator.update_local_connection_status(device_id, "disconnected")
            coordinator.async_notify_entities(device_id)
            targets.remove(device_id)
    if not targets:
        return False

    def _mark_all(status: str) -> None:
        for device_id in targets:
            coordinator.update_local_connection_status(device_id, status)
            coordinator.async_notify_entities(device_id)

    coordinator.local_connect_in_progress = True
    try:
        # Each mower's own failure is handled inside; what reaches here is setup-wide.
        await start_local_websockets(hass, sdk, coordinator, device_ids=targets)
        _dismiss_local_ws_setup_failure_notification(hass, entry_id)
        return True
    except ConfigEntryNotReady as err:
        _LOGGER.info(
            "Local WebSocket not ready (%s): %s; will retry in background",
            context,
            err,
        )
        _mark_all("disconnected")
        return False
    except SDKConnectionError as err:
        # The cloud could not be reached (e.g. for the LAN ticket): a network condition.
        _LOGGER.warning("Local WebSocket start error (%s): %s", context, err)
        _mark_all("disconnected")
        return False
    except Exception as err:
        _LOGGER.warning(
            "Local WebSocket start error (%s): %s",
            context,
            err,
            exc_info=True,
        )
        # Nothing retries this on its own, so show "connection failed" instead of a
        # disconnected state that never moves.
        for device_id in targets:
            _mark_local_connect_failed(coordinator, device_id)
        return False
    finally:
        coordinator.local_connect_in_progress = False


async def _watch_local_api_connected(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
) -> None:
    """Mark live once the reconnecting local session authenticates."""
    last_auth_code = None
    while has_local_client(sdk, device_id):
        if sdk.local_login_required(device_id=device_id):
            return
        if _local_connect_failed(sdk, device_id) or sdk.local_session_held(device_id=device_id):
            return
        running = getattr(sdk, "local_api_running", None)
        if callable(running) and not running(device_id=device_id):
            # The listen loop ended; waiting would return at once and spin this loop.
            return
        connected = await sdk.wait_for_local_api_connected(
            timeout=30.0, device_id=device_id
        )
        if not has_local_client(sdk, device_id):
            return
        auth_code = sdk.local_api_auth_error(device_id=device_id)
        if not connected and isinstance(auth_code, str) and auth_code != last_auth_code:
            await _show_local_auth_notification(hass, coordinator, device_id, auth_code)
            last_auth_code = auth_code
        if connected:
            coordinator.mark_local_session_connected(device_id)
            coordinator.async_notify_entities(device_id)
            _dismiss_local_network_notification(hass, coordinator, device_id)
            _LOGGER.debug("Local WebSocket connected for %s", device_id)
            return


def _schedule_local_connect_watch(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
) -> None:
    entry = coordinator.config_entry
    name = f"{DOMAIN}_{entry.entry_id}_local_ws_{device_id}"
    entry.async_create_background_task(
        hass,
        _watch_local_api_connected(hass, sdk, coordinator, device_id),
        name,
    )
