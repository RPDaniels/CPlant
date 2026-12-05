"""Añade a data/plagas.json las plagas y hospedantes de las plantas mediterráneas y subtropicales.

    python tools/add_pests_mediterranean.py

Es idempotente: una ficha nueva sólo se añade si su id no existe, y un hospedante, una fuente o
una medida sólo se añaden si no están ya. Cada dato cita la guía de donde sale.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "plagas.json")

SOURCES = {
    "mapa-gip-citricos": {
        "title": "MAPA, Guía de Gestión Integrada de Plagas: Cítricos (2022)",
        "url": "https://servicio.mapama.gob.es/es/agricultura/temas/sanidad-vegetal/guiagipcitricos_vers2_tcm30-57942.pdf"},
    "mapa-gip-chirimoyo": {
        "title": "MAPA, Guía de Gestión Integrada de Plagas: Chirimoyo (2019), con el IHSM La Mayora",
        "url": "https://ihsmsubtropicals.uma.es/downloads/Annona%20cherimola/PDFs/guia%20chirimoyo%20plagas.pdf"},
    "mapa-gip-pistacho": {
        "title": "MAPA, Guía de Gestión Integrada de Plagas: Pistacho (2024)",
        "url": "https://servicio.mapa.gob.es/es/agricultura/temas/sanidad-vegetal/pistachoactualizacion_metadatos_protegida_tcm30-444529.pdf"},
    "junta-mosca-olivo": {
        "title": "Junta de Andalucía, RAIF: Recomendaciones para el control de la mosca del olivo (2025)",
        "url": "https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2023/09/"
               "Recomendaciones-para-la-mosca-del-olivo-24-10-2025.pdf"},
    "ugr-dactylopius": {
        "title": "Serrano-Montes, J. L. et al. Dactylopius opuntiae vs. Opuntia ficus-indica en España. Anales de Geografía de la UCM 38(1), 2018",
        "url": "https://revistas.ucm.es/index.php/AGUC/article/download/60474/4564456547375"},
    "miteco-opuntia": {
        "title": "Sanz Elorza, M. Opuntia ficus-indica, en Atlas de las Plantas Alóctonas Invasoras en España (MITECO)",
        "url": "https://www.miteco.gob.es/content/dam/miteco/es/biodiversidad/temas/inventarios-nacionales/opuntia_ficus-indica_tcm30-70135.pdf"},
    "raif-olivar-protocolo": {
        "title": "Junta de Andalucía, RAIF: Protocolo de campo para el seguimiento del cultivo. Olivar (2021)",
        "url": "https://juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2023/07/ProtocolosCampos_Olivar.pdf"},
    "raif-olivar-boletin": {
        "title": "Junta de Andalucía, RAIF: Boletín fitosanitario de olivar, provincia de Granada (9-13 de noviembre de 2026)",
        "url": "https://juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2024/09/Informe_EspecialInteres_Olivar.pdf"},
    "raif-almendro-protocolo": {
        "title": "Junta de Andalucía, RAIF: Protocolo de campo para el seguimiento del cultivo. Almendro (2020)",
        "url": "https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2023/07/ProtocolosCampos_Almendro.pdf"},
    "raif-almendro-boletin": {
        "title": "Junta de Andalucía, RAIF: Boletín fitosanitario final de campaña 2025. Almendro, provincia de Jaén",
        "url": "https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2026/01/Informe_EspecialInteres_Almendro-2025.pdf"},
}


def m(method, eco, es, en, *src):
    return {"method": method, "eco": eco, "es": es, "en": en, "src": list(src)}


def t(es, en, *src):
    return {"es": es, "en": en, "src": list(src)}


# id de ficha existente -> (hospedantes nuevos, fuentes de esos hospedantes, campos que se añaden)
EXTEND = {
    "medfly": (
        ["Orange", "Lemon", "Cherimoya", "Prickly pear", "Grape"],
        ["mapa-gip-citricos", "mapa-gip-chirimoyo"],
        {
            "enemies": t("Escarabajos estafilínidos e histéridos, que depredan larvas y pupas en el suelo.",
                         "Rove and histerid beetles, which prey on larvae and pupae in the soil.", "mapa-gip-chirimoyo"),
            "prevention": [
                m("cultural", True,
                  "Controlar la mosca también en los hospedantes cercanos: higueras, guayabos, chumberas, caquis y parras.",
                  "Also control the fly on nearby hosts: figs, guavas, prickly pears, persimmons and grapevines.",
                  "mapa-gip-chirimoyo"),
                m("biological", True,
                  "Mantener cubierta vegetal y márgenes con vegetación para favorecer la fauna auxiliar.",
                  "Keep ground cover and vegetated margins to favour beneficial fauna.", "mapa-gip-chirimoyo"),
            ],
            "treatment": [
                m("physical", True,
                  "En chirimoyo, captura masiva con 80-100 mosqueros/ha con atrayente alimenticio, a 1,5-2 m de altura en la cara sur o sureste del árbol; 5-10 trampas/ha bastan para el seguimiento.",
                  "In cherimoya, mass trapping with 80-100 food-baited traps/ha, 1.5-2 m high on the south or south-east side of the tree; 5-10 traps/ha suffice for monitoring.",
                  "mapa-gip-chirimoyo"),
            ],
            "links": [{"type": 191, "role": "favours", "match": "Mediterranean fruit fly"}],
        }),
    "spider-mite": (
        ["Orange", "Lemon"],
        ["mapa-gip-citricos"],
        {
            "prevention": [
                m("biological", True,
                  "En cítricos, sembrar Festuca entre las filas: aumenta los ácaros fitoseidos y disminuye la araña roja; si se deja granar, los fitoseidos aprovechan su polen.",
                  "In citrus, sow Festuca between the rows: it increases phytoseiid mites and reduces spider mite; if left to seed, phytoseiids feed on its pollen.",
                  "mapa-gip-citricos"),
            ],
            "notes_add": t(
                "En cítricos, la guía del MAPA sólo recomienda tratar de julio a septiembre si más del 54 % de los anillos de muestreo y el 22 % de las hojas sin síntomas están ocupados.",
                "In citrus, the Spanish IPM guide only advises treating from July to September if more than 54% of sampling rings and 22% of symptomless leaves are occupied.",
                "mapa-gip-citricos"),
            "links": [{"type": 188, "role": "enemies", "match": "phytoseiid"}],
        }),
    "olive-fly": (
        [], [],
        {
            "enemies": t("Parasitoides como Pnigalio mediterraneus, Psyttalia concolor, Eurytoma martellii, Cyrtoptyx latipes y Eupelmus urozonus, y otros enemigos naturales autóctonos.",
                         "Parasitoids such as Pnigalio mediterraneus, Psyttalia concolor, Eurytoma martellii, Cyrtoptyx latipes and Eupelmus urozonus, and other native natural enemies.",
                         "raif-olivar-boletin", "junta-mosca-olivo"),
            "enemies_replace": True,
            "notes_add": t("El fruto es receptivo a la picadura a partir de 10 mm y con el hueso endurecido. El seguimiento se hace con trampas cromotrópicas y contando frutos picados.",
                           "Fruit becomes susceptible at 10 mm with a hardened stone. Monitoring uses yellow sticky traps and counts of punctured fruit.",
                           "raif-olivar-protocolo"),
        }),
    "aphids": (
        ["Almond"],
        ["raif-almendro-protocolo"],
        {
            "prevention": [
                m("biological", True, "En almendro, mantener e incrementar la fauna auxiliar (mariquitas, crisopas, sírfidos y parasitoides) con cubiertas y márgenes vegetales.",
                  "In almond, keep and increase beneficials (ladybirds, lacewings, hoverflies and parasitoids) with ground cover and vegetated margins.",
                  "raif-almendro-protocolo"),
            ],
            "notes_add": t("En almendro (Myzus persicae, Hyalopterus amygdali, Brachycaudus, Pterochloroides persicae), el umbral de tratamiento es más del 5 % de brotes ocupados.",
                           "In almond (Myzus persicae, Hyalopterus amygdali, Brachycaudus, Pterochloroides persicae), the treatment threshold is over 5% of shoots occupied.",
                           "raif-almendro-protocolo"),
        }),
    "spider-mite": (
        ["Almond"],
        ["raif-almendro-boletin"],
        {}),
    "brown-rot": (
        ["Almond"],
        ["raif-almendro-boletin"],
        {
            "notes_add": t("En almendro (Monilia laxa) la favorecen la lluvia y la humedad alta.",
                           "In almond (Monilia laxa) it is favoured by rain and high humidity.", "raif-almendro-boletin"),
        }),
    "verticillium-wilt": (
        ["Cherimoya", "Olive"],
        ["mapa-gip-chirimoyo", "raif-olivar-protocolo"],
        {
            "prevention": [
                m("cultural", True,
                  "Plantar en suelos que no hayan tenido plantas sensibles, con patrones sanos y sin injertar varetas de árboles enfermos; riego y abonado equilibrados.",
                  "Plant in soil that has not grown susceptible plants, on healthy rootstocks and without scions from diseased trees; balanced watering and feeding.",
                  "mapa-gip-chirimoyo"),
            ],
        }),
}

NEW = [
    {
        "id": "olive-moth", "kind": "pest", "latin": "Prays oleae",
        "name": {"es": "Polilla del olivo (prays)", "en": "Olive moth"},
        "hosts": ["Olive"], "hosts_src": ["raif-olivar-protocolo"],
        "enemies": t("Las larvas de crisopa (Chrysoperla carnea) depredan los huevos y las larvas pequeñas de la polilla.",
                     "Lacewing larvae (Chrysoperla carnea) prey on the moth's eggs and young larvae.", "raif-olivar-boletin"),
        "prevention": [
            m("physical", True, "Seguimiento con trampas de embudo con feromona (dos por parcela de control).",
              "Monitor with pheromone funnel traps (two per monitoring plot).", "raif-olivar-protocolo"),
        ],
        "links": [],
    },
    {
        "id": "olive-leaf-spot", "kind": "disease", "latin": "Fusicladium oleagineum (Spilocaea oleagina)",
        "name": {"es": "Repilo", "en": "Olive leaf spot"},
        "hosts": ["Olive"], "hosts_src": ["raif-olivar-protocolo", "raif-olivar-boletin"],
        "notes": t("Aparece sobre todo junto a arroyos, en barrancos y en zonas de sombra, con condensación sobre la hoja y temperaturas cercanas a 14 °C. Para germinar necesita agua libre y entre 8 y 24 °C (óptimo 20 °C). Se dispersa con la lluvia y el viento.",
                   "It appears mainly along streams, in gullies and shaded spots, with condensation on leaves and temperatures around 14 °C. It needs free water and 8-24 °C (optimum 20 °C) to germinate, and spreads with rain and wind.",
                   "raif-olivar-boletin"),
        "links": [],
    },
    {
        "id": "olive-bark-moth", "kind": "pest", "latin": "Euzophera pinguis",
        "name": {"es": "Abichado", "en": "Olive bark moth"},
        "hosts": ["Olive"], "hosts_src": ["raif-olivar-boletin"],
        "symptoms": t("Las larvas entran en el tronco por heridas, cortes de poda, tubérculos y grietas. Los daños más graves se dan en olivar joven.",
                      "Larvae bore into the trunk through wounds, pruning cuts, knots and cracks; the worst damage is in young groves.",
                      "raif-olivar-boletin"),
        "prevention": [
            m("cultural", True, "Hacer las mínimas heridas al olivo y no podar ni desvaretar en los periodos de máximo vuelo de los adultos.",
              "Wound the tree as little as possible and avoid pruning and sucker removal during peak adult flight.", "raif-olivar-boletin"),
        ],
        "links": [],
    },
    {
        "id": "olive-violet-scale", "kind": "pest", "latin": "Parlatoria oleae",
        "name": {"es": "Cochinilla violeta", "en": "Olive scale"},
        "hosts": ["Olive"], "hosts_src": ["raif-olivar-boletin"],
        "symptoms": t("Manchas en la aceituna por la succión, sin melaza. En aceituna de molino puede bajar el rendimiento graso. Abunda en la cara norte y en copas densas.",
                      "Spots on the olives from feeding, without honeydew; in oil olives it can lower oil yield. Commoner on the north side and in dense canopies.",
                      "raif-olivar-boletin"),
        "enemies": t("Registra altas tasas de parasitismo.", "It shows high parasitism rates.", "raif-olivar-boletin"),
        "links": [],
    },
    {
        "id": "almond-lace-bug", "kind": "pest", "latin": "Monosteira unicostata",
        "name": {"es": "Tigre del almendro", "en": "Almond lace bug"},
        "hosts": ["Almond", "Peach", "Plum"], "hosts_src": ["raif-almendro-protocolo"],
        "symptoms": t("Punteado en el haz y puntos negros de excrementos en el envés. En ataques fuertes las hojas caen y el árbol detiene su crecimiento.",
                      "Speckling on the upper leaf and black droppings underneath; in heavy attacks leaves fall and growth stops.",
                      "raif-almendro-protocolo", "raif-almendro-boletin"),
        "enemies": t("Chinches antocóridos, cecidómidos y mariquitas.", "Anthocorid bugs, gall midges and ladybirds.", "raif-almendro-protocolo"),
        "prevention": [
            m("cultural", True, "Recoger en invierno la hoja seca del suelo y encalar los troncos al final de la última generación.",
              "Collect fallen dry leaves in winter and whitewash trunks after the last generation.", "raif-almendro-protocolo"),
        ],
        "notes": t("Umbral: 5 % de brotes con formas vivas, de junio a final del verano; tratar cuando haya eclosionado el 50 % de los huevos.",
                   "Threshold: 5% of shoots with live stages, June to late summer; treat when 50% of eggs have hatched.",
                   "raif-almendro-protocolo"),
        "links": [],
    },
    {
        "id": "peach-twig-borer", "kind": "pest", "latin": "Anarsia lineatella",
        "name": {"es": "Anarsia", "en": "Peach twig borer"},
        "hosts": ["Almond", "Peach", "Nectarine", "Apricot", "Plum"], "hosts_src": ["raif-almendro-protocolo"],
        "symptoms": t("Seca los brotes y provoca la caída temprana del fruto. La primera generación es la más dañina.",
                      "Shoots dry out and fruit drops early; the first generation does most damage.", "raif-almendro-protocolo"),
        "prevention": [
            m("physical", True, "Seguimiento con trampas («polilleros»), dos por parcela de control.",
              "Monitor with moth traps, two per monitoring plot.", "raif-almendro-protocolo"),
        ],
        "notes": t("Tres generaciones; inverna como larva. Umbral: más de 5 adultos por trampa y día, 3 % de brotes atacados o 1 % de frutos dañados.",
                   "Three generations; overwinters as a larva. Threshold: over 5 adults per trap per day, 3% of shoots attacked or 1% of fruit damaged.",
                   "raif-almendro-protocolo"),
        "links": [],
    },
    {
        "id": "capnodis", "kind": "pest", "latin": "Capnodis tenebrionis",
        "name": {"es": "Gusano cabezudo", "en": "Peach flat-headed borer"},
        "hosts": ["Almond", "Peach", "Apricot", "Plum", "Cherry"], "hosts_src": ["raif-almendro-protocolo"],
        "symptoms": t("Las larvas comen las raíces, que es el daño más grave, y el árbol se debilita y se seca. Su ciclo dura dos años.",
                      "Larvae feed on the roots, the worst damage, and the tree weakens and dries out; the cycle lasts two years.",
                      "raif-almendro-protocolo"),
        "prevention": [
            m("cultural", True, "Prefiere los almendros injertados sobre melocotonero, en secano y en suelos arenosos.",
              "It prefers almonds on peach rootstock, rainfed and on sandy soils.", "raif-almendro-protocolo"),
            m("physical", True, "Láminas de polietileno enterradas al pie del árbol.",
              "Polyethylene sheets buried at the foot of the tree.", "raif-almendro-protocolo"),
        ],
        "treatment": [
            m("biological", True, "Formulados de nematodos entomopatógenos.",
              "Entomopathogenic nematode products.", "raif-almendro-protocolo"),
        ],
        "links": [],
    },
    {
        "id": "almond-leaf-moth", "kind": "pest", "latin": "Aglaope infausta",
        "name": {"es": "Orugueta del almendro", "en": "Almond leaf skeletoniser"},
        "hosts": ["Almond"], "hosts_src": ["raif-almendro-protocolo"],
        "symptoms": t("Las larvas pueden devorar todas las hojas y, en ataques fuertes, también el fruto.",
                      "Larvae can strip all the leaves and, in severe attacks, also eat the fruit.", "raif-almendro-protocolo"),
        "links": [],
    },
    {
        "id": "almond-bark-beetle", "kind": "pest", "latin": "Scolytus amygdali",
        "name": {"es": "Barrenillo del almendro", "en": "Almond bark beetle"},
        "hosts": ["Almond"], "hosts_src": ["raif-almendro-protocolo"],
        "symptoms": t("Plaga secundaria que ataca a los árboles debilitados por cualquier causa, con galerías en brotes, ramas y tronco.",
                      "A secondary pest attacking trees weakened for any reason, with galleries in shoots, branches and trunk.",
                      "raif-almendro-protocolo"),
        "prevention": [
            m("biological", True, "Mantener cubiertas y márgenes vegetales para favorecer a los enemigos naturales.",
              "Keep ground cover and vegetated margins to favour natural enemies.", "raif-almendro-protocolo"),
        ],
        "links": [],
    },
    {
        "id": "almond-red-leaf-blotch", "kind": "disease", "latin": "Polystigma ochraceum (P. fulvum)",
        "name": {"es": "Mancha ocre", "en": "Almond red leaf blotch"},
        "hosts": ["Almond"], "hosts_src": ["raif-almendro-protocolo", "raif-almendro-boletin"],
        "symptoms": t("Manchas verdes que pasan a amarillo pardo; defoliación intensa, peor con el calor y la sequía del verano.",
                      "Green spots turning yellow-brown; heavy leaf drop, worse in summer heat and drought.", "raif-almendro-boletin"),
        "prevention": [
            m("cultural", True, "Retirar del suelo las hojas afectadas para reducir el inóculo.",
              "Remove infected leaves from the ground to reduce inoculum.", "raif-almendro-boletin"),
        ],
        "links": [],
    },
    {
        "id": "almond-shot-hole", "kind": "disease", "latin": "Stigmina carpophila (Coryneum beyerinckii)",
        "name": {"es": "Cribado", "en": "Shot hole"},
        "hosts": ["Almond"], "hosts_src": ["raif-almendro-protocolo", "raif-almendro-boletin"],
        "symptoms": t("Manchas pardas circulares cuyo centro se necrosa y cae, dejando agujeros con un halo amarillo oscuro.",
                      "Round brown spots whose centre dies and drops out, leaving holes with a dark yellow halo.", "raif-almendro-boletin"),
        "notes": t("Umbral orientativo: 5 % de hojas con síntomas.", "Guide threshold: 5% of leaves with symptoms.", "raif-almendro-protocolo"),
        "links": [],
    },
    {
        "id": "wild-cochineal", "kind": "pest", "latin": "Dactylopius opuntiae",
        "name": {"es": "Cochinilla silvestre (cochinilla del carmín)", "en": "Wild cochineal"},
        "hosts": ["Prickly pear"], "hosts_src": ["ugr-dactylopius"],
        "symptoms": t("Colonias cubiertas de cera blanca sobre las palas; la chumbera se deteriora y retrocede, y en el sur de España ha transformado el paisaje.",
                      "Colonies covered in white wax on the pads; the prickly pear declines, and in southern Spain it has changed the landscape.",
                      "ugr-dactylopius"),
        "notes": t("Llegó a España hacia 2007. La misma cochinilla se ha usado con éxito en otros países para el control biológico de la chumbera, que el MITECO considera invasora en la cuenca mediterránea. La fuente no recoge medidas de control para el huerto.",
                   "It reached Spain around 2007. The same insect has been used successfully elsewhere as a biological control of prickly pear, which MITECO considers invasive in the Mediterranean basin. The source gives no control measures for gardens.",
                   "ugr-dactylopius", "miteco-opuntia"),
        "links": [],
    },
    {
        "id": "olive-fly", "kind": "pest", "latin": "Bactrocera oleae",
        "name": {"es": "Mosca del olivo", "en": "Olive fly"},
        "hosts": ["Olive"], "hosts_src": ["junta-mosca-olivo"],
        "enemies": t("Parasitoides de la mosca y otros enemigos naturales autóctonos.",
                     "Parasitoids of the fly and other native natural enemies.", "junta-mosca-olivo"),
        "prevention": [
            m("biological", True,
              "Mantener olivarda (Dittrichia viscosa), alcaparras u otras plantas que favorezcan a los parasitoides, y setos en las lindes.",
              "Keep false yellowhead (Dittrichia viscosa), capers or other plants that favour parasitoids, and hedges along the field edges.",
              "junta-mosca-olivo"),
            m("cultural", True, "Recolección temprana, para reducir la generación de otoño.",
              "Harvest early to cut down the autumn generation.", "junta-mosca-olivo"),
            m("cultural", True, "Labrar el suelo bajo el olivo después de la recolección, para reducir la población que inverna.",
              "Till the soil under the tree after harvest to reduce the overwintering population.", "junta-mosca-olivo"),
            m("cultural", True, "Evitar el exceso de abonado nitrogenado y de vegetación; puede convenir regular el riego en verano.",
              "Avoid excess nitrogen and excess growth; regulating summer irrigation may help.", "junta-mosca-olivo"),
        ],
        "treatment": [
            m("physical", True,
              "Trampeo masivo y de atracción y muerte; donde la plaga es muy abundante no suele bastar por sí solo.",
              "Mass trapping and attract-and-kill; where the pest is very abundant it is usually not enough on its own.",
              "junta-mosca-olivo"),
            m("chemical", False,
              "Si hace falta, tratamientos cebo antes que tratamientos a todo el árbol, con productos del Registro del MAPA.",
              "If needed, bait sprays rather than full-canopy sprays, with products from the Spanish register.",
              "junta-mosca-olivo"),
        ],
        "notes": t("Vigilar desde el envero. Los veranos frescos (máximas por debajo de 32 °C) favorecen la plaga. Las variedades gordal, manzanilla y hojiblanca son más sensibles.",
                   "Monitor from colour change. Cool summers (maxima below 32 °C) favour the pest. Gordal, Manzanilla and Hojiblanca are more susceptible.",
                   "junta-mosca-olivo"),
        "links": [{"type": 187, "role": "enemies", "match": "olive fly"}],
    },
    {
        "id": "pistachio-stink-bugs", "kind": "pest",
        "latin": "Spilostethus pandurus, Acrosternum, Carpocoris, Eurydema ornata, Gonocerus, Camptopus lateralis",
        "name": {"es": "Chinches del pistachero", "en": "Pistachio stink bugs"},
        "hosts": ["Pistachio"], "hosts_src": ["mapa-gip-pistacho"],
        "symptoms": t("Picaduras en el fruto que pueden infectarse (estigmatomicosis). Hay que comprobar que el daño es de chinches vareando ramas sobre un papel o tela blanca.",
                      "Feeding punctures on the nut that can become infected (stigmatomycosis). Check that the damage is due to bugs by beating branches over white paper or cloth.",
                      "mapa-gip-pistacho"),
        "enemies": t("Moscas taquínidas (Trichopoda), avispillas esceliónidas como Trissolcus basalis, chinches redúvidos y arañas.",
                     "Tachinid flies (Trichopoda), scelionid wasps such as Trissolcus basalis, assassin bugs and spiders.",
                     "mapa-gip-pistacho"),
        "prevention": [
            m("cultural", True, "Alforfón (Fagopyrum) y girasol como cultivos trampa de pentatómidos y coreidos.",
              "Buckwheat (Fagopyrum) and sunflower as trap crops for pentatomid and coreid bugs.", "mapa-gip-pistacho"),
            m("biological", True, "Tolerar otras hierbas en el cultivo, que mantienen las poblaciones de enemigos naturales.",
              "Tolerate other plants in the orchard, which sustain natural enemies.", "mapa-gip-pistacho"),
        ],
        "notes": t("En la práctica no suele requerir tratamiento químico específico.",
                   "In practice it rarely needs a specific chemical treatment.", "mapa-gip-pistacho"),
        "links": [{"type": 192, "role": "trap", "match": "stink bugs"}],
    },
    {
        "id": "pistachio-psyllid", "kind": "pest", "latin": "Agonoscena pistaciae",
        "name": {"es": "Psila del pistacho", "en": "Pistachio psyllid"},
        "hosts": ["Pistachio"], "hosts_src": ["mapa-gip-pistacho"],
        "enemies": t("Ácaros, avispillas parasitoides, crisopas y mariquitas espontáneos.",
                     "Wild predatory mites, parasitoid wasps, lacewings and ladybirds.", "mapa-gip-pistacho"),
        "prevention": [
            m("biological", True, "Setos refugio en las lindes o cubierta vegetal en las calles, si el agua lo permite.",
              "Refuge hedges along the edges, or ground cover between rows if water allows.", "mapa-gip-pistacho"),
            m("cultural", True, "Vigilar con lupa las hojas bajas de las cornicabras desde la brotación (marzo-abril).",
              "Check the lower leaves of terebinth rootstocks with a hand lens from bud burst (March-April).", "mapa-gip-pistacho"),
        ],
        "treatment": [
            m("physical", True, "Trampas cromotrópicas adhesivas para reducir los adultos.",
              "Coloured sticky traps to reduce adults.", "mapa-gip-pistacho"),
        ],
        "notes": t("No hay umbral definido; por analogía con la psila del peral, 10-15 % de órganos afectados. Si se detecta a finales de verano, el control es más eficaz la primavera siguiente.",
                   "No defined threshold; by analogy with pear psylla, 10-15% of organs affected. If found in late summer, control works better the following spring.",
                   "mapa-gip-pistacho"),
        "links": [],
    },
    {
        "id": "clytra", "kind": "pest", "latin": "Labidostomis lusitanica",
        "name": {"es": "Clitra", "en": "Clytrine leaf beetle"},
        "hosts": ["Pistachio"], "hosts_src": ["mapa-gip-pistacho"],
        "symptoms": t("Ataques repentinos, en focos aislados, de grupos de adultos que devoran los brotes tiernos.",
                      "Sudden attacks, in isolated patches, by groups of adults eating tender shoots.", "mapa-gip-pistacho"),
        "prevention": [
            m("cultural", True, "Fomentar hierbas de la familia de las poligonáceas, que atraen al insecto y reducen el daño al pistachero.",
              "Encourage plants of the dock family (Polygonaceae), which draw the beetle away from pistachio.", "mapa-gip-pistacho"),
            m("cultural", True, "En injertos del año, no cortar el patrón por encima del injerto, para que sirva de cebo.",
              "On this year's grafts, do not cut back the rootstock above the graft, so it acts as a decoy.", "mapa-gip-pistacho"),
        ],
        "treatment": [
            m("physical", True, "En ataques localizados, sacudir la planta sobre una bolsa a primera hora de la mañana o al atardecer.",
              "In localised attacks, shake the plant over a bag early in the morning or at dusk.", "mapa-gip-pistacho"),
        ],
        "links": [],
    },
    {
        "id": "phytophthora-root-rot", "kind": "disease", "latin": "Phytophthora cinnamomi",
        "name": {"es": "Podredumbre de cuello y raíz (tristeza)", "en": "Phytophthora root and collar rot"},
        "hosts": ["Cherimoya"], "hosts_src": ["mapa-gip-chirimoyo"],
        "prevention": [
            m("cultural", True, "Plantar en suelos ligeros, profundos y bien drenados, con materia orgánica; riego equilibrado.",
              "Plant in light, deep, well-drained soils with organic matter; balanced irrigation.", "mapa-gip-chirimoyo"),
            m("cultural", True, "Evitar que se propague con el agua de riego o con tierra en herramientas y calzado.",
              "Avoid spreading it with irrigation water or soil on tools and boots.", "mapa-gip-chirimoyo"),
            m("biological", True, "En vivero, inocular los plantones con el hongo Ceratobasidium.",
              "In the nursery, inoculate seedlings with the fungus Ceratobasidium.", "mapa-gip-chirimoyo"),
        ],
        "notes": t("El control químico es lento, caro e incluso inviable cuando la enfermedad está avanzada.",
                   "Chemical control is slow, costly and may be unworkable once the disease is advanced.", "mapa-gip-chirimoyo"),
        "links": [],
    },
    {
        "id": "mealybugs", "kind": "pest", "latin": "Planococcus citri, Pseudococcus longispinus",
        "name": {"es": "Cotonets (cochinillas algodonosas)", "en": "Mealybugs"},
        "hosts": ["Cherimoya"], "hosts_src": ["mapa-gip-chirimoyo"],
        "enemies": t("Parasitoides Leptomastix dactylopii y Leptomastidea abnormis; depredadores Cryptolaemus montrouzieri, Scymnus y Leucopis.",
                     "Parasitoids Leptomastix dactylopii and Leptomastidea abnormis; predators Cryptolaemus montrouzieri, Scymnus and Leucopis.",
                     "mapa-gip-chirimoyo"),
        "prevention": [
            m("cultural", True, "Podar y eliminar las partes más afectadas, e impedir que las hormigas suban al árbol.",
              "Prune out the worst-affected parts and stop ants climbing the tree.", "mapa-gip-chirimoyo"),
            m("biological", True, "Mantener cubierta vegetal y márgenes para favorecer la fauna auxiliar.",
              "Keep ground cover and margins to favour beneficial fauna.", "mapa-gip-chirimoyo"),
        ],
        "links": [],
    },
]


def main():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    for k, v in SOURCES.items():
        data["sources"].setdefault(k, v)
    for p in NEW:
        if p["id"] not in {x["id"] for x in data["pests"]}:
            data["pests"].append(p)
    pests = {p["id"]: p for p in data["pests"]}
    for pid, (hosts, srcs, fields) in EXTEND.items():
        p = pests[pid]
        p["hosts"] += [h for h in hosts if h not in p["hosts"]]
        p["hosts_src"] += [s for s in srcs if s not in p["hosts_src"]]
        if "enemies" in fields and ("enemies" not in p or fields.get("enemies_replace")):
            p["enemies"] = fields["enemies"]
        for key in ("prevention", "treatment"):
            for item in fields.get(key, []):
                if all(x["es"] != item["es"] for x in p.setdefault(key, [])):
                    p[key].append(item)
        for ln in fields.get("links", []):
            if all(x["type"] != ln["type"] for x in p.setdefault("links", [])):
                p["links"].append(ln)
        note = fields.get("notes_add")
        if note and note["es"] not in p.get("notes", {}).get("es", ""):
            n = p.setdefault("notes", {"es": "", "en": "", "src": []})
            n["es"] = (n["es"] + " " + note["es"]).strip()
            n["en"] = (n["en"] + " " + note["en"]).strip()
            n["src"] += [s for s in note["src"] if s not in n["src"]]
    # "Citrus fruits" se sustituye por naranjo y limonero (tools/add_plants.py)
    for p in data["pests"]:
        if "Citrus fruits" in p["hosts"]:
            p["hosts"].remove("Citrus fruits")
            p["hosts"] += [h for h in ("Orange", "Lemon") if h not in p["hosts"]]
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{len(data['pests'])} fichas")


if __name__ == "__main__":
    main()
