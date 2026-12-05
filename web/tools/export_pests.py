"""Genera los datos del inventario de plagas y enfermedades para la app web.

    python web/tools/export_pests.py [--db CPlants.db] [--check]

Lee data/plagas.json (editado a mano, con fuente en cada dato) y la BD de CPlant,
y escribe web/data/pests.js.

Comprueba, y falla si algo no cuadra:
  - cada planta hospedante existe en la BD (se indexa por ND_NAME, en inglés)
  - cada dato de prevención, tratamiento y hospedantes cita una fuente que existe
  - cada tipo de relación enlazado (LT_ID) existe y su texto sigue mencionando la
    plaga (por si la revisión de relaciones renumera o reescribe tipos)

Con --check sólo valida, sin escribir.

El francés se añade al exportar desde data/fr/plagas.json, una memoria de traducción
(texto español -> francés). Si se cambia o se añade un texto español sin traducirlo,
la exportación lo avisa y la app muestra el español en su lugar.
"""
import argparse
import json
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(HERE)
ROOT = os.path.dirname(WEB)

KINDS = {"pest", "disease"}
METHODS = {"cultural", "physical", "biological", "chemical"}
ROLES = {"repels", "trap", "enemies", "suppresses", "favours"}
LANGS = ("es", "en")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(data, plant_ids, link_types):
    errors = []
    sources = data["sources"]
    seen = set()

    def text(obj, where):
        if not isinstance(obj, dict) or any(not obj.get(l) for l in LANGS):
            errors.append(f"{where}: falta el texto en {', '.join(l for l in LANGS if not (obj or {}).get(l))}")

    def src(keys, where):
        if not keys:
            errors.append(f"{where}: sin fuente")
        for k in keys or []:
            if k not in sources:
                errors.append(f"{where}: fuente desconocida «{k}»")

    for p in data["pests"]:
        pid = p.get("id", "?")
        if pid in seen:
            errors.append(f"{pid}: id repetido")
        seen.add(pid)
        if p.get("kind") not in KINDS:
            errors.append(f"{pid}: kind debe ser pest o disease")
        text(p.get("name"), f"{pid}.name")
        for h in p.get("hosts", []):
            if h not in plant_ids:
                errors.append(f"{pid}.hosts: «{h}» no está en la BD")
        if p.get("hosts"):
            src(p.get("hosts_src"), f"{pid}.hosts")
        for field in ("symptoms", "enemies", "notes"):
            if field in p:
                text(p[field], f"{pid}.{field}")
                src(p[field].get("src"), f"{pid}.{field}")
        for field in ("prevention", "treatment"):
            for i, m in enumerate(p.get(field, [])):
                where = f"{pid}.{field}[{i}]"
                text(m, where)
                src(m.get("src"), where)
                if m.get("method") not in METHODS:
                    errors.append(f"{where}: method debe ser uno de {sorted(METHODS)}")
                if not isinstance(m.get("eco"), bool):
                    errors.append(f"{where}: eco debe ser true o false")
        for i, ln in enumerate(p.get("links", [])):
            where = f"{pid}.links[{i}]"
            tid = ln.get("type")
            if ln.get("role") not in ROLES:
                errors.append(f"{where}: role debe ser uno de {sorted(ROLES)}")
            if tid not in link_types:
                errors.append(f"{where}: el tipo de relación {tid} no existe en la BD")
            elif not re.search(ln.get("match", ""), link_types[tid], re.I):
                errors.append(f"{where}: el tipo {tid} ya no menciona «{ln.get('match')}»: «{link_types[tid]}»")
    return errors


def add_french(pests, memory):
    """Pone «fr» en cada texto {es, en} cuya versión española esté en la memoria."""
    missing = []

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("es"), str):
                if o["es"] in memory:
                    o["fr"] = memory[o["es"]]
                else:
                    missing.append(o["es"])
            for k, v in o.items():
                if k not in ("es", "en", "fr"):
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    walk(pests)
    return missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.path.join(ROOT, "CPlants.db"))
    ap.add_argument("--src", default=os.path.join(ROOT, "data", "plagas.json"))
    ap.add_argument("--fr", default=os.path.join(ROOT, "data", "fr", "plagas.json"))
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    data = load(args.src)
    conn = sqlite3.connect(args.db)
    plant_ids = dict(conn.execute("SELECT ND_NAME, ND_ID FROM NODE"))
    link_types = dict(conn.execute("SELECT LT_ID, LT_DESCRIPTION FROM LINK_TYPES"))

    errors = validate(data, plant_ids, link_types)
    if errors:
        print("data/plagas.json tiene errores:", *errors, sep="\n  ", file=sys.stderr)
        sys.exit(1)

    pests = []
    for p in data["pests"]:
        out = {k: v for k, v in p.items() if k not in ("hosts", "links")}
        out["hosts"] = sorted(plant_ids[h] for h in p.get("hosts", []))
        out.setdefault("prevention", [])
        out.setdefault("treatment", [])
        # [LT_ID, papel]; el texto «match» sólo sirve para la validación
        out["links"] = [[ln["type"], ln["role"]] for ln in p.get("links", [])]
        pests.append(out)

    missing_fr = add_french(pests, load(args.fr)) if os.path.exists(args.fr) else ["*"]
    if args.check:
        print(f"OK: {len(pests)} fichas válidas")
        return
    out_path = os.path.join(WEB, "data", "pests.js")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("// Generado por web/tools/export_pests.py desde data/plagas.json. No editar a mano.\n")
        f.write("window.CPLANT_PESTS = ")
        json.dump({"sources": data["sources"], "pests": pests}, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    n_links = sum(len(p["links"]) for p in pests)
    print(f"{len(pests)} plagas y enfermedades, {sum(len(p['hosts']) for p in pests)} hospedantes, "
          f"{n_links} tipos de relación enlazados -> {out_path}")
    if missing_fr:
        print(f"AVISO: {len(missing_fr)} textos sin traducir al francés en data/fr/plagas.json", file=sys.stderr)


if __name__ == "__main__":
    main()
