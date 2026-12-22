"""Oxgate: the bar on Main Street East, painted (`oxgate_main_bar`).

    python3 art/build.py oxgate_main_bar

The Second Shift, 1936: dark clinker brick, burgundy tiles to the sill, leaded amber glass, a taller front over the bar
than over the door, and a porch cut into the corner to stand in when it rains. Inside: a mahogany bar down one side,
two booths and a jukebox down the other, and a clear way through to the yard, the vent and the bins.

Walls, porch, signs, bar, stools, booths, duct and bins are shapes. Leaded glass, tiles, bottles, the mill's
photographs and lettering are paint.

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

NAME = "oxgate_main_bar"
X0, XM, X1, Z0, ZV, Z1, T = -5.6, -1.85, 5.55, -6.5, 4.65, 5.85, 0.28     # west wall, the porch's east, east wall; rear, the door, the front
ROOF, LOW, HIGH, CEIL, SOF = 4.09, 4.41, 5.05, 3.83, 3.14                 # the roof, its edge, the tall front, the ceiling, the porch's

PLAIN = {
    "burgundy": "#73222a", "cream": "#e9dfc8", "mahogany": "#4f2a1c", "brass": "#c79c3e", "chrome": "#b8c0c6", "iron": "#2a2c30", "steel": "#868f97", "vinyl": "#8f2a2c", "plaster": "#c9b48a",
    "lamp": "#ffe2a0", "reveal": "#4a2a22", "frame": "#73222a", "kerb": "#8b877f", "bin": "#33573f",
}
AMBER = ("#e0a43a", "#d98a2e", "#e8c060", "#c9702c", "#efd58a")


def bottles(r, x0, x1, y, h, step=0.1):
    for x in np.arange(x0 + step / 2, x1 - step / 3, step):
        if r.rng.random() < 0.92:
            c = ("#5a3a1c", "#2f5a3a", "#c98a2c", "#8c3f2a", "#d9d2b4", "#3a4a5a")[int(r.rng.integers(6))]
            t = h * r.rng.uniform(0.75, 1.0)
            r.fill(c, r.box(x - 0.033, y, x + 0.033, y + t * 0.62) + r.box(x - 0.012, y, x + 0.012, y + t))
            r.fill("#e9dfc0", r.box(x - 0.03, y + t * 0.16, x + 0.03, y + t * 0.42))


def snug(word):
    def inside(r, x0, y0, x1, y1):
        """The bar through its glass: a lit shelf, two backs and a hat, and amber leading to elbow height with a word in it."""
        r.fill("#5a3018", r.box(x0, y0, x1, y1), 0.7)
        r.fill("#d99a3a", r.box(x0, y0 + 0.72, x1, y1 - 0.14), 0.6)
        r.fill("#4f2a1c", r.box(x0, y0 + 1.02, x1, y0 + 1.05))
        bottles(r, x0, x1, y0 + 1.05, 0.32)
        for q, c, hat in ((0.24, "#3f4a5a", True), (0.40, "#5a4a34", False), (0.80, "#4a5a48", False)):
            x = x0 + (x1 - x0) * q
            r.fill(c, r.oval(x, y0 + 0.62, 0.2, 0.26))
            r.fill("#a9805f", r.oval(x, y0 + 0.93, 0.075, 0.095))
            r.fill("#2f241c", r.oval(x, y0 + 0.99, 0.08, 0.06))
            if hat:
                r.fill("#6a5a3a", r.oval(x, y0 + 1.00, 0.16, 0.028) + r.box(x - 0.08, y0 + 1.0, x + 0.08, y0 + 1.09))
        cv.lamp_in(r, (x0 + x1) / 2, y1 - 0.2, y1, shade_="#73222a")
        cv.stained(r, x0, y0, x1, y0 + 0.62, int((x1 - x0) / 0.2), 3, AMBER, "#8c3a2a")
        r.fill("#efd58a", r.box((x0 + x1) / 2 - 0.105 * len(word) - 0.06, y0 + 0.17, (x0 + x1) / 2 + 0.105 * len(word) + 0.06, y0 + 0.45))
        r.letters(word, (x0 + x1) / 2, y0 + 0.21, 0.20, "#5a1a20", thick=0.24, thin=0.14, gap=0.22, serif=True)
    return inside


def paint(b):
    k = {}

    def clinker(r):
        op.brick(r, "wall")
        r.shade((r.noise(0.22, 0.09) > 0.62) * 1.0, "#2a201e", 0.5)
        cv.runs(r, 16, r.mh, (0.4, 2.0), "#3a302c", 0.35)

    def tiled(r):
        cv.tiles(r, "#73222a", "#7d2830", 0.22, dark="#3a1216")
        r.fill("#c79c3e", r.box(0, 0.80, r.mw, 0.83))
        r.light(r.noise(0.9, 0.3) ** 2, "#ffffff", 0.18)
        r.shade(r.box(0, 0, r.mw, 0.25) * op.ramp(-r.Y, -0.25, 0.0), op.STAIN, 0.7)
    cv.strips(b, 24, {
        "brick": (5.1, 32, clinker, "wall", "zero"), "base": (0.88, 34, tiled, "painted", "zero"), "cedar": (3.2, 28, lambda r: cv.boards(r, "#80522f", 0.16, upright=True), "painted", "zero"),
        "lined": (3.84, 26, lambda r: cv.lined(r, "#4f2a1c", "#a8784a", 1.15, matchboard=True, rail="#c79c3e", top=None, skirting="#2a1610")),
        "boards": (1.8, 28, lambda r: cv.boards(r, "#6b482c", 0.11)), "tiles": (1.2, 32, lambda r: cv.tiles(r, "#d8cdb2", "#73222a", 0.2)), "concrete": (1.5, 22, lambda r: cv.ground(r, "#96928a", joint=1.5)),
        "slats": (1.2, 28, lambda r: cv.boards(r, "#8a6340", 0.14, upright=True), "painted", "zero"), "roof": (2.0, 22, lambda r: cv.felt(r, "#4a4c50"))})
    b.paints["tiles"].slide = 0.0

    kw = dict(trim="#e9dfc8", warm="#8a4f24", dark="#3a2014", sill=0.12, head=0.09, sides=0.08)
    k["w1"] = cv.shop_window(b, 2.05, 1.56, snug("ALES"), "#73222a", 2, px=50, name="ales window", seed=0.3, **kw)
    k["w2"] = cv.shop_window(b, 2.55, 1.56, snug("SPIRITS"), "#73222a", 3, px=50, name="spirits window", seed=1.4, **kw)
    r = b.piece(1.6, 1.16, 44, name="leaded window")
    r.fill("#e9dfc8")
    r.fill("#73222a", r.box(0.06, 0.09, 1.54, 1.10))
    cv.stained(r, 0.10, 0.13, 1.50, 1.06, 7, 5, AMBER, "#8c3a2a")
    r.fill("#73222a", r.box(0.78, 0.13, 0.82, 1.06))
    r.shade(r.box(0.10, 0.96, 1.50, 1.06), op.NIGHT, 0.4)
    k["lead"] = cv.Picture(r, 1.48, 1.01, (0.06, 0.09, 0.06, 0.06))
    r = b.piece(2.4, 1.56, 30, name="leaded window inside")
    r.fill("#4f2a1c")
    r.fill("#a9bcc4", r.box(0.07, 0.07, 2.33, 1.49))
    r.fill("#8d8a78", r.box(0.07, 0.62, 2.33, 0.95))
    cv.stained(r, 0.07, 0.07, 2.33, 0.68, 11, 3, ("#f0bc5a", "#eaa84a", "#f4d58a", "#dc8c40", "#f7e4ac"), "#b05a40")
    r.fill("#4f2a1c", r.box(1.17, 0.07, 1.23, 1.49))
    k["in"] = cv.Picture(r, 2.4, 1.56)

    r = b.piece(6.5, 0.92, 54, name="fascia")
    r.fill("#73222a")
    r.fill("#c79c3e", r.box(0.06, 0.06, 6.44, 0.08) + r.box(0.06, 0.84, 6.44, 0.86))
    r.letters("THE SECOND SHIFT", 3.25, 0.34, 0.40, "#efe2c0", thick=0.24, thin=0.15, gap=0.2, serif=True)
    r.letters("OPEN WHEN THE MILL IS NOT", 3.25, 0.14, 0.11, "#c79c3e", thick=0.2, thin=0.15, gap=0.35, serif=False)
    r.mottle(1.0, 0.4, 0.06)
    k["sign"] = r
    r = b.piece(0.42, 1.56, 60, name="hanging sign")
    r.fill("#73222a")
    r.fill("#efe2c0", r.box(0.04, 0.04, 0.38, 1.52))
    for i, c in enumerate("BAR"):
        r.letters(c, 0.21, 1.10 - 0.42 * i, 0.30, "#73222a", thick=0.26, thin=0.16, gap=0.2, serif=True)
    r.fill("#c79c3e", r.box(0.08, 0.10, 0.34, 0.13))
    k["blade"] = r

    r = b.piece(5.9, 1.04, 32, name="bar front")
    r.fill("#4f2a1c")
    for i in range(7):
        r.raised(0.05 + 0.835 * i, 0.2, 0.82 + 0.835 * i, 0.94, 0.035)
    r.fill("#c79c3e", r.box(0, 0.13, 5.9, 0.17))
    k["bar"] = r
    r = b.piece(5.2, 2.6, 36, name="back bar")
    r.fill("#4f2a1c")
    for i in range(6):
        r.raised(0.05 + 0.86 * i, 0.08, 0.88 + 0.86 * i, 0.86, 0.03)
    for i in range(3):
        a = 0.12 + 1.68 * i
        r.fill("#6a5a48", r.box(a, 1.05, a + 1.6, 2.3) + r.oval(a + 0.8, 2.28, 0.8, 0.22))
        r.fill("#e0a43a", r.box(a, 1.05, a + 1.6, 2.3), 0.45)
        for y in (1.06, 1.5, 1.92):
            r.fill("#3a1f14", r.box(a, y - 0.035, a + 1.6, y))
            bottles(r, a + 0.02, a + 1.58, y, 0.34, 0.1)
    r.fill("#c79c3e", r.box(0, 0.94, 5.2, 0.98))
    k["back"] = r
    r = b.piece(0.88, 1.44, 56, name="jukebox")
    r.fill("#4f2a1c")
    r.fill("#c79c3e", r.box(0.07, 0.08, 0.81, 1.36))
    r.fill("#2f5a58", r.box(0.11, 0.12, 0.77, 1.32))
    r.fill("#efe2c0", r.box(0.16, 0.80, 0.72, 1.26))
    for i in range(6):
        r.fill("#73222a", r.box(0.19, 0.84 + 0.068 * i, 0.42, 0.87 + 0.068 * i) + r.box(0.46, 0.84 + 0.068 * i, 0.69, 0.87 + 0.068 * i))
    for i in range(6):
        r.fill("#c79c3e", r.box(0.16 + 0.095 * i, 0.18, 0.20 + 0.095 * i, 0.70))
    k["juke"] = r
    r = b.piece(4.2, 1.0, 38, name="photographs of the mill")
    r.fill("#a8784a")
    for i, (x, w) in enumerate(((0.05, 0.9), (1.1, 0.6), (1.85, 1.2), (3.2, 0.9))):
        h = (0.7, 0.8, 0.85, 0.65)[i]
        y = 0.08
        r.fill("#2a1610", r.box(x, y, x + w, y + h))
        r.fill("#e4d8b8", r.box(x + 0.04, y + 0.04, x + w - 0.04, y + h - 0.04))
        r.fill("#8a7a5c", r.box(x + 0.09, y + 0.09, x + w - 0.09, y + h - 0.09))
        r.fill("#5a4c38", r.box(x + 0.09, y + 0.09, x + w - 0.09, y + 0.3))
        for q in np.arange(x + 0.16, x + w - 0.14, 0.11):
            r.fill("#3a3024", r.box(q - 0.035, y + 0.14, q + 0.035, y + 0.32) + r.oval(q, y + 0.36, 0.03, 0.04))
        if i in (0, 2):
            r.fill("#3a3024", r.box(x + w * 0.6, y + 0.3, x + w * 0.6 + 0.05, y + h - 0.12))
    k["photos"] = r
    r = b.piece(1.42, 0.68, 30, name="booth table")
    r.fill("#8a5a34")
    r.mottle(1.2, 0.1, 0.06)
    for x, y in ((0.35, 0.2), (1.0, 0.45), (0.7, 0.25)):
        r.shade(r.oval(x, y, 0.06, 0.06) * (1 - r.oval(x, y, 0.045, 0.045)), op.STAIN, 0.6)
    k["table"] = r
    r = b.piece(1.25, 0.74, 28, name="roof machine")
    r.fill("#868f97")
    for y in np.arange(0.1, 0.62, 0.07):
        r.fill("#3f474d", r.box(0.1, y, 1.15, y + 0.035))
    r.shade(r.noise(0.5, 0.8) ** 2, op.RUST, 0.3)
    k["vent"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#4f2a1c", "bar door", True), ("iron", "#73222a", "yard door", False)):
        r = b.piece(1.0, 2.3, 34, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "brass", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1936), [(X0 + 0.1, X1 - 0.1, 0.0, CEIL + 0.02, Z0 + 0.1, ZV - 0.1), (XM - 0.1, X1 - 0.1, 0.0, CEIL + 0.02, ZV - 0.3, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m
    xw, xc = X0 + T, XM - T                                                    # the porch, between its two cheeks

    # --- the ground ---
    b.pad(X0, X1, Z0, ZV, "boards")
    b.pad(XM, X1, ZV, Z1, "boards")
    b.pad(X0, XM, ZV, Z1, "tiles")
    b.pad(-2.2, 4.9, Z0 - 1.08, Z0, "concrete", edge="kerb")
    b.skirt(X0, X1, Z0, Z1, "kerb", down=0.44, out=0.0)

    # --- the front: the tall half over the bar, the low half over the porch ---
    inn = k["in"]
    old.wall(b, "x", Z1 - T / 2, XM, X1, HIGH, "brick", [(0.05, 2.05, 0.92, 2.48, k["w1"], inn), (3.15, 2.55, 0.92, 2.48, k["w2"], inn)], line="lined", out=1, t=T, line_top=CEIL)
    b.rect("s", xc, XM, 0.0, HIGH, Z1, "brick")
    b.rect("s", X0, xw, 0.0, LOW, Z1, "brick")
    b.rect("s", xw, xc, SOF, LOW, Z1, "brick")
    b.rect("e", ZV, Z1, 0.04, SOF, xw, "brick")
    b.rect("w", ZV, Z1, 0.04, SOF, xc, "brick")
    b.rect("d", xw, xc, ZV, Z1, SOF, "cream")
    b.rect("w", Z1 - T, Z1, LOW, HIGH, xc, "brick")
    b.rect("e", Z1 - T, Z1, LOW, HIGH, X1, "brick")
    b.rect("n", xc, X1, ROOF, HIGH, Z1 - T, "brick")
    b.rect("n", xw, xc, ROOF, LOW, Z1 - T, "brick")
    b.hit(((xc + XM) / 2, HIGH / 2, (ZV - T + Z1) / 2), (T, HIGH, Z1 - ZV + T))
    b.hit(((X0 + XM) / 2, (SOF + LOW) / 2, (ZV + Z1) / 2), (XM - X0, LOW - SOF, Z1 - ZV))
    b.hit(((X0 + xw) / 2, LOW / 2, (ZV + Z1) / 2), (T, LOW, Z1 - ZV))
    b.rect("e", ZV - T, Z1 - T, 0.04, CEIL, XM, "lined")
    b.rect("n", xc, XM, 0.04, CEIL, ZV - T, "lined")
    for side, a, c, at in (("s", xc, X1, Z1 + 0.04), ("s", X0, xw, Z1 + 0.04), ("w", ZV, Z1, xc - 0.04), ("e", ZV, Z1, xw + 0.04)):
        b.rect(side, a, c, 0.04, 0.88, at, "base", base=0.0)
    door = (-3.72, 1.42, 0.0, 2.3)
    old.wall(b, "x", ZV - T / 2, xw, xc, CEIL, "cedar", [door], line="lined", out=1, t=T)
    old.door(b, "x", ZV - T / 2, 1, door, m, t=T, hinge=-1)
    b.block((-3.72, SOF - 0.04, 5.25), (0.9, 0.08, 0.28), "lamp", sides="nsewd")

    # --- the sides, the back, the roof ---
    lead = lambda u, w, y0, y1: (u, w, y0, y1, k["lead"], k["lead"])
    back = (-1.25, 1.25, 0.0, 2.24)
    old.wall(b, "z", X0 + T / 2, Z0, ZV, LOW, "brick", line="lined", out=-1, t=T, line_top=CEIL)
    b.rect("w", ZV, Z1, 0.0, LOW, X0, "brick")
    old.wall(b, "z", X1 - T / 2, Z0, Z1, LOW, "brick", [(0.2, 1.5, 1.45, 2.45, k["lead"], None)], line="lined", out=1, t=T, line_top=CEIL)
    old.wall(b, "x", Z0 + T / 2, X0, X1, LOW, "brick", [back, lead(-3.8, 1.25, 1.55, 2.38)], line="lined", out=-1, t=T, line_top=CEIL)
    old.door(b, "x", Z0 + T / 2, -1, back, m, leaf="iron", t=T)
    b.rect("d", xw, X1 - T, Z0 + T, ZV - T, CEIL, "plaster")
    b.rect("d", XM, X1 - T, ZV - T, Z1 - T, CEIL, "plaster")
    b.rect("u", xw, X1 - T, Z0 + T, Z1 - T, ROOF, "roof")
    b.hit(((X0 + X1) / 2, ROOF - 0.1, (Z0 + Z1) / 2), (X1 - X0, 0.2, Z1 - Z0))
    for way, a, c, at in (("e", Z0 + T, Z1 - T, xw), ("w", Z0 + T, Z1 - T, X1 - T), ("s", xw, X1 - T, Z0 + T)):
        b.rect(way, a, c, ROOF, LOW, at, "brick")
    for x0, x1, z0, z1 in ((X0, xw, Z0, Z1 - T), (X1 - T, X1, Z0, Z1 - T), (xw, X1 - T, Z0, Z0 + T)):
        b.rect("u", x0, x1, z0, z1, LOW, "cream")
    b.block(((X0 + xc) / 2 - 0.02, LOW + 0.08, Z1 - T / 2), (xc - X0 + 0.04, 0.16, T + 0.1), "cream", solid=True, sides="nswud")
    b.block(((xc + X1) / 2, HIGH + 0.08, Z1 - T / 2), (X1 - xc + 0.1, 0.18, T + 0.1), "cream", solid=True, sides="nsewud")

    # --- the signs ---
    b.block((1.85, 3.78, Z1 + 0.05), (6.5, 0.92, 0.1), "burgundy", pics={"s": k["sign"]}, sides="nsewud")
    b.block((5.93, 3.18, 5.2), (0.42, 1.56, 0.12), "burgundy", solid=True, pics={"s": k["blade"], "n": k["blade"]}, sides="nsewud")
    for y in (2.65, 3.7):
        b.block((5.64, y, 5.2), (0.18, 0.07, 0.07), "iron", sides="nsud")

    # --- the yard: a hood, the duct, barrels, bins behind their screen ---
    b.slope([(-2.06, 2.42, Z0 - 0.72), (-0.44, 2.42, Z0 - 0.72), (-0.44, 2.62, Z0), (-2.06, 2.62, Z0)], "steel", under="iron", edge="steel", thick=0.07, edges=(0, 1, 3))
    b.block((1.15, 3.3, Z0 - 0.2), (0.44, 2.6, 0.38), "steel", solid=True, sides="newud")
    b.block((1.15, 4.8, -6.05), (0.44, 0.4, 1.7), "steel", solid=True, sides="nsewud")
    b.block((1.15, 4.46, -5.0), (0.96, 0.76, 1.25), "steel", solid=True, pics={w: k["vent"] for w in "nsew"})
    b.turned(1.15, -5.0, [(4.84, 0.34), (5.2, 0.34), (5.2, 0.46), (5.32, 0.36)], ("chrome", "steel", "steel"), n=8)
    b.block((-2.55, 4.41, -2.2), (1.5, 0.66, 1.25), "steel", solid=True, pics={w: k["vent"] for w in "nsew"})
    for x in (0.25, 0.78):
        b.turned(x, Z0 - 0.42, [(0.04, 0.21), (0.34, 0.23), (0.64, 0.21)], "chrome", n=8, solid=0.8)
    b.block((3.32, 0.62, Z0 - 1.02), (3.02, 1.16, 0.1), "slats", solid=True, sides="nsewu")
    b.block((4.78, 0.62, Z0 - 0.49), (0.1, 1.16, 0.96), "slats", solid=True, sides="ewu")
    for x, c in ((2.22, "steel"), (2.94, "steel"), (3.66, "bin"), (4.36, "bin")):
        b.turned(x, Z0 - 0.52, [(0.04, 0.25), (0.84, 0.26), (0.84, 0.29), (0.92, 0.24)], (c, "iron", "iron"), n=7, solid=0.8)

    # --- the bar ---
    b.block((3.15, 0.56, 0.05), (0.8, 1.04, 5.9), "mahogany", solid=True, pics={"w": k["bar"], "e": k["bar"]}, sides="nsew")
    b.block((3.15, 1.115, 0.05), (0.92, 0.07, 6.02), "mahogany", sides="nsewud")
    for z in (-1.1, 1.2):
        b.block((3.22, 1.33, z), (0.14, 0.36, 0.3), "brass", sides="nsewu")
    for z in (-1.85, -0.58, 0.68, 1.95):
        b.turned(2.1, z, [(0.72, 0.18), (0.82, 0.2)], "vinyl", n=7)
        b.block((2.1, 0.38, z), (0.08, 0.68, 0.08), "chrome", sides="nsew")
        b.hit((2.1, 0.42, z), (0.24, 0.8, 0.24))
    b.block((5.0, 0.52, 0.05), (0.54, 0.96, 5.2), "mahogany", solid=True, pics={"w": k["back"].uv(0, 0, 5.2, 0.96)}, sides="nswu")
    b.block((5.17, 1.82, 0.05), (0.2, 1.64, 5.2), "mahogany", solid=True, pics={"w": k["back"].uv(0, 0.96, 5.2, 2.6)}, sides="nswu")
    for z in (-1.65, 1.55):
        b.block((-4.4, 0.75, z), (1.42, 0.06, 0.68), "mahogany", solid=True, pics={"u": k["table"]}, sides="nsewud")
        b.block((-4.5, 0.38, z), (0.7, 0.68, 0.08), "iron", solid=True, sides="nsew")
        for s in (-1, 1):
            b.block((-4.5, 0.27, z + s * 0.74), (1.6, 0.46, 0.46), "vinyl", solid=True, sides="nseu")
            b.block((-4.5, 0.83, z + s * 0.94), (1.6, 0.66, 0.12), "vinyl", solid=True, sides="nseu")
    b.block((-4.5, 0.76, -4.75), (0.88, 1.44, 0.62), "mahogany", solid=True, pics={"s": k["juke"]}, sides="nsewu")
    b.show("e", -2.2, 2.0, 1.6, 2.6, xw + 0.04, k["photos"])
    for z in (-3.1, 0.2, 3.1):
        b.block((0.15, CEIL - 0.05, z), (1.5, 0.1, 0.26), "lamp", sides="nsewd")

    notes = ("Oxgate's bar on Main Street East, 1936: 11.8 x 13.5 m, its front 5.2 m over the bar and 4.6 m over the porch. Step free: a "
             "door 1.42 x 2.30 m at the back of a corner porch, a clear way through, a yard door 1.25 x 2.24 m. A bar with stools, two "
             "booths, a jukebox. One image, 1024 across, painted by the script; the brick is the role `wall`, for the game to tint. The "
             "room is a part of its own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, LOW, Z0, Z1, "nwe", proud=0.15, deep=0.3)
        f.poly([(X0, 0, Z1), (xc, 0, Z1), (xc, LOW + 0.15, Z1), (X0, LOW + 0.15, Z1)], (0, 0, 1), proud=0.2, deep=1.3)
        f.box(xc, X1, 0, HIGH + 0.15, Z1 - T, Z1, "s", proud=0.2, deep=0.3)
        f.box(xc, X1, LOW, HIGH + 0.15, Z1 - T, Z1, "newu", proud=0.2, deep=0.3)
        f.poly([(X0, LOW, Z1), (X1, LOW, Z1), (X1, LOW, Z0), (X0, LOW, Z0)], (0, 1, 0), proud=0.05, deep=0.4)
        f.box(5.55, 6.14, 2.4, 3.96, 5.14, 5.26, "nsewud", proud=0.05, deep=0.05)
        f.box(0.67, 1.63, ROOF, 4.84, -5.62, -4.38, "nsewu", proud=0.05, deep=0.05)
        f.box(-3.3, -1.8, ROOF, 4.74, -2.82, -1.58, "nsewu", proud=0.05, deep=0.05)
        f.box(0.93, 1.37, 2.0, 5.0, Z0 - 0.39, Z0, "newud", proud=0.05, deep=0.05)
        f.box(1.8, 4.83, 0, 1.2, Z0 - 1.07, Z0, "new", proud=0.05, deep=0.05)
    b.finish(notes, tints={"wall": "#6e382c"}, shots=(("front", 35, 13, 0.9), ("back", 205, 20, 0.9)), middle=(0.0, 2.5, 0.0), far=far,
             eyes=((0.0, 1.7, 17.0, 0), (-9.0, 1.7, 12.5, 40), (-3.72, 1.7, 7.4, 0), (-2.6, 1.7, 3.6, 40), (4.0, 1.7, -5.0, 215), (0.8, 1.7, -5.2, 235), (0.5, 1.7, 1.0, 100), (3.0, 1.7, -14.5, 185)))


if __name__ == "__main__":
    build()
