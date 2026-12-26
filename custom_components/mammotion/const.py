"""Constants for the Mammotion SDK integration.

Entity and service constants: buttons, service names, and sensor field keys.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Final

DOMAIN: Final = "mammotion"
LEGACY_DOMAIN: Final = "mammotion_sdk"

AUTH_TYPE_OAUTH: Final = "oauth"
AUTH_TYPE_OAUTH_PKCE: Final = "oauth_pkce"

# HA OAuth callback paths (not cloud-env specific). MY_REDIRECT_URI must be
# Home Assistant's official OAuth redirect slug (config_entry_oauth2_flow.MY_AUTH_CALLBACK_PATH),
# because my.home-assistant.io only forwards the registered "oauth" redirect to
# /auth/external/callback; a custom slug returns 404.
MY_REDIRECT_URI: Final = "https://my.home-assistant.io/redirect/oauth"
AUTH_CALLBACK_PATH: Final = "/auth/external/callback"


def ha_device_identifiers(device_id: str) -> set[tuple[str, str]]:
    """Current and pre-rename device identifiers so existing HA devices still match."""
    return {(DOMAIN, device_id), (LEGACY_DOMAIN, device_id)}

PLATFORMS: Final = [
    "lawn_mower",
    "sensor",
    "binary_sensor",
    "button",
    "select",
    "number",
    "device_tracker",
]

CONNECTION_MODE_CLOUD: Final = "cloud"
CONNECTION_MODE_LOCAL: Final = "local"
CONF_CONNECTION_MODE: Final = "connection_mode"
CONF_LOCAL_DEVICE_ID: Final = "local_device_id"
CONF_LOCAL_DEVICE_NAME: Final = "local_device_name"
CONF_LOCAL_DEVICE_HOST: Final = "local_device_host"
CONF_LOCAL_CLIENT_IP: Final = "local_client_ip"
CONF_LOCAL_MANUAL_SETUP: Final = "local_manual_setup"
CONF_LOCAL_DEVICE_REGISTRY: Final = "local_device_registry"
DEFAULT_LOCAL_PORT: Final = 7681


def connection_mode_from_data(data: Mapping[str, Any] | None) -> str:
    """Resolve cloud vs local from ConfigEntry data, defaulting to cloud."""
    if not data:
        return CONNECTION_MODE_CLOUD
    mode = data.get(CONF_CONNECTION_MODE)
    if mode == CONNECTION_MODE_LOCAL or data.get("auth_type") == "local":
        return CONNECTION_MODE_LOCAL
    return CONNECTION_MODE_CLOUD

# Config entry options: device_id → selected OAuth plan task name
CONF_OAUTH_SELECTED_TASKS: Final = "oauth_selected_tasks"

DEVICE_DETAILS_REFRESH_HOURS: Final = 24
SSE_NOTIFY_DEBOUNCE_SECONDS: Final = 0.2
SSE_SETUP_WAIT_SECONDS: Final = 15.0
SSE_BACKGROUND_CONNECT_LOG_INTERVAL: Final = 60.0
# One SSE burst can announce several mowers at once; wait this long before renewing the
# property subscription so a batch causes one round trip instead of one per mower.
SUBSCRIBE_SYNC_DELAY_SECONDS: Final = 2.0

ENTITY_KEY_BATTERY_LEVEL: Final = "battery_level"
ENTITY_KEY_DEVICE_NICKNAME: Final = "device_nickname"
ENTITY_KEY_DEVICE_TRACKER: Final = "device_tracker"
ENTITY_KEY_ONLINE: Final = "online"
# Epoch time of the last SSE/REST online report. Kept as an entity so automations can
# measure how long the mower has been unreachable, not just react to the online flag.
ENTITY_KEY_LAST_ONLINE: Final = "last_online"
ENTITY_KEY_MODEL: Final = "model"
ENTITY_KEY_VERSION: Final = "version"
ENTITY_KEY_MAIN_STATUS: Final = "main_status"
ENTITY_KEY_USED_NETWORK: Final = "used_network"
ENTITY_KEY_SELF_CHECK_STATUS: Final = "self_check_status"

# Mammotion SSE selfCheckStatus codes (HA enum sensor options + translation keys)
SELF_CHECK_STATUS_OPTIONS: Final = (
    "10",
    "11",
    "12",
    "13",
    "14",
    "15",
    "16",
    "17",
    "20",
    "21",
    "23",
    "24",
    "25",
    "26",
    "27",
    "29",
    "30",
    "31",
    "34",
    "35",
    "40",
    "41",
    "42",
    "43",
    "44",
    "45",
)
ENTITY_KEY_WIFI_ENABLE: Final = "wifi_enable"
ENTITY_KEY_WIFI_SIGNAL_GRID: Final = "wifi_signal_grid"
ENTITY_KEY_FOUR_G_ENABLE: Final = "four_g_enable"
ENTITY_KEY_FOUR_G_SIGNAL_GRID: Final = "four_g_signal_grid"
ENTITY_KEY_WORK_AREA: Final = "work_area"
ENTITY_KEY_REMAIN_AREA: Final = "remain_area"
ENTITY_KEY_WORK_PROGRESS: Final = "work_progress"
ENTITY_KEY_ELAPSED_TIME: Final = "elapsed_time"
ENTITY_KEY_LEFT_TIME: Final = "left_time"
ENTITY_KEY_MILEAGE: Final = "mileage"
ENTITY_KEY_WORK_TIME: Final = "work_time"
ENTITY_KEY_BAT_CYCLES: Final = "bat_cycles"
ENTITY_KEY_BLADE_USED_TIME: Final = "blade_used_time"
ENTITY_KEY_TASK_REPORT: Final = "task_report"
# Resolved next occurrence of the enabled scheduled jobs (clock time + repeat weekdays).
ENTITY_KEY_NEXT_SCHEDULED_JOB: Final = "next_scheduled_job"
ENTITY_KEY_LOCAL_CONNECTION_STATUS: Final = "local_connection_status"
ENTITY_KEY_ERROR_CODE: Final = "error_code"
ENTITY_KEY_LAWN_MOWER: Final = "lawn_mower"

LOCAL_CONNECTION_STATUS_OPTIONS: Final = (
    "connecting",
    "connected",
    "reconnecting",
    "disconnected",
    # Not an IP/port problem (TLS, auth rejection, ticket refused): no auto retry;
    # the user changes the network in the panel switch dialog.
    "failed",
)

BLOCKING_SELF_CHECK_STATUS_CODES: Final = frozenset({11, 12, 13, 15, 16, 17, 26, 27})

ENTITY_KEY_CHARGING: Final = "charging"
ENTITY_KEY_PROBLEM: Final = "problem"

# Device status sensor states. Cloud and local report different vendor strings
# (Mowing/Working, TaskPaused/Paused, Abnormal ...); automations match these stable values instead.
DEVICE_STATUS_OPTIONS: Final = (
    "mowing",
    "paused",
    "returning",
    "standby",
    "docked",
    "charging",
    "mapping",
    "updating",
    "error",
    "offline",
    "other",
)
ONLINE_STATUS_OPTIONS: Final = ("online", "offline")
WIFI_STATUS_OPTIONS: Final = ("connected", "disconnected")

# entity_id object id per entity key. The prefix is the mower serial name, so the id
# does not depend on the nickname, the HA language or a later rename.
# An empty object id means the entity is the device's main entity (lawn_mower.<mower>).
ENTITY_OBJECT_IDS: Final = {
    "start_planned_mowing": "start_planned_mowing",
    "cancel_return_to_dock": "cancel_return_to_dock",
    "end_current_job": "end_current_job",
    "lawn_mower": "",
    "oauth_task_select": "scheduled_task",
    "immediate_knife_height": "cutting_height",
    "immediate_work_area": "work_areas",
    "device_nickname": "nickname",
    "work_area": "job_area",
    "work_progress": "job_progress",
    "elapsed_time": "job_elapsed_time",
    "left_time": "job_remaining_time",
    "remain_area": "job_remaining_area",
    "error_code": "error_code",
    "problem": "problem",
    "online": "online",
    "main_status": "status",
    "self_check_status": "self_check",
    "battery_level": "battery",
    "charging": "charging",
    "wifi_signal_grid": "wifi_signal",
    "four_g_signal_grid": "4g_signal",
    "wifi_enable": "wifi",
    "model": "model",
    "version": "version",
    "mileage": "total_mileage",
    "work_time": "total_work_time",
    "bat_cycles": "battery_cycles",
    "blade_used_time": "blade_usage_time",
    "task_report": "job_report",
    "local_connection_status": "local_connection",
    "device_tracker": "location",
}

# Mower control buttons
BUTTON_START_PLANNED_MOWING: Final = "start_planned_mowing"
BUTTON_CANCEL_RETURN_TO_DOCK: Final = "cancel_return_to_dock"
BUTTON_END_CURRENT_JOB: Final = "end_current_job"

# Home Assistant service names
SERVICE_START_MOWING: Final = "start_mowing"
SERVICE_START_PLANNED_MOWING: Final = "start_planned_mowing"
SERVICE_PAUSE_MOWING: Final = "pause_mowing"
SERVICE_RESUME_MOWING: Final = "resume_mowing"
SERVICE_RETURN_TO_DOCK: Final = "return_to_dock"
SERVICE_CANCEL_RETURN_TO_DOCK: Final = "cancel_return_to_dock"
SERVICE_END_CURRENT_JOB: Final = "end_current_job"
SERVICE_SWITCH_LOCAL_DEVICE: Final = "switch_local_device"
