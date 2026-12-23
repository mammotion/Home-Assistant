"""Cancelling the current job from the lawn mower entity."""

import asyncio
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from robotmower_sdk.transport.local.commands import CANCEL_RETURN_TO_DOCK, PAUSE, STOP

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import DOMAIN, INTEGRATION, MOWER, FakeClient, entity_id


def _report(coordinator: MammotionDataUpdateCoordinator, status: str) -> None:
    coordinator.device_data[MOWER]["main_status"] = status
    coordinator.async_notify_entities(MOWER)


async def _cancel(hass: HomeAssistant, action: tuple[str, str] = (DOMAIN, "cancel_job")) -> None:
    target = {"entity_id": entity_id(hass, "lawn_mower", "lawn_mower")}
    await hass.services.async_call(*action, target, blocking=True)


def _actions(client: FakeClient) -> list[int]:
    return [payload["data"]["action"] for payload in client.sent]


@pytest.mark.parametrize("action", [(DOMAIN, "cancel_job"), ("lawn_mower", "stop")])
@pytest.mark.parametrize(
    ("status", "first"), [("Mowing", PAUSE), ("Returning", CANCEL_RETURN_TO_DOCK)]
)
async def test_a_moving_mower_is_stopped_before_its_job_ends(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    two_mowers: FakeClient,
    action: tuple[str, str],
    status: str,
    first: int,
) -> None:
    _report(coordinator, status)
    task = hass.async_create_task(_cancel(hass, action))
    async with asyncio.timeout(5):
        while not two_mowers.sent:
            await asyncio.sleep(0)
    await asyncio.sleep(0.05)  # it must not go on by itself
    assert _actions(two_mowers) == [first]

    _report(coordinator, "TaskPaused")
    await task
    assert _actions(two_mowers) == [first, STOP]


@pytest.mark.parametrize(("status", "sent"), [("TaskPaused", [STOP]), ("Standby", [])])
async def test_a_mower_that_stands_still(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    two_mowers: FakeClient,
    status: str,
    sent: list[int],
) -> None:
    _report(coordinator, status)
    await _cancel(hass)

    assert _actions(two_mowers) == sent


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
    two_mowers: FakeClient,
    status: str,
    charge_status: int | None,
    state: str,
) -> None:
    coordinator.device_data[MOWER]["charge_status"] = charge_status
    _report(coordinator, status)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id(hass, "lawn_mower", "lawn_mower")).state == state

    if state == "idle":
        await _cancel(hass)  # no job left to end
        assert not two_mowers.sent


async def test_the_job_is_kept_when_the_mower_does_not_stop(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    _report(coordinator, "Mowing")
    with (
        patch(f"{INTEGRATION}.lawn_mower._STOPPED_TIMEOUT_SECONDS", 0),
        pytest.raises(HomeAssistantError, match="timed out"),
    ):
        await _cancel(hass)

    assert _actions(two_mowers) == [PAUSE]


async def test_an_offline_mower_is_an_error(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    coordinator.device_data[MOWER]["online"] = False
    coordinator.async_notify_entities(MOWER)
    with pytest.raises(HomeAssistantError):
        await _cancel(hass)

    assert not two_mowers.sent
