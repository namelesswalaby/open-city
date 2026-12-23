"""Oxgate: the bait shop and farm stall on the south highway, painted (`oxgate_bait_stall`).

    python3 art/build.py oxgate_bait_stall

Bait and Eggs, 1954: a cream clapboard hut with a red roof, a porch with an ice chest and a float as big as a head,
and an open shed of pine posts beside it where the lane's hens and gardens are sold by whoever's turn it is.

Walls, roofs, posts, counters, fridge, tank, chest, float and bins are shapes. Windows, eggs, fruit, honey, lures,
minnows and lettering are paint.

Game axes (x east, y up, z south), front to the south, zero at the ground floor.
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
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_bait_stall"
X0, X1, X2, Z0, Z1, ZP = -5.1, 0.8, 5.1, -3.3, 2.7, 4.25                  # the hut, the shed's far side; rear, front, the porch's edge
S0, S1, T, H, C = -2.3, 3.55, 0.22, 3.3, 3.2                              # the shed, back and front; walls, eaves, ceiling
RX, RY, EY, EX = -2.15, 4.7, 3.34, 3.18                                   # the ridge and the eaves


def shed(x):
    return 3.18 - 0.136 * (x - X1)


PLAIN = {
    "green": "#2f5a44", "pine": "#a17a4e", "wood": "#65472c", "cream": "#ece4d0", "white": "#e9ecec", "red": "#c0342a", "steel": "#7c858b", "iron": "#2a2e32", "plaster": "#e6dfcc", "lamp": "#fff0b8",
    "reveal": "#c9c0aa", "frame": "#2f5a44", "blue": "#3a7596", "kerb": "#908c82", "soil": "#3b2c20",
}


def eggs(r, x0, x1, y0, y1, tones, step=0.075):
    r.fill("#8a6a44", r.box(x0, y0, x1, y1))
    r.fill("#c9bfa4", r.box(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02))
    for x in np.arange(x0 + 0.055, x1 - 0.03, step):
        for y in np.arange(y0 + 0.06, y1 - 0.03, step * 1.1):
            r.shade(r.oval(x + 0.008, y - 0.01, 0.034, 0.04), op.STAIN, 0.5)
            r.fill(tones[int(r.rng.integers(len(tones)))], r.oval(x, y, 0.028, 0.035))


def tackle(r, x0, y0, x1, y1):
    """The hut's window: rods stood up, a shelf of tins and floats, a card about worms."""
    r.fill("#8a7048", r.box(x0, y0, x1, y1), 0.55)
    for y in (y0 + 0.45, y0 + 0.86):
        r.fill("#c9a46a", r.box(x0, y - 0.03, x1, y))
        for x in np.arange(x0 + 0.08, x1 - 0.05, 0.135):
            c = ("#c0342a", "#e9ecec", "#d9a62a", "#3a7596", "#2f5a44")[int(r.rng.integers(5))]
            if r.rng.random() < 0.5:
                r.fill(c, r.box(x - 0.045, y, x + 0.045, y + 0.17))
            else:
                r.fill("#e9ecec", r.oval(x, y + 0.055, 0.05, 0.055))
                r.fill(c, r.oval(x, y + 0.075, 0.05, 0.035))
    for i in range(4):
        x = x0 + 0.95 + 0.16 * i
        r.fill("#5a3a22", r.line(x, y0, x + 0.12, y1, 0.018))
    r.fill("#f2ead2", r.box(x0 + 0.12, y0 + 0.92, x0 + 0.86, y1 - 0.05))
    r.letters("WORMS", x0 + 0.49, y0 + 1.12, 0.13, "#c0342a", thick=0.24, thin=0.18, gap=0.18, serif=False)
    r.letters("FRESH", x0 + 0.49, y0 + 0.97, 0.10, "#2f5a44", thick=0.22, thin=0.17, gap=0.18, serif=False)


def paint(b):
    k = {}

    def clap(r):
        cv.boards(r, "#d8d3ca", 0.15, long=6)
        r.shade(r.box(0, 0, r.mw, 0.8) * op.ramp(-r.Y, -0.8, 0.0), op.STAIN, 0.55)
        cv.runs(r, 14, r.mh, (0.3, 1.4), "#8a8270", 0.3)
    cv.strips(b, 20, {
        "clap": (3.4, 34, clap, "wall", "zero"),
        "lined": (3.24, 28, lambda r: cv.lined(r, "#a98a5a", "#e6dcc0", 1.0, matchboard=True, rail="#2f5a44", top=None, skirting="#65472c")),
        "deck": (1.4, 30, lambda r: cv.boards(r, "#8f6d47", 0.14)), "concrete": (1.5, 26, lambda r: cv.ground(r, "#9a968d", joint=1.5)),
        "red_tin": (2.4, 28, lambda r: cv.seamed(r, "#96392e", every=0.3, stain="#4a1c16")), "tin": (2.4, 28, lambda r: cv.seamed(r, "#7f888e", every=0.3, stain="#7a4a2c")),
        "planks": (1.36, 32, lambda r: cv.boards(r, "#a17a4e", 0.17, long=4), "painted", "zero")})
    for q in ("tin", "red_tin"):
        b.paints[q].slide = 0.0

    k["win"] = cv.shop_window(b, 1.75, 1.4, tackle, "#2f5a44", 2, px=56, trim="#2f5a44", sill=0.12, head=0.09, sides=0.08, name="tackle window", seed=0.4, warm="#a08455", dark="#5a4a30")
    k["out"] = outer_window(b, 1.4, 1.22, 2, 2, "#ece4d0", "#2f5a44", px=44, blinds=(0.25, 0.25), seed=1.0, glow=0.5, joints=0, name="hut window")
    k["in"] = inner_window(b, 1.5, 1.28, 2, 2, frame="#2f5a44", wall="#e6dcc0", px=30, seed=1.0, name="window inside")

    r = b.piece(4.1, 0.76, 60, name="gable sign")
    cv.signboard(r, "BAIT AND EGGS", "#f3efe2", "#c0342a", edge="#2f5a44", second="FROM SEPARATE FRIDGES", serif=True)
    k["sign"] = r
    r = b.piece(1.92, 0.5, 64, name="price board")
    r.fill("#2f5a44")
    r.fill("#26302c", r.box(0.04, 0.04, 1.88, 0.46))
    r.letters("EGGS  HONEY  PLUMS", 0.96, 0.28, 0.11, "#e9e4d0", thick=0.18, thin=0.13, gap=0.2, serif=False)
    r.letters("MONEY IN THE JAR", 0.96, 0.10, 0.11, "#e8c050", thick=0.18, thin=0.13, gap=0.2, serif=False)
    k["prices"] = r
    r = b.piece(1.56, 0.96, 50, name="ice chest")
    r.fill("#e9ecec")
    r.fill("#3a7596", r.box(0.05, 0.2, 1.51, 0.72))
    r.letters("ICE", 0.78, 0.28, 0.36, "#f4f8fa", thick=0.26, thin=0.2, gap=0.2, serif=False)
    r.fill("#f4f8fa", r.box(0.05, 0.62, 1.51, 0.72) * (r.noise(0.09, 0.09) > 0.4))
    r.fill("#8d969b", r.box(0, 0.80, 1.56, 0.83))
    r.shade(r.box(0, 0, 1.56, 0.2) * op.ramp(-r.Y, -0.2, 0.0), op.RUST, 0.5)
    k["ice"] = r
    r = b.piece(2.55, 0.9, 60, name="egg table")
    cv.boards(r, "#8a6440", 0.15)
    eggs(r, 0.08, 0.52, 0.16, 0.74, ("#b87f4c", "#c99060", "#a56c3c"))
    eggs(r, 0.60, 1.04, 0.16, 0.74, ("#f5f2eb", "#ece6d8"))
    eggs(r, 1.12, 1.56, 0.16, 0.74, ("#b87f4c", "#f5f2eb", "#a9c0b4"))
    r.fill("#f2ead2", r.box(1.72, 0.08, 2.1, 0.3))
    r.letters("TEN", 1.91, 0.13, 0.11, "#c0342a", thick=0.22, thin=0.17, gap=0.18, serif=False)
    k["eggs"] = r
    r = b.piece(2.45, 0.88, 38, name="counter front")
    cv.boards(r, "#a17a4e", 0.16, upright=True)
    r.fill("#f2ead2", r.box(0.6, 0.3, 1.85, 0.66))
    r.letters("HERON LANE", 1.225, 0.47, 0.12, "#2f5a44", thick=0.22, thin=0.16, gap=0.18, serif=False)
    r.letters("THURSDAY IS MARGE", 1.225, 0.35, 0.07, "#26221f", thick=0.2, thin=0.15, gap=0.2, serif=False)
    k["front"] = r
    r = b.piece(0.7, 0.26, 60, name="honey")
    r.fill("#e6dcc0")
    for i in range(5):
        x = 0.075 + 0.137 * i
        r.fill("#d9931f", r.box(x - 0.055, 0, x + 0.055, 0.2))
        r.fill("#f0bc4a", r.box(x - 0.045, 0.02, x - 0.01, 0.18))
        r.fill("#f2ead2", r.box(x - 0.055, 0.06, x + 0.055, 0.13))
        r.fill("#c0342a", r.box(x - 0.05, 0.2, x + 0.05, 0.25))
    k["honey"] = r
    r = b.piece(1.95, 0.6, 50, name="fruit crates")
    r.fill("#65472c")
    for i, (t1, t2) in enumerate((("#7a3558", "#5a2a48"), ("#c0402e", "#d9642e"), ("#6f9a3a", "#8fb04a"))):
        a = 0.03 + 0.645 * i
        r.fill("#2f2116", r.box(a + 0.03, 0.03, a + 0.57, 0.57))
        for x in np.arange(a + 0.08, a + 0.56, 0.085):
            for y in np.arange(0.08, 0.56, 0.08):
                r.fill(t1 if r.rng.random() < 0.6 else t2, r.oval(x + r.rng.uniform(-0.01, 0.01), y, 0.042, 0.041))
                r.light(r.oval(x - 0.012, y + 0.014, 0.014, 0.012), "#ffffff", 0.45)
    k["fruit"] = r
    r = b.piece(1.95, 0.24, 40, name="crate sides")
    r.fill("#65472c")
    for i in range(3):
        for y in (0.02, 0.13):
            r.fill("#a98656", r.box(0.03 + 0.645 * i, y, 0.62 + 0.645 * i, y + 0.09))
    k["crates"] = r
    r = b.piece(0.82, 1.92, 48, name="worm fridge")
    r.fill("#e9ecec")
    r.fill("#33454e", r.box(0.1, 0.55, 0.72, 1.5))
    for j in range(4):
        y = 0.58 + 0.235 * j
        r.fill("#c5ccd0", r.box(0.1, y - 0.015, 0.72, y))
        for i in range(4):
            x = 0.18 + 0.155 * i
            r.fill("#f2efe4", r.box(x - 0.055, y, x + 0.055, y + 0.13))
            r.fill("#c0342a", r.box(x - 0.06, y + 0.12, x + 0.06, y + 0.145))
    r.light(r.poly([(0.16, 0.55), (0.3, 0.55), (0.6, 1.5), (0.46, 1.5)]), "#ffffff", 0.3)
    r.fill("#2f5a44", r.box(0.06, 1.58, 0.76, 1.84))
    r.letters("WORMS", 0.41, 1.65, 0.13, "#f2ead2", thick=0.24, thin=0.18, gap=0.14, serif=False)
    r.fill("#8d969b", r.box(0.75, 0.8, 0.78, 1.2))
    k["fridge"] = r
    r = b.piece(1.5, 0.84, 44, name="minnow tank")
    r.fill("#9a968d")
    r.fill("#2f6f86", r.box(0.06, 0.28, 1.44, 0.76))
    r.light(r.box(0.06, 0.66, 1.44, 0.76), "#bfe0e4", 0.6)
    for _ in range(26):
        x, y = r.rng.uniform(0.14, 1.36), r.rng.uniform(0.34, 0.64)
        r.fill("#c9d4d2", r.oval(x, y, 0.035, 0.012) + r.poly([(x - 0.03, y), (x - 0.055, y + 0.014), (x - 0.055, y - 0.014)]))
    r.fill("#f2ead2", r.box(0.4, 0.06, 1.1, 0.22))
    r.letters("MINNOWS", 0.75, 0.10, 0.08, "#2f5a44", thick=0.22, thin=0.17, gap=0.18, serif=False)
    k["tank"] = r
    r = b.piece(2.3, 1.2, 48, name="lures")
    cv.boards(r, "#b08a58", 0.2, upright=True)
    for i in range(9):
        for j in range(3):
            x, y = 0.18 + 0.245 * i, 0.2 + 0.33 * j
            c = ("#c0342a", "#d9a62a", "#3a7596", "#e9ecec", "#4a8a5a")[int(r.rng.integers(5))]
            r.fill("#f2ead2", r.box(x - 0.08, y - 0.1, x + 0.08, y + 0.17))
            r.fill(c, r.oval(x, y + 0.04, 0.025, 0.06))
            r.fill("#26221f", r.line(x, y - 0.02, x + 0.02, y - 0.06, 0.012) + r.oval(x, y + 0.075, 0.008, 0.008))
    k["lures"] = r
    r = b.piece(2.15, 0.9, 32, name="hut counter")
    cv.boards(r, "#a17a4e", 0.16, upright=True)
    k["counter"] = r

    b.doors = {}
    r = b.piece(1.0, 2.25, 36, name="hut door")
    cv.panel_door(r, "#2f5a44", glass=True)
    b.doors["door"] = r
    r = b.piece(1.0, 2.25, 30, name="back door")
    cv.panel_door(r, "#2f5a44", glass=False)
    b.doors["iron"] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "green", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1024, seed=1954), [(X0 + 0.1, X1 - 0.1, 0.0, C + 0.02, Z0 + 0.1, Z1 - 0.1)], px=40)
    k = paint(b)
    m = b.m

    # --- one floor all through ---
    b.pad(X0 - 0.02, X1, Z0 - 0.02, ZP + 0.02, "deck")
    b.pad(X1, X2 + 0.02, S0 - 0.02, S1 + 0.02, "concrete")
    b.pad(-2.65, -0.45, Z0 - 1.02, Z0 - 0.02, "concrete", edge="kerb", sides="new")
    b.skirt(X0, X1, Z0, ZP, "kerb", up=0.04, down=0.4, out=0.02)
    b.skirt(X1, X2, S0, S1, "kerb", up=0.04, down=0.4, out=0.02, sides="nse")

    # --- the hut ---
    out = lambda u, w, y0, y1: (u, w, y0, y1, k["out"], k["in"])
    door, back, side = (-1.35, 1.35, 0.0, 2.25), (-1.55, 1.2, 0.0, 2.2), (0.35, 1.3, 0.0, 2.2)
    old.wall(b, "x", Z1 - T / 2, X0, X1, H, "clap", [door, (-3.65, 1.75, 0.88, 2.28, k["win"], k["in"])], line="lined", out=1, t=T, line_top=C)
    old.wall(b, "x", Z0 + T / 2, X0, X1, H, "clap", [back, out(-3.75, 1.25, 1.05, 2.22)], line="lined", out=-1, t=T, line_top=C)
    old.wall(b, "z", X0 + T / 2, Z0, Z1, H, "clap", [out(-0.2, 1.5, 0.96, 2.25)], line="lined", out=-1, t=T, line_top=C)
    old.wall(b, "z", X1 - T / 2, Z0, Z1, H, "clap", [side], line="lined", out=1, t=T, line_top=C)
    b.casing("z", X1 - T / 2, side, 1, "green", t=T)
    old.door(b, "x", Z1 - T / 2, 1, door, m, t=T, hinge=1)
    old.door(b, "x", Z0 + T / 2, -1, back, m, leaf="iron", t=T)
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, C, "plaster")
    q = 0.14
    for way, a, at in (("s", X0, Z1), ("s", X1 - q, Z1), ("n", X0, Z0), ("n", X1 - q, Z0), ("w", Z0, X0), ("w", Z1 - q, X0), ("e", Z0, X1), ("e", Z1 - q, X1)):
        b.rect(way, a, a + q, 0.04, H, at + {"s": 0.03, "n": -0.03, "w": -0.03, "e": 0.03}[way], "green")

    zs, zn = Z1 + 0.24, Z0 - 0.24
    st = dict(under="cream", edge="green", thick=0.13)
    b.slope([(RX + EX, EY, zs), (RX + EX, EY, zn), (RX, RY, zn), (RX, RY, zs)], "red_tin", edges=(0, 1, 3), **st)
    b.slope([(RX - EX, EY, zn), (RX - EX, EY, zs), (RX, RY, zs), (RX, RY, zn)], "red_tin", edges=(0, 1, 3), **st)
    for z, s in ((Z1, 1), (Z0, -1)):
        b.poly([(X0, H, z), (X1, H, z), (RX, RY - 0.11, z)], "clap", look=(0, 0, s))
    b.block((RX, 3.82, Z1 + 0.32), (4.1, 0.76, 0.1), "green", pics={"s": k["sign"]}, sides="nsewud")

    # --- the porch ---
    b.slope([(X0 - 0.18, 2.68, ZP + 0.16), (X1 + 0.14, 2.68, ZP + 0.16), (X1 + 0.14, 3.06, Z1), (X0 - 0.18, 3.06, Z1)], "tin", under="cream", edge="green", thick=0.12, edges=(0, 1, 3))
    for x in (-4.94, -2.5, 0.64):
        b.block((x, 1.32, ZP - 0.1), (0.15, 2.56, 0.15), "green", solid=True, sides="nsew")
    b.block((-3.72, 0.52, 3.24), (1.56, 0.96, 0.78), "white", solid=True, pics={"s": k["ice"]}, sides="nsewu")
    y, z = 2.12, ZP + 0.6
    b.bar((0.64, y + 0.42, ZP - 0.04), (0.64, y + 0.42, z + 0.06), 0.07, 0.07, "wood")
    b.bar((0.64, y + 0.05, ZP - 0.04), (0.64, y + 0.4, ZP + 0.4), 0.06, 0.06, "wood")
    b.turned(0.64, z, [(y - 0.34, 0.0), (y - 0.2, 0.21), (y - 0.02, 0.29), (y + 0.16, 0.21), (y + 0.28, 0.05), (y + 0.4, 0.04)], ("white", "white", "red", "red", "white"), n=9, solid=0.7)

    # --- the shed ---
    b.slope([(X1, shed(X1), S1 + 0.26), (X2 + 0.26, shed(X2 + 0.26), S1 + 0.26), (X2 + 0.26, shed(X2 + 0.26), S0 - 0.24), (X1, shed(X1), S0 - 0.24)], "tin", under="pine", edge="steel", thick=0.12, edges=(0, 1, 2, 3))
    b.wall("x", S0 + 0.1, X1, X2, 0.04, 1.35, -1, "planks", "planks", t=0.18, solid=True)
    b.rect("u", X1, X2, S0 + 0.01, S0 + 0.19, 1.35, "wood")
    b.rect("e", S0 + 0.01, S0 + 0.19, 0.04, 1.35, X2, "wood")
    for x, z in ((X2 - 0.14, S1 - 0.14), (X2 - 0.14, 0.62), (X2 - 0.14, S0 + 0.32), (2.85, S1 - 0.14), (2.85, S0 + 0.32)):
        h = shed(x) - 0.1
        b.block((x, (0.04 + h) / 2, z), (0.16, h - 0.04, 0.16), "pine", solid=True, sides="nsew")
    b.bar((2.85, 2.2, S1 - 0.14), (3.4, 2.74, S1 - 0.14), 0.08, 0.08, "pine")
    b.bar((X2 - 0.14, 1.96, S1 - 0.14), (X2 - 0.68, 2.54, S1 - 0.14), 0.08, 0.08, "pine")
    b.block((3.86, 2.24, S1 - 0.14), (1.86, 0.5, 0.06), "green", pics={"s": k["prices"], "n": k["prices"]}, sides="nsewud")
    for x in (3.2, 4.5):
        h = shed(x) - 0.1
        b.block((x, (2.49 + h) / 2, S1 - 0.14), (0.04, h - 2.49, 0.04), "iron", sides="nsew")
    b.block((3.55, 0.48, 2.25), (2.45, 0.88, 0.82), "pine", solid=True, pics={"s": k["front"], "n": k["front"]}, sides="nsew")
    b.block((3.55, 0.95, 2.25), (2.55, 0.06, 0.9), "wood", pics={"u": k["eggs"]}, sides="nsewud")
    b.block((4.36, 1.11, 2.12), (0.7, 0.26, 0.2), "cream", pics={"s": k["honey"], "n": k["honey"]}, sides="nsewu")
    b.block((4.38, 0.46, 0.55), (0.78, 0.84, 2.1), "pine", solid=True, sides="nsewu")
    b.block((4.38, 1.0, 0.55), (0.6, 0.24, 1.95), "wood", pics={"w": k["crates"], "e": k["crates"]}, sides="nsew")
    u = k["fruit"].uv(0, 0, 1.95, 0.6)
    b.picture([(4.08, 1.12, -0.425), (4.08, 1.12, 1.525), (4.68, 1.12, 1.525), (4.68, 1.12, -0.425)], u)
    b.turned(3.35, 1.15, [(0.54, 0.17), (0.62, 0.19)], "wood", n=7)
    b.block((3.35, 0.3, 1.15), (0.12, 0.52, 0.12), "pine", solid=True, sides="nsew")

    # --- the hut inside ---
    b.block((-4.44, 1.0, -2.25), (0.86, 1.92, 0.82), "white", solid=True, pics={"e": k["fridge"]}, sides="nseu")
    b.block((-4.42, 0.49, 0.15), (0.84, 0.9, 2.15), "pine", solid=True, pics={"e": k["counter"]}, sides="nse")
    b.block((-4.42, 0.97, 0.15), (0.9, 0.06, 2.24), "wood", sides="nseud")
    for z in (-0.5, -0.2):
        b.turned(-4.3, z, [(1.0, 0.06), (1.26, 0.08)], "white", n=6)
    b.block((-4.55, 1.13, 0.7), (0.4, 0.26, 0.4), "iron", solid=True, sides="nsewu")
    b.block((0.12, 0.46, -1.95), (0.88, 0.84, 1.5), "kerb", solid=True, pics={"w": k["tank"]}, sides="nsw")
    b.rect("u", -0.32, 0.56, -2.7, -1.2, 0.88, "blue")
    b.show("w", -2.9, -0.6, 1.3, 2.5, X1 - T - 0.04, k["lures"])
    b.block((RX, C - 0.05, 0.1), (0.26, 0.1, 1.2), "lamp", sides="nsewd")
    b.block((2.95, shed(2.95) - 0.2, 0.65), (0.2, 0.14, 0.2), "lamp", sides="nsewd")

    # --- behind ---
    x0, x1, z0, z1 = 1.98, 3.72, -3.36, -2.4
    b.block((2.85, 0.28, -2.88), (1.74, 0.56, 0.96), "planks", solid=True, sides="nsew")
    b.slope([(x0 - 0.04, 0.62, z0 - 0.06), (x1 + 0.04, 0.62, z0 - 0.06), (x1 + 0.04, 0.80, z1 + 0.04), (x0 - 0.04, 0.80, z1 + 0.04)], "tin", under="wood", edge="wood", thick=0.05)
    for x, s in ((x0, -1), (x1, 1)):
        b.poly([(x, 0.56, z0), (x, 0.56, z1), (x, 0.76, z1), (x, 0.58, z0)], "wood", look=(s, 0, 0))
    b.rect("s", x0, x1, 0.56, 0.76, z1, "wood")
    b.turned(-4.65, -3.74, [(0.0, 0.27), (0.45, 0.31), (0.92, 0.27)], "blue", n=9, solid=0.8)
    b.block((1.35, 0.24, -2.82), (0.64, 0.48, 0.52), "pine", solid=True, pics={"n": k["crates"].uv(0, 0, 0.65, 0.24)}, sides="nsewu")
    b.block((1.38, 0.66, -2.8), (0.58, 0.36, 0.46), "wood", solid=True, pics={"n": k["crates"].uv(0.65, 0, 1.3, 0.24)}, sides="nsewu")

    notes = ("Oxgate's bait shop and farm stall, 1954: 10.6 x 8.8 m, a clapboard hut with its ridge at 4.7 m, a porch, and an open pine shed "
             "beside it. Step free: a front door 1.35 x 2.25 m, a door through to the shed 1.30 x 2.20 m and a back door 1.20 x 2.20 m. One "
             "image, 1024 across, painted by the script; the clapboard is the role `wall`, for the game to tint. The hut's room is a part of "
             "its own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, H, Z0, Z1, "nsew", proud=0.2, deep=0.3)
        f.poly([(RX + EX, EY, zs), (RX + EX, EY, zn), (RX, RY, zn), (RX, RY, zs)], (1, 1, 0), proud=0.05, deep=0.1)
        f.poly([(RX - EX, EY, zn), (RX - EX, EY, zs), (RX, RY, zs), (RX, RY, zn)], (-1, 1, 0), proud=0.05, deep=0.1)
        for z, s in ((Z1, 1), (Z0, -1)):
            f.poly([(X0, H, z), (X1, H, z), (RX, RY - 0.05, z)], (0, 0, s), proud=0.45 if s > 0 else 0.1, deep=0.1)
        for v in (1, -1):
            f.poly([(X0 - 0.18, 2.62, ZP + 0.16), (X1 + 0.14, 2.62, ZP + 0.16), (X1 + 0.14, 3.06, Z1), (X0 - 0.18, 3.06, Z1)], (0, v, 0), proud=0.12, deep=0.12)
            f.poly([(X1, shed(X1) - 0.06, S1 + 0.26), (X2 + 0.26, shed(X2) - 0.1, S1 + 0.26), (X2 + 0.26, shed(X2) - 0.1, S0 - 0.24), (X1, shed(X1) - 0.06, S0 - 0.24)], (0, v, 0), proud=0.12, deep=0.12)
        for x in (-4.94, -2.5, 0.64):
            f.box(x - 0.08, x + 0.08, 0, 2.62, ZP - 0.18, ZP - 0.02, "sew", proud=0.02, deep=0.02)
        for x, z in ((X2 - 0.14, S1 - 0.14), (X2 - 0.14, S0 + 0.32), (2.85, S1 - 0.14)):
            f.box(x - 0.08, x + 0.08, 0, shed(x) - 0.1, z - 0.08, z + 0.08, "sew", proud=0.02, deep=0.02)
        f.box(X1, X2, 0, 1.35, S0, S0 + 0.2, "nsu", proud=0.05, deep=0.05)
        f.box(2.3, 4.8, 0, 0.98, 1.8, 2.7, "nseu", proud=0.05, deep=0.05)
        f.box(-4.5, -2.94, 0, 1.0, 2.85, 3.63, "sewu", proud=0.05, deep=0.05)
        for v in (1, -1):
            f.poly([(0.35, y - 0.05, z_), (0.64, y - 0.36, z_), (0.93, y - 0.05, z_), (0.64, y + 0.3, z_)], (0, 0, v), proud=0.35, deep=0.35)
    z_ = ZP + 0.6
    b.finish(notes, tints={"wall": "#ebe5d5"}, shots=(("front", 30, 13, 0.95), ("back", 205, 14, 0.95)), middle=(0.0, 1.9, 0.3), far=far,
             eyes=((0.0, 1.7, 13.0, 0), (9.5, 1.7, 9.5, 315), (-1.6, 1.7, 2.0, 335), (-3.0, 1.7, -2.6, 130), (1.5, 1.7, 3.4, 125), (1.4, 1.7, -1.6, 140), (0.0, 1.7, -11.0, 185), (4.0, 1.7, 4.8, 340)))


if __name__ == "__main__":
    build()
