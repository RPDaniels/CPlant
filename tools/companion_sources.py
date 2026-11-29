"""Tablas de asociaciones de cuatro fuentes, transcritas a los nombres de la BD de CPlant.

Las usa tools/review_relations.py para verificar las relaciones que sólo estaban en el dataset
original. Las fuentes son listas de horticultura tradicional (las propias guías de extensión
dicen que el asociacionismo "no es una ciencia probada"), así que lo que confirman queda con
confianza "traditional", nunca más.

Reglas de transcripción:
- Sólo se recoge lo que la fuente dice para una planta concreta o un grupo nombrado
  ("cabbage family", "beans", "alliums"). Frases vagas ("most vegetables", "aromatic herbs",
  "almost everything") se ignoran.
- Wikipedia distingue el sentido (Helps / Helped by); las tablas de extensión no
  ("compañeras" / "no plantar al lado"), así que sus pares se tratan como no dirigidos.
- "Avoid" / "bad" se trata siempre como incompatibilidad mutua.
- No se asimilan especies distintas: pigweed de Wikipedia sí es Amaranthus retroflexus (el
  Amaranth de la BD), pero hairy vetch (Vicia villosa) no es el Hairy tare de la BD
  (V. hirsuta), "sweet potato" no es Yam, "calendula" no es Marigold (Tagetes) y "field mustard"
  no se asimila a Charlock.
"""

BEANS = ["Dwarf french bean", "Climbing french bean", "Runner bean"]
BUSH = ["Dwarf french bean"]
POLE = ["Climbing french bean", "Runner bean"]
BRASSICAS = ["Broccoli", "Brussels sprouts", "Cabbage", "Cauliflower", "Chinese cabbage", "Early cabbage",
             "Kale", "Kohlrabi", "Red cabbage", "Swede", "Turnip"]
CABBAGES = ["Cabbage", "Early cabbage", "Red cabbage"]
ALLIUMS = ["Chives", "Garlic", "Leek", "Onion", "Shallot"]
CUCURBITS = ["Cucumber", "Ridge cucumber", "Marrow, courgette", "Melon", "Pumpkin", "Squash", "Watermelon"]
SQUASHES = ["Marrow, courgette", "Pumpkin", "Squash"]           # Wikipedia: Cucurbita spp.
SUMMER_SQUASH = ["Marrow, courgette", "Squash"]                 # tablas de extensión: "squash"
CUCUMBERS = ["Cucumber", "Ridge cucumber"]
NIGHTSHADES = ["Aubergine", "Chilli pepper", "Potato", "Sweet pepper", "Tomato"]
PEPPERS = ["Chilli pepper", "Sweet pepper"]
CORN = ["Sweetcorn,Maize"]
FENNELS = ["Fennel", "Florence fennel"]
MINTS = ["Mint", "Peppermint"]
TARRAGONS = ["Tarragon", "French tarragon"]
TURNIPS = ["Turnip", "Swede"]
FRUIT_TREES = ["Apple", "Apricot", "Cherry", "Nectarine", "Peach", "Pear", "Plum", "Quince"]
STONE_FRUIT = ["Apricot", "Cherry", "Nectarine", "Peach", "Plum"]
BRAMBLES = ["Raspberry", "Blackberry", "Currant", "Gooseberry"]
GRAINS = ["Wheat", "Oats", "Barley"]

SOURCES = {
    "wvu": ("Harris, N. y Streets, J. Companion planting. West Virginia University Extension (revisado 2022)",
            "https://extension.wvu.edu/lawn-gardening-pests/gardening/garden-management/companion-planting"),
    "ucanr-tulare": ("UC Master Gardeners of Tulare and Kings Counties, Companion planting chart (UC ANR)",
                     "https://ucanr.edu/node/170737"),
    "arizona": ("The Art of Companion Planting. UA Master Gardener Association / Yavapai County Cooperative "
                "Extension (2023)",
                "https://extension.arizona.edu/sites/default/files/attachment/CompanionPlantingApr2023.pdf"),
}

# Wikipedia, List of companion plants (noviembre de 2026): fila -> (helps, helped_by, avoid)
WIKIPEDIA = [
    (["Aubergine"], BEANS + PEPPERS + ["Tomato"],
     ["Marigold", "Catmint", "Amaranth", "Dwarf french bean", "Climbing french bean", "Thyme"] + TARRAGONS + MINTS, []),
    (["Beet"], BUSH + BRASSICAS + ["Lettuce", "Onion"],
     BUSH + ["Onion", "Kohlrabi", "Catmint", "Garlic", "Mint"], POLE),
    (BUSH, ["Cucumber", "Strawberry"], ["Celery", "Strawberry"] + GRAINS, ["Soya bean"]),
    (POLE, [], ["Radish"] + CORN, BRASSICAS),
    (["Broad bean"], [], ["Strawberry", "Celery"], []),
    (BRASSICAS, ["Onion"],
     ["Beet", "Spinach", "Swiss chard", "Celery", "Chamomile", "Marigold", "Dill", "Sage", "Pea", "Rosemary", "Garlic",
      "Potato", "Nasturtium", "Borage", "Hyssop", "Tomato", "Thyme", "Wormwood", "Southernwood", "Clover"]
     + MINTS + ALLIUMS + BEANS, []),
    (["Broccoli"], ["Lettuce"], ["Beet", "Dill", "Onion", "Tomato", "Turnip", "Clover"], []),
    (["Brussels sprouts"], [], ["Sage", "Thyme", "Clover"], []),
    (CABBAGES, BEANS + ["Celery"],
     BEANS + ["Clover", "Chamomile", "Nasturtium", "Dill", "Coriander", "Hyssop", "Onion", "Beet", "Mint", "Rosemary",
              "Sage", "Thyme"], ["Grape"]),
    (["Carrot"], ["Tomato", "Lettuce"] + ALLIUMS + BEANS,
     ["Lettuce", "Rosemary", "Wormwood", "Sage", "Flax"] + ALLIUMS + BEANS, ["Dill", "Parsnip", "Radish"]),
    (["Cauliflower"], BEANS + ["Celery", "Spinach", "Pea"],
     ["Chinese cabbage", "Marigold", "Sunflower", "Spinach", "Pea"], []),
    (["Celery"], BUSH + BRASSICAS + ["Cucumber"], ["Leek", "Tomato", "Cauliflower", "Cabbage"] + BUSH, CORN),
    (["Swiss chard"], BRASSICAS, [], []),
    (PEPPERS, ["Okra"], BEANS + ["Tomato", "Okra", "Sunflower", "Onion", "Clover", "Basil"],
     BEANS + ["Kale", "Cabbage", "Brussels sprouts"]),
    (["Chives"], ["Apple", "Carrot", "Grape", "Rose", "Tomato", "Mustard"] + BRASSICAS, ["Carrot"], BEANS + ["Pea"]),
    (["Coriander"], ["Anise", "Cabbage", "Spinach", "Lettuce", "Tomato"], BEANS + ["Pea"], []),
    (CUCUMBERS, BEANS + ["Kohlrabi", "Lettuce"],
     ["Kohlrabi", "Nasturtium", "Radish", "Marigold", "Sunflower", "Pea", "Chamomile", "Beet", "Carrot", "Dill",
      "Onion", "Garlic", "Celery"] + BEANS, ["Potato"]),
    (CUCURBITS, CORN, CORN, []),
    (["Garlic"], BRASSICAS + ["Beet", "Rose", "Tomato", "Cucumber", "Lettuce", "Celery", "Pea", "Potato"],
     TARRAGONS + ["Pea"], ["Grape"]),
    (["Kohlrabi"], ["Onion", "Beet", "Cucumber"], ["Beet", "Cucumber"], []),
    (["Leek"], ["Carrot", "Celery", "Onion", "Tomato"], ["Carrot", "Clover"], ["Swiss chard"]),
    (["Lettuce"], BEANS + ["Beet", "Okra", "Onion", "Radish", "Broccoli", "Carrot"],
     BEANS + ["Radish", "Beet", "Dill", "Kohlrabi", "Onion", "Carrot", "Cucumber", "Strawberry", "Broccoli", "Thyme",
              "Nasturtium", "Coriander"], ["Celery", "Cabbage", "Parsley"]),
    (["Melon"], [], ["Chamomile", "Amaranth", "Summer savory"], []),
    (["Mustard"], BEANS + FRUIT_TREES + ["Cabbage", "Cauliflower", "Grape", "Radish", "Brussels sprouts", "Turnip"],
     [], []),
    (["Okra"], ["Tomato"] + PEPPERS, BEANS + SQUASHES + PEPPERS + ["Lettuce"], []),
    (["Onion"], BRASSICAS + PEPPERS + ["Beet", "Carrot", "Lettuce", "Cucumber", "Strawberry"],
     BRASSICAS + ["Carrot", "Beet", "Dill", "Lettuce", "Strawberry", "Summer savory", "Chamomile"],
     BEANS + ["Pea", "Broad bean"]),
    (["Parsnip"], FRUIT_TREES, [], []),
    (["Pea"], ["Turnip", "Cauliflower", "Garlic"], ["Turnip", "Cauliflower", "Garlic"] + MINTS, []),
    (["Potato"], BRASSICAS + BEANS + CORN + ["Pea"],
     BEANS + ["Horseradish", "Deadnettle", "Marigold", "Pea", "Onion", "Garlic", "Thyme", "Clover"],
     ["Orache", "Carrot", "Cucumber", "Pumpkin", "Raspberry", "Squash", "Sunflower", "Tomato"]),
    (["Pumpkin"], CORN + BEANS, ["Catmint", "Tansy", "Radish", "Nasturtium"], ["Potato"]),
    (["Radish"], SQUASHES + BEANS + ["Aubergine", "Cucumber", "Lettuce", "Pea"],
     ["Chervil", "Lettuce", "Nasturtium"], ["Grape"]),
    (TURNIPS, ["Pea", "Broccoli"], ["Pea"], ["Hedge mustard", "Knotweed"]),
    (["Soya bean"], [], CORN + ["Sunflower"], []),
    (["Spinach"], BRASSICAS, BEANS + ["Strawberry", "Pea"], []),
    (SQUASHES, CORN + BEANS + ["Okra"], BEANS + ["Borage", "Catmint", "Tansy", "Radish", "Marigold", "Nasturtium"], []),
    (["Tomato"], PEPPERS + ["Celery", "Rose", "Asparagus"],
     BEANS + ALLIUMS + MINTS + SQUASHES + CORN
     + ["Asparagus", "Basil", "Bergamot", "Parsley", "Marigold", "Celery", "Nasturtium", "Borage", "Coriander",
        "Mustard", "Barley", "Carrot", "Aubergine", "Okra", "Sage", "Thyme", "Cucumber"],
     FENNELS + PEPPERS + BRASSICAS + CORN + ["Walnut", "Pea", "Dill", "Potato", "Beet", "Rosemary"]),
    (NIGHTSHADES, [], ["Carrot"] + ALLIUMS + MINTS, BEANS + CORN + FENNELS + BRASSICAS + ["Walnut", "Dill"]),
    (["Apple"], [], ["Clover", "Chives", "Garlic", "Leek", "Nasturtium", "Southernwood", "Comfrey"], ["Walnut"]),
    (["Apricot"], [], [], PEPPERS),
    (["Blueberry"], [], ["Strawberry", "Clover", "Bay", "Yarrow"], ["Tomato"]),
    (["Grape"], [], BEANS + ["Hyssop", "Basil", "Chives", "Mustard", "Clover", "Pea", "Blackberry"],
     ["Cabbage", "Garlic", "Radish"]),
    (["Strawberry"], BUSH + ["Lettuce", "Onion", "Spinach"],
     BUSH + ["Caraway", "Onion", "Sage", "Thyme", "Borage"],
     BRASSICAS + PEPPERS + BRAMBLES + STONE_FRUIT
     + ["Tomato", "Potato", "Aubergine", "Melon", "Okra", "Mint", "Chrysanthemum", "Rose"]),
    (["Walnut"], [], [], ["Apple"] + NIGHTSHADES),
    (FRUIT_TREES, [], ALLIUMS + ["Tansy", "Nasturtium", "Marigold", "Marjoram", "Lemon balm", "Mustard", "Dandelion",
                                 "Borage"], []),
    (["Anise"], [], ["Coriander"], []),
    (["Basil"], PEPPERS + ["Tomato", "Asparagus", "Grape"], ["Chamomile", "Anise"], ["Rue", "Thyme"]),
    (["Borage"], BEANS + CUCURBITS + FRUIT_TREES + ["Strawberry", "Tomato", "Cabbage"], [], []),
    (["Caraway"], ["Strawberry"], [], ["Dill"]),
    (["Catmint"], ["Aubergine"], [], []),
    (["Chamomile"], BRASSICAS + ["Cucumber", "Wheat", "Onion"], [], []),
    (["Chervil"], ["Radish", "Lettuce", "Broccoli"], [], ["Radish"]),
    (["Dill"], BRASSICAS + CORN + ["Fennel", "Lettuce", "Onion", "Cucumber"], ["Fennel"], ["Carrot"]),
    (["Fennel"], ["Dill"], ["Dill"], []),
    (["Hyssop"], BRASSICAS + ["Grape"], [], ["Radish"]),
    (["Lavender"], BRASSICAS + SQUASHES + ["Chamomile", "Lettuce", "Onion", "Tomato", "Thyme", "Marjoram", "Sage",
                                           "Rosemary", "Basil", "Lemon balm"], [], []),
    (["Lovage"], BEANS, [], ["Rhubarb"]),
    (MINTS, ALLIUMS + BRASSICAS + ["Pea", "Tomato"], [], []),
    (["Parsley"], CORN + ["Asparagus", "Tomato"], ["Apple", "Asparagus", "Rose"], ALLIUMS + ["Lettuce"]),
    (["Rosemary"], BRASSICAS + BEANS + ["Carrot", "Thyme"], [], []),
    (["Sage"], BRASSICAS + BEANS + ["Rosemary", "Carrot", "Strawberry", "Tomato", "Marjoram"], [], ALLIUMS + ["Rue"]),
    (["Southernwood"], BRASSICAS + FRUIT_TREES, [], []),
    (["Nettle"], ["Chamomile", "Mint", "Broccoli", "Tomato", "Valerian", "Angelica", "Marjoram", "Sage",
                  "Peppermint"], [], []),
    (["Summer savory"], BEANS + ["Melon", "Onion"], [], []),
    (TARRAGONS, ["Aubergine"], [], []),
    (["Thyme"], BRASSICAS + ["Aubergine", "Potato", "Strawberry", "Tomato"], [], []),
    (["Wormwood"], BRASSICAS + ["Carrot"], [], []),
    (["Bergamot"], ["Tomato"], [], []),
    (["Marigold"], PEPPERS + CUCURBITS + ALLIUMS + BRASSICAS + ["Tomato", "Potato", "Rose"], ["Rose"], []),
    (["Nasturtium"], BEANS + SQUASHES + FRUIT_TREES + BRASSICAS + ["Tomato", "Radish", "Cucumber"], [],
     ["Cauliflower"]),
    (["Sunflower"], PEPPERS + CORN + ["Cucumber", "Soya bean", "Tomato"], [], POLE),
    (["Sweet pea"], ["Rose", "Lavender", "Catmint"], BRASSICAS + ["Spinach"], []),
    (["Tansy"], BEANS + CUCURBITS + FRUIT_TREES + CORN + ["Raspberry", "Blackberry", "Rose"], [], []),
    (CORN, BEANS + CUCURBITS + ["Soya bean", "Tomato"],
     BEANS + CUCURBITS + ["Sunflower", "Dill", "Pea", "Soya bean", "Peanut", "Clover", "Amaranth", "Morning glory",
                          "Parsley", "Potato"], ["Tomato", "Celery"]),
    (["Rose"], [], ["Chives", "Garlic", "Marigold"], []),
    (["Peanut"], BEANS + CORN + ["Cucumber", "Aubergine", "Lettuce", "Marigold", "Melon", "Sunflower"], [], []),
]

# Tablas de extensión sin sentido: (fuente, fila, compañeras, no plantar al lado)
CHARTS = [
    ("wvu", ["Asparagus"], ["Tomato", "Basil", "Parsley"], []),
    ("wvu", BEANS, [], ["Onion", "Garlic", "Gladiolus"]),
    ("wvu", BRASSICAS, ["Sage", "Beet", "Peppermint", "Rosemary", "Swiss chard", "Spinach", "Sunflower", "Nasturtium",
                        "Dill"] + CORN + ALLIUMS, FENNELS + POLE + ["Dill", "Strawberry", "Tomato"]),
    ("wvu", ["Melon"], CORN + ["Sunflower"], ["Potato"]),
    ("wvu", ["Celery"], ALLIUMS + BRASSICAS + BUSH + ["Tomato", "Nasturtium"], []),
    ("wvu", CORN, BEANS + ["Potato", "Pea", "Pumpkin", "Cucumber", "Squash"], ["Tomato"]),
    ("wvu", CUCUMBERS, BEANS + CORN + BRASSICAS + ["Pea", "Sunflower", "Radish"], ["Potato"]),
    ("wvu", ["Aubergine"], BEANS + ["Marigold"], ["Potato"]),
    ("wvu", ["Lettuce"], ["Carrot", "Radish", "Strawberry", "Cucumber", "Onion"], []),
    ("wvu", ALLIUMS, BRASSICAS + ["Beet", "Carrot", "Lettuce", "Tomato", "Strawberry", "Summer savory", "Asparagus"],
     BEANS + ["Pea"]),
    ("wvu", ["Potato"], BEANS + CORN + BRASSICAS + ["Marigold", "Horseradish", "Pea"],
     ["Pumpkin", "Squash", "Tomato", "Cucumber", "Sunflower", "Raspberry"]),
    ("wvu", ["Spinach"], ["Strawberry"], []),
    ("wvu", SUMMER_SQUASH, CORN + ["Nasturtium", "Radish", "Marigold"], []),
    ("wvu", ["Strawberry"], BUSH + ["Spinach", "Borage", "Lettuce"], ["Cabbage"]),
    ("wvu", ["Tomato"], ["Parsley", "Dill", "Basil"], BRASSICAS + ["Potato", "Fennel"]),
    ("ucanr-tulare", ["Asparagus"], ["Tomato", "Parsley", "Basil"], []),
    ("ucanr-tulare", BEANS, [], ["Onion", "Garlic", "Gladiolus"]),
    ("ucanr-tulare", BUSH, CORN + ["Potato", "Cucumber", "Strawberry", "Celery", "Summer savory"], ALLIUMS),
    ("ucanr-tulare", POLE, CORN + ["Summer savory", "Radish"], ["Onion", "Beet", "Kohlrabi", "Sunflower"]),
    ("ucanr-tulare", ["Beet"], BRASSICAS + ALLIUMS + ["Lettuce"], POLE),
    ("ucanr-tulare", BRASSICAS, ["Celery", "Beet", "Chamomile", "Spinach", "Swiss chard"] + ALLIUMS,
     POLE + ["Strawberry", "Tomato"]),
    ("ucanr-tulare", ["Carrot"], ALLIUMS + ["Pea", "Lettuce", "Rosemary", "Sage", "Tomato"], ["Dill"]),
    ("ucanr-tulare", ["Celery"], ALLIUMS + BRASSICAS + BUSH + ["Tomato", "Nasturtium"], CORN),
    ("ucanr-tulare", CORN, BEANS + ["Potato", "Pea", "Pumpkin", "Cucumber", "Squash"], ["Tomato"]),
    ("ucanr-tulare", CUCUMBERS, BEANS + CORN + ["Pea", "Sunflower", "Radish"], ["Potato"]),
    ("ucanr-tulare", ["Aubergine"], BEANS + ["Marigold"], []),
    ("ucanr-tulare", ["Lettuce"], ["Carrot", "Radish", "Strawberry", "Cucumber"], FENNELS + BRASSICAS + ["Parsley"]),
    ("ucanr-tulare", ALLIUMS, BRASSICAS + ["Beet", "Carrot", "Lettuce", "Summer savory"], BEANS + ["Pea"]),
    ("ucanr-tulare", ["Parsley"], ["Tomato", "Asparagus"], []),
    ("ucanr-tulare", ["Pea"], BEANS + CORN + ["Carrot", "Radish", "Turnip", "Cucumber"],
     ALLIUMS + ["Gladiolus", "Potato"]),
    ("ucanr-tulare", ["Potato"], BEANS + CORN + BRASSICAS + ["Marigold", "Horseradish"],
     ["Pumpkin", "Squash", "Tomato", "Cucumber", "Sunflower"]),
    ("ucanr-tulare", ["Pumpkin"], CORN + ["Marigold"], ["Potato"]),
    ("ucanr-tulare", ["Radish"], ["Pea", "Nasturtium", "Lettuce", "Cucumber"], ["Hyssop"]),
    ("ucanr-tulare", ["Spinach"], ["Strawberry", "Broad bean"], []),
    ("ucanr-tulare", SUMMER_SQUASH, CORN + ["Nasturtium", "Marigold"], ["Potato"]),
    ("ucanr-tulare", ["Tomato"], ALLIUMS + ["Basil", "Nasturtium", "Marigold", "Cucumber", "Carrot", "Asparagus",
                                            "Parsley"], CORN + BRASSICAS + ["Potato", "Fennel"]),
    ("ucanr-tulare", ["Turnip"], ["Pea"], ["Potato"]),
]

# Afirmaciones con sentido de la guía de Arizona: (afecta, afectada, signo)
ARIZONA = [
    ("Basil", "Tomato", +1), ("Tomato", "Carrot", +1), ("Onion", "Carrot", +1), ("Carrot", "Onion", +1),
    ("Marigold", "Potato", +1), ("Marigold", "Marrow, courgette", +1), ("Nasturtium", "Marrow, courgette", +1),
    ("Chamomile", "Cucumber", +1), ("Chives", "Lettuce", +1), ("Garlic", "Rose", +1),
    ("Sweetcorn,Maize", "Climbing french bean", +1), ("Climbing french bean", "Sweetcorn,Maize", +1),
    ("Chervil", "Radish", +1), ("Borage", "Strawberry", +1), ("Thyme", "Aubergine", +1), ("Dill", "Aubergine", +1),
    ("Coriander", "Aubergine", +1), ("Nasturtium", "Cabbage", +1), ("Mustard", "Cabbage", +1),
    ("Tomato", "Dwarf french bean", -1), ("Onion", "Dwarf french bean", -1), ("Chives", "Dwarf french bean", -1),
    ("Garlic", "Dwarf french bean", -1), ("Leek", "Dwarf french bean", -1), ("Sunflower", "Potato", -1),
    ("Fennel", "Aubergine", -1),
]


FAMILY_ROWS = (BRASSICAS, CUCURBITS, NIGHTSHADES, FRUIT_TREES)


def claims():
    """Devuelve (dirigidas, no_dirigidas):
    dirigidas[(afecta, afectada)] = {signo: set(fuentes)}
    no_dirigidas[frozenset({a, b})] = {signo: set(fuentes)}

    Las filas de familia de Wikipedia ("Brassicas", "Nightshades"...) sólo cuentan para un par
    si ninguna fila de planta concreta habla de ese par: por ejemplo, la fila Potato dice que
    ayuda a las brasicáceas y la fila Nightshades dice que se eviten, y gana la de Potato."""
    directed, undirected = {}, {}
    fam_directed, fam_undirected = {}, {}

    def put(store, key, sign, src):
        store.setdefault(key, {}).setdefault(sign, set()).add(src)

    for rows, helps, helped_by, avoid in WIKIPEDIA:
        fam = any(rows is f for f in FAMILY_ROWS)
        d, u = (fam_directed, fam_undirected) if fam else (directed, undirected)
        for r in rows:
            for x in helps:
                if x != r:
                    put(d, (r, x), +1, "wikipedia")
            for x in helped_by:
                if x != r:
                    put(d, (x, r), +1, "wikipedia")
            for x in avoid:
                if x != r:
                    put(u, frozenset((r, x)), -1, "wikipedia")
    for src, rows, good, bad in CHARTS:
        for r in rows:
            for x in good:
                if x != r:
                    put(undirected, frozenset((r, x)), +1, src)
            for x in bad:
                if x != r:
                    put(undirected, frozenset((r, x)), -1, src)
    for a, b, s in ARIZONA:
        put(directed, (a, b), s, "arizona")

    specific = {frozenset(k) for k in directed} | set(undirected)
    for k, v in fam_directed.items():
        if frozenset(k) not in specific:
            for sign, srcs in v.items():
                for src in srcs:
                    put(directed, k, sign, src)
    for k, v in fam_undirected.items():
        if k not in specific:
            for sign, srcs in v.items():
                for src in srcs:
                    put(undirected, k, sign, src)
    return directed, undirected
