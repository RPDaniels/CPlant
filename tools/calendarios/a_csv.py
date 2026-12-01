"""Convierte los calendarios leídos de las fuentes (data/fuentes/*.json) en data/plant_calendar.csv.

    python3 tools/calendarios/a_csv.py

Cada fila es una ventana del calendario por meses de una planta en una región:
    plant,region,kind,months,source,note
  region  andalucia (Junta de Andalucía) | es (España, sin zona concreta)
  kind    direct (siembra directa) | seedbed (semillero) | transplant (trasplante o plantación)
          | harvest (cosecha) | flower (floración)
  months  quincenas: «sep1-oct2;ago1-ago2» (1 = primera quincena, 2 = segunda)
Sólo se pasan los cultivos que tienen equivalente claro en el catálogo; el resto se lista al final.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "data", "fuentes")
MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

# cultivo de la fuente -> [(planta del catálogo por su nombre inglés, nota)]
JUNTA = {
    "Acelga": [("Swiss chard", "")], "Ajo": [("Garlic", "")], "Apio": [("Celery", "")],
    "Berenjena": [("Aubergine", "")], "Brócoli": [("Broccoli", "")], "Calabacín*": [("Marrow, courgette", "")],
    "Cebolla*": [("Onion", "")], "Col": [("Early cabbage", "La fuente dice «col», sin precisar variedad")],
    "Coliflor": [("Cauliflower", "")], "Espinaca*": [("Spinach", "")], "Fresa": [("Strawberry", "")],
    "Guisante*": [("Pea", "")], "Haba*": [("Broad bean", "")],
    "Judía verde*": [("Climbing french bean", "La fuente dice «judía verde», sin distinguir enrame y mata baja"),
                     ("Dwarf french bean", "La fuente dice «judía verde», sin distinguir enrame y mata baja")],
    "Lechuga*": [("Lettuce", "")], "Lombarda": [("Red cabbage", "")], "Maíz": [("Sweetcorn,Maize", "")],
    "Melón": [("Melon", "")], "Nabo*": [("Turnip", "")], "Patata": [("Potato", "")], "Pepino*": [("Cucumber", "")],
    "Pimiento": [("Sweet pepper", ""), ("Chilli pepper", "La fuente dice «pimiento», sin distinguir dulce y picante")],
    "Puerro": [("Leek", "")], "Rabanito*": [("Radish", "")], "Remolacha*": [("Beet", "")],
    "Tomate": [("Tomato", "")], "Zanahoria*": [("Carrot", "")],
}
PLANTEA = {
    "Ajedrea": [("Summer savory", "")], "Albahaca": [("Basil", "")], "Borraja": [("Borage", "")],
    "Capuchina": [("Nasturtium", "")], "Eneldo": [("Dill", "")], "Lavanda": [("Lavender", "")],
    "Mejorana": [("Marjoram", "")], "Menta": [("Peppermint", "La fuente dice «menta», sin precisar especie")],
    "Perejil": [("Parsley", "")], "Romero": [("Rosemary", "")], "Salvia": [("Sage", "")],
    "Tomillo": [("Thyme", "")], "Valeriana": [("Valerian", "")],
    "Orégano": [("Oregano", "")], "Caléndula": [("Pot marigold", "")],
}
KIND = {"direct": "direct", "seedbed": "seedbed", "transplant": "transplant", "harvest": "harvest",
        "sow": "direct", "flower": "flower"}


def months(cells, start):
    """Celdas (quincenas desde el mes `start`) -> texto «sep1-oct2;ago1-ago2»."""
    halves = sorted((c + start * 2) % 24 for c in cells)
    runs, cur = [], None
    for h in halves:
        if cur and h == cur[1] + 1:
            cur[1] = h
        else:
            cur = [h, h]
            runs.append(cur)
    # una ventana que cruza fin de año se escribe de un tirón (nov2-feb1)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] == 23:
        runs[0][0] = runs[-1][0] - 24
        runs.pop()
    lab = lambda h: f"{MES[h % 24 // 2]}{h % 2 + 1}"
    return ";".join(lab(a) if a == b else f"{lab(a)}-{lab(b)}" for a, b in runs)


def main():
    rows, skipped = [], []
    for fname, mapping, region, src, start, note in [
        ("junta_huerto_2021.json", JUNTA, "andalucia", "junta-huerto-2021", 8,
         "Fechas orientativas para huertos escolares de Andalucía; según la fuente varían con las temperaturas de la zona"),
        ("plantea_aromaticas.json", PLANTEA, "es", "plantea-aromaticas", 0,
         "Calendario genérico, sin zona climática"),
    ]:
        data = json.load(open(os.path.join(SRC, fname), encoding="utf-8"))
        for crop, kinds in data.items():
            if crop not in mapping:
                skipped.append(f"{fname}: {crop}")
                continue
            for plant, pnote in mapping[crop]:
                for k, cells in kinds.items():
                    if not cells:
                        continue
                    rows.append([plant, region, KIND[k], months(cells, start), src,
                                 "; ".join(x for x in (f"Fuente: «{crop.rstrip('*')}»", pnote, note) if x)])
    out = os.path.join(ROOT, "data", "plant_calendar.csv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["plant", "region", "kind", "months", "source", "note"])
        w.writerows(rows)
    print(f"{len(rows)} ventanas -> {out}")
    if skipped:
        print("Sin equivalente en el catálogo:", ", ".join(skipped))


if __name__ == "__main__":
    main()
