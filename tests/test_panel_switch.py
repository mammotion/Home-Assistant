"""Switching the mower shown in the panel."""

from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mammotion import runtime_local
from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import INTEGRATION, OTHER, OTHER_NAME

RUNTIME = f"{INTEGRATION}.runtime_local"


async def test_a_failed_panel_switch_keeps_the_refreshed_token(
    hass: HomeAssistant, entry: MockConfigEntry, coordinator: MammotionDataUpdateCoordinator
) -> None:
    before = {key: value for key, value in entry.data.items() if key != "token"}
    fresh = {"access_token": "new", "refresh_token": "r2", "expires_at": 9e9}

    async def _start(*_args: object, device_ids: list[str], **_kwargs: object) -> bool:
        hass.config_entries.async_update_entry(entry, data={**entry.data, "token": fresh})
        coordinator.update_local_connection_status(device_ids[0], "failed")
        return True

    with (
        patch(f"{RUNTIME}.async_start_local_websockets_safe", _start),
        pytest.raises(RuntimeError),
    ):
        await runtime_local.async_switch_panel_local_device(
            hass,
            entry,
            {"device_id": OTHER, "device_name": OTHER_NAME, "host": "192.168.1.8"},
            client_ip="192.168.1.2",
        )

    assert entry.data == {**before, "token": fresh}
