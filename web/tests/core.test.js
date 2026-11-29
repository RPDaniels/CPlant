// node --test web/tests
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
  const { bad } = m.recommendations(eco);
  // Calculado con la versión de escritorio original (numpy) sobre la misma BD
  assert.deepStrictEqual(bad.map(r => en(r.id)).sort(), ["Angelica", "Anise", "Apricot", "Asparagus",
    "Aubergine", "Broad bean", "Broccoli", "Brussels sprouts", "Cabbage", "Caraway", "Cauliflower", "Clover",
    "Cucumber", "Dill", "Dwarf french bean", "Fennel", "Florence fennel", "Globe artichoke", "Kale", "Kohlrabi",
    "Lovage", "Marjoram", "Marrow, courgette", "Melon", "Parsley", "Pea", "Potato", "Pumpkin", "Rue",
    "Runner bean", "Soya bean", "Squash", "Strawberry", "Tansy", "Walnut", "Watermelon", "Wormwood"]);
  assert.strictEqual(m.recommendations(eco).good.length, 42);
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
  // En la BD hay pares con una relación positiva y otra negativa: se marcan como "mixed"
  const dup = m.links.find(l => m.links.some(o => o !== l && o.a === l.a && o.b === l.b && Math.sign(o.s) !== Math.sign(l.s)));
  const edges = m.ecosystemEdges([dup.a, dup.b]);
  assert.strictEqual(edges.find(e => e.from === dup.b && e.to === dup.a).kind, "mixed");
});

test("catálogo: estado de cada planta", () => {
  const eco = [id("Tomato")];
  const st = m.catalogStatus(eco);
  assert.strictEqual(st.get(id("Tomato")), "member");
  assert.strictEqual(m.catalogStatus([]).size, 0);
});
