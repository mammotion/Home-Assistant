"""Register the Mammotion custom frontend panel."""
from __future__ import annotations

import inspect
import logging
from pathlib import Path
from typing import Final

from homeassistant.components.frontend import (
    async_register_built_in_panel,
    async_remove_panel,
)
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN

try:
    from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
except ImportError:
    add_extra_js_url = None
    remove_extra_js_url = None

_LOGGER = logging.getLogger(__name__)
FRONTEND_DIR: Final[Path] = Path(__file__).parent / "frontend"
FRONTEND_FILE: Final[Path] = FRONTEND_DIR / "mammotion-panel.js"
MORE_INFO_FILE: Final[Path] = FRONTEND_DIR / "mammotion-more-info.js"
ENTITY_NAMES_FILE: Final[Path] = FRONTEND_DIR / "entity-names.js"
FLOW_REFRESH_FILE: Final[Path] = FRONTEND_DIR / "mammotion-flow-refresh.js"
STATIC_URL_PATH: Final[str] = "/mammotion-static"
FRONTEND_URL: Final[str] = f"{STATIC_URL_PATH}/mammotion-panel.js"
MORE_INFO_URL: Final[str] = f"{STATIC_URL_PATH}/mammotion-more-info.js"
ENTITY_NAMES_URL: Final[str] = f"{STATIC_URL_PATH}/entity-names.js"
FLOW_REFRESH_URL: Final[str] = f"{STATIC_URL_PATH}/mammotion-flow-refresh.js"
PANEL_URL_PATH: Final[str] = "mammotion"
PANEL_TITLE: Final[str] = "Mammotion"
PANEL_ICON: Final[str] = "mdi:robot-mower"
# Must match the first entry in mammotion-panel.js PANEL_CUSTOM_TAGS.
PANEL_COMPONENT_NAME: Final[str] = "mammotion-panel-v56"


def _add_extra_js(hass: HomeAssistant, url: str) -> None:
    if callable(add_extra_js_url):
        add_extra_js_url(hass, url)
        return
    extra = hass.data.setdefault("frontend_extra_js_url", set())
    extra.add(url)


def _frontend_file_versions() -> tuple[bool, int, bool, int, bool, int, bool, int]:
    """Blocking path checks — run via executor."""
    panel_ok = FRONTEND_FILE.is_file()
    more_ok = MORE_INFO_FILE.is_file()
    names_ok = ENTITY_NAMES_FILE.is_file()
    refresh_ok = FLOW_REFRESH_FILE.is_file()
    panel_mtime = FRONTEND_FILE.stat().st_mtime_ns if panel_ok else 0
    more_mtime = MORE_INFO_FILE.stat().st_mtime_ns if more_ok else 0
    names_mtime = ENTITY_NAMES_FILE.stat().st_mtime_ns if names_ok else 0
    refresh_mtime = FLOW_REFRESH_FILE.stat().st_mtime_ns if refresh_ok else 0
    return (
        panel_ok,
        panel_mtime,
        more_ok,
        more_mtime,
        names_ok,
        names_mtime,
        refresh_ok,
        refresh_mtime,
    )


async def register_panel(hass: HomeAssistant) -> None:
    """Register the Mammotion panel once after frontend setup."""
    key = f"{DOMAIN}_panel_registered"
    if hass.data.get(key):
        return
    # Claim the slot before the first await. Two callers race here -- the frontend setup
    # hook in async_setup and async_setup_entry -- and both pass the check above while
    # the executor job below suspends the coroutine. The slower one then registered the
    # same url path again and Home Assistant raised "Overwriting panel mammotion".
    # Every failure path below clears the claim so a later call can still register.
    hass.data[key] = True
    registered = False
    try:
        (
            panel_ok,
            panel_mtime,
            more_ok,
            more_mtime,
            names_ok,
            names_mtime,
            refresh_ok,
            refresh_mtime,
        ) = await hass.async_add_executor_job(_frontend_file_versions)
        if not panel_ok:
            _LOGGER.error("Mammotion frontend file missing: %s", FRONTEND_FILE)
            return
        static_paths = getattr(getattr(hass, "http", None), "async_register_static_paths", None)
        if not callable(static_paths):
            _LOGGER.error("Cannot register Mammotion panel: HTTP component not ready")
            return
        try:
            static_key = f"{DOMAIN}_panel_static_registered"
            if not hass.data.get(static_key):
                result = static_paths(
                    [StaticPathConfig(STATIC_URL_PATH, str(FRONTEND_DIR), cache_headers=False)]
                )
                if inspect.isawaitable(result):
                    await result
                hass.data[static_key] = True
            if more_ok:
                more_info_url = f"{MORE_INFO_URL}?v={more_mtime}"
                _add_extra_js(hass, more_info_url)
                hass.data[f"{DOMAIN}_more_info_url"] = more_info_url
            if names_ok:
                entity_names_url = f"{ENTITY_NAMES_URL}?v={names_mtime}"
                _add_extra_js(hass, entity_names_url)
                hass.data[f"{DOMAIN}_entity_names_url"] = entity_names_url
            if refresh_ok:
                refresh_url = f"{FLOW_REFRESH_URL}?v={refresh_mtime}"
                _add_extra_js(hass, refresh_url)
                hass.data[f"{DOMAIN}_flow_refresh_url"] = refresh_url
            result = async_register_built_in_panel(
                hass=hass,
                component_name="custom",
                sidebar_title=PANEL_TITLE,
                sidebar_icon=PANEL_ICON,
                frontend_url_path=PANEL_URL_PATH,
                require_admin=False,
                config={
                    "_panel_custom": {
                        "name": PANEL_COMPONENT_NAME,
                        "js_url": f"{FRONTEND_URL}?v={panel_mtime}",
                    }
                },
            )
            if inspect.isawaitable(result):
                await result
        except Exception:
            _LOGGER.exception("Failed to register Mammotion panel")
            return
        registered = True
    finally:
        if not registered:
            hass.data.pop(key, None)
    _LOGGER.debug("Mammotion panel registered at /%s", PANEL_URL_PATH)


def unregister_panel(hass: HomeAssistant) -> None:
    """Remove the Mammotion panel and its global More Info module."""
    async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
    hass.data.pop(f"{DOMAIN}_panel_registered", None)

    more_info_url = hass.data.pop(f"{DOMAIN}_more_info_url", None)
    if more_info_url and callable(remove_extra_js_url):
        remove_extra_js_url(hass, more_info_url)
    entity_names_url = hass.data.pop(f"{DOMAIN}_entity_names_url", None)
    if entity_names_url and callable(remove_extra_js_url):
        remove_extra_js_url(hass, entity_names_url)
    refresh_url = hass.data.pop(f"{DOMAIN}_flow_refresh_url", None)
    if refresh_url and callable(remove_extra_js_url):
        remove_extra_js_url(hass, refresh_url)

    _LOGGER.debug("Mammotion panel unregistered")
