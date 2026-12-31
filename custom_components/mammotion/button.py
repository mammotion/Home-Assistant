"""Button platform for Mammotion SDK integration.

Only commands that lawn_mower has no action for. Standard start / pause / dock / resume
live on lawn_mower (start resumes when paused).
"""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Awaitable
from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from robotmower_sdk import MammotionSDK

from .command_dispatch import async_execute_device_command
from .const import (
    BUTTON_END_CURRENT_JOB,
    BUTTON_CANCEL_RETURN_TO_DOCK,
    BUTTON_START_PLANNED_MOWING,
    DOMAIN,
)
from .coordinator import MammotionDataUpdateCoordinator
from .deprecation import async_purge_removed_standard_buttons
from .entity import MammotionEntity
from .firmware_upgrade import is_firmware_upgrading
from .platform_registry import setup_device_platform
from .task_selection import resolve_selected_task_name


@dataclass(frozen=True, slots=True)
class MammotionButtonEntityDescription:
    """Button metadata (unique_id key, icon, SDK method)."""

    key: str
    translation_key: str
    icon: str
    sdk_method: str = ""
    timeout: float = 15.0
    operation: str = "command"


_START_PLANNED = MammotionButtonEntityDescription(
    key=BUTTON_START_PLANNED_MOWING,
    translation_key=BUTTON_START_PLANNED_MOWING,
    icon="mdi:calendar-clock",
    operation="start planned mowing",
)
_CANCEL_RETURN = MammotionButtonEntityDescription(
    key=BUTTON_CANCEL_RETURN_TO_DOCK,
    translation_key=BUTTON_CANCEL_RETURN_TO_DOCK,
    icon="mdi:home-off",
    sdk_method="cancel_return_to_dock",
    timeout=10.0,
    operation="cancel return to dock",
)
_END_JOB = MammotionButtonEntityDescription(
    key=BUTTON_END_CURRENT_JOB,
    translation_key=BUTTON_END_CURRENT_JOB,
    icon="mdi:stop",
    sdk_method="end_current_job",
    timeout=10.0,
    operation="end current job",
)


def _buttons_for_device(
    coordinator: MammotionDataUpdateCoordinator,
    sdk: MammotionSDK,
    device_id: str,
) -> list[ButtonEntity]:
    return [
        MammotionStartPlannedMowingButton(coordinator, sdk, device_id),
        MammotionCancelReturnToDockButton(coordinator, sdk, device_id),
        MammotionEndCurrentJobButton(coordinator, sdk, device_id),
    ]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_purge_removed_standard_buttons(hass, entry.entry_id)
    coordinator: MammotionDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    sdk: MammotionSDK = hass.data[DOMAIN][entry.entry_id]["sdk"]

    setup_device_platform(
        hass,
        entry.entry_id,
        coordinator,
        lambda device_id: _buttons_for_device(coordinator, sdk, device_id),
        async_add_entities,
        update_before_add=True,
    )


class _MammotionCommandButton(MammotionEntity, ButtonEntity):
    """Base button that runs an SDK CommandResult method."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        sdk: MammotionSDK,
        device_id: str,
        description: MammotionButtonEntityDescription,
    ) -> None:
        super().__init__(coordinator, device_id, description.key)
        self.sdk = sdk
        self._attr_has_entity_name = True
        # The same commands are listed one by one in the automation editor as mammotion.*
        # services; CONFIG keeps the generic "Press button" action out of that list.
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_translation_key = description.translation_key
        self._attr_icon = description.icon
        self._sdk_method = description.sdk_method
        self._timeout = description.timeout
        self._operation = description.operation

    @property
    def available(self) -> bool:
        return (
            super().available
            and self.is_device_online()
            and not is_firmware_upgrading(self.get_device_data())
            and not self.coordinator.is_device_unbound(self.device_id)
        )

    def _command_awaitable(self) -> Awaitable[Any]:
        return getattr(self.sdk, self._sdk_method)(self.device_id)

    async def async_press(self) -> None:
        await async_execute_device_command(
            self.coordinator,
            self.device_id,
            self._command_awaitable(),
            timeout=self._timeout,
            operation=self._operation,
            reauth_reason="button_auth",
        )


class MammotionStartPlannedMowingButton(_MammotionCommandButton):
    """Start a scheduled job using the plan chosen in the task selector."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        sdk: MammotionSDK,
        device_id: str,
    ) -> None:
        super().__init__(coordinator, sdk, device_id, _START_PLANNED)

    def _command_awaitable(self) -> Awaitable[Any]:
        selected_task = resolve_selected_task_name(self.coordinator, self.device_id)
        if not selected_task:
            from .error_messages import localized_exception

            raise localized_exception(HomeAssistantError, self.coordinator.hass, "no_task")
        return self.sdk.start_planned_mowing(self.device_id, task_name=selected_task)


class MammotionCancelReturnToDockButton(_MammotionCommandButton):
    """Cancel a return-to-dock that is already in progress."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        sdk: MammotionSDK,
        device_id: str,
    ) -> None:
        super().__init__(coordinator, sdk, device_id, _CANCEL_RETURN)


class MammotionEndCurrentJobButton(_MammotionCommandButton):
    """End the current job."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        sdk: MammotionSDK,
        device_id: str,
    ) -> None:
        super().__init__(coordinator, sdk, device_id, _END_JOB)
