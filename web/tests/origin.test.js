// node --test web/tests/*.test.js
// Origen de los datos: cada fuente tiene tipo e idioma, y los textos traducidos se marcan.
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");

global.window = {};
require(path.join(__dirname, "..", "data", "cplant.js"));
require(path.join(__dirname, "..", "data", "design.js"));
require(path.join(__dirname, "..", "data", "pests.js"));
const Origin = require(path.join(__dirname, "..", "origin.js"));

const meta = window.CPLANT_DESIGN.sourceMeta;
const origin = Origin.create(meta);

/** Todas las claves de fuente que cita algún dato de la app. */
function usedSources() {
  const used = new Set();
  for (const l of window.CPLANT_DATA.links) used.add(l[5]);
  for (const p of window.CPLANT_DATA.plants) if (p.frSrc) used.add(p.frSrc);
  const d = window.CPLANT_DESIGN;
  for (const t of Object.values(d.traits)) for (const v of Object.values(t)) used.add(v[1]);
  for (const ws of Object.values(d.calendars)) for (const w of ws) used.add(w.src);
  for (const c of d.context) used.add(c.src);
  const walk = o => {
    if (Array.isArray(o)) o.forEach(walk);
    else if (o && typeof o === "object") {
      for (const k of o.src || []) used.add(k);
      for (const k of o.hosts_src || []) used.add(k);
      Object.values(o).forEach(walk);
    }
  };
  walk(window.CPLANT_PESTS.pests);
  return used;
}

test("origen: toda fuente citada tiene tipo e idioma", () => {
  const missing = [...usedSources()].filter(k => !origin.tipo(k));
  assert.deepStrictEqual(missing, []);
});

test("origen: mismas claves de interfaz en es, en y fr", () => {
  const keys = o => Object.keys(o).sort().join();
  for (const l of ["en", "fr"]) {
    assert.strictEqual(keys(Origin.T[l]), keys(Origin.T.es), l);
    for (const k of ["tipo", "tipoTip", "langName", "frSrc"]) assert.strictEqual(keys(Origin.T[l][k]), keys(Origin.T.es[k]), `${l}.${k}`);
  }
});

test("origen: un texto es traducción de Claude si no está en el idioma de ninguna fuente", () => {
  assert.strictEqual(origin.isTranslated(["rhs-aphids"], "es"), true);
  assert.strictEqual(origin.isTranslated(["rhs-aphids"], "en"), false);
  assert.strictEqual(origin.isTranslated(["raif-acaro-cristalino"], "es"), false);
  assert.strictEqual(origin.isTranslated(["raif-acaro-cristalino"], "fr"), true);
  // una fuente en inglés y otra en español: el texto en español puede venir de la segunda
  assert.strictEqual(origin.isTranslated(["rhs-aphids", "mapa-gip-citricos"], "es"), false);
  // EPPO da los nombres en francés: no es traducción
  assert.strictEqual(origin.isTranslated(["eppo-gd"], "fr"), false);
  // sin clasificar: no se afirma nada
  assert.strictEqual(origin.isTranslated(["mi-fuente"], "fr"), false);
});

test("origen: las fuentes de la Junta, el MAPA y EPPO son oficiales; la RHS no", () => {
  for (const k of ["raif-acaro-cristalino", "boja-rep-aguacate-2023", "mapa-gip-citricos", "eppo-gd", "junta-huerto-2021"])
    assert.strictEqual(origin.tipo(k), "oficial", k);
  assert.strictEqual(origin.tipo("rhs-aphids"), "divulgacion");
  assert.strictEqual(origin.tipo("cplant"), "sin-fuente");
});

test("ácaro cristalino: el umbral del 91 % cita el reglamento de PI de aguacate y su condición de defoliación", () => {
  const p = window.CPLANT_PESTS.pests.find(x => x.id === "persea-mite");
  assert.ok(p.notes.src.includes("boja-rep-aguacate-2023"));
  assert.match(p.notes.es, /91 %.*defoliación/);
  assert.match(p.notes.fr, /91 %.*défoliation/);
});

test("nombres franceses: cada planta dice de dónde sale su nombre", () => {
  const plants = window.CPLANT_DATA.plants;
  const sinFuente = plants.filter(p => !p.frSrc);
  assert.deepStrictEqual(sinFuente.map(p => p.en), []);
  // Lo verificado en EPPO lleva su código para poder comprobarlo
  const eppoSinCodigo = plants.filter(p => p.frSrc === "eppo-gd" && !p.frCode).map(p => p.en);
  assert.ok(eppoSinCodigo.length <= 12, eppoSinCodigo.join(", "));
});
