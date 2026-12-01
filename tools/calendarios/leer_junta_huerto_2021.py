"""Lee la rejilla del calendario de 'La aventura de nuestro huerto' (Junta de Andalucía, 2021), págs. 42-43 del libro
(43-44 del PDF), muestreando el color de cada celda (una quincena).
Preparación (en un directorio vacío con el PDF descargado como j21.pdf):
    pdftoppm -f 43 -l 44 -r 200 -png j21.pdf hi
    pdftotext -f 43 -l 44 -bbox j21.pdf bbox.html
Uso:
    python3 -I tools/calendarios/leer_junta_huerto_2021.py <dir> > data/fuentes/junta_huerto_2021.json
Salida: {cultivo: {tipo: [celdas 0..23; 0 = 1ª quincena de septiembre]}}, tipos direct, seedbed, transplant, harvest.
PDF: https://www.juntadeandalucia.es/export/drupaljda/DECO21_Manual%20Infantil_Huerto_2021WEB.pdf"""
import sys, re, json, html
from PIL import Image

D = sys.argv[1]
S = 200 / 72.0
COLORS = {"direct": (160, 94, 154), "seedbed": (67, 174, 72), "transplant": (35, 128, 158), "harvest": (249, 166, 50)}


def classify(rgb):
    best, bd = None, 1e9
    for k, c in COLORS.items():
        d = sum((a - b) ** 2 for a, b in zip(rgb, c))
        if d < bd:
            best, bd = k, d
    return best if bd < 3000 else None


def gray(p):
    return max(p) < 215 and max(p) - min(p) < 25


def group(vals):
    g = []
    for v in vals:
        if g and v - g[-1][-1] <= 2:
            g[-1].append(v)
        else:
            g.append([v])
    return [sum(a) / len(a) for a in g]


def words(page):
    pages = open(f"{D}/bbox.html", encoding="utf-8").read().split("<page ")[1:]
    return [(float(m[1]) * S, float(m[2]) * S, float(m[3]) * S, float(m[4]) * S, html.unescape(m[5]))
            for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pages[page])]


out, order = {}, []
for page, png in [(0, "hi-043.png"), (1, "hi-044.png")]:
    im = Image.open(f"{D}/{png}").convert("RGB")
    px = im.load()
    W, H = im.size
    ws = words(page)
    sep = next(w for w in ws if w[4] == "Sep")
    cultivo = next(w for w in ws if w[4] == "CULTIVO")
    foot = next(w for w in ws if w[4] == "Se" and w[1] > sep[3] + 200)
    top, bottom = sep[3] + 4, foot[1] - 4
    # rejilla: líneas grises verticales y horizontales
    xs = group([x for x in range(int(cultivo[2]) + 4, W - 40)
                if sum(1 for y in range(int(top), int(bottom), 2) if gray(px[x, y])) > (bottom - top) / 2 * 0.3])
    ys = group([y for y in range(int(top) - 30, int(bottom) + 25)
                if sum(1 for x in range(int(xs[0]) + 5, int(xs[-1]) - 5, 2) if gray(px[x, y])) > (xs[-1] - xs[0]) / 2 * 0.3])
    assert len(xs) == 25, (png, len(xs), xs)
    cols = [xs[i] + (xs[i + 1] - xs[i]) * 0.22 for i in range(24)]   # fuera de la estrella central
    rows = [(ys[i] + ys[i + 1]) / 2 for i in range(len(ys) - 1)]
    # límites entre cultivos: líneas en la columna de nombres (allí no hay subfilas)
    lx0, lx1 = int(cultivo[0]) + 2, int(xs[0]) - 6
    by = group([y for y in range(int(top) - 30, int(bottom) + 25)
                if sum(1 for x in range(lx0, lx1) if max(px[x, y]) < 160) > (lx1 - lx0) * 0.6])
    by = sorted(set([ys[0], ys[-1]] + [b for b in by if ys[0] + 3 < b < ys[-1] - 3]))
    names = sorted([w for w in ws if w[2] < xs[0] and w[1] > ys[0] and w[3] < ys[-1]], key=lambda w: (w[1], w[0]))
    for b0, b1 in zip(by, by[1:]):
        name = " ".join(w[4] for w in names if b0 < (w[1] + w[3]) / 2 < b1).replace(" *", "*")
        if not name:
            continue
        order.append(name)
        for r in rows:
            if b0 < r < b1:
                for i, c in enumerate(cols):
                    k = classify(px[int(c), int(r)])
                    if k:
                        out.setdefault(name, {}).setdefault(k, set()).add(i)
print(json.dumps({n: {k: sorted(v) for k, v in out.get(n, {}).items()} for n in order}, ensure_ascii=False))
