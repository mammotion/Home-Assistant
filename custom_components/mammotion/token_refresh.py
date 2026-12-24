"""OAuth token refresh watcher for the Mammotion integration."""
from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import AuthenticationError, SDKException

from .const import AUTH_TYPE_OAUTH_PKCE
from .cloud_env import active_cloud
from .exceptions import OAuth2TokenRequestReauthError
from .oauth import (
    PKCE_TOKEN_REFRESH_SKEW_SECONDS,
    async_get_oauth_session,
    async_get_pkce_token_dict,
)
from .reauth import async_request_reauth
from .runtime_cloud import resume_cloud_after_token_refresh
from .utils import with_timeout

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

_REFRESH_POLL_MAX_SECONDS = 300
_REFRESH_TIMEOUT = 30.0


async def run_token_refresh_watcher(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    *,
    shutdown_event: asyncio.Event,
) -> None:
    """Refresh OAuth tokens before expiry; request reauth only for credential failures.

    Keeps running while a sign-in is needed: that sign-in resumes this entry without a
    reload (``async_resume_after_reauth``), and its token needs refreshing too.
    """
    is_pkce = entry.data.get("auth_type") == AUTH_TYPE_OAUTH_PKCE
    while not shutdown_event.is_set():
        auth = sdk.auth_manager
        if auth is None or auth.access_token is None:
            return

        if auth.should_refresh_token():
            try:
                if is_pkce:
                    impl, oauth_session = await async_get_oauth_session(hass, entry)
                    token = await with_timeout(
                        async_get_pkce_token_dict(oauth_session),
                        _REFRESH_TIMEOUT,
                        "PKCE OAuth token refresh",
                        _LOGGER,
                    )
                    await with_timeout(
                        sdk.sync_oauth_token(
                            token,
                            client_id=impl.client_id or active_cloud().pkce_client_id,
                        ),
                        _REFRESH_TIMEOUT,
                        "SDK PKCE token sync",
                        _LOGGER,
                    )
                else:
                    await with_timeout(
                        sdk.ensure_authenticated(),
                        _REFRESH_TIMEOUT,
                        "OAuth token refresh",
                        _LOGGER,
                    )
                _LOGGER.debug("OAuth token refreshed for entry %s", entry.entry_id)
                if not coordinator.is_local:
                    await resume_cloud_after_token_refresh(hass, entry, sdk, coordinator)
            except (AuthenticationError, OAuth2TokenRequestReauthError) as err:
                _LOGGER.warning("OAuth token refresh was refused; sign-in needed: %s", err)
                await async_request_reauth(hass, entry, reason="token_refresh_failed")
                await asyncio.sleep(_REFRESH_POLL_MAX_SECONDS)
                continue
            except (SDKException, asyncio.TimeoutError, OSError):
                _LOGGER.exception("OAuth token refresh failed (will retry)")
                await asyncio.sleep(min(30.0, _REFRESH_POLL_MAX_SECONDS))
                continue
            except Exception:
                _LOGGER.exception("OAuth token refresh failed (will retry)")
                await asyncio.sleep(min(30.0, _REFRESH_POLL_MAX_SECONDS))
                continue

        remaining = auth.seconds_until_expiry()
        if remaining is None:
            await asyncio.sleep(_REFRESH_POLL_MAX_SECONDS)
            continue
        if remaining <= 0:
            await async_request_reauth(hass, entry, reason="token_expired")
            await asyncio.sleep(_REFRESH_POLL_MAX_SECONDS)
            continue
        if is_pkce and remaining > PKCE_TOKEN_REFRESH_SKEW_SECONDS:
            # Wake right after the token enters the refresh window. Sleeping a full
            # poll interval here could land at expiry and leave no retry margin for
            # a failed refresh.
            await asyncio.sleep(
                min(
                    remaining - PKCE_TOKEN_REFRESH_SKEW_SECONDS + 1.0,
                    _REFRESH_POLL_MAX_SECONDS,
                )
            )
            continue
        await asyncio.sleep(min(remaining, _REFRESH_POLL_MAX_SECONDS))
