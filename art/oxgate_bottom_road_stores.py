"""Oxgate south side: the Bottom Road stores (`oxgate_bottom_road_stores`), the family over.

The last shop before the fairgrounds and the water. The grandfather cast the grey blocks of
the ground floor himself in 1912, in a machine he bought by post, and put a gambrel roof on
them because he had only ever built barns. Groceries in the main shop, bait, tackle and
things that float in the lean-to on the east, whose loading door is at the side. The family
live upstairs: up the outside stair behind, or out on the porch roof on a summer night.

Game axes (x east, y up, z south), front +Z on Bottom Road, zero in the middle of the lot
(24 x 24 m).

    python3 build.py oxgate_bottom_road_stores      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
from oxgate_mill_church_hall import T, door, face, finish, floor, footing, loft, pad, rail, sheet, stair, table, wall, window
from oxgate_mill_school import seat_at

NAME = "oxgate_bottom_road_stores"
COLOURS = {
    "block": ("#a9a59b", 0.95),       # rock-faced concrete block
    "block_b": ("#8f8c84", 0.95),     # the corners, cast from a second batch
    "shingle_w": ("#6d8c96", 0.9),    # the upper walls, wood shingle, blue gone chalky
    "roof": ("#4c4038", 0.95),
    "tin": ("#8d9796", 0.5),          # the lean-to and the porch
    "trim": ("#e6dcc0", 0.6),
    "frame": ("#b8452f", 0.55),       # red sashes
    "glass": ("#7f9fa8", 0.2),
    "door": ("#b8452f", 0.55),
    "door_b": ("#6d8c96", 0.6),
    "boards": ("#8f6d49", 0.8),
    "boards_up": ("#a37b4e", 0.7),
    "plaster": ("#eadfc8", 0.9),
    "paper": ("#c9cfae", 0.9),        # wallpaper upstairs
    "wood": ("#8a6440", 0.7),
    "chair": ("#4f7a5c", 0.6),
    "iron": ("#2c2e30", 0.6),
    "steel": ("#b4b9ba", 0.35),
    "white": ("#e9e8e2", 0.4),
    "goods_a": ("#c8a03a", 0.7),
    "goods_b": ("#3e6c97", 0.7),
    "goods_c": ("#b0463a", 0.7),
    "goods_d": ("#6d9a4c", 0.7),
    "water": ("#4f8291", 0.2),
    "tube_a": ("#e0763a", 0.5),
    "tube_b": ("#e5c945", 0.5),
    "tube_c": ("#4aa0b5", 0.5),
    "cloth": ("#e4e0d6", 0.95),
    "cloth_b": ("#a45a6a", 0.95),
    "bed": ("#7a86a8", 0.95),
    "gravel": ("#a69c87", 1.0),
    "earth": ("#4b3a2b", 1.0),
    "greens": ("#5f8a3a", 0.85),
    "lamp": ("#f6e7b0", 0.3),
    "sign_panel": ("#efe8d6", 0.5),
}

W, E, N, S = -8.5, 2.5, -7.0, 7.4            # the house
LE, LN, LS = 8.0, -5.4, 4.2                  # the lean-to
F1 = 3.9
EAVE, KNEE, RIDGE, IN, RX = 4.15, 7.0, 9.0, 1.35, -3.0
PROFILE = [(W, EAVE), (W + IN, KNEE), (RX, RIDGE), (E - IN, KNEE), (E, EAVE)]
D0, D1 = -3.4, 2.6                           # the long dormer on the east, from z to z


def ring_float(b, at, r, axis, mat, m, inner="iron"):
    """An inflated ring, drawn as a fat disc with a dark middle."""
    b.seen.disc(bl(at), r, 0.16, m[mat], axis=axis, sides=12)
    b.seen.disc(bl(at), r * 0.45, 0.2, m[inner], axis=axis, sides=9)


def stock(b, x, y0, z, sx, sz, m, rows, seed=0):
    """A shelf unit and the goods on it, the long way along z or x."""
    b.box((x, y0 + 0.2 + rows * 0.225, z), (sx, 0.4 + rows * 0.45, sz), m["wood"], solid=True)
    keys = ("goods_a", "goods_b", "goods_c", "goods_d", "white")
    along = sz > sx
    n = 3
    for r in range(rows):
        for i in range(n):
            k = (i + 0.5) / n - 0.5
            b.box((x + (0 if along else sx * k), y0 + 0.36 + r * 0.45, z + (sz * k if along else 0)),
                  (sx + 0.08 if along else sx / n - 0.1, 0.26 + 0.05 * ((i + r) % 2), sz / n - 0.1 if along else sz + 0.08), m[keys[(i * 2 + r + seed) % 5]])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["block"]

    # --- the ground ---
    pad(b, W, E, N, S, m["boards"])
    pad(b, E, LE, LN, LS, m["boards"])
    footing(b, W, E, N, S, m["block_b"], out=0.05)
    footing(b, E, LE, LN, LS, m["block_b"], out=0.05)
    pad(b, W - 0.3, E + 0.4, S, 10.3, m["boards_up"])                             # the porch's boards, flush
    pad(b, W - 0.3, 11.9, 10.3, 11.9, m["gravel"])
    pad(b, E + 0.4, 11.9, LS, 10.3, m["gravel"])
    pad(b, LE, 11.9, -9.6, LS, m["gravel"])
    pad(b, -7.6, LE, -9.6, N, m["gravel"])
    pad(b, E + 0.05, LE, N, LN, m["gravel"])
    pad(b, E + 0.05, E + 0.4, LS, S, m["gravel"])

    # --- the shop's walls: cast block, darker at the corners ---
    fz, bz, wx, ex = S - T / 2, N + T / 2, W + T / 2, E - T / 2
    front = [(-2.0, 1.5, 0.0, 2.4), (-5.9, 3.4, 0.8, 2.7), (0.75, 2.1, 0.8, 2.7)]
    wall(b, "x", fz, W, E, F1, m["block"], front, line=m["plaster"], out=1, glazed=front[1:])
    door(b, "x", fz, 1, front[0], m, leaves=2)
    window(b, "x", fz, 1, front[1], m, cols=4, rows=2, sill="trim", head="trim", solid=False)
    window(b, "x", fz, 1, front[2], m, cols=2, rows=2, sill="trim", head="trim", solid=False)
    back = [(-7.0, 1.1, 0.0, 2.2), (-1.2, 1.0, 1.3, 2.5)]
    wall(b, "x", bz, W, E, F1, m["block"], back, line=m["plaster"], out=-1)
    door(b, "x", bz, -1, back[0], m, light=False)
    window(b, "x", bz, -1, back[1], m, sill="trim", head=None)
    side = [(4.4, 1.2, 1.0, 2.6), (0.6, 1.2, 1.0, 2.6), (-4.8, 0.9, 1.4, 2.5)]
    wall(b, "z", wx, N, S, EAVE, m["block"], side, line=m["plaster"], out=-1, glazed=side)
    for g in side:
        window(b, "z", wx, -1, g, m, sill="trim", head="trim", solid=False)
    wall(b, "z", ex, N, S, EAVE, m["block"], [(-0.4, 2.2, 0.0, 2.5), (6.0, 1.1, 1.0, 2.6)], line=m["plaster"], out=1)
    window(b, "z", ex, 1, (6.0, 1.1, 1.0, 2.6), m, sill="trim", head="trim")
    for x, z in ((W, S), (E, S), (W, N), (E, N)):
        kx, kz = (1 if x < 0 else -1), (1 if z < 0 else -1)
        for i in range(7):                                                       # long and short blocks up the corners
            a, c = (0.7, 0.4) if i % 2 else (0.4, 0.7)
            b.box((x + kx * (a / 2 - 0.03), 0.28 + 0.55 * i, z + kz * (c / 2 - 0.03)), (a, 0.5, c), m["block_b"])
    b.box(((W + E) / 2, F1 - 0.05, S + 0.03), (E - W + 0.1, 0.2, 0.1), m["trim"])

    # --- the house over it: gambrel gables in shingle ---
    gf = [(-4.7, 1.1, F1 + 0.05, F1 + 2.2), (-1.2, 2.2, F1 + 0.8, F1 + 2.2), (-6.7, 0.8, F1 + 0.9, F1 + 2.0), (-2.6, 0.9, 7.2, 8.1)]
    wall(b, "x", fz, W, E, PROFILE, m["shingle_w"], gf, bottom=F1, line=m["paper"], out=1)
    door(b, "x", fz, 1, gf[0], m, leaf="door_b", frame="trim")
    for g in gf[1:]:
        window(b, "x", fz, 1, g, m, cols=3 if g[1] > 2 else 1, rows=2, sill="trim", head="trim", lift=0.14)
    gb = [(-4.8, 1.05, F1 + 0.05, F1 + 2.15), (-1.0, 1.3, F1 + 0.9, F1 + 2.2), (-7.0, 0.7, F1 + 1.0, F1 + 1.9)]
    wall(b, "x", bz, W, E, PROFILE, m["shingle_w"], gb, bottom=F1, line=m["paper"], out=-1)
    door(b, "x", bz, -1, gb[0], m, leaf="door_b", frame="trim", hinge=-1)
    for g in gb[1:]:
        window(b, "x", bz, -1, g, m, cols=2 if g[1] > 1 else 1, rows=2, sill="trim", head="trim", lift=0.14)
    z0, z1 = N - 0.45, S + 0.6
    ox, oy = 0.42, 0.9                       # the eave's kick outwards and down
    west_low = [(W - ox, EAVE - oy + 0.35, z0), (W - ox, EAVE - oy + 0.35, z1), (W + IN, KNEE + 0.12, z1), (W + IN, KNEE + 0.12, z0)]
    sheet(b, west_low, 0.24, m["roof"], under=m["paper"])
    sheet(b, [(W + IN, KNEE + 0.12, z0), (W + IN, KNEE + 0.12, z1), (RX, RIDGE + 0.12, z1), (RX, RIDGE + 0.12, z0)], 0.16, m["roof"], under=m["trim"])
    sheet(b, [(RX, RIDGE + 0.12, z0), (RX, RIDGE + 0.12, z1), (E - IN, KNEE + 0.12, z1), (E - IN, KNEE + 0.12, z0)], 0.16, m["roof"], under=m["trim"])
    for a, c in ((z0, D0), (D1, z1)):
        sheet(b, [(E - IN, KNEE + 0.12, a), (E - IN, KNEE + 0.12, c), (E + ox, EAVE - oy + 0.35, c), (E + ox, EAVE - oy + 0.35, a)], 0.24, m["roof"], under=m["paper"])
    b.beam((RX, RIDGE + 0.14, z0), (RX, RIDGE + 0.14, z1), 0.24, 0.12, m["roof"])
    for z in (z0, z1):                                                           # bargeboards
        pts = [(W - ox, EAVE - oy + 0.3), (W + IN, KNEE + 0.02), (RX, RIDGE + 0.02), (E - IN, KNEE + 0.02), (E + ox, EAVE - oy + 0.3)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            b.beam((xa, ya, z), (xb, yb, z), 0.07, 0.24, m["trim"])
    # the long dormer
    dx = E - 0.12
    dg = [(-2.2, 1.2, F1 + 0.9, F1 + 2.2), (-0.6, 1.2, F1 + 0.9, F1 + 2.2), (1.6, 0.9, F1 + 1.1, F1 + 2.2)]
    wall(b, "z", dx, D0, D1, 6.6, m["shingle_w"], dg, bottom=EAVE - 0.3, line=m["paper"], out=1, t=0.22)
    for g in dg:
        window(b, "z", dx, 1, g, m, cols=1, rows=2, sill="trim", head="trim", lift=0.12, t=0.22)
    for z in (D0 + 0.08, D1 - 0.08):
        loft(b, [(E - IN - 0.1, 6.9, z - 0.08), (E - 0.02, 4.1, z - 0.08), (E - 0.02, 6.6, z - 0.08), (E - IN - 0.1, 7.1, z - 0.08)],
             [(E - IN - 0.1, 6.9, z + 0.08), (E - 0.02, 4.1, z + 0.08), (E - 0.02, 6.6, z + 0.08), (E - IN - 0.1, 7.1, z + 0.08)], m["shingle_w"], solid=True)
    sheet(b, [(-0.4, 7.95, D0 - 0.25), (-0.4, 7.95, D1 + 0.25), (E + 0.4, 6.62, D1 + 0.25), (E + 0.4, 6.62, D0 - 0.25)], 0.16, m["roof"], under=m["trim"])
    b.box((-6.0, 8.9, -3.8), (0.75, 3.0, 0.75), m["block_b"], solid=True)
    b.box((-6.0, 10.45, -3.8), (0.95, 0.14, 0.95), m["trim"])
    # a tin fish for a weathervane
    b.box((RX, RIDGE + 0.75, 5.2), (0.05, 1.3, 0.05), m["iron"])
    loft(b, [(RX - 0.75, 10.35, 5.18), (RX - 0.1, 10.1, 5.18), (RX + 0.4, 10.33, 5.18), (RX + 0.75, 10.1, 5.18), (RX + 0.75, 10.65, 5.18), (RX + 0.4, 10.4, 5.18), (RX - 0.1, 10.62, 5.18)],
         [(RX - 0.75, 10.35, 5.23), (RX - 0.1, 10.1, 5.23), (RX + 0.4, 10.33, 5.23), (RX + 0.75, 10.1, 5.23), (RX + 0.75, 10.65, 5.23), (RX + 0.4, 10.4, 5.23), (RX - 0.1, 10.62, 5.23)], m["goods_a"])

    # --- the porch, and the family's evening seats on top of it ---
    pz = 10.2
    b.box(((W + E) / 2 + 0.05, F1 - 0.16, (S + pz) / 2), (E - W + 0.6, 0.18, pz - S + 0.2), m["boards_up"], solid=True, faces={"bottom": m["trim"]})
    b.box(((W + E) / 2 + 0.05, F1 - 0.36, pz - 0.05), (E - W + 0.5, 0.26, 0.16), m["trim"])
    for x in (W + 0.1, -4.9, -0.7, E + 0.1):
        b.box((x, 1.75, pz - 0.05), (0.18, 3.5, 0.18), m["trim"], solid=True)
        b.box((x, 0.35, pz - 0.05), (0.3, 0.7, 0.3), m["block_b"])
    for p, q in (((W - 0.1, F1 - 0.07, S + 0.1), (W - 0.1, F1 - 0.07, pz)), ((W - 0.1, F1 - 0.07, pz), (E + 0.2, F1 - 0.07, pz)), ((E + 0.2, F1 - 0.07, pz), (E + 0.2, F1 - 0.07, S + 0.1))):
        rail(b, p, q, m["trim"], bars=2)
    seat_at(b, -6.8, F1 - 0.07, 9.0, "s", m)
    seat_at(b, -6.0, F1 - 0.07, 9.1, "s", m)
    b.box((-2.9, F1 + 0.1, 8.9), (0.7, 0.34, 0.5), m["goods_b"])                  # the cooler
    b.box((-3.2, 3.2, pz + 0.08), (5.0, 0.6, 0.06), m["sign_panel"])

    # --- the lean-to: tackle in front, the stock room behind, the loading door at the side ---
    lz = LS - T / 2
    lean = [(E, 3.7), (LE, 2.85)]
    lf = [(3.6, 1.1, 0.0, 2.2), (6.1, 2.2, 0.9, 2.3)]
    wall(b, "x", lz, E, LE, lean, m["shingle_w"], lf, line=m["boards_up"], out=1)
    door(b, "x", lz, 1, lf[0], m, leaf="door_b", frame="trim")
    window(b, "x", lz, 1, lf[1], m, cols=3, rows=1, frame="trim", sill="trim", head="trim", lift=0.14)
    wall(b, "x", LN + T / 2, E, LE, lean, m["shingle_w"], [(5.2, 1.0, 1.4, 2.2)], line=m["boards_up"], out=-1)
    window(b, "x", LN + T / 2, -1, (5.2, 1.0, 1.4, 2.2), m, cols=2, rows=1, frame="trim", sill="trim", head=None)
    load = (-3.0, 2.4, 0.0, 2.5)
    wall(b, "z", LE - T / 2, LN, LS, 2.88, m["shingle_w"], [load, (2.0, 1.2, 1.2, 2.2)], line=m["boards_up"], out=1)
    window(b, "z", LE - T / 2, 1, (2.0, 1.2, 1.2, 2.2), m, cols=2, rows=1, frame="trim", sill="trim", head=None)
    put = face(b, "z", LE - T / 2, 1)
    put(-0.9, 2.62, 0.24, (6.4, 0.1, 0.08), m["iron"])                           # the rail, the door slid along it
    put(-0.6, 1.3, 0.22, (2.3, 2.5, 0.08), m["door"], solid=True)
    for a, c in (((-1.7, 0.1), (0.5, 2.5)),):
        b.beam((LE + 0.12, a[1] + 0.05, a[0]), (LE + 0.12, c[1], c[0]), 0.04, 0.14, m["trim"])
    sheet(b, [(E, 3.98, LN - 0.35), (E, 3.98, LS + 0.45), (LE + 0.45, 3.0, LS + 0.45), (LE + 0.45, 3.0, LN - 0.35)], 0.14, m["tin"], under=m["wood"])
    for z in (-4.4, -2.9, -1.4, 0.1, 1.6, 3.1):
        b.beam((E + 0.1, 3.99, z), (LE + 0.42, 3.03, z), 0.05, 0.05, m["tin"])
    b.box((LE + 1.4, 0.18, -3.0), (1.7, 0.36, 2.0), m["wood"], solid=True)       # pallets under the hoist
    b.box((LE + 1.4, 0.6, -3.2), (1.1, 0.5, 0.9), m["goods_d"], solid=True)
    b.beam((LE, 2.75, -3.0), (LE + 1.5, 2.75, -3.0), 0.12, 0.14, m["iron"])
    b.box((LE + 1.4, 2.2, -3.0), (0.04, 1.0, 0.04), m["iron"])

    # --- inside: the grocery ---
    floor(b, (W + T, E - T, N + T, S - T), F1, m["boards_up"], under=m["trim"], thick=0.24)
    for z in (-3.4, 2.0):
        b.box(((W + E) / 2, F1 - 0.4, z), (E - W - 0.6, 0.34, 0.28), m["wood"])
        b.box((-3.6, 1.76, z), (0.26, 3.46, 0.26), m["wood"], solid=True)
    stock(b, -5.4, 0.04, 0.2, 0.9, 4.2, m, 3)
    stock(b, -1.7, 0.04, -0.6, 0.9, 3.4, m, 3, 2)
    stock(b, W + T + 0.3, 0.04, -3.3, 0.55, 3.0, m, 4, 1)
    b.box((-6.4, 0.5, 5.0), (2.4, 1.0, 0.7), m["wood"], solid=True)              # the counter, where he can see the road
    b.box((-6.4, 1.03, 5.0), (2.5, 0.06, 0.8), m["trim"])
    b.box((-7.1, 1.2, 5.0), (0.45, 0.32, 0.4), m["iron"])
    b.seen.lathe(bl((-5.8, 0, 5.0))[:2], [(1.06, 0.14), (1.4, 0.14), (1.46, 0.1)], 8, m["water"])   # pickled eggs
    b.box((-3.6, 1.05, N + T + 0.4), (3.6, 2.1, 0.75), m["white"], solid=True)   # the cooler along the back
    b.box((-3.6, 1.2, N + T + 0.79), (3.4, 1.6, 0.04), m["glass"])
    b.box((0.9, 0.45, 4.6), (1.0, 0.9, 1.8), m["white"], solid=True)             # ice cream
    b.box((0.9, 0.92, 4.6), (0.9, 0.05, 1.7), m["glass"])
    b.box((1.6, 0.6, -4.6), (0.9, 1.2, 1.4), m["iron"], solid=True)              # the stove, two chairs that are always taken
    b.box((1.6, 2.5, -4.6), (0.2, 2.6, 0.2), m["iron"])
    seat_at(b, 0.4, 0.04, -4.1, "e", m)
    seat_at(b, 0.5, 0.04, -5.2, "e", m)
    for x, z in ((-6.4, 3.6), (-3.4, 4.4), (-3.4, -1.0), (0.2, 1.8)):
        b.seen.lathe(bl((x, 0, z))[:2], [(2.75, 0.26), (2.95, 0.12)], 7, m["lamp"])
        b.box((x, 3.3, z), (0.03, 0.7, 0.03), m["iron"])
    # the tackle shop: tanks of minnows, rods, rings to hire
    wall(b, "x", -1.6, E, LE - T, [(E, 3.6), (LE - T, 2.8)], m["boards_up"], [(3.6, 1.2, 0.0, 2.2)], t=0.14)
    for x, y in ((6.0, 0.7), (7.1, 0.7)):
        b.box((x, 0.36, -0.9), (1.0, 0.7, 0.9), m["wood"], solid=True)
        b.box((x, 1.0, -0.9), (0.95, 0.55, 0.8), m["water"], solid=True)
        b.box((x, 1.29, -0.9), (1.0, 0.05, 0.85), m["iron"])
    for i in range(8):
        b.beam((LE - T - 0.3, 0.1, 0.0 + 0.16 * i + 0.1 * (i > 4)), (LE - T - 0.12, 2.3, 0.05 + 0.17 * i + 0.1 * (i > 4)), 0.03, 0.03, m[("goods_c", "iron", "goods_b")[i % 3]])
    b.box((4.9, 0.5, 1.9), (1.9, 1.0, 0.6), m["wood"], solid=True)
    b.box((4.9, 1.08, 1.9), (0.7, 0.14, 0.4), m["goods_d"])
    for i, r in enumerate(("tube_a", "tube_b", "tube_c")):
        ring_float(b, (E + 0.12, 2.0 + 0.25 * (i % 2), 1.6 + 0.85 * i), 0.4, "x", r, m)
    for x, z, h, r in ((6.6, -4.4, 1.5, "goods_a"), (5.5, -4.6, 0.9, "goods_c"), (3.3, -4.3, 1.2, "white"), (4.3, -4.7, 0.6, "goods_b")):
        b.box((x, h / 2 + 0.04, z), (0.9, h, 0.8), m[r], solid=True)

    # --- upstairs: living room and kitchen in front, a passage, two bedrooms, a bath ---
    cy = 6.6
    b.box((RX, cy + 0.06, (N + S) / 2), (E - W - 2 * IN + 0.2, 0.12, S - N - 0.6), m["trim"], solid=True)
    top = [(W + 0.3, 4.6), (W + IN - 0.05, cy), (E - IN + 0.1, cy), (E - 0.22, cy)]
    def part(z, a, c, gaps):
        wall(b, "x", z, a, c, top, m["paper"], [(u, w, F1, F1 + 2.1) for u, w in gaps], bottom=F1, t=0.12)
    part(1.0, W + 0.35, E - 0.24, [(-4.1, 1.1)])
    for x, z_a, z_c, gaps in ((-5.2, N + T, 1.0, [(-5.4, 1.0), (-0.8, 1.0)]), (-3.2, N + T, 1.0, [(-2.2, 1.0)])):
        wall(b, "z", x, z_a, z_c, cy, m["paper"], [(u, w, F1, F1 + 2.1) for u, w in gaps], bottom=F1, t=0.12)
    wall(b, "x", -3.4, W + 0.35, -5.2, top, m["paper"], bottom=F1, t=0.12)
    def bed(x, z, w, r):
        b.box((x, F1 + 0.25, z), (w, 0.5, 2.0), m["bed" if r else "cloth_b"], solid=True)
        b.box((x, F1 + 0.54, z - 0.75), (w - 0.2, 0.12, 0.4), m["cloth"])
        b.box((x, F1 + 0.5, z - 1.02), (w, 1.0, 0.08), m["wood"])
    bed(-0.6, -5.4, 1.5, True)
    bed(1.1, -0.4, 0.95, False)
    b.box((-2.8, F1 + 0.9, -5.4), (0.55, 1.8, 1.2), m["wood"], solid=True)
    bed(-6.9, -0.6, 0.95, True)                                                  # the boy's
    b.box((-6.6, F1 + 0.3, -6.0), (1.6, 0.56, 0.75), m["white"], solid=True)     # the bath, under the slope
    b.box((-5.6, F1 + 0.22, -4.0), (0.4, 0.44, 0.5), m["white"])
    b.box((-0.4, F1 + 0.45, 1.5), (3.6, 0.9, 0.65), m["trim"], solid=True)       # the kitchen
    b.box((-1.4, F1 + 0.92, 1.5), (0.7, 0.04, 0.5), m["iron"])
    b.box((1.5, F1 + 0.8, 1.9), (0.7, 1.6, 0.7), m["white"], solid=True)
    b.box((-0.2, F1 + 0.72, 4.3), (1.6, 0.06, 1.0), m["wood"])
    b.box((-0.2, F1 + 0.35, 4.3), (0.5, 0.7, 0.4), m["wood"])
    b.hit((-0.2, F1 + 0.37, 4.3), (1.6, 0.75, 1.0))
    for x, z, w in ((-0.6, 5.2, "n"), (0.3, 5.2, "n"), (-0.3, 3.4, "s"), (1.0, 4.3, "w")):
        seat_at(b, x, F1, z, w, m)
    b.box((-6.6, F1 + 0.22, 2.4), (2.2, 0.44, 0.9), m["cloth_b"], solid=True)    # the couch looks at the road
    b.box((-6.6, F1 + 0.55, 1.98), (2.2, 0.6, 0.22), m["cloth_b"])
    b.box((-6.4, F1 + 0.03, 4.4), (2.4, 0.03, 1.8), m["goods_b"])
    for x, z in ((-6.0, 4.4), (0.0, 4.3), (-4.2, -2.6), (-0.8, -3.0), (-6.4, -1.8)):
        b.box((x, cy - 0.12, z), (0.36, 0.14, 0.36), m["lamp"])

    # --- the outside stair, up to the back door ---
    sz0, sz1 = N - 1.45, N - 0.2
    stair(b, "x", 1.9, -3.8, sz0, sz1, 0.04, F1, m["wood"])
    b.box((-4.8, F1 - 0.1, (sz0 + sz1) / 2 + 0.1), (2.0, 0.2, sz1 - sz0 + 0.2), m["wood"], solid=True)
    for x, z in ((-5.7, sz0 + 0.1), (-3.9, sz0 + 0.1), (-0.9, sz0 + 0.08)):
        h = F1 - 0.2 if x < -3 else 1.6
        b.box((x, h / 2, z), (0.14, h, 0.14), m["wood"], solid=True)
    rail(b, (1.9, 0.04, sz0 + 0.04), (-3.8, F1, sz0 + 0.04), m["trim"], every=1.5)
    rail(b, (-3.8, F1, sz0 + 0.04), (-5.76, F1, sz0 + 0.04), m["trim"])
    rail(b, (-5.76, F1, sz0 + 0.04), (-5.76, F1, sz1), m["trim"])
    sheet(b, [(-5.9, F1 + 2.75, N), (-3.7, F1 + 2.75, N), (-3.7, F1 + 2.4, N - 1.3), (-5.9, F1 + 2.4, N - 1.3)], 0.08, m["tin"], solid=False)

    # --- outside: ice, a bench, rings on the porch, washing, beans ---
    b.box((-7.5, 0.55, S + 0.5), (1.6, 1.1, 0.75), m["white"], solid=True)       # the ice chest
    b.box((-7.5, 0.7, S + 0.89), (1.3, 0.4, 0.03), m["goods_b"])
    b.box((-3.95, 0.44, S + 0.45), (1.7, 0.07, 0.42), m["wood"])
    b.box((-3.95, 0.75, S + 0.27), (1.7, 0.35, 0.05), m["wood"])
    b.box((-3.95, 0.2, S + 0.45), (1.4, 0.42, 0.08), m["iron"])
    b.hit((-3.95, 0.24, S + 0.45), (1.7, 0.48, 0.42))
    for i, (x, r) in enumerate(((-0.2, "tube_a"), (0.75, "tube_c"), (1.6, "tube_b"))):    # hung from the porch
        ring_float(b, (x, 2.75 - 0.12 * (i % 2), pz - 0.4), 0.42, "y", r, m)
        b.box((x, 3.35, pz - 0.4), (0.02, 0.4, 0.02), m["iron"])
    for i, r in enumerate(("tube_b", "tube_a", "tube_a", "tube_c")):             # and stacked by the tackle door
        b.seen.disc(bl((5.3 + 0.05 * (i % 2), 0.16 + 0.2 * i, LS + 0.75)), 0.5, 0.19, m[r], axis="z", sides=12)
    b.hit((5.3, 0.42, LS + 0.75), (0.9, 0.84, 0.9))
    b.box((9.6, 1.5, 10.9), (0.14, 3.0, 0.14), m["trim"], solid=True)            # the board by the road
    b.box((9.6, 2.5, 10.9), (0.08, 1.0, 1.7), m["sign_panel"])
    b.box((-10.2, 1.0, -9.6), (0.1, 2.0, 0.1), m["wood"], solid=True)            # the washing
    b.box((-10.2, 1.0, 1.4), (0.1, 2.0, 0.1), m["wood"], solid=True)
    b.beam((-10.2, 1.95, -9.6), (-10.2, 1.95, 1.4), 0.02, 0.02, m["iron"])
    for z, w, h, r in ((-8.4, 1.4, 1.2, "cloth"), (-6.8, 0.6, 0.7, "tube_c"), (-5.9, 0.6, 0.8, "cloth_b"), (-4.0, 1.7, 1.2, "cloth"), (-1.2, 0.5, 0.6, "goods_a")):
        b.box((-10.2, 1.95 - h / 2, z), (0.03, h, w), m[r])
    b.box((-10.4, 0.12, 5.4), (2.2, 0.24, 4.4), m["earth"], solid=True)          # beans
    for i in range(4):
        z = 3.9 + i * 1.0
        b.beam((-11.0, 0.2, z), (-10.4, 1.7, z), 0.03, 0.03, m["wood"])
        b.beam((-9.8, 0.2, z), (-10.4, 1.7, z), 0.03, 0.03, m["wood"])
        if i != 2:
            b.seen.lathe(bl((-10.4, 0, z))[:2], [(0.25, 0.45), (0.9, 0.32), (1.5, 0.0)], 5, m["greens"], turn=30)
    for x, z in ((5.4, -7.2), (6.6, -7.0)):
        b.box((x, 0.5, z), (0.8, 1.0, 0.8), m["tin"], solid=True)
        b.box((x, 1.04, z), (0.86, 0.08, 0.86), m["iron"])

    notes = ("Oxgate south side: the Bottom Road stores on a lot of 24 x 24 m. A grocery in rock-faced concrete block with a "
             "blue-shingled gambrel house over it (9.0 m, a long dormer on the east side only) and a tin-roofed lean-to for bait, "
             "tackle and swimming rings, whose 2.4 m sliding loading door is at the side. Step-free 1.5 m doors under the porch, "
             "a 1.1 m door to the tackle shop. The flat is walkable: up the outside stair behind (34 degrees), kitchen and "
             "living room, two bedrooms, a bath, and out on the porch roof. Washing, beans, a tin fish on the ridge. Blank "
             "sign boards (sign_panel).")
    finish(b, notes, (("front", 38, 14), ("back", 212, 18)), (0.0, 4.2, 0.0), zoom=1.0)


if __name__ == "__main__":
    build()
