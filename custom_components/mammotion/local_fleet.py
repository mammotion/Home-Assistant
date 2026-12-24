"""Local mode with several mowers: which mowers connect, and keeping that set current.

Local mode is an account setting. Every mower on the account that can be reached
locally gets its own session, device and entities; a mower that cannot is only listed
in the panel with the reason. The panel's device switch picks the mower shown, it no
longer opens or closes connections.
"""
from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .cloud_work_reports import (
    load_local_work_report_baseline,
    reset_local_work_report_baseline,
)
from .const import (
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    DOMAIN,
    LEGACY_DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

# Placeholder name some old manual setups stored; the mower cannot sign in with it.
_UNUSABLE_DEVICE_NAME = "mammotion device"

# Why a listed mower has no connection in Local mode (panel list reason keys).
REASON_UNBOUND = "device_unbound"
REASON_HA_DISABLED = "ha_disabled"
REASON_UNSUPPORTED = "local_unsupported"
REASON_FIRMWARE_UNSUPPORTED = "local_firmware_unsupported"
REASON_SUPPORT_UNKNOWN = "local_support_unknown"
REASON_LOCAL_ACCESS_OFF = "local_access_disabled"
REASON_NO_HOST = "ip_missing"


def local_unavailable_reason(row: Mapping[str, Any]) -> str | None:
    """Reason this panel row cannot connect in Local mode, or None when it can."""
    if row.get("device_unbound"):
        return REASON_UNBOUND
    # Disabled in Home Assistant: the cloud switch list hides it, and a local session
    # left running would show it as connected there.
    if row.get("ha_disabled"):
        return REASON_HA_DISABLED
    support = str(row.get("model_support") or "unknown")
    if support == "no":
        return REASON_UNSUPPORTED
    if support != "yes":
        return REASON_SUPPORT_UNKNOWN
    # The product is supported but the cloud says the firmware lacks Local Access.
    # Keep this distinct from a product-unsupported model so the panel can name the
    # firmware (DCM-4838).
    if row.get("local_firmware_unsupported"):
        return REASON_FIRMWARE_UNSUPPORTED
    if row.get("ha_local_blocked"):
        return REASON_LOCAL_ACCESS_OFF
    name = str(row.get("device_name") or "").strip()
    if not name or name.casefold() == _UNUSABLE_DEVICE_NAME:
        return REASON_SUPPORT_UNKNOWN
    if not str(row.get("host") or "").strip():
        return REASON_NO_HOST
    return None


def connectable_local_rows(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, str]]:
    """Mowers that get a local session: ``device_id``, ``device_name``, ``host``.

    Local Access on does not mean the mower is reachable now. Those mowers still get
    a session, which keeps retrying in the background until the mower answers.
    """
    result: list[dict[str, str]] = []
    for row in rows:
        if local_unavailable_reason(row) is not None:
            continue
        result.append(
            {
                "device_id": str(row["device_id"]),
                "device_name": str(row["device_name"]).strip(),
                "host": str(row["host"]).strip(),
            }
        )
    return result


def switcher_visible_rows(rows: Iterable[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Rows the panel's device switch dialog actually lists.

    Mirrors the panel filter (mammotion-panel.js): unsupported models, firmware without
    Local Access, and mowers disabled in Home Assistant are hidden from the list. A row
    still visible there keeps its HA device and entities even when it cannot connect
    (for example Local Access is off): turning Local Access off only makes the mower
    unreachable in the panel. When the query leaves no visible row the panel shows the
    empty state.
    """
    visible: list[Mapping[str, Any]] = []
    for row in rows:
        if row.get("ha_disabled"):
            continue
        if str(row.get("model_support") or "") == "no":
            continue
        if row.get("local_firmware_unsupported"):
            continue
        visible.append(row)
    return visible


def focus_update(
    entry: ConfigEntry, targets: list[dict[str, str]]
) -> dict[str, Any] | None:
    """New entry data when the mower shown first is no longer connectable.

    ``local_device_id`` now only says which mower the panel opens on. When that mower
    dropped out (Local Access off, unbound), point it at the first connectable mower.
    """
    if not targets:
        return None
    current = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
    if any(item["device_id"] == current for item in targets):
        return None
    first = targets[0]
    return {
        **entry.data,
        CONF_LOCAL_DEVICE_ID: first["device_id"],
        CONF_LOCAL_DEVICE_NAME: first["device_name"],
        CONF_LOCAL_DEVICE_HOST: first["host"],
    }


async def async_reconcile_local_devices(
    hass: HomeAssistant,
    entry: ConfigEntry,
    rows: list[Mapping[str, Any]],
    *,
    allow_remove: bool,
) -> None:
    """Connect mowers that became connectable and drop the ones that no longer are.

    Called after the panel refresh re-read the account. Mowers whose state did not
    change keep their session. ``allow_remove`` is False when the Local Access query
    failed: an unknown answer must not disconnect mowers.
    """
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not isinstance(entry_data, dict):
        return
    sdk = entry_data.get("sdk")
    coordinator = entry_data.get("coordinator")
    if sdk is None or coordinator is None or not coordinator.is_local:
        return

    from .runtime_local import async_start_local_websockets_safe

    targets = connectable_local_rows(rows)
    wanted = {item["device_id"]: item for item in targets}
    # A mower still shown in the switch dialog keeps its HA device and entities even
    # when it cannot connect now (Local Access off, unknown model support, ...). Only
    # mowers the switch dialog would not list at all are cleaned up.
    visible_ids = {
        str(row.get("device_id") or "")
        for row in switcher_visible_rows(rows)
        if row.get("device_id")
    }
    # A mower disabled in Home Assistant keeps its device entry (and so its disabled
    # state) but loses its session. remove_device would delete the registry entry.
    disabled_ids = {
        str(row.get("device_id") or "")
        for row in rows
        if isinstance(row, Mapping) and row.get("ha_disabled")
    }

    if allow_remove:
        for device_id in [
            device_id
            for device_id in coordinator.devices
            if device_id not in wanted and device_id not in visible_ids
        ]:
            _LOGGER.info("Local mower %s is no longer listed in the switch dialog; closing its session", device_id)
            await _stop_local_device(sdk, device_id)
            # Disabled in Home Assistant: keep the device and entity entries (and so the
            # disabled state and the saved task choice), drop only the runtime session.
            # Both come back when the user enables it again.
            disabled = device_id in disabled_ids
            coordinator.remove_device(
                device_id,
                delete_ha_device=not disabled,
                drop_entities=not disabled,
            )

    start_ids: list[str] = []
    for device_id, item in wanted.items():
        existing = coordinator.devices.get(device_id)
        if existing is not None:
            if str(getattr(existing, "local_host", "") or "") == item["host"]:
                # The mower pushed enable=0 and the SDK held the session. Once the fresh
                # account answer says Local Access is on again, restart it: a held
                # session never reconnects on its own.
                if (
                    allow_remove
                    and has_local_client(sdk, device_id)
                    and sdk.local_session_held(device_id=device_id)
                ):
                    _LOGGER.info(
                        "Local mower %s Local Access is back on; restarting its session",
                        device_id,
                    )
                    await _stop_local_device(sdk, device_id)
                    start_ids.append(device_id)
                continue
            # The mower moved to another address: reconnect only this mower.
            _LOGGER.info("Local mower %s host changed; reconnecting it", device_id)
            await _stop_local_device(sdk, device_id)
            existing.local_host = item["host"]
            start_ids.append(device_id)
            continue
        _LOGGER.info("Local mower %s became connectable; adding it", device_id)
        device_info = sdk.register_local_device(device_id, item["device_name"], item["host"])
        await coordinator.async_add_discovered_device(device_info)
        await coordinator._oauth_update_device_plans(device_id)
        # remove_device dropped the old device store, so the job report list is empty
        # again. Reload the baseline like the setup and panel-switch paths, otherwise
        # the panel card is empty while the history file on disk still has reports.
        reset_local_work_report_baseline([device_id])
        entry.async_create_background_task(
            hass,
            load_local_work_report_baseline(hass, sdk, coordinator, [device_id]),
            f"{DOMAIN}_{entry.entry_id}_local_work_reports_{device_id}",
        )
        start_ids.append(device_id)

    if start_ids:
        await async_start_local_websockets_safe(
            hass, sdk, coordinator, context="refresh", device_ids=start_ids
        )

    if (data := focus_update(entry, targets)) is not None:
        hass.config_entries.async_update_entry(entry, data=data)


def remove_unconnected_devices(
    hass: HomeAssistant,
    entry: ConfigEntry,
    keep_ids: set[str],
    *,
    account_ids: set[str] | None = None,
) -> int:
    """Remove this entry's mower devices that get no local session. Returns the count.

    Local mode setup only adds connectable mowers, but devices created in Cloud mode
    stay in the registry with their entities. Removing them makes Local mode show what
    it really has; switching back to Cloud mode creates them again.
    """
    registry = dr.async_get(hass)
    removed = 0
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        mower_ids = {
            value for domain, value in device.identifiers if domain in (DOMAIN, LEGACY_DOMAIN)
        }
        # Not a mower device of ours, or a mower that keeps its session: leave it.
        if not mower_ids or mower_ids & keep_ids:
            continue
        # Disabled in Home Assistant but still on the account: the user hid it, they did
        # not remove it. One that is disabled *and* no longer bound was unbound in the
        # app, so it is cleaned up like any other dead device. Without an account list
        # (the caller has none) a disabled device is kept.
        if device.disabled_by and (account_ids is None or mower_ids & account_ids):
            continue
        _LOGGER.info("Local mode: removing mower device %s, it has no local connection", device.id)
        registry.async_remove_device(device.id)
        removed += 1
    return removed


def has_local_client(sdk: Any, device_id: str) -> bool:
    """Whether the SDK holds a local client, running or stopped, for this mower itself.

    While only one mower has a client, every SDK call that takes a ``device_id`` falls back
    to that client, so it reports on (and commands) the connected mower instead of this one.
    The SDK has no public query for this. Without the attribute its own answer is used.
    """
    clients = getattr(sdk, "_local_clients", None)
    return clients is None or device_id in clients


def has_local_session(sdk: Any, device_id: str) -> bool:
    """Whether this mower has a running local session of its own."""
    return has_local_client(sdk, device_id) and sdk.local_api_running(device_id=device_id)


async def _stop_local_device(sdk: Any, device_id: str) -> None:
    """Close one mower's session; other mowers stay connected."""
    stop = getattr(sdk, "stop_local_device", None)
    if callable(stop):
        await stop(device_id)
        return
    # Older SDK without per-mower stop: leave the session; it ends on the next reload.
    _LOGGER.debug("SDK has no stop_local_device; %s keeps its session", device_id)
