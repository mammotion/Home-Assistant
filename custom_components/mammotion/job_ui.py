"""Job presentation mode from Device Status (not leftover progress numbers)."""

from __future__ import annotations

from typing import Any

JOB_MOWING = "mowing"
JOB_PAUSED = "paused"
JOB_RETURNING = "returning"
JOB_LAST_COMPLETED = "last_completed"
JOB_NO_ACTIVE = "no_active_job"
JOB_ERROR = "error"
JOB_UNAVAILABLE = "unavailable"

_ACTIVE = {
    "mowing": JOB_MOWING,
    "working": JOB_MOWING,
    # Cloud Open API uses TaskPaused; local protobuf maps WORK_PAUSING → Paused.
    "taskpaused": JOB_PAUSED,
    "paused": JOB_PAUSED,
    "returning": JOB_RETURNING,
    "return": JOB_RETURNING,
}
_IDLE = frozenset({"idle", "docked", "charging"})
_FAULT = frozenset({"error", "fault"})
_UNKNOWN = frozenset({"unknown", "unavailable", "offline", ""})


def normalized_main_status(store: dict[str, Any] | None) -> str | None:
    if not store:
        return None
    value = store.get("main_status")
    if value is None or not isinstance(value, str):
        return None
    stripped = value.strip().lower()
    return stripped or None


def job_ui_mode(store: dict[str, Any] | None) -> str:
    """Classify Job UI from Device Status. Do not use progress == 100."""
    if not isinstance(store, dict):
        return JOB_UNAVAILABLE
    if store.get("online") is False:
        return JOB_UNAVAILABLE
    status = normalized_main_status(store)
    if status is None or status in _UNKNOWN:
        return JOB_UNAVAILABLE
    if status in _ACTIVE:
        return _ACTIVE[status]
    if status == "standby":
        return JOB_NO_ACTIVE
    if status in _IDLE:
        return JOB_NO_ACTIVE
    if status in _FAULT:
        return JOB_ERROR
    return JOB_UNAVAILABLE


def is_active_job(mode: str) -> bool:
    return mode in (JOB_MOWING, JOB_PAUSED, JOB_RETURNING)


def show_job_metrics(mode: str) -> bool:
    """Area / progress / remaining only while a job is running."""
    return is_active_job(mode)
