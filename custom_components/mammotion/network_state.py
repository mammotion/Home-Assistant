"""Merge partial network snapshots without erasing fields absent from a push."""
from typing import Any


def merge_network_info(store: dict[str, Any], update: dict[str, Any]) -> bool:
    current = store.get("network_info") or {}
    merged = dict(current)
    for key, value in update.items():
        if isinstance(value, dict):
            section = dict(current.get(key) or {})
            section.update({k: v for k, v in value.items() if v is not None})
            merged[key] = section
        elif value is not None:
            merged[key] = value
    if merged == current:
        return False
    store["network_info"] = merged
    return True


def merge_network_push(store: dict[str, Any], state: dict[str, Any]) -> bool:
    fields = {
        "wifi": {"wifiSsid": "ssid", "wifiIp": "ip", "wifiMac": "mac",
                 "wifiConnected": "connected", "wifiRssi": "rssi",
                 "wifiEnable": "available", "wifiSignalGrid": "signal_grid"},
        "cellular": {"fourGIp": "ip", "fourGImei": "imei", "fourGApn": "apn",
                     "fourGRssi": "rssi", "fourGEnable": "enabled", "fourGLinkType": "link_type",
                     "fourGAvailable": "available", "fourGSignalGrid": "signal_grid"},
    }
    update = {}
    if state.get("usedNet") is not None:
        update["used_network"] = state["usedNet"]
    for section, mapping in fields.items():
        values = {target: state[source] for source, target in mapping.items()
                  if source in state and state[source] is not None}
        for key in ("available", "enabled"):
            if key in values:
                values[key] = str(values[key]).lower() not in ("0", "false")
        if values:
            update[section] = values
    return merge_network_info(store, update) if update else False
