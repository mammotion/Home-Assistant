"""A mower in standby."""

import pytest
from homeassistant.core import HomeAssistant

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import MOWER, entity_id


@pytest.mark.parametrize(
    ("status", "charge_status", "state"),
    [
        ("Standby", 0, "idle"),
        ("Standby", 1, "docked"),
        ("Standby", None, "docked"),
        ("Working", 0, "mowing"),
        ("TaskPaused", 0, "paused"),
    ],
)
async def test_standby_on_the_lawn_is_not_docked(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    status: str,
    charge_status: int | None,
    state: str,
) -> None:
    coordinator.device_data[MOWER].update(
        online=True, main_status=status, charge_status=charge_status
    )
    coordinator.async_notify_entities(MOWER)
    await hass.async_block_till_done()

    assert hass.states.get(entity_id(hass, "lawn_mower", "lawn_mower")).state == state
