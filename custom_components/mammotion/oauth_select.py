"""Scheduled-task selector for choosing which task "start scheduled job" runs."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

# Shown while the mower has no scheduled tasks. Never stored as a selection or sent.
_NO_TASKS = "no_tasks"

_SELECTED_TASK_ATTRIBUTES: tuple[str, ...] = (
    "trigger_time",
    "weekdays",
    "enabled",
    "zone_count",
    "speed",
    "cutting_height_mm",
    "path_spacing_cm",
)
from .action_options import TASK_FIELD, async_offer_options
from .coordinator import MammotionDataUpdateCoordinator
from .deprecation import async_purge_connection_mode_select
from .entity import MammotionEntity
from .area_select import ImmediateAreaSelect
from .device_bind import raise_if_device_unbound
from .platform_registry import setup_device_platform
from .task_selection import (
    get_selected_task,
    get_selected_task_name,
    list_oauth_task_names,
    reconcile_and_persist_selected_task,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MammotionDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_purge_connection_mode_select(hass, entry.entry_id)
    # select_work_areas is a domain service now (services.py): the work-area select is a
    # CONFIG entity, which an entity service skips for device targets.

    setup_device_platform(
        hass,
        entry.entry_id,
        coordinator,
        # Cloud and local share work-area selection. Cloud areas come from zones.json in the map that was already downloaded.
        lambda device_id: [
            OAuthTaskSelect(coordinator, device_id),
            ImmediateAreaSelect(coordinator, device_id),
        ],
        async_add_entities,
        update_before_add=True,
    )


class OAuthTaskSelect(MammotionEntity, SelectEntity):
    """Choose the scheduled-task name to start."""

    def __init__(self, coordinator: MammotionDataUpdateCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, "oauth_task_select")
        self._attr_has_entity_name = True
        self._attr_translation_key = "oauth_task_select"
        self._attr_icon = "mdi:calendar-check"
        # Read by the "start planned mowing" button; not an automation action itself.
        self._attr_entity_category = EntityCategory.CONFIG

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if reconcile_and_persist_selected_task(self.coordinator, self.device_id):
            self.async_write_ha_state()
        self._offer_tasks()

    def _offer_tasks(self) -> None:
        async_offer_options(
            self.hass, TASK_FIELD, self.device_id, list_oauth_task_names(self.get_device_data())
        )

    @property
    def available(self) -> bool:
        return super().available and not self.coordinator.is_device_unbound(self.device_id)

    @property
    def options(self) -> list[str]:
        """Names of the scheduled tasks that can be selected, or the "no tasks" placeholder."""
        names = list_oauth_task_names(self.get_device_data())
        if not names and self.coordinator.plans_loaded(self.device_id):
            return [_NO_TASKS]
        return names

    @property
    def current_option(self) -> str | None:
        """Return the selected planned task name without mutating config entry state."""
        options = self.options
        if options == [_NO_TASKS]:
            return _NO_TASKS
        selected_task = get_selected_task_name(self.coordinator, self.device_id)
        return selected_task if selected_task in options else None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose safe details for native HA and the embedded Schedule view."""
        attrs: dict[str, object] = {}
        store = self.get_device_data()
        jobs = store.get("oauth_scheduled_jobs")
        attrs["scheduled_jobs"] = list(jobs) if isinstance(jobs, list) else []
        attrs["connection_mode"] = "local" if self.coordinator.is_local else "cloud"
        selected = get_selected_task(store)
        if selected:
            # Only readable task settings. Protocol codes such as edge_mode or job_mode stay in
            # scheduled_jobs for the panel; as top-level attributes they meant nothing in automations.
            attrs.update(
                {
                    key: selected[key]
                    for key in _SELECTED_TASK_ATTRIBUTES
                    if key in selected
                }
            )
        return attrs

    def _handle_coordinator_update(self) -> None:
        if not self.coordinator.should_handle_update(self.device_id):
            return
        reconcile_and_persist_selected_task(self.coordinator, self.device_id)
        self._offer_tasks()
        super()._handle_coordinator_update()

    async def async_select_option(self, option: str) -> None:
        """Save the scheduled task the user selected."""
        raise_if_device_unbound(self.coordinator, self.device_id)
        options = self.options
        if option not in options:
            from .error_messages import localized_exception

            raise localized_exception(HomeAssistantError, self.hass, "invalid_task", task=option)
        if options == [_NO_TASKS]:
            return
        self.get_device_data()["oauth_selected_task"] = option
        self.coordinator.persist_oauth_selected_task(self.device_id, option)
        self.async_write_ha_state()
