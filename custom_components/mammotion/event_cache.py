"""Persist recent device event codes so they survive an HA restart.

The file keeps only the code and the time it happened, not an event name or a translation. Display looks the code up in the event table.
The time has to be kept. Without it the list has no times after a restart, and the same code cannot be ordered against another copy of itself.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

_LOGGER = logging.getLogger(__name__)

# Same limit as recent_device_events in memory.
EVENT_CODE_LIMIT = 20


def event_code_path(directory: Path, device_id: str) -> Path:
    """``config/mammotion_data/events/<device_id>.json``. Reject path separators."""
    safe = Path(str(device_id)).name
    if not safe or safe in {".", ".."} or safe != str(device_id):
        raise ValueError(f"invalid device id for event cache: {device_id!r}")
    return directory / f"{safe}.json"


def event_records(events: Any) -> list[dict[str, int]]:
    """Newest-first ``{code, timestamp}`` rows. Drop names and invalid times."""
    records: list[dict[str, int]] = []
    if not isinstance(events, list):
        return records
    for item in events:
        if not isinstance(item, dict):
            continue
        try:
            code = int(item["code"])
            timestamp = int(item["timestamp"])
        except (KeyError, TypeError, ValueError):
            continue
        # Code 0 and an invalid time follow the same drop rules as the live merge, and are not written into the cache.
        if code == 0 or timestamp <= 0:
            continue
        records.append({"code": code, "timestamp": timestamp})
        if len(records) >= EVENT_CODE_LIMIT:
            break
    return records


def load_event_records(path: Path) -> list[dict[str, int]]:
    """Read the cache. A missing or broken file is an empty list."""
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        _LOGGER.warning("Could not read event code cache %s", path)
        return []
    return event_records(raw)


def save_event_records(path: Path, records: list[dict[str, int]]) -> None:
    """Atomically replace the cache with at most 20 code/timestamp rows."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(event_records(records), ensure_ascii=False, indent=2)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(payload + "\n", encoding="utf-8")
    temporary.replace(path)


def restore_event_records(store: dict[str, Any], records: list[dict[str, int]]) -> bool:
    """Merge disk rows into ``recent_device_events``. True when the list changes.

    Live events already in memory are kept first. The cache only adds records that existed before the restart and are missing now,
    then the list is cut to 20 rows, newest first.
    """
    current = event_records(store.get("recent_device_events"))
    seen = {(item["code"], item["timestamp"]) for item in current}
    merged = list(current)
    for item in records:
        key = (item["code"], item["timestamp"])
        if key in seen:
            continue
        merged.append(item)
        seen.add(key)
    merged.sort(key=lambda item: item["timestamp"], reverse=True)
    merged = merged[:EVENT_CODE_LIMIT]
    if merged == current:
        return False
    store["recent_device_events"] = merged
    return True
