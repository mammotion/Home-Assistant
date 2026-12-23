"""Data update coordinator for Mammotion SDK integration (Open API / OAuth + SSE).

Merge live SSE pushes with periodic REST refreshes, and keep the HA state store for each device.
"""
from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable, Mapping
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from robotmower_sdk import (
    MAP_FILE_KINDS,
    MammotionSDK,
    DeviceInfo,
    extract_task_report_archive,
    extract_work_task_archive,
    report_stem,
    work_data_from_extracted_dir,
    work_tasks_from_extracted_dir,
)
from robotmower_sdk.transport.local.downloads import (
    WORK_TASK_SNAPSHOT_DIR,
    WORK_TASK_SNAPSHOT_JSON,
    prune_download_dir,
    work_report_history_keep_names,
)
from robotmower_sdk.transport.local.work_task import write_schedule_snapshot
from robotmower_sdk.core.exceptions import (
    AuthenticationError,
    DeviceNotBoundError,
    DiscoveryError,
)
from robotmower_sdk.state import (
    device_info_to_sdk_state,
    real_position_to_sdk_state,
    rest_detail_to_sdk_state,
)

from .const import (
    CONNECTION_MODE_LOCAL,
    DEVICE_DETAILS_REFRESH_HOURS,
    DOMAIN,
    ha_device_identifiers,
    SSE_NOTIFY_DEBOUNCE_SECONDS,
    SUBSCRIBE_SYNC_DELAY_SECONDS,
    connection_mode_from_data,
)
from .data_paths import (
    errors_dir,
    events_dir,
    is_managed_device_dir,
    task_reports_dir,
    work_tasks_dir,
)
from .error_cache import load_error_records, restore_error_records
from .report_http import task_report_view_url
from .event_cache import event_code_path, load_event_records, restore_event_records
from .push_bridge import (
    _online_sse_is_fresh,
    empty_device_store,
    merge_oauth_plans,
    merge_sdk_state,
    online_from_rest_value,
)
from .reauth import async_request_reauth
from .task_selection import (
    get_persisted_selected_task,
    persist_selected_task,
    reconcile_oauth_selected_task,
)
from .utils import (
    discovery_error_is_device_offline,
    is_meaningful_nickname,
    is_transient_network_error,
    safe_call,
    safe_int,
)

_LOGGER = logging.getLogger(__name__)

PLANS_REFRESH_INTERVAL = timedelta(hours=24)
DETAILS_REFRESH_INTERVAL = timedelta(hours=DEVICE_DETAILS_REFRESH_HOURS)
SSE_NOTIFY_DEBOUNCE = timedelta(seconds=SSE_NOTIFY_DEBOUNCE_SECONDS)
SSE_DISCONNECT_REFRESH_INTERVAL = timedelta(minutes=5)


def _store_state_from_device_info(device: DeviceInfo) -> dict[str, Any]:
    """Identity from the account list or a bind notification.

    The list ``icon`` is a different picture from the detail product image.
    Leave it out so the panel does not draw it before ``GET /v1/mower/{id}``.
    """
    state = dict(device_info_to_sdk_state(device))
    state.pop("icon", None)
    return state


# Local mode still uses Open API for static identity; live status stays on WS.
_LOCAL_REST_STATIC_KEYS = frozenset(
    {
        "firmwareVersion",
        "model",
        "icon",
        "nickName",
        "serialNumber",
        "deviceName",
    }
)

# Network identity from the detail response. The LAN push only reports
# used_net / wifi_rssi / wifi_available (and the same for 4G), so the detail is
# the only source for the popover's SSID and IP rows. Signal strength and the
# in-use network stay on the live WS push, which is why rssi/signal grid are
# still filtered out.
_LOCAL_REST_NETWORK_KEYS = frozenset(
    {
        "wifiSsid",
        "wifiIp",
        "fourGIp",
    }
)

# Fields local mode merges from a REST detail (static identity + network identity).
_LOCAL_REST_MERGE_KEYS = _LOCAL_REST_STATIC_KEYS | _LOCAL_REST_NETWORK_KEYS

NewDeviceListener = Callable[[str], None]
RemoveDeviceListener = Callable[[str], None]
OnlineDeviceListener = Callable[[str], None]


CloudWorkReportLoader = Callable[[str], Awaitable[None]]
CloudWorkReportForget = Callable[[str], None]


class MammotionDataUpdateCoordinator(DataUpdateCoordinator):
    """Device-state coordinator: SSE is primary, REST is secondary."""

    def __init__(
        self,
        hass: HomeAssistant,
        sdk: MammotionSDK,
        devices: list[DeviceInfo],
        update_interval: timedelta | None,
        config_entry: ConfigEntry,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="Mammotion SDK",
            config_entry=config_entry,
            update_interval=update_interval,
        )
        self.sdk = sdk
        self.devices = {device.device_id: device for device in devices}
        self.device_name_to_id: dict[str, str] = {}
        self.device_data: dict[str, dict[str, Any]] = {}
        self.live_connected = False
        self.live_connect_pending = True
        self._property_subscription_started = False
        self._rest_errors: dict[str, str] = {}
        self._command_errors: dict[str, str] = {}
        # Device ids whose latest per-device Open API call returned 50501.
        self._unbound_device_ids: set[str] = set()
        self._local_bind_lock = asyncio.Lock()
        # One panel-triggered cloud status refresh at a time; each run fans out to the device list, details and plans.
        self._cloud_status_refresh_lock = asyncio.Lock()
        self.local_connect_in_progress = False
        # Mowers whose local start failed and is being tried again in the background.
        self.local_start_retries: set[str] = set()
        self._details_refreshed_at: dict[str, datetime] = {}
        # Cloud details have finished (success or failure). Only then may the panel use the local mower image.
        self._device_icon_checked: set[str] = set()
        # Device registration and a coordinator refresh arrive together in one switch. Write the timestamp only after the request finishes.
        self._details_inflight: dict[str, asyncio.Future] = {}
        # A schedule push, a mower switch and the panel refresh can request the same list at once.
        self._plans_inflight: dict[str, asyncio.Future] = {}
        # Model, firmware, and nickname. Switching mowers clears device_data; this copy stays, and is requested again only on refresh.
        self._device_profiles: dict[str, dict[str, Any]] = {}
        # Wi-Fi / 4G snapshot for the popup, filled by details (rest_detail_to_sdk_state) and local pushes.
        # Without keeping this copy, the popup is empty after switching back.
        self._network_snapshots: dict[str, dict[str, Any]] = {}
        self._plans_refreshed_at: dict[str, datetime] = {}
        # Work-plan page. Switching mowers clears device_data; keeping this copy skips GET /v1/mower/{id}/plan on the way back.
        # Request again only when a mower push differs from the cache, or the user refreshes the device.
        self._plan_snapshots: dict[str, list[Any]] = {}
        self._plans_loaded: set[str] = set()
        self._new_device_listeners: list[NewDeviceListener] = []
        self._remove_device_listeners: list[RemoveDeviceListener] = []
        # Cloud mode creates entities only for online mowers, so an online flip is what
        # registers a mower that was offline when the integration was set up.
        self._online_device_listeners: list[OnlineDeviceListener] = []
        # Device ids already announced as online. Entities are never removed when a mower
        # goes offline again, so a mower is announced once per setup.
        self._online_announced: set[str] = set()
        # Coalesced renewal after entities appear, so a batch of online mowers subscribes once.
        self._subscription_sync_task: asyncio.Task[None] | None = None
        self._cloud_work_report_loader: CloudWorkReportLoader | None = None
        self._cloud_work_report_forget: CloudWorkReportForget | None = None
        self._cloud_work_report_ensure: CloudWorkReportLoader | None = None
        self._pending_cloud_report_focus: str | None = None
        self._cloud_focus_inflight: set[str] = set()
        self._sse_notify_unsub: dict[str, Callable[[], None]] = {}
        self._last_notify_device_id: str | None = None
        self._last_sse_disconnect_refresh_at: datetime | None = None
        # A flapping stream reconnects every few seconds. The disconnect path was
        # throttled but the reconnect path was not, so each cycle ran a full refresh.
        self._last_sse_reconnect_refresh_at: datetime | None = None
        self._connection_mode = connection_mode_from_data(
            config_entry.data if config_entry is not None else None
        )
        # Luba knife height is valid only for the current panel session. After leaving the panel, the last choice is not reused.
        self.panel_knife_height: dict[str, int] = {}

        self.bind_device_names()
        for device_id in self.devices:
            device = self.devices[device_id]
            store = empty_device_store(device.device_id, getattr(device, "nickname", None))
            merge_sdk_state(store, _store_state_from_device_info(device))
            self._apply_persisted_task_selection(device_id, store)
            self.device_data[device_id] = store
        # Write the add-list status into the store. Fill only empty fields so later live status is not overwritten by the old list.
        self._apply_stored_cloud_device_status()

    @property
    def is_local(self) -> bool:
        return self._connection_mode == CONNECTION_MODE_LOCAL

    def _apply_persisted_task_selection(
        self, device_id: str, store: dict[str, Any]
    ) -> None:
        """Restore a saved OAuth task selection when the device store is created."""
        persisted = get_persisted_selected_task(self.config_entry, device_id)
        if persisted:
            store["oauth_selected_task"] = persisted

    @callback
    def persist_oauth_selected_task(self, device_id: str, task_name: str | None) -> None:
        """Write the selected OAuth task to config entry options."""
        persist_selected_task(self.hass, self.config_entry, device_id, task_name)

    def rest_error_for_device(self, device_id: str) -> str | None:
        """Last REST refresh error for a device (exposed via entity attributes)."""
        return self._rest_errors.get(device_id)

    def _record_rest_error(self, device_id: str, err: Exception) -> None:
        self._rest_errors[device_id] = str(err)

    def _clear_rest_error(self, device_id: str) -> None:
        self._rest_errors.pop(device_id, None)
        self._command_errors.pop(device_id, None)

    def command_error_for_device(self, device_id: str) -> str | None:
        """Last control-command error for a device (exposed via entity attributes)."""
        return self._command_errors.get(device_id)

    @callback
    def mark_live_connected(self) -> None:
        """Mark the live stream (SSE or local WS) as established."""
        was_connected = self.live_connected
        self.live_connected = True
        self.live_connect_pending = False
        # Every push calls this. Notifying unconditionally cancelled the per-device
        # debounce (async_notify_entities clears _sse_notify_unsub) and refreshed
        # every entity on the coordinator for each push. Only the transition back
        # to live needs the immediate availability refresh; later pushes notify
        # through async_schedule_sse_notify(device_id).
        if not was_connected:
            self.async_notify_entities()

    @callback
    def mark_live_connect_pending(self) -> None:
        """Mark setup as degraded while waiting for the first live connection."""
        self.live_connected = False
        self.live_connect_pending = True
        for store in self.device_data.values():
            if store.get("online_sse") is not None:
                store["online_sse"] = None
                store["online_sse_updated_at"] = None
                store["online"] = None

    def live_connect_pending_for(self, device_id: str) -> bool:
        """Whether this mower's live link is still being set up or restored.

        Local mode keeps one session per mower, so one mower reconnecting must not
        mark the others as pending. Cloud mode has one SSE stream for the account.
        """
        if self.is_local:
            store = self.get_device_store(device_id) or {}
            return store.get("local_connection_status") in ("connecting", "reconnecting")
        return self.live_connect_pending

    @callback
    def mark_local_reconnecting(self) -> None:
        """Mark only the local transport as reconnecting, not the mower offline."""
        self.live_connected = False
        self.live_connect_pending = True
        self.async_notify_entities()

    def is_device_unbound(self, device_id: str) -> bool:
        """Whether this mower was removed from the account and must not be controlled."""
        return str(device_id) in self._unbound_device_ids

    def _lookup_bind_device_id(self, name: str) -> str | None:
        if name in self.device_name_to_id:
            return self.device_name_to_id[name]
        folded = name.casefold()
        for key, mapped_id in self.device_name_to_id.items():
            if str(key).casefold() == folded:
                return mapped_id
        return None

    def _resolve_bind_device_id(
        self, device_id: str | None, device_name: str | None
    ) -> str | None:
        """Map an Open API device id or ticket deviceName onto a registered mower."""
        raw_id = str(device_id or "").strip()
        if raw_id and raw_id in self.devices:
            return raw_id
        name = str(device_name or "").strip()
        if name:
            mapped = self._lookup_bind_device_id(name)
            if mapped and mapped in self.devices:
                return mapped
        # A name that matches no registered device must not fall through to the current mower, or another mower's ticket would lock the one in use.
        return None

    def _mark_panel_switch_unbound(self, device_id: str, unbound: bool) -> None:
        """Switch dialog reads a setup cache, so a later unbind has to be written there."""
        from .panel_local_devices import mark_panel_bound_device_unbound

        mark_panel_bound_device_unbound(
            self.hass, self.config_entry, device_id, unbound
        )

    def note_device_not_bound(
        self, device_id: str | None, device_name: str | None = None
    ) -> None:
        """Record unbind and schedule the local WebSocket stop off the listen task."""
        resolved = self._resolve_bind_device_id(device_id, device_name)
        if not resolved or resolved in self._unbound_device_ids:
            return
        self._unbound_device_ids.add(resolved)
        self._mark_panel_switch_unbound(resolved, True)
        self.async_notify_entities(resolved)
        if not self.is_local:
            return
        # Awaited stop() cancels the websocket task. Calling it from that task deadlocks.
        self.hass.async_create_task(self._stop_local_after_unbind(resolved))

    async def _stop_local_after_unbind(self, device_id: str) -> None:
        # Serialize with a rebind start so a late stop cannot close the new socket.
        async with self._local_bind_lock:
            if device_id not in self._unbound_device_ids:
                return
            from .local_fleet import _stop_local_device

            try:
                await _stop_local_device(self.sdk, device_id)
            except Exception:
                _LOGGER.warning(
                    "Failed to stop local API after unbind for %s",
                    device_id,
                    exc_info=True,
                )

    def note_device_bound(
        self, device_id: str | None, device_name: str | None = None
    ) -> None:
        """Clear the lock after a later successful call for the same mower."""
        resolved = self._resolve_bind_device_id(device_id, device_name)
        raw_id = str(device_id or "").strip()
        # Local mode only registers the selected mower. After a switch, a rebound
        # of the previous one is still in the switch list and must become selectable.
        if not resolved and raw_id and raw_id in self._unbound_device_ids:
            resolved = raw_id
        if not resolved or resolved not in self._unbound_device_ids:
            return
        self._unbound_device_ids.discard(resolved)
        self._mark_panel_switch_unbound(resolved, False)
        if resolved in self.devices:
            self.async_notify_entities(resolved)
        if (
            not self.is_local
            or self.local_connect_in_progress
            or resolved not in self.devices
        ):
            return
        self.hass.async_create_task(self._restart_local_after_rebind(resolved))

    async def _restart_local_after_rebind(self, device_id: str) -> None:
        if self.local_connect_in_progress:
            return
        from .runtime_local import async_start_local_websockets_safe

        async with self._local_bind_lock:
            if (
                device_id in self._unbound_device_ids
                or self.local_connect_in_progress
            ):
                return
            await async_start_local_websockets_safe(
                self.hass, self.sdk, self, context="rebind", device_ids=[device_id]
            )

    @callback
    def mark_device_offline(self, device_id: str) -> None:
        """A command response said this mower is offline. Show that until the next status push."""
        store = self.get_device_store(device_id)
        if store is None:
            return
        changed = False
        if store.get("main_status") != "offline":
            store["main_status"] = "offline"
            changed = True
        if store.get("online") is not False:
            store["online"] = False
            changed = True
        if store.get("online_rest") is not False:
            store["online_rest"] = False
            changed = True
        if store.get("online_sse") is not False:
            store["online_sse"] = False
            changed = True
        # Keep a fresh SSE stamp so an older REST online=1 does not flip the mower back.
        store["online_sse_updated_at"] = time.monotonic()
        if changed:
            _LOGGER.info("Device %s marked offline after a command rejection", device_id)
            self.async_notify_entities(device_id)

    @callback
    def record_command_error(self, device_id: str, message: str) -> None:
        self._command_errors[device_id] = message
        self.async_notify_entities(device_id)

    @callback
    def clear_command_error(self, device_id: str) -> None:
        if self._command_errors.pop(device_id, None) is not None:
            self.async_notify_entities(device_id)

    async def _renew_subscription_after_change(self, reason: str) -> None:
        if self.is_local:
            return
        try:
            await self.sdk.renew_property_subscription(reason=reason)
        except AuthenticationError:
            await async_request_reauth(
                self.hass,
                self.config_entry,
                reason="property_subscription_renew_auth",
            )
        except Exception:
            _LOGGER.debug("Property subscription renew failed (%s)", reason, exc_info=True)

    def bind_device_names(self) -> None:
        """Refresh deviceName / nickname → device_id lookup for this config entry."""
        self.device_name_to_id.clear()
        for device_id, device in self.devices.items():
            name = getattr(device, "device_name", None) or device_id
            existing = self.device_name_to_id.get(name)
            if existing is not None and existing != device_id:
                _LOGGER.warning(
                    "Duplicate device name %r for device %s (already mapped to %s); "
                    "deviceName-only SSE routing disabled for this name",
                    name,
                    device_id,
                    existing,
                )
                self.device_name_to_id.pop(name, None)
            else:
                self.device_name_to_id[name] = device_id
            self.device_name_to_id[device_id] = device_id
            nickname = getattr(device, "nickname", None)
            if not is_meaningful_nickname(nickname):
                continue
            existing = self.device_name_to_id.get(nickname)
            if existing is not None and existing != device_id:
                _LOGGER.warning(
                    "Duplicate nickname %r for device %s (already mapped to %s)",
                    nickname,
                    device_id,
                    existing,
                )
                self.device_name_to_id.pop(nickname, None)
                continue
            self.device_name_to_id[nickname] = device_id

    def ensure_device_store(self, device_id: str) -> dict[str, Any]:
        """Return the mutable device_data store, creating one if the device is registered."""
        store = self.device_data.get(device_id)
        if isinstance(store, dict):
            return store
        if device_id not in self.devices:
            raise KeyError(f"Cannot create store for unregistered device {device_id}")
        device = self.devices[device_id]
        store = empty_device_store(device_id, getattr(device, "nickname", None))
        self._apply_persisted_task_selection(device_id, store)
        self.device_data[device_id] = store
        return store

    def apply_cloud_work_report(
        self,
        device_id: str,
        *,
        status: str,
        summary: dict[str, Any] | None = None,
        report: dict[str, Any] | None = None,
        reports: list[dict[str, Any]] | None = None,
        task_report: dict[str, Any] | None = None,
    ) -> None:
        """Store cloud job-report fields shown on the lawn mower entity."""
        if device_id not in self.devices and device_id not in self.device_data:
            return
        store = self.ensure_device_store(device_id)
        store["work_report_summary_status"] = status
        if summary is not None:
            store["work_report_summary"] = summary
        if reports is not None:
            stored = [item for item in reports if isinstance(item, dict)]
            store["cloud_work_reports"] = stored
            store["cloud_work_report"] = stored[0] if stored else None
        elif report is not None:
            store["cloud_work_report"] = report
        if task_report is not None:
            self.record_task_report(device_id, task_report)
        self.async_notify_entities(device_id)

    def mark_cloud_job_ending(self, device_id: str) -> None:
        """The user stopped a cloud job; the report is not ready until the mower confirms."""
        if self.is_local or device_id not in self.devices:
            return
        store = self.ensure_device_store(device_id)
        store["_work_report_end_requested"] = True
        store["work_report_summary_status"] = "ending"
        self.async_notify_entities(device_id)

    def mark_cloud_job_resumed(self, device_id: str) -> None:
        """A start or resume cancelled an in-progress cloud job ending."""
        if self.is_local or device_id not in self.devices:
            return
        store = self.ensure_device_store(device_id)
        store.pop("_work_report_end_requested", None)
        if store.get("work_report_summary_status") in {"ending", "end_unconfirmed"}:
            store["work_report_summary_status"] = ""
            self.async_notify_entities(device_id)

    def record_task_report(self, device_id: str, report: dict[str, Any]) -> None:
        """Keep the latest local job-report downloads for HA entities / panel."""
        store = self.ensure_device_store(device_id)
        payload = dict(report)
        resource_id = str(payload.get("resource_id") or "")
        if resource_id and not payload.get("view_url"):
            payload["view_url"] = task_report_view_url(device_id, resource_id)
        reports = list(store.get("task_reports") or [])
        reports = [
            item
            for item in reports
            if item.get("resource_id") != payload.get("resource_id")
        ]
        reports.insert(0, payload)
        store["task_reports"] = reports[:3]

    async def async_load_task_reports(self, device_id: str, report_dir: Path) -> None:
        """Fill ``task_reports`` from the saved archives."""
        reports = await self.hass.async_add_executor_job(
            self._read_task_reports, device_id, report_dir
        )
        if reports and device_id in self.devices:
            self.ensure_device_store(device_id)["task_reports"] = reports

    def _read_task_reports(self, device_id: str, report_dir: Path) -> list[dict[str, Any]]:
        """Extract the newest saved archive. Runs in the executor; touches only the disk."""
        # Security: this extracts into and prunes report_dir. Only act on
        # mammotion_data/task_reports/<device>, never on a path built from a bad id.
        if not is_managed_device_dir(report_dir, task_reports_dir(self.hass)):
            _LOGGER.warning("Skipping job reports outside mammotion_data: %s", report_dir)
            return []
        if not report_dir.is_dir():
            return []
        archives = [
            path
            for path in report_dir.iterdir()
            if path.is_file()
            and path.name.endswith((".tar.zst", ".ttar.zst", ".tar", ".zst"))
        ]
        archives.sort(key=lambda path: path.stat().st_mtime, reverse=True)
        if not archives:
            return []
        reports: list[dict[str, Any]] = []
        latest = archives[0]
        resource_id = report_stem(latest)
        dest = report_dir / resource_id
        extracted: dict[str, Any] = {}
        try:
            extracted = extract_task_report_archive(latest, dest)
        except Exception:
            _LOGGER.exception("Failed to extract saved task report %s", latest)
        detail = work_data_from_extracted_dir(dest, self.hass.config.time_zone)
        if detail:
            extracted["work_data"] = detail
        reports.append(
            {
                "resource_id": resource_id,
                "path": str(latest),
                "size": latest.stat().st_size,
                **extracted,
                "view_url": task_report_view_url(device_id, resource_id),
            }
        )
        prune_download_dir(
            report_dir,
            {latest.name, resource_id, *work_report_history_keep_names(report_dir)},
        )
        return reports

    def record_work_tasks(self, device_id: str, record: dict[str, Any]) -> None:
        """Replace local scheduled jobs from a ``workTask`` download."""
        store = self.ensure_device_store(device_id)
        plans = record.get("work_tasks")
        if not isinstance(plans, list):
            _LOGGER.warning(
                "workTask download %s had no plan list",
                record.get("resource_id"),
            )
            return
        previous = store.get("oauth_scheduled_jobs")
        self._merge_plans_and_notify(device_id, store, plans)
        self._remember_plan_jobs(device_id, store)
        resource_id = record.get("resource_id")
        if resource_id:
            store["work_task_resource_id"] = str(resource_id)
        # Skip the cloud when the content matches the cache. Fetch the plan list and each detail only after a change.
        if store.get("oauth_scheduled_jobs") != previous:
            self._schedule_plan_refresh(device_id)

    def record_map_hash(self, device_id: str, kinds: dict[str, Any]) -> None:
        """Store the latest ``map_hash`` kinds (empty string = missing source)."""
        store = self.ensure_device_store(device_id)
        previous = dict(store.get("map_hash") or {})
        incoming = {str(key): str(value) for key, value in kinds.items()}
        store["map_hash"] = incoming
        # After the mower clears the source, the extracted directory in memory must drop out of zone selection, and the panel must fetch the map again.
        files = dict(store.get("map_files") or {})
        dropped = False
        for kind, digest in incoming.items():
            if str(digest or "").strip() or kind not in files:
                continue
            files.pop(kind, None)
            dropped = True
        if dropped:
            store["map_files"] = files
            store["local_map_revision"] = time.time_ns()
        if previous != incoming or dropped:
            _LOGGER.debug("Device %s map_hash updated %s", device_id, incoming)
            self.async_notify_entities(device_id)

    def record_map_upload(self, device_id: str, event: dict[str, Any]) -> None:
        """Progress or error for a HA-originated map_upload_request."""
        store = self.ensure_device_store(device_id)
        store["map_upload"] = dict(event)
        self.async_notify_entities(device_id)

    def record_map_file(self, device_id: str, record: dict[str, Any]) -> None:
        """Keep a downloaded map file ticket (backup_nav / backup_pos / …)."""
        store = self.ensure_device_store(device_id)
        files = dict(store.get("map_files") or {})
        kind = str(record.get("kind") or record.get("category") or "")
        if not kind:
            return
        files[kind] = {
            "kind": kind,
            "resource_id": record.get("resource_id"),
            "path": record.get("path"),
            "extracted_dir": record.get("extracted_dir"),
            "md5": record.get("md5"),
            "reqId": record.get("reqId"),
            "files": record.get("files"),
        }
        store["map_files"] = files
        store["local_map_revision"] = time.time_ns()
        self.async_notify_entities(device_id)

    async def async_load_maps(self, device_id: str, map_dir: Path) -> None:
        """Rebuild ``map_files`` from disk after HA restart."""
        files, removed_absent = await self.hass.async_add_executor_job(
            self._read_map_files, map_dir
        )
        if device_id not in self.devices:
            return
        store = self.ensure_device_store(device_id)
        if files:
            store["map_files"] = files
        # After dropping a stale map, bump the revision so an open panel requests /api/mammotion/map again.
        if removed_absent:
            store["local_map_revision"] = time.time_ns()

    @staticmethod
    def _read_map_files(map_dir: Path) -> tuple[dict[str, Any], bool]:
        """Map files on disk, and whether a stale map was deleted. Runs in the executor."""
        if not map_dir.is_dir():
            return {}, False
        from robotmower_sdk.transport.local.downloads import safe_rmtree
        from robotmower_sdk.transport.local.map_data import map_source_absent

        files: dict[str, Any] = {}
        removed_absent = False
        for kind in MAP_FILE_KINDS:
            folder = map_dir / kind
            # Delete only the incremental map. The cloud still uses backup_nav / texture; an empty LAN hash skips them only while reading the map.
            if kind == "nav_incremental" and map_source_absent(map_dir, kind):
                if folder.exists():
                    safe_rmtree(folder)
                    removed_absent = True
                continue
            if not folder.is_dir():
                continue
            archives = [
                path
                for path in folder.iterdir()
                if path.is_file()
            ]
            archives.sort(key=lambda path: path.stat().st_mtime, reverse=True)
            data_dir = folder / "data"
            entry: dict[str, Any] = {"kind": kind}
            if archives:
                entry["path"] = str(archives[0])
            if data_dir.is_dir():
                entry["extracted_dir"] = str(data_dir)
            if entry.get("path") or entry.get("extracted_dir"):
                files[kind] = entry
        return files, removed_absent

    async def async_load_work_tasks(self, device_id: str, task_dir: Path) -> None:
        """Load saved ``workTask`` snapshot JSON so plans survive HA restarts."""
        # This process already has a plan cache. An older package on disk must not overwrite it, or switching mowers would show the old list again.
        if device_id in self._plans_loaded:
            return
        plans = await self.hass.async_add_executor_job(self._read_work_tasks, task_dir)
        # A push or the cloud can deliver the current plans while the disk is read.
        if plans is None or device_id in self._plans_loaded or device_id not in self.devices:
            return
        store = self.ensure_device_store(device_id)
        merge_oauth_plans(store, plans)
        # Do not mark plans loaded when the disk has none, or the startup GET /plan would be skipped.
        if store.get("oauth_scheduled_jobs"):
            reconcile_oauth_selected_task(store)
            self._remember_plan_jobs(device_id, store)

    def _read_work_tasks(self, task_dir: Path) -> list[Any] | None:
        """Saved plans, or None. Runs in the executor; touches only the disk."""
        # Security: this extracts into and prunes task_dir. Only act on
        # mammotion_data/work_tasks/<device>, never on a path built from a bad id.
        if not is_managed_device_dir(task_dir, work_tasks_dir(self.hass)):
            _LOGGER.warning("Skipping work plans outside mammotion_data: %s", task_dir)
            return None
        if not task_dir.is_dir():
            return None
        plans = work_tasks_from_extracted_dir(task_dir)
        if not plans:
            archives = [
                path
                for path in task_dir.iterdir()
                if path.is_file()
                and path.name.endswith((".tar.zst", ".ttar.zst", ".tar", ".zst"))
            ]
            if archives:
                archives.sort(key=lambda path: path.stat().st_mtime, reverse=True)
                dest = task_dir / WORK_TASK_SNAPSHOT_DIR
                try:
                    extracted = extract_work_task_archive(archives[0], dest)
                    plans = extracted.get("work_tasks") or []
                except Exception:
                    _LOGGER.exception(
                        "Failed to extract saved work task %s", archives[0]
                    )
        if not isinstance(plans, list):
            return None
        keep = {WORK_TASK_SNAPSHOT_JSON, WORK_TASK_SNAPSHOT_DIR}
        for path in task_dir.iterdir():
            if path.name.startswith(WORK_TASK_SNAPSHOT_DIR):
                keep.add(path.name)
        prune_download_dir(task_dir, keep)
        return plans

    async def async_load_event_codes(self, device_id: str, path: Path) -> bool:
        """Restore recent event codes from ``mammotion_data/events/<device_id>.json``."""
        records = await self.hass.async_add_executor_job(load_event_records, path)
        if not records or device_id not in self.devices:
            return False
        store = self.ensure_device_store(device_id)
        # Memory is empty at startup. If newer events already arrived after connect, only fill codes the cache does not have yet.
        if not restore_event_records(store, records):
            return False
        _LOGGER.debug(
            "Restored %s cached event codes for %s",
            len(store.get("recent_device_events") or []),
            device_id,
        )
        return True

    async def async_restore_event_code_caches(self) -> None:
        """Restore event codes from disk after an integration reload."""
        restored = False
        for device_id in self.devices:
            try:
                path = event_code_path(events_dir(self.hass), device_id)
            except ValueError:
                continue
            if await self.async_load_event_codes(device_id, path):
                restored = True
        if restored:
            self.async_notify_entities()

    async def async_restore_error_code_caches(self) -> None:
        """Restore error histories without replacing the current active error."""
        restored = False
        for device_id in self.devices:
            try:
                path = event_code_path(errors_dir(self.hass), device_id)
            except ValueError:
                continue
            records = await self.hass.async_add_executor_job(load_error_records, path)
            if restore_error_records(self.ensure_device_store(device_id), records):
                restored = True
        if restored:
            self.async_notify_entities()

    def get_device_store(self, device_id: str) -> dict[str, Any] | None:
        """Return an existing device store without creating one."""
        store = self.device_data.get(device_id)
        return store if isinstance(store, dict) else None

    def resolve_device_id(self, device_name: str | None) -> str | None:
        """Resolve SSE deviceName to device_id using this entry's lookup table."""
        if not device_name:
            return None
        return self.device_name_to_id.get(device_name)

    def set_cloud_work_report_loader(
        self,
        loader: CloudWorkReportLoader | None,
        forget: CloudWorkReportForget | None = None,
        ensure: CloudWorkReportLoader | None = None,
    ) -> None:
        """Pull reports for the selected cloud device only after the job-report watcher is up."""
        self._cloud_work_report_loader = loader
        self._cloud_work_report_forget = None if loader is None else forget
        self._cloud_work_report_ensure = None if loader is None else ensure
        pending = self._pending_cloud_report_focus
        if pending and self._cloud_work_report_ensure is not None:
            self._pending_cloud_report_focus = None
            self.config_entry.async_create_background_task(
                self.hass,
                self._cloud_work_report_ensure(pending),
                f"{DOMAIN}_{self.config_entry.entry_id}_cloud_report_focus",
            )

    def register_new_device_listener(self, listener: NewDeviceListener) -> None:
        """Register a callback to create HA entities when SSE discovers a new device."""
        self._new_device_listeners.append(listener)

    def register_remove_device_listener(self, listener: RemoveDeviceListener) -> None:
        """Register a callback to remove HA entities when a device is deleted."""
        self._remove_device_listeners.append(listener)

    def unregister_new_device_listener(self, listener: NewDeviceListener) -> None:
        """Remove a previously registered new-device callback."""
        try:
            self._new_device_listeners.remove(listener)
        except ValueError:
            pass

    def unregister_remove_device_listener(self, listener: RemoveDeviceListener) -> None:
        """Remove a previously registered remove-device callback."""
        try:
            self._remove_device_listeners.remove(listener)
        except ValueError:
            pass

    def register_online_listener(self, listener: OnlineDeviceListener) -> None:
        """Register a callback to create entities when a mower comes online (cloud mode)."""
        self._online_device_listeners.append(listener)

    def unregister_online_listener(self, listener: OnlineDeviceListener) -> None:
        """Remove a previously registered online callback."""
        try:
            self._online_device_listeners.remove(listener)
        except ValueError:
            pass

    @callback
    def subscribed_device_ids(self) -> list[str]:
        """Devices the cloud push subscription has to cover.

        Cloud mode: only mowers the panel actually lists, i.e. the ones the platforms
        built entities for. Subscribing every account mower cost a per-device property
        subscription plus one ``material/fetch`` per mower at each startup, and an
        offline mower has no entity to update anyway. The SSE stream itself is
        account-wide, so an offline mower still reports its online flip and gets
        registered then.
        """
        device_ids = list(self.devices)
        if self.is_local or self.config_entry is None:
            return device_ids
        entry_data = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)
        registered: set[str] = set()
        if isinstance(entry_data, dict):
            for registry in entry_data.get("entity_registries") or []:
                registered |= registry.device_ids
        if registered:
            return [device_id for device_id in device_ids if device_id in registered]
        # Platforms may not have registered yet (early setup); online mowers are exactly
        # the ones that will get entities.
        online = self.online_device_ids()
        return [device_id for device_id in device_ids if device_id in online]

    @callback
    def online_device_ids(self) -> set[str]:
        """Device ids whose store says online.

        An unknown state (details fetch failed, no SSE status yet) counts as offline:
        cloud mode only creates entities for mowers it can see as online, and the switch
        dialog refresh registers them once a later answer says online.
        """
        online: set[str] = set()
        for device_id in self.devices:
            store = self.get_device_store(device_id)
            if isinstance(store, dict) and store.get("online") is True:
                online.add(device_id)
        return online

    @callback
    def note_device_online(self, device_id: str) -> None:
        """Announce a mower that just came online so the platforms create its entities.

        Called from every path that can write ``online`` into the store (REST details,
        SSE status push, panel switch-dialog refresh). Cheap on repeat calls: a mower is
        announced once, and creating entities for an existing mower is a no-op anyway.
        """
        if self.is_local or device_id in self._online_announced:
            return
        store = self.get_device_store(device_id)
        if not isinstance(store, dict) or store.get("online") is not True:
            return
        self._online_announced.add(device_id)
        for listener in self._online_device_listeners:
            listener(device_id)

    @callback
    def schedule_subscription_sync(self) -> None:
        """Extend the push subscription after entities appeared for a mower.

        One SSE burst can announce several mowers, and renewing per mower would send one
        ``post_property_subscriptions`` round each time. The task waits a moment and
        renews once with the whole set.
        """
        if (
            self.is_local
            or self.config_entry is None
            or not self._property_subscription_started
        ):
            # Before the first subscription the startup call already reads the final set.
            return
        task = self._subscription_sync_task
        if task is not None and not task.done():
            return
        self._subscription_sync_task = self.config_entry.async_create_background_task(
            self.hass,
            self._async_sync_subscription_membership(),
            f"{DOMAIN}_{self.config_entry.entry_id}_subscription_sync",
        )

    async def _async_sync_subscription_membership(self) -> None:
        try:
            await asyncio.sleep(SUBSCRIBE_SYNC_DELAY_SECONDS)
            device_ids = self.subscribed_device_ids()
            self.sdk.set_sse_device_ids(device_ids)
            # Renew even when the set did not change: the new mower's attributes are
            # missing until the server accepts it in the subscription list.
            await self._renew_subscription_after_change("device_online")
        except asyncio.CancelledError:
            raise
        except Exception:
            _LOGGER.debug("Push subscription membership sync failed", exc_info=True)

    @callback
    def remove_device(
        self,
        device_id: str,
        *,
        delete_ha_device: bool = True,
        drop_entities: bool = True,
    ) -> None:
        """Remove a device from all stores, delete HA entities, and update the device registry.

        ``delete_ha_device``/``drop_entities`` both False drop the runtime device but keep
        its Home Assistant device and entity entries, for a mower the user disabled:
        removing them would clear the disabled state and leave the mower with no entities
        to restore when it is enabled again.
        """
        if device_id not in self.devices:
            return

        if drop_entities:
            for listener in self._remove_device_listeners:
                listener(device_id)
        if self._cloud_work_report_forget is not None:
            self._cloud_work_report_forget(device_id)

        del self.devices[device_id]
        # A mower removed and bound again may announce itself online once more.
        self._online_announced.discard(device_id)

        # Device profile stays in _device_profiles. Clearing _details_refreshed_at would call GET /v1/mower/{id} again on switch-back.
        leaving = self.device_data.get(device_id)
        if isinstance(leaving, dict):
            self._remember_device_profile(device_id, leaving)
            self._remember_network_info(device_id, leaving)
            self._remember_plan_jobs(device_id, leaving)
        self.device_data.pop(device_id, None)
        # Plan cache follows _plans_loaded. Clearing the timestamp would call GET /plan again on switch-back.
        if drop_entities:
            # Cloud mode uses this to forget which mower the user switched away from.
            # A disabled mower's saved choice must survive re-enabling it.
            self.persist_oauth_selected_task(device_id, None)
        self.bind_device_names()
        self.sdk.set_sse_device_ids(self.subscribed_device_ids())
        self._rest_errors.pop(device_id, None)
        self._command_errors.pop(device_id, None)

        if delete_ha_device:
            dev_reg = dr.async_get(self.hass)
            if ha_device := dev_reg.async_get_device(
                identifiers=ha_device_identifiers(device_id)
            ):
                dev_reg.async_remove_device(ha_device.id)

        self.async_notify_entities()
        self.config_entry.async_create_background_task(
            self.hass,
            self._renew_subscription_after_change("device_removed"),
            f"{DOMAIN}_{self.config_entry.entry_id}_subscription_renew",
        )

    @callback
    def update_device_nickname(self, device_id: str, nickname: str | None) -> bool:
        """Apply an SSE nickname change to routing tables and the device registry."""
        device = self.devices.get(device_id)
        if device is None:
            return False

        device.nickname = nickname if is_meaningful_nickname(nickname) else None
        self.bind_device_names()
        self.sync_device_registry(device_id)
        self.async_notify_entities(device_id)
        return True

    @callback
    def sync_device_registry(self, device_id: str) -> None:
        from .entity import (
            compute_device_display_name,
            get_device_model,
            get_device_sw_version,
        )

        device = self.devices.get(device_id)
        if device is None:
            return

        name = compute_device_display_name(device)
        store = self.get_device_store(device_id) or {}
        sw_version = get_device_sw_version(store, device)
        if sw_version and getattr(device, "firmware_version", None) != sw_version:
            device.firmware_version = sw_version
        model = get_device_model(store, device)
        dev_reg = dr.async_get(self.hass)
        if ha_device := dev_reg.async_get_device(
            identifiers=ha_device_identifiers(device_id)
        ):
            updates: dict[str, Any] = {}
            if ha_device.name != name:
                updates["name"] = name
            if ha_device.sw_version != sw_version:
                updates["sw_version"] = sw_version
            if ha_device.model != model:
                updates["model"] = model
            if ha_device.serial_number:
                updates["serial_number"] = None
            # A cleared manufacturer shows as unknown on the device page. Always write the brand name.
            if ha_device.manufacturer != "Mammotion":
                updates["manufacturer"] = "Mammotion"
            if updates:
                dev_reg.async_update_device(ha_device.id, **updates)

    async def async_add_discovered_device(
        self, device_info: DeviceInfo, *, initial_state: dict[str, Any] | None = None
    ) -> None:
        """Add a device discovered via SSE and register entities on all platforms."""
        device_id = device_info.device_id
        if device_id in self.devices:
            if initial_state:
                # Repeated bind notifications must not replace richer identity data.
                state = dict(initial_state)
                for key in ("model", "icon", "deviceName", "nickName", "firmwareVersion"):
                    state.pop(key, None)
                self.update_merged_state(device_id, state)
                self.async_notify_entities(device_id)
            for listener in self._new_device_listeners:
                listener(device_id)
            return

        self.devices[device_id] = device_info
        self.bind_device_names()

        store = self.device_data.get(device_id)
        if not isinstance(store, dict):
            store = empty_device_store(device_id, getattr(device_info, "nickname", None))
        merge_sdk_state(store, _store_state_from_device_info(device_info))
        if initial_state:
            # Seed the notification first; the subsequent REST detail wins.
            # Notify payloads also carry the list icon. The detail response writes the product image.
            seeded = dict(initial_state)
            seeded.pop("icon", None)
            merge_sdk_state(store, seeded)
        self._apply_persisted_task_selection(device_id, store)
        self.device_data[device_id] = store
        self._apply_saved_device_profile(device_id)
        self._apply_saved_network_info(device_id)
        self._apply_saved_plans(device_id)

        self.sdk.set_sse_device_ids(self.subscribed_device_ids())

        await self._renew_subscription_after_change("new_device")

        for listener in self._new_device_listeners:
            listener(device_id)

        if device_id in self._device_profiles:
            self.sync_device_registry(device_id)

        # Cloud details, plans, and reports wait until the panel selects the mower. The current local mower is fetched now.
        # The Wi-Fi/4G popup is filled from the detail response (rest_detail_to_sdk_state → merge_network_push)
        # plus the LAN push, so no separate POST /v1/mower/network request is needed.
        fetches: list[Awaitable[Any]] = []
        if self.is_local:
            fetches.append(self._oauth_update_device_details(device_id))
        if fetches:
            results = await asyncio.gather(*fetches, return_exceptions=True)
            self._handle_gather_results(results, f"new device {device_id}")
        self.async_notify_entities()
        _LOGGER.info("New device registered in HA: %s (%s)", device_id, device_info.device_name)

    def update_merged_state(self, device_id: str, sdk_state: dict[str, Any]) -> bool:
        """Merge SDK-shaped state fragment into ``device_data`` (REST or SSE)."""
        if device_id not in self.devices:
            return False
        store = self.ensure_device_store(device_id)
        changed = merge_sdk_state(store, sdk_state)
        if changed:
            # Cloud mode: a REST/SSE answer that flips online creates the entities setup
            # could not create while the mower was offline.
            self.note_device_online(device_id)
        return changed

    @callback
    def update_local_connection_status(self, device_id: str, status: str) -> bool:
        """Update HA-owned local transport state without SDK field filtering."""
        if device_id not in self.devices:
            return False
        store = self.ensure_device_store(device_id)
        if store.get("local_connection_status") == status:
            return False
        store["local_connection_status"] = status
        # The panel reads this to stop showing "connecting" forever: a waiting link starts the
        # clock, and a mower that stays unreachable (powered off, off Wi-Fi) is shown offline
        # after a while. Any settled state clears it, so the next wait starts fresh.
        if status in ("connecting", "reconnecting"):
            store.setdefault("local_connection_since", time.time())
        else:
            store.pop("local_connection_since", None)
        self.async_notify_entities(device_id)
        return True

    @callback
    def set_local_access_disabled(self, device_id: str, disabled: bool) -> bool:
        """Record the mower's Local Access switch state pushed over the local WebSocket.

        The mower sends ``ticket_invalid`` with ``enable=0`` when this Home Assistant's
        Local Access is turned off. The cloud query snapshot only changes on a dialog
        refresh, so this flag lets the panel show "Local Access Disabled" right away.
        """
        if device_id not in self.devices:
            return False
        store = self.ensure_device_store(device_id)
        if bool(store.get("local_access_disabled")) == disabled:
            return False
        if disabled:
            store["local_access_disabled"] = True
        else:
            store.pop("local_access_disabled", None)
        self.async_notify_entities(device_id)
        return True

    @callback
    def mark_local_session_connected(self, device_id: str) -> None:
        """Mark local WSS auth success: transport up and mower reachable for control."""
        if device_id not in self.devices:
            return
        store = self.ensure_device_store(device_id)
        online_changed = store.get("online") is not True
        if online_changed:
            store["online"] = True
        # A connected session proves Local Access is on again, so drop the enable=0 mark.
        access_cleared = store.pop("local_access_disabled", None) is not None
        self.mark_live_connected()
        status_changed = self.update_local_connection_status(device_id, "connected")
        if (online_changed or access_cleared) and not status_changed:
            self.async_notify_entities(device_id)

    def _handle_gather_results(self, results: list[Any], operation: str) -> None:
        """Log failures from ``asyncio.gather`` and trigger reauth on auth errors."""
        auth_error: AuthenticationError | None = None
        for result in results:
            if isinstance(result, AuthenticationError):
                auth_error = result
            elif isinstance(result, BaseException):
                _LOGGER.warning(
                    "Failed during %s (%s)",
                    operation,
                    type(result).__name__,
                    exc_info=result,
                )
        if auth_error is not None:
            _LOGGER.error("OAuth session expired during %s", operation)
            self.config_entry.async_create_background_task(
                self.hass,
                async_request_reauth(
                    self.hass,
                    self.config_entry,
                    reason="rest_auth_error",
                ),
                f"{DOMAIN}_{self.config_entry.entry_id}_reauth",
            )

    @callback
    def _cancel_sse_notify_timers(self, device_id: str | None = None) -> None:
        if device_id is None:
            for unsub in self._sse_notify_unsub.values():
                unsub()
            self._sse_notify_unsub.clear()
            return
        if unsub := self._sse_notify_unsub.pop(device_id, None):
            unsub()

    @callback
    def async_schedule_sse_notify(self, device_id: str) -> None:
        """Debounce SSE-driven coordinator notifications per device."""
        self._cancel_sse_notify_timers(device_id)

        @callback
        def _fire(_now: datetime) -> None:
            self._sse_notify_unsub.pop(device_id, None)
            self._last_notify_device_id = device_id
            try:
                self.async_set_updated_data(self.device_data)
            finally:
                self._last_notify_device_id = None

        self._sse_notify_unsub[device_id] = async_call_later(
            self.hass, SSE_NOTIFY_DEBOUNCE, _fire
        )

    @callback
    def async_notify_entities(self, device_id: str | None = None) -> None:
        """Notify CoordinatorEntity listeners (immediate, cancels pending SSE debounce)."""
        self._cancel_sse_notify_timers(device_id)
        self._last_notify_device_id = device_id
        try:
            self.async_set_updated_data(self.device_data)
        finally:
            self._last_notify_device_id = None

    def should_handle_update(self, device_id: str) -> bool:
        """Return whether an entity for ``device_id`` should process this update."""
        return self._last_notify_device_id in (None, device_id)

    async def async_handle_sse_disconnect(self, payload: dict[str, Any]) -> None:
        """Handle pushTag=sc pushType=1 (server closes SSE, e.g. connection limit)."""
        _LOGGER.warning("SSE server disconnect signal received: %s", payload)
        self.live_connected = False
        # Device profile is not refetched on SSE disconnect. _details_refreshed_at is cleared only when the user refreshes.
        for store in self.device_data.values():
            store["online_sse"] = None
            store["online_sse_updated_at"] = None
            store["online"] = None
        self.async_notify_entities()
        now = dt_util.utcnow()
        if (
            self._last_sse_disconnect_refresh_at is not None
            and now - self._last_sse_disconnect_refresh_at
            < SSE_DISCONNECT_REFRESH_INTERVAL
        ):
            _LOGGER.debug("Skipping repeated SSE disconnect REST refresh")
            return
        self._last_sse_disconnect_refresh_at = now
        await self.async_request_refresh()

    async def async_handle_sse_reconnect(self) -> None:
        """SSE stream re-established; refresh REST state for all devices."""
        _LOGGER.debug("SSE reconnected; scheduling REST refresh")
        self.mark_live_connected()
        now = dt_util.utcnow()
        # Same window as the disconnect path. Without it an unstable stream ran a
        # full account-wide REST refresh on every reconnect attempt.
        if (
            self._last_sse_reconnect_refresh_at is not None
            and now - self._last_sse_reconnect_refresh_at
            < SSE_DISCONNECT_REFRESH_INTERVAL
        ):
            _LOGGER.debug("Skipping repeated SSE reconnect REST refresh")
            return
        self._last_sse_reconnect_refresh_at = now
        self.async_notify_entities()
        await self.async_request_refresh()

    async def async_handle_sse_push(self, device_id: str) -> None:
        """Restore availability and debounce entity refresh after live data."""
        if not self.live_connected:
            _LOGGER.debug("Live stream restored for device %s", device_id)
        self.mark_live_connected()
        self.async_schedule_sse_notify(device_id)

    def _remember_device_profile(self, device_id: str, sdk_state: dict[str, Any]) -> None:
        """Remember model, firmware, and nickname. This copy remains when a mower switch deletes device_data."""
        profile = {
            key: sdk_state[key]
            for key in _LOCAL_REST_STATIC_KEYS
            if sdk_state.get(key) is not None
        }
        if not profile:
            return
        saved = self._device_profiles.setdefault(device_id, {})
        saved.update(profile)

    def _apply_saved_device_profile(self, device_id: str) -> None:
        profile = self._device_profiles.get(device_id)
        store = self.device_data.get(device_id)
        if not profile or not isinstance(store, dict):
            return
        # Fill only empty fields. A later periodic apply must not overwrite a newer nickname with the old profile.
        for key, value in profile.items():
            if store.get(key) is None:
                store[key] = value
        # The saved profile keeps the SDK name. The panel reads the detail product image from device_icon.
        icon = profile.get("icon")
        if icon not in (None, "") and store.get("device_icon") in (None, ""):
            store["device_icon"] = icon

    def _remember_network_info(self, device_id: str, store: dict[str, Any]) -> None:
        """Remember the cloud network snapshot so the popup still has it after a mower switch deletes device_data."""
        info = store.get("network_info")
        if isinstance(info, dict) and info:
            self._network_snapshots[device_id] = info

    def _apply_saved_network_info(self, device_id: str) -> bool:
        info = self._network_snapshots.get(device_id)
        store = self.device_data.get(device_id)
        if not isinstance(info, dict) or not info or not isinstance(store, dict):
            return False
        # Leave an existing snapshot in place. A periodic refresh must not replace a just-fetched result with the old one.
        if isinstance(store.get("network_info"), dict) and store.get("network_info"):
            return False
        store["network_info"] = info
        return True

    def _copy_plan_jobs(self, jobs: list[Any]) -> list[Any]:
        copied: list[Any] = []
        for job in jobs:
            if not isinstance(job, dict):
                copied.append(job)
                continue
            item = dict(job)
            for key in ("zone_hashes", "weekdays"):
                if isinstance(item.get(key), list):
                    item[key] = list(item[key])
            copied.append(item)
        return copied

    def _remember_plan_jobs(self, device_id: str, store: dict[str, Any]) -> None:
        """Remember work plans so the plan page still has them after a mower switch deletes device_data."""
        jobs = store.get("oauth_scheduled_jobs")
        if not isinstance(jobs, list):
            return
        self._plan_snapshots[device_id] = self._copy_plan_jobs(jobs)
        if device_id not in self._plans_loaded:
            self._plans_loaded.add(device_id)
            # An empty first list changes no store value, but the task select now knows there are none.
            self.async_notify_entities(device_id)

    def plans_loaded(self, device_id: str) -> bool:
        """Whether this mower's plan list has arrived; until then an empty list means "not known yet"."""
        return device_id in self._plans_loaded

    def _apply_saved_plans(self, device_id: str) -> bool:
        if device_id not in self._plans_loaded:
            return False
        jobs = self._plan_snapshots.get(device_id)
        store = self.device_data.get(device_id)
        if not isinstance(jobs, list) or not isinstance(store, dict):
            return False
        if store.get("oauth_scheduled_jobs") == jobs:
            return False
        store["oauth_scheduled_jobs"] = self._copy_plan_jobs(jobs)
        if reconcile_oauth_selected_task(store):
            self.persist_oauth_selected_task(device_id, store.get("oauth_selected_task"))
        return True

    def _schedule_plan_refresh(self, device_id: str) -> None:
        """The mower's plans changed. Request them again in the background without blocking this push."""
        self.config_entry.async_create_background_task(
            self.hass,
            self._oauth_update_device_plans(device_id, force=True),
            f"{DOMAIN}_{self.config_entry.entry_id}_plans_{device_id}",
        )

    def cloud_device_icon_checked(self, device_id: str) -> bool:
        """Whether cloud details have a result yet. Until they do, the panel must not draw the local mower image first."""
        return (
            device_id in self._details_refreshed_at
            or device_id in self._device_icon_checked
        )

    def adopt_listed_device_details(self, device_id: str, details: Any) -> bool:
        """Merge detail JSON already loaded with the account list.

        Local setup lists every mower, including the selected one. Applying that
        payload here lets the first refresh skip a second GET for the same id.
        """
        if device_id not in self.devices:
            return False
        # The list marks an unbound mower without a second details call.
        if isinstance(details, dict) and set(details) == {"device_unbound"}:
            self.note_device_not_bound(device_id)
            self._details_refreshed_at[device_id] = dt_util.utcnow()
            return True
        if not isinstance(details, dict):
            return False
        sdk_state = rest_detail_to_sdk_state(details)
        if self.is_local:
            sdk_state = {
                key: value
                for key, value in sdk_state.items()
                if key in _LOCAL_REST_MERGE_KEYS
            }
        if not sdk_state:
            return False
        changed = self.update_merged_state(device_id, sdk_state)
        self._remember_device_profile(device_id, sdk_state)
        self._details_refreshed_at[device_id] = dt_util.utcnow()
        self._clear_rest_error(device_id)
        if changed:
            self.sync_device_registry(device_id)
        return True

    async def _oauth_update_device_details(
        self,
        device_id: str,
        captured: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        """Fetch REST profile once per process. Local mode merges static fields only.

        A later call keeps the saved profile. The refresh button drops
        ``_details_refreshed_at`` first, which is the only path that fetches again.
        """
        if device_id in self._details_refreshed_at:
            self._apply_saved_device_profile(device_id)
            _LOGGER.debug("Skip device details for %s (already loaded)", device_id)
            return
        # Claim the slot before awaiting. Both callers still see "not loaded yet" until the first request returns.
        pending = self._details_inflight.get(device_id)
        if pending is not None:
            details = await pending
            if captured is not None and isinstance(details, dict):
                captured[device_id] = details
            return
        future: asyncio.Future = asyncio.get_running_loop().create_future()
        self._details_inflight[device_id] = future
        loaded: dict[str, Any] | None = None
        now = dt_util.utcnow()
        try:
            _LOGGER.debug("Fetching initial/periodic device details for %s", device_id)
            details = await safe_call(
                self.sdk.get_device_details,
                device_id,
                quiet=True,
                operation_name=f"get device details for {device_id}",
                timeout=15.0,
                logger=_LOGGER,
            )
            if isinstance(details, dict):
                loaded = details
            if captured is not None and isinstance(details, dict):
                # The switch dialog must show this response, not a still-fresh SSE online flag.
                captured[device_id] = details
            if not isinstance(details, dict):
                self._record_rest_error(
                    device_id,
                    DiscoveryError("Device details refresh returned no data"),
                )
                _LOGGER.warning(
                    "Device details refresh for %s returned no data; keeping previous details",
                    device_id,
                )
                return
            sdk_state = rest_detail_to_sdk_state(details)
            if self.is_local:
                # Avoid overwriting live WS fields with stale REST battery/status.
                sdk_state = {
                    key: value
                    for key, value in sdk_state.items()
                    if key in _LOCAL_REST_MERGE_KEYS
                }
            if not sdk_state:
                _LOGGER.warning(
                    "Device details refresh for %s returned no mergeable fields; keeping previous details",
                    device_id,
                )
                return
            changed = self.update_merged_state(device_id, sdk_state)
            self._remember_device_profile(device_id, sdk_state)
            self._details_refreshed_at[device_id] = now
            self._clear_rest_error(device_id)
            if changed:
                self.sync_device_registry(device_id)
                self.async_notify_entities(device_id)
            _LOGGER.debug("REST device details merged for %s", device_id)
        except AuthenticationError as err:
            _LOGGER.error("OAuth session expired refreshing device details for %s: %s", device_id, err)
            await async_request_reauth(
                self.hass,
                self.config_entry,
                reason="device_details_auth",
            )
        except DiscoveryError as err:
            self._record_rest_error(device_id, err)
            _LOGGER.warning(
                "Failed to refresh device details for %s: %s",
                device_id,
                err,
            )
        except Exception as err:
            self._record_rest_error(device_id, err)
            _LOGGER.exception("Failed to refresh device details for %s", device_id)
        finally:
            self._details_inflight.pop(device_id, None)
            if not future.done():
                future.set_result(loaded)
            # Count it as checked only after the request finishes. Notify even with no image; only then does the panel load the local image.
            self._device_icon_checked.add(device_id)
            self.async_notify_entities(device_id)

    async def _oauth_update_device_real_position(self, device_id: str) -> bool:
        """Fetch the last reported map position for one cloud mower.

        Cloud mode gets live positions from SSE attribute pushes, but a mower
        that has not pushed yet has no marker on the map. This REST snapshot
        fills it on selection, refresh, and reconnect. Local mode reads the
        position from the WebSocket instead.
        """
        if self.is_local or device_id not in self.devices:
            return False
        try:
            position = await safe_call(
                self.sdk.get_real_position,
                device_id,
                operation_name=f"get real position for {device_id}",
                # The cloud may wake a sleeping mower before it answers.
                timeout=35.0,
                logger=_LOGGER,
                log_exception=False,
            )
            if not isinstance(position, dict):
                return False
            sdk_state = real_position_to_sdk_state(position)
            if not sdk_state:
                return False
            store = self.ensure_device_store(device_id)
            # A live SSE push may already be newer than this snapshot; do not
            # move the marker back to an older report.
            incoming_ts = safe_int(position.get("createTimestamp"))
            existing_ts = safe_int(store.get("location_create_timestamp"))
            if (
                incoming_ts is not None
                and existing_ts is not None
                and incoming_ts < existing_ts
            ):
                return False
            changed = self.update_merged_state(device_id, sdk_state)
            if changed:
                self.async_notify_entities(device_id)
            _LOGGER.debug("REST real position merged for %s", device_id)
            return changed
        except AuthenticationError as err:
            _LOGGER.error(
                "OAuth session expired fetching real position for %s: %s",
                device_id,
                err,
            )
            await async_request_reauth(
                self.hass,
                self.config_entry,
                reason="real_position_auth",
            )
        except Exception as err:
            if is_transient_network_error(err):
                _LOGGER.debug(
                    "Transient failure fetching real position for %s: %s",
                    device_id,
                    err,
                )
            else:
                _LOGGER.warning(
                    "Failed to fetch real position for %s: %s",
                    device_id,
                    err,
                )
        return False

    async def _oauth_update_device_plans(self, device_id: str, *, force: bool = False) -> bool:
        """Deduplicate concurrent plan fetches for one mower.

        A schedule push, a mower switch and the panel's status refresh can ask
        for the same list at the same moment. The later caller waits for the
        request already in flight instead of sending a duplicate
        ``GET /v1/mower/{id}/plan``.
        """
        pending = self._plans_inflight.get(device_id)
        if pending is not None:
            return await pending
        future: asyncio.Future = asyncio.get_running_loop().create_future()
        self._plans_inflight[device_id] = future
        try:
            result = await self._oauth_update_device_plans_locked(
                device_id, force=force
            )
            if not future.done():
                future.set_result(result)
            return result
        except BaseException:
            # CancelledError is a BaseException. Resolve the future anyway, or
            # every waiter would hang on an owner that was cancelled.
            if not future.done():
                future.set_result(False)
            raise
        finally:
            self._plans_inflight.pop(device_id, None)

    async def _oauth_update_device_plans_locked(self, device_id: str, *, force: bool = False) -> bool:
        """Fetch REST plan list for one device (OAuth).

        Cached plans are not refetched on a mower switch or the 24-hour cycle. A changed mower push and a device refresh pass force.
        """
        if not force and device_id in self._plans_loaded:
            if self._apply_saved_plans(device_id):
                self.async_notify_entities(device_id)
            _LOGGER.debug("Skip device plans for %s (cached until push or refresh)", device_id)
            return True
        try:
            _LOGGER.debug("Fetching initial/periodic scheduled jobs for %s", device_id)
            plans = await safe_call(
                self.sdk.get_device_plans,
                device_id,
                operation_name=f"get scheduled jobs for {device_id}",
                timeout=30.0,
                logger=_LOGGER,
                log_exception=False,
            )
            if not isinstance(plans, list):
                self._record_rest_error(
                    device_id,
                    DiscoveryError("Scheduled jobs refresh returned no list"),
                )
                _LOGGER.warning(
                    "Scheduled jobs refresh for %s returned no list; keeping previous jobs",
                    device_id,
                )
                return False
            store = self.ensure_device_store(device_id)
            self._merge_plans_and_notify(device_id, store, plans)
            self._remember_plan_jobs(device_id, store)
            self._plans_refreshed_at[device_id] = dt_util.utcnow()
            self._clear_rest_error(device_id)
            _LOGGER.debug(
                "Scheduled jobs refreshed for %s: %d job(s)",
                device_id,
                len(store.get("oauth_scheduled_jobs") or []),
            )
            return True
        except AuthenticationError as err:
            _LOGGER.error("OAuth session expired refreshing scheduled jobs for %s: %s", device_id, err)
            await async_request_reauth(
                self.hass,
                self.config_entry,
                reason="device_plans_auth",
            )
            raise
        except DiscoveryError as err:
            self._plans_refreshed_at[device_id] = dt_util.utcnow()
            if discovery_error_is_device_offline(err):
                _LOGGER.debug(
                    "Scheduled jobs skipped for %s (device offline)",
                    device_id,
                )
            else:
                self._record_rest_error(device_id, err)
                _LOGGER.warning(
                    "Failed to get scheduled jobs for %s: %s",
                    device_id,
                    err,
                )
            return False
        except Exception as err:
            self._plans_refreshed_at[device_id] = dt_util.utcnow()
            self._record_rest_error(device_id, err)
            _LOGGER.warning(
                "Failed to get scheduled jobs for %s: %s",
                device_id,
                err,
            )
            return False

    def _merge_plans_and_notify(
        self,
        device_id: str,
        store: dict[str, Any],
        plans: list[Any],
    ) -> None:
        """Merge plan list, reconcile task selection, and notify entities if changed."""
        plans_changed = merge_oauth_plans(store, plans)
        selection_changed = reconcile_oauth_selected_task(store)
        if selection_changed:
            self.persist_oauth_selected_task(device_id, store.get("oauth_selected_task"))
        if plans_changed or selection_changed:
            self.async_notify_entities(device_id)

    async def async_apply_pushed_schedule(
        self,
        device_id: str,
        plans: list[Any],
        payload: Any,
    ) -> None:
        """Replace the current jobs with the full plan list from the push. Skip a panel refresh when the content is unchanged."""
        store = self.ensure_device_store(device_id)
        previous = store.get("oauth_scheduled_jobs")
        self._merge_plans_and_notify(device_id, store, plans)
        self._remember_plan_jobs(device_id, store)
        current = store.get("oauth_scheduled_jobs")
        if current == previous:
            _LOGGER.debug("Schedule push for %s matches the panel", device_id)
            return
        names = [
            job.get("task_name")
            for job in current or []
            if isinstance(job, dict)
        ]
        _LOGGER.info("Schedule updated for %s: %s", device_id, names)
        path = work_tasks_dir(self.hass) / device_id / WORK_TASK_SNAPSHOT_JSON
        try:
            await self.hass.async_add_executor_job(write_schedule_snapshot, path, payload)
        except Exception:
            _LOGGER.exception("Failed to persist schedule snapshot for %s", device_id)
        # The push carries the full plan list and it is already merged above.
        # Forcing a REST re-fetch here sent one /plan request (and its detail
        # calls) per mower for every push, only to read back the same jobs.

    async def _async_refresh_due_plans(self) -> None:
        """GET /v1/mower/{id}/plan for devices whose plan cache is due."""
        if self.is_local:
            return
        device_ids = list(self.devices.keys())
        now = dt_util.utcnow()
        # A missing timestamp means this mower was never selected. Do not fetch it.
        due_device_ids = [
            did
            for did in device_ids
            if (last := self._plans_refreshed_at.get(did)) is not None
            and (now - last) >= PLANS_REFRESH_INTERVAL
        ]
        if not due_device_ids:
            return
        plan_results = await asyncio.gather(
            *[self._oauth_update_device_plans(did) for did in due_device_ids],
            return_exceptions=True,
        )
        self._handle_gather_results(plan_results, "scheduled jobs refresh")
        if any(result is not True for result in plan_results):
            _LOGGER.debug("Scheduled jobs refresh incomplete; will retry next update")

    async def async_list_account_mowers(self, *, required: bool = False) -> list[Any]:
        """``GET /v1/mowers``. Refresh calls this before the model-support query.

        ``required`` makes a failed list raise instead of reading as "no mowers": a
        refresh that returns success with an empty list looks like "nothing changed"
        (DCM-4824), while the local path already reports a failed query.
        """
        if self.is_local:
            return []
        try:
            return list(await self.sdk.discover_devices() or [])
        except Exception:
            _LOGGER.warning(
                "Cloud switch refresh could not reload the account device list",
                exc_info=True,
            )
            if required:
                raise
            return []

    async def _async_discover_missing_cloud_devices(
        self,
        discovered: list[Any] | None = None,
        support_map: Mapping[str, bool] | None = None,
    ) -> list[str]:
        """Register mowers bound after setup that the model-support result allows.

        The account list is loaded by the caller when refresh already fetched it.
        A missing support map does not drop every new mower.
        """
        added: list[str] = []
        if discovered is None:
            discovered = await self.async_list_account_mowers()
        from .config_flow import model_support_state

        for device in discovered:
            device_id = str(getattr(device, "device_id", "") or "")
            if not device_id or device_id in self.devices:
                continue
            # Unsupported models do not get entities. A missing selection-time query result must not drop every new mower.
            if support_map is not None:
                name = str(getattr(device, "device_name", "") or "")
                if model_support_state(support_map, name) != "yes":
                    continue
            try:
                await self.async_add_discovered_device(device)
            except Exception:
                # async_add_discovered_device inserts the runtime device before it
                # notifies the platforms; a listener failure would otherwise leave it
                # half-registered, and the next refresh skips it because the id is
                # already in self.devices (DCM-4824). Roll it back so a retry can
                # finish the registration.
                self.devices.pop(device_id, None)
                self.device_data.pop(device_id, None)
                self.bind_device_names()
                self.sdk.set_sse_device_ids(self.subscribed_device_ids())
                _LOGGER.warning(
                    "Cloud switch refresh could not add device %s",
                    device_id,
                    exc_info=True,
                )
                continue
            added.append(device_id)
        return added

    def _apply_stored_cloud_device_status(self) -> None:
        """Fill status saved at add time into mowers that still have none. Do not overwrite later live status."""
        if self.is_local or self.config_entry is None:
            return
        from .config_flow import stored_cloud_device_status

        saved = stored_cloud_device_status(self.config_entry.data)
        if not saved:
            return
        for device_id, row in saved.items():
            store = self.device_data.get(device_id)
            if not isinstance(store, dict):
                continue
            if store.get("main_status") in (None, "") and row.get("status"):
                store["main_status"] = row["status"]
            if store.get("online") is None and isinstance(row.get("online"), bool):
                store["online"] = row["online"]

    def apply_cloud_device_status(self, rows: dict[str, dict[str, Any]]) -> None:
        """After an older integration first receives status, entities and the switch dialog share that same copy."""
        changed = False
        for device_id, row in rows.items():
            store = self.device_data.get(str(device_id))
            if not isinstance(store, dict) or not isinstance(row, dict):
                continue
            status = row.get("status")
            if status not in (None, "") and store.get("main_status") != status:
                store["main_status"] = status
                changed = True
            online = row.get("online")
            # Same precedence as merge_sdk_state: a saved REST snapshot can be older than a live
            # SSE push. Never let it flip a fresh SSE online flag, or a mower that just went
            # offline shows up as reachable again.
            if (
                isinstance(online, bool)
                and (store.get("online_sse") is None or not _online_sse_is_fresh(store))
                and store.get("online") is not online
            ):
                store["online"] = online
                changed = True
        if changed:
            # Cloud mode: a status row that says online registers the entities setup skipped.
            for device_id in rows:
                self.note_device_online(str(device_id))
            self.async_notify_entities()

    async def async_collect_cloud_device_status(self) -> dict[str, dict[str, Any]]:
        """Read each mower's detail status with the same rule as the add list.

        Do not mark details as loaded, so a later selection still fetches network, plans, and reports. Do not query the model API.
        """
        from .config_flow import _details_are_cloud_online
        from .panel_local_devices import _device_status_from_details

        rows: dict[str, dict[str, Any]] = {}
        for device_id in list(self.devices.keys()):
            details = None
            try:
                details = await safe_call(
                    self.sdk.get_device_details,
                    device_id,
                    quiet=True,
                    operation_name=f"cloud switch status for {device_id}",
                    timeout=15.0,
                    logger=_LOGGER,
                )
            except Exception:
                _LOGGER.warning(
                    "Cloud switch status failed for %s", device_id, exc_info=True
                )
            if not isinstance(details, dict):
                details = None
            status = _device_status_from_details(details)
            rows[device_id] = {
                "status": status,
                "online": _details_are_cloud_online(details, status),
            }
        return rows

    async def async_refresh_device_status(
        self,
        discovered: list[Any] | None = None,
        support_map: Mapping[str, bool] | None = None,
    ) -> dict[str, Any]:
        """Refresh details and plans for supported mowers.

        The account list is already loaded. Only a model the support result
        marks as yes gets ``GET /v1/mower/{id}`` and the plan list. A missing
        map does not skip every mower.
        """
        from .config_flow import model_support_state

        added_device_ids = (
            []
            if self.is_local
            else await self._async_discover_missing_cloud_devices(
                discovered, support_map
            )
        )
        device_ids = list(self.devices.keys())
        # When a model result is present, unsupported mowers do not get details or plans fetched.
        refresh_ids = []
        for device_id in device_ids:
            if support_map is not None:
                device = self.devices.get(device_id)
                name = str(getattr(device, "device_name", "") or "")
                if model_support_state(support_map, name) != "yes":
                    continue
            refresh_ids.append(device_id)
        for device_id in refresh_ids:
            self._details_refreshed_at.pop(device_id, None)
            # Clear "already checked" before fetching details again. Until a cloud image exists, the panel must not draw the local image first.
            self._device_icon_checked.discard(device_id)
        captured: dict[str, dict[str, Any]] = {}
        detail_results = await asyncio.gather(
            *[
                self._oauth_update_device_details(did, captured)
                for did in refresh_ids
            ],
            return_exceptions=True,
        )
        self._handle_gather_results(detail_results, "device status refresh")
        plan_results = await asyncio.gather(
            *[self._oauth_update_device_plans(did, force=True) for did in refresh_ids],
            return_exceptions=True,
        )
        self._handle_gather_results(plan_results, "device plans refresh")
        position_results = await asyncio.gather(
            *[
                self._oauth_update_device_real_position(did)
                for did in refresh_ids
            ],
            return_exceptions=True,
        )
        self._handle_gather_results(position_results, "device position refresh")
        rows: list[dict[str, Any]] = []
        for device_id in refresh_ids:
            details = captured.get(device_id)
            unbound = self.is_device_unbound(device_id)
            if details is None and not unbound:
                continue
            store = self.device_data.get(device_id) or {}
            main_status = None
            online = None
            if isinstance(details, dict):
                online = online_from_rest_value(details.get("online"))
                main_status = details.get("mainStatus")
                if main_status is None:
                    main_status = details.get("status")
            if main_status is None:
                main_status = store.get("main_status")
            if unbound:
                online = False
            rows.append(
                {
                    "device_id": device_id,
                    "online": online,
                    "main_status": main_status,
                    "device_unbound": unbound,
                }
            )
        if refresh_ids and not rows:
            raise DiscoveryError("Cloud device status refresh returned no devices")
        return {"devices": rows, "added_device_ids": added_device_ids}

    async def async_ensure_cloud_device_view(self, device_id: str) -> None:
        """Load details, network, plans, job reports, and map position for the selected cloud mower.

        Other supported mowers keep their entities and stay unloaded until the
        panel selects them. Details and plans are not requested again after a
        successful load; the map position is a snapshot and is fetched on every
        selection.
        """
        device_id = str(device_id or "").strip()
        if self.is_local or not device_id or device_id not in self.devices:
            return
        if device_id in self._cloud_focus_inflight:
            return
        self._cloud_focus_inflight.add(device_id)
        try:
            jobs: list[Awaitable[Any]] = []
            # Fetch details only for the mower the panel selected. Other supported models have entities only and are not requested here.
            if device_id not in self._details_refreshed_at:
                jobs.append(self._oauth_update_device_details(device_id))
            if device_id not in self._plans_refreshed_at:
                jobs.append(self._oauth_update_device_plans(device_id))
            if self._cloud_work_report_ensure is not None:
                jobs.append(self._cloud_work_report_ensure(device_id))
            else:
                self._pending_cloud_report_focus = device_id
            jobs.append(self._oauth_update_device_real_position(device_id))
            if not jobs:
                return
            results = await asyncio.gather(*jobs, return_exceptions=True)
            self._handle_gather_results(results, f"cloud selection {device_id}")
        finally:
            self._cloud_focus_inflight.discard(device_id)

    async def _async_update_oauth_rest(self) -> dict[str, dict[str, Any]]:
        """REST device details (24h) + plan list refresh."""
        _LOGGER.debug("Coordinator REST update: device details and scheduled jobs")
        device_ids = list(self.devices.keys())
        # In the cloud every supported mower has an entity. Refresh details only for the one the panel has already loaded.
        # Local mode has only the current mower, so fetch it at startup.
        detail_ids = (
            device_ids
            if self.is_local
            else [did for did in device_ids if did in self._details_refreshed_at]
        )
        # Local has one mower. Cloud details are loaded when that mower is selected.
        # The Wi-Fi/4G popup snapshot needs no separate POST /v1/mower/network request:
        # the detail's network block reaches it through rest_detail_to_sdk_state → merge_network_push.
        detail_results = await asyncio.gather(
            *[self._oauth_update_device_details(did) for did in detail_ids],
            return_exceptions=True,
        )
        self._handle_gather_results(detail_results, "device details refresh")
        if not self.is_local:
            # SSE reconnects and the 24-hour cycle both land here. Refresh the
            # map position of each loaded cloud mower along with its details.
            position_results = await asyncio.gather(
                *[
                    self._oauth_update_device_real_position(did)
                    for did in detail_ids
                ],
                return_exceptions=True,
            )
            self._handle_gather_results(position_results, "device position refresh")
        await self._async_refresh_due_plans()
        return self.device_data

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        auth = self.sdk.auth_manager
        if auth is not None and auth.access_token and not auth.is_authenticated():
            _LOGGER.error("OAuth session expired")
            await async_request_reauth(
                self.hass,
                self.config_entry,
                reason="coordinator_token_expired",
            )
            return self.device_data
        try:
            # Cloud: full REST details. Local: same call, but only static identity merges.
            return await self._async_update_oauth_rest()
        except AuthenticationError as err:
            _LOGGER.error("OAuth session expired: %s", err)
            await async_request_reauth(
                self.hass,
                self.config_entry,
                reason="coordinator_auth",
            )
            return self.device_data

    async def async_shutdown(self) -> None:
        """Shutdown the coordinator and clean up resources."""
        _LOGGER.debug("Shutting down coordinator")
        await super().async_shutdown()
        self._cancel_sse_notify_timers()
        self.device_data.clear()
        self.devices.clear()
        self.device_name_to_id.clear()
        for pending in (
            *self._details_inflight.values(),
            *self._plans_inflight.values(),
        ):
            if not pending.done():
                pending.set_result(None)
        self._details_inflight.clear()
        self._plans_inflight.clear()
        self._details_refreshed_at.clear()
        self._device_icon_checked.clear()
        self._device_profiles.clear()
        self._network_snapshots.clear()
        self._plan_snapshots.clear()
        self._plans_loaded.clear()
        self._plans_refreshed_at.clear()
        self._new_device_listeners.clear()
        self._online_device_listeners.clear()
        self._online_announced.clear()
        self._subscription_sync_task = None
        self._cloud_work_report_loader = None
        self._cloud_work_report_forget = None
        self._cloud_work_report_ensure = None
        self._pending_cloud_report_focus = None
        self._remove_device_listeners.clear()
        self._last_notify_device_id = None
        self._last_sse_disconnect_refresh_at = None
        self.live_connected = False
        self.live_connect_pending = True
        self._property_subscription_started = False
        self._rest_errors.clear()
        self._command_errors.clear()
