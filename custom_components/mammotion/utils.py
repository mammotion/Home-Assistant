"""Utility functions for Mammotion SDK integration."""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable, TypeVar

from robotmower_sdk.core.exceptions import (
    SDKConnectionError,
    SDKException,
)

_LOGGER = logging.getLogger(__name__)

T = TypeVar("T")

_EMPTY_NICKNAMES = frozenset({"none", "null"})


def is_meaningful_nickname(value: Any) -> bool:
    """Return True when value is a non-empty, non-placeholder nickname."""
    if value is None:
        return False
    text = str(value).strip()
    return bool(text) and text.lower() not in _EMPTY_NICKNAMES


def normalize_nickname_display(value: Any) -> str | None:
    """Return a display nickname, or None for empty / placeholder values."""
    if not is_meaningful_nickname(value):
        return None
    return str(value).strip()


def safe_int(value: Any) -> int | None:
    """Parse an int from API/SSE values, returning None on invalid input."""
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def safe_float(value: Any) -> float | None:
    """Parse a float from API/SSE values, returning None on invalid input."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def is_transient_network_error(err: BaseException) -> bool:
    """An occasional OAuth or HTTP disconnect or timeout is not logged as an ERROR traceback."""
    if isinstance(err, (SDKConnectionError, asyncio.TimeoutError)):
        return True
    seen: set[int] = set()
    current: BaseException | None = err
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if isinstance(current, SDKConnectionError):
            return True
        if type(current).__name__ in (
            "ServerDisconnectedError",
            "ClientConnectorError",
            "ClientConnectorDNSError",
            "ConnectionResetError",
        ):
            return True
        current = current.__cause__ or current.__context__
    text = str(err).casefold()
    return (
        "server disconnected" in text
        or "connection reset" in text
        or "connection_error" in text
        or "domain name not found" in text
        or "name or service not known" in text
        or "network is unreachable" in text
        or "no route to host" in text
        or "cannot connect to host" in text
    )


def cloud_command_user_message(err: BaseException | str) -> str | None:
    """When a cloud control fails, replace the raw SDK or HTTP text with a short Chinese explanation."""
    text = str(err)
    lower = text.casefold()
    if not (
        isinstance(err, SDKConnectionError)
        or is_transient_network_error(
            err if isinstance(err, BaseException) else Exception(text)
        )
        or "connection_error" in lower
    ):
        return None
    if (
        "domain name not found" in lower
        or "clientconnectordnserror" in lower
        or "name or service not known" in lower
    ):
        return "无法连接 Mammotion 云端，请检查 Home Assistant 的网络与 DNS 后重试"
    if "network is unreachable" in lower or "no route to host" in lower:
        return "Home Assistant 无法访问外网，请检查网络连接后重试"
    return "云端连接中断，请稍后重试"


def discovery_error_is_device_offline(err: BaseException) -> bool:
    """When the device cannot be reached, including Open API 50503, a read such as the plan list can be skipped without an error."""
    from robotmower_sdk.core.exceptions import DiscoveryError

    if not isinstance(err, DiscoveryError):
        return False
    text = str(err).casefold()
    return (
        "50503" in text
        or "device is offline" in text
        or "设备已离线" in text
        or "设备离线" in text
    )


async def with_timeout(
    coro: Awaitable[T],
    timeout: float,
    operation_name: str = "operation",
    logger: logging.Logger | None = None,
    *,
    log_exception: bool = True,
) -> T:
    """Execute a coroutine with timeout protection.
    
    Args:
        coro: The coroutine to execute
        timeout: Timeout in seconds
        operation_name: Name of the operation for logging
        logger: Logger to use for messages
        
    Returns:
        The result of the coroutine
        
    Raises:
        asyncio.TimeoutError: If the operation times out
    """
    if logger is None:
        logger = _LOGGER
        
    try:
        logger.debug("Starting %s with %s second timeout", operation_name, timeout)
        result = await asyncio.wait_for(coro, timeout=timeout)
        logger.debug("Completed %s successfully", operation_name)
        return result
    except asyncio.TimeoutError:
        logger.error("Timeout after %s seconds for %s", timeout, operation_name)
        raise
    except Exception as err:
        if log_exception:
            if is_transient_network_error(err):
                logger.debug(
                    "Transient network error during %s: %s",
                    operation_name,
                    err,
                )
            else:
                logger.exception("Error during %s", operation_name)
        raise


async def safe_call(
    func: Callable[..., Awaitable[T]],
    *args: Any,
    operation_name: str = "operation",
    timeout: float | None = None,
    logger: logging.Logger | None = None,
    log_exception: bool = True,
    **kwargs: Any,
) -> T:
    """Call an async function with optional timeout.

    Timeouts become ``SDKConnectionError``. SDK exceptions and other errors
    keep their original type.
    """
    if logger is None:
        logger = _LOGGER
        
    try:
        coro = func(*args, **kwargs)
        if timeout is not None:
            return await with_timeout(
                coro,
                timeout,
                operation_name,
                logger,
                log_exception=log_exception,
            )
        else:
            logger.debug("Starting %s", operation_name)
            result = await coro
            logger.debug("Completed %s successfully", operation_name)
            return result
    except asyncio.TimeoutError as err:
        raise SDKConnectionError(
            f"Timeout during {operation_name}",
            protocol="HTTP",
        ) from err
    except SDKException:
        raise
