/* CPlant — lógica sin interfaz (se puede probar con Node: ver tests/core.test.js).
 *
 * Convención de los datos (igual que la BD original): una relación
 *   [a, b, fuerza, tipo]  significa  "la planta b afecta a la planta a".
 * Fuerza > 0 beneficia, < 0 perjudica.
 */
(function (root) {
  "use strict";

  const UNKNOWN_TYPE_TEXT = "Unknown advantage";

  function createModel(data) {
    const plants = new Map(data.plants.map(p => [p.id, p]));
    const types = data.types;
    const unknownTypes = new Set(
      Object.keys(types).filter(k => types[k][0] === UNKNOWN_TYPE_TEXT).map(Number));

    const links = data.links.map(([a, b, s, t]) => ({ a, b, s, t, unknown: unknownTypes.has(t) }));
    const affectedBy = new Map();  // a -> relaciones que recibe a
    const affects = new Map();     // b -> relaciones que ejerce b
    // Para las recomendaciones, si un par está repetido gana la última relación
    // (mismo criterio que la versión de escritorio).
    const pairLast = new Map();
    for (const l of links) {
      push(affectedBy, l.a, l);
      push(affects, l.b, l);
      pairLast.set(l.a + ":" + l.b, l.s);
    }

    function push(m, k, v) {
      const arr = m.get(k);
      if (arr) arr.push(v); else m.set(k, [v]);
    }

    /** Relaciones entre miembros del ecosistema, agrupadas por par dirigido. */
    function ecosystemEdges(memberIds) {
      const members = new Set(memberIds);
      const byPair = new Map();
      for (const id of members) {
        for (const l of affectedBy.get(id) || []) {
          if (!members.has(l.b) || l.a === l.b) continue;
          const key = l.b + ">" + l.a;
          const e = byPair.get(key) || { from: l.b, to: l.a, links: [] };
          e.links.push(l);
          byPair.set(key, e);
        }
      }
      for (const e of byPair.values()) {
        const pos = e.links.some(l => l.s > 0), neg = e.links.some(l => l.s < 0);
        e.kind = pos && neg ? "mixed" : pos ? "good" : "bad";
        e.unknown = e.links.every(l => l.unknown);
        e.strength = Math.max(...e.links.map(l => Math.abs(l.s)));
      }
      return [...byPair.values()];
    }

    /** Efectos de cada candidato sobre los miembros: Map(candidato -> [{on, s}]). */
    function effectsOnMembers(members) {
      const out = new Map();
      for (const id of members) {
        const seen = new Set();
        for (const l of affectedBy.get(id) || []) {
          if (seen.has(l.b)) continue;
          seen.add(l.b);
          push(out, l.b, { on: id, s: pairLast.get(id + ":" + l.b) });
        }
      }
      return out;
    }

    /**
     * Recomendaciones (beneficia al menos a un miembro y no perjudica a ninguno)
     * y amenazas (perjudica al menos a uno). Mismo criterio que la versión de
     * escritorio, más dos datos que aquélla no mostraba:
     *  - score: cuántos miembros beneficia (para ordenar)
     *  - harmedBy: miembros del ecosistema que perjudicarían al candidato
     *    (la relación inversa, que la versión original ignoraba)
     */
    function recommendations(memberIds) {
      const members = new Set(memberIds);
      const good = [], bad = [];
      for (const [cand, effects] of effectsOnMembers(members)) {
        if (members.has(cand) || !plants.has(cand)) continue;
        const helps = effects.filter(e => e.s > 0).map(e => e.on);
        const harms = effects.filter(e => e.s < 0).map(e => e.on);
        const harmedBy = (affectedBy.get(cand) || [])
          .filter(l => members.has(l.b) && l.s < 0).map(l => l.b);
        const item = { id: cand, helps, harms, harmedBy: [...new Set(harmedBy)],
                       score: helps.length - harms.length };
        if (harms.length) bad.push(item);
        else if (helps.length) good.push(item);
      }
      good.sort((x, y) => (x.harmedBy.length - y.harmedBy.length) || (y.score - x.score) || x.id - y.id);
      bad.sort((x, y) => (y.harms.length - x.harms.length) || x.id - y.id);
      return { good, bad };
    }

    /** Estado de cada planta del catálogo respecto al ecosistema. */
    function catalogStatus(memberIds) {
      const status = new Map();
      if (!memberIds.length) return status;
      const { good, bad } = recommendations(memberIds);
      for (const g of good) status.set(g.id, "good");
      for (const b of bad) status.set(b.id, "bad");
      for (const id of memberIds) status.set(id, "member");
      return status;
    }

    function summary(memberIds) {
      const edges = ecosystemEdges(memberIds);
      const count = k => edges.filter(e => e.kind === k).length;
      const linked = new Set(edges.flatMap(e => [e.from, e.to]));
      return {
        edges,
        good: count("good"), bad: count("bad"), mixed: count("mixed"),
        unknown: edges.filter(e => e.unknown).length,
        isolated: memberIds.filter(id => !linked.has(id)),
      };
    }

    return {
      plants, types, links, affectedBy, affects,
      ecosystemEdges, recommendations, catalogStatus, summary,
      examples: data.examples || [],
    };
  }

  const api = { createModel };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.CPlantCore = api;
})(typeof window !== "undefined" ? window : globalThis);
