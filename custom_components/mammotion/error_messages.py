"""Localized messages for known device and API failures."""
from __future__ import annotations

import re
from typing import Any

_MESSAGES = {
    "firmware_upgrading": {
        "zh": "设备正在升级，暂时无法执行操作，请等待升级完成。",
        "en": "The mower is upgrading. Wait for the update to finish before sending commands.",
        "fr": "La tondeuse est en cours de mise à jour. Attendez la fin de la mise à jour avant de lancer une commande.",
        "de": "Der Mäher wird aktualisiert. Warten Sie, bis die Aktualisierung abgeschlossen ist, bevor Sie einen Befehl senden.",
    },
    "unbound": {
        "zh": "设备已解绑，请在 App 中重新绑定后再操作。", "en": "This mower is no longer linked to the account. Bind it again in the app before using it.",
        "fr": "Cette tondeuse n’est plus liée au compte. Associez-la à nouveau dans l’application avant de l’utiliser.", "de": "Dieser Mäher ist nicht mehr mit dem Konto verbunden. Binden Sie ihn in der App erneut, bevor Sie ihn verwenden.",
    },
    "battery": {
        "zh": "车辆电量不足，无法开始作业，请充电至 30% 或以上后重试。",
        "en": "The mower battery is too low to start. Charge it to at least 30% and try again.",
        "fr": "La batterie est trop faible pour démarrer. Chargez-la à au moins 30 % et réessayez.",
        "de": "Der Akku ist zum Starten zu schwach. Laden Sie ihn auf mindestens 30 % und versuchen Sie es erneut.",
    },
    "offline": {
        "zh": "设备已离线，请检查连接后重试。", "en": "The mower is offline. Check its connection and try again.",
        "fr": "La tondeuse est hors ligne. Vérifiez sa connexion et réessayez.", "de": "Der Mäher ist offline. Prüfen Sie die Verbindung und versuchen Sie es erneut.",
    },
    "network_dns": {
        "zh": "无法连接 Mammotion 云端，请检查 Home Assistant 的网络与 DNS 后重试。", "en": "Cannot connect to Mammotion. Check the Home Assistant network and DNS, then try again.",
        "fr": "Connexion à Mammotion impossible. Vérifiez le réseau et le DNS de Home Assistant, puis réessayez.", "de": "Verbindung zu Mammotion nicht möglich. Prüfen Sie Netzwerk und DNS von Home Assistant und versuchen Sie es erneut.",
    },
    "network_unreachable": {
        "zh": "Home Assistant 无法访问外网，请检查网络连接后重试。", "en": "Home Assistant cannot reach the internet. Check the network and try again.",
        "fr": "Home Assistant ne peut pas accéder à Internet. Vérifiez le réseau et réessayez.", "de": "Home Assistant kann das Internet nicht erreichen. Prüfen Sie das Netzwerk und versuchen Sie es erneut.",
    },
    "network_disconnected": {
        "zh": "云端连接中断，请稍后重试。", "en": "The cloud connection was interrupted. Try again later.",
        "fr": "La connexion au cloud a été interrompue. Réessayez plus tard.", "de": "Die Cloud-Verbindung wurde unterbrochen. Versuchen Sie es später erneut.",
    },
    "local_disconnected": {
        "zh": "本地连接已断开，请检查设备连接后重试。", "en": "The local connection is disconnected. Check the mower connection and try again.",
        "fr": "La connexion locale est interrompue. Vérifiez la connexion de la tondeuse et réessayez.", "de": "Die lokale Verbindung ist getrennt. Prüfen Sie die Verbindung des Mähers und versuchen Sie es erneut.",
    },
    "standby": {
        "zh": "设备未处于待机状态，无法开始作业。", "en": "The mower must be in standby before starting a job.",
        "fr": "La tondeuse doit être en veille avant de démarrer une tâche.", "de": "Der Mäher muss sich vor dem Start im Standby befinden.",
    },
    "status_check": {
        "zh": "设备状态自检未通过，无法开始作业，请检查设备状态。",
        "en": "The mower did not pass the status check. Check its status before starting.",
        "fr": "La vérification de l’état de la tondeuse a échoué. Vérifiez son état avant de démarrer.",
        "de": "Die Statusprüfung des Mähers ist fehlgeschlagen. Prüfen Sie seinen Status vor dem Start.",
    },
    "area_missing": {
        "zh": "没有可用的作业区域，请刷新地图后重试。", "en": "No work areas are available. Refresh the map and try again.",
        "fr": "Aucune zone de travail disponible. Actualisez la carte et réessayez.", "de": "Keine Arbeitsbereiche verfügbar. Aktualisieren Sie die Karte und versuchen Sie es erneut.",
    },
    "area_stale": {
        "zh": "所选区域已失效，请刷新地图后重新选择。", "en": "The selected area is no longer valid. Refresh the map and select it again.",
        "fr": "La zone sélectionnée n’est plus valide. Actualisez la carte et sélectionnez-la à nouveau.", "de": "Der gewählte Bereich ist ungültig. Aktualisieren Sie die Karte und wählen Sie ihn erneut.",
    },
    "no_task": {
        "zh": "未选择计划作业，请先选择计划。", "en": "No scheduled job is selected. Select one first.",
        "fr": "Aucune tâche planifiée sélectionnée. Sélectionnez-en une.", "de": "Kein geplanter Auftrag ausgewählt. Wählen Sie zuerst einen Auftrag.",
    },
    "command_failed": {
        "zh": "作业指令发送失败，请检查设备状态后重试。", "en": "The command could not be sent. Check the mower status and try again.",
        "fr": "La commande n’a pas pu être envoyée. Vérifiez l’état de la tondeuse et réessayez.", "de": "Der Befehl konnte nicht gesendet werden. Prüfen Sie den Status des Mähers und versuchen Sie es erneut.",
    },
    "request_failed": {
        "zh": "请求失败，请稍后重试。", "en": "The request failed. Try again later.",
        "fr": "La requête a échoué. Réessayez plus tard.", "de": "Die Anfrage ist fehlgeschlagen. Versuchen Sie es später erneut.",
    },
    "timeout": {
        "zh": "请求超时，请检查设备连接后重试。", "en": "The request timed out. Check the mower connection and try again.",
        "fr": "La requête a expiré. Vérifiez la connexion de la tondeuse et réessayez.", "de": "Die Anfrage hat zu lange gedauert. Prüfen Sie die Verbindung des Mähers und versuchen Sie es erneut.",
    },
    "auth": {
        "zh": "登录已失效，请重新登录。", "en": "Your session has expired. Sign in again.",
        "fr": "Votre session a expiré. Reconnectez-vous.", "de": "Ihre Sitzung ist abgelaufen. Melden Sie sich erneut an.",
    },
    "knife_unsupported": {
        "zh": "该设备不支持通过此选项调节刀高。", "en": "This mower does not support adjusting cutting height with this control.",
        "fr": "Cette tondeuse ne permet pas de régler la hauteur de coupe avec cette commande.", "de": "Bei diesem Mäher kann die Schnitthöhe nicht über diese Steuerung eingestellt werden.",
    },
    "unknown_device": {
        "zh": "未找到设备：{device}。", "en": "Unknown device: {device}.",
        "fr": "Appareil introuvable : {device}.", "de": "Unbekanntes Gerät: {device}.",
    },
    "multiple_entries": {
        "zh": "设备 {device} 存在于多个 Mammotion 集成中，请指定 entry_id。",
        "en": "Device {device} exists in multiple Mammotion entries; specify entry_id.",
        "fr": "L’appareil {device} existe dans plusieurs intégrations Mammotion ; indiquez entry_id.",
        "de": "Gerät {device} ist in mehreren Mammotion-Integrationen vorhanden; geben Sie entry_id an.",
    },
    "invalid_task": {
        "zh": "所选计划无效：{task}。", "en": "Invalid scheduled job: {task}.",
        "fr": "Tâche planifiée invalide : {task}.", "de": "Ungültiger geplanter Auftrag: {task}.",
    },
    "height_range": {
        "zh": "刀高应在 {minimum}～{maximum} 毫米之间，步长为 {step} 毫米。",
        "en": "Cutting height must be between {minimum} and {maximum} mm, in steps of {step} mm.",
        "fr": "La hauteur de coupe doit être comprise entre {minimum} et {maximum} mm, par pas de {step} mm.",
        "de": "Die Schnitthöhe muss zwischen {minimum} und {maximum} mm in Schritten von {step} mm liegen.",
    },
}


def error_message(hass: Any, key: str, **values: Any) -> str:
    """Use the Home Assistant language, with English as the fallback."""
    language = str(getattr(getattr(hass, "config", None), "language", None) or "en")
    language = language.lower().replace("_", "-").split("-", 1)[0]
    messages = _MESSAGES[key]
    return messages.get(language, messages["en"]).format(**values)


def error_details(error: BaseException | str) -> tuple[str | None, dict[str, str]]:
    """Identify a supported error and any dynamic translation values."""
    text = str(error).strip()
    lower = text.casefold()
    height = re.fullmatch(r"knife_height must be (\d+)\.\.(\d+) in steps of (\d+)", lower)
    if height:
        return "height_range", {"minimum": height[1], "maximum": height[2], "step": height[3]}
    if "battery must be at least 30%" in lower:
        key = "battery"
    elif "start self-check failed: device must be in standby" in lower:
        key = "standby"
    elif "device is offline" in lower or "设备已离线" in text or "设备离线" in text:
        key = "offline"
    elif "local api is not connected" in lower:
        key = "local_disconnected"
    elif "selected work area is no longer" in lower:
        key = "area_stale"
    elif any(part in lower for part in ("no work areas available", "no valid work areas", "no valid work zones", "no local work zones", "no local map directory", "no local work-zone hashes", "at least one work-zone hash", "select at least one work area")):
        key = "area_missing"
    elif lower.rstrip(".") == "no task selected":
        key = "no_task"
    elif lower.rstrip(".") == "command failed to send":
        key = "command_failed"
    elif lower.rstrip(".") == "request failure":
        key = "request_failed"
    elif text.startswith("无法连接 Mammotion 云端"):
        key = "network_dns"
    elif text.startswith("Home Assistant 无法访问外网"):
        key = "network_unreachable"
    elif text.startswith("云端连接中断"):
        key = "network_disconnected"
    elif text.startswith("该设备不支持通过此选项调节刀高"):
        key = "knife_unsupported"
    else:
        return None, {}
    return key, {}


def localize_error(hass: Any, error: BaseException | str) -> str:
    """Translate recognized errors; retain unrecognized server details."""
    key, values = error_details(error)
    return error_message(hass, key, **values) if key else str(error).strip()


def localized_exception(mapper: Any, hass: Any, key: str, **values: Any) -> BaseException:
    """Attach HA translation metadata so each frontend can use its language."""
    error = mapper(Exception(error_message(hass, key, **values)))
    from homeassistant.exceptions import HomeAssistantError

    if isinstance(error, HomeAssistantError):
        error.translation_domain = "mammotion"
        error.translation_key = key
        error.translation_placeholders = {name: str(value) for name, value in values.items()}
    return error


def mapped_error(mapper: Any, hass: Any, error: BaseException | str) -> BaseException:
    """Translate known errors and keep unknown provider messages intact."""
    key, values = error_details(error)
    return localized_exception(mapper, hass, key, **values) if key else mapper(Exception(str(error)))
