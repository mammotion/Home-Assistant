"""The areas and tasks offered in the forms of the mammotion.* actions."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.service import async_get_all_descriptions
from pytest_homeassistant_custom_component.common import async_capture_events
from robotmower_sdk import MammotionSDK

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import DOMAIN, INTEGRATION, MOWER, OTHER, FakeClient, entity_id

ZONES = {"zone:1": "101", "zone:2": "102"}
ZONE_NAMES = {"zone:1": "Clothesline", "zone:2": "Backyard"}


async def _offered(hass: HomeAssistant, action: str, field: str) -> list[str]:
    description = (await async_get_all_descriptions(hass))[DOMAIN][action]
    return description["fields"][field]["selector"]["select"]["options"]


async def _load_tasks(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, mower: str, *names: str
) -> None:
    plans = [{"taskName": name} for name in names]
    with patch.object(MammotionSDK, "get_device_plans", AsyncMock(return_value=plans)):
        await coordinator._oauth_update_device_plans(mower, force=True)
    await hass.async_block_till_done()


async def test_tasks_of_every_mower_are_offered(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    registered = async_capture_events(hass, "service_registered")
    await _load_tasks(hass, coordinator, MOWER, "Front", "Shared")
    await _load_tasks(hass, coordinator, OTHER, "Shared", "Back")
    assert await _offered(hass, "start_planned_mowing", "task_name") == ["Front", "Shared", "Back"]
    # A browser that is already open fetches the forms again on this event.
    assert {event.data["service"] for event in registered} == {"start_planned_mowing"}

    registered.clear()
    coordinator.async_notify_entities(MOWER)
    await hass.async_block_till_done()
    assert not registered

    await _load_tasks(hass, coordinator, MOWER)
    assert await _offered(hass, "start_planned_mowing", "task_name") == ["Shared", "Back"]


async def test_areas_on_the_map_are_offered_and_usable(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator, two_mowers: FakeClient
) -> None:
    with (
        patch(f"{INTEGRATION}.area_select.maps_area_signature", return_value="new map"),
        patch(f"{INTEGRATION}.area_select.read_areas", return_value=(ZONES, ZONE_NAMES, {})),
        patch.object(MammotionSDK, "start_mowing", AsyncMock()) as start,
    ):
        coordinator.async_notify_entities(MOWER)
        await hass.async_block_till_done()
        for action in ("start_mowing", "select_work_areas"):
            offered = await _offered(hass, action, "areas")
            assert offered == ["All areas", "Clothesline", "Backyard"]

        await hass.services.async_call(
            DOMAIN,
            "start_mowing",
            {"entity_id": entity_id(hass, "lawn_mower", "lawn_mower"), "areas": ["Backyard"]},
            blocking=True,
        )
    assert start.await_args.kwargs["zone_hashes"] == ["102"]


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


@pytest.mark.parametrize("action", ["start_mowing", "start_planned_mowing"])
async def test_only_mower_entities_are_accepted(
    hass: HomeAssistant, two_mowers: FakeClient, action: str
) -> None:
    button = entity_id(hass, "button", "end_current_job")
    with pytest.raises(ServiceValidationError, match="not a Mammotion mower"):
        await hass.services.async_call(DOMAIN, action, {"entity_id": button}, blocking=True)
    assert not two_mowers.sent
