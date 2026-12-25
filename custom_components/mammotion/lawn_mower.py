"""Official Home Assistant lawn_mower platform for Mammotion.

Standard control entry for start / pause / dock / stop. unique_id always uses the
cloud device_id; Local transport must not change HA identifiers.
"""
from __future__ import annotations

import asyncio

from homeassistant.components.lawn_mower import (
    LawnMowerActivity,
    LawnMowerEntity,
    LawnMowerEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback, async_get_current_platform

from robotmower_sdk import MammotionSDK

from .command_dispatch import async_execute_device_command, raise_if_firmware_upgrading
from .const import DOMAIN, ENTITY_KEY_LAWN_MOWER, SERVICE_CANCEL_JOB
from .coordinator import MammotionDataUpdateCoordinator
from .entity import MammotionEntity
from .error_messages import localized_exception
from .firmware_upgrade import is_firmware_upgrading
from .lawn_mower_activity import NO_JOB_ACTIVITIES, lawn_mower_activity_from_store
from .platform_registry import setup_device_platform
from .device_capabilities import mower_family

# How long the mower may take to report that it stopped moving.
_STOPPED_TIMEOUT_SECONDS = 60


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
    async_get_current_platform().async_register_entity_service(
        SERVICE_CANCEL_JOB, {}, "async_stop"
    )


class MammotionLawnMowerEntity(MammotionEntity, LawnMowerEntity):
    """Core lawn mower entity: activity plus start / pause / dock / stop."""

    _attr_has_entity_name = True
    _attr_translation_key = ENTITY_KEY_LAWN_MOWER
    _attr_supported_features = (
        LawnMowerEntityFeature.START_MOWING
        | LawnMowerEntityFeature.PAUSE
        | LawnMowerEntityFeature.DOCK
        # lawn_mower.stop is new in Home Assistant 2026.10; older versions use mammotion.cancel_job.
        | getattr(LawnMowerEntityFeature, "STOP", 0)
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

    async def async_stop(self) -> None:
        """Cancel the current job without sending the mower to the dock.

        A job can only be ended while the mower is paused, so stop it moving first.
        """
        if self.activity is None:
            raise localized_exception(HomeAssistantError, self.hass, "offline")
        if self.activity == LawnMowerActivity.MOWING:
            await self.async_pause()
            await self._async_wait_until_stopped()
        elif self.activity == LawnMowerActivity.RETURNING:
            await async_execute_device_command(
                self.coordinator,
                self.device_id,
                self.sdk.cancel_return_to_dock(self.device_id),
                timeout=10.0,
                operation="cancel return to dock",
                reauth_reason="lawn_mower_auth",
            )
            await self._async_wait_until_stopped()
        if self.activity in NO_JOB_ACTIVITIES:
            # Docked or in standby: there is no job left to end.
            return
        await async_execute_device_command(
            self.coordinator,
            self.device_id,
            self.sdk.end_current_job(self.device_id),
            timeout=10.0,
            operation="end current job",
            reauth_reason="lawn_mower_auth",
        )

    async def _async_wait_until_stopped(self) -> None:
        """Wait until the mower reports that it is paused or in standby."""
        stopped = asyncio.Event()

        @callback
        def _check() -> None:
            if self.activity == LawnMowerActivity.PAUSED or self.activity in NO_JOB_ACTIVITIES:
                stopped.set()

        remove_listener = self.coordinator.async_add_listener(_check)
        try:
            _check()
            async with asyncio.timeout(_STOPPED_TIMEOUT_SECONDS):
                await stopped.wait()
        except TimeoutError as err:
            raise localized_exception(HomeAssistantError, self.hass, "timeout") from err
        finally:
            remove_listener()
