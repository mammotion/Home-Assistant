"""Prefer pip-installed SDK; optionally load Mammotion_Ha from the workspace."""
from __future__ import annotations

import hashlib
import logging
import os
import subprocess
import sys
import zipfile
from pathlib import Path

_MARKER = "_mammotion_ha_sdk_bootstrapped"
_WHEEL_INSTALL_ATTEMPTED = "_mammotion_wheel_install_attempted"
_WHEEL_GLOB = "mammotion_cloud_sdk-*.whl"
_WHEEL_NAME_PREFIX = "mammotion_cloud_sdk-"
_WHEEL_PACKAGE_PREFIX = "robotmower_sdk/"
_WHEEL_FINGERPRINT_FILE = ".sdk_wheel_fingerprint"
_SDK_DIST = "mammotion-cloud-sdk"
# HA imports integrations in its import executor, so this wait does not freeze
# the loop; it does delay setup. Bound it so a stalled pip cannot hang the
# import forever.
_WHEEL_INSTALL_TIMEOUT_SECONDS = 180
_LOGGER = logging.getLogger(__name__)


def _use_local_src_env() -> bool:
    return os.environ.get("MAMMOTION_SDK_USE_LOCAL_SRC", "").strip().lower() in {
        "1",
        "true",
        "yes",
    }


def _purge_robotmower_sdk_modules() -> None:
    stale = [
        name
        for name in sys.modules
        if name == "robotmower_sdk" or name.startswith("robotmower_sdk.")
    ]
    for name in stale:
        sys.modules.pop(name, None)


def _local_sdk_src(integration_dir: Path, config_root: Path, repo_root: Path) -> Path | None:
    # Security: SDK source found under the HA config folder used to be imported ahead of the
    # installed package on every start. Anything able to write /config (a PVC, a bad download)
    # could then run code inside HA. Source is only loaded when the developer asks for it with
    # MAMMOTION_SDK_USE_LOCAL_SRC=1 (as the README already says), and only from the repo layout;
    # the bare /config/... and <config>/src paths are no longer searched.
    if not _use_local_src_env():
        return None
    candidates = [
        integration_dir / "Mammotion_Ha" / "src",
        config_root / "Mammotion_Ha" / "src",
        config_root / "Mammotion_Ha",
        repo_root / "src",
    ]
    for candidate in candidates:
        if (candidate / "robotmower_sdk").is_dir():
            return candidate
    return None


def _newest_bundled_wheel(*directories: Path) -> Path | None:
    """Pick the newest SDK wheel shipped with the HA plugin zip (HAOS-friendly)."""
    found: list[Path] = []
    for directory in directories:
        if not directory.is_dir():
            continue
        found.extend(directory.glob(_WHEEL_GLOB))
    if not found:
        return None
    # Several wheels in integration/wheels: pick the newest file (mtime), not the
    # lexicographic name, so a leftover older copy does not win.
    return max(found, key=lambda path: path.stat().st_mtime)


def _pip_install_bundled_wheel(integration_dir: Path, config_root: Path) -> Path | None:
    """Install offline wheel with HA's Python — replaces manual install_sdk.sh on HAOS."""
    if getattr(_pip_install_bundled_wheel, _WHEEL_INSTALL_ATTEMPTED, False):
        return None
    setattr(_pip_install_bundled_wheel, _WHEEL_INSTALL_ATTEMPTED, True)

    wheel = _newest_bundled_wheel(
        # Security: only the wheel shipped inside the plugin is installed automatically.
        # <config>/wheels is writable by anything that can write /config; manual installs
        # from there still work through scripts/install_mammotion_sdk_wheel.sh.
        integration_dir / "wheels",
    )
    if wheel is None:
        _LOGGER.debug(
            "No bundled SDK wheel under integration/wheels"
        )
        return None

    _LOGGER.info(
        "Installing Mammotion Cloud SDK from bundled wheel (HAOS): %s",
        wheel.name,
    )
    # --force-reinstall: same version (e.g. 1.0.0) must replace stale site-packages files.
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--upgrade",
                "--force-reinstall",
                "--no-deps",
                "--disable-pip-version-check",
                str(wheel),
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=_WHEEL_INSTALL_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        _LOGGER.error(
            "Bundled SDK wheel install timed out after %ss: %s. Restart Home Assistant to retry.",
            _WHEEL_INSTALL_TIMEOUT_SECONDS,
            wheel.name,
        )
        return None
    if result.returncode != 0:
        _LOGGER.error(
            "Bundled SDK wheel install failed (returncode=%s). "
            "Check HA can reach PyPI for aiohttp/cryptography dependencies. stderr=%s",
            result.returncode,
            (result.stderr or result.stdout or "").strip()[:500],
        )
        return None
    _purge_robotmower_sdk_modules()
    # Remember the installed wheel content so a rebuilt test wheel with the same
    # version number still replaces stale files on the next start.
    _write_wheel_fingerprint(config_root, _wheel_content_fingerprint(wheel))
    _LOGGER.info("Mammotion Cloud SDK installed from %s", wheel.name)
    return wheel


def _wheel_content_fingerprint(path: Path) -> str | None:
    """Hash the SDK package files inside a wheel, ignoring archive timestamps.

    The wheel is rebuilt for every test package, so hashing the archive bytes would
    change even when the SDK code did not. Hashing the sorted package entries gives
    a stable value that changes only when SDK files change.
    """
    try:
        digest = hashlib.sha256()
        with zipfile.ZipFile(path) as archive:
            names = sorted(
                name
                for name in archive.namelist()
                if name.startswith(_WHEEL_PACKAGE_PREFIX)
                and not name.endswith("/")
                and "__pycache__" not in name
                and not name.endswith(".pyc")
            )
            if not names:
                return None
            for name in names:
                digest.update(name.encode("utf-8"))
                digest.update(b"\0")
                digest.update(archive.read(name))
                digest.update(b"\0")
        return digest.hexdigest()
    except (OSError, zipfile.BadZipFile):
        return None


def _wheel_fingerprint_path(config_root: Path) -> Path:
    # mammotion_data is the integration's runtime data folder; the marker is not
    # tied to a mower so it sits at the root instead of a per-device subfolder.
    return config_root / "mammotion_data" / _WHEEL_FINGERPRINT_FILE


def _read_wheel_fingerprint(config_root: Path) -> str | None:
    try:
        return _wheel_fingerprint_path(config_root).read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def _write_wheel_fingerprint(config_root: Path, fingerprint: str | None) -> None:
    if not fingerprint:
        return
    path = _wheel_fingerprint_path(config_root)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(fingerprint + "\n", encoding="utf-8")
    except OSError as err:
        # A read-only config folder must not break startup; the next start simply
        # tries the install again.
        _LOGGER.debug("Could not write SDK wheel fingerprint: %s", err)


def _try_import_installed_sdk() -> bool:
    try:
        import robotmower_sdk  # noqa: F401
    except ImportError:
        return False
    return True


def _version_tuple(text: str) -> tuple[int, ...] | None:
    """Split a version such as ``1.0.0`` into numbers that can be compared. A value with no numbers is not treated as a version that can be upgraded."""
    numbers: list[int] = []
    for piece in text.split("."):
        digits = ""
        for char in piece:
            if not char.isdigit():
                break
            digits += char
        if not digits:
            return None
        numbers.append(int(digits))
    return tuple(numbers)


def _version_is_newer(candidate: str, installed: str) -> bool:
    left = _version_tuple(candidate)
    right = _version_tuple(installed)
    if left is None or right is None:
        return False
    width = max(len(left), len(right))
    left = left + (0,) * (width - len(left))
    right = right + (0,) * (width - len(right))
    return left > right


def _wheel_version(path: Path) -> str | None:
    """Read the version out of a wheel name such as ``mammotion_cloud_sdk-1.0.1-py3-none-any.whl``."""
    stem = path.name[:-4] if path.name.endswith(".whl") else path.name
    if not stem.startswith(_WHEEL_NAME_PREFIX):
        return None
    # The last three segments of the filename are always python, abi, and platform. The version is the part before them.
    parts = stem[len(_WHEEL_NAME_PREFIX) :].rsplit("-", 3)
    if len(parts) != 4 or not parts[0]:
        return None
    return parts[0]


def _installed_sdk_version() -> str | None:
    try:
        from importlib.metadata import PackageNotFoundError, version
    except ImportError:
        return None
    try:
        return version(_SDK_DIST)
    except PackageNotFoundError:
        return None


def _bundled_wheel_is_newer(integration_dir: Path, config_root: Path) -> bool:
    """Reinstall only when the installed SDK is older than the wheel inside the zip.

    The same version number does not replace the old files in site-packages. A version newer than the wheel is not downgraded either.
    When the version cannot be read, leave the install as it is, so startup does not run pip every time.
    """
    wheel = _newest_bundled_wheel(
        # Security: only the wheel shipped inside the plugin is installed automatically.
        # <config>/wheels is writable by anything that can write /config; manual installs
        # from there still work through scripts/install_mammotion_sdk_wheel.sh.
        integration_dir / "wheels",
    )
    if wheel is None:
        return False
    bundled = _wheel_version(wheel)
    installed = _installed_sdk_version()
    if not bundled or not installed:
        _LOGGER.debug(
            "Skip SDK wheel upgrade; bundled=%s installed=%s wheel=%s",
            bundled,
            installed,
            wheel.name,
        )
        return False
    if _version_is_newer(bundled, installed):
        _LOGGER.info(
            "Bundled SDK wheel %s is newer than installed %s %s; reinstalling",
            bundled,
            _SDK_DIST,
            installed,
        )
        return True
    return False


def _bundled_wheel_content_changed(integration_dir: Path, config_root: Path) -> bool:
    """Reinstall a same-version wheel when its SDK files differ from the installed one.

    Test packages are rebuilt without bumping the version number, so a stale
    site-packages copy (for example a wheel with an older module mixed in) would
    otherwise stay forever. The runtime data marker records the fingerprint of the
    wheel last installed; a missing marker counts as changed so machines that
    already have stale files heal on the next start. A newer installed SDK is never
    downgraded.
    """
    wheel = _newest_bundled_wheel(integration_dir / "wheels")
    if wheel is None:
        return False
    bundled = _wheel_version(wheel)
    installed = _installed_sdk_version()
    if not bundled or not installed:
        return False
    if _version_is_newer(installed, bundled):
        return False
    current = _wheel_content_fingerprint(wheel)
    if current is None:
        return False
    if _read_wheel_fingerprint(config_root) == current:
        return False
    _LOGGER.info(
        "Bundled SDK wheel %s content differs from the installed %s %s; reinstalling",
        wheel.name,
        _SDK_DIST,
        installed,
    )
    return True


def _bundled_wheel_needs_install(integration_dir: Path, config_root: Path) -> bool:
    return _bundled_wheel_is_newer(
        integration_dir, config_root
    ) or _bundled_wheel_content_changed(integration_dir, config_root)


def ensure_local_sdk_path() -> Path | None:
    integration_dir = Path(__file__).resolve().parent
    config_root = integration_dir.parent.parent
    repo_root = config_root.parent
    chosen = _local_sdk_src(integration_dir, config_root, repo_root)

    if chosen is not None:
        path_str = str(chosen)
        if sys.path and sys.path[0] != path_str:
            if path_str in sys.path:
                sys.path.remove(path_str)
            sys.path.insert(0, path_str)
        elif path_str not in sys.path:
            sys.path.insert(0, path_str)
        try:
            import robotmower_sdk as loaded

            loaded_path = Path(getattr(loaded, "__file__", "")).resolve()
            if not str(loaded_path).startswith(str(chosen.resolve())):
                _LOGGER.info(
                    "Reloading robotmower_sdk from local source (was %s)",
                    loaded_path,
                )
                _purge_robotmower_sdk_modules()
        except ImportError:
            _purge_robotmower_sdk_modules()

    if chosen is None and not _use_local_src_env():
        # Importing successfully is not enough: pip at the same version will not replace the old files. Reinstall when the wheel version is higher or its SDK files changed.
        if _try_import_installed_sdk() and not _bundled_wheel_needs_install(
            integration_dir, config_root
        ):
            setattr(ensure_local_sdk_path, _MARKER, True)
            setattr(ensure_local_sdk_path, "_path", None)
            _LOGGER.debug("Using installed robotmower_sdk package")
            return None
        _pip_install_bundled_wheel(integration_dir, config_root)
        _purge_robotmower_sdk_modules()
        if _try_import_installed_sdk():
            setattr(ensure_local_sdk_path, _MARKER, True)
            setattr(ensure_local_sdk_path, "_path", None)
            return None

    if not getattr(ensure_local_sdk_path, _MARKER, False):
        _purge_robotmower_sdk_modules()

    setattr(ensure_local_sdk_path, _MARKER, True)
    setattr(ensure_local_sdk_path, "_path", chosen)
    if chosen:
        _LOGGER.debug("Mammotion SDK loaded from local source: %s", chosen)
    else:
        _LOGGER.warning(
            "Mammotion SDK not available. On HAOS: unzip the full plugin zip to /config "
            "(keep custom_components/mammotion/wheels/) and restart Home Assistant. "
            "Dev: pip install mammotion-cloud-sdk or Mammotion_Ha under config/."
        )
    return chosen


ensure_local_sdk_path()
