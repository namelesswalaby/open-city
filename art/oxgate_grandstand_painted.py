"""Oxgate University's stadium grandstand, painted: ten rows of aluminum benches under one long roof, brick to the street.

Run with:  python3 art/build.py oxgate_grandstand_painted
Today's size and solid (art/oxgate_grandstand.py). The morning after a home game: cups and programs under the seats, a
forgotten blanket and a seat cushion on the benches, the concession shutters down, one lamp on in the press box.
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
from oxgate_grandstand import AISLE_XS, BAYS, BAY_W, E, N, N_TIERS, S, W

BRICK, CRIMSON, CONC, ALU, STEEL = "#8c4235", "#852d2a", "#9a9891", "#c4cbd2", "#3a4149"
PORTAL = [int(round((x - W) / BAY_W - 0.5)) for x in AISLE_XS]
AISLES = [(x - 1.25, x + 1.25) for x in AISLE_XS]
STAIRS = [x for x in AISLE_XS if x + 8.2 < E - 0.8]                              # the back stairs up to the walk
SEG = []                                                                         # (x0, x1, is an aisle) along the seats
_x = W + 0.45
for a, b in AISLES:
    SEG += [(_x, a, False), (a, b, True)]
    _x = b
SEG.append((_x, E - 0.45, False))
WALK = []                                                                        # the top walk between the stair wells
_x = W + 0.45
for x in STAIRS:
    WALK.append((_x, x + 1.8))
    _x = x + 8.2
WALK.append((_x, E - 0.45))


def tier(i):
    return -4.55 + i * 0.88, 0.60 + i * 0.54


def brick(r):
    cv.brickwork(r, BRICK)


def bay(r, portal):
    """One bay of the street wall, 11.1875 x 6.1 m, its pier in the middle of the joint."""
    w = r.mw
    brick(r)
    c = w / 2
    if portal:                                                                   # the stone surround of an open way in
        r.fill("#d6cfc0", r.box(c - 2.15, 0, c + 2.15, 3.85))
        r.fill(cv.LIME_DARK, r.box(c - 1.75, 0, c + 1.75, 3.3))
        r.fill("#1d1916", r.box(c - 1.7, 0, c + 1.7, 3.26))                      # cut out up close; dark from far off
        r.fill("#d6cfc0", r.box(c - 0.3, 3.3, c + 0.3, 4.05))
        for x in (c - 3.5, c + 3.5):
            r.fill(CRIMSON, r.poly([(x - 0.55, 4.4), (x + 0.55, 4.4), (x + 0.55, 2.0), (x, 1.55), (x - 0.55, 2.0)]))
            r.fill("#e8c34c", r.oval(x, 3.4, 0.28, 0.28))
            r.fill("#2b2825", r.box(x - 0.7, 4.38, x + 0.7, 4.48))
    else:                                                                        # a concession window, shutter down
        r.fill("#d6cfc0", r.box(c - 2.7, 0.9, c + 2.7, 3.35))
        r.fill("#7d858c", r.box(c - 2.45, 1.12, c + 2.45, 3.1))
        for k in range(14):
            r.shade(r.box(c - 2.45, 1.12 + 0.14 * k, c + 2.45, 1.16 + 0.14 * k), "#2a3036", 0.5)
        r.fill("#a89f8d", r.box(c - 2.8, 0.85, c + 2.8, 1.1))
        for k in range(12):
            r.fill(CRIMSON if k % 2 else "#e8e0cc", r.poly([(c - 2.7 + 0.45 * k, 3.95), (c - 2.25 + 0.45 * k, 3.95), (c - 2.25 + 0.45 * k, 3.5), (c - 2.7 + 0.45 * k, 3.5)]))
        r.shade(r.box(c - 2.7, 3.2, c + 2.7, 3.5), "#2a1c18", 0.45)
        for x in (c - 4.3, c + 4.3):                                             # small high windows of the rooms
            r.fill("#d6cfc0", r.box(x - 0.55, 3.7, x + 0.55, 4.7))
            ot.glazing(r, x - 0.42, 3.82, x + 0.42, 4.58, 2, "#3a4149", lit=False)
    for x in (0.0, w):
        cv.pilaster(r, x, 0.75, 0.0, 5.85, "#9c5040")
        r.fill("#d6cfc0", r.box(x - 0.45, 5.45, x + 0.45, 5.75))
    cv.band(r, 0.0, 0.55, "#a89f8d")
    r.shade((1 - op.ramp(r.Y, 0.0, 1.6)) * (0.3 + 0.7 * r.noise(1.0, 0.6)), "#4a3c30", 0.45)
    for x in (1.6, 8.9):
        r.drip(x, 5.9, float(r.rng.uniform(1.0, 2.4)), 0.35, "#3a2c24", 0.3)


def paint(s, st):
    p = {}
    p["portal"] = r = ot.block(s, "portal bay", BAY_W, 6.1, 42)
    bay(r, True)
    p["blank"] = r = ot.block(s, "shop bay", BAY_W, 6.1, 42)
    bay(r, False)
    p["brick"] = r = ot.strip(s, "brick", 6.0, 3.3, 40)
    brick(r)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.2)) * (0.4 + 0.6 * r.noise(0.8, 0.5)), "#4a3c30", 0.4)
    p["lime"] = r = ot.strip(s, "limestone", 6.0, 0.5, 40)
    cv.limestone(r, 1.5, 0.5, "#d6cfc0")
    p["flank"] = r = ot.block(s, "end wall", 11.0, 6.1, 32)
    brick(r)
    for k in range(11):                                                          # the stone coping down the rake
        r.fill("#d6cfc0", r.poly([(k, 0.95 + 5.15 * k / 11 - 0.3), (k + 1.02, 0.95 + 5.15 * (k + 1) / 11 - 0.3), (k + 1.02, 0.95 + 5.15 * (k + 1) / 11 + 0.1), (k, 0.95 + 5.15 * k / 11 + 0.1)]))
    r.fill("#d6cfc0", r.box(7.3, 0.0, 9.1, 2.6))
    r.fill("#4a2c22", r.box(7.5, 0.0, 8.9, 2.4))
    r.shade(r.box(8.18, 0.0, 8.22, 2.4), "#140c08", 0.8)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.4)) * (0.3 + 0.7 * r.noise(1.0, 0.6)), "#4a3c30", 0.45)

    p["deck"] = r = ot.strip(s, "deck", 12.0, 0.9, 40)
    r.fill(CONC)
    r.mottle(1.2, 0.5, 0.12)
    r.shade(r.box(0, 0.5, 12, 0.9), "#4a443a", 0.35)
    for x in (3.0, 9.0):
        r.shade(r.box(x, 0, x + 0.05, 0.9), "#3c3a34", 0.6)
    for k in range(34):                                                          # what the crowd left
        x, y = float(r.rng.uniform(0.1, 11.8)), float(r.rng.uniform(0.05, 0.7))
        r.fill(("#f1ece0", CRIMSON, "#e8c34c", "#f1ece0")[k % 4], r.box(x, y, x + 0.09, y + float(r.rng.uniform(0.06, 0.12))))
    p["riser"] = r = ot.strip(s, "riser", 12.0, 0.54, 40)
    r.fill("#8c8a83")
    r.mottle(1.0, 0.3, 0.14)
    r.light(r.box(0, 0.46, 12, 0.54), "#ffffff", 0.4)
    r.shade(r.box(0, 0, 12, 0.12), "#2a2620", 0.5)
    for x in (1.3, 4.9, 8.0, 10.6):
        r.drip(x, 0.5, 0.45, 0.14, "#4a4438", 0.4)
    p["aisle"] = r = ot.block(s, "aisle", 2.5, 0.88, 56)
    r.fill("#b6b4ac")
    r.mottle(0.6, 0.3, 0.1)
    for k in range(3):
        r.fill("#e0b830", r.box(0.05, 0.29 * k, 2.45, 0.29 * k + 0.06), 0.85)
        r.shade(r.box(0, 0.29 * k + 0.06, 2.5, 0.29 * k + 0.11), "#3a362e", 0.45)
    r.fill(STEEL, r.box(1.21, 0, 1.29, 0.88))
    p["aisle up"] = r = ot.block(s, "aisle riser", 2.5, 0.54, 56)
    r.fill("#a6a49c")
    for k in range(3):
        r.shade(r.box(0, 0.18 * k, 2.5, 0.18 * k + 0.05), "#24201a", 0.55)
        r.fill("#e0b830", r.box(0.05, 0.18 * k + 0.13, 2.45, 0.18 * k + 0.18), 0.85)
    r.fill(STEEL, r.box(1.21, 0, 1.29, 0.54))
    p["seat"] = r = ot.strip(s, "bench top", 12.0, 0.34, 40)
    r.fill(ALU)
    r.mottle(1.5, 0.2, 0.08)
    r.light(r.box(0, 0.22, 12, 0.28), "#ffffff", 0.5)
    r.shade(r.box(0, 0.15, 12, 0.18), "#4a545c", 0.5)
    for k in range(20):
        r.fill("#4a545c", r.box(0.6 * k + 0.2, 0.02, 0.6 * k + 0.32, 0.1))         # seat numbers
    r.fill(CRIMSON, r.box(3.1, 0.02, 3.55, 0.32))                                  # a cushion left
    r.fill("#35583f", r.poly([(8.0, 0), (9.2, 0.04), (9.0, 0.34), (8.2, 0.3)]))     # and a blanket
    p["legs"] = r = ot.strip(s, "bench front", 12.0, 0.46, 40)
    r.fill("#57544c")
    r.shade(r.box(0, 0, 12, 0.36), "#1c1a16", 0.55)
    r.fill(ALU, r.box(0, 0.36, 12, 0.46))
    r.shade(r.box(0, 0.36, 12, 0.39), "#2a3036", 0.6)
    for k in range(7):
        r.fill("#79838b", r.box(1.8 * k + 0.3, 0, 1.8 * k + 0.42, 0.36))
    p["walk"] = r = ot.strip(s, "walk", 12.0, 1.3, 32)
    r.fill("#b0aea6")
    r.mottle(1.5, 0.6, 0.11)
    for x in range(0, 12, 3):
        r.shade(r.box(x, 0, x + 0.05, 1.3), "#3c3a34", 0.6)
    p["stair"] = r = ot.block(s, "back stair", 8.4, 1.2, 48)
    r.fill("#b6b4ac")
    r.mottle(0.8, 0.5, 0.1)
    for k in range(24):
        r.shade(r.box(0.35 * k, 0, 0.35 * k + 0.08, 1.2), "#2a2620", 0.55)
        r.light(r.box(0.35 * k + 0.08, 0, 0.35 * k + 0.13, 1.2), "#ffffff", 0.35)
    p["under"] = r = ot.strip(s, "underside", 11.1875, 10.1, 28)
    r.fill("#77736a")
    r.mottle(2.0, 1.2, 0.14)
    for k in range(10):
        r.shade(r.box(0, 1.01 * k, BAY_W, 1.01 * k + 0.28), "#24201a", 0.45)
    r.fill("#4c525a", r.box(0, 0, 0.3, 10.1))
    for x in (3.0, 7.4):
        r.drip(x, float(r.rng.uniform(5, 9)), 3.0, 0.3, "#3a342a", 0.45)
    p["floor"] = r = ot.strip(s, "concourse", 11.1875, 10.6, 28)
    r.fill("#8d8a82")
    r.mottle(2.5, 2.0, 0.14)
    r.shade(r.box(0, 0, 0.06, 10.6), "#3c3a34", 0.6)
    r.shade(r.box(0, 5.2, BAY_W, 5.26), "#3c3a34", 0.6)
    for k in range(60):
        x, y = float(r.rng.uniform(0.2, 11)), float(r.rng.uniform(0.3, 10.3))
        r.fill(("#f1ece0", CRIMSON, "#e8c34c", "#f1ece0", "#c9b48a")[k % 5], r.box(x, y, x + 0.12, y + 0.08), 0.8)
    r.shade(r.oval(5.6, 9.6, 2.2, 1.6, 1.0), "#4a3c28", 0.35)
    p["column"] = r = ot.block(s, "column", 0.5, 3.4, 60)
    r.fill("#a5a298")
    r.mottle(0.3, 1.0, 0.12)
    for k in range(5):
        r.fill("#e0b830" if k % 2 else "#2b2825", r.poly([(0, 0.2 * k), (0.5, 0.2 * k + 0.2), (0.5, 0.2 * k + 0.4), (0, 0.2 * k + 0.2)]))
    p["curb"] = r = ot.strip(s, "field wall", 12.0, 0.9, 40)
    r.fill(CRIMSON)
    r.mottle(1.5, 0.5, 0.1)
    r.fill("#d6cfc0", r.box(0, 0.74, 12, 0.9))
    r.fill("#e8c34c", r.box(0, 0.56, 12, 0.62))
    for x in (2.0, 8.0):                                                          # a painted diamond, no words
        r.fill("#e8e0cc", r.poly([(x - 0.4, 0.32), (x, 0.52), (x + 0.4, 0.32), (x, 0.12)]))
    r.shade((1 - op.ramp(r.Y, 0, 0.5)) * (0.4 + 0.6 * r.noise(0.6, 0.3)), "#3a3a20", 0.55)
    p["steel"] = r = ot.flat(s, "steel", STEEL, 0.14, 96, 48, (2.0, 1.0))
    p["roof"] = r = ot.strip(s, "roof", 11.1875, 7.34, 32)
    r.fill("#5a6068")
    for k in range(32):
        r.light(r.box(0.35 * k, 0, 0.35 * k + 0.09, 7.34), "#c8d4dc", 0.3)
        r.shade(r.box(0.35 * k + 0.16, 0, 0.35 * k + 0.24, 7.34), "#1c2024", 0.4)
    r.mottle(3.0, 2.0, 0.14)
    r.drip(4.0, 6.5, 3.0, 0.3, "#7a4a2c", 0.45)
    p["soffit"] = r = ot.strip(s, "soffit", 11.1875, 7.34, 24)
    r.fill("#6c7178")
    r.mottle(2.0, 2.0, 0.08)
    for k in range(6):
        r.fill("#4c525a", r.box(0, 1.25 * k + 0.3, BAY_W, 1.25 * k + 0.5))
    r.fill("#f2f6ff", r.box(3.5, 4.0, 7.7, 4.45))
    r.light(r.oval(5.6, 4.2, 3.6, 1.6, 1.2), "#fff4d0", 0.35)
    op.glows(r, 3.6, 4.05, 7.6, 4.4)
    p["fascia"] = r = ot.strip(s, "fascia", 11.1875, 0.44, 40)
    r.fill(CRIMSON)
    r.fill("#e8c34c", r.box(0, 0.05, BAY_W, 0.1))
    r.mottle(2.0, 0.3, 0.1)
    for x in (2.8, 8.4):
        r.fill("#e8e0cc", r.oval(x, 0.25, 0.1, 0.1))
    p["box"] = r = ot.block(s, "press box", 22.0, 3.2, 40)
    brick(r)
    r.fill("#d6cfc0", r.box(0.6, 1.0, 21.4, 2.95))
    ot.glazing(r, 0.8, 1.12, 21.2, 2.8, 12, "#2c343c", lit=False)
    for x0 in (8.9, 17.4):
        r.light(r.box(x0, 1.15, x0 + 1.6, 2.75), "#ffd890", 0.7)
        op.glows(r, x0, 1.15, x0 + 1.6, 2.75)
        r.shade(r.oval(x0 + 0.8, 1.75, 0.18, 0.2) + r.box(x0 + 0.45, 1.12, x0 + 1.15, 1.55), "#1c1814", 0.85)   # somebody
    r.fill(CRIMSON, r.box(0, 0.25, 22, 0.6))
    p["box side"] = r = ot.block(s, "press box end", 2.8, 3.2, 48)
    brick(r)
    ot.glazing(r, 0.5, 1.12, 2.3, 2.8, 2, "#2c343c", lit=False)
    r.fill(CRIMSON, r.box(0, 0.25, 2.8, 0.6))
    p["deck top"] = r = ot.block(s, "camera deck", 22.6, 1.1, 36)
    r.fill("#2a3036")
    r.fill("#848d95", r.box(0, 0.98, 22.6, 1.1))
    r.fill("#848d95", r.box(0, 0.52, 22.6, 0.6))
    for k in range(20):
        r.fill("#848d95", r.box(1.18 * k, 0, 1.18 * k + 0.09, 1.1))
    r.fill(CRIMSON, r.box(0, 0, 22.6, 0.25))
    p["sign"] = r = ot.block(s, "sign", 18.0, 1.0, 50)
    r.fill("#eee8db")
    r.raised(0.15, 0.12, 17.85, 0.88, 0.08, sunk=True)
    r.mottle(2.0, 0.5, 0.07)
    for x in (1.0, 17.0):
        r.fill(CRIMSON, r.poly([(x - 0.35, 0.5), (x, 0.8), (x + 0.35, 0.5), (x, 0.2)]))
    p["far seats"] = r = ot.strip(s, "far seats", BAY_W, 10.0, 24)
    r.fill(CONC)
    for i in range(N_TIERS):
        r.shade(r.box(0, i, BAY_W, i + 0.45), "#34302a", 0.5)
        r.fill(ALU, r.box(0, i + 0.5, BAY_W, i + 0.8))
    r.fill("#b6b4ac", r.box(4.4, 0, 6.8, 10))
    return p


def outside(t, p, far):
    for i in range(BAYS):                                                        # the street wall, bay by bay
        a, b = W + i * BAY_W, W + (i + 1) * BAY_W
        holes = [((a + b) / 2, 3.4, 0.0, 3.26)] if i in PORTAL and not far else ()
        t.wall("south", S - 0.02, a, b, 0.0, 6.1, p["portal" if i in PORTAL else "blank"], holes)
    t.box((0.0, 6.2, S - 0.2), (179.0, 0.22, 0.5), p["lime"], sides="SNU")
    t.box((0.0, 4.75, S + 0.07), (18.0, 1.0, 0.12), p["sign"], sides="S" if far else "SEWUD", per={q: p["lime"] for q in "EWUD"})
    for side, x in ((-1, W), (1, E)):                                            # the raked end walls
        xi = x - side * 0.45
        o = [(x, 0.0, N), (x, 0.0, S), (x, 6.1, S), (x, 0.95, N)]
        at = [(0, 0), (11, 0), (11, 6.1), (0, 0.95)]
        if side < 0:
            sh.shape(t, p["flank"], o, at)
        else:
            sh.shape(t, p["flank"], [o[1], o[0], o[3], o[2]], [at[0], at[1], (11, 0.95), (0, 6.1)] if False else [(11, 0), (0, 0), (0, 0.95), (11, 6.1)])
        if far:
            continue
        inner = [(xi, 0.06, N), (xi, 0.06, S), (xi, 6.1, S), (xi, 0.95, N)]
        sh.shape(t, p["flank"], inner if side > 0 else [inner[1], inner[0], inner[3], inner[2]],
                 at if side > 0 else [(11, 0), (0, 0), (0, 0.95), (11, 6.1)])
        a, b = sorted((x, xi))
        sh.shape(t, p["lime"], [(a, 0.95, N), (b, 0.95, N), (b, 6.1, S)][::1] + [(a, 6.1, S)], [(0, 0), (0.45, 0), (0.45, 0.5), (0, 0.5)])
        t.face("north", a, b, 0.0, 0.95, N, p["flank"], A0=a, A1=a + 0.45)
    t.face("north", W + 0.45, E - 0.45, 0.0, 0.9, N + 0.02, p["curb"])
    if far:
        z0, y0, z1, y1 = -5.0, 0.6, 3.82, 5.46
        t.face("north", W + 0.45, E - 0.45, 0.9, 0.95, N + 0.02, p["curb"], Y0=0.0)
        sh.shape(t, p["far seats"], [(E - 0.45, y0, z0), (W + 0.45, y0, z0), (W + 0.45, y1 + 0.3, z1), (E - 0.45, y1 + 0.3, z1)],
                 [(0, 0), (178.1, 0), (178.1, 10), (0, 10)])
        t.flat_up(W + 0.45, E - 0.45, 3.82, 5.08, 5.46, p["walk"], whole=True)
    else:
        t.flat_up(W + 0.45, E - 0.45, N, N + 0.3, 0.9, p["lime"], whole=True)
        t.face("south", W + 0.45, E - 0.45, 0.06, 0.9, N + 0.3, p["curb"])
        t.box((0.0, 1.14, N + 0.16), (178.4, 0.08, 0.08), p["steel"], sides="SNU")
        for i in range(N_TIERS):
            z, y = tier(i)
            for x0, x1, aisle in SEG:
                if aisle:
                    t.face("north", x0, x1, max(0.06, y - 0.54), y, z - 0.45, p["aisle up"], whole=True, ground=False)
                    t.flat_up(x0, x1, z - 0.45, z + 0.43, y, p["aisle"], whole=True)
                else:
                    t.face("north", x0, x1, max(0.06, y - 0.54), y, z - 0.45, p["riser"], ground=False)
                    t.flat_up(x0, x1, z - 0.45, z + 0.43, y, p["deck"])
                    a, b = x0 + 0.1, x1 - 0.1
                    t.flat_up(a, b, z - 0.11, z + 0.23, y + 0.46, p["seat"])
                    for way, at in (("north", z - 0.11), ("south", z + 0.23)):
                        t.face(way, a, b, y, y + 0.46, at, p["legs"], ground=False)
        for x0, x1 in WALK:
            t.box(((x0 + x1) / 2, 5.26, 4.45), (x1 - x0, 0.4, 1.26), p["walk"], sides="UDSNEW",
                  per={q: p["lime"] for q in "SNEW"} | {"D": p["walk"]})
    if not far:                                                                  # the parapet, seen from the top walk
        t.face("north", W + 0.45, E - 0.45, 5.06, 6.1, S - 0.42, p["brick"], ground=False)
    # the roof on its steel, and the press box
    for x0, x1 in [(W + i * BAY_W * 2, W + (i + 1) * BAY_W * 2) for i in range(BAYS // 2)]:
        t.stretch = True
        for k in range(2):
            a, b = x0 + k * BAY_W, x0 + (k + 1) * BAY_W
            if far and k:
                continue
            b = x1 if far else b
            t.flat_up(a, b, -1.9, 5.45, 10.07, p["roof"])
            t.flat_up(a, b, -1.9, 5.45, 9.83, p["soffit"], down=True)
        t.stretch = False
    t.face("north", W, E, 9.64, 10.08, -1.96, p["fascia"], ground=False)
    t.face("south", W, E, 9.64, 10.08, 5.5, p["fascia"], ground=False)
    for way, x in (("west", W), ("east", E)):
        t.face(way, -1.96, 5.5, 9.64, 10.08, x, p["fascia"], ground=False)
    t.box((0.0, 7.8, 4.0), (22.0, 3.2, 2.8), p["box"], sides="NSEWUD", per={"E": p["box side"], "W": p["box side"], "D": p["steel"], "U": p["steel"]})
    t.box((0.0, 10.65, 4.0), (22.6, 1.1, 3.1), p["deck top"], sides="NSEWU", per={q: p["steel"] for q in "EWU"})
    if far:
        return
    for i in range(BAYS + 1):
        x = W + i * BAY_W
        x = W + 0.34 if i == 0 else E - 0.34 if i == BAYS else x
        t.box((x, 7.8, S - 0.38), (0.42, 3.6, 0.44), p["steel"], sides="SNEW")
        t.box((x, 9.65, 1.75), (0.3, 0.42, 7.1), p["steel"], sides="EWDN")


def inside(t, p):
    t.flat_up(W + 0.45, E - 0.45, N + 0.3, S - 0.42, 0.07, p["floor"])
    for x0, x1 in [(W + 0.45 + i * BAY_W, min(E - 0.45, W + 0.45 + (i + 1) * BAY_W)) for i in range(BAYS)]:
        sh.shape(t, p["under"], [(x0, 0.16, -5.0), (x1, 0.16, -5.0), (x1, 5.02, 3.82), (x0, 5.02, 3.82)],
                 [(0, 0), (x1 - x0, 0), (x1 - x0, 10.1), (0, 10.1)], 0.55)
    zi = S - 0.42
    for i in range(BAYS):
        a, b = max(W + 0.45, W + i * BAY_W), min(E - 0.45, W + (i + 1) * BAY_W)
        c = W + (i + 0.5) * BAY_W
        holes = [(c, 3.4, 0.0, 3.26)] if i in PORTAL else ()
        t.wall("north", zi, a, b, 0.0, 5.06, p["brick"], holes)
        if i in PORTAL:                                                          # the thickness of the way in
            x0, x1 = c - 1.7, c + 1.7
            t.face("east", zi, S - 0.02, 0.0, 3.26, x0, p["lime"], whole=True)
            t.face("west", zi, S - 0.02, 0.0, 3.26, x1, p["lime"], whole=True)
            t.flat_up(x0, x1, zi, S - 0.02, 3.26, p["lime"], down=True, whole=True)
    for i in range(BAYS + 1):
        x = W + i * BAY_W
        x = W + 0.34 if i == 0 else E - 0.34 if i == BAYS else x
        t.box((x, 1.73, 1.4), (0.5, 3.34, 0.5), p["column"], sides="SNEW")
        t.box((x, 0.45, N + 0.53), (0.46, 0.78, 0.01), p["column"], sides="S")
    for x in STAIRS:                                                             # the back stairs, a slope with painted treads
        a, b = x + 1.8, x + 8.3
        sh.shape(t, p["stair"], [(a, 0.07, 5.05), (b, 5.46, 5.05), (b, 5.46, 3.85), (a, 0.07, 3.85)], [(0, 0), (8.4, 0), (8.4, 1.2), (0, 1.2)])
        sh.shape(t, p["brick"], [(b, 0.07, 3.85), (a, 0.07, 3.85), (b, 5.46, 3.85)], [(0, 0), (6.0, 0), (0, 3.3)])
        t.face("east", 3.85, 5.05, 0.07, 5.46, b, p["brick"])


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_grandstand", {"": {"seed": 1926}}, paint, model,
         "Oxgate University's stadium grandstand, painted: ten rows of aluminum benches, yellow-nosed aisles, a brick street "
         "arcade with concession shutters and pennants, a blank sign, the long roof on rear steel and the glazed press box.")
