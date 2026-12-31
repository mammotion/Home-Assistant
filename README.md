# Mammotion for Home Assistant

Bring your Mammotion robot mower into Home Assistant. Sign in with your Mammotion account, control your mower from Home Assistant, and follow every job on the Mammotion panel with the live lawn map and status.

## Quick start

1. [Install Home Assistant](#install-home-assistant) — if you do not have it yet
2. [Install this integration](#installation) — add it through HACS
3. [Add the integration](#adding-the-integration) — connect your Mammotion account

## Supported models

Currently supports **LUBA 3 AWD, LUBA mini 2 AWD 1000, LUBA mini 2 AWD 1500, YUKA mini 2, YUKA mini Vision** — more models are on the way.

## Features

- **Mammotion panel** — live mower status, the lawn map, and job controls (start, pause, dock) in the sidebar.
- **Two connection modes** — connect through the Mammotion cloud or directly to the mower on your LAN; see [Connection modes](#connection-modes).
- **Status and health** — status, battery and charging, faults, self-check, and signal strength.
- **Job tracking** — job progress, area, remaining time, and usage totals.
- **Location** — the mower's GPS position on the Home Assistant map.
- **Automations** — sensors and actions for dashboards and automations; see [Automations](#automations).

## Requirements

- Home Assistant **2024.2 or newer**
- A Mammotion account with your mower paired in the Mammotion app
- **Mower firmware:** 2.3.35.201 or newer for Cloud and Local network mode. The integration currently requires the beta firmware: join the beta program at [developer.mammotion.com/beta-plan](https://developer.mammotion.com/beta-plan) and update the mower first
- **Cloud mode:** outbound internet access to reach the Mammotion cloud; the mower must be online
- **Local network mode:** the mower and Home Assistant on the same LAN, TCP port 7681 reachable, and **Local Access** enabled for the mower on the Mammotion authorization page during sign-in (see [Connection modes](#connection-modes))

## Install Home Assistant

This integration runs inside Home Assistant. If you do not have Home Assistant yet, install it first by following the official guide at [home-assistant.io/installation](https://www.home-assistant.io/installation/). Home Assistant OS is the simplest choice for a dedicated device such as Home Assistant Green or Yellow, a Raspberry Pi, or a mini PC.

## Installation

This integration is installed through HACS. If you do not have HACS yet, install it first from [hacs.xyz](https://hacs.xyz/).

1. In Home Assistant, open **HACS** → ⋮ → **Custom repositories**.
2. Paste `https://github.com/mammotion/Home-Assistant`, choose category **Integration**, and click **Add**.
3. Open the **Mammotion** repository you just added in HACS and click **Download**.
4. Restart Home Assistant.

[![Open your Home Assistant instance and open the Mammotion integration in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mammotion&repository=Home-Assistant&category=integration)

Always use the repository from step 2 — other integrations with a similar name in HACS are not ours.

Updates are installed from HACS too: open the **Mammotion** repository → **Update** (or **Redownload**) and restart Home Assistant.

Or install manually: on GitHub choose **Code → Download ZIP**, copy the `mammotion` folder into `<config>/custom_components/`, and restart Home Assistant.

## Connection modes

The connection mode applies to every mower on the account. Choose it when adding the integration, or change it later under **Configure**.

| | Cloud | Local network |
|---|---|---|
| How it connects | Through the Mammotion cloud | Directly to the mower over your LAN |
| Where it works | Anywhere Home Assistant has internet access | Home Assistant and the mower on the same LAN, TCP port 7681 reachable |
| Mower setup | The mower is online in the Mammotion app | **Local Access** is enabled for the mower on the Mammotion authorization page during sign-in |

- Local Access is not set in the Mammotion app. It is turned on for a mower on the Mammotion authorization page (`auth.mammotion.com`) that opens during sign-in when you add the integration.
- To change it later, open **Configure → Local Access**, which links to the authorization page, and sign in again.
- In **Cloud** mode, a mower that is offline does not appear until it comes online.
- In **Local network** mode, at least one supported mower must have Local Access enabled. A mower that is unreachable right now keeps retrying, and the panel can switch between the account's local mowers.
- In Local mode, if the Home Assistant LAN address changes, sign in again.

**Which to choose**

- **Cloud** — no network setup and works from anywhere the mower is online. A good fit when Home Assistant is not on the same network as the mower, or when you want the simplest setup.
- **Local network** — status and control go directly between Home Assistant and the mower over your LAN instead of through the cloud. A good fit when the mower and Home Assistant share a stable LAN and you want the fastest response.

## Adding the integration

1. Go to **Settings → Devices & services → Add integration** and search for **Mammotion**.
2. Choose **Cloud** or **Local network** mode (see [Connection modes](#connection-modes)).
3. Sign in with the same Mammotion account as the Mammotion app. On the Mammotion authorization page, enable **Local Access** for your mower when using **Local network** mode, and keep the browser tab open until it returns to Home Assistant.
4. Pick your mower.

[![Open your Home Assistant instance and start setting up the Mammotion integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=mammotion)

## Mammotion panel

Open **Mammotion** in the sidebar. The panel shows the mower's live status, the lawn map, and job controls (start, pause, dock). The cog next to the battery opens the same settings menu as **Configure** on the integration entry.

In Local mode the panel can switch between the account's local mowers.

## Automations

### Sensors

Dashboards and automations get these sensors for each mower:

- **Status** — what the mower is doing: mowing, paused, returning, standby, docked, charging, error, offline and similar states.
- **Battery and charging** — battery level in percent and whether the mower is charging.
- **Faults** — whether a fault or self-check is blocking mowing, the fault code, and the self-check code.
- **Connectivity** — Wi-Fi state, Wi-Fi signal strength, 4G signal strength, and whether the local connection is up.
- **Job** — progress in percent, job area and remaining area, elapsed and remaining time (elapsed time is cloud only).
- **Usage** — total mileage, total work time, battery cycles (not on models with a removable battery), and blade usage time (local only).
- **Location** — the mower's GPS position, shown on the Home Assistant map.

### Actions

The mower card and the panel use the standard mower control: start mowing (resumes when paused), pause, and dock.

For automations, the integration provides these actions:

| Action | What it does |
|--------|--------------|
| `mammotion.start_mowing` | Start now, optionally in chosen areas |
| `mammotion.start_planned_mowing` | Start a saved task, picked from the tasks on the mower |
| `mammotion.pause_mowing` | Pause the job |
| `mammotion.resume_mowing` | Resume the job |
| `mammotion.return_to_dock` | Send the mower home |
| `mammotion.cancel_return_to_dock` | Cancel returning to the dock |
| `mammotion.end_current_job` | End the running job |
| `mammotion.select_work_areas` | Change the saved work-area selection |

#### Start mowing in chosen areas

In the automation editor, pick the mower and tick the areas; the list comes from the mower's map. In YAML, `areas` takes the same names (or an all-areas name such as `All areas`):

```yaml
action: mammotion.start_mowing
target:
  entity_id: lawn_mower.front_garden
data:
  areas:
    - Front yard
    - Zone 2
```

The areas apply to this job only; the saved selection is unchanged. Leave `areas` out to mow the saved selection.

## Settings

**Settings → Devices & services → Mammotion → Configure**:

- **Connection settings** — switch the account between **Cloud** and **Local network** mode. Local mode requires at least one supported mower with Local Access enabled.
- **Mowers on this account** — show each mower's Local Access state.
- **Local Access** — show each mower's Local Access state and link to the Mammotion authorization page where it is turned on or off.
- **Log out** — sign out and close all mower connections.

## Troubleshooting

| Problem | What to check |
|---------|---------------|
| Integration does not load | Confirm Home Assistant can reach the internet, then restart Home Assistant |
| Mower shows offline in Cloud mode | The mower must be online in the Mammotion app |
| Local mode switch is blocked | Enable Local Access for a supported mower on the Mammotion authorization page (open **Configure → Local Access** for the link) and sign in again |
| Local mode cannot connect | Home Assistant and the mower are on the same LAN and port 7681 is reachable |
| Sign-in expired | Sign in again from the repair notification or the integration entry |
| Automations stopped after an update | Entity ids changed; update the entity ids in the automation |

## License

Released under the MIT License.

Mammotion is a trademark of its owner. This project is not affiliated with or
endorsed by Home Assistant or the Open Home Foundation.
