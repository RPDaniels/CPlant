// node --test web/tests/*.test.js
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");

global.window = {};
require(path.join(__dirname, "..", "data", "cplant.js"));
require(path.join(__dirname, "..", "data", "pests.js"));
const { createModel } = require(path.join(__dirname, "..", "core.js"));
const { createPestIndex, ROLES } = require(path.join(__dirname, "..", "pests.js"));
const m = createModel(window.CPLANT_DATA);
const ix = createPestIndex(window.CPLANT_PESTS);
const id = en => [...m.plants.values()].find(p => p.en === en).id;

test("plagas: hospedantes, fuentes y métodos válidos", () => {
  assert.ok(ix.pests.length > 30);
  for (const p of ix.pests) {
    assert.ok(p.name.es && p.name.en, p.id);
    for (const h of p.hosts) assert.ok(m.plants.has(h), `${p.id}: hospedante ${h}`);
    for (const f of ["prevention", "treatment"]) {
      for (const x of p[f]) {
        assert.ok(x.src.length && x.src.every(k => ix.sources[k]), `${p.id}.${f}: fuente`);
        assert.strictEqual(typeof x.eco, "boolean");
      }
    }
    for (const [t, role] of p.links) {
      assert.ok(m.types[t], `${p.id}: tipo ${t}`);
      assert.ok(ROLES.includes(role));
    }
  }
});

test("plagas: la ficha de una planta lista las que le afectan", () => {
  const ids = ix.forPlant(id("Carrot")).map(p => p.id);
  assert.ok(ids.includes("carrot-fly"));
  assert.ok(!ix.forPlant(id("Carrot")).some(p => p.id === "club-root"));
});

test("plagas: relaciones de la BD enlazadas por papel", () => {
  const fly = ix.byId.get("carrot-fly");
  const rels = ix.relations(fly, m);
  assert.ok(rels.length > 0);
  for (const r of rels) assert.strictEqual(r.to, id("Carrot"));
  const blight = ix.relations(ix.byId.get("late-blight"), m);
  assert.ok(blight.some(r => r.role === "favours" && r.from === id("Potato") && r.to === id("Tomato")));
});

test("plagas: ecosistema con plantas que ya combaten la plaga y candidatas", () => {
  const eco = [id("Carrot"), id("Leek")];
  const fly = ix.forEcosystem(eco, m).find(r => r.pest.id === "carrot-fly");
  assert.ok(fly);
  assert.deepStrictEqual(fly.hosts, [id("Carrot")]);
  assert.ok(fly.present.some(h => h.id === id("Leek")));
  assert.ok(fly.candidates.every(h => !eco.includes(h.id)));
});

test("plagas: el filtro de confianza se respeta", () => {
  const all = ix.relations(ix.byId.get("aphids"), m).length;
  m.setMinConfidence("research");
  const strict = ix.relations(ix.byId.get("aphids"), m).length;
  m.setMinConfidence("unverified");
  assert.ok(strict <= all);
});
