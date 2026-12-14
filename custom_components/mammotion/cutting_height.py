"""Look up the knife-height range from the device-list model."""

from typing import Any

from robotmower_sdk.transport.local.work_parameters import (
    WORK_PARAMETERS,
    knife_height_median,
    model_knife_height_spec,
)

from .device_capabilities import mower_family


def list_model(device: Any) -> str | None:
    """Model written from the device list."""
    model = getattr(device, "model", None)
    if model in (None, "", "Unknown"):
        return None
    text = str(model).strip()
    return text or None


def device_list_model(coordinator: Any, device_id: str) -> str | None:
    """Prefer the list model stored on the device object."""
    device = coordinator.devices.get(device_id)
    model = list_model(device)
    if model:
        return model
    store = coordinator.get_device_store(device_id) or {}
    stored = store.get("model")
    if stored in (None, "", "Unknown"):
        return None
    text = str(stored).strip()
    return text or None


def knife_height_spec(coordinator: Any, device_id: str) -> tuple[int, int, int, int] | None:
    """Return this device's knife-height min, max, step, and default, in millimeters.
       When knife height has not been chosen by hand, the default stays at the median of that range.
    """
    spec = model_knife_height_spec(device_list_model(coordinator, device_id))
    if spec is None and mower_family(coordinator, device_id) == "luba":
        spec = WORK_PARAMETERS["knife_height"]
    if spec is None:
        return None
    if mower_family(coordinator, device_id) != "luba":
        return spec
    minimum, maximum, step, _default = spec
    return minimum, maximum, step, knife_height_median(minimum, maximum, step)


def assign_models_from_account_devices(devices: Any, account_devices: Any) -> int:
    """Write the model from the device list onto devices that are already registered."""
    listed = [item for item in account_devices or [] if item is not None]
    updated = 0
    for device in devices or []:
        if device is None:
            continue
        matched = _match_account_device(device, listed)
        model = list_model(matched)
        if model is None or getattr(device, "model", None) == model:
            continue
        device.model = model
        updated += 1
    return updated


def _match_account_device(device: Any, account_devices: list[Any]) -> Any | None:
    device_id = str(getattr(device, "device_id", "") or "")
    device_name = str(getattr(device, "device_name", "") or "").strip().casefold()
    for item in account_devices:
        if device_id and str(getattr(item, "device_id", "") or "") == device_id:
            return item
    if not device_name:
        return None
    for item in account_devices:
        name = str(getattr(item, "device_name", "") or "").strip().casefold()
        if name and name == device_name:
            return item
    return None
