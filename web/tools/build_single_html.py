"""Genera un único HTML autocontenido de la app web, para enviarlo por correo o WhatsApp.

    python web/tools/build_single_html.py [--out dist/CPlant.html]

Lee web/index.html y mete dentro de él la hoja de estilos, todos los <script src>
(datos incluidos) y las miniaturas de web/img/ como data: URI. El resultado se abre
con doble clic, sin servidor y sin internet. Hay que volver a ejecutarlo después de
regenerar los datos (export_data.py, export_design_data.py, export_pests.py).

Las miniaturas van en window.CPLANT_IMG = {id: "data:image/webp;base64,..."}; app.js
las usa si existen y, si no, las busca en img/ como siempre.
"""
import argparse
import base64
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(HERE)
ROOT = os.path.dirname(WEB)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def safe_script(code):
    # Un "</script" dentro del código cerraría la etiqueta antes de tiempo.
    return re.sub(r"</(script)", r"<\\/\1", code, flags=re.IGNORECASE)


def images_script(img_dir):
    imgs = {}
    for name in sorted(os.listdir(img_dir)):
        stem, ext = os.path.splitext(name)
        if ext.lower() != ".webp" or not stem.isdigit():
            continue
        with open(os.path.join(img_dir, name), "rb") as f:
            imgs[int(stem)] = "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")
    body = ",\n".join(f'{k}:"{v}"' for k, v in sorted(imgs.items()))
    return "window.CPLANT_IMG = {\n" + body + "\n};\n", len(imgs)


def build(web_dir):
    html = read(os.path.join(web_dir, "index.html"))
    missing = []

    def inline_css(m):
        href = m.group(1)
        path = os.path.join(web_dir, href)
        if not os.path.exists(path):
            missing.append(href)
            return m.group(0)
        return "<style>\n" + read(path).replace("</style", "<\\/style") + "\n</style>"

    def inline_js(m):
        src = m.group(1)
        path = os.path.join(web_dir, src)
        if not os.path.exists(path):
            missing.append(src)
            return m.group(0)
        return f"<script>/* {src} */\n" + safe_script(read(path)) + "\n</script>"

    html = re.sub(r'<link\s+rel="stylesheet"\s+href="([^"]+)"\s*/?>', inline_css, html)
    html = re.sub(r'<script\s+src="([^"]+)"\s*>\s*</script>', inline_js, html)
    if missing:
        sys.exit("No se encuentran: " + ", ".join(missing))
    if re.search(r'<script\s+src=|<link\s+rel="stylesheet"', html):
        sys.exit("Queda algún <script src> o <link> sin incrustar: revisa el formato en index.html")

    imgs, n = images_script(os.path.join(web_dir, "img"))
    # Las imágenes van antes que el resto de scripts para que app.js las encuentre.
    first = html.index("<script>")
    html = html[:first] + "<script>/* img/*.webp */\n" + imgs + "</script>\n" + html[first:]
    return html, n


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "dist", "CPlant.html"))
    ap.add_argument("--web", default=WEB, help="carpeta de la app (por defecto web/)")
    a = ap.parse_args()
    html, n = build(a.web)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"{a.out}: {len(html.encode('utf-8')) / 1e6:.1f} MB, {n} miniaturas")


if __name__ == "__main__":
    main()
