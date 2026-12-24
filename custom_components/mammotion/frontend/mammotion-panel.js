(() => {
const REPORT_TRANSLATIONS = {
  en: {
    no_actions_available: "No actions available", location_unavailable: "Location unavailable",
    waiting_mower_location: "Waiting for mower location", map_load_failed: "Map could not be loaded",
    manual_cutting_height: "Please adjust the cutting height using the top knob.",
    select_device: "Select mower",
    switch_device: "Switch mower",
    select_local_device: "Select local mower",
    scanning_devices: "Scanning for mowers on your LAN…",
    loading_device_list: "Loading mower list…",
    refresh_bound_devices: "Refresh bound mowers",
    settings_title: "Settings", settings_submit: "Submit", settings_loading: "Loading…", settings_failed: "Could not open the settings. Try again.",
    connection_settings: "Connection settings", connection_mode_local: "Local mode", connection_mode_cloud: "Cloud mode",
    signed_out_title: "Account Not Connected", signed_out_body: "Your Mammotion account is not currently connected to Home Assistant. Sign in to access your devices and connection settings.",
    signed_out_badge: "Not Authenticated", signed_out_button: "Connect Mammotion Account", reauth_badge: "Sign-in Expired",
    refreshing_devices: "Checking bound mowers…",
    refresh_devices_failed: "Could not refresh the mower list. Try again.",
    refresh_devices_busy: "A refresh is already running. Try again in a moment.",
    no_devices_found: "No mowers on this account. Bind a device in the Mammotion app first.",
    device_switch_ip_col: "IP",
    lan_reachable: "Reachable",
    lan_unreachable: "Unreachable",
    lan_unverified: "Not verified",
    local_subnet_mismatch: "Different subnet",
    local_lan_unreachable: "LAN unreachable",
    local_not_admitted: "Connection refused",
    local_access_disabled: "Local Access Disabled", local_firmware_unsupported: "Firmware does not support Local Access",
    local_access_on: "Local Access on",
    local_access_on_cloud_hint: "Local Access is enabled while using Cloud Mode. Disable it to stop the local WebSocket service.",
    model_supported: "Supported",
    model_unsupported: "Unsupported device",
    model_support_unknown: "Unknown",
    cloud_model_support_unknown: "Couldn't confirm whether this model is supported. Refresh and try again.",
    ip_missing: "No LAN IP",
    ip_lan_placeholder: "Enter mower LAN IP",
    ip_duplicate: "This IP is already used by another mower.",
    ip_lan_required: "Enter the mower's LAN IP address.",
    probing_lan: "Checking…",
    local_network_unavailable:
      "The mower was discovered, but Home Assistant could not establish its local connection. Check that Home Assistant and the mower are on the same Wi-Fi/LAN subnet, and that AP isolation, VLAN, firewall, or TCP port 7681 rules are not blocking access.",
    switch_confirm: "Switch",
    switch_reconnect: "Reconnect",
    switch_cancel: "Cancel",
    enable_ha: "Enable Local Access",
    job_report: "Job report",
    job_reports: "Job reports",
    no_job_reports: "No job reports yet",
    open: "Open",
    close: "Close",
    online: "Online", offline: "Offline", local_unreachable: "LAN unreachable", lawn_map: "Lawn map",
    wifi: "Wi-Fi", firmware: "Firmware", controls: "Controls",
    mapping_wait: "Mapping in progress, please wait.",
    current_job: "Current job", covered: "Mowed", remaining: "Remaining", time_left: "Time left", energy_consumption: "Energy",
    schedule: "Schedule", next_mowing: "Next mowing", start_now: "Start now", no_schedule: "No scheduled jobs",
    health: "Device health", everything_good: "Everything good", attention: "Attention",
    connection: "Connection", stable: "Stable", unavailable: "Unavailable", self_check: "Self check", passed: "Passed", warning: "Warning",
    pause: "Pause", return_home: "Return Home", end_job: "End Job", resume: "Resume", start: "Start", cancel_return: "Cancel Return",
    view_all: "View all →", report_history: "History", view_more: "View more", loading_more: "Loading…", confirm_end: "End the current job?", confirm: "End job", cancel: "Cancel",
    wifi_details: "Wi-Fi details", cellular_details: "4G details", network_ip: "IP address", mac_address: "MAC address", signal_strength: "Signal strength", entity_status: "Entity status", last_updated: "Last updated",
    network_rssi: "RSSI", network_available: "Available", network_enabled: "4G switch", network_carrier: "Carrier", network_in_use: "In use", network_reported: "Reported", network_yes: "Yes", network_no: "No", network_on: "On", network_off: "Off",
    signal_excellent: "Excellent", signal_good: "Good", signal_fair: "Fair", signal_weak: "Weak", signal_poor: "Poor",
    connecting: "Connecting…", loading_status: "Loading mower status…",
    panel_loading: "Loading Mammotion panel…",
    panel_no_mower_title: "No Mammotion mower found",
    panel_no_local_mower_title: "No mower available in Local mode", empty_refresh: "Refresh", empty_refreshing: "Refreshing…",
    panel_no_local_mower_after_refresh: "Still no mower can connect locally. Check that Local Access is on.",
    panel_no_local_mower_hint: "Turn on Local Access for a mower on the account authorization page, then refresh. Or switch to Cloud mode in Settings.",
    panel_registry_error: "Could not load the device list. Refresh the page or restart Home Assistant.",
    reauth_title: "Sign-in expired",
    reauth_body: "If this was not you, review your account security.",
    reauth_button: "Sign in",
    reauth_loading: "Loading data…",
    reauth_popup_blocked: "Allow pop-ups, then try again.",
    panel_mower_offline_line: "LAN disconnected · retrying",
    local_link_ok: "LAN connected", local_link_connecting: "Connecting…",
    local_link_reconnecting: "Reconnecting…", local_link_off: "LAN unreachable", local_link_failed: "Connection failed",
    local_link_short: "LAN",
    cloud_link_ok: "Cloud connected", cloud_link_connecting: "Connecting…",
    cloud_link_off: "Cloud offline", cloud_link_short: "Cloud",
    completed: "Completed", interrupted: "Interrupted", user_ended: "Ended by user", area: "Area", duration: "Duration", completion: "Coverage",
    no_active_job: "No active job", job_unavailable: "Job information unavailable", ready_next: "Ready for the next job", map_removed: "No map on this mower",
    repeats: "Repeats", zones: "Work areas", speed: "Speed", cutting_height: "Cutting height", job_cutting_height: "Job cutting height", path_spacing: "Path spacing", enabled: "Enabled", disabled: "Disabled",
    zone: "Zone", zone_name: "Zone", safe_zone: "Safe zone", no_go: "No-go zone", road: "Path", wall: "Virtual wall",
    pattern: "Pattern", charge_area: "Waiting area", charger: "Charger", mower: "Mower",
    location_updated: "Location updated", focus_device: "Focus on mower", show_full_map: "Show full map",
    zoom_in: "Zoom in", zoom_out: "Zoom out",
    trail: "Mowed area", zone_selected: "Selected zone",
    legend_more: "+{count} more", legend_less: "Show less",
    work_area_legend: "Work areas",
    work_area_count: "{count} areas selected", work_area_none: "No areas selected", work_area_select_all: "Select all",
    events_and_errors: "Events and errors", events: "Events", errors: "Errors", no_events_or_errors: "No events or errors yet",
    unknown_error: "Unknown error", no_advice: "No suggested action", acknowledge: "Acknowledge",
    retry_after: "Retry in {seconds}s",
    device_unbound: "This mower is no longer linked to the account. Bind it again in the app before using it.",
    work_area_all: "All areas",
    work_area_selection_invalid: "Selected areas are no longer valid. Re-select after refreshing the map.",
  },
  zh: {
    no_actions_available: "暂无可用操作", location_unavailable: "位置信息不可用",
    waiting_mower_location: "正在等待设备位置", map_load_failed: "无法加载地图",
    manual_cutting_height: "请通过顶部旋钮调节刀盘高度。",
    select_device: "选择设备",
    switch_device: "切换设备",
    select_local_device: "选择本地割草机",
    scanning_devices: "正在扫描局域网内的割草机…",
    loading_device_list: "正在加载设备列表…",
    refresh_bound_devices: "刷新绑定设备",
    settings_title: "设置", settings_submit: "确定", settings_loading: "加载中…", settings_failed: "无法打开设置，请重试。",
    connection_settings: "连接设置", connection_mode_local: "本地模式", connection_mode_cloud: "云端模式",
    signed_out_title: "账号未授权", signed_out_body: "当前没有 Mammotion 账号连接到 Home Assistant。登录后即可查看设备和连接设置。",
    signed_out_badge: "未授权", signed_out_button: "连接 Mammotion 账号", reauth_badge: "登录失效",
    refreshing_devices: "正在查询绑定设备…",
    refresh_devices_failed: "绑定设备查询失败，请稍后再试。",
    refresh_devices_busy: "正在刷新设备状态，请稍候。",
    no_devices_found: "账号下暂无设备，请先在 Mammotion App 中绑定。",
    device_switch_ip_col: "IP",
    lan_reachable: "可达",
    lan_unreachable: "不可达",
    lan_unverified: "未校验",
    local_subnet_mismatch: "不同网段",
    local_lan_unreachable: "局域网不通",
    local_not_admitted: "连接被拒",
    local_access_disabled: "本地访问未开启", local_firmware_unsupported: "固件版本不支持本地访问",
    local_access_on: "本地访问已开启",
    local_access_on_cloud_hint: "云端模式下本地访问仍处于开启状态，请关闭以停止设备本地 WebSocket 服务。",
    model_supported: "支持",
    model_unsupported: "不支持",
    model_support_unknown: "未知",
    cloud_model_support_unknown: "暂时无法确认机型是否支持，请刷新后再试。",
    ip_missing: "未获取到局域网 IP",
    ip_lan_placeholder: "请输入设备局域网 IP",
    ip_duplicate: "该 IP 已被其他设备使用。",
    ip_lan_required: "请输入设备的局域网 IP。",
    probing_lan: "检测中…",
    local_network_unavailable:
      "已发现设备，但 Home Assistant 无法建立本地连接。请确认 HA 与设备在同一 Wi-Fi/LAN 子网，且 AP 隔离、VLAN、防火墙或 TCP 7681 未阻止访问。",
    switch_confirm: "切换",
    switch_reconnect: "重新连接",
    switch_cancel: "取消",
    enable_ha: "开启本地访问",
    job_report: "作业报告",
    job_reports: "作业报告",
    no_job_reports: "暂无作业报告",
    open: "打开",
    close: "关闭",
    online: "在线", offline: "离线", local_unreachable: "局域网不可达", lawn_map: "草坪地图",
    wifi: "Wi-Fi", firmware: "固件", controls: "控制",
    mapping_wait: "正在建图中，请耐心等待",
    current_job: "当前作业", covered: "已作业面积", remaining: "剩余作业面积", time_left: "剩余时间", energy_consumption: "作业能耗",
    schedule: "计划", next_mowing: "下次作业", start_now: "立即开始", no_schedule: "暂无计划任务",
    health: "设备健康", everything_good: "一切正常", attention: "需要注意",
    connection: "连接", stable: "在线", unavailable: "不可用", self_check: "设备自检", passed: "通过", warning: "警告",
    pause: "暂停", return_home: "返回充电桩", end_job: "结束作业", resume: "继续", start: "开始", cancel_return: "取消回充",
    view_all: "查看 →", report_history: "历史", view_more: "查看更多", loading_more: "加载中…", confirm_end: "确定结束当前作业吗？", confirm: "结束作业", cancel: "取消",
    wifi_details: "Wi-Fi 信息", cellular_details: "4G 信息", network_ip: "IP 地址", mac_address: "MAC 地址", signal_strength: "信号强度", entity_status: "实体状态", last_updated: "最后更新",
    network_rssi: "RSSI", network_available: "是否可用", network_enabled: "4G 开关", network_carrier: "运营商", network_in_use: "当前网络", network_reported: "上报时间", network_yes: "是", network_no: "否", network_on: "开", network_off: "关",
    signal_excellent: "极强", signal_good: "良好", signal_fair: "一般", signal_weak: "较弱", signal_poor: "很差",
    connecting: "连接中…", loading_status: "正在加载设备状态…",
    panel_loading: "正在加载 Mammotion 面板…",
    panel_no_mower_title: "未找到 Mammotion 设备",
    panel_no_local_mower_title: "本地模式下暂无可用割草机", empty_refresh: "刷新", empty_refreshing: "刷新中…",
    panel_no_local_mower_after_refresh: "仍没有可本地连接的割草机，请确认已开启本地访问。",
    panel_no_local_mower_hint: "在账号授权页为割草机开启本地访问后点刷新，或在设置中改用云端模式。",
    panel_registry_error: "无法加载设备列表，请刷新页面或重启 Home Assistant。",
    reauth_title: "登录失效",
    reauth_body: "如非本人操作，请留意账号安全。",
    reauth_button: "重新登录",
    reauth_loading: "数据加载中",
    reauth_popup_blocked: "请允许弹出窗口后再试。",
    panel_mower_offline_line: "本地未连接 · 自动重试中",
    local_link_ok: "本地已连接", local_link_connecting: "连接中…",
    local_link_reconnecting: "重连中…", local_link_off: "局域网不可达", local_link_failed: "连接失败",
    local_link_short: "局域网",
    cloud_link_ok: "云端已连接", cloud_link_connecting: "连接中…",
    cloud_link_off: "云端离线", cloud_link_short: "云端",
    completed: "已完成", interrupted: "作业中断", user_ended: "用户结束", area: "作业面积", duration: "作业耗时", completion: "完成度",
    no_active_job: "当前没有作业", job_unavailable: "作业信息不可用", ready_next: "已准备好下次作业", map_removed: "这台车当前没有地图",
    repeats: "重复日期", zones: "作业区域", speed: "速度", cutting_height: "割草高度", job_cutting_height: "作业割草高度", path_spacing: "路径间距", enabled: "已启用", disabled: "已停用",
    zone: "区域", zone_name: "区域", safe_zone: "安全区", no_go: "禁区", road: "通道", wall: "虚拟墙",
    pattern: "图案记录", charge_area: "待转区", charger: "充电桩", mower: "设备位置",
    location_updated: "位置更新于", focus_device: "聚焦设备", show_full_map: "地图全览",
    zoom_in: "放大", zoom_out: "缩小",
    trail: "已作业", zone_selected: "已选区域",
    legend_more: "+{count} 项", legend_less: "收起",
    work_area_legend: "作业区域",
    work_area_count: "已选 {count} 个区域", work_area_none: "未选择区域", work_area_select_all: "全选",
    events_and_errors: "事件与错误", events: "事件", errors: "错误", no_events_or_errors: "暂无事件或错误",
    unknown_error: "未知错误", no_advice: "暂无处理建议", acknowledge: "确认",
    retry_after: "等待 {seconds} 秒后重试",
    device_unbound: "设备已解绑，请在 App 中重新绑定后再操作。",
    work_area_all: "所有作业区域",
    work_area_selection_invalid: "原选择的区域已失效，请重新选择",
  },
  fr: {
    no_actions_available: "Aucune action disponible", location_unavailable: "Position indisponible",
    waiting_mower_location: "En attente de la position de la tondeuse", map_load_failed: "Impossible de charger la carte",
    switch_device: "Changer de tondeuse", select_local_device: "Choisir une tondeuse locale",
    scanning_devices: "Recherche des tondeuses sur le réseau local…", loading_device_list: "Chargement de la liste des tondeuses…",
    no_devices_found: "Aucune tondeuse sur ce compte. Associez d’abord un appareil dans l’application Mammotion.",
    device_switch_ip_col: "IP", lan_reachable: "Accessible", lan_unreachable: "Inaccessible", lan_unverified: "Non vérifié", local_subnet_mismatch: "Autre sous-réseau", local_lan_unreachable: "LAN injoignable", local_not_admitted: "Connexion refusée",
    local_access_disabled: "L’accès local est désactivé", local_firmware_unsupported: "Le firmware ne prend pas en charge l’accès local", local_access_on: "Accès local activé", local_access_on_cloud_hint: "L’accès local est activé en mode Cloud. Désactivez-le pour arrêter le service WebSocket local.", ip_missing: "Adresse IP locale absente",
    model_supported: "Pris en charge", model_unsupported: "Appareil non pris en charge",
    model_support_unknown: "Inconnu",
    cloud_model_support_unknown: "Impossible de confirmer si ce modèle est pris en charge. Actualisez et réessayez.",
    ip_lan_placeholder: "Saisissez l’adresse IP locale de la tondeuse", ip_duplicate: "Cette adresse IP est déjà utilisée par une autre tondeuse.",
    ip_lan_required: "Saisissez l’adresse IP locale de la tondeuse.", probing_lan: "Vérification…",
    local_network_unavailable: "La tondeuse a été détectée, mais Home Assistant ne peut pas établir de connexion locale. Vérifiez que les appareils sont sur le même réseau et que l’isolation AP, le VLAN, le pare-feu ou le port TCP 7681 ne bloquent pas la connexion.",
    switch_confirm: "Changer", switch_reconnect: "Reconnecter", switch_cancel: "Annuler", enable_ha: "Activer l'accès local",
    panel_loading: "Chargement du panneau Mammotion…", panel_no_mower_title: "Aucune tondeuse Mammotion trouvée",
    panel_no_local_mower_title: "Aucune tondeuse disponible en mode local", empty_refresh: "Actualiser", empty_refreshing: "Actualisation…",
    panel_no_local_mower_after_refresh: "Aucune tondeuse ne peut encore se connecter en local. Vérifiez que l’accès local est activé.",
    panel_no_local_mower_hint: "Activez l’accès local d’une tondeuse sur la page d’autorisation du compte, puis actualisez. Ou passez en mode Cloud dans les paramètres.",
    panel_registry_error: "Impossible de charger la liste des appareils. Actualisez la page ou redémarrez Home Assistant.",
    panel_mower_offline_line: "Réseau local déconnecté · nouvelle tentative en cours",
    local_link_ok: "Réseau local connecté", local_link_connecting: "Connexion…", local_link_reconnecting: "Reconnexion…", local_link_off: "Réseau local inaccessible", local_link_failed: "Échec de la connexion", local_link_short: "Local",
    cloud_link_ok: "Cloud connecté", cloud_link_connecting: "Connexion…", cloud_link_off: "Cloud hors ligne", cloud_link_short: "Cloud",
    manual_cutting_height: "Veuillez régler la hauteur de coupe avec la molette supérieure.",
    select_device: "Choisir une tondeuse",
    refresh_bound_devices: "Actualiser les tondeuses liées",
    settings_title: "Paramètres", settings_submit: "Valider", settings_loading: "Chargement…", settings_failed: "Impossible d’ouvrir les paramètres. Réessayez.",
    connection_settings: "Paramètres de connexion", connection_mode_local: "Mode local", connection_mode_cloud: "Mode Cloud",
    signed_out_title: "Compte non connecté", signed_out_body: "Aucun compte Mammotion n’est connecté à Home Assistant. Connectez-vous pour accéder à vos appareils et aux paramètres de connexion.",
    signed_out_badge: "Non authentifié", signed_out_button: "Connecter le compte Mammotion", reauth_badge: "Connexion expirée",
    refreshing_devices: "Vérification des tondeuses liées…",
    refresh_devices_failed: "Impossible d’actualiser la liste. Réessayez.",
    refresh_devices_busy: "Une actualisation est déjà en cours. Réessayez dans un instant.",
    job_report: "Rapport de tâche",
    job_reports: "Rapports de tâches",
    no_job_reports: "Aucun rapport de tâche",
    open: "Ouvrir",
    close: "Fermer",
    online: "En ligne", offline: "Hors ligne", local_unreachable: "Réseau local inaccessible", lawn_map: "Carte de la pelouse",
    wifi: "Wi-Fi", firmware: "Micrologiciel", controls: "Commandes",
    mapping_wait: "Cartographie en cours, veuillez patienter.",
    current_job: "Tâche actuelle", covered: "Couvert", remaining: "Restant", time_left: "Temps restant", energy_consumption: "Énergie",
    schedule: "Planning", next_mowing: "Prochaine tonte", start_now: "Démarrer", no_schedule: "Aucune tâche planifiée",
    health: "État de l’appareil", everything_good: "Tout va bien", attention: "Attention",
    connection: "Connexion", stable: "Stable", unavailable: "Indisponible", self_check: "Autocontrôle", passed: "Réussi", warning: "Avertissement",
    pause: "Pause", return_home: "Retour à la base", end_job: "Terminer", resume: "Reprendre", start: "Démarrer", cancel_return: "Annuler le retour",
    view_all: "Voir →", report_history: "Historique", view_more: "Voir plus", loading_more: "Chargement…", confirm_end: "Terminer la tâche actuelle ?", confirm: "Terminer", cancel: "Annuler",
    reauth_title: "Connexion expirée", reauth_body: "Si ce n’était pas vous, vérifiez la sécurité du compte.", reauth_button: "Se reconnecter", reauth_loading: "Chargement des données…", reauth_popup_blocked: "Autorisez les fenêtres contextuelles, puis réessayez.",
    wifi_details: "Détails Wi-Fi", cellular_details: "Détails 4G", network_ip: "Adresse IP", mac_address: "Adresse MAC", signal_strength: "Force du signal", entity_status: "État de l’entité", last_updated: "Dernière mise à jour",
    network_rssi: "RSSI", network_available: "Disponible", network_enabled: "Interrupteur 4G", network_carrier: "Opérateur", network_in_use: "Réseau utilisé", network_reported: "Signalé", network_yes: "Oui", network_no: "Non", network_on: "Activé", network_off: "Désactivé",
    signal_excellent: "Excellent", signal_good: "Bon", signal_fair: "Moyen", signal_weak: "Faible", signal_poor: "Très faible",
    connecting: "Connexion…", loading_status: "Chargement de l’état…",
    completed: "Terminée", interrupted: "Interrompue", user_ended: "Terminée par l’utilisateur", area: "Surface", duration: "Durée", completion: "Couverture",
    no_active_job: "Aucune tâche active", job_unavailable: "Informations indisponibles", ready_next: "Prêt pour la prochaine tâche", map_removed: "Aucune carte sur cette tondeuse",
    repeats: "Répétition", zones: "Zones de travail", speed: "Vitesse", cutting_height: "Hauteur de coupe", job_cutting_height: "Hauteur de coupe du travail", path_spacing: "Espacement", enabled: "Activé", disabled: "Désactivé",
    zone: "Zone", zone_name: "Zone", safe_zone: "Zone sûre", no_go: "Zone interdite", road: "Passage", wall: "Mur virtuel",
    pattern: "Motif", charge_area: "Zone d'attente", charger: "Station de charge", mower: "Tondeuse",
    location_updated: "Position mise à jour", focus_device: "Centrer sur la tondeuse", show_full_map: "Vue d'ensemble",
    zoom_in: "Zoom avant", zoom_out: "Zoom arrière",
    trail: "Zone tondue", zone_selected: "Zone sélectionnée",
    legend_more: "+{count} de plus", legend_less: "Réduire",
    work_area_legend: "Zones de travail",
    work_area_count: "{count} zones sélectionnées", work_area_none: "Aucune zone sélectionnée", work_area_select_all: "Tout sélectionner",
    events_and_errors: "Événements et erreurs", events: "Événements", errors: "Erreurs", no_events_or_errors: "Aucun événement ni erreur",
    unknown_error: "Erreur inconnue", no_advice: "Aucune action suggérée", acknowledge: "Confirmer",
    retry_after: "Réessayer dans {seconds} s",
    device_unbound: "Cette tondeuse n’est plus liée au compte. Associez-la à nouveau dans l’application avant de l’utiliser.",
    work_area_all: "Toutes les zones",
    work_area_selection_invalid: "La sélection n’est plus valide. Resélectionnez après actualisation de la carte.",
  },
  de: {
    no_actions_available: "Keine Aktionen verfügbar", location_unavailable: "Standort nicht verfügbar",
    waiting_mower_location: "Warte auf den Standort des Mähers", map_load_failed: "Karte konnte nicht geladen werden",
    switch_device: "Mäher wechseln", select_local_device: "Lokalen Mäher auswählen",
    scanning_devices: "Suche nach Mähern im lokalen Netzwerk…", loading_device_list: "Mäherliste wird geladen…",
    no_devices_found: "Keine Mäher in diesem Konto. Verbinden Sie zuerst ein Gerät in der Mammotion-App.",
    device_switch_ip_col: "IP", lan_reachable: "Erreichbar", lan_unreachable: "Nicht erreichbar", lan_unverified: "Nicht geprüft", local_subnet_mismatch: "Anderes Subnetz", local_lan_unreachable: "LAN nicht erreichbar", local_not_admitted: "Verbindung abgelehnt",
    local_access_disabled: "Lokaler Zugriff ist ausgeschaltet", local_firmware_unsupported: "Firmware unterstützt keinen lokalen Zugriff", local_access_on: "Lokaler Zugriff aktiv", local_access_on_cloud_hint: "Lokaler Zugriff ist im Cloud-Modus aktiviert. Deaktivieren Sie ihn, um den lokalen WebSocket-Dienst zu stoppen.", ip_missing: "Keine lokale IP-Adresse",
    model_supported: "Unterstützt", model_unsupported: "Nicht unterstütztes Gerät",
    model_support_unknown: "Unbekannt",
    cloud_model_support_unknown: "Es konnte nicht bestätigt werden, ob dieses Modell unterstützt wird. Aktualisieren Sie und versuchen Sie es erneut.",
    ip_lan_placeholder: "Lokale IP-Adresse des Mähers eingeben", ip_duplicate: "Diese IP-Adresse wird bereits von einem anderen Mäher verwendet.",
    ip_lan_required: "Geben Sie die lokale IP-Adresse des Mähers ein.", probing_lan: "Prüfung läuft…",
    local_network_unavailable: "Der Mäher wurde gefunden, aber Home Assistant kann keine lokale Verbindung herstellen. Prüfen Sie das Netzwerk sowie AP-Isolation, VLAN, Firewall und TCP-Port 7681.",
    switch_confirm: "Wechseln", switch_reconnect: "Neu verbinden", switch_cancel: "Abbrechen", enable_ha: "Lokalen Zugriff aktivieren",
    panel_loading: "Mammotion-Ansicht wird geladen…", panel_no_mower_title: "Kein Mammotion-Mäher gefunden",
    panel_no_local_mower_title: "Kein Mäher im lokalen Modus verfügbar", empty_refresh: "Aktualisieren", empty_refreshing: "Wird aktualisiert…",
    panel_no_local_mower_after_refresh: "Noch kann sich kein Mäher lokal verbinden. Prüfen Sie, ob der lokale Zugriff aktiviert ist.",
    panel_no_local_mower_hint: "Aktivieren Sie auf der Autorisierungsseite des Kontos den lokalen Zugriff für einen Mäher und aktualisieren Sie. Oder wechseln Sie in den Einstellungen in den Cloud-Modus.",
    panel_registry_error: "Geräteliste konnte nicht geladen werden. Laden Sie die Seite neu oder starten Sie Home Assistant neu.",
    panel_mower_offline_line: "Lokales Netzwerk getrennt · erneuter Versuch läuft",
    local_link_ok: "Lokal verbunden", local_link_connecting: "Verbindung wird hergestellt…", local_link_reconnecting: "Erneute Verbindung…", local_link_off: "Lokales Netzwerk nicht erreichbar", local_link_failed: "Verbindung fehlgeschlagen", local_link_short: "Lokal",
    cloud_link_ok: "Cloud verbunden", cloud_link_connecting: "Verbindung wird hergestellt…", cloud_link_off: "Cloud offline", cloud_link_short: "Cloud",
    manual_cutting_height: "Bitte stellen Sie die Schnitthöhe mit dem Drehknopf oben ein.",
    select_device: "Mäher auswählen",
    refresh_bound_devices: "Gebundene Mäher aktualisieren",
    settings_title: "Einstellungen", settings_submit: "Bestätigen", settings_loading: "Wird geladen…", settings_failed: "Einstellungen konnten nicht geöffnet werden. Bitte erneut versuchen.",
    connection_settings: "Verbindungseinstellungen", connection_mode_local: "Lokaler Modus", connection_mode_cloud: "Cloud-Modus",
    signed_out_title: "Konto nicht verbunden", signed_out_body: "Derzeit ist kein Mammotion-Konto mit Home Assistant verbunden. Melden Sie sich an, um auf Ihre Geräte und Verbindungseinstellungen zuzugreifen.",
    signed_out_badge: "Nicht authentifiziert", signed_out_button: "Mammotion-Konto verbinden", reauth_badge: "Anmeldung abgelaufen",
    refreshing_devices: "Gebundene Mäher werden abgefragt…",
    refresh_devices_failed: "Liste konnte nicht aktualisiert werden. Bitte erneut versuchen.",
    refresh_devices_busy: "Eine Aktualisierung läuft bereits. Bitte gleich erneut versuchen.",
    job_report: "Auftragsbericht",
    job_reports: "Auftragsberichte",
    no_job_reports: "Noch keine Auftragsberichte",
    open: "Öffnen",
    close: "Schließen",
    online: "Online", offline: "Offline", local_unreachable: "Lokales Netzwerk nicht erreichbar", lawn_map: "Rasenkarte",
    wifi: "WLAN", firmware: "Firmware", controls: "Steuerung",
    mapping_wait: "Kartierung läuft, bitte warten.",
    current_job: "Aktueller Auftrag", covered: "Bearbeitet", remaining: "Verbleibend", time_left: "Restzeit", energy_consumption: "Energie",
    schedule: "Zeitplan", next_mowing: "Nächster Mähvorgang", start_now: "Jetzt starten", no_schedule: "Keine geplanten Aufgaben",
    health: "Gerätezustand", everything_good: "Alles in Ordnung", attention: "Achtung",
    connection: "Verbindung", stable: "Stabil", unavailable: "Nicht verfügbar", self_check: "Selbstprüfung", passed: "Bestanden", warning: "Warnung",
    pause: "Pause", return_home: "Zur Ladestation", end_job: "Auftrag beenden", resume: "Fortsetzen", start: "Start", cancel_return: "Rückkehr abbrechen",
    view_all: "Anzeigen →", report_history: "Verlauf", view_more: "Mehr anzeigen", loading_more: "Wird geladen…", confirm_end: "Aktuellen Auftrag beenden?", confirm: "Beenden", cancel: "Abbrechen",
    reauth_title: "Anmeldung abgelaufen", reauth_body: "Falls Sie das nicht waren, prüfen Sie die Kontosicherheit.", reauth_button: "Anmelden", reauth_loading: "Daten werden geladen…", reauth_popup_blocked: "Pop-ups zulassen und erneut versuchen.",
    wifi_details: "WLAN-Details", cellular_details: "4G-Details", network_ip: "IP-Adresse", mac_address: "MAC-Adresse", signal_strength: "Signalstärke", entity_status: "Entitätsstatus", last_updated: "Zuletzt aktualisiert",
    network_rssi: "RSSI", network_available: "Verfügbar", network_enabled: "4G-Schalter", network_carrier: "Netzbetreiber", network_in_use: "Aktives Netz", network_reported: "Gemeldet", network_yes: "Ja", network_no: "Nein", network_on: "Ein", network_off: "Aus",
    signal_excellent: "Ausgezeichnet", signal_good: "Gut", signal_fair: "Mäßig", signal_weak: "Schwach", signal_poor: "Sehr schwach",
    connecting: "Verbindung wird hergestellt…", loading_status: "Gerätestatus wird geladen…",
    completed: "Abgeschlossen", interrupted: "Unterbrochen", user_ended: "Vom Benutzer beendet", area: "Fläche", duration: "Dauer", completion: "Fortschritt",
    no_active_job: "Kein aktiver Auftrag", job_unavailable: "Auftragsinformationen nicht verfügbar", ready_next: "Bereit für den nächsten Auftrag", map_removed: "Kein Kartenmaterial auf diesem Mäher",
    repeats: "Wiederholung", zones: "Arbeitsbereiche", speed: "Geschwindigkeit", cutting_height: "Schnitthöhe", job_cutting_height: "Schnitthöhe des Auftrags", path_spacing: "Spurabstand", enabled: "Aktiviert", disabled: "Deaktiviert",
    zone: "Zone", zone_name: "Bereich", safe_zone: "Sicherheitszone", no_go: "Sperrzone", road: "Verbindungsweg", wall: "Virtuelle Wand",
    pattern: "Muster", charge_area: "Wartebereich", charger: "Ladestation", mower: "Mäher",
    location_updated: "Position aktualisiert", focus_device: "Auf Mäher fokussieren", show_full_map: "Gesamte Karte",
    zoom_in: "Vergrößern", zoom_out: "Verkleinern",
    trail: "Gemäht", zone_selected: "Ausgewählte Zone",
    legend_more: "+{count} weitere", legend_less: "Weniger",
    work_area_legend: "Arbeitsbereiche",
    work_area_count: "{count} Bereiche ausgewählt", work_area_none: "Keine Bereiche ausgewählt", work_area_select_all: "Alle auswählen",
    events_and_errors: "Ereignisse und Fehler", events: "Ereignisse", errors: "Fehler", no_events_or_errors: "Noch keine Ereignisse oder Fehler",
    unknown_error: "Unbekannter Fehler", no_advice: "Keine Handlungsempfehlung", acknowledge: "Bestätigen",
    retry_after: "In {seconds} s erneut versuchen",
    device_unbound: "Dieser Mäher ist nicht mehr mit dem Konto verbunden. Binden Sie ihn in der App erneut, bevor Sie ihn verwenden.",
    work_area_all: "Alle Bereiche",
    work_area_selection_invalid: "Die Auswahl ist ungültig. Bitte nach Kartenaktualisierung erneut wählen.",
  },
};

const MAP_CHARGER_ICON_URL = "/mammotion-static/icons/charge_station.png";
const MAP_CHARGER_ICON_PX = 20;
const ERROR_BANNER_AUTO_DISMISS_MS = 30 * 1000;
// Figma channel node 23973:514675 — 16.8px pill, #BABABA at 50% + 1.2 white border + 7.29 white dashed line
const MAP_ROAD_OUTLINE_PX = 16.83;
const MAP_ROAD_FILL_PX = 14.4;
const MAP_ROAD_DASH_PX = 1.21;
const MAP_ROAD_DASH_ARRAY_PX = [7.29, 7.29];

// Map markers are inline vector art on an 88x88 grid instead of 88px PNGs. The old bitmaps
// were scaled through a nested <svg><image> and looked soft on high-DPI desktop screens;
// vector paths stay sharp at any device pixel ratio and map zoom. The red arrow points up
// (north) to match the mowerRotation heading convention. Every entry is the full markup
// placed inside the nested <svg viewBox="0 0 88 88">, so no CSS filter is needed on it.
const MAP_MOWER_HEADING_ARROW = '<path d="M44 1 L54 14 L44 10.5 L34 14 Z" fill="#FF3B30"/>';
const MAP_MOWER_LUBA_WHEELS =
  '<rect x="24.35" y="26.3" width="8.5" height="5.6" rx="2.2" transform="rotate(-24 28.6 29.1)" fill="#323232"/>' +
  '<rect x="55.15" y="26.3" width="8.5" height="5.6" rx="2.2" transform="rotate(24 59.4 29.1)" fill="#323232"/>' +
  '<rect x="24.15" y="57.2" width="8.5" height="5.6" rx="2.2" transform="rotate(24 28.4 60)" fill="#323232"/>' +
  '<rect x="55.35" y="57.2" width="8.5" height="5.6" rx="2.2" transform="rotate(-24 59.6 60)" fill="#323232"/>';
const MAP_MOWER_LUBA_BODY =
  '<path d="M44 21 C48.5 21 50 25 52 30 C54 34 63 34.5 63 42 L63 49 C63 56 54 56.5 52 60.5 C50 64.5 48.5 67 44 67 C39.5 67 38 64.5 36 60.5 C34 56.5 25 56 25 49 L25 42 C25 34.5 34 34 36 30 C38 25 39.5 21 44 21 Z" fill="#FFFFFF" stroke="#B8C3BD" stroke-width="1.4" stroke-linejoin="round"/>';
const MAP_MOWER_LUBA_DOT = '<ellipse cx="44" cy="54.5" rx="4.2" ry="3.6" fill="#FF3B30"/>';
const MAP_MOWER_YUKA_BODY =
  '<path d="M44 21 C52 21 58 24.5 61 30 C63 34 63.5 38 63 42 C62.5 47 58 50 54.5 52 C52.5 53.5 52 54.5 52 57 L52 63 C52 66 49 67 44 67 C39 67 36 66 36 63 L36 57 C36 54.5 35.5 53.5 33.5 52 C30 50 25.5 47 25 42 C24.5 38 25 34 27 30 C30 24.5 36 21 44 21 Z" fill="#FFFFFF" stroke="#B8C3BD" stroke-width="1.4" stroke-linejoin="round"/>';
const MAP_MOWER_YUKA_MINI_BODY =
  '<path d="M44 20 C52 20 58 23 61 29 C63 33 63.5 37 62.5 41 C62 45 57 47 54.5 49 C52.5 50.5 52 52 52 55 L51.5 62 C51.5 65.5 48 67 44 67 C40 67 36.5 65.5 36.5 62 L36 55 C36 52 35.5 50.5 33.5 49 C31 47 26 45 25.5 41 C24.5 37 25 33 27 29 C30 23 36 20 44 20 Z" fill="#999999" stroke="#6F6F6F" stroke-width="1.2" stroke-linejoin="round"/>';
const MAP_MOWER_MARKERS = {
  yuka_mini:
    MAP_MOWER_HEADING_ARROW +
    '<rect x="25" y="52" width="6.5" height="13" rx="3" fill="#323232"/>' +
    '<rect x="55.5" y="52" width="6.5" height="13" rx="3" fill="#323232"/>' +
    MAP_MOWER_YUKA_MINI_BODY +
    '<rect x="39" y="27.5" width="10" height="29" rx="4" fill="#323232"/>' +
    '<rect x="30.2" y="31.5" width="3.4" height="11" rx="1.7" fill="#00EF6F" transform="rotate(-6 31.9 37)"/>' +
    '<rect x="54.4" y="31.5" width="3.4" height="11" rx="1.7" fill="#00EF6F" transform="rotate(6 56.1 37)"/>' +
    '<ellipse cx="44" cy="45.5" rx="3.8" ry="3.5" fill="#FF3B30"/>',
  yuka:
    MAP_MOWER_HEADING_ARROW +
    '<rect x="26" y="52" width="6.5" height="13" rx="3" fill="#323232"/>' +
    '<rect x="55.5" y="52" width="6.5" height="13" rx="3" fill="#323232"/>' +
    MAP_MOWER_YUKA_BODY +
    '<rect x="40" y="27.5" width="9" height="29" rx="4" fill="#323232"/>' +
    '<rect x="30.4" y="33.5" width="1.8" height="6.2" rx="0.9" fill="#323232"/>' +
    '<rect x="55.8" y="33.5" width="1.8" height="6.2" rx="0.9" fill="#323232"/>' +
    '<circle cx="44" cy="45.5" r="3.3" fill="#FF3B30"/>' +
    '<rect x="41" y="55.5" width="6" height="1.4" rx="0.7" fill="#B3B2B3"/>',
  luba2:
    MAP_MOWER_HEADING_ARROW +
    MAP_MOWER_LUBA_WHEELS +
    MAP_MOWER_LUBA_BODY +
    '<rect x="39" y="34" width="10" height="4" rx="2" fill="#ADADAD"/>' +
    MAP_MOWER_LUBA_DOT,
  luba1: MAP_MOWER_HEADING_ARROW + MAP_MOWER_LUBA_WHEELS + MAP_MOWER_LUBA_BODY + MAP_MOWER_LUBA_DOT,
  default: MAP_MOWER_HEADING_ARROW + MAP_MOWER_LUBA_WHEELS + MAP_MOWER_LUBA_BODY,
};
const MAP_MOWER_VARIANT_RULES = [
  // YUKA mini 2 (model code nm232, reported as e.g. "YUKA mini 2 1000H") has a white
  // body, so it must be checked before the first-generation YUKA mini grey rule.
  { match: /(yuka[\s_-]*mini[\s_-]*2|nm232)/i, variant: "yuka" },
  { match: /yuka[\s_-]*mini/i, variant: "yuka_mini" },
  { match: /yuka/i, variant: "yuka" },
  { match: /luba[\s_-]*2/i, variant: "luba2" },
  { match: /luba/i, variant: "luba1" },
];
const MAP_MOWER_DEFAULT_VARIANT = "default";

function mapMowerVariant(group) {
  const text = `${group?.model || ""} ${group?.name || ""}`;
  const rule = MAP_MOWER_VARIANT_RULES.find((item) => item.match.test(text));
  return (rule || {}).variant || MAP_MOWER_DEFAULT_VARIANT;
}

function mapMowerMarkerMarkup(group) {
  return MAP_MOWER_MARKERS[mapMowerVariant(group)] || MAP_MOWER_MARKERS[MAP_MOWER_DEFAULT_VARIANT];
}

// The legend swatch keeps its CSS background slot, so it takes the same vector as a data URL.
// encodeURIComponent leaves apostrophes untouched; escape them so url('...') stays intact.
function mapMowerMarkerDataUrl(group) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 88 88">${mapMowerMarkerMarkup(group)}</svg>`;
  return `data:image/svg+xml,${encodeURIComponent(svg).replace(/'/g, "%27")}`;
}

// Align with backend lawn_mower_activity._MOWING_STATUSES: only these states count as actively mowing.
// Transit paths such as return-to-dock, transfer, and pause are not recorded or trail-colored.
const MOWING_STATUS_KEYS = new Set(["mowing", "working"]);
// Do not record or draw the trail yet. Mow areas use a light-green fill; the travel ribbon no longer marks completed work.
const MAP_TRAIL_ENABLED = false;

// How many legend entries stay visible before the rest go behind the toggle. Keep in sync
// with the `nth-of-type(n + 5)` cutoff in the .map-legend rule.
const MAP_LEGEND_VISIBLE = 4;

// Align with backend coordinate normalization: only 0.1mm fixed-point values
// (absolute value >= 1000) are divided by 10000. The old logic used 50m as the threshold, so real
// meter coordinates on a lawn larger than 50m were divided a second time and the trail and mower icon jumped to the origin.
function normalizeMapLocalCoord(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return n;
  if (Math.abs(n) >= 1000) return n / 10000;
  return n;
}

// Design spec "map element / charger area" is 44×50 and "map element / mower" is 44×44. The gray block is only slightly wider than the mower and scales with the icon in screen pixels.
const MAP_MOWER_ICON_PX = 36;
const CHARGE_AREA_DESIGN = { vehicle: 44, width: 44, length: 50, radius: 4, stroke: 1 };

function chargeAreaMetrics(unitsPerPixel) {
  const scale = MAP_MOWER_ICON_PX / CHARGE_AREA_DESIGN.vehicle;
  const px = Number(unitsPerPixel) || 1;
  return {
    length: CHARGE_AREA_DESIGN.length * scale * px,
    width: CHARGE_AREA_DESIGN.width * scale * px,
    radius: CHARGE_AREA_DESIGN.radius * scale * px,
    stroke: CHARGE_AREA_DESIGN.stroke * scale * px,
  };
}

function chargeAreaBounds(points) {
  const ring = [];
  for (const point of points || []) {
    const x = Number(point[0]);
    const y = Number(point[1]);
    if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
    const prev = ring[ring.length - 1];
    if (prev && Math.hypot(prev[0] - x, prev[1] - y) < 0.02) continue;
    ring.push([x, y]);
  }
  if (ring.length > 2 && Math.hypot(ring[0][0] - ring[ring.length - 1][0], ring[0][1] - ring[ring.length - 1][1]) < 0.02) {
    ring.pop();
  }
  if (ring.length < 4) return null;
  const [p0, p1, p2] = ring;
  const edgeX = p1[0] - p0[0];
  const edgeY = p1[1] - p0[1];
  const length = Math.hypot(edgeX, edgeY);
  if (length < 0.05) return null;
  const angle = Math.atan2(-edgeY, edgeX);
  const dx = p2[0] - p0[0];
  const dy = -(p2[1] - p0[1]);
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  const localY = -dx * sin + dy * cos;
  const height = Math.abs(localY);
  if (height < 0.05) return null;
  const shortSide = Math.min(length, height);
  const radius = shortSide * (CHARGE_AREA_DESIGN.radius / CHARGE_AREA_DESIGN.width);
  const stroke = shortSide * (CHARGE_AREA_DESIGN.stroke / CHARGE_AREA_DESIGN.width);
  return {
    x: p0[0],
    y: -p0[1],
    angle: angle * 180 / Math.PI,
    length,
    rectY: localY < 0 ? localY : 0,
    height,
    rx: radius,
    ry: radius,
    stroke,
  };
}

function pointInPolygon(x, y, polygon) {
  const pts = polygon || [];
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = Number(pts[i][0]);
    const yi = Number(pts[i][1]);
    const xj = Number(pts[j][0]);
    const yj = Number(pts[j][1]);
    if (!Number.isFinite(xi) || !Number.isFinite(yi) || !Number.isFinite(xj) || !Number.isFinite(yj)) continue;
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function zoneSelectionKey(zone) {
  if (!zone) return "";
  const value = zone.hash_visual ?? zone.hash;
  return value == null ? "" : String(value);
}

function resolveJobZoneHashKeys(rawHashes, zones) {
  const list = Array.isArray(zones) ? zones : [];
  return (rawHashes || []).map((raw) => {
    const text = String(raw);
    if (
      list.some(
        (zone) =>
          zoneSelectionKey(zone) === text || String(zone.hash ?? "") === text
      )
    ) {
      return text;
    }
    const match = list.find(
      (zone) =>
        String(zone.zone_id ?? "") === text || String(zone.id ?? "") === text
    );
    if (match) return zoneSelectionKey(match) || String(match.hash ?? text);
    return text;
  }).filter((item) => item && item !== "0");
}

function trailTargetZones(zones, selectedHashes, selectedAreas) {
  const list = Array.isArray(zones) ? zones : [];
  const hashes = new Set((selectedHashes || []).map(String).filter((value) => value.length));
  const areaIds = new Set();
  for (const item of selectedAreas || []) {
    const match = /^zone:(.+)$/.exec(String(item));
    if (match) areaIds.add(match[1]);
  }
  if (!hashes.size && !areaIds.size) return list;
  return list.filter((zone) => {
    const visual = zoneSelectionKey(zone);
    if (visual && hashes.has(visual)) return true;
    if (zone.hash != null && hashes.has(String(zone.hash))) return true;
    if (hashes.has(String(zone.zone_id ?? ""))) return true;
    if (hashes.has(String(zone.id ?? ""))) return true;
    if (areaIds.has(String(zone.zone_id ?? ""))) return true;
    if (areaIds.has(String(zone.id ?? ""))) return true;
    return false;
  });
}

function shouldPaintTrailAt(x, y, zones, selectedHashes, extras) {
  if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
  const excluded = [...(extras?.noGoZones || []), ...(extras?.safeZones || [])];
  if (excluded.some((zone) => Array.isArray(zone.points) && zone.points.length >= 3 && pointInPolygon(x, y, zone.points))) {
    return false;
  }
  const selectedAreas = extras?.selectedAreas;
  const currentZoneHash = extras?.currentZoneHash == null || extras.currentZoneHash === ""
    ? ""
    : String(extras.currentZoneHash);
  const targets = trailTargetZones(zones, selectedHashes, selectedAreas);
  const hashes = new Set((selectedHashes || []).map(String).filter((value) => value.length));
  if (currentZoneHash && currentZoneHash !== "0") {
    if (hashes.has(currentZoneHash)) return true;
    if (targets.some((zone) => (
      zoneSelectionKey(zone) === currentZoneHash || String(zone.hash ?? "") === currentZoneHash
    ))) {
      return true;
    }
  }
  return targets.some(
    (zone) => Array.isArray(zone.points) && zone.points.length >= 3 && pointInPolygon(x, y, zone.points)
  );
}

function isCustomZoneName(name) {
  const text = String(name || "").trim();
  return Boolean(text) && !/^element_\d+$/.test(text) && !/^(?:area|zone|区域)\s*\d+$/i.test(text);
}

function zoneDisplayName(zone, index, zoneWord, zones = []) {
  const rawName = String(zone?.name || "").trim();
  if (isCustomZoneName(rawName)) return rawName;
  if (zones.some((item) => isCustomZoneName(item?.name))) {
    const unnamed = zones.filter((item) => !isCustomZoneName(item?.name));
    unnamed.sort((a, b) => String(a.zone_id ?? a.id ?? "").localeCompare(String(b.zone_id ?? b.id ?? ""), undefined, { numeric: true }));
    const ordinal = unnamed.indexOf(zone);
    if (ordinal >= 0) return `${zoneWord} ${ordinal + 1}`;
  }
  const generic = /^(?:area|zone|区域)\s*([0-9]+)$/i.exec(rawName);
  if (generic) return `${zoneWord} ${generic[1]}`;
  const zoneId = zone?.zone_id ?? zone?.id ?? Number(index) + 1;
  return `${zoneWord} ${zoneId}`;
}

function shouldShowJobTrail(statusKey) {
  return ["mowing", "working", "taskpaused", "returning", "return"].includes(
    String(statusKey || "").toLowerCase()
  );
}

// A unitless CSS stroke-width is in pixels. The ribbon must be written in meters as an SVG attribute,
// otherwise 0.42 is only a hairline and 90% progress is still barely visible as completed area on the map.
// 25cm matches the coverage of channelWidth=25 in real-device job reports; use this default when other values are unreliable.
function trailSwathWidthMeters(pathSpacingCm) {
  const cm = Number(pathSpacingCm);
  if (Number.isFinite(cm) && cm >= 15 && cm <= 40) return Math.round(cm) / 100;
  return 0.25;
}

function flushMapTrailsToStorage() {
  const trails = window.__mammotion_trails;
  if (!trails) return;
  for (const trail of Object.values(trails)) {
    if (!trail || trail.schema !== "v4" || !trail.key || !Array.isArray(trail.segments) || !trail.segments.length) continue;
    try {
      localStorage.setItem(`mammotion_trail_v4_${trail.key}`, JSON.stringify({
        updatedAt: Date.now(),
        segments: trail.segments,
      }));
    } catch (_) { /* quota exceeded or private mode */ }
  }
}

function ensureMapTrailFlush() {
  if (window.__mammotion_trail_flush) return;
  window.__mammotion_trail_flush = true;
  // Write at most once every 10 seconds in normal use. A refresh drops the tail still held in memory, so write once more before leaving the page.
  window.addEventListener("pagehide", flushMapTrailsToStorage);
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") flushMapTrailsToStorage();
  });
}

function shouldResetTrailForNewJob(prevRemain, nextRemain, prevProgress, nextProgress) {
  const remainReset = Number.isFinite(prevRemain) && Number.isFinite(nextRemain) && nextRemain > prevRemain + 1;
  const progressReset = Number.isFinite(prevProgress) && Number.isFinite(nextProgress) && prevProgress >= 5 && nextProgress < 1;
  return remainReset || progressReset;
}

// Security: device_icon comes from the cloud device detail. An absolute URL is only drawn when
// it points at Mammotion's own hosts (product images are on mdn.mammotion.com); anything else
// falls back to the bundled model image, so a tampered value cannot load a third-party URL in
// every viewer's browser. "//host" (protocol-relative) is not a local path.
const isMammotionImageHost = (hostname) => {
  const host = String(hostname || "").toLowerCase();
  return host === "mammotion.com" || host.endsWith(".mammotion.com");
};

const resolveDeviceIconUrl = (icon) => {
  const text = String(icon || "").trim();
  if (!text) return null;
  if (text.startsWith("http://") || text.startsWith("https://")) {
    try {
      return isMammotionImageHost(new URL(text).hostname) ? text : null;
    } catch (error) {
      return null;
    }
  }
  if (text.startsWith("//")) return null;
  if (text.startsWith("/")) {
    return text;
  }
  return `/mammotion-static/icons/${text.replace(/^\/+/, "")}`;
};

const reportLanguage = (hass) =>
  String(
    hass?.locale?.language ||
      hass?.config?.language ||
      navigator.language ||
      "en"
  )
    .toLowerCase()
    .replaceAll("_", "-")
    .split("-")[0];

const KEYS = {
  immediate_work_area: "immediate_work_area",
  immediate_knife_height: "immediate_knife_height",
  status: "status",
  device_status: "status",
  main_status: "status",
  online_status: "online",
  online: "online",
  // Must be longer than bare "online" so the *_last_online sensor does not steal the online slot.
  last_online: "last_online",
  local_connection_status: "local_connection_status",

  device_nickname: "device_nickname",
  model: "model",
  version: "version",
  battery_level: "battery_level",

  wifi_signal_grid: "wifi_signal_grid",
  network_wifi_signal: "wifi_signal_grid",
  four_g_signal_grid: "four_g_signal_grid",
  network_4g_signal: "four_g_signal_grid",
  "4g_signal_grid": "four_g_signal_grid",
  // Must be longer than bare "status" so wifi enable does not steal the status slot.
  network_wifi_status: "wifi_enable",
  wifi_status: "wifi_enable",
  wifi_enable: "wifi_enable",

  selfcheck_status: "self_check_status",
  self_check_status: "self_check_status",

  work_area: "work_area",
  job_area: "work_area",
  work_progress: "work_progress",
  job_progress: "work_progress",
  progress: "work_progress",

  job_remaining_area: "remain_area",
  remain_area: "remain_area",
  remaining_area: "remain_area",

  remaining_time: "left_time",
  job_remaining_time: "left_time",
  left_time: "left_time",
  time_left: "left_time",

  elapsed_time: "elapsed_time",
  job_elapsed_time: "elapsed_time",

  device_tracker: "location",
  location: "location",
  error_code: "error_code",

  lawn_mower: "lawn_mower",

  start_planned_mowing: "start_planned_mowing",
  cancel_return_to_dock: "cancel_return_to_dock",
  end_current_job: "end_current_job",

  select_task: "schedule",
  oauth_task_select: "schedule",

  end_job: "end_current_job",
  firmware_version: "version",

  task_report: "task_report",
  job_report: "task_report",
};

const CLOUD_STATUS_LABELS = {
  en: {
    online: "Online", offline: "Offline", unknown: "Unknown",
    mowing: "Mowing", working: "Working", taskpaused: "Task paused", paused: "Paused",
    standby: "Standby", returning: "Returning", charging: "Charging", idle: "Idle", docked: "Docked",
  },
  zh: {
    online: "在线", offline: "离线", unknown: "未知",
    mowing: "割草中", working: "作业中", taskpaused: "任务暂停", paused: "已暂停",
    standby: "待机", returning: "回充中", charging: "充电中", idle: "空闲", docked: "在桩",
  },
  fr: {
    online: "En ligne", offline: "Hors ligne", unknown: "Inconnu",
    mowing: "Tonte", working: "Tonte", taskpaused: "En pause", paused: "En pause",
    standby: "Prêt", returning: "Retour à la base", charging: "En charge", idle: "Prêt", docked: "Stationné",
  },
  de: {
    online: "Online", offline: "Offline", unknown: "Unbekannt",
    mowing: "Mähen", working: "Mähen", taskpaused: "Pausiert", paused: "Pausiert",
    standby: "Bereit", returning: "Zur Ladestation", charging: "Wird geladen", idle: "Bereit", docked: "An der Ladestation",
  },
};

const ALIASES = {
  status: ["status"],
  online: ["online"],
  version: ["version", "firmware_version"],
  wifi: ["wifi_signal_grid"],
  four_g: ["four_g_signal_grid"],
  battery_level: ["battery_level"],
  device_nickname: ["device_nickname"],
  work_progress: ["work_progress"],
  work_area: ["work_area"],
  remain_area: ["remain_area"],
  left_time: ["left_time"],
  elapsed_time: ["elapsed_time"],
  self_check_status: ["self_check_status"],
  location: ["location"],
  error_code: ["error_code"],
  schedule: ["schedule"],
  local_connection_status: ["local_connection_status"],
};

const ACTIVE = new Set([
  "mowing",
  "working",
  "taskpaused",
  "returning",
  "return",
]);

// A local link that has been waiting this long is not "still connecting": the mower is off,
// asleep, or off Wi-Fi. Local mode shows "LAN unreachable" after this, never "offline".
const LOCAL_LINK_WAITING_OFFLINE_SECONDS = 5 * 60;


const SELF_CHECK_DESCRIPTIONS = {
  zh: {
    11: "已触发紧急停车状态", 12: "STOP按键被压住", 13: "安全钥匙未插入", 14: "底盘悬空",
    15: "Robot倾斜", 16: "Robot侧翻", 17: "防护支架未安装", 20: "雨天时作业",
    21: "Robot低电量", 23: "当前处于不可作业时间", 24: "RTK基站有偏移", 25: "Robot 在区域外",
    26: "Robot 车轮电机异常", 27: "割草电机异常", 29: "充电桩有偏移", 30: "无地图",
    31: "动物保护禁止作业", 34: "雨天保护模式下有雨禁止作业", 35: "电池仓盖未关紧",
    40: "基站断联", 41: "Robot卫星信号弱", 42: "RTK 数据超时/定位系统失效", 43: "iNavi 未就绪",
    44: "儿童保护", 45: "行人保护",
  },
  en: {
    11: "Emergency stop status activated", 12: "STOP button pressed", 13: "Security key not inserted", 14: "Chassis lifted",
    15: "Robot tilted", 16: "Robot tipped over", 17: "Side bumper: Not installed", 20: "Mowing in rain",
    21: "Robot low battery", 23: "It is currently in non-working hours", 24: "The RTK reference station has been moved", 25: "Robot is outside task area",
    26: "Wheel hub motor error", 27: "Blade motor fault", 29: "The charging station has been moved", 30: "No map",
    31: "Animal protection", 34: "Rain Protection active", 35: "Battery cover open",
    40: "Base disconnected", 41: "Robot satellite signal is weak", 42: "RTK timeout / positioning failed",
    43: "iNavi not ready", 44: "Child protection", 45: "Pedestrian protection",
  },
  fr: {
    11: "Statut d’arrêt d’urgence activé", 12: "Bouton STOP enfoncé", 13: "Clé de sécurité non insérée", 14: "Châssis suspendu",
    15: "Robot incliné", 16: "Robot renversé", 17: "Pare-chocs latéral : non installé", 20: "Tonte sous la pluie",
    21: "Batterie faible du robot", 23: "Il est actuellement dans une période sans tonte", 24: "La station de référence RTK a été déplacée", 25: "Le robot est en dehors de la zone de tonte",
    26: "Erreur du moteur du moyeu de roue", 27: "Défaut moteur de coupe", 29: "La station de charge a été déplacée", 30: "Aucune carte",
    31: "Protection animaux", 34: "Protection pluie", 35: "Couvercle batterie ouvert",
    40: "Base déconnectée", 41: "Le signal satellite du robot est faible", 42: "Positionnement en panne",
    43: "iNavi non prêt", 44: "Protection enfants", 45: "Protection piétons",
  },
  de: {
    11: "Not-Aus-Status aktiviert", 12: "STOP-Taste gedrückt", 13: "Sicherheitsschlüssel nicht eingesteckt", 14: "Chassis angehoben",
    15: "Roboter gekippt", 16: "Roboter umgekippt", 17: "Seitenstoßfänger: Nicht installiert", 20: "Mähen bei Regen",
    21: "Roboterakku schwach", 23: "Der Roboter befindet sich derzeit in der arbeitsfreien Zeit", 24: "Die RTK-Referenzstation wurde verlegt", 25: "Der Roboter ist außerhalb des Arbeitsbereichs",
    26: "Fehler am Radnabenmotor", 27: "Mähmotorfehler", 29: "Die Ladestation wurde verlegt", 30: "Keine Karte",
    31: "Tierschutz", 34: "Regenschutz aktiv", 35: "Akkudeckel offen",
    40: "Basis getrennt", 41: "Das Satellitensignal des Roboters ist schwach", 42: "Ortung ausgefallen",
    43: "iNavi nicht bereit", 44: "Kinderschutz", 45: "Fußgängerschutz",
  },
};

const IDLE = new Set([
  "standby",
  "docked",
  "idle",
  "charging",
]);

const ERRORS = new Set([
  "error",
  "fault",
]);

const UNKNOWN = new Set([
  "",
  "unknown",
  "unavailable",
  "offline",
]);

const ICONS = {
  mowing: "mdi:robot-mower",
  working: "mdi:robot-mower",
  taskpaused: "mdi:pause-circle-outline",
  returning: "mdi:home-import-outline",
  return: "mdi:home-import-outline",
  standby: "mdi:robot-mower-outline",
  mapping: "mdi:map-outline",
  updating: "mdi:update",
  docked: "mdi:home-outline",
  idle: "mdi:robot-mower-outline",
  offline: "mdi:robot-off-outline",
  local_disconnected: "mdi:lan-disconnect",
  local_failed: "mdi:lan-disconnect",
  local_connecting: "mdi:lan-pending",
  local_reconnecting: "mdi:lan-pending",
  local_unreachable: "mdi:lan-disconnect",
  charging: "mdi:battery-charging",
  error: "mdi:alert-circle-outline",
  fault: "mdi:alert-circle-outline",
};

const STATUS_PRESENTATIONS = {
  mapping: {
    eyebrow: "MAPPING",
    title: "Mapping",
    description: "The mower is creating the map",
    tone: "info",
  },
  // The cloud reports mainStatus "Updating" while an OTA runs, with or without the
  // progress event that gives the "Upgrading: N%" hero. Without this entry the state
  // fell through to standby, so the card read "Ready" during an update.
  updating: {
    eyebrow: "UPDATING",
    title: "Updating",
    description: "The mower is installing an update",
    tone: "info",
  },
  mowing: {
    eyebrow: "WORKING",
    title: "Mowing",
    description: "LUBA is currently mowing your lawn",
    tone: "active",
  },

  working: {
    eyebrow: "WORKING",
    title: "Mowing",
    description: "LUBA is currently mowing your lawn",
    tone: "active",
  },

  taskpaused: {
    eyebrow: "PAUSED",
    title: "Paused",
    description: "The current job is paused",
    tone: "paused",
  },

  returning: {
    eyebrow: "RETURNING",
    title: "Returning Home",
    description: "LUBA is returning to the dock",
    tone: "info",
  },

  return: {
    eyebrow: "RETURNING",
    title: "Returning Home",
    description: "LUBA is returning to the dock",
    tone: "info",
  },

  charging: {
    eyebrow: "CHARGING",
    title: "Charging",
    description: "LUBA is charging at the dock",
    tone: "info",
  },

  standby: {
    eyebrow: "READY",
    title: "Ready",
    description: "Ready for the next job",
    tone: "neutral",
  },

  docked: {
    eyebrow: "DOCKED",
    title: "Docked",
    description: "LUBA is parked at the charging dock",
    tone: "neutral",
  },

  idle: {
    eyebrow: "READY",
    title: "Ready",
    description: "Ready for the next job",
    tone: "neutral",
  },

  offline: {
    eyebrow: "OFFLINE",
    title: "Offline",
    description: "The mower is not reachable right now",
    tone: "unknown",
  },

  local_disconnected: {
    eyebrow: "LAN",
    title: "Disconnected",
    description: "No local connection",
    tone: "unknown",
  },

  // Not an IP/port problem, so there is no automatic retry. The user changes the
  // network (IP) in the device switch dialog and reconnects from there.
  local_failed: {
    eyebrow: "LAN",
    title: "Connection failed",
    description: "Change the network in the device switcher, then reconnect",
    tone: "unknown",
  },

  local_connecting: {
    eyebrow: "LAN",
    title: "Connecting…",
    description: "Opening local link",
    tone: "unknown",
  },

  local_reconnecting: {
    eyebrow: "LAN",
    title: "Reconnecting…",
    description: "Restoring local link",
    tone: "unknown",
  },

  // Local mode has no cloud status: when the LAN path fails the mower may still be
  // powered on, so say the network is unreachable instead of claiming it is offline.
  local_unreachable: {
    eyebrow: "LAN",
    title: "LAN unreachable",
    description: "The mower cannot be reached on the local network",
    tone: "unknown",
  },

  error: {
    eyebrow: "ATTENTION REQUIRED",
    title: "Attention Required",
    description: "Mower needs your attention",
    tone: "error",
  },

  fault: {
    eyebrow: "ATTENTION REQUIRED",
    title: "Attention Required",
    description: "Mower needs your attention",
    tone: "error",
  },

  unknown: {
    eyebrow: "UNAVAILABLE",
    title: "Unavailable",
    description: "Device status is unavailable",
    tone: "unknown",
  },
};

const STATUS_TRANSLATIONS = {
  zh: {
    mapping: ["建图中", "正在建图", "设备正在创建地图"],
    updating: ["升级中", "正在升级", "设备正在安装更新"],
    mowing: ["作业中", "正在割草", "设备正在修剪草坪"],
    working: ["作业中", "正在割草", "设备正在修剪草坪"],
    taskpaused: ["已暂停", "作业暂停", "当前作业已暂停"],
    returning: ["回充中", "返回充电桩", "设备正在返回充电桩"],
    return: ["回充中", "返回充电桩", "设备正在返回充电桩"],
    charging: ["充电中", "正在充电", "设备正在充电桩充电"],
    standby: ["就绪", "待机", "可以开始下一次作业"],
    docked: ["已回充", "位于充电桩", "设备已停靠在充电桩"],
    idle: ["就绪", "待机", "可以开始下一次作业"],
    error: ["需要注意", "设备异常", "设备需要处理"],
    fault: ["需要注意", "设备异常", "设备需要处理"],
    unknown: ["不可用", "状态不可用", "无法获取设备状态"],
    offline: ["离线", "设备离线", "当前无法与设备通信"],
    local_disconnected: ["局域网", "已断开", "本地未连接"],
    local_failed: ["局域网", "连接失败", "请在切换设备中修改网络后重新连接"],
    local_connecting: ["局域网", "连接中", "正在建立本地连接"],
    local_reconnecting: ["局域网", "重连中", "正在恢复本地连接"],
    local_unreachable: ["局域网", "局域网不可达", "无法通过局域网连接设备"],
  },
  fr: {
    mapping: ["CARTOGRAPHIE", "Cartographie en cours", "La tondeuse crée la carte"],
    updating: ["MISE À JOUR", "Mise à jour", "La tondeuse installe une mise à jour"],
    mowing: ["EN COURS", "Tonte", "La tondeuse travaille actuellement"],
    working: ["EN COURS", "Tonte", "La tondeuse travaille actuellement"],
    taskpaused: ["EN PAUSE", "Pause", "La tâche actuelle est en pause"],
    returning: ["RETOUR", "Retour à la base", "La tondeuse retourne à sa base"],
    return: ["RETOUR", "Retour à la base", "La tondeuse retourne à sa base"],
    charging: ["CHARGE", "En charge", "La tondeuse se recharge"],
    standby: ["PRÊT", "Prêt", "Prêt pour la prochaine tâche"],
    docked: ["À LA BASE", "Stationné", "La tondeuse est à sa base"],
    idle: ["PRÊT", "Prêt", "Prêt pour la prochaine tâche"],
    error: ["ATTENTION", "Anomalie", "La tondeuse nécessite votre attention"],
    fault: ["ATTENTION", "Anomalie", "La tondeuse nécessite votre attention"],
    unknown: ["INDISPONIBLE", "Indisponible", "État de l’appareil indisponible"],
    offline: ["HORS LIGNE", "Hors ligne", "Impossible de communiquer avec la tondeuse pour le moment"],
    local_disconnected: ["RÉSEAU LOCAL", "Déconnecté", "Non connecté en local"],
    local_failed: ["RÉSEAU LOCAL", "Échec de la connexion", "Modifiez le réseau dans Changer d’appareil puis reconnectez-vous"],
    local_connecting: ["RÉSEAU LOCAL", "Connexion", "Établissement de la connexion locale"],
    local_reconnecting: ["RÉSEAU LOCAL", "Reconnexion", "Rétablissement de la connexion locale"],
    local_unreachable: ["RÉSEAU LOCAL", "Réseau local inaccessible", "Impossible de joindre la tondeuse via le réseau local"],
  },
  de: {
    mapping: ["KARTIERUNG", "Kartierung", "Der Mäher erstellt die Karte"],
    updating: ["AKTUALISIERUNG", "Aktualisierung", "Der Mäher installiert ein Update"],
    mowing: ["IN ARBEIT", "Mähen", "Der Mäher bearbeitet den Rasen"],
    working: ["IN ARBEIT", "Mähen", "Der Mäher bearbeitet den Rasen"],
    taskpaused: ["PAUSIERT", "Pausiert", "Der aktuelle Auftrag ist pausiert"],
    returning: ["RÜCKKEHR", "Zur Ladestation", "Der Mäher kehrt zur Ladestation zurück"],
    return: ["RÜCKKEHR", "Zur Ladestation", "Der Mäher kehrt zur Ladestation zurück"],
    charging: ["LÄDT", "Wird geladen", "Der Mäher wird an der Station geladen"],
    standby: ["BEREIT", "Bereit", "Bereit für den nächsten Auftrag"],
    docked: ["ANGEDOCKT", "An der Ladestation", "Der Mäher steht an der Ladestation"],
    idle: ["BEREIT", "Bereit", "Bereit für den nächsten Auftrag"],
    error: ["ACHTUNG", "Störung", "Der Mäher benötigt Aufmerksamkeit"],
    fault: ["ACHTUNG", "Störung", "Der Mäher benötigt Aufmerksamkeit"],
    unknown: ["NICHT VERFÜGBAR", "Nicht verfügbar", "Gerätestatus nicht verfügbar"],
    offline: ["OFFLINE", "Offline", "Der Mäher ist derzeit nicht erreichbar"],
    local_disconnected: ["LOKALES NETZWERK", "Getrennt", "Nicht lokal verbunden"],
    local_failed: ["LOKALES NETZWERK", "Verbindung fehlgeschlagen", "Ändern Sie das Netzwerk unter Gerät wechseln und verbinden Sie erneut"],
    local_connecting: ["LOKALES NETZWERK", "Verbinden", "Lokale Verbindung wird hergestellt"],
    local_reconnecting: ["LOKALES NETZWERK", "Erneut verbinden", "Lokale Verbindung wird wiederhergestellt"],
    local_unreachable: ["LOKALES NETZWERK", "LAN nicht erreichbar", "Keine Verbindung zum Mäher über das lokale Netzwerk möglich"],
  },
};

const invalid = (state) =>
  !state || ["unknown", "unavailable"].includes(state.state);

const value = (state) =>
  invalid(state) ? null : state.state;

const num = (state) => {
  const n = Number(value(state));
  return Number.isFinite(n) ? n : null;
};

const suffix = (entityId) => {
  const name = (entityId.split(".")[1] || "").toLowerCase();

  const exact = Object.keys(KEYS)
    .sort((a, b) => b.length - a.length)
    .find((key) => {
      // Bare "status" is too broad (matches network_wifi_status). Prefer device_status.
      if (key === "status") {
        return name === "status" || name.endsWith("_device_status");
      }
      return name === key || name.endsWith(`_${key}`);
    });

  return exact || null;
};

const displayDeviceName = (name) => {
  const raw = String(name || "").trim();

  if (!raw) return "Mammotion mower";

  const luba = raw.match(/^luba[_-]([a-z0-9]+)$/i);

  if (luba) {
    return `Luba-${luba[1].toUpperCase()}`;
  }

  return raw;
};

class MammotionPanel extends HTMLElement {
  connectedCallback() {
    this.style.position = "relative";
    this._panelVisitId = (this._panelVisitId || 0) + 1;
    this._knifeHeightResetForVisit = null;
    this._ensureDelegation();
    this._watchRegistry();
    this._watchNavMenu();
    this._syncNavMenu();
    this._maybeResetPanelKnifeHeights();
  }

  disconnectedCallback() {
    this._navMenuMedia?.removeEventListener("change", this._onNavMenuMedia);
    this._navMenuMedia = null;
    this._registrySubscriptionToken = (this._registrySubscriptionToken || 0) + 1;
    for (const unsubscribe of this._registryUnsubscribers || []) unsubscribe();
    this._registryUnsubscribers = null;
    this._registryRequested = false;
    this._topCardResizeObserver?.disconnect();
    this._topCardResizeTarget = null;
    this._cancelMapViewAnimation();
    this._reauthUnsub?.();
    this._reauthUnsub = null;
    this._authEntriesUnsub?.();
    this._authEntriesUnsub = null;
    if (typeof this._reauthProgressUnsub === "function") this._reauthProgressUnsub();
    this._reauthProgressUnsub = null;
    this._reauthWatch = false;
    this._stopReauthPoll();
    this._stopReauthPopupWatch();
    this._stopReauthReturnWatch();
    window.clearTimeout(this._lawnMapRetryTimer);
    this._lawnMapRetryTimer = null;
    this._stopStartupPoll();
  }

  _watchRegistry() {
    if (!this.isConnected || !this._hass?.connection?.subscribeEvents || this._registryUnsubscribers) return;
    this._registryUnsubscribers = [];
    const token = (this._registrySubscriptionToken || 0) + 1;
    this._registrySubscriptionToken = token;
    for (const eventType of ["entity_registry_updated", "device_registry_updated"]) {
      this._hass.connection.subscribeEvents(() => this._loadRegistry(), eventType)
        .then((unsubscribe) => {
          if (token !== this._registrySubscriptionToken) unsubscribe();
          else this._registryUnsubscribers.push(unsubscribe);
        })
        .catch(() => {});
    }
  }

  set narrow(value) {
    this._narrow = Boolean(value);
    this._syncNavMenu();
  }

  // Below 870px HA collapses the sidebar, so the panel adds its own menu button.
  _watchNavMenu() {
    if (this._navMenuMedia) return;
    const media = window.matchMedia?.("(max-width: 870px)");
    if (!media) return;
    this._navMenuMedia = media;
    this._onNavMenuMedia = () => this._syncNavMenu();
    media.addEventListener("change", this._onNavMenuMedia);
  }

  _shouldShowNavMenu() {
    if (this._hass?.kioskMode) return false;
    if (this._hass?.dockedSidebar === "always_hidden") return true;
    return Boolean(this._narrow || window.matchMedia?.("(max-width: 870px)").matches);
  }

  _navMenuButtonHtml(extraClass = "") {
    const show = this._shouldShowNavMenu();
    const label = this._esc(
      this._hass?.localize?.("ui.sidebar.sidebar_toggle") || "Toggle sidebar"
    );
    const className = extraClass ? `nav-menu ${extraClass}` : "nav-menu";
    return `<button type="button" class="${className}" data-nav-menu${show ? "" : " hidden"} aria-label="${label}"><ha-icon icon="mdi:menu"></ha-icon></button>`;
  }

  _syncNavMenu() {
    const show = this._shouldShowNavMenu();
    const label = this._hass?.localize?.("ui.sidebar.sidebar_toggle") || "Toggle sidebar";
    this.querySelectorAll("[data-nav-menu]").forEach((button) => {
      button.hidden = !show;
      button.setAttribute("aria-label", label);
    });
  }

  // HA reports the active theme on hass.themes.darkMode. The map paints its own colours
  // from the --map-* tokens, so it has to be told about the theme separately; otherwise a
  // dark card keeps a light grey map inside it.
  _syncMapTheme() {
    const dark = Boolean(this._hass?.themes?.darkMode);
    if (dark === this._mapDark) return;
    this._mapDark = dark;
    this.toggleAttribute("data-map-dark", dark);
  }

  set hass(hass) {
    const previousHass = this._hass;
    this._hass = hass;
    this._syncMapTheme();

    // HA calls this setter on every state change. One malformed state from a mower used to
    // throw here and stop every later update, leaving the panel frozen; log it and let the
    // next update try again instead.
    try {
      this._ensureDelegation();
      this._watchRegistry();
      // Runs on every pushed state change; it returns at once unless the switch dialog is open.
      this._syncDeviceSwitchLiveStatus();

      if (!this._registryRequested && hass?.callWS) {
        this._loadRegistry();
      }

      this._updateSelection();
      this._ensureCloudSelectionLoaded();
      this._maybeResetPanelKnifeHeights();
      this._watchReauth();
      if (!this._authPageKey() && this._updateMapOnly(previousHass, hass)) {
        this._syncNavMenu();
        this._syncReauthDialog();
        return;
      }
      this._render();
      this._refreshOpenCloudDeviceSwitch();
    } catch (error) {
      console.error("Mammotion panel update failed", error);
    }
  }

  async _maybeResetPanelKnifeHeights() {
    const visit = this._panelVisitId;
    if (!visit || this._knifeHeightResetForVisit === visit) return;
    if (!this.isConnected || !this._hass?.fetchWithAuth) return;
    this._knifeHeightResetForVisit = visit;
    try {
      await this._panelFetch("/api/mammotion/panel/reset_knife_height", {
        method: "POST",
      });
    } catch (_) {
      this._knifeHeightResetForVisit = null;
    }
  }

  _updateMapOnly(previousHass, hass) {
    if (!previousHass?.states || !hass?.states || !this.querySelector("main")) return false;
    if (this._renderedDevice !== this._selected || reportLanguage(previousHass) !== reportLanguage(hass)) return false;
    if (this._deviceSelectorHtml !== this._deviceSelector(this._groups())) return false;
    const groups = this._groups();
    const group = groups.find((item) => item.id === this._selected) || groups[0];
    const locationId = group?.entities?.location?.entity_id;
    if (!group || !locationId) return false;

    const sameState = (before, after) => before === after || (
      before?.state === after?.state &&
      JSON.stringify(before?.attributes || {}) === JSON.stringify(after?.attributes || {})
    );
    let locationChanged = false;
    const workParamEntityIds = new Set(
      [
        group.entities.immediate_work_area?.entity_id,
        group.entities.immediate_knife_height?.entity_id,
        group.entities.status?.entity_id,
      ].filter(Boolean)
    );
    for (const entity of Object.values(group.entities)) {
      const entityId = entity?.entity_id;
      if (!entityId) continue;
      const changed = !sameState(previousHass.states[entityId], hass.states[entityId]);
      if (entityId === locationId) locationChanged = changed;
      else if (workParamEntityIds.has(entityId) && changed) return false;
      else if (changed) return false;
    }

    if (locationChanged) {
      this._syncMapRevision(group);
      this._updateMap(group);
      this._refreshMapDependentSlots(group);
    }
    return true;
  }

  _invalidateMapDependentSlots() {
    if (!this._slotHtml) return;
    delete this._slotHtml[".actions-slot"];
    delete this._slotHtml[".schedule-slot"];
  }

  _refreshMapDependentSlots(group) {
    if (!group || !this.querySelector("main")) return;
    const linkState = this._localWsLinkState(group);
    const onlineState = value(this._state(group, "online"));
    const isOffline = this._panelGroupOffline(group);
    const key =
      this._lastLayoutStatusKey ||
      this._resolveHeroKey(group, { linkState, onlineState, isOffline });
    this._invalidateMapDependentSlots();
    this._fillIfChanged(".actions-slot", this._actions(group, key));
    this._rememberWorkAreaReserve();
    this._bindHeightWheels();
    this._fillIfChanged(".schedule-slot", this._schedule(group));
    this._placeScheduleMenu();
  }

  _syncMapRevision(group) {
    const mapRevision = `${group.id}:${group.entities.location?.attributes?.map_revision || ""}`;
    if (this._lawnMapRevision === mapRevision) return;
    this._lawnMapRevision = mapRevision;
    // Refetch when the map file changes. Keep the map already on screen until the new data succeeds,
    // so the SVG is not torn down mid-mow and the container does not show its gray background.
    this._lawnMapRequested = false;
    this._lawnMapFailures = 0;
    this._lawnMapRequestToken = (this._lawnMapRequestToken || 0) + 1;
    this._mapRenderSignature = null;
    this._invalidateMapDependentSlots();
  }

  _mapStructureSignature(group) {
    // Excludes the mower coordinates and heading. A position change is patched in; the whole SVG is not torn down and redrawn.
    const areaSelection = (group?.entities?.immediate_work_area?.attributes?.selected_area_hashes || []).join(",");
    const mapRevision = group?.entities?.location?.attributes?.map_revision || "";
    return `${this._mapMode || "standard"}:${areaSelection}:${mapRevision}`;
  }

  _noteLawnMapDataUpdated() {
    this._lawnMapContentToken = (this._lawnMapContentToken || 0) + 1;
  }

  _lawnMapNeedsFullRender() {
    return this._lawnMapRenderedToken !== this._lawnMapContentToken;
  }

  _commitLawnMapRender(container, data, group) {
    if (!container || !data?.available) return;
    this._renderMapWithLockedHeight(container, () => this._renderLawnMap(container, data, group));
    this._mapRenderSignature = this._mapStructureSignature(group);
    this._lawnMapRenderedToken = this._lawnMapContentToken;
    this._refreshMapDependentSlots(group);
  }

  _renderMapWithLockedHeight(container, render) {
    const mapCard = container.closest(".map-wrap");
    const height = mapCard?.getBoundingClientRect().height || 0;
    const previousHeight = mapCard?.style.height || "";
    const previousMinHeight = mapCard?.style.minHeight || "";
    const previousFlexBasis = mapCard?.style.flexBasis || "";
    const lockToken = (this._mapHeightLockToken || 0) + 1;
    this._mapHeightLockToken = lockToken;
    if (mapCard && height > 0) {
      mapCard.style.height = `${height}px`;
      mapCard.style.minHeight = `${height}px`;
      mapCard.style.flexBasis = `${height}px`;
    }
    render();
    if (!mapCard || height <= 0) return;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (!mapCard.isConnected || lockToken !== this._mapHeightLockToken) return;
      mapCard.style.height = previousHeight;
      mapCard.style.minHeight = previousMinHeight;
      mapCard.style.flexBasis = previousFlexBasis;
    }));
  }

  _controlPickersExpanded() {
    return Boolean(this.querySelector(".work-area-picker.is-open, .height-picker.is-open"));
  }

  _scheduleControlCardReflow(opened) {
    const statusKey = this._lastLayoutStatusKey || "standby";
    // Do not sample height during the expand/collapse animation. scrollHeight mid-collapse would be stored as the baseline and the card could not shrink back.
    this._suppressControlBaseline = true;
    const controlCard = this.querySelector(".control-card");
    if (controlCard && opened) {
      controlCard.style.height = "auto";
    }
    if (opened) this._syncTopCardHeights(statusKey);
    clearTimeout(this._controlCardReflowTimer);
    this._controlCardReflowTimer = setTimeout(() => {
      this._suppressControlBaseline = false;
      this._syncTopCardHeights(this._lastLayoutStatusKey || statusKey);
    }, 200);
  }

  _naturalControlCardHeight(controlCard) {
    if (this._measuringControlCard) return this._controlCardBaselineHeight || 0;
    this._measuringControlCard = true;
    const height = controlCard.style.height;
    const minHeight = controlCard.style.minHeight;
    controlCard.style.height = "auto";
    controlCard.style.minHeight = "0px";
    const measured = Math.ceil(controlCard.getBoundingClientRect().height);
    controlCard.style.height = height;
    controlCard.style.minHeight = minHeight;
    this._measuringControlCard = false;
    return measured;
  }

  _captureControlColumnBaseline(statusKey) {
    // Do not store an expanded or in-animation height as the baseline, or the card stays at the expanded height after it collapses.
    if (this._controlPickersExpanded() || this._suppressControlBaseline) return;
    const controlCard = this.querySelector(".control-card");
    const actionsSlot = this.querySelector(".actions-slot");
    if (!controlCard?.isConnected) return;
    // Overwrite the baseline with the natural height after collapse. Once locked, scrollHeight is the stretched box, so Math.max would keep growing.
    const cardHeight = this._naturalControlCardHeight(controlCard);
    if (statusKey === "standby" && cardHeight > 0) {
      this._controlCardBaselineHeight = cardHeight;
    }
    if (!actionsSlot?.isConnected) return;
    const actionsHeight = Math.ceil(actionsSlot.getBoundingClientRect().height);
    if (actionsHeight <= 0) return;
    if (statusKey === "standby") {
      this._controlCardActionsMinHeightStandby = Math.max(
        this._controlCardActionsMinHeightStandby || 0,
        actionsHeight
      );
    } else if (ACTIVE.has(statusKey)) {
      // While working, the control area has no work-area checkboxes and is shorter. Do not reuse the idle min-height or it squeezes the current-job metrics.
      this._controlCardActionsMinHeightActive = Math.max(
        this._controlCardActionsMinHeightActive || 0,
        actionsHeight
      );
    }
  }

  _controlColumnActionsMinHeight(statusKey) {
    // While working there is only one row of buttons. Reusing the idle control height leaves an empty row under the buttons.
    if (ACTIVE.has(statusKey)) return 0;
    return this._controlCardActionsMinHeightStandby || 0;
  }

  _syncTopCardHeights(statusKey) {
    const controlCard = this.querySelector(".control-card");
    const mapCard = this.querySelector(".map-wrap");
    const actionsSlot = this.querySelector(".actions-slot");
    if (!controlCard || !mapCard) return;
    // A map redraw restores the height from two frames earlier. While areas are expanded that stored value is the stretched height.
    // After a job starts the control card is already shorter, so restoring it leaves the map at the expanded height and the two sides no longer align.
    this._mapHeightLockToken = (this._mapHeightLockToken || 0) + 1;

    const applyLayoutLock = () => {
      if (!controlCard.isConnected || !mapCard.isConnected) return;
      // Keep the side-by-side layout down to 800px. iPad portrait is between 800 and 980; stacking earlier makes the map shorter than the control card.
      if (window.matchMedia?.("(max-width: 800px)").matches) {
        controlCard.style.height = "";
        controlCard.style.minHeight = "";
        actionsSlot?.style.removeProperty("min-height");
        mapCard.style.height = "";
        mapCard.style.minHeight = "";
        return;
      }
      const baseline = this._controlCardBaselineHeight || 0;
      const pickersExpanded = this._controlPickersExpanded();
      const layoutKeyForHeight = this._lastLayoutStatusKey || "";
      // On first entry the state is often treated as idle and that height is recorded, then it becomes a job.
      // The job hero adds a progress block. Keeping the idle height locked makes overflow:hidden clip Pause and Return.
      const activeLayout = ACTIVE.has(layoutKeyForHeight);
      if (this._suppressControlBaseline && !pickersExpanded) {
        controlCard.style.height = "auto";
        controlCard.style.minHeight = "";
      } else if (pickersExpanded) {
        // A fixed height plus overflow:hidden clips control buttons that have been pushed down.
        controlCard.style.height = "auto";
        controlCard.style.minHeight = baseline > 0 ? `${baseline}px` : "";
      } else if (activeLayout) {
        // Do not force the idle height. The natural height of the progress block plus the buttons is enough; otherwise a blank row appears under the buttons.
        controlCard.style.height = "auto";
        controlCard.style.minHeight = "";
      } else if (baseline > 0) {
        controlCard.style.minHeight = `${baseline}px`;
        controlCard.style.height = `${baseline}px`;
      } else {
        controlCard.style.height = "";
        controlCard.style.minHeight = "";
      }
      const layoutKey = this._lastLayoutStatusKey || "";
      const actionsMin = this._controlColumnActionsMinHeight(layoutKey);
      if (actionsMin > 0 && actionsSlot) {
        actionsSlot.style.minHeight = `${actionsMin}px`;
      } else {
        actionsSlot?.style.removeProperty("min-height");
      }
      const targetHeight = Math.max(
        409,
        activeLayout ? 0 : baseline,
        Math.ceil(controlCard.getBoundingClientRect().height)
      );
      mapCard.style.height = `${targetHeight}px`;
      mapCard.style.minHeight = `${targetHeight}px`;
    };

    if (statusKey === "standby" || ACTIVE.has(statusKey)) {
      applyLayoutLock();
      this._captureControlColumnBaseline(statusKey);
      requestAnimationFrame(() => {
        this._captureControlColumnBaseline(statusKey);
        applyLayoutLock();
      });
    } else {
      applyLayoutLock();
    }

    const sync = () => {
      if (window.matchMedia?.("(max-width: 800px)").matches) {
        applyLayoutLock();
        return;
      }
      const layoutKey = this._lastLayoutStatusKey || "";
      if (layoutKey === "standby" || ACTIVE.has(layoutKey)) {
        this._captureControlColumnBaseline(layoutKey);
      }
      applyLayoutLock();
    };

    sync();
    if (this._topCardResizeTarget === controlCard || typeof ResizeObserver === "undefined") return;
    this._topCardResizeObserver?.disconnect();
    this._topCardResizeTarget = controlCard;
    this._topCardResizeObserver = new ResizeObserver(sync);
    this._topCardResizeObserver.observe(controlCard);
  }

  // Every panel API call goes through here. A 401 means the account token is gone, so
  // show the sign-in page at once instead of leaving the panel on stale data; the
  // backend has already asked Home Assistant for a reauth flow, which owns the sign-in.
  // A later call that succeeds means the token works again (sign-in finished), so the
  // page goes away even if its flow event was missed.
  async _panelFetch(path, init) {
    const response = await this._hass.fetchWithAuth(path, init);
    if (response?.status === 401) {
      this._authExpired = true;
      this._syncReauthDialog();
      this._refreshReauthFlows();
    } else if (response?.ok && this._authExpired && !this._reauthFlowId()) {
      this._authExpired = false;
      this._syncReauthDialog();
    }
    return response;
  }

  _panelLocalDevicesApiUrl(probe = false, refresh = false) {
    const params = new URLSearchParams();
    params.set("probe", probe ? "1" : "0");
    if (refresh) params.set("refresh", "1");
    return `/api/mammotion/panel/local_devices?${params}`;
  }

  async _fetchPanelLocalCandidateCount() {
    if (!this._hass?.fetchWithAuth) return 0;    try {
      const response = await this._panelFetch(this._panelLocalDevicesApiUrl(false));
      if (!response.ok) return 0;
      const payload = await response.json();
      // Keep the mode even when the list is empty, so the empty panel can tell cloud from local.
      const previousMode = this._panelConnectionMode;
      if (payload?.connection_mode) this._panelConnectionMode = payload.connection_mode;
      // Switching between local and cloud reloads the config entry, so the new coordinator
      // starts with no details or work plans. Clear the two per-page caches, or the panel
      // keeps the previous mode's device and its cloud_focus guard, never asks the server
      // for the icon and plans again, and stays empty until a full page reload.
      if (
        previousMode &&
        payload?.connection_mode &&
        payload.connection_mode !== previousMode
      ) {
        this._cloudFocusRequestedId = "";
        this._renderedDevice = null;
      }
      // Cloud mode answers with an empty list, so the cache write below never runs for it. Without
      // this the cache keeps the previous local payload, the panel still reads itself as local after
      // a switch to cloud, and the cloud switch dialog, cloud_focus (plans, job reports, device
      // icon) and the cloud link state never load. Drop it so the mode above decides instead.
      if (payload?.connection_mode && payload.connection_mode !== "local") {
        this._panelLocalDevicesCache = null;
      }
      // The empty panel needs this too: with no mower listed it still offers the settings menu, as long as an entry exists.
      if (payload?.entry_id) this._panelEntryId = payload.entry_id;
      if (payload.stale) return 0;
      // A fresh answer is the only one the startup window may trust: a stale reply (the
      // integration is not set up yet, so it answers from the last saved list) still shows
      // the previous account's mowers here.
      this._panelLocalCandidatesFresh = true;
      const devices = this._deviceSwitchVisibleRows(
        payload.devices || payload.candidates || []
      );
      if (devices.length && !payload.stale) {
        this._panelLocalDevicesCache = payload;
      }
      return devices.length;
    } catch (error) {
      console.debug("Mammotion panel local device count unavailable", error);
      return 0;
    }
  }

  _usesLocalDeviceSwitch() {
    // One remaining account mower still needs the button. After an unbind the saved device may no longer be that mower, and reload will not switch to it.
    if ((this._panelLocalCandidateCount ?? 0) >= 1) return true;
    // Unbind removes that mower from the account list, so the count drops to zero, but the saved device stays on this page.
    return this._isLocalIntegrationMode() && this._groups().length > 0;
  }

  _showDeviceSwitchControl() {
    // Local still follows the account list, including a single remaining mower and the one left on screen after unbind.
    if (this._isLocalIntegrationMode()) return this._usesLocalDeviceSwitch();
    // Cloud reload does not replace the saved mower, so one device still needs the switch, including after it is unbound.
    return this._groups().some((group) => !this._isLocalPanelGroup(group));
  }

  async _loadRegistry() {
    this._registryRequested = true;
    const requestToken = (this._registryRequestToken || 0) + 1;
    this._registryRequestToken = requestToken;

    try {
      const [entities, devices, candidateCount] = await Promise.all([
        this._hass.callWS({
          type: "config/entity_registry/list",
        }),

        this._hass.callWS({
          type: "config/device_registry/list",
        }),
        this._fetchPanelLocalCandidateCount(),
      ]);

      if (requestToken !== this._registryRequestToken) return;
      this._entities = Array.isArray(entities)
        ? entities
        : entities?.entities || [];
      this._devices = Array.isArray(devices)
        ? devices
        : devices?.devices || [];
      this._panelLocalCandidateCount = candidateCount;
      this._registryError = null;

      this._render();
    } catch (error) {
      this._registryError = error;
      this._entities = this._entities || [];
      this._devices = this._devices || [];
      this._render();
    }
  }

  _isMammotionHaDevice(device) {
    return (device?.identifiers || []).some(
      ([domain]) => domain === "mammotion" || domain === "mammotion_sdk"
    );
  }

  _panelViewState(groups) {
    if (this._registryError) return "registry_error";
    if (this._hass && this._entities === undefined) return "loading";
    if (!groups.length) {
      if (!this._panelStartupSince && !this._panelStartupClosed && this._panelStartupEvidence()) {
        this._panelStartupSince = Date.now();
      }
      return this._panelStartupPending() ? "loading" : "empty";
    }
    return "ready";
  }

  // Positive evidence that this entry's mower devices are about to appear. Anything else
  // (no answer from the account list, a panel API error, no row that can connect) is a
  // real empty result: guessing "still loading" there would leave the page spinning, and
  // the empty page at least offers Refresh and Settings.
  _panelStartupEvidence() {
    const entryState = String(this._mammotionEntryState || "");
    if (entryState && entryState !== "loaded") return true;
    return this._panelHasConnectableCandidate();
  }

  _panelHasConnectableCandidate() {
    return this._panelLocalCandidatesFresh && (this._panelLocalCandidateCount || 0) > 0;
  }

  // Signing in, switching account, or recovering from a refused local ticket reloads the
  // config entry. The reload removes this entry's mower devices, and they come back only
  // after a local session connects, which can take a minute. Rendering the empty page in
  // that window tells the user "no mower" while the mowers are still being restored, so
  // an empty registry keeps the loading page while there is evidence of a restore.
  _panelStartupPending() {
    const since = Number(this._panelStartupSince || 0);
    if (!since) return false;
    // Anchored to the first evidence and never extended: a retrying entry reports a state
    // change on every attempt, and extending the window would keep the page loading forever.
    if (Date.now() - since > 60000) {
      // Closed until something genuinely new happens (the entry loads, devices appear, a
      // new sign-in starts). Without this the evidence below would reopen the window on
      // the next event and the page would spin indefinitely.
      this._panelStartupSince = 0;
      this._panelStartupClosed = true;
      return false;
    }
    const entryState = String(this._mammotionEntryState || "");
    if (entryState && entryState !== "loaded") return true;
    // Right after the account page the first registry and account-list answers are still
    // on their way; past that the account list has to name a mower for the wait to go on.
    if (Date.now() - since < 6000) return true;
    return this._panelHasConnectableCandidate();
  }

  // config_entries/subscribe items carry the entry state, which is the only signal that a
  // reload is running; the panel needs it to tell a reloading entry from a missing one.
  _noteEntryState(items) {
    // Known entry states only: an older Home Assistant that omits the field must not be
    // read as "still reloading", or the panel would wait out the whole startup window.
    const known = [
      "loaded",
      "not_loaded",
      "setup_in_progress",
      "setup_retry",
      "setup_error",
      "migration_error",
      "failed_unload",
    ];
    let state = null;
    for (const item of items) {
      if (item?.entry?.domain !== "mammotion") continue;
      if (item?.type === "removed") {
        state = "removed";
        continue;
      }
      const next = String(item?.entry?.state || "");
      state = known.includes(next) ? next : "";
    }
    if (state === null) return;
    if (state === "removed") {
      // The entry itself is gone: nothing is being restored, show the real empty page.
      this._mammotionEntryState = "";
      this._panelStartupSince = 0;
      return;
    }
    const prev = String(this._mammotionEntryState || "");
    const changed = state !== prev;
    this._mammotionEntryState = state;
    if (!changed) return;
    if (state !== "loaded") {
      // A reload starts only after the entry was loaded, or on the first state heard for it.
      // setup_retry -> setup_in_progress -> setup_retry is the same failing setup trying
      // again, and must not reopen a closed window. The account list on screen belongs to
      // the entry being replaced, so mark it unknown until the next fetch answers for the
      // new one.
      if (prev === "loaded" || prev === "") {
        this._panelStartupClosed = false;
        if (!this._panelStartupSince) this._panelStartupSince = Date.now();
      }
      this._panelLocalCandidatesFresh = false;
      return;
    }
    // Loaded: devices are restored from here on, so the window may open again if needed.
    this._panelStartupClosed = false;
    // Reload done: re-read the registry, the devices may have been registered while the
    // panel was still looking at the snapshot taken before the reload.
    if (this.isConnected) this._loadRegistry();
  }

  // Keeps the loading page honest while the startup window is open: a mower that registers
  // without a registry event we subscribed to would otherwise leave the panel spinning
  // until the cap. Stops by itself once the view is ready or the window expires.
  _scheduleStartupPoll() {
    if (this._startupPollTimer || !this.isConnected) return;
    this._startupPollTimer = window.setTimeout(() => {
      this._startupPollTimer = null;
      if (!this.isConnected) return;
      this._loadRegistry();
    }, 3000);
  }

  _stopStartupPoll() {
    if (this._startupPollTimer) window.clearTimeout(this._startupPollTimer);
    this._startupPollTimer = null;
  }

  _emptyPanelHtml(viewState) {
    const menu = this._navMenuButtonHtml("nav-menu-float");
    if (viewState === "loading") {
      return `
        ${menu}
        <div class="empty empty-loading">
          <ha-icon icon="mdi:progress-clock"></ha-icon>
          <strong>${this._esc(this._reportText("panel_loading"))}</strong>
          ${this._emptyPanelActionsHtml()}
        </div>
      `;
    }
    if (viewState === "registry_error") {
      return `
        ${menu}
        <div class="empty empty-error">
          <ha-icon icon="mdi:alert-circle-outline"></ha-icon>
          <strong>${this._esc(this._reportText("panel_registry_error"))}</strong>
        </div>
      `;
    }
    const hasEntry = Boolean(this._panelEntryId);
    const localMode = hasEntry && !this._isCloudIntegrationMode();
    // With an entry, refresh moves into the action row as a labelled button next to Settings.
    // The small icon button beside the title stays only for the cloud page without a known entry (as before).
    const refresh = !hasEntry && this._isCloudIntegrationMode()
      ? `<button type="button" class="empty-refresh" data-empty-cloud-refresh${this._emptyCloudRefreshing ? " disabled" : ""} aria-label="${this._esc(this._reportText("refresh_bound_devices"))}">
          <ha-icon icon="mdi:refresh"></ha-icon>
        </button>`
      : "";
    const hintKey = this._emptyCloudRefreshing
      ? "refreshing_devices"
      : this._emptyCloudRefreshFailed
        ? "refresh_devices_failed"
        : this._emptyLocalNoneConnectable && localMode
          // The refresh just answered: say so, otherwise the page looks as if nothing happened.
          ? "panel_no_local_mower_after_refresh"
        : localMode
          // Local mode with an entry: the integration is installed, no mower is connectable.
          ? "panel_no_local_mower_hint"
          // Cloud mode with an entry: the Settings button sits right below, so no hint line is shown.
          : "";
    const titleKey = localMode ? "panel_no_local_mower_title" : "panel_no_mower_title";
    return `
      ${menu}
      <div class="empty">
        <ha-icon icon="mdi:robot-mower"></ha-icon>
        <div class="empty-title-row">
          <strong>${this._esc(this._reportText(titleKey))}</strong>
          ${refresh}
        </div>
        ${hintKey ? `<p class="empty-hint">${this._esc(this._reportText(hintKey))}</p>` : ""}
        ${this._emptyPanelActionsHtml()}
      </div>
    `;
  }

  _emptyPanelActionsHtml() {
    // With an entry loaded, "no mower" usually means Local mode has nothing connectable
    // (Local Access turned off, e.g. while HA was down). Refresh re-reads the account; Settings opens the menu
    // (connection mode, the account's mowers with the Local Access page link, log out).
    // Without an entry there is nothing to configure.
    if (!this._panelEntryId) return "";
    const busy = Boolean(this._emptyCloudRefreshing);
    return `
      <div class="empty-actions">
        <button type="button" class="empty-action empty-action-primary" data-empty-cloud-refresh${busy ? " disabled" : ""}>
          <ha-icon icon="mdi:refresh"${busy ? ' class="spinning"' : ""}></ha-icon>
          <span>${this._esc(this._reportText(busy ? "empty_refreshing" : "empty_refresh"))}</span>
        </button>
        <button type="button" class="empty-action" data-empty-settings>
          <ha-icon icon="mdi:cog-outline"></ha-icon>
          <span>${this._esc(this._reportText("settings_title"))}</span>
        </button>
      </div>
    `;
  }

  _emptyLocalRowConnectable(row) {
    // Same checks as local_fleet.local_unavailable_reason on the HA side: a row passing them gets a local session.
    if (!row || row.device_unbound || row.ha_local_blocked) return false;
    if (row.local_firmware_unsupported) return false;
    if (String(row.model_support || "") !== "yes") return false;
    const name = String(row.device_name || "").trim();
    if (!name || name.toLowerCase() === "mammotion device") return false;
    return Boolean(String(row.host || "").trim());
  }

  async _refreshEmptyLocalPanel() {
    // Same refresh as the switch dialog: re-read Local Access on the account. Connecting runs in the background on the
    // HA side, so wait a while for the new mower's entities to register before showing the empty page again.
    if (this._emptyCloudRefreshing || !this._hass?.fetchWithAuth) return;
    this._emptyCloudRefreshing = true;
    this._emptyCloudRefreshFailed = false;
    this._emptyLocalNoneConnectable = false;
    this._render();
    try {
      const response = await this._panelFetch(this._panelLocalDevicesApiUrl(false, true));
      if (!response.ok) throw new Error(String(response.status));
      const payload = await response.json();
      // Only wait for entities when the reply lists a mower that will get a connection; otherwise
      // (Local Access still off, no IP) nothing is coming and the page should answer at once.
      const devices = payload?.devices || payload?.candidates || [];
      if (!devices.some((row) => this._emptyLocalRowConnectable(row))) {
        this._emptyLocalNoneConnectable = true;
        await this._loadRegistry();
        return;
      }
      for (let attempt = 0; attempt < 15; attempt += 1) {
        await this._loadRegistry();
        if (this._groups().length) return;
        await new Promise((resolve) => window.setTimeout(resolve, 600));
      }
    } catch (error) {
      this._emptyCloudRefreshFailed = true;
      console.error("Mammotion empty local refresh failed", error);
    } finally {
      this._emptyCloudRefreshing = false;
      if (this._panelViewState(this._groups()) !== "ready") this._render();
    }
  }

  async _refreshEmptyCloudPanel() {
    // The account list can gain a mower while this page still has no entities. Reuse the switch-dialog refresh, then wait for HA to register them.
    if (this._emptyCloudRefreshing || !this._hass?.fetchWithAuth) return;
    this._emptyCloudRefreshing = true;
    this._emptyCloudRefreshFailed = false;
    this._render();
    try {
      const response = await this._panelFetch(
        "/api/mammotion/panel/cloud_status/refresh",
        { method: "POST" }
      );
      if (!response.ok) throw new Error(String(response.status));
      const payload = await response.json();
      const added = (payload.added_device_ids || []).map((id) => String(id));
      for (let attempt = 0; attempt < 8; attempt += 1) {
        await this._loadRegistry();
        const groups = this._groups();
        if (!added.length || added.every((id) => groups.some((group) => this._mowerDeviceId(group) === id))) {
          return;
        }
        await new Promise((resolve) => window.setTimeout(resolve, 400));
      }
    } catch (error) {
      this._emptyCloudRefreshFailed = true;
      console.error("Mammotion empty cloud refresh failed", error);
    } finally {
      this._emptyCloudRefreshing = false;
      if (this._panelViewState(this._groups()) !== "ready") this._render();
    }
  }

  _groups() {
    const states = this._hass?.states || {};

    const registered = (this._entities || []).filter(
      (entity) =>
        !entity.disabled_by && (
        entity.platform === "mammotion" ||
        entity.platform === "mammotion_sdk"
        )
    );

    const groups = new Map();

    const add = (entityId, state, registry) => {
      const uniqueId = String(registry?.unique_id || "").toLowerCase();
      // Prefer unique_id suffixes (stable): e.g. *_main_status, *_wifi_enable.
      const uniqueKey = uniqueId
        ? Object.keys(KEYS)
            .sort((a, b) => b.length - a.length)
            .find(
              (key) =>
                uniqueId === key ||
                uniqueId.endsWith(`_${key}`)
            )
        : null;

      const registryKey = String(
        registry?.translation_key || ""
      ).toLowerCase();
      const key =
        uniqueKey ||
        (KEYS[registryKey] ? registryKey : suffix(entityId));

      if (!key) return;

      const name =
        entityId.split(".")[1] || "";

      const device = this._devices?.find(
        (item) =>
          item.id === registry?.device_id
      );

      const id =
        registry?.device_id ||
        name.replace(
          new RegExp(`_${key}$`),
          ""
        );

      if (!groups.has(id)) {
        groups.set(id, {
          id,
          name: displayDeviceName(
            device?.name_by_user || device?.name || id
          ),
          name_by_user: device?.name_by_user
            ? displayDeviceName(device.name_by_user)
            : "",
          plate: displayDeviceName(device?.name || id),
          model:
            device?.model || null,
          device_icon: null,
          device_icon_checked: false,
          sw_version:
            device?.sw_version || null,
          entities: {},
        });
      }

      const group = groups.get(id);
      if (key === "model") {
        group.model =
          state?.state && state.state !== "unavailable"
            ? state.state
            : group.model;
        const icon = state?.attributes?.device_icon;
        group.device_icon = icon || null;
        // A map is present, or the detail query has finished. Until that query finishes, do not treat this as the cloud having no map.
        group.device_icon_checked =
          Boolean(state?.attributes?.device_icon_checked) || Boolean(icon);
      }

      group.entities[KEYS[key]] = {
        ...(state || {
          state: "unavailable",
          attributes: {},
        }),
        entity_id: entityId,
      };
    };

      registered.forEach((entity) =>
        add(
          entity.entity_id,
          states[entity.entity_id],
          entity
        )
      );

    if (!groups.size && Array.isArray(this._devices)) {
      for (const device of this._devices) {
        if (!this._isMammotionHaDevice(device)) continue;
        const id = device.id;
        if (!id || groups.has(id)) continue;
        groups.set(id, {
          id,
          name: displayDeviceName(
            device.name_by_user || device.name || id
          ),
          name_by_user: device.name_by_user
            ? displayDeviceName(device.name_by_user)
            : "",
          plate: displayDeviceName(device.name || id),
          model: device.model || null,
          device_icon: null,
          device_icon_checked: false,
          sw_version: device.sw_version || null,
          entities: {},
          skeleton: true,
        });
      }
    }

    return [...groups.values()];
  }

  _state(group, kind) {
    const keys = ALIASES[kind] || [];
    const candidates = [...keys];

    if (kind === "four_g") {
      candidates.push(
        "4g_signal_grid",
        "4g_enable"
      );
    }

    if (kind === "version") {
      candidates.push(
        "firmware_version"
      );
    }

    for (const key of candidates) {
      if (
        group.entities[key] &&
        !invalid(group.entities[key])
      ) {
        return group.entities[key];
      }
    }

    for (const key of candidates) {
      if (group.entities[key]) {
        return group.entities[key];
      }
    }

    for (const state of Object.values(
      group.entities
    )) {
      const entityName =
        state?.entity_id?.split(".")[1] ||
        "";

      if (
        candidates.some(
          (key) =>
            entityName === key ||
            entityName.endsWith(`_${key}`)
        ) &&
        !invalid(state)
      ) {
        return state;
      }
    }

    for (const state of Object.values(
      group.entities
    )) {
      const entityName =
        state?.entity_id?.split(".")[1] ||
        "";

      if (
        candidates.some(
          (key) =>
            entityName === key ||
            entityName.endsWith(`_${key}`)
        )
      ) {
        return state;
      }
    }

    const knownEntity =
      Object.values(group.entities).find(
        (state) => state?.entity_id
      );

    const knownName =
      knownEntity?.entity_id?.split(".")[1] ||
      "";

    const knownSuffix = Object.keys(KEYS)
      .sort((a, b) => b.length - a.length)
      .find((key) =>
        knownName.endsWith(`_${key}`)
      );

    const prefix = knownSuffix
      ? knownName.slice(
          0,
          -(knownSuffix.length + 1)
        )
      : "";

    if (prefix) {
      for (const key of candidates) {
        for (const domain of [
          "sensor",
          "binary_sensor",
          "device_tracker",
          "lawn_mower",
          "select",
          "button",
        ]) {
          const state =
            this._hass?.states?.[
              `${domain}.${prefix}_${key}`
            ];

          if (state) {
            return {
              ...state,
              entity_id:
                `${domain}.${prefix}_${key}`,
            };
          }
        }
      }
    }

    return undefined;
  }

  _reportText(key) {
    const lang =
      reportLanguage(this._hass);

    return (
      REPORT_TRANSLATIONS[lang]?.[key] ||
      REPORT_TRANSLATIONS.en[key] ||
      key
    );
  }

  async _localizedServiceError(error) {
    const details = error?.error && typeof error.error === "object" ? error.error : error;
    const fallback = details?.message || error?.message || String(error);
    const key = details?.translation_key || details?.translationKey;
    const domain = details?.translation_domain || details?.translationDomain;
    if (domain !== "mammotion" || !key || typeof this._hass?.callWS !== "function") return fallback;
    const language = this._hass?.locale?.language || this._hass?.config?.language || "en";
    this._exceptionTranslationRequests ||= new Map();
    if (!this._exceptionTranslationRequests.has(language)) {
      const request = this._hass.callWS({
        type: "frontend/get_translations", language, category: "exceptions", integration: ["mammotion"],
      }).catch(() => {
        this._exceptionTranslationRequests.delete(language);
        return null;
      });
      this._exceptionTranslationRequests.set(language, request);
    }
    const result = await this._exceptionTranslationRequests.get(language);
    let translated = result?.resources?.[`component.mammotion.exceptions.${key}.message`];
    if (typeof translated !== "string" || !translated) return fallback;
    const placeholders = details?.translation_placeholders || details?.translationPlaceholders || {};
    for (const [name, value] of Object.entries(placeholders)) {
      translated = translated.replaceAll(`{${name}}`, String(value));
    }
    return translated;
  }

  _localizedError(item) {
    const language = reportLanguage(this._hass);
    return (
      item?.locales?.[language] ||
      this._errorDescriptions?.[String(item?.code)] ||
      this._errorDescriptions?.[item?.code] ||
      item
    );
  }

  _syncHistoryPanel() {
    const panel = this.querySelector(".error-history-panel");
    if (!panel) return;
    if (panel.dataset.historyKind === "event") {
      panel.innerHTML = this._eventHistoryHtml(this._recentDeviceEvents || []);
      return;
    }
    if (panel.dataset.historyKind === "error") {
      panel.innerHTML = this._errorHistoryHtml(this._recentDeviceErrors || []);
    }
  }

  async _loadErrorDescriptions(entries) {
    const codes = [...new Set(entries.map((item) => String(item?.code || "")).filter((code) => /^\d+$/.test(code)))];
    const language = reportLanguage(this._hass);
    const key = `${language}:${codes.join(",")}`;
    if (!codes.length || key === this._errorDescriptionsKey) return;
    this._errorDescriptionsKey = key;
    try {
      const path = `/api/mammotion/error_descriptions?language=${encodeURIComponent(language)}&codes=${codes.join(",")}`;
      let result;
      if (typeof this._hass?.callApi === "function") {
        // HA's callApi adds /api/; fetch below needs the absolute URL.
        result = await this._hass.callApi("GET", path.slice("/api/".length));
      } else {
        const token = this._hass?.auth?.data?.access_token;
        const response = await fetch(path, {
          credentials: "same-origin",
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (!response.ok) throw new Error(`error description request failed: ${response.status}`);
        result = await response.json();
      }
      const payload = result?.data && (result.data.descriptions || result.data.events) ? result.data : result;
      this._errorDescriptions = {
        ...(this._errorDescriptions || {}),
        ...(payload?.descriptions || {}),
      };
      this._eventNames = {
        ...(this._eventNames || {}),
        ...(payload?.events || {}),
      };
      this._syncHistoryPanel();
    } catch (_error) {
      this._errorDescriptionsKey = "";
    }
  }

  _errorBannerState(deviceId, latestError) {
    const errorSignature = latestError
      ? `${deviceId}:${latestError.code}:${latestError.timestamp || ""}`
      : "";
    const errorAutoDismissKey = errorSignature;
    const acknowledgementKey = `mammotion-error-ack:${deviceId}`;
    let acknowledgedSignature = "";
    try {
      acknowledgedSignature = window.localStorage.getItem(acknowledgementKey) || "";
    } catch (_error) {
      acknowledgedSignature = this._acknowledgedError || "";
    }
    if (this._acknowledgedError && !acknowledgedSignature) acknowledgedSignature = this._acknowledgedError;
    if (errorAutoDismissKey && this._autoDismissedErrorKey === errorAutoDismissKey) {
      acknowledgedSignature = errorSignature;
    }
    if (this._errorAutoDismissSignature !== errorAutoDismissKey ||
        (!this._errorAutoDismissTimer && latestError && errorSignature !== acknowledgedSignature &&
         this._autoDismissedErrorKey !== errorAutoDismissKey)) {
      if (this._errorAutoDismissTimer) window.clearTimeout(this._errorAutoDismissTimer);
      this._errorAutoDismissSignature = errorAutoDismissKey;
      this._errorAutoDismissTimer = null;
      if (latestError && errorSignature !== acknowledgedSignature && this._autoDismissedErrorKey !== errorAutoDismissKey) {
        // Time each fault only once. A status refresh redraws the banner; remaining seconds come from the deadline so they are not reset to 30.
        this._armErrorBannerCountdown();
        this._errorAutoDismissTimer = window.setTimeout(() => {
          this._finishErrorBanner(errorSignature, acknowledgementKey);
        }, ERROR_BANNER_AUTO_DISMISS_MS);
      } else {
        this._clearErrorBannerCountdown();
      }
    }
    return { errorSignature, acknowledgementKey, acknowledgedSignature };
  }

  _errorBannerSecondsLeft() {
    if (!this._errorBannerDeadline) return 0;
    return Math.max(0, Math.ceil((this._errorBannerDeadline - Date.now()) / 1000));
  }

  _armErrorBannerCountdown() {
    if (this._errorBannerTick) window.clearInterval(this._errorBannerTick);
    this._errorBannerDeadline = Date.now() + ERROR_BANNER_AUTO_DISMISS_MS;
    this._errorBannerTick = window.setInterval(() => {
      const left = this._errorBannerSecondsLeft();
      const node = this.querySelector(".error-countdown");
      if (node) node.textContent = String(left);
      if (left <= 0 && this._errorBannerTick) {
        window.clearInterval(this._errorBannerTick);
        this._errorBannerTick = null;
      }
    }, 1000);
  }

  _clearErrorBannerCountdown() {
    if (this._errorBannerTick) {
      window.clearInterval(this._errorBannerTick);
      this._errorBannerTick = null;
    }
    this._errorBannerDeadline = 0;
  }

  _finishErrorBanner(signature, acknowledgementKey) {
    if (this._errorAutoDismissTimer) {
      window.clearTimeout(this._errorAutoDismissTimer);
      this._errorAutoDismissTimer = null;
    }
    this._acknowledgedError = signature;
    this._autoDismissedErrorKey = signature;
    try {
      if (acknowledgementKey) window.localStorage.setItem(acknowledgementKey, signature);
    } catch (_error) {
      // Keep the in-memory acknowledgement when storage is unavailable.
    }
    this._clearErrorBannerCountdown();
    this.querySelector(".error-code-banner")?.remove();
    // Keep the lock while the yellow self-check banner is still up. The next render redraws the buttons from the banner state.
    if (!this._bannerBlocksControls()) this._releaseStartJobButton();
  }

  _deviceUnbound(group) {
    const entities = group?.entities || {};
    return Object.values(entities).some((entity) => entity?.attributes?.device_unbound === true);
  }

  _rejectUnboundControl(origin) {
    const groups = this._groups();
    const group = groups.find((item) => item.id === this._selected) || groups[0];
    if (!group || !this._deviceUnbound(group)) return false;
    const blocked = origin?.closest(
      "button[data-domain], button[data-end-confirm], button[data-start-job], [data-schedule-toggle], [data-schedule-option], [data-work-area-toggle], input[data-work-area], button[data-work-area-all], [data-height-picker-toggle], [data-height-wheel-option], [data-work-parameter]"
    );
    if (!blocked || !this.contains(blocked)) return false;
    alert(this._reportText("device_unbound"));
    return true;
  }

  _bannerBlocksControls() {
    return Boolean(this.querySelector(".error-code-banner, .self-check-banner, .device-unbound-banner"));
  }

  _releaseStartJobButton() {
    const groups = this._groups();
    const group = groups.find((item) => item.id === this._selected) || groups[0];
    const upgrading = this._isFirmwareUpgrading(group);
    this.querySelectorAll("[data-start-job], [data-banner-lock]").forEach((button) => {
      if (upgrading && (button.hasAttribute("data-start-job") || button.dataset?.domain)) return;
      button.disabled = false;
      button.removeAttribute("aria-disabled");
      button.removeAttribute("data-banner-lock");
    });
  }

  _errorHistoryHtml(entries) {
    const title = this._esc(this._reportText("errors"));
    const rows = entries.map((item) => {
      const localized = this._localizedError(item);
      const when = this._esc(item.triggered_time || item.timestamp || "—");
      const name = localized.implication || localized.description || `${this._reportText("unknown_error")} ${item.code || ""}`;
      const advice = localized.solution || this._reportText("no_advice");
      const chinese = reportLanguage(this._hass) === "zh";
      const code = chinese ? `（${this._esc(item.code)}）` : `(${this._esc(item.code)})`;
      return `<div class="error-history-item"><span><b>${this._esc(name)}</b> ${code}<br>${this._esc(advice)}</span><time>${when}</time></div>`;
    }).join("");
    const content = rows || `<div class="error-history-empty">${this._esc(this._reportText("no_events_or_errors"))}</div>`;
    return `<div class="error-history-head"><strong>${title}</strong><button type="button" data-error-history-close aria-label="${this._esc(this._reportText("close"))}">×</button></div><div class="error-history-list">${content}</div>`;
  }

  _eventHistoryHtml(entries) {
    const title = this._esc(this._reportText("events"));
    const rows = entries.map((item) => {
      const code = String(item?.code || "");
      const eventName = this._eventNames?.[code];
      const language = reportLanguage(this._hass);
      // Look up the event translation first. A fault description that shares the code must not be used as the event name.
      const name = eventName || item?.locales?.[language] || item?.description || this._reportText("unknown_error");
      const when = this._esc(item.triggered_time || item.timestamp || "—");
      return `<div class="error-history-item"><span><b>${this._esc(name)}</b></span><time>${when}</time></div>`;
    }).join("");
    const content = rows || `<div class="error-history-empty">${this._esc(this._reportText("no_events_or_errors"))}</div>`;
    return `<div class="error-history-head"><strong>${title}</strong><button type="button" data-event-history-close aria-label="${this._esc(this._reportText("close"))}">×</button></div><div class="error-history-list">${content}</div>`;
  }

  _mapModeLabel(mode) {
    const lang = reportLanguage(this._hass);
    const labels = {
      standard: { en: "Standard", zh: "\u6807\u51c6", fr: "Standard", de: "Standard" },
      texture: { en: "Texture", zh: "\u7eb9\u7406", fr: "Texture", de: "Textur" },
    };
    return labels[mode]?.[lang] || labels[mode]?.en || mode;
  }

  _reportUrlWithLanguage(url) {
    const target = new URL(
      url,
      window.location.origin
    );

    target.searchParams.set(
      "lang",
      reportLanguage(this._hass)
    );

    return `${target.pathname}${target.search}${target.hash}`;
  }

  _status(group) {
    const raw = value(
      this._state(group, "status")
    );
    // Local protobuf reports "Paused"; cloud Open API reports "TaskPaused".
    let key = String(raw || "")
      .trim()
      .toLowerCase();
    if (key === "paused") key = "taskpaused";

    return {
      raw,
      key,
    };
  }

  _cloudSwitchStatusFor(group) {
    const deviceId = this._mowerDeviceId(group);
    if (!deviceId) return null;
    return (this._cloudSwitchStatusByDeviceId || {})[deviceId] || null;
  }

  _cloudStatusLabel(raw) {
    const key = String(raw || "")
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "");
    const table = CLOUD_STATUS_LABELS[reportLanguage(this._hass)] || CLOUD_STATUS_LABELS.en;
    if (key && table[key]) return table[key];
    const text = String(raw || "").trim();
    return text || table.unknown;
  }

  _cloudDeviceOffline(group) {
    // Live state first. The value saved on the add page (or by the last refresh) can be
    // hours old and used to override a fresh SSE online update, so the switch dialog
    // kept showing "Offline" for a mower that had come back.
    const key = this._status(group).key;
    if (key && !UNKNOWN.has(key)) return false;
    const onlineState = value(this._state(group, "online"));
    if (onlineState !== null && String(onlineState).trim() !== "") {
      const raw = String(onlineState).trim().toLowerCase();
      if (["1", "true", "online", "on"].includes(raw)) return false;
      if (["0", "false", "offline", "off"].includes(raw)) return true;
    }
    // No live answer yet: fall back to the stored result. Standby counts as online; only
    // an explicit offline is a red cross.
    const snap = this._cloudSwitchStatusFor(group);
    if (snap && (snap.online === true || snap.online === false)) {
      return snap.online === false;
    }
    return true;
  }

  _cloudDeviceSwitchBlocked(group) {
    const snap = this._cloudSwitchStatusFor(group);
    return (
      !group ||
      Boolean(snap?.device_unbound) ||
      this._deviceUnbound(group) ||
      // Offline mowers are selectable too (same rule as the add page); the status text still shows Offline.
      this._cloudModelSupport(group) !== "yes"
    );
  }

  _cloudModelSupport(group) {
    const snap = this._cloudSwitchStatusFor(group);
    // The result queried at selection time already decides which entities exist. Opening the switcher does not query again.
    if (snap?.model_support) return String(snap.model_support);
    return "yes";
  }

  _modelSupportLabel(state) {
    return state === "yes" ? "✓" : "✗";
  }

  _cloudDeviceSwitchCopy(group) {
    if (!this._cloudDeviceSwitchBlocked(group)) return "";
    const snap = this._cloudSwitchStatusFor(group);
    if (snap?.device_unbound || this._deviceUnbound(group)) {
      return this._reportText("device_unbound");
    }
    const support = this._cloudModelSupport(group);
    if (support === "no") return this._reportText("model_unsupported");
    if (support !== "yes") return this._reportText("model_support_unknown");
    // Only blocking reasons here. Offline is added as a red "(Offline)" by _renderCloudDeviceSwitchRows.
    return "";
  }

  _mode(key) {
    if (UNKNOWN.has(key)) return "unknown";
    if (ACTIVE.has(key)) return "active";
    if (IDLE.has(key)) return "idle";
    if (ERRORS.has(key)) return "error";

    return "unknown";
  }

  // Under a cloud account every mower is an entity. _selected lives only for this page load, so a refresh falls back to the first device in the list.
  // Persist it in localStorage and restore it by device-registry id after refresh. In local mode the current mower is stored in the integration config.
  // Do not read or write this record there, so a cloud selection cannot switch the local panel away.
  _cloudSelectedStorageKey() {
    return "mammotion_cloud_selected_device";
  }

  _readStoredCloudDeviceId() {
    try {
      return String(window.localStorage.getItem(this._cloudSelectedStorageKey()) || "");
    } catch (_) {
      return "";
    }
  }

  _ensureCloudSelectionLoaded() {
    // Network, plans, and job reports are fetched for the selected cloud mower.
    // The same mower is not requested again after a successful load.
    if (!this._hass?.fetchWithAuth || this._isLocalIntegrationMode()) return;
    const group = this._groups().find((item) => item.id === this._selected);
    if (!group || this._isLocalPanelGroup(group)) return;
    const deviceId = this._mowerDeviceId(group);
    if (!deviceId || this._cloudFocusRequestedId === deviceId) return;
    this._cloudFocusRequestedId = deviceId;
    this._panelFetch("/api/mammotion/panel/cloud_focus", {
      method: "POST",
      body: JSON.stringify({ device_id: deviceId }),
    }).then((response) => {
      if (!response.ok && this._cloudFocusRequestedId === deviceId) {
        this._cloudFocusRequestedId = "";
      }
    }).catch(() => {
      if (this._cloudFocusRequestedId === deviceId) this._cloudFocusRequestedId = "";
    });
  }

  _rememberCloudSelection(deviceId) {
    const id = String(deviceId || "");
    if (!id) return;
    const group = this._groups().find((item) => item.id === id);
    if (!group || this._isLocalPanelGroup(group)) return;
    if (this._isLocalIntegrationMode()) return;
    try {
      window.localStorage.setItem(this._cloudSelectedStorageKey(), id);
    } catch (_) { /* Private mode, or a full quota: keep the in-memory selection */ }
  }

  _isLocalIntegrationMode() {
    // The API reports the entry's own mode on every registry load, while the cached device list only
    // changes when it is non-empty. A known mode therefore wins: otherwise a cache left over from
    // the previous mode keeps this page on the local path after a switch to cloud.
    if (this._panelConnectionMode === "local") return true;
    if (this._panelConnectionMode === "cloud") return false;
    if (this._panelLocalDevicesCache?.connection_mode === "local") return true;
    return this._groups().some((group) => this._isLocalPanelGroup(group));
  }

  _isCloudIntegrationMode() {
    const mode = this._panelLocalDevicesCache?.connection_mode || this._panelConnectionMode;
    return mode === "cloud";
  }

  _integratedLocalDeviceId() {
    const cache = this._panelLocalDevicesCache;
    if (cache?.connection_mode !== "local") return "";
    const fromEntry = String(cache.current_device_id || "").trim();
    if (fromEntry) return fromEntry;
    const devices = cache.devices || cache.candidates || [];
    const selected = devices.find((row) => row?.selected);
    return String(selected?.device_id || "").trim();
  }

  _isIpv4(text) {
    const parts = String(text || "").trim().split(".");
    return (
      parts.length === 4 &&
      parts.every((part) => /^\d{1,3}$/.test(part) && Number(part) <= 255)
    );
  }

  // The current local mower can be reconnected from the switch dialog: with a new IP,
  // or with the same IP when its link is not connected (e.g. "connection failed").
  _deviceSwitchReconnectsCurrent(item, host) {
    if (!item?.selected) return false;
    const loadedHost = String(item.host || item.cloud_host || "").trim();
    if (host !== loadedHost) return true;
    const groupId = this._groupIdForCloudDeviceId(item.device_id);
    const group = this._groups().find((entry) => entry.id === groupId);
    return Boolean(group) && this._localWsLinkState(group) !== "connected";
  }

  _groupIdForCloudDeviceId(cloudDeviceId) {
    const cloudId = String(cloudDeviceId || "").trim();
    if (!cloudId) return null;
    const group = this._groups().find((item) => this._mowerDeviceId(item) === cloudId);
    return group?.id || null;
  }

  _soleConnectedLocalGroup(groups) {
    const connected = groups.filter(
      (group) =>
        this._isLocalPanelGroup(group) &&
        this._localWsLinkState(group) === "connected"
    );
    return connected.length === 1 ? connected[0] : null;
  }

  _updateSelection() {
    const groups = this._groups();
    if (!groups.length) {
      this._selected = null;
      return;
    }

    // The local integration stores the current mower in config. That must override a selection left in the browser from cloud mode.
    const localCloudId = this._integratedLocalDeviceId();
    if (localCloudId) {
      const haGroupId = this._groupIdForCloudDeviceId(localCloudId);
      if (haGroupId) {
        this._selected = haGroupId;
        return;
      }
    }

    if (this._isLocalIntegrationMode()) {
      const connected = this._soleConnectedLocalGroup(groups);
      if (connected) {
        this._selected = connected.id;
        return;
      }
    }

    if (!groups.some((item) => item.id === this._selected)) {
      const storedId = this._readStoredCloudDeviceId();
      const stored = storedId
        ? groups.find((item) => item.id === storedId && !this._isLocalPanelGroup(item))
        : null;
      this._selected = stored ? stored.id : groups[0].id;
    }
  }

  _appNickname(group) {
    // A name set in Home Assistant wins. Otherwise use the account nickname,
    // then the device name such as Luba-VA523362.
    if (group?.name_by_user) return group.name_by_user;
    return value(group?.entities?.device_nickname) || group?.name || group?.id || "";
  }

  _devicePlate(group) {
    let plate = String(group?.plate || "").trim();
    const nickname = String(value(group?.entities?.device_nickname) || "").trim();
    if (nickname) {
      const wrapped = ` (${nickname})`;
      if (plate.endsWith(wrapped)) plate = plate.slice(0, -wrapped.length).trim();
      else if (plate.endsWith(` ${nickname}`)) plate = plate.slice(0, -(nickname.length + 1)).trim();
    }
    if (!plate || plate === "Mammotion mower" || plate === group?.id) return "";
    return plate;
  }

  _deviceSelector(groups) {
    if (groups.length < 2) return "";
    return `<label class="device-picker"><span>${this._reportText("select_device")}</span>
      <select data-device-select>${groups.map((group) => {
        return `<option value="${this._esc(group.id)}" ${group.id === this._selected ? "selected" : ""}>${this._esc(this._appNickname(group))}</option>`;
      }).join("")}</select></label>`;
  }

  _deviceSwitchPopoverOpen(overlay) {
    if (!overlay || typeof overlay.showPopover !== "function") return false;
    try {
      return overlay.matches(":popover-open");
    } catch (error) {
      return false;
    }
  }

  // The map toolbar z-index is 1001 and the anchor popover is 2001; both cover the overlay's original 100.
  // HA toasts sit in the Popover top layer, which z-index cannot cover, so while open the overlay has to be promoted into that layer too.
  _presentDeviceSwitchOverlay(overlay) {
    if (!overlay) return;
    overlay.hidden = false;
    if (typeof overlay.showPopover !== "function") return;
    overlay.setAttribute("popover", "manual");
    if (this._deviceSwitchPopoverOpen(overlay)) return;
    try {
      overlay.showPopover();
    } catch (error) {
      overlay.removeAttribute("popover");
    }
  }

  _dismissDeviceSwitchOverlay(overlay) {
    if (!overlay) return;
    if (this._deviceSwitchPopoverOpen(overlay)) {
      try {
        overlay.hidePopover();
      } catch (error) {
        overlay.removeAttribute("popover");
      }
    }
    overlay.hidden = true;
  }

  _closeDeviceSwitchDialog() {
    const overlay = this.querySelector(".device-switch-overlay");
    this._dismissDeviceSwitchOverlay(overlay);
    this._deviceSwitchMode = null;
    this._deviceSwitchPayload = null;
    this._deviceSwitchSelectedKey = null;
    this._deviceSwitchHostOverrides = {};
    this._deviceSwitchReachByKey = {};
    this._deviceSwitchReachReasonByKey = {};
    this._deviceSwitchProbeInflight = {};
    this._cloudSwitchStatusByDeviceId = null;
    // The live signature only guards redraws while the dialog is open; a stale one makes
    // the next open skip its rows when the live state did not change in between.
    this._deviceSwitchSignature = null;
    if (this._deviceSwitchProbeTimers) {
      Object.values(this._deviceSwitchProbeTimers).forEach((timer) => clearTimeout(timer));
      this._deviceSwitchProbeTimers = {};
    }
  }

  _clearDeviceSwitchProbeTimer(key) {
    if (!this._deviceSwitchProbeTimers || !key) return;
    const timer = this._deviceSwitchProbeTimers[key];
    if (timer) {
      clearTimeout(timer);
      delete this._deviceSwitchProbeTimers[key];
    }
  }

  _readDeviceSwitchIpInput(input) {
    const key = input?.dataset?.deviceIp;
    const row = input?.closest(".device-switch-option");
    const host = String(input?.value || "").trim();
    if (key) this._deviceSwitchHostOverrides[key] = host;
    return { key, row, host };
  }

  _deviceSwitchItem(key) {
    const devices =
      this._deviceSwitchPayload?.devices ||
      this._deviceSwitchPayload?.candidates ||
      [];
    return devices.find((item) => item.key === key) || null;
  }

  _deviceSwitchStatusOffline(status) {
    const text = String(status || "").trim().toLowerCase();
    if (["offline", "off", "0", "false", "离线"].includes(text)) return true;
    // The cloud sometimes sends "Device offline" directly, so an exact match on offline is not enough.
    return text.includes("offline") || text.includes("离线");
  }

  _deviceSwitchBlockedReason(item) {
    if (!item?.ha_local_blocked && !item?.local_firmware_unsupported) return "";
    const reason = String(item.block_reason || "").trim();
    if (item?.local_firmware_unsupported) {
      // The cloud's own wording when it sent one ("firmware version not supported");
      // otherwise a fixed label, so the row never reads as a plain Local Access issue.
      return reason && !this._deviceSwitchStatusOffline(reason)
        ? reason
        : this._reportText("local_firmware_unsupported");
    }
    if (!reason) return this._reportText("local_access_disabled");
    // The integration only keeps an offline reason when the query computed it live
    // (dispatchStatus 4); stale ones from an earlier failed switch are dropped there.
    // So this mower is supported but offline now, and Local Access is still off.
    if (this._deviceSwitchStatusOffline(reason)) {
      return `${this._reportText("offline")} · ${this._reportText("local_access_disabled")}`;
    }
    return reason;
  }

  // A live local session to this row's IP beats a failed or pending probe: the probe opens
  // a new connection that can fail once while the established one keeps working, which
  // showed "LAN unreachable" next to "LAN connected"; while probing, the cloud "Offline"
  // showed instead (cloud state says nothing about a working LAN session). Only for the
  // IP the session uses; a different IP typed into the field is judged by its own probe.
  // The same rule applies to a passed LAN probe: the mower answered and admitted this HA.
  _deviceSwitchEffectiveReachable(item, host, reachable) {
    if (reachable === true) return true;
    const liveHost = String(item?.host || item?.cloud_host || "").trim();
    return Boolean(
      host &&
        host === liveHost &&
        String(item?.local_connection_status || "").trim().toLowerCase() === "connected"
    );
  }

  // Blocks that a passed LAN probe or a live session cannot clear: an unbound mower, an
  // unsupported or unchecked model, or firmware without Local Access. "Local Access
  // Disabled" is a cloud switch state that a stale cloud answer or an earlier enable=0
  // push can leave behind; once the probe passes (or the session is connected), the mower
  // is reachable and admits this HA, so the row shows no error and stays selectable.
  _deviceSwitchRowBlocked(item, host, reachable) {
    if (!item) return true;
    if (item.device_unbound) return true;
    if (String(item.model_support || "unknown") !== "yes") return true;
    if (item.local_firmware_unsupported) return true;
    if (!item.ha_local_blocked) return false;
    return !this._deviceSwitchEffectiveReachable(item, host, reachable);
  }

  _deviceSwitchBlockReason(item, host, reachable) {
    // After unbind, a LAN probe that succeeds still must not connect. Keep that copy beside the name.
    if (item?.device_unbound) return this._reportText("device_unbound");
    // An unsupported model, or one not checked yet, stays shown even after a successful probe. The local-access switch is ignored here.
    const support = String(item?.model_support || "unknown");
    if (support === "no") return this._reportText("model_unsupported");
    if (support !== "yes") return this._reportText("model_support_unknown");
    // Same class of reasons as the integration device-picker: the switch is off, there is no IP, or the LAN probe failed.
    // A server failReason (for example the device is unsupported) takes priority over the fixed copy.
    const blockedReason = this._deviceSwitchBlockedReason(item);
    if (this._deviceSwitchEffectiveReachable(item, host, reachable)) reachable = true;
    // The red offline label only means it cannot be reached right now. Remove it after a successful LAN probe so a cloud "Device offline" does not stay on the name.
    // A passed probe or a live session also clears a stale "Local Access Disabled"; only
    // firmware without Local Access still cannot connect, so its message stays.
    if (reachable === true) {
      // A probe that could only check TCP is not shown: the integration now refetches a
      // certificate and reconnects on its own, and a certificate warning here would only
      // ask the user to act on something they cannot change from this dialog.
      if (item?.local_firmware_unsupported) return blockedReason;
      return "";
    }
    if (blockedReason) return blockedReason;
    if (!host) return this._reportText("ip_missing");
    if (reachable === false) {
      // TCP 7681 can be open while the mower still refuses this HA (e.g. another subnet).
      const probeReason = this._deviceSwitchReachReasonByKey?.[item?.key];
      if (probeReason === "subnet_mismatch") return this._reportText("local_subnet_mismatch");
      if (probeReason && probeReason !== "unreachable") return this._reportText("local_not_admitted");
      // The probe failed on the LAN (TCP 7681). That is not the cloud's "offline".
      return this._reportText("local_lan_unreachable");
    }
    if (this._deviceSwitchStatusOffline(item?.device_status)) {
      // Local rows never say "offline": only the LAN path is known here.
      return this._reportText("local_unreachable");
    }
    return "";
  }

  _syncDeviceSwitchReason(row, item, host, reachable) {
    if (!row) return;
    // A probe finishing (or a live session connecting) can clear a stale Local Access
    // Disabled block, so the radio's enabled state follows the reason shown beside the name.
    if (item) {
      const blocked = this._deviceSwitchRowBlocked(item, host, reachable);
      row.classList.toggle("is-blocked", blocked);
      const radio = row.querySelector('input[name="mammotion-device-switch"]');
      if (radio) radio.disabled = blocked;
    }
    const reasonEl = row.querySelector(".device-switch-reason");
    if (!reasonEl) return;
    const reason = this._deviceSwitchBlockReason(item, host, reachable);
    reasonEl.hidden = !reason;
    // It follows the device name on the right, wrapped in parentheses. Hide it when there is no reason so empty parentheses are not left behind.
    reasonEl.textContent = reason ? ` (${reason})` : "";
  }

  _deviceSwitchReachLabel(reachable, reason) {
    const state = this._deviceSwitchReachState(reachable, reason);
    if (state === "ok") return this._reportText("lan_reachable");
    if (state === "unverified") return this._reportText("lan_unverified");
    return this._reportText("lan_unreachable");
  }

  _deviceSwitchReachIcon(reachable, reason) {
    const state = this._deviceSwitchReachState(reachable, reason);
    if (state === "ok") return "mdi:check-circle";
    if (state === "unverified") return "mdi:shield-alert-outline";
    return "mdi:close-circle";
  }

  // A TCP answer on 7681 is not proof that this HA may connect: the mower can still refuse
  // the client certificate (another subnet, revoked cert). The probe reports "unverified"
  // when it could not run the certificate check, so the row keeps a warning mark instead
  // of the green check until a handshake or a live session proves it.
  _deviceSwitchReachState(reachable, reason) {
    if (!reachable) return "fail";
    return String(reason || "") === "unverified" ? "unverified" : "ok";
  }

  _updateDeviceSwitchReachBadge(row, reachable, reason) {
    const badge = row?.querySelector("[data-lan-badge]");
    if (!badge) return;
    const key = row?.dataset?.deviceKey;
    const resolvedReason =
      reason !== undefined
        ? String(reason || "")
        : String(this._deviceSwitchReachReasonByKey?.[key] || "");
    const state = this._deviceSwitchReachState(reachable, resolvedReason);
    badge.classList.remove("is-pending", "is-ok", "is-fail", "is-warn");
    badge.classList.add(state === "ok" ? "is-ok" : state === "unverified" ? "is-warn" : "is-fail");
    const icon = badge.querySelector("ha-icon");
    if (icon) icon.setAttribute("icon", this._deviceSwitchReachIcon(reachable, resolvedReason));
    const label = this._deviceSwitchReachLabel(reachable, resolvedReason);
    badge.setAttribute("title", label);
    badge.setAttribute("aria-label", label);
    if (key) {
      if (!this._deviceSwitchReachByKey) this._deviceSwitchReachByKey = {};
      // Unverified still allows the switch: the connection attempt itself is the final
      // certificate check, and the backend gates on the same probe result.
      this._deviceSwitchReachByKey[key] = Boolean(reachable);
    }
    const item = key ? this._deviceSwitchItem(key) : null;
    const host = this._getDeviceSwitchRowHost(row, item);
    this._syncDeviceSwitchReason(row, item, host, Boolean(reachable));
    // The link label depends on the badge (a green check suppresses the error text), so
    // redraw it here: a probe that just finished can flip the badge either way.
    if (item) this._updateDeviceSwitchRowConn(item);
    this._syncDeviceSwitchConfirmButton();
  }

  // Live link state for one switch-dialog row. The list itself is a snapshot fetched when
  // the dialog opens, so after a network drop it kept "Reconnecting…"/"Connection failed"
  // until the user closed and reopened it. The same local_connection_status entity the title
  // bar uses is pushed on every transition, so read that instead.
  // A row carries the cloud device id, which the group holds on the tracker entity, so the
  // caller resolves the group first.
  _deviceSwitchLiveLinkState(group) {
    const link = group ? this._localWsLinkEntity(group) : null;
    const state = String(link?.state || "").trim().toLowerCase();
    // "unavailable"/"unknown" happen before the first session; keep the snapshot's word.
    return ["connected", "connecting", "reconnecting", "disconnected", "failed"].includes(state)
      ? state
      : null;
  }

  // Update an open switch dialog in place. The rows are not re-rendered: an IP being typed
  // keeps its text and focus, and the radio choice is untouched.
  _syncDeviceSwitchLiveStatus() {
    if (this._deviceSwitchMode !== "local") return;
    const overlay = this.querySelector(".device-switch-overlay");
    if (!overlay || overlay.hidden || !this._hass?.states) return;
    const devices =
      this._deviceSwitchPayload?.devices || this._deviceSwitchPayload?.candidates || [];
    if (!devices.length) return;
    // _groups() walks the whole entity registry, so build the id → group map once here
    // instead of once per row on every pushed state change.
    const groupsByDeviceId = new Map();
    this._groups().forEach((group) => {
      const deviceId = this._mowerDeviceId(group);
      if (deviceId) groupsByDeviceId.set(String(deviceId), group);
    });
    devices.forEach((item) => {
      const group = groupsByDeviceId.get(String(item?.device_id || "").trim());
      const link = group ? this._localWsLinkEntity(group) : null;
      // The mower pushed ticket_invalid enable=0 on the local WebSocket: Local Access is
      // off even though the cloud snapshot still says it is on. Show the same reason the
      // cloud query gives instead of waiting for the dialog's Refresh button.
      if (link?.attributes?.local_access_disabled && !item.ha_local_blocked) {
        item.ha_local_blocked = true;
        item.block_reason = "";
        this._markDeviceSwitchRowBlocked(item);
      }
      const live = this._deviceSwitchLiveLinkState(group);
      if (live === null) return;
      const current = String(item.local_connection_status || "").trim().toLowerCase();
      if (current === live) return;
      item.local_connection_status = live;
      this._updateDeviceSwitchRowConn(item);
      // A live session proves the mower is reachable: refresh the row's block state so
      // a stale Local Access Disabled clears (and returns if the session drops again).
      const row = [...this.querySelectorAll(".device-switch-option")].find(
        (node) => node.dataset?.deviceKey === String(item?.key || "")
      );
      if (row) {
        this._syncDeviceSwitchReason(
          row,
          item,
          this._getDeviceSwitchRowHost(row, item),
          this._deviceSwitchReachByKey?.[item.key]
        );
      }
    });
  }

  // A row blocked by a live enable=0 push: disable it and swap its reason without a full
  // re-render, so an IP being typed keeps its text and focus.
  _markDeviceSwitchRowBlocked(item) {
    const key = String(item?.key || "");
    if (!key) return;
    const row = [...this.querySelectorAll(".device-switch-option")].find(
      (node) => node.dataset?.deviceKey === key
    );
    if (!row) return;
    row.classList.add("is-blocked");
    const radio = row.querySelector('input[name="mammotion-device-switch"]');
    if (radio) radio.disabled = true;
    const host = this._getDeviceSwitchRowHost(row, item);
    this._syncDeviceSwitchReason(row, item, host, this._deviceSwitchReachByKey?.[key]);
    this._updateDeviceSwitchRowConn(item);
    this._syncDeviceSwitchConfirmButton();
  }

  _updateDeviceSwitchRowConn(item) {
    const key = String(item?.key || "");
    if (!key) return;
    const row = [...this.querySelectorAll(".device-switch-option")].find(
      (node) => node.dataset?.deviceKey === key
    );
    const name = row?.querySelector(".device-switch-name");
    if (!name) return;
    const state = String(item.local_connection_status || "").trim().toLowerCase();
    const conn = state ? this._localWsLinkPresentation(state) : null;
    // Same rule as the initial render: a green check on the LAN badge wins over the link
    // label, so the error-colored "LAN unreachable" is dropped while the probe passes.
    // A row blocked by Local Access being off already names the real reason.
    const badgeOk = Boolean(row?.querySelector("[data-lan-badge]")?.classList.contains("is-ok"));
    const hideErrorTone = (badgeOk || Boolean(item?.ha_local_blocked)) && conn?.tone === "is-off";
    let span = name.querySelector(".device-switch-conn");
    if (!conn?.label || hideErrorTone) {
      span?.remove();
      return;
    }
    if (!span) {
      span = document.createElement("span");
      name.appendChild(span);
    }
    span.className = `device-switch-conn ${conn.tone}`;
    span.textContent = conn.label;
    this._syncDeviceSwitchConfirmButton();
  }

  _setDeviceSwitchReachPending(row) {
    const badge = row?.querySelector("[data-lan-badge]");
    if (!badge) return;
    badge.classList.remove("is-ok", "is-fail", "is-warn");
    badge.classList.add("is-pending");
    const icon = badge.querySelector("ha-icon");
    if (icon) icon.setAttribute("icon", "mdi:progress-clock");
    const label = this._reportText("probing_lan");
    badge.setAttribute("title", label);
    badge.setAttribute("aria-label", label);
    const key = row?.dataset?.deviceKey;
    if (key && this._deviceSwitchReachByKey) {
      delete this._deviceSwitchReachByKey[key];
    }
    this._syncDeviceSwitchConfirmButton();
  }

  _getDeviceSwitchSelectedRow() {
    const key = this._deviceSwitchSelectedKey;
    if (!key) return null;
    return (
      [...this.querySelectorAll(".device-switch-option")].find(
        (row) => row.dataset.deviceKey === key
      ) || null
    );
  }

  _getDeviceSwitchRowHost(row, item) {
    const key = row?.dataset?.deviceKey;
    const ipInput = row?.querySelector(".device-switch-ip");
    // A field the user cleared records an empty override, which an `||` chain would treat
    // as "not set" and fall back to the IP the dialog opened with. That kept the row
    // reading "LAN unreachable" for an address nobody had entered, and let Reconnect
    // reuse the old IP. Only a key that was never recorded falls through to the row.
    const overrides = this._deviceSwitchHostOverrides || {};
    const recorded = key && Object.prototype.hasOwnProperty.call(overrides, key);
    const raw = recorded
      ? overrides[key]
      : ipInput?.value ?? item?.host ?? "";
    return String(raw ?? "").trim();
  }

  _deviceSwitchHostsByKey() {
    const hosts = {};
    this.querySelectorAll(".device-switch-option").forEach((row) => {
      const key = row.dataset.deviceKey;
      if (!key) return;
      const input = row.querySelector(".device-switch-ip");
      hosts[key] = String(
        this._deviceSwitchHostOverrides?.[key] ?? input?.value ?? ""
      ).trim();
    });
    return hosts;
  }

  _deviceSwitchHostIsDuplicate(key, host) {
    const normalized = String(host || "").trim().toLowerCase();
    if (!normalized || !key) return false;
    const hosts = this._deviceSwitchHostsByKey();
    return Object.entries(hosts).some(
      ([otherKey, otherHost]) =>
        otherKey !== key &&
        String(otherHost || "").trim().toLowerCase() === normalized
    );
  }

  _syncDeviceSwitchIpHints() {
    const message = this._reportText("ip_duplicate");
    const hosts = this._deviceSwitchHostsByKey();
    this.querySelectorAll(".device-switch-option").forEach((row) => {
      const hint = row.querySelector(".device-switch-ip-hint");
      if (!hint) return;
      const key = row.dataset.deviceKey;
      const duplicate = this._deviceSwitchHostIsDuplicate(key, hosts[key]);
      hint.hidden = !duplicate;
      hint.textContent = duplicate ? message : "";
    });
  }

  _deviceSwitchConfirmEnabled() {
    const key = this._deviceSwitchSelectedKey;
    if (this._deviceSwitchMode === "cloud") {
      const group = this._groups().find((item) => item.id === key);
      return Boolean(
        key &&
        key !== this._selected &&
        group &&
        !this._cloudDeviceSwitchBlocked(group)
      );
    }
    const payload = this._deviceSwitchPayload;
    if (!payload || !key) return false;
    const devices = payload.devices || payload.candidates || [];
    const item = devices.find((candidate) => candidate.key === key);
    if (!item || item.device_unbound) return false;
    if (String(item.model_support || "unknown") !== "yes") return false;
    const row = this._getDeviceSwitchSelectedRow();
    const host = this._getDeviceSwitchRowHost(row, item);
    if (!host) return false;
    if (this._deviceSwitchHostIsDuplicate(key, host)) return false;
    // A passed probe (or a live session to this IP) also lifts a stale Local Access
    // Disabled block; the backend still asks the mower to admit the connection attempt.
    const reachable = this._deviceSwitchEffectiveReachable(
      item,
      host,
      this._deviceSwitchReachByKey?.[key] === true
    );
    if (this._deviceSwitchRowBlocked(item, host, reachable)) return false;
    if (item.selected) {
      if (!this._deviceSwitchReconnectsCurrent(item, host)) return false;
      // The user changed the current mower's IP: that is them fixing the network, so
      // reconnect is allowed without waiting for the probe (it must be a valid IPv4).
      const loadedHost = String(item.host || item.cloud_host || "").trim();
      if (host !== loadedHost) return this._isIpv4(host);
    }
    // Switching to another mower, or retrying the same IP, still needs the probe to pass.
    if (!reachable) return false;
    return true;
  }

  _syncDeviceSwitchConfirmButton() {
    const confirm = this.querySelector("[data-device-switch-confirm]");
    if (!confirm || confirm.dataset.deviceSwitchBusy === "1") return;
    confirm.disabled = !this._deviceSwitchConfirmEnabled();
    // The current mower is reconnected (new IP or retry), not switched: say so on the button.
    if (this._deviceSwitchMode !== "cloud") {
      const devices = this._deviceSwitchPayload?.devices || this._deviceSwitchPayload?.candidates || [];
      const item = devices.find((candidate) => candidate.key === this._deviceSwitchSelectedKey);
      const label = this._reportText(item?.selected ? "switch_reconnect" : "switch_confirm");
      if (confirm.textContent !== label) confirm.textContent = label;
    }
  }

  // The row as currently rendered. The list is rendered twice when the dialog opens
  // (cached rows, then the fresh payload), so a probe started on the first render must
  // update the row that is on screen now, not the detached one it started with.
  _liveDeviceSwitchRow(key, fallback) {
    const rows = this.querySelectorAll(".device-switch-option");
    for (const candidate of rows) {
      if (candidate.dataset.deviceKey === key) return candidate;
    }
    return fallback;
  }

  async _probeDeviceSwitchRow(key, host, row) {
    if (this._deviceSwitchItem(key)?.device_unbound) return;
    if (!host) {
      this._updateDeviceSwitchReachBadge(row, false);
      return;
    }
    if (!this._deviceSwitchProbeInflight) this._deviceSwitchProbeInflight = {};
    if (!this._deviceSwitchProbeSeq) this._deviceSwitchProbeSeq = {};
    if (!this._deviceSwitchReachReasonByKey) this._deviceSwitchReachReasonByKey = {};
    this._setDeviceSwitchReachPending(row);
    // One probe per mower and IP at a time. Opening the dialog (two renders) plus the
    // IP field's change/blur used to start 2-3 probes at once. The mower answers one
    // handshake at a time, so the extra ones timed out as "unreachable" and, finishing
    // last, replaced the real reason (subnet_mismatch) with "LAN unreachable".
    if (this._deviceSwitchProbeInflight[key] === host) return;
    this._deviceSwitchProbeInflight[key] = host;
    const seq = (this._deviceSwitchProbeSeq[key] || 0) + 1;
    this._deviceSwitchProbeSeq[key] = seq;
    delete this._deviceSwitchReachReasonByKey[key];
    let reachable = false;
    let reason = "";
    if (this._hass?.fetchWithAuth) {
      try {
        const response = await this._panelFetch("/api/mammotion/panel/local_probe", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          // key lets the backend pick this mower's client certificate, so the probe also
          // asks the mower whether it admits HA (e.g. subnet_mismatch), not just TCP 7681.
          body: JSON.stringify({ host, key, entry_id: this._deviceSwitchPayload?.entry_id || undefined }),
        });
        const payload = response.ok ? await response.json() : { reachable: false };
        reachable = Boolean(payload.reachable);
        reason = payload.reason ? String(payload.reason) : "";
      } catch (error) {
        reachable = false;
      }
    }
    if (this._deviceSwitchProbeInflight?.[key] === host) delete this._deviceSwitchProbeInflight[key];
    // A newer probe (the user typed another IP) owns the row; drop this late answer.
    if (this._deviceSwitchProbeSeq?.[key] !== seq) return;
    if (!this._deviceSwitchReachReasonByKey) this._deviceSwitchReachReasonByKey = {};
    if (reason) this._deviceSwitchReachReasonByKey[key] = reason;
    this._updateDeviceSwitchReachBadge(
      this._liveDeviceSwitchRow(key, row),
      reachable,
      reason
    );
  }

  _scheduleDeviceSwitchProbe(key, host, row, { immediate = false } = {}) {
    if (!key) return;
    if (!this._deviceSwitchProbeTimers) this._deviceSwitchProbeTimers = {};
    this._clearDeviceSwitchProbeTimer(key);
    if (immediate) {
      void this._probeDeviceSwitchRow(key, host, row);
      return;
    }
    this._deviceSwitchProbeTimers[key] = setTimeout(() => {
      this._clearDeviceSwitchProbeTimer(key);
      void this._probeDeviceSwitchRow(key, host, row);
    }, 400);
  }

  _localSwitchDisplayName(item) {
    // Live Home Assistant rename, then the rename saved when this mower was
    // last selected. Account nickname is only used when neither exists.
    const deviceId = String(item?.device_id || "").trim();
    const group = deviceId
      ? this._groups().find((entry) => this._mowerDeviceId(entry) === deviceId)
      : null;
    const haName = String(group?.name_by_user || "").trim();
    if (haName) return haName;
    // A freshly registered mower has no rename yet. Keep the name saved last time.
    const remembered = String(item?.ha_name || "").trim();
    if (remembered) return remembered;
    const sensorName = String(value(group?.entities?.device_nickname) || "").trim();
    if (sensorName) return sensorName;
    const nickname = String(item?.nickname || "").trim();
    if (nickname && nickname.toLowerCase() !== "none" && nickname.toLowerCase() !== "null") {
      return nickname;
    }
    return String(item?.device_name || "");
  }

  _deviceSwitchVisibleRows(devices) {
    // The local switch list hides mowers whose model is unsupported, mowers whose
    // firmware has no Local Access (they can never open a session here), and mowers the
    // user disabled in Home Assistant (cloud mode hides those too; a disabled mower
    // would otherwise still show a live "Connected"). The same rows decide whether the
    // panel has an available mower or must show the empty state.
    return (devices || []).filter(
      (item) =>
        String(item?.model_support || "") !== "no" &&
        !item?.local_firmware_unsupported &&
        !item?.ha_disabled
    );
  }

  _renderDeviceSwitchRows(devices) {
    const list = this.querySelector(".device-switch-list");
    if (!list) return;
    devices = this._deviceSwitchVisibleRows(devices);
    // Default radio: rows that are not blocked before any probe result is known. A row
    // with a stale Local Access Disabled block is re-enabled once its probe passes.
    const selectable = devices.filter(
      (item) =>
        !this._deviceSwitchRowBlocked(
          item,
          String(item.host || item.cloud_host || "").trim(),
          typeof item.reachable === "boolean" ? Boolean(item.reachable) : undefined
        )
    );
    const defaultKey =
      selectable.find((item) => item.selected)?.key || selectable[0]?.key || null;
    this._deviceSwitchSelectedKey = defaultKey;
    this._deviceSwitchHostOverrides = {};
    this._deviceSwitchReachByKey = {};
    // Why the last probe failed ("subnet_mismatch", ...), shown beside the name.
    this._deviceSwitchReachReasonByKey = Object.fromEntries(
      devices.filter((item) => item.key && item.reach_reason).map((item) => [item.key, item.reach_reason])
    );
    list.innerHTML = devices.map((item) => {
      const checked = item.key === defaultKey ? "checked" : "";
      const host = String(item.host || item.cloud_host || "").trim();
      const hasReach = typeof item.reachable === "boolean";
      const reachable = hasReach ? Boolean(item.reachable) : false;
      const unbound = Boolean(item.device_unbound);
      // No IP → unreachable; never show the row-level "probing" clock. A TCP-only probe
      // (reason "unverified") keeps a warning mark, not the green check.
      const noHost = !host;
      const blocked = this._deviceSwitchRowBlocked(
        item,
        host,
        noHost || hasReach ? reachable : undefined
      );
      const reachReason = String(item.reach_reason || "");
      const reachState = noHost
        ? "fail"
        : hasReach
          ? this._deviceSwitchReachState(reachable, reachReason)
          : "pending";
      const badgeClass =
        reachState === "ok"
          ? "is-ok"
          : reachState === "unverified"
            ? "is-warn"
            : reachState === "fail"
              ? "is-fail"
              : "is-pending";
      const reachIcon =
        reachState === "pending"
          ? "mdi:progress-clock"
          : this._deviceSwitchReachIcon(reachable, reachReason);
      const reachLabel =
        reachState === "pending"
          ? this._reportText("probing_lan")
          : this._deviceSwitchReachLabel(reachable, reachReason);
      const reason = this._deviceSwitchBlockReason(
        item,
        host,
        noHost || hasReach ? reachable : undefined
      );
      const displayName = this._localSwitchDisplayName(item);
      // Empty when this mower has no session (not connectable: the reason above says why).
      const connState = String(item.local_connection_status || "").trim().toLowerCase();
      const conn = connState ? this._localWsLinkPresentation(connState) : null;
      // The probe's green check already says the LAN is reachable, so an error-colored link
      // label ("LAN unreachable") beside it would contradict the badge. Keep only the
      // positive link states on a row the probe passed, or on a row blocked because Local
      // Access is off (the reason span already names that).
      const hideConnError =
        (reachState === "ok" || Boolean(item.ha_local_blocked)) && conn?.tone === "is-off";
      const connHtml = conn?.label && !hideConnError
        ? `<span class="device-switch-conn ${conn.tone}">${this._esc(conn.label)}</span>`
        : "";
      return `<label class="device-switch-option${blocked ? " is-blocked" : ""}" data-device-key="${this._esc(item.key)}">
        <input type="radio" name="mammotion-device-switch" value="${this._esc(item.key)}" ${checked}${blocked ? " disabled" : ""}>
        <div class="device-switch-option-body">
          <div class="device-switch-name">${this._esc(displayName)}<span class="device-switch-reason"${reason ? "" : " hidden"}>${reason ? ` (${this._esc(reason)})` : ""}</span>${connHtml}</div>
          <div class="device-switch-ip-row">
            <input type="text" class="device-switch-ip" data-device-ip="${this._esc(item.key)}" value="${this._esc(host)}" placeholder="${this._reportText("ip_lan_placeholder")}" aria-label="${this._reportText("device_switch_ip_col")} ${this._esc(item.device_name)}"${unbound ? " disabled" : ""}>
            <span class="device-switch-lan-badge ${badgeClass}" data-lan-badge title="${this._esc(reachLabel)}" aria-label="${this._esc(reachLabel)}">
              <ha-icon icon="${reachIcon}"></ha-icon>
            </span>
          </div>
          <p class="device-switch-ip-hint" hidden></p>
        </div>
      </label>`;
    }).join("");
    devices.forEach((item) => {
      const key = item.key;
      if (!key) return;
      const host = String(item.host || item.cloud_host || "").trim();
      if (!host) {
        this._deviceSwitchReachByKey[key] = false;
      } else if (typeof item.reachable === "boolean") {
        this._deviceSwitchReachByKey[key] = Boolean(item.reachable);
      }
    });
    list.querySelectorAll('input[name="mammotion-device-switch"]').forEach((input) => {
      input.addEventListener("change", () => {
        if (input.checked) {
          this._deviceSwitchSelectedKey = input.value;
          this._syncDeviceSwitchConfirmButton();
        }
      });
    });
    list.querySelectorAll(".device-switch-ip").forEach((input) => {
      input.addEventListener("click", (event) => event.stopPropagation());
      input.addEventListener("keydown", (event) => event.stopPropagation());
      const queueProbe = (immediate) => {
        const { key, row, host } = this._readDeviceSwitchIpInput(input);
        this._scheduleDeviceSwitchProbe(key, host, row, { immediate });
      };
      input.addEventListener("input", () => {
        const { key, row, host } = this._readDeviceSwitchIpInput(input);
        // After an IP change, clear the previous offline state and wait for this probe. A switch that is off is still shown immediately.
        this._syncDeviceSwitchReason(
          row,
          this._deviceSwitchItem(key),
          host,
          host ? undefined : false
        );
        queueProbe(false);
        this._syncDeviceSwitchIpHints();
        this._syncDeviceSwitchConfirmButton();
      });
      input.addEventListener("change", () => queueProbe(true));
      input.addEventListener("blur", () => queueProbe(true));
    });
    list.querySelectorAll(".device-switch-option").forEach((row) => {
      const input = row.querySelector(".device-switch-ip");
      const key = row.dataset.deviceKey;
      const host = String(input?.value || "").trim();
      const item = devices.find((entry) => entry.key === key);
      if (!item || !key || item.device_unbound) return;
      if (!host) return;
      if (typeof item.reachable === "boolean") return;
      void this._probeDeviceSwitchRow(key, host, row);
    });
    this._syncDeviceSwitchIpHints();
    this._syncDeviceSwitchConfirmButton();
  }

  _setDeviceSwitchTitle(title) {
    const node = this.querySelector("[data-device-switch-title]");
    if (node) node.textContent = title;
  }

  // The dialog head shows which transport the list belongs to, e.g. "Local mode" / "Cloud mode".
  _syncDeviceSwitchModeTag(mode) {
    const node = this.querySelector("[data-device-switch-mode]");
    if (!node) return;
    const local = mode === "local";
    node.hidden = false;
    node.className = `device-switch-mode-tag ${local ? "is-local" : "is-cloud"}`;
    node.textContent = this._reportText(
      local ? "connection_mode_local" : "connection_mode_cloud"
    );
  }

  _syncHaDeviceLink(overlay, payload) {
    const link = overlay?.querySelector(".device-switch-ha-link");
    if (!link) return;
    const url = String(payload?.integration_device_url || "").trim();
    // Show the device-page link whenever the API returned a URL.
    // A populated local list must not hide it.
    const show = Boolean(url);
    link.hidden = !show;
    if (show) link.href = url;
    else link.removeAttribute("href");
  }

  _renderCloudDeviceSwitchRows(groups, preserveSelection = false) {
    const list = this.querySelector(".device-switch-list");
    if (!list) return;
    const keepSelection =
      preserveSelection &&
      this._deviceSwitchSelectedKey &&
      groups.some((group) => group.id === this._deviceSwitchSelectedKey);
    const defaultKey = keepSelection
      ? this._deviceSwitchSelectedKey
      : this._selected;
    this._deviceSwitchSelectedKey = defaultKey;
    list.innerHTML = groups.map((group) => {
      const blocked = this._cloudDeviceSwitchBlocked(group);
      const checked = !blocked && group.id === defaultKey ? "checked" : "";
      const snap = this._cloudSwitchStatusFor(group);
      const rawStatus = snap?.main_status || this._status(group).raw;
      const statusKey = String(rawStatus || "").trim().toLowerCase().replace(/[^a-z0-9]+/g, "");
      // An offline mower stays selectable (blocked does not include offline), but the row must still
      // read as offline: red cross plus a red "(Offline)" after the name, like the local switcher.
      const offline = this._cloudDeviceOffline(group);
      // A known status follows the name; unknown adds nothing. When offline, the red "(Offline)"
      // replaces it so the name does not read "· Offline (Offline)".
      const statusLabel = !offline && statusKey && statusKey !== "unknown"
        ? this._cloudStatusLabel(rawStatus)
        : "";
      const name = statusLabel
        ? `${this._appNickname(group)} · ${statusLabel}`
        : this._appNickname(group);
      // A blocking reason (unbound / unsupported model) wins over offline.
      const copy = this._cloudDeviceSwitchCopy(group) || (offline ? this._reportText("offline") : "");
      const failed = blocked || offline;
      const badgeLabel = copy || this._reportText(failed ? "offline" : "online");
      const badgeClass = failed ? "is-fail" : "is-ok";
      const reachIcon = this._deviceSwitchReachIcon(!failed);
      // Cloud mode with Local Access still on: the mower keeps its local WebSocket service
      // open for nothing, so the row warns about it (spec 4.2). Unknown (no query) shows no tag.
      const localAccessTag = snap?.local_access === true
        ? `<span class="device-switch-tag is-warn" title="${this._esc(this._reportText("local_access_on_cloud_hint"))}">${this._esc(this._reportText("local_access_on"))}</span>`
        : "";
      return `<label class="device-switch-option is-cloud${blocked ? " is-blocked" : ""}" data-device-key="${this._esc(group.id)}">
        <input type="radio" name="mammotion-device-switch" value="${this._esc(group.id)}" ${checked}${blocked ? " disabled" : ""}>
        <div class="device-switch-option-body">
          <div class="device-switch-cloud-line">
            <div class="device-switch-name">${this._esc(name)}<span class="device-switch-reason"${copy ? "" : " hidden"}>${copy ? ` (${this._esc(copy)})` : ""}</span>${localAccessTag}</div>
            <span class="device-switch-lan-badge ${badgeClass}" data-lan-badge title="${this._esc(badgeLabel)}" aria-label="${this._esc(badgeLabel)}">
              <ha-icon icon="${reachIcon}"></ha-icon>
            </span>
          </div>
        </div>
      </label>`;
    }).join("") + this._cloudUnregisteredSwitchRowsHtml(groups);
    list.querySelectorAll('input[name="mammotion-device-switch"]').forEach((input) => {
      input.addEventListener("change", () => {
        if (input.checked) {
          this._deviceSwitchSelectedKey = input.value;
          this._syncDeviceSwitchConfirmButton();
        }
      });
    });
    this._syncDeviceSwitchConfirmButton();
  }

  // Cloud mode creates entities only for mowers that are online, so a mower that stayed
  // offline at setup has no group: the entity registry has nothing to draw a row from.
  // The stored status still lists it, so the dialog draws that mower as a disabled row.
  // It cannot be selected: every panel view is built from entities, so there is no state
  // to show, and the mower joins the normal list on its own once it comes online.
  _cloudUnregisteredSwitchDevices(groups) {
    const statusByDevice = this._cloudSwitchStatusByDeviceId || {};
    const known = new Set(
      (groups || []).map((group) => this._mowerDeviceId(group)).filter(Boolean)
    );
    return Object.values(statusByDevice)
      .filter((row) => row && row.device_id && !known.has(String(row.device_id)))
      // Unsupported and unknown models never get entities; listing them would suggest they can be used.
      .filter((row) => String(row.model_support || "") === "yes")
      // A row without an account name would be drawn with the raw device id, which tells
      // the user nothing about which mower it is. Leave it out instead.
      .filter((row) => Boolean(String(row.nickname || row.device_name || "").trim()))
      // An online mower has entities already, or is about to get them. Leave it to the
      // normal path so the same mower never shows twice.
      .filter((row) => row.online !== true)
      .sort((a, b) =>
        this._cloudUnregisteredSwitchName(a).localeCompare(this._cloudUnregisteredSwitchName(b))
      );
  }

  _cloudUnregisteredSwitchName(row) {
    return String(row?.nickname || row?.device_name || row?.device_id || "");
  }

  _cloudUnregisteredSwitchRowsHtml(groups) {
    const reason = this._reportText("offline");
    const icon = this._deviceSwitchReachIcon(false);
    return this._cloudUnregisteredSwitchDevices(groups).map((row) => {
      const name = this._cloudUnregisteredSwitchName(row);
      return `<label class="device-switch-option is-cloud is-blocked" data-device-key="${this._esc(row.device_id)}">
        <input type="radio" name="mammotion-device-switch" value="${this._esc(row.device_id)}" disabled>
        <div class="device-switch-option-body">
          <div class="device-switch-cloud-line">
            <div class="device-switch-name">${this._esc(name)}<span class="device-switch-reason"> (${this._esc(reason)})</span></div>
            <span class="device-switch-lan-badge is-fail" data-lan-badge title="${this._esc(reason)}" aria-label="${this._esc(reason)}">
              <ha-icon icon="${icon}"></ha-icon>
            </span>
          </div>
        </div>
      </label>`;
    }).join("");
  }

  _applyCloudSwitchStatusPayload(payload) {
    const byId = {};
    for (const row of payload?.devices || []) {
      if (row?.device_id) byId[String(row.device_id)] = row;
    }
    this._cloudSwitchStatusByDeviceId = byId;
  }

  _cloudSwitchLiveSignature(groups) {
    return (groups || [])
      .map((group) => {
        const status = this._status(group).key || "";
        const online = value(this._state(group, "online"));
        return `${group.id}:${status}:${online ?? ""}`;
      })
      .join("|");
  }

  _refreshOpenCloudDeviceSwitch() {
    // The dialog is a snapshot: without this it keeps the status from the moment it was
    // opened while the mower's live state moves on. Redraw only when a value the rows
    // show actually changed, and keep the radio choice the user already made.
    if (this._deviceSwitchMode !== "cloud") return;
    const overlay = this.querySelector(".device-switch-overlay");
    // A dismissed popover leaves the mode set; redrawing a hidden list is wasted work.
    if (!overlay || overlay.hidden) return;
    const groups = this._groups();
    const signature = this._cloudSwitchLiveSignature(groups);
    if (signature === this._deviceSwitchSignature) return;
    this._deviceSwitchSignature = signature;
    // Replacing innerHTML drops focus and the scroll offset; put both back.
    const list = this.querySelector(".device-switch-list");
    const focusedKey = list?.querySelector("input:focus")?.value || "";
    const scrollTop = list?.scrollTop || 0;
    this._renderCloudDeviceSwitchRows(groups, true);
    if (list) list.scrollTop = scrollTop;
    if (focusedKey && list) {
      list.querySelectorAll("input").forEach((input) => {
        if (input.value === focusedKey) input.focus();
      });
    }
  }

  async _loadStoredCloudDeviceStatus() {
    const response = await this._panelFetch("/api/mammotion/panel/cloud_status");
    if (!response.ok) throw new Error(String(response.status));
    this._applyCloudSwitchStatusPayload(await response.json());
  }

  async _openCloudDeviceSwitchDialog() {
    this._deviceSwitchMode = "cloud";
    this._cloudSwitchStatusByDeviceId = null;
    const overlay = this._ensureDeviceSwitchOverlay();
    this._syncConnectionSettingsButton("cloud");
    this._syncDeviceSwitchRefresh(true);
    this._syncHaDeviceLink(overlay);
    this._setDeviceSwitchTitle(this._reportText("select_device"));
    this._syncDeviceSwitchModeTag("cloud");
    const status = overlay.querySelector(".device-switch-status");
    const list = overlay.querySelector(".device-switch-list");
    this._presentDeviceSwitchOverlay(overlay);
    if (list) list.innerHTML = "";
    // No early return on an empty group list: the stored status still lists the account's
    // supported mowers, and one that stayed offline is drawn as a disabled row below, so
    // the dialog can report "this mower is there, just not reachable" instead of
    // "no devices found".
    // On open, read the status saved by the add page and do not re-check the model. Older integrations without that data get one fill-in from the API.
    if (status) status.textContent = this._reportText("loading_device_list");
    try {
      await this._loadStoredCloudDeviceStatus();
    } catch (error) {
      if (this._deviceSwitchMode !== "cloud") return;
      if (status) status.textContent = this._reportText("refresh_devices_failed");
      console.error("Mammotion cloud device status failed", error);
      return;
    }
    if (this._deviceSwitchMode !== "cloud") return;
    this._renderCloudDeviceSwitchRows(this._groups());
    if (status) {
      status.textContent = list?.children.length ? "" : this._reportText("no_devices_found");
    }
    this._deviceSwitchSignature = this._cloudSwitchLiveSignature(this._groups());
  }

  _confirmCloudDeviceSwitch() {
    const deviceId = this._deviceSwitchSelectedKey;
    const group = this._groups().find((item) => item.id === deviceId);
    if (!group || this._cloudDeviceSwitchBlocked(group)) return;
    this._selected = deviceId;
    this._rememberCloudSelection(deviceId);
    this._ensureCloudSelectionLoaded();
    this._closeDeviceSwitchDialog();
    if (this._renderedDevice !== this._selected) this._resetDeviceView(this._selected);
    this._render();
  }

  _ensureDeviceSwitchOverlay() {
    let overlay = this.querySelector(".device-switch-overlay");
    if (overlay) return overlay;
    overlay = document.createElement("div");
    overlay.className = "device-switch-overlay";
    overlay.hidden = true;
    overlay.setAttribute("popover", "manual");
    overlay.innerHTML = `
      <div class="device-switch-dialog" role="dialog" aria-modal="true">
        <div class="device-switch-head">
          <div class="device-switch-head-title">
            <strong data-device-switch-title>${this._reportText("select_local_device")}</strong>
            <span class="device-switch-mode-tag" data-device-switch-mode hidden></span>
          </div>
          <div class="device-switch-head-actions">
            <button type="button" data-device-switch-refresh hidden aria-label="${this._esc(this._reportText("refresh_bound_devices"))}">
              <ha-icon icon="mdi:refresh"></ha-icon>
            </button>
            <button type="button" data-device-switch-close aria-label="${this._reportText("switch_cancel")}">
              <ha-icon icon="mdi:close"></ha-icon>
            </button>
          </div>
        </div>
        <p class="device-switch-status"></p>
        <div class="device-switch-list"></div>
        <div class="device-switch-actions">
          <a class="device-switch-ha-link" href="" target="_blank" rel="noopener noreferrer" hidden>${this._reportText("enable_ha")}</a>
          <div class="device-switch-action-buttons">
            <button type="button" class="secondary" data-device-switch-close>${this._reportText("switch_cancel")}</button>
            <button type="button" class="primary" data-device-switch-confirm>${this._reportText("switch_confirm")}</button>
          </div>
        </div>
      </div>`;
    overlay.addEventListener("click", (event) => {
      if (event.target === overlay) this._closeDeviceSwitchDialog();
    });
    // Escape or a browser-dismissed popover must clear the mode, or the panel keeps
    // treating the hidden dialog as open.
    overlay.addEventListener("toggle", (event) => {
      if (event.newState === "closed" && this._deviceSwitchMode) {
        this._closeDeviceSwitchDialog();
      }
    });
    overlay.querySelectorAll("[data-device-switch-close]").forEach((button) => {
      button.addEventListener("click", () => this._closeDeviceSwitchDialog());
    });
    overlay.querySelector("[data-device-switch-confirm]")?.addEventListener("click", () => {
      this._confirmDeviceSwitch();
    });
    overlay.querySelector("[data-device-switch-refresh]")?.addEventListener("click", () => {
      if (this._deviceSwitchMode === "cloud") {
        this._refreshCloudDeviceSwitchList();
        return;
      }
      this._refreshLocalDeviceSwitchList();
    });
    this.appendChild(overlay);
    this._syncHaDeviceLink(overlay);
    return overlay;
  }

  // ----- Settings dialog -----
  // Drives the integration's own options flow (options_menu.py) over HA's REST flow
  // API, so the panel and Settings → Devices & services → Configure run the same
  // checks and texts. Step texts come from the integration's "options" translations.

  async _settingsTranslations() {
    const language = this._hass?.locale?.language || this._hass?.language || "en";
    if (this._settingsI18n?.language === language) return this._settingsI18n.resources;
    const fetchCategory = (category) =>
      this._hass.callWS({
        type: "frontend/get_translations", language, category, integration: ["mammotion"],
      }).then((result) => result?.resources || {}).catch(() => ({}));
    const [options, config, selectors] = await Promise.all([
      fetchCategory("options"),
      fetchCategory("config"),
      fetchCategory("selector"),
    ]);
    const resources = { ...selectors, ...options, ...config };
    this._settingsI18n = { language, resources };
    return resources;
  }

  // Options steps come from the "options" translations, re-login picker steps
  // (config flow) from "config"; both share the same step ids and field names.
  _flowCategory() {
    return this._settingsFlowCategory === "config" ? "config" : "options";
  }

  // Config flows (re-login, add integration) and options flows use different endpoints.
  _flowApiBase(kind = this._settingsFlowKind) {
    return kind === "config"
      ? "config/config_entries/flow"
      : "config/config_entries/options/flow";
  }

  _settingsT(key, placeholders = {}) {
    let text = this._settingsI18n?.resources?.[`component.mammotion.${key}`];
    if (typeof text !== "string") return "";
    for (const [name, value] of Object.entries(placeholders || {})) {
      text = text.replaceAll(`{${name}}`, String(value ?? ""));
    }
    return text;
  }

  // The step texts use a little Markdown: paragraphs, "- " lists, **bold**,
  // [text](https://…) links and borderless tables. Everything else is escaped.
  _settingsMarkdown(text) {
    const inline = (raw) => this._settingsInline(raw);
    return String(text || "")
      .split(/\n{2,}/)
      .map((block) => {
        const lines = block.split("\n").filter((line) => line.trim());
        if (!lines.length) return "";
        if (lines.every((line) => line.trim().startsWith("- "))) {
          return `<ul>${lines.map((line) => `<li>${inline(line.trim().slice(2))}</li>`).join("")}</ul>`;
        }
        // A table block: every line starts with "|" (see _settingsDeviceRows). Put before
        // the bold-title check, because a table's first line is its header row.
        if (lines.every((line) => line.trim().startsWith("|"))) {
          const rows = lines.map((line) =>
            line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim())
          );
          // Row 1 after the header is the alignment row (--- / :---:); it holds no text.
          const separator = rows[1]?.length && rows[1].every((cell) => /^:?-{3,}:?$/.test(cell));
          const head = rows[0] || [];
          const body = rows.slice(separator ? 2 : 1);
          return `<div class="settings-table"><table><thead><tr>${head.map((cell) => `<th>${inline(cell)}</th>`).join("")}</tr></thead><tbody>${body.map((cells) => `<tr>${cells.map((cell) => `<td>${inline(cell)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
        }
        return `<p>${lines.map(inline).join("<br>")}</p>`;
      })
      .join("");
  }

  _settingsInline(raw) {
    return this._esc(raw)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  }

  // The account table is worded here, not by the backend: the options flow runs in the
  // system language, while this dialog follows the UI language. The flow sends one row
  // of tokens per mower (device_table), so both tables always describe the same mower.
  _settingsDeviceRows(encoded) {
    let rows;
    try {
      rows = JSON.parse(encoded || "[]");
    } catch (_error) {
      return "";
    }
    if (!Array.isArray(rows) || !rows.length) return "";
    const fallbacks = {
      device_name: "Device", cloud_support: "Cloud Support", local_access: "Local Access",
      iot_status: "IoT Status", lan_status: "LAN Status", connection_status: "Connection Status",
      availability: "Availability", supported: "Supported", unsupported: "Unsupported",
      local_on: "Enabled", local_off: "Disabled", online: "Online", offline: "Offline",
      lan_available: "Available", lan_unavailable: "Unavailable", connected: "Connected",
      lan_unreachable: "Unreachable", lan_subnet_mismatch: "Subnet mismatch",
      disconnected: "Disconnected", failed: "Failed", yes: "Yes", no: "No", unknown: "Unknown",
    };
    const word = (key) => this._settingsT(`options.device_status.${key}`) || fallbacks[key] || key;
    const tokens = {
      support: { yes: "supported", no: "unsupported", unknown: "unknown" },
      access: { on: "local_on", off: "local_off", unknown: "unknown" },
      iot: { online: "online", offline: "offline", unknown: "unknown" },
      lan: { available: "lan_available", unavailable: "lan_unavailable", unreachable: "lan_unreachable", subnet_mismatch: "lan_subnet_mismatch", unknown: "unknown" },
      conn: { connected: "connected", disconnected: "disconnected", failed: "failed", unknown: "unknown" },
      avail: { yes: "yes", no: "no", unknown: "unknown" },
    };
    const columns = [
      ["device_name", null],
      ["cloud_support", "support"],
      ["local_access", "access"],
      ["iot_status", "iot"],
      ["lan_status", "lan"],
      ["connection_status", "conn"],
      ["availability", "avail"],
    ];
    // A name cannot break the row: no pipes, no line breaks.
    const cell = (value) => String(value ?? "").replace(/\|/g, "/").replace(/\s+/g, " ").trim();
    const line = (cells) => `| ${cells.join(" | ")} |`;
    return [
      line(columns.map(([label]) => cell(word(label)))),
      line(columns.map(() => "---")),
      ...rows.map((row) => line(columns.map(([, key]) =>
        key ? cell(word(tokens[key][row[key]] || "unknown")) : cell(row.name)
      ))),
    ].join("\n");
  }

  async _settingsEntryId() {
    const entries = await this._hass.callWS({ type: "config_entries/get", domain: "mammotion" });
    const list = Array.isArray(entries) ? entries : [];
    const entry = list.find((item) => item?.state === "loaded") || list[0];
    return entry?.entry_id || "";
  }

  async _openSettingsDialog(startStep = "") {
    if (typeof this._hass?.callApi !== "function" || typeof this._hass?.callWS !== "function") return;
    if (this._settingsBusy) return;
    await this._closeSettingsDialog();
    // Dialog session id: closing while a request is in flight bumps it, so the stale
    // response or error must not re-open the dialog, draw over the next session or clear
    // the next session's busy flag.
    const seq = (this._settingsDialogSeq || 0) + 1;
    this._settingsDialogSeq = seq;
    this._settingsFlowKind = "options";
    this._settingsFlowCategory = "options";
    this._settingsBusy = true;
    this._settingsFormValues = null;
    this._renderSettingsDialog({ loading: true });
    try {
      await this._settingsTranslations();
      if (this._settingsDialogSeq !== seq) return;
      const entryId = await this._settingsEntryId();
      if (this._settingsDialogSeq !== seq) return;
      if (!entryId) throw new Error("no entry");
      let step = await this._hass.callApi("POST", "config/config_entries/options/flow", { handler: entryId });
      if (this._settingsDialogSeq !== seq) {
        // Closed while the flow was being created: abort it so it does not linger in HA.
        const orphanId = step?.flow_id;
        if (orphanId) {
          try {
            await this._hass.callApi("DELETE", `config/config_entries/options/flow/${orphanId}`);
          } catch (_error) {
            // Already gone.
          }
        }
        return;
      }
      // Remember the flow as soon as it exists: closing during the step below can then abort it.
      this._settingsStep = step;
      // The switch dialog's cog goes straight to the connection step.
      if (startStep && step?.type === "menu" && (step.menu_options || []).includes(startStep)) {
        step = await this._hass.callApi("POST", `config/config_entries/options/flow/${step.flow_id}`, { next_step_id: startStep });
        if (this._settingsDialogSeq !== seq) return;
        this._settingsStep = step;
      }
      this._renderSettingsDialog({ step });
    } catch (error) {
      if (this._settingsDialogSeq !== seq) return;
      console.error("Mammotion settings flow failed", error);
      this._renderSettingsDialog({ failed: true });
    } finally {
      if (this._settingsDialogSeq === seq) this._settingsBusy = false;
    }
  }

  async _settingsSubmit(userInput) {
    const step = this._settingsStep;
    if (!step?.flow_id || this._settingsBusy) return;
    const kind = this._settingsFlowKind === "config" ? "config" : "options";
    const seq = this._settingsDialogSeq;
    this._settingsBusy = true;
    this._renderSettingsDialog({ step, loading: true });
    try {
      const next = await this._hass.callApi("POST", `${this._flowApiBase(kind)}/${step.flow_id}`, userInput);
      if (this._settingsDialogSeq !== seq) return;
      if (kind === "config") {
        this._handleReauthPickerResult(step, next);
        return;
      }
      // Finished without a message (e.g. the mode was switched): just close.
      if (next?.type === "create_entry") {
        this._settingsStep = null;
        this._closeSettingsDialog();
        return;
      }
      this._settingsStep = next?.type === "abort" ? null : next;
      // A new step starts from its own defaults (e.g. Local again after a blocked switch).
      this._settingsFormValues = null;
      this._renderSettingsDialog({ step: next });
    } catch (error) {
      // The dialog was closed while the request ran (its flow was aborted): drop the error.
      if (this._settingsDialogSeq !== seq) return;
      console.error("Mammotion settings step failed", error);
      const fieldErrors = kind === "config" ? error?.body?.errors : null;
      if (fieldErrors && typeof fieldErrors === "object" && !Array.isArray(fieldErrors)) {
        // HA rejected the form before the step ran (e.g. nothing picked yet).
        this._renderSettingsDialog({ step: { ...step, errors: fieldErrors } });
      } else {
        this._renderSettingsDialog({ step, failed: true });
      }
    } finally {
      if (this._settingsDialogSeq === seq) this._settingsBusy = false;
    }
  }

  async _closeSettingsDialog() {
    const flowId = this._settingsStep?.flow_id;
    const kind = this._settingsFlowKind === "config" ? "config" : "options";
    const wasReauthPicker = Boolean(this._reauthPickerFlowId);
    // Invalidate in-flight open/submit requests so a later response cannot re-open the
    // dialog (or show an error) after it was closed.
    this._settingsDialogSeq = (this._settingsDialogSeq || 0) + 1;
    this._settingsBusy = false;
    this._settingsStep = null;
    this._settingsFlowKind = "options";
    this._settingsFlowCategory = "options";
    this._reauthPickerFlowId = "";
    this.querySelector(".settings-backdrop")?.remove();
    // An unfinished flow would otherwise stay open in HA until it times out.
    if (flowId) {
      try {
        await this._hass.callApi("DELETE", `${this._flowApiBase(kind)}/${flowId}`);
      } catch (_error) {
        // Already finished or gone.
      }
    }
    if (wasReauthPicker) {
      // The re-login picker was closed without a choice: its flow is gone too, so
      // the panel goes back to the sign-in prompt.
      this._reauthPickerRequested?.delete(flowId);
      this._setReauthPhase("");
      this._refreshReauthFlows();
    }
  }

  _settingsFormFieldsHtml(step) {
    // Select fields become radios (connection mode). The mower picker also opens here
    // when no mower has a LAN address, so its IPv4 text fields must render too.
    const category = this._flowCategory();
    return (step.data_schema || []).map((field) => {
      const label = this._settingsT(`${category}.step.${step.step_id}.data.${field.name}`) || field.name;
      const current = this._settingsFormValues?.[field.name] ?? field.default ?? "";
      // A text selector serializes as {text: {...}} and the config may be an empty object.
      if (field?.selector && Object.prototype.hasOwnProperty.call(field.selector, "text")) {
        // Same helper line the native HA dialog shows under the field (data_description),
        // e.g. the Docker hint for the HA LAN IP on the mower picker.
        const hint = this._settingsT(`${category}.step.${step.step_id}.data_description.${field.name}`);
        const hintHtml = hint ? `<small class="settings-hint">${this._esc(hint)}</small>` : "";
        return `<label class="settings-field settings-text"><span>${this._esc(label)}</span><input type="text" name="${this._esc(field.name)}" value="${this._esc(current)}" autocomplete="off"${field.required ? " required" : ""}>${hintHtml}</label>`;
      }
      const select = field?.selector?.select;
      if (!select) return "";
      const translationKey = select.translation_key || field.name;
      const options = (select.options || []).map((option) => {
        const value = typeof option === "object" ? option.value : option;
        const text =
          this._settingsT(`selector.${translationKey}.options.${value}`) ||
          (typeof option === "object" ? option.label : "") ||
          String(value);
        // The picker marks mowers that cannot be selected (e.g. Local Access off).
        const blocked = typeof option === "object" && option.disabled;
        return `<label class="settings-radio"><input type="radio" name="${this._esc(field.name)}" value="${this._esc(value)}"${String(value) === String(current) ? " checked" : ""}${blocked ? " disabled" : ""}><span>${this._esc(text)}</span></label>`;
      }).join("");
      return `<fieldset class="settings-field"><legend>${this._esc(label)}</legend>${options}</fieldset>`;
    }).join("");
  }

  _renderSettingsDialog({ step = null, loading = false, failed = false } = {}) {
    let backdrop = this.querySelector(".settings-backdrop");
    if (!backdrop) {
      backdrop = document.createElement("div");
      backdrop.className = "settings-backdrop";
      backdrop.addEventListener("click", (event) => {
        if (event.target === backdrop) this._closeSettingsDialog();
      });
      this.appendChild(backdrop);
    }
    const placeholders = { ...(step?.description_placeholders || {}) };
    // The flow's own table is worded in the system language; replace it with this
    // dialog's translation of the same rows so the list follows the UI language.
    const deviceRows = this._settingsDeviceRows(placeholders.device_table);
    if (deviceRows) placeholders.device_rows = deviceRows;
    const closeLabel = this._esc(this._reportText("close"));
    const category = this._flowCategory();
    let title = this._reportText("settings_title");
    let body = "";
    let actions = "";
    if (!step) {
      body = `<p class="settings-note">${this._esc(this._reportText(failed ? "settings_failed" : "settings_loading"))}</p>`;
    } else if (step.type === "menu") {
      const base = `${category}.step.${step.step_id}`;
      title = this._settingsT(`${base}.title`, placeholders) || title;
      const description = this._settingsT(`${base}.description`, placeholders);
      const options = Array.isArray(step.menu_options) ? step.menu_options : Object.keys(step.menu_options || {});
      body = `${this._settingsMarkdown(description)}<div class="settings-menu">${options.map((option) => `
        <button type="button" data-settings-menu="${this._esc(option)}"${loading ? " disabled" : ""}>
          <span>${this._esc(this._settingsT(`${base}.menu_options.${option}`) || option)}</span>
          <ha-icon icon="mdi:chevron-right"></ha-icon>
        </button>`).join("")}</div>`;
    } else if (step.type === "form") {
      const base = `${category}.step.${step.step_id}`;
      title = this._settingsT(`${base}.title`, placeholders) || title;
      const errors = Object.values(step.errors || {})
        .map((item) => {
          const key = Array.isArray(item) ? item[0] : item;
          return this._settingsT(`${category}.error.${key}`, placeholders) || String(key ?? "");
        });
      const description = this._settingsT(`${base}.description`, placeholders);
      body = `${errors.map((text) => `<p class="settings-error">${this._esc(text)}</p>`).join("")}
        ${this._settingsMarkdown(description)}
        <form class="settings-form">${this._settingsFormFieldsHtml(step)}</form>`;
      const submit = this._settingsT(`${base}.submit`) || this._reportText("settings_submit");
      // The account mowers page only shows information: one Close button, no Cancel.
      // Closing ends the flow without saving anything.
      if (String(step.step_id || "").startsWith("local_access")) {
        actions = `<div class="settings-actions"><button type="button" class="primary" data-settings-close>${this._esc(submit || closeLabel)}</button></div>`;
      } else actions = `<div class="settings-actions">
        <button type="button" class="secondary" data-settings-close>${this._esc(this._reportText("switch_cancel"))}</button>
        <button type="button" class="primary" data-settings-submit${loading ? " disabled" : ""}>${this._esc(loading ? this._reportText("settings_loading") : submit)}</button>
      </div>`;
    } else if (step.type === "abort") {
      const text = this._settingsT(`${category}.abort.${step.reason}`, placeholders) || String(step.reason || "");
      body = this._settingsMarkdown(text);
      actions = `<div class="settings-actions"><button type="button" class="primary" data-settings-close>${closeLabel}</button></div>`;
    } else {
      body = `<p class="settings-note">${this._esc(this._reportText("settings_failed"))}</p>`;
    }
    if (failed && step) {
      body = `<p class="settings-error">${this._esc(this._reportText("settings_failed"))}</p>${body}`;
    }
    // The mower picker gets the same refresh button as the native "Choose your mower"
    // dialog: it re-queries the account mowers and the Local Access switch.
    const refreshLabel = this._esc(this._reportText("refresh_bound_devices"));
    const refreshButton = step?.type === "form" && step.step_id === "local_device"
      ? `<button type="button" class="settings-close settings-refresh" data-settings-refresh aria-label="${refreshLabel}" title="${refreshLabel}"${loading ? " disabled" : ""}>
            <ha-icon icon="mdi:refresh"></ha-icon>
          </button>`
      : "";
    backdrop.innerHTML = `
      <section class="settings-dialog${body.includes("settings-table") ? " is-wide" : ""}" role="dialog" aria-modal="true" aria-label="${this._esc(title)}">
        <div class="settings-head">
          <strong>${this._esc(title)}</strong>
          <div class="settings-head-actions">
          ${refreshButton}
          <button type="button" class="settings-close" data-settings-close aria-label="${closeLabel}">
            <ha-icon icon="mdi:close"></ha-icon>
          </button>
          </div>
        </div>
        <div class="settings-body">${body}</div>
        ${actions}
      </section>`;
    backdrop.querySelectorAll("[data-settings-close]").forEach((button) => {
      button.addEventListener("click", () => this._closeSettingsDialog());
    });
    backdrop.querySelectorAll("[data-settings-menu]").forEach((button) => {
      button.addEventListener("click", () => this._settingsSubmit({ next_step_id: button.dataset.settingsMenu }));
    });
    const form = backdrop.querySelector(".settings-form");
    form?.addEventListener("change", (event) => {
      const input = event.target;
      if (input?.name) {
        this._settingsFormValues ||= {};
        this._settingsFormValues[input.name] = input.value;
      }
    });
    form?.addEventListener("submit", (event) => event.preventDefault());
    backdrop.querySelector("[data-settings-submit]")?.addEventListener("click", () => {
      const data = {};
      // Radios plus the picker's IPv4 text fields; an empty optional field is sent as "".
      form?.querySelectorAll("input[type=radio]:checked, input[type=text]").forEach((input) => {
        data[input.name] = input.value;
      });
      // Keep the choice while the next step loads; clearing it here redrew the
      // form on its default (the current mode) and the radio jumped back.
      this._settingsFormValues = data;
      this._settingsSubmit(data);
    });
    backdrop.querySelector("[data-settings-refresh]")?.addEventListener("click", () => {
      // Same payload as the native dialog's refresh (mammotion-flow-refresh.js): the
      // backend schema accepts only the flag and the typed HA client IP, then redraws
      // the picker with a fresh device list.
      const clientIp = form?.querySelector("input[name='local_client_ip']")?.value ?? "";
      this._settingsSubmit({ refresh_bound_devices: true, local_client_ip: clientIp });
    });
  }

  // Shows the account's current mode on the settings button, e.g. "Connection settings (Local mode)".
  _syncConnectionSettingsButton(mode) {
    const button = this.querySelector("[data-device-switch-settings]");
    if (!button) return;
    const modeText = this._reportText(mode === "cloud" ? "connection_mode_cloud" : "connection_mode_local");
    const label = `${this._reportText("connection_settings")} (${modeText})`;
    button.title = label;
    button.setAttribute("aria-label", label);
  }

  _syncDeviceSwitchRefresh(visible) {
    const button = this.querySelector("[data-device-switch-refresh]");
    if (!button) return;
    button.hidden = !visible;
  }

  async _refreshCloudDeviceSwitchList() {
    if (this._deviceSwitchMode !== "cloud") return;
    const overlay = this.querySelector(".device-switch-overlay");
    const button = overlay?.querySelector("[data-device-switch-refresh]");
    const status = overlay?.querySelector(".device-switch-status");
    if (!this._hass?.fetchWithAuth || button?.disabled) return;
    button.disabled = true;
    if (status) status.textContent = this._reportText("refreshing_devices");
    try {
      const response = await this._panelFetch(
        "/api/mammotion/panel/cloud_status/refresh",
        { method: "POST" }
      );
      if (response.status === 202) {
        // Another refresh is still running. The body is only a message; applying it
        // would wipe every row's status, so say so and keep the current list.
        if (status) status.textContent = this._reportText("refresh_devices_busy");
        return;
      }
      if (!response.ok) throw new Error(String(response.status));
      const payload = await response.json();
      this._applyCloudSwitchStatusPayload(payload);
      const added = (payload.added_device_ids || []).map((id) => String(id));
      // Reload even when the server reports no added ids: a previous refresh may have
      // registered the device but failed while notifying a platform, so the registry
      // changed without being reported here (DCM-4824).
      await this._loadRegistry();
      if (this._deviceSwitchMode !== "cloud") return;
      let groups = this._groups();
      // A mower bound after setup is not in the panel until HA finishes
      // registering its entities. Wait for that registry update before drawing.
      if (added.length) {
        for (let attempt = 0; attempt < 8 && this._deviceSwitchMode === "cloud"; attempt += 1) {
          await this._loadRegistry();
          if (this._deviceSwitchMode !== "cloud") return;
          groups = this._groups();
          const known = new Set(groups.map((group) => this._mowerDeviceId(group)));
          if (added.every((id) => known.has(id))) break;
          await new Promise((resolve) => window.setTimeout(resolve, 400));
        }
      }
      if (this._deviceSwitchMode !== "cloud") return;
      this._renderCloudDeviceSwitchRows(groups);
      // A disabled row for an offline mower still counts: the account is not empty then.
      if (status) {
        status.textContent = this.querySelector(".device-switch-list")?.children.length
          ? ""
          : this._reportText("no_devices_found");
      }
    } catch (error) {
      if (status) status.textContent = this._reportText("refresh_devices_failed");
      console.error("Mammotion cloud device refresh failed", error);
    } finally {
      if (button) button.disabled = false;
    }
  }

  async _refreshLocalDeviceSwitchList() {
    if (this._deviceSwitchMode !== "local") return;
    const overlay = this.querySelector(".device-switch-overlay");
    const button = overlay?.querySelector("[data-device-switch-refresh]");
    const status = overlay?.querySelector(".device-switch-status");
    const list = overlay?.querySelector(".device-switch-list");
    if (!this._hass?.fetchWithAuth || button?.disabled) return;
    button.disabled = true;
    if (status) status.textContent = this._reportText("refreshing_devices");
    try {
      const response = await this._panelFetch(this._panelLocalDevicesApiUrl(false, true));
      if (!response.ok) throw new Error(String(response.status));
      const payload = await response.json();
      this._deviceSwitchPayload = payload;
      this._panelLocalDevicesCache = payload;
      this._syncHaDeviceLink(overlay, payload);
      const devices = this._deviceSwitchVisibleRows(
        payload.devices || payload.candidates || []
      );
      this._panelLocalCandidateCount = payload.stale ? 0 : devices.length;
      if (payload.stale || !devices.length) {
        if (list) list.innerHTML = "";
        if (status) status.textContent = this._reportText("no_devices_found");
        return;
      }
      if (status) status.textContent = "";
      this._renderDeviceSwitchRows(devices);
    } catch (error) {
      // If the query fails, keep the previous list and only report that this refresh did not succeed.
      if (status) status.textContent = this._reportText("refresh_devices_failed");
      console.error("Mammotion bound device refresh failed", error);
    } finally {
      if (button) button.disabled = false;
    }
  }

  async _openDeviceSwitchDialog() {
    if (!this._showDeviceSwitchControl()) return;
    if (!this._usesLocalDeviceSwitch()) {
      this._openCloudDeviceSwitchDialog();
      return;
    }
    if (!this._hass?.fetchWithAuth) return;
    this._deviceSwitchMode = "local";
    const overlay = this._ensureDeviceSwitchOverlay();
    this._syncConnectionSettingsButton("local");
    this._syncDeviceSwitchRefresh(true);
    this._setDeviceSwitchTitle(this._reportText("select_local_device"));
    this._syncDeviceSwitchModeTag("local");
    const status = overlay.querySelector(".device-switch-status");
    const list = overlay.querySelector(".device-switch-list");
    this._presentDeviceSwitchOverlay(overlay);
    status.textContent = "";
    this._deviceSwitchSelectedKey = null;

    const cached = this._panelLocalDevicesCache;
    const cachedDevices = this._deviceSwitchVisibleRows(
      cached?.devices || cached?.candidates || []
    );
    if (cachedDevices.length && !cached.stale) {
      this._deviceSwitchPayload = cached;
      this._syncHaDeviceLink(overlay, cached);
      this._renderDeviceSwitchRows(cachedDevices);
    } else {
      list.innerHTML = "";
    }

    try {
      const response = await this._panelFetch(this._panelLocalDevicesApiUrl(false));
      if (!response.ok) throw new Error(String(response.status));
      const payload = await response.json();
      this._deviceSwitchPayload = payload;
      this._panelLocalDevicesCache = payload;
      this._syncHaDeviceLink(overlay, payload);
      const devices = this._deviceSwitchVisibleRows(
        payload.devices || payload.candidates || []
      );
      if (payload.stale) {
        list.innerHTML = "";
        status.textContent = this._reportText("no_devices_found");
        return;
      }
      if (!devices.length) {
        list.innerHTML = "";
        status.textContent = this._reportText("no_devices_found");
        return;
      }
      status.textContent = "";
      this._renderDeviceSwitchRows(devices);
    } catch (error) {
      if (!cachedDevices.length) {
        status.textContent = this._reportText("no_devices_found");
      }
      console.error("Mammotion device list failed", error);
    }
  }

  async _confirmDeviceSwitch() {
    if (this._deviceSwitchMode === "cloud") {
      if (!this._deviceSwitchConfirmEnabled()) return;
      this._confirmCloudDeviceSwitch();
      return;
    }
    if (!this._deviceSwitchConfirmEnabled()) return;
    const payload = this._deviceSwitchPayload;
    const key = this._deviceSwitchSelectedKey;
    if (!payload || !key) return;
    const devices = payload.devices || payload.candidates || [];
    const item = devices.find((candidate) => candidate.key === key);
    if (!item || item.device_unbound) return;
    if (String(item.model_support || "unknown") !== "yes") return;
    const row = [...this.querySelectorAll(".device-switch-option")].find(
      (element) => element.dataset.deviceKey === key
    );
    // Same resolution as the row itself, so a cleared field asks for an IP instead of
    // quietly reconnecting to the address the dialog opened with.
    const host = this._getDeviceSwitchRowHost(row, item);
    if (!host) {
      alert(this._reportText("ip_lan_required"));
      return;
    }
    const groups = this._groups();
    const existing = groups.find((group) => group.id === item.device_id);
    if (existing && payload.connection_mode !== "local") {
      this._selected = existing.id;
      this._rememberCloudSelection(existing.id);
      this._closeDeviceSwitchDialog();
      if (this._renderedDevice !== this._selected) this._resetDeviceView(this._selected);
      this._render();
      return;
    }
    if (item.selected && !this._deviceSwitchReconnectsCurrent(item, host)) {
      this._closeDeviceSwitchDialog();
      return;
    }
    const confirm = this.querySelector("[data-device-switch-confirm]");
    const confirmLabel = confirm?.textContent || "";
    if (confirm) {
      confirm.dataset.deviceSwitchBusy = "1";
      confirm.disabled = true;
      confirm.textContent = this._reportText("probing_lan");
    }
    const deviceHosts = [...this.querySelectorAll(".device-switch-option")]
      .map((row) => {
        const rowKey = row.dataset.deviceKey;
        const ipInput = row.querySelector(".device-switch-ip");
        return {
          key: rowKey,
          host: String(
            (rowKey && this._deviceSwitchHostOverrides[rowKey]) ||
              ipInput?.value ||
              ""
          ).trim(),
        };
      })
      .filter((entry) => entry.key && entry.host);
    try {
      await this._hass.callService("mammotion", "switch_local_device", {
        key,
        entry_id: payload.entry_id,
        host,
        devices: deviceHosts,
      });
      this._closeDeviceSwitchDialog();
      this._panelLocalCandidateCount = await this._fetchPanelLocalCandidateCount();
      await this._loadRegistry();
      const haGroupId = this._groupIdForCloudDeviceId(item.device_id);
      this._selected = haGroupId;
      this._resetDeviceView(haGroupId);
      this._updateSelection();
      this._render();
    } catch (error) {
      const code = error?.message || String(error);
      const friendly = this._reportText(code);
      alert(friendly !== code ? friendly : await this._localizedServiceError(error));
    } finally {
      if (confirm) {
        delete confirm.dataset.deviceSwitchBusy;
        confirm.textContent = confirmLabel || this._reportText("switch_confirm");
        this._syncDeviceSwitchConfirmButton();
      }
    }
  }

  _resetDeviceView(deviceId) {
    this._renderedDevice = deviceId;
    this._cancelMapViewAnimation();
    this._mapInstance?.remove();
    this._mapInstance = null;
    this._mapView = null;
    this._mapFitView = null;
    this._mapTrail = null;
    this._mapGuideEndpoints = null;
    this._mapInteracting = false;
    this._mapRenderPending = false;
    this._mapPointers?.clear();
    this._mapDragStart = null;
    this._mapPinchStart = null;
    this._trailDirty = false;
    this._trailSaveTs = null;
    this._lawnMapRevision = null;
    this._lawnMapData = null;
    this._lawnMapRequested = false;
    this._mapRenderSignature = null;
    this._lawnMapContentToken = 0;
    this._lawnMapRenderedToken = -1;
    this._lawnMapRequestToken = (this._lawnMapRequestToken || 0) + 1;
    this._reportRequestToken = (this._reportRequestToken || 0) + 1;
    this._reportUrl = null;
    this._reportHistoryOpen = false;
    this._reportHistoryItems = null;
    this._reportHistoryStamp = "";
    this._reportHistoryHasMore = false;
    this._reportHistoryLoading = false;
    this._recentDeviceErrors = [];
    this._topCardResizeObserver?.disconnect();
    this._topCardResizeTarget = null;
    this._slotHtml = {};
    this.replaceChildren();
  }

  // Runs on the first render after the account page, before that render decides whether to
  // rebuild the device view. Clearing _renderedDevice makes _render() call _resetDeviceView()
  // again, which drops the map, the report list and every map token. _cloudFocusRequestedId
  // is not part of _resetDeviceView(), so it is cleared here or cloud_focus would never be
  // requested for this mower again.
  _discardStaleDeviceCaches() {
    this._renderedDevice = null;
    this._cloudFocusRequestedId = "";
    this._lawnMapRequested = false;
    this._lawnMapFailures = 0;
  }

  _render() {
    // Signed out, or sign-in expired with the entry not loaded: the whole panel is the
    // account page (spec 4.4). The device data under it is stale or already cleared, so
    // nothing else is drawn until sign-in ends.
    const authKey = this._authPageKey();
    if (authKey) {
      this._renderAuthPage(authKey);
      return;
    }
    // Leaving the account page means sign-in just ended: either Log out was undone, or a
    // session that expired elsewhere (cloud 401, refused local ticket) was signed in again.
    // The config entry reloaded in the meantime and its coordinator starts empty, so the map,
    // the cloud_focus data (network, plans, job reports, device icon) and the report list
    // fetched before the account page are stale. Nothing would refetch them on its own: the
    // same mower is still selected, so the _resetDeviceView() below is skipped, while
    // _lawnMapRequested and _cloudFocusRequestedId keep both requests from being sent again.
    const leftAuthPage = Boolean(this._authPageRendered);
    this._authPageRendered = "";
    if (leftAuthPage) {
      this._discardStaleDeviceCaches();
      // Sign-in just ended: the entry reloads and its devices register again, so the
      // registry is empty for a while. Start the startup window here so the panel shows
      // the loading page instead of "no mower" during that reload. A fresh sign-in is a
      // new episode, so it also clears a window that was closed by its timeout.
      this._panelStartupClosed = false;
      this._panelStartupSince = Date.now();
      this._panelLocalCandidatesFresh = false;
      if (this._hass?.callWS) this._loadRegistry();
    }
    const groups = this._groups();
    this._updateSelection();
    if (this._renderedDevice !== this._selected) this._resetDeviceView(this._selected);

    const viewState = this._panelViewState(groups);
    if (viewState !== "ready") {
      if (this._mapInstance) {
        this._mapInstance.remove();
        this._mapInstance = null;
      }

      this._slotHtml = {};

      this._reportHistoryOpen = false;
      this.innerHTML = this._emptyPanelHtml(viewState);
      this.querySelector("[data-empty-cloud-refresh]")?.addEventListener("click", () => {
        if (this._isCloudIntegrationMode()) this._refreshEmptyCloudPanel();
        else this._refreshEmptyLocalPanel();
      });
      this.querySelector("[data-empty-settings]")?.addEventListener("click", () => {
        this._openSettingsDialog();
      });

      this._style();
      this._syncNavMenu();
      this._syncReauthDialog();
      // Only the startup wait polls: a real empty page has nothing to wait for.
      if (viewState === "loading" && this._panelStartupPending()) this._scheduleStartupPoll();
      return;
    }

    // Devices are on screen: end the startup window so a later empty registry answers at once.
    this._panelStartupSince = 0;
    this._panelStartupClosed = false;
    this._stopStartupPoll();

    const group =
      groups.find(
        (item) =>
          item.id === this._selected
      ) || groups[0];

    this._selected = group.id;

    // Drop legacy LAN link banners from older panel builds (shell reuse kept them in DOM).
    this.querySelector(".local-link-banner")?.remove();
    this.querySelector(".banner-slot")?.remove();

    const linkState = this._localWsLinkState(group);
    const onlineState = value(this._state(group, "online"));
    const isOffline = this._panelGroupOffline(group);
    const key = this._resolveHeroKey(group, { linkState, onlineState, isOffline });

    const presentation =
      this._statusPresentation(
        group,
        key,
        { linkState, isOffline, skeleton: Boolean(group.skeleton) }
      );

    let shell =
      this.querySelector("main");

    if (!shell) {
      this._slotHtml = {};

      this.innerHTML = `
        <main>

          <header class="header">

            <div class="header-main">
            ${this._navMenuButtonHtml()}
            <div class="identity">
              <div class="brand-line">
                <span class="brand-dot"></span>
                <small>MAMMOTION</small>
              </div>

              <div class="identity-title-row">
              <h1></h1>
                <button
                  type="button"
                  class="device-switch-btn"
                  data-device-switch
                  hidden
                  aria-label="Switch mower">
                  <ha-icon icon="mdi:swap-horizontal"></ha-icon>
                </button>
              </div>
              <p></p>
            </div>
            </div>

            <div class="header-right">
              <div class="header-meta">
                <div class="header-connection"></div>
                <div class="header-summary"></div>
              </div>

            </div>

          </header>

          <section class="top-grid">

            <div class="control-column">

              <section class="control-card">

                <div class="status-hero"></div>

                <div class="actions-slot"></div>

              </section>

            </div>

          <section class="map-wrap">

              <div class="map-heading">

                <div>
                  <strong class="map-title"></strong>
                </div>

                <div class="map-heading-tools">
                  <div class="map-mode" role="group" aria-label="Map style">
                    <button type="button" data-map-mode="standard"></button>
                    <button type="button" data-map-mode="texture"></button>
                  </div>
                </div>

              </div>

              <div id="leaflet-map"></div>

              <div class="map-toolbar">
              <button
                  type="button"
                  class="map-tool map-tool-focus"
                  data-map-focus
                  aria-label="Focus mower">
                  <ha-icon icon="mdi:crosshairs-gps"></ha-icon>
              </button>
                <div class="map-zoom-group">
                  <button
                    type="button"
                    class="map-tool"
                    data-map-zoom="in"
                    aria-label="Zoom in">
                    <ha-icon icon="mdi:plus"></ha-icon>
                  </button>
                  <button
                    type="button"
                    class="map-tool"
                    data-map-zoom="out"
                    aria-label="Zoom out">
                    <ha-icon icon="mdi:minus"></ha-icon>
                  </button>
                </div>
              </div>
              <div class="map-updated-time"></div>

            </section>

          </section>

          <section class="bottom-grid">

            <div class="schedule-slot"></div>

            <div class="reports-slot"></div>

          </section>

        </main>
      `;
    }

    this._deviceSelectorHtml = this._deviceSelector(groups);

    const nickname = this._appNickname(group);
    this.querySelector(".identity h1").textContent = nickname;

    const subtitle = this.querySelector(".identity p");
    if (subtitle) {
      const plate = this._devicePlate(group);
      const showPlate = Boolean(plate) && plate !== nickname;
      subtitle.textContent = showPlate ? plate : "";
      subtitle.hidden = !showPlate;
      subtitle.title = showPlate ? plate : "";
    }

    const deviceSwitchBtn = this.querySelector("[data-device-switch]");
    if (deviceSwitchBtn) {
      deviceSwitchBtn.hidden = !this._showDeviceSwitchControl();
      deviceSwitchBtn.setAttribute("aria-label", this._reportText("switch_device"));
    }

    this.querySelector(".map-title").textContent = this._reportText("lawn_map");
    this._syncMapRevision(group);
    const mapMode = this._mapMode || "standard";
    const textureAvailable = Boolean(this._lawnMapData?.texture?.data_uri);
    this.querySelectorAll("[data-map-mode]").forEach((button) => {
      const mode = button.dataset.mapMode;
      button.textContent = this._mapModeLabel(mode);
      button.classList.toggle("is-selected", mode === mapMode);
      button.setAttribute("aria-pressed", String(mode === mapMode));
      button.disabled = mode === "texture" && this._lawnMapData?.available && !textureAvailable;
    });

    this._fillIfChanged(
      ".header-summary",
      this._headerSummary(group)
    );

    this._fillIfChanged(
      ".header-connection",
      this._statusBar(group)
    );

    const errorEntity = group.entities.error_code;
    const parsedError = errorEntity ? Number(errorEntity.state) : 0;
    const localError = Number.isFinite(parsedError) ? parsedError : 0;
    const errorAttributes = errorEntity?.attributes || {};
    const recentDeviceEntries = errorAttributes.recent_history || [];
    this._recentDeviceErrors = recentDeviceEntries.filter((item) => item.kind !== "event").slice(0, 20);
    this._recentDeviceEvents = recentDeviceEntries.filter((item) => item.kind === "event").slice(0, 20);
    this._loadErrorDescriptions([
      ...this._recentDeviceErrors,
      ...this._recentDeviceEvents,
    ]);
    this._syncHistoryPanel();
    const latestError = localError ? {
      code: localError,
      timestamp: errorAttributes.timestamp,
      locales: errorAttributes.locales,
      implication: errorAttributes.implication,
      description: errorAttributes.description,
      solution: errorAttributes.solution,
    } : null;
    const { errorSignature, acknowledgementKey, acknowledgedSignature } =
      this._errorBannerState(group.id, latestError);
    let errorBanner = this.querySelector(".error-code-banner");
    if (latestError && errorSignature !== acknowledgedSignature) {
      const localizedError = this._localizedError(latestError);
      const chinese = reportLanguage(this._hass) === "zh";
      const code = chinese ? `（${this._esc(latestError.code)}）` : `(${this._esc(latestError.code)})`;
      if (!errorBanner) {
        errorBanner = document.createElement("div");
        errorBanner.className = "local-error-banner error-code-banner";
        this.querySelector("main")?.insertBefore(errorBanner, this.querySelector(".top-grid"));
      }
      errorBanner.className = "local-error-banner error-code-banner";
      errorBanner.innerHTML = `
        <ha-icon icon="mdi:alert-circle"></ha-icon>
        <span class="error-summary"><b>${this._esc(localizedError.implication || localizedError.description || this._reportText("unknown_error"))}</b> ${code}<br>${this._esc(localizedError.solution || this._reportText("no_advice"))}</span>
        <span class="error-acknowledge" aria-live="polite">${this._reportText("retry_after").replace("{seconds}", `<span class="error-countdown">${this._errorBannerSecondsLeft()}</span>`)}</span>`;
    } else {
      errorBanner?.remove();
    }

    const selfCheckEntity = this._state(group, "self_check_status");
    const selfCheckCode = Number(selfCheckEntity?.attributes?.raw_error_code ?? selfCheckEntity?.state);
    const selfCheckDescription = (SELF_CHECK_DESCRIPTIONS[reportLanguage(this._hass)] || SELF_CHECK_DESCRIPTIONS.en)[selfCheckCode];
    let selfCheckBanner = this.querySelector(".self-check-banner");
    if (selfCheckDescription && selfCheckCode !== 10) {
      if (!selfCheckBanner) {
        selfCheckBanner = document.createElement("div");
        selfCheckBanner.className = "local-error-banner self-check-banner";
        this.querySelector("main")?.insertBefore(selfCheckBanner, this.querySelector(".top-grid"));
      }
      selfCheckBanner.innerHTML = `<ha-icon icon="mdi:alert-outline"></ha-icon><span class="error-summary"><b>${this._esc(selfCheckDescription)}</b></span>`;
      if (errorBanner) errorBanner.after(selfCheckBanner);
    } else {
      selfCheckBanner?.remove();
    }

    let unboundBanner = this.querySelector(".device-unbound-banner");
    if (this._deviceUnbound(group)) {
      if (!unboundBanner) {
        unboundBanner = document.createElement("div");
        unboundBanner.className = "local-error-banner device-unbound-banner";
        this.querySelector("main")?.insertBefore(unboundBanner, this.querySelector(".top-grid"));
      }
      unboundBanner.innerHTML = `<ha-icon icon="mdi:link-off"></ha-icon><span class="error-summary"><b>${this._esc(this._reportText("device_unbound"))}</b></span>`;
    } else {
      unboundBanner?.remove();
    }

    const deviceIconUrl = this._deviceHeroImageUrl(
      group,
      !this._transportLayoutLocked(key) && (isOffline || linkState === "disconnected")
    );
    const fallbackDeviceIconUrl = this._deviceHeroFallbackImageUrl(
      group,
      !this._transportLayoutLocked(key) && (isOffline || linkState === "disconnected")
    );
    this._fillIfChanged(
      ".status-hero",
      `
        <div class="status-hero-inner tone-${presentation.tone}">

          <div class="status-hero-content">
          <div class="status-main">
            <div class="status-icon-wrap">
                <ha-icon icon="${ICONS[key] || "mdi:help-circle-outline"}"></ha-icon>
            </div>

            <div>
              <strong>
                ${presentation.title}
              </strong>
              </div>
            </div>

            ${deviceIconUrl
              ? `
                <div class="status-device-showcase">
                  <img
                    class="status-device-hero-img"
                    src="${this._esc(deviceIconUrl)}"
                    data-fallback-src="${this._esc(
                      fallbackDeviceIconUrl && fallbackDeviceIconUrl !== deviceIconUrl
                        ? fallbackDeviceIconUrl
                        : ""
                    )}"
                    alt="${this._esc(group.name || '')}"
                    draggable="false"
                  >
                </div>
              `
              : ""
            }
          </div>

          ${this._mode(key) === "active" ? this._job(group, key) : ""}

        </div>
      `
    );

    this.querySelector(".control-card")?.classList.toggle(
      "is-transport-hold",
      this._transportLayoutLocked(key)
    );

    this._fillIfChanged(
      ".actions-slot",
      this._actions(group, key)
    );
    this._rememberWorkAreaReserve();
    this._bindHeightWheels();

    this._fillIfChanged(
      ".reports-slot",
      this._reports(group)
    );
    this._syncReportHistory(group);

    this._fillIfChanged(
      ".schedule-slot",
      this._schedule(group)
    );
    this._placeScheduleMenu();

    this._syncReportViewer();

    this._syncMapToolbar(group);

    this._updateMap(group);

    this._style();
    this._lastLayoutStatusKey = key;
    this._syncTopCardHeights(key);
    this._syncNavMenu();
    this._syncReauthDialog();
  }

  // Cloud 401 and local ticket rejection already start HA reauth. Surface that
  // same flow here so the user does not have to open Settings first.
  _watchReauth() {
    if (this._reauthWatch || !this._hass?.connection?.subscribeMessage) return;
    this._reauthWatch = true;
    this._watchReauthProgressed();
    // "Signed out" is an entry state, not a flow: the reauth flow can be closed (its
    // dialog under Settings) while the entry stays signed out. Follow entry changes so
    // the page appears after Log out and goes away once the entry has reloaded.
    this._hass.connection.subscribeMessage(
      (event) => {
        const items = Array.isArray(event) ? event : [event];
        const mammotionItems = items.filter((item) => item?.entry?.domain === "mammotion");
        if (!mammotionItems.length) return;
        // The entry state drives the startup window: a reloading entry has no mower
        // devices in the registry yet, so the panel must not draw the empty page.
        this._noteEntryState(mammotionItems);
        this._refreshSignedOutState();
      },
      { type: "config_entries/subscribe" }
    ).then((unsubscribe) => {
      if (!this.isConnected) {
        unsubscribe();
        return;
      }
      this._authEntriesUnsub = unsubscribe;
    }).catch(() => {
      // Older HA without the subscription: flow events still refresh the state.
    });
    this._hass.connection.subscribeMessage(
      (event) => this._onReauthFlows(event),
      { type: "config_entries/flow/subscribe" }
    ).then((unsubscribe) => {
      if (!this.isConnected) {
        unsubscribe();
        return;
      }
      this._reauthUnsub = unsubscribe;
    }).catch(() => {
      this._reauthWatch = false;
    });
  }

  _onReauthFlows(event) {
    const items = Array.isArray(event) ? event : [event];
    if (!this._reauthFlows) this._reauthFlows = new Map();
    for (const item of items) {
      if (!item || typeof item !== "object") continue;
      if (item.type === "removed") {
        this._reauthFlows.delete(item.flow_id);
        continue;
      }
      const flow = item.flow || item;
      if (flow?.handler === "mammotion" && flow?.context?.source === "reauth" && flow.flow_id) {
        this._reauthFlows.set(flow.flow_id, flow);
      }
    }
    this._syncReauthDialog();
    this._refreshSignedOutState();
  }

  // After Log out the entry fails setup with this exact reason
  // (options_menu.LOGGED_OUT_REASON). Then the page says "not connected" instead of
  // "sign-in expired". Checked with or without a reauth flow: see _watchReauth.
  async _refreshSignedOutState() {
    if (!this._hass?.callWS) return;
    try {
      const entries = await this._hass.callWS({ type: "config_entries/get", domain: "mammotion" });
      const list = entries || [];
      const signedOutEntry = list.find((entry) => entry?.reason === "Signed out of the Mammotion account");
      this._reauthSignedOut = Boolean(signedOutEntry);
      // Reloading this entry starts a new sign-in flow when the old one was closed.
      this._authEntryId = signedOutEntry?.entry_id || "";
      this._syncReauthDialog();
    } catch (_error) {
      // Keep the last known state.
    }
  }

  _reauthFlowId() {
    return this._reauthFlows?.size ? this._reauthFlows.keys().next().value : "";
  }

  _reauthPhase() {
    try {
      return window.sessionStorage.getItem("mammotion-reauth-phase") || "";
    } catch (_error) {
      return "";
    }
  }

  _setReauthPhase(phase) {
    try {
      if (phase) window.sessionStorage.setItem("mammotion-reauth-phase", phase);
      else window.sessionStorage.removeItem("mammotion-reauth-phase");
      if (phase === "loading") {
        if (!window.sessionStorage.getItem("mammotion-reauth-loading-at")) {
          window.sessionStorage.setItem("mammotion-reauth-loading-at", String(Date.now()));
        }
      } else {
        window.sessionStorage.removeItem("mammotion-reauth-loading-at");
      }
    } catch (_error) {
      // The dialog still works for this page load if storage is blocked.
    }
  }

  // Which account page to show: "" for none, else "<prompt|loading>-<signed-out|expired>".
  _authPageKey() {
    const signedOut = Boolean(this._reauthSignedOut);
    // An open reauth flow means the token was rejected (cloud 401, local ticket refused).
    // A 401 from a panel API call shows the page even before Home Assistant has created
    // that flow, so a failed request never leaves the panel on stale data.
    const expired = !signedOut && (Boolean(this._reauthFlowId()) || Boolean(this._authExpired));
    if (!signedOut && !expired) return "";
    // Coming back without finishing login leaves the flow on the external step.
    // After the post-login checks would have finished, show the sign-in button again.
    if (this._reauthPhase() === "loading") {
      const started = Number(window.sessionStorage.getItem("mammotion-reauth-loading-at") || 0);
      // The mower picker stays on top until the user chooses: keep the loading page behind it.
      if (started && Date.now() - started > 20000 && !this._reauthPickerOpen()) this._setReauthPhase("");
    }
    const phase = this._reauthPhase() === "loading" ? "loading" : "prompt";
    return `${phase}-${signedOut ? "signed-out" : "expired"}`;
  }

  // Keeps the reauth bookkeeping and redraws when the account page changes. The page
  // replaced the old modal dialog, so there is nothing to dismiss: the panel stays on it
  // until sign-in ends.
  _syncReauthDialog() {
    // A modal from an older panel build can still be in the DOM.
    this.querySelector(".reauth-backdrop")?.remove();
    if (this._reauthFlowId()) {
      // Keep polling until this reauth flow finishes, including after a refresh.
      this._startReauthPoll();
    } else {
      this._reauthLoginOpened = false;
      this._stopReauthPoll();
      if (this._reauthPickerOpen()) this._closeReauthPicker();
      // The flow ends before the entry has reloaded. While the entry still reports
      // "signed out", keep the loading state instead of offering sign-in again.
      if (!this._reauthSignedOut) this._setReauthPhase("");
    }
    if (this._authPageKey() !== (this._authPageRendered || "")) this._render();
  }

  _renderAuthPage(key) {
    if (this._authPageRendered === key && this.querySelector(".auth-page")) {
      this._syncNavMenu();
      return;
    }
    if (this._mapInstance) {
      this._mapInstance.remove();
      this._mapInstance = null;
    }
    // The device view is rebuilt from scratch after sign-in.
    this._slotHtml = {};
    this._reportHistoryOpen = false;
    this._authPageRendered = key;
    const loading = key.startsWith("loading");
    const signedOut = key.endsWith("signed-out");
    const text = (name) => this._esc(this._reportText(name));
    const title = loading ? text("reauth_loading") : text(signedOut ? "signed_out_title" : "reauth_title");
    const body = loading ? "" : `<p>${text(signedOut ? "signed_out_body" : "reauth_body")}</p>`;
    const button = loading
      ? ""
      : `<button type="button" class="auth-page-button" data-reauth-login${this._reauthPreparing ? " disabled" : ""}>${text(signedOut ? "signed_out_button" : "reauth_button")}</button>`;
    const icon = loading ? "mdi:progress-clock" : "mdi:account-remove-outline";
    this.innerHTML = `
      ${this._navMenuButtonHtml("nav-menu-float")}
      <section class="auth-page" data-auth-page="${this._esc(key)}">
        <div class="auth-card">
          <header class="auth-card-head">
            <ha-icon icon="mdi:logout"></ha-icon>
            <strong>Mammotion Home Assistant</strong>
            <span class="auth-badge">${text(signedOut ? "signed_out_badge" : "reauth_badge")}</span>
          </header>
          <div class="auth-card-body" role="status" aria-live="polite">
            <ha-icon class="auth-icon${loading ? " is-loading" : ""}" icon="${icon}"></ha-icon>
            <strong>${title}</strong>
            ${body}
            ${button}
          </div>
        </div>
      </section>
    `;
    this._style();
    this._syncNavMenu();
  }

  _startReauthPoll() {
    if (this._reauthPoll) return;
    this._reauthPoll = window.setInterval(() => this._refreshReauthFlows(), 1000);
  }

  _stopReauthPoll() {
    if (!this._reauthPoll) return;
    window.clearInterval(this._reauthPoll);
    this._reauthPoll = null;
  }

  _stopReauthPopupWatch() {
    if (!this._reauthPopupTimer) return;
    window.clearInterval(this._reauthPopupTimer);
    this._reauthPopupTimer = null;
  }

  async _refreshReauthFlows() {
    if (typeof this._hass?.callWS !== "function") return;
    try {
      const flows = await this._hass.callWS({ type: "config_entries/flow/progress" });
      const next = new Map();
      for (const flow of flows || []) {
        if (flow?.handler === "mammotion" && flow?.context?.source === "reauth" && flow.flow_id) {
          next.set(flow.flow_id, flow);
        }
      }
      this._reauthFlows = next;
      this._syncReauthDialog();
      // Callback already moved PKCE to the creation step. Continue it if the
      // progressed event was missed, same as the integration dialog's fetch.
      for (const flow of next.values()) {
        if (flow.step_id === "creation") this._continueReauthFlow(flow.flow_id);
        // The login is done and the picker is waiting for a choice: open it, also
        // after a page reload mid-flow.
        else if (this._isReauthPickerStep(flow.step_id)) this._loadReauthPickerStep(flow.flow_id);
      }
    } catch (_error) {
      // Keep the dialog if the progress query fails.
    }
  }

  _watchReauthPopup() {
    this._stopReauthPopupWatch();
    this._reauthPopupTimer = window.setInterval(() => {
      let closed = false;
      try {
        closed = Boolean(this._reauthPopup?.closed);
      } catch (_error) {
        // A cross-origin login page can cut the window handle. Focus handles the return.
        return;
      }
      if (!closed) return;
      this._stopReauthPopupWatch();
      this._reauthPopup = null;
    }, 300);
  }

  _watchReauthProgressed() {
    if (this._reauthProgressUnsub || typeof this._hass?.connection?.subscribeEvents !== "function") return;
    this._reauthProgressUnsub = true;
    // Same signal as HA's external step: the OAuth callback stored the code and
    // the flow moved on. That is the "user came back" moment.
    this._hass.connection.subscribeEvents(
      (event) => {
        const flowId = event?.data?.flow_id;
        if (!flowId || !this._reauthFlows?.has(flowId)) return;
        this._continueReauthFlow(flowId);
      },
      "data_entry_flow_progressed"
    ).then((unsubscribe) => {
      if (!this.isConnected) {
        unsubscribe();
        this._reauthProgressUnsub = null;
        return;
      }
      this._reauthProgressUnsub = unsubscribe;
    }).catch(() => {
      this._reauthProgressUnsub = null;
    });
  }

  // Same header HA's own config flow dialog sends. The backend picks the OAuth
  // redirect_uri from it, so the authorize URL matches the address this browser uses.
  _flowRequestHeaders() {
    return { "HA-Frontend-Base": `${window.location.protocol}//${window.location.host}` };
  }

  async _continueReauthFlow(flowId) {
    if (!flowId || this._reauthContinued?.has(flowId)) return;
    if (!this._reauthContinued) this._reauthContinued = new Set();
    this._reauthContinued.add(flowId);
    this._setReauthPhase("loading");
    this._syncReauthDialog();
    let step = null;
    try {
      // GET is HA's fetchFlow: it runs the creation step (token + device load) and
      // returns the step that follows, the mower picker.
      if (typeof this._hass?.callApi === "function") {
        step = await this._hass.callApi("GET", `config/config_entries/flow/${flowId}`, undefined, this._flowRequestHeaders());
      }
    } catch (_error) {
      // The flow can already be gone, or the integration dialog is continuing it.
    }
    if (step?.type === "form" || step?.type === "menu") {
      this._openReauthPicker(step);
      return;
    }
    this._refreshReauthFlows();
  }

  // Steps of the re-login (reauth) config flow that ask for a mower. They use the same
  // dialog as add-integration ("Choose your mower").
  _isReauthPickerStep(stepId) {
    return ["local_device", "cloud_device", "local_scan_failed", "enter_manual_local"].includes(
      String(stepId || "")
    );
  }

  // True while the re-login picker is the dialog on screen.
  _reauthPickerOpen() {
    return Boolean(
      this._reauthPickerFlowId &&
        this._settingsStep?.flow_id === this._reauthPickerFlowId
    );
  }

  // Drops the picker dialog and its state without touching the flow (it already ended).
  _closeReauthPicker() {
    this._settingsStep = null;
    this._settingsFlowKind = "options";
    this._settingsFlowCategory = "options";
    this._reauthPickerFlowId = "";
    this.querySelector(".settings-backdrop")?.remove();
  }

  _handleReauthPickerResult(step, next) {
    // Validation errors and menu choices return the next form, e.g. a wrong IP.
    if (next?.type === "form" || next?.type === "menu") {
      this._settingsStep = next;
      this._settingsFormValues = null;
      this._renderSettingsDialog({ step: next });
      return;
    }
    // Aborted ("reauth_successful") or created: the flow is gone and the entry reloads.
    this._reauthPickerRequested?.delete(step.flow_id);
    this._closeReauthPicker();
    // Restart the loading timer for the reload that follows the pick.
    this._setReauthPhase("");
    this._setReauthPhase("loading");
    this._refreshSignedOutState();
    this._refreshReauthFlows();
  }

  // Fetches the current picker step once per flow (after a reload mid-flow).
  async _loadReauthPickerStep(flowId) {
    if (!flowId || typeof this._hass?.callApi !== "function") return;
    if (!this._reauthPickerRequested) this._reauthPickerRequested = new Set();
    if (this._reauthPickerRequested.has(flowId)) return;
    this._reauthPickerRequested.add(flowId);
    try {
      const step = await this._hass.callApi("GET", `config/config_entries/flow/${flowId}`, undefined, this._flowRequestHeaders());
      if (step?.type === "form" || step?.type === "menu") {
        await this._openReauthPicker(step);
      } else {
        this._reauthPickerRequested.delete(flowId);
      }
    } catch (_error) {
      // The flow can already be gone.
      this._reauthPickerRequested.delete(flowId);
    }
  }

  async _openReauthPicker(step) {
    if (!step?.flow_id) return;
    if (!this._reauthPickerRequested) this._reauthPickerRequested = new Set();
    this._reauthPickerRequested.add(step.flow_id);
    // The same step polled again: keep the dialog (and the typed IP) as it is.
    if (this._reauthPickerOpen() && this._settingsStep?.step_id === step.step_id) return;
    this._settingsBusy = false;
    this._settingsFlowKind = "config";
    this._settingsFlowCategory = "config";
    this._settingsFormValues = null;
    this._settingsStep = step;
    this._reauthPickerFlowId = step.flow_id;
    await this._settingsTranslations();
    this._renderSettingsDialog({ step });
  }

  _watchReauthReturn() {
    // A separate login window leaves this page visible, so visibility alone never
    // flips. Remember blur, and also a hidden state that already happened before
    // the listener was attached.
    this._reauthSawBlur = false;
    this._reauthSawHidden = document.visibilityState === "hidden";
    if (this._reauthReturnWatch) return;
    this._reauthReturnWatch = true;
    this._onReauthBlur = () => {
      this._reauthSawBlur = true;
    };
    this._onReauthVisible = () => {
      if (document.visibilityState === "hidden") {
        this._reauthSawHidden = true;
        return;
      }
      if (Date.now() < (this._reauthIgnoreReturnUntil || 0)) return;
      if (!this._reauthSawHidden && !this._reauthSawBlur) return;
      if (document.visibilityState !== "visible" && !document.hasFocus()) return;
      this._noteReauthReturn();
    };
    document.addEventListener("visibilitychange", this._onReauthVisible);
    window.addEventListener("blur", this._onReauthBlur);
    window.addEventListener("focus", this._onReauthVisible);
  }

  _stopReauthReturnWatch() {
    if (!this._reauthReturnWatch) return;
    document.removeEventListener("visibilitychange", this._onReauthVisible);
    window.removeEventListener("blur", this._onReauthBlur);
    window.removeEventListener("focus", this._onReauthVisible);
    this._onReauthVisible = null;
    this._onReauthBlur = null;
    this._reauthReturnWatch = false;
  }

  _noteReauthReturn() {
    if (this._reauthPhase() !== "away" && !this._reauthLoginOpened) return;
    // Same dialog: swap the sign-in prompt for the loading state. The progress
    // poll removes it once this reauth flow is actually gone.
    this._setReauthPhase("loading");
    this._reauthLoginOpened = false;
    this._reauthSawBlur = false;
    this._reauthSawHidden = false;
    this._syncReauthDialog();
    this._refreshReauthFlows();
  }

  _reauthErrorText(error) {
    const bodyMessage = error?.body?.message;
    if (typeof bodyMessage === "string" && bodyMessage) return bodyMessage;
    if (typeof error?.message === "string" && error.message) return error.message;
    if (typeof error?.error === "string" && error.error) return error.error;
    if (typeof error === "string") return error;
    return "";
  }

  async _openReauthLogin() {
    const flowId = this._reauthFlows?.size ? this._reauthFlows.keys().next().value : "";
    if (!flowId) {
      await this._restartReauthFlow();
      return;
    }
    if (typeof this._hass?.callApi !== "function") return;
    if (this._reauthPopup && !this._reauthPopup.closed) {
      this._reauthPopup.focus();
      return;
    }
    // Login already came back and PKCE is on the creation step. Continue it
    // instead of asking for another authorize URL.
    if (this._reauthFlows?.get(flowId)?.step_id === "creation") {
      this._continueReauthFlow(flowId);
      return;
    }
    try {
      // GET continues the in-progress reauth step and returns its authorize URL.
      const step = await this._hass.callApi("GET", `config/config_entries/flow/${flowId}`, undefined, this._flowRequestHeaders());
      const url = step?.url;
      if (step?.type !== "external" || !url) {
        this._refreshReauthFlows();
        return;
      }
      // Same opener as HA's external config step: a normal window, not a sized popup.
      // Loading starts when the callback progresses the flow, not when this page refocuses.
      this._reauthPopup = window.open(url);
      if (!this._reauthPopup) alert(this._reportText("reauth_popup_blocked"));
      else this._watchReauthPopup();
    } catch (error) {
      // Login already finished and the flow is gone. Close the dialog quietly.
      const missing = error?.status_code === 404 || this._reauthErrorText(error).toLowerCase().includes("invalid flow");
      if (missing) {
        this._reauthFlows?.delete(flowId);
        this._syncReauthDialog();
        return;
      }
      const text = this._reauthErrorText(error);
      if (text) alert(text);
    }
  }

  // Signed out but the reauth flow was closed (e.g. its dialog under Settings): reloading
  // the entry fails setup as auth again, which starts a new flow; then open its login.
  // This still runs within the click's user activation, so the login window opens.
  async _restartReauthFlow() {
    const entryId = this._authEntryId;
    if (!entryId || this._reauthPreparing || typeof this._hass?.callApi !== "function") return;
    this._reauthPreparing = true;
    this.querySelector("[data-reauth-login]")?.setAttribute("disabled", "");
    try {
      await this._hass.callApi("POST", `config/config_entries/entry/${entryId}/reload`);
      // HA starts the reauth flow right after setup fails; give it a moment to appear.
      for (let attempt = 0; attempt < 6 && !this._reauthFlowId(); attempt += 1) {
        await this._refreshReauthFlows();
        if (!this._reauthFlowId()) await new Promise((resolve) => window.setTimeout(resolve, 300));
      }
    } catch (_error) {
      // The button stays; the user can try again.
    } finally {
      this._reauthPreparing = false;
      this.querySelector("[data-reauth-login]")?.removeAttribute("disabled");
    }
    if (this._reauthFlowId()) this._openReauthLogin();
  }

  _ensureDelegation() {
    if (this._delegated) return;

    this._delegated = true;

    // These cards stay open until the click is outside them. The chip itself
    // still toggles, so this listener must not treat that click as outside.
    document.addEventListener("click", (event) => {
      const origin = event.target instanceof Element ? event.target : event.target?.parentElement;
      const network = this.querySelector(".network-details-popover");
      if (
        network &&
        !origin?.closest(".network-details-popover") &&
        !origin?.closest("button[data-network-details]")
      ) {
        network.remove();
      }
      const history = this.querySelector(".error-history-panel");
      if (
        history &&
        !origin?.closest(".error-history-panel") &&
        !origin?.closest("button[data-error-history]") &&
        !origin?.closest("button[data-event-history]")
      ) {
        history.remove();
      }
      const schedulePicker = this.querySelector("[data-schedule-picker].is-open");
      if (schedulePicker && !origin?.closest("[data-schedule-picker]")) {
        this._scheduleMenuOpen = false;
        schedulePicker.classList.remove("is-open");
        schedulePicker.querySelector("[data-schedule-toggle]")?.setAttribute("aria-expanded", "false");
      }
    }, true);

    this.addEventListener(
      "error",
      (event) => {
        const image = event.target;
        if (!(image instanceof HTMLImageElement) || !image.matches(".status-device-hero-img")) {
          return;
        }
        const fallback = image.dataset.fallbackSrc;
        if (fallback && image.getAttribute("src") !== fallback) {
          image.dataset.fallbackSrc = "";
          image.src = fallback;
          return;
        }
        image.hidden = true;
      },
      true
    );

    this.addEventListener(
      "click",
      async (event) => {
        const origin =
          event.target instanceof Element
            ? event.target
            : event.target?.parentElement;

        if (this._rejectUnboundControl(origin)) {
          event.preventDefault();
          event.stopPropagation();
          return;
        }

        const reauthLogin = origin?.closest("[data-reauth-login]");
        if (reauthLogin && this.contains(reauthLogin)) {
          event.preventDefault();
          event.stopPropagation();
          this._openReauthLogin();
          return;
        }

        const navMenu = origin?.closest("[data-nav-menu]");
        if (navMenu && this.contains(navMenu)) {
          event.preventDefault();
          event.stopPropagation();
          this.dispatchEvent(new CustomEvent("hass-toggle-menu", {
            bubbles: true,
            composed: true,
          }));
          return;
        }

        const selectAll = origin?.closest("button[data-work-area-all]");
        if (selectAll && this.contains(selectAll)) {
          event.preventDefault();
          event.stopPropagation();
          const section = selectAll.closest("[data-work-areas]");
          const inputs = [...section.querySelectorAll("input[data-work-area]")];
          if (!inputs.length) return;
          inputs.forEach(input => { input.checked = true; });
          this._updateWorkAreaSummary(section);
          const pending = (this._workParameterSave || Promise.resolve()).catch(() => {});
          this._workParameterSave = pending.then(() => this._hass.callService(
            "mammotion", "select_work_areas", {entity_id: selectAll.dataset.workAreaAll, areas: [selectAll.dataset.allAreasKey]}
          ));
          this._workParameterSave.catch(async (error) => { this._render(); alert(await this._localizedServiceError(error)); });
          return;
        }

        const workAreaToggle = origin?.closest("[data-work-area-toggle]");
        if (workAreaToggle && this.contains(workAreaToggle)) {
          const section = workAreaToggle.closest("[data-work-areas]");
          if (!section) return;
          const open = !section.classList.contains("is-open");
          section.classList.toggle("is-open", open);
          workAreaToggle.setAttribute("aria-expanded", String(open));
          this._workAreaExpanded ||= new Map();
          this._workAreaExpanded.set(section.dataset.workAreas, open);
          this._scheduleControlCardReflow(open);
          return;
        }

        const heightToggle = origin?.closest("[data-height-picker-toggle]");
        if (heightToggle && this.contains(heightToggle)) {
          const picker = heightToggle.closest("[data-height-picker]");
          if (!picker) return;
          const open = !picker.classList.contains("is-open");
          picker.classList.toggle("is-open", open);
          heightToggle.setAttribute("aria-expanded", String(open));
          this._heightPickerExpanded ||= new Map();
          this._heightPickerExpanded.set(picker.dataset.heightPicker, open);
          this._scheduleControlCardReflow(open);
          if (open) {
            const wheel = picker.querySelector("[data-height-wheel]");
            const selected = wheel?.querySelector(".height-wheel-option.is-selected");
            if (wheel && selected) {
              requestAnimationFrame(() => {
                this._heightWheelScrollToOption(wheel, selected, "auto");
              });
            }
          }
          return;
        }

        const heightOption = origin?.closest("[data-height-wheel-option]");
        if (heightOption && this.contains(heightOption)) {
          this._setHeightWheelValue(
            heightOption.closest("[data-height-wheel]"),
            Number(heightOption.dataset.heightWheelOption)
          );
          return;
        }

        const scheduleOption = origin?.closest("[data-schedule-option]");
        if (scheduleOption && this.contains(scheduleOption)) {
          event.preventDefault();
          this._scheduleMenuOpen = false;
          const picker = scheduleOption.closest("[data-schedule-picker]");
          picker?.classList.remove("is-open");
          picker?.querySelector("[data-schedule-toggle]")?.setAttribute("aria-expanded", "false");
          const groups = this._groups();
          const group = groups.find((item) => item.id === this._selected) || groups[0];
          if (group) this._select(group, scheduleOption.dataset.scheduleOption);
          return;
        }

        const scheduleToggle = origin?.closest("[data-schedule-toggle]");
        if (scheduleToggle && this.contains(scheduleToggle)) {
          event.preventDefault();
          const picker = scheduleToggle.closest("[data-schedule-picker]");
          const open = !picker?.classList.contains("is-open");
          this._scheduleMenuOpen = open;
          picker?.classList.toggle("is-open", open);
          scheduleToggle.setAttribute("aria-expanded", String(open));
          if (open) requestAnimationFrame(() => this._placeScheduleMenu());
          return;
        }

        const historyTrigger = origin?.closest("button[data-error-history]");
        if (historyTrigger && this.contains(historyTrigger)) {
          let panel = this.querySelector(".error-history-panel");
          if (panel) {
            panel.remove();
            return;
          }
          panel = document.createElement("section");
          panel.className = "error-history-panel";
          panel.dataset.historyKind = "error";
          const entries = (this._recentDeviceErrors || []).slice(0, 20);
          panel.innerHTML = this._errorHistoryHtml(entries);
          this._historyPopoverHost(historyTrigger)?.appendChild(panel);
          this._placeAnchoredPopover(panel, historyTrigger);
          this._loadErrorDescriptions(entries).then(() => {
            if (panel.isConnected) panel.innerHTML = this._errorHistoryHtml(entries);
          });
          return;
        }

        const eventHistoryTrigger = origin?.closest("button[data-event-history]");
        if (eventHistoryTrigger && this.contains(eventHistoryTrigger)) {
          let panel = this.querySelector(".error-history-panel");
          if (panel) {
            panel.remove();
            return;
          }
          panel = document.createElement("section");
          panel.className = "error-history-panel";
          panel.dataset.historyKind = "event";
          const entries = (this._recentDeviceEvents || []).slice(0, 20);
          panel.innerHTML = this._eventHistoryHtml(entries);
          this._historyPopoverHost(eventHistoryTrigger)?.appendChild(panel);
          this._placeAnchoredPopover(panel, eventHistoryTrigger);
          this._loadErrorDescriptions(entries).then(() => {
            if (panel.isConnected) this._syncHistoryPanel();
          });
          return;
        }

        if (origin?.closest("button[data-error-history-close]")) {
          this.querySelector(".error-history-panel")?.remove();
          return;
        }

        if (origin?.closest("button[data-event-history-close]")) {
          this.querySelector(".error-history-panel")?.remove();
          return;
        }

        const networkTrigger = origin?.closest("button[data-network-details]");
        if (networkTrigger && this.contains(networkTrigger)) {
          const kind = networkTrigger.dataset.networkDetails;
          const existing = this.querySelector(".network-details-popover");
          if (existing?.dataset.networkKind === kind) {
            existing.remove();
            return;
          }
          existing?.remove();
          const groups = this._groups();
          const group = groups.find((item) => item.id === this._selected) || groups[0];
          if (group) networkTrigger.insertAdjacentHTML(
            "afterend", this._networkDetails(group, kind)
          );
          this._placeAnchoredPopover(
            networkTrigger.parentElement?.querySelector(".network-details-popover"),
            networkTrigger
          );
          return;
        }

        if (origin?.closest("button[data-network-close]")) {
          this.querySelector(".network-details-popover")?.remove();
          return;
        }

        if (origin?.closest("[data-device-switch]")) {
          await this._openDeviceSwitchDialog();
          return;
        }

        if (origin?.closest("button[data-panel-settings]")) {
          await this._openSettingsDialog();
          return;
        }

        const endConfirm = origin?.closest("button[data-end-confirm]");
        if (endConfirm && this.contains(endConfirm)) {
          await this._confirmEndJob(endConfirm);
          return;
        }

        if (origin?.closest("button[data-end-cancel]") || origin?.classList.contains("job-confirm-backdrop")) {
          this.querySelector(".job-confirm-backdrop")?.remove();
          return;
        }

        const button =
          origin?.closest(
            "button[data-domain]"
          );

        const mapModeButton = origin?.closest("button[data-map-mode]");
        if (mapModeButton && this.contains(mapModeButton) && !mapModeButton.disabled) {
          const allowedModes = ["standard", "texture"];
          this._mapMode = allowedModes.includes(mapModeButton.dataset.mapMode)
            ? mapModeButton.dataset.mapMode
            : "standard";
          this._mapRenderSignature = null;
          this.querySelectorAll("[data-map-mode]").forEach((item) => {
            item.classList.toggle("is-selected", item.dataset.mapMode === this._mapMode);
            item.setAttribute("aria-pressed", String(item.dataset.mapMode === this._mapMode));
          });
          const groups = this._groups();
          const group = groups.find((item) => item.id === this._selected) || groups[0];
          if (group) this._updateMap(group);
          return;
        }

        const mapZoomButton = origin?.closest("button[data-map-zoom]");
        if (mapZoomButton && this.contains(mapZoomButton)) {
          this._zoomMapByStep(mapZoomButton.dataset.mapZoom === "in" ? 1 / 1.5 : 1.5);
          return;
        }

        const mapFocusButton = origin?.closest("button[data-map-focus]");
        if (mapFocusButton && this.contains(mapFocusButton)) {
          const focusGroups = this._groups();
          const focusGroup = focusGroups.find((item) => item.id === this._selected) || focusGroups[0];
          if (focusGroup) this._toggleMapFocus(focusGroup);
          return;
        }

        const mapLegendToggle = origin?.closest("[data-map-legend-toggle]");
        if (mapLegendToggle && this.contains(mapLegendToggle)) {
          event.preventDefault();
          event.stopPropagation();
          // The pointer release already flipped the legend for this press; keep keyboard
          // activation (which never fires a pointer event) on the click path.
          if (Date.now() - (this._mapLegendPointerToggleAt || 0) < 500) return;
          this._toggleMapLegend();
          return;
        }

        if (
          button &&
          this.contains(button)
        ) {
          if (button.disabled) return;

          if (button.classList.contains("danger")) {
            this._showEndJobConfirmation(button);
            return;
          }

          if (String(button.dataset.entity || "").includes("start_planned_mowing")) {
            this._startPlannedJob(button).catch(async (error) => alert(await this._localizedServiceError(error)));
            return;
          }

          this._call(
            button.dataset.domain,
            button.dataset.service,
            button.dataset.entity
          ).catch(async (error) => alert(await this._localizedServiceError(error)));

          return;
        }

        const reportHistoryMore = origin?.closest("button[data-report-history-more]");
        if (reportHistoryMore && this.contains(reportHistoryMore) && !reportHistoryMore.disabled) {
          const groups = this._groups();
          const group = groups.find((item) => item.id === this._selected) || groups[0];
          const deviceId = group?.entities?.lawn_mower?.attributes?.cloud_device_id || "";
          if (deviceId) this._loadMoreCloudHistory(deviceId);
          return;
        }

        const reportHistory = origin?.closest("button[data-report-history]");
        if (reportHistory && this.contains(reportHistory)) {
          this._reportHistoryOpen = !this._reportHistoryOpen;
          const groups = this._groups();
          const group = groups.find((item) => item.id === this._selected) || groups[0];
          this._syncReportHistory(group);
          return;
        }

        if (origin?.closest("button[data-report-history-close]") || origin?.classList.contains("report-history-backdrop")) {
          this._reportHistoryOpen = false;
          this.querySelector(".report-history-backdrop")?.remove();
          return;
        }

        const report =
          origin?.closest(
            "[data-report-url]"
          );

        if (
          report &&
          this.contains(report) &&
          report.dataset.reportUrl
        ) {
          this._openReport(
            report.dataset.reportUrl
          );
        }
      }
    );

    this.addEventListener(
      "change",
      (event) => {
        if (event.target?.matches("[data-device-select]")) {
          const deviceId = event.target.value;
          if (this._groups().some((group) => group.id === deviceId)) {
            this._selected = deviceId;
            this._rememberCloudSelection(deviceId);
            this._ensureCloudSelectionLoaded();
            this._render();
          }
          return;
        }
        if (event.target?.dataset?.workArea) {
          if (this._rejectUnboundControl(event.target)) return;
          const input = event.target;
          const inputs = [...input.closest("[data-work-areas]").querySelectorAll("input[data-work-area]")];
          if (input.checked) {
            for (const other of inputs) {
              if (other !== input && (input.dataset.allAreas === "true" || other.dataset.allAreas === "true")) other.checked = false;
            }
          }
          const areas = inputs.filter(item => item.checked).map(item => item.value);
          if (!areas.length) {
            input.checked = true;
            return;
          }
          this._updateWorkAreaSummary(input.closest("[data-work-areas]"));
          const pending = (this._workParameterSave || Promise.resolve()).catch(() => {});
          this._workParameterSave = pending.then(() => this._hass.callService(
            "mammotion", "select_work_areas", {entity_id: input.dataset.workArea, areas}
          ));
          this._workParameterSave.catch(async (error) => { this._render(); alert(await this._localizedServiceError(error)); });
          return;
        }
        if (event.target?.dataset?.workParameter) {
          if (this._rejectUnboundControl(event.target)) return;
          const input = event.target;
          const pending = (this._workParameterSave || Promise.resolve()).catch(() => {});
          this._workParameterSave = pending.then(() => this._hass.callService(
            "number", "set_value", {entity_id: input.dataset.workParameter, value: Number(input.value)}
          ));
          this._workParameterSave.catch(async (error) => {
            alert(await this._localizedServiceError(error));
          });
          return;
        }
        if (
          event.target?.id !==
          "schedule"
        ) {
          return;
        }

        if (this._rejectUnboundControl(event.target)) return;

        const groups =
          this._groups();

        const group =
          groups.find(
            (item) =>
              item.id ===
              this._selected
          ) || groups[0];

        if (group) {
          this._select(
            group,
            event.target.value
          );
        }
      }
    );
  }

  _fillIfChanged(
    selector,
    html
  ) {
    this._slotHtml =
      this._slotHtml || {};

    if (
      this._slotHtml[selector] ===
      html
    ) {
      return false;
    }

    const slot =
      this.querySelector(selector);

    if (!slot) return false;

    // The error-code and event popovers hang off their buttons. A status refresh rewrites this HTML, so detach them first and put them back.
    const historyPanel = selector === ".header-connection"
      ? slot.querySelector(".error-history-panel")
      : null;
    historyPanel?.remove();

    slot.innerHTML = html;
    if (historyPanel) {
      const trigger = slot.querySelector(
        historyPanel.dataset.historyKind === "event"
          ? "button[data-event-history]"
          : "button[data-error-history]"
      );
      this._historyPopoverHost(trigger)?.appendChild(historyPanel);
    }

    this._slotHtml[selector] =
      html;

    return true;
  }

  _networkSnapshot(group) {
    return group?.entities?.wifi_signal_grid?.attributes?.network_info
      || group?.entities?.four_g_signal_grid?.attributes?.network_info
      || {};
  }

  _networkSignalGrid(group, cellular = false) {
    const section = this._networkSnapshot(group)[cellular ? "cellular" : "wifi"] || {};
    if (section.available === false || (cellular && section.enabled === false)) return 0;
    const numeric = (raw) => raw != null && raw !== "" && Number.isFinite(Number(raw))
      ? Number(raw) : null;
    const pushed = numeric(section.signal_grid);
    if (pushed !== null) return Math.max(0, Math.min(4, Math.trunc(pushed)));
    const rssi = numeric(section.rssi);
    if (rssi !== null && rssi < 0) {
      const cuts = cellular ? [-70, -85, -95] : [-50, -60, -70];
      const index = cuts.findIndex((cut) => rssi >= cut);
      return index < 0 ? 1 : 4 - index;
    }
    return numeric(value(this._state(group, cellular ? "four_g" : "wifi")));
  }

  _networkValue(raw) {
    if (raw == null || raw === "") return "—";
    if (raw === true) return this._reportText("network_yes");
    if (raw === false) return this._reportText("network_no");
    return String(raw);
  }

  _networkSwitchValue(raw) {
    // On/Off is the 4G switch. Yes/No reads as "4G is the network in use".
    if (raw === true) return this._reportText("network_on");
    if (raw === false) return this._reportText("network_off");
    return this._networkValue(raw);
  }

  _signalLevel(rssi, cellular) {
    // Wi-Fi and cellular RSSI sit on different dBm scales, so the words differ.
    const value = Number(rssi);
    if (!Number.isFinite(value)) return "—";
    const cuts = cellular ? [-70, -85, -95, -105] : [-50, -60, -70, -80];
    const keys = ["signal_excellent", "signal_good", "signal_fair", "signal_weak", "signal_poor"];
    const index = cuts.findIndex((cut) => value >= cut);
    return this._reportText(keys[index === -1 ? keys.length - 1 : index]);
  }

  _networkDash(raw) {
    // 0.0.0.0 is the mower's placeholder address, not a real value.
    if (raw == null || raw === "") return "--";
    const text = String(raw).trim();
    if (!text || text === "0.0.0.0") return "--";
    return text;
  }

  _networkDetails(group, network) {
    const cellular = network === "cellular";
    const info = this._networkSnapshot(group);
    const section = (cellular ? info.cellular : info.wifi) || {};
    const title = this._reportText(cellular ? "cellular_details" : "wifi_details");
    const used = String(info.used_network ?? "");
    const inUse = used === "1" ? "Wi-Fi" : used === "2" ? "4G" : this._networkDash(info.used_network);
    // available false: keep the four rows, but do not show a stale address or signal.
    const ready = section.available !== false && (!cellular || section.enabled !== false);
    const ip = ready ? this._networkDash(section.ip) : "--";
    const grid = this._networkSignalGrid(group, cellular);
    const gridKeys = ["signal_poor", "signal_weak", "signal_fair", "signal_good", "signal_excellent"];
    const strength = !ready ? "--"
      : grid != null && grid !== "" && Number.isFinite(Number(grid))
        ? this._reportText(gridKeys[Math.max(0, Math.min(4, Math.trunc(Number(grid))))])
        : section.rssi != null && section.rssi !== "" && Number.isFinite(Number(section.rssi))
          ? this._signalLevel(section.rssi, cellular)
          : "--";
    const switchText = section.enabled == null || section.enabled === ""
      ? "--"
      : this._networkSwitchValue(section.enabled);
    const rows = cellular
      ? [
          [this._reportText("network_in_use"), inUse],
          [this._reportText("network_enabled"), switchText],
          [this._reportText("network_ip"), ip],
          [this._reportText("signal_strength"), strength],
        ]
      : [
          [this._reportText("network_in_use"), inUse],
          ["SSID", ready ? this._networkDash(section.ssid) : "--"],
          [this._reportText("network_ip"), ip],
          [this._reportText("signal_strength"), strength],
        ];
    return `<section class="network-details-popover" data-network-kind="${this._esc(network)}" role="dialog" aria-label="${this._esc(title)}">
      <div class="network-details-head"><strong><ha-icon icon="${cellular ? "mdi:signal-4g" : "mdi:wifi"}"></ha-icon>${this._esc(title)}</strong>
        <button type="button" data-network-close aria-label="${this._esc(this._reportText("close"))}">×</button></div>
      <dl>${rows.map(([label, raw]) => `<div><dt>${this._esc(label)}</dt><dd>${this._esc(raw)}</dd></div>`).join("")}</dl>
    </section>`;
  }

  _statusBar(group) {
    const recentDeviceEntries = group.entities.error_code?.attributes?.recent_history || [];
    this._recentDeviceErrors = recentDeviceEntries.filter((item) => item.kind !== "event").slice(0, 20);
    this._recentDeviceEvents = recentDeviceEntries.filter((item) => item.kind === "event").slice(0, 20);
    this._loadErrorDescriptions([
      ...this._recentDeviceErrors,
      ...this._recentDeviceEvents,
    ]);
    const wifiBars = this._networkSignalGrid(group);
    const fourGBars = this._networkSignalGrid(group, true);

    const items = [
      [
        this._wifiSignalIcon(wifiBars),
        this._reportText("wifi"),
        wifiBars,
        "",
        "signal",
      ],

      [
        this._cellularSignalIcon(fourGBars),
        "4G",
        fourGBars,
        "",
        "signal",
      ],
    ];

    return this._modeLinkHeader(group) + items
      .map(
        ([icon, label, val, suffixText, kind]) => {
          const unavailable = val === null || ["0", "off", "offline", "false", "disconnected", "no signal"].includes(String(val).toLowerCase());
          const tone = kind === "signal"
            ? (unavailable ? "is-bad" : "is-good")
            : "is-neutral";
          const tag = kind === "signal" ? "button" : "span";
          const pulseClass = "";
          const attributes = tag === "button"
            ? ` type="button" class="connection-chip ${tone}${pulseClass}" data-network-details="${String(icon).startsWith("mdi:wifi") ? "wifi" : "cellular"}" aria-haspopup="dialog"`
            : ` class="connection-chip ${tone}${pulseClass}"`;
          const chip = `
          <${tag}${attributes} title="${this._esc(label)}" aria-label="${this._esc(label)}">
            <ha-icon
              icon="${icon}">
            </ha-icon>

            <b>
              ${this._esc(
                val === null
                  ? "—"
                  : `${val}${suffixText}`
              )}
            </b>
          </${tag}>
        `;
          return kind === "signal" ? `<span class="network-chip-anchor">${chip}</span>` : chip;
        }
      )
      .join("") + `
        <div class="history-popover-anchor">
          <button type="button" class="error-history-trigger" data-error-history title="${this._esc(this._reportText("errors"))}" aria-label="${this._esc(this._reportText("errors"))}">
            <ha-icon icon="mdi:alert-circle-outline"></ha-icon><b>${(this._recentDeviceErrors || []).length}</b>
          </button>
        </div>
        <div class="history-popover-anchor">
          <button type="button" class="error-history-trigger event-history-trigger" data-event-history title="${this._esc(this._reportText("events"))}" aria-label="${this._esc(this._reportText("events"))}">
            <ha-icon icon="mdi:calendar-clock"></ha-icon><b>${(this._recentDeviceEvents || []).length}</b>
          </button>
        </div>`;
  }

  _historyPopoverHost(trigger) {
    return trigger?.closest(".history-popover-anchor") || this.querySelector(".header-connection");
  }

  _placeAnchoredPopover(popover, anchor) {
    // Chips wrap on a narrow screen. If the popover is positioned on the chip's right edge it runs off the left of the screen, and the next row of icons covers the title.
    if (!popover || !anchor || !window.matchMedia?.("(max-width: 800px)").matches) return;
    const margin = 12;
    const anchorRect = anchor.getBoundingClientRect();
    const width = Math.min(popover.classList.contains("error-history-panel") ? 520 : 310, window.innerWidth - margin * 2);
    let left = anchorRect.left;
    if (left + width > window.innerWidth - margin) left = window.innerWidth - margin - width;
    if (left < margin) left = margin;
    popover.style.position = "fixed";
    popover.style.left = `${left}px`;
    popover.style.right = "auto";
    popover.style.top = `${anchorRect.bottom + 6}px`;
    popover.style.width = `${width}px`;
    popover.style.zIndex = "2001";
    const popoverRect = popover.getBoundingClientRect();
    if (popoverRect.bottom > window.innerHeight - margin) {
      popover.style.top = `${Math.max(margin, anchorRect.top - 6 - popoverRect.height)}px`;
    }
  }

  _placeScheduleMenu() {
    const picker = this.querySelector("[data-schedule-picker].is-open");
    const menu = picker?.querySelector(".schedule-picker-menu");
    const toggle = picker?.querySelector("[data-schedule-toggle]");
    if (!menu || !toggle) return;
    const margin = 8;
    const rect = toggle.getBoundingClientRect();
    const width = Math.min(rect.width, window.innerWidth - margin * 2);
    let left = rect.left;
    if (left + width > window.innerWidth - margin) left = window.innerWidth - margin - width;
    if (left < margin) left = margin;
    menu.style.left = `${left}px`;
    menu.style.width = `${width}px`;
    menu.style.top = `${rect.bottom + 6}px`;
    const menuRect = menu.getBoundingClientRect();
    if (menuRect.bottom > window.innerHeight - margin) {
      const above = rect.top - 6 - menuRect.height;
      if (above >= margin) menu.style.top = `${above}px`;
    }
  }

  _showEndJobConfirmation(button) {
    this.querySelector(".job-confirm-backdrop")?.remove();
    this.querySelector("main")?.insertAdjacentHTML("beforeend", `<div class="job-confirm-backdrop"><section class="job-confirm-dialog" role="alertdialog" aria-modal="true" aria-label="${this._esc(this._reportText("confirm_end"))}"><ha-icon icon="mdi:stop-circle-outline"></ha-icon><strong>${this._reportText("confirm_end")}</strong><div><button type="button" class="dialog-cancel" data-end-cancel>${this._reportText("cancel")}</button><button type="button" class="dialog-confirm" data-end-confirm data-domain="${this._esc(button.dataset.domain)}" data-service="${this._esc(button.dataset.service)}" data-entity="${this._esc(button.dataset.entity)}">${this._reportText("confirm")}</button></div></section></div>`);
    this.querySelector("button[data-end-confirm]")?.focus();
  }

  async _confirmEndJob(endConfirm) {
    if (endConfirm.dataset.endConfirmBusy === "1") return;
    const backdrop = endConfirm.closest(".job-confirm-backdrop");
    const cancelBtn = backdrop?.querySelector("button[data-end-cancel]");
    const confirmLabel = endConfirm.textContent || this._reportText("confirm");
    endConfirm.dataset.endConfirmBusy = "1";
    endConfirm.disabled = true;
    if (cancelBtn) cancelBtn.disabled = true;
    endConfirm.textContent = this._reportText("loading_more");
    try {
      await this._call(
        endConfirm.dataset.domain,
        endConfirm.dataset.service,
        endConfirm.dataset.entity
      );
    } catch (error) {
      alert(await this._localizedServiceError(error));
    } finally {
      backdrop?.remove();
      delete endConfirm.dataset.endConfirmBusy;
      endConfirm.disabled = false;
      endConfirm.textContent = confirmLabel;
      if (cancelBtn) cancelBtn.disabled = false;
    }
  }

  _localWsLinkEntity(group) {
    const direct = group.entities.local_connection_status;
    if (direct?.entity_id) {
      const live = this._hass?.states?.[direct.entity_id];
      if (live) {
        return {
          entity_id: direct.entity_id,
          state: live.state,
          attributes: { ...(direct.attributes || {}), ...(live.attributes || {}) },
        };
      }
      return direct;
    }

    const deviceId = group?.id;
    if (!deviceId) return null;

    const registryMatch = (this._entities || []).find((entity) => {
      if (entity.platform !== "mammotion" && entity.platform !== "mammotion_sdk") {
        return false;
      }
      if (entity.device_id !== deviceId) return false;
      const uniqueId = String(entity.unique_id || "").toLowerCase();
      return (
        uniqueId.endsWith("_local_connection_status") ||
        uniqueId === "local_connection_status"
      );
    });
    if (registryMatch) {
      const live = this._hass?.states?.[registryMatch.entity_id];
      return live
        ? {
            entity_id: registryMatch.entity_id,
            state: live.state,
            attributes: live.attributes || {},
          }
        : {
            entity_id: registryMatch.entity_id,
            state: "unavailable",
            attributes: {},
          };
    }

    const suffix = "_local_connection_status";
    const deviceToken = String(deviceId).toLowerCase();
    for (const [entityId, live] of Object.entries(this._hass?.states || {})) {
      if (!entityId.startsWith("sensor.")) continue;
      const name = (entityId.split(".")[1] || "").toLowerCase();
      if (!name.endsWith(suffix)) continue;
      if (name.includes(deviceToken) || name === `${deviceToken}${suffix}`) {
      return {
          entity_id: entityId,
          state: live.state,
          attributes: live.attributes || {},
        };
      }
    }
    return null;
  }

  _isLocalPanelGroup(group) {
    if (group?.skeleton) return true;
    if (group?.entities?.local_connection_status?.entity_id) return true;
    if (this._localWsLinkEntity(group)) return true;
    const mowerMode = group.entities.lawn_mower?.attributes?.connection_mode;
    if (mowerMode === "local") return true;
    const mode = group.entities.schedule?.attributes?.connection_mode;
    if (mode === "local") return true;
    for (const entity of Object.values(group.entities || {})) {
      if (entity?.attributes?.connection_mode === "local") return true;
    }
    return false;
  }

  _liveConnectPending(group) {
    for (const key of ["lawn_mower", "local_connection_status"]) {
      const pending = group.entities[key]?.attributes?.live_connect_pending;
      if (pending) return true;
    }
    const linkEntity = this._localWsLinkEntity(group);
    return Boolean(linkEntity?.attributes?.live_connect_pending);
  }

  _localWsLinkState(group) {
    if (!this._isLocalPanelGroup(group)) return null;

    const entity = this._localWsLinkEntity(group);
    if (entity?.entity_id) {
      const raw = String(entity.state ?? "").trim().toLowerCase();
      if (raw === "connected") return "connected";
      if (raw === "reconnecting") return "reconnecting";
      if (raw === "connecting") return "connecting";
      if (raw === "failed") return "failed";
      if (!["unavailable", "unknown", "", "none"].includes(raw)) {
        return "disconnected";
      }
    }

    if (this._liveConnectPending(group)) return "connecting";
    if (entity?.entity_id) return "disconnected";
    // No link entity at all. A skeleton group is still loading the registry, so keep the pending
    // placeholder. Once entities exist, a missing link sensor means the link was disabled or
    // removed — reporting "connecting" here left the panel waiting forever.
    return group?.skeleton ? "connecting" : "disconnected";
  }

  _localWsLinkPresentation(linkState) {
    const labels = {
      connected: this._reportText("local_link_ok"),
      connecting: this._reportText("local_link_connecting"),
      reconnecting: this._reportText("local_link_reconnecting"),
      disconnected: this._reportText("local_link_off"),
      failed: this._reportText("local_link_failed"),
    };
    const icons = {
      connected: "mdi:lan-connect",
      connecting: "mdi:lan-pending",
      reconnecting: "mdi:lan-pending",
      disconnected: "mdi:lan-disconnect",
      failed: "mdi:lan-disconnect",
    };
    const tone =
      linkState === "connected"
        ? "is-ok"
        : linkState === "disconnected" || linkState === "failed"
          ? "is-off"
          : "is-pending";
    const pulse = linkState === "reconnecting" || linkState === "connecting";
    return { labels, icons, tone, pulse, label: labels[linkState], icon: icons[linkState] };
  }

  _localWsLinkHeader(group) {
    const linkState = this._localWsLinkState(group);
    if (!linkState) return "";
    const { label, icon, tone, pulse } = this._localWsLinkPresentation(linkState);
    return this._modeLinkMarkup(label, icon, tone, pulse, "local_link_short");
  }

  _cloudLinkHeader(group) {
    const online = value(this._state(group, "online"));
    const offline = online !== null && ["off", "offline", "false", "0"].includes(String(online).toLowerCase());
    const linkState = online === null ? "connecting" : offline ? "disconnected" : "connected";
    const label = this._reportText({
      connected: "cloud_link_ok",
      connecting: "cloud_link_connecting",
      disconnected: "cloud_link_off",
    }[linkState]);
    const icon = {
      connected: "mdi:cloud-check",
      connecting: "mdi:cloud-sync",
      disconnected: "mdi:cloud-off",
    }[linkState];
    const tone = linkState === "connected" ? "is-ok" : linkState === "disconnected" ? "is-off" : "is-pending";
    return this._modeLinkMarkup(label, icon, tone, linkState === "connecting", "cloud_link_short");
  }

  _modeLinkHeader(group) {
    return this._isLocalPanelGroup(group)
      ? this._localWsLinkHeader(group)
      : this._cloudLinkHeader(group);
  }

  _modeLinkMarkup(label, icon, tone, pulse, shortKey) {
    return `
      <div
        class="local-link ${tone}${pulse ? " is-pulse" : ""}"
        title="${this._esc(label)}"
        aria-label="${this._esc(label)}">
        <ha-icon icon="${icon}"></ha-icon>
        <span>${this._esc(this._reportText(shortKey))}</span>
      </div>
    `;
  }

  _localWsLinkBadge(group) {
    const linkState = this._localWsLinkState(group);
    if (!linkState) return "";
    const { label, icon, tone, pulse } = this._localWsLinkPresentation(linkState);
    return `
      <span
        class="status-link-badge ${tone}${pulse ? " is-pulse" : ""}"
        title="${this._esc(label)}"
        aria-label="${this._esc(label)}">
        <ha-icon icon="${icon}"></ha-icon>
      </span>
    `;
  }

  _localTransportPresentationKey(linkState) {
    if (linkState === "disconnected") return "local_disconnected";
    if (linkState === "failed") return "local_failed";
    if (linkState === "reconnecting") return "local_reconnecting";
    if (linkState === "connecting") return "local_connecting";
    return "local_connecting";
  }

  // Only a definite offline value counts. "unavailable" usually means the cloud status has not been
  // fetched yet, so treating it as offline would flash "offline" while a normal local connect starts.
  _onlineStateExplicitlyOffline(onlineState) {
    return ["off", "offline", "false", "0"].includes(String(onlineState ?? "").toLowerCase());
  }

  // Raw state of the online entity. value() turns "unknown"/"unavailable" into null, so reading
  // it through value() hid the case below: an offline mower whose entities went unavailable
  // looked like "not offline" and the hero fell through to standby ("Ready").
  _onlineStateRaw(group) {
    const raw = this._state(group, "online")?.state;
    return raw === null || raw === undefined ? "" : String(raw).trim().toLowerCase();
  }

  // Offline for the hero. An unavailable online flag means the live status is gone (mower
  // offline, cloud link down, entities reloading), which must never read as "Ready".
  // A skeleton group has no entities yet (registry still loading), so it is not offline.
  _panelGroupOffline(group) {
    if (!group || group.skeleton) return false;
    const online = this._onlineStateRaw(group);
    if (["off", "offline", "false", "0", "unavailable"].includes(online)) return true;
    if (["on", "online", "true", "1"].includes(online)) return false;
    // No usable online flag: only an explicit "offline" status still counts.
    return this._status(group).key === "offline";
  }

  // The online flag can stay on from the last successful session while the mower is powered off,
  // so a waiting link also counts as unreachable once it has been waiting long enough.
  _localLinkWaitingTooLong(group) {
    const since = Number(this._localWsLinkEntity(group)?.attributes?.local_connection_since);
    if (!Number.isFinite(since) || since <= 0) return false;
    // Accept both epoch seconds and milliseconds, in case an older entity reports either.
    const sinceSeconds = since > 1e12 ? since / 1000 : since;
    return Date.now() / 1000 - sinceSeconds >= LOCAL_LINK_WAITING_OFFLINE_SECONDS;
  }

  _resolveHeroKey(group, { linkState, onlineState, isOffline }) {
    const { key: statusKey } = this._status(group);
    const isLocal = this._isLocalPanelGroup(group);

    if (isLocal) {
      if (linkState !== "connected") {
        // A mower known to be offline (powered off / off Wi-Fi) never completes the local handshake,
        // so the pending link would keep the hero on "connecting" forever. While the link is still
        // waiting, show offline instead; failed and disconnected links keep their actionable hint.
        if (
          (linkState === "connecting" || linkState === "reconnecting") &&
          (this._onlineStateExplicitlyOffline(onlineState) ||
            this._localLinkWaitingTooLong(group))
        ) {
          return "local_unreachable";
        }
        return this._localTransportPresentationKey(linkState);
      }
      if (onlineState === null) {
        return "local_connecting";
      }
    }

    if (isOffline) {
      if (isLocal) {
        // Local mode only knows whether the LAN path works, never the cloud's "offline".
        return linkState === "disconnected" ? "local_disconnected" : "local_unreachable";
      }
      return "offline";
    }

    if (UNKNOWN.has(statusKey) || !STATUS_PRESENTATIONS[statusKey]) {
      return "standby";
    }

    return statusKey;
  }

  _isFirmwareUpgrading(group) {
    const upgrade = group?.entities?.lawn_mower?.attributes?.firmware_upgrade;
    return Boolean(upgrade && Number(upgrade.progress) < 100 &&
      !["complete", "failed", "fail", "error"].includes(String(upgrade.upgradeStatus || "").toLowerCase()));
  }

  _statusPresentation(
    group,
    key,
    context = {}
  ) {
    const { linkState, isOffline } = context;
    const upgrade = group?.entities?.lawn_mower?.attributes?.firmware_upgrade;
    if (this._isFirmwareUpgrading(group)) {
      const labels = { zh: "升级中", en: "Upgrading", fr: "Mise à jour", de: "Aktualisierung" };
      const language = reportLanguage(this._hass);
      const label = labels[language] || labels.en;
      const localized = STATUS_TRANSLATIONS[language]?.standby;
      return {
        ...STATUS_PRESENTATIONS.standby,
        ...(localized ? { eyebrow: localized[0], description: localized[2] } : {}),
        title: `${label}: ${Number(upgrade.progress)}%`,
      };
    }

    if (
      STATUS_PRESENTATIONS[key] &&
      (key === "offline" ||
        key === "local_disconnected" ||
        key === "local_failed" ||
        key === "local_connecting" ||
        key === "local_reconnecting" ||
        key === "local_unreachable")
    ) {
      const localized = STATUS_TRANSLATIONS[reportLanguage(this._hass)]?.[key];
      const presentation = STATUS_PRESENTATIONS[key];
      return localized
        ? { ...presentation, eyebrow: localized[0], title: localized[1], description: localized[2] }
        : presentation;
    }

    let presentation = STATUS_PRESENTATIONS[key];
    if (!presentation) {
      if (this._isLocalPanelGroup(group) && linkState !== "connected") {
        key = this._localTransportPresentationKey(linkState);
        presentation = STATUS_PRESENTATIONS[key];
    } else {
        key = "standby";
        presentation = STATUS_PRESENTATIONS.standby;
      }
    }

    if (
      isOffline &&
      key !== "local_disconnected" &&
      key !== "local_failed" &&
      key !== "local_connecting" &&
      key !== "local_reconnecting" &&
      key !== "local_unreachable"
    ) {
      // Local mode never falls back to the cloud's "offline": only the LAN path is known.
      key = this._isLocalPanelGroup(group)
        ? (linkState === "disconnected" ? "local_disconnected" : "local_unreachable")
        : "offline";
      presentation = STATUS_PRESENTATIONS[key] || presentation;
    }

    const localized = STATUS_TRANSLATIONS[reportLanguage(this._hass)]?.[key];
    return localized
      ? { ...presentation, eyebrow: localized[0], title: localized[1], description: localized[2] }
      : presentation;
  }

  _headerSummary(group) {
    const online =
      value(
        this._state(
          group,
          "online"
        )
      );

    const isOnline =
      online !== null &&
      ![
        "off",
        "offline",
        "false",
        "0",
      ].includes(
        String(
          online
        ).toLowerCase()
      );

    // In Local mode the reachability shown here is the LAN path, so an unreachable mower
    // reads "LAN unreachable" instead of the cloud word "Offline".
    const offlineLabelKey = this._isLocalPanelGroup(group) ? "local_unreachable" : "offline";
    const onlineLabel = online === null
      ? this._reportText("connecting")
      : isOnline
        ? this._reportText("online")
        : this._reportText(offlineLabelKey);

    const battery =
      value(
        this._state(
          group,
          "battery_level"
        )
      );

    // Rendered with the summary row so the firmware chip sits just left of the settings gear.
    const version =
      value(
        this._state(
          group,
          "version"
        )
      ) ||
      group.sw_version;

    return `
      <div
        class="online ${
          online === null
            ? "is-connecting"
            : isOnline
            ? "is-online"
            : "is-offline"
        }">

        <i></i>

        ${
          onlineLabel
        }

      </div>

      <div class="battery">

        <ha-icon
          icon="${this._esc(this._batteryIcon(group))}">
        </ha-icon>

        ${this._esc(
          battery === null
            ? "—"
            : `${battery}%`
        )}

      </div>

      <span
        class="connection-chip is-neutral"
        title="${this._esc(this._reportText("firmware"))}"
        aria-label="${this._esc(this._reportText("firmware"))}">

        <ha-icon icon="mdi:chip"></ha-icon>

        <b>${this._esc(version === null || version === undefined ? "—" : version)}</b>

      </span>

      <button type="button" class="header-settings" data-panel-settings
        title="${this._esc(this._reportText("settings_title"))}"
        aria-label="${this._esc(this._reportText("settings_title"))}">
        <ha-icon icon="mdi:cog"></ha-icon>
      </button>
    `;
  }

  _wifiSignalIcon(raw) {
    const grid = Number(raw);
    if (raw === null || raw === undefined || raw === "" || !Number.isFinite(grid)) {
      return "mdi:wifi-strength-alert-outline";
    }
    // The fan glyph stays fixed so both link icons share one shape; the number carries the level.
    const bars = Math.min(4, Math.max(0, Math.trunc(grid)));
    return bars === 0 ? "mdi:wifi-strength-outline" : "mdi:wifi";
  }

  _cellularSignalIcon(raw) {
    const grid = Number(raw);
    if (raw === null || raw === undefined || raw === "" || !Number.isFinite(grid)) {
      return "mdi:signal-cellular-outline";
    }
    const bars = Math.min(4, Math.max(0, Math.trunc(grid)));
    // MDI only has signal-cellular-1..3. A reported 4 uses the full icon.
    if (bars === 0) return "mdi:signal-cellular-outline";
    return `mdi:signal-cellular-${Math.min(bars, 3)}`;
  }

  _batteryIcon(group) {
    const entity = group.entities.battery_level;
    if (entity?.attributes?.icon) return entity.attributes.icon;
    const raw = value(entity);
    const level = Number(raw);
    if (raw === null || !Number.isFinite(level)) return "mdi:battery-unknown";
    if (level >= 100) return "mdi:battery";
    return `mdi:battery-${Math.min(90, Math.max(10, Math.floor(level / 10) * 10))}`;
  }

  _health(group) {
    const selfCheck =
      value(
        this._state(
          group,
          "self_check_status"
        )
      );

    const online =
      value(
        this._state(
          group,
          "online"
        )
      );

    const normalizedOnline = String(online || "").toLowerCase();
    const connectionOk = !["", "off", "offline", "false", "0", "unknown", "unavailable"].includes(normalizedOnline);
    const selfCheckOk = selfCheck === null || String(selfCheck) === "10" || String(selfCheck).toLowerCase() === "normal";
    const healthy = connectionOk && selfCheckOk;
    const battery = value(this._state(group, "battery_level"));
    const wifi = this._networkSignalGrid(group);

    const item = (icon, label, current, tone = "") =>
      `
        <div class="health-item ${tone}">

          <ha-icon icon="${icon}"></ha-icon>

          <div>

          <small>
            ${label}
          </small>

          <strong>
            ${this._esc(
              current === null ||
              current === ""
                ? "—"
                : current
            )}
          </strong>

          </div>

        </div>
      `;

    return `
      <section class="health card">

        <div class="section-head">

          <span>
            ${this._reportText("health")}
          </span>

          <span class="section-hint">
            <ha-icon icon="${healthy ? "mdi:check-circle-outline" : "mdi:alert-circle-outline"}"></ha-icon>
            ${healthy ? this._reportText("everything_good") : this._reportText("attention")}
          </span>

        </div>

        <div class="health-grid">

          ${item(
            this._esc(this._batteryIcon(group)),
            group.entities.battery_level?.attributes?.friendly_name || "Battery",
            battery === null ? null : `${battery}%`,
            Number(battery) <= 20 ? "warning" : "ok"
          )}

          ${item(
            this._wifiSignalIcon(wifi),
            "Wi-Fi",
            wifi,
            wifi === null || String(wifi) === "0" ? "" : "ok"
          )}

          ${item(
            "mdi:lan-connect",
            this._reportText("connection"),
            connectionOk ? this._reportText("stable") : this._reportText("unavailable"),
            connectionOk ? "ok" : "warning"
          )}

          ${item(
            "mdi:shield-check-outline",
            this._reportText("self_check"),
            selfCheck === null ? "—" : selfCheckOk ? this._reportText("passed") : `${this._reportText("warning")} (${selfCheck})`,
            selfCheckOk ? "ok" : "warning"
          )}

        </div>

      </section>
    `;
  }

  _job(group, key) {
    const mode =
      this._mode(key);

    if (mode !== "active") {
      return `
        <section
          class="job ${mode}">

          <div class="section-head">
            <span>${this._reportText("current_job")}</span>

            <b>
              ${
                mode === "error"
                  ? this._reportText("unavailable")
                  : mode === "unknown"
                  ? this._reportText("unavailable")
                  : this._reportText("no_active_job")
              }
            </b>
          </div>

          <div class="job-empty">

            <strong>
              ${
                mode === "error"
                  ? this._reportText("job_unavailable")
                  : mode === "unknown"
                  ? this._reportText("job_unavailable")
                  : this._reportText("no_active_job")
              }
            </strong>

            <span>
              ${
                mode === "idle"
                  ? this._reportText("ready_next")
                  : mode === "error"
                  ? this._reportText("attention")
                  : this._reportText("loading_status")
              }
            </span>

          </div>

        </section>
      `;
    }

    const progress =
      num(
        this._state(
          group,
          "work_progress"
        )
      );

    const width =
      progress === null
        ? 0
        : Math.max(
            0,
            Math.min(
              100,
              progress
            )
          );

    return `
      <section class="job card">

        <div class="section-head">

          <span>
            ${this._reportText("current_job")}
          </span>

          <b>
            ACTIVE
          </b>

        </div>

        <div class="job-top">
          <strong class="progress-value">
            ${
              progress === null
                ? "—"
                : `${progress.toFixed(
                    1
                  )}%`
            }
          </strong>

        </div>

        <div
          class="progress"
          role="progressbar"
          aria-valuemin="0"
          aria-valuemax="100"
          aria-valuenow="${
            progress === null
              ? 0
              : width
          }">

          <i
            style="width:${width}%">
          </i>

        </div>

        <div class="stats">

          <span>
            <ha-icon icon="mdi:map-marker-radius"></ha-icon>
            <b>
              ${this._esc(this._workedAreaText(group))}
            </b>
            <small>${this._reportText("covered")}</small>
          </span>

          <span>
            <ha-icon icon="mdi:vector-square"></ha-icon>
            <b>
              ${this._metric(
                group,
                "remain_area",
                "m²"
              )}
            </b>
            <small>${this._reportText("remaining")}</small>
          </span>

          <span>
            <ha-icon icon="mdi:clock-outline"></ha-icon>
            <b>
              ${this._esc(this._formatLeftTime(value(this._state(group, "left_time"))))}
            </b>
            <small>${this._reportText("time_left")}</small>
          </span>

        </div>

      </section>
    `;
  }

  _metric(
    group,
    kind,
    unit
  ) {
    const v =
      value(
        this._state(
          group,
          kind
        )
      );

    return v === null
      ? "—"
      : `${this._esc(v)}${
          unit
            ? ` ${unit}`
            : ""
        }`;
  }

  _isAllWorkAreasOption(option, allAreasKey) {
    const value = String(option || "");
    return (
      value === allAreasKey ||
      value === "__all_areas__" ||
      value === "全部区域" ||
      value === "所有作业区域"
    );
  }

  _chineseZoneOrdinal(number) {
    const value = Number(number);
    if (!Number.isInteger(value) || value <= 0 || value >= 100) return null;
    const digits = "零一二三四五六七八九";
    if (value < 10) return digits[value];
    if (value < 20) return `十${value % 10 ? digits[value % 10] : ""}`;
    const tens = Math.floor(value / 10);
    const ones = value % 10;
    return `${digits[tens]}十${ones ? digits[ones] : ""}`;
  }

  _zoneBaseLabel(zoneId) {
    const id = String(zoneId || "").split("|")[0];
    if (reportLanguage(this._hass) === "zh" && /^\d+$/.test(id)) {
      const ordinal = this._chineseZoneOrdinal(Number(id));
      if (ordinal) return `区域${ordinal}`;
    }
    return `${this._reportText("zone_name")} ${id}`;
  }

  _zoneNamesForWorkAreas(group) {
    const area = group?.entities?.immediate_work_area;
    const merged = { ...(area?.attributes?.area_zone_names || {}) };
    const areaOptions = area?.attributes?.area_options || [];
    const zones = Array.isArray(this._lawnMapData?.zones) ? this._lawnMapData.zones : [];
    for (const zone of zones) {
      const zoneId = zone.zone_id ?? zone.id;
      if (zoneId == null || String(zoneId) === "") continue;
      const prefix = `zone:${zoneId}`;
      const option =
        areaOptions.find((item) => String(item).startsWith(prefix)) || prefix;
      const rawName = String(zone.name || "").trim();
      if (rawName && !/^element_\d+$/.test(rawName)) {
        merged[option] = rawName;
      }
    }
    return merged;
  }

  _workAreaOptionLabel(option, allAreasKey, zoneNames = {}, areaOptions) {
    if (this._isAllWorkAreasOption(option, allAreasKey)) {
      return this._reportText("work_area_all");
    }
    const raw = String(option || "");
    const customName = zoneNames?.[raw];
    const localizedDefaultName = (name) => {
      const match = /^(?:area|zone|区域)\s*([0-9]+)$/i.exec(String(name || "").trim());
      return match ? this._zoneBaseLabel(match[1]) : name;
    };
    const zoneMatch = /^zone:(.+)$/.exec(raw);
    if (zoneMatch) {
      const choices = Array.isArray(areaOptions) ? areaOptions.filter((item) => String(item).startsWith("zone:")) : [];
      if (choices.some((item) => isCustomZoneName(zoneNames[item]))) {
        if (isCustomZoneName(customName)) return customName;
        const unnamed = choices.filter((item) => !isCustomZoneName(zoneNames[item]));
        unnamed.sort((a, b) => String(a).slice(5).localeCompare(String(b).slice(5), undefined, { numeric: true }));
        const ordinal = unnamed.indexOf(raw);
        if (ordinal >= 0) return this._zoneBaseLabel(ordinal + 1);
      }
      const zoneId = zoneMatch[1].split("|")[0];
      const base = this._zoneBaseLabel(zoneId);
      if (!customName) return base;
      return localizedDefaultName(customName);
    }
    const legacy = /^区域\s+(\S+?)(?:\s·\s(.*))?$/.exec(raw);
    if (legacy) {
      const base = this._zoneBaseLabel(legacy[1]);
      return legacy[2] ? localizedDefaultName(legacy[2]) : base;
    }
    return localizedDefaultName(raw);
  }

  _rememberWorkAreaReserve() {
    const picker = this.querySelector(".work-area-picker:not(.is-reserved)");
    if (!picker || picker.offsetHeight < 8) return;
    this._workAreaReserveHeight = picker.offsetHeight;
  }

  _transportLayoutLocked(heroKey) {
    return [
      "local_connecting",
      "local_reconnecting",
      "local_disconnected",
      "local_failed",
    ].includes(heroKey);
  }

  _workAreaSummary(count, total) {
    if (!total) return this._reportText("work_area_all");
    if (!count) return this._reportText("work_area_none");
    if (count === total) return this._reportText("work_area_all");
    return this._reportText("work_area_count").replace("{count}", String(count));
  }

  _updateWorkAreaSummary(section) {
    if (!section) return;
    const inputs = [...section.querySelectorAll("input[data-work-area]")];
    const summary = section.querySelector(".work-area-summary");
    if (!summary) return;
    summary.textContent = this._workAreaSummary(
      inputs.filter(input => input.checked).length, inputs.length
    );
  }

  _heightWheelOptions(min, max, step) {
    const options = [];
    if (!(step > 0) || !Number.isFinite(max - min)) return options;
    for (let index = 0; index <= Math.round((max - min) / step); index += 1) {
      options.push(Number((min + index * step).toFixed(2)));
    }
    return options;
  }

  _heightWheelSelectedIndex(options, raw) {
    const selected = Number(raw);
    if (!options.length || !Number.isFinite(selected)) return 0;
    let best = 0;
    let bestDist = Infinity;
    for (let index = 0; index < options.length; index += 1) {
      const dist = Math.abs(options[index] - selected);
      if (dist < bestDist) {
        bestDist = dist;
        best = index;
      }
    }
    return best;
  }

  _heightWheelFindOption(wheel, value) {
    if (!wheel || !Number.isFinite(value)) return null;
    const target = Number(value);
    const options = [...wheel.querySelectorAll("[data-height-wheel-option]")];
    if (!options.length) return null;
    const exact = options.find((item) => Number(item.dataset.heightWheelOption) === target);
    if (exact) return exact;
    return options.reduce((best, item) =>
      Math.abs(Number(item.dataset.heightWheelOption) - target)
        < Math.abs(Number(best.dataset.heightWheelOption) - target) ? item : best
    );
  }

  _heightWheelScrollToOption(wheel, option, behavior = "auto") {
    if (!wheel || !option) return;
    clearTimeout(wheel._heightTimer);
    wheel._heightUserScrollUntil = 0;
    this._heightWheelLock = wheel;
    const top = option.offsetTop - (wheel.clientHeight - option.offsetHeight) / 2;
    wheel.scrollTo({ top: Math.max(0, top), behavior });
    const release = () => {
      if (this._heightWheelLock === wheel) this._heightWheelLock = null;
    };
    if (behavior === "smooth") {
      clearTimeout(wheel._heightScrollUnlock);
      wheel._heightScrollUnlock = setTimeout(release, 450);
    } else {
      requestAnimationFrame(release);
    }
  }

  _heightWheelNearestOption(wheel) {
    const options = [...wheel.querySelectorAll("[data-height-wheel-option]")];
    if (!options.length) return null;
    const rect = wheel.getBoundingClientRect();
    const centerY = rect.top + rect.height / 2;
    return options.reduce((best, item) => {
      const itemRect = item.getBoundingClientRect();
      const mid = itemRect.top + itemRect.height / 2;
      const dist = Math.abs(mid - centerY);
      return dist < best.dist ? { item, dist } : best;
    }, { item: options[0], dist: Infinity }).item;
  }

  _isLubaGroup(group) {
    const family = group.entities.lawn_mower?.attributes?.mower_family;
    if (family === "luba") return true;
    if (family === "yuka") return false;
    const model = String(group.model || group.entities.model?.state || "").toLowerCase();
    if (model.includes("luba")) return true;
    const label = String(group.plate || group.name || "").toLowerCase();
    return label.startsWith("luba");
  }

  _shouldShowWorkParameters(group, heroKey = "") {
    const layoutLocked = this._transportLayoutLocked(heroKey);
    if (layoutLocked) return true;
    const statusKey = this._status(group).key;
    const readyLike = new Set(["standby", "docked", "idle", "charging"]);
    if (readyLike.has(heroKey) || readyLike.has(statusKey) || IDLE.has(statusKey)) {
      return true;
    }
    if (
      (UNKNOWN.has(statusKey) || !STATUS_PRESENTATIONS[statusKey]) &&
      !ACTIVE.has(statusKey)
    ) {
      return true;
    }
    return false;
  }

  _workParameters(group, heroKey = "") {
    const layoutLocked = this._transportLayoutLocked(heroKey);
    const unbound = this._deviceUnbound(group);
    if (!this._shouldShowWorkParameters(group, heroKey)) return "";
    // Keep the standby block while the link is down so the divider and buttons stay put.
    const area = group.entities.immediate_work_area;
    const allAreas = area?.attributes.all_areas_option || "__all_areas__";
    const zoneNames = this._zoneNamesForWorkAreas(group);
    const selectedAreas = area?.attributes.selected_areas || [allAreas];
    const areaOptions = (area?.attributes.area_options || []).filter(
      (option) => !this._isAllWorkAreasOption(option, allAreas)
    );
    const allSelected = selectedAreas.includes(allAreas);
    const selectedCount = areaOptions.filter(option => allSelected || selectedAreas.includes(option)).length;
    const expanded = !layoutLocked && Boolean(this._workAreaExpanded?.get(area?.entity_id));
    const areaLocked = layoutLocked || unbound ? " disabled" : "";
    let areaControl = area ? `<div data-work-areas="${this._esc(area.entity_id)}" class="work-area-picker${expanded ? " is-open" : ""}${layoutLocked ? " is-reserved" : ""}"${layoutLocked ? " aria-hidden=\"true\"" : ""}>
      <div class="work-area-head">
        <button type="button" class="work-area-toggle" data-work-area-toggle aria-expanded="${expanded ? "true" : "false"}"${areaLocked}>
          <span class="work-area-heading">${this._esc(this._reportText("work_area_legend"))}</span>
          <ha-icon class="work-area-chevron" icon="mdi:chevron-right" aria-hidden="true"></ha-icon>
        </button>
        <button type="button" class="work-area-select-all" data-work-area-all="${this._esc(area.entity_id)}" data-all-areas-key="${this._esc(allAreas)}" ${areaOptions.length && !layoutLocked && !unbound ? "" : "disabled"}>${this._esc(this._reportText("work_area_select_all"))}</button>
      </div>
      <div class="work-area-summary">${this._esc(this._workAreaSummary(selectedCount, areaOptions.length))}</div>
      <div class="work-area-body">
        <div class="work-area-body-inner">
          <div class="work-area-chips">${areaOptions.map(option => {
          const label = this._workAreaOptionLabel(option, allAreas, zoneNames, areaOptions);
          return `<label class="work-area-chip" title="${this._esc(label)}"><input type="checkbox" data-work-area="${this._esc(area.entity_id)}" value="${this._esc(option)}" ${allSelected || selectedAreas.includes(option) ? "checked" : ""}${areaLocked}><span class="work-area-chip-check" aria-hidden="true"><ha-icon icon="mdi:check"></ha-icon></span><span class="work-area-chip-label">${this._esc(label)}</span></label>`;
        }).join("")}</div>
          ${area.attributes.selection_invalid ? `<div class="work-area-alert" role="alert">${this._esc(this._reportText("work_area_selection_invalid"))}</div>` : ""}
        </div>
      </div>
    </div>` : "";
    if (layoutLocked && !areaControl && this._workAreaReserveHeight) {
      areaControl = `<div class="work-area-picker is-reserved" style="height:${this._workAreaReserveHeight}px" aria-hidden="true"></div>`;
    }
    const specs = [
      ["immediate_knife_height", "job_cutting_height", "mm"],
    ];
    const mowerFamily = group.entities.lawn_mower?.attributes?.mower_family || this._mowerFamily;
    if (mowerFamily) this._mowerFamily = mowerFamily;
    if (mowerFamily === "yuka") {
      // Blade height is set by the knob, so there is no height control, only the operation hint.
      return areaControl + `<p class="cutting-height-note">${this._reportText("manual_cutting_height")}</p>`;
    }
    return areaControl + specs.map(([key, label, unit]) => {
      if (key === "immediate_knife_height" && !this._isLubaGroup(group)) return "";
      const entity = group.entities[key];
      if (!entity) return "";
      const min = Number(entity.attributes.min ?? entity.attributes.min_value);
      const max = Number(entity.attributes.max ?? entity.attributes.max_value);
      const step = Number(entity.attributes.step ?? entity.attributes.step_value);
      if (!(step > 0) || !Number.isFinite(max - min)) return "";
      const options = this._heightWheelOptions(min, max, step);
      const selectedIndex = this._heightWheelSelectedIndex(options, entity.state);
      const selectedValue = options[selectedIndex];
      const expanded = Boolean(this._heightPickerExpanded?.get(entity.entity_id));
      const valueLabel = selectedValue == null ? `— ${unit}` : `${selectedValue} ${unit}`;
      return `<div class="height-picker${expanded ? " is-open" : ""}" data-height-picker="${this._esc(entity.entity_id)}">
        <button type="button" class="height-picker-toggle" data-height-picker-toggle aria-expanded="${expanded ? "true" : "false"}"${unbound ? " disabled" : ""}>
          <span class="height-picker-label">${this._esc(this._reportText(label))}</span>
          <span class="height-picker-value">${this._esc(valueLabel)}</span>
          <ha-icon class="height-picker-chevron" icon="mdi:chevron-right" aria-hidden="true"></ha-icon>
        </button>
        <div class="height-picker-body">
          <div class="height-picker-body-inner">
            <div class="height-wheel" data-height-wheel data-entity="${this._esc(entity.entity_id)}" data-selected-index="${selectedIndex}" aria-label="${this._esc(this._reportText(label))}">
              <div class="height-wheel-spacer"></div>
              ${options.map((value) => `<button type="button" class="height-wheel-option ${value === selectedValue ? "is-selected" : ""}" data-height-wheel-option="${value}" data-height-unit="${this._esc(unit)}"${unbound ? " disabled" : ""}>${value} ${unit}</button>`).join("")}
              <div class="height-wheel-spacer"></div>
              <div class="height-wheel-window" aria-hidden="true"></div>
            </div>
          </div>
        </div>
      </div>`;
    }).join("");
  }

  _setHeightWheelValue(wheel, value) {
    if (!wheel || !Number.isFinite(value)) return;
    const option = this._heightWheelFindOption(wheel, value);
    if (!option) return;
    const resolved = Number(option.dataset.heightWheelOption);
    if (!Number.isFinite(resolved)) return;
    wheel.querySelectorAll("[data-height-wheel-option]").forEach((item) => {
      item.classList.toggle("is-selected", item === option);
    });
    const picker = wheel.closest("[data-height-picker]");
    const summary = picker?.querySelector(".height-picker-value");
    if (summary) {
      summary.textContent = `${resolved} ${option.dataset.heightUnit || "mm"}`;
    }
    this._heightWheelScrollToOption(wheel, option, "auto");
    const entityId = wheel.dataset.entity;
    if (!entityId) return;
    if (wheel.dataset.lastSaved === String(resolved)) return;
    wheel.dataset.lastSaved = String(resolved);
    const pending = (this._workParameterSave || Promise.resolve()).catch(() => {});
    this._workParameterSave = pending.then(() => this._hass.callService(
      "number", "set_value", { entity_id: entityId, value: resolved }
    ));
    this._workParameterSave.catch(async (error) => alert(await this._localizedServiceError(error)));
  }

  _bindHeightWheels() {
    this.querySelectorAll("[data-height-wheel]").forEach((wheel) => {
      if (wheel.dataset.bound === "true") return;
      const selected = wheel.querySelector(".height-wheel-option.is-selected");
      if (selected) {
        this._heightWheelScrollToOption(wheel, selected, "auto");
        wheel.dataset.lastSaved = selected.dataset.heightWheelOption;
      }
      wheel.dataset.bound = "true";
      const markUserScroll = () => {
        wheel._heightUserScrollUntil = Date.now() + 1500;
      };
      wheel.addEventListener("pointerdown", markUserScroll, { passive: true });
      wheel.addEventListener("touchmove", markUserScroll, { passive: true });
      wheel.addEventListener("keydown", (event) => {
        if (["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End"].includes(event.key)) markUserScroll();
      });
      wheel.addEventListener("wheel", (event) => {
        markUserScroll();
        const scale = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? wheel.clientHeight : 1;
        wheel.scrollTop += event.deltaY * scale;
        event.preventDefault();
        event.stopPropagation();
      }, {passive: false});
      wheel.addEventListener("scroll", () => {
        if (this._heightWheelLock === wheel || Date.now() > (wheel._heightUserScrollUntil || 0)) return;
        if (!wheel.closest("[data-height-picker]")?.classList.contains("is-open") || !wheel.clientHeight) return;
        markUserScroll();
        clearTimeout(wheel._heightTimer);
        wheel._heightTimer = setTimeout(() => {
          if (this._heightWheelLock === wheel || !wheel.isConnected || !wheel.clientHeight ||
              !wheel.closest("[data-height-picker]")?.classList.contains("is-open")) return;
          const nearest = this._heightWheelNearestOption(wheel);
          if (!nearest) return;
          this._setHeightWheelValue(wheel, Number(nearest.dataset.heightWheelOption));
        }, 140);
      }, { passive: true });
    });
  }

  _actions(
    group,
    key
  ) {
    const mower =
      group.entities.lawn_mower;

    const list = [];
    const transportLocked = this._transportLayoutLocked(key);
    const upgrading = this._isFirmwareUpgrading(group);

    if (transportLocked) {
      list.push(
        this._action(
          "mdi:play",
          this._reportText("start"),
          mower,
          "lawn_mower",
          "start_mowing",
          "primary",
          true
        ),
        this._action(
          "mdi:home-import-outline",
          this._reportText("return_home"),
          mower,
          "lawn_mower",
          "dock",
          "secondary",
          true
        )
      );
    }

    if (
      !transportLocked &&
      [
        "standby",
        "docked",
        "idle",
        "charging",
      ].includes(key)
    ) {
      list.push(
        this._action(
          "mdi:play",
          this._reportText("start"),
          mower,
          "lawn_mower",
          "start_mowing",
          "primary",
          upgrading || this._errorBannerSecondsLeft() > 0,
          "data-start-job=\"true\""
        )
      );
    }

    const batteryEntity = group.entities.battery_level;
    const chargeStatus = Number(
      batteryEntity?.attributes?.charge_status ??
      mower?.attributes?.charge_status
    );
    const chargingText = [
      key,
      batteryEntity?.attributes?.icon,
      mower?.state,
      mower?.attributes?.activity,
      mower?.attributes?.status,
    ].filter(Boolean).join(" ").toLowerCase();
    const isCharging =
      (Number.isFinite(chargeStatus) && chargeStatus > 0) ||
      chargingText.includes("charging") ||
      chargingText.includes("battery-charging") ||
      chargingText.includes("充电");
    // Return to the charger is meaningless while already docked or charging, so the button is disabled.
    const returnHomeDisabled = upgrading || isCharging || key === "charging" || key === "docked";
    if (!transportLocked && (key === "standby" || key === "charging" || key === "docked")) {
      list.push(
        this._action(
          "mdi:home-import-outline",
          this._reportText("return_home"),
          mower,
          "lawn_mower",
          "dock",
          "secondary",
          returnHomeDisabled
        )
      );
    }

    if (
      !transportLocked &&
      [
        "mowing",
        "working",
      ].includes(key)
    ) {
      list.push(
        this._action(
          "mdi:pause",
          this._reportText("pause"),
          mower,
          "lawn_mower",
          "pause",
          "primary",
          upgrading
        ),

        this._action(
          "mdi:home-import-outline",
          this._reportText("return_home"),
          mower,
          "lawn_mower",
          "dock",
          "secondary",
          // While mowing only pause is allowed. Return to dock can be tapped only after pausing.
          true
        )
      );
    }

    if (!transportLocked && key === "taskpaused") {
      list.push(
        this._action(
          "mdi:play",
          this._reportText("resume"),
          mower,
          "lawn_mower",
          "start_mowing",
          "primary",
          upgrading
        ),
        this._action(
          "mdi:stop",
          this._reportText("end_job"),
          group.entities.end_current_job,
          "button",
          "press",
          "danger",
          upgrading,
          "data-banner-exempt=\"true\""
        ),
        this._action(
          "mdi:home-import-outline",
          this._reportText("return_home"),
          mower,
          "lawn_mower",
          "dock",
          "secondary",
          upgrading
        )
      );
    }

    if (
      !transportLocked &&
      [
        "returning",
        "return",
      ].includes(key)
    ) {
      list.push(
        this._action(
          "mdi:home-off",
          this._reportText("cancel_return"),
          group.entities
            .cancel_return_to_dock,
          "button",
          "press",
          "secondary",
          upgrading
        )
      );
    }

    return `
      <section class="actions">

        <div class="section-head">
          <span>${this._reportText("controls")}</span>
        </div>

        ${this._workParameters(group, key)}

        <div class="actions-grid">

          ${
            list.join("") ||
            `<small class="muted">
              ${key === "mapping" ? this._reportText("mapping_wait") : this._reportText("no_actions_available")}
            </small>`
          }

        </div>

      </section>
    `;
  }

  _action(
    icon,
    label,
    entity,
    domain,
    service,
    tone = "secondary",
    disabled = false,
    extra = ""
  ) {
    if (!entity?.entity_id && !disabled) {
      return "";
    }
    // While the red fault banner or the yellow self-check banner is showing, pause, return, start, and the other actions cannot be tapped.
    // End job is the exception. Buttons that were already disabled do not get data-banner-lock, so the countdown ending does not enable them by mistake.
    if (!disabled && this._bannerBlocksControls() && !extra.includes("data-banner-exempt")) {
      disabled = true;
      extra = `${extra} data-banner-lock="true"`.trim();
    }

    return `
        <button
          type="button"
          class="control-button ${tone}"
          ${entity?.entity_id ? `data-domain="${domain}" data-service="${service}" data-entity="${this._esc(entity.entity_id)}"` : ""}
          ${disabled || !entity?.entity_id ? "disabled aria-disabled=\"true\"" : ""}
          ${extra}>

          <ha-icon
            icon="${icon}">
          </ha-icon>

          <span>
            ${label}
          </span>

        </button>
      `;
  }

  _selectedScheduleJob(group) {
    const entity = group?.entities?.schedule;
    const jobs = Array.isArray(entity?.attributes?.scheduled_jobs)
      ? entity.attributes.scheduled_jobs
      : [];
    const selectedName = value(entity) || entity?.attributes?.options?.[0] || "";
    return jobs.find((job) => job?.task_name === selectedName) || {};
  }

  _scheduleAreaOptions(group) {
    // Zone hashes inside a schedule are resolved through the lookup table as zone:{id}.
    const hashes = Array.isArray(this._selectedScheduleJob(group).zone_hashes)
      ? this._selectedScheduleJob(group).zone_hashes.map(String).filter(Boolean)
      : [];
    const hashKeys = group?.entities?.immediate_work_area?.attributes?.area_hash_keys || {};
    const options = [];
    for (const hash of hashes) {
      const option = hashKeys[hash];
      if (option && !options.includes(option)) options.push(option);
    }
    return options;
  }

  async _startPlannedJob(button) {
    const groups = this._groups();
    const group = groups.find((item) => item.id === this._selected) || groups[0];
    const areas = group ? this._scheduleAreaOptions(group) : [];
    const areaEntity = group?.entities?.immediate_work_area?.entity_id;
    if (areas.length && areaEntity) {
      try {
        await this._hass.callService(
          "mammotion", "select_work_areas", { entity_id: areaEntity, areas }
        );
      } catch (error) {
        alert(await this._localizedServiceError(error));
        return;
      }
    }
    await this._call(button.dataset.domain, button.dataset.service, button.dataset.entity);
  }

  _scheduleZoneLabel(option, zoneNames, allAreas, areaOptions) {
    const label = this._workAreaOptionLabel(option, allAreas, zoneNames, areaOptions);
    return label && !this._isAllWorkAreasOption(option, allAreas) ? label : "";
  }

  _scheduleAreaNamesFromArea(group, hashes) {
    const area = group?.entities?.immediate_work_area;
    const hashKeys = area?.attributes?.area_hash_keys || {};
    const zoneNames = this._zoneNamesForWorkAreas(group);
    const allAreas = area?.attributes?.all_areas_option || "__all_areas__";
    const areaOptions = area?.attributes?.area_options || [];
    const labels = [];
    for (const hash of hashes) {
      const option = hashKeys[hash];
      if (!option) continue;
      const label = this._scheduleZoneLabel(option, zoneNames, allAreas, areaOptions);
      if (label && !labels.includes(label)) labels.push(label);
    }
    return labels;
  }

  _scheduleAreaNamesFromMap(hashes) {
    // The cloud has no immediate work-area entity. Map areas use the same hash_visual set as local mode.
    const zones = Array.isArray(this._lawnMapData?.zones) ? this._lawnMapData.zones : [];
    if (!zones.length) return [];
    const labels = [];
    for (const hash of hashes) {
      const zone = zones.find((item) => {
        const visual = zoneSelectionKey(item);
        return visual === hash || String(item?.hash ?? "") === hash;
      });
      if (!zone) continue;
      const zoneId = zone.zone_id ?? zone.id;
      if (zoneId == null || zoneId === "") continue;
      const label = zoneDisplayName(zone, zones.indexOf(zone), this._reportText("zone_name"), zones);
      if (label && !labels.includes(label)) labels.push(label);
    }
    return labels;
  }

  _scheduleAreaNames(group, job) {
    const hashes = Array.isArray(job?.zone_hashes)
      ? job.zone_hashes.map(String).filter(Boolean)
      : [];
    if (!hashes.length) return job?.zone_count ?? null;
    const labels = this._scheduleAreaNamesFromArea(group, hashes);
    const resolved = labels.length ? labels : this._scheduleAreaNamesFromMap(hashes);
    if (!resolved.length) return job?.zone_count ?? null;
    const separator = reportLanguage(this._hass) === "zh" ? "、" : ", ";
    return resolved.join(separator);
  }

  _hidesCuttingHeight(group) {
    // On models whose blade height is set by a knob, neither schedules nor job reports show blade height.
    const family = group?.entities?.lawn_mower?.attributes?.mower_family || this._mowerFamily;
    return family === "yuka";
  }

  _schedule(group) {
    const entity =
      group.entities.schedule;
    // A scheduled job can be run immediately only while idle. During an error-code banner countdown it cannot be tapped, same as Start.
    const unbound = this._deviceUnbound(group);
    const startNowDisabled =
      unbound || this._status(group).key !== "standby" || this._isFirmwareUpgrading(group) || this._errorBannerSecondsLeft() > 0;

    // "no_tasks" is the select's placeholder state (oauth_select.py), not a job.
    const options = (entity?.attributes?.options || []).filter((option) => option !== "no_tasks");
    const selected = this._selectedScheduleJob(group);
    const weekdays = this._scheduleWeekdays(selected.weekdays);
    const detailItems = [
      ["mdi:clock-outline", this._reportText("next_mowing"), this._nextScheduleLabel(selected.trigger_time, selected.weekdays)],
      ["mdi:calendar-week", this._reportText("repeats"), weekdays, "repeats"],
      ["mdi:map-marker-multiple-outline", this._reportText("zones"), this._scheduleAreaNames(group, selected), "areas"],
      ["mdi:speedometer", this._reportText("speed"), selected.speed == null ? null : `${Number(selected.speed).toFixed(1)} m/s`],
      ["mdi:content-cut", this._reportText("cutting_height"), this._hidesCuttingHeight(group) || selected.cutting_height_mm == null ? null : `${selected.cutting_height_mm} mm`],
      ["mdi:arrow-expand-horizontal", this._reportText("path_spacing"), selected.path_spacing_cm == null ? null : `${selected.path_spacing_cm} cm`],
    ].filter(([, , current]) => current !== undefined && current !== null && current !== "");

    return `
      <section class="schedule">

        <div class="section-head">

          <span>
            ${this._reportText("schedule")}
          </span>

          <span class="section-hint">
            ${
              options.length
                ? this._reportText("next_mowing")
                : ""
            }
          </span>

        </div>

        ${
          options.length
            ? `
              <div class="schedule-controls">

                <div class="schedule-picker${this._scheduleMenuOpen ? " is-open" : ""}" data-schedule-picker>
                  <button
                    type="button"
                    class="schedule-picker-toggle"
                    data-schedule-toggle
                    aria-haspopup="listbox"
                    aria-expanded="${this._scheduleMenuOpen ? "true" : "false"}"
                    aria-label="${this._esc(this._reportText("schedule"))}"
                    ${unbound ? "disabled" : ""}>
                    <span>${this._esc(value(entity) || options[0] || "")}</span>
                    <ha-icon icon="mdi:chevron-down" aria-hidden="true"></ha-icon>
                  </button>
                  <div class="schedule-picker-menu" role="listbox">
                    ${options.map((option) => {
                      const selected = option === value(entity);
                      return `<button type="button" class="schedule-picker-option${selected ? " is-selected" : ""}" role="option" aria-selected="${selected ? "true" : "false"}" data-schedule-option="${this._esc(option)}"><span>${this._esc(option)}</span>${selected ? "<ha-icon icon=\"mdi:check\" aria-hidden=\"true\"></ha-icon>" : ""}</button>`;
                    }).join("")}
                  </div>
                </div>

                ${
                  this._action(
                    "mdi:play-circle-outline",
                    this._reportText("start_now"),
                    group.entities
                      .start_planned_mowing,
                    "button",
                    "press",
                    "primary",
                    startNowDisabled,
                    this._status(group).key === "standby" ? "data-start-job=\"true\"" : ""
                  )
                }

              </div>

              <div class="schedule-details">
                <div class="schedule-state ${selected.enabled === false ? "disabled" : "enabled"}">
                  <i></i>${this._reportText(selected.enabled === false ? "disabled" : "enabled")}
                </div>
                <div class="schedule-detail-grid">
                  ${detailItems.map(([icon, label, current, kind]) => `
                    <span>
                      <ha-icon icon="${icon}"></ha-icon>
                      <small>${label}</small>
                      <b${kind === "repeats" ? ` title="${this._esc(current)}"` : ""}>${this._esc(current)}</b>
                    </span>
                  `).join("")}
                </div>
              </div>
            `
            : `
              <div class="schedule-empty">

                <ha-icon
                  icon="mdi:calendar-blank-outline">
                </ha-icon>

                <span>
                  ${this._reportText("no_schedule")}
                </span>

              </div>
            `
        }

      </section>
    `;
  }

  _parseScheduleClock(raw) {
    const match = /^(\d{1,2}):(\d{2})(?::(\d{2}))?$/.exec(String(raw ?? "").trim());
    if (!match) return null;
    const hour = Number(match[1]);
    const minute = Number(match[2]);
    if (hour > 23 || minute > 59) return null;
    return { hour, minute };
  }

  _nextScheduleDate(clock, weekdays) {
    const order = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];
    const allowed = Array.isArray(weekdays)
      ? weekdays
          .map((day) => order.indexOf(String(day).toLowerCase()))
          .filter((index) => index >= 0)
      : [];
    const now = new Date();
    const timeZone = this._hass?.config?.time_zone || undefined;
    const parts = new Intl.DateTimeFormat("en-US", {
      timeZone, year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
    }).formatToParts(now);
    const part = (type) => Number(parts.find((item) => item.type === type)?.value);
    // Treat the HA-local calendar fields as UTC solely for calendar arithmetic.
    const localNow = Date.UTC(part("year"), part("month") - 1, part("day"),
      part("hour"), part("minute"), part("second"), now.getUTCMilliseconds());
    for (let offset = 0; offset < 8; offset += 1) {
      const candidate = new Date(Date.UTC(
        part("year"),
        part("month") - 1,
        part("day") + offset,
        clock.hour,
        clock.minute,
        0,
        0
      ));
      if (candidate.getTime() <= localNow) continue;
      if (!allowed.length || allowed.includes(candidate.getUTCDay())) return candidate;
    }
    return null;
  }

  _nextScheduleLabel(triggerTime, weekdays) {
    // Plans store a clock time plus repeat weekdays, not a calendar date.
    const clock = this._parseScheduleClock(triggerTime);
    const next = clock ? this._nextScheduleDate(clock, weekdays) : null;
    if (!next) return triggerTime;
    const locale = this._hass?.locale?.language || this._hass?.config?.language;
    return new Intl.DateTimeFormat(locale, {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      timeZone: "UTC",
    }).format(next);
  }

  _scheduleWeekdays(weekdays) {
    if (!Array.isArray(weekdays) || !weekdays.length) return "";
    const order = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];
    const locale = this._hass?.locale?.language || this._hass?.config?.language || "en";
    const formatter = new Intl.DateTimeFormat(locale, { weekday: "short", timeZone: "UTC" });
    return weekdays
      .map((day) => {
        const index = order.indexOf(day);
        return index < 0 ? day : formatter.format(new Date(Date.UTC(2024, 0, 7 + index)));
      })
      .join(" · ");
  }

  _workedAreaText(group) {
    // The first job figure is area already mowed, not the whole job area.
    const total = num(this._state(group, "work_area"));
    const remain = num(this._state(group, "remain_area"));
    let worked = null;
    if (total != null && remain != null) worked = Math.max(0, total - remain);
    else if (total != null) {
      const progress = num(this._state(group, "work_progress"));
      if (progress != null) {
        worked = Math.max(0, total * Math.min(100, Math.max(0, progress)) / 100);
      }
    }
    if (worked == null) return "—";
    return `${worked.toFixed(1)} m²`;
  }

  _formatLeftTime(raw) {
    // left_time is minutes. 1587 min is 26 hours 27 minutes, not 1587.0 min.
    if (raw == null || raw === "") return "—";
    const total = Number(raw);
    if (!Number.isFinite(total) || total < 0) return "—";
    const minutesTotal = Math.round(total);
    const hours = Math.floor(minutesTotal / 60);
    const minutes = minutesTotal % 60;
    const lang = reportLanguage(this._hass);
    if (lang === "zh") return hours ? `${hours}小时${minutes}分钟` : `${minutes}分钟`;
    if (lang === "de") return hours ? `${hours} Std ${minutes} Min` : `${minutes} Min`;
    return hours ? `${hours} h ${minutes} min` : `${minutes} min`;
  }

  _formatReportDuration(raw) {
    const total = Number(raw);
    if (!Number.isFinite(total) || total < 0) return raw;
    const secondsTotal = Math.round(total);
    const hours = Math.floor(secondsTotal / 3600);
    const minutes = Math.floor((secondsTotal % 3600) / 60);
    const seconds = secondsTotal % 60;
    const lang = reportLanguage(this._hass);
    if (lang === "zh") {
      return `${hours ? `${hours}小时` : ""}${hours || minutes ? `${minutes}分` : ""}${seconds}秒`;
    }
    if (lang === "fr") {
      return `${hours ? `${hours} h ` : ""}${hours || minutes ? `${minutes} min ` : ""}${seconds} s`.trim();
    }
    if (lang === "de") {
      return `${hours ? `${hours} Std ` : ""}${hours || minutes ? `${minutes} Min ` : ""}${seconds} Sek`.trim();
    }
    return `${hours ? `${hours} h ` : ""}${hours || minutes ? `${minutes} min ` : ""}${seconds} sec`.trim();
  }

  _cloudReportSummary(attrs) {
    const labels = {
      en: ["Work summary", "Jobs", "Total area", "Time saved", "Carbon reduction",
        "Ending job…", "Updating work summary…", "Refreshing summary…",
        "Summary has not updated yet", "Refresh failed; showing previous data",
        "Waiting for the mower to confirm the job has ended", "No summary available"],
      zh: ["作业汇总", "作业次数", "总作业面积", "节省时间", "减碳量",
        "正在结束作业…", "作业汇总生成中…", "正在刷新汇总…",
        "汇总暂未更新", "刷新失败，保留上次数据",
        "尚未收到设备结束作业的确认", "暂无汇总数据"],
      fr: ["Bilan des tâches", "Tâches", "Surface totale", "Temps économisé", "Réduction carbone",
        "Arrêt en cours…", "Mise à jour du bilan…", "Actualisation…",
        "Bilan pas encore mis à jour", "Échec ; données précédentes conservées",
        "En attente de confirmation de fin", "Aucun bilan disponible"],
      de: ["Auftragsübersicht", "Aufträge", "Gesamtfläche", "Gesparte Zeit", "CO₂-Einsparung",
        "Auftrag wird beendet…", "Übersicht wird erstellt…", "Wird aktualisiert…",
        "Übersicht noch nicht aktualisiert", "Fehler; bisherige Daten werden angezeigt",
        "Bestätigung des Auftragsendes ausstehend", "Keine Übersicht verfügbar"],
    };
    const text = labels[reportLanguage(this._hass)] || labels.en;
    const summary = attrs.work_report_summary;
    const statusIndex = { ending: 5, generating: 6, refreshing: 7, stale: 8, error: 9, end_unconfirmed: 10 };
    const status = text[statusIndex[attrs.work_report_summary_status]];
    const values = [
      ["workCount", 1, "", "", null],
      ["totalWorkArea", 2, "㎡", "K㎡", 1000],
      ["saveTime", 3, "min", "h", 60],
      ["carbonReduction", 4, "g", "kg", 1000],
    ];
    const stat = (value, unit, largeUnit, divisor) => {
      if (value === null || value === undefined || value === "") {
        return { text: "—", unit: "" };
      }
      const number = Number(value);
      if (!Number.isFinite(number)) return { text: String(value), unit };
      if (divisor && Math.abs(number) >= divisor) {
        return { text: (number / divisor).toFixed(1), unit: largeUnit };
      }
      const rounded = Math.round(number * 100) / 100;
      return { text: String(rounded), unit };
    };
    return `<div class="report-history-summary">
      <div class="section-head"><span>${text[0]}</span></div>
      ${status ? `<p role="status">${status}</p>` : ""}
      ${summary ? `<div class="report-history-metrics">${values.map(([key, label, unit, largeUnit, divisor]) => {
        const current = stat(summary[key], unit, largeUnit, divisor);
        return `<span class="report-history-stat"><b>${this._esc(current.text)}${current.unit ? `<small>${this._esc(current.unit)}</small>` : ""}</b><small>${text[label]}</small></span>`;
      }).join("")}</div>` : `<div class="reports-empty">${text[11]}</div>`}
    </div>`;
  }

  _reports(group) {
    const cloud = group.entities.lawn_mower?.attributes;
    if (cloud && Object.prototype.hasOwnProperty.call(cloud, "work_report_summary_status")) {
      return this._cloudWorkReport(cloud, group);
    }
    const reports =
      group.entities.task_report
        ?.attributes
        ?.task_reports ||
      group.entities.lawn_mower
        ?.attributes
        ?.task_reports ||
      [];

    if (!reports.length) {
      return `
        <section class="reports">

          <div class="section-head">
            <span>
              ${this._reportText(
                "job_reports"
              )}
            </span>
          </div>

          <div class="reports-empty">

            <ha-icon
              icon="mdi:file-document-outline">
            </ha-icon>

            <span>
              ${this._reportText(
                "no_job_reports"
              )}
            </span>

          </div>

        </section>
      `;
    }

    const item = reports[0];
    const attrs = group.entities.task_report?.attributes || {};
    const status = String(attrs.job_status || "").toLowerCase();
    const statusKey = status === "completed"
      ? "completed"
      : status === "interrupted"
        ? "interrupted"
        : status === "user_ended"
          ? "user_ended"
          : "job_report";
    const statusIcon = status === "completed"
      ? "mdi:check-circle-outline"
      : status === "interrupted"
        ? "mdi:alert-circle-outline"
        : "mdi:file-document-check-outline";
    const statusTone = ["completed", "interrupted", "user_ended"].includes(status)
      ? status
      : "neutral";
    const timestamp = attrs.end_time || attrs.update_time || "";
    const metrics = [
      ["area", attrs.area],
      ["duration", this._formatReportDuration(attrs.duration)],
      ["completion", attrs.completion],
      ["speed", attrs.speed],
      ["cutting_height", this._hidesCuttingHeight(group) ? null : attrs.cut_height],
      ["path_spacing", attrs.path_spacing],
      ["energy_consumption", attrs.energy_consumption],
      ["remaining", attrs.remaining_area],
      ["time_left", this._formatReportDuration(attrs.remaining_time)],
    ].filter(([, current]) => current !== undefined && current !== null && current !== "");

    return `
      <section class="reports">

        <div class="section-head">

          <span>
            ${this._reportText(
              "job_reports"
            )}
          </span>

          <span class="section-hint">
            <button type="button" class="report-link" data-report-url="${this._esc(reports[0]?.view_url || "")}">
              ${this._reportText("view_all")}
            </button>
          </span>

        </div>

        <button type="button" class="report-summary" data-report-url="${this._esc(item.view_url || "")}">
          <span class="report-result ${statusTone}">
            <ha-icon icon="${statusIcon}"></ha-icon>
            ${this._reportText(statusKey)}
          </span>
          ${timestamp ? `<strong class="report-time">${this._esc(timestamp)}</strong>` : ""}
          <span class="report-metrics">
            ${metrics.map(([label, current]) => `
              <span><small>${this._reportText(label)}</small><b>${this._esc(current)}</b></span>
            `).join("")}
          </span>
        </button>

        ${reports.length > 1 ? `<div class="recent-report-list">${reports.slice(1, 5).map((report, index) => `
          <button type="button" class="recent-report-row" data-report-url="${this._esc(report.view_url || "")}">
            <ha-icon icon="mdi:file-clock-outline"></ha-icon>
            <span><b>${this._esc(report.title && report.title !== "task_report" ? report.title : `${this._reportText("job_report")} ${index + 2}`)}</b></span>
            <ha-icon icon="mdi:chevron-right"></ha-icon>
          </button>`).join("")}</div>` : ""}

      </section>
    `;
  }

  _cloudReportList(attrs) {
    const listed = Array.isArray(attrs?.cloud_work_reports) ? attrs.cloud_work_reports : [];
    const reports = listed.filter((item) => item && typeof item === "object");
    if (reports.length) return reports;
    return attrs?.cloud_work_report ? [attrs.cloud_work_report] : [];
  }

  _cloudReportPreview(report, compact = false, hideCuttingHeight = false) {
    const date = (value) => {
      const number = Number(value);
      if (!Number.isFinite(number) || number <= 0) return "";
      const epochMs = number > 10_000_000_000 ? number : number * 1000;
      const parsed = new Date(epochMs);
      if (Number.isNaN(parsed.getTime())) return "";
      const timeZone = this._hass?.config?.time_zone;
      const parts = new Intl.DateTimeFormat("en-US", {
        timeZone: timeZone || undefined,
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hourCycle: "h23",
      }).formatToParts(parsed);
      const part = (type) => parts.find((item) => item.type === type)?.value || "";
      return `${part("year")}-${part("month")}-${part("day")} ${part("hour")}:${part("minute")}:${part("second")}`;
    };
    const withUnit = (value, suffix, decimals) => {
      const number = Number(value);
      if (!Number.isFinite(number)) return "";
      const text = decimals == null ? String(number) : number.toFixed(decimals);
      return `${text}${suffix}`;
    };
    // energyConsume is watt-hours. Below 0.001 kWh, show <0.001, the same as the App.
    const energyKwh = (value) => {
      const wattHours = Number(value);
      if (!Number.isFinite(wattHours)) return "";
      const kilowattHours = wattHours / 1000;
      if (kilowattHours < 0.001) return "<0.001 kWh";
      return withUnit(kilowattHours, " kWh", 3);
    };
    const metric = (label, value) => value === null || value === undefined || value === "" ? "" :
      `<span><small>${this._reportText(label)}</small><b>${this._esc(value)}</b></span>`;
    const status = { 3: "user_ended", 4: "interrupted", 5: "completed" }[report.workResult] || "job_report";
    const statusIcon = status === "completed"
      ? "mdi:check-circle-outline"
      : status === "interrupted"
        ? "mdi:alert-circle-outline"
        : "mdi:file-document-check-outline";
    const statusTone = ["completed", "interrupted", "user_ended"].includes(status) ? status : "neutral";
    const timestamp = date(report.endWorkTime);
    const view = report.view_url || report.viewUrl || "";
    const card = `
      <span class="report-result ${statusTone}">
        <ha-icon icon="${statusIcon}"></ha-icon>
        ${this._reportText(status)}
      </span>
      ${timestamp ? `<strong class="report-time">${this._esc(timestamp)}</strong>` : ""}
      <span class="report-metrics">
        ${metric("area", withUnit(report.workArea, "㎡"))}
        ${metric("duration", this._formatReportDuration(report.workTimeUsed))}
        ${metric("completion", withUnit(report.workProgress, "%"))}
        ${compact ? "" : `
        ${metric("speed", withUnit(report.workSpeed, " m/s", 2))}
        ${hideCuttingHeight ? "" : metric("cutting_height", withUnit(report.knifeHeight, " mm"))}
        ${metric("path_spacing", withUnit(report.channelWidth, " cm"))}
        ${metric("energy_consumption", energyKwh(report.energyConsume))}
        ${metric("remaining", withUnit(report.workAreaRes, "㎡"))}
        ${metric("time_left", this._formatReportDuration(report.workTimeRes))}
        `}
      </span>`;
    return view
      ? `<button type="button" class="report-summary" data-report-url="${this._esc(view)}">${card}</button>`
      : `<div class="report-summary">${card}</div>`;
  }

  _cloudWorkReport(attrs, group) {
    const labels = {
      en: ["Waiting for the new job report…", "New job report is not available yet"],
      zh: ["正在等待新的作业报告…", "新作业报告暂未就绪"],
      fr: ["Rapport en attente…", "Nouveau rapport pas encore disponible"],
      de: ["Neuer Bericht ausstehend…", "Neuer Bericht noch nicht verfügbar"],
    };
    const text = labels[reportLanguage(this._hass)] || labels.en;
    const status = attrs.work_report_summary_status;
    const notice = status === "generating" ? text[0] : status === "stale" ? text[1] : "";
    const report = this._cloudReportList(attrs)[0];
    const heading = `<div class="section-head"><span>${this._reportText("job_reports")}</span><span class="section-hint"><button type="button" class="report-link" data-report-history>${this._reportText("report_history")}</button></span></div>`;
    if (!report) {
      return `<section class="reports">${heading}${notice ? `<p role="status">${notice}</p>` : ""}<div class="reports-empty"><ha-icon icon="mdi:file-document-outline"></ha-icon><span>${this._reportText("no_job_reports")}</span></div></section>`;
    }
    return `<section class="reports">${heading}
      ${notice ? `<p role="status">${notice}</p>` : ""}
      ${this._cloudReportPreview(report, false, this._hidesCuttingHeight(group))}
    </section>`;
  }

  _syncReportHistory(group) {
    let backdrop = this.querySelector(".report-history-backdrop");
    if (!this._reportHistoryOpen || !group) {
      backdrop?.remove();
      return;
    }
    const attrs = group.entities?.lawn_mower?.attributes || {};
    const deviceId = attrs.cloud_device_id || "";
    const latestId = this._cloudReportList(attrs)[0]?.workId || "";
    const stamp = `${deviceId}:${latestId}`;
    if (deviceId && this._reportHistoryStamp !== stamp) {
      this._reportHistoryStamp = stamp;
      this._reportHistoryItems = null;
      this._reportHistoryHasMore = false;
      this._loadCloudHistory(deviceId, stamp);
    }
    const html = this._cloudReportHistoryHtml(attrs);
    if (!backdrop) {
      backdrop = document.createElement("div");
      backdrop.className = "report-history-backdrop";
      this.appendChild(backdrop);
    }
    if (backdrop._historyHtml !== html) {
      const scrollTop = backdrop.querySelector(".report-history-body")?.scrollTop || 0;
      backdrop._historyHtml = html;
      backdrop.innerHTML = html;
      const body = backdrop.querySelector(".report-history-body");
      if (body) body.scrollTop = scrollTop;
    }
  }

  async _loadCloudHistory(deviceId, stamp) {
    if (!this._hass?.callApi) return;
    try {
      const data = await this._hass.callApi("GET", `mammotion/work_reports/${encodeURIComponent(deviceId)}`);
      if (this._reportHistoryStamp !== stamp || !this._reportHistoryOpen) return;
      const items = Array.isArray(data?.reports)
        ? data.reports.filter((item) => item && typeof item === "object")
        : [];
      if (!items.length) return;
      this._reportHistoryItems = items;
      this._reportHistoryHasMore = Boolean(data?.has_more);
      const groups = this._groups();
      const group = groups.find((item) => item.id === this._selected) || groups[0];
      this._syncReportHistory(group);
    } catch (_error) {
      // The latest card on the entity stays visible when the full list cannot be loaded.
    }
  }

  async _loadMoreCloudHistory(deviceId) {
    if (this._reportHistoryLoading || !this._reportHistoryHasMore || !this._hass?.callApi) return;
    const stamp = this._reportHistoryStamp;
    this._reportHistoryLoading = true;
    const groups = this._groups();
    const group = groups.find((item) => item.id === this._selected) || groups[0];
    this._syncReportHistory(group);
    try {
      const offset = Array.isArray(this._reportHistoryItems) ? this._reportHistoryItems.length : 0;
      const data = await this._hass.callApi(
        "GET",
        `mammotion/work_reports/${encodeURIComponent(deviceId)}?offset=${offset}`
      );
      if (this._reportHistoryStamp !== stamp || !this._reportHistoryOpen) return;
      const items = Array.isArray(data?.reports)
        ? data.reports.filter((item) => item && typeof item === "object")
        : [];
      const current = Array.isArray(this._reportHistoryItems) ? this._reportHistoryItems : [];
      const seen = new Set(current.map((item) => item.workId).filter(Boolean));
      this._reportHistoryItems = current.concat(items.filter((item) => !item.workId || !seen.has(item.workId)));
      this._reportHistoryHasMore = Boolean(data?.has_more);
    } catch (_error) {
      // Keep the reports already on screen. The button stays so the next page can be tried again.
    } finally {
      this._reportHistoryLoading = false;
      if (this._reportHistoryOpen && this._reportHistoryStamp === stamp) {
        const latestGroups = this._groups();
        const latestGroup = latestGroups.find((item) => item.id === this._selected) || latestGroups[0];
        this._syncReportHistory(latestGroup);
      }
    }
  }

  _cloudReportHistoryHtml(attrs) {
    const summaryText = this._cloudReportSummary(attrs);
    const loaded = Array.isArray(this._reportHistoryItems) ? this._reportHistoryItems : [];
    const reports = loaded.length ? loaded : this._cloudReportList(attrs).slice(0, 3);
    const cards = reports.length
      ? reports.map((report) => this._cloudReportPreview(report, true)).join("")
      : `<div class="reports-empty"><span>${this._reportText("no_job_reports")}</span></div>`;
    const moreLabel = this._reportText(this._reportHistoryLoading ? "loading_more" : "view_more");
    const more = this._reportHistoryHasMore
      ? `<button type="button" class="report-history-more" data-report-history-more ${this._reportHistoryLoading ? "disabled" : ""}>${this._esc(moreLabel)}</button>`
      : "";
    return `<section class="report-history-panel" role="dialog" aria-label="${this._esc(this._reportText("report_history"))}">
      <div class="report-history-head"><strong>${this._esc(this._reportText("report_history"))}</strong><button type="button" data-report-history-close aria-label="${this._esc(this._reportText("close"))}">×</button></div>
      <div class="report-history-body">
        ${summaryText}
        <div class="report-history-list">${cards}${more}</div>
      </div>
    </section>`;
  }

  _gps(group) {
    const tracker =
      group?.entities?.location;

    const lat =
      Number(
        tracker?.attributes
          ?.latitude
      );

    const lon =
      Number(
        tracker?.attributes
          ?.longitude
      );

    return Number.isFinite(lat) &&
      Number.isFinite(lon) &&
      Math.abs(lat) <= 90 &&
      Math.abs(lon) <= 180
      ? [lat, lon]
      : null;
  }

  _mowerDeviceId(group) {
    // Tracker attributes are wiped while that entity is unavailable, which is
    // exactly when the lawn placeholder used to stick. The registry id does not move.
    const fromState = group?.entities?.location?.attributes?.device_id;
    if (fromState) return String(fromState);
    const match = (this._entities || []).find((entity) =>
      entity?.device_id === group?.id && String(entity.unique_id || "").endsWith("_device_tracker")
    );
    const uniqueId = String(match?.unique_id || "");
    const suffix = "_device_tracker";
    return uniqueId.endsWith(suffix) ? uniqueId.slice(0, -suffix.length) : "";
  }

  _scheduleLawnMapRetry(requestToken) {
    if ((this._lawnMapFailures || 0) >= 4) return;
    this._lawnMapFailures = (this._lawnMapFailures || 0) + 1;
    window.clearTimeout(this._lawnMapRetryTimer);
    this._lawnMapRetryTimer = window.setTimeout(() => {
      this._lawnMapRetryTimer = null;
      if (!this.isConnected || requestToken !== this._lawnMapRequestToken) return;
      if (this._lawnMapData?.available) return;
      this._lawnMapRequested = false;
      const groups = this._groups();
      const group = groups.find((item) => item.id === this._selected) || groups[0];
      if (group && this.querySelector("#leaflet-map")) this._updateMap(group);
    }, 2000);
  }

  _requestLawnMap(group) {
    const deviceId = this._mowerDeviceId(group);
    if (this._lawnMapRequested || !deviceId || !this._hass?.fetchWithAuth) return Promise.resolve();
    this._lawnMapRequested = true;
    const requestToken = (this._lawnMapRequestToken || 0) + 1;
    this._lawnMapRequestToken = requestToken;
    const query = new URLSearchParams({
      device_id: deviceId,
      connection_mode: this._isLocalPanelGroup(group) ? "local" : "cloud",
      v: `${requestToken}-${Date.now()}`,
    });
    return this._panelFetch(`/api/mammotion/map?${query}`)
      .then((response) => {
        if (!response.ok) throw new Error(`Map HTTP ${response.status}`);
        return response.json();
      })
      .then((data) => {
        if (requestToken !== this._lawnMapRequestToken) return;
        const hadMap = Boolean(this._lawnMapData?.available);
        if (data?.cleared) {
          // The mower explicitly has no map. A failed query does not set cleared, and in that case the map currently shown is kept.
          this._lawnMapFailures = 0;
          this._lawnMapData = { available: false, cleared: true };
          this._noteLawnMapDataUpdated();
          this._mapRenderSignature = null;
          const container = this.querySelector("#leaflet-map");
          if (container) container.replaceChildren();
          this._setMapMessage(this._reportText("map_removed"), "location-empty");
          const fresh = this._groups().find((item) => item.id === this._selected) || group;
          if (fresh) this._refreshMapDependentSlots(fresh);
          return;
        }
        if (!data?.available) {
          // On a failed refresh, keep the map currently shown. Mark it unavailable and use the fallback map only when the first load fails.
          if (!hadMap) this._lawnMapData = data || { available: false };
          this._scheduleLawnMapRetry(requestToken);
          return;
        }
        this._lawnMapFailures = 0;
        this._lawnMapData = data;
        this._noteLawnMapDataUpdated();
        this.querySelectorAll("[data-map-mode='texture']").forEach((button) => {
          button.disabled = !data?.texture?.data_uri;
        });
        const container = this.querySelector("#leaflet-map");
        const fresh = this._groups().find((item) => item.id === this._selected) || group;
        if (fresh) {
          this._fillIfChanged(".schedule-slot", this._schedule(fresh));
          this._placeScheduleMenu();
        }
        if (!container || this._mapInteracting) {
          this._mapRenderPending = true;
          this._mapRenderSignature = null;
          return;
        }
        try {
          this._commitLawnMapRender(container, data, fresh);
        } catch (error) {
          console.debug("Mammotion lawn map render failed", error);
          if (!hadMap) this._lawnMapData = { available: false };
          this._scheduleLawnMapRetry(requestToken);
        }
      })
      .catch(() => {
        if (requestToken !== this._lawnMapRequestToken) return;
        if (!this._lawnMapData?.available) this._lawnMapData = { available: false };
        this._scheduleLawnMapRetry(requestToken);
      });
  }

  _updateMap(group) {
    const container =
      this.querySelector(
        "#leaflet-map"
      );

    if (!container) return;
    this._syncMapUpdatedTime(group);
    const tracker = group.entities.location;
    const structureSignature = this._mapStructureSignature(group);
    if (MAP_TRAIL_ENABLED) this._recordMapTrailPoint(group);
    if (this._lawnMapData?.available) {
      if (this._mapInteracting) {
        this._mapRenderPending = true;
      } else {
        const stage = container.querySelector(".lawn-map-stage");
        const needsFullRender = this._lawnMapNeedsFullRender();
        const sameStructure =
          !needsFullRender &&
          this._mapRenderSignature === structureSignature &&
          stage;
        // When the structure is unchanged, only move the mower marker and the trail. Replacing the whole innerHTML unloads the map for one frame, so it flickers while mowing.
        const patched = sameStructure && this._patchLawnMap(container, this._lawnMapData, group);
        if (!patched || needsFullRender) {
          this._commitLawnMapRender(container, this._lawnMapData, group);
        }
      }
      this._requestLawnMap(group);
      return;
    }
    this._requestLawnMap(group);

    if (
      !container ||
      !tracker?.entity_id
    ) {
      this._setMapMessage(
        this._reportText("location_unavailable"),
        "location-empty",
        this._reportText("waiting_mower_location")
      );

      return;
    }

    let mapCard =
      container.querySelector(
        "hui-map-card"
      );

    if (!mapCard) {
      mapCard =
        document.createElement(
          "hui-map-card"
        );

      container.replaceChildren(
        mapCard
      );

      try {
        mapCard.setConfig({
          type: "map",
          entities: [
            tracker.entity_id,
          ],
          default_zoom: 17,
          hours_to_show: 1,
          theme_mode: "auto",
        });
      } catch (error) {
        this._setMapMessage(
          this._reportText("map_load_failed"),
          "map-error"
        );

        return;
      }
    }

    mapCard.hass =
      this._hass;

    mapCard.style.display =
      "block";

    mapCard.style.height =
      "100%";

    const gps =
      this._gps(group);

    if (!gps) {
      this._setMapMessage(
        this._reportText("location_unavailable"),
        "location-empty",
        this._reportText("waiting_mower_location")
      );
    } else {
      this._clearMapMessage();
    }
  }

  _mapContainerAspect(container) {
    const rect = container?.getBoundingClientRect?.();
    return rect && rect.width > 0 && rect.height > 0 ? rect.width / rect.height : 1;
  }

  _currentMapViewRect(container) {
    const view = this._mapView || this._mapFitView || { cx: 0, cy: 0, w: 10 };
    const aspect = container ? this._mapContainerAspect(container) : this._mapAspect || 1;
    const h = view.w / aspect;
    return { x: view.cx - view.w / 2, y: view.cy - h / 2, w: view.w, h };
  }

  _applyMapView() {
    const svg = this.querySelector(".lawn-map-stage svg");
    if (!svg || !this._mapView) return;
    const stage = svg.closest(".lawn-map-stage");
    this._mapAspect = this._mapContainerAspect(stage);
    const rect = this._currentMapViewRect();
    svg.setAttribute("viewBox", `${rect.x} ${rect.y} ${rect.w} ${rect.h}`);
    this._syncMapOverlays(svg, rect.w);
  }

  _syncMapOverlays(svg, viewWidth) {
    const stage = svg.closest(".lawn-map-stage");
    const rawStageWidth = stage?.clientWidth || stage?.parentElement?.clientWidth || 0;
    const stageWidth = rawStageWidth > 50 ? rawStageWidth : 600;
    const unitsPerPixel = viewWidth / stageWidth;
    const hatch = svg.querySelector("#mammotion-nogo-hatch");
    if (hatch) hatch.setAttribute("patternTransform", `scale(${unitsPerPixel})`);
    const iconSize = MAP_MOWER_ICON_PX * unitsPerPixel;
    svg.querySelectorAll(".map-mower-icon").forEach((icon) => {
      icon.setAttribute("x", -iconSize / 2);
      icon.setAttribute("y", -iconSize / 2);
      icon.setAttribute("width", iconSize);
      icon.setAttribute("height", iconSize);
    });
    svg.querySelectorAll(".map-mower-pulse").forEach((pulse) => {
      pulse.setAttribute("r", iconSize * 0.72);
    });
    const chargerSize = MAP_CHARGER_ICON_PX * unitsPerPixel;
    svg.querySelectorAll(".map-charger-icon").forEach((icon) => {
      icon.setAttribute("x", -chargerSize / 2);
      icon.setAttribute("y", -chargerSize / 2);
      icon.setAttribute("width", chargerSize);
      icon.setAttribute("height", chargerSize);
    });
    const charge = chargeAreaMetrics(unitsPerPixel);
    svg.querySelectorAll(".map-charge-area-fallback").forEach((rect) => {
      rect.setAttribute("x", String(-charge.length / 2));
      rect.setAttribute("y", String(-charge.width / 2));
      rect.setAttribute("width", String(charge.length));
      rect.setAttribute("height", String(charge.width));
      rect.setAttribute("rx", String(charge.radius));
      rect.setAttribute("ry", String(charge.radius));
      rect.setAttribute("stroke-width", String(charge.stroke));
    });
    this._syncRoadStrokes(svg, unitsPerPixel);
    const fontSize = 12 * unitsPerPixel;
    const labelStroke = 3 * unitsPerPixel;
    svg.querySelectorAll(".map-zone-label").forEach((label) => {
      label.setAttribute("font-size", fontSize);
      label.setAttribute("stroke-width", labelStroke);
    });
    const guide = svg.querySelector(".map-guide");
    if (guide && this._mapGuideEndpoints) {
      const inView = ([px, py], rect) => px >= rect.x && px <= rect.x + rect.w && py >= rect.y && py <= rect.y + rect.h;
      const rect = this._currentMapViewRect();
      const visible = !inView(this._mapGuideEndpoints[0], rect) || !inView(this._mapGuideEndpoints[1], rect);
      guide.style.display = visible ? "" : "none";
    }
  }

  _clampMapZoom(w) {
    const fitW = this._mapFitView?.w || 10;
    return Math.min(Math.max(w, fitW / 8), fitW * 2.2);
  }

  _clampMapPan(view) {
    const fit = this._mapFitView;
    if (!fit) return view;
    const slack = fit.w * 1.5;
    return {
      ...view,
      cx: Math.min(Math.max(view.cx, fit.cx - slack), fit.cx + slack),
      cy: Math.min(Math.max(view.cy, fit.cy - slack), fit.cy + slack),
    };
  }

  _cancelMapViewAnimation() {
    if (this._mapViewAnimation) {
      cancelAnimationFrame(this._mapViewAnimation);
      this._mapViewAnimation = null;
    }
  }

  _animateMapView(target) {
    this._cancelMapViewAnimation();
    const start = { ...this._mapView };
    const startTime = performance.now();
    const duration = 320;
    const step = (now) => {
      const t = Math.min(1, (now - startTime) / duration);
      const ease = 1 - Math.pow(1 - t, 3);
      this._mapView = {
        cx: start.cx + (target.cx - start.cx) * ease,
        cy: start.cy + (target.cy - start.cy) * ease,
        w: start.w + (target.w - start.w) * ease,
      };
      this._applyMapView();
      if (t < 1) this._mapViewAnimation = requestAnimationFrame(step);
      else this._mapViewAnimation = null;
    };
    this._mapViewAnimation = requestAnimationFrame(step);
  }

  _zoomMapByStep(factor) {
    if (!this._mapView) {
      this._recenter();
      return;
    }
    this._cancelMapViewAnimation();
    this._mapView = this._clampMapPan({ ...this._mapView, w: this._clampMapZoom(this._mapView.w * factor) });
    this._applyMapView();
  }

  _toggleMapFocus(group) {
    const svg = this.querySelector(".lawn-map-stage svg");
    if (!svg || !this._mapView) {
      this._recenter();
      return;
    }
    this._cancelMapViewAnimation();
    if (this._mapViewMode !== "device") {
      const tracker = group?.entities?.location;
      const x = normalizeMapLocalCoord(tracker?.attributes?.local_x);
      const y = normalizeMapLocalCoord(tracker?.attributes?.local_y);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return;
      this._mapViewMode = "device";
      this._animateMapView(this._clampMapPan({ cx: x, cy: -y, w: this._clampMapZoom((this._mapFitView?.w || 10) / 6) }));
    } else {
      this._mapViewMode = "overview";
      this._animateMapView({ ...(this._mapFitView || this._mapView) });
    }
    const groups = this._groups();
    const toolbarGroup = groups.find((item) => item.id === this._selected) || groups[0];
    this._syncMapToolbar(toolbarGroup);
  }

  _syncMapToolbar(group) {
    const focus = this.querySelector("[data-map-focus]");
    if (!focus) return;
    const isDevice = this._mapViewMode === "device";
    focus.classList.toggle("is-active", isDevice);
    const label = this._reportText(isDevice ? "show_full_map" : "focus_device");
    focus.setAttribute("aria-label", label);
    focus.setAttribute("title", label);
    this.querySelector("[data-map-zoom='in']")?.setAttribute("aria-label", this._reportText("zoom_in"));
    this.querySelector("[data-map-zoom='out']")?.setAttribute("aria-label", this._reportText("zoom_out"));
  }

  _syncMapUpdatedTime(group) {
    const el = this.querySelector(".map-updated-time");
    if (!el) return;
    const updated = group?.entities?.location?.last_updated;
    if (!updated) {
      el.textContent = "";
      return;
    }
    const date = new Date(updated);
    if (Number.isNaN(date.getTime())) {
      el.textContent = "";
      return;
    }
    const hh = String(date.getHours()).padStart(2, "0");
    const mm = String(date.getMinutes()).padStart(2, "0");
    el.textContent = `${this._reportText("location_updated")} ${hh}:${mm}`;
  }

  _bindMapInteraction(container) {
    const stage = container.querySelector(".lawn-map-stage");
    if (!stage || stage.dataset.mapBound) return;
    stage.dataset.mapBound = "1";
    this._mapPointers = new Map();
    this._mapPinchStart = null;
    const toWorld = (event) => {
      const rect = stage.getBoundingClientRect();
      const view = this._currentMapViewRect(stage);
      return {
        x: view.x + ((event.clientX - rect.left) / Math.max(rect.width, 1)) * view.w,
        y: view.y + ((event.clientY - rect.top) / Math.max(rect.height, 1)) * view.h,
      };
    };
    stage.addEventListener("pointerdown", (event) => {
      // The legend is an overlay with a real button in it. Capturing the pointer here would
      // retarget the following click to the stage, so the toggle never reaches the delegated
      // handler and looks dead. Let presses that start inside the legend stay there.
      if (event.target instanceof Element && event.target.closest(".map-legend")) {
        this._mapLegendPress = Boolean(event.target.closest("[data-map-legend-toggle]"));
        return;
      }
      this._mapLegendPress = false;
      if (event.button !== undefined && event.button !== 0) return;
      stage.setPointerCapture?.(event.pointerId);
      this._mapPointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (this._mapPointers.size === 1) {
        this._mapDragStart = { x: event.clientX, y: event.clientY, view: { ...this._mapView }, moved: false };
        this._mapPinchStart = null;
      } else if (this._mapPointers.size === 2) {
        const points = [...this._mapPointers.values()];
        this._mapPinchStart = {
          distance: Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y),
          view: { ...this._mapView },
        };
        this._mapDragStart = null;
      }
      this._mapInteracting = true;
      this._cancelMapViewAnimation();
      stage.classList.add("is-dragging");
    });
    stage.addEventListener("pointermove", (event) => {
      if (!this._mapPointers.has(event.pointerId)) return;
      this._mapPointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (this._mapPointers.size === 1 && this._mapDragStart) {
        const start = this._mapDragStart;
        if (!start.moved && Math.hypot(event.clientX - start.x, event.clientY - start.y) < 4) return;
        start.moved = true;
        const rect = stage.getBoundingClientRect();
        const view = this._currentMapViewRect(stage);
        const dx = ((event.clientX - start.x) / Math.max(rect.width, 1)) * view.w;
        const dy = ((event.clientY - start.y) / Math.max(rect.height, 1)) * view.h;
        this._mapView = this._clampMapPan({ ...start.view, cx: start.view.cx - dx, cy: start.view.cy - dy });
        this._applyMapView();
      } else if (this._mapPointers.size === 2 && this._mapPinchStart) {
        const points = [...this._mapPointers.values()];
        const distance = Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y);
        if (!distance || !this._mapPinchStart.distance) return;
        const anchor = toWorld({ clientX: (points[0].x + points[1].x) / 2, clientY: (points[0].y + points[1].y) / 2 });
        const scale = this._mapPinchStart.distance / distance;
        const start = this._mapPinchStart.view;
        const w = this._clampMapZoom(start.w * scale);
        const ratio = w / start.w;
        this._mapView = this._clampMapPan({ cx: anchor.x + (start.cx - anchor.x) * ratio, cy: anchor.y + (start.cy - anchor.y) * ratio, w });
        this._applyMapView();
      }
    });
    const endPointer = (event) => {
      if (!this._mapPointers.has(event.pointerId)) return;
      this._mapPointers.delete(event.pointerId);
      if (this._mapPointers.size === 0) {
        this._mapDragStart = null;
        this._mapPinchStart = null;
        this._mapInteracting = false;
        stage.classList.remove("is-dragging");
        if (this._mapRenderPending) {
          this._mapRenderPending = false;
          const groups = this._groups();
          const group = groups.find((item) => item.id === this._selected) || groups[0];
          if (group) this._updateMap(group);
        }
      } else if (this._mapPointers.size === 1) {
        const remaining = [...this._mapPointers.entries()][0];
        this._mapDragStart = { x: remaining[1].x, y: remaining[1].y, view: { ...this._mapView }, moved: true };
        this._mapPinchStart = null;
      }
    };
    stage.addEventListener("pointerup", endPointer);
    stage.addEventListener("pointercancel", endPointer);
    // A pointer capture or a mid-press re-render can swallow the click that follows a press on
    // the legend toggle. Resolving the release point against the live DOM keeps the toggle
    // working anyway; the delegated click handler skips the press this already handled.
    stage.addEventListener("pointerup", (event) => {
      const pressedToggle = this._mapLegendPress;
      this._mapLegendPress = false;
      if (!pressedToggle) return;
      if (event.button !== undefined && event.button !== 0) return;
      const hit = document.elementFromPoint(event.clientX, event.clientY);
      if (!hit || !hit.closest("[data-map-legend-toggle]")) return;
      this._mapLegendPointerToggleAt = Date.now();
      this._toggleMapLegend();
    });
    stage.addEventListener("pointercancel", () => {
      this._mapLegendPress = false;
    });
    stage.addEventListener("wheel", (event) => {
      if (!this._mapView) return;
      event.preventDefault();
      this._cancelMapViewAnimation();
      const anchor = toWorld(event);
      const factor = Math.exp(event.deltaY * 0.0016);
      const start = { ...this._mapView };
      const w = this._clampMapZoom(start.w * factor);
      const ratio = w / start.w;
      this._mapView = this._clampMapPan({ cx: anchor.x + (start.cx - anchor.x) * ratio, cy: anchor.y + (start.cy - anchor.y) * ratio, w });
      this._applyMapView();
    }, { passive: false });
  }

  _deviceHeroImageUrl(group, isOffline = false) {
    const fromApi = resolveDeviceIconUrl(group?.device_icon);
    if (fromApi) return fromApi;
    // Leave this empty until the cloud detail has reached a conclusion. Drawing the local map first flashes once before it is swapped for the cloud map.
    if (!group?.device_icon_checked) return null;

    return this._deviceHeroFallbackImageUrl(group, isOffline);
  }

  _deviceHeroFallbackImageUrl(group, isOffline = false) {
    const stateFolder = isOffline ? "offline" : "online";
    const text = `${group?.model || ""} ${group?.name || ""}`;
    let subpath = "";

    if (/yuka[\s_-]*mini/i.test(text)) {
      subpath = "YUKA/YUKA mini（灰）.png";
    } else if (/yuka/i.test(text)) {
      subpath = "YUKA/YUKA.png";
    } else if (/luba[\s_-]*3/i.test(text)) {
      subpath = "LUBA/LUBA 3 AWD.png";
    } else if (/luba[\s_-]*mini/i.test(text)) {
      subpath = "LUBA/LUBA mini AWD.png";
    } else if (/luba[\s_-]*2/i.test(text)) {
      subpath = "LUBA/LUBA2.png";
    } else if (/luba/i.test(text)) {
      subpath = "LUBA/LUBA1.png";
    } else if (/spino/i.test(text)) {
      subpath = "SPINO/Spino S1.png";
    } else if (/rtk/i.test(text)) {
      subpath = "RTK/RTK 2.png";
    }

    if (subpath) {
      return `/mammotion-static/icons/devices/${stateFolder}/${encodeURI(subpath)}`;
    }
    return null;
  }

  _mowerIconUrl(group) {
    // Legend swatch only: the map marker is drawn inline from MAP_MOWER_MARKERS.
    return mapMowerMarkerDataUrl(group);
  }

  _recordMapTrailPoint(group) {
    const tracker = group?.entities?.location;
    const rawX = tracker?.attributes?.local_x, rawY = tracker?.attributes?.local_y;
    const trailKey = group?.id || "default";
    // v4: pass-through areas are no longer colored. v3 already mixed transfer paths into the green fill, so that cache is discarded.
    const storageKey = `mammotion_trail_v4_${trailKey}`;
    try {
      localStorage.removeItem(`mammotion_trail_v2_${trailKey}`);
      localStorage.removeItem(`mammotion_trail_v3_${trailKey}`);
    } catch (_) { /* ignore */ }

    // Initialize the trail: prefer the window cache, then restore from localStorage (12-hour lifetime so an old job cannot pollute the map).
    ensureMapTrailFlush();
    if (typeof window !== "undefined") {
      window.__mammotion_trails = window.__mammotion_trails || {};
      const cached = window.__mammotion_trails[trailKey];
      if (!cached || cached.schema !== "v4") {
        let restored = null;
        try {
          const savedStr = localStorage.getItem(storageKey);
          if (savedStr) {
            const saved = JSON.parse(savedStr);
            // Older than 12 hours is treated as an expired previous job and discarded, so old mowing marks do not stay smeared across the map.
            if (saved && saved.updatedAt && (Date.now() - saved.updatedAt < 12 * 3600 * 1000) && Array.isArray(saved.segments)) {
              restored = saved;
            } else {
              localStorage.removeItem(storageKey);
            }
          }
        } catch (_) { /* ignore */ }
        window.__mammotion_trails[trailKey] = restored
          ? { key: trailKey, schema: "v4", segments: restored.segments }
          : { key: trailKey, schema: "v4", segments: [] };
      }
      this._mapTrail = window.__mammotion_trails[trailKey];
    } else {
      if (!this._mapTrail || this._mapTrail.key !== trailKey || this._mapTrail.schema !== "v4") {
        this._mapTrail = { key: trailKey, schema: "v4", segments: [] };
      }
    }
    const trail = this._mapTrail;

    // Whether to record a point depends only on the job state (mowing/working), not on blade RPM.
    // Return-to-dock, pause, and transfer are outside those states, so they still record no points.
    const statusKey = this._status(group).key;
    // When the job ends (idle, returning home, or ended) clear this trail. Pause (taskpaused) and return (returning) stay in ACTIVE and keep the path.
    if (IDLE.has(statusKey)) {
      if (trail.segments.length) {
        trail.segments = [];
        trail.pendingBreak = false;
        this._trailDirty = false;
        try { localStorage.removeItem(storageKey); } catch (_) { /* ignore */ }
        this._mapRenderSignature = null; // Force a redraw so the leftover green ribbon is removed from the DOM
      }
      return;
    }
    const cutting = MOWING_STATUS_KEYS.has(statusKey);
    const areaAttrs = group?.entities?.immediate_work_area?.attributes || {};
    const selectedHashes = areaAttrs.selected_area_hashes || [];
    let x = normalizeMapLocalCoord(rawX);
    let y = normalizeMapLocalCoord(rawY);
    const hasCoord = rawX !== null && rawX !== undefined && rawY !== null && rawY !== undefined
      && Number.isFinite(x) && Number.isFinite(y);
    if (hasCoord) {
      x = Math.round(x * 100) / 100;
      y = Math.round(y * 100) / 100;
    }
    const jobHashes = this._activeJobZoneHashes(group, this._lawnMapData?.zones);
    const trailHashes = jobHashes?.length ? jobHashes : selectedHashes;
    const paint = hasCoord && shouldPaintTrailAt(x, y, this._lawnMapData?.zones, trailHashes, {
      selectedAreas: jobHashes?.length ? [] : areaAttrs.selected_areas,
      currentZoneHash: tracker?.attributes?.local_zone_hash,
      noGoZones: this._lawnMapData?.no_go_zones,
      safeZones: this._lawnMapData?.safe_zones,
    });
    if (!cutting) {
      trail.pendingBreak = true;
      return;
    }

    if (!hasCoord) return;

    // Paint green only inside selected work areas. A transfer through an unselected area (area 1 selected, but the path crosses area 2) does not clear the blade or the job state,
    // so judging by RPM or mowing would paint that pass-through green too. That was the root cause earlier fixes never actually removed.
    if (!paint) {
      trail.pendingBreak = true;
      return;
    }

    // Constrain points to a plausible map range: drop outlier drift far from the lawn boundary.
    if (this._mapFitView) {
      const distFromCenter = Math.hypot(x - this._mapFitView.cx, y - (-this._mapFitView.cy));
      if (distFromCenter > (this._mapFitView.w * 1.5 + 20)) return;
    }

    let segment = trail.segments[trail.segments.length - 1];
    if (trail.pendingBreak) {
      // Just resumed from a non-working state: cut the old segment and start a new one at the current position.
      segment = null;
      trail.pendingBreak = false;
    }
    const last = segment?.[segment.length - 1];
    if (last) {
      const dist = Math.hypot(x - last[0], y - last[1]);
      if (dist < 0.1) return; // Under 10cm counts as jitter and is not recorded
      if (dist > 2.5) {
        // A jump of more than 2.5m in one frame is a lost fix or a teleport. Cut the segment and start a new one; never join it into a line that shoots off the map.
        segment = null;
      }
    }
    if (!segment) {
      segment = [];
      trail.segments.push(segment);
    }

    // 2. The main performance cut: three-point collinear compression (Collinear Compression).
    // On a straight run, two points define the line. If new point C is collinear with the segment's last two points A and B (deviation < 3.5cm),
    // move the trailing point B to C instead of appending a point. The point count drops 80%–90% and the SVG path stays clean.
    let compressed = false;
    if (segment.length >= 2) {
      const pA = segment[segment.length - 2];
      const pB = segment[segment.length - 1];
      const dxAC = x - pA[0], dyAC = y - pA[1];
      const lenAC = Math.hypot(dxAC, dyAC);
      if (lenAC > 0.05) {
        const cross = Math.abs(dxAC * (pB[1] - pA[1]) - dyAC * (pB[0] - pA[0]));
        const perpDist = cross / lenAC;
        if (perpDist < 0.035) {
          // B lies on line AC, so stretch point B out to the new point C
          segment[segment.length - 1] = [x, y];
          compressed = true;
          this._trailDirty = true;
        }
      }
    }

    if (!compressed) {
      segment.push([x, y]);
      this._trailDirty = true;
    }

    // 3. After compression the cap is 1200 points (about the coverage of 20,000+ points before compression, which a low-end phone can handle).
    let total = 0;
    for (const seg of trail.segments) total += seg.length;
    while (total > 1200 && trail.segments.length) {
      const first = trail.segments[0];
      const overflow = total - 1200;
      if (first.length <= overflow) {
        total -= first.length;
        trail.segments.shift();
      } else {
        first.splice(0, overflow);
        total = 1200;
      }
    }

    // 4. Throttled persistence: write at most once every 10 seconds, and only when the data is dirty, to spare flash writes on low-end phones.
    const now = Date.now();
    if (this._trailDirty && (!this._trailSaveTs || now - this._trailSaveTs > 10000)) {
      this._trailSaveTs = now;
      this._trailDirty = false;
      try {
        localStorage.setItem(storageKey, JSON.stringify({
          updatedAt: now,
          segments: trail.segments
        }));
      } catch (_) { /* quota exceeded or private mode */ }
    }
  }

  _clearMapTrail(trail, storageKey, closeSession = false) {
    if (!trail) return false;
    const had = Boolean(trail.segments?.length);
    trail.segments = [];
    trail.pendingBreak = false;
    trail.sessionClosed = Boolean(closeSession);
    this._trailDirty = false;
    try { localStorage.removeItem(storageKey); } catch (_) { /* ignore */ }
    if (had) this._mapRenderSignature = null;
    return had;
  }

  _svgPointsPath(points, close = false) {
    const list = Array.isArray(points) ? points : [];
    const commands = list.map((point, index) => `${index ? "L" : "M"}${Number(point[0])} ${-Number(point[1])}`).join(" ");
    return close ? `${commands} Z` : commands;
  }

  _activeJobZoneHashes(group, zones) {
    const statusKey = this._status(group).key;
    if (!["mowing", "working", "taskpaused", "returning", "return"].includes(statusKey)) {
      return null;
    }
    const raw = group?.entities?.location?.attributes?.local_job_zone_hashes;
    if (!Array.isArray(raw) || !raw.length) return null;
    return resolveJobZoneHashKeys(raw, zones);
  }

  _mapZoneSelection(data, group) {
    const area = group?.entities?.immediate_work_area;
    const areaAttrs = area?.attributes || {};
    const jobHashes = this._activeJobZoneHashes(group, data?.zones);
    const selectedHashes = jobHashes?.length
      ? jobHashes
      : (areaAttrs.selected_area_hashes || []);
    const selectedAreas = jobHashes?.length ? [] : (areaAttrs.selected_areas || []);
    const clipZones = trailTargetZones(data?.zones, selectedHashes, selectedAreas);
    const hasExplicitSelection = selectedHashes.length > 0 || selectedAreas.some((item) => /^zone:/.test(String(item)));
    const allAreasKey = areaAttrs.all_areas_option || "__all_areas__";
    const allSelected = Boolean(area) && !hasExplicitSelection
      && (areaAttrs.selected_areas || [allAreasKey]).some((item) => this._isAllWorkAreasOption(item, allAreasKey));
    const highlighted = hasExplicitSelection ? clipZones : allSelected ? (data?.zones || []) : [];
    const selectedZoneIds = new Set(highlighted.map((zone) => String(zone.id)));
    return { selectedHashes, selectedAreas, clipZones, selectedZoneIds };
  }

  _trailSwathWidth(group) {
    return trailSwathWidthMeters(group?.entities?.schedule?.attributes?.path_spacing_cm);
  }

  _visibleTrailPathD(group) {
    if (!MAP_TRAIL_ENABLED || !shouldShowJobTrail(this._status(group).key)) return "";
    const validSegments = (this._mapTrail?.segments || []).filter((segment) => segment.length >= 2);
    return validSegments.map((segment) => this._svgPointsPath(segment)).join(" ");
  }

  _mapLegendHtml(data, group, extras = {}) {
    const selectedZoneIds = extras.selectedZoneIds || this._mapZoneSelection(data, group).selectedZoneIds;
    const trailSwaths = extras.trailSwaths || this._visibleTrailPathD(group);
    const charger = extras.charger ?? Boolean(data?.charger);
    const mower = extras.mower ?? true;
    const mowerIconUrl = extras.mowerIconUrl || this._mowerIconUrl(group);
    const roadItems = extras.roadItems || data?.roads || [];
    const patterns = extras.patterns ?? Boolean(data?.patterns?.length);
    const items = [
      data?.zones?.length ? `<span class="map-legend-item"><i class="zone"></i>${this._esc(this._reportText("zone"))}</span>` : "",
      selectedZoneIds.size ? `<span class="map-legend-item"><i class="zone-selected"></i>${this._esc(this._reportText("zone_selected"))}</span>` : "",
      trailSwaths ? `<span class="map-legend-item"><i class="trail"></i>${this._esc(this._reportText("trail"))}</span>` : "",
      data?.safe_zones?.length ? `<span class="map-legend-item"><i class="safe"></i>${this._esc(this._reportText("safe_zone"))}</span>` : "",
      data?.no_go_zones?.length ? `<span class="map-legend-item"><i class="no-go"></i>${this._esc(this._reportText("no_go"))}</span>` : "",
      roadItems.length ? `<span class="map-legend-item"><i class="road"></i>${this._esc(this._reportText("road"))}</span>` : "",
      data?.walls?.length ? `<span class="map-legend-item"><i class="wall"></i>${this._esc(this._reportText("wall"))}</span>` : "",
      patterns ? `<span class="map-legend-item"><i class="pattern"></i>${this._esc(this._reportText("pattern"))}</span>` : "",
      (Boolean(data?.charge_area?.points?.length >= 4) || charger) ? `<span class="map-legend-item"><i class="charge-area"></i>${this._esc(this._reportText("charge_area"))}</span>` : "",
      charger ? `<span class="map-legend-item"><i class="charger"></i>${this._esc(this._reportText("charger"))}</span>` : "",
      mower ? `<span class="map-legend-item"><i class="mower" style="background-image:url('${mowerIconUrl}')"></i>${this._esc(this._reportText("mower"))}</span>` : "",
    ].filter(Boolean);
    // Eleven entries are possible and wrapping them covered a third of the map. Keep the
    // first few and put the rest behind a toggle. MAP_LEGEND_VISIBLE must stay in sync with
    // the `nth-of-type(n + 5)` cutoff in the .map-legend rule.
    if (items.length <= MAP_LEGEND_VISIBLE) return items.join("");
    const expanded = Boolean(this._mapLegendExpanded);
    const moreLabel = this._reportText("legend_more").replace("{count}", String(items.length - MAP_LEGEND_VISIBLE));
    const lessLabel = this._reportText("legend_less");
    // Both labels ride on the button so the toggle can flip text without a re-render.
    return `${items.join("")}<button type="button" class="map-legend-toggle" data-map-legend-toggle aria-expanded="${expanded}" data-more="${this._esc(moreLabel)}" data-less="${this._esc(lessLabel)}">${this._esc(expanded ? lessLabel : moreLabel)}</button>`;
  }

  // Both labels are precomputed on the button, so flipping the legend only touches a class
  // and some text: no map re-render and no flicker while the mower is moving.
  _toggleMapLegend() {
    this._mapLegendExpanded = !this._mapLegendExpanded;
    const legend = this.querySelector(".lawn-map-stage .map-legend");
    legend?.classList.toggle("is-expanded", Boolean(this._mapLegendExpanded));
    const toggle = legend?.querySelector("[data-map-legend-toggle]");
    if (!toggle) return;
    toggle.textContent = this._mapLegendExpanded ? (toggle.dataset.less || "") : (toggle.dataset.more || "");
    toggle.setAttribute("aria-expanded", String(Boolean(this._mapLegendExpanded)));
  }

  _patchLawnMap(container, data, group) {
    const stage = container.querySelector(".lawn-map-stage");
    const svg = stage?.querySelector("svg");
    if (!stage || !svg || !data) return false;
    const NS = "http://www.w3.org/2000/svg";
    const { clipZones, selectedZoneIds } = this._mapZoneSelection(data, group);
    const wantTexture = this._mapMode === "texture" && Boolean(data.texture?.data_uri);
    stage.classList.toggle("has-texture", wantTexture);
    stage.classList.toggle("is-standard", !wantTexture);
    let textureEl = svg.querySelector("image.map-texture");
    if (wantTexture) {
      const textureData = data.texture;
      if (!textureEl) {
        textureEl = document.createElementNS(NS, "image");
        textureEl.setAttribute("class", "map-texture");
        textureEl.setAttribute("preserveAspectRatio", "none");
        const defs = svg.querySelector("defs");
        if (defs?.nextSibling) svg.insertBefore(textureEl, defs.nextSibling);
        else svg.insertBefore(textureEl, svg.firstChild);
      }
      if (textureEl.getAttribute("href") !== textureData.data_uri) {
        textureEl.setAttribute("href", textureData.data_uri);
      }
      textureEl.setAttribute("x", textureData.left);
      textureEl.setAttribute("y", -textureData.top);
      textureEl.setAttribute("width", textureData.right - textureData.left);
      textureEl.setAttribute("height", textureData.top - textureData.bottom);
    } else if (textureEl) {
      textureEl.remove();
    }

    svg.querySelectorAll("path.map-zone").forEach((pathEl, index) => {
      const zone = (data.zones || [])[index];
      const selected = zone != null && selectedZoneIds.has(String(zone.id));
      pathEl.classList.toggle("map-zone-selected", selected);
      // The halo path is rendered just before its zone path, so the selection state can be
      // mirrored without touching the trail swath inserted after the last zone path.
      const halo = pathEl.previousElementSibling;
      if (halo?.classList.contains("map-zone-halo")) halo.classList.toggle("is-visible", selected);
      const title = pathEl.querySelector("title");
      if (title) title.textContent = zoneDisplayName(zone, index, this._reportText("zone"), data.zones || []);
    });

    const excludeClipZones = clipZones.length
      ? [...(data.no_go_zones || []), ...(data.safe_zones || [])].filter(
        (item) => Array.isArray(item.points) && item.points.length >= 3
      )
      : [];
    const clipPath = svg.querySelector("#mammotion-zones-clip path");
    if (clipPath) {
      clipPath.setAttribute(
        "d",
        clipZones.length
          ? [...clipZones, ...excludeClipZones].map((item) => this._svgPointsPath(item.points, true)).join(" ")
          : ""
      );
      clipPath.setAttribute("clip-rule", "evenodd");
    }

    const trailD = this._visibleTrailPathD(group);
    let swathGroup = svg.querySelector(".map-swath-group");
    if (trailD) {
      if (!swathGroup) {
        swathGroup = document.createElementNS(NS, "g");
        swathGroup.setAttribute("class", "map-swath-group");
        swathGroup.setAttribute("clip-path", "url(#mammotion-zones-clip)");
        const swath = document.createElementNS(NS, "path");
        swath.setAttribute("class", "map-trail-swath");
        swath.setAttribute("stroke-width", String(this._trailSwathWidth(group)));
        swathGroup.appendChild(swath);
        const zonePaths = [...svg.querySelectorAll("path.map-zone")];
        const lastZone = zonePaths[zonePaths.length - 1];
        if (lastZone?.nextSibling) svg.insertBefore(swathGroup, lastZone.nextSibling);
        else svg.appendChild(swathGroup);
      }
      const swath = swathGroup.querySelector(".map-trail-swath");
      if (swath) {
        const width = String(this._trailSwathWidth(group));
        if (swath.getAttribute("stroke-width") !== width) swath.setAttribute("stroke-width", width);
        if (swath.getAttribute("d") !== trailD) swath.setAttribute("d", trailD);
      }
    } else {
      swathGroup?.remove();
    }

    const tracker = group?.entities?.location;
    const rawLocalX = tracker?.attributes?.local_x;
    const rawLocalY = tracker?.attributes?.local_y;
    const localX = normalizeMapLocalCoord(rawLocalX);
    const localY = normalizeMapLocalCoord(rawLocalY);
    const localHeading = Number(tracker?.attributes?.local_heading ?? 0);
    const hasLocalPosition = rawLocalX !== null && rawLocalX !== undefined && rawLocalY !== null && rawLocalY !== undefined && Number.isFinite(localX) && Number.isFinite(localY);
    const mower = svg.querySelector(".map-mower");
    if (hasLocalPosition && mower) {
      mower.setAttribute("transform", `translate(${localX} ${-localY})`);
      const rot = mower.querySelector(":scope > g");
      if (rot) rot.setAttribute("transform", `rotate(${localHeading * 100})`);
    } else if (hasLocalPosition && !mower) {
      return false;
    }

    const legend = stage.querySelector(".map-legend");
    if (legend) {
      const roadItems = this._connectRoadsToCharger(data.roads, data.charger);
      const legendHtml = this._mapLegendHtml(data, group, {
        selectedZoneIds,
        trailSwaths: trailD,
        charger: Boolean(data.charger),
        mower: Boolean(mower || hasLocalPosition),
        mowerIconUrl: this._mowerIconUrl(group),
        roadItems,
        patterns: Boolean(data.patterns?.length),
      });
      // Every mower move patches the map. Skip rewriting the legend when its content is unchanged, or the legend at the bottom flickers along with it.
      if (legend._legendHtml !== legendHtml) {
        legend._legendHtml = legendHtml;
        legend.innerHTML = legendHtml;
      }
      // The wrapper is reused across patches, so its expanded state has to be re-applied
      // after the inner markup is replaced.
      legend.classList.toggle("is-expanded", Boolean(this._mapLegendExpanded));
    }
    this._applyMapView();
    return true;
  }

  _roadStrokeStyle(unitsPerPixel) {
    const px = Number(unitsPerPixel) || 1;
    return {
      outline: MAP_ROAD_OUTLINE_PX * px,
      fill: MAP_ROAD_FILL_PX * px,
      dash: MAP_ROAD_DASH_PX * px,
      dasharray: `${MAP_ROAD_DASH_ARRAY_PX[0] * px} ${MAP_ROAD_DASH_ARRAY_PX[1] * px}`,
    };
  }

  _syncRoadStrokes(svg, unitsPerPixel) {
    const style = this._roadStrokeStyle(unitsPerPixel);
    svg.querySelectorAll(".map-road-outline").forEach((path) => {
      path.setAttribute("stroke-width", style.outline);
      path.setAttribute("vector-effect", "none");
    });
    svg.querySelectorAll(".map-road-fill").forEach((path) => {
      path.setAttribute("stroke-width", style.fill);
      path.setAttribute("vector-effect", "none");
    });
    svg.querySelectorAll(".map-road-dash").forEach((path) => {
      path.setAttribute("stroke-width", style.dash);
      path.setAttribute("stroke-dasharray", style.dasharray);
      path.setAttribute("vector-effect", "none");
    });
  }

  _mapPathLength(points) {
    let length = 0;
    for (let index = 1; index < points.length; index += 1) {
      length += Math.hypot(points[index][0] - points[index - 1][0], points[index][1] - points[index - 1][1]);
    }
    return length;
  }

  _connectRoadsToCharger(roads, charger) {
    const list = Array.isArray(roads) ? roads : [];
    const cx = Number(charger?.x);
    const cy = Number(charger?.y);
    if (!Number.isFinite(cx) || !Number.isFinite(cy)) return list;
    return list.map((road) => {
      const points = (road.points || [])
        .map((point) => [Number(point[0]), Number(point[1])])
        .filter((point) => Number.isFinite(point[0]) && Number.isFinite(point[1]));
      if (points.length < 2) return { ...road, points };
      const first = points[0];
      const last = points[points.length - 1];
      const dFirst = Math.hypot(first[0] - cx, first[1] - cy);
      const dLast = Math.hypot(last[0] - cx, last[1] - cy);
      const pair1 = Number(road.id_pair1);
      const pair2 = Number(road.id_pair2);
      const tagged = pair1 === 0 || pair2 === 0;
      const near = Math.min(dFirst, dLast);
      const stub = this._mapPathLength(points) < 0.6;
      if (!tagged && near >= 2.4 && !(stub && near < 4)) return { ...road, points };
      if (dFirst <= dLast) {
        if (dFirst > 0.08) points.unshift([cx, cy]);
      } else if (dLast > 0.08) {
        points.push([cx, cy]);
      }
      return { ...road, points };
    });
  }

  // [min, max] of a number array without spreading it into Math.min/Math.max.
  // Same result as before, including [Infinity, -Infinity] for an empty array.
  _numberRange(values) {
    let min = Infinity;
    let max = -Infinity;
    for (const value of values) {
      if (value < min) min = value;
      if (value > max) max = value;
    }
    return [min, max];
  }

  // Grid lines land on round map units: pick 1/2/5 x 10^n so about eight cells span the
  // map whatever its size. Drawn in user space so the grid pans and zooms with the map.
  _mapGridStep(span) {
    const target = (Number(span) || 0) / 8;
    if (!(target > 0) || !Number.isFinite(target)) return 0;
    const magnitude = 10 ** Math.floor(Math.log10(target));
    const normalized = target / magnitude;
    return (normalized >= 5 ? 5 : normalized >= 2 ? 2 : 1) * magnitude;
  }

  _mapGridMarkup(minX, maxX, minY, maxY) {
    const width = Math.abs(maxX - minX);
    const height = Math.abs(maxY - minY);
    const step = this._mapGridStep(Math.max(width, height));
    if (!step) return { defs: "", rect: "" };
    // Six times the map extent covers any pan the gesture handler allows, so the rect is
    // sized once at render time instead of on every frame.
    const reach = Math.max(width, height) * 6 + step * 4;
    const centerX = (minX + maxX) / 2;
    const centerY = -(minY + maxY) / 2;
    const defs = `<pattern id="mammotion-grid" width="${step}" height="${step}" patternUnits="userSpaceOnUse"><path class="map-grid-line" d="M ${step} 0 L 0 0 0 ${step}" fill="none" stroke-width="1"></path></pattern>`;
    const rect = `<rect class="map-grid" x="${centerX - reach}" y="${centerY - reach}" width="${reach * 2}" height="${reach * 2}" fill="url(#mammotion-grid)"></rect>`;
    return { defs, rect };
  }

  _renderLawnMap(container, data, group) {
    const roadItems = this._connectRoadsToCharger(data.roads, data.charger);
    const collections = [...(data.zones || []), ...(data.no_go_zones || []), ...(data.safe_zones || []), ...roadItems, ...(data.walls || [])];
    const measuredCharge = chargeAreaBounds(data.charge_area?.points);
    if (measuredCharge) collections.push({ points: data.charge_area.points });
    const all = collections.flatMap((item) => item.points || []);
    if (data.charger) all.push([data.charger.x, data.charger.y]);
    if (this._mapMode === "texture" && data.texture) {
      all.push([data.texture.left, data.texture.bottom], [data.texture.right, data.texture.top]);
    }
    for (const pattern of data.patterns || []) {
      const radius = Math.hypot(Number(pattern.width) / 2, Number(pattern.height) / 2);
      all.push([Number(pattern.x) - radius, Number(pattern.y) - radius], [Number(pattern.x) + radius, Number(pattern.y) + radius]);
    }
    if (!all.length) return;
    const xs = all.map((point) => Number(point[0])).filter(Number.isFinite);
    const ys = all.map((point) => Number(point[1])).filter(Number.isFinite);
    // Security (DoS): Math.min(...array) passes every point as a function argument and
    // throws RangeError once a device map has enough points, leaving the map blank for
    // good. A plain loop gives the same result for any size.
    const [minX, maxX] = this._numberRange(xs);
    const [minY, maxY] = this._numberRange(ys);
    const span = Math.max(maxX - minX, maxY - minY, 1), pad = span * 0.07;
    const aspect = this._mapContainerAspect(container);
    const fitWidth = Math.max(maxX - minX + pad * 2, (maxY - minY + pad * 2) * aspect);
    const grid = this._mapGridMarkup(minX, maxX, minY, maxY);
    this._mapFitView = { cx: (minX + maxX) / 2, cy: -(minY + maxY) / 2, w: fitWidth };
    if (!this._mapView || this._mapViewResetToken !== this._lawnMapRevision) {
      this._mapView = { ...this._mapFitView };
      this._mapViewResetToken = this._lawnMapRevision;
      this._mapViewMode = "overview";
      this._syncMapToolbar(group);
    }
    const view = this._currentMapViewRect(container);
    const stageWidth = container?.clientWidth || 600;
    const unitsPerPixel = view.w / Math.max(stageWidth, 1);
    const mowerInitSize = MAP_MOWER_ICON_PX * unitsPerPixel;
    const chargerInitSize = MAP_CHARGER_ICON_PX * unitsPerPixel;
    const roadStroke = this._roadStrokeStyle(unitsPerPixel);

    const path = (points, close = false) => {
      const commands = points.map((point, index) => `${index ? "L" : "M"}${Number(point[0])} ${-Number(point[1])}`).join(" ");
      return close ? `${commands} Z` : commands;
    };
    const centroid = (points) => {
      const valid = (points || []).filter((point) => Number.isFinite(Number(point[0])) && Number.isFinite(Number(point[1])));
      if (!valid.length) return null;
      const sum = valid.reduce((acc, point) => [acc[0] + Number(point[0]), acc[1] + Number(point[1])], [0, 0]);
      return [sum[0] / valid.length, sum[1] / valid.length];
    };

    // Area highlight matches the selected hash against the work hash or the visual hash. When every area is selected, highlight all of them.
    const { clipZones, selectedZoneIds } = this._mapZoneSelection(data, group);

    const polygons = (items, className) => (items || []).map((item, index) => {
      const isSelected = className === "map-zone" && selectedZoneIds.has(String(item.id));
      const cls = isSelected ? `${className} map-zone-selected` : className;
      const d = path(item.points, true);
      // Work zones carry a halo layer before the main path (selected zones only); safe zones do not.
      const halo = className === "map-zone" ? `<path class="map-zone-halo${isSelected ? " is-visible" : ""}" d="${d}"></path>` : "";
      return `${halo}<path class="${cls}" data-map-id="${this._esc(item.id)}" d="${d}"><title>${this._esc(`${this._reportText("zone_name")} ${index + 1} · ID ${item.id}`)}</title></path>`;
    }).join("");
    const textureData = data.texture;
    const texture = this._mapMode === "texture" && textureData?.data_uri
      ? `<image class="map-texture" href="${textureData.data_uri}" x="${textureData.left}" y="${-textureData.top}" width="${textureData.right - textureData.left}" height="${textureData.top - textureData.bottom}" preserveAspectRatio="none"></image>`
      : "";
    const roads = roadItems.map((item) => {
      const d = path(item.points);
      return `<path class="map-road-outline" d="${d}" stroke-width="${roadStroke.outline}" vector-effect="none"></path><path class="map-road-fill" d="${d}" stroke-width="${roadStroke.fill}" vector-effect="none"></path><path class="map-road-dash" d="${d}" stroke-width="${roadStroke.dash}" stroke-dasharray="${roadStroke.dasharray}" vector-effect="none"></path>`;
    }).join("");
    const noGoZones = (data.no_go_zones || []).map((item) => {
      const d = path(item.points, true);
      return `<path class="map-no-go" data-map-id="${this._esc(item.id)}" d="${d}"></path><path class="map-no-go-hatch" d="${d}"></path>`;
    }).join("");
    const walls = (data.walls || []).map((item) => {
      const d = path(item.points);
      return `<path class="map-wall-halo" d="${d}"></path><path class="map-wall" d="${d}"></path>`;
    }).join("");
    const patterns = (data.patterns || []).map((pattern) => {
      const scaleX = Number(pattern.width) / Number(pattern.pixel_width);
      const scaleY = Number(pattern.height) / Number(pattern.pixel_height);
      const patternPaths = (pattern.paths || []).map((item) => `<path d="${this._esc(item.d)}" fill="${this._esc(item.fill)}"></path>`).join("");
      // `rotate` is stored in radians with the map's Y axis pointing up; SVG rotate() takes degrees with Y down, so negate while converting.
      const patternRotation = Number.isFinite(Number(pattern.rotate)) ? -Number(pattern.rotate) * (180 / Math.PI) : 0;
      // Position is already mapped onto the map with -y. Pattern paths have Y pointing down, so flipping Y again would reverse the direction stored in the file.
      return `<g class="map-pattern" data-map-id="${this._esc(pattern.id)}" transform="translate(${Number(pattern.x)} ${-Number(pattern.y)}) rotate(${patternRotation}) scale(${scaleX} ${scaleY}) translate(${-Number(pattern.cx)} ${-Number(pattern.cy)})">${patternPaths}</g>`;
    }).join("");
    const chargeYaw = Number(data.charger?.yaw);
    const chargeRot = Number.isFinite(chargeYaw) ? -(chargeYaw * 180 / Math.PI) : 0;
    const fallback = !measuredCharge && data.charger ? chargeAreaMetrics(unitsPerPixel) : null;
    const chargeArea = measuredCharge
      ? `<g transform="translate(${measuredCharge.x} ${measuredCharge.y}) rotate(${measuredCharge.angle})"><rect class="map-charge-area" x="0" y="${measuredCharge.rectY}" width="${measuredCharge.length}" height="${measuredCharge.height}" rx="${measuredCharge.rx}" ry="${measuredCharge.ry}" stroke-width="${measuredCharge.stroke}" vector-effect="none"></rect></g>`
      : fallback
        ? `<g transform="translate(${data.charger.x} ${-data.charger.y}) rotate(${chargeRot})"><rect class="map-charge-area map-charge-area-fallback" x="${-fallback.length / 2}" y="${-fallback.width / 2}" width="${fallback.length}" height="${fallback.width}" rx="${fallback.radius}" ry="${fallback.radius}" stroke-width="${fallback.stroke}" vector-effect="none"></rect></g>`
        : "";
    const charger = data.charger ? `<g class="map-charger" transform="translate(${data.charger.x} ${-data.charger.y})"><svg class="map-charger-icon" x="${-chargerInitSize / 2}" y="${-chargerInitSize / 2}" width="${chargerInitSize}" height="${chargerInitSize}" viewBox="0 0 80 80" overflow="hidden"><image href="${MAP_CHARGER_ICON_URL}" width="80" height="80" preserveAspectRatio="xMidYMid meet"></image></svg></g>` : "";
    const tracker = group?.entities?.location;
    const rawLocalX = tracker?.attributes?.local_x, rawLocalY = tracker?.attributes?.local_y;
    const localX = normalizeMapLocalCoord(rawLocalX);
    const localY = normalizeMapLocalCoord(rawLocalY);
    const localHeading = Number(tracker?.attributes?.local_heading ?? 0);
    const hasLocalPosition = rawLocalX !== null && rawLocalX !== undefined && rawLocalY !== null && rawLocalY !== undefined && Number.isFinite(localX) && Number.isFinite(localY);
    // heading is compass angle / 100 (the raw integer is hundredths of a degree and becomes a fraction after the SDK divides by 10000).
    // The PNG red arrow pointing up is true north, and SVG rotate() clockwise is the compass angle, so multiply by 100 directly.
    const mowerRotation = localHeading * 100;
    if (hasLocalPosition) {
      const _prevPos = this.__debugPrevPos;
      let _moveAngle = '---';
      if (_prevPos) {
        const _dx = localX - _prevPos[0], _dy = localY - _prevPos[1];
        if (Math.hypot(_dx, _dy) > 0.05) _moveAngle = (Math.atan2(_dy, _dx) * 180 / Math.PI).toFixed(1);
      }
      this.__debugPrevPos = [localX, localY];
      console.log('[MAP-DEBUG] heading:', localHeading.toFixed(4), 'compassDeg:', (localHeading * 100).toFixed(1), '| moveAngle:', _moveAngle, '| rotation:', mowerRotation.toFixed(1), '| pos:', localX.toFixed(4), localY.toFixed(4));
    }
    const mowerIconUrl = this._mowerIconUrl(group);
    const mowerMarker = mapMowerMarkerMarkup(group);
    const mower = hasLocalPosition ? `<g class="map-mower" transform="translate(${localX} ${-localY})"><circle class="map-mower-pulse" r="${mowerInitSize * 0.72}"></circle><g transform="rotate(${mowerRotation})"><svg class="map-mower-icon" x="${-mowerInitSize / 2}" y="${-mowerInitSize / 2}" width="${mowerInitSize}" height="${mowerInitSize}" viewBox="0 0 88 88" overflow="hidden" aria-hidden="true">${mowerMarker}</svg></g><title>${this._esc(this._reportText("mower"))}</title></g>` : "";
    const excludeClipZones = clipZones.length
      ? [...(data.no_go_zones || []), ...(data.safe_zones || [])].filter(
          (item) => Array.isArray(item.points) && item.points.length >= 3
        )
      : [];
    const zoneClips = clipZones.length
      ? `<path d="${[...clipZones, ...excludeClipZones].map((item) => path(item.points, true)).join(" ")}" clip-rule="evenodd"></path>`
      : "";
    const validSegments = MAP_TRAIL_ENABLED
      ? (this._mapTrail?.segments || []).filter((segment) => segment.length >= 2)
      : [];
    const trailD = validSegments.map((segment) => path(segment)).join(" ");
    const trailSwaths = trailD
      ? `<g class="map-swath-group" clip-path="url(#mammotion-zones-clip)"><path class="map-trail-swath" stroke-width="${this._trailSwathWidth(group)}" d="${trailD}"></path></g>`
      : "";
    const firstZoneCenter = centroid((data.zones || [])[0]?.points);
    let guide = "";
    if (hasLocalPosition && firstZoneCenter) {
      this._mapGuideEndpoints = [[localX, -localY], [firstZoneCenter[0], -firstZoneCenter[1]]];
      guide = `<path class="map-guide" d="M${localX} ${-localY} L${firstZoneCenter[0]} ${-firstZoneCenter[1]}" style="display:none"></path>`;
    } else {
      this._mapGuideEndpoints = null;
    }
    const zoneLabels = (data.zones || []).map((item, index) => {
      const center = centroid(item.points);
      if (!center) return "";
      const name = zoneDisplayName(item, index, this._reportText("zone_name"), data.zones || []);
      return `<text class="map-zone-label" x="${center[0]}" y="${-center[1]}">${this._esc(name)}</text>`;
    }).join("");
    const legend = this._mapLegendHtml(data, group, {
      selectedZoneIds,
      trailSwaths,
      charger: Boolean(charger),
      mower: Boolean(mower),
      mowerIconUrl,
      roadItems,
      patterns: Boolean(patterns),
    });
    this._mapInteracting = false;
    this._mapPointers?.clear();
    this._mapDragStart = null;
    this._mapPinchStart = null;
    container.innerHTML = `<div class="lawn-map-stage ${texture ? "has-texture" : "is-standard"}"><svg viewBox="${view.x} ${view.y} ${view.w} ${view.h}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="${this._esc(this._reportText("lawn_map"))}"><defs><pattern id="mammotion-nogo-hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="scale(${unitsPerPixel})"><path d="M-2 10L2 6 M2 14L10 6 M8 14L14 8 M-2 4L4 -2 M4 4L10 -2" fill="none" stroke="#FFB45B" stroke-width="1.5" stroke-linecap="round"></path></pattern><clipPath id="mammotion-zones-clip">${zoneClips}</clipPath>${grid.defs}</defs>${grid.rect}${texture}${chargeArea}${roads}${polygons(data.zones, "map-zone")}${trailSwaths}${polygons(data.safe_zones, "map-safe")}${noGoZones}${walls}${patterns}${charger}${guide}${mower}${zoneLabels}</svg><div class="map-legend${this._mapLegendExpanded ? " is-expanded" : ""}">${legend}</div></div>`;
    this._applyMapView();
    this._bindMapInteraction(container);
  }

  _setMapMessage(
    title,
    className,
    detail = ""
  ) {
    const container =
      this.querySelector(
        "#leaflet-map"
      );

    if (!container) return;

    let message =
      container.querySelector(
        ".map-message"
      );

    if (!message) {
      message =
        document.createElement(
          "div"
        );

      message.className =
        "map-message";

      container.appendChild(
        message
      );
    }

    message.className =
      `map-message ${className}`;

    message.innerHTML =
      `${this._esc(title)}${
        detail
          ? `<small>${this._esc(
              detail
            )}</small>`
          : ""
      }`;
  }

  _clearMapMessage() {
    this.querySelector(
      "#leaflet-map .map-message"
    )?.remove();
  }

  _recenter(group) {
    const mapCard =
      this.querySelector(
        "#leaflet-map hui-map-card"
      );

    const map =
      mapCard?.shadowRoot?.querySelector(
        "ha-map"
      );

    const gps =
      this._gps(group);

    if (
      map &&
      gps &&
      typeof map.setView ===
        "function"
    ) {
      map.setView(
        gps,
        17
      );
    }
  }

  async _call(
    domain,
    service,
    entityId
  ) {
    if (domain === "lawn_mower" && service === "start_mowing" && this._workParameterSave) {
      await this._workParameterSave;
    }
    if (entityId) {
      await this._hass.callService(
        domain,
        service,
        {
          entity_id: entityId,
        }
      );
    }
  }

  async _select(
    group,
    option
  ) {
    if (
      group.entities.schedule
        ?.entity_id
    ) {
      await this._hass.callService(
        "select",
        "select_option",
        {
          entity_id:
            group.entities
              .schedule
              .entity_id,
          option,
        }
      );
    }
  }

  async _openReport(url) {
    const requestToken = (this._reportRequestToken || 0) + 1;
    this._reportRequestToken = requestToken;
    let src =
      this._reportUrlWithLanguage(
        url
      );

    try {
      const signed =
        await this._hass.callWS({
          type: "auth/sign_path",
          path: src,
          expires: 3600,
        });

      if (signed?.path) {
        src = signed.path;
      }
    } catch (_err) {}

    if (requestToken !== this._reportRequestToken) return;
    this._reportUrl =
      src;

    this._syncReportViewer();
  }

  _syncReportViewer() {
    let overlay =
      this.querySelector(
        ".report-overlay"
      );

    if (!this._reportUrl) {
      overlay?.remove();
      return;
    }

    if (!overlay) {
      overlay =
        document.createElement(
          "div"
        );

      overlay.className =
        "report-overlay";

      overlay.innerHTML = `
        <div class="report-dialog">

          <header>

            <strong>
              ${this._reportText(
                "job_report"
              )}
            </strong>

            <button
              type="button"
              class="report-close"
              aria-label="${this._reportText(
                "close"
              )}">

              ×

            </button>

          </header>

          <iframe
            title="${this._reportText(
              "job_report"
            )}">
          </iframe>

        </div>
      `;

      this.appendChild(
        overlay
      );

      overlay
        .querySelector(
          ".report-close"
        )
        .onclick = () => {
          this._reportUrl =
            "";

          overlay.remove();
        };

      overlay.addEventListener(
        "click",
        (event) => {
          if (
            event.target ===
            overlay
          ) {
            this._reportUrl =
              "";

            overlay.remove();
          }
        }
      );
    }

    overlay.querySelector(
      ".report-dialog header strong"
    ).textContent =
      this._reportText(
        "job_report"
      );

    overlay
      .querySelector(
        ".report-close"
      )
      .setAttribute(
        "aria-label",
        this._reportText(
          "close"
        )
      );

    overlay.querySelector(
      "iframe"
    ).title =
      this._reportText(
        "job_report"
      );

    const frame =
      overlay.querySelector(
        "iframe"
      );

    const abs =
      new URL(
        this._reportUrl,
        window.location.origin
      ).href;

    if (
      frame.getAttribute(
        "src"
      ) !== abs
    ) {
      frame.setAttribute(
        "src",
        abs
      );
    }
  }

  _esc(value) {
    return String(
      value ?? ""
    ).replace(
      /[&<>\"']/g,
      (char) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          "\"": "&quot;",
          "'": "&#39;",
        }[char])
    );
  }

  _style() {
    if (
      this.querySelector(
        "style"
      )
    ) {
      return;
    }

    const style =
      document.createElement(
        "style"
      );

    style.textContent = `

      :host {
        display: block;
        min-height: 100%;

        color:
          var(--primary-text-color);

        background:
          var(--primary-background-color);

        --mammotion-radius: 17px;
        --mammotion-radius-sm: 11px;
        --mammotion-gap: 16px;
        --mammotion-border:
          var(--divider-color);

        --mammotion-muted:
          var(--secondary-text-color);
      }

      * {
        box-sizing: border-box;
      }

      main {
        width: min(
          100%,
          1180px
        );

        margin: 0 auto;

        padding:
          16px 20px 28px;
      }

      /* =========================
         HEADER
         ========================= */

      .header {
        position: relative;
        z-index: 5;
        min-height: 58px;

        display: flex;
        align-items: center;
        justify-content: space-between;

        gap: 20px;

        margin-bottom: 12px;
      }

      .header-main {
        display: flex;
        align-items: flex-start;
        min-width: 0;
        flex: 1 1 auto;
      }

      .nav-menu {
        flex: 0 0 auto;
        display: inline-grid;
        place-items: center;
        width: 44px;
        height: 44px;
        margin: -6px 2px 0 -10px;
        padding: 0;
        border: 0;
        border-radius: 12px;
        background: transparent;
        color: var(--primary-text-color);
        cursor: pointer;
      }

      .nav-menu[hidden] {
        display: none !important;
      }

      .nav-menu:hover {
        background: var(--secondary-background-color);
      }

      .nav-menu ha-icon {
        --mdc-icon-size: 24px;
        color: var(--primary-text-color);
      }

      .nav-menu-float {
        position: absolute;
        z-index: 6;
        top: 8px;
        inset-inline-start: 8px;
        margin: 0;
      }

      .identity {
        min-width: 0;
      }

      .device-picker { display: grid; gap: 4px; min-width: 0; }
      .device-picker span { color: var(--secondary-text-color); font-size: 12px; }
      .device-picker select {
        max-width: min(280px, 65vw); min-height: 40px; padding: 6px 10px;
        border: 1px solid var(--divider-color); border-radius: 8px;
        background: var(--card-background-color); color: var(--primary-text-color);
        font: inherit;
      }

      .brand-line {
        display: flex;
        align-items: center;
        gap: 7px;

        margin-bottom: 4px;
      }

      .brand-dot {
        width: 6px;
        height: 6px;

        border-radius: 50%;

        background:
          var(--primary-color);
      }

      .identity small {
        display: block;

        color:
          var(--secondary-text-color);

        font-size: 11px;
        font-weight: 800;

        letter-spacing:
          .16em;
      }

      .identity-title-row {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
      }

      .identity h1 {
        margin: 0;

        color:
          var(--primary-text-color);

        font-size:
          clamp(20px, 2vw, 25px);

        line-height: 1.15;

        font-weight: 700;

        letter-spacing:
          -.025em;

        min-width: 0;
      }

      .device-switch-btn[hidden] {
        display: none !important;
      }

      .device-switch-btn {
        flex: 0 0 auto;
        display: inline-grid;
        place-items: center;
        width: 34px;
        height: 34px;
        padding: 0;
        border: 1px solid var(--divider-color);
        border-radius: 10px;
        background: var(--card-background-color);
        color: var(--primary-text-color);
        cursor: pointer;
      }

      .device-switch-btn:hover {
        border-color: var(--primary-color);
        color: var(--primary-color);
      }

      .device-switch-overlay {
        position: fixed;
        inset: 0;
        /* Above the map toolbar at 1001 and the anchor popover at 2001. The Popover top layer is handled separately in _presentDeviceSwitchOverlay. */
        z-index: 2100;
        width: auto;
        height: auto;
        margin: 0;
        border: 0;
        overflow: visible;
        color: inherit;
        display: grid;
        place-items: center;
        padding: 16px;
        background: rgba(0, 0, 0, 0.45);
      }

      .device-switch-overlay[hidden] {
        display: none !important;
      }

      .device-switch-dialog {
        width: min(560px, 100%);
        max-height: min(70vh, 520px);
        display: flex;
        flex-direction: column;
        gap: 12px;
        padding: 16px;
        border-radius: 16px;
        background: var(--card-background-color);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.18);
      }

      .device-switch-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
      }

      /* Title and the mode tag stay together on the left; the actions stay right. */
      .device-switch-head-title {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
      }

      .device-switch-head-title strong {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .device-switch-head-actions {
        display: flex;
        align-items: center;
        gap: 4px;
      }

      .device-switch-head button {
        border: 0;
        background: transparent;
        color: var(--secondary-text-color);
        cursor: pointer;
      }

      .device-switch-head button[data-device-switch-refresh][disabled] {
        opacity: 0.45;
        cursor: default;
      }

      .device-switch-status {
        margin: 0;
        color: var(--secondary-text-color);
        font-size: 13px;
      }

      .device-switch-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
        flex: 1;
        min-height: 0;
        overflow: auto;
      }

      .device-switch-option {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        padding: 10px 12px;
        border: 1px solid var(--divider-color);
        border-radius: 12px;
        cursor: pointer;
      }

      .device-switch-option-body {
        flex: 1;
        min-width: 0;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .device-switch-name {
        font-weight: 600;
        font-size: 14px;
        line-height: 1.3;
      }

      .device-switch-option.is-cloud {
        align-items: center;
      }

      .device-switch-option.is-cloud.is-blocked {
        opacity: 0.55;
        cursor: not-allowed;
      }

      .device-switch-cloud-line {
        flex: 1;
        min-width: 0;
        display: flex;
        align-items: center;
        gap: 10px;
      }

      .device-switch-cloud-line .device-switch-name {
        flex: 1;
        min-width: 0;
      }

      .device-switch-reason {
        color: var(--error-color);
        font-weight: 500;
      }
      .device-switch-conn {
        margin-left: 8px;
        font-size: 12px;
        font-weight: 500;
        color: var(--secondary-text-color);
      }
      .device-switch-conn.is-ok {
        color: var(--success-color, #2e7d32);
      }
      .device-switch-conn.is-off {
        color: var(--error-color);
      }

      .device-switch-reason[hidden] {
        display: none;
      }

      /* One message per row: when a reason is shown beside the name, the link state
         ("Connection failed") would only repeat it. Connected / connecting still show. */
      .device-switch-reason:not([hidden]) ~ .device-switch-conn {
        display: none;
      }

      .device-switch-ip-row {
        display: flex;
        align-items: center;
        gap: 10px;
      }

      .device-switch-lan-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        --mdc-icon-size: 22px;
      }

      .device-switch-lan-badge.is-ok {
        color: var(--success-color, #2e7d32);
      }

      .device-switch-lan-badge.is-fail {
        color: var(--error-color);
      }

      /* TCP 7681 answers but the certificate check did not run: neither a pass nor a
         failure, so it gets the warning colour rather than the green check. */
      .device-switch-lan-badge.is-warn {
        color: var(--warning-color, #ffa600);
      }

      /* Local rows keep the check / cross: the probe result is the only hint of whether
         the address answers at all, and the link state beside the name ("Connection
         failed") says nothing about the network path. */

      .device-switch-tag {
        margin-left: 8px;
        padding: 1px 6px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 500;
        white-space: nowrap;
      }
      .device-switch-tag.is-warn {
        color: var(--warning-color, #b26a00);
        border: 1px solid var(--warning-color, #b26a00);
      }

      /* Dialog head: which transport this list belongs to (local / cloud). */
      .device-switch-mode-tag {
        margin-left: 8px;
        padding: 1px 8px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        white-space: nowrap;
        border: 1px solid currentColor;
      }
      .device-switch-mode-tag.is-local {
        color: var(--primary-color);
      }
      /* Both transports read blue; the cloud tag used to be gray and looked disabled. */
      .device-switch-mode-tag.is-cloud {
        color: var(--primary-color);
      }
      /* hidden wins over the class display rules above. */
      .device-switch-mode-tag[hidden] {
        display: none;
      }

      .device-switch-lan-badge.is-pending {
        color: var(--secondary-text-color);
      }

      .device-switch-ip-row input {
        flex: 1;
        min-width: 0;
        border: 1px solid var(--divider-color);
        border-radius: 8px;
        padding: 6px 8px;
        font: inherit;
        background: var(--card-background-color);
        color: var(--primary-text-color);
      }

      .device-switch-ip-hint {
        margin: 0;
        color: var(--error-color);
        font-size: 12px;
        line-height: 1.3;
      }

      .device-switch-ip-hint[hidden] {
        display: none;
      }

      .device-switch-option:has(input:checked) {
        border-color: var(--primary-color);
        background: color-mix(in srgb, var(--primary-color) 8%, transparent);
      }

      .device-switch-actions {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-shrink: 0;
      }

      .device-switch-action-buttons {
        display: flex;
        gap: 8px;
        margin-left: auto;
      }

      .device-switch-ha-link {
        color: var(--primary-color);
        font-size: 13px;
        text-decoration: none;
        cursor: pointer;
      }

      .device-switch-ha-link:hover {
        text-decoration: underline;
      }

      .device-switch-ha-link[hidden] {
        display: none;
      }

      .device-switch-actions .primary {
        border: 0;
        border-radius: 10px;
        padding: 8px 14px;
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
        cursor: pointer;
      }

      .device-switch-actions .primary:disabled {
        opacity: 0.45;
        cursor: not-allowed;
      }

      .device-switch-actions .secondary {
        border: 1px solid var(--divider-color);
        border-radius: 10px;
        padding: 8px 14px;
        background: transparent;
        cursor: pointer;
      }

      .identity p {
        max-width: 100%;
        margin: 4px 0 0;
        overflow: hidden;
        color: var(--secondary-text-color);
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 0.01em;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .header-right {
        display: flex;
        align-items: center;

        gap: 14px;

        flex-shrink: 0;
      }

      .header-meta {
        display: flex;
        align-items: center;
        justify-content: flex-end;
        flex-wrap: wrap;
        gap: 8px 16px;
      }

      .header-summary {
        display: flex;
        align-items: center;

        gap: 13px;
      }

      .online,
      .local-link,
      .battery {
        display: inline-flex;

        align-items: center;

        gap: 6px;

        color:
          var(--primary-text-color);

        font-size: 11px;
        font-weight: 600;

        white-space: nowrap;
      }

      .online i {
        width: 6px;
        height: 6px;

        border-radius: 50%;

        background:
          var(--secondary-text-color);
      }

      .online.is-online i {
        background:
          var(--success-color, #4caf50);

        box-shadow:
          0 0 0 3px
          color-mix(
            in srgb,
            var(--success-color, #4caf50)
            14%,
            transparent
          );

        animation: mammotion-breathe 2.8s ease-in-out infinite;
      }

      .online.is-offline i {
        background:
          var(--error-color);
      }

      .online.is-connecting i {
        background: var(--secondary-text-color);
      }

      .battery ha-icon {
        --mdc-icon-size: 15px;

        color:
          var(--primary-color);
      }

      .header select {
        width: 170px;

        height: 34px;

        border:
          1px solid
          var(--divider-color);

        border-radius: 9px;

        padding:
          0 10px;

        background:
          var(--card-background-color);

        color:
          var(--primary-text-color);

        font:
          500 11px inherit;

        cursor: pointer;
      }

      .header-connection {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        flex-wrap: wrap;
        gap: 8px 13px;
      }

      .history-popover-anchor,
      .network-chip-anchor {
        position: relative;
        display: inline-flex;
        flex: 0 0 auto;
      }

      .connection-chip { flex: 0 0 auto; min-width: 0; display: flex; align-items: center; justify-content: center; gap: 5px; height: 26px; padding: 0 8px; border: 0; border-radius: 999px; background: color-mix(in srgb, var(--secondary-background-color) 72%, transparent); color: var(--secondary-text-color); font: inherit; cursor: default; }
      button.connection-chip { cursor: pointer; }
      button.connection-chip:hover { background: color-mix(in srgb, var(--primary-color) 10%, var(--secondary-background-color)); }
      .connection-chip.is-good ha-icon { color: var(--success-color, var(--primary-color)); }
      .connection-chip.is-bad ha-icon { color: var(--error-color); }
      .connection-chip.is-warn ha-icon { color: var(--warning-color, #f4b400); }
      .connection-chip.is-pulse ha-icon {
        animation: mammotion-link-pulse 1.6s ease-in-out infinite;
      }
      .connection-chip b { color: var(--primary-text-color); font-size: 11px; }
      .local-link {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        font-size: 11px;
        font-weight: 600;
        white-space: nowrap;
        color: var(--primary-text-color);
      }

      .local-link ha-icon {
        --mdc-icon-size: 16px;
      }

      .local-link.is-ok ha-icon {
        color: var(--success-color, #4caf50);
      }

      .local-link.is-pending ha-icon {
        color: var(--warning-color, #f4b400);
      }

      .local-link.is-off ha-icon {
        color: var(--secondary-text-color);
      }

      .local-link.is-pulse ha-icon {
        animation: mammotion-link-pulse 1.6s ease-in-out infinite;
      }
      .work-area-picker { min-width: 0; margin: 8px 0; padding: 2px 10px 6px; border: 1px solid var(--divider-color); border-radius: 10px; }
      .work-area-head { display: grid; grid-template-columns: 1fr auto; align-items: center; min-height: 40px; }
      .work-area-toggle { grid-column: 1 / -1; grid-row: 1; display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 40px; padding: 0 2px 0 0; border: 0; background: transparent; color: inherit; font: inherit; font-size: 12px; text-align: left; cursor: pointer; }
      .work-area-heading { color: var(--primary-text-color); }
      .work-area-summary { margin: -2px 0 4px; color: var(--secondary-text-color); font-size: 12px; line-height: 1.3; }
      .work-area-picker.is-open .work-area-summary { display: none; }
      .work-area-chevron { flex: 0 0 auto; --mdc-icon-size: 20px; transition: transform .16s ease; }
      .work-area-picker.is-open .work-area-chevron { transform: rotate(90deg); }
      .work-area-select-all { grid-column: 2; grid-row: 1; z-index: 1; display: none; align-items: center; min-height: 36px; margin-right: 26px; padding: 0 8px; border: 0; border-radius: 8px; background: transparent; color: var(--primary-color); font: inherit; font-size: 12px; cursor: pointer; }
      .work-area-picker.is-open .work-area-select-all { display: inline-flex; }
      .work-area-select-all:disabled { opacity: .5; cursor: default; }
      .work-area-toggle:focus-visible, .work-area-select-all:focus-visible, .work-area-chip:has(input:focus-visible) { outline: 2px solid var(--primary-color); outline-offset: 2px; }
      .work-area-body { display: grid; grid-template-rows: 0fr; transition: grid-template-rows .16s ease; }
      .work-area-picker.is-open .work-area-body { grid-template-rows: 1fr; }
      .work-area-body-inner { min-height: 0; overflow: hidden; }
      .work-area-chips { display: flex; flex-wrap: wrap; gap: 8px; }
      .work-area-picker.is-open .work-area-body-inner { padding-bottom: 8px; }
      .work-area-alert { color: var(--error-color, #c62828); font-size: 12px; padding-top: 6px; }
      .work-area-chip { position: relative; display: inline-flex; align-items: center; gap: 6px; max-width: 100%; min-height: 36px; padding: 6px 10px; border: 1px solid var(--divider-color); border-radius: 999px; background: color-mix(in srgb, var(--secondary-background-color) 72%, transparent); color: var(--secondary-text-color); cursor: pointer; transition: border-color .15s ease, background .15s ease, color .15s ease, box-shadow .15s ease; }
      .work-area-chip input { position: absolute; width: 1px; height: 1px; opacity: 0; pointer-events: none; }
      .work-area-chip:has(input:checked) { border-color: var(--primary-color); background: color-mix(in srgb, var(--primary-color) 13%, var(--card-background-color)); color: var(--primary-text-color); box-shadow: 0 0 0 1px color-mix(in srgb, var(--primary-color) 28%, transparent); }
      .work-area-chip-check { display: inline-flex; align-items: center; justify-content: center; width: 16px; height: 16px; border: 1px solid var(--divider-color); border-radius: 50%; color: transparent; flex: 0 0 auto; }
      .work-area-chip:has(input:checked) .work-area-chip-check { border-color: var(--primary-color); background: var(--primary-color); color: var(--text-primary-color, white); }
      .work-area-chip-check ha-icon { --mdc-icon-size: 12px; }
      .work-area-chip-label { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 12px; }
      @media (prefers-reduced-motion: reduce) { .work-area-chevron, .work-area-body { transition: none; } }
      .height-picker { min-width: 0; margin: 8px 0; padding: 2px 10px 6px; border: 1px solid var(--divider-color); border-radius: 10px; }
      .height-picker-toggle { display: flex; align-items: center; gap: 10px; width: 100%; min-height: 40px; padding: 0 2px 0 0; border: 0; background: transparent; color: inherit; font: inherit; font-size: 12px; text-align: left; cursor: pointer; }
      .height-picker-label { color: var(--primary-text-color); }
      .height-picker-value { margin-left: auto; color: var(--secondary-text-color); font-size: 12px; }
      .height-picker-chevron { flex: 0 0 auto; --mdc-icon-size: 20px; transition: transform .16s ease; }
      .height-picker.is-open .height-picker-chevron { transform: rotate(90deg); }
      .height-picker-toggle:focus-visible, .height-wheel-option:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
      .height-picker-body { display: grid; grid-template-rows: 0fr; transition: grid-template-rows .16s ease; }
      .height-picker.is-open .height-picker-body { grid-template-rows: 1fr; }
      .height-picker-body-inner { min-height: 0; overflow: hidden; display: block; }
      .height-picker.is-open .height-picker-body-inner { padding-bottom: 8px; }
      .height-wheel { position: relative; width: 100%; height: 72px; overflow-y: auto; overscroll-behavior: contain; scroll-snap-type: y mandatory; scrollbar-width: thin; border: 1px solid var(--divider-color); border-radius: 12px; background: transparent; }
      .height-wheel-spacer { height: 24px; pointer-events: none; }
      .height-wheel-option { display: flex; align-items: center; justify-content: center; width: 100%; height: 24px; padding: 0 6px; border: 0; background: transparent; color: var(--secondary-text-color); font: inherit; font-size: 12px; scroll-snap-align: center; cursor: pointer; }
      .height-wheel-option:hover { color: var(--primary-text-color); background: color-mix(in srgb, var(--primary-color) 8%, transparent); }
      .height-wheel-option.is-selected { color: var(--primary-color); font-size: 14px; font-weight: 700; }
      .height-wheel-window { position: absolute; top: 24px; left: 5px; right: 5px; height: 24px; border-top: 1px solid color-mix(in srgb, var(--primary-color) 55%, transparent); border-bottom: 1px solid color-mix(in srgb, var(--primary-color) 55%, transparent); pointer-events: none; }
      @media (prefers-reduced-motion: reduce) { .height-picker-chevron, .height-picker-body { transition: none; } }
      .network-details-popover { position: absolute; z-index: 2001; top: 34px; right: 0; width: min(310px, calc(100vw - 32px)); padding: 13px; border: 1px solid var(--divider-color); border-radius: 13px; background: var(--card-background-color); box-shadow: 0 14px 42px rgba(0,0,0,.2); }
      .network-details-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding-bottom: 10px; border-bottom: 1px solid var(--divider-color); }
      .network-details-head strong { display: flex; align-items: center; gap: 7px; font-size: 13px; }
      .network-details-head ha-icon { --mdc-icon-size: 17px; color: var(--primary-color); }
      .network-details-head button { border: 0; background: transparent; color: var(--secondary-text-color); font-size: 22px; cursor: pointer; }
      .network-details-popover dl { display: grid; gap: 9px; margin: 11px 0 0; }
      .network-details-popover dl div { display: flex; justify-content: space-between; gap: 14px; }
      .network-details-popover dt { color: var(--secondary-text-color); font-size: 11px; }
      .network-details-popover dd { margin: 0; color: var(--primary-text-color); font-size: 11px; font-weight: 650; text-align: right; overflow-wrap: anywhere; }

      .header-connection ha-icon,
      .connection-chip ha-icon {
        flex: 0 0 auto;
        --mdc-icon-size: 14px;
      }

      .header-connection .is-good ha-icon { color: var(--success-color, var(--primary-color)); }
      .header-connection .is-bad ha-icon { color: var(--error-color); }
      .header-connection .is-neutral ha-icon { color: var(--secondary-text-color); }

      .header-connection b,
      .connection-chip b {
        min-width: 0;
        overflow: hidden;
        color:
          var(--primary-text-color);
        font-size: 11px;
        font-weight: 600;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .error-history-trigger { display: flex; align-items: center; justify-content: center; gap: 5px; height: 26px; padding: 0 8px; border: 0; border-radius: 999px; background: color-mix(in srgb, var(--secondary-background-color) 72%, transparent); color: var(--secondary-text-color); cursor: pointer; }
      .error-history-trigger ha-icon { --mdc-icon-size: 14px; color: var(--warning-color, #ff9800); }
      .error-history-trigger b { font-size: 11px; font-weight: 600; line-height: 1; color: var(--primary-text-color); }
      .error-history-panel { position: absolute; z-index: 2000; top: 34px; right: 0; width: min(520px, calc(100vw - 32px)); max-height: min(640px, calc(100vh - 100px)); overflow: hidden; border: 1px solid var(--divider-color); border-radius: 14px; background: var(--card-background-color); box-shadow: 0 18px 54px rgba(0,0,0,.24); }
      .error-history-head { display: flex; align-items: center; justify-content: space-between; padding: 14px 16px; border-bottom: 1px solid var(--divider-color); }
      .error-history-head button { border: 0; background: transparent; color: var(--secondary-text-color); font-size: 24px; cursor: pointer; }
      .error-history-list { max-height: min(570px, calc(100vh - 160px)); overflow: auto; overscroll-behavior: contain; padding: 8px 14px 14px; }
      .error-history-item { display: grid; gap: 5px; padding: 11px 2px; border-bottom: 1px solid var(--divider-color); font-size: 12px; line-height: 1.45; }
      .error-history-item > span { min-width: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
      .error-history-item time { color: var(--secondary-text-color); font-size: 11px; }
      .error-history-empty { padding: 28px 4px; text-align: center; color: var(--secondary-text-color); }

      .local-error-banner { display: flex; align-items: center; gap: 9px; margin-bottom: var(--mammotion-gap); padding: 11px 14px; border: 1px solid color-mix(in srgb, var(--error-color) 45%, var(--divider-color)); border-radius: 12px; background: color-mix(in srgb, var(--error-color) 9%, var(--card-background-color)); color: var(--error-color); }
      .local-error-banner ha-icon { --mdc-icon-size: 20px; flex-shrink: 0; }
      .local-error-banner strong { font-size: 13px; }
      .local-error-banner span { color: var(--primary-text-color); font-size: 12px; }
      .local-error-banner .error-summary { flex: 1; min-width: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
      .local-error-banner .error-acknowledge { flex-shrink: 0; margin-left: auto; padding: 5px 12px; border: 1px solid currentColor; border-radius: 8px; background: transparent; color: var(--error-color); cursor: default; font: inherit; font-weight: 600; pointer-events: none; }
      .error-countdown { font-variant-numeric: tabular-nums; }
      .error-detail-list { display: flex; flex-direction: column; gap: 3px; }
      .error-detail-list b { margin-right: 5px; }
      .error-detail { display: flex; flex-direction: column; gap: 2px; }
      .local-error-banner.is-history { border-color: color-mix(in srgb, var(--warning-color, #ff9800) 45%, var(--divider-color)); background: color-mix(in srgb, var(--warning-color, #ff9800) 9%, var(--card-background-color)); color: var(--warning-color, #ff9800); }
      .self-check-banner { border-color: color-mix(in srgb, var(--warning-color, #ff9800) 55%, var(--divider-color)); background: color-mix(in srgb, var(--warning-color, #ff9800) 12%, var(--card-background-color)); color: var(--warning-color, #ff9800); }
      .device-unbound-banner span { color: var(--error-color); }

      /* =========================
         TOP
         ========================= */

      .top-grid {
        display: grid;

        grid-template-columns:
          minmax(330px, 0.82fr) minmax(0, 1.7fr);

        gap:
          var(--mammotion-gap);

        align-items: start;
      }

      .control-column {
        min-width: 0;
        height: auto;
      }

      .control-card {
        height: auto;
        min-height: 409px;
        box-sizing: border-box;

        display: flex;
        flex-direction: column;

        overflow: hidden;

        border:
          1px solid
          var(--divider-color);

        border-radius:
          var(--mammotion-radius);

        background:
          var(--card-background-color);

        box-shadow:
          0 2px 10px
          color-mix(
            in srgb,
            var(--primary-text-color)
            4%,
            transparent
          );

        transition: border-color .18s ease, box-shadow .18s ease;
      }

      .actions-slot {
        flex: 0 0 auto;
        min-width: 0;
        box-sizing: border-box;
      }

      .control-card.is-transport-hold {
        height: auto;
        max-height: none;
        align-self: start;
      }

      /* Same hero block as Ready: image stays above the divider. */
      .control-card.is-transport-hold .status-hero {
        flex: 0 0 auto;
        min-height: 285px;
        overflow: hidden;
      }

      .control-card.is-transport-hold .status-hero-inner {
        min-height: 285px;
        height: auto;
      }

      .control-card.is-transport-hold .actions-slot {
        flex: 0 0 auto;
        min-height: 0;
      }

      .control-card.is-transport-hold .actions-grid {
        min-height: 0;
        align-items: center;
      }

      .control-card.is-transport-hold .control-button {
        height: 38px;
        min-height: 38px;
        max-height: 38px;
      }

      .status-hero {
        flex: 1 1 auto;
        min-width: 0;
      }

      .status-hero-inner {
        min-height: 285px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 22px 24px;
        background: radial-gradient(circle at 18% 20%, color-mix(in srgb, var(--status-color, var(--primary-color)) 8%, transparent), transparent 58%);
        position: relative;
        overflow: hidden;
      }

      .status-hero-inner:has(> .job) {
        justify-content: flex-start;
        box-sizing: border-box;
      }

      /* The work area sits directly under the hero row. Row height matches the idle preview so the layout does not shift up while mowing. */
      .status-hero-inner:has(> .job) .status-hero-content {
        flex-shrink: 0;
        min-height: 203px;
        align-items: center;
      }

      .status-hero-content {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        width: 100%;
      }

      .status-eyebrow {
        display: flex;
        align-items: center;

        gap: 6px;

        margin-bottom: 17px;

        color:
          var(--status-color,
          var(--primary-color));

        font-size: 11px;

        font-weight: 800;

        letter-spacing:
          .13em;
      }

      .status-eyebrow i {
        width: 6px;
        height: 6px;

        flex: 0 0 auto;

        border-radius: 50%;

        background:
          currentColor;
      }

      .tone-active .status-eyebrow i {
        animation: mammotion-breathe 2.4s ease-in-out infinite;
      }

      .status-main {
        display: flex;
        align-items: center;
        gap: 12px;
        flex-shrink: 0;
        z-index: 2;
      }

      .status-icon-wrap {
        position: relative;
        width: 42px;
        height: 42px;
        display: grid;
        place-items: center;
        border-radius: 12px;
        color: var(--status-color, var(--primary-color));
        background: color-mix(in srgb, var(--status-color, var(--primary-color)) 9%, transparent);
      }

      .status-icon-wrap > ha-icon:first-of-type {
        --mdc-icon-size: 23px;
      }

      .status-link-badge {
        position: absolute;
        right: -4px;
        bottom: -4px;
        width: 20px;
        height: 20px;
        display: grid;
        place-items: center;
        border-radius: 999px;
        border: 1.5px solid var(--card-background-color, #fff);
        background: var(--secondary-background-color);
        box-shadow: 0 1px 4px color-mix(in srgb, var(--primary-text-color) 12%, transparent);
        pointer-events: none;
      }

      .status-link-badge ha-icon {
        --mdc-icon-size: 12px;
      }

      .status-link-badge.is-ok ha-icon {
        color: var(--success-color, #2ecc71);
      }

      .status-link-badge.is-pending ha-icon {
        color: var(--warning-color, #f4b400);
      }

      .status-link-badge.is-off ha-icon {
        color: var(--secondary-text-color);
      }

      .status-link-badge.is-pulse ha-icon {
        animation: mammotion-link-pulse 1.6s ease-in-out infinite;
      }

      @keyframes mammotion-link-pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.72; transform: scale(0.92); }
      }

      .tone-active .status-icon-wrap ha-icon {
        animation: mammotion-icon-breathe 3.2s ease-in-out infinite;
      }

      .status-device-showcase {
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        min-width: 0;
        height: 203px;
        z-index: 1;
      }

      .status-device-hero-img {
        max-width: 100%;
        max-height: 203px;
        width: auto;
        object-fit: contain;
        filter: drop-shadow(0 12px 24px rgba(0, 0, 0, 0.12));
        transition: transform 0.35s cubic-bezier(0.2, 0, 0, 1);
        pointer-events: none;
      }

      .status-hero-inner:hover .status-device-hero-img {
        transform: scale(1.05) translateY(-2px);
      }

      .tone-active .status-device-hero-img {
        animation: mammotion-device-float 3.5s ease-in-out infinite;
      }

      @keyframes mammotion-device-float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-4px); }
      }

      .status-main > div strong,
      .status-hero-inner strong {
        display: block;
        min-height: 1.35em;

        color:
          var(--primary-text-color);

        font-size: 22px;

        line-height: 1.35;

        font-weight: 700;

        letter-spacing:
          -.025em;
      }

      .status-hero-inner > .job {
        flex: 0 0 auto;
        min-height: 0;
        margin-top: 20px;
        padding: 15px 0 0;
        border: 0;
        border-top: 1px solid color-mix(in srgb, var(--status-color, var(--primary-color)) 18%, var(--divider-color));
        border-radius: 0;
        background: transparent;
        box-shadow: none;
      }

      .status-hero-inner > .job .section-head {
        margin-bottom: 10px;
      }

      .status-hero-inner > .job .progress-value {
        font-size: 26px;
      }

      .status-hero-inner > .job .progress {
        height: 7px;
        margin: 10px 0 12px;
      }

      .status-hero-inner > .job .stats {
        flex-shrink: 0;
      }

      .status-hero-inner > .job .stats > span {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        margin-top: 0;
        padding: 0 9px;
        align-self: start;
      }

      .status-hero-inner > .job .stats ha-icon {
        display: none;
      }

      .status-hero-inner > .job .stats b {
        font-size: 12px;
        line-height: 1.25;
        white-space: nowrap;
      }

      .status-hero-inner > .job .stats small {
        font-size: 9px;
        line-height: 1.25;
        white-space: nowrap;
      }

      .tone-active {
        --status-color:
          var(--primary-color);
      }

      .tone-paused {
        --status-color:
          var(--warning-color, #e6a23c);
      }

      .tone-info {
        --status-color:
          var(--info-color,
          var(--primary-color));
      }

      .tone-error {
        --status-color:
          var(--error-color);
      }

      .tone-unknown {
        --status-color:
          var(--secondary-text-color);
      }

      /* =========================
         ACTIONS
         ========================= */

      .actions {
        padding:
          14px 16px 16px;

        border-top:
          1px solid
          var(--divider-color);
      }

      .actions .section-head {
        margin-bottom: 9px;
      }

      .section-head {
        display: flex;

        align-items: center;

        justify-content: space-between;

        gap: 10px;

        color:
          var(--secondary-text-color);

        font-size: 11px;

        font-weight: 800;

        letter-spacing:
          .11em;

        text-transform:
          uppercase;
      }

      .section-head b {
        color:
          var(--primary-color);

        font-size: 11px;
      }

      .section-hint {
        color:
          var(--secondary-text-color);

        font-size: 11px;

        font-weight: 500;

        letter-spacing: 0;

        text-transform: none;
      }

      .actions-grid {
        display: grid;

        grid-template-columns:
          repeat(2, minmax(0, 1fr));

        gap: 7px;
      }

      .work-area-picker.is-reserved {
        visibility: hidden;
        pointer-events: none;
      }

      .cutting-height-note {
        margin: 10px 0;
        color: var(--secondary-text-color);
      }

      .control-button {
        min-width: 0;

        min-height: 38px;

        display: inline-flex;

        align-items: center;

        justify-content: center;

        gap: 6px;

        border:
          1px solid
          var(--divider-color);

        border-radius: 9px;

        padding:
          0 9px;

        background:
          var(--secondary-background-color);

        color:
          var(--primary-text-color);

        font:
          600 11px inherit;

        cursor: pointer;

        transition:
          transform .12s ease,
          border-color .12s ease,
          background .12s ease;
      }

      .control-button:hover {
        border-color:
          var(--primary-color);

        background:
          color-mix(
            in srgb,
            var(--primary-color)
            6%,
            var(--secondary-background-color)
          );
      }

      .control-button:active {
        transform:
          translateY(1px);
      }

      .control-button:disabled {
        cursor: not-allowed;
        opacity: 0.45;
        border-color: var(--divider-color);
        background: var(--secondary-background-color);
        color: var(--secondary-text-color);
        transform: none;
      }

      .control-button:disabled:hover {
        border-color: var(--divider-color);
        background: var(--secondary-background-color);
      }

      .control-button.primary:disabled {
        border-color: var(--divider-color);
        background: color-mix(
          in srgb,
          var(--primary-color) 22%,
          var(--secondary-background-color)
        );
        color: var(--secondary-text-color);
      }

      .control-button ha-icon {
        --mdc-icon-size: 16px;
      }

      .control-button.primary {
        border-color:
          var(--primary-color);

        background:
          var(--primary-color);

        color:
          var(--text-primary-color, #fff);
      }

      .control-button.danger {
        min-height: 38px;
        border-color: color-mix(in srgb, var(--error-color) 35%, var(--divider-color));
        background: color-mix(in srgb, var(--error-color) 6%, var(--secondary-background-color));
        color:
          var(--error-color);
      }

      .control-button.danger:hover {
        border-color: var(--error-color);
        background: color-mix(in srgb, var(--error-color) 7%, transparent);
      }

      .header-settings { width: 28px; height: 28px; padding: 0; display: inline-grid; place-items: center; border: 0; border-radius: 8px; background: transparent; color: var(--secondary-text-color); cursor: pointer; }
      .header-settings:hover { background: var(--secondary-background-color); color: var(--primary-text-color); }
      .header-settings ha-icon { --mdc-icon-size: 20px; }
      .settings-backdrop { position: fixed; z-index: 1150; inset: 0; display: grid; place-items: center; padding: 20px; background: rgba(0,0,0,.38); }
      .settings-dialog { width: min(520px, 100%); max-height: calc(100vh - 40px); display: flex; flex-direction: column; border: 1px solid var(--divider-color); border-radius: 16px; background: var(--card-background-color); box-shadow: 0 20px 60px rgba(0,0,0,.3); overflow: hidden; }
      /* A step that shows the account table gets a wider dialog so the seven columns fit;
         below that width the table keeps whole words and scrolls horizontally instead. */
      .settings-dialog.is-wide { width: min(760px, 100%); }
      .settings-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 18px 20px 8px; }
      .settings-head strong { color: var(--primary-text-color); font-size: 17px; }
      .settings-close { width: 32px; height: 32px; padding: 0; display: grid; place-items: center; border: 0; border-radius: 8px; background: transparent; color: var(--secondary-text-color); cursor: pointer; }
      .settings-body { padding: 4px 20px 16px; overflow: auto; color: var(--primary-text-color); font-size: 14px; line-height: 1.5; }
      .settings-body p { margin: 8px 0; }
      .settings-body ul { margin: 4px 0 8px; padding-left: 20px; }
      .settings-body a { color: var(--primary-color); }
      /* Account mowers: the same look as the integration's dialog, where Home Assistant
         renders the markdown table — a divider line around every cell and primary text. */
      .settings-table { margin: 6px 0 10px; overflow-x: auto; }
      .settings-table table { width: 100%; border-collapse: collapse; background: none; color: var(--primary-text-color); font-size: 14px; line-height: 1.5; }
      .settings-table th,
      .settings-table td { border: 1px solid var(--divider-color); background: none; text-align: left; vertical-align: top; padding: 3px 8px; color: var(--primary-text-color); }
      .settings-table th { font-weight: 500; }
      .settings-table td:first-child { font-weight: 400; white-space: normal; }
      .settings-table tr + tr td { padding-top: 4px; }
      .settings-note { color: var(--secondary-text-color); }
      .settings-error { padding: 8px 10px; border-radius: 8px; background: rgba(219,68,55,.1); color: var(--error-color); }
      .settings-menu { display: grid; margin-top: 8px; }
      .settings-menu button { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 48px; padding: 0 8px 0 12px; border: 0; border-radius: 8px; background: transparent; color: var(--primary-text-color); font: 500 14px inherit; text-align: left; cursor: pointer; }
      .settings-menu button:hover { background: var(--secondary-background-color); }
      .settings-menu button[disabled] { opacity: .5; cursor: default; }
      .settings-hint { display: block; margin-top: 2px; color: var(--secondary-text-color); font-size: 12px; line-height: 1.45; }
      .settings-field { margin: 8px 0 0; padding: 0; border: 0; }
      .settings-field legend { margin-bottom: 6px; color: var(--secondary-text-color); font-size: 13px; }
      .settings-radio { display: flex; align-items: center; gap: 8px; min-height: 36px; cursor: pointer; }
      /* The mower picker's IPv4 fields; selects above stay radios. */
      .settings-text { display: block; }
      .settings-text > span { display: block; margin-bottom: 6px; color: var(--secondary-text-color); font-size: 13px; }
      .settings-text input { width: 100%; box-sizing: border-box; min-height: 40px; padding: 0 10px; border: 1px solid var(--divider-color); border-radius: 8px; background: var(--card-background-color); color: var(--primary-text-color); font: inherit; }
      .settings-text input:focus { outline: none; border-color: var(--primary-color); }
      .settings-head-actions { display: flex; align-items: center; gap: 4px; }
      .settings-refresh[disabled] { opacity: .5; cursor: default; }
      .settings-actions { display: flex; justify-content: flex-end; gap: 9px; padding: 12px 20px 18px; border-top: 1px solid var(--divider-color); }
      .settings-actions button { min-height: 36px; padding: 0 16px; border: 1px solid var(--divider-color); border-radius: 9px; font: 600 13px inherit; cursor: pointer; }
      .settings-actions .secondary { background: var(--secondary-background-color); color: var(--primary-text-color); }
      .settings-actions .primary { border-color: var(--primary-color); background: var(--primary-color); color: var(--text-primary-color, #fff); }
      .settings-actions button[disabled] { opacity: .6; cursor: default; }
      /* minmax(0, ...) lets the card shrink on a phone; an auto track grew to the badge and title width. */
      .auth-page { min-height: 100vh; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 720px); justify-content: center; align-content: center; padding: 56px 16px 24px; }
      .auth-card { width: 100%; min-width: 0; box-sizing: border-box; border: 1px solid var(--divider-color); border-radius: 16px; background: var(--card-background-color); }
      .auth-card-head { display: flex; align-items: center; gap: 10px; padding: 16px 20px; border-bottom: 1px solid var(--divider-color); }
      .auth-card-head > ha-icon { --mdc-icon-size: 22px; color: var(--primary-text-color); }
      .auth-card-head > strong { flex: 1; min-width: 0; color: var(--primary-text-color); font-size: 16px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .auth-badge { flex: none; padding: 3px 10px; border-radius: 999px; background: rgba(255,152,0,.16); color: var(--warning-color, #ff9800); font-size: 12px; font-weight: 600; white-space: nowrap; }
      .auth-card-body { display: grid; justify-items: center; gap: 12px; padding: 32px 24px 24px; text-align: center; }
      .auth-card-body > .auth-icon { --mdc-icon-size: 40px; color: var(--primary-text-color); }
      .auth-card-body > .auth-icon.is-loading { color: var(--primary-color); animation: mammotion-link-pulse 1.6s ease-in-out infinite; }
      .auth-card-body > strong { color: var(--primary-text-color); font-size: 17px; }
      .auth-card-body > p { max-width: 560px; margin: 0; color: var(--secondary-text-color); font-size: 14px; line-height: 1.5; }
      .auth-page-button { width: 100%; min-height: 44px; margin-top: 8px; border: 0; border-radius: 999px; background: var(--primary-color); color: var(--text-primary-color, #fff); font: 600 14px inherit; cursor: pointer; }
      .auth-page-button:disabled { opacity: .6; cursor: progress; }
      .job-confirm-backdrop { position: fixed; z-index: 1100; inset: 0; display: grid; place-items: center; padding: 20px; background: rgba(0,0,0,.28); backdrop-filter: blur(2px); }
      .job-confirm-dialog { width: min(360px, 100%); display: grid; justify-items: center; gap: 14px; padding: 24px; border: 1px solid var(--divider-color); border-radius: 16px; background: var(--card-background-color); box-shadow: 0 20px 60px rgba(0,0,0,.3); }
      .job-confirm-dialog > ha-icon { --mdc-icon-size: 34px; color: var(--error-color); }
      .job-confirm-dialog > strong { color: var(--primary-text-color); font-size: 15px; text-align: center; }
      .job-confirm-dialog > div { width: 100%; display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }
      .job-confirm-dialog button { min-height: 38px; border: 1px solid var(--divider-color); border-radius: 9px; font: 600 12px inherit; cursor: pointer; }
      .dialog-cancel { background: var(--secondary-background-color); color: var(--primary-text-color); }
      .dialog-confirm { border-color: var(--error-color) !important; background: var(--error-color); color: var(--text-primary-color, #fff); }

      /* =========================
         MAP
         ========================= */

      .map-wrap {
        min-width: 0;

        /* Map palette. The SVG map paints its own colours, so every one of them is a
           token here instead of a literal: the dark override below can then retheme the
           whole map without touching the render path or any of the rules that use them. */
        --map-surface: #f4f6f8;
        --map-surface-glow: rgba(255, 255, 255, .85);
        --map-grid-line: rgba(100, 116, 139, .18);
        --map-zone-fill: #E4EBE3;
        --map-zone-fill-soft: rgba(228, 235, 227, .35);
        --map-zone-fill-selected: #CBE6CD;
        --map-zone-selected-fill-soft: rgba(203, 230, 205, .45);
        --map-zone-stroke: #AAB8A9;
        --map-zone-stroke-soft: rgba(170, 184, 169, .85);
        --map-zone-selected-stroke: #2F8F4E;
        --map-zone-halo: rgba(143, 191, 150, .28);
        --map-safe-fill: rgba(74, 144, 217, .16);
        --map-safe-stroke: #5B9BD5;
        --map-nogo-fill: rgba(217, 139, 43, .18);
        --map-nogo-stroke: #D98B2B;
        --map-nogo-hatch: #FFB45B;
        --map-wall-stroke: #C97A1E;
        --map-wall-halo: rgba(201, 122, 30, .22);
        --map-charge-fill: #d8d8d8;
        --map-charge-stroke: #fff;
        --map-road-casing: #fff;
        --map-road-core: #bababa;
        --map-road-dash: #fff;
        --map-label: rgba(30, 41, 59, .82);
        --map-label-halo: rgba(255, 255, 255, .85);
        --map-mower-accent: #1b91dd;
        --map-mower-ring: rgba(255, 255, 255, .95);
        --map-texture-filter: saturate(.88) contrast(.96) brightness(1.03);
        --map-chrome-bg: rgba(255, 255, 255, .85);
        --map-control-bg: #fff;
        --map-chrome-border: rgba(15, 23, 42, .06);
        --map-chrome-text: #294132;
        --map-chrome-icon: #2e3339;
        --map-chrome-shadow: 0 4px 14px rgba(15, 23, 42, .1);
        --map-updated-text: rgba(0, 0, 0, .55);
        --map-updated-halo: rgba(255, 255, 255, .6);
        --map-chrome-radius: 12px;
        --map-control-radius: 10px;

        height: auto;
        min-height: 409px;
        box-sizing: border-box;

        display: flex;
        flex-direction: column;

        overflow: hidden;

        position: relative;

        border:
          1px solid
          var(--divider-color);

        border-radius:
          var(--mammotion-radius);

        background:
          var(--card-background-color);

        box-shadow:
          0 2px 10px
          color-mix(
            in srgb,
            var(--primary-text-color)
            4%,
            transparent
          );

        transition: border-color .18s ease, box-shadow .18s ease;
      }

      /* Dark palette for the same token set. Set from hass.themes.darkMode in
         _syncMapTheme so the map follows the Home Assistant theme instead of staying a
         light grey block inside a dark card. The panel renders into light DOM (the style
         is a plain child of the element, no shadow root), so this is an attribute
         descendant selector rather than :host(...). */
      [data-map-dark] .map-wrap {
        --map-surface: #171b21;
        --map-surface-glow: rgba(255, 255, 255, .05);
        --map-grid-line: rgba(148, 163, 184, .16);
        --map-zone-fill: rgba(96, 140, 106, .34);
        --map-zone-fill-soft: rgba(96, 140, 106, .22);
        --map-zone-fill-selected: rgba(64, 160, 100, .42);
        --map-zone-selected-fill-soft: rgba(64, 160, 100, .32);
        --map-zone-stroke: rgba(138, 168, 144, .55);
        --map-zone-stroke-soft: rgba(138, 168, 144, .5);
        --map-zone-selected-stroke: #5FD18A;
        --map-zone-halo: rgba(95, 209, 138, .28);
        --map-safe-fill: rgba(74, 144, 217, .2);
        --map-safe-stroke: #6AA9E0;
        --map-nogo-fill: rgba(217, 139, 43, .2);
        --map-nogo-stroke: #E0A050;
        --map-nogo-hatch: #E9A24B;
        --map-wall-stroke: #D99A45;
        --map-wall-halo: rgba(217, 154, 69, .25);
        --map-charge-fill: #3a4048;
        --map-charge-stroke: rgba(255, 255, 255, .3);
        --map-road-casing: rgba(255, 255, 255, .2);
        --map-road-core: #8a94a3;
        --map-road-dash: rgba(255, 255, 255, .3);
        --map-label: rgba(226, 232, 240, .9);
        --map-label-halo: rgba(15, 23, 42, .78);
        --map-mower-accent: #4aa3ff;
        --map-mower-ring: rgba(255, 255, 255, .5);
        --map-texture-filter: saturate(.9) contrast(.98) brightness(.78);
        --map-chrome-bg: rgba(30, 35, 42, .86);
        --map-control-bg: #262c34;
        --map-chrome-border: rgba(255, 255, 255, .1);
        --map-chrome-text: #cbd5e1;
        --map-chrome-icon: #cbd5e1;
        --map-chrome-shadow: 0 6px 18px rgba(0, 0, 0, .45);
        --map-updated-text: rgba(226, 232, 240, .62);
        --map-updated-halo: rgba(0, 0, 0, .55);
      }

      .map-heading {
        height: 42px;

        flex: 0 0 42px;

        display: flex;

        align-items: center;

        justify-content: space-between;

        gap: 12px;

        padding:
          0 15px;

        border-bottom:
          1px solid
          var(--divider-color);

        background:
          var(--card-background-color);
      }

      .map-heading > div {
        min-width: 0;
      }

      .map-heading strong {
        display: block;

        font-size: 13px;

        font-weight: 700;
      }

      .map-heading small {
        display: block;

        margin-top: 2px;

        color:
          var(--secondary-text-color);

        font-size: 11px;
      }

      .map-heading-tools {
        display: flex;
        align-items: center;
        justify-content: flex-end;
        gap: 8px;
      }

      .map-mode {
        display: inline-flex;
        padding: 2px;
        border: 1px solid var(--divider-color);
        border-radius: var(--map-control-radius);
        background: var(--secondary-background-color);
      }

      .map-mode button {
        min-width: 48px;
        height: 24px;
        border: 0;
        border-radius: 6px;
        padding: 0 8px;
        background: transparent;
        color: var(--secondary-text-color);
        font: inherit;
        font-size: 10px;
        font-weight: 650;
        cursor: pointer;
        transition: color .15s ease, background .15s ease, box-shadow .15s ease;
      }

      .map-mode button.is-selected {
        background: var(--card-background-color);
        color: var(--primary-color);
        box-shadow: 0 1px 4px color-mix(in srgb, var(--primary-text-color) 12%, transparent);
      }

      .map-mode button:disabled {
        opacity: .38;
        cursor: not-allowed;
      }

      .map-wrap #leaflet-map {
        position: relative;

        height: auto;

        flex: 1 1 auto;

        /* Once card height is locked, the SVG must not grow itself from the viewBox. Otherwise overflow clips the graphic out of view and only the gray background remains. */
        min-height: 0;

        overflow: hidden;

        background:
          var(--secondary-background-color);
      }

      .map-wrap #leaflet-map hui-map-card {
        display: block;

        width: 100%;
        height: 100%;
      }

      .map-wrap #leaflet-map hui-map-card > * {
        height: 100%;
      }

      .lawn-map-stage, .lawn-map-stage svg { width: 100%; height: 100%; display: block; }
      .lawn-map-stage {
        position: absolute;
        inset: 0;
        /* A flat fill read as "the map failed to load". A shallow highlight plus the
           user-space grid gives the stage a floor without loading any extra image. */
        background:
          radial-gradient(120% 90% at 50% 0%, var(--map-surface-glow), transparent 62%),
          var(--map-surface);
        touch-action: none;
        user-select: none;
        -webkit-user-select: none;
        cursor: grab;
      }
      .map-grid { pointer-events: none; }
      .lawn-map-stage .map-grid-line { stroke: var(--map-grid-line); }
      /* Texture mode already has a real image underneath; a grid on top of it is noise. */
      .has-texture .map-grid { display: none; }
      .lawn-map-stage.is-dragging { cursor: grabbing; }
      .lawn-map-stage path, .lawn-map-stage line { vector-effect: non-scaling-stroke; }
      .lawn-map-stage #mammotion-nogo-hatch path,
      .lawn-map-stage .map-road-outline,
      .lawn-map-stage .map-road-fill,
      .lawn-map-stage .map-road-dash { vector-effect: none; }
      .map-texture { opacity: .94; filter: var(--map-texture-filter); }
      .map-zone { fill: var(--map-zone-fill); stroke: var(--map-zone-stroke); stroke-width: 1.25; stroke-linejoin: round; }
      /* Selected zones get a soft outer halo layer behind the path. It is a separate path
         rather than an SVG filter, which rasterises badly on high-DPI screens. */
      .map-zone-halo { display: none; fill: none; stroke: var(--map-zone-halo); stroke-width: 6; stroke-linejoin: round; pointer-events: none; }
      .map-zone-halo.is-visible { display: inline; }
      .map-charge-area { fill: var(--map-charge-fill); stroke: var(--map-charge-stroke); stroke-linejoin: round; }
      .map-zone.map-zone-selected { fill: var(--map-zone-fill-selected); stroke: var(--map-zone-selected-stroke); stroke-width: 2; }
      .has-texture .map-zone { fill: var(--map-zone-fill-soft); stroke: var(--map-zone-stroke-soft); }
      .has-texture .map-zone.map-zone-selected { fill: var(--map-zone-selected-fill-soft); stroke: var(--map-zone-selected-stroke); }
      .map-safe { fill: var(--map-safe-fill); stroke: var(--map-safe-stroke); stroke-width: 1.25; stroke-linejoin: round; }
      .map-no-go { fill: var(--map-nogo-fill); stroke: var(--map-nogo-stroke); stroke-width: 1.25; stroke-linejoin: round; }
      .map-no-go-hatch { fill: url(#mammotion-nogo-hatch); stroke: none; pointer-events: none; }
      /* The hatch is drawn by a <pattern> whose stroke is a presentation attribute; a CSS
         rule wins over it, so the dark palette can recolour the stripes too. */
      .lawn-map-stage #mammotion-nogo-hatch path { stroke: var(--map-nogo-hatch); }
      .map-road-outline { fill: none; stroke: var(--map-road-casing); stroke-linecap: round; stroke-linejoin: round; }
      .map-road-fill { fill: none; stroke: var(--map-road-core); stroke-opacity: .5; stroke-linecap: round; stroke-linejoin: round; }
      .map-road-dash { fill: none; stroke: var(--map-road-dash); stroke-linecap: round; stroke-linejoin: round; }
      .map-wall { fill: none; stroke: var(--map-wall-stroke); stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }
      .map-wall-halo { fill: none; stroke: var(--map-wall-halo); stroke-width: 6; stroke-linecap: round; stroke-linejoin: round; pointer-events: none; }
      .map-pattern { opacity: .96; }
      .map-pattern path { stroke: rgba(255,255,255,.94); stroke-width: 1.15; stroke-linejoin: round; }
      .map-charger-icon, .map-mower-icon { overflow: hidden; pointer-events: none; }
      .map-guide { fill: none; stroke: #94a3b8; stroke-width: 1.5; stroke-dasharray: 3 4; stroke-linecap: round; pointer-events: none; }
      .map-zone-label { fill: var(--map-label); font-weight: 600; text-anchor: middle; dominant-baseline: middle; paint-order: stroke; stroke: var(--map-label-halo); stroke-linejoin: round; pointer-events: none; }
      .map-mower-pulse { fill: var(--map-mower-accent); fill-opacity: .16; stroke: var(--map-mower-ring); stroke-width: .065; animation: mammotion-map-pulse 2s ease-in-out infinite; }
      .map-trail-swath { fill: none; stroke: rgba(59,191,97,0.85); stroke-linecap: round; stroke-linejoin: round; pointer-events: none; opacity: .96; }
      .lawn-map-stage .map-trail-swath { vector-effect: none; }
      .map-legend {
        position: absolute;
        left: 12px;
        bottom: 10px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px 12px;
        padding: 8px 12px;
        border: 1px solid var(--map-chrome-border);
        border-radius: var(--map-chrome-radius);
        background: var(--map-chrome-bg);
        color: var(--map-chrome-text);
        font-size: 11px;
        backdrop-filter: blur(8px);
        box-shadow: var(--map-chrome-shadow);
        max-width: calc(100% - 80px);
      }
      .map-legend span { display: flex; align-items: center; gap: 5px; white-space: nowrap; }
      /* Eleven entries are possible and used to cover a third of the map. Show the first
         four and keep the rest behind the toggle, whose label carries the hidden count. */
      .map-legend:not(.is-expanded) .map-legend-item:nth-of-type(n + 5) { display: none; }
      .map-legend-toggle {
        display: inline-flex;
        align-items: center;
        height: 20px;
        padding: 0 9px;
        border: 1px solid var(--map-chrome-border);
        border-radius: 999px;
        background: transparent;
        color: inherit;
        font: inherit;
        font-size: 10px;
        font-weight: 700;
        cursor: pointer;
        transition: color .15s ease;
      }
      .map-legend-toggle:hover { color: var(--primary-color); }
      .map-legend i { width: 9px; height: 9px; border-radius: 3px; background: var(--map-zone-fill); box-shadow: inset 0 0 0 1px var(--map-zone-stroke); flex-shrink: 0; }
      .map-legend i.zone-selected { background: var(--map-zone-fill-selected); box-shadow: inset 0 0 0 2px var(--map-zone-selected-stroke); }
      .map-legend i.road { width: 18px; height: 8px; border-radius: 99px; background: var(--map-road-core); opacity: .9; box-shadow: inset 0 0 0 1.2px var(--map-road-casing); }
      .map-legend i.safe { background: var(--map-safe-fill); box-shadow: inset 0 0 0 1px var(--map-safe-stroke); }
      .map-legend i.no-go { background: var(--map-nogo-fill); box-shadow: inset 0 0 0 1px var(--map-nogo-stroke); }
      .map-legend i.wall { width: 13px; height: 3px; border-radius: 1px; background: var(--map-wall-stroke); box-shadow: none; }
      .map-legend i.pattern { background: #245f39; transform: rotate(45deg); border-radius: 2px; }
      .map-legend i.charge-area { width: 13px; height: 11px; border-radius: 2px; background: var(--map-charge-fill); box-shadow: inset 0 0 0 1px var(--map-charge-stroke); }
      .map-legend i.charger { width: 14px; height: 14px; border-radius: 0; background: url("/mammotion-static/icons/charge_station.png") center/contain no-repeat; box-shadow: none; }
      .map-legend i.trail { width: 13px; height: 7px; border-radius: 2px; background: rgba(59,191,97,0.85); box-shadow: inset 0 0 0 1px var(--map-zone-selected-stroke); }
      .map-legend i.mower { width: 13px; height: 13px; border-radius: 0; background-color: transparent; background-size: contain; background-repeat: no-repeat; background-position: center; box-shadow: none; }
      @media (max-width: 480px) {
        .map-legend { left: 8px; bottom: 8px; gap: 6px 10px; padding: 6px 10px; font-size: 10px; max-width: calc(100% - 60px); }
        .map-legend i { width: 8px; height: 8px; }
        .map-legend i.road { width: 14px; height: 6px; }
        .map-legend i.charger { width: 12px; height: 12px; }
        .map-legend i.mower { width: 11px; height: 11px; }
        .map-legend i.trail { width: 11px; height: 6px; }
        .map-legend i.wall { width: 11px; height: 3px; }
      }

      .map-toolbar {
        position: absolute;
        right: 12px;
        bottom: 34px;
        z-index: 1001;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .map-tool {
        width: 34px;
        height: 34px;
        display: grid;
        place-items: center;
        border: none;
        border-radius: var(--map-control-radius);
        background: var(--map-control-bg);
        color: var(--map-chrome-icon);
        cursor: pointer;
        box-shadow: var(--map-chrome-shadow);
        transition: color .15s, background .15s;
      }

      .map-tool:hover { color: var(--primary-color); }

      .map-tool.is-active {
        background: var(--primary-color);
        color: #fff;
      }

      .map-tool ha-icon {
        --mdc-icon-size: 18px;
        display: flex;
      }

      .map-zoom-group {
        display: flex;
        flex-direction: column;
        border-radius: var(--map-control-radius);
        overflow: hidden;
        box-shadow: var(--map-chrome-shadow);
      }

      .map-zoom-group .map-tool {
        border-radius: 0;
        box-shadow: none;
      }

      .map-zoom-group .map-tool + .map-tool {
        border-top: 1px solid var(--map-chrome-border);
      }

      /* Lives inside the HUD capsule now, so it no longer positions itself against the map. */
      .map-updated-time {
        position: absolute;
        right: 12px;
        bottom: 10px;
        z-index: 1001;
        font-size: 10px;
        line-height: 1.4;
        color: var(--map-updated-text);
        pointer-events: none;
        text-shadow: 0 1px 2px var(--map-updated-halo);
      }

      .map-message {
        position: absolute;

        z-index: 1000;

        left: 50%;
        top: 50%;

        min-width: 170px;

        transform:
          translate(-50%, -50%);

        padding:
          11px 13px;

        text-align: center;

        border:
          1px solid
          var(--divider-color);

        border-radius: 10px;

        background:
          color-mix(
            in srgb,
            var(--card-background-color)
            94%,
            transparent
          );

        color:
          var(--secondary-text-color);

        font-size: 11px;

        box-shadow:
          0 6px 20px
          color-mix(
            in srgb,
            var(--primary-text-color)
            8%,
            transparent
          );
      }

      .map-message small {
        display: block;

        margin-top: 3px;

        font-size: 11px;
      }

      /* =========================
         CURRENT JOB
         ========================= */

      .job,
      .schedule,
      .reports,
      .health {
        margin: 0;

        padding:
          15px 16px;

        border:
          1px solid
          var(--divider-color);

        border-radius:
          var(--mammotion-radius);

        background:
          var(--card-background-color);

        box-shadow:
          0 2px 10px
          color-mix(
            in srgb,
            var(--primary-text-color)
            3%,
            transparent
          );

        transition: border-color .18s ease, box-shadow .18s ease;
      }

      .control-card:hover,
      .map-wrap:hover,
      .job:hover,
      .schedule:hover,
      .reports:hover,
      .health:hover {
        border-color: color-mix(in srgb, var(--primary-color) 24%, var(--divider-color));
      }

      .job .section-head,
      .schedule .section-head,
      .reports .section-head,
      .health .section-head {
        margin-bottom:
          11px;
      }

      .job-top {
        display: flex;

        align-items: flex-end;

        justify-content: space-between;

        gap: 16px;
      }

      .job-name {
        display: block;

        color:
          var(--primary-text-color);

        font-size: 15px;

        font-weight: 650;
      }

      .job-subtitle {
        display: block;

        margin-top: 2px;

        color:
          var(--secondary-text-color);

        font-size: 11px;
      }

      .job .progress-value {
        display: block;

        font-size: clamp(28px, 3vw, 34px);

        line-height: 1;

        font-weight: 750;

        letter-spacing:
          -.03em;

        color:
          var(--primary-text-color);
      }

      .job .progress {
        height: 8px;

        margin:
          11px 0 13px;

        overflow: hidden;

        border-radius:
          999px;

        background:
          var(--divider-color);
      }

      .job .progress i {
        position: relative;

        display: block;

        height: 100%;

        overflow: hidden;

        border-radius:
          inherit;

        background:
          var(--primary-color);

        transition:
          width .24s ease;

        box-shadow: 2px 0 7px color-mix(in srgb, var(--primary-color) 32%, transparent);
      }

      .job .progress i::after {
        content: "";
        position: absolute;
        inset: 0 auto 0 -38%;
        width: 34%;
        opacity: 0;
        transform: skewX(-18deg);
        background: linear-gradient(
          90deg,
          transparent,
          color-mix(in srgb, var(--text-primary-color, #fff) 48%, transparent),
          transparent
        );
        animation: mammotion-progress-shine 2.2s ease-in-out infinite;
      }

      .job .stats {
        display: grid;

        grid-template-columns:
          repeat(3, minmax(0, 1fr));

        gap: 0;
      }

      .job .stats > span {
        min-width: 0;

        padding:
          0 14px;

        border-left:
          1px solid
          var(--divider-color);
      }

      .job .stats ha-icon {
        --mdc-icon-size: 16px;
        float: left;
        margin: 1px 7px 12px 0;
        color: var(--secondary-text-color);
      }

      .job .stats > span:first-child {
        padding-left: 0;

        border-left: 0;
      }

      .job .stats b {
        display: block;

        overflow: hidden;

        color:
          var(--primary-text-color);

        font-size: 13px;

        font-weight: 650;

        text-overflow: ellipsis;

        white-space: nowrap;
      }

      .job .stats small {
        display: block;

        margin-top: 3px;

        color:
          var(--secondary-text-color);

        font-size: 11px;
      }

      .job-empty {
        min-height: 72px;

        display: flex;

        flex-direction: column;

        align-items: flex-start;

        justify-content: center;

        gap: 3px;
      }

      .job-empty strong {
        font-size: 14px;

        font-weight: 650;
      }

      .job-empty span {
        color:
          var(--secondary-text-color);

        font-size: 10px;
      }

      .job.error .section-head b,
      .job.error .job-empty {
        color:
          var(--error-color);
      }

      /* =========================
         BOTTOM
         ========================= */

      .bottom-grid {
        display: grid;

        grid-template-columns:
          repeat(2, minmax(0, 1fr));

        gap:
          var(--mammotion-gap);

        margin-top:
          var(--mammotion-gap);

        align-items: stretch;
      }

      .schedule-slot, .reports-slot { min-width: 0; display: flex; }
      .schedule-slot > section, .reports-slot > section { width: 100%; height: 100%; box-sizing: border-box; }

      /* =========================
         REPORTS
         ========================= */

      .reports {
        min-height: 150px;
      }

      .report-list {
        display: flex;

        flex-direction: column;

        gap: 3px;
      }

      .report-summary {
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: 9px;
        border: 0;
        border-radius: 10px;
        padding: 10px;
        background: var(--secondary-background-color);
        color: var(--primary-text-color);
        text-align: left;
        cursor: pointer;
      }

      .report-summary:hover {
        background: color-mix(in srgb, var(--primary-color) 6%, var(--secondary-background-color));
      }

      .report-result {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        color: var(--secondary-text-color);
        font-size: 12px;
        font-weight: 650;
      }

      .report-result.completed { color: var(--success-color, var(--primary-color)); }
      .report-result.interrupted { color: var(--warning-color, var(--error-color)); }

      .report-result ha-icon { --mdc-icon-size: 16px; }

      .report-time {
        font-size: 14px;
        font-weight: 650;
      }

      .report-metrics {
        width: 100%;
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
      }

      .recent-report-list { display: grid; gap: 3px; margin-top: 8px; }
      .recent-report-row { width: 100%; display: grid; grid-template-columns: 22px minmax(0, 1fr) 18px; align-items: center; gap: 7px; padding: 7px 9px; border: 0; border-radius: 8px; background: transparent; color: var(--primary-text-color); text-align: left; cursor: pointer; }
      .recent-report-row:hover { background: var(--secondary-background-color); }
      .recent-report-row > ha-icon { --mdc-icon-size: 16px; color: var(--secondary-text-color); }
      .recent-report-row span { min-width: 0; }
      .recent-report-row b, .recent-report-row small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .recent-report-row b { font-size: 12px; }
      .recent-report-row small { margin-top: 2px; color: var(--secondary-text-color); font-size: 10px; }

      .report-metrics span { min-width: 0; }
      .report-metrics small {
        display: block;
        color: var(--secondary-text-color);
        font-size: 11px;
      }
      .report-metrics b {
        display: block;
        margin-top: 2px;
        overflow: hidden;
        font-size: 13px;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .report-row {
        width: 100%;

        min-height: 34px;

        display: grid;

        grid-template-columns:
          24px minmax(0, 1fr) 16px;

        align-items: center;

        gap: 8px;

        border: 0;

        border-radius: 8px;

        padding:
          5px 6px;

        background:
          transparent;

        color:
          var(--primary-text-color);

        text-align: left;

        cursor: pointer;

        transition:
          background .12s ease;
      }

      .report-row:hover {
        background:
          var(--secondary-background-color);
      }

      .report-index {
        color:
          var(--secondary-text-color);

        font-size: 11px;

        font-weight: 700;

        text-align: center;
      }

      .report-content {
        min-width: 0;
      }

      .report-content strong {
        display: block;

        overflow: hidden;

        color:
          var(--primary-text-color);

        font-size: 13px;

        font-weight: 600;

        line-height: 1.25;

        text-overflow: ellipsis;

        white-space: nowrap;
      }

      .report-content small {
        display: block;

        margin-top: 1px;

        overflow: hidden;

        color:
          var(--secondary-text-color);

        font-size: 11px;

        text-overflow: ellipsis;

        white-space: nowrap;
      }

      .report-row ha-icon {
        --mdc-icon-size: 14px;

        color:
          var(--secondary-text-color);
      }

      .reports-empty {
        min-height: 92px;

        display: flex;

        align-items: center;

        justify-content: center;

        gap: 7px;

        color:
          var(--secondary-text-color);

        font-size: 12px;
      }

      .report-link {
        border: 0;
        padding: 2px 0;
        background: transparent;
        color: var(--primary-color);
        font: inherit;
        cursor: pointer;
      }

      .report-history-backdrop {
        position: fixed;
        inset: 0;
        z-index: 9000;
        display: grid;
        place-items: center;
        padding: 20px;
        background: rgba(0, 0, 0, 0.28);
      }

      .report-history-panel {
        width: min(460px, 100%);
        max-height: min(78vh, 720px);
        display: flex;
        flex-direction: column;
        overflow: hidden;
        border: 1px solid var(--divider-color);
        border-radius: 14px;
        background: var(--card-background-color);
        box-shadow: 0 18px 54px rgba(0, 0, 0, 0.24);
      }

      .report-history-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 14px 16px;
        border-bottom: 1px solid var(--divider-color);
      }

      .report-history-head button {
        border: 0;
        background: transparent;
        color: var(--secondary-text-color);
        font-size: 24px;
        line-height: 1;
        cursor: pointer;
      }

      .report-history-body {
        display: grid;
        gap: 12px;
        overflow: auto;
        padding: 14px 16px 16px;
      }

      .report-history-summary .section-head { margin-bottom: 8px; }

      .report-history-metrics, .report-history-list {
        display: grid;
        gap: 8px;
      }

      .report-history-metrics {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }

      .report-history-stat {
        display: grid;
        align-content: center;
        gap: 3px;
        min-width: 0;
        min-height: 68px;
        padding: 10px 12px;
        border-radius: 10px;
        background: var(--secondary-background-color);
      }

      .report-history-stat b {
        font-size: 20px;
        font-weight: 650;
        font-variant-numeric: tabular-nums;
        line-height: 1.15;
        letter-spacing: -0.02em;
      }

      .report-history-stat b small {
        margin-left: 4px;
        color: var(--secondary-text-color);
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0;
      }

      .report-history-stat > small {
        color: var(--secondary-text-color);
        font-size: 11px;
      }

      .report-history-list .report-summary { cursor: pointer; }

      .report-history-more {
        justify-self: center;
        border: 0;
        background: transparent;
        color: var(--primary-color);
        font: inherit;
        font-weight: 650;
        cursor: pointer;
        padding: 8px 4px 2px;
      }

      .report-history-more:disabled {
        color: var(--secondary-text-color);
        cursor: default;
      }

      .reports-empty ha-icon {
        --mdc-icon-size: 17px;
      }

      /* =========================
         PLANNING
         ========================= */

      .schedule-controls {
        display: flex;

        align-items: center;

        gap: 7px;
      }

      .schedule-picker {
        position: relative;
        min-width: 0;
        flex: 1;
      }

      .schedule-picker-toggle {
        display: flex;
        align-items: center;
        gap: 8px;
        width: 100%;
        height: 36px;
        padding: 0 10px;
        border: 1px solid var(--divider-color);
        border-radius: 8px;
        background: var(--secondary-background-color);
        color: var(--primary-text-color);
        font: 500 13px inherit;
        text-align: left;
        cursor: pointer;
      }

      .schedule-picker-toggle:disabled {
        opacity: .55;
        cursor: default;
      }

      .schedule-picker-toggle span {
        min-width: 0;
        flex: 1;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .schedule-picker-toggle ha-icon {
        flex: 0 0 auto;
        --mdc-icon-size: 18px;
        color: var(--secondary-text-color);
        transition: transform .16s ease;
      }

      .schedule-picker.is-open .schedule-picker-toggle ha-icon {
        transform: rotate(180deg);
      }

      /* Do not use a native select. On a phone it opens a white menu with radio dots that does not match the panel and gets clipped by the card. */
      .schedule-picker-menu {
        display: none;
        position: fixed;
        z-index: 2001;
        margin: 0;
        padding: 4px;
        border: 1px solid var(--divider-color);
        border-radius: 12px;
        background: var(--card-background-color);
        box-shadow: 0 12px 40px rgba(0, 0, 0, .28);
        max-height: min(280px, calc(100vh - 24px));
        overflow: auto;
      }

      .schedule-picker.is-open .schedule-picker-menu {
        display: block;
      }

      .schedule-picker-option {
        display: flex;
        align-items: center;
        gap: 10px;
        width: 100%;
        min-height: 40px;
        padding: 8px 10px;
        border: 0;
        border-radius: 8px;
        background: transparent;
        color: var(--primary-text-color);
        font: 500 14px inherit;
        text-align: left;
        cursor: pointer;
      }

      .schedule-picker-option span {
        min-width: 0;
        flex: 1;
      }

      .schedule-picker-option ha-icon {
        flex: 0 0 auto;
        --mdc-icon-size: 18px;
        color: var(--primary-color);
      }

      .schedule-picker-option.is-selected {
        background: color-mix(in srgb, var(--primary-color) 14%, transparent);
      }

      .schedule .control-button {
        flex: 0 0 auto;

        min-height: 36px;
      }

      .schedule-details {
        margin-top: 12px;
        padding-top: 11px;
        border-top: 1px solid var(--divider-color);
      }

      .schedule-state {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 10px;
        color: var(--secondary-text-color);
        font-size: 11px;
        font-weight: 650;
      }

      .schedule-state i {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: currentColor;
      }

      .schedule-state.enabled { color: var(--success-color, var(--primary-color)); }
      .schedule-state.disabled { color: var(--secondary-text-color); }

      .schedule-detail-grid {
        /* Fixed two-column grid so every row holds two items and the columns line up. */
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 9px 12px;
      }

      .schedule-detail-grid > span {
        min-width: 0;
        display: grid;
        grid-template-columns: 18px minmax(0, 1fr);
        /* Top-align so wrapped values grow downward below their label instead of shifting the whole item. */
        align-items: start;
        column-gap: 6px;
      }

      .schedule-detail-grid ha-icon {
        grid-row: 1 / 3;
        align-self: start;
        --mdc-icon-size: 16px;
        color: var(--secondary-text-color);
      }

      .schedule-detail-grid small {
        color: var(--secondary-text-color);
        font-size: 11px;
      }

      .schedule-detail-grid b {
        /* Wrap long values (dates, weekday lists, area names) instead of truncating them on narrow screens. */
        min-width: 0;
        color: var(--primary-text-color);
        font-size: 13px;
        font-weight: 650;
        line-height: 1.3;
        text-align: left;
        white-space: normal;
        overflow-wrap: anywhere;
      }

      .schedule-empty {
        min-height: 92px;

        display: flex;

        align-items: center;

        justify-content: center;

        gap: 7px;

        color:
          var(--secondary-text-color);

        font-size: 10px;
      }

      .schedule-empty ha-icon {
        --mdc-icon-size: 18px;
      }

      /* =========================
         HEALTH
         ========================= */

      .health-grid {
        display: grid;

        grid-template-columns:
          repeat(2, minmax(0, 1fr));

        gap: 7px;
      }

      .health-item {
        min-width: 0;

        display: grid;
        grid-template-columns: 24px minmax(0, 1fr);
        align-items: center;
        gap: 7px;

        padding:
          8px;

        border-radius: 8px;

        background:
          var(--secondary-background-color);
      }

      .health-item > ha-icon {
        --mdc-icon-size: 15px;
        width: 24px;
        height: 24px;
        display: grid;
        place-items: center;
        border-radius: 7px;
        color: var(--secondary-text-color);
        background: color-mix(in srgb, var(--primary-text-color) 5%, transparent);
      }

      .health-item.ok > ha-icon {
        color: var(--success-color, var(--primary-color));
      }

      .health-item.warning > ha-icon {
        color: var(--warning-color, var(--error-color));
      }

      .health-item small {
        display: block;

        color:
          var(--secondary-text-color);

        font-size: 9px;
      }

      .health-item strong {
        display: block;

        margin-top: 1px;

        overflow: hidden;

        color:
          var(--primary-text-color);

        font-size: 11px;

        font-weight: 650;

        text-overflow: ellipsis;

        white-space: nowrap;
      }

      .health .section-hint {
        display: inline-flex;
        align-items: center;
        gap: 5px;
      }

      .health .section-hint ha-icon {
        --mdc-icon-size: 15px;
      }

      .health-item.ok strong {
        color: var(--success-color, var(--primary-color));
      }

      .health-item.warning strong {
        color: var(--warning-color, var(--error-color));
      }

      /* =========================
         EMPTY
         ========================= */

      .empty {
        min-height: 70vh;

        display: grid;

        place-items: center;

        align-content: center;

        gap: 7px;

        color:
          var(--secondary-text-color);
      }

      .empty > ha-icon {
        --mdc-icon-size: 42px;

        color:
          var(--primary-color);
      }

      .empty-title-row {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .empty-refresh {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 28px;
        height: 28px;
        padding: 0;
        border: none;
        border-radius: 8px;
        background: var(--secondary-background-color, rgba(255, 255, 255, 0.08));
        color: var(--primary-text-color);
        cursor: pointer;
      }

      .empty-refresh ha-icon {
        --mdc-icon-size: 18px;
      }

      .empty-hint {
        max-width: 440px;
        margin: 0;
        text-align: center;
        font-size: 13px;
        line-height: 1.5;
      }

      .empty-actions {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 12px;
        margin-top: 14px;
      }

      .empty-action {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        min-width: 104px;
        height: 36px;
        padding: 0 16px;
        border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.12));
        border-radius: 18px;
        background: var(--card-background-color, #fff);
        color: var(--primary-text-color);
        font: inherit;
        cursor: pointer;
      }

      /* .empty span sets the 11px hint size; the button labels need normal text size. */
      .empty .empty-action span {
        font-size: 14px;
        font-weight: 500;
      }

      .empty-action ha-icon {
        --mdc-icon-size: 18px;
        color: inherit;
      }

      .empty-action-primary {
        border-color: var(--primary-color);
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
      }

      .empty-action:hover:not(:disabled) {
        filter: brightness(0.96);
      }

      .empty-action:disabled {
        cursor: default;
        opacity: 0.7;
      }

      .empty-action ha-icon.spinning {
        animation: mammotion-empty-spin 1s linear infinite;
      }

      @keyframes mammotion-empty-spin {
        to { transform: rotate(360deg); }
      }

      .empty-refresh:disabled {
        cursor: default;
        opacity: 0.6;
      }

      .empty strong {
        color:
          var(--primary-text-color);

        font-size: 17px;
      }

      .empty span {
        font-size: 11px;
      }

      .empty-loading ha-icon {
        animation: mammotion-link-pulse 1.6s ease-in-out infinite;
      }

      .empty-error ha-icon {
        color: var(--error-color);
      }

      .muted {
        color:
          var(--secondary-text-color);

        font-size: 10px;
      }

      /* =========================
         REPORT DIALOG
         ========================= */

      .report-overlay {
        position: fixed;

        inset: 0;

        z-index: 10000;

        display: grid;

        place-items: center;

        padding: 14px;

        background:
          color-mix(
            in srgb,
            var(--primary-text-color)
            50%,
            transparent
          );
      }

      .report-dialog {
        width:
          min(720px, 100%);

        height:
          min(84vh, 780px);

        display: flex;

        flex-direction: column;

        overflow: hidden;

        border-radius: 14px;

        background:
          var(--card-background-color);

        box-shadow:
          0 16px 40px
          color-mix(
            in srgb,
            var(--primary-text-color)
            22%,
            transparent
          );
      }

      .report-dialog header {
        min-height: 64px;

        display: flex;

        align-items: center;

        justify-content: space-between;

        padding:
          0 10px 0 22px;

        border-bottom:
          1px solid
          var(--divider-color);
      }

      .report-dialog header strong {
        font-size: 20px;

        font-weight: 700;

        letter-spacing: -0.01em;
      }

      .report-dialog iframe {
        flex: 1;

        width: 100%;

        border: 0;

        background:
          var(--card-background-color);
      }

      .report-close {
        width: 32px;
        height: 32px;

        border: 0;

        border-radius: 8px;

        background:
          transparent;

        color:
          var(--primary-text-color);

        font-size: 21px;

        cursor: pointer;
      }

      .report-close:hover {
        background:
          var(--secondary-background-color);
      }

      /* =========================
         FOCUS
         ========================= */

      .control-button:focus-visible,
      .nav-menu:focus-visible,
      .schedule-picker-toggle:focus-visible,
      .schedule-picker-option:focus-visible,
      .header select:focus-visible,
      .map-tool:focus-visible,
      .report-row:focus-visible,
      .report-summary:focus-visible,
      .report-link:focus-visible,
      .report-close:focus-visible {
        outline:
          2px solid
          var(--primary-color);

        outline-offset: 2px;
      }

      /* =========================
         REDUCED MOTION
         ========================= */

      @keyframes mammotion-breathe {
        0%, 100% { opacity: .72; }
        50% { opacity: 1; }
      }

      @keyframes mammotion-icon-breathe {
        0%, 100% { transform: translateY(0); opacity: .88; }
        50% { transform: translateY(-1px); opacity: 1; }
      }

      @keyframes mammotion-progress-shine {
        0% { left: -38%; opacity: 0; }
        16% { opacity: .72; }
        68% { opacity: .72; }
        84%, 100% { left: 112%; opacity: 0; }
      }

      @keyframes mammotion-map-pulse {
        0%, 100% { opacity: .55; }
        50% { opacity: 1; }
      }

      @media (
        prefers-reduced-motion: reduce
      ) {
        *,
        *::before,
        *::after {
          transition-duration:
            0s !important;

          animation:
            none !important;
        }
      }

      /* =========================
         1100
         ========================= */

      @media (max-width: 1100px) {

        main {
          padding:
            14px 16px 24px;
        }

        .top-grid {
          grid-template-columns:
            290px minmax(0, 1fr);
        }

        .map-wrap #leaflet-map {
          height: auto;
          min-height: 0;
        }

        .bottom-grid {
          grid-template-columns:
            repeat(2, minmax(0, 1fr));
        }

        .health {
          grid-column: auto;
        }
      }

      /* =========================
         800
         ========================= */

      @media (max-width: 800px) {

        main {
          padding:
            12px 12px 20px;
        }

        .header {
          align-items:
            flex-start;

          flex-direction:
            column;

          gap: 10px;
        }

        .header-right {
          width: 100%;

          justify-content:
            space-between;

          flex-wrap: wrap;
        }

        .header select {
          width: 100%;

          order: 2;
        }

        .header-meta {
          width: 100%;
          flex-wrap: wrap;
          justify-content: flex-start;
          align-content: flex-start;
          gap: 8px;
        }

        /* Connection chips and the online/battery row are two nested wrapping flex boxes. On a narrow screen the outer row is not full, so the inner row wraps again.
           Remove both boxes so every icon shares one wrap flow and a new line starts only when the current row cannot fit them. */
        .header-connection,
        .header-summary {
          display: contents;
        }

        .header-connection > .local-link,
        .header-connection > .network-chip-anchor,
        .header-connection > .history-popover-anchor,
        .header-connection > .connection-chip,
        .header-summary > .connection-chip,
        .header-summary > .online,
        .header-summary > .battery,
        .header-summary > .header-settings {
          flex: 0 0 auto;
          min-width: max-content;
        }

        .top-grid {
          grid-template-columns:
            1fr;
        }

        .control-card {
          height: auto;
          min-height: 0;
          /* iOS paints a second copy of a card that has a filter inside border-radius plus overflow:hidden, so the controls and the map each appear twice. */
          overflow: clip;
        }

        .map-wrap {
          min-height: 0;
          overflow: clip;
        }

        .status-device-hero-img,
        .status-hero-inner:hover .status-device-hero-img,
        .tone-active .status-device-hero-img {
          filter: none;
          transform: none;
          animation: none;
        }

        .map-texture,
        .map-legend {
          filter: none;
          -webkit-backdrop-filter: none;
          backdrop-filter: none;
        }

        .status-hero-inner {
          min-height: 200px;
        }

        /* Mobile: keep Biz-like row (status left, hero image right) but give image more room */
        .status-hero-content {
          flex-direction: row;
          align-items: center;
          gap: 8px;
        }

        .status-main {
          flex: 0 1 38%;
          width: auto;
          min-width: 0;
        }

        .status-device-showcase {
          flex: 1 1 62%;
          height: 210px;
          min-height: 0;
          max-width: none;
          justify-content: flex-end;
        }

        .status-device-hero-img {
          max-height: 210px;
          width: 100%;
          margin: 0;
          object-position: right center;
        }

        .status-hero-inner:has(> .job) .status-hero-content {
          min-height: 210px;
        }

        .map-wrap {
          order: 2;
        }

        .map-wrap #leaflet-map {
          height: 340px;
          min-height: 300px;
        }

        .bottom-grid {
          grid-template-columns:
            1fr;
        }

        .health {
          grid-column: auto;
        }
      }

      /* =========================
         520
         ========================= */

      @media (max-width: 520px) {

        .header-connection {
          justify-content: flex-start;
        }

        .status-icon-wrap {
          width: 44px;
          height: 44px;
        }

        .status-icon-wrap ha-icon {
          --mdc-icon-size: 24px;
        }

        .status-hero-inner {
          min-height: 228px;
          padding: 19px;
        }

        .status-main {
          flex-basis: 34%;
        }

        .status-device-showcase {
          flex-basis: 66%;
          height: 250px;
        }

        .status-device-hero-img {
          max-height: 250px;
        }

        .status-hero-inner:has(> .job) .status-hero-content {
          min-height: 250px;
        }

        .status-hero-inner strong {
          font-size: 20px;
        }

        .actions {
          padding:
            13px;
        }

        .actions-grid {
          grid-template-columns:
            1fr;
        }

        .job,
        .schedule,
        .reports,
        .health {
          padding:
            13px;
        }

        /* Covered, remaining, and time left are short numbers, so a narrow screen still keeps one row of three columns. Two columns would push the third item onto the next row. */
        .job .stats {
          grid-template-columns:
            repeat(3, minmax(0, 1fr));
        }

        .schedule-controls {
          flex-direction:
            column;

          align-items:
            stretch;
        }

        .schedule .control-button {
          width: 100%;
        }

        .map-wrap #leaflet-map {
          height: 300px;
          min-height: 270px;
        }

        .report-row {
          grid-template-columns:
            22px minmax(0, 1fr) 14px;
        }
      }

    `;

    this.appendChild(style);
  }
}

// Keep in sync with PANEL_COMPONENT_NAME in panel.py (cache-bust version bumps).
const PANEL_CUSTOM_TAGS = [
  "mammotion-panel-v56",
  "mammotion-panel-v55",
  "mammotion-panel-v53",
  "mammotion-panel-v52",
  "mammotion-panel-v51",
  "mammotion-panel-v50",
  "mammotion-panel-v49",
  "mammotion-panel-v48",
  "mammotion-panel-v47",
  "mammotion-panel-v46",
  "mammotion-panel-v45",
  "mammotion-panel-v44",
  "mammotion-panel-v43",
  "mammotion-panel-v37",
  "mammotion-panel-v36",
  "mammotion-panel-v35",
  "mammotion-panel-v34",
  "mammotion-panel-v33",
  "mammotion-panel-v32",
  "mammotion-panel-v31",
  "mammotion-panel-v30",
  "mammotion-panel-v29",
  "mammotion-panel-v28",
  "mammotion-panel-v27",
  "mammotion-panel-v26",
  "mammotion-panel-v25",
  "mammotion-panel-v24",
  "mammotion-panel-v23",
  "mammotion-panel-v22",
  "mammotion-panel-v21",
  "mammotion-panel-v20",
  "mammotion-panel-v19",
  "mammotion-panel-v18",
  "mammotion-panel-v17",
  "mammotion-panel-v16",
  "mammotion-panel-v15",
  "mammotion-panel-v14",
  "mammotion-panel-v13",
  "mammotion-panel-v12",
  "mammotion-panel-v11",
  "mammotion-panel-v10",
  "mammotion-panel-v9",
  "mammotion-panel-v8",
  "mammotion-panel-v7",
  "mammotion-panel-v6",
];
for (const tag of PANEL_CUSTOM_TAGS) {
  if (customElements.get(tag)) continue;
  // HA uses a scoped registry: one class constructor can only back one tag name.
  class MammotionPanelElement extends MammotionPanel {}
  customElements.define(tag, MammotionPanelElement);
}
})();
