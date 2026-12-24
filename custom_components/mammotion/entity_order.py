"""Keep each mower's device-page entities in one fixed order.

The device page draws a control card, then a sensor card. Inside a card, an
entity with no registry name is treated as the device itself and pinned first.
A localized device title was pinned on one mower and left in another slot on the other, so the
two lists never lined up.

entity_id stays the same. A missing name is filled from the current language
so the row is no longer pinned, and a stray entity category is cleared so the
row stays in the control card.
"""
from __future__ import annotations

import logging
from collections.abc import Callable, Mapping

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

# Top-to-bottom order on the device page. An entity added later is inserted at this position instead of being placed at the end of the list.
_ENTITY_KEY_ORDER: tuple[str, ...] = (
    "start_planned_mowing",
    "cancel_return_to_dock",
    "end_current_job",
    "lawn_mower",
    "oauth_task_select",
    "next_scheduled_job",
    "next_job_minutes",
    "immediate_knife_height",
    "immediate_work_area",
    "device_nickname",
    "work_area",
    "work_progress",
    "elapsed_time",
    "left_time",
    "remain_area",
    "error_code",
    "problem",
    "online",
    "last_online",
    "main_status",
    "self_check_status",
    "battery_level",
    "charging",
    "wifi_signal_grid",
    "four_g_signal_grid",
    "wifi_enable",
    "model",
    "version",
    "mileage",
    "work_time",
    "bat_cycles",
    "blade_used_time",
    "task_report",
    "local_connection_status",
    "device_tracker",
)
_ENTITY_KEY_RANK: dict[str, int] = {
    key: index for index, key in enumerate(_ENTITY_KEY_ORDER)
}
# unique_id is "{device_id}_{entity_key}". device_id itself may contain underscores, so the suffix is matched from longest to shortest.
_ENTITY_KEYS_LONGEST_FIRST: tuple[str, ...] = tuple(
    sorted(_ENTITY_KEY_ORDER, key=len, reverse=True)
)
_ORDER_UNSUB_KEY = "entity_order_unsub"
_ALIGN_DELAY_SECONDS = 1.0
_OURS = frozenset({DOMAIN, "mammotion_sdk"})
# These keys already belong in the diagnostic group. Clearing the category would move them up into the main list.
_DIAGNOSTIC_KEYS = frozenset(
    {
        "model",
        "version",
        "mileage",
        "work_time",
        "bat_cycles",
        "blade_used_time",
        "task_report",
        "local_connection_status",
    }
)
# Panel settings the entities themselves mark as CONFIG. Clearing the category would put their
# generic select/number actions back into the automation editor's device action list, so it is kept
# (they show in the device page's configuration card instead of the control card).
_CONFIG_KEYS = frozenset(
    {
        # Buttons: their commands are listed in the automation editor as mammotion.* services.
        "start_planned_mowing",
        "cancel_return_to_dock",
        "end_current_job",
        "oauth_task_select",
        "immediate_work_area",
        "immediate_knife_height",
    }
)
_KEY_ENTITY_DOMAIN: dict[str, str] = {
    "start_planned_mowing": "button",
    "cancel_return_to_dock": "button",
    "end_current_job": "button",
    "lawn_mower": "lawn_mower",
    "oauth_task_select": "select",
    "immediate_work_area": "select",
    "immediate_knife_height": "number",
    "device_tracker": "device_tracker",
    "charging": "binary_sensor",
    "problem": "binary_sensor",
}
for _sensor_key in (
    "device_nickname",
    "work_area",
    "work_progress",
    "elapsed_time",
    "left_time",
    "remain_area",
    "error_code",
    "problem",
    "online",
    "last_online",
    "main_status",
    "self_check_status",
    "battery_level",
    "charging",
    "wifi_signal_grid",
    "four_g_signal_grid",
    "wifi_enable",
    "model",
    "version",
    "mileage",
    "work_time",
    "bat_cycles",
    "blade_used_time",
    "task_report",
    "next_scheduled_job",
    "next_job_minutes",
    "local_connection_status",
):
    _KEY_ENTITY_DOMAIN[_sensor_key] = "sensor"


def entity_key_from_unique_id(unique_id: str) -> str | None:
    """Return the entity key stored at the end of a Mammotion unique_id."""
    for key in _ENTITY_KEYS_LONGEST_FIRST:
        if unique_id.endswith(f"_{key}"):
            return key
    return None


def entity_key_for(unique_id: str, domain: str | None) -> str | None:
    """Resolve the order key. Older lawn_mower rows are not always suffixed."""
    key = entity_key_from_unique_id(unique_id)
    if key is not None:
        return key
    if domain == "lawn_mower":
        return "lawn_mower"
    return None


def ordered_entity_ids(
    entity_ids: list[str],
    unique_id_for: Callable[[str], str],
    domain_for: Callable[[str], str | None] = lambda _entity_id: None,
) -> list[str]:
    """Sort one device's entity ids. Unknown keys keep their current order, after known keys."""
    decorated: list[tuple[int, int, str]] = []
    for index, entity_id in enumerate(entity_ids):
        key = entity_key_for(unique_id_for(entity_id), domain_for(entity_id))
        rank = _ENTITY_KEY_RANK[key] if key in _ENTITY_KEY_RANK else len(_ENTITY_KEY_RANK)
        decorated.append((rank, index, entity_id))
    decorated.sort()
    return [entity_id for _, _, entity_id in decorated]


def apply_device_entity_order(
    entity_ids: list[str],
    device_id_for: Callable[[str], str | None],
    unique_id_for: Callable[[str], str],
    domain_for: Callable[[str], str | None] = lambda _entity_id: None,
) -> list[str]:
    """Reorder Mammotion entities inside the slots they already occupy.

    Other integrations stay where they are. Only the relative order of one
    device's own entities changes, which is what the device page shows.
    """
    slots_by_device: dict[str, list[int]] = {}
    ids_by_device: dict[str, list[str]] = {}
    for index, entity_id in enumerate(entity_ids):
        device_id = device_id_for(entity_id)
        if device_id is None:
            continue
        slots_by_device.setdefault(device_id, []).append(index)
        ids_by_device.setdefault(device_id, []).append(entity_id)

    reordered = list(entity_ids)
    for device_id, slots in slots_by_device.items():
        ordered = ordered_entity_ids(
            ids_by_device[device_id], unique_id_for, domain_for
        )
        for slot, entity_id in zip(slots, ordered, strict=True):
            reordered[slot] = entity_id
    return reordered


def async_setup_entity_order(hass: HomeAssistant, entry_id: str) -> None:
    """Watch for entities added after setup and align that device again."""
    entry_data = hass.data[DOMAIN][entry_id]
    if entry_data.get(_ORDER_UNSUB_KEY) is not None:
        return

    timer_unsub: Callable[[], None] | None = None

    async def _align(_now=None) -> None:
        # A plain synchronous callback is handed to a worker thread. hass.async_create_task cannot be called there, so a switch would raise.
        nonlocal timer_unsub
        timer_unsub = None
        await async_align_entity_order(hass, entry_id)

    def _schedule() -> None:
        nonlocal timer_unsub
        if timer_unsub is not None:
            timer_unsub()
        timer_unsub = async_call_later(hass, _ALIGN_DELAY_SECONDS, _align)

    @callback
    def _on_registry(event: Event) -> None:
        if event.data.get("action") != "create":
            return
        entity_id = event.data.get("entity_id")
        if not isinstance(entity_id, str):
            return
        registry = er.async_get(hass)
        entry = registry.entities.get(entity_id)
        if not _is_ours(entry, entry_id):
            return
        # New entities are appended to the end of the registry. Sort the whole set once this batch has finished being created.
        _schedule()

    unsub_bus = hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _on_registry)

    def _stop() -> None:
        nonlocal timer_unsub
        unsub_bus()
        if timer_unsub is not None:
            timer_unsub()
            timer_unsub = None

    entry_data[_ORDER_UNSUB_KEY] = _stop


def async_stop_entity_order(entry_data: Mapping[str, object] | None) -> None:
    """Cancel the registry listener. Safe when setup never registered one."""
    if not entry_data:
        return
    stop = entry_data.get(_ORDER_UNSUB_KEY)
    if callable(stop):
        stop()


async def async_align_entity_order(hass: HomeAssistant, entry_id: str) -> None:
    """Rewrite this config entry's entity registry order. Does not change entity_id."""
    registry = er.async_get(hass)
    items = registry.entities
    data = getattr(items, "data", None)
    if not isinstance(data, dict):
        return

    names_changed = await _normalize_registry_entries(hass, registry, data, entry_id)

    def _device_id_for(entity_id: str) -> str | None:
        entry = data.get(entity_id)
        if not _is_ours(entry, entry_id):
            return None
        return entry.device_id

    def _unique_id_for(entity_id: str) -> str:
        entry = data.get(entity_id)
        return str(getattr(entry, "unique_id", "") or "")

    def _domain_for(entity_id: str) -> str | None:
        entry = data.get(entity_id)
        domain = getattr(entry, "domain", None)
        return str(domain) if domain else None

    current = list(data)
    reordered = apply_device_entity_order(
        current, _device_id_for, _unique_id_for, _domain_for
    )
    device_index = getattr(items, "_device_id_index", None)
    index_changed = _reorder_device_index(
        device_index, data, entry_id, _unique_id_for, _domain_for
    )
    if reordered == current and not index_changed and not names_changed:
        return

    if reordered != current:
        rebuilt = {entity_id: data[entity_id] for entity_id in reordered}
        data.clear()
        data.update(rebuilt)
    registry.async_schedule_save()
    _LOGGER.info("Aligned Mammotion entity order for config entry %s", entry_id)


def _reorder_device_index(
    device_index: object,
    data: dict,
    entry_id: str,
    unique_id_for: Callable[[str], str],
    domain_for: Callable[[str], str | None],
) -> bool:
    """Match the per-device index to the same order. Some lookups read this, not the main dict."""
    if not isinstance(device_index, dict):
        return False
    changed = False
    for bucket in list(device_index.values()):
        if not isinstance(bucket, dict) or not bucket:
            continue
        sample = data.get(next(iter(bucket)))
        if not _is_ours(sample, entry_id):
            continue
        ordered = ordered_entity_ids(list(bucket), unique_id_for, domain_for)
        if ordered == list(bucket):
            continue
        bucket.clear()
        for entity_id in ordered:
            bucket[entity_id] = True
        changed = True
    return changed


def _is_ours(entry: object, entry_id: str) -> bool:
    if entry is None:
        return False
    return bool(
        getattr(entry, "config_entry_id", None) == entry_id
        and getattr(entry, "platform", None) in _OURS
        and getattr(entry, "device_id", None)
    )


def _translation_lookup_key(entity_key: str) -> str:
    domain = _KEY_ENTITY_DOMAIN.get(entity_key, "sensor")
    return f"component.{DOMAIN}.entity.{domain}.{entity_key}.name"


def _device_names(hass: HomeAssistant, entry_id: str) -> dict[str, str]:
    """HA device id → name shown when an entity has no name of its own."""
    from homeassistant.helpers import device_registry as dr

    registry = dr.async_get(hass)
    names: dict[str, str] = {}
    # Only this config entry's devices are looked up (see _is_ours). Iterating the
    # registry container with .devices.values() is deprecated and stops working in
    # Home Assistant 2027.9.0; the helper is the supported lookup.
    for device in dr.async_entries_for_config_entry(registry, entry_id):
        name = device.name_by_user or device.name
        if name:
            names[device.id] = name
    return names


async def _canonical_names(hass: HomeAssistant) -> dict[str, str]:
    """Same display name for a key on every mower. Empty means leave it alone."""
    translations = await async_get_translations(
        hass, hass.config.language, "entity", [DOMAIN]
    )
    names: dict[str, str] = {}
    for key in _ENTITY_KEY_ORDER:
        translated = translations.get(_translation_lookup_key(key))
        if translated:
            names[key] = translated
    return names


def _needs_own_name(entry: object, device_names: Mapping[str, str]) -> bool:
    """True when the device page would pin this row to the top of its card.

    The card treats a missing name, or a name that is just the device name, as
    the device itself and lists it before every named row.
    """
    original_name = getattr(entry, "original_name", None)
    if getattr(entry, "name", None):
        return False
    if not original_name:
        return True
    device_id = getattr(entry, "device_id", None)
    return bool(device_id and original_name == device_names.get(device_id))


async def _normalize_registry_entries(
    hass: HomeAssistant,
    registry: er.EntityRegistry,
    data: dict,
    entry_id: str,
) -> bool:
    """Give every row the same name and keep non-diagnostic rows out of the diagnostic card.

    A row with no name of its own is pinned to the top. One mower's lawn mower
    was pinned and the other's stayed after Wi-Fi, so the lists never matched.
    """
    names = await _canonical_names(hass)
    device_names = _device_names(hass, entry_id)
    changed = False
    for entity_id, entry in list(data.items()):
        if not _is_ours(entry, entry_id):
            continue
        key = entity_key_for(
            str(getattr(entry, "unique_id", "") or ""),
            getattr(entry, "domain", None),
        )
        if key is None:
            continue
        if _needs_own_name(entry, device_names):
            translated = names.get(key)
            if translated:
                registry.async_update_entity(entity_id, original_name=translated)
                changed = True
                entry = data.get(entity_id, entry)
        if (
            key not in _DIAGNOSTIC_KEYS
            and key not in _CONFIG_KEYS
            and getattr(entry, "entity_category", None) is not None
        ):
            registry.async_update_entity(entity_id, entity_category=None)
            changed = True
    return changed
