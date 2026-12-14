"""Config entry diagnostics for Mammotion SDK."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_CONNECTION_MODE, DOMAIN

TO_REDACT = {
    "username",
    "password",
    "client_id",
    "client_secret",
    "token",
    "access_token",
    "refresh_token",
    "code",
    "Authorization",
    "userAccount",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> dict[str, Any]:
    """Return redacted setup and device health, without job-report payloads."""
    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    coordinator = runtime.get("coordinator")
    devices: dict[str, Any] = {}
    if coordinator is not None:
        for device_id in coordinator.devices:
            store = coordinator.ensure_device_store(device_id)
            devices[device_id] = {
                "online": store.get("online"),
                "main_status": store.get("main_status"),
                "model": store.get("model"),
                "scheduled_job_count": len(store.get("oauth_scheduled_jobs") or []),
                "has_task_report": bool(store.get("task_reports")),
                "work_task_resource_id": store.get("work_task_resource_id"),
                "map_kinds": sorted((store.get("map_files") or {}).keys()),
                "map_hash": store.get("map_hash") or {},
            }
    return {
        "entry_data": async_redact_data(dict(entry.data), TO_REDACT),
        "options": async_redact_data(dict(entry.options), TO_REDACT),
        "connection_mode": runtime.get(CONF_CONNECTION_MODE)
        or entry.data.get(CONF_CONNECTION_MODE),
        "live_connected": getattr(coordinator, "live_connected", None),
        "devices": devices,
    }
