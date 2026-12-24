"""Where entities are listed on the device page."""

from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from .conftest import entity_id


async def test_job_controls_leave_the_configuration_section(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    registry = er.async_get(hass)
    controls = [
        entity_id(hass, "button", "start_planned_mowing"),
        entity_id(hass, "button", "cancel_return_to_dock"),
        entity_id(hass, "button", "end_current_job"),
        entity_id(hass, "select", "oauth_task_select"),
        entity_id(hass, "select", "immediate_work_area"),
    ]
    for control in controls:  # as earlier versions registered them
        registry.async_update_entity(control, entity_category=EntityCategory.CONFIG)

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert [registry.async_get(control).entity_category for control in controls] == [None] * 5
    height = registry.async_get(entity_id(hass, "number", "immediate_knife_height"))
    assert height.entity_category is EntityCategory.CONFIG
