"""Render localized Mammotion Job Report HTML independent of SDK version."""
from __future__ import annotations

import html
from typing import Any

_REPORT_TEXT = {
    "en": {
        "title": "Job report", "empty": "No work_data.json fields to display.",
        "section_summary": "Summary", "section_time": "Time", "section_metrics": "Job data", "section_notes": "Other",
        "Report ID": "Report ID", "Update Time": "Update Time", "作业名称": "Job name", "作业ID": "Job ID",
        "设备名称": "Device name", "作业类型": "Job type", "作业状态": "Job status", "作业完成度": "Completion",
        "作业开始时间": "Start time", "作业结束时间": "End time", "作业耗时": "Duration", "作业耗能": "Energy",
        "作业面积": "Area", "作业速度": "Speed", "路径间距": "Path spacing", "割草高度": "Mowing height",
        "剩余面积": "Remaining area", "剩余时间": "Remaining time", "继续作业": "Continue work",
        "是否需要重新建图": "Needs new map", "作业过程": "Work process", "地图文件": "Map file", "吸力挡位": "Power level",
        "速度档位": "Speed level", "泳池材质": "Material", "工作模式列表": "Work modes",
    },
    "zh": {
        "title": "作业报告", "empty": "没有可显示的 work_data.json 字段。",
        "section_summary": "概况", "section_time": "时间", "section_metrics": "作业数据", "section_notes": "其他",
        "Report ID": "报告 ID", "Update Time": "更新时间", "作业名称": "作业名称", "作业ID": "作业 ID",
        "设备名称": "设备名称", "作业类型": "作业类型", "作业状态": "作业状态", "作业完成度": "完成度",
        "作业开始时间": "开始时间", "作业结束时间": "结束时间", "作业耗时": "作业耗时", "作业耗能": "作业能耗",
        "作业面积": "作业面积", "作业速度": "作业速度", "路径间距": "路径间距", "割草高度": "割草高度",
        "剩余面积": "剩余面积", "剩余时间": "剩余时间", "继续作业": "继续作业", "是否需要重新建图": "需要重新建图",
        "作业过程": "作业过程", "地图文件": "地图文件", "吸力挡位": "吸力档位", "速度档位": "速度档位", "泳池材质": "材质", "工作模式列表": "工作模式",
    },
    "fr": {
        "title": "Rapport de tâche", "empty": "Aucun champ work_data.json à afficher.",
        "section_summary": "Aperçu", "section_time": "Temps", "section_metrics": "Données", "section_notes": "Autre",
        "Report ID": "ID du rapport", "Update Time": "Mise à jour", "作业名称": "Nom de la tâche", "作业ID": "ID de la tâche",
        "设备名称": "Nom de l'appareil", "作业类型": "Type de tâche", "作业状态": "État de la tâche", "作业完成度": "Progression",
        "作业开始时间": "Début", "作业结束时间": "Fin", "作业耗时": "Durée", "作业耗能": "Énergie", "作业面积": "Surface",
        "作业速度": "Vitesse", "路径间距": "Espacement des passages", "割草高度": "Hauteur de coupe", "剩余面积": "Surface restante",
        "剩余时间": "Temps restant", "继续作业": "Reprendre la tâche", "是否需要重新建图": "Nouvelle carte requise",
        "作业过程": "Déroulement", "地图文件": "Fichier de carte", "吸力挡位": "Niveau de puissance", "速度档位": "Niveau de vitesse", "泳池材质": "Matériau", "工作模式列表": "Modes de travail",
    },
    "de": {
        "title": "Arbeitsbericht", "empty": "Keine work_data.json-Felder zum Anzeigen.",
        "section_summary": "Überblick", "section_time": "Zeit", "section_metrics": "Daten", "section_notes": "Sonstiges",
        "Report ID": "Berichts-ID", "Update Time": "Aktualisiert", "作业名称": "Auftragsname", "作业ID": "Auftrags-ID",
        "设备名称": "Gerätename", "作业类型": "Auftragstyp", "作业状态": "Auftragsstatus", "作业完成度": "Fortschritt",
        "作业开始时间": "Startzeit", "作业结束时间": "Endzeit", "作业耗时": "Dauer", "作业耗能": "Energie", "作业面积": "Fläche",
        "作业速度": "Geschwindigkeit", "路径间距": "Spurabstand", "割草高度": "Schnitthöhe", "剩余面积": "Verbleibende Fläche",
        "剩余时间": "Verbleibende Zeit", "继续作业": "Auftrag fortsetzen", "是否需要重新建图": "Neue Karte erforderlich",
        "作业过程": "Arbeitsverlauf", "地图文件": "Kartendatei", "吸力挡位": "Leistungsstufe", "速度档位": "Geschwindigkeitsstufe", "泳池材质": "Material", "工作模式列表": "Arbeitsmodi",
    },
}

_VALUE_TEXT = {
    "en": {"单次作业": "One-time job", "计划作业": "Scheduled job", "drop mow": "Drop mow", "未知": "Unknown", "工作中": "Working", "暂停中": "Paused", "用户结束": "Ended by user", "作业意外中断": "Unexpectedly interrupted", "顺利完成": "Completed", "无事件": "No event", "自动开始": "Started automatically", "手动开始": "Started manually", "自动继续": "Resumed automatically", "手动继续": "Resumed manually", "自动暂停": "Paused automatically", "手动暂停": "Paused manually", "夜间动物保护": "Night animal protection", "恶劣天气保护": "Severe weather protection", "免打扰": "Do not disturb", "低电量回充": "Returning to dock: low battery", "夜间不作业": "No night work", "顺利结束": "Finished successfully", "意外结束": "Ended unexpectedly", "用户手动结束": "Ended manually by user", "车端网络异常": "Device network error", "不能": "No", "可以": "Yes", "单修剪": "Mowing only", "单集草": "Collection only", "修剪+集草": "Mowing + collection"},
    "fr": {"单次作业": "Tâche ponctuelle", "计划作业": "Tâche planifiée", "drop mow": "Tonte ponctuelle", "未知": "Inconnu", "工作中": "En cours", "暂停中": "En pause", "用户结束": "Terminée par l'utilisateur", "作业意外中断": "Interrompue", "顺利完成": "Terminée", "无事件": "Aucun événement", "自动开始": "Démarrage automatique", "手动开始": "Démarrage manuel", "自动继续": "Reprise automatique", "手动继续": "Reprise manuelle", "自动暂停": "Pause automatique", "手动暂停": "Pause manuelle", "夜间动物保护": "Protection nocturne des animaux", "恶劣天气保护": "Protection contre les intempéries", "免打扰": "Ne pas déranger", "低电量回充": "Retour pour batterie faible", "夜间不作业": "Pas de travail nocturne", "顺利结束": "Terminée avec succès", "意外结束": "Terminée de façon inattendue", "用户手动结束": "Terminée manuellement", "车端网络异常": "Anomalie réseau de l'appareil", "可以": "Oui", "不能": "Non"},
    "de": {"单次作业": "Einmaliger Auftrag", "计划作业": "Geplanter Auftrag", "drop mow": "Einmaliges Mähen", "未知": "Unbekannt", "工作中": "In Arbeit", "暂停中": "Pausiert", "用户结束": "Vom Benutzer beendet", "作业意外中断": "Unerwartet unterbrochen", "顺利完成": "Abgeschlossen", "无事件": "Kein Ereignis", "自动开始": "Automatisch gestartet", "手动开始": "Manuell gestartet", "自动继续": "Automatisch fortgesetzt", "手动继续": "Manuell fortgesetzt", "自动暂停": "Automatisch pausiert", "手动暂停": "Manuell pausiert", "夜间动物保护": "Nächtlicher Tierschutz", "恶劣天气保护": "Schutz bei schlechtem Wetter", "免打扰": "Nicht stören", "低电量回充": "Rückkehr wegen niedrigem Akkustand", "夜间不作业": "Keine Nachtarbeit", "顺利结束": "Erfolgreich beendet", "意外结束": "Unerwartet beendet", "用户手动结束": "Vom Benutzer manuell beendet", "车端网络异常": "Netzwerkfehler am Gerät", "可以": "Ja", "不能": "Nein"},
}

_VALUE_TEXT["en"]["恢复作业"] = "Resumed job"
_VALUE_TEXT["fr"]["恢复作业"] = "Reprise du travail"
_VALUE_TEXT["de"]["恢复作业"] = "Arbeit fortgesetzt"
_VALUE_TEXT["fr"].update({
    "单修剪": "Tonte uniquement",
    "单集草": "Ramassage uniquement",
    "修剪+集草": "Tonte et ramassage",
})
_VALUE_TEXT["de"].update({
    "单修剪": "Nur Mähen",
    "单集草": "Nur Sammeln",
    "修剪+集草": "Mähen und Sammeln",
})


def normalize_report_language(language: str | None) -> str:
    """Return a supported report language from a locale string."""
    base = str(language or "en").replace("_", "-").lower().split("-", 1)[0]
    return base if base in _REPORT_TEXT else "en"


def report_text(language: str | None, key: str) -> str:
    """Return a localized report label with an English per-key fallback."""
    language = normalize_report_language(language)
    return _REPORT_TEXT[language].get(key, _REPORT_TEXT["en"].get(key, key))


def _report_value(language: str | None, value: Any) -> Any:
    language = normalize_report_language(language)
    if isinstance(value, list):
        return "\n".join(str(_report_value(language, item)) for item in value)
    if isinstance(value, bool):
        return {"en": {True: "Yes", False: "No"}, "fr": {True: "Oui", False: "Non"}, "de": {True: "Ja", False: "Nein"}}.get(language, {}).get(value, value)
    if not isinstance(value, str):
        return value
    translated = _VALUE_TEXT.get(language, {}).get(value, value)
    for source, target in _VALUE_TEXT.get(language, {}).items():
        translated = translated.replace(source, target)
    units = {"en": ("h ", "m ", "s"), "fr": ("h ", "min ", "s"), "de": (" Std. ", " Min. ", " Sek.")}
    if language in units:
        hour, minute, second = units[language]
        translated = translated.replace("小时", hour).replace("分", minute).replace("秒", second)
    return translated


# Short fields sit side by side in two columns. Long text and links each take a full row. The work process goes last and is listed by time.
_FIELD_SECTIONS = (
    ("section_summary", ("作业名称", "作业ID", "设备名称", "作业类型", "作业状态", "作业完成度")),
    ("section_time", ("作业开始时间", "作业结束时间", "作业耗时", "剩余时间")),
    ("section_metrics", (
        "作业面积", "剩余面积", "作业耗能", "作业速度", "路径间距", "割草高度",
        "吸力挡位", "速度档位", "泳池材质",
    )),
    ("section_notes", ("继续作业", "是否需要重新建图", "地图文件", "工作模式列表", "Report ID", "Update Time")),
)
_PROCESS_KEY = "作业过程"
_WIDE_KEYS = {"地图文件", "工作模式列表", _PROCESS_KEY}

_REPORT_CSS = """
:root { color-scheme: light dark; }
body {
  margin: 0;
  padding: 6px 22px 28px;
  font: 14px/1.45 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: CanvasText;
  background: Canvas;
}
h1 { margin: 16px 0 0; font-size: 18px; line-height: 1.3; font-weight: 700; }
h2 {
  margin: 22px 0 2px;
  color: GrayText;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: .11em;
  text-transform: uppercase;
}
section:first-of-type h2 { margin-top: 14px; }
dl { display: grid; grid-template-columns: 1fr 1fr; column-gap: 36px; margin: 0; }
.field { min-width: 0; padding: 11px 0 12px; border-bottom: 1px solid rgba(127,127,127,.28); }
.field.wide { grid-column: 1 / -1; }
dt { margin: 0; color: GrayText; font-size: 12px; font-weight: 500; }
dd {
  margin: 3px 0 0;
  font-size: 15px;
  font-weight: 650;
  font-variant-numeric: tabular-nums;
  white-space: pre-wrap;
  word-break: break-word;
}
dd a { font-size: 13px; font-weight: 550; word-break: break-all; }
.steps { list-style: none; margin: 0; padding: 0; }
.steps li {
  display: grid;
  grid-template-columns: 5.6em minmax(0, 1fr);
  gap: 12px;
  align-items: baseline;
  padding: 11px 0;
  border-bottom: 1px solid rgba(127,127,127,.28);
}
.steps time { color: GrayText; font-size: 13px; font-variant-numeric: tabular-nums; }
.steps li.plain { grid-template-columns: 1fr; }
@media (max-width: 560px) { dl { grid-template-columns: 1fr; } }
"""


def _cell_html(language: str, value: Any) -> str:
    """Render one report value, keeping a single web address clickable."""
    rendered = _report_value(language, value)
    text = str(rendered)
    escaped = html.escape(text, quote=True)
    if text.startswith(("http://", "https://")) and "\n" not in text:
        return f'<a href="{escaped}" target="_blank" rel="noopener">{escaped}</a>'
    return escaped


def _is_wide_field(key: str, value: Any) -> bool:
    if key in _WIDE_KEYS or isinstance(value, list):
        return True
    return isinstance(value, str) and (len(value) > 48 or "\n" in value)


def _fields_html(language: str, fields: list[tuple[str, Any]]) -> str:
    cells = []
    for key, value in fields:
        label = html.escape(report_text(language, str(key)))
        wide = " wide" if _is_wide_field(key, value) else ""
        cells.append(f"<div class='field{wide}'><dt>{label}</dt><dd>{_cell_html(language, value)}</dd></div>")
    return f"<dl>{''.join(cells)}</dl>"


def _section_html(language: str, title_key: str, fields: list[tuple[str, Any]]) -> str:
    title = html.escape(report_text(language, title_key))
    return f"<section><h2>{title}</h2>{_fields_html(language, fields)}</section>"


def _clock_time(text: str) -> bool:
    return len(text) == 8 and text[2] == ":" and text[5] == ":" and text.replace(":", "").isdigit()


def _process_html(language: str, value: Any) -> str:
    lines = value if isinstance(value, list) else str(_report_value(language, value)).split("\n")
    items = []
    for line in lines:
        text = str(_report_value(language, line)).strip()
        if not text:
            continue
        when, separator, event = text.partition(" ")
        if separator and _clock_time(when):
            items.append(f"<li><time>{html.escape(when)}</time><span>{html.escape(event)}</span></li>")
        else:
            items.append(f"<li class='plain'><span>{html.escape(text)}</span></li>")
    if not items:
        return ""
    title = html.escape(report_text(language, _PROCESS_KEY))
    return f"<section><h2>{title}</h2><ol class='steps'>{''.join(items)}</ol></section>"


def html_work_report(detail: dict[str, Any], resource_id: str, language: str = "en") -> str:
    """Build a safe, localized standalone Job Report document."""
    assigned: set[str] = set()
    blocks: list[str] = []
    for title_key, keys in _FIELD_SECTIONS:
        if title_key == "section_notes":
            continue
        fields = [(key, detail[key]) for key in keys if key in detail]
        assigned.update(key for key, _value in fields)
        if fields:
            blocks.append(_section_html(language, title_key, fields))
    note_keys = next(keys for title_key, keys in _FIELD_SECTIONS if title_key == "section_notes")
    notes = [(key, detail[key]) for key in note_keys if key in detail]
    assigned.update(key for key, _value in notes)
    notes.extend((key, value) for key, value in detail.items() if key not in assigned and key != _PROCESS_KEY)
    if notes:
        blocks.append(_section_html(language, "section_notes", notes))
    if _PROCESS_KEY in detail:
        process = _process_html(language, detail[_PROCESS_KEY])
        if process:
            blocks.append(process)
    # The download resource is named task_report, not the job name. The dialog title is already Job report, so that name is not repeated here.
    raw_title = str(detail.get("作业名称") or detail.get("Report ID") or "").strip()
    if not raw_title or raw_title in {str(resource_id or ""), "task_report"}:
        document_title = report_text(language, "title")
        heading = ""
    else:
        document_title = raw_title
        heading = f"<h1>{html.escape(raw_title, quote=True)}</h1>"
    escaped_title = html.escape(document_title, quote=True)
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{escaped_title}</title><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<style>{_REPORT_CSS}</style></head><body>{heading}{''.join(blocks)}</body></html>"
    )
