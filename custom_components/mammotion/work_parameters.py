"""Knife height and areas for the next immediate job. Cloud and local share one selection."""
from __future__ import annotations

from robotmower_sdk.transport.local.start_profile import profile_parameters
from robotmower_sdk.transport.local.work_parameters import (
    WORK_PARAMETERS,
    validate_work_parameter,
)

from .cutting_height import device_list_model, knife_height_spec, model_height_spec
from .device_capabilities import mower_family
from .product_limits import PATH_SPACING, within_model_range

OPTION_KEY = "immediate_work_parameters"


def selected_zone_hashes(coordinator, device_id):
    """The selected areas. None means every area. They are turned into area ids before a cloud command is sent."""
    selected = coordinator.config_entry.options.get("immediate_work_area", {}).get(device_id)
    if selected is None:
        return None
    values = selected if isinstance(selected, list) else [selected]
    hashes = [str(item).strip() for item in values if str(item).strip()]
    return hashes or None


def get_work_parameters(coordinator, device_id):
    stored = coordinator.config_entry.options.get(OPTION_KEY, {}).get(device_id, {})
    result = {}
    for key, spec in WORK_PARAMETERS.items():
        if key == "knife_height":
            spec = knife_height_spec(coordinator, device_id) or spec
        try:
            result[key] = validate_work_parameter(
                key, stored.get(key, spec[3]), minimum=spec[0], maximum=spec[1]
            )
        except ValueError:
            result[key] = spec[3]
    selected = selected_zone_hashes(coordinator, device_id)
    if selected is not None:
        result["zone_hashes"] = selected
    return result


def _cloud_knife_height(coordinator, device_id) -> int:
    """Cloud knife height has to fall inside the product range. Luba uses the saved value. Every other model uses the default inside that range."""
    spec = model_height_spec(device_list_model(coordinator, device_id))
    if mower_family(coordinator, device_id) == "luba":
        return get_work_parameters(coordinator, device_id)["knife_height"]
    if spec is not None:
        return spec[3]
    # When this machine is missing from the product table, use 60, the value the app substitutes for a knife height of 0.
    return 60


def immediate_start_parameters(coordinator, device_id):
    """Parameters that go out with an immediate start."""
    if coordinator.is_local:
        params = get_work_parameters(coordinator, device_id)
    else:
        params = {}
        zones = selected_zone_hashes(coordinator, device_id)
        if zones is not None:
            params["zone_hashes"] = zones
        device = coordinator.devices.get(device_id)
        params["device_name"] = str(getattr(device, "device_name", "") or "")
        params["knife_height"] = _cloud_knife_height(coordinator, device_id)
    if "knife_height" in params and "model" not in params:
        model = device_list_model(coordinator, device_id)
        if model:
            params["model"] = model
    if "device_name" not in params:
        device = coordinator.devices.get(device_id)
        params["device_name"] = str(getattr(device, "device_name", "") or "")
    params.update(profile_parameters(params["device_name"]))
    params["path_space"] = within_model_range(
        device_list_model(coordinator, device_id), PATH_SPACING, params["path_space"]
    )
    return params


# Default for zone_hashes_override: use the areas saved by the panel / area select.
KEEP_SELECTED_AREAS = object()


async def async_immediate_start_parameters(
    coordinator, device_id, *, zone_hashes_override=KEEP_SELECTED_AREAS
):
    """A cloud immediate job is sent with area ids. The local protocol still uses area hashes.

    ``zone_hashes_override`` sets the areas for this one start only (from an automation)
    without touching the saved selection: a list of area hashes, or None for all areas.
    """
    from .area_select import (
        cloud_all_zone_ids,
        cloud_area_map_files,
        resolve_cloud_zone_ids,
    )

    params = immediate_start_parameters(coordinator, device_id)
    if zone_hashes_override is not KEEP_SELECTED_AREAS:
        if zone_hashes_override is None:
            params.pop("zone_hashes", None)
        else:
            params["zone_hashes"] = list(zone_hashes_override)
    selected = params.get("zone_hashes")
    if coordinator.is_local:
        return params

    map_files = await coordinator.hass.async_add_executor_job(
        cloud_area_map_files, coordinator.hass, device_id
    )
    if selected:
        params["zone_hashes"] = await coordinator.hass.async_add_executor_job(
            resolve_cloud_zone_ids, map_files, list(selected)
        )
        return params
    zone_ids = await coordinator.hass.async_add_executor_job(
        cloud_all_zone_ids, coordinator.hass, device_id
    )
    if not zone_ids:
        raise ValueError("No work areas available")
    params["zone_hashes"] = zone_ids
    return params


def set_work_parameter(coordinator, device_id, key, value):
    if key != "knife_height":
        raise ValueError("Only cutting height can be configured")
    spec = knife_height_spec(coordinator, device_id)
    if spec is None:
        raise ValueError("Cutting-height range is unavailable for this product")
    value = validate_work_parameter(key, value, minimum=spec[0], maximum=spec[1])
    entry = coordinator.config_entry
    settings = dict(entry.options.get(OPTION_KEY, {}))
    settings[device_id] = {**settings.get(device_id, {}), key: value}
    coordinator.hass.config_entries.async_update_entry(
        entry, options={**entry.options, OPTION_KEY: settings}
    )
