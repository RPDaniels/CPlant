/* CPlant — inventario de plagas y enfermedades.
 *
 * Datos: window.CPLANT_PESTS (web/data/pests.js, generado desde data/plagas.json).
 * Cada ficha lleva hospedantes (ids de planta), prevención y tratamiento con fuente
 * y método (ecológico o convencional), y los tipos de relación de la BD que la
 * nombran, con su papel:
 *   repels     la planta que afecta la repele o la confunde
 *   trap       cultivo trampa: la atrae hacia sí
 *   enemies    atrae o alberga a sus enemigos naturales
 *   suppresses la suprime de otro modo (raíces, abono verde, purín)
 *   favours    la favorece o la comparte (relación perjudicial)
 *
 * La lógica (createPestIndex) no toca el DOM y se prueba con Node.
 * El modelo de relaciones se pide en cada llamada porque la app puede rehacerlo.
 */
(function (root) {
  "use strict";

  const ROLES = ["repels", "trap", "enemies", "suppresses", "favours"];

  function createPestIndex(data) {
    const pests = (data && data.pests) || [];
    const sources = (data && data.sources) || {};
    const byId = new Map(pests.map(p => [p.id, p]));
    const byHost = new Map();
    for (const p of pests) {
      for (const h of p.hosts) {
        if (!byHost.has(h)) byHost.set(h, []);
        byHost.get(h).push(p);
      }
    }

    /** Plagas y enfermedades que afectan a una planta. */
    const forPlant = id => byHost.get(id) || [];

    /**
     * Relaciones de la BD que mencionan la plaga, según el filtro de confianza
     * actual del modelo: [{ role, from, to, link }]. "from" es la planta que
     * actúa (repele, atrae enemigos…) y "to" la que se protege o perjudica.
     */
    function relations(pest, model) {
      const roleOf = new Map(pest.links.map(([t, r]) => [t, r]));
      const out = [];
      for (const l of model.links) {
        const role = roleOf.get(l.t);
        if (role) out.push({ role, from: l.b, to: l.a, link: l });
      }
      return out;
    }

    /** Plantas que ayudan contra la plaga, agrupadas por planta: Map(id -> {roles, on, links}). */
    function helpers(pest, model, onlyFor) {
      const out = new Map();
      for (const r of relations(pest, model)) {
        if (r.role === "favours") continue;
        if (onlyFor && !onlyFor.has(r.to)) continue;
        const h = out.get(r.from) || { id: r.from, roles: new Set(), on: new Set(), links: [] };
        h.roles.add(r.role); h.on.add(r.to); h.links.push(r.link);
        out.set(r.from, h);
      }
      return out;
    }

    /**
     * Plagas que amenazan a un ecosistema: las que tienen algún hospedante entre
     * los miembros. Para cada una, qué miembros afecta, qué miembros ya la
     * combaten y qué plantas del catálogo, fuera del ecosistema, ayudarían.
     */
    function forEcosystem(memberIds, model) {
      const members = new Set(memberIds);
      const res = [];
      for (const p of pests) {
        const hit = p.hosts.filter(h => members.has(h));
        if (!hit.length) continue;
        const hitSet = new Set(hit);
        const help = helpers(p, model, hitSet);
        const present = [...help.values()].filter(h => members.has(h.id));
        const candidates = [...help.values()].filter(h => !members.has(h.id) && model.plants.has(h.id));
        const favouredBy = relations(p, model)
          .filter(r => r.role === "favours" && members.has(r.from) && hitSet.has(r.to));
        res.push({ pest: p, hosts: hit, present, candidates, favouredBy });
      }
      // primero las que afectan a más miembros y aún no tienen ninguna planta que las combata
      res.sort((a, b) => (b.hosts.length - a.hosts.length) || (a.present.length - b.present.length)
        || a.pest.id.localeCompare(b.pest.id));
      return res;
    }

    function search(query, lang) {
      const q = (query || "").trim().toLowerCase();
      if (!q) return pests;
      return pests.filter(p => [p.name.es, p.name.en, p.name.fr, p.latin].some(s => s && s.toLowerCase().includes(q)));
    }

    return { pests, sources, byId, forPlant, relations, helpers, forEcosystem, search, ROLES };
  }

  // ---------------------------------------------------------------- interfaz
  const T = {
    es: {
      pests: "Plagas", search: "Buscar plaga o enfermedad…", all: "Todas", pest: "Plagas", disease: "Enfermedades",
      count: n => `${n} fichas`, back: "← Inventario",
      hosts: "Afecta a", symptoms: "Síntomas", enemies: "Enemigos naturales",
      prevention: "Prevención", treatment: "Tratamiento", notes: "Notas",
      eco: "ecológico", conv: "convencional",
      method: { cultural: "cultural", physical: "físico", biological: "biológico", chemical: "producto" },
      noData: "Sin datos con fuente.",
      inDb: "Plantas compañeras (según las relaciones)", noRel: "Ninguna relación del catálogo la menciona.",
      role: { repels: "la repele", trap: "cultivo trampa", enemies: "atrae a sus enemigos", suppresses: "la suprime", favours: "la favorece" },
      protects: "protege a", favoursOn: "en",
      plantPests: "Plagas y enfermedades", plantNone: "No hay fichas para esta planta.",
      ecoPests: "Plagas y enfermedades del ecosistema", ecoNone: "Ninguna ficha del inventario afecta a estas plantas.",
      covered: "ya la combate", helpWith: "ayudarían", favoured: "la favorece",
      sources: "Fuentes",
    },
    en: {
      pests: "Pests", search: "Search pest or disease…", all: "All", pest: "Pests", disease: "Diseases",
      count: n => `${n} entries`, back: "← Inventory",
      hosts: "Affects", symptoms: "Symptoms", enemies: "Natural enemies",
      prevention: "Prevention", treatment: "Treatment", notes: "Notes",
      eco: "organic", conv: "conventional",
      method: { cultural: "cultural", physical: "physical", biological: "biological", chemical: "product" },
      noData: "No sourced data.",
      inDb: "Companion plants (from the relations)", noRel: "No catalog relation mentions it.",
      role: { repels: "repels it", trap: "trap crop", enemies: "attracts its enemies", suppresses: "suppresses it", favours: "favours it" },
      protects: "protects", favoursOn: "on",
      plantPests: "Pests and diseases", plantNone: "No entries for this plant.",
      ecoPests: "Ecosystem pests and diseases", ecoNone: "No inventory entry affects these plants.",
      covered: "already fought by", helpWith: "would help", favoured: "favoured by",
      sources: "Sources",
    },
    fr: {
      pests: "Ravageurs", search: "Chercher un ravageur ou une maladie…", all: "Tous", pest: "Ravageurs", disease: "Maladies",
      count: n => `${n} fiches`, back: "← Inventaire",
      hosts: "Touche", symptoms: "Symptômes", enemies: "Ennemis naturels",
      prevention: "Prévention", treatment: "Traitement", notes: "Notes",
      eco: "biologique", conv: "conventionnel",
      method: { cultural: "cultural", physical: "physique", biological: "biologique", chemical: "produit" },
      noData: "Aucune donnée sourcée.",
      inDb: "Plantes compagnes (d'après les relations)", noRel: "Aucune relation du catalogue ne le mentionne.",
      role: { repels: "le repousse", trap: "plante piège", enemies: "attire ses ennemis", suppresses: "le réprime", favours: "le favorise" },
      protects: "protège", favoursOn: "sur",
      plantPests: "Ravageurs et maladies", plantNone: "Aucune fiche pour cette plante.",
      ecoPests: "Ravageurs et maladies de l'écosystème", ecoNone: "Aucune fiche de l'inventaire ne touche ces plantes.",
      covered: "déjà combattu par", helpWith: "aideraient", favoured: "favorisé par",
      sources: "Sources",
    },
  };

  /**
   * ctx: { lang, model, el, name, select, provenance, plantChip, collapsible, state, rerender }
   * state: objeto donde guardar la vista de la pestaña ({ pestId, pestQuery, pestKind }).
   */
  function createUI(index) {
    const tr = ctx => T[ctx.lang];
    const txt = (o, ctx) => (o && (o[ctx.lang] || o.es || o.en)) || "";

    function srcLinks(keys, ctx, notText) {
      const { el } = ctx;
      const links = (keys || []).map(k => {
        const s = index.sources[k] || { title: k, url: "" };
        const attrs = ctx.origin ? ctx.origin.srcAttrs(k, s.title, ctx.lang) : { class: "src", title: s.title };
        return s.url ? el("a", { ...attrs, href: s.url, target: "_blank", rel: "noopener" }, k)
                     : el("span", attrs, k);
      });
      // Si el texto no está en el idioma de ninguna de sus fuentes, es una traducción de Claude
      const tr = ctx.origin && !notText ? ctx.origin.translatedBadge(el, keys, ctx.lang) : null;
      return el("span", { class: "prov" }, links, tr);
    }

    function pestButton(p, ctx, extra) {
      const { el, state } = ctx;
      return el("button", { type: "button", class: `pest-chip ${p.kind}`,
        onclick: () => { state.pestId = p.id; ctx.openTab(); } },
        el("span", { class: "pest-name" }, txt(p.name, ctx)),
        p.latin ? el("i", { class: "muted" }, ` ${p.latin}`) : null, extra || null);
    }

    function methodList(items, ctx) {
      const { el } = ctx, L = tr(ctx);
      if (!items || !items.length) return el("p", { class: "muted" }, L.noData);
      // primero lo ecológico, después lo convencional
      const sorted = [...items].sort((a, b) => (b.eco - a.eco));
      return el("ul", { class: "method-list", role: "list" }, sorted.map(m =>
        el("li", { class: `method ${m.eco ? "eco" : "conv"}` },
          el("span", { class: `badge ${m.eco ? "eco" : "conv"}` }, m.eco ? L.eco : L.conv),
          el("span", { class: "badge ghost" }, L.method[m.method] || m.method), " ",
          txt(m, ctx), " ", srcLinks(m.src, ctx))));
    }

    function renderDetail(view, p, ctx) {
      const { el, name, model } = ctx, L = tr(ctx);
      view.append(el("button", { type: "button", class: "btn ghost small",
        onclick: () => { ctx.state.pestId = null; ctx.rerender(); } }, L.back));
      view.append(el("h3", { class: "plant-name" }, txt(p.name, ctx)));
      view.append(el("p", { class: "muted" }, p.latin ? el("i", {}, p.latin) : null,
        p.latin ? " · " : null, L[p.kind]));
      if (ctx.origin) {
        view.append(ctx.origin.legend(el, ctx.lang));
        view.append(el("p", { class: "muted small" }, ctx.origin.L(ctx.lang).summary));
      }
      if (p.symptoms) view.append(el("p", {}, txt(p.symptoms, ctx), " ", srcLinks(p.symptoms.src, ctx)));

      const hosts = p.hosts.filter(id => model.plants.has(id)).sort((a, b) => name(a).localeCompare(name(b), ctx.lang));
      view.append(el("h3", {}, L.hosts, el("span", { class: "count" }, hosts.length)));
      view.append(hosts.length ? el("p", {}, hosts.map((id, i) => [i ? ", " : "",
        el("button", { type: "button", class: "link-btn", onclick: () => ctx.select(id) }, name(id))]).flat(),
        " ", srcLinks(p.hosts_src, ctx, true)) : el("p", { class: "muted" }, L.noData));

      view.append(el("h3", {}, L.prevention));
      view.append(methodList(p.prevention, ctx));
      view.append(el("h3", {}, L.treatment));
      view.append(methodList(p.treatment, ctx));
      if (p.enemies) {
        view.append(el("h3", {}, L.enemies));
        view.append(el("p", {}, txt(p.enemies, ctx), " ", srcLinks(p.enemies.src, ctx)));
      }

      const rels = index.relations(p, model);
      view.append(el("h3", {}, L.inDb, el("span", { class: "count" }, rels.length)));
      if (!rels.length) view.append(el("p", { class: "muted" }, L.noRel));
      else {
        const groups = new Map();
        for (const r of rels) {
          const key = r.from + ":" + r.role;
          const g = groups.get(key) || { id: r.from, role: r.role, to: new Set(), links: [] };
          g.to.add(r.to); g.links.push(r.link);
          groups.set(key, g);
        }
        const list = [...groups.values()].sort((a, b) => (a.role === "favours") - (b.role === "favours")
          || name(a.id).localeCompare(name(b.id), ctx.lang));
        view.append(ctx.collapsible(list, 10, g => ctx.plantChip(g.id, el("span", { class: "rel-why" + (g.role === "favours" ? " bad" : "") },
          `${L.role[g.role]}${g.role === "favours" ? " " + L.favoursOn : " · " + L.protects} ${[...g.to].map(name).join(", ")} `,
          ctx.provenance(g.links)))));
      }
      if (p.notes) {
        view.append(el("h3", {}, L.notes));
        view.append(el("p", { class: "muted" }, txt(p.notes, ctx), " ", srcLinks(p.notes.src, ctx)));
      }
    }

    /** Pestaña «Plagas»: inventario con búsqueda o ficha de una plaga. */
    function renderTab(view, ctx) {
      const { el, state } = ctx, L = tr(ctx);
      const current = state.pestId && index.byId.get(state.pestId);
      if (current) { renderDetail(view, current, ctx); return; }
      const input = el("input", { class: "input", type: "search", placeholder: L.search, value: state.pestQuery || "",
        "aria-label": L.search });
      const chips = el("div", { class: "chips", role: "group" });
      const list = el("div", { class: "pest-list" });
      const draw = () => {
        const items = index.search(state.pestQuery, ctx.lang)
          .filter(p => !state.pestKind || p.kind === state.pestKind)
          .sort((a, b) => txt(a.name, ctx).localeCompare(txt(b.name, ctx), ctx.lang));
        chips.replaceChildren(...[[null, L.all], ["pest", L.pest], ["disease", L.disease]].map(([k, label]) =>
          el("button", { type: "button", class: "chip", "aria-pressed": String((state.pestKind || null) === k),
            onclick: () => { state.pestKind = k; draw(); } }, label)));
        list.replaceChildren(el("p", { class: "muted" }, L.count(items.length)),
          ...items.map(p => pestButton(p, ctx, el("span", { class: "muted" }, ` · ${p.hosts.length}`))));
      };
      input.addEventListener("input", () => { state.pestQuery = input.value; draw(); });
      view.append(input, chips, list);
      draw();
    }

    /** Sección para la ficha de una planta. */
    function renderForPlant(view, id, ctx) {
      const { el } = ctx, L = tr(ctx);
      const list = index.forPlant(id);
      view.append(el("h3", {}, L.plantPests, el("span", { class: "count" }, list.length)));
      view.append(list.length ? el("div", { class: "pest-list" }, list.map(p => pestButton(p, ctx)))
                              : el("p", { class: "muted" }, L.plantNone));
    }

    /** Sección para el análisis del ecosistema. */
    function renderForEcosystem(view, members, ctx) {
      const { el, name } = ctx, L = tr(ctx);
      const res = index.forEcosystem(members, ctx.model);
      view.append(el("h3", {}, L.ecoPests, el("span", { class: "count" }, res.length)));
      if (!res.length) { view.append(el("p", { class: "muted" }, L.ecoNone)); return; }
      const names = ids => ids.map(name).join(", ");
      view.append(ctx.collapsible(res, 6, r => el("div", { class: "pest-eco" },
        pestButton(r.pest, ctx, el("span", { class: "muted" }, ` → ${names(r.hosts)}`)),
        r.present.length ? el("div", { class: "rel-why" }, `✓ ${L.covered}: ${names(r.present.map(h => h.id))}`) : null,
        r.favouredBy.length ? el("div", { class: "rel-why bad" }, `⚠ ${L.favoured}: ${names([...new Set(r.favouredBy.map(f => f.from))])}`) : null,
        r.candidates.length ? el("div", { class: "rel-why" }, `${L.helpWith}: `,
          r.candidates.slice(0, 6).map((h, i) => [i ? ", " : "",
            el("button", { type: "button", class: "link-btn", onclick: () => ctx.select(h.id) }, name(h.id))]).flat(),
          r.candidates.length > 6 ? ` +${r.candidates.length - 6}` : "") : null)));
    }

    return { renderTab, renderForPlant, renderForEcosystem, T };
  }

  const exported = { createPestIndex, createUI, ROLES };
  if (typeof module !== "undefined" && module.exports) module.exports = exported;
  else root.CPlantPests = exported;
})(typeof window !== "undefined" ? window : globalThis);
