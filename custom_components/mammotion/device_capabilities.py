"""UI capabilities determined by the original device name (not nickname)."""

from __future__ import annotations

from typing import Any


def _family_from_model(model: str | None) -> str | None:
    text = str(model or "").strip().lower()
    if not text:
        return None
    if "luba" in text:
        return "luba"
    if "yuka" in text:
        return "yuka"
    return None


def mower_family(coordinator: Any, device_id: str) -> str:
    device = coordinator.devices.get(device_id)
    name = str(getattr(device, "device_name", "") or "").strip().lower()
    if name.startswith("luba"):
        return "luba"
    if name.startswith("yuka"):
        return "yuka"
    from .cutting_height import device_list_model

    from_model = _family_from_model(device_list_model(coordinator, device_id))
    if from_model:
        return from_model
    return "unknown"
