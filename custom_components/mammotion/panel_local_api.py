"""Panel HTTP API: cached bound devices (GET only; switch via HA service)."""

from __future__ import annotations

import logging

from aiohttp import web
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from robotmower_sdk import event_name
from robotmower_sdk.core.exceptions import AuthenticationError

from .cloud_env import active_cloud
from .const import (
    CONF_LOCAL_DEVICE_ID,
    CONNECTION_MODE_LOCAL,
    DOMAIN,
    connection_mode_from_data,
)
from .error_codes import describe_error
from .panel_local_devices import (
    async_panel_bound_device_rows_with_reachability,
    async_probe_panel_local_host_detail,
    async_refresh_panel_bound_devices,
    panel_bound_device_rows_for_entry,
    panel_row_by_key,
    resolve_mammotion_config_entry,
)

from .reauth import async_request_reauth
from .service_permissions import require_local_ipv4
from .work_parameters import async_reset_panel_knife_heights

_LOGGER = logging.getLogger(__name__)


async def _auth_expired_response(hass: HomeAssistant, entry, reason: str) -> web.Response:
    """Token rejected by the cloud or the mower: ask for sign-in and jump the panel to it.

    401 is the panel's cue to show the sign-in page at once instead of waiting for the
    reauth flow event, which arrives only after Home Assistant has created the flow.
    """
    await async_request_reauth(hass, entry, reason=reason)
    return web.json_response(
        {"code": "auth_expired", "message": "Authentication expired"},
        status=401,
        headers={"Cache-Control": "no-store"},
    )


class MammotionPanelLocalDevicesView(HomeAssistantView):
    """GET bound mowers cached at integration setup (no Open API on each open)."""

    url = f"/api/{DOMAIN}/panel/local_devices"
    name = f"{DOMAIN}:panel_local_devices"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        entry = resolve_mammotion_config_entry(hass, request.query.get("entry_id"))
        if entry is None:
            return self.json_message("No Mammotion config entry", status_code=404)
        # probe=1: block on TCP (legacy). Default probe=0: cached rows only; panel probes per row.
        probe_raw = str(request.query.get("probe") or "0").strip().lower()
        refresh_raw = str(request.query.get("refresh") or "0").strip().lower()
        if refresh_raw in ("1", "true", "yes"):
            # Refreshing the dialog has to fetch the account's bound devices again. On failure the list already shown is left as it is.
            entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}
            sdk = entry_data.get("sdk")
            if sdk is None:
                return self.json_message("Mammotion is not ready", status_code=503)
            try:
                await async_refresh_panel_bound_devices(
                    hass, entry, sdk, required=True
                )
            except AuthenticationError:
                # The account token is gone. Refreshing again cannot help; the user has to sign in.
                return await _auth_expired_response(
                    hass, entry, "panel_bound_devices_refresh"
                )
            except Exception:
                _LOGGER.warning(
                    "Panel bound-device refresh failed for %s",
                    entry.entry_id,
                    exc_info=True,
                )
                return self.json_message(
                    "Failed to refresh bound devices", status_code=502
                )
            devices = panel_bound_device_rows_for_entry(hass, entry)
            if connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL and devices:
                # Connect mowers that became connectable and drop those that no longer
                # are. In the background: connecting can take a while per mower, and the
                # list returns now with each mower's state.
                from .local_fleet import async_reconcile_local_devices
                from .panel_local_devices import LOCAL_QUERY_FRESH_KEY

                entry.async_create_background_task(
                    hass,
                    async_reconcile_local_devices(
                        hass,
                        entry,
                        devices,
                        allow_remove=bool(entry_data.get(LOCAL_QUERY_FRESH_KEY)),
                    ),
                    f"{DOMAIN}_{entry.entry_id}_local_reconcile",
                )
            elif devices:
                # Cloud mode: setup created entities only for mowers that were online.
                # The refresh above just re-read every mower's details, so register the
                # ones that came online since. In the background: entity creation for a
                # whole fleet must not hold the dialog.
                from .platform_registry import async_register_online_device_entities

                entry.async_create_background_task(
                    hass,
                    async_register_online_device_entities(hass, entry),
                    f"{DOMAIN}_{entry.entry_id}_online_entities",
                )
        elif probe_raw in ("1", "true", "yes"):
            devices = await async_panel_bound_device_rows_with_reachability(
                hass, entry
            )
        else:
            devices = panel_bound_device_rows_for_entry(hass, entry)
        if devices is not None:
            # A mower disabled in Home Assistant is hidden here exactly like the cloud
            # switch list hides it. The row stays in the cached list (so reconcile still
            # closes its session) but must not come back with a live "Connected" badge.
            devices = [row for row in devices if not row.get("ha_disabled")]
            if connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL:
                # A firmware without Local Access can never open a session in Local mode,
                # so the dialog does not offer it at all. The row stays in the cached list:
                # reconcile and remove_unconnected_devices still need it to clean up.
                devices = [
                    row
                    for row in devices
                    if not row.get("local_firmware_unsupported")
                ]
        payload = {
            "entry_id": entry.entry_id,
            "connection_mode": connection_mode_from_data(entry.data),
            "current_device_id": entry.data.get(CONF_LOCAL_DEVICE_ID),
            "integration_device_url": active_cloud().integration_device_url,
            "devices": devices or [],
            "candidates": devices or [],
            "stale": devices is None,
        }
        return self.json(payload, headers={"Cache-Control": "no-store"})


def _bound_device_name(hass: HomeAssistant, entry_id: object, key: object) -> str | None:
    """Device name of the bound-device row with this key, or None."""
    row_key = str(key or "").strip()
    if not row_key:
        return None
    entry = resolve_mammotion_config_entry(hass, str(entry_id or "") or None)
    if entry is None:
        return None
    row = panel_row_by_key(panel_bound_device_rows_for_entry(hass, entry) or [], row_key)
    if row is None:
        return None
    return str(row.get("device_name") or "") or None


class MammotionPanelLocalProbeView(HomeAssistantView):
    """POST: would the mower at this host admit HA? (TCP 7681 + the mower's own check).

    Used after the user edits an IP in the switch dialog. ``reason`` says why not,
    e.g. "subnet_mismatch" when HA and the mower are on different networks.
    """

    url = f"/api/{DOMAIN}/panel/local_probe"
    name = f"{DOMAIN}:panel_local_probe"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        try:
            body = await request.json()
        except Exception:
            return self.json_message("Invalid JSON body", status_code=400)
        host = str(body.get("host") or "").strip()
        if not host:
            return self.json_message("Missing host", status_code=400)
        # Security: any logged-in user can call this, so a host name would make HA resolve
        # and connect to whatever the caller names. Switching only accepts an IPv4 literal
        # (switch_local_device), so probing a name could never lead to a usable mower anyway.
        try:
            require_local_ipv4(host)
        except ServiceValidationError:
            return self.json_message("Host must be an IPv4 address", status_code=400)
        hass: HomeAssistant = request.app[KEY_HASS]
        # Client certificates are cached per mower name. Without the name the probe can
        # only check TCP 7681, which still answers for a mower on another subnet, so the
        # dialog showed it as reachable. The panel sends the row key; the name is looked
        # up from the bound-device rows here instead of taken from the request, because
        # it selects a folder under .storage. No key / unknown key keeps the TCP-only result.
        device_name = _bound_device_name(hass, body.get("entry_id"), body.get("key"))
        reachable, reason = await async_probe_panel_local_host_detail(
            host, hass, device_name
        )
        return self.json({"host": host, "reachable": reachable, "reason": reason})


class MammotionPanelResetKnifeHeightView(HomeAssistantView):
    """POST: each time the Mammotion panel opens, set the Luba knife height back to the median of its range."""

    url = f"/api/{DOMAIN}/panel/reset_knife_height"
    name = f"{DOMAIN}:panel_reset_knife_height"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        await async_reset_panel_knife_heights(hass)
        return self.json({"ok": True}, headers={"Cache-Control": "no-store"})


class MammotionErrorDescriptionsView(HomeAssistantView):
    """Resolve compact error-code history for the panel's current language."""

    url = f"/api/{DOMAIN}/error_descriptions"
    name = f"{DOMAIN}:error_descriptions"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        language = str(request.query.get("language") or hass.config.language or "en").split("-")[0]
        codes = []
        for raw in str(request.query.get("codes") or "").split(",")[:20]:
            raw = raw.strip()
            if raw.isdigit():
                codes.append(raw)
        descriptions = {}
        events = {}
        for code in dict.fromkeys(codes):
            numeric = int(code)
            # 1201/1302/1303 exist in both tables. Job events must not use the fault wording.
            name = event_name(numeric, language)
            if name:
                events[code] = name
            detail = describe_error(numeric, language) or {}
            if not detail and name:
                detail = {"description": name}
            descriptions[code] = detail
        return self.json({
            "language": language,
            "descriptions": descriptions,
            "events": events,
        }, headers={"Cache-Control": "no-store"})


def _cloud_config_entry(hass: HomeAssistant):
    """The current cloud integration. Local mode does not have this switch list."""
    return next(
        (
            item
            for item in hass.config_entries.async_entries(DOMAIN)
            if connection_mode_from_data(item.data) != CONNECTION_MODE_LOCAL
        ),
        None,
    )


def _switch_model_support(support_map, device_name: str) -> str:
    """When no saved query exists, a mower that already has entities is treated as supported, so opening the switch dialog does not mark every row unknown."""
    from .config_flow import model_support_state

    if support_map is None:
        return "yes"
    return model_support_state(support_map, device_name)


def _switch_local_access(enabled_map, device_name: str) -> bool | None:
    """Local Access on/off for one mower from the stored query; None when unknown.

    The Cloud switch dialog tags a mower that still has Local Access on: in Cloud mode
    its local WebSocket service stays exposed for nothing (spec 4.2). Unknown shows no tag.
    """
    if not isinstance(enabled_map, dict) or device_name not in enabled_map:
        return None
    return bool(enabled_map[device_name])


def _switch_display_nickname(device) -> str:
    """Account nickname for the switch row. Empty when the account has none."""
    from .utils import normalize_nickname_display

    return normalize_nickname_display(getattr(device, "nickname", None)) or ""


def _switch_row_model_support(support_map, device_name: str) -> str:
    """Model support for one mower the switch dialog may list as an extra row.

    ``model_support_state`` answers "yes" for any name the query result does not know,
    which is right for a mower that already has entities but wrong here: the account
    name could not be resolved, so nothing was checked and an unsupported model would be
    drawn as usable. A row that cannot be named is "unknown" and the dialog drops it.
    """
    if not device_name:
        return "unknown"
    return _switch_model_support(support_map, device_name)


def _switch_account_identity(discovered) -> tuple[dict[str, str], dict[str, str]]:
    """Account name and nickname per device id, from the list fetched by this refresh.

    The registered device object is the first choice, but a mower picked up from an SSE
    bind or kept from an older add can sit in ``coordinator.devices`` without a name.
    The account list always carries one, so it fills that hole; without it the dialog
    would draw the row with the raw device id.
    """
    names: dict[str, str] = {}
    nicknames: dict[str, str] = {}
    for device in discovered or []:
        device_id = str(getattr(device, "device_id", "") or "")
        if not device_id:
            continue
        names[device_id] = str(getattr(device, "device_name", "") or "")
        nicknames[device_id] = _switch_display_nickname(device)
    return names, nicknames


def _switch_row_identity(device_id, device, names, nicknames) -> tuple[str, str]:
    """Name and nickname for one row: the registered device first, then the account list."""
    key = str(device_id)
    name = str(getattr(device, "device_name", "") or "") if device is not None else ""
    if not name:
        name = names.get(key, "")
    nickname = _switch_display_nickname(device) if device is not None else ""
    if not nickname:
        nickname = nicknames.get(key, "")
    return name, nickname


def _cloud_status_devices(
    coordinator, support_map, saved: dict, enabled_map=None
) -> list[dict]:
    """Each row of the switch dialog: status and online come from the saved result, and the model comes from the query already stored."""
    devices = []
    for device_id, device in coordinator.devices.items():
        row = saved.get(str(device_id)) or {}
        device_name = str(getattr(device, "device_name", "") or "")
        online = row.get("online")
        devices.append(
            {
                "device_id": str(device_id),
                # Tri-state: None means the saved result has no answer for this mower, so
                # the panel falls back to the live entity state instead of painting an
                # unknown mower as offline (DCM-4841 / DCM-4840).
                "online": online if isinstance(online, bool) else None,
                # Same tri-state as online: "unknown" is truthy and would shadow the
                # live status in the panel, so an absent saved status is None.
                "main_status": str(row.get("status")) if row.get("status") else None,
                # Cloud mode creates entities only for mowers that are online, so a mower
                # that stayed offline has no entity group and the switch dialog has no
                # name to draw its row with. The account name comes from here instead.
                "device_name": device_name,
                "nickname": _switch_display_nickname(device),
                "model_support": _switch_model_support(support_map, device_name),
                "local_access": _switch_local_access(enabled_map, device_name),
            }
        )
    return devices


class MammotionPanelCloudStatusView(HomeAssistantView):
    """GET the status saved when the mower was chosen. No cloud call when it exists."""

    url = f"/api/{DOMAIN}/panel/cloud_status"
    name = f"{DOMAIN}:panel_cloud_status"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        entry = _cloud_config_entry(hass)
        if entry is None:
            return self.json_message("No Mammotion cloud entry", status_code=404)
        coordinator = (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get(
            "coordinator"
        )
        if coordinator is None:
            return self.json_message("Mammotion is not ready", status_code=503)
        from .config_flow import (
            store_cloud_device_status,
            stored_cloud_device_status,
            stored_ha_local_query,
        )

        saved = stored_cloud_device_status(entry.data)
        if saved is None:
            # An integration added earlier has no status from that time. Fill it in once with the same rule. Later opens only read this copy.
            saved = await coordinator.async_collect_cloud_device_status()
            store_cloud_device_status(hass, entry, saved)
            coordinator.apply_cloud_device_status(saved)
            saved = stored_cloud_device_status(entry.data) or saved
        saved_query = stored_ha_local_query(entry.data)
        support_map = None if saved_query is None else saved_query[2]
        enabled_map = None if saved_query is None else saved_query[0]
        return self.json(
            {
                "devices": _cloud_status_devices(
                    coordinator, support_map, saved, enabled_map
                )
            },
            headers={"Cache-Control": "no-store"},
        )


class MammotionPanelCloudStatusRefreshView(HomeAssistantView):
    """POST a fresh online/work status for the cloud mower switch dialog."""

    url = f"/api/{DOMAIN}/panel/cloud_status/refresh"
    name = f"{DOMAIN}:panel_cloud_status_refresh"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        entry = _cloud_config_entry(hass)
        if entry is None:
            return self.json_message("No Mammotion cloud entry", status_code=404)
        coordinator = (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get(
            "coordinator"
        )
        if coordinator is None:
            return self.json_message("Mammotion is not ready", status_code=503)
        # The panel retry button and the switch dialog can fire this together.
        # Each run fans out to one device list plus details and plans for every
        # mower, so a second run while the first is still going is pure
        # duplicate cloud traffic. Tell the caller it is already running.
        refresh_lock = coordinator._cloud_status_refresh_lock
        if refresh_lock.locked():
            return self.json_message(
                "Device status refresh already in progress", status_code=202
            )
        async with refresh_lock:
            return await self._post_locked(hass, entry, coordinator)

    async def _post_locked(self, hass, entry, coordinator):
        """Run one refresh. Split out so the whole fan-out sits under the lock."""
        from .config_flow import (
            async_refresh_stored_ha_local_query,
            cloud_status_from_refresh_row,
            store_cloud_device_status,
            stored_ha_local_query,
        )

        # Fetch the account devices first, then look up models. Details and plans are requested only for mowers this result marks as supported.
        try:
            discovered = await coordinator.async_list_account_mowers(required=True)
        except AuthenticationError:
            return await _auth_expired_response(
                hass, entry, "panel_cloud_status_refresh"
            )
        except Exception:
            # A failed account-list request must not come back as 200 with the old
            # rows: the panel would say the refresh succeeded while a newly bound
            # mower never appears (DCM-4824). The local refresh path fails the same way.
            _LOGGER.warning(
                "Cloud device list refresh failed for %s", entry.entry_id
            )
            return self.json_message(
                "Failed to reload the account device list", status_code=502
            )
        enabled_map, _reasons, support_map = await async_refresh_stored_ha_local_query(
            hass, entry, coordinator.sdk
        )
        if not isinstance(support_map, dict):
            saved_query = stored_ha_local_query(entry.data)
            support_map = None if saved_query is None else saved_query[2]
            enabled_map = None if saved_query is None else saved_query[0]
        try:
            payload = await coordinator.async_refresh_device_status(
                discovered, support_map
            )
        except AuthenticationError:
            return await _auth_expired_response(
                hass, entry, "panel_cloud_status_refresh"
            )
        except Exception:
            _LOGGER.warning(
                "Cloud device status refresh failed for %s",
                entry.entry_id,
                exc_info=True,
            )
            return self.json_message(
                "Failed to refresh device status", status_code=502
            )
        rows = payload.setdefault("devices", [])
        # A mower with no entity group has no name in the panel, so every row needs the
        # account name even though the status refresh itself only returns id and status.
        account_names, account_nicknames = _switch_account_identity(discovered)
        seen: set[str] = set()
        for row in rows:
            if not isinstance(row, dict):
                continue
            device_id = str(row.get("device_id") or "")
            seen.add(device_id)
            name, nickname = _switch_row_identity(
                device_id,
                coordinator.devices.get(device_id),
                account_names,
                account_nicknames,
            )
            row["device_name"] = name
            row["nickname"] = nickname
            row["model_support"] = _switch_row_model_support(support_map, name)
            row["local_access"] = _switch_local_access(enabled_map, name)
        for device_id, device in coordinator.devices.items():
            if str(device_id) in seen:
                continue
            name, nickname = _switch_row_identity(
                device_id, device, account_names, account_nicknames
            )
            rows.append(
                {
                    "device_id": str(device_id),
                    # Same as the stored-status rows: a mower without entities needs the
                    # account name here or the dialog cannot label its row.
                    "device_name": name,
                    "nickname": nickname,
                    "model_support": _switch_row_model_support(support_map, name),
                    "local_access": _switch_local_access(enabled_map, name),
                }
            )
        # Status from a refresh replaces the copy saved when the device was added. A mower whose details were not read this time keeps its previous status.
        from .config_flow import stored_cloud_device_status as _stored_status

        status_rows = dict(_stored_status(entry.data) or {})
        for row in rows:
            if not isinstance(row, dict):
                continue
            device_id = str(row.get("device_id") or "")
            if not device_id:
                continue
            if "main_status" not in row and "online" not in row:
                kept = status_rows.get(device_id)
                if kept:
                    row["online"] = kept["online"]
                    row["main_status"] = kept["status"]
                continue
            judged = cloud_status_from_refresh_row(row)
            status_rows[device_id] = judged
            row["online"] = judged["online"]
            row["main_status"] = judged["status"]
        store_cloud_device_status(hass, entry, status_rows)
        return self.json(
            payload,
            headers={"Cache-Control": "no-store"},
        )


class MammotionPanelCloudFocusView(HomeAssistantView):
    """POST: load network, plans, and job reports for the selected cloud mower."""

    url = f"/api/{DOMAIN}/panel/cloud_focus"
    name = f"{DOMAIN}:panel_cloud_focus"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app[KEY_HASS]
        try:
            body = await request.json()
        except Exception:
            return self.json_message("Invalid JSON body", status_code=400)
        device_id = str(body.get("device_id") or "").strip()
        if not device_id:
            return self.json_message("Missing device_id", status_code=400)
        coordinator = None
        for item in hass.config_entries.async_entries(DOMAIN):
            if connection_mode_from_data(item.data) == CONNECTION_MODE_LOCAL:
                continue
            coordinator = (hass.data.get(DOMAIN, {}).get(item.entry_id) or {}).get(
                "coordinator"
            )
            if coordinator is not None:
                break
        if coordinator is None:
            return self.json_message("Mammotion is not ready", status_code=503)
        if device_id not in coordinator.devices:
            return self.json_message("Unknown device", status_code=404)
        try:
            await coordinator.async_ensure_cloud_device_view(device_id)
        except AuthenticationError:
            return await _auth_expired_response(
                hass, coordinator.config_entry, "panel_cloud_focus"
            )
        except Exception:
            _LOGGER.warning(
                "Cloud focus load failed for %s", device_id, exc_info=True
            )
            return self.json_message("Failed to load the selected mower", status_code=502)
        return self.json({"ok": True}, headers={"Cache-Control": "no-store"})


def register_panel_local_api(hass: HomeAssistant) -> None:
    key = f"{DOMAIN}_panel_local_api"
    if hass.data.get(key) or not getattr(hass, "http", None):
        return
    hass.http.register_view(MammotionPanelLocalDevicesView())
    hass.http.register_view(MammotionPanelLocalProbeView())
    hass.http.register_view(MammotionPanelResetKnifeHeightView())
    hass.http.register_view(MammotionErrorDescriptionsView())
    hass.http.register_view(MammotionPanelCloudStatusView())
    hass.http.register_view(MammotionPanelCloudStatusRefreshView())
    hass.http.register_view(MammotionPanelCloudFocusView())
    hass.data[key] = True
