"""The battery cycles sensor and the models that do not have one."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from .conftest import DOMAIN, INTEGRATION, MOWER, set_up


@pytest.mark.parametrize(
    ("name", "exists"),
    [("Luba-VSLKJX", True), ("Luba-MSQ1234", False), ("Yuka-MV88222", False)],
)
async def test_only_mowers_with_a_built_in_battery_count_cycles(
    hass: HomeAssistant, config_entry: MockConfigEntry, name: str, exists: bool
) -> None:
    hass.config_entries.async_update_entry(
        config_entry, data={**config_entry.data, "local_device_name": name}
    )
    registry = er.async_get(hass)
    # Earlier versions registered the sensor for every model.
    unique_id = f"{MOWER}_bat_cycles"
    registry.async_get_or_create("sensor", DOMAIN, unique_id, config_entry=config_entry)

    with patch(f"{INTEGRATION}.async_start_local_websockets_safe", AsyncMock(return_value=True)):
        await set_up(hass, config_entry)
        registered = registry.async_get_entity_id("sensor", DOMAIN, unique_id) is not None
        await hass.config_entries.async_unload(config_entry.entry_id)

    assert registered is exists
