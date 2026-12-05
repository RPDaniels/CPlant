"""Recorta las ilustraciones al contenido, las centra en 256x256 y las copia a image/.

    python tools/art/draw_plants.py && node tools/art/render.js && python tools/art/finish.py
"""
import glob
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), "image")

for f in sorted(glob.glob(os.path.join(HERE, "png", "*.png"))):
    im = Image.open(f).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    w, h = im.size
    s = max(w, h) + 8
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    canvas.paste(im, ((s - w) // 2, (s - h) // 2))
    canvas.resize((256, 256), Image.LANCZOS).save(os.path.join(DST, os.path.basename(f)))
