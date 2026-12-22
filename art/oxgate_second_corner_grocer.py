"""Oxgate north side, the second corner: the grocer's, painted (`oxgate_second_corner_grocer`).

    python3 art/build.py oxgate_second_corner_grocer

Where Station Street meets Corner Street, the tallest of the four corner buildings: three storeys of buff brick,
20 x 16 m. The grocer has the ground floor and his door on the corner, cut off at 45 degrees; two flats a floor
over it, reached by their own street door at the east end of the front and a stair a player can climb. Behind: a
yard door for the van, the bins, an iron fire escape. Nothing is mirrored: the bay is on the side street only, the
corner parapet stands up on one side, no two floors space their windows alike.

The outline, the bay, the awning, the stairs and what a body bumps into are shapes. Brick, windows, the shopfront
and the goods behind its glass are paint, in one image made here.

Game axes (x east, y up, z south), front to the south, zero at the middle of the ground floor.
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

NAME = "oxgate_second_corner_grocer"
X0, X1, Z0, Z1 = -10.0, 10.0, -8.0, 8.0
T, CH = 0.3, 3.0                                 # the walls, the corner cut off
F1, F2, ROOF, PAR = 4.2, 7.4, 10.6, 11.3
SX0, SX1, SZ, RUN = 8.4, 9.65, 6.4, 1.45         # the stair, against the east wall, climbing north
IN = [(X0 + T, Z0 + T), (X1 - T, Z0 + T), (X1 - T, Z1 - T), (-6.876, Z1 - T), (X0 + T, 4.876)]      # the room's outline

PLAIN = {
    "stone": "#cdc5b2", "green": "#2e4b3c", "iron": "#2a2d30", "plaster": "#e3dccb", "wood": "#7a5536", "door": "#5a3a26", "steel": "#b9bcb6", "frame": "#2e4b3c", "lamp": "#f6e7b0",
    "reveal": "#b5a27c", "sheet": "#cfd6d4", "crate": "#a8804e", "lead": "#6d7276",
}


def goods(r, x0, y0, x1, y1):
    cv.shelves(r, x0 + 0.1, y0 + 0.75, x1 - 0.1, y1 - 0.25, 2, lambda q, a, c, y, h, i: cv.tin_row(q, a, c, y, int((c - a) / 0.16), h * 0.85), back="#5f4630")
    for x in np.arange(x0 + 0.8, x1, 1.6):
        cv.lamp_in(r, x, y1 - 0.42, y1)
    cv.fruit_row(r, x0 + 0.05, x1 - 0.05, y0, 0.52, int(x0))


def tins(r):
    cv.shelves(r, 0, 0, r.mw, r.mh, 3, lambda q, a, c, y, h, i: cv.tin_row(q, a, c, y, int((c - a) / 0.15), h * 0.85), back="#6d675a", wood="#c9c4b8")


def paint(b):
    k = {}

    def lined(r):                                                               # distemper over a green dado
        cv.lined(r, "#6f8a78", "#e3dccb", 1.1, matchboard=True, rail="#3a4d40", top=None, skirting="#33291f")
    cv.strips(b, 34, {
        "brick": (4.0, 30, lambda r: (op.brick(r, "wall"), cv.runs(r, 26, r.mh, (0.5, 2.6), "#8c857c", 0.35)), "wall", "zero"),
        "base": (1.6, 30, lambda r: (op.brick(r, "#7d5f3c"), r.shade(op.ramp(r.Y, 0.0, 1.6), op.SOOT, 0.25)), "painted", "zero"),
        "lined": (3.0, 28, lined),
        "shop_floor": (1.6, 30, lambda r: (cv.tiles(r, "#b9ae92", "#7d8a74", 0.4), r.shade(r.noise(1.4, 0.8) ** 2, op.STAIN, 0.4))),
        "boards": (1.4, 28, lambda r: cv.boards(r, "#86623f", 0.15)),
        "roof": (2.0, 26, cv.felt), "canvas": (1.8, 30, cv.striped),
        "paving": (1.5, 28, lambda r: cv.ground(r, "#98948b", joint=1.5))})

    g, st = "#2e4b3c", "#cdc5b2"
    b.windows = {}
    plant = lambda r, x0, y0, x1, y1: [r.fill(c, r.oval(x0 + 0.3 + d, y0 + 0.16 + 0.05 * (d > 0), 0.09, 0.12)) for d, c in ((0, "#5f8a3a"), (0.12, "#4a7030"), (0.24, "#7f9f45"))]
    for (w, h), c, q in (((1.1, 1.7), 2, dict(blinds=(0.35, 0.35))), ((1.0, 1.6), 1, dict(blinds=(0.5,), seed=1.0)), ((1.6, 1.7), 3, dict(blinds=(0.0, 0.2, 0.0), seed=2.0, extra=plant)),
                         ((0.9, 1.25), 1, dict(blinds=(0.0,), seed=3.0, glow=0.35))):
        b.windows[(w, h)] = (outer_window(b, w, h, c, 2, g, st, px=36, **q), inner_window(b, w, h, c, 2, frame="#7a5536", wall="#e3dccb", px=24, seed=q.get("seed", 0.0)))
    k["side_big"] = cv.shop_window(b, 2.6, 2.1, goods, g, 2, px=40, trim=st, name="side window", seed=1.0)
    k["side_small"] = cv.shop_window(b, 1.6, 2.1, goods, g, 1, px=40, trim=st, name="small side window", seed=2.0)
    k["shop_in"] = inner_window(b, 5.8, 2.2, 3, 1, frame="#2e4b3c", wall="#e3dccb", px=24, meet=None, seed=1.0, land="#8d8878", name="shop window inside")

    r = b.piece(12.0, F1, 40, name="shopfront")                                    # from pavement to string course, in one piece
    r.fill(g)
    r.mottle(0.6, 0.4, 0.08)
    cuts = [0.0, 2.95, 5.55, 8.85, 11.65, 12.0]
    xs = [0.0, 0.2, 3.1, 5.7, 9.0, 11.8]
    for i in range(1, 5):
        a, c = xs[i] + 0.1, xs[i + 1] - 0.1
        r.raised(a + 0.1, 0.18, c - 0.1, 0.76, 0.04, sunk=True)
        cv.show_window(r, a, 0.9, c, 3.1, goods, g, 2 if c - a > 2.6 else 1, transom=0.36, seed=0.7 * i)
    for x in xs[1:]:
        r.raised(x - 0.09, 0.0, x + 0.09, 3.12, 0.03)
    r.fill("#c7a65a", r.box(0, 3.14, 12, 3.17) + r.box(0, 4.07, 12, 4.10))
    cv.signboard(r.cut(1.4, 3.26, 10.6, 3.98, name="grocer's board"), "THE CORNER GROCER", "#efe8d6", g, edge="#c7a65a", second="TEA   COFFEE   FRUIT   NEWS OF THE STREET")
    r.shade(r.box(0, 2.6, 12, 3.2), op.NIGHT, 0.25)
    op.weather(r, 0.0, 0.4, 0)
    k["front"] = r
    r = b.piece(4.4, 0.6, 40, name="side board")
    cv.signboard(r, "OPEN TILL THE LAST BUS", "#efe8d6", g, edge=g)
    k["side"] = r
    r = b.piece(6.0, 3.2, 30, name="old painted sign")                              # soap, sold by nobody for fifty years
    op.brick(r, "#8d6c47")
    r.fill("#33475a", r.box(0.1, 0.1, 5.9, 3.1), 0.55)
    r.letters("BLUE TERN", 3.0, 1.85, 0.72, "#e6dcc0", thick=0.24, thin=0.14, gap=0.28)
    r.letters("SOAP", 3.0, 0.85, 0.72, "#e0b45a", thick=0.26, thin=0.15, gap=0.4)
    r.letters("GETS THE WORKS OFF", 3.0, 0.38, 0.24, "#e6dcc0", thick=0.2, thin=0.14, gap=0.3, serif=False)
    r.fill("#8d6c47", op.ramp(r.noise(0.9, 0.5, 3), 0.50, 0.66), 0.85)
    r.shade((r.Y / 0.075) % 1.0 < 0.14, op.STAIN, 0.4)
    k["ghost"] = r
    r = b.piece(3.0, 3.2, 38, name="bay, one floor")
    r.fill(st)
    r.fill(g, r.box(0, 0.5, 3.0, 2.95))
    for a, c, bl_ in ((0.08, 0.9, 0.4), (0.98, 2.02, 0.0), (2.1, 2.92, 0.55)):
        cv.lights(r, a, 0.62, c, 2.85, 1, 2, g, 0.05, (bl_,), a, 0.2)
    r.raised(0, 0.02, 3.0, 0.5, 0.05)
    r.fill("#5d6468", r.box(0, 2.95, 3.0, 3.2))
    r.shade(r.box(0, 0.42, 3.0, 0.5), op.SOOT, 0.4)
    k["bay"] = r
    r = b.piece(2.6, 2.3, 24, name="bay from inside")
    cv.daylight(r, 0, 0, 2.6, 2.3, 3, 2, "#7a5536", 0.06, seed=4.0)
    k["bay_in"] = r
    r = b.piece(1.5, 0.62, 48, name="date stone")
    cv.signboard(r, "1904", "#cdc5b2", "#6b6252", edge="#a89f8a")
    k["date"] = r
    b.doors = {}
    for key, c, n in (("door", g, "grocer's door"), ("flat", "#5a3a26", "flats' door")):
        r = b.piece(1.0, 2.35, 38, name=n)
        cv.panel_door(r, c, glass=key == "door")
        b.doors[key] = r
    r = b.piece(1.1, 0.5, 44, name="fanlight")
    r.fill("#5a3a26")
    cv.lights(r, 0.04, 0.03, 1.06, 0.47, 1, 1, "#5a3a26", 0.03, (), 0.2, 0.6)
    r.letters("42", 0.55, 0.12, 0.24, "#e8bf5e", thick=0.2, thin=0.12, gap=0.3, serif=False)
    k["fan"] = r
    r = b.piece(3.5, 1.8, 32, name="shelves of tins")
    tins(r)
    k["tins"] = r
    r = b.piece(4.5, 2.2, 32, name="dairy cooler")
    r.fill("#cfd6d4")
    r.fill("#33475a", r.box(0, 1.98, 4.5, 2.2))
    r.fill("#dfe8e6", r.box(0.08, 0.42, 4.42, 1.94))
    for i, cs in enumerate((("#f1efe6", "#dfe6ee", "#f1efe6"), ("#e8d06a", "#f1efe6", "#c85a48"), ("#f1efe6", "#a8c4d8", "#efe2b8"))):
        cv.tin_row(r, 0.12, 4.38, 0.46 + 0.49 * i, 26, 0.38, cs, 0.08)
        r.fill("#9aa4a4", r.box(0.08, 0.42 + 0.49 * i, 4.42, 0.46 + 0.49 * i))
    for x in (1.5, 3.0):
        r.fill("#8d9698", r.box(x - 0.03, 0.40, x + 0.03, 1.96))
    r.light(r.box(0.08, 1.7, 4.42, 1.94), "#ffffff", 0.5)
    r.shade(r.box(0, 0, 4.5, 0.3), op.NIGHT, 0.4)
    k["cooler"] = r
    r = b.piece(3.4, 1.0, 32, name="counter front")
    r.fill("#7a5536")
    for i in range(4):
        r.raised(0.06 + 0.84 * i, 0.12, 0.82 + 0.84 * i, 0.9, 0.035, sunk=True)
    k["counter"] = r
    r = b.piece(5.0, 0.7, 30, name="fruit in boxes")
    for i in range(8):
        a = 0.625 * i
        r.fill("#8a6a3e", r.box(a, 0, a + 0.6, 0.7))
        c = ("#b5402c", "#d98a2e", "#7f9f45", "#d8b93a", "#5f8a3a", "#c9703a", "#b5402c", "#6b3a5a")[i]
        r.fill(op.mix(c, "#000000", 0.5), r.box(a + 0.03, 0.03, a + 0.57, 0.67))
        for u in np.arange(a + 0.09, a + 0.56, 0.1):
            for v in np.arange(0.09, 0.65, 0.1):
                r.fill(op.mix(c, "#ffffff", r.rng.uniform(0, 0.25)), r.oval(u, v, 0.05, 0.05))
    k["fruit"] = r
    r = b.piece(5.0, 0.6, 26, name="box fronts")
    cv.crate(r, "#a8804e", 3)
    k["boxes"] = r
    r = b.piece(2.0, 1.4, 26, name="bed")
    r.fill("#8fa0a8")
    for y in np.arange(0.1, 1.4, 0.28):
        r.fill("#c9b48c", r.box(0, y, 1.5, y + 0.05))
    r.fill("#efe8d6", r.box(1.5, 0.1, 1.95, 1.3))
    k["bed"] = r
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#7a5536", "#6b4a30", "#3a2f26", px=30)
    b.tables = cv.tables(b, "#8a6440", "#3a2f26", px=22)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F1, F2], "green", "stone", "wood"
    return k


def storey(b, y, hole, name, under):
    """An upper floor over the whole plan less the stair hole, its corner cut off."""
    hx0, hx1, hz0, hz1 = hole
    x0, x1, z0, z1 = X0 + T, X1 - T, Z0 + T, Z1 - T
    for pts in ([(x0, z0), (hx0, z0), (hx0, z1), (-6.876, z1), (x0, 4.876)], [(hx0, z0), (x1, z0), (x1, hz0), (hx0, hz0)], [(hx0, hz1), (x1, hz1), (x1, z1), (hx0, z1)]):
        b.poly([(x, y, z) for x, z in pts], name, look=(0, 1, 0))
        b.poly([(x, y - 0.24, z) for x, z in pts], under, look=(0, -1, 0))
        b.slab(pts, y - 0.24, y, b.first, solid=True, seen=False)
    b.rect("e", hz0, hz1, y - 0.24, y, hx0, "wood")
    b.rect("s", hx0, x1, y - 0.24, y, hz0, "wood")
    b.rect("n", hx0, x1, y - 0.24, y, hz1, "wood")


def ladder(b, x, z, y0, y1):
    for s in (-0.22, 0.22):
        b.block((x + s, (y0 + y1) / 2, z), (0.05, y1 - y0, 0.05), "iron", sides="nsew")
    n = int((y1 - y0) / 0.42)
    for i in range(n):
        y = y0 + 0.2 + 0.42 * i
        b.rect("n", x - 0.2, x + 0.2, y, y + 0.04, z, "iron")
        b.rect("s", x - 0.2, x + 0.2, y, y + 0.04, z + 0.001, "iron")


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1904), [cv.prism([(x * 1.02, z * 1.02) for x, z in IN], 0.0, ROOF - 0.34)], px=38)
    k = paint(b)
    m = b.m
    plan = [(X0, Z0), (X1, Z0), (X1, Z1), (X0 + CH, Z1), (X0, Z1 - CH)]
    fz, bz, ex, wx = Z1 - T / 2, Z0 + T / 2, X1 - T / 2, X0 + T / 2
    corner = cv.Cut(b, (X0, Z1 - CH), (X0 + CH, Z1), T)
    L = corner.l

    # --- the ground ---
    b.slab(plan, 0.0, 0.04, m["shop_floor"], solid=True)
    b.hit((0.0, 0.02, 0.0), (X1 - X0 + 1.0, 0.04, Z1 - Z0 + 1.0))
    b.poly([(X0 - 0.6, 0.035, Z1 - CH - 0.6), (X0, 0.035, Z1 - CH), (X0 + CH, 0.035, Z1), (X0 + CH + 0.6, 0.035, Z1 + 0.6), (X0 - 0.6, 0.035, Z1 + 0.6)], "paving", look=(0, 1, 0))
    b.pad(-7.5, 4.5, Z0 - 4.4, Z0, "paving", edge="paving")
    b.skirt(X0, X1, Z0, Z1, "base", sides="ne", out=0.03)
    b.rect("w", Z0, Z1 - CH, -1.6, 0.0, X0 - 0.03, "base")

    # --- the front: the shopfront, brick, the flats' door ---
    b.levels = [0.04]
    old.wall(b, "x", fz, X0 + CH, -6.4, F1, "brick", line="lined", out=1)
    b.show("s", -6.4, 5.6, 0.0, F1, Z1, k["front"])
    b.wall("x", fz, -6.4, 5.6, 0.0, F1, 1, None, "lined", t=T, line_base=0.04)
    for a in (-6.3, -0.3):
        p = k["shop_in"]
        b.show("n", a, a + 5.9, 0.8, 3.18, Z1 - T - 0.03, p)
    flat = (7.45, 1.3, 0.0, 2.45)
    old.wall(b, "x", fz, 5.6, X1, F1, "brick", [flat], line="lined", out=1)
    old.door(b, "x", fz, 1, flat, m, leaf="flat")
    b.show("s", 6.8, 8.1, 2.62, 3.2, Z1 + 0.03, k["fan"])
    za, zc, yc = Z1 + 0.05, Z1 + 1.7, 2.62                                         # the awning
    top = [(-7.0, 3.24, za), (5.9, 3.24, za), (5.9, yc, zc), (-7.0, yc, zc)]
    b.poly(top, "canvas", look=(0, 1, 0.4))
    b.poly([(x, y - 0.03, z) for x, y, z in top], "canvas", look=(0, -1, -0.4))
    b.rect("s", -7.0, 5.9, yc - 0.32, yc, zc + 0.01, "canvas")
    b.rect("n", -7.0, 5.9, yc - 0.32, yc, zc - 0.01, "canvas")
    for x in (-6.95, 5.85):
        b.beam((x, 2.2, za), (x, yc - 0.03, zc - 0.05), 0.05, 0.05, m["iron"])

    # --- the corner, cut off, the grocer's door in it ---
    d0, d1, dh = 1.35, 2.89, 2.42
    for s0, s1, y0, y1 in ((0, d0, 0, F1), (d1, L, 0, F1), (d0, d1, dh, F1)):
        corner.face(s0, s1, y0, y1, "brick", base=0.0)
        corner.face(s0, s1, max(y0, 0.04), y1, "lined", -T, back=True, base=0.04)
        corner.hit(s0, s1, y0, y1)
    corner.doorway(d0, d1, dh, "green")
    leaf = [corner.at(d1 - 0.05, y, -T - q) for y, q in ((0.05, 0.0), (0.05, 0.95), (2.4, 0.95), (2.4, 0.0))]
    b.picture(leaf, b.doors["door"])
    b.picture([corner.at(d1 - 0.01, y, -T - q) for y, q in ((0.05, 0.95), (0.05, 0.0), (2.4, 0.0), (2.4, 0.95))], b.doors["door"], flip=True)
    corner.face(0, L, F1, PAR, "brick", base=0.0)
    corner.hit(0, L, F1, PAR)
    for y, h in ((F1, 2.96), (F2, 2.9)):
        corner.face(-0.1, L + 0.1, y, y + h, "lined", -T, back=True, base=y)
        corner.window(L / 2, 1.1, y + 0.8, y + 2.4, b.windows[(1.1, 1.7)])
    corner.face(-0.1, L + 0.1, ROOF, PAR, "brick", -T, back=True, base=0.0)
    # its parapet stands up, with the date
    s0, s1, y1 = 0.35, L - 0.35, PAR + 1.25
    corner.face(s0, s1, PAR, y1, "brick", 0.03, base=0.0)
    corner.face(s0, s1, PAR, y1, "brick", -T, back=True, base=0.0)
    for s, q in ((s0, -1), (s1, 1)):
        b.poly([corner.at(s, PAR, 0.03), corner.at(s, PAR, -T), corner.at(s, y1, -T), corner.at(s, y1, 0.03)], "brick", look=(corner.u[0] * q, 0, corner.u[1] * q), base=0.0)
    ends = [corner.at(s, 0, d)[::2] for s, d in ((s0 - 0.12, 0.13), (s1 + 0.12, 0.13), (s1 + 0.12, -T - 0.1), (s0 - 0.12, -T - 0.1))]
    b.slab(ends, y1, y1 + 0.14, m["stone"])
    corner.show(L / 2 - 0.75, L / 2 + 0.75, PAR + 0.25, PAR + 0.87, k["date"], 0.06)
    b.poly([corner.at(s, PAR, d) for s, d in ((0, 0), (L, 0), (L, -T), (0, -T))], "stone", look=(0, 1, 0))

    # --- the side street: two shop windows, a bay over them ---
    glass = [(1.4, 2.6, 0.9, 3.0, k["side_big"], b.windows[(1.6, 1.7)][1]), (-2.4, 1.6, 0.9, 3.0, k["side_small"], b.windows[(1.6, 1.7)][1])]
    old.wall(b, "z", wx, Z0, Z1 - CH, F1, "brick", glass, line="lined", out=-1)
    b.show("w", -1.6, 2.8, 3.32, 3.9, X0 - 0.03, k["side"])
    b.levels = [F1, F2]
    top = ROOF - 0.3
    glass = [(2.6, 1.1, 5.0, 6.7), (-5.9, 1.0, 5.0, 6.6), (2.6, 1.1, 8.2, 9.9), (-5.9, 1.0, 8.2, 9.8)]
    old.wall(b, "z", wx, Z0, Z1 - CH, top, "brick", glass, bottom=F1, line="lined", out=-1, glazed=glass)
    for y in (F1, F2):
        b.show("w", -2.9, 0.1, y, y + 3.2, X0 - 0.8, k["bay"])
        b.show("n", X0 - 0.8, X0, y, y + 3.2, -2.9, k["bay"].uv(0, 0, 0.95, 3.2))
        b.show("s", X0 - 0.8, X0, y, y + 3.2, 0.1, k["bay"].uv(2.05, 0, 3.0, 3.2))
        b.show("e", -2.7, -0.1, y + 0.5, y + 2.8, X0 + T + 0.03, k["bay_in"])
    b.rect("d", X0 - 0.8, X0, -2.9, 0.1, F1, "stone")
    b.block((X0 - 0.42, ROOF + 0.06, -1.4), (0.94, 0.16, 3.2), "lead", sides="nswu")
    b.hit((X0 - 0.4, (F1 + ROOF) / 2, -1.4), (0.8, ROOF - F1, 3.0))

    # --- the east side, blind but for the stair's windows and an old painted sign ---
    b.levels = [0.04, F1, F2]
    glass = [(4.0, 0.8, 5.6, 6.8), (2.4, 0.8, 8.8, 10.0), (-5.2, 1.0, 5.0, 6.6)]
    old.wall(b, "z", ex, Z0, Z1, top, "brick", glass, line="lined", out=1, glazed=glass)
    b.show("e", -4.35, 1.65, 5.0, 8.2, X1 + 0.03, k["ghost"])

    # --- the back: the van's door, the flats' yard door, the fire escape ---
    van, yard, small = (-3.0, 2.6, 0.0, 2.8), (7.4, 1.2, 0.0, 2.3), (2.3, 1.2, 1.3, 2.7)
    glass = [small] + [(-7.6, 1.0, 5.0, 6.6), (-1.0, 1.0, 5.0, 6.6), (4.4, 1.0, 5.0, 6.6), (-7.6, 1.0, 8.2, 9.8), (0.2, 1.0, 8.2, 9.8), (4.4, 1.0, 8.2, 9.8)]
    old.wall(b, "x", bz, X0, X1, top, "brick", [van, yard] + glass, line="lined", out=-1, glazed=glass)
    b.casing("x", bz, van, -1, "iron")
    b.block((-3.0, 2.72, Z0 - 0.12), (2.9, 0.5, 0.3), "steel", sides="newud")        # its shutter, rolled up
    old.door(b, "x", bz, -1, yard, m, leaf="flat")
    b.block((7.4, 2.55, Z0 - 0.3), (1.6, 0.08, 0.6), "lead", sides="newud")
    for y in (F1, F2):
        b.block((-4.6, y + 0.03, Z0 - 0.7), (2.6, 0.06, 1.1), "iron", sides="nsewud")
        old.rail(b, (-5.85, y + 0.06, Z0 - 1.22), (-3.35, y + 0.06, Z0 - 1.22), "iron", solid=False)
        b.show("n", -5.2, -4.0, y + 0.06, y + 2.36, Z0 - 0.03, b.doors["flat"])
        b.show("s", -5.2, -4.0, y, y + 2.3, Z0 + T + 0.03, b.doors["flat"])
    ladder(b, -3.6, Z0 - 0.95, F1 + 0.1, F2 + 0.9)
    ladder(b, -5.65, Z0 - 0.95, 2.6, F1)

    # --- the front's upper floors ---
    glass = [(-5.6, 1.1, 5.0, 6.7), (-3.2, 1.1, 5.0, 6.7), (0.4, 1.6, 5.0, 6.7), (3.6, 1.1, 5.0, 6.7), (7.45, 0.9, 5.2, 6.5),
             (-5.6, 1.1, 8.2, 9.9), (-2.4, 1.1, 8.2, 9.9), (0.4, 1.6, 8.2, 9.9), (3.6, 1.1, 8.2, 9.9), (7.45, 0.9, 8.4, 9.7)]
    old.wall(b, "x", fz, X0 + CH, X1, top, "brick", glass, bottom=F1, line="lined", out=1, glazed=glass)

    # --- parapet, string course, roof ---
    for along, at, a, c, out in (("x", fz, X0 + CH, X1, 1), ("x", bz, X0, X1, -1), ("z", ex, Z0, Z1, 1), ("z", wx, Z0, Z1 - CH, -1)):
        b.wall(along, at, a, c, top, PAR, out, "brick", "brick", t=T, cap="stone")
    for y0, y1 in ((F1 - 0.08, F1 + 0.14), (PAR - 0.2, PAR)):
        for way, a, c, at in (("s", X0 + CH, X1, Z1 + 0.025), ("n", X0, X1, Z0 - 0.025), ("e", Z0, Z1, X1 + 0.025), ("w", Z0, Z1 - CH, X0 - 0.025)):
            b.rect(way, a, c, y0, y1, at, "stone")
        corner.face(0, L, y0, y1, "stone", 0.025)
    b.poly([(x, ROOF, z) for x, z in IN], "roof", look=(0, 1, 0))
    b.poly([(x, ROOF - 0.3, z) for x, z in IN], "plaster", look=(0, -1, 0))
    b.slab(IN, ROOF - 0.3, ROOF, b.first, solid=True, seen=False)
    b.block((6.0, ROOF + 0.6, -6.0), (1.4, 1.2, 1.4), "lead")
    b.block((-8.8, PAR + 0.6, -7.2), (1.0, 3.0, 0.8), "brick", sides="nsew")
    b.block((-8.8, PAR + 2.17, -7.2), (1.15, 0.14, 0.95), "stone", sides="nsewud")

    # --- in the shop ---
    b.wall("z", 6.3, Z0 + T, Z1 - T, 0.04, F1 - 0.24, 1, "lined", "lined", t=0.2, base=0.04, line_base=0.04)
    for x, z, l in ((-4.8, -1.6, 7.0), (-1.6, -1.6, 7.0), (1.8, -2.3, 5.6)):
        b.block((x, 0.94, z), (0.96, 1.8, l), "steel", solid=True, sides="nsu")
        for i in range(2):
            for w, d in (("e", 0.48), ("w", -0.48)):
                b.show(w, z - l / 2 + l / 2 * i, z + l / 2 * i, 0.04, 1.84, x + d, k["tins"].uv(0, 0, l / 2, 1.8))
    b.block((-7.4, 0.52, 1.8), (0.7, 0.96, 3.4), "wood", solid=True, pics={"e": k["counter"], "w": k["counter"]})
    b.block((-7.4, 1.12, 1.0), (0.4, 0.24, 0.5), "iron")
    for x in (-3.9, 1.1):                                                         # fruit in the window
        b.block((x, 0.45, Z1 - 0.9), (5.0, 0.82, 0.7), "crate", pics={"u": k["fruit"], "n": k["boxes"], "s": k["boxes"]})
    b.hit((-1.4, 0.55, Z1 - 0.9), (10.0, 1.1, 0.8))
    b.block((-1.0, 1.14, Z0 + 0.72), (9.0, 2.2, 0.86), "sheet", solid=True, sides="ewu")
    for a in (-5.5, -1.0):
        b.show("s", a, a + 4.5, 0.04, 2.24, Z0 + 1.15, k["cooler"])
    for x in (-5.0, -0.8, 3.4):
        b.block((x, F1 - 0.3, -0.5), (0.3, 0.08, 3.0), "lamp", sides="nsewd")

    # --- the flats and their stair ---
    t1, t2 = SZ - F1 * RUN, SZ - (F2 - F1) * RUN
    storey(b, F1, (SX0 - 0.05, X1 - T, t1, SZ), "boards", "plaster")
    storey(b, F2, (SX0 - 0.05, X1 - T, t2, SZ), "boards", "plaster")
    old.stair(b, "z", SZ, t1, SX0, SX1, 0.04, F1, "boards")
    old.stair(b, "z", SZ, t2, SX0, SX1, F1, F2, "boards")
    old.rail(b, (SX0 - 0.1, F1, 0.9), (SX0 - 0.1, F1, SZ - 0.4), "iron")
    old.rail(b, (SX0 - 0.1, F2, t2 + 0.3), (SX0 - 0.1, F2, SZ), "iron")
    old.rail(b, (SX0 - 0.1, F2, SZ), (SX1, F2, SZ), "iron")
    for i, y in enumerate((F1, F2)):
        old.wall(b, "x", -1.2, X0 + T, SX0 - 1.9, y + 2.96, "lined", [(-6.0, 1.0, y, y + 2.2), (4.4, 1.2, y, y + 2.2)], bottom=y, t=0.12, line="lined", base=y)
        b.block((-3.0, y + 2.85, 3.0), (0.4, 0.08, 0.4), "lamp", sides="nsewd")
        b.table_at(-1.6 + 1.5 * i, y, 4.4, 1.3, 0.8)
        b.desks.chair(-1.6 + 1.5 * i, y, 5.2, "n")
        b.block((-8.6 + 3.0 * i, y + 0.26, -6.8), (2.0, 0.5, 1.4), "wood", solid=True, pics={"u": k["bed"]})
    # --- the yard ---
    for x in (1.6, 2.7):
        b.block((x, 0.6, Z0 - 1.3), (0.9, 1.2, 0.8), "green", solid=True)
    for y, s, x in ((0.4, 1.1, -7.2), (1.05, 0.9, -7.0)):
        b.block((x, y, Z0 - 1.0), (s, 0.8 if y < 1 else 0.5, s), "crate", solid=y < 1, pics=dict.fromkeys("nsew", k["boxes"].uv(0, 0, 1.4, 0.6)))

    notes = ("Oxgate north side, the second corner: the grocer's, 1904. Three storeys of buff brick, 20 x 16 m, parapet 11.3 m, "
             "corner parapet 12.7 m. The shop has a step-free 1.5 m door in the cut-off corner, shelves, counter, fruit in the "
             "window, a dairy cooler and a van door behind; two flats a floor over it are reached by their own 1.3 m street door "
             "and a stair a player can climb. Bay on the side street, awning, fire escape. One image, 1024 across, painted by the "
             "script; the brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0 + CH, X1, 0, PAR, Z0, Z1, "s", proud=0.6)
        f.box(X0, X1, 0, PAR, Z0, Z1, "ne", proud=0.6)
        f.box(X0, X1, 0, PAR, Z0, Z1 - CH, "w", proud=0.5)
        f.poly(corner.quad(0, L, 0, PAR), (-1, 0, 1), proud=0.6)
        f.poly(corner.quad(s0, s1, PAR, PAR + 1.35), (-1, 0, 1), proud=0.6)
        f.poly(corner.quad(s0, s1, ROOF + 0.3, PAR + 1.35, -0.3, True), (1, 0, -1), proud=0.6)
        f.poly([(x, ROOF + 0.3, z) for x, z in plan], (0, 1, 0), proud=0.6)
        f.box(X0 - 0.8, X0, F1, ROOF, -2.9, 0.1, "nsw", proud=0.4)
        f.box(X0 - 0.8, X0, F1, ROOF, -2.9, 0.1, "u", proud=0.4)
        f.poly([(-7.0, 3.24, za), (5.9, 3.24, za), (5.9, 2.4, zc), (-7.0, 2.4, zc)], (0, 1, 0.4), proud=0.4)
        f.box(-9.3, -8.3, ROOF + 0.3, 13.5, -7.6, -6.8, "nsew")
    b.unflicker = True
    b.finish(notes, tints={"wall": "#b8975f"}, shots=(("front", 325, 13, 1.2), ("back", 145, 14, 1.2)), middle=(0.0, 5.2, 0.0), far=far,
             eyes=((-13.5, 1.7, 14.5, 42), (1.0, 1.7, 15.5, 350), (-7.6, 1.7, 4.8, 40), (-3.2, 1.7, 5.6, 0), (7.2, 1.7, 6.9, 15), (7.0, 5.9, 5.5, 270), (-6.0, 1.7, -15.0, 160), (-16.0, 1.7, 1.0, 75)))


if __name__ == "__main__":
    build()
