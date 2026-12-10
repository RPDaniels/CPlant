/* CPlant — lógica de diseño sin interfaz: ediciones del catálogo, contexto del sitio,
 * calendario, plano y rotaciones. Se prueba con Node (tests/design.test.js).
 *
 * Datos de entrada:
 *   data  = window.CPLANT_DATA   (plantas y relaciones, ver core.js)
 *   dsg   = window.CPLANT_DESIGN (rasgos con fuente, contexto de relaciones, reglas de rotación)
 *   edits = cambios del usuario (se guardan aparte y se exportan/importan en JSON)
 */
(function (root) {
  "use strict";

  const NEW_ID_BASE = 100000;   // ids de plantas creadas en la web
  const DAY = 86400000;

  // ---------------------------------------------------------------- ediciones
  /** Ediciones vacías. Formato estable (se exporta). */
  function emptyEdits() {
    return { format: "cplant-edits", version: 1, plants: {}, links: {}, types: {}, traits: {}, context: {}, sources: {}, calendars: {} };
  }

  const linkKey = (a, b, t) => `${a}:${b}:${t}`;

  /**
   * Aplica las ediciones a los datos base y devuelve datos nuevos (no modifica los originales).
   *  edits.plants[id]  = {en, es, lat, group} | null (borrada)
   *  edits.links[a:b:t] = [a, b, fuerza, tipo, confianza, fuente] | null (borrada)
   *  edits.types[id]   = [en, es, clase]
   *  edits.traits[id][campo] = [valor, fuente, nota] | null (quitar el dato)
   *  edits.context[a:b] = {range, near, nearSign, timing, note, src} | null
   *  edits.sources[k]  = [título, url]
   *  edits.calendars[id] = {windows: [{kind, halves}], src, note} | null: calendario por meses puesto a mano
   *                        (región "manual", que va antes que las fuentes); null quita el que hubiera
   */
  function applyEdits(data, dsg, edits) {
    const e = edits || emptyEdits();
    const plants = new Map(data.plants.map(p => [p.id, { ...p }]));
    for (const [k, v] of Object.entries(e.plants || {})) {
      const id = Number(k);
      if (v === null) plants.delete(id);
      else {
        // El francés se conserva del catálogo si la edición no lo trae (ediciones anteriores a la versión francesa)
        const fr = v.fr || (plants.get(id) || {}).fr || v.en || v.es || "";
        plants.set(id, { id, en: v.en || "", es: v.es || v.en || "", fr, lat: v.lat || "", group: v.group || "", custom: id >= NEW_ID_BASE || undefined });
      }
    }
    const types = { ...data.types, ...(e.types || {}) };
    const links = new Map(data.links.map(l => [linkKey(l[0], l[1], l[3]), l]));
    for (const [k, v] of Object.entries(e.links || {})) {
      if (v === null) links.delete(k); else links.set(k, v);
    }
    const outLinks = [...links.values()].filter(l => plants.has(l[0]) && plants.has(l[1]) && types[l[3]]);

    const traits = {};
    for (const [id, tr] of Object.entries((dsg && dsg.traits) || {})) traits[id] = { ...tr };
    for (const [id, tr] of Object.entries(e.traits || {})) {
      const cur = traits[id] = { ...(traits[id] || {}) };
      for (const [f, v] of Object.entries(tr)) { if (v === null) delete cur[f]; else cur[f] = v; }
    }
    for (const id of Object.keys(traits)) if (!plants.has(Number(id))) delete traits[id];

    const calendars = {};
    for (const [id, ws] of Object.entries((dsg && dsg.calendars) || {})) calendars[id] = ws;
    for (const [id, c] of Object.entries(e.calendars || {})) {
      const rows = (calendars[id] || []).filter(w => w.region !== MANUAL);
      if (c) for (const w of c.windows || []) {
        if (w.halves && w.halves.length) rows.push({ region: MANUAL, kind: w.kind, halves: [...w.halves], src: c.src || MANUAL_SRC, note: c.note || "" });
      }
      if (rows.length) calendars[id] = rows; else delete calendars[id];
    }
    for (const id of Object.keys(calendars)) if (!plants.has(Number(id))) delete calendars[id];

    const pairContext = {};
    for (const [k, v] of Object.entries(e.context || {})) if (v) pairContext[k] = v;

    return {
      data: {
        ...data,
        plants: [...plants.values()],
        links: outLinks,
        types,
        sources: { ...(data.sources || {}), ...((dsg && dsg.sources) || {}), ...(e.sources || {}) },
        examples: (data.examples || []).map(x => ({ ...x, plants: x.plants.filter(id => plants.has(id)) })),
      },
      design: {
        traits,
        context: (dsg && dsg.context) || [],
        pairContext,
        rules: (dsg && dsg.rules) || { minYears: null, notAfter: [], sequence: null },
        calendars,
      },
    };
  }

  /** Número de cambios de cada clase, para el resumen. */
  function countEdits(e) {
    const n = o => Object.keys(o || {}).length;
    const traitN = Object.values(e.traits || {}).reduce((s, t) => s + n(t), 0);
    return { plants: n(e.plants), links: n(e.links), types: n(e.types), traits: traitN, context: n(e.context), calendars: n(e.calendars) };
  }

  function nextPlantId(e, data) {
    const used = [...data.plants.map(p => p.id), ...Object.keys(e.plants || {}).map(Number)];
    return Math.max(NEW_ID_BASE - 1, ...used) + 1;
  }
  function nextTypeId(e, data) {
    const used = [...Object.keys(data.types), ...Object.keys(e.types || {})].map(Number);
    return Math.max(NEW_ID_BASE - 1, ...used) + 1;
  }

  /**
   * Prepara las ediciones para exportar: añade el nombre inglés de cada planta citada,
   * para poder reconciliarlas si cambian los ids entre versiones del catálogo.
   */
  function exportEdits(e, data) {
    const names = {};
    const byId = new Map(data.plants.map(p => [p.id, p.en]));
    const note = id => { const n = (e.plants[id] && e.plants[id].en) || byId.get(Number(id)); if (n) names[id] = n; };
    Object.keys(e.plants).forEach(note);
    Object.keys(e.traits).forEach(note);
    Object.keys(e.calendars || {}).forEach(note);
    for (const k of [...Object.keys(e.links), ...Object.keys(e.context)]) k.split(":").slice(0, 2).forEach(note);
    return { ...e, names };
  }

  /** Lee una exportación y la traduce a los ids del catálogo actual. Lanza un error si no es válida. */
  function importEdits(json, data) {
    const x = typeof json === "string" ? JSON.parse(json) : json;
    if (!x || x.format !== "cplant-edits") throw new Error("format");
    const byEn = new Map(data.plants.map(p => [p.en.toLowerCase(), p.id]));
    const baseIds = new Set(data.plants.map(p => p.id));
    const names = x.names || {};
    const map = id => {
      const n = names[id];
      if (Number(id) >= NEW_ID_BASE) return Number(id);
      if (n && byEn.has(n.toLowerCase())) return byEn.get(n.toLowerCase());
      return baseIds.has(Number(id)) ? Number(id) : null;
    };
    const out = emptyEdits();
    for (const [id, v] of Object.entries(x.plants || {})) { const m = map(id); if (m != null) out.plants[m] = v; }
    for (const [k, v] of Object.entries(x.links || {})) {
      const [a, b, t] = k.split(":"); const ma = map(a), mb = map(b);
      if (ma == null || mb == null) continue;
      out.links[linkKey(ma, mb, t)] = v && [ma, mb, v[2], v[3], v[4], v[5]];
    }
    Object.assign(out.types, x.types || {});
    Object.assign(out.sources, x.sources || {});
    for (const [id, v] of Object.entries(x.traits || {})) { const m = map(id); if (m != null) out.traits[m] = v; }
    for (const [id, v] of Object.entries(x.calendars || {})) { const m = map(id); if (m != null) out.calendars[m] = v; }
    for (const [k, v] of Object.entries(x.context || {})) {
      const [a, b] = k.split(":"); const ma = map(a), mb = map(b);
      if (ma != null && mb != null) out.context[`${ma}:${mb}`] = v;
    }
    return out;
  }

  /** Une dos conjuntos de ediciones; gana el segundo. */
  function mergeEdits(a, b) {
    const out = emptyEdits();
    for (const k of ["plants", "links", "types", "context", "sources", "calendars"]) out[k] = { ...(a[k] || {}), ...(b[k] || {}) };
    for (const src of [a.traits || {}, b.traits || {}]) {
      for (const [id, tr] of Object.entries(src)) out.traits[id] = { ...(out.traits[id] || {}), ...tr };
    }
    return out;
  }

  // ---------------------------------------------------------------- rasgos
  const val = (traits, id, f) => { const t = traits[id] && traits[id][f]; return t ? t[0] : undefined; };

  /** Convierte texto del formulario a valor ("6..7.5", "full;partial", "12"). Devuelve undefined si está vacío. */
  function parseTrait(kind, raw) {
    const s = String(raw == null ? "" : raw).trim().replace(",", ".");
    if (!s) return undefined;
    if (kind === "text" || kind === "enum") return s;
    if (kind === "list") return s.split(/[;,\s]+/).filter(Boolean);
    if (kind === "num") { const n = Number(s); if (!isFinite(n)) throw new Error("num"); return n; }
    const up = s.match(/^\.\.\s*(-?\d+(?:\.\d+)?)$/);
    if (up) return [null, Number(up[1])];
    const m = s.match(/^(-?\d+(?:\.\d+)?)\s*(?:\.\.|–|-(?=\d)|a)\s*(-?\d+(?:\.\d+)?)?$/);
    if (m) {
      const lo = Number(m[1]);
      if (m[2] === undefined) return s.includes("..") ? [lo, null] : [lo, lo];
      return [lo, Number(m[2])];
    }
    const n = Number(s);
    if (!isFinite(n)) throw new Error("range");
    return [n, n];
  }
  function formatTrait(kind, v) {
    if (v == null) return "";
    if (kind === "list") return v.join(";");
    if (kind === "range") return v[0] == null ? `..${v[1]}` : v[1] == null ? `${v[0]}..` : v[0] === v[1] ? String(v[0]) : `${v[0]}..${v[1]}`;
    return String(v);
  }

  /** Campos de rasgos editables, en el orden en que se muestran. */
  const TRAIT_FIELDS = [
    ["family", "text"], ["life_cycle", "list", ["annual", "biennial", "perennial", "woody"]],
    ["feeder", "enum", ["heavy", "medium", "light", "builder"]],
    ["frost", "enum", ["hardy", "semi-hardy", "tender", "very-tender"]],
    // nicho
    ["sun", "list", ["full", "partial", "shade"]],
    ["soil", "list", ["sand", "loam", "clay", "organic", "rocky"]],
    ["moisture", "list", ["dry", "moist", "wet", "flooded"]],
    ["drainage", "enum", ["good"]],
    ["ph", "range"], ["zone", "range"],
    // espacio y tiempo
    ["spacing_cm", "range"], ["size_cm", "range"], ["depth_cm", "range"],
    ["method", "enum", ["seed", "transplant"]], ["transplant_age_weeks", "range"],
    ["plant_out_weeks", "range"], ["fall_weeks", "range"], ["harvest_days", "range"],
  ];

  // ---------------------------------------------------------------- sitio
  /**
   * Perfil del sitio:
   *  {lastFrost:"04-15", firstFrost:"10-25", zone:"8b", sun:"full|partial|shade",
   *   soil:"sand|loam|clay|organic|rocky", moisture:"dry|moist|wet|flooded", drainage:"good|poor", ph: 6.5}
   * Todos los campos son opcionales.
   */
  function zoneNum(z) {
    if (z == null || z === "") return null;
    const m = String(z).trim().match(/^(\d+)\s*([ab])?$/i);
    if (!m) return null;
    return Number(m[1]) + (m[2] && m[2].toLowerCase() === "b" ? 0.5 : 0);
  }
  function mmdd(s, year) {
    const m = String(s || "").match(/^(\d{1,2})-(\d{1,2})$/);
    if (!m) return null;
    return new Date(Date.UTC(year, Number(m[1]) - 1, Number(m[2])));
  }
  function frostFreeDays(site) {
    const y = 2025;
    const a = mmdd(site.lastFrost, y), b = mmdd(site.firstFrost, y);
    if (!a || !b) return null;
    let d = (b - a) / DAY;
    if (d <= 0) d += 365;
    return Math.round(d);
  }

  /**
   * ¿Puede crecer la planta en el sitio?
   * Devuelve {status: "ok" | "warn" | "bad" | "unknown", reasons: [{code, ...}]}.
   * "unknown" si no hay ningún dato que comparar. Un dato que falta nunca excluye.
   */
  function siteFit(traits, id, site) {
    if (!site) return { status: "unknown", reasons: [] };
    const reasons = [];
    let checked = 0;
    const sun = val(traits, id, "sun");
    if (sun && site.sun) { checked++; if (!sun.includes(site.sun)) reasons.push({ code: "sun", level: "bad", need: sun }); }
    const soil = val(traits, id, "soil");
    if (soil && site.soil) { checked++; if (!soil.includes(site.soil)) reasons.push({ code: "soil", level: "bad", need: soil }); }
    const moist = val(traits, id, "moisture");
    if (moist && site.moisture) { checked++; if (!moist.includes(site.moisture)) reasons.push({ code: "moisture", level: "bad", need: moist }); }
    const drain = val(traits, id, "drainage");
    if (drain === "good" && site.drainage) {
      checked++;
      const wetOk = moist && (moist.includes("wet") || moist.includes("flooded"));
      if (site.drainage === "poor" && !wetOk) reasons.push({ code: "drainage", level: "bad" });
    }
    const ph = val(traits, id, "ph");
    if (ph && site.ph != null && site.ph !== "") {
      checked++;
      const p = Number(site.ph);
      if ((ph[0] != null && p < ph[0]) || (ph[1] != null && p > ph[1])) reasons.push({ code: "ph", level: "bad", need: ph });
    }
    const zr = val(traits, id, "zone"), z = zoneNum(site.zone);
    if (zr && z != null) {
      checked++;
      if (zr[0] != null && z < zr[0]) reasons.push({ code: "zoneCold", level: "bad", need: zr });
      else if (zr[1] != null && z > zr[1]) reasons.push({ code: "zoneWarm", level: "warn", need: zr });
    }
    // Temporada: los cultivos que no toleran helada necesitan caber entre heladas.
    const frost = val(traits, id, "frost"), days = val(traits, id, "harvest_days"), free = frostFreeDays(site);
    if ((frost === "tender" || frost === "very-tender") && days && free != null) {
      checked++;
      const out = val(traits, id, "plant_out_weeks");
      const lost = out ? Math.max(0, out[0]) * 7 : 0;   // semanas que se espera tras la helada
      if (days[0] + lost > free) reasons.push({ code: "season", level: "warn", need: days[0] + lost, have: free });
    }
    if (!checked) return { status: "unknown", reasons };
    const status = reasons.some(r => r.level === "bad") ? "bad" : reasons.length ? "warn" : "ok";
    return { status, reasons };
  }

  // ---------------------------------------------------------------- calendario
  /**
   * Ventanas del calendario para una planta en un sitio, en días del año (0-364).
   * [{kind: "indoor" | "out" | "fall" | "harvest", from, to, open}]
   * "open" indica que la fuente da sólo el inicio ("2 o más semanas después").
   * Si faltan las fechas de helada o los datos de la planta, devuelve [] y la causa.
   */
  const OPEN_WEEKS = 3;   // largo que se dibuja para una ventana sin final (sólo visual)
  function doy(d) { return Math.round((d - Date.UTC(d.getUTCFullYear(), 0, 1)) / DAY); }
  function calendar(traits, id, site) {
    const out = [], missing = [];
    const y = 2025;
    const last = site && mmdd(site.lastFrost, y), first = site && mmdd(site.firstFrost, y);
    const pow = val(traits, id, "plant_out_weeks");
    const fall = val(traits, id, "fall_weeks");
    const days = val(traits, id, "harvest_days");
    const age = val(traits, id, "transplant_age_weeks");
    const method = val(traits, id, "method");
    if (!last && pow) missing.push("lastFrost");
    if (!first && fall) missing.push("firstFrost");
    if (!pow && !fall) missing.push("timing");
    const L = last ? doy(last) : null, F = first ? doy(first) : null;
    const add = (kind, from, to, open) => out.push({ kind, from: Math.round(from), to: Math.round(to), open: !!open });
    function plant(base, w) {
      const open = w[1] == null;
      const from = base + w[0] * 7;
      // "en torno a la helada" (a = b) se dibuja como esa semana
      const to = base + (open ? w[0] + OPEN_WEEKS : w[1] === w[0] ? w[0] + 1 : w[1]) * 7;
      if (method === "transplant" && age) add("indoor", from - age[1] * 7, to - age[0] * 7);
      add(base === L ? "out" : "fall", from, to, open);
      if (days) add("harvest", from + days[0], to + (days[1] == null ? days[0] : days[1]), open);
    }
    if (L != null && pow) plant(L, pow);
    if (F != null && fall) plant(F, fall);
    return { windows: out, missing };
  }

  // ---------------------------------------------------------------- calendario por meses
  /** Tipos de ventana del calendario por meses -> tipos que dibuja la interfaz. */
  const MONTH_KIND = { seedbed: "indoor", direct: "out", transplant: "transplant", harvest: "crop", flower: "flower" };
  const halfDay = h => Math.round(h * 365 / 24);

  /**
   * Calendario por meses (quincenas fijas) de una región, sin depender de las heladas.
   * Devuelve {windows: [{kind, from, to}], src, region, note} en días del año (to puede pasar de 365).
   */
  function monthCalendar(dsg, id, region) {
    const rows = ((dsg.calendars && dsg.calendars[id]) || []).filter(w => w.region === region);
    const windows = [];
    for (const w of rows) {
      const hs = [...w.halves].sort((a, b) => a - b);
      const runs = [];
      for (const h of hs) {
        const last = runs[runs.length - 1];
        if (last && h === last[1] + 1) last[1] = h; else runs.push([h, h]);
      }
      // una ventana que cruza el fin de año (nov-feb) es una sola
      if (runs.length > 1 && runs[0][0] === 0 && runs[runs.length - 1][1] === 23) {
        const first = runs.shift();
        runs[runs.length - 1][1] = first[1] + 24;
      }
      for (const [a, b] of runs) windows.push({ kind: MONTH_KIND[w.kind] || w.kind, from: halfDay(a), to: halfDay(b + 1) });
    }
    return { windows, src: rows.length ? rows[0].src : null, note: rows.length ? rows[0].note : "", region };
  }

  /**
   * Regiones con calendario por meses, por orden de preferencia: lo puesto a mano (ediciones o
   * data/plant_calendar_manual.csv), el de huertos de la Junta de Andalucía,
   * luego la estadística agraria de la provincia de Málaga (cultivo comercial), la misma estadística para el total
   * de Andalucía (cultivos que en Málaga no hay) y por último el genérico de España.
   */
  const MANUAL = "manual", MANUAL_SRC = "propia";
  const MONTH_REGIONS = [MANUAL, "andalucia", "malaga", "andalucia-mapa", "es", "uc-costa"];

  /** Filas del calendario por meses que se usan para una planta: las de la primera región que tenga datos. */
  function calendarRows(dsg, id) {
    const all = (dsg.calendars && dsg.calendars[id]) || [];
    for (const r of MONTH_REGIONS) {
      const rows = all.filter(w => w.region === r);
      if (rows.length) return { region: r, rows };
    }
    return { region: null, rows: [] };
  }

  /** Quincenas (0 = 1.ª de enero … 23 = 2.ª de diciembre) <-> texto «sep1-oct2;feb1», el del CSV. */
  const MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
  function formatHalves(halves) {
    const hs = [...new Set(halves)].sort((a, b) => a - b);
    const runs = [];
    for (const h of hs) { const l = runs[runs.length - 1]; if (l && h === l[1] + 1) l[1] = h; else runs.push([h, h]); }
    if (runs.length > 1 && runs[0][0] === 0 && runs[runs.length - 1][1] === 23) { const f = runs.shift(); runs[runs.length - 1][1] = f[1] + 24; }
    const lab = h => MES[(h % 24) >> 1] + ((h % 2) + 1);
    return runs.map(([a, b]) => a === b ? lab(a) : `${lab(a)}-${lab(b)}`).join(";");
  }

  /**
   * Calendario de una planta según el modo elegido:
   *  "frost"   semanas respecto a las heladas del sitio (CSU); si la planta no las tiene, por meses
   *  "months"  por meses (Andalucía y, si no hay, el genérico de España); si no hay, por heladas
   * Devuelve {windows, basis: "frost" | región, src, missing}.
   */
  function plantCalendar(dsg, id, site, mode) {
    const byFrost = () => {
      const c = calendar(dsg.traits, id, site);
      return { windows: c.windows, basis: "frost", src: null, missing: c.missing };
    };
    const byMonths = () => {
      for (const r of MONTH_REGIONS) {
        const c = monthCalendar(dsg, id, r);
        if (c.windows.length) return { windows: c.windows, basis: r, src: c.src, note: c.note, missing: [] };
      }
      return null;
    };
    if (mode === "months") return byMonths() || byFrost();
    const f = byFrost();
    if (f.windows.length) return f;
    // sin ventanas por heladas: si es por falta de datos de la planta, se usa el calendario por meses
    return (f.missing.includes("timing") && byMonths()) || f;
  }

  // ---------------------------------------------------------------- contexto de relaciones
  /**
   * Distancia y momento de una relación (no binaria):
   *  range   distancia máxima a la que actúa (m); null = desconocida (se usa la del plano)
   *  near    por debajo de esta distancia el efecto cambia a nearSign (m); null = desconocida
   *  timing  "same" (mientras conviven), "next" (sobre el cultivo siguiente en el mismo sitio) o "both"
   * Prioridad: edición del usuario para el par > regla de la planta > regla del tipo de relación.
   */
  function relationContext(dsg, types, link) {
    const pair = dsg.pairContext && dsg.pairContext[`${link.a}:${link.b}`];
    const typeEn = (types[link.t] || [""])[0];
    let best = null, score = -1;
    for (const c of dsg.context || []) {
      if (c.from !== "*" && c.from !== link.b) continue;
      if (c.to !== "*" && c.to !== link.a) continue;
      if (c.type && c.type !== typeEn) continue;
      const s = (c.from !== "*") * 4 + (c.to !== "*") * 2 + (c.type ? 1 : 0);
      if (s > score) { best = c; score = s; }
    }
    const base = { range: null, near: null, nearSign: null, timing: "same", note: "", src: "" };
    return { ...base, ...(best || {}), ...(pair || {}), user: !!pair };
  }

  // ---------------------------------------------------------------- plano
  /**
   * Analiza un plano.
   *  placements: [{uid, plant, x, y}] en metros
   *  opts: {defaultRange: m (distancia de vecindad cuando la relación no la tiene), model, design}
   * Devuelve:
   *  conflicts  pares que se perjudican dentro de su distancia de efecto
   *  benefits   pares que se benefician dentro de su distancia
   *  crowded    plantas más cerca que su marco
   *  nearRisk   relaciones que cambian de signo si están muy cerca (sin distancia documentada)
   */
  const DEFAULT_SPACING = 0.3;   // m; marco supuesto cuando la planta no lo tiene

  function analysePlan(placements, opts) {
    const { model, design, defaultRange } = opts;
    const traits = design.traits;
    const conflicts = [], benefits = [], crowded = [], nearRisk = [];
    // sin marco documentado se supone DEFAULT_SPACING (el círculo discontinuo del plano) y el aviso lo dice
    const spacing = id => { const s = val(traits, id, "spacing_cm") || val(traits, id, "size_cm"); return s && s[0] != null ? s[0] / 100 : null; };
    for (let i = 0; i < placements.length; i++) {
      for (let j = i + 1; j < placements.length; j++) {
        const p = placements[i], q = placements[j];
        const d = Math.hypot(p.x - q.x, p.y - q.y);
        const sp = spacing(p.plant), sq = spacing(q.plant);
        const need = ((sp != null ? sp : DEFAULT_SPACING) + (sq != null ? sq : DEFAULT_SPACING)) / 2;
        if (d < need - 1e-9) {
          crowded.push({ a: p.uid, b: q.uid, d, need, assumed: sp == null || sq == null });
        }
        if (p.plant === q.plant) continue;
        for (const [x, y] of [[p, q], [q, p]]) {
          // y afecta a x
          for (const l of model.affectedBy.get(x.plant) || []) {
            if (l.b !== y.plant) continue;
            const ctx = relationContext(design, model.types, l);
            if (ctx.timing === "next") continue;
            const range = ctx.range != null ? ctx.range : defaultRange;
            if (d > range) continue;
            let s = l.s;
            if (ctx.nearSign != null) {
              if (ctx.near != null) { if (d < ctx.near) s = ctx.nearSign; }
              else if (Math.sign(ctx.nearSign) !== Math.sign(s)) nearRisk.push({ from: y.uid, to: x.uid, link: l, d, ctx });
            }
            const item = { from: y.uid, to: x.uid, link: l, d, range, assumed: ctx.range == null, ctx };
            (s < 0 ? conflicts : benefits).push(item);
          }
        }
      }
    }
    return { conflicts, benefits, crowded, nearRisk };
  }

  /**
   * Vuelca la disposición del grafo al plano.
   *  nodes: [{plant, x, y}] posiciones del grafo (en píxeles; sólo importa la forma)
   *  opts:  {model, design, width, height, beds, defaultRange, iterations}
   * Escala la forma del grafo al terreno (o a los bancales, si los hay), sin esparcirla más de lo
 * necesario, y la relaja:
   *  - dos plantas no quedan más cerca que la media de sus marcos;
   *  - las que se perjudican se separan hasta la distancia a la que actúa la relación
   *    (la documentada o, si no la hay, la de vecindad), si cabe en el terreno;
   *  - las que se benefician se acercan hasta quedar dentro de la distancia a la que actúa la relación;
   *  - el resto se reparte por la zona, sin amontonarse;
   *  - un muelle suave mantiene cada planta cerca de donde la dejó el grafo;
 *  - un árbol cuyo marco no cabe en ningún bancal se queda fuera de ellos.
   * Devuelve [{plant, x, y}] en metros (redondeado a cm). No garantiza que no quede
   * ningún aviso: si no cabe, analysePlan lo dirá.
   */
  function layoutFromGraph(nodes, opts) {
    const { model, design, width: W, height: H, defaultRange = 1 } = opts;
    const beds = (opts.beds || []).filter(b => b.w > 0 && b.h > 0);
    const n = nodes.length;
    if (!n) return [];
    const traits = design.traits;
    const DEF = DEFAULT_SPACING;   // el mismo círculo que dibuja el plano
    const spacing = id => { const s = val(traits, id, "spacing_cm") || val(traits, id, "size_cm"); return s && s[0] != null ? s[0] / 100 : DEF; };
    const sp = nodes.map(p => spacing(p.plant));
    const diag = Math.hypot(W, H);

    // distancia mínima y preferida por par
    const minD = [], pref = [], marco = [];
    for (let i = 0; i < n; i++) {
      minD.push(new Array(n).fill(0)); pref.push(new Array(n).fill(null)); marco.push(new Array(n).fill(0));
    }
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        const a = nodes[i].plant, b = nodes[j].plant;
        let m = (sp[i] + sp[j]) / 2, harm = 0, good = Infinity;
        if (a !== b) {
          for (const [x, y] of [[a, b], [b, a]]) {
            for (const l of model.affectedBy.get(x) || []) {
              if (l.b !== y) continue;
              const ctx = relationContext(design, model.types, l);
              if (ctx.timing === "next") continue;
              const range = ctx.range != null ? ctx.range : defaultRange;
              if (l.s < 0) harm = Math.max(harm, range);
              else {
                good = Math.min(good, range);
                if (ctx.nearSign != null && Math.sign(ctx.nearSign) < 0 && ctx.near != null) m = Math.max(m, ctx.near);
              }
            }
          }
        }
        // una distancia de efecto mayor que el terreno no se puede cumplir: se separan todo lo posible
        if (harm) m = Math.max(m, Math.min(harm + 0.05, diag * 0.9));
        minD[i][j] = minD[j][i] = m + 0.01;   // 1 cm de holgura para que el redondeo no deje un aviso
        // un marco que no cabe holgado en el terreno (un árbol en un huerto pequeño) también empuja suave
        const mk = (sp[i] + sp[j]) / 2;
        marco[i][j] = marco[j][i] = mk <= Math.min(W, H) / 2 ? mk : 0;
        // las que se benefician sólo necesitan quedar dentro de la distancia a la que actúa la relación:
        // se atraen hasta el 70 % de ella (nunca por debajo del marco), no hasta tocarse
        if (good < Infinity && !harm) pref[i][j] = pref[j][i] = Math.max(m, good * 0.7);
      }
    }

    // zona de destino: los bancales o el terreno entero
    const margin = Math.min(Math.max(...sp) / 2, W / 4, H / 4);
    const area = beds.length
      ? { x0: Math.min(...beds.map(b => b.x)), y0: Math.min(...beds.map(b => b.y)), x1: Math.max(...beds.map(b => b.x + b.w)), y1: Math.max(...beds.map(b => b.y + b.h)) }
      : { x0: margin, y0: margin, x1: W - margin, y1: H - margin };
    const gx = nodes.map(p => p.x), gy = nodes.map(p => p.y);
    const minX = Math.min(...gx), minY = Math.min(...gy);
    const spanX = Math.max(...gx) - minX || 1, spanY = Math.max(...gy) - minY || 1;
    // la escala del grafo no es métrica: se encoge hasta que la distancia típica entre vecinas del grafo
    // sea la de vecindad (o el marco, si es mayor), sin pasar del tamaño de la zona
    const nn = nodes.map((p, i) => Math.min(...nodes.map((q, j) => (i === j ? Infinity : Math.hypot(p.x - q.x, p.y - q.y))))).sort((a, b) => a - b);
    const medNN = n > 1 ? nn[Math.floor((n - 1) / 2)] : 0;
    const target = Math.max(defaultRange, [...sp].sort((a, b) => a - b)[Math.floor((n - 1) / 2)]);
    const kFit = Math.min((area.x1 - area.x0) / spanX, (area.y1 - area.y0) / spanY);
    const k = medNN > 0 ? Math.min(kFit, target / medNN) : kFit;
    // se centra el centro de masas del grafo, no su caja: una planta suelta que el grafo dejó en una
    // esquina no debe arrastrar a todas las demás al rincón contrario. Lo que sobresale se recorta al borde.
    const cx = gx.reduce((a, v) => a + v, 0) / n, cy = gy.reduce((a, v) => a + v, 0) / n;
    const mx = (area.x0 + area.x1) / 2, my = (area.y0 + area.y1) / 2;
    const home = nodes.map(p => n === 1
      ? { x: mx, y: my }
      : { x: clampN(mx + (p.x - cx) * k, area.x0, area.x1), y: clampN(my + (p.y - cy) * k, area.y0, area.y1) });
    const P = home.map(h => ({ ...h }));

    // cada planta, dentro del bancal más cercano o del terreno
    // un árbol cuyo marco no cabe en ningún bancal no se mete en ellos: queda en el terreno
    const bigBed = Math.max(0, ...beds.map(b => Math.max(b.w, b.h)));
    const constrain = (p, r, i) => {
      if (beds.length && sp[i] <= bigBed) {
        let best = null, bd = Infinity;
        for (const b of beds) {
          const rx = Math.min(r, b.w / 2), ry = Math.min(r, b.h / 2);
          const x = clampN(p.x, b.x + rx, b.x + b.w - rx), y = clampN(p.y, b.y + ry, b.y + b.h - ry);
          const d = Math.hypot(x - p.x, y - p.y);
          if (d < bd) { bd = d; best = { x, y }; }
        }
        p.x = best.x; p.y = best.y;
      } else {
        const rx = Math.min(r, W / 2), ry = Math.min(r, H / 2);
        p.x = clampN(p.x, rx, W - rx); p.y = clampN(p.y, ry, H - ry);
      }
    };
    const rad = sp.map(v => Math.min(v / 2, 0.5));   // un árbol puede quedar junto al borde
    P.forEach((p, i) => constrain(p, rad[i], i));

    // reparto: sin esto, las que se benefician se juntan en un rincón y dejan vacío el resto del terreno.
    // Cada planta tiende a ocupar su parte de la zona (lado del cuadrado de superficie / n), con un empuje
    // suave que nunca acerca por debajo del marco ni separa a las que se benefician más allá de su distancia.
    const areaW = beds.length ? beds.reduce((a, b) => a + b.w * b.h, 0) : (area.x1 - area.x0 + 2 * margin) * (area.y1 - area.y0 + 2 * margin);
    // sin pasar del 80 % de la vecindad: en un terreno grande, repartir más separaría a las que se benefician
    const comfortAll = Math.min(Math.sqrt(areaW / n), defaultRange) * 0.8;
    const comfort = (i, j) => (pref[i][j] != null ? Math.min(comfortAll, pref[i][j]) : comfortAll);

    const iters = opts.iterations || 400;
    for (let it = 0; it < iters; it++) {
      const cool = 1 - it / iters;
      for (let i = 0; i < n; i++) {
        for (let j = i + 1; j < n; j++) {
          const a = P[i], b = P[j];
          let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
          if (d < 1e-6) {   // coincidentes: se separan en una dirección fija (resultado reproducible)
            const ang = (i * 7 + j * 13) % 360 * Math.PI / 180;
            dx = Math.cos(ang) * 1e-3; dy = Math.sin(ang) * 1e-3; d = 1e-3;
          }
          let move = 0;
          // el marco manda; la distancia de efecto empuja más suave, para que una relación que no cabe
          // en el terreno (el nogal) no amontone al resto en una esquina
          if (d < marco[i][j]) move = (d - minD[i][j]) / 2;
          else if (d < minD[i][j]) move = (d - minD[i][j]) * 0.1;
          else if (pref[i][j] != null && d > pref[i][j]) move = (d - pref[i][j]) * 0.1;          // se atraen
          else if (d < comfort(i, j)) move = (d - comfort(i, j)) * 0.1;                           // se reparten
          if (!move) continue;
          const ux = dx / d, uy = dy / d;
          a.x += ux * move; a.y += uy * move; b.x -= ux * move; b.y -= uy * move;
        }
      }
      for (let i = 0; i < n; i++) {
        P[i].x += (home[i].x - P[i].x) * 0.02 * cool;
        P[i].y += (home[i].y - P[i].y) * 0.02 * cool;
        constrain(P[i], rad[i], i);
      }
    }
    // remate: el marco es una restricción dura; la atracción de las que se benefician no puede dejarlas
    // dentro del marco de otra
    for (let it = 0; it < 60; it++) {
      let moved = false;
      for (let i = 0; i < n; i++) {
        for (let j = i + 1; j < n; j++) {
          const need = marco[i][j] ? marco[i][j] + 0.015 : 0;
          const a = P[i], b = P[j];
          const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
          if (!need || d >= need) continue;
          const ux = d > 1e-6 ? dx / d : 1, uy = d > 1e-6 ? dy / d : 0, move = (d - need) / 2;
          a.x += ux * move; a.y += uy * move; b.x -= ux * move; b.y -= uy * move;
          moved = true;
        }
      }
      for (let i = 0; i < n; i++) constrain(P[i], rad[i], i);
      if (!moved) break;
    }
    const r2 = v => Math.round(v * 100) / 100;
    return nodes.map((p, i) => ({ plant: p.plant, x: r2(P[i].x), y: r2(P[i].y) }));
  }
  const clampN = (v, a, b) => (a > b ? (a + b) / 2 : Math.min(b, Math.max(a, v)));

  /** ¿Está el punto dentro del bancal? */
  const inBed = (b, p) => p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h;

  /**
   * Comprueba las rotaciones de un bancal.
   *  seasons: [{name, year, placements}] en orden cronológico; current: índice de la temporada actual
   * Avisos:
   *  family     misma familia en el mismo bancal hace menos de minYears años
   *  notAfter   sucesión de familias desaconsejada (p. ej. solanáceas tras fresas)
   *  sequence   dos cultivos exigentes seguidos (la fuente propone exigente > poco exigente > mejorante)
   *  carry      relación con efecto sobre el cultivo siguiente (p. ej. leguminosa que deja nitrógeno)
   */
  function rotationCheck(beds, seasons, current, opts) {
    const { model, design } = opts;
    const traits = design.traits, rules = design.rules || {};
    const minYears = opts.minYears != null ? opts.minYears : (rules.minYears ? rules.minYears.value : null);
    // criterios que el usuario elige aplicar (todos por defecto)
    const use = { family: true, notAfter: true, demand: true, carry: true, ...(opts.criteria || {}) };
    const cur = seasons[current];
    const out = [];
    if (!cur) return out;
    const fam = id => val(traits, id, "family");
    const feed = id => val(traits, id, "feeder");
    for (const bed of beds) {
      const now = [...new Set(cur.placements.filter(p => inBed(bed, p)).map(p => p.plant))];
      if (!now.length) continue;
      for (let k = current - 1; k >= 0; k--) {
        const s = seasons[k];
        const gap = (cur.year != null && s.year != null) ? cur.year - s.year : current - k;
        const before = [...new Set(s.placements.filter(p => inBed(bed, p)).map(p => p.plant))];
        const immediate = k === current - 1;
        for (const a of now) {
          for (const b of before) {
            if (use.family && minYears != null && gap < minYears && fam(a) && fam(a) === fam(b)) {
              out.push({ code: "family", bed: bed.id, plant: a, prev: b, season: s.name, family: fam(a), gap, minYears });
            }
            if (!immediate) continue;
            for (const r of use.notAfter ? rules.notAfter || [] : []) {
              if (fam(b) === r.prev && fam(a) === r.next) out.push({ code: "notAfter", bed: bed.id, plant: a, prev: b, season: s.name, rule: r });
            }
            if (use.demand && rules.sequence && feed(a) === "heavy" && feed(b) === "heavy") {
              out.push({ code: "sequence", bed: bed.id, plant: a, prev: b, season: s.name, rule: rules.sequence });
            }
            for (const l of use.carry ? model.affectedBy.get(a) || [] : []) {
              if (l.b !== b) continue;
              const ctx = relationContext(design, model.types, l);
              if (ctx.timing === "same") continue;
              out.push({ code: "carry", bed: bed.id, plant: a, prev: b, season: s.name, link: l, ctx });
            }
          }
        }
      }
    }
    return out;
  }

  /** Sugerencia de qué toca en un bancal según la secuencia exigente > poco exigente > mejorante. */
  function nextInSequence(design, prevPlants) {
    const seq = design.rules && design.rules.sequence;
    if (!seq) return null;
    const groups = prevPlants.map(id => val(design.traits, id, "feeder")).filter(g => seq.value.includes(g));
    // con grupos mezclados en el bancal la secuencia no dice qué toca
    if (!groups.length || new Set(groups).size > 1) return null;
    const last = groups[0];
    return seq.value[(seq.value.indexOf(last) + 1) % seq.value.length];
  }

  const exported = {
    NEW_ID_BASE, TRAIT_FIELDS, emptyEdits, applyEdits, countEdits, nextPlantId, nextTypeId, linkKey,
    exportEdits, importEdits, mergeEdits, parseTrait, formatTrait, val,
    siteFit, frostFreeDays, zoneNum, calendar, monthCalendar, plantCalendar, MONTH_REGIONS, MANUAL, MANUAL_SRC, calendarRows, formatHalves, relationContext, analysePlan, rotationCheck, inBed, nextInSequence, layoutFromGraph,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = exported;
  else root.CPlantDesign = exported;
})(typeof window !== "undefined" ? window : globalThis);
