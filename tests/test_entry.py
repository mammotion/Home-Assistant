"""Setup, unload, migration and the entities of a whole entry."""

import threading
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pytest_homeassistant_custom_component.common import MockConfigEntry
from robotmower_sdk import MammotionSDK

from custom_components.mammotion import statistics_migration
from custom_components.mammotion.config_flow import ConfigFlow
from custom_components.mammotion.const import PLATFORMS
from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator
from custom_components.mammotion.data_paths import events_dir, maps_dir, task_reports_dir
from custom_components.mammotion.work_parameters import immediate_start_parameters

from .conftest import DOMAIN, INTEGRATION, MOWER, MOWER_NAME, entity_id, set_up


def _platforms(hass: HomeAssistant, entry: MockConfigEntry) -> set[str]:
    return {
        item.domain
        for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    }


async def test_every_platform_adds_its_entities(
    hass: HomeAssistant, entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    # Home Assistant only logs a platform that fails to set up.
    assert _platforms(hass, entry) == set(PLATFORMS)
    assert not [r for r in caplog.get_records("setup") if r.levelname == "ERROR"]


async def test_manual_setup_loads_while_the_mower_is_unreachable(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(
        config_entry, data={**config_entry.data, "local_manual_setup": True}
    )
    with (
        patch(f"{INTEGRATION}.runtime_local.start_local_websockets", AsyncMock()),
        patch.object(MammotionSDK, "wait_for_local_api_connected", AsyncMock(return_value=False)),
    ):
        await set_up(hass, config_entry)

    assert _platforms(hass, config_entry) == set(PLATFORMS)
    await hass.config_entries.async_unload(config_entry.entry_id)


def _register(hass: HomeAssistant, entry: MockConfigEntry, key: str, object_id: str) -> str:
    """An entity from a version before the fixed ids."""
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, MOWER)}, name=MOWER_NAME
    )
    return (
        er.async_get(hass)
        .async_get_or_create(
            "sensor",
            DOMAIN,
            f"{MOWER}_{key}",
            config_entry=entry,
            device_id=device.id,
            object_id_base=object_id,
        )
        .entity_id
    )


async def test_ids_are_migrated_once_and_user_ids_survive_restarts(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    legacy = _register(hass, config_entry, "battery_level", "hua yuan battery")
    with patch(f"{INTEGRATION}.async_start_local_websockets_safe", AsyncMock()):
        await set_up(hass, config_entry)
        battery = entity_id(hass, "sensor", "battery_level")
        assert battery != legacy
        assert battery == "sensor.luba_vslkjx_battery"

        registry = er.async_get(hass)
        registry.async_update_entity(battery, new_entity_id="sensor.my_battery")
        error = entity_id(hass, "sensor", "error_code")
        registry.async_update_entity(error, new_entity_id="sensor.my_fault")
        await hass.config_entries.async_reload(config_entry.entry_id)
        await hass.async_block_till_done()

        assert entity_id(hass, "sensor", "battery_level") == "sensor.my_battery"
        assert entity_id(hass, "sensor", "error_code") == "sensor.my_fault"

        # The update to this version, for a user who renamed an entity on 1.1.2.
        hass.config_entries.async_update_entry(config_entry, minor_version=1)
        await hass.config_entries.async_reload(config_entry.entry_id)
        await hass.async_block_till_done()

        assert entity_id(hass, "sensor", "battery_level") == "sensor.my_battery"
        assert config_entry.minor_version == ConfigFlow.MINOR_VERSION
        await hass.config_entries.async_unload(config_entry.entry_id)


async def test_abnormal_mower_is_a_problem(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> None:
    coordinator.device_data[MOWER].update(online=True, main_status="Abnormal")
    coordinator.async_notify_entities(MOWER)
    await hass.async_block_till_done()

    assert hass.states.get(entity_id(hass, "lawn_mower", "lawn_mower")).state == "error"
    assert hass.states.get(entity_id(hass, "binary_sensor", "problem")).state == "on"


async def test_unload_stops_the_coordinator_after_the_platforms(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    runtime = hass.data[DOMAIN][entry.entry_id]
    with patch.object(hass.config_entries, "async_unload_platforms", AsyncMock(return_value=False)):
        assert not await hass.config_entries.async_unload(entry.entry_id)
    assert not runtime["shutdown_event"].is_set()
    assert all(registry.active for registry in runtime["entity_registries"])

    entry.mock_state(hass, ConfigEntryState.LOADED)
    with patch.object(DataUpdateCoordinator, "async_shutdown", AsyncMock()) as shutdown:
        assert await hass.config_entries.async_unload(entry.entry_id)
    shutdown.assert_awaited()
    assert runtime["shutdown_event"].is_set()


async def test_registry_events_are_handled_on_the_event_loop(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    threads: list[int] = []
    with patch(
        f"{INTEGRATION}.entity_order.async_call_later",
        side_effect=lambda *_: threads.append(threading.get_ident()) or (lambda: None),
    ):
        _register(hass, entry, "late", "late")
        await hass.async_block_till_done()

    assert threads == [threading.get_ident()]


async def test_saved_files_are_read_off_the_loop_and_applied_on_it(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> None:
    writers: set[int] = set()

    class _Store(dict):
        def __setitem__(self, key: str, value: object) -> None:
            writers.add(threading.get_ident())
            super().__setitem__(key, value)

    coordinator.device_data[MOWER] = _Store(coordinator.device_data[MOWER])
    (maps_dir(hass) / MOWER / "backup_nav" / "data").mkdir(parents=True)
    report = task_reports_dir(hass) / MOWER / "r1.tar.zst"
    report.parent.mkdir(parents=True)
    report.touch()
    events = events_dir(hass) / f"{MOWER}.json"

    await coordinator.async_load_maps(MOWER, maps_dir(hass) / MOWER)
    await coordinator.async_load_task_reports(MOWER, report.parent)
    with patch(
        f"{INTEGRATION}.coordinator.load_event_records",
        return_value=[{"code": 1, "timestamp": 2}],
    ):
        assert await coordinator.async_load_event_codes(MOWER, events)

    store = coordinator.device_data[MOWER]
    assert store["map_files"]["backup_nav"]
    assert store["task_reports"][0]["resource_id"] == "r1"
    assert [row["code"] for row in store["recent_device_events"]] == [1]
    assert writers == {threading.get_ident()}


async def test_statistics_metadata_is_read_in_the_recorder_executor(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    hass.config.components.add("recorder")
    recorder = AsyncMock()
    recorder.async_add_executor_job.return_value = {}
    try:
        with patch("homeassistant.components.recorder.get_instance", return_value=recorder):
            await statistics_migration.async_migrate_sensor_statistics(hass)
    finally:
        hass.config.components.remove("recorder")

    recorder.async_add_executor_job.assert_awaited_once()


async def test_job_controls_leave_the_configuration_section(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    registry = er.async_get(hass)
    controls = [
        entity_id(hass, "button", "start_planned_mowing"),
        entity_id(hass, "button", "cancel_return_to_dock"),
        entity_id(hass, "button", "end_current_job"),
        entity_id(hass, "select", "oauth_task_select"),
        entity_id(hass, "select", "immediate_work_area"),
    ]
    for control in controls:  # as earlier versions registered them
        registry.async_update_entity(control, entity_category=EntityCategory.CONFIG)

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert [registry.async_get(control).entity_category for control in controls] == [None] * 5
    height = registry.async_get(entity_id(hass, "number", "immediate_knife_height"))
    assert height.entity_category is EntityCategory.CONFIG


async def test_cutting_height_survives_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, coordinator: MammotionDataUpdateCoordinator
) -> None:
    height = entity_id(hass, "number", "immediate_knife_height")
    await hass.services.async_call(
        "number", "set_value", {"entity_id": height, "value": 35}, blocking=True
    )
    await hass.async_block_till_done()
    # Saving must not reload the entry: that would drop the mower's connection.
    assert hass.data[DOMAIN][entry.entry_id]["coordinator"] is coordinator

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get(height).state == "35"
    reloaded = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    assert immediate_start_parameters(reloaded, MOWER)["knife_height"] == 35


async def test_usage_totals_are_shown_in_large_units(
    hass: HomeAssistant, coordinator: MammotionDataUpdateCoordinator
) -> None:
    coordinator.device_data[MOWER].update(
        online=True, mileage=40600, work_time=7200, blade_used_time=5400
    )
    coordinator.async_notify_entities(MOWER)
    await hass.async_block_till_done()

    for key, value, unit in (
        ("mileage", 40.6, "km"),
        ("work_time", 2, "h"),
        ("blade_used_time", 1.5, "h"),
    ):
        state = hass.states.get(entity_id(hass, "sensor", key))
        assert (float(state.state), state.attributes["unit_of_measurement"]) == (value, unit)
