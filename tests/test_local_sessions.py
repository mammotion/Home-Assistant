"""Local mode with one connected and one unconnected mower."""

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from custom_components.mammotion import runtime_local
from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import DOMAIN, MOWER, OTHER, FakeClient, entity_id


@pytest.mark.parametrize(
    ("domain", "service", "data"),
    [
        ("lawn_mower", "pause", {"entity_id": ("lawn_mower", "lawn_mower")}),
        ("lawn_mower", "dock", {"entity_id": ("lawn_mower", "lawn_mower")}),
        ("button", "press", {"entity_id": ("button", "end_current_job")}),
        (DOMAIN, "pause_mowing", {"device_id": OTHER}),
        (DOMAIN, "end_current_job", {"device_id": OTHER}),
    ],
)
async def test_a_mower_without_a_session_never_commands_another(
    hass: HomeAssistant, two_mowers: FakeClient, domain: str, service: str, data: dict
) -> None:
    if "entity_id" in data:
        data = {"entity_id": entity_id(hass, *data["entity_id"], OTHER)}
    with pytest.raises(HomeAssistantError) as raised:
        await hass.services.async_call(domain, service, data, blocking=True)

    assert raised.value.translation_key == "local_disconnected"
    assert not two_mowers.sent


async def test_the_connected_mower_still_takes_commands(
    hass: HomeAssistant, two_mowers: FakeClient
) -> None:
    await hass.services.async_call(DOMAIN, "pause_mowing", {"device_id": MOWER}, blocking=True)

    assert len(two_mowers.sent) == 1


def _status(coordinator: MammotionDataUpdateCoordinator, device_id: str) -> str | None:
    return coordinator.device_data[device_id].get("local_connection_status")


async def test_the_watcher_does_not_take_another_mowers_connection(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    coordinator.update_local_connection_status(OTHER, "disconnected")

    await runtime_local._watch_local_api_connected(hass, coordinator.sdk, coordinator, OTHER)

    assert _status(coordinator, OTHER) == "disconnected"
