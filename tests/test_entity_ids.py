"""Moving old entity ids to the fixed scheme."""

from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mammotion.config_flow import ConfigFlow

from .conftest import DOMAIN, INTEGRATION, MOWER, MOWER_NAME, entity_id, set_up


def _register(hass: HomeAssistant, entry: MockConfigEntry, key: str, object_id: str) -> str:
    """An entity from a version before the fixed ids."""
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, MOWER)}, name=MOWER_NAME
    )
    return (
        er.async_get(hass)
        .async_get_or_create(
            "sensor",
            DOMAIN,
            f"{MOWER}_{key}",
            config_entry=entry,
            device_id=device.id,
            object_id_base=object_id,
        )
        .entity_id
    )


async def test_ids_are_migrated_once_and_user_ids_survive_restarts(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    legacy = _register(hass, config_entry, "battery_level", "hua yuan battery")
    with patch(f"{INTEGRATION}.async_start_local_websockets_safe", AsyncMock()):
        await set_up(hass, config_entry)
        battery = entity_id(hass, "sensor", "battery_level")
        assert battery != legacy
        assert battery == "sensor.luba_vslkjx_battery"

        registry = er.async_get(hass)
        registry.async_update_entity(battery, new_entity_id="sensor.my_battery")
        error = entity_id(hass, "sensor", "error_code")
        registry.async_update_entity(error, new_entity_id="sensor.my_fault")
        await hass.config_entries.async_reload(config_entry.entry_id)
        await hass.async_block_till_done()

        assert entity_id(hass, "sensor", "battery_level") == "sensor.my_battery"
        assert entity_id(hass, "sensor", "error_code") == "sensor.my_fault"

        # The update to this version, for a user who renamed an entity on 1.1.2.
        hass.config_entries.async_update_entry(config_entry, minor_version=1)
        await hass.config_entries.async_reload(config_entry.entry_id)
        await hass.async_block_till_done()

        assert entity_id(hass, "sensor", "battery_level") == "sensor.my_battery"
        assert config_entry.minor_version == ConfigFlow.MINOR_VERSION
        await hass.config_entries.async_unload(config_entry.entry_id)
