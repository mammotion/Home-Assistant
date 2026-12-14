# Mammotion SDK Integration for Home Assistant

Thin integration: core logic lives in the PyPI package **`mammotion-cloud-sdk`** (import name `robotmower_sdk`). Home Assistant installs it from `manifest.json` → `requirements` when this integration loads.

## Features

- Official `lawn_mower` entity per device (activity + start / pause / dock)
- OAuth Open API authentication
- Device discovery and cloud polling
- Sensors, buttons, task selection, and device tracker
- Vendor services for planned mowing, cancel dock, and end job

## Release notes (Phase C) — breaking

**Removed buttons** (migrate automations to the official lawn mower entity):

| Removed | Use instead |
|---|---|
| `button.start_mowing` | `lawn_mower.start_mowing` |
| `button.pause_mowing` | `lawn_mower.pause` |
| `button.return_to_dock` | `lawn_mower.dock` |
| `button.resume_mowing` | `lawn_mower.start_mowing` (resumes when paused) |

Leftover entity-registry rows for those unique_ids are deleted on setup.

**Not removed:** planned-mowing / cancel-dock / end-job buttons, and all `mammotion.*` services. `pause_mowing` / `return_to_dock` **services** remain a compatibility layer only. `mammotion.start_mowing` is kept as well, and it is the service to use when an automation needs to pick the areas (see below).

**Standard control** is the `lawn_mower` entity:

- `lawn_mower.start_mowing` — if the mower is paused this resumes; otherwise it sends `CMD_START` with no plan name
- `lawn_mower.pause`
- `lawn_mower.dock`

`lawn_mower.start_mowing` never reads the selected plan. Pick a plan on the Select entity, then use the planned-mowing button or service.

Vendor extensions: `mammotion.start_planned_mowing`, `cancel_return_to_dock`, `end_current_job`.

### Start mowing in chosen areas

`mammotion.start_mowing` takes an optional `areas` field: area names as shown in the panel (custom names, `区域二`, `Zone 1`, `Name (3)` for duplicates), or an all-areas alias such as `全部区域`. A single name may be given as a string.

```yaml
action: mammotion.start_mowing
data:
  device_id: <mower device id>
  areas:
    - 前庭
    - 区域二
```

The areas apply to this job only. The selection saved in the panel is not changed, and when `areas` is left out that saved selection is used. An unknown name fails the call and the error lists the valid names.

`mammotion.select_work_areas` changes the saved selection instead. Target the mower device or the work-area select entity; on a device it only acts on the work-area select.

### Automation editor

For a mower, the editor's "By target" view lists each action on its own: `lawn_mower.pause` / `dock` / `start_mowing`, and `mammotion.start_mowing` (choose areas), `start_planned_mowing`, `cancel_return_to_dock`, `end_current_job`, `select_work_areas`. These `mammotion.*` services take the mower as a target (device or its `lawn_mower` entity, one mower per call); `data: device_id` keeps working as before.

The three buttons, the work-area select, the task select and the cutting-height number are configuration entities, so their generic actions (press button, select option, set value) no longer appear there or on auto-generated dashboards, and the device page lists them in its configuration card. Automations that target them by entity id keep working.

### Entities for automations

Entity ids are `<domain>.<mower serial>_<object id>`, for example `sensor.yuka_mv882223_status`. They do not change with the nickname, the HA language or a rename of the device. The main entity is `lawn_mower.<mower serial>`.

**Breaking:** ids registered before are renamed to this scheme on startup. History and statistics move to the new id, but automations, scripts and dashboards that use an old id are not updated and stop working without a warning; replace the old ids by hand. When the new id already has recorded history, Home Assistant keeps the old history under the old id and logs a warning.

| Entity | States / unit |
|--------|---------------|
| `lawn_mower.<mower>` | `mowing` / `paused` / `returning` / `docked` / `error` (HA has no idle state, so standby also shows `docked`) |
| `sensor.<mower>_status` | `mowing`, `paused`, `returning`, `standby`, `docked`, `charging`, `mapping`, `updating`, `error`, `offline`, `other` |
| `sensor.<mower>_online` | `online` / `offline` |
| `binary_sensor.<mower>_charging` | `on` while charging |
| `binary_sensor.<mower>_problem` | `on` while a fault is active or a self-check blocks the job |
| `sensor.<mower>_error_code` | fault code, `0` when none; `recent_history` lists faults and work events (`kind`) |
| `sensor.<mower>_self_check` | self-check code `10`–`45` (translated), `10` is normal |
| `sensor.<mower>_battery` | % |
| `sensor.<mower>_wifi` | `connected` / `disconnected` |
| `sensor.<mower>_wifi_signal`, `_4g_signal` | 0–4 bars |
| `sensor.<mower>_job_progress`, `_job_area`, `_job_remaining_area` | %, m²; unknown when no job is running |
| `sensor.<mower>_job_remaining_time`, `_job_elapsed_time` | duration in minutes; elapsed time is cloud only |
| `sensor.<mower>_total_mileage`, `_total_work_time`, `_battery_cycles`, `_blade_usage_time` | local only (cloud does not report them) |
| `sensor.<mower>_job_report` | end time of the latest local job report (timestamp) |
| `sensor.<mower>_local_connection` | local mode: `connecting` / `connected` / `reconnecting` / `disconnected` / `failed` |
| `device_tracker.<mower>_location` | zone (`home` / `not_home` / zone name) when the mower reports GPS |

Connection details (`device_unbound`, `live_connect_pending`, `last_rest_error`, `last_command_error`, `firmware_upgrade`) are attributes of the `lawn_mower` entity only.

## Settings and Local mode

Settings → Devices & services → Mammotion → **Configure** opens a menu. The cog to the right of the battery in the Mammotion panel opens the same menu inside the panel.

- **Connection settings**: Cloud or Local mode for the whole account. Local mode is allowed when at least one supported mower has Local Access on; otherwise the switch is blocked with the reason (no compatible mowers, no Local Access, sign-in expired, query failed — retry). Switching to Cloud lists mowers that still have Local Access on.
- **Mowers on this account** (Local Access): each mower's Local Access state and what the current mode allows. Home Assistant does not turn Local Access on or off; that is done on the account authentication page, which the dialog links to.
- **Log out**: sign out and close all mower connections. The entry stays; the panel shows a sign-in prompt. To switch accounts, log out and sign in with the other account; the previous account's mowers are then removed from Home Assistant.

In Local mode every mower with Local Access on, a supported model and a known IP gets its own connection, device and entities. A mower that cannot connect is only listed in the panel switch dialog with the reason. The switch dialog picks the mower the panel shows; it does not open or close connections. Refresh in that dialog re-reads the account: newly enabled mowers connect, and mowers whose Local Access was turned off are removed.

## Installation

1. Copy the `mammotion` folder into your Home Assistant `config/custom_components/` directory.
2. Ensure **`mammotion-cloud-sdk`** is available to Home Assistant (see below).
3. Restart Home Assistant (or reload the integration).
4. Ensure the version in `manifest.json` matches the published **`mammotion-cloud-sdk`** on PyPI (see `requirements`).

### Before the first PyPI publish / offline clone

`manifest.json` requires **`mammotion-cloud-sdk`**. Home Assistant runs `pip install` on it at first load, so the version in `requirements` must already exist on PyPI. When that release is not published yet, install it into the HA Python environment once:

```bash
# inside the HA container
python3 -m pip install --upgrade mammotion-cloud-sdk
```

For the SDK sandbox endpoints, set `MAMMOTION_CLOUD_ENV=sandbox` on the Home Assistant process. Production is the default.

## Local SDK development (optional)

To force-load the checkout under `config/Mammotion_Ha/src/robotmower_sdk` instead of the pip package, set environment variable **`MAMMOTION_SDK_USE_LOCAL_SRC=1`** for the Home Assistant process and keep the `Mammotion_Ha` tree next to `custom_components` as in this repo layout.

## Layout

- `frontend/` — panel / more-info JavaScript loaded by Home Assistant
- `www/` — demo Lovelace YAML (not a build of `frontend/`)

## Local tests

```bash
cd config/custom_components
python -m pytest mammotion/tests -q
```

Critical-path unit tests (config flow / coordinator / setup) run with lightweight Home Assistant stubs and do **not** require a full HA install. Tests that import the real HA package are skipped automatically when only stubs are present.

Use the parent `custom_components/pytest.ini` so Python's stdlib `select` module is not shadowed by this integration's `select.py` platform file.

## Configuration

1. Settings → Devices & services → Add integration  
2. Search for Mammotion  
3. Enter OAuth `client_id` and `client_secret`

## Requirements

- Home Assistant on any supported Python version (the SDK wheel is pure Python)
- **`mammotion-cloud-sdk`** (installed automatically via `manifest.json`)
