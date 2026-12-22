"""Oxgate: the freight yard's office, painted (`oxgate_yard_office`).

    python3 art/build.py oxgate_yard_office

Where the yard is run from: a sooty brick block of 1908 on two floors under a hipped slate roof, with a lookout in
ochre boards hung off its corner upstairs so the yardmaster can see both ways down the tracks, and a grey block
crew room with a tin roof leaning on its east side. Inside: a waybill counter, a stair, the lookout, lockers.

Volumes, lookout, roofs, stair, counter, lockers and mast are shapes. Sashes, clapboards, the lookout's glass, the
train board, pigeonholes, locker doors and lettering are paint.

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

NAME = "oxgate_yard_office"
X0, X1, X2, Z0, Z1, AZ0, AZ1 = -7.6, 3.4, 8.4, -5.4, 5.4, -4.8, 4.4       # the block, the crew room east of it
T, TA = 0.30, 0.26
C1, F2, C2, EAVE = 3.44, 3.56, 7.1, 7.2
BX0, BX1, BZ0, BZ1, BT = -8.62, -2.45, 0.95, 6.42, 6.35                   # the lookout, and its ceiling
SX, SZ0, SZ1 = 1.72, -2.42, 3.3                                           # the stairwell


def tin(x):
    return 4.06 - 0.123 * (x - 3.35)


PLAIN = {
    "stone_": "#c6c0b2", "green": "#2d5040", "ochre": "#c99c4e", "oak": "#6b4a30", "steel": "#7a828a", "iron": "#2b3035", "plaster": "#e3ddd0", "yellow": "#d8a428", "lamp": "#ffefb5", "reveal": "#70392f", "frame": "#2d5040",
    "bench": "#93704c",
}


def clerk(r, x0, y0, x1, y1):
    """The waybill office from the yard: buff walls, a green lamp, a clerk who has not looked up, a clock."""
    r.fill("#a08a5c", r.box(x0, y0, x1, y1), 0.6)
    for i in range(9):
        for j in range(3):
            a, y = x0 + 0.1 + 0.28 * i, y0 + 0.72 + 0.24 * j
            r.fill("#4a3524", r.box(a, y, a + 0.25, y + 0.2))
            if r.rng.random() < 0.7:
                r.fill("#e9e0c4", r.box(a + 0.03, y + 0.01, a + 0.22, y + r.rng.uniform(0.05, 0.16)))
    r.fill("#5c3f28", r.box(x0, y0, x1, y0 + 0.3))
    cx = x0 + 0.85
    r.fill("#3a4a5c", r.box(cx - 0.22, y0 + 0.2, cx + 0.22, y0 + 0.62) + r.oval(cx, y0 + 0.58, 0.22, 0.13))
    r.fill("#d8b08c", r.oval(cx, y0 + 0.84, 0.11, 0.14))
    r.fill("#2f5a48", r.box(cx - 0.14, y0 + 0.88, cx + 0.14, y0 + 0.94))
    cv.lamp_in(r, x1 - 0.6, y1 - 0.45, y1)


def lookout(r, w, inside=False):
    """The lookout's long side: clapboard to the elbow, a band of glass, a green head."""
    if inside:
        cv.lined(r, "#8a6a44", "#e3ddd0", 0.95, matchboard=True, rail="#2d5040", top=None, skirting="#4a3524")
    else:
        r.fill("#c99c4e")
        f = (r.Y / 0.115) % 1.0
        r.shade(np.broadcast_to((f < 0.16) * 1.0, (r.ny, r.nx)), op.SOOT, 0.6)
        r.light(np.broadcast_to((f > 0.84) * 1.0, (r.ny, r.nx)), "#ffffff", 0.25)
        r.mottle(1.2, 0.5, 0.08)
        r.fill("#2d5040", r.box(0, 0, w, 0.32))
        cv.runs(r, int(w * 3), 1.25, (0.3, 0.8), "#6b5230", 0.4)
    y0, y1 = (0.95, 2.55) if inside else (1.32, 2.9)
    n = 4
    r.fill("#2d5040", r.box(0, y0 - 0.08, w, y1 + (0.24 if inside else 0.35)))
    for i in range(n):
        a, c = w * i / n + 0.07, w * (i + 1) / n - 0.07
        if inside:
            r.fill("#a9c0cc", r.box(a, y0, c, y1))
            r.fill("#7f8a7a", r.box(a, y0, c, y0 + 0.55))
            r.fill("#5f6a5c", r.box(a, y0 + 0.45, c, y0 + 0.62) * (r.noise(0.4, 0.2) > 0.45))
            for q in range(4):                                                    # the yard: rails running off, a line of cars
                r.fill("#4a4a48", r.line(a, y0 + 0.08 + 0.09 * q, c, y0 + 0.10 + 0.09 * q, 0.016))
            if i % 2 == 0:
                for x in np.arange(a + 0.03, c - 0.3, 0.36):
                    r.fill(("#8c3f30", "#5a6a4a", "#a07a3c")[int(r.rng.integers(3))], r.box(x, y0 + 0.40, x + 0.33, y0 + 0.62))
        else:
            cv.lights(r, a, y0, c, y1, 2, 1, "#2d5040", 0.035, (0.0, 0.0) if i != 1 else (0.3, 0.3), 1.3 * i, 0.9 if i in (0, 2) else 0.0)
    if not inside:
        r.light(r.box(0, y0 - 0.12, w, y0 - 0.06), "#ffffff", 0.35)


def paint(b):
    k = {}

    def soot(r):
        op.brick(r, "wall")
        r.shade(r.noise(1.8, 1.2) ** 2, "#2a2422", 0.35)
        cv.runs(r, 16, r.mh, (0.5, 2.2), "#4a423c", 0.35)

    def cinder(r):
        r.blocks("#a9a69e", 0.4, 0.2, 0.012, np.array(op.rgb("#86837b"), np.float32), vary=0.05, offset=0.5)
        r.mottle(1.4, 1.0, 0.07)
        r.shade(r.box(0, 0, r.mw, 0.6) * op.ramp(-r.Y, -0.6, 0.0), op.SOOT, 0.45)
    cv.strips(b, 24, {
        "brick": (3.56, 34, soot, "wall", "zero"), "base": (0.52, 34, lambda r: cv.rock(r, "#aaa392", 0.26, 0.6), "painted", "zero"), "cinder": (3.3, 24, cinder, "painted", "zero"),
        "lined": (3.4, 28, lambda r: cv.lined(r, "#55705c", "#ddd3b6", 1.2, matchboard=True, rail="#3a281c", top="#b8ab8a", skirting="#2f2218")),
        "boards": (1.4, 28, lambda r: cv.boards(r, "#876342", 0.13)), "concrete": (1.5, 26, lambda r: cv.ground(r, "#969289", joint=1.5)),
        "slates": (3.0, 28, lambda r: cv.slate(r, "#474d55", 0.22, 0.34)), "tin": (2.6, 26, lambda r: cv.seamed(r, "#6a727a", every=0.3, stain="#7a4a2c")),
        "copper": (1.4, 28, lambda r: cv.seamed(r, "#4f8070", every=0.4)), "roof": (2.0, 22, cv.felt)})

    b.paints["tin"].slide = b.paints["copper"].slide = 0.0
    st = "#c6c0b2"
    b.windows = {}
    up = outer_window(b, 1.65, 1.76, 2, 2, "#2d5040", st, px=40, blinds=(0.35, 0.2), seed=1.0, glow=0.4, joints=0, name="upstairs window")
    down = outer_window(b, 1.75, 1.56, 3, 2, "#2d5040", st, px=40, blinds=(0.0, 0.0, 0.0), seed=3.0, joints=0, name="yard window",
                        extra=lambda r, x0, y0, x1, y1: [r.fill("#23282c", r.box(x, y0, x + 0.03, y1)) for x in np.arange(x0 + 0.14, x1, 0.21)])
    pane = inner_window(b, 1.7, 1.65, 2, 2, frame="#3a281c", wall="#ddd3b6", px=26, seed=2.0, name="sash inside")
    for q in ((1.8, 1.76), (1.6, 1.76), (1.6, 1.63)):
        b.windows[q] = (up, pane)
    for q in ((1.8, 1.58), (1.6, 1.52)):
        b.windows[q] = (down, pane)
    crew = outer_window(b, 1.6, 1.15, 4, 2, "#5a646c", "#96928a", px=36, blinds=(0.0,), seed=4.0, glow=0.5, joints=0, meet=None, name="crew room window")
    crew_in = inner_window(b, 1.6, 1.15, 4, 2, frame="#5a646c", wall="#a9a69e", px=22, meet=None, seed=4.0, name="crew room window inside")
    for q in ((1.85, 1.32), (1.5, 1.1), (1.4, 1.1)):
        b.windows[q] = (crew, crew_in)
    k["clerk"] = cv.shop_window(b, 2.6, 1.66, clerk, "#2d5040", 3, px=48, trim=st, sill=0.14, head=0.16, sides=0.08, name="waybill window", seed=0.3, warm="#a08a5c", dark="#4a3f2c")
    k["clerk_in"] = inner_window(b, 2.6, 1.66, 3, 1, frame="#3a281c", wall="#ddd3b6", px=24, meet=None, seed=1.0, name="waybill window inside")

    for key, w, ins in (("look", 6.17, False), ("look_in", 5.8, True)):
        r = b.piece(w, 3.25 if not ins else 2.79, 40 if not ins else 28, name="lookout" + (" inside" if ins else ""))
        lookout(r, w, ins)
        k[key] = r
    r = b.piece(3.64, 0.68, 52, name="yard sign")
    cv.signboard(r, "OXGATE YARD", "#eee8da", "#2d5040", edge="#2d5040", second="THE TRAINS ARE NOT LATE  THEY ARE LONG", serif=True)
    k["sign"] = r
    r = b.piece(0.86, 0.94, 76, name="safety board")
    r.fill("#2d5040")
    r.fill("#eee8da", r.box(0.06, 0.06, 0.80, 0.88))
    r.fill("#a8382c", r.box(0.06, 0.70, 0.80, 0.88))
    r.letters("SAFETY", 0.43, 0.745, 0.09, "#eee8da", thick=0.24, thin=0.18, gap=0.2, serif=False)
    r.letters("DAYS SINCE", 0.43, 0.57, 0.065, "#26221f", thick=0.2, thin=0.15, gap=0.2, serif=False)
    r.letters("LAST TIME", 0.43, 0.47, 0.065, "#26221f", thick=0.2, thin=0.15, gap=0.2, serif=False)
    r.letters("1", 0.43, 0.12, 0.28, "#a8382c", thick=0.24, thin=0.18, gap=0.2, serif=False)
    k["safety"] = r
    r = b.piece(2.2, 1.2, 44, name="train board")
    r.fill("#5c3f28")
    r.fill("#1f2a26", r.box(0.05, 0.05, 2.15, 1.15))
    r.letters("TRAINS", 1.1, 0.96, 0.12, "#e9e0c4", thick=0.18, thin=0.12, gap=0.3, serif=False)
    for j in range(5):
        y = 0.12 + 0.155 * j
        r.fill("#6f7a70", r.box(0.1, y - 0.03, 2.1, y - 0.02))
        r.letters(("GRAIN", "GLASS", "COAL", "CEREAL", "GRAIN")[j], 0.42, y, 0.085, "#e9e0c4", thick=0.18, thin=0.13, gap=0.25, serif=False)
        r.letters(("LONG", "LONGER", "LONG", "STOPPED", "STILL")[j], 1.62, y, 0.085, "#d8a428" if j < 3 else "#d0604a", thick=0.18, thin=0.13, gap=0.25, serif=False)
    k["board"] = r
    r = b.piece(5.0, 1.0, 34, name="waybill counter")
    r.fill("#6b4a30")
    r.mottle(1.5, 0.15, 0.1)
    for i in range(6):
        r.raised(0.05 + 0.82 * i, 0.1, 0.83 + 0.82 * i, 0.9, 0.035)
    k["counter"] = r
    r = b.piece(2.8, 2.1, 38, name="pigeonholes")
    r.fill("#5c3f28")
    for i in range(9):
        for j in range(8):
            a, y = 0.06 + 0.3 * i, 0.12 + 0.24 * j
            r.fill("#1f150e", r.box(a, y, a + 0.27, y + 0.21))
            if r.rng.random() < 0.75:
                h = r.rng.uniform(0.04, 0.17)
                r.fill(("#efe6cc", "#d9c9a0", "#a9c0cc", "#e0b0a0")[int(r.rng.integers(4))], r.box(a + 0.02, y, a + 0.25, y + h))
                for q in np.arange(y + 0.02, y + h, 0.03):
                    r.fill("#8a7c60", r.box(a + 0.02, q, a + 0.25, q + 0.007), 0.7)
    k["holes"] = r
    r = b.piece(3.8, 1.92, 34, name="lockers")
    cv.locker_fronts(r, "#3f6450", 8)
    k["lockers"] = r
    r = b.piece(2.6, 0.76, 36, name="yardmaster's desk")
    r.fill("#6b4a30")
    r.fill("#20160e", r.box(0.75, 0, 1.85, 0.62))
    for a in (0.04, 1.9):
        for j in range(3):
            r.raised(a, 0.05 + 0.2 * j, a + 0.66, 0.23 + 0.2 * j, 0.02)
    k["desk"] = r
    r = b.piece(0.7, 0.36, 60, name="radio")
    r.fill("#3a4045")
    r.fill("#16181a", r.box(0.04, 0.05, 0.32, 0.31))
    for q in np.arange(0.07, 0.3, 0.035):
        r.fill("#5a6268", r.box(0.05, q, 0.31, q + 0.01))
    r.fill("#e8b04a", r.box(0.37, 0.2, 0.64, 0.29))
    for x in (0.42, 0.51, 0.6):
        r.fill("#c9c4b4", r.oval(x, 0.11, 0.03, 0.03))
    k["radio"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#2d5040", "yard office door", True), ("rear", "#3f4a50", "track door", False)):
        r = b.piece(1.0, 2.35, 38, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F2], "green", "stone_", "oak"
    return k


def build():
    oc.reset()

    def crew(x, y, z):
        return X1 - 0.05 < x < X2 - 0.1 and AZ0 + 0.1 < z < AZ1 - 0.1 and 0 <= y < tin(x) - 0.07
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1908), [(X0 + 0.1, X1 - 0.02, 0.0, C2 + 0.02, Z0 + 0.1, Z1 - 0.1), (BX0 + 0.1, X0 + 0.15, F2 - 0.02, BT + 0.02, BZ0 + 0.1, BZ1 - 0.1),
                                                      (BX0 + 0.1, BX1 - 0.1, F2 - 0.02, BT + 0.02, Z1 - 0.15, BZ1 - 0.1), crew], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "boards")
    b.pad(X1, X2, AZ0, AZ1, "concrete")
    b.pad(-1.3, 2.1, Z1, Z1 + 1.58, "concrete", edge="concrete")
    b.pad(-3.1, -0.5, Z0 - 1.28, Z0, "concrete", edge="concrete")

    # --- the block ---
    main, back = (0.4, 1.55, 0.0, 2.35), (-1.8, 1.35, 0.0, 2.3)
    bay_s, bay_w = (-4.525, 3.75, F2, BT), (3.025, 3.75, F2, BT)
    g = [(0.95, 1.8, 4.42, 6.18)]
    old.wall(b, "x", fz, X0, X1, EAVE, "brick", [main, bay_s, (-4.4, 2.6, 0.86, 2.52, k["clerk"], k["clerk_in"])] + g, line="lined", out=1, glazed=g, t=T)
    g = [(-2.6, 1.8, 0.92, 2.5), (1.8, 1.8, 0.92, 2.5), (-2.6, 1.6, 4.42, 6.18)]
    old.wall(b, "z", wx, Z0, Z1, EAVE, "brick", [bay_w] + g, line="lined", out=-1, glazed=g, t=T)
    g = [(1.2, 1.6, 0.96, 2.48), (-4.6, 1.6, 4.42, 6.18), (-0.8, 1.6, 4.42, 6.18)]
    old.wall(b, "x", bz, X0, X1, EAVE, "brick", [back] + g, line="lined", out=-1, glazed=g, t=T)
    arch, g = (0.65, 1.65, 0.0, 2.35), [(-1.4, 1.6, 4.55, 6.18)]
    old.wall(b, "z", ex, Z0, Z1, EAVE, "brick", [arch] + g, line="lined", out=1, glazed=g, t=T)
    for way, a, c, at in (("s", X0, -0.45, Z1 + 0.04), ("s", 1.25, X1, Z1 + 0.04), ("w", Z0, Z1, X0 - 0.04), ("n", X0, -2.55, Z0 - 0.04), ("n", -1.05, X1, Z0 - 0.04), ("e", Z0, AZ0, X1 + 0.04), ("e", AZ1, Z1, X1 + 0.04)):
        b.rect(way, a, c, 0.0, 0.52, at, "base")
    old.door(b, "x", fz, 1, main, m, t=T, hinge=-1)
    old.door(b, "x", bz, -1, back, m, leaf="rear", t=T)
    b.floor(X0 + T, X1 - T + 0.02, Z0 + T, Z1 - T, F2, "boards", holes=[(SX, X1 - T + 0.02, SZ0, SZ1)], thick=F2 - C1, under="plaster", edge="oak")
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, C2, "plaster")

    # --- the roof, the chimney, the mast ---
    b.block((-2.1, 7.3, 0.0), (11.5, 0.22, 11.3), "green", solid=True, sides="nsewd")
    lo = [(-7.9, 7.41, 5.7), (3.7, 7.41, 5.7), (3.7, 7.41, -5.7), (-7.9, 7.41, -5.7)]
    hi = [(-4.3, 9.15, 2.0), (0.1, 9.15, 2.0), (0.1, 9.15, -2.0), (-4.3, 9.15, -2.0)]
    b.loft(lo, hi, solid=True, seen=False)
    ways = ((0, 1, 1), (1, 1, 0), (0, 1, -1), (-1, 1, 0))
    for i, look in enumerate(ways):
        b.poly([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], "slates", look=look)
    b.rect("u", -4.3, 0.1, -2.0, 2.0, 9.15, "roof")
    b.block((-6.2, 5.1, Z0 - 0.26), (0.94, 10.2, 0.56), "brick", solid=True, sides="nsew")
    b.block((-6.2, 10.27, Z0 - 0.26), (1.1, 0.16, 0.72), "stone_", sides="nsewud")
    b.block((-3.4, 10.6, 1.2), (0.09, 3.0, 0.09), "steel", sides="nsew")
    for y, w in ((10.8, 1.25), (11.45, 0.92), (11.95, 0.64)):
        b.block((-3.4, y, 1.2), (w, 0.06, 0.06), "steel", sides="nsud")

    # --- the canopy over the door, the sign, the hood behind ---
    b.slope([(-1.33, 2.8, Z1 + 1.48), (2.13, 2.8, Z1 + 1.48), (2.13, 3.12, Z1), (-1.33, 3.12, Z1)], "copper", under="green", edge="green", thick=0.14, edges=(0, 1, 3))
    for x in (-1.12, 1.92):
        b.bar((x, 2.1, Z1), (x, 2.72, Z1 + 1.2), 0.09, 0.09, "iron")
    b.block((0.4, 3.5, Z1 + 0.06), (3.64, 0.68, 0.12), "green", pics={"s": k["sign"]}, sides="nsewud")
    b.slope([(-0.88, 2.46, Z0 - 0.86), (-2.72, 2.46, Z0 - 0.86), (-2.72, 2.7, Z0), (-0.88, 2.7, Z0)], "tin", under="green", edge="green", thick=0.08, edges=(0, 1, 3))

    # --- the lookout: two sides of glass hung off the corner ---
    y0, y1 = 3.2, 6.45
    b.show("s", BX0, BX1, y0, y1, BZ1, k["look"])
    b.show("w", BZ0, BZ1, y0, y1, BX0, k["look"].uv(0.0, 0.0, 5.47, 3.25))
    b.show("e", Z1, BZ1, y0, y1, BX1, k["look"].uv(0.0, 0.0, 1.02, 3.25))
    b.show("n", BX0, X0, y0, y1, BZ0, k["look"].uv(0.0, 0.0, 1.02, 3.25))
    b.show("n", BX0 + 0.2, BX1 - 0.2, F2, BT, BZ1 - 0.2, k["look_in"])
    b.show("e", BZ0 + 0.2, BZ1 - 0.2, F2, BT, BX0 + 0.2, k["look_in"].uv(0, 0, 5.07, 2.79))
    b.show("w", Z1, BZ1 - 0.2, F2, BT, BX1 - 0.2, k["look_in"].uv(0, 0, 0.82, 2.79))
    b.show("s", BX0 + 0.2, X0, F2, BT, BZ0 + 0.2, k["look_in"].uv(0, 0, 0.82, 2.79))
    for c, s in ((((BX0 + BX1) / 2, 4.82, BZ1 - 0.1), (BX1 - BX0, 3.25, 0.2)), ((BX0 + 0.1, 4.82, (BZ0 + BZ1) / 2), (0.2, 3.25, BZ1 - BZ0)), ((BX1 - 0.1, 4.82, (Z1 + BZ1) / 2), (0.2, 3.25, BZ1 - Z1)), (((BX0 + X0) / 2, 4.82, BZ0 + 0.1), (X0 - BX0, 3.25, 0.2))):
        b.hit(c, s)
    for x0, x1, z0, z1 in ((BX0, BX1, Z1, BZ1), (BX0, X0, BZ0, Z1)):
        s = [0.2 if v in (BX0, BZ0) else 0.0 for v in (x0, z0)] + [0.2 if v in (BX1, BZ1) else 0.0 for v in (x1, z1)]
        b.rect("u", x0 + s[0], x1 - s[2], z0 + s[1], z1 - s[3], F2, "boards")
        b.rect("d", x0 + s[0], x1 - s[2], z0 + s[1], z1 - s[3], BT, "plaster")
        b.rect("d", x0, x1, z0, z1, y0, "green")
        b.hit(((x0 + x1) / 2, (y0 + F2) / 2, (z0 + z1) / 2), (x1 - x0, F2 - y0, z1 - z0))
        b.hit(((x0 + x1) / 2, 6.45, (z0 + z1) / 2), (x1 - x0, 0.2, z1 - z0))
    s = dict(under="green", edge="green", thick=0.12)
    b.slope([(BX0 - 0.18, 6.55, BZ1 + 0.18), (BX1 + 0.12, 6.55, BZ1 + 0.18), (BX1 + 0.12, 7.0, Z1), (X0, 7.0, Z1)], "copper", edges=(0, 1), **s)
    b.slope([(BX0 - 0.18, 6.55, BZ0 - 0.12), (BX0 - 0.18, 6.55, BZ1 + 0.18), (X0, 7.0, Z1), (X0, 7.0, BZ0 - 0.12)], "copper", edges=(0, 3), **s)
    b.poly([(BX1 + 0.12, 6.45, Z1), (BX1 + 0.12, 6.45, BZ1 + 0.1), (BX1 + 0.12, 6.88, Z1)], "green", look=(1, 0, 0))
    b.poly([(X0, 6.45, BZ0 - 0.12), (BX0 - 0.1, 6.45, BZ0 - 0.12), (X0, 6.88, BZ0 - 0.12)], "green", look=(0, 0, -1))
    for x in (-6.8, -4.6, -2.7):
        b.bar((x, 2.5, Z1), (x, y0 + 0.02, BZ1 - 0.2), 0.12, 0.12, "iron")
    for z in (1.35, 3.25, 5.05):
        b.bar((X0, 2.5, z), (BX0 + 0.2, y0 + 0.02, z), 0.12, 0.12, "iron")

    # --- the crew room ---
    top = [(X1, tin(X1) - 0.07), (X2, tin(X2) - 0.07)]
    g = [(5.9, 1.85, 1.0, 2.32)]
    old.wall(b, "x", AZ1 - TA / 2, X1, X2, top, "cinder", g, line="cinder", out=1, glazed=g, t=TA)
    g = [(6.1, 1.5, 1.2, 2.3)]
    old.wall(b, "x", AZ0 + TA / 2, X1, X2, top, "cinder", g, line="cinder", out=-1, glazed=g, t=TA)
    g = [(-0.2, 1.4, 1.2, 2.3)]
    old.wall(b, "z", X2 - TA / 2, AZ0, AZ1, tin(X2) - 0.07, "cinder", g, line="cinder", out=1, glazed=g, t=TA)
    b.slope([(3.38, tin(3.38), AZ1 + 0.24), (8.72, tin(8.72), AZ1 + 0.24), (8.72, tin(8.72), AZ0 - 0.24), (3.38, tin(3.38), AZ0 - 0.24)], "tin", under="steel", edge="steel", thick=0.14, edges=(0, 1, 2))
    b.block((4.25, 1.56, AZ1 + 0.05), (0.86, 0.94, 0.1), "green", pics={"s": k["safety"]}, sides="nsewud")
    for z in (AZ1 + 0.36, AZ0 - 0.36):
        b.turned(X2 + 0.38, z, [(0.0, 0.1), (1.04, 0.1)], ("yellow",), n=6, solid=0.13)
    b.block((5.67, 1.0, AZ0 + 0.62), (3.76, 1.92, 0.56), "green", solid=True, pics={"s": k["lockers"]}, sides="nsewu")
    b.block((5.8, 0.26, 0.4), (2.4, 0.44, 0.5), "bench", solid=True, sides="nsewu")

    # --- the waybill office, the stair, upstairs ---
    b.block((-4.3, 0.54, 1.45), (5.0, 1.0, 0.74), "oak", solid=True, pics={"s": k["counter"], "n": k["counter"]}, sides="nsew")
    b.block((-4.3, 1.07, 1.45), (5.12, 0.06, 0.84), "stone_", sides="nsewud")
    for x in (-6.75, -5.1, -3.5, -1.85):
        b.block((x, 1.42, 1.45), (0.06, 0.64, 0.06), "steel", sides="nsew")
    b.block((-4.3, 1.78, 1.45), (4.96, 0.1, 0.1), "oak", solid=True, sides="nsewud")
    b.block((-5.6, 1.09, Z0 + T + 0.23), (2.8, 2.1, 0.46), "oak", solid=True, pics={"s": k["holes"]}, sides="sewu")
    old.stair(b, "z", 3.14, SZ0, 1.81, 3.03, 0.04, F2, "boards")
    old.rail(b, (SX - 0.06, F2, SZ0 + 0.05), (SX - 0.06, F2, SZ1 + 0.05), "oak")
    old.rail(b, (SX - 0.06, F2, SZ1 + 0.05), (X1 - T, F2, SZ1 + 0.05), "oak")
    b.block((-5.6, F2 + 0.38, 5.1), (2.6, 0.76, 0.8), "oak", solid=True, pics={"n": k["desk"], "s": k["desk"]}, sides="nsewu")
    b.block((-6.2, F2 + 0.94, 5.2), (0.7, 0.36, 0.4), "iron", pics={"n": k["radio"]}, sides="nsewu")
    b.show("s", -3.8, -1.6, F2 + 0.95, F2 + 2.15, Z0 + T + 0.04, k["board"])
    for x, y, z, w in ((-3.2, C1, -1.2, 2.0), (-3.2, C1, 3.4, 2.0), (-3.5, C2, 1.6, 2.0), (-3.5, C2, -2.6, 2.0)):
        b.block((x, y - 0.05, z), (w, 0.1, 0.26), "lamp", sides="nsewd")
    b.block((5.8, 3.2, -0.2), (1.8, 0.1, 0.26), "lamp", sides="nsewud")

    notes = ("Oxgate's yard office, 1908: 17.7 x 13.6 m, eaves of 7.2 m, a hipped roof of 9.2 m, a mast to 12.1 m. A step-free door 1.55 "
             "x 2.35 m under a canopy, a door to the tracks behind; a waybill office, a crew room through an arch, a stair to the "
             "yardmaster's floor and its lookout over the corner. One image, 1024 across, painted by the script; the brick is the "
             "role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, EAVE, Z0, Z1, "nsew", proud=0.3)
        f.box(-7.85, 3.65, 7.19, 7.41, -5.65, 5.65, "nsewd", proud=0.2, deep=0.2)
        for i, look in enumerate(ways):
            f.poly([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], look, proud=0.4, deep=0.2)
        f.poly([(-4.3, 9.15, 2.0), (0.1, 9.15, 2.0), (0.1, 9.15, -2.0), (-4.3, 9.15, -2.0)], (0, 1, 0), proud=0.3)
        f.box(-6.67, -5.73, 0, 10.3, Z0 - 0.54, Z0, "newu", proud=0.2, deep=0.2)
        f.box(BX0, BX1, y0, y1, Z1, BZ1, "sewud", proud=0.25, deep=0.3)
        f.box(BX0, X0, y0, y1, BZ0, Z1, "nwud", proud=0.25, deep=0.3)
        f.poly([(BX0 - 0.18, 6.55, BZ1 + 0.18), (BX1 + 0.12, 6.55, BZ1 + 0.18), (BX1 + 0.12, 7.0, Z1), (X0, 7.0, Z1)], (0, 1, 1), proud=0.2, deep=0.1)
        f.poly([(BX0 - 0.18, 6.55, BZ0 - 0.12), (BX0 - 0.18, 6.55, BZ1 + 0.18), (X0, 7.0, Z1), (X0, 7.0, BZ0 - 0.12)], (-1, 1, 0), proud=0.2, deep=0.1)
        f.poly([(-1.33, 2.8, Z1 + 1.48), (2.13, 2.8, Z1 + 1.48), (2.13, 3.12, Z1), (-1.33, 3.12, Z1)], (0, 1, 0), proud=0.2, deep=0.05)
        f.poly([(-1.33, 2.8, Z1 + 1.48), (2.13, 2.8, Z1 + 1.48), (2.13, 3.12, Z1), (-1.33, 3.12, Z1)], (0, -1, 0), proud=0.4, deep=0.16)
        f.box(X1, X2, 0, tin(X2) - 0.07, AZ0, AZ1, "nse", proud=0.3)
        for z, s_ in ((AZ1, 1), (AZ0, -1)):
            f.poly([(X1, tin(X2) - 0.07, z), (X2, tin(X2) - 0.07, z), (X1, tin(X1), z)], (0, 0, s_), proud=0.3)
        f.poly([(3.38, tin(3.38), AZ1 + 0.24), (8.72, tin(8.72), AZ1 + 0.24), (8.72, tin(8.72), AZ0 - 0.24), (3.38, tin(3.38), AZ0 - 0.24)], (0, 1, 0), proud=0.3, deep=0.1)
        f.poly([(-3.47, 9.1, 1.2), (-3.33, 9.1, 1.2), (-3.33, 12.1, 1.2), (-3.47, 12.1, 1.2)], (0, 0, 1), proud=0.2, deep=0.2)
        f.poly([(-3.47, 9.1, 1.2), (-3.33, 9.1, 1.2), (-3.33, 12.1, 1.2), (-3.47, 12.1, 1.2)], (0, 0, -1), proud=0.2, deep=0.2)
    b.finish(notes, tints={"wall": "#7d3f34"}, shots=(("front", 325, 11, 0.6), ("back", 145, 15, 0.6)), middle=(0.0, 4.8, 0.0), far=far,
             eyes=((0.0, 1.7, 17.5, 0), (-16.0, 1.7, 9.0, 60), (0.4, 1.7, 4.7, 320), (-0.6, 1.7, -4.4, 200), (-1.0, 5.2, -4.0, 215), (-8.0, 5.2, 1.5, 150), (4.0, 1.7, 3.8, 45), (6.0, 1.7, -14.0, 190)))


if __name__ == "__main__":
    build()
