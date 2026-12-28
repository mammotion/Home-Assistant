"""Phase C leftovers: compatibility domain services for standard lawn_mower controls.

Buttons that duplicated START_MOWING / PAUSE / DOCK / resume were removed.
Matching domain services remain as a compatibility layer, not a second standard API.
"""
from __future__ import annotations

import logging
from functools import partial
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import (
    DOMAIN,
    ENTITY_KEY_BAT_CYCLES,
    ENTITY_KEY_FOUR_G_ENABLE,
    ENTITY_KEY_USED_NETWORK,
)
from .device_capabilities import has_removable_battery

_LOGGER = logging.getLogger(__name__)

# unique_id suffix / service name → official lawn_mower action
STANDARD_CONTROL_REPLACEMENTS: dict[str, str] = {
    "start_mowing": "lawn_mower.start_mowing",
    "pause_mowing": "lawn_mower.pause",
    "return_to_dock": "lawn_mower.dock",
}

REMOVED_STANDARD_BUTTON_KEYS: frozenset[str] = frozenset(
    {
        *STANDARD_CONTROL_REPLACEMENTS,
        "resume_mowing",
    }
)

# Longest-first so ``cancel_return_to_dock`` is not treated as ``return_to_dock``.
_BUTTON_UNIQUE_ID_KEYS_LONGEST_FIRST: tuple[str, ...] = (
    "cancel_return_to_dock",
    "start_planned_mowing",
    "end_current_job",
    "return_to_dock",
    "start_mowing",
    "pause_mowing",
    "resume_mowing",
)


def _button_key_from_unique_id(unique_id: str) -> str | None:
    for key in _BUTTON_UNIQUE_ID_KEYS_LONGEST_FIRST:
        if unique_id.endswith(f"_{key}"):
            return key
    return None


REMOVED_LOCAL_JOB_TIME_SENSOR_KEYS: frozenset[str] = frozenset({"elapsed_time"})
REMOVED_JOB_STATUS_SENSOR_KEYS: frozenset[str] = frozenset({"job"})
REMOVED_NETWORK_SENSOR_KEYS: frozenset[str] = frozenset(
    {ENTITY_KEY_USED_NETWORK, ENTITY_KEY_FOUR_G_ENABLE}
)
LOCAL_ONLY_SENSOR_KEYS: frozenset[str] = frozenset(
    {
        "mileage",
        "work_time",
        "bat_cycles",
        "blade_used_time",
        "local_connection_status",
    }
)
# Wi-Fi status is reported in both modes, so only the elapsed time stays cloud-only.
CLOUD_ONLY_SENSOR_KEYS: frozenset[str] = frozenset({"elapsed_time"})


def _purge_sensor_keys(
    hass: HomeAssistant,
    config_entry_id: str,
    keys: frozenset[str],
    log_message: str,
) -> list[str]:
    registry = er.async_get(hass)
    removed: list[str] = []
    entities: Any = getattr(registry, "entities", {})
    for entry in list(entities.values()):
        if getattr(entry, "config_entry_id", None) != config_entry_id:
            continue
        if getattr(entry, "domain", None) != "sensor":
            continue
        unique_id = str(getattr(entry, "unique_id", "") or "")
        if not any(unique_id.endswith(f"_{key}") for key in keys):
            continue
        entity_id = entry.entity_id
        registry.async_remove(entity_id)
        removed.append(entity_id)
        _LOGGER.info(log_message, entity_id, unique_id)
    return removed


def async_purge_job_status_sensors(
    hass: HomeAssistant, config_entry_id: str
) -> list[str]:
    """Drop redundant Job enum sensor (use Status / main_status instead)."""
    return _purge_sensor_keys(
        hass,
        config_entry_id,
        REMOVED_JOB_STATUS_SENSOR_KEYS,
        "Removed redundant job sensor %s (%s)",
    )


def async_purge_local_job_time_sensors(
    hass: HomeAssistant, config_entry_id: str
) -> list[str]:
    """Drop leftover job time sensors that local mode no longer creates."""
    return _purge_sensor_keys(
        hass,
        config_entry_id,
        REMOVED_LOCAL_JOB_TIME_SENSOR_KEYS,
        "Removed leftover local job time sensor %s (%s)",
    )


def async_purge_removed_network_sensors(
    hass: HomeAssistant, config_entry_id: str
) -> list[str]:
    """Drop used-network and 4G status sensors; signal entities remain."""
    return _purge_sensor_keys(
        hass,
        config_entry_id,
        REMOVED_NETWORK_SENSOR_KEYS,
        "Removed leftover network sensor %s (%s)",
    )


def async_purge_sensors_unsupported_by_mode(
    hass: HomeAssistant, config_entry_id: str, *, is_local: bool
) -> list[str]:
    """Remove registry rows belonging only to the other communication mode."""
    unsupported = CLOUD_ONLY_SENSOR_KEYS if is_local else LOCAL_ONLY_SENSOR_KEYS
    return _purge_sensor_keys(
        hass,
        config_entry_id,
        unsupported,
        "Removed sensor unsupported by the active communication mode %s (%s)",
    )


def async_purge_unsupported_battery_cycles(hass: HomeAssistant, coordinator: Any) -> None:
    """Remove the battery cycles sensor of mowers with a removable battery."""
    registry = er.async_get(hass)
    for device_id in filter(partial(has_removable_battery, coordinator), coordinator.devices):
        if entity_id := registry.async_get_entity_id(
            "sensor", DOMAIN, f"{device_id}_{ENTITY_KEY_BAT_CYCLES}"
        ):
            registry.async_remove(entity_id)


def _is_removed_standard_button_unique_id(unique_id: str) -> bool:
    return _button_key_from_unique_id(unique_id) in REMOVED_STANDARD_BUTTON_KEYS


def async_purge_removed_standard_buttons(
    hass: HomeAssistant, config_entry_id: str
) -> list[str]:
    """Drop leftover button registry rows after Phase C removal."""
    registry = er.async_get(hass)
    removed: list[str] = []
    entities: Any = getattr(registry, "entities", {})
    for entry in list(entities.values()):
        if getattr(entry, "config_entry_id", None) != config_entry_id:
            continue
        if getattr(entry, "domain", None) != "button":
            continue
        unique_id = str(getattr(entry, "unique_id", "") or "")
        if not _is_removed_standard_button_unique_id(unique_id):
            continue
        entity_id = entry.entity_id
        registry.async_remove(entity_id)
        removed.append(entity_id)
        _LOGGER.info(
            "Removed leftover %s (%s); use %s instead",
            entity_id,
            unique_id,
            _replacement_for_unique_id(unique_id),
        )
    return removed


def async_purge_connection_mode_select(
    hass: HomeAssistant, config_entry_id: str
) -> list[str]:
    """Remove the former per-device mode selector now managed by options flow."""
    registry = er.async_get(hass)
    removed: list[str] = []
    entities: Any = getattr(registry, "entities", {})
    for entry in list(entities.values()):
        if getattr(entry, "config_entry_id", None) != config_entry_id:
            continue
        if getattr(entry, "domain", None) != "select":
            continue
        unique_id = str(getattr(entry, "unique_id", "") or "")
        if not unique_id.endswith("_connection_mode"):
            continue
        registry.async_remove(entry.entity_id)
        removed.append(entry.entity_id)
        _LOGGER.info(
            "Removed former connection mode entity %s (%s); use integration options",
            entry.entity_id,
            unique_id,
        )
    return removed


def _replacement_for_unique_id(unique_id: str) -> str:
    key = _button_key_from_unique_id(unique_id)
    if key is None:
        return "lawn_mower.start_mowing / pause / dock"
    return STANDARD_CONTROL_REPLACEMENTS.get(key, "lawn_mower.start_mowing")


def log_compat_standard_service(service_name: str, device_id: str) -> None:
    """Warn when a compatibility domain service duplicates lawn_mower actions."""
    replacement = STANDARD_CONTROL_REPLACEMENTS.get(service_name)
    if replacement is None:
        return
    _LOGGER.warning(
        "%s.%s is a compatibility service for device %s; "
        "new automations should use %s.",
        DOMAIN,
        service_name,
        device_id,
        replacement,
    )
