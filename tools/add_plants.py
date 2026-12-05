"""Añade plantas nuevas al catálogo, con sus relaciones documentadas.

    python tools/add_plants.py CPlants.db
    python tools/add_plants.py CPlants.db_es.zip --lang es

Se aplica después de tools/review_relations.py. Es idempotente: las plantas, los tipos de
relación y las fuentes llevan un id fijo, igual en las dos bases de datos, y una relación
sólo se inserta si el par (afectada, afecta) no existe todavía. Deja una marca en META.

Cada relación lleva su fuente y su confianza, con el mismo criterio que la revisión
(docs/relaciones.md): research si la fuente es un ensayo publicado; extension si una guía
técnica de un organismo público (servicio de extensión, consejería, ministerio) nombra el par
y el mecanismo; traditional si sólo lo recogen tablas de asociaciones.
"""
import argparse
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile

MARK = "plants-mediterranean-1"

# id, grupo, inglés, latín, español
PLANTS = [
    (153, "Fruit", "Olive", "Olea europaea", "Olivo"),
    (154, "Fruit", "Almond", "Prunus dulcis", "Almendro"),
    (155, "Fruit", "Pomegranate", "Punica granatum", "Granado"),
    (156, "Fruit", "Carob", "Ceratonia siliqua", "Algarrobo"),
    (157, "Fruit", "Loquat", "Eriobotrya japonica", "Níspero"),
    (158, "Fruit", "Pistachio", "Pistacia vera", "Pistachero"),
    (159, "Fruit", "Orange", "Citrus × sinensis", "Naranjo"),
    (160, "Fruit", "Lemon", "Citrus × limon", "Limonero"),
    (161, "Leguminosae", "Chickpea", "Cicer arietinum", "Garbanzo"),
    (162, "Leguminosae", "Lentil", "Lens culinaris", "Lenteja"),
    (163, "Vegetables", "Sweet potato", "Ipomoea batatas", "Boniato"),
    (164, "Vegetables", "Cardoon", "Cynara cardunculus", "Cardo"),
    (165, "Vegetables", "Caper", "Capparis spinosa", "Alcaparra"),
    (166, "Vegetables", "Tiger nut", "Cyperus esculentus", "Chufa"),
    (167, "Leguminosae", "Common vetch", "Vicia sativa", "Veza común"),
    (168, "Leguminosae", "White lupin", "Lupinus albus", "Altramuz"),
    (169, "Leguminosae", "Alfalfa", "Medicago sativa", "Alfalfa"),
    (170, "Flowers", "Pot marigold", "Calendula officinalis", "Caléndula"),
    (171, "Flowers", "Sweet alyssum", "Lobularia maritima", "Aliso marítimo"),
    (172, "Herbs", "Oregano", "Origanum vulgare", "Orégano"),
    (173, "Herbs", "Cotton lavender", "Santolina chamaecyparissus", "Santolina"),
    (174, "Herbs", "French lavender", "Lavandula stoechas", "Cantueso"),
    (175, "Wild plants", "Mastic", "Pistacia lentiscus", "Lentisco"),
    (176, "Wild plants", "White broom", "Retama sphaerocarpa", "Retama"),
    (177, "Wild plants", "Myrtle", "Myrtus communis", "Mirto, arrayán"),
    (178, "Wild plants", "Strawberry tree", "Arbutus unedo", "Madroño"),
    (179, "Wild plants", "Mediterranean buckthorn", "Rhamnus alaternus", "Aladierno"),
    (180, "Wild plants", "Prickly pear", "Opuntia ficus-indica", "Chumbera"),
    (181, "Fruit", "Avocado", "Persea americana", "Aguacate"),
    (182, "Fruit", "Cherimoya", "Annona cherimola", "Chirimoyo"),
    (183, "Fruit", "Mango", "Mangifera indica", "Mango"),
]

# Nombres que cambian al llegar las plantas nuevas: (id, columna, antes, después)
RENAMES = [
    # "Marigold" es Tagetes; "caléndula" pasa a ser Calendula officinalis
    (96, "ND_NAME_ES", "Caléndula", "Tagete"),
]

# clave -> (título, url)
SOURCES = {
    "junta-olivar-leguminosas": (
        "Guzmán Casado, G. y Foraster Pulido, L. Manejo de la cubierta vegetal en el olivar ecológico en Andalucía: "
        "siembra de leguminosas entre calles. Junta de Andalucía, Consejería de Agricultura y Pesca (2007)",
        "https://www.juntadeandalucia.es/export/drupaljda/cubiertas_vegetales_en_olivar_legumbres.pdf"),
    "junta-mosca-olivo": (
        "Junta de Andalucía, RAIF. Recomendaciones para el control de la mosca del olivo, según la Guía de Gestión "
        "Integrada de Plagas de olivar (2025)",
        "https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2023/09/"
        "Recomendaciones-para-la-mosca-del-olivo-24-10-2025.pdf"),
    "cajamar-infraestructuras": (
        "González Fernández, M., Benítez León, E. y Rodríguez Navarro, E. Diseño de infraestructuras ecológicas en "
        "zonas invernadas. Fundación Cajamar / EEZ-CSIC, ficha de transferencia 007 (2015)",
        "https://www.cajamar.es/storage/documents/007-diseno-de-infraestructuras-ecologicas-en-zonas-invernadas-v1-1436177266-312a2.pdf"),
    "biofruitnet-citricos": (
        "Vercher Aznar, R. Biodiversidad funcional: plantas mediterráneas para potenciar a los enemigos naturales en "
        "cítricos ecológicos. Ecovalia / BIOFRUITNET (2022)",
        "https://orgprints.org/id/eprint/44809/3/83_PA_Functional_biodiveristy_Final%20es.pdf"),
    "mapa-gip-chirimoyo": (
        "MAPA. Guía de Gestión Integrada de Plagas: Chirimoyo (2019)",
        "https://ihsmsubtropicals.uma.es/downloads/Annona%20cherimola/PDFs/guia%20chirimoyo%20plagas.pdf"),
    "mapa-gip-pistacho": (
        "MAPA. Guía de Gestión Integrada de Plagas: Pistacho (2024)",
        "https://servicio.mapa.gob.es/es/agricultura/temas/sanidad-vegetal/pistachoactualizacion_metadatos_protegida_tcm30-444529.pdf"),
}

# id -> (Good/Bad, inglés, español)
TYPES = {
    186: ("Good", "Cover crop between rows: fixes nitrogen the tree can use once incorporated; cut it in spring so it does not compete for water",
          "Cubierta entre calles: fija nitrógeno que el árbol aprovecha al incorporarla; hay que segarla en primavera para que no compita por el agua"),
    187: ("Good", "Favours parasitoids of the olive fly",
          "Favorece a los parasitoides de la mosca del olivo"),
    188: ("Good", "Refuge for predatory phytoseiid mites",
          "Refugio de ácaros fitoseidos depredadores"),
    189: ("Good", "Pollen source for Orius bugs and lacewings",
          "Fuente de polen para Orius y crisopas"),
    190: ("Good", "Hedgerow or flower strip that shelters natural enemies of citrus pests (hoverflies, ladybirds, lacewings, parasitoids)",
          "Seto o franja florida que alberga enemigos naturales de las plagas de los cítricos (sírfidos, mariquitas, crisopas, parasitoides)"),
    191: ("Bad", "Also hosts the Mediterranean fruit fly (Ceratitis capitata)",
          "También hospeda la mosca de la fruta (Ceratitis capitata)"),
    192: ("Good", "Trap crop for stink bugs (Pentatomidae and Coreidae)",
          "Cultivo trampa para chinches (pentatómidos y coreidos)"),
    193: ("Good", "Strong scent said to repel aphids and whiteflies; attracts ladybirds",
          "Su olor fuerte se dice que repele pulgones y mosca blanca; atrae mariquitas"),
    194: ("Good", "Spreads as ground cover and keeps humidity around peppers",
          "Se extiende como cubierta y mantiene la humedad alrededor de los pimientos"),
    195: ("Bad", "Allelopathic to tomato seedlings",
          "Alelopática para las plántulas de tomate"),
    196: ("Good", "Legume that fixes nitrogen for neighbouring plants",
          "Leguminosa que fija nitrógeno para las plantas vecinas"),
}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from companion_sources import BRASSICAS, CUCURBITS, NIGHTSHADES  # noqa: E402

CITRUS = ["Orange", "Lemon"]

GOOD_LISTED, BAD_LISTED = 182, 184     # tipos ya existentes: compañera citada / planta a evitar
HOVERFLIES = 144                        # "las flores atraen sírfidos y otros depredadores de pulgones"

W, AZ = "wikipedia", "arizona"

# (afecta, afectada, fuerza, tipo, confianza, fuente)
LINKS = [
    # Wikipedia, List of companion plants (indica el sentido)
    ("Sweet alyssum", "Lettuce", 1, HOVERFLIES, "traditional", W),
    ("Sweet pea", "Sweet alyssum", 1, GOOD_LISTED, "traditional", W),
    ("Oregano", "Tomato", 1, GOOD_LISTED, "traditional", W),
    ("Oregano", "Grape", 1, GOOD_LISTED, "traditional", W),
    ("Oregano", "Pumpkin", 1, GOOD_LISTED, "traditional", W),
    ("Oregano", "Sweet pepper", 1, 194, "traditional", W),
    ("Basil", "Oregano", 1, GOOD_LISTED, "traditional", W),
    ("Sweet potato", "Okra", 1, GOOD_LISTED, "traditional", W),
    ("Okra", "Sweet potato", 1, GOOD_LISTED, "traditional", W),
    ("Pot marigold", "Cabbage", 1, GOOD_LISTED, "traditional", W),
    ("Alfalfa", "Tomato", -1, 195, "traditional", W),
    ("Alfalfa", "Broad bean", -1, BAD_LISTED, "traditional", W),
    ("Alfalfa", "Dwarf french bean", -1, BAD_LISTED, "traditional", W),
    ("Dwarf french bean", "Alfalfa", -1, BAD_LISTED, "traditional", W),
    ("Onion", "Lentil", -1, BAD_LISTED, "traditional", W),
    ("Summer savory", "White lupin", 1, GOOD_LISTED, "traditional", W),
    ("Rose", "White lupin", 1, GOOD_LISTED, "traditional", W),
]
# La fila "Lupin" de Wikipedia es del género Lupinus
LINKS += [("White lupin", p, 1, 196, "traditional", W)
          for p in CUCURBITS + BRASSICAS + ["Lettuce", "Rosemary", "Dill", "Strawberry", "Rose"]]
LINKS += [("White lupin", p, -1, BAD_LISTED, "traditional", W) for p in NIGHTSHADES]
# La fila "Lavender" de Wikipedia incluye expresamente Lavandula stoechas
LINKS += [("French lavender", p, 1, GOOD_LISTED, "traditional", W)
          for p in ["Chamomile", "Lettuce"] + BRASSICAS + ["Onion", "Tomato", "Oregano", "Thyme", "Marjoram", "Sage",
                                                          "Rosemary", "Basil", "Lemon balm", "Squash"]]
LINKS += [
    # Arizona: "Calendula and Broccoli"
    ("Pot marigold", "Broccoli", 1, 193, "traditional", AZ),
    # Junta de Andalucía: ensayo de leguminosas entre calles del olivar
    ("Common vetch", "Olive", 2, 186, "extension", "junta-olivar-leguminosas"),
    # Junta de Andalucía (RAIF): medidas culturales contra la mosca del olivo
    ("Caper", "Olive", 1, 187, "extension", "junta-mosca-olivo"),
    # Cajamar / EEZ-CSIC: infraestructuras ecológicas para pimiento en invernadero
    ("Mediterranean buckthorn", "Sweet pepper", 1, 188, "extension", "cajamar-infraestructuras"),
    ("Olive", "Sweet pepper", 1, 189, "extension", "cajamar-infraestructuras"),
    # Guía GIP de pistacho: girasol como cultivo trampa de chinches
    ("Sunflower", "Pistachio", 1, 192, "extension", "mapa-gip-pistacho"),
]
# BIOFRUITNET: setos (madroño, lentisco, aladierno, laurel...) y franjas floridas (caléndula, lobularia,
# manzanilla, romero, tomillo, salvia) en cítricos
LINKS += [(h, c, 1, 190, "extension", "biofruitnet-citricos")
          for h in ["Strawberry tree", "Mastic", "Mediterranean buckthorn", "Bay", "Pot marigold", "Sweet alyssum",
                    "Chamomile", "Rosemary", "Thyme", "Sage"]
          for c in CITRUS]
# Guía GIP de chirimoyo: controlar la mosca de la fruta en higueras, chumberas y vid cercanas
LINKS += [(h, "Cherimoya", -1, 191, "extension", "mapa-gip-chirimoyo") for h in ["Fig", "Prickly pear", "Grape"]]


# Plantas genéricas que se sustituyen por las especies nuevas (decisión de Rafa, 29-11-2026):
# id -> (especies que heredan sus relaciones, especie que la sustituye en los ecosistemas guardados).
# Las relaciones del género pasan a cada especie con la misma fuente y confianza, porque lo que
# se dice de los cítricos en general vale para el naranjo y el limonero; si la especie ya tiene
# una relación con esa planta, se conserva la de la especie.
REPLACE = {
    107: (["Orange", "Lemon"], "Orange"),     # "Citrus fruits" (Citrus)
}


def replace_generic(c, ids):
    for old, (heirs, eco) in REPLACE.items():
        if not c.execute("SELECT 1 FROM NODE WHERE ND_ID = ?", (old,)).fetchone():
            continue
        rows = c.execute("SELECT LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE, LK_CONFIDENCE, LK_SOURCE FROM LINK "
                         "WHERE LK_PRIM = ? OR LK_COMPANION = ? ORDER BY LK_ID", (old, old)).fetchall()
        for prim, comp, strength, tid, conf, src in rows:
            for h in (ids[n] for n in heirs):
                p, a = (h if prim == old else prim), (h if comp == old else comp)
                if not c.execute("SELECT 1 FROM LINK WHERE LK_PRIM = ? AND LK_COMPANION = ?", (p, a)).fetchone():
                    c.execute("INSERT INTO LINK (LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE, LK_CONFIDENCE, LK_SOURCE) "
                              "VALUES (?, ?, ?, ?, ?, ?)", (p, a, strength, tid, conf, src))
        c.execute("DELETE FROM LINK WHERE LK_PRIM = ? OR LK_COMPANION = ?", (old, old))
        new = ids[eco]
        for (eco_id,) in c.execute("SELECT EN_ECOSYS FROM ECONODES WHERE EN_NODE = ?", (old,)).fetchall():
            if c.execute("SELECT 1 FROM ECONODES WHERE EN_ECOSYS = ? AND EN_NODE = ?", (eco_id, new)).fetchone():
                c.execute("DELETE FROM ECONODES WHERE EN_ECOSYS = ? AND EN_NODE = ?", (eco_id, old))
            else:
                c.execute("UPDATE ECONODES SET EN_NODE = ? WHERE EN_ECOSYS = ? AND EN_NODE = ?", (new, eco_id, old))
        c.execute("DELETE FROM NODE WHERE ND_ID = ?", (old,))


def apply(db, lang):
    c = sqlite3.connect(db)
    if c.execute("SELECT 1 FROM META WHERE MT_KEY = ?", (MARK,)).fetchone():
        print(f"{db}: ya aplicado")
        return
    for nid, group, en, lat, es in PLANTS:
        if not c.execute("SELECT 1 FROM NODE WHERE ND_ID = ?", (nid,)).fetchone():
            c.execute("INSERT INTO NODE (ND_ID, ND_PARENT, ND_TYPE, ND_NAME, ND_NAME_LAT, ND_NAME_ES) "
                      "VALUES (?, ?, 'Species', ?, ?, ?)", (nid, group, en, lat, es))
    for nid, col, before, after in RENAMES:
        c.execute(f"UPDATE NODE SET {col} = ? WHERE ND_ID = ? AND {col} = ?", (after, nid, before))
    for key, (title, url) in SOURCES.items():
        c.execute("INSERT OR REPLACE INTO SOURCE (SR_KEY, SR_TITLE, SR_URL) VALUES (?, ?, ?)", (key, title, url))
    for tid, (kind, en, es) in TYPES.items():
        c.execute("INSERT OR REPLACE INTO LINK_TYPES (LT_ID, LT_TYPE, LT_DESCRIPTION) VALUES (?, ?, ?)",
                  (tid, kind, es if lang == "es" else en))
    ids = dict(c.execute("SELECT ND_NAME, ND_ID FROM NODE"))
    added = 0
    for comp, prim, strength, tid, conf, src in LINKS:
        a, b = ids[comp], ids[prim]
        if c.execute("SELECT 1 FROM LINK WHERE LK_PRIM = ? AND LK_COMPANION = ?", (b, a)).fetchone():
            print(f"  ya existe: {comp} -> {prim}", file=sys.stderr)
            continue
        c.execute("INSERT INTO LINK (LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE, LK_CONFIDENCE, LK_SOURCE) "
                  "VALUES (?, ?, ?, ?, ?, ?)", (b, a, strength, tid, conf, src))
        added += 1
    replace_generic(c, ids)
    c.execute("INSERT OR REPLACE INTO META (MT_KEY, MT_VALUE) VALUES (?, datetime('now'))", (MARK,))
    c.commit()
    c.close()
    print(f"{db}: {len(PLANTS)} plantas, {added} relaciones nuevas")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("db", help="CPlants.db o el zip español")
    ap.add_argument("--lang", default="en", choices=["en", "es"])
    args = ap.parse_args()
    if args.db.endswith(".zip"):
        tmp = tempfile.mkdtemp()
        try:
            with zipfile.ZipFile(args.db) as z:
                name = z.namelist()[0]
                z.extract(name, tmp)
            apply(os.path.join(tmp, name), args.lang)
            with zipfile.ZipFile(args.db, "w", zipfile.ZIP_DEFLATED) as z:
                z.write(os.path.join(tmp, name), name)
        finally:
            shutil.rmtree(tmp)
    else:
        apply(args.db, args.lang)


if __name__ == "__main__":
    main()
