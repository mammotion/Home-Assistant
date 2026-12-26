"""Setting up an entry."""

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mammotion.const import PLATFORMS


def _platforms(hass: HomeAssistant, entry: MockConfigEntry) -> set[str]:
    return {
        item.domain
        for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    }


async def test_every_platform_adds_its_entities(
    hass: HomeAssistant, entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    # Home Assistant only logs a platform that fails to set up.
    assert _platforms(hass, entry) == set(PLATFORMS)
    assert not [r for r in caplog.get_records("setup") if r.levelname == "ERROR"]


async def test_every_platform_adds_its_entities_in_cloud_mode(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    assert {state.domain for state in hass.states.async_all(PLATFORMS)} == set(PLATFORMS)
