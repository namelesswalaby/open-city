"""Oxgate east side: Pond School, painted (`oxgate_pond_school`).

    python3 art/build.py oxgate_pond_school

A primary school of 1956, 48 x 22 m, all flat roofs and long lines: a low bar of four classrooms in blonde brick
with ribbon windows over sea-green panels, a tall hall to the west under a band of glass block, a brick pylon at
the elbow, and a canopy on V-shaped steel legs where the buses stop. The mosaic of the pond was made by class six.

The two volumes, the eaves, the pylon, the canopy and its legs, the stage and the furniture are shapes. Ribbon
windows, glass block, the mosaic, lockers, lettering and brick are paint.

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

NAME = "oxgate_pond_school"
GX0, GX1, GZ0, GZ1 = -24.0, -4.0, -12.5, 7.8     # the hall
CX0, CX1, CZ0, CZ1 = -4.0, 24.0, -8.5, 9.5       # the classrooms
T = 0.3
CLASS, GYM = 4.2, 7.3
K0, K1 = -1.1, 2.1                               # the corridor's walls

PLAIN = {
    "silver": "#c4ccd2", "teal": "#2b787a", "steel": "#8f999f", "iron": "#32393f", "yellow": "#d6a32c", "plaster": "#eae5d9", "wood": "#8c6641", "coral": "#b85442", "lamp": "#f5e8ba", "pale": "#b9a986",
    "reveal": "#cfc6b0", "frame": "#aab3b8", "orange": "#d06a2a", "stagewood": "#a5774a",
}


def cutout(r, x, y, kind):
    """Something a child cut out of paper and stuck on the glass."""
    c = ("#e8c24a", "#d06a4a", "#7fb0a0", "#efe8d6")[kind % 4]
    if kind % 4 == 0:
        r.fill(c, r.oval(x, y, 0.15, 0.15))
        for i in range(8):
            a = math.tau * i / 8
            r.fill(c, r.poly([(x + 0.17 * math.cos(a - 0.2), y + 0.17 * math.sin(a - 0.2)), (x + 0.27 * math.cos(a), y + 0.27 * math.sin(a)), (x + 0.17 * math.cos(a + 0.2), y + 0.17 * math.sin(a + 0.2))]))
    elif kind % 4 in (1, 2):
        r.fill(c, r.oval(x, y, 0.20, 0.10) + r.poly([(x + 0.14, y), (x + 0.32, y + 0.12), (x + 0.32, y - 0.12)]))
        r.fill("#26221f", r.oval(x - 0.10, y + 0.02, 0.02, 0.02))
    else:
        r.fill(c, r.poly([(x - 0.18, y - 0.2), (x + 0.18, y - 0.2), (x + 0.18, y + 0.05), (x, y + 0.24), (x - 0.18, y + 0.05)]))
        r.fill("#b85442", r.box(x - 0.05, y - 0.2, x + 0.05, y))


def block_glass(r, x0, y0, x1, y1, s=0.2):
    """Glass block: every block a little lens, some gone milky."""
    m = r.box(x0, y0, x1, y1)
    r.fill("#8fb0b4", m)
    r.light(m * op.ramp(r.Y, y0, y1), "#e4f0ee", 0.35)
    nx, ny = max(1, round((x1 - x0) / s)), max(1, round((y1 - y0) / s))
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            k = r.rng.uniform(-0.22, 0.25)
            q = r.box(a + 0.02, b + 0.02, a + (x1 - x0) / nx - 0.02, b + (y1 - y0) / ny - 0.02)
            (r.light if k > 0 else r.shade)(q, "#eef6f4" if k > 0 else op.NIGHT, abs(k))
            r.light(r.box(a + 0.03, b + (y1 - y0) / ny * 0.6, a + (x1 - x0) / nx * 0.55, b + (y1 - y0) / ny - 0.04), "#ffffff", 0.22)
    u, v = (r.X - x0) / ((x1 - x0) / nx), (r.Y - y0) / ((y1 - y0) / ny)
    r.fill("#c6cdc6", m * np.maximum((np.abs(u - np.round(u)) < 0.07), (np.abs(v - np.round(v)) < 0.07)))


def mosaic(r):
    """The pond, by class six: reeds, a heron, carp, a duck that came out as two ducks."""
    w, h = r.mw, r.mh
    r.fill("#8cc0c4")
    r.fill("#e6d9b0", r.oval(w * 0.78, h * 0.78, 0.42, 0.42))
    for x0, a, c in ((0.0, 0.62, "#5d8f6a"), (0.2, 0.52, "#4a7a5a")):
        r.fill(c, (r.Y < h * a + 0.18 * np.sin(r.X * 1.3 + x0 * 9)) * 1.0)
    r.fill("#2f7f8a", (r.Y < h * 0.42 + 0.05 * np.sin(r.X * 3.1)) * 1.0)
    for y in (0.2, 0.55, 0.9):
        r.fill("#58a0a8", (np.abs(r.Y - y - 0.05 * np.sin(r.X * 4 + y * 7)) < 0.03) * 1.0)
    for x, y, c, s in ((1.2, 0.45, "#e0762e", 1), (2.3, 0.75, "#efe8d6", -1), (4.9, 0.40, "#d0482e", 1), (5.6, 0.85, "#e0a03a", -1)):
        r.fill(c, r.oval(x, y, 0.32, 0.14) + r.poly([(x - 0.25 * s, y), (x - 0.5 * s, y + 0.16), (x - 0.5 * s, y - 0.16)]))
    for x in (0.25, 0.5, 0.85, 6.0, 6.3, 6.5):
        t = 1.5 + 0.5 * math.sin(x * 9)
        r.fill("#3f6a3f", r.box(x, 0.3, x + 0.05, t))
        r.fill("#6b4426", r.oval(x + 0.025, t, 0.06, 0.17))
    x = 3.6                                                                     # the heron
    r.fill("#6e8ba0", r.oval(x, 1.65, 0.42, 0.24, 0.9))
    r.fill("#6e8ba0", r.poly([(x + 0.22, 1.7), (x + 0.36, 1.75), (x + 0.50, 2.45), (x + 0.38, 2.45)]))
    r.fill("#efe8d6", r.oval(x + 0.47, 2.48, 0.13, 0.09))
    r.fill("#e0a03a", r.poly([(x + 0.56, 2.53), (x + 0.95, 2.44), (x + 0.56, 2.44)]))
    r.fill("#26323a", r.poly([(x + 0.42, 2.56), (x + 0.12, 2.62), (x + 0.42, 2.50)]) + r.oval(x + 0.50, 2.50, 0.02, 0.02))
    for q in (x - 0.05, x + 0.10):
        r.fill("#c89a3a", r.box(q, 0.75, q + 0.035, 1.45))
    for q in (1.9, 5.1):                                                        # the duck, and the duck
        r.fill("#7a5236", r.oval(q, 1.36, 0.28, 0.13))
        r.fill("#2f6a4a", r.oval(q + 0.27, 1.53, 0.10, 0.09))
        r.fill("#e0a03a", r.box(q + 0.36, 1.49, q + 0.47, 1.54))
    g = np.maximum(((r.X / 0.11) % 1.0 < 0.13), ((r.Y / 0.11) % 1.0 < 0.13))
    r.shade((r.noise(0.10, 0.10) ** 2), op.STAIN, 0.35)
    r.fill("#d9d3c2", g * 1.0, 0.6)
    r.fill("#c4ccd2", np.maximum(1 - r.box(0.07, 0.07, w - 0.07, h - 0.07), 0))


def paint(b):
    k = {}
    cv.strips(b, 30, {
        "brick": (3.6, 30, lambda r: (op.brick(r, "wall"), cv.runs(r, 16, r.mh, (0.4, 1.6), "#9a9186", 0.3)), "wall", "zero"),
        "hallwall": (7.3, 20, lambda r: (r.fill("#e6dfcc"), r.fill("#7fa8a0", r.box(0, 0, r.mw, 2.4)), r.fill("#d6a32c", r.box(0, 2.4, r.mw, 2.55)), r.mottle(1.6, 1.0, 0.07), r.shade(r.box(0, 0, r.mw, 0.12), op.SOOT, 0.7),
                                         [r.drip(x, 7.3, 1.2, 0.08, op.STAIN, 0.25) for x in (3, 11, 19, 26)])),
        "lined": (3.2, 28, lambda r: cv.lined(r, "#9cc0b4", "#ebe4d0", 1.2, matchboard=False, rail="#d8d2c0", top="#cfc8b4", skirting="#3f4a4c")),
        "floor": (1.6, 28, lambda r: (cv.tiles(r, "#cfcabe", "#b9c2b6", 0.4), r.shade(r.noise(1.2, 0.8) ** 2, op.STAIN, 0.3)), "painted", "zero"),
        "maple": (1.4, 26, lambda r: (cv.boards(r, "#c49e6c", 0.10), r.light(r.noise(1.5, 0.3) ** 2, "#ffffff", 0.25))),
        "base": (1.6, 28, lambda r: op.brick(r, "#8f7f63"), "painted", "zero"), "roof": (2.0, 26, cv.felt),
        "paving": (1.5, 28, lambda r: cv.ground(r, "#a19e95", joint=1.5))})
    b.paints["floor"].slide = 0.0

    for key, w, seed in (("ribbon", 9.4, 0.0), ("ribbon2", 8.6, 3.0)):
        r = b.piece(w, 3.3, 36, name="ribbon windows, " + ("front" if key == "ribbon" else "back"))
        r.fill("#c4ccd2")
        n = 6
        for i in range(n):
            a, c = w * i / n, w * (i + 1) / n
            r.fill(("#2b787a", "#2b787a", "#327f7c", "#2b787a", "#d6a32c", "#2b787a")[(i + int(seed)) % 6], r.box(a + 0.04, 0.06, c - 0.04, 1.04))
            r.raised(a + 0.04, 0.06, c - 0.04, 1.04, 0.03)
            r.light(r.poly([(a + 0.2, 0.06), (a + 0.5, 0.06), (a + 0.9, 1.04), (a + 0.6, 1.04)]), "#ffffff", 0.12)
        for i in range(n):
            a, c = w * i / n, w * (i + 1) / n
            cv.lights(r, a + 0.05, 1.18, c - 0.05, 3.22, 1, 2, "#c4ccd2", 0.05, ((0.35, 0.0, 0.2, 0.55, 0.0, 0.3)[(i + int(seed)) % 6],), seed + i, 0.35 if i % 3 == 0 else 0.0, 0.42)
        for i, x in enumerate(np.arange(0.6, w - 0.4, 1.13)):
            if (i + int(seed)) % 3:
                cutout(r, x, 1.55 + 0.12 * (i % 2), i + int(seed))
        r.shade(r.box(0, 1.04, w, 1.10), op.SOOT, 0.5)
        r.light(r.box(0, 1.10, w, 1.15), "#ffffff", 0.4)
        k[key] = cv.Picture(r, w, 3.3)
    k["ribbon_in"] = inner_window(b, 4.7, 2.1, 3, 2, frame="#c4ccd2", wall="#ebe4d0", px=22, meet=0.42, seed=1.0, name="ribbon windows inside")
    r = b.piece(7.2, 1.55, 28, name="hall's glass block")
    block_glass(r, 0, 0, 7.2, 1.55, 0.26)
    k["block"] = cv.Picture(r, 7.2, 1.55)
    r = b.piece(2.5, 8.6, 34, name="pylon")
    op.brick(r, "#ccb894")
    block_glass(r, 0.58, 3.0, 1.92, 8.1)
    r.fill("#c4ccd2", np.maximum(r.box(0.52, 2.94, 1.98, 8.16) - r.box(0.58, 3.0, 1.92, 8.1), 0))
    r.fill("#d6a32c", r.oval(1.25, 2.2, 0.36, 0.36))                               # the clock
    r.fill("#f1ead6", r.oval(1.25, 2.2, 0.31, 0.31))
    r.fill("#2a2420", r.box(1.235, 2.2, 1.265, 2.45) + r.box(1.25, 2.185, 1.42, 2.215))
    k["pylon"] = r
    r = b.piece(6.6, 3.0, 38, name="mosaic")
    mosaic(r)
    k["mosaic"] = r
    r = b.piece(5.2, 0.86, 44, name="school sign")
    cv.signboard(r, "POND SCHOOL", "#2b787a", "#f2ede0", edge="#c4ccd2", serif=False)
    k["sign"] = r
    r = b.piece(1.7, 1.0, 34, name="flag")
    r.fill("#2b787a")
    r.fill("#f2ede0", r.oval(0.85, 0.5, 0.3, 0.3))
    r.fill("#2b787a", r.box(0.4, 0.40, 1.3, 0.46) + r.box(0.5, 0.52, 1.2, 0.57))
    k["flag"] = r
    r = b.piece(4.4, 1.8, 34, name="lockers")
    cv.locker_fronts(r, "#b85442", 11)
    k["lockers"] = r
    r = b.piece(4.4, 1.8, 24, name="lockers, green")
    cv.locker_fronts(r, "#2b787a", 11)
    k["lockers2"] = r
    for key, words in (("board", ("TODAY: PONDS",)), ("board2", ("NO RUNNING", "NOT EVEN A LITTLE"))):
        r = b.piece(3.9, 1.35, 36, name="blackboard" + key[5:])
        cv.blackboard(r, words, colour="#2d543e", frame="#8c6641")
        k[key] = r
    r = b.piece(1.8, 1.05, 34, name="backboard")
    r.fill("#f2ede0")
    r.fill("#b85442", np.maximum(r.box(0.03, 0.03, 1.77, 1.02) - r.box(0.09, 0.09, 1.71, 0.96), 0) + np.maximum(r.box(0.6, 0.1, 1.2, 0.6) - r.box(0.66, 0.16, 1.14, 0.54), 0))
    k["hoop"] = r
    r = b.piece(10.6, 4.4, 20, name="stage curtain")
    r.fill("#a03a3a")
    r.shade(0.5 + 0.5 * np.sin(r.X * 14 + 0.8 * np.sin(r.X * 1.7)), op.SOOT, 0.55)
    r.fill("#8a2f33", r.box(0, 3.8, 10.6, 4.4))
    r.fill("#d6a32c", r.box(0, 3.78, 10.6, 3.86) + r.box(0, 0.0, 10.6, 0.08))
    r.fill("#1c1512", r.box(5.26, 0, 5.34, 3.78), 0.7)
    k["curtain"] = r
    r = b.piece(3.2, 1.04, 32, name="office counter")
    r.fill("#8c6641")
    r.mottle(1.2, 0.15, 0.1)
    for i in range(4):
        r.raised(0.06 + 0.79 * i, 0.12, 0.77 + 0.79 * i, 0.94, 0.03)
    k["counter"] = r
    r = b.piece(2.4, 1.2, 30, name="pin board")
    cv.pinned(r, n=9)
    k["pins"] = r

    b.doors = {}
    for key, c, n in (("door", "#8c9aa0", "front door"), ("rear", "#2b787a", "yard door"), ("class", "#8c6641", "classroom door")):
        r = b.piece(1.0, 2.4, 34, name=n)
        cv.panel_door(r, c, glass=True)
        b.doors[key] = r
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#c09058", "#2b787a", "#32393f", px=34)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "silver", "silver", "silver"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1600, seed=1956), [(GX0 + 0.1, GX1 + 0.05, 0.0, GYM + 0.05, GZ0 + 0.1, GZ1 - 0.1), (CX0 - 0.1, CX1 - 0.1, 0.0, CLASS + 0.05, CZ0 + 0.1, CZ1 - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the ground ---
    b.pad(GX0, GX1, GZ0, GZ1, "maple")
    b.pad(CX0, CX1, CZ0, CZ1, "floor")
    b.skirt(GX0, GX1, GZ0, GZ1, "base", sides="nsew", out=0.03)
    b.skirt(CX0, CX1, CZ0, CZ1, "base", sides="nse", out=0.03)
    b.pad(-16.0, 25.2, CZ1, CZ1 + 3.3, "paving", edge="paving")
    b.pad(-16.0, CX0, GZ1, CZ1, "paving", edge="paving")
    b.pad(-4.0, 9.75, CZ0 - 2.5, CZ0, "paving", edge="paving")

    # --- the classrooms: ribbon windows in one picture a bay ---
    fz, bz, ex = CZ1 - T / 2, CZ0 + T / 2, CX1 - T / 2
    main, yard = (-0.8, 2.2, 0.0, 2.52), (1.2, 1.8, 0.0, 2.42)
    for along, at, a, c, out, way, bays in (("x", fz, CX0, CX1, 1, main, ((6.4, 9.4, "ribbon"), (17.8, 9.4, "ribbon"))), ("x", bz, CX0, CX1, -1, yard, ((8.2, 8.6, "ribbon2"), (18.4, 8.6, "ribbon2")))):
        g = [way] + [(u, w, 0.02, 3.32, k[p]) for u, w, p in bays]
        b.wall(along, at, a, c, 0.0, CLASS, out, "brick", "lined", gaps=g, t=T, line_base=0.04, base=0.0)
        for u, w, _ in bays:
            for i in range(2):
                b.show("n" if out > 0 else "s", u - w / 2 + w / 2 * i, u + w / 2 * i, 1.12, 3.26, at - out * (T / 2 + 0.03), k["ribbon_in"].region)
        old.door(b, along, at, out, way, m, leaves=2, leaf="door" if out > 0 else "rear", t=T)
    b.wall("z", ex, CZ0, CZ1, 0.0, CLASS, 1, "brick", "lined", t=T, line_base=0.04, base=0.0)
    b.show("e", -0.95, 1.95, 1.2, 3.25, CX1 + 0.03, k["ribbon"].region.uv(0.0, 1.1, 3.133, 3.3))
    b.show("w", -0.95, 1.95, 1.2, 3.25, CX1 - T - 0.03, k["ribbon_in"].region)
    flat = lambda x0, x1, z0, z1, y: b.slope([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], "roof", under="plaster", edge="silver", thick=0.3)
    flat(CX0, CX1 + 0.6, CZ0 - 0.6, CZ1 + 0.6, CLASS + 0.3)
    b.block((1.2, 2.62, CZ0 - 0.65), (2.6, 0.16, 1.3), "silver", solid=True, sides="newud")

    # --- the buses' canopy, on its legs ---
    b.block((8.85, 3.55, CZ1 + 1.58), (25.3, 0.24, 3.16), "silver", solid=True, sides="sewud")
    b.rect("s", -3.8, 21.5, 3.44, 3.54, CZ1 + 3.18, "yellow")
    for x in (-2.4, 3.6, 9.6, 15.6, 20.8):
        for s in (-0.55, 0.55):
            b.bar((x, 0.0, CZ1 + 2.75), (x + s, 3.43, CZ1 + 2.85), 0.1, 0.1, "iron", solid=True)
        b.rect("d", x - 0.3, x + 0.3, CZ1 + 0.65, CZ1 + 2.45, 3.41, "lamp")

    # --- the pylon, the name, the flag ---
    b.block((-3.4, 4.325, CZ1 - 0.65), (2.5, 8.65, 2.2), "brick", solid=True, sides="nw")
    b.rect("e", CZ1 - 1.75, CZ1 + 0.45, CLASS + 0.3, 8.65, -2.15, "brick")
    b.rect("e", CZ1, CZ1 + 0.45, 0.0, CLASS + 0.3, -2.15, "brick")
    b.show("s", -4.65, -2.15, 0.0, 8.65, CZ1 + 0.45, k["pylon"])
    b.block((-3.4, 8.74, CZ1 - 0.65), (2.78, 0.18, 2.48), "silver", sides="nsewud")
    b.block((0.45, 5.2, CZ1 + 0.42), (5.2, 0.86, 0.16), "teal", pics={"s": k["sign"]}, sides="nseud")
    for x in (0.1, 2.35):
        b.block((x, 4.6, CZ1 + 0.42), (0.12, 0.34, 0.12), "iron", sides="nsew")
    b.block((-5.45, 0.2, CZ1 + 1.35), (1.05, 0.4, 1.05), "base", solid=True)
    cv.flagpole(b, -5.45, CZ1 + 1.35, 10.1, "silver", k["flag"], flip=-1)

    # --- the hall ---
    fz, bz, wx, ex = GZ1 - T / 2, GZ0 + T / 2, GX0 + T / 2, GX1 - T / 2
    band = lambda u, w: [(u - w / 4, w / 2, 5.1, 6.65, k["block"], k["block"]), (u + w / 4, w / 2, 5.1, 6.65, k["block"], k["block"])]
    side = (-2.35, 1.8, 0.0, 2.4)
    b.wall("x", fz, GX0, GX1, 0.0, GYM, 1, "brick", "hallwall", gaps=band(-14.2, 14.8), t=T, line_base=0.04, base=0.0)
    b.wall("x", bz, GX0, GX1, 0.0, GYM, -1, "brick", "hallwall", gaps=band(-14.0, 14.4), t=T, line_base=0.04, base=0.0)
    b.wall("z", wx, GZ0, GZ1, 0.0, GYM, -1, "brick", "hallwall", gaps=[side] + band(-2.35, 12.0), t=T, line_base=0.04, base=0.0)
    old.door(b, "z", wx, -1, side, m, leaves=2, leaf="rear", t=T)
    b.block((GX0 - 0.55, 2.55, -2.35), (1.1, 0.14, 2.4), "silver", solid=True, sides="nswud")
    through = (0.5, 2.1, 0.0, 2.45)
    b.wall("z", ex, GZ0, CZ0, 0.0, GYM, 1, "brick", "hallwall", t=T, line_base=0.04, base=0.0)
    b.wall("z", ex, CZ0, GZ1, 0.0, CLASS, 1, "lined", "hallwall", gaps=[through], t=T, line_base=0.04, base=0.04)
    b.wall("z", ex, CZ0, GZ1, CLASS, GYM, 1, "brick", "hallwall", t=T, line_base=0.04, base=0.0)
    old.door(b, "z", ex, 1, through, m, leaves=2, leaf="class", t=T)
    flat(GX0 - 0.55, GX1 + 0.55, GZ0 - 0.55, GZ1 + 0.55, GYM + 0.3)
    b.block((GX0 + 1.2, 4.92, GZ0 + 1.2), (1.35, 9.84, 1.35), "base", solid=True, sides="nsew")
    b.block((GX0 + 1.2, 9.92, GZ0 + 1.2), (1.52, 0.16, 1.52), "silver", sides="nsewud")
    b.show("s", -17.3, -10.7, 1.4, 4.4, GZ1 + 0.03, k["mosaic"])

    # --- the corridor and the classrooms ---
    part = lambda along, at, a, c, gaps=(): old.wall(b, along, at, a, c, CLASS, "lined", [(u, w, 0.0, 2.28) for u, w in gaps], t=0.18, line="lined", base=0.04)
    part("x", K1, 1.6, CX1 - T, ((4.2, 1.25), (11.5, 1.3), (19.5, 1.3)))
    part("x", K0, 2.6, CX1 - T, ((6.2, 1.3), (16.2, 1.3)))
    part("z", 7.8, K1, CZ1 - T)
    part("z", 15.8, K1, CZ1 - T)
    part("z", 12.8, CZ0 + T, K0)
    part("z", 2.6, CZ0 + T, K0)
    for x, w, z, way, pic in ((7.8, 4.4, 1.82, "n", "lockers"), (15.5, 5.2, 1.82, "n", "lockers"), (11.2, 6.4, -0.82, "s", "lockers2")):
        b.block((x, 0.94, z), (w, 1.8, 0.38), "coral" if way == "n" else "teal", solid=True, pics={way: k[pic]})
    b.block((4.8, 0.56, 5.2), (3.2, 1.04, 0.72), "wood", solid=True, pics={"s": k["counter"], "n": k["counter"]})
    b.desks.chair(4.8, 0.04, 6.4, "n")
    b.show("w", 5.0, 7.4, 1.2, 2.4, 7.8 - 0.12, k["pins"])
    y = 0.04
    b.desks.room((7.89, 15.71, K1 + 0.09, CZ1 - T), y, "w", k["board"], 3, 3, first=2.7, teacher="wood", skip=((2, 2),))
    b.desks.room((15.89, CX1 - T, K1 + 0.09, CZ1 - T), y, "w", k["board2"], 3, 3, first=2.6, teacher="wood", skip=((0, 1),))
    b.desks.room((2.69, 12.71, CZ0 + T, K0 - 0.09), y, "e", k["board2"], 3, 3, first=2.8, pitch=1.6, teacher="wood", skip=((1, 2),))
    b.desks.room((12.89, CX1 - T, CZ0 + T, K0 - 0.09), y, "e", k["board"], 3, 3, first=2.8, pitch=1.6, teacher="wood", skip=((2, 0),))
    for x, z in ((-0.8, 6.0), (4.8, 5.4), (11.8, 6.0), (19.8, 6.0), (7.6, -4.8), (18.2, -4.8), (0.0, 0.5), (8.0, 0.5), (16.0, 0.5)):
        b.block((x, CLASS - 0.05, z), (2.0, 0.09, 0.4), "lamp", sides="nsewd")

    # --- inside the hall: the stage, the curtain, two hoops ---
    b.block((-14.0, 0.34, -10.7), (10.6, 0.6, 3.0), "stagewood", solid=True)
    b.show("s", -19.3, -8.7, 0.64, 5.04, GZ0 + T + 0.04, k["curtain"])
    cv.hoop(b, -14.0, GZ1 - T - 0.7, "n", k["hoop"], "iron", "orange")
    cv.hoop(b, GX0 + T + 0.7, 3.2, "e", k["hoop"], "iron", "orange")
    for x in (-19.0, -14.0, -9.0):
        for z in (-6.0, 2.0):
            b.block((x, GYM - 0.06, z), (2.4, 0.1, 0.5), "lamp", sides="nsewd")

    notes = ("Pond School, 1956: 48 x 22 m, the classrooms under a flat roof at 4.5 m, the hall at 7.6 m, a pylon of 8.8 m. A step-free "
             "double door 2.2 x 2.5 m under the buses' canopy; a lobby, an office, a corridor of lockers, four classrooms, a hall with "
             "a stage and doors of its own, a door to the yard. One image, 1024 across, painted by the script; the brick is the role "
             "`wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(CX0, CX1, 0, CLASS, CZ0, CZ1, "nse", proud=0.3)
        f.box(CX0, CX1 + 0.6, CLASS, CLASS + 0.3, CZ0 - 0.6, CZ1 + 0.6, "nseud", proud=0.3, deep=0.4)
        f.box(GX0, GX1, 0, GYM, GZ0, GZ1, "nsew", proud=0.3)
        f.box(GX0 - 0.55, GX1 + 0.55, GYM, GYM + 0.33, GZ0 - 0.55, GZ1 + 0.55, "nsewud", proud=0.3, deep=0.4)
        f.box(-4.65, -2.15, 0, 8.8, CZ1 - 1.75, CZ1 + 0.45, "nsewu", proud=0.3)
        f.box(-3.8, 21.5, 3.43, 3.67, CZ1, CZ1 + 3.16, "seud", proud=0.2, deep=0.3)
        f.box(GX0 + 0.5, GX0 + 1.9, GYM, 9.95, GZ0 + 0.5, GZ0 + 1.9, "nsewu", proud=0.2)
        f.box(-2.15, 3.05, 4.77, 5.63, CZ1 + 0.34, CZ1 + 0.5, "ns", proud=0.2)
        for x in (-2.4, 3.6, 9.6, 15.6, 20.8):
            f.poly([(x - 0.6, 3.43, CZ1 + 2.8), (x, 0, CZ1 + 2.8), (x + 0.6, 3.43, CZ1 + 2.8)], (0, 0, 1), proud=0.2, deep=0.4)
    b.finish(notes, tints={"wall": "#ccb894"}, shots=(("front", 328, 14, 1.0), ("back", 148, 16, 1.0)), middle=(0.0, 3.2, -0.5), far=far,
             eyes=((5.0, 1.7, 21.0, 0), (-13.5, 1.7, 19.0, 0), (-0.8, 1.7, 8.4, 20), (3.0, 1.7, 0.5, 90), (15.0, 1.7, 3.0, 300), (4.0, 1.7, -2.0, 120), (-6.0, 1.7, 5.0, 310), (-20.0, 1.7, -7.0, 150)))


if __name__ == "__main__":
    build()
