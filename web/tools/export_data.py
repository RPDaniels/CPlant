"""Genera los datos de la app web a partir de las bases SQLite de CPlant.

    python web/tools/export_data.py [--es-db ruta/CPlants.db_es]

Escribe:
  web/data/cplant.js   catálogo, relaciones, tipos de relación (EN/ES/FR) y ecosistemas de ejemplo
  web/img/<id>.webp    miniaturas 128x128 de cada planta (las originales pesan 20 MB en total)

Limpieza que se aplica (y se informa por pantalla), sin tocar las BD originales:
  - enlaces a plantas inexistentes o con tipo de relación inexistente: se descartan
  - nombres en español o francés repetidos (p. ej. "Menta" para Mint y Peppermint): se
    añade el nombre latino para distinguirlos

El francés no está en las BD: sale de data/fr/plantes.csv (nombre por planta, con
fuente) y data/fr/motifs.json (texto inglés del motivo -> francés). Lo que falte se
avisa por pantalla y la app usa el inglés en su lugar.
"""
import csv
import argparse
import io
import json
import os
import sqlite3
import zipfile
from collections import Counter

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(HERE)
ROOT = os.path.dirname(WEB)
THUMB = 128


def load_es_descriptions(path):
    """Descripciones en español: la BD española comparte los LT_ID con la inglesa."""
    if path is None:
        zpath = os.path.join(ROOT, "CPlants.db_es.zip")
        if not os.path.exists(zpath):
            return {}
        import tempfile
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        with zipfile.ZipFile(zpath) as z:
            tmp.write(z.read("CPlants.db"))
        tmp.close()
        path = tmp.name
    conn = sqlite3.connect(path)
    return dict(conn.execute("SELECT LT_ID, LT_DESCRIPTION FROM LINK_TYPES"))


def load_fr():
    """Nombres de plantas en francés (por ND_ID: nombre, fuente, código EPPO) y motivos (por texto inglés)."""
    base = os.path.join(ROOT, "data", "fr")
    names, motifs = {}, {}
    path = os.path.join(base, "plantes.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as f:
            names = {int(r["id"]): (r["fr"].strip(), r["fuente"].strip(), (r.get("eppo") or "").strip())
                     for r in csv.DictReader(f) if r["fr"].strip()}
    path = os.path.join(base, "motifs.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            motifs = json.load(f)
    return names, motifs


def find_image(name, files):
    return files.get(name.lower()) or files["frame_icon"]


def make_thumb(src, dst):
    img = Image.open(src).convert("RGBA")
    img.thumbnail((THUMB, THUMB), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (THUMB, THUMB), (0, 0, 0, 0))
    canvas.paste(img, ((THUMB - img.width) // 2, (THUMB - img.height) // 2), img)
    canvas.save(dst, "WEBP", quality=82, method=6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.path.join(ROOT, "CPlants.db"))
    ap.add_argument("--es-db", default=None)
    ap.add_argument("--no-images", action="store_true")
    args = ap.parse_args()

    conn = sqlite3.connect(args.db)
    q = lambda s: conn.execute(s).fetchall()

    nodes = q("SELECT ND_ID, ND_NAME, ND_NAME_ES, ND_NAME_LAT, ND_PARENT FROM NODE ORDER BY ND_NAME")
    ids = {n[0] for n in nodes}
    fr_names, fr_motifs = load_fr()
    es_count = Counter(n[2] or n[1] for n in nodes)
    fr_count = Counter(fr_names.get(n[0], (n[1],))[0] for n in nodes)
    plants, no_fr = [], []
    for nid, en, es, lat, group in nodes:
        es = es or en
        if es_count[es] > 1:
            es = f"{es} ({lat or en})"
        fr, fr_src, fr_code = fr_names.get(nid, (None, "", ""))
        if not fr:
            no_fr.append(en)
            fr = en
        if fr_count[fr] > 1:
            fr = f"{fr} ({lat or en})"
        plant = {"id": nid, "en": en, "es": es, "fr": fr, "lat": lat or "", "group": group or ""}
        if fr_src:
            # fuente del nombre francés (eppo-gd, dlr-rlp-145 o uso-comun) y código EPPO si se consultó
            plant["frSrc"] = fr_src
            if fr_code:
                plant["frCode"] = fr_code
        plants.append(plant)

    types_es = load_es_descriptions(args.es_db)
    # [descripción en inglés, en español, clase: Good / Bad / Unknown, en francés]
    types = {tid: [d, types_es.get(tid, d), kind or "", fr_motifs.get(d, d)]
             for tid, d, kind in q("SELECT LT_ID, LT_DESCRIPTION, LT_TYPE FROM LINK_TYPES")}
    no_fr_types = sorted(tid for tid, t in types.items() if t[0] not in fr_motifs)
    has_review = "LK_CONFIDENCE" in [r[1] for r in q("PRAGMA table_info(LINK)")]
    sources = {k: [t, u] for k, t, u in q("SELECT SR_KEY, SR_TITLE, SR_URL FROM SOURCE")} if has_review else {}

    links, dropped = [], 0
    extra = ", LK_CONFIDENCE, LK_SOURCE" if has_review else ", NULL, NULL"
    for row in q(f"SELECT LK_ID, LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE{extra} FROM LINK ORDER BY LK_ID"):
        lid, prim, comp, strength, ltype, conf, source = row
        if prim not in ids or comp not in ids or ltype not in types:
            dropped += 1
            continue
        # [planta afectada, planta que afecta, fuerza, tipo, confianza, fuente]
        links.append([prim, comp, strength, ltype, conf or "unverified", source or "cplant"])

    ecosystems = []
    for eid, name in q("SELECT ES_ID, ES_NAME FROM ECOSYSTEM ORDER BY ES_NAME"):
        members = [r[0] for r in conn.execute(
            "SELECT EN_NODE FROM ECONODES WHERE EN_ECOSYS = ? AND EN_NODE IN (SELECT ND_ID FROM NODE) ORDER BY EN_ID", (eid,))]
        if members:
            ecosystems.append({"name": name, "plants": members})

    data = {"plants": plants, "links": links, "types": types, "sources": sources, "examples": ecosystems}
    out = os.path.join(WEB, "data", "cplant.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Generado por web/tools/export_data.py. No editar a mano.\n")
        f.write("window.CPLANT_DATA = ")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    if not args.no_images:
        imgdir = os.path.join(ROOT, "image")
        files = {f[:-4].lower(): os.path.join(imgdir, f) for f in os.listdir(imgdir) if f.lower().endswith(".png")}
        os.makedirs(os.path.join(WEB, "img"), exist_ok=True)
        for p in plants:
            make_thumb(find_image(p["en"], files), os.path.join(WEB, "img", f"{p['id']}.webp"))

    dup_pairs = sum(1 for c in Counter((l[0], l[1]) for l in links).values() if c > 1)
    print(f"{len(plants)} plantas, {len(links)} relaciones ({dropped} descartadas, "
          f"{dup_pairs} pares con dos relaciones), {len(types)} tipos, {len(ecosystems)} ecosistemas -> {out}")
    if no_fr:
        print(f"AVISO: {len(no_fr)} plantas sin nombre francés en data/fr/plantes.csv: {', '.join(no_fr)}")
    if no_fr_types:
        print(f"AVISO: {len(no_fr_types)} motivos sin traducir en data/fr/motifs.json (LT_ID {no_fr_types})")


if __name__ == "__main__":
    main()
