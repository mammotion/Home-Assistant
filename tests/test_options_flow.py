"""Switching the connection mode keeps the stored options."""

from collections.abc import Awaitable, Callable
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mammotion.config_flow import MammotionOptionsFlow

from .conftest import INTEGRATION, MOWER, MOWER_NAME

FLOW = f"{INTEGRATION}.config_flow"
OPTIONS = {"oauth_selected_tasks": {MOWER: "Back"}}
PICKER = {"mower": {"device_id": MOWER, "device_name": MOWER_NAME, "host": "192.168.1.9"}}


@pytest.mark.parametrize(
    "step",
    [
        lambda flow: flow.async_step_enter_manual_local(
            {"local_device_name": MOWER_NAME, "local_device_host": "192.168.1.9"}
        ),
        lambda flow: flow.async_step_local_device({"local_device": "mower"}),
        lambda flow: flow.async_step_confirm_cloud({}),
    ],
    ids=["manual", "picker", "cloud"],
)
async def test_mode_switch_keeps_the_options(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    step: Callable[[MammotionOptionsFlow], Awaitable[Any]],
) -> None:
    hass.config_entries.async_update_entry(config_entry, options=OPTIONS)
    with (
        patch.object(MammotionOptionsFlow, "async_step_init", lambda flow, _input=None: step(flow)),
        patch.object(MammotionOptionsFlow, "_account_devices", AsyncMock(return_value=[])),
        patch(f"{FLOW}.async_build_local_device_picker_map", AsyncMock(return_value=PICKER)),
        patch(f"{FLOW}.async_local_connection_error", AsyncMock(return_value=None)),
        patch.object(hass.config_entries, "async_reload", AsyncMock()),
    ):
        result = await hass.config_entries.options.async_init(config_entry.entry_id)

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert config_entry.options == OPTIONS
