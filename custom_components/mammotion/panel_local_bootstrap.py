"""One-time LAN scan + LAN ticket prefetch for the panel device switcher."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Collection, Mapping
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import DeviceNotBoundError, SDKException

from .config_flow import (
    _detail_network_summary,
    _device_list_online,
    _seed_account_hosts_from_devices,
    async_collect_local_candidates,
    async_mdns_device_hosts,
    fail_reason_means_firmware_unsupported,
    model_support_state,
)
from .const import (
    CONF_LOCAL_CLIENT_IP,
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_REGISTRY,
    CONNECTION_MODE_CLOUD,
    CONNECTION_MODE_LOCAL,
    DOMAIN,
)
from .panel_local_registry import normalize_local_device_registry

_LOGGER = logging.getLogger(__name__)

PANEL_LOCAL_CANDIDATES_KEY = "panel_local_candidates"
PANEL_BOUND_DEVICES_KEY = "panel_bound_devices"
_UNUSABLE_DEVICE_NAME = "mammotion device"
# The detail requests are independent, so they run together; the cap keeps a large
# account from opening dozens of connections at once during setup.
_DETAILS_CONCURRENCY = 5


async def async_list_account_devices_and_hosts(
    sdk: MammotionSDK,
    *,
    required: bool = False,
    devices: list[Any] | None = None,
    model_support: dict[str, bool] | None = None,
    ha_local_reasons: Mapping[str, str] | None = None,
    ha_local_enabled: Mapping[str, int] | None = None,
    connection_mode: str | None = None,
    hass: HomeAssistant | None = None,
    known_device_ids: Collection[str] | None = None,
    skip_device_ids: Collection[str] | None = None,
) -> tuple[list[Any], dict[str, str], dict[str, dict[str, Any]]]:
    """Open API device list + wifiIp map using an already-authenticated SDK session.

    The third value is the details already fetched here, so the panel can show an
    offline reason without calling the detail endpoint again. A mower whose model or
    firmware does not support Local Access gets no detail request: it never shows up
    in the local picker. In local mode the same goes for a mower whose Local Access
    switch is off (no local session can be opened), and in cloud mode for a mower the
    list already marks offline (the row carries the offline state). ``known_device_ids``
    holds the mowers already listed in the panel: their name comes from the account
    list, their online state from its ``online`` flag and their address from mDNS, so
    only a mower that is new to the list is worth a details request.
    ``skip_device_ids`` holds mowers hidden from the panel list (disabled in Home
    Assistant), which need no details request even on a manual refresh.

    Host priority is mDNS over the wifiIp in the details. mDNS is answered on the LAN
    right now; the wifiIp in the details is the last address the mower reported to the
    cloud, which lags behind once it changes networks or goes offline.
    """
    hosts: dict[str, str] = {}
    details_by_id: dict[str, dict[str, Any]] = {}

    def _cancel_mdns_probe(task: asyncio.Future[dict[str, str]] | None) -> None:
        """Stop the probe when nobody is left to await it."""
        if task is not None and not task.done():
            task.cancel()

    # mDNS and the cloud list/details do not depend on each other, so the probe runs
    # while the list is fetched and adds no extra wait. Its result lands after the
    # details and overrides their wifiIp: an address answered on the LAN right now
    # beats one the mower reported to the cloud some time ago.
    mdns_task = asyncio.ensure_future(async_mdns_device_hosts(hass)) if hass else None
    try:
        if devices is None:
            try:
                devices = list(await sdk.discover_devices() or [])
            except Exception:
                _LOGGER.info("Open API device list failed during panel bootstrap", exc_info=True)
                # A manual refresh must not replace the cached list with an empty one.
                if required:
                    raise
                return [], hosts, details_by_id
    except BaseException:
        # The list call raised, or setup was cancelled before anything awaited the probe.
        # Cancel on this path only: a ``finally`` here also runs on the normal path and
        # would kill the probe right after the list call, and awaiting a cancelled task
        # raises CancelledError, which is not an Exception and fails the whole entry setup.
        _cancel_mdns_probe(mdns_task)
        raise
    # Details were fetched one mower after another, which cost a serial cloud round trip
    # per mower on every setup/reload. They are independent requests, so run them
    # together; the semaphore bounds the burst.
    semaphore = asyncio.Semaphore(_DETAILS_CONCURRENCY)

    async def _fetch_details(device: Any) -> None:
        device_id = str(getattr(device, "device_id", "") or "")
        # A mower already in the panel list keeps its name and online state from the
        # account list, and takes LAN addresses from mDNS, so its details would only
        # cost a cloud round trip. Only a mower new to the list needs the lookup.
        if known_device_ids and device_id in known_device_ids:
            return
        # A mower hidden by the panel filters (disabled in Home Assistant) gets no
        # details request either, so a manual refresh only queries the rows it shows.
        if skip_device_ids and device_id in skip_device_ids:
            return
        device_name = str(getattr(device, "device_name", "") or "")
        # Unsupported models skip the details request. With no model result, keep the previous lookup.
        if (
            model_support is not None
            and model_support_state(model_support, device_name) == "no"
        ):
            return
        # A firmware without Local Access is hidden from the local picker too, so its
        # status/host is never shown and the cloud round trip would be wasted.
        reason = str(
            (ha_local_reasons or {}).get(device_name.strip().casefold()) or ""
        )
        if fail_reason_means_firmware_unsupported(reason):
            return
        # local mode: a mower whose HA Local switch is off cannot open a local session,
        # so its details would only buy one line of status text.
        if (
            connection_mode == CONNECTION_MODE_LOCAL
            and ha_local_enabled is not None
            and ha_local_enabled.get(device_name.strip().casefold()) != 1
        ):
            return
        # cloud mode: the list row already carries online/offline, so an offline mower
        # does not need another cloud round trip just for its status.
        if connection_mode == CONNECTION_MODE_CLOUD and not _device_list_online(device):
            return
        async with semaphore:
            try:
                details = await sdk.get_device_details(device.device_id, quiet=True)
            except DeviceNotBoundError:
                # Unbound is not a temporary offline state. Record it on the details so the switch list disables this mower.
                details_by_id[str(device.device_id)] = {"device_unbound": True}
                _LOGGER.info(
                    "Device %s is not bound; local switch will not connect to it",
                    getattr(device, "device_name", None),
                )
                return
            except Exception:
                _LOGGER.debug(
                    "get_device_details failed for id=%s name=%s during panel bootstrap",
                    getattr(device, "device_id", None),
                    getattr(device, "device_name", None),
                    exc_info=True,
                )
                return
        if isinstance(details, dict):
            details_by_id[str(device.device_id)] = details
        summary = _detail_network_summary(details)
        host = summary.get("resolved_lan_host")
        if host:
            hosts[str(device.device_id)] = str(host)

    detail_devices = _seed_account_hosts_from_devices(hosts, devices)
    if detail_devices:
        await asyncio.gather(
            *(_fetch_details(device) for device in detail_devices),
            return_exceptions=True,
        )
    # mDNS lands last and overrides the wifiIp taken from the details.
    if mdns_task is not None:
        # The probe only refines the host. If it was cancelled elsewhere, fall back to
        # the cloud/detail address instead of letting CancelledError abort the bootstrap.
        mdns_hosts = {} if mdns_task.cancelled() else await mdns_task
        for device in devices:
            device_id = str(getattr(device, "device_id", "") or "")
            device_name = str(getattr(device, "device_name", "") or "").strip()
            mdns_host = mdns_hosts.get(device_name.casefold()) if device_name else None
            if device_id and mdns_host:
                hosts[device_id] = mdns_host
        if hosts:
            _LOGGER.debug("mDNS supplied LAN hosts for %d mower(s)", len(hosts))
    return devices, hosts, details_by_id


async def async_prefetch_account_lan_tickets(
    sdk: MammotionSDK,
    account_devices: list[Any],
    account_hosts: dict[str, str],
    candidates: dict[str, dict[str, str | None]],
    *,
    client_ip: str,
    fallback_toward_host: str | None,
    saved_registry: dict[str, dict[str, str]] | None = None,
    ha_local_enabled: dict[str, int] | None = None,
) -> None:
    """Fetch LAN short tickets ahead of time (encrypted disk cache for later WSS).

    Only mowers with Local Access on (``enabled == 1`` in the query saved at selection)
    and a LAN IP of their own. The cloud refuses a ticket for the others ("Invalid
    device information"), so asking only adds a request per mower at every startup.
    Without a saved query (older configs) nothing is prefetched; connecting or switching
    to a mower still fetches its own ticket then.
    """
    host_by_device_id: dict[str, str] = {}
    for item in candidates.values():
        device_id = str(item.get("device_id") or "").strip()
        host = str(item.get("host") or "").strip()
        if device_id and host:
            host_by_device_id[device_id] = host

    ip = client_ip.strip()
    fetched = 0
    for device in account_devices:
        device_name = str(getattr(device, "device_name", "") or "").strip()
        if not device_name or device_name.casefold() == _UNUSABLE_DEVICE_NAME.casefold():
            continue
        if (ha_local_enabled or {}).get(device_name.casefold()) != 1:
            _LOGGER.debug(
                "LAN ticket prefetch skipped for %s: Local Access not enabled", device_name
            )
            continue
        device_id = str(getattr(device, "device_id", "") or "").strip()
        saved_host = (saved_registry or {}).get(device_id, {}).get("host")
        own_host = (
            saved_host
            or account_hosts.get(device_id)
            or host_by_device_id.get(device_id)
        )
        if not own_host:
            _LOGGER.debug("LAN ticket prefetch skipped for %s: no LAN IP", device_name)
            continue
        # fallback_toward_host is kept in the signature for callers; with an own IP
        # required above it is no longer needed to pick the HA-side address.
        toward_host = own_host
        try:
            # Do not mint a new short ticket here. After the mower accepts one,
            # only that ticket can authenticate until the user logs in again.
            await sdk.get_or_fetch_lan_ticket(
                device_name,
                client_ip=ip or None,
                toward_host=str(toward_host) if toward_host else None,
                force_refresh=False,
            )
            fetched += 1
        except SDKException as err:
            _LOGGER.info(
                "LAN ticket prefetch skipped for %s: %s",
                device_name,
                err,
            )
        except Exception:
            _LOGGER.warning(
                "LAN ticket prefetch failed for %s",
                device_name,
                exc_info=True,
            )


def _assign_coordinator_models(
    hass: HomeAssistant,
    entry: ConfigEntry,
    account_devices: list[Any],
) -> None:
    """After the panel bootstrap loads the device list, copy model onto devices already registered."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    coordinator = entry_data.get("coordinator") if isinstance(entry_data, dict) else None
    if coordinator is None:
        return
    from .cutting_height import assign_models_from_account_devices

    updated = assign_models_from_account_devices(
        coordinator.devices.values(), account_devices
    )
    if updated:
        coordinator.async_notify_entities()


def store_panel_local_candidates(
    hass: HomeAssistant,
    entry: ConfigEntry,
    candidates: dict[str, dict[str, str | None]],
) -> None:
    """Persist setup-time LAN candidates (empty dict = scan ran, none found)."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if entry_data is None:
        return
    entry_data[PANEL_LOCAL_CANDIDATES_KEY] = {
        "candidates": candidates,
        "scanned_at": time.time(),
    }


def ensure_panel_local_candidate_cache(
    hass: HomeAssistant, entry: ConfigEntry
) -> None:
    """First run / failed bootstrap: still expose an empty cache (not stale)."""
    if panel_local_candidates_for_entry(hass, entry) is None:
        store_panel_local_candidates(hass, entry, {})
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if entry_data is not None and PANEL_BOUND_DEVICES_KEY not in entry_data:
        entry_data[PANEL_BOUND_DEVICES_KEY] = []


async def async_bootstrap_panel_local_scan(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    account_snapshot: tuple[list[Any], dict[str, str], dict[str, dict[str, Any]]]
    | None = None,
) -> dict[str, dict[str, str | None]]:
    """Scan LAN once at integration setup; store candidates on the entry runtime blob."""
    client_ip = str(entry.data.get(CONF_LOCAL_CLIENT_IP, "") or "").strip()
    fallback_host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST, "") or "").strip() or None
    candidates: dict[str, dict[str, str | None]] = {}
    try:
        from .config_flow import stored_ha_local_query

        # Setup already loaded this list for knife height. Reuse it.
        if account_snapshot is None:
            saved_for_list = stored_ha_local_query(entry.data)
            list_support = None if saved_for_list is None else saved_for_list[2]
            account_devices, account_hosts, device_details = (
                await async_list_account_devices_and_hosts(
                    sdk, model_support=list_support, hass=hass
                )
            )
        else:
            account_devices, account_hosts, device_details = account_snapshot
        _assign_coordinator_models(hass, entry, account_devices)
        from .panel_local_devices import async_refresh_panel_bound_devices_from_account

        # Model support and the switch were queried at selection time. Use that stored result here.
        saved_query = stored_ha_local_query(entry.data)
        if saved_query is None:
            # Older configs have no stored result. An empty map means no unsupported record, so do not call the API again.
            # Local Access stays None (unknown), which blocks nothing.
            ha_local_enabled, ha_local_reasons, model_support = None, {}, {}
        else:
            ha_local_enabled, ha_local_reasons, model_support = saved_query
        await async_refresh_panel_bound_devices_from_account(
            hass,
            entry,
            account_devices,
            account_hosts,
            device_details=device_details,
            ha_local_enabled=ha_local_enabled,
            ha_local_reasons=ha_local_reasons,
            ha_local_model_support=model_support,
        )
        # Unsupported models are not probed on the LAN and do not get a ticket prefetch.
        reachable_devices = [
            device
            for device in account_devices
            if model_support_state(
                model_support if isinstance(model_support, dict) else None,
                str(getattr(device, "device_name", "") or ""),
            )
            != "no"
        ]
        reachable_ids = {
            str(getattr(device, "device_id", "") or "") for device in reachable_devices
        }
        reachable_hosts = {
            device_id: host
            for device_id, host in account_hosts.items()
            if device_id in reachable_ids
        }
        candidates = await async_collect_local_candidates(
            hass,
            account_devices=reachable_devices,
            account_hosts=reachable_hosts,
            client_ip=client_ip or None,
        )
        saved_registry = normalize_local_device_registry(
            entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)
        )
        await async_prefetch_account_lan_tickets(
            sdk,
            reachable_devices,
            reachable_hosts,
            candidates,
            client_ip=client_ip,
            fallback_toward_host=fallback_host,
            saved_registry=saved_registry,
            ha_local_enabled=ha_local_enabled,
        )
    finally:
        store_panel_local_candidates(hass, entry, candidates)
    return candidates


def panel_local_candidates_for_entry(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, dict[str, str | None]] | None:
    """Return the setup-time candidate map, or None if bootstrap did not run."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not entry_data:
        return None
    blob = entry_data.get(PANEL_LOCAL_CANDIDATES_KEY)
    if not isinstance(blob, dict):
        return None
    candidates = blob.get("candidates")
    if not isinstance(candidates, dict):
        return None
    return candidates
