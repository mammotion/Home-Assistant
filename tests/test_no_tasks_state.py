"""The scheduled task select of a mower without tasks."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant, State
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import DOMAIN, MOWER, entity_id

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


def test_no_tasks_is_translated_everywhere() -> None:
    root = Path(__file__).parent.parent / "custom_components" / DOMAIN
    for path in (root / "strings.json", *(root / "translations").glob("*.json")):
        select = json.loads(path.read_text("utf-8"))["entity"]["select"]["oauth_task_select"]
        assert select["state"]["no_tasks"], path.name
