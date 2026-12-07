"""Convierte los calendarios leídos de las fuentes (data/fuentes/*.json) en data/plant_calendar.csv.

    python3 tools/calendarios/a_csv.py

Cada fila es una ventana del calendario por meses de una planta en una región:
    plant,region,kind,months,source,note
  region  andalucia (Junta de Andalucía) | malaga (MAPA, provincia de Málaga)
          | andalucia-mapa (MAPA, total de Andalucía) | es (España, sin zona concreta)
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
    "Cebolla*": [("Onion", "")], "Col": [("Early cabbage", "La fuente dice «col», sin precisar variedad"),
                                                       ("Cabbage", "La fuente dice «col», sin precisar variedad")],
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
    "Cebollino": [("Chives", "")],
    "Rosas": [("Rose", "La fuente dice «rosas», sin precisar especie; en el catálogo es el género Rosa")],
}
# Calendario de siembra, recolección y comercialización 2014-2016 del MAPA, provincia de Málaga.
# Da el porcentaje mensual de la superficie sembrada (en frutales, de la floración) y de la producción
# recolectada; se toman los meses con algún porcentaje. Varias filas de la fuente pueden ir a la misma
# planta (variedades): se unen sus meses.
MAPA = {
    "TRIGO DURO": [("Wheat", "")], "TRIGO SEMIDURO Y BLANDO": [("Wheat", "")],
    "CEBADA CABALLAR": [("Barley", "")], "CEBADA CERVECERA": [("Barley", "")], "AVENA": [("Oats", "")],
    "LENTEJAS": [("Lentil", "")], "GARBANZOS": [("Chickpea", "")],
    "VEZA": [("Common vetch", "")], "VEZA PARA FORRAJE": [("Common vetch", "")],
    "ALTRAMUZ": [("White lupin", "")], "BATATA": [("Sweet potato", "")], "BONIATO": [("Sweet potato", "")],
    "GIRASOL": [("Sunflower", "Cultivo de grano: la cosecha es la de la pipa")], "ANÍS": [("Anise", "")],
    "ALFALFA": [("Alfalfa", "Cultivo forrajero: la recolección son los cortes")],
    "BERZA": [("Kale", "La fuente dice «berza» (Brassica oleracea var. acephala)")],
    "ESPÁRRAGO": [("Asparagus", "La siembra es la plantación de las garras")],
    "CARDO": [("Cardoon", "")], "SANDÍA": [("Watermelon", "")],
    "CALABAZA": [("Pumpkin", "La fuente dice «calabaza», sin precisar especie")],
    "ALCACHOFA": [("Globe artichoke", "La siembra es la plantación")],
    "NARANJO DULCE NAVEL NAVELINA": [("Orange", "")], "NARANJO DULCE NAVEL NAVEL": [("Orange", "")],
    "NARANJO DULCE NAVEL NAVELATE": [("Orange", "")], "NARANJO DULCE BLANCAS SALUSTIANA": [("Orange", "")],
    "NARANJO DULCE BLANCAS OTRAS BLANCAS": [("Orange", "")], "NARANJO DULCE BLANCAS VALENCIA LATE": [("Orange", "")],
    "LIMONERO BERNA": [("Lemon", "")], "LIMONERO MESERO": [("Lemon", "")],
    "OTRAS MANZANAS": [("Apple", "")], "PERAL VARIEDAD BLANQUILLA": [("Pear", "")], "OTRAS PERAS": [("Pear", "")],
    "MEMBRILLERO": [("Quince", "")], "NÍSPERO": [("Loquat", "")], "ALBARICOQUERO": [("Apricot", "")],
    "CEREZO Y GUINDO": [("Cherry", "La fuente junta cerezo y guindo")], "MELOCOTONERO": [("Peach", "")],
    "CIRUELO": [("Plum", "")], "HIGUERA": [("Fig", "")], "CHIRIMOYO": [("Cherimoya", "")],
    "GRANADO": [("Pomegranate", "")], "AGUACATE": [("Avocado", "")], "MANGO": [("Mango", "")],
    "ALMENDRO": [("Almond", "")], "NOGAL": [("Walnut", "")],
    "VIÑEDO DE UVA DE MESA": [("Grape", "")], "VIÑEDO DE UVA DE VINIFICACIÓN": [("Grape", "")],
    "VIÑEDO DE UVA PARA PASIFICACIÓN": [("Grape", "")],
    "OLIVAR DE ACEITUNA DE MESA": [("Olive", "")], "OLIVAR DE ACEITUNA DE ALMAZARA": [("Olive", "")],
}
# Mismo calendario del MAPA, total de Andalucía: sólo cultivos que en Málaga tienen 0 ha.
# El algarrobo da la floración en febrero, que no casa con su floración otoñal: sólo se toma la cosecha.
MAPA_AND = {
    "CACAHUETE": [("Peanut", "")], "SOJA": [("Soya bean", "")],
    "CÁÑAMO TEXTIL (FIBRA)": [("Cannabis", "La fuente es el cáñamo textil (fibra)")],
    "COL DE BRUSELAS": [("Brussels sprouts", "")],
    "ALCAPARRA": [("Caper", "")], "ALGARROBO": [("Carob", "Sólo la recolección: la fuente da la floración en febrero, sin confirmar")],
    "NECTARINA": [("Nectarine", "")],
    "FRAMBUESO": [("Raspberry", "En Andalucía es sobre todo cultivo protegido de Huelva")],
    "ARÁNDANO": [("Blueberry", "En Andalucía es sobre todo cultivo de Huelva")],
}
MES_IDX = {m: i for i, m in enumerate(["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"])}
MAPA_NOTE = ("Estadística agraria de {zona} (cultivo comercial, media 2014-2016); "
             "se marcan los meses con algún porcentaje de siembra, floración o recolección")


def mapa_rows(fname, mapping, region, src, zona):
    """Filas de la fuente del MAPA (porcentaje por mes) -> filas del CSV, uniendo las variedades de cada planta."""
    data = json.load(open(os.path.join(SRC, fname), encoding="utf-8"))
    merged, skipped = {}, []
    for crop, kinds in data.items():
        if crop not in mapping:
            skipped.append(f"{fname}: {crop}")
            continue
        for plant, pnote in mapping[crop]:
            for k, pct in kinds.items():
                cells = {MES_IDX[m] * 2 + h for m, v in pct.items() if v > 0 for h in (0, 1)}
                if not cells:
                    continue
                m = merged.setdefault((plant, KIND[k]), {"cells": set(), "crops": [], "notes": []})
                m["cells"] |= cells
                m["crops"].append(crop.capitalize())
                if pnote and pnote not in m["notes"]:
                    m["notes"].append(pnote)
    rows = []
    for (plant, kind), m in merged.items():
        crops = " + ".join(f"«{c}»" for c in m["crops"])
        flower = "En frutales la fuente da la floración" if kind == "flower" else ""
        rows.append([plant, region, kind, months(sorted(m["cells"]), 0), src,
                     "; ".join(x for x in (f"Fuente: {crops}", *m["notes"], flower, MAPA_NOTE.format(zona=zona)) if x)])
    return rows, skipped
# UC Master Gardeners de Ventura (costa del sur de California, zonas Sunset 23-24): sólo
# para plantas sin fuente española. Cultivo de la fuente -> [(planta, nota)].
UC = {
    "KOHLRABI": [("Kohlrabi", "")],
    "OKRA": [("Okra", "")],
    "PARSNIP": [("Parsnip", "")],
    "RUTABAGA": [("Swede", "")],
    "MUSTARD": [("Mustard", "La fuente se refiere a la mostaza de hoja, sin dar especie")],
    "SUMMER SQUASH": [("Marrow, courgette", ""),
                      ("Squash", "La fuente habla de calabaza de verano (Cucurbita pepo), sin distinguir tipos")],
}
UC_NOTE = ("Fuente extranjera: costa del sur de California (zonas Sunset 23-24), clima parecido al de la costa de "
           "Málaga; sólo siembra de semilla, para plantel adelantar 1-2 meses")


def uc_rows(fname, mapping, region, src):
    """Filas de la tabla de UC (meses óptimos y aceptables) -> filas del CSV con los meses óptimos."""
    data = json.load(open(os.path.join(SRC, fname), encoding="utf-8"))
    rows, skipped = [], []
    for crop, d in data.items():
        if crop.startswith("_"):
            continue
        if crop not in mapping:
            skipped.append(f"{fname}: {crop}")
            continue
        cells = sorted(MES_IDX[m] * 2 + h for m in d["optimo"] for h in (0, 1))
        ok = ", ".join(d["aceptable"])
        for plant, pnote in mapping[crop]:
            rows.append([plant, region, "direct", months(cells, 0), src,
                         "; ".join(x for x in (f"Fuente: «{crop.capitalize()}»", pnote,
                                               f"meses óptimos; también aceptable: {ok}" if ok else "meses óptimos",
                                               UC_NOTE) if x)])
    return rows, skipped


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
    for args in [("mapa_malaga_2014_2016.json", MAPA, "malaga", "mapa-malaga-2014-2016", "la provincia de Málaga"),
                 ("mapa_andalucia_2014_2016.json", MAPA_AND, "andalucia-mapa", "mapa-andalucia-2014-2016", "Andalucía")]:
        mrows, mskipped = mapa_rows(*args)
        rows += mrows
        skipped += mskipped
    urows, uskipped = uc_rows("uc_ventura_siembra.json", UC, "uc-costa", "ucmg-ventura-siembra")
    rows += urows
    skipped += uskipped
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
