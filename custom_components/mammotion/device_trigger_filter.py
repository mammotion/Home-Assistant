"""Hide the core device_tracker zone device triggers for Mammotion devices.

Home Assistant core lists "enters a zone" and "leaves a zone" device triggers
for every device_tracker entity on a device. The Mammotion location entity is
not a reliable zone-trigger source, so filter those triggers out of the device
automation listing without removing the entity itself.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.const import CONF_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

_PATCH_MARKER = "_mammotion_zone_triggers_hidden"
_ZONE_TARGET_PATCH_MARKER = "_mammotion_zone_target_triggers_hidden"
_ZONE_TRIGGER_KEYS = frozenset({"zone.entered", "zone.left"})
_TRACKER_DOMAINS = frozenset({"person", "device_tracker"})


def _is_mammotion_trigger(hass: HomeAssistant, trigger: dict[str, Any]) -> bool:
    """Return True when the trigger belongs to a Mammotion entity registry entry."""
    entry_id = trigger.get(CONF_ENTITY_ID)
    if not entry_id:
        return False
    entry = er.async_get(hass).async_get(entry_id)
    return entry is not None and entry.platform == DOMAIN


async def async_hide_device_tracker_zone_triggers(hass: HomeAssistant) -> None:
    """Wrap the core device_tracker trigger listing to hide Mammotion entries."""
    try:
        from homeassistant.components.device_tracker import device_trigger
    except ImportError:
        _LOGGER.debug("device_tracker device_trigger module is unavailable")
        return

    original = getattr(device_trigger, "async_get_triggers", None)
    if original is None or getattr(original, _PATCH_MARKER, False):
        return

    async def _async_get_triggers(
        target_hass: HomeAssistant, device_id: str
    ) -> list[dict[str, str]]:
        triggers = await original(target_hass, device_id)
        return [
            trigger
            for trigger in triggers
            if not _is_mammotion_trigger(target_hass, trigger)
        ]

    setattr(_async_get_triggers, _PATCH_MARKER, True)
    device_trigger.async_get_triggers = _async_get_triggers
    _LOGGER.debug("Mammotion zone device triggers are hidden")


def _target_references_only_mammotion_trackers(
    hass: HomeAssistant, target_selector: Any, expand_group: bool
) -> bool:
    """Return True when the target's tracker entities all belong to Mammotion."""
    from homeassistant.helpers import target as target_helpers

    extracted = target_helpers.async_extract_referenced_entity_ids(
        hass,
        target_helpers.TargetSelection(target_selector),
        expand_group=expand_group,
        primary_entities_only=False,
    )
    tracker_entities = [
        entity_id
        for entity_id in extracted.referenced | extracted.indirectly_referenced
        if entity_id.split(".", 1)[0] in _TRACKER_DOMAINS
    ]
    if not tracker_entities:
        return False
    registry = er.async_get(hass)
    for entity_id in tracker_entities:
        entry = registry.async_get(entity_id)
        if entry is None or entry.platform != DOMAIN:
            return False
    return True


async def async_hide_zone_target_triggers(hass: HomeAssistant) -> None:
    """Wrap the websocket trigger suggestion list to hide zone triggers for Mammotion trackers."""
    try:
        from homeassistant.components.websocket_api import commands as ws_commands
    except ImportError:
        _LOGGER.debug("websocket_api commands module is unavailable")
        return

    original = getattr(ws_commands, "async_get_triggers_for_target", None)
    if original is None or getattr(original, _ZONE_TARGET_PATCH_MARKER, False):
        return

    async def _async_get_triggers_for_target(
        target_hass: HomeAssistant, target_selector: Any, expand_group: bool
    ) -> set[str]:
        triggers = await original(target_hass, target_selector, expand_group)
        if triggers.isdisjoint(_ZONE_TRIGGER_KEYS):
            return triggers
        if _target_references_only_mammotion_trackers(
            target_hass, target_selector, expand_group
        ):
            return set(triggers) - _ZONE_TRIGGER_KEYS
        return triggers

    setattr(_async_get_triggers_for_target, _ZONE_TARGET_PATCH_MARKER, True)
    ws_commands.async_get_triggers_for_target = _async_get_triggers_for_target
    _LOGGER.debug("Mammotion zone target triggers are hidden")
