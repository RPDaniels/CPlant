"""Añade relaciones documentadas de los subtropicales (aguacate).

    python tools/add_relations_subtropical.py CPlants.db
    python tools/add_relations_subtropical.py CPlants.db_es.zip --lang es

Se aplica después de tools/add_plants.py. Es idempotente y usa ids fijos (tipo 197), iguales
en las dos bases de datos. Deja una marca en META. Mismo criterio de confianza que
docs/relaciones.md.
"""
import argparse
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile

MARK = "relations-subtropical-1"

SOURCES = {
    "raif-acaro-cristalino": (
        "Junta de Andalucía, RAIF: Recomendaciones para el ácaro cristalino en el cultivo de aguacate (2025)",
        "https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2023/09/"
        "Recomendaciones-para-el-acaro-cristalino-en-el-cultivo-de-aguacate-18-07-2025.pdf"),
}

TYPES = {
    197: ("Good", "Pollen source for predatory phytoseiid mites (Euseius, Neoseiulus) that control the persea mite",
          "Fuente de polen para los ácaros fitoseidos (Euseius, Neoseiulus) que controlan el ácaro cristalino"),
}

# (afecta, afectada, fuerza, tipo, confianza, fuente)
LINKS = [
    ("Sweetcorn,Maize", "Avocado", 1, 197, "extension", "raif-acaro-cristalino"),
]


def apply(db, lang):
    c = sqlite3.connect(db)
    if c.execute("SELECT 1 FROM META WHERE MT_KEY = ?", (MARK,)).fetchone():
        print(f"{db}: ya aplicado")
        return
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
    c.execute("INSERT OR REPLACE INTO META (MT_KEY, MT_VALUE) VALUES (?, datetime('now'))", (MARK,))
    c.commit()
    c.close()
    print(f"{db}: {added} relaciones nuevas")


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
