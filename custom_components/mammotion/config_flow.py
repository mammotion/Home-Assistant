"""Config flow for Mammotion SDK integration."""
from __future__ import annotations

import asyncio
import ipaddress
import json
import logging
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import zeroconf as ha_zeroconf
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import config_entry_oauth2_flow, selector, translation
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.http import current_request
from .exceptions import as_config_error
from .mdns_probe import async_query_mower
from .sdk_bootstrap import ensure_local_sdk_path

ensure_local_sdk_path()

from robotmower_sdk import (
    MammotionSDK,
    local_host_from_oauth_payload,
)
from robotmower_sdk.config import bearer_json_headers, resolve_cloud_environment
from robotmower_sdk.transport.local import (
    discover_lan_mower_hosts,
    local_ipv4_prefixes,
)
from zeroconf import (
    DNSOutgoing,
    DNSQuestion,
    DNSQuestionType,
    IPVersion,
    ServiceStateChange,
)
from zeroconf.asyncio import AsyncServiceBrowser, AsyncServiceInfo
from zeroconf.const import _CLASS_IN, _FLAGS_QR_QUERY, _MDNS_PORT, _TYPE_PTR

from .const import (
    AUTH_TYPE_OAUTH_PKCE,
    CONF_CONNECTION_MODE,
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_CLIENT_IP,
    CONF_LOCAL_DEVICE_REGISTRY,
    CONF_LOCAL_MANUAL_SETUP,
    CONNECTION_MODE_CLOUD,
    CONNECTION_MODE_LOCAL,
    DEFAULT_LOCAL_PORT,
    DOMAIN,
    connection_mode_from_data,
)
from .cloud_env import active_cloud
from .oauth import create_oauth_implementation
from .reauth import async_clear_reauth_pending
from .runtime_local import (
    async_cached_local_tls,
    async_clear_local_certs,
    async_drop_local_cert,
    async_local_tls_config,
    local_cert_rejected,
)
from .utils import normalize_nickname_display
from .options_menu import (
    MENU_OPTIONS as OPTIONS_MENU_OPTIONS,
    OptionsMenuMixin,
    account_switched,
    async_clear_local_data,
    local_data_targets,
    signed_in_entry_data,
)

_LOGGER = logging.getLogger(__name__)
_LOCAL_MDNS_TYPE = "_mammotion-ha._tcp.local."
_UNNAMED_LOCAL_DEVICE = "Mammotion device"
# mDNS only supplements the address: a reply usually arrives within 1s, and a timeout is
# dropped at once so sign-in and panel refresh are not held up.
MDNS_HOST_TIMEOUT = 2.0
# Local validation probes check TCP 7681 first with this short budget. A mower that
# is powered off would otherwise hold the full 15s WSS wait before reporting failure.
LOCAL_PROBE_TCP_TIMEOUT_SECONDS = 2.0


def ha_lan_scan_prefixes(client_ip: str | None = None) -> list[str]:
    """Return /24 prefixes from HA LAN IP (explicit ``local_client_ip`` or auto)."""
    raw = (client_ip or "").strip()
    if raw:
        parts = raw.split(".")
        if len(parts) == 4 and all(part.isdigit() for part in parts):
            return [".".join(parts[:3])]
    return list(local_ipv4_prefixes())


def _detail_network_summary(details: Mapping[str, Any] | None) -> dict[str, Any]:
    """Extract LAN-related fields from a device-details payload for scan logs."""
    if not isinstance(details, dict):
        return {}
    network = details.get("network")
    network = network if isinstance(network, dict) else {}
    keys = (
        "wifiIp",
        "wifiIP",
        "localIp",
        "lanIp",
        "ip",
        "localHost",
        "wifiSsid",
        "wifiSSID",
        "ssid",
        "usedNet",
        "wifiEnable",
    )
    summary: dict[str, Any] = {}
    for key in keys:
        value = details.get(key)
        if value not in (None, ""):
            summary[key] = value
    if details.get("online") not in (None, ""):
        summary["online"] = details.get("online")
    for key in (
        "wifiIp",
        "wifiIP",
        "localIp",
        "lanIp",
        "ip",
        "wifiSsid",
        "ssid",
        "usedNetwork",
    ):
        value = network.get(key)
        if value not in (None, ""):
            summary[f"network.{key}"] = value
    host = local_host_from_oauth_payload(details)
    if host:
        summary["resolved_lan_host"] = host
    return summary


def _seed_account_hosts_from_devices(
    account_hosts: dict[str, str], devices: list[Any]
) -> list[Any]:
    """Use Open API list-row localHost/wifiIp first; detail fetch only when missing."""
    needs_details: list[Any] = []
    for device in devices:
        device_id = str(getattr(device, "device_id", "") or "").strip()
        if not device_id:
            continue
        host = str(getattr(device, "local_host", "") or "").strip()
        # An address already resolved by mDNS wins; the row's localHost does not overwrite it.
        if host and device_id not in account_hosts:
            account_hosts[device_id] = host
        elif not host:
            needs_details.append(device)
    return needs_details


def _ha_local_enabled_value(raw: Any) -> int | None:
    """The switch accepts only 0 / 1. Any other value is not treated as off."""
    if raw is True:
        return 1
    if raw is False:
        return 0
    if isinstance(raw, int) and raw in (0, 1):
        return raw
    if isinstance(raw, str) and raw.strip() in {"0", "1"}:
        return int(raw.strip())
    return None


def _ha_local_enabled_map(payload: Any) -> dict[str, int] | None:
    """Parse ``POST /v1/ha/local-network/query``. Return None on failure and {} for an empty list."""
    if not isinstance(payload, dict) or payload.get("code") not in (0, None):
        return None
    data = payload.get("data")
    if not isinstance(data, list):
        return None
    enabled: dict[str, int] = {}
    for row in data:
        if not isinstance(row, dict):
            continue
        name = str(row.get("deviceName") or "").strip()
        flag = _ha_local_enabled_value(row.get("enabled"))
        if not name or flag is None:
            continue
        enabled[name.casefold()] = flag
    return enabled


# Whether the model is supported. enabled is the local-access switch; the cloud list ignores it.
_MODEL_SUPPORT_KEYS = (
    "modelSupport",
    "modelSupported",
    "model_support",
    "supportModel",
    "support",
    "supported",
    "haSupport",
    "productSupport",
    "deviceSupport",
)


def _ha_local_model_support_value(raw: Any) -> bool | None:
    """The model-support field accepts only a boolean and 0/1. Unrecognized values fall through to failReason."""
    flag = _ha_local_enabled_value(raw)
    if flag is not None:
        return flag == 1
    if not isinstance(raw, str):
        return None
    text = raw.strip().casefold()
    if text in {"true", "yes", "supported", "support", "支持"}:
        return True
    if text in {"false", "no", "unsupported", "not supported", "不支持"}:
        return False
    return None


# Words that tie an "unsupported" failReason to the firmware rather than the product.
# The cloud uses the same failReason field for "产品不支持" and "固件版本不支持"; only the
# first is a model verdict. A firmware reason means the product itself is supported, so
# cloud mode keeps the mower (entities, details, switch dialog, settings table), and
# Local mode still blocks it through local_fleet / enabled=0.
_FIRMWARE_REASON_MARKERS_ZH = ("固件", "版本", "升级")
_FIRMWARE_REASON_MARKERS_EN = ("firmware", "version", "upgrade", "ota")


def _reason_means_unsupported(reason: str) -> bool:
    """Any "not supported" wording, product or firmware alike."""
    text = reason.casefold()
    return "不支持" in reason or "unsupported" in text or "not support" in text


def fail_reason_means_firmware_unsupported(reason: str) -> bool:
    """"Not supported" because of the firmware (e.g. 固件版本不支持), not the product."""
    if not reason or not _reason_means_unsupported(reason):
        return False
    text = reason.casefold()
    return any(word in reason for word in _FIRMWARE_REASON_MARKERS_ZH) or any(
        word in text for word in _FIRMWARE_REASON_MARKERS_EN
    )


def _fail_reason_means_model_unsupported(reason: str) -> bool:
    """Treat only "model/device not supported" as unsupported. Other failure reasons are not a model verdict.

    Firmware-unsupported reasons are excluded: the product is supported, only the
    installed firmware lacks Local Access, which says nothing about cloud mode.
    """
    return _reason_means_unsupported(reason) and not fail_reason_means_firmware_unsupported(
        reason
    )


def _ha_local_model_support_map(payload: Any) -> dict[str, bool] | None:
    """Read whether the model is supported from the same query. Return None on failure and {} for an empty list.

    Use an explicit field when the row has one. Without one, record False only when failReason means unsupported; otherwise record True.
    """
    if not isinstance(payload, dict) or payload.get("code") not in (0, None):
        return None
    data = payload.get("data")
    if not isinstance(data, list):
        return None
    supported: dict[str, bool] = {}
    logged_keys = False
    for row in data:
        if not isinstance(row, dict):
            continue
        # When field names fall outside the agreed set, use this log to check the real response. Values may contain device names, so values are not logged.
        if not logged_keys:
            _LOGGER.info(
                "HA local query row keys=%s",
                sorted(str(key) for key in row),
            )
            logged_keys = True
        name = str(row.get("deviceName") or "").strip()
        if not name:
            continue
        explicit: bool | None = None
        for key in _MODEL_SUPPORT_KEYS:
            if key not in row:
                continue
            explicit = _ha_local_model_support_value(row.get(key))
            if explicit is not None:
                break
        if explicit is not None:
            supported[name.casefold()] = explicit
            continue
        reason = str(row.get("failReason") or row.get("fail_reason") or "").strip()
        supported[name.casefold()] = not _fail_reason_means_model_unsupported(reason)
    return supported


def model_support_state(
    support_by_name: Mapping[str, bool] | None, device_name: str
) -> str:
    """yes / no / unknown. A failed query is unknown and must not be treated as model support."""
    if support_by_name is None:
        return "unknown"
    if support_by_name.get(str(device_name or "").strip().casefold()) is False:
        return "no"
    return "yes"


def ha_local_query_payload(
    enabled: Mapping[str, int] | None,
    reasons: Mapping[str, str] | None,
    model_support: Mapping[str, bool] | None,
) -> dict[str, Any]:
    """Result of the one ``/v1/ha/local-network/query`` made at selection time, shared later by startup and the switch dialog."""
    return {
        "enabled": {str(key): int(value) for key, value in (enabled or {}).items()},
        "reasons": {str(key): str(value) for key, value in (reasons or {}).items() if value},
        "model_support": {
            str(key): bool(value) for key, value in (model_support or {}).items()
        },
    }


def stored_ha_local_query(
    data: Mapping[str, Any],
) -> tuple[dict[str, int], dict[str, str], dict[str, bool]] | None:
    """Read the query stored at selection time. Return None when that data is absent; callers must not treat the absence as a failure."""
    raw = data.get("ha_local_query")
    if not isinstance(raw, dict) or not isinstance(raw.get("model_support"), dict):
        return None
    enabled: dict[str, int] = {}
    for key, value in (raw.get("enabled") or {}).items():
        if isinstance(value, bool):
            enabled[str(key)] = 1 if value else 0
        elif value in (0, 1):
            enabled[str(key)] = int(value)
    reasons = {
        str(key): str(value)
        for key, value in (raw.get("reasons") or {}).items()
        if value
    }
    support = {
        str(key): bool(value)
        for key, value in raw["model_support"].items()
    }
    return enabled, reasons, support


async def async_refresh_stored_ha_local_query(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: Any,
) -> tuple[dict[str, int] | None, dict[str, str], dict[str, bool] | None]:
    """On refresh, re-query model support and overwrite the copy stored at selection only when the query succeeds."""
    enabled, reasons, model_support = await _query_ha_local_switch(sdk)
    if isinstance(model_support, dict):
        hass.config_entries.async_update_entry(
            entry,
            data={
                **entry.data,
                "ha_local_query": ha_local_query_payload(
                    enabled, reasons, model_support
                ),
            },
        )
    return enabled, reasons, model_support


def cloud_device_status_payload(
    picker: Mapping[str, Mapping[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Status and online flag for each mower on the add list. The switch dialog keeps using this copy and does not guess again."""
    rows: dict[str, dict[str, Any]] = {}
    for item in picker.values():
        device_id = str(item.get("device_id") or "").strip()
        if not device_id:
            continue
        rows[device_id] = {
            "status": str(item.get("device_status") or "unknown"),
            "online": bool(item.get("cloud_online")),
        }
    return rows


def stored_cloud_device_status(
    data: Mapping[str, Any],
) -> dict[str, dict[str, Any]] | None:
    """Read the per-mower status stored when the entry was added. Return None when that data is absent."""
    raw = data.get("cloud_device_status")
    if not isinstance(raw, dict) or not raw:
        return None
    rows: dict[str, dict[str, Any]] = {}
    for device_id, item in raw.items():
        if not isinstance(item, dict):
            continue
        status = str(item.get("status") or "unknown")
        online = item.get("online")
        rows[str(device_id)] = {
            "status": status,
            "online": (
                bool(online)
                if isinstance(online, bool)
                else _details_are_cloud_online(None, status)
            ),
        }
    return rows or None


def store_cloud_device_status(
    hass: HomeAssistant,
    entry: ConfigEntry,
    rows: Mapping[str, Mapping[str, Any]],
) -> None:
    """Overwrite the status the switch dialog uses. An empty result is not written, so one failure does not wipe the previous list."""
    cleaned = {
        str(device_id): {
            "status": str(item.get("status") or "unknown"),
            "online": bool(item.get("online")),
        }
        for device_id, item in rows.items()
        if isinstance(item, dict) and str(device_id).strip()
    }
    if not cleaned:
        return
    hass.config_entries.async_update_entry(
        entry,
        data={**entry.data, "cloud_device_status": cleaned},
    )


def cloud_status_from_refresh_row(row: Mapping[str, Any]) -> dict[str, Any]:
    """Details returned by a refresh; decide online with the same rule as the add list."""
    status = str(row.get("main_status") or "unknown")
    details: dict[str, Any] = {}
    if row.get("online") is True:
        details["online"] = 1
    elif row.get("online") is False:
        details["online"] = 0
    if row.get("main_status") not in (None, ""):
        details["mainStatus"] = row.get("main_status")
    return {
        "status": status,
        "online": _details_are_cloud_online(details or None, status),
    }


def cloud_devices_for_entities(
    devices: list[Any], support_by_name: Mapping[str, bool] | None
) -> list[Any]:
    """Create entities for every supported model. On query failure, do not drop devices, so one failure does not empty the account."""
    if support_by_name is None:
        return list(devices or [])
    kept: list[Any] = []
    skipped = 0
    for device in devices or []:
        name = str(getattr(device, "device_name", "") or "")
        if model_support_state(support_by_name, name) == "yes":
            kept.append(device)
        else:
            skipped += 1
    if skipped:
        _LOGGER.info("Skipped %d unsupported model(s); they will not get HA entities", skipped)
    return kept


def _ha_local_fail_reason_map(payload: Any) -> dict[str, str]:
    """Server-supplied failure reasons from the switch query. Return empty when that field is absent."""
    if not isinstance(payload, dict) or payload.get("code") not in (0, None):
        return {}
    data = payload.get("data")
    if not isinstance(data, list):
        return {}
    reasons: dict[str, str] = {}
    for row in data:
        if not isinstance(row, dict):
            continue
        name = str(row.get("deviceName") or "").strip()
        reason = str(row.get("failReason") or row.get("fail_reason") or "").strip()
        # dispatchStatus 4 ("not dispatchable") is worked out live by the query:
        # unsupported model, firmware not supported, or IoT offline right now. Any
        # other status carries the reason of an earlier failed switch, whose "offline"
        # is stale (the mower is often online again), so that one is dropped and the
        # panel can trust an offline reason it still sees.
        if reason and _reason_means_offline(reason) and not _is_live_dispatch_verdict(row):
            continue
        if name and reason:
            reasons[name.casefold()] = reason
    return reasons


# dispatchStatus of a query row the server computed live instead of a stored result.
_DISPATCH_STATUS_NOT_DISPATCHABLE = 4


def _is_live_dispatch_verdict(row: Mapping[str, Any]) -> bool:
    raw = row.get("dispatchStatus", row.get("dispatch_status"))
    try:
        return int(raw) == _DISPATCH_STATUS_NOT_DISPATCHABLE
    except (TypeError, ValueError):
        return False


async def _query_ha_local_switch(
    sdk: MammotionSDK,
) -> tuple[dict[str, int] | None, dict[str, str], dict[str, bool] | None]:
    """Query the HA switch and model support once. On failure, do not treat those two results as "all off / all unsupported"."""
    auth = getattr(sdk, "auth_manager", None)
    token = getattr(auth, "access_token", None)
    session = getattr(sdk, "session", None)
    if not token or session is None:
        return None, {}, None
    cloud = active_cloud()
    url = f"{cloud.oauth_api_url.rstrip('/')}/v1/ha/local-network/query"
    try:
        async with session.post(
            url,
            headers=bearer_json_headers(token),
            json={"clientId": cloud.pkce_client_id},
            timeout=aiohttp.ClientTimeout(total=15),
        ) as resp:
            try:
                payload = await resp.json(content_type=None)
            except (aiohttp.ContentTypeError, json.JSONDecodeError, ValueError):
                payload = None
            if resp.status >= 400:
                _LOGGER.info("HA local switch query HTTP %s url=%s", resp.status, url)
                return None, {}, None
    except (aiohttp.ClientError, asyncio.TimeoutError, TimeoutError, OSError):
        _LOGGER.info("HA local switch query failed url=%s", url, exc_info=True)
        return None, {}, None
    enabled = _ha_local_enabled_map(payload)
    if enabled is None:
        code = payload.get("code") if isinstance(payload, dict) else None
        _LOGGER.info("HA local switch query rejected url=%s code=%s", url, code)
        return None, {}, None
    return enabled, _ha_local_fail_reason_map(payload), _ha_local_model_support_map(payload)


async def _query_ha_local_enabled(sdk: MammotionSDK) -> dict[str, int] | None:
    """Query the account HA switch only once. The body carries only clientId; the server returns every configured device.

    None means the request failed. Callers must not treat every device as off.
    """
    enabled, _reasons, _model_support = await _query_ha_local_switch(sdk)
    return enabled


def _device_ha_local_blocked(
    enabled_by_name: Mapping[str, int] | None, device_name: str
) -> bool:
    """Only ``enabled=1`` counts as Local Access on.

    ``None`` means the query failed: block nothing, so one API error does not lock
    every mower. After a successful query, a mower that is missing from the result or
    has any other value is treated as off.
    """
    if enabled_by_name is None:
        return False
    return enabled_by_name.get(device_name.strip().casefold()) != 1


def _device_list_online(device: Any) -> bool:
    """Online flag carried by the Open API list row.

    Only an explicit 0/false/offline counts as offline; a missing or unrecognized value
    is treated as online so an unseen value does not skip the details request and leave
    the status as unknown.
    """
    raw = getattr(device, "online", None)
    if raw is None:
        return True
    if isinstance(raw, bool):
        return raw
    text = str(raw).strip().casefold()
    if text in {"1", "true", "online", "on"}:
        return True
    if text in {"0", "false", "offline", "off"}:
        return False
    return True


def mdns_txt_properties(info: Any) -> dict[str, str]:
    """Decode mDNS TXT properties to a plain string map for logging/matching."""
    properties = getattr(info, "properties", None) or {}
    normalized: dict[str, str] = {}
    for raw_key, raw_value in properties.items():
        key = (
            raw_key.decode("utf-8", errors="ignore")
            if isinstance(raw_key, bytes)
            else str(raw_key)
        )
        value = (
            raw_value.decode("utf-8", errors="ignore")
            if isinstance(raw_value, bytes)
            else str(raw_value)
        )
        normalized[key.strip()] = value.strip()
    return normalized


def mdns_instance_name(service_name: str) -> str:
    """Return the mower name from a `_mammotion-ha._tcp.local.` service name."""
    raw = service_name.strip().rstrip(".")
    suffix = _LOCAL_MDNS_TYPE.rstrip(".")
    if raw.casefold() == suffix.casefold():
        return ""
    marker = f".{suffix}"
    if raw.casefold().endswith(marker.casefold()):
        return raw[: -len(marker)].strip()
    return raw


def mdns_device_name(info: Any, instance: str) -> str:
    """Prefer the device nameplate from mDNS TXT properties; use the service instance name when it is missing."""
    normalized = {
        key.strip().casefold().replace("_", ""): value
        for key, value in mdns_txt_properties(info).items()
    }
    for key in ("devicename", "mowername", "name", "sn"):
        value = normalized.get(key, "")
        if value and value.casefold() not in {"mammotion", "mammotion device"}:
            return value
    return instance


def usable_ipv4_addresses(addresses: list[str]) -> list[str]:
    """Drop placeholder or unusable IPv4 answers such as 0.0.0.0."""
    usable: list[str] = []
    for ip in addresses:
        if ip.startswith(("0.", "127.", "169.254.", "224.", "255.")):
            continue
        usable.append(ip)
    return usable


def account_device_for_local(
    *,
    device_name: str,
    host: str,
    account_by_name: dict[str, Any],
    account_devices: list[Any],
    host_to_device: dict[str, Any],
) -> Any | None:
    """Match a LAN advertisement to an Open API device owned by this account."""
    named = device_name.strip()
    if named and named.casefold() != _UNNAMED_LOCAL_DEVICE.casefold():
        matched = account_by_name.get(named.casefold())
        if matched is not None:
            return matched
    matched = host_to_device.get(host)
    if matched is not None:
        return matched
    if (
        (not named or named.casefold() == _UNNAMED_LOCAL_DEVICE.casefold())
        and len(account_devices) == 1
    ):
        return account_devices[0]
    return None


async def async_local_api_reachable(
    host: str, *, port: int = DEFAULT_LOCAL_PORT, timeout: float = 2.0
) -> bool:
    """Return whether a mower's local API TCP endpoint is reachable."""
    writer: asyncio.StreamWriter | None = None
    try:
        _reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port), timeout=timeout
        )
        return True
    except (TimeoutError, OSError):
        return False
    finally:
        if writer is not None:
            writer.close()
            await writer.wait_closed()


# Probe failures without a verdict from the mower, seen after TCP 7681 already
# answered. They point at the cached client certificate rather than the network,
# unlike explicit refusals such as "subnet_mismatch", which still block the switch.
# "unreachable" is not included: probe_local_api also returns it when the TLS/WebSocket
# handshake times out (mower busy with another handshake, Wi-Fi hiccup, parallel probes),
# which says nothing about the certificate. Dropping the cache on it forced a cloud
# re-fetch and, with the cloud down, left the mower unable to connect. Such a probe now
# fails as unreachable instead of falling back to the TCP result.
_STALE_CERT_PROBE_REASONS = frozenset({"tls_failed", "closed"})

# TCP 7681 answered but the certificate checks did not run (no certificate could be
# fetched, no mTLS context, or the SDK probe errored). Router-level reachability is all
# this proves, so callers must not show it as a passing check: the settings table keeps
# "not verified". The switch dialog does not show a certificate verdict at all, because
# the probe now fetches a new certificate and asks the mower again.
PROBE_REASON_UNVERIFIED = "unverified"


def _local_cert_sdk(hass: HomeAssistant) -> Any | None:
    """Any signed-in runtime SDK of this domain.

    The client certificate store is shared per config directory and reaches the same
    cloud endpoint, so the entry that runs the probe does not have to own the mower.
    """
    for entry_data in (hass.data.get(DOMAIN) or {}).values():
        sdk = entry_data.get("sdk") if isinstance(entry_data, dict) else None
        if sdk is not None:
            return sdk
    return None


async def _probe_with_new_cert(
    hass: HomeAssistant,
    host: str,
    device_name: str | None,
    timeout: float,
) -> tuple[bool | None, str | None]:
    """Fetch a new client certificate for this mower and probe again with it.

    Returns ``(None, None)`` when no certificate could be obtained, so the caller can keep
    its TCP-only verdict instead of blaming the mower for a cloud problem.
    """
    from robotmower_sdk.transport.local import websocket_client as local_ws

    probe = getattr(local_ws, "probe_local_api", None)
    name = str(device_name or "").strip()
    sdk = _local_cert_sdk(hass)
    if probe is None or sdk is None or not name:
        return None, None
    try:
        tls = await async_local_tls_config(hass, sdk, name)
        ssl_context = await hass.async_add_executor_job(tls.ssl_context)
    except Exception as err:
        _LOGGER.info("Local probe: no new client certificate for %s (%s)", name, err)
        return None, None
    try:
        return await probe(
            async_get_clientsession(hass),
            host,
            ssl_context=ssl_context,
            connect_timeout=timeout,
        )
    except Exception:
        _LOGGER.debug(
            "Local admission probe for %s with a new certificate failed",
            host,
            exc_info=True,
        )
        return False, "unreachable"


def _probe_real_refusal(reason: str | None) -> bool:
    """True for the mower's own refusal (e.g. subnet_mismatch), not a handshake problem."""
    return (
        isinstance(reason, str)
        and reason != "unreachable"
        and reason not in _STALE_CERT_PROBE_REASONS
    )


def _probe_verdict(
    admitted: bool | None, reason: str | None, host: str
) -> tuple[bool, str | None]:
    """Dialog verdict for a probe made with a freshly fetched certificate.

    ``admitted is None`` means no certificate could be fetched, so the TCP result stands.
    A handshake that still fails with a fresh certificate is reported as unreachable:
    telling the user it was a certificate problem is not something they can act on.
    """
    if admitted is True:
        return True, None
    if admitted is None:
        return True, PROBE_REASON_UNVERIFIED
    if _probe_real_refusal(reason):
        _LOGGER.info("Local probe: mower at %s refused this Home Assistant (%s)", host, reason)
        return False, reason
    return False, "unreachable"


async def async_local_api_admits(
    hass: HomeAssistant,
    host: str,
    *,
    timeout: float = 2.0,
    device_name: str | None = None,
) -> tuple[bool, str | None]:
    """Whether the mower at ``host`` would accept this Home Assistant: (ok, reason).

    TCP 7681 alone only proves routing. A mower on another subnet still answers TCP
    and TLS, then refuses with ``subnet_mismatch``. After the TCP check this asks the
    mower itself (TLS + WebSocket, no ticket) via the SDK probe. Falls back to the
    TCP result when the SDK is older, this mower has no cached client certificate yet,
    or a live authenticated session to this host already exists (a probe must not
    disturb it).

    Certificates are per mower: the mower only accepts its own, so the probe uses the
    certificate cached for ``device_name``. Without a name (or before the first connect
    fetched one) there is nothing it would accept, and the TCP result is returned.
    """
    host = str(host or "").strip()
    if not host:
        return False, "unreachable"
    from robotmower_sdk.transport.local import websocket_client as local_ws

    # A live authenticated session already proves the mower admits HA. Check it before
    # the TCP probe: a fresh 7681 connect can fail once (mower Wi-Fi power save, ARP just
    # expired: "No route to host") while the established WebSocket keeps working, and the
    # switch dialog then showed "LAN unreachable" next to "LAN connected".
    live = getattr(local_ws, "authenticated_client_for_host", None)
    if callable(live) and live(host) is not None:
        return True, None
    if not await async_local_api_reachable(host, timeout=timeout):
        return False, "unreachable"

    probe = getattr(local_ws, "probe_local_api", None)
    if probe is None:
        return True, PROBE_REASON_UNVERIFIED
    ssl_context = None
    try:
        tls = await async_cached_local_tls(hass, device_name)
        if tls is not None:
            ssl_context = await hass.async_add_executor_job(tls.ssl_context)
    except Exception:
        _LOGGER.debug("Local probe for %s: unusable mTLS context", host, exc_info=True)
        ssl_context = None
    if ssl_context is None:
        # Without a certificate the mower refuses the handshake, so the probe could only
        # report "not verified". Fetch one and ask the mower for a real verdict.
        _LOGGER.debug(
            "Local probe for %s: no client certificate for %s; fetching one",
            host,
            device_name or "(unknown mower)",
        )
        return _probe_verdict(
            *await _probe_with_new_cert(hass, host, device_name, timeout), host
        )
    try:
        admitted, reason = await probe(
            async_get_clientsession(hass),
            host,
            ssl_context=ssl_context,
            connect_timeout=timeout,
        )
    except Exception:
        _LOGGER.debug("Local admission probe for %s failed; using TCP result", host, exc_info=True)
        return True, PROBE_REASON_UNVERIFIED
    if not admitted and reason in _STALE_CERT_PROBE_REASONS:
        # TCP 7681 answered above, yet the TLS/WebSocket probe with the cached certificate
        # failed without a verdict from the mower. Typical cause: Local Access was switched
        # off and on, the cloud re-issued the certificate, and the mower refuses the old
        # one. The probe runs before any connect, so the connect-time cleanup never fires.
        # Drop the certificate, fetch a new one and probe once more, so the dialog reports
        # the mower's real verdict instead of a certificate status nobody can act on.
        _LOGGER.info(
            "Local probe: mower at %s refused the cached certificate of %s (%s); "
            "fetching a new certificate and probing again",
            host,
            device_name,
            reason,
        )
        await async_drop_local_cert(hass, device_name)
        return _probe_verdict(
            *await _probe_with_new_cert(hass, host, device_name, timeout), host
        )
    if not admitted:
        _LOGGER.info("Local probe: mower at %s refused this Home Assistant (%s)", host, reason)
    return bool(admitted), reason


def _mammotion_ptr_query(*, unicast_response: bool = False) -> DNSOutgoing:
    """Build an active PTR query for `_mammotion-ha._tcp.local.`."""
    out = DNSOutgoing(_FLAGS_QR_QUERY)
    question = DNSQuestion(_LOCAL_MDNS_TYPE, _TYPE_PTR, _CLASS_IN)
    question.unicast = unicast_response
    out.add_question(question)
    return out


def _send_mammotion_ptr_queries(zeroconf: Any, addresses: list[str] | None) -> None:
    """Actively query `_mammotion-ha._tcp` via multicast, plus unicast to known hosts."""
    # Multicast QM: ask the LAN for all Mammotion HA services.
    zeroconf.async_send(_mammotion_ptr_query(unicast_response=False))
    for host in addresses or []:
        # Directed QU: ask a known mower IP to answer immediately (often unicast).
        zeroconf.async_send(
            _mammotion_ptr_query(unicast_response=True), host, _MDNS_PORT
        )


async def async_discover_local_mowers(
    hass: HomeAssistant,
    *,
    timeout: float = 5.0,
    addresses: list[str] | None = None,
) -> list[dict[str, str]]:
    """Actively query `_mammotion-ha._tcp` and return mower name/IP pairs."""
    zeroconf = await ha_zeroconf.async_get_instance(hass)
    found: dict[str, dict[str, str]] = {}
    found_event = asyncio.Event()
    pending: set[asyncio.Task[None]] = set()
    directed_hosts = list(addresses or [])
    # When probing a single known host, use it as IP fallback if SRV/A is incomplete.
    single_fallback = directed_hosts[0] if len(directed_hosts) == 1 else None

    async def _resolve(name: str, fallback_host: str | None) -> None:
        instance = mdns_instance_name(name)
        if not instance:
            return
        info = AsyncServiceInfo(_LOCAL_MDNS_TYPE, name)
        try:
            # Active instance resolve (SRV/TXT/A), QM so broken stacks still answer.
            await info.async_request(
                zeroconf, 2000, question_type=DNSQuestionType.QM
            )
        except TypeError:
            try:
                await info.async_request(zeroconf, 2000)
            except Exception:
                _LOGGER.debug("mDNS resolve request failed for %s", name, exc_info=True)
        except Exception:
            _LOGGER.debug("mDNS resolve request failed for %s", name, exc_info=True)
        try:
            info.load_from_cache(zeroconf)
        except Exception:
            _LOGGER.debug("mDNS cache load failed for %s", name, exc_info=True)
        resolved = usable_ipv4_addresses(info.parsed_addresses(IPVersion.V4Only))
        host = resolved[0] if resolved else fallback_host
        if not host:
            _LOGGER.info(
                "Mammotion mDNS saw %s but no usable IPv4 (device may omit SRV)",
                instance,
            )
            return
        device_name = mdns_device_name(info, instance)
        txt = mdns_txt_properties(info)
        port = getattr(info, "port", None) or DEFAULT_LOCAL_PORT
        _LOGGER.debug(
            "Mammotion mDNS resolved service=%s name=%s host=%s port=%s txt=%s",
            name,
            device_name,
            host,
            port,
            txt,
        )
        found[f"{device_name.casefold()}|{host}"] = {
            "device_name": device_name,
            "host": host,
        }
        found_event.set()

    # zeroconf passes these by name, together with zeroconf and service_type.
    def _on_service(*, name: str, state_change: ServiceStateChange, **_: object) -> None:
        if state_change not in (ServiceStateChange.Added, ServiceStateChange.Updated):
            return
        task = hass.async_create_task(_resolve(name, single_fallback))
        pending.add(task)
        task.add_done_callback(pending.discard)

    # Browser listens for answers; HA still drives discovery with explicit PTR sends.
    browser = AsyncServiceBrowser(
        zeroconf,
        _LOCAL_MDNS_TYPE,
        handlers=[_on_service],
        question_type=DNSQuestionType.QM,
    )
    try:
        _send_mammotion_ptr_queries(zeroconf, directed_hosts)
        _LOGGER.debug(
            "Mammotion mDNS active PTR query for %s (multicast%s)",
            _LOCAL_MDNS_TYPE,
            f", unicast→{directed_hosts}" if directed_hosts else "",
        )
        # Return as soon as a complete name/IP answer is resolved. Retransmit only
        # when the first query produced no usable answer.
        first_wait = min(1.0, max(0.2, timeout / 2))
        try:
            await asyncio.wait_for(found_event.wait(), timeout=first_wait)
        except TimeoutError:
            _send_mammotion_ptr_queries(zeroconf, directed_hosts)
            remaining = max(0.0, timeout - first_wait)
            if remaining:
                try:
                    await asyncio.wait_for(found_event.wait(), timeout=remaining)
                except TimeoutError:
                    pass
        if pending:
            await asyncio.gather(*tuple(pending), return_exceptions=True)
        # On timeout, harvest PTR answers that landed in cache without triggering
        # a browser callback. A successful live response already has full data.
        if not found:
            try:
                for record in zeroconf.cache.get_all_by_details(
                    _LOCAL_MDNS_TYPE, _TYPE_PTR, _CLASS_IN
                ):
                    alias = getattr(record, "alias", None)
                    if isinstance(alias, str) and alias:
                        await _resolve(alias, single_fallback)
            except Exception:
                _LOGGER.debug("mDNS PTR cache harvest failed", exc_info=True)
    finally:
        await browser.async_cancel()
    _LOGGER.debug(
        "Mammotion mDNS scan finished after %.0fs: %d service(s)",
        timeout,
        len(found),
    )
    return sorted(found.values(), key=lambda item: item["device_name"].casefold())


async def async_mdns_device_hosts(
    hass: HomeAssistant, *, timeout: float = MDNS_HOST_TIMEOUT
) -> dict[str, str]:
    """`device_name.casefold()` → LAN IP from `_mammotion-ha._tcp` mDNS.

    mDNS is the freshest source for a mower that changed networks: the cloud only
    knows the last IP the mower reported, which goes stale while it is offline.
    Never raises — an mDNS failure must fall back to the cloud/detail address.
    """
    if hass is None:
        return {}
    try:
        found = await async_discover_local_mowers(hass, timeout=timeout)
    except Exception:
        _LOGGER.debug("Mammotion mDNS discovery failed", exc_info=True)
        return {}
    hosts: dict[str, str] = {}
    for item in found or []:
        name = str(item.get("device_name") or "").strip()
        host = str(item.get("host") or "").strip()
        if name and host:
            hosts[name.casefold()] = host
    return hosts


def _record_local_candidate(
    candidates: dict[str, dict[str, str | None]],
    *,
    device_name: str,
    host: str,
    account_device: Any | None,
) -> None:
    token = f"{device_name}|{host}"
    candidates[token] = {
        "device_name": device_name,
        "host": host,
        "device_id": (
            str(getattr(account_device, "device_id"))
            if account_device is not None
            else device_name
        ),
    }


async def async_collect_local_candidates(
    hass: HomeAssistant,
    *,
    account_devices: list[Any],
    account_hosts: dict[str, str],
    client_ip: str | None = None,
) -> dict[str, dict[str, str | None]]:
    """Build local mower candidates from Open API wifiIp only (TCP reachability on 7681).

    Does not run mDNS or LAN subnet scans; unreachable wifiIp addresses are skipped.
    ``client_ip`` is kept for API compatibility with config/options flow call sites.
    """
    _ = client_ip
    devices_by_id = {
        str(getattr(device, "device_id", "")): device
        for device in account_devices
        if getattr(device, "device_id", None) is not None
    }
    candidates: dict[str, dict[str, str | None]] = {}
    wifi_ip_map = {
        str(device_id): str(host or "").strip()
        for device_id, host in account_hosts.items()
        if str(host or "").strip()
    }
    async def _probe_cloud_wifi_ip(device_id: str, host: str) -> None:
        account_device = devices_by_id.get(str(device_id))
        device_name = (
            str(getattr(account_device, "device_name", "") or "").strip()
            or _UNNAMED_LOCAL_DEVICE
        )
        reachable = await async_local_api_reachable(host)
        if not reachable:
            return
        _record_local_candidate(
            candidates,
            device_name=device_name,
            host=host,
            account_device=account_device,
        )

    if wifi_ip_map:
        await asyncio.gather(
            *[
                _probe_cloud_wifi_ip(device_id, host)
                for device_id, host in wifi_ip_map.items()
            ]
        )

    return candidates


async def async_safe_collect_local_candidates(
    hass: HomeAssistant,
    *,
    account_devices: list[Any],
    account_hosts: dict[str, str],
    client_ip: str | None = None,
) -> dict[str, dict[str, str | None]]:
    """LAN discovery for config/options flow; never raise (returns {} on failure)."""
    try:
        return await async_collect_local_candidates(
            hass,
            account_devices=account_devices,
            account_hosts=account_hosts,
            client_ip=client_ip,
        )
    except Exception:
        _LOGGER.exception("Local device discovery failed during config flow")
        return {}


async def async_build_local_device_picker_map(
    account_devices: list[Any],
    account_hosts: dict[str, str],
    *,
    account_device_details: dict[str, dict[str, Any]] | None = None,
    ha_local_enabled: Mapping[str, int] | None = None,
    ha_local_model_support: Mapping[str, bool] | None = None,
    judge_model_support: bool = False,
    probe_lan: bool = True,
    hass: HomeAssistant | None = None,
    ha_local_reasons: Mapping[str, str] | None = None,
    hide_firmware_unsupported: bool = False,
) -> dict[str, dict[str, str | bool]]:
    """All bound mowers with wifiIp, Open API status, and LAN reachability labels.

    With ``hass``, "LAN ✓" also means the mower admits this Home Assistant (same
    subnet, mTLS), not just that TCP 7681 answers. Probes run in parallel because the
    admission check waits up to a second per mower.
    """
    from .panel_local_devices import _device_status_from_details

    details_map = account_device_details or {}
    picker: dict[str, dict[str, str | bool]] = {}

    async def _probe(host: str) -> bool:
        # The cloud picker does not probe the LAN, so it does not open port 7681 for every mower.
        if not probe_lan or not host:
            return False
        if hass is None:
            return await async_local_api_reachable(host)
        # The certificate is per mower, so the probe needs the name of the mower at this IP.
        admitted, _reason = await async_local_api_admits(
            hass, host, device_name=names_by_host.get(host)
        )
        return admitted

    hosts_by_id = {
        str(getattr(device, "device_id", "") or ""): str(
            account_hosts.get(str(getattr(device, "device_id", "") or ""), "") or ""
        ).strip()
        for device in account_devices
        # Unsupported models are not listed (below), so their IPs are not probed either.
        if ha_local_model_support is None
        or model_support_state(
            ha_local_model_support, str(getattr(device, "device_name", "") or "")
        )
        != "no"
    }
    names_by_host = {
        host: str(getattr(device, "device_name", "") or "")
        for device in account_devices
        if (host := hosts_by_id.get(str(getattr(device, "device_id", "") or "")))
    }
    unique_hosts = sorted({host for host in hosts_by_id.values() if host})
    probed = dict(
        zip(unique_hosts, await asyncio.gather(*(_probe(host) for host in unique_hosts)))
    )
    for device in account_devices:
        device_id = str(getattr(device, "device_id", "") or "")
        if not device_id:
            continue
        device_name = str(getattr(device, "device_name", "") or device_id)
        # Only supported models are listed. A failed model query (None) hides nothing.
        if (
            ha_local_model_support is not None
            and model_support_state(ha_local_model_support, device_name) == "no"
        ):
            continue
        reason = str(
            (ha_local_reasons or {}).get(device_name.strip().casefold()) or ""
        ).strip()
        # Local-mode pickers list only mowers that can really open a local session, so a
        # firmware without Local Access is not offered at all. Cloud mode keeps listing
        # it: picking there only chooses the mower the panel shows first.
        if hide_firmware_unsupported and fail_reason_means_firmware_unsupported(reason):
            continue
        nickname = normalize_nickname_display(getattr(device, "nickname", None)) or ""
        host = str(account_hosts.get(device_id, "") or "").strip()
        reachable = bool(probed.get(host, False)) if host else False
        details = details_map.get(device_id)
        status = _device_status_from_details(details)
        if not details and not _device_list_online(device):
            # A mower already listed as offline gets no detail request; reuse the list
            # row's online flag instead of showing it as unknown.
            status = "offline"
        token = f"{device_id}|{device_name}"
        picker[token] = {
            "device_id": device_id,
            "device_name": device_name,
            "nickname": nickname,
            "host": host,
            "reachable": reachable,
            "device_status": status,
            # Cloud selection accepts only online. Standby, charging, and working all count as online; offline and unknown cannot be selected.
            "cloud_online": _details_are_cloud_online(details, status),
            # Block only devices whose query result has enabled=0. A device that was not returned is not treated as off.
            "ha_local_blocked": _device_ha_local_blocked(ha_local_enabled, device_name),
            # Only for the row's reason text (see _local_device_block_reason); selection and
            # submit still go by ha_local_blocked alone. Unknown support (query failed) is not "no".
            "model_unsupported": (
                ha_local_model_support is not None
                and model_support_state(ha_local_model_support, device_name) == "no"
            ),
            "block_reason": reason,
            # Firmware lacks Local Access while the model is supported: the picker must
            # name it and refuse it instead of reporting "local access disabled"
            # (DCM-4838).
            "local_firmware_unsupported": fail_reason_means_firmware_unsupported(reason),
        }
        if judge_model_support:
            # Cloud looks only at the model. A failed query is unknown; an API failure must not be treated as unsupported.
            picker[token]["model_support"] = model_support_state(
                ha_local_model_support, device_name
            )
    return picker


def _details_are_cloud_online(details: dict[str, Any] | None, status: str) -> bool:
    """Cloud picker: offline and unknown cannot be selected.

    ``mainStatus`` of Standby or Mowing still means the mower is online.
    An explicit ``online=0`` wins over that status.
    """
    if isinstance(details, dict) and details.get("online") not in (None, ""):
        raw = str(details.get("online")).strip().lower()
        if raw in {"1", "true", "online", "on"}:
            return True
        if raw in {"0", "false", "offline", "off"}:
            return False
    key = _canonical_device_status_key(status)
    return key not in {"", "offline", "unknown"}


def _normalize_device_status_key(raw: str) -> str:
    """Open API mainStatus keys for translation lookup (e.g. TaskPaused → taskpaused)."""
    compact = re.sub(r"[^a-zA-Z0-9]+", "", str(raw or "").strip()).casefold()
    return compact or "unknown"


def _canonical_device_status_key(raw: str) -> str:
    """Normalize API/SSE status to a ``local_device.status.*`` translation key."""
    text = str(raw or "").strip()
    if not text:
        return "unknown"
    alias = _DEVICE_STATUS_ALIASES.get(text) or _DEVICE_STATUS_ALIASES.get(
        text.casefold()
    )
    if alias:
        return alias
    norm = _normalize_device_status_key(text)
    return norm if norm != "unknown" else "unknown"


_PICKER_STRINGS_CACHE: dict[str, tuple[dict[str, str], str, str]] = {}
# Bump when picker label i18n logic changes (invalidates stale in-process cache).
_PICKER_I18N_GENERATION = 9
_DEFAULT_LOCAL_ACCESS_DISABLED = "(Local Access Disabled)"
# Zero-width mark the frontend uses to highlight in red and block the click. A Home Assistant radio cannot disable one option by itself.
_HA_LOCAL_BLOCKED_MARK = "\u2060"

# Open API device details may return localized phrases; map to ``strings.json`` status keys.
_DEVICE_STATUS_ALIASES: dict[str, str] = {
    "离线": "offline",
    "在线": "online",
    "未知": "unknown",
    "割草中": "mowing",
    "作业中": "working",
    "任务暂停": "taskpaused",
    "已暂停": "paused",
    "待机": "standby",
    "回充中": "returning",
    "充电中": "charging",
    "空闲": "idle",
    "在桩": "docked",
}


def _language_from_http_request() -> str | None:
    """Match config-flow UI language when the step runs inside an HTTP POST."""
    request = current_request.get()
    if request is None:
        return None
    query_lang = request.query.get("language")
    if isinstance(query_lang, str) and query_lang.strip():
        return query_lang.strip()
    accept = request.headers.get("Accept-Language")
    if not accept:
        return None
    # e.g. "en-US,en;q=0.9,zh-CN;q=0.8" → en-US
    first = accept.split(",")[0].split(";")[0].strip()
    return first or None


async def _frontend_user_language(hass: HomeAssistant, user_id: str) -> str | None:
    """Language from Profile → User preferences, not Settings → System → General.

    The dialog title uses this value, so the device line must too.
    ``hass.config.language`` is the system language and can differ.
    """
    from homeassistant.components.frontend.storage import async_user_store

    try:
        store = await async_user_store(hass, user_id)
    except Exception:
        _LOGGER.debug("Could not load frontend user language for %s", user_id, exc_info=True)
        return None
    language = store.data.get("language")
    if not isinstance(language, dict):
        return None
    value = language.get("language")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _config_flow_user_id() -> str | None:
    """User driving the flow step, from the websocket or the HTTP request.

    HA's config-entry flow context carries no ``user_id`` (``get_context`` only
    returns ``source`` / ``entry_id`` / ``subentry_id``), so a flow opened from
    the UI can only learn its user from the channel it came in on:
    ``current_connection`` for the panel's websocket calls, ``KEY_HASS_USER``
    for HTTP-driven steps. Either may be absent (services, migrations).
    """
    request = current_request.get()
    if request is not None:
        try:
            from homeassistant.components.http.const import KEY_HASS_USER
        except ImportError:
            KEY_HASS_USER = None
        if KEY_HASS_USER is not None:
            try:
                user = request.get(KEY_HASS_USER)
            except (AttributeError, TypeError):
                user = None
            user_id = getattr(user, "id", None)
            if isinstance(user_id, str) and user_id.strip():
                return user_id.strip()
    try:
        from homeassistant.components.websocket_api.connection import (
            current_connection,
        )
    except ImportError:
        return None
    connection = current_connection.get()
    if connection is None:
        return None
    user_id = getattr(getattr(connection, "user", None), "id", None)
    if isinstance(user_id, str) and user_id.strip():
        return user_id.strip()
    return None


async def _resolve_config_flow_language(
    hass: HomeAssistant, context: Mapping[str, Any] | None
) -> str:
    """Language for labels we bake into the flow. Prefer the signed-in user."""
    if context:
        for key in ("language", "locale"):
            ctx_lang = context.get(key)
            if isinstance(ctx_lang, str) and ctx_lang.strip():
                return ctx_lang.strip()
        user_id = context.get("user_id")
        if isinstance(user_id, str) and user_id.strip():
            personal = await _frontend_user_language(hass, user_id.strip())
            if personal:
                return personal
    # The dialog chrome is translated by the frontend with the profile language.
    # Bake the option labels with that same language instead of falling back to
    # the system language, which can differ (e.g. profile en, system zh-Hans).
    signed_in_lang = _config_flow_user_id()
    if signed_in_lang:
        personal = await _frontend_user_language(hass, signed_in_lang)
        if personal:
            return personal
    if hass.config.language:
        return hass.config.language
    http_lang = _language_from_http_request()
    if http_lang:
        return http_lang
    return "en"


def _local_device_picker_locale_files(language: str) -> list[str]:
    """HA may use ``zh`` while the integration ships ``zh-Hans.json`` only."""
    lang = (language or "en").strip()
    base = lang.replace("_", "-").split("-")[0].strip().lower()
    if lang.casefold().startswith("zh"):
        candidates = ["zh-Hans", "zh-Hans-CN", "zh-cn", lang]
    elif lang.casefold().startswith("en"):
        candidates = [lang, "en"]
    else:
        # "fr-FR" / "de-DE" still have a usable "fr" / "de" file; without this
        # they fell straight through to "en" and the labels lost their language.
        candidates = [lang]
        if base and base != lang.casefold():
            candidates.append(base)
    if "en" not in {c.casefold() for c in candidates}:
        candidates.append("en")
    seen: set[str] = set()
    ordered: list[str] = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def _picker_strings_from_translation_flat(
    flat: Mapping[str, str],
) -> tuple[dict[str, str], str, str]:
    """Parse HA backend translation keys for ``local_device`` picker labels."""
    # Picker labels live under ``common`` because hassfest rejects extra keys in
    # config/options steps. The prefix keeps them apart from other shared strings.
    prefix = f"component.{DOMAIN}.common."
    status_prefix = f"{prefix}local_device_status_"
    status_map: dict[str, str] = {}
    lan_prefix = "LAN"
    disabled_label = _DEFAULT_LOCAL_ACCESS_DISABLED
    for key, value in flat.items():
        if not isinstance(value, str):
            continue
        if key.startswith(status_prefix):
            status_map[key[len(status_prefix) :].casefold()] = value
        elif key == f"{prefix}local_device_lan_prefix":
            lan_prefix = value
        elif key == f"{prefix}local_device_local_access_disabled":
            disabled_label = value
    return status_map, lan_prefix, disabled_label


def _read_local_device_picker_strings_from_files(
    language: str,
) -> tuple[dict[str, str], str, str]:
    """Fallback: read ``translations/*.json`` when HA translation cache is cold."""
    translations_dir = Path(__file__).resolve().parent / "translations"
    status_map: dict[str, str] = {}
    lan_prefix = "LAN"
    disabled_label = _DEFAULT_LOCAL_ACCESS_DISABLED
    status_prefix = "local_device_status_"

    def _merge_common(common: dict[str, Any] | None) -> None:
        nonlocal lan_prefix, status_map, disabled_label
        if not isinstance(common, dict):
            return
        if not status_map:
            status_map = {
                str(key)[len(status_prefix) :].casefold(): str(value)
                for key, value in common.items()
                if isinstance(key, str)
                and key.startswith(status_prefix)
                and isinstance(value, str)
            }
        if lan_prefix == "LAN" and common.get("local_device_lan_prefix"):
            lan_prefix = str(common["local_device_lan_prefix"])
        if (
            disabled_label == _DEFAULT_LOCAL_ACCESS_DISABLED
            and common.get("local_device_local_access_disabled")
        ):
            disabled_label = str(common["local_device_local_access_disabled"])

    for locale in _local_device_picker_locale_files(language):
        path = translations_dir / f"{locale}.json"
        if not path.is_file():
            continue
        try:
            root = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        _merge_common(root.get("common"))
        if status_map:
            break

    if not status_map:
        strings_path = Path(__file__).resolve().parent / "strings.json"
        try:
            root = json.loads(strings_path.read_text(encoding="utf-8"))
            _merge_common(root.get("common"))
        except (OSError, json.JSONDecodeError):
            pass

    return status_map, lan_prefix, disabled_label


async def _async_read_local_device_picker_strings(
    hass: HomeAssistant,
    *,
    language: str,
) -> tuple[dict[str, str], str, str]:
    """Load picker strings via HA translation (same source as step title/description)."""
    cache_key = f"g{_PICKER_I18N_GENERATION}:{language}"
    cached = _PICKER_STRINGS_CACHE.get(cache_key)
    if cached is not None:
        return cached

    status_map: dict[str, str] = {}
    lan_prefix = "LAN"
    disabled_label = _DEFAULT_LOCAL_ACCESS_DISABLED
    for locale in _local_device_picker_locale_files(language):
        try:
            flat = await translation.async_get_translations(
                hass,
                locale,
                "common",
                integrations=[DOMAIN],
            )
        except Exception:
            _LOGGER.debug(
                "Picker translation load failed for %s",
                locale,
                exc_info=True,
            )
            continue
        status_map, lan_prefix, disabled_label = _picker_strings_from_translation_flat(
            flat
        )
        if status_map:
            break

    if not status_map:
        status_map, lan_prefix, disabled_label = _read_local_device_picker_strings_from_files(
            language
        )

    result = (status_map, lan_prefix, disabled_label)
    if status_map:
        _PICKER_STRINGS_CACHE[cache_key] = result
    return result


def _local_device_cloud_status_label(
    status_map: dict[str, str], raw_status: str
) -> str:
    """Row word for the local picker; it never says "offline".

    Local mode only knows whether the mower is reachable on the LAN, so the cloud's
    "offline" reads "LAN unreachable" here, the same wording as the panel.
    """
    unreachable = (
        status_map.get("lan_unreachable")
        or status_map.get("offline")
        or "LAN unreachable"
    )
    raw = str(raw_status or "unknown").strip() or "unknown"
    canon = _canonical_device_status_key(raw)
    norm = _normalize_device_status_key(raw)
    for key in (canon, norm, raw.casefold().replace(" ", "")):
        label = status_map.get(key)
        if label:
            return unreachable if key == "offline" else label
    lowered = raw.casefold()
    if lowered in {"online", "on", "1", "true"}:
        return status_map.get("online", "Online")
    if lowered in {"offline", "off", "0", "false"}:
        return unreachable
    return raw


def _reason_means_offline(reason: str) -> bool:
    """Same test as the panel's _deviceSwitchStatusOffline: the query often says "设备已离线"."""
    text = reason.strip().casefold()
    return "offline" in text or "离线" in reason


def _local_device_block_reason(
    item: dict[str, str | bool], *, disabled_label: str, language: str
) -> str:
    """One reason for a blocked row, in the panel switch dialog's order.

    Model unsupported first, then the server's failReason (e.g. firmware not supported),
    then plain "local access disabled". The query attaches "设备已离线" even to online
    mowers, so that text is not used as a reason.
    """
    if item.get("model_unsupported"):
        return _cloud_model_unsupported_label(language)
    reason = str(item.get("block_reason") or "").strip()
    if item.get("local_firmware_unsupported"):
        return (
            f"({reason})"
            if reason and not _reason_means_offline(reason)
            else _cloud_firmware_unsupported_label(language)
        )
    if reason and not _reason_means_offline(reason):
        return f"({reason})"
    return disabled_label


def _local_device_select_option(
    hass: HomeAssistant,
    token: str,
    item: dict[str, str | bool],
    *,
    status_map: dict[str, str],
    lan_prefix: str,
    disabled_label: str,
    language: str = "en",
) -> dict[str, str]:
    """Radio list row (plain text only — HA config flow cannot render icons/HTML)."""
    cloud = _local_device_cloud_status_label(
        status_map, str(item.get("device_status") or "unknown")
    )
    # Account nickname wins over the device name. The saved id still uses device_name.
    name = str(item.get("nickname") or "").strip() or str(item["device_name"])
    host = str(item.get("host") or "").strip() or "—"
    # No "LAN ✓/✗" here: right after sign-in (and after the integration was removed)
    # no client certificate is cached yet, so the probe could only check TCP 7681 and
    # showed ✓ for a mower that then refuses with subnet_mismatch. The connect after
    # submit reports the real reason. lan_prefix is kept in the signature for callers.
    label = f"{name}  ·  IP {host}  ·  {cloud}"
    # The label text is left for the frontend to mark the parenthetical in red and block the click. The real block happens on submit.
    if item.get("ha_local_blocked") or item.get("local_firmware_unsupported"):
        reason = _local_device_block_reason(
            item, disabled_label=disabled_label, language=language
        )
        label = f"{label} {reason}{_HA_LOCAL_BLOCKED_MARK}"
    return {"value": token, "label": label}


class _LocalDeviceFormSchema(vol.Schema):
    """Device picker schema that also accepts the header refresh button."""

    def __call__(self, data: Any) -> Any:
        # Refresh submits only refresh_bound_devices and omits local_device.
        # Default validation rejects the extra field and reports local_device as required, so the button click does nothing.
        if isinstance(data, dict) and data.get("refresh_bound_devices"):
            cleaned: dict[str, Any] = {"refresh_bound_devices": True}
            client_ip = data.get(CONF_LOCAL_CLIENT_IP)
            if isinstance(client_ip, str):
                cleaned[CONF_LOCAL_CLIENT_IP] = client_ip
            return cleaned
        return super().__call__(data)


def _local_device_step_schema(
    hass: HomeAssistant,
    picker: dict[str, dict[str, str | bool]],
    *,
    user_input: dict[str, Any] | None,
    client_ip: str,
    status_map: dict[str, str],
    lan_prefix: str,
    disabled_label: str,
    language: str = "en",
) -> vol.Schema:
    """Single radio list of all account mowers; optional IP override for the selected one."""
    host_default = ""
    if user_input is not None:
        host_default = str(user_input.get(CONF_LOCAL_DEVICE_HOST, "") or "")
    device_select = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=sorted(
                [
                    _local_device_select_option(
                        hass,
                        token,
                        item,
                        status_map=status_map,
                        lan_prefix=lan_prefix,
                        disabled_label=disabled_label,
                        language=language,
                    )
                    for token, item in picker.items()
                ],
                key=lambda opt: opt["label"].casefold(),
            ),
            mode=selector.SelectSelectorMode.LIST,
        )
    )
    blocked = {
        token for token, item in picker.items() if item.get("ha_local_blocked")
    }
    # Native ha-radio-option honors disabled, but option validation allows only value/label.
    # Add disabled after validation passes, so a switched-off device cannot be clicked in the native radio.
    for opt in device_select.config["options"]:
        if opt.get("value") in blocked:
            opt["disabled"] = True
    return _LocalDeviceFormSchema(
        {
            vol.Required("local_device"): device_select,
            vol.Optional(CONF_LOCAL_DEVICE_HOST, default=host_default): selector.TextSelector(),
            vol.Optional(CONF_LOCAL_CLIENT_IP, default=client_ip): selector.TextSelector(),
        }
    )


def _cloud_device_status_label(
    status_map: dict[str, str], raw_status: str
) -> str:
    """Row word for the cloud picker: the server's own status, "Offline" stays offline.

    The cloud picker must not borrow the local list's wording: "LAN unreachable" exists
    because local mode only knows LAN reachability, and the cloud picker never probes
    the LAN at all.
    """
    raw = str(raw_status or "unknown").strip() or "unknown"
    canon = _canonical_device_status_key(raw)
    norm = _normalize_device_status_key(raw)
    for key in (canon, norm, raw.casefold().replace(" ", "")):
        label = status_map.get(key)
        if label:
            return label
    lowered = raw.casefold()
    if lowered in {"online", "on", "1", "true"}:
        return status_map.get("online", "Online")
    if lowered in {"offline", "off", "0", "false"}:
        return status_map.get("offline", "Offline")
    return raw


def _cloud_device_select_option(
    token: str,
    item: dict[str, str | bool],
    *,
    status_map: dict[str, str],
) -> dict[str, str]:
    """Cloud radio row: mower name and online state only.

    The model-support verdict, the Local Access switch and the firmware check are not
    shown here; picking a mower only chooses which one the panel shows first.
    """
    name = str(item.get("nickname") or "").strip() or str(item["device_name"])
    status = _cloud_device_status_label(
        status_map, str(item.get("device_status") or "unknown")
    )
    return {"value": token, "label": f"{name}  ·  {status}"}


def _cloud_device_step_schema(
    picker: dict[str, dict[str, str | bool]],
    *,
    status_map: dict[str, str],
) -> vol.Schema:
    """Cloud picker has no IP fields. Every listed mower can be chosen, online or not."""
    device_select = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=sorted(
                [
                    _cloud_device_select_option(
                        token,
                        item,
                        status_map=status_map,
                    )
                    for token, item in picker.items()
                ],
                key=lambda opt: opt["label"].casefold(),
            ),
            mode=selector.SelectSelectorMode.LIST,
        )
    )
    return _LocalDeviceFormSchema({vol.Required("cloud_device"): device_select})


def _cloud_model_unsupported_label(language: str) -> str:
    """The parentheses only say the model is unsupported. Offline is shown by the status text and does not reuse the same Unavailable phrase."""
    lang = (language or "en").casefold()
    if lang.startswith("zh"):
        return "(机型不支持)"
    if lang.startswith("fr"):
        return "(Modèle non pris en charge)"
    if lang.startswith("de"):
        return "(Modell nicht unterstützt)"
    return "(Unsupported device)"


def _cloud_firmware_unsupported_label(language: str) -> str:
    """Firmware-unsupported label, kept apart from the model verdict (DCM-4838)."""
    lang = (language or "en").casefold()
    if lang.startswith("zh"):
        return "(固件版本不支持)"
    if lang.startswith("fr"):
        return "(Firmware non pris en charge)"
    if lang.startswith("de"):
        return "(Firmware nicht unterstützt)"
    return "(Firmware not supported)"


async def async_load_account_devices_for_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    *,
    merged_data: dict[str, Any] | None = None,
    account_hosts: dict[str, str] | None = None,
) -> tuple[list[Any], dict[str, str], dict[str, dict[str, Any]], dict[str, int] | None]:
    """Open API device list + wifiIp map for options flow / panel device switch.

    The Local Access map is queried live (users turn it on in the app and come back),
    and the saved copy is only a fallback. None means neither is available.
    """
    data = merged_data if merged_data is not None else dict(entry.data)
    hosts: dict[str, str] = dict(account_hosts or {})
    details_map: dict[str, dict[str, Any]] = {}
    if data.get("auth_type") != AUTH_TYPE_OAUTH_PKCE:
        return [], hosts, details_map, {}
    sdk = MammotionSDK(log_to_file=False, cloud=resolve_cloud_environment(None))
    try:
        await sdk.initialize(session=async_get_clientsession(hass))
        token = data.get("token") or {}
        await sdk.login_by_pkce_token(
            token, client_id=active_cloud().pkce_client_id
        )
        try:
            # mDNS runs in parallel with the cloud list: mDNS gives the real LAN address
            # first, and the cloud list only enumerates devices.
            discovered, mdns_hosts = await asyncio.gather(
                sdk.discover_devices(),
                async_mdns_device_hosts(hass),
            )
            devices = list(discovered or [])
        except Exception:
            _LOGGER.info(
                "Open API device list failed for entry %s",
                entry.entry_id,
                exc_info=True,
            )
            return [], hosts, details_map, {}
        for device in devices:
            device_id = str(getattr(device, "device_id", "") or "")
            device_name = str(getattr(device, "device_name", "") or "").strip()
            mdns_host = mdns_hosts.get(device_name.casefold()) if device_name else None
            if device_id and mdns_host:
                hosts[device_id] = mdns_host
        # Model support is queried before details: the picker lists supported models
        # only, so unsupported ones need no details request. Writes the fresh result
        # back to the entry only when the query succeeds.
        enabled, reasons, model_support = await async_refresh_stored_ha_local_query(
            hass, entry, sdk
        )
        if not isinstance(model_support, dict) or enabled is None:
            saved_query = stored_ha_local_query(entry.data)
            enabled = None if saved_query is None else saved_query[0]
            if not isinstance(model_support, dict):
                model_support = None if saved_query is None else saved_query[2]
            if not reasons and saved_query is not None:
                # A failed query leaves reasons empty; the saved answer still names the
                # firmware-unsupported mowers whose details are not needed.
                reasons = saved_query[1]
        if isinstance(model_support, dict):
            devices = [
                device
                for device in devices
                if model_support_state(
                    model_support, str(getattr(device, "device_name", "") or "")
                )
                != "no"
            ]
        if reasons:
            # Local mode hides a firmware without Local Access from the picker, so its
            # details request would only cost a cloud round trip.
            devices = [
                device
                for device in devices
                if not fail_reason_means_firmware_unsupported(
                    str(
                        reasons.get(
                            str(getattr(device, "device_name", "") or "")
                            .strip()
                            .casefold()
                        )
                        or ""
                    )
                )
            ]
        connection_mode = connection_mode_from_data(data)

        def _skips_detail(device: Any) -> bool:
            """The listed mowers are returned as usual, only without details.

            In local mode a mower whose local switch is off cannot open a local session, so
            details only add a status line; in cloud mode the list row already carries the
            offline state and an offline mower does not need another cloud detail request.
            """
            device_name = str(getattr(device, "device_name", "") or "")
            if connection_mode == CONNECTION_MODE_LOCAL:
                return _device_ha_local_blocked(enabled, device_name)
            if connection_mode == CONNECTION_MODE_CLOUD:
                return not _device_list_online(device)
            return False

        for device in _seed_account_hosts_from_devices(hosts, devices):
            if _skips_detail(device):
                continue
            try:
                details = await sdk.get_device_details(device.device_id, quiet=True)
            except Exception:
                _LOGGER.debug(
                    "get_device_details failed for id=%s name=%s",
                    getattr(device, "device_id", None),
                    getattr(device, "device_name", None),
                    exc_info=True,
                )
                continue
            if isinstance(details, dict):
                details_map[str(device.device_id)] = details
            summary = _detail_network_summary(details)
            host = summary.get("resolved_lan_host")
            # An address already resolved by mDNS wins; details only fill in mowers that
            # mDNS did not answer for.
            if host and str(device.device_id) not in hosts:
                hosts[str(device.device_id)] = str(host)
        return devices, hosts, details_map, enabled
    finally:
        await sdk.close()


def _manual_local_schema(values: Mapping[str, Any]) -> vol.Schema:
    return vol.Schema({
        vol.Required(CONF_LOCAL_DEVICE_HOST, default=str(values.get(CONF_LOCAL_DEVICE_HOST, ""))): selector.TextSelector(),
        vol.Required(CONF_LOCAL_DEVICE_NAME, default=str(values.get(CONF_LOCAL_DEVICE_NAME, ""))): selector.TextSelector(),
        vol.Optional(CONF_LOCAL_CLIENT_IP, default=str(values.get(CONF_LOCAL_CLIENT_IP, ""))): selector.TextSelector(),
    })


def _manual_local_device(values: Mapping[str, Any]) -> dict[str, str]:
    host = str(values.get(CONF_LOCAL_DEVICE_HOST, "")).strip()
    address = ipaddress.IPv4Address(host)
    if address.is_unspecified or address.is_multicast or address.is_loopback:
        raise ValueError("Enter a reachable device IPv4 address")
    name = str(values.get(CONF_LOCAL_DEVICE_NAME, "")).strip()
    if not name or name.casefold() == _UNNAMED_LOCAL_DEVICE.casefold():
        raise ValueError("Enter the actual device identifier")
    return {"host": str(address), "device_name": name, "device_id": name}


def _complete_local_identity(selected: dict, user_input: dict) -> bool:
    """Require a real ticket device name when discovery returned only an IP."""
    if selected.get("device_name") != _UNNAMED_LOCAL_DEVICE:
        return True
    name = str(user_input.get(CONF_LOCAL_DEVICE_NAME) or "").strip()
    if not name or name.casefold() == _UNNAMED_LOCAL_DEVICE.casefold():
        return False
    selected["device_name"] = name
    if selected.get("device_id") == _UNNAMED_LOCAL_DEVICE:
        selected["device_id"] = name
    return True


from .local_auth_errors import LocalAuthRejected


async def _async_login_sdk_from_config_data(
    hass: HomeAssistant, sdk: MammotionSDK, data: Mapping[str, Any]
) -> None:
    """Apply the same OAuth/session as a config entry before a local WSS probe."""
    if data.get("auth_type") != AUTH_TYPE_OAUTH_PKCE:
        raise InvalidAuth("PKCE sign-in required")
    token = data.get("token") or {}
    await sdk.login_by_pkce_token(
        token, client_id=active_cloud().pkce_client_id
    )


async def async_validate_local_mower_with_account(
    hass: HomeAssistant,
    host: str,
    device_name: str,
    device_id: str,
    config_data: Mapping[str, Any],
    *,
    client_ip: str = "",
    timeout: float = 15.0,
    refresh_lan_ticket: bool = True,
) -> bool:
    """Authenticated local WSS probe (LAN ticket) for manual IP / options validation.

    When ``refresh_lan_ticket`` is true, drop this mower's short-ticket cache first, then ask the cloud for a new ticket.
    Initial setup may do that: login just cleared the cache, and the mower does not hold this ticket yet.
    A mode switch must pass false: the ticket the mower already accepted often keeps the same exp, and a new ticket is rejected as ticket_stale.
    """
    # Fast-fail before fetching a ticket/certificate and opening WSS: a powered-off
    # mower would otherwise wait out the full ``timeout`` (15s) for nothing.
    if not await async_local_api_reachable(
        host, timeout=min(timeout, LOCAL_PROBE_TCP_TIMEOUT_SECONDS)
    ):
        _LOGGER.info(
            "Local probe for %s at %s: LAN TCP port %s unreachable; skipping WSS probe",
            device_name,
            host,
            DEFAULT_LOCAL_PORT,
        )
        return False
    sdk = MammotionSDK(
        log_to_file=False,
        connection_mode=CONNECTION_MODE_LOCAL,
        cloud=resolve_cloud_environment(None),
    )
    probe_id = str(device_id)
    ticket_name = str(device_name).strip()
    try:
        await sdk.initialize(session=async_get_clientsession(hass))
        await _async_login_sdk_from_config_data(hass, sdk, config_data)
        tls = await async_local_tls_config(hass, sdk, ticket_name)
        ssl_context = await hass.async_add_executor_job(tls.ssl_context)
        ip = client_ip.strip() or None
        await sdk.start_local_api(
            host,
            device_id=probe_id,
            device_name=ticket_name,
            client_ip=ip,
            tls=tls,
            ssl_context=ssl_context,
            auto_request_maps=False,
            refresh_lan_ticket=refresh_lan_ticket,
        )
        connected = await sdk.wait_for_local_api_connected(
            timeout=timeout, device_id=probe_id
        )
        if not connected:
            if local_cert_rejected(sdk, probe_id):
                # Handshake refused: the cached certificate may be re-issued or revoked.
                # Drop it so the next attempt fetches a new one.
                await async_drop_local_cert(hass, ticket_name)
            code = sdk.local_api_auth_error(device_id=probe_id)
            if isinstance(code, str):
                raise LocalAuthRejected(code)
        return connected
    except LocalAuthRejected:
        raise
    except Exception:
        _LOGGER.warning(
            "Authenticated local probe failed for %s at %s",
            ticket_name,
            host,
            exc_info=True,
        )
        return False
    finally:
        await sdk.close()


async def async_local_connection_error(
    hass,
    host,
    device_id,
    *,
    device_name: str | None = None,
    config_data: Mapping[str, Any] | None = None,
    client_ip: str = "",
    refresh_lan_ticket: bool = True,
):
    try:
        if config_data is not None and device_name:
            connected = await async_validate_local_mower_with_account(
                hass,
                host,
                device_name,
                device_id,
                config_data,
                client_ip=client_ip,
                refresh_lan_ticket=refresh_lan_ticket,
            )
        else:
            connected = await async_validate_local_mower_connection(
                hass, host, device_id
            )
        return None if connected else "local_manual_connect_failed"
    except LocalAuthRejected as err:
        _LOGGER.warning(
            "Local mower connection rejected host=%s device_id=%s code=%s",
            host,
            device_id,
            err.code,
        )
        return f"local_auth_{err.code}"
    except Exception:
        _LOGGER.warning(
            "Local mower connection validation failed host=%s device_id=%s",
            host,
            device_id,
            exc_info=True,
        )
        return "local_manual_connect_failed"


async def async_validate_local_mower_connection(
    hass: HomeAssistant,
    host: str,
    device_id: str,
    *,
    timeout: float = 15.0,
) -> bool:
    """Verify that a discovered device can establish and authenticate a local WSS connection."""
    # Fast-fail on an unreachable LAN endpoint instead of waiting the full timeout.
    if not await async_local_api_reachable(
        host, timeout=min(timeout, LOCAL_PROBE_TCP_TIMEOUT_SECONDS)
    ):
        _LOGGER.info(
            "Local probe for %s at %s: LAN TCP port %s unreachable; skipping WSS probe",
            device_id,
            host,
            DEFAULT_LOCAL_PORT,
        )
        return False
    sdk = MammotionSDK(
        log_to_file=False,
        connection_mode=CONNECTION_MODE_LOCAL,
        cloud=resolve_cloud_environment(None),
    )
    probe_id = f"setup-{device_id}"
    try:
        await sdk.initialize(session=async_get_clientsession(hass))
        # No signed-in account here, so a certificate cannot be fetched. Use the one
        # cached for this mower; the shared certificate is no longer a fallback.
        tls = await async_cached_local_tls(hass, device_id)
        if tls is None:
            _LOGGER.warning(
                "Local mower %s at %s has no client certificate yet; sign in to fetch one",
                device_id,
                host,
            )
            return False
        ssl_context = await hass.async_add_executor_job(tls.ssl_context)
        await sdk.start_local_api(
            host,
            device_id=probe_id,
            tls=tls,
            ssl_context=ssl_context,
            auto_request_maps=False,
        )
        connected = await sdk.wait_for_local_api_connected(
            timeout=timeout,
            device_id=probe_id,
        )
        if not connected:
            _LOGGER.warning(
                "Discovered local mower %s at %s but local WSS setup failed: %s",
                device_id,
                host,
                sdk.local_api_wait_failure(device_id=probe_id),
            )
        if not connected:
            code = sdk.local_api_auth_error(device_id=probe_id)
            if isinstance(code, str):
                raise LocalAuthRejected(code)
        return connected
    except LocalAuthRejected:
        raise
    except Exception:
        _LOGGER.warning(
            "Discovered local mower %s at %s but WSS connection failed",
            device_id,
            host,
            exc_info=True,
        )
        return False
    finally:
        await sdk.close()

_CONNECTION_MODE_UI_OPTIONS = [CONNECTION_MODE_CLOUD, CONNECTION_MODE_LOCAL]


def _connection_mode_step_schema(
    *, default: str = CONNECTION_MODE_LOCAL
) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_CONNECTION_MODE, default=default): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=_CONNECTION_MODE_UI_OPTIONS,
                    mode=selector.SelectSelectorMode.LIST,
                    translation_key=CONF_CONNECTION_MODE,
                )
            ),
        }
    )


CONNECTION_MODE_SCHEMA = _connection_mode_step_schema()

# The HA config dialog title bar cannot host a custom button. When the frontend submits this field,
# only re-fetch the account-bound devices and stay on the current step; do not run connection validation.
_REFRESH_BOUND_DEVICES = "refresh_bound_devices"

class ConfigFlow(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN
):
    """Handle a config flow for Mammotion SDK."""

    DOMAIN = DOMAIN
    VERSION = 1
    MINOR_VERSION = 2

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> config_entries.OptionsFlow:
        """Return the options flow used from the integration page."""
        return MammotionOptionsFlow(config_entry)

    @property
    def logger(self) -> logging.Logger:
        return _LOGGER

    def __init__(self) -> None:
        super().__init__()
        self._reauth_entry: ConfigEntry | None = None
        self._account_devices: list[Any] = []
        # True only after GET /v1/mowers returns. A failed call must not look like "no devices".
        self._account_devices_loaded = False
        self._local_candidates: dict[str, dict[str, str | None]] = {}
        self._account_hosts: dict[str, str] = {}
        self._account_device_details: dict[str, dict[str, Any]] = {}
        # deviceName(casefold) -> enabled. Queried only while loading the device list.
        # None means the query failed (nothing is blocked); {} means it succeeded with no rows.
        self._ha_local_enabled: dict[str, int] | None = None
        self._ha_local_reasons: dict[str, str] = {}
        # None means the query did not succeed. An empty dict means success but no model verdict.
        self._ha_local_model_support: dict[str, bool] | None = None
        self._pending_connection_mode: str = CONNECTION_MODE_LOCAL
        self._pending_pkce_oauth: dict[str, Any] | None = None
        self._local_manual_setup: bool = False
        # Shared task of the OAuth creation step, so a second GET on the flow does
        # not exchange the single-use authorization code again.
        self._creation_task: asyncio.Task[FlowResult] | None = None

    async def _validation_config_data(self) -> dict[str, Any] | None:
        """Credentials blob for an authenticated local connection probe."""
        if self._pending_pkce_oauth:
            return {
                **self._pending_pkce_oauth,
                "auth_type": AUTH_TYPE_OAUTH_PKCE,
            }
        return None

    def _pkce_entry_already_configured(self, mode: str | None = None) -> bool:
        """One entry only. Cloud and Local are switched in options, not added again."""
        del mode
        for entry in self._async_current_entries():
            if self._reauth_entry is not None and entry.entry_id == self._reauth_entry.entry_id:
                continue
            if entry.data.get("auth_type") != AUTH_TYPE_OAUTH_PKCE:
                continue
            return True
        return False

    async def _async_ensure_pkce_oauth_implementation(
        self,
    ) -> config_entry_oauth2_flow.AbstractOAuth2Implementation:
        """Register PKCE client + OAuth impl before first config flow (async_setup may not have run)."""
        from homeassistant.components.application_credentials import (
            ClientCredential,
            async_import_client_credential,
        )
        from homeassistant.setup import async_setup_component

        # Fresh installs start config flow before mammotion async_setup imports credentials.
        if "application_credentials" not in self.hass.config.components:
            await async_setup_component(self.hass, "application_credentials", {})

        cloud = active_cloud()
        await async_import_client_credential(
            self.hass,
            DOMAIN,
            ClientCredential(client_id=cloud.pkce_client_id, client_secret=""),
        )
        impl = create_oauth_implementation(self.hass)
        config_entry_oauth2_flow.async_register_implementation(
            self.hass, DOMAIN, impl
        )
        return impl

    async def _async_start_cloud_pkce(
        self, *, connection_mode: str = CONNECTION_MODE_CLOUD
    ) -> FlowResult:
        self._pending_connection_mode = connection_mode
        if self._pkce_entry_already_configured(connection_mode):
            return self.async_abort(reason="already_configured")
        fallback_impl = await self._async_ensure_pkce_oauth_implementation()
        try:
            implementations = await config_entry_oauth2_flow.async_get_implementations(
                self.hass, DOMAIN
            )
        except config_entry_oauth2_flow.ImplementationUnavailableError:
            implementations = {}
        if implementations:
            self.flow_impl = list(implementations.values())[0]
        else:
            self.flow_impl = fallback_impl
        return await self.async_step_auth()

    async def _create_pkce_config_entry(
        self,
        connection_mode: str,
        local_device: dict[str, str | None] | None = None,
        cloud_device: dict[str, str | bool] | None = None,
        cloud_picker: dict[str, dict[str, str | bool]] | None = None,
    ) -> FlowResult:
        """Create entry after PKCE login (cloud or local device selected)."""
        if not self._pending_pkce_oauth:
            return self.async_abort(reason="missing_configuration")
        entry_data: dict[str, Any] = {
            **self._pending_pkce_oauth,
            "auth_type": AUTH_TYPE_OAUTH_PKCE,
            CONF_CONNECTION_MODE: connection_mode,
        }
        if isinstance(self._ha_local_model_support, dict):
            # Model support and switch state queried at selection time. Startup and the switch dialog both read this copy and do not call the same API again.
            entry_data["ha_local_query"] = ha_local_query_payload(
                self._ha_local_enabled,
                self._ha_local_reasons,
                self._ha_local_model_support,
            )
        if cloud_device is not None:
            entry_data["cloud_device_id"] = cloud_device["device_id"]
            entry_data["cloud_device_name"] = cloud_device["device_name"]
        if connection_mode == CONNECTION_MODE_CLOUD and cloud_picker:
            # The add page already classified online and standby. The switch dialog uses this copy directly and does not re-query when it opens.
            status_rows = cloud_device_status_payload(cloud_picker)
            if status_rows:
                entry_data["cloud_device_status"] = status_rows
        if local_device is not None:
            entry_data.update(
                {
                    CONF_LOCAL_DEVICE_ID: local_device["device_id"],
                    CONF_LOCAL_DEVICE_NAME: local_device["device_name"],
                    CONF_LOCAL_DEVICE_HOST: local_device["host"],
                    CONF_LOCAL_CLIENT_IP: local_device.get(CONF_LOCAL_CLIENT_IP) or "",
                }
            )
            registry = local_device.get(CONF_LOCAL_DEVICE_REGISTRY)
            if isinstance(registry, dict) and registry:
                entry_data[CONF_LOCAL_DEVICE_REGISTRY] = registry
            if self._local_manual_setup:
                entry_data[CONF_LOCAL_MANUAL_SETUP] = True
        title = (
            "Mammotion Local"
            if connection_mode == CONNECTION_MODE_LOCAL
            else "Mammotion Cloud"
        )
        _LOGGER.debug("Creating config entry mode=%s", connection_mode)
        return self.async_create_entry(title=title, data=entry_data)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        # With no config entry yet, async_setup does not run, so the title-bar script must be registered when the flow starts.
        # A page that is already open loads this script only after a full page refresh.
        from .panel import register_panel

        await register_panel(self.hass)
        # A second entry is not a mode switch. Stop before the Cloud/Local form.
        if self._pkce_entry_already_configured():
            return self.async_abort(reason="already_configured")
        return await self.async_step_connection_mode(user_input)

    async def async_step_connection_mode(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        if user_input is None:
            # The dialog cannot host a real link in the schema. The flow script reads this URL and places it on the left of the submit button.
            return self.async_show_form(
                step_id="connection_mode",
                data_schema=CONNECTION_MODE_SCHEMA,
                description_placeholders={
                    "integration_device_url": active_cloud().integration_device_url,
                },
            )
        mode = user_input.get(CONF_CONNECTION_MODE, CONNECTION_MODE_LOCAL)
        if mode not in (CONNECTION_MODE_CLOUD, CONNECTION_MODE_LOCAL):
            mode = CONNECTION_MODE_LOCAL
        return await self._async_start_cloud_pkce(connection_mode=mode)

    def _reauth_can_keep_entities(self) -> bool:
        """True when this login does not add or remove the devices this entry exposes.

        Re-login does not call this. It reloads the entry from a new device list.

        Cloud entities are one per account device. Local entities follow only the
        selected mower, so another account device does not force a reload.
        """
        entry = self._reauth_entry
        if entry is None:
            return False
        runtime = self.hass.data.get(DOMAIN, {}).get(entry.entry_id)
        if not isinstance(runtime, dict):
            return False
        coordinator = runtime.get("coordinator")
        if coordinator is None or runtime.get("sdk") is None:
            return False
        # A failed device-list call is not evidence the bindings changed.
        if not self._account_devices_loaded:
            _LOGGER.info(
                "Reauth device list unavailable; keeping entities for %s",
                entry.entry_id,
            )
            return True
        fresh = {
            str(getattr(device, "device_id", "") or "")
            for device in self._account_devices
        }
        fresh.discard("")
        current = {str(device_id) for device_id in coordinator.devices}
        if coordinator.is_local:
            selected = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
            unchanged = bool(selected) and selected in fresh and selected in current
        else:
            unchanged = current == fresh
        if unchanged:
            _LOGGER.info(
                "Reauth bound devices unchanged for %s; skipping entry reload",
                entry.entry_id,
            )
        else:
            _LOGGER.info(
                "Reauth bound devices changed for %s current=%s fresh=%s; reloading",
                entry.entry_id,
                sorted(current),
                sorted(fresh),
            )
        return unchanged

    async def async_step_creation(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Exchange the authorization code once per flow, even if continued twice.

        Home Assistant's flow manager does not lock a flow while a step is awaited,
        and ``flow.cur_step`` stays on "creation" until this step returns. The token
        exchange and the account load after it take several seconds, so a second GET
        on the same flow during that window (another panel page or a missed progress
        event) runs this step again with the same ``external_data``. The token
        endpoint accepts the authorization code only once: the repeated exchange is
        rejected (40110), aborts the flow and makes the first call fail with
        UnknownFlow. Run the step once and share its result instead.
        """
        if self._creation_task is None:
            self._creation_task = asyncio.ensure_future(
                super().async_step_creation(user_input)
            )
        task = self._creation_task
        try:
            # shield: a cancelled request must not cancel the shared exchange.
            return await asyncio.shield(task)
        except asyncio.CancelledError:
            # Only the exchange itself being cancelled drops the cache; a cancelled
            # caller keeps waiting on the still-running exchange.
            if task.cancelled() and self._creation_task is task:
                self._creation_task = None
            raise
        except Exception:
            # A failed exchange must not stay cached, or every retry of this step
            # on the same flow re-raises the old error until the flow is abandoned.
            if task.done() and self._creation_task is task:
                self._creation_task = None
            raise

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> FlowResult:
        """Create config entry after PKCE browser login."""
        token = data.get("token") or {}
        try:
            await self._test_pkce_token(token)
        except CannotConnect:
            return self.async_abort(reason="cannot_connect")
        except InvalidAuth:
            return self.async_abort(reason="invalid_auth")
        except Exception:
            _LOGGER.exception("Unexpected error during PKCE OAuth setup")
            return self.async_abort(reason="unknown")

        self._pending_pkce_oauth = {
            "auth_implementation": data.get("auth_implementation"),
            "token": token,
        }
        if self._reauth_entry is not None:
            # Re-login asks which mower to show, the same picker as adding the
            # integration. The entry keeps its old data until a mower is picked in
            # _finish_pkce_reauth, so the switch check still compares the old login.
            mode = connection_mode_from_data(self._reauth_entry.data)
            self._pending_connection_mode = mode
            if mode == CONNECTION_MODE_LOCAL:
                return await self.async_step_local_device()
            return await self.async_step_cloud_device()
        mode = self._pending_connection_mode
        if mode == CONNECTION_MODE_LOCAL:
            return await self.async_step_local_device()
        return await self.async_step_cloud_device()

    async def _finish_pkce_reauth(
        self,
        connection_mode: str,
        local_device: dict[str, str | None] | None = None,
        cloud_device: dict[str, str | bool] | None = None,
        cloud_picker: dict[str, dict[str, str | bool]] | None = None,
    ) -> FlowResult:
        """Apply the login and the picked mower to the entry, then reload it."""
        entry = self._reauth_entry
        if entry is None:
            return self.async_abort(reason="unknown")
        if not self._pending_pkce_oauth:
            return self.async_abort(reason="missing_configuration")
        token = self._pending_pkce_oauth.get("token") or {}
        # Another account: the previous account's maps and reports go too. The ids
        # are taken now, because signed_in_entry_data removes the old devices.
        switched = account_switched(entry, token)
        data_targets = local_data_targets(self.hass, entry) if switched else set()
        entry_data: dict[str, Any] = {
            # Clears the signed-out marker; a different account also drops the
            # previous account's mowers and per-account data.
            **signed_in_entry_data(self.hass, entry, token),
            **self._pending_pkce_oauth,
            "auth_type": AUTH_TYPE_OAUTH_PKCE,
            CONF_CONNECTION_MODE: connection_mode,
        }
        # The selection replaces the stored one: keep no field of the previous
        # mower or the other mode.
        for key in (
            CONF_LOCAL_DEVICE_ID,
            CONF_LOCAL_DEVICE_NAME,
            CONF_LOCAL_DEVICE_HOST,
            CONF_LOCAL_CLIENT_IP,
            CONF_LOCAL_DEVICE_REGISTRY,
            CONF_LOCAL_MANUAL_SETUP,
            "cloud_device_id",
            "cloud_device_name",
            "cloud_device_status",
            "ha_local_query",
        ):
            entry_data.pop(key, None)
        if isinstance(self._ha_local_model_support, dict):
            entry_data["ha_local_query"] = ha_local_query_payload(
                self._ha_local_enabled,
                self._ha_local_reasons,
                self._ha_local_model_support,
            )
        if cloud_device is not None:
            entry_data["cloud_device_id"] = cloud_device["device_id"]
            entry_data["cloud_device_name"] = cloud_device["device_name"]
        if connection_mode == CONNECTION_MODE_CLOUD and cloud_picker:
            status_rows = cloud_device_status_payload(cloud_picker)
            if status_rows:
                entry_data["cloud_device_status"] = status_rows
        if local_device is not None:
            entry_data.update(
                {
                    CONF_LOCAL_DEVICE_ID: local_device["device_id"],
                    CONF_LOCAL_DEVICE_NAME: local_device["device_name"],
                    CONF_LOCAL_DEVICE_HOST: local_device["host"],
                    CONF_LOCAL_CLIENT_IP: local_device.get(CONF_LOCAL_CLIENT_IP) or "",
                }
            )
            registry = local_device.get(CONF_LOCAL_DEVICE_REGISTRY)
            if isinstance(registry, dict) and registry:
                entry_data[CONF_LOCAL_DEVICE_REGISTRY] = registry
            if self._local_manual_setup:
                entry_data[CONF_LOCAL_MANUAL_SETUP] = True
        title = (
            "Mammotion Local"
            if connection_mode == CONNECTION_MODE_LOCAL
            else "Mammotion Cloud"
        )
        _LOGGER.debug(
            "Applying re-login to entry=%s mode=%s account_switched=%s",
            entry.entry_id,
            connection_mode,
            switched,
        )
        self.hass.config_entries.async_update_entry(
            entry,
            title=title,
            data=entry_data,
        )
        async_clear_reauth_pending(self.hass, entry)
        if switched:
            await async_clear_local_data(
                self.hass, data_targets, reason="account switch"
            )
        # End this flow before setup returns. The login window and the panel
        # dialog both wait on the flow. Local setup loads the device list once
        # and rebuilds entities and the panel from that response.
        entry_id = entry.entry_id
        self.hass.async_create_task(
            self.hass.config_entries.async_reload(entry_id),
            f"mammotion_reauth_reload_{entry_id}",
        )
        return self.async_abort(reason="reauth_successful")

    async def _async_reload_account_devices(self) -> None:
        """Re-query GET /v1/mowers with the login token already held by this flow."""
        token = (self._pending_pkce_oauth or {}).get("token") or {}
        if not token:
            return
        sdk = MammotionSDK(log_to_file=False, cloud=resolve_cloud_environment(None))
        session = async_get_clientsession(self.hass)
        try:
            await asyncio.wait_for(sdk.initialize(session=session), timeout=30.0)
            success = await asyncio.wait_for(
                sdk.login_by_pkce_token(
                    token, client_id=active_cloud().pkce_client_id
                ),
                timeout=60.0,
            )
            if not success:
                return
            await self._load_account_devices_after_login(sdk)
        except Exception:
            _LOGGER.info("Refresh bound devices failed", exc_info=True)
        finally:
            try:
                await asyncio.wait_for(sdk.close(), timeout=10.0)
            except Exception:
                _LOGGER.debug("SDK close after device refresh failed", exc_info=True)

    async def async_step_cloud_device(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Pick one account mower. Every listed mower can be chosen, online or not."""
        errors: dict[str, str] = {}
        if user_input is not None and user_input.get(_REFRESH_BOUND_DEVICES):
            await self._async_reload_account_devices()
            user_input = None
        elif user_input is not None:
            picker = await self._async_build_local_device_picker_map(
                probe_lan=False, judge_model_support=True
            )
            selected = dict(picker.get(user_input.get("cloud_device", "")) or {})
            if not selected:
                errors["base"] = "cloud_device_not_found"
            elif not self._pending_pkce_oauth:
                errors["base"] = "invalid_auth"
            elif self._reauth_entry is not None:
                return await self._finish_pkce_reauth(
                    CONNECTION_MODE_CLOUD,
                    cloud_device=selected,
                    cloud_picker=picker,
                )
            else:
                return await self._create_pkce_config_entry(
                    CONNECTION_MODE_CLOUD,
                    cloud_device=selected,
                    cloud_picker=picker,
                )

        if not self._account_devices:
            return self.async_show_form(
                step_id="cloud_device",
                data_schema=vol.Schema({}),
                errors={"base": "no_cloud_devices"},
            )
        try:
            picker = await self._async_build_local_device_picker_map(
                probe_lan=False, judge_model_support=True
            )
        except Exception:
            _LOGGER.exception("ConfigFlow cloud_device picker failed")
            errors["base"] = "unknown"
            picker = {}
        if not picker and not errors:
            return self.async_show_form(
                step_id="cloud_device",
                data_schema=vol.Schema({}),
                errors={"base": "no_cloud_devices"},
            )
        flow_lang = await _resolve_config_flow_language(self.hass, self.context)
        status_map, _lan_prefix, _disabled_label = await _async_read_local_device_picker_strings(
            self.hass, language=flow_lang
        )
        return self.async_show_form(
            step_id="cloud_device",
            data_schema=_cloud_device_step_schema(
                picker,
                status_map=status_map,
            ),
            errors=errors,
        )

    async def async_step_local_device(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Pick one bound mower from a radio list; optional IP override below the list."""
        errors: dict[str, str] = {}
        # Re-login keeps the previously typed HA LAN IP as the starting value.
        client_ip = (
            str(self._reauth_entry.data.get(CONF_LOCAL_CLIENT_IP, "")).strip()
            if self._reauth_entry is not None
            else ""
        )
        if user_input is not None and user_input.get(_REFRESH_BOUND_DEVICES):
            client_ip = str(user_input.get(CONF_LOCAL_CLIENT_IP, "")).strip()
            await self._async_reload_account_devices()
            user_input = None
        elif user_input is not None:
            client_ip = str(user_input.get(CONF_LOCAL_CLIENT_IP, "")).strip()
            # The picker shows no LAN mark, so do not probe every mower's 7681.
            picker = await self._async_build_local_device_picker_map(
                probe_lan=False, hide_firmware_unsupported=True
            )
            selected = dict(picker.get(user_input.get("local_device", "")) or {})
            if not selected:
                errors["base"] = "local_device_not_found"
            elif selected.get("local_firmware_unsupported"):
                errors["base"] = "ha_local_firmware_unsupported"
            elif selected.get("ha_local_blocked"):
                errors["base"] = "ha_local_access_disabled"
            else:
                host = str(
                    user_input.get(CONF_LOCAL_DEVICE_HOST)
                    or selected.get("host")
                    or ""
                ).strip()
                if not host:
                    errors["base"] = "local_device_host_required"
                else:
                    selected["host"] = host
                    active_id = str(selected["device_id"])
                    selected[CONF_LOCAL_DEVICE_REGISTRY] = {
                        active_id: {
                            "device_name": str(selected["device_name"]),
                            "host": host,
                        }
                    }
                    config_data = await self._validation_config_data()
                    if config_data is None:
                        errors["base"] = "invalid_auth"
                    else:
                        # Local Access is on (checked above), so the mower is added even
                        # when it is powered off or the IP is wrong right now. The probe
                        # only explains why it is not connected yet; after setup the
                        # connection status and the switch dialog take over.
                        if error := await async_local_connection_error(
                            self.hass,
                            host,
                            active_id,
                            device_name=str(selected["device_name"]),
                            config_data=config_data,
                            client_ip=client_ip,
                        ):
                            _LOGGER.warning(
                                "Local probe for %s at %s failed (%s); adding it anyway",
                                selected["device_name"],
                                host,
                                error,
                            )
                        selected[CONF_LOCAL_CLIENT_IP] = client_ip
                        if not self._pending_pkce_oauth:
                            errors["base"] = "invalid_auth"
                        elif self._reauth_entry is not None:
                            return await self._finish_pkce_reauth(
                                CONNECTION_MODE_LOCAL, selected
                            )
                        else:
                            return await self._create_pkce_config_entry(
                                CONNECTION_MODE_LOCAL, selected
                            )

        if not self._account_devices:
            return await self.async_step_local_scan_failed()
        try:
            # The picker shows no LAN mark, so do not probe every mower's 7681.
            picker = await self._async_build_local_device_picker_map(
                probe_lan=False, hide_firmware_unsupported=True
            )
        except Exception:
            _LOGGER.exception("ConfigFlow local_device picker failed")
            errors["base"] = "unknown"
            picker = {}
        if not picker and not errors:
            return await self.async_step_local_scan_failed()
        flow_lang = await _resolve_config_flow_language(self.hass, self.context)
        status_map, lan_prefix, disabled_label = await _async_read_local_device_picker_strings(
            self.hass, language=flow_lang
        )
        return self.async_show_form(
            step_id="local_device",
            data_schema=_local_device_step_schema(
                self.hass,
                picker,
                user_input=user_input,
                client_ip=client_ip,
                status_map=status_map,
                lan_prefix=lan_prefix,
                disabled_label=disabled_label,
                language=flow_lang,
            ),
            errors=errors,
        )

    async def _async_build_local_device_picker_map(
        self,
        *,
        probe_lan: bool = True,
        judge_model_support: bool = False,
        hide_firmware_unsupported: bool = False,
    ) -> dict[str, dict[str, str | bool]]:
        return await async_build_local_device_picker_map(
            self._account_devices,
            self._account_hosts,
            account_device_details=self._account_device_details,
            ha_local_enabled=self._ha_local_enabled,
            ha_local_model_support=self._ha_local_model_support,
            judge_model_support=judge_model_support,
            probe_lan=probe_lan,
            hass=self.hass,
            ha_local_reasons=self._ha_local_reasons,
            hide_firmware_unsupported=hide_firmware_unsupported,
        )

    async def async_step_local_scan_failed(
        self, _user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Menu when LAN discovery found no mower."""
        return self.async_show_menu(
            step_id="local_scan_failed",
            menu_options=["retry_local_scan", "enter_manual_local"],
        )

    async def async_step_enter_manual_local(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manual mower IP/name fallback when discovery finds nothing."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                selected = _manual_local_device(user_input)
            except ValueError:
                selected = None
            if selected is None:
                errors["base"] = "invalid_input"
            else:
                config_data = await self._validation_config_data()
                client_ip = str(user_input.get(CONF_LOCAL_CLIENT_IP, "")).strip()
                if config_data is None:
                    errors["base"] = "invalid_auth"
                elif error := await async_local_connection_error(
                    self.hass,
                    str(selected["host"]),
                    str(selected["device_id"]),
                    device_name=str(selected["device_name"]),
                    config_data=config_data,
                    client_ip=client_ip,
                ):
                    errors["base"] = error
                else:
                    for device in self._account_devices:
                        if str(getattr(device, "device_name", "")).casefold() == selected[
                            "device_name"
                        ].casefold():
                            selected["device_id"] = str(device.device_id)
                            break
                    selected[CONF_LOCAL_CLIENT_IP] = client_ip
                    self._local_manual_setup = True
                    if not self._pending_pkce_oauth:
                        errors["base"] = "invalid_auth"
                    elif self._reauth_entry is not None:
                        return await self._finish_pkce_reauth(
                            CONNECTION_MODE_LOCAL, selected
                        )
                    else:
                        return await self._create_pkce_config_entry(
                            CONNECTION_MODE_LOCAL, selected
                        )
        return self.async_show_form(
            step_id="enter_manual_local",
            data_schema=_manual_local_schema(user_input or {}),
            errors=errors,
        )

    async def async_step_retry_local_scan(
        self, _user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Scan for local devices again."""
        return await self.async_step_local_device()

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> FlowResult:
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context.get("entry_id")
        )
        if self._reauth_entry is None:
            return self.async_abort(reason="unknown")
        mode = connection_mode_from_data(self._reauth_entry.data)
        return await self._async_start_cloud_pkce(connection_mode=mode)

    async def _test_pkce_token(self, token: dict[str, Any]) -> None:
        """Validate PKCE tokens and load account devices for local discovery."""
        _LOGGER.debug(
            "Testing PKCE OAuth token mode=%s", self._pending_connection_mode
        )
        sdk = MammotionSDK(log_to_file=False, cloud=resolve_cloud_environment(None))
        session = async_get_clientsession(self.hass)
        # These steps run after the browser token is saved and before the
        # reauth flow ends, so the panel stays on the loading screen until they finish.
        try:
            await asyncio.wait_for(sdk.initialize(session=session), timeout=30.0)
            success = await asyncio.wait_for(
                sdk.login_by_pkce_token(
                    token, client_id=active_cloud().pkce_client_id
                ),
                timeout=60.0,
            )
            if not success:
                raise InvalidAuth("Authentication failed - invalid credentials")
            _LOGGER.debug("PKCE OAuth token validated")
            # A new login is the only time the mower will accept a different short ticket.
            from robotmower_sdk.transport.local.lan_ticket import LanTicketStore

            await self.hass.async_add_executor_job(LanTicketStore().clear_all)
            # Same for client certificates: they were issued to the previous login and the
            # new account fetches its own on the next connect.
            await async_clear_local_certs(self.hass)
            # Both the local and cloud picker pages need this list, on first setup
            # and on re-login alike.
            if self._pending_connection_mode in (
                CONNECTION_MODE_LOCAL,
                CONNECTION_MODE_CLOUD,
            ):
                await self._load_account_devices_after_login(sdk)
        except InvalidAuth:
            raise
        except asyncio.TimeoutError as err:
            raise CannotConnect("Authentication timeout - please try again") from err
        except OSError as err:
            raise CannotConnect("Cannot reach Mammotion servers") from err
        except Exception as err:
            mapped = as_config_error(err)
            if isinstance(mapped, ConfigEntryAuthFailed):
                raise InvalidAuth(str(mapped)) from err
            if isinstance(mapped, HomeAssistantError):
                raise CannotConnect(str(mapped)) from err
            raise CannotConnect(str(err)) from err
        finally:
            try:
                await asyncio.wait_for(sdk.close(), timeout=10.0)
            except Exception:
                _LOGGER.debug("SDK close after PKCE credential test failed", exc_info=True)

    async def _load_account_devices_after_login(self, sdk: MammotionSDK) -> None:
        """Load the account mower list, switch/model support, and each mower's details.

        Both pickers need the details: they carry the status word and the LAN address.
        The per-mower calls run concurrently here (see below), so the loading dialog no
        longer waits on them one after another.
        """
        try:
            self._account_devices = list(
                await asyncio.wait_for(sdk.discover_devices(), timeout=40.0) or []
            )
            self._account_devices_loaded = True
            _LOGGER.debug(
                "Account devices loaded count=%d", len(self._account_devices)
            )
            # Replace IPs and details only after the list is in hand. If the refresh request fails, keep the previous result.
            self._account_hosts = {}
            self._account_device_details = {}
            # Model support first: the picker lists supported models only, so the
            # others need no details request. None (query failed) skips nobody.
            # mDNS and the switch query do not depend on each other, so they run together
            # and the sign-in dialog does not wait an extra round trip.
            mdns_hosts, switch_result = await asyncio.gather(
                async_mdns_device_hosts(self.hass),
                _query_ha_local_switch(sdk),
            )
            enabled, reasons, model_support = switch_result
            # mDNS first: write the mDNS answers into hosts by device name; later details
            # only fill the gaps.
            mdns_matched: set[str] = set()
            for device in self._account_devices:
                device_id = str(getattr(device, "device_id", "") or "")
                device_name = str(getattr(device, "device_name", "") or "").strip()
                mdns_host = mdns_hosts.get(device_name.casefold()) if device_name else None
                if device_id and mdns_host:
                    self._account_hosts[device_id] = mdns_host
                    mdns_matched.add(device_id)
            if mdns_matched:
                _LOGGER.debug("mDNS LAN addresses preferred, devices=%s", sorted(mdns_matched))
            # Keep None on failure: it must not read as "the query said every mower is off".
            self._ha_local_enabled = enabled
            self._ha_local_reasons = reasons or {}
            self._ha_local_model_support = model_support
            def _needs_details(device: Any) -> bool:
                device_name = str(getattr(device, "device_name", "") or "").strip()
                if (
                    model_support is not None
                    and model_support_state(model_support, device_name) == "no"
                ):
                    return False
                # Local mode hides a firmware without Local Access from its picker, so
                # that mower needs no details request there. Cloud mode still lists it
                # and shows its status, so the request stays.
                reason = str((reasons or {}).get(device_name.casefold()) or "")
                if (
                    self._pending_connection_mode == CONNECTION_MODE_LOCAL
                    and fail_reason_means_firmware_unsupported(reason)
                ):
                    return False
                # Local mode: the HA local switch is off, so this mower cannot open a local
                # session and details only add a status line.
                if (
                    self._pending_connection_mode == CONNECTION_MODE_LOCAL
                    and _device_ha_local_blocked(enabled, device_name)
                ):
                    return False
                # Cloud mode: the list row already gives online/offline, so an offline mower
                # does not need another cloud detail request just for its status.
                if (
                    self._pending_connection_mode == CONNECTION_MODE_CLOUD
                    and not _device_list_online(device)
                ):
                    return False
                return True

            supported = [
                device
                for device in _seed_account_hosts_from_devices(
                    self._account_hosts, self._account_devices
                )
                if _needs_details(device)
            ]

            async def _fetch_details(device: Any) -> Any:
                try:
                    return await asyncio.wait_for(
                        sdk.get_device_details(device.device_id, quiet=True),
                        timeout=15.0,
                    )
                except Exception:
                    _LOGGER.debug(
                        "get_device_details failed for id=%s name=%s",
                        getattr(device, "device_id", None),
                        getattr(device, "device_name", None),
                        exc_info=True,
                    )
                    return None

            # Fetch all mowers at the same time. Sequential calls took about 8 s each, so a
            # 25-mower account sat on the loading dialog for minutes; in parallel the dialog
            # waits about as long as the slowest mower (15 s cap). Results are written after
            # the gather, so the maps are not shared across those awaits.
            fetched = await asyncio.gather(*(_fetch_details(device) for device in supported))
            for device, details in zip(supported, fetched):
                if isinstance(details, dict):
                    self._account_device_details[str(device.device_id)] = details
                summary = _detail_network_summary(details)
                host = summary.get("resolved_lan_host")
                # Do not overwrite an address already resolved by mDNS: the reported wifiIp
                # may be a stale value from before a network change.
                if host and str(device.device_id) not in self._account_hosts:
                    self._account_hosts[str(device.device_id)] = str(host)
            _LOGGER.debug(
                "Account device details loaded requested=%d received=%d",
                len(supported),
                len(self._account_device_details),
            )
        except Exception:
            _LOGGER.info(
                "Could not load Open API device list/details after PKCE login; "
                "continuing with LAN scan",
                exc_info=True,
            )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""


class MammotionOptionsFlow(OptionsMenuMixin, config_entries.OptionsFlow):
    """Change the transport without asking for credentials again."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry
        self._local_candidates: dict[str, dict[str, str | None]] = {}
        self._account_hosts: dict[str, str] = {}
        self._account_device_details: dict[str, dict[str, Any]] = {}
        # None: query failed and no saved result, so nothing is blocked.
        self._ha_local_enabled: dict[str, int] | None = None
        # failReason per mower from the same query: names a firmware without Local Access.
        self._ha_local_reasons: dict[str, str] = {}
        self._account_devices_cache: list[Any] | None = None
        # This flow does not collect a new login. Home Assistant's OptionsFlow
        # has no refreshed-credential field, so the overlay stays empty and the
        # entry's stored token is what gets written back.
        self._new_credentials: dict[str, Any] = {}

    def _other_pkce_entry_uses_mode(self, mode: str) -> bool:
        """True when another PKCE entry already uses this connection mode."""
        for entry in self.hass.config_entries.async_entries(DOMAIN):
            if entry.entry_id == self._config_entry.entry_id:
                continue
            if entry.data.get("auth_type") != AUTH_TYPE_OAUTH_PKCE:
                continue
            if connection_mode_from_data(entry.data) == mode:
                return True
        return False

    async def _async_reload_for_mode_switch(self) -> None:
        """Reload this entry after the connection mode is written."""
        await self.hass.config_entries.async_reload(self._config_entry.entry_id)

    async def _async_switch_to_cloud(self) -> FlowResult:
        """Keep stored credentials and reload this entry as a cloud connection."""
        if self._other_pkce_entry_uses_mode(CONNECTION_MODE_CLOUD):
            return self.async_abort(reason="already_configured")
        if connection_mode_from_data(self._config_entry.data) != CONNECTION_MODE_CLOUD:
            self.hass.config_entries.async_update_entry(
                self._config_entry,
                title="Mammotion Cloud",
                data={
                    **self._config_entry.data,
                    CONF_CONNECTION_MODE: CONNECTION_MODE_CLOUD,
                    **self._new_credentials,
                },
            )
            await self._async_reload_for_mode_switch()
        return self.async_create_entry(title="", data=dict(self._config_entry.options))

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Settings menu: connection mode, account mowers (Local Access), log out.

        Entries on a removed sign-in method keep the old form with its re-auth error.
        """
        errors: dict[str, str] = {}
        if self._config_entry.data.get("auth_type") != AUTH_TYPE_OAUTH_PKCE:
            errors["base"] = "pkce_reauth_required"
        else:
            return self.async_show_menu(step_id="init", menu_options=OPTIONS_MENU_OPTIONS)
        current = connection_mode_from_data(self._config_entry.data)
        schema = _connection_mode_step_schema(default=current)
        if user_input is None or errors:
            return self.async_show_form(
                step_id="init", data_schema=schema, errors=errors
            )
        mode = user_input.get(CONF_CONNECTION_MODE, current)
        if mode not in (CONNECTION_MODE_CLOUD, CONNECTION_MODE_LOCAL):
            mode = CONNECTION_MODE_LOCAL
        if mode == CONNECTION_MODE_CLOUD:
            return await self._async_switch_to_cloud()
        return await self.async_step_local_device()

    async def async_step_local_device(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Select a local mower while retaining stored credentials."""
        errors: dict[str, str] = {}
        client_ip = str(self._config_entry.data.get(CONF_LOCAL_CLIENT_IP, "")).strip()
        if user_input is not None and user_input.get(_REFRESH_BOUND_DEVICES):
            typed_client_ip = str(user_input.get(CONF_LOCAL_CLIENT_IP, "")).strip()
            if typed_client_ip:
                client_ip = typed_client_ip
            # Only a refresh re-queries the device list and the HA switch.
            self._account_devices_cache = None
            user_input = None
        elif user_input is not None:
            client_ip = str(user_input.get(CONF_LOCAL_CLIENT_IP, "")).strip()
            picker = await async_build_local_device_picker_map(
                await self._account_devices(),
                self._account_hosts,
                account_device_details=self._account_device_details,
                ha_local_enabled=self._ha_local_enabled,
                ha_local_reasons=self._ha_local_reasons,
                hass=self.hass,
                # No LAN mark in the picker (see _local_device_select_option): skip the probe.
                probe_lan=False,
                # Local mode cannot open a session on a firmware without Local Access,
                # so the picker does not offer those mowers.
                hide_firmware_unsupported=True,
            )
            selected = dict(picker.get(user_input.get("local_device", "")) or {})
            if not selected:
                errors["base"] = "local_device_not_found"
            elif selected.get("local_firmware_unsupported"):
                errors["base"] = "ha_local_firmware_unsupported"
            elif selected.get("ha_local_blocked"):
                errors["base"] = "ha_local_access_disabled"
            else:
                active_id = str(selected["device_id"])
                host = str(
                    user_input.get(CONF_LOCAL_DEVICE_HOST)
                    or selected.get("host")
                    or ""
                ).strip()
                if not host:
                    errors["base"] = "local_device_host_required"
                else:
                    selected["host"] = host
                    registry = {
                        active_id: {
                            "device_name": str(selected["device_name"]),
                            "host": host,
                        }
                    }
                    config_data = {**self._config_entry.data, **self._new_credentials}
                    # The options flow does not log in again. Reuse the short ticket the mower already accepted, so a new ticket with the same exp is not rejected.
                    if error := await async_local_connection_error(
                        self.hass,
                        host,
                        active_id,
                        device_name=str(selected["device_name"]),
                        config_data=config_data,
                        client_ip=client_ip,
                        refresh_lan_ticket=False,
                    ):
                        # Same rule as adding the integration: Local Access is on, so
                        # switch to Local even if the mower is not connectable right now.
                        _LOGGER.warning(
                            "Local probe for %s at %s failed (%s); switching to Local anyway",
                            selected["device_name"],
                            host,
                            error,
                        )
                    if selected["device_name"] == self._config_entry.data.get(
                        CONF_LOCAL_DEVICE_NAME
                    ):
                        selected["device_id"] = (
                            self._config_entry.data.get(CONF_LOCAL_DEVICE_ID)
                            or selected["device_id"]
                        )
                    self.hass.config_entries.async_update_entry(
                        self._config_entry,
                        title="Mammotion Local",
                        data={
                            **self._config_entry.data,
                            CONF_CONNECTION_MODE: CONNECTION_MODE_LOCAL,
                            **self._new_credentials,
                            CONF_LOCAL_DEVICE_ID: selected["device_id"],
                            CONF_LOCAL_DEVICE_NAME: selected["device_name"],
                            CONF_LOCAL_DEVICE_HOST: selected["host"],
                            CONF_LOCAL_CLIENT_IP: client_ip,
                            CONF_LOCAL_DEVICE_REGISTRY: registry,
                        },
                    )
                    await self._async_reload_for_mode_switch()
                    return self.async_create_entry(title="", data=dict(self._config_entry.options))

        devices = await self._account_devices()
        if not devices:
            return await self.async_step_local_scan_failed()
        try:
            picker = await async_build_local_device_picker_map(
                devices,
                self._account_hosts,
                account_device_details=self._account_device_details,
                ha_local_enabled=self._ha_local_enabled,
                ha_local_reasons=self._ha_local_reasons,
                hass=self.hass,
                # No LAN mark in the picker (see _local_device_select_option): skip the probe.
                probe_lan=False,
                # Local mode cannot open a session on a firmware without Local Access,
                # so the picker does not offer those mowers.
                hide_firmware_unsupported=True,
            )
        except Exception:
            _LOGGER.exception("OptionsFlow local_device picker failed")
            errors["base"] = "unknown"
            picker = {}
        flow_lang = await _resolve_config_flow_language(self.hass, self.context)
        status_map, lan_prefix, disabled_label = await _async_read_local_device_picker_strings(
            self.hass, language=flow_lang
        )
        return self.async_show_form(
            step_id="local_device",
            data_schema=_local_device_step_schema(
                self.hass,
                picker,
                user_input=user_input,
                client_ip=client_ip,
                status_map=status_map,
                lan_prefix=lan_prefix,
                disabled_label=disabled_label,
                language=flow_lang,
            ),
            errors=errors,
        )

    async def async_step_local_scan_failed(
        self, _user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Menu when LAN discovery found no mower."""
        return self.async_show_menu(
            step_id="local_scan_failed",
            menu_options=["retry_local_scan", "enter_manual_local"],
        )

    async def async_step_enter_manual_local(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manual mower IP/name fallback when discovery finds nothing."""
        errors: dict[str, str] = {}
        defaults = user_input if user_input is not None else self._config_entry.data
        if user_input is not None:
            try:
                selected = _manual_local_device(user_input)
            except ValueError:
                selected = None
            if selected is None:
                errors["base"] = "invalid_input"
            else:
                config_data = {**self._config_entry.data, **self._new_credentials}
                client_ip = str(user_input.get(CONF_LOCAL_CLIENT_IP, "")).strip()
                # A manually entered IP is the same mode switch, so the short ticket must not be replaced either.
                if error := await async_local_connection_error(
                    self.hass,
                    str(selected["host"]),
                    str(selected["device_id"]),
                    device_name=str(selected["device_name"]),
                    config_data=config_data,
                    client_ip=client_ip,
                    refresh_lan_ticket=False,
                ):
                    errors["base"] = error
                else:
                    if selected["device_name"] == self._config_entry.data.get(
                        CONF_LOCAL_DEVICE_NAME
                    ):
                        selected["device_id"] = (
                            self._config_entry.data.get(CONF_LOCAL_DEVICE_ID)
                            or selected["device_id"]
                        )
                    self.hass.config_entries.async_update_entry(
                        self._config_entry,
                        title="Mammotion Local",
                        data={
                            **self._config_entry.data,
                            CONF_CONNECTION_MODE: CONNECTION_MODE_LOCAL,
                            **self._new_credentials,
                            CONF_LOCAL_DEVICE_ID: selected["device_id"],
                            CONF_LOCAL_DEVICE_NAME: selected["device_name"],
                            CONF_LOCAL_DEVICE_HOST: selected["host"],
                            CONF_LOCAL_CLIENT_IP: client_ip,
                            CONF_LOCAL_MANUAL_SETUP: True,
                        },
                    )
                    await self._async_reload_for_mode_switch()
                    return self.async_create_entry(title="", data=dict(self._config_entry.options))
        return self.async_show_form(
            step_id="enter_manual_local",
            data_schema=_manual_local_schema(defaults),
            errors=errors,
        )

    async def async_step_retry_local_scan(
        self, _user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Scan for local devices again."""
        return await self.async_step_local_device()

    async def _account_devices(self) -> list[Any]:
        # Reuse the device list and switch result within one options flow. Refresh clears the cache first.
        if self._account_devices_cache is not None:
            return self._account_devices_cache
        data = {**self._config_entry.data, **self._new_credentials}
        self._account_hosts = {}
        devices, self._account_hosts, self._account_device_details, enabled = (
            await async_load_account_devices_for_entry(
                self.hass,
                self._config_entry,
                merged_data=data,
                account_hosts=self._account_hosts,
            )
        )
        self._ha_local_enabled = enabled
        # The loader refreshes the stored query above, so the same answer also names the
        # mowers whose firmware lacks Local Access; the local picker hides those.
        saved_query = stored_ha_local_query(self._config_entry.data)
        self._ha_local_reasons = {} if saved_query is None else dict(saved_query[1] or {})
        self._account_devices_cache = devices
        return devices
