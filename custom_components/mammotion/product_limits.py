"""What each mower model can do, from the product table that ships with the SDK."""
from __future__ import annotations

import json
from functools import lru_cache
from importlib.resources import files
from typing import Any

# Column prefixes in the product table.
CUTTING_HEIGHT = "cutter_height"  # mm
PATH_SPACING = "working_pathSpace"  # cm
WORKING_SPEED = "working_speed"  # m/s


@lru_cache(maxsize=1)
def preload_product_limits() -> tuple[tuple[str, dict[str, Any]], ...]:
    """Model code and table row of every product. Blocking on the first call, cached after it."""
    table = json.loads(
        files("robotmower_sdk").joinpath("device_configuration_form.json").read_text("utf-8")
    )
    return tuple(
        (code, product)
        for product in table["deviceMode"]
        for key in ("extMod", "intMod")
        if len(code := _code(product.get(key))) >= 4 and not code.isdigit()
    )


def model_range(model: str | None, limit: str) -> tuple[float, float] | None:
    """Lowest and highest value the model accepts, or None when the table does not settle it.

    Not every size of a mower is listed. One that is missing gets the range of its product
    line (the model without its last word) when all listed sizes of that line agree.
    """
    wanted = _code(model)
    if len(wanted) < 4:
        return None
    line = wanted.rpartition(" ")[0]
    products = preload_product_limits()
    matches = (
        [row for code, row in products if code == wanted]
        or [row for code, row in products if code.startswith(wanted) or wanted.startswith(code)]
        or [row for code, row in products if line and code.startswith(f"{line} ")]
    )
    ranges = {(row.get(f"{limit}_min"), row.get(f"{limit}_max")) for row in matches}
    if len(ranges) != 1:
        return None
    minimum, maximum = ranges.pop()
    return (minimum, maximum) if minimum and maximum and minimum <= maximum else None


def within_model_range(model: str | None, limit: str, value: float) -> float:
    """The value, moved to the nearest one the model accepts."""
    minimum, maximum = model_range(model, limit) or (value, value)
    return min(max(value, minimum), maximum)


def _code(value: Any) -> str:
    return str(value or "").strip().casefold()
