"""Cloud work-map download for the panel.

When the panel opens a map it calls ``GET /v1/mower/{deviceId}/work-map``.
A ``mapHash`` that matches the last successful download skips another work-map download.
When the response includes ``texturePath``, ``textureMd5`` decides whether the texture package is downloaded into ``texture/data``.
The signed URL points at the CDN and does not carry the account token.
"""

from __future__ import annotations

import asyncio
import json
import logging
import shutil
import tarfile
import time
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import aiohttp

from robotmower_sdk.core.exceptions import AuthenticationError, SDKException
from robotmower_sdk.transport.local.downloads import max_download_bytes

from .const import CONNECTION_MODE_LOCAL, DOMAIN, connection_mode_from_data
from .data_paths import maps_dir

_LOGGER = logging.getLogger(__name__)

_HASH_FILE = "cloud_work_map.json"
_SOURCE = "backup_nav"
_LOCKS: dict[str, asyncio.Lock] = {}
_REFRESHING: set[str] = set()
# A refresh that started on the expired token must not swallow the one after login.
_REFRESH_AGAIN: set[str] = set()


def _lock_for(device_id: str) -> asyncio.Lock:
    lock = _LOCKS.get(device_id)
    if lock is None:
        lock = asyncio.Lock()
        _LOCKS[device_id] = lock
    return lock


def _safe_device_id(device_id: str) -> str | None:
    text = str(device_id or "").strip()
    if not text or Path(text).name != text:
        return None
    return text


def cloud_sdk_for_device(hass, device_id: str):
    """SDK for this device inside the cloud integration. Local mode returns None and keeps using the LAN map."""
    bucket = hass.data.get(DOMAIN) or {}
    for entry in hass.config_entries.async_entries(DOMAIN):
        if connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL:
            continue
        runtime = bucket.get(entry.entry_id) or {}
        coordinator = runtime.get("coordinator")
        sdk = runtime.get("sdk")
        if coordinator is None or sdk is None:
            continue
        if device_id in getattr(coordinator, "devices", {}):
            return sdk
    return None


def _read_cache(device_dir: Path) -> dict[str, str]:
    path = device_dir / _HASH_FILE
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}
    if not isinstance(payload, dict):
        return {}
    return {
        "mapHash": str(payload.get("mapHash") or "").strip(),
        "textureMd5": str(payload.get("textureMd5") or "").strip(),
        "absent": str(payload.get("absent") or "").strip(),
    }


def _zones_ready(device_dir: Path) -> bool:
    return (device_dir / _SOURCE / "data" / "elements" / "zones.json").is_file()


def _texture_ready(device_dir: Path) -> bool:
    """Texture mode on the panel reads exactly these two files. Missing either one means the download is not finished."""
    data_dir = device_dir / "texture" / "data"
    return (data_dir / "texture_map.jpg").is_file() and (
        data_dir / "texture_map_meta.json"
    ).is_file()


def _cache_state(device_dir: Path) -> tuple[dict[str, str], bool, bool]:
    """Read the hash, zones.json, and texture files. Called from an executor so it does not block the event loop."""
    return _read_cache(device_dir), _zones_ready(device_dir), _texture_ready(device_dir)


def _write_cache(device_dir: Path, **updates: str) -> None:
    device_dir.mkdir(parents=True, exist_ok=True)
    payload = _read_cache(device_dir)
    payload.update(updates)
    # After a map is downloaded again, clear the "cloud has no map" mark, or the panel keeps treating backup_nav as deleted.
    if str(payload.get("mapHash") or "").strip():
        payload.pop("absent", None)
    (device_dir / _HASH_FILE).write_text(
        json.dumps(payload, ensure_ascii=False),
        encoding="utf-8",
    )


def _mark_cloud_map_absent(device_dir: Path) -> bool:
    """Record that the cloud has no finished map. Return False if that was already recorded, so the revision is not bumped again."""
    previous = _read_cache(device_dir)
    if previous.get("absent") == "1" and not previous.get("mapHash"):
        return False
    _write_cache(device_dir, mapHash="", absent="1")
    return True


def _field(info: dict, *names: str) -> str:
    for name in names:
        value = info.get(name)
        if value not in (None, ""):
            return str(value).strip()
    return ""


def _texture_ref(info: dict) -> tuple[str, str]:
    """Texture download URL and MD5 from the work-map API. No URL means this mower has no texture map."""
    return (
        _field(info, "texturePath", "texture_path"),
        _field(info, "textureMd5", "texture_md5"),
    )


def _data_root(staging: Path) -> Path | None:
    """The parent of ``elements/zones.json`` inside the archive is the data directory used for drawing."""
    matches: list[Path] = []
    if not staging.is_dir():
        return None
    for zones in staging.rglob("zones.json"):
        if zones.parent.name == "elements":
            matches.append(zones.parent.parent)
    if not matches:
        return None
    matches.sort(key=lambda path: len(path.parts))
    return matches[0]


def _safe_member_name(name: str) -> str:
    cleaned = name.replace("\\", "/").lstrip("/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def _safe_target(dest: Path, name: str) -> Path | None:
    cleaned = _safe_member_name(name)
    if not cleaned or cleaned.endswith("/") or ".." in Path(cleaned).parts:
        return None
    root = dest.resolve()
    target = (dest / cleaned).resolve()
    if root != target and root not in target.parents:
        return None
    return target


def _extract_tar(archive: Path, dest: Path) -> None:
    """After a ``.tar.gz`` is extracted, its root holds elements, PatternSvg, and several json files."""
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, mode="r:*") as bundle:
        for member in bundle.getmembers():
            if not member.isfile():
                continue
            target = _safe_target(dest, member.name)
            if target is None:
                continue
            source = bundle.extractfile(member)
            if source is None:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with source, target.open("wb") as out:
                shutil.copyfileobj(source, out)


def _safe_unzip(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as bundle:
        for info in bundle.infolist():
            target = _safe_target(dest, info.filename)
            if target is None or info.is_dir():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(info) as src, target.open("wb") as out:
                shutil.copyfileobj(src, out)


def _install_archive(archive: Path, device_dir: Path) -> None:
    source_dir = device_dir / _SOURCE
    staging = source_dir / ".cloud_staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    try:
        # The cloud package is a tar.gz whose root is elements/ and PatternSvg/.
        if zipfile.is_zipfile(archive):
            _safe_unzip(archive, staging)
        else:
            _extract_tar(archive, staging)
        found = _data_root(staging)
        if found is None:
            raise SDKException("Work map archive has no elements/zones.json")
        ready = source_dir / ".cloud_ready"
        if ready.exists():
            shutil.rmtree(ready)
        shutil.move(str(found), str(ready))
        # Replace the map on display only after the new directory is complete. A failure along the way keeps the previous copy.
        _replace_dir(ready, source_dir / "data")
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        archive.unlink(missing_ok=True)


async def _download_map(session, map_path: str) -> bytes:
    parsed = urlparse(map_path)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SDKException("Work map path is not an HTTP URL")
    timeout = aiohttp.ClientTimeout(total=60, sock_connect=15)
    async with session.get(map_path, timeout=timeout, allow_redirects=True) as resp:
        if resp.status >= 400:
            raise SDKException(f"Work map download failed: HTTP {resp.status}")
        data = await resp.read()
    if len(data) > max_download_bytes():
        raise SDKException("Work map download is too large")
    return data


def _store_and_install(device_dir: Path, data: bytes, map_hash: str) -> None:
    """Saving, extracting, and writing the hash are disk work and must leave the event loop."""
    archive = device_dir / _SOURCE / "cloud_work_map.bin"
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_bytes(data)
    _install_archive(archive, device_dir)
    _write_cache(device_dir, mapHash=map_hash)


def _is_jpeg(data: bytes) -> bool:
    return data.startswith(b"\xff\xd8\xff")


def _find_texture_files(staging: Path) -> tuple[Path | None, Path | None]:
    images = [
        path
        for path in staging.rglob("texture_map.jpg")
        if path.is_file()
    ]
    metas = [
        path
        for path in staging.rglob("texture_map_meta.json")
        if path.is_file()
    ]
    images.sort(key=lambda path: len(path.parts))
    metas.sort(key=lambda path: len(path.parts))
    return (images[0] if images else None, metas[0] if metas else None)


def _replace_dir(ready: Path, dest: Path) -> None:
    """Replace the target with the finished extract. If that replace fails, move the old directory back."""
    previous = dest.parent / f".{dest.name}.previous"
    if previous.exists():
        shutil.rmtree(previous)
    moved_old = False
    try:
        if dest.exists():
            dest.rename(previous)
            moved_old = True
        ready.rename(dest)
    except Exception:
        if moved_old and previous.exists() and not dest.exists():
            previous.rename(dest)
        raise
    if previous.exists():
        shutil.rmtree(previous, ignore_errors=True)


def _install_texture(device_dir: Path, data: bytes) -> None:
    """The texture package lands in ``texture/data``, the same place the panel reads after a local WebSocket download."""
    texture_dir = device_dir / "texture"
    staging = texture_dir / ".cloud_staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    ready = texture_dir / ".cloud_ready"
    if ready.exists():
        shutil.rmtree(ready)
    ready.mkdir(parents=True)
    try:
        if _is_jpeg(data):
            existing_meta = texture_dir / "data" / "texture_map_meta.json"
            if not existing_meta.is_file():
                raise SDKException("Texture image has no texture_map_meta.json")
            (ready / "texture_map.jpg").write_bytes(data)
            shutil.copyfile(existing_meta, ready / "texture_map_meta.json")
            _replace_dir(ready, texture_dir / "data")
            return
        archive = staging / "cloud_texture.bin"
        archive.write_bytes(data)
        if zipfile.is_zipfile(archive):
            _safe_unzip(archive, staging)
        else:
            _extract_tar(archive, staging)
        image, meta = _find_texture_files(staging)
        if image is None or meta is None:
            raise SDKException(
                "Texture archive is missing texture_map.jpg or texture_map_meta.json"
            )
        shutil.copyfile(image, ready / "texture_map.jpg")
        shutil.copyfile(meta, ready / "texture_map_meta.json")
        _replace_dir(ready, texture_dir / "data")
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        if ready.exists():
            shutil.rmtree(ready, ignore_errors=True)


def _store_texture(device_dir: Path, data: bytes, texture_md5: str) -> None:
    _install_texture(device_dir, data)
    if texture_md5:
        _write_cache(device_dir, textureMd5=texture_md5)


async def async_refresh_cloud_work_map(
    hass, device_id: str, *, announce_if_unchanged: bool = True,
    pushed_info: dict | None = None,
) -> bool:
    """Line up with the cloud map hash and download the map and texture only when needed."""
    safe_id = _safe_device_id(device_id)
    if safe_id is None:
        return False
    sdk = cloud_sdk_for_device(hass, safe_id)
    if sdk is None:
        _LOGGER.info("Work map query skipped for %s: no cloud SDK", safe_id)
        return False
    _LOGGER.info("Work map query device=%s", safe_id)
    async with _lock_for(safe_id):
        device_dir = maps_dir(hass) / safe_id
        try:
            info = dict(pushed_info) if pushed_info is not None else await sdk.get_work_map(safe_id)
        except AuthenticationError:
            _LOGGER.info("Work map query unauthorized for %s", safe_id)
            return True
        except (SDKException, aiohttp.ClientError, asyncio.TimeoutError, OSError):
            _LOGGER.warning("Work map query failed for %s", safe_id, exc_info=True)
            return True
        if not isinstance(info, dict):
            _LOGGER.info(
                "Work map skipped for %s (work-map returned no payload)",
                safe_id,
            )
            return True
        map_hash = str(info.get("mapHash") or info.get("map_hash") or "").strip()
        map_path = str(info.get("mapPath") or info.get("map_path") or "").strip()
        texture_path, texture_md5 = _texture_ref(info)
        progress = info.get("progress")
        # A map that is still uploading must not overwrite the copy that can already be drawn.
        if isinstance(progress, int) and not isinstance(progress, bool) and progress < 100:
            _LOGGER.info(
                "Work map skipped for %s (cloud upload progress=%s, need 100)",
                safe_id,
                progress,
            )
            return True
        if not map_hash or not map_path:
            # Do not delete backup_nav: the LAN still uses that same directory. The cloud panel drops the old map through the absent mark.
            became_absent = await hass.async_add_executor_job(
                _mark_cloud_map_absent, device_dir
            )
            _LOGGER.info(
                "Work map cleared for %s (no mapHash/mapPath on cloud)",
                safe_id,
            )
            if became_absent:
                _publish_cloud_map_ready(hass, safe_id, f"absent-{time.time_ns()}")
            return True
        stored, zones_ready, texture_ready = await hass.async_add_executor_job(
            _cache_state, device_dir
        )
        need_map = stored.get("mapHash") != map_hash or not zones_ready
        # Without textureMd5, follow the work-map hash. Download again when the files are missing too.
        texture_current = texture_md5 or map_hash
        need_texture = bool(texture_path) and (
            not texture_ready or stored.get("textureMd5") != texture_current
        )
        if not need_map and not need_texture:
            _LOGGER.info(
                "Work map skipped for %s (on-disk map already matches cloud hash)",
                safe_id,
            )
            # A revision bump makes the panel fetch again. Skip it when that
            # response already included the map, or the cloud is queried twice.
            if zones_ready and announce_if_unchanged:
                texture_current = texture_md5 or stored.get("textureMd5") or map_hash
                _publish_cloud_map_ready(
                    hass,
                    safe_id,
                    f"{map_hash}|{texture_current}",
                )
            return True
        session = getattr(sdk, "session", None)
        if session is None:
            return True
        map_updated = False
        texture_updated = False
        if need_map:
            try:
                _LOGGER.debug(
                    "Downloading work map device=%s map_hash=%s", safe_id, map_hash
                )
                payload = await _download_map(session, map_path)
                _LOGGER.debug(
                    "Work map downloaded device=%s bytes=%d", safe_id, len(payload)
                )
                await hass.async_add_executor_job(
                    _store_and_install, device_dir, payload, map_hash
                )
                _LOGGER.info("Work map updated device=%s", safe_id)
                map_updated = True
            except Exception:
                # A failed download leaves the map already on disk, and the panel keeps using that copy.
                _LOGGER.warning("Work map download failed for %s", safe_id, exc_info=True)
        if need_texture:
            try:
                _LOGGER.debug(
                    "Downloading texture map device=%s texture_md5=%s",
                    safe_id,
                    texture_current,
                )
                payload = await _download_map(session, texture_path)
                _LOGGER.debug(
                    "Texture map downloaded device=%s bytes=%d", safe_id, len(payload)
                )
                await hass.async_add_executor_job(
                    _store_texture, device_dir, payload, texture_current
                )
                _LOGGER.info("Texture map updated device=%s", safe_id)
                texture_updated = True
            except Exception:
                _LOGGER.warning(
                    "Texture map download failed for %s", safe_id, exc_info=True
                )
        if map_updated or texture_updated:
            stored, zones_ready, _ = await hass.async_add_executor_job(
                _cache_state, device_dir
            )
            if zones_ready:
                tex = stored.get("textureMd5") or texture_md5 or map_hash
                _publish_cloud_map_ready(hass, safe_id, f"{map_hash}|{tex}")
        return True


def notify_panel_map_reload(hass, device_id: str) -> None:
    """Bump the location entity so an open panel fetches the map again.

    A cloud map query that failed with the expired token does not change
    ``map_revision``. The panel then keeps the empty location placeholder.
    """
    safe_id = _safe_device_id(device_id)
    if safe_id is None:
        return
    _publish_cloud_map_ready(hass, safe_id, f"reload-{time.time_ns()}")


def _publish_cloud_map_ready(hass, device_id: str, revision: str) -> None:
    """Bump the revision after the map is saved. When the position entity's map_revision changes, the panel loads the map and work areas again."""
    if not revision:
        return
    entries = hass.data.get(DOMAIN) or {}
    for runtime in entries.values():
        if not isinstance(runtime, dict):
            continue
        coordinator = runtime.get("coordinator")
        devices = getattr(coordinator, "devices", None)
        if coordinator is None or not isinstance(devices, dict) or device_id not in devices:
            continue
        store = coordinator.ensure_device_store(device_id)
        if store.get("cloud_map_revision") == revision:
            return
        store["cloud_map_revision"] = revision
        coordinator.async_notify_entities(device_id)


def _start_cloud_work_map_refresh(
    hass, safe_id: str, *, announce_if_unchanged: bool = True
) -> None:
    _REFRESHING.add(safe_id)

    async def _run() -> None:
        try:
            await async_refresh_cloud_work_map(
                hass, safe_id, announce_if_unchanged=announce_if_unchanged
            )
        except Exception:
            _LOGGER.warning("Cloud map refresh failed for %s", safe_id, exc_info=True)
        finally:
            _REFRESHING.discard(safe_id)
            # The in-flight query may still be using the token that just expired.
            if safe_id in _REFRESH_AGAIN and cloud_sdk_for_device(hass, safe_id) is not None:
                _REFRESH_AGAIN.discard(safe_id)
                _start_cloud_work_map_refresh(hass, safe_id)
            else:
                _REFRESH_AGAIN.discard(safe_id)

    hass.async_create_task(_run(), name=f"mammotion_cloud_map_{safe_id}")


def schedule_cloud_work_map_refresh(
    hass, device_id: str, *, announce_if_unchanged: bool = True
) -> None:
    """Line up the cloud map in the background. It does not take the open-map request, so a slow network does not block the panel."""
    safe_id = _safe_device_id(device_id)
    if safe_id is None:
        return
    if cloud_sdk_for_device(hass, safe_id) is None:
        _LOGGER.info("Work map refresh skipped for %s: no cloud SDK", safe_id)
        return
    if safe_id in _REFRESHING:
        _REFRESH_AGAIN.add(safe_id)
        _LOGGER.info("Work map refresh already running for %s; will query again", safe_id)
        return
    _start_cloud_work_map_refresh(
        hass, safe_id, announce_if_unchanged=announce_if_unchanged
    )
