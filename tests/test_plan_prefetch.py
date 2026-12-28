"""Scheduled tasks in cloud mode."""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK


async def test_tasks_are_loaded_without_opening_the_mower_in_the_panel(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    MammotionSDK.get_device_plans.assert_awaited()
