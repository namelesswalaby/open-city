"""Oxgate north side, the second corner: the barber's (`oxgate_second_corner_barber`).

The oldest of the four corner buildings: a two-storey frame house of painted clapboard,
12 x 12 m, its gable to the street. The corner of the ground floor is cut away under the
upper floor and held up on one turned post, so the barber's door stands back in a porch
on the corner (+X/+Z). A pole by the door. The flat over is reached by a wooden stair up
the east side, a player can climb it, to a door on a landing. A lean-to behind, on one
side only, is the back room, with its own door to the yard.

Game axes (x east, y up, z south), front +Z, zero at the middle of the main block's floor.

    python3 build.py oxgate_second_corner_barber      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_second_corner_barber"
COLOURS = {
    "clapboard": ("#9daf98", 0.9),    # sage paint, gone chalky
    "clapboard_dark": ("#7f917b", 0.9),  # the shadow lines of the boards
    "trim": ("#ece6d6", 0.7),         # corner boards, casings, the post
    "foundation": ("#6f6a62", 0.95),  # rubble stone, under the sills
    "shingle": ("#4f4743", 0.95),     # the roof
    "glass": ("#7f9fa8", 0.2),
    "door": ("#8c2f2a", 0.55),        # the barber's door, red
    "floor": ("#c9c3b2", 0.8),        # chequer tiles, read as one pale grey
    "floor_dark": ("#3c3a38", 0.8),
    "wood": ("#7a5536", 0.7),         # stair, landing, bench
    "plaster": ("#e6e0cf", 0.9),
    "chair": ("#a22c2c", 0.5),        # barber chairs, red leather
    "chrome": ("#c3cad0", 0.25),
    "mirror": ("#a9c0c8", 0.15),
    "pole_red": ("#b8262a", 0.4),
    "pole_white": ("#f2efe8", 0.4),
    "pole_blue": ("#2c4d8c", 0.4),
    "lamp": ("#f6e7b0", 0.3),
    "concrete": ("#939089", 0.95),
    "iron": ("#2a2d30", 0.6),
    "sign_panel": ("#efe8d6", 0.5),
}

X0, X1, Z0, Z1 = -6.0, 6.0, -5.0, 7.0
T = 0.22                              # frame walls
NX, NZ = 3.6, 4.6                     # the porch notch: x from NX to X1, z from NZ to Z1
FL = [0.0, 3.6, 6.6]                  # ground, upper floor, eaves
RISE = 3.3                            # the gable
RUN = 1.45                            # metres of run per metre of rise (35 degrees)


def window(b, along, at, out, mid, sill, head, w, m, bars=1):
    """Glass in a gap, a white casing round it, something solid in it."""
    h, y = head - sill, (sill + head) / 2
    if along == "x":
        b.box((mid, y, at), (w, h, 0.05), m["glass"])
        b.hit((mid, y, at), (w, h, 0.1))
        b.box((mid, sill - 0.05, at + out * 0.13), (w + 0.3, 0.1, 0.12), m["trim"])
        b.box((mid, head + 0.08, at + out * 0.12), (w + 0.3, 0.16, 0.08), m["trim"])
        for s in (-1, 1):
            b.box((mid + s * (w / 2 + 0.06), y, at + out * 0.12), (0.12, h, 0.06), m["trim"])
        for i in range(bars):
            b.box((mid, sill + h * (i + 1) / (bars + 1), at + out * 0.04), (w, 0.05, 0.04), m["trim"])
    else:
        b.box((at, y, mid), (0.05, h, w), m["glass"])
        b.hit((at, y, mid), (0.1, h, w))
        b.box((at + out * 0.13, sill - 0.05, mid), (0.12, 0.1, w + 0.3), m["trim"])
        b.box((at + out * 0.12, head + 0.08, mid), (0.08, 0.16, w + 0.3), m["trim"])
        for s in (-1, 1):
            b.box((at + out * 0.12, y, mid + s * (w / 2 + 0.06)), (0.06, h, 0.12), m["trim"])
        for i in range(bars):
            b.box((at + out * 0.04, sill + h * (i + 1) / (bars + 1), mid), (0.04, 0.05, w), m["trim"])


def boards(b, along, at, out, a, c, y0, y1, m, gaps=()):
    """Shadow lines of clapboard every 0.45 m, broken where the windows and doors are."""
    y = y0 + 0.4
    while y < y1 - 0.1:
        spans = [(a, c)]
        for mid, w, s, h in gaps:
            if s - 0.1 <= y <= h + 0.2:
                nxt = []
                for p, q in spans:
                    l, r = mid - w / 2 - 0.2, mid + w / 2 + 0.2
                    if r <= p or l >= q:
                        nxt.append((p, q))
                    else:
                        if l > p:
                            nxt.append((p, l))
                        if r < q:
                            nxt.append((r, q))
                spans = nxt
        for p, q in spans:
            if q - p > 0.3:
                if along == "x":
                    b.box(((p + q) / 2, y, at + out * 0.125), (q - p, 0.04, 0.03), m["clapboard_dark"])
                else:
                    b.box((at + out * 0.125, y, (p + q) / 2), (0.03, 0.04, q - p), m["clapboard_dark"])
        y += 0.9


def stair_z(b, x0, x1, z_start, y0, y1, m, sign=1):
    """A flight climbing along z (sign +1: towards +z), drawn as treads, solid as one ramp."""
    rise = y1 - y0
    run = rise * RUN
    n = max(2, round(rise / 0.19))
    for i in range(n):
        za = z_start + sign * run * i / n
        zb = z_start + sign * run * (i + 1) / n
        top = y0 + rise * (i + 1) / n
        b.box(((x0 + x1) / 2, top - 0.03, (za + zb) / 2), (x1 - x0, 0.06, abs(zb - za) + 0.04), m["wood"])
    z_end = z_start + sign * run
    for xs in (x0 + 0.04, x1 - 0.04):                      # the two strings
        b.beam((xs, y0 + 0.1, z_start), (xs, y1 - 0.05, z_end), 0.08, 0.3, m["wood"])
    outline = [(x0, z_start), (x1, z_start), (x1, z_end), (x0, z_end)]
    if sign < 0:
        outline = outline[::-1]
    tops = [y0, y0, y1, y1] if sign > 0 else [y1, y1, y0, y0]
    b.slab(outline if sign > 0 else [(x0, z_end), (x1, z_end), (x1, z_start), (x0, z_start)], y0 - 0.2, y1, m["wood"],
           solid=True, seen=False, top_y=tops, bottom_y=[t - 0.2 for t in tops])
    return z_end


def rail(b, a, c, y0, y1, m, posts=True):
    """A handrail from (x, z, y) a to c, 0.95 m over the walking line, solid to 1.0 m."""
    b.beam((a[0], y0 + 0.95, a[1]), (c[0], y1 + 0.95, c[1]), 0.07, 0.07, m["trim"])
    n = max(1, int(math.dist(a, c) / 1.0))
    for i in range(n + 1):
        t = i / n
        x, z, y = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, y0 + (y1 - y0) * t
        b.box((x, y + 0.47, z), (0.07, 0.95, 0.07), m["trim"])
    b.beam((a[0], y0 + 0.5, a[1]), (c[0], y1 + 0.5, c[1]), 0.08, 1.0, m["trim"], solid=True, seen=False)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["clapboard"]

    # --- floors: the shop and the back room, the porch boards, the yard ---
    b.slab([(X0, Z0), (X1, Z0), (X1, NZ), (NX, NZ), (NX, Z1), (X0, Z1)], 0.0, 0.05, m["floor"])
    b.box((-3.5, 0.025, -7.0), (5.0, 0.05, 4.0), m["floor_dark"])                 # back room
    b.box(((NX + X1) / 2, 0.03, (NZ + Z1) / 2), (X1 - NX, 0.06, Z1 - NZ), m["wood"])  # porch boards
    b.hit((-0.5, 0.02, -1.0), (13.5, 0.04, 17.0))
    b.box((2.5, 0.02, -7.4), (7.0, 0.04, 4.8), m["concrete"])                     # yard
    for x, z, sx, sz in ((X0, (Z0 + Z1) / 2, 0.3, Z1 - Z0), (0.0, Z0, X1 - X0, 0.3), (X1, (Z0 + NZ) / 2, 0.3, NZ - Z0), (-2.4, Z1, 7.2, 0.3)):
        b.box((x, -0.6, z), (sx, 1.3, sz), m["foundation"])
    b.box((-3.5, -0.6, -9.0), (5.0, 1.3, 0.3), m["foundation"])

    # --- the ground floor walls ---
    fz = Z1 - T / 2
    shop = (-1.2, 7.6, 0.75, 2.9)                       # the big window: middle, width, sill, head
    b.wall("x", fz, X0, NX, FL[1], m["clapboard"], gaps=[shop], thick=T)
    window(b, "x", fz, 1, shop[0], shop[2], shop[3], shop[1], m, bars=0)
    for px in (-3.8, 1.4):
        b.box((px, 1.82, Z1 + 0.03), (0.1, 2.15, 0.08), m["trim"])
    b.box((-1.2, 3.25, Z1 + 0.06), (6.4, 0.55, 0.05), m["sign_panel"])           # the barber's board
    b.box((-1.2, 3.25, Z1 + 0.03), (6.7, 0.7, 0.05), m["trim"])
    # the porch walls: the door faces the corner on the south, a window on the west face
    b.wall("x", NZ - T / 2, NX, X1, FL[1], m["clapboard"], gaps=[(4.75, 1.3, 0.0, 2.35)], thick=T)
    b.box((4.15, 1.17, NZ + 0.32), (0.05, 2.3, 0.6), m["door"])                    # the door, open out
    b.box((4.75, 2.6, NZ + 0.05), (1.2, 0.4, 0.05), m["glass"])                    # transom
    b.wall("z", NX + T / 2, NZ, Z1, FL[1], m["clapboard"], gaps=[(5.8, 1.4, 0.9, 2.6)], thick=T)
    window(b, "z", NX + T / 2, 1, 5.8, 0.9, 2.6, 1.4, m)
    # the post, turned, at the corner, under the upper floor
    b.seen.lathe(bl((X1 - 0.2, 0.0, Z1 - 0.2))[:2], [(0.0, 0.16), (0.3, 0.16), (0.35, 0.11), (1.2, 0.1), (1.35, 0.14), (1.45, 0.1),
                                                   (3.2, 0.1), (3.35, 0.15), (3.45, 0.15)], 8, m["trim"])
    b.hit((X1 - 0.2, FL[1] / 2, Z1 - 0.2), (0.3, FL[1], 0.3))
    # the barber's pole by the door, on a bracket
    pole = [(1.4 + 0.14 * i, 0.07) for i in range(8)]
    b.seen.lathe(bl((NX + 0.25, 0.0, NZ + 0.4))[:2], [(1.25, 0.0), (1.3, 0.1)] + pole + [(2.6, 0.1), (2.7, 0.0)], 8,
                 [m["chrome"], m["chrome"]] + [m[("pole_red", "pole_white", "pole_blue", "pole_white")[i % 4]] for i in range(7)] + [m["chrome"], m["chrome"]])
    b.box((NX + 0.13, 2.0, NZ + 0.4), (0.14, 0.06, 0.06), m["chrome"])
    # the east wall: two windows on the shop, a blank stretch where the stair runs
    ex = X1 - T / 2
    b.wall("z", ex, Z0, NZ, FL[1], m["clapboard"], gaps=[(2.6, 1.0, 0.9, 2.5)], thick=T)
    window(b, "z", ex, 1, 2.6, 0.9, 2.5, 1.0, m)
    # west wall: the mirror wall inside, one high window
    wx = X0 + T / 2
    b.wall("z", wx, Z0, Z1, FL[1], m["clapboard"], gaps=[(-3.4, 1.1, 1.9, 2.8)], thick=T)
    window(b, "z", wx, -1, -3.4, 1.9, 2.8, 1.1, m, bars=0)
    # the back wall: into the back room, and a window on the yard
    bz = Z0 + T / 2
    b.wall("x", bz, X0, X1, FL[1], m["clapboard"], gaps=[(-2.6, 1.0, 0.0, 2.2), (3.4, 1.0, 0.9, 2.4)], thick=T)
    window(b, "x", bz, -1, 3.4, 0.9, 2.4, 1.0, m)

    # --- the lean-to behind, on the west half: shed roof, its own door to the yard ---
    lz0 = -9.0
    b.wall("z", X0 + T / 2, lz0, Z0, 2.5, m["clapboard"], thick=T)
    b.wall("x", lz0 + T / 2, X0, -1.0, 2.5, m["clapboard"], gaps=[(-2.2, 1.1, 0.0, 2.2)], thick=T)
    b.wall("z", -1.0 - T / 2, lz0, Z0, 2.5, m["clapboard"], gaps=[(-7.0, 0.8, 1.2, 2.1)], thick=T)
    for xg in (X0 + T / 2, -1.0 - T / 2):                    # the sloping tops of the side walls
        b.seen.plate(xg, [(-lz0, 2.45), (-Z0, 2.45), (-Z0, 3.2)], T, m["clapboard"])
    window(b, "z", -1.0 - T / 2, 1, -7.0, 1.2, 2.1, 0.8, m, bars=0)
    b.box((-2.2, 1.1, lz0 - 0.03), (1.0, 2.15, 0.05), m["door"])                  # closed; it opens in
    b.hit((-2.2, 1.1, lz0 + 0.1), (1.1, 2.2, 0.2))
    b.slab([(X0 - 0.3, lz0 - 0.45), (-0.7, lz0 - 0.45), (-0.7, Z0), (X0 - 0.3, Z0)], 2.5, 2.62, m["shingle"], solid=True,
           top_y=[2.62, 2.62, 3.32, 3.32], bottom_y=[2.5, 2.5, 3.2, 3.2])
    b.box((-3.5, 0.8, -8.4), (3.0, 1.6, 0.7), m["wood"], solid=True)            # shelves of towels
    b.box((-1.6, 0.45, -6.0), (0.6, 0.9, 0.6), m["chrome"], solid=True)          # the hot water tank

    # --- the upper floor: overhangs the porch, the flat's door off the landing ---
    b.box((0.0, FL[1] - 0.12, 1.0), (X1 - X0 - 2 * T, 0.24, Z1 - Z0 - 2 * T), m["wood"], solid=True)
    b.box(((NX + X1) / 2, FL[1] - 0.27, (NZ + Z1) / 2), (X1 - NX, 0.06, Z1 - NZ), m["trim"])    # porch ceiling
    up = FL[1]
    front_up = [(-3.9, 1.0, up + 0.9, up + 2.4), (-0.6, 1.0, up + 0.9, up + 2.4), (2.0, 0.7, up + 1.2, up + 2.2), (4.7, 1.0, up + 0.9, up + 2.4)]
    b.wall("x", fz, X0, X1, FL[2], m["clapboard"], gaps=front_up, bottom=up, thick=T)
    for g in front_up:
        window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m)
    boards(b, "x", fz, 1, X0, X1, up, FL[2], m, front_up)
    side_up = [(-2.8, 1.0, up + 0.9, up + 2.4), (3.8, 1.0, up + 0.9, up + 2.4)]
    door_up = (1.3, 1.0, up, up + 2.2)
    b.wall("z", ex, Z0, Z1, FL[2], m["clapboard"], gaps=side_up + [door_up], bottom=up, thick=T)
    for g in side_up:
        window(b, "z", ex, 1, g[0], g[2], g[3], g[1], m)
    boards(b, "z", ex, 1, Z0, Z1, up, FL[2], m, side_up + [door_up])
    b.box((ex + 0.13, up + 2.32, 1.3), (0.1, 0.16, 1.3), m["trim"])
    west_up = [(4.6, 1.0, up + 0.9, up + 2.4), (0.4, 1.4, up + 0.9, up + 2.4), (-3.9, 0.7, up + 1.3, up + 2.2)]
    b.wall("z", wx, Z0, Z1, FL[2], m["clapboard"], gaps=west_up, bottom=up, thick=T)
    for g in west_up:
        window(b, "z", wx, -1, g[0], g[2], g[3], g[1], m, bars=1 if g[1] < 1.2 else 2)
    boards(b, "z", wx, -1, Z0, Z1, 0.0, FL[2], m, west_up + [(-3.4, 1.1, 1.9, 2.8)])
    back_up = [(-4.2, 1.0, up + 0.9, up + 2.4), (1.0, 0.6, up + 1.4, up + 2.2)]
    b.wall("x", bz, X0, X1, FL[2], m["clapboard"], gaps=back_up, bottom=up, thick=T)
    for g in back_up:
        window(b, "x", bz, -1, g[0], g[2], g[3], g[1], m, bars=1)
    # inside the flat: a kitchen wall with a doorway, a lamp
    b.wall("x", -0.8, X0 + T, X1 - T, up + 2.7, m["plaster"], gaps=[(2.6, 0.9, up, up + 2.1)], bottom=up, thick=0.1)
    b.box((-2.0, up + 2.6, 3.0), (0.4, 0.06, 0.4), m["lamp"])
    b.box((-4.8, up + 0.45, -3.6), (1.6, 0.9, 0.6), m["wood"], solid=True)       # kitchen dresser
    # corner boards, a band between the floors, the frieze under the eaves
    for x, z, y0, y1 in ((X0, Z1, 0.0, FL[2]), (X1, Z0, 0.0, FL[2]), (X0, Z0, 0.0, FL[2]), (X1, Z1, FL[1], FL[2]),
                         (NX, Z1, 0.0, FL[1]), (X1, NZ, 0.0, FL[1])):
        b.box((x, (y0 + y1) / 2, z), (0.26, y1 - y0, 0.26), m["trim"])
    for x, z, sx, sz in ((0.0, Z1, X1 - X0 + 0.1, 0.3), (0.0, Z0, X1 - X0 + 0.1, 0.3), (X0, 1.0, 0.3, Z1 - Z0 + 0.1), (X1, 1.0, 0.3, Z1 - Z0 + 0.1)):
        b.box((x, FL[1] + 0.02, z), (sx, 0.2, sz), m["trim"])
        b.box((x, FL[2] - 0.18, z), (sx, 0.36, sz), m["trim"])

    # --- the roof: gable to the street, ridge along z, a chimney off-centre to the west ---
    b.gable((0.0, FL[2], 1.0), (X1 - X0 + 0.9, Z1 - Z0 + 0.7), RISE, m["shingle"], ridge="z", ends=m["clapboard"])
    b.box((0.0, FL[2] + 0.02, 1.0), (X1 - X0 - 0.1, 0.04, Z1 - Z0 - 0.1), m["plaster"])  # the attic floor, from below
    gz = 1.0 + (Z1 - Z0 + 0.7) / 2                                              # the gable's face
    b.box((0.0, FL[2] + 1.1, gz + 0.04), (0.8, 1.0, 0.05), m["glass"])            # attic window in the gable
    b.box((0.0, FL[2] + 1.1, gz + 0.02), (1.0, 1.2, 0.04), m["trim"])
    b.box((-2.1, FL[2] + 2.3, -2.4), (0.7, 3.6, 0.6), m["foundation"])           # chimney
    b.box((-2.1, FL[2] + 4.15, -2.4), (0.8, 0.12, 0.7), m["concrete"])

    # --- the stair up the east side to the flat's landing ---
    sx0, sx1 = X1 + 0.15, X1 + 1.25
    z_land = stair_z(b, sx0, sx1, -4.6, 0.0, up, m, sign=1)
    b.box(((sx0 + sx1) / 2, up - 0.08, (z_land + 2.0) / 2), (sx1 - sx0 + 0.1, 0.16, 2.0 - z_land), m["wood"], solid=True)
    for z in (z_land + 0.1, 1.9):
        b.box((sx1 - 0.06, up / 2, z), (0.14, up, 0.14), m["wood"])
    b.box((sx1 - 0.06, (up - 1.5) / 2, -2.0), (0.12, up - 1.5, 0.12), m["wood"])
    rail(b, (sx1 - 0.03, -4.6), (sx1 - 0.03, z_land), 0.0, up, m)
    rail(b, (sx1 - 0.03, z_land), (sx1 - 0.03, 2.0), up, up, m)
    rail(b, (sx1 - 0.03, 2.0), (X1 + 0.12, 2.0), up, up, m)
    b.slab([(X1, z_land - 0.3), (X1 + 1.6, z_land - 0.3), (X1 + 1.6, 2.3), (X1, 2.3)], up + 2.6, up + 2.68, m["shingle"],
           top_y=[up + 2.9, up + 2.58, up + 2.58, up + 2.9], bottom_y=[up + 2.82, up + 2.5, up + 2.5, up + 2.82])

    # --- inside the shop: two chairs, the mirror wall, a bench under the window, a coat stand ---
    b.box((X0 + T + 0.03, 1.5, 0.4), (0.04, 1.2, 6.0), m["mirror"])
    b.box((X0 + T + 0.25, 0.9, 0.4), (0.5, 0.08, 6.0), m["wood"])
    b.hit((X0 + T + 0.25, 0.45, 0.4), (0.5, 0.9, 6.0))
    for z in (-1.2, 1.9):
        b.box((-4.4, 0.08, z), (0.7, 0.16, 0.7), m["chrome"])
        b.box((-4.4, 0.4, z), (0.16, 0.5, 0.16), m["chrome"])
        b.box((-4.4, 0.75, z), (0.7, 0.22, 0.7), m["chair"])
        b.box((-4.05, 1.25, z), (0.14, 0.85, 0.66), m["chair"])
        b.box((-4.4, 0.95, z - 0.36), (0.6, 0.06, 0.08), m["chrome"])
        b.box((-4.4, 0.95, z + 0.36), (0.6, 0.06, 0.08), m["chrome"])
        b.hit((-4.4, 0.6, z), (0.9, 1.2, 0.9))
    b.box((-0.6, 0.45, Z1 - 0.6), (4.5, 0.12, 0.5), m["wood"])                    # bench under the window
    b.box((-0.6, 0.2, Z1 - 0.6), (4.3, 0.4, 0.06), m["wood"])
    b.hit((-0.6, 0.25, Z1 - 0.6), (4.5, 0.5, 0.5))
    b.box((2.4, 0.9, -2.6), (0.08, 1.8, 0.08), m["wood"])                          # coat stand
    for z, w in ((-0.5, 0.5), (2.2, 0.5)):
        b.box((-1.5, FL[1] - 0.35, z), (w, 0.08, w), m["lamp"])

    notes = ("Oxgate north side, the second corner: the barber's. Two-storey painted clapboard frame building, "
             "12 x 12 m, gable to the street, ridge 9.9 m. The ground floor's +X/+Z corner is cut away under the "
             "upper floor and held on one turned post: the barber's 1.3 m step-free door stands back in that "
             "porch, a striped pole by it. Shop with two red chairs, the mirror wall, a waiting bench. A lean-to "
             "back room on the west half only, with its own yard door. The flat over is reached by an outside "
             "wooden stair up the east side (drawn as treads, solid as a 35-degree ramp) to a covered landing "
             "and a 1.0 m door. Blank sign board (sign_panel).")
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview(NAME, record["size_m"], shots=(("front", 35, 14), ("back", 215, 14)), middle=bl((0.3, 4.0, -0.5)))


if __name__ == "__main__":
    build()
