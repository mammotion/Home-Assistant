"""User-facing explanations of local ticket authentication failures."""
from homeassistant.helpers.translation import async_get_translations

from robotmower_sdk.transport.local.auth_errors import normalize_auth_error_code

from .const import DOMAIN


class LocalAuthRejected(Exception):
    def __init__(self, code):
        self.code = normalize_auth_error_code(code)
        super().__init__(self.code)


async def async_auth_failure_message(hass, code):
    """Reuse config-flow translations for runtime authentication notifications."""
    code = normalize_auth_error_code(code)
    key = f"component.{DOMAIN}.config.error.local_auth_{code}"
    translations = await async_get_translations(
        hass, hass.config.language, "config", integrations=[DOMAIN]
    )
    if key not in translations:
        translations = await async_get_translations(
            hass, "en", "config", integrations=[DOMAIN]
        )
    return translations.get(key, f"Local authentication failed ({code})")
