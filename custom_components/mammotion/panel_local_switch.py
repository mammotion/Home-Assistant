"""Panel local mower switch: cache-only device pick + TCP probe on switch."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_REGISTRY,
    DOMAIN,
)
from .panel_local_devices import (
    apply_panel_bound_device_host_updates,
    async_probe_panel_local_host_detail,
    panel_bound_device_rows_for_entry,
    panel_row_by_key,
)
from .panel_local_bootstrap import PANEL_BOUND_DEVICES_KEY
from .panel_local_devices import resolve_mammotion_config_entry
from .runtime_local import async_switch_panel_local_device

_LOGGER = logging.getLogger(__name__)


async def async_apply_panel_local_switch(
    hass: HomeAssistant,
    entry: ConfigEntry,
    *,
    key: str,
    host: str,
    device_hosts: list[dict[str, str]] | None = None,
    client_ip: str = "",
) -> dict[str, str]:
    """Switch active local mower using init-time bound-device cache (no Open API)."""
    rows = panel_bound_device_rows_for_entry(hass, entry)
    if rows is None:
        raise RuntimeError("Device list not ready; reload the Mammotion integration")
    if device_hosts:
        apply_panel_bound_device_host_updates(hass, entry, device_hosts)
        rows = panel_bound_device_rows_for_entry(hass, entry) or rows
    selected_row = panel_row_by_key(rows, key)
    if selected_row is None:
        raise RuntimeError("Device not found")
    if selected_row.get("device_unbound"):
        raise RuntimeError("device_unbound")
    # Same rule as the cloud list: an unsupported model or a failed lookup cannot connect. The local-access switch is not checked here.
    if str(selected_row.get("model_support") or "unknown") != "yes":
        raise RuntimeError(
            "cloud_device_unsupported"
            if selected_row.get("model_support") == "no"
            else "cloud_model_support_unknown"
        )
    if selected_row.get("local_firmware_unsupported"):
        # The model supports Local Access but this firmware does not. Refuse here so the
        # panel can say so instead of opening a session that can only fail (DCM-4838).
        raise RuntimeError("local_firmware_unsupported")
    if selected_row.get("ha_local_blocked"):
        # Local Access off: the cloud refuses the ticket, so the mower cannot connect.
        # Use the code the panel dictionaries actually know; "ha_local_access_disabled"
        # was not in any of the four frontend languages and showed as a bare key.
        raise RuntimeError("local_access_disabled")
    resolved_host = str(host or selected_row.get("host") or "").strip()
    if not resolved_host:
        raise RuntimeError("Missing mower IP")
    # Changing the current mower's IP is the user fixing its network, so it is applied
    # (and reconnected) without the probe gate. Switching to another mower, or retrying
    # the same IP, still requires the mower to accept this Home Assistant.
    is_current = str(selected_row["device_id"]) == str(
        entry.data.get(CONF_LOCAL_DEVICE_ID) or ""
    )
    current_host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST) or "").strip()
    # A mower that already has a live session at this address only needs the focus.
    already_connected = _has_live_session(
        hass, entry, str(selected_row["device_id"]), resolved_host
    )
    if not already_connected and not (is_current and resolved_host != current_host):
        reachable, reason = await async_probe_panel_local_host_detail(
            resolved_host, hass, str(selected_row.get("device_name") or "") or None
        )
        if not reachable:
            if reason == "subnet_mismatch":
                raise RuntimeError("local_subnet_mismatch")
            if reason and reason != "unreachable":
                raise RuntimeError("local_not_admitted")
            raise RuntimeError("local_network_unavailable")
    registry_patch: dict[str, dict[str, str]] = {}
    if device_hosts:
        for item in device_hosts:
            item_key = str(item.get("key") or "").strip()
            item_host = str(item.get("host") or "").strip()
            if not item_key or not item_host:
                continue
            row = panel_row_by_key(rows, item_key)
            if row is None:
                continue
            did = str(row["device_id"])
            registry_patch[did] = {
                "device_name": str(row["device_name"]),
                "host": item_host,
            }
    selected: dict[str, Any] = {
        "device_id": str(selected_row["device_id"]),
        "device_name": str(selected_row["device_name"]),
        "host": resolved_host,
        CONF_LOCAL_DEVICE_REGISTRY: registry_patch,
    }
    result = await async_switch_panel_local_device(
        hass,
        entry,
        selected,
        client_ip=client_ip,
    )
    _refresh_panel_bound_selection(hass, entry, str(selected_row["device_id"]))
    return result


def _has_live_session(
    hass: HomeAssistant, entry: ConfigEntry, device_id: str, host: str
) -> bool:
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}
    coordinator = entry_data.get("coordinator")
    if coordinator is None:
        return False
    device = coordinator.devices.get(device_id)
    if device is None or str(getattr(device, "local_host", "") or "") != host:
        return False
    store = coordinator.get_device_store(device_id) or {}
    return store.get("local_connection_status") == "connected"


def _refresh_panel_bound_selection(
    hass: HomeAssistant, entry: ConfigEntry, active_device_id: str
) -> None:
    """Mark the active mower in the in-memory bound-device list after a switch."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not entry_data:
        return
    rows = entry_data.get(PANEL_BOUND_DEVICES_KEY)
    if not isinstance(rows, list):
        return
    active_id = str(active_device_id)
    for row in rows:
        if not isinstance(row, dict):
            continue
        row["selected"] = str(row.get("device_id") or "") == active_id


async def async_apply_panel_local_switch_for_service(
    hass: HomeAssistant,
    *,
    entry_id: str | None,
    key: str,
    host: str,
    device_hosts: list[dict[str, str]] | None,
    client_ip: str = "",
) -> dict[str, str]:
    entry = resolve_mammotion_config_entry(hass, entry_id)
    if entry is None:
        raise RuntimeError("No Mammotion config entry")
    client_ip = client_ip or str(entry.data.get("local_client_ip") or "").strip()
    return await async_apply_panel_local_switch(
        hass,
        entry,
        key=key,
        host=host,
        device_hosts=device_hosts,
        client_ip=client_ip,
    )
