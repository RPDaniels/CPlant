/* CPlant — interfaz web. Sin dependencias ni paso de compilación. */
(function () {
  "use strict";

  const D = CPlantDesign;
  const STORE_KEY = "cplant.v1";
  const EDITS_KEY = "cplant.edits.v1";
  let edits = loadEdits();
  let model, design;
  /** Rehace el modelo a partir de los datos base + las ediciones del usuario. */
  function rebuild() {
    const r = D.applyEdits(window.CPLANT_DATA, window.CPLANT_DESIGN || {}, edits);
    model = CPlantCore.createModel(r.data, { minConfidence: model ? model.minConfidence : undefined });
    design = r.design;
    model.baseData = window.CPLANT_DATA;
    model.data = r.data;
  }
  rebuild();
  // Origen de los datos (web/origin.js): tipo de fuente y traducciones de Claude
  const origin = window.CPlantOrigin ? CPlantOrigin.create((window.CPLANT_DESIGN || {}).sourceMeta) : null;
  // Inventario de plagas (web/pests.js); la app funciona igual si no está cargado
  const pestIndex = window.CPlantPests ? CPlantPests.createPestIndex(window.CPLANT_PESTS) : null;
  const pestUI = pestIndex ? CPlantPests.createUI(pestIndex) : null;

  // ---------------------------------------------------------------- i18n
  const T = {
    es: {
      tagline: "Diseña ecosistemas de plantas compañeras",
      disclaimer: "Aviso: CPlant es una herramienta orientativa y se usa por cuenta y riesgo del usuario. Sus datos salen de fuentes publicadas que pueden tener errores o no valer para tu clima y tu suelo, y muchas relaciones entre plantas son tradicionales y no están comprobadas. Contrasta la información antes de plantar. No la uses para decidir si una planta es comestible, medicinal o tóxica.",
      disclaimerOk: "Entendido",
      catalog: "Catálogo", search: "Buscar planta…", all: "Todas",
      ecosystem: "Ecosistema", relayout: "Reordenar", clear: "Vaciar",
      emptyEco: "Añade plantas con el botón + del catálogo para ver sus relaciones.",
      legendGood: "beneficia", legendBad: "perjudica", legendMixed: "ambas", legendUnknown: "sin verificar",
      load: "Cargar ecosistema", current: "— Ecosistema sin guardar —", mine: "Mis ecosistemas", examples: "Ejemplos",
      ecoName: "Nombre del ecosistema", save: "Guardar", delete: "Borrar",
      share: "Copiar enlace", export: "Exportar", import: "Importar",
      analysis: "Análisis", plant: "Planta", pests: "Plagas",
      saved: n => `Guardado «${n}»`, deleted: n => `Borrado «${n}»`, needName: "Escribe un nombre para guardarlo",
      cantDeleteExample: "Los ejemplos no se pueden borrar", linkCopied: "Enlace copiado", noShareHere: "Aquí no se puede crear un enlace: abre CPlant.html con doble clic o en la web", closeTip: "Cerrar",
      imported: n => `${n} ecosistema(s) importado(s)`, importError: "El fichero no es una exportación de CPlant",
      plantsN: n => `${n} plantas`, relN: n => `${n} relaciones`,
      scoreGood: "beneficiosas", scoreBad: "perjudiciales", scoreMixed: "mixtas", scoreUnknown: "sin verificar",
      conflicts: "Conflictos", noConflicts: "Sin relaciones perjudiciales entre las plantas del ecosistema.",
      recommended: "Recomendadas", noRecommended: "Ninguna planta del catálogo beneficia a este ecosistema sin perjudicarlo.",
      threats: "Amenazas", noThreats: "Ninguna planta del catálogo perjudica a este ecosistema.",
      relations: "Relaciones del ecosistema", isolated: "Sin relaciones con el resto",
      helps: "beneficia a", harms: "perjudica a", harmedBy: "pero la perjudica",
      showMore: n => `Ver ${n} más`,
      emptyAnalysis: "Añade plantas al ecosistema para ver recomendaciones, amenazas y conflictos.",
      selectPlant: "Selecciona una planta del catálogo o del grafo.",
      add: "Añadir al ecosistema", remove: "Quitar del ecosistema",
      helpedBy: "Le benefician", hurtBy: "Le perjudican", helpsTo: "Beneficia a", hurtsTo: "Perjudica a",
      none: "—", affects: "afecta a",
      statusMember: "en el ecosistema", statusGood: "recomendada", statusBad: "amenaza",
      minConf: "Mostrar relaciones",
      hiddenUnfit: n => `${n} recomendada(s) oculta(s) porque no encajan con el sitio.`,
      conf: { unverified: "sin verificar", traditional: "tradicional", extension: "extensión agraria", research: "investigación" },
      confFilter: { unverified: "todas", traditional: "tradicionales o mejor", extension: "con fuente de extensión o investigación", research: "sólo investigación" },
    },
    en: {
      tagline: "Design companion-plant ecosystems",
      disclaimer: "Notice: CPlant is a guidance tool and you use it at your own risk. Its data comes from published sources that may contain errors or not suit your climate and soil, and many plant relations are traditional and unproven. Check the information before planting. Do not use it to decide whether a plant is edible, medicinal or toxic.",
      disclaimerOk: "Got it",
      catalog: "Catalog", search: "Search plant…", all: "All",
      ecosystem: "Ecosystem", relayout: "Re-layout", clear: "Clear",
      emptyEco: "Add plants with the + button in the catalog to see how they relate.",
      legendGood: "helps", legendBad: "harms", legendMixed: "both", legendUnknown: "unverified",
      load: "Load ecosystem", current: "— Unsaved ecosystem —", mine: "My ecosystems", examples: "Examples",
      ecoName: "Ecosystem name", save: "Save", delete: "Delete",
      share: "Copy link", export: "Export", import: "Import",
      analysis: "Analysis", plant: "Plant", pests: "Pests",
      saved: n => `Saved “${n}”`, deleted: n => `Deleted “${n}”`, needName: "Type a name to save it",
      cantDeleteExample: "Examples can't be deleted", linkCopied: "Link copied", noShareHere: "Links can't be made here: open CPlant.html by double-clicking it or on the web", closeTip: "Close",
      imported: n => `${n} ecosystem(s) imported`, importError: "This file is not a CPlant export",
      plantsN: n => `${n} plants`, relN: n => `${n} relations`,
      scoreGood: "beneficial", scoreBad: "harmful", scoreMixed: "mixed", scoreUnknown: "unverified",
      conflicts: "Conflicts", noConflicts: "No harmful relations between the plants in this ecosystem.",
      recommended: "Recommended", noRecommended: "No catalog plant helps this ecosystem without harming it.",
      threats: "Threats", noThreats: "No catalog plant harms this ecosystem.",
      relations: "Ecosystem relations", isolated: "Not related to the rest",
      helps: "helps", harms: "harms", harmedBy: "but is harmed by",
      showMore: n => `Show ${n} more`,
      emptyAnalysis: "Add plants to the ecosystem to see recommendations, threats and conflicts.",
      selectPlant: "Select a plant in the catalog or the graph.",
      add: "Add to ecosystem", remove: "Remove from ecosystem",
      helpedBy: "Helped by", hurtBy: "Harmed by", helpsTo: "Helps", hurtsTo: "Harms",
      none: "—", affects: "affects",
      statusMember: "in ecosystem", statusGood: "recommended", statusBad: "threat",
      minConf: "Show relations",
      hiddenUnfit: n => `${n} recommendation(s) hidden because they don't suit the site.`,
      conf: { unverified: "unverified", traditional: "traditional", extension: "extension service", research: "research" },
      confFilter: { unverified: "all", traditional: "traditional or better", extension: "backed by extension or research", research: "research only" },
    },
    fr: {
      tagline: "Concevez des écosystèmes de plantes compagnes",
      disclaimer: "Avertissement : CPlant est un outil indicatif, utilisé aux risques de l'utilisateur. Ses données proviennent de sources publiées qui peuvent contenir des erreurs ou ne pas convenir à votre climat et à votre sol, et beaucoup de relations entre plantes sont traditionnelles et non vérifiées. Vérifiez l'information avant de planter. Ne l'utilisez pas pour décider si une plante est comestible, médicinale ou toxique.",
      disclaimerOk: "Compris",
      catalog: "Catalogue", search: "Chercher une plante…", all: "Toutes",
      ecosystem: "Écosystème", relayout: "Réorganiser", clear: "Vider",
      emptyEco: "Ajoutez des plantes avec le bouton + du catalogue pour voir leurs relations.",
      legendGood: "favorise", legendBad: "nuit", legendMixed: "les deux", legendUnknown: "non vérifiée",
      load: "Charger un écosystème", current: "— Écosystème non enregistré —", mine: "Mes écosystèmes", examples: "Exemples",
      ecoName: "Nom de l'écosystème", save: "Enregistrer", delete: "Supprimer",
      share: "Copier le lien", export: "Exporter", import: "Importer",
      analysis: "Analyse", plant: "Plante", pests: "Ravageurs",
      saved: n => `« ${n} » enregistré`, deleted: n => `« ${n} » supprimé`, needName: "Saisissez un nom pour l'enregistrer",
      cantDeleteExample: "Les exemples ne peuvent pas être supprimés", linkCopied: "Lien copié", noShareHere: "Impossible de créer un lien ici : ouvrez CPlant.html par double-clic ou sur le web", closeTip: "Fermer",
      imported: n => `${n} écosystème(s) importé(s)`, importError: "Ce fichier n'est pas un export de CPlant",
      plantsN: n => `${n} plantes`, relN: n => `${n} relations`,
      scoreGood: "bénéfiques", scoreBad: "nuisibles", scoreMixed: "mixtes", scoreUnknown: "non vérifiées",
      conflicts: "Conflits", noConflicts: "Aucune relation nuisible entre les plantes de l'écosystème.",
      recommended: "Recommandées", noRecommended: "Aucune plante du catalogue ne favorise cet écosystème sans lui nuire.",
      threats: "Menaces", noThreats: "Aucune plante du catalogue ne nuit à cet écosystème.",
      relations: "Relations de l'écosystème", isolated: "Sans relation avec les autres",
      helps: "favorise", harms: "nuit à", harmedBy: "mais lui nuit",
      showMore: n => `Voir ${n} de plus`,
      emptyAnalysis: "Ajoutez des plantes à l'écosystème pour voir recommandations, menaces et conflits.",
      selectPlant: "Sélectionnez une plante dans le catalogue ou le graphe.",
      add: "Ajouter à l'écosystème", remove: "Retirer de l'écosystème",
      helpedBy: "Favorisée par", hurtBy: "Gênée par", helpsTo: "Favorise", hurtsTo: "Nuit à",
      none: "—", affects: "agit sur",
      statusMember: "dans l'écosystème", statusGood: "recommandée", statusBad: "menace",
      minConf: "Afficher les relations",
      hiddenUnfit: n => `${n} recommandation(s) masquée(s) car elles ne conviennent pas au terrain.`,
      conf: { unverified: "non vérifiée", traditional: "traditionnelle", extension: "vulgarisation agricole", research: "recherche" },
      confFilter: { unverified: "toutes", traditional: "traditionnelles ou mieux", extension: "appuyées par la vulgarisation ou la recherche", research: "recherche uniquement" },
    },
  };

  /** Idiomas de la interfaz, en el orden del selector. */
  const LANGS = ["es", "en", "fr"];
  // [español, inglés, francés]
  const GROUPS = {
    Alliacaea: ["Aliáceas", "Alliums", "Alliacées"], Brassicacaea: ["Brasicáceas", "Brassicas", "Choux"],
    Cucurbitacaea: ["Cucurbitáceas", "Cucurbits", "Cucurbitacées"], Leguminosae: ["Leguminosas", "Legumes", "Légumineuses"],
    Solanacaea: ["Solanáceas", "Nightshades", "Solanacées"], Vegetables: ["Hortalizas", "Vegetables", "Légumes"],
    Herbs: ["Aromáticas", "Herbs", "Aromatiques"], Grains: ["Cereales", "Grains", "Céréales"], Flowers: ["Flores", "Flowers", "Fleurs"],
    Fruit: ["Frutales", "Fruit", "Fruitiers"], "Wild plants": ["Silvestres", "Wild plants", "Sauvages"], "": ["Otras", "Other", "Autres"],
  };
  /** Posición de cada idioma en los tipos de relación: [inglés, español, clase, francés]. */
  const TYPE_IDX = { en: 0, es: 1, fr: 3 };
  /** Idioma por defecto: el del navegador si la app lo tiene; si no, inglés. */
  const browserLang = () => {
    const l = (navigator.language || "es").slice(0, 2).toLowerCase();
    return LANGS.includes(l) ? l : "en";
  };

  // ---------------------------------------------------------------- estado
  const store = loadStore();
  const state = {
    lang: LANGS.includes(store.lang) ? store.lang : browserLang(),
    members: (store.current || []).filter(id => model.plants.has(id)),
    minConf: model.CONFIDENCE.includes(store.minConf) ? store.minConf : "unverified",
    selected: null,
    group: null,
    query: "",
    saved: store.saved || {},
    ecoName: store.ecoName || "",
    tab: "analysis",
    view: ["graph", "plan", "cal"].includes(store.view) ? store.view : "graph",
    site: store.site || {},
    plan: normPlan(store.plan),
    fitOnly: !!store.fitOnly,
  };
  const hashIds = readHash();
  if (hashIds) { state.members = hashIds; state.ecoName = ""; }

  const t = key => T[state.lang][key];
  /** Nombre de una planta en el idioma activo (las creadas por el usuario pueden no tener francés). */
  const pName = p => p[state.lang] || p.en || p.es;
  const name = id => pName(model.plants.get(id));
  /** Texto de un tipo de relación [en, es, clase, fr] en el idioma activo; si falta, el inglés. */
  const typeText = v => (v ? v[TYPE_IDX[state.lang]] || v[0] : "");
  const desc = typeId => typeText(model.types[typeId]);
  const confRank = c => model.CONFIDENCE.indexOf(c);
  const bestConf = links => model.CONFIDENCE[Math.max(...links.map(l => confRank(l.conf)))];
  /** Insignia de confianza + enlaces a las fuentes de un grupo de relaciones. */
  function provenance(links) {
    const conf = bestConf(links);
    const srcs = [...new Set(links.map(l => l.src))].filter(k => k !== "cplant");
    const parts = [el("span", { class: `conf ${conf}` }, t("conf")[conf])];
    for (const k of srcs) {
      const [title, url] = model.sources[k] || [k, ""];
      const attrs = origin ? origin.srcAttrs(k, title, state.lang) : { class: "src", title };
      parts.push(url
        ? el("a", { ...attrs, href: url, target: "_blank", rel: "noopener" }, k)
        : el("span", attrs, k));
    }
    return el("span", { class: "prov" }, ...parts);
  }
  const SIDE_TABS = ["analysis", "plant", "site", "edits", ...(pestUI ? ["pests"] : [])];
  const groupLabel = g => (GROUPS[g] || [g, g, g])[LANGS.indexOf(state.lang)];
  const isMember = id => state.members.includes(id);
  const byName = (a, b) => name(a).localeCompare(name(b), state.lang);

  function loadEdits() {
    try {
      const e = JSON.parse(localStorage.getItem(EDITS_KEY));
      if (e && e.format === "cplant-edits") return D.mergeEdits(D.emptyEdits(), e);
    } catch (e) { /* sin almacenamiento */ }
    return D.emptyEdits();
  }
  function persistEdits() {
    try { localStorage.setItem(EDITS_KEY, JSON.stringify(edits)); } catch (e) { /* sin almacenamiento */ }
  }
  /** Plano vacío o normalizado: bancales fijos y plantaciones por temporada. */
  function normPlan(p) {
    const y = new Date().getFullYear();
    const plan = p && typeof p === "object" ? p : {};
    return {
      width: Number(plan.width) > 0 ? Number(plan.width) : 10,
      height: Number(plan.height) > 0 ? Number(plan.height) : 6,
      defaultRange: Number(plan.defaultRange) > 0 ? Number(plan.defaultRange) : 1,
      beds: Array.isArray(plan.beds) ? plan.beds : [],
      seasons: Array.isArray(plan.seasons) && plan.seasons.length ? plan.seasons : [{ name: String(y), year: y, placements: [] }],
      current: Number.isInteger(plan.current) ? plan.current : 0,
    };
  }
  /** Un ecosistema guardado: antes era una lista de ids; ahora también lleva sitio y plano. */
  const ecoPlants = v => Array.isArray(v) ? v : (v && v.plants) || [];

  function loadStore() {
    try { return JSON.parse(localStorage.getItem(STORE_KEY)) || {}; } catch (e) { return {}; }
  }
  function persist() {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify({
        lang: state.lang, minConf: state.minConf, current: state.members, saved: state.saved, ecoName: state.ecoName,
        view: state.view, site: state.site, plan: state.plan, fitOnly: state.fitOnly }));
    } catch (e) { /* almacenamiento no disponible: la app sigue funcionando */ }
  }
  /**
   * Cambia la URL sin recargar. Puede fallar (SecurityError) si la página va
   * dentro de un iframe srcdoc o en un sandbox: entonces no hace nada.
   */
  function replaceUrl(url) {
    try {
      if (window.history && history.replaceState) { history.replaceState(null, "", url); return true; }
    } catch (e) { /* about:srcdoc, sandbox u origen opaco: la URL no se puede cambiar */ }
    return false;
  }
  function readHash() {
    let hash = "";
    try { hash = location.hash || ""; } catch (e) { /* sin location */ }
    const m = hash.match(/p=([\d,]+)/);
    if (!m) return null;
    const ids = m[1].split(",").map(Number).filter(id => model.plants.has(id));
    return ids.length ? [...new Set(ids)] : null;
  }

  // ---------------------------------------------------------------- utilidades DOM
  const $ = sel => document.querySelector(sel);
  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === "class") node.className = v;
      else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v === true ? "" : v);
    }
    for (const c of children.flat()) if (c != null && c !== false) node.append(c);
    return node;
  }
  /** Miniatura; las plantas creadas en la web no tienen imagen y muestran su inicial. */
  const PLACEHOLDER = "data:image/svg+xml," + encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#9bb58a"/><path d="M32 50V26M32 34c-8 0-12-6-12-12 8 0 12 5 12 12zm0-4c0-8 5-13 13-13 0 8-5 13-13 13z" stroke="#fff" stroke-width="3" fill="none"/></svg>');
  // En el HTML único (tools/build_single_html.py) las miniaturas van incrustadas en window.CPLANT_IMG.
  const imgSrc = id => (id >= D.NEW_ID_BASE ? PLACEHOLDER
    : (window.CPLANT_IMG && window.CPLANT_IMG[id]) || `img/${id}.webp`);
  const img = (id, cls) => el("img", { src: imgSrc(id), alt: "", class: cls, loading: "lazy", decoding: "async",
    onerror: ev => { ev.target.src = PLACEHOLDER; } });

  let statusTimer;
  function flash(msg) {
    const s = $("#status");
    s.textContent = msg;
    clearTimeout(statusTimer);
    statusTimer = setTimeout(() => { s.textContent = ""; }, 3500);
  }

  // ---------------------------------------------------------------- acciones
  function setMembers(ids, opts = {}) {
    state.members = [...new Set(ids)].filter(id => model.plants.has(id));
    if (!opts.keepName) state.ecoName = "";
    if (location.hash) replaceUrl(location.pathname + location.search);
    persist();
    renderAll();
  }
  function toggleMember(id) {
    setMembers(isMember(id) ? state.members.filter(x => x !== id) : [...state.members, id], { keepName: true });
  }
  function select(id) {
    state.selected = id;
    state.editing = null;
    state.tab = "plant";
    renderSide();
    renderCatalog();
    graph.highlight(id);
  }

  // ---------------------------------------------------------------- catálogo
  function renderGroups() {
    const box = $("#groups");
    box.replaceChildren();
    const groups = [...new Set([...model.plants.values()].map(p => p.group))]
      .sort((a, b) => (a === "") - (b === "") || groupLabel(a).localeCompare(groupLabel(b), state.lang));
    const chip = (g, label) => el("button", {
      type: "button", class: "chip", "aria-pressed": String(state.group === g),
      onclick: () => { state.group = state.group === g ? null : g; renderGroups(); renderCatalog(); },
    }, label);
    box.append(chip(null, t("all")), ...groups.map(g => chip(g, groupLabel(g))));
  }

  function renderLegend() {
    const box = $("#legend");
    box.replaceChildren();
    if (!state.members.length) return;
    box.append(
      el("span", { class: "dot member" }), t("statusMember"),
      el("span", { class: "dot good" }), t("statusGood"),
      el("span", { class: "dot bad" }), t("statusBad"));
  }

  function renderCatalog() {
    const status = model.catalogStatus(state.members);
    const q = state.query.trim().toLowerCase();
    const items = [...model.plants.values()]
      .filter(p => state.group === null || p.group === state.group)
      .filter(p => !q || [p.es, p.en, p.fr, p.lat].some(s => s && s.toLowerCase().includes(q)))
      .filter(p => !state.fitOnly || D.siteFit(design.traits, p.id, state.site).status !== "bad")
      .sort((a, b) => pName(a).localeCompare(pName(b), state.lang));
    $("#catalog-count").textContent = t("plantsN")(items.length);
    const grid = $("#grid");
    grid.replaceChildren(...items.map(p => {
      const st = status.get(p.id) || "";
      const member = isMember(p.id);
      const fit = D.siteFit(design.traits, p.id, state.site).status;
      return el("li", { class: `card ${st}${state.selected === p.id ? " selected" : ""} fit-${fit}` },
        el("button", { type: "button", class: "card-main", onclick: () => select(p.id),
                       title: p.lat ? `${pName(p)} — ${p.lat}` : pName(p) },
          img(p.id, "card-img"), el("span", { class: "card-name" }, pName(p))),
        el("button", { type: "button", class: "card-add" + (member ? " on" : ""),
                       "aria-label": `${member ? t("remove") : t("add")}: ${pName(p)}`,
                       title: member ? t("remove") : t("add"),
                       onclick: () => toggleMember(p.id) }, member ? "−" : "+"));
    }));
    renderLegend();
  }

  // ---------------------------------------------------------------- panel lateral
  function plantChip(id, extra) {
    return el("li", { class: "rel" },
      el("button", { type: "button", class: "rel-main", onclick: () => select(id) },
        img(id, "rel-img"), el("span", { class: "rel-name" }, name(id)), extra || null),
      el("button", { type: "button", class: "card-add small" + (isMember(id) ? " on" : ""),
                     "aria-label": `${isMember(id) ? t("remove") : t("add")}: ${name(id)}`,
                     onclick: () => toggleMember(id) }, isMember(id) ? "−" : "+"));
  }

  function collapsible(list, limit, render) {
    const ul = el("ul", { class: "rel-list", role: "list" });
    list.slice(0, limit).forEach(x => ul.append(render(x)));
    if (list.length > limit) {
      const more = el("li", {}, el("button", { type: "button", class: "btn ghost small",
        onclick: () => { more.remove(); list.slice(limit).forEach(x => ul.append(render(x))); } },
        t("showMore")(list.length - limit)));
      ul.append(more);
    }
    return ul;
  }

  const names = ids => ids.map(name).join(", ");

  /** Contexto que necesita la interfaz de plagas: se construye en cada render. */
  function pestCtx() {
    return { lang: state.lang, model, el, name, select, provenance, plantChip, collapsible, state, origin,
             openTab: () => { state.tab = "pests"; renderSide(); },
             rerender: () => renderSide() };
  }

  function renderAnalysis(view) {
    if (!state.members.length) { view.append(el("p", { class: "muted" }, t("emptyAnalysis"))); return; }
    const s = model.summary(state.members);
    const rec = model.recommendations(state.members);
    const fitBad = id => D.siteFit(design.traits, id, state.site).status === "bad";
    const good = state.fitOnly ? rec.good.filter(r => !fitBad(r.id)) : rec.good;
    const bad = rec.bad;
    const hiddenUnfit = rec.good.length - good.length;

    const conflicts = s.edges.filter(e => e.kind !== "good");
    view.append(el("h3", {}, t("conflicts"), el("span", { class: "count" }, conflicts.length)));
    view.append(conflicts.length
      ? el("ul", { class: "edge-list", role: "list" }, conflicts.map(edgeItem))
      : el("p", { class: "muted" }, t("noConflicts")));

    view.append(el("h3", {}, t("recommended"), el("span", { class: "count" }, good.length)));
    view.append(good.length ? collapsible(good, 8, r => plantChip(r.id, el("span", { class: "rel-why" },
      `${t("helps")} ${names(r.helps)}`,
      r.harmedBy.length ? el("span", { class: "warn" }, ` · ⚠ ${t("harmedBy")} ${names(r.harmedBy)}`) : null)))
      : el("p", { class: "muted" }, t("noRecommended")));
    if (hiddenUnfit) view.append(el("p", { class: "muted" }, t("hiddenUnfit")(hiddenUnfit)));

    view.append(el("h3", {}, t("threats"), el("span", { class: "count" }, bad.length)));
    view.append(bad.length ? collapsible(bad, 6, r => plantChip(r.id, el("span", { class: "rel-why bad" },
      `${t("harms")} ${names(r.harms)}`)))
      : el("p", { class: "muted" }, t("noThreats")));

    view.append(el("h3", {}, t("relations"), el("span", { class: "count" }, s.edges.length)));
    const sorted = [...s.edges].sort((a, b) => byName(a.from, b.from) || byName(a.to, b.to));
    view.append(collapsible(sorted, 12, edgeItem));
    if (s.isolated.length) {
      view.append(el("p", { class: "muted" }, `${t("isolated")}: ${names(s.isolated)}`));
    }
    if (pestUI) pestUI.renderForEcosystem(view, state.members, pestCtx());
  }

  function edgeItem(e) {
    const texts = [...new Set(e.links.map(l => desc(l.t)))];
    return el("li", { class: `edge ${e.kind}${e.conf === "unverified" ? " unknown" : ""}` },
      el("div", { class: "edge-pair" },
        el("button", { type: "button", class: "link-btn", onclick: () => select(e.from) }, name(e.from)),
        el("span", { class: "arrow", "aria-label": t("affects") }, "→"),
        el("button", { type: "button", class: "link-btn", onclick: () => select(e.to) }, name(e.to))),
      el("div", { class: "edge-desc" }, texts.join(" · "), " ", provenance(e.links)));
  }

  /** Línea «Nombre francés: X · fuente» de la ficha, con el código EPPO si se consultó. */
  function frNameOrigin(p) {
    if (!origin || !p.frSrc) return null;
    const L = origin.L(state.lang);
    const [title, url] = model.sources[p.frSrc] || [L.frSrc[p.frSrc] || p.frSrc, ""];
    const href = p.frSrc === "eppo-gd" && p.frCode ? `https://gd.eppo.int/taxon/${p.frCode}` : url;
    const attrs = origin.srcAttrs(p.frSrc, title, state.lang);
    const label = L.frSrc[p.frSrc] || p.frSrc;
    return el("p", { class: "muted small" }, `${L.frName}: ${p.fr} · `,
      href ? el("a", { ...attrs, href, target: "_blank", rel: "noopener" }, label) : el("span", attrs, label));
  }

  function renderPlant(view) {
    const id = state.selected;
    if (state.editing != null) { ui.renderPlantEditor(view, state.editing); return; }
    if (id == null) { view.append(el("p", { class: "muted" }, t("selectPlant"))); return; }
    const p = model.plants.get(id);
    // Los nombres en los otros idiomas, sin repetir
    const other = [...new Set(LANGS.filter(l => l !== state.lang).map(l => p[l]).filter(n => n && n !== pName(p)))].join(" · ");
    view.append(el("div", { class: "plant-head" },
      img(id, "plant-img"),
      el("div", {},
        el("h3", { class: "plant-name" }, pName(p)),
        el("p", { class: "muted" }, [other, p.lat && el("i", {}, p.lat)].filter(Boolean).flatMap((x, i) => i ? [" · ", x] : [x])),
        el("p", { class: "muted" }, groupLabel(p.group)),
        frNameOrigin(p),
        el("button", { type: "button", class: "btn" + (isMember(id) ? " ghost" : ""), onclick: () => toggleMember(id) },
          isMember(id) ? t("remove") : t("add")))));

    const section = (title, links, pick, sign) => {
      const list = links.filter(l => (sign > 0 ? l.s > 0 : l.s < 0));
      const uniq = new Map();
      for (const l of list) {
        const other = pick(l);
        const prev = uniq.get(other);
        uniq.set(other, prev ? { id: other, texts: [...new Set([...prev.texts, desc(l.t)])], links: [...prev.links, l] }
                             : { id: other, texts: [desc(l.t)], links: [l] });
      }
      const items = [...uniq.values()].sort((a, b) => byName(a.id, b.id));
      view.append(el("h3", {}, title, el("span", { class: "count" }, items.length)));
      view.append(items.length
        ? collapsible(items, 10, it => plantChip(it.id, el("span", { class: "rel-why" + (sign < 0 ? " bad" : "") }, it.texts.join(" · "), " ", provenance(it.links))))
        : el("p", { class: "muted" }, t("none")));
    };
    const recv = model.affectedBy.get(id) || [], emit = model.affects.get(id) || [];
    if (origin && origin.L(state.lang).motifsFr && recv.length + emit.length)
      view.append(el("p", { class: "muted small" }, el("span", { class: "orig-tr" }, origin.L(state.lang).translated), " ",
        origin.L(state.lang).motifsFr));
    section(t("helpedBy"), recv, l => l.b, +1);
    section(t("hurtBy"), recv, l => l.b, -1);
    section(t("helpsTo"), emit, l => l.a, +1);
    section(t("hurtsTo"), emit, l => l.a, -1);
    if (pestUI) pestUI.renderForPlant(view, id, pestCtx());
    ui.plantExtras(view, id);
  }

  function renderSide() {
    for (const tab of SIDE_TABS) {
      const on = state.tab === tab;
      $(`#tab-${tab}`).setAttribute("aria-selected", String(on));
      $(`#view-${tab}`).hidden = !on;
    }
    const view = $(`#view-${state.tab}`);
    view.replaceChildren();
    ({ analysis: renderAnalysis, plant: renderPlant, ...ui.sideViews,
       ...(pestUI ? { pests: v => pestUI.renderTab(v, pestCtx()) } : {}) })[state.tab](view);
  }

  // ---------------------------------------------------------------- resumen y guardado
  function renderScore() {
    const box = $("#score");
    box.replaceChildren();
    if (!state.members.length) return;
    const s = model.summary(state.members);
    const pill = (cls, n, label) => el("span", { class: `pill ${cls}` }, el("b", {}, String(n)), " ", label);
    box.append(
      pill("", state.members.length, t("plantsN")(state.members.length).replace(/^\d+\s/, "")),
      pill("good", s.good, t("scoreGood")), pill("bad", s.bad, t("scoreBad")));
    if (s.mixed) box.append(pill("mixed", s.mixed, t("scoreMixed")));
    if (s.unknown) box.append(pill("unknown", s.unknown, t("scoreUnknown")));
  }

  function renderEcoSelect() {
    const sel = $("#eco-select");
    const mine = Object.keys(state.saved).sort((a, b) => a.localeCompare(b, state.lang));
    sel.replaceChildren(
      el("option", { value: "" }, t("current")),
      mine.length ? el("optgroup", { label: t("mine") }, mine.map(n => el("option", { value: "mine:" + n }, n))) : null,
      el("optgroup", { label: t("examples") }, model.examples.map((e, i) => el("option", { value: "ex:" + i }, e.name))));
    sel.value = state.ecoName && state.saved[state.ecoName] ? "mine:" + state.ecoName : "";
    $("#eco-name").value = state.ecoName;
  }

  function onSelectEco(ev) {
    const v = ev.target.value;
    if (v.startsWith("mine:")) {
      const n = v.slice(5);
      state.ecoName = n;
      const sv = state.saved[n];
      if (!Array.isArray(sv)) {
        if (sv.site) state.site = { ...sv.site };
        if (sv.plan) state.plan = normPlan(JSON.parse(JSON.stringify(sv.plan)));
      }
      setMembers(ecoPlants(sv), { keepName: true });
    } else if (v.startsWith("ex:")) {
      const ex = model.examples[Number(v.slice(3))];
      setMembers(ex.plants);
      $("#eco-name").value = ex.name;
    }
    graph.relayout();
  }

  function onSave() {
    const n = $("#eco-name").value.trim();
    if (!n) { flash(t("needName")); $("#eco-name").focus(); return; }
    state.saved[n] = { plants: [...state.members], site: { ...state.site }, plan: JSON.parse(JSON.stringify(state.plan)) };
    state.ecoName = n;
    persist();
    renderEcoSelect();
    flash(t("saved")(n));
  }

  function onDelete() {
    const n = state.ecoName;
    if (!n || !state.saved[n]) { flash(t("cantDeleteExample")); return; }
    delete state.saved[n];
    state.ecoName = "";
    persist();
    renderEcoSelect();
    flash(t("deleted")(n));
  }

  function onShare() {
    // En un iframe srcdoc (visor de archivos, vista previa) la URL es about:srcdoc y el enlace no sirve.
    if (!/^(https?|file):$/.test(location.protocol)) { flash(t("noShareHere")); return; }
    const url = location.href.split("#")[0] + "#p=" + state.members.join(",");
    const done = () => flash(t("linkCopied"));
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done, () => { replaceUrl(url); flash(url); });
    } else { replaceUrl(url); flash(url); }
  }

  function onExport() {
    const ecos = { ...state.saved };
    if (state.members.length && !state.ecoName) ecos[t("current").replace(/[—\s]+/g, " ").trim()] = state.members;
    const payload = {
      format: "cplant-ecosystems", version: 2,
      // version 2: cada ecosistema puede llevar también su sitio y su plano (los ids del plano son del catálogo)
      ecosystems: Object.fromEntries(Object.entries(ecos).map(([n, v]) =>
        [n, ecoPlants(v).filter(id => model.plants.has(id)).map(id => ({ id, en: model.plants.get(id).en }))])),
      designs: Object.fromEntries(Object.entries(ecos).filter(([, v]) => !Array.isArray(v))
        .map(([n, v]) => [n, { site: v.site, plan: v.plan }])),
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const a = el("a", { href: URL.createObjectURL(blob), download: "cplant-ecosistemas.json" });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  function onImport(ev) {
    const file = ev.target.files[0];
    ev.target.value = "";
    if (!file) return;
    const byEn = new Map([...model.plants.values()].map(p => [p.en.toLowerCase(), p.id]));
    file.text().then(text => {
      const data = JSON.parse(text);
      if (data.format !== "cplant-ecosystems" || typeof data.ecosystems !== "object") throw new Error("format");
      let n = 0;
      for (const [ecoName, items] of Object.entries(data.ecosystems)) {
        if (!Array.isArray(items)) continue;
        // Se resuelve por nombre inglés primero: los ids pueden cambiar entre versiones del catálogo
        const ids = items.map(it => byEn.get(String(it.en || "").toLowerCase()) ?? (model.plants.has(it.id) ? it.id : null))
          .filter(id => id != null);
        const dz = (data.designs || {})[ecoName];
        if (ids.length) {
          const key = String(ecoName).slice(0, 60), plants = [...new Set(ids)];
          state.saved[key] = dz ? { plants, site: dz.site || {}, plan: normPlan(dz.plan) } : plants;
          n++;
        }
      }
      persist();
      renderEcoSelect();
      flash(t("imported")(n));
    }).catch(() => flash(t("importError")));
  }

  // ---------------------------------------------------------------- grafo
  const graph = (function () {
    const svg = $("#graph");
    const NS = "http://www.w3.org/2000/svg";
    const R = 26;
    const pos = new Map();      // id -> {x, y, vx, vy, fixed}
    let W = 600, H = 420, alpha = 0, raf = 0, edges = [], highlighted = null;
    const s = (tag, attrs) => {
      const n = document.createElementNS(NS, tag);
      for (const [k, v] of Object.entries(attrs || {})) n.setAttribute(k, v);
      return n;
    };

    const defs = s("defs");
    for (const k of ["good", "bad", "mixed"]) {
      const m = s("marker", { id: "arrow-" + k, viewBox: "0 0 10 10", refX: "9", refY: "5",
        markerWidth: "7", markerHeight: "7", orient: "auto-start-reverse" });
      m.append(s("path", { d: "M0,0 L10,5 L0,10 z", class: "arrowhead " + k }));
      defs.append(m);
    }
    const gEdges = s("g", { class: "edges" }), gNodes = s("g", { class: "nodes" });
    svg.append(defs, gEdges, gNodes);
    const tip = $("#tooltip");
    let tipPinned = false;

    function resize() {
      const r = svg.getBoundingClientRect();
      W = Math.max(280, r.width); H = Math.max(260, r.height);
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      for (const p of pos.values()) clampPos(p);
      draw();
    }
    new ResizeObserver(resize).observe(svg);

    function clampPos(p) {
      p.x = Math.min(W - R - 34, Math.max(R + 34, p.x));
      p.y = Math.min(H - R - 18, Math.max(R + 4, p.y));
    }

    function placeNew(ids) {
      ids.forEach((id, i) => {
        if (pos.has(id)) return;
        const a = (i / Math.max(1, ids.length)) * Math.PI * 2 + Math.random() * 0.3;
        const rad = Math.min(W, H) * 0.32;
        pos.set(id, { x: W / 2 + Math.cos(a) * rad, y: H / 2 + Math.sin(a) * rad, vx: 0, vy: 0, fixed: false });
      });
    }

    function update() {
      const ids = state.members;
      for (const id of [...pos.keys()]) if (!ids.includes(id)) pos.delete(id);
      placeNew(ids);
      edges = model.ecosystemEdges(ids);
      $("#graph-empty").hidden = ids.length > 0;
      build();
      heat(0.9);
    }

    function relayout() {
      pos.clear();
      placeNew(state.members);
      heat(1);
    }

    function heat(a) {
      alpha = Math.max(alpha, a);
      if (!raf) raf = requestAnimationFrame(tick);
    }

    // Disposición por fuerzas (Fruchterman–Reingold): todas las plantas se repelen,
    // las relacionadas se atraen (más si se benefician, poco si se perjudican) y una
    // gravedad suave las mantiene en el centro. Las plantas arrastradas quedan fijas.
    function tick() {
      raf = 0;
      const ids = state.members, n = ids.length;
      if (!n) return;
      const k = Math.min(Math.sqrt((W * H) / n) * 0.8, 130);
      const minD = R * 3.3;
      const P = ids.map(id => pos.get(id));
      for (const p of P) { p.dx = 0; p.dy = 0; }
      for (let i = 0; i < n; i++) {
        const a = P[i];
        for (let j = i + 1; j < n; j++) {
          const b = P[j];
          let dx = a.x - b.x, dy = a.y - b.y, d = Math.hypot(dx, dy);
          if (d < 0.01) { dx = Math.random() - 0.5; dy = Math.random() - 0.5; d = Math.hypot(dx, dy); }
          let f = (k * k) / d;
          if (d < minD) f += (minD - d) * 4;  // evita solapes
          dx /= d; dy /= d;
          a.dx += dx * f; a.dy += dy * f; b.dx -= dx * f; b.dy -= dy * f;
        }
      }
      for (const e of edges) {
        const a = pos.get(e.from), b = pos.get(e.to);
        const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.01;
        const w = e.kind === "good" ? 1 : e.kind === "mixed" ? 0.6 : 0.25;
        const f = (d * d / k) * w / Math.sqrt(1 + edges.length / n);
        a.dx += dx / d * f; a.dy += dy / d * f; b.dx -= dx / d * f; b.dy -= dy / d * f;
      }
      const temp = Math.max(2, k * 0.6 * alpha);
      for (const p of P) {
        p.dx += (W / 2 - p.x) * 0.7;
        p.dy += (H / 2 - p.y) * 0.7;
        const d = Math.hypot(p.dx, p.dy) || 1;
        if (!p.fixed) {
          const step = Math.min(d, temp);
          p.x += p.dx / d * step; p.y += p.dy / d * step;
        }
        clampPos(p);
      }
      draw();
      alpha *= 0.97;
      if (alpha > 0.01) raf = requestAnimationFrame(tick);
    }

    let nodeEls = new Map(), edgeEls = [];
    function build() {
      hideTip();   // el enlace descrito puede haber desaparecido
      gEdges.replaceChildren(); gNodes.replaceChildren();
      nodeEls = new Map(); edgeEls = [];
      const pairs = new Set(edges.map(e => e.from + ">" + e.to));
      for (const e of edges) {
        const path = s("path", { class: `gedge ${e.kind}${e.conf === "unverified" ? " unknown" : ""}`,
          "marker-end": `url(#arrow-${e.kind})`, "stroke-width": String(1.2 + e.strength * 0.8) });
        const hit = s("path", { class: "edge-hit" });
        // Con ratón, pasar por encima enseña la descripción y salir la quita. Un clic o un toque
        // la deja fija (en táctil no hay «salir»), con una X; se cierra también al tocar en vacío o con Escape.
        const hover = ev => { if (ev.pointerType === "mouse" && !tipPinned) showTip(ev, e, false); };
        hit.addEventListener("pointerenter", hover);
        hit.addEventListener("pointermove", hover);
        hit.addEventListener("pointerleave", ev => { if (ev.pointerType === "mouse" && !tipPinned) hideTip(); });
        hit.addEventListener("click", ev => showTip(ev, e, true));
        gEdges.append(path, hit);
        edgeEls.push({ e, path, hit, curved: pairs.has(e.to + ">" + e.from) });
      }
      for (const id of state.members) {
        const g = s("g", { class: "node", tabindex: "0", role: "button", "aria-label": name(id) });
        g.append(s("circle", { r: R + 3, class: "node-bg" }));
        const im = s("image", { href: imgSrc(id), x: -R, y: -R, width: R * 2, height: R * 2 });
        g.append(im);
        const label = s("text", { y: R + 15, class: "node-label" });
        label.textContent = name(id);
        g.append(label);
        attachDrag(g, id);
        g.addEventListener("keydown", ev => {
          if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); select(id); }
          if (ev.key === "Delete" || ev.key === "Backspace") { ev.preventDefault(); toggleMember(id); }
        });
        gNodes.append(g);
        nodeEls.set(id, g);
      }
      highlight(highlighted);
      draw();
    }

    function draw() {
      for (const [id, g] of nodeEls) {
        const p = pos.get(id);
        if (p) g.setAttribute("transform", `translate(${p.x.toFixed(1)},${p.y.toFixed(1)})`);
      }
      for (const { e, path, hit, curved } of edgeEls) {
        const a = pos.get(e.from), b = pos.get(e.to);
        if (!a || !b) continue;
        const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1;
        const ux = dx / d, uy = dy / d, gap = R + 5;
        const x1 = a.x + ux * gap, y1 = a.y + uy * gap, x2 = b.x - ux * gap, y2 = b.y - uy * gap;
        let dAttr;
        if (curved) {   // relación en ambos sentidos: dos curvas en lugar de líneas superpuestas
          const mx = (x1 + x2) / 2 - uy * 22, my = (y1 + y2) / 2 + ux * 22;
          dAttr = `M${x1.toFixed(1)},${y1.toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}`;
        } else {
          dAttr = `M${x1.toFixed(1)},${y1.toFixed(1)} L${x2.toFixed(1)},${y2.toFixed(1)}`;
        }
        path.setAttribute("d", dAttr);
        hit.setAttribute("d", dAttr);
      }
    }

    function showTip(ev, e, pin) {
      const texts = [...new Set(e.links.map(l => desc(l.t)))];
      const srcs = [...new Set(e.links.map(l => l.src))].filter(k => k !== "cplant")
        .map(k => (model.sources[k] || [k])[0]);
      tip.replaceChildren(el("b", {}, `${name(e.from)} → ${name(e.to)}`), el("br"), texts.join(" · "),
        el("br"), el("i", {}, t("conf")[e.conf] + (srcs.length ? " · " + srcs.join("; ") : "")));
      tipPinned = !!pin;
      tip.classList.toggle("pinned", tipPinned);
      if (tipPinned) {
        tip.prepend(el("button", { type: "button", class: "tip-close", "aria-label": t("closeTip"),
          title: t("closeTip"), onclick: hideTip }, "×"));
      }
      tip.hidden = false;
      const box = svg.parentElement.getBoundingClientRect();
      const x = Math.min(box.width - 230, Math.max(4, ev.clientX - box.left + 12));
      tip.style.left = x + "px";
      tip.style.top = (ev.clientY - box.top + 12) + "px";
    }

    function hideTip() {
      tipPinned = false;
      tip.classList.remove("pinned");
      tip.hidden = true;
    }

    // Cerrar la descripción fija al tocar o clicar fuera de ella y de los enlaces (vacío del grafo,
    // un nodo o el resto de la página) y con Escape.
    document.addEventListener("pointerdown", ev => {
      if (tip.hidden || tip.contains(ev.target) || ev.target.closest?.(".edge-hit")) return;
      hideTip();
    });
    document.addEventListener("keydown", ev => {
      if (ev.key !== "Escape") return;
      if (!tip.hidden) hideTip();
      else if (highlighted != null) highlight(null);
    });
    // Tocar en vacío dentro del grafo quita también el resaltado de la planta seleccionada
    // (el panel lateral sigue mostrando su ficha).
    svg.addEventListener("pointerdown", ev => { if (ev.target === svg && highlighted != null) highlight(null); });

    function attachDrag(g, id) {
      let start = null, moved = false;
      g.addEventListener("pointerdown", ev => {
        ev.preventDefault();
        g.setPointerCapture(ev.pointerId);
        start = { x: ev.clientX, y: ev.clientY };
        moved = false;
        pos.get(id).fixed = true;
      });
      g.addEventListener("pointermove", ev => {
        if (!start) return;
        if (Math.hypot(ev.clientX - start.x, ev.clientY - start.y) > 4) moved = true;
        if (!moved) return;
        const r = svg.getBoundingClientRect();
        const p = pos.get(id);
        p.x = (ev.clientX - r.left) * (W / r.width);
        p.y = (ev.clientY - r.top) * (H / r.height);
        clampPos(p);
        draw();
        heat(0.3);
      });
      const end = () => {
        if (!start) return;
        start = null;
        if (!moved) { pos.get(id).fixed = false; select(id); }
        // si se ha arrastrado, la planta se queda donde la deja el usuario
      };
      g.addEventListener("pointerup", end);
      g.addEventListener("pointercancel", end);
      g.addEventListener("dblclick", () => { pos.get(id).fixed = false; heat(0.5); });
    }

    function highlight(id) {
      highlighted = id;
      for (const [nid, g] of nodeEls) g.classList.toggle("selected", nid === id);
      for (const { e, path } of edgeEls) {
        path.classList.toggle("dim", id != null && isMember(id) && e.from !== id && e.to !== id);
      }
    }

    /** Posiciones actuales del grafo, para volcarlas al plano. */
    function positions() {
      return state.members.filter(id => pos.has(id)).map(id => ({ plant: id, x: pos.get(id).x, y: pos.get(id).y }));
    }

    return { update, relayout, highlight, positions };
  })();

  // ---------------------------------------------------------------- render general
  function applyI18n() {
    document.documentElement.lang = state.lang;
    document.querySelectorAll("[data-i18n]").forEach(n => { n.textContent = t(n.dataset.i18n); });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(n => { n.placeholder = t(n.dataset.i18nPlaceholder); });
    document.querySelectorAll("[data-i18n-aria]").forEach(n => { n.setAttribute("aria-label", t(n.dataset.i18nAria)); });
    $("#lang-select").value = state.lang;
  }

  function renderConfFilter() {
    const sel = $("#min-conf");
    sel.replaceChildren(...model.CONFIDENCE.map(c => el("option", { value: c }, t("confFilter")[c])));
    sel.value = state.minConf;
  }

  function renderAll() {
    renderCatalog();
    renderScore();
    renderEcoSelect();
    renderSide();
    renderViews();
  }

  // ---------------------------------------------------------------- vistas centrales: grafo, plano, calendario
  function renderViews() {
    for (const v of ["graph", "plan", "cal"]) {
      $(`#vtab-${v}`).setAttribute("aria-selected", String(state.view === v));
      $(`#view-${v}`).hidden = state.view !== v;
    }
    $("#relayout").hidden = state.view !== "graph";
    if (state.view === "graph") graph.update();
    else if (state.view === "plan") ui.renderPlan($("#view-plan"));
    else ui.renderCalendar($("#view-cal"));
  }

  /** Lo que necesita design-ui.js. */
  const app = {
    get model() { return model; }, get design() { return design; }, get edits() { return edits; },
    T, LANGS, state, t, name, pName, typeText, el, img, imgSrc, flash, select, toggleMember, isMember, byName, groupLabel, GROUPS, desc, provenance, origin,
    persist, renderAll, renderSide, renderCatalog, normPlan, PLACEHOLDER,
    graphPositions: () => graph.positions(),
    /** Aplica un cambio a las ediciones, rehace el modelo y repinta. */
    commitEdits(fn) {
      fn(edits);
      persistEdits();
      rebuild();
      model.setMinConfidence(state.minConf);
      state.members = state.members.filter(id => model.plants.has(id));
      if (state.selected != null && !model.plants.has(state.selected)) state.selected = null;
      persist();
      renderGroups();
      renderAll();
    },
    replaceEdits(e) { edits = e; app.commitEdits(() => {}); },
  };
  const ui = CPlantDesignUI.init(app);

  // ---------------------------------------------------------------- eventos
  $("#lang-select").addEventListener("change", ev => {
    state.lang = LANGS.includes(ev.target.value) ? ev.target.value : "es";
    persist();
    applyI18n(); renderGroups(); renderConfFilter(); renderAll();
  });
  $("#min-conf").addEventListener("change", ev => {
    state.minConf = ev.target.value;
    model.setMinConfidence(state.minConf);
    persist(); renderAll();
  });
  $("#search").addEventListener("input", ev => { state.query = ev.target.value; renderCatalog(); });
  $("#relayout").addEventListener("click", () => graph.relayout());
  for (const v of ["graph", "plan", "cal"]) {
    $(`#vtab-${v}`).addEventListener("click", () => { state.view = v; persist(); renderViews(); });
  }
  $("#fit-only").checked = state.fitOnly;
  $("#fit-only").addEventListener("change", ev => { state.fitOnly = ev.target.checked; persist(); renderCatalog(); renderSide(); });
  $("#new-plant").addEventListener("click", () => ui.newPlant());
  $("#clear").addEventListener("click", () => { setMembers([]); $("#eco-name").value = ""; });
  $("#eco-select").addEventListener("change", onSelectEco);
  $("#save").addEventListener("click", onSave);
  $("#eco-name").addEventListener("keydown", ev => { if (ev.key === "Enter") onSave(); });
  $("#delete").addEventListener("click", onDelete);
  $("#share").addEventListener("click", onShare);
  $("#export").addEventListener("click", onExport);
  $("#import").addEventListener("change", onImport);
  if (!pestUI) $("#tab-pests").hidden = true;
  for (const tab of SIDE_TABS) {
    $(`#tab-${tab}`).addEventListener("click", () => { state.tab = tab; renderSide(); });
  }
  window.addEventListener("hashchange", () => { const ids = readHash(); if (ids) setMembers(ids); });

  model.setMinConfidence(state.minConf);
  applyI18n();
  (function disclaimer() {
    const KEY = "cplant.disclaimer.v1", box = $("#disclaimer");
    let seen = false;
    try { seen = localStorage.getItem(KEY) === "1"; } catch (e) { /* sin almacenamiento */ }
    box.hidden = seen;
    $("#disclaimer-ok").addEventListener("click", () => {
      box.hidden = true;
      try { localStorage.setItem(KEY, "1"); } catch (e) { /* sin almacenamiento */ }
    });
  })();
  renderGroups();
  renderConfFilter();
  renderAll();
})();
