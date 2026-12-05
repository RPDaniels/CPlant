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
  // Cada diferencia con la BD original está explicada en docs/relaciones_cambios.csv: por ejemplo,
  // Cucumber, Squash y Marrow dejan de ser amenaza porque su perjuicio al tomate no se sostenía
  // (mildiu) o las fuentes dicen lo contrario, y Apricot porque sólo era la copia inversa de otra.
  // Con las plantas mediterráneas (tools/add_plants.py): alfalfa y altramuz pasan a amenaza y
  // cantueso y orégano a recomendados (Wikipedia).
  assert.deepStrictEqual(bad.map(r => en(r.id)).sort(), ["Alfalfa", "Angelica", "Anise", "Aubergine", "Beet", "Broad bean",
    "Broccoli", "Brussels sprouts", "Cabbage", "Caraway", "Cauliflower", "Clover", "Dill", "Dwarf french bean",
    "Fennel", "Florence fennel", "Globe artichoke", "Kale", "Kohlrabi", "Lettuce", "Lovage", "Marjoram", "Pea",
    "Potato", "Rue", "Runner bean", "Soya bean", "Sweetcorn,Maize", "Tansy", "Walnut", "White lupin", "Wormwood"]);
  assert.strictEqual(good.length, 43);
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

test("plantas mediterráneas: presentes y con relaciones documentadas", () => {
  assert.ok(![...m.plants.values()].some(p => p.en === "Citrus fruits"));
  for (const n of ["Olive", "Almond", "Orange", "Lemon", "Avocado", "Cherimoya", "Mango", "Prickly pear"]) id(n);
  const vetch = window.CPLANT_DATA.links.find(l => l[0] === id("Olive") && l[1] === id("Common vetch"));
  assert.deepStrictEqual(vetch.slice(2), [2, vetch[3], "extension", "junta-olivar-leguminosas"]);
  // todas con fuente; sólo pueden ser «unverified» las heredadas de «Citrus fruits» (dataset original)
  const nuevas = new Set(["Olive", "Almond", "Pomegranate", "Carob", "Loquat", "Pistachio", "Orange", "Lemon", "Chickpea",
    "Lentil", "Sweet potato", "Cardoon", "Caper", "Tiger nut", "Common vetch", "White lupin", "Alfalfa", "Pot marigold",
    "Sweet alyssum", "Oregano", "Cotton lavender", "French lavender", "Mastic", "White broom", "Myrtle",
    "Strawberry tree", "Mediterranean buckthorn", "Prickly pear", "Avocado", "Cherimoya", "Mango"].map(id));
  for (const l of window.CPLANT_DATA.links.filter(l => nuevas.has(l[0]) || nuevas.has(l[1]))) {
    assert.ok(l[5]);
    if (l[4] === "unverified") assert.strictEqual(l[5], "cplant");
  }
});
