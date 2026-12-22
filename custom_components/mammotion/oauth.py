"""Mammotion PKCE OAuth2 for Home Assistant (external platform client, no secret).

Browser: ``integration_login_url`` (ilogin runs password + ``/authorization/code``).
HA: ``login_url`` authorization_code + code_verifier, then refresh_token.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from aiohttp import ClientResponse
from homeassistant.components import http
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.config_entry_oauth2_flow import (
    AUTH_CALLBACK_PATH as HA_AUTH_CALLBACK_PATH,
    HEADER_FRONTEND_BASE,
    OAuth2Session,
    async_get_config_entry_implementation,
)

from .sdk_bootstrap import ensure_local_sdk_path

ensure_local_sdk_path()

from robotmower_sdk.config import OAUTH2_PKCE_SCOPES

from .cloud_env import active_cloud
from .const import AUTH_CALLBACK_PATH, DOMAIN, MY_REDIRECT_URI

_LOGGER = logging.getLogger(__name__)

# Mammotion account-server JSON envelope (HTTP 200 + code != 0)
_MAMMOTION_REAUTH_BUSINESS_CODES = frozenset({40102, 40103})

# Renew the PKCE token this long before expiry, matching the SDK's refresh window
# (_TOKEN_REFRESH_SKEW_SECONDS). Home Assistant's own OAuth2Session only renews 20 s
# before expiry, which leaves no time to retry a failed refresh before the access
# token stops working.
PKCE_TOKEN_REFRESH_SKEW_SECONDS = 300

# One lock per config entry. async_get_oauth_session builds a new OAuth2Session for
# every caller and its lock is per instance, so two callers near expiry would send
# the same refresh_token at the same time; one loses if the server rotates it.
_PKCE_TOKEN_LOCKS: dict[str, asyncio.Lock] = {}


def _pkce_token_lock(entry_id: str) -> asyncio.Lock:
    lock = _PKCE_TOKEN_LOCKS.get(entry_id)
    if lock is None:
        lock = asyncio.Lock()
        _PKCE_TOKEN_LOCKS[entry_id] = lock
    return lock


def _nabu_casa_oauth_redirect_enabled(hass: HomeAssistant) -> bool:
    """``my.home-assistant.io`` only when Nabu Casa is linked (not merely ``my`` loaded)."""
    if "cloud" not in hass.config.components:
        return False
    cloud = hass.data.get("cloud")
    return cloud is not None and bool(getattr(cloud, "is_logged_in", False))


def resolve_redirect_uri_with_source(hass: HomeAssistant) -> tuple[str, str]:
    """Return (redirect_uri, short reason) for OAuth steps 2 and 3. The URI must match the one used when the code was issued."""
    if _nabu_casa_oauth_redirect_enabled(hass):
        return MY_REDIRECT_URI, "nabu_casa"

    # Config flow / OAuth: prefer the URL in the address bar (localhost vs LAN IP).
    req = http.current_request.get()
    if req is not None:
        ha_host = req.headers.get(HEADER_FRONTEND_BASE)
        if ha_host:
            return (
                f"{str(ha_host).rstrip('/')}{HA_AUTH_CALLBACK_PATH}",
                "ha_frontend_base",
            )

    from homeassistant.helpers.network import NoURLAvailableError, get_url

    try:
        base = get_url(hass, prefer_external=True, allow_internal=True)
        return f"{str(base).rstrip('/')}{AUTH_CALLBACK_PATH}", "network_get_url"
    except NoURLAvailableError:
        pass

    external = hass.config.external_url
    if external:
        return (
            f"{str(external).rstrip('/')}{AUTH_CALLBACK_PATH}",
            "config_external_url",
        )

    internal = hass.config.internal_url
    if internal:
        return (
            f"{str(internal).rstrip('/')}{AUTH_CALLBACK_PATH}",
            "config_internal_url",
        )

    raise RuntimeError(
        "Cannot determine OAuth redirect_uri; configure Home Assistant network URLs"
    )


def resolve_redirect_uri(hass: HomeAssistant) -> str:
    """Return redirect_uri matching how the user opened HA (or network settings)."""
    uri, _source = resolve_redirect_uri_with_source(hass)
    return uri


class MammotionOAuth2Implementation(
    config_entry_oauth2_flow.LocalOAuth2ImplementationWithPkce
):
    """Public PKCE client; custom redirect + Mammotion token envelope."""

    def __init__(
        self,
        hass: HomeAssistant,
        domain: str,
        client_id: str,
        authorize_url: str,
        token_url: str,
    ) -> None:
        super().__init__(
            hass,
            domain,
            client_id,
            authorize_url,
            token_url,
            client_secret="",
        )

    @property
    def name(self) -> str:
        return "Mammotion Cloud"

    @property
    def redirect_uri(self) -> str:
        return resolve_redirect_uri(self.hass)

    @property
    def extra_authorize_data(self) -> dict[str, str]:
        data = {"scope": OAUTH2_PKCE_SCOPES}
        data.update(super().extra_authorize_data)
        return data

    def _raise_token_oauth_error(
        self,
        resp: ClientResponse,
        message: str,
        *,
        business_code: int | None = None,
    ) -> None:
        """HA 2026+ OAuth errors use keyword-only args (not ClientResponseError positional)."""
        status = resp.status
        if status == 429 or status >= 500:
            exc_type = config_entry_oauth2_flow.OAuth2TokenRequestTransientError
        elif 400 <= status <= 499 or business_code in _MAMMOTION_REAUTH_BUSINESS_CODES:
            exc_type = config_entry_oauth2_flow.OAuth2TokenRequestReauthError
        else:
            exc_type = config_entry_oauth2_flow.OAuth2TokenRequestError
        raise exc_type(
            request_info=resp.request_info,
            history=resp.history,
            status=status,
            message=message,
            domain=self.domain,
        )

    async def _token_request(self, data: dict[str, Any]) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        payload = dict(data)
        payload["client_id"] = self.client_id
        if self.client_secret:
            payload["client_secret"] = self.client_secret

        grant = payload.get("grant_type", "?")
        _LOGGER.debug(
            "PKCE token request grant_type=%s token_url=%s", grant, self.token_url
        )
        resp = await session.post(self.token_url, data=payload)
        try:
            body = await resp.json(content_type=None)
        except Exception as err:
            self._raise_token_oauth_error(
                resp, f"Invalid token response: {err}"
            )

        if not isinstance(body, dict):
            self._raise_token_oauth_error(
                resp,
                f"Unexpected token response type: {type(body).__name__}",
            )

        if body.get("code") == 0 and isinstance(body.get("data"), dict):
            token_info = body["data"]
        elif "access_token" in body:
            token_info = body
        else:
            msg = body.get("msg") or "OAuth token request failed"
            biz_code = body.get("code")
            try:
                biz_code_int = int(biz_code) if biz_code is not None else None
            except (TypeError, ValueError):
                biz_code_int = None
            _LOGGER.error(
                "PKCE token rejected: http=%s business_code=%s msg=%s "
                "grant_type=%s redirect_uri=%s",
                resp.status,
                biz_code,
                msg,
                grant,
                payload.get("redirect_uri"),
            )
            self._raise_token_oauth_error(
                resp,
                f"{msg} (code={biz_code})",
                business_code=biz_code_int,
            )

        access_token = token_info.get("access_token")
        if not access_token:
            self._raise_token_oauth_error(
                resp, "Token response missing access_token"
            )

        try:
            expires_in = int(token_info.get("expires_in", 3600))
        except (TypeError, ValueError):
            expires_in = 3600

        _LOGGER.debug(
            "PKCE token request succeeded grant_type=%s expires_in=%s",
            grant,
            expires_in,
        )
        result: dict[str, Any] = {
            "access_token": access_token,
            "expires_in": expires_in,
            "expires_at": time.time() + expires_in,
            "token_type": token_info.get("token_type", "Bearer"),
        }
        # HA merges a refreshed token over the stored one ({**token, **new_token}).
        # Omitting the key keeps the stored refresh_token when the response carries
        # no new one; storing None would wipe it and break the next refresh.
        refresh_token = token_info.get("refresh_token")
        if refresh_token:
            result["refresh_token"] = refresh_token
        return result


class MammotionOAuth2Session(OAuth2Session):
    """OAuth2Session that renews the token inside the SDK's 5-minute window."""

    @property
    def valid_token(self) -> bool:
        """Return True only while the token has more than the refresh skew left."""
        return (
            float(self.token["expires_at"])
            > time.time() + PKCE_TOKEN_REFRESH_SKEW_SECONDS
        )


def create_oauth_implementation(hass: HomeAssistant) -> MammotionOAuth2Implementation:
    """Build OAuth2 implementation for the active cloud environment."""
    import robotmower_sdk.config as sdk_config

    cloud = active_cloud()
    _LOGGER.debug(
        "PKCE OAuth impl create: cloud=%s client_id=%s integration_login=%s "
        "token_url=%s sdk_config=%s",
        cloud.name,
        cloud.pkce_client_id,
        cloud.integration_login_url,
        cloud.login_url,
        getattr(sdk_config, "__file__", "?"),
    )
    return MammotionOAuth2Implementation(
        hass,
        DOMAIN,
        cloud.pkce_client_id,
        cloud.integration_login_url,
        cloud.login_url,
    )


async def async_get_oauth_session(
    hass: HomeAssistant, entry: Any
) -> tuple[MammotionOAuth2Implementation, OAuth2Session]:
    """Return OAuth implementation + session for a config entry."""
    impl = await async_get_config_entry_implementation(hass, entry)
    return impl, MammotionOAuth2Session(hass, entry, impl)


async def async_get_pkce_token_dict(session: OAuth2Session) -> dict[str, Any]:
    """Refresh if needed, then return token from the config entry (HA 2026+ API).

    ``OAuth2Session.async_ensure_token_valid()`` returns ``None``; token lives on
    ``session.token`` / ``config_entry.data['token']``.
    """
    # Serialize per entry: the session's own lock only covers concurrent calls on
    # the same session instance, and each caller creates its own.
    async with _pkce_token_lock(session.config_entry.entry_id):
        await session.async_ensure_token_valid()
        return session.token
