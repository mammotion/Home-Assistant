"""A mower that is unbound from the account."""

from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import INTEGRATION, OTHER, FakeClient

RUNTIME = f"{INTEGRATION}.runtime_local"


async def test_unbinding_one_mower_keeps_the_other_connected(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    other = coordinator.sdk._local_clients[OTHER] = FakeClient()

    coordinator.note_device_not_bound(OTHER)
    await hass.async_block_till_done()
    assert not other.running
    assert two_mowers.running

    with patch(f"{RUNTIME}.async_start_local_websockets_safe", AsyncMock()) as start:
        coordinator.note_device_bound(OTHER)
        await hass.async_block_till_done()
    assert start.await_args.kwargs["device_ids"] == [OTHER]
