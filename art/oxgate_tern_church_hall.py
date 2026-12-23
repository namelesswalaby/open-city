"""Tern Street: the parish hall behind the church, painted (`oxgate_tern_church_hall`).

    python3 art/build.py oxgate_tern_church_hall

A hall of 1962, 16.8 x 15.2 m: two sheds of roof at different heights with a band of amber glass between them,
cedar boards over a fieldstone base, a chimney on one corner and a timber porch over the doors. Inside, one room
open to its beams with tables for a supper, a low stage and a piano, and a kitchen behind a serving hatch.

Roofs, porch, chimney, beams, stage, tables and benches are shapes. Stone, boards, window bars, coloured glass, the
fireplace, the range, plates and lettering are paint.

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

NAME = "oxgate_tern_church_hall"
X0, X1, Z0, Z1, ZS = -8.4, 8.4, -7.6, 7.6, 1.2          # ZS: where the low roof meets the glass under the high one
T, SILL, TH = 0.28, 1.1, 0.22
KX, KZ, KY = 2.8, 0.6, 3.28                             # the kitchen: its west wall, its south wall, its ceiling


def low(z):
    return 3.43 + (z - Z0 + 0.45) * 1.8 / 9.3


def high(z):
    return 4.43 + (Z1 + 0.5 - z) * 2.06 / 7.25


PLAIN = {
    "beam": "#7a5030", "trim": "#33302c", "steel": "#bcc3c9", "iron": "#33383c", "plaster": "#e6dfcf", "wood": "#a87e50", "lamp": "#f7e6b0", "reveal": "#6b4728", "frame": "#6b4728", "cap": "#6e685d", "stage": "#8a6440",
}
GLASS = ("#e0a43a", "#d98a2e", "#e8c060", "#c9702c", "#efd58a", "#5f8f8a")


def amber(r, x0, y0, x1, y1, cols, rows, seed=0):
    """Coloured glass in lead: amber mostly, and here and there a green one."""
    w, h = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            a, c = x0 + w * i, y0 + h * j
            r.fill(GLASS[int(r.rng.integers(60)) % 6 if r.rng.random() < 0.5 else (i + j + seed) % 5], r.box(a, c, a + w, c + h))
            r.light(r.poly([(a, c), (a + w * 0.4, c), (a + w, c + h), (a + w * 0.6, c + h)]), "#fff6d8", r.rng.uniform(0.0, 0.35))
    for i in range(cols + 1):
        r.fill("#2a2420", r.box(x0 + w * i - 0.012, y0, x0 + w * i + 0.012, y1))
    for j in range(rows + 1):
        r.fill("#2a2420", r.box(x0, y0 + h * j - 0.012, x1, y0 + h * j + 0.012))


def paint(b):
    k = {}

    def stone(r):
        cv.rock(r, "#968e80", 0.275, 0.52)
        r.fill("#6e7a4e", (r.noise(0.5, 0.3) > 0.72) * r.box(0, 0, r.mw, 0.5), 0.35)
    cv.strips(b, 24, {
        "cedar": (5.3, 26, lambda r: (cv.upright(r, "wall", 0.24, 0.045), cv.runs(r, 16, r.mh, (0.6, 2.4), "#8c857c", 0.35)), "wall"),
        "stone": (1.1, 40, stone), "footing": (1.5, 26, lambda r: cv.rock(r, "#746d61", 0.3, 0.6), "painted", "zero"),
        "lined": (5.6, 24, lambda r: cv.lined(r, "#a8754a", "#ece5d5", 1.15, matchboard=True, rail="#7a5030", top=None, skirting="#5a3c26")),
        "maple": (1.5, 30, lambda r: (cv.boards(r, "#c2a072", 0.09), r.light(r.noise(1.6, 0.4) ** 2, "#ffffff", 0.22))),
        "ceiling": (2.0, 24, lambda r: cv.boards(r, "#b98f62", 0.16)),
        "roof": (3.0, 26, lambda r: cv.slate(r, "#4a4e52", 0.24, 0.5, moss=0.25)), "paving": (1.5, 28, lambda r: cv.ground(r, "#9a968d", joint=1.4))})

    r = b.piece(8.4, 1.3, 42, name="amber glass band")
    r.fill("#7a5030")
    for i in range(6):
        a = 1.4 * i
        cv.lights(r, a + 0.07, 0.24, a + 1.33, 1.16, 1, 1, "#7a5030", 0.03, (0.0,), i, 0.8)
        amber(r, a + 0.07, 0.24, a + 1.33, 1.16, 5, 3, i)
        r.light(r.box(a, 0, a + 0.02, 1.3), "#ffe0b0", 0.3)
    r.fill("#33302c", r.box(0, 0.0, 8.4, 0.2))
    k["band"] = r

    def top(r, x0, y0, x1, y1):
        y = y0 + (y1 - y0) * 0.77
        amber(r, x0 + 0.05, y + 0.03, (x0 + x1) / 2 - 0.03, y1 - 0.05, 4, 2)
        amber(r, (x0 + x1) / 2 + 0.03, y + 0.03, x1 - 0.05, y1 - 0.05, 4, 2, 2)
    tall = outer_window(b, 2.1, 2.45, 2, 1, "#6b4728", "#7a5030", px=46, blinds=(0.0, 0.0), seed=1.0, glow=0.6, extra=top, meet=0.77, joints=0, sides=0.09, sill=0.12, head=0.12, name="hall window")
    tall_in = inner_window(b, 2.1, 2.45, 2, 1, frame="#7a5030", wall="#ece5d5", px=30, meet=0.77, seed=1.0, name="hall window inside")
    small = outer_window(b, 1.9, 1.6, 2, 1, "#6b4728", "#7a5030", px=40, blinds=(0.25, 0.0), seed=2.0, glow=0.3, meet=0.7, joints=0, sides=0.09, sill=0.12, head=0.12, name="side window")
    small_in = inner_window(b, 1.9, 1.6, 2, 1, frame="#7a5030", wall="#ece5d5", px=24, meet=0.7, seed=2.0, name="side window inside")
    b.windows = {(2.1, 2.45): (tall, tall_in)}
    for q in ((2.0, 1.7), (1.5, 1.7), (1.6, 1.4), (1.8, 1.4), (2.2, 1.4)):
        b.windows[q] = (small, small_in)

    r = b.piece(4.2, 0.55, 50, name="hall sign")
    cv.signboard(r, "TERN STREET HALL", "#f1ead9", "#5a3c26", edge="#7a5030", second="ALL WELCOME  WIPE YOUR FEET", serif=False)
    k["sign"] = r
    r = b.piece(1.15, 0.86, 76, name="notice board")
    r.fill("#6b4728")
    r.fill("#f1ead9", r.box(0.06, 0.06, 1.09, 0.80))
    for i, (t, h, c) in enumerate((("TUESDAY", 0.10, "#8c2f26"), ("CHOIR", 0.10, "#26221f"), ("WEDNESDAY", 0.10, "#8c2f26"), ("QUIET", 0.10, "#26221f"))):
        r.letters(t, 0.575, 0.64 - 0.17 * i, h, c, thick=0.22, thin=0.16, gap=0.22, serif=False)
    k["notice"] = r
    r = b.piece(2.4, 2.9, 34, name="fireplace")
    cv.rock(r, "#968e80", 0.24, 0.42)
    r.fill("#1a1512", r.box(0.6, 0.0, 1.8, 1.0))
    r.fill("#4a2f1f", r.box(0.75, 0.08, 1.65, 0.24))
    for x, h in ((0.85, 0.3), (1.05, 0.5), (1.25, 0.38), (1.45, 0.26)):
        r.fill("#e8842a", r.poly([(x - 0.09, 0.2), (x + 0.12, 0.2), (x + 0.02, 0.2 + h)]))
        r.fill("#f8d060", r.poly([(x - 0.04, 0.2), (x + 0.07, 0.2), (x + 0.02, 0.2 + h * 0.55)]))
    r.fill("#7a5030", r.box(0.2, 1.2, 2.2, 1.36))
    r.light(r.box(0.2, 1.33, 2.2, 1.36), "#ffffff", 0.3)
    r.fill("#6a5030", r.box(0.7, 1.6, 1.7, 2.35))                                  # the church, by someone's aunt
    r.fill("#a9c4cc", r.box(0.76, 1.66, 1.64, 2.29))
    r.fill("#7a9a58", r.box(0.76, 1.66, 1.64, 1.84))
    r.fill("#5a3c26", r.poly([(0.95, 1.78), (1.45, 1.78), (1.2, 2.24)]))
    k["fire"] = r
    r = b.piece(2.4, 0.46, 34, name="bench")
    r.fill("#2a211a")
    r.fill("#a87e50", r.box(0, 0.38, 2.4, 0.46) + r.box(0.12, 0, 0.22, 0.4) + r.box(1.15, 0, 1.25, 0.4) + r.box(2.18, 0, 2.28, 0.4) + r.box(0.12, 0.14, 2.28, 0.2))
    k["bench"] = r
    r = b.piece(1.5, 1.2, 40, name="piano")
    r.fill("#5a3a22")
    r.mottle(1.2, 0.2, 0.1)
    r.raised(0.05, 0.1, 1.45, 0.55, 0.03)
    r.raised(0.05, 0.82, 1.45, 1.15, 0.03)
    r.fill("#f1ead9", r.box(0.08, 0.64, 1.42, 0.76))
    for i, x in enumerate(np.arange(0.12, 1.4, 0.045)):
        if i % 7 not in (2, 6):
            r.fill("#1a1512", r.box(x, 0.69, x + 0.025, 0.76))
    r.fill("#f1ead9", r.box(0.55, 0.84, 0.78, 1.10) + r.box(0.80, 0.84, 1.02, 1.10))
    k["piano"] = r
    r = b.piece(4.4, 0.94, 36, name="kitchen range")
    r.fill("#c2c8cc")
    for i in range(4):
        a = 0.05 + 1.09 * i
        if i == 1:
            r.fill("#2d3236", r.box(a, 0.06, a + 1.0, 0.78))
            r.fill("#4a3020", r.box(a + 0.15, 0.2, a + 0.85, 0.55))
            r.fill("#c2c8cc", r.box(a + 0.12, 0.62, a + 0.88, 0.66))
        else:
            r.raised(a, 0.08, a + 0.52, 0.78, 0.02)
            r.raised(a + 0.54, 0.08, a + 1.04, 0.78, 0.02)
    r.fill("#8d969b", r.box(0, 0.86, 4.4, 0.94))
    for x in np.arange(1.25, 2.1, 0.17):
        r.fill("#1a1512", r.oval(x, 0.82, 0.03, 0.03))
    k["range"] = r
    r = b.piece(2.6, 1.0, 38, name="plates")
    cv.shelves(r, 0, 0, 2.6, 1.0, 2, lambda q, a, c, y, h, i: [(q.fill("#e9e4d6", q.oval(x, y + h * 0.42, h * 0.40, h * 0.42)), q.fill("#6f94a4", np.maximum(q.oval(x, y + h * 0.42, h * 0.32, h * 0.34) - q.oval(x, y + h * 0.42, h * 0.27, h * 0.29), 0))) for x in np.arange(a + 0.15, c - 0.1, 0.25)], back="#8a6440")
    k["plates"] = r
    r = b.piece(2.0, 1.1, 34, name="pin board")
    cv.pinned(r, n=8)
    k["pins"] = r

    b.doors = {}
    for key, c, n in (("door", "#7a5030", "hall door"), ("yard", "#5f7a6a", "kitchen door")):
        r = b.piece(1.0, 2.35, 38, name=n)
        cv.panel_door(r, c, glass=True)
        b.doors[key] = r
    b.plains(PLAIN)
    b.tables = cv.tables(b, "#cfc4a8", "#4c5860")
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "beam", "beam", "beam"
    return k


def build():
    oc.reset()

    def hall(x, y, z):
        return X0 + 0.1 < x < X1 - 0.1 and Z0 + 0.1 < z < Z1 - 0.1 and 0 <= y < (low(z) if z < ZS - 0.02 else high(z)) - 0.14
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1962), [hall], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "maple")
    b.skirt(X0, X1, Z0, Z1, "footing", out=0.03)
    b.pad(-8.6, 8.6, Z1, Z1 + 1.8, "paving", edge="paving")
    b.pad(-4.8, 7.8, Z0 - 1.7, Z0, "paving", edge="paving")

    # --- the walls: fieldstone to the sills, cedar over ---
    def two(along, at, a, c, top, gaps, out):
        glass = [g for g in gaps if g[2] > 0.1]
        doors = [g for g in gaps if g[2] < 0.1]
        old.wall(b, along, at, a, c, SILL, "stone", doors, line="lined", out=out, t=T)
        old.wall(b, along, at, a, c, top, "cedar", [(u, w, SILL, h) for u, w, _, h in doors] + glass, bottom=SILL, line="lined", out=out, glazed=glass, base=SILL, t=T)
        way = (("s", "n") if along == "x" else ("e", "w"))[0 if out > 0 else 1]
        cuts = [a] + [q for u, w, _, _ in doors for q in (u - w / 2 - 0.15, u + w / 2 + 0.15)] + [c]
        for p, q in zip(cuts[::2], cuts[1::2]):
            b.rect(way, p, q, SILL - 0.05, SILL + 0.05, at + out * (T / 2 + 0.03), "cap")
    main, rear = (4.8, 1.6, 0.0, 2.38), (5.2, 1.25, 0.0, 2.3)
    two("x", fz, X0, X1, high(Z1) - 0.1, [(x, 2.1, SILL + 0.001, SILL + 2.451) for x in (-5.6, -2.6, 0.4)] + [main], 1)
    two("x", bz, X0, X1, low(Z0) - 0.1, [rear, (1.8, 1.8, 1.15, 2.55), (-2.6, 2.2, 1.15, 2.55)], -1)
    for at, out, n, s in ((wx, -1, (-1.8, 2.0, 1.15, 2.85), (3.6, 2.0, 1.15, 2.85)), (ex, 1, (-3.2, 1.6, 1.25, 2.65), (4.2, 1.5, 1.15, 2.85))):
        two("z", at, Z0, ZS, [(Z0, low(Z0) - 0.1), (ZS, low(ZS) - 0.1)], [n], out)
        two("z", at, ZS, Z1, [(ZS, high(ZS) - 0.1), (Z1, high(Z1) - 0.1)], [s], out)
    old.door(b, "x", fz, 1, main, m, leaves=2, t=T)
    old.door(b, "x", bz, -1, rear, m, leaf="yard", t=T)

    # --- the two roofs and the glass between them ---
    a, c = X0 - 0.4, X1 + 0.4
    b.slope([(a, low(ZS + 0.05), ZS + 0.05), (c, low(ZS + 0.05), ZS + 0.05), (c, low(Z0 - 0.45), Z0 - 0.45), (a, low(Z0 - 0.45), Z0 - 0.45)], "roof", under="ceiling", edge="trim", thick=TH, edges=(1, 2, 3))
    b.slope([(a, high(Z1 + 0.5), Z1 + 0.5), (c, high(Z1 + 0.5), Z1 + 0.5), (c, high(ZS - 0.35), ZS - 0.35), (a, high(ZS - 0.35), ZS - 0.35)], "roof", under="ceiling", edge="trim", thick=TH)
    for p in (X0, 0.0):
        b.show("n", p, p + 8.4, 4.98, 6.28, ZS, k["band"])
        b.show("s", max(p, X0 + T), min(p + 8.4, X1 - T), 4.98, 6.28, ZS + 0.12, k["band"])
    b.rect("d", X0 + T, X1 - T, ZS, ZS + 0.12, 4.98, "beam")
    b.hit((0.0, 5.65, ZS + 0.06), (X1 - X0, 1.35, 0.12))
    for x in (-5.6, -2.8, 0.0):                                                  # the beams, seen from the tables
        b.bar((x, low(Z0 + T) - TH - 0.13, Z0 + T), (x, low(ZS) - TH - 0.13, ZS + 0.06), 0.16, 0.28, "beam")
    for x in (-5.6, -2.8, 0.0, 2.8, 5.6):
        b.bar((x, high(ZS + 0.12) - TH - 0.13, ZS + 0.12), (x, high(Z1 - T) - TH - 0.13, Z1 - T), 0.16, 0.28, "beam")
    b.block((X0 - 0.22, 3.4, -5.4), (0.95, 6.8, 1.45), "stone", solid=True, sides="nsew")
    b.block((X0 - 0.22, 6.86, -5.4), (1.12, 0.14, 1.62), "cap", sides="nsewud")

    # --- the porch ---
    b.slope([(2.1, 2.88, Z1 + 1.85), (8.45, 2.88, Z1 + 1.85), (8.45, 3.45, Z1), (2.1, 3.45, Z1)], "roof", under="ceiling", edge="beam", thick=0.16, edges=(0, 1, 3))
    for x in (2.35, 5.95, 8.15):
        b.post(x, Z1 + 1.65, 0.04, 2.77, 0.18, "beam")
    b.block((5.27, 3.16, Z1 + 1.8), (4.2, 0.55, 0.08), "beam", pics={"s": k["sign"]}, sides="nsewud")
    b.block((4.8, 2.92, Z1 + 0.9), (0.36, 0.16, 0.36), "lamp", sides="nsewd")
    b.show("s", 6.175, 7.325, 1.2, 2.06, Z1 + 0.05, k["notice"])
    b.slope([(4.28, 2.42, Z0 - 0.98), (4.28, 2.62, Z0), (6.12, 2.62, Z0), (6.12, 2.42, Z0 - 0.98)], "roof", under="ceiling", edge="beam", thick=0.1, edges=(0, 2, 3))

    # --- the kitchen: two walls, a hatch, a lid ---
    door, hatch, south = (-1.6, 1.22, 0.0, 2.25), (-4.6, 2.8, 1.05, 2.2), (5.4, 1.3, 0.0, 2.25)
    old.wall(b, "z", KX, Z0 + T, KZ, KY, "lined", [door, hatch], t=0.18, line="lined", base=0.04)
    old.wall(b, "x", KZ, KX, X1 - T, KY, "lined", [south], t=0.18, line="lined", base=0.04)
    b.rect("w", KZ, KZ + 0.09, 0.04, KY, KX - 0.09, "lined", base=0.04)
    b.rect("s", KX - 0.09, KX, 0.04, KY, KZ + 0.09, "lined", base=0.04)
    b.rect("d", KX, X1 - T, Z0 + T, KZ, KY - 0.03, "plaster")
    b.rect("u", KX - 0.09, X1 - T, Z0 + T, KZ + 0.09, KY, "wood")
    b.hit(((KX + X1 - T) / 2, KY - 0.02, (Z0 + T + KZ) / 2), (X1 - T - KX, 0.06, KZ - Z0 - T))
    b.block((KX, 1.03, -4.6), (0.56, 0.06, 2.86), "steel", solid=True, sides="nsewud")
    b.block((7.35, 0.5, -4.2), (0.72, 0.92, 4.4), "steel", solid=True, pics={"w": k["range"]}, sides="nsewu")
    b.block((7.72, 2.2, -5.0), (0.8, 0.5, 1.4), "steel", sides="nswud")
    b.show("s", 2.95, 4.4, 1.35, 2.35, Z0 + T + 0.03, k["plates"].uv(0, 0, 1.45, 1.0))
    b.show("n", 6.3, 7.9, 1.35, 2.35, KZ - 0.12, k["plates"].uv(0, 0, 1.6, 1.0))

    # --- the hall: the stage, the piano, the fire, supper for forty ---
    b.block((-7.25, 0.13, 0.4), (1.7, 0.22, 5.2), "stage", solid=True, sides="nseu")
    b.block((-6.65, 0.76, 0.4), (0.5, 1.04, 0.6), "wood", solid=True, sides="nsewu")
    b.block((X0 + T + 0.31, 0.84, 2.1), (0.62, 1.2, 1.5), "beam", solid=True, pics={"e": k["piano"]}, sides="nseu")
    b.show("e", -6.6, -4.2, 0.04, 2.94, X0 + T + 0.05, k["fire"])
    for x in (-3.6, -0.4):
        for z in (-3.2, 2.8):
            b.table_at(x, 0.04, z, 1.0, 3.2)
            for d in (-0.78, 0.78):
                b.block((x + d, 0.27, z), (0.34, 0.46, 2.4), "wood", solid=True, pics={"e": k["bench"], "w": k["bench"]}, sides="nsewu")
    b.show("s", 6.2, 8.0, 1.3, 2.3, KZ + 0.12, k["pins"])
    for x, z in ((-5.0, -3.5), (-1.4, -3.5), (-5.0, 4.0), (-1.4, 4.0), (5.2, 4.0)):
        y = (low(z) if z < ZS else high(z)) - TH
        b.block((x, 3.0, z), (0.4, 0.22, 0.4), "lamp", sides="nsewud")
        b.block((x, (3.11 + y) / 2, z), (0.03, y - 3.11, 0.03), "iron", sides="nsew")
    b.block((5.4, KY - 0.08, -3.4), (1.3, 0.09, 0.4), "lamp", sides="nsewd")

    # --- behind: a table on the grass's edge ---
    b.table_at(-3.2, 0.04, Z0 - 1.0, 1.85, 0.7)
    b.block((-3.2, 0.27, Z0 - 0.38), (1.8, 0.46, 0.28), "wood", solid=True, pics={"n": k["bench"]}, sides="nsewu")

    notes = ("Tern Street's parish hall, 1962: 16.8 x 15.2 m, two shed roofs, the high one 6.5 m, amber glass between them. A step-free "
             "double door 1.6 x 2.4 m under a porch, a kitchen with a serving hatch and its own door to the yard, a low stage, four "
             "tables. One image, 1024 across, painted by the script; the cedar is the role `wall`, for the game to tint. The room is "
             "a part of its own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, high(Z1) - 0.2, ZS, Z1, "s", proud=0.3)
        f.box(X0, X1, 0, low(Z0) - 0.2, Z0, ZS, "n", proud=0.3)
        for x, s in ((X0, -1), (X1, 1)):
            f.poly([(x, 0, Z0), (x, 0, ZS), (x, low(ZS), ZS), (x, low(Z0), Z0)], (s, 0, 0), proud=0.3)
            f.poly([(x, 0, ZS), (x, 0, Z1), (x, high(Z1), Z1), (x, high(ZS), ZS)], (s, 0, 0), proud=0.3)
        f.poly([(a, low(ZS), ZS), (c, low(ZS), ZS), (c, low(Z0 - 0.45), Z0 - 0.45), (a, low(Z0 - 0.45), Z0 - 0.45)], (0, 1, 0), proud=0.3)
        f.poly([(a, high(Z1 + 0.5), Z1 + 0.5), (c, high(Z1 + 0.5), Z1 + 0.5), (c, high(ZS - 0.35), ZS - 0.35), (a, high(ZS - 0.35), ZS - 0.35)], (0, 1, 0), proud=0.3)
        f.poly([(X0, low(ZS), ZS), (X1, low(ZS), ZS), (X1, high(ZS), ZS), (X0, high(ZS), ZS)], (0, 0, -1), proud=0.3)
        f.box(X0 - 0.7, X0 + 0.25, 0, 6.9, -6.12, -4.68, "nsewu", proud=0.3)
        f.poly([(2.1, 2.88, Z1 + 1.85), (8.45, 2.88, Z1 + 1.85), (8.45, 3.45, Z1), (2.1, 3.45, Z1)], (0, 1, 0), proud=0.6, deep=0.2)
        f.poly([(3.17, 2.88, Z1 + 1.86), (7.37, 2.88, Z1 + 1.86), (7.37, 3.44, Z1 + 1.86), (3.17, 3.44, Z1 + 1.86)], (0, 0, 1), proud=0.2, deep=0.3)
        for x in (2.35, 5.95, 8.15):
            f.poly([(x - 0.1, 0, Z1 + 1.74), (x + 0.1, 0, Z1 + 1.74), (x + 0.1, 2.85, Z1 + 1.74), (x - 0.1, 2.85, Z1 + 1.74)], (0, 0, 1), proud=0.2, deep=0.3)
    b.unflicker = True
    b.finish(notes, tints={"wall": "#a3744a"}, shots=(("front", 326, 14, 0.95), ("back", 146, 18, 0.95)), middle=(0.0, 2.9, 0.2), far=far,
             eyes=((-2.6, 1.7, 17.0, 0), (5.5, 1.7, 14.5, 0), (4.8, 1.7, 6.6, 310), (1.6, 1.7, -6.6, 220), (3.4, 1.7, -0.2, 40), (-1.9, 1.7, -4.5, 270), (0.0, 1.7, -17.0, 180)))


if __name__ == "__main__":
    build()
