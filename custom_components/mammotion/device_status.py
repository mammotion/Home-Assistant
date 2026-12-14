"""Map the vendor ``mainStatus`` string to the Device status sensor state.

Cloud and local report the same state with different words (Mowing / Working,
TaskPaused / Paused, Abnormal / Error). Automations need one fixed set of values,
listed in ``DEVICE_STATUS_OPTIONS``. The store keeps the raw string; job_ui and
lawn_mower_activity still read that.
"""
from __future__ import annotations

import re
from typing import Any

from .firmware_upgrade import is_firmware_upgrading

_RAW_TO_STATUS: dict[str, str] = {
    "mowing": "mowing",
    "working": "mowing",
    "taskpaused": "paused",
    "paused": "paused",
    "returning": "returning",
    "return": "returning",
    "standby": "standby",
    "idle": "standby",
    "docked": "docked",
    "charging": "charging",
    "mapping": "mapping",
    "updating": "updating",
    "abnormal": "error",
    "error": "error",
    "fault": "error",
    "offline": "offline",
}
_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def device_status_from_store(store: dict[str, Any] | None) -> str | None:
    """Return one of ``DEVICE_STATUS_OPTIONS``, or None before any status arrived."""
    if not isinstance(store, dict):
        return None
    if is_firmware_upgrading(store):
        return "updating"
    raw = store.get("main_status")
    if isinstance(raw, str) and raw.strip():
        key = _NON_ALNUM.sub("", raw.strip().lower())
        # Unlisted vendor words and numeric sys_status codes still mean the mower reported
        # something, so they become "other" instead of an unknown state.
        return _RAW_TO_STATUS.get(key, "other")
    if store.get("online") is False:
        return "offline"
    return None
