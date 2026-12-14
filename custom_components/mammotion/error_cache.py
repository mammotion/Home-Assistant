"""Persist local and cloud error histories, keeping only codes and times."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from .event_cache import EVENT_CODE_LIMIT, event_records

_LOGGER = logging.getLogger(__name__)
ERROR_HISTORY_KEYS = ("recent_device_errors", "recent_cloud_errors")


def error_records(store: dict[str, Any]) -> dict[str, list[dict[str, int]]]:
    """Normalize both sources without storing translated descriptions."""
    return {key: event_records(store.get(key)) for key in ERROR_HISTORY_KEYS}


def load_error_records(path: Path) -> dict[str, list[dict[str, int]]]:
    """Missing, corrupt or invalid caches are empty histories."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return error_records({})
    except (OSError, ValueError):
        _LOGGER.warning("Could not read error code cache %s", path)
        return error_records({})
    return error_records(raw if isinstance(raw, dict) else {})


def save_error_records(path: Path, records: dict[str, Any]) -> None:
    """Atomically save at most 20 records per source."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(error_records(records), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def restore_error_records(store: dict[str, Any], records: dict[str, Any]) -> bool:
    """Merge cached histories with live records, newest first, without duplicates."""
    changed = False
    for key, cached in error_records(records).items():
        current = event_records(store.get(key))
        merged = {(item["code"], item["timestamp"]): item for item in [*cached, *current]}
        rows = sorted(
            merged.values(),
            key=lambda item: item["timestamp"] / 1000
            if item["timestamp"] > 100_000_000_000 else item["timestamp"],
            reverse=True,
        )[:EVENT_CODE_LIMIT]
        if rows != current:
            store[key] = rows
            changed = True
    return changed
