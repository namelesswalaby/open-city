"""Oxgate fairgrounds: barn 4, poultry and rabbits (`oxgate_fair_poultry_barn`), 1954.

A rainbow roof: bent timber ribs from wall to wall and not a post in the middle, on low walls
of orange clay tile the county got cheap. Poultry has the big round room; the rabbits have a
flat-roofed one of their own at the east end, since the year of the rooster. The show wins no
beauty prizes, so the junior club painted the ends: a rooster on the west, a rabbit on the
east, both by children and both enormous.

Tile, windows, the birds and rabbits in their cages, the two pictures and the sawdust are
painted into one image (art/lib/oxgate_paint.py).

Game axes (x east, y up, z south), front +Z, zero in the middle (50 x 18 m).

    python3 build.py oxgate_fair_poultry_barn      (run from the art folder)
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
from oc_game import Build, bl
from oxgate_mill_church_hall import T, door, loft, pad, sheet, wall
from oxgate_paint import Skin

NAME = "oxgate_fair_poultry_barn"
COLOURS = dict((
    ("tile", "#b9683f"), ("end", "#d9cfb6"), ("inner", "#ddd5c0"), ("roof", "#b9bfbf"), ("flat", "#6f6a62"), ("under", "#a98a5e"),
    ("floor", "#a29a8b"), ("slab", "#9a948a"), ("hens", "#8d8a80"), ("rabbits", "#8d8a80"), ("legs", "#8a6a44"), ("green", "#3f6b55"),
    ("trim", "#e4dcc6"), ("steel", "#7c8182"), ("canvas", "#d8cfae"), ("sign_panel", "#efe8d6")))

W, E, EE = -24.6, 16.6, 24.6             # the round room, and the rabbits' beyond it
N, S = -7.6, 5.4
RN, RS = -6.4, 3.6                       # the rabbit room is shallower
LOW, HIGH, FLAT = 2.4, 7.9, 3.3
MID, R = (N + S) / 2, (S - N) / 2
SEG = 9
ARC = [(MID - (R + 0.35) * math.cos(math.pi * i / SEG), LOW - 0.25 + (HIGH - LOW + 0.25) * math.sin(math.pi * i / SEG)) for i in range(SEG + 1)]
D_FRONT, D_YARD, D_BACK = (-9.0, 2.4, 0.0, 2.35), (9.6, 1.8, 0.0, 2.3), (4.0, 1.3, 0.0, 2.2)
WIN_F = [(u, 1.5, 0.95, 1.95) for u in (-22.4, -19.6, -16.8, -14.0, -5.2, -2.4, 0.4, 5.6, 13.6)]
WIN_B = [(u, 1.5, 0.95, 1.95) for u in (-21.0, -18.2, -12.6, -9.8, -7.0, -1.4, 7.8, 10.6)]


# --- the painters ---------------------------------------------------------------------------
def tile(p):
    p.fill("#b9683f", 0.12, 1.4)
    p.courses(0.42, 0.2, 0.2, 0.025, "#8f8470", alpha=0.75)
    p.lay(p.noise(1.8, 0.5) > 0.84, "#d79a72", 0.3)
    p.grime(0.0, 0.7, 0.55, "#4a3a2c")


def low_wall(windows):
    def paint(p):
        tile(p)
        p.rect(p.u0, p.u1, LOW - 0.16, LOW, "#cfc4a8")
        for i, (u, w, s, h) in enumerate(windows):
            p.rect(u - w / 2 - 0.05, u + w / 2 + 0.05, s - 0.05, h + 0.05, "#cdbf9f")
            glass = (p.U > u - w / 2) & (p.U < u + w / 2) & (p.Y > s) & (p.Y < h)                    # glass bricks
            p.lay(glass, "#8fb3ad")
            p.lay(glass & (p.noise(0.21) > 0.55), "#c6dcd2", 0.7)
            p.lay(glass & (((p.U - u) % 0.25 < 0.035) | ((p.Y - s) % 0.25 < 0.035)), "#5f7470", 0.8)
            if i % 4 == 2:                                                                          # one square out for a fan
                p.rect(u - 0.25, u + 0.25, s + 0.25, s + 0.75, "#24282a")
                p.lay(np.hypot(p.U - u, p.Y - s - 0.5) < 0.2, "#6a7072")
            p.streak(u - w / 2, s, 0.7)
            p.streak(u + w / 2, s, 0.8)
    return paint


def curve(p, pts, wide, colour):
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        t = np.clip(((p.U - xa) * (xb - xa) + (p.Y - ya) * (yb - ya)) / ((xb - xa) ** 2 + (yb - ya) ** 2), 0, 1)
        p.lay(np.hypot(p.U - xa - t * (xb - xa), p.Y - ya - t * (yb - ya)) < wide / 2, colour)


def boarded(p, base="#d9cfb6"):
    p.fill(base, 0.08, 1.5)
    p.boards(0.26, upright=True, tone=0.05, dark=0.8)
    p.lay(p.noise(0.2, 0.9) > 0.83, "#a39678", 0.4)


def rooster(p):
    """The west end. He faces the car park."""
    boarded(p, "#8fb7bd")
    p.poly([(p.u0, 0), (p.u1, 0), (p.u1, 1.5), (0.5, 1.75), (p.u0, 1.4)], "#6f9a4e")                 # a field for him to stand in
    r = np.hypot(p.U - 2.9, p.Y - 5.2)
    p.lay(r < 0.8, "#efc75a")
    for k in range(12):
        a = k * math.pi / 6
        curve(p, [(2.9 + 1.0 * math.cos(a), 5.2 + 1.0 * math.sin(a)), (2.9 + 1.35 * math.cos(a), 5.2 + 1.35 * math.sin(a))], 0.12, "#efc75a")
    for k, c in enumerate(("#2f4f4a", "#3f7a62", "#7d2f2a", "#2f4f4a", "#c9803a", "#3f7a62")):       # the tail
        curve(p, [(-2.2, 3.1), (-3.0 - 0.18 * k, 4.6 - 0.2 * k), (-4.0 - 0.1 * k, 5.0 - 0.45 * k), (-4.7 + 0.02 * k, 4.2 - 0.5 * k)], 0.34, c)
    p.poly([(-2.9, 3.5), (-1.6, 2.2), (0.0, 2.0), (1.0, 2.7), (1.2, 4.3), (0.7, 5.4), (-0.1, 5.3), (-0.6, 4.0), (-1.8, 3.7)], "#b4532c")
    p.poly([(1.2, 4.3), (0.7, 5.4), (-0.1, 5.3), (-0.6, 4.0), (-0.3, 3.4), (0.3, 3.8), (0.8, 3.3)], "#e0a03e")
    p.poly([(-2.0, 3.4), (-0.4, 3.5), (-0.7, 2.7), (-1.7, 2.6)], "#7d2f2a")
    for k in range(4):
        curve(p, [(-1.9 + 0.3 * k, 3.3), (-1.6 + 0.3 * k, 2.75)], 0.07, "#e0a03e")
    p.lay(np.hypot(p.U - 0.35, p.Y - 5.4) < 0.52, "#e0a03e")
    for u, y, q in ((0.0, 5.95, 0.24), (0.32, 6.08, 0.27), (0.64, 5.92, 0.22), (0.78, 4.92, 0.2), (0.74, 4.7, 0.17)):
        p.lay(np.hypot(p.U - u, p.Y - y) < q, "#c0302a")
    p.poly([(0.8, 5.55), (1.5, 5.32), (0.8, 5.15)], "#e8c25a")
    p.lay(np.hypot(p.U - 0.48, p.Y - 5.5) < 0.13, "#f3efe2")
    p.lay(np.hypot(p.U - 0.51, p.Y - 5.5) < 0.07, "#1b1b1b")
    for u in (-0.9, 0.1):
        curve(p, [(u, 2.2), (u + 0.1, 1.2)], 0.14, "#d79a35")
        for k in (-0.3, 0.05, 0.4):
            curve(p, [(u + 0.1, 1.2), (u + 0.1 + k, 1.02)], 0.1, "#d79a35")
    for i, u in enumerate(np.arange(-6.6, 5.0, 0.55)):                                              # hands, one a child
        q = "#c0302a #efc75a #f3efe2 #2f4f4a".split()[i % 4]
        p.lay(np.hypot(p.U - u, p.Y - 0.62 - 0.1 * (i % 3)) < 0.1, q)
        for k in range(4):
            curve(p, [(u, 0.62 + 0.1 * (i % 3)), (u - 0.12 + 0.08 * k, 0.84 + 0.1 * (i % 3))], 0.045, q)
    p.lay(p.noise(0.2, 0.9) > 0.86, "#d9cfb6", 0.4)
    p.grime(0.0, 0.5, 0.4)


def rabbit(p):
    """The east end, lower, so she lies down."""
    boarded(p, "#e0c9a0")
    p.poly([(p.u0, 0), (p.u1, 0), (p.u1, 0.8), (p.u0, 0.6)], "#6f9a4e")
    white = "#efeade"
    body = ((p.U + 0.2) / 2.0) ** 2 + ((p.Y - 1.35) / 0.95) ** 2 < 1
    p.lay(body, "#8d6a50")
    p.lay(((p.U + 1.0) / 0.95) ** 2 + ((p.Y - 1.1) / 0.75) ** 2 < 1, "#a07c60")
    p.lay(np.hypot(p.U + 2.2, p.Y - 1.35) < 0.34, white)
    p.lay(((p.U - 1.9) / 0.72) ** 2 + ((p.Y - 1.75) / 0.6) ** 2 < 1, "#8d6a50")
    for a, c in (((1.6, 2.1), (0.7, 2.85)), ((1.9, 2.2), (1.45, 3.1))):
        curve(p, [a, c], 0.36, "#8d6a50")
        curve(p, [a, c], 0.15, "#d59a8c")
    p.lay(np.hypot(p.U - 2.1, p.Y - 1.85) < 0.1, "#1b1b1b")
    p.lay(np.hypot(p.U - 2.12, p.Y - 1.88) < 0.035, white)
    p.lay(np.hypot(p.U - 2.6, p.Y - 1.68) < 0.09, "#d59a8c")
    for k in (-0.12, 0.0, 0.12):
        curve(p, [(2.45, 1.55), (3.1, 1.5 + k * 2)], 0.03, white)
    for u in (-4.6, -3.4, 3.7):                                                                     # carrots
        p.poly([(u - 0.16, 1.1), (u + 0.16, 1.1), (u, 0.4)], "#d9762e")
        curve(p, [(u, 1.1), (u - 0.15, 1.45)], 0.09, "#4c7a38")
        curve(p, [(u, 1.1), (u + 0.15, 1.42)], 0.09, "#4c7a38")
    p.grime(0.0, 0.5, 0.4)


def tin(p):
    p.fill("#b9bfbf", 0.07, 2.4)
    p.shade(p.U % 0.7 < 0.07, 0.75)
    p.shade((p.U % 0.7 > 0.07) & (p.U % 0.7 < 0.14), 1.08)
    p.shade(p.Y < 0.05, 0.75)
    p.lay(np.clip(p.noise(0.35, 2.0) * 1.8 - 1.2, 0, 1), "#9a6242", 0.7)


def ribs(p):
    p.fill("#a98a5e", 0.08)
    p.boards(0.3, tone=0.1, dark=0.72)
    n = round(p.u1 / 2.6)
    k = np.abs((p.U / p.u1 * n) % 1 - 0.5) * p.u1 / n
    p.lay(k < 0.16, "#7d5c36")
    p.shade((k > 0.16) & (k < 0.28), 0.7)


def cages(kind):
    """Wire cages in a row, most with somebody in; a card on each, a ribbon on a few."""
    def paint(p):
        n = round(p.u1 / 0.75)
        wide = p.u1 / n
        p.fill("#5c4f3d", 0.1)
        p.rect(p.u0, p.u1, 0.0, 0.14, "#cdb074")
        coats = {"hen": ("#efeade", "#8a3f24", "#2b2b2b", "#c9a15a", "#b9b3a4", "#6a4a30"), "rabbit": ("#efeade", "#8d6a50", "#54504c", "#c4b49a", "#3a3532", "#a88a68")}[kind]
        for i in range(n):
            if p.rng.random() < 0.14:
                continue
            u, side, c = (i + 0.5) * wide + p.rng.normal(0, 0.05), 1 if p.rng.random() < 0.5 else -1, coats[p.rng.integers(6)]
            if kind == "hen":
                p.lay(((p.U - u) / 0.19) ** 2 + ((p.Y - 0.29) / 0.14) ** 2 < 1, c)
                p.poly([(u - side * 0.08, 0.34), (u - side * 0.29, 0.5), (u - side * 0.2, 0.25)], c)
                curve(p, [(u + side * 0.11, 0.32), (u + side * 0.17, 0.47)], 0.12, c)
                p.lay(np.hypot(p.U - u - side * 0.17, p.Y - 0.55) < 0.045, "#c0302a")
                p.poly([(u + side * 0.21, 0.5), (u + side * 0.28, 0.47), (u + side * 0.21, 0.44)], "#e8b84a")
                curve(p, [(u, 0.16), (u, 0.08)], 0.03, "#d79a35")
            else:
                p.lay(((p.U - u) / 0.23) ** 2 + ((p.Y - 0.23) / 0.13) ** 2 < 1, c)
                p.lay(np.hypot(p.U - u - side * 0.18, p.Y - 0.31) < 0.09, c)
                curve(p, [(u + side * 0.15, 0.37), (u + side * 0.08, 0.53)], 0.05, c)
                p.lay(np.hypot(p.U - u + side * 0.22, p.Y - 0.2) < 0.05, "#efeade")
                p.lay(np.hypot(p.U - u - side * 0.21, p.Y - 0.33) < 0.017, "#141414" if c != "#3a3532" else "#efeade")
        wire = (p.U % 0.094 < 0.014) | (p.Y % 0.1 < 0.013)
        p.lay(wire, "#b9bdb8", 0.6)
        p.lay(np.abs(p.U / wide - np.round(p.U / wide)) * wide < 0.02, "#d0d3ce")
        p.rect(p.u0, p.u1, p.y1 - 0.04, p.y1, "#d0d3ce")
        for i in range(n):
            u = (i + 0.5) * wide
            p.rect(u - 0.1, u + 0.1, 0.02, 0.13, "#f1ead4")
            if p.rng.random() < 0.22:
                q = ("#2f5fa8", "#b8332c", "#e9e4d6")[p.rng.integers(3)]
                p.lay(np.hypot(p.U - u - 0.22, p.Y - 0.52) < 0.055, q)
                p.rect(u + 0.18, u + 0.26, 0.32, 0.5, q)
    return paint


def sawdust(p):
    p.fill("#a29a8b", 0.1, 2.0)
    p.shade((p.U % 4.0 < 0.04) | (p.Y % 4.0 < 0.04), 0.7)
    p.lay(p.noise(1.2) * p.noise(0.3) > 0.33, "#cdb074", 0.55)
    p.stains("#6f675a", 0.35, 2.2)
    for i in range(60):
        u, y = p.rng.random() * p.u1, p.rng.random() * p.y1
        p.lay(np.hypot((p.U - u) * 0.6, p.Y - y) < 0.05, "#f1eee2", 0.8)                             # feathers


def lining(p):
    p.fill("#ddd5c0", 0.08, 1.6)
    p.courses(0.42, 0.2, 0.05, 0.02, "#b8ae98", alpha=0.6)
    p.rect(p.u0, p.u1, 0.0, 1.0, "#3f6b55", 0.85)
    p.shade((p.Y < 1.0) & (p.Y % 0.2 < 0.02), 0.8)
    p.rect(p.u0, p.u1, 1.0, 1.06, "#274336")
    p.grime(0.0, 0.5, 0.35)


def row(b, x0, x1, z, m, kind, two=False):
    """A trestle with cages on it, looked into from both sides."""
    b.box(((x0 + x1) / 2, 0.42, z), (x1 - x0 - 0.3, 0.8, 0.5), m["legs"])
    b.box(((x0 + x1) / 2, 1.13, z), (x1 - x0, 0.62, 0.8), m[kind], faces={"top": m["steel"], "bottom": m["legs"]})
    if two:
        b.box(((x0 + x1) / 2 + 0.4, 1.75, z), (x1 - x0 - 0.8, 0.62, 0.7), m[kind], faces={"top": m["steel"]})
    b.hit(((x0 + x1) / 2, 1.05 if two else 0.72, z), (x1 - x0, 2.1 if two else 1.44, 0.8))


def build():
    oc.reset()
    m = {r: oc.mat(r, c) for r, c in COLOURS.items()}
    b = Build(NAME)
    b.first = m["tile"]
    pad(b, W, E, N, S, m["floor"])
    pad(b, E, EE, RN, RS, m["floor"])
    pad(b, -12.6, -5.4, S, 8.9, m["slab"])
    pad(b, 2.0, 15.4, S, 8.9, m["slab"])

    # --- the round room ---
    for z, out, gaps in ((S - T / 2, 1, [D_FRONT, D_YARD]), (N + T / 2, -1, [D_BACK])):
        wall(b, "x", z, W, E, LOW, m["tile"], gaps, line=m["inner"], out=out)
    arch = [(N, LOW)] + [(MID + (z - MID) * 0.98, y - 0.08) for z, y in ARC if N < z < S] + [(S, LOW)]
    through = (-1.2, 2.2, 0.0, 2.3)
    wall(b, "z", W + T / 2, N, S, arch, m["end"], line=m["inner"], out=-1)
    wall(b, "z", E - T / 2, N, S, arch, m["tile"], [through], line=m["inner"], out=1)
    door(b, "x", S - T / 2, 1, D_YARD, m, leaves=2, leaf="green", frame="trim", light=False, inwards=False)
    door(b, "x", N + T / 2, -1, D_BACK, m, leaf="green", frame="trim", light=False)
    x0, x1 = W - 0.5, E + 0.3
    shells = []
    for (za, ya), (zc, yc) in zip(ARC, ARC[1:]):
        shells.append((za, ya, zc, yc))
    for za, ya, zc, yc in shells:
        k = 0.16 / max(0.35, abs(zc - za) / math.hypot(zc - za, yc - ya))
        a = [(x0, ya, za), (x1, ya, za), (x1, yc, zc), (x0, yc, zc)]
        loft(b, [(x, y - 0.14, MID + (z - MID) * 0.975) for x, y, z in a], a, m["roof"], solid=True, a_mat=m["under"])
    for x, h in ((-17.0, 0.9), (-6.2, 1.2), (7.4, 0.9)):                         # ventilators, not evenly spaced
        b.seen.lathe(bl((x, 0, MID))[:2], [(HIGH - 0.1, 0.4), (HIGH + h * 0.55, 0.4), (HIGH + h * 0.6, 0.62), (HIGH + h, 0.0)], 8, m["steel"])

    # --- the rabbits' room ---
    wall(b, "x", RS - T / 2, E, EE, FLAT, m["tile"], [(18.6, 1.2, 0.0, 2.2)], line=m["inner"], out=1)
    wall(b, "x", RN + T / 2, E, EE, FLAT, m["tile"], line=m["inner"], out=-1)
    wall(b, "z", EE - T / 2, RN, RS, FLAT, m["end"], line=m["inner"], out=1)
    door(b, "x", RS - T / 2, 1, (18.6, 1.2, 0.0, 2.2), m, leaf="green", frame="trim", light=False)
    b.box(((E + EE) / 2 + 0.15, FLAT + 0.1, (RN + RS) / 2), (EE - E + 0.7, 0.24, RS - RN + 0.8), m["flat"], solid=True, faces={"bottom": m["inner"], "front": m["trim"], "back": m["trim"], "left": m["trim"]})
    b.box((21.6, FLAT + 0.6, -3.6), (1.5, 0.8, 1.1), m["steel"], solid=True)

    # --- the way in: a gable on two posts, off centre ---
    for x in (-11.2, -6.8):
        b.box((x, 1.4, 8.3), (0.36, 2.8, 0.36), m["tile"], solid=True)
    for xa, ya, xc, yc in ((-12.2, 2.75, -9.0, 4.5), (-9.0, 4.5, -5.8, 2.75)):
        a, c = (5.2 if y > 4 else 5.62 for y in (ya, yc))                       # tucked into the big roof, not through it
        sheet(b, [(xa, ya, a), (xa, ya, 9.0), (xc, yc, 9.0), (xc, yc, c)], 0.16, m["roof"], under=m["under"])
    b.slab([(-11.7, 8.24), (-6.3, 8.24), (-6.3, 8.36), (-11.7, 8.36)], 2.7, 2.9, m["trim"])
    loft(b, [(-11.7, 2.9, 8.24), (-6.3, 2.9, 8.24), (-9.0, 4.3, 8.24)], [(-11.7, 2.9, 8.36), (-6.3, 2.9, 8.36), (-9.0, 4.3, 8.36)], m["trim"])
    b.box((-9.0, 3.25, 8.4), (3.0, 0.55, 0.08), m["sign_panel"])
    # the washing and weighing side: a canvas on poles, tables, a scale
    sheet(b, [(2.6, 2.5, S), (15.0, 2.5, S), (15.0, 2.25, 8.7), (2.6, 2.25, 8.7)], 0.06, m["canvas"], solid=False)
    for x in (2.8, 6.6, 11.6, 14.8):
        b.box((x, 1.12, 8.6), (0.09, 2.24, 0.09), m["steel"], solid=True)
    for x, w in ((4.6, 2.6), (13.0, 2.4)):
        b.box((x, 0.42, 7.2), (w, 0.84, 0.8), m["legs"], solid=True)
    b.box((13.4, 1.02, 7.2), (0.4, 0.36, 0.4), m["steel"])
    b.box((6.8, 0.3, 6.4), (1.2, 0.6, 0.8), m["steel"], solid=True)              # the washing tub

    # --- inside ---
    for a, c, z, two in ((-22.6, -13.0, -5.4, True), (-22.6, -11.6, -2.6, False), (-20.4, -12.4, 0.4, False), (-22.6, -14.4, 3.6, True),
                         (-5.6, 1.6, -5.4, True), (-5.2, 2.6, -2.4, False), (6.6, 14.6, -5.4, True), (-4.6, 5.4, 3.4, False)):
        row(b, a, c, z, m, "hens", two)
    row(b, 19.4, 23.4, -4.9, m, "rabbits", True)
    row(b, 18.6, 23.0, -2.2, m, "rabbits")
    row(b, 20.4, 23.8, 2.4, m, "rabbits", True)
    # the judge's ring: a low rail, a table, two short benches the grandparents get
    for x, z, sx, sz in ((10.6, -2.7, 6.4, 0.08), (7.4, -1.1, 0.08, 3.2), (13.8, -0.7, 0.08, 4.0)):
        b.box((x, 0.75, z), (sx, 0.12, sz), m["green"], solid=True)
        b.box((x, 0.36, z), (sx if sx < 1 else 0.1, 0.72, sz if sz < 1 else 0.1), m["green"])
    b.box((10.4, 0.42, -0.9), (2.0, 0.84, 0.9), m["legs"], solid=True)
    for z in (1.5, 2.4):
        b.box((11.6, 0.24, z), (3.6, 0.46, 0.36), m["legs"], solid=True)
    b.box((15.2, 0.5, 3.9), (1.0, 1.0, 2.2), m["green"], solid=True)            # the secretary's desk, by the door
    for x, z, h in ((-23.6, 0.6, 1.0), (-23.4, 1.6, 0.5), (2.6, -6.6, 0.7)):
        b.box((x, h / 2, z), (0.8, h, 0.8), m["canvas"], solid=True)            # feed

    # --- the paint ---
    skin = Skin(NAME)
    skin.elev("x", S, 1, (W, E), (0.0, LOW), ("tile",), low_wall(WIN_F), px=24)
    skin.elev("x", N, -1, (W, E), (0.0, LOW), ("tile",), low_wall(WIN_B), px=24)
    skin.elev("z", W, -1, (N, S), (0.0, HIGH), ("end",), rooster, px=34)
    skin.elev("z", EE, 1, (RN, RS), (0.0, FLAT), ("end",), rabbit, px=34)
    skin.strip("tile", 7.9, tile, px=14)
    skin.strip("inner", 7.9, lining, px=14)
    skin.strip("roof", 2.6, tin, px=20)
    skin.strip("under", 2.6, ribs, px=22)
    skin.strip("floor", 13.0, sawdust, px=11)
    skin.strip("hens", 0.62, cages("hen"), px=84)
    skin.strip("rabbits", 0.62, cages("rabbit"), px=84)
    skin.swatch("flat", COLOURS["flat"], lambda p: p.stains("#48443e", 0.5, 0.4, 0.5), side=48)
    skin.swatch("slab", COLOURS["slab"], lambda p: p.stains("#77705f", 0.5, 0.3, 0.5), side=48)
    skin.swatch("legs", COLOURS["legs"], lambda p: p.boards(0.25, tone=0.15), side=40)
    skin.swatch("green", COLOURS["green"], lambda p: p.boards(0.25, upright=True, tone=0.1), side=36)
    skin.swatch("trim", COLOURS["trim"], lambda p: p.stains("#a39678", 0.4, 0.3), side=24)
    skin.swatch("steel", COLOURS["steel"])
    skin.swatch("canvas", COLOURS["canvas"], lambda p: p.shade(p.U % 0.2 < 0.1, 0.82), side=40)

    # --- from far away ---
    f = Build(NAME + "_far", None)
    ring = [(0.0, N)] + [(y, z) for z, y in arch] + [(0.0, S)]
    loft(f, [(W, y, z) for y, z in ring], [(E, y, z) for y, z in ring], m["tile"], a_mat=m["end"])
    for za, ya, zc, yc in shells:
        a = [(x0, ya, za), (x1, ya, za), (x1, yc, zc), (x0, yc, zc)]
        loft(f, [(x, y - 0.12, MID + (z - MID) * 0.98) for x, y, z in a], a, m["roof"])
    f.box(((E + EE) / 2, FLAT / 2, (RN + RS) / 2), (EE - E, FLAT, RS - RN), m["tile"], faces={"left": m["end"]})
    f.box(((E + EE) / 2 + 0.15, FLAT + 0.1, (RN + RS) / 2), (EE - E + 0.7, 0.24, RS - RN + 0.8), m["flat"])
    for xa, ya, xc, yc in ((-12.2, 2.75, -9.0, 4.5), (-9.0, 4.5, -5.8, 2.75)):
        sheet(f, [(xa, ya, 1.8), (xa, ya, 9.0), (xc, yc, 9.0), (xc, yc, 1.8)], 0.16, m["roof"])
    for x in (-11.2, -6.8):
        f.box((x, 1.4, 8.3), (0.36, 2.8, 0.36), m["tile"])
    sheet(f, [(2.6, 2.5, S), (15.0, 2.5, S), (15.0, 2.25, 8.7), (2.6, 2.25, 8.7)], 0.06, m["canvas"])

    notes = ("Oxgate fairgrounds: barn 4, poultry and rabbits, 50 x 18 m, 1954 (long axis x, front +Z). A round-roofed room "
             "41 x 13 m with no posts (7.9 m high) on low walls of orange clay tile, and a flat-roofed rabbit room at the east "
             "end. Step-free 2.4 m way in under a gable off centre, 1.8 m doors to a canvas washing side, a back door and the "
             "rabbits' own; rows of cages, a judging ring. The junior club's rooster (west end) and rabbit (east end) are "
             "painted. The birds in the cages are paint, not animals. One painted image, two surfaces. Blank sign board.")
    skin.finish(b, notes, (("front", 310, 14), ("back", 140, 20)), (0.0, 2.6, 0.0), zoom=0.92, far=f)


if __name__ == "__main__":
    build()
