"""Oxgate east side: the garden centre and feed store, painted (`oxgate_garden_centre`).

    python3 art/build.py oxgate_garden_centre

A barn-red feed store under a tin roof, 20 x 11.6 m, a porch along its front and a loading door at the west end;
a glasshouse, 15.5 x 10.4 m, joined to its east side; and behind both a fenced yard of gravel, bins of bark and
compost, young trees and pots. One family has kept it since 1931 and paints it when somebody retires.

Roofs, porch, posts, fence, benches, pots, trees and the bins are shapes. Boards and battens, glazing bars and
what grows behind them, sacks, seed racks, tin and lettering are paint.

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

NAME = "oxgate_garden_centre"
X0, X1, Z0, Z1 = -18.0, 2.0, -1.2, 10.4          # the store
GX, G0, G1 = 17.5, -0.6, 9.8                     # the glasshouse, from the store's wall to here
YZ = -10.2                                       # the yard's back fence
T = 0.26
EAVE, RIDGE, ZM = 4.36, 6.55, 4.6
GE, GR, GM = 2.8, 4.65, 4.6

PLAIN = {
    "cream": "#e5dfd0", "tin": "#7d858b", "tin_dark": "#4c5358", "cedar": "#87603c", "dark": "#5c4128", "steel": "#b4bec5", "clay": "#b85d38", "blue": "#35627d", "gravel_": "#aba596", "bark": "#4a3525",
    "compost": "#6b5538", "lamp": "#f5e6b4", "reveal": "#c9bfac", "frame": "#e5dfd0", "soil": "#3a2a1e", "plaster": "#b08a5e", "trunk": "#6b4a30",
}


def seeds(r, x0, y0, x1, y1):
    """Inside the feed store: bags along the bottom, packets above, tools on the back wall."""
    r.fill("#a07a50", r.box(x0, y0 + 0.5, x1, y1), 0.5)
    for i, x in enumerate(np.arange(x0 + 0.05, x1 - 0.4, 0.46)):
        c = ("#d9cba4", "#4f7a54", "#c0823a", "#e6dcc0")[i % 4]
        r.fill(c, r.box(x, y0, x + 0.42, y0 + 0.55))
        r.fill("#7a2f26" if i % 2 else "#efe8d6", r.box(x + 0.06, y0 + 0.16, x + 0.36, y0 + 0.36))
        r.shade(r.box(x + 0.40, y0, x + 0.44, y0 + 0.55), op.NIGHT, 0.6)
    for j in range(2):
        y = y0 + 0.72 + 0.30 * j
        r.fill("#5c4128", r.box(x0, y - 0.03, x1, y))
        for x in np.arange(x0 + 0.05, x1 - 0.15, 0.17):
            r.fill(("#efe8d6", "#e0b45a", "#c0533a", "#7fa060", "#8a5a8a")[int(r.rng.integers(5))], r.box(x, y, x + 0.14, y + 0.21))
    for x in np.arange(x0 + 0.4, x1 - 0.2, 0.62):                                   # rakes and spades hung up
        r.fill("#8a6240", r.box(x, y1 - 0.62, x + 0.035, y1 - 0.06))
        r.fill("#59636a", r.box(x - 0.10, y1 - 0.62, x + 0.13, y1 - 0.50))


def potted(r, x0, y0, x1, y1):
    """The other window: plants in pots on steps, a watering can."""
    r.fill("#a07a50", r.box(x0, y0 + 0.5, x1, y1), 0.45)
    for j in range(3):
        y = y0 + 0.08 + 0.42 * j
        r.fill("#87603c", r.box(x0, y - 0.05, x1, y))
        for i, x in enumerate(np.arange(x0 + 0.22 + 0.1 * (j % 2), x1 - 0.15, 0.40)):
            c = ("#4d8237", "#5f9a45", "#3f6a34")[(i + j) % 3]
            for q in range(5):
                r.fill(c, r.oval(x + 0.07 * math.cos(q * 1.4), y + 0.24 + 0.06 * math.sin(q * 1.9), 0.09, 0.08))
            for q in range(3):
                r.fill(("#d4a22f", "#c84a40", "#efe8d6", "#a05a9a")[(i + 2 * j) % 4], r.oval(x - 0.08 + 0.08 * q, y + 0.29 + 0.03 * (q % 2), 0.032, 0.03))
            r.fill("#b85d38", r.poly([(x - 0.07, y), (x + 0.07, y), (x + 0.10, y + 0.15), (x - 0.10, y + 0.15)]))
    r.fill("#59809a", r.box(x1 - 0.75, y1 - 0.58, x1 - 0.42, y1 - 0.28) + r.poly([(x1 - 0.42, y1 - 0.52), (x1 - 0.18, y1 - 0.26), (x1 - 0.22, y1 - 0.22), (x1 - 0.42, y1 - 0.42)]))


def panes(r, cols, rows, inside=False, green=0.5, seed=0):
    """Old greenhouse glass: white bars, whitewash left from last summer, the green behind it."""
    rng = np.random.default_rng(seed)
    r.fill("#a9c4c6" if not inside else "#b9d2da")
    r.light(op.ramp(r.Y, r.mh * 0.3, r.mh) * np.ones((r.ny, r.nx), np.float32), "#e8f2f2", 0.45)
    if not inside:
        for _ in range(int(r.mw * r.mh * 9 * green)):
            x, y = rng.uniform(0, r.mw), rng.uniform(0, r.mh * 0.75) ** 1.0
            r.fill(("#5f8f52", "#7fa860", "#4a7746", "#9ab46a")[int(rng.integers(4))], r.oval(x, y, rng.uniform(0.08, 0.26), rng.uniform(0.08, 0.22), 0.8), 0.45 * (1 - y / r.mh))
    else:
        for x in np.arange(0, r.mw, 0.5):
            r.fill("#8aa870", r.oval(x, r.mh * 0.1, 0.5, r.mh * (0.12 + 0.08 * math.sin(x * 2.1 + seed)), 0.6), 0.7)
    for i in range(cols):
        for j in range(rows):
            a, c, y0, y1 = r.mw * i / cols, r.mw * (i + 1) / cols, r.mh * j / rows, r.mh * (j + 1) / rows
            q = rng.uniform(-0.18, 0.22)
            (r.light if q > 0 else r.shade)(r.box(a, y0, c, y1), "#f4f8f4" if q > 0 else "#4a6a6a", abs(q))
            if rng.random() < 0.3:
                r.light(r.poly([(a, y0), (a + (c - a) * 0.4, y0), (c, y1), (a + (c - a) * 0.6, y1)]), "#ffffff", 0.25)
    for j in range(1, rows):
        r.fill("#dfe5e2", r.box(0, r.mh * j / rows - 0.02, r.mw, r.mh * j / rows + 0.02))
    for i in range(cols + 1):
        x = r.mw * i / cols
        big = i % 4 == 0
        r.fill("#eef0ea" if big else "#dfe5e2", r.box(x - (0.06 if big else 0.025), 0, x + (0.06 if big else 0.025), r.mh))
        r.shade(r.box(x + (0.06 if big else 0.025), 0, x + (0.09 if big else 0.045), r.mh), op.SOOT, 0.35)
    r.fill("#eef0ea", np.maximum(1 - r.box(0, 0.07, r.mw, r.mh - 0.07), 0))
    r.fill("#8a9a6a", r.noise(0.5, 0.25) ** 2 * op.ramp(-r.Y, -0.35, 0.0), 0.7)              # moss at the foot


def paint(b):
    k = {}

    def beams(r):                                                               # the roof from below: boards and rafters
        cv.boards(r, "#a98558", 0.16, upright=False)
        m = np.broadcast_to(((r.X / 1.25) % 1.0 < 0.10), (r.ny, r.nx)) * 1.0
        r.fill("#6b4a30", m)
        r.shade(np.broadcast_to((((r.X / 1.25) % 1.0 > 0.10) & ((r.X / 1.25) % 1.0 < 0.14)), (r.ny, r.nx)) * 1.0, op.NIGHT, 0.6)
    cv.strips(b, 30, {
        "boards": (4.4, 28, lambda r: (cv.upright(r, "wall"), cv.runs(r, 14, 4.4, (0.4, 1.4), "#8c857c", 0.3), r.shade(r.box(0, 0, r.mw, 0.5) * op.ramp(-r.Y, -0.5, 0.0), op.STAIN, 0.5)), "wall"),
        "studs": (4.4, 20, lambda r: (cv.upright(r, "#a98558", 0.2, 0.0, 0.2), [r.fill("#8a6240", r.box(x, 0, x + 0.10, 4.4)) for x in np.arange(0.0, 30, 1.25)], r.fill("#8a6240", r.box(0, 2.2, 30, 2.32)))),
        "tinroof": (6.6, 20, lambda r: (cv.seamed(r, "#7d8a90", 0.6, 14, "#7a5236"))),
        "under": (6.6, 14, beams),
        "concrete": (1.6, 28, lambda r: cv.ground(r, "#98958d", joint=1.6)), "gravel": (2.0, 28, lambda r: (r.fill("#aba596"), r.mottle(0.06, 0.06, 0.22), r.mottle(0.02, 0.02, 0.2), r.shade(r.noise(1.5, 0.7) ** 2, op.STAIN, 0.35))),
        "block": (0.86, 30, lambda r: cv.tiles(r, "#a39e93", "#97928a", 0.215)), "planks": (1.1, 30, lambda r: cv.boards(r, "#7a5638", 0.18))})
    b.paints["under"].slide = 0.0

    k["win_a"] = cv.shop_window(b, 3.6, 1.97, seeds, "#e5dfd0", 3, trim="#e5dfd0", px=44, name="seed window", seed=0.4)
    k["win_b"] = cv.shop_window(b, 3.8, 1.97, potted, "#e5dfd0", 3, trim="#e5dfd0", px=44, name="plant window", seed=1.7)
    k["win_in"] = inner_window(b, 2.4, 1.9, 3, 2, frame="#e5dfd0", wall="#a98558", px=22, meet=None, seed=1.0, name="window inside")
    b.windows = {(2.2, 1.55): (outer_window(b, 2.2, 1.55, 3, 2, "#e5dfd0", "#e5dfd0", px=34, blinds=(), meet=None, seed=2.0), k["win_in"])}
    b.windows[(1.6, 1.55)] = b.windows[(1.3, 1.45)] = (outer_window(b, 1.5, 1.5, 2, 2, "#e5dfd0", "#e5dfd0", px=34, blinds=(0.3, 0.0), meet=None, seed=3.0), k["win_in"])

    r = b.piece(9.4, 0.78, 44, name="store sign")
    cv.signboard(r, "HOLLER FEED AND GARDEN", "#f1ead9", "#2f5a34", edge="#8f342a", second="SEED   CHICKS   HOSE   OPINIONS")
    k["sign"] = r
    r = b.piece(3.6, 1.15, 30, name="painted gable")                                # painted straight on the boards, long ago
    cv.upright(r, "#8f342a", 0.28)
    r.letters("HAY AND FEED", 1.8, 0.62, 0.36, "#e6dcc0", thick=0.2, thin=0.13, gap=0.2)
    r.letters("SINCE 1931", 1.8, 0.2, 0.22, "#e6dcc0", thick=0.2, thin=0.13, gap=0.3)
    r.fill("#8f342a", op.ramp(r.noise(0.15, 0.5, 2), 0.62, 0.8), 0.8)
    k["gable"] = r

    r = b.piece(7.0, 1.98, 30, name="glass wall")
    panes(r, 12, 2, seed=1)
    k["glass"] = r
    r = b.piece(7.75, 5.6, 22, name="glass roof")
    panes(r, 12, 5, green=0.18, seed=2)
    k["glassroof"] = r
    r = b.piece(7.75, 5.6, 14, name="glass roof from inside")
    panes(r, 12, 5, inside=True, seed=3)
    k["glassroof_in"] = r
    r = b.piece(7.0, 1.98, 18, name="glass wall from inside")
    panes(r, 12, 2, inside=True, seed=4)
    k["glass_in"] = r
    r = b.piece(10.4, 3.83, 26, name="glass end")
    panes(r, 16, 4, green=0.35, seed=5)
    k["end"] = r

    r = b.piece(2.2, 1.0, 36, name="feed sacks")
    cv.crate(r, "#cdb98a", 5)
    for j in range(5):
        for x in (0.15 + 0.35 * (j % 2), 1.15 + 0.35 * (j % 2)):
            r.fill("#7a2f26", r.box(x, j * 0.2 + 0.05, x + 0.5, j * 0.2 + 0.15), 0.8)
    k["sacks"] = r
    r = b.piece(2.2, 1.0, 36, name="soil bags")
    cv.crate(r, "#4a7a52", 5)
    for j in range(5):
        for x in (0.1 + 0.3 * (j % 2), 1.1 + 0.3 * (j % 2)):
            r.fill("#e6d9a4", r.box(x, j * 0.2 + 0.05, x + 0.6, j * 0.2 + 0.15), 0.85)
    k["bags"] = r
    r = b.piece(4.4, 1.9, 34, name="seed rack")
    cv.shelves(r, 0, 0, 4.4, 1.9, 6, lambda q, a, c, y, h, i: [q.fill(("#efe8d6", "#e0b45a", "#c0533a", "#7fa060", "#8a5a8a", "#5f8fa0")[int(q.rng.integers(6))], q.box(x, y, x + 0.13, y + h * 0.9)) or
               q.fill(("#c84a40", "#4d8237", "#e08a2f")[int(q.rng.integers(3))], q.oval(x + 0.065, y + h * 0.5, 0.04, 0.05)) for x in np.arange(a, c - 0.12, 0.155)], back="#3a281a", wood="#87603c")
    k["seeds"] = r
    r = b.piece(3.6, 1.04, 30, name="counter")
    cv.boards(r, "#87603c", 0.16, upright=True)
    r.fill("#5c4128", r.box(0, 0.94, 3.6, 1.04) + r.box(0, 0, 3.6, 0.1))
    k["counter"] = r
    r = b.piece(4.4, 0.88, 30, name="bench")                                       # slats, and pots put by underneath
    r.fill("#2e2a22")
    for x in np.arange(0.2, 4.2, 0.36):
        r.fill("#a5522f", r.poly([(x, 0.05), (x + 0.24, 0.05), (x + 0.3, 0.34), (x - 0.06, 0.34)]))
    r.fill("#87603c", r.box(0, 0.62, 4.4, 0.88) + r.box(0, 0, 0.1, 0.88) + r.box(4.3, 0, 4.4, 0.88) + r.box(2.15, 0, 2.25, 0.88))
    r.shade(r.box(0, 0.60, 4.4, 0.64), op.NIGHT, 0.6)
    r.shade(r.box(0, 0.74, 4.4, 0.76), op.NIGHT, 0.5)
    k["bench"] = r
    for key, bl_ in (("leaf", ()), ("bloom", ("#d4a22f", "#c84a40", "#efe8d6")), ("bloom2", ("#a05a9a", "#efe8d6", "#d86a8a"))):
        r = b.piece(4.2, 0.46, 34, name={"leaf": "seedlings", "bloom": "marigolds", "bloom2": "petunias"}[key])
        cv.leaves(r, 0.10, blooms=bl_, size=0.06)
        for x in np.arange(0.0, 4.2, 0.30):
            r.fill("#b85d38", r.box(x + 0.02, 0.0, x + 0.27, 0.13))
        k[key] = r
    r = b.piece(1.2, 1.2, 34, name="leaves")
    cv.leaves(r, size=0.09)
    b.paint("leaves", r)
    r = b.piece(1.2, 1.2, 34, name="bloom top")
    cv.leaves(r, blooms=("#d4a22f", "#c84a40"), size=0.08)
    b.paint("blooms", r)
    r = b.piece(1.5, 2.2, 24, name="water tank")
    r.fill("#8f999f")
    for y in np.arange(0, 2.2, 0.11):
        r.shade(r.box(0, y, 1.5, y + 0.05), op.SOOT, 0.35)
    r.shade(op.ramp(np.abs(r.X - 0.75), 0.2, 0.75), op.NIGHT, 0.5)
    b.paint("tank", r)
    r = b.piece(1.4, 1.1, 34, name="louvres")
    r.fill("#e5dfd0")
    for y in np.arange(0.12, 0.98, 0.11):
        r.fill("#6b3a30", r.box(0.1, y, 1.3, y + 0.07))
    k["louvre"] = r

    b.doors = {}
    for key, c, n in (("door", "#5c4128", "shop door"), ("flat", "#7a5638", "yard door")):
        r = b.piece(1.0, 2.35, 34, name=n)
        cv.panel_door(r, c, glass=key == "door")
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "cream", "cream", "cedar"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1931), [cv.gabled(X0 + 0.1, X1 + 0.02, Z0 + 0.1, Z1 - 0.1, 4.51, RIDGE + 0.12, along="x", slack=0.05),
                                                                    cv.gabled(X1, GX - 0.05, G0 + 0.05, G1 - 0.05, 2.846, GR + 0.03, along="x", slack=0.03)], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "concrete")
    b.pad(X1, GX, G0, G1, "concrete")
    b.skirt(X0, X1, Z0, Z1, "concrete", sides="w", out=0.03)
    b.skirt(X1, GX, G0, G1, "concrete", sides="se", out=0.03)
    b.pad(X0 - 0.1, X1 + 0.1, Z1, Z1 + 2.1, "concrete", edge="concrete")
    b.pad(7.65, 11.85, G1, G1 + 1.8, "concrete", edge="concrete")
    b.pad(X0, GX, YZ, Z0, "gravel", edge="gravel")
    b.pad(X1, GX, Z0, G0, "gravel", sides="e", edge="gravel")

    # --- the store ---
    peak = [(Z0, EAVE), (ZM, RIDGE), (Z1, EAVE)]
    front, back = (-8.0, 1.6, 0.0, 2.38), (-6.5, 1.6, 0.0, 2.35)
    old.wall(b, "x", fz, X0, X1, EAVE, "boards", [front, (-13.6, 3.6, 0.88, 2.85, k["win_a"], k["win_in"]), (-2.4, 3.8, 0.88, 2.85, k["win_b"], k["win_in"])], line="studs", out=1, t=T)
    old.door(b, "x", fz, 1, front, m, leaves=2, t=T)
    g = [(-13.2, 2.2, 1.1, 2.65), (-1.4, 1.6, 1.1, 2.65)]
    old.wall(b, "x", bz, X0, X1, EAVE, "boards", [back] + g, line="studs", out=-1, glazed=g, t=T)
    old.door(b, "x", bz, -1, back, m, leaves=2, leaf="flat", t=T)
    load, g = (4.6, 2.4, 0.0, 2.65), (-0.1, 1.3, 1.15, 2.6)
    old.wall(b, "z", wx, Z0, Z1, peak, "boards", [load, g], line="studs", out=-1, glazed=[g], t=T)
    b.casing("z", wx, load, -1, "cream", t=T)
    b.block((X0 - 0.18, 2.84, 4.6), (0.36, 0.34, 2.7), "tin_dark", sides="nswud")
    b.show("w", 2.8, 6.4, 3.25, 4.4, X0 - 0.03, k["gable"])
    through = (4.6, 1.55, 0.0, 2.32)
    old.wall(b, "z", ex, Z0, Z1, peak, "boards", [through], line="studs", out=1, t=T)
    b.casing("z", ex, through, 1, "cream", t=T)
    for s in (1, -1):                                                            # the tin roof
        z = ZM + s * 6.1
        b.slope([(X0 - 0.25, EAVE, z), (X1 + 0.25, EAVE, z), (X1 + 0.25, RIDGE + 0.12, ZM), (X0 - 0.25, RIDGE + 0.12, ZM)], "tinroof", under="under", edge="cream", thick=0.12, edges=(0, 1, 3))
    b.block((-8.0, RIDGE + 0.36, ZM), (3.2, 0.9, 1.15), "boards", sides="nsew", pics={"e": k["louvre"], "w": k["louvre"]})
    for s in (1, -1):
        b.slope([(-9.75, RIDGE + 0.76, ZM + s * 0.72), (-6.25, RIDGE + 0.76, ZM + s * 0.72), (-6.25, RIDGE + 1.22, ZM), (-9.75, RIDGE + 1.22, ZM)], "tin_dark", under="dark", edge="cream", thick=0.06, edges=(0, 1, 3), solid=False)
    for x, w in ((-9.6, "w"), (-6.4, "e")):
        b.poly([(x, RIDGE + 0.76, ZM - 0.575), (x, RIDGE + 0.76, ZM + 0.575), (x, RIDGE + 1.18, ZM)], "cream", look=(-1 if w == "w" else 1, 0, 0))

    # --- the porch ---
    b.slope([(X0 - 0.1, 2.82, Z1 + 2.15), (X1 + 0.1, 2.82, Z1 + 2.15), (X1 + 0.1, 3.38, Z1), (X0 - 0.1, 3.38, Z1)], "tinroof", under="under", edge="cream", thick=0.14, edges=(0, 1, 3))
    for x in (-17.5, -12.6, -9.4, -6.6, -1.8, 1.6):
        b.post(x, Z1 + 1.95, 0.04, 2.75, 0.18, "cedar")
        for s in (-1, 1):
            if X0 < x + s * 0.5 < X1:
                b.bar((x, 2.25, Z1 + 1.95), (x + s * 0.45, 2.7, Z1 + 1.95), 0.08, 0.08, "cedar")
    b.block((-8.0, 3.78, Z1 + 0.06), (9.4, 0.78, 0.08), "cream", pics={"s": k["sign"]}, sides="nsewu")
    b.block((-15.2, 0.4, Z1 + 1.05), (2.2, 0.72, 1.1), "blue", solid=True, pics={w: k["bags"] for w in "sew"} | {"u": k["bags"]})
    for x in (-10.1, -5.9):
        b.turned(x, Z1 + 1.65, [(0.04, 0.34), (0.56, 0.4)], "dark", n=8, solid=1.0)
        b.turned(x, Z1 + 1.65, [(0.5, 0.36), (0.72, 0.44), (0.98, 0.0)], "blooms", n=6)

    # --- the glasshouse: low block walls, painted panes, three doors ---
    door = (9.75, 1.5, 0.0, 2.3)
    for z, out, way, other in ((G1 - 0.1, 1, "s", "n"), (G0 + 0.1, -1, "n", "s")):
        b.wall("x", z, X1, GX, 0.0, 0.82, out, "block", "block", gaps=[(9.75, 1.5, 0.0, 2.3)], t=0.2, cap="cream", base=0.0, line_base=0.0)
        for a, c in ((X1, 9.0), (10.5, GX)):
            b.show(way, a, c, 0.82, GE, z + out * 0.04, k["glass"])
            b.show(other, a, c, 0.82, GE, z - out * 0.04, k["glass_in"])
            b.hit(((a + c) / 2, (0.82 + GE) / 2, z), (c - a, GE - 0.82, 0.12))
        b.show(way, 9.0, 10.5, 2.3, GE, z + out * 0.04, k["glass"].uv(0.58, 1.48, 2.33, 1.98))
        b.show(other, 9.0, 10.5, 2.3, GE, z - out * 0.04, k["glass_in"].uv(0.58, 1.48, 2.33, 1.98))
        b.hit((9.75, (2.3 + GE) / 2, z), (1.5, GE - 2.3, 0.12))
        b.casing("x", z, door, out, "steel", wide=0.09, t=0.2)
    b.wall("z", GX - 0.1, G0, G1, 0.0, 0.82, 1, "block", "block", t=0.2, cap="cream", base=0.0, line_base=0.0)
    for x, flip, r in ((GX - 0.04, False, k["end"]), (GX - 0.12, True, k["end"])):
        spot = [(G0, 0.82), (G1, 0.82), (G1, GE), (GM, GR), (G0, GE)]
        u0, v0, u1, v1 = r.uv()
        uv = [(u0 + (u1 - u0) * ((G1 - z) / (G1 - G0)), v0 + (v1 - v0) * (y - 0.82) / 3.83) for z, y in spot]
        pts = [(x, y, z) for z, y in spot]
        b._add(pts if flip else pts[::-1], uv if flip else uv[::-1])
    b.hit((GX - 0.08, (0.82 + GE) / 2, GM), (0.12, GE - 0.82, G1 - G0))
    b.hit((GX - 0.08, (GE + GR) / 2, GM), (0.12, GR - GE, 4.0))
    for s in (1, -1):
        z = GM + s * 5.28
        for i in range(2):
            a, c = X1 + 0.05 + 7.75 * i, X1 + 0.05 + 7.75 * (i + 1)
            q = [(a, GE, z), (c, GE, z), (c, GR + 0.03, GM), (a, GR + 0.03, GM)] if s > 0 else [(c, GE, z), (a, GE, z), (a, GR + 0.03, GM), (c, GR + 0.03, GM)]
            b.picture(q, k["glassroof"].uv())
            b.picture([(x, y - 0.06, zz) for x, y, zz in (q[1], q[0], q[3], q[2])], k["glassroof_in"].uv())
        P = [(X1, GE, z), (GX + 0.1, GE, z), (GX + 0.1, GR + 0.03, GM), (X1, GR + 0.03, GM)]
        b.loft([(x, y - 0.1, zz) for x, y, zz in P], P, solid=True, seen=False)
        b.poly([P[0], P[1], (GX + 0.1, GE - 0.08, z), (X1, GE - 0.08, z)], "cream", look=(0, 0, s))
        b.poly([P[1], P[2], (GX + 0.1, GR - 0.06, GM), (GX + 0.1, GE - 0.08, z)], "cream", look=(1, 0, 0))
    b.block(((X1 + GX) / 2 + 0.05, GR + 0.05, GM), (GX - X1 + 0.1, 0.1, 0.16), "cream", sides="nseu")

    # --- the store inside ---
    b.block((-11.8, 0.56, 7.2), (3.6, 1.04, 0.78), "cedar", solid=True, pics={"n": k["counter"], "s": k["counter"]})
    b.block((-12.6, 1.22, 7.2), (0.44, 0.3, 0.4), "tin_dark")
    for x, z, p, c in ((-14.8, 1.6, "sacks", "gravel_"), (-11.4, 1.6, "bags", "compost"), (-14.8, -0.1, "sacks", "gravel_")):
        b.block((x, 0.52, z), (2.1, 0.96, 1.4), c, solid=True, pics={w: k[p] for w in "nsewu"})
    for x in (-3.8, -0.8):
        b.block((x, 0.99, 2.2), (0.76, 1.9, 4.4), "dark", solid=True, pics={"e": k["seeds"], "w": k["seeds"]})
    for x in (-13.0, -8.0, -3.0):
        b.block((x, 4.2, ZM), (0.5, 0.14, 0.5), "lamp", sides="nsewd")
        b.block((x, 5.4, ZM), (0.03, 2.3, 0.03), "dark", sides="nsew")

    # --- the benches ---
    for x, z, w, (p, q) in ((5.6, 7.2, 4.4, ("leaf", "bloom")), (13.8, 4.6, 6.6, ("bloom2", "leaf")), (5.6, 1.8, 4.4, ("bloom", "leaf"))):
        b.block((x, 0.48, z), (w, 0.88, 1.35), "cedar", solid=True, pics={"n": k["bench"], "s": k["bench"], "e": k["bench"].uv(0, 0, 1.35, 0.88), "w": k["bench"].uv(0, 0, 1.35, 0.88)})
        for dz, pic in ((-0.32, p), (0.32, q)):
            b.block((x, 1.12, z + dz), (w - 0.3, 0.4, 0.5), "leaves", pics={"n": k[pic], "s": k[pic], "u": k[pic].uv(0, 0.14, 4.2, 0.46), "e": k[pic].uv(0, 0, 0.5, 0.46), "w": k[pic].uv(0, 0, 0.5, 0.46)}, sides="nsewu")

    # --- the yard ---
    rail = lambda p, q: b.rail((p[0], 0.0, p[1]), (q[0], 0.0, q[1]), "cedar", h=1.4, every=2.4, bars=2, post="dark", thick=0.12)
    rail((X0, Z0), (X0, YZ))
    rail((GX, G0), (GX, YZ))
    rail((X0, YZ), (0.5, YZ))
    rail((3.9, YZ), (GX, YZ))
    b.block((0.58, 0.76, YZ + 0.85), (0.08, 1.3, 1.65), "planks", sides="nsewu")
    for x, c in ((-15.2, "gravel"), (-11.6, "bark"), (-8.0, "compost")):          # bins of gravel, bark and compost
        b.block((x, 0.59, YZ + 1.35), (3.1, 1.1, 2.2), "planks", solid=True)
        z0, z1 = YZ + 0.35, YZ + 2.35
        p, t = [(x - 1.45, 1.145, z0), (x - 1.45, 1.145, z1), (x + 1.45, 1.145, z1), (x + 1.45, 1.145, z0)], [(x - 0.6, 1.5, YZ + 1.0), (x - 0.6, 1.5, YZ + 1.6), (x + 0.7, 1.5, YZ + 1.6), (x + 0.7, 1.5, YZ + 1.0)]
        for i in range(4):
            j = (i + 1) % 4
            mid = (np.array(p[i]) + np.array(p[j])) / 2 - np.array((x, 1.145, YZ + 1.35))
            b.poly([p[i], p[j], t[j], t[i]], c, look=mid + np.array((0, 0.6, 0)))
        b.poly(t, c, look=(0, 1, 0))
        b.hit((x, 1.25, YZ + 1.35), (2.4, 0.4, 1.6))
    for x, z, r, h, c in ((6.2, -4.4, 0.36, 0.62, "clay"), (7.1, -4.6, 0.28, 0.48, "clay"), (6.65, -3.7, 0.32, 0.54, "blue"), (13.8, -3.8, 0.4, 0.7, "clay"), (14.75, -4.1, 0.3, 0.52, "blue"), (14.2, -3.05, 0.26, 0.44, "clay")):
        b.turned(x, z, [(0.04, r * 0.72), (h, r)], [c, "soil"], n=8, solid=1.0)
    for z in (-6.8, -8.6):                                                       # young trees, on tables out of the rabbits' way
        b.block((11.2, 0.44, z), (4.6, 0.84, 1.15), "cedar", solid=True, pics={"n": k["bench"], "s": k["bench"]})
        for x in (-1.5, 0.0, 1.5):
            b.turned(11.2 + x, z, [(0.86, 0.2), (1.12, 0.26)], "clay", n=6)
            b.turned(11.2 + x, z, [(1.12, 0.38), (1.45, 0.30), (1.95, 0.0)], "leaves", n=6)
    b.turned(16.1, -1.65, [(0.04, 0.72), (2.15, 0.72), (2.3, 0.0)], ["tank", "tin"], n=10, solid=0.98)

    notes = ("The garden centre: a feed store 20 x 11.6 m under a tin roof, ridge 6.7 m, with a porch; a glasshouse 15.5 x 10.4 m "
             "joined on, ridge 4.7 m; a fenced gravel yard behind with an open gate 3.4 m wide. Step-free doors front and back, a "
             "loading door 2.4 m wide to the west, a way through between the two. One image, 1024 across, painted by the script; the "
             "boards are the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, EAVE, Z0, Z1, "nsw", proud=0.3)
        f.ridge(X0 - 0.25, X1 + 0.25, Z0 - 0.3, Z1 + 0.3, EAVE, RIDGE + 0.12, along="x")
        f.poly([(X0 - 0.1, 2.82, Z1 + 2.15), (X1 + 0.1, 2.82, Z1 + 2.15), (X1 + 0.1, 3.38, Z1), (X0 - 0.1, 3.38, Z1)], (0, 1, 0.3), proud=0.3)
        for x in (-17.5, -11.0, -5.0, 1.6):
            f.box(x - 0.1, x + 0.1, 0, 2.8, Z1 + 1.86, Z1 + 2.04, "sew", proud=0.1, deep=0.2)
        f.box(-9.6, -6.4, RIDGE - 0.1, RIDGE + 1.1, ZM - 0.6, ZM + 0.6, "nsewu", proud=0.3, deep=0.5)
        f.box(X1, GX, 0, GE, G0, G1, "nse", proud=0.3)
        f.ridge(X1, GX + 0.1, G0 - 0.08, G1 + 0.08, GE, GR + 0.05, along="x")
        f.box(-16.75, -6.45, 0, 1.3, YZ + 0.25, YZ + 2.45, "nsewu", proud=0.3)
        f.box(8.9, 13.5, 0, 0.9, -9.2, -6.2, "nsewu", proud=0.3)
        f.box(15.45, 16.75, 0, 2.2, -2.3, -1.0, "new", proud=0.2)
    b.finish(notes, tints={"wall": "#a03c30"}, shots=(("front", 328, 17, 1.05), ("back", 148, 20, 1.05)), middle=(-0.2, 2.4, 0.8), far=far,
             eyes=((-9.0, 1.7, 21.0, 0), (9.75, 1.7, 17.0, 0), (-23.0, 1.7, 10.0, 60), (-6.0, 1.7, 9.4, 330), (-9.0, 1.7, 0.0, 200), (9.75, 1.7, 9.2, 40), (3.5, 1.7, 4.6, 90), (1.8, 1.7, -8.5, 170)))


if __name__ == "__main__":
    build()
