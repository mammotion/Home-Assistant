"""The areas and tasks offered in the forms of the mammotion.* actions.

services.yaml is static, so the names on the mowers are filled in while running.
"""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.service import async_set_service_schema
from homeassistant.util.yaml import load_yaml_dict

from .const import DOMAIN, SERVICE_START_MOWING, SERVICE_START_PLANNED_MOWING

AREAS_FIELD = "areas"
TASK_FIELD = "task_name"

_OPTIONS_KEY = f"{DOMAIN}_action_options"
_ACTIONS = {
    AREAS_FIELD: (SERVICE_START_MOWING, "select_work_areas"),
    TASK_FIELD: (SERVICE_START_PLANNED_MOWING,),
}


@lru_cache(maxsize=1)
def preload_action_descriptions() -> dict[str, Any]:
    """The contents of services.yaml. Blocking on the first call, cached after it."""
    return load_yaml_dict(Path(__file__).with_name("services.yaml"))


def async_offer_options(hass: HomeAssistant, field: str, device_id: str, names: list[str]) -> None:
    """Offer the names one mower has for this field, next to those of the other mowers."""
    by_mower = hass.data.setdefault(_OPTIONS_KEY, {}).setdefault(field, {})
    known = {
        mower
        for entry_data in hass.data.get(DOMAIN, {}).values()
        if (coordinator := entry_data.get("coordinator")) is not None
        for mower in coordinator.devices
    }
    updated = {mower: by_mower[mower] for mower in by_mower if mower in known}
    updated[device_id] = names
    if updated == by_mower:
        return
    hass.data[_OPTIONS_KEY][field] = updated
    options = list(dict.fromkeys(name for offered in updated.values() for name in offered))
    for action in _ACTIONS[field]:
        _async_set_options(hass, action, field, options)


def _async_set_options(hass: HomeAssistant, action: str, field: str, options: list[str]) -> None:
    service = hass.services.async_services_for_domain(DOMAIN).get(action)
    if service is None:
        return
    description = deepcopy(preload_action_descriptions()[action])
    description["fields"][field]["selector"]["select"]["options"] = options
    async_set_service_schema(hass, DOMAIN, action, description)
    # Open browsers only fetch the forms again when an action is registered.
    hass.services.async_register(DOMAIN, action, service.job.target, schema=service.schema)
