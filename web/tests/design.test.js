// node --test web/tests/*.test.js
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");

global.window = {};
require(path.join(__dirname, "..", "data", "cplant.js"));
require(path.join(__dirname, "..", "data", "design.js"));
const { createModel } = require(path.join(__dirname, "..", "core.js"));
const D = require(path.join(__dirname, "..", "design.js"));
const base = window.CPLANT_DATA, dsg = window.CPLANT_DESIGN;
const id = en => base.plants.find(p => p.en === en).id;

function build(edits) {
  const { data, design } = D.applyEdits(base, dsg, edits || D.emptyEdits());
  return { data, design, model: createModel(data) };
}

test("datos de diseño: todo dato lleva fuente definida", () => {
  const known = { ...base.sources, ...dsg.sources };
  for (const tr of Object.values(dsg.traits)) {
    for (const [f, [, src]] of Object.entries(tr)) assert.ok(known[src], `${f}: fuente ${src}`);
  }
  for (const c of dsg.context) assert.ok(known[c.src], c.src);
});

test("ediciones: crear, modificar y borrar plantas y relaciones", () => {
  const e = D.emptyEdits();
  const nid = D.nextPlantId(e, base);
  assert.ok(nid >= D.NEW_ID_BASE);
  e.plants[nid] = { en: "Yacon", es: "Yacón", lat: "Smallanthus sonchifolius", group: "Vegetables" };
  const tom = id("Tomato"), bas = id("Basil");
  e.links[D.linkKey(tom, nid, 1)] = [tom, nid, -1, 1, "unverified", "cplant"];
  e.plants[bas] = null;   // borrar albahaca: se van también sus relaciones
  const { model } = build(e);
  assert.ok(model.plants.has(nid));
  assert.ok(!model.plants.has(bas));
  assert.ok(model.links.every(l => l.a !== bas && l.b !== bas));
  assert.ok((model.affectedBy.get(tom) || []).some(l => l.b === nid && l.s === -1));
  // el original no se toca
  assert.ok(base.plants.some(p => p.id === bas));
});

test("ediciones: exportar e importar reconcilia por nombre inglés", () => {
  const e = D.emptyEdits();
  const carrot = id("Carrot");
  e.traits[carrot] = { sun: [["full"], "mi-fuente", ""] };
  const exp = JSON.parse(JSON.stringify(D.exportEdits(e, base)));
  assert.strictEqual(exp.names[carrot], "Carrot");
  // simulamos un catálogo donde la zanahoria tiene otro id
  const moved = { ...base, plants: base.plants.map(p => p.id === carrot ? { ...p, id: 9999 } : p) };
  const imp = D.importEdits(exp, moved);
  assert.deepStrictEqual(Object.keys(imp.traits), ["9999"]);
  assert.throws(() => D.importEdits({ format: "otra" }, base));
});

test("rasgos: lectura de rangos del formulario", () => {
  assert.deepStrictEqual(D.parseTrait("range", "6..7,5"), [6, 7.5]);
  assert.deepStrictEqual(D.parseTrait("range", "2.."), [2, null]);
  assert.deepStrictEqual(D.parseTrait("range", "-4..-2"), [-4, -2]);
  assert.deepStrictEqual(D.parseTrait("range", "5-7"), [5, 7]);
  assert.deepStrictEqual(D.parseTrait("range", "30"), [30, 30]);
  assert.strictEqual(D.parseTrait("range", ""), undefined);
  assert.strictEqual(D.formatTrait("range", [2, null]), "2..");
});

test("sitio: el pH y la temporada corta excluyen o avisan; lo desconocido no excluye", () => {
  const { design } = build();
  const blue = id("Blueberry"), mel = id("Melon"), bindweed = id("Bindweed");
  assert.strictEqual(D.siteFit(design.traits, blue, { ph: 7.5 }).status, "bad");
  assert.strictEqual(D.siteFit(design.traits, blue, { ph: 5 }).status, "ok");
  assert.strictEqual(D.siteFit(design.traits, bindweed, { ph: 7.5 }).status, "unknown");
  // melón: muy sensible a la helada, 85 días + 2 semanas de espera; no cabe en 60 días sin heladas
  const short = D.siteFit(design.traits, mel, { lastFrost: "06-01", firstFrost: "07-31" });
  assert.strictEqual(short.status, "warn");
  assert.strictEqual(D.siteFit(design.traits, mel, { lastFrost: "03-15", firstFrost: "11-15" }).status, "ok");
  assert.strictEqual(D.zoneNum("8b"), 8.5);
});

test("nicho: suelo, humedad, drenaje y zonas en rango", () => {
  const { design } = build();
  const rosemary = id("Rosemary"), angelica = id("Angelica");
  // romero: no tolera arcilla (NC State), necesita drenaje
  assert.strictEqual(D.siteFit(design.traits, rosemary, { soil: "clay" }).status, "bad");
  assert.strictEqual(D.siteFit(design.traits, rosemary, { soil: "loam" }).status, "ok");
  assert.ok(D.siteFit(design.traits, rosemary, { drainage: "poor" }).reasons.some(r => r.code === "drainage"));
  // angélica: tolera suelo húmedo a ratos, así que el mal drenaje no la excluye
  assert.strictEqual(D.siteFit(design.traits, angelica, { moisture: "wet", drainage: "poor" }).status, "ok");
  // zonas 8a-10b: en 7a hace demasiado frío; en 11a avisa
  assert.strictEqual(D.siteFit(design.traits, rosemary, { zone: "7a" }).status, "bad");
  assert.strictEqual(D.siteFit(design.traits, rosemary, { zone: "11a" }).status, "warn");
  assert.deepStrictEqual(D.parseTrait("range", "..6"), [null, 6]);
});

test("calendario: ventanas relativas a la última helada", () => {
  const { design } = build();
  const tom = id("Tomato"), pea = id("Pea");
  const site = { lastFrost: "04-01", firstFrost: "11-01" };
  const L = 90;   // 1 de abril = día 90 (año no bisiesto)
  const t = D.calendar(design.traits, tom, site).windows;
  const out = t.find(w => w.kind === "out"), indoor = t.find(w => w.kind === "indoor");
  assert.strictEqual(out.from, L + 14);         // 2 semanas después de la helada
  assert.ok(out.open);                          // la fuente dice "2 o más semanas"
  assert.strictEqual(indoor.from, L + 14 - 7 * 7);   // plantón de 5-7 semanas
  const p = D.calendar(design.traits, pea, site).windows.find(w => w.kind === "out");
  assert.deepStrictEqual([p.from, p.to], [L - 28, L - 14]);
  assert.deepStrictEqual(D.calendar(design.traits, tom, {}).missing, ["lastFrost"]);
});

test("relaciones no binarias: distancia y momento", () => {
  const { model, design } = build();
  const walnut = id("Walnut"), tom = id("Tomato");
  const wl = (model.affectedBy.get(tom) || []).find(l => l.b === walnut);
  assert.ok(wl && wl.s < 0);
  const ctx = D.relationContext(design, model.types, wl);
  assert.strictEqual(ctx.range, 24);
  assert.strictEqual(ctx.timing, "both");
  // a 10 m el nogal sigue perjudicando, aunque la vecindad por defecto sea 1 m
  const plan = [{ uid: 1, plant: walnut, x: 0, y: 0 }, { uid: 2, plant: tom, x: 10, y: 0 }];
  const r = D.analysePlan(plan, { model, design, defaultRange: 1 });
  assert.ok(r.conflicts.some(c => c.from === 1 && c.to === 2 && !c.assumed));
  // una edición del usuario para el par manda sobre la regla general
  const e = D.emptyEdits();
  e.context[`${tom}:${walnut}`] = { range: 5, timing: "same", note: "", src: "yo" };
  const b = build(e);
  const r2 = D.analysePlan(plan, { model: b.model, design: b.design, defaultRange: 1 });
  assert.ok(!r2.conflicts.length);
});

test("plano: vecinos que se perjudican y marcos demasiado juntos", () => {
  const { model, design } = build();
  const fennel = id("Fennel"), bean = id("Dwarf french bean"), tom = id("Tomato");
  const plan = [
    { uid: 1, plant: fennel, x: 0, y: 0 },
    { uid: 2, plant: bean, x: 0.5, y: 0 },
    { uid: 3, plant: tom, x: 3, y: 0 },
    { uid: 4, plant: tom, x: 3.3, y: 0 },     // tomates a 30 cm, marco de 61 cm
  ];
  const r = D.analysePlan(plan, { model, design, defaultRange: 1 });
  assert.ok(r.conflicts.some(c => c.from === 1 && c.to === 2 && c.assumed));
  assert.ok(r.crowded.some(c => c.a === 3 && c.b === 4));
  const far = D.analysePlan(plan.map(p => p.uid === 2 ? { ...p, x: 2 } : p), { model, design, defaultRange: 1 });
  assert.ok(!far.conflicts.some(c => c.from === 1 && c.to === 2));
});

test("rotación: misma familia, sucesiones prohibidas y efecto sobre el cultivo siguiente", () => {
  const { model, design } = build();
  const tom = id("Tomato"), pot = id("Potato"), straw = id("Strawberry"), pea = id("Pea"), cab = id("Cabbage");
  const beds = [{ id: "b1", name: "B1", x: 0, y: 0, w: 1, h: 4 }];
  const at = (plant) => [{ uid: Math.random(), plant, x: 0.5, y: 1 }];
  let w = D.rotationCheck(beds, [
    { name: "2025", year: 2025, placements: at(pot) },
    { name: "2026", year: 2026, placements: at(tom) },
  ], 1, { model, design });
  assert.ok(w.some(x => x.code === "family" && x.family === "Solanaceae"));
  w = D.rotationCheck(beds, [
    { name: "2022", year: 2022, placements: at(pot) },
    { name: "2026", year: 2026, placements: at(tom) },
  ], 1, { model, design });
  assert.ok(!w.some(x => x.code === "family"), "4 años después ya se puede");
  w = D.rotationCheck(beds, [
    { name: "2025", year: 2025, placements: at(straw) },
    { name: "2026", year: 2026, placements: at(tom) },
  ], 1, { model, design });
  assert.ok(w.some(x => x.code === "notAfter"));
  w = D.rotationCheck(beds, [
    { name: "2025", year: 2025, placements: at(pea) },
    { name: "2026", year: 2026, placements: at(cab) },
  ], 1, { model, design });
  assert.ok(w.some(x => x.code === "carry" && x.link.s > 0), "el guisante deja nitrógeno a la col");
  assert.strictEqual(D.nextInSequence(design, [tom]), "light");
  // el usuario puede desactivar criterios y cambiar los años
  const two = [{ name: "2025", year: 2025, placements: at(pot) }, { name: "2026", year: 2026, placements: at(tom) }];
  assert.ok(!D.rotationCheck(beds, two, 1, { model, design, criteria: { family: false } }).some(x => x.code === "family"));
  const far = [{ name: "2022", year: 2022, placements: at(pot) }, { name: "2026", year: 2026, placements: at(tom) }];
  assert.ok(D.rotationCheck(beds, far, 1, { model, design, minYears: 5 }).some(x => x.code === "family"));
});

test("volcar desde el grafo: respeta marcos y separa a los que se perjudican", () => {
  const { model, design } = build();
  const fennel = id("Fennel"), bean = id("Dwarf french bean"), tom = id("Tomato"), basil = id("Basil"), carrot = id("Carrot");
  // en el grafo, todos muy juntos
  const nodes = [fennel, bean, tom, basil, carrot].map((plant, i) => ({ plant, x: 100 + i * 3, y: 100 + (i % 2) * 3 }));
  const opts = { model, design, width: 6, height: 4, beds: [], defaultRange: 1 };
  const out = D.layoutFromGraph(nodes, opts);
  assert.strictEqual(out.length, 5);
  assert.ok(out.every(p => p.x >= 0 && p.x <= 6 && p.y >= 0 && p.y <= 4));
  const placed = out.map((p, i) => ({ ...p, uid: i + 1 }));
  const r = D.analysePlan(placed, { model, design, defaultRange: 1 });
  assert.deepStrictEqual(r.crowded, [], "nadie queda dentro del marco de otro");
  assert.ok(!r.conflicts.length, "el hinojo queda a más de la vecindad de la judía");
  // es reproducible
  assert.deepStrictEqual(D.layoutFromGraph(nodes, opts), out);
  // con bancales, todas las plantas caen dentro de alguno
  const beds = [{ id: "a", x: 0.5, y: 0.5, w: 1.2, h: 3 }, { id: "b", x: 3, y: 0.5, w: 1.2, h: 3 }];
  const inBeds = D.layoutFromGraph(nodes, { ...opts, beds });
  assert.ok(inBeds.every(p => beds.some(b => D.inBed(b, p))));
  // la forma del grafo se conserva: lo que estaba a la izquierda sigue a la izquierda
  const wide = D.layoutFromGraph([{ plant: tom, x: 0, y: 0 }, { plant: carrot, x: 500, y: 0 }], opts);
  assert.ok(wide[0].x < wide[1].x);
});

test("calendario por meses: Andalucía primero, genérico después y heladas si no hay meses", () => {
  const { design } = build();
  const garlic = id("Garlic"), basil = id("Basil"), tom = id("Tomato"), kale = id("Kale"), mint = id("Mint");
  // ajo (Junta): siembra directa de la 2ª quincena de noviembre a la 1ª de enero, cruzando el año
  const g = D.monthCalendar(design, garlic, "andalucia");
  const sow = g.windows.find(w => w.kind === "out");
  assert.deepStrictEqual([sow.from, sow.to], [Math.round(21 * 365 / 24), Math.round(25 * 365 / 24)]);
  assert.strictEqual(g.src, "junta-huerto-2021");
  // la albahaca no está en la Junta: se usa el genérico
  assert.strictEqual(D.plantCalendar(design, basil, {}, "months").basis, "es");
  // por heladas, el tomate usa CSU si el sitio tiene fechas…
  assert.strictEqual(D.plantCalendar(design, tom, { lastFrost: "03-01" }, "frost").basis, "frost");
  // …y por meses usa la Junta
  assert.strictEqual(D.plantCalendar(design, tom, {}, "months").basis, "andalucia");
  // el ajo no tiene datos de CSU: en modo heladas cae al calendario por meses
  assert.strictEqual(D.plantCalendar(design, garlic, { lastFrost: "03-01" }, "frost").basis, "andalucia");
  // la berza (kale) no está en la Junta ni en Plantea: se usa la estadística del MAPA de Málaga
  const k = D.plantCalendar(design, kale, {}, "months");
  assert.strictEqual(k.basis, "malaga");
  assert.strictEqual(k.src, "mapa-malaga-2014-2016");
  // el colinabo sólo está en la tabla de UC de la costa de California (fuente extranjera, última prioridad)
  const ko = D.plantCalendar(design, id("Kohlrabi"), {}, "months");
  assert.strictEqual(ko.basis, "uc-costa");
  assert.strictEqual(ko.src, "ucmg-ventura-siembra");
  // sin datos en ninguna fuente
  const m = D.plantCalendar(design, mint, {}, "months");
  assert.ok(!m.windows.length && m.missing.includes("timing"));
  // todas las ventanas de calendario llevan una fuente definida
  for (const ws of Object.values(design.calendars)) for (const w of ws) assert.ok(dsg.sources[w.src], w.src);
});

test("calendario a mano: pasa delante de las fuentes, se quita con null y viaja en la exportación", () => {
  const mint = id("Mint"), kale = id("Kale");
  const e = D.emptyEdits();
  // hierbabuena: sin fuente; se añade plantación en marzo-abril y cosecha de mayo a octubre
  e.calendars[mint] = { windows: [{ kind: "direct", halves: [4, 5, 6, 7] }, { kind: "harvest", halves: [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] }], src: "propia", note: "mi huerto" };
  // berza: se corrige lo que da el MAPA
  e.calendars[kale] = { windows: [{ kind: "direct", halves: [16, 17, 22, 23, 0, 1] }], src: "propia", note: "" };
  let { design } = build(e);
  const m = D.plantCalendar(design, mint, {}, "months");
  assert.strictEqual(m.basis, "manual");
  assert.strictEqual(m.src, "propia");
  assert.deepStrictEqual(m.windows.map(w => w.kind), ["out", "crop"]);
  const k = D.calendarRows(design, kale);
  assert.strictEqual(k.region, "manual");
  assert.strictEqual(D.formatHalves(k.rows[0].halves), "sep1-sep2;dic1-ene2");
  // las filas de las fuentes siguen ahí, detrás
  assert.ok(design.calendars[kale].some(w => w.region === "malaga"));
  // null quita lo puesto a mano y vuelve la fuente
  e.calendars[kale] = null;
  ({ design } = build(e));
  assert.strictEqual(D.calendarRows(design, kale).region, "malaga");
  // exportar e importar conserva el calendario y lo casa por nombre
  const back = D.importEdits(JSON.parse(JSON.stringify(D.exportEdits(e, base))), base);
  assert.deepStrictEqual(back.calendars[mint], e.calendars[mint]);
  assert.strictEqual(back.calendars[kale], null);
  assert.strictEqual(D.countEdits(e).calendars, 2);
  assert.deepStrictEqual(D.mergeEdits(D.emptyEdits(), e).calendars[mint], e.calendars[mint]);
  // la fuente «propia» está definida
  assert.ok(dsg.sources.propia);
});

test("plano: una planta sin marco documentado también avisa si está demasiado junta (marco supuesto)", () => {
  const { model, design } = build();
  const tom = id("Tomato"), garlic = id("Garlic");   // el ajo no tiene marco en los datos
  const plan = [{ uid: 1, plant: tom, x: 1, y: 1 }, { uid: 2, plant: garlic, x: 1.1, y: 1 }];
  const r = D.analysePlan(plan, { model, design, defaultRange: 1 });
  const c = r.crowded.find(c => c.a === 1 && c.b === 2);
  assert.ok(c && c.assumed, "aviso marcado como supuesto");
  assert.ok(Math.abs(c.need - (0.61 + 0.3) / 2) < 1e-9);
});

test("volcar desde el grafo: una planta suelta en una esquina no arrincona al resto", () => {
  const { model, design } = build();
  const ids = ["Tomato", "Basil", "Onion", "Carrot", "Lettuce", "Garlic", "Borage", "Climbing french bean"].map(id);
  // grupo apretado abajo a la derecha y una planta sin relaciones arriba a la izquierda (como deja el grafo)
  const nodes = ids.map((plant, i) => ({ plant, x: 400 + (i % 3) * 40, y: 400 + Math.floor(i / 3) * 40 }));
  nodes.push({ plant: id("Pot marigold"), x: 0, y: 0 });
  const W = 4, H = 3;
  const out = D.layoutFromGraph(nodes, { model, design, width: W, height: H, beds: [], defaultRange: 1 });
  const grp = out.slice(0, ids.length);
  const cx = grp.reduce((a, p) => a + p.x, 0) / grp.length, cy = grp.reduce((a, p) => a + p.y, 0) / grp.length;
  assert.ok(Math.abs(cx - W / 2) < W / 4 && Math.abs(cy - H / 2) < H / 4, `grupo centrado (${cx}, ${cy})`);
  assert.ok(out[ids.length].x < cx && out[ids.length].y < cy, "la suelta sigue arriba a la izquierda");
  const placed = out.map((p, i) => ({ ...p, uid: i + 1 }));
  const r = D.analysePlan(placed, { model, design, defaultRange: 1 });
  assert.deepStrictEqual(r.crowded, [], "nadie dentro del marco de otro, tampoco con marco supuesto");
  // se reparten: la distancia media al vecino más cercano no es la de plantas pegadas
  const nn = grp.map((p, i) => Math.min(...grp.map((q, j) => (i === j ? Infinity : Math.hypot(p.x - q.x, p.y - q.y)))));
  assert.ok(nn.reduce((a, v) => a + v, 0) / nn.length > 0.25, "no amontonadas");
});
