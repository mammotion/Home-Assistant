"""Symmetric encryption helpers for credential fields stored in ConfigEntry.

Fernet encryption and decryption for the OAuth client credentials stored in a Config Entry.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Final, Iterable

from cryptography.fernet import Fernet, InvalidToken

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

_KEY_FILENAME: Final = "mammotion_sdk.key"
_CIPHER_PREFIX: Final = "enc::v1::"

SECRET_FIELDS: Final = ("client_id", "client_secret", "username", "password")

_KEY_CACHE: dict[str, bytes] = {}
_FERNET_CACHE: dict[str, Fernet] = {}


class CredentialDecryptionError(RuntimeError):
    """Stored encrypted credentials cannot be decrypted with the current key."""


def _key_path(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage")) / _KEY_FILENAME


def _load_or_create_key_blocking(path: Path) -> bytes:
    """Blocking file I/O — run via executor only."""
    if path.is_file():
        return path.read_bytes()

    path.parent.mkdir(parents=True, exist_ok=True)
    key = Fernet.generate_key()
    path.write_bytes(key)
    try:
        os.chmod(path, 0o600)
    except OSError as err:
        _LOGGER.warning(
            "Could not restrict permissions on %s (%s); ensure the file is protected",
            path,
            err,
        )
    _LOGGER.info("Generated new Mammotion encryption key at %s", path)
    return key


async def async_load_or_create_key(hass: HomeAssistant) -> bytes:
    """Load or create the Fernet key without blocking the event loop."""
    path = _key_path(hass)
    cache_key = str(path)
    cached = _KEY_CACHE.get(cache_key)
    if cached is not None:
        return cached

    key = await hass.async_add_executor_job(_load_or_create_key_blocking, path)
    _KEY_CACHE[cache_key] = key
    return key


async def async_get_fernet(hass: HomeAssistant) -> Fernet:
    path = str(_key_path(hass))
    cipher = _FERNET_CACHE.get(path)
    if cipher is not None:
        return cipher
    key = await async_load_or_create_key(hass)
    cipher = Fernet(key)
    _FERNET_CACHE[path] = cipher
    return cipher


def is_encrypted(value: str | None) -> bool:
    return isinstance(value, str) and value.startswith(_CIPHER_PREFIX)


async def async_encrypt(hass: HomeAssistant, plain: str | None) -> str | None:
    if not plain:
        return plain
    if is_encrypted(plain):
        return plain
    cipher = await async_get_fernet(hass)
    token = cipher.encrypt(plain.encode("utf-8")).decode("ascii")
    return _CIPHER_PREFIX + token


async def async_decrypt(hass: HomeAssistant, value: str | None) -> str | None:
    if not value:
        return value
    if not is_encrypted(value):
        return value
    cipher = await async_get_fernet(hass)
    try:
        token = value[len(_CIPHER_PREFIX) :].encode("ascii")
        return cipher.decrypt(token).decode("utf-8")
    except InvalidToken as err:
        raise CredentialDecryptionError(
            "Failed to decrypt Mammotion credential; encryption key is missing or corrupted"
        ) from err


async def async_encrypt_fields(
    hass: HomeAssistant, data: dict, fields: Iterable[str] = SECRET_FIELDS
) -> dict:
    """Return a copy of ``data`` with the listed fields encrypted."""
    encrypted = dict(data)
    for field in fields:
        if field in encrypted and encrypted[field] is not None:
            encrypted[field] = await async_encrypt(hass, encrypted[field])
    return encrypted
