"""Cloud live path: SSE supervisor, property subscription, connecting notice."""
from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

from homeassistant.components.persistent_notification import async_create, async_dismiss
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations

from robotmower_sdk import MammotionSDK
from robotmower_sdk.core.exceptions import AuthenticationError

from .cloud_work_reports import watch_cloud_work_reports
from .const import DOMAIN, SSE_BACKGROUND_CONNECT_LOG_INTERVAL, SSE_SETUP_WAIT_SECONDS
from .push_bridge import apply_push_to_coordinator
from .reauth import async_request_reauth
from .utils import with_timeout

if TYPE_CHECKING:
    from .coordinator import MammotionDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)


async def start_cloud_live(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
    shutdown_event: asyncio.Event,
) -> None:
    """Wire SSE callbacks and keep the stream alive in a background task."""

    async def _sse_sink(
        push_tag: str, push_type: int, data: dict, sdk_state: dict
    ) -> None:
        await apply_push_to_coordinator(
            coordinator, push_tag, push_type, data, sdk_state
        )

    async def _sse_disconnect(payload: dict) -> None:
        await coordinator.async_handle_sse_disconnect(payload)
        await sdk.renew_property_subscription(reason="sse_disconnect")

    async def _sse_reconnect() -> None:
        await coordinator.async_handle_sse_reconnect()

    sdk.set_push_sink(_sse_sink)
    sdk.set_push_disconnect_callback(_sse_disconnect)
    sdk.set_push_reconnect_callback(_sse_reconnect)
    # Only the mowers the panel lists: an offline mower gets no entities, and subscribing
    # it costs one material/fetch per startup plus a property subscription for nothing.
    sdk.set_sse_device_ids(coordinator.subscribed_device_ids())

    async def _on_auth_expired() -> None:
        _LOGGER.warning("OAuth session expired (SDK callback)")
        await async_request_reauth(hass, entry, reason="sdk_auth_expired")

    sdk.set_auth_expired_callback(_on_auth_expired)

    subscription_lock = asyncio.Lock()

    async def _ensure_property_subscription(reason: str) -> None:
        # Setup and the SSE supervisor both reach this as the stream connects.
        if coordinator._property_subscription_started:
            return
        async with subscription_lock:
            if coordinator._property_subscription_started:
                return
            try:
                await with_timeout(
                    sdk.start_property_subscription(),
                    20.0,
                    f"property subscription ({reason})",
                    _LOGGER,
                )
                await sdk.start_property_subscription_renewal()
                coordinator._property_subscription_started = True
            except AuthenticationError:
                await async_request_reauth(
                    hass, entry, reason="property_subscription_auth"
                )
            except Exception:
                _LOGGER.exception("Property subscription deferred (%s)", reason)

    async def _show_sse_connecting_notification() -> None:
        translations = await async_get_translations(
            hass,
            hass.config.language,
            "common",
            integrations=[DOMAIN],
        )
        title = translations.get(
            f"component.{DOMAIN}.common.notification_sse_connecting_title",
            "Mammotion - connecting to live updates",
        )
        message = translations.get(
            f"component.{DOMAIN}.common.notification_sse_connecting_message",
            (
                "The integration loaded successfully. Real-time status will appear "
                "once the cloud push connection is established. Control buttons stay "
                "disabled until the mower is online."
            ),
        )
        async_create(
            hass,
            message,
            title=title,
            notification_id=f"{DOMAIN}_{entry.entry_id}_sse_connecting",
        )

    async def _sse_supervisor() -> None:
        backoff = 5.0
        max_backoff = 60.0

        while not shutdown_event.is_set():
            try:
                await sdk.start_sse_listening()
            except AuthenticationError:
                await async_request_reauth(hass, entry, reason="sse_auth")
                return
            except Exception:
                _LOGGER.exception("Failed to start SSE listening")
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, max_backoff)
                continue

            manager = sdk.sse_manager
            task = manager.background_task if manager else None
            if task is None:
                _LOGGER.warning(
                    "SSE manager has no background task; retry in %ss",
                    backoff,
                )
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, max_backoff)
                continue

            if not coordinator.live_connected:
                connected = await sdk.wait_for_sse_connected(timeout=30.0)
                if connected:
                    coordinator.mark_live_connected()
                    async_dismiss(
                        hass,
                        f"{DOMAIN}_{entry.entry_id}_sse_connecting",
                    )
                    if not coordinator._property_subscription_started:
                        await _ensure_property_subscription("sse_supervisor")
                    await coordinator.async_handle_sse_reconnect()
                elif coordinator.live_connect_pending:
                    await asyncio.sleep(SSE_BACKGROUND_CONNECT_LOG_INTERVAL)

            backoff = 5.0
            try:
                await task
            except asyncio.CancelledError:
                if shutdown_event.is_set():
                    return
                raise
            except AuthenticationError:
                await async_request_reauth(hass, entry, reason="sse_auth")
                return
            except Exception:
                _LOGGER.exception("SSE background task crashed")

            if shutdown_event.is_set():
                return

            _LOGGER.warning("SSE task ended; restarting in %ss", backoff)
            try:
                await sdk.stop_sse()
            except Exception:
                _LOGGER.debug("SSE stop before restart failed", exc_info=True)

            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, max_backoff)

    def _spawn_sse_supervisor() -> None:
        # Kept on the running entry so a later login can start one loop again
        # without creating a second work-report watcher.
        task = entry.async_create_background_task(
            hass,
            _sse_supervisor(),
            f"{DOMAIN}_{entry.entry_id}_sse_supervisor",
        )
        bucket = hass.data.get(DOMAIN, {}).get(entry.entry_id)
        if isinstance(bucket, dict):
            bucket["sse_supervisor_task"] = task
            bucket["restart_cloud_sse"] = _spawn_sse_supervisor

    _spawn_sse_supervisor()
    entry.async_create_background_task(
        hass,
        watch_cloud_work_reports(hass, entry, sdk, coordinator, shutdown_event),
        f"{DOMAIN}_{entry.entry_id}_work_reports",
    )

    live_connected = await with_timeout(
        sdk.wait_for_sse_connected(timeout=SSE_SETUP_WAIT_SECONDS),
        SSE_SETUP_WAIT_SECONDS + 1.0,
        "SSE connection (setup probe)",
        _LOGGER,
    )
    if live_connected:
        coordinator.mark_live_connected()
    else:
        coordinator.mark_live_connect_pending()
        _LOGGER.warning(
            "SSE not connected within %ss; integration starts in degraded mode",
            SSE_SETUP_WAIT_SECONDS,
        )
        await _show_sse_connecting_notification()

    await _ensure_property_subscription("setup")


async def resume_cloud_after_token_refresh(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
) -> None:
    """Start again what ended on the expired token; loops that still run are left alone."""
    bucket = hass.data[DOMAIN][entry.entry_id]
    supervisor = bucket.get("sse_supervisor_task")
    if supervisor is not None and supervisor.done():
        bucket["restart_cloud_sse"]()
    # The renewal loop sleeps before its first call, so renew now as well.
    await coordinator._renew_subscription_after_change("token_refreshed")
    await sdk.start_property_subscription_renewal()


async def resume_cloud_after_reauth(
    hass: HomeAssistant,
    entry: ConfigEntry,
    sdk: MammotionSDK,
    coordinator: MammotionDataUpdateCoordinator,
) -> None:
    """Reconnect cloud push on the SDK that is already running.

    The SSE supervisor exits on an auth failure and does not come back by itself.
    Stopping the stream also cancels the task that supervisor is awaiting, and
    that cancel ends the supervisor. Start exactly one new loop afterwards.
    The work-report watcher stays; it reads the token that was just synced.
    """
    coordinator.mark_live_connect_pending()
    # The renewal loop stops on auth failure and leaves this flag set, which
    # would skip the next subscription. Clear it so the new supervisor subscribes.
    coordinator._property_subscription_started = False
    coordinator.async_notify_entities()
    try:
        await sdk.stop_sse()
    except Exception:
        _LOGGER.debug("SSE stop before reauth resume failed", exc_info=True)

    bucket = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not isinstance(bucket, dict):
        raise RuntimeError("Mammotion runtime missing during cloud resume")
    task = bucket.get("sse_supervisor_task")
    if task is not None and not task.done():
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            _LOGGER.debug("Previous SSE supervisor cancelled for reauth")
        except Exception:
            _LOGGER.debug("Previous SSE supervisor stopped for reauth", exc_info=True)
    restart = bucket.get("restart_cloud_sse")
    if restart is None:
        raise RuntimeError("Cloud SSE supervisor was never started")
    restart()
