"""Serve extracted local job reports over Home Assistant HTTP."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from aiohttp import web
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.core import HomeAssistant
from robotmower_sdk import work_data_from_extracted_dir

from .const import DOMAIN
from .data_paths import task_reports_dir
from .device_capabilities import mower_family
from .report_renderer import html_work_report, normalize_report_language, report_text

_LOGGER = logging.getLogger(__name__)
_ID_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-")
# Keys aligned with historical work reports
_HISTORY_FILL_KEYS = (
    ("workId", "work_id"),
    ("workResult", "work_result"),
    ("workProgress", "work_progress"),
)


def task_report_view_url(device_id: str, resource_id: str, view_file: str | None = None) -> str:
    rel = str(view_file or "").lstrip("/")
    suffix = rel if rel else ""
    return f"/api/{DOMAIN}/task_report/{device_id}/{resource_id}/{suffix}"


def _safe_id(value: str) -> str | None:
    text = str(value or "").strip()
    if not text or any(char not in _ID_CHARS for char in text):
        return None
    # Security: _ID_CHARS allows ".", so a bare "." or ".." would act as a path step and
    # lift the report root out of task_reports (e.g. "%20..%20" decodes to " .. ", passes
    # HA's security filter, then strip() turns it into ".."). Real device / resource ids
    # are never exactly "." or "..", so rejecting them does not affect normal reports.
    if text in {".", ".."}:
        return None
    return text


def _report_root_is_contained(hass: HomeAssistant, root: Path) -> bool:
    """Defense in depth: a resolved report root must be exactly task_reports/<device>/<resource>.

    Keeps the viewer inside task_reports even if _safe_id is relaxed later.
    """
    return root.parent.parent == task_reports_dir(hass).resolve()


# Security: files under a report directory come from the mower archive, so their
# extensions cannot be trusted. FileResponse guesses Content-Type from the extension,
# which would render a device-supplied .html / .svg as a same-origin document (XSS).
# Only these inert types are shown inline; everything else is forced to download.
_INLINE_SUFFIXES = frozenset(
    {".json", ".txt", ".csv", ".log", ".md", ".jpg", ".jpeg", ".png", ".webp", ".gif"}
)
# Sandboxed, no sub-resources: even if a browser misreads an inline file, nothing runs.
_RAW_FILE_CSP = "default-src 'none'; sandbox"
# The index page is our own escaped HTML with only an inline <style>. This policy keeps
# today's rendering, blocks any script if escaping ever regresses, and still lets the
# panel / more-info dialog embed it (same-origin iframe).
_INDEX_CSP = (
    "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; "
    "frame-ancestors 'self'"
)


def _raw_file_headers(target: Path) -> dict[str, str]:
    """Response headers for replaying one file from a report directory."""
    if target.suffix.lower() in _INLINE_SUFFIXES:
        # Content-Type is still guessed by FileResponse (json/png/...).
        return {"Content-Security-Policy": _RAW_FILE_CSP}
    # The file name comes from the device: keep only safe characters for the header.
    filename = "".join(char for char in target.name if char in _ID_CHARS) or "download"
    return {
        "Content-Type": "application/octet-stream",
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Content-Security-Policy": _RAW_FILE_CSP,
    }


def _report_root(hass: HomeAssistant, device_id: str, resource_id: str) -> Path:
    return task_reports_dir(hass) / device_id / resource_id


def _history_row(device_dir: Path, work_id: str) -> dict[str, Any] | None:
    path = device_dir / "history.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError):
        return None
    reports = payload.get("reports") if isinstance(payload, dict) else None
    if not isinstance(reports, list):
        return None
    for report in reports:
        if not isinstance(report, dict):
            continue
        row_id = report.get("workId") or report.get("work_id")
        if str(row_id or "") == work_id:
            return report
    return None


def _fill_history_fields(payload: dict[str, Any], row: dict[str, Any] | None) -> bool:
    """When the detail is missing the job id, status, or completion, fill them from the history list."""
    if not row:
        return False
    changed = False
    for keys in _HISTORY_FILL_KEYS:
        if any(key in payload and payload[key] is not None for key in keys):
            continue
        for key in keys:
            if key in row and row[key] is not None:
                payload[key] = row[key]
                changed = True
                break
    return changed


def _align_saved_report(root: Path, resource_id: str) -> None:
    matches = [path for path in root.rglob("work_data.json") if path.is_file()]
    if not matches:
        return
    path = matches[0]
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError):
        return
    if not isinstance(payload, dict):
        return
    if not _fill_history_fields(payload, _history_row(root.parent, resource_id)):
        return
    try:
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    except OSError:
        _LOGGER.warning("Could not align work report %s", resource_id, exc_info=True)


def _sdk_for_device(hass: HomeAssistant, device_id: str):
    """Cloud SDK that owns this device, when the report file is not on disk yet."""
    data = hass.data.get(DOMAIN)
    if not isinstance(data, dict):
        return None
    for value in data.values():
        if not isinstance(value, dict):
            continue
        coordinator = value.get("coordinator")
        sdk = value.get("sdk")
        if coordinator is None or sdk is None:
            continue
        if device_id in getattr(coordinator, "devices", {}):
            return sdk
    return None


def _hide_cutting_height(hass: HomeAssistant, device_id: str) -> bool:
    """Use the owning device's family for both local and cloud reports."""
    entries = hass.data.get(DOMAIN)
    if not isinstance(entries, dict):
        return False
    for entry in entries.values():
        if not isinstance(entry, dict):
            continue
        coordinator = entry.get("coordinator")
        if coordinator is not None and device_id in getattr(coordinator, "devices", {}):
            return mower_family(coordinator, device_id) == "yuka"
    return False


async def _ensure_cloud_report(
    hass: HomeAssistant, device_id: str, resource_id: str
) -> Path | None:
    """Fetch and store a cloud report the first time its viewer is opened."""
    root = _report_root(hass, device_id, resource_id)
    json_path = root / "work_data.json"
    if await hass.async_add_executor_job(json_path.is_file):
        return root
    sdk = _sdk_for_device(hass, device_id)
    if sdk is None:
        return None
    try:
        detail = await sdk.get_work_report_detail(device_id, resource_id)
    except Exception:
        _LOGGER.warning(
            "Could not load cloud work report %s for %s",
            resource_id,
            device_id,
            exc_info=True,
        )
        return None
    if not isinstance(detail, dict):
        return None
    nested = detail.get("data")
    payload = nested if isinstance(nested, dict) and "workId" not in detail else detail
    if isinstance(payload, dict):
        row = await hass.async_add_executor_job(_history_row, root.parent, resource_id)
        _fill_history_fields(payload, row)

    def _write() -> None:
        root.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    try:
        await hass.async_add_executor_job(_write)
    except OSError:
        _LOGGER.warning(
            "Could not store cloud work report %s for %s",
            resource_id,
            device_id,
            exc_info=True,
        )
        return None
    return root


def _language(request: web.Request, hass: HomeAssistant) -> str:
    """Resolve the report language, preferring the requesting HA user."""
    requested = request.query.get("lang") or request.query.get("language")
    if not requested:
        accept_language = request.headers.get("Accept-Language", "")
        requested = accept_language.split(",", 1)[0].split(";", 1)[0].strip()
    if not requested:
        requested = getattr(hass.config, "language", "en")
    return normalize_report_language(requested)


def _fallback_text(language: str, key: str) -> str:
    return report_text(language, key)


_MAX_INDEX_FILES = 1000


def _build_index_html(
    root: Path,
    resource_id: str,
    language: str = "en",
    time_zone: str | None = None,
    hide_cutting_height: bool = False,
) -> str:
    detail = work_data_from_extracted_dir(root, time_zone)
    if detail:
        if hide_cutting_height:
            detail = {key: value for key, value in detail.items() if key != "割草高度"}
        return html_work_report(detail, resource_id, language)
    language = normalize_report_language(language)
    # Security (DoS): the file count comes from the mower archive. Stop collecting after
    # _MAX_INDEX_FILES so one request cannot walk / sort / render a huge tree. Only used
    # when a report has no work_data.json; real report folders hold a handful of files.
    found: list[str] = []
    truncated = False
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if len(found) >= _MAX_INDEX_FILES:
            truncated = True
            break
        found.append(str(path.relative_to(root).as_posix()))
    files = sorted(found)
    items = "".join(f"<li>{_esc(name)}</li>" for name in files)
    if truncated:
        items += "<li>…</li>"
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{_esc(_fallback_text(language, 'title'))}</title></head><body>"
        f"<h1>{_esc(_fallback_text(language, 'title'))}</h1>"
        f"<p>{_esc(_fallback_text(language, 'empty'))}</p><ul>{items}</ul></body></html>"
    )


def _esc(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


class MammotionTaskReportView(HomeAssistantView):
    """Viewer for unpacked ``task_report`` archives."""

    url = f"/api/{DOMAIN}/task_report/{{device_id}}/{{resource_id}}/{{relpath:.*}}"
    name = f"{DOMAIN}:task_report"
    # Security: reports contain device data and the viewer replays files from disk, so it
    # must not be anonymous. The panel and more-info open it with an ``auth/sign_path``
    # URL (``?authSig=...``), which HA's auth middleware accepts for iframes / new tabs.
    requires_auth = True
    extra_urls = [f"/api/{DOMAIN}/task_report/{{device_id}}/{{resource_id}}"]

    async def get(
        self,
        request: web.Request,
        device_id: str,
        resource_id: str,
        relpath: str = "",
    ) -> web.StreamResponse:
        hass: HomeAssistant = request.app[KEY_HASS]
        safe_device = _safe_id(device_id)
        safe_resource = _safe_id(resource_id)
        if safe_device is None or safe_resource is None:
            raise web.HTTPBadRequest()
        root = _report_root(hass, safe_device, safe_resource).resolve()
        # Check before _ensure_cloud_report, which may fetch from the cloud and write to root.
        if not _report_root_is_contained(hass, root):
            raise web.HTTPNotFound()
        ensured = await _ensure_cloud_report(hass, safe_device, safe_resource)
        if ensured is not None:
            root = ensured.resolve()
        exists = await hass.async_add_executor_job(root.is_dir)
        if not exists:
            raise web.HTTPNotFound()
        relative = str(relpath or "").replace("\\", "/").lstrip("/")
        if relative in {"", "."}:
            await hass.async_add_executor_job(_align_saved_report, root, safe_resource)
            html = await hass.async_add_executor_job(
                _build_index_html,
                root,
                safe_resource,
                _language(request, hass),
                hass.config.time_zone,
                _hide_cutting_height(hass, safe_device),
            )
            return web.Response(
                text=html,
                content_type="text/html",
                headers={
                    "Cache-Control": "no-store",
                    "Content-Security-Policy": _INDEX_CSP,
                },
            )
        target = (root / relative).resolve()
        if root not in target.parents and target != root:
            raise web.HTTPForbidden()
        is_file = await hass.async_add_executor_job(target.is_file)
        if not is_file:
            raise web.HTTPNotFound()
        return web.FileResponse(target, headers=_raw_file_headers(target))


class MammotionWorkReportIndexView(HomeAssistantView):
    """Cloud job reports. The first response is three; ``offset`` loads the next page."""

    url = f"/api/{DOMAIN}/work_reports/{{device_id}}"
    name = f"{DOMAIN}:work_reports"
    requires_auth = True

    async def get(self, request: web.Request, device_id: str) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        safe_device = _safe_id(device_id)
        if safe_device is None:
            raise web.HTTPBadRequest()
        from .cloud_work_reports import extend_work_report_history, read_work_report_page

        offset_text = request.query.get("offset")
        if not offset_text:
            payload = await read_work_report_page(hass, safe_device)
            return web.json_response(payload)
        try:
            offset = int(offset_text)
        except ValueError:
            raise web.HTTPBadRequest() from None
        if offset < 0:
            raise web.HTTPBadRequest()
        sdk = _sdk_for_device(hass, safe_device)
        if sdk is None:
            raise web.HTTPNotFound()
        try:
            payload = await extend_work_report_history(hass, sdk, safe_device, offset)
        except Exception:
            _LOGGER.warning(
                "Could not load more work reports for %s", safe_device, exc_info=True
            )
            raise web.HTTPBadGateway() from None
        return web.json_response(payload)


def register_task_report_views(hass: HomeAssistant) -> None:
    key = f"{DOMAIN}_task_report_views"
    if hass.data.get(key):
        return
    if not getattr(hass, "http", None):
        return
    hass.http.register_view(MammotionTaskReportView())
    hass.http.register_view(MammotionWorkReportIndexView())
    hass.data[key] = True
    _LOGGER.debug("Mammotion job reports available at /api/%s/task_report/", DOMAIN)
