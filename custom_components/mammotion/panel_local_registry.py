"""Persist per-mower LAN hosts for panel switching (user-corrected IPs)."""

from __future__ import annotations

import re
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_LOCAL_DEVICE_REGISTRY

_REGISTRY_HOST = "host"
_REGISTRY_NAME = "device_name"


def mower_host_field_key(device_name: str, device_id: str) -> str:
    """Config-flow field id: readable prefix + short id suffix (HA shows key as label)."""
    safe = re.sub(r"[^a-zA-Z0-9]+", "_", str(device_name or "mower")).strip("_")[:48]
    suffix = re.sub(r"[^a-zA-Z0-9]+", "", str(device_id or ""))[:12]
    return f"mower_ip_{safe}_{suffix}"


def normalize_local_device_registry(raw: Any) -> dict[str, dict[str, str]]:
    """``device_id`` → {device_name, host} from config entry data."""
    if not isinstance(raw, dict):
        return {}
    registry: dict[str, dict[str, str]] = {}
    for device_id, row in raw.items():
        if not isinstance(row, dict):
            continue
        did = str(device_id or "").strip()
        host = str(row.get(_REGISTRY_HOST) or "").strip()
        name = str(row.get(_REGISTRY_NAME) or "").strip()
        if not did or not host:
            continue
        registry[did] = {_REGISTRY_NAME: name or did, _REGISTRY_HOST: host}
    return registry


def registry_from_config_flow_input(
    user_input: dict[str, Any],
    picker: dict[str, dict[str, str | bool]],
) -> dict[str, dict[str, str]]:
    """Collect non-empty IP fields from the multi-mower setup form."""
    registry: dict[str, dict[str, str]] = {}
    for item in picker.values():
        device_id = str(item.get("device_id") or "").strip()
        device_name = str(item.get("device_name") or device_id).strip()
        if not device_id:
            continue
        field = mower_host_field_key(device_name, device_id)
        host = str(user_input.get(field) or item.get("host") or "").strip()
        if host:
            registry[device_id] = {_REGISTRY_NAME: device_name, _REGISTRY_HOST: host}
    return registry


def merge_registry_host(
    entry: ConfigEntry | None, device_id: str, cloud_host: str
) -> str:
    """Prefer saved registry host, then cloud wifiIp."""
    if entry is None:
        return cloud_host
    registry = normalize_local_device_registry(
        entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)
    )
    row = registry.get(str(device_id))
    if row and row.get(_REGISTRY_HOST):
        return str(row[_REGISTRY_HOST])
    return cloud_host


def persist_local_device_registry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    registry: dict[str, dict[str, str]],
) -> None:
    """Merge registry into config entry (used after setup or panel bulk save)."""
    merged = normalize_local_device_registry(
        {**normalize_local_device_registry(entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)), **registry}
    )
    hass.config_entries.async_update_entry(
        entry,
        data={**entry.data, CONF_LOCAL_DEVICE_REGISTRY: merged},
    )
