"""Merge REST, SSE, or local JSON SDK state into coordinator device_data.

Map SDK fields onto the snake_case state dict used by HA entities.
"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from functools import lru_cache
from importlib.resources import files
from typing import TYPE_CHECKING, Any

from homeassistant.util import dt as dt_util
from robotmower_sdk import DeviceInfo
from robotmower_sdk.state import (
    attribute_push_to_sdk_state,
    notify_new_device_to_sdk_state,
)
from robotmower_sdk.transport.local.work_task import (
    decode_schedule_task_content,
    parse_work_tasks,
)

from .data_paths import errors_dir, events_dir
from .error_cache import error_records, save_error_records
from .event_cache import (
    EVENT_CODE_LIMIT,
    event_code_path,
    event_records,
    save_event_records,
)
from .utils import is_meaningful_nickname
from .models import OAuthScheduledJob
from .network_state import merge_network_push

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)
ONLINE_SSE_TTL_SECONDS = 15 * 60


def _notify_code_timestamp(data: dict[str, Any]) -> tuple[int, int] | None:
    """Parse code and createTimestamp from a notify fault or event.
    """
    try:
        code = abs(int(data.get("code")))
    except (TypeError, ValueError):
        return None
    try:
        timestamp = int(data.get("createTimestamp"))
    except (TypeError, ValueError):
        timestamp = int(time.time() * 1000)
    return code, timestamp


def _warning_ft_to_unix_ms(value: int) -> int:
    """Undo the mower's TZ offset embedded in warning_code.ft milliseconds."""
    if value <= 100_000_000_000:
        return value
    try:
        wall_time = datetime.fromtimestamp(value / 1000, timezone.utc)
        local_time = wall_time.replace(tzinfo=dt_util.get_default_time_zone())
        return int(local_time.timestamp()) * 1000 + value % 1000
    except (OverflowError, OSError, ValueError):
        return value


# SDK camelCase → HA coordinator snake_case (``main_status`` / ``online`` handled in merge_sdk_state)
_SDK_TO_HA: dict[str, str] = {
    "lastOnlineTimestamp": "last_online_timestamp",
    "chargeStatus": "charge_status",
    "selfCheckStatus": "self_check_status",
    "selfCheckCreateTimestamp": "self_check_create_timestamp",
    "batteryPercentage": "battery_level",
    "lon": "longitude",
    "lat": "latitude",
    "longitude": "longitude",
    "latitude": "latitude",
    "usedNet": "used_net",
    "wifiEnable": "wifi_enable",
    "wifiSignalGrid": "wifi_signal_grid",
    "wifiSsid": "wifi_ssid",
    "wifiIp": "wifi_ip",
    "wifiMac": "wifi_mac",
    "fourGEnable": "four_g_enable",
    "fourGSignalGrid": "four_g_signal_grid",
    "fourGImei": "four_g_imei",
    "fourGIp": "four_g_ip",
    "fourGApn": "four_g_apn",
    "workArea": "work_area",
    "remainArea": "remain_area",
    "workProgress": "work_progress",
    "elapsedTime": "elapsed_time",
    "leftTime": "left_time",
    "nickname": "device_nickname",
    "nickName": "device_nickname",
    "firmwareVersion": "version",
    "model": "model",
    "icon": "device_icon",
    "serialNumber": "serial_number",
    "locationCreateTimestamp": "location_create_timestamp",
    "errorCode": "error_code",
    "errorModuleName": "error_module_name",
    "errorValue": "error_value",
    "errorTimestamp": "error_timestamp",
    "mileage": "mileage",
    "workTime": "work_time",
    "batCycles": "bat_cycles",
    "bladeUsedTime": "blade_used_time",
    "cutterRpm": "cutter_rpm",
    "testModeStatus": "test_mode_status",
}

_INT_HA_KEYS = frozenset(
    {
        "charge_status",
        "self_check_status",
        "battery_level",
        "used_net",
        "wifi_enable",
        "wifi_signal_grid",
        "four_g_enable",
        "four_g_signal_grid",
        "elapsed_time",
        "left_time",
        "last_online_timestamp",
        "self_check_create_timestamp",
        "location_create_timestamp",
        "mileage",
        "work_time",
        "bat_cycles",
        "blade_used_time",
        "cutter_rpm",
        "test_mode_status",
        "error_code",
        "error_timestamp",
    }
)

_FLOAT_HA_KEYS = frozenset(
    {
        "longitude",
        "latitude",
        "work_area",
        "remain_area",
        "work_progress",
    }
)
_INVALID_VALUE = object()

# HA store keys derived from SDK mapping plus OAuth / identity fields
_HA_STORE_DEFAULTS: dict[str, Any] = {
    **{ha_key: None for ha_key in set(_SDK_TO_HA.values())},
    "device_id": None,
    "oauth_scheduled_jobs": [],
    "oauth_selected_task": None,
    "main_status": None,
    "online": None,
    "online_rest": None,
    "online_sse": None,
    "online_sse_updated_at": None,
    "local_connection_status": None,
    "local_x": None,
    "local_y": None,
    "local_heading": None,
    "local_position_type": None,
    "local_zone_hash": None,
    "local_job_zone_hashes": [],
    "local_job_zone_statuses": {},
    "last_error_code": None,
    "last_error_timestamp": None,
    "recent_device_errors": [],
        "task_reports": [],
        "map_hash": {},
        "map_files": {},
        "map_upload": None,
    }


def normalize_device_id(value: Any) -> str | None:
    """Normalize SSE ``deviceId`` (str or int) to a non-empty string key."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def empty_device_store(device_id: str, nickname: str | None = None) -> dict[str, Any]:
    """Build a default HA device_data store for a newly registered device."""
    store = {
        key: (list(value) if isinstance(value, list) else value)
        for key, value in _HA_STORE_DEFAULTS.items()
    }
    store["device_id"] = device_id
    # Do not re-add an old last-event replay when the local connection starts.
    store["_event_session_started_at"] = int(time.time())
    if is_meaningful_nickname(nickname):
        store["device_nickname"] = str(nickname).strip()
    return store


def _looks_like_image_path(value: str) -> bool:
    lower = value.lower()
    return lower.startswith(("http://", "https://", "/")) or any(
        lower.endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".webp", ".svg")
    )


def _icon_from_notify_data(data: dict[str, Any]) -> str | None:
    """Pick icon URL/path from SSE new-device notify payload."""
    for key in ("icon", "modelImage", "model_image"):
        value = data.get(key)
        if value in (None, ""):
            continue
        text = str(value).strip()
        if text:
            return text
    return None


@lru_cache(maxsize=1)
def _model_names_by_internal_code() -> dict[str, str]:
    """Read the bundled product names off the event loop."""
    try:
        products = json.loads(
            files("robotmower_sdk").joinpath("device_configuration_form.json").read_text(
                encoding="utf-8"
            )
        )["deviceMode"]
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    return {
        str(product["intMod"]).strip(): str(product["extMod"]).strip()
        for product in products
        if isinstance(product, dict) and product.get("intMod") and product.get("extMod")
    }


def _model_from_notify_data(data: dict[str, Any]) -> str | None:
    """Pick a display model from notify-new-device payload (avoid image URLs)."""
    model = data.get("model")
    if model not in (None, "", "Unknown"):
        return _model_names_by_internal_code().get(str(model).strip(), str(model))
    int_mod = data.get("intMod")
    if int_mod not in (None, ""):
        return _model_names_by_internal_code().get(str(int_mod).strip(), str(int_mod))
    model_image = data.get("modelImage")
    if model_image and not _looks_like_image_path(str(model_image)):
        return str(model_image)
    return None


def oauth_plans_to_jobs(plans: list[Any] | None) -> list[OAuthScheduledJob]:
    """REST plan list → HA ``oauth_scheduled_jobs`` entries."""
    if not plans:
        return []
    return [_plan_to_job(plan) for plan in plans if isinstance(plan, dict)]


_WEEKDAYS = {
    1: "sunday",
    2: "monday",
    3: "tuesday",
    4: "wednesday",
    5: "thursday",
    6: "friday",
    7: "saturday",
}


def _first(plan: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if plan.get(key) is not None:
            return plan[key]
    return None


def _as_bool(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().lower() not in {"", "0", "false", "off", "no"}
    return bool(value)


def _plan_to_job(plan: dict[str, Any]) -> OAuthScheduledJob:
    """Normalize one cloud/local plan without retaining account or device IDs."""
    params = None
    # A local plan uses requestCoverageParam. Cloud detail puts the same work parameters in workParam.
    for key in ("requestCoverageParam", "request_coverage_param", "workParam", "work_param"):
        candidate = plan.get(key)
        if isinstance(candidate, dict):
            params = candidate
            break
    if params is None:
        params = {}

    raw_weekdays = _first(plan, "weekArray", "week_array", "weekdays", "week")
    if not isinstance(raw_weekdays, list):
        raw_weekdays = [raw_weekdays] if raw_weekdays not in (None, 0, "") else []
    weekdays = []
    for value in raw_weekdays:
        try:
            weekday = _WEEKDAYS.get(int(value))
        except (TypeError, ValueError):
            weekday = None
        if weekday and weekday not in weekdays:
            weekdays.append(weekday)

    zone_hashes = _first(params, "zoneHashs", "zone_hashes", "zones")
    # Keep this aligned with hash_visual in the map zones.json. It has to be stored as a string: a 64-bit integer
    # loses precision once it is JSON and the panel reads it as a Number, and then it no longer matches the immediate-job area.
    zone_hash_texts: list[str] = []
    if isinstance(zone_hashes, list):
        for item in zone_hashes:
            text = str(item).strip()
            if text and text not in zone_hash_texts:
                zone_hash_texts.append(text)
    zone_count = len(zone_hash_texts) if isinstance(zone_hashes, list) else 0
    job = OAuthScheduledJob(
        task_id=_first(plan, "taskId", "task_id", "id"),
        task_name=_first(plan, "taskName", "task_name", "name"),
    )
    plan_switch = _first(plan, "planSwitch", "plan_switch")
    if plan_switch is None:
        plan_switch = _first(params, "planSwitch", "plan_switch")
    switch_text = str(plan_switch).strip() if plan_switch is not None else ""
    enabled = (
        switch_text == "0"
        if switch_text in {"0", "1"}
        else _first(plan, "validFlag", "valid_flag", "enabled")
    )
    values = {
        "plan_id": _first(plan, "planId", "plan_id"),
        "trigger_time": _first(plan, "triggerTime", "trigger_time", "startTime", "start_time"),
        "weekdays": weekdays if raw_weekdays else None,
        "enabled": enabled,
        "zone_count": zone_count if isinstance(zone_hashes, list) else None,
        "zone_hashes": zone_hash_texts or None,
        "speed": _first(params, "speed"),
        "cutting_height_mm": _first(params, "knifeHeight", "knife_height"),
        "path_spacing_cm": _first(params, "channelWidth", "channel_width"),
        "edge_mode": _first(params, "edgeMode", "edge_mode"),
        "channel_mode": _first(params, "channelMode", "channel_mode"),
        "random_direction": _first(params, "randomDirectionMode", "random_direction_mode"),
        "direction_mode": _first(params, "towardMode", "toward_mode"),
        "direction_angle": _first(params, "toward_included_angle", "towardIncludedAngle"),
        "forbidden_area_laps": _first(params, "forbiddenAreaCircleTimes", "forbidden_area_circle_times"),
        "ultrasonic": _first(params, "UltraWave", "ultra_wave"),
        "job_content": _first(params, "jobContent", "job_content"),
        "job_mode": _first(params, "jobMode", "job_mode"),
        "dump_interval_area": _first(params, "dump_period_sqm", "dumpPeriodSqm"),
    }
    for key, value in values.items():
        if value is not None and value != "" and (value != [] or key == "weekdays"):
            if key in {"enabled", "random_direction"}:
                job[key] = _as_bool(value)
            elif key == "speed":
                try:
                    job[key] = round(float(value), 1)
                except (TypeError, ValueError):
                    continue
            else:
                job[key] = value
    return job


def merge_oauth_plans(store: dict[str, Any], plans: list[Any] | None) -> bool:
    """Merge REST scheduled jobs into the device store."""
    jobs = oauth_plans_to_jobs(plans)
    if store.get("oauth_scheduled_jobs") == jobs:
        return False
    store["oauth_scheduled_jobs"] = jobs
    return True


def online_from_rest_value(value: Any) -> bool | None:
    """Parse REST ``online`` flag (0/1 or bool) from device detail refresh."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(int(value))
    if isinstance(value, str) and value.strip().isdigit():
        return bool(int(value.strip()))
    return None


def online_from_main_status(main_status: Any) -> bool | None:
    """SSE ``mainStatus``: any value except ``offline`` means online."""
    if main_status is None:
        return None
    if not isinstance(main_status, str):
        return None
    stripped = main_status.strip()
    if not stripped:
        return None
    return stripped.lower() != "offline"


def _online_sse_is_fresh(store: dict[str, Any]) -> bool:
    updated_at = store.get("online_sse_updated_at")
    if not isinstance(updated_at, (int, float)):
        return False
    return (time.monotonic() - float(updated_at)) < ONLINE_SSE_TTL_SECONDS


def _remain_area_from_progress(area: Any, progress: Any) -> float | None:
    """Remaining m² from total area and covered percent (0–100)."""
    try:
        total = float(area)
        percent = float(progress)
    except (TypeError, ValueError):
        return None
    percent = min(100.0, max(0.0, percent))
    return round(total * (100.0 - percent) / 100.0, 1)


def _normalize_ha_value(ha_key: str, value: Any) -> Any:
    if ha_key in _INT_HA_KEYS:
        try:
            return int(value)
        except (TypeError, ValueError):
            return _INVALID_VALUE
    if ha_key in _FLOAT_HA_KEYS:
        try:
            return float(value)
        except (TypeError, ValueError):
            return _INVALID_VALUE
    return value


def merge_sdk_state(store: dict[str, Any], sdk_state: dict[str, Any]) -> bool:
    """Union-merge: non-None SDK fields update the HA store when values change."""
    changed = merge_network_push(store, sdk_state)
    for sdk_key, value in sdk_state.items():
        if value is None:
            continue
        if sdk_key == "cloudErrorReport" and isinstance(value, dict):
            try:
                code = abs(int(value["code"]))
                timestamp = int(value["timestamp"])
            except (KeyError, TypeError, ValueError):
                continue
            if code == 0 or timestamp <= 0:
                continue
            history = [
                item
                for item in (store.get("recent_cloud_errors") or [])
                if isinstance(item, dict)
            ]
            entry = {"code": code, "timestamp": timestamp}
            if entry not in history:
                store["recent_cloud_errors"] = [entry, *history][:20]
                changed = True
            continue
        if sdk_key == "deviceEvent" and isinstance(value, dict):
            # Local event_code. Keep only the code and the time. The panel resolves the name from the event table.
            try:
                code = int(value["code"])
                timestamp = int(value["timestamp"])
            except (KeyError, TypeError, ValueError):
                continue
            if code == 0 or timestamp <= 0:
                continue
            history = event_records(store.get("recent_device_events"))
            entry = {"code": code, "timestamp": timestamp}
            if entry not in history:
                store["recent_device_events"] = [entry, *history][:EVENT_CODE_LIMIT]
                changed = True
            continue
        if sdk_key == "jobZoneHashes" and isinstance(value, list):
            normalized = [str(item) for item in value if str(item).strip() not in ("", "0")]
            if store.get("local_job_zone_hashes") != normalized:
                store["local_job_zone_hashes"] = normalized
                changed = True
            continue
        if sdk_key == "jobZoneStatuses" and isinstance(value, dict):
            normalized = {
                str(key): int(status)
                for key, status in value.items()
                if str(key).strip() not in ("", "0")
            }
            if store.get("local_job_zone_statuses") != normalized:
                store["local_job_zone_statuses"] = normalized
                changed = True
            continue
        if sdk_key == "systemErrorReports" and isinstance(value, list):
            reports = [
                {"code": int(item["code"]), "timestamp": int(item["timestamp"])}
                for item in value[:20]
                if isinstance(item, dict)
                and str(item.get("code", "")).isdigit()
                and str(item.get("timestamp", "")).isdigit()
            ]
            if store.get("recent_device_errors") != reports:
                store["recent_device_errors"] = reports
                changed = True
            continue
        if sdk_key == "errorCode":
            try:
                numeric_error = int(value)
            except (TypeError, ValueError):
                numeric_error = 0
            if numeric_error != 0:
                if store.get("last_error_code") != numeric_error:
                    store["last_error_code"] = numeric_error
                    changed = True
                store["last_error_timestamp"] = int(time.time())
        if sdk_key == "errorTimestamp" and isinstance(sdk_state.get("deviceWarning"), dict):
            try:
                value = _warning_ft_to_unix_ms(int(value))
            except (TypeError, ValueError):
                pass
        if sdk_key == "localPosition" and isinstance(value, dict):
            local_fields = {
                "x": "local_x",
                "y": "local_y",
                "heading": "local_heading",
                "positionType": "local_position_type",
                "zoneHash": "local_zone_hash",
            }
            for source, target in local_fields.items():
                current = value.get(source)
                if current is None:
                    continue
                try:
                    normalized = float(current) if source in {"x", "y", "heading"} else current
                except (TypeError, ValueError):
                    continue
                # ``report_info.locations`` uses fixed-point integers (0.1mm) while
                # ``toapp_pos_up`` exposes metre floats. Normalize both forms.
                if source == "zoneHash":
                    normalized = None if current in (None, "", 0, "0") else str(current)
                elif source in {"x", "y"}:
                    if isinstance(current, int) or abs(normalized) >= 1000:
                        normalized /= 10_000.0
                elif source == "heading" and abs(normalized) > 2 * 3.141592653589793:
                    normalized /= 1_000_000.0
                if store.get(target) != normalized:
                    store[target] = normalized
                    changed = True
            continue
        if sdk_key == "status":
            sdk_key = "mainStatus"
        if sdk_key == "mainStatus":
            if store.get("main_status") != value:
                store["main_status"] = value
                changed = True
            if str(value) in {
                "Standby",
                "Docked",
                "Idle",
                "Charging",
                "Offline",
                "Mapping",
                "Updating",
                "Abnormal",
                "Other",
            }:
                if store.get("local_job_zone_hashes"):
                    store["local_job_zone_hashes"] = []
                    changed = True
                if store.get("local_job_zone_statuses"):
                    store["local_job_zone_statuses"] = {}
                    changed = True
            online = online_from_main_status(value)
            if online is not None:
                if store.get("online_sse") != online:
                    store["online_sse"] = online
                    changed = True
                store["online_sse_updated_at"] = time.monotonic()
                if store.get("online") != online:
                    store["online"] = online
                    changed = True
            continue
        if sdk_key == "online":
            online = online_from_rest_value(value)
            if online is not None:
                if store.get("online_rest") != online:
                    store["online_rest"] = online
                    changed = True
                if (
                    (
                        store.get("online_sse") is None
                        or not _online_sse_is_fresh(store)
                    )
                    and store.get("online") != online
                ):
                    store["online"] = online
                    changed = True
            continue
        ha_key = _SDK_TO_HA.get(sdk_key)
        if ha_key is None:
            continue
        value = _normalize_ha_value(ha_key, value)
        if value is _INVALID_VALUE:
            continue
        if store.get(ha_key) != value:
            store[ha_key] = value
            changed = True
    # Cloud work-progress pushes send total area and percent, not remainArea.
    # Local protobuf already provides remainArea and must keep that value.
    if "remainArea" not in sdk_state and (
        "workArea" in sdk_state or "workProgress" in sdk_state
    ):
        remaining = _remain_area_from_progress(
            store.get("work_area"), store.get("work_progress")
        )
        if remaining is not None and store.get("remain_area") != remaining:
            store["remain_area"] = remaining
            changed = True
    return changed


async def _persist_event_codes(
    coordinator: "MammotionDataUpdateCoordinator",
    device_id: str,
    records: list[dict[str, int]],
) -> None:
    """Write ``config/mammotion_data/events/<device_id>.json`` off the event loop."""
    try:
        path = event_code_path(events_dir(coordinator.hass), device_id)
    except ValueError:
        _LOGGER.warning("Skip event code cache for invalid device id %s", device_id)
        return
    try:
        await coordinator.hass.async_add_executor_job(save_event_records, path, records)
    except Exception:
        _LOGGER.exception("Failed to save event codes for %s", device_id)


async def apply_merged_sdk_state(
    coordinator: "MammotionDataUpdateCoordinator",
    device_id: str,
    sdk_state: dict[str, Any],
) -> None:
    if device_id not in coordinator.devices:
        return
    store = coordinator.ensure_device_store(device_id)
    previous_version = store.get("version")
    previous_model = store.get("model")
    previous_events = event_records(store.get("recent_device_events"))
    previous_errors = error_records(store)
    if merge_sdk_state(store, sdk_state):
        # Cloud mode: an online flip here registers entities that setup skipped while
        # the mower was offline (no-op once they exist).
        coordinator.note_device_online(device_id)
        if store.get("version") != previous_version or store.get("model") != previous_model:
            sync = getattr(coordinator, "sync_device_registry", None)
            if callable(sync):
                sync(device_id)
        await coordinator.async_handle_sse_push(device_id)
        # Write the file only when the event list changes, so a status heartbeat does not keep rewriting it.
        current_events = event_records(store.get("recent_device_events"))
        if current_events != previous_events:
            await _persist_event_codes(coordinator, device_id, current_events)
        current_errors = error_records(store)
        if current_errors != previous_errors:
            try:
                path = event_code_path(errors_dir(coordinator.hass), device_id)
                await coordinator.hass.async_add_executor_job(
                    save_error_records, path, current_errors
                )
            except Exception:
                _LOGGER.exception("Failed to save error codes for %s", device_id)


async def apply_local_state_to_coordinator(
    coordinator: "MammotionDataUpdateCoordinator",
    device_id: str,
    sdk_state: dict[str, Any],
) -> None:
    """Merge JSON-decoded local WS state into the HA device store."""
    if not sdk_state:
        return
    error_code = sdk_state.get("errorCode")
    if error_code not in (None, 0, "0"):
        _LOGGER.info("Device %s reported local error code %s", device_id, error_code)
    device_event = sdk_state.get("deviceEvent")
    if isinstance(device_event, dict) and device_event.get("code") not in (None, 0, "0"):
        _LOGGER.info(
            "Device %s reported local event code %s",
            device_id,
            device_event.get("code"),
        )
    merged = dict(sdk_state)
    merged.setdefault("online", True)
    await apply_merged_sdk_state(coordinator, device_id, merged)


async def _handle_schedule_push(
    coordinator: "MammotionDataUpdateCoordinator",
    data: dict[str, Any],
) -> None:
    """A full plan push. Skip the refresh when it matches the job already shown on the panel."""
    device_id = normalize_device_id(data.get("deviceId"))
    if not device_id:
        _LOGGER.warning("Received schedule notification without deviceId")
        return
    if device_id not in coordinator.devices:
        _LOGGER.debug("Schedule notification for unregistered device %s", device_id)
        return
    content = data.get("taskContent")
    if not isinstance(content, str) or not content.strip():
        _LOGGER.warning("Schedule notification for %s has no taskContent", device_id)
        return
    payload = decode_schedule_task_content(content)
    if payload is None:
        _LOGGER.warning("Schedule notification for %s could not be decoded", device_id)
        return
    plans = parse_work_tasks(payload)
    await coordinator.async_apply_pushed_schedule(device_id, plans, payload)


async def _handle_code_notify(
    coordinator: "MammotionDataUpdateCoordinator",
    data: dict[str, Any],
    *,
    kind: str,
) -> None:
    """notify 5 is a fault and notify 6 is a work event. Those numbers are reused, so the two can only be separated by pushType."""
    label = "error code" if kind == "error" else "event code"
    device_id = normalize_device_id(data.get("deviceId"))
    if not device_id:
        _LOGGER.warning("Received %s notification without deviceId: %s", label, data)
        return
    if device_id not in coordinator.devices:
        _LOGGER.debug("%s notification for unregistered device %s", label, device_id)
        return
    parsed = _notify_code_timestamp(data)
    if parsed is None:
        _LOGGER.warning("%s notification has invalid code: %s", label, data)
        return
    code, timestamp = parsed
    if kind == "error":
        sdk_state: dict[str, Any] = {"errorCode": code, "errorTimestamp": timestamp}
        if code:
            sdk_state["cloudErrorReport"] = {"code": code, "timestamp": timestamp}
            _LOGGER.info("Device %s reported cloud error code %s", device_id, code)
    elif code:
        sdk_state = {"deviceEvent": {"code": code, "timestamp": timestamp}}
        _LOGGER.info("Device %s reported cloud event code %s", device_id, code)
    else:
        return
    await apply_merged_sdk_state(coordinator, device_id, sdk_state)


async def _handle_notify_push(
    coordinator: "MammotionDataUpdateCoordinator",
    push_type: int,
    data: dict[str, Any],
) -> None:
    if push_type == 2:
        await _handle_schedule_push(coordinator, data)
        return

    if push_type == 3:
        device_id = normalize_device_id(data.get("deviceId"))
        if not device_id:
            _LOGGER.warning("Received new device notification without deviceId: %s", data)
            return
        await coordinator.hass.async_add_executor_job(_model_names_by_internal_code)
        device_info = DeviceInfo.from_dict(
            {
                "iotId": device_id,
                "deviceName": data.get("deviceName", ""),
                "nickName": data.get("nickname"),
                "model": _model_from_notify_data(data),
                "icon": _icon_from_notify_data(data),
                "productKey": data.get("productKey"),
            }
        )
        sdk_state = notify_new_device_to_sdk_state(device_info, data)
        await coordinator.async_add_discovered_device(device_info, initial_state=sdk_state)
        return

    if push_type == 4:
        device_id = normalize_device_id(data.get("deviceId"))
        if not device_id:
            _LOGGER.warning("Received delete device notification without deviceId: %s", data)
            return
        if device_id not in coordinator.devices:
            _LOGGER.warning("Attempted to remove non-existent device: %s", device_id)
            return
        _LOGGER.info(
            "Device removed: %s (status=%s, mainStatus=%s)",
            device_id,
            data.get("status"),
            data.get("mainStatus"),
        )
        coordinator.remove_device(device_id)
        return

    if push_type == 5:
        await _handle_code_notify(coordinator, data, kind="error")
        return

    if push_type == 6:
        await _handle_code_notify(coordinator, data, kind="event")
        return

    if push_type == 1:
        device_id = normalize_device_id(data.get("deviceId"))
        if not device_id:
            _LOGGER.warning("Received nickname update without deviceId: %s", data)
            return
        if "nickname" not in data:
            return
        if device_id not in coordinator.devices:
            _LOGGER.debug("Nickname update for unregistered device %s", device_id)
            return
        nickname = data.get("nickname")
        store = coordinator.ensure_device_store(device_id)
        store_changed = False
        if is_meaningful_nickname(nickname):
            store_changed = merge_sdk_state(store, {"nickname": nickname})
            if store_changed:
                _LOGGER.debug("Device nickname updated: %s -> %s", device_id, nickname)
        elif store.get("device_nickname") is not None:
            store["device_nickname"] = None
            store_changed = True
            _LOGGER.debug("Device nickname cleared: %s", device_id)
        device_changed = coordinator.update_device_nickname(
            device_id,
            str(nickname).strip() if is_meaningful_nickname(nickname) else None,
        )
        if store_changed and not device_changed:
            coordinator.async_notify_entities(device_id)


async def _handle_attribute_push(
    coordinator: "MammotionDataUpdateCoordinator",
    push_tag: str,
    push_type: int,
    data: dict[str, Any],
    sdk_state: dict[str, Any] | None = None,
) -> None:
    device_id = normalize_device_id(data.get("deviceId"))
    if device_id not in coordinator.devices:
        device_name = data.get("deviceName")
        device_id = coordinator.resolve_device_id(
            str(device_name) if device_name is not None else None
        )
    if not device_id or device_id not in coordinator.devices:
        _LOGGER.debug(
            "Push for unknown device id=%s name=%s tag=%s type=%s",
            data.get("deviceId"),
            data.get("deviceName"),
            push_tag,
            push_type,
        )
        return

    if sdk_state is None:
        sdk_state = attribute_push_to_sdk_state(push_tag, push_type, data)
    if not sdk_state:
        return

    store = coordinator.ensure_device_store(device_id)
    if merge_sdk_state(store, sdk_state):
        # An SSE status push that flips online registers the entities cloud mode skipped
        # while the mower was offline (no-op once they exist).
        coordinator.note_device_online(device_id)
        _LOGGER.debug(
            "Applied SSE push to HA device %s tag=%s type=%s keys=%s",
            device_id,
            push_tag,
            push_type,
            sorted(sdk_state.keys()),
        )
        await coordinator.async_handle_sse_push(device_id)


async def apply_push_to_coordinator(
    coordinator: "MammotionDataUpdateCoordinator",
    push_tag: str,
    push_type: int,
    data: dict[str, Any],
    sdk_state: dict[str, Any] | None = None,
) -> None:
    """SSE sink: route ``attribute`` / ``notify`` pushes to the appropriate handler.

    ``pushTag=sc, pushType=1`` (server-initiated SSE teardown, e.g. connection
  limit exceeded) is handled by the SDK ``disconnect_callback`` in ``__init__.py``,
    not through this sink.
    """
    if push_tag == "progress" and push_type == 1:
        device_id = normalize_device_id(data.get("deviceId"))
        if device_id not in coordinator.devices:
            device_id = coordinator.resolve_device_id(data.get("deviceName"))
        if not device_id or device_id not in coordinator.devices:
            return
        try:
            progress = float(data.get("progress"))
            if isinstance(data.get("progress"), bool) or not 0 <= progress <= 100:
                return
        except (TypeError, ValueError):
            return
        store = coordinator.ensure_device_store(device_id)
        previous = store.get("firmware_upgrade") or {}
        upgrade = {key: data[key] for key in (
            "oldVersion", "newVersion", "upgradeStatus", "failReason", "otaId", "createTimestamp"
        ) if key in data}
        upgrade["progress"] = progress
        store["firmware_upgrade"] = upgrade
        failed = str(data.get("upgradeStatus", "")).lower() in {"failed", "fail", "error"}
        complete = progress == 100 and not failed
        version = str(data.get("newVersion") or "").strip()
        if complete and version:
            merge_sdk_state(store, {"firmwareVersion": version})
            coordinator.devices[device_id].firmware_version = version
            coordinator.sync_device_registry(device_id)
        coordinator.async_notify_entities(device_id)
        if complete and not (
            previous.get("progress") == 100
            and previous.get("otaId") == upgrade.get("otaId")
            and previous.get("newVersion") == upgrade.get("newVersion")
        ):
            async def refresh_after_upgrade() -> None:
                coordinator._details_refreshed_at.pop(device_id, None)
                await coordinator._oauth_update_device_details(device_id)
                # The detail API may lag the completed OTA notification.
                if version and store.get("firmware_upgrade") == upgrade:
                    merge_sdk_state(store, {"firmwareVersion": version})
                    coordinator.devices[device_id].firmware_version = version
                    coordinator.sync_device_registry(device_id)
                    coordinator.async_notify_entities(device_id)

            coordinator.config_entry.async_create_background_task(
                coordinator.hass, refresh_after_upgrade(), f"mammotion_ota_details_{device_id}"
            )
        return
    if push_tag == "progress" and push_type == 2:
        device_id = normalize_device_id(data.get("deviceId"))
        if device_id not in coordinator.devices:
            device_id = coordinator.resolve_device_id(data.get("deviceName"))
        if not device_id or device_id not in coordinator.devices or coordinator.is_local:
            return
        try:
            complete = not isinstance(data.get("progress"), bool) and float(data.get("progress")) == 100
        except (TypeError, ValueError):
            return
        if not complete or not data.get("mapFilePath") or not data.get("mapFileHash"):
            return
        from .cloud_work_map import async_refresh_cloud_work_map

        info = {"mapPath": data["mapFilePath"], "mapHash": data["mapFileHash"], "progress": 100}

        async def download_pushed_map() -> None:
            try:
                await async_refresh_cloud_work_map(
                    coordinator.hass, device_id, pushed_info=info
                )
            except Exception:
                _LOGGER.exception("Pushed cloud map update failed for %s", device_id)

        coordinator.config_entry.async_create_background_task(
            coordinator.hass, download_pushed_map(), f"mammotion_pushed_map_{device_id}"
        )
        return
    if push_tag == "progress":
        return
    if push_tag == "notify":
        await _handle_notify_push(coordinator, push_type, data)
        return
    await _handle_attribute_push(coordinator, push_tag, push_type, data, sdk_state)
