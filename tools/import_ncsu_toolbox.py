"""Añade a data/plant_traits.csv la ficha de nicho del NC State Extension Gardener Plant Toolbox.

    python tools/import_ncsu_toolbox.py fichas.json

fichas.json: {url: {"title": ..., "Light": [...], "Soil Texture": [...], "Soil pH": [...],
"Soil Drainage": [...], "Available Space To Plant": [...], "USDA Plant Hardiness Zone": ["4a, 4b, ..."],
"Life Cycle": [...], "Family": [...]}} con los valores tal como los lista cada página.

Es idempotente: borra las filas con fuente ncsu-toolbox y las vuelve a escribir.
No pisa datos de otras fuentes que ya existan para el mismo campo (p. ej. el pH de UConn,
que es numérico y más preciso, o la familia de las guías de rotación).
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAITS = os.path.join(ROOT, "data", "plant_traits.csv")
SRC = "ncsu-toolbox"

# página (slug) -> plantas del catálogo y nota sobre la correspondencia
MAP = {
    "achillea-millefolium": [("Yarrow", "el catálogo dice sólo Achillea")],
    "aegopodium-podagraria": [("Ground elder", "")],
    "allium-cepa": [("Onion", ""), ("Shallot", "la página de Allium cepa incluye la chalota entre sus nombres")],
    "allium-sativum": [("Garlic", "")],
    "allium-schoenoprasum": [("Chives", "")],
    "amaranthus-retroflexus": [("Amaranth", "")],
    "anethum-graveolens": [("Dill", "")],
    "angelica-archangelica": [("Angelica", "")],
    "anthriscus-cerefolium": [("Chervil", "")],
    "armoracia-rusticana": [("Horseradish", "")],
    "artemisia-abrotanum": [("Southernwood", "")],
    "artemisia-absinthium": [("Wormwood", "")],
    "artemisia-dracunculus": [("Tarragon", ""), ("French tarragon", "ficha de la especie, no de la variedad sativa")],
    "avena-sativa": [("Oats", "")],
    "borago-officinalis": [("Borage", "")],
    "brassica-napus-napobrassica-group": [("Swede", "")],
    "brassica-oleracea-brussels-sprouts-group": [("Brussels sprouts", "")],
    "brassica-oleracea-cabbage-group": [("Cabbage", ""), ("Early cabbage", "ficha del grupo Cabbage"), ("Red cabbage", "ficha del grupo Cabbage")],
    "brassica-oleracea-cauliflower-broccoli-group": [("Broccoli", "ficha común de coliflor y brócoli"), ("Cauliflower", "ficha común de coliflor y brócoli")],
    "brassica-oleracea-kale-group": [("Kale", "")],
    "brassica-oleracea-kohlrabi-group": [("Kohlrabi", "")],
    "brassica-rapa-pekinensis-group": [("Chinese cabbage", "")],
    "brassica-rapa-rapifera-group": [("Turnip", "")],
    "carum-carvi": [("Caraway", "")],
    "chamaemelum-nobile": [("Chamomile", "")],
    "citrus": [("Citrus fruits", "ficha del género")],
    "coriandrum-sativum": [("Coriander", "")],
    "cucurbita-pepo": [("Marrow, courgette", "ficha de la especie (calabacín, calabazas de verano y de invierno)"), ("Squash", "ficha de la especie Cucurbita pepo")],
    "ficus-carica": [("Fig", "")],
    "foeniculum-vulgare": [("Fennel", ""), ("Florence fennel", "ficha de la especie; incluye el hinojo de Florencia entre sus nombres")],
    "fragaria-x-ananassa": [("Strawberry", "")],
    "hordeum-vulgare": [("Barley", "")],
    "hyssopus-officinalis": [("Hyssop", "")],
    "laurus-nobilis": [("Bay", "")],
    "lavandula-angustifolia": [("Lavender", "")],
    "levisticum-officinale": [("Lovage", "")],
    "malus-domestica": [("Apple", "ficha de Malus domestica; el catálogo dice M. sylvestris")],
    "marrubium-vulgare": [("Horehound", "")],
    "melissa-officinalis": [("Lemon balm", "")],
    "mentha-x-piperita": [("Peppermint", "")],
    "monarda-didyma": [("Bergamot", "")],
    "nepeta-cataria": [("Catmint", "")],
    "ocimum-basilicum": [("Basil", "")],
    "origanum-majorana": [("Marjoram", "")],
    "petroselinum-crispum": [("Parsley", "")],
    "pimpinella-anisum": [("Anise", "")],
    "prunus-armeniaca": [("Apricot", "")],
    "prunus-avium": [("Cherry", "")],
    "prunus-domestica": [("Plum", "")],
    "pyrus-communis": [("Pear", "")],
    "rubus-idaeus": [("Raspberry", "")],
    "ruta-graveolens": [("Rue", "")],
    "salvia-officinalis": [("Sage", "")],
    "salvia-rosmarinus": [("Rosemary", "")],
    "satureja-hortensis": [("Summer savory", "")],
    "satureja-montana": [("Winter savory", "")],
    "sinapis-arvensis": [("Charlock", "")],
    "solanum-lycopersicum": [("Tomato", "")],
    "solanum-nigrum": [("Black nightshade", "")],
    "symphytum-officinale": [("Comfrey", "")],
    "tanacetum-vulgare": [("Tansy", "")],
    "taraxacum-officinale": [("Dandelion", "")],
    "thymus-vulgaris": [("Thyme", "ficha de Thymus vulgaris; el catálogo dice Thymus spp.")],
    "tropaeolum-majus": [("Nasturtium", "")],
    "vaccinium-corymbosum": [("Blueberry", "ficha del arándano alto (V. corymbosum); el catálogo dice Vaccinium")],
    "vaccinium-macrocarpon": [("Cranberry", "ficha del arándano rojo americano (V. macrocarpon); el catálogo dice V. oxycoccus")],
    "valeriana-officinalis": [("Valerian", "")],
    "vitis-vinifera": [("Grape", "")],
    "cucumis-sativus": [("Cucumber", ""), ("Ridge cucumber", "ficha de la especie")],
    "cucumis-melo": [("Melon", "")],
    "cucurbita-maxima": [("Pumpkin", "")],
    "citrullus-lanatus": [("Watermelon", "")],
    "vicia-faba": [("Broad bean", "")],
    "phaseolus-vulgaris": [("Dwarf french bean", "ficha de la especie (judía de mata baja y de enrame)"), ("Climbing french bean", "ficha de la especie (judía de mata baja y de enrame)")],
    "phaseolus-coccineus": [("Runner bean", "")],
    "lathyrus-oleraceus": [("Pea", "la Toolbox usa el nombre actual Lathyrus oleraceus (= Pisum sativum)")],
    "glycine-max": [("Soya bean", "")],
    "solanum-melongena": [("Aubergine", "")],
    "capsicum-frutescens": [("Chilli pepper", "")],
    "capsicum-annuum": [("Sweet pepper", "")],
    "solanum-tuberosum": [("Potato", "")],
    "asparagus-officinalis": [("Asparagus", "")],
    "beta-vulgaris-leaf-beet-group": [("Swiss chard", "")],
    "daucus-carota-subsp-sativus": [("Carrot", "")],
    "apium-graveolens": [("Celery", ""), ("Celeriac", "ficha de la especie; el apionabo es la var. rapaceum")],
    "helianthus-tuberosus": [("Jerusalem artichoke", "")],
    "lactuca-sativa": [("Lettuce", "")],
    "abelmoschus-esculentus": [("Okra", "")],
    "pastinaca-sativa": [("Parsnip", "")],
    "tragopogon-porrifolius": [("Salsify", "")],
    "spinacia-oleracea": [("Spinach", "")],
    "raphanus-raphanistrum-subsp-sativus": [("Radish", "la Toolbox lo llama Raphanus raphanistrum subsp. sativus")],
    "zea-mays": [("Sweetcorn,Maize", "")],
    "triticum-aestivum": [("Wheat", "")],
    "helianthus-annuus": [("Sunflower", "")],
    "prunus-persica": [("Peach", ""), ("Nectarine", "ficha de la especie Prunus persica")],
    "rheum-rhabarbarum": [("Rhubarb", "")],
    "urtica-dioica": [("Nettle", "")],
    "arachis-hypogaea": [("Peanut", "")],
    "lathyrus-odoratus": [("Sweet pea", "")],
    "colocasia-esculenta": [("Taro", "")],
    "juglans-regia": [("Walnut", "")],
    "matricaria-chamomilla": [("Wild chamomile", "")],
    "solanum-dulcamara": [("Woody nightshade", "")],
    "zingiber-officinale": [("Ginger", "")],
    "brassica-nigra": [("Mustard", "")],
    "linum-usitatissimum": [("Flax", "")],
    "digitalis-purpurea": [("Foxglove", "ficha de Digitalis purpurea; el catálogo dice Digitalis")],
    "tagetes-erecta": [("Marigold", "ficha de Tagetes erecta; el catálogo dice Tagetes")],
    "olea-europaea": [("Olive", "")],
    "eriobotrya-japonica": [("Loquat", "")],
    "ceratonia-siliqua": [("Carob", "")],
    "punica-granatum": [("Pomegranate", "")],
    "santolina-chamaecyparissus": [("Cotton lavender", "")],
    "lavandula-stoechas": [("French lavender", "")],
    "calendula-officinalis": [("Pot marigold", "")],
    "origanum-vulgare": [("Oregano", "")],
    "myrtus-communis": [("Myrtle", "")],
    "arbutus-unedo": [("Strawberry tree", "")],
    "citrus-x-sinensis": [("Orange", "")],
    "citrus-x-limon": [("Lemon", "")],
    "persea-americana": [("Avocado", "")],
    "ipomoea-batatas": [("Sweet potato", "")],
    "cynara-cardunculus": [("Cardoon", "ficha de la especie, que también incluye la alcachofa")],
    "cyperus-esculentus": [("Tiger nut", "la Toolbox la trata sobre todo como mala hierba (juncia avellanada)")],
    "lobularia-maritima": [("Sweet alyssum", "")],
}

LIGHT = {"Full sun": "full", "Partial Shade": "partial", "Dappled Sunlight": "partial", "Deep shade": "shade"}
TEXTURE = {"Clay": "clay", "Loam (Silt)": "loam", "Sand": "sand", "High Organic Matter": "organic", "Shallow Rocky": "rocky"}
MOIST = {"Very Dry": "dry", "Occasionally Dry": "dry", "Moist": "moist", "Occasionally Wet": "wet", "Frequent Standing Water": "flooded"}
CYCLE = {"Annual": "annual", "Biennial": "biennial", "Perennial": "perennial", "Woody": "woody"}
# Available Space To Plant -> cm (pies y pulgadas de la página)
SPACE = {
    "Less than 12 inches": (None, 30), "12 inches-3 feet": (30, 91), "3 feet-6 feet": (91, 183),
    "6-feet-12 feet": (183, 366), "12-24 feet": (366, 732), "24-60 feet": (732, 1829), "more than 60 feet": (1829, None),
}


def uniq(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def rng(a, b):
    f = lambda v: "" if v is None else f"{v:g}"
    return f"{f(a)}..{f(b)}" if a != b else f(a)


def zone_num(z):
    m = re.match(r"(\d+)([ab])", z.strip())
    return int(m.group(1)) + (0.5 if m.group(2) == "b" else 0)


def convert(page):
    out = {}
    light = uniq(v for x in page.get("Light", []) for k, v in LIGHT.items() if x.startswith(k))
    if light:
        out["sun"] = (";".join(light), "; ".join(page["Light"]))
    tex = uniq(TEXTURE[x] for x in page.get("Soil Texture", []) if x in TEXTURE)
    if tex:
        out["soil"] = (";".join(tex), "; ".join(page["Soil Texture"]))
    ph = page.get("Soil pH", [])
    if ph and len(ph) < 3:
        lo = None if any(x.startswith("Acid") for x in ph) else (6.0 if any(x.startswith("Neutral") for x in ph) else 8.0)
        hi = None if any(x.startswith("Alkaline") for x in ph) else (8.0 if any(x.startswith("Neutral") for x in ph) else 6.0)
        if lo is not None or hi is not None:    # "Acid; Alkaline" sin "Neutral" no es un rango
            out["ph"] = (rng(lo, hi), "; ".join(ph))
    dr = page.get("Soil Drainage", [])
    moist = uniq(MOIST[x] for x in dr if x in MOIST)
    if moist:
        out["moisture"] = (";".join(moist), "; ".join(dr))
    if "Good Drainage" in dr:
        out["drainage"] = ("good", "Good Drainage")
    zones = [z for x in page.get("USDA Plant Hardiness Zone", []) for z in x.split(",") if z.strip()]
    if zones:
        nums = [zone_num(z) for z in zones]
        out["zone"] = (rng(min(nums), max(nums)), ", ".join(z.strip() for z in zones))
    sp = [SPACE[x] for x in page.get("Available Space To Plant", []) if x in SPACE]
    if sp:
        lo = None if any(a is None for a, _ in sp) else min(a for a, _ in sp)
        hi = None if any(b is None for _, b in sp) else max(b for _, b in sp)
        out["size_cm"] = (rng(lo, hi), "; ".join(page["Available Space To Plant"]))
    cyc = uniq(CYCLE[x] for x in page.get("Life Cycle", []) if x in CYCLE)
    if cyc:
        out["life_cycle"] = (";".join(cyc), "; ".join(page["Life Cycle"]))
    fam = page.get("Family", [])
    if fam:
        out["family"] = (fam[0], "")
    return out


def main():
    pages = json.load(open(sys.argv[1], encoding="utf-8"))
    with open(TRAITS, encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["source"] != SRC]
    have = {(r["plant"], r["field"]) for r in rows}
    added, skipped = 0, []
    for url, page in sorted(pages.items()):
        slug = url.rstrip("/").split("/plants/")[1].split("/")[0]
        if slug not in MAP:
            skipped.append(slug)
            continue
        for field, (value, literal) in convert(page).items():
            for plant, mapnote in MAP[slug]:
                if (plant, field) in have:
                    continue
                note = "; ".join(x for x in [f"«{literal}»" if literal else "", mapnote, url] if x)
                rows.append({"plant": plant, "field": field, "value": value, "source": SRC, "note": note})
                added += 1
    with open(TRAITS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["plant", "field", "value", "source", "note"])
        w.writeheader()
        w.writerows(rows)
    print(f"{added} datos añadidos de {len(pages) - len(skipped)} fichas; sin usar: {', '.join(skipped) or 'ninguna'}")


if __name__ == "__main__":
    main()
