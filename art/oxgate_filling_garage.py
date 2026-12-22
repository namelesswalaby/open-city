"""Oxgate: the repair garage and tow berth behind the filling station, painted (`oxgate_filling_garage`).

    python3 art/build.py oxgate_filling_garage

Rattles Found, 1949: painted block under a ribbed tin roof, one bay always open and one door that has not opened since
the car behind it was promised for Tuesday, and a lean-to where the tow truck lives.

Walls, roofs, hoist, bench, racks, posts and drums are shapes. Block, windows, the shut door, tools, chains, parts and
lettering are paint.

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

NAME = "oxgate_filling_garage"
X0, X1, X2, Z0, Z1, T = -11.8, 4.4, 11.6, -6.1, 5.3, 0.28                  # the shop, the berth's far side; rear, front
S0, S1, H, C = -5.7, 4.9, 4.55, 4.43                                      # the berth, back and front; eaves, ceiling
RZ, RY, EY, EZ = -0.4, 5.9, 4.56, 5.98                                    # the ridge and the eaves
BX0, BX1, BY0, BY1 = X1 - 0.02, X2 + 0.26, 4.46, 3.78                     # the lean-to's roof, high side and low

PLAIN = {
    "teal": "#1f5a63", "orange": "#c4552b", "steel": "#858e94", "iron": "#2a2e32", "yellow": "#d6a42b", "plaster": "#d8d2c1", "lamp": "#fff0c4", "door": "#ddd6c4", "blue": "#2f5c80",
    "reveal": "#b5afa0", "frame": "#8d969b", "kerb": "#8d897f", "top": "#9a7a52", "wood": "#65472c",
}


def paint(b):
    k = {}

    def block(r):
        r.blocks(op.NEUTRAL, 0.4, 0.2, 0.012, np.array(op.rgb("#aaa598"), np.float32), vary=0.045, offset=0.5)
        r.mottle(1.6, 1.0, 0.07)
        r.shade(r.box(0, 0, r.mw, 0.8) * op.ramp(-r.Y, -0.8, 0.0), op.STAIN, 0.55)
        cv.runs(r, 24, r.mh, (0.4, 1.7), "#8c857c", 0.35)

    def oily(r):
        cv.ground(r, "#8b877e", joint=3.0)
        r.shade(r.noise(0.9, 0.9) > 0.62, "#3a3630", 0.45)

    def bench(r):
        cv.lined(r, "#5f7a78", "#d9d3c1", 1.4, matchboard=False, rail="#c4552b", top=None, skirting="#2b3336")
        r.shade(r.box(0, 0, r.mw, 0.9) * (r.noise(0.5, 0.4) > 0.55), op.SOOT, 0.3)

    cv.strips(b, 24, {
        "block": (4.6, 30, block, "wall", "zero"), "bay": (4.45, 24, bench),
        "oily": (3.0, 26, oily), "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5)),
        "tin": (2.4, 26, lambda r: cv.seamed(r, "#7c858c", every=0.4, stain="#7a4a2c")),
        "drum": (0.92, 34, lambda r: (r.fill("#2f5c80"), r.mottle(0.4, 0.4, 0.08), r.fill("#1f3f5a", r.box(0, 0.29, r.mw, 0.33) + r.box(0, 0.59, r.mw, 0.63)), r.shade(r.noise(0.2, 0.3) > 0.7, op.RUST, 0.6)))})
    for q in ("tin", "drum"):
        b.paints[q].slide = 0.0

    k["sash"] = outer_window(b, 2.2, 1.4, 5, 3, "#1f5a63", "#b8b2a2", px=40, blinds=(0.0, 0.0), seed=4.0, glow=0.5, joints=0, meet=None, bar=0.035, name="workshop window")
    k["sash_in"] = inner_window(b, 2.2, 1.4, 5, 3, frame="#1f5a63", wall="#d9d3c1", px=24, meet=None, seed=1.5, name="workshop window inside")

    r = b.piece(3.9, 3.5, 40, name="shut bay door")
    r.fill("#1f5a63")
    r.fill("#ddd6c4", r.box(0.15, 0, 3.75, 3.35))
    r.mottle(1.0, 0.6, 0.06)
    for i in range(5):
        y = 0.67 * i
        r.raised(0.15, y, 3.75, y + 0.67, 0.02)
        for j in range(4):
            a = 0.25 + 0.88 * j
            if i == 2:
                r.fill("#2c4048", r.box(a, y + 0.12, a + 0.76, y + 0.55))
                r.light(r.poly([(a + 0.1, y + 0.12), (a + 0.25, y + 0.12), (a + 0.5, y + 0.55), (a + 0.35, y + 0.55)]), "#c9dde2", 0.35)
            else:
                r.shade(r.box(a, y + 0.14, a + 0.76, y + 0.16), "#6e675c", 0.6)
                r.light(r.box(a, y + 0.52, a + 0.76, y + 0.54), "#ffffff", 0.5)
    r.fill("#26221f", r.box(1.8, 0.2, 2.1, 0.26))
    r.fill("#f2ead2", r.box(1.35, 1.0, 2.55, 1.28))
    r.letters("TUESDAY", 1.95, 1.07, 0.15, "#a9322a", thick=0.24, thin=0.17, gap=0.18, serif=False)
    r.shade(r.box(0, 0, 3.9, 0.7) * op.ramp(-r.Y, -0.7, 0.0), op.STAIN, 0.6)
    k["shut"] = r
    r = b.piece(3.9, 3.5, 20, name="shut bay door inside")
    r.fill("#5f7a78")
    r.fill("#a9a698", r.box(0.15, 0, 3.75, 3.35))
    for i in range(5):
        y = 0.67 * i
        r.fill("#6c7072", r.box(0.15, y, 3.75, y + 0.05))
        if i == 2:
            for j in range(4):
                r.fill("#b9ccd4", r.box(0.25 + 0.88 * j, y + 0.12, 1.01 + 0.88 * j, y + 0.55))
    for x in (0.15, 1.05, 1.92, 2.8, 3.67):
        r.fill("#6c7072", r.box(x, 0, x + 0.08, 3.35))
    k["shut_in"] = r

    r = b.piece(5.8, 0.54, 48, name="shop sign")
    cv.signboard(r, "RATTLES FOUND", "#f2ead6", "#c4552b", edge="#1f5a63", second="", serif=False)
    k["sign"] = r
    r = b.piece(6.6, 0.46, 46, name="tow sign")
    r.fill("#c4552b")
    r.fill("#f2ead6", r.box(0.0, 0.03, 6.6, 0.06) + r.box(0, 0.40, 6.6, 0.43))
    r.letters("WE COME AND GET YOU", 3.3, 0.115, 0.23, "#f6efdc", thick=0.25, thin=0.18, gap=0.24, serif=False)
    k["tow"] = r

    r = b.piece(2.7, 1.3, 46, name="tool board")
    r.fill("#a98656")
    r.shade((r.X % 0.1 < 0.02) * (r.Y % 0.1 < 0.02) * 1.0, "#5a4428", 0.7)
    for i in range(8):
        x, h = 0.18 + 0.15 * i, 0.3 + 0.045 * i
        r.shade(r.box(x - 0.01, 1.13 - h, x + 0.04, 1.13), "#4a3820", 0.6)
        r.fill("#8d969b", r.box(x - 0.02, 1.15 - h, x + 0.02, 1.15) + r.oval(x, 1.15, 0.045, 0.045) + r.oval(x, 1.15 - h, 0.04, 0.04))
    for i in range(5):
        x = 0.25 + 0.2 * i
        r.fill(("#a9322a", "#d6a42b")[i % 2], r.box(x - 0.025, 0.28, x + 0.025, 0.42))
        r.fill("#8d969b", r.box(x - 0.01, 0.1, x + 0.01, 0.28))
    r.fill("#f2ead2", r.box(1.5, 0.66, 2.55, 1.2))
    r.letters("LOST", 2.025, 0.98, 0.12, "#26221f", thick=0.24, thin=0.17, gap=0.18, serif=False)
    r.letters("10 MM", 2.025, 0.76, 0.15, "#a9322a", thick=0.24, thin=0.17, gap=0.18, serif=False)
    r.fill("#26282b", r.oval(1.8, 0.34, 0.2, 0.2) + r.oval(2.3, 0.34, 0.24, 0.24))
    r.fill("#a98656", r.oval(1.8, 0.34, 0.15, 0.15) + r.oval(2.3, 0.34, 0.19, 0.19))
    k["board"] = r
    r = b.piece(2.8, 0.92, 38, name="workbench")
    r.fill("#33393d")
    for i in range(4):
        a = 0.06 + 0.68 * i
        for j in range(3 if i % 2 else 1):
            h = 0.25 if i % 2 else 0.77
            r.fill("#4b5a5e", r.box(a, 0.08 + 0.27 * j, a + 0.62, 0.08 + 0.27 * j + h - 0.02))
            r.fill("#aeb6ba", r.box(a + 0.2, 0.08 + 0.27 * j + h - 0.09, a + 0.42, 0.08 + 0.27 * j + h - 0.06))
    k["bench"] = r

    def parts(q, a, c, y, h, i):
        x = a + 0.03
        while x < c - 0.2:
            w = q.rng.uniform(0.16, 0.38)
            t = ("#b9925c", "#8a6440", "#c4552b", "#4b5a5e", "#2f5c80", "#d8d2c1")[int(q.rng.integers(6))]
            u = q.rng.uniform(0.45, 0.8) * h
            q.fill(t, q.box(x, y, x + w, y + u))
            if q.rng.random() < 0.6:
                q.fill("#f2ead2", q.box(x + w * 0.25, y + u * 0.3, x + w * 0.75, y + u * 0.6))
            x += w + 0.03
    r = b.piece(3.8, 2.1, 42, name="parts shelves")
    cv.shelves(r, 0.0, 0.0, 3.8, 2.1, 4, parts, back="#24282b", wood="#858e94")
    k["parts"] = r
    r = b.piece(2.4, 1.5, 44, name="tow chains")
    for x in (0.0,):
        r.fill("#3a3f43")
    r.fill("#65472c", r.box(0, 1.3, 2.4, 1.46))
    for i in range(4):
        x = 0.35 + 0.56 * i
        for y in np.arange(0.3 + 0.12 * (i % 2), 1.3, 0.09):
            r.fill("#d6a42b", r.oval(x, y, 0.045, 0.055))
            r.fill("#3a3f43", r.oval(x, y, 0.018, 0.03))
        r.fill("#aeb6ba", r.oval(x, 0.22 + 0.12 * (i % 2), 0.09, 0.1))
        r.fill("#3a3f43", r.oval(x + 0.02, 0.24 + 0.12 * (i % 2), 0.045, 0.055))
    k["chains"] = r
    r = b.piece(1.3, 0.8, 30, name="roof vent")
    r.fill("#858e94")
    for y in np.arange(0.1, 0.72, 0.09):
        r.fill("#444c51", r.box(0.08, y, 1.22, y + 0.045))
    k["vent"] = r

    b.doors = {}
    r = b.piece(1.0, 2.25, 36, name="shop door")
    cv.panel_door(r, "#1f5a63", glass=True)
    b.doors["door"] = r
    r = b.piece(1.0, 2.25, 30, name="back door")
    cv.panel_door(r, "#1f5a63", glass=False)
    b.doors["iron"] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "teal", "steel", "steel"
    return k


def lean(x):
    return BY0 + (BY1 - BY0) * (x - BX0) / (BX1 - BX0)


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1949), [(X0 + 0.1, X1 - 0.1, 0.0, C + 0.02, Z0 + 0.1, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "oily")
    b.pad(X1, X2, S0, S1, "concrete")
    b.pad(-10.35, -5.25, Z1, 6.68, "concrete", edge="kerb", sides="sew")
    b.pad(1.25, 3.45, Z1, 6.32, "concrete", edge="kerb", sides="sew")
    b.pad(-5.5, -3.3, Z0 - 1.02, Z0, "concrete", edge="kerb", sides="new")
    b.pad(-10.12, -8.28, Z0 - 1.02, Z0, "concrete", edge="kerb", sides="new")
    b.skirt(X0, X1, Z0, Z1, "kerb", up=0.0, down=0.44, out=0.0)
    b.skirt(X1, X2, S0, S1, "kerb", up=0.04, down=0.4, out=0.0, sides="nse")

    # --- the shop's walls ---
    bay, door, back, side = (-7.8, 4.2, 0.0, 3.82), (2.35, 1.3, 0.0, 2.28), (-4.4, 1.25, 0.0, 2.22), (1.6, 1.3, 0.0, 2.25)
    sash = lambda u: (u, 2.2, 1.15, 2.55, k["sash"], k["sash_in"])
    old.wall(b, "x", Z1 - T / 2, X0, X1, H, "block", [bay, door], line="bay", out=1, t=T, line_top=C)
    old.wall(b, "x", Z0 + T / 2, X0, X1, H, "block", [sash(-8.6), back, sash(0.6)], line="bay", out=-1, t=T, line_top=C)
    old.wall(b, "z", X0 + T / 2, Z0, Z1, H, "block", [sash(-3.1), sash(1.9)], line="bay", out=-1, t=T, line_top=C)
    old.wall(b, "z", X1 - T / 2, Z0, Z1, H, "block", [side], line="bay", out=1, t=T, line_top=C)
    b.casing("x", Z1 - T / 2, bay, 1, "teal", t=T)
    b.casing("z", X1 - T / 2, side, 1, "teal", t=T)
    old.door(b, "x", Z1 - T / 2, 1, door, m, t=T, hinge=1)
    old.door(b, "x", Z0 + T / 2, -1, back, m, leaf="iron", t=T)
    b.show("s", -3.85, 0.05, 0.04, 3.54, Z1 + 0.04, k["shut"])
    b.show("n", -3.85, 0.05, 0.04, 3.54, Z1 - T - 0.04, k["shut_in"])
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, C, "plaster")
    b.block((-3.7, 4.22, Z1 + 0.02), (16.2, 0.22, 0.04), "orange", sides="sewud")
    b.block((-1.9, 4.06, Z1 + 0.09), (5.8, 0.54, 0.08), "teal", pics={"s": k["sign"]}, sides="sewudn")

    # --- the roof ---
    xe, xw, zs, zn = X1 + 0.28, X0 - 0.28, RZ + EZ, RZ - EZ
    st = dict(under="steel", edge="orange", thick=0.13)
    b.slope([(xw, EY, zs), (xe, EY, zs), (xe, RY, RZ), (xw, RY, RZ)], "tin", edges=(0, 1, 3), **st)
    b.slope([(xe, EY, zn), (xw, EY, zn), (xw, RY, RZ), (xe, RY, RZ)], "tin", edges=(0, 1, 3), **st)
    for x, s in ((X0, -1), (X1, 1)):
        b.poly([(x, H, Z0), (x, H, Z1), (x, RY - 0.12, RZ)], "block", look=(s, 0, 0))
    b.block((-5.4, 6.0, RZ), (1.45, 0.66, 1.1), "steel", solid=True, pics={w: k["vent"] for w in "nsew"}, sides="nsew")
    b.block((-5.4, 6.38, RZ), (1.62, 0.1, 1.26), "iron", sides="nsewud")

    # --- the tow berth ---
    b.slope([(BX1, BY1, S1 + 0.28), (BX1, BY1, S0 - 0.24), (BX0, BY0, S0 - 0.24), (BX0, BY0, S1 + 0.28)], "tin", under="steel", edge="steel", thick=0.13, edges=(0, 1, 3))
    for z in (S0 + 0.36, -0.4, S1 - 0.22):
        b.block((11.38, 2.0, z), (0.18, 3.2, 0.18), "iron", sides="nsew")
        b.block((11.38, 0.5, z), (0.3, 0.92, 0.3), "yellow", sides="nsewu")
        b.hit((11.38, 1.85, z), (0.24, 3.6, 0.24))
    b.block((11.38, 3.60, -0.4), (0.2, 0.14, 10.4), "iron", sides="ewdns")
    b.wall("x", S0 + 0.11, X1, 11.29, 0.04, 1.85, -1, "block", "block", t=0.22, solid=True)
    b.rect("u", X1, 11.29, S0, S0 + 0.22, 1.85, "kerb")
    b.rect("e", S0, S0 + 0.22, 0.04, 1.85, 11.29, "block")
    b.block((8.0, 0.13, -4.15), (3.1, 0.18, 0.24), "yellow", solid=True)
    z = S1 + 0.34
    a, c = (4.8, lean(4.8) - 0.06), (11.4, lean(11.4) - 0.06)
    b.picture([(a[0], a[1] - 0.4, z), (c[0], c[1] - 0.4, z), (c[0], c[1] + 0.06, z), (a[0], a[1] + 0.06, z)], k["tow"])
    b.poly([(a[0], a[1] - 0.4, z - 0.05), (c[0], c[1] - 0.4, z - 0.05), (c[0], c[1] + 0.06, z - 0.05), (a[0], a[1] + 0.06, z - 0.05)], "orange", look=(0, 0, -1))
    for p, q, w in (((a[0], a[1] - 0.4), (c[0], c[1] - 0.4), (0, -1, 0)), ((a[0], a[1] + 0.06), (c[0], c[1] + 0.06), (0, 1, 0)), ((a[0], a[1] - 0.4), (a[0], a[1] + 0.06), (-1, 0, 0)), ((c[0], c[1] - 0.4), (c[0], c[1] + 0.06), (1, 0, 0))):
        b.poly([(*p, z), (*q, z), (*q, z - 0.05), (*p, z - 0.05)], "orange", look=w)
    b.block((8.0, lean(8.0) - 0.2, -0.4), (0.26, 0.12, 1.8), "lamp", sides="nsewd")
    b.show("e", -3.3, -0.9, 0.5, 2.0, X1 + 0.04, k["chains"])
    b.block((10.6, 0.065, 3.9), (0.44, 0.05, 0.44), "iron", sides="nsewu")
    b.turned(10.6, 3.9, [(0.09, 0.17), (0.38, 0.115), (0.55, 0.08), (0.78, 0.035)], ("orange", "lamp", "orange"), n=7, solid=1.0)

    # --- the shop inside: the open door up on its rails, the hoist, bench, air, parts ---
    b.block((-7.8, 3.98, 2.85), (4.1, 0.08, 3.6), "door", sides="nsewud")
    for x in (-10.15, -5.45):
        b.block((x, 1.8, -2.2), (0.16, 3.52, 0.16), "orange", solid=True, sides="nsew")
        b.block((x, 0.11, -2.2), (0.24, 0.14, 1.3), "orange", solid=True)
    b.block((-7.8, 3.67, -2.2), (4.92, 0.22, 0.18), "orange", solid=True, sides="nsewud")
    b.block((-7.45, 3.4, -2.2), (0.34, 0.32, 0.26), "iron", sides="nsewd")
    b.block((-7.45, 2.85, -2.2), (0.04, 0.8, 0.04), "yellow", sides="nsew")
    b.block((-7.45, 2.42, -2.2), (0.12, 0.14, 0.05), "yellow", sides="nsewd")
    b.block((-11.09, 0.5, -0.5), (0.82, 0.92, 2.8), "iron", solid=True, pics={"e": k["bench"]}, sides="nse")
    b.block((-11.07, 0.99, -0.5), (0.88, 0.06, 2.88), "top", sides="nseud")
    b.block((-10.86, 1.12, 0.5), (0.2, 0.2, 0.34), "blue", sides="nsewu")
    b.show("e", -1.85, 0.75, 1.3, 2.55, X0 + T + 0.04, k["board"])
    b.turned(-11.02, -5.2, [(0.12, 0.34), (1.35, 0.34), (1.52, 0.16)], ("drum", "blue"), n=8, solid=0.8)
    b.block((-11.0, 1.64, -5.2), (0.36, 0.26, 0.3), "iron", solid=True)
    b.block((3.82, 1.09, -2.6), (0.6, 2.1, 3.8), "iron", solid=True, pics={"w": k["parts"]}, sides="nswu")
    for x in (-7.8, -1.9, 2.3):
        b.block((x, C - 0.05, -0.4), (0.26, 0.1, 2.6), "lamp", sides="nsewd")

    # --- behind ---
    for x in (-9.65, -8.75):
        b.turned(x, Z0 - 0.52, [(0.04, 0.3), (0.96, 0.3)], "drum", n=8, solid=0.8)

    notes = ("Oxgate's repair garage and tow berth, 1949: 24 x 13.5 m over all, painted block with its ridge at 5.9 m. One bay stands open, "
             "4.20 x 3.82 m; the other's door is painted shut. Step free: a front door 1.30 x 2.28 m, a back door 1.25 x 2.22 m and a door "
             "through to the berth 1.30 x 2.25 m. The berth is clear to 3.5 m for a tow truck. One image, 1024 across, painted by the "
             "script; the block is the role `wall`, for the game to tint. The workshop is a part of its own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, H, Z0, Z1, "nsew", proud=0.2, deep=0.3)
        for x, s in ((X0, -1), (X1, 1)):
            f.poly([(x, H, Z0), (x, H, Z1), (x, RY - 0.05, RZ)], (s, 0, 0), proud=0.1, deep=0.1)
        f.poly([(xw, EY, zs), (xe, EY, zs), (xe, RY, RZ), (xw, RY, RZ)], (0, 1, 1), proud=0.05, deep=0.1)
        f.poly([(xe, EY, zn), (xw, EY, zn), (xw, RY, RZ), (xe, RY, RZ)], (0, 1, -1), proud=0.05, deep=0.1)
        f.box(-6.12, -4.68, 5.7, 6.42, RZ - 0.55, RZ + 0.55, "nsewu", proud=0.1, deep=0.1)
        for v in (1, -1):
            f.poly([(BX1, BY1 - 0.06, S1 + 0.28), (BX1, BY1 - 0.06, S0 - 0.24), (BX0, BY0 - 0.06, S0 - 0.24), (BX0, BY0 - 0.06, S1 + 0.28)], (0, v, 0), proud=0.12, deep=0.12)
        for v in (1, -1):
            f.poly([(a[0], a[1] - 0.4, z), (c[0], c[1] - 0.4, z), (c[0], c[1] + 0.06, z), (a[0], a[1] + 0.06, z)], (0, 0, v), proud=0.08, deep=0.08)
        f.box(X1, 11.29, 0, 1.85, S0, S0 + 0.22, "nseu", proud=0.05, deep=0.05)
        for z_ in (S0 + 0.36, -0.4, S1 - 0.22):
            f.box(11.24, 11.52, 0, 3.6, z_ - 0.14, z_ + 0.14, "nsew", proud=0.05, deep=0.1)
    b.finish(notes, tints={"wall": "#d3ccba"}, shots=(("front", 28, 13, 0.92), ("back", 208, 15, 0.92)), middle=(-0.1, 2.6, -0.2), far=far,
             eyes=((0.0, 1.7, 18.0, 0), (9.0, 1.7, 13.0, 340), (-7.8, 1.7, 8.0, 0), (-3.0, 1.7, 3.5, 310), (-10.0, 1.7, -4.5, 110), (8.5, 1.7, 3.0, 300), (2.3, 1.7, 4.4, 330), (-4.0, 1.7, -14.0, 185)))


if __name__ == "__main__":
    build()
