"""Local mode with one connected and one unconnected mower."""

import asyncio
from collections.abc import Generator
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import ConnectionError as SDKConnectionError

from custom_components.mammotion import runtime_local
from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import DOMAIN, INTEGRATION, MOWER, OTHER, OTHER_NAME, FakeClient, entity_id

RUNTIME = f"{INTEGRATION}.runtime_local"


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


@pytest.fixture
def local_start(coordinator: MammotionDataUpdateCoordinator) -> Generator[SimpleNamespace]:
    """The certificate and connection calls of a local start; a success registers a client."""

    async def _connect(*_args: object, device_id: str, **_kwargs: object) -> None:
        coordinator.sdk._local_clients[device_id] = FakeClient()

    sleep = asyncio.sleep
    delays: list[float] = []

    async def _no_wait(delay: float) -> None:
        delays.append(delay)
        await sleep(0)

    with (
        patch(f"{RUNTIME}.guess_lan_ipv4", return_value="192.168.1.2"),
        patch(
            f"{RUNTIME}.async_local_tls_config", AsyncMock(return_value=SimpleNamespace(ssl_context=Mock()))
        ) as certificate,
        patch.object(MammotionSDK, "start_local_api", AsyncMock(side_effect=_connect)) as connect,
        patch(f"{RUNTIME}.asyncio.sleep", _no_wait),
    ):
        yield SimpleNamespace(certificate=certificate, connect=connect, delays=delays)


@pytest.mark.parametrize(
    "error", [ConfigEntryNotReady("cloud down"), TimeoutError(), SDKConnectionError("cloud down")]
)
async def test_a_failed_start_is_retried_until_the_mower_connects(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    local_start: SimpleNamespace,
    error: Exception,
) -> None:
    tls = local_start.certificate.return_value
    local_start.certificate.side_effect = [error, error, error, tls]

    await runtime_local.async_start_local_websockets_safe(hass, coordinator.sdk, coordinator)
    assert _status(coordinator, MOWER) == "disconnected"
    await hass.async_block_till_done(wait_background_tasks=True)

    assert _status(coordinator, MOWER) == "connected"
    assert [delay for delay in local_start.delays if delay >= 30] == [30, 60, 120]
    assert not coordinator.local_start_retries


async def test_the_retry_ends_with_the_entry(
    hass: HomeAssistant, entry: MockConfigEntry, coordinator: MammotionDataUpdateCoordinator
) -> None:
    with patch(f"{RUNTIME}.start_local_websockets", AsyncMock(side_effect=ConfigEntryNotReady)):
        await runtime_local.async_start_local_websockets_safe(hass, coordinator.sdk, coordinator)
        assert coordinator.local_start_retries == {MOWER}

        await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()

    assert not coordinator.local_start_retries


async def test_a_refused_start_is_not_retried(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    local_start: SimpleNamespace,
) -> None:
    local_start.connect.side_effect = RuntimeError("ticket refused")

    await runtime_local.async_start_local_websockets_safe(hass, coordinator.sdk, coordinator)

    assert _status(coordinator, MOWER) == "failed"
    assert not coordinator.local_start_retries


async def test_a_failed_panel_switch_keeps_the_refreshed_token(
    hass: HomeAssistant, entry: MockConfigEntry, coordinator: MammotionDataUpdateCoordinator
) -> None:
    before = {key: value for key, value in entry.data.items() if key != "token"}
    fresh = {"access_token": "new", "refresh_token": "r2", "expires_at": 9e9}

    async def _start(*_args: object, device_ids: list[str], **_kwargs: object) -> bool:
        hass.config_entries.async_update_entry(entry, data={**entry.data, "token": fresh})
        coordinator.update_local_connection_status(device_ids[0], "failed")
        return True

    with (
        patch(f"{RUNTIME}.async_start_local_websockets_safe", _start),
        pytest.raises(RuntimeError),
    ):
        await runtime_local.async_switch_panel_local_device(
            hass,
            entry,
            {"device_id": OTHER, "device_name": OTHER_NAME, "host": "192.168.1.8"},
            client_ip="192.168.1.2",
        )

    assert entry.data == {**before, "token": fresh}
