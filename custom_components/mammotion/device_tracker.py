"""Device tracker platform — SSE pushType 8 coordinates."""
from __future__ import annotations

import json
from typing import Any

from homeassistant.components.device_tracker import SourceType
from homeassistant.components.device_tracker import TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, ENTITY_KEY_DEVICE_TRACKER
from .coordinator import MammotionDataUpdateCoordinator
from .entity import MammotionEntity
from .platform_registry import setup_device_platform
from .utils import safe_float


def _valid_coordinate_pair(latitude: float | None, longitude: float | None) -> bool:
    if latitude is None or longitude is None:
        return False
    if latitude == 0 and longitude == 0:
        return False
    return -90 <= latitude <= 90 and -180 <= longitude <= 180


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MammotionDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    setup_device_platform(
        hass,
        entry.entry_id,
        coordinator,
        lambda device_id: [MammotionDeviceTracker(coordinator, device_id)],
        async_add_entities,
        update_before_add=True,
    )


class MammotionDeviceTracker(MammotionEntity, TrackerEntity):
    """GPS tracker fed by SSE coordinate push (pushType 8)."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_DEVICE_TRACKER)
        self._attr_has_entity_name = True
        self._attr_translation_key = "device_tracker"
        # Not diagnostic: zone triggers (home / not_home) are the point of a tracker,
        # and diagnostic entities are hidden in the automation editor's entity list.
        self._cached_coordinates = self._read_coordinates()

    @property
    def available(self) -> bool:
        return super().available and self.get_device_data("online") is True

    @property
    def source_type(self) -> SourceType:
        return SourceType.GPS

    def _read_coordinates(self) -> tuple[float | None, float | None]:
        latitude = safe_float(self.get_device_data("latitude"))
        longitude = safe_float(self.get_device_data("longitude"))
        if not _valid_coordinate_pair(latitude, longitude):
            return None, None
        return latitude, longitude

    @property
    def latitude(self) -> float | None:
        return self._cached_coordinates[0]

    @property
    def longitude(self) -> float | None:
        return self._cached_coordinates[1]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        map_hash = self.get_device_data("map_hash") or {}
        map_files = self.get_device_data("map_files") or {}
        payload = {
            "hash": map_hash,
            "files": {
                str(kind): {
                    "resource_id": value.get("resource_id"),
                    "md5": value.get("md5"),
                }
                for kind, value in map_files.items()
                if isinstance(value, dict)
            },
        }
        # After a cloud map finishes downloading in the background, this revision makes an already open panel load the map again.
        cloud_revision = self.get_device_data("cloud_map_revision")
        local_revision = self.get_device_data("local_map_revision")
        if local_revision:
            payload["local"] = local_revision
        if cloud_revision:
            payload["cloud"] = cloud_revision
        map_revision = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        # latitude / longitude are added by TrackerEntity itself. The rest is map-frame
        # position data the panel draws from.
        return {
            "device_id": self.device_id,
            "local_x": safe_float(self.get_device_data("local_x")),
            "local_y": safe_float(self.get_device_data("local_y")),
            "local_heading": safe_float(self.get_device_data("local_heading")),
            "local_zone_hash": (
                None
                if self.get_device_data("local_zone_hash") is None
                else str(self.get_device_data("local_zone_hash"))
            ),
            "local_job_zone_hashes": [
                str(item)
                for item in (self.get_device_data("local_job_zone_hashes") or [])
                if str(item).strip() not in ("", "0")
            ],
            "map_revision": map_revision,
        }

    def _handle_coordinator_update(self) -> None:
        if not self.coordinator.should_handle_update(self.device_id):
            return
        self._cached_coordinates = self._read_coordinates()
        super()._handle_coordinator_update()
