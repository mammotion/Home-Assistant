"""A whole config entry with the cloud and the mowers mocked at the SDK's edge."""

from collections.abc import AsyncGenerator, Coroutine, Generator
from contextlib import ExitStack
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

# Import the repo's package before Home Assistant's loader imports
# ``custom_components`` from the test plugin's config directory.
import custom_components  # noqa: F401
import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import AuthenticationError
from robotmower_sdk.core.models import DeviceInfo

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator

DOMAIN = "mammotion"
INTEGRATION = f"custom_components.{DOMAIN}"
MOWER = "dev1"
MOWER_NAME = "Luba-VSLKJX"
OTHER = "dev2"
OTHER_NAME = "Yuka-MV88222"
TOKEN = {"access_token": "token", "refresh_token": "r", "expires_at": 9e9}


class FakeClient:
    """One mower's local session as the SDK sees it."""

    session_held = login_required = connect_failed = False
    last_auth_error_code = lan_ticket_product_key = None

    def __init__(self, *, connected: bool = True) -> None:
        self.running = True
        self.connected = connected
        self.sent: list[dict[str, Any]] = []

    async def send_json(self, payload: dict[str, Any]) -> None:
        self.sent.append(payload)

    async def wait_until_connected(self, timeout: float) -> bool:
        return self.connected

    def wait_failure_message(self) -> str:
        return "unreachable"

    def set_sink(self, sink: object) -> None:
        pass

    async def stop(self) -> None:
        self.running = self.connected = False


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(
    enable_custom_integrations: None, mock_async_zeroconf: None
) -> None:
    """Load this repo's integration; zeroconf is a manifest dependency and would open sockets."""


async def _no_account_snapshot(*requests: Coroutine[Any, Any, Any]) -> tuple[None, None]:
    """The cloud device list is unavailable, so setup uses the mower stored in the entry."""
    for request in requests:
        request.close()
    return None, None


@pytest.fixture(autouse=True)
def sdk_edge(hass: HomeAssistant, tmp_path: Path) -> Generator[None]:
    """No request leaves the test, and all files go to a temporary config directory."""
    hass.config.config_dir = str(tmp_path)
    with ExitStack() as stack:
        for name, result in (
            ("login_by_pkce_token", True),
            ("get_device_details", {}),
            ("get_device_plans", []),
            ("discover_devices", []),
            ("start_sse_listening", None),
            ("wait_for_sse_connected", True),
            ("start_property_subscription", True),
            ("renew_property_subscription", True),
        ):
            stack.enter_context(
                patch.object(MammotionSDK, name, AsyncMock(return_value=result))
            )
        for name, result in (
            ("panel.register_panel", None),
            ("async_refresh_error_descriptions", None),
            ("cloud_work_reports.load_local_work_report_baseline", None),
        ):
            stack.enter_context(patch(f"{INTEGRATION}.{name}", AsyncMock(return_value=result)))
        stack.enter_context(
            patch(f"{INTEGRATION}._async_load_account_snapshot", _no_account_snapshot)
        )
        yield


@pytest.fixture
def config_entry(hass: HomeAssistant) -> MockConfigEntry:
    """A Local mode entry that is not set up yet."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Mammotion Local",
        data={
            "auth_type": "oauth_pkce",
            "auth_implementation": DOMAIN,
            "connection_mode": "local",
            "token": TOKEN,
            "local_device_id": MOWER,
            "local_device_name": MOWER_NAME,
            "local_device_host": "192.168.1.9",
        },
    )
    entry.add_to_hass(hass)
    return entry


async def set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED


@pytest.fixture
async def entry(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> AsyncGenerator[MockConfigEntry]:
    """The entry set up in Local mode; the mower itself is not connected."""
    with patch(f"{INTEGRATION}.async_start_local_websockets_safe", AsyncMock(return_value=True)):
        await set_up(hass, config_entry)
        yield config_entry
        await hass.config_entries.async_unload(config_entry.entry_id)
        await hass.async_block_till_done()


@pytest.fixture
def coordinator(hass: HomeAssistant, entry: MockConfigEntry) -> MammotionDataUpdateCoordinator:
    return hass.data[DOMAIN][entry.entry_id]["coordinator"]


@pytest.fixture
async def two_mowers(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> FakeClient:
    """A second mower is registered, but only the first one has a session. Returns that session."""
    await coordinator.async_add_discovered_device(
        coordinator.sdk.register_local_device(OTHER, OTHER_NAME, "192.168.1.8")
    )
    client = FakeClient()
    coordinator.sdk._local_clients[MOWER] = coordinator.sdk._local_client = client
    for device_id in (MOWER, OTHER):
        coordinator.device_data[device_id]["online"] = True
        coordinator.async_notify_entities(device_id)
    await hass.async_block_till_done()
    return client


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


def entity_id(hass: HomeAssistant, platform: str, key: str, mower: str = MOWER) -> str:
    found = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{mower}_{key}")
    assert found, key
    return found
