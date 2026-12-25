"""Select all or multiple mapped areas for the next immediate job."""
import json
import logging
import re
from pathlib import Path

from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from robotmower_sdk.transport.local.map_data import (
    cloud_map_absent,
    load_named_zones,
    load_zone_hashes,
    map_source_absent,
)
from .action_options import AREAS_FIELD, async_offer_options
from .device_bind import raise_if_device_unbound
from .entity import MammotionEntity

AREA_OPTION = "immediate_work_area"
AREA_SELECT_FEATURE = 1
# Stable option id for config/service/panel. The native select shows a label.
ALL_AREAS = "__all_areas__"
ALL_AREAS_LEGACY_LABEL = "全部区域"
_ALL_AREA_ALIASES = frozenset(
    {
        ALL_AREAS,
        ALL_AREAS_LEGACY_LABEL,
        "所有作业区域",
        "All areas",
        "Toutes les zones",
        "Alle Bereiche",
    }
)
_LEGACY_ZONE_LABEL = re.compile(r"^区域\s+(\S+?)(?:\s·\s(.*))?$")
_CN_ZONE_LABEL = re.compile(r"^区域([零一二三四五六七八九十]+)(?:\s·\s(.*))?$")
_LATIN_ZONE_LABEL = re.compile(r"^(?:Zone|Bereich)\s+(\S+?)(?:\s·\s(.*))?$")
_GENERIC_ZONE_NAME = re.compile(r"^(?:area|zone|区域)\s*(\d+)$", re.IGNORECASE)
_CN_DIGITS = "零一二三四五六七八九"
_CN_DIGIT_VALUE = {char: index for index, char in enumerate(_CN_DIGITS)}

_AREA_MESSAGES = {
    "invalid_selection": {
        "zh": "原区域已失效，请重新选择",
        "en": "The previous area is no longer valid. Please select again.",
        "fr": "La zone précédente n’est plus valide. Veuillez la sélectionner à nouveau.",
        "de": "Der bisherige Bereich ist ungültig. Bitte erneut auswählen.",
    },
    "selected_count": {
        "zh": "已选择 {count} 个区域",
        "en": "{count} areas selected",
        "fr": "{count} zones sélectionnées",
        "de": "{count} Bereiche ausgewählt",
    },
    "select_required": {
        "zh": "请选择一个或多个区域，或单独选择全部区域",
        "en": "Select one or more areas, or all areas on its own.",
        "fr": "Sélectionnez une ou plusieurs zones, ou toutes les zones séparément.",
        "de": "Wählen Sie einen oder mehrere Bereiche, oder alle Bereiche einzeln.",
    },
    "area_stale": {
        "zh": "区域已失效，请刷新地图后重新选择",
        "en": "The area is no longer valid. Refresh the map and select again.",
        "fr": "La zone n’est plus valide. Actualisez la carte et sélectionnez à nouveau.",
        "de": "Der Bereich ist ungültig. Aktualisieren Sie die Karte und wählen Sie erneut.",
    },
    "area_unknown": {
        "zh": "未找到区域：{names}。可选：{options}",
        "en": "Unknown area: {names}. Available: {options}",
        "fr": "Zone inconnue : {names}. Disponibles : {options}",
        "de": "Unbekannter Bereich: {names}. Verfügbar: {options}",
    },
    "no_map_areas": {
        "zh": "地图中没有可用区域，请等待地图下载完成",
        "en": "No work areas in the map yet. Wait for the map to download.",
        "fr": "Aucune zone dans la carte. Attendez le téléchargement de la carte.",
        "de": "Noch keine Bereiche in der Karte. Warten Sie auf den Kartendownload.",
    },
}


def _area_message(key: str, language: str | None, count: int | None = None) -> str:
    lang = _language_code(language)
    if lang.startswith("zh"):
        bucket = "zh"
    elif lang.startswith("fr"):
        bucket = "fr"
    elif lang.startswith("de"):
        bucket = "de"
    else:
        bucket = "en"
    text = _AREA_MESSAGES[key][bucket]
    if count is None:
        return text
    return text.format(count=count)


def _zone_option_key(zone_id: object) -> str:
    return f"zone:{zone_id}"


def _language_code(language: str | None) -> str:
    return str(language or "en").lower().replace("_", "-")


def _chinese_ordinal(number: int) -> str | None:
    if number <= 0 or number >= 100:
        return None
    if number < 10:
        return _CN_DIGITS[number]
    if number < 20:
        rest = number % 10
        return "十" + (_CN_DIGITS[rest] if rest else "")
    tens, ones = divmod(number, 10)
    return _CN_DIGITS[tens] + "十" + (_CN_DIGITS[ones] if ones else "")


def _parse_chinese_ordinal(text: str) -> int | None:
    if not text or any(char not in _CN_DIGIT_VALUE and char != "十" for char in text):
        return None
    if text == "十":
        return 10
    if text.startswith("十") and len(text) == 2:
        ones = _CN_DIGIT_VALUE.get(text[1])
        return 10 + ones if ones else None
    if "十" in text:
        tens, _, ones = text.partition("十")
        tens_value = _CN_DIGIT_VALUE.get(tens)
        if not tens_value:
            return None
        if not ones:
            return tens_value * 10
        ones_value = _CN_DIGIT_VALUE.get(ones)
        return tens_value * 10 + ones_value if ones_value else None
    if len(text) == 1 and text != "零":
        return _CN_DIGIT_VALUE.get(text)
    return None


def _zone_id_from_key(option_key: str) -> str | None:
    if not str(option_key).startswith("zone:"):
        return None
    return str(option_key).split(":", 1)[1].split("|", 1)[0]


def area_option_label(option_key: str, zone_name: str | None, language: str | None) -> str:
    """Label shown by the native Home Assistant select."""
    lang = _language_code(language)
    if option_key in _ALL_AREA_ALIASES:
        if lang.startswith("zh"):
            return "所有作业区域"
        if lang.startswith("fr"):
            return "Toutes les zones"
        if lang.startswith("de"):
            return "Alle Bereiche"
        return "All areas"
    zone_id = _zone_id_from_key(option_key)
    if zone_id is None:
        return str(option_key)
    if lang.startswith("zh"):
        ordinal = _chinese_ordinal(int(zone_id)) if zone_id.isdigit() else None
        base = f"区域{ordinal}" if ordinal else f"区域 {zone_id}"
    elif lang.startswith("de"):
        base = f"Bereich {zone_id}"
    else:
        base = f"Zone {zone_id}"
    name = str(zone_name or "").strip()
    generic = _GENERIC_ZONE_NAME.match(name)
    if not name or (generic and generic.group(1) == zone_id):
        return base
    return name


def display_area_labels(
    area_keys: list[str],
    zone_names: dict[str, str] | None,
    language: str | None,
) -> dict[str, str]:
    """Map stable option keys to unique labels, including the all-areas key."""
    names = zone_names or {}
    def is_custom_name(key: str) -> bool:
        name = str(names.get(key) or "").strip()
        return bool(name and not _GENERIC_ZONE_NAME.fullmatch(name) and not re.fullmatch(r"element_\d+", name))

    unnamed_numbers: dict[str, int] = {}
    if any(is_custom_name(key) for key in area_keys):
        unnamed = [key for key in area_keys if not is_custom_name(key)]
        def sort_key(key: str) -> tuple[int, int | str, str]:
            zone_id = _zone_id_from_key(key) or ""
            return (0, int(zone_id), key) if zone_id.isdigit() else (1, zone_id, key)
        unnamed_numbers = {key: index for index, key in enumerate(sorted(unnamed, key=sort_key), 1)}
    labels: dict[str, str] = {}
    seen: set[str] = set()
    for key in (ALL_AREAS, *area_keys):
        label = (
            area_option_label(_zone_option_key(unnamed_numbers[key]), None, language)
            if key in unnamed_numbers
            else area_option_label(key, names.get(key), language)
        )
        if label in seen:
            label = f"{label} ({key.removeprefix('zone:')})"
        seen.add(label)
        labels[key] = label
    return labels


def resolve_area_option(
    option: str,
    area_keys: list[str],
    zone_names: dict[str, str] | None,
    language: str | None,
) -> str:
    """Map a native label, legacy label, or stable key back to a stable key."""
    raw = str(option or "").strip()
    key_set = set(area_keys)
    if raw in _ALL_AREA_ALIASES:
        return ALL_AREAS
    if raw in key_set:
        return raw
    for key, label in display_area_labels(area_keys, zone_names, language).items():
        if raw == label:
            return key
    for pattern in (_LEGACY_ZONE_LABEL, _CN_ZONE_LABEL, _LATIN_ZONE_LABEL):
        match = pattern.match(raw)
        if not match:
            continue
        zone_id = match.group(1)
        if pattern is _CN_ZONE_LABEL:
            number = _parse_chinese_ordinal(zone_id)
            if number is None:
                continue
            zone_id = number
        candidate = _zone_option_key(zone_id)
        if candidate in key_set:
            return candidate
    return raw


def cloud_area_map_files(hass, device_id: str) -> dict:
    """The cloud path has no local map_files. Work areas are read from the extracted backup_nav."""
    safe_id = Path(str(device_id)).name
    if not safe_id or safe_id != str(device_id):
        return {}
    from .data_paths import maps_dir

    device_dir = maps_dir(hass) / safe_id
    # Once the cloud has confirmed there is no work map, do not list the old backup_nav on disk as areas.
    if cloud_map_absent(device_dir):
        return {}
    data_dir = device_dir / "backup_nav" / "data"
    zones = data_dir / "elements" / "zones.json"
    if not zones.is_file():
        return {}
    # The hash changes after the map is downloaded again, and the selector uses that change to re-read areas.
    try:
        stamp = (device_dir / "cloud_work_map.json").read_text(encoding="utf-8")
    except OSError:
        stamp = str(zones.stat().st_mtime_ns)
    return {"backup_nav": {"extracted_dir": str(data_dir), "cloud_stamp": stamp}}


def _zones_json_stamp(map_files: dict) -> tuple[tuple[str, int], ...]:
    """When zones.json changes, the map_files reference may stay the same, so the signature has to include zones.json on its own."""
    stamps: list[tuple[str, int]] = []
    for source in ("nav_incremental", "backup_nav"):
        root = map_files.get(source, {}).get("extracted_dir")
        if not root:
            continue
        zones_path = Path(root) / "elements" / "zones.json"
        if not zones_path.is_file():
            continue
        try:
            stamps.append((source, zones_path.stat().st_mtime_ns))
        except OSError:
            stamps.append((source, 0))
        names_path = Path(root) / "mapname.json"
        try:
            stamps.append((f"{source}:names", names_path.stat().st_mtime_ns))
        except OSError:
            stamps.append((f"{source}:names", 0))
    return tuple(stamps)


def maps_area_signature(
    map_files: dict,
    *,
    map_hash: dict | None = None,
) -> str:
    """This signature decides whether work-area options and names still match the current map, and therefore whether zones.json is read again."""
    payload = {
        "maps": map_files,
        "map_hash": map_hash or {},
        "zones_mtime": _zones_json_stamp(map_files),
    }
    return json.dumps(payload, sort_keys=True, default=str)


def read_areas(map_files, honor_local_hash: bool = False):
    """Return area options, names, and both area-hash lookups. Cloud commands send area ids."""
    for source in ("nav_incremental", "backup_nav"):
        root = map_files.get(source, {}).get("extracted_dir")
        if not root:
            continue
        device_dir = Path(root).parent.parent
        # Only the LAN honors map_hash. Cloud areas come from backup_nav and must not be cleared by an empty local hash.
        if honor_local_hash and map_source_absent(device_dir, source):
            continue
        path = Path(root) / "elements" / "zones.json"
        if not path.is_file():
            continue
        allowed = {str(item) for item in load_zone_hashes(Path(root).parent.parent, source=source)}
        zones = load_named_zones(path)
        areas: dict[str, str] = {}
        zone_names: dict[str, str] = {}
        hash_keys: dict[str, str] = {}
        for key, zone in zones.items():
            if not key.startswith("element_") or not isinstance(zone, dict) or zone.get("if_hide"):
                continue
            value = str(zone.get("hash_visual", zone.get("hash"))).strip()
            if not value or value not in allowed:
                continue
            zone_id = zone.get("id", key)
            opt_key = _zone_option_key(zone_id)
            if opt_key in areas:
                opt_key = _zone_option_key(f"{zone_id}|{key}")
            areas[opt_key] = value
            hash_keys[value] = opt_key
            work_hash = zone.get("hash")
            if work_hash is not None and str(work_hash).strip():
                hash_keys[str(work_hash).strip()] = opt_key
            if zone.get("name"):
                zone_names[opt_key] = str(zone["name"])
        return areas, zone_names, hash_keys
    return {}, {}, {}


def resolve_cloud_zone_ids(map_files, hashes: list[str]) -> list[str]:
    """A cloud immediate job is sent with map area ids."""
    _areas, _names, hash_keys = read_areas(map_files)
    resolved: list[str] = []
    for item in hashes:
        option = hash_keys.get(str(item).strip())
        if option is None:
            raise ValueError("Selected work area is no longer in the downloaded map")
        zone_id = option.removeprefix("zone:").split("|", 1)[0]
        if not zone_id or zone_id in resolved:
            continue
        resolved.append(zone_id)
    if not resolved:
        raise ValueError("No valid work areas selected")
    return resolved


async def async_resolve_area_names(coordinator, device_id: str, names: list[str]) -> list[str] | None:
    """Turn area names from an automation into area hashes for one immediate job.

    Accepts the labels shown in the panel / area select (custom names, 区域一 / 区域 1 /
    Zone 1, "名字 (3)" for duplicates) and the all-areas aliases. Returns None for all
    areas. Nothing is saved: the panel's own selection is left as it is.
    Raises HomeAssistantError listing the valid names when one does not match.
    """
    hass = coordinator.hass
    language = str(getattr(hass.config, "language", None) or "en")
    if coordinator.is_local:
        store = coordinator.get_device_store(device_id) or {}
        maps = store.get("map_files", {}) or {}
    else:
        maps = await hass.async_add_executor_job(cloud_area_map_files, hass, device_id)
    try:
        areas, zone_names, _hash_keys = await hass.async_add_executor_job(
            read_areas, maps, coordinator.is_local
        )
    except (OSError, ValueError):
        areas, zone_names = {}, {}
    keys = [resolve_area_option(name, list(areas), zone_names, language) for name in names]
    if ALL_AREAS in keys:
        if len(keys) != 1:
            raise HomeAssistantError(_area_message("select_required", language))
        return None
    if not areas:
        raise HomeAssistantError(_area_message("no_map_areas", language))
    unknown = [name for name, key in zip(names, keys) if key not in areas]
    if unknown:
        labels = display_area_labels(list(areas), zone_names, language)
        options = ", ".join(labels[key] for key in (ALL_AREAS, *areas))
        raise HomeAssistantError(
            _area_message("area_unknown", language).format(
                names=", ".join(unknown), options=options
            )
        )
    return list(dict.fromkeys(areas[key] for key in keys))


def cloud_all_zone_ids(hass, device_id: str) -> list[str]:
    """Cloud "all areas" is sent as the area ids of the current map."""
    areas, _names, _hash_keys = read_areas(cloud_area_map_files(hass, device_id))
    zone_ids: list[str] = []
    for option in areas:
        zone_id = option.removeprefix("zone:").split("|", 1)[0]
        if zone_id and zone_id not in zone_ids:
            zone_ids.append(zone_id)
    return zone_ids


class ImmediateAreaSelect(MammotionEntity, SelectEntity):
    _attr_has_entity_name = True
    # The name comes from the translation key immediate_work_area.
    _attr_translation_key = "immediate_work_area"
    _attr_icon = "mdi:vector-polygon"
    # Panel setting (automations pass areas to mammotion.start_mowing), not an automation action: CONFIG keeps its generic actions out of the
    # automation editor's device action list (the panel and direct entity targets still work).
    _attr_entity_category = EntityCategory.CONFIG
    # Marks the entity that implements select_work_areas (the service itself picks this
    # class out of a device target, so the task select is skipped).
    _attr_supported_features = AREA_SELECT_FEATURE

    def __init__(self, coordinator, device_id):
        super().__init__(coordinator, device_id, "immediate_work_area")
        self._areas = {}
        self._area_zone_names: dict[str, str] = {}
        self._hash_keys: dict[str, str] = {}
        self._map_signature = None
        self._refresh_task = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self._offer_areas()
        logging.getLogger(__name__).debug("Immediate work area selector ready: %s options=%s", self.entity_id, self.options)

    @property
    def available(self):
        return not self.coordinator.is_device_unbound(self.device_id)

    def _ui_language(self) -> str:
        hass = getattr(self, "hass", None)
        return str(getattr(getattr(hass, "config", None), "language", None) or "en")

    def _display_labels(self) -> dict[str, str]:
        return display_area_labels(list(self._areas), self._area_zone_names, self._ui_language())

    def _offer_areas(self) -> None:
        async_offer_options(self.hass, AREAS_FIELD, self.device_id, list(self._display_labels().values()))

    @property
    def current_option(self):
        labels = self._display_labels()
        selected = self.coordinator.config_entry.options.get(AREA_OPTION, {}).get(self.device_id)
        if selected is None:
            return labels[ALL_AREAS]
        if isinstance(selected, list):
            if len(selected) != 1:
                return _area_message("selected_count", self._ui_language(), len(selected))
            selected = selected[0]
        key = self._hash_keys.get(str(selected))
        if key is None:
            return _area_message("invalid_selection", self._ui_language())
        return labels[key]

    @property
    def extra_state_attributes(self):
        selected = self.coordinator.config_entry.options.get(AREA_OPTION, {}).get(self.device_id)
        hashes = selected if isinstance(selected, list) else [selected]
        return {
            "area_options": list(self._areas),
            "area_zone_names": dict(self._area_zone_names),
            "area_hash_keys": dict(self._hash_keys),
            "all_areas_option": ALL_AREAS,
            "selected_areas": [ALL_AREAS] if selected is None else [
                self._hash_keys[str(value)]
                for value in hashes
                if str(value) in self._hash_keys
            ],
            "selected_area_hashes": [] if selected is None else [str(value) for value in hashes],
            "selection_invalid": selected is not None and (
                not hashes or any(str(value) not in self._hash_keys for value in hashes)
            ),
        }

    @property
    def options(self):
        labels = self._display_labels()
        shown = [labels[ALL_AREAS], *[labels[key] for key in self._areas]]
        if self.current_option not in shown:
            shown.append(self.current_option)
        return shown

    async def async_update(self):
        map_hash: dict | None = None
        if self.coordinator.is_local:
            store = self.get_device_data()
            maps = store.get("map_files", {}) or {}
            map_hash = store.get("map_hash") or {}
        else:
            # Reading cloud_work_map.json must leave the event loop, or every map save is reported as a blocking call.
            maps = await self.coordinator.hass.async_add_executor_job(
                cloud_area_map_files, self.coordinator.hass, self.device_id
            )
        signature = maps_area_signature(maps, map_hash=map_hash)
        if signature == self._map_signature:
            return
        try:
            areas, zone_names, hash_keys = await self.coordinator.hass.async_add_executor_job(
                read_areas, maps, self.coordinator.is_local
            )
            self._areas = areas
            self._area_zone_names = zone_names
            self._hash_keys = hash_keys
        except (OSError, ValueError):
            self._areas = {}
            self._area_zone_names = {}
            self._hash_keys = {}
            return
        self._map_signature = signature

    def _handle_coordinator_update(self):
        super()._handle_coordinator_update()
        if self._refresh_task is None or self._refresh_task.done():
            async def refresh():
                await self.async_update()
                self._offer_areas()
                self.async_write_ha_state()
            self._refresh_task = self.hass.async_create_task(refresh())

    async def async_select_option(self, option):
        await self.async_select_areas([option])

    def _normalize_area_option(self, option: str) -> str:
        return resolve_area_option(
            option,
            list(self._areas),
            self._area_zone_names,
            self._ui_language(),
        )

    async def async_select_areas(self, areas):
        raise_if_device_unbound(self.coordinator, self.device_id)
        await self.async_update()
        normalized = [self._normalize_area_option(item) for item in areas]
        if not normalized or (ALL_AREAS in normalized and len(normalized) != 1):
            raise HomeAssistantError(_area_message("select_required", self._ui_language()))
        if any(
            option != ALL_AREAS and option not in self._areas for option in normalized
        ):
            raise HomeAssistantError(_area_message("area_stale", self._ui_language()))
        entry = self.coordinator.config_entry
        choices = dict(entry.options.get(AREA_OPTION, {}))
        choices[self.device_id] = None if normalized == [ALL_AREAS] else list(
            dict.fromkeys(self._areas[option] for option in normalized)
        )
        self.hass.config_entries.async_update_entry(entry, options={**entry.options, AREA_OPTION: choices})
        self.async_write_ha_state()
