// node --test web/tests/*.test.js
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");

global.window = {};
require(path.join(__dirname, "..", "data", "cplant.js"));
const { createModel } = require(path.join(__dirname, "..", "core.js"));
const m = createModel(window.CPLANT_DATA);
const id = en => [...m.plants.values()].find(p => p.en === en).id;
const en = i => m.plants.get(i).en;

test("datos: sin relaciones huérfanas y nombres en español únicos", () => {
  for (const l of m.links) assert.ok(m.plants.has(l.a) && m.plants.has(l.b) && m.types[l.t]);
  const es = [...m.plants.values()].map(p => p.es);
  assert.strictEqual(new Set(es).size, es.length);
});

test("recomendaciones: mismo criterio que la versión de escritorio", () => {
  const eco = [id("Tomato"), id("Carrot")];
  const { good, bad } = m.recommendations(eco);
  assert.ok(good.length && bad.length);
  const effects = c => m.links.filter(l => eco.includes(l.a) && l.b === c).map(l => l.s);
  for (const g of good) {
    assert.ok(!eco.includes(g.id));
    assert.ok(g.helps.length > 0 && g.harms.length === 0);
  }
  for (const b of bad) assert.ok(effects(b.id).some(s => s < 0));
});

test("recomendaciones: resultado conocido para «Tomato friends»", () => {
  const eco = window.CPLANT_DATA.examples.find(e => e.name === "Tomato friends").plants;
  const { good, bad } = m.recommendations(eco);
  // Mismo resultado que el algoritmo original de escritorio (numpy) sobre la BD revisada.
  // Cambios respecto a la BD original explicados en docs/relaciones_cambios.csv, por ejemplo:
  // sale Parsley (contradicción resuelta a +1); entran Beet y Sweetcorn (relaciones nuevas);
  // salen Melon y Watermelon ("favorece el mildiu" borrado), Asparagus y Strawberry (signo
  // corregido por fuente) y entra Lettuce (Wikipedia: lechuga y apio, a evitar).
  assert.deepStrictEqual(bad.map(r => en(r.id)).sort(), ["Angelica", "Anise", "Apricot", "Aubergine", "Beet",
    "Broad bean", "Broccoli", "Brussels sprouts", "Cabbage", "Caraway", "Cauliflower", "Clover", "Cucumber", "Dill",
    "Dwarf french bean", "Fennel", "Florence fennel", "Globe artichoke", "Kale", "Kohlrabi", "Lettuce", "Lovage",
    "Marjoram", "Marrow, courgette", "Pea", "Potato", "Pumpkin", "Rue", "Runner bean", "Soya bean", "Squash",
    "Sweetcorn,Maize", "Tansy", "Walnut", "Wormwood"]);
  assert.strictEqual(good.length, 48);
});

test("recomendaciones: criterio sobre datos sintéticos", () => {
  const syn = createModel({
    plants: [1, 2, 3, 4].map(i => ({ id: i, en: "P" + i, es: "P" + i, lat: "", group: "" })),
    types: { 1: ["Good", "Bueno", "Good"], 2: ["Bad", "Malo", "Bad"] },
    // [afectada, afecta, fuerza, tipo, confianza, fuente]
    links: [[1, 3, 1, 1, "research", "x"], [2, 3, 1, 1], [1, 4, 1, 1], [2, 4, -1, 2], [3, 1, -1, 2]],
  });
  const r = syn.recommendations([1, 2]);
  assert.deepStrictEqual(r.good.map(g => g.id), [3]);
  assert.deepStrictEqual(r.good[0].harmedBy, [1]);
  assert.deepStrictEqual(r.bad.map(b => b.id), [4]);
  syn.setMinConfidence("research");                  // sólo queda 3 -> 1
  assert.deepStrictEqual(syn.recommendations([1, 2]).good.map(g => [g.id, g.helps]), [[3, [1]]]);
  assert.strictEqual(syn.recommendations([1, 2]).bad.length, 0);
  assert.strictEqual(syn.allLinks[1].conf, "unverified");
});

test("recomendaciones: avisa si un miembro perjudica al candidato", () => {
  // Una recomendada que se ve perjudicada por algún miembro debe listarlo en harmedBy
  for (const ex of window.CPLANT_DATA.examples) {
    for (const r of m.recommendations(ex.plants).good) {
      for (const h of r.harmedBy) {
        assert.ok(m.links.some(l => l.a === r.id && l.b === h && l.s < 0));
      }
    }
  }
});

test("grafo: relaciones sólo entre miembros y pares mixtos detectados", () => {
  const eco = [id("Basil"), id("Rue"), id("Sage")];
  for (const e of m.ecosystemEdges(eco)) assert.ok(eco.includes(e.from) && eco.includes(e.to));
  const syn = createModel({
    plants: [1, 2].map(i => ({ id: i, en: "P" + i, es: "P" + i, lat: "", group: "" })),
    types: { 1: ["Good", "Bueno", "Good"], 2: ["Bad", "Malo", "Bad"] },
    links: [[1, 2, 1, 1, "traditional"], [1, 2, -1, 2, "extension"]],
  });
  const [e] = syn.ecosystemEdges([1, 2]);
  assert.strictEqual(e.kind, "mixed");
  assert.strictEqual(e.conf, "extension");
});

test("datos revisados: sin contradicciones ni pares repetidos, con procedencia", () => {
  const pairs = new Map();
  for (const l of m.allLinks) {
    const k = l.a + ":" + l.b;
    assert.ok(!pairs.has(k), `par repetido ${en(l.b)} -> ${en(l.a)}`);
    pairs.set(k, l);
    assert.ok(m.CONFIDENCE.includes(l.conf));
    assert.ok(m.sources[l.src], `fuente desconocida ${l.src}`);
    // Sólo el dataset original puede quedar sin verificar; lo citado de extensión o investigación tiene URL
    if (l.conf === "unverified") assert.strictEqual(l.src, "cplant");
    if (l.conf === "extension" || l.conf === "research") assert.ok(m.sources[l.src][1].startsWith("https://"));
  }
  for (const lv of m.CONFIDENCE) {
    m.setMinConfidence(lv);
    assert.ok(m.links.every(l => m.CONFIDENCE.indexOf(l.conf) >= m.CONFIDENCE.indexOf(lv)));
  }
  m.setMinConfidence("unverified");
  assert.strictEqual(m.links.length, m.allLinks.length);
});

test("catálogo: estado de cada planta", () => {
  const eco = [id("Tomato")];
  const st = m.catalogStatus(eco);
  assert.strictEqual(st.get(id("Tomato")), "member");
  assert.strictEqual(m.catalogStatus([]).size, 0);
});
