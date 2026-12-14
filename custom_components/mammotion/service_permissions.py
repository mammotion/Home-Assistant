"""Caller permission checks for Mammotion domain services.

Security: ``mammotion.*`` services are domain services, so Home Assistant does not apply
its per-entity permission policy to them the way it does for ``lawn_mower.*`` entity
services. Without these checks, a user whom an admin restricted to "view only" on a mower
could still start, stop or redirect it through ``mammotion.start_mowing`` and friends.

Rules (same meaning as HA's own entity service check):
- no user on the call context (automations, scripts, system) -> allowed;
- admin -> allowed;
- otherwise the user needs POLICY_CONTROL on the mower's ``lawn_mower`` entity.
Users on HA's default policy can control every entity, so nothing changes for them.
"""

from __future__ import annotations

import ipaddress

from homeassistant.auth.permissions.const import CAT_ENTITIES, POLICY_CONTROL
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError, Unauthorized, UnknownUser
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, ENTITY_KEY_LAWN_MOWER


async def _service_user(hass: HomeAssistant, call: ServiceCall):
    """Return the calling user, or None when the call needs no check."""
    user_id = call.context.user_id
    if not user_id:
        return None
    user = await hass.auth.async_get_user(user_id)
    if user is None:
        raise UnknownUser(context=call.context, user_id=user_id, permission=POLICY_CONTROL)
    if user.is_admin:
        return None
    return user


def _mower_entity_ids(hass: HomeAssistant, mower_id: str) -> list[str]:
    """Registered entities of this mower: the lawn_mower entity first, then the rest."""
    registry = er.async_get(hass)
    lawn_mower = registry.async_get_entity_id(
        "lawn_mower", DOMAIN, f"{mower_id}_{ENTITY_KEY_LAWN_MOWER}"
    )
    if lawn_mower:
        return [lawn_mower]
    prefix = f"{mower_id}_"
    return [
        entity.entity_id
        for entity in registry.entities.values()
        if entity.platform == DOMAIN and str(entity.unique_id).startswith(prefix)
    ]


def _user_controls_mower(hass: HomeAssistant, user, mower_id: str) -> bool:
    entity_ids = _mower_entity_ids(hass, mower_id)
    if not entity_ids:
        # Nothing registered to check against (e.g. entities not created yet): only a
        # user allowed to control every entity may proceed.
        return user.permissions.access_all_entities(POLICY_CONTROL)
    return any(
        user.permissions.check_entity(entity_id, POLICY_CONTROL) for entity_id in entity_ids
    )


async def async_require_mower_control(
    hass: HomeAssistant, call: ServiceCall, mower_ids: list[str]
) -> None:
    """Raise Unauthorized unless the caller may control every mower in ``mower_ids``."""
    user = await _service_user(hass, call)
    if user is None:
        return
    for mower_id in mower_ids:
        if not _user_controls_mower(hass, user, mower_id):
            entity_ids = _mower_entity_ids(hass, mower_id)
            raise Unauthorized(
                context=call.context,
                user_id=user.id,
                entity_id=entity_ids[0] if entity_ids else None,
                perm_category=CAT_ENTITIES,
                permission=POLICY_CONTROL,
            )


async def async_require_entity_control(
    hass: HomeAssistant, call: ServiceCall, entity_ids: list[str]
) -> None:
    """Raise Unauthorized unless the caller may control every entity in ``entity_ids``.

    For domain services that act on our own entities (select_work_areas): the same check
    HA's entity service call makes on each targeted entity.
    """
    user = await _service_user(hass, call)
    if user is None:
        return
    for entity_id in entity_ids:
        if not user.permissions.check_entity(entity_id, POLICY_CONTROL):
            raise Unauthorized(
                context=call.context,
                user_id=user.id,
                entity_id=entity_id,
                perm_category=CAT_ENTITIES,
                permission=POLICY_CONTROL,
            )


def require_local_ipv4(host: str) -> str:
    """Validate a local mower address from a service call (same rule as the manual form).

    Security: switch_local_device used to accept free text, so any reachable host:7681
    (or a slow hostname) could be stored as the mower address.
    """
    text = str(host or "").strip()
    try:
        address = ipaddress.IPv4Address(text)
    except ValueError:
        raise ServiceValidationError(f"Invalid mower IPv4 address: {text!r}") from None
    if address.is_unspecified or address.is_multicast or address.is_loopback:
        raise ServiceValidationError(f"Invalid mower IPv4 address: {text!r}")
    return str(address)
