"""Rename registered Mammotion entities to the fixed ``<mower>_<key>`` entity_id scheme.

New entities get that id from ``MammotionEntity`` directly. Entities registered before
carry ids built from whatever device name and language were active then
(``hua_yuan_yuka_mv882223_*`` next to ``yuka_mv882223_*``), which made automations hard
to write. This runs once, from ``async_migrate_entry``: an id the user picks afterwards stays.

The recorder moves history and statistics to the new id on the registry update, unless
the new id already has recorded history (then the old history stays and HA logs a
warning). Nothing updates automations, scripts or dashboards that use an old id; the
README says to replace them by hand.
"""
from __future__ import annotations

import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .entity import entity_object_id
from .entity_order import _OURS, entity_key_for

_LOGGER = logging.getLogger(__name__)


def async_migrate_entity_ids(hass: HomeAssistant, entry_id: str) -> int:
    """Rename this entry's entities whose id differs from the scheme. Returns the count."""
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    renamed = 0
    for entry in er.async_entries_for_config_entry(registry, entry_id):
        if entry.platform not in _OURS or not entry.device_id:
            continue
        device = devices.async_get(entry.device_id)
        key = entity_key_for(str(entry.unique_id or ""), entry.domain)
        if device is None or key is None:
            continue
        # device.name is the serial name (Yuka-MV882223); name_by_user is the user's label and may change.
        object_id = entity_object_id(device.name, key)
        if object_id is None:
            continue
        if entry.suggested_object_id == object_id:
            # A version that sets these ids already registered it, so the user picked the current one.
            continue
        target = f"{entry.domain}.{object_id}"
        if entry.entity_id == target:
            continue
        if registry.async_is_registered(target) or hass.states.get(target) is not None:
            _LOGGER.warning(
                "Cannot rename %s to %s: the id is already taken", entry.entity_id, target
            )
            continue
        registry.async_update_entity(entry.entity_id, new_entity_id=target)
        _LOGGER.info("Renamed %s to %s", entry.entity_id, target)
        renamed += 1
    return renamed
