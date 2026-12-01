"""Lee el «Calendario de aromáticas y flores comestibles» de Plantea (pág. 5 del PDF de MITECO/CENEAM)
muestreando el color de las barras en cada quincena.
Preparación (en un directorio vacío con el PDF descargado como m.pdf):
    pdftoppm -f 5 -l 5 -r 200 -png m.pdf p5
    pdftotext -f 5 -l 5 -bbox m.pdf p5.html
Uso:
    python3 -I tools/calendarios/leer_plantea_aromaticas.py <dir> > data/fuentes/plantea_aromaticas.json
Salida: {planta: {tipo: [celdas 0..23; 0 = 1ª quincena de enero]}}, tipos sow, transplant, flower, harvest.
PDF: https://www.miteco.gob.es/es/ceneam/programas-de-educacion-ambiental/hogares-verdes/unhuertoentuterraza_tcm30-171915.pdf"""
import sys, re, json, html
from PIL import Image

D = sys.argv[1]
S = 200 / 72.0
im = Image.open(f"{D}/p5-05.png").convert("RGB")
px = im.load()
txt = open(f"{D}/p5.html", encoding="utf-8").read()
ws = [(float(a), float(b), float(c), float(d), html.unescape(e)) for a, b, c, d, e in
      re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', txt)]


def legend_color(label):
    w = next(w for w in ws if w[4] == label)
    y = (w[1] + w[3]) / 2
    # la muestra de color está a la izquierda de la etiqueta
    for x in range(int((w[0] - 4) * S), int((w[0] - 30) * S), -1):
        p = px[x, int(y * S)]
        if max(p) - min(p) > 60:
            return p
    raise SystemExit(f"sin color para {label}")


COLORS = {"sow": legend_color("Siembra"), "transplant": legend_color("Trasplante"),
          "flower": legend_color("Floración"), "harvest": legend_color("Cosecha")}


def classify(p):
    best, bd = None, 1e9
    for k, c in COLORS.items():
        d = sum((a - b) ** 2 for a, b in zip(p, c))
        if d < bd:
            best, bd = k, d
    return best if bd < 2500 else None


months = [w for w in ws if w[4] in ("E", "F", "M", "A", "J", "Jl", "S", "O", "N", "D") and 130 < w[1] < 140]
months.sort(key=lambda w: w[0])
assert len(months) == 12, months
centres = [(w[0] + w[2]) / 2 for w in months]
step = (centres[-1] - centres[0]) / 11
x0 = centres[0] - step / 2
half = [x0 + step * (i / 2 + 0.25) for i in range(24)]

names = sorted([w for w in ws if w[2] < 110 and 150 < w[1] < 740], key=lambda w: (w[1], w[0]))
rows = []
for w in names:
    if rows and abs(w[1] - rows[-1][1]) < 3:
        rows[-1] = (rows[-1][0] + " " + w[4], rows[-1][1], rows[-1][2])
    else:
        rows.append((w[4], w[1], w[3]))
pitch = (rows[-2][1] - rows[0][1]) / (len(rows) - 2)
out = {}
for name, y0, y1 in rows:
    cy = (y0 + y1) / 2
    res = {}
    for y in range(int((cy - pitch / 2 + 1) * S), int((cy + pitch / 2 - 1) * S)):
        for i, x in enumerate(half):
            k = classify(px[int(x * S), y])
            if k:
                res.setdefault(k, set()).add(i)
    out[name] = {k: sorted(v) for k, v in res.items()}
print(json.dumps(out, ensure_ascii=False))
