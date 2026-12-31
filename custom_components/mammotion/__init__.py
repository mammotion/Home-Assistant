"""Mammotion SDK integration for Home Assistant."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.components.persistent_notification import async_create, async_dismiss
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.translation import async_get_translations

from .const import (
    AUTH_TYPE_OAUTH_PKCE,
    CONF_CONNECTION_MODE,
    CONF_LOCAL_DEVICE_ID,
    CONF_LOCAL_DEVICE_HOST,
    CONF_LOCAL_DEVICE_NAME,
    CONF_LOCAL_MANUAL_SETUP,
    CONNECTION_MODE_CLOUD,
    CONNECTION_MODE_LOCAL,
    DEVICE_DETAILS_REFRESH_HOURS,
    DOMAIN,
    PLATFORMS,
    connection_mode_from_data,
)
# Must run before any module imports robotmower_sdk, so a local source override
# is on sys.path ahead of the installed package.
from .sdk_bootstrap import ensure_local_sdk_path

ensure_local_sdk_path()

from .coordinator import MammotionDataUpdateCoordinator
from .data_paths import migrate_runtime_data
from .exceptions import as_config_error
from .error_codes import (
    async_refresh_error_descriptions,
    error_description_cache_path,
    load_error_description_overrides,
)
from .reauth import async_clear_reauth_pending
from .runtime_cloud import start_cloud_live
from .runtime_local import (
    async_require_local_websockets_at_setup,
    async_start_local_websockets_safe,
)
from .action_options import preload_action_descriptions
from .services import async_setup_services, async_unload_services
from .token_refresh import run_token_refresh_watcher
from .utils import with_timeout

from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import AuthenticationError

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    from homeassistant.components.application_credentials import (
        ClientCredential,
        async_import_client_credential,
    )
    from homeassistant.helpers import config_entry_oauth2_flow
    from homeassistant.setup import async_when_setup_or_start

    from .cloud_env import active_cloud
    from .device_trigger_filter import (
        async_hide_device_tracker_zone_triggers,
        async_hide_zone_target_triggers,
    )
    from .oauth import create_oauth_implementation
    from .map_http import register_map_view
    from .panel import register_panel
    from .panel_local_api import register_panel_local_api
    from .report_http import register_task_report_views

    await async_import_client_credential(
        hass,
        DOMAIN,
        ClientCredential(client_id=active_cloud().pkce_client_id, client_secret=""),
    )
    # PKCE implementation must be registered before config flow calls async_get_implementations.
    config_entry_oauth2_flow.async_register_implementation(
        hass, DOMAIN, create_oauth_implementation(hass)
    )

    async def _register_frontend(_hass: HomeAssistant, _comp: str) -> None:
        register_task_report_views(_hass)
        register_map_view(_hass)
        register_panel_local_api(_hass)
        await register_panel(_hass)

    async_when_setup_or_start(hass, "frontend", _register_frontend)
    async_setup_services(hass)
    # Keep the unusable zone triggers out of the device automation and trigger suggestion lists.
    await async_hide_device_tracker_zone_triggers(hass)
    await async_hide_zone_target_triggers(hass)
    return True


async def _async_load_account_snapshot(
    list_coro: Any, query_coro: Any
) -> tuple[Any, Any]:
    """Run the account device list and the Local Access query together.

    A cancelled child — the entry is reloaded while setup still runs — must not cancel
    the setup. Re-raising it escaped the caller's ``except Exception`` because
    ``CancelledError`` is a ``BaseException``, so Home Assistant logged
    "Setup ... cancelled" and the entry came up without runtime data.
    """
    list_result, query_result = await asyncio.gather(
        list_coro, query_coro, return_exceptions=True
    )
    if isinstance(list_result, asyncio.CancelledError):
        _LOGGER.warning(
            "Account device list was cancelled during setup; "
            "using the stored device list"
        )
        return None, query_result
    if isinstance(list_result, Exception):
        _LOGGER.warning(
            "Could not load the account device list for local mode",
            exc_info=list_result,
        )
        return None, query_result
    if isinstance(list_result, BaseException):
        raise list_result
    # A shutdown signal from the query must unwind too; a cancelled or failed query is
    # an ordinary "use the stored answer" case for the caller.
    if isinstance(query_result, BaseException) and not isinstance(
        query_result, (Exception, asyncio.CancelledError)
    ):
        raise query_result
    return list_result, query_result


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Move entries from older versions to the current one."""
    if entry.version > 1:
        return False
    if entry.minor_version < 2:
        from .entity_ids import async_migrate_entity_ids

        async_migrate_entity_ids(hass, entry.entry_id)
        hass.config_entries.async_update_entry(entry, minor_version=2)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    _LOGGER.debug("Setting up Mammotion SDK integration")
    # Before maps and fault codes are read, move old data directories from the /config root into mammotion_data.
    await hass.async_add_executor_job(migrate_runtime_data, hass.config.path(""))
    # Knife-height entities resolve their range from the SDK's bundled product table, and
    # that lookup is synchronous. Warm its cache here so entity setup never reads a file
    # on the event loop.
    from .cutting_height import preload_knife_height_table
    from .product_limits import preload_product_limits

    await hass.async_add_executor_job(preload_knife_height_table)
    await hass.async_add_executor_job(preload_product_limits)
    await hass.async_add_executor_job(preload_action_descriptions)
    # Reloading the final entry unloads shared services; register them again.
    async_setup_services(hass)

    # Register the sidebar panel before anything that can fail or be cancelled. Every
    # settings change reloads the entry, and while the panel is unregistered a browser
    # sitting on /mammotion is sent to the default dashboard. Registering here means a
    # failed or cancelled setup never takes the panel away.
    from .panel import register_panel

    await register_panel(hass)

    auth_type = entry.data.get("auth_type")
    if auth_type != AUTH_TYPE_OAUTH_PKCE:
        raise ConfigEntryAuthFailed(
            "This entry uses a removed sign-in method. Re-authenticate with PKCE "
            "or remove the integration and add it again."
        )

    from .options_menu import LOGGED_OUT_REASON, is_logged_out

    if is_logged_out(entry.data):
        # Signed out from the settings menu: there is no token to try. The panel is
        # already registered above, so it can show the sign-in prompt; fail as auth so
        # Home Assistant starts the sign-in flow. The panel matches this message to say
        # "not signed in" rather than "expired".
        raise ConfigEntryAuthFailed(LOGGED_OUT_REASON)

    is_local = connection_mode_from_data(entry.data) == CONNECTION_MODE_LOCAL
    expected_title = "Mammotion Local" if is_local else "Mammotion Cloud"
    if entry.title != expected_title:
        hass.config_entries.async_update_entry(entry, title=expected_title)
    sdk = MammotionSDK(
        log_to_file=False,
        connection_mode=CONNECTION_MODE_LOCAL if is_local else "cloud",
    )
    setup_complete = False
    try:
        session = async_get_clientsession(hass)
        await with_timeout(
            sdk.initialize(session=session), 15.0, "SDK initialization", _LOGGER
        )
        if sdk.auth_manager:
            _LOGGER.debug(
                "Mammotion OAuth: %s",
                sdk.auth_manager.login_url,
            )

        from .cloud_env import active_cloud
        from .oauth import async_get_oauth_session, async_get_pkce_token_dict

        _impl, oauth_session = await async_get_oauth_session(hass, entry)
        token = await with_timeout(
            async_get_pkce_token_dict(oauth_session),
            60.0,
            "PKCE OAuth token load",
            _LOGGER,
        )
        await with_timeout(
            sdk.login_by_pkce_token(
                token, client_id=_impl.client_id or active_cloud().pkce_client_id
            ),
            60.0,
            "SDK PKCE OAuth authentication",
            _LOGGER,
        )
        _LOGGER.debug(
            "Applied stored PKCE OAuth token during setup mode=%s",
            "local" if is_local else "cloud",
        )
        account_devices = []
        if is_local:
            # Local mode connects every mower on the account that can be reached locally
            # (supported model, Local Access on, an address known). local_device_id is
            # only the mower the panel opens on.
            selected_id = str(entry.data.get(CONF_LOCAL_DEVICE_ID) or "")
            selected_host = str(entry.data.get(CONF_LOCAL_DEVICE_HOST) or "")
            selected_name = str(entry.data.get(CONF_LOCAL_DEVICE_NAME) or selected_id)
            # Knife height, the switch list and this mower set share one device-list fetch.
            devices = []
            account_snapshot = None
            local_query_result = None
            # A missing module or an unexpected stored-query shape must degrade to the
            # cached device list, never fail the entry setup.
            try:
                from .config_flow import (
                    async_refresh_stored_ha_local_query,
                    stored_ha_local_query,
                )
                from .panel_local_bootstrap import async_list_account_devices_and_hosts

                saved_query = stored_ha_local_query(entry.data)
                support_map = None if saved_query is None else saved_query[2]
                # Same source as the model verdict: a firmware without Local Access is
                # hidden locally, so startup does not fetch its details either.
                reasons_map = None if saved_query is None else saved_query[1]
                # Local mode skips mowers whose local switch is off; cloud mode skips mowers
                # already listed as offline. Neither fetches their details.
                saved_enabled = None if saved_query is None else saved_query[0]
            except Exception:
                _LOGGER.warning(
                    "Could not load the account device list for local mode",
                    exc_info=True,
                )
            else:
                # The device list/details and the Local Access query both go to the same
                # cloud but do not depend on each other. Issuing them together saves a
                # whole round trip on every reload (measured ~1.1 s).
                account_snapshot, local_query_result = await _async_load_account_snapshot(
                    # Startup also skips unsupported models and does not fetch their details.
                    async_list_account_devices_and_hosts(
                        sdk,
                        required=True,
                        model_support=support_map,
                        # Cloud mode needs the status of a firmware-unsupported mower,
                        # so only Local mode skips its details request.
                        ha_local_reasons=reasons_map if is_local else None,
                        ha_local_enabled=saved_enabled,
                        connection_mode=(
                            CONNECTION_MODE_LOCAL if is_local else CONNECTION_MODE_CLOUD
                        ),
                        # mDNS first: the LAN address it returns is more reliable than the
                        # stale IP reported by the cloud.
                        hass=hass,
                    ),
                    async_refresh_stored_ha_local_query(hass, entry, sdk),
                )
            if account_snapshot is not None:
                account_devices = list(account_snapshot[0] or [])
                # Local Access may have been switched on or off since the last start.
                # On failure the stored answer is used.
                if isinstance(local_query_result, BaseException):
                    # The query helper already swallows network errors; this covers the
                    # unexpected ones and keeps the same "use the stored answer" path.
                    _LOGGER.warning(
                        "Local Access query failed during setup; using the stored answer",
                        exc_info=local_query_result,
                    )
                    ha_local_enabled, ha_local_reasons, model_support = None, {}, None
                else:
                    ha_local_enabled, ha_local_reasons, model_support = local_query_result
                # Only a fresh answer may remove mowers below; a saved one can be out of date.
                local_query_fresh = isinstance(model_support, dict)
                if not isinstance(model_support, dict):
                    saved_query = stored_ha_local_query(entry.data)
                    if saved_query is None:
                        ha_local_enabled, ha_local_reasons, model_support = None, {}, {}
                    else:
                        ha_local_enabled, ha_local_reasons, model_support = saved_query
                from .local_fleet import connectable_local_rows, focus_update
                from .panel_local_devices import (
                    async_refresh_panel_bound_devices_from_account,
                )

                rows = await async_refresh_panel_bound_devices_from_account(
                    hass,
                    entry,
                    account_devices,
                    account_snapshot[1],
                    device_details=account_snapshot[2],
                    ha_local_enabled=ha_local_enabled,
                    ha_local_reasons=ha_local_reasons,
                    ha_local_model_support=model_support,
                )
                targets = connectable_local_rows(rows)
                devices = [
                    sdk.register_local_device(
                        item["device_id"], item["device_name"], item["host"]
                    )
                    for item in targets
                ]
                if (focus_data := focus_update(entry, targets)) is not None:
                    hass.config_entries.async_update_entry(entry, data=focus_data)
                if local_query_fresh:
                    # Devices left over from Cloud mode, or mowers no longer listed in the
                    # panel's switch dialog (unsupported model/firmware, unbound), would
                    # otherwise stay in the registry with stale data. A mower still shown
                    # in the switch dialog keeps its device even when Local Access is off.
                    from .local_fleet import remove_unconnected_devices, switcher_visible_rows

                    remove_unconnected_devices(
                        hass,
                        entry,
                        {
                            str(row.get("device_id") or "")
                            for row in switcher_visible_rows(rows)
                            if row.get("device_id")
                        },
                        account_ids={
                            str(row.get("device_id") or "") for row in rows
                        },
                    )
                from .cutting_height import assign_models_from_account_devices

                assign_models_from_account_devices(devices, account_devices)
            if account_snapshot is None and selected_id and selected_host:
                # The cloud list is unavailable: keep the mower used last time, as before.
                if selected_name.strip().casefold() == "mammotion device":
                    raise ConfigEntryNotReady(
                        "Local device name was not discovered. Open integration options, "
                        "rescan and provide the actual device identifier from the App."
                    )
                devices = [
                    sdk.register_local_device(selected_id, selected_name, selected_host)
                ]
        else:
            devices = await with_timeout(sdk.discover_devices(), 40.0, "device discovery", _LOGGER)
            # Every supported model gets entities. Use the query saved at selection time instead of calling that API again.
            from .config_flow import cloud_devices_for_entities, stored_ha_local_query

            saved_query = stored_ha_local_query(entry.data)
            support_map = None if saved_query is None else saved_query[2]
            devices = cloud_devices_for_entities(devices or [], support_map)
        devices = devices or []
        await hass.async_add_executor_job(
            load_error_description_overrides, error_description_cache_path(hass)
        )
        _LOGGER.debug("Discovered %d device(s)", len(devices) if devices else 0)
        if not devices and not is_local:
            # Local mode with no connectable mower is valid: the panel lists why.
            _LOGGER.warning(
                "Mammotion OAuth setup completed but no devices were discovered for this account"
            )
            translations = await async_get_translations(
                hass,
                hass.config.language,
                "common",
                integrations=[DOMAIN],
            )
            title = translations.get(
                f"component.{DOMAIN}.common.notification_no_devices_title",
                "Mammotion SDK",
            )
            message = translations.get(
                f"component.{DOMAIN}.common.notification_no_devices_message",
                (
                    "Mammotion account setup completed, but no devices were found. "
                    "If this is a new account, confirm devices are added in the Mammotion app."
                ),
            )
            async_create(
                hass,
                message,
                title=title,
                notification_id=f"{DOMAIN}_{entry.entry_id}_no_devices",
            )
        if "refresh_token" in entry.data:
            hass.config_entries.async_update_entry(
                entry,
                data={key: value for key, value in entry.data.items() if key != "refresh_token"},
            )

        coordinator = MammotionDataUpdateCoordinator(
            hass,
            sdk,
            devices,
            update_interval=None if is_local else timedelta(hours=DEVICE_DETAILS_REFRESH_HOURS),
            config_entry=entry,
        )
        # Wire before the first details refresh so 50501 locks the mower
        # before local WebSocket setup tries to connect.
        sdk.set_device_bind_handlers(
            coordinator.note_device_not_bound,
            coordinator.note_device_bound,
        )
        if is_local and account_snapshot is not None:
            listed_details = account_snapshot[2]
            if isinstance(listed_details, dict):
                for device in devices:
                    coordinator.adopt_listed_device_details(
                        str(device.device_id),
                        listed_details.get(str(device.device_id)),
                    )
        _LOGGER.debug("Running initial device details and scheduled jobs refresh")
        await coordinator.async_config_entry_first_refresh()
        await coordinator.async_restore_event_code_caches()
        await coordinator.async_restore_error_code_caches()

        shutdown_event = asyncio.Event()
        hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
            "sdk": sdk,
            "coordinator": coordinator,
            "entity_registries": [],
            "shutdown_event": shutdown_event,
            CONF_CONNECTION_MODE: CONNECTION_MODE_LOCAL if is_local else "cloud",
        }

        # Setup got past the device list and the first refresh, so the token works.
        # Drop the legacy reauth marker older builds left behind: it used to gate every
        # later reauth request, so a stuck one meant the panel never offered sign-in.
        async_clear_reauth_pending(hass, entry)

        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        # The device page follows registry order. Sort after the platforms finish creating entities, so a button added later on an old device returns to the same slot.
        from .entity_order import async_align_entity_order, async_setup_entity_order

        async_setup_entity_order(hass, entry.entry_id)
        await async_align_entity_order(hass, entry.entry_id)

        # The panel was registered at the top of this function; nothing to do here.

        if is_local:
            from .cloud_work_reports import reset_local_work_report_baseline

            from .panel_local_bootstrap import (
                PANEL_BOUND_DEVICES_KEY,
                async_bootstrap_panel_local_scan,
                ensure_panel_local_candidate_cache,
            )

            try:
                await async_bootstrap_panel_local_scan(
                    hass, entry, sdk, account_snapshot=account_snapshot
                )
            except Exception:
                _LOGGER.warning(
                    "Panel local scan/ticket prefetch failed; device switch may be limited",
                    exc_info=True,
                )
            ensure_panel_local_candidate_cache(hass, entry)
            local_job_device_ids = list(dict.fromkeys(
                [str(device.device_id) for device in (account_devices or [])]
                + [
                    str(row["device_id"])
                    for row in hass.data[DOMAIN][entry.entry_id].get(PANEL_BOUND_DEVICES_KEY, [])
                    if isinstance(row, dict) and row.get("device_id")
                    and not row.get("device_unbound")
                ]
                + [str(device.device_id) for device in devices]
            ))
            from .push_bridge import empty_device_store

            for device_id in local_job_device_ids:
                if device_id not in coordinator.device_data:
                    coordinator.device_data[device_id] = empty_device_store(device_id)
            reset_local_work_report_baseline(local_job_device_ids)
            if entry.data.get(CONF_LOCAL_MANUAL_SETUP):
                await async_require_local_websockets_at_setup(
                    hass, sdk, coordinator
                )
            else:
                # Not awaited: the local handshake waits up to 16-20 s per mower while the
                # mower's Wi-Fi wakes, and the entities do not need it - the coordinator
                # notifies them when telemetry arrives. Awaiting it here kept setup open,
                # so a reload in that window cancelled the setup ("Setup ... cancelled")
                # and the entry took half a minute to come up.
                entry.async_create_background_task(
                    hass,
                    async_start_local_websockets_safe(
                        hass, sdk, coordinator, context="setup"
                    ),
                    f"{DOMAIN}_{entry.entry_id}_local_websockets",
                )
            _LOGGER.info("Mammotion local setup complete (%d devices)", len(devices))
        else:
            await start_cloud_live(hass, entry, sdk, coordinator, shutdown_event)
            _LOGGER.info("Mammotion SDK setup complete (%d devices)", len(devices))

        # Every mower's task select needs its plans, also without opening it in the panel.
        # Kept off the setup path: one mower's plan list is a list request plus a detail
        # per job, up to 30 s.
        entry.async_create_background_task(
            hass,
            _async_prefetch_device_plans(coordinator, devices),
            f"{DOMAIN}_{entry.entry_id}_device_plans",
        )

        if devices:
            device_ids = [str(device.device_id) for device in devices]
            entry.async_create_background_task(
                hass,
                async_refresh_error_descriptions(hass, sdk, coordinator, device_ids),
                f"{DOMAIN}_{entry.entry_id}_error_descriptions",
            )
            if is_local:
                from .cloud_work_reports import load_local_work_report_baseline

                entry.async_create_background_task(
                    hass,
                    load_local_work_report_baseline(
                        hass,
                        sdk,
                        coordinator,
                        [str(device.device_id) for device in devices],
                    ),
                    f"{DOMAIN}_{entry.entry_id}_local_work_reports",
                )

        entry.async_create_background_task(
            hass,
            run_token_refresh_watcher(
                hass, entry, sdk, coordinator, shutdown_event=shutdown_event
            ),
            f"{DOMAIN}_{entry.entry_id}_token_refresh",
        )
        setup_complete = True
        return True
    except AuthenticationError as err:
        _LOGGER.exception("OAuth failed")
        raise ConfigEntryAuthFailed(str(err)) from err
    except (ConfigEntryAuthFailed, ConfigEntryNotReady):
        raise
    except Exception as err:
        mapped = as_config_error(err)
        if isinstance(mapped, ConfigEntryAuthFailed):
            raise mapped from err
        if isinstance(mapped, ConfigEntryNotReady):
            raise mapped from err
        _LOGGER.exception("Unexpected error during Mammotion setup")
        raise ConfigEntryNotReady(str(mapped)) from err
    finally:
        if not setup_complete:
            await _cleanup_failed_setup(hass, entry, sdk)


async def _async_prefetch_device_plans(
    coordinator: MammotionDataUpdateCoordinator,
    devices: list[Any],
) -> None:
    """Load each mower's scheduled jobs after setup has returned.

    Runs as a config entry background task, so unloading/reloading cancels it
    quietly instead of aborting a setup that is still waiting on cloud requests.
    """
    for device in devices:
        device_id = str(getattr(device, "device_id", "") or "")
        if not device_id:
            continue
        try:
            await coordinator._oauth_update_device_plans(device_id)
        except asyncio.CancelledError:
            raise
        except Exception:
            # The helper records its own REST error; this only keeps one mower from
            # stopping the prefetch for the others.
            _LOGGER.debug("Scheduled jobs prefetch failed for %s", device_id, exc_info=True)


async def _cleanup_failed_setup(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
) -> None:
    """Release resources if setup fails after SDK initialization."""
    domain_data = hass.data.get(DOMAIN, {})
    entry_data = domain_data.get(entry.entry_id)
    if entry_data is not None:
        shutdown_event = entry_data.get("shutdown_event")
        if shutdown_event is not None:
            shutdown_event.set()
        try:
            await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
        except Exception:
            _LOGGER.debug("Failed to unload platforms after setup error", exc_info=True)
        for registry in entry_data.get("entity_registries", []):
            registry.teardown()
        from .entity_order import async_stop_entity_order

        async_stop_entity_order(entry_data)
        coordinator = entry_data.get("coordinator")
        sdk = entry_data.get("sdk")
        if sdk is not None:
            try:
                await sdk.prepare_for_teardown()
            except Exception:
                _LOGGER.debug("Failed to prepare SDK after setup error", exc_info=True)
        if coordinator is not None:
            await coordinator.async_shutdown()
        domain_data.pop(entry.entry_id, None)
    if not domain_data and DOMAIN in hass.data:
        hass.data.pop(DOMAIN, None)
        async_unload_services(hass)
    try:
        await sdk.close()
    except Exception:
        _LOGGER.debug("Failed to clean up SDK after setup error", exc_info=True)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Mammotion SDK config entry and release background resources."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if entry_data is None:
        return True

    _LOGGER.debug("Unloading Mammotion SDK integration")

    # First, so an entry whose platforms refuse to unload keeps its running background work.
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False

    shutdown_event = entry_data.get("shutdown_event")
    if shutdown_event is not None:
        shutdown_event.set()

    for registry in entry_data.get("entity_registries", []):
        registry.teardown()

    from .entity_order import async_stop_entity_order

    async_stop_entity_order(entry_data)

    sdk = entry_data.get("sdk")
    if sdk is not None:
        try:
            await sdk.prepare_for_teardown()
        except Exception:
            _LOGGER.debug("Failed to prepare Mammotion SDK for teardown", exc_info=True)

    coordinator = entry_data.get("coordinator")
    if coordinator is not None:
        await coordinator.async_shutdown()

    if sdk is not None:
        try:
            await sdk.close()
        except Exception:
            _LOGGER.debug("Failed to close Mammotion SDK", exc_info=True)

    domain_data = hass.data.get(DOMAIN, {})
    domain_data.pop(entry.entry_id, None)
    if not domain_data:
        hass.data.pop(DOMAIN, None)
        async_unload_services(hass)
        # The panel deliberately survives an unload: every settings change reloads the
        # entry, and removing the panel for the reload window makes Home Assistant drop
        # a browser on /mammotion back to the default dashboard. async_remove_entry
        # unregisters it when the integration itself is deleted.
    async_dismiss(hass, f"{DOMAIN}_{entry.entry_id}_no_devices")
    async_dismiss(hass, f"{DOMAIN}_{entry.entry_id}_sse_connecting")
    async_dismiss(hass, f"{DOMAIN}_{entry.entry_id}_local_ws_setup")
    async_clear_reauth_pending(hass, entry)

    _LOGGER.debug("Mammotion SDK unload complete")
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete the client certificates this entry fetched when the integration is removed.

    Private keys must not outlive the integration. Certificates are cached per mower
    name and shared by entries, so all of them go only when the last Mammotion entry
    is removed; otherwise only this entry's current mower is dropped, unless another
    entry still uses the same mower.
    """
    from .options_menu import async_clear_local_data, local_data_targets
    from .runtime_local import async_clear_local_certs, async_drop_local_cert

    # Removing the integration also removes the garden maps, job reports and fault
    # records it downloaded. Mowers another Mammotion entry still uses keep theirs.
    await async_clear_local_data(
        hass, local_data_targets(hass, entry), reason="integration removed"
    )
    others = [
        other
        for other in hass.config_entries.async_entries(DOMAIN)
        if other.entry_id != entry.entry_id
    ]
    try:
        if not others:
            await async_clear_local_certs(hass)
        else:
            name = str(entry.data.get(CONF_LOCAL_DEVICE_NAME) or "").strip()
            if name and not any(
                str(other.data.get(CONF_LOCAL_DEVICE_NAME) or "").strip() == name
                for other in others
            ):
                await async_drop_local_cert(hass, name)
    except OSError:
        # Removal must not fail because a file could not be deleted.
        _LOGGER.warning("Could not delete cached Mammotion client certificates", exc_info=True)

    if not others:
        # The last entry is gone: take the sidebar panel with it. Unload keeps the panel
        # on purpose (a reload must not throw the browser back to the default dashboard),
        # so this is the only place that removes it.
        from .panel import unregister_panel

        unregister_panel(hass)
