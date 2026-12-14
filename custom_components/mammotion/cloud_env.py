"""Resolve active Mammotion cloud endpoints for the HA integration."""
from __future__ import annotations

from .sdk_bootstrap import ensure_local_sdk_path

ensure_local_sdk_path()

from robotmower_sdk.config import CloudEnvironment, resolve_cloud_environment


def active_cloud() -> CloudEnvironment:
    """Current cloud (``MAMMOTION_CLOUD_ENV`` -> sandbox | production)."""
    return resolve_cloud_environment(None)
