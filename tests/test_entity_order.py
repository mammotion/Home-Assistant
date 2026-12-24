"""Ordering entities as they are registered."""

import threading
from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from .conftest import DOMAIN, INTEGRATION, MOWER, MOWER_NAME


def _register(hass: HomeAssistant, entry: MockConfigEntry, key: str, object_id: str) -> str:
    """An entity from a version before the fixed ids."""
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, MOWER)}, name=MOWER_NAME
    )
    return (
        er.async_get(hass)
        .async_get_or_create(
            "sensor",
            DOMAIN,
            f"{MOWER}_{key}",
            config_entry=entry,
            device_id=device.id,
            object_id_base=object_id,
        )
        .entity_id
    )


async def test_registry_events_are_handled_on_the_event_loop(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    threads: list[int] = []
    with patch(
        f"{INTEGRATION}.entity_order.async_call_later",
        side_effect=lambda *_: threads.append(threading.get_ident()) or (lambda: None),
    ):
        _register(hass, entry, "late", "late")
        await hass.async_block_till_done()

    assert threads == [threading.get_ident()]
