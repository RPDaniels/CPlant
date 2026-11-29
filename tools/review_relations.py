"""Revisión de las relaciones entre plantas de CPlant (revisión 1, noviembre 2026).

Aplica a una base de datos CPlant (la inglesa y la española comparten ids):

1. Esquema: añade LK_CONFIDENCE y LK_SOURCE a LINK, y la tabla SOURCE con las fuentes.
2. Corrige 22 pares con dos relaciones de signo opuesto y relaciones con la
   dirección invertida o una descripción que no corresponde.
3. Da motivo a relaciones "Unknown advantage" cuando una fuente describe el mecanismo.
   Las que siguen sin fuente pasan a "Beneficio/Perjuicio citado, motivo no registrado"
   (antes las perjudiciales decían "ventaja desconocida").
4. Añade relaciones nuevas documentadas.
5. Corrige nombres latinos y nombres en español repetidos.

Cada relación queda con un nivel de confianza:
  research     estudio citado por un servicio de extensión agraria universitario
  extension    mecanismo aceptado por servicios de extensión / RHS
  traditional  aparece en guías de jardinería; no hay evidencia experimental
  unverified   sólo está en el dataset original de CPlant, sin fuente localizada

Uso:
    python tools/review_relations.py CPlants.db [--lang es] [--report docs/relaciones_cambios.csv]

Es idempotente: si la BD ya tiene esta revisión, no hace nada.
"""
import argparse
import csv
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import companion_sources  # noqa: E402

REVIEW_ID = "relations-review-1"

# ---------------------------------------------------------------- fuentes
SOURCES = {
    "cplant": ("Dataset original de CPlant (tabla de asociaciones de origen no documentado)", ""),
    "wikipedia": ("Wikipedia, List of companion plants (consultada en noviembre de 2026)",
                  "https://en.wikipedia.org/wiki/List_of_companion_plants"),
    "umn": ("Hoidal, N. Companion planting in home gardens. University of Minnesota Extension (revisado 2026)",
            "https://extension.umn.edu/planting-and-growing-guides/companion-planting-home-gardens"),
    "rhs-blight": ("RHS, Tomato blight / Potato blight",
                   "https://www.rhs.org.uk/disease/tomato-blight"),
    "wisc-walnut": ("University of Wisconsin-Madison Extension, Black walnut toxicity",
                    "https://hort.extension.wisc.edu/articles/black-walnut-toxicity/"),
    "ifas-marigold": ("UF/IFAS Extension NG045, Marigolds for nematode management",
                      "https://edis.ifas.ufl.edu/publication/NG045"),
    "psu-verticillium": ("Penn State Extension, Strawberry disease: Verticillium wilt",
                         "https://extension.psu.edu/strawberry-disease-verticillium-wilt"),
}
SOURCES.update(companion_sources.SOURCES)

CONF_RANK = {"unverified": 0, "traditional": 1, "extension": 2, "research": 3}

# ---------------------------------------------------------------- motivos (en, es)
R = {
    "n_fix": ("Fixes nitrogen that neighbours and the following crop can use",
              "Fija nitrógeno que aprovechan las vecinas y el cultivo siguiente"),
    "allium_legume": ("Alliums and beans/peas are reported to stunt each other",
                      "Se considera que aliáceas y judías/guisantes se frenan mutuamente"),
    "carrot_fly": ("Strong scent masks carrots; said to deter carrot fly",
                   "Su olor enmascara la zanahoria; se dice que ahuyenta la mosca de la zanahoria"),
    "onion_fly": ("Said to deter onion fly and leek moth",
                  "Se dice que ahuyenta la mosca de la cebolla y la polilla del puerro"),
    "allium_fruit": ("Said to deter aphids and fungal diseases such as apple scab",
                     "Se dice que ahuyenta pulgones y hongos como el moteado del manzano"),
    "nasturtium_squash": ("Reduces squash bug populations (supported by research)",
                          "Reduce las chinches de la calabaza (respaldado por estudios)"),
    "nasturtium_brassica": ("Reduced cabbageworm and cabbage looper damage in an Iowa study",
                            "Redujo los daños de orugas de la col en un estudio de Iowa"),
    "nasturtium_trap": ("Trap crop that draws aphids away; attracts predatory insects",
                        "Planta trampa que atrae a los pulgones; atrae insectos depredadores"),
    "marigold_nematode": ("Roots suppress root-knot nematodes (best grown densely, as a cover crop)",
                          "Sus raíces reducen los nematodos agalladores (mejor sembrada densa, como abono verde)"),
    "marigold_squash": ("Reduced squash bug and cucumber beetle damage in an Iowa study",
                        "Redujo daños de chinche de la calabaza y crisomélido del pepino en un estudio de Iowa"),
    "thyme_sage_brassica": ("Reduced diamondback moth and cabbage caterpillars in studies",
                            "Redujo la polilla de la col y orugas de la col en estudios"),
    "aromatic_brassica": ("Aromatic plant said to confuse cabbage pests",
                          "Planta aromática que se dice que confunde a las plagas de la col"),
    "fennel_allelo": ("Allelopathic: inhibits most garden plants",
                      "Alelopática: inhibe a la mayoría de plantas del huerto"),
    "rue_allelo": ("Inhibits many herbs and vegetables (e.g. basil, sage)",
                   "Inhibe a muchas aromáticas y hortalizas (p. ej. albahaca, salvia)"),
    "blight_shared": ("Shares late blight (Phytophthora infestans), which spreads between them",
                      "Comparten el mildiu (Phytophthora infestans), que se transmite entre ellas"),
    "potato_avoid": ("Reported to compete with potatoes or share their pests and diseases",
                     "Se considera que compite con la patata o comparte sus plagas y enfermedades"),
    "three_sisters_support": ("Three Sisters: maize stalks support climbing beans",
                              "Tres hermanas: el maíz sirve de tutor a las judías trepadoras"),
    "three_sisters_mulch": ("Three Sisters: squash leaves shade the soil, keep it moist and suppress weeds",
                            "Tres hermanas: las hojas de calabaza cubren el suelo, guardan humedad y frenan hierbas"),
    "three_sisters_corn": ("Three Sisters: maize shelters squash and is said to deter squash vine borer",
                           "Tres hermanas: el maíz protege a la calabaza y se dice que disuade al barrenador"),
    "insectary": ("Flowers attract hoverflies and other predators of aphids",
                  "Sus flores atraen sírfidos y otros depredadores de pulgones"),
    "pollinators": ("Flowers attract bees and other pollinators",
                    "Sus flores atraen abejas y otros polinizadores"),
    "basil_tomato": ("Reduced thrips on tomato in a few studies; flavour effect unproven",
                     "Redujo los trips del tomate en algunos estudios; el efecto en el sabor no está probado"),
    "aromatic_cucurbit": ("Strong aromatic herbs are reported to hinder cucurbits",
                          "Se considera que las aromáticas intensas perjudican a las cucurbitáceas"),
    "brassica_strawberry": ("Strawberries and brassicas are reported to hinder each other",
                            "Se considera que fresas y coles se perjudican mutuamente"),
    "polebean_beet": ("Climbing beans and beets are reported to stunt each other",
                      "Se considera que judías trepadoras y remolacha se frenan mutuamente"),
    "polebean_brassica": ("Climbing beans are reported to grow poorly with brassicas",
                          "Se considera que las judías trepadoras crecen mal junto a las coles"),
    "sunflower_allelo": ("Sunflower residues are allelopathic to some crops",
                         "Los restos de girasol son alelopáticos para algunos cultivos"),
    "verticillium": ("Host of Verticillium wilt, which also infects strawberries",
                     "Hospeda la verticilosis, que también ataca a las fresas"),
    "juglone": ("Walnut roots release juglone, toxic to nightshades and apples (strongest in black walnut)",
                "Las raíces del nogal liberan juglona, tóxica para solanáceas y manzanos (sobre todo el nogal negro)"),
    "walnut_tolerant": ("Tolerates walnut's juglone: one of the few plants that grows under walnuts",
                        "Tolera la juglona: una de las pocas plantas que crece bajo los nogales"),
    "trap_flea": ("Trap crop: draws flea beetles away from other brassicas (research)",
                  "Planta trampa: aleja las altisas de las otras coles (respaldado por estudios)"),
    "garlic_blight": ("Said to help potatoes resist late blight",
                      "Se dice que ayuda a la patata frente al mildiu"),
    "pea_potato": ("Reported to reduce Colorado potato beetle density",
                   "Se ha citado que reduce el escarabajo de la patata"),
    "catmint_flea": ("Said to repel flea beetles", "Se dice que repele las altisas"),
    "savory_bean": ("Said to repel bean beetles", "Se dice que repele los escarabajos de la judía"),
    "celery_whitefly": ("Said to repel whitefly", "Se dice que repele la mosca blanca"),
    "hyssop_grape": ("Said to stimulate grape growth", "Se dice que estimula el crecimiento de la vid"),
    "nettle": ("Said to strengthen neighbouring plants and deter aphids",
               "Se dice que fortalece a las vecinas y ahuyenta pulgones"),
    "tansy": ("Said to repel many insect pests (ants, beetles, squash bugs)",
              "Se dice que repele muchas plagas (hormigas, escarabajos, chinches)"),
    "pepper_apricot": ("Peppers can carry a fungus (Verticillium) that infects apricot trees",
                       "Los pimientos pueden portar un hongo (Verticillium) que infecta al albaricoquero"),
    "sunflower_thrips": ("Shelters beneficial insects that control thrips",
                         "Da refugio a insectos beneficiosos que controlan los trips"),
    "radish_cucumber": ("Said to repel cucumber beetles", "Se dice que repele el crisomélido del pepino"),
    "wiki_good": ("Listed as a good companion; mechanism not described",
                  "Citada como buena compañera; no se describe el mecanismo"),
    "wiki_bad": ("Listed as a plant to avoid; mechanism not described",
                 "Citada como planta a evitar; no se describe el mecanismo"),
    # resoluciones
    "southernwood_brassica": ("Said to deter cabbage pests, but may reduce yield if planted too close",
                              "Se dice que ahuyenta plagas de la col, pero puede reducir la cosecha si está muy cerca"),
    "tomato_brassica": ("Disliked as a neighbour; scattered tomato leaves are said to deter flea beetle and cabbage white",
                        "No le gusta como vecina; se dice que esparcir hojas de tomate ahuyenta altisas y mariposa de la col"),
    "bean_kohlrabi": ("Climbing and French beans are reported to grow poorly with kohlrabi",
                      "Se considera que las judías crecen mal junto al colinabo"),
    "brassica_runnerbean": ("Mixed reports; climbing beans are usually listed to avoid brassicas",
                            "Opiniones encontradas; las judías trepadoras suelen citarse como incompatibles con las coles"),
    "parsley_tomato": ("Listed as a good companion; said to draw insects away from tomatoes",
                       "Citada como buena compañera; se dice que aleja insectos del tomate"),
    "dill_carrot": ("Same family: competes with carrots and can cross-pollinate",
                    "Misma familia: compite con la zanahoria y puede cruzarse con ella"),
    "onion_strawberry": ("Reduces slugs, snails and mould", "Reduce babosas, caracoles y moho"),
    "rhubarb_clubroot": ("Rhubarb leaves in planting holes are said to control clubroot",
                         "Se dice que poner hojas de ruibarbo en el hoyo de plantación controla la hernia de la col"),
    "rhubarb_spidermite": ("Spraying an infusion of rhubarb leaves is said to control red spider mite",
                           "Se dice que pulverizar infusión de hojas de ruibarbo controla la araña roja"),
    "rhubarb_blackspot": ("Rhubarb leaf infusion is said to control blackspot and aphids",
                          "Se dice que la infusión de hojas de ruibarbo controla la mancha negra y los pulgones"),
    "shallot_fungicide": ("Said to be fungicidal due to its sulphur content",
                          "Se dice que es fungicida por su contenido en azufre"),
    "chart_good": ("Listed as compatible companions; which one benefits is not stated",
                   "Citadas como buenas compañeras; no se indica cuál beneficia a cuál"),
    "unknown_mirror_good": ("Recorded only as the reverse of a documented relation; no source for this direction",
                            "Sólo consta como inversa de una relación documentada; sin fuente en este sentido"),
    "unknown_mirror_bad": ("Recorded only as the reverse of a documented harm; no source for this direction",
                           "Sólo consta como inversa de un perjuicio documentado; sin fuente en este sentido"),
    "unknown_good": ("Reported benefit; reason not recorded", "Beneficio citado; motivo no registrado"),
    "unknown_bad": ("Reported harm; reason not recorded", "Perjuicio citado; motivo no registrado"),
}

# ---------------------------------------------------------------- grupos de plantas (ND_NAME)
BRASSICAS = ["Broccoli", "Brussels sprouts", "Cabbage", "Cauliflower", "Chinese cabbage", "Early cabbage",
             "Kale", "Kohlrabi", "Red cabbage", "Swede", "Turnip"]
LEGUMES = ["Broad bean", "Climbing french bean", "Dwarf french bean", "Pea", "Runner bean", "Soya bean",
           "Clover", "Peanut", "Sweet pea"]
BEANS_PEAS = ["Broad bean", "Climbing french bean", "Dwarf french bean", "Pea", "Runner bean", "Soya bean"]
CLIMBING_BEANS = ["Climbing french bean", "Runner bean"]
ALLIUMS = ["Chives", "Garlic", "Leek", "Onion", "Shallot"]
CUCURBITS = ["Cucumber", "Ridge cucumber", "Marrow, courgette", "Melon", "Pumpkin", "Squash", "Watermelon"]
SQUASHES = ["Marrow, courgette", "Pumpkin", "Squash"]
NIGHTSHADES = ["Aubergine", "Chilli pepper", "Potato", "Sweet pepper", "Tomato"]
PEPPERS = ["Chilli pepper", "Sweet pepper"]
FRUIT = ["Apple", "Apricot", "Cherry", "Citrus fruits", "Fig", "Nectarine", "Peach", "Pear", "Plum", "Quince",
         "Mulberry", "Currant", "Gooseberry", "Raspberry", "Blackberry", "Grape", "Rose"]
INSECTARY = ["Dill", "Coriander", "Fennel", "Florence fennel", "Yarrow", "Chamomile", "Wild chamomile", "Anise",
             "Caraway", "Lovage", "Angelica", "Tansy", "Parsnip"]
POLLINATOR = ["Borage", "Lavender", "Sunflower", "Hyssop", "Bergamot"]
AROMATIC_BRASSICA = ["Rosemary", "Hyssop", "Mint", "Peppermint", "Pennyroyal", "Southernwood", "Wormwood",
                     "Chamomile", "Dill", "Caraway", "Celery", "Celeriac", "Marjoram", "Lavender", "Catmint",
                     "Bergamot", "Coriander"]
CARROT_FLY_HELPERS = ALLIUMS + ["Rosemary", "Sage", "Wormwood", "Coriander", "Salsify", "Scorzonera"]
STRONG_AROMATIC = ["Rosemary", "Sage", "Thyme", "Rue"]
VERTICILLIUM_HOSTS = ["Tomato", "Potato", "Aubergine", "Sweet pepper", "Chilli pepper", "Melon", "Okra", "Mint",
                      "Rose", "Chrysanthemum", "Raspberry", "Blackberry"]
ANY = None  # comodín
SOLANACEAE = ["Tomato", "Potato", "Aubergine", "Sweet pepper", "Chilli pepper"]

# ---------------------------------------------------------------- reglas para motivos desconocidos
# (afecta, afectadas, signo, motivo, confianza, fuente). Gana la primera que coincide.
RULES = [
    (["Potato"], ["Tomato"], -1, "blight_shared", "extension", "rhs-blight"),
    (["Tomato"], ["Potato"], -1, "blight_shared", "extension", "rhs-blight"),
    (["Walnut"], ANY, -1, "juglone", "extension", "wisc-walnut"),
    (["Nasturtium"], CUCURBITS, +1, "nasturtium_squash", "research", "umn"),
    (["Nasturtium"], BRASSICAS, +1, "nasturtium_brassica", "research", "umn"),
    (["Nasturtium"], ANY, +1, "nasturtium_trap", "traditional", "wikipedia"),
    (["Marigold"], SQUASHES + ["Cucumber", "Ridge cucumber"], +1, "marigold_squash", "research", "umn"),
    (["Marigold", "Mexican Marigold"], ANY, +1, "marigold_nematode", "research", "ifas-marigold"),
    (["Thyme", "Sage"], BRASSICAS, +1, "thyme_sage_brassica", "research", "umn"),
    (["Basil"], ["Tomato"], +1, "basil_tomato", "research", "umn"),
    (["Sweetcorn,Maize"], CLIMBING_BEANS, +1, "three_sisters_support", "extension", "umn"),
    (["Sweetcorn,Maize"], SQUASHES, +1, "three_sisters_corn", "extension", "umn"),
    (SQUASHES, ["Sweetcorn,Maize"], +1, "three_sisters_mulch", "extension", "umn"),
    (LEGUMES, ANY, +1, "n_fix", "extension", "umn"),
    (ALLIUMS, BEANS_PEAS, -1, "allium_legume", "traditional", "wikipedia"),
    (BEANS_PEAS, ALLIUMS, -1, "allium_legume", "traditional", "wikipedia"),
    (CARROT_FLY_HELPERS, ["Carrot"], +1, "carrot_fly", "traditional", "wikipedia"),
    (["Carrot"], ALLIUMS, +1, "onion_fly", "traditional", "wikipedia"),
    (ALLIUMS, FRUIT, +1, "allium_fruit", "traditional", "wikipedia"),
    (AROMATIC_BRASSICA, BRASSICAS, +1, "aromatic_brassica", "traditional", "wikipedia"),
    (["Fennel", "Florence fennel"], ANY, -1, "fennel_allelo", "traditional", "wikipedia"),
    (["Rue"], ANY, -1, "rue_allelo", "traditional", "wikipedia"),
    (["Potato"], ANY, -1, "potato_avoid", "traditional", "wikipedia"),
    (ANY, ["Potato"], -1, "potato_avoid", "traditional", "wikipedia"),
    (STRONG_AROMATIC, CUCURBITS, -1, "aromatic_cucurbit", "traditional", "wikipedia"),
    (BRASSICAS, ["Strawberry"], -1, "brassica_strawberry", "traditional", "wikipedia"),
    (["Strawberry"], BRASSICAS, -1, "brassica_strawberry", "traditional", "wikipedia"),
    (CLIMBING_BEANS, ["Beet"], -1, "polebean_beet", "traditional", "wikipedia"),
    (["Beet"], CLIMBING_BEANS, -1, "polebean_beet", "traditional", "wikipedia"),
    (CLIMBING_BEANS, BRASSICAS, -1, "polebean_brassica", "traditional", "wikipedia"),
    (BRASSICAS, CLIMBING_BEANS, -1, "polebean_brassica", "traditional", "wikipedia"),
    (["Sunflower"], ANY, -1, "sunflower_allelo", "traditional", "wikipedia"),
    (["Tansy"], ANY, +1, "tansy", "traditional", "wikipedia"),
    (["Nettle"], ANY, +1, "nettle", "traditional", "wikipedia"),
    (["Catmint"], ANY, +1, "catmint_flea", "traditional", "wikipedia"),
    (["Summer savory", "Winter savory"], BEANS_PEAS, +1, "savory_bean", "traditional", "wikipedia"),
    (["Hyssop"], ["Grape"], +1, "hyssop_grape", "traditional", "wikipedia"),
    (INSECTARY, ANY, +1, "insectary", "extension", "umn"),
    (POLLINATOR, ANY, +1, "pollinators", "extension", "umn"),
]

# ---------------------------------------------------------------- correcciones explícitas
# Pares con dos relaciones de signo opuesto: (afecta, afectada, signo final, motivo, confianza, fuente, fuerza)
RESOLVE = [
    *[("Southernwood", b, +1, "southernwood_brassica", "traditional", "wikipedia", 1)
      for b in ["Broccoli", "Brussels sprouts", "Cabbage", "Cauliflower", "Chinese cabbage", "Early cabbage",
                "Kale", "Kohlrabi", "Turnip"]],
    *[("Tomato", b, -1, "tomato_brassica", "traditional", "wikipedia", 1)
      for b in ["Brussels sprouts", "Cabbage", "Kohlrabi"]],
    ("Climbing french bean", "Kohlrabi", -1, "bean_kohlrabi", "traditional", "wikipedia", 1),
    ("Dwarf french bean", "Kohlrabi", -1, "bean_kohlrabi", "traditional", "cplant", 1),
    *[(b, "Runner bean", -1, "brassica_runnerbean", "traditional", "wikipedia", 1)
      for b in ["Broccoli", "Brussels sprouts", "Cabbage", "Cauliflower"]],
    ("Parsley", "Tomato", +1, "parsley_tomato", "traditional", "wikipedia", 1),
    ("Dill", "Carrot", -1, "dill_carrot", "traditional", "wikipedia", 1),
    ("Walnut", "Mint", +1, "walnut_tolerant", "traditional", "cplant", 1),
    ("Onion", "Strawberry", +1, "onion_strawberry", "traditional", "wikipedia", 1),
]

# Relaciones con la dirección invertida en el dataset original: (afecta_mal, afectada_mal, motivo)
# El motivo describe que la segunda planta ayuda a la primera.
REVERSE = [
    *[(b, "Rhubarb", "rhubarb_clubroot") for b in
      ["Broccoli", "Brussels sprouts", "Cabbage", "Cauliflower", "Chinese cabbage", "Kale", "Kohlrabi", "Mustard"]],
    ("Aubergine", "Rhubarb", "rhubarb_spidermite"),
    ("Rose", "Rhubarb", "rhubarb_blackspot"),
    ("Apple", "Shallot", "shallot_fungicide"),
    ("Strawberry", "Shallot", "shallot_fungicide"),
]

# Descripciones que no corresponden a la pareja: se dejan como "motivo no registrado".
MISMATCHED = [("Anise", "Apricot")]  # decía "Confuses carrot root fly"

# ---------------------------------------------------------------- relaciones nuevas o reforzadas
# (afectan, afectadas, signo, motivo, confianza, fuente, fuerza)
ADD = [
    # Estudios citados por U. Minnesota Extension
    (["Sage", "Thyme"], ["Brussels sprouts"], +1, "thyme_sage_brassica", "research", "umn", 2),
    (["Thyme", "Onion", "Nasturtium"], ["Broccoli"], +1, "nasturtium_brassica", "research", "umn", 2),
    (["Marigold", "Onion", "Nasturtium"], ["Cabbage"], +1, "nasturtium_brassica", "research", "umn", 2),
    (["Mustard", "Chinese cabbage"], ["Broccoli", "Cabbage", "Cauliflower", "Kale", "Brussels sprouts",
                                      "Kohlrabi", "Red cabbage"], +1, "trap_flea", "research", "umn", 2),
    (["Nasturtium"], SQUASHES + ["Cucumber"], +1, "nasturtium_squash", "research", "umn", 2),
    (["Marigold"], SQUASHES + ["Cucumber"], +1, "marigold_squash", "research", "umn", 2),
    (["Basil"], ["Tomato"], +1, "basil_tomato", "research", "umn", 1),
    (["Sweetcorn,Maize"], CLIMBING_BEANS, +1, "three_sisters_support", "extension", "umn", 2),
    (["Sweetcorn,Maize"], SQUASHES, +1, "three_sisters_corn", "extension", "umn", 1),
    (SQUASHES, ["Sweetcorn,Maize"], +1, "three_sisters_mulch", "extension", "umn", 1),
    (CLIMBING_BEANS, ["Sweetcorn,Maize"], +1, "n_fix", "extension", "umn", 2),
    # Enfermedades compartidas y alelopatía bien documentadas
    (["Potato"], ["Tomato"], -1, "blight_shared", "extension", "rhs-blight", 2),
    (["Tomato"], ["Potato"], -1, "blight_shared", "extension", "rhs-blight", 2),
    (["Walnut"], ["Tomato", "Potato", "Aubergine", "Sweet pepper", "Chilli pepper", "Apple"], -1, "juglone",
     "extension", "wisc-walnut", 2),
    (VERTICILLIUM_HOSTS, ["Strawberry"], -1, "verticillium", "extension", "psu-verticillium", 1),
    (["Marigold"], ["Tomato", "Potato", "Aubergine", "Sweet pepper"], +1, "marigold_nematode",
     "research", "ifas-marigold", 1),
    # Wikipedia, List of companion plants
    (["Garlic"], ["Potato"], +1, "garlic_blight", "traditional", "wikipedia", 1),
    (["Pea"], ["Potato"], +1, "pea_potato", "traditional", "wikipedia", 1),
    (["Radish"], ["Cucumber", "Squash", "Pumpkin"], +1, "radish_cucumber", "traditional", "wikipedia", 1),
    (["Catmint"], ["Aubergine"], +1, "catmint_flea", "traditional", "wikipedia", 1),
    (["Summer savory"], ["Dwarf french bean", "Broad bean"], +1, "savory_bean", "traditional", "wikipedia", 1),
    (["Celery"], ["Dwarf french bean", "Cucumber"], +1, "celery_whitefly", "traditional", "wikipedia", 1),
    (["Hyssop"], ["Grape"], +1, "hyssop_grape", "traditional", "wikipedia", 1),
    (["Nettle"], ["Broccoli", "Chamomile", "Mint", "Valerian", "Angelica", "Marjoram", "Sage"], +1, "nettle",
     "traditional", "wikipedia", 1),
    (["Tansy"], ["Raspberry", "Rose", "Squash", "Cucumber", "Sweetcorn,Maize"], +1, "tansy", "traditional",
     "wikipedia", 1),
    (["Sunflower"], PEPPERS, +1, "sunflower_thrips", "traditional", "wikipedia", 1),
    (["Sunflower"], ["Cucumber", "Sweetcorn,Maize", "Soya bean", "Tomato"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Sunflower"], CLIMBING_BEANS + ["Potato"], -1, "sunflower_allelo", "traditional", "wikipedia", 1),
    (PEPPERS, ["Apricot"], -1, "pepper_apricot", "traditional", "wikipedia", 1),
    (["Borage"], ["Strawberry", "Tomato", "Cabbage", "Squash", "Cucumber", "Dwarf french bean"], +1,
     "pollinators", "extension", "umn", 1),
    (["Dill", "Coriander", "Yarrow"], ["Lettuce", "Cabbage", "Tomato"], +1, "insectary", "extension", "umn", 1),
    (["Chamomile"], ["Cabbage", "Onion", "Cucumber"], +1, "insectary", "extension", "umn", 1),
    (["Caraway"], ["Strawberry"], +1, "insectary", "extension", "umn", 1),
    (["Caraway"], ["Dill"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Dill"], ["Caraway"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Fennel"], ["Dill"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Dill"], ["Fennel"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Carrot"], ["Leek", "Onion", "Chives", "Shallot"], +1, "onion_fly", "traditional", "wikipedia", 1),
    (["Leek", "Onion", "Chives"], ["Carrot"], +1, "carrot_fly", "traditional", "wikipedia", 1),
    (["Sage", "Rosemary"], ["Carrot"], +1, "carrot_fly", "traditional", "wikipedia", 1),
    (["Chives", "Garlic", "Leek"], ["Apple"], +1, "allium_fruit", "traditional", "wikipedia", 1),
    (["Chives", "Garlic"], ["Rose"], +1, "allium_fruit", "traditional", "wikipedia", 1),
    (["Comfrey", "Clover", "Nasturtium", "Southernwood"], ["Apple"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Strawberry", "Clover", "Bay", "Yarrow"], ["Blueberry"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Tomato"], ["Blueberry"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Chamomile", "Summer savory"], ["Melon"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Basil", "Chives", "Clover", "Pea", "Blackberry", "Mustard"], ["Grape"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Cabbage", "Garlic", "Radish"], ["Grape"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Dwarf french bean", "Onion", "Kohlrabi", "Catmint", "Garlic", "Mint"], ["Beet"], +1, "wiki_good",
     "traditional", "wikipedia", 1),
    (["Kohlrabi", "Radish", "Pea", "Beet", "Carrot", "Onion", "Garlic", "Amaranth"], ["Cucumber"], +1,
     "wiki_good", "traditional", "wikipedia", 1),
    (["Leek", "Tomato", "Cauliflower", "Cabbage", "Dwarf french bean"], ["Celery"], +1, "wiki_good",
     "traditional", "wikipedia", 1),
    (["Sweetcorn,Maize"], ["Celery"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Lettuce", "Dwarf french bean", "Flax"], ["Carrot"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Parsnip", "Radish"], ["Carrot"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Radish", "Beet", "Kohlrabi", "Onion", "Carrot", "Cucumber", "Strawberry", "Broccoli", "Thyme",
      "Nasturtium", "Coriander"], ["Lettuce"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Celery", "Cabbage", "Parsley"], ["Lettuce"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Lettuce"], ["Broccoli"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Clover"], ["Leek"], +1, "n_fix", "extension", "umn", 1),
    (["Leek"], ["Swiss chard"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Beet", "Dill", "Lettuce", "Strawberry", "Summer savory", "Chamomile"], ["Onion"], +1, "wiki_good",
     "traditional", "wikipedia", 1),
    (["Tomato", "Okra", "Onion", "Basil", "Mustard"], PEPPERS, +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Kale", "Cabbage", "Brussels sprouts"], PEPPERS, -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Horseradish", "Dwarf french bean", "Deadnettle", "Onion", "Thyme", "Clover"], ["Potato"], +1,
     "wiki_good", "traditional", "wikipedia", 1),
    (["Orache", "Carrot", "Cucumber", "Pumpkin", "Raspberry", "Squash"], ["Potato"], -1, "potato_avoid",
     "traditional", "wikipedia", 1),
    (["Catmint", "Tansy", "Radish", "Borage"], SQUASHES, +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Chervil", "Lettuce", "Nasturtium"], ["Radish"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Radish"], ["Aubergine", "Pea", "Climbing french bean"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Strawberry", "Pea", "Dwarf french bean"], ["Spinach"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Spinach", "Swiss chard"], BRASSICAS[:8], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Asparagus", "Dwarf french bean", "Bergamot", "Marigold", "Garlic", "Leek", "Celery", "Nasturtium",
      "Borage", "Coriander", "Chives", "Mustard", "Barley", "Carrot", "Aubergine", "Mint", "Okra", "Sage",
      "Thyme", "Cucumber", "Squash"], ["Tomato"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Sweetcorn,Maize", "Fennel", "Beet", "Rosemary", "Pea"], ["Tomato"], -1, "wiki_bad", "traditional",
     "wikipedia", 1),
    (["Pea"], ["Turnip"], +1, "n_fix", "extension", "umn", 1),
    (["Tomato", "Parsley", "Dill", "Coriander", "Basil", "Comfrey", "Marigold", "Nasturtium"], ["Asparagus"],
     +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Onion", "Garlic", "Potato"], ["Asparagus"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Beet", "Dill", "Onion", "Tomato", "Turnip", "Clover"], ["Broccoli"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Clover"], ["Brussels sprouts", "Cabbage"], +1, "n_fix", "extension", "umn", 1),
    (["Dwarf french bean", "Clover", "Chamomile", "Dill", "Coriander", "Hyssop", "Onion", "Beet", "Mint",
      "Rosemary", "Sage", "Thyme"], ["Cabbage"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Chinese cabbage", "Marigold", "Sunflower", "Spinach", "Pea"], ["Cauliflower"], +1, "wiki_good",
     "traditional", "wikipedia", 1),
    (["Nasturtium"], ["Cauliflower"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Sunflower", "Dill", "Climbing french bean", "Pea", "Soya bean", "Peanut", "Pumpkin", "Squash",
      "Cucumber", "Clover", "Amaranth", "Morning glory", "Parsley", "Potato", "Mustard"], ["Sweetcorn,Maize"],
     +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Tomato", "Celery"], ["Sweetcorn,Maize"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Marigold", "Catmint", "Climbing french bean", "Dwarf french bean", "Tarragon", "Mint", "Thyme"],
     ["Aubergine"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Beet", "Cucumber"], ["Kohlrabi"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Dwarf french bean", "Lettuce", "Squash", "Sweet pepper"], ["Okra"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Sweetcorn,Maize", "Sunflower"], ["Soya bean"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Marigold", "Mint", "Carrot", "Tomato"], ["Onion", "Garlic", "Leek"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Peppermint"], ["Cabbage", "Pea", "Tomato", "Onion"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Caraway", "Dwarf french bean", "Onion", "Sage", "Thyme", "Borage"], ["Strawberry"], +1, "wiki_good",
     "traditional", "wikipedia", 1),
    (["Strawberry"], ["Dwarf french bean", "Lettuce", "Onion", "Spinach"], +1, "wiki_good", "traditional",
     "wikipedia", 1),
    (["Anise", "Chamomile"], ["Basil"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Rue", "Thyme"], ["Basil"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Rue"], ["Sage"], -1, "rue_allelo", "traditional", "wikipedia", 1),
    (["Garlic", "Onion", "Leek", "Chives"], ["Sage"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Garlic", "Onion", "Leek", "Chives"], ["Parsley"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Coriander"], ["Anise"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Tarragon"], ["Garlic"], +1, "wiki_good", "traditional", "wikipedia", 1),
    (["Rhubarb"], ["Lovage"], -1, "wiki_bad", "traditional", "wikipedia", 1),
    (["Lovage"], ["Dwarf french bean", "Climbing french bean", "Runner bean", "Broad bean"], +1, "insectary",
     "extension", "umn", 1),
]

# ---------------------------------------------------------------- nombres
LATIN_FIXES = {
    "Peppermint": "Mentha × piperita", "Sunflower": "Helianthus annuus", "Oats": "Avena sativa",
    "Gooseberry": "Ribes uva-crispa", "Wormwood": "Artemisia absinthium", "Charlock": "Sinapis arvensis",
    "Hedge mustard": "Sisymbrium officinale", "Apricot": "Prunus armeniaca", "Tomato": "Solanum lycopersicum",
    "Marjoram": "Origanum majorana", "Parsley": "Petroselinum crispum", "Mexican Marigold": "Tagetes minuta",
    "Taro": "Colocasia esculenta", "Ginger": "Zingiber officinale", "Clover": "Trifolium spp.",
    "Couch grass": "Elymus repens", "Ground elder": "Aegopodium podagraria", "Red cabbage": "B. oleracea capitata f. rubra",
    "Sweet pepper": "Capsicum annuum", "Sweetcorn,Maize": "Zea mays",
}
# Tomados de la BD española, donde ya estaban distinguidos
SPANISH_NAME_FIXES = {
    "Shallot": "Chalota", "Squash": "Calabaza larga", "Mint": "Hierbabuena", "Winter savory": "Hisopillo",
    "Blackberry": "Zarzamora", "Mulberry": "Morera", "Mexican Marigold": "Tagete mexicano",
}
PARENT_FIXES = {"Mexican Marigold": "Flowers"}


# ================================================================ aplicación
class Review:
    def __init__(self, conn, lang):
        self.c = conn
        self.lang = lang
        self.ids = {name: nid for nid, name in conn.execute("SELECT ND_ID, ND_NAME FROM NODE")}
        self.names = {v: k for k, v in self.ids.items()}
        self.log = []
        self._claims = companion_sources.claims()
        self.type_cache = {}

    # -- utilidades
    def nid(self, name):
        if name not in self.ids:
            raise KeyError(f"Planta desconocida en la revisión: {name}")
        return self.ids[name]

    def expand(self, names):
        return None if names is ANY else [self.nid(n) for n in names]

    def type_id(self, key, sign):
        text = R[key][1 if self.lang == "es" else 0]
        if text in self.type_cache:
            return self.type_cache[text]
        row = self.c.execute("SELECT LT_ID FROM LINK_TYPES WHERE LT_DESCRIPTION = ?", (text,)).fetchone()
        if row:
            tid = row[0]
        else:
            kind = "Unknown" if key.startswith("unknown") else ("Good" if sign > 0 else "Bad")
            tid = self.c.execute("INSERT INTO LINK_TYPES (LT_TYPE, LT_DESCRIPTION) VALUES (?, ?)",
                                 (kind, text)).lastrowid
        self.type_cache[text] = tid
        return tid

    def links(self, prim, comp):
        return self.c.execute(
            "SELECT LK_ID, LK_STRENGTH, LK_TYPE, LK_CONFIDENCE, LK_SOURCE FROM LINK "
            "WHERE LK_PRIM = ? AND LK_COMPANION = ? ORDER BY LK_ID", (prim, comp)).fetchall()

    def desc(self, tid):
        r = self.c.execute("SELECT LT_DESCRIPTION FROM LINK_TYPES WHERE LT_ID = ?", (tid,)).fetchone()
        return r[0] if r else ""

    def record(self, action, comp, prim, before, after, conf, source):
        row = {"accion": action, "afecta": self.names.get(comp, comp), "afectada": self.names.get(prim, prim),
               "antes": before, "despues": after, "confianza": conf, "fuente": source}
        if row not in self.log:     # una misma planta puede aparecer en dos reglas
            self.log.append(row)

    # -- pasos
    def schema(self):
        cols = [r[1] for r in self.c.execute("PRAGMA table_info(LINK)")]
        if "LK_CONFIDENCE" not in cols:
            self.c.execute("ALTER TABLE LINK ADD COLUMN LK_CONFIDENCE TEXT")
        if "LK_SOURCE" not in cols:
            self.c.execute("ALTER TABLE LINK ADD COLUMN LK_SOURCE TEXT")
        self.c.execute("CREATE TABLE IF NOT EXISTS SOURCE (SR_KEY TEXT PRIMARY KEY, SR_TITLE TEXT, SR_URL TEXT)")
        self.c.executemany("INSERT OR REPLACE INTO SOURCE VALUES (?, ?, ?)",
                           [(k, t, u) for k, (t, u) in SOURCES.items()])
        self.c.execute("CREATE TABLE IF NOT EXISTS META (MT_KEY TEXT PRIMARY KEY, MT_VALUE TEXT)")

    def already_applied(self):
        try:
            return self.c.execute("SELECT 1 FROM META WHERE MT_KEY = ?", (REVIEW_ID,)).fetchone() is not None
        except sqlite3.OperationalError:
            return False

    def baseline(self):
        unknown = self.c.execute("SELECT LT_ID FROM LINK_TYPES WHERE LT_DESCRIPTION IN "
                                 "('Unknown advantage', 'Ventaja desconocida')").fetchone()
        self.unknown_type = unknown[0] if unknown else -1
        self.c.execute("UPDATE LINK SET LK_CONFIDENCE = CASE WHEN LK_TYPE = ? THEN 'unverified' ELSE 'traditional' END, "
                       "LK_SOURCE = 'cplant' WHERE LK_CONFIDENCE IS NULL", (self.unknown_type,))

    def cleanup_orphans(self):
        n = self.c.execute("DELETE FROM LINK WHERE LK_PRIM NOT IN (SELECT ND_ID FROM NODE) "
                           "OR LK_COMPANION NOT IN (SELECT ND_ID FROM NODE) "
                           "OR LK_TYPE NOT IN (SELECT LT_ID FROM LINK_TYPES)").rowcount
        if n:
            self.record("borrada (huérfana)", "-", "-", f"{n} relaciones a plantas o tipos inexistentes", "", "", "")

    def resolve(self):
        for comp_name, prim_name, sign, key, conf, src, strength in RESOLVE:
            comp, prim = self.nid(comp_name), self.nid(prim_name)
            rows = self.links(prim, comp)
            before = " / ".join(f"{r[1]:+d} {self.desc(r[2])}" for r in rows)
            keep = next((r for r in rows if (r[1] > 0) == (sign > 0)), rows[0] if rows else None)
            for r in rows:
                if r is not keep:
                    self.c.execute("DELETE FROM LINK WHERE LK_ID = ?", (r[0],))
            tid = self.type_id(key, sign)
            if keep:
                self.c.execute("UPDATE LINK SET LK_STRENGTH=?, LK_TYPE=?, LK_CONFIDENCE=?, LK_SOURCE=? WHERE LK_ID=?",
                               (sign * strength, tid, conf, src, keep[0]))
            self.record("contradicción resuelta", comp, prim, before, f"{sign * strength:+d} {R[key][0]}", conf, src)

    def reverse(self):
        for wrong_comp, wrong_prim, key in REVERSE:
            comp, prim = self.nid(wrong_comp), self.nid(wrong_prim)
            for r in self.links(prim, comp):
                if self.links(comp, prim):  # la relación correcta ya existe: sobra la invertida
                    self.c.execute("DELETE FROM LINK WHERE LK_ID = ?", (r[0],))
                    self.record("invertida duplicada, borrada", comp, prim, f"{r[1]:+d} {self.desc(r[2])}",
                                "ya existe en el sentido correcto", "", "")
                else:
                    self.c.execute("UPDATE LINK SET LK_PRIM=?, LK_COMPANION=?, LK_TYPE=? WHERE LK_ID=?",
                                   (comp, prim, self.type_id(key, r[1]), r[0]))
                    self.record("dirección corregida", prim, comp, f"{wrong_comp} → {wrong_prim}",
                                f"{wrong_prim} → {wrong_comp}: {R[key][0]}", r[3], r[4])
        for comp_name, prim_name in MISMATCHED:
            comp, prim = self.nid(comp_name), self.nid(prim_name)
            for r in self.links(prim, comp):
                key = "unknown_good" if r[1] > 0 else "unknown_bad"
                self.c.execute("UPDATE LINK SET LK_TYPE=?, LK_CONFIDENCE='unverified' WHERE LK_ID=?",
                               (self.type_id(key, r[1]), r[0]))
                self.record("descripción incoherente retirada", comp, prim, self.desc(r[2]), R[key][0],
                            "unverified", "cplant")

    def explain_unknown(self):
        rules = [(self.expand(a), self.expand(b), s, k, conf, src) for a, b, s, k, conf, src in RULES]
        rows = self.c.execute("SELECT LK_ID, LK_PRIM, LK_COMPANION, LK_STRENGTH FROM LINK WHERE LK_TYPE = ?",
                              (self.unknown_type,)).fetchall()
        for lid, prim, comp, strength in rows:
            sign = 1 if strength > 0 else -1
            for comps, prims, s, key, conf, src in rules:
                if s == sign and (comps is None or comp in comps) and (prims is None or prim in prims):
                    # Regla genérica (destino "cualquiera"): la fuente respalda el mecanismo, no ese par
                    # concreto, así que la confianza no pasa de "traditional".
                    if prims is None and CONF_RANK[conf] > CONF_RANK["traditional"]:
                        conf = "traditional"
                    self.c.execute("UPDATE LINK SET LK_TYPE=?, LK_CONFIDENCE=?, LK_SOURCE=? WHERE LK_ID=?",
                                   (self.type_id(key, s), conf, src, lid))
                    self.record("motivo añadido", comp, prim, "Unknown advantage", R[key][0], conf, src)
                    break
            else:
                key = "unknown_good" if sign > 0 else "unknown_bad"
                self.c.execute("UPDATE LINK SET LK_TYPE=? WHERE LK_ID=?", (self.type_id(key, sign), lid))

    def add(self):
        conflicts = set()   # pares borrados por conflicto: no se vuelven a crear desde otra regla
        for comps, prims, sign, key, conf, src, strength in ADD:
            for comp in self.expand(comps):
                for prim in self.expand(prims):
                    if comp == prim or (prim, comp) in conflicts:
                        continue
                    rows = self.links(prim, comp)
                    tid = self.type_id(key, sign)
                    if not rows:
                        self.c.execute("INSERT INTO LINK (LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE, LK_CONFIDENCE, "
                                       "LK_SOURCE) VALUES (?,?,?,?,?,?)", (prim, comp, sign * strength, tid, conf, src))
                        self.record("nueva", comp, prim, "", f"{sign * strength:+d} {R[key][0]}", conf, src)
                        continue
                    r = rows[0]
                    if (r[1] > 0) != (sign > 0):
                        if (r[3] or "unverified") == "unverified" and CONF_RANK[conf] >= CONF_RANK["extension"]:
                            # Una fuente de extensión agraria pesa más que una relación sin fuente ni motivo
                            self.c.execute("UPDATE LINK SET LK_STRENGTH=?, LK_TYPE=?, LK_CONFIDENCE=?, LK_SOURCE=? "
                                           "WHERE LK_ID=?", (sign * strength, tid, conf, src, r[0]))
                            self.record("signo corregido por fuente", comp, prim, f"{r[1]:+d} {self.desc(r[2])}",
                                        f"{sign * strength:+d} {R[key][0]}", conf, src)
                            continue
                        # El dataset y la fuente se contradicen. Si las tablas de extensión de
                        # companion_sources.py coinciden con la fuente y ninguna con el dataset, gana la
                        # fuente; si no, nada desempata y se borra (decisiones de Rafa, 2026-11-29).
                        same, other = self.source_votes(comp, prim, sign)
                        if other - {"wikipedia"} and not same:
                            win = next(k for k in ["ucanr-tulare", "wvu", "arizona", "wikipedia"] if k in other)
                            self.c.execute("UPDATE LINK SET LK_STRENGTH=?, LK_TYPE=?, LK_CONFIDENCE='traditional', "
                                           "LK_SOURCE=? WHERE LK_ID=?", (sign, tid, win, r[0]))
                            self.record("conflicto resuelto por fuentes", comp, prim, f"{r[1]:+d} {self.desc(r[2])}",
                                        f"{sign:+d} {R[key][0]} ({', '.join(sorted(other))})", "traditional", win)
                            continue
                        self.c.execute("DELETE FROM LINK WHERE LK_ID=?", (r[0],))
                        conflicts.add((prim, comp))
                        self.record("borrada (conflicto entre fuentes)", comp, prim, f"{r[1]:+d} {self.desc(r[2])}",
                                    f"la fuente dice {sign:+d} {R[key][0]}", conf, src)
                        continue
                    old_conf = r[3] or "unverified"
                    if old_conf != "unverified" and CONF_RANK[conf] <= CONF_RANK[old_conf]:
                        continue  # ya tiene un motivo igual o mejor documentado
                    # Un motivo genérico ("citada como buena compañera") no sustituye a uno concreto
                    generic = key in ("wiki_good", "wiki_bad")
                    new_tid = r[2] if generic and old_conf != "unverified" else tid
                    new_strength = r[1] if abs(r[1]) >= strength else sign * strength
                    self.c.execute("UPDATE LINK SET LK_TYPE=?, LK_CONFIDENCE=?, LK_SOURCE=?, LK_STRENGTH=? "
                                   "WHERE LK_ID=?", (new_tid, conf, src, new_strength, r[0]))
                    self.record("confirmada por fuente", comp, prim, f"{r[1]:+d} {self.desc(r[2])} [{old_conf}]",
                                f"{new_strength:+d} {self.desc(new_tid)} [{conf}]", conf, src)

    def names_fix(self):
        for name, lat in LATIN_FIXES.items():
            if name in self.ids:
                self.c.execute("UPDATE NODE SET ND_NAME_LAT = ? WHERE ND_NAME = ?", (lat, name))
        for name, es in SPANISH_NAME_FIXES.items():
            self.c.execute("UPDATE NODE SET ND_NAME_ES = ? WHERE ND_NAME = ?", (es, name))
        for name, parent in PARENT_FIXES.items():
            self.c.execute("UPDATE NODE SET ND_PARENT = ? WHERE ND_NAME = ?", (parent, name))

    def remove_unreliable(self):
        """"Favorece el mildiu" en plantas que no son solanáceas: el mildiu de tomate y patata
        (Phytophthora infestans) sólo ataca solanáceas, así que esa relación no se sostiene."""
        rows = self.c.execute(
            "SELECT LK_ID, LK_PRIM, LK_COMPANION, LK_STRENGTH FROM LINK JOIN LINK_TYPES ON LT_ID = LK_TYPE "
            "WHERE LT_DESCRIPTION IN ('Encourages blight', 'Favorece el mildiu') AND LK_SOURCE = 'cplant'").fetchall()
        for lid, prim, comp, strength in rows:
            if self.names.get(comp) in SOLANACEAE:
                continue
            self.c.execute("DELETE FROM LINK WHERE LK_ID=?", (lid,))
            self.record("borrada (no fiable)", comp, prim, f"{strength:+d} Encourages blight",
                        "el mildiu de tomate y patata sólo ataca solanáceas", "", "rhs-blight")

    def source_votes(self, comp, prim, sign):
        """Fuentes de companion_sources.py que dicen lo contrario y lo mismo que `sign` para comp -> prim.
        Devuelve (fuentes con el signo del dataset, fuentes con `sign`)."""
        directed, undirected = self._claims
        p, q = self.names.get(prim), self.names.get(comp)
        votes = {1: set(), -1: set()}
        for store in (directed.get((q, p), {}), undirected.get(frozenset((p, q)), {})):
            for sg, srcs in store.items():
                votes[sg] |= srcs
        return votes[-sign], votes[sign]

    def verify_unverified(self):
        """Contrasta las relaciones sin fuente con las tablas de companion_sources.py.
        - Una fuente dice lo mismo: pasa a "traditional" con esa fuente.
        - Una fuente dice lo contrario y ninguna respalda el signo original (en ningún sentido):
          se cambia al signo de la fuente.
        - Las fuentes no se ponen de acuerdo: se queda igual.
        - Ninguna fuente habla del par, pero la relación inversa sí tiene fuente: se marca como
          "sólo consta como inversa", porque el dataset original copiaba muchas relaciones en
          los dos sentidos.
        """
        directed, undirected = self._claims
        order = ["ucanr-tulare", "wvu", "arizona", "wikipedia"]
        unsourced = []
        rows = self.c.execute("SELECT LK_ID, LK_PRIM, LK_COMPANION, LK_STRENGTH FROM LINK "
                              "WHERE LK_CONFIDENCE = 'unverified'").fetchall()
        for lid, prim, comp, strength in rows:
            p, q = self.names.get(prim), self.names.get(comp)
            sign = 1 if strength > 0 else -1
            fwd = directed.get((q, p), {})
            und = undirected.get(frozenset((p, q)), {})
            pos = fwd.get(1, set()) | und.get(1, set())
            neg = fwd.get(-1, set()) | und.get(-1, set())
            back = directed.get((p, q), {})      # la fuente habla del sentido contrario
            pick = lambda srcs: next(k for k in order if k in srcs)
            if pos and neg:
                self.record("sin cambios (fuentes en desacuerdo)", comp, prim, f"{strength:+d}",
                            "a favor: " + ", ".join(sorted(pos)) + "; en contra: " + ", ".join(sorted(neg)),
                            "unverified", "cplant")
                continue
            same, other = (pos, neg) if sign > 0 else (neg, pos)
            if same:
                directed_src = fwd.get(sign, set())
                key = ("wiki_good" if directed_src else "chart_good") if sign > 0 else "wiki_bad"
                src = pick(directed_src or same)
                self.c.execute("UPDATE LINK SET LK_TYPE=?, LK_CONFIDENCE='traditional', LK_SOURCE=? WHERE LK_ID=?",
                               (self.type_id(key, sign), src, lid))
                self.record("verificada por fuente", comp, prim, f"{strength:+d} sin fuente",
                            f"{strength:+d} {R[key][0]} ({', '.join(sorted(same))})", "traditional", src)
            elif other and sign not in back:
                new = -sign
                key = ("wiki_good" if fwd.get(new) else "chart_good") if new > 0 else "wiki_bad"
                src = pick(fwd.get(new) or other)
                self.c.execute("UPDATE LINK SET LK_STRENGTH=?, LK_TYPE=?, LK_CONFIDENCE='traditional', LK_SOURCE=? "
                               "WHERE LK_ID=?", (new, self.type_id(key, new), src, lid))
                self.record("signo corregido por fuente", comp, prim, f"{strength:+d} sin fuente",
                            f"{new:+d} {R[key][0]} ({', '.join(sorted(other))})", "traditional", src)
            elif other:
                self.record("sin cambios (fuentes en desacuerdo)", comp, prim, f"{strength:+d}",
                            "en contra: " + ", ".join(sorted(other)) + "; a favor en sentido inverso",
                            "unverified", "cplant")
            else:
                unsourced.append((lid, prim, comp, sign))
        # Segunda pasada, cuando ya se sabe qué inversas han quedado verificadas
        for lid, prim, comp, sign in unsourced:
            rev = self.c.execute("SELECT LK_STRENGTH, LK_CONFIDENCE FROM LINK WHERE LK_PRIM=? AND LK_COMPANION=?",
                                 (comp, prim)).fetchone()
            if rev and rev[1] != "unverified" and (rev[0] > 0) == (sign > 0):
                # Sólo es la copia en sentido inverso de una relación documentada: se borra
                # (decisión de Rafa, 2026-11-29).
                self.c.execute("DELETE FROM LINK WHERE LK_ID=?", (lid,))
                self.record("borrada (sólo copia inversa)", comp, prim, f"{sign:+d} sin fuente",
                            "sólo la relación inversa tiene fuente", "unverified", "cplant")

    def run(self):
        if self.already_applied():
            return False
        with self.c:
            self.schema()
            self.baseline()
            self.cleanup_orphans()
            self.resolve()
            self.reverse()
            self.explain_unknown()
            self.add()
            self.remove_unreliable()
            self.verify_unverified()
            self.names_fix()
            # Tipos que ya no usa ninguna relación
            self.c.execute("DELETE FROM LINK_TYPES WHERE LT_ID NOT IN (SELECT LK_TYPE FROM LINK)")
            self.c.execute("INSERT INTO META VALUES (?, datetime('now'))", (REVIEW_ID,))
        return True


def summary(conn):
    total = conn.execute("SELECT COUNT(*) FROM LINK").fetchone()[0]
    by_conf = dict(conn.execute("SELECT LK_CONFIDENCE, COUNT(*) FROM LINK GROUP BY 1"))
    dup = conn.execute("SELECT COUNT(*) FROM (SELECT 1 FROM LINK GROUP BY LK_PRIM, LK_COMPANION HAVING COUNT(*) > 1)").fetchone()[0]
    return total, by_conf, dup


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("db")
    ap.add_argument("--lang", choices=["en", "es"], default="en", help="idioma de las descripciones de la BD")
    ap.add_argument("--report", help="CSV con todos los cambios")
    args = ap.parse_args()

    conn = sqlite3.connect(args.db)
    review = Review(conn, args.lang)
    if not review.run():
        print(f"{args.db}: la revisión {REVIEW_ID} ya estaba aplicada")
        return
    total, by_conf, dup = summary(conn)
    counts = {}
    for row in review.log:
        counts[row["accion"]] = counts.get(row["accion"], 0) + 1
    print(f"{args.db}: {total} relaciones; confianza {by_conf}; pares duplicados {dup}")
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v}")
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        with open(args.report, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["accion", "afecta", "afectada", "antes", "despues", "confianza", "fuente"])
            w.writeheader()
            w.writerows(review.log)


if __name__ == "__main__":
    sys.exit(main())
