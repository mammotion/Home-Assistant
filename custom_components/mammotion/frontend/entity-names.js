(() => {
  // Entity labels come from the registry name, which Home Assistant fills once
  // from the instance language. Profile language (/profile/general) does not
  // rewrite that name. Apply the integration's entity translations while
  // rendering, including the more-info dialog opened from the overview, so a
  // language change updates the labels without a restart.
  const DOMAIN = "mammotion";
  const PACK_LANGUAGES = ["en", "zh-Hans", "de", "fr"];
  const CARD = "ha-device-entities-card";
  // The device page sorts by name. Restore the control order before render.
  const DEVICE_PAGE_ORDER = [
    "lawn_mower",
    "immediate_work_area",
    "immediate_knife_height",
    "oauth_task_select",
    "start_planned_mowing",
    "end_current_job",
    "cancel_return_to_dock",
    "online",
    "main_status",
    "battery_level",
    "charging",
    "wifi_signal_grid",
    "four_g_signal_grid",
    "wifi_enable",
    "local_connection_status",
    "work_area",
    "work_progress",
    "elapsed_time",
    "left_time",
    "remain_area",
    "error_code",
    "problem",
    "self_check_status",
    "device_nickname",
  ];
  const devicePageRank = (entry) => {
    if (entry?.platform !== DOMAIN) return 10000;
    const index = DEVICE_PAGE_ORDER.indexOf(entry.translation_key);
    return index === -1 ? 9000 : index;
  };
  const orderDeviceEntities = (entities) => {
    if (!Array.isArray(entities) || !entities.some((entry) => entry?.platform === DOMAIN)) {
      return entities;
    }
    const originalIndex = new Map(entities.map((entry, index) => [entry, index]));
    return entities.slice().sort((left, right) => {
      const rank = devicePageRank(left) - devicePageRank(right);
      if (rank) return rank;
      return (originalIndex.get(left) ?? 0) - (originalIndex.get(right) ?? 0);
    });
  };
  const AREA_STRATEGY = "home-area-view-strategy";
  // After the default English name changed, the entity registry still holds the old name. Treat only that old name as an unmodified default.
  const LEGACY_ENTITY_NAMES = {
    "component.mammotion.entity.sensor.device_nickname.name": ["Device Nickname"],
  };

  let packs = null;
  let loading = null;

  const profileLanguage = (hass) => {
    const raw = hass?.locale?.language || hass?.language || hass?.config?.language || "en";
    const value = String(raw).replaceAll("_", "-");
    const lower = value.toLowerCase();
    if (lower === "zh" || lower.startsWith("zh-hans") || lower === "zh-cn") return "zh-Hans";
    if (lower.startsWith("de")) return "de";
    if (lower.startsWith("fr")) return "fr";
    return "en";
  };

  const nameKey = (entry) => {
    const domain = String(entry.entity_id || "").split(".", 1)[0];
    return `component.${DOMAIN}.entity.${domain}.${entry.translation_key}.name`;
  };

  const loadPacks = (hass) => {
    if (packs) return Promise.resolve(packs);
    if (loading) return loading;
    loading = Promise.all(
      PACK_LANGUAGES.map((language) =>
        hass
          .callWS({
            type: "frontend/get_translations",
            language,
            category: "entity",
            integration: DOMAIN,
          })
          .then((result) => [language, result?.resources || {}])
          .catch(() => [language, {}])
      )
    )
      .then((entries) => {
        packs = Object.fromEntries(entries);
        loading = null;
        refreshOpenNames();
        return packs;
      })
      .catch(() => {
        loading = null;
        return null;
      });
    return loading;
  };

  const translatedName = (hass, entry) => {
    if (!packs || entry?.platform !== DOMAIN || !entry.translation_key || !entry.entity_id) {
      return null;
    }
    const key = nameKey(entry);
    const known = new Set(
      PACK_LANGUAGES.map((language) => packs[language]?.[key]).filter((name) => name)
    );
    for (const legacy of LEGACY_ENTITY_NAMES[key] || []) known.add(legacy);
    if (entry.name && !known.has(entry.name)) return null;
    return packs[profileLanguage(hass)]?.[key] || packs.en?.[key] || null;
  };

  const withTranslatedName = function (entry) {
    const hass = this.hass;
    if (hass?.callWS && !packs) {
      loadPacks(hass).then((loaded) => {
        if (loaded) this.requestUpdate?.();
      });
    }
    const name = translatedName(hass, entry);
    if (!name || name === entry.stateName) return entry;
    return { ...entry, stateName: name };
  };

  const patchCard = (constructor) => {
    const proto = constructor?.prototype;
    if (!proto || proto.__mammotionEntityNames || typeof proto._renderEntity !== "function") {
      return;
    }
    proto.__mammotionEntityNames = true;
    if (typeof proto.render === "function" && !proto.__mammotionDeviceOrder) {
      proto.__mammotionDeviceOrder = true;
      const render = proto.render;
      proto.render = function () {
        const entities = this.entities;
        const ordered = orderDeviceEntities(entities);
        if (ordered === entities) return render.call(this);
        Object.defineProperty(this, "entities", {
          configurable: true,
          get: () => ordered,
        });
        try {
          return render.call(this);
        } finally {
          delete this.entities;
        }
      };
    }
    const renderEntity = proto._renderEntity;
    const renderUnavailable = proto._renderUnavailableEntity;
    proto._renderEntity = function (entry) {
      return renderEntity.call(this, withTranslatedName.call(this, entry));
    };
    if (typeof renderUnavailable === "function") {
      proto._renderUnavailableEntity = function (entry) {
        return renderUnavailable.call(this, withTranslatedName.call(this, entry));
      };
    }
  };

  const isEmptyAreaSeparator = (section) => {
    if (section?.type !== "grid" || section.cards?.length !== 1) return false;
    const [heading] = section.cards;
    return (
      heading?.type === "heading" &&
      heading.heading_style === "subtitle" &&
      !String(heading.heading || "").trim()
    );
  };

  const registryEntry = (hass, entityId) => hass?.entities?.[entityId] || null;

  const knownNames = (entry) => {
    const key = nameKey(entry);
    return new Set(
      PACK_LANGUAGES.map((language) => packs?.[language]?.[key]).filter((name) => name)
    );
  };

  const ensurePacks = (hass, host) => {
    if (!hass?.callWS || packs) return;
    loadPacks(hass).then((loaded) => {
      if (loaded) host?.requestUpdate?.();
    });
  };

  // More-info title and the state row both render the registry name. Replace
  // only a name we know is an untranslated Mammotion label.
  const applyTranslatedText = (node, hass, entry, { requireKnownCurrent = false } = {}) => {
    const name = translatedName(hass, entry);
    if (!name || !node) return;
    const current = node.textContent.trim();
    if (!current || current === name) return;
    if (requireKnownCurrent) {
      const registryNames = [entry.name, entry.original_name].filter(Boolean);
      if (!knownNames(entry).has(current) && !registryNames.includes(current)) return;
    }
    node.textContent = name;
    node.title = name;
  };

  const patchUpdated = (constructor, apply) => {
    const proto = constructor?.prototype;
    if (!proto || proto.__mammotionEntityNames || typeof proto.updated !== "function") return;
    proto.__mammotionEntityNames = true;
    const updated = proto.updated;
    proto.updated = function (changed) {
      const result = updated.call(this, changed);
      apply.call(this);
      return result;
    };
  };

  const patchStateInfo = (constructor) => {
    patchUpdated(constructor, function () {
      const hass = this.hass;
      const entry = registryEntry(hass, this.stateObj?.entity_id);
      ensurePacks(hass, this);
      applyTranslatedText(this.renderRoot?.querySelector?.(".name"), hass, entry);
    });
  };

  const patchMoreInfoDialog = (constructor) => {
    patchUpdated(constructor, function () {
      const hass = this.hass;
      const entry = registryEntry(hass, this._entityId);
      ensurePacks(hass, this);
      applyTranslatedText(
        this.renderRoot?.querySelector?.(".title .main"),
        hass,
        entry,
        { requireKnownCurrent: true }
      );
    });
  };

  // Names on the activity page come from registry names returned by the log API and are not recomputed for the user's language.
  // Replace only integration names we recognize. A name the user has edited stays as it is.
  const patchLogbookEntry = (constructor) => {
    patchUpdated(constructor, function () {
      const hass = this.hass;
      const entityId = this.item?.entityId || this.item?.entity_id;
      if (!entityId) return;
      const entry = registryEntry(hass, entityId);
      ensurePacks(hass, this);
      applyTranslatedText(
        this.renderRoot?.querySelector?.(".subject button.link"),
        hass,
        entry
      );
    });
  };

  const refreshOpenNames = () => {
    const visit = (root) => {
      if (!root?.querySelectorAll) return;
      for (const element of root.querySelectorAll("*")) {
        if (
          element.localName === "state-info" ||
          element.localName === "ha-more-info-dialog" ||
          element.localName === "ha-logbook-entry"
        ) {
          element.requestUpdate?.();
        }
        if (element.shadowRoot) visit(element.shadowRoot);
      }
    };
    visit(document);
  };

  const patchAreaStrategy = (constructor) => {
    if (
      !constructor ||
      constructor.__mammotionCompactAreaLayout ||
      typeof constructor.generate !== "function"
    ) {
      return;
    }
    constructor.__mammotionCompactAreaLayout = true;
    const generate = constructor.generate;
    constructor.generate = async function (...args) {
      const config = await generate.apply(this, args);
      if (config?.type !== "sections" || !Array.isArray(config.sections)) return config;
      const sections = config.sections.filter((section) => !isEmptyAreaSeparator(section));
      return sections.length === config.sections.length ? config : { ...config, sections };
    };
  };

  customElements.whenDefined(CARD).then(patchCard);
  customElements.whenDefined("state-info").then(patchStateInfo);
  customElements.whenDefined("ha-more-info-dialog").then(patchMoreInfoDialog);
  customElements.whenDefined("ha-logbook-entry").then(patchLogbookEntry);
  customElements
    .whenDefined(AREA_STRATEGY)
    .then(() => patchAreaStrategy(customElements.get(AREA_STRATEGY)));
})();
