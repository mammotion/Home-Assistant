"""Centralized config-entry reauthentication requests."""
from __future__ import annotations

import asyncio
import logging

from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_REAUTH, ConfigEntry
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

_REAUTH_LOCKS: dict[str, asyncio.Lock] = {}

# Entry data key written by older builds. It is no longer what gates reauth: a flow the
# user closed (or a Home Assistant restart, which does not persist flows) left it set
# forever, so every later 401 was dropped and the panel never offered sign-in again.
REAUTH_PENDING_KEY = "reauth_pending"


def _lock_for(entry_id: str) -> asyncio.Lock:
    lock = _REAUTH_LOCKS.get(entry_id)
    if lock is None:
        lock = asyncio.Lock()
        _REAUTH_LOCKS[entry_id] = lock
    return lock


async def async_request_reauth(
    hass: HomeAssistant,
    entry: ConfigEntry,
    *,
    reason: str,
) -> bool:
    """Request reauth unless one is already open for this entry.

    The open flow is the only state that ends with the user signing in, so it is what
    decides here. A closed or lost flow must never block a later expiry: the panel only
    shows the sign-in page while a reauth flow exists, so a dropped request is a panel
    that silently stops asking.
    """
    lock = _lock_for(entry.entry_id)
    async with lock:
        if any(
            entry.async_get_active_flows(hass, {SOURCE_REAUTH, SOURCE_RECONFIGURE})
        ):
            _LOGGER.debug("Reauth already running for %s (%s)", entry.entry_id, reason)
            # A stale marker from an older build would be left behind by a successful
            # sign-in that went through a flow started elsewhere; drop it here too.
            async_clear_reauth_pending(hass, entry)
            return False

        async_clear_reauth_pending(hass, entry)
        _LOGGER.warning(
            "Starting reauthentication for %s (reason=%s)",
            entry.entry_id,
            reason,
        )
        entry.async_start_reauth(hass)
        return True


def async_clear_reauth_pending(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Clear the legacy reauth marker after success, unload, or a new request."""
    if REAUTH_PENDING_KEY not in entry.data:
        return
    hass.config_entries.async_update_entry(
        entry,
        data={
            key: value
            for key, value in entry.data.items()
            if key != REAUTH_PENDING_KEY
        },
    )


async def async_resume_after_reauth(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Apply the new token and reconnect. Leave the panel and entities in place.

    The config entry already holds the token from this login. The running SDK
    still has the expired one until it is synced. Reload only if that running
    instance is gone or reconnect fails.
    """
    from .cloud_env import active_cloud
    from .const import DOMAIN
    from .oauth import async_get_oauth_session, async_get_pkce_token_dict

    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    sdk = runtime.get("sdk") if isinstance(runtime, dict) else None
    coordinator = runtime.get("coordinator") if isinstance(runtime, dict) else None
    if sdk is None or coordinator is None:
        _LOGGER.warning("Reauth runtime missing; reloading %s", entry.entry_id)
        await hass.config_entries.async_reload(entry.entry_id)
        return
    try:
        impl, oauth_session = await async_get_oauth_session(hass, entry)
        token = await async_get_pkce_token_dict(oauth_session)
        await sdk.sync_oauth_token(
            token, client_id=impl.client_id or active_cloud().pkce_client_id
        )
        if coordinator.is_local:
            from .runtime_local import async_start_local_websockets_safe

            # The login already dropped cached LAN tickets. Open a new socket
            # so the mower is asked for a ticket with this token.
            await sdk.stop_local_api()
            await async_start_local_websockets_safe(
                hass, sdk, coordinator, context="reauth"
            )
        else:
            from .cloud_work_map import (
                notify_panel_map_reload,
                schedule_cloud_work_map_refresh,
            )
            from .runtime_cloud import resume_cloud_after_reauth

            await resume_cloud_after_reauth(hass, entry, sdk, coordinator)
            # The map request that ran on the expired token is not repeated
            # until map_revision changes. Ask for it again with the new token.
            for device_id in coordinator.devices:
                notify_panel_map_reload(hass, str(device_id))
                schedule_cloud_work_map_refresh(hass, str(device_id))
        _LOGGER.info(
            "Reauth resumed in place for %s (%s devices)",
            entry.entry_id,
            len(coordinator.devices),
        )
    except Exception:
        _LOGGER.exception(
            "In-place reauth resume failed for %s; reloading", entry.entry_id
        )
        await hass.config_entries.async_reload(entry.entry_id)
