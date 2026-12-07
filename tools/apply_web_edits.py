"""Pasa a la base de datos los cambios hechos en la web (pestaña Cambios > Exportar cambios).

    python tools/apply_web_edits.py cplant-cambios.json CPlants.db [--lang es] [--dry-run]

Qué hace con cada parte de la exportación:
  plants   crea, renombra o borra plantas en NODE (al borrar, también sus relaciones y su sitio en ECONODES)
  types    añade los motivos nuevos a LINK_TYPES (con --lang es usa el texto en español)
  links    crea, cambia o borra relaciones en LINK, con su confianza y su fuente
  sources  añade las fuentes nuevas a la tabla SOURCE
  traits   añade o sustituye filas en data/plant_traits.csv
  context  añade o sustituye filas en data/relation_context.csv
  calendars sustituye el calendario puesto a mano de cada planta en data/plant_calendar_manual.csv
           (null lo quita; no toca data/plant_calendar.csv, que se genera desde las fuentes)

Las plantas se casan por nombre inglés (ND_NAME), no por id: los ids de la web y de
la BD pueden no coincidir, y las plantas creadas en la web tienen ids >= 100000.
Después hay que regenerar la web: web/tools/export_data.py y web/tools/export_design_data.py.
"""
import argparse
import csv
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def fmt_range(v):
    a, b = v
    if a is None:
        return f"..{b:g}"
    if b is None:
        return f"{a:g}.."
    return f"{a:g}" if a == b else f"{a:g}..{b:g}"


def fmt_trait(value):
    if isinstance(value, list) and value and all(isinstance(x, str) for x in value):
        return ";".join(value)
    if isinstance(value, list):
        return fmt_range(value)
    return str(value)


MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fmt_halves(halves):
    """Quincenas (0-23) -> «sep1-oct2;feb1»; una ventana que cruza el fin de año va de un tirón (nov2-feb1)."""
    runs = []
    for h in sorted(set(halves)):
        if runs and h == runs[-1][1] + 1:
            runs[-1][1] = h
        else:
            runs.append([h, h])
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] == 23:
        first = runs.pop(0)
        runs[-1][1] = first[1] + 24
    lab = lambda h: f"{MES[h % 24 // 2]}{h % 2 + 1}"
    return ";".join(lab(a) if a == b else f"{lab(a)}-{lab(b)}" for a, b in runs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edits")
    ap.add_argument("db")
    ap.add_argument("--lang", choices=["en", "es"], default="en")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(args.edits, encoding="utf-8") as f:
        e = json.load(f)
    if e.get("format") != "cplant-edits":
        sys.exit("El fichero no es una exportación de cambios de CPlant")

    conn = sqlite3.connect(args.db)
    cur = conn.cursor()
    by_name = {n: i for i, n in cur.execute("SELECT ND_ID, ND_NAME FROM NODE")}
    names = e.get("names", {})
    log = []

    # nombre inglés de cada id de la web (antes de aplicar cambios)
    def en_of(wid):
        p = e["plants"].get(str(wid))
        return (p or {}).get("en") or names.get(str(wid))

    # ---------------------------------------------------------------- plantas
    for wid, p in e.get("plants", {}).items():
        old = names.get(wid)
        if p is None:
            nid = by_name.get(old)
            if nid is None:
                log.append(f"planta a borrar no encontrada: {old!r}")
                continue
            cur.execute("DELETE FROM LINK WHERE LK_PRIM = ? OR LK_COMPANION = ?", (nid, nid))
            cur.execute("DELETE FROM ECONODES WHERE EN_NODE = ?", (nid,))
            cur.execute("DELETE FROM NODE WHERE ND_ID = ?", (nid,))
            by_name.pop(old, None)
            log.append(f"borrada {old}")
            continue
        nid = by_name.get(old) if old else None
        if nid is None and int(wid) < 100000:
            nid = by_name.get(p["en"])
        fields = (p.get("group") or "", p["en"], p.get("lat") or "", p.get("es") or p["en"])
        if nid is None:
            if p["en"] in by_name:
                log.append(f"ya existe una planta llamada {p['en']!r}; no se crea otra")
                continue
            cur.execute("INSERT INTO NODE (ND_PARENT, ND_NAME, ND_NAME_LAT, ND_NAME_ES) VALUES (?, ?, ?, ?)", fields)
            by_name[p["en"]] = cur.lastrowid
            log.append(f"creada {p['en']}")
        else:
            cur.execute("UPDATE NODE SET ND_PARENT = ?, ND_NAME = ?, ND_NAME_LAT = ?, ND_NAME_ES = ? WHERE ND_ID = ?", fields + (nid,))
            if old and old != p["en"]:
                by_name.pop(old, None)
            by_name[p["en"]] = nid
            log.append(f"modificada {p['en']}")

    def db_id(wid):
        n = en_of(wid)
        return by_name.get(n) if n else None

    # ---------------------------------------------------------------- tipos de relación
    type_map = {}
    for wid, (en, es, kind) in e.get("types", {}).items():
        desc = es if args.lang == "es" else en
        row = cur.execute("SELECT LT_ID FROM LINK_TYPES WHERE LT_DESCRIPTION = ?", (desc,)).fetchone()
        if row:
            type_map[wid] = row[0]
        else:
            cur.execute("INSERT INTO LINK_TYPES (LT_TYPE, LT_DESCRIPTION) VALUES (?, ?)", (kind, desc))
            type_map[wid] = cur.lastrowid
            log.append(f"motivo nuevo: {desc}")

    # ---------------------------------------------------------------- fuentes
    has_source = cur.execute("SELECT 1 FROM sqlite_master WHERE name = 'SOURCE'").fetchone()
    for k, (title, url) in e.get("sources", {}).items():
        if has_source:
            cur.execute("INSERT OR IGNORE INTO SOURCE (SR_KEY, SR_TITLE, SR_URL) VALUES (?, ?, ?)", (k, title, url))

    # ---------------------------------------------------------------- relaciones
    cols = [r[1] for r in cur.execute("PRAGMA table_info(LINK)")]
    review = "LK_CONFIDENCE" in cols
    for key, link in e.get("links", {}).items():
        a, b, t = key.split(":")
        ta = type_map.get(t, int(t) if int(t) < 100000 else None)
        pa, pb = db_id(a), db_id(b)
        if pa is None or pb is None or ta is None:
            log.append(f"relación omitida (planta o motivo no encontrado): {key}")
            continue
        cur.execute("DELETE FROM LINK WHERE LK_PRIM = ? AND LK_COMPANION = ? AND LK_TYPE = ?", (pa, pb, ta))
        if link is None:
            log.append(f"relación borrada: {en_of(b)} -> {en_of(a)}")
            continue
        _, _, s, _, conf, src = link
        if review:
            cur.execute("INSERT INTO LINK (LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE, LK_CONFIDENCE, LK_SOURCE) VALUES (?, ?, ?, ?, ?, ?)",
                        (pa, pb, s, ta, conf, src))
        else:
            cur.execute("INSERT INTO LINK (LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE) VALUES (?, ?, ?, ?)", (pa, pb, s, ta))
        log.append(f"relación: {en_of(b)} -> {en_of(a)} ({s:+d})")

    # ---------------------------------------------------------------- CSV de diseño
    def rewrite(path, header, keyf, new_rows):
        rows = []
        if os.path.exists(path):
            with open(path, encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
        keys = {keyf(r) for r in new_rows}
        rows = [r for r in rows if keyf(r) not in keys] + [r for r in new_rows if r.get("_keep", True)]
        for r in rows:
            r.pop("_keep", None)
        if not args.dry_run:
            with open(path, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=header)
                w.writeheader()
                w.writerows(rows)

    trait_rows = []
    for wid, fields in e.get("traits", {}).items():
        plant = en_of(wid)
        if not plant:
            continue
        for field, v in fields.items():
            if v is None:
                trait_rows.append({"plant": plant, "field": field, "_keep": False})
            else:
                trait_rows.append({"plant": plant, "field": field, "value": fmt_trait(v[0]), "source": v[1], "note": v[2]})
    if trait_rows:
        rewrite(os.path.join(DATA, "plant_traits.csv"), ["plant", "field", "value", "source", "note"],
                lambda r: (r["plant"], r["field"]), trait_rows)
        log.append(f"{len(trait_rows)} datos de cultivo en data/plant_traits.csv")

    ctx_rows = []
    for key, c in e.get("context", {}).items():
        a, b = key.split(":")
        if not (en_of(a) and en_of(b)):
            continue
        row = {"affecting": en_of(b), "affected": en_of(a), "type": ""}
        if c is None:
            ctx_rows.append({**row, "_keep": False})
            continue
        g = lambda k: "" if c.get(k) is None else c[k]
        ctx_rows.append({**row, "range_m": g("range"), "near_m": g("near"), "near_sign": g("nearSign"),
                         "timing": c.get("timing") or "same", "source": c.get("src", ""), "note": c.get("note", "")})
    if ctx_rows:
        rewrite(os.path.join(DATA, "relation_context.csv"),
                ["affecting", "affected", "type", "range_m", "near_m", "near_sign", "timing", "source", "note"],
                lambda r: (r["affecting"], r["affected"], r.get("type", "")), ctx_rows)
        log.append(f"{len(ctx_rows)} distancias/momentos en data/relation_context.csv")

    cal_path = os.path.join(DATA, "plant_calendar_manual.csv")
    cal_header = ["plant", "region", "kind", "months", "source", "note"]
    cal_edits = {en_of(wid): c for wid, c in e.get("calendars", {}).items() if en_of(wid)}
    if cal_edits:
        rows = []
        if os.path.exists(cal_path):
            with open(cal_path, encoding="utf-8", newline="") as f:
                rows = [r for r in csv.DictReader(f) if r["plant"] not in cal_edits]
        for plant, c in cal_edits.items():
            for w in (c or {}).get("windows", []):
                if w.get("halves"):
                    rows.append({"plant": plant, "region": "manual", "kind": w["kind"], "months": fmt_halves(w["halves"]),
                                 "source": c.get("src") or "propia", "note": c.get("note", "")})
            log.append(f"calendario a mano: {plant}" + (" (quitado)" if c is None else ""))
        if not args.dry_run:
            with open(cal_path, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=cal_header)
                w.writeheader()
                w.writerows(rows)

    if args.dry_run:
        conn.rollback()
        print("(simulación: no se ha guardado nada)")
    else:
        conn.commit()
    print("\n".join(log) or "Sin cambios")


if __name__ == "__main__":
    main()
