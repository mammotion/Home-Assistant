"""Migrating the sensor statistics."""

from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mammotion import statistics_migration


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
