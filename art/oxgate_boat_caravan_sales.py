"""Oxgate: the boat and caravan lot on the highway, painted (`oxgate_boat_caravan_sales`).

    python3 art/build.py oxgate_boat_caravan_sales

Wheels and Keels, 1971: a ribbed cream shop under a roof that tips its hat at the road, an open bay where outboards are
mended, two boats on trailers, and behind it the two caravans that never sold, so the family moved in.

Walls, roofs, hulls, trailers, wheels, caravans, awning and tables are shapes. Windows, curtains, ribs, stripes, caravan
doors, life vests and lettering are paint.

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

NAME = "oxgate_boat_caravan_sales"
X0, X1, X2, Z0, Z1, T, C = -7.6, -1.3, 2.2, -1.2, 5.5, 0.24, 3.25         # the shop, the bay's far side; rear, front, walls, ceiling
B0, B1, TB = -0.99, 4.65, 0.22                                            # the bay, back and front
RN, RS, YN, YS = Z0 - 0.36, Z1 + 1.35, 3.50, 4.54                         # the roof, back and front
GX, GN, GS = 7.9, -8.9, 7.9                                               # the gravel
V1, V2 = (-3.45, -6.55, 6.2, 2.36), (3.35, -7.25, 4.8, 2.24)              # the caravans: x, z, long, wide
VY0, VY1 = 0.46, 2.52


def top(z):
    """The shop roof's upper face."""
    return YN + (YS - YN) * (z - RN) / (RS - RN)


def bay(x):
    return 3.32 - 0.095 * (x - X1)


PLAIN = {
    "teal": "#266873", "cedar": "#7d5636", "wood": "#65472c", "cream": "#ebe4d3", "white": "#e9ecec", "navy": "#203b59", "red": "#b5332a", "steel": "#8a9298", "iron": "#272b30",
    "plaster": "#e2dbc9", "lamp": "#fff0c4", "reveal": "#c9c0ad", "frame": "#8d969b", "kerb": "#8d897f", "gold": "#dba92f", "alum": "#a4adb3", "glass": "#5a7a86", "soil": "#5e564a", "tyre": "#24272a",
}


def outboards(r, x0, y0, x1, y1):
    """The shop window: a dinghy oar, life rings, an outboard on a stand."""
    r.fill("#6a8a90", r.box(x0, y0, x1, y1), 0.45)
    for x, c in ((x0 + 0.42, "#b5332a"), (x0 + 1.02, "#dba92f")):
        y = y0 + 1.25
        r.fill(c, r.oval(x, y, 0.27, 0.27))
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            r.fill("#f2efe6", r.oval(x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), 0.07, 0.07))
        r.fill("#4d6a70", r.oval(x, y, 0.14, 0.14))
    x = x1 - 0.5
    r.fill("#7d5636", r.box(x - 0.35, y0 + 0.5, x + 0.35, y0 + 0.58))
    r.fill("#203b59", r.box(x - 0.17, y0 + 0.62, x + 0.17, y0 + 1.02))
    r.fill("#e9ecec", r.box(x - 0.17, y0 + 0.78, x + 0.17, y0 + 0.84))
    r.fill("#272b30", r.box(x - 0.05, y0, x + 0.05, y0 + 0.6))
    for i in range(6):
        r.fill(("#b5332a", "#dba92f", "#266873")[i % 3], r.box(x0 + 0.1 + 0.22 * i, y0, x0 + 0.28 + 0.22 * i, y0 + 0.3 + 0.08 * (i % 2)))


def curtains(r, x0, y0, x1, y1, cloth, dots):
    """A caravan window with somebody home."""
    op.glows(r, x0, y0, x1, y1)
    r.fill("#aeb6ba", r.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05))
    r.fill("#c08f4c", r.box(x0, y0, x1, y1))
    r.light(r.oval((x0 + x1) / 2, y0 + 0.42, 0.4, 0.28), "#ffe3a0", 0.6)
    w = (x1 - x0) * 0.26
    for a, c in ((x0, x0 + w), (x1 - w, x1)):
        r.fill(cloth, r.box(a, y0, c, y1))
        r.shade(((r.X * 9) % 1.0 < 0.35) * r.box(a, y0, c, y1), "#3a2a22", 0.35)
        r.fill(dots, r.box(a, y0 + 0.08, c, y0 + 0.13))
    r.fill(cloth, r.box(x0, y1 - 0.12, x1, y1))
    r.fill("#aeb6ba", r.box((x0 + x1) / 2 - 0.02, y0, (x0 + x1) / 2 + 0.02, y1))


def van(r, stripe, holes, cloth, dots, door=None, name=""):
    r.fill("#e8e1cf")
    r.mottle(1.4, 0.8, 0.06)
    for y in (0.36, 0.40, 1.02, 1.06):
        r.shade(r.box(0, y, r.mw, y + 0.015), "#8d8672", 0.5)
    r.fill(stripe, r.box(0, 0.56, r.mw, 0.86))
    r.fill(stripe, r.box(0, 0.92, r.mw, 0.97))
    if door is not None:
        r.fill("#aeb6ba", r.box(door - 0.42, 0.06, door + 0.42, 1.9))
        r.fill("#266873", r.box(door - 0.38, 0.09, door + 0.38, 1.86))
        r.fill("#aeb6ba", r.box(door + 0.26, 0.86, door + 0.34, 0.94))
        curtains(r, door - 0.22, 1.2, door + 0.22, 1.68, cloth, dots)
    for x, w in holes:
        curtains(r, x - w / 2, 0.92, x + w / 2, 1.58, cloth, dots)
    if name:
        r.letters(name, holes[0][0] if door is None else r.mw - 0.9, 0.62, 0.15, "#f4eddc", thick=0.22, thin=0.15, gap=0.2, serif=True)
    r.shade(r.box(0, 0, r.mw, 0.35) * op.ramp(-r.Y, -0.35, 0.0), op.STAIN, 0.6)
    cv.runs(r, 7, 2.0, (0.3, 1.1), "#7a6a4c", 0.35)


def paint(b):
    k = {}

    def ribs(r):
        r.fill(op.NEUTRAL)
        r.mottle(1.6, 1.4, 0.06)
        f = (r.X / 0.2) % 1.0
        r.shade((f < 0.16) * 1.0, "#8d8672", 0.45)
        r.light((f > 0.5) * (f < 0.66) * 1.0, "#ffffff", 0.35)
        r.shade(r.box(0, 0, r.mw, 0.7) * op.ramp(-r.Y, -0.7, 0.0), op.STAIN, 0.55)
        cv.runs(r, 16, r.mh, (0.3, 1.4), "#8a7a60", 0.3)

    def gravel(r):
        r.fill("#8f897c")
        r.mottle(1.8, 1.8, 0.14)
        r.mottle(0.12, 0.12, 0.16)
        r.shade(r.noise(1.4, 1.1) > 0.68, "#5a5448", 0.25)

    def stripes(r):
        r.fill("#ebe4d3")
        for x in np.arange(0.0, r.mw, 0.5):
            r.fill("#c44934", r.box(x, 0, x + 0.25, r.mh))
        r.mottle(0.8, 0.8, 0.06)

    cv.strips(b, 24, {
        "ribs": (4.3, 30, ribs, "wall", "zero"),
        "lined": (3.27, 26, lambda r: cv.lined(r, "#8a6440", "#dfe0d2", 1.0, matchboard=True, rail="#266873", top=None, skirting="#4a2f1e")),
        "planks": (3.3, 24, lambda r: cv.boards(r, "#96794f", 0.2, upright=True), "painted", "zero"),
        "floor": (1.4, 28, lambda r: cv.boards(r, "#8f6b47", 0.14)), "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5)),
        "gravel": (3.0, 24, gravel), "teal_tin": (2.4, 26, lambda r: cv.seamed(r, "#2c7480", every=0.4, stain="#17444c")),
        "tin": (2.4, 24, lambda r: cv.seamed(r, "#626b72", every=0.4, stain="#6a4a34")), "stripes": (1.76, 30, stripes)})
    for q in ("teal_tin", "tin", "stripes"):
        b.paints[q].slide = 0.0

    k["win"] = cv.shop_window(b, 2.35, 1.8, outboards, "#266873", 2, px=52, trim="#266873", sill=0.12, head=0.08, sides=0.08, name="shop window", seed=0.7, warm="#b9a878", dark="#4a5a58")
    k["win_in"] = inner_window(b, 2.35, 1.8, 2, 1, frame="#266873", wall="#dfe0d2", px=24, meet=None, seed=1.0, land="#8d8878", name="shop window inside")
    k["out"] = outer_window(b, 1.6, 1.4, 2, 1, "#aeb6ba", "#266873", px=42, blinds=(0.3, 0.1), seed=2.0, glow=0.5, joints=0, meet=None, name="side window")
    k["in"] = inner_window(b, 1.6, 1.4, 2, 1, frame="#aeb6ba", wall="#dfe0d2", px=26, meet=None, seed=2.0, name="side window inside")

    r = b.piece(5.8, 0.86, 56, name="roof sign")
    r.fill("#7d5636")
    r.fill("#f2ead6", r.box(0.08, 0.08, 5.72, 0.78))
    r.letters("WHEELS AND KEELS", 2.9, 0.34, 0.34, "#266873", thick=0.26, thin=0.17, gap=0.18, serif=True)
    r.letters("BOATS   CARAVANS   MOST OF THEM TWO WAY", 2.9, 0.15, 0.11, "#b5332a", thick=0.21, thin=0.16, gap=0.24, serif=False)
    cv.runs(r, 7, 0.8, (0.15, 0.5), "#8a6a48", 0.3)
    k["sign"] = r
    r = b.piece(1.76, 0.72, 50, name="bay board")
    r.fill("#266873")
    r.fill("#f2ead6", r.box(0.05, 0.05, 1.71, 0.67))
    r.letters("WE FIX", 0.88, 0.42, 0.15, "#26221f", thick=0.24, thin=0.17, gap=0.2, serif=False)
    r.letters("THE SINKING", 0.88, 0.16, 0.15, "#b5332a", thick=0.24, thin=0.17, gap=0.2, serif=False)
    k["fix"] = r

    # the caravans, each side its own
    k["v1s"] = b.piece(6.2, 2.06, 38, name="gold caravan front")
    van(k["v1s"], "#c9963b", [(1.95, 1.35), (4.45, 1.1)], "#b5563a", "#f0dca0", door=3.28)
    k["v1n"] = b.piece(6.2, 2.06, 30, name="gold caravan back")
    van(k["v1n"], "#c9963b", [(1.75, 1.1), (4.2, 1.35)], "#b5563a", "#f0dca0", name="THE KIDS")
    k["v2s"] = b.piece(4.8, 2.06, 38, name="mint caravan front")
    van(k["v2s"], "#5b8c7a", [(1.2, 1.2), (3.75, 1.1)], "#7a9ab0", "#f2efe0", door=2.58)
    k["v2n"] = b.piece(4.8, 2.06, 30, name="mint caravan back")
    van(k["v2n"], "#5b8c7a", [(1.1, 1.1), (3.5, 1.2)], "#7a9ab0", "#f2efe0", name="NANA")
    k["v1e"] = b.piece(2.36, 2.06, 34, name="gold caravan end")
    van(k["v1e"], "#c9963b", [(1.18, 1.5)], "#b5563a", "#f0dca0")
    k["v2e"] = b.piece(2.24, 2.06, 34, name="mint caravan end")
    van(k["v2e"], "#5b8c7a", [(1.12, 1.4)], "#7a9ab0", "#f2efe0")

    # the boats
    r = b.piece(4.6, 0.82, 46, name="runabout side")
    r.fill("#203b59")
    r.fill("#266873", r.box(0, 0.40, 4.6, 0.46))
    r.fill("#eef0ea", r.box(0, 0.49, 4.6, 0.82))
    r.fill("#aeb6ba", r.box(0, 0.75, 4.6, 0.79))
    r.shade(r.box(0, 0.0, 4.6, 0.2) * op.ramp(-r.Y, -0.2, 0.0), op.NIGHT, 0.4)
    r.light(r.box(0, 0.56, 4.6, 0.60), "#ffffff", 0.5)
    k["hull"] = r
    r = b.piece(1.68, 0.66, 60, name="runabout stern")
    r.fill("#203b59")
    r.fill("#266873", r.box(0, 0.32, 1.68, 0.37))
    r.fill("#eef0ea", r.box(0, 0.39, 1.68, 0.66))
    r.letters("SEA IF", 0.36, 0.46, 0.12, "#203b59", thick=0.23, thin=0.15, gap=0.2, serif=True)
    r.letters("I CARE", 1.32, 0.46, 0.12, "#203b59", thick=0.23, thin=0.15, gap=0.2, serif=True)
    k["stern"] = r
    r = b.piece(3.6, 0.62, 40, name="skiff side")
    r.fill("#a4adb3")
    r.mottle(0.5, 0.3, 0.12)
    for y in (0.2, 0.4):
        r.shade(r.box(0, y, 3.6, y + 0.02), "#4a5257", 0.6)
        r.light(r.box(0, y + 0.02, 3.6, y + 0.04), "#ffffff", 0.4)
    for x in np.arange(0.1, 3.6, 0.45):
        r.shade(r.box(x, 0.0, x + 0.015, 0.62), "#4a5257", 0.4)
    k["skiff"] = r
    r = b.piece(0.62, 0.62, 44, name="wheel")
    r.fill("#24272a")
    r.fill("#c2c8cc", r.oval(0.31, 0.31, 0.17, 0.17))
    r.fill("#7b838b", r.oval(0.31, 0.31, 0.07, 0.07))
    for i in range(5):
        a = math.tau * i / 5
        r.fill("#4a5257", r.oval(0.31 + 0.12 * math.cos(a), 0.31 + 0.12 * math.sin(a), 0.018, 0.018))
    k["wheel"] = r
    for key, c in (("ob_navy", "#203b59"), ("ob_red", "#b5332a"), ("ob_teal", "#266873")):
        r = b.piece(0.44, 0.48, 44, name="outboard " + key[3:])
        r.fill(c)
        r.fill("#e9ecec", r.box(0, 0.2, 0.44, 0.27))
        r.fill("#272b30", r.box(0, 0, 0.44, 0.07) + r.box(0.08, 0.36, 0.36, 0.41))
        k[key] = r

    # the shop inside
    r = b.piece(2.4, 0.88, 38, name="desk")
    cv.boards(r, "#7d5636", 0.16, upright=True)
    r.fill("#f2ead6", r.box(0.55, 0.28, 1.85, 0.66))
    r.letters("CASH OR A", 1.2, 0.48, 0.10, "#26221f", thick=0.22, thin=0.16, gap=0.2, serif=False)
    r.letters("BETTER BOAT", 1.2, 0.34, 0.10, "#b5332a", thick=0.22, thin=0.16, gap=0.2, serif=False)
    k["desk"] = r
    r = b.piece(1.9, 1.8, 42, name="life vests")
    r.fill("#5a3f28")
    for j in range(2):
        for i in range(4):
            x, y = 0.26 + 0.46 * i, 0.12 + 0.88 * j
            c = ("#d9642e", "#dba92f", "#b5332a", "#d9642e")[(i + j) % 4]
            r.fill(c, r.box(x - 0.18, y, x + 0.18, y + 0.58) + r.poly([(x - 0.18, y + 0.58), (x - 0.05, y + 0.58), (x - 0.09, y + 0.72)]) + r.poly([(x + 0.18, y + 0.58), (x + 0.05, y + 0.58), (x + 0.09, y + 0.72)]))
            r.fill("#26221f", r.box(x - 0.18, y + 0.14, x + 0.18, y + 0.19) + r.box(x - 0.18, y + 0.34, x + 0.18, y + 0.39) + r.box(x - 0.015, y, x + 0.015, y + 0.58))
        r.fill("#aeb6ba", r.box(0.04, 0.86 + 0.88 * j, 1.86, 0.89 + 0.88 * j))
    k["vests"] = r
    r = b.piece(1.8, 1.0, 48, name="tide table")
    r.fill("#7d5636")
    r.fill("#f0ead6", r.box(0.05, 0.05, 1.75, 0.95))
    r.letters("TIDES THIS WEEK", 0.9, 0.74, 0.12, "#203b59", thick=0.22, thin=0.16, gap=0.2, serif=False)
    for i in range(7):
        x = 0.24 + 0.22 * i
        r.shade(r.box(x - 0.1, 0.16, x - 0.09, 0.62), "#8d8672", 0.7)
        r.letters("NO", x, 0.34, 0.09, "#b5332a", thick=0.22, thin=0.16, gap=0.2, serif=False)
    k["tides"] = r

    b.doors = {}
    r = b.piece(1.0, 2.25, 36, name="shop door")
    cv.panel_door(r, "#266873", glass=True)
    b.doors["door"] = r
    r = b.piece(1.0, 2.25, 30, name="back door")
    cv.panel_door(r, "#266873", glass=False)
    b.doors["iron"] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "teal", "steel", "steel"
    return k


def wheel(b, k, along, at, side, c, y, r, w, inner=False, n=8):
    """A tyre with its hub painted on. along: which way its axle lies; at: its outer face; c: where on the other way."""
    u0, v0, u1, v1 = k["wheel"].uv()
    P = lambda a, d: (d, y + r * math.sin(a), c + r * math.cos(a)) if along == "x" else (c + r * math.cos(a), y + r * math.sin(a), d)
    s = side if along == "z" else -side
    A = [math.tau * (i + 0.5) / n * s for i in range(n)]
    b._add([P(a, at) for a in A], [(u0 + (u1 - u0) * (0.5 + 0.5 * math.cos(a) * s), v0 + (v1 - v0) * (0.5 + 0.5 * math.sin(a))) for a in A], 1.0, "painted")
    for i in range(n):
        a, c_ = A[i], A[(i + 1) % n]
        m = a + math.tau / n * s / 2
        out = (0, math.sin(m), math.cos(m)) if along == "x" else (math.cos(m), math.sin(m), 0)
        b.poly([P(a, at), P(c_, at), P(c_, at - side * w), P(a, at - side * w)], "tyre", look=out)
    if inner:
        b.poly([P(a, at - side * w) for a in A], "tyre", look=(-side, 0, 0) if along == "x" else (0, 0, -side))


def outboard(b, k, x, y, z, pic, down=0.56):
    b.block((x, y, z), (0.36, 0.46, 0.42), "iron", solid=True, pics={w: k[pic] for w in "nsew"}, sides="nsewud")
    b.block((x, y - 0.23 - down / 2, z), (0.1, down, 0.2), "iron", sides="nsewd")


def hull(b, cx, cz, st, deck, side, stern):
    """A boat's outside from stations (z, half width, half width at the foot, height of the foot), stern first."""
    L = side.mh
    zb = st[-1][0]
    for (z0, w0, f0, y0), (z1, w1, f1, y1) in zip(st, st[1:]):
        t0, t1 = deck(z0), deck(z1)
        lo = max(0.0, L - (t0 - y0))
        uv = side.uv(zb - z1, 0.0, zb - z0, L)
        b.picture([(cx + f1, y1, cz + z1), (cx + f0, y0, cz + z0), (cx + w0, t0, cz + z0), (cx + w1, t1, cz + z1)], uv)
        b.picture([(cx - f0, y0, cz + z0), (cx - f1, y1, cz + z1), (cx - w1, t1, cz + z1), (cx - w0, t0, cz + z0)], uv, flip=True)
    z0, w0, f0, y0 = st[0]
    b.picture([(cx + f0, y0, cz + z0), (cx - f0, y0, cz + z0), (cx - w0, deck(z0), cz + z0), (cx + w0, deck(z0), cz + z0)], stern)


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1664, seed=1971), [(X0 + 0.1, X1 - 0.1, 0.0, C + 0.02, Z0 + 0.1, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the ground: gravel round the shop, not under it ---
    for x0, x1, z0, z1 in ((-GX, X0, GN, GS), (X0, GX, GN, Z0), (X1, X2, Z0, B0), (X2, GX, Z0, GS), (X1, X2, B1, GS), (X0, X1, 6.78, GS)):
        b.pad(x0, x1, z0, z1, "gravel")
    b.skirt(-GX, GX, GN, GS, "soil", up=0.04, down=0.3, out=0.0)
    b.pad(X0, X1, Z0, Z1, "floor")
    b.pad(X1, X2, B0, B1, "concrete")
    b.pad(X0, X1, Z1, 6.78, "concrete")

    # --- the shop ---
    door, back = (-3.15, 1.45, 0.0, 2.3), (-4.85, 1.2, 0.0, 2.2)
    side = [(Z0, top(Z0) - 0.1), (Z1, top(Z1) - 0.1)]
    ow = (k["out"], k["in"])
    old.wall(b, "x", Z1 - T / 2, X0, X1, top(Z1) - 0.1, "ribs", [(-5.85, 2.35, 0.68, 2.48, k["win"], k["win_in"]), door], line="lined", out=1, t=T, line_top=C)
    old.wall(b, "x", Z0 + T / 2, X0, X1, top(Z0) - 0.1, "ribs", [back, (-2.55, 1.4, 0.96, 2.28) + ow], line="lined", out=-1, t=T, line_top=C)
    old.wall(b, "z", X0 + T / 2, Z0, Z1, side, "ribs", [(2.2, 2.1, 0.86, 2.38) + ow], line="lined", out=-1, t=T, line_top=C)
    old.wall(b, "z", X1 - T / 2, Z0, Z1, side, "ribs", [(1.85, 1.4, 0.96, 2.3) + ow], line="lined", out=1, t=T, line_top=C)
    old.door(b, "x", Z1 - T / 2, 1, door, m, t=T, hinge=1)
    old.door(b, "x", Z0 + T / 2, -1, back, m, leaf="iron", t=T)
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, C, "plaster")
    b.block(((X0 + X1) / 2, 3.52, Z1 + 0.025), (X1 - X0, 0.42, 0.05), "teal", sides="sewud")
    b.slope([(X0 - 0.32, YS, RS), (X1 + 0.24, YS, RS), (X1 + 0.24, YN, RN), (X0 - 0.32, YN, RN)], "teal_tin", under="cream", edge="cream", thick=0.13, edges=(0, 1, 2, 3))
    b.block(((X0 + X1) / 2, 4.86, RS - 0.2), (5.8, 0.86, 0.12), "cedar", solid=True, pics={"s": k["sign"]}, sides="nsewud")

    # --- the rigging bay ---
    old.wall(b, "x", B0 + TB / 2, X1, X2, [(X1, bay(X1) - 0.08), (X2, bay(X2) - 0.08)], "ribs", line="planks", out=-1, t=TB)
    old.wall(b, "z", X2 - TB / 2, B0, B1, bay(X2) - 0.08, "ribs", [(1.95, 1.4, 1.1, 2.2) + ow], line="planks", out=1, t=TB)
    b.rect("s", X2 - TB, X2, 0.04, bay(X2) - 0.08, B1, "cedar")
    b.slope([(X2 + 0.26, bay(X2 + 0.26), B1 + 0.23), (X2 + 0.26, bay(X2 + 0.26), B0 - 0.2), (X1, bay(X1), B0 - 0.2), (X1, bay(X1), B1 + 0.23)], "tin", under="cedar", edge="steel", thick=0.12, edges=(0, 1, 3))
    b.block((0.45, 0.62, 0.05), (2.3, 0.1, 0.5), "cedar", solid=True, sides="nsewud")
    for x in (-0.62, 1.52):
        b.block((x, 0.305, 0.05), (0.1, 0.53, 0.5), "cedar", solid=True, sides="nsew")
    for x, q in ((-0.25, "ob_navy"), (0.5, "ob_red"), (1.2, "ob_teal")):
        outboard(b, k, x, 0.98, 0.12, q, down=0.1)
        b.block((x, 0.34, 0.36), (0.1, 0.46, 0.1), "iron", sides="nsewd")
    b.show("w", 2.95, 4.4, 1.35, 1.95, X2 - TB - 0.04, k["fix"])
    b.block((0.45, bay(0.45) - 0.18, 2.0), (0.2, 0.12, 1.2), "lamp", sides="nsewd")

    # --- the pole and its flags ---
    px, pz = 2.45, 6.95
    b.block((px, 2.38, pz), (0.12, 4.68, 0.12), "steel", solid=True, sides="nsewu")
    p, q = np.array((X1 + 0.2, YS - 0.06, RS - 0.05)), np.array((px, 4.5, pz))
    b.bar(tuple(p), tuple(q), 0.03, 0.03, "iron")
    for i in range(7):
        c = p + (q - p) * (i + 0.5) / 7
        for v in (1, -1):
            b.poly([(c[0] - 0.16, c[1], c[2] + 0.03 * v), (c[0] + 0.16, c[1], c[2] + 0.03 * v), (c[0], c[1] - 0.36, c[2] + 0.03 * v)], ("gold", "red", "teal")[i % 3], look=(0, 0, v))

    # --- the runabout ---
    cx, cz = 5.45, 3.55
    deck = lambda z: 1.14 + 0.0452 * (z + 2.2)
    st = [(-2.2, 0.84, 0.50, 0.52), (-0.4, 0.88, 0.52, 0.48), (1.15, 0.72, 0.36, 0.54), (2.22, 0.02, 0.01, 0.72)]
    hull(b, cx, cz, st, deck, k["hull"], k["stern"])
    P = lambda x, z, y=None: (cx + x, deck(z) if y is None else y, cz + z)
    b.poly([P(-0.5, -2.2, 0.52), P(0.5, -2.2, 0.52), P(0.52, -0.4, 0.48), P(-0.52, -0.4, 0.48)], "navy", look=(0, -1, 0))
    b.poly([P(-0.52, -0.4, 0.48), P(0.52, -0.4, 0.48), P(0.36, 1.15, 0.54), P(-0.36, 1.15, 0.54)], "navy", look=(0, -1, 0))
    b.poly([P(-0.36, 1.15, 0.54), P(0.36, 1.15, 0.54), P(0.01, 2.22, 0.72), P(-0.01, 2.22, 0.72)], "navy", look=(0, -1, 0))
    a, f0, f1 = 0.72, -2.08, 0.35
    e = 0.88 - 0.16 * (f1 + 0.4) / 1.55
    b.poly([P(-e, f1), P(e, f1), P(0.72, 1.15), P(0.02, 2.22), P(-0.02, 2.22), P(-0.72, 1.15)], "teal", look=(0, 1, 0))
    b.poly([P(-0.84, -2.2), P(0.84, -2.2), P(a, f0), P(-a, f0)], "white", look=(0, 1, 0))
    for v in (1, -1):
        b.poly([P(0.84 * v, -2.2), P(0.88 * v, -0.4), P(e * v, f1), P(a * v, f1), P(a * v, f0)], "white", look=(0, 1, 0))
        b.poly([P(a * v, f0), P(a * v, f1), P(a * v, f1, 0.72), P(a * v, f0, 0.72)], "white", look=(-v, 0, 0))
        b.poly([P(0.4 * v - 0.24, -0.6, 1.02), P(0.4 * v + 0.24, -0.6, 1.02), P(0.4 * v + 0.24, -0.18, 1.02), P(0.4 * v - 0.24, -0.18, 1.02)], "teal", look=(0, 1, 0))
        b.block((cx + 0.4 * v, 1.15, cz - 0.64), (0.48, 0.5, 0.1), "teal", sides="nsewu")
        b.block((cx + 0.4 * v, 0.86, cz - 0.39), (0.48, 0.3, 0.4), "white", sides="sew")
    b.poly([P(-a, f0, 0.72), P(a, f0, 0.72), P(a, f1, 0.72), P(-a, f1, 0.72)], "steel", look=(0, 1, 0))
    b.poly([P(-a, f1), P(a, f1), P(a, f1, 0.72), P(-a, f1, 0.72)], "white", look=(0, 0, -1))
    b.poly([P(-a, f0), P(a, f0), P(a, f0, 0.72), P(-a, f0, 0.72)], "white", look=(0, 0, 1))
    b.block((cx, 0.89, cz - 1.84), (1.4, 0.34, 0.44), "teal", sides="su")
    for v in (1, -1):
        b.poly([P(-0.72, 0.42, deck(0.42)), P(0.72, 0.42, deck(0.42)), P(0.64, 0.12, 1.66), P(-0.64, 0.12, 1.66)], "glass", look=(0, 0.3 * v, v)) if v > 0 else \
            b.poly([P(-0.72, 0.40, deck(0.40)), P(0.72, 0.40, deck(0.40)), P(0.64, 0.10, 1.66), P(-0.64, 0.10, 1.66)], "glass", look=(0, 0.3 * v, v))
    b.hit((cx, 0.86, cz - 0.9), (1.7, 0.74, 2.6))
    b.hit((cx, 0.92, cz + 1.0), (1.3, 0.8, 1.2))
    outboard(b, k, cx, 1.26, cz - 2.4, "ob_navy")

    def trailer(cx, cz, w, y, back, nose, axle, r, x, name):
        for v in (1, -1):
            b.bar((cx + w * v, y, cz + back), (cx + 0.02 * v, y, cz + nose), 0.09, 0.09, name, solid=True)
            wheel(b, k, "x", cx + x * v, v, cz + axle, r + 0.04, r, 0.18, inner=True)
        b.block((cx, r + 0.04, cz + axle), (2 * x - 0.36, 0.09, 0.1), "iron", solid=True, sides="nsud")
        b.block((cx, y, cz + back + 0.2), (2 * w - 0.1, 0.08, 0.1), name, sides="nsud")
        b.block((cx, (0.04 + y) / 2, cz + nose - 0.35), (0.08, y - 0.04, 0.08), "iron", solid=True, sides="nsew")

    trailer(cx, cz, 0.6, 0.40, -2.05, 2.8, -0.45, 0.33, 1.02, "steel")
    b.bar((cx, 0.44, cz + 2.45), (cx, 0.98, cz + 2.52), 0.09, 0.09, "steel")

    # --- the skiff ---
    cx, cz = 5.75, -2.55
    deck = lambda z: 0.90 + 0.034 * (z + 1.75)
    st = [(-1.75, 0.68, 0.58, 0.44), (0.7, 0.70, 0.60, 0.44), (1.75, 0.42, 0.34, 0.58)]
    hull(b, cx, cz, st, deck, k["skiff"], k["skiff"].uv(0, 0, 1.36, 0.62))
    P = lambda x, z, y=None: (cx + x, deck(z) if y is None else y, cz + z)
    b.picture([P(-0.34, 1.75, 0.58), P(0.34, 1.75, 0.58), P(0.42, 1.75), P(-0.42, 1.75)], k["skiff"].uv(0, 0, 0.84, 0.62))
    b.poly([P(-0.58, -1.75, 0.44), P(0.58, -1.75, 0.44), P(0.6, 0.7, 0.44), P(-0.6, 0.7, 0.44)], "alum", look=(0, -1, 0))
    b.poly([P(-0.6, 0.7, 0.44), P(0.6, 0.7, 0.44), P(0.34, 1.75, 0.58), P(-0.34, 1.75, 0.58)], "alum", look=(0, -1, 0))
    b.poly([P(-0.62, -1.68, 0.60), P(0.62, -1.68, 0.60), P(0.64, 0.7, 0.60), P(-0.64, 0.7, 0.60)], "steel", look=(0, 1, 0))
    b.poly([P(-0.64, 0.7), P(0.64, 0.7), P(0.42, 1.75), P(-0.42, 1.75)], "alum", look=(0, 1, 0))
    b.poly([P(-0.64, 0.7), P(0.64, 0.7), P(0.64, 0.7, 0.60), P(-0.64, 0.7, 0.60)], "alum", look=(0, 0, -1))
    b.poly([P(-0.62, -1.68), P(0.62, -1.68), P(0.62, -1.68, 0.60), P(-0.62, -1.68, 0.60)], "alum", look=(0, 0, 1))
    b.poly([P(-0.68, -1.75), P(0.68, -1.75), P(0.62, -1.68), P(-0.62, -1.68)], "alum", look=(0, 1, 0))
    for v in (1, -1):
        b.poly([P(0.62 * v, -1.68), P(0.64 * v, 0.7), P(0.64 * v, 0.7, 0.60), P(0.62 * v, -1.68, 0.60)], "alum", look=(-v, 0, 0))
        b.poly([P(0.68 * v, -1.75), P(0.70 * v, 0.7), P(0.64 * v, 0.7), P(0.62 * v, -1.68)], "alum", look=(0, 1, 0))
    for z in (-1.1, 0.0):
        b.block((cx, 0.86, cz + z), (1.22, 0.06, 0.32), "cedar", sides="nsud")
    b.hit((cx, 0.7, cz - 0.1), (1.36, 0.5, 3.4))
    outboard(b, k, cx, 1.08, cz - 1.97, "ob_red", down=0.44)
    trailer(cx, cz, 0.46, 0.36, -1.6, 2.2, -0.3, 0.28, 0.9, "iron")

    # --- the caravans ---
    for (cx, cz, L, W), key, hitch in ((V1, "v1", -1), (V2, "v2", 1)):
        b.block((cx, (VY0 + VY1) / 2, cz), (L, VY1 - VY0, W), "iron", solid=True, sides="nsewd", pics={"s": k[key + "s"], "n": k[key + "n"], "e": k[key + "e"], "w": k[key + "e"]})
        x0, x1, z0, z1, y0, y1, i, j = cx - L / 2, cx + L / 2, cz - W / 2, cz + W / 2, VY1, VY1 + 0.24, 0.3, 0.26
        b.rect("u", x0 + i, x1 - i, z0 + j, z1 - j, y1, "white")
        for A, look in (([(x0, y0, z1), (x1, y0, z1), (x1 - i, y1, z1 - j), (x0 + i, y1, z1 - j)], (0, 1, 1)), ([(x1, y0, z0), (x0, y0, z0), (x0 + i, y1, z0 + j), (x1 - i, y1, z0 + j)], (0, 1, -1)),
                        ([(x1, y0, z1), (x1, y0, z0), (x1 - i, y1, z0 + j), (x1 - i, y1, z1 - j)], (1, 1, 0)), ([(x0, y0, z0), (x0, y0, z1), (x0 + i, y1, z1 - j), (x0 + i, y1, z0 + j)], (-1, 1, 0))):
            b.poly(A, "white", look=look)
        b.hit((cx, (y0 + y1) / 2, cz), (L - 0.4, 0.24, W - 0.3))
        b.block((cx + 0.65, y1 + 0.05, cz), (0.58, 0.1, 0.58), "steel")
        for dx in (-0.38, 0.38):
            for dz in (-0.38, 0.38):
                b.block((cx + dx * L, 0.25, cz + dz * W), (0.28, 0.42, 0.24), "kerb", solid=True, sides="nsew")
        for v in (1, -1):
            wheel(b, k, "z", cz + v * (W / 2 + 0.1), v, cx - hitch * 0.35, 0.38, 0.34, 0.2)
        hx = cx + hitch * L / 2
        for v in (1, -1):
            b.bar((hx, 0.51, cz + 0.55 * v), (hx + hitch * 1.15, 0.51, cz + 0.02 * v), 0.09, 0.09, "iron", solid=True)
            b.turned(hx + hitch * 0.42, cz + 0.24 * v, [(0.56, 0.19), (1.02, 0.19), (1.16, 0.09)], "white", n=7, solid=0.8)
        b.block((hx + hitch * 0.42, 0.56, cz), (0.4, 0.05, 0.9), "iron", sides="nsewd")
        b.block((hx + hitch * 1.0, 0.255, cz), (0.08, 0.43, 0.08), "iron", solid=True, sides="nsew")
        b.block((cx + 0.18, 0.2, z1 + 0.3), (0.86, 0.32, 0.5), "cedar", solid=True, sides="sewu")
    cx, cz, L, W = V1
    z1 = cz + W / 2
    b.slope([(cx - 2.46, 2.14, z1 + 1.7), (cx + 2.26, 2.14, z1 + 1.7), (cx + 2.26, 2.46, z1), (cx - 2.46, 2.46, z1)], "stripes", under="cream", edge="cream", thick=0.05, edges=(0, 1, 3))
    for x in (cx - 2.3, cx + 2.1):
        b.block((x, 1.07, z1 + 1.6), (0.07, 2.06, 0.07), "steel", solid=True, sides="nsew")

    # --- the table everybody eats at ---
    tx, tz = 0.25, -4.35
    b.block((tx, 0.76, tz), (1.76, 0.07, 0.84), "cedar", solid=True, sides="nsewud")
    for v in (1, -1):
        b.block((tx, 0.46, tz + 0.64 * v), (1.76, 0.06, 0.3), "cedar", solid=True, sides="nsewud")
        b.block((tx + 0.62 * v, 0.385, tz), (0.09, 0.69, 0.7), "wood", solid=True, sides="nsew")
        b.block((tx + 0.62 * v, 0.36, tz), (0.07, 0.1, 1.5), "wood", sides="nsewud")
    b.turned(tx + 0.3, tz + 0.1, [(0.795, 0.05), (0.92, 0.07)], "red", n=6)

    # --- the shop inside ---
    b.block((-6.35, 0.48, 1.35), (1.3, 0.88, 2.4), "cedar", solid=True, pics={"e": k["desk"]}, sides="nse")
    b.block((-6.35, 0.95, 1.35), (1.38, 0.06, 2.48), "cream", sides="nsewud")
    b.block((-6.5, 1.12, 1.9), (0.4, 0.28, 0.4), "iron", solid=True)
    b.block((-1.74, 0.94, 3.75), (0.4, 1.8, 1.9), "wood", solid=True, pics={"w": k["vests"]}, sides="nswu")
    b.show("s", -7.25, -5.6, 1.3, 2.22, Z0 + T + 0.04, k["tides"])
    b.block((-4.45, C - 0.05, 2.2), (0.26, 0.1, 2.2), "lamp", sides="nsewd")

    notes = ("Oxgate's boat and caravan lot, 1971: 15.8 x 16.8 m of gravel, a shop under a roof tipped up to 4.5 m with its sign to 5.3 m, an "
             "open rigging bay, a runabout and a skiff on trailers, and two lived-in caravans behind with an awning and a table. Step free: "
             "a front door 1.45 x 2.30 m and a back door 1.20 x 2.20 m. The caravans are shut. One image, 1024 across, painted by the "
             "script; the ribbed walls are the role `wall`, for the game to tint. The shop's room is a part of its own, `inside`.")

    def far(f):
        f.poly([(-GX, 0.04, GS), (GX, 0.04, GS), (GX, 0.04, GN), (-GX, 0.04, GN)], (0, 1, 0), proud=0.01, deep=0.05)
        f.box(X0, X1, 0, 4.3, Z1 - 0.1, Z1, "s", proud=0.15, deep=0.3)
        f.box(X0, X1, 0, 3.42, Z0, Z0 + 0.1, "n", proud=0.15, deep=0.3)
        for x, s in ((X0, -1), (X1, 1)):
            f.poly([(x, 0, Z0), (x, 0, Z1), (x, top(Z1), Z1), (x, top(Z0), Z0)], (s, 0, 0), proud=0.15, deep=0.3)
        for v in (1, -1):
            f.poly([(X0 - 0.32, YS, RS), (X1 + 0.24, YS, RS), (X1 + 0.24, YN, RN), (X0 - 0.32, YN, RN)], (0, v, 0), proud=0.2, deep=0.2)
            f.poly([(-7.35, 4.43, RS - 0.14), (-1.55, 4.43, RS - 0.14), (-1.55, 5.29, RS - 0.14), (-7.35, 5.29, RS - 0.14)], (0, 0, v), proud=0.15, deep=0.15)
        f.poly([(X1, bay(X1), B1 + 0.23), (X2 + 0.26, bay(X2 + 0.26), B1 + 0.23), (X2 + 0.26, bay(X2 + 0.26), B0 - 0.2), (X1, bay(X1), B0 - 0.2)], (0, 1, 0), proud=0.05, deep=0.15)
        f.box(X1, X2, 0, 2.95, B0, B1, "ne", proud=0.1, deep=0.15)
        f.box(X1, X2, 0, 2.95, B0 + 0.2, B1, "s", proud=0.1, deep=5.5)
        for cx, cz, L, W in (V1, V2):
            f.box(cx - L / 2, cx + L / 2, 0.3, VY1 + 0.12, cz - W / 2, cz + W / 2, "nsewu", proud=0.15, deep=0.2)
        cx, cz, L, W = V1
        f.poly([(cx - 2.46, 2.14, cz + W / 2 + 1.7), (cx + 2.26, 2.14, cz + W / 2 + 1.7), (cx + 2.26, 2.46, cz + W / 2), (cx - 2.46, 2.46, cz + W / 2)], (0, 1, 0), proud=0.05, deep=0.05)
        f.box(4.6, 6.3, 0.45, 1.2, 1.35, 4.7, "nsewu", proud=0.1, deep=0.25)
        f.poly([(4.6, 1.2, 4.7), (6.3, 1.2, 4.7), (5.45, 1.3, 5.77)], (0, 1, 0), proud=0.2, deep=0.3)
        f.box(5.05, 6.45, 0.4, 0.95, -4.3, -0.8, "nsewu", proud=0.1, deep=0.25)
        f.poly([(2.39, 0, pz), (2.51, 0, pz), (2.51, 4.7, pz), (2.39, 4.7, pz)], (0, 0, 1), proud=0.2, deep=0.2)
        f.poly([(2.39, 0, pz), (2.51, 0, pz), (2.51, 4.7, pz), (2.39, 4.7, pz)], (0, 0, -1), proud=0.2, deep=0.2)
    b.finish(notes, tints={"wall": "#e6dcc4"}, shots=(("front", 22, 14, 1.15), ("back", 205, 18, 1.15)), middle=(-0.6, 1.9, -0.4), far=far,
             eyes=((0.5, 1.7, 19.0, 0), (9.2, 1.7, 8.6, 320), (-3.1, 1.7, 5.0, 335), (-5.2, 1.7, -0.7, 150), (0.4, 1.7, 7.6, 10), (-0.6, 1.7, -2.2, 215), (8.6, 1.7, -5.4, 300), (1.2, 1.7, -2.6, 100)))


if __name__ == "__main__":
    build()
