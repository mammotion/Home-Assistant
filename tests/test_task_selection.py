"""The selected scheduled task."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant, State
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import DOMAIN, INTEGRATION, MOWER, FakeClient, entity_id, set_up

PLANS = [{"taskName": "Front"}, {"taskName": "Back"}]


def _select(hass: HomeAssistant) -> State:
    return hass.states.get(entity_id(hass, "select", "oauth_task_select"))


async def _load(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, plans: list[dict]
) -> None:
    with patch.object(MammotionSDK, "get_device_plans", AsyncMock(return_value=plans)):
        await coordinator._oauth_update_device_plans(MOWER, force=True)
    await hass.async_block_till_done()


async def test_starting_a_planned_job_without_tasks_fails(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    await _load(hass, coordinator, [])
    button = entity_id(hass, "button", "start_planned_mowing")
    for domain, service, data in (
        ("button", "press", {"entity_id": button}),
        (DOMAIN, "start_planned_mowing", {"device_id": MOWER}),
    ):
        with pytest.raises(HomeAssistantError) as raised:
            await hass.services.async_call(domain, service, data, blocking=True)
        assert raised.value.translation_key == "no_task"

    assert not two_mowers.sent


async def test_the_saved_choice_survives_until_the_tasks_arrive(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(
        config_entry, options={"oauth_selected_tasks": {MOWER: "Back"}}
    )
    with (
        patch(f"{INTEGRATION}.async_start_local_websockets_safe", AsyncMock()),
        patch(f"{INTEGRATION}._async_prefetch_device_plans", AsyncMock()),
    ):
        await set_up(hass, config_entry)
    # Not loaded yet is not the same as "no tasks".
    assert _select(hass).state == "unknown"

    await _load(hass, hass.data[DOMAIN][config_entry.entry_id]["coordinator"], PLANS)
    assert _select(hass).state == "Back"
    await hass.config_entries.async_unload(config_entry.entry_id)


async def _load_tasks(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, mower: str, *names: str
) -> None:
    plans = [{"taskName": name} for name in names]
    with patch.object(MammotionSDK, "get_device_plans", AsyncMock(return_value=plans)):
        await coordinator._oauth_update_device_plans(mower, force=True)
    await hass.async_block_till_done()


async def test_a_task_the_mower_does_not_have_is_refused(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    await _load_tasks(hass, coordinator, MOWER, "Front")
    mower = entity_id(hass, "lawn_mower", "lawn_mower")
    with pytest.raises(ServiceValidationError) as raised:
        await hass.services.async_call(
            DOMAIN,
            "start_planned_mowing",
            {"entity_id": mower, "task_name": "Gone"},
            blocking=True,
        )
    assert raised.value.translation_key == "invalid_task"
    assert not two_mowers.sent
