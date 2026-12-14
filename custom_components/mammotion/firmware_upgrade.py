"""Shared firmware upgrade state for device controls."""
from __future__ import annotations

import math
from typing import Any


def is_firmware_upgrading(store: Any) -> bool:
    """Match the panel's in-progress OTA interpretation."""
    upgrade = store.get("firmware_upgrade") if isinstance(store, dict) else None
    if not isinstance(upgrade, dict):
        return False
    if str(upgrade.get("upgradeStatus") or "").lower() in {"complete", "failed", "fail", "error"}:
        return False
    try:
        progress = float(upgrade["progress"])
    except (KeyError, TypeError, ValueError):
        return False
    return math.isfinite(progress) and 0 <= progress < 100
