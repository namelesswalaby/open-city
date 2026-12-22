"""Oxgate: Beepis's housing office and its repair vans' workshop, painted (`oxgate_housing_office`).

    python3 art/build.py oxgate_housing_office

Where the company's tenants pay the rent: a red brick office of 1923, 15.4 x 12 m on two floors, with a limestone
porch, a gold frieze and one stepped corner carrying the company's name; and set back to the west a painted block
workshop with a bay for a van behind. Inside are the rent counter with its brass wickets, a bench to wait on, a
stair to the ledger room, and the workshop's pipes and benches.

Volumes, porch, stair, rails, counter, cabinets and racks are shapes. Sashes, sills, lintels, the wickets' brass,
drawers, ledgers, tools and lettering are paint.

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

NAME = "oxgate_housing_office"
XW, XM, X1 = -11.5, -4.5, 10.9                          # the workshop's west side, the office's, the office's east
Z0, Z1, WZ0, WZ1 = -6.5, 5.5, -7.0, 3.1                 # the office front to back, the workshop
T = 0.30
C1, F2, C2, PAR = 3.72, 3.90, 7.53, 7.9                 # the ground floor's ceiling, the floor over it, its ceiling, the parapet
WC, WP = 3.72, 4.35                                     # the workshop's ceiling and parapet
SX, SZ0, SZ1 = 8.82, -3.42, 2.82                        # the stairwell: its west side, its head, its foot

PLAIN = {
    "stone_": "#cfc6b2", "gold": "#d99e2b", "pale": "#f4f0e4", "wood": "#7c5433", "dark": "#523620", "green": "#355943", "steel": "#8e97a0", "iron": "#2f353b", "plaster": "#ebe6da", "lamp": "#fff1bd", "reveal": "#8a5a48",
    "frame": "#efe8d6", "copper": "#b5703a",
}


def office(words):
    def inside(r, x0, y0, x1, y1):
        """The rent office from the pavement: brown walls, a globe lamp, cabinets, gilt letters on the glass."""
        r.fill("#6f6248", r.box(x0, y0, x1, y1), 0.6)
        n = max(2, int((x1 - x0) / 0.5))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            r.fill("#355943", r.box(a + 0.02, y0, a + (x1 - x0) / n - 0.02, y0 + 0.62))
            for j in range(3):
                r.fill("#c99b38", r.box(a + 0.18, y0 + 0.1 + 0.2 * j, a + 0.3, y0 + 0.13 + 0.2 * j))
        for x in (x0 + 0.7, x1 - 0.7):
            r.fill("#fff1c4", r.oval(x, y1 - 0.32, 0.13, 0.13))
            r.light(r.oval(x, y1 - 0.32, 0.45, 0.4), "#ffd890", 0.35)
        for i, t in enumerate(words):
            r.letters(t, (x0 + x1) / 2, y0 + 1.05 - 0.34 * i, 0.27 if i == 0 else 0.15, "#e6bd5a", thick=0.2, thin=0.12, gap=0.2, serif=True)
    return inside


def paint(b):
    k = {}
    red = "#8f4334"

    def shop(r):                                                                # painted block, grubby to the knee
        r.blocks("#d8d1c0", 0.4, 0.2, 0.012, np.array(op.rgb("#b3ab98"), np.float32), vary=0.03, offset=0.5)
        r.mottle(1.5, 1.0, 0.06)
        r.shade(r.box(0, 0, r.mw, 0.9) * op.ramp(-r.Y, -0.9, 0.0), "#6b5f4c", 0.45)
        cv.runs(r, 14, r.mh, (0.5, 2.0), "#7a5c3c", 0.35)
    cv.strips(b, 26, {
        "brick": (3.9, 34, lambda r: (op.brick(r, "wall"), cv.runs(r, 14, r.mh, (0.4, 1.8), "#8c857c", 0.35)), "wall", "zero"),
        "base": (0.8, 34, lambda r: cv.concrete(r, "#bfb6a2"), "painted", "zero"), "block": (3.6, 24, shop, "painted", "zero"),
        "band": (0.42, 40, lambda r: (r.fill("#cfc6b2"), r.mottle(0.6, 0.6, 0.07), r.light(r.box(0, 0.36, r.mw, 0.42), "#ffffff", 0.35), r.shade(r.box(0, 0, r.mw, 0.06), op.SOOT, 0.5), [r.shade(r.box(x, 0, x + 0.012, 0.42), op.STAIN, 0.6) for x in np.arange(0.9, 26, 1.1)])),
        "lined": (3.68, 26, lambda r: cv.lined(r, "#6b4a30", "#ddd2b4", 1.15, matchboard=True, rail="#523620", top="#b8ab8a", skirting="#3a281a")),
        "terrazzo": (1.6, 28, lambda r: (cv.tiles(r, "#cfc9bc", "#8f5f50", 0.4), r.shade(r.noise(1.0, 0.8) ** 2, op.STAIN, 0.3)), "painted", "zero"),
        "oak": (1.5, 26, lambda r: cv.boards(r, "#8a6242", 0.13)), "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948c", joint=1.5)), "roof": (2.0, 24, cv.felt)})
    b.paints["terrazzo"].slide = 0.0

    kw = dict(warm="#8a7448", dark="#3f3628", trim="#cfc6b2", sill=0.14, head=0.16, sides=0.08)
    k["rent"] = cv.shop_window(b, 3.3, 1.8, office(("RENT", "PAID HERE")), "#efe8d6", 2, px=48, name="rent window", seed=0.3, **kw)
    k["repairs"] = cv.shop_window(b, 3.1, 1.8, office(("REPAIRS", "ASKED FOR HERE")), "#efe8d6", 2, px=48, name="repairs window", seed=1.4, **kw)
    k["in"] = inner_window(b, 1.6, 1.8, 1, 1, frame="#523620", wall="#ddd2b4", px=24, meet=None, seed=1.0, land="#8d8878", name="window inside")
    tall = outer_window(b, 1.55, 1.75, 3, 4, "#efe8d6", "#cfc6b2", px=42, blinds=(0.45, 0.45, 0.45), seed=1.0, glow=0.3, joints=0, name="ledger room window")
    side = outer_window(b, 1.55, 1.75, 3, 4, "#efe8d6", "#cfc6b2", px=36, blinds=(0.2, 0.2, 0.2), seed=3.0, joints=0, name="side window")
    pane = inner_window(b, 1.55, 1.75, 3, 4, frame="#523620", wall="#ddd2b4", px=26, seed=2.0, name="sash inside")
    mill = outer_window(b, 2.0, 1.3, 4, 3, "#355943", "#b3ab98", px=36, blinds=(0.0,), seed=4.0, joints=0, meet=None, name="workshop window")
    mill_in = inner_window(b, 2.0, 1.3, 4, 3, frame="#355943", wall="#d8d1c0", px=22, meet=None, seed=4.0, name="workshop window inside")
    b.windows = {(1.55, 1.78): (tall, pane)}
    for q in ((1.5, 1.53), (1.5, 1.75), (1.55, 1.75), (1.6, 1.5)):
        b.windows[q] = (side, pane)
    for q in ((2.2, 1.33), (1.8, 1.3)):
        b.windows[q] = (mill, mill_in)

    def sign(key, w, h, name, text, colour, ink, second="", serif=True, px=48, edge="#d99e2b"):
        r = b.piece(w, h, px, name=name)
        cv.signboard(r, text, colour, ink, edge=edge, second=second, serif=serif)
        k[key] = r
    sign("name", 6.4, 0.6, "company sign", "BEEPIS HOUSING OFFICE", "#f4f0e4", "#7a2f26")
    sign("crest", 3.6, 0.6, "crest", "BEEPIS", "#d99e2b", "#5a2018", second="ONE BIG FAMILY  WEEKLY RATES", edge="#f4f0e4", px=56)
    sign("porch", 3.6, 0.30, "porch sign", "EVERY DAY IS RENT DAY", "#cfc6b2", "#5a4a38", edge=None, serif=False)
    sign("vans", 3.6, 0.44, "workshop sign", "REPAIRS  SOON", "#f4f0e4", "#355943", serif=False)
    r = b.piece(0.42, 0.56, 90, name="rent slot")
    r.fill("#c99b38")
    r.raised(0.02, 0.02, 0.40, 0.54, 0.02)
    r.fill("#1a1512", r.box(0.07, 0.36, 0.35, 0.40))
    r.letters("AFTER", 0.21, 0.22, 0.07, "#523620", thick=0.2, thin=0.15, gap=0.2, serif=False)
    r.letters("HOURS", 0.21, 0.11, 0.07, "#523620", thick=0.2, thin=0.15, gap=0.2, serif=False)
    k["slot"] = r

    r = b.piece(4.8, 1.78, 40, name="rent counter")
    r.fill("#7c5433")
    r.mottle(1.6, 0.15, 0.1)
    for i in range(6):
        r.raised(0.05 + 0.79 * i, 0.1, 0.80 + 0.79 * i, 0.92, 0.035)
    r.fill("#523620", r.box(0, 0.98, 4.8, 1.06))
    r.fill("#3a3226", r.box(0, 1.06, 4.8, 1.78))
    for i, x in enumerate((0.75, 2.4, 4.05)):                                    # three wickets, one of them open
        r.fill("#e6d6a8" if i == 1 else "#6b5a3c", r.box(x - 0.62, 1.10, x + 0.62, 1.66))
        r.fill("#c99b38", np.maximum(r.box(x - 0.66, 1.06, x + 0.66, 1.70) - r.box(x - 0.61, 1.06, x + 0.61, 1.65), 0))
        for q in np.arange(x - 0.55, x + 0.56, 0.11):
            if i != 1 or q < x - 0.3 or q > x + 0.3:
                r.fill("#c99b38", r.box(q - 0.01, 1.08, q + 0.01, 1.66))
        r.letters(("CLOSED", "RENT", "CLOSED")[i], x, 1.695, 0.06, "#f4e6b8", thick=0.2, thin=0.15, gap=0.25, serif=False)
    k["counter"] = r
    r = b.piece(2.6, 1.36, 36, name="cabinets")
    cv.drawers(r, "#355943", 3, 4, "#c99b38")
    k["cabinets"] = r
    r = b.piece(1.6, 0.76, 36, name="desk")
    r.fill("#7c5433")
    r.fill("#2a1d14", r.box(0.55, 0, 1.05, 0.62))
    for a in (0.03, 1.08):
        for j in range(3):
            r.raised(a, 0.05 + 0.2 * j, a + 0.49, 0.23 + 0.2 * j, 0.02)
            r.fill("#c99b38", r.box(a + 0.18, 0.13 + 0.2 * j, a + 0.31, 0.15 + 0.2 * j))
    k["desk"] = r
    r = b.piece(1.6, 0.84, 40, name="desk top")
    r.fill("#7c5433")
    r.mottle(1.0, 0.1, 0.12)
    r.fill("#355943", r.box(0.4, 0.08, 1.2, 0.6))
    for a, y, c in ((0.5, 0.14, "#f4f0e4"), (0.82, 0.18, "#e9dfc0"), (0.08, 0.3, "#8f3f2f"), (1.28, 0.42, "#3f5a7a")):
        r.fill(c, r.box(a, y, a + 0.28, y + 0.36))
        for j in range(5):
            r.fill("#7a7062", r.box(a + 0.04, y + 0.05 + 0.055 * j, a + 0.23, y + 0.06 + 0.055 * j), 0.6)
    k["top"] = r
    r = b.piece(2.6, 1.5, 40, name="wall map")                                    # every house the company owns, and the ones it would like
    r.fill("#523620")
    r.fill("#e6dcc0", r.box(0.06, 0.06, 2.54, 1.44))
    r.fill("#9cb8c0", r.poly([(0.06, 1.44), (0.06, 0.5), (0.3, 0.8), (0.42, 1.44)]))
    for i in range(9):
        for j in range(6):
            if r.rng.random() < 0.9:
                r.fill("#8f3f2f" if r.rng.random() < 0.72 else "#d99e2b", r.box(0.6 + 0.21 * i, 0.16 + 0.17 * j, 0.74 + 0.21 * i, 0.27 + 0.17 * j))
    r.letters("OURS", 1.5, 1.24, 0.12, "#523620", thick=0.2, thin=0.12, gap=0.3, serif=True)
    k["map"] = r
    r = b.piece(4.4, 1.92, 30, name="pipe rack")
    r.fill("#1f2327")
    for j, y in enumerate((0.1, 0.72, 1.34)):
        for i in range(5):
            c = ("#b5703a", "#8e97a0", "#c9c2b0")[j]
            q = y + 0.09 * i
            r.fill(c, r.box(0.05 + r.rng.uniform(0, 0.3), q, 4.35 - r.rng.uniform(0, 0.4), q + 0.075))
            r.light(r.box(0.1, q + 0.05, 4.2, q + 0.065), "#ffffff", 0.35)
        r.fill("#4a5258", r.box(0, y - 0.08, 4.4, y))
    for x in (0.0, 1.43, 2.87, 4.3):
        r.fill("#59626a", r.box(x, 0, x + 0.1, 1.92))
    k["pipes"] = r
    r = b.piece(2.8, 1.3, 34, name="tool board")
    r.fill("#b98f62")
    for i, x in enumerate(np.arange(0.2, 2.7, 0.3)):
        y = 0.35 + 0.25 * (i % 2)
        r.fill("#6b4a30", r.box(x, y, x + 0.05, y + 0.38))
        r.fill("#59626a", (r.box(x - 0.08, y + 0.34, x + 0.13, y + 0.44), r.oval(x + 0.025, y + 0.42, 0.09, 0.09), r.box(x - 0.02, y + 0.3, x + 0.07, y + 0.62))[i % 3])
    k["tools"] = r
    r = b.piece(3.1, 3.0, 24, name="sectional door")
    for i in range(5):
        r.fill("#d8d1c0", r.box(0, 0.6 * i, 3.1, 0.6 * i + 0.58))
        for j in range(4):
            r.raised(0.06 + 0.76 * j, 0.6 * i + 0.08, 0.74 + 0.76 * j, 0.6 * i + 0.50, 0.03, sunk=True)
        r.shade(r.box(0, 0.6 * i + 0.56, 3.1, 0.6 * i + 0.6), op.NIGHT, 0.7)
    k["section"] = r
    r = b.piece(2.2, 0.88, 34, name="timber stack")
    r.fill("#2a1d14")
    for j in range(6):
        for i in range(2):
            r.fill(op.mix("#b08a5a", "#7c5433", float(r.rng.random())), r.box(0.02 + r.rng.uniform(0, 0.06), 0.145 * j + 0.01, 2.18 - r.rng.uniform(0, 0.12), 0.145 * j + 0.13))
    k["stack"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#7c5433", "front door", True), ("yard", "#355943", "yard door", False)):
        r = b.piece(1.0, 2.35, 38, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F2], "wood", "stone_", "dark"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1923), [(XM + 0.1, X1 - 0.1, 0.0, C2 + 0.03, Z0 + 0.1, Z1 - 0.1), (XW + 0.1, XM + 0.15, 0.0, WC + 0.03, WZ0 + 0.1, WZ1 - 0.1)], px=38)
    k = paint(b)
    m = b.m
    fz, bz, ex, mx = Z1 - T / 2, Z0 + T / 2, X1 - T / 2, XM + T / 2

    # --- the ground ---
    b.pad(XM, X1, Z0, Z1, "terrazzo")
    b.pad(XW, XM, WZ0, WZ1, "concrete")
    b.skirt(XM, X1, Z0, Z1, "base", sides="nsew", out=0.03)
    b.skirt(XW, XM, WZ0, WZ1, "base", sides="nsw", out=0.03)
    b.pad(1.38, 5.42, Z1, 6.96, "concrete", edge="base")
    b.pad(-10.2, -5.8, WZ0 - 0.96, WZ0, "concrete", edge="concrete")
    b.pad(2.6, 5.0, Z0 - 0.98, Z0, "concrete", edge="concrete")

    # --- the office's walls ---
    main, back = (3.4, 1.7, 0.0, 2.42), (3.8, 1.3, 0.0, 2.26)
    low = [(-1.45, 3.3, 0.78, 2.58, k["rent"], None), (7.65, 3.1, 0.78, 2.58, k["repairs"], None)]
    up = [(x, 1.55, 4.70, 6.48) for x in (-2.15, 1.55, 5.25, 8.65)]
    old.wall(b, "x", fz, XM, X1, PAR, "brick", [main] + low + up, line="lined", out=1, glazed=up, t=T)
    for g in low:
        for i in range(2):
            b.show("n", g[0] - g[1] / 2 + g[1] / 2 * i, g[0] + g[1] / 2 * i, g[2] - 0.04, g[3] + 0.04, Z1 - T - 0.03, k["in"])
    g = [(z, 1.5, 0.92, 2.45) for z in (-3.2, 2.2)] + [(z, 1.5, 4.70, 6.45) for z in (-3.2, 2.2)]
    old.wall(b, "z", ex, Z0, Z1, PAR, "brick", g, line="lined", out=1, glazed=g, t=T)
    g = [(-1.4, 1.6, 0.95, 2.45), (7.8, 1.6, 0.95, 2.45)] + [(x, 1.55, 4.70, 6.45) for x in (-1.4, 3.8, 7.8)]
    old.wall(b, "x", bz, XM, X1, PAR, "brick", [back] + g, line="lined", out=-1, glazed=g, t=T)
    through = (-2.4, 1.45, 0.0, 2.28)
    old.wall(b, "z", mx, Z0, WZ1, WC, "block", [through], line="lined", out=-1, t=T, base=0.04)
    old.wall(b, "z", mx, WZ1, Z1, WC, "brick", [], line="lined", out=-1, t=T)
    g = [(z, 1.5, 4.70, 6.45) for z in (-3.6, 1.2)]
    old.wall(b, "z", mx, Z0, Z1, PAR, "brick", g, bottom=WC, line="lined", out=-1, glazed=g, t=T)
    b.floor(XM + T, X1 - T, Z0 + T, Z1 - T, PAR - 0.18, "roof", thick=PAR - 0.18 - C2, under="plaster")
    for way, a, c, at in (("s", XM, X1, Z1), ("n", XM, X1, Z0), ("e", Z0, Z1, X1), ("w", Z0, Z1, XM)):     # the coping, seen from the street
        b.rect(way, a, c, PAR - 0.22, PAR + 0.02, at + (0.04 if way in "se" else -0.04), "stone_")
    for x0, x1, z0, z1 in ((XM - 0.04, X1 + 0.04, Z1 - T, Z1 + 0.04), (XM - 0.04, X1 + 0.04, Z0 - 0.04, Z0 + T), (XM - 0.04, XM + T, Z0 + T, Z1 - T), (X1 - T, X1 + 0.04, Z0 + T, Z1 - T)):
        b.rect("u", x0, x1, z0, z1, PAR + 0.02, "stone_")
    b.block((8.05, 8.22, Z1 - 0.13), (5.7, 0.64, T), "brick", solid=True, sides="nsew")
    b.block((8.05, 8.6, Z1 - 0.13), (5.84, 0.13, 0.42), "stone_", sides="nsewud")
    b.show("s", 6.25, 9.85, 7.86, 8.46, Z1 + 0.09, k["crest"])
    b.rect("s", XM, X1, 3.52, 3.94, Z1 + 0.05, "band")
    b.block((-0.6, 3.74, Z1 + 0.09), (6.4, 0.6, 0.1), "gold", pics={"s": k["name"]}, sides="nsewud")
    b.block((1.2, PAR + 0.2, -2.4), (1.85, 0.8, 1.45), "steel", solid=True)

    # --- the porch, the slot for the rent at night ---
    for x in (1.68, 5.12):
        b.post(x, 6.72, 0.04, 2.92, 0.34, "stone_")
    b.block((3.4, 3.07, 6.24), (4.16, 0.30, 1.5), "stone_", solid=True, sides="ewud")
    b.rect("s", 1.32, 1.6, 2.92, 3.22, 6.99, "stone_")
    b.rect("s", 5.2, 5.48, 2.92, 3.22, 6.99, "stone_")
    b.show("s", 1.6, 5.2, 2.92, 3.22, 6.99, k["porch"])
    old.door(b, "x", fz, 1, main, m, leaves=2, t=T)
    b.show("s", 1.86, 2.28, 1.05, 1.61, Z1 + 0.04, k["slot"])

    # --- the yard's door, the timber, the bins ---
    old.door(b, "x", bz, -1, back, m, leaf="yard", t=T)
    b.slope([(4.66, 2.44, Z0 - 0.8), (2.94, 2.44, Z0 - 0.8), (2.94, 2.66, Z0), (4.66, 2.66, Z0)], "steel", under="steel", edge="steel", thick=0.06, edges=(0, 1, 3))
    b.block((-0.8, 0.44, Z0 - 0.46), (2.2, 0.88, 0.56), "wood", solid=True, pics={"n": k["stack"]}, sides="newu")
    for x in (5.55, 6.22):
        b.turned(x, Z0 - 0.5, [(0.0, 0.23), (0.8, 0.26), (0.92, 0.10)], ("steel", "iron"), n=8, solid=0.36)

    # --- the workshop ---
    g = [(-8.0, 2.2, 1.05, 2.38)]
    old.wall(b, "x", WZ1 - T / 2, XW, XM, WP, "block", g, line="block", out=1, glazed=g, t=T)
    g = [(z, 1.8, 1.15, 2.45) for z in (-4.3, 0.3)]
    old.wall(b, "z", XW + T / 2, WZ0, WZ1, WP, "block", g, line="block", out=-1, glazed=g, t=T)
    bay = (-8.0, 3.2, 0.0, 3.1)
    b.wall("x", WZ0 + T / 2, XW, XM, 0.0, WP, -1, "block", "block", gaps=[bay], t=T)
    b.wall("z", XM - T / 2, WZ0, Z0, 0.0, WP, 1, "block", "block", t=T)
    b.rect("s", XM - T, XM, 0.04, WC, Z0, "block")
    b.floor(XW + T, XM, WZ0 + T, WZ1 - T, WP - 0.14, "roof", thick=WP - 0.14 - WC, under="plaster")
    for way, a, c, at in (("s", XW, XM, WZ1), ("n", XW, XM, WZ0), ("w", WZ0, WZ1, XW), ("e", WZ0, Z0, XM)):
        b.rect(way, a, c, WP - 0.2, WP + 0.02, at + (0.04 if way in "se" else -0.04), "stone_")
    for x0, x1, z0, z1 in ((XW - 0.04, XM, WZ1 - T, WZ1 + 0.04), (XW - 0.04, XM + 0.04, WZ0 - 0.04, WZ0 + T), (XW - 0.04, XW + T, WZ0 + T, WZ1 - T)):
        b.rect("u", x0, x1, z0, z1, WP + 0.02, "stone_")
    b.casing("x", WZ0 + T / 2, bay, -1, "green", t=T)
    b.show("d", -9.55, -6.45, WZ0 + T + 0.1, WZ0 + T + 3.1, 3.3, k["section"])
    b.rect("u", -9.55, -6.45, WZ0 + T + 0.1, WZ0 + T + 3.1, 3.36, "steel")
    b.rect("s", -9.55, -6.45, 3.3, 3.36, WZ0 + T + 3.1, "steel")
    b.slope([(-6.1, 3.2, WZ0 - 1.05), (-9.9, 3.2, WZ0 - 1.05), (-9.9, 3.5, WZ0), (-6.1, 3.5, WZ0)], "steel", under="steel", edge="green", thick=0.08, edges=(0, 1, 3))
    b.show("n", -9.8, -6.2, 3.56, 4.0, WZ0 - 0.05, k["vans"])
    b.block((-10.72, 1.0, -1.2), (0.76, 1.92, 4.4), "iron", solid=True, pics={"e": k["pipes"]}, sides="nseu")
    b.block((-8.0, 0.5, 2.25), (2.8, 0.92, 0.74), "wood", solid=True, pics={"n": k["counter"].uv(0, 0, 2.4, 0.98)}, sides="newu")
    b.block((-7.0, 1.06, 2.3), (0.3, 0.2, 0.24), "iron")
    b.show("w", -0.6, 2.2, 1.0, 2.3, XM - 0.04, k["tools"])

    # --- the ground floor: the counter, the bench, the cabinets ---
    b.floor(XM + T, X1 - T + 0.02, Z0 + T, Z1 - T, F2, "oak", holes=[(SX, X1 - T + 0.02, SZ0, SZ1)], thick=F2 - C1, under="plaster", edge="dark")
    b.block((-1.0, 0.54, -0.6), (4.8, 1.0, 0.76), "wood", solid=True, pics={"s": k["counter"].uv(0, 0, 4.8, 1.0), "n": k["counter"].uv(0, 0, 4.8, 1.0)}, sides="nsew")
    b.block((-1.0, 1.07, -0.6), (4.92, 0.06, 0.88), "dark", sides="nseu")
    b.block((-1.0, 1.46, -0.6), (4.8, 0.72, 0.08), "copper", solid=True, pics={"s": k["counter"].uv(0, 1.06, 4.8, 1.78), "n": k["counter"].uv(0, 1.06, 4.8, 1.78)}, sides="nsewu")
    b.block((6.9, 0.27, 4.42), (2.4, 0.46, 0.46), "wood", solid=True, sides="newu")
    b.block((6.9, 0.77, 4.68), (2.4, 0.54, 0.08), "dark", solid=True, sides="newu")
    b.block((-1.6, 0.72, -4.85), (3.26, 1.36, 0.68), "green", solid=True, pics={"s": k["cabinets"]}, sides="nsewu")
    b.show("e", 0.6, 3.2, 1.3, 2.8, XM + T + 0.04, k["map"])

    # --- the stair, all the way to the landing, and the ledger room ---
    old.stair(b, "z", 2.66, SZ0, 8.86, 10.46, 0.04, F2, "oak")
    old.rail(b, (SX + 0.05, 0.04, 2.55), (SX + 0.05, F2, SZ0 + 0.05), "dark")
    old.rail(b, (SX - 0.06, F2, SZ0 + 0.05), (SX - 0.06, F2, SZ1 + 0.05), "dark")
    old.rail(b, (SX - 0.06, F2, SZ1 + 0.05), (X1 - T, F2, SZ1 + 0.05), "dark")
    for x in (-1.2, 3.4):
        b.block((x, F2 + 0.38, 1.8), (1.6, 0.76, 0.84), "wood", solid=True, pics={"s": k["desk"], "n": k["desk"], "u": k["top"]}, sides="nsewu")
    for x in (-0.6,):
        b.block((x, F2 + 0.68, Z0 + T + 0.34), (2.6, 1.36, 0.66), "green", solid=True, pics={"s": k["cabinets"]}, sides="sewu")
    b.show("e", -1.9, 0.0, F2 + 1.3, F2 + 2.4, XM + T + 0.04, k["map"])
    for x, y, z, w in ((2.4, C1, 2.0, 2.1), (2.4, C1, -3.2, 2.1), (-1.0, C2, 0.0, 2.1), (5.0, C2, 0.0, 2.1), (-8.0, WC, -1.6, 2.1)):
        b.block((x, y - 0.05, z), (w, 0.1, 0.26), "lamp", sides="nsewd")

    notes = ("Beepis's housing office, 1923: 22.4 x 14 m, two floors and a stepped corner of 8.7 m, a workshop of 4.4 m. A step-free double "
             "door 1.7 x 2.4 m under a porch, a yard door, a bay for a van 3.2 x 3.1 m. A rent counter, a stair whose last step meets "
             "the landing at 3.9 m, a ledger room, a workshop. One image, 1024 across, painted by the script; the brick is the role "
             "`wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(XM, X1, 0, PAR, Z0, Z1, "nsewu", proud=0.3)
        f.box(5.2, X1, PAR, 8.66, Z1 - 0.3, Z1, "nsewu", proud=0.25, deep=0.3)
        f.box(XW, XM, 0, WP, WZ0, WZ1, "nswu", proud=0.3)
        f.box(1.32, 5.48, 2.92, 3.22, Z1, 6.99, "sewud", proud=0.2, deep=0.3)
        for x in (1.68, 5.12):
            f.box(x - 0.17, x + 0.17, 0, 2.92, 6.55, 6.89, "sew", proud=0.2, deep=0.2)
        f.poly([(-6.1, 3.2, WZ0 - 1.05), (-9.9, 3.2, WZ0 - 1.05), (-9.9, 3.5, WZ0), (-6.1, 3.5, WZ0)], (0, 1, 0), proud=0.4, deep=0.05)
        f.poly([(-6.1, 3.2, WZ0 - 1.05), (-9.9, 3.2, WZ0 - 1.05), (-9.9, 3.5, WZ0), (-6.1, 3.5, WZ0)], (0, -1, 0), proud=0.4, deep=0.12)
        f.box(-3.8, 2.6, 3.44, 4.04, Z1, Z1 + 0.14, "sud", proud=0.15)
    b.finish(notes, tints={"wall": "#8f4334"}, shots=(("front", 35, 13, 0.92), ("back", 215, 16, 0.92)), middle=(-0.3, 4.0, -0.5), far=far,
             eyes=((1.0, 1.7, 15.5, 0), (3.4, 1.7, 9.5, 0), (3.2, 1.7, 4.4, 315), (4.5, 1.7, -5.4, 130), (7.8, 5.6, -4.6, 160), (7.0, 5.6, 4.4, 300), (-5.6, 1.7, -5.6, 250), (-5.0, 1.7, -15.0, 185)))


if __name__ == "__main__":
    build()
