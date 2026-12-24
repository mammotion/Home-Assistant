"""Sensor platform for Mammotion SDK integration (SSE-driven)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta
import re
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfArea, UnitOfLength, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify
  
from .deprecation import (
    async_purge_job_status_sensors,
    async_purge_removed_network_sensors,
    async_purge_sensors_unsupported_by_mode,
)
from .statistics_migration import async_migrate_sensor_statistics
from .const import (
    BLOCKING_SELF_CHECK_STATUS_CODES,
    DEVICE_STATUS_OPTIONS,
    DOMAIN,
    ENTITY_KEY_BATTERY_LEVEL,
    ENTITY_KEY_DEVICE_NICKNAME,
    ENTITY_KEY_ELAPSED_TIME,
    ENTITY_KEY_FOUR_G_SIGNAL_GRID,
    ENTITY_KEY_LEFT_TIME,
    ENTITY_KEY_LAST_ONLINE,
    ENTITY_KEY_LOCAL_CONNECTION_STATUS,
    ENTITY_KEY_ERROR_CODE,
    ENTITY_KEY_MILEAGE,
    ENTITY_KEY_WORK_TIME,
    ENTITY_KEY_BAT_CYCLES,
    ENTITY_KEY_BLADE_USED_TIME,
    ENTITY_KEY_TASK_REPORT,
    ENTITY_KEY_MODEL,
    ENTITY_KEY_NEXT_SCHEDULED_JOB,
    ENTITY_KEY_ONLINE,
    ENTITY_KEY_SELF_CHECK_STATUS,
    SELF_CHECK_STATUS_OPTIONS,
    ENTITY_KEY_MAIN_STATUS,
    ENTITY_KEY_VERSION,
    ENTITY_KEY_WIFI_ENABLE,
    ENTITY_KEY_WIFI_SIGNAL_GRID,
    ENTITY_KEY_WORK_AREA,
    ENTITY_KEY_REMAIN_AREA,
    ENTITY_KEY_WORK_PROGRESS,
    LOCAL_CONNECTION_STATUS_OPTIONS,
    ONLINE_STATUS_OPTIONS,
    WIFI_STATUS_OPTIONS,
)
from robotmower_sdk import event_name, event_names, ha_work_data_attributes
from robotmower_sdk.event_codes import EVENT_LANGUAGES

from .coordinator import MammotionDataUpdateCoordinator
from .entity import (
    MammotionEntity,
    get_device_icon,
    get_device_model,
    get_device_sw_version,
)

from .job_ui import job_ui_mode, show_job_metrics
from .platform_registry import setup_device_platform
from .utils import normalize_nickname_display, safe_float, safe_int
from .device_status import device_status_from_store
from .error_codes import describe_error, preload_error_map


def is_charging_status(value: Any) -> bool:
    code = safe_int(value)
    return code is not None and 1 <= code <= 5


def _report_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    parsed = dt_util.parse_datetime(value.strip())
    if parsed is None:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt_util.get_default_time_zone())
    return parsed


def _format_triggered_time(ts_ms: Any) -> str | None:
    parsed = safe_int(ts_ms)
    if parsed is None:
        return None
    try:
        dt = dt_util.utc_from_timestamp(parsed / 1000 if parsed > 100_000_000_000 else parsed)
        return dt.astimezone(dt_util.get_default_time_zone()).strftime("%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError, OSError):
        return None


def _timestamp_datetime(value: Any) -> datetime | None:
    """Epoch (ms or s) → aware datetime for a TIMESTAMP sensor.

    The cloud mixes seconds and milliseconds depending on the push payload, so the
    magnitude decides the unit here instead of trusting one board's convention.
    """
    parsed = safe_int(value)
    if parsed is None or parsed <= 0:
        return None
    try:
        return dt_util.utc_from_timestamp(parsed / 1000 if parsed > 100_000_000_000 else parsed)
    except (TypeError, ValueError, OSError):
        return None


# Scheduled jobs repeat on weekdays; Python's weekday() uses Monday=0.
_SCHEDULE_WEEKDAYS: dict[str, int] = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}
_SCHEDULE_CLOCK_RE = re.compile(r"^(\d{1,2}):(\d{2})(?::(\d{2}))?$")


def _schedule_clock(value: Any) -> tuple[int, int, int] | None:
    """Plans store a clock time ("HH:mm", sometimes with seconds), never a calendar date."""
    match = _SCHEDULE_CLOCK_RE.match(str(value or "").strip())
    if match is None:
        return None
    hour, minute = int(match.group(1)), int(match.group(2))
    second = int(match.group(3) or 0)
    if hour > 23 or minute > 59 or second > 59:
        return None
    return hour, minute, second


def _job_enabled(job: dict[str, Any]) -> bool:
    """Only an explicit off value excludes a job; unknown must not hide the next run."""
    enabled = job.get("enabled")
    if isinstance(enabled, bool):
        return enabled
    if isinstance(enabled, (int, float)):
        return bool(enabled)
    if isinstance(enabled, str):
        return enabled.strip().lower() not in {"0", "false", "off", "no"}
    return True


def _next_job_occurrence(
    now: datetime,
    clock: tuple[int, int, int],
    allowed: set[int],
) -> datetime | None:
    """Soonest local run strictly after ``now``; an empty weekday list repeats daily."""
    hour, minute, second = clock
    for offset in range(8):
        day = now.date() + timedelta(days=offset)
        candidate = datetime.combine(day, time(hour, minute, second), tzinfo=now.tzinfo)
        if candidate <= now:
            continue
        if allowed and candidate.weekday() not in allowed:
            continue
        return candidate
    return None


def next_scheduled_job(
    store: dict[str, Any] | None,
) -> tuple[datetime | None, dict[str, Any] | None]:
    """Resolve the soonest upcoming run across the enabled scheduled jobs."""
    if not isinstance(store, dict):
        return None, None
    jobs = store.get("oauth_scheduled_jobs")
    if not isinstance(jobs, list):
        return None, None
    now = dt_util.now()
    best: tuple[datetime, dict[str, Any]] | None = None
    for job in jobs:
        if not isinstance(job, dict) or not _job_enabled(job):
            continue
        clock = _schedule_clock(job.get("trigger_time"))
        if clock is None:
            continue
        allowed = {
            _SCHEDULE_WEEKDAYS[str(day).strip().lower()]
            for day in (job.get("weekdays") or [])
            if str(day).strip().lower() in _SCHEDULE_WEEKDAYS
        }
        run_at = _next_job_occurrence(now, clock, allowed)
        if run_at is not None and (best is None or run_at < best[0]):
            best = (run_at, job)
    if best is None:
        return None, None
    return best


def _compact_error_history_item(item: dict[str, Any]) -> dict[str, Any]:
    """History stores only the code and time. Look up the description when displaying it."""
    compact: dict[str, Any] = {}
    for key in ("kind", "code", "timestamp", "triggered_time"):
        if item.get(key) is not None:
            compact[key] = item[key]
    return compact


def _history_timestamp_seconds(item: dict[str, Any]) -> float:
    timestamp = safe_int(item.get("timestamp")) or 0
    return timestamp / 1000 if timestamp > 100_000_000_000 else float(timestamp)


def _newest_unique_history(
    items: list[dict[str, Any]],
    *,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Sort newest first, drop duplicates, and keep at most ``limit`` rows."""
    ordered = sorted(items, key=_history_timestamp_seconds, reverse=True)
    unique: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for item in ordered:
        key = (
            item.get("kind"),
            item.get("code", item.get("description")),
            item.get("timestamp"),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
        if len(unique) == limit:
            break
    return unique


def _merge_history(
    errors: list[dict[str, Any]],
    events: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Keep up to 20 faults and 20 events, newest first.

    Faults and work events are shown in separate lists, so one must not take
    the other's slots: a new event would otherwise push out the oldest fault.
    """
    merged = [
        *_newest_unique_history(errors),
        *_newest_unique_history(events),
    ]
    return sorted(merged, key=_history_timestamp_seconds, reverse=True)


def _error_locales(code: Any) -> dict[str, dict[str, Any]]:
    return {
        language: detail
        for language in EVENT_LANGUAGES
        if (detail := describe_error(code, language)) is not None
    }


def _append_coded_history(
    recent_errors: list[dict[str, Any]],
    records: Any,
    language: str,
) -> None:
    """Fault history looks up the error table only. Codes such as 1004 also exist as work events and must stay faults."""
    for item in (records or [])[:20]:
        if not isinstance(item, dict):
            continue
        code = item.get("code")
        detail = describe_error(code, language)
        if not detail:
            continue
        recent_errors.append(
            {
                **detail,
                "locales": _error_locales(code),
                "timestamp": item.get("timestamp"),
                "triggered_time": _format_triggered_time(item.get("timestamp")),
            }
        )


def _online_display(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "online" if value else "offline"
    if isinstance(value, (int, float)):
        return "online" if int(value) else "offline"
    if isinstance(value, str) and value.strip().isdigit():
        return "online" if int(value.strip()) else "offline"
    return None


def _binary_signal_status(value: Any, *, on_value: str, off_value: str) -> str | None:
    code = safe_int(value)
    if code is None:
        if isinstance(value, bool):
            code = 1 if value else 0
        else:
            return None
    return on_value if code == 1 else off_value


def _four_g_radio_available(value: Any) -> bool:
    """True when the mower reports 4G as available (enable flag == 1)."""
    return (
        _binary_signal_status(value, on_value="available", off_value="No signal")
        == "available"
    )


def _self_check_icon(code: int | None) -> str:
    if code is None or code == 0:
        return "mdi:help-circle-outline"
    if code == 10:
        return "mdi:shield-check-outline"
    if code in BLOCKING_SELF_CHECK_STATUS_CODES:
        return "mdi:alert-octagon-outline"
    return "mdi:alert-circle-outline"


def _signal_grid_icon(value: Any, *, wifi: bool) -> str:
    grid = safe_int(value)
    if grid is None:
        return "mdi:wifi-strength-alert-outline" if wifi else "mdi:signal-cellular-outline"
    grid = min(4, max(0, grid))
    if wifi:
        return "mdi:wifi-strength-outline" if grid == 0 else f"mdi:wifi-strength-{grid}"
    if grid == 0:
        return "mdi:signal-cellular-outline"
    # MDI has signal-cellular-1..3 only (no -4); map full bars to -3.
    return f"mdi:signal-cellular-{min(grid, 3)}"


_SENSOR_MODE_BOTH = "both"
_SENSOR_MODE_CLOUD = "cloud"
_SENSOR_MODE_LOCAL = "local"


@dataclass(frozen=True, slots=True)
class MammotionSensorEntityDescription:
    """Metadata for sensors that only read one coordinator store key."""

    key: str
    store_key: str
    mode: str = _SENSOR_MODE_BOTH
    translation_key: str | None = None
    icon: str | None = None
    device_class: SensorDeviceClass | None = None
    native_unit_of_measurement: str | None = None
    suggested_unit_of_measurement: str | None = None
    state_class: SensorStateClass | None = None
    entity_category: EntityCategory | None = None
    value_kind: str = "raw"
    job_metrics: bool = False
    runtime: bool = False
    diagnostic: bool = False


def _sensor_from_description(
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
    description: MammotionSensorEntityDescription,
) -> SensorEntity:
    if description.diagnostic:
        return DiagnosticStoreKeySensor(coordinator, device_id, description)
    if description.runtime:
        return RuntimeStoreKeySensor(coordinator, device_id, description)
    return StoreKeySensor(coordinator, device_id, description)


def _sensors_for_device(
    coordinator: MammotionDataUpdateCoordinator, device_id: str
) -> list[SensorEntity]:
    mode = _SENSOR_MODE_LOCAL if coordinator.is_local else _SENSOR_MODE_CLOUD
    entities: list[SensorEntity] = [
        _sensor_from_description(coordinator, device_id, description)
        for description in _STORE_KEY_SENSORS
        if description.mode in (_SENSOR_MODE_BOTH, mode)
    ]
    entities.extend(
        cls(coordinator, device_id)
        for cls, spec_mode in _CUSTOM_SENSOR_SPECS
        if spec_mode in (_SENSOR_MODE_BOTH, mode)
    )
    return entities


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    await hass.async_add_executor_job(preload_error_map)
    if not hass.data.get(f"{DOMAIN}_statistics_migrated"):
        await async_migrate_sensor_statistics(hass)
        hass.data[f"{DOMAIN}_statistics_migrated"] = True

    coordinator: MammotionDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    registry = er.async_get(hass)
    for device_id in coordinator.devices:
        unique_id = f"{device_id}_{ENTITY_KEY_ERROR_CODE}"
        existing_id = registry.async_get_entity_id("sensor", DOMAIN, unique_id)
        if existing_id and not existing_id.endswith(f"_{ENTITY_KEY_ERROR_CODE}"):
            registry.async_update_entity(
                existing_id,
                new_entity_id=f"{existing_id}_{ENTITY_KEY_ERROR_CODE}",
            )
    async_purge_job_status_sensors(hass, entry.entry_id)
    async_purge_removed_network_sensors(hass, entry.entry_id)
    async_purge_sensors_unsupported_by_mode(
        hass, entry.entry_id, is_local=coordinator.is_local
    )

    setup_device_platform(
        hass,
        entry.entry_id,
        coordinator,
        lambda device_id: _sensors_for_device(coordinator, device_id),
        async_add_entities,
        update_before_add=True,
    )


class MammotionSensor(MammotionEntity, SensorEntity):
    """Base sensor reading coordinator device state via SSE."""

    _attr_has_entity_name = True


class RuntimeMammotionSensor(MammotionSensor):
    """Sensor whose value depends on live device telemetry."""

    @property
    def available(self) -> bool:
        if not super().available:
            return False
        # Keep last-known values visible when online is unknown (e.g. SSE reconnecting).
        return self.get_device_data("online") is not False


class DiagnosticMammotionSensor(RuntimeMammotionSensor):
    """Secondary telemetry shown in the device Diagnostic section."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC


_UNSET_COUNTER_VALUES = frozenset({0xFFFF, 0xFFFFFFFF})


def store_key_native_value(
    store: dict[str, Any] | None,
    description: MammotionSensorEntityDescription,
) -> Any:
    """Map one coordinator store field to a sensor native value."""
    if description.job_metrics and not show_job_metrics(job_ui_mode(store)):
        return None
    raw = None if not isinstance(store, dict) else store.get(description.store_key)
    kind = description.value_kind
    if kind == "int":
        return safe_int(raw)
    if kind == "counter":
        value = safe_int(raw)
        # The mower fills unset u16/u32 counters with all ones (65535 seen for bat_cycles).
        # Reporting that as a reading would break total_increasing statistics.
        if value is None or value < 0 or value in _UNSET_COUNTER_VALUES:
            return None
        return value
    if kind == "float":
        return safe_float(raw)
    if kind == "timestamp":
        return _timestamp_datetime(raw)
    if kind == "nickname":
        return normalize_nickname_display(raw)
    if kind == "model":
        if raw in (None, "", "Unknown"):
            return None
        return str(raw)
    return raw


class StoreKeySensor(MammotionSensor):
    """Sensor defined by ``MammotionSensorEntityDescription``."""

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        device_id: str,
        description: MammotionSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, device_id, description.key)
        self._spec = description
        self._attr_translation_key = description.translation_key
        self._attr_icon = description.icon
        self._attr_device_class = description.device_class
        self._attr_native_unit_of_measurement = description.native_unit_of_measurement
        self._attr_suggested_unit_of_measurement = description.suggested_unit_of_measurement
        self._attr_state_class = description.state_class
        if description.entity_category is not None:
            self._attr_entity_category = description.entity_category

    @property
    def native_value(self) -> Any:
        return store_key_native_value(self.get_device_data(), self._spec)


class RuntimeStoreKeySensor(StoreKeySensor, RuntimeMammotionSensor):
    """Store-key sensor that follows live telemetry availability."""


class DiagnosticStoreKeySensor(StoreKeySensor, DiagnosticMammotionSensor):
    """Store-key sensor shown under Diagnostics."""


class ErrorCodeSensor(RuntimeMammotionSensor):
    """Current mower fault with decoded details and recent fault history."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_ERROR_CODE)
        self._attr_translation_key = ENTITY_KEY_ERROR_CODE
        self._attr_icon = "mdi:alert-circle-outline"

    @property
    def native_value(self) -> int:
        code = safe_int(self.get_device_data("error_code")) or 0
        language = getattr(self.coordinator.hass.config, "language", "zh")
        # This value comes from the fault channel. A work event with the same code must not hide the fault.
        return code if describe_error(code, language) else 0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs: dict[str, Any] = {}
        language = getattr(self.coordinator.hass.config, "language", "zh")
        decoded = describe_error(self.native_value, language) or {}
        recent_errors: list[dict[str, Any]] = []
        _append_coded_history(
            recent_errors,
            self.get_device_data("recent_device_errors"),
            language,
        )
        _append_coded_history(
            recent_errors,
            self.get_device_data("recent_cloud_errors"),
            language,
        )
        recent_events: list[dict[str, Any]] = []
        for item in (self.get_device_data("recent_device_events") or [])[:20]:
            if not isinstance(item, dict):
                continue
            # The cache has no translation. Look up the event table by code when the list opens.
            name = event_name(item.get("code"), language)
            event_item = {
                "kind": "event",
                "code": item.get("code"),
                "timestamp": item.get("timestamp"),
                "triggered_time": _format_triggered_time(item.get("timestamp")),
            }
            if name:
                event_item["description"] = name
                event_item["locales"] = event_names(item.get("code"))
            recent_events.append(event_item)
        # Faults and work events each keep 20 rows. Capping the combined list let an
        # event code push out the oldest fault and made the error count drop.
        recent_errors = [
            _compact_error_history_item(item)
            for item in _merge_history(recent_errors, recent_events)
        ]
        # error_message / recommended_action used to repeat implication / solution.
        # The time only belongs to a current fault; with code 0 it was a stale value.
        current = self.native_value != 0
        attrs.update(
            {
                "description": decoded.get("description"),
                "locales": _error_locales(self.native_value),
                "implication": decoded.get("implication"),
                "solution": decoded.get("solution"),
                "timestamp": self.get_device_data("error_timestamp") if current else None,
                # Faults and work events together (each item has kind), newest first.
                "recent_history": recent_errors,
            }
        )
        return attrs


class VersionSensor(MammotionSensor):
    """REST firmware version."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_VERSION)
        self._attr_translation_key = ENTITY_KEY_VERSION
        self._attr_icon = "mdi:chip"

    @property
    def native_value(self) -> str | None:
        return get_device_sw_version(self.get_device_data(), self._device_info)


class ModelSensor(DiagnosticMammotionSensor):
    """REST device model; ``device_icon`` attribute is used by the Mammotion panel."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_MODEL)
        self._attr_translation_key = ENTITY_KEY_MODEL
        self._attr_icon = "mdi:robot-mower"

    @property
    def native_value(self) -> str | None:
        return get_device_model(self.get_device_data(), self._device_info)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        icon = get_device_icon(self.get_device_data(), self._device_info)
        # Only the detail product image counts. Until that request finishes, omit it so the panel does not draw the list image or the local file.
        checked = bool(icon) or self.coordinator.cloud_device_icon_checked(self.device_id)
        if not checked:
            return {}
        attrs: dict[str, Any] = {"device_icon_checked": True}
        if icon:
            attrs["device_icon"] = icon
        return attrs


class OnlineSensor(MammotionSensor):
    """Online flag: updated from REST device details and SSE ``mainStatus``."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_ONLINE)
        self._attr_translation_key = ENTITY_KEY_ONLINE
        self._attr_device_class = SensorDeviceClass.ENUM
        self._attr_options = list(ONLINE_STATUS_OPTIONS)

    @property
    def native_value(self) -> str | None:
        return _online_display(self.get_device_data("online"))

    @property
    def icon(self) -> str:
        return (
            "mdi:cloud-off-outline"
            if self.native_value == "offline"
            else "mdi:cloud-check-outline"
        )


class LocalConnectionStatusSensor(MammotionSensor):
    """State of the local WSS transport, independent of mower online state."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_LOCAL_CONNECTION_STATUS)
        self._attr_translation_key = ENTITY_KEY_LOCAL_CONNECTION_STATUS
        self._attr_device_class = SensorDeviceClass.ENUM
        self._attr_options = list(LOCAL_CONNECTION_STATUS_OPTIONS)

    @property
    def native_value(self) -> str | None:
        value = self.get_device_data("local_connection_status")
        return value if value in LOCAL_CONNECTION_STATUS_OPTIONS else None

    @property
    def icon(self) -> str:
        return {
            "connected": "mdi:lan-connect",
            "reconnecting": "mdi:lan-pending",
            "connecting": "mdi:lan-pending",
            "disconnected": "mdi:lan-disconnect",
            "failed": "mdi:lan-disconnect",
        }.get(self.native_value, "mdi:lan-disconnect")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # The panel's connection badge reads this from the link entity.
        attrs: dict[str, Any] = {
            "live_connect_pending": self.coordinator.live_connect_pending_for(self.device_id),
        }
        # Epoch seconds of when the link entered connecting/reconnecting. The panel uses it to
        # stop showing "connecting" forever when the mower stays unreachable.
        since = self.get_device_data("local_connection_since")
        if isinstance(since, (int, float)) and since > 0:
            attrs["local_connection_since"] = float(since)
        # The mower pushed ticket_invalid enable=0: Local Access is off. The switch dialog
        # reads this to show "Local Access Disabled" without waiting for a refresh.
        if self.get_device_data("local_access_disabled"):
            attrs["local_access_disabled"] = True
        return attrs


class MainStatusSensor(RuntimeMammotionSensor):
    """Work status from SSE ``mainStatus``."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_MAIN_STATUS)
        self._attr_translation_key = ENTITY_KEY_MAIN_STATUS
        self._attr_icon = "mdi:robot-mower"
        self._attr_device_class = SensorDeviceClass.ENUM
        self._attr_options = list(DEVICE_STATUS_OPTIONS)

    @property
    def available(self) -> bool:
        # Offline is a state of this sensor, not a reason to hide it.
        return self.device_id in self.coordinator.devices

    @property
    def native_value(self) -> str | None:
        return device_status_from_store(self.get_device_data())



class SelfCheckStatusSensor(RuntimeMammotionSensor):
    """SSE pushType 3 — selfCheckStatus as HA enum (state translated via strings)."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_SELF_CHECK_STATUS)
        self._attr_translation_key = ENTITY_KEY_SELF_CHECK_STATUS
        self._attr_device_class = SensorDeviceClass.ENUM
        self._attr_options = list(SELF_CHECK_STATUS_OPTIONS)

    def _self_check_code(self) -> int | None:
        return safe_int(self.get_device_data("self_check_status"))

    @property
    def native_value(self) -> str | None:
        code = self._self_check_code()
        if code is None or code == 0:
            return None
        # Codes outside the enum cannot be written as state. HA would reject every coordinator update and spam the log.
        text = str(code)
        if text not in SELF_CHECK_STATUS_OPTIONS:
            return None
        return text

    @property
    def icon(self) -> str:
        return _self_check_icon(self._self_check_code())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "raw_error_code": self.get_device_data("self_check_status"),
            "triggered_time": _format_triggered_time(
                self.get_device_data("self_check_create_timestamp")
            ),
        }


class BatteryLevelSensor(RuntimeMammotionSensor):
    """SSE pushType 6 — batteryPercentage."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_BATTERY_LEVEL)
        self._attr_translation_key = ENTITY_KEY_BATTERY_LEVEL
        self._attr_device_class = SensorDeviceClass.BATTERY
        self._attr_native_unit_of_measurement = PERCENTAGE
        self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> int | None:
        return safe_int(self.get_device_data("battery_level"))

    @property
    def icon(self) -> str | None:
        if is_charging_status(self.get_device_data("charge_status")):
            return "mdi:battery-charging"
        value = self.native_value
        if value is None:
            return "mdi:battery-unknown"
        if value <= 10:
            return "mdi:battery-10"
        if value >= 100:
            return "mdi:battery"
        level = min(90, max(20, int(value // 10 * 10)))
        return f"mdi:battery-{level}"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"charge_status": safe_int(self.get_device_data("charge_status"))}


class WifiEnableSensor(RuntimeMammotionSensor):
    """SSE pushType 9 — wifiEnable (read-only status)."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_WIFI_ENABLE)
        self._attr_translation_key = ENTITY_KEY_WIFI_ENABLE
        self._attr_device_class = SensorDeviceClass.ENUM
        self._attr_options = list(WIFI_STATUS_OPTIONS)

    @property
    def icon(self) -> str:
        return "mdi:wifi" if self.native_value == "connected" else "mdi:wifi-off"

    @property
    def native_value(self) -> str | None:
        return _binary_signal_status(
            self.get_device_data("wifi_enable"),
            on_value="connected",
            off_value="disconnected",
        )


class WifiSignalGridSensor(RuntimeMammotionSensor):
    """SSE pushType 9 — wifiSignalGrid."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_WIFI_SIGNAL_GRID)
        self._attr_translation_key = ENTITY_KEY_WIFI_SIGNAL_GRID
        self._attr_icon = "mdi:wifi-strength-4"
        self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> int | None:
        return safe_int(self.get_device_data("wifi_signal_grid"))

    @property
    def icon(self) -> str:
        return _signal_grid_icon(self.native_value, wifi=True)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "ssid": self.get_device_data("wifi_ssid"),
            "ip_address": self.get_device_data("wifi_ip"),
            "mac_address": self.get_device_data("wifi_mac"),
            "network_info": self.get_device_data("network_info") or {},
        }


class FourGSignalGridSensor(RuntimeMammotionSensor):
    """SSE pushType 9 — fourGSignalGrid."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_FOUR_G_SIGNAL_GRID)
        self._attr_translation_key = ENTITY_KEY_FOUR_G_SIGNAL_GRID
        self._attr_icon = "mdi:signal-cellular-outline"
        self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self) -> bool:
        if not super().available:
            return False
        return _four_g_radio_available(self.get_device_data("four_g_enable"))

    @property
    def native_value(self) -> int | None:
        return safe_int(self.get_device_data("four_g_signal_grid"))

    @property
    def icon(self) -> str:
        return _signal_grid_icon(self.native_value, wifi=False)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "imei": self.get_device_data("four_g_imei"),
            "ip_address": self.get_device_data("four_g_ip"),
            "apn": self.get_device_data("four_g_apn"),
            "network_info": self.get_device_data("network_info") or {},
        }


class TaskReportSensor(MammotionSensor):
    """Latest local job report."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: MammotionDataUpdateCoordinator,
        device_id: str,
    ) -> None:
        super().__init__(
            coordinator,
            device_id,
            ENTITY_KEY_TASK_REPORT,
        )
        self._attr_translation_key = ENTITY_KEY_TASK_REPORT
        self._attr_icon = "mdi:file-document-outline"
        self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self) -> datetime | None:
        """Return the end time of the latest job report."""
        reports = self.get_device_data("task_reports") or []

        if not reports:
            return None

        latest = reports[0]

        work = (
            latest.get("work_data")
            if isinstance(latest.get("work_data"), dict)
            else {}
        )

        # The SDK formats report times in the HA time zone without an offset
        # (parse_work_data gets hass.config.time_zone), so attach that zone here.
        # A report without an end time has no state; the resource id is not a time.
        return _report_datetime(work.get("作业结束时间") or work.get("End time"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose the latest Job Report as HA attributes."""
        attrs: dict[str, Any] = {}
        reports = list(self.get_device_data("task_reports") or [])

        if not reports:
            return attrs

        latest = reports[0]

        work = (
            latest.get("work_data")
            if isinstance(latest.get("work_data"), dict)
            else {}
        )

        attrs.update(ha_work_data_attributes(work))

        # ------------------------------------------------------------------
        # Report ID
        # ------------------------------------------------------------------

        report_id = (
            work.get("Report ID")
            or latest.get("resource_id")
            or latest.get("work_report_id")
            or latest.get("workReportId")
        )

        if report_id:
            attrs["report_id"] = str(report_id)

        # ------------------------------------------------------------------
        # Update Time
        # ------------------------------------------------------------------

        update_time = (
            work.get("Update Time")
            or latest.get("update_time")
            or latest.get("updated_time")
            or latest.get("updateTime")
            or latest.get("updatedTime")
        )

        if update_time:
            attrs["update_time"] = update_time

        # Direct URL used by the Job Report More Info view. Keep the compact
        # task_reports entry below for the embedded Mammotion panel.
        view_url = latest.get("view_url")
        if view_url:
            attrs["view_url"] = str(view_url)

        # ------------------------------------------------------------------
        # Remove internal HA/resource metadata
        # ------------------------------------------------------------------

        attrs.pop("resource_id", None)
        attrs.pop("report_count", None)

        attrs.pop("Resource ID", None)
        attrs.pop("View url", None)
        attrs.pop("Icon", None)
        attrs.pop("Friendly name", None)

        # Compact list for the Lovelace panel (not copied onto every entity).
        attrs["task_reports"] = [
            {
                "resource_id": report.get("resource_id"),
                "title": report.get("title"),
                "view_url": report.get("view_url"),
            }
            for report in reports[:5]
            if isinstance(report, dict)
        ]

        return attrs


class NextScheduledJobSensor(MammotionSensor):
    """Next run of an enabled scheduled job.

    Plans only carry a clock time plus repeat weekdays, so the state is resolved to the
    next matching local datetime. Not diagnostic: this is meant to drive automations.
    """

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_NEXT_SCHEDULED_JOB)
        self._attr_translation_key = ENTITY_KEY_NEXT_SCHEDULED_JOB
        self._attr_icon = "mdi:calendar-clock"
        self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self) -> datetime | None:
        return next_scheduled_job(self.get_device_data())[0]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        job = next_scheduled_job(self.get_device_data())[1] or {}
        attrs = {
            "task_name": job.get("task_name"),
            "plan_id": job.get("plan_id"),
            "trigger_time": job.get("trigger_time"),
            "weekdays": list(job.get("weekdays") or []),
            "zone_count": job.get("zone_count"),
            "cutting_height_mm": job.get("cutting_height_mm"),
            "speed": job.get("speed"),
        }
        return {key: value for key, value in attrs.items() if value is not None}


# Kept out of const.py on purpose: this entity is additive and the shared constants module
# stays untouched. The key is still the unique_id suffix, so it must not clash.
ENTITY_KEY_NEXT_JOB_MINUTES = "next_job_minutes"
_NEXT_JOB_MINUTES_OBJECT_ID = "next_job_minutes"


class NextJobMinutesSensor(MammotionSensor):
    """Minutes left until the next scheduled job, as a plain number.

    The timestamp sensor above needs a template trigger, and the numeric state trigger
    cannot read a datetime. A countdown in minutes lets the user pick this entity in the
    automation editor and just type the number, e.g. "below 30" for half an hour ahead.
    """

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, ENTITY_KEY_NEXT_JOB_MINUTES)
        self._attr_translation_key = ENTITY_KEY_NEXT_JOB_MINUTES
        self._attr_icon = "mdi:timer-sand"
        # duration + minutes so the UI shows the unit next to the value and next to the
        # threshold the user types.
        self._attr_device_class = SensorDeviceClass.DURATION
        self._attr_native_unit_of_measurement = UnitOfTime.MINUTES
        self._attr_state_class = SensorStateClass.MEASUREMENT
        # The base class only derives entity_id for keys listed in the shared constants
        # module, and the id must not follow the translated entity name.
        prefix = slugify(self._display_name or "")
        if prefix:
            self.entity_id = f"sensor.{prefix}_{_NEXT_JOB_MINUTES_OBJECT_ID}"

    @property
    def native_value(self) -> int | None:
        run_at = next_scheduled_job(self.get_device_data())[0]
        if run_at is None:
            return None
        # Floored, not rounded: "below 30" then fires exactly while less than 30 minutes
        # are left. Clamped because the plan keeps today's time until the store refreshes.
        remaining = (run_at - dt_util.now()).total_seconds()
        return max(0, int(remaining // 60))

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # The countdown does not come from telemetry: offline mowers get no updates, and a
        # plan that is hours away would keep the same value until the next poll. A one
        # minute tick keeps it fresh, and HA drops the write when the minute did not change.
        self.async_on_remove(
            async_track_time_interval(
                self.hass, self._async_refresh_countdown, timedelta(minutes=1)
            )
        )

    async def _async_refresh_countdown(self, _now: datetime) -> None:
        self.async_write_ha_state()


_STORE_KEY_SENSORS: tuple[MammotionSensorEntityDescription, ...] = (
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_DEVICE_NICKNAME,
        store_key="device_nickname",
        translation_key=ENTITY_KEY_DEVICE_NICKNAME,
        icon="mdi:tag-text-outline",
        value_kind="nickname",
    ),
    # Not diagnostic on purpose: diagnostic entities are hidden in the automation
    # editor's entity picker, and "offline for N minutes" is a first-class trigger.
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_LAST_ONLINE,
        store_key="last_online_timestamp",
        translation_key=ENTITY_KEY_LAST_ONLINE,
        icon="mdi:clock-check-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_kind="timestamp",
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_WORK_AREA,
        store_key="work_area",
        translation_key=ENTITY_KEY_WORK_AREA,
        icon="mdi:texture-box",
        native_unit_of_measurement=UnitOfArea.SQUARE_METERS,
        state_class=SensorStateClass.MEASUREMENT,
        value_kind="float",
        job_metrics=True,
        runtime=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_WORK_PROGRESS,
        store_key="work_progress",
        translation_key=ENTITY_KEY_WORK_PROGRESS,
        icon="mdi:progress-clock",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_kind="float",
        job_metrics=True,
        runtime=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_ELAPSED_TIME,
        store_key="elapsed_time",
        mode=_SENSOR_MODE_CLOUD,
        translation_key=ENTITY_KEY_ELAPSED_TIME,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        value_kind="float",
        job_metrics=True,
        runtime=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_LEFT_TIME,
        store_key="left_time",
        translation_key=ENTITY_KEY_LEFT_TIME,
        icon="mdi:timer-outline",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        value_kind="float",
        job_metrics=True,
        runtime=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_REMAIN_AREA,
        store_key="remain_area",
        translation_key=ENTITY_KEY_REMAIN_AREA,
        icon="mdi:vector-square",
        native_unit_of_measurement=UnitOfArea.SQUARE_METERS,
        state_class=SensorStateClass.MEASUREMENT,
        value_kind="float",
        job_metrics=True,
        runtime=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_MILEAGE,
        store_key="mileage",
        mode=_SENSOR_MODE_LOCAL,
        translation_key=ENTITY_KEY_MILEAGE,
        icon="mdi:map-marker-distance",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.METERS,
        suggested_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_kind="counter",
        diagnostic=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_WORK_TIME,
        store_key="work_time",
        mode=_SENSOR_MODE_LOCAL,
        translation_key=ENTITY_KEY_WORK_TIME,
        icon="mdi:timer-outline",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_kind="counter",
        diagnostic=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_BAT_CYCLES,
        store_key="bat_cycles",
        mode=_SENSOR_MODE_LOCAL,
        translation_key=ENTITY_KEY_BAT_CYCLES,
        icon="mdi:battery-sync",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_kind="counter",
        diagnostic=True,
    ),
    MammotionSensorEntityDescription(
        key=ENTITY_KEY_BLADE_USED_TIME,
        store_key="blade_used_time",
        mode=_SENSOR_MODE_LOCAL,
        translation_key=ENTITY_KEY_BLADE_USED_TIME,
        icon="mdi:saw-blade",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_kind="counter",
        diagnostic=True,
    ),
)

# Sensors with custom icons, attributes, or value mapping.
_CUSTOM_SENSOR_SPECS: tuple[tuple[type[SensorEntity], str], ...] = (
    (ErrorCodeSensor, _SENSOR_MODE_BOTH),
    (ModelSensor, _SENSOR_MODE_BOTH),
    (VersionSensor, _SENSOR_MODE_BOTH),
    (OnlineSensor, _SENSOR_MODE_BOTH),
    (MainStatusSensor, _SENSOR_MODE_BOTH),
    (SelfCheckStatusSensor, _SENSOR_MODE_BOTH),
    (BatteryLevelSensor, _SENSOR_MODE_BOTH),
    (WifiSignalGridSensor, _SENSOR_MODE_BOTH),
    (FourGSignalGridSensor, _SENSOR_MODE_BOTH),
    (WifiEnableSensor, _SENSOR_MODE_BOTH),
    (TaskReportSensor, _SENSOR_MODE_LOCAL),
    (NextScheduledJobSensor, _SENSOR_MODE_BOTH),
    (NextJobMinutesSensor, _SENSOR_MODE_BOTH),
    (LocalConnectionStatusSensor, _SENSOR_MODE_LOCAL),
)

