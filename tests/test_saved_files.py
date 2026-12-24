"""Maps, reports and events saved on disk."""

import threading
from unittest.mock import patch

from homeassistant.core import HomeAssistant

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator
from custom_components.mammotion.data_paths import (
    events_dir,
    maps_dir,
    task_reports_dir,
)

from .conftest import INTEGRATION, MOWER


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
