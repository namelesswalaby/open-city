"""Oxgate's second college: the college shops on Main (`oxgate_college_shops`).

55 x 25 m, one storey, three shops with nothing in common but their landlord. The bookshop, on
the west, was a car showroom in 1949: cream tile, a round glass corner, a fin that used to say
what make. The copy shop is the brick box the college put up in the gap in 1988. The pizza
place on the east came with its own idea of a roof, steep shingles all round, and has a big
flue, a hatch on the pavement and four tables outside behind a rail. Bins and the back doors
are on the lot behind.

Game axes (x east, y up, z south), front (Main) +Z, zero at the middle of the footprint on the
ground. The walls and furniture are `Painted`'s, in lib/oc_college.py: plain shapes, their detail in one painted image outside and one inside.

    python3 build.py oxgate_college_shops      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_college as cl
from oc_college import Painted
from oxgate_college_main_hall import COLOURS as MAIN, door, win

NAME = "oxgate_college_shops"
COLOURS = {k: MAIN[k] for k in ("buff_brick", "buff_dark", "concrete", "glass", "roof", "plaster", "ceiling", "iron", "lamp", "sign_panel", "wood", "hedge")}
COLOURS.update({
    "tile_cream": ("#e6dfc8", 0.35),     # the old showroom's enamelled tile
    "tile_green": ("#3f6f5a", 0.35),
    "chrome": ("#bcc3c4", 0.25),
    "terrazzo": ("#a99f8c", 0.5),
    "door": ("#3a4a52", 0.5),
    "canopy": ("#3d5f86", 0.5),          # the copy shop's
    "shingle": ("#6a4632", 0.9),
    "stucco": ("#d9c39a", 0.9),
    "red": ("#a8332b", 0.6),
    "tile_floor": ("#8d5a43", 0.7),
    "steel": ("#a7adae", 0.35),
    "books_a": ("#7c3a31", 0.8),
    "books_b": ("#39546b", 0.8),
    "books_c": ("#8b7a45", 0.8),
    "paper": ("#eceadf", 0.8),
    "white_goods": ("#dfe1de", 0.4),
    "paving": ("#a9a598", 0.95),
    "asphalt": ("#58595b", 0.95),
    "bin": ("#4b6650", 0.7),
})
Y0 = 0.04
T = 0.3
A = (-26.8, -6.2, -9.6, 10.2)             # the bookshop: x0, x1, z0, z1
R = 4.6                                   # its round corner
AH = 4.9
B = (-6.2, 7.2, -8.8, 8.4)                # the copy shop
BH = 4.3
C = (7.2, 22.6, -8.0, 9.4)                # the pizza place
CH = 3.3


SHOP = (dict(kind="shop"),)               # a shop's window, not a classroom's


def base(b, x0, x1, z0, z1, top):
    b.box(((x0 + x1) / 2, (Y0 - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, Y0 + 1.5, z1 - z0), "concrete", solid=True, faces={"top": top})


def bookshop(b):
    x0, x1, z0, z1 = A
    b.look.update(frame="chrome", sill=None, head=None, door="tile_green")
    cx, cz = x0 + R, z1 - R                                   # the middle of the round corner
    n = 6
    ring = lambda r: [(cx - r * math.sin(math.pi / 2 * i / n), cz + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    plan = [(x1, z1)] + ring(R) + [(x0, z0), (x1, z0)]
    b.slab(plan, -1.5, Y0, b.first, solid=True, seen=False)
    b.quad([(x, Y0, z) for x, z in plan], "terrazzo", (0, 1, 0))
    for (px, pz), (qx, qz) in zip(plan, plan[1:] + plan[:1]):
        if (px, qx) != (x1, x1):                                                 # (the copy shop stands against that side)
            b.quad([(px, -1.5, pz), (qx, -1.5, qz), (qx, Y0, qz), (px, Y0, pz)], "concrete!", ((px + qx) / 2 - cx - 1, 0, (pz + qz) / 2 - 1))
    # front and side: a low wall, glass, a deep band of tile
    fz = z1 - T / 2
    b.face("x", fz, 1, cx, x1, Y0, AH, "tile_cream",
           [win(-18.75, 6.6, 0.6, 3.3, bars=2, rails=0) + SHOP, door(-14.0, 2.0, Y0, 2.6), win(-14.0, 2.0, 2.8, 3.3, bars=0, rails=0) + SHOP, win(-10.0, 4.6, 0.6, 3.3, bars=1, rails=0) + SHOP], thick=T)
    b.face("z", x0 + T / 2, -1, z0, cz, Y0, AH, "tile_cream", [win(3.2, 4.0, 0.6, 3.3, bars=1, rails=0) + SHOP, win(-5.6, 1.4, 1.9, 3.1, bars=0, rails=1)], thick=T)
    b.box((x0 + 0.1, 2.2, -1.6), (0.28, 2.4, 3.2), "tile_green")                       # a showroom window given up for shelves
    b.face("x", z0 + T / 2, -1, x0 + T, x1, Y0, AH, "buff_dark", [door(-22.6, 1.2, Y0, 2.35, "door", 1), win(-17.6, 2.8, 1.9, 3.1, bars=2, rails=1)], thick=T)
    b.box((-11.2, 1.85, z0 + 0.06), (4.0, 3.6, 0.2), "buff_brick", faces={"back": "bricked"})                     # the service door, bricked up
    b.box((-11.2, 3.75, z0 - 0.02), (4.4, 0.3, 0.16), "concrete")
    b.face("z", x1 - T / 2, 1, z0 + T, z1 - T, Y0, AH, "buff_dark", thick=T)
    pts = ring(R - T / 2)
    out, back = ring(R), ring(R - T)
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d, mid = math.dist(p, q), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        ca, sa = math.cos(ang), math.sin(ang)
        for y, w, h, t in ((0.32, d + 0.1, 0.56, T), (1.95, d + 0.04, 2.7, 0.08), ((3.3 + AH) / 2, d + 0.1, AH - 3.3, T)):
            b.slab([(mid[0] + u * w * ca - v * t * sa, mid[1] + u * w * sa + v * t * ca) for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))],
                   y - h / 2, y + h / 2, b.first, solid=True, seen=False)
        away = (mid[0] - cx, 0, mid[1] - cz)
        for line, k, wall in ((out, 1, "tile_cream!"), (back, -1, "plaster")):
            (px, pz), (qx, qz) = line[i], line[i + 1]
            for y0, y1, role in ((Y0, 0.6, wall), (0.6, 3.3, ("shop_glass!", "shop_b_glass!", "shop_c_glass!")[(0, 1, 2, 1, 0, 1)[i]] if k > 0 else ("shop_in", "shop_b_in", "shop_c_in")[(0, 1, 2, 1, 0, 1)[i]]), (3.3, AH, wall)):
                b.quad([(px, y0, pz), (qx, y0, qz), (qx, y1, qz), (px, y1, pz)], role, tuple(k * v for v in away), Y0)
        for y, s in ((0.6, 1), (3.3, -1)):
            b.quad([(*back[i][:1], y, back[i][1]), (back[i + 1][0], y, back[i + 1][1]), (out[i + 1][0], y, out[i + 1][1]), (out[i][0], y, out[i][1])], "chrome!", (0, s, 0))
    # (the stripes that run round the corner are in the tile's paint) a flat canopy over the glass, a coping
    def round_band(r, y, t, h, mat, x_end, z_end):
        path = [(x_end, z1 + r - R)] + ring(r) + [(x0 - (r - R), z_end)]
        b.extrude(path, [(-t / 2, y), (t / 2, y), (t / 2, y + h), (-t / 2, y + h)], b._m(mat))
    round_band(R - 0.12, AH, 0.44, 0.14, "chrome!", x1 - 0.05, z0 + 0.1)
    round_band(R + 0.28, 3.42, 0.8, 0.16, "tile_plain!", -8.0, 0.6)
    b.box((-11.6, 4.33, z1 + 0.1), (7.6, 0.72, 0.1), "sign_panel")
    # the fin
    b.box((-16.9, 6.55, z1 - 0.3), (0.5, 6.1, 1.7), "tile_plain", solid=True)
    b.box((-16.9, 9.66, z1 - 0.3), (0.62, 0.14, 1.84), "chrome", solid=True)
    for s in (-1, 1):
        b.box((-16.9 + s * 0.28, 7.0, z1 - 0.3), (0.06, 3.6, 1.1), "sign_panel")
    roof = [(x1 - T, z1 - T)] + ring(R - T) + [(x0 + T, z0 + T), (x1 - T, z0 + T)]
    b.slab(roof, AH - 0.75, AH - 0.5, "roof", solid=True)
    b.quad([(x, AH - 0.79, z) for x, z in roof], "ceiling", (0, -1, 0))
    b.box((-20.6, AH + 0.1, -3.0), (2.2, 1.2, 1.6), "steel", solid=True)
    b.box((-10.4, AH - 0.1, 2.0), (3.0, 0.9, 3.0), "chrome", solid=True)
    b.box((-10.4, AH + 0.42, 2.0), (2.7, 0.16, 2.7), "glass", solid=True)

    # inside: shelves round the walls, islands, the till, term books on tables in the round window
    top = AH - 0.75
    goods = ("books_a", "books_b", "books_c")
    b.shelf(x1 - 0.55, -1.0, 0.45, 13.6, 2.3, Y0, "wood", goods, boards=4)
    b.shelf(x0 + 0.6, -1.4, 0.5, 4.0, 2.2, Y0, "wood", goods[1:] + goods[:1], boards=4)
    for i, (x, z, l) in enumerate(((-22.6, -1.4, 5.0), (-20.0, -1.4, 5.0), (-17.4, -1.8, 4.2), (-14.8, -1.4, 5.0), (-10.2, -1.0, 6.0))):
        b.shelf(x, z, 0.8, l, 1.6, Y0, "wood", goods[i % 3:] + goods[:i % 3])
    for x, z, w in ((-23.6, 6.6, 1.6), (-20.8, 7.8, 2.2), (-18.0, 7.6, 1.4)):
        b.table(x, z, w, 1.0, Y0)
        b.box((x - 0.2, Y0 + 0.86, z), (w * 0.6, 0.24, 0.6), goods[round(w) % 3])
    b.box((-10.2, 0.56, 6.2), (3.4, 1.06, 0.8), "tile_green", solid=True)
    b.box((-10.2, 1.12, 6.2), (3.6, 0.06, 0.95), "wood")
    b.box((-10.9, 1.35, 6.2), (0.45, 0.4, 0.4), "iron")
    b.wall("x", -5.6, x0 + T, x1 - T, top, "plaster", gaps=[(-24.4, 1.1, Y0, 2.3), (-12.6, 1.2, Y0, 2.3)], bottom=Y0)
    for x in (-19.6, -17.0):
        b.box((x, 0.75, -7.6), (1.6, 1.4, 1.2), "cartons", solid=True, faces={"top": "carton"})                    # books still in their boxes
    b.table(-9.0, -7.8, 1.8, 0.8, Y0)
    b.box((-26.0, 1.9, 4.6), (0.06, 0.9, 0.8), "sign_panel")
    b.lights([(-21.0, 2.0), (-15.0, 2.0), (-21.0, 5.6), (-9.6, 4.4), (-16.0, -7.6)], top, 0.3, 1.8)


def copy_shop(b):
    x0, x1, z0, z1 = B
    base(b, x0, x1, z0, z1, "terrazzo")
    b.look.update(frame="iron", sill="concrete", head=None, door="door")
    b.face("x", z1 - T / 2, 1, x0, x1, Y0, BH + 0.5, "buff_brick",
           [win(-3.2, 3.8, 0.7, 2.8, bars=2, rails=0) + SHOP, door(0.6, 1.8, Y0, 2.5), win(4.0, 3.2, 0.7, 2.8, bars=1, rails=0) + SHOP], thick=T)
    b.face("x", z0 + T / 2, -1, x0, x1, Y0, BH + 0.5, "buff_brick", [door(3.6, 1.3, Y0, 2.35, "door", 1), win(-2.4, 1.2, 1.9, 2.8, bars=0, rails=0)], thick=T)
    b.face("z", x1 - T / 2, 1, z0 + T, z1 - T, Y0, BH + 0.5, "buff_brick", thick=T)
    b.face("z", x0 + 0.1, -1, z0 + T, z1 - T, AH - 0.1, AH + 0.02, "buff_brick", thick=0.2, inner=None)
    b.floor(x0, x1 - T, z0 + T, z1 - T, BH, "roof", thick=0.3)
    b.box(((x0 + x1) / 2, BH + 0.57, z1 - T / 2), (x1 - x0 - 0.02, 0.14, T + 0.14), "concrete", solid=True)
    b.box(((x0 + x1) / 2, BH + 0.57, z0 + T / 2), (x1 - x0 - 0.02, 0.14, T + 0.14), "concrete", solid=True)
    b.box((x1 - T / 2, BH + 0.57, (z0 + z1) / 2), (T + 0.1, 0.13, z1 - z0 - 2 * T - 0.16), "concrete", solid=True)
    b.slab([(-5.4, z1), (2.2, z1), (2.2, z1 + 1.5), (-5.4, z1 + 1.5)], 2.95, 3.1, "canopy", solid=True, top_y=[3.25, 3.25, 3.0, 3.0], bottom_y=[3.1, 3.1, 2.86, 2.86])
    b.box((2.4, 3.56, z1 + 0.06), (6.2, 0.5, 0.08), "sign_panel")
    b.box((4.6, BH + 0.5, -3.4), (1.7, 1.0, 1.4), "steel", solid=True)
    # inside: the counter, machines down one side, paper, a cutting table, the back room
    b.box((-2.6, 0.55, 2.0), (4.2, 1.04, 0.75), "canopy", solid=True)
    b.box((-2.6, 1.1, 2.0), (4.4, 0.06, 0.9), "paper")
    b.box((-3.6, 1.32, 2.0), (0.4, 0.38, 0.4), "iron")
    for z in (6.0, 4.0, 2.0, 0.0):
        b.box((6.0, 0.55, z), (1.1, 1.0, 1.2), "white_goods", solid=True, faces={"right": "copier"})
        b.box((6.05, 1.12, z), (0.9, 0.12, 1.0), "iron")
    b.shelf(-5.6, -1.6, 0.5, 4.0, 2.0, Y0, "steel", front="reams")
    b.table(0.6, -1.8, 2.4, 1.2, Y0, top="paper", high=0.92)
    b.box((1.2, 1.14, -1.8), (0.5, 0.36, 0.6), "steel")
    b.table(-4.4, 6.2, 1.4, 0.8, Y0)
    b.wall("x", -4.6, x0, x1 - T, BH - 0.3, "plaster", gaps=[(1.4, 1.1, Y0, 2.3)], bottom=Y0)
    for x in (-4.8, -3.2, -1.6):
        b.box((x, 0.6, -7.4), (1.2, 1.1, 1.1), "cartons", solid=True, faces={"top": "carton"})
    b.lights([(-3.0, 4.4), (3.0, 4.4), (0.4, -1.4), (0.4, -6.6)], BH - 0.3, 1.8, 0.35)


def pizza(b):
    x0, x1, z0, z1 = C
    base(b, x0, x1, z0, z1, "tile_floor")
    b.look.update(frame="red", sill="red", head=None, door="red")
    b.face("x", z1 - T / 2, 1, x0, x1, Y0, CH, "stucco", [win(9.3, 1.6, 1.1, 2.3, bars=0, rails=0) + SHOP, door(13.0, 1.9, Y0, 2.4), win(18.2, 5.6, 0.8, 2.6, bars=3, rails=0) + SHOP], thick=T)
    b.face("z", x1 - T / 2, 1, z0, z1 - T, Y0, CH, "stucco", [win(5.4, 3.6, 0.8, 2.6, bars=2, rails=0) + SHOP, door(1.6, 1.3, Y0, 2.35, "door", 1), win(-1.8, 2.4, 0.8, 2.6, bars=1, rails=0) + SHOP], thick=T)
    b.face("x", z0 + T / 2, -1, x0, x1 - T, Y0, CH, "stucco", [door(10.4, 1.2, Y0, 2.35, "door", 1), win(17.4, 1.0, 1.9, 2.6, bars=0, rails=0)], thick=T)
    b.box((9.3, 1.0, z1 + 0.2), (1.9, 0.08, 0.5), "steel", solid=True)                # the hatch's shelf
    b.box((9.3, 2.42, z1 + 0.35), (2.0, 0.08, 0.8), "red")
    # the roof: steep shingles to a flat top with a kerb round it
    b.hip(x0 + 0.02, x1 + 0.7, z0 - 0.5, z1 + 0.9, CH, 2.5, x1 - x0 - 2.4, z1 - z0 - 2.2, "shingle", dx=-0.3)
    tx, tz = (x0 + 0.02 + x1 + 0.7) / 2 - 0.3, (z0 - 0.5 + z1 + 0.9) / 2
    b.box(((x0 + x1) / 2, CH - 0.03, (z0 + z1) / 2), (x1 - x0 - 2 * T, 0.05, z1 - z0 - 2 * T), "ceiling")
    b.box((tx, CH + 2.52, tz), (x1 - x0 - 2.6, 0.12, z1 - z0 - 2.4), "roof", solid=True)
    b.box(((x0 + x1 + 0.7) / 2, CH - 0.02, z1 + 0.84), (x1 - x0 + 0.7, 0.24, 0.14), "red")
    b.box((x1 + 0.64, CH - 0.02, (z0 + z1) / 2 + 0.2), (0.14, 0.24, z1 - z0 + 1.2), "red")
    b.box((17.4, CH + 1.15, z1 + 0.62), (6.0, 1.5, 0.12), "sign_panel")
    b.box((17.4, CH + 1.15, z1 + 0.34), (6.3, 1.8, 0.5), "red", solid=True)
    flue = [(CH + 1.8, 0.42), (CH + 4.4, 0.42), (CH + 4.45, 0.62), (CH + 4.75, 0.62), (CH + 5.0, 0.0)]
    b.drum((11.0, -4.8), flue, 8, "steel")
    b.solid.lathe((11.0, 4.8), flue, 8, b.first)               # solid as drawn, cap and all
    b.box((18.6, CH + 3.0, -2.0), (1.8, 1.0, 1.4), "steel", solid=True)
    # inside: the counter, the oven, booths under the windows, tables
    b.wall("x", -2.2, 11.4, x1 - T, CH, "plaster", gaps=[(13.0, 1.2, Y0, 2.3), (19.4, 1.0, Y0, 2.2)], bottom=Y0)
    b.box((9.9, 0.55, 1.4), (4.0, 1.04, 0.8), "red", solid=True)
    b.box((9.9, 1.1, 1.4), (4.2, 0.06, 0.95), "steel")
    b.box((11.0, 1.3, 1.4), (0.42, 0.36, 0.4), "iron")
    b.box((9.6, 2.75, 1.1), (4.0, 0.7, 0.1), "sign_panel", faces={"front": "menu", "back": "red"})
    b.box((8.5, 0.55, 5.2), (0.8, 1.04, 4.4), "steel", solid=True)                    # behind the hatch
    b.box((9.4, 1.0, -4.9), (2.8, 1.9, 1.9), "steel", solid=True, faces={"front": "oven"})                       # the oven
    b.table(13.6, -5.0, 2.6, 1.0, Y0, top="steel", high=0.9)
    b.box((16.4, 1.0, -7.2), (1.2, 1.9, 0.8), "white_goods", solid=True)
    b.wall("z", 17.4, z0 + T, -2.2, CH, "plaster", bottom=Y0)
    b.box((21.4, 0.45, -6.9), (0.5, 0.8, 0.7), "white_goods", solid=True)
    for x, w in ((16.0, 2.0), (18.6, 2.0), (21.2, 2.0)):                              # booths along the front window
        b.table(x, z1 - 1.1, 0.8, 1.4, Y0, top="paper")
        for s in ((-1, 1) if x < 21 else (-1,)):
            b.box((x + s * 0.75, 0.27, z1 - 1.1), (0.5, 0.46, 1.5), "red", solid=True)
            b.box((x + s * 1.0, 0.72, z1 - 1.1), (0.14, 0.9, 1.5), "red")
    for x, z in ((15.6, 3.6), (18.8, 3.0), (16.4, 0.2)):
        b.table(x, z, 1.1, 1.1, Y0, top="paper")
        b.chair(x - 0.85, z, Y0, "+x", "wood")
        b.chair(x + 0.85, z + 0.1, Y0, "-x", "wood")
    b.box((21.6, 0.95, -1.4), (0.8, 1.8, 0.8), "iron", solid=True, faces={"right": "arcade"})                    # the old arcade cabinet
    b.lights([(16.0, 3.6), (19.4, 5.4), (10.0, 4.0), (13.6, -5.0)], CH, 0.5, 0.5)
    # the tables outside
    ox = 27.3
    b.slab([(x1, -1.0), (ox, -1.0), (ox, z1 + 0.6), (x1, z1 + 0.6)], -0.12, 0.035, "paving")
    b.rail((ox - 0.05, -0.9), (ox - 0.05, z1 + 0.5), 0.0)
    b.rail((x1 + 0.1, -0.9), (ox - 0.1, -0.9), 0.0)
    b.rail((x1 + 2.2, z1 + 0.5), (ox - 0.1, z1 + 0.5), 0.0)
    for x, z in ((25.6, 1.0), (24.6, 4.2), (25.9, 7.2)):
        b.drum((x, z), [(0.0, 0.3), (0.04, 0.05), (0.7, 0.05), (0.72, 0.5), (0.77, 0.5)], 6, "steel", solid_r=0.42)
        b.chair(x - 0.8, z, 0.03, "+x", "iron")
        if z != 4.2:
            b.chair(x + 0.8, z + 0.15, 0.03, "-x", "iron")
    b.drum((25.6, 1.0), [(0.77, 0.03), (2.2, 0.03), (2.2, 1.3), (2.65, 0.0)], 6, "red")


def ground(b):
    b.slab([(A[0] + 0.0, 12.5), (27.4, 12.5), (27.4, 10.0), (C[1], 10.0), (C[1], C[3]), (C[0], C[3]), (C[0], B[3]), (B[0], B[3]), (B[0], A[3]), (A[0] + R, A[3]),
            (A[0] + R - 3.0, A[3] - 1.2), (A[0] + 0.3, A[3] - 3.4)], -0.12, 0.03, "paving")
    b.slab([(A[0], A[2]), (C[1], A[2]), (C[1], -12.5), (A[0], -12.5)], -0.12, 0.025, "asphalt")
    b.slab([(B[0], B[2]), (C[1], B[2]), (C[1], A[2]), (B[0], A[2])], -0.12, 0.025, "asphalt")
    b.slab([(C[0], C[2]), (C[1], C[2]), (C[1], B[2]), (C[0], B[2])], -0.12, 0.025, "asphalt")
    b.bike_rack(-2.4, 11.5, 7)
    b.bench(4.6, 9.2, 2.0, y=0.03)
    b.box((-24.0, 0.35, 11.9), (0.6, 0.9, 0.6), "steel", solid=True)
    # the bins, in a pen of brick with its gate left open
    for z, l in ((-12.35, 6.0),):
        b.box((14.6, 0.9, z), (l, 1.8, 0.24), "buff_brick", solid=True)
    for x in (11.7, 17.5):
        b.box((x, 0.9, -11.2), (0.24, 1.8, 2.1), "buff_brick", solid=True)
    for x, m in ((13.1, "bin"), (15.6, "red")):
        b.box((x, 0.65, -11.4), (1.9, 1.2, 1.2), m, solid=True, faces={k: "dumpster" if m == "bin" else "dumpster_red" for k in ("front", "back")})
        b.box((x, 1.3, -11.4), (2.0, 0.1, 1.3), "iron")
    b.beam((17.5, 0.95, -10.1), (18.8, 0.95, -9.0), 0.08, 1.6, "wood", solid=True)
    b.box((-8.0, 0.45, -10.3), (1.2, 0.9, 1.1), "cartons", solid=True, faces={"top": "carton"})                    # flattened boxes and a pallet
    b.box((9.0, 0.5, -8.7), (0.7, 1.0, 0.8), "steel", solid=True)                      # the oil drum
    b.box((23.8, 0.35, -5.0), (1.6, 0.8, 5.0), "hedge", solid=True)


def build():
    c = {k: v[0] for k, v in COLOURS.items()}
    pale = ("#eceadf", "#dfe1de", "#3d5f86", "#e6d590", "#c9d6d4", "#eceadf")
    paint = {"tile_plain": ("strip", 1.0, cl._tiles(c["tile_cream"], c["tile_cream"], 0.25), "world"), "bricked": cl.bricked(c["buff_brick"], 4.0, 3.6), "shop_glass": cl.shop_pane(0),
             "shop_b_glass": cl.shop_pane(1), "shop_c_glass": cl.shop_pane(2), "shop_in": cl.shop_pane(0, True), "shop_b_in": cl.shop_pane(1, True),
             "shop_c_in": cl.shop_pane(2, True), "books": cl.books(c["wood"]), "cartons": cl.cartons(), "carton": cl.plain("#b08a58"), "copier": cl.copier(c["white_goods"]), "reams": cl.bins(c["steel"], pale),
             "menu": cl.menu(), "oven": cl.oven(c["steel"]), "arcade": cl.arcade(), "dumpster": cl.dumpster(c["bin"]), "dumpster_red": cl.dumpster(c["red"]),
             "steel": cl.plain(c["steel"]), "chrome": cl.plain(c["chrome"], wear=0.04), "red": cl.plain(c["red"], wear=0.1)}
    b = Painted(NAME, COLOURS, "buff_brick", seed=49, paint=paint, window="hall",
                indoors=[(A[0] + 0.1, A[1] - 0.1, A[2] + 0.1, A[3] - 0.1, -0.1, AH - 0.77), (B[0], B[1] - 0.1, B[2] + 0.1, B[3] - 0.1, -0.1, BH - 0.05),
                         (C[0], C[1] - 0.1, C[2] + 0.1, C[3] - 0.1, -0.1, CH)])
    b.soffits = ("shingle",)
    for part in (bookshop, copy_shop, pizza, ground):
        part(b)
    b.finish("Oxgate's second college, the college shops on Main. 55 x 25 m, one storey: a bookshop in a car showroom of 1949 (cream "
             "tile, a round glass corner, a fin 9.7 m high), a brick copy shop of 1988 and a pizza place under a steep shingled roof with a "
             "hatch on the pavement and tables outside. Fronts on +Z with doors 2.0, 1.8 and 1.9 m wide, a 1.3 m door to the tables, back "
             "doors on the lot behind (-Z) by the bins. Each shop has a back room. Blank sign boards (sign_panel).",
             middle=(0.0, 3.0, 0.0), shots=(("front", 333, 16), ("back", 150, 22)))


if __name__ == "__main__":
    build()
