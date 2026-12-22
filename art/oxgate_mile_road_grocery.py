"""Oxgate east side: the mile road's supermarket, painted (`oxgate_mile_road_grocery`).

    python3 art/build.py oxgate_mile_road_grocery

A supermarket of 1986, 48 x 25.5 m: buff brick to the road and grey block to the lane, a green canopy along the
front, a gabled sign over two pairs of sliding doors, and a lower wing to the east for the bakery and the bottle
return. Behind, a lorry dock 1.15 m up, with a stair outside and a ramp within.

Volumes, canopy, posts, sign, dock, ramp, shelves and tills are shapes. What stands behind the glass and on the
shelves, prices, shutters, trolleys, brick and lettering are paint.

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

NAME = "oxgate_mile_road_grocery"
X0, X1, XA, Z0, Z1, ZS = -24.0, 17.5, 24.0, -13.0, 12.5, -7.2     # the hall, the bakery's wing, the stockroom's wall
T = 0.34
HALL, PAR = 6.2, 6.95
WING, LOW = 4.8, 5.35
DOCK = 1.15

PLAIN = {
    "green": "#2a5c49", "ochre": "#c98a2c", "steel": "#535b61", "dark": "#2d3236", "white": "#e4e6e8", "plaster": "#e6e1d5", "wood": "#87603d", "rubber": "#212326", "lamp": "#f6e8b8", "shelf": "#cbc6ba",
    "reveal": "#b9ada0", "frame": "#535b61", "soil": "#3a2a1e", "yellow": "#d6a32c",
}


def goods(r, a, c, y, h, i):
    """A supermarket's shelf: the same thing eight times, then something else."""
    x = a
    while x < c - 0.2:
        tone = ("#c99f38", "#3a6c96", "#b04238", "#6d9a4c", "#e9e2cf", "#7a4f7a", "#d67a2e")[int(r.rng.integers(7))]
        lab = ("#efe8d6", "#26221f", "#c0432e", "#e6bd3c")[int(r.rng.integers(4))]
        n, w = int(r.rng.integers(4, 9)), float(r.rng.uniform(0.10, 0.19))
        k = float(r.rng.uniform(0.6, 0.92))
        for _ in range(n):
            if x > c - w:
                break
            if r.rng.random() > 0.05:
                r.fill(tone, r.box(x, y, x + w - 0.015, y + h * k))
                r.fill(lab, r.box(x + 0.02, y + h * k * 0.35, x + w - 0.035, y + h * k * 0.65))
            x += w
        x += 0.02


def store(posters):
    def inside(r, x0, y0, x1, y1):
        """The shop from the car park: tube lights, aisles end on, a poster or two on the glass."""
        r.fill("#cfc9b0", r.box(x0, y0, x1, y1), 0.55)
        for x in np.arange(x0 + 0.3, x1, 0.95):
            r.fill("#fff8e0", r.poly([(x, y1 - 0.10), (x + 0.5, y1 - 0.10), (x + 0.42, y1 - 0.2), (x + 0.08, y1 - 0.2)]))
        r.fill("#c98a2c", r.box(x0, y1 - 0.62, x1, y1 - 0.45))
        r.fill("#2a5c49", r.box(x0, y1 - 0.78, x1, y1 - 0.62))
        cv.shelves(r, x0, y0, x1, y0 + 1.25, 4, goods, back="#6b665a", wood="#cbc6ba")
        for i, (x, a, b_) in enumerate(posters):
            px = x0 + (x1 - x0) * x
            r.fill("#f5efdc", r.box(px - 0.62, y0 + 1.05, px + 0.62, y0 + 2.05))
            r.fill(("#c0432e", "#2a5c49")[i % 2], r.box(px - 0.62, y0 + 1.75, px + 0.62, y0 + 2.05))
            r.letters(a, px, y0 + 1.81, 0.18, "#f5efdc", thick=0.24, thin=0.18, gap=0.2, serif=False)
            r.letters(b_, px, y0 + 1.30, 0.24, "#26221f", thick=0.24, thin=0.18, gap=0.16, serif=False)
    return inside


def bread(r, x0, y0, x1, y1):
    cv.shelves(r, x0 + 0.05, y0, x1 - 0.05, y1 - 0.45, 3, lambda q, a, c, y, h, i: cv.loaf_row(q, a, c, y, 6 + i, h * 0.75), back="#7a5a3a")
    cv.lamp_in(r, (x0 + x1) / 2, y1 - 0.35, y1)


def ribs(r, colour, step=0.10):
    r.fill(colour)
    f = (r.Y / step) % 1.0
    r.shade(np.broadcast_to((f < 0.35) * 1.0, (r.ny, r.nx)), op.SOOT, 0.5)
    r.light(np.broadcast_to((f > 0.75) * 1.0, (r.ny, r.nx)), "#ffffff", 0.35)
    r.shade(r.box(0, 0, r.mw, 0.5) * op.ramp(-r.Y, -0.5, 0.0), op.STAIN, 0.6)
    for _ in range(int(r.mw * 3)):
        r.drip(r.rng.uniform(0, r.mw), r.mh, r.rng.uniform(0.5, 1.8), 0.05, op.RUST, 0.3)


def paint(b):
    k = {}

    def cinder(r):
        r.blocks("#b2aea5", 0.4, 0.2, 0.012, np.array(op.rgb("#8a877f"), np.float32), vary=0.05, offset=0.5)
        r.mottle(1.6, 1.0, 0.08)
        r.fill("#9c9a90", r.box(0, 0, r.mw, 1.1), 0.5)
        cv.runs(r, 30, r.mh, (0.6, 2.4), op.STAIN, 0.4)

    def hall(r):                                                                # a green band and an ochre one, as in 1986
        r.fill("#e9e3d2")
        r.mottle(1.8, 1.0, 0.06)
        r.fill("#2a5c49", r.box(0, 4.1, r.mw, 4.6))
        r.fill("#c98a2c", r.box(0, 4.6, r.mw, 4.78))
        r.fill("#8f8a7c", r.box(0, 0, r.mw, 0.14))
        r.shade(r.box(0, 0.14, r.mw, 0.7) * op.ramp(-r.Y, -0.7, -0.1), op.STAIN, 0.35)
        for i, w in enumerate(("PRODUCE", "DAIRY", "THANK YOU FOR SHOPPING", "MEAT")):
            r.letters(w, 4 + 7.8 * i, 4.2, 0.30, "#f2ece0", thick=0.22, thin=0.16, gap=0.3, serif=False)
    cv.strips(b, 32, {
        "brick": (3.4, 28, lambda r: (op.brick(r, "wall"), cv.runs(r, 16, r.mh, (0.4, 2.0), "#8c857c", 0.3)), "wall", "zero"),
        "base": (1.6, 26, lambda r: op.brick(r, "#8c7258"), "painted", "zero"), "cinder": (3.6, 24, cinder, "painted", "zero"),
        "hall": (5.9, 22, hall), "lined": (4.5, 22, lambda r: cv.lined(r, "#d9b06a", "#efe6cf", 1.3, matchboard=False, rail="#2a5c49", top="#cfc4a8", skirting="#5a5046")),
        "floor": (2.4, 26, lambda r: (cv.tiles(r, "#dcd6c6", "#cdc8b8", 0.4), [r.fill("#7f9f8a", r.box(x, y, x + 0.4, y + 0.4), 0.7) for x in np.arange(0, 32, 2.4) for y in (0.0,)], r.light(r.noise(1.4, 0.4) ** 2, "#ffffff", 0.3), r.shade(r.noise(0.7, 0.9) ** 2, op.STAIN, 0.22)), "painted", "zero"),
        "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5)), "roof": (2.0, 24, cv.felt),
        "canopy": (0.44, 34, lambda r: (r.fill("#2a5c49"), r.fill("#c98a2c", r.box(0, 0, r.mw, 0.09)), r.light(r.box(0, 0.40, r.mw, 0.44), "#ffffff", 0.3),
                                        [r.letters(w, 2.3 + 5.3 * i, 0.16, 0.19, "#f2ece0", thick=0.22, thin=0.16, gap=0.35, serif=False) for i, w in enumerate(("FRESH PRODUCE", "MEAT", "DAIRY", "SEVEN DAYS", "PLENTY", "OPEN EARLY"))]))})
    b.paints["floor"].slide = 0.0
    b.paints["hall"].slide = 0.0

    kw = dict(warm="#b8ad88", dark="#6a675c", floor="#a8a496", trim="#535b61")
    k["win_a"] = cv.shop_window(b, 5.6, 2.55, store(((0.22, "EGGS", "2 FOR 3"), (0.70, "TURNIPS", "FREE"))), "#3a4247", 4, px=42, name="shop window, west", seed=0.4, **kw)
    k["win_b"] = cv.shop_window(b, 5.6, 2.55, store(((0.45, "HAM", "ASK US"),)), "#3a4247", 4, px=42, name="shop window, middle", seed=1.6, **kw)
    k["win_c"] = cv.shop_window(b, 1.8, 2.0, bread, "#3a4247", 2, px=44, name="bakery window", seed=2.2, trim="#535b61")
    k["in"] = inner_window(b, 2.8, 2.4, 2, 1, frame="#535b61", wall="#e9e3d2", px=20, meet=None, seed=1.0, land="#8d8878", name="window inside")

    r = b.piece(7.8, 1.05, 48, name="store sign")
    cv.signboard(r, "MILE ROAD FOODS", "#f2ece0", "#a8382c", edge="#c98a2c", second="A MILE FROM MOST THINGS", serif=False)
    k["sign"] = r
    r = b.piece(4.6, 0.6, 44, name="bakery sign")
    cv.signboard(r, "BAKERY", "#f2ece0", "#2a5c49", edge="#c98a2c", second="AND BOTTLE RETURN", serif=False)
    k["bakery"] = r
    r = b.piece(1.05, 2.5, 40, name="sliding door")
    r.fill("#3a4247")
    for y0, y1 in ((0.1, 1.05), (1.15, 2.4)):
        r.fill("#33454e", r.box(0.08, y0, 0.97, y1))
        r.light(r.poly([(0.1, y0), (0.35, y0), (0.8, y1), (0.55, y1)]), "#cfe0e4", 0.4)
    r.fill("#c0432e", r.oval(0.52, 1.45, 0.16, 0.16))
    r.fill("#f2ece0", r.box(0.40, 1.42, 0.64, 1.48))
    k["slide"] = r
    r = b.piece(3.4, 0.95, 40, name="trolleys")
    r.fill("#3b3f42")
    r.shade(r.box(0, 0, 3.4, 0.35), op.NIGHT, 0.6)
    for x in np.arange(0.0, 3.3, 0.24):
        for q in (0.0, 0.06, 0.12):
            r.fill("#aeb6ba", r.line(x + q, 0.38 + q * 0.4, x + q + 0.05, 0.86, 0.012))
        r.fill("#a8382c", r.box(x, 0.86, x + 0.18, 0.92))
        r.fill("#8d969b", r.line(x + 0.05, 0.36, x + 0.02, 0.12, 0.02))
        r.fill("#15171a", r.oval(x + 0.03, 0.07, 0.055, 0.06))
    r.fill("#c5ccd0", r.box(0, 0.60, 3.4, 0.62) + r.box(0, 0.74, 3.4, 0.76))
    k["carts"] = r
    r = b.piece(2.1, 1.2, 40, name="ice chest")
    r.fill("#e4e6e8")
    r.fill("#3a7fa8", r.box(0.06, 0.12, 2.04, 1.08))
    r.letters("ICE", 1.05, 0.42, 0.44, "#f4f8fa", thick=0.24, thin=0.18, gap=0.2, serif=False)
    r.fill("#f4f8fa", r.box(0.06, 0.86, 2.04, 0.96) * (r.noise(0.10, 0.10) > 0.4))
    k["ice"] = r
    r = b.piece(2.7, 2.9, 28, name="roller shutter")
    ribs(r, "#9ba3a9")
    r.letters("TWO", 1.35, 1.7, 0.5, "#4a5054", thick=0.22, thin=0.16, gap=0.2, serif=False)
    k["shutter"] = r
    r = b.piece(1.9, 1.36, 28, name="skip")
    ribs(r, "#2a5c49", 0.3)
    r.letters("NOT FOOD", 0.95, 0.75, 0.2, "#e6dcc0", thick=0.2, thin=0.15, gap=0.25, serif=False)
    k["skip"] = r

    for key, n in (("aisle", "groceries"), ("aisle2", "more groceries")):
        r = b.piece(4.0, 1.84, 38, name=n)
        cv.shelves(r, 0, 0, 4.0, 1.84, 5, goods, back="#8a8578", wood="#cbc6ba")
        for y in np.arange(0.0, 1.7, 0.368):                                        # price tickets along each edge
            for x in np.arange(0.1, 3.9, 0.33):
                r.fill("#f5e08a" if r.rng.random() < 0.3 else "#f5efdc", r.box(x, y + 0.01, x + 0.12, y + 0.05))
        k[key] = r
    r = b.piece(1.2, 1.84, 34, name="aisle end")
    cv.shelves(r, 0, 0, 1.2, 1.4, 4, goods, back="#8a8578", wood="#cbc6ba")
    r.fill("#a8382c", r.box(0, 1.4, 1.2, 1.84))
    r.letters("STILL", 0.6, 1.64, 0.13, "#f2ece0", thick=0.22, thin=0.16, gap=0.22, serif=False)
    r.letters("CHEAP", 0.6, 1.46, 0.13, "#f2ece0", thick=0.22, thin=0.16, gap=0.22, serif=False)
    k["end"] = r
    r = b.piece(6.07, 2.3, 34, name="cold cabinets")
    r.fill("#d5d8d6")
    for i in range(6):
        a = 0.03 + 1.0 * i
        r.fill("#20282c", r.box(a + 0.04, 0.3, a + 0.97, 2.02))
        cv.shelves(r, a + 0.06, 0.32, a + 0.95, 1.98, 5, goods, back="#3a464c", wood="#c5ced2")
        r.light(r.box(a + 0.04, 0.3, a + 0.97, 2.02), "#d9f0f4", 0.18)
        r.light(r.poly([(a + 0.1, 0.3), (a + 0.3, 0.3), (a + 0.75, 2.02), (a + 0.55, 2.02)]), "#ffffff", 0.3)
        r.fill("#8d969b", r.box(a + 0.90, 0.9, a + 0.93, 1.5))
    r.fill("#2a5c49", r.box(0, 2.06, 6.07, 2.3))
    r.letters("COLD THINGS", 3.03, 2.11, 0.13, "#f2ece0", thick=0.22, thin=0.16, gap=0.3, serif=False)
    k["cold"] = r
    r = b.piece(2.6, 0.92, 34, name="till")
    r.fill("#535b61")
    r.raised(0.05, 0.1, 2.55, 0.72, 0.03)
    r.fill("#c98a2c", r.box(0, 0.76, 2.6, 0.84))
    r.fill("#26221f", r.box(0, 0.84, 2.6, 0.92))
    k["till"] = r
    r = b.piece(2.2, 0.9, 34, name="produce table")
    cv.boards(r, "#87603d", 0.15, upright=True)
    r.fill("#5a4028", r.box(0, 0.78, 2.2, 0.90))
    k["stand"] = r
    for key, tones, n in (("greens", ("#5d9239", "#7fb04a", "#3f6a2c", "#9ac05a"), "cabbages"), ("reds", ("#b53e33", "#d0633a", "#8f2f2a", "#e0a03a"), "apples")):
        r = b.piece(2.0, 1.3, 36, name=n)
        r.fill("#3a2a1e")
        for y in np.arange(0.08, 1.3, 0.13):
            for x in np.arange(0.07, 2.0, 0.135):
                c = tones[int((x / 0.52)) % 4] if key == "reds" else tones[int(r.rng.integers(4))]
                q = x + 0.03 * math.sin(y * 40)
                r.fill(c, r.oval(q, y, 0.068, 0.064))
                r.light(r.oval(q - 0.02, y + 0.02, 0.025, 0.02), "#ffffff", 0.45)
        k[key] = r
    r = b.piece(3.4, 1.55, 34, name="bakery counter")
    r.fill("#87603d", r.box(0, 0, 3.4, 0.6))
    for i in range(4):
        r.raised(0.05 + 0.84 * i, 0.08, 0.83 + 0.84 * i, 0.52, 0.03)
    cv.shelves(r, 0, 0.6, 3.4, 1.55, 2, lambda q, a, c, y, h, i: cv.loaf_row(q, a, c, y, 13, h * 0.6), back="#5a4430")
    r.light(r.box(0, 0.6, 3.4, 1.55), "#d9ecf0", 0.15)
    for x in (0.5, 2.1):
        r.light(r.poly([(x, 0.6), (x + 0.25, 0.6), (x + 0.6, 1.55), (x + 0.35, 1.55)]), "#ffffff", 0.35)
    k["counter"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#2a5c49", "bakery door", True), ("iron", "#535b61", "staff door", False)):
        r = b.piece(1.0, 2.35, 34, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "steel", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1536, seed=1986), [(X0 + 0.1, X1 - 0.02, 0.0, HALL - 0.25, Z0 + 0.1, Z1 - 0.1), (X1 - 0.1, XA - 0.1, 0.0, WING - 0.2, ZS + 0.1, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx = Z1 - T / 2, Z0 + T / 2, X0 + T / 2
    CH, CW = HALL - 0.32, WING - 0.28                                           # the two ceilings

    # --- the ground ---
    b.pad(X0, X1, ZS, Z1, "floor")
    b.pad(X1, XA, ZS, Z1, "floor")
    b.pad(X0, X1, Z0, ZS, "concrete")
    b.skirt(X0, X1, Z0, Z1, "base", sides="nsw", out=0.03)
    b.skirt(X1, XA, ZS, Z1, "base", sides="nse", out=0.03)
    b.pad(X0 - 0.8, XA + 0.8, Z1, Z1 + 2.9, "concrete", edge="concrete")
    b.pad(X0, 19.0, Z0 - 3.6, Z0, "concrete", edge="concrete")

    # --- the front ---
    ways = [(-14.3, 2.2, 0.0, 2.52), (-10.1, 2.2, 0.0, 2.52)]
    shops = [(-2.8, 5.6, 0.9, 3.45, k["win_a"]), (4.6, 5.6, 0.9, 3.45, k["win_b"]), (12.0, 5.6, 0.9, 3.45, k["win_a"])]
    b.wall("x", fz, X0, X1, 0.0, CH, 1, "brick", "hall", gaps=ways + shops, t=T, base=0.0, line_base=0.04)
    for u, w, s, h, _ in shops:
        for i in range(2):
            b.show("n", u - w / 2 + w / 2 * i, u + w / 2 * i, s - 0.05, h + 0.05, Z1 - T - 0.03, k["in"])
    for g in ways:
        b.casing("x", fz, g, 1, "steel", t=T)
    for x in (-15.95, -12.2, -8.45):
        b.show("s", x - 0.525, x + 0.525, 0.04, 2.54, Z1 + 0.05, k["slide"])
    b.rect("s", X0, -16.6, 0.0, 0.88, Z1 + 0.03, "base")
    b.rect("s", -7.8, X1, 0.0, 0.8, Z1 + 0.03, "base")
    b.block((-3.05, 3.88, Z1 + 1.42), (41.2, 0.44, 2.86), "green", solid=True, sides="sewu", pics={})
    b.rect("s", -23.65, 17.55, 3.66, 4.1, Z1 + 2.87, "canopy")
    b.rect("d", -23.65, 17.55, Z1, Z1 + 2.85, 3.66, "plaster")
    for x in (-23.2, -17.0, -7.4, -0.1, 8.3, 16.9):
        b.post(x, Z1 + 2.62, 0.04, 3.66, 0.24, "dark")
        b.rect("d", x - 0.32, x + 0.32, Z1 + 0.55, Z1 + 2.35, 3.63, "lamp")
    b.block((-12.2, 7.6, Z1 + 0.25), (10.2, 1.35, 1.1), "brick", solid=True, sides="nsewd")     # the sign over the doors
    b.block((-12.2, 7.6, Z1 + 0.84), (7.8, 1.05, 0.08), "ochre", pics={"s": k["sign"]}, sides="nsewud")
    b.rect("s", -17.3, -7.1, 6.93, 7.05, Z1 + 0.83, "ochre")
    for s in (1, -1):
        b.slope([(-12.2 + s * 5.3, 8.27, Z1 + 0.93), (-12.2 + s * 5.3, 8.27, Z1 - 0.43), (-12.2, 9.4, Z1 - 0.43), (-12.2, 9.4, Z1 + 0.93)], "green", edge="ochre", under="dark", thick=0.12, edges=(0, 1, 3))
    for z, look in ((Z1 + 0.83, 1), (Z1 - 0.33, -1)):
        b.poly([(-17.1, 8.2, z), (-7.3, 8.2, z), (-12.2, 9.3, z)], "green", look=(0, 0, look))
    for z in (Z1 + 0.7, Z1 + 2.1):                                               # trolleys, in from the rain
        b.rail((-22.7, 0.0, z), (-18.1, 0.0, z), "steel", h=0.94, every=1.6)
    b.block((-20.6, 0.5, Z1 + 1.4), (3.4, 0.9, 0.66), "steel", solid=True, pics={"s": k["carts"], "n": k["carts"], "u": k["carts"].uv(0, 0.40, 3.4, 0.90)})
    b.block((5.8, 0.65, Z1 + 0.58), (2.1, 1.22, 0.92), "white", solid=True, pics={"s": k["ice"]})

    # --- the bakery's wing ---
    door, g = (19.6, 1.35, 0.0, 2.35), (22.1, 1.8, 0.95, 2.95, k["win_c"], k["in"])
    b.wall("x", fz, X1, XA, 0.0, CW, 1, "brick", "lined", gaps=[door, g], t=T, base=0.0, line_base=0.04)
    old.door(b, "x", fz, 1, door, m, t=T)
    b.block((20.75, 3.25, Z1 + 0.55), (6.3, 0.3, 1.1), "green", solid=True, sides="sewud")
    b.show("s", 18.45, 23.05, 3.62, 4.22, Z1 + 0.05, k["bakery"])
    g = (2.5, 2.2, 1.05, 2.95, k["win_c"], k["in"])
    b.wall("z", XA - T / 2, ZS, Z1, 0.0, CW, 1, "brick", "lined", gaps=[g], t=T, base=0.0, line_base=0.04)
    b.wall("x", ZS + T / 2, X1, XA, 0.0, CW, -1, "cinder", "lined", t=T, base=0.0, line_base=0.04)
    for along, at, a, c, out, f in (("x", fz, X1, XA, 1, "brick"), ("z", XA - T / 2, ZS, Z1, 1, "brick"), ("x", ZS + T / 2, X1, XA, -1, "cinder")):
        b.wall(along, at, a, c, CW, LOW, out, f, "brick", t=T, cap="steel", base=0.0)
    b.floor(X1, XA - T, ZS + T, Z1 - T, WING, "roof", thick=0.28, under="plaster")

    # --- the hall's other walls ---
    b.wall("z", wx, Z0, Z1, 0.0, CH, -1, "brick", "hall", t=T, base=0.0, line_base=0.04)
    ex = X1 - T / 2
    b.wall("z", ex, Z0, ZS, 0.0, CH, 1, "cinder", "cinder", t=T, base=0.0, line_base=0.04)
    b.wall("z", ex, ZS, Z1, CW, CH, 1, "brick", "hall", t=T, base=0.0, line_base=0.04)
    b.rect("d", X1 - T, X1, ZS, Z1 - T, CW, "plaster")
    dock, staff = (-15.8, 2.6, DOCK, 4.0), (8.5, 1.35, 0.0, 2.35)
    b.wall("x", bz, X0, X1, 0.0, CH, -1, "cinder", "cinder", gaps=[dock, staff], t=T, base=0.0, line_base=0.04)
    for along, at, a, c, out, f in (("x", fz, X0, X1, 1, "brick"), ("z", wx, Z0, Z1, -1, "brick"), ("z", ex, Z0, ZS, 1, "cinder"), ("z", ex, ZS, Z1, 1, "brick"), ("x", bz, X0, X1, -1, "cinder")):
        b.wall(along, at, a, c, CH, PAR, out, f, "cinder", t=T, cap="steel", base=0.0)
    b.floor(X0 + T, X1 - T, Z0 + T, Z1 - T, HALL, "roof", thick=0.32, under="plaster")
    for x, z in ((-14.0, -5.5), (-8.5, -5.5), (3.5, -4.0), (10.5, 1.5)):
        b.block((x, HALL + 0.55, z), (2.6, 1.1, 1.9), "steel", solid=True)

    # --- the dock ---
    b.block((-13.2, DOCK / 2, -14.55), (12.0, DOCK, 3.1), "concrete", solid=True)
    old.stair(b, "x", -5.35, -7.2, -15.35, -13.75, 0.04, DOCK, "concrete", filled=True)
    old.rail(b, (-19.1, DOCK, -16.0), (-19.1, DOCK, -13.1), "dark")
    for x in (-15.8, -10.8):
        for d in (-1.35, 1.35):
            b.block((x + d, 0.8, -16.16), (0.28, 0.56, 0.12), "rubber", sides="newud")
        b.rect("n", x - 1.1, x + 1.1, DOCK - 0.12, DOCK, -16.13, "yellow")
    b.block((-15.8, 4.2, Z0 - 0.21), (2.86, 0.44, 0.42), "dark", sides="newud")
    b.casing("x", bz, dock, -1, "dark", t=T)
    b.show("n", -12.15, -9.45, DOCK, 4.05, Z0 - 0.03, k["shutter"])
    b.block((-13.3, 4.55, Z0 - 1.4), (12.4, 0.18, 2.8), "dark", solid=True, sides="newud")
    old.door(b, "x", bz, -1, staff, m, leaf="iron", t=T)
    b.block((8.5, 2.55, Z0 - 0.55), (1.95, 0.12, 1.1), "dark", solid=True, sides="newud")
    for x in (0.8, 3.4):
        b.block((x, 0.7, Z0 - 1.35), (1.85, 1.32, 1.3), "green", solid=True, pics={"n": k["skip"]})
        b.block((x, 1.4, Z0 - 1.35), (1.92, 0.08, 1.36), "rubber", sides="nsewu")

    # --- the stockroom: the ramp down from the dock's door ---
    b.wall("x", ZS, X0 + T, X1 - T, 0.04, CH, 1, "hall", "cinder", gaps=[(-14.5, 2.0, 0.04, 2.45), (10.5, 2.0, 0.04, 2.45)], t=0.24, base=0.04, line_base=0.04)
    hi = [(-17.3, DOCK, -12.66), (-14.3, DOCK, -12.66), (-14.3, 0.05, -9.8), (-17.3, 0.05, -9.8)]
    lo = [(x, 0.0, z) for x, _, z in hi]
    b.loft(lo, hi, solid=True, seen=False)
    b.poly(hi, "concrete", look=(0, 1, 0))
    for x, s in ((-17.3, -1), (-14.3, 1)):
        b.poly([(x, 0.04, -12.66), (x, DOCK, -12.66), (x, 0.05, -9.8)], "concrete", look=(s, 0, 0))
    for x, z in ((-21.6, -11.4), (-21.6, -9.4), (2.0, -11.6), (13.8, -11.6)):    # pallets of what comes next
        b.block((x, 0.75, z), (1.9, 1.42, 1.3), "wood", solid=True, pics={w: k["aisle2"].uv(0, 0.37, 1.9, 1.84) for w in "nsew"})

    # --- the shop ---
    for i in range(3):
        a = -10.85 + 6.0667 * i
        b.show("s", a, a + 6.0667, 0.04, 2.34, -6.07, k["cold"])
    b.block((-1.75, 1.19, -6.55), (18.2, 2.3, 0.96), "white", solid=True, sides="ewu")
    for i, x in enumerate((-15.0, -9.0, -3.0, 3.0, 9.0)):
        b.block((x, 0.96, 0.2), (1.2, 1.84, 8.0), "shelf", solid=True, sides="u")
        for j in range(2):
            b.show("e", -3.8 + 4.0 * j, 0.2 + 4.0 * j, 0.04, 1.88, x + 0.6, k["aisle" if (i + j) % 2 else "aisle2"])
            b.show("w", -3.8 + 4.0 * j, 0.2 + 4.0 * j, 0.04, 1.88, x - 0.6, k["aisle2" if (i + j) % 2 else "aisle"])
        for w, z in (("s", 4.2), ("n", -3.8)):
            b.show(w, x - 0.6, x + 0.6, 0.04, 1.88, z, k["end"])
    for x in (-13.5, -10.3, -7.1, -3.9):
        b.block((x, 0.5, 7.8), (0.86, 0.92, 2.6), "rubber", solid=True, pics={"e": k["till"], "w": k["till"]})
        b.block((x + 0.15, 1.14, 7.1), (0.38, 0.36, 0.38), "shelf")
        b.block((x - 0.36, 1.65, 8.9), (0.06, 1.4, 0.06), "steel", sides="nsew")
        b.block((x - 0.36, 2.4, 8.9), (0.34, 0.34, 0.12), "ochre", sides="nsewud")
    for i, x in enumerate((3.5, 8.0, 12.5)):
        b.block((x, 0.48, 7.8), (2.2, 0.88, 1.5), "wood", solid=True, pics={w: k["stand"] for w in "nsew"})
        pic = k[("greens", "reds", "greens")[i]]
        p, t = [(x - 1.05, 0.92, 7.1), (x - 1.05, 0.92, 8.5), (x + 1.05, 0.92, 8.5), (x + 1.05, 0.92, 7.1)], [(x - 0.7, 1.2, 7.55), (x - 0.7, 1.2, 8.05), (x + 0.7, 1.2, 8.05), (x + 0.7, 1.2, 7.55)]
        for a, c, u in ((1, 2, (0.0, 0.0, 2.0, 0.6)), (3, 0, (0.0, 0.6, 2.0, 1.2)), (2, 3, (0.0, 0.0, 1.3, 0.6)), (0, 1, (0.7, 0.6, 2.0, 1.2))):
            b.picture([p[a], p[c], t[c], t[a]], pic.uv(*u))
        b.picture([t[1], t[2], t[3], t[0]], pic.uv(0.3, 0.3, 1.7, 0.9))
    for a in (-1.9, 1.5):
        b.show("w", a, a + 3.4, 0.04, 1.59, 20.2, k["counter"])
    b.block((20.8, 0.8, 1.5), (1.2, 1.55, 6.8), "wood", solid=True, sides="nseu")
    for x in (-18.0, -11.0, -4.0, 3.0, 10.0, 16.0):
        for z in (-3.5, 2.5, 8.5):
            b.block((x, CH - 0.05, z), (0.45, 0.09, 3.6), "lamp", sides="ewd")
    for z in (-3.0, 3.0, 9.0):
        b.block((20.8, CW - 0.05, z), (0.45, 0.09, 2.4), "lamp", sides="ewd")

    notes = ("The mile road's supermarket: 48 x 25.5 m, parapet 7 m, a sign over the doors to 9.4 m, a bakery's wing of 5.4 m. Two "
             "step-free doors 2.2 m wide under a canopy, the bakery's own door, a staff door behind and a lorry dock 1.15 m up, open, "
             "with a stair outside and a ramp down within. Tills, five aisles, cold cabinets, produce, a stockroom. One image, 1024 "
             "across, painted by the script; the brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, PAR, Z0, Z1, "nsew", proud=0.3)
        f.poly([(X0, HALL + 0.35, Z1), (X1, HALL + 0.35, Z1), (X1, HALL + 0.35, Z0), (X0, HALL + 0.35, Z0)], (0, 1, 0), proud=0.4)
        f.box(X1, XA, 0, LOW, ZS, Z1, "nse", proud=0.3)
        f.poly([(X1, WING + 0.3, Z1), (XA, WING + 0.3, Z1), (XA, WING + 0.3, ZS), (X1, WING + 0.3, ZS)], (0, 1, 0), proud=0.3)
        f.box(-23.65, 17.55, 3.66, 4.1, Z1, Z1 + 2.86, "sewud", proud=0.2, deep=0.3)
        for x in (-23.2, -17.0, -7.4, -0.1, 8.3, 16.9):
            f.poly([(x - 0.14, 0, Z1 + 2.7), (x + 0.14, 0, Z1 + 2.7), (x + 0.14, 3.66, Z1 + 2.7), (x - 0.14, 3.66, Z1 + 2.7)], (0, 0, 1), proud=0.2, deep=0.3)
        f.box(-17.3, -7.1, 6.93, 8.27, Z1 - 0.3, Z1 + 0.82, "nsew", proud=0.3)
        f.ridge(-17.5, -6.9, Z1 - 0.43, Z1 + 0.93, 8.27, 9.4, along="z")
        f.box(-19.2, -7.2, 0, DOCK, -16.1, Z0, "newu", proud=0.2, deep=0.3)
        f.box(-19.5, -7.1, 4.46, 4.64, Z0 - 2.8, Z0, "newud", proud=0.2, deep=0.3)
        f.box(17.6, 23.9, 3.1, 3.4, Z1, Z1 + 1.1, "sewu", proud=0.2, deep=0.3)
    b.finish(notes, tints={"wall": "#c2a98d"}, shots=(("front", 328, 14, 1.0), ("back", 148, 17, 1.0)), middle=(0.0, 3.0, -0.5), far=far,
             eyes=((-12.2, 1.7, 26.0, 0), (1.5, 1.7, 21.0, 0), (20.5, 1.7, 21.0, 0), (-12.2, 1.7, 11.0, 20), (0.0, 1.7, 5.6, 0), (12.0, 1.7, 10.5, 330), (17.2, 1.7, 7.0, 60), (-13.0, 2.9, -14.5, 210), (-11.0, 1.7, -20.0, 180)))


if __name__ == "__main__":
    build()
