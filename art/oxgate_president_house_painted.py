"""Oxgate University's President's House and Administrative Offices, painted.

Run with:  python3 art/build.py oxgate_president_house_painted
Today's shape and solid (art/oxgate_president_house.py), on art/lib/oc_campus.py. Georgian-Revival heritage brick
mansion with hunter-green shutters, deep six-column white front portico, blank frieze tablet, steep hipped slate roofs
with twin brick chimneys, rear garden wing facing the quad, and walkable oak-floored reception hall and corridor.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_shape as sh
import oc_trade as ot

W, E = -18.00, 18.00
N, S = -27.50, 27.50
FRONT_Z = 23.00
WING_Z = -14.00
WING_W, WING_E = -14.50, 14.50
WING_N = -25.50
T = 0.38
FL = 0.54
F2_Y = 4.60
EAVE_Y = 8.80
W_EAVE = 8.20
RIDGE_Y = 13.80
CEIL = 4.45

HERITAGE_BRICK = "#91483a"
SHUTTER = "#284b3a"
WHITE = "#f2eee4"
MAHOGANY = "#56311f"


def mansion_bricks(r):
    r.blocks(HERITAGE_BRICK, 0.46, 0.15, 0.022, oc.MORTAR, vary=0.07, tints=("#7d3b2f", "#a35847"), chance=0.26, lip=0.05)
    r.mottle(2.8, 2.0, 0.08)


def shuttered_window(r, dice, cx, y0, y1, w=1.70, shutters=True, seed=0.0):
    x0, x1 = cx - w / 2, cx + w / 2
    # Louvered hunter-green shutters flanking the sash
    if shutters:
        for side in (-1, 1):
            sx0 = (x0 - 0.62) if side < 0 else (x1 + 0.08)
            sx1 = sx0 + 0.54
            r.shade(r.box(sx0 + 0.03, y0 - 0.04, sx1 + 0.04, y1), "#1c120e", 0.45)
            r.fill(SHUTTER, r.box(sx0, y0, sx1, y1))
            r.raised(sx0 + 0.05, y0 + 0.08, sx1 - 0.05, (y0 + y1) / 2 - 0.04, 0.03, sunk=True, lit="#4b7560", dark="#14291f")
            r.raised(sx0 + 0.05, (y0 + y1) / 2 + 0.04, sx1 - 0.05, y1 - 0.08, 0.03, sunk=True, lit="#4b7560", dark="#14291f")
            y_l = y0 + 0.14
            while y_l < y1 - 0.14:
                r.shade(r.box(sx0 + 0.08, y_l, sx1 - 0.08, y_l + 0.03), "#102118", 0.5)
                y_l += 0.11
    # Limestone lintel with keystone & sill
    r.fill(oc.LIME, r.box(x0 - 0.13, y1, x1 + 0.13, y1 + 0.19))
    r.fill("#e6dfd0", r.box(cx - 0.16, y1 - 0.02, cx + 0.16, y1 + 0.25))
    r.shade(r.box(x0 - 0.12, y1 - 0.05, x1 + 0.12, y1), "#2c1d15", 0.36)
    r.fill(WHITE, r.box(x0, y0, x1, y1))
    blind = float(dice.choice((0.0, 0.0, 0.22, 0.42, 0.60)))
    lit = bool(dice.random() < 0.62)
    warm = float(dice.choice((0.45, 0.72, 0.88))) if lit else 0.0
    op.pane(r, x0 + 0.08, y0 + 0.08, x1 - 0.08, y1 - 0.08, blind=blind, seed_x=seed, warm=warm, lights=lit)
    # Crisp white Georgian 6-over-6 muntin bars
    ym = (y0 + y1) / 2
    r.fill(WHITE, r.box(x0, ym - 0.035, x1, ym + 0.035))
    for k in (1, 2):
        mx = x0 + k * w / 3
        r.fill(WHITE, r.box(mx - 0.02, y0 + 0.06, mx + 0.02, y1 - 0.06))
    for ky in (0.25, 0.75):
        my = y0 + ky * (y1 - y0)
        r.fill(WHITE, r.box(x0 + 0.06, my - 0.018, x1 - 0.06, my + 0.018))
    r.fill("#e4ddd0", r.box(x0 - 0.14, y0 - 0.14, x1 + 0.14, y0))
    r.shade(r.box(x0 - 0.12, y0 - 0.28, x1 + 0.12, y0 - 0.14), "#322218", 0.42)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 5)

    def wall_base(name, wide, high):
        r = ot.block(s, name, wide, high, 22)
        mansion_bricks(r)
        cv.band(r, F2_Y - FL - 0.12, F2_Y - FL + 0.10, oc.LIME)
        r.fill(WHITE, r.box(0, high - 0.34, wide, high))
        for k in range(int(wide / 0.42)):
            r.shade(r.box(0.42 * k + 0.22, high - 0.28, 0.42 * k + 0.36, high - 0.12), "#6e6658", 0.45)
        r.shade(r.box(0, high - 0.56, wide, high - 0.34), "#2c1c14", 0.38)
        return r

    # Main mansion South front wall (36.0 m wide, y = FL..EAVE_Y -> mh = 8.26 m)
    r = p["front"] = wall_base("front wall", 36.0, EAVE_Y - FL)
    for wx in (-14.2, -9.2, -4.6, 4.6, 9.2, 14.2):
        shuttered_window(r, dice, 18.0 + wx, 1.45 - FL, 3.70 - FL, seed=wx + 11)
        shuttered_window(r, dice, 18.0 + wx, 5.45 - FL, 7.65 - FL, seed=wx + 37)
    shuttered_window(r, dice, 18.0, 5.45 - FL, 7.65 - FL, w=2.00, shutters=True, seed=71)
    # Georgian white pilaster door surround, semi-elliptical fanlight & brass carriage lamps
    r.fill(WHITE, r.box(18.0 - 1.52, 0.0, 18.0 + 1.52, 3.55))
    r.raised(18.0 - 1.44, 0.0, 18.0 + 1.44, 3.46, 0.06)
    r.fill("#1d140f", r.box(18.0 - 1.10, 0.0, 18.0 + 1.10, 2.55))
    op.pane(r, 18.0 - 1.06, 2.68, 18.0 + 1.06, 3.30, seed_x=3.1, warm=0.82, lights=True)
    for k in (-0.54, 0.0, 0.54):
        r.fill(WHITE, r.box(18.0 + k - 0.025, 2.66, 18.0 + k + 0.025, 3.32))
    for side in (-1, 1):
        lx = 18.0 + side * 1.92
        r.fill("#2b241c", r.box(lx - 0.14, 1.80, lx + 0.14, 2.38))
        r.fill("#fff0be", r.box(lx - 0.09, 1.88, lx + 0.09, 2.28))
        op.glows(r, lx - 0.09, 1.88, lx + 0.09, 2.28)
    r.shade(r.box(5.8, 7.10, 30.2, 8.26), "#231912", 0.36)                        # portico roof shadow
    for u in (0.36, 35.64):
        oc.quoin_column(r, u, 0.06, 7.80, (0.36, 0.24))
    cv.weather(r, 6, 0.32)

    # Main mansion West & East 37.0 m side walls (asymmetric window blinds & lighting)
    for tag, seed_off in (("side w", 105), ("side e", 163)):
        r = p[tag] = wall_base(tag, 37.0, EAVE_Y - FL)
        for wz in (-9.5, -3.5, 2.5, 8.5, 14.5, 19.0):
            u = (wz - WING_Z) if tag == "side w" else (FRONT_Z - wz)
            shuttered_window(r, dice, u, 1.45 - FL, 3.70 - FL, seed=seed_off + wz)
            shuttered_window(r, dice, u, 5.45 - FL, 7.65 - FL, seed=seed_off + 25 + wz)
        for u in (0.36, 36.64):
            oc.quoin_column(r, u, 0.06, 7.80, (0.36, 0.24))
        cv.weather(r, 7, 0.36)

    # Mansion North shoulders (3.5 m wide)
    r = p["shoulder"] = wall_base("north shoulder", 3.5, EAVE_Y - FL)
    oc.quoin_column(r, 0.36, 0.06, 7.80, (0.36, 0.24))
    cv.weather(r, 2, 0.36)

    # Rear two-storey garden wing North Quad facade (29.0 m wide x 7.66 m tall)
    r = p["wing n"] = wall_base("rear quad wall", 29.0, W_EAVE - FL)
    for wx in (-10.5, -5.8, 5.8, 10.5):
        shuttered_window(r, dice, 14.5 - wx, 1.45 - FL, 3.60 - FL, seed=210 + wx)
        shuttered_window(r, dice, 14.5 - wx, 5.25 - FL, 7.25 - FL, seed=240 + wx)
    shuttered_window(r, dice, 14.5, 5.25 - FL, 7.25 - FL, seed=275)
    r.fill(WHITE, r.box(14.5 - 1.32, 0.0, 14.5 + 1.32, 2.82))
    r.fill("#1d140f", r.box(14.5 - 1.00, 0.0, 14.5 + 1.00, 2.45))
    for side in (-1, 1):
        lx = 14.5 + side * 1.66
        r.fill("#2b241c", r.box(lx - 0.13, 1.72, lx + 0.13, 2.24))
        r.fill("#fff0be", r.box(lx - 0.08, 1.79, lx + 0.08, 2.16))
        op.glows(r, lx - 0.08, 1.79, lx + 0.08, 2.16)
    for u in (0.35, 28.65):
        oc.quoin_column(r, u, 0.06, 7.20, (0.34, 0.24))
    cv.weather(r, 6, 0.36)

    # Rear garden wing West & East 11.5 m walls
    for tag, seed_off in (("wing w", 310), ("wing e", 340)):
        r = p[tag] = wall_base(tag, 11.5, W_EAVE - FL)
        for wz in (-22.0, -17.5):
            u = (wz - WING_N) if tag == "wing w" else (WING_Z - wz)
            shuttered_window(r, dice, u, 1.45 - FL, 3.60 - FL, seed=seed_off + wz)
            shuttered_window(r, dice, u, 5.25 - FL, 7.25 - FL, seed=seed_off + 15 + wz)
        cv.weather(r, 3, 0.36)

    # Limestone plinth, stairs, white columns, porch balustrade, pediment, slate & chimneys
    p["plinth"] = oc.stone_plinth(s, FL)
    p["tread"], p["riser"] = oc.stair(s)
    p["lime"] = oc.coping(s, oc.LIME)

    r = p["white"] = ot.strip(s, "white trim", 6.0, 0.72, 36)
    r.fill(WHITE)
    r.mottle(0.8, 0.4, 0.06)
    r.shade(r.box(0, 0, 6.0, 0.09), "#6a6458", 0.42)
    r.light(r.box(0, 0.62, 6.0, 0.72), alpha=0.35)

    r = p["column"] = ot.block(s, "white column", 0.84, 7.8, 28)
    r.fill(WHITE)
    r.mottle(0.4, 1.5, 0.08)
    for k in range(1, 5):
        u = 0.84 * k / 5
        r.shade(r.box(u - 0.03, 0.5, u + 0.03, 7.3), "#8b8578", 0.38)
        r.light(r.box(u + 0.03, 0.5, u + 0.07, 7.3), alpha=0.25)
    r.shade(1 - op.ramp(r.Y, 0.1, 1.6), "#6a604e", 0.24)

    r = p["rail"] = ot.strip(s, "porch rail", 2.4, 0.92, 44)
    r.fill("#3a342c")                                                             # dark shadow gaps between balusters
    r.fill(WHITE, r.box(0, 0, 2.4, 0.14) + r.box(0, 0.78, 2.4, 0.92))
    for k in range(12):
        bx = 0.05 + 0.20 * k
        r.fill(WHITE, r.box(bx, 0.14, bx + 0.11, 0.78))

    r = p["pediment"] = ot.block(s, "porch pediment", 24.0, 2.40, 26)
    r.fill(WHITE)
    r.mottle(1.2, 0.8, 0.07)
    r.fill("#dcd5c3", r.oval(12.0, 0.95, 0.72, 0.72))                             # carved Georgian limestone roundel
    r.fill("#38424a", r.oval(12.0, 0.95, 0.52, 0.52))
    r.fill(WHITE, r.box(11.96, 0.43, 12.04, 1.47) + r.box(11.48, 0.91, 12.52, 0.99))
    r.shade(r.line(0, 0, 12.0, 2.32, 0.18) + r.line(12.0, 2.32, 24.0, 0, 0.18), "#5a5448", 0.35)

    r = p["tablet"] = ot.block(s, "blank frieze tablet", 5.40, 0.65, 48)
    r.fill(WHITE)
    r.fill("#f6f2e7", r.box(0.24, 0.09, 5.16, 0.56))
    r.raised(0.24, 0.09, 5.16, 0.56, 0.05, sunk=True)
    for u in (0.12, 5.28):
        r.fill("#b2aa98", r.oval(u, 0.325, 0.07, 0.07))

    r = p["soffit"] = ot.block(s, "porch ceiling", 12.0, 4.5, 18)
    r.fill("#ded9cc")
    r.mottle(1.2, 1.0, 0.07)
    for k in range(3):
        r.raised(0.5 + 3.8 * k, 0.45, 3.9 + 3.8 * k, 4.05, 0.08, sunk=True)
    r.fill("#fff1c6", r.box(4.2, 2.0, 7.8, 2.5))
    op.glows(r, 4.2, 2.0, 7.8, 2.5)

    p["slate"] = oc.slate_roof(s, w=37.0, h=11.0, px=16)
    p["roof"] = oc.flat_roof(s, "#43474c")
    p["chimney"] = r = ot.block(s, "chimney", 2.20, 4.80, 32)
    mansion_bricks(r)
    r.fill(oc.LIME, r.box(0, 4.20, 2.20, 4.38))
    r.shade(op.ramp(r.Y, 3.9, 4.8), "#221a16", 0.38)
    cv.weather(r, 2, 0.25)

    p["door"] = r = ot.block(s, "mahogany door", 1.00, 2.48, 48)
    cv.door(r, 0.04, 0.0, 0.96, 2.44, MAHOGANY, glass=False, pair=False, brass=oc.BRASS)
    p["under"] = oc.small(s, "shaded trim", "#cfc9ba")

    # ---- inside: Reception Hall & Administrative Corridor
    r = p["hall wall"] = oc.wall_strip(s, "reception wall", 12.0, CEIL - FL, 28)
    cv.room(r, "#f0eadc", MAHOGANY, 1.22, "#3c2113")
    cv.door(r, 1.40, 0.0, 3.10, 2.38, MAHOGANY, glass=False, pair=True, brass=oc.BRASS)
    # Framed heritage portraits & county landscape (abstracted silhouettes, no real person)
    for u, bg, coat in ((5.4, "#3b443c", "#232a36"), (9.4, "#4b392e", "#5e2c28")):
        r.fill(oc.BRASS, r.box(u - 0.82, 1.62, u + 0.82, 2.98))
        r.fill(bg, r.box(u - 0.70, 1.74, u + 0.70, 2.86))
        r.fill(coat, r.oval(u, 1.92, 0.42, 0.36) * r.box(u - 0.70, 1.74, u + 0.70, 2.28))
        r.fill("#dec2a4", r.oval(u, 2.42, 0.17, 0.21))
    for lx in (3.95, 7.40, 11.15):
        r.fill(oc.BRASS, r.box(lx - 0.10, 2.15, lx + 0.10, 2.55))
        r.fill("#fff0be", r.box(lx - 0.07, 2.22, lx + 0.07, 2.48))
        op.glows(r, lx - 0.07, 2.22, lx + 0.07, 2.48)

    r = p["hall s"] = ot.block(s, "reception south inside", 14.18, CEIL - FL, 26)
    cv.room(r, "#f0eadc", MAHOGANY, 1.22, "#3c2113")
    for wx in (7.09 - 4.60, 7.09 + 4.60):
        ot.glazing(r, wx - 0.85, 1.45 - FL, wx + 0.85, 3.70 - FL, panes=2, frame=WHITE, day=True)
    ot.glazing(r, 7.09 - 1.06, 2.68, 7.09 + 1.06, 3.30, panes=3, frame=WHITE, day=True)

    r = p["corr wall"] = oc.wall_strip(s, "corridor wall", 10.0, CEIL - FL, 28)
    cv.room(r, "#f0eadc", MAHOGANY, 1.15, "#3c2113")
    for dx in (2.2, 7.2):
        cv.door(r, dx - 0.48, 0.0, dx + 0.48, 2.28, MAHOGANY, glass=True, pair=False, brass=oc.BRASS)
    oc.bookshelf(r, 3.6, 1.28, 5.8, 2.85, seed=14)

    r = p["oak floor"] = ot.strip(s, "oak floorboards", 6.0, 6.0, 28)
    r.fill("#926842")
    r.mottle(0.18, 1.6, 0.14)
    for k in range(24):
        r.shade(r.box(0.25 * k, 0, 0.25 * k + 0.018, 6.0), "#4a2e18", 0.42)

    r = p["rug"] = ot.block(s, "oriental rug", 8.20, 11.50, 20)
    r.fill("#7a2d2d")
    r.mottle(1.2, 1.2, 0.09)
    for off, col in ((0.25, "#d8c28e"), (0.55, "#263a4a"), (0.82, "#c89e54")):
        r.fill(col, r.box(off, off, 8.20 - off, off + 0.16) + r.box(off, 11.50 - off - 0.16, 8.20 - off, 11.50 - off) +
               r.box(off, off, off + 0.16, 11.50 - off) + r.box(8.20 - off - 0.16, off, 8.20 - off, 11.50 - off))
    r.fill("#263a4a", r.oval(4.10, 5.75, 1.55, 2.30))
    r.fill("#d8c28e", r.oval(4.10, 5.75, 0.95, 1.45))
    r.fill("#7a2d2d", r.oval(4.10, 5.75, 0.55, 0.85))

    r = p["ceiling"] = ot.strip(s, "coffered ceiling", 7.0, 7.0, 20)
    r.fill("#f3efe4")
    r.mottle(1.2, 1.2, 0.05)
    r.raised(0.35, 0.35, 6.65, 6.65, 0.12, sunk=True)
    r.fill("#fff1c8", r.box(2.7, 2.7, 4.3, 4.3))
    op.glows(r, 2.7, 2.7, 4.3, 4.3)

    p["mahogany"] = oc.oak(s, "mahogany", MAHOGANY)
    r = p["desk"] = ot.block(s, "reception desk", 3.80, 1.08, 44)
    r.fill(MAHOGANY)
    r.mottle(0.12, 0.7, 0.15)
    for k in range(4):
        r.raised(0.14 + 0.90 * k, 0.14, 0.92 + 0.90 * k, 0.92, 0.045, sunk=True)
    r = p["desk top"] = ot.block(s, "desk top", 3.96, 1.18, 42)
    r.fill("#d8d1c0")
    r.mottle(0.6, 0.4, 0.09)
    r.fill("#234434", r.box(1.10, 0.22, 2.30, 0.86))                             # leather blotter & open visitor book
    r.fill("#f4efe2", r.box(2.50, 0.28, 3.24, 0.78))
    r.fill(oc.BRASS, r.oval(0.68, 0.56, 0.14, 0.14))                              # brass desk lamp crown

    p["chair"] = oc.small(s, "green armchair", "#325241", 0.1)
    r = p["table top"] = ot.block(s, "side table top", 0.85, 1.40, 48)
    r.fill(MAHOGANY)
    r.mottle(0.4, 0.1, 0.14)
    r.fill("#dfd8c6", r.box(0.18, 0.28, 0.58, 0.66))                              # campus bulletins on the side table
    r.fill("#7a2d2d", r.box(0.24, 0.78, 0.62, 1.12))
    return p


def hip_roof(t, p, x0, x1, z0, z1, y0, tx0, tx1, tz0, tz1, y1, far):
    for pts, wide, top in (
        ([(x0, y0, z1), (x1, y0, z1), (tx1, y1, tz1), (tx0, y1, tz1)], x1 - x0, tx1 - tx0),
        ([(x1, y0, z0), (x0, y0, z0), (tx0, y1, tz0), (tx1, y1, tz0)], x1 - x0, tx1 - tx0),
        ([(x1, y0, z1), (x1, y0, z0), (tx1, y1, tz0), (tx1, y1, tz1)], z1 - z0, tz1 - tz0),
        ([(x0, y0, z0), (x0, y0, z1), (tx0, y1, tz1), (tx0, y1, tz0)], z1 - z0, tz1 - tz0),
    ):
        a = (wide - top) / 2
        sh.shape(t, p["slate"], pts, [(0, 0), (wide, 0), (wide - a, 10.5), (a, 10.5)])
    if tx1 - tx0 > 0.1 and tz1 - tz0 > 0.1:
        t.flat_up(tx0, tx1, tz0, tz1, y1, p["roof"])


def outside(t, p, far):
    if far:
        # South Porch & North Quad projecting plinths
        t.box((0.0, FL / 2, (FRONT_Z + S) / 2), (24.0, FL, S - FRONT_Z), p["plinth"], sides="SEWU", per={"U": p["tread"]})
        t.face("north", WING_W, WING_E, 0.0, FL, N, p["plinth"])
        t.flat_up(WING_W, WING_E, N, WING_N, FL, p["tread"])
    else:
        # Plinths & recessed 3-step South Porch and North Quad flights
        for way, at, a, b in (("south", FRONT_Z, W, -12.0), ("south", FRONT_Z, 12.0, E),
                              ("west", W, WING_Z, FRONT_Z), ("east", E, WING_Z, FRONT_Z),
                              ("north", WING_Z, W, WING_W), ("north", WING_Z, WING_E, E),
                              ("west", WING_W, N, WING_Z), ("east", WING_E, N, WING_Z)):
            t.face(way, a, b, 0.0, FL, at, p["plinth"])
        t.face("west", FRONT_Z, S, 0.0, FL, -12.0, p["plinth"])
        t.face("east", FRONT_Z, S, 0.0, FL, 12.0, p["plinth"])
        for a, b in ((-12.0, -4.5), (4.5, 12.0)):
            t.face("south", a, b, 0.0, FL, S, p["plinth"])
            t.flat_up(a, b, 25.5, S, FL, p["tread"])
        t.flat_up(-12.0, 12.0, FRONT_Z, 25.5, FL, p["tread"])
        oc.flight(t, p["tread"], p["riser"], "south", 0.0, 9.0, S, [(0.0, 0.18), (0.70, 0.36), (1.40, FL), (2.00, FL)])
        t.face("east", 25.5, S, 0.0, FL, -4.5, p["plinth"])
        t.face("west", 25.5, S, 0.0, FL, 4.5, p["plinth"])

        for a, b in ((WING_W, -4.5), (4.5, WING_E)):
            t.face("north", a, b, 0.0, FL, N, p["plinth"])
            t.flat_up(a, b, N, WING_N, FL, p["tread"])
        oc.flight(t, p["tread"], p["riser"], "north", 0.0, 9.0, N, [(0.0, 0.18), (0.70, 0.36), (1.40, FL), (2.00, FL)])
        t.face("east", N, WING_N, 0.0, FL, -4.5, p["plinth"])
        t.face("west", N, WING_N, 0.0, FL, 4.5, p["plinth"])

    # Main Mansion 2-Storey Brick Shell
    y_lo = 0.0 if far else FL
    s_hole = () if far else [(0.0, 2.20, FL, FL + 2.55)]
    t.wall("south", FRONT_Z, W, E, y_lo, EAVE_Y, p["front"], s_hole, Y0=y_lo)
    t.face("west", WING_Z, FRONT_Z, y_lo, EAVE_Y, W, p["side w"], whole=True)
    t.face("east", WING_Z, FRONT_Z, y_lo, EAVE_Y, E, p["side e"], whole=True)
    t.face("north", W, WING_W, y_lo, EAVE_Y, WING_Z, p["shoulder"], whole=True)
    t.face("north", WING_E, E, y_lo, EAVE_Y, WING_Z, p["shoulder"], whole=True)
    t.face("north", WING_W, WING_E, W_EAVE, EAVE_Y, WING_Z, p["white"], ground=False)

    # Rear Two-Storey Garden Office Wing
    n_hole = () if far else [(0.0, 2.00, FL, FL + 2.45)]
    t.wall("north", WING_N, WING_W, WING_E, y_lo, W_EAVE, p["wing n"], n_hole, Y0=y_lo)
    t.face("west", WING_N, WING_Z, y_lo, W_EAVE, WING_W, p["wing w"], whole=True)
    t.face("east", WING_N, WING_Z, y_lo, W_EAVE, WING_E, p["wing e"], whole=True)

    # Six-Column White Front Portico Porch, Balustrades, Entablature, Blank Frieze Tablet & Pediment
    for px in (-11.2, -7.2, -3.6, 3.6, 7.2, 11.2):
        y0 = FL if abs(px) > 4.5 else 0.18
        if far:
            t.box((px, (y0 + 8.35) / 2, S - 0.50), (0.54, 8.35 - y0, 0.54), p["column"], sides="SEW")
        else:
            cv.column(t, p["column"], p["lime"], px, S - 0.50, y0, 8.35, rad=0.27, sides=8)
    if not far:
        for a, b in ((-11.2, -4.5), (4.5, 11.2)):
            t.face("south", a, b, FL, FL + 0.92, S - 0.46, p["rail"], ground=False)
            t.face("north", a, b, FL, FL + 0.92, S - 0.54, p["rail"], ground=False)
            t.flat_up(a, b, S - 0.56, S - 0.44, FL + 0.92, p["white"], whole=True)
        for sx in (-11.2, 11.2):
            t.face("west" if sx < 0 else "east", FRONT_Z, S - 0.50, FL, FL + 0.92, sx + (0.04 if sx > 0 else -0.04), p["rail"], ground=False)
            t.face("east" if sx < 0 else "west", FRONT_Z, S - 0.50, FL, FL + 0.92, sx - (0.04 if sx > 0 else -0.04), p["rail"], ground=False)
            t.flat_up(sx - 0.06, sx + 0.06, FRONT_Z, S - 0.50, FL + 0.92, p["white"], whole=True)

    t.box((0.0, EAVE_Y - 0.10, (FRONT_Z + S) / 2.0), (24.40, 0.72, S - FRONT_Z + 0.20), p["white"],
          sides="SEW" if far else "SEWD", per={"D": p["soffit"]})
    if not far:
        t.face("south", -2.70, 2.70, EAVE_Y - 0.38, EAVE_Y + 0.27, S + 0.15, p["tablet"], whole=True, ground=False)
    sh.shape(t, p["pediment"], [(-12.0, 9.06, S), (12.0, 9.06, S), (0.0, 11.46, S)], [(0, 0), (24.0, 0), (12.0, 2.40)])
    sh.shape(t, p["slate"], [(-12.1, 9.06, FRONT_Z), (-12.1, 9.06, S + 0.08), (0.0, 11.46, S + 0.08), (0.0, 11.46, FRONT_Z)],
             [(0, 0), (4.6, 0), (4.6, 12.3), (0, 12.3)])
    sh.shape(t, p["slate"], [(12.1, 9.06, S + 0.08), (12.1, 9.06, FRONT_Z), (0.0, 11.46, FRONT_Z), (0.0, 11.46, S + 0.08)],
             [(0, 0), (4.6, 0), (4.6, 12.3), (0, 12.3)])

    # Cornices, Hipped Dark-Slate Roofs & Twin Tall Georgian Chimneys
    if far:
        hip_roof(t, p, W - 0.20, E + 0.20, WING_Z - 0.20, FRONT_Z + 0.20, EAVE_Y, -9.50, 9.50, -5.50, 14.50, RIDGE_Y, far)
        hip_roof(t, p, WING_W - 0.16, WING_E + 0.16, WING_N - 0.16, WING_Z, W_EAVE, -10.50, 10.50, -21.50, WING_Z, 9.65, far)
    else:
        oc.ring(t, p["white"], W, E, WING_Z, FRONT_Z, EAVE_Y, EAVE_Y + 0.28, 0.28, under=p["under"], top=False)
        oc.ring(t, p["white"], WING_W, WING_E, WING_N, WING_Z, W_EAVE, W_EAVE + 0.24, 0.24, under=p["under"], top=False)
        hip_roof(t, p, W - 0.28, E + 0.28, WING_Z - 0.28, FRONT_Z + 0.28, EAVE_Y + 0.28, -9.50, 9.50, -5.50, 14.50, RIDGE_Y, far)
        hip_roof(t, p, WING_W - 0.24, WING_E + 0.24, WING_N - 0.24, WING_Z, W_EAVE + 0.24, -10.50, 10.50, -21.50, WING_Z, 9.65, far)
    for sx in (-1, 1):
        if far:
            t.box((sx * 11.20, 13.69, 4.50), (1.84, 4.98, 2.24), p["chimney"], sides="SNEW")
        else:
            t.box((sx * 11.20, 13.60, 4.50), (1.80, 4.80, 2.20), p["chimney"], sides="SNEW")
            t.box((sx * 11.20, 16.08, 4.50), (2.04, 0.20, 2.44), p["lime"], sides="SNEWU")

    if far:
        return
    cv.reveals(t, p["white"], "x", FRONT_Z - T, FRONT_Z, 0.0, 2.20, FL, 2.55)
    cv.reveals(t, p["white"], "x", WING_N, WING_N + T, 0.0, 2.00, FL, 2.45)


def inside(t, p):
    s_in, n_in = FRONT_Z - T, WING_N + T
    # Polished residential oak floorboards, crimson oriental rug & coffered ceilings
    t.flat_up(-7.09, 7.09, 4.11, s_in, FL + 0.015, p["oak floor"])
    t.flat_up(-2.69, 2.69, n_in, 4.11, FL + 0.015, p["oak floor"])
    t.flat_up(-4.10, 4.10, 8.75, 20.25, FL + 0.024, p["rug"], whole=True)

    t.flat_up(-7.09, 7.09, 4.11, s_in, CEIL, p["ceiling"], down=True)
    t.flat_up(-2.69, 2.69, n_in, 4.11, CEIL, p["ceiling"], down=True)

    # Reception Hall walls
    t.wall("north", s_in, -7.09, 7.09, FL, CEIL, p["hall s"], [(0.0, 2.20, FL, FL + 2.55)], Y0=FL)
    t.wall("east", -7.09, 4.11, s_in, FL, CEIL, p["hall wall"], Y0=FL)
    t.wall("west", 7.09, 4.11, s_in, FL, CEIL, p["hall wall"], Y0=FL)
    t.wall("south", 4.11, -7.09, -2.69, FL, CEIL, p["hall wall"], Y0=FL)
    t.wall("south", 4.11, 2.69, 7.09, FL, CEIL, p["hall wall"], Y0=FL)

    # Straight Rear Quad Administrative Corridor walls
    t.wall("east", -2.69, n_in, 4.11, FL, CEIL, p["corr wall"], Y0=FL)
    t.wall("west", 2.69, n_in, 4.11, FL, CEIL, p["corr wall"], Y0=FL)
    t.wall("south", n_in, -2.69, 2.69, FL, CEIL, p["corr wall"], [(0.0, 2.00, FL, FL + 2.45)], Y0=FL)

    # Swung-in mahogany reception & quad door leaves
    for ds in (-1, 1):
        t.box((ds * 1.04, FL + 1.25, FRONT_Z - T - 0.50), (0.07, 2.48, 0.96), p["door"], sides="EW")
        t.box((ds * 0.94, FL + 1.20, WING_N + T + 0.46), (0.07, 2.38, 0.88), p["door"], sides="EW")

    # Mahogany Reception Desk (x = +3.80, z = +16.20)
    t.box((3.80, FL + 0.54, 16.20), (3.80, 1.08, 1.05), p["desk"], sides="SNEW",
          per={"E": p["mahogany"], "W": p["mahogany"]})
    t.box((3.80, FL + 1.11, 16.20), (3.96, 0.06, 1.18), p["lime"], sides="SNEWU", per={"U": p["desk top"]})

    # Visitor Waiting Armchairs & Mahogany Side Table (x = -4.60, z = 12.60 / 14.50 / 16.40)
    for cz in (16.40, 12.60):
        t.box((-4.60, FL + 0.22, cz), (0.95, 0.44, 0.95), p["chair"], sides="SNEWU")
        t.box((-4.98, FL + 0.62, cz), (0.20, 0.40, 0.95), p["chair"], sides="SNEWU")
        for az in (cz - 0.38, cz + 0.38):
            t.box((-4.52, FL + 0.52, az), (0.76, 0.16, 0.18), p["chair"], sides="SNEWU")
    t.box((-4.60, FL + 0.26, 14.50), (0.85, 0.52, 1.40), p["mahogany"], sides="SNEWU", per={"U": p["table top"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_president_house", {"": {"seed": 57}}, paint, model,
         "Oxgate University's President's House and Administrative Offices, painted: Georgian-Revival heritage brick "
         "with hunter-green shutters, deep six-column white front portico with blank frieze tablet, steep hipped slate "
         "roofs and twin brick chimneys, rear garden wing facing the quad, and walkable reception hall and corridor.")
