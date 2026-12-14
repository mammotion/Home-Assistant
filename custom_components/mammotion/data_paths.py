"""Runtime data paths under the Home Assistant config directory.

Maps, reports, and event codes stay out of custom_components/mammotion because an integration upgrade overwrites that whole directory.
These files all live under config/mammotion_data instead of being scattered across the /config root.
An old path is moved once, and only when the destination does not exist yet, so data that was already downloaded still works after an upgrade.
"""

from __future__ import annotations

import logging
import shutil
from collections.abc import Iterable
from pathlib import Path

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

DATA_DIR = "mammotion_data"

# Old directory name -> subdirectory under mammotion_data. Move only: when the destination already exists, leave the old directory in place.
_LEGACY_DIRS = {
    "maps": "mammotion_maps",
    "work_tasks": "mammotion_work_tasks",
    "task_reports": "mammotion_task_reports",
    "events": "mammotion_events",
}
_LEGACY_ERROR_FILE = "mammotion_error_code_descriptions.json"
_ERROR_FILE = "error_code_descriptions.json"


def is_safe_device_component(device_id: object) -> bool:
    """True when ``device_id`` can be used as exactly one folder name under mammotion_data.

    Security: device ids come from the cloud device list / config entry and are joined
    onto data folders that later get pruned (rmtree of every other entry). An id such as
    ``/config/.storage`` or ``../..`` would turn that cleanup onto HA's own config.
    Only path semantics are rejected, so real ids (26-char cloud ids, device names) pass.
    Kept local instead of importing the SDK helper so an older installed SDK still works.
    """
    text = str(device_id or "")
    if not text or text in {".", ".."}:
        return False
    if any(char in text for char in ("/", "\\", "\x00")):
        return False
    path = Path(text)
    return not path.is_absolute() and path.name == text


def is_managed_device_dir(path: Path, base: Path) -> bool:
    """True when ``path`` resolves to exactly ``base/<one folder>``."""
    try:
        return path.resolve().parent == base.resolve()
    except OSError:
        return False


def data_root(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(DATA_DIR))


def maps_dir(hass: HomeAssistant) -> Path:
    return data_root(hass) / "maps"


def work_tasks_dir(hass: HomeAssistant) -> Path:
    return data_root(hass) / "work_tasks"


def task_reports_dir(hass: HomeAssistant) -> Path:
    return data_root(hass) / "task_reports"


def events_dir(hass: HomeAssistant) -> Path:
    return data_root(hass) / "events"


def errors_dir(hass: HomeAssistant) -> Path:
    return data_root(hass) / "errors"


def error_descriptions_path(hass: HomeAssistant) -> Path:
    return data_root(hass) / _ERROR_FILE


def migrate_runtime_data(config_dir: str | Path) -> None:
    """Move legacy config-root data into mammotion_data once."""
    root = Path(config_dir)
    dest_root = root / DATA_DIR
    dest_root.mkdir(parents=True, exist_ok=True)
    for name, legacy in _LEGACY_DIRS.items():
        _move_if_absent(root / legacy, dest_root / name)
    _move_if_absent(root / _LEGACY_ERROR_FILE, dest_root / _ERROR_FILE)


def _move_if_absent(source: Path, dest: Path) -> None:
    if not source.exists() or dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(dest))
    _LOGGER.info("Moved Mammotion runtime data %s -> %s", source, dest)


# Per-mower folders / files under mammotion_data: maps/<id>/, work_tasks/<id>/,
# task_reports/<id>/, events/<id>.json, errors/<id>.json. They hold the garden map,
# job history and fault records of the signed-in account. error_code_descriptions.json
# at the root is shared reference text, not account data, and is kept.
_DEVICE_DATA_DIRS = ("maps", "work_tasks", "task_reports", "events", "errors")


def clear_device_data(config_dir: str | Path, device_ids: Iterable[str] | None) -> int:
    """Delete per-mower runtime data. ``None`` deletes every mower's. Returns the count.

    Runs in the executor (disk work). Only direct children of the five folders above are
    touched; ids that are not one plain folder name are skipped, so a bad id can never
    point the delete at HA's own config. A symlink is unlinked, never followed.
    """
    root = Path(config_dir) / DATA_DIR
    removed = 0
    for name in _DEVICE_DATA_DIRS:
        base = root / name
        if not base.is_dir() or base.is_symlink():
            continue
        if device_ids is None:
            targets = list(base.iterdir())
        else:
            targets = []
            for device_id in device_ids:
                if not is_safe_device_component(device_id):
                    continue
                targets.extend((base / str(device_id), base / f"{device_id}.json"))
        for path in targets:
            try:
                if path.is_symlink() or path.is_file():
                    path.unlink(missing_ok=True)
                elif path.is_dir():
                    shutil.rmtree(path)
                else:
                    continue
                removed += 1
            except OSError:
                _LOGGER.warning("Could not remove Mammotion data %s", path, exc_info=True)
    return removed
