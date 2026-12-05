// node --test web/tests/*.test.js
// Versión francesa: datos traducidos y mismas claves de interfaz en los tres idiomas.
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");

global.window = {};
require(path.join(__dirname, "..", "data", "cplant.js"));
require(path.join(__dirname, "..", "data", "pests.js"));
window.CPlantDesign = require(path.join(__dirname, "..", "design.js"));
require(path.join(__dirname, "..", "design-ui.js"));
const { createPestIndex, createUI } = require(path.join(__dirname, "..", "pests.js"));

const LANGS = ["es", "en", "fr"];

/** Lista las claves de un diccionario (anidadas con «.»), con el tipo de cada valor. */
function shape(obj, prefix = "") {
  const out = {};
  for (const [k, v] of Object.entries(obj)) {
    const key = prefix + k;
    if (v && typeof v === "object" && !Array.isArray(v)) Object.assign(out, shape(v, key + "."));
    else out[key] = Array.isArray(v) ? `array(${v.length})` : typeof v;
  }
  return out;
}

test("francés: todas las plantas tienen nombre propio y no se repite", () => {
  const plants = window.CPLANT_DATA.plants;
  for (const p of plants) assert.ok(p.fr, `planta ${p.id} sin nombre francés`);
  const sinTraducir = plants.filter(p => p.fr === p.en && p.fr !== p.es);
  // Algunos nombres coinciden de verdad en inglés y francés (Melon, Taro…); el resto sería un hueco
  assert.ok(sinTraducir.length < 10, sinTraducir.map(p => p.en).join(", "));
  const names = plants.map(p => p.fr);
  assert.strictEqual(new Set(names).size, names.length);
});

test("francés: todos los motivos de relación están traducidos", () => {
  for (const [id, t] of Object.entries(window.CPLANT_DATA.types)) {
    assert.strictEqual(t.length, 4, `tipo ${id}`);
    assert.ok(t[3], `tipo ${id} sin francés`);
  }
});

test("francés: todos los textos de las fichas de plagas están traducidos", () => {
  const missing = [];
  const walk = (o, where) => {
    if (Array.isArray(o)) o.forEach((x, i) => walk(x, `${where}[${i}]`));
    else if (o && typeof o === "object") {
      if (typeof o.es === "string" && !o.fr) missing.push(where);
      for (const [k, v] of Object.entries(o)) if (!LANGS.includes(k)) walk(v, `${where}.${k}`);
    }
  };
  for (const p of window.CPLANT_PESTS.pests) walk(p, p.id);
  assert.deepStrictEqual(missing, []);
});

test("interfaz de plagas: mismas claves en es, en y fr", () => {
  const { T } = createUI(createPestIndex(window.CPLANT_PESTS));
  for (const l of LANGS) assert.deepStrictEqual(shape(T[l]), shape(T.es), l);
});

test("interfaz de diseño: mismas claves en es, en y fr", () => {
  const T = { es: {}, en: {}, fr: {} };
  window.CPlantDesignUI.init({ el: () => null, state: {}, T, LANGS, t: k => T.es[k] });
  assert.ok(Object.keys(T.fr).length > 50);
  for (const l of LANGS) assert.deepStrictEqual(shape(T[l]), shape(T.es), l);
});
