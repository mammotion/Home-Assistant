"""The scheduled task select and starting the selected job."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant, State
from homeassistant.exceptions import HomeAssistantError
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


async def _choose(hass: HomeAssistant, option: str) -> None:
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": entity_id(hass, "select", "oauth_task_select"), "option": option},
        blocking=True,
    )


async def test_no_tasks_is_a_state_that_selects_nothing(
    hass: HomeAssistant, entry: MockConfigEntry, coordinator: MammotionDataUpdateCoordinator
) -> None:
    await _load(hass, coordinator, [])
    assert _select(hass).state == "no_tasks"
    assert _select(hass).attributes["options"] == ["no_tasks"]

    await _choose(hass, "no_tasks")
    assert coordinator.device_data[MOWER]["oauth_selected_task"] is None
    assert not entry.options.get("oauth_selected_tasks")


async def test_tasks_that_arrive_later_replace_no_tasks(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> None:
    await _load(hass, coordinator, [])
    await _load(hass, coordinator, PLANS)
    assert _select(hass).attributes["options"] == ["Front", "Back"]
    assert _select(hass).state == "Front"

    await _choose(hass, "Back")
    assert _select(hass).state == "Back"

    await _load(hass, coordinator, [])
    assert _select(hass).state == "no_tasks"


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


def test_no_tasks_is_translated_everywhere() -> None:
    root = Path(__file__).parent.parent / "custom_components" / DOMAIN
    for path in (root / "strings.json", *(root / "translations").glob("*.json")):
        select = json.loads(path.read_text("utf-8"))["entity"]["select"]["oauth_task_select"]
        assert select["state"]["no_tasks"], path.name
