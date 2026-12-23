"""Map coordinator device store → Home Assistant LawnMowerActivity.

Work states win over charging. Standby / Idle map to DOCKED,
or to IDLE when the mower reports that it is not on the charger.
ERROR is only a job-blocking fault, not every vendor warning.
"""
from __future__ import annotations

from typing import Any

from homeassistant.components.lawn_mower import LawnMowerActivity

from .const import BLOCKING_SELF_CHECK_STATUS_CODES
from .utils import safe_int

_MOWING_STATUSES = frozenset({"mowing", "working"})
_PAUSED_STATUSES = frozenset({"taskpaused", "paused"})
_RETURNING_STATUSES = frozenset({"returning", "return"})
_STANDBY_STATUSES = frozenset({"standby", "idle"})
_DOCKED_STATUSES = frozenset({"docked", "charging"}) | _STANDBY_STATUSES
_FAULT_STATUSES = frozenset({"abnormal", "error", "fault"})

# LawnMowerActivity.IDLE is new in Home Assistant 2026.10. PAUSED would make start resume a
# job that does not exist, so older versions keep showing docked.
IDLE_ACTIVITY = getattr(LawnMowerActivity, "IDLE", LawnMowerActivity.DOCKED)
NO_JOB_ACTIVITIES = frozenset({LawnMowerActivity.DOCKED, IDLE_ACTIVITY})


def _normalized_main_status(store: dict[str, Any]) -> str | None:
    value = store.get("main_status")
    if value is None:
        return None
    if not isinstance(value, str):
        return None
    stripped = value.strip().lower()
    return stripped or None


def _is_online(store: dict[str, Any]) -> bool:
    if store.get("online") is False:
        return False
    main_status = _normalized_main_status(store)
    if main_status == "offline":
        return False
    return True


def is_confirmed_docked(store: dict[str, Any]) -> bool:
    """True when the mower is idle, charging, or reported at the dock."""
    if not _is_online(store):
        return False
    return _normalized_main_status(store) in _DOCKED_STATUSES


def is_standing_off_dock(store: dict[str, Any]) -> bool:
    """True when the mower is in standby and reports that it is not on the charger."""
    return (
        _normalized_main_status(store) in _STANDBY_STATUSES
        and safe_int(store.get("charge_status")) == 0
    )


def is_blocking_error(store: dict[str, Any]) -> bool:
    """True only for faults that stop the job and need assistance."""
    main_status = _normalized_main_status(store)
    if main_status in _FAULT_STATUSES:
        return True
    code = safe_int(store.get("self_check_status"))
    return code in BLOCKING_SELF_CHECK_STATUS_CODES


def lawn_mower_activity_from_store(store: dict[str, Any] | None) -> LawnMowerActivity | None:
    """Return a standard activity, or None when evidence is insufficient."""
    if not isinstance(store, dict):
        return None
    if not _is_online(store):
        return None

    main_status = _normalized_main_status(store)
    if main_status in _MOWING_STATUSES:
        return LawnMowerActivity.MOWING
    if main_status in _PAUSED_STATUSES:
        return LawnMowerActivity.PAUSED
    if main_status in _RETURNING_STATUSES:
        return LawnMowerActivity.RETURNING
    if is_blocking_error(store):
        return LawnMowerActivity.ERROR
    if is_standing_off_dock(store):
        return IDLE_ACTIVITY
    if is_confirmed_docked(store):
        return LawnMowerActivity.DOCKED
    return None
