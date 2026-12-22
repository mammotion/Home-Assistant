"""Panel device picker: bound mowers cached at setup; probe only on switch."""

from __future__ import annotations

import asyncio
import ipaddress
import logging
import socket
import threading
from typing import Any, Mapping

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .config_flow import (
    _device_ha_local_blocked,
    _device_list_online,
    async_local_api_admits,
    async_local_api_reachable,
    model_support_state,
    fail_reason_means_firmware_unsupported,
)
from .const import (
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_DEVICE_REGISTRY,
    CONNECTION_MODE_LOCAL,
    DEFAULT_LOCAL_PORT,
    DOMAIN,
    LEGACY_DOMAIN,
    connection_mode_from_data,
    ha_device_identifiers,
)
from .local_fleet import local_unavailable_reason
from .panel_local_bootstrap import (
    PANEL_BOUND_DEVICES_KEY,
    async_list_account_devices_and_hosts,
)

_LOGGER = logging.getLogger(__name__)
from .panel_local_registry import (
    normalize_local_device_registry,
    persist_local_device_registry,
)
from .utils import normalize_nickname_display

# Panel switch dialog: short TCP connect probe (LAN); unreachable hosts must not block UI for 2s each.
PANEL_TCP_PROBE_TIMEOUT_SEC = 1.0

# device_id -> name_by_user. Local mode removes the HA device on switch, so the
# rename has to be copied out before that or the list falls back to the nickname.
HA_DEVICE_NAMES = "ha_device_names"


# Set by the account refresh: whether the Local Access answer is from this refresh.
LOCAL_QUERY_FRESH_KEY = "panel_local_query_fresh"


def remembered_ha_device_names(entry: ConfigEntry) -> dict[str, str]:
    """Home Assistant renames saved on the config entry, keyed by mower id."""
    raw = entry.data.get(HA_DEVICE_NAMES)
    if not isinstance(raw, dict):
        return {}
    names: dict[str, str] = {}
    for device_id, name in raw.items():
        did = str(device_id or "").strip()
        text = str(name or "").strip()
        if did and text:
            names[did] = text
    return names


def snapshot_ha_device_names(
    hass: HomeAssistant,
    entry: ConfigEntry,
    device_ids: list[str],
) -> dict[str, str]:
    """Copy ``name_by_user`` for mowers that are about to leave the device registry.

    Does not write the config entry. A mower that is still registered with no
    custom name is dropped, so clearing the rename in Home Assistant sticks.
    A mower already removed is left as last saved.
    """
    names = remembered_ha_device_names(entry)
    dev_reg = dr.async_get(hass)
    for device_id in device_ids:
        did = str(device_id or "").strip()
        if not did:
            continue
        ha_device = dev_reg.async_get_device(identifiers=ha_device_identifiers(did))
        if ha_device is None:
            continue
        custom = str(ha_device.name_by_user or "").strip()
        if custom:
            names[did] = custom
        else:
            names.pop(did, None)
    return names


def ha_disabled_mower_ids(hass: HomeAssistant, entry: ConfigEntry) -> set[str]:
    """Mower ids whose Home Assistant device is disabled.

    The cloud switch list is built from the entity registry and therefore hides a
    disabled mower. Local mode reads its own cached rows instead, so it has to ask the
    device registry explicitly or a disabled mower keeps showing a live "Connected".
    """
    registry = dr.async_get(hass)
    disabled: set[str] = set()
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        if not device.disabled_by:
            continue
        for domain, value in device.identifiers:
            if domain in (DOMAIN, LEGACY_DOMAIN):
                disabled.add(str(value))
    return disabled


def _device_status_from_details(details: dict[str, Any] | None) -> str:
    """Best-effort mower state label from Open API device details (config flow only)."""
    if not isinstance(details, dict):
        return "unknown"
    # The status in the details is the last reported DEVICE_STATE. Once the mower goes
    # offline it stops reporting and the status stays frozen at the pre-disconnect state
    # (usually standby). online is the live flag from the device list, so an explicit 0
    # must win as offline; otherwise the local page and the switch dialog would show
    # "standby" and "offline" for the same offline mower.
    online = details.get("online")
    if online is not None:
        if str(online).lower() in {"0", "false", "offline", "off"}:
            return "offline"
    for key in (
        "mainStatus",
        "status",
        "deviceStatus",
        "workStatus",
        "onlineStatus",
    ):
        value = details.get(key)
        if value not in (None, ""):
            return str(value)
    if online is not None:
        if str(online).lower() in {"1", "true", "online", "on"}:
            return "online"
        if str(online).lower() in {"0", "false", "offline", "off"}:
            return "offline"
    return "unknown"


def _row_key(device_id: str, device_name: str) -> str:
    return f"{device_id}|{device_name}"


def resolve_mammotion_config_entry(
    hass: HomeAssistant, entry_id: str | None
) -> ConfigEntry | None:
    entries = hass.config_entries.async_entries(DOMAIN)
    if not entries:
        return None
    if entry_id:
        return hass.config_entries.async_get_entry(entry_id)
    local_entries = [
        entry
        for entry in entries
        if connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL
    ]
    if local_entries:
        return local_entries[0]
    return entries[0]


def _selected_flags(
    entry: ConfigEntry, device_id: str, device_name: str
) -> bool:
    current_id = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
    current_name = str(entry.data.get(CONF_LOCAL_DEVICE_NAME) or "")
    return device_id == current_id and (
        not current_name or device_name.casefold() == current_name.casefold()
    )


async def async_refresh_panel_bound_devices(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: Any,
    *,
    required: bool = False,
) -> list[dict[str, Any]]:
    """Open API: cache every account-bound mower for the panel switcher.

    ``required`` is for the switch-dialog refresh button. A failed account
    query must raise so the previous list stays on screen.
    """
    from .config_flow import async_refresh_stored_ha_local_query, stored_ha_local_query

    # List account devices first, then check model support. Unsupported mowers do not get a details request.
    try:
        discovered = list(await sdk.discover_devices() or [])
    except Exception:
        _LOGGER.info("Open API device list failed during local refresh", exc_info=True)
        if required:
            raise
        discovered = []
    ha_local_enabled, ha_local_reasons, model_support = (
        await async_refresh_stored_ha_local_query(hass, entry, sdk)
    )
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if isinstance(entry_data, dict):
        # Local mode only disconnects a mower on a fresh "Local Access off" answer.
        entry_data[LOCAL_QUERY_FRESH_KEY] = ha_local_enabled is not None
    if not isinstance(model_support, dict):
        saved_query = stored_ha_local_query(entry.data)
        if saved_query is None:
            # No Local Access result at all: None blocks nothing (see _device_ha_local_blocked).
            ha_local_enabled, ha_local_reasons, model_support = None, {}, {}
        else:
            ha_local_enabled, ha_local_reasons, model_support = saved_query
    cached_rows = (
        entry_data.get(PANEL_BOUND_DEVICES_KEY) if isinstance(entry_data, dict) else None
    )
    # Mowers already shown in the panel list keep the account name and the list's
    # online flag, and take LAN addresses from mDNS, so only a mower new to the list
    # needs a details request. The explicit refresh button reads details for every
    # row that passes the panel filters, but still skips mowers hidden from the list
    # (disabled in Home Assistant) so an account with many mowers does not query all.
    known_device_ids = {
        str(row.get("device_id") or "")
        for row in (cached_rows or [])
        if isinstance(row, dict) and row.get("device_id")
    }
    # HA-disabled mowers are hidden in the switch list, so they never need details.
    skip_device_ids = ha_disabled_mower_ids(hass, entry) if required else None
    account_devices, account_hosts, device_details = (
        await async_list_account_devices_and_hosts(
            sdk,
            required=required,
            devices=discovered,
            model_support=model_support if isinstance(model_support, dict) else None,
            # Cloud mode still lists a firmware-unsupported mower and shows its status,
            # so only Local mode skips that mower's details request.
            ha_local_reasons=(
                ha_local_reasons
                if connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL
                else None
            ),
            # Local mode skips mowers whose local switch is off; cloud mode skips mowers
            # already listed as offline. Neither fetches their details.
            ha_local_enabled=ha_local_enabled,
            connection_mode=connection_mode_from_data(entry.data),
            # mDNS runs in parallel with the cloud list; a host it resolves wins.
            hass=hass,
            known_device_ids=None if required else known_device_ids,
            skip_device_ids=skip_device_ids,
        )
    )
    if connection_mode_from_data(entry.data) != CONNECTION_MODE_LOCAL:
        # Cloud mode creates entities only for online mowers. This refresh is the path
        # that registers a mower that came online later, so the fresh online flag has to
        # reach the coordinator store before that runs -- the store is what decides.
        coordinator = (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get(
            "coordinator"
        )
        if coordinator is not None:
            for details_device_id, details in device_details.items():
                if not isinstance(details, dict) or details.get("device_unbound"):
                    continue
                coordinator.update_merged_state(
                    str(details_device_id), {"online": details.get("online")}
                )
            # A mower whose details were skipped still publishes its fresh online flag:
            # the account list carries it, and entity creation reads the store. A mower
            # whose details were fetched already published the answer above.
            for account_device in account_devices:
                account_device_id = str(
                    getattr(account_device, "device_id", "") or ""
                )
                if (
                    not account_device_id
                    or account_device_id not in known_device_ids
                    or account_device_id in device_details
                ):
                    continue
                coordinator.update_merged_state(
                    account_device_id,
                    {"online": 1 if _device_list_online(account_device) else 0},
                )
    return await async_refresh_panel_bound_devices_from_account(
        hass,
        entry,
        account_devices,
        account_hosts,
        device_details=device_details,
        ha_local_enabled=ha_local_enabled,
        ha_local_reasons=ha_local_reasons,
        ha_local_model_support=model_support,
    )


async def async_refresh_panel_bound_devices_from_account(
    hass: HomeAssistant,
    entry: ConfigEntry,
    account_devices: list[Any],
    account_hosts: dict[str, str],
    *,
    device_details: dict[str, dict[str, Any]] | None = None,
    ha_local_enabled: Mapping[str, int] | None = None,
    ha_local_reasons: Mapping[str, str] | None = None,
    ha_local_model_support: Mapping[str, bool] | None = None,
) -> list[dict[str, Any]]:
    configured_host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST) or "").strip()
    current_id = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
    saved_registry = normalize_local_device_registry(
        entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)
    )
    details_map = device_details or {}
    reason_map = ha_local_reasons or {}
    rows: list[dict[str, Any]] = []
    ha_names = remembered_ha_device_names(entry)
    disabled_mowers = ha_disabled_mower_ids(hass, entry)
    registry_patch: dict[str, dict[str, str]] = {}
    current_display_host = ""
    for device in account_devices:
        device_id = str(getattr(device, "device_id", "") or "")
        if not device_id:
            continue
        device_name = str(getattr(device, "device_name", "") or device_id)
        # Account nickName. The panel prefers a Home Assistant rename when one exists.
        nickname = normalize_nickname_display(getattr(device, "nickname", None)) or ""
        cloud_host = str(
            account_hosts.get(device_id)
            or getattr(device, "local_host", "")
            or ""
        ).strip()
        # Reload prefers the cloud wifiIp. Keep the saved address only when the cloud did not return one.
        saved_host = str((saved_registry.get(device_id) or {}).get("host") or "").strip()
        if device_id == current_id and configured_host:
            saved_host = configured_host
        display_host = cloud_host or saved_host
        if device_id == current_id:
            current_display_host = display_host
        # Block only enabled=0. If the server sent a failReason, show that text on the panel as-is.
        blocked = _device_ha_local_blocked(ha_local_enabled, device_name)
        reason = str(reason_map.get(device_name.casefold()) or "").strip()
        # A firmware-unsupported verdict must reach the panel even when enabled is still 1
        # (DCM-4838), so the row keeps the server's reason text in that case too.
        firmware_unsupported = fail_reason_means_firmware_unsupported(reason)
        details = details_map.get(device_id)
        # A 50501 details response is only an unbound marker. Do not treat it as an online status.
        device_unbound = isinstance(details, dict) and bool(details.get("device_unbound"))
        # A mower already listed as offline gets no detail request; reuse the list row's
        # online flag instead of showing it as unknown.
        row_status = _device_status_from_details(None if device_unbound else details)
        if not details and not device_unbound:
            # No details for a mower that was already listed: the account list is the
            # only status source left, and it carries just the online flag.
            row_status = "online" if _device_list_online(device) else "offline"
        rows.append(
            {
                "key": _row_key(device_id, device_name),
                "device_id": device_id,
                "device_name": device_name,
                "nickname": nickname,
                "host": display_host,
                "ha_name": ha_names.get(device_id, ""),
                "cloud_host": cloud_host,
                "selected": _selected_flags(entry, device_id, device_name),
                "device_status": row_status,
                "device_unbound": device_unbound,
                # Disabled in Home Assistant: hidden from the switch list (like cloud mode)
                # and given no local session.
                "ha_disabled": device_id in disabled_mowers,
                "ha_local_blocked": blocked,
                "block_reason": reason if (blocked or firmware_unsupported) else "",
                # The switch also checks model support. enabled is the local-access switch and is not used here.
                "model_support": model_support_state(ha_local_model_support, device_name),
                # A firmware-unsupported failReason no longer makes the model "no" (cloud mode
                # keeps the mower), so Local mode reads it here to keep refusing a local session,
                # even when enabled is still 1 after a firmware downgrade.
                "local_firmware_unsupported": firmware_unsupported,
            }
        )
        if display_host:
            registry_patch[device_id] = {
                "device_name": device_name,
                "host": display_host,
            }
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if entry_data is not None:
        entry_data[PANEL_BOUND_DEVICES_KEY] = rows
        # A fresh account answer is the source of truth for Local Access: clear the
        # enable=0 mark pushed over the WebSocket once the mower is back on, so the
        # refresh can reconnect it. A failed query leaves the mark alone.
        coordinator = entry_data.get("coordinator")
        if (
            coordinator is not None
            and entry_data.get(LOCAL_QUERY_FRESH_KEY)
            and connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL
        ):
            for row in rows:
                coordinator.set_local_access_disabled(
                    str(row.get("device_id") or ""),
                    bool(row.get("ha_local_blocked")),
                )
    if registry_patch:
        merged = {
            **normalize_local_device_registry(
                entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)
            ),
            **registry_patch,
        }
        persist_local_device_registry(hass, entry, merged)
    if current_display_host and current_display_host != configured_host:
        hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, CONF_LOCAL_DEVICE_HOST: current_display_host},
        )
    return rows


async def async_panel_bound_device_rows_with_reachability(
    hass: HomeAssistant, entry: ConfigEntry
) -> list[dict[str, Any]] | None:
    """Cached bound devices + parallel TCP:7681 probe (no Open API)."""
    rows = panel_bound_device_rows_for_entry(hass, entry)
    if rows is None:
        return None

    async def _with_reachability(row: dict[str, Any]) -> dict[str, Any]:
        item = dict(row)
        host = str(item.get("host") or "").strip()
        if not host:
            item["reachable"] = False
            item["reach_reason"] = "unreachable"
            return item
        # Live probe — do not trust setup-time scan cache (mowers go offline later).
        item["reachable"], item["reach_reason"] = await async_probe_panel_local_host_detail(
            host, hass, str(item.get("device_name") or "") or None
        )
        return item

    return list(await asyncio.gather(*[_with_reachability(row) for row in rows]))


def panel_bound_device_rows_for_entry(
    hass: HomeAssistant, entry: ConfigEntry
) -> list[dict[str, Any]] | None:
    """In-memory bound device list from integration setup (no live cloud calls)."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not entry_data:
        return None
    raw = entry_data.get(PANEL_BOUND_DEVICES_KEY)
    if not isinstance(raw, list):
        return None
    configured_host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST) or "").strip()
    current_id = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
    coordinator = entry_data.get("coordinator")
    ha_names = remembered_ha_device_names(entry)
    disabled_mowers = ha_disabled_mower_ids(hass, entry)
    rows: list[dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        device_id = str(item.get("device_id") or "")
        device_name = str(item.get("device_name") or device_id)
        host = str(item.get("host") or item.get("cloud_host") or "").strip()
        if device_id == current_id and configured_host:
            host = configured_host
        # A mower unbound after startup is not marked in the cached row. Fill that from the coordinator.
        device_unbound = bool(item.get("device_unbound"))
        if (
            coordinator is not None
            and device_id
            and coordinator.is_device_unbound(device_id)
        ):
            device_unbound = True
        row = {
            **item,
            "host": host,
            "selected": _selected_flags(entry, device_id, device_name),
            "ha_name": ha_names.get(device_id, ""),
            "device_unbound": device_unbound,
            "ha_disabled": device_id in disabled_mowers,
        }
        # Local mode connects every connectable mower; the list shows each one's link
        # and, for the others, why it has none.
        connected_here = coordinator is not None and device_id in coordinator.devices
        store = (coordinator.get_device_store(device_id) or {}) if connected_here else {}
        row["local_connection_status"] = (
            str(store.get("local_connection_status") or "disconnected")
            if connected_here
            else ""
        )
        if store.get("local_access_disabled"):
            # The mower pushed ticket_invalid enable=0 over the local session: Local Access
            # is off even though the cached cloud query still says it is on. Show the same
            # blocked reason the cloud query gives, without waiting for a refresh.
            row["ha_local_blocked"] = True
            row["block_reason"] = ""
        row["unavailable_reason"] = local_unavailable_reason(row) or ""
        rows.append(row)
    return rows


def mark_panel_bound_device_unbound(
    hass: HomeAssistant, entry: ConfigEntry, device_id: str, unbound: bool
) -> None:
    """Keep the switch-dialog cache in step with a later bind or unbind."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not entry_data:
        return
    raw = entry_data.get(PANEL_BOUND_DEVICES_KEY)
    if not isinstance(raw, list):
        return
    target = str(device_id)
    for row in raw:
        if isinstance(row, dict) and str(row.get("device_id") or "") == target:
            row["device_unbound"] = unbound


def apply_panel_bound_device_host_updates(
    hass: HomeAssistant,
    entry: ConfigEntry,
    updates: list[dict[str, str]],
) -> None:
    """Merge edited IPs from the panel into cache + config entry registry."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not entry_data:
        return
    raw = entry_data.get(PANEL_BOUND_DEVICES_KEY)
    if not isinstance(raw, list):
        return
    registry_patch: dict[str, dict[str, str]] = {}
    by_key = {str(row.get("key") or ""): row for row in raw if isinstance(row, dict)}
    for item in updates:
        item_key = str(item.get("key") or "").strip()
        item_host = str(item.get("host") or "").strip()
        if not item_key or not item_host:
            continue
        row = by_key.get(item_key)
        if row is None:
            continue
        row["host"] = item_host
        did = str(row.get("device_id") or "")
        if did:
            registry_patch[did] = {
                "device_name": str(row.get("device_name") or did),
                "host": item_host,
            }
    if registry_patch:
        persist_local_device_registry(hass, entry, registry_patch)


# Security (DoS): a hostname probe resolves DNS on HA's shared default executor, and a
# timed-out resolution keeps its worker thread until the resolver gives up, so a burst
# of probes for slow-to-resolve names could occupy all workers (front-end assets, .storage
# writes and other integrations wait on the same pool). Hostnames still work, but at most
# this many resolutions may run at once; a slot is freed only when the resolution really
# finishes, not when the 1 s probe timeout fires. IP literals skip DNS and are unlimited.
_PROBE_DNS_SLOTS = threading.BoundedSemaphore(4)
_MAX_PROBE_HOST_CHARS = 253


def _resolve_probe_host(host: str, port: int) -> list[str]:
    """Blocking DNS lookup that always releases its _PROBE_DNS_SLOTS slot."""
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        return [str(info[4][0]) for info in infos]
    finally:
        _PROBE_DNS_SLOTS.release()


async def async_probe_panel_local_host(
    host: str, hass: HomeAssistant | None = None
) -> bool:
    """True when the mower at ``host`` is usable (see async_probe_panel_local_host_detail)."""
    reachable, _reason = await async_probe_panel_local_host_detail(host, hass)
    return reachable


async def _probe_address(
    address: str,
    hass: HomeAssistant | None,
    timeout: float,
    device_name: str | None = None,
) -> tuple[bool, str | None]:
    """TCP 7681 only without ``hass``; with it, also ask the mower whether it admits us.

    ``device_name`` picks that mower's client certificate (certificates are per mower).
    """
    if hass is None:
        ok = await async_local_api_reachable(address, timeout=timeout)
        return ok, None if ok else "unreachable"
    return await async_local_api_admits(
        hass, address, timeout=timeout, device_name=device_name
    )


async def async_probe_panel_local_host_detail(
    host: str, hass: HomeAssistant | None = None, device_name: str | None = None
) -> tuple[bool, str | None]:
    """(usable, reason). reason: None, "unreachable", or why the mower refused us
    (e.g. "subnet_mismatch"), so the switch dialog can say more than "offline"."""
    host = str(host or "").strip()
    if not host:
        return False, "unreachable"
    if len(host) > _MAX_PROBE_HOST_CHARS:
        return False, "unreachable"
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        # IP literal: no DNS lookup involved.
        return await _probe_address(
            host, hass, PANEL_TCP_PROBE_TIMEOUT_SEC, device_name
        )
    if not _PROBE_DNS_SLOTS.acquire(blocking=False):
        _LOGGER.debug("Local probe for %s skipped: DNS lookups busy", host)
        return False, "unreachable"
    loop = asyncio.get_running_loop()
    started = loop.time()
    try:
        future = loop.run_in_executor(None, _resolve_probe_host, host, DEFAULT_LOCAL_PORT)
    except BaseException:
        _PROBE_DNS_SLOTS.release()
        raise
    # A lookup that outlives the timeout may still fail later; consume that result so
    # asyncio does not log "exception was never retrieved".
    future.add_done_callback(lambda done: done.cancelled() or done.exception())
    try:
        addresses = await asyncio.wait_for(
            asyncio.shield(future), timeout=PANEL_TCP_PROBE_TIMEOUT_SEC
        )
    except (TimeoutError, asyncio.TimeoutError, OSError, UnicodeError):
        # UnicodeError: idna rejects malformed names (e.g. a label over 63 chars).
        return False, "unreachable"
    remaining = PANEL_TCP_PROBE_TIMEOUT_SEC - (loop.time() - started)
    if not addresses or remaining <= 0:
        return False, "unreachable"
    # Same 1 s connect budget as before (DNS + TCP connect), now on the resolved address.
    return await _probe_address(addresses[0], hass, remaining, device_name)


def panel_row_by_key(
    rows: list[dict[str, Any]], key: str
) -> dict[str, Any] | None:
    for row in rows:
        if row.get("key") == key:
            return row
    return None
