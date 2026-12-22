"""Expose SDK-normalized Mammotion map geometry to the HA frontend."""

from __future__ import annotations

import logging

from aiohttp import web
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.core import HomeAssistant
from robotmower_sdk.transport.local.map_data import (
    cloud_map_absent,
    load_map_data,
    local_maps_cleared,
)

from .cloud_work_map import cloud_sdk_for_device, schedule_cloud_work_map_refresh
from .const import DOMAIN
from .data_paths import maps_dir

_LOGGER = logging.getLogger(__name__)


class MammotionMapView(HomeAssistantView):
    url = f"/api/{DOMAIN}/map"
    name = f"{DOMAIN}:map"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        maps_root = maps_dir(hass)
        device_id = request.query.get("device_id") or None
        # Read the map on disk first. The cloud query and download run in the background, so a slow or failed network does not block this response.
        # The same mower can have both a cloud integration and a LAN integration. The panel sends connection_mode so the LAN path does not follow the cloud rules.
        requested_mode = (request.query.get("connection_mode") or "").strip().lower()
        has_cloud = bool(device_id and cloud_sdk_for_device(hass, device_id) is not None)
        if requested_mode == "local":
            cloud = False
        elif requested_mode == "cloud":
            cloud = has_cloud
        else:
            cloud = has_cloud
        prefer = "backup_nav" if cloud else None
        data = await hass.async_add_executor_job(
            lambda: load_map_data(maps_root, device_id, prefer=prefer)
        )
        if isinstance(data, dict) and not data.get("available") and device_id:
            device_dir = maps_root / str(device_id)
            # A failed query still returns available=false and the panel keeps the old map. cleared is set only when the vehicle has explicitly reported no map.
            # Both checks read a small json file, so they run in the executor: a file read on the loop is flagged by Home Assistant and blocks every other request.
            cleared = await hass.async_add_executor_job(
                cloud_map_absent if cloud else local_maps_cleared, device_dir
            )
            if cleared:
                data = {**data, "cleared": True}
        _LOGGER.debug(
            "Map request device=%s mode=%s cloud=%s available=%s",
            device_id,
            requested_mode or "(default)",
            cloud,
            bool(isinstance(data, dict) and data.get("available")),
        )
        if cloud:
            # Disk already has the map this response returns. Do not bump the
            # revision, or the panel will request it again and query the cloud twice.
            schedule_cloud_work_map_refresh(
                hass,
                device_id,
                announce_if_unchanged=not bool(
                    isinstance(data, dict) and data.get("available")
                ),
            )
        return self.json(data, headers={"Cache-Control": "no-store"})


def register_map_view(hass: HomeAssistant) -> None:
    key = f"{DOMAIN}_map_view"
    if hass.data.get(key) or not getattr(hass, "http", None):
        return
    hass.http.register_view(MammotionMapView())
    hass.data[key] = True
