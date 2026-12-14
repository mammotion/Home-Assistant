"""Typed payloads stored on the coordinator (not HA entity state)."""
from __future__ import annotations

from typing import Any, TypedDict


class OAuthScheduledJob(TypedDict, total=False):
    """One planned job shown in the OAuth/local task select."""

    task_id: Any
    task_name: Any
    plan_id: str
    trigger_time: str
    weekdays: list[str]
    enabled: bool
    zone_count: int
    zone_hashes: list[str]
    speed: float
    cutting_height_mm: int
    path_spacing_cm: int
    edge_mode: int
    channel_mode: int
    random_direction: bool
    direction_mode: int
    direction_angle: int
    forbidden_area_laps: int
    ultrasonic: int
    job_content: int
    job_mode: int
    dump_interval_area: int
