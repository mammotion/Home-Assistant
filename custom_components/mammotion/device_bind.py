"""Account-unbind copy shared by entities, services, and the panel attribute."""
from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

UNBOUND_MESSAGE_ZH = "设备已解绑，请在 App 中重新绑定后再操作。"
UNBOUND_MESSAGE_EN = (
    "This mower is no longer linked to the account. "
    "Bind it again in the app before using it."
)


def unbound_message(hass: HomeAssistant) -> str:
    """Friendly text for a mower the Open API reports as not bound."""
    language = str(getattr(getattr(hass, "config", None), "language", None) or "en")
    if language.lower().startswith("zh"):
        return UNBOUND_MESSAGE_ZH
    if language.lower().startswith("fr"):
        return "Cette tondeuse n’est plus liée au compte. Associez-la à nouveau dans l’application avant de l’utiliser."
    if language.lower().startswith("de"):
        return "Dieser Mäher ist nicht mehr mit dem Konto verbunden. Binden Sie ihn in der App erneut, bevor Sie ihn verwenden."
    return UNBOUND_MESSAGE_EN


def raise_if_device_unbound(coordinator, device_id: str) -> None:
    """Block a control call that arrived after the device was already marked unbound."""
    if coordinator.is_device_unbound(device_id):
        from .error_messages import localized_exception

        raise localized_exception(HomeAssistantError, coordinator.hass, "unbound")
