"""Optionally load the SDK from a workspace checkout.

Releases install ``mammotion-cloud-sdk`` from PyPI through ``manifest.json``
requirements, so nothing here touches pip. This module only handles the
developer case: ``MAMMOTION_SDK_USE_LOCAL_SRC=1`` puts ``config/Mammotion_Ha/src``
on ``sys.path`` so the checkout wins over the installed package.
"""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

_MARKER = "_mammotion_ha_sdk_bootstrapped"
_LOGGER = logging.getLogger(__name__)


def _use_local_src_env() -> bool:
    return os.environ.get("MAMMOTION_SDK_USE_LOCAL_SRC", "").strip().lower() in {
        "1",
        "true",
        "yes",
    }


def _purge_robotmower_sdk_modules() -> None:
    stale = [
        name
        for name in sys.modules
        if name == "robotmower_sdk" or name.startswith("robotmower_sdk.")
    ]
    for name in stale:
        sys.modules.pop(name, None)


def _local_sdk_src(integration_dir: Path, config_root: Path, repo_root: Path) -> Path | None:
    # Security: SDK source found under the HA config folder used to be imported ahead of the
    # installed package on every start. Anything able to write /config (a PVC, a bad download)
    # could then run code inside HA. Source is only loaded when the developer asks for it with
    # MAMMOTION_SDK_USE_LOCAL_SRC=1 (as the README already says), and only from the repo layout;
    # the bare /config/... and <config>/src paths are no longer searched.
    if not _use_local_src_env():
        return None
    candidates = [
        integration_dir / "Mammotion_Ha" / "src",
        config_root / "Mammotion_Ha" / "src",
        config_root / "Mammotion_Ha",
        repo_root / "src",
    ]
    for candidate in candidates:
        if (candidate / "robotmower_sdk").is_dir():
            return candidate
    return None


def ensure_local_sdk_path() -> Path | None:
    integration_dir = Path(__file__).resolve().parent
    config_root = integration_dir.parent.parent
    repo_root = config_root.parent
    chosen = _local_sdk_src(integration_dir, config_root, repo_root)

    if chosen is not None:
        path_str = str(chosen)
        if sys.path and sys.path[0] != path_str:
            if path_str in sys.path:
                sys.path.remove(path_str)
            sys.path.insert(0, path_str)
        elif path_str not in sys.path:
            sys.path.insert(0, path_str)
        try:
            import robotmower_sdk as loaded

            loaded_path = Path(getattr(loaded, "__file__", "")).resolve()
            if not str(loaded_path).startswith(str(chosen.resolve())):
                _LOGGER.info(
                    "Reloading robotmower_sdk from local source (was %s)",
                    loaded_path,
                )
                _purge_robotmower_sdk_modules()
        except ImportError:
            _purge_robotmower_sdk_modules()

    if not getattr(ensure_local_sdk_path, _MARKER, False):
        _purge_robotmower_sdk_modules()

    setattr(ensure_local_sdk_path, _MARKER, True)
    setattr(ensure_local_sdk_path, "_path", chosen)
    if chosen:
        _LOGGER.debug("Mammotion SDK loaded from local source: %s", chosen)
    else:
        try:
            import robotmower_sdk  # noqa: F401
        except ImportError:
            _LOGGER.error(
                "Mammotion SDK is installed. Home Assistant installs it from PyPI via "
                "manifest.json requirements; if that failed, run "
                "'pip install mammotion-cloud-sdk' with Home Assistant's Python and restart. "
                "Developers can set MAMMOTION_SDK_USE_LOCAL_SRC=1 to use config/Mammotion_Ha."
            )
    return chosen


ensure_local_sdk_path()
