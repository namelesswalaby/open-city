"""Oxgate south side: the Viaduct Street shops (`oxgate_viaduct_shops`): bakery, pawnshop, tax man.

The bakery owns its half: a cream glazed-brick building of 1938 with a rounded glass-block
corner, a green fin of a sign and a window on the pavement where people stop to watch the
ovens. The landlord owns the rest and spends nothing on it: a brown brick pawnshop with a
stepped front and bars, and the tax man in the narrow one with the shingled hood, who paid
for the seven-metre pencil on the roof himself. Behind: the flour silo, the oven stack,
room for the vans, and a drive in at the east end.

What sticks out is a shape: the round corner, the canopy, the fin, the hood, the pencil, what a body bumps into. Brick, glass,
bars, bread, guitars and lettering are paint, in one image made here.

Game axes (x east, y up, z south), front +Z on Viaduct Street, zero in the middle of the
lot (50 x 25 m).

    python3 art/build.py oxgate_viaduct_shops
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_game import bl
from oc_painter import mix, ramp
from oc_painter_civic import Civic, inner_window, old

NAME = "oxgate_viaduct_shops"
T = 0.3
BX0, BX1, BZ0, BZ1 = -24.0, 0.0, -6.0, 9.5       # the bakery
R = 3.2                                           # its corner
BH = 5.4
PX1, PZ0 = 9.4, -3.2                              # the pawnshop
XX1, XZ0 = 16.0, -0.6                             # the tax man
FZ = 9.3                                          # the landlord's front stands a brick back
STEPS = ((BX1, 2.2, 4.7), (2.2, 6.6, 5.5), (6.6, PX1, 4.95))
ENTRY, SHOP, WATCH = (-19.2, 1.9, 0.0, 2.5), (-14.2, 6.6, 0.7, 3.0), (-4.9, 7.4, 0.9, 3.4)
PW, PD = (2.9, 3.6, 1.0, 2.7), (7.4, 1.1, 0.0, 2.3)
TW, TD = (12.3, 3.4, 0.8, 2.5), (15.0, 1.05, 0.0, 2.2)
corner = [(BX0 + R - R * math.sin(a), BZ1 - R + R * math.cos(a)) for a in (math.radians(90 * i / 4) for i in range(5))]    # from the front round to the side

PLAIN = {
    "green": "#2f6b55", "cream": "#e2d6b4", "trim": "#c9bfa8", "steel": "#aeb4b5", "frame": "#c8ccc8", "iron": "#2a2d30", "door": "#2f6b55", "door_b": "#3b3f46", "plaster": "#e8e0cd",
    "wood": "#8a6440", "desk": "#a98a5c", "crust": "#b9762f", "icing": "#e7b7b4", "flour": "#ebe5d6", "gilt": "#d0a548", "pencil": "#e0ab2e", "rubber": "#d9808a", "lamp": "#f6e7b0",
    "line": "#e8e2cf", "bin": "#3b4f63", "block": "#a9c4c0", "drum": "#a33f35", "reveal": "#b8ad94", "leaf": "#4d7a50", "bottle": "#8fb9cc",
}


def bread(r, x0, x1, y, h, k):
    cv.loaf_row(r, x0, x1, y, max(3, int((x1 - x0) / (0.34 + 0.06 * (k % 3)))), h * 0.8)


def cake_window(r, x0, y0, x1, y1):
    cv.shelves(r, x0 + 0.3, y0 + 1.05, x1 - 0.3, y1 - 0.35, 2, bread, back="#6b4c30")
    for x in np.linspace(x0 + 0.9, x1 - 0.9, 4):
        cv.lamp_in(r, x, y1 - 0.62, y1)
    r.fill("#e9dfc8", r.box(x0, y0 + 0.02, x1, y0 + 0.42))                         # the sill, dressed in white
    r.shade(r.box(x0, y0 + 0.02, x1, y0 + 0.36), op.STAIN, 0.18)
    cx = x0 + 1.55                                                              # a cake for somebody
    for w, y, h, c in ((0.44, 0.42, 0.30, "#e7b7b4"), (0.32, 0.72, 0.26, "#f3e2dc"), (0.20, 0.98, 0.24, "#e7b7b4")):
        r.fill(c, r.box(cx - w, y0 + y, cx + w, y0 + y + h))
        r.fill("#fff4ea", r.box(cx - w, y0 + y + h - 0.05, cx + w, y0 + y + h))
        for q in np.arange(cx - w + 0.04, cx + w, 0.10):
            r.fill("#fff4ea", r.oval(q, y0 + y + h - 0.06, 0.04, 0.05))
        r.shade(r.box(cx + w * 0.5, y0 + y, cx + w, y0 + y + h), op.STAIN, 0.4)
    cv.loaf_row(r, x0 + 2.5, x0 + 4.4, y0 + 0.42, 5, 0.30, chance=0.0)
    cv.loaf_row(r, x0 + 4.6, x1 - 0.2, y0 + 0.42, 6, 0.22, ("#e7b7b4", "#8c5424", "#f0dcb4"), 0.0)


def oven_window(r, x0, y0, x1, y1):
    a, c = x0 + 1.3, x1 - 0.9                                                    # the deck oven, two mouths open
    r.fill("#98a0a0", r.box(a, y0, c, y1 - 0.55))
    r.mottle(1.2, 0.3, 0.08)
    r.fill("#2f6b55", r.box(a - 0.1, y1 - 0.55, c + 0.1, y1 - 0.30))
    w = (c - a) / 3
    for i in range(3):
        for j in range(3):
            hot = (i, j) in ((1, 1), (2, 2))
            m = r.box(a + w * i + 0.12, y0 + 0.28 + 0.52 * j, a + w * i + w - 0.12, y0 + 0.62 + 0.52 * j)
            r.fill("#f0872a" if hot else "#26282a", m)
            if hot:
                r.light(r.oval(a + w * (i + 0.5), y0 + 0.45 + 0.52 * j, w * 0.8, 0.5, 0.95), "#ffb45a", 0.55)
                cv.loaf_row(r, a + w * i + 0.2, a + w * i + w - 0.2, y0 + 0.29 + 0.52 * j, 4, 0.2, ("#7d4216",), 0.0)
            r.fill("#d5dad8", r.box(a + w * i + 0.12, y0 + 0.65 + 0.52 * j, a + w * i + w - 0.12, y0 + 0.68 + 0.52 * j))
    for x in (x0 + 0.55, x1 - 0.42):                                             # racks
        for k in range(4):
            r.fill("#b4b9ba", r.box(x - 0.36, y0 + 0.15 + 0.42 * k, x + 0.36, y0 + 0.19 + 0.42 * k))
            cv.loaf_row(r, x - 0.33, x + 0.33, y0 + 0.19 + 0.42 * k, 3, 0.22, chance=0.05)
        for s in (-0.36, 0.33):
            r.fill("#b4b9ba", r.box(x + s, y0, x + s + 0.03, y0 + 1.85))
    r.fill("#a98a5c", r.box(x0 + 1.6, y0, x0 + 4.4, y0 + 0.16))                    # the bench, dusted
    r.fill("#efe9da", r.box(x0 + 1.5, y0 + 0.13, x0 + 4.5, y0 + 0.19))
    for x in (x0 + 2.0, x1 - 2.2):
        cv.lamp_in(r, x, y1 - 0.75, y1, shade_="#c8ccc8")


def pawned(r, x0, y0, x1, y1):
    r.fill("#54442f", r.box(x0, y0, x1, y1), 0.6)
    for i, c in enumerate(("#a4552a", "#c8862e", "#2c2623", "#8c2f26")):          # guitars
        x = x0 + 0.40 + 0.46 * i
        y = y0 + 0.62 + 0.06 * (i % 2)
        r.fill("#3a2a1e", r.line(x, y + 0.2, x, y + 0.88, 0.05))
        r.fill(c, r.oval(x, y, 0.17, 0.17))
        r.fill(c, r.oval(x, y + 0.22, 0.13, 0.13))
        r.fill("#1c1512", r.oval(x, y + 0.10, 0.05, 0.05))
    for x, y, w, h in ((2.25, 0.32, 0.56, 0.42), (2.90, 0.32, 0.50, 0.36), (2.35, 0.80, 0.44, 0.34)):      # televisions
        r.fill("#2b2926", r.box(x0 + x, y0 + y, x0 + x + w, y0 + y + h))
        r.fill("#6f929a", r.box(x0 + x + 0.05, y0 + y + 0.05, x0 + x + w - 0.13, y0 + y + h - 0.05))
    r.fill("#5b3a2a", r.box(x0, y0, x1, y0 + 0.28))                                # the tray in front: watches, rings
    r.fill("#7a2f38", r.box(x0 + 0.06, y0 + 0.08, x1 - 0.06, y0 + 0.24))
    for i in range(26):
        r.fill("#e2bb5a" if i % 3 else "#d8dcda", r.oval(r.rng.uniform(x0 + 0.15, x1 - 0.15), y0 + r.rng.uniform(0.11, 0.21), 0.03, 0.03))


def office(r, x0, y0, x1, y1):
    r.fill("#8f8a74", r.box(x0, y0, x1, y1), 0.5)
    for i in range(4):                                                          # files along the back
        r.fill("#6c7678" if i % 2 else "#4f6076", r.box(x0 + 1.9 + 0.36 * i, y0, x0 + 2.23 + 0.36 * i, y0 + 0.85))
        for k in range(3):
            r.fill("#c9cfca", r.box(x0 + 2.0 + 0.36 * i, y0 + 0.14 + 0.26 * k, x0 + 2.12 + 0.36 * i, y0 + 0.17 + 0.26 * k))
    r.fill("#a98a5c", r.box(x0 + 0.25, y0 + 0.05, x0 + 1.75, y0 + 0.20))
    for i in range(6):                                                          # paper, in heaps
        r.fill("#efe8d6", r.box(x0 + 0.32 + 0.23 * i, y0 + 0.20, x0 + 0.52 + 0.23 * i, y0 + 0.24 + 0.07 * ((i * 3) % 5)))
    r.fill("#efe8d6", r.box(x0 + 2.2, y0 + 1.0, x0 + 2.75, y0 + 1.42))            # the calendar, one day ringed
    r.fill("#b23a33", r.box(x0 + 2.2, y0 + 1.30, x0 + 2.75, y0 + 1.42))
    r.fill("#b23a33", r.oval(x0 + 2.58, y0 + 1.12, 0.06, 0.06))


def paint(b):
    k = {}
    r = b.piece(34, 5.4, 30, wrap=True, name="glazed brick")                       # cream glazed brick: long, thin, laid close
    op.brick(r, "wall", course=0.15, length=r.mw / round(r.mw / 0.44), lively=0.25)
    r.light(((r.Y / 0.15) % 1.0 > 0.7) * r.noise(1.5, 0.5), "#ffffff", 0.18)
    for y in (4.30, 3.0, 0.9):
        for _ in range(12):
            r.drip(r.rng.uniform(0, r.mw), y, r.rng.uniform(0.3, 1.0), r.rng.uniform(0.05, 0.12), "#8c857c", r.rng.uniform(0.2, 0.45))
    op.weather(r, 0.0, 0.5, 0, neutral=True)
    b.paint("glazed", r, "strip", role="wall", anchor="zero")
    r = b.piece(34, 2.4, 28, wrap=True)
    op.brick(r, "#76523c")
    for _ in range(16):
        r.drip(r.rng.uniform(0, r.mw), 2.4, r.rng.uniform(0.5, 1.6), 0.10, op.SOOT, 0.3)
    b.paint("brick", r, "strip", anchor="zero")
    r = b.piece(34, 2.4, 28, wrap=True)                                            # his: painted over, twice, and coming off
    op.brick(r, "#a3937f", lively=0.15)
    r.fill("#76523c", ramp(r.noise(0.7, 0.5, 3), 0.66, 0.74), 0.8)
    r.shade(r.noise(1.2, 1.8) ** 2, op.STAIN, 0.3)
    b.paint("brick_b", r, "strip", anchor="zero")
    r = b.piece(34, 2.8, 28, wrap=True)                                            # white tile to the elbow, then plaster
    cv.lined(r, "#cfd8c6", "#e8dfca", 1.2, matchboard=False, rail="#2f6b55", top=None, skirting="#4a4a44")
    r.shade(r.box(0, 0.12, r.mw, 1.15) * (((r.X / 0.2) % 1.0 < 0.07) | ((r.Y / 0.2) % 1.0 < 0.08)), op.STAIN, 0.3)
    b.paint("lined", r, "strip")
    r = b.piece(34, 1.6, 30, wrap=True)
    cv.tiles(r, "#d3cab4", "#4f6f62", 0.2)
    b.paint("floor", r, "strip")
    r = b.piece(34, 1.6, 30, wrap=True)
    cv.tiles(r, "#8f4f3c", "#814434", 0.2)
    r.fill("#ebe5d6", ramp(r.noise(0.7, 0.4), 0.62, 0.9), 0.4)                      # flour in it for good
    b.paint("quarry", r, "strip")
    r = b.piece(34, 1.4, 30, wrap=True)
    cv.boards(r, "#7d5f43", 0.14)
    b.paint("boards", r, "strip")
    r = b.piece(34, 1.4, 26, wrap=True)
    r.fill("#5f6b58")
    r.mottle(0.05, 0.05, 0.2)
    r.shade(r.noise(1.6, 0.8) ** 2, "#3a2f22", 0.5)
    b.paint("carpet", r, "strip")
    r = b.piece(34, 2.0, 26, wrap=True)
    cv.felt(r)
    b.paint("roof", r, "strip")
    r = b.piece(34, 1.8, 26, wrap=True)
    cv.ground(r, "#515254")
    b.paint("asphalt", r, "strip")
    r = b.piece(34, 1.5, 28, wrap=True)
    cv.ground(r, "#a39d91", joint=1.5)
    b.paint("paving", r, "strip")
    r = b.piece(34, 1.2, 30, wrap=True)
    op.shingles(r, "#6a5140")
    b.paint("shingle", r, "strip")

    g = "#2f6b55"
    inside = lambda w, h, cols, **q: inner_window(b, w, h, cols, 1, frame="#c8ccc8", wall="#e8dfca", px=24, meet=None, land="#8d8878", **q)
    long_ = inside(6.6, 2.4, 4)
    pic = cv.shop_window(b, SHOP[1], SHOP[3] - SHOP[2], cake_window, g, 3, px=42, name="cake window")
    k["shop"] = SHOP + (pic, long_)
    pic = cv.shop_window(b, WATCH[1], WATCH[3] - WATCH[2], oven_window, g, 4, px=42, transom=0.42, name="oven window", warm="#a8763c", seed=1.0)
    k["watch"] = WATCH + (pic, long_)
    short = inside(1.6, 1.1, 2, seed=2.0)
    b.windows = {(2.2, 1.3): (cv.outer_window(b, 2.2, 1.3, 3, 1, g, "#d8cfb2", px=34, meet=None, blinds=(0.3, 0.3, 0.0)), short),
                 (1.3, 1.0): (cv.outer_window(b, 1.3, 1.0, 3, 1, "#2a2d30", "#8f8671", px=34, meet=None, blinds=(0.5, 0.5, 0.5)), short)}
    r = b.piece(1.25, 2.1, 36, name="glass block")
    r.fill("#a9c4c0")
    r.blocks("#a9c4c0", 0.208, 0.21, 0.022, "#dfe3da", vary=0.05, tints=("#c4dad4", "#8fb0b0", "#b9cdb8"), chance=0.5, offset=0.0, lip=0.35)
    r.light(r.box(0, 1.2, r.mw, r.mh) * r.noise(0.7, 0.5), "#ffffff", 0.4)
    r.shade(1 - ramp(r.Y, 0.0, 0.7), "#3a4c4a", 0.45)
    for y in (0.68, 1.38):
        r.fill("#c8ccc8", r.box(0, y - 0.03, r.mw, y + 0.03))
    k["blocks"] = r
    r = b.piece(2.2, 1.0, 30, name="lantern glass")
    cv.lights(r, 0, 0, r.mw, r.mh, 3, 1, "#8f9696", 0.07, (), 3.0, 0.5)
    k["lantern"] = r

    # the landlord's two fronts, each in one piece
    r = b.piece(PX1 - BX1, 5.5, 40, name="pawnshop front")
    op.brick(r, "#76523c")
    r.fill("#5b3f2f", r.box(0, 0, r.mw, 0.35), 0.6)
    for x0, x1, y in STEPS:                                                      # under each step's stone: a course on end, and soot
        r.fill("#8a6046", r.box(x0, y - 0.30, x1, y - 0.08) * ((r.X / 0.11) % 1.0 > 0.14), 0.7)
        r.shade(r.box(x0, y - 0.55, x1, y) * ramp(r.Y, y - 0.55, y), op.SOOT, 0.45)
    a, w, s, h = PW
    r.fill("#c9bfa8", r.box(a - w / 2 - 0.12, s - 0.16, a + w / 2 + 0.12, s))
    r.fill("#c9bfa8", r.box(a - w / 2 - 0.12, h, a + w / 2 + 0.12, h + 0.24))
    r.shade(r.box(a - w / 2, s - 0.55, a + w / 2, s - 0.16) * ramp(r.Y, s - 0.55, s - 0.16), op.SOOT, 0.5)
    cv.show_window(r, a - w / 2, s, a + w / 2, h, pawned, "#2a2d30", 3, warm="#8f6b36", seed=2.0)
    for x in np.arange(a - w / 2 + 0.16, a + w / 2, 0.30):                         # the bars, and their shadow on the glass
        r.shade(r.box(x + 0.05, s, x + 0.09, h), op.NIGHT, 0.5)
        r.fill("#33363a", r.box(x - 0.02, s, x + 0.025, h))
        r.light(r.box(x - 0.02, s, x - 0.005, h), "#ffffff", 0.25)
    for y in (s + 0.18, h - 0.2):
        r.fill("#33363a", r.box(a - w / 2, y - 0.03, a + w / 2, y + 0.03))
    x, w, s, h = PD
    r.fill("#c9bfa8", r.box(x - w / 2 - 0.12, h, x + w / 2 + 0.12, h + 0.24))
    r.fill("#2a2d30", r.box(x - w / 2 - 0.08, 0, x + w / 2 + 0.08, h))
    for i in range(7):                                                          # the folding gate, pushed back
        r.fill("#4a4e52", r.line(8.05 + 0.10 * i, 0.05, 8.15 + 0.10 * i, 2.3, 0.025))
        r.fill("#4a4e52", r.line(8.15 + 0.10 * i, 0.05, 8.05 + 0.10 * i, 2.3, 0.025))
    q = r.cut(0.8, 3.24, 6.4, 4.06, name="pawnshop sign")
    cv.signboard(q, "PAWN", "#e6c25a", "#8c2f26", edge="#8c2f26", second="GOLD   GUITARS   NO QUESTIONS", thick=0.26)
    for x in (0.3, 1.0, 6.9, 9.1):
        r.drip(x, 4.6, r.rng.uniform(0.8, 1.8), 0.12, op.SOOT, 0.4)
    r.fill("#cdbf9f", r.box(6.62, 1.25, 6.78, 1.75))                              # what he will not take, by the door
    op.weather(r, 0.0, 0.5, 0)
    k["pawn"] = r
    r = b.piece(XX1 - PX1, 3.9, 40, name="tax office front")
    op.brick(r, "#a3937f", lively=0.15)
    r.fill("#76523c", ramp(r.noise(0.6, 0.4, 3), 0.70, 0.76), 0.75)
    a, w, s, h = TW[0] - PX1, *TW[1:]
    r.fill("#5b6d86", r.box(a - w / 2 - 0.10, 0.25, a + w / 2 + 0.10, h + 0.10))
    r.raised(a - w / 2 + 0.05, 0.32, a - 0.06, s - 0.10, 0.03, sunk=True)
    r.raised(a + 0.06, 0.32, a + w / 2 - 0.05, s - 0.10, 0.03, sunk=True)
    cv.show_window(r, a - w / 2, s, a + w / 2, h, office, "#c8ccc8", 2, warm="#a89a6a", blind=0.24, seed=0.5)
    r.letters("TAX", a - w / 4, s + 0.62, 0.42, "#e9c45e", thick=0.24, thin=0.14, gap=0.3, serif=False)
    x = TD[0] - PX1
    r.fill("#c8ccc8", r.box(x - 0.62, 0, x + 0.62, 2.32))
    op.weather(r, 0.0, 0.6, 2)
    r.shade(r.box(0, 2.5, r.mw, r.mh), op.NIGHT, 0.5)                                # under the hood
    k["tax"] = r
    r = b.piece(4.4, 0.7, 44, name="tax sign")
    cv.signboard(r, "TAXES DONE", "#efe8d6", "#33507a", second="AND UNDONE", serif=False)
    k["tax_sign"] = r
    r = b.piece(6.4, 0.5, 40, name="bakery sign")
    cv.signboard(r, "BREAD FROM FOUR", "#efe8d6", g, serif=False)
    k["band"] = r
    r = b.piece(1.9, 6.2, 26, name="bakery fin")
    r.fill(g)
    r.mottle(0.6, 0.9, 0.08)
    r.fill("#efe8d6", r.box(0.35, 0.5, 1.55, 5.7))
    r.shade(r.box(0.35, 0.5, 1.55, 5.7) * r.noise(0.6, 1.2) ** 2, op.STAIN, 0.35)
    for i, c in enumerate("BREAD"):
        r.letters(c, 0.95, 4.78 - 1.0 * i, 0.72, "#b5402c", thick=0.26, thin=0.18, serif=False)
    for y in (0.5, 5.7):
        r.drip(0.5, y, 0.9, 0.08, op.RUST, 0.6)
        r.drip(1.3, y, 0.6, 0.06, op.RUST, 0.5)
    k["fin"] = r

    b.doors = {}
    for key, c in (("door", g), ("door_b", "#3b3f46"), ("chair", "#4a5b78")):
        r = b.piece(1.0, 2.25, 36, name={"door": "bakery door", "door_b": "back door", "chair": "tax office door"}[key])
        cv.panel_door(r, c, glass=key != "door_b", kick="#a9a59a")
        b.doors[key] = r
    r = b.piece(3.0, 3.0, 24, name="shutter")
    r.fill("#a7aeae")
    r.shade((r.Y / 0.15) % 1.0 < 0.3, op.NIGHT, 0.45)
    r.light((r.Y / 0.15) % 1.0 > 0.75, "#ffffff", 0.3)
    for _ in range(8):
        r.drip(r.rng.uniform(0, 3), 3.0, r.rng.uniform(0.5, 2.0), 0.08, op.RUST, 0.45)
    k["shutter"] = r

    # indoors
    r = b.piece(6.4, 1.42, 32, name="cake counter")
    r.fill(g)
    r.raised(0.05, 0.12, 6.35, 0.82, 0.04)
    cv.shelves(r, 0.08, 0.86, 6.32, 1.40, 2, lambda q, a_, c_, y, h_, i: cv.loaf_row(q, a_, c_, y, 20, h_ * 0.8, ("#e7b7b4", "#8c5424", "#f0dcb4", "#b9762f"), 0.1), back="#e9e2cc", wood="#c8ccc8")
    k["counter"] = r
    r = b.piece(4.0, 2.1, 32, name="bread shelves")
    cv.shelves(r, 0, 0, 4.0, 2.1, 4, bread)
    k["bread"] = r
    r = b.piece(6.4, 2.7, 32, name="ovens")
    r.fill("#a4abab")
    r.mottle(1.5, 0.3, 0.08)
    for i in range(3):
        for j in range(3):
            x, y = 0.2 + 2.08 * i, 0.65 + 0.6 * j
            hot = (i, j) in ((1, 1), (2, 0))
            r.fill("#ef8a2e" if hot else "#26282a", r.box(x, y, x + 1.84, y + 0.42))
            if hot:
                r.light(r.oval(x + 0.92, y + 0.2, 1.0, 0.4, 0.9), "#ffcf7a", 0.6)
                cv.loaf_row(r, x + 0.1, x + 1.7, y + 0.02, 5, 0.22, ("#7d4216",), 0.0)
            r.fill("#dfe3e0", r.box(x, y + 0.44, x + 1.84, y + 0.49))
    r.shade(r.box(0, 0, 6.4, 0.4), op.SOOT, 0.6)
    k["ovens"] = r
    r = b.piece(0.72, 1.8, 40, name="bread rack")
    cv.rack_of(r, lambda q, a_, c_, y, h_, i: cv.loaf_row(q, a_, c_, y, 3, h_, chance=0.0))
    k["rack"] = r
    r = b.piece(1.0, 0.9, 32, name="flour sacks")
    cv.crate(r, "#ddd5c0", 4)
    k["sacks"] = r
    r = b.piece(0.75, 1.05, 32, name="bread trays")
    cv.crate(r, "#d9a42e", 6)
    k["trays"] = r
    r = b.piece(4.4, 1.6, 30, name="guitars")                                       # on the wall behind the cases
    r.fill("#8a7a5c")
    r.shade((((r.X / 0.12) % 1.0 - 0.5) ** 2 + ((r.Y / 0.12) % 1.0 - 0.5) ** 2) < 0.03, op.NIGHT, 0.6)
    for i, c in enumerate(("#b9762f", "#c4482c", "#26282a", "#8c5424", "#33507a", "#d8b45a")):
        x, y = 0.42 + 0.71 * i, 0.38 + 0.08 * (i % 2)
        r.shade(r.oval(x + 0.05, y - 0.04, 0.22, 0.24), op.NIGHT, 0.5)
        r.fill("#4a3222", r.line(x, y + 0.2, x, y + 1.0, 0.06))
        r.fill("#2a1e16", r.box(x - 0.05, y + 0.95, x + 0.05, y + 1.1))
        r.fill(c, np.maximum(r.oval(x, y, 0.21, 0.21), r.oval(x, y + 0.27, 0.155, 0.155)))
        r.fill("#1c1512", r.oval(x, y + 0.13, 0.055, 0.055))
        r.light(r.oval(x - 0.08, y - 0.02, 0.05, 0.12), "#ffffff", 0.3)
    k["guitars"] = r
    r = b.piece(5.0, 1.0, 32, name="glass case")
    r.fill("#6b4a30")
    r.raised(0.04, 0.05, 4.96, 0.52, 0.03)
    r.fill("#3a2a2c", r.box(0.05, 0.56, 4.95, 0.96))
    for i in range(70):
        r.fill(("#e2bb5a", "#d8dcda", "#e2bb5a", "#b23a33")[i % 4], r.oval(r.rng.uniform(0.15, 4.85), 0.60 + 0.16 * int(r.rng.integers(2)) + 0.03, 0.035, 0.03))
    r.light(r.box(0.05, 0.9, 4.95, 0.96), "#dfeeee", 0.7)
    k["case"] = r
    r = b.piece(0.8, 0.6, 32, name="television")
    r.fill("#2b2926")
    r.fill("#6f929a", r.box(0.06, 0.08, 0.60, 0.52))
    r.light(r.box(0.10, 0.34, 0.34, 0.48), "#ffffff", 0.35)
    k["tv"] = r
    r = b.piece(2.4, 1.36, 32, name="filing cabinets")
    cv.drawers(r, "#8d9698", 5, 4)
    k["files"] = r
    r = b.piece(2.4, 1.9, 28, name="back room shelves")
    cv.shelves(r, 0, 0, 2.4, 1.9, 4, lambda q, a_, c_, y, h_, i: cv.tin_row(q, a_, c_, y, 8, h_, ("#6b5a48", "#3b4f63", "#8c5424", "#b8ad94")))
    k["junk"] = r
    b.name_all({})
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#a98a5c", "#4a5b78", "#3a3c3e", px=34)
    b.tables = cv.tables(b, "#a98a5c", "#4a4038", px=22)
    b.levels, b.casing_role, b.edge_role = [0.04], "frame", "trim"
    return k


def inset(d):
    return [(BX0 + d, BZ0 + d), (BX1 - d, BZ0 + d), (BX1 - d, BZ1 - d)] + [(x + d * (x < BX0 + R - 0.01), z - d) for x, z in corner[:-1]] + [(BX0 + d, corner[-1][1])]


def build():
    oc.reset()
    rooms = [cv.prism(inset(0.1), 0.0, 4.8), (BX1 - 0.02, PX1 - 0.1, 0.0, 3.9, PZ0 + 0.1, FZ - 0.1), (PX1 - 0.1, XX1 - 0.1, 0.0, 3.4, XZ0 + 0.1, FZ - 0.1)]
    b = Civic(NAME, cv.Sheet(1024, 1600, seed=1938), rooms, px=40)
    k = paint(b)
    m = b.m

    def shell(along, at, a, c, top, ceil, out, face, gaps=(), cap="trim", inside=True, solid=True, base=0.0):
        """A wall to its parapet: paint outside, the room's lining to the ceiling, the parapet's back over the roof."""
        gaps = [g if len(g) > 4 or g[2] < 0.1 else old.pics(b, g) for g in gaps]
        b.wall(along, at, a, c, 0.0, top, out, face, None, gaps=gaps, solid=solid, cap=cap, base=base)
        if inside:
            b.wall(along, at, a, c, 0.0, ceil, out, None, "lined", gaps=gaps, solid=False, reveal=None, line_base=0.04)
        way = {("x", 1): "n", ("x", -1): "s", ("z", 1): "w", ("z", -1): "e"}[(along, out)]
        b.rect(way, a, c, ceil + 0.2, top, at - out * T / 2, face or "brick", base=0.0)

    # --- the ground ---
    b.slab([(BX0, BZ0), (-9.4, BZ0), (-9.4, BZ1)] + corner, 0.0, 0.04, m["floor"], solid=True)
    b.pad(-9.4, BX1, BZ0, BZ1, "quarry")
    b.pad(BX1, PX1, PZ0, FZ, "boards")
    b.pad(PX1, XX1, XZ0, FZ, "carpet")
    b.slab([(BX0, BZ0), (BX1, BZ0), (BX1, BZ1)] + corner, -1.5, 0.0, m["green"])
    b.skirt(BX1 + 0.1, XX1, XZ0, FZ, "brick", out=0.03)
    b.skirt(BX1 + 0.1, PX1, PZ0, XZ0, "brick", out=0.03, sides="nw")
    b.pad(-25.0, 25.0, BZ1 + 0.02, 12.5, "paving")
    b.pad(BX1, XX1, FZ, BZ1 + 0.02, "paving", sides="")
    b.pad(-25.0, 25.0, -12.5, BZ0, "asphalt")
    b.pad(BX1, 25.0, BZ0, PZ0, "asphalt", sides="e")
    b.pad(PX1, 25.0, PZ0, XZ0, "asphalt", sides="e")
    b.pad(XX1, 25.0, XZ0, BZ1 + 0.02, "asphalt", sides="es")

    # --- the bakery's walls ---
    fz, bz = BZ1 - T / 2, BZ0 + T / 2
    shell("x", fz, BX0 + R, BX1, BH, 4.75, 1, "glazed", [ENTRY, k["shop"], k["watch"]], cap="green")
    b.casing("x", fz, ENTRY, 1, "frame")
    b.leaf("x", fz, ENTRY, 1, b.doors["door"], "frame", leaves=2)
    for p, q in zip(corner, corner[1:]):
        nx, nz = -(q[1] - p[1]), q[0] - p[0]
        l = math.hypot(nx, nz)
        nx, nz = (nx / l, nz / l) if nx * (p[0] - BX0 - R) + nz * (p[1] - BZ1 + R) > 0 else (-nx / l, -nz / l)
        pi, qi = [(v[0] - (v[0] - BX0 - R) / R * T, v[1] - (v[1] - BZ1 + R) / R * T) for v in (p, q)]
        P = lambda v, y, d=0.0: (v[0] + nx * d, y, v[1] + nz * d)
        for y0, y1, name in ((0.0, 0.9, "green"), (3.0, BH, "glazed")):
            b.poly([P(q, y0), P(p, y0), P(p, y1), P(q, y1)], name, look=(nx, 0, nz), base=0.0)
        b.picture([P(q, 0.9), P(p, 0.9), P(p, 3.0), P(q, 3.0)], k["blocks"])
        b.picture([P(pi, 0.9), P(qi, 0.9), P(qi, 3.0), P(pi, 3.0)], k["blocks"])
        b.poly([P(pi, 0.04), P(qi, 0.04), P(qi, 0.9), P(pi, 0.9)], "lined", look=(-nx, 0, -nz), base=0.04)
        b.poly([P(pi, 3.0), P(qi, 3.0), P(qi, 4.75), P(pi, 4.75)], "plaster", look=(-nx, 0, -nz))
        b.poly([P(pi, 4.95), P(qi, 4.95), P(qi, BH), P(pi, BH)], "glazed", look=(-nx, 0, -nz), base=0.0)
        b.poly([P(pi, BH), P(qi, BH), P(q, BH), P(p, BH)], "green", look=(0, 1, 0))
        b.loft([P(p, 0.0), P(q, 0.0), P(qi, 0.0), P(pi, 0.0)], [P(p, BH), P(q, BH), P(qi, BH), P(pi, BH)], solid=True, seen=False)
        for y in (4.3, 4.65, 5.26):                                             # the green bands run round it
            b.poly([P(q, y, 0.015), P(p, y, 0.015), P(p, y + 0.14, 0.015), P(q, y + 0.14, 0.015)], "green", look=(nx, 0, nz))
    shell("z", BX0 + T / 2, BZ0, BZ1 - R, BH, 4.75, -1, "glazed", [(2.6, 2.2, 1.6, 2.9), (-3.4, 1.3, 0.0, 2.3)], cap="green")
    old.door(b, "z", BX0 + T / 2, -1, (-3.4, 1.3, 0.0, 2.3), m, shut=True)
    back = [(-20.6, 1.4, 1.5, 2.7), (-13.6, 3.0, 0.0, 3.0), (-8.6, 1.2, 0.0, 2.3), (-3.8, 3.0, 0.0, 3.0)]
    shell("x", bz, BX0, BX1, BH, 4.75, -1, "glazed", back, cap="green")
    old.door(b, "x", bz, -1, back[2], m)
    for g, low in ((back[1], 2.6), (back[3], 1.3)):                                # one shutter rolled up, one left half down
        b.block((g[0], 3.12, BZ0 - 0.1), (3.3, 0.45, 0.4), "steel", sides="newud")
        u0, u1 = g[0] - 1.5, g[0] + 1.5
        b.show("n", u0, u1, low, 3.0, BZ0 + 0.10, k["shutter"].uv(0, 0, 3.0, 3.0 - low))
        b.show("s", u0, u1, low, 3.0, BZ0 + 0.13, k["shutter"].uv(0, 0, 3.0, 3.0 - low))
    b.hit((-3.8, 2.2, bz), (3.0, 1.6, 0.2))
    shell("z", BX1 - T / 2, BZ0, BZ1, BH, 4.75, 1, "glazed", cap="green")
    for y in (4.3, 4.65, 5.26):
        b.rect("s", BX0 + R, BX1, y, y + 0.14, BZ1 + 0.015, "green")
        b.rect("w", BZ0, BZ1 - R, y, y + 0.14, BX0 - 0.015, "green")
    # its canopy follows the corner
    rim = [(BX0 + R - (R + 1.3) * math.sin(a), BZ1 - R + (R + 1.3) * math.cos(a)) for a in (math.radians(90 * i / 4) for i in range(5))]
    for i in range(4):
        b.slab([corner[i], corner[i + 1], rim[i + 1], rim[i]], 3.2, 3.38, m["green"])
    b.block((-15.8, 3.29, BZ1 + 0.65), (10.0, 0.18, 1.3), "green", sides="seud")
    b.block((BX0 - 0.65, 3.29, 5.2), (1.3, 0.18, 2.2), "green", sides="nwud")
    b.rect("s", -20.8, -10.9, 3.25, 3.33, BZ1 + 1.315, "steel")
    # the fin
    b.block((-17.3, 6.4, BZ1 + 0.35), (0.42, 6.2, 1.9), "green", pics={"e": k["fin"], "w": k["fin"]}, sides="nsewd")
    b.block((-17.3, 9.58, BZ1 + 0.35), (0.6, 0.16, 2.1), "steel", sides="nsewud")
    b.show("s", -16.6, -10.2, 4.75, 5.22, BZ1 + 0.03, k["band"])
    # the roof: flat, with a raised lantern over the ovens, the stack, a fan
    ring = inset(0.25)
    b.slab(ring, 4.75, 4.95, m["roof"], solid=True, seen=False)
    b.poly([(x, 4.95, z) for x, z in ring], "roof", look=(0, 1, 0))
    b.poly([(x, 4.75, z) for x, z in ring], "plaster", look=(0, -1, 0))
    lx0, lx1, lz0, lz1 = -8.6, -1.4, -3.4, 5.6
    for way, a, c, at in (("n", lx0, lx1, lz0), ("s", lx0, lx1, lz1), ("w", lz0, lz1, lx0), ("e", lz0, lz1, lx1)):
        for i in range(3):
            b.show(way, a + (c - a) * i / 3, a + (c - a) * (i + 1) / 3, 4.95, 6.0, at, k["lantern"])
    b.hit(((lx0 + lx1) / 2, 5.5, (lz0 + lz1) / 2), (lx1 - lx0, 1.0, lz1 - lz0))
    b.block(((lx0 + lx1) / 2, 6.1, (lz0 + lz1) / 2), (lx1 - lx0 + 0.8, 0.2, lz1 - lz0 + 0.8), "roof", solid=True, sides="nsewud")
    b.seen.lathe(bl((-9.6, 0, -4.6))[:2], [(4.95, 0.72), (12.6, 0.52), (12.6, 0.64), (13.0, 0.64)], 8, [m["cream"], m["green"], m["green"]])
    b.solid.lathe(bl((-9.6, 0, -4.6))[:2], [(4.9, 0.72), (13.0, 0.6)], 8, b.first)
    b.block((-20.0, 5.4, -2.0), (1.4, 0.9, 1.4), "steel", solid=True)
    b.block((-14.6, 5.25, 0.6), (0.9, 0.6, 0.9), "steel")

    # --- in the bakery: the shop ---
    b.wall("x", 3.6, BX0 + T, -9.5, 0.04, 4.75, 1, "lined", "lined", gaps=[(-11.0, 1.2, 0.0, 2.2), (-16.4, 3.0, 1.2, 2.4)], t=0.16, base=0.04, line_base=0.04)
    b.wall("z", -9.4, 3.6, BZ1 - T, 0.04, 4.75, 1, "lined", "lined", gaps=[(5.0, 1.2, 0.0, 2.2)], t=0.16, base=0.04, line_base=0.04)
    b.block((-15.6, 0.75, 5.6), (6.4, 1.42, 0.7), "steel", solid=True, pics={"s": k["counter"]})       # the counter, its glass cases
    b.block((-17.9, 1.61, 5.6), (0.45, 0.3, 0.4), "iron")
    b.block((-20.6, 1.09, 3.95), (4.0, 2.1, 0.5), "wood", solid=True, pics={"s": k["bread"]}, sides="seuw")
    for x, z in ((-11.2, 8.2), (-22.0, 7.0)):                                    # two tables in the light
        b.seen.disc(bl((x, 0.74, z)), 0.42, 0.05, m["wood"], axis="z", sides=8)
        b.block((x, 0.38, z), (0.12, 0.68, 0.12), "iron", sides="nsew")
        b.hit((x, 0.38, z), (0.55, 0.76, 0.55))
        b.desks.chair(x + 0.75, 0.04, z - 0.1, "w")
    b.desks.chair(-11.9, 0.04, 8.3, "e")
    b.block((-14.2, 0.35, BZ1 - 0.65), (6.2, 0.7, 0.6), "wood", solid=True, sides="neuw")     # the window: a cake for somebody
    b.seen.lathe(bl((-15.4, 0, BZ1 - 0.65))[:2], [(0.7, 0.34), (0.98, 0.34), (0.98, 0.22), (1.3, 0.18)], 8, m["icing"])
    b.block((-12.9, 0.82, BZ1 - 0.65), (3.2, 0.24, 0.4), "crust", pics={"n": k["bread"].uv(0.1, 0.05, 3.9, 0.40)}, sides="nu")
    for x in (-19.5, -15.0, -11.5):
        b.seen.lathe(bl((x, 0, 7.2))[:2], [(3.0, 0.32), (3.35, 0.08)], 6, m["lamp"])
        b.block((x, 4.05, 7.2), (0.04, 1.4, 0.04), "iron", sides="ns")
    # --- the bakehouse: the deck oven, mixers, benches, racks, flour ---
    b.block((-5.0, 1.35, -0.2), (6.4, 2.7, 3.0), "steel", solid=True, pics={"s": k["ovens"]})   # the oven, its mouths to the window
    b.block((-5.0, 2.9, -0.2), (6.6, 0.4, 3.2), "green", sides="nsewud")
    b.block((-8.9, 3.3, -3.0), (0.6, 0.6, 3.0), "steel", sides="nsewud")
    for x, z, sx in ((-6.4, 4.6, 3.2), (-2.4, 4.3, 2.4)):
        b.table_at(x, 0.04, z, sx, 1.1, 0.88)
        b.block((x, 0.99, z + 0.1), (sx - 0.6, 0.14, 0.6), "flour", sides="nsewu", pics={"s": k["bread"].uv(0.1, 0.05, 2.4, 0.38), "n": k["bread"].uv(0.1, 0.05, 2.4, 0.38)})
    for x, z in ((-8.4, 7.6), (-7.5, 7.7), (-1.1, 7.4)):                         # racks on wheels by the window
        b.block((x, 0.94, z), (0.72, 1.8, 0.6), "steel", solid=True, pics=dict.fromkeys("nsew", k["rack"]))
    for x, z, s in ((-21.8, 1.6, 1.0), (-19.8, 2.0, 0.8)):                       # mixers in the back shop
        b.block((x, 0.75 * s, z - 0.35), (0.5, 1.5 * s, 0.4), "frame", solid=True)
        b.block((x, 1.45 * s, z), (0.45, 0.35, 1.0), "frame", sides="nsewud")
        b.seen.lathe(bl((x, 0, z + 0.2))[:2], [(0.2, 0.2), (0.45 * s, 0.38), (0.85 * s, 0.42)], 8, m["steel"])
        b.hit((x, 0.45, z + 0.2), (0.7, 0.9, 0.7))
    for x, z, n in ((-22.6, -4.4, 5), (-21.4, -4.6, 3), (-20.3, -4.7, 4)):       # flour on pallets
        b.block((x, 0.06 + 0.1 * n, z), (1.0, 0.2 * n + 0.1, 1.0), "flour", solid=True, pics=dict.fromkeys("nsew", k["sacks"]))
    b.table_at(-15.8, 0.04, -1.0, 3.6, 1.2, 0.9)
    b.block((-10.0, 1.0, 1.4), (0.8, 2.0, 2.6), "frame", solid=True)              # the prover
    b.block((-11.0, 0.56, -4.9), (0.75, 1.05, 0.6), "pencil", solid=True, pics=dict.fromkeys("nsew", k["trays"]))
    for x, z in ((-18.0, -1.0), (-12.5, -2.5), (-5.0, 3.6), (-5.0, 6.6)):
        b.block((x, 4.68, z), (2.4, 0.12, 0.3), "lamp", sides="nsewd")

    # --- the pawnshop ---
    pz = FZ - T / 2
    tops = [(x0 - BX1 + BX1, x1, y) for x0, x1, y in STEPS]
    cv.front_on(b, "s", FZ, BX1, PX1, 0.0, k["pawn"], tops, [PD])
    pw = old.pics(b, PW)[:4] + (k["shop"][4], k["shop"][5])
    shell("x", pz, BX1, PX1, 4.7, 3.83, 1, None, [pw, PD], cap=None)
    for x0, x1, y in STEPS:
        b.rect("n", x0, x1, 4.03, y, FZ - T, "brick", base=0.0)
        b.block(((x0 + x1) / 2, y + 0.06, pz), (x1 - x0 + 0.1, 0.12, T + 0.16), "trim", sides="nsewud")
        if y > 4.7:
            b.hit(((x0 + x1) / 2, (4.7 + y) / 2, pz), (x1 - x0, y - 4.7, T))
    b.rect("w", FZ - T, FZ, 4.7, 5.5, 2.2, "brick", base=0.0)
    b.rect("e", FZ - T, FZ, 4.95, 5.5, 6.6, "brick", base=0.0)
    old.door(b, "x", pz, 1, PD, m, leaf="door_b")
    b.block((8.6, 3.05, FZ + 0.25), (0.16, 0.16, 0.5), "iron", sides="sewud")      # the one camera
    b.beam((5.2, 4.75, FZ), (5.2, 4.95, FZ + 1.35), 0.07, 0.07, m["iron"])        # the three balls
    for dx, dz, y in ((0.0, 1.25, 4.05), (-0.34, 0.8, 4.4), (0.34, 0.8, 4.4)):
        b.seen.lathe(bl((5.2 + dx, 0, FZ + dz))[:2], [(y - 0.24, 0.0), (y - 0.14, 0.19), (y + 0.14, 0.19), (y + 0.24, 0.0)], 7, m["gilt"])
        b.block((5.2 + dx, y + 0.4, FZ + dz), (0.04, 0.4, 0.04), "iron", sides="nsew")
    shell("x", PZ0 + T / 2, BX1, PX1, 4.4, 3.83, -1, "brick", [(7.9, 1.1, 0.0, 2.2), (3.4, 1.2, 2.2, 3.0)])
    old.door(b, "x", PZ0 + T / 2, -1, (7.9, 1.1, 0.0, 2.2), m, leaf="door_b")
    shell("z", PX1 - T / 2, PZ0, FZ - T, 4.4, 3.83, 1, "brick")
    b.floor(BX1 + 0.02, PX1 - 0.05, PZ0 + 0.05, FZ - 0.05, 4.07, "roof", under="plaster", thick=0.24)
    b.block((2.0, 4.5, 0.0), (1.2, 0.9, 1.0), "steel")
    b.wall("z", BX1 + 0.01, PZ0 + T, FZ - T, 0.04, 3.83, 1, "lined", t=0.02, solid=False, base=0.04)      # his side of the bakery's wall
    # inside: cases down one side, the cage at the back, guitars, the back room full of other people's things
    b.wall("x", 0.6, BX1, PX1 - T, 0.04, 3.85, 1, "lined", "lined", gaps=[(3.4, 3.6, 1.05, 2.4), (8.0, 1.1, 0.0, 2.2)], t=0.14, base=0.04, line_base=0.04)
    b.block((3.4, 1.05, 0.7), (3.8, 0.07, 0.8), "wood", solid=True, sides="nsewud")
    for i in range(7):
        b.block((1.85 + 0.517 * i, 1.74, 0.6), (0.04, 1.32, 0.04), "iron", sides="nsew")
    b.hit((3.4, 1.74, 0.6), (3.6, 1.3, 0.1))
    b.block((1.0, 0.5, 4.8), (0.8, 1.0, 5.0), "wood", solid=True, pics={"e": k["case"], "w": k["case"]})
    b.show("e", 2.0, 6.6, 1.5, 3.1, BX1 + 0.05, k["guitars"])
    b.block((5.2, 0.45, 4.2), (1.1, 0.9, 2.6), "wood", solid=True)                # televisions
    for z, h in ((3.4, 0.6), (4.3, 0.5), (5.0, 0.45)):
        b.block((5.2, 0.9 + h / 2, z), (0.8, h, 0.6), "iron", pics={"e": k["tv"], "w": k["tv"]})
    b.seen.lathe(bl((8.4, 0, 2.2))[:2], [(0.04, 0.4), (0.6, 0.4)], 8, m["drum"])
    b.block((1.0, 1.0, -1.6), (1.2, 2.0, 1.4), "wood", solid=True, pics={"e": k["junk"], "s": k["junk"]})
    b.block((4.6, 1.0, -2.3), (2.8, 2.0, 0.7), "steel", solid=True, pics={"s": k["junk"]})
    for x, z, h, r in ((2.6, -0.6, 0.5, "bin"), (3.4, -0.3, 0.7, "crust"), (2.9, -2.0, 0.9, "bin")):
        b.block((x, h / 2, z), (0.6, h, 0.5), r, solid=True)
    for z in (-1.4, 3.0, 6.4):
        b.block((4.8, 3.79, z), (1.8, 0.1, 0.25), "lamp", sides="nsewd")

    # --- the tax man ---
    cv.front_on(b, "s", FZ, PX1, XX1, 0.0, k["tax"], None, [TD])
    tw = TW + (k["shop"][4], k["shop"][5])
    shell("x", pz, PX1, XX1, 3.9, 3.33, 1, None, [tw, TD])
    old.door(b, "x", pz, 1, TD, m, leaf="chair")
    b.slope([(PX1 + 0.05, 4.7, FZ - 0.1), (PX1 + 0.05, 2.95, FZ + 1.15), (XX1 + 0.35, 2.95, FZ + 1.15), (XX1 + 0.05, 4.7, FZ - 0.1)], "shingle", under="wood", edge="wood")
    b.block((12.6, 3.62, FZ + 0.72), (4.4, 0.7, 0.98), "trim", pics={"s": k["tax_sign"]}, sides="sewu")
    shell("z", XX1 - T / 2, XZ0, FZ - T, 3.9, 3.33, 1, "brick_b", [(3.0, 1.4, 1.2, 2.3)])
    shell("x", XZ0 + T / 2, PX1, XX1, 3.9, 3.33, -1, "brick_b", [(10.6, 1.05, 0.0, 2.2)])
    old.door(b, "x", XZ0 + T / 2, -1, (10.6, 1.05, 0.0, 2.2), m, leaf="door_b")
    b.floor(PX1 + 0.02, XX1 - 0.05, XZ0 + 0.05, FZ - 0.05, 3.57, "roof", under="plaster", thick=0.24)
    b.wall("z", PX1 + 0.01, XZ0 + T, FZ - T, 0.04, 3.33, 1, "lined", t=0.02, solid=False, base=0.04)      # his side of the party wall
    b.block((11.2, 4.0, 1.6), (0.9, 0.8, 0.9), "steel")
    # the pencil, propped on two trestles, its point over the pavement
    p0, p1 = (15.0, 4.75, 2.2), (11.6, 7.4, 8.4)
    d = [p1[i] - p0[i] for i in range(3)]
    at = lambda t: tuple(p0[i] + d[i] * t for i in range(3))
    b.beam(at(0.1), at(0.84), 0.62, 0.62, m["pencil"])
    b.beam(at(0.03), at(0.1), 0.66, 0.66, m["steel"])
    b.beam(at(-0.04), at(0.03), 0.6, 0.6, m["rubber"])
    for a_, c_, w0, w1, r in ((0.84, 0.95, 0.62, 0.2, "wood"), (0.95, 0.99, 0.2, 0.04, "iron")):
        b.seen.beam(bl(at(a_)), bl(at(c_)), w0, w0, m[r], end_width=w1, end_height=w1)
    for t in (0.18, 0.66):
        x, y, z = at(t)
        for s in (-1, 1):
            b.beam((x + s * 0.5, 3.57, z + 0.1), (x, y - 0.25, z), 0.09, 0.09, m["iron"])
    # inside: his desk, the other desk, the chairs where you wait, the files
    for x, z in ((12.4, 4.6), (12.0, 1.8)):
        b.table_at(x, 0.0, z, 1.6, 0.8, 0.76)
        b.block((x - 0.4, 0.91, z), (0.45, 0.3, 0.3), "iron")
        b.block((x + 0.45, 0.82, z + 0.05), (0.32, 0.12, 0.4), "flour")
        b.desks.chair(x, 0.04, z - 0.85, "s")
        b.desks.chair(x - 0.3, 0.04, z + 0.85, "n")
    for i in range(3):
        b.desks.chair(10.0, 0.04, 6.0 + 0.62 * i, "e")
    b.block((15.4, 0.70, 5.58), (0.55, 1.36, 2.42), "steel", solid=True, pics={"w": k["files"]}, sides="nswu")
    b.block((9.9, 0.55, 0.9), (0.35, 1.1, 0.35), "frame", solid=True)              # the water cooler
    b.seen.lathe(bl((9.9, 0, 0.9))[:2], [(1.1, 0.08), (1.2, 0.15), (1.5, 0.15)], 7, m["bottle"])
    for z in (2.2, 6.2):
        b.block((12.6, 3.29, z), (2.2, 0.1, 0.5), "lamp", sides="nsewd")

    # --- the yard: the flour silo, bays for the vans, bins; planters and a bench in front ---
    sx, sz = -21.9, -9.2
    for kx in (-0.9, 0.9):
        for kz in (-0.9, 0.9):
            b.block((sx + kx, 1.1, sz + kz), (0.14, 2.2, 0.14), "steel", solid=True, sides="nsew")
    b.seen.lathe(bl((sx, 0, sz))[:2], [(1.2, 0.2), (2.3, 1.35), (7.4, 1.35), (8.0, 0.5), (8.15, 0.5)], 10, [m["steel"], m["frame"], m["steel"], m["steel"]])
    b.solid.lathe(bl((sx, 0, sz))[:2], [(1.2, 0.2), (2.3, 1.35), (7.4, 1.35), (8.15, 0.5)], 8, b.first)
    b.beam((sx, 1.4, sz), (sx + 0.6, 4.2, BZ0), 0.14, 0.14, m["steel"])           # the pipe into the bakehouse
    for x in (-16.6, -13.0, -9.4, -5.8, -2.2):
        b.rect("u", x - 0.05, x + 0.05, -11.9, -6.9, 0.056, "line")
    for x, z in ((3.0, -4.4), (4.4, -4.3), (12.8, -1.6)):
        b.block((x, 0.6, z), (1.1, 1.2, 0.9), "bin", solid=True, sides="nsew")
        b.block((x, 1.23, z), (1.16, 0.08, 0.96), "iron")
    b.block((-24.7, 0.9, -9.4), (0.16, 1.8, 6.0), "brick", solid=True)            # the yard wall, on the west only
    b.block((-4.9, 0.42, BZ1 + 1.7), (2.6, 0.07, 0.45), "wood", sides="nsewud")    # a bench, facing the ovens
    b.block((-4.9, 0.2, BZ1 + 1.7), (2.2, 0.4, 0.1), "iron", sides="nsew")
    b.hit((-4.9, 0.22, BZ1 + 1.7), (2.6, 0.45, 0.45))
    b.block((9.2, 0.3, 11.9), (1.2, 0.6, 0.6), "trim", solid=True)
    b.seen.lathe(bl((9.2, 0, 11.9))[:2], [(0.6, 0.35), (0.95, 0.45), (1.2, 0.0)], 7, m["leaf"], turn=14)
    b.show("s", 17.0, 17.8, 0.0, 1.1, 11.63, k["tax_sign"].uv(0.2, 0.25, 2.2, 0.68))   # his board on the pavement
    b.beam((17.4, 0.0, 11.9), (17.4, 1.1, 11.60), 0.8, 0.04, m["wood"])

    notes = ("Oxgate south side: the Viaduct Street shops on a lot of 50 x 25 m. The bakery (24 x 15.5 m, 5.4 m, cream glazed "
             "brick, a rounded glass-block corner, a green sign fin to 9.7 m, an oven stack to 13 m): step-free double doors, a "
             "shop, and a bakehouse seen through its own window; two van shutters behind, a flour silo in the yard. A brown "
             "brick pawnshop (stepped front, barred window, three gilt balls, a cage, a back room) and the tax man's narrow "
             "office with a shingled hood and a seven-metre pencil on the roof. All three walkable, front and back. The vans' "
             "drive is at the east end. One image, 1024 across, painted by the script; the pawnshop's and the tax man's fronts are each one piece of it. "
             "The bakery's glazed brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        mid = corner[2]
        for (p, q), w in ((((BX0 + R, BZ1), mid), (-0.4, 0, 0.9)), ((mid, (BX0, BZ1 - R)), (-0.9, 0, 0.4))):
            f.poly([(q[0], 0, q[1]), (p[0], 0, p[1]), (p[0], BH, p[1]), (q[0], BH, q[1])], w)
        f.poly([(BX0 + R, 0, BZ1), (BX1, 0, BZ1), (BX1, BH, BZ1), (BX0 + R, BH, BZ1)], (0, 0, 1), proud=0.3)
        f.poly([(BX0, 0, BZ0), (BX0, 0, BZ1 - R), (BX0, BH, BZ1 - R), (BX0, BH, BZ0)], (-1, 0, 0), proud=0.3)
        f.box(BX0, BX1, 0, BH, BZ0, BZ1, "ne")
        f.poly([(BX0, BH, BZ0), (BX0, BH, BZ1 - R), (mid[0], BH, mid[1]), (BX0 + R, BH, BZ1), (BX1, BH, BZ1), (BX1, BH, BZ0)], (0, 1, 0))
        f.box(-20.8, -10.9, 3.2, 3.38, BZ1, BZ1 + 1.3, "su")
        f.poly([(-21.0, 3.38, BZ1), (-21.0, 3.38, BZ1 + 1.25), (BX0 - 0.9, 3.38, BZ1 - 1.6 + 1.2), (BX0 - 1.2, 3.38, 5.2), (BX0, 3.38, 5.2)], (0, 1, 0), deep=0.4)
        f.box(-17.51, -17.09, 3.4, 9.66, BZ1 - 0.6, BZ1 + 1.3, "nsew", deep=0.3, proud=0.3)
        f.box(lx0, lx1, BH - 0.2, 6.2, lz0, lz1, "nsewu")
        f.box(-10.2, -9.0, BH - 0.3, 13.0, -5.2, -4.0, "nsewu")
        f.box(sx - 1.3, sx + 1.3, 1.8, 7.7, sz - 1.3, sz + 1.3, "nsewu")
        for x0, x1, y in STEPS:
            f.poly([(x0, 0, FZ), (x1, 0, FZ), (x1, y + 0.1, FZ), (x0, y + 0.1, FZ)], (0, 0, 1), proud=0.3)
        f.box(BX1, PX1, 0, 4.4, PZ0, FZ, "neu")
        f.box(PX1, XX1, 0, 2.9, FZ - 0.1, FZ, "s", proud=0.2)
        f.box(PX1, XX1, 0, 3.9, XZ0, FZ, "neu")
        f.poly([(PX1, 2.95, FZ + 1.15), (XX1 + 0.3, 2.95, FZ + 1.15), (XX1, 4.7, FZ - 0.1), (PX1, 4.7, FZ - 0.1)], (0, 0.6, 0.8), proud=0.8)
        a, c = at(0.0), at(0.95)
        for s in (-1, 1):
            f.poly([(a[0], a[1] - 0.35, a[2]), (c[0], c[1] - 0.05, c[2]), (c[0], c[1] + 0.15, c[2]), (a[0], a[1] + 0.35, a[2])], (s * 0.87, 0, s * 0.48), deep=0.6, proud=0.6)
    b.finish(notes, tints={"wall": "#e6dab8"}, shots=(("front", 334, 14, 0.86), ("back", 150, 24, 0.9)), middle=(-2.0, 2.6, 0.0), far=far,
             eyes=((-4.9, 1.7, 14.6, 0), (6.4, 1.7, 16.0, 0), (-18.0, 1.7, 8.6, 60), (-3.0, 1.7, 7.6, 330), (8.6, 1.7, 7.8, 320), (15.0, 1.7, 8.2, 330)))


if __name__ == "__main__":
    build()
