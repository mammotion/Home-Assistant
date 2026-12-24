"""Repair recorder statistics metadata after sensor units were added."""

from __future__ import annotations

import logging
from functools import partial
from typing import Final

from homeassistant.const import UnitOfLength, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import (
    DOMAIN,
    ENTITY_KEY_BLADE_USED_TIME,
    ENTITY_KEY_MILEAGE,
    ENTITY_KEY_WORK_TIME,
)

_LOGGER = logging.getLogger(__name__)

_STATISTICS_UNIT_MIGRATIONS: Final[tuple[tuple[str, str, str], ...]] = (
    (ENTITY_KEY_MILEAGE, UnitOfLength.METERS, "distance"),
    (ENTITY_KEY_WORK_TIME, UnitOfTime.SECONDS, "duration"),
    (ENTITY_KEY_BLADE_USED_TIME, UnitOfTime.SECONDS, "duration"),
)


async def async_migrate_sensor_statistics(hass: HomeAssistant) -> None:
    """Align stored statistics units with current sensor metadata."""
    if "recorder" not in hass.config.components:
        return

    from homeassistant.components.recorder import get_instance, statistics

    entity_reg = er.async_get(hass)
    targets: dict[str, tuple[str, str]] = {}

    for entry in entity_reg.entities.values():
        if entry.platform != DOMAIN or not entry.entity_id.startswith("sensor."):
            continue
        unique_id = entry.unique_id or ""
        for entity_key, unit, unit_class in _STATISTICS_UNIT_MIGRATIONS:
            if unique_id.endswith(f"_{entity_key}"):
                targets[entry.entity_id] = (unit, unit_class)
                break

    if not targets:
        return

    metadata = await get_instance(hass).async_add_executor_job(
        partial(statistics.get_metadata, statistic_ids=set(targets)),
        hass,
    )

    for statistic_id, (unit, unit_class) in targets.items():
        entry = metadata.get(statistic_id)
        if entry is None:
            continue
        current_unit = entry[1].get("unit_of_measurement")
        if current_unit == unit:
            continue
        if current_unit not in (None, ""):
            continue
        _LOGGER.info(
            "Updating statistics metadata for %s from unit %r to %r",
            statistic_id,
            current_unit,
            unit,
        )
        statistics.async_update_statistics_metadata(
            hass,
            statistic_id,
            new_unit_of_measurement=unit,
            new_unit_class=unit_class,
        )
