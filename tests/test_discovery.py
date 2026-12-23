"""Finding mowers on the local network."""

from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.core import HomeAssistant
from zeroconf import ServiceStateChange
from zeroconf._services import Signal

from custom_components.mammotion.config_flow import async_discover_local_mowers

from .conftest import INTEGRATION, MOWER_NAME


async def test_an_announced_mower_is_found(hass: HomeAssistant) -> None:
    def browser(zeroconf: MagicMock, service_type: str, handlers: list, **_: object) -> MagicMock:
        signal = Signal()
        signal.registration_interface.register_handler(handlers[0])
        signal.fire(  # the arguments zeroconf's own browser sends
            zeroconf=zeroconf,
            service_type=service_type,
            name=f"{MOWER_NAME}.{service_type}",
            state_change=ServiceStateChange.Added,
        )
        return MagicMock(async_cancel=AsyncMock())

    info = MagicMock(async_request=AsyncMock(), properties={}, port=7681)
    info.parsed_addresses.return_value = ["192.168.1.9"]
    with (
        patch(f"{INTEGRATION}.config_flow.AsyncServiceBrowser", browser),
        patch(f"{INTEGRATION}.config_flow.AsyncServiceInfo", return_value=info),
    ):
        found = await async_discover_local_mowers(hass, timeout=0.2)

    assert found == [{"device_name": MOWER_NAME, "host": "192.168.1.9"}]
