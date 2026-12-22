"""Oxgate north side, the second corner: the grocer's (`oxgate_second_corner_grocer`).

Where Station Street meets Corner Street, the tallest of the four corner buildings: three
storeys of buff brick, 20 x 16 m. The grocer rents the ground floor and has his door on
the corner (the -X/+Z corner, cut off at 45 degrees); two flats a floor over it, reached by
their own street door at the +X end of the front and a stair a player can climb. Behind: a
yard door for the van, the bins, an iron fire escape.

Game axes (x east, y up, z south), front +Z, zero at the middle of the ground floor.
Built from a list of measurements; nothing is mirrored: windows are spaced unevenly, the
bay window is on the side street only, the corner parapet stands up on one side.

    python3 build.py oxgate_second_corner_grocer      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_second_corner_grocer"
COLOURS = {
    "brick": ("#b39260", 0.9),        # buff brick, darkened by eighty years of the works' smoke
    "brick_dark": ("#7d5f3c", 0.9),   # soldier courses and the base
    "limestone": ("#cdc5b2", 0.85),   # sills, lintels, coping, the date stone
    "trim": ("#2e4b3c", 0.5),         # the grocer's green: shopfront frames, doors
    "awning": ("#9a3b2c", 0.8),       # a faded red canvas awning
    "glass": ("#7f9fa8", 0.2),
    "door": ("#5a3a26", 0.6),         # the flats' street door, varnished
    "floor": ("#a59a80", 0.8),        # worn linoleum in the shop
    "plaster": ("#e3dccb", 0.9),      # inside walls
    "wood": ("#7a5536", 0.7),         # stairs, counter, crates
    "roof": ("#4f5357", 0.95),
    "iron": ("#2a2d30", 0.6),
    "concrete": ("#939089", 0.95),
    "shelf": ("#c9c4b8", 0.6),
    "goods_a": ("#c2a13a", 0.7),
    "goods_b": ("#3f6e9a", 0.7),
    "goods_c": ("#a8433a", 0.7),
    "produce": ("#6d9a3c", 0.8),
    "lamp": ("#f6e7b0", 0.3),
    "sign_panel": ("#efe8d6", 0.5),
}

X0, X1, Z0, Z1 = -10.0, 10.0, -8.0, 8.0
T = 0.3                               # wall thickness
CH = 3.0                              # the corner cut, -X/+Z
FL = [0.0, 4.2, 7.4, 10.6]            # floor levels; 10.6 is the roof
PAR = 11.3                            # parapet top
SX0, SX1 = 8.4, 9.65                  # the stair strip, against the east wall
SZ0 = 6.4                             # every flight starts here and climbs towards -z
RUN = 1.45                            # metres of run per metre of rise (35 degrees)


def rot_box(b, c, s, deg, mat, solid=False):
    """A box turned `deg` about the vertical: centre (x, y, z), size (along, up, across)."""
    r = math.radians(deg)
    ca, sa = math.cos(r), math.sin(r)
    hx, hz = s[0] / 2, s[2] / 2
    pts = [(c[0] + lx * ca - lz * sa, c[2] + lx * sa + lz * ca) for lx, lz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz))]
    b.slab(pts, c[1] - s[1] / 2, c[1] + s[1] / 2, mat, solid=solid)


def window(b, along, at, out, mid, sill, head, w, m, frame="trim", bars=1):
    """Glass in a wall gap, a limestone sill and lintel outside, something solid in it."""
    h = head - sill
    y = (sill + head) / 2
    if along == "x":
        b.box((mid, y, at), (w, h, 0.06), m["glass"])
        b.hit((mid, y, at), (w, h, 0.1))
        b.box((mid, sill - 0.06, at + out * 0.2), (w + 0.2, 0.12, 0.2), m["limestone"])
        b.box((mid, head + 0.12, at + out * 0.16), (w + 0.3, 0.24, 0.12), m["limestone"])
        b.box((mid, y, at + out * 0.05), (w, 0.06, 0.05), m[frame])
        for i in range(bars):
            b.box((mid - w / 2 + w * (i + 1) / (bars + 1), y, at + out * 0.05), (0.05, h, 0.05), m[frame])
    else:
        b.box((at, y, mid), (0.06, h, w), m["glass"])
        b.hit((at, y, mid), (0.1, h, w))
        b.box((at + out * 0.2, sill - 0.06, mid), (0.2, 0.12, w + 0.2), m["limestone"])
        b.box((at + out * 0.16, head + 0.12, mid), (0.12, 0.24, w + 0.3), m["limestone"])
        b.box((at + out * 0.05, y, mid), (0.05, 0.06, w), m[frame])
        for i in range(bars):
            b.box((at + out * 0.05, y, mid - w / 2 + w * (i + 1) / (bars + 1)), (0.05, h, 0.05), m[frame])


def stair(b, x0, x1, z_start, y0, y1, m):
    """A flight climbing towards -z: drawn as steps, solid as one ramp (35 degrees)."""
    rise = y1 - y0
    run = rise * RUN
    n = max(2, round(rise / 0.18))
    for i in range(n):
        za = z_start - run * i / n
        zb = z_start - run * (i + 1) / n
        top = y0 + rise * (i + 1) / n
        b.box(((x0 + x1) / 2, top - 0.09, (za + zb) / 2), (x1 - x0, 0.18, za - zb), m["wood"])
    # underside, so the flight reads from below
    b.beam(((x0 + x1) / 2, y0 - 0.1, z_start), ((x0 + x1) / 2, y1 - 0.25, z_start - run), x1 - x0, 0.14, m["plaster"])
    outline = [(x0, z_start), (x1, z_start), (x1, z_start - run), (x0, z_start - run)]
    b.slab(outline, y0 - 0.2, y1, m["wood"], solid=True, seen=False,
           top_y=[y0, y0, y1, y1], bottom_y=[y0 - 0.2, y0 - 0.2, y1 - 0.2, y1 - 0.2])
    return z_start - run


def floor_with_hole(b, y, hole, m, mat="wood"):
    """An upper floor 0.24 thick over the whole plan, less the stair hole (hx0, hx1, hz0, hz1)."""
    hx0, hx1, hz0, hz1 = hole
    x0, x1, z0, z1 = X0 + T, X1 - T, Z0 + T, Z1 - T
    pieces = [(x0, hx0, z0, z1), (hx1, x1, z0, z1), (hx0, hx1, z0, hz0), (hx0, hx1, hz1, z1)]
    for a, c, d, e in pieces:
        if c - a > 0.01 and e - d > 0.01:
            # the corner cut: trim the plan's -X/+Z corner off the floor
            if a < X0 + CH and e > Z1 - CH:
                pts = [(a, d), (c, d), (c, e), (X0 + CH - 0.2, e), (a, Z1 - CH + 0.2)] if c > X0 + CH else [(a, d), (c, d), (c, Z1 - CH + (c - X0)), (a, Z1 - CH + 0.2)]
                b.slab(pts, y - 0.24, y, m[mat], solid=True)
            else:
                b.box(((a + c) / 2, y - 0.12, (d + e) / 2), (c - a, 0.24, e - d), m[mat], solid=True)


def rail(b, a, c, y, m):
    """A solid rail 1.0 m high between two (x, z) points on a floor at y."""
    b.beam((a[0], y + 1.0, a[1]), (c[0], y + 1.0, c[1]), 0.08, 0.08, m["iron"])
    n = max(2, int(math.dist(a, c) / 0.9))
    for i in range(n + 1):
        t = i / n
        x, z = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
        b.box((x, y + 0.5, z), (0.05, 1.0, 0.05), m["iron"])
    b.beam((a[0], y + 0.5, a[1]), (c[0], y + 0.5, c[1]), 0.1, 1.0, m["iron"], solid=True, seen=False)


def ring(b, y0, y1, out, mat):
    """A band round the outside of the walls (coping, a string course): boxes, not a lid."""
    h, y = y1 - y0, (y0 + y1) / 2
    w = T + 2 * out
    b.box(((X0 + CH + X1) / 2, y, Z1 - T / 2), (X1 - X0 - CH + out, h, w), mat)
    b.box((0.0, y, Z0 + T / 2), (X1 - X0 + 2 * out, h, w), mat)
    b.box((X1 - T / 2, y, 0.0), (w, h, Z1 - Z0 + 2 * out), mat)
    b.box((X0 + T / 2, y, (Z0 + Z1 - CH) / 2), (w, h, Z1 - Z0 - CH + out), mat)
    ic = T / 2 / math.sqrt(2)
    rot_box(b, (X0 + CH / 2 + ic, y, Z1 - CH / 2 - ic), (CH * math.sqrt(2) + out, h, w), 45.0, mat)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- the ground: shop floor, the flats' hall, a pavement apron at the corner, the yard ---
    plan = [(X0, Z0), (X1, Z0), (X1, Z1), (X0 + CH, Z1), (X0, Z1 - CH)]
    b.slab(plan, 0.0, 0.04, m["floor"])
    b.hit((0.0, 0.02, 0.0), (X1 - X0 + 1.0, 0.04, Z1 - Z0 + 1.0))
    b.slab([(X0 - 0.6, Z1 - CH - 0.6), (X0, Z1 - CH), (X0 + CH, Z1), (X0 + CH + 0.6, Z1 + 0.6), (X0 - 0.6, Z1 + 0.6)], 0.0, 0.035, m["concrete"])
    b.box((-1.5, 0.02, Z0 - 2.2), (12.0, 0.04, 4.4), m["concrete"])          # the yard
    b.box((X0 - 0.1, -0.8, 0.0), (0.1, 1.6, Z1 - Z0), m["brick_dark"])         # footing, for a slope
    b.box((0.0, -0.8, Z0 - 0.05), (X1 - X0, 1.6, 0.1), m["brick_dark"])
    b.box((X1 + 0.05, -0.8, 0.0), (0.1, 1.6, Z1 - Z0), m["brick_dark"])

    # --- the front (+Z): the shop window, then brick, then the flats' door ---
    fz = Z1 - T / 2
    b.wall("x", fz, X0 + CH, -6.4, FL[1], m["brick"], thick=T)                  # pier by the corner
    b.box((-0.4, 0.45, fz), (12.0, 0.9, T), m["trim"], solid=True)               # bulkhead under the glass
    b.box((-0.4, 2.0, fz), (11.9, 2.2, 0.08), m["glass"])
    b.hit((-0.4, 2.0, fz), (12.0, 2.2, 0.12))
    b.box((-0.4, 3.62, fz), (12.0, 1.05, T), m["trim"], solid=True)              # the fascia
    for px in (-6.2, -3.3, -0.7, 2.6, 5.4):
        b.box((px, 1.95, Z1 + 0.02), (0.14, 3.9, 0.16), m["trim"])
    b.box((-0.4, 3.62, Z1 + 0.1), (7.2, 0.55, 0.04), m["sign_panel"])           # the grocer's board
    b.wall("x", fz, 5.6, X1, FL[1], m["brick"], gaps=[(7.45, 1.3, 0.0, 2.45)], thick=T)
    b.box((7.45, 2.56, Z1 + 0.04), (1.6, 0.22, 0.14), m["limestone"])
    b.box((7.45, 2.95, Z1 + 0.02), (1.1, 0.5, 0.06), m["glass"])                 # fanlight
    b.box((6.86, 1.2, Z1 + 0.25), (0.06, 2.4, 0.5), m["door"])                    # the flats' door, open
    b.box((7.45, 4.0, Z1 + 0.06), (0.9, 0.36, 0.06), m["sign_panel"])            # the house number board
    # awning over the shop window only, a little further over the corner end
    b.beam((-6.9, 3.2, Z1 + 0.05), (-6.9, 2.55, Z1 + 1.75), 0.06, 0.06, m["iron"])
    b.slab([(-7.0, Z1 + 0.05), (5.9, Z1 + 0.05), (5.9, Z1 + 1.55), (-7.0, Z1 + 1.8)], 2.6, 2.66, m["awning"],
           top_y=[3.25, 3.25, 2.66, 2.66], bottom_y=[3.19, 3.19, 2.6, 2.6])
    b.box((-0.55, 2.42, Z1 + 1.66), (12.9, 0.36, 0.04), m["awning"])

    # --- the corner (-X/+Z), cut at 45 degrees, the grocer's door in it ---
    cx, cz = X0 + CH / 2, Z1 - CH / 2               # on the line of the cut
    ic = T / 2 / math.sqrt(2)
    wcx, wcz = cx + ic, cz - ic                      # the wall's middle, just inside it
    for off in (-1.42, 1.42):
        px, pz = wcx + off * math.cos(math.radians(45)), wcz + off * math.sin(math.radians(45))
        rot_box(b, (px, FL[1] / 2, pz), (1.3, FL[1], T), 45.0, m["brick"], solid=True)
    rot_box(b, (wcx, 3.3, wcz), (1.7, 1.8, T), 45.0, m["brick"], solid=True)      # over the door
    rot_box(b, (cx, 2.55, cz), (1.8, 0.14, T + 0.1), 45.0, m["trim"])
    rot_box(b, (cx + 0.55, 1.2, cz - 0.95), (0.06, 2.35, 0.9), 45.0, m["trim"])  # door leaf, open in
    rot_box(b, (cx, 0.02, cz), (1.6, 0.04, T + 0.2), 45.0, m["limestone"])       # threshold, flush
    rot_box(b, (wcx, (FL[1] + PAR) / 2, wcz), (4.25, PAR - FL[1], T), 45.0, m["brick"], solid=True)  # upper corner
    for y in (5.8, 9.0):
        rot_box(b, (cx - 0.02, y, cz + 0.02), (1.1, 1.6, 0.06), 45.0, m["glass"])
        rot_box(b, (cx - 0.24, y + 0.92, cz + 0.24), (1.4, 0.24, 0.14), 45.0, m["limestone"])
    # raised corner parapet with the date stone; it stands up off-centre, towards the side street
    rot_box(b, (cx - 0.3, PAR + 0.65, cz + 0.3), (3.6, 1.3, 0.36), 45.0, m["brick"])
    rot_box(b, (cx - 0.36, PAR + 1.36, cz + 0.36), (3.9, 0.14, 0.5), 45.0, m["limestone"])
    rot_box(b, (cx - 0.52, PAR + 0.5, cz + 0.52), (1.3, 0.6, 0.06), 45.0, m["limestone"])

    # --- the side street (-X): two shop windows, then brick; a bay window over ---
    wx = X0 + T / 2
    b.wall("z", wx, Z0, Z1 - CH, FL[1], m["brick"], gaps=[(1.4, 2.6, 0.9, 3.0), (-2.4, 1.6, 0.9, 3.0)], thick=T)
    window(b, "z", wx, -1, 1.4, 0.9, 3.0, 2.6, m, bars=2)
    window(b, "z", wx, -1, -2.4, 0.9, 3.0, 1.6, m)
    b.box((X0 - 0.06, 3.45, 0.6), (0.04, 0.5, 4.4), m["sign_panel"])
    upper_gaps_w = [(2.6, 1.1, 5.0, 6.7), (-5.9, 1.0, 5.0, 6.6), (2.6, 1.1, 8.2, 9.9), (-5.9, 1.0, 8.2, 9.8)]
    b.wall("z", wx, Z0, Z1 - CH, PAR, m["brick"], gaps=upper_gaps_w + [(-1.4, 2.6, 4.7, 7.0), (-1.4, 2.6, 7.9, 10.2)], bottom=FL[1], thick=T)
    for g in upper_gaps_w:
        window(b, "z", wx, -1, g[0], g[2], g[3], g[1], m)
    # the bay: two storeys, 0.75 out, a lead-grey cap
    for y0 in (FL[1], FL[2]):
        b.box((X0 - 0.4, y0 + 0.35, -1.4), (0.8, 0.3, 3.0), m["limestone"])
        b.box((X0 - 0.42, y0 + 1.75, -1.4), (0.1, 2.3, 2.6), m["glass"])
        for zz in (-2.6, -1.4, -0.2):
            b.box((X0 - 0.42, y0 + 1.75, zz), (0.16, 2.3, 0.14), m["trim"])
        b.box((X0 - 0.4, y0 + 3.05, -1.4), (0.8, 0.3, 3.0), m["brick"])
        for zs in (-2.85, 0.05):
            b.box((X0 - 0.4, y0 + 1.75, zs), (0.8, 2.3, 0.1), m["trim"])
    b.box((X0 - 0.42, FL[3] - 0.05, -1.4), (0.94, 0.18, 3.2), m["roof"])
    b.hit((X0 - 0.4, (FL[1] + FL[3]) / 2, -1.4), (0.8, FL[3] - FL[1], 3.0))

    # --- the east wall (+X): the stair against it, two small windows to light it ---
    ex = X1 - T / 2
    b.wall("z", ex, Z0, Z1, PAR, m["brick"], gaps=[(4.0, 0.8, 5.6, 6.8), (2.4, 0.8, 8.8, 10.0), (-5.2, 1.0, 5.0, 6.6)], thick=T)
    window(b, "z", ex, 1, 4.0, 5.6, 6.8, 0.8, m, bars=0)
    window(b, "z", ex, 1, 2.4, 8.8, 10.0, 0.8, m, bars=0)
    window(b, "z", ex, 1, -5.2, 5.0, 6.6, 1.0, m)
    b.box((X1 + 0.03, 6.5, 0.0), (0.04, 3.2, 6.0), m["brick_dark"])            # a ghost of an old painted sign

    # --- the back (-Z): the van door, the flats' back door, windows over, a fire escape ---
    bz = Z0 + T / 2
    back_gaps = [(-3.0, 2.6, 0.0, 2.8), (7.4, 1.2, 0.0, 2.3), (2.3, 1.2, 1.3, 2.7)]
    up_back = [(-7.6, 1.0, 5.0, 6.6), (-4.6, 1.2, 4.6, 6.9), (-1.0, 1.0, 5.0, 6.6), (4.4, 1.0, 5.0, 6.6),
               (-7.6, 1.0, 8.2, 9.8), (-4.6, 1.2, 7.8, 10.1), (0.2, 1.0, 8.2, 9.8), (4.4, 1.0, 8.2, 9.8)]
    b.wall("x", bz, X0, X1, PAR, m["brick"], gaps=back_gaps + up_back, thick=T)
    window(b, "x", bz, -1, 2.3, 1.3, 2.7, 1.2, m, frame="iron")
    for g in up_back:
        if abs(g[0] + 4.6) > 0.1:
            window(b, "x", bz, -1, g[0], g[2], g[3], g[1], m)
    b.box((-3.0, 2.95, Z0 - 0.06), (2.9, 0.3, 0.12), m["iron"])
    b.box((-3.0, 2.55, Z0 - 0.08), (2.7, 0.5, 0.1), m["iron"])                    # rolled-up shutter
    b.box((7.4, 2.45, Z0 - 0.3), (1.6, 0.08, 0.6), m["roof"])                   # hood over the back door
    # fire escape at the tall doors on each floor: landings, a ladder down to 2.6 m
    for y in (FL[1], FL[2]):
        b.box((-4.6, y + 0.03, Z0 - 0.7), (2.6, 0.06, 1.1), m["iron"])
        b.box((-4.6, y + 1.0, Z0 - 1.24), (2.6, 0.06, 0.06), m["iron"])
        for xx in (-5.85, -4.6, -3.35):
            b.box((xx, y + 0.5, Z0 - 1.24), (0.05, 1.0, 0.05), m["iron"])
        b.box((-4.6, y + 1.15, Z0 + 0.02), (1.2, 2.3, 0.06), m["door"])
        b.hit((-4.6, y + 1.15, Z0 + 0.15), (1.2, 2.3, 0.3))
    b.beam((-3.6, FL[1], Z0 - 0.9), (-3.6, FL[2], Z0 - 0.9), 0.5, 0.06, m["iron"])
    b.beam((-5.7, 2.6, Z0 - 0.9), (-5.7, FL[1], Z0 - 0.9), 0.45, 0.06, m["iron"])

    # --- floors, ceiling, roof, parapet ---
    z_top1 = SZ0 - (FL[1] - FL[0]) * RUN
    z_top2 = SZ0 - (FL[2] - FL[1]) * RUN
    floor_with_hole(b, FL[1], (SX0 - 0.05, SX1 + 0.05, z_top1, SZ0), m)
    floor_with_hole(b, FL[2], (SX0 - 0.05, SX1 + 0.05, z_top2, SZ0), m)
    inner = [(X0 + 0.15, Z0 + 0.15), (X1 - 0.15, Z0 + 0.15), (X1 - 0.15, Z1 - 0.15), (X0 + CH + 0.06, Z1 - 0.15), (X0 + 0.15, Z1 - CH - 0.06)]
    b.slab(inner, FL[3] - 0.3, FL[3], m["roof"], solid=True)
    ring(b, PAR, PAR + 0.12, 0.1, m["limestone"])
    ring(b, FL[1] - 0.1, FL[1] + 0.12, 0.08, m["limestone"])                     # the band over the shop
    b.box((0.0, FL[3] + 0.02, -2.0), (1.0, 0.04, 1.0), m["roof"])
    b.box((6.0, FL[3] + 0.6, -6.0), (1.4, 1.2, 1.4), m["iron"])                  # roof hatch
    b.box((-8.8, PAR + 0.8, -7.2), (1.0, 2.6, 0.8), m["brick"])                  # chimney, back corner only
    b.box((-8.8, PAR + 2.15, -7.2), (1.15, 0.14, 0.95), m["limestone"])
    # the front's upper floors (+Z): six windows a floor, none spaced the same
    up_front = [(-5.6, 1.1, 5.0, 6.7), (-3.2, 1.1, 5.0, 6.7), (0.4, 1.6, 5.0, 6.7), (3.6, 1.1, 5.0, 6.7), (7.45, 0.9, 5.2, 6.5),
                (-5.6, 1.1, 8.2, 9.9), (-2.4, 1.1, 8.2, 9.9), (0.4, 1.6, 8.2, 9.9), (3.6, 1.1, 8.2, 9.9), (7.45, 0.9, 8.4, 9.7)]
    b.wall("x", fz, X0 + CH, X1, PAR, m["brick"], gaps=up_front, bottom=FL[1], thick=T)
    for g in up_front:
        window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m, bars=2 if g[1] > 1.4 else 1)
    b.box((1.0, PAR - 0.35, Z1 + 0.08), (17.0, 0.18, 0.16), m["brick_dark"])    # corbel band

    # --- inside the shop: shelves, the counter by the door, produce in the window, a cooler ---
    b.box((6.3, FL[1] / 2, -0.15), (0.2, FL[1], 15.7), m["plaster"], solid=True)  # the flats' hall wall
    for sx in (-4.8, -1.6, 1.8):
        length = 7.0 if sx != 1.8 else 5.6
        zc = -1.6 if sx != 1.8 else -2.3
        b.box((sx, 0.9, zc), (0.9, 1.8, length), m["shelf"], solid=True)
        for k, g in enumerate(("goods_a", "goods_b", "goods_c")):
            b.box((sx, 0.45 + 0.5 * k, zc), (1.0, 0.28, length - 0.3), m[g])
    b.box((-7.4, 0.5, 1.8), (0.7, 1.0, 3.4), m["wood"], solid=True)            # counter
    b.box((-7.4, 1.08, 1.0), (0.4, 0.16, 0.5), m["iron"])                       # till
    for k, xx in enumerate((-5.6, -3.8, -2.0, 0.6, 3.2)):
        b.box((xx, 0.55, Z1 - 0.9), (1.2, 0.5 + 0.1 * (k % 2), 0.7), m["wood"])
        b.box((xx, 0.85 + 0.1 * (k % 2), Z1 - 0.9), (1.1, 0.12, 0.6), m["produce"] if k != 2 else m["goods_c"])
    b.hit((-1.4, 0.55, Z1 - 0.9), (10.0, 1.1, 0.8))
    b.box((-1.0, 1.1, Z0 + 0.7), (9.0, 2.2, 0.9), m["shelf"], solid=True)       # dairy cooler
    b.box((-1.0, 1.2, Z0 + 1.17), (8.8, 1.6, 0.04), m["glass"])
    for lx in (-5.0, -0.8, 3.4):
        b.box((lx, FL[1] - 0.3, -0.5), (0.3, 0.08, 3.0), m["lamp"])

    # --- the flats' hall and stair ---
    stair(b, SX0, SX1, SZ0, FL[0], FL[1], m)
    stair(b, SX0, SX1, SZ0, FL[1], FL[2], m)
    rail(b, (SX0 - 0.1, 0.9), (SX0 - 0.1, SZ0 - 0.4), FL[1], m)
    rail(b, (SX0 - 0.1, z_top2 + 0.3), (SX0 - 0.1, SZ0), FL[2], m)
    rail(b, (SX0 - 0.1, SZ0), (SX1, SZ0), FL[2], m)
    # a partition on each floor between the two flats, with an open doorway in it
    for y in (FL[1], FL[2]):
        b.wall("x", -1.2, X0 + T, SX0 - 1.9, y + 3.0, m["plaster"], gaps=[(-6.0, 1.0, y, y + 2.2), (4.4, 1.2, y, y + 2.2)], bottom=y, thick=0.12)
        b.box((-3.0, y + 2.85, 3.0), (0.4, 0.08, 0.4), m["lamp"])
    # --- the yard: two bins, a stack of crates ---
    for bx in (1.6, 2.7):
        b.box((bx, 0.6, Z0 - 1.3), (0.9, 1.2, 0.8), m["trim"], solid=True)
    b.box((-7.2, 0.4, Z0 - 1.0), (1.1, 0.8, 1.1), m["wood"], solid=True)
    b.box((-7.0, 1.05, Z0 - 1.05), (0.9, 0.5, 0.9), m["wood"])

    notes = ("Oxgate north side, the second corner: the grocer's. Three storeys of buff brick, 20 x 16 m, "
             "parapet 11.3 m, corner parapet 12.7 m. Grocer's shop on the ground floor with a step-free 1.6 m "
             "door in the -X/+Z corner cut, shelves, counter, produce crates and a dairy cooler; two flats a "
             "floor over, reached by their own 1.3 m street door at the +X end of the front and a stair a player "
             "can climb (drawn as steps, solid as a 35-degree ramp). Bay window on the side street only, a red "
             "awning over the shop window, a van door, bins and a fire escape behind. Blank sign boards (sign_panel).")
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview(NAME, record["size_m"], shots=(("front", 325, 14), ("back", 145, 14)), middle=bl((0.0, 5.5, 0.0)))


if __name__ == "__main__":
    build()
