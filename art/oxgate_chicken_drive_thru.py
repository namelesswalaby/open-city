"""Oxgate: the highway's drive-through chicken shop, painted (`oxgate_chicken_drive_thru`).

    python3 art/build.py oxgate_chicken_drive_thru

Tall Bird, 1978: a brick dining room under a barn roof with a cupola, a long porch on mustard posts, a flat buff
block kitchen behind and beside it, a pay window and a pick-up window down the west lane, and a bucket of
chicken three metres high on the roof, in gold and cream, so that nobody can miss the turning.

Walls, roofs, porch, awnings, canopies, bucket, counter, fryers and booths are shapes. Glass, the belt round the
kitchen, menus, fryer fronts, the chicken in its case, louvres and lettering are paint.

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

NAME = "oxgate_chicken_drive_thru"
X0, XM, X1, Z0, ZM, Z1, T = -4.9, -0.7, 6.9, -8.4, -1.2, 8.2, 0.28        # the shop; the dining room is its south-east part
LOW, PAR, CK, HIGH, CD = 4.07, 4.26, 3.78, 4.6, 4.38                      # kitchen roof, parapet, ceiling; dining walls, ceiling
RX, RY, EY, EO = 3.1, 5.97, 4.69, 0.18                                    # the ridge, the eaves and how far they hang over
BX, BZ = -2.85, 5.75                                                      # the bucket

PLAIN = {
    "cream": "#efe5cd", "red": "#a8382c", "gold": "#d99b2e", "steel": "#8b9399", "iron": "#2b3035", "plaster": "#e8e1d2", "lamp": "#ffefb5", "reveal": "#8a4436", "frame": "#8d969b", "oak": "#b98a52",
    "vinyl": "#9c2f28", "drum": "#2b4d66", "top": "#cfc4a8", "kerb": "#8d897f",
}


def chicken(r, x0, x1, y, h, step=0.13):
    """A heap of fried pieces, y its foot."""
    for x in np.arange(x0 + 0.05, x1 - 0.03, step):
        for j in range(max(1, int(h / 0.07))):
            q, p = x + r.rng.uniform(-0.03, 0.03), y + 0.04 + 0.07 * j
            r.fill(("#b8742a", "#c9832b", "#a8641f", "#d79a48")[int(r.rng.integers(4))], r.oval(q, p, 0.075, 0.05))
            r.light(r.oval(q - 0.02, p + 0.02, 0.03, 0.015), "#f5d9a0", 0.5)


def diner(lamps):
    def inside(r, x0, y0, x1, y1):
        """The dining room from the car park: booths, a table of people, lamps, the menu a long way back."""
        r.fill("#d9b277", r.box(x0, y0, x1, y1), 0.45)
        r.fill("#a8382c", r.box(x0, y1 - 0.52, x1, y1 - 0.22), 0.8)
        for x in np.arange(x0 + 0.15, x1, 0.5):
            r.fill("#f2e6c4", r.box(x, y1 - 0.47, x + 0.36, y1 - 0.27))
            for q in range(3):
                r.fill("#8a4a32", r.box(x + 0.04, y1 - 0.45 + 0.055 * q, x + 0.3, y1 - 0.435 + 0.055 * q))
        for i, x in enumerate(np.arange(x0 + 0.3, x1 - 0.1, 0.95)):
            r.fill("#7a231d", r.box(x - 0.18, y0, x + 0.06, y0 + 0.78))
            r.fill("#c99c62", r.box(x + 0.12, y0 + 0.42, x + 0.66, y0 + 0.48))
            if i % 2 == 0:
                c = ("#3f5a6a", "#5a6a3f", "#6a4a5a")[i % 3]
                r.fill(c, r.box(x - 0.04, y0 + 0.3, x + 0.22, y0 + 0.74) + r.oval(x + 0.09, y0 + 0.72, 0.13, 0.08))
                r.fill("#caa080", r.oval(x + 0.10, y0 + 0.90, 0.075, 0.10))
                r.fill("#2f241c", r.oval(x + 0.08, y0 + 0.96, 0.08, 0.06))
                chicken(r, x + 0.3, x + 0.6, y0 + 0.48, 0.08, 0.09)
        for x in lamps:
            cv.lamp_in(r, x0 + (x1 - x0) * x, y1 - 0.55, y1, shade_="#d99b2e")
    return inside


def hatch(r, x0, y0, x1, y1):
    """A serving window: tiles, a heat lamp, bags waiting, a server in a paper hat."""
    r.fill("#dcd6c4", r.box(x0, y0, x1, y1), 0.8)
    r.fill("#fff0b5", r.box(x0, y1 - 0.16, x1, y1 - 0.09))
    c = x0 + (x1 - x0) * 0.32
    r.fill("#a8382c", r.box(c - 0.2, y0, c + 0.2, y0 + 0.42) + r.oval(c, y0 + 0.40, 0.2, 0.1))
    r.fill("#b98a68", r.oval(c, y0 + 0.62, 0.095, 0.12))
    r.fill("#f4efe2", r.poly([(c - 0.11, y0 + 0.69), (c + 0.11, y0 + 0.69), (c + 0.07, y0 + 0.82), (c - 0.07, y0 + 0.82)]))
    for i in range(2):
        a = x0 + (x1 - x0) * 0.62 + 0.24 * i
        r.fill("#e2cfa4", r.box(a, y0, a + 0.19, y0 + 0.3))
        r.fill("#a8382c", r.box(a, y0 + 0.1, a + 0.19, y0 + 0.17))


def bird(r, x, y, h, c="#26221f"):
    """The tall bird: a hen on very long legs, h high."""
    u = h
    for q in (-0.05, 0.06):
        r.fill("#d99b2e", r.line(x + q * u, y, x + q * u * 0.7, y + 0.5 * u, 0.028 * u))
        r.fill("#d99b2e", r.line(x + q * u, y, x + (q + 0.08) * u, y, 0.024 * u))
    r.fill(c, r.oval(x, y + 0.56 * u, 0.19 * u, 0.12 * u) + r.poly([(x - 0.12 * u, y + 0.55 * u), (x - 0.30 * u, y + 0.74 * u), (x - 0.04 * u, y + 0.64 * u)]))
    r.fill(c, r.poly([(x + 0.05 * u, y + 0.55 * u), (x + 0.17 * u, y + 0.58 * u), (x + 0.15 * u, y + 0.9 * u), (x + 0.09 * u, y + 0.9 * u)]) + r.oval(x + 0.13 * u, y + 0.9 * u, 0.055 * u, 0.055 * u))
    r.fill("#d99b2e", r.poly([(x + 0.17 * u, y + 0.92 * u), (x + 0.25 * u, y + 0.89 * u), (x + 0.17 * u, y + 0.87 * u)]))
    r.fill("#a8382c", r.oval(x + 0.12 * u, y + 0.965 * u, 0.04 * u, 0.03 * u))


def menu(r, x0, y0, x1, y1, cols, words):
    w = (x1 - x0) / cols
    for i in range(cols):
        a, c = x0 + w * i + 0.03, x0 + w * (i + 1) - 0.03
        r.fill("#f5ecd2", r.box(a, y0, c, y1))
        t = min(0.13, (y1 - y0) * 0.2)
        r.fill("#a8382c", r.box(a, y1 - t - 0.04, c, y1))
        r.letters(words[i], (a + c) / 2, y1 - t + 0.01, t * 0.68, "#f5ecd2", thick=0.24, thin=0.18, gap=0.18, serif=False)
        for j, y in enumerate(np.arange(y0 + 0.05, y1 - t - 0.1, 0.085)):
            r.fill("#4a3a2e", r.box(a + 0.05, y, a + 0.05 + (c - a) * r.rng.uniform(0.35, 0.6), y + 0.028))
            r.fill("#a8382c", r.box(c - 0.16, y, c - 0.05, y + 0.032))


def paint(b):
    k = {}

    def buff(r):
        r.blocks("#cfc1a4", 0.4, 0.2, 0.012, np.array(op.rgb("#a8997c"), np.float32), vary=0.05, offset=0.5)
        r.mottle(1.6, 1.0, 0.07)
        r.shade(r.box(0, 0, r.mw, 0.7) * op.ramp(-r.Y, -0.7, 0.0), op.STAIN, 0.5)
        cv.runs(r, 26, 4.0, (0.5, 1.9), op.STAIN, 0.35)
        r.fill("#a8382c", r.box(0, 2.75, r.mw, 2.97))
        r.fill("#d99b2e", r.box(0, 2.99, r.mw, 3.09))
        r.fill("#efe5cd", r.box(0, 4.04, r.mw, 4.26))
        r.shade(r.box(0, 3.97, r.mw, 4.04), op.SOOT, 0.5)

    def tin(r):
        cv.seamed(r, "#8f2f27", every=0.42, stain="#4a1c16")

    def stripes(r):
        r.fill("#efe5cd")
        for x in np.arange(0.0, r.mw, 0.5):
            r.fill("#a8382c", r.box(x, 0, x + 0.25, r.mh))
        r.mottle(0.8, 0.8, 0.06)
    cv.strips(b, 28, {
        "brick": (3.4, 30, lambda r: (op.brick(r, "wall"), cv.runs(r, 14, r.mh, (0.4, 1.8), "#8c857c", 0.3)), "wall", "zero"),
        "buff": (4.28, 30, buff, "painted", "zero"), "siding": (1.4, 30, lambda r: cv.boards(r, "#e9dec4", 0.16, long=6)),
        "lined": (4.4, 26, lambda r: cv.lined(r, "#8a5a34", "#ecdcb8", 1.0, matchboard=True, rail="#a8382c", top=None, skirting="#4a2f1e")),
        "tiled": (3.8, 24, lambda r: (cv.lined(r, "#dfe0d8", "#e4dfd0", 1.9, matchboard=False, rail="#a8382c", top=None, skirting="#6b655a"), r.shade(((r.X % 0.2 < 0.012) | (r.Y % 0.2 < 0.012)) * r.box(0, 0.14, r.mw, 1.88), "#8d897c", 0.6))),
        "floor": (2.4, 28, lambda r: cv.tiles(r, "#a55f3f", "#b56b48", 0.3, dark="#5a3a2c")), "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5)),
        "tin": (2.4, 26, tin), "roof": (2.0, 22, lambda r: cv.felt(r, "#4c4d4f")), "stripes": (0.76, 32, stripes)})
    for q in ("floor", "tin", "stripes"):
        b.paints[q].slide = 0.0

    kw = dict(frame="#8d969b", trim="#efe5cd", warm="#c98f4a", dark="#6a4a30", floor="#8a4e34", sill=0.12, head=0.06, sides=0.06)
    wide = cv.shop_window(b, 3.1, 1.83, diner((0.2, 0.55, 0.85)), cols=3, px=46, name="dining room window", seed=0.3, **kw)
    side = cv.shop_window(b, 2.1, 1.83, diner((0.35,)), cols=2, px=42, name="booth window", seed=1.7, **kw)
    pick = cv.shop_window(b, 1.75, 1.32, hatch, cols=2, px=46, name="pick-up window", seed=2.4, **dict(kw, warm="#d8cfae", dark="#8a8474"))
    win = inner_window(b, 2.1, 1.83, 2, 1, frame="#8d969b", wall="#ecdcb8", px=24, meet=None, seed=1.0, land="#8d8878", name="window inside")
    small = outer_window(b, 1.3, 1.0, 2, 1, "#8d969b", "#a99a7c", px=36, blinds=(0.0, 0.3), seed=2.0, glow=0.6, joints=0, meet=None, name="kitchen window")
    small_in = inner_window(b, 1.3, 1.0, 2, 1, frame="#8d969b", wall="#dfe0d8", px=20, meet=None, seed=3.0, name="kitchen window inside")
    k.update(wide=wide, side=side, pick=pick, win=win, small=small, small_in=small_in)

    r = b.piece(4.9, 0.94, 56, name="roof sign")
    r.fill("#a8382c")
    r.fill("#f2e8cf", r.box(0.07, 0.07, 4.83, 0.87))
    bird(r, 0.55, 0.12, 0.70)
    r.letters("TALL BIRD", 2.80, 0.34, 0.42, "#a8382c", thick=0.24, thin=0.16, gap=0.18, serif=True)
    r.letters("FRIED CHICKEN AND THE REST OF IT", 2.80, 0.15, 0.10, "#26221f", thick=0.2, thin=0.15, gap=0.25, serif=False)
    k["sign"] = r
    r = b.piece(7.42, 0.34, 40, name="porch fascia")
    r.fill("#efe5cd")
    r.fill("#d99b2e", r.box(0.3, 0.05, 7.12, 0.29))
    r.letters("SIT DOWN    CARRY OUT    CARRY MORE OUT", 3.71, 0.10, 0.14, "#5a2a1c", thick=0.22, thin=0.16, gap=0.3, serif=False)
    k["fascia"] = r
    for key, w, t in (("pay", 2.2, "PAY HERE"), ("got", 2.96, "PICK UP HERE")):
        r = b.piece(w, 0.24, 44, name=t.lower() + " sign")
        r.fill("#efe5cd")
        r.letters(t, w / 2, 0.055, 0.13, "#a8382c", thick=0.24, thin=0.18, gap=0.3, serif=False)
        k[key] = r
    r = b.piece(1.56, 2.4, 42, name="pay window")
    r.fill("#a8382c")
    r.raised(0.1, 0.12, 1.46, 0.9, 0.03)
    r.fill("#efe5cd", r.box(0, 2.28, 1.56, 2.4))
    cv.show_window(r, 0.1, 1.08, 1.46, 2.26, hatch, "#8d969b", 2, warm="#d8cfae", dark="#8a8474", seed=0.8)
    r.fill("#c5ccd0", r.box(0, 1.0, 1.56, 1.08))
    k["booth"] = r
    r = b.piece(1.72, 1.16, 60, name="lane menu")
    r.fill("#a8382c")
    menu(r, 0.07, 0.07, 1.65, 1.09, 3, ("BIRD", "BITS", "PIE"))
    k["lane"] = r
    r = b.piece(4.8, 0.9, 44, name="counter menu")
    r.fill("#a8382c")
    menu(r, 0.06, 0.06, 3.84, 0.84, 4, ("A BIRD", "HALF", "BITS", "SIDES"))
    r.fill("#f5ecd2", r.box(3.87, 0.06, 4.74, 0.84))
    bird(r, 4.3, 0.10, 0.70, "#a8382c")
    k["menu"] = r
    r = b.piece(5.24, 1.0, 34, name="counter")
    r.fill("#8a5a34")
    r.fill("#a8382c", r.box(0, 0.72, 5.24, 0.94))
    r.fill("#d99b2e", r.box(0, 0.66, 5.24, 0.72))
    for i in range(6):
        r.raised(0.04 + 0.87 * i, 0.1, 0.85 + 0.87 * i, 0.6, 0.03)
    k["counter"] = r
    r = b.piece(1.75, 0.64, 52, name="warm case")
    r.fill("#c5ccd0")
    r.fill("#e8b45a", r.box(0.04, 0.05, 1.71, 0.58))
    r.light(r.box(0.04, 0.42, 1.71, 0.58), "#fff0b5", 0.7)
    for y in (0.05, 0.31):
        r.fill("#c5ccd0", r.box(0.04, y, 1.71, y + 0.025))
        chicken(r, 0.08, 1.68, y + 0.02, 0.16, 0.10)
    r.light(r.poly([(0.3, 0.05), (0.5, 0.05), (0.8, 0.58), (0.6, 0.58)]), "#ffffff", 0.4)
    k["case"] = r
    r = b.piece(0.68, 0.72, 60, name="drinks machine")
    r.fill("#c5ccd0")
    r.fill("#26221f", r.box(0.05, 0.08, 0.63, 0.44))
    for i, c in enumerate(("#a8382c", "#d99b2e", "#4a7a5a", "#5a3a5a")):
        r.fill(c, r.box(0.07 + 0.14 * i, 0.46, 0.19 + 0.14 * i, 0.66))
        r.fill("#c5ccd0", r.box(0.11 + 0.14 * i, 0.32, 0.15 + 0.14 * i, 0.44))
    k["drinks"] = r
    r = b.piece(0.46, 0.36, 60, name="till")
    r.fill("#33383c")
    r.fill("#a9c9a0", r.box(0.08, 0.24, 0.38, 0.32))
    for i in range(4):
        for j in range(2):
            r.fill("#d8d3c0", r.box(0.07 + 0.09 * i, 0.05 + 0.08 * j, 0.13 + 0.09 * i, 0.10 + 0.08 * j))
    k["till"] = r
    r = b.piece(4.2, 1.16, 36, name="fryers")
    r.fill("#aab2b6")
    r.mottle(0.8, 0.1, 0.08)
    for i in range(4):
        a = 0.05 + 1.03 * i
        r.raised(a, 0.1, a + 0.98, 0.72, 0.025)
        r.fill("#33383c", r.box(a + 0.2, 0.62, a + 0.78, 0.65))
        r.fill("#33383c", r.box(a, 0.78, a + 0.98, 0.9))
        for q in range(3):
            r.fill(("#e8b04a", "#c5ccd0", "#c0432e")[q], r.oval(a + 0.25 + 0.24 * q, 0.84, 0.035, 0.035))
        r.fill("#26221f", r.box(a + 0.1, 0.98, a + 0.88, 1.12))
        chicken(r, a + 0.12, a + 0.86, 0.99, 0.07, 0.1)
    k["fry"] = r
    r = b.piece(1.9, 0.9, 30, name="prep table")
    r.fill("#33383c")
    r.fill("#aab2b6", r.box(0, 0.78, 1.9, 0.9) + r.box(0, 0.22, 1.9, 0.27) + r.box(0.03, 0, 0.09, 0.9) + r.box(1.81, 0, 1.87, 0.9))
    for i in range(4):
        r.fill(("#efe5cd", "#d99b2e", "#efe5cd", "#8a5a34")[i], r.box(0.16 + 0.42 * i, 0.27, 0.5 + 0.42 * i, 0.6))
    k["prep"] = r
    r = b.piece(1.65, 0.76, 34, name="booth table")
    r.fill("#c99c62")
    r.mottle(1.2, 0.1, 0.06)
    for x, y in ((0.12, 0.08), (0.95, 0.34)):
        r.fill("#a8382c", r.box(x, y, x + 0.52, y + 0.34))
        chicken(r, x + 0.06, x + 0.3, y + 0.06, 0.16, 0.09)
        r.fill("#f2ece0", r.oval(x + 0.42, y + 0.18, 0.055, 0.055))
    k["table"] = r
    r = b.piece(1.3, 0.72, 26, name="roof machine")
    r.fill("#8b9399")
    for y in np.arange(0.1, 0.62, 0.07):
        r.fill("#3a4045", r.box(0.1, y, 1.2, y + 0.035))
    r.shade(r.noise(0.5, 0.8) ** 2, op.RUST, 0.35)
    k["vent"] = r
    r = b.piece(1.56, 0.8, 34, name="cupola")
    r.fill("#efe5cd")
    r.fill("#3a2a24", r.box(0.14, 0.24, 1.42, 0.70))
    for y in np.arange(0.27, 0.70, 0.075):
        r.fill("#cfc2a4", r.box(0.16, y, 1.40, y + 0.04))
    k["cupola"] = r
    r = b.piece(1.6, 0.8, 36, name="heap of chicken")
    r.fill("#a8641f")
    for y in np.arange(0.0, 0.8, 0.09):
        chicken(r, 0.0, 1.6, y, 0.07, 0.12)
    k["heap"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#8d969b", "front door", True), ("iron", "#8f2f27", "kitchen door", False)):
        r = b.piece(1.0, 2.35, 34, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "frame", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1978), [(X0 + 0.1, X1 - 0.1, 0.0, CK + 0.02, Z0 + 0.1, Z1 - 0.1), (XM - 0.05, X1 - 0.1, CK, CD + 0.02, ZM - 0.2, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "floor")
    b.pad(-0.31, 6.91, Z1, 9.9, "concrete")
    b.pad(0.95, 4.05, Z0 - 1.04, Z0, "concrete", edge="kerb")
    b.pad(-4.27, -2.23, Z0 - 1.0, Z0, "concrete", edge="kerb")
    b.skirt(X0, X1, Z0, Z1, "kerb", up=0.0, down=0.44, out=0.0)
    b.skirt(-0.31, 6.91, Z1, 9.9, "kerb", up=0.04, down=0.44, out=0.0, sides="sew")

    # --- the dining room's brick, the kitchen's block ---
    f, s = (k["wide"], k["win"]), (k["side"], k["win"])
    door = (1.85, 1.7, 0.0, 2.35)
    old.wall(b, "x", Z1 - T / 2, XM, X1, HIGH, "brick", [door, (0.15, 1.2, 0.72, 2.55) + s, (4.75, 3.1, 0.72, 2.55) + f], line="lined", out=1, t=T)
    old.wall(b, "z", X1 - T / 2, ZM, Z1, HIGH, "brick", [(0.65, 2.1, 0.72, 2.55) + s, (3.55, 2.1, 0.72, 2.55) + s, (6.35, 1.8, 0.72, 2.55) + s], line="lined", out=1, t=T)
    old.wall(b, "x", Z1 - T / 2, X0, XM, PAR, "buff", [(-2.8, 1.6, 1.05, 2.45, k["small"], k["win"])], line="lined", out=1, t=T, line_top=CK)
    old.wall(b, "z", X1 - T / 2, Z0, ZM, PAR, "buff", [(-4.6, 1.3, 1.35, 2.35, k["small"], k["small_in"])], line="tiled", out=1, t=T, line_top=CK)
    rear = (2.45, 1.25, 0.0, 2.25)
    old.wall(b, "x", Z0 + T / 2, X0, X1, PAR, "buff", [rear, (-1.9, 1.2, 1.4, 2.35, k["small"], k["small_in"])], line="tiled", out=-1, t=T, line_top=CK)
    old.wall(b, "z", X0 + T / 2, Z0, -1.35, PAR, "buff", line="tiled", out=-1, t=T, line_top=CK)
    old.wall(b, "z", X0 + T / 2, -1.35, Z1, PAR, "buff", [(3.15, 1.75, 1.0, 2.32, k["pick"], k["win"])], line="lined", out=-1, t=T, line_top=CK)
    old.door(b, "x", Z1 - T / 2, 1, door, m, leaves=2, t=T)
    old.door(b, "x", Z0 + T / 2, -1, rear, m, leaf="iron", t=T)
    old.wall(b, "x", -1.35, X0 + T, X1 - T, CK, "lined", [(2.22, 2.15, 0.0, 2.55)], line="tiled", out=1, t=0.2)
    b.casing("x", -1.35, (2.22, 2.15, 0.0, 2.55), 1, "red", t=0.2)
    b.rect("s", XM, X1 - T, CK, CD, -1.25, "plaster")
    b.rect("e", -1.25, Z1 - T, CK, CD, XM, "plaster")
    b.rect("d", XM, X1 - T, -1.25, Z1 - T, CD, "plaster")
    b.rect("d", X0 + T, XM, -1.25, Z1 - T, CK, "plaster")
    b.rect("d", X0 + T, X1 - T, Z0 + T, -1.45, CK, "plaster")

    # --- the flat roof, and what stands on it ---
    b.rect("u", X0 + T, XM, ZM, Z1 - T, LOW, "roof")
    b.rect("u", X0 + T, X1 - T, Z0 + T, ZM, LOW, "roof")
    b.hit(((X0 + XM) / 2, LOW - 0.1, (ZM + Z1) / 2), (XM - X0, 0.2, Z1 - ZM))
    b.hit(((X0 + X1) / 2, LOW - 0.1, (Z0 + ZM) / 2), (X1 - X0, 0.2, ZM - Z0))
    for way, a, c, at in (("e", Z0 + T, Z1 - T, X0 + T), ("s", X0 + T, X1 - T, Z0 + T), ("w", Z0 + T, ZM, X1 - T), ("n", X0 + T, XM, Z1 - T)):
        b.rect(way, a, c, LOW, PAR, at, "cream")
    for x0, x1, z0, z1 in ((X0, X0 + T, Z0, Z1), (X0 + T, X1, Z0, Z0 + T), (X1 - T, X1, Z0 + T, ZM), (X0 + T, XM, Z1 - T, Z1)):
        b.rect("u", x0, x1, z0, z1, PAR, "cream")
    b.rect("w", ZM, Z1, LOW, HIGH, XM, "brick")
    b.rect("n", XM, X1, LOW, HIGH, ZM, "brick")
    b.hit((XM + 0.14, 4.33, 3.5), (T, 0.56, 9.4))
    b.hit((RX, 4.33, ZM + 0.14), (7.6, 0.56, T))
    for x, z in ((-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)):
        b.block((BX + x, LOW + 0.41, BZ + z), (0.12, 0.82, 0.12), "iron", solid=True, sides="nsew")
    b.block((BX, LOW + 0.86, BZ), (1.74, 0.1, 1.74), "iron", solid=True, sides="nsewud")
    y0 = LOW + 0.91
    ring = lambda y, r, i, n=12: (BX + r * math.cos(math.tau * i / n), y, BZ + r * math.sin(math.tau * i / n))
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        b.poly([ring(y0, 0.74, i), ring(y0, 0.74, i + 1), ring(y0 + 1.9, 1.06, i + 1), ring(y0 + 1.9, 1.06, i)], ("cream", "gold")[i % 2], look=(math.cos(a), -0.1, math.sin(a)))
        b.poly([ring(y0 + 1.88, 1.14, i), ring(y0 + 1.88, 1.14, i + 1), ring(y0 + 2.08, 1.14, i + 1), ring(y0 + 2.08, 1.14, i)], "red", look=(math.cos(a), 0, math.sin(a)))
    b.poly([ring(y0 + 1.88, 1.14, i) for i in range(12)], "red", look=(0, -1, 0))
    b.poly([ring(y0 + 2.08, 1.14, i) for i in range(12)], "cream", look=(0, 1, 0))
    for i in range(8):
        p, q = ring(y0 + 2.08, 1.0, i, 8), ring(y0 + 2.08, 1.0, i + 1, 8)
        r_, s_ = ring(y0 + 2.36, 0.6, i, 8), ring(y0 + 2.36, 0.6, i + 1, 8)
        u = k["heap"].uv(0.0, 0.0, 0.8, 0.5)
        b.picture([q, p, r_, s_], u)
    b.picture([ring(y0 + 2.36, 0.6, i, 4) for i in (3, 2, 1, 0)], k["heap"].uv(0.0, 0.0, 0.8, 0.8))
    b.hit((BX, y0 + 1.1, BZ), (1.6, 2.2, 1.6))
    b.block((-2.45, 4.62, -3.6), (1.35, 1.1, 1.85), "steel", solid=True, pics={"w": k["vent"], "s": k["vent"], "n": k["vent"], "e": k["vent"]})
    b.turned(-2.45, -3.6, [(5.17, 0.42), (5.7, 0.42), (5.7, 0.62), (5.88, 0.62)], ("steel", "iron", "iron"), n=8)
    b.block((3.4, 4.49, -5.1), (1.65, 0.84, 1.35), "steel", solid=True, pics={"s": k["vent"], "n": k["vent"], "e": k["vent"], "w": k["vent"]})

    # --- the barn roof, the sign, the cupola ---
    zs, zn = Z1 + EO, ZM - EO
    st = dict(under="cream", edge="cream", thick=0.14)
    b.slope([(X1 + EO, EY, zs), (X1 + EO, EY, zn), (RX, RY, zn), (RX, RY, zs)], "tin", edges=(0, 1, 3), **st)
    b.slope([(XM - EO, EY, zn), (XM - EO, EY, zs), (RX, RY, zs), (RX, RY, zn)], "tin", edges=(0, 1, 3), **st)
    for z, w in ((Z1, 1), (ZM, -1)):
        b.poly([(XM, HIGH, z), (X1, HIGH, z), (RX, RY - 0.13, z)], "siding", look=(0, 0, w))
    b.block((RX, 5.17, zs + 0.12), (4.9, 0.94, 0.14), "red", pics={"s": k["sign"]}, sides="nsewud")
    for w in "nsew":
        a, at = {"n": (RX, 3.2 - 0.78), "s": (RX, 3.2 + 0.78), "e": (3.2, RX + 0.78), "w": (3.2, RX - 0.78)}[w]
        b.show(w, a - 0.78, a + 0.78, 5.56, 6.36, at, k["cupola"])
    q = [(RX - 0.94, 6.34, 4.14), (RX + 0.94, 6.34, 4.14), (RX + 0.94, 6.34, 2.26), (RX - 0.94, 6.34, 2.26)]
    for i, w in enumerate(((0, 1, 1), (1, 1, 0), (0, 1, -1), (-1, 1, 0))):
        b.poly([q[i], q[(i + 1) % 4], (RX, 7.0, 3.2)], "tin", look=w)
    b.poly(q, "cream", look=(0, -1, 0))
    b.hit((RX, 6.1, 3.2), (1.6, 1.2, 1.6))

    # --- the porch, the awnings, the hood behind ---
    b.slope([(-0.38, 3.18, 9.9), (6.98, 3.18, 9.9), (6.98, 3.54, Z1), (-0.38, 3.54, Z1)], "tin", under="cream", edge="cream", thick=0.16, edges=(1, 3))
    b.block((3.3, 3.14, 9.94), (7.42, 0.34, 0.08), "cream", pics={"s": k["fascia"]}, sides="nsewud")
    for x in (-0.15, 3.85, 6.65):
        b.block((x, 1.72, 9.72), (0.18, 2.6, 0.18), "gold", sides="nsew")
        b.block((x, 0.24, 9.72), (0.3, 0.42, 0.3), "brick", sides="nsewu")
        b.hit((x, 1.52, 9.72), (0.24, 3.0, 0.24))
    for z, w in ((0.65, 2.1), (3.55, 2.1), (6.35, 1.8)):
        h = w / 2 + 0.12
        b.slope([(X1 + 0.64, 2.42, z + h), (X1 + 0.64, 2.42, z - h), (X1, 2.8, z - h), (X1, 2.8, z + h)], "stripes", under="cream", edge="cream", thick=0.1, edges=(0, 1, 3))
    b.slope([(1.62, 2.42, Z0 - 0.78), (3.28, 2.42, Z0 - 0.78), (3.28, 2.62, Z0), (1.62, 2.62, Z0)], "steel", under="iron", edge="steel", thick=0.07, edges=(0, 1, 3))

    # --- the lane: pay, pick up, the menu and the box that talks back ---
    b.block((X0 - 0.2, 1.2, -3.1), (0.4, 2.4, 1.56), "red", solid=True, pics={"w": k["booth"]}, sides="nswu")
    b.block((X0 - 0.17, 0.98, 3.15), (0.36, 0.1, 1.92), "steel", solid=True, sides="nswud")
    for z, w, key, x in ((-3.1, 2.15, "pay", 1.1), (3.15, 2.9, "got", 1.25)):
        b.slope([(X0 - x, 3.33, z - w / 2), (X0 - x, 3.33, z + w / 2), (X0, 3.56, z + w / 2), (X0, 3.56, z - w / 2)], "tin", under="cream", edge="cream", thick=0.14, edges=(1, 3))
        b.block((X0 - x - 0.04, 3.26, z), (0.08, 0.24, w + 0.06), "cream", pics={"w": k[key]}, sides="nsewud")
    mx, mz = X0 - 0.78, -6.35
    b.pad(mx - 0.38, mx + 0.38, mz - 0.65, mz + 1.65, "concrete", edge="kerb")
    b.block((mx, 0.5, mz), (0.2, 1.0, 0.2), "red", solid=True, sides="nsew")
    b.block((mx - 0.04, 1.55, mz), (0.22, 1.16, 1.72), "red", solid=True, pics={"w": k["lane"]}, sides="nsewd")
    b.slope([(mx - 0.48, 2.14, mz - 0.92), (mx - 0.48, 2.14, mz + 0.92), (mx + 0.1, 2.26, mz + 0.92), (mx + 0.1, 2.26, mz - 0.92)], "gold", under="cream", edge="gold", thick=0.09)
    b.block((mx, 0.55, mz + 1.35), (0.14, 1.02, 0.14), "iron", solid=True, sides="nsew")
    b.block((mx - 0.04, 1.23, mz + 1.35), (0.24, 0.36, 0.3), "red", solid=True, pics={"w": k["vent"]}, sides="nsewud")
    for x in (-3.72, -2.82):
        b.turned(x, Z0 - 0.52, [(0.04, 0.3), (0.95, 0.3)], ("drum",), n=8, solid=0.8)
    b.block((5.4, 1.55, Z0 - 0.07), (0.48, 0.64, 0.14), "steel", sides="newud")
    b.block((5.4, 2.8, Z0 - 0.05), (0.08, 1.9, 0.08), "steel", sides="new")

    # --- the counter, the kitchen, the booths ---
    b.show("s", -4.0, 0.8, 2.62, 3.52, -1.25 + 0.04, k["menu"])
    b.block((-1.58, 0.54, 0.55), (5.24, 1.0, 0.76), "red", solid=True, pics={"s": k["counter"], "n": k["counter"]}, sides="nsew")
    b.block((-1.58, 1.07, 0.55), (5.34, 0.06, 0.86), "top", sides="nsewud")
    b.block((-0.15, 1.42, 0.52), (1.75, 0.64, 0.64), "steel", solid=True, pics={"s": k["case"], "n": k["case"]}, sides="nsewu")
    b.block((-2.35, 1.28, 0.55), (0.46, 0.36, 0.42), "iron", solid=True, pics={"n": k["till"]}, sides="nsewu")
    b.block((-3.65, 1.46, 0.45), (0.68, 0.72, 0.54), "steel", solid=True, pics={"s": k["drinks"], "n": k["drinks"]}, sides="nsewu")
    b.block((-4.07, 0.62, -4.3), (1.1, 1.16, 4.2), "steel", solid=True, pics={"e": k["fry"]}, sides="nseu")
    b.block((-0.65, 0.49, -4.6), (1.9, 0.9, 1.1), "steel", solid=True, pics={"s": k["prep"], "n": k["prep"]}, sides="nsewu")
    for z in (0.65, 3.55, 6.35):
        b.block((5.78, 0.76, z), (1.65, 0.06, 0.76), "oak", solid=True, pics={"u": k["table"]}, sides="nswud")
        b.block((5.9, 0.38, z), (0.9, 0.7, 0.08), "iron", solid=True, sides="nsw")
        for s_ in (-1, 1):
            b.block((5.78, 0.26, z + s_ * 0.80), (1.65, 0.44, 0.5), "vinyl", solid=True, sides="nswu")
            b.block((5.78, 0.88, z + s_ * 0.98), (1.65, 0.8, 0.14), "vinyl", solid=True, sides="nswu")
    for x, y, z in ((2.65, CD, 2.2), (2.65, CD, 5.6), (-2.4, CK, 3.6), (0.8, CK, -4.6)):
        b.block((x, y - 0.05, z), (2.1, 0.1, 0.26), "lamp", sides="nsewd")

    notes = ("Oxgate's drive-through chicken shop, 1978: 15.6 x 19.6 m, a barn roof of 5.97 m over the dining room and a bucket to 7.4 m on "
             "the kitchen. Step-free double doors 1.70 x 2.35 m under a porch, a kitchen door behind; booths, a counter and a kitchen to walk "
             "through; a pay window, a pick-up window and a lane menu on the west side. One image, 1024 across, painted by the script; the "
             "brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, PAR, Z0, Z1, "nw", proud=0.45)
        f.poly([(X0, 0, Z1), (XM, 0, Z1), (XM, PAR, Z1), (X0, PAR, Z1)], (0, 0, 1), proud=0.3)
        f.poly([(X1, 0, Z0), (X1, 0, ZM), (X1, PAR, ZM), (X1, PAR, Z0)], (1, 0, 0), proud=0.3)
        f.box(XM, X1, 0, HIGH, ZM, Z1, "se", proud=0.1, deep=0.3)
        f.box(XM, X1, PAR, HIGH, ZM, Z1, "nw", proud=0.1, deep=0.3)
        f.poly([(X0, PAR, Z1), (XM, PAR, Z1), (XM, PAR, ZM), (X0, PAR, ZM)], (0, 1, 0), proud=0.05, deep=0.4)
        f.poly([(X0, PAR, ZM), (X1, PAR, ZM), (X1, PAR, Z0), (X0, PAR, Z0)], (0, 1, 0), proud=0.05, deep=0.4)
        f.poly([(X1 + EO, EY, zs), (X1 + EO, EY, zn), (RX, RY, zn), (RX, RY, zs)], (1, 1, 0), proud=0.05, deep=0.1)
        f.poly([(XM - EO, EY, zn), (XM - EO, EY, zs), (RX, RY, zs), (RX, RY, zn)], (-1, 1, 0), proud=0.05, deep=0.1)
        for z, w in ((Z1, 1), (ZM, -1)):
            f.poly([(XM, HIGH, z), (X1, HIGH, z), (RX, RY - 0.05, z)], (0, 0, w), proud=0.12)
        f.poly([(0.65, 4.7, zs + 0.19), (5.55, 4.7, zs + 0.19), (5.55, 5.64, zs + 0.19), (0.65, 5.64, zs + 0.19)], (0, 0, 1), proud=0.2, deep=0.05)
        f.box(RX - 0.78, RX + 0.78, 5.56, 6.36, 2.42, 3.98, "nsew", proud=0.1, deep=0.1)
        for i, w in enumerate(((0, 1, 1), (1, 1, 0), (0, 1, -1), (-1, 1, 0))):
            f.poly([q[i], q[(i + 1) % 4], (RX, 7.0, 3.2)], w, proud=0.2, deep=0.1)
        for w, y in ((1, 3.54), (-1, 3.54)):
            f.poly([(-0.38, 3.0, 9.98), (6.98, 3.0, 9.98), (6.98, y, Z1), (-0.38, y, Z1)], (0, w, 0.1 * w), proud=0.3, deep=0.3)
        f.poly([(-0.41, 2.97, 9.98), (7.01, 2.97, 9.98), (7.01, 3.31, 9.98), (-0.41, 3.31, 9.98)], (0, 0, 1), proud=0.2, deep=0.05)
        g = lambda y, r, i: (BX + r * math.cos(math.tau * (i + 0.5) / 6), y, BZ + r * math.sin(math.tau * (i + 0.5) / 6))
        for i in range(6):
            a = math.tau * (i + 1) / 6
            f.poly([g(y0 - 0.9, 0.78, i), g(y0 - 0.9, 0.78, i + 1), g(y0 + 2.08, 1.16, i + 1), g(y0 + 2.08, 1.16, i)], (math.cos(a), 0, math.sin(a)), proud=0.3, deep=0.6)
            f.poly([g(y0 + 2.08, 1.16, i), g(y0 + 2.08, 1.16, i + 1), (BX, y0 + 2.4, BZ)], (math.cos(a), 2, math.sin(a)), proud=0.3, deep=0.3)
        for z, w, x in ((-3.1, 2.15, 1.18), (3.15, 2.9, 1.33)):
            for v in (1, -1):
                f.poly([(X0 - x, 3.2, z - w / 2), (X0 - x, 3.2, z + w / 2), (X0, 3.56, z + w / 2), (X0, 3.56, z - w / 2)], (-0.1 * v, v, 0), proud=0.3, deep=0.3)
    b.finish(notes, tints={"wall": "#9c4334"}, shots=(("front", 325, 14, 0.9), ("back", 215, 18, 0.9)), middle=(0.5, 3.0, 0.5), far=far,
             eyes=((2.0, 1.7, 20.0, 355), (-14.0, 1.7, -1.0, 90), (1.8, 1.7, 7.2, 335), (0.5, 1.7, 3.2, 100), (2.2, 1.7, -2.2, 300), (-10.5, 1.7, -8.5, 60), (14.0, 1.7, 12.0, 305), (2.4, 1.7, -7.5, 185)))


if __name__ == "__main__":
    build()
