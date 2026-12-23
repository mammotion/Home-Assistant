"""Cloud mode after the OAuth token expired and was refreshed."""

import asyncio
from collections.abc import AsyncGenerator
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import AuthenticationError
from robotmower_sdk.core.models import DeviceInfo

from custom_components.mammotion import token_refresh
from custom_components.mammotion.cloud_work_reports import CloudWorkReportWatcher
from custom_components.mammotion.const import PLATFORMS

from .conftest import DOMAIN, INTEGRATION, MOWER, MOWER_NAME, TOKEN, entity_id, set_up


@pytest.fixture
async def cloud_entry(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> AsyncGenerator[MockConfigEntry]:
    hass.config_entries.async_update_entry(
        config_entry, data={**config_entry.data, "connection_mode": "cloud"}
    )
    device = DeviceInfo.from_dict({"iotId": MOWER, "deviceName": MOWER_NAME, "status": 1})
    with (
        patch.object(MammotionSDK, "discover_devices", AsyncMock(return_value=[device])),
        patch(f"{INTEGRATION}.runtime_cloud.async_request_reauth", AsyncMock()),
        patch(f"{INTEGRATION}.cloud_work_reports.async_request_reauth", AsyncMock()),
        patch(
            f"{INTEGRATION}.coordinator.MammotionDataUpdateCoordinator.online_device_ids",
            return_value={MOWER},
        ),
        # An expired token: the stream cannot start and its supervisor ends.
        patch.object(MammotionSDK, "start_sse_listening", AsyncMock(side_effect=AuthenticationError)),
    ):
        await set_up(hass, config_entry)
        yield config_entry
        await hass.config_entries.async_unload(config_entry.entry_id)


async def test_every_platform_adds_its_entities_in_cloud_mode(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    assert {state.domain for state in hass.states.async_all(PLATFORMS)} == set(PLATFORMS)


async def test_a_token_refresh_restarts_what_the_expired_token_stopped(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    runtime = hass.data[DOMAIN][cloud_entry.entry_id]
    sdk = runtime["sdk"]
    assert runtime["sse_supervisor_task"].done()
    ended = sdk._subscription_renew_task
    ended.cancel()
    await asyncio.gather(ended, return_exceptions=True)
    sdk.renew_property_subscription.reset_mock()

    shutdown_event = asyncio.Event()
    auth = Mock(access_token="token", should_refresh_token=Mock(return_value=True))
    # One round of the watcher: the refresh succeeds, then the entry shuts down.
    auth.seconds_until_expiry.side_effect = lambda: shutdown_event.set() or 1
    streaming = asyncio.Event()
    stream = asyncio.create_task(streaming.wait())
    with (
        patch.object(sdk, "auth_manager", auth),
        patch.object(sdk, "sync_oauth_token", AsyncMock()),
        patch.object(sdk, "sse_manager", SimpleNamespace(background_task=stream, stop=AsyncMock())),
        patch.object(MammotionSDK, "start_sse_listening", AsyncMock()) as listen,
        patch.object(
            token_refresh, "async_get_oauth_session", AsyncMock(return_value=(Mock(), Mock()))
        ),
        patch.object(token_refresh, "async_get_pkce_token_dict", AsyncMock(return_value=TOKEN)),
        patch.object(token_refresh.asyncio, "sleep", AsyncMock()),
    ):
        await token_refresh.run_token_refresh_watcher(
            hass, cloud_entry, sdk, runtime["coordinator"], shutdown_event=shutdown_event
        )
        listen.assert_awaited_once_with()

    assert not runtime["sse_supervisor_task"].done()
    sdk.renew_property_subscription.assert_awaited_once()
    assert not sdk._subscription_renew_task.done()
    runtime["sse_supervisor_task"].cancel()
    stream.cancel()


async def test_the_work_report_watcher_outlives_an_expired_token(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    runtime = hass.data[DOMAIN][cloud_entry.entry_id]
    watcher = CloudWorkReportWatcher(hass, cloud_entry, runtime["sdk"], runtime["coordinator"])
    shutdown_event = asyncio.Event()
    rounds = [AuthenticationError("expired"), None]

    async def _tick() -> None:
        result = rounds.pop(0)
        if result is not None:
            raise result
        shutdown_event.set()

    with (
        patch.object(watcher, "_tick", _tick),
        patch(f"{INTEGRATION}.cloud_work_reports._STARTUP_RETRY_SECONDS", 0),
    ):
        await watcher.run(shutdown_event)

    assert not rounds


async def test_tasks_are_loaded_without_opening_the_mower_in_the_panel(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    await hass.async_block_till_done(wait_background_tasks=False)
    assert hass.states.get(entity_id(hass, "select", "oauth_task_select")).state == "no_tasks"


async def test_the_token_watcher_outlives_a_refused_refresh(
    hass: HomeAssistant, cloud_entry: MockConfigEntry
) -> None:
    """Signing in again does not reload the entry, so nothing else restarts the watcher."""
    runtime = hass.data[DOMAIN][cloud_entry.entry_id]
    sdk = runtime["sdk"]
    shutdown_event = asyncio.Event()
    auth = Mock(access_token="token", should_refresh_token=Mock(return_value=True))
    auth.seconds_until_expiry.side_effect = lambda: shutdown_event.set() or 1
    with (
        patch.object(sdk, "auth_manager", auth),
        patch.object(sdk, "sync_oauth_token", AsyncMock()) as sync,
        patch.object(token_refresh, "async_request_reauth", AsyncMock()) as reauth,
        patch.object(token_refresh, "resume_cloud_after_token_refresh", AsyncMock()),
        patch.object(
            token_refresh, "async_get_oauth_session", AsyncMock(return_value=(Mock(), Mock()))
        ),
        patch.object(
            token_refresh,
            "async_get_pkce_token_dict",
            AsyncMock(side_effect=[AuthenticationError("refused"), TOKEN]),
        ),
        patch.object(token_refresh.asyncio, "sleep", AsyncMock()),
    ):
        await token_refresh.run_token_refresh_watcher(
            hass, cloud_entry, sdk, runtime["coordinator"], shutdown_event=shutdown_event
        )

    reauth.assert_awaited_once()
    sync.assert_awaited_once()
