"""Track per-device entities for dynamic SSE add/remove."""
from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

EntityFactory = Callable[[str], list[Entity]]


def track_entity_registry(
    hass: HomeAssistant, entry_id: str, registry: DeviceEntityRegistry
) -> None:
    """Remember a platform registry so it can be torn down on config entry unload."""
    hass.data[DOMAIN][entry_id].setdefault("entity_registries", []).append(registry)


def setup_device_platform(
    hass: HomeAssistant,
    entry_id: str,
    coordinator: MammotionDataUpdateCoordinator,
    factory: EntityFactory,
    async_add_entities: AddEntitiesCallback,
    *,
    update_before_add: bool = False,
) -> DeviceEntityRegistry:
    """Register listeners, track the registry, and add entities for all known devices."""
    registry = DeviceEntityRegistry(
        coordinator,
        factory,
        async_add_entities,
        update_before_add=update_before_add,
    )
    registry.setup_listeners()
    track_entity_registry(hass, entry_id, registry)
    device_ids = list(coordinator.devices)
    if not coordinator.is_local:
        # Cloud mode: only mowers that are online get entities. An offline (or not yet
        # known) mower would otherwise create ~27 entities each and flood the frontend
        # WebSocket with registry events (4096 pending messages closes the connection).
        # Local mode keeps every device: entities already exist there and its online flag
        # only comes up once the mower's own socket connects.
        online_ids = coordinator.online_device_ids()
        device_ids = [device_id for device_id in device_ids if device_id in online_ids]
    async_add_entities(
        [
            entity
            for device_id in device_ids
            for entity in registry.entities_for_device(device_id)
        ],
        update_before_add=update_before_add,
    )
    return registry


def register_online_device_entities(
    hass: HomeAssistant, entry_id: str
) -> list[str]:
    """Cloud mode: create entities for mowers that came online after setup."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry_id) or {}
    coordinator = entry_data.get("coordinator")
    registries = [
        registry
        for registry in entry_data.get("entity_registries") or []
        if registry.active
    ]
    if coordinator is None or coordinator.is_local or not registries:
        return []
    added: list[str] = []
    for device_id in sorted(coordinator.online_device_ids()):
        if all(registry.has_device(device_id) for registry in registries):
            continue
        for registry in registries:
            registry.add_device(device_id)
        added.append(device_id)
    return added


async def async_register_online_device_entities(
    hass: HomeAssistant, entry: ConfigEntry
) -> list[str]:
    """Register entities for newly online mowers and place them in the registry order.

    Runs from the switch-dialog refresh in the background: a mower that was offline at
    setup has no entities, and the dialog is the reliable trigger that re-reads every
    mower's details.
    """
    added = register_online_device_entities(hass, entry.entry_id)
    if not added:
        return added
    from .entity_order import async_align_entity_order

    await async_align_entity_order(hass, entry.entry_id)
    _LOGGER.info(
        "Created entities for %d mower(s) that came online: %s",
        len(added),
        ", ".join(added),
    )
    return added


class DeviceEntityRegistry:
    """Register platform entities per device and remove them when the device is deleted."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        factory: EntityFactory,
        async_add_entities: AddEntitiesCallback,
        *,
        update_before_add: bool = False,
    ) -> None:
        self._coordinator = coordinator
        self._factory = factory
        self._async_add_entities = async_add_entities
        self._update_before_add = update_before_add
        self._entities_by_device: dict[str, list[Entity]] = {}
        self._listeners_registered = False

    def setup_listeners(self) -> None:
        """Wire SSE add/remove/online callbacks on the coordinator."""
        if self._listeners_registered:
            return
        self._coordinator.register_new_device_listener(self.add_device)
        self._coordinator.register_remove_device_listener(self.remove_device)
        # Cloud mode skips devices that were offline at setup, so an online flip is the
        # second chance to create their entities (add_device is idempotent).
        self._coordinator.register_online_listener(self.add_device)
        self._listeners_registered = True

    def teardown(self) -> None:
        """Unregister SSE callbacks when the platform or config entry unloads."""
        if not self._listeners_registered:
            return
        self._coordinator.unregister_new_device_listener(self.add_device)
        self._coordinator.unregister_remove_device_listener(self.remove_device)
        self._coordinator.unregister_online_listener(self.add_device)
        self._listeners_registered = False

    @property
    def active(self) -> bool:
        """Whether this registry is still wired to the coordinator."""
        return self._listeners_registered

    def has_device(self, device_id: str) -> bool:
        """Whether entities were already built for this device on this platform."""
        return device_id in self._entities_by_device

    @property
    def device_ids(self) -> set[str]:
        """Devices this platform actually shows.

        The cloud push subscription is narrowed to these: a mower without entities
        (offline in cloud mode) only costs a per-device property subscription and a
        ``material/fetch`` call at every startup.
        """
        return set(self._entities_by_device)

    def entities_for_device(self, device_id: str) -> list[Entity]:
        """Build and remember entities for one device without adding to HA yet."""
        entities = self._factory(device_id)
        self._entities_by_device[device_id] = entities
        return entities

    def add_device(self, device_id: str) -> None:
        """Create and register entities when SSE discovers a new device."""
        if device_id in self._entities_by_device:
            return
        if not self._coordinator.is_local:
            # Cloud mode: the same online rule as setup. A newly bound mower that SSE
            # reports while still offline waits for its online flip or the dialog refresh.
            store = self._coordinator.get_device_store(device_id)
            if not isinstance(store, dict) or store.get("online") is not True:
                return
        entities = self.entities_for_device(device_id)
        self._async_add_entities(entities, update_before_add=self._update_before_add)
        # The mower now has entities, so the push subscription must cover it as well;
        # otherwise its attributes only arrive at the next periodic renewal.
        self._coordinator.schedule_subscription_sync()

    def remove_device(self, device_id: str) -> None:
        """Remove platform entities when a device is deleted from the account."""
        for entity in self._entities_by_device.pop(device_id, []):
            self._coordinator.hass.async_create_task(entity.async_remove())
