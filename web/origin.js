/* CPlant — origen de los datos: qué tipo de fuente respalda cada dato y si el texto que se
 * muestra está en el idioma de la fuente o es una traducción hecha por Claude.
 *
 * Los tipos salen de data/fuentes_tipo.csv (lo exporta web/tools/export_design_data.py a
 * window.CPLANT_DESIGN.sourceMeta = {clave: [tipo, idioma]}):
 *   oficial      administración pública u organismo intergubernamental (MAPA, Junta, EPPO, FAO…)
 *   academica    universidad, servicio de extensión universitario o artículo científico
 *   divulgacion  sociedad hortícola, enciclopedia, revista o asociación (RHS, Wikipedia…)
 *   sin-fuente   sin documento que lo respalde (dataset original de CPlant, uso común)
 * idioma es el de la fuente: es, en o multi (da el dato en varios idiomas, francés incluido).
 */
(function (root) {
  "use strict";

  const TIPOS = ["oficial", "academica", "divulgacion", "sin-fuente"];

  const T = {
    es: {
      tipo: { oficial: "oficial", academica: "académica", divulgacion: "divulgación", "sin-fuente": "sin fuente" },
      tipoTip: {
        oficial: "Fuente oficial: administración pública u organismo intergubernamental",
        academica: "Fuente académica: universidad, servicio de extensión agraria o artículo científico",
        divulgacion: "Fuente de divulgación: sociedad hortícola, enciclopedia, revista o asociación",
        "sin-fuente": "Sin documento que lo respalde",
      },
      translated: "traducido por Claude",
      translatedTip: from => `La fuente está en ${from}; este texto es una traducción de Claude, no de la fuente`,
      langName: { es: "español", en: "inglés", fr: "francés" },
      summary: "Los textos resumen las fuentes citadas con otras palabras; no son citas literales.",
      legend: "Fuentes:",
      frName: "Nombre francés",
      frSrc: { "eppo-gd": "EPPO", "dlr-rlp-145": "lista DLR Rheinpfalz", "uso-comun": "uso común, sin fuente" },
      motifsFr: "",
    },
    en: {
      tipo: { oficial: "official", academica: "academic", divulgacion: "popular", "sin-fuente": "no source" },
      tipoTip: {
        oficial: "Official source: public administration or intergovernmental body",
        academica: "Academic source: university, extension service or scientific paper",
        divulgacion: "Popular source: horticultural society, encyclopaedia, magazine or association",
        "sin-fuente": "No document backs it",
      },
      translated: "translated by Claude",
      translatedTip: from => `The source is in ${from}; this text is Claude's translation, not the source's`,
      langName: { es: "Spanish", en: "English", fr: "French" },
      summary: "Texts summarise the cited sources in other words; they are not literal quotes.",
      legend: "Sources:",
      frName: "French name",
      frSrc: { "eppo-gd": "EPPO", "dlr-rlp-145": "DLR Rheinpfalz list", "uso-comun": "common usage, no source" },
      motifsFr: "",
    },
    fr: {
      tipo: { oficial: "officielle", academica: "académique", divulgacion: "vulgarisation", "sin-fuente": "sans source" },
      tipoTip: {
        oficial: "Source officielle : administration publique ou organisme intergouvernemental",
        academica: "Source académique : université, service de vulgarisation agricole ou article scientifique",
        divulgacion: "Source de vulgarisation : société horticole, encyclopédie, revue ou association",
        "sin-fuente": "Aucun document ne l'appuie",
      },
      translated: "traduit par Claude",
      translatedTip: from => `La source est en ${from} ; ce texte est une traduction de Claude, pas de la source`,
      langName: { es: "espagnol", en: "anglais", fr: "français" },
      summary: "Les textes résument les sources citées avec d'autres mots ; ce ne sont pas des citations.",
      legend: "Sources :",
      frName: "Nom français",
      frSrc: { "eppo-gd": "OEPP (EPPO)", "dlr-rlp-145": "liste DLR Rheinpfalz", "uso-comun": "usage courant, sans source" },
      motifsFr: "Les motifs des relations sont traduits de l'anglais par Claude.",
    },
  };

  function create(meta) {
    meta = meta || {};
    const tipo = key => (meta[key] && TIPOS.includes(meta[key][0]) ? meta[key][0] : null);
    const idioma = key => (meta[key] ? meta[key][1] || "" : "");

    /** Idiomas de las fuentes de un dato, o null si ninguna está clasificada. */
    function sourceLangs(keys) {
      const langs = (keys || []).map(idioma).filter(Boolean);
      return langs.length ? [...new Set(langs)] : null;
    }

    /** true si el texto en `lang` no puede venir de ninguna de sus fuentes sin traducir. */
    function isTranslated(keys, lang) {
      const langs = sourceLangs(keys);
      return !!langs && !langs.includes(lang) && !langs.includes("multi");
    }

    /** Clase y título de un enlace a una fuente, según su tipo. */
    function srcAttrs(key, title, lang) {
      const tp = tipo(key);
      const L = T[lang] || T.es;
      return {
        class: "src" + (tp ? ` tipo-${tp}` : ""),
        title: tp ? `${title}\n${L.tipoTip[tp]}` : title,
      };
    }

    /** Insignia «traducido por Claude» para un texto, o null si está en el idioma de la fuente. */
    function translatedBadge(el, keys, lang) {
      if (!isTranslated(keys, lang)) return null;
      const L = T[lang] || T.es;
      const from = sourceLangs(keys).map(l => L.langName[l] || l).join(" / ");
      return el("span", { class: "orig-tr", title: L.translatedTip(from) }, L.translated);
    }

    /** Leyenda de los tipos de fuente. */
    function legend(el, lang) {
      const L = T[lang] || T.es;
      return el("p", { class: "muted small orig-legend" }, L.legend, " ",
        TIPOS.map(tp => el("span", { class: `src tipo-${tp}`, title: L.tipoTip[tp] }, L.tipo[tp])),
        " · ", el("span", { class: "orig-tr" }, L.translated));
    }

    const L = lang => T[lang] || T.es;

    return { tipo, idioma, sourceLangs, isTranslated, srcAttrs, translatedBadge, legend, L };
  }

  const exported = { create, TIPOS, T };
  if (typeof module !== "undefined" && module.exports) module.exports = exported;
  else root.CPlantOrigin = exported;
})(typeof window !== "undefined" ? window : globalThis);
