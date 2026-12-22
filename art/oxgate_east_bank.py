"""Oxgate east side: the savings bank, painted (`oxgate_east_bank`).

    python3 art/build.py oxgate_east_bank

A branch bank of 1924, 21 x 18 m: a limestone banking front with four pilasters under buff brick, a lower bay to the
east with a door of its own for the dentist and the two lawyers upstairs, and a drive-up window added on the west
side in the fifties. Inside: the hall, four tellers, a vault standing open with its boxes, a stair, three offices.

The outline, the pilasters, the hood, the canopy, the counter and the vault's door are shapes. Coursed stone, the
tall windows with the hall behind them, the lettering, the boxes and the law books are paint.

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

NAME = "oxgate_east_bank"
X0, X1, Z0, Z1 = -9.5, 11.5, -9.0, 9.0
XM = 5.8                                         # where the bank's front ends and the lower bay begins
T = 0.32
F1, ROOF, PAR, LOW = 4.4, 8.0, 9.1, 8.55
SX0, SX1, SZ, RUN = 9.45, 11.1, 6.2, 1.48        # the stair

PLAIN = {
    "stone": "#d2cbb8", "bronze": "#4a3e31", "walnut": "#5c3d28", "marble": "#dfd9cc", "steel": "#79828a", "iron": "#2b2f33", "yellow": "#d4a332", "teal": "#3a827d", "plaster": "#e5dfd2",
    "lamp": "#f5e6b4", "reveal": "#c2b8a4", "frame": "#4a3e31", "white": "#e9e9e4", "green": "#3f5a45",
}


def ashlar(r, colour="#d2cbb8", h=0.44, w=0.95):
    """Coursed limestone, every joint sunk, the odd stone greyer than its neighbours."""
    r.fill(colour)
    r.mottle(0.9, 0.5, 0.07)
    for j in range(int(r.mh / h) + 1):
        off = 0.5 * w * (j % 2)
        for i in range(-1, int(r.mw / w) + 1):
            x = i * w + off
            k = r.rng.uniform(-0.05, 0.05)
            q = r.box(x, j * h, x + w, (j + 1) * h)
            (r.light if k > 0 else r.shade)(q, "#ffffff" if k > 0 else op.STAIN, abs(k) * 2.5)
            r.shade(r.box(x, j * h, x + 0.022, (j + 1) * h), op.SOOT, 0.45)
        r.shade(r.box(0, j * h, r.mw, j * h + 0.026), op.SOOT, 0.5)
        r.light(r.box(0, j * h + 0.026, r.mw, j * h + 0.045), "#ffffff", 0.35)


def hall(r, x0, y0, x1, y1):
    """The banking hall from the street: a counter with bronze grilles, green lamps, a clock."""
    r.fill("#c9b88f", r.box(x0, y0 + 0.9, x1, y1), 0.5)
    r.fill("#5c3d28", r.box(x0, y0, x1, y0 + 0.72))
    r.fill("#dfd9cc", r.box(x0, y0 + 0.72, x1, y0 + 0.80))
    for x in np.arange(x0 + 0.25, x1 - 0.3, 0.75):
        r.fill("#8a6a3a", r.box(x, y0 + 0.80, x + 0.62, y0 + 1.45))
        r.fill("#e6d9b0", r.box(x + 0.05, y0 + 0.83, x + 0.57, y0 + 1.40), 0.75)
        for i in range(1, 6):
            r.fill("#6b5030", r.box(x + 0.10 * i, y0 + 0.83, x + 0.10 * i + 0.02, y0 + 1.40))
        r.fill("#2f6a4a", r.oval(x + 0.31, y0 + 1.55, 0.14, 0.06))
    r.fill("#f1ead6", r.oval((x0 + x1) / 2, y1 - 0.55, 0.22, 0.22))
    r.fill("#2a2420", r.box((x0 + x1) / 2 - 0.012, y1 - 0.55, (x0 + x1) / 2 + 0.012, y1 - 0.38) + r.box((x0 + x1) / 2, y1 - 0.56, (x0 + x1) / 2 + 0.12, y1 - 0.54))


def paint(b):
    k = {}
    cv.strips(b, 30, {
        "brick": (3.6, 30, lambda r: (op.brick(r, "wall"), cv.runs(r, 20, r.mh, (0.5, 2.0), "#8c857c", 0.3)), "wall", "zero"),
        "base": (1.6, 28, lambda r: ashlar(r, "#a69f8c", 0.4, 0.8), "painted", "zero"),
        "lined": (3.2, 28, lambda r: cv.lined(r, "#6b4a30", "#e6dcc0", 1.15, matchboard=False, rail="#4a321f", top="#cbb98c", skirting="#33241a")),
        "vault": (2.2, 28, lambda r: (r.fill("#79828a"), r.mottle(0.6, 0.3, 0.08), [r.fill("#525a61", r.oval(x + 0.25, y, 0.035, 0.035)) for x in np.arange(0, r.mw, 0.5) for y in (0.12, 2.08)], cv.runs(r, 12, 2.2, (0.3, 1.2), op.RUST, 0.15))),
        "floor": (1.92, 28, lambda r: (cv.tiles(r, "#cbc5b6", "#bdb29b", 0.96, joint=0.02), r.shade(r.noise(0.04, 0.04) ** 3, "#6b5a48", 0.35)), "painted", "zero"),
        "boards": (1.4, 26, lambda r: cv.boards(r, "#9c8567", 0.12)), "roof": (2.0, 26, cv.felt),
        "paving": (1.5, 28, lambda r: cv.ground(r, "#a5a197", joint=1.5)), "asphalt": (1.5, 26, lambda r: cv.ground(r, "#56565a"))})
    b.paints["floor"].slide = 0.0

    w = XM - X0                                                                 # the bank's front, pavement to string course
    r = b.piece(w, F1, 40, name="bank front")
    ashlar(r, "#e6dfcc")
    for x in (2.9, 12.1):
        r.fill("#b7ae98", r.box(x - 1.32, 0.62, x + 1.32, 3.72))
        r.raised(x - 1.32, 0.62, x + 1.32, 3.72, 0.05)
        cv.show_window(r, x - 1.15, 0.85, x + 1.15, 3.55, hall, "#4a3e31", 3, transom=0.6, warm="#d0a45c", dark="#6a5238", floor="#8c8468", seed=x)
        r.shade(r.box(x - 1.32, 0.50, x + 1.32, 0.62), op.SOOT, 0.45)
    r.shade(r.box(0, 0, w, 0.42), op.STAIN, 0.4)
    r.fill("#b7ae98", r.box(0, 0.38, w, 0.44))
    op.weather(r, 0.12, 0.6, 5)
    k["front"] = r
    r = b.piece(3.85, 0.72, 60, name="bank sign")
    cv.signboard(r, "EAST SIDE SAVINGS", "#4a3e31", "#e3c98a", edge="#a5854a", second="FOUNDED 1924   SOUND SINCE 1933")
    k["sign"] = r
    r = b.piece(0.62, F1, 40, name="pilaster")
    r.fill("#dad3c1")
    r.mottle(0.5, 0.9, 0.06)
    for x in (0.12, 0.24, 0.36, 0.48):
        r.shade(r.box(x, 0.5, x + 0.05, 3.75), op.SOOT, 0.45)
        r.light(r.box(x + 0.05, 0.5, x + 0.07, 3.75), "#ffffff", 0.5)
    for y0, y1 in ((0.0, 0.42), (3.85, 4.4)):
        r.raised(0, y0, 0.62, y1, 0.05)
    r.fill("#a5854a", r.oval(0.31, 4.12, 0.11, 0.11))
    k["pilaster"] = r

    st = "#d2cbb8"
    b.windows = {}
    for (w, h), c, q in (((1.5, 1.9), 2, dict(blinds=(0.35, 0.35))), ((2.1, 1.9), 3, dict(blinds=(0.6, 0.6, 0.6), seed=1.0)), ((1.8, 1.9), 3, dict(blinds=(0.0, 0.2, 0.0), seed=2.0, glow=0.2)),
                         ((1.25, 1.75), 1, dict(blinds=(0.5,), seed=3.0)), ((1.4, 1.7), 2, dict(blinds=(0.2, 0.0), seed=4.0)), ((1.8, 2.3), 2, dict(seed=5.0, glow=0.3, meet=None))):
        b.windows[(w, h)] = (outer_window(b, w, h, c, 2, "#3f362c", st, px=36, **q), inner_window(b, w, h, c, 2, frame="#5c3d28", wall="#e6dcc0", px=22, seed=q.get("seed", 0.0), meet=q.get("meet", 0.5)))
    r = b.piece(2.4, 1.9, 48, name="drive-up window")
    r.fill("#8d969c")
    r.raised(0, 0, 2.4, 1.9, 0.05)
    cv.show_window(r, 0.15, 0.22, 2.25, 1.68, lambda q, a, y, c, h: (q.fill("#c9b88f", q.box(a, y + 0.5, c, h), 0.5), q.fill("#5c3d28", q.box(a, y, c, y + 0.32)),
                   q.fill("#efe8d6", q.box(a + 0.2, y + 0.75, a + 0.75, y + 1.15)), q.fill("#2f6a4a", q.oval(a + 1.5, y + 0.62, 0.16, 0.07))), "#4a3e31", 2, warm="#b08a4e", seed=0.6)
    r.letters("PLEASE HAVE YOUR SLIP READY", 1.2, 1.74, 0.09, "#26221f", thick=0.2, thin=0.14, gap=0.3, serif=False)
    k["drive"] = cv.Picture(r, 2.1, 1.5, (0.15, 0.2, 0.15, 0.2))
    k["drive_in"] = inner_window(b, 2.1, 1.5, 2, 1, frame="#4a3e31", wall="#e6dcc0", px=22, meet=None, seed=1.0, name="drive-up window inside")
    r = b.piece(1.9, 0.9, 40, name="drive-up sign")
    cv.signboard(r, "DRIVE UP", "#3a827d", "#efe8d6", edge="#efe8d6", second="CASH IN   CASH OUT", serif=False)
    k["up"] = r
    r = b.piece(0.6, 0.86, 60, name="tenants' plates")
    r.fill("#c2b8a4")
    for i, (a, c) in enumerate((("DR MOLAR", "DENTIST"), ("BLAME", "ATTORNEY"), ("COUNTER", "ATTORNEY"))):
        y = 0.60 - 0.28 * i
        r.fill("#b58f4c", r.box(0.03, y, 0.57, y + 0.23))
        r.raised(0.03, y, 0.57, y + 0.23, 0.012)
        r.letters(a, 0.3, y + 0.115, 0.07, "#2a2018", thick=0.2, thin=0.14, gap=0.2)
        r.letters(c, 0.3, y + 0.04, 0.042, "#2a2018", thick=0.2, thin=0.15, gap=0.25, serif=False)
    k["plates"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#5c3d28", "office door", True), ("bronze", "#4a3e31", "bank door", True), ("iron", "#4a5054", "staff door", False)):
        r = b.piece(1.0, 2.4, 36, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    r = b.piece(1.9, 1.9, 44, name="vault door")                                 # round, as it should be
    r.fill("#79828a")
    for q, c in ((0.94, "#5d666d"), (0.84, "#8f999f"), (0.62, "#79828a"), (0.56, "#a3adb2")):
        r.fill(c, r.oval(0.95, 0.95, q, q))
    for i in range(12):
        a = math.tau * i / 12
        r.fill("#c7a35a", r.oval(0.95 + 0.73 * math.cos(a), 0.95 + 0.73 * math.sin(a), 0.06, 0.06))
    for i in range(3):
        a = math.pi * i / 3 + 0.3
        c, s = math.cos(a), math.sin(a)
        r.fill("#c7a35a", r.poly([(0.95 - 0.4 * c - 0.025 * s, 0.95 - 0.4 * s + 0.025 * c), (0.95 + 0.4 * c - 0.025 * s, 0.95 + 0.4 * s + 0.025 * c), (0.95 + 0.4 * c + 0.025 * s, 0.95 + 0.4 * s - 0.025 * c), (0.95 - 0.4 * c + 0.025 * s, 0.95 - 0.4 * s - 0.025 * c)]))
    r.fill("#4a3e31", r.oval(0.95, 0.95, 0.10, 0.10))
    k["vault"] = r
    r = b.piece(4.2, 2.4, 34, name="deposit boxes")
    r.fill("#8f8468")
    for j in range(10):
        for i in range(14):
            x, y = 0.3 * i, 0.24 * j
            r.raised(x + 0.01, y + 0.01, x + 0.29, y + 0.23, 0.02)
            r.fill("#3a3226", r.oval(x + 0.22, y + 0.12, 0.018, 0.018))
            r.fill("#e6dcc0", r.box(x + 0.06, y + 0.10, x + 0.14, y + 0.15), 0.7)
    r.fill("#1c1a17", r.box(2.41, 1.45, 2.69, 1.67))                              # one is missing
    k["boxes"] = r
    r = b.piece(2.0, 1.08, 36, name="teller counter")
    r.fill("#5c3d28")
    r.mottle(1.2, 0.15, 0.10)
    r.fill("#33241a", r.box(0, 0, 2.0, 0.12))
    for i in range(2):
        r.raised(0.08 + i, 0.20, 0.92 + i, 0.92, 0.05)
        r.raised(0.24 + i, 0.32, 0.76 + i, 0.80, 0.03, sunk=True)
    k["counter"] = r
    r = b.piece(1.35, 0.7, 40, name="teller's window")
    r.fill("#8a6a3a")
    r.fill("#cfd6d0", r.box(0.05, 0.16, 1.30, 0.65))
    r.fill("#5c3d28", r.box(0.40, 0.0, 0.95, 0.14))
    r.light(r.poly([(0.2, 0.16), (0.4, 0.16), (0.65, 0.65), (0.45, 0.65)]), "#ffffff", 0.6)
    r.fill("#f1ead6", r.box(0.80, 0.42, 1.22, 0.60))
    r.letters("NEXT", 1.01, 0.465, 0.09, "#7a2018", thick=0.2, thin=0.15, gap=0.25, serif=False)
    k["grille"] = r
    r = b.piece(3.4, 2.1, 30, name="law books")
    cv.books(r, "#5c3d28", 6, tones=("#7d362d", "#2e4c66", "#7a5a3c", "#3f5a45", "#8a6a3a"))
    k["books"] = r
    r = b.piece(1.6, 1.1, 34, name="dentist's chart")
    r.fill("#efe8d6")
    for j, s in ((0.72, 1), (0.40, -1)):
        for i in range(8):
            x = 0.2 + 0.17 * i
            r.fill("#ffffff" if i != 5 or s > 0 else "#4a3a30", r.oval(x, j - s * 0.10 * abs(i - 3.5) / 3.5, 0.07, 0.11))
            r.shade(r.oval(x, j - s * 0.10 * abs(i - 3.5) / 3.5 - 0.06, 0.05, 0.04), op.STAIN, 0.5)
    r.letters("ALL OF THEM, DAILY", 0.8, 0.12, 0.10, "#7a2018", thick=0.2, thin=0.14, gap=0.25, serif=False)
    k["chart"] = r
    r = b.piece(1.15, 1.18, 28, name="bin")
    cv.drawers(r, "#3f5a45", 1, 1, handle="#1c2a22")
    k["bin"] = r
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#7a5236", "#5c3d28", "#33241a", px=30)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F1], "stone", "stone", "walnut"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1924), [(X0 + 0.1, X1 - 0.1, 0.0, ROOF - 0.32, Z0 + 0.1, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2
    top = ROOF - 0.3

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "floor")
    b.skirt(X0, X1, Z0, Z1, "base", sides="ewn", out=0.03)
    b.pad(-9.6, 11.6, Z1, Z1 + 2.1, "paving", edge="paving")
    b.pad(-4.75, 9.75, Z0 - 2.3, Z0, "paving", edge="paving")
    b.pad(-13.8, X0, -7.5, 6.7, "asphalt", edge="asphalt")
    b.block((-13.15, 0.1, -0.4), (0.76, 0.2, 6.4), "stone", solid=True)

    # --- the bank's front in one picture, the offices' bay beside it ---
    b.levels = [0.04]
    main, side = (-2.0, 1.8, 0.0, 2.5), (8.65, 1.35, 0.0, 2.38)
    b.wall("x", fz, X0, XM, 0.0, F1, 1, None, "lined", gaps=[main], t=T, line_base=0.04, base=0.0)
    cv.front_on(b, "s", Z1, X0, XM, 0.0, k["front"], gaps=[main])
    old.door(b, "x", fz, 1, main, m, leaves=2, leaf="bronze", t=T)
    b.wall("x", fz, XM, X1, 0.0, F1, 1, "brick", "lined", gaps=[side], t=T, line_base=0.04, base=0.0)
    old.door(b, "x", fz, 1, side, m, t=T)
    for x in (-6.6, 2.6):
        b.show("n", x - 1.15, x + 1.15, 0.85, 3.55, Z1 - T - 0.03, b.windows[(1.8, 2.3)][1])
    for x in (-9.15, -4.3, 0.3, 5.45):
        b.show("s", x - 0.31, x + 0.31, 0.04, F1, Z1 + 0.22, k["pilaster"])
        for w, d in (("w", -0.31), ("e", 0.31)):
            b.rect(w, Z1, Z1 + 0.22, 0.04, F1, x + d, "stone")
    b.block((-2.0, 2.68, Z1 + 0.48), (2.9, 0.26, 1.04), "bronze", solid=True, sides="nsewud")
    b.show("s", -3.92, -0.08, 2.86, 3.58, Z1 + 0.05, k["sign"])
    b.block((8.65, 2.56, Z1 + 0.28), (1.85, 0.16, 0.62), "stone", sides="sewud")
    b.show("s", 9.5, 10.1, 1.0, 1.86, Z1 + 0.03, k["plates"])

    b.levels = [F1]
    g = [(-7.2, 1.5, 5.25, 7.15), (-4.5, 1.5, 5.25, 7.15), (-1.2, 2.1, 5.25, 7.15), (2.6, 1.8, 5.25, 7.15), (7.4, 1.25, 5.3, 7.05), (10.1, 1.25, 5.3, 7.05)]
    old.wall(b, "x", fz, X0, X1, top, "brick", g, bottom=F1, line="lined", out=1, glazed=g, t=T)
    b.block((1.0, F1 + 0.08, Z1 + 0.13), (21.12, 0.24, 0.26), "stone", sides="sewud")

    # --- the sides and the back ---
    b.levels = [0.04, F1]
    g = [(4.2, 1.8, 1.0, 3.3), (-6.2, 1.4, 5.3, 7.0), (-1.4, 1.4, 5.3, 7.0), (4.2, 1.4, 5.3, 7.0)]
    old.wall(b, "z", wx, Z0, Z1, top, "brick", g + [(-0.4, 2.1, 1.05, 2.55, k["drive"], k["drive_in"])], line="lined", out=-1, glazed=g, t=T)
    g = [(2.2, 1.0, 2.1, 3.6), (-3.6, 1.4, 1.1, 2.8), (4.8, 1.4, 5.3, 7.0), (0.2, 1.4, 5.3, 7.0), (-4.8, 1.4, 5.3, 7.0)]
    b.windows[(1.0, 1.5)], b.windows[(1.3, 1.55)] = b.windows[(1.25, 1.75)], b.windows[(1.4, 1.7)]
    old.wall(b, "z", ex, Z0, Z1, top, "brick", g, line="lined", out=1, glazed=g, t=T)
    back = (3.2, 1.3, 0.0, 2.35)
    g = [(7.4, 1.3, 1.15, 2.7), (-1.2, 1.3, 1.15, 2.7), (-6.2, 1.4, 5.3, 7.0), (-1.6, 1.4, 5.3, 7.0), (3.4, 1.4, 5.3, 7.0), (8.0, 1.4, 5.3, 7.0)]
    old.wall(b, "x", bz, X0, X1, top, "brick", g + [back], line="lined", out=-1, glazed=g, t=T)
    old.door(b, "x", bz, -1, back, m, leaf="iron", t=T)
    b.block((3.2, 2.56, Z0 - 0.55), (2.1, 0.12, 1.1), "bronze", solid=True, sides="newud")
    b.block((-2.2, 0.62, Z0 - 1.15), (1.15, 1.18, 0.88), "green", solid=True, pics={"n": k["bin"]})

    # --- the drive-up ---
    b.block((X0 - 0.19, 0.94, -0.4), (0.38, 0.2, 2.2), "steel", solid=True, sides="nswud")
    b.block((-11.58, 3.8, -0.4), (4.24, 0.36, 7.4), "stone", solid=True, sides="nswud", pics={})
    for w, x0, x1, at in (("s", -13.7, X0, 3.32), ("n", -13.7, X0, -4.12)):
        b.rect(w, x0, x1, 3.62, 3.74, at, "teal")
    b.rect("w", -4.1, 3.3, 3.62, 3.74, -13.72, "teal")
    b.show("s", -12.55, -10.65, 3.55, 4.45, 3.36, k["up"])
    b.show("n", -12.55, -10.65, 3.55, 4.45, 3.33, k["up"])
    b.show("n", -12.55, -10.65, 3.55, 4.45, -4.16, k["up"])
    b.show("s", -12.55, -10.65, 3.55, 4.45, -4.13, k["up"])
    b.rect("d", -11.95, -10.85, -1.8, 1.0, 3.6, "lamp")
    for z in (-2.6, 1.8):
        b.post(-13.15, z, 0.2, 3.62, 0.28, "bronze")
    b.block((-13.15, 0.76, -0.4), (0.44, 1.12, 0.56), "teal", solid=True, pics={})
    b.block((-13.15, 1.4, -0.4), (0.2, 0.16, 0.2), "steel")
    for z in (-3.35, 2.55):
        b.post(-13.15, z, 0.2, 1.06, 0.16, "yellow")

    # --- roof and parapets: the bank's stands higher ---
    for along, at, a, c, h, out in (("x", fz, X0, XM, PAR, 1), ("x", fz, XM, X1, LOW, 1), ("z", ex, Z0, Z1, LOW, 1), ("x", bz, X0, X1, LOW, -1), ("z", wx, Z0, Z1, PAR, -1)):
        b.wall(along, at, a, c, top, h, out, "brick", "brick", t=T, cap="stone", base=0.0)
    b.rect("e", Z1 - T, Z1, LOW, PAR, XM, "brick")
    b.rect("n", X0, X0 + T, LOW, PAR, Z0, "brick")
    b.rect("s", X0, XM, PAR - 0.2, PAR, Z1 + 0.03, "stone")
    b.rect("s", XM, X1, LOW - 0.14, LOW, Z1 + 0.03, "stone")
    b.rect("w", Z0, Z1, PAR - 0.2, PAR, X0 - 0.03, "stone")
    b.rect("e", Z0, Z1, LOW - 0.14, LOW, X1 + 0.03, "stone")
    b.rect("n", X0, X1, LOW - 0.14, LOW, Z0 - 0.03, "stone")
    b.floor(X0 + T, X1 - T, Z0 + T, Z1 - T, ROOF, "roof", thick=0.3, under="plaster")
    b.block((-4.5, ROOF + 0.48, -3.8), (2.2, 0.96, 1.6), "steel", solid=True)
    b.block((3.2, ROOF + 0.4, -4.2), (1.5, 0.8, 1.3), "steel", solid=True)
    b.block((-8.2, ROOF + 1.15, -7.8), (0.96, 2.6, 0.96), "brick", sides="nsewu")

    # --- the bank inside ---
    old.wall(b, "z", 6.1, Z0 + T, Z1 - T, F1 - 0.24, "lined", [(-6.2, 1.25, 0.0, 2.25)], t=0.22, line="lined", base=0.04)
    for i in range(4):
        a = -3.4 + 2.0 * i
        b.show("s", a, a + 2.0, 0.04, 1.08, -1.22, k["counter"])
        b.show("n", a, a + 2.0, 0.04, 1.08, -1.98, k["counter"])
    b.block((0.6, 0.56, -1.6), (8.0, 1.04, 0.76), "walnut", solid=True, sides="ew")
    b.block((0.6, 1.11, -1.6), (8.12, 0.06, 0.88), "marble", solid=True, sides="nsewud")
    for x in (-2.3, -0.4, 1.5, 3.4):
        b.show("s", x - 0.675, x + 0.675, 1.14, 1.84, -1.40, k["grille"])
        b.show("n", x - 0.675, x + 0.675, 1.14, 1.84, -1.44, k["grille"])
    b.block((2.4, 0.56, 3.6), (1.8, 1.04, 0.68), "walnut", solid=True)
    b.block((2.4, 1.1, 3.6), (1.88, 0.05, 0.76), "marble", sides="nsewud")
    b.block((-6.6, 0.4, 5.2), (1.7, 0.72, 0.85), "walnut", solid=True)
    b.desks.chair(-6.6, 0.04, 6.45, "n")

    b.wall("z", -4.2, Z0 + T, -3.58, 0.04, 3.6, 1, "vault", "vault", gaps=[(-5.8, 1.35, 0.04, 2.25)], t=0.36, base=0.04, line_base=0.04, reveal="steel")
    b.wall("x", -3.4, X0 + T, -4.02, 0.04, 3.6, 1, "vault", "vault", t=0.36, base=0.04, line_base=0.04)
    b.rect("e", -3.58, -3.22, 0.04, 3.6, -4.02, "vault", base=0.04)
    b.rect("e", Z0 + T, -3.58, 0.04, 3.58, X0 + T + 0.03, "vault", base=0.04)     # and steel over the bank's own walls
    b.rect("s", X0 + T, -4.38, 0.04, 3.58, Z0 + T + 0.03, "vault", base=0.04)
    b.floor(X0 + T, -4.02, Z0 + T, -3.22, 3.78, "steel", thick=0.2, under="steel", edge="steel")
    for w, z in (("s", -7.13), ("n", -7.37)):                                   # the door, swung back against the wall
        b.disc(w, (-3.05, 1.0, z), 0.92, None, 14, uv=k["vault"])
    ring = [(-3.05 + 0.92 * math.cos(math.tau * (i + 0.5) / 14), 1.0 + 0.92 * math.sin(math.tau * (i + 0.5) / 14)) for i in range(15)]
    for (p, q), (s, t) in zip(ring, ring[1:]):
        b.poly([(p, q, -7.13), (s, t, -7.13), (s, t, -7.37), (p, q, -7.37)], "steel", look=((p + s) / 2 + 3.05, (q + t) / 2 - 1.0, 0))
    b.hit((-3.05, 1.0, -7.25), (1.84, 1.9, 0.3))
    b.block((-6.8, 1.24, -8.44), (4.2, 2.4, 0.46), "steel", solid=True, pics={"s": k["boxes"]})
    for x, z in ((-5.6, 1.2), (-5.6, 5.8), (-1.2, -4.8), (-1.2, 1.2), (-1.2, 5.8), (3.2, -4.8), (3.2, 1.2), (3.2, 5.8), (7.8, 5.6)):
        b.block((x, F1 - 0.28, z), (1.4, 0.08, 0.55), "lamp", sides="nsewd")

    # --- the stair, the dentist and the two lawyers ---
    z_top = SZ - F1 * RUN
    b.floor(X0 + T, X1 - T + 0.02, Z0 + T, Z1 - T, F1, "boards", holes=[(SX0 - 0.06, X1 - T + 0.02, z_top, SZ)], thick=0.24, under="plaster", edge="walnut")
    old.stair(b, "z", SZ, z_top, SX0, SX1, 0.04, F1, "boards")
    old.rail(b, (SX0 - 0.1, F1, z_top), (SX0 - 0.1, F1, SZ), "iron")
    old.rail(b, (SX0 - 0.1, F1, SZ + 0.06), (X1 - T, F1, SZ + 0.06), "iron")
    rooms = lambda along, at, a, c, gaps=(): old.wall(b, along, at, a, c, top, "lined", [(u, 1.25, F1, F1 + 2.22) for u in gaps], bottom=F1, t=0.16, line="lined", base=F1)
    rooms("x", -1.6, X0 + T, SX0 - 0.3, (-6.2, 0.2, 5.8))
    rooms("z", -2.8, -1.6, Z1 - T)
    rooms("z", 3.2, -1.6, Z1 - T)
    b.block((-6.4, F1 + 0.32, 4.4), (0.68, 0.46, 1.65), "teal", solid=True)      # the chair
    b.bar((-6.4, F1 + 0.5, 5.0), (-6.4, F1 + 1.1, 5.4), 0.6, 0.12, "teal")
    b.block((-5.35, F1 + 0.55, 4.4), (0.42, 1.1, 0.42), "white", solid=True)
    b.bar((-5.35, F1 + 1.1, 4.4), (-6.25, F1 + 1.75, 4.4), 0.06, 0.06, "steel")
    b.block((-6.3, F1 + 1.75, 4.4), (0.34, 0.1, 0.34), "lamp", sides="nsewud")
    b.show("e", 1.4, 3.0, F1 + 1.2, F1 + 2.3, X0 + T + 0.03, k["chart"])
    b.block((-4.4, F1 + 0.25, -1.0), (1.8, 0.45, 0.5), "teal", solid=True)
    for x in (0.2, 6.1):
        b.block((x, F1 + 0.38, 4.8), (1.65, 0.76, 0.82), "walnut", solid=True)
        b.desks.chair(x, F1, 5.8, "n")
        b.desks.chair(x, F1, 3.7, "s")
        b.block((x - 2.13, F1 + 1.05, 3.2), (0.42, 2.1, 3.4), "walnut", solid=True, pics={"e": k["books"]})
    for x, z in ((-6.0, 3.0), (0.2, 3.2), (6.1, 3.2), (0.0, -5.0), (6.0, -5.0), (-6.0, -5.0)):
        b.block((x, top - 0.05, z), (1.2, 0.08, 0.5), "lamp", sides="nsewd")

    notes = ("The savings bank: 21 x 18 m, two storeys, parapet 9.1 m, the offices' bay 8.55 m, a drive-up canopy to the west. Double "
             "street door 1.8 x 2.5 m, step-free; a hall, a teller counter, a vault that can be walked into, a staff door behind. A "
             "door of its own, 1.35 m, and a stair lead to a dentist and two lawyers. One image, 1024 across, painted by the script; "
             "the brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, XM, 0, PAR, Z0, Z1, "sw", proud=0.6)
        f.box(XM, X1, 0, LOW, Z0, Z1, "se", proud=0.6)
        f.box(X0, X1, 0, LOW, Z0, Z1, "n", proud=0.6)
        f.poly([(X0, ROOF + 0.4, Z1), (X1, ROOF + 0.4, Z1), (X1, ROOF + 0.4, Z0), (X0, ROOF + 0.4, Z0)], (0, 1, 0), proud=0.4)
        f.box(-8.68, -7.72, ROOF, 10.45, -8.28, -7.32, "nsewu", proud=0.2, deep=0.4)
        f.box(-13.7, X0, 3.62, 3.98, -4.1, 3.3, "nswu", proud=0.3, deep=0.4)
        for z in (-2.6, 1.8):
            f.box(-13.29, -13.01, 0, 3.62, z - 0.14, z + 0.14, "nsew", proud=0.1, deep=0.2)
    b.finish(notes, tints={"wall": "#b7a089"}, shots=(("front", 326, 13, 1.1), ("back", 146, 15, 1.1)), middle=(-1.0, 4.2, 0.0), far=far,
             eyes=((-2.0, 1.7, 20.0, 0), (-15.5, 1.7, 9.5, 40), (8.0, 1.7, 14.5, 0), (-2.0, 1.7, 8.0, 0), (4.6, 1.7, 2.5, 320), (-1.0, 1.7, -4.6, 300), (10.2, 1.7, 8.0, 0), (-3.6, 6.0, 7.4, 330), (4.4, 6.0, 7.6, 60), (-2.0, 1.7, -7.8, 100)))


if __name__ == "__main__":
    build()
