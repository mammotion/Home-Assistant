(() => {
  const REPORT_TRANSLATIONS = {
    en: "Job report", zh: "作业报告", fr: "Rapport de tâche", de: "Auftragsbericht",
  };
  const deepQuery = (selector, root = document) => {
    const direct = root?.querySelector?.(selector);
    if (direct) return direct;
    for (const element of root?.querySelectorAll?.("*") || []) {
      if (!element.shadowRoot) continue;
      const nested = deepQuery(selector, element.shadowRoot);
      if (nested) return nested;
    }
    return null;
  };
  const currentHass = (dialog) =>
    document.querySelector("home-assistant")?.hass ||
    dialog?.hass ||
    window.hass;
  const currentLanguage = (dialog) => {
    const hass = currentHass(dialog);
    const raw = hass?.locale?.language || hass?.config?.language || document.documentElement.lang || navigator.language || "en";
    return String(raw).toLowerCase().replaceAll("_", "-").split("-")[0] || "en";
  };
  const reportTitle = (dialog) => REPORT_TRANSLATIONS[currentLanguage(dialog)] || REPORT_TRANSLATIONS.en;
  const localizedUrl = (url, dialog) => {
    const target = new URL(url, window.location.origin);
    target.searchParams.set("lang", currentLanguage(dialog));
    return target.href;
  };
  const hideNativeAttributes = (root) => {
    const candidates = [
      deepQuery("ha-more-info-info", root),
      deepQuery("ha-attributes", root),
      deepQuery(".attributes", root),
    ].filter(Boolean);
    candidates.forEach((element) => {
      if (element.id !== "mammotion-job-report" && !element.closest("#mammotion-job-report")) {
        element.dataset.mammotionReportHidden = "true";
        element.style.display = "none";
      }
    });
  };
  const inject = (entityId, eventDialog = null) => {
    if (!entityId) return;
    const dialog = eventDialog || deepQuery("ha-more-info-dialog");
    const hass = currentHass(dialog);
    const state = hass?.states?.[entityId];
    const isTaskReport =
      String(entityId).includes("task_report") ||
      String(entityId).includes("job_report") ||
      Boolean(state?.attributes?.view_url) ||
      Array.isArray(state?.attributes?.task_reports);
    if (!isTaskReport) return;
    const url = state?.attributes?.view_url || state?.attributes?.task_reports?.[0]?.view_url;
    if (!dialog || !url) return;
    const root = dialog.shadowRoot;
    if (!root) return;
    hideNativeAttributes(root);
    let frame = root.getElementById("mammotion-job-report");
    const nativeInfo = deepQuery("ha-more-info-info", root);
    if (nativeInfo) {
      nativeInfo.dataset.mammotionReportHidden = "true";
      nativeInfo.style.display = "none";
    }
    if (!frame) {
      frame = document.createElement("iframe");
      frame.id = "mammotion-job-report";
      frame.title = reportTitle(dialog);
      frame.style.cssText =
        "display:block;width:calc(100% - 24px);height:70vh;margin:0 12px 16px;border:0;border-radius:12px;background:#fff";
      const content =
        nativeInfo?.parentElement ||
        deepQuery("ha-dialog-content", root) ||
        deepQuery(".content", root) ||
        root;
      content.prepend(frame);
    }
    frame.title = reportTitle(dialog);
    const abs = localizedUrl(url, dialog);
    // The report view requires auth, and an iframe cannot send the auth header, so sign
    // the path the same way the panel does (auth/sign_path, 1 hour).
    // inject() runs several times per dialog open; compare against the unsigned URL so we
    // only sign and reload when the report actually changes.
    if (frame.dataset.mammotionReportUrl === abs) return;
    frame.dataset.mammotionReportUrl = abs;
    signedReportSrc(hass, abs).then((src) => {
      // Ignore stale results if another report was selected while signing.
      if (frame.dataset.mammotionReportUrl === abs) frame.setAttribute("src", src);
    });
  };
  const signedReportSrc = async (hass, absUrl) => {
    const target = new URL(absUrl);
    const path = `${target.pathname}${target.search}`;
    try {
      const signed = await hass?.callWS?.({ type: "auth/sign_path", path, expires: 3600 });
      if (signed?.path) return signed.path;
    } catch (_err) {}
    // Fall back to the unsigned path, as the panel does.
    return path;
  };

  window.addEventListener("hass-more-info", (event) => {
    const entityId = event.detail?.entityId;
    const eventDialog = event.composedPath?.().find(
      (element) => element?.localName === "ha-more-info-dialog"
    );
    if (!entityId) {
      deepQuery("ha-more-info-dialog")
        ?.shadowRoot?.getElementById("mammotion-job-report")
        ?.remove();
      return;
    }
    window.setTimeout(() => inject(entityId, eventDialog), 80);
    window.setTimeout(() => inject(entityId, eventDialog), 320);
    window.setTimeout(() => inject(entityId, eventDialog), 800);
  });
})();
