"""Refresh SDK error descriptions from Open API during HA setup."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.util import dt as dt_util

from robotmower_sdk import (
    describe_error,
    load_error_description_overrides,
    preload_error_map,
    update_error_descriptions,
)

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from robotmower_sdk import MammotionSDK
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)
_DESCRIPTION_LANGUAGES = ("zh", "en", "de", "fr")
_DESCRIPTION_TTL = timedelta(hours=1)
# Reloading the integration replaces the coordinator. This cache stays on the module, so the same language and device are not requested again within one hour.
_description_fetched_at: dict[tuple[str, str], datetime] = {}


def error_description_cache_path(hass: HomeAssistant) -> str:
    from .data_paths import error_descriptions_path

    return str(error_descriptions_path(hass))


def _description_language(hass: HomeAssistant) -> str:
    """The panel uses only the current language. zh-Hans maps to zh on the API."""
    raw = str(getattr(hass.config, "language", "") or "en").lower().replace("_", "-")
    primary = raw.split("-", 1)[0]
    if primary in _DESCRIPTION_LANGUAGES:
        return primary
    return "en"


async def async_refresh_error_descriptions(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    device_ids: list[str],
) -> None:
    """Update cached descriptions for codes present in device fault records."""
    language = _description_language(hass)
    path = error_description_cache_path(hass)
    now = dt_util.utcnow()
    records: list[dict[str, Any]] = []
    for device_id in device_ids:
        fetched_at = _description_fetched_at.get((device_id, language))
        if fetched_at is not None and now - fetched_at < _DESCRIPTION_TTL:
            _LOGGER.debug(
                "Skip error descriptions for %s language=%s (cached within 1h)",
                device_id,
                language,
            )
            continue
        try:
            page = await asyncio.wait_for(
                sdk.search_error_code_descriptions(device_id, language=language),
                timeout=30,
            )
        except asyncio.CancelledError:
            raise
        except Exception as err:
            _LOGGER.warning(
                "Could not refresh error descriptions for device=%s language=%s: %s",
                device_id,
                language,
                err,
            )
            continue
        _description_fetched_at[(device_id, language)] = now
        if isinstance(page, list):
            records.extend(page)
    if not records:
        return
    try:
        updated = await hass.async_add_executor_job(
            update_error_descriptions, records, path, language
        )
    except Exception:
        _LOGGER.exception(
            "Could not save updated error descriptions for language=%s", language
        )
        return
    level = _LOGGER.info if updated else _LOGGER.debug
    level(
        "Error descriptions language=%s records=%d updated=%d",
        language,
        len(records),
        updated,
    )
    if updated:
        coordinator.async_update_listeners()

__all__ = [
    "describe_error", "preload_error_map", "error_description_cache_path",
    "load_error_description_overrides", "async_refresh_error_descriptions",
]
