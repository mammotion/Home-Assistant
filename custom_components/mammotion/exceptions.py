"""Exception mapping helpers for the Mammotion integration."""
from __future__ import annotations

from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryNotReady,
    HomeAssistantError,
    ServiceValidationError,
)

try:
    from homeassistant.exceptions import OAuth2TokenRequestReauthError
except ImportError:
    # Added in HA 2026.6. On older Home Assistant versions the integration never
    # raises this error; a local fallback keeps the isinstance checks in this
    # module importable instead of failing the whole integration at load time.
    class OAuth2TokenRequestReauthError(Exception):  # type: ignore[no-redef]
        """Fallback when Home Assistant does not provide the OAuth error type."""

from robotmower_sdk.core.exceptions import (
    AuthenticationError,
    ConnectionError as SDKConnectionError,
    DeviceException,
    DiscoveryError,
    SDKException,
)


def as_config_error(err: Exception) -> HomeAssistantError:
    """Convert SDK exceptions raised during setup into HA exceptions."""
    if isinstance(err, AuthenticationError):
        return ConfigEntryAuthFailed(str(err))
    # HA's PKCE token refresh was rejected (the refresh_token is invalid or expired):
    # only a new sign-in can recover, so start reauth instead of retrying setup forever.
    if isinstance(err, OAuth2TokenRequestReauthError):
        return ConfigEntryAuthFailed(str(err))
    if isinstance(err, (SDKConnectionError, DiscoveryError, DeviceException, SDKException)):
        return ConfigEntryNotReady(str(err))
    return HomeAssistantError(str(err))


def as_service_error(err: Exception) -> ServiceValidationError:
    """Convert SDK exceptions raised by services into validation errors."""
    return ServiceValidationError(str(err))


def as_entity_error(err: Exception) -> HomeAssistantError:
    """Convert SDK exceptions raised by button/control entities."""
    return HomeAssistantError(str(err))
