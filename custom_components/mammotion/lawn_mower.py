"""Official Home Assistant lawn_mower platform for Mammotion.

Standard control entry for start / pause / dock. unique_id always uses the
cloud device_id; Local transport must not change HA identifiers.
"""
from __future__ import annotations

from homeassistant.components.lawn_mower import (
    LawnMowerActivity,
    LawnMowerEntity,
    LawnMowerEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from robotmower_sdk import MammotionSDK

from .command_dispatch import async_execute_device_command, raise_if_firmware_upgrading
from .const import DOMAIN, ENTITY_KEY_LAWN_MOWER
from .coordinator import MammotionDataUpdateCoordinator
from .entity import MammotionEntity
from .firmware_upgrade import is_firmware_upgrading
from .lawn_mower_activity import lawn_mower_activity_from_store
from .platform_registry import setup_device_platform
from .device_capabilities import mower_family


def _lawn_mowers_for_device(
    coordinator: MammotionDataUpdateCoordinator,
    sdk: MammotionSDK,
    device_id: str,
) -> list[MammotionLawnMowerEntity]:
    return [MammotionLawnMowerEntity(coordinator, sdk, device_id)]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MammotionDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    sdk: MammotionSDK = hass.data[DOMAIN][entry.entry_id]["sdk"]
    setup_device_platform(
        hass,
        entry.entry_id,
        coordinator,
        lambda device_id: _lawn_mowers_for_device(coordinator, sdk, device_id),
        async_add_entities,
        update_before_add=True,
    )


class MammotionLawnMowerEntity(MammotionEntity, LawnMowerEntity):
    """Core lawn mower entity: activity plus start / pause / dock."""

    _attr_has_entity_name = True
    _attr_translation_key = ENTITY_KEY_LAWN_MOWER
    _attr_supported_features = (
        LawnMowerEntityFeature.START_MOWING
        | LawnMowerEntityFeature.PAUSE
        | LawnMowerEntityFeature.DOCK
    )

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        sdk: MammotionSDK,
        device_id: str,
    ) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_LAWN_MOWER)
        self.sdk = sdk

    @property
    def unique_id(self) -> str:
        """Cloud device_id; Local connections must not rewrite this."""
        return f"{self.device_id}_{ENTITY_KEY_LAWN_MOWER}"

    @property
    def available(self) -> bool:
        """Stay available while registered so job history is still shown offline."""
        return super().available and not self.coordinator.is_device_unbound(self.device_id)

    @property
    def supported_features(self) -> int:
        """Hide actions while the firmware is being updated."""
        if is_firmware_upgrading(self.get_device_data()):
            return 0
        return self._attr_supported_features

    @property
    def activity(self) -> LawnMowerActivity | None:
        return lawn_mower_activity_from_store(self.get_device_data())

    @property
    def extra_state_attributes(self):
        # The lawn mower is the device's main entity, so the per-mower connection state lives here only.
        attrs = {
            **self.device_diagnostic_attributes(),
            "mower_family": mower_family(self.coordinator, self.device_id),
        }
        store = self.get_device_data() or {}
        attrs["cloud_device_id"] = self.device_id
        attrs["connection_mode"] = "local" if self.coordinator.is_local else "cloud"
        attrs["work_report_summary_status"] = store.get("work_report_summary_status") or ""
        summary = store.get("work_report_summary")
        if isinstance(summary, dict):
            attrs["work_report_summary"] = summary
        # One list only: the latest report used to be repeated as cloud_work_report.
        history = store.get("cloud_work_reports")
        reports = (
            [item for item in history if isinstance(item, dict)][:3]
            if isinstance(history, list)
            else []
        )
        report = store.get("cloud_work_report")
        if not reports and isinstance(report, dict):
            reports = [report]
        if reports:
            attrs["cloud_work_reports"] = reports
        return attrs

    async def async_start_mowing(self) -> None:
        """Start mowing, or resume when the current activity is paused."""
        raise_if_firmware_upgrading(self.coordinator, self.device_id)
        if self.activity == LawnMowerActivity.PAUSED:
            awaitable = self.sdk.resume_mowing(self.device_id)
            operation = "resume mowing"
        else:
            from .work_parameters import async_immediate_start_parameters

            try:
                params = await async_immediate_start_parameters(self.coordinator, self.device_id)
            except ValueError as err:
                from .error_messages import mapped_error

                raise mapped_error(HomeAssistantError, self.hass, err) from err
            awaitable = self.sdk.start_mowing(self.device_id, **params)
            operation = "start mowing"
        await async_execute_device_command(
            self.coordinator,
            self.device_id,
            awaitable,
            timeout=15.0,
            operation=operation,
            reauth_reason="lawn_mower_auth",
        )

    async def async_pause(self) -> None:
        await async_execute_device_command(
            self.coordinator,
            self.device_id,
            self.sdk.pause_mowing(self.device_id),
            timeout=10.0,
            operation="pause mowing",
            reauth_reason="lawn_mower_auth",
        )

    async def async_dock(self) -> None:
        await async_execute_device_command(
            self.coordinator,
            self.device_id,
            self.sdk.return_to_dock(self.device_id),
            timeout=12.0,
            operation="return to dock",
            reauth_reason="lawn_mower_auth",
        )
