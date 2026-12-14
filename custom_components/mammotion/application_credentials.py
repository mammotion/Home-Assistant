"""Application credentials platform for Mammotion PKCE OAuth."""
from __future__ import annotations

from homeassistant.components.application_credentials import ClientCredential
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow

from .oauth import create_oauth_implementation


async def async_get_auth_implementation(
    hass: HomeAssistant,
    auth_domain: str,
    credential: ClientCredential,
) -> config_entry_oauth2_flow.AbstractOAuth2Implementation:
    """Return the built-in PKCE OAuth implementation (public client, no secret)."""
    return create_oauth_implementation(hass)
