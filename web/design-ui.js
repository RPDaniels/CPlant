/* CPlant — interfaz de diseño: edición del catálogo, sitio, calendario y plano.
 * La lógica está en design.js; aquí sólo se pinta y se recogen los cambios. */
(function (root) {
  "use strict";
  const D = root.CPlantDesign;

  const STR = {
    es: {
      newPlant: "+ Nueva planta", fitOnly: "Sólo plantas aptas para el sitio",
      vGraph: "Grafo", vPlan: "Plano", vCal: "Calendario", site: "Sitio", editsTab: "Cambios",
      // rasgos
      crop: "Cultivo", noTraits: "Sin datos de cultivo con fuente.", missingTraits: n => `${n} datos sin rellenar`,
      field: {
        family: "Familia", life_cycle: "Ciclo", feeder: "Exigencia", frost: "Helada",
        sun: "Insolación", soil: "Suelo", moisture: "Humedad / riego", drainage: "Drenaje", ph: "pH",
        zone: "Zonas USDA", spacing_cm: "Marco (cm)", size_cm: "Espacio adulto (cm)", depth_cm: "Profundidad (cm)", method: "Método",
        transplant_age_weeks: "Edad del plantón (sem.)", plant_out_weeks: "Siembra/plantación (sem. respecto a la última helada)",
        fall_weeks: "Siembra de otoño (sem. respecto a la primera helada)", harvest_days: "Días a cosecha",
      },
      enumv: {
        heavy: "exigente", medium: "media", light: "poco exigente", builder: "mejorante (leguminosa)",
        hardy: "resistente", "semi-hardy": "semirresistente", tender: "sensible", "very-tender": "muy sensible",
        full: "pleno sol", partial: "semisombra", shade: "sombra",
        sand: "arenoso", loam: "franco", clay: "arcilloso", organic: "rico en materia orgánica", rocky: "pedregoso",
        dry: "seco a ratos", moist: "fresco", wet: "húmedo a ratos", flooded: "encharcado",
        good: "necesita buen drenaje", poor: "malo",
        annual: "anual", biennial: "bienal", perennial: "perenne", woody: "leñosa",
        seed: "siembra directa", transplant: "plantón",
      },
      weeksRel: (a, b, ref) => b == null ? `desde ${wk(a)} ${ref}` : a === b ? `${wk(a)} ${ref}` : `de ${wk(a)} a ${wk(b)} ${ref}`,
      refLast: "de la última helada", refFirst: "de la primera helada",
      fitTitle: "Encaje con el sitio",
      fit: { ok: "apta para el sitio", warn: "con reservas", bad: "no apta para el sitio", unknown: "sin datos para comparar" },
      reason: {
        sun: r => `necesita ${r.need.map(v => STR.es.enumv[v]).join(" o ")}`,
        soil: r => `suelo ${r.need.map(v => STR.es.enumv[v]).join(", ")}`,
        moisture: r => `humedad: ${r.need.map(v => STR.es.enumv[v]).join(", ")}`,
        drainage: () => "necesita buen drenaje",
        ph: r => `pH ${rng(r.need)}`,
        zoneCold: r => `zonas USDA ${zr(r.need)}: el invierno es demasiado frío`,
        zoneWarm: r => `zonas USDA ${zr(r.need)}: puede faltarle frío invernal o sobrarle calor`,
        season: r => `necesita unos ${r.need} días sin heladas y el sitio tiene ${r.have}`,
      },
      edit: "Editar", editPlant: "Editar planta", cancel: "Cancelar", saveBtn: "Guardar", deletePlant: "Borrar planta",
      confirm: "¿Seguro? Pulsa otra vez", nameEs: "Nombre en español", nameEn: "Nombre en inglés", nameFr: "Nombre en francés", nameLat: "Nombre latino",
      group: "Grupo", value: "Valor", source: "Fuente", note: "Nota", needSource: "Falta la fuente de algún dato",
      needName: "Escribe al menos un nombre", badValue: f => `Valor no válido en «${f}»`,
      plantSaved: "Planta guardada", plantDeleted: "Planta borrada", editingNew: "Nueva planta",
      hintRange: "p. ej. 30..45", hintWeeks: "p. ej. -4..-2 (antes) o 2.. (desde)", hintList: "full;partial",
      relsOf: "Relaciones de esta planta", addRel: "+ Añadir relación", relSaved: "Relación guardada", relDeleted: "Relación borrada",
      dirOut: "Esta planta afecta a…", dirIn: "Le afecta…", other: "Otra planta", effect: "Efecto",
      eff: { 2: "beneficia mucho", 1: "beneficia", "-1": "perjudica", "-2": "perjudica mucho" },
      reasonLbl: "Motivo", newReason: "— Motivo nuevo —", reasonEn: "Motivo (inglés)", reasonEs: "Motivo (español)", reasonFr: "Motivo (francés)",
      needReason: "Escribe el motivo o elige uno de la lista", confLbl: "Confianza", unknownPlant: "Elige una planta del catálogo",
      ctxTitle: "Distancia y momento", rangeLbl: "Actúa hasta (m)", nearLbl: "Muy cerca: por debajo de (m)", nearSignLbl: "y entonces",
      timingLbl: "Cuándo", timing: { same: "mientras conviven", next: "sobre el cultivo siguiente", both: "las dos cosas" },
      ctxDefault: "vacío = distancia de vecindad del plano",
      // sitio
      siteIntro: "Datos de tu terreno. Se usan para filtrar el catálogo, calcular el calendario y avisar en el plano. Lo que dejes vacío no se comprueba.",
      siteOf: n => `Sitio del proyecto «${n}». Al guardar el ecosistema se guardan también su sitio y su plano; al cargar otro, cambian los dos.`,
      siteUnsaved: "Ecosistema sin guardar: guárdalo con un nombre para conservar este sitio y su plano como proyecto.",
      copySite: "Copiar el sitio de otro proyecto",
      lastFrost: "Última helada de primavera (fecha media)", firstFrost: "Primera helada de otoño (fecha media)",
      zone: "Zona USDA", sunLbl: "Insolación", soilLbl: "Textura del suelo", moistLbl: "Humedad del suelo (con el riego que vas a dar)",
      drainLbl: "Drenaje", phLbl: "pH del suelo",
      frostFree: n => `${n} días sin heladas`, siteEco: "Plantas del ecosistema",
      siteNote: "La zona USDA sólo mide el frío mínimo del invierno. Para las hortalizas anuales importan las fechas de helada.",
      drainGood: "bueno", drainPoor: "malo (se encharca)",
      // cambios
      editsIntro: "Los cambios se guardan en este navegador, encima del catálogo original. Expórtalos para llevarlos a otro equipo o pasarlos a la base de datos con tools/apply_web_edits.py.",
      noEdits: "Todavía no has cambiado nada.", exportEdits: "Exportar cambios", importEdits: "Importar cambios",
      discard: "Descartar todos", editsImported: "Cambios importados", editsDiscarded: "Cambios descartados",
      importErr: "El fichero no es una exportación de cambios de CPlant",
      cnt: { plants: "plantas", links: "relaciones", types: "motivos nuevos", traits: "datos de cultivo", context: "distancias y momentos", calendars: "calendarios puestos a mano" },
      created: "creada", modified: "modificada", removed: "borrada",
      sourcesTitle: "Fuentes propias", srcKey: "Clave", srcTitle: "Título", srcUrl: "URL", addSource: "Añadir fuente",
      // calendario
      calNeedSite: "El calendario se calcula a partir de las fechas medias de helada de tu sitio. Indícalas arriba (o en la pestaña Sitio).",
      calNeedOther: "Necesitan la otra fecha de helada",
      goSite: "Ir a Sitio", calEmpty: "Añade plantas al ecosistema para ver su calendario.",
      calKinds: { indoor: "semillero", out: "siembra/plantación", transplant: "trasplante", fall: "siembra de otoño", harvest: "primera cosecha", crop: "cosecha", flower: "floración", frostSrc: "CSU GardenNotes #720, respecto a las heladas del sitio" },
      calEdit: "Calendario por meses", calEditFrom: r => `Datos actuales: ${r}. Marca o desmarca quincenas para corregirlos o completarlos; se guardan como dato propio y pasan delante de las fuentes.`,
      calEditEmpty: "Sin calendario en las fuentes. Marca las quincenas (1.ª y 2.ª mitad de cada mes) para añadirlo.", calEditOwn: "puesto a mano",
      calEditSrcHint: "propia (observación tuya) o la clave de una fuente", calEditClear: "Quitar mi calendario", calEditCleared: "Se usará otra vez el de las fuentes",
      calEditHalf: (m, h) => `${m}, ${h === 0 ? "1.ª" : "2.ª"} quincena`, calEditLink: "añádelo en «Editar planta»",
      calMode: "Calendario", calModes: { months: "por meses (España)", frost: "por heladas del sitio" },
      calNoteM: {
        andalucia: "«Andalucía»: calendario para huertos escolares de la Junta de Andalucía (2021). Las fechas son orientativas y, según la fuente, varían con las temperaturas de la zona: en la costa se puede adelantar y en el interior frío hay que retrasar.",
        malaga: "«Málaga»: calendario de siembra, recolección y comercialización 2014-2016 del Ministerio de Agricultura (MAPA), provincia de Málaga. Es estadística de cultivo comercial: se marcan los meses con algún porcentaje de siembra o plantación, floración (en frutales) o recolección.",
        "andalucia-mapa": "«Andalucía (MAPA)»: el mismo calendario del MAPA, con el total de Andalucía, para cultivos que en Málaga no tienen superficie. También es estadística de cultivo comercial.",
        manual: "«Puesto a mano»: calendario añadido o corregido por ti en «Editar planta» (o en data/plant_calendar_manual.csv). Pasa delante de todas las fuentes; la fuente «propia» quiere decir observación propia, sin publicación detrás.",
        "uc-costa": "«California costa (UC)»: fuente extranjera, sólo para plantas sin calendario español. Siembra de semilla en la costa del sur de California (zonas Sunset 23-24, casi sin heladas, parecida a la costa de Málaga), según los Master Gardeners de Ventura (Universidad de California). Para plantel, adelantar 1-2 meses.",
        es: "«España»: calendario de aromáticas de Plantea, incluido en una guía del CENEAM (MITECO). No indica zona climática.",
      },
      calOpen: "la fuente sólo da el inicio", calNoData: "Sin datos de calendario en las fuentes", today: "hoy",
      calNote: "Las ventanas salen de las semanas respecto a la helada que da la fuente de cada planta. La primera cosecha suma los días a cosecha (desde el trasplante en las que van en plantón).",
      months: ["E", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"],
      // plano
      season: "Temporada", addSeason: "+ Temporada", copyPrev: "Copiar la anterior", delSeason: "Borrar temporada",
      planSize: "Terreno (m)", defRange: "Vecindad (m)", defRangeHint: "Distancia a la que se considera que dos plantas se afectan cuando la relación no tiene distancia documentada. Es una suposición tuya.",
      addBed: "+ Bancal", bedName: n => `Bancal ${n}`, delBed: "Quitar bancal", delPlant: "Quitar planta",
      fromGraph: "Volcar desde el grafo", undoFromGraph: "Deshacer volcado",
      fromGraphHint: "Coloca una planta de cada especie del ecosistema siguiendo la forma del grafo, en los bancales si los hay. Respeta los marcos y separa las que se perjudican hasta la distancia a la que actúa la relación. Sustituye lo que haya en esta temporada.",
      fromGraphDone: (n, w) => `Volcadas ${n} plantas desde el grafo.` + (w ? (w === 1 ? " Queda 1 aviso" : ` Quedan ${w} avisos`) + ": el terreno no da para cumplirlo todo." : "") + " Ajústalas arrastrando.",
      palette: "Elige una planta y haz clic en el plano para colocarla:", paletteEmpty: "Añade plantas al ecosistema para poder colocarlas.",
      showBenefits: "Mostrar beneficios", planWarnings: "Avisos del plano", noWarnings: "Sin avisos.",
      wConflict: (a, b, d, r, as) => `${a} perjudica a ${b} a ${d} m (actúa hasta ${r} m${as ? ", supuesto" : ""})`,
      wBenefit: (a, b, d) => `${a} beneficia a ${b} a ${d} m`,
      wCrowd: (a, b, d, n, x) => `${a} y ${b} están a ${d} m; su marco pide ${n} m` + (x ? " (marco supuesto de 30 cm para la que no lo tiene)" : ""),
      wNear: (a, b) => `${a} puede perjudicar a ${b} si está muy cerca (la fuente no da la distancia)`,
      rot: {
        family: w => `${w.plant} repite familia (${w.family}) en ${w.bed}: hubo ${w.prev} en ${w.season}. Espera ${w.minYears} años.`,
        notAfter: w => `${w.plant} detrás de ${w.prev} en ${w.bed} (${w.season}): ${w.rule.note}`,
        sequence: w => `${w.plant} es exigente y en ${w.bed} ya hubo otro exigente (${w.prev}, ${w.season}).`,
        carry: w => `${w.prev} (${w.season}) ${w.link.s > 0 ? "beneficia" : "perjudica"} a ${w.plant} en ${w.bed}: ${w.desc}`,
      },
      rotCriteria: "Rotación:", rotFamily: "por familia", rotYears: "años", rotYearsHint: n => `Vacío = ${n} años, lo que recomienda la fuente (WSU: 3-4 años o más)`,
      rotDemand: "por exigencia", rotNotAfter: "sucesiones desaconsejadas", rotCarry: "efecto sobre el cultivo siguiente",
      rotTitle: "Rotación", suggest: (b, g) => `${b}: según la secuencia toca un cultivo ${g}.`,
      benefitsN: n => `${n} beneficios entre vecinas`, unknownSpacing: "marco sin dato (se dibuja con 30 cm)",
      planHint: "Arrastra para mover. Supr borra lo seleccionado.",
    },
    en: {
      newPlant: "+ New plant", fitOnly: "Only plants suited to the site",
      vGraph: "Graph", vPlan: "Plan", vCal: "Calendar", site: "Site", editsTab: "Changes",
      crop: "Growing", noTraits: "No sourced growing data.", missingTraits: n => `${n} fields empty`,
      field: {
        family: "Family", life_cycle: "Life cycle", feeder: "Nutrient demand", frost: "Frost",
        sun: "Light", soil: "Soil", moisture: "Moisture / watering", drainage: "Drainage", ph: "pH",
        zone: "USDA zones", spacing_cm: "Spacing (cm)", size_cm: "Mature space (cm)", depth_cm: "Depth (cm)", method: "Method",
        transplant_age_weeks: "Transplant age (wk)", plant_out_weeks: "Plant out (wk from last frost)",
        fall_weeks: "Fall sowing (wk from first frost)", harvest_days: "Days to harvest",
      },
      enumv: {
        heavy: "heavy feeder", medium: "medium", light: "light feeder", builder: "soil builder (legume)",
        hardy: "hardy", "semi-hardy": "semi-hardy", tender: "tender", "very-tender": "very tender",
        full: "full sun", partial: "partial shade", shade: "shade",
        sand: "sandy", loam: "loam", clay: "clay", organic: "high organic matter", rocky: "shallow rocky",
        dry: "occasionally dry", moist: "moist", wet: "occasionally wet", flooded: "standing water",
        good: "needs good drainage", poor: "poor",
        annual: "annual", biennial: "biennial", perennial: "perennial", woody: "woody",
        seed: "direct seed", transplant: "transplant",
      },
      weeksRel: (a, b, ref) => b == null ? `from ${wkEn(a)} ${ref}` : a === b ? `${wkEn(a)} ${ref}` : `${wkEn(a)} to ${wkEn(b)} ${ref}`,
      refLast: "the last frost", refFirst: "the first frost",
      fitTitle: "Site suitability",
      fit: { ok: "suits the site", warn: "with caveats", bad: "doesn't suit the site", unknown: "no data to compare" },
      reason: {
        sun: r => `needs ${r.need.map(v => STR.en.enumv[v]).join(" or ")}`,
        soil: r => `${r.need.map(v => STR.en.enumv[v]).join(", ")} soil`,
        moisture: r => `moisture: ${r.need.map(v => STR.en.enumv[v]).join(", ")}`,
        drainage: () => "needs good drainage",
        ph: r => `pH ${rng(r.need)}`,
        zoneCold: r => `USDA zones ${zr(r.need)}: winter is too cold`,
        zoneWarm: r => `USDA zones ${zr(r.need)}: may lack winter chill or get too hot`,
        season: r => `needs about ${r.need} frost-free days; the site has ${r.have}`,
      },
      edit: "Edit", editPlant: "Edit plant", cancel: "Cancel", saveBtn: "Save", deletePlant: "Delete plant",
      confirm: "Sure? Click again", nameEs: "Spanish name", nameEn: "English name", nameFr: "French name", nameLat: "Latin name",
      group: "Group", value: "Value", source: "Source", note: "Note", needSource: "A value is missing its source",
      needName: "Type at least one name", badValue: f => `Invalid value in “${f}”`,
      plantSaved: "Plant saved", plantDeleted: "Plant deleted", editingNew: "New plant",
      hintRange: "e.g. 30..45", hintWeeks: "e.g. -4..-2 (before) or 2.. (from)", hintList: "full;partial",
      relsOf: "Relations of this plant", addRel: "+ Add relation", relSaved: "Relation saved", relDeleted: "Relation deleted",
      dirOut: "This plant affects…", dirIn: "It is affected by…", other: "Other plant", effect: "Effect",
      eff: { 2: "helps a lot", 1: "helps", "-1": "harms", "-2": "harms a lot" },
      reasonLbl: "Reason", newReason: "— New reason —", reasonEn: "Reason (English)", reasonEs: "Reason (Spanish)", reasonFr: "Reason (French)",
      needReason: "Type the reason or pick one from the list", confLbl: "Confidence", unknownPlant: "Pick a plant from the catalog",
      ctxTitle: "Distance and timing", rangeLbl: "Acts up to (m)", nearLbl: "Too close: below (m)", nearSignLbl: "and then",
      timingLbl: "When", timing: { same: "while growing together", next: "on the following crop", both: "both" },
      ctxDefault: "empty = the plan's neighbour distance",
      siteIntro: "Your site's data. Used to filter the catalog, compute the calendar and warn on the plan. Empty fields aren't checked.",
      siteOf: n => `Site of project “${n}”. Saving the ecosystem also saves its site and plan; loading another switches both.`,
      siteUnsaved: "Unsaved ecosystem: save it with a name to keep this site and plan as a project.",
      copySite: "Copy the site from another project",
      lastFrost: "Last spring frost (average date)", firstFrost: "First autumn frost (average date)",
      zone: "USDA zone", sunLbl: "Light", soilLbl: "Soil texture", moistLbl: "Soil moisture (with the watering you'll give)",
      drainLbl: "Drainage", phLbl: "Soil pH",
      frostFree: n => `${n} frost-free days`, siteEco: "Ecosystem plants",
      siteNote: "USDA zones only measure winter minimum temperature. For annual vegetables, frost dates matter.",
      drainGood: "good", drainPoor: "poor (waterlogs)",
      editsIntro: "Changes are stored in this browser on top of the original catalog. Export them to move them to another device or into the database with tools/apply_web_edits.py.",
      noEdits: "You haven't changed anything yet.", exportEdits: "Export changes", importEdits: "Import changes",
      discard: "Discard all", editsImported: "Changes imported", editsDiscarded: "Changes discarded",
      importErr: "This file is not a CPlant changes export",
      cnt: { plants: "plants", links: "relations", types: "new reasons", traits: "growing data", context: "distances and timings", calendars: "hand-entered calendars" },
      created: "created", modified: "modified", removed: "deleted",
      sourcesTitle: "Your sources", srcKey: "Key", srcTitle: "Title", srcUrl: "URL", addSource: "Add source",
      calNeedSite: "The calendar is computed from your site's average frost dates. Enter them above (or in the Site tab).",
      calNeedOther: "Need the other frost date",
      goSite: "Go to Site", calEmpty: "Add plants to the ecosystem to see their calendar.",
      calKinds: { indoor: "seedbed", out: "sow/plant out", transplant: "transplant", fall: "fall sowing", harvest: "first harvest", crop: "harvest", flower: "flowering", frostSrc: "CSU GardenNotes #720, relative to the site's frosts" },
      calEdit: "Monthly calendar", calEditFrom: r => `Current data: ${r}. Tick or untick half-months to correct or complete it; it is saved as your own data and takes priority over the sources.`,
      calEditEmpty: "No calendar in the sources. Tick the half-months (1st and 2nd half of each month) to add one.", calEditOwn: "entered by hand",
      calEditSrcHint: "propia (your own observation) or a source key", calEditClear: "Remove my calendar", calEditCleared: "The sources' calendar will be used again",
      calEditHalf: (m, h) => `${m}, ${h === 0 ? "1st" : "2nd"} half`, calEditLink: "add it in “Edit plant”",
      calMode: "Calendar", calModes: { months: "by month (Spain)", frost: "by the site's frosts" },
      calNoteM: {
        andalucia: "“Andalucía”: school garden calendar by the Junta de Andalucía (2021). Dates are indicative and, per the source, vary with local temperatures: earlier on the coast, later in the cold interior.",
        malaga: "“Málaga”: 2014-2016 sowing, harvest and marketing calendar by the Spanish Ministry of Agriculture (MAPA), province of Málaga. These are commercial crop statistics: months with any share of sowing or planting, flowering (fruit trees) or harvest are marked.",
        "andalucia-mapa": "“Andalucía (MAPA)”: the same MAPA calendar for the whole of Andalusia, for crops with no area in Málaga. Also commercial crop statistics.",
        manual: "“Entered by hand”: a calendar you added or corrected in “Edit plant” (or in data/plant_calendar_manual.csv). It takes priority over every source; the source “propia” means your own observation, with no publication behind it.",
        "uc-costa": "“California coast (UC)”: a foreign source, used only for plants with no Spanish calendar. Seed sowing on the southern California coast (Sunset zones 23-24, almost frost-free, similar to coastal Málaga), from the Ventura County Master Gardeners (University of California). For transplants, start 1-2 months earlier.",
        es: "“España”: herb calendar by Plantea, included in a CENEAM (MITECO) guide. It gives no climate zone.",
      },
      calOpen: "the source only gives the start", calNoData: "No calendar data in the sources", today: "today",
      calNote: "Windows come from the weeks relative to frost given by each plant's source. First harvest adds days to harvest (from transplant for transplanted crops).",
      months: ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"],
      season: "Season", addSeason: "+ Season", copyPrev: "Copy previous", delSeason: "Delete season",
      planSize: "Site (m)", defRange: "Neighbour distance (m)", defRangeHint: "Distance at which two plants are assumed to affect each other when the relation has no documented distance. This is your assumption.",
      addBed: "+ Bed", bedName: n => `Bed ${n}`, delBed: "Remove bed", delPlant: "Remove plant",
      fromGraph: "Lay out from graph", undoFromGraph: "Undo layout",
      fromGraphHint: "Places one plant of each species in the ecosystem following the shape of the graph, inside the beds if there are any. It respects spacing and keeps harmful pairs apart up to the distance the relation acts at. It replaces what this season has.",
      fromGraphDone: (n, w) => `Laid out ${n} plants from the graph.` + (w ? ` ${w} warning${w === 1 ? "" : "s"} remain${w === 1 ? "s" : ""}: the plot is too small to satisfy everything.` : "") + " Drag them to adjust.",
      palette: "Pick a plant and click on the plan to place it:", paletteEmpty: "Add plants to the ecosystem to place them.",
      showBenefits: "Show benefits", planWarnings: "Plan warnings", noWarnings: "No warnings.",
      wConflict: (a, b, d, r, as) => `${a} harms ${b} at ${d} m (acts up to ${r} m${as ? ", assumed" : ""})`,
      wBenefit: (a, b, d) => `${a} helps ${b} at ${d} m`,
      wCrowd: (a, b, d, n, x) => `${a} and ${b} are ${d} m apart; their spacing needs ${n} m` + (x ? " (30 cm assumed for the one without spacing data)" : ""),
      wNear: (a, b) => `${a} may harm ${b} if too close (the source gives no distance)`,
      rot: {
        family: w => `${w.plant} repeats a family (${w.family}) in ${w.bed}: ${w.prev} was there in ${w.season}. Wait ${w.minYears} years.`,
        notAfter: w => `${w.plant} after ${w.prev} in ${w.bed} (${w.season}): ${w.rule.note}`,
        sequence: w => `${w.plant} is a heavy feeder and ${w.bed} already had one (${w.prev}, ${w.season}).`,
        carry: w => `${w.prev} (${w.season}) ${w.link.s > 0 ? "helps" : "harms"} ${w.plant} in ${w.bed}: ${w.desc}`,
      },
      rotCriteria: "Rotation:", rotFamily: "by family", rotYears: "years", rotYearsHint: n => `Empty = ${n} years, the source's advice (WSU: 3-4 years or more)`,
      rotDemand: "by nutrient demand", rotNotAfter: "discouraged sequences", rotCarry: "effect on the next crop",
      rotTitle: "Rotation", suggest: (b, g) => `${b}: the sequence suggests a ${g} crop next.`,
      benefitsN: n => `${n} benefits between neighbours`, unknownSpacing: "no spacing data (drawn at 30 cm)",
      planHint: "Drag to move. Del removes the selection.",
    },
    fr: {
      newPlant: "+ Nouvelle plante", fitOnly: "Seulement les plantes adaptées au terrain",
      vGraph: "Graphe", vPlan: "Plan", vCal: "Calendrier", site: "Terrain", editsTab: "Modifications",
      crop: "Culture", noTraits: "Aucune donnée de culture sourcée.", missingTraits: n => `${n} champs vides`,
      field: {
        family: "Famille", life_cycle: "Cycle", feeder: "Exigence", frost: "Gel",
        sun: "Ensoleillement", soil: "Sol", moisture: "Humidité / arrosage", drainage: "Drainage", ph: "pH",
        zone: "Zones USDA", spacing_cm: "Espacement (cm)", size_cm: "Encombrement adulte (cm)", depth_cm: "Profondeur (cm)", method: "Méthode",
        transplant_age_weeks: "Âge du plant (sem.)", plant_out_weeks: "Semis/plantation (sem. par rapport à la dernière gelée)",
        fall_weeks: "Semis d'automne (sem. par rapport à la première gelée)", harvest_days: "Jours jusqu'à la récolte",
      },
      enumv: {
        heavy: "exigeante", medium: "moyenne", light: "peu exigeante", builder: "améliorante (légumineuse)",
        hardy: "rustique", "semi-hardy": "semi-rustique", tender: "sensible", "very-tender": "très sensible",
        full: "plein soleil", partial: "mi-ombre", shade: "ombre",
        sand: "sableux", loam: "limoneux", clay: "argileux", organic: "riche en matière organique", rocky: "caillouteux",
        dry: "sec par moments", moist: "frais", wet: "humide par moments", flooded: "détrempé",
        good: "demande un bon drainage", poor: "mauvais",
        annual: "annuelle", biennial: "bisannuelle", perennial: "vivace", woody: "ligneuse",
        seed: "semis direct", transplant: "plant à repiquer",
      },
      weeksRel: (a, b, ref) => b == null ? `à partir de ${wkFr(a)} ${ref}` : a === b ? `${wkFr(a)} ${ref}` : `de ${wkFr(a)} à ${wkFr(b)} ${ref}`,
      refLast: "de la dernière gelée", refFirst: "de la première gelée",
      fitTitle: "Adaptation au terrain",
      fit: { ok: "adaptée au terrain", warn: "avec réserves", bad: "non adaptée au terrain", unknown: "pas de données pour comparer" },
      reason: {
        sun: r => `demande ${r.need.map(v => STR.fr.enumv[v]).join(" ou ")}`,
        soil: r => `sol ${r.need.map(v => STR.fr.enumv[v]).join(", ")}`,
        moisture: r => `humidité : ${r.need.map(v => STR.fr.enumv[v]).join(", ")}`,
        drainage: () => "demande un bon drainage",
        ph: r => `pH ${rng(r.need)}`,
        zoneCold: r => `zones USDA ${zr(r.need)} : l'hiver est trop froid`,
        zoneWarm: r => `zones USDA ${zr(r.need)} : peut manquer de froid hivernal ou souffrir de la chaleur`,
        season: r => `demande environ ${r.need} jours sans gel et le terrain en a ${r.have}`,
      },
      edit: "Modifier", editPlant: "Modifier la plante", cancel: "Annuler", saveBtn: "Enregistrer", deletePlant: "Supprimer la plante",
      confirm: "Sûr ? Cliquez encore", nameEs: "Nom en espagnol", nameEn: "Nom en anglais", nameFr: "Nom en français", nameLat: "Nom latin",
      group: "Groupe", value: "Valeur", source: "Source", note: "Note", needSource: "Il manque la source d'une donnée",
      needName: "Saisissez au moins un nom", badValue: f => `Valeur non valide dans « ${f} »`,
      plantSaved: "Plante enregistrée", plantDeleted: "Plante supprimée", editingNew: "Nouvelle plante",
      hintRange: "ex. 30..45", hintWeeks: "ex. -4..-2 (avant) ou 2.. (à partir de)", hintList: "full;partial",
      relsOf: "Relations de cette plante", addRel: "+ Ajouter une relation", relSaved: "Relation enregistrée", relDeleted: "Relation supprimée",
      dirOut: "Cette plante agit sur…", dirIn: "Elle subit l'effet de…", other: "Autre plante", effect: "Effet",
      eff: { 2: "favorise beaucoup", 1: "favorise", "-1": "nuit", "-2": "nuit beaucoup" },
      reasonLbl: "Motif", newReason: "— Nouveau motif —", reasonEn: "Motif (anglais)", reasonEs: "Motif (espagnol)", reasonFr: "Motif (français)",
      needReason: "Saisissez le motif ou choisissez-en un dans la liste", confLbl: "Confiance", unknownPlant: "Choisissez une plante du catalogue",
      ctxTitle: "Distance et moment", rangeLbl: "Agit jusqu'à (m)", nearLbl: "Trop près : en dessous de (m)", nearSignLbl: "et alors",
      timingLbl: "Quand", timing: { same: "pendant qu'elles poussent ensemble", next: "sur la culture suivante", both: "les deux" },
      ctxDefault: "vide = distance de voisinage du plan",
      siteIntro: "Les données de votre terrain. Elles servent à filtrer le catalogue, calculer le calendrier et avertir sur le plan. Ce qui reste vide n'est pas vérifié.",
      siteOf: n => `Terrain du projet « ${n} ». Enregistrer l'écosystème enregistre aussi son terrain et son plan ; en charger un autre change les deux.`,
      siteUnsaved: "Écosystème non enregistré : enregistrez-le avec un nom pour garder ce terrain et son plan comme projet.",
      copySite: "Copier le terrain d'un autre projet",
      lastFrost: "Dernière gelée de printemps (date moyenne)", firstFrost: "Première gelée d'automne (date moyenne)",
      zone: "Zone USDA", sunLbl: "Ensoleillement", soilLbl: "Texture du sol", moistLbl: "Humidité du sol (avec l'arrosage prévu)",
      drainLbl: "Drainage", phLbl: "pH du sol",
      frostFree: n => `${n} jours sans gel`, siteEco: "Plantes de l'écosystème",
      siteNote: "La zone USDA ne mesure que le froid minimal de l'hiver. Pour les légumes annuels, ce sont les dates de gel qui comptent.",
      drainGood: "bon", drainPoor: "mauvais (se gorge d'eau)",
      editsIntro: "Les modifications sont gardées dans ce navigateur, par-dessus le catalogue d'origine. Exportez-les pour les emporter sur un autre appareil ou les verser dans la base de données avec tools/apply_web_edits.py.",
      noEdits: "Vous n'avez encore rien modifié.", exportEdits: "Exporter les modifications", importEdits: "Importer des modifications",
      discard: "Tout annuler", editsImported: "Modifications importées", editsDiscarded: "Modifications annulées",
      importErr: "Ce fichier n'est pas un export de modifications de CPlant",
      cnt: { plants: "plantes", links: "relations", types: "nouveaux motifs", traits: "données de culture", context: "distances et moments", calendars: "calendriers saisis à la main" },
      created: "créée", modified: "modifiée", removed: "supprimée",
      sourcesTitle: "Vos sources", srcKey: "Clé", srcTitle: "Titre", srcUrl: "URL", addSource: "Ajouter une source",
      calNeedSite: "Le calendrier se calcule à partir des dates moyennes de gel de votre terrain. Indiquez-les ci-dessus (ou dans l'onglet Terrain).",
      calNeedOther: "Il manque l'autre date de gel",
      goSite: "Aller au Terrain", calEmpty: "Ajoutez des plantes à l'écosystème pour voir leur calendrier.",
      calKinds: { indoor: "semis sous abri", out: "semis/plantation", transplant: "repiquage", fall: "semis d'automne", harvest: "première récolte", crop: "récolte", flower: "floraison", frostSrc: "CSU GardenNotes #720, par rapport aux gelées du terrain" },
      calEdit: "Calendrier par mois", calEditFrom: r => `Données actuelles : ${r}. Cochez ou décochez des quinzaines pour les corriger ou les compléter ; elles sont enregistrées comme données propres et passent avant les sources.`,
      calEditEmpty: "Pas de calendrier dans les sources. Cochez les quinzaines (1re et 2e moitié de chaque mois) pour en ajouter un.", calEditOwn: "saisi à la main",
      calEditSrcHint: "propia (votre observation) ou la clé d'une source", calEditClear: "Supprimer mon calendrier", calEditCleared: "Le calendrier des sources sera de nouveau utilisé",
      calEditHalf: (m, h) => `${m}, ${h === 0 ? "1re" : "2e"} quinzaine`, calEditLink: "ajoutez-le dans « Modifier la plante »",
      calMode: "Calendrier", calModes: { months: "par mois (Espagne)", frost: "selon les gelées du terrain" },
      calNoteM: {
        andalucia: "« Andalousie » : calendrier des jardins scolaires de la Junta de Andalucía (2021). Les dates sont indicatives et, selon la source, varient avec les températures locales : plus tôt sur la côte, plus tard dans l'intérieur froid.",
        malaga: "« Málaga » : calendrier des semis, récoltes et commercialisation 2014-2016 du ministère espagnol de l'Agriculture (MAPA), province de Málaga. Ce sont des statistiques de cultures commerciales : les mois avec une part de semis ou plantation, de floraison (arbres fruitiers) ou de récolte sont marqués.",
        "andalucia-mapa": "« Andalousie (MAPA) » : le même calendrier du MAPA pour toute l'Andalousie, pour les cultures sans surface à Málaga. Ce sont aussi des statistiques de cultures commerciales.",
        manual: "« Saisi à la main » : calendrier ajouté ou corrigé par vous dans « Modifier la plante » (ou dans data/plant_calendar_manual.csv). Il passe avant toutes les sources ; la source « propia » signifie une observation personnelle, sans publication derrière.",
        "uc-costa": "« Californie côte (UC) » : source étrangère, seulement pour les plantes sans calendrier espagnol. Semis sur la côte du sud de la Californie (zones Sunset 23-24, presque sans gel, proche de la côte de Málaga), d'après les Master Gardeners du comté de Ventura (Université de Californie). Pour les plants, avancer de 1 à 2 mois.",
        es: "« Espagne » : calendrier des aromatiques de Plantea, inclus dans un guide du CENEAM (MITECO). Il n'indique pas de zone climatique.",
      },
      calOpen: "la source ne donne que le début", calNoData: "Pas de données de calendrier dans les sources", today: "aujourd'hui",
      calNote: "Les périodes viennent des semaines par rapport au gel données par la source de chaque plante. La première récolte ajoute les jours jusqu'à la récolte (depuis le repiquage pour les plantes repiquées).",
      months: ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"],
      season: "Saison", addSeason: "+ Saison", copyPrev: "Copier la précédente", delSeason: "Supprimer la saison",
      planSize: "Terrain (m)", defRange: "Voisinage (m)", defRangeHint: "Distance à laquelle on considère que deux plantes agissent l'une sur l'autre quand la relation n'a pas de distance documentée. C'est votre hypothèse.",
      addBed: "+ Planche", bedName: n => `Planche ${n}`, delBed: "Retirer la planche", delPlant: "Retirer la plante",
      fromGraph: "Disposer depuis le graphe", undoFromGraph: "Annuler la disposition",
      fromGraphHint: "Place une plante de chaque espèce de l'écosystème en suivant la forme du graphe, dans les planches s'il y en a. Respecte les espacements et éloigne celles qui se nuisent jusqu'à la distance d'action de la relation. Remplace ce que contient cette saison.",
      fromGraphDone: (n, w) => `${n} plantes disposées depuis le graphe.` + (w ? (w === 1 ? " Il reste 1 avertissement" : ` Il reste ${w} avertissements`) + " : le terrain ne permet pas de tout respecter." : "") + " Ajustez-les en les faisant glisser.",
      palette: "Choisissez une plante et cliquez sur le plan pour la placer :", paletteEmpty: "Ajoutez des plantes à l'écosystème pour pouvoir les placer.",
      showBenefits: "Afficher les bénéfices", planWarnings: "Avertissements du plan", noWarnings: "Aucun avertissement.",
      wConflict: (a, b, d, r, as) => `${a} nuit à ${b} à ${d} m (agit jusqu'à ${r} m${as ? ", supposé" : ""})`,
      wBenefit: (a, b, d) => `${a} favorise ${b} à ${d} m`,
      wCrowd: (a, b, d, n, x) => `${a} et ${b} sont à ${d} m ; leur espacement demande ${n} m` + (x ? " (30 cm supposés pour celle qui n'a pas de donnée)" : ""),
      wNear: (a, b) => `${a} peut nuire à ${b} si elle est trop près (la source ne donne pas la distance)`,
      rot: {
        family: w => `${w.plant} répète une famille (${w.family}) dans ${w.bed} : il y avait ${w.prev} en ${w.season}. Attendez ${w.minYears} ans.`,
        notAfter: w => `${w.plant} après ${w.prev} dans ${w.bed} (${w.season}) : ${w.rule.note}`,
        sequence: w => `${w.plant} est exigeante et ${w.bed} a déjà eu une culture exigeante (${w.prev}, ${w.season}).`,
        carry: w => `${w.prev} (${w.season}) ${w.link.s > 0 ? "favorise" : "nuit à"} ${w.plant} dans ${w.bed} : ${w.desc}`,
      },
      rotCriteria: "Rotation :", rotFamily: "par famille", rotYears: "ans", rotYearsHint: n => `Vide = ${n} ans, ce que conseille la source (WSU : 3-4 ans ou plus)`,
      rotDemand: "par exigence", rotNotAfter: "successions déconseillées", rotCarry: "effet sur la culture suivante",
      rotTitle: "Rotation", suggest: (b, g) => `${b} : selon la séquence, c'est le tour d'une culture ${g}.`,
      benefitsN: n => `${n} bénéfices entre voisines`, unknownSpacing: "espacement inconnu (dessiné à 30 cm)",
      planHint: "Faites glisser pour déplacer. Suppr efface la sélection.",
    },
  };
  const wk = w => w === 0 ? "en la semana" : `${Math.abs(w)} sem. ${w < 0 ? "antes" : "después"}`;
  const wkEn = w => w === 0 ? "the week" : `${Math.abs(w)} wk ${w < 0 ? "before" : "after"}`;
  const wkFr = w => w === 0 ? "la semaine" : `${Math.abs(w)} sem. ${w < 0 ? "avant" : "après"}`;
  const zr = r => [r[0], r[1]].map(v => v == null ? "" : Number.isInteger(v) ? `${v}a` : `${Math.floor(v)}b`).join("–");
  const rng = r => r[0] == null ? `≤ ${r[1]}` : r[1] == null ? `≥ ${r[0]}` : r[0] === r[1] ? String(r[0]) : `${r[0]}–${r[1]}`;
  const fmt = n => (Math.round(n * 100) / 100).toLocaleString();

  function init(app) {
    const { el, state, T } = app;
    for (const lang of app.LANGS) Object.assign(T[lang], STR[lang]);
    const t = app.t;
    const $ = s => document.querySelector(s);
    const model = () => app.model, design = () => app.design;
    const pname = id => (app.model.plants.has(id) ? app.name(id) : "?");
    const sources = () => app.model.sources;

    function srcLink(key, note) {
      const [title, url] = sources()[key] || [key, ""];
      const tip = note ? `${title}\n${note}` : title;
      const attrs = app.origin ? app.origin.srcAttrs(key, tip, app.state.lang) : { class: "src", title: tip };
      return url ? el("a", { ...attrs, href: url, target: "_blank", rel: "noopener" }, key)
                 : el("span", attrs, key);
    }

    // ------------------------------------------------------------ rasgos en la ficha
    function traitText(f, v) {
      const kind = (D.TRAIT_FIELDS.find(x => x[0] === f) || [])[1];
      if (kind === "enum") return t("enumv")[v] || v;
      if (kind === "list") return v.map(x => t("enumv")[x] || x).join(", ");
      if (f === "plant_out_weeks") return t("weeksRel")(v[0], v[1], t("refLast"));
      if (f === "fall_weeks") return t("weeksRel")(v[0], v[1], t("refFirst"));
      if (f === "zone") return zr(v);
      if (kind === "range") return rng(v);
      return String(v);
    }

    function fitLine(id) {
      if (!Object.values(state.site).some(v => v !== "" && v != null)) return null;
      const f = D.siteFit(design().traits, id, state.site);
      return el("p", { class: `fit-line fit-${f.status}` }, el("b", {}, t("fit")[f.status]),
        f.reasons.length ? ": " + f.reasons.map(r => t("reason")[r.code](r)).join("; ") : "");
    }

    function plantExtras(view, id) {
      const head = view.querySelector(".plant-head");
      const tr = design().traits[id] || {};
      const box = el("div", { class: "traits" });
      box.append(el("div", { class: "row-actions" },
        el("button", { type: "button", class: "btn ghost small", onclick: () => { state.editing = id; app.renderSide(); } }, t("editPlant"))));
      const fl = fitLine(id);
      if (fl) box.append(fl);
      box.append(el("h3", {}, t("crop")));
      const filled = D.TRAIT_FIELDS.filter(([f]) => tr[f]);
      if (!filled.length) box.append(el("p", { class: "muted" }, t("noTraits")));
      else {
        box.append(el("dl", { class: "trait-list" }, filled.flatMap(([f]) => [
          el("dt", {}, t("field")[f]),
          el("dd", {}, traitText(f, tr[f][0]), " ", srcLink(tr[f][1], tr[f][2])),
        ])));
        const miss = D.TRAIT_FIELDS.length - filled.length;
        if (miss) box.append(el("p", { class: "muted small" }, t("missingTraits")(miss)));
      }
      if (head) head.after(box); else view.prepend(box);
    }

    // ------------------------------------------------------------ editor del calendario por meses
    const BASIS = { frost: "CSU", andalucia: "Andalucía", malaga: "Málaga", "andalucia-mapa": "Andalucía (MAPA)", es: "España", "uc-costa": "California costa (UC)" };
    const CAL_EDIT_KINDS = ["seedbed", "direct", "transplant", "harvest", "flower"];
    const UI_KIND = { seedbed: "indoor", direct: "out", transplant: "transplant", harvest: "crop", flower: "flower" };
    /** Rejilla de quincenas por tipo de ventana, rellena con el calendario que se usa ahora para la planta. */
    function calendarEditor(id) {
      const cur = id === "new" ? { region: null, rows: [] } : D.calendarRows(design(), id);
      const on = {};
      for (const w of cur.rows) for (const h of w.halves) on[`${w.kind}_${h}`] = true;
      const manual = cur.region === D.MANUAL ? cur.rows[0] : null;
      const months = t("months");
      const grid = el("div", { class: "cal-edit" },
        months.map(m => el("span", { class: "cal-edit-m" }, m)),
        CAL_EDIT_KINDS.flatMap(k => [
          el("span", { class: "cal-edit-k" }, el("i", { class: `cal-sw ${UI_KIND[k]}` }), t("calKinds")[UI_KIND[k]]),
          ...months.map((m, mi) => el("span", { class: "cal-edit-cell" }, [0, 1].map(hf => {
            const h = mi * 2 + hf;
            return el("input", { type: "checkbox", name: `cal_${k}_${h}`, checked: !!on[`${k}_${h}`], "aria-label": `${t("calKinds")[UI_KIND[k]]}: ${t("calEditHalf")(m, hf)}`, title: t("calEditHalf")(m, hf) });
          }))),
        ]));
      const srcName = r => r === D.MANUAL ? t("calEditOwn") : BASIS[r] || r;
      return el("div", { class: "cal-editor" },
        el("h3", {}, t("calEdit")),
        el("p", { class: "muted small" }, cur.rows.length
          ? t("calEditFrom")(`${srcName(cur.region)} · ${cur.rows[0].src}`) : t("calEditEmpty")),
        grid,
        el("div", { class: "cal-edit-src" },
          el("label", {}, t("source"), el("input", { class: "input", name: "cal_src", list: "src-keys", value: manual ? manual.src : D.MANUAL_SRC, placeholder: t("calEditSrcHint") })),
          el("label", {}, t("note"), el("input", { class: "input", name: "cal_note", value: manual ? manual.note : "" }))),
        manual ? el("div", { class: "row-actions" }, el("button", { type: "button", class: "btn ghost small", onclick: () => {
          app.commitEdits(e => { e.calendars[id] = null; });
          state.editing = null; app.select(id); app.flash(t("calEditCleared"));
        } }, t("calEditClear"))) : null);
    }
    /** Lee la rejilla: undefined si no cambia nada; si no, el valor para edits.calendars[id]. */
    function readCalendar(fd, id) {
      const cur = id === "new" ? { region: null, rows: [] } : D.calendarRows(design(), id);
      const windows = CAL_EDIT_KINDS.map(k => ({ kind: k, halves: [...Array(24).keys()].filter(h => fd.get(`cal_${k}_${h}`)) }))
        .filter(w => w.halves.length);
      const src = (fd.get("cal_src") || "").trim() || D.MANUAL_SRC, note = (fd.get("cal_note") || "").trim();
      const sig = ws => JSON.stringify(CAL_EDIT_KINDS.map(k => [...new Set(ws.filter(w => w.kind === k).flatMap(w => w.halves))].sort((a, b) => a - b)));
      const same = sig(windows) === sig(cur.rows);
      if (cur.region === D.MANUAL) {
        if (same && src === cur.rows[0].src && note === cur.rows[0].note) return undefined;
        return windows.length ? { windows, src, note } : null;
      }
      return same ? undefined : { windows, src, note };   // igual que las fuentes: no se guarda nada
    }

    // ------------------------------------------------------------ editor de plantas
    let confirmDelete = false;
    function renderPlantEditor(view, id) {
      const isNew = id === "new";
      const p = isNew ? { en: "", es: "", fr: "", lat: "", group: "" } : model().plants.get(id);
      if (!p) { state.editing = null; app.renderSide(); return; }
      const tr = isNew ? {} : (design().traits[id] || {});
      const groups = [...new Set([...Object.keys(app.GROUPS), ...[...model().plants.values()].map(x => x.group)])];
      const srcKeys = Object.keys(sources());
      const dl = el("datalist", { id: "src-keys" }, srcKeys.map(k => el("option", { value: k }, sources()[k][0])));
      const inp = (name, value, attrs) => el("input", { class: "input", name, value: value == null ? "" : value, ...attrs });
      const form = el("form", { class: "editor", onsubmit: ev => { ev.preventDefault(); savePlant(form, id); } },
        dl,
        el("h3", {}, isNew ? t("editingNew") : `${t("edit")}: ${app.pName(p)}`),
        el("label", {}, t("nameEs"), inp("es", p.es)),
        el("label", {}, t("nameEn"), inp("en", p.en)),
        el("label", {}, t("nameFr"), inp("fr", p.fr)),
        el("label", {}, t("nameLat"), inp("lat", p.lat)),
        el("label", {}, t("group"), el("select", { class: "input", name: "group" },
          groups.map(g => el("option", { value: g, selected: g === p.group }, app.groupLabel(g))))),
        el("h3", {}, t("crop")),
        el("div", { class: "trait-grid" },
          el("span", { class: "muted small" }), el("span", { class: "muted small" }, t("value")),
          el("span", { class: "muted small" }, t("source")), el("span", { class: "muted small" }, t("note")),
          D.TRAIT_FIELDS.flatMap(([f, kind, opts]) => {
            const cur = tr[f];
            const v = cur ? D.formatTrait(kind, cur[0]) : "";
            const input = kind === "enum"
              ? el("select", { class: "input", name: "v_" + f }, el("option", { value: "" }, "—"),
                  opts.map(o => el("option", { value: o, selected: o === v }, t("enumv")[o] || o)))
              : inp("v_" + f, v, { placeholder: kind === "list" ? t("hintList") : /weeks$/.test(f) && f !== "transplant_age_weeks" ? t("hintWeeks") : kind === "range" ? t("hintRange") : "" });
            return [el("span", { class: "trait-lbl" }, t("field")[f]), input,
              inp("s_" + f, cur ? cur[1] : "", { list: "src-keys", "aria-label": t("source") }),
              inp("n_" + f, cur ? cur[2] : "", { "aria-label": t("note") })];
          })),
        calendarEditor(id),
        el("p", { class: "form-error", role: "alert" }),
        el("div", { class: "row-actions" },
          el("button", { type: "submit", class: "btn" }, t("saveBtn")),
          el("button", { type: "button", class: "btn ghost", onclick: () => { state.editing = null; app.renderSide(); } }, t("cancel")),
          isNew ? null : el("button", { type: "button", class: "btn ghost danger", onclick: ev => {
            if (!confirmDelete) { confirmDelete = true; ev.target.textContent = t("confirm"); return; }
            confirmDelete = false;
            state.editing = null; state.selected = null;
            app.commitEdits(e => { e.plants[id] = null; });
            app.flash(t("plantDeleted"));
          } }, t("deletePlant"))));
      confirmDelete = false;
      view.append(form);
      if (!isNew) view.append(relationEditor(id));
    }

    function savePlant(form, id) {
      const fd = new FormData(form);
      const err = form.querySelector(".form-error");
      const names = { es: fd.get("es").trim(), en: fd.get("en").trim(), fr: fd.get("fr").trim(), lat: fd.get("lat").trim(), group: fd.get("group") };
      if (!names.es && !names.en && !names.fr) { err.textContent = t("needName"); return; }
      names.en = names.en || names.es || names.fr; names.es = names.es || names.en; names.fr = names.fr || names.en;
      const traitChanges = {};
      const cur = id === "new" ? {} : (design().traits[id] || {});
      for (const [f, kind] of D.TRAIT_FIELDS) {
        let v;
        try { v = D.parseTrait(kind, fd.get("v_" + f)); } catch (e) { err.textContent = t("badValue")(t("field")[f]); return; }
        const src = fd.get("s_" + f).trim(), note = fd.get("n_" + f).trim();
        if (v === undefined) { if (cur[f]) traitChanges[f] = null; continue; }
        if (!src) { err.textContent = t("needSource") + `: ${t("field")[f]}`; return; }
        const next = [v, src, note];
        if (!cur[f] || JSON.stringify(cur[f]) !== JSON.stringify(next)) traitChanges[f] = next;
      }
      const cal = readCalendar(fd, id);
      let newId = id;
      app.commitEdits(e => {
        if (id === "new") newId = D.nextPlantId(e, app.model.data);
        const old = id === "new" ? null : app.model.plants.get(id);
        if (!old || ["es", "en", "fr", "lat", "group"].some(k => (old[k] || "") !== names[k])) e.plants[newId] = names;
        if (Object.keys(traitChanges).length) e.traits[newId] = { ...(e.traits[newId] || {}), ...traitChanges };
        for (const [, v] of Object.entries(traitChanges)) {
          if (v && !app.model.sources[v[1]] && !e.sources[v[1]]) e.sources[v[1]] = [v[1], ""];
        }
        if (cal !== undefined) {
          e.calendars[newId] = cal;
          if (cal && !app.model.sources[cal.src] && !e.sources[cal.src]) e.sources[cal.src] = [cal.src, ""];
        }
      });
      state.editing = null;
      app.select(newId);
      app.flash(t("plantSaved"));
    }

    // ------------------------------------------------------------ editor de relaciones
    function relationEditor(id) {
      const box = el("div", { class: "rel-editor" });
      // allLinks: el editor muestra todas, no sólo las que pasan el filtro de confianza
      const all = model().allLinks.filter(l => l.a === id || l.b === id);
      const shown = all.map(l => ({ l, out: l.b === id }));
      box.append(el("h3", {}, t("relsOf"), el("span", { class: "count" }, shown.length)));
      const formSlot = el("div");
      box.append(el("div", { class: "row-actions" },
        el("button", { type: "button", class: "btn ghost small", onclick: () => openForm(null) }, t("addRel"))), formSlot);
      const ul = el("ul", { class: "edge-list", role: "list" });
      shown.sort((x, y) => (y.out - x.out) || app.byName(x.out ? x.l.a : x.l.b, y.out ? y.l.a : y.l.b));
      for (const { l, out } of shown) {
        const other = out ? l.a : l.b;
        const ctx = D.relationContext(design(), model().types, l);
        const ctxTxt = [ctx.range != null ? `≤ ${ctx.range} m` : null, ctx.timing !== "same" ? t("timing")[ctx.timing] : null].filter(Boolean).join(" · ");
        ul.append(el("li", { class: `edge ${l.s > 0 ? "good" : "bad"}` },
          el("div", { class: "edge-pair" },
            el("span", {}, out ? "→" : "←"), el("b", {}, pname(other)), el("span", { class: "muted" }, t("eff")[l.s] || l.s),
            el("span", { class: "spacer" }),
            el("button", { type: "button", class: "btn ghost small", onclick: () => openForm(l) }, t("edit")),
            el("button", { type: "button", class: "btn ghost small danger", "aria-label": t("relDeleted"), onclick: () => {
              app.commitEdits(e => { e.links[D.linkKey(l.a, l.b, l.t)] = null; });
              app.flash(t("relDeleted"));
            } }, "✕")),
          el("div", { class: "edge-desc" }, app.desc(l.t), " ", app.provenance([l]), ctxTxt ? el("span", { class: "muted" }, " · " + ctxTxt) : null)));
      }
      box.append(ul);

      function openForm(l) {
        formSlot.replaceChildren(linkForm(id, l, () => formSlot.replaceChildren()));
        formSlot.scrollIntoView({ block: "nearest" });
      }
      return box;
    }

    function linkForm(id, l, close) {
      const m = model();
      const out = l ? l.b === id : true;
      const other = l ? (out ? l.a : l.b) : null;
      const s = l ? l.s : 1;
      const ctx = l ? D.relationContext(design(), m.types, l) : {};
      const userCtx = l ? (app.edits.context[`${l.a}:${l.b}`] || null) : null;
      const plantsSorted = [...m.plants.values()].filter(p => p.id !== id).sort((a, b) => app.pName(a).localeCompare(app.pName(b), state.lang));
      const listId = "plant-names";
      const label = p => `${app.pName(p)}${p.lat ? ` (${p.lat})` : ""}`;
      const typeOpts = sign => Object.entries(m.types)
        .filter(([, v]) => (sign > 0 ? v[2] !== "Bad" : v[2] !== "Good"))
        .sort((a, b) => app.typeText(a[1]).localeCompare(app.typeText(b[1]), state.lang));
      const inp = (name, value, attrs) => el("input", { class: "input", name, value: value == null ? "" : value, ...attrs });
      const reasonSel = el("select", { class: "input", name: "type" });
      const fillReasons = sign => {
        const cur = l ? String(l.t) : "";
        reasonSel.replaceChildren(el("option", { value: "new" }, t("newReason")),
          typeOpts(sign).map(([k, v]) => el("option", { value: k, selected: k === cur }, app.typeText(v))));
        if (!l) reasonSel.value = "new";
        toggleNew();
      };
      const newBox = el("div", { class: "new-reason" },
        el("label", {}, t("reasonEs"), inp("rEs", "")), el("label", {}, t("reasonEn"), inp("rEn", "")),
        el("label", {}, t("reasonFr"), inp("rFr", "")));
      const toggleNew = () => { newBox.hidden = reasonSel.value !== "new"; };
      reasonSel.addEventListener("change", toggleNew);
      const effSel = el("select", { class: "input", name: "s", onchange: ev => fillReasons(Number(ev.target.value)) },
        [2, 1, -1, -2].map(v => el("option", { value: v, selected: v === Math.max(-2, Math.min(2, s)) }, t("eff")[v])));
      const form = el("form", { class: "editor link-form", onsubmit: ev => { ev.preventDefault(); save(); } },
        el("datalist", { id: listId }, plantsSorted.map(p => el("option", { value: label(p) }))),
        el("label", {}, el("select", { class: "input", name: "dir" },
          el("option", { value: "out", selected: out }, t("dirOut")), el("option", { value: "in", selected: !out }, t("dirIn")))),
        el("label", {}, t("other"), inp("other", other != null ? label(m.plants.get(other)) : "", { list: listId, autocomplete: "off" })),
        el("label", {}, t("effect"), effSel),
        el("label", {}, t("reasonLbl"), reasonSel), newBox,
        el("label", {}, t("confLbl"), el("select", { class: "input", name: "conf" },
          m.CONFIDENCE.map(c => el("option", { value: c, selected: c === (l ? l.conf : "unverified") }, t("conf")[c])))),
        el("label", {}, t("source"), inp("src", l ? l.src : "", { list: "src-keys" })),
        el("fieldset", {}, el("legend", {}, t("ctxTitle")),
          el("label", {}, t("rangeLbl"), inp("range", userCtx ? userCtx.range : "", { type: "number", min: "0", step: "0.1", placeholder: ctx.range != null ? String(ctx.range) : t("ctxDefault") })),
          el("label", {}, t("nearLbl"), inp("near", userCtx ? userCtx.near : "", { type: "number", min: "0", step: "0.05", placeholder: ctx.near != null ? String(ctx.near) : "" })),
          el("label", {}, t("nearSignLbl"), el("select", { class: "input", name: "nearSign" }, el("option", { value: "" }, "—"),
            [1, -1].map(v => el("option", { value: v, selected: userCtx && userCtx.nearSign === v }, t("eff")[v])))),
          el("label", {}, t("timingLbl"), el("select", { class: "input", name: "timing" },
            ["same", "next", "both"].map(v => el("option", { value: v, selected: v === (ctx.timing || "same") }, t("timing")[v]))))),
        el("p", { class: "form-error", role: "alert" }),
        el("div", { class: "row-actions" },
          el("button", { type: "submit", class: "btn" }, t("saveBtn")),
          el("button", { type: "button", class: "btn ghost", onclick: close }, t("cancel"))));
      fillReasons(s);

      function save() {
        const fd = new FormData(form);
        const err = form.querySelector(".form-error");
        const txt = fd.get("other").trim().toLowerCase();
        const op = plantsSorted.find(p => label(p).toLowerCase() === txt) ||
                   plantsSorted.find(p => [p.es, p.en, p.lat].some(x => x && x.toLowerCase() === txt));
        if (!op) { err.textContent = t("unknownPlant"); return; }
        const src = fd.get("src").trim();
        if (!src) { err.textContent = t("needSource"); return; }
        const sv = Number(fd.get("s"));
        if (fd.get("type") === "new" && !["rEs", "rEn", "rFr"].some(k => fd.get(k).trim())) { err.textContent = t("needReason"); return; }
        const isOut = fd.get("dir") === "out";
        const a = isOut ? op.id : id, b = isOut ? id : op.id;   // a = afectada, b = la que afecta
        const range = fd.get("range"), near = fd.get("near"), nearSign = fd.get("nearSign"), timing = fd.get("timing");
        app.commitEdits(e => {
          let type = fd.get("type");
          if (type === "new") {
            const es = fd.get("rEs").trim(), en = fd.get("rEn").trim(), fr = fd.get("rFr").trim();
            {
              type = String(D.nextTypeId(e, app.model.data));
              // [inglés, español, clase, francés], como los tipos del catálogo
              e.types[type] = [en || es || fr, es || en || fr, sv > 0 ? "Good" : "Bad", fr || en || es];
            }
          }
          if (l) e.links[D.linkKey(l.a, l.b, l.t)] = null;
          e.links[D.linkKey(a, b, type)] = [a, b, sv, Number(type), fd.get("conf"), src];
          if (!app.model.sources[src] && !e.sources[src]) e.sources[src] = [src, ""];
          const baseCtx = D.relationContext({ ...app.design, pairContext: {} }, app.model.types, { a, b, t: Number(type) });
          const c = {
            range: range === "" ? null : Number(range), near: near === "" ? null : Number(near),
            nearSign: nearSign === "" ? null : Number(nearSign), timing, note: "", src,
          };
          const differs = c.range != null || c.near != null || c.nearSign != null || c.timing !== baseCtx.timing;
          if (l && `${l.a}:${l.b}` !== `${a}:${b}`) delete e.context[`${l.a}:${l.b}`];
          if (differs) e.context[`${a}:${b}`] = c; else delete e.context[`${a}:${b}`];
        });
        app.flash(t("relSaved"));
      }
      return form;
    }

    function newPlant() {
      state.editing = "new";
      state.tab = "plant";
      app.renderSide();
    }

    // ------------------------------------------------------------ pestaña Sitio
    const toDate = md => md ? `2025-${md}` : "";
    const fromDate = v => v ? v.slice(5) : "";
    function renderSite(view) {
      const s = state.site;
      const upd = (k, v) => {
        if (v === "" || v == null) delete state.site[k]; else state.site[k] = v;
        app.persist(); app.renderCatalog(); app.renderAll();
      };
      const sel = (k, opts) => el("select", { class: "input", onchange: ev => upd(k, ev.target.value) },
        el("option", { value: "" }, "—"), opts.map(o => el("option", { value: o, selected: s[k] === o }, t("enumv")[o])));
      view.append(el("p", { class: "muted" }, t("siteIntro")));
      view.append(el("p", { class: "small" }, state.ecoName ? t("siteOf")(state.ecoName) : t("siteUnsaved")));
      const withSite = Object.entries(state.saved).filter(([n, v]) => !Array.isArray(v) && v.site && Object.keys(v.site).length && n !== state.ecoName);
      if (withSite.length) {
        view.append(el("label", { class: "editor" }, t("copySite"), el("select", { class: "input", onchange: ev => {
          const v = state.saved[ev.target.value];
          if (v) { state.site = { ...v.site }; app.persist(); app.renderAll(); }
        } }, el("option", { value: "" }, "—"), withSite.map(([n]) => el("option", { value: n }, n)))));
      }
      const form = el("div", { class: "editor" },
        el("label", {}, t("lastFrost"), el("input", { class: "input", type: "date", value: toDate(s.lastFrost), onchange: ev => upd("lastFrost", fromDate(ev.target.value)) })),
        el("label", {}, t("firstFrost"), el("input", { class: "input", type: "date", value: toDate(s.firstFrost), onchange: ev => upd("firstFrost", fromDate(ev.target.value)) })),
        el("label", {}, t("sunLbl"), sel("sun", ["full", "partial", "shade"])),
        el("label", {}, t("soilLbl"), sel("soil", ["sand", "loam", "clay", "organic", "rocky"])),
        el("label", {}, t("moistLbl"), sel("moisture", ["dry", "moist", "wet", "flooded"])),
        el("label", {}, t("drainLbl"), el("select", { class: "input", onchange: ev => upd("drainage", ev.target.value) },
          el("option", { value: "" }, "—"), ["good", "poor"].map(o => el("option", { value: o, selected: s.drainage === o }, t(o === "good" ? "drainGood" : "drainPoor"))))),
        el("label", {}, t("phLbl"), el("input", { class: "input", type: "number", min: "3", max: "10", step: "0.1", value: s.ph == null ? "" : s.ph,
          onchange: ev => upd("ph", ev.target.value === "" ? "" : Number(ev.target.value)) })),
        el("label", {}, t("zone"), el("input", { class: "input", value: s.zone || "", placeholder: "8b", onchange: ev => upd("zone", ev.target.value.trim()) })));
      view.append(form);
      const free = D.frostFreeDays(s);
      if (free != null) view.append(el("p", {}, el("b", {}, t("frostFree")(free))));
      view.append(el("p", { class: "muted small" }, t("siteNote")));
      if (!state.members.length) return;
      view.append(el("h3", {}, t("siteEco")));
      const ul = el("ul", { class: "rel-list", role: "list" });
      for (const id of [...state.members].sort(app.byName)) {
        const f = D.siteFit(design().traits, id, s);
        ul.append(el("li", { class: `fit-item fit-${f.status}` },
          el("button", { type: "button", class: "link-btn", onclick: () => app.select(id) }, pname(id)), " ",
          el("span", { class: "fit-tag" }, t("fit")[f.status]),
          f.reasons.length ? el("div", { class: "muted small" }, f.reasons.map(r => t("reason")[r.code](r)).join("; ")) : null));
      }
      view.append(ul);
    }

    // ------------------------------------------------------------ pestaña Cambios
    let confirmDiscard = false;
    function renderEdits(view) {
      const e = app.edits;
      const c = D.countEdits(e);
      view.append(el("p", { class: "muted" }, t("editsIntro")));
      const total = Object.values(c).reduce((a, b) => a + b, 0);
      if (!total) view.append(el("p", {}, t("noEdits")));
      else view.append(el("ul", { class: "counts" }, Object.entries(c).filter(([, n]) => n).map(([k, n]) => el("li", {}, el("b", {}, String(n)), " ", t("cnt")[k]))));
      const file = el("input", { type: "file", accept: "application/json,.json", onchange: ev => {
        const f = ev.target.files[0]; ev.target.value = "";
        if (!f) return;
        f.text().then(txt => {
          const imp = D.importEdits(txt, app.model.baseData);
          app.replaceEdits(D.mergeEdits(app.edits, imp));
          app.flash(t("editsImported"));
        }).catch(() => app.flash(t("importErr")));
      } });
      view.append(el("div", { class: "row-actions" },
        el("button", { type: "button", class: "btn ghost small", disabled: !total, onclick: () => {
          const blob = new Blob([JSON.stringify(D.exportEdits(e, app.model.baseData), null, 2)], { type: "application/json" });
          const a = el("a", { href: URL.createObjectURL(blob), download: "cplant-cambios.json" });
          document.body.append(a); a.click(); a.remove();
          setTimeout(() => URL.revokeObjectURL(a.href), 1000);
        } }, t("exportEdits")),
        el("label", { class: "btn ghost small file-btn" }, el("span", {}, t("importEdits")), file),
        el("button", { type: "button", class: "btn ghost small danger", disabled: !total, onclick: ev => {
          if (!confirmDiscard) { confirmDiscard = true; ev.target.textContent = t("confirm"); return; }
          confirmDiscard = false;
          app.replaceEdits(D.emptyEdits());
          app.flash(t("editsDiscarded"));
        } }, t("discard"))));
      confirmDiscard = false;

      // detalle de plantas cambiadas
      const base = new Map(app.model.baseData.plants.map(p => [p.id, p]));
      const pl = Object.entries(e.plants);
      if (pl.length) {
        view.append(el("h3", {}, t("cnt").plants));
        view.append(el("ul", { class: "rel-list" }, pl.map(([id, v]) => {
          const n = v ? app.pName(v) : app.pName(base.get(Number(id)) || {});
          const kind = v === null ? "removed" : base.has(Number(id)) ? "modified" : "created";
          return el("li", {}, v ? el("button", { type: "button", class: "link-btn", onclick: () => app.select(Number(id)) }, n) : el("s", {}, n),
            " ", el("span", { class: "muted" }, t(kind)));
        })));
      }
      const lk = Object.entries(e.links);
      if (lk.length) {
        view.append(el("h3", {}, t("cnt").links));
        const nm = id => app.model.plants.has(id) ? app.name(id) : (app.pName(base.get(id) || {}) || "?");
        view.append(el("ul", { class: "rel-list" }, lk.map(([k, v]) => {
          const [a, b, ty] = k.split(":").map(Number);
          const baseHas = app.model.baseData.links.some(x => x[0] === a && x[1] === b && x[3] === ty);
          const kind = v === null ? "removed" : baseHas ? "modified" : "created";
          return el("li", {}, `${nm(b)} → ${nm(a)}`, " ", el("span", { class: "muted" }, t(kind)));
        })));
      }

      // fuentes propias
      view.append(el("h3", {}, t("sourcesTitle")));
      const own = Object.entries(e.sources);
      if (own.length) view.append(el("ul", { class: "rel-list" }, own.map(([k, [ti, u]]) =>
        el("li", {}, el("b", {}, k), ": ", u ? el("a", { href: u, target: "_blank", rel: "noopener" }, ti) : ti))));
      const sf = el("form", { class: "editor inline", onsubmit: ev => {
        ev.preventDefault();
        const fd = new FormData(sf);
        const k = fd.get("k").trim();
        if (!k) return;
        app.commitEdits(x => { x.sources[k] = [fd.get("ti").trim() || k, fd.get("u").trim()]; });
      } },
        el("input", { class: "input", name: "k", placeholder: t("srcKey"), required: true }),
        el("input", { class: "input", name: "ti", placeholder: t("srcTitle") }),
        el("input", { class: "input", name: "u", type: "url", placeholder: t("srcUrl") }),
        el("button", { type: "submit", class: "btn ghost small" }, t("addSource")));
      view.append(sf);
    }

    // ------------------------------------------------------------ calendario
    function renderCalendar(box) {
      box.replaceChildren();
      if (!state.members.length) { box.append(el("p", { class: "muted pad" }, t("calEmpty"))); return; }
      const s = state.site;
      // las fechas de helada del sitio, a mano: sin ellas no hay calendario
      const updSite = (k, v) => {
        if (v) state.site[k] = v; else delete state.site[k];
        app.persist(); app.renderCatalog(); app.renderAll();
      };
      const dateIn = k => el("input", { class: "input small", type: "date", value: toDate(s[k]), onchange: ev => updSite(k, fromDate(ev.target.value)) });
      // modo: por meses (fuentes españolas) o por las heladas del sitio (CSU, Colorado)
      const mode = s.calMode || (s.lastFrost || s.firstFrost ? "frost" : "months");
      box.append(el("div", { class: "plan-bar" },
        el("label", {}, t("calMode"), el("select", { class: "input small", onchange: ev => updSite("calMode", ev.target.value) },
          ["months", "frost"].map(m => el("option", { value: m, selected: m === mode }, t("calModes")[m])))),
        mode === "frost" ? el("label", {}, t("lastFrost"), dateIn("lastFrost")) : null,
        mode === "frost" ? el("label", {}, t("firstFrost"), dateIn("firstFrost")) : null));
      if (mode === "frost" && !s.lastFrost && !s.firstFrost) box.append(el("p", { class: "cal-need" }, t("calNeedSite")));
      const rows = [], nodata = [], needSite = [], used = new Set(), kinds = new Set();
      for (const id of [...state.members].sort(app.byName)) {
        const c = D.plantCalendar(design(), id, s, mode);
        if (c.windows.length) {
          rows.push([id, c]); used.add(c.basis);
          for (const w of c.windows) kinds.add(w.kind + (w.open ? " open" : ""));
        } else if (c.missing.includes("timing")) nodata.push(id);
        else needSite.push(id);
      }
      const KIND_ORDER = ["indoor", "out", "transplant", "fall", "harvest", "crop", "flower"];
      const legend = el("div", { class: "cal-legend" },
        KIND_ORDER.filter(k => [...kinds].some(x => x.split(" ")[0] === k)).map(k =>
          el("span", {}, el("i", { class: `cal-sw ${k}` }), t("calKinds")[k])),
        [...kinds].some(k => k.endsWith(" open")) ? el("span", {}, el("i", { class: "cal-sw out open" }), t("calOpen")) : null);
      const months = el("div", { class: "cal-row cal-head" }, el("span", { class: "cal-name" }),
        el("div", { class: "cal-bar" }, t("months").map((m, i) => el("span", { class: "cal-month", style: `left:${(i / 12) * 100}%` }, m))));
      const now = new Date();
      const todayDoy = Math.round((Date.UTC(2025, now.getMonth(), now.getDate()) - Date.UTC(2025, 0, 1)) / 864e5);
      const table = el("div", { class: "cal" }, months);
      for (const [id, c] of rows) {
        const ws = c.windows, monthly = c.basis !== "frost";
        const bar = el("div", { class: "cal-bar" + (monthly ? " lanes" : "") });
        for (let i = 1; i < 12; i++) bar.append(el("i", { class: "cal-grid", style: `left:${(i / 12) * 100}%` }));
        for (const w of ws) {
          for (const [a, b] of wrap(w.from, w.to)) {
            bar.append(el("span", { class: `cal-win ${w.kind}${w.open ? " open" : ""}${monthly ? " lane-" + KIND_ORDER.indexOf(w.kind) : ""}`,
              style: `left:${(a / 365) * 100}%;width:${Math.max(0.6, ((b - a) / 365) * 100)}%`,
              title: `${t("calKinds")[w.kind]}: ${dayLabel(w.from)} – ${dayLabel(w.to)}${w.open ? ` (${t("calOpen")})` : ""}` }));
          }
        }
        bar.append(el("i", { class: "cal-today", style: `left:${(todayDoy / 365) * 100}%`, title: t("today") }));
        const srcTitle = c.src ? (model().sources[c.src] || [c.src])[0] : t("calKinds").frostSrc;
        table.append(el("div", { class: "cal-row" },
          el("button", { type: "button", class: "cal-name link-btn", title: `${pname(id)} · ${srcTitle}${c.note ? ". " + c.note : ""}`, onclick: () => app.select(id) },
            pname(id), " ", el("span", { class: "cal-basis" + (c.basis === mode || (mode === "months" && c.basis !== "frost") ? "" : " other") }, (c.basis === D.MANUAL ? t("calEditOwn") : BASIS[c.basis] || c.basis))), bar));
      }
      if (rows.length) box.append(legend, table);
      if (needSite.length && (s.lastFrost || s.firstFrost)) box.append(el("p", { class: "muted small pad" }, `${t("calNeedOther")}: ${needSite.map(pname).join(", ")}`));
      if (nodata.length) box.append(el("p", { class: "muted small pad" }, `${t("calNoData")} (${t("calEditLink")}): `,
        nodata.flatMap((id, i) => [i ? ", " : "", el("button", { type: "button", class: "link-btn", onclick: () => { app.select(id); state.editing = id; app.renderSide(); } }, pname(id))])));
      if (used.has("frost")) box.append(el("p", { class: "muted small pad" }, t("calNote")));
      for (const b of ["manual", "andalucia", "malaga", "andalucia-mapa", "es", "uc-costa"]) if (used.has(b)) box.append(el("p", { class: "muted small pad" }, t("calNoteM")[b]));
    }
    function wrap(a, b) {
      const out = [];
      let x = ((a % 365) + 365) % 365, len = b - a;
      while (len > 0) {
        const seg = Math.min(len, 365 - x);
        out.push([x, x + seg]);
        len -= seg; x = 0;
      }
      return out;
    }
    function dayLabel(d) {
      const dt = new Date(Date.UTC(2025, 0, 1) + (((d % 365) + 365) % 365) * 864e5);
      return dt.toLocaleDateString(state.lang, { day: "numeric", month: "short", timeZone: "UTC" });
    }

    // ------------------------------------------------------------ plano
    const NS = "http://www.w3.org/2000/svg";
    const sv = (tag, attrs, ...kids) => {
      const n = document.createElementNS(NS, tag);
      for (const [k, v] of Object.entries(attrs || {})) if (v != null) n.setAttribute(k, v);
      for (const c of kids) if (c != null) n.append(c);
      return n;
    };
    const planUi = { tool: null, sel: null, showBenefits: false };
    const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const DEFAULT_R = 0.15;

    /** Criterios de rotación del plano (se guardan con el plano, así cada proyecto tiene los suyos). */
    function rotCfg() {
      const p = state.plan;
      p.rotation = { family: true, years: null, demand: true, notAfter: true, carry: true, ...(p.rotation || {}) };
      return p.rotation;
    }
    function season() { const p = state.plan; p.current = Math.min(Math.max(0, p.current), p.seasons.length - 1); return p.seasons[p.current]; }
    function savePlan() { app.persist(); }

    function renderPlan(box) {
      box.replaceChildren();
      const p = state.plan, cur = season();
      const num = (value, onchange, attrs) => el("input", { class: "input tiny", type: "number", value, onchange: ev => onchange(Number(ev.target.value)), ...attrs });

      // barra 1: temporadas y terreno
      const seasonSel = el("select", { class: "input small", onchange: ev => { p.current = Number(ev.target.value); planUi.sel = null; savePlan(); renderPlan(box); } },
        p.seasons.map((s, i) => el("option", { value: i, selected: i === p.current }, s.name)));
      const bar1 = el("div", { class: "plan-bar" },
        el("label", {}, t("season"), seasonSel),
        el("button", { type: "button", class: "btn ghost small", onclick: () => {
          const last = p.seasons[p.seasons.length - 1];
          const year = (last.year || new Date().getFullYear()) + 1;
          p.seasons.push({ name: String(year), year, placements: [] });
          p.current = p.seasons.length - 1; savePlan(); renderPlan(box);
        } }, t("addSeason")),
        p.current > 0 ? el("button", { type: "button", class: "btn ghost small", onclick: () => {
          cur.placements = p.seasons[p.current - 1].placements.map(x => ({ ...x, uid: uid() }));
          savePlan(); renderPlan(box);
        } }, t("copyPrev")) : null,
        p.seasons.length > 1 ? el("button", { type: "button", class: "btn ghost small danger", onclick: () => {
          p.seasons.splice(p.current, 1); p.current = Math.max(0, p.current - 1); savePlan(); renderPlan(box);
        } }, t("delSeason")) : null,
        el("span", { class: "spacer" }),
        el("label", {}, t("planSize"), num(p.width, v => { if (v > 0) { p.width = v; savePlan(); renderPlan(box); } }, { min: "1", step: "0.5" }),
          "×", num(p.height, v => { if (v > 0) { p.height = v; savePlan(); renderPlan(box); } }, { min: "1", step: "0.5" })),
        el("label", { title: t("defRangeHint") }, t("defRange"), num(p.defaultRange, v => { if (v >= 0) { p.defaultRange = v; savePlan(); renderPlan(box); } }, { min: "0", step: "0.1" })));

      // barra 2: paleta
      const pal = el("div", { class: "plan-palette" });
      if (!state.members.length) pal.append(el("span", { class: "muted" }, t("paletteEmpty")));
      else {
        pal.append(el("span", { class: "muted small" }, t("palette")));
        for (const id of [...state.members].sort(app.byName)) {
          pal.append(el("button", { type: "button", class: "chip pal" + (planUi.tool === id ? " on" : ""), "aria-pressed": String(planUi.tool === id),
            onclick: () => { planUi.tool = planUi.tool === id ? null : id; renderPlan(box); } },
            el("img", { src: app.imgSrc(id), alt: "", class: "pal-img", onerror: ev => { ev.target.src = app.PLACEHOLDER; } }), pname(id)));
        }
      }
      const bar2 = el("div", { class: "plan-bar" },
        el("button", { type: "button", class: "btn small", title: t("fromGraphHint"), disabled: !state.members.length, onclick: () => fromGraph(box) }, t("fromGraph")),
        planUi.undo && planUi.undo.season === cur ? el("button", { type: "button", class: "btn ghost small", onclick: () => {
          cur.placements = planUi.undo.placements; planUi.undo = null; planUi.sel = null; savePlan(); renderPlan(box);
        } }, t("undoFromGraph")) : null,
        el("button", { type: "button", class: "btn ghost small", onclick: () => {
          const n = p.beds.length + 1;
          const w = Math.min(1.2, p.width), h = Math.min(4, p.height);
          const x = Math.min(p.width - w, 0.5 + (n - 1) * (w + 0.6)) || 0;
          p.beds.push({ id: uid(), name: t("bedName")(n), x: Math.max(0, x), y: Math.min(0.5, p.height - h), w, h });
          savePlan(); renderPlan(box);
        } }, t("addBed")),
        selectionTools(box),
        el("label", { class: "check" }, el("input", { type: "checkbox", checked: planUi.showBenefits,
          onchange: ev => { planUi.showBenefits = ev.target.checked; renderPlan(box); } }), " ", t("showBenefits")));

      // análisis
      const res = D.analysePlan(cur.placements, { model: model(), design: design(), defaultRange: p.defaultRange });
      const rc = rotCfg();
      const rot = D.rotationCheck(p.beds, p.seasons, p.current, { model: model(), design: design(), minYears: rc.years, criteria: rc });

      const svg = drawPlan(box, res);
      // barra 3: criterios de rotación que elige el usuario
      const rc2 = rotCfg();
      const chk = (k, label) => el("label", { class: "check" }, el("input", { type: "checkbox", checked: rc2[k],
        onchange: ev => { rc2[k] = ev.target.checked; savePlan(); renderPlan(box); } }), " ", label);
      const srcYears = design().rules.minYears ? design().rules.minYears.value : "";
      const bar3 = el("div", { class: "plan-bar" }, el("span", { class: "muted" }, t("rotCriteria")),
        chk("family", t("rotFamily")),
        el("label", { title: t("rotYearsHint")(srcYears) }, t("rotYears"), el("input", { class: "input tiny", type: "number", min: "1", max: "10", step: "1",
          value: rc2.years == null ? "" : rc2.years, placeholder: String(srcYears),
          onchange: ev => { rc2.years = ev.target.value === "" ? null : Number(ev.target.value); savePlan(); renderPlan(box); } })),
        chk("demand", t("rotDemand")), chk("notAfter", t("rotNotAfter")), chk("carry", t("rotCarry")));
      box.append(bar1, bar2, bar3, pal, el("div", { class: "plan-wrap" }, svg), el("p", { class: "muted small" }, t("planHint")), planWarnings(res, rot, cur));
    }

    /** Vuelca las posiciones del grafo a la temporada actual (se puede deshacer). */
    function fromGraph(box) {
      const p = state.plan, cur = season();
      const nodes = app.graphPositions();
      if (!nodes.length) return;
      const out = D.layoutFromGraph(nodes, { model: model(), design: design(), width: p.width, height: p.height, beds: p.beds, defaultRange: p.defaultRange });
      planUi.undo = { season: cur, placements: cur.placements };
      cur.placements = out.map(x => ({ uid: uid(), ...x }));
      planUi.sel = null; planUi.tool = null;
      savePlan(); renderPlan(box);
      const res = D.analysePlan(cur.placements, { model: model(), design: design(), defaultRange: p.defaultRange });
      app.flash(t("fromGraphDone")(out.length, res.conflicts.length + res.crowded.length));
    }

    function selectionTools(box) {
      const p = state.plan, cur = season();
      if (!planUi.sel) return null;
      if (planUi.sel.kind === "bed") {
        const bed = p.beds.find(b => b.id === planUi.sel.id);
        if (!bed) return null;
        return el("span", { class: "sel-tools" },
          el("input", { class: "input small", value: bed.name, "aria-label": "nombre", onchange: ev => { bed.name = ev.target.value; savePlan(); renderPlan(box); } }),
          el("input", { class: "input tiny", type: "number", min: "0.2", step: "0.1", value: bed.w, onchange: ev => { bed.w = Math.max(0.2, Number(ev.target.value)); savePlan(); renderPlan(box); } }),
          "×",
          el("input", { class: "input tiny", type: "number", min: "0.2", step: "0.1", value: bed.h, onchange: ev => { bed.h = Math.max(0.2, Number(ev.target.value)); savePlan(); renderPlan(box); } }),
          el("button", { type: "button", class: "btn ghost small danger", onclick: () => { p.beds = p.beds.filter(b => b !== bed); planUi.sel = null; savePlan(); renderPlan(box); } }, t("delBed")));
      }
      const pl = cur.placements.find(x => x.uid === planUi.sel.id);
      if (!pl) return null;
      return el("span", { class: "sel-tools" }, el("b", {}, pname(pl.plant)),
        el("button", { type: "button", class: "btn ghost small danger", onclick: () => removeSel(box) }, t("delPlant")));
    }
    function removeSel(box) {
      const p = state.plan, cur = season();
      if (!planUi.sel) return;
      if (planUi.sel.kind === "bed") p.beds = p.beds.filter(b => b.id !== planUi.sel.id);
      else cur.placements = cur.placements.filter(x => x.uid !== planUi.sel.id);
      planUi.sel = null; savePlan(); renderPlan(box);
    }

    function drawPlan(box, res) {
      const p = state.plan, cur = season();
      const W = p.width, H = p.height;
      const svg = sv("svg", { class: "plan", viewBox: `-0.3 -0.3 ${W + 0.6} ${H + 0.6}`, role: "img", tabindex: "0", "aria-label": t("vPlan") });
      svg.addEventListener("keydown", ev => { if (ev.key === "Delete" || ev.key === "Backspace") { ev.preventDefault(); removeSel(box); } });
      const g = sv("g");
      g.append(sv("rect", { x: 0, y: 0, width: W, height: H, class: "plan-ground" }));
      for (let x = 0; x <= W + 1e-9; x += 0.5) g.append(sv("line", { x1: x, y1: 0, x2: x, y2: H, class: Math.abs(x % 1) < 1e-9 ? "plan-grid major" : "plan-grid" }));
      for (let y = 0; y <= H + 1e-9; y += 0.5) g.append(sv("line", { x1: 0, y1: y, x2: W, y2: y, class: Math.abs(y % 1) < 1e-9 ? "plan-grid major" : "plan-grid" }));
      for (let x = 0; x <= W; x++) { const tx = sv("text", { x, y: -0.08, class: "plan-axis" }); tx.textContent = x; g.append(tx); }
      for (let y = 1; y <= H; y++) { const tx = sv("text", { x: -0.1, y: y + 0.05, class: "plan-axis end" }); tx.textContent = y; g.append(tx); }
      svg.append(g);

      const toPt = ev => {
        const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
        return pt.matrixTransform(svg.getScreenCTM().inverse());
      };
      // colocar plantas
      svg.addEventListener("click", ev => {
        if (ev.target.closest(".plan-item")) return;
        if (ev.target.closest(".plan-bed") && planUi.tool == null) return;
        if (planUi.tool == null) { if (planUi.sel) { planUi.sel = null; renderPlan(box); } return; }
        const q = toPt(ev);
        if (q.x < 0 || q.y < 0 || q.x > W || q.y > H) return;
        const item = { uid: uid(), plant: planUi.tool, x: round(q.x), y: round(q.y) };
        cur.placements.push(item);
        planUi.sel = { kind: "plant", id: item.uid };
        savePlan(); renderPlan(box);
      });

      for (const bed of p.beds) {
        const bg = sv("g", { class: "plan-bed" + (planUi.sel && planUi.sel.id === bed.id ? " selected" : "") });
        bg.append(sv("rect", { x: bed.x, y: bed.y, width: bed.w, height: bed.h, rx: 0.05 }));
        const lb = sv("text", { x: bed.x + 0.06, y: bed.y + 0.2, class: "plan-bed-label" }); lb.textContent = bed.name;
        bg.append(lb);
        drag(bg, svg, toPt, bed, () => ({ kind: "bed", id: bed.id }), box, (o, dx, dy) => {
          o.x = clamp(round(o.ox + dx), 0, W - o.w); o.y = clamp(round(o.oy + dy), 0, H - o.h);
          bg.firstChild.setAttribute("x", o.x); bg.firstChild.setAttribute("y", o.y);
          lb.setAttribute("x", o.x + 0.06); lb.setAttribute("y", o.y + 0.2);
        });
        svg.append(bg);
      }

      const byUid = new Map(cur.placements.map(x => [x.uid, x]));
      const lines = sv("g", { class: "plan-lines" });
      const line = (a, b, cls, title) => {
        const A = byUid.get(a), B = byUid.get(b);
        const ln = sv("line", { x1: A.x, y1: A.y, x2: B.x, y2: B.y, class: cls });
        const tt = sv("title"); tt.textContent = title; ln.append(tt);
        lines.append(ln);
      };
      const nm = uidv => pname(byUid.get(uidv).plant);
      for (const c of res.conflicts) line(c.from, c.to, "pl-bad" + (c.assumed ? " assumed" : ""), t("wConflict")(nm(c.from), nm(c.to), fmt(c.d), fmt(c.range), c.assumed));
      if (planUi.showBenefits) for (const c of res.benefits) line(c.from, c.to, "pl-good", t("wBenefit")(nm(c.from), nm(c.to), fmt(c.d)));
      for (const c of res.crowded) line(c.a, c.b, "pl-crowd", t("wCrowd")(nm(c.a), nm(c.b), fmt(c.d), fmt(c.need), c.assumed));
      const crowdedSet = new Set(res.crowded.flatMap(c => [c.a, c.b]));
      const badSet = new Set(res.conflicts.flatMap(c => [c.from, c.to]));

      const items = sv("g");
      for (const it of cur.placements) {
        // el mismo marco que usa analysePlan: el documentado o, si no hay, el espacio adulto mínimo
        const sp0 = D.val(design().traits, it.plant, "spacing_cm") || D.val(design().traits, it.plant, "size_cm");
        const sp = sp0 && sp0[0] != null ? sp0 : null;
        const r = sp ? sp[0] / 200 : DEFAULT_R;
        const ig = sv("g", { class: "plan-item" + (planUi.sel && planUi.sel.id === it.uid ? " selected" : "") + (badSet.has(it.uid) ? " bad" : "") + (crowdedSet.has(it.uid) ? " crowd" : ""),
          transform: `translate(${it.x},${it.y})` });
        ig.append(sv("circle", { r, class: "plan-spacing" + (sp ? "" : " unknown") }));
        const ir = Math.min(0.18, Math.max(0.08, r * 0.8));
        ig.append(sv("image", { href: app.imgSrc(it.plant), x: -ir, y: -ir, width: ir * 2, height: ir * 2 }));
        const tt = sv("title"); tt.textContent = pname(it.plant) + (sp ? ` · ${rng(sp)} cm` : ` · ${t("unknownSpacing")}`); ig.append(tt);
        drag(ig, svg, toPt, it, () => ({ kind: "plant", id: it.uid }), box, (o, dx, dy) => {
          o.x = clamp(round(o.ox + dx), 0, W); o.y = clamp(round(o.oy + dy), 0, H);
          ig.setAttribute("transform", `translate(${o.x},${o.y})`);
        });
        items.append(ig);
      }
      svg.append(lines, items);
      return svg;
    }
    const round = v => Math.round(v * 100) / 100;
    const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

    function drag(node, svg, toPt, obj, selOf, box, move) {
      let start = null, moved = false;
      // con una planta elegida en la paleta, un clic sobre un bancal coloca la planta en vez de moverlo
      const passThrough = () => selOf().kind === "bed" && planUi.tool != null;
      node.addEventListener("pointerdown", ev => {
        if (passThrough()) return;
        ev.stopPropagation(); ev.preventDefault();
        node.setPointerCapture(ev.pointerId);
        const q = toPt(ev);
        start = { x: q.x, y: q.y }; moved = false;
        obj.ox = obj.x; obj.oy = obj.y;
      });
      node.addEventListener("pointermove", ev => {
        if (!start) return;
        const q = toPt(ev);
        const dx = q.x - start.x, dy = q.y - start.y;
        if (!moved && Math.hypot(dx, dy) < 0.03) return;
        moved = true;
        move(obj, dx, dy);
      });
      const end = () => {
        if (!start) return;
        start = null;
        delete obj.ox; delete obj.oy;
        planUi.sel = selOf();
        savePlan(); renderPlan(box);
        const s = box.querySelector("svg.plan"); if (s) s.focus({ preventScroll: true });
      };
      node.addEventListener("pointerup", end);
      node.addEventListener("pointercancel", end);
      node.addEventListener("click", ev => { if (!passThrough()) ev.stopPropagation(); });
    }

    function planWarnings(res, rot, cur) {
      const byUid = new Map(cur.placements.map(x => [x.uid, x]));
      const nm = u => pname(byUid.get(u).plant);
      const bedName = id => (state.plan.beds.find(b => b.id === id) || {}).name || "?";
      const box = el("div", { class: "plan-warnings" }, el("h3", {}, t("planWarnings")));
      const items = [];
      const seen = new Set();
      for (const c of res.conflicts) {
        const k = `${c.from}>${c.to}`; if (seen.has(k)) continue; seen.add(k);
        items.push(el("li", { class: "edge bad" + (c.assumed ? " unknown" : "") }, t("wConflict")(nm(c.from), nm(c.to), fmt(c.d), fmt(c.range), c.assumed),
          el("div", { class: "edge-desc" }, app.desc(c.link.t), " ", app.provenance([c.link]), c.ctx.note ? el("span", { class: "muted" }, " · " + c.ctx.note) : null)));
      }
      for (const c of res.nearRisk) items.push(el("li", { class: "edge mixed" }, t("wNear")(nm(c.from), nm(c.to))));
      for (const c of res.crowded) items.push(el("li", { class: "edge mixed" }, t("wCrowd")(nm(c.a), nm(c.b), fmt(c.d), fmt(c.need), c.assumed)));
      if (res.benefits.length) items.push(el("li", { class: "edge good" }, t("benefitsN")(new Set(res.benefits.map(b => `${b.from}>${b.to}`)).size)));
      box.append(items.length ? el("ul", { class: "edge-list" }, items) : el("p", { class: "muted" }, t("noWarnings")));

      if (state.plan.seasons.length > 1 || rot.length) {
        box.append(el("h3", {}, t("rotTitle")));
        const r = rot.map(w => el("li", { class: `edge ${w.code === "carry" && w.link.s > 0 ? "good" : "bad"}` },
          t("rot")[w.code]({ ...w, plant: pname(w.plant), prev: pname(w.prev), bed: bedName(w.bed), desc: w.link ? app.desc(w.link.t) : "" }),
          " ", w.rule ? srcLink(w.rule.src, w.rule.note) : w.code === "family" && design().rules.minYears ? srcLink(design().rules.minYears.src, design().rules.minYears.note) : null));
        // sugerencias por bancal a partir de la temporada anterior
        const prevS = state.plan.seasons[state.plan.current - 1];
        if (prevS && rotCfg().demand) {
          for (const bed of state.plan.beds) {
            const prevPlants = prevS.placements.filter(x => D.inBed(bed, x)).map(x => x.plant);
            const g = D.nextInSequence(design(), prevPlants);
            if (g) r.push(el("li", { class: "edge" }, t("suggest")(bed.name, t("enumv")[g]), " ", srcLink(design().rules.sequence.src, design().rules.sequence.note)));
          }
        }
        box.append(r.length ? el("ul", { class: "edge-list" }, r) : el("p", { class: "muted" }, t("noWarnings")));
      }
      return box;
    }

    return {
      sideViews: { site: renderSite, edits: renderEdits },
      renderPlan, renderCalendar, newPlant, plantExtras, renderPlantEditor,
    };
  }

  root.CPlantDesignUI = { init };
})(typeof window !== "undefined" ? window : globalThis);
