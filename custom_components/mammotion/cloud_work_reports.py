"""Cloud job reports from the developer Open API.

Local mode receives a report archive over the mower WebSocket as soon as a job
ends. Cloud mode has no such push, so this watcher calls the work-report
search, summary, and detail APIs. Startup and a finished job each load the
first page only. The history list shows three reports until the panel asks
for the next page. Detail for older reports is loaded when that report is opened.
Startup retries up to five times. After a job, the first lookup waits 2.5
seconds, followed by four one-second retries and ten 30-second retries.
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

from homeassistant.components.lawn_mower import LawnMowerActivity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import AuthenticationError
from robotmower_sdk.transport.local.work_report import parse_work_data

from .const import DOMAIN
from .data_paths import is_safe_device_component, task_reports_dir
from .lawn_mower_activity import lawn_mower_activity_from_store
from .reauth import async_request_reauth
from .report_http import task_report_view_url

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

_WORKING = frozenset({LawnMowerActivity.MOWING, LawnMowerActivity.PAUSED})
_STANDBY = LawnMowerActivity.DOCKED
_RECORD_KEYS = ("records", "list", "rows", "content", "items")
_REPORT_HINTS = ("workId", "work_id", "workResult", "work_result", "startWorkTime", "workArea")
_FIELD_ALIASES = {
    "workId": ("workId", "work_id"),
    "workResult": ("workResult", "work_result"),
    "endWorkTime": ("endWorkTime", "end_work_time"),
    "startWorkTime": ("startWorkTime", "start_work_time"),
    "workArea": ("workArea", "work_area"),
    "workTimeUsed": ("workTimeUsed", "work_time_used"),
    "workProgress": ("workProgress", "work_progress"),
    "energyConsume": ("energyConsume", "energy_consume"),
    "workType": ("workType", "work_type"),
    "saveTime": ("saveTime", "save_time"),
    "carbonReduction": ("carbonReduction", "carbon_reduction"),
    "workSpeed": ("workSpeed", "work_speed"),
    "knifeHeight": ("knifeHeight", "height_of_knife", "knife_height"),
    "channelWidth": ("channelWidth", "channel_width"),
    "workAreaRes": ("workAreaRes", "work_area_res"),
    "workTimeRes": ("workTimeRes", "work_time_res"),
}
_SUMMARY_ALIASES = {
    "workCount": ("workCount", "work_count"),
    "totalWorkArea": ("totalWorkArea", "total_work_area"),
    "saveTime": ("saveTime", "save_time"),
    "carbonReduction": ("carbonReduction", "carbon_reduction"),
}

_PAGE_SIZE = 10
_PREVIEW_COUNT = 3
_MORE_COUNT = 10
# The history index holds at most 100 rows.
_MAX_HISTORY = 100
_MAX_PAGES = _MAX_HISTORY // _PAGE_SIZE
# Saved time is accumulated at 10 square meters per minute.
_SQM_PER_SAVED_MINUTE = 10.0
_history_locks: dict[str, asyncio.Lock] = {}
_local_baseline_ready: set[str] = set()
_local_baseline_ok: set[str] = set()
_local_pending: dict[str, list[dict[str, Any]]] = {}
_MAX_ATTEMPTS = 5
_REPORT_MAX_ATTEMPTS = 15
_REPORT_RETRY_SECONDS = 30.0
_WORK_START_TOLERANCE_MS = 5_000
_WATCH_SECONDS = 2.0
# While a job is running, check status once a second. The first query is 2.5 seconds after it ends, then retry every 1 second.
_WORK_WATCH_SECONDS = 1.0
_FIRST_POLL_SECONDS = 2.5
_POLL_SECONDS = 1.0
_STARTUP_RETRY_SECONDS = 30.0
_END_CONFIRM_SECONDS = 90.0


def extract_records(payload: Any) -> list[dict[str, Any]]:
    """Read a page of report rows from the search ``data`` object."""
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []
    found = _records_from_dict(payload)
    if found is not None:
        return found
    for value in payload.values():
        if isinstance(value, dict):
            found = _records_from_dict(value)
            if found is not None:
                return found
    return []


def unwrap_report(payload: dict[str, Any]) -> dict[str, Any]:
    """Return the report object inside a common API wrapper."""
    if any(key in payload for key in _REPORT_HINTS):
        return payload
    for key in ("data", "detail", "report"):
        inner = payload.get(key)
        if isinstance(inner, dict):
            return unwrap_report(inner)
    return payload


def newest_report(records: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Pick the latest report."""
    reports = recent_reports(records, 1)
    return reports[0] if reports else None


def recent_reports(
    records: list[dict[str, Any]], limit: int | None = None
) -> list[dict[str, Any]]:
    """Return reports, newest first."""
    reports = sorted(records, key=lambda row: _end_ms(row) or 0, reverse=True)
    chosen: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in reports:
        work_id = report_signature(row)[0]
        if work_id and work_id in seen:
            continue
        if work_id:
            seen.add(work_id)
        chosen.append(row)
        if limit is not None and len(chosen) >= limit:
            break
    return chosen


def report_signature(record: dict[str, Any] | None) -> tuple[str, int, int]:
    """Identity used to tell a newly finished job from the previous report."""
    if not isinstance(record, dict):
        return ("", 0, 0)
    raw = unwrap_report(record)
    work_id = _text(_first(raw, "workId", "work_id")) or ""
    return (work_id, _end_ms(raw) or 0, _work_result(raw) or 0)


def is_newer_report(
    record: dict[str, Any] | None,
    baseline: tuple[str, int, int] | None,
    *,
    finished_after_ms: int | None = None,
) -> bool:
    """True when ``record`` is a report the panel has not shown yet.

    ``finished_after_ms`` rejects reports from before the observed job.
    """
    if record is None:
        return False
    current = report_signature(record)
    end_ms = current[1] * 1000 if 0 < current[1] < 10_000_000_000 else current[1]
    if finished_after_ms is not None and end_ms < finished_after_ms:
        return False
    if baseline is None:
        return True
    if current[0] and current[0] != baseline[0]:
        return True
    if current[1] > baseline[1]:
        return True
    return False


def panel_summary(payload: Any) -> dict[str, Any] | None:
    """Map the summary API object onto the panel's field names."""
    if not isinstance(payload, dict):
        return None
    source = payload
    if not any(key in source for keys in _SUMMARY_ALIASES.values() for key in keys):
        nested = source.get("data")
        if isinstance(nested, dict):
            source = nested
    mapped: dict[str, Any] = {}
    for name, keys in _SUMMARY_ALIASES.items():
        value = _first(source, *keys)
        if value is not None:
            mapped[name] = value
    return mapped or None


def panel_report(payload: dict[str, Any], view_url: str | None = None) -> dict[str, Any]:
    """Map a detail or list row onto the cloud job-report card."""
    raw = unwrap_report(payload)
    params = raw.get("workParam") if isinstance(raw.get("workParam"), dict) else {}
    report: dict[str, Any] = {}
    nested = {
        "workSpeed": ("speed", "workSpeed"),
        "knifeHeight": ("knifeHeight", "knife_height"),
        "channelWidth": ("channelWidth", "channel_width"),
    }
    for name, keys in _FIELD_ALIASES.items():
        value = _first(raw, *keys)
        if value is None and name in nested:
            value = _first(params, *nested[name])
        if value is not None:
            report[name] = value
    if view_url:
        report["view_url"] = view_url
    return report


def resource_id_for_work(work_id: str) -> str:
    """Return a path-safe id for the job-report viewer."""
    cleaned = "".join(char if char.isalnum() or char in "._-" else "_" for char in work_id)
    cleaned = cleaned[:120]
    # Security: the report folder is root / resource_id. A workId of "." or ".." would name
    # the device folder or its parent instead (the viewer already rejects these, the writer
    # did not). Real workIds are never exactly that.
    if cleaned in {".", ".."}:
        return "report"
    return cleaned or "report"


def panel_reports_for_rows(device_id: str, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compact list rows for the history cards. Detail is fetched when a card is opened."""
    stored: list[dict[str, Any]] = []
    for row in rows:
        merged = unwrap_report(row) if isinstance(row, dict) else None
        if not isinstance(merged, dict):
            continue
        work_id = _text(_first(merged, "workId", "work_id"))
        view_url = (
            task_report_view_url(device_id, resource_id_for_work(work_id)) if work_id else None
        )
        stored.append(panel_report(merged, view_url))
    return stored


def _device_reports_root(hass: HomeAssistant, device_id: str) -> Path | None:
    """The device's folder under task_reports, or None when the id is not one folder name.

    Security: device_id comes from the cloud device list. An id with path semantics
    ("../..", "/config/.storage") must not turn report writes or pruning onto other folders.
    Same check the local runtime uses (data_paths.is_safe_device_component).
    """
    if not is_safe_device_component(device_id):
        _LOGGER.warning("Ignoring work reports for invalid device id %r", device_id)
        return None
    return task_reports_dir(hass) / device_id


def _history_path(hass: HomeAssistant, device_id: str) -> Path | None:
    root = _device_reports_root(hass, device_id)
    return None if root is None else root / "history.json"


def _history_lock(device_id: str) -> asyncio.Lock:
    lock = _history_locks.get(device_id)
    if lock is None:
        lock = asyncio.Lock()
        _history_locks[device_id] = lock
    return lock


def _blank_history() -> dict[str, Any]:
    return {
        "reports": [],
        "next_page": 1,
        "pages": 1,
        "page_size": _PAGE_SIZE,
        "has_more": False,
    }


def _read_history_file(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return _blank_history()
    payload = json.loads(path.read_text(encoding="utf-8"))
    reports = payload.get("reports") if isinstance(payload, dict) else None
    state = _blank_history()
    state["reports"] = [item for item in reports if isinstance(item, dict)] if isinstance(reports, list) else []
    if not isinstance(payload, dict) or "next_page" not in payload:
        return state
    state["next_page"] = _as_int(payload.get("next_page")) or 1
    state["pages"] = _as_int(payload.get("pages")) or 1
    state["page_size"] = _as_int(payload.get("page_size")) or _PAGE_SIZE
    state["has_more"] = bool(payload.get("has_more"))
    return state


def _history_has_more(state: dict[str, Any], offset: int) -> bool:
    reports = state.get("reports")
    count = len(reports) if isinstance(reports, list) else 0
    return offset < count or bool(state.get("has_more"))


def _is_local_history(hass: HomeAssistant, device_id: str) -> bool:
    """Local history uses only the first page fetched at startup. Viewing more does not call the work-report API again."""
    data = hass.data.get(DOMAIN)
    if not isinstance(data, dict):
        return False
    for value in data.values():
        if not isinstance(value, dict):
            continue
        coordinator = value.get("coordinator")
        if coordinator is None or device_id not in getattr(coordinator, "devices", {}):
            continue
        return bool(getattr(coordinator, "is_local", False))
    return False


def _stored_report_count(state: dict[str, Any]) -> int:
    reports = state.get("reports")
    return len(reports) if isinstance(reports, list) else 0


async def write_history_index(
    hass: HomeAssistant,
    device_id: str,
    reports: list[dict[str, Any]],
    *,
    next_page: int,
    pages: int,
    has_more: bool,
) -> None:
    """Store the pages fetched so far."""
    path = _history_path(hass, device_id)
    payload = json.dumps(
        {
            "reports": reports,
            "next_page": next_page,
            "pages": pages,
            "page_size": _PAGE_SIZE,
            "has_more": has_more,
        },
        ensure_ascii=False,
    )

    def _write() -> None:
        if path is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")

    try:
        await hass.async_add_executor_job(_write)
    except OSError:
        _LOGGER.warning("Could not store work report history for %s", device_id, exc_info=True)


async def read_work_report_page(hass: HomeAssistant, device_id: str) -> dict[str, Any]:
    """Return the first three stored reports and whether another page exists."""
    path = _history_path(hass, device_id)

    def _read() -> dict[str, Any]:
        if path is None:
            return _blank_history()
        try:
            return _read_history_file(path)
        except (OSError, json.JSONDecodeError):
            return _blank_history()

    state = await hass.async_add_executor_job(_read)
    reports = state["reports"][:_PREVIEW_COUNT]
    if _is_local_history(hass, device_id):
        return {"reports": reports, "has_more": len(reports) < _stored_report_count(state)}
    return {"reports": reports, "has_more": _history_has_more(state, len(reports))}


async def extend_work_report_history(
    hass: HomeAssistant, sdk: MammotionSDK, device_id: str, offset: int
) -> dict[str, Any]:
    """Fetch the next search page when needed, then return the following reports."""
    path = _history_path(hass, device_id)
    async with _history_lock(device_id):

        def _read() -> dict[str, Any]:
            if path is None:
                return _blank_history()
            try:
                return _read_history_file(path)
            except (OSError, json.JSONDecodeError):
                return _blank_history()

        state = await hass.async_add_executor_job(_read)
        if _is_local_history(hass, device_id):
            chunk = state["reports"][offset : offset + _PREVIEW_COUNT]
            return {
                "reports": chunk,
                "has_more": offset + len(chunk) < _stored_report_count(state),
            }
        if len(state["reports"]) >= _MAX_HISTORY:
            state["has_more"] = False
        elif state.get("has_more"):
            next_page = int(state.get("next_page") or 1)
            pages = int(state.get("pages") or 1)
            page_size = int(state.get("page_size") or _PAGE_SIZE)
            if next_page > pages or next_page > _MAX_PAGES:
                state["has_more"] = False
            else:
                page = await sdk.search_work_reports(
                    device_id, page_number=next_page, page_size=page_size
                )
                rows = extract_records(page)
                known = {
                    work_id
                    for item in state["reports"]
                    if (work_id := _text(item.get("workId") if isinstance(item, dict) else None))
                }
                fresh = [
                    row
                    for row in recent_reports(rows)
                    if (work_id := _text(_first(row, "workId", "work_id"))) and work_id not in known
                ]
                room = _MAX_HISTORY - len(state["reports"])
                state["reports"].extend(panel_reports_for_rows(device_id, fresh[:room]))
                state["next_page"] = next_page + 1
                reported_pages = _as_int(_first(page if isinstance(page, dict) else {}, "pages"))
                if reported_pages:
                    state["pages"] = reported_pages
                if (
                    not rows
                    or len(rows) < page_size
                    or state["next_page"] > int(state["pages"])
                    or state["next_page"] > _MAX_PAGES
                    or len(state["reports"]) >= _MAX_HISTORY
                ):
                    state["has_more"] = False
                await write_history_index(
                    hass,
                    device_id,
                    state["reports"],
                    next_page=int(state["next_page"]),
                    pages=int(state["pages"]),
                    has_more=bool(state["has_more"]),
                )
        chunk = state["reports"][offset : offset + _MORE_COUNT]
        return {"reports": chunk, "has_more": _history_has_more(state, offset + len(chunk))}


class CloudWorkReportWatcher:
    """Load cloud reports at startup and again as soon as a job finishes."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        sdk: MammotionSDK,
        coordinator: MammotionDataUpdateCoordinator,
    ) -> None:
        self._hass = hass
        self._entry = entry
        self._sdk = sdk
        self._coordinator = coordinator
        self._baseline: dict[str, tuple[str, int, int]] = {}
        self._end_requested_at: dict[str, float] = {}
        self._saw_work: set[str] = set()
        self._work_started_wall_ms: dict[str, int] = {}
        self._activity_ready: set[str] = set()
        self._waiting_since: dict[str, float] = {}
        self._wait_wall_ms: dict[str, int] = {}
        self._last_poll_at: dict[str, float] = {}
        self._poll_attempts: dict[str, int] = {}
        self._startup_attempts: dict[str, int] = {}
        self._loaded: set[str] = set()
        self._loading: set[str] = set()
        self._focused: set[str] = set()
        self._next_load_at: dict[str, float] = {}
        self._load_generation: dict[str, int] = {}

    async def run(self, shutdown_event: asyncio.Event) -> None:
        """Watch job reports for mowers the panel has selected."""
        while not shutdown_event.is_set():
            delay = self._sleep_seconds()
            try:
                await self._tick()
                delay = self._sleep_seconds()
            except asyncio.CancelledError:
                raise
            except AuthenticationError:
                await async_request_reauth(
                    self._hass, self._entry, reason="work_report_auth"
                )
                # The token refresh or the sign-in gives the SDK a new token; keep watching.
                delay = _STARTUP_RETRY_SECONDS
            except Exception:
                _LOGGER.exception("Cloud work report watch failed")
            try:
                await asyncio.wait_for(shutdown_event.wait(), timeout=delay)
                return
            except TimeoutError:
                continue

    def forget_device(self, device_id: str) -> None:
        """After unbind, drop the work report that is currently being tracked."""
        self._load_generation[device_id] = self._load_generation.get(device_id, 0) + 1
        self._baseline.pop(device_id, None)
        self._end_requested_at.pop(device_id, None)
        self._saw_work.discard(device_id)
        self._work_started_wall_ms.pop(device_id, None)
        self._activity_ready.discard(device_id)
        self._clear_wait(device_id)
        self._startup_attempts.pop(device_id, None)
        self._loaded.discard(device_id)
        self._loading.discard(device_id)
        self._next_load_at.pop(device_id, None)

    async def ensure_device(self, device_id: str) -> None:
        """Load this mower's reports once. A later select does not fetch again."""
        self._focused.add(device_id)
        await self._load_if_needed(device_id, time.monotonic())

    async def load_new_device(self, device_id: str) -> None:
        """A newly bound device can show up as an empty state. Fetch the reports it already has first."""
        self._focused.add(device_id)
        self.forget_device(device_id)
        await self._load_if_needed(device_id, time.monotonic(), force=True)
        self._saw_work.discard(device_id)
        self._clear_wait(device_id)

    async def _load_if_needed(self, device_id: str, now: float, *, force: bool = False) -> None:
        if device_id in self._loaded or device_id in self._loading:
            return
        if not force and now < self._next_load_at.get(device_id, 0.0):
            return
        self._loading.add(device_id)
        if force:
            self._set_status(device_id, "refreshing")
        try:
            await self._startup_load(device_id, now)
        finally:
            self._loading.discard(device_id)

    async def _load_known_reports(self) -> None:
        now = time.monotonic()
        for device_id in list(self._coordinator.devices):
            await self._load_if_needed(device_id, now)

    def _load_is_current(self, device_id: str, generation: int) -> bool:
        return self._load_generation.get(device_id, 0) == generation

    async def _startup_load(self, device_id: str, now: float) -> None:
        """Load the current reports. Give up after five failed attempts."""
        generation = self._load_generation.get(device_id, 0)
        attempt = self._startup_attempts.get(device_id, 0) + 1
        self._startup_attempts[device_id] = attempt
        try:
            await self._refresh(device_id, expect_new=False)
        except asyncio.CancelledError:
            raise
        except AuthenticationError:
            if self._load_is_current(device_id, generation):
                self._set_status(device_id, "error")
            raise
        except Exception:
            if not self._load_is_current(device_id, generation):
                return
            _LOGGER.warning(
                "Could not load cloud work reports for %s (attempt %s/%s)",
                device_id,
                attempt,
                _MAX_ATTEMPTS,
                exc_info=True,
            )
            self._set_status(device_id, "error")
            if attempt >= _MAX_ATTEMPTS:
                self._loaded.add(device_id)
                self._next_load_at.pop(device_id, None)
                _LOGGER.warning(
                    "Stopped loading cloud work reports for %s after %s failed attempts",
                    device_id,
                    attempt,
                )
            else:
                self._next_load_at[device_id] = now + _STARTUP_RETRY_SECONDS
        else:
            if not self._load_is_current(device_id, generation):
                return
            self._loaded.add(device_id)
            self._next_load_at.pop(device_id, None)

    async def _tick(self) -> None:
        now = time.monotonic()
        for device_id in list(self._coordinator.devices):
            if device_id not in self._focused:
                continue
            if device_id not in self._loaded and device_id not in self._loading:
                await self._load_if_needed(device_id, now)
            if device_id not in self._loaded:
                continue
            if device_id not in self._activity_ready:
                self._activity_ready.add(device_id)
                continue
            store = self._coordinator.ensure_device_store(device_id)
            activity = lawn_mower_activity_from_store(store)
            if activity in _WORKING:
                if device_id not in self._saw_work:
                    self._work_started_wall_ms[device_id] = int(time.time() * 1000)
                self._saw_work.add(device_id)
            elif activity == _STANDBY and device_id in self._saw_work:
                self._saw_work.discard(device_id)
                self._begin_wait(device_id, now)
            if store.pop("_work_report_end_requested", None):
                self._end_requested_at[device_id] = now
            elif (
                device_id in self._end_requested_at
                and activity in _WORKING
                and store.get("work_report_summary_status") not in {"ending", "end_unconfirmed"}
            ):
                self._end_requested_at.pop(device_id, None)
            if (
                device_id in self._end_requested_at
                and activity in _WORKING
                and now - self._end_requested_at[device_id] >= _END_CONFIRM_SECONDS
            ):
                self._set_status(device_id, "end_unconfirmed")
            if device_id not in self._waiting_since:
                continue
            if now < self._poll_due_at(device_id, now):
                continue
            attempt = self._poll_attempts.get(device_id, 0) + 1
            self._poll_attempts[device_id] = attempt
            self._last_poll_at[device_id] = now
            failed = False
            try:
                updated = await self._refresh(device_id, expect_new=True)
            except asyncio.CancelledError:
                raise
            except AuthenticationError:
                raise
            except Exception:
                _LOGGER.warning(
                    "Cloud work report poll failed for %s (attempt %s/%s)",
                    device_id,
                    attempt,
                    _REPORT_MAX_ATTEMPTS,
                    exc_info=True,
                )
                updated = False
                failed = True
            if updated:
                self._clear_wait(device_id)
            elif attempt >= _REPORT_MAX_ATTEMPTS:
                _LOGGER.warning(
                    "Stopped checking cloud work reports for %s after %s attempts",
                    device_id,
                    attempt,
                )
                self._finish_wait(device_id, failed=failed)
            elif attempt >= 2:
                # The first lookup often already has the report. Leave the
                # previous card in place through that request and one retry,
                # and only then say we are still waiting.
                self._announce_wait(device_id)

    def _begin_wait(self, device_id: str, now: float) -> None:
        if device_id in self._waiting_since:
            return
        self._waiting_since[device_id] = now
        self._wait_wall_ms[device_id] = self._work_started_wall_ms.pop(
            device_id, int(time.time() * 1000)
        )
        self._last_poll_at.pop(device_id, None)
        self._poll_attempts[device_id] = 0
        _LOGGER.debug("Checking for a new cloud work report from %s", device_id)

    def _poll_due_at(self, device_id: str, now: float) -> float:
        """The first query is 2.5 seconds after the job ends, then every 1 second."""
        if self._poll_attempts.get(device_id, 0) == 0:
            return self._waiting_since[device_id] + _FIRST_POLL_SECONDS
        interval = (
            _POLL_SECONDS
            if self._poll_attempts[device_id] < _MAX_ATTEMPTS
            else _REPORT_RETRY_SECONDS
        )
        return self._last_poll_at.get(device_id, now) + interval

    def _sleep_seconds(self) -> float:
        """Wake in time for the next report lookup, and while a job is running."""
        now = time.monotonic()
        delay = _WORK_WATCH_SECONDS if self._saw_work else _WATCH_SECONDS
        for device_id in self._waiting_since:
            delay = min(delay, max(0.0, self._poll_due_at(device_id, now) - now))
        return delay

    def _announce_wait(self, device_id: str) -> None:
        if device_id not in self._waiting_since:
            return
        store = self._coordinator.device_data.get(device_id)
        if isinstance(store, dict) and store.get("work_report_summary_status") == "generating":
            return
        self._set_status(device_id, "generating")
        _LOGGER.debug("Waiting for a new cloud work report from %s", device_id)

    def _clear_wait(self, device_id: str) -> None:
        self._waiting_since.pop(device_id, None)
        self._wait_wall_ms.pop(device_id, None)
        self._end_requested_at.pop(device_id, None)
        self._poll_attempts.pop(device_id, None)

    def _finish_wait(self, device_id: str, *, failed: bool) -> None:
        if device_id not in self._waiting_since:
            return
        self._clear_wait(device_id)
        self._set_status(device_id, "error" if failed else "stale")

    async def _refresh(self, device_id: str, *, expect_new: bool) -> bool:
        page = await self._sdk.search_work_reports(
            device_id, page_number=1, page_size=_PAGE_SIZE
        )
        records = extract_records(page)
        latest = newest_report(records)
        baseline = self._baseline.get(device_id)
        finished_after = None
        if expect_new:
            finished_after = (
                self._wait_wall_ms.get(device_id, int(time.time() * 1000))
                - _WORK_START_TOLERANCE_MS
            )
        if expect_new and not is_newer_report(
            latest, baseline, finished_after_ms=finished_after
        ):
            return False
        finished = recent_reports(records)
        stored = panel_reports_for_rows(device_id, finished)
        latest_merged: dict[str, Any] | None = None
        if finished:
            merged = unwrap_report(finished[0])
            work_id = _text(_first(merged, "workId", "work_id"))
            if work_id:
                try:
                    detail = await self._sdk.get_work_report_detail(device_id, work_id)
                except asyncio.CancelledError:
                    raise
                except AuthenticationError:
                    raise
                except Exception:
                    _LOGGER.warning(
                        "Cloud work report detail failed for %s work %s; using the list row",
                        device_id,
                        work_id,
                        exc_info=True,
                    )
                else:
                    if isinstance(detail, dict):
                        merged = {**merged, **unwrap_report(detail)}
                view_url = await self._write_report_file(device_id, merged)
                if stored:
                    stored[0] = panel_report(merged, view_url)
            latest_merged = merged
            self._baseline[device_id] = report_signature(merged)
        page_info = page if isinstance(page, dict) else {}
        pages = _as_int(_first(page_info, "pages")) or 1
        total = _as_int(_first(page_info, "total")) or 0
        has_more = len(records) >= _PAGE_SIZE and (pages > 1 or total > len(records))
        async with _history_lock(device_id):
            await self._write_history_index(
                device_id,
                stored,
                next_page=2,
                pages=pages,
                has_more=has_more,
            )
            await self._prune_cloud_json(device_id, _history_resource_ids(stored))
        summary = None
        try:
            summary = panel_summary(await self._sdk.summarize_work_reports(device_id))
        except asyncio.CancelledError:
            raise
        except AuthenticationError:
            raise
        except Exception:
            _LOGGER.warning(
                "Cloud work report summary failed for %s", device_id, exc_info=True
            )
        task_report = None
        if isinstance(latest_merged, dict):
            work_id = _text(_first(latest_merged, "workId", "work_id"))
            task_report = {
                "resource_id": resource_id_for_work(work_id or "report"),
                "title": _text(_first(latest_merged, "workName", "work_name")) or work_id,
                "view_url": stored[0].get("view_url") if stored else None,
                "work_data": parse_work_data(latest_merged, self._hass.config.time_zone),
            }
            _LOGGER.info(
                "Cloud work report ready for %s (%s), history %s",
                device_id,
                work_id or "latest",
                len(stored),
            )
        self._coordinator.apply_cloud_work_report(
            device_id,
            status="",
            summary=summary,
            reports=stored,
            task_report=task_report,
        )
        return (not expect_new) or latest_merged is not None

    async def _write_report_file(
        self,
        device_id: str,
        payload: dict[str, Any],
    ) -> str | None:
        return await store_work_report_json(self._hass, device_id, payload)

    async def _prune_cloud_json(self, device_id: str, keep: set[str]) -> None:
        """Drop cached cloud JSON that is no longer in the history index."""
        root = _device_reports_root(self._hass, device_id)

        def _run() -> None:
            if root is not None and root.is_dir():
                _prune_cloud_reports(root, keep)

        try:
            await self._hass.async_add_executor_job(_run)
        except OSError:
            _LOGGER.warning("Could not prune cloud work reports for %s", device_id, exc_info=True)

    async def _write_history_index(
        self,
        device_id: str,
        reports: list[dict[str, Any]],
        *,
        next_page: int,
        pages: int,
        has_more: bool,
    ) -> None:
        """Store the pages fetched so far. Later pages wait for view-more."""
        await write_history_index(
            self._hass,
            device_id,
            reports,
            next_page=next_page,
            pages=pages,
            has_more=has_more,
        )

    def _set_status(self, device_id: str, status: str) -> None:
        store = self._coordinator.device_data.get(device_id)
        if isinstance(store, dict) and store.get("work_report_summary_status") == status:
            return
        self._coordinator.apply_cloud_work_report(device_id, status=status)


def _history_resource_ids(reports: list[dict[str, Any]]) -> set[str]:
    """Directory names for the reports still listed in the history index."""
    keep: set[str] = set()
    for row in reports:
        if not isinstance(row, dict):
            continue
        work_id = _text(row.get("workId"))
        if work_id:
            keep.add(resource_id_for_work(work_id))
    return keep


def _prune_cloud_reports(root: Path, keep: set[str]) -> None:
    """Drop older cloud JSON reports and leave local archives in place."""
    for child in root.iterdir():
        if child.name in keep or not child.is_dir():
            continue
        json_file = child / "work_data.json"
        if not json_file.is_file():
            continue
        try:
            names = {path.name for path in child.iterdir()}
        except OSError:
            continue
        if names != {"work_data.json"}:
            continue
        json_file.unlink(missing_ok=True)
        try:
            child.rmdir()
        except OSError:
            continue


def _records_from_dict(payload: dict[str, Any]) -> list[dict[str, Any]] | None:
    for key in _RECORD_KEYS:
        value = payload.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    return None


def _first(payload: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in payload and payload[key] is not None:
            return payload[key]
    return None


def _text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _as_int(value: Any) -> int | None:
    number = _as_float(value)
    if number is None:
        return None
    return int(number)


def _as_float(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:
        return None
    return number


def _end_ms(record: dict[str, Any]) -> int | None:
    return _as_int(_first(unwrap_report(record), "endWorkTime", "end_work_time"))


def _work_result(record: dict[str, Any]) -> int | None:
    return _as_int(_first(unwrap_report(record), "workResult", "work_result"))


def raw_work_payload_from_dir(dest: Path) -> dict[str, Any] | None:
    """Read the raw work report in the extracted directory so the summary can add it in."""
    if not dest.is_dir():
        return None
    try:
        matches = [path for path in dest.rglob("work_data.json") if path.is_file()]
    except OSError:
        return None
    for candidate in matches:
        try:
            payload = json.loads(candidate.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeError):
            continue
        if isinstance(payload, dict):
            return payload
    return None


def increment_work_summary(
    summary: dict[str, Any] | None,
    area_m2: float,
    carbon_g: float | None = None,
) -> dict[str, Any]:
    """Add one new job on top of the summary baseline."""
    base = dict(summary or {})
    area = area_m2 if area_m2 > 0 else 0.0
    base["workCount"] = (_as_int(base.get("workCount")) or 0) + 1
    base["totalWorkArea"] = (_as_float(base.get("totalWorkArea")) or 0.0) + area
    base["saveTime"] = (_as_float(base.get("saveTime")) or 0.0) + area / _SQM_PER_SAVED_MINUTE
    if carbon_g is not None:
        base["carbonReduction"] = (_as_float(base.get("carbonReduction")) or 0.0) + carbon_g
    return base


def _report_area_m2(payload: dict[str, Any]) -> float:
    area = _as_float(_first(unwrap_report(payload), "workArea", "work_area"))
    if area is None or area <= 0:
        return 0.0
    return area


def _report_carbon_g(payload: dict[str, Any]) -> float | None:
    return _as_float(_first(unwrap_report(payload), "carbonReduction", "carbon_reduction"))


def _stored_summary(coordinator: MammotionDataUpdateCoordinator, device_id: str) -> dict[str, Any]:
    store = coordinator.device_data.get(device_id)
    if isinstance(store, dict) and isinstance(store.get("work_report_summary"), dict):
        return dict(store["work_report_summary"])
    return {}


async def store_work_report_json(
    hass: HomeAssistant,
    device_id: str,
    payload: dict[str, Any],
) -> str | None:
    """Write one report as ``work_data.json`` so a history card can open it."""
    raw = unwrap_report(payload)
    work_id = _text(_first(raw, "workId", "work_id")) or "report"
    resource_id = resource_id_for_work(work_id)
    root = _device_reports_root(hass, device_id)
    if root is None:
        return None

    def _write() -> None:
        root.mkdir(parents=True, exist_ok=True)
        dest = root / resource_id
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "work_data.json").write_text(
            json.dumps(raw, ensure_ascii=False),
            encoding="utf-8",
        )

    try:
        await hass.async_add_executor_job(_write)
    except OSError:
        _LOGGER.warning("Could not store work report for %s", device_id, exc_info=True)
        return None
    return task_report_view_url(device_id, resource_id)


def _page_has_more(page: Any, records: list[dict[str, Any]], stored: list[dict[str, Any]]) -> tuple[int, bool]:
    page_info = page if isinstance(page, dict) else {}
    pages = _as_int(_first(page_info, "pages")) or 1
    total = _as_int(_first(page_info, "total")) or 0
    has_more = (
        len(records) >= _PAGE_SIZE
        and (pages > 1 or total > len(records))
        and len(stored) < _MAX_HISTORY
    )
    return pages, has_more


async def _read_history_state(hass: HomeAssistant, device_id: str) -> dict[str, Any]:
    path = _history_path(hass, device_id)

    def _read() -> dict[str, Any]:
        if path is None:
            return _blank_history()
        try:
            return _read_history_file(path)
        except (OSError, json.JSONDecodeError):
            return _blank_history()

    return await hass.async_add_executor_job(_read)


async def _merge_local_report(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
    payload: dict[str, Any],
) -> None:
    """Insert a new vehicle report at the front of history. The caller must already hold that device's history lock."""
    raw = unwrap_report(payload)
    work_id = _text(_first(raw, "workId", "work_id"))
    if not work_id:
        _LOGGER.warning("Local work report for %s has no work id", device_id)
        return
    view_url = await store_work_report_json(hass, device_id, raw)
    row = panel_report(raw, view_url)
    state = await _read_history_state(hass, device_id)
    reports = [item for item in state["reports"] if isinstance(item, dict)]
    known = {_text(item.get("workId")) for item in reports}
    already_counted = work_id in known
    reports = [item for item in reports if _text(item.get("workId")) != work_id]
    reports.insert(0, row)
    reports = reports[:_MAX_HISTORY]
    if len(reports) >= _MAX_HISTORY:
        state["has_more"] = False
    summary = _stored_summary(coordinator, device_id)
    if not already_counted and device_id in _local_baseline_ok:
        summary = increment_work_summary(summary, _report_area_m2(raw), _report_carbon_g(raw))
    await write_history_index(
        hass,
        device_id,
        reports,
        next_page=int(state.get("next_page") or 1),
        pages=int(state.get("pages") or 1),
        has_more=False,
    )
    await _prune_history_json(hass, device_id, _history_resource_ids(reports))
    coordinator.apply_cloud_work_report(
        device_id,
        status="",
        summary=summary,
        reports=reports[:_PREVIEW_COUNT],
    )


async def _prune_history_json(hass: HomeAssistant, device_id: str, keep: set[str]) -> None:
    root = _device_reports_root(hass, device_id)

    def _run() -> None:
        if root is not None and root.is_dir():
            _prune_cloud_reports(root, keep)

    try:
        await hass.async_add_executor_job(_run)
    except OSError:
        _LOGGER.warning("Could not prune work report history for %s", device_id, exc_info=True)


async def incorporate_local_work_report(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
    payload: dict[str, Any],
) -> None:
    """Write history after a vehicle push finishes. Hold the report until initialization is done so it is not added twice on top of the summary baseline."""
    if not isinstance(payload, dict):
        return
    async with _history_lock(device_id):
        if device_id not in _local_baseline_ready:
            _local_pending.setdefault(device_id, []).append(payload)
            return
        await _merge_local_report(hass, coordinator, device_id, payload)


def reset_local_work_report_baseline(device_ids: list[str]) -> None:
    """Drop the previous round's summary marks when the integration reloads, so a new report is not added twice."""
    for device_id in device_ids:
        _local_baseline_ready.discard(device_id)
        _local_baseline_ok.discard(device_id)
        _local_pending.pop(device_id, None)


async def load_local_work_report_baseline(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    device_ids: list[str],
) -> None:
    """In local mode, fetch the latest work-report page and the summary once at startup, then do not request the summary again."""
    for device_id in device_ids:
        coordinator.apply_cloud_work_report(device_id, status="refreshing")
        try:
            await _load_local_baseline(hass, sdk, coordinator, device_id)
        except asyncio.CancelledError:
            raise
        except AuthenticationError:
            coordinator.apply_cloud_work_report(device_id, status="error")
            await _finish_local_baseline(hass, coordinator, device_id, ok=False)
            await async_request_reauth(hass, coordinator.config_entry, reason="work_report_auth")
            for remaining in device_ids[device_ids.index(device_id) + 1 :]:
                coordinator.apply_cloud_work_report(remaining, status="error")
                await _finish_local_baseline(hass, coordinator, remaining, ok=False)
            return
        except Exception:
            _LOGGER.warning(
                "Could not load local work report history for %s",
                device_id,
                exc_info=True,
            )
            coordinator.apply_cloud_work_report(device_id, status="error")
            await _finish_local_baseline(hass, coordinator, device_id, ok=False)


async def _load_local_baseline(
    hass: HomeAssistant,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
) -> None:
    page, summary_payload = await asyncio.gather(
        sdk.search_work_reports(device_id, page_number=1, page_size=_PAGE_SIZE),
        sdk.summarize_work_reports(device_id),
    )
    records = extract_records(page)
    finished = recent_reports(records)
    stored = panel_reports_for_rows(device_id, finished)
    if finished:
        merged = unwrap_report(finished[0])
        work_id = _text(_first(merged, "workId", "work_id"))
        if work_id:
            try:
                detail = await sdk.get_work_report_detail(device_id, work_id)
            except asyncio.CancelledError:
                raise
            except AuthenticationError:
                raise
            except Exception:
                _LOGGER.warning(
                    "Local work report detail failed for %s work %s; using the list row",
                    device_id,
                    work_id,
                    exc_info=True,
                )
            else:
                if isinstance(detail, dict):
                    merged = {**merged, **unwrap_report(detail)}
            view_url = await store_work_report_json(hass, device_id, merged)
            if stored:
                stored[0] = panel_report(merged, view_url)
    summary = panel_summary(summary_payload) or {}
    pages, _ = _page_has_more(page, records, stored)
    async with _history_lock(device_id):
        await write_history_index(
            hass,
            device_id,
            stored[:_PAGE_SIZE],
            next_page=2,
            pages=pages,
            has_more=False,
        )
        await _prune_history_json(hass, device_id, _history_resource_ids(stored))
        _local_baseline_ok.add(device_id)
        coordinator.apply_cloud_work_report(
            device_id,
            status="",
            summary=summary,
            reports=stored[:_PREVIEW_COUNT],
        )
        _local_baseline_ready.add(device_id)
        pending = _local_pending.pop(device_id, [])
        for payload in pending:
            try:
                await _merge_local_report(hass, coordinator, device_id, payload)
            except Exception:
                _LOGGER.warning(
                    "Could not add a local work report received during startup for %s",
                    device_id,
                    exc_info=True,
                )


async def _finish_local_baseline(
    hass: HomeAssistant,
    coordinator: MammotionDataUpdateCoordinator,
    device_id: str,
    *,
    ok: bool,
) -> None:
    """Release the vehicle reports that were held back. If the summary API fails they only enter the list and are not accumulated from zero."""
    async with _history_lock(device_id):
        if not ok:
            _local_baseline_ok.discard(device_id)
        _local_baseline_ready.add(device_id)
        pending = _local_pending.pop(device_id, [])
        for payload in pending:
            try:
                await _merge_local_report(hass, coordinator, device_id, payload)
            except Exception:
                _LOGGER.warning(
                    "Could not add a queued local work report for %s",
                    device_id,
                    exc_info=True,
                )


async def watch_cloud_work_reports(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    shutdown_event: asyncio.Event,
) -> None:
    """Background task: cloud job reports, including the one that just finished."""
    if coordinator.is_local:
        return
    watcher = CloudWorkReportWatcher(hass, entry, sdk, coordinator)
    coordinator.set_cloud_work_report_loader(
        watcher.load_new_device, watcher.forget_device, watcher.ensure_device
    )
    try:
        await watcher.run(shutdown_event)
    finally:
        coordinator.set_cloud_work_report_loader(None)
