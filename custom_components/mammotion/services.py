"""Home Assistant service registration: automation entry points for mower controls."""
from __future__ import annotations

from collections.abc import Awaitable, Callable

import voluptuous as vol
from homeassistant.const import ENTITY_MATCH_ALL
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.target import TargetSelection, async_extract_referenced_entity_ids

from .command_dispatch import async_execute_device_command, raise_if_firmware_upgrading
from .deprecation import log_compat_standard_service
from .const import (
    DOMAIN,
    LEGACY_DOMAIN,
    SERVICE_CANCEL_RETURN_TO_DOCK,
    SERVICE_END_CURRENT_JOB,
    SERVICE_PAUSE_MOWING,
    SERVICE_RESUME_MOWING,
    SERVICE_RETURN_TO_DOCK,
    SERVICE_START_MOWING,
    SERVICE_START_PLANNED_MOWING,
    SERVICE_SWITCH_LOCAL_DEVICE,
)
from .exceptions import as_service_error
from .error_messages import localized_exception, mapped_error
from .service_permissions import async_require_mower_control, require_local_ipv4
from .task_selection import list_oauth_task_names, resolve_selected_task_name

_SERVICES_REGISTERED_KEY = f"{DOMAIN}_services_registered"

_ALL_SERVICES = (
    SERVICE_START_MOWING,
    SERVICE_START_PLANNED_MOWING,
    SERVICE_PAUSE_MOWING,
    SERVICE_RESUME_MOWING,
    SERVICE_RETURN_TO_DOCK,
    SERVICE_CANCEL_RETURN_TO_DOCK,
    SERVICE_END_CURRENT_JOB,
    SERVICE_SWITCH_LOCAL_DEVICE,
)

_DEVICE_ID_SCHEMA = vol.Schema(
    {
        vol.Required("device_id"): str,
        vol.Optional("entry_id"): str,
    }
)

# Services listed on their own in the automation editor's "By target" view. services.yaml
# gives them a target, and HA merges a picked target into the call data: device_id may then
# be a list, or the call carries entity_id, area_id, floor_id or label_id instead. The old `device_id: <id>` form is still
# accepted as it was. _accept_target turns either form back into one device_id string before
# the unchanged handler runs.
_TARGET_KEYS = ("device_id", "entity_id", "area_id", "floor_id", "label_id")


def _target_device_schema(extra: dict | None = None) -> vol.All:
    return vol.All(
        vol.Schema(
            {
                **cv.ENTITY_SERVICE_FIELDS,
                vol.Optional("device_id"): vol.Any(str, [str]),
                vol.Optional("entry_id"): str,
                **(extra or {}),
            }
        ),
        cv.has_at_least_one_key(*_TARGET_KEYS),
    )


# start_mowing also takes the areas for this one job (names as shown in the panel,
# or an all-areas alias). Without it the saved area selection is used, as before.
# ensure_list: YAML may give a single name (areas: Front yard) instead of a list.
_TARGET_START_MOWING_SCHEMA = _target_device_schema(
    {vol.Optional("areas"): vol.All(cv.ensure_list, [vol.Coerce(str)], vol.Length(min=1))}
)
_TARGET_START_PLANNED_SCHEMA = _target_device_schema({vol.Optional("task_name"): str})
_TARGET_DEVICE_ID_SCHEMA = _target_device_schema()


# Command services that take a target. pause / resume / return_to_dock keep the old
# device_id-only schema: lawn_mower.pause / lawn_mower.dock already cover them in that view.
_TARGET_SERVICE_SCHEMAS = {
    SERVICE_START_MOWING: _TARGET_START_MOWING_SCHEMA,
    SERVICE_CANCEL_RETURN_TO_DOCK: _TARGET_DEVICE_ID_SCHEMA,
    SERVICE_END_CURRENT_JOB: _TARGET_DEVICE_ID_SCHEMA,
}


def _target_device_ids(hass: HomeAssistant, call: ServiceCall) -> list[str]:
    """Distinct HA device ids the call targets. Areas, floors and labels only add mowers."""
    raw = call.data.get("device_id")
    device_ids = [raw] if isinstance(raw, str) else list(raw or [])
    registry = er.async_get(hass)
    mowers = {
        entry.entity_id: entry.device_id
        for entry in registry.entities.values()
        if entry.platform == DOMAIN and entry.domain == "lawn_mower" and entry.device_id
    }
    if call.data.get("entity_id") == ENTITY_MATCH_ALL:
        return list(dict.fromkeys([*device_ids, *mowers.values()]))
    selected = async_extract_referenced_entity_ids(
        hass,
        TargetSelection({key: value for key, value in call.data.items() if key != "device_id"}),
    )
    for entity_id in selected.referenced:
        if entity_id not in mowers:
            raise ServiceValidationError(f"Entity {entity_id} is not a Mammotion mower")
        device_ids.append(mowers[entity_id])
    device_ids += [mowers[item] for item in selected.indirectly_referenced if item in mowers]
    return list(dict.fromkeys(device_ids))


def _accept_target(
    hass: HomeAssistant, handler: Callable[[ServiceCall], Awaitable[None]]
) -> Callable[[ServiceCall], Awaitable[None]]:
    async def wrapped(call: ServiceCall) -> None:
        # Old form (a single device_id string and no other target): hand the call over untouched.
        if isinstance(call.data.get("device_id"), str) and not any(
            call.data.get(key) for key in _TARGET_KEYS[1:]
        ):
            await handler(call)
            return
        device_ids = _target_device_ids(hass, call)
        # The handlers act on one mower; several would mean several commands at once.
        if len(device_ids) != 1:
            raise ServiceValidationError("Choose exactly one Mammotion mower")
        data = {key: value for key, value in call.data.items() if key not in _TARGET_KEYS}
        data["device_id"] = device_ids[0]
        await handler(
            ServiceCall(
                hass,
                call.domain,
                call.service,
                data,
                call.context,
                call.return_response,
            )
        )

    return wrapped


def _mower_id_from_service_device_id(hass: HomeAssistant, device_id: str) -> str | None:
    """Resolve a HA device selector id to the Mammotion mower id."""
    ha_device = dr.async_get(hass).async_get(device_id)
    if ha_device is None:
        return None
    for identifier in ha_device.identifiers:
        if len(identifier) == 2 and identifier[0] in (DOMAIN, LEGACY_DOMAIN):
            return identifier[1]
    return None


def _resolve_device(hass: HomeAssistant, device_id: str, entry_id: str | None = None):
    """Return (sdk, coordinator, mower_id) for a mower id or HA device registry id."""
    domain_data = hass.data.get(DOMAIN, {})
    mower_id = _mower_id_from_service_device_id(hass, device_id) or device_id
    if entry_id is not None:
        entry_data = domain_data.get(entry_id)
        if entry_data is None:
            return None, None, None
        entries = [entry_data]
    else:
        entries = list(domain_data.values())

    matches = []
    for entry_data in entries:
        coordinator = entry_data.get("coordinator")
        if coordinator is not None and mower_id in coordinator.devices:
            matches.append(entry_data)
    if len(matches) == 1:
        entry_data = matches[0]
        return entry_data["sdk"], entry_data["coordinator"], mower_id
    if len(matches) > 1:
        raise localized_exception(ServiceValidationError, hass, "multiple_entries", device=mower_id)
    return None, None, None


def _is_device_online(coordinator, device_id: str) -> bool:
    store = coordinator.device_data.get(device_id)
    return isinstance(store, dict) and store.get("online") is True


def _make_command_handler(
    hass: HomeAssistant,
    sdk_method: str,
    timeout: float,
) -> Callable[[ServiceCall], Awaitable[None]]:
    """Factory for SDK CommandResult service handlers."""

    async def handler(call: ServiceCall) -> None:
        device_id = call.data["device_id"]
        sdk, coordinator, mower_id = _resolve_device(
            hass, device_id, call.data.get("entry_id")
        )
        if sdk is None or coordinator is None:
            raise localized_exception(ServiceValidationError, hass, "unknown_device", device=device_id)
        # Security: domain services skip HA's entity permission policy; check it here.
        await async_require_mower_control(hass, call, [mower_id])
        if not _is_device_online(coordinator, mower_id):
            raise localized_exception(ServiceValidationError, hass, "offline")
        raise_if_firmware_upgrading(coordinator, mower_id, as_service_error)
        log_compat_standard_service(sdk_method, mower_id)
        method = getattr(sdk, sdk_method)
        from .work_parameters import (
            KEEP_SELECTED_AREAS,
            async_immediate_start_parameters,
        )
        override = KEEP_SELECTED_AREAS
        if sdk_method == "start_mowing" and call.data.get("areas"):
            from .area_select import async_resolve_area_names

            try:
                # None = all areas; a list = these areas, for this job only.
                override = await async_resolve_area_names(
                    coordinator, mower_id, list(call.data["areas"])
                )
            except HomeAssistantError as err:
                raise ServiceValidationError(str(err)) from err
        try:
            params = (
                await async_immediate_start_parameters(
                    coordinator, mower_id, zone_hashes_override=override
                )
                if sdk_method == "start_mowing"
                else {}
            )
        except ValueError as err:
            raise mapped_error(ServiceValidationError, hass, err) from err
        await async_execute_device_command(
            coordinator,
            mower_id,
            method(mower_id, **params),
            timeout=timeout,
            operation=sdk_method.replace("_", " "),
            reauth_reason="service_auth",
            map_error=as_service_error,
        )

    return handler


def async_setup_services(hass: HomeAssistant) -> None:
    """Register Mammotion services once (shared across config entries)."""
    if hass.data.get(_SERVICES_REGISTERED_KEY):
        return

    async def handle_start_planned_mowing(call: ServiceCall) -> None:
        """Start a scheduled job by task name."""
        device_id = call.data["device_id"]
        sdk, coordinator, mower_id = _resolve_device(
            hass, device_id, call.data.get("entry_id")
        )
        if sdk is None or coordinator is None:
            raise localized_exception(ServiceValidationError, hass, "unknown_device", device=device_id)
        # Security: domain services skip HA's entity permission policy; check it here.
        await async_require_mower_control(hass, call, [mower_id])
        if not _is_device_online(coordinator, mower_id):
            raise localized_exception(ServiceValidationError, hass, "offline")
        raise_if_firmware_upgrading(coordinator, mower_id, as_service_error)
        task_name = call.data.get("task_name") or resolve_selected_task_name(coordinator, mower_id)
        if not task_name:
            raise localized_exception(ServiceValidationError, hass, "no_task")
        if coordinator.plans_loaded(mower_id) and task_name not in list_oauth_task_names(
            coordinator.device_data[mower_id]
        ):
            raise localized_exception(ServiceValidationError, hass, "invalid_task", task=task_name)
        await async_execute_device_command(
            coordinator,
            mower_id,
            sdk.start_planned_mowing(mower_id, task_name=task_name),
            timeout=15.0,
            operation="start planned mowing",
            reauth_reason="service_planned_auth",
            map_error=as_service_error,
        )

    _COMMAND_SERVICES: list[tuple[str, str, float]] = [
        (SERVICE_START_MOWING, "start_mowing", 15.0),
        (SERVICE_PAUSE_MOWING, "pause_mowing", 10.0),
        (SERVICE_RESUME_MOWING, "resume_mowing", 10.0),
        (SERVICE_RETURN_TO_DOCK, "return_to_dock", 12.0),
        (SERVICE_CANCEL_RETURN_TO_DOCK, "cancel_return_to_dock", 10.0),
        (SERVICE_END_CURRENT_JOB, "end_current_job", 10.0),
    ]

    for service_name, sdk_method, timeout in _COMMAND_SERVICES:
        hass.services.async_register(
            DOMAIN,
            service_name,
            (
                _accept_target(hass, _make_command_handler(hass, sdk_method, timeout))
                if service_name in _TARGET_SERVICE_SCHEMAS
                else _make_command_handler(hass, sdk_method, timeout)
            ),
            schema=_TARGET_SERVICE_SCHEMAS.get(service_name, _DEVICE_ID_SCHEMA),
        )

    hass.services.async_register(
        DOMAIN,
        SERVICE_START_PLANNED_MOWING,
        _accept_target(hass, handle_start_planned_mowing),
        schema=_TARGET_START_PLANNED_SCHEMA,
    )

    async def handle_switch_local_device(call: ServiceCall) -> None:
        from .panel_local_switch import async_apply_panel_local_switch_for_service

        from .panel_local_devices import resolve_mammotion_config_entry

        # Security: switching drops the current mower session and stores a new address,
        # so the caller must be allowed to control the current mower(s) of this entry and
        # the target one. Checked before anything is torn down.
        entry = resolve_mammotion_config_entry(hass, call.data.get("entry_id"))
        entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id) if entry else None
        coordinator = entry_data.get("coordinator") if isinstance(entry_data, dict) else None
        mower_ids = list(getattr(coordinator, "devices", {}) or {})
        target_id = str(call.data["key"]).split("|", 1)[0]
        if target_id and target_id not in mower_ids:
            mower_ids.append(target_id)
        await async_require_mower_control(hass, call, mower_ids)

        # Security: addresses are free text from the caller; accept IPv4 literals only,
        # before probing or tearing down the live session. An empty host keeps the old
        # behaviour of falling back to the saved address.
        if str(call.data["host"]).strip():
            require_local_ipv4(call.data["host"])
        raw_devices = call.data.get("devices")
        device_hosts: list[dict[str, str]] | None = None
        if isinstance(raw_devices, list):
            device_hosts = [
                {"key": str(item.get("key") or ""), "host": str(item.get("host") or "")}
                for item in raw_devices
                if isinstance(item, dict)
            ]
            for item in device_hosts:
                if item["key"] and item["host"].strip():
                    require_local_ipv4(item["host"])
        try:
            await async_apply_panel_local_switch_for_service(
                hass,
                entry_id=call.data.get("entry_id"),
                key=str(call.data["key"]),
                host=str(call.data["host"]),
                device_hosts=device_hosts,
            )
        except RuntimeError as err:
            message = str(err)
            if message in {
                "local_network_unavailable",
                "device_unbound",
                "cloud_device_unsupported",
                "cloud_model_support_unknown",
            }:
                raise ServiceValidationError(message) from err
            raise ServiceValidationError(message or "Device switch failed") from err

    hass.services.async_register(
        DOMAIN,
        SERVICE_SWITCH_LOCAL_DEVICE,
        handle_switch_local_device,
        schema=vol.Schema(
            {
                vol.Required("key"): str,
                vol.Required("host"): str,
                vol.Optional("entry_id"): str,
                vol.Optional("devices"): [
                    vol.Schema(
                        {
                            vol.Required("key"): str,
                            vol.Required("host"): str,
                        }
                    )
                ],
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SELECT_WORK_AREAS,
        _handle_select_work_areas_factory(hass),
        schema=_SELECT_WORK_AREAS_SCHEMA,
    )
    hass.data[_SERVICES_REGISTERED_KEY] = True


# select_work_areas used to be an entity service. Its work-area select is a CONFIG entity
# (kept out of the automation editor's device actions), and HA's entity service call skips
# CONFIG entities when the target is a device or an area, so a device target would match
# nothing. As a domain service it expands the target itself, CONFIG entities included.
SERVICE_SELECT_WORK_AREAS = "select_work_areas"
_SELECT_WORK_AREAS_SCHEMA = cv.make_entity_service_schema(
    {vol.Required("areas"): vol.All(cv.ensure_list, [vol.Coerce(str)])}
)


def _handle_select_work_areas_factory(
    hass: HomeAssistant,
) -> Callable[[ServiceCall], Awaitable[None]]:
    async def handler(call: ServiceCall) -> None:
        from homeassistant.helpers import entity_platform

        from .area_select import ImmediateAreaSelect
        from .service_permissions import async_require_entity_control

        referenced = async_extract_referenced_entity_ids(
            hass,
            TargetSelection(call.data),
            primary_entities_only=False,
        )
        wanted = referenced.referenced | referenced.indirectly_referenced
        # Only the work-area select implements this (the task select on the same device is skipped).
        entities = [
            entity
            for platform in entity_platform.async_get_platforms(hass, DOMAIN)
            if platform.domain == "select"
            for entity_id, entity in platform.entities.items()
            if entity_id in wanted and isinstance(entity, ImmediateAreaSelect)
        ]
        if not entities:
            raise ServiceValidationError(
                "No Mammotion work-area select found for this target"
            )
        await async_require_entity_control(
            hass, call, [entity.entity_id for entity in entities]
        )
        for entity in entities:
            await entity.async_select_areas(list(call.data["areas"]))

    return handler


def async_unload_services(hass: HomeAssistant) -> None:
    """Remove Mammotion services when the last config entry is unloaded."""
    if not hass.data.pop(_SERVICES_REGISTERED_KEY, False):
        return
    for service in _ALL_SERVICES:
        hass.services.async_remove(DOMAIN, service)
    hass.services.async_remove(DOMAIN, SERVICE_SELECT_WORK_AREAS)
