"""Shared SDK command execution for buttons, services, and lawn_mower."""
from __future__ import annotations

from collections.abc import Awaitable, Callable
import inspect
import logging
from typing import TYPE_CHECKING, Any

from robotmower_sdk.core.exceptions import (
    AuthenticationError,
    ConnectionError as SDKConnectionError,
    DeviceNotBoundError,
)

from .device_bind import raise_if_device_unbound
from .error_messages import error_details, error_message, localized_exception, localize_error, mapped_error
from .exceptions import as_entity_error
from .firmware_upgrade import is_firmware_upgrading
from .local_fleet import has_local_session
from .reauth import async_request_reauth
from .utils import cloud_command_user_message, with_timeout

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

MapError = Callable[[Exception], BaseException]


def raise_if_firmware_upgrading(coordinator, device_id: str, map_error: MapError = as_entity_error) -> None:
    """Reject controls while an OTA update is in progress."""
    if is_firmware_upgrading(getattr(coordinator, "device_data", {}).get(device_id)):
        raise localized_exception(map_error, coordinator.hass, "firmware_upgrading")


def raise_if_no_local_session(coordinator, device_id: str, map_error: MapError = as_entity_error) -> None:
    """Reject a Local mode control for a mower without its own running session."""
    if coordinator.is_local and not has_local_session(coordinator.sdk, device_id):
        raise localized_exception(map_error, coordinator.hass, "local_disconnected")


# Open API code from a rejected command when the mower is not reachable.
_DEVICE_OFFLINE_API_CODE = 50503


def _command_reports_device_offline(result: Any) -> bool:
    """True when the cloud rejected the command because the mower is offline."""
    data = getattr(result, "data", None)
    code = data.get("apiCode") if isinstance(data, dict) else None
    if code == _DEVICE_OFFLINE_API_CODE or str(code) == str(_DEVICE_OFFLINE_API_CODE):
        return True
    if getattr(result, "error_code", None) == f"OPEN_API_{_DEVICE_OFFLINE_API_CODE}":
        return True
    message = str(getattr(result, "message", "") or "").casefold()
    return (
        "device is offline" in message
        or "设备已离线" in message
        or "设备离线" in message
    )


def _battery_self_check_failed(result: Any) -> bool:
    """Detect the explicit battery rejection returned by the start API."""
    data = getattr(result, "data", None)
    checks = data.get("selfCheckResult") if isinstance(data, dict) else None
    return isinstance(checks, list) and any(
        isinstance(check, dict)
        and check.get("checkItem") == "cw_task_self_check_battery"
        and check.get("checkResult") is False
        for check in checks
    )


def _status_self_check_failed(result: Any) -> bool:
    data = getattr(result, "data", None)
    checks = data.get("selfCheckResult") if isinstance(data, dict) else None
    return isinstance(checks, list) and any(
        isinstance(check, dict)
        and check.get("checkItem") == "cw_task_self_check_status"
        and check.get("checkResult") is False
        for check in checks
    )


def _battery_check_message(coordinator: "MammotionDataUpdateCoordinator") -> str:
    return error_message(coordinator.hass, "battery")


async def async_execute_device_command(
    coordinator: "MammotionDataUpdateCoordinator",
    device_id: str,
    awaitable: Awaitable[Any],
    *,
    timeout: float = 15.0,
    operation: str = "command",
    reauth_reason: str = "command_auth",
    map_error: MapError | None = None,
) -> None:
    """Run an SDK command. After success, do not fetch device details again. Live state arrives through SSE."""
    to_error = map_error or as_entity_error
    try:
        raise_if_firmware_upgrading(coordinator, device_id, to_error)
        raise_if_device_unbound(coordinator, device_id)
        raise_if_no_local_session(coordinator, device_id, to_error)
    except Exception:
        if inspect.iscoroutine(awaitable):
            awaitable.close()
        raise
    _LOGGER.debug("Executing command operation=%s device=%s", operation, device_id)
    try:
        result = await with_timeout(
            awaitable, timeout, operation, log_exception=False
        )
    except DeviceNotBoundError as err:
        # The transport callback already scheduled the unbound mark and local stop.
        _LOGGER.debug(
            "Command %s device=%s rejected: device not bound", operation, device_id
        )
        raise localized_exception(to_error, coordinator.hass, "unbound") from err
    except AuthenticationError as err:
        _LOGGER.debug(
            "Command %s device=%s rejected: authentication expired",
            operation,
            device_id,
        )
        await async_request_reauth(
            coordinator.hass,
            coordinator.config_entry,
            reason=reauth_reason,
        )
        raise localized_exception(to_error, coordinator.hass, "auth") from err
    except TimeoutError as err:
        _LOGGER.debug(
            "Command %s device=%s timed out after %ss", operation, device_id, timeout
        )
        friendly = error_message(coordinator.hass, "timeout")
        coordinator.record_command_error(device_id, friendly)
        raise localized_exception(to_error, coordinator.hass, "timeout") from err
    except SDKConnectionError as err:
        _LOGGER.debug(
            "Command %s device=%s failed: %s", operation, device_id, err
        )
        source = err if error_details(err)[0] else cloud_command_user_message(err) or "云端连接中断"
        coordinator.record_command_error(device_id, localize_error(coordinator.hass, source))
        raise mapped_error(to_error, coordinator.hass, source) from err
    except Exception as err:
        _LOGGER.debug(
            "Command %s device=%s failed: %s", operation, device_id, err
        )
        friendly = cloud_command_user_message(err)
        if friendly:
            coordinator.record_command_error(device_id, localize_error(coordinator.hass, friendly))
            raise mapped_error(to_error, coordinator.hass, friendly) from err
        raise mapped_error(to_error, coordinator.hass, err) from err
    if not result.success:
        _LOGGER.debug(
            "Command %s device=%s rejected: %s",
            operation,
            device_id,
            str(getattr(result, "message", "") or "unknown error"),
        )
        if operation == "start mowing" and _battery_self_check_failed(result):
            friendly = _battery_check_message(coordinator)
            coordinator.record_command_error(device_id, friendly)
            raise localized_exception(to_error, coordinator.hass, "battery")
        if operation == "start mowing" and _status_self_check_failed(result):
            friendly = error_message(coordinator.hass, "status_check")
            coordinator.record_command_error(device_id, friendly)
            raise localized_exception(to_error, coordinator.hass, "status_check")
        if _command_reports_device_offline(result):
            coordinator.mark_device_offline(device_id)
            friendly = error_message(coordinator.hass, "offline")
            coordinator.record_command_error(device_id, friendly)
            raise localized_exception(to_error, coordinator.hass, "offline")
        raw = str(getattr(result, "message", "") or "")
        friendly = cloud_command_user_message(raw)
        if friendly:
            coordinator.record_command_error(device_id, localize_error(coordinator.hass, friendly))
            raise mapped_error(to_error, coordinator.hass, friendly)
        message = localize_error(coordinator.hass, raw)
        coordinator.record_command_error(device_id, message)
        raise mapped_error(to_error, coordinator.hass, raw)
    coordinator.clear_command_error(device_id)
    _LOGGER.debug("Command %s device=%s succeeded", operation, device_id)
    if operation in {"return to dock", "end current job"}:
        coordinator.mark_cloud_job_ending(device_id)
    elif operation in {"start mowing", "resume mowing", "start planned mowing"}:
        coordinator.mark_cloud_job_resumed(device_id)
