"""Genera web/data/design.js (datos de diseño: rasgos de cultivo, contexto de relaciones, reglas de rotación).

    python web/tools/export_design_data.py [--db CPlants.db]

Lee los CSV de data/ (en la raíz del repositorio), que se editan a mano y llevan
la fuente de cada dato:

  data/plant_traits.csv      plant,field,value,source,note   (un dato por fila)
  data/relation_context.csv  distancia y momento en que actúa una relación
  data/rotation_rules.csv    reglas de rotación
  data/plant_calendar.csv    calendario por meses (quincenas) por región: plant,region,kind,months,source,note
                             (lo genera tools/calendarios/a_csv.py; no editar a mano)
  data/plant_calendar_manual.csv  calendario puesto a mano (mismas columnas, región «manual»); lo
                             escribe tools/apply_web_edits.py con lo editado en la web, y pasa delante de las fuentes
  data/design_sources.csv    fuentes citadas por los tres anteriores
  data/fuentes_tipo.csv      tipo (oficial, academica, divulgacion, sin-fuente) e idioma de
                             todas las fuentes del proyecto: las de los CSV, las de la BD,
                             las de data/plagas.json y las de los nombres de data/fr/plantes.csv.
                             Falla si falta alguna. La app lo usa para mostrar el origen de
                             cada dato y marcar los textos que son traducción de Claude.

Las plantas se identifican por su nombre inglés (ND_NAME), que se traduce al id
de la BD. Es independiente de export_data.py: no toca web/data/cplant.js.
"""
import argparse
import csv
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(HERE)
ROOT = os.path.dirname(WEB)
DATA = os.path.join(ROOT, "data")

# Campos admitidos y tipo de valor. Los rangos se escriben "a..b" (o "a.." si el final es abierto).
FIELDS = {
    "family": "text",            # familia botánica, para la rotación
    "feeder": "enum",            # heavy | medium | light | builder
    "frost": "enum",             # hardy | semi-hardy | tender | very-tender
    "life_cycle": "list",        # annual;biennial;perennial;woody
    "sun": "list",               # full;partial;shade
    "soil": "list",              # sand;loam;clay;organic;rocky (textura que tolera)
    "moisture": "list",          # dry;moist;wet;flooded (humedad del suelo que tolera: el riego)
    "drainage": "enum",          # good: necesita buen drenaje
    "ph": "range",
    "zone": "range",             # zonas USDA (8b = 8.5)
    "spacing_cm": "range",       # marco: distancia entre plantas en todas direcciones
    "size_cm": "range",          # espacio que ocupa la planta adulta (árboles, arbustos)
    "depth_cm": "range",
    "method": "enum",            # seed | transplant
    "transplant_age_weeks": "range",
    "plant_out_weeks": "range",  # semanas respecto a la última helada de primavera (negativo = antes)
    "fall_weeks": "range",       # semanas respecto a la primera helada de otoño (negativo = antes)
    "harvest_days": "range",
}
ENUMS = {
    "feeder": {"heavy", "medium", "light", "builder"},
    "frost": {"hardy", "semi-hardy", "tender", "very-tender"},
    "drainage": {"good"},
    "method": {"seed", "transplant"},
}
LISTS = {
    "sun": {"full", "partial", "shade"},
    "soil": {"sand", "loam", "clay", "organic", "rocky"},
    "moisture": {"dry", "moist", "wet", "flooded"},
    "life_cycle": {"annual", "biennial", "perennial", "woody"},
}


def parse_value(field, raw):
    kind = FIELDS[field]
    raw = raw.strip()
    if kind == "text":
        return raw
    if kind == "enum":
        if raw not in ENUMS[field]:
            raise ValueError(f"{field}: valor no admitido {raw!r}")
        return raw
    if kind == "list":
        vals = [v.strip() for v in raw.split(";") if v.strip()]
        if not set(vals) <= LISTS[field]:
            raise ValueError(f"{field}: valor no admitido {raw!r}")
        return vals
    if kind == "num":
        return float(raw)
    # range
    if ".." in raw:
        a, b = raw.split("..", 1)
        return [float(a) if a.strip() else None, float(b) if b.strip() else None]
    v = float(raw)
    return [v, v]


def read_csv(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
CAL_KINDS = {"direct", "seedbed", "transplant", "harvest", "flower"}


def parse_months(raw):
    """«sep1-oct2;ago1» -> quincenas 0..23 (0 = primera de enero)."""
    def half(t):
        t = t.strip()
        if len(t) != 4 or t[:3] not in MESES or t[3] not in "12":
            raise ValueError(f"quincena no válida {t!r} (se escribe como «sep1»)")
        return MESES.index(t[:3]) * 2 + int(t[3]) - 1
    out = set()
    for seg in raw.split(";"):
        a, _, b = seg.partition("-")
        a = half(a); b = half(b) if b else a
        n = (b - a) % 24
        out |= {(a + i) % 24 for i in range(n + 1)}
    return sorted(out)


def num_or_none(s):
    s = (s or "").strip()
    return float(s) if s else None


TIPOS = ("oficial", "academica", "divulgacion", "sin-fuente")
IDIOMAS = ("es", "en", "multi", "")


def load_source_meta(known):
    """Tipo e idioma de cada fuente ({clave: [tipo, idioma]}) y errores si falta o sobra alguna."""
    errors, meta = [], {}
    for i, r in enumerate(read_csv("fuentes_tipo.csv"), 2):
        if r["tipo"] not in TIPOS:
            errors.append(f"fuentes_tipo.csv:{i}: tipo desconocido {r['tipo']!r}")
        if r["idioma"] not in IDIOMAS:
            errors.append(f"fuentes_tipo.csv:{i}: idioma desconocido {r['idioma']!r}")
        meta[r["key"]] = [r["tipo"], r["idioma"]]
    with open(os.path.join(DATA, "plagas.json"), encoding="utf-8") as f:
        known = known | set(json.load(f)["sources"])
    known |= {r["fuente"] for r in read_csv(os.path.join("fr", "plantes.csv"))}
    for k in sorted(known - set(meta)):
        errors.append(f"fuente sin tipo en fuentes_tipo.csv: {k!r}")
    return meta, errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.path.join(ROOT, "CPlants.db"))
    args = ap.parse_args()
    ids = {name: nid for nid, name in sqlite3.connect(args.db).execute("SELECT ND_ID, ND_NAME FROM NODE")}
    errors = []

    sources = {r["key"]: [r["title"], r["url"]] for r in read_csv("design_sources.csv")}

    traits = {}
    for i, r in enumerate(read_csv("plant_traits.csv"), 2):
        plant, field, src = r["plant"], r["field"], r["source"]
        if plant not in ids:
            errors.append(f"plant_traits.csv:{i}: planta desconocida {plant!r}"); continue
        if field not in FIELDS:
            errors.append(f"plant_traits.csv:{i}: campo desconocido {field!r}"); continue
        try:
            value = parse_value(field, r["value"])
        except ValueError as e:
            errors.append(f"plant_traits.csv:{i}: {e}"); continue
        if not src:
            errors.append(f"plant_traits.csv:{i}: falta la fuente"); continue
        traits.setdefault(ids[plant], {})[field] = [value, src, r.get("note", "")]

    calendars = {}
    cal_rows = [("plant_calendar.csv", i, r) for i, r in enumerate(read_csv("plant_calendar.csv"), 2)]
    if os.path.exists(os.path.join(DATA, "plant_calendar_manual.csv")):
        cal_rows += [("plant_calendar_manual.csv", i, {**r, "region": "manual"})
                     for i, r in enumerate(read_csv("plant_calendar_manual.csv"), 2)]
    for fname, i, r in cal_rows:
        plant = r["plant"]
        if plant not in ids:
            errors.append(f"{fname}:{i}: planta desconocida {plant!r}"); continue
        if r["kind"] not in CAL_KINDS:
            errors.append(f"{fname}:{i}: tipo desconocido {r['kind']!r}"); continue
        if not r["source"]:
            errors.append(f"{fname}:{i}: falta la fuente"); continue
        try:
            halves = parse_months(r["months"])
        except ValueError as e:
            errors.append(f"{fname}:{i}: {e}"); continue
        calendars.setdefault(ids[plant], []).append(
            {"region": r["region"], "kind": r["kind"], "halves": halves, "src": r["source"], "note": r["note"]})

    context = []
    for i, r in enumerate(read_csv("relation_context.csv"), 2):
        ends = []
        for k in ("affecting", "affected"):
            v = r[k].strip()
            if v != "*" and v not in ids:
                errors.append(f"relation_context.csv:{i}: planta desconocida {v!r}")
            ends.append("*" if v == "*" else ids.get(v))
        if r["timing"] not in ("same", "next", "both"):
            errors.append(f"relation_context.csv:{i}: timing debe ser same, next o both")
        context.append({
            "from": ends[0], "to": ends[1], "type": r["type"].strip() or None,
            "range": num_or_none(r["range_m"]), "near": num_or_none(r["near_m"]),
            "nearSign": int(r["near_sign"]) if r["near_sign"].strip() else None,
            "timing": r["timing"], "src": r["source"], "note": r["note"],
        })

    rules = {"minYears": None, "notAfter": [], "sequence": None}
    for r in read_csv("rotation_rules.csv"):
        entry = {"src": r["source"], "note": r["note"]}
        if r["rule"] == "min_years_same_family":
            rules["minYears"] = {"value": float(r["value"]), **entry}
        elif r["rule"] == "not_after":
            prev, nxt = r["value"].split(">")
            rules["notAfter"].append({"prev": prev, "next": nxt, **entry})
        elif r["rule"] == "sequence":
            rules["sequence"] = {"value": r["value"].split(">"), **entry}

    used = {t[1] for p in traits.values() for t in p.values()} | {c["src"] for c in context}
    used |= {w["src"] for ws in calendars.values() for w in ws}
    used |= {r["src"] for r in rules["notAfter"]} | {x["src"] for x in (rules["minYears"], rules["sequence"]) if x}
    # las fuentes de las relaciones (umn, wikipedia…) están en la BD y llegan por cplant.js
    db_sources = {k for (k,) in sqlite3.connect(args.db).execute("SELECT SR_KEY FROM SOURCE")} \
        if "SOURCE" in {n for (n,) in sqlite3.connect(args.db).execute("SELECT name FROM sqlite_master")} else set()
    for k in sorted(used - set(sources) - db_sources):
        errors.append(f"fuente sin definir en design_sources.csv: {k!r}")

    source_meta, meta_errors = load_source_meta(set(sources) | db_sources)
    errors += meta_errors

    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)

    out = os.path.join(WEB, "data", "design.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Generado por web/tools/export_design_data.py desde data/*.csv. No editar a mano.\n")
        f.write("window.CPLANT_DESIGN = ")
        json.dump({"traits": traits, "context": context, "rules": rules, "sources": sources, "calendars": calendars,
                   "sourceMeta": source_meta},
                  f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    n = sum(len(v) for v in traits.values())
    print(f"{n} datos de {len(traits)} plantas, {len(context)} reglas de contexto, "
          f"calendario por meses de {len(calendars)} plantas -> {out}")


if __name__ == "__main__":
    main()
