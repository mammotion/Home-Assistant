"""The chosen cutting height."""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator
from custom_components.mammotion.work_parameters import immediate_start_parameters

from .conftest import DOMAIN, MOWER, entity_id


async def test_cutting_height_survives_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, coordinator: MammotionDataUpdateCoordinator
) -> None:
    height = entity_id(hass, "number", "immediate_knife_height")
    await hass.services.async_call(
        "number", "set_value", {"entity_id": height, "value": 35}, blocking=True
    )
    await hass.async_block_till_done()
    # Saving must not reload the entry: that would drop the mower's connection.
    assert hass.data[DOMAIN][entry.entry_id]["coordinator"] is coordinator

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get(height).state == "35"
    reloaded = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    assert immediate_start_parameters(reloaded, MOWER)["knife_height"] == 35
