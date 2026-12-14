"""Base entity class for Mammotion SDK integration."""
from __future__ import annotations

import re
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.button import ButtonEntity
from homeassistant.components.device_tracker import TrackerEntity
from homeassistant.components.lawn_mower import LawnMowerEntity
from homeassistant.components.number import NumberEntity
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify
from robotmower_sdk import DeviceInfo as MammotionSdkDeviceInfo

from .const import ENTITY_OBJECT_IDS, ha_device_identifiers
from .coordinator import MammotionDataUpdateCoordinator
from .utils import is_meaningful_nickname

_NONE_SUFFIX_RE = re.compile(r"\s*(\([Nn]one\)|[Nn]one)\s*$")


def compute_device_display_name(device_info: MammotionSdkDeviceInfo) -> str:
    """Normalize device name once at entity creation."""
    device_name = _NONE_SUFFIX_RE.sub("", device_info.device_name or "")

    nickname = str(getattr(device_info, "nickname", "") or "").strip()
    if is_meaningful_nickname(nickname):
        nickname_suffix = f" ({nickname})"
        if device_name.endswith(nickname_suffix):
            device_name = device_name[: -len(nickname_suffix)]
        elif device_name.endswith(f" {nickname}"):
            device_name = device_name[: -len(f" {nickname}")]

    return device_name.strip()


def get_device_sw_version(
    store: dict[str, Any] | None, device_info: MammotionSdkDeviceInfo
) -> str | None:
    """Firmware shown on the HA device and the diagnostic Version sensor."""
    for candidate in (
        (store or {}).get("version"),
        getattr(device_info, "firmware_version", None),
    ):
        if candidate not in (None, "", "Unknown"):
            return str(candidate)
    return None


def get_device_model(
    store: dict[str, Any] | None, device_info: MammotionSdkDeviceInfo
) -> str | None:
    """Return model with REST state preferred over discovery data."""
    model = (store or {}).get("model")
    if model not in (None, "", "Unknown"):
        return str(model)
    fallback = getattr(device_info, "model", None)
    return str(fallback) if fallback not in (None, "", "Unknown") else None


def get_device_icon(
    store: dict[str, Any] | None, device_info: MammotionSdkDeviceInfo
) -> str | None:
    """Return the detail product image. The list icon on ``device_info`` is not used."""
    del device_info
    icon = (store or {}).get("device_icon")
    if icon not in (None, ""):
        return str(icon)
    return None


# Checked in order: TrackerEntity and LawnMowerEntity must win over generic bases.
_ENTITY_DOMAINS: tuple[tuple[type, str], ...] = (
    (LawnMowerEntity, "lawn_mower"),
    (TrackerEntity, "device_tracker"),
    (BinarySensorEntity, "binary_sensor"),
    (SensorEntity, "sensor"),
    (ButtonEntity, "button"),
    (SelectEntity, "select"),
    (NumberEntity, "number"),
)


def entity_object_id(device_name: str | None, entity_key: str) -> str | None:
    """Object id from the mower serial name and the entity key, e.g. ``yuka_mv882223_battery``.

    The registry would otherwise build it from the device name plus the translated entity
    name at first registration, so ids changed with the nickname, the HA language and the
    name wording. None when the key or the device name is unknown.
    """
    if entity_key not in ENTITY_OBJECT_IDS:
        return None
    prefix = slugify(device_name or "")
    if not prefix or prefix == "unknown":
        return None
    suffix = ENTITY_OBJECT_IDS[entity_key]
    return f"{prefix}_{suffix}" if suffix else prefix


class MammotionEntity(CoordinatorEntity[MammotionDataUpdateCoordinator]):
    """Base class for Mammotion entities."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        device_id: str,
        entity_key: str,
    ) -> None:
        super().__init__(coordinator)
        if device_id not in coordinator.devices:
            raise ValueError(f"Device {device_id} not found in coordinator devices")
        self.device_id = device_id
        self.entity_key = entity_key
        self._device_info = coordinator.devices[device_id]
        self._display_name = compute_device_display_name(self._device_info)
        self._ha_device_info_key = self._current_ha_device_info_key()
        self._ha_device_info = self._build_ha_device_info()
        # Only a suggestion: HA uses it on first registration and keeps the registry id afterwards.
        domain = next(
            (name for base, name in _ENTITY_DOMAINS if isinstance(self, base)), None
        )
        object_id = entity_object_id(self._display_name, entity_key)
        if domain and object_id:
            self.entity_id = f"{domain}.{object_id}"

    def _current_ha_device_info_key(self) -> tuple[str, str | None, str | None]:
        device = self.coordinator.devices.get(self.device_id)
        name = (
            compute_device_display_name(device)
            if device is not None
            else self._display_name
        )
        store = self.get_device_data()
        sw_version = get_device_sw_version(store, self._device_info)
        display_model = get_device_model(store, self._device_info)
        return (name, sw_version, display_model)

    def _build_ha_device_info(self) -> DeviceInfo:
        name, sw_version, model = self._ha_device_info_key
        return DeviceInfo(
            identifiers=ha_device_identifiers(self.device_id),
            name=name,
            manufacturer="Mammotion",
            model=model,
            sw_version=sw_version,
        )

    def refresh_ha_device_info(self) -> None:
        """Rebuild cached DeviceInfo after nickname or firmware changes."""
        key = self._current_ha_device_info_key()
        if key == self._ha_device_info_key:
            return
        self._ha_device_info_key = key
        self._ha_device_info = self._build_ha_device_info()

    @property
    def device_info(self) -> DeviceInfo:
        return self._ha_device_info

    @property
    def unique_id(self) -> str:
        return f"{self.device_id}_{self.entity_key}"

    @property
    def available(self) -> bool:
        """Registered devices stay available; offline is reflected in sensor states."""
        return self.device_id in self.coordinator.devices

    def device_diagnostic_attributes(self) -> dict[str, Any]:
        """Per-mower connection and command state.

        Only the lawn_mower entity exposes these. On every entity they cluttered the
        attribute list and every change of one of them re-fired state triggers on all of them.
        """
        attrs: dict[str, Any] = {}
        rest_error = self.coordinator.rest_error_for_device(self.device_id)
        if rest_error:
            attrs["last_rest_error"] = rest_error
        command_error = self.coordinator.command_error_for_device(self.device_id)
        if command_error:
            attrs["last_command_error"] = command_error
        attrs["device_unbound"] = self.coordinator.is_device_unbound(self.device_id)
        attrs["live_connect_pending"] = self.coordinator.live_connect_pending_for(self.device_id)
        upgrade = self.get_device_data("firmware_upgrade")
        if isinstance(upgrade, dict):
            attrs["firmware_upgrade"] = dict(upgrade)
        return attrs

    def is_device_online(self) -> bool:
        """Whether the device is known to be reachable for live control."""
        if self.device_id not in self.coordinator.devices:
            return False
        online = self.get_device_data("online")
        return online is True

    def get_device_data(self, key: str | None = None) -> Any:
        """Read device state from the coordinator store (SSE + REST merged)."""
        if self.device_id not in self.coordinator.devices:
            return None if key is not None else {}
        store = self.coordinator.ensure_device_store(self.device_id)
        if key is None:
            return store
        return store.get(key)

    def _handle_coordinator_update(self) -> None:
        if not self.coordinator.should_handle_update(self.device_id):
            return
        if self._current_ha_device_info_key() != self._ha_device_info_key:
            self.refresh_ha_device_info()
        super()._handle_coordinator_update()
