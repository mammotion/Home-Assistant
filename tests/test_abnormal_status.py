"""The abnormal status."""

from homeassistant.core import HomeAssistant

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import MOWER, entity_id


async def test_abnormal_mower_is_a_problem(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> None:
    coordinator.device_data[MOWER].update(online=True, main_status="Abnormal")
    coordinator.async_notify_entities(MOWER)
    await hass.async_block_till_done()

    assert hass.states.get(entity_id(hass, "lawn_mower", "lawn_mower")).state == "error"
    assert hass.states.get(entity_id(hass, "binary_sensor", "problem")).state == "on"
