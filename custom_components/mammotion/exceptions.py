"""Exception mapping helpers for the Mammotion integration."""
from __future__ import annotations

from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryNotReady,
    HomeAssistantError,
    ServiceValidationError,
)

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
    if isinstance(err, (SDKConnectionError, DiscoveryError, DeviceException, SDKException)):
        return ConfigEntryNotReady(str(err))
    return HomeAssistantError(str(err))


def as_service_error(err: Exception) -> ServiceValidationError:
    """Convert SDK exceptions raised by services into validation errors."""
    return ServiceValidationError(str(err))


def as_entity_error(err: Exception) -> HomeAssistantError:
    """Convert SDK exceptions raised by button/control entities."""
    return HomeAssistantError(str(err))
