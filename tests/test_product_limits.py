"""Limits per mower model."""

import pytest

from custom_components.mammotion.coordinator import MammotionDataUpdateCoordinator
from custom_components.mammotion.cutting_height import knife_height_spec
from custom_components.mammotion.product_limits import (
    CUTTING_HEIGHT,
    PATH_SPACING,
    WORKING_SPEED,
    model_range,
    within_model_range,
)
from custom_components.mammotion.work_parameters import immediate_start_parameters

from .conftest import MOWER


@pytest.mark.parametrize(
    ("model", "limit", "expected"),
    [
        ("LUBA mini 2 Vision 1000", PATH_SPACING, (8, 12)),
        ("LUBA mini 2 AWD 1000X", CUTTING_HEIGHT, (20, 65)),  # unlisted size: its product line
        ("LUBA mini 2 AWD 1000X", PATH_SPACING, (8, 14)),
        ("YUKA 2000", WORKING_SPEED, (0.2, 0.6)),
        ("LUBA 4 AWD 3000", PATH_SPACING, None),  # listed twice with different ranges
        ("Mystery 9000", PATH_SPACING, None),
        (None, PATH_SPACING, None),
    ],
)
def test_model_range(model: str | None, limit: str, expected: tuple | None) -> None:
    assert model_range(model, limit) == expected


def test_value_moves_into_the_model_range() -> None:
    assert within_model_range("LUBA mini 2 Vision 1000", PATH_SPACING, 25) == 12
    assert within_model_range("LUBA mini 2 Vision 1000", PATH_SPACING, 10) == 10
    assert within_model_range("Mystery 9000", PATH_SPACING, 25) == 25


async def test_start_uses_the_limits_of_the_model(
    coordinator: MammotionDataUpdateCoordinator,
) -> None:
    coordinator.devices[MOWER].model = "LUBA mini 2 AWD 1000X"

    params = immediate_start_parameters(coordinator, MOWER)

    assert params["path_space"] == 14  # this mower's name alone gives 25
    assert knife_height_spec(coordinator, MOWER)[:2] == (20, 65)
