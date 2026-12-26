"""Units of the usage totals."""

from homeassistant.core import HomeAssistant

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import MOWER, entity_id


async def test_usage_totals_are_shown_in_large_units(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> None:
    coordinator.device_data[MOWER].update(
        online=True, mileage=40600, work_time=7200, blade_used_time=5400
    )
    coordinator.async_notify_entities(MOWER)
    await hass.async_block_till_done()

    for key, value, unit in (
        ("mileage", 40.6, "km"),
        ("work_time", 2, "h"),
        ("blade_used_time", 1.5, "h"),
    ):
        state = hass.states.get(entity_id(hass, "sensor", key))
        assert (float(state.state), state.attributes["unit_of_measurement"]) == (value, unit)
