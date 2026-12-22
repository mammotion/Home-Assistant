(() => {
  if (window.__mammotionFlowRefreshInstalled) return;
  window.__mammotionFlowRefreshInstalled = true;

  const REFRESH_PATH =
    "M17.65,6.35C16.2,4.9 14.21,4 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C15.73,20 18.84,17.45 19.73,14H17.65C16.83,16.33 14.61,18 12,18A6,6 0 0,1 6,12A6,6 0 0,1 12,6C13.66,6 15.14,6.69 16.22,7.78L13,11H20V4L17.65,6.35Z";
  const LABELS = {
    en: "Refresh bound devices",
    zh: "刷新绑定设备",
    fr: "Actualiser les appareils liés",
    de: "Gebundene Geräte aktualisieren",
  };
  const ENABLE_LABELS = {
    en: "Enable Local Access",
    zh: "开启本地访问",
    fr: "Activer l'accès local",
    de: "Lokalen Zugriff aktivieren",
  };
  // The label text itself is the marker. The form strips zero-width characters, so they cannot be used to detect it.
  // Every localized form that config_flow.py can put after the row label must be listed
  // here (local access disabled and firmware unsupported labels), otherwise the row is
  // not disabled in that language.
  const BLOCKED_PHRASES = [
    "(Local Access Disabled)",
    "(本地访问未开启)",
    "(Lokaler Zugriff deaktiviert)",
    "(Accès local désactivé)",
    "(Unavailable)",
    "(不可选)",
    "(Indisponible)",
    "(Unsupported device)",
    "(机型不支持)",
    "(Modèle non pris en charge)",
    "(Modell nicht unterstützt)",
    "(Firmware not supported)",
    "(固件版本不支持)",
    "(Firmware non pris en charge)",
    "(Firmware nicht unterstützt)",
  ];
  const isBlockedText = (text) => {
    const value = String(text || "").replace(/\s+/g, " ");
    // Offline / unknown cloud status no longer blocks a row: a supported mower can be
    // added while offline. Only the parenthesised phrases above block selection.
    return BLOCKED_PHRASES.some((phrase) => value.includes(phrase));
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

  const language = () => {
    const hass = document.querySelector("home-assistant")?.hass;
    const raw =
      hass?.locale?.language ||
      hass?.language ||
      document.documentElement.lang ||
      "en";
    return String(raw).toLowerCase().replaceAll("_", "-").split("-")[0] || "en";
  };

  const isMammotionFlow = (dialog) => {
    const step = dialog?._step;
    // An options-flow step.handler is the config-entry id. Check the domain first, or switching from cloud to local removes the refresh button.
    const domain =
      dialog?._params?.domain ||
      step?.translation_domain ||
      dialog?._params?.manifest?.domain;
    if (domain) return domain === "mammotion";
    const handler = step?.handler || dialog?._handler;
    return !handler || handler === "mammotion";
  };

  const isDeviceStep = (dialog) => {
    const step = dialog?._step;
    if (
      !step ||
      step.type !== "form" ||
      (step.step_id !== "local_device" && step.step_id !== "cloud_device")
    ) {
      return false;
    }
    return isMammotionFlow(dialog);
  };

  const isConnectionStep = (dialog) => {
    const step = dialog?._step;
    return Boolean(
      step &&
        step.type === "form" &&
        step.step_id === "connection_mode" &&
        isMammotionFlow(dialog)
    );
  };

  // Read-only options steps. Submitting their form returns create_entry, so HA shows a
  // success screen before closing. Closing the dialog directly makes the footer Close
  // button behave like the header X.
  const isInfoOnlyStep = (dialog) => {
    const step = dialog?._step;
    return Boolean(
      step &&
        step.type === "form" &&
        (step.step_id === "local_access_local" ||
          step.step_id === "local_access_cloud") &&
        isMammotionFlow(dialog)
    );
  };

  const closeFlowDialog = (dialog) => {
    if (typeof dialog.closeDialog === "function") {
      dialog.closeDialog();
      return;
    }
    const root = dialog.shadowRoot || dialog;
    deepQuery('[data-dialog="close"]', root)?.click();
  };

  const infoOnlyCloseDialog = (event) => {
    const path = event.composedPath?.() || [];
    const dialog = path.find(
      (node) => node?.localName === "dialog-data-entry-flow"
    );
    if (!dialog || !isInfoOnlyStep(dialog)) return null;
    // A form footer holds only the submit button. The slot markers on the header X
    // and on links inside the markdown description are different.
    const isSubmit = path.some(
      (node) => node?.getAttribute?.("slot") === "primaryAction"
    );
    return isSubmit ? dialog : null;
  };

  const flowStep = async (dialog, flowId, userInput) => {
    const flowConfig = dialog._params?.flowConfig;
    if (typeof flowConfig?.handleFlowStep === "function") {
      return flowConfig.handleFlowStep(dialog.hass, flowId, userInput);
    }
    const type =
      flowConfig?.flowType === "options_flow"
        ? "config_entries/options/flow/configure"
        : "config_entries/flow/configure";
    return dialog.hass.callWS({ type, flow_id: flowId, user_input: userInput });
  };

  const refreshDevices = async (dialog) => {
    if (!dialog || dialog._mammotionRefreshBusy) return;
    const step = dialog._step;
    if (!step?.flow_id || !dialog.hass) return;
    const button = deepQuery(
      "[data-mammotion-refresh-devices]",
      dialog.shadowRoot || dialog
    );
    dialog._mammotionRefreshBusy = true;
    if (button) button.disabled = true;
    try {
      const next = await flowStep(dialog, step.flow_id, {
        refresh_bound_devices: true,
      });
      if (typeof dialog._processStep === "function") {
        await dialog._processStep(next);
      } else {
        const event = new Event("flow-update", { bubbles: true, composed: true });
        event.detail = { step: next };
        dialog.dispatchEvent(event);
      }
    } catch (error) {
      console.error("Mammotion bound device refresh failed", error);
    } finally {
      dialog._mammotionRefreshBusy = false;
      if (button) button.disabled = false;
    }
  };

  const clearBlockedValue = (row, radio) => {
    if (!radio || radio.value == null || radio.value === "") return;
    let host = row?.getRootNode?.()?.host;
    while (host) {
      if (String(host.value ?? "") === String(radio.value)) {
        host.value = undefined;
        host.dispatchEvent(
          new CustomEvent("value-changed", {
            detail: { value: undefined },
            bubbles: true,
            composed: true,
          })
        );
      }
      host = host.getRootNode?.()?.host;
    }
  };

  const markBlockedLabel = (span) => {
    const text = span.textContent || "";
    if (!isBlockedText(text)) return;
    if (span.dataset.mammotionHaOff !== "1") {
      const visible = text.replaceAll("\u2060", "");
      const splitAt = visible.lastIndexOf("(");
      span.textContent = "";
      if (splitAt >= 0) {
        span.append(document.createTextNode(visible.slice(0, splitAt)));
        const note = document.createElement("span");
        note.textContent = visible.slice(splitAt);
        note.style.color = "var(--error-color, #db4437)";
        span.append(note);
      } else {
        span.append(document.createTextNode(visible));
      }
      span.dataset.mammotionHaOff = "1";
    }
    if (span.localName === "ha-radio-option") {
      span.disabled = true;
      clearBlockedValue(span, span);
      return;
    }
    const row = span.closest("label");
    if (row) {
      row.dataset.mammotionHaOff = "1";
      // The whole row ignores clicks so the radio cannot be checked.
      row.style.pointerEvents = "none";
    }
    const radio = row?.querySelector("ha-radio-option");
    if (radio) radio.disabled = true;
    clearBlockedValue(row, radio);
  };

  const paintBlockedRows = (root) => {
    const seen = new Set();
    const visit = (node) => {
      if (!node || seen.has(node)) return;
      seen.add(node);
      if (node.localName === "ha-radio-option") {
        markBlockedLabel(node);
      }
      if (node.localName === "span" && node.classList?.contains("label")) {
        markBlockedLabel(node);
      }
      if (node.shadowRoot) visit(node.shadowRoot);
      for (const child of node.querySelectorAll?.("*") || []) visit(child);
    };
    visit(root);
  };

  const refreshHost = (dialog) => {
    const root = dialog.shadowRoot || dialog;
    // Current HA places the top-right button in ha-dialog headerActionItems instead of attaching it directly on the header.
    return (
      deepQuery("ha-dialog", root) || deepQuery("ha-dialog-header", root)
    );
  };

  const syncEnableLink = (dialog, host) => {
    const root = dialog.shadowRoot || dialog;
    let link = deepQuery("[data-mammotion-enable-local-access]", root);
    const url = String(
      dialog?._step?.description_placeholders?.integration_device_url || ""
    ).trim();
    // The Local option already carries the link: no second one floating in the footer.
    if (!host || !isConnectionStep(dialog) || !url) {
      link?.remove();
      return;
    }
    if (!link) {
      link = document.createElement("a");
      link.dataset.mammotionEnableLocalAccess = "1";
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      // secondaryAction sits in the same row as the submit button. auto margin keeps the link on the left.
      link.style.marginRight = "auto";
      link.style.alignSelf = "center";
      link.style.color = "var(--primary-color)";
      link.style.fontSize = "14px";
      link.style.textDecoration = "none";
      link.style.padding = "0 8px";
      host.append(link);
    } else if (link.parentElement !== host) {
      host.append(link);
    }
    // This runs inside the dialog's MutationObserver. Write only when the value really
    // changes: assigning textContent always replaces the text node, which is a new
    // childList mutation, re-runs this callback, and freezes the tab in an endless loop.
    if (link.slot !== "secondaryAction") link.slot = "secondaryAction";
    if (link.getAttribute("href") !== url) link.href = url;
    const text = ENABLE_LABELS[language()] || ENABLE_LABELS.en;
    if (link.textContent !== text) link.textContent = text;
  };

  const syncDialog = (dialog) => {
    const host = refreshHost(dialog);
    syncEnableLink(dialog, host);
    if (!host) return;
    let button = deepQuery(
      "[data-mammotion-refresh-devices]",
      dialog.shadowRoot || dialog
    );
    if (!isDeviceStep(dialog)) {
      button?.remove();
      return;
    }
    if (!button) {
      button = document.createElement("ha-icon-button");
      button.dataset.mammotionRefreshDevices = "1";
      host.append(button);
    } else if (button.parentElement !== host) {
      host.append(button);
    }
    button.slot = host.localName === "ha-dialog" ? "headerActionItems" : "actionItems";
    button.path = REFRESH_PATH;
    button.label = LABELS[language()] || LABELS.en;
    button.disabled = Boolean(dialog._mammotionRefreshBusy);
    paintBlockedRows(dialog);
  };

  const dialogFromEvent = (event) => {
    for (const node of event.composedPath()) {
      if (node?.localName === "dialog-data-entry-flow") return node;
    }
    return deepQuery("dialog-data-entry-flow");
  };

  const blockedRowClick = (event) =>
    event.composedPath().some((node) => {
      if (node?.dataset?.mammotionHaOff === "1") return true;
      if (node?.localName !== "label" && node?.localName !== "span") return false;
      return isBlockedText(node.textContent);
    });

  document.addEventListener(
    "click",
    (event) => {
      const infoDialog = infoOnlyCloseDialog(event);
      if (infoDialog) {
        event.preventDefault();
        event.stopPropagation();
        closeFlowDialog(infoDialog);
        return;
      }
      if (blockedRowClick(event)) {
        event.preventDefault();
        event.stopPropagation();
        return;
      }
      const hit = event.composedPath().some(
        (node) => node?.dataset?.mammotionRefreshDevices
      );
      if (!hit) return;
      event.preventDefault();
      event.stopPropagation();
      void refreshDevices(dialogFromEvent(event));
    },
    true
  );

  document.addEventListener(
    "pointerdown",
    (event) => {
      if (!blockedRowClick(event)) return;
      event.preventDefault();
      event.stopPropagation();
    },
    true
  );

  const watchDialog = (dialog) => {
    if (!dialog?.shadowRoot || dialog.dataset.mammotionRefreshWatch === "1") return;
    dialog.dataset.mammotionRefreshWatch = "1";
    const observer = new MutationObserver(() => syncDialog(dialog));
    observer.observe(dialog.shadowRoot, { childList: true, subtree: true });
    const inner = deepQuery("ha-dialog", dialog.shadowRoot)?.shadowRoot;
    if (inner) observer.observe(inner, { childList: true, subtree: true });
    syncDialog(dialog);
  };

  const scan = () => {
    const seen = new Set();
    const visit = (node) => {
      if (!node || seen.has(node)) return;
      seen.add(node);
      if (node.localName === "dialog-data-entry-flow") {
        watchDialog(node);
        syncDialog(node);
      }
      if (node.shadowRoot) visit(node.shadowRoot);
      for (const child of node.querySelectorAll?.("*") || []) visit(child);
    };
    visit(document);
  };

  new MutationObserver(scan).observe(document.documentElement, {
    childList: true,
    subtree: true,
  });
  scan();
  window.setInterval(scan, 400);
})();
