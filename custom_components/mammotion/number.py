"""Persistent settings for the next immediate mowing job."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from robotmower_sdk.transport.local.work_parameters import WORK_PARAMETERS

from .const import DOMAIN
from .entity import MammotionEntity
from .device_capabilities import mower_family
from .cutting_height import knife_height_spec
from .platform_registry import setup_device_platform
from .device_bind import raise_if_device_unbound
from .work_parameters import get_work_parameters, set_work_parameter

LABELS = {
    "knife_height": ("mm", "mdi:arrow-expand-vertical"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    registry = er.async_get(hass)
    for device_id in coordinator.devices:
        if mower_family(coordinator, device_id) != "luba":
            entity_id = registry.async_get_entity_id("number", DOMAIN, f"{device_id}_immediate_knife_height")
            if entity_id:
                registry.async_remove(entity_id)
    setup_device_platform(hass, entry.entry_id, coordinator,
        lambda device_id: [WorkParameterNumber(coordinator, device_id, "knife_height")]
                           if mower_family(coordinator, device_id) == "luba" else [],
        async_add_entities, update_before_add=True)


class WorkParameterNumber(MammotionEntity, NumberEntity):
    _attr_has_entity_name = True
    _attr_mode = NumberMode.BOX
    # Panel setting, not an automation action: CONFIG keeps its generic actions out of the
    # automation editor's device action list (the panel and direct entity targets still work).
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, device_id, key):
        super().__init__(coordinator, device_id, "immediate_" + key)
        self.parameter_key = key
        # The name uses the translation key immediate_knife_height. A hardcoded language string would stay put when the language changes.
        self._attr_translation_key = "immediate_" + key
        self._attr_native_unit_of_measurement, self._attr_icon = LABELS[key]
        self._attr_native_min_value, self._attr_native_max_value, self._attr_native_step, _ = WORK_PARAMETERS[key]

    @property
    def available(self):
        return (
            knife_height_spec(self.coordinator, self.device_id) is not None
            and not self.coordinator.is_device_unbound(self.device_id)
        )

    @property
    def native_min_value(self):
        spec = knife_height_spec(self.coordinator, self.device_id)
        return spec[0] if spec else WORK_PARAMETERS[self.parameter_key][0]

    @property
    def native_max_value(self):
        spec = knife_height_spec(self.coordinator, self.device_id)
        return spec[1] if spec else WORK_PARAMETERS[self.parameter_key][1]

    @property
    def native_value(self):
        return get_work_parameters(self.coordinator, self.device_id)[self.parameter_key]

    async def async_set_native_value(self, value):
        from .error_messages import localized_exception, mapped_error

        raise_if_device_unbound(self.coordinator, self.device_id)
        if self.parameter_key == "knife_height" and mower_family(self.coordinator, self.device_id) != "luba":
            raise localized_exception(HomeAssistantError, self.hass, "knife_unsupported")
        try:
            set_work_parameter(self.coordinator, self.device_id, self.parameter_key, value)
        except ValueError as err:
            raise mapped_error(HomeAssistantError, self.hass, err) from err
        self.async_write_ha_state()
