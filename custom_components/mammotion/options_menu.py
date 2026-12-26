"""Integration settings (options flow): connection mode, Local Access, account.

The options dialog opens on a menu:

* Connection settings: switch the account between Cloud and Local mode. Local mode is
  allowed when at least one supported mower has Local Access on; whether a mower is
  reachable right now does not matter (it keeps retrying after the switch).
* Local Access: lists each mower's Local Access state with what the current mode allows.
  HA never turns Local Access on or off itself; that happens on the account
  authorization page, so each entry links there.
* Log out: sign this entry out (token cleared, sessions closed). The entry stays, so
  the panel can show the sign-in prompt instead of the user having to remove and
  re-add the integration. Signing in again with a different account (that is how the
  account is switched) removes the previous account's mowers from HA.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    AUTH_TYPE_OAUTH_PKCE,
    CONF_CONNECTION_MODE,
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_DEVICE_REGISTRY,
    CONF_LOCAL_MANUAL_SETUP,
    CONNECTION_MODE_CLOUD,
    CONNECTION_MODE_LOCAL,
    DOMAIN,
    LEGACY_DOMAIN,
    connection_mode_from_data,
)
from .data_paths import clear_device_data

_LOGGER = logging.getLogger(__name__)

# Entry data set by Log out. Setup sees it and asks for sign-in
# instead of trying the cleared token.
CONF_LOGGED_OUT = "logged_out"
# Account (JWT ``sub``) that was signed out, so the next sign-in can tell whether the
# account changed after the token itself is gone.
CONF_LOGGED_OUT_ACCOUNT = "logged_out_account"
# Setup error text while signed out. The panel matches it to show "not signed in"
# instead of "sign-in expired"; keep the two in sync (mammotion-panel.js).
LOGGED_OUT_REASON = "Signed out of the Mammotion account"

# Entry data that belongs to one account's mowers. Dropped when a different account
# signs in, so the new account does not start on the old account's mower or IPs.
_ACCOUNT_DATA_KEYS = (
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_REGISTRY,
    CONF_LOCAL_MANUAL_SETUP,
    "ha_device_names",
    "ha_local_query",
    "cloud_device_id",
    "cloud_device_name",
    "cloud_device_status",
)

# Shown in a device list placeholder when the list is empty.
_EMPTY_LIST = "—"

MENU_OPTIONS = ["connection_mode", "local_access", "logout"]


def token_account_id(token: Any) -> str:
    """Account id (JWT ``sub``) of a stored token, or "" when it cannot be read.

    The signature is not checked: this only compares the account before and after a
    sign-in to decide whether old mowers must go. It never grants anything.
    """
    raw = token.get("access_token") if isinstance(token, Mapping) else None
    if not isinstance(raw, str) or raw.count(".") < 2:
        return ""
    part = raw.split(".")[1]
    try:
        claims = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    except (ValueError, TypeError):
        return ""
    if not isinstance(claims, dict):
        return ""
    return str(claims.get("sub") or "")


def is_logged_out(data: Mapping[str, Any]) -> bool:
    """True after Log out until the next successful sign-in."""
    return bool(data.get(CONF_LOGGED_OUT)) or not (data.get("token") or {})


def account_switched(entry: ConfigEntry, new_token: Mapping[str, Any]) -> bool:
    """True when ``new_token`` belongs to another account than the one signed in before.

    Unknown on either side counts as the same account: keep everything, as reauth did
    before. Split out so the reauth flow can collect the old mowers' data folders before
    signed_in_entry_data removes their devices.
    """
    previous = str(entry.data.get(CONF_LOGGED_OUT_ACCOUNT) or "") or token_account_id(
        entry.data.get("token")
    )
    current = token_account_id(new_token)
    return bool(previous and current and previous != current)


def _entry_device_ids(hass: HomeAssistant, entry: ConfigEntry) -> set[str]:
    """Mower ids this entry knows: its HA devices plus the ids kept in entry data."""
    ids: set[str] = set()
    registry = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        for domain, value in device.identifiers:
            if domain in (DOMAIN, LEGACY_DOMAIN):
                ids.add(str(value))
    for key in (CONF_LOCAL_DEVICE_ID, "cloud_device_id"):
        value = str(entry.data.get(key) or "").strip()
        if value:
            ids.add(value)
    bound = entry.data.get(CONF_LOCAL_DEVICE_REGISTRY)
    if isinstance(bound, Mapping):
        ids.update(str(key) for key in bound)
    return ids


def local_data_targets(hass: HomeAssistant, entry: ConfigEntry) -> set[str] | None:
    """Mower ids whose mammotion_data may go with this entry; ``None`` means all of it.

    The data folders are per mower, not per entry. With other Mammotion entries, a mower
    one of them also uses keeps its data (same rule as the client certificates).
    Call before devices or entry data are removed, or the ids are lost.
    """
    others = [
        other
        for other in hass.config_entries.async_entries(DOMAIN)
        if other.entry_id != entry.entry_id
    ]
    if not others:
        return None
    keep: set[str] = set()
    for other in others:
        keep |= _entry_device_ids(hass, other)
    return _entry_device_ids(hass, entry) - keep


async def async_clear_local_data(
    hass: HomeAssistant, targets: set[str] | None, *, reason: str
) -> None:
    """Delete maps, job reports and fault records of ``targets`` (see local_data_targets).

    Never raises: signing out or removing the integration must not fail on a file.
    """
    if targets is not None and not targets:
        return
    try:
        removed = await hass.async_add_executor_job(
            clear_device_data, hass.config.path(""), targets
        )
    except Exception:
        _LOGGER.warning("Could not clear local Mammotion data (%s)", reason, exc_info=True)
        return
    _LOGGER.info(
        "Cleared local Mammotion data (%s): %s mowers, %d items removed",
        reason,
        "all" if targets is None else len(targets),
        removed,
    )


def signed_in_entry_data(
    hass: HomeAssistant,
    entry: ConfigEntry,
    new_token: Mapping[str, Any],
) -> dict[str, Any]:
    """Entry data to start from after a sign-in on this entry (reauth).

    Clears the signed-out markers. When the account differs from the one signed in
    before, the previous account's HA devices and per-account data are removed:
    after switching accounts the old mowers must not stay in HA.
    """
    data = {
        key: value
        for key, value in entry.data.items()
        if key not in (CONF_LOGGED_OUT, CONF_LOGGED_OUT_ACCOUNT)
    }
    if not account_switched(entry, new_token):
        return data
    _LOGGER.info("Signed in with a different account; removing the previous account's mowers")
    registry = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        registry.async_remove_device(device.id)
    for key in _ACCOUNT_DATA_KEYS:
        data.pop(key, None)
    return data


async def async_sign_out_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Close all sessions of this entry and drop its token; the entry stays.

    Unload first so no session still uses the tickets or certificates being cleared,
    then set up again: setup sees the signed-out marker, keeps the panel and raises
    ConfigEntryAuthFailed, which starts the sign-in (reauth) flow.
    """
    account = token_account_id(entry.data.get("token"))
    # Collected before the account data below is dropped; the folders are deleted only
    # after unload, so no running session writes a map or report back afterwards.
    data_targets = local_data_targets(hass, entry)
    # Mower names, serials, LAN IPs and the cached device list belong to the signed-out
    # account. HA devices stay (unavailable) so automations survive signing in again;
    # setup rebuilds this data from the account after the next sign-in.
    data = {
        key: value
        for key, value in entry.data.items()
        if key != "reauth_pending" and key not in _ACCOUNT_DATA_KEYS
    }
    data["token"] = {}
    data[CONF_LOGGED_OUT] = True
    if account:
        data[CONF_LOGGED_OUT_ACCOUNT] = account
    hass.config_entries.async_update_entry(entry, data=data)
    await hass.config_entries.async_unload(entry.entry_id)
    # Short tickets and client certificates were issued to this login.
    from robotmower_sdk.transport.local.lan_ticket import LanTicketStore

    from .runtime_local import async_clear_local_certs

    try:
        await hass.async_add_executor_job(LanTicketStore().clear_all)
    except Exception:
        _LOGGER.warning("Could not clear local short tickets on sign-out", exc_info=True)
    await async_clear_local_certs(hass)
    # Garden map, job history and fault records of the signed-out account.
    await async_clear_local_data(hass, data_targets, reason="sign-out")
    await hass.config_entries.async_setup(entry.entry_id)


@dataclass
class AccountMower:
    """One account mower with its Local Access state, for the settings dialogs."""

    device_name: str
    label: str
    # yes / no / unknown, as model_support_state returns.
    support: str
    # True only for enabled=1; None when the Local Access query gave no answer.
    local_access: bool | None
    # Account device id; empty for mowers known only from the saved query.
    device_id: str = ""
    # Local mode would give this mower a connection: Local Access on and a LAN address known.
    # None when not checked (only the Local mode precheck and the settings list ask for it).
    local_ready: bool | None = None
    # Cloud device details, filled by the same address lookup. online is None when the
    # detail request failed or the model is unsupported, so the settings list shows unknown.
    online: bool | None = None
    # LAN address the cloud reported (wifiIp) or the copy saved for this mower.
    host: str = ""
    # True when the address lookup ran: an empty host then means "no address known",
    # not "not checked". The settings list needs that difference for LAN Status.
    host_checked: bool = False
    # Cloud reports the mower no longer bound to this account (50501 on details).
    device_unbound: bool = False
    # LAN admission probe result: "available", a refusal token ("unreachable",
    # "subnet_mismatch", ...) or None when the probe did not run or gave no verdict.
    # Only known addresses of supported mowers with Local Access on are probed.
    lan_probe: str | None = None


@dataclass
class AccountLocalState:
    """Account mowers and Local Access, read live for one settings step."""

    # None when the mowers were read; otherwise reauth_required, device_list_failed
    # or cannot_connect.
    error: str | None = None
    mowers: list[AccountMower] = field(default_factory=list)
    # False when the Local Access query failed (enabled is then unknown).
    query_ok: bool = False
    # True when the mowers come from the copy saved at the last successful query.
    from_saved: bool = False


def _mowers_from_devices(
    devices: list[Any],
    enabled: Mapping[str, int] | None,
    support: Mapping[str, bool] | None,
) -> list[AccountMower]:
    from .config_flow import model_support_state
    from .utils import normalize_nickname_display

    mowers: list[AccountMower] = []
    for device in devices:
        name = str(getattr(device, "device_name", "") or "").strip()
        if not name:
            continue
        nickname = normalize_nickname_display(getattr(device, "nickname", None)) or ""
        label = f"{nickname} ({name})" if nickname and nickname != name else name
        mowers.append(
            AccountMower(
                device_name=name,
                label=label,
                support=model_support_state(support, name),
                local_access=None if enabled is None else enabled.get(name.casefold()) == 1,
                device_id=str(getattr(device, "device_id", "") or ""),
            )
        )
    return mowers


def _mowers_from_saved_query(entry: ConfigEntry) -> list[AccountMower]:
    """Mowers known from the saved Local Access answer, when the account is unreachable."""
    from .config_flow import model_support_state, stored_ha_local_query

    saved = stored_ha_local_query(entry.data)
    if saved is None:
        return []
    enabled, _reasons, support = saved
    names = dict.fromkeys([*enabled, *support])
    return [
        AccountMower(
            device_name=name,
            label=name,
            support=model_support_state(support, name),
            local_access=enabled.get(name) == 1,
        )
        for name in names
    ]


# Mower details are reused across dialog openings: looking at the settings page twice
# must not repeat the cloud round trip. Kept short because online state changes.
_SETTINGS_DETAILS_TTL = 300.0
# One slow mower must not hold the page for tens of seconds. On timeout its state stays
# unknown (not offline) and the next opening asks again.
_SETTINGS_DETAIL_TIMEOUT = 5.0
_SETTINGS_DETAIL_CONCURRENCY = 5
_settings_details_cache: dict[tuple[str, str], tuple[float, dict[str, Any]]] = {}


async def _async_mower_detail(
    entry: ConfigEntry, sdk: Any, device_id: str
) -> dict[str, Any] | None:
    """Details of one mower, from the short-lived cache or the cloud.

    ``None`` means the lookup failed or timed out, so the caller keeps unknown rather
    than reading a failure as offline. Failures are not cached; unbound is, since it is
    a stable answer from the cloud.
    """
    from robotmower_sdk.core.exceptions import DeviceNotBoundError

    key = (entry.entry_id, device_id)
    now = time.monotonic()
    cached = _settings_details_cache.get(key)
    if cached is not None and now - cached[0] < _SETTINGS_DETAILS_TTL:
        return cached[1]
    try:
        detail = await asyncio.wait_for(
            sdk.get_device_details(device_id, quiet=True),
            timeout=_SETTINGS_DETAIL_TIMEOUT,
        )
    except DeviceNotBoundError:
        detail = {"device_unbound": True}
    except Exception:
        _LOGGER.debug(
            "Settings: mower details failed for id=%s", device_id, exc_info=True
        )
        return None
    if not isinstance(detail, dict):
        return None
    if len(_settings_details_cache) > 256:
        for old_key in [
            item
            for item, (stamp, _detail) in _settings_details_cache.items()
            if now - stamp >= _SETTINGS_DETAILS_TTL
        ]:
            _settings_details_cache.pop(old_key, None)
    _settings_details_cache[key] = (now, detail)
    return detail


# A LAN probe opens a TLS/WebSocket handshake per mower, so the verdict is reused for a
# moment when the dialog is reopened; it is not a live link state.
_SETTINGS_LAN_PROBE_TTL = 30.0
# TCP connect budget plus the admission handshake; past it the answer stays unknown
# instead of blocking the page.
_SETTINGS_LAN_PROBE_TIMEOUT = 2.0
_settings_lan_probe_cache: dict[tuple[str, str, str], tuple[float, str | None]] = {}
# Refusal reasons shown as their own word; any other refusal reads as unavailable.
_SETTINGS_LAN_REFUSAL_TOKENS = frozenset({"unreachable", "subnet_mismatch"})


async def _async_probe_lan_status(
    hass: HomeAssistant, entry: ConfigEntry, mower: AccountMower
) -> str | None:
    """Probe whether this mower admits Home Assistant on the LAN.

    Returns "available", a refusal token, or None when the probe could not tell (no
    verdict is cached, so a later opening asks again). Unsupported models, Local Access
    off and mowers without an address are not probed: their LAN service is not usable.
    """
    if mower.support != "yes" or mower.local_access is not True or not mower.host:
        return None
    key = (entry.entry_id, mower.device_id or mower.device_name, mower.host)
    now = time.monotonic()
    cached = _settings_lan_probe_cache.get(key)
    if cached is not None and now - cached[0] < _SETTINGS_LAN_PROBE_TTL:
        return cached[1]
    from .panel_local_devices import async_probe_panel_local_host_detail

    try:
        usable, reason = await asyncio.wait_for(
            async_probe_panel_local_host_detail(
                mower.host, hass, device_name=mower.device_name
            ),
            timeout=_SETTINGS_LAN_PROBE_TIMEOUT,
        )
    except Exception:
        _LOGGER.debug(
            "Settings: LAN probe failed for %s", mower.device_name, exc_info=True
        )
        return None
    # A TCP-only answer comes back usable with reason "unverified": keep that word so the
    # table does not report a LAN the certificate check never confirmed.
    token = str(reason or "available") if usable else str(reason or "unreachable")
    if len(_settings_lan_probe_cache) > 256:
        for old_key in [
            item
            for item, (stamp, _token) in _settings_lan_probe_cache.items()
            if now - stamp >= _SETTINGS_LAN_PROBE_TTL
        ]:
            _settings_lan_probe_cache.pop(old_key, None)
    _settings_lan_probe_cache[key] = (now, token)
    return token


async def _async_mark_local_ready(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: Any,
    devices: list[Any],
    mowers: list[AccountMower],
) -> None:
    """Fill each supported mower's online, LAN address, LAN probe and ``local_ready``.

    Only supported models are looked up: an unsupported model is not loaded by the
    integration at all, so its row stays unknown and costs no cloud request. The detail
    requests run together with a short per-request timeout, and a fresh result is reused
    for ``_SETTINGS_DETAILS_TTL`` so reopening the dialog is instant. Mowers with Local
    Access on and an address are also probed on the LAN, so the table reports whether
    the mower really admits this Home Assistant, not merely that an address is known.
    """
    from .config_flow import (
        _detail_network_summary,
        _device_list_online,
        _details_are_cloud_online,
        _seed_account_hosts_from_devices,
        async_mdns_device_hosts,
    )
    from .panel_local_devices import _device_status_from_details
    from .panel_local_registry import normalize_local_device_registry

    wanted = [mower for mower in mowers if mower.device_id and mower.support == "yes"]
    if not wanted:
        return
    # A list row may already carry its LAN address; seeding it costs no request.
    by_id = {str(getattr(device, "device_id", "") or ""): device for device in devices}
    connection_mode = connection_mode_from_data(entry.data)
    hosts: dict[str, str] = {}
    _seed_account_hosts_from_devices(
        hosts, [by_id[mower.device_id] for mower in wanted if mower.device_id in by_id]
    )
    # mDNS first: the LAN address it returns right away is more reliable than the
    # stale IP stored from the cloud. Run it in parallel with the detail requests so
    # opening the settings page does not wait for mDNS.
    semaphore = asyncio.Semaphore(_SETTINGS_DETAIL_CONCURRENCY)

    def _skips_detail(mower: AccountMower) -> bool:
        """Do not ask for details when the answer cannot add anything.

        In local mode a mower whose local switch is off cannot open a local session, so
        details only add a status line; in cloud mode the list row already carries the
        offline state and an offline mower does not need another cloud detail request.
        """
        if connection_mode == CONNECTION_MODE_LOCAL and mower.local_access is False:
            return True
        device = by_id.get(mower.device_id)
        return (
            connection_mode == CONNECTION_MODE_CLOUD
            and device is not None
            and not _device_list_online(device)
        )

    async def _fetch(mower: AccountMower) -> tuple[str, dict[str, Any] | None]:
        if _skips_detail(mower):
            return mower.device_id, None
        async with semaphore:
            return mower.device_id, await _async_mower_detail(entry, sdk, mower.device_id)

    detail_results, mdns_hosts = await asyncio.gather(
        asyncio.gather(*(_fetch(mower) for mower in wanted)),
        async_mdns_device_hosts(hass),
    )
    details = dict(detail_results)

    saved = normalize_local_device_registry(entry.data.get(CONF_LOCAL_DEVICE_REGISTRY))
    current_id = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
    current_host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST) or "").strip()
    for mower in wanted:
        detail = details.get(mower.device_id) or {}
        mower.device_unbound = bool(detail.get("device_unbound"))
        if mower.device_unbound:
            mower.local_ready = False
            # An unbound mower's details are only the unbound marker, so online stays unknown.
            continue
        # Only a fetched detail says anything about online. A failed request must show
        # unknown instead of being read as offline.
        if detail:
            mower.online = _details_are_cloud_online(
                detail, _device_status_from_details(detail)
            )
        elif _skips_detail(mower):
            # When details are skipped on purpose, the list row's online flag is the best
            # answer this row can get.
            list_device = by_id.get(mower.device_id)
            mower.online = (
                None if list_device is None else _device_list_online(list_device)
            )
        host = str(mdns_hosts.get(str(mower.device_name or "").strip().casefold()) or "").strip()
        if not host:
            host = str(_detail_network_summary(detail).get("resolved_lan_host") or "").strip()
        if not host:
            host = str(hosts.get(mower.device_id) or "").strip()
        if not host:
            host = str((saved.get(mower.device_id) or {}).get("host") or "").strip()
        if not host and mower.device_id == current_id:
            host = current_host
        mower.host = host
        mower.host_checked = True
        # Unchanged meaning: Local mode only connects this mower with Local Access on and an address.
        mower.local_ready = bool(mower.local_access) and bool(host)

    # Probe only what can really be used: supported, Local Access on, an address known.
    # The probes are independent and each has its own timeout; a probe that gives no
    # verdict leaves LAN Status unknown rather than blocking the dialog.
    probe_targets = [
        mower
        for mower in wanted
        if mower.local_access is True and mower.host
    ]
    if not probe_targets:
        return
    semaphore = asyncio.Semaphore(_SETTINGS_DETAIL_CONCURRENCY)

    async def _probe(mower: AccountMower) -> tuple[AccountMower, str | None]:
        async with semaphore:
            return mower, await _async_probe_lan_status(hass, entry, mower)

    for mower, token in await asyncio.gather(*(_probe(item) for item in probe_targets)):
        mower.lan_probe = token


async def async_account_local_state(
    hass: HomeAssistant, entry: ConfigEntry, *, check_hosts: bool = False
) -> AccountLocalState:
    """Sign in with the stored token and read mowers plus Local Access.

    A temporary SDK is used, as the device picker did: the running entry may be in
    Local mode or not loaded at all (signed out, setup error). A successful Local
    Access query also refreshes the copy saved on the entry.
    """
    from .cloud_env import active_cloud
    from .config_flow import (
        MammotionSDK,
        async_refresh_stored_ha_local_query,
        resolve_cloud_environment,
    )
    from .exceptions import as_config_error

    if is_logged_out(entry.data):
        return AccountLocalState(error="reauth_required")
    sdk = MammotionSDK(log_to_file=False, cloud=resolve_cloud_environment(None))
    try:
        await asyncio.wait_for(
            sdk.initialize(session=async_get_clientsession(hass)), timeout=30.0
        )
        _LOGGER.debug("Settings: signing in with stored PKCE token")
        signed_in = await asyncio.wait_for(
            sdk.login_by_pkce_token(
                entry.data.get("token") or {}, client_id=active_cloud().pkce_client_id
            ),
            timeout=60.0,
        )
        if not signed_in:
            return AccountLocalState(error="reauth_required")
        _LOGGER.debug("Settings: signed in; listing account devices")
        try:
            devices = list(await asyncio.wait_for(sdk.discover_devices(), timeout=40.0) or [])
        except Exception as err:
            if isinstance(as_config_error(err), ConfigEntryAuthFailed):
                return AccountLocalState(error="reauth_required")
            _LOGGER.info("Settings: account device list failed", exc_info=True)
            return AccountLocalState(error="device_list_failed")
        enabled, _reasons, support = await async_refresh_stored_ha_local_query(
            hass, entry, sdk
        )
        if enabled is None or not isinstance(support, dict):
            return AccountLocalState(
                mowers=_mowers_from_devices(devices, None, None), query_ok=False
            )
        mowers = _mowers_from_devices(devices, enabled, support)
        if check_hosts:
            try:
                await _async_mark_local_ready(hass, entry, sdk, devices, mowers)
            except Exception:
                # Unknown addresses leave local_ready None; the precheck then does not block on them.
                _LOGGER.info("Settings: mower address lookup failed", exc_info=True)
        return AccountLocalState(mowers=mowers, query_ok=True)
    except (asyncio.TimeoutError, TimeoutError, OSError):
        _LOGGER.info("Settings: Mammotion cloud not reachable", exc_info=True)
        return AccountLocalState(error="cannot_connect")
    except Exception as err:
        if isinstance(as_config_error(err), ConfigEntryAuthFailed):
            return AccountLocalState(error="reauth_required")
        _LOGGER.info("Settings: account check failed", exc_info=True)
        return AccountLocalState(error="cannot_connect")
    finally:
        try:
            await asyncio.wait_for(sdk.close(), timeout=10.0)
        except Exception:
            _LOGGER.debug("Settings: SDK close failed", exc_info=True)


async def async_account_local_state_or_saved(
    hass: HomeAssistant, entry: ConfigEntry, *, check_hosts: bool = False
) -> AccountLocalState:
    """Live state, falling back to the saved Local Access answer.

    Only for notices (confirm before Cloud, log out, Local Access list): an old
    answer is better than none there. Mode checks use the live state only.
    ``check_hosts`` also fills each mower's online and LAN address, which the
    Local Access list shows; the saved fallback has neither, so those stay unknown.
    """
    state = await async_account_local_state(hass, entry, check_hosts=check_hosts)
    if state.error is None and state.query_ok:
        return state
    saved = _mowers_from_saved_query(entry)
    if not saved:
        return state
    return AccountLocalState(error=state.error, mowers=saved, query_ok=True, from_saved=True)


def _bullet_list(labels: list[str]) -> str:
    return "\n".join(f"- {label}" for label in labels) if labels else _EMPTY_LIST


# Field labels and value words of the Local Access list. Both are translated per
# language via ``common.device_status_*`` (strings.json / translations); these English
# words are used when a language file or key is missing.
_SETTINGS_VALUE_FALLBACKS = {
    "device_name": "Device",
    "cloud_support": "Cloud Support",
    "local_access": "Local Access",
    "iot_status": "IoT Status",
    "lan_status": "LAN Status",
    "connection_status": "Connection Status",
    "availability": "Availability",
    "supported": "Supported",
    "unsupported": "Unsupported",
    "local_on": "Enabled",
    "local_off": "Disabled",
    "online": "Online",
    "offline": "Offline",
    "lan_available": "Available",
    "lan_unavailable": "Unavailable",
    "lan_unreachable": "Unreachable",
    "lan_subnet_mismatch": "Subnet mismatch",
    "connected": "Connected",
    "disconnected": "Disconnected",
    "failed": "Failed",
    "yes": "Yes",
    "no": "No",
    "unknown": "Unknown",
}


async def _settings_value_texts(
    hass: HomeAssistant, language: str | None = None
) -> dict[str, str]:
    """Translated value words for the Local Access table, English when missing.

    The table itself is built in Python (one row per mower), so the words cannot
    come from the step's description template. Reading them from the shared
    ``common`` section keeps the table in the user's language. ``language`` is the
    signed-in user's profile language: ``hass.config.language`` is the system language
    and showed English headers to a user whose HA UI is Chinese.
    """
    from homeassistant.helpers.translation import async_get_translations

    try:
        translations = await async_get_translations(
            hass, language or hass.config.language, "common", integrations=[DOMAIN]
        )
    except Exception:
        _LOGGER.debug("Settings: device status translations unavailable", exc_info=True)
        translations = {}
    prefix = f"component.{DOMAIN}.common.device_status_"
    return {
        key: str(translations.get(prefix + key) or fallback)
        for key, fallback in _SETTINGS_VALUE_FALLBACKS.items()
    }


def _settings_md_text(text: str) -> str:
    """One line of the mower list: newlines collapse, so one mower cannot break the layout."""
    return str(text or "").replace("\n", " ").strip()


def _entry_coordinator(hass: HomeAssistant, entry: ConfigEntry) -> Any:
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not isinstance(entry_data, dict):
        return None
    return entry_data.get("coordinator")


def _settings_connection_status(
    coordinator: Any, mower: AccountMower, *, online: bool | None
) -> str | None:
    """Connected / disconnected / failed for one mower under the current mode.

    Local mode has one link per mower, so the running entry's store knows. Cloud mode
    shares one live stream: down while retrying is failed, down otherwise is
    disconnected; with the stream up a mower counts as connected only while online,
    and an unknown online state stays unknown instead of claiming a link.
    """
    if coordinator is None:
        # Entry not running (signed out, setup error): nothing is connected. Saying so
        # is accurate, but an unknown answer would also be; report disconnected.
        return "disconnected"
    if coordinator.is_local:
        if mower.device_id not in coordinator.devices:
            return "disconnected"
        status = str(
            (coordinator.get_device_store(mower.device_id) or {}).get(
                "local_connection_status"
            )
            or ""
        ).strip().lower()
        if status == "connected":
            return "connected"
        if status == "failed":
            return "failed"
        return "disconnected"
    if not coordinator.live_connected:
        return (
            "failed"
            if getattr(coordinator, "live_connect_pending", False)
            else "disconnected"
        )
    if online is None:
        return None
    return "connected" if online else "disconnected"


def _settings_lan_status(mower: AccountMower) -> str | None:
    """LAN available / unreachable / subnet mismatch / unavailable / unknown.

    Unsupported models and Local Access off mean the LAN service is not available.
    Otherwise the admission probe decides: a mower that admits this Home Assistant is
    available, a refusal shows why (unreachable, subnet_mismatch). A probe that did not
    run or timed out leaves it unknown instead of guessing from the address alone.
    """
    if mower.device_unbound or mower.support == "no" or mower.local_access is False:
        return "unavailable"
    if mower.local_access is None or not mower.host_checked:
        return None
    if not mower.host:
        return "unavailable"
    if mower.lan_probe == "available":
        return "available"
    if mower.lan_probe in _SETTINGS_LAN_REFUSAL_TOKENS:
        return str(mower.lan_probe)
    # TCP answered but the certificate check did not run: the LAN service may still
    # refuse HA, so the table keeps "unknown" rather than claiming it is available.
    if mower.lan_probe == "unverified":
        return None
    if mower.lan_probe:
        return "unavailable"
    return None


def _settings_availability(
    mower: AccountMower, mode: str, online: bool | None
) -> bool | None:
    """Whether the current mode can connect this mower right now.

    Cloud mode needs a supported model and an online mower. Local mode needs Local
    Access on and a known LAN address. A value that is not known yet yields None.
    """
    if mower.device_unbound or mower.support == "no":
        return False
    if mower.support != "yes":
        return None
    if mode == CONNECTION_MODE_LOCAL:
        if mower.local_access is False:
            return False
        if mower.local_access is None or not mower.host_checked:
            return None
        return bool(mower.host)
    if online is None:
        return None
    return bool(online)


# Token -> word key for one table row. The words live in ``common.device_status_*``.
# The same tokens go to the panel, which words the table in the UI language.
_SETTINGS_ROW_WORD_KEYS: dict[str, dict[str, str]] = {
    "support": {"yes": "supported", "no": "unsupported", "unknown": "unknown"},
    "access": {"on": "local_on", "off": "local_off", "unknown": "unknown"},
    "iot": {"online": "online", "offline": "offline", "unknown": "unknown"},
    "lan": {
        "available": "lan_available",
        "unavailable": "lan_unavailable",
        "unreachable": "lan_unreachable",
        "subnet_mismatch": "lan_subnet_mismatch",
        "unknown": "unknown",
    },
    "conn": {
        "connected": "connected",
        "disconnected": "disconnected",
        "failed": "failed",
        "unknown": "unknown",
    },
    "avail": {"yes": "yes", "no": "no", "unknown": "unknown"},
}

# Column order of the settings table: the mower name, then Cloud Support first, as the
# product doc lists the fields. ``None`` marks the name column, which is not a token.
_SETTINGS_TABLE_COLUMNS: tuple[tuple[str, str | None], ...] = (
    ("device_name", None),
    ("cloud_support", "support"),
    ("local_access", "access"),
    ("iot_status", "iot"),
    ("lan_status", "lan"),
    ("connection_status", "conn"),
    ("availability", "avail"),
)


def _settings_bool_token(
    value: bool | None, true_token: str, false_token: str
) -> str:
    """Token for a tri-state flag; None stays unknown rather than becoming false."""
    if value is None:
        return "unknown"
    return true_token if value else false_token


def _settings_cell(text: str) -> str:
    """One table cell: no newlines and no pipes, so a name cannot break the row."""
    return _settings_md_text(text).replace("|", "/")


def _settings_device_cells(
    hass: HomeAssistant,
    entry: ConfigEntry,
    mowers: list[AccountMower],
    mode: str,
) -> list[dict[str, str]]:
    """One row of status tokens per mower, in table order.

    The list is rendered twice: ``_settings_device_rows`` makes the markdown table for
    HA's own options dialog, and the panel words the same tokens in the UI language.
    Both read these tokens, so the two tables cannot disagree about a mower.
    """
    coordinator = _entry_coordinator(hass, entry)
    cells: list[dict[str, str]] = []
    for mower in mowers:
        store: Mapping[str, Any] = {}
        if (
            coordinator is not None
            and mower.device_id
            and mower.device_id in coordinator.devices
        ):
            store = coordinator.get_device_store(mower.device_id) or {}
        # The cloud detail is the primary source; a live push can fill it while the
        # detail request failed.
        live_online = store.get("online")
        if mode == CONNECTION_MODE_CLOUD:
            # Cloud mode: the live SSE/push flag is the IoT state itself and is fresher
            # than a detail cached for up to _SETTINGS_DETAILS_TTL.
            online = live_online if isinstance(live_online, bool) else mower.online
        else:
            # Local mode: the live flag tracks the LAN session, not IoT. Only the cloud
            # detail answers this column; with no detail the answer is unknown, not
            # offline (DCM-4840).
            online = mower.online
        connection = _settings_connection_status(coordinator, mower, online=online)
        availability = _settings_availability(mower, mode, online)
        cells.append(
            {
                "name": _settings_cell(mower.label),
                "support": mower.support
                if mower.support in ("yes", "no")
                else "unknown",
                "access": _settings_bool_token(mower.local_access, "on", "off"),
                "iot": _settings_bool_token(online, "online", "offline"),
                "lan": _settings_lan_status(mower) or "unknown",
                "conn": connection or "unknown",
                "avail": _settings_bool_token(availability, "yes", "no"),
            }
        )
    return cells


def _settings_device_rows(
    cells: list[dict[str, str]], texts: Mapping[str, str]
) -> str:
    """Borderless markdown table: one header row, then one row per mower.

    Seven columns do not fit as long paragraphs; a table keeps each field under its
    header. HA's dialog renders the table from this string (system language); the panel
    renders the same cells from the tokens in the UI language.
    """
    if not cells:
        return _EMPTY_LIST
    lines = [
        "| " + " | ".join(texts[label] for label, _ in _SETTINGS_TABLE_COLUMNS) + " |",
        "| " + " | ".join("---" for _ in _SETTINGS_TABLE_COLUMNS) + " |",
    ]
    for cell in cells:
        words: list[str] = []
        for _label, token_key in _SETTINGS_TABLE_COLUMNS:
            if token_key is None:
                words.append(cell["name"])
            else:
                words.append(
                    texts[_SETTINGS_ROW_WORD_KEYS[token_key][cell[token_key]]]
                )
        lines.append("| " + " | ".join(words) + " |")
    # Blank line between mowers is not needed: the table rows are joined as one block.
    return "\n".join(lines)


def _settings_device_table(cells: list[dict[str, str]]) -> str:
    """The same rows as JSON tokens, for the panel to word in the UI language."""
    return json.dumps(cells, ensure_ascii=False)


class OptionsMenuMixin:
    """Settings menu steps for ``MammotionOptionsFlow``.

    Expects ``self._config_entry``, ``self.hass`` and the flow's
    ``_async_switch_to_cloud`` / ``_other_pkce_entry_uses_mode`` helpers.
    """

    _config_entry: ConfigEntry
    hass: HomeAssistant

    def _auth_page_placeholders(self) -> dict[str, str]:
        from .cloud_env import active_cloud

        return {"integration_device_url": active_cloud().integration_device_url}

    async def _async_handle_reauth_required(self) -> None:
        # The stored sign-in no longer works: start the sign-in flow now so the
        # notification and the panel prompt appear while the dialog says why.
        from .reauth import async_request_reauth

        if not is_logged_out(self._config_entry.data):
            await async_request_reauth(
                self.hass, self._config_entry, reason="options_account_check"
            )

    # ----- Connection settings -----

    async def async_step_connection_mode(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Pick Cloud or Local. Local is checked against the account before switching."""
        from .config_flow import _connection_mode_step_schema

        current = connection_mode_from_data(self._config_entry.data)
        errors: dict[str, str] = {}
        if user_input is not None:
            mode = user_input.get(CONF_CONNECTION_MODE, current)
            if mode not in (CONNECTION_MODE_CLOUD, CONNECTION_MODE_LOCAL):
                mode = current
            if mode == current:
                return self.async_create_entry(title="", data=dict(self._config_entry.options))
            if mode == CONNECTION_MODE_CLOUD:
                return await self.async_step_confirm_cloud()
            if self._other_pkce_entry_uses_mode(CONNECTION_MODE_LOCAL):
                return self.async_abort(reason="already_configured")
            # No account precheck here: switching to Local always opens the device
            # picker, because the user usually has to confirm or type the IP details
            # (mower IPv4, and the HA client IP when HA runs in Docker). The picker
            # itself blocks mowers with Local Access off and an empty device list.
            return await self.async_step_local_device()
        return self.async_show_form(
            step_id="connection_mode",
            data_schema=_connection_mode_step_schema(
                default=CONNECTION_MODE_LOCAL if errors else current
            ),
            errors=errors,
            description_placeholders=self._auth_page_placeholders(),
        )

    async def _async_local_mode_precheck(self) -> str | None:
        """Error key that blocks Local mode, or None to allow it.

        Only the account is checked. Local Access on does not mean the mower is
        reachable; an unreachable mower keeps retrying after the switch and the panel
        shows it as not connected, so Local mode is kept either way.
        """
        state = await async_account_local_state(
            self.hass, self._config_entry, check_hosts=True
        )
        if state.error == "reauth_required":
            await self._async_handle_reauth_required()
            return "reauth_required"
        if state.error is not None:
            return state.error
        if not state.query_ok:
            # Unknown answer: switching could land on a mode with nothing allowed.
            return "local_query_failed"
        compatible = [mower for mower in state.mowers if mower.support == "yes"]
        if not compatible:
            return "no_compatible_devices"
        enabled = [mower for mower in compatible if mower.local_access]
        if not enabled:
            return "no_local_access_enabled"
        # Local mode only connects mowers with a LAN address. When none of the enabled mowers
        # has one (offline, never reported Wi-Fi), the connection step forwards to the
        # device picker so the IPv4 can be typed there.
        # local_ready None means the lookup failed: do not block on an unknown answer.
        if all(mower.local_ready is False for mower in enabled):
            return "no_local_mower_reachable"
        return None

    async def _async_switch_to_local(self) -> FlowResult:
        """Write Local mode and reload; setup picks every connectable mower.

        The mower the panel opens on stays as stored; setup points it at a
        connectable mower when it is not one.
        """
        self.hass.config_entries.async_update_entry(
            self._config_entry,
            title="Mammotion Local",
            data={**self._config_entry.data, CONF_CONNECTION_MODE: CONNECTION_MODE_LOCAL},
        )
        await self.hass.config_entries.async_reload(self._config_entry.entry_id)
        return self.async_create_entry(title="", data=dict(self._config_entry.options))

    async def async_step_confirm_cloud(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Confirm before Cloud; name mowers that keep Local Access on."""
        if user_input is not None:
            result = await self._async_switch_to_cloud()
            if result.get("type") == "create_entry":
                # The shared helper finishes with empty options, which would wipe each
                # mower's selected task; finish with the stored options instead.
                return self.async_create_entry(
                    title="", data=dict(self._config_entry.options)
                )
            return result
        state = await async_account_local_state_or_saved(self.hass, self._config_entry)
        enabled = [mower.label for mower in state.mowers if mower.local_access]
        placeholders = {**self._auth_page_placeholders(), "devices": _bullet_list(enabled)}
        return self.async_show_form(
            step_id="confirm_cloud" if enabled else "confirm_cloud_plain",
            data_schema=vol.Schema({}),
            description_placeholders=placeholders,
        )

    async def async_step_confirm_cloud_plain(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        return await self.async_step_confirm_cloud(user_input)

    # ----- Local Access -----

    async def async_step_local_access(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Every account mower with its cloud support, Local Access and live link state.

        The product doc asks for the full device list here: Cloud Support (the model
        support flag from the Local Access query), Local Access, IoT status, LAN
        status, connection status and whether the current mode can connect it.
        Cloud mode: on → warn (turn it off), off → cannot be turned on.
        Local mode: on → can be turned off, off → turn on after signing in again.
        Both happen on the authorization page, which every text links to.
        """
        if user_input is not None:
            return self.async_create_entry(title="", data=dict(self._config_entry.options))
        # Online and LAN address need the per-mower detail request; without them the
        # list would show unknown for every other mower. A failed lookup only leaves
        # those two columns unknown, so the step still renders.
        state = await async_account_local_state_or_saved(
            self.hass, self._config_entry, check_hosts=True
        )
        errors: dict[str, str] = {}
        if state.error == "reauth_required" and not state.mowers:
            await self._async_handle_reauth_required()
            errors["base"] = "reauth_required"
        elif not state.mowers:
            errors["base"] = state.error or "local_query_failed"
        elif state.from_saved or not state.query_ok:
            errors["base"] = "local_query_stale"
        mode = connection_mode_from_data(self._config_entry.data)
        # The table header words follow the signed-in user's profile language, like the
        # panel; the system language showed English to a Chinese-profile user.
        try:
            from .config_flow import _resolve_config_flow_language

            table_language = await _resolve_config_flow_language(
                self.hass, getattr(self, "context", None)
            )
        except Exception:
            _LOGGER.debug("Settings: user language lookup failed", exc_info=True)
            table_language = None
        texts = await _settings_value_texts(self.hass, table_language)
        # The panel words the same rows in the UI language; HA's own dialog uses the
        # markdown table built here.
        cells = _settings_device_cells(
            self.hass, self._config_entry, state.mowers, mode
        )
        return self.async_show_form(
            step_id="local_access_local" if mode == CONNECTION_MODE_LOCAL else "local_access_cloud",
            data_schema=vol.Schema({}),
            errors=errors,
            description_placeholders={
                **self._auth_page_placeholders(),
                "device_rows": _settings_device_rows(cells, texts),
                "device_table": _settings_device_table(cells),
            },
        )

    async def async_step_local_access_local(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        return await self.async_step_local_access(user_input)

    async def async_step_local_access_cloud(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        return await self.async_step_local_access(user_input)

    # ----- Account -----

    async def async_step_logout(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Confirm, then sign out. Mowers with Local Access on are named first.

        HA cannot turn Local Access off; the confirm text links to the
        authorization page for that.
        """
        if user_input is not None:
            await async_sign_out_entry(self.hass, self._config_entry)
            return self.async_abort(reason="logged_out")
        if is_logged_out(self._config_entry.data):
            return self.async_abort(reason="already_logged_out")
        state = await async_account_local_state_or_saved(self.hass, self._config_entry)
        enabled = [mower.label for mower in state.mowers if mower.local_access]
        return self.async_show_form(
            step_id="logout" if enabled else "logout_plain",
            data_schema=vol.Schema({}),
            description_placeholders={
                **self._auth_page_placeholders(),
                "devices": _bullet_list(enabled),
            },
        )

    async def async_step_logout_plain(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        return await self.async_step_logout(user_input)


def options_menu_available(entry: ConfigEntry) -> bool:
    """The menu needs a PKCE entry; older sign-in methods must re-authenticate first."""
    return entry.data.get("auth_type") == AUTH_TYPE_OAUTH_PKCE
