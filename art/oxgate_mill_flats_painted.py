"""Oxgate's textile mill turned lofts, painted: brick, the steel sash windows, pilasters and blinds are pictures.

Run with:  python3 art/build.py oxgate_mill_flats_painted
Today's shape and solid (art/oxgate_mill_flats.py). People live here: blinds at every height, a lamp on in one window,
a bicycle and a stroller in the hall, parcels under the mailboxes and a blank sign over the door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oc_game import wall_pieces
from oxgate_mill_flats import CORNICE_Y, DOCK_E, DOCK_S, DOCK_W, DOCK_Y, E, F2_Y, F3_Y, F4_Y, FLOOR_Y, N, ROOF_Y, S, T, TW_E, TW_S, TW_TOP, TW_W, W

BRICK, PIER, DARK, LIME, IRON = "#7e3f31", "#6e3528", "#5e2d22", "#cfc8b8", "#2b3035"
BAY, BX0 = 4.6, -32.3
TCX = (TW_W + TW_E) / 2
FLOORS = (FLOOR_Y + 1.25, F2_Y + 0.85, F3_Y + 0.85, F4_Y + 0.85)
CEIL = F2_Y - 0.24
ENTRY = [(TCX, 2.4, FLOOR_Y, FLOOR_Y + 2.6)]
ARCH = [(TCX, 3.0, FLOOR_Y, FLOOR_Y + 2.8)]
REAR = [(25.2, 2.0, FLOOR_Y, FLOOR_Y + 2.4)]


def steel_sash(r, x, y0, w, h, shade=0.0, lit=True, day=False, lamp=False):
    r.fill(DARK, r.box(x - w / 2 - 0.09, y0 + h, x + w / 2 + 0.09, y0 + h + 0.2))
    for k in range(int(w / 0.14) + 1):
        a = x - w / 2 - 0.09 + 0.14 * k
        r.shade(r.box(a, y0 + h, a + 0.02, y0 + h + 0.2), "#1c0c08", 0.6)
    r.fill(LIME, r.box(x - w / 2 - 0.11, y0 - 0.14, x + w / 2 + 0.11, y0))
    r.shade(r.box(x - w / 2 - 0.11, y0 - 0.28, x + w / 2 + 0.11, y0 - 0.14), "#1c0c08", 0.45)
    op.pane(r, x - w / 2, y0, x + w / 2, y0 + h, seed_x=x + y0, lights=lit and not day)
    if day:
        r.light(r.box(x - w / 2, y0, x + w / 2, y0 + h), "#dceaf2", 0.55)
    if shade:
        r.fill("#d7cdb6", r.box(x - w / 2 + 0.05, y0 + h * (1 - shade), x + w / 2 - 0.05, y0 + h - 0.05))
        r.shade(r.box(x - w / 2 + 0.05, y0 + h * (1 - shade), x + w / 2 - 0.05, y0 + h * (1 - shade) + 0.07), "#6a5a40", 0.6)
    if lamp:
        r.light(r.oval(x + w * 0.2, y0 + h * 0.3, 0.4, 0.35, 0.5), "#ffc860", 0.5)
        op.glows(r, x, y0 + 0.2, x + w * 0.4, y0 + h * 0.5)
    for k in range(0, 4):
        a = x - w / 2 + k * w / 3
        r.fill(IRON, r.box(a - 0.035, y0, a + 0.035, y0 + h))
    for k in range(0, 4):
        b = y0 + k * h / 3
        r.fill(IRON, r.box(x - w / 2, b - 0.035, x + w / 2, b + 0.035))


def old_brick(r, runs):
    cv.brickwork(r, BRICK)
    r.mottle(3.0, 2.0, 0.13)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(4, r.mh)), float(r.rng.uniform(0.8, 3.5)), 0.22, "#2c1810", 0.3)


def paint(s, st):
    p = {}
    p["bays"] = r = ot.strip(s, "mill bays", BAY * 3, CORNICE_Y, 34)
    old_brick(r, 12)
    shades = ((0.0, 0.3, 0.5, 0.2), (0.3, 0.5, 0.2, 0.0), (0.5, 0.0, 0.3, 0.55))
    for i in range(3):
        x = BAY * i + BAY / 2
        for f, y in enumerate(FLOORS):
            steel_sash(r, x, y, 2.55, 2.2, shades[i][f], lamp=(i, f) == (1, 2))
    for i in range(4):
        for a, b in ((BAY * i - 0.29, BAY * i + 0.29),):
            r.fill(PIER, r.box(a, 0, b, CORNICE_Y - 0.5))
            r.shade(r.box(b, 0, b + 0.12, CORNICE_Y - 0.5), "#1c0c08", 0.5)
            r.light(r.box(a, 0, a + 0.05, CORNICE_Y - 0.5), "#e8b8a0", 0.25)
    r.shade(r.box(0, CORNICE_Y - 0.9, r.mw, CORNICE_Y) * op.ramp(r.Y, CORNICE_Y - 0.9, CORNICE_Y), "#1a0c08", 0.6)
    r.shade(1 - op.ramp(r.Y, 0, 1.6), "#4a3c2c", 0.4)
    p["end"] = r = ot.block(s, "end wall", S - N, CORNICE_Y, 28)
    old_brick(r, 8)
    for z in (-4.2, 1.0, 6.2):
        for f, y in enumerate(FLOORS):
            steel_sash(r, z - N, y, 2.4, 2.2, (0.25, 0.0, 0.35, 0.15)[(f + int(z)) % 4])
    for x in (0.0, r.mw - 0.6):
        r.fill(PIER, r.box(x, 0, x + 0.6, CORNICE_Y))
    r.shade(r.box(0, CORNICE_Y - 0.9, r.mw, CORNICE_Y) * op.ramp(r.Y, CORNICE_Y - 0.9, CORNICE_Y), "#1a0c08", 0.6)
    cv.grime(r, 6, 1.6, 0.4)
    p["door brick"] = r = ot.block(s, "rear door brick", 3.3, 4.0, 40)
    old_brick(r, 0)
    r.fill(LIME, r.box(0.45, 2.44, 2.85, 2.68))
    cv.grime(r, 2, 1.6, 0.4)
    p["freight"] = r = ot.block(s, "freight door", 3.1, 2.74, 50)
    r.fill(DARK)
    cv.brickwork(r, DARK)
    steel_sash(r, 1.55, 0.02, 2.8, 2.48, 0.25, lit=True)
    p["cornice"] = r = ot.strip(s, "corbels", 4.0, 0.64, 80)
    r.fill(DARK)
    for k, (y, h) in enumerate(((0.0, 0.2), (0.22, 0.2), (0.46, 0.18))):
        r.fill(LIME if k == 2 else DARK, r.box(0, y, 4, y + h))
        r.shade(r.box(0, y - 0.03, 4, y), "#10080a", 0.6)
    for k in range(20):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.08, 0.2), "#10080a", 0.45)
    p["tower"] = r = ot.block(s, "tower front", TW_E - TW_W, TW_TOP, 26)
    old_brick(r, 7)
    for y, h, w in ((5.2, 2.1, 2.6), (8.9, 2.1, 2.6), (12.6, 2.1, 2.6), (16.4, 2.4, 3.4)):
        steel_sash(r, 3.5, y, w, h, 0.2 if y < 10 else 0.0)
    r.fill("#1c1814", r.box(2.3, 0, 4.7, 2.65))
    r.fill(LIME, r.box(2.05, 2.62, 4.95, 2.92))
    for x in (0.0, 6.55):
        r.fill(PIER, r.box(x, 0, x + 0.45, TW_TOP))
    cv.grime(r, 3, 1.4, 0.4)
    p["tower side"] = r = ot.block(s, "tower side", TW_S - S, TW_TOP, 26)
    old_brick(r, 5)
    for y, h, w in ((5.2, 2.1, 1.8), (8.9, 2.1, 1.8), (12.6, 2.1, 1.8), (16.4, 2.4, 2.2)):
        steel_sash(r, 2.5, y, w, h)
    cv.grime(r, 3, 1.4, 0.4)
    p["slate"] = r = ot.strip(s, "slate", 8.0, 7.4, 34)
    op.shingles(r, "#363e47", row=0.3, tab=0.4)
    r.mottle(2.0, 2.0, 0.13, warm=False)
    p["roof"] = r = ot.block(s, "tar roof", E - W, S - N, 8)
    op.tar(r, 3.0)
    r.mottle(4.0, 4.0, 0.14)
    p["monitor"] = r = ot.strip(s, "monitor glazing", 8.0, 2.5, 60)
    cv.brickwork(r, DARK)
    r.fill(IRON, r.box(0, 0.66, 8, 2.24))
    for i in range(4):
        op.pane(r, 2 * i + 0.08, 0.74, 2 * i + 1.92, 2.16, seed_x=i * 2.1)
        r.fill(IRON, r.box(2 * i + 0.97, 0.7, 2 * i + 1.03, 2.2))
    p["iron"] = ot.flat(s, "iron", IRON, 0.14)
    p["lime"] = ot.flat(s, "dressed", LIME, 0.12)
    p["dark"] = ot.flat(s, "dark brick", DARK, 0.2)
    p["dock"] = r = ot.strip(s, "dock face", 5.6, DOCK_Y, 60)
    r.fill("#929088")
    r.mottle(1.4, 0.5, 0.12)
    r.mottle(0.2, 0.2, 0.08)
    r.fill("#6c4c32", r.box(0, DOCK_Y - 0.19, 5.6, DOCK_Y))
    r.fill("#1f2124", r.box(2.52, DOCK_Y - 0.35, 3.08, DOCK_Y + 0.0))
    for x in (2.62, 2.98):
        r.fill("#6a6e74", r.oval(x, DOCK_Y - 0.17, 0.035, 0.035))
    r.drip(2.8, DOCK_Y - 0.35, 0.7, 0.5, "#2a2420", 0.35)
    r.shade(1 - op.ramp(r.Y, 0, 0.45), "#4a3c28", 0.45)
    p["dock top"] = r = ot.strip(s, "dock top", 6.0, 3.4, 30)
    r.fill("#8c877c")
    r.mottle(1.2, 1.2, 0.13)
    for x in (2.0, 4.0):
        r.fill("#5e5a50", r.box(x, 0, x + 0.04, 3.4))
    p["canopy"] = r = ot.strip(s, "corrugated", 4.0, 3.9, 50)
    r.fill("#565e66")
    for k in range(16):
        r.shade(r.box(0.25 * k, 0, 0.25 * k + 0.09, 3.9), "#14181c", 0.45)
        r.light(r.box(0.25 * k + 0.13, 0, 0.25 * k + 0.18, 3.9), "#d8e0e8", 0.3)
    for _ in range(8):
        r.drip(float(r.rng.uniform(0, 4)), float(r.rng.uniform(1.5, 3.9)), float(r.rng.uniform(0.6, 2.2)), 0.25, "#8a4e28", 0.55)
    p["balcony"] = r = ot.block(s, "balcony deck", 3.1, 1.3, 50)
    r.fill("#3a4046")
    for k in range(20):
        r.shade(r.box(0.155 * k, 0, 0.155 * k + 0.05, 1.3), "#0c0e10", 0.6)
    r.fill("#8c5a3c", r.oval(0.55, 0.9, 0.2, 0.2))                                # a planter
    r.fill("#4c7a3c", r.oval(0.55, 0.92, 0.16, 0.16))
    p["stack"] = r = ot.strip(s, "stack brick", 8.0, 20.6, 18)
    cv.brickwork(r, BRICK)
    r.mottle(2.0, 2.5, 0.16)
    r.shade(op.ramp(r.Y, 14.0, 20.6), "#140c0a", 0.5)
    for y in (3.0, 9.0, 15.0):
        r.fill(IRON, r.box(0, y, 8, y + 0.16))
    r.fill(LIME, r.box(0, 19.5, 8, 20.1))
    r.fill("#1c1c1e", r.box(0, 20.1, 8, 20.6))
    p["plinth"] = r = ot.block(s, "stack plinth", 3.0, 4.65, 40)
    cv.brickwork(r, DARK)
    r.fill(LIME, r.box(0, 4.4, 3, 4.65))
    r.fill("#14100c", r.box(1.15, 0.2, 1.85, 1.3))
    cv.grime(r, 3)
    p["sign"] = r = ot.block(s, "sign board", 4.2, 0.65, 70)
    r.fill("#ece6d8")
    r.raised(0.07, 0.07, 4.13, 0.58, 0.04, sunk=True)
    r.mottle(1.0, 0.3, 0.08)
    r.drip(3.4, 0.6, 0.45, 0.12, "#6a5a48", 0.4)
    p["soffit"] = r = ot.block(s, "entry soffit", 4.8, 2.5, 30)
    r.fill("#3a4046")
    r.mottle(1.0, 1.0, 0.1)
    r.fill("#f5e3ba", r.box(1.2, 0.65, 3.6, 1.85))
    op.glows(r, 1.2, 0.65, 3.6, 1.85)
    p["walk"] = r = ot.block(s, "entry walk", 6.0, 6.0, 30)
    r.fill("#b5b0a5")
    r.mottle(1.2, 1.2, 0.1)
    for k in range(1, 4):
        r.fill("#7a766c", r.box(1.5 * k, 0, 1.5 * k + 0.04, 6))
        r.fill("#7a766c", r.box(0, 1.5 * k, 6, 1.5 * k + 0.04))
    r.fill("#5a3c30", r.box(2.3, 0.7, 3.7, 1.6))
    p["door"] = r = ot.block(s, "steel door", 0.96, 2.52, 60)
    r.fill("#2b3035")
    r.raised(0.08, 0.12, 0.88, 2.4, 0.05, sunk=True)
    r.fill("#5a7482", r.box(0.2, 1.2, 0.76, 2.2))
    r.fill("#2b3035", r.box(0.2, 1.68, 0.76, 1.72))
    r.fill("#c8ccd0", r.box(0.78, 0.9, 0.82, 1.25))

    p["floor"] = r = ot.strip(s, "loft floor", 9.2, S - N - 2 * T, 18)
    r.fill("#866240")
    r.mottle(1.6, 0.3, 0.16)
    for k in range(85):
        r.shade(r.box(0, 0.2 * k, 9.2, 0.2 * k + 0.03), "#2a1808", 0.45)
    r.shade(r.box(0, 7.4, 9.2, 9.8), "#3a2410", 0.14)
    p["ceiling"] = r = ot.strip(s, "loft ceiling", BAY, S - N - 2 * T, 18)
    r.fill("#76583a")
    r.mottle(1.0, 1.0, 0.1)
    for k in range(23):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.025, 17), "#1c1006", 0.5)
    r.fill("#4e3520", r.box(0, 0, 0.34, 17))
    for z in (4.0, 12.5):
        r.light(r.oval(2.3, z, 1.1, 1.1, 1.2), "#ffe9a8", 0.5)
        r.fill("#fff0c0", r.oval(2.3, z, 0.22, 0.22))
        op.glows(r, 2.08, z - 0.22, 2.52, z + 0.22)

    def hall(name, door):
        r = ot.strip(s, name, BAY, CEIL, 60)
        cv.brickwork(r, "#94503c")
        r.mottle(1.4, 1.2, 0.1)
        if door:                                                                  # the door of a flat
            r.fill("#3a2a1c", r.box(1.6, FLOOR_Y, 3.0, 2.56))
            r.fill("#4c6a70", r.box(1.7, FLOOR_Y, 2.9, 2.46))
            r.raised(1.86, 0.3, 2.74, 1.1, 0.05, sunk=True)
            r.raised(1.86, 1.35, 2.74, 2.3, 0.05, sunk=True)
            r.fill("#c9a03a", r.oval(2.74, 1.14, 0.05, 0.05))
            r.fill("#c9a03a", r.box(2.22, 1.9, 2.38, 2.02))
            for x in (0.55, 3.9):
                for dx, dy in ((-0.13, 0.62), (0.0, 0.8), (0.14, 0.66)):
                    r.fill("#3c6436", r.oval(x + dx, dy, 0.13, 0.2))
                r.fill("#8c5a3c", r.box(x - 0.18, FLOOR_Y, x + 0.18, 0.55))
        else:
            steel_sash(r, BAY / 2, FLOORS[0], 2.55, 2.2, 0.2, day=True)
        ot.under(r, 0.4, 0.8)
        return r

    p["in window"] = hall("hall window bay", False)
    p["in door"] = hall("hall door bay", True)
    p["in end"] = r = ot.block(s, "hall end", S - N - 2 * T, CEIL, 36)
    cv.brickwork(r, "#94503c")
    for z in (-4.2, 1.0, 6.2):
        steel_sash(r, z - N - T, FLOORS[0], 2.4, 2.2, 0.15, day=True)
    for x in (2.6, 7.8):                                                          # a bicycle leaning, and another
        for dx in (-0.5, 0.5):
            r.fill("#1c1c20", r.oval(x + dx, 0.42, 0.36, 0.36))
            r.fill("#94503c", r.oval(x + dx, 0.42, 0.28, 0.28))
        for a, b in (((-0.5, 0.42), (-0.15, 0.9)), ((-0.15, 0.9), (0.3, 0.85)), ((0.3, 0.85), (0.5, 0.42)), ((-0.15, 0.9), (0.0, 0.42)), ((0.0, 0.42), (-0.5, 0.42)), ((0.3, 0.85), (0.0, 0.42))):
            r.fill("#2e6f73", r.line(x + a[0], a[1], x + b[0], b[1], 0.05))
        r.fill("#1c1c20", r.box(x - 0.26, 0.92, x - 0.02, 0.99))
    r.fill("#8c3a30", r.oval(12.6, 0.8, 0.36, 0.3))                               # a stroller
    r.fill("#2b3035", r.line(12.9, 0.9, 13.25, 1.2, 0.05))
    for x in (12.35, 12.85):
        r.fill("#1c1c20", r.oval(x, 0.2, 0.15, 0.15))
    ot.under(r, 0.4, 0.8)
    p["lobby"] = r = ot.block(s, "lobby wall", 6.0, CEIL, 50)
    r.fill("#e8e3d8")
    r.mottle(1.2, 1.2, 0.08)
    r.fill("#6e3528", r.box(0, 0, 6, 1.2))
    cv.brickwork(r.cut(0, 0, 6, 1.2, name="lobby dado"), "#94503c")
    r.fill("#4c6a70", r.box(1.4, 1.6, 3.0, 2.7))                                  # a notice board
    for i, c in enumerate(("#f2ede0", "#e8d890", "#e8c4b0")):
        r.fill(c, r.box(1.55 + 0.46 * i, 1.8 + 0.1 * (i % 2), 1.9 + 0.46 * i, 2.45))
    ot.under(r, 0.4, 0.8)
    p["column"] = r = ot.block(s, "timber column", 0.36, F2_Y, 50)
    r.fill("#6c4c32")
    r.mottle(0.1, 1.0, 0.2)
    r.shade(r.box(0.17, 0, 0.19, F2_Y), "#1c1006", 0.7)
    for y in (0.1, F2_Y - 0.6):
        r.fill(IRON, r.box(0, y, 0.36, y + 0.12))
    p["mail"] = r = ot.block(s, "mailboxes", 3.2, 1.45, 60)
    r.fill("#969ea6")
    for i in range(10):
        for j in range(4):
            x, y = 0.06 + 0.31 * i, 0.06 + 0.34 * j
            r.raised(x, y, x + 0.28, y + 0.31, 0.03)
            r.fill(IRON, r.box(x + 0.07, y + 0.2, x + 0.21, y + 0.23))
            if (i * 3 + j) % 7 == 2:
                r.fill("#f2ede0", r.box(x + 0.05, y + 0.04, x + 0.23, y + 0.13))
    p["bench"] = r = ot.block(s, "parcel bench", 3.3, 0.7, 60)
    r.fill("#6c4c32")
    r.mottle(1.0, 0.1, 0.18)
    for x, w, c in ((0.3, 0.6, "#b08a5a"), (1.4, 0.4, "#c29a68"), (2.3, 0.7, "#a87e50")):
        r.fill(c, r.box(x, 0.08, x + w, 0.55))
        r.fill("#e8dcc0", r.box(x + w / 2 - 0.04, 0.08, x + w / 2 + 0.04, 0.55))
    return p


def cut_wall(t, way, at, a0, a1, y0, y1, r, holes, A0, A1, Y0=0.0, ground=True):
    """A wall with openings whose picture is laid from A0 (or A1), not from the wall's own end."""
    for q0, q1, h0, h1 in wall_pieces(a0, a1, y0, y1, holes):
        t.face(way, q0, q1, h0, h1, at, r, A0, A1, Y0, ground=ground)


def mill(t, p, far):
    A1 = BX0 + 15 * BAY
    for a, b in ((W, TW_W), (TW_E, E)):
        t.face("south", a, b, 0, CORNICE_Y, S, p["bays"], BX0, A1, 0)
    cut_wall(t, "north", N, W, E, 0, CORNICE_Y, p["bays"], [] if far else [(25.2, 3.3, 0, 4.0)], BX0, A1)
    for way, x in (("west", W), ("east", E)):
        t.face(way, N, S, 0, CORNICE_Y, x, p["end"], whole=True)
    deck = ROOF_Y + 0.14
    t.flat_up(W, E, N, S, deck, p["roof"], whole=True)
    if not far:
        cut_wall(t, "north", N, 23.55, 26.85, 0, 4.0, p["door brick"], REAR, 23.55, 26.85)
        # the corbelled cornice, a ring proud of the walls, and the back of the parapet
        x0, x1, z0, z1, y0, y1 = W - 0.3, E + 0.3, N - 0.3, S + 0.3, CORNICE_Y - 0.5, CORNICE_Y + 0.15
        for way, at, a, b in (("south", z1, x0, x1), ("north", z0, x0, x1), ("east", x1, z0, z1), ("west", x0, z0, z1)):
            t.face(way, a, b, y0, y1, at, p["cornice"], ground=False)
        for way, at, a, b in (("north", S - 0.3, W + 0.3, E - 0.3), ("south", N + 0.3, W + 0.3, E - 0.3), ("west", E - 0.3, N + 0.3, S - 0.3), ("east", W + 0.3, N + 0.3, S - 0.3)):
            t.face(way, a, b, deck, y1, at, p["cornice"], ground=False)
        for a, b, c, d in ((x0, x1, z0, N + 0.3), (x0, x1, S - 0.3, z1), (x0, W + 0.3, N + 0.3, S - 0.3), (E - 0.3, x1, N + 0.3, S - 0.3)):
            t.flat_up(a, b, c, d, y1, p["lime"], whole=True)
            t.flat_up(a if b - a < 1 else W - 0.3, b, c, d, y0, p["dark"], down=True, whole=True)
    # the roof monitor
    z0, z1 = -2.2, 4.2
    for way, at in (("south", z1), ("north", z0)):
        t.face(way, -28, 28, deck, ROOF_Y + 2.6, at, p["monitor"], -28, 28, ROOF_Y + 0.1, ground=False)
    for way, x in (("west", -28), ("east", 28)):
        t.face(way, z0, z1, deck, ROOF_Y + 2.6, x, p["monitor"], z0, z1, ROOF_Y + 0.1, ground=False)
    t.box((0, ROOF_Y + 2.72, 1.0), (56.7, 0.26, 7.3), p["iron"], sides="SNEWUD", per={"U": p["slate"]})
    if not far:
        t.box((0, ROOF_Y + 2.96, 1.0), (56.4, 0.22, 3.3), p["iron"], sides="SNEWU", per={"U": p["slate"]})


def tower(t, p, far):
    t.wall("south", TW_S, TW_W, TW_E, 0, TW_TOP, p["tower"], [] if far else ENTRY, Y0=0)
    for way, x in (("west", TW_W), ("east", TW_E)):
        t.face(way, S, TW_S, 0, TW_TOP, x, p["tower side"], whole=True)
    t.face("north", TW_W, TW_E, ROOF_Y, TW_TOP, S, p["tower"], TW_W, TW_E, 0, ground=False)
    hx, hz = 3.83, 2.83
    zc = (S + TW_S) / 2
    y = TW_TOP + 0.18
    if not far:
        t.box((TCX, TW_TOP, zc), (7.65, 0.36, 5.65), p["lime"], sides="SNEWD")
        t.box((TCX, TW_TOP + 2.55, zc), (0.36, 0.65, 0.36), p["iron"], sides="SNEWU")
    base = [(TCX - hx, y, zc + hz), (TCX + hx, y, zc + hz), (TCX + hx, y, zc - hz), (TCX - hx, y, zc - hz)]
    top = [(TCX - 0.5, TW_TOP + 2.45, zc + 0.35), (TCX + 0.5, TW_TOP + 2.45, zc + 0.35), (TCX + 0.5, TW_TOP + 2.45, zc - 0.35), (TCX - 0.5, TW_TOP + 2.45, zc - 0.35)]
    for i in range(4):
        j = (i + 1) % 4
        w = 2 * (hx if i % 2 == 0 else hz)
        sh.shape(t, p["slate"], [base[i], base[j], top[j], top[i]], [(0, 0), (w, 0), (w / 2 + 0.5, 4.0), (w / 2 - 0.5, 4.0)])
    sh.shape(t, p["slate"], top, [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])


def chimney(t, p, far):
    cx, cz = -36.2, -4.2
    t.box((cx, 2.2, cz), (3.0, 4.9, 3.0), p["plinth"], sides="SNEWU")
    n = 6 if far else 8
    rings = ((4.4, 1.48), (25.0, 0.9)) if far else ((4.4, 1.48), (12.0, 1.24), (20.0, 1.0), (24.0, 0.9), (24.3, 1.12), (25.0, 1.12))
    for (y0, r0), (y1, r1) in zip(rings, rings[1:]):
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            sh.shape(t, p["stack"], [(cx + r0 * cb, y0, cz + r0 * sb), (cx + r0 * ca, y0, cz + r0 * sa), (cx + r1 * ca, y1, cz + r1 * sa), (cx + r1 * cb, y1, cz + r1 * sb)],
                     [(8 * k / n, y0 - 4.4), (8 * (k + 1) / n, y0 - 4.4), (8 * (k + 1) / n, y1 - 4.4), (8 * k / n, y1 - 4.4)])
    if not far:
        sh.cap(t, p["iron"], cx, cz, 1.12, 25.0, 8)


def dock(t, p, far):
    a, b = DOCK_W, DOCK_E
    t.face("south", a, b, 0, DOCK_Y, DOCK_S, p["dock"])
    t.face("east", S, DOCK_S, 0, DOCK_Y, b, p["dock"])
    t.face("west", S, DOCK_S, 0, DOCK_Y, a, p["dock"])
    t.flat_up(a, b, S, DOCK_S, DOCK_Y, p["dock top"])
    # the corrugated canopy
    x0, x1, z1 = a - 0.2, b + 0.2, DOCK_S + 0.45
    uv = [(0, 0), (x1 - x0, 0), (x1 - x0, 3.9), (0, 3.9)]
    sh.shape(t, p["canopy"], [(x0, 4.56, z1), (x1, 4.56, z1), (x1, 4.96, S), (x0, 4.96, S)], uv)
    sh.shape(t, p["canopy"], [(x1, 4.42, z1), (x0, 4.42, z1), (x0, 4.82, S), (x1, 4.82, S)], uv, 0.62)
    t.face("south", x0, x1, 4.42, 4.56, z1, p["iron"], ground=False)
    if far:
        return
    for i, idx in enumerate((1, 3, 5)):
        x = -30.0 + BAY * idx
        t.face("south", x - 1.55, x + 1.55, DOCK_Y, DOCK_Y + 2.74, S + 0.04, p["freight"], whole=True, ground=False)
    for x in (-32.0, -25.5, -19.0, -12.5, -6.5):
        cv.thin(t, p["iron"], [(x, 6.14, S + 0.06), (x, 4.55, DOCK_S + 0.2), (x, 4.63, DOCK_S + 0.2), (x, 6.24, S + 0.06)], [(0, 0), (3.6, 0), (3.6, 0.08), (0, 0.08)])
    cv.rail(t, p["iron"], (a + 0.1, DOCK_Y, DOCK_S - 0.1), (b - 0.1, DOCK_Y, DOCK_S - 0.1), high=1.07, posts=10, thick=0.06)
    for x in (a + 0.1, b - 0.1):
        cv.rail(t, p["iron"], (x, DOCK_Y, S + 0.1), (x, DOCK_Y, DOCK_S - 0.1), high=1.07, posts=2, thick=0.06)


def front(t, p):
    for bx in (2.2, 11.4, 29.8):
        for by in (F2_Y, F3_Y, F4_Y):
            t.box((bx, by + 0.06, S + 0.65), (3.1, 0.14, 1.3), p["iron"], sides="SEWUD", per={"U": p["balcony"]})
            cv.rail(t, p["iron"], (bx - 1.5, by + 0.13, S + 1.26), (bx + 1.5, by + 0.13, S + 1.26), high=0.94, posts=3)
            for side in (-1.5, 1.5):
                cv.thin(t, p["iron"], [(bx + side, by + 1.02, S), (bx + side, by + 1.02, S + 1.26), (bx + side, by + 1.07, S + 1.26), (bx + side, by + 1.07, S)], [(0, 0), (1.3, 0), (1.3, 0.05), (0, 0.05)])
    # the entry: canopy on its rods, blank sign, doors folded in, the walk and its planters
    t.box((TCX, 3.16, TW_S + 1.25), (4.8, 0.16, 2.5), p["iron"], sides="SEWUD", per={"D": p["soffit"]})
    for x in (TCX - 2.0, TCX + 2.0):
        cv.thin(t, p["iron"], [(x, 4.26, TW_S + 0.04), (x, 3.22, TW_S + 2.2), (x, 3.29, TW_S + 2.2), (x, 4.34, TW_S + 0.04)], [(0, 0), (2.4, 0), (2.4, 0.07), (0, 0.07)])
    t.box((TCX, 3.6, TW_S + 2.48), (4.2, 0.65, 0.09), p["sign"], sides="SNEWU", per={k: p["iron"] for k in "NEWU"})
    t.flat_up(TCX - 3.0, TCX + 3.0, TW_S, 21.0, 0.035, p["walk"], whole=True)
    for x in (TCX - 2.75, TCX + 2.75):
        t.box((x, 0.3, 18.5), (0.55, 0.6, 4.6), p["dark"], sides="SNEW")
        t.box((x, 0.62, 18.5), (0.62, 0.08, 4.68), p["lime"], sides="SNEWU")
    t.flat_up(23.5, 26.9, N - 2.4, N, 0.035, p["walk"], whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    A1 = BX0 + 15 * BAY
    t.flat_up(a, b, c, d, FLOOR_Y + 0.005, p["floor"])
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True)
    # the street side: windows, and one flat's door every third bay; the tower arch
    for x0, x1, r in ((a, TW_W, "in window"), (TW_E, b, "in window")):
        t.face("north", x0, x1, FLOOR_Y, CEIL, d, p[r], BX0, A1, 0, ground=False)
    cut_wall(t, "north", d, TW_W, TW_E, FLOOR_Y, CEIL, p["lobby"], ARCH, TW_W, TW_W + 7.0, ground=False)
    # The first bay starts short of the west wall. Close the return with the hall's end boards.
    t.face("south", a, BX0, FLOOR_Y, CEIL, c, p["in end"], whole=True, ground=False)
    for i in range(15):
        x0, x1 = max(a, BX0 + i * BAY), min(b, BX0 + (i + 1) * BAY)
        if x1 - x0 < 0.2 or i == 12 or i == 13:
            continue
        t.face("south", x0, x1, FLOOR_Y, CEIL, c, p["in door" if i % 3 == 1 else "in window"], BX0, A1, 0, ground=False)
    cut_wall(t, "south", c, BX0 + 12 * BAY, BX0 + 14 * BAY, FLOOR_Y, CEIL, p["in window"], REAR, BX0, A1, ground=False)
    t.face("south", BX0 + 14 * BAY, b, FLOOR_Y, CEIL, c, p["in window"], BX0, A1, 0, ground=False)
    for way, x in (("east", a), ("west", b)):
        t.face(way, c, d, FLOOR_Y, CEIL, x, p["in end"], whole=True, ground=False)
    # the tower lobby
    la, lb, ld = TW_W + T, TW_E - T, TW_S - T
    t.flat_up(la, lb, S - T, ld, FLOOR_Y + 0.005, p["walk"], whole=True)
    t.flat_up(la, lb, S, ld, CEIL, p["ceiling"], down=True, whole=True)
    cut_wall(t, "south", S, la, lb, FLOOR_Y, CEIL, p["lobby"], ARCH, la, lb, ground=False)
    cut_wall(t, "north", ld, la, lb, FLOOR_Y, CEIL, p["lobby"], ENTRY, la, lb, ground=False)
    for way, x in (("east", la), ("west", lb)):
        t.face(way, S, ld, FLOOR_Y, CEIL, x, p["lobby"], whole=True, ground=False)
    for side in (-1, 1):
        t.box((TCX + side * 1.15, FLOOR_Y + 1.28, ld - 0.5), (0.07, 2.52, 0.96), p["door"], sides="EWSNU")
    t.box((24.26, FLOOR_Y + 1.18, c + 0.48), (0.07, 2.36, 0.92), p["door"], sides="EWSNU")
    for x in (-24.0, -12.0, 0.0, 12.0, 18.0, 28.0):
        cv.post(t, x, 1.0, FLOOR_Y, CEIL, 0.36, p["column"])
    t.box((16.5, 1.4, 8.6), (3.2, 0.72, 0.48), p["mail"], sides="SNEWU")
    t.box((16.5, 0.38, 8.6), (3.3, 0.68, 0.56), p["bench"], sides="SNEWU")


def model(t, p, st, far):
    t.stretch = False
    mill(t, p, far)
    tower(t, p, far)
    chimney(t, p, far)
    dock(t, p, far)
    if far:
        return
    front(t, p)
    cv.reveals(t, "south", TW_S, T, ENTRY, p["lime"])
    cv.reveals(t, "south", S, T, ARCH, p["lime"])
    cv.reveals(t, "north", N, T, REAR, p["lime"])
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_mill_flats", {"": {"seed": 1888}}, paint, model,
         "Oxgate's textile mill turned lofts, painted: four storeys of steel sash between brick pilasters, the roof "
         "monitor, the stair tower over the grade-level entry, the old loading dock and its canopy, balconies, the "
         "octagonal smokestack, and the walkable ground-floor hall and lobby.")
