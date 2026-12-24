"""Starting the local connection to a mower."""

import asyncio
from collections.abc import Generator
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import ConnectionError as SDKConnectionError

from custom_components.mammotion import runtime_local
from custom_components.mammotion.const import PLATFORMS
from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

from .conftest import (
    INTEGRATION,
    MOWER,
    FakeClient,
    set_up,
)

RUNTIME = f"{INTEGRATION}.runtime_local"


def _status(coordinator: MammotionDataUpdateCoordinator, device_id: str) -> str | None:
    return coordinator.device_data[device_id].get("local_connection_status")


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
            f"{RUNTIME}.async_local_tls_config",
            AsyncMock(return_value=SimpleNamespace(ssl_context=Mock())),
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


def _platforms(hass: HomeAssistant, entry: MockConfigEntry) -> set[str]:
    return {
        item.domain
        for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    }


async def test_manual_setup_loads_while_the_mower_is_unreachable(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(
        config_entry, data={**config_entry.data, "local_manual_setup": True}
    )
    with (
        patch(f"{INTEGRATION}.runtime_local.start_local_websockets", AsyncMock()),
        patch.object(MammotionSDK, "wait_for_local_api_connected", AsyncMock(return_value=False)),
    ):
        await set_up(hass, config_entry)

    assert _platforms(hass, config_entry) == set(PLATFORMS)
    await hass.config_entries.async_unload(config_entry.entry_id)
