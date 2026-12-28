"""Resolve the task name the user picked for a scheduled job."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .const import CONF_OAUTH_SELECTED_TASKS

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .coordinator import MammotionDataUpdateCoordinator


def list_oauth_task_names(store: dict[str, Any]) -> list[str]:
    """Return scheduled task names from a device store (order preserved, deduplicated)."""
    jobs = store.get("oauth_scheduled_jobs")
    if not isinstance(jobs, list):
        return []
    seen: set[str] = set()
    names: list[str] = []
    for job in jobs:
        if not isinstance(job, dict) or not job.get("task_name"):
            continue
        name = str(job["task_name"])
        if name in seen:
            continue
        seen.add(name)
        names.append(name)
    return names


def get_persisted_selected_task(entry: ConfigEntry, device_id: str) -> str | None:
    """Read a persisted task selection for one device from config entry options."""
    selections = entry.options.get(CONF_OAUTH_SELECTED_TASKS)
    if not isinstance(selections, dict):
        return None
    value = selections.get(device_id)
    return str(value) if value else None


def build_persisted_selections(
    entry: ConfigEntry, device_id: str, task_name: str | None
) -> dict[str, dict[str, str]]:
    """Return options patch for one device's selected OAuth task."""
    selections = dict(entry.options.get(CONF_OAUTH_SELECTED_TASKS) or {})
    if task_name:
        selections[device_id] = task_name
    else:
        selections.pop(device_id, None)
    return {CONF_OAUTH_SELECTED_TASKS: selections}


def persist_selected_task(
    hass: HomeAssistant, entry: ConfigEntry, device_id: str, task_name: str | None
) -> None:
    """Persist the user's OAuth task selection across restarts."""
    patch = build_persisted_selections(entry, device_id, task_name)
    if entry.options.get(CONF_OAUTH_SELECTED_TASKS) == patch[CONF_OAUTH_SELECTED_TASKS]:
        return
    hass.config_entries.async_update_entry(entry, options={**entry.options, **patch})


def reconcile_oauth_selected_task(store: dict[str, Any]) -> bool:
    """Persist a valid selection; fall back to the first option or None."""
    options = list_oauth_task_names(store)
    selected_task = store.get("oauth_selected_task")
    if selected_task and selected_task in options:
        return False
    new_value = options[0] if options else None
    if store.get("oauth_selected_task") == new_value:
        return False
    store["oauth_selected_task"] = new_value
    return True


def get_selected_task_name(
    coordinator: "MammotionDataUpdateCoordinator", device_id: str
) -> str | None:
    """Return the selected task name without mutating state."""
    store = coordinator.device_data.get(device_id)
    if not isinstance(store, dict):
        return None
    selected_task = store.get("oauth_selected_task")
    return str(selected_task) if selected_task else None


def get_selected_task(store: dict[str, Any]) -> dict[str, Any] | None:
    """Return the full normalized record for the selected task."""
    selected = store.get("oauth_selected_task")
    jobs = store.get("oauth_scheduled_jobs")
    if not selected or not isinstance(jobs, list):
        return None
    return next(
        (
            job
            for job in jobs
            if isinstance(job, dict) and str(job.get("task_name") or "") == str(selected)
        ),
        None,
    )


def reconcile_and_persist_selected_task(
    coordinator: "MammotionDataUpdateCoordinator", device_id: str
) -> bool:
    """Reconcile the selected task and persist when it changed."""
    store = coordinator.device_data.get(device_id)
    if not isinstance(store, dict):
        return False
    if not coordinator.plans_loaded(device_id):
        # The list is empty because it has not arrived; keep the saved choice.
        return False
    if not reconcile_oauth_selected_task(store):
        return False
    coordinator.persist_oauth_selected_task(device_id, store.get("oauth_selected_task"))
    coordinator.async_notify_entities(device_id)
    return True


def resolve_selected_task_name(
    coordinator: "MammotionDataUpdateCoordinator", device_id: str
) -> str | None:
    """Return the listed task that is currently selected. An invalid option falls back to the first item in the list."""
    reconcile_and_persist_selected_task(coordinator, device_id)
    selected = get_selected_task_name(coordinator, device_id)
    return selected if selected in list_oauth_task_names(coordinator.device_data.get(device_id) or {}) else None
