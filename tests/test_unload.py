"""Unloading an entry."""

from unittest.mock import AsyncMock, patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pytest_homeassistant_custom_component.common import MockConfigEntry

from .conftest import DOMAIN


async def test_unload_stops_the_coordinator_after_the_platforms(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    runtime = hass.data[DOMAIN][entry.entry_id]
    with patch.object(hass.config_entries, "async_unload_platforms", AsyncMock(return_value=False)):
        assert not await hass.config_entries.async_unload(entry.entry_id)
    assert not runtime["shutdown_event"].is_set()
    assert all(registry.active for registry in runtime["entity_registries"])

    entry.mock_state(hass, ConfigEntryState.LOADED)
    with patch.object(DataUpdateCoordinator, "async_shutdown", AsyncMock()) as shutdown:
        assert await hass.config_entries.async_unload(entry.entry_id)
    shutdown.assert_awaited()
    assert runtime["shutdown_event"].is_set()
