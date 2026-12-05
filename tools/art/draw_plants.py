"""Dibuja en SVG, con estilo clip-art brillante, las ilustraciones de las plantas mediterráneas (tools/add_plants.py)."""
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg")
os.makedirs(OUT, exist_ok=True)

_gid = [0]


class Art:
    def __init__(self):
        self.defs = []
        self.body = []

    def grad(self, light, mid, dark, cx="35%", cy="30%", r="75%"):
        _gid[0] += 1
        gid = f"g{_gid[0]}"
        self.defs.append(
            f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">'
            f'<stop offset="0" stop-color="{light}"/><stop offset=".45" stop-color="{mid}"/>'
            f'<stop offset="1" stop-color="{dark}"/></radialGradient>')
        return f"url(#{gid})"

    def lgrad(self, c1, c2, x2="0", y2="1"):
        _gid[0] += 1
        gid = f"g{_gid[0]}"
        self.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                         f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
        return f"url(#{gid})"

    def add(self, s):
        self.body.append(s)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="256" height="256">'
                '<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%">'
                '<feDropShadow dx="2" dy="3" stdDeviation="2.2" flood-color="#000" flood-opacity=".35"/></filter>'
                + "".join(self.defs) + '</defs><g filter="url(#sh)">' + "".join(self.body) + "</g></svg>")


OUTLINE = 'stroke="#2b2b1a" stroke-opacity=".55" stroke-width="1.2"'


def leaf(a, x, y, length, width, angle, colors=("#9fd36a", "#4e9a2a", "#2c5e17"), serrate=False, rib=True):
    fill = a.grad(*colors, cx="40%", cy="35%")
    w = width / 2
    if serrate:
        pts = []
        n = 9
        for i in range(n + 1):
            t = i / n
            yy = -length * t
            ww = w * math.sin(math.pi * t) ** 0.8
            pts.append((ww + (2 if i % 2 else 0), yy))
        right = " ".join(f"L{px:.1f},{py:.1f}" for px, py in pts)
        left = " ".join(f"L{-px:.1f},{py:.1f}" for px, py in reversed(pts))
        d = f"M0,0 {right} {left} Z"
    else:
        d = f"M0,0 C{w*1.3:.1f},{-length*.25:.1f} {w*1.1:.1f},{-length*.75:.1f} 0,{-length} C{-w*1.1:.1f},{-length*.75:.1f} {-w*1.3:.1f},{-length*.25:.1f} 0,0 Z"
    s = f'<g transform="translate({x},{y}) rotate({angle})"><path d="{d}" fill="{fill}" {OUTLINE}/>'
    if rib:
        s += f'<path d="M0,0 Q{w*.15:.1f},{-length*.5:.1f} 0,{-length*.92:.1f}" stroke="#d8f0b0" stroke-opacity=".6" stroke-width="1.1" fill="none"/>'
    s += "</g>"
    a.add(s)


def stem(a, d, color="#5b7a2a", width=3):
    a.add(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round"/>')


def ball(a, x, y, rx, ry, colors, angle=0, outline=True):
    fill = a.grad(*colors)
    o = OUTLINE if outline else ""
    a.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({angle} {x} {y})" fill="{fill}" {o}/>')


def shine(a, x, y, rx, ry, op=.55, angle=-30):
    a.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({angle} {x} {y})" fill="#fff" opacity="{op}"/>')


def save(name, a):
    with open(os.path.join(OUT, name + ".svg"), "w") as f:
        f.write(a.svg())


R = random.Random(7)

# ---------------------------------------------------------------- Olivo
a = Art()
stem(a, "M30,40 Q90,70 175,150", "#6d5a3a", 4)
for x, y, ang in [(55, 52, -70), (80, 66, 120), (105, 80, -60), (128, 98, 130), (150, 118, -50), (165, 138, 150), (70, 58, 40)]:
    leaf(a, x, y, 62, 13, ang, ("#d5e3c0", "#8faa72", "#4f6b3d"))
stem(a, "M95,75 Q92,95 85,110", "#6d5a3a", 2)
stem(a, "M120,92 Q122,110 118,128", "#6d5a3a", 2)
ball(a, 82, 125, 15, 20, ("#7d6a8f", "#3b2547", "#170c1f"), 15)
shine(a, 77, 116, 5, 3)
ball(a, 118, 142, 15, 20, ("#c9d873", "#7f9a2b", "#45591a"), -10)
shine(a, 113, 133, 5, 3)
ball(a, 100, 150, 14, 19, ("#8a5a7a", "#4a2040", "#200a1a"), 5)
shine(a, 95, 141, 5, 3)
save("Olive", a)

# ---------------------------------------------------------------- Almendro
a = Art()
leaf(a, 100, 70, 70, 26, -25, serrate=True)
for x, y, ang in [(65, 120, -30), (105, 135, 10), (140, 115, 35)]:
    a.add(f'<g transform="translate({x},{y}) rotate({ang})">'
          f'<path d="M0,-42 C24,-22 26,20 0,36 C-26,20 -24,-22 0,-42 Z" fill="{a.grad("#e7b98a", "#b77a45", "#6e4222")}" {OUTLINE}/>'
          + "".join(f'<path d="M{dx},-30 Q{dx*1.4},0 {dx},28" stroke="#6e4222" stroke-opacity=".45" stroke-width="1.2" fill="none"/>' for dx in (-12, -6, 0, 6, 12))
          + '<ellipse cx="-7" cy="-15" rx="5" ry="10" fill="#fff" opacity=".35"/></g>')
save("Almond", a)

# ---------------------------------------------------------------- Granado
a = Art()
ball(a, 85, 100, 55, 52, ("#ff8a7a", "#d42a2a", "#6e0d12"))
a.add(f'<path d="M68,52 L72,36 L78,48 L85,32 L92,48 L98,36 L102,52 Z" fill="{a.grad("#e8806a", "#b5302a", "#5e1010")}" {OUTLINE}/>')
shine(a, 62, 78, 14, 8, .45)
# media granada
a.add(f'<circle cx="140" cy="140" r="40" fill="{a.grad("#ff7b70", "#c22424", "#6a0d10")}" {OUTLINE}/>')
a.add('<circle cx="140" cy="140" r="33" fill="#f5e3c8"/>')
for i in range(70):
    ang = R.random() * 2 * math.pi
    rr = 30 * math.sqrt(R.random())
    x, y = 140 + rr * math.cos(ang), 140 + rr * math.sin(ang)
    a.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="3.6" ry="4.4" transform="rotate({R.randint(0,180)} {x:.1f} {y:.1f})" fill="#c4122c" stroke="#7a0a1a" stroke-width=".6"/>'
          f'<circle cx="{x-1:.1f}" cy="{y-1.5:.1f}" r="1.1" fill="#fff" opacity=".7"/>')
save("Pomegranate", a)

# ---------------------------------------------------------------- Algarrobo
a = Art()
for dx, dy, rot, curl in [(0, 0, -20, 22), (18, 25, -8, 30), (-10, 45, 5, 18)]:
    fill = a.lgrad("#6b3a1c", "#2a140a", "0", "1")
    d = f"M30,{80+dy} Q100,{40+dy-curl} 170,{70+dy} Q174,{84+dy} 166,{86+dy} Q100,{60+dy-curl} 34,{96+dy} Q24,{90+dy} 30,{80+dy} Z"
    a.add(f'<g transform="rotate({rot} 100 100) translate({dx},0)"><path d="{d}" fill="{fill}" {OUTLINE}/>'
          + "".join(f'<ellipse cx="{50+i*20}" cy="{80+dy-curl*0.8*math.sin(math.pi*(i*20+20)/140)+2:.1f}" rx="6" ry="4" fill="#8a5530" opacity=".55"/>' for i in range(6))
          + f'<path d="M40,{82+dy} Q100,{48+dy-curl} 160,{72+dy}" stroke="#c08a5a" stroke-opacity=".5" stroke-width="2" fill="none"/></g>')
save("Carob", a)

# ---------------------------------------------------------------- Níspero
a = Art()
leaf(a, 70, 120, 95, 36, -50, ("#8fc46a", "#3f7f28", "#1e4512"), serrate=True)
leaf(a, 120, 110, 85, 32, 40, ("#8fc46a", "#3f7f28", "#1e4512"), serrate=True)
stem(a, "M100,40 Q100,70 100,95", "#7a5a30", 3)
for x, y in [(78, 110), (120, 112), (96, 140), (128, 148), (72, 150)]:
    ball(a, x, y, 19, 23, ("#ffe08a", "#f5a524", "#b5600e"), R.randint(-20, 20))
    shine(a, x - 6, y - 9, 5, 3)
    a.add(f'<circle cx="{x}" cy="{y+20}" r="2.5" fill="#5a3a1a"/>')
save("Loquat", a)

# ---------------------------------------------------------------- Pistachero
a = Art()
for x, y, ang in [(60, 110, -35), (100, 125, 5), (140, 105, 40), (95, 80, -5)]:
    a.add(f'<g transform="translate({x},{y}) rotate({ang}) scale(1.35)">'
          f'<path d="M-24,0 C-24,-22 24,-22 24,0 C24,22 -24,22 -24,0 Z" fill="{a.grad("#fbf0d8", "#e0c895", "#9c8050")}" {OUTLINE}/>'
          f'<path d="M-14,-4 C-10,-12 10,-12 14,-4 C10,6 -10,6 -14,-4 Z" fill="{a.grad("#e3f2a0", "#8cbf3a", "#4f7a1c")}" stroke="#6a4a6a" stroke-width="1.5"/>'
          '<ellipse cx="-8" cy="-12" rx="7" ry="3" fill="#fff" opacity=".45"/></g>')
save("Pistachio", a)

# ---------------------------------------------------------------- Naranjo
a = Art()
leaf(a, 100, 52, 55, 26, -60, ("#9ed46a", "#3f8a24", "#1d4a10"))
leaf(a, 100, 52, 50, 24, 35, ("#9ed46a", "#3f8a24", "#1d4a10"))
ball(a, 100, 115, 62, 60, ("#ffd58a", "#ff9a12", "#c25a00"))
for i in range(90):
    ang = R.random() * 2 * math.pi
    rr = 55 * math.sqrt(R.random())
    a.add(f'<circle cx="{100+rr*math.cos(ang):.1f}" cy="{115+rr*math.sin(ang):.1f}" r=".9" fill="#b85000" opacity=".35"/>')
a.add('<circle cx="100" cy="56" r="4" fill="#5c7a20"/>')
shine(a, 75, 88, 17, 10, .5)
save("Orange", a)

# ---------------------------------------------------------------- Limonero
a = Art()
leaf(a, 135, 55, 60, 26, 40, ("#9ed46a", "#3f8a24", "#1d4a10"))
a.add(f'<path d="M30,110 C30,90 40,72 70,62 C100,52 140,58 160,80 C172,92 176,100 184,104 C176,108 172,116 160,128 C140,150 100,160 70,152 C40,144 30,128 30,110 Z" '
      f'transform="rotate(-20 100 105) translate(-6 0)" fill="{a.grad("#fff7a8", "#f5d816", "#b49400")}" {OUTLINE}/>')
a.add('<path d="M24,118 l-8,4 l9,1 Z" fill="#c9a800" transform="rotate(-20 100 105)"/>')
for i in range(70):
    x, y = 50 + R.random() * 100, 75 + R.random() * 60
    a.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r=".8" fill="#9a8000" opacity=".3"/>')
shine(a, 70, 88, 20, 8, .5)
save("Lemon", a)

# ---------------------------------------------------------------- Garbanzo
a = Art()
pts = []
for row in range(5):
    n = 6 - row
    for i in range(n):
        x = 100 + (i - (n - 1) / 2) * 27 + R.uniform(-3, 3)
        y = 165 - row * 22 + R.uniform(-3, 3)
        pts.append((x, y))
for x, y in pts:
    a.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{a.grad("#fff3d0", "#e8c784", "#a8823c")}" {OUTLINE}/>'
          f'<path d="M{x+6:.1f},{y-12:.1f} q5,-2 6,4" stroke="#a8823c" stroke-width="1.6" fill="none"/>'
          f'<path d="M{x-2:.1f},{y-6:.1f} q4,8 1,15" stroke="#a8823c" stroke-opacity=".45" stroke-width="1.2" fill="none"/>'
          f'<ellipse cx="{x-5:.1f}" cy="{y-5:.1f}" rx="4" ry="2.5" fill="#fff" opacity=".55"/>')
save("Chickpea", a)

# ---------------------------------------------------------------- Lenteja
a = Art()
pts = []
for i in range(150):
    t = R.random()
    y = 175 - t * 95 * R.random() ** .5
    half = 80 * (1 - (175 - y) / 100)
    x = 100 + R.uniform(-half, half)
    pts.append((x, y))
pts.sort(key=lambda p: p[1])
for x, y in pts:
    c = R.choice([("#d9c27a", "#9a7d38", "#5e4a1e"), ("#b8b070", "#7a7a38", "#4a4a1e"), ("#d0a070", "#986034", "#5a3418")])
    a.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="9" ry="6" transform="rotate({R.randint(-30,30)} {x:.1f} {y:.1f})" fill="{a.grad(*c)}" stroke="#3a2a10" stroke-opacity=".5" stroke-width=".8"/>'
          f'<ellipse cx="{x-2:.1f}" cy="{y-2:.1f}" rx="3" ry="1.5" fill="#fff" opacity=".5"/>')
save("Lentil", a)

# ---------------------------------------------------------------- Boniato
a = Art()
for (cx, cy, ang, sc) in [(95, 85, -25, 1.0), (110, 130, -10, .9)]:
    a.add(f'<g transform="translate({cx},{cy}) rotate({ang}) scale({sc})">'
          f'<path d="M-85,4 C-70,-14 -40,-32 0,-32 C40,-32 72,-16 82,-2 C88,4 92,8 96,8 C90,12 86,14 80,18 C66,32 40,36 0,34 C-40,32 -68,22 -85,4 Z" fill="{a.grad("#e48a8a", "#a8384a", "#5a1426")}" {OUTLINE}/>'
          '<path d="M-60,-6 q8,4 14,-2 M-10,10 q8,4 14,-2 M30,-12 q8,4 14,-2" stroke="#5a1426" stroke-opacity=".5" stroke-width="1.4" fill="none"/>'
          '<path d="M-85,4 q-10,2 -14,-6" stroke="#7a2a3a" stroke-width="1.5" fill="none"/>'
          '<ellipse cx="-20" cy="-18" rx="30" ry="6" fill="#fff" opacity=".35"/></g>')
save("Sweet potato", a)

# ---------------------------------------------------------------- Cardo
a = Art()
for i, dx in enumerate([-28, -14, 0, 14, 28]):
    x = 100 + dx
    top = 70 + abs(dx) * .6
    a.add(f'<path d="M{x-9},180 C{x-10},140 {x-8},{top+20} {x-4},{top} L{x+4},{top} C{x+8},{top+20} {x+10},140 {x+9},180 Z" '
          f'fill="{a.lgrad("#e9eed8", "#b8c59a", "1", "0")}" {OUTLINE}/>'
          f'<path d="M{x-3},175 L{x-2},{top+8} M{x+3},175 L{x+2},{top+8}" stroke="#9aa878" stroke-width="1" opacity=".7"/>')
for ang in (-70, -40, -15, 15, 40, 70):
    leaf(a, 100, 85, 70, 26, ang, ("#d8e2d0", "#8fa48a", "#4f6650"), serrate=True)
save("Cardoon", a)

# ---------------------------------------------------------------- Alcaparra
a = Art()
stem(a, "M20,175 Q80,150 120,110 Q150,80 185,70", "#6a7a3a", 3)
for x, y in [(45, 165), (80, 145), (110, 120), (150, 88), (175, 74)]:
    for side in (-1, 1):
        a.add(f'<circle cx="{x+side*4}" cy="{y+side*14}" r="11" fill="{a.grad("#b4dc88", "#5c9a3c", "#2e5a1c")}" {OUTLINE}/>')
# capullos (alcaparras)
for x, y in [(60, 140), (95, 125), (140, 100)]:
    ball(a, x, y - 12, 7, 9, ("#c8e28a", "#7aa83a", "#3e6018"))
# flor
cx, cy = 100, 70
for ang in (0, 90, 180, 270):
    a.add(f'<ellipse cx="{cx}" cy="{cy-22}" rx="18" ry="24" transform="rotate({ang+20} {cx} {cy})" fill="{a.grad("#ffffff", "#f6eef6", "#d8c4d8")}" {OUTLINE}/>')
for i in range(26):
    ang = R.uniform(0, 2 * math.pi)
    ln = R.uniform(25, 42)
    x2, y2 = cx + ln * math.cos(ang), cy + ln * math.sin(ang)
    a.add(f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#a03a8a" stroke-width="1.4"/>'
          f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.2" fill="#6a2a6a"/>')
a.add(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#7aa83a"/>')
save("Caper", a)

# ---------------------------------------------------------------- Chufa
a = Art()
for i in range(16):
    x = 100 + R.uniform(-60, 60)
    y = 160 - R.uniform(0, 60) * (1 - abs(x - 100) / 80)
    rx, ry = R.uniform(12, 16), R.uniform(9, 12)
    ang = R.randint(-30, 30)
    a.add(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang})"><ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="{a.grad("#d8b07a", "#9a6a34", "#4e3214")}" {OUTLINE}/>'
          + "".join(f'<path d="M{k},{-ry+1:.1f} Q{k+3},0 {k},{ry-1:.1f}" stroke="#4e3214" stroke-opacity=".55" stroke-width="1.1" fill="none"/>' for k in (-7, -2, 3, 8))
          + f'<ellipse cx="-4" cy="-4" rx="4" ry="2" fill="#fff" opacity=".35"/></g>')
for k in range(5):
    stem(a, f"M100,95 Q{70+k*15},{60-k*3} {60+k*20},{20+R.randint(0,10)}", "#6aa03a", 2.5)
save("Tiger nut", a)

# ---------------------------------------------------------------- Veza común
a = Art()
stem(a, "M100,190 Q95,120 110,40", "#5a8a2a", 3)
for k, y in enumerate([170, 140, 110, 80]):
    side = -1 if k % 2 else 1
    stem(a, f"M{100+(190-y)*0.05:.0f},{y} Q{100+side*40},{y-20} {100+side*70},{y-30}", "#5a8a2a", 1.6)
    for j in range(5):
        t = (j + 1) / 6
        px = 100 + side * 70 * t
        py = y - 30 * t
        leaf(a, px, py, 18, 8, side * 30 - 20, ("#b8e08a", "#5c9a34", "#2c5a18"), rib=False)
        leaf(a, px, py, 18, 8, side * 30 + 160, ("#b8e08a", "#5c9a34", "#2c5a18"), rib=False)
    a.add(f'<path d="M{100+side*70},{y-30} q{side*12},-6 {side*8},-16 q-{side*6},-6 -{side*2},-10" stroke="#5a8a2a" stroke-width="1.2" fill="none"/>')
for x, y in [(112, 40), (100, 58)]:
    a.add(f'<path d="M{x},{y} c-14,-4 -18,-22 -4,-26 c10,-2 18,8 4,26 Z" fill="{a.grad("#ffb0e0", "#c8408a", "#6a1a4a")}" {OUTLINE}/>'
          f'<path d="M{x},{y} c10,-2 16,-12 8,-18 c-6,4 -8,10 -8,18 Z" fill="{a.grad("#f8a0f0", "#9a3ab0", "#4a1a5a")}" {OUTLINE}/>')
a.add(f'<path d="M60,175 Q80,150 85,120 Q90,150 66,178 Z" fill="{a.grad("#c8e088", "#6a9a30", "#34581a")}" {OUTLINE}/>')
save("Common vetch", a)

# ---------------------------------------------------------------- Altramuz
a = Art()
stem(a, "M70,190 L70,100", "#5a8a2a", 3.5)
for k in range(8):
    ang = -160 + k * 20
    leaf(a, 70, 100, 58, 13, ang + 90, ("#b8e08a", "#5c9a34", "#2c5a18"))
# racimo de flores
for k in range(10):
    y = 90 - k * 8.5
    for side in (-1, 1):
        x = 70 + side * (14 - k)
        a.add(f'<ellipse cx="{x}" cy="{y}" rx="{9-k*0.45:.1f}" ry="6.5" fill="{a.grad("#ffffff", "#e6e8ff", "#9aa0d8")}" {OUTLINE}/>')
# altramuces
for x, y in [(130, 160), (155, 148), (150, 172), (175, 166), (125, 182), (170, 186)]:
    a.add(f'<ellipse cx="{x}" cy="{y}" rx="14" ry="12" fill="{a.grad("#fff6b0", "#f0cc40", "#a8801a")}" {OUTLINE}/>'
          f'<ellipse cx="{x-4}" cy="{y-4}" rx="5" ry="3" fill="#fff" opacity=".6"/>'
          f'<path d="M{x+8},{y-8} q3,2 2,6" stroke="#8a6a10" stroke-width="1.4" fill="none"/>')
save("White lupin", a)

# ---------------------------------------------------------------- Alfalfa
a = Art()
stem(a, "M100,190 Q100,130 96,60", "#5a8a2a", 3)
stem(a, "M100,150 Q130,120 150,80", "#5a8a2a", 2.4)
stem(a, "M99,130 Q70,105 55,70", "#5a8a2a", 2.4)
for x, y in [(98, 120), (122, 128), (75, 112), (100, 160), (140, 100), (65, 90)]:
    for ang in (-40, 0, 40):
        leaf(a, x, y, 22, 12, ang, ("#b8e08a", "#5c9a34", "#2c5a18"), rib=False)
for cx, cy in [(96, 50), (152, 68), (52, 58)]:
    for i in range(14):
        x = cx + R.uniform(-9, 9)
        y = cy + R.uniform(-16, 12)
        a.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="4" ry="5.5" transform="rotate({R.randint(-40,40)} {x:.1f} {y:.1f})" fill="{a.grad("#e0b8ff", "#8a4ac8", "#3e1a6a")}" stroke="#2a1040" stroke-opacity=".5" stroke-width=".7"/>')
save("Alfalfa", a)

# ---------------------------------------------------------------- Caléndula
a = Art()
stem(a, "M100,190 Q102,150 100,110", "#4f8a2a", 4)
leaf(a, 100, 170, 55, 18, -55, ("#b8e08a", "#5c9a34", "#2c5a18"))
leaf(a, 100, 160, 55, 18, 55, ("#b8e08a", "#5c9a34", "#2c5a18"))
cx, cy = 100, 80
for ring, (n, ln, w, cols) in enumerate([(22, 58, 11, ("#ffd07a", "#ff9410", "#c85a00")), (18, 44, 10, ("#ffe08a", "#ffa520", "#d06a00"))]):
    for i in range(n):
        ang = i * 360 / n + ring * 8
        a.add(f'<ellipse cx="{cx}" cy="{cy-ln/2-4}" rx="{w/2}" ry="{ln/2}" transform="rotate({ang} {cx} {cy})" fill="{a.grad(*cols, cx="50%", cy="20%")}" stroke="#a04a00" stroke-opacity=".5" stroke-width=".8"/>')
a.add(f'<circle cx="{cx}" cy="{cy}" r="15" fill="{a.grad("#e08a20", "#a85010", "#5a2a05")}" {OUTLINE}/>')
for i in range(30):
    ang = R.uniform(0, 6.3)
    rr = 12 * math.sqrt(R.random())
    a.add(f'<circle cx="{cx+rr*math.cos(ang):.1f}" cy="{cy+rr*math.sin(ang):.1f}" r="1.2" fill="#4a2000" opacity=".6"/>')
save("Pot marigold", a)

# ---------------------------------------------------------------- Aliso marítimo
a = Art()
for ang in range(-80, 81, 20):
    leaf(a, 100 + ang * .6, 185, 40, 7, ang * .8, ("#b8e08a", "#5c9a34", "#2c5a18"), rib=False)
a.add(f'<path d="M20,170 C20,90 180,90 180,170 Z" fill="{a.grad("#a8d080", "#4a8a2a", "#22501a", cy="80%")}" {OUTLINE}/>')
for i in range(170):
    t = R.random()
    ang = math.pi + R.random() * math.pi
    rr = 78 * math.sqrt(R.random())
    x = 100 + rr * math.cos(ang)
    y = 168 + rr * math.sin(ang) * .95
    if y > 168:
        continue
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({R.randint(0,90)})">'
    for k in range(4):
        g += f'<circle cx="0" cy="-3" r="2.8" transform="rotate({k*90})" fill="#fff" stroke="#b8b0c8" stroke-width=".4"/>'
    g += '<circle r="1.2" fill="#e8d050"/></g>'
    a.add(g)
save("Sweet alyssum", a)

# ---------------------------------------------------------------- Orégano
a = Art()
for sx, top in [(80, 45), (100, 35), (120, 50)]:
    stem(a, f"M100,190 Q{sx},120 {sx},{top+10}", "#7a4a3a", 2.5)
    for k in range(5):
        y = 170 - k * 25 + (top - 35) * .5
        x = 100 + (sx - 100) * (190 - y) / (190 - top)
        leaf(a, x, y, 20, 14, -60, ("#a8d47a", "#4f8a30", "#264d14"), rib=False)
        leaf(a, x, y, 20, 14, 60, ("#a8d47a", "#4f8a30", "#264d14"), rib=False)
    for i in range(14):
        x = sx + R.uniform(-13, 13)
        y = top + R.uniform(-10, 10)
        a.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{a.grad("#ffd8ee", "#d878b0", "#8a3a6a")}" stroke="#5a2a4a" stroke-opacity=".5" stroke-width=".6"/>')
save("Oregano", a)

# ---------------------------------------------------------------- Santolina
a = Art()
for i in range(26):
    ang = math.radians(R.uniform(-80, 80))
    ln = R.uniform(25, 50)
    x0 = 100 + R.uniform(-55, 55)
    y0 = 180 - R.uniform(0, 20)
    x1, y1 = x0 + ln * math.sin(ang) * .6, y0 - ln
    a.add(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{a.lgrad("#e0e8d8", "#98a890")}" stroke-width="7" stroke-linecap="round" {OUTLINE.replace("1.2", ".6")}/>')
    for k in range(5):
        t = k / 5
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        a.add(f'<path d="M{px-5:.1f},{py:.1f} L{px+5:.1f},{py-2:.1f}" stroke="#c8d4c0" stroke-width="1.5"/>')
for x, y in [(60, 70), (88, 50), (115, 58), (142, 72), (75, 95), (128, 92)]:
    stem(a, f"M{x},{y+60} L{x},{y}", "#8a9a70", 1.6)
    a.add(f'<circle cx="{x}" cy="{y}" r="10" fill="{a.grad("#fff8a0", "#f0d020", "#a88a00")}" {OUTLINE}/>')
    for i in range(10):
        an = R.uniform(0, 6.3)
        a.add(f'<circle cx="{x+6*math.cos(an):.1f}" cy="{y+6*math.sin(an):.1f}" r="1" fill="#a07a00"/>')
save("Cotton lavender", a)

# ---------------------------------------------------------------- Cantueso
a = Art()
for sx, top, ang in [(70, 70, -12), (100, 55, 0), (130, 72, 12)]:
    stem(a, f"M100,190 Q{(100+sx)/2},140 {sx},{top+40}", "#7a8a60", 2.4)
    for k in range(3):
        y = 175 - k * 22
        leaf(a, 100 + (sx - 100) * (190 - y) / 150, y, 30, 6, -50, ("#d8e2cc", "#90a080", "#56664a"), rib=False)
        leaf(a, 100 + (sx - 100) * (190 - y) / 150, y, 30, 6, 50, ("#d8e2cc", "#90a080", "#56664a"), rib=False)
    g = f'<g transform="translate({sx},{top+40}) rotate({ang})">'
    g += f'<path d="M-11,0 C-13,-20 -11,-38 0,-42 C11,-38 13,-20 11,0 Z" fill="{a.grad("#9a6ac8", "#4a2a7a", "#22103a")}" {OUTLINE}/>'
    for row in range(6):
        for col in range(-2, 3):
            g += f'<circle cx="{col*4}" cy="{-5-row*6.5}" r="2" fill="#2a1048" opacity=".5"/>'
    for bx, br in [(-9, -20), (0, 0), (9, 20)]:
        g += f'<path d="M{bx*0.4},-40 C{bx-12},-55 {bx-8},-75 {bx},-78 C{bx+8},-75 {bx+12},-55 {bx*0.4},-40 Z" transform="rotate({br} 0 -40)" fill="{a.grad("#f0c8ff", "#c07ae8", "#7a3aa8")}" {OUTLINE}/>'
    g += "</g>"
    a.add(g)
save("French lavender", a)

# ---------------------------------------------------------------- Lentisco
a = Art()
stem(a, "M30,170 Q100,120 170,40", "#6a4a30", 4)
for (x, y, ang) in [(60, 150, -30), (95, 122, 60), (120, 98, -40), (150, 66, 50), (80, 140, 150)]:
    stem(a, f"M{x},{y} l{40*math.cos(math.radians(ang-90)):.1f},{40*math.sin(math.radians(ang-90)):.1f}", "#7a6040", 1.5)
    for k in range(4):
        t = (k + 1) / 4.5
        px = x + 40 * t * math.cos(math.radians(ang - 90))
        py = y + 40 * t * math.sin(math.radians(ang - 90))
        leaf(a, px, py, 20, 9, ang - 70, ("#6aa04a", "#2a6020", "#123010"), rib=False)
        leaf(a, px, py, 20, 9, ang + 70, ("#6aa04a", "#2a6020", "#123010"), rib=False)
for cx, cy in [(100, 150), (140, 120)]:
    for i in range(12):
        x, y = cx + R.uniform(-14, 14), cy + R.uniform(-10, 14)
        col = R.choice([("#ff9a8a", "#d4202a", "#6a0a10"), ("#ff9a8a", "#d4202a", "#6a0a10"), ("#8a6a6a", "#2a1a1a", "#000")])
        a.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{a.grad(*col)}" stroke="#300" stroke-opacity=".5" stroke-width=".6"/>')
save("Mastic", a)

# ---------------------------------------------------------------- Retama
a = Art()
for i in range(16):
    x0 = 100 + R.uniform(-8, 8)
    ang = math.radians(-70 + i * 9.5 + R.uniform(-3, 3))
    ln = R.uniform(120, 165)
    x1, y1 = x0 + ln * math.sin(ang), 190 - ln * math.cos(ang)
    cx, cy = (x0 + x1) / 2 + R.uniform(-10, 10), (190 + y1) / 2
    a.add(f'<path d="M{x0:.1f},190 Q{cx:.1f},{cy:.1f} {x1:.1f},{y1:.1f}" stroke="{a.lgrad("#a8c890", "#5a7a48")}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    for k in range(R.randint(3, 6)):
        t = R.uniform(.35, .95)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * 190 + 2 * (1 - t) * t * cy + t * t * y1
        a.add(f'<path d="M{px:.1f},{py:.1f} c-4,-1 -6,-6 -2,-8 c3,-1 6,2 2,8 Z" fill="#ffe040" stroke="#a08000" stroke-width=".6"/>'
              f'<path d="M{px:.1f},{py:.1f} c3,0 6,-3 4,-6 c-3,1 -4,3 -4,6 Z" fill="#fff8b0" stroke="#a08000" stroke-width=".5"/>')
save("White broom", a)

# ---------------------------------------------------------------- Mirto
a = Art()
stem(a, "M40,180 Q90,120 150,40", "#7a5a3a", 3.5)
for k in range(8):
    t = (k + 1) / 9
    x = 40 + 110 * t
    y = 180 - 140 * t
    leaf(a, x, y, 30, 12, -75 + k * 2, ("#7ac05a", "#2e7a28", "#123c10"))
    leaf(a, x, y, 30, 12, 100 - k * 2, ("#7ac05a", "#2e7a28", "#123c10"))
cx, cy = 130, 120
for ang in range(0, 360, 72):
    a.add(f'<ellipse cx="{cx}" cy="{cy-12}" rx="9" ry="12" transform="rotate({ang} {cx} {cy})" fill="{a.grad("#ffffff", "#f8f4ee", "#d8cfc0")}" {OUTLINE}/>')
for i in range(40):
    an = R.uniform(0, 6.3)
    ln = R.uniform(8, 20)
    x2, y2 = cx + ln * math.cos(an), cy + ln * math.sin(an)
    a.add(f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#fff" stroke-width=".9"/><circle cx="{x2:.1f}" cy="{y2:.1f}" r="1.1" fill="#f0d040"/>')
for x, y in [(70, 150), (86, 160), (60, 166)]:
    ball(a, x, y, 9, 11, ("#8a8ad0", "#2a2a6a", "#0a0a20"))
    shine(a, x - 3, y - 4, 3, 2)
save("Myrtle", a)

# ---------------------------------------------------------------- Madroño
a = Art()
for ang in (-60, -20, 20, 60):
    leaf(a, 100, 80, 70, 24, ang, ("#8ac86a", "#2f7a2a", "#123c10"), serrate=True)
for x, y, cols in [(72, 115, ("#ff9a7a", "#e0201a", "#7a0808")), (120, 118, ("#ffb07a", "#f05a10", "#8a2a05")),
                   (95, 145, ("#ff9a7a", "#e0201a", "#7a0808")), (135, 155, ("#ffe08a", "#f0a020", "#9a5a05")),
                   (60, 155, ("#ff9a7a", "#d4181a", "#700808"))]:
    a.add(f'<circle cx="{x}" cy="{y}" r="19" fill="{a.grad(*cols)}" {OUTLINE}/>')
    for i in range(26):
        an = R.uniform(0, 6.3)
        rr = 17 * math.sqrt(R.random())
        a.add(f'<circle cx="{x+rr*math.cos(an):.1f}" cy="{y+rr*math.sin(an):.1f}" r="1.6" fill="#5a0a05" opacity=".35"/>')
    shine(a, x - 6, y - 7, 5, 3)
save("Strawberry tree", a)

# ---------------------------------------------------------------- Aladierno
a = Art()
stem(a, "M40,185 Q90,110 165,45", "#6a4a30", 3.5)
for k in range(7):
    t = (k + 1) / 8
    x = 40 + 125 * t
    y = 185 - 140 * t
    leaf(a, x, y, 40, 20, -100 + k * 4 if k % 2 else 60 - k * 3, ("#9ad07a", "#2e7a2e", "#103c14"), serrate=k % 2 == 0)
for cx, cy in [(90, 125), (125, 95)]:
    for i in range(9):
        x, y = cx + R.uniform(-12, 12), cy + R.uniform(-6, 14)
        col = R.choice([("#ff8a7a", "#c81a1a", "#600808"), ("#7a5a5a", "#2a1018", "#000")])
        a.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{a.grad(*col)}" stroke="#200" stroke-opacity=".5" stroke-width=".6"/>'
              f'<circle cx="{x-1.8:.1f}" cy="{y-1.8:.1f}" r="1.3" fill="#fff" opacity=".6"/>')
save("Mediterranean buckthorn", a)

# ---------------------------------------------------------------- Chumbera
a = Art()


def pad(a, x, y, rx, ry, ang):
    s = f'<g transform="translate({x},{y}) rotate({ang})"><ellipse rx="{rx}" ry="{ry}" fill="{a.grad("#b8e08a", "#5a9a3a", "#2a5a1a")}" {OUTLINE}/>'
    for i in range(14):
        px, py = R.uniform(-rx * .7, rx * .7), R.uniform(-ry * .7, ry * .7)
        if (px / rx) ** 2 + (py / ry) ** 2 < .55:
            s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.6" fill="#e8e0a0"/><path d="M{px:.1f},{py:.1f} l3,-4 M{px:.1f},{py:.1f} l-3,-4" stroke="#f0ead0" stroke-width=".7"/>'
    s += f'<ellipse cx="{-rx*.3:.1f}" cy="{-ry*.4:.1f}" rx="{rx*.25:.1f}" ry="{ry*.15:.1f}" fill="#fff" opacity=".3"/></g>'
    a.add(s)


pad(a, 100, 145, 38, 48, 0)
pad(a, 62, 88, 28, 36, -30)
pad(a, 132, 82, 28, 36, 25)
for x, y, ang in [(48, 50, -30), (70, 54, -10), (120, 45, 10), (145, 50, 30)]:
    a.add(f'<g transform="translate({x},{y}) rotate({ang})"><path d="M-10,-4 C-12,-18 12,-18 10,-4 C9,10 -9,10 -10,-4 Z" fill="{a.grad("#ffc08a", "#e85a20", "#8a1a10")}" {OUTLINE}/>'
          '<path d="M-6,-14 h12" stroke="#7a3a10" stroke-width="2"/><circle cx="-3" cy="-6" r="1" fill="#ffe0a0"/><circle cx="4" cy="-2" r="1" fill="#ffe0a0"/></g>')
save("Prickly pear", a)

# ---------------------------------------------------------------- Aguacate
a = Art()
d = "M0,-60 C18,-60 22,-38 26,-20 C34,6 42,22 36,40 C30,58 -30,58 -36,40 C-42,22 -34,6 -26,-20 C-22,-38 -18,-60 0,-60 Z"
a.add(f'<g transform="translate(70,100) rotate(-15)"><path d="{d}" fill="{a.grad("#6a8a3a", "#2a4a18", "#0e1e08")}" {OUTLINE}/>'
      '<ellipse cx="-12" cy="-30" rx="6" ry="14" fill="#fff" opacity=".25"/></g>')
a.add(f'<g transform="translate(135,115) rotate(15)"><path d="{d}" fill="#2a4a18" {OUTLINE}/>'
      f'<path d="M0,-54 C14,-54 18,-36 22,-18 C29,6 36,20 31,36 C26,52 -26,52 -31,36 C-36,20 -29,6 -22,-18 C-18,-36 -14,-54 0,-54 Z" fill="{a.grad("#f5f8b0", "#d0e070", "#8ab030", cy="60%")}"/>'
      f'<circle cx="0" cy="18" r="19" fill="{a.grad("#d89a6a", "#9a5a2a", "#4a2a10")}" {OUTLINE}/>'
      '<ellipse cx="-6" cy="11" rx="6" ry="4" fill="#fff" opacity=".4"/></g>')
save("Avocado", a)

# ---------------------------------------------------------------- Chirimoyo
a = Art()
leaf(a, 120, 50, 60, 30, 50, ("#9ad07a", "#3a8a2e", "#164814"))
stem(a, "M100,30 L100,55", "#6a4a30", 3)
d = "M0,-55 C35,-55 60,-30 55,5 C50,40 20,62 0,62 C-20,62 -50,40 -55,5 C-60,-30 -35,-55 0,-55 Z"
a.add(f'<g transform="translate(100,115)"><path d="{d}" fill="{a.grad("#d8f0a0", "#8ab84a", "#3e6a1e")}" {OUTLINE}/>')
rows = []
for ry in range(-45, 60, 13):
    for rx in range(-55, 56, 14):
        x = rx + (7 if (ry // 13) % 2 else 0)
        if (x / 55) ** 2 + ((ry - 3) / 60) ** 2 < .9:
            rows.append(f'<path d="M{x-6},{ry-4} Q{x},{ry+9} {x+6},{ry-4}" stroke="#4a7a24" stroke-width="1.4" fill="none" opacity=".75"/>')
a.add("".join(rows) + '<ellipse cx="-22" cy="-25" rx="14" ry="8" fill="#fff" opacity=".35" transform="rotate(-30 -22 -25)"/></g>')
save("Cherimoya", a)

# ---------------------------------------------------------------- Mango
a = Art()
leaf(a, 110, 45, 75, 22, 55, ("#9ad07a", "#3a8a2e", "#164814"))
leaf(a, 110, 45, 70, 20, 95, ("#9ad07a", "#3a8a2e", "#164814"))
stem(a, "M95,30 Q100,40 108,48", "#6a4a30", 3)
_gid[0] += 1
a.defs.append(f'<linearGradient id="mg{_gid[0]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e0302a"/><stop offset=".45" stop-color="#f59a20"/><stop offset=".8" stop-color="#d8c030"/><stop offset="1" stop-color="#6aa030"/></linearGradient>')
a.add(f'<path d="M108,52 C150,50 172,90 165,130 C158,170 120,185 85,175 C45,165 30,130 40,105 C50,80 60,86 80,72 C92,62 98,52 108,52 Z" fill="url(#mg{_gid[0]})" {OUTLINE}/>'
      '<path d="M108,52 C150,50 172,90 165,130 C158,170 120,185 85,175" fill="none" stroke="#000" stroke-opacity=".15" stroke-width="10"/>'
      '<ellipse cx="80" cy="95" rx="20" ry="9" fill="#fff" opacity=".4" transform="rotate(-35 80 95)"/>')
save("Mango", a)

print(len(os.listdir(OUT)), "svg")
