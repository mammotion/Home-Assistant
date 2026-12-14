"""Binary sensors for conditions automations check most often.

Charging used to be only the raw ``charge_status`` number on the battery sensor, and
"has a fault" meant comparing the error code with 0. These two give plain on/off states.
"""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, ENTITY_KEY_CHARGING, ENTITY_KEY_PROBLEM
from .coordinator import MammotionDataUpdateCoordinator
from .entity import MammotionEntity
from .error_codes import describe_error
from .lawn_mower_activity import is_blocking_error
from .platform_registry import setup_device_platform
from .utils import safe_int


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MammotionDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    setup_device_platform(
        hass,
        entry.entry_id,
        coordinator,
        lambda device_id: [
            MammotionChargingBinarySensor(coordinator, device_id),
            MammotionProblemBinarySensor(coordinator, device_id),
        ],
        async_add_entities,
        update_before_add=True,
    )


class _MammotionBinarySensor(MammotionEntity, BinarySensorEntity):
    _attr_has_entity_name = True

    @property
    def available(self) -> bool:
        # Without live telemetry the last value would be a guess.
        return super().available and self.get_device_data("online") is not False


class MammotionChargingBinarySensor(_MammotionBinarySensor):
    """On while the mower reports a charging state."""

    _attr_device_class = BinarySensorDeviceClass.BATTERY_CHARGING

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_CHARGING)
        self._attr_translation_key = ENTITY_KEY_CHARGING

    @property
    def is_on(self) -> bool | None:
        code = safe_int(self.get_device_data("charge_status"))
        if code is None:
            return None
        # Same range the battery icon uses: 1-5 are the charging phases, 0 is not charging.
        return 1 <= code <= 5


class MammotionProblemBinarySensor(_MammotionBinarySensor):
    """On while a fault is active or a self-check blocks the job."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_PROBLEM)
        self._attr_translation_key = ENTITY_KEY_PROBLEM

    @property
    def is_on(self) -> bool:
        store = self.get_device_data() or {}
        if is_blocking_error(store):
            return True
        code = safe_int(store.get("error_code")) or 0
        language = getattr(self.coordinator.hass.config, "language", "zh")
        # Same rule as the Error code sensor: only codes in the fault table count,
        # a work event with the same number is not a fault.
        return code != 0 and describe_error(code, language) is not None
