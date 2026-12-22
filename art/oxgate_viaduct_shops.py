"""Oxgate south side: the Viaduct Street shops (`oxgate_viaduct_shops`): bakery, pawnshop, tax man.

The bakery owns its half: a cream glazed-brick building of 1938 with a rounded glass-block
corner, a green fin of a sign and a window on the pavement where people stop to watch the
ovens. The landlord owns the rest and spends nothing on it: a brown brick pawnshop with a
stepped front and bars, and the tax man in the narrow one with the shingled hood, who paid
for the seven-metre pencil on the roof himself. Behind: the flour silo, the oven stack,
room for the vans, and a drive in at the east end.

Game axes (x east, y up, z south), front +Z on Viaduct Street, zero in the middle of the
lot (50 x 25 m).

    python3 build.py oxgate_viaduct_shops      (run from the art folder)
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
from oxgate_mill_church_hall import T, door, face, finish, footing, loft, pad, sheet, table, wall, window
from oxgate_mill_school import seat_at
from oxgate_north_school import edge

NAME = "oxgate_viaduct_shops"
COLOURS = {
    "glazed": ("#e2d6b4", 0.35),      # the bakery's cream glazed brick
    "green": ("#2f6b55", 0.4),        # its bands, fin and canopy
    "brick": ("#76523c", 0.9),        # the landlord's brown brick
    "brick_dark": ("#523a2c", 0.9),
    "brick_b": ("#9a8a78", 0.9),      # the tax man's: painted over, twice
    "shingle": ("#5b4636", 0.95),     # his hood
    "trim": ("#c9bfa8", 0.8),
    "steel": ("#b4b9ba", 0.35),
    "frame": ("#c8ccc8", 0.35),
    "iron": ("#2a2d30", 0.6),
    "glass": ("#7f9fa8", 0.2),
    "block": ("#b8d0cc", 0.35),
    "door": ("#2f6b55", 0.5),
    "door_b": ("#3b3f46", 0.6),
    "floor": ("#cfc7b2", 0.5),        # the shop's small tiles
    "floor_red": ("#8f4f3c", 0.7),    # quarry tile in the bakehouse
    "carpet": ("#5f6b58", 0.95),
    "boards": ("#7d5f43", 0.8),
    "plaster": ("#e8e0cd", 0.9),
    "wood": ("#8a6440", 0.7),
    "desk": ("#a98a5c", 0.6),
    "chair": ("#4a5b78", 0.7),
    "roof": ("#55575a", 0.95),
    "paving": ("#a39d91", 0.95),
    "asphalt": ("#4b4c4e", 0.95),
    "crust": ("#b9762f", 0.8),
    "crust_b": ("#8c5424", 0.8),
    "icing": ("#e7b7b4", 0.7),
    "flour": ("#ebe5d6", 0.95),
    "fire": ("#f08a2c", 0.4),         # the oven's open mouth
    "gilt": ("#c9a24a", 0.35),
    "pencil": ("#e0ab2e", 0.5),
    "rubber": ("#d9808a", 0.8),
    "lamp": ("#f6e7b0", 0.3),
    "paint_line": ("#e8e2cf", 0.7),
    "bin": ("#3b4f63", 0.6),
    "sign_panel": ("#efe8d6", 0.5),
}

BX0, BX1, BZ0, BZ1 = -24.0, 0.0, -6.0, 9.5       # the bakery
R = 3.2                                           # its corner
BH = 5.4
PX1, PZ0 = 9.4, -3.2                              # the pawnshop
XX1, XZ0 = 16.0, -0.6                             # the tax man
FZ = 9.3                                          # the landlord's front stands a brick back


def loaves(b, x0, x1, z, y, m, n, mats=("crust", "crust_b", "crust"), deep=0.26, high=0.14):
    """A shelf of loaves with one or two sold."""
    w = (x1 - x0) / n
    for i in range(n):
        if (i * 5 + int(y * 10)) % 7 != 3:
            b.box((x0 + w * (i + 0.5), y + high / 2, z), (w * 0.8, high * (0.85 + 0.15 * (i % 3)), deep), m[mats[i % len(mats)]])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["glazed"]

    # --- the ground ---
    corner = [(BX0 + R - R * math.sin(a), BZ1 - R + R * math.cos(a)) for a in (math.radians(90 * i / 6) for i in range(7))]   # from the front round to the side
    b.slab([(BX0, BZ0), (-9.4, BZ0), (-9.4, BZ1)] + corner, 0.0, 0.04, m["floor"], solid=True)
    pad(b, -9.4, BX1, BZ0, BZ1, m["floor_red"])
    pad(b, BX1, PX1, PZ0, FZ, m["boards"])
    pad(b, PX1, XX1, XZ0, FZ, m["carpet"])
    b.slab([(BX0, BZ0), (BX1, BZ0), (BX1, BZ1)] + corner, -1.5, 0.0, m["green"])
    footing(b, BX1 + 0.1, PX1, PZ0, FZ, m["brick_dark"], out=0.03)
    footing(b, PX1, XX1, XZ0, FZ, m["brick_dark"], out=0.03)
    pad(b, -25.0, 25.0, BZ1 + 0.02, 12.5, m["paving"])
    pad(b, BX1, XX1, FZ, BZ1 + 0.02, m["paving"])
    pad(b, -25.0, 25.0, -12.5, BZ0, m["asphalt"])
    pad(b, BX1, 25.0, BZ0, PZ0, m["asphalt"])
    pad(b, PX1, 25.0, PZ0, XZ0, m["asphalt"])
    pad(b, XX1, 25.0, XZ0, BZ1 + 0.02, m["asphalt"])

    # --- the bakery's walls ---
    fz, bz = BZ1 - T / 2, BZ0 + T / 2
    entry, shop, watch = (-19.2, 1.9, 0.0, 2.5), (-14.2, 6.6, 0.7, 3.0), (-4.9, 7.4, 0.9, 3.4)
    wall(b, "x", fz, BX0 + R, BX1, BH, m["glazed"], [entry, shop, watch], line=m["plaster"], out=1, glazed=[shop, watch])
    door(b, "x", fz, 1, entry, m, leaves=2)
    window(b, "x", fz, 1, shop, m, cols=4, rows=1, sill="green", head=None, solid=False)
    window(b, "x", fz, 1, watch, m, cols=5, rows=2, sill="green", head=None, solid=False)
    for p, q in zip(corner, corner[1:]):
        edge(b, p, q, 0.0, 0.9, m["green"], thick=0.3)
        edge(b, p, q, 0.9, 3.0, m["block"], thick=0.2)
        edge(b, p, q, 1.58, 1.62, m["frame"], thick=0.23, solid=False)
        edge(b, p, q, 2.28, 2.32, m["frame"], thick=0.23, solid=False)
        edge(b, p, q, 3.0, BH, m["glazed"], thick=0.3)
        for y in (4.3, 4.65, 5.32):
            edge(b, p, q, y, y + 0.14, m["green"], thick=0.4, solid=False)
    side = [(2.6, 2.2, 1.6, 2.9), (-3.4, 1.3, 0.0, 2.3)]
    wall(b, "z", BX0 + T / 2, BZ0, BZ1 - R, BH, m["glazed"], side, line=m["plaster"], out=-1)
    window(b, "z", BX0 + T / 2, -1, side[0], m, cols=3, rows=1, sill="green", head=None)
    door(b, "z", BX0 + T / 2, -1, side[1], m, shut=True, light=False)
    back = [(-20.6, 1.4, 1.5, 2.7), (-13.6, 3.0, 0.0, 3.0), (-8.6, 1.2, 0.0, 2.3), (-3.8, 3.0, 0.0, 3.0)]
    wall(b, "x", bz, BX0, BX1, BH, m["glazed"], back, line=m["plaster"], out=-1)
    window(b, "x", bz, -1, back[0], m, cols=2, rows=1, sill="green", head=None)
    door(b, "x", bz, -1, back[2], m)
    put = face(b, "x", bz, -1)
    for g in (back[1], back[3]):                                                 # one shutter rolled up, one left half down
        put(g[0], 3.12, 0.25, (3.3, 0.45, 0.4), m["steel"])
    put(-13.6, 2.8, 0.05, (3.0, 0.4, 0.06), m["steel"])
    put(-3.8, 2.15, 0.05, (3.0, 1.7, 0.06), m["steel"])
    for y in (1.6, 2.0, 2.4, 2.8):
        put(-3.8, y, 0.09, (3.0, 0.05, 0.04), m["frame"])
    b.hit((-3.8, 2.2, bz), (3.0, 1.6, 0.2))
    wall(b, "z", BX1 - T / 2, BZ0, BZ1, BH, m["glazed"], line=m["plaster"], out=1)
    putf = face(b, "x", fz, 1)
    for y in (4.3, 4.65, 5.32):
        putf((BX0 + R + BX1) / 2, y + 0.07, 0.16, (BX1 - BX0 - R, 0.14, 0.12), m["green"])
        b.box((BX0 - 0.02, y + 0.07, (BZ0 + BZ1 - R) / 2), (0.12, 0.14, BZ1 - R - BZ0), m["green"])
    # its canopy follows the corner
    rim = [(BX0 + R - (R + 1.3) * math.sin(a), BZ1 - R + (R + 1.3) * math.cos(a)) for a in (math.radians(90 * i / 6) for i in range(7))]
    for i in range(6):
        b.slab([corner[i], corner[i + 1], rim[i + 1], rim[i]], 3.2, 3.38, m["green"])
    b.box((-15.8, 3.29, BZ1 + 0.65), (10.0, 0.18, 1.3), m["green"])
    b.box((BX0 - 0.65, 3.29, 5.2), (1.3, 0.18, 2.2), m["green"])
    b.box((-16.0, 3.29, BZ1 + 1.31), (9.6, 0.1, 0.03), m["steel"])
    # the fin
    b.box((-17.3, 6.4, BZ1 + 0.35), (0.42, 6.2, 1.9), m["green"])
    b.box((-17.3, 9.6, BZ1 + 0.35), (0.55, 0.16, 2.1), m["steel"])
    for s in (-1, 1):
        b.box((-17.3 + s * 0.23, 6.5, BZ1 + 0.55), (0.04, 5.2, 1.1), m["sign_panel"])
    b.box((-13.4, 4.98, BZ1 + 0.06), (6.4, 0.45, 0.06), m["sign_panel"])
    # the roof: flat, with a raised lantern over the ovens, the stack, a fan
    inner = [(BX0 + 0.2, BZ0 + 0.2), (BX1 - 0.2, BZ0 + 0.2), (BX1 - 0.2, BZ1 - 0.2)] + [(x + 0.14, z - 0.14) for x, z in corner]
    loft(b, [(x, 4.75, z) for x, z in inner], [(x, 5.0, z) for x, z in inner], m["roof"], solid=True, a_mat=m["plaster"])
    lx0, lx1, lz0, lz1 = -8.6, -1.4, -3.4, 5.6
    b.box(((lx0 + lx1) / 2, 5.5, (lz0 + lz1) / 2), (lx1 - lx0, 1.0, lz1 - lz0), m["block"], solid=True)
    for z in (-3.4, -0.6, 2.2, 5.6):
        for x in (lx0, lx1):
            b.box((x, 5.5, z), (0.16, 1.05, 0.16), m["steel"])
    b.box(((lx0 + lx1) / 2, 6.1, (lz0 + lz1) / 2), (lx1 - lx0 + 0.8, 0.2, lz1 - lz0 + 0.8), m["roof"], solid=True)
    b.seen.lathe(bl((-9.6, 0, -4.6))[:2], [(4.9, 0.72), (12.6, 0.52), (12.6, 0.64), (13.0, 0.64)], 10, [m["glazed"], m["green"], m["green"]])
    b.solid.lathe(bl((-9.6, 0, -4.6))[:2], [(4.9, 0.72), (13.0, 0.6)], 8, m["glazed"])
    b.box((-20.0, 5.4, -2.0), (1.4, 0.9, 1.4), m["steel"], solid=True)
    b.box((-14.6, 5.25, 0.6), (0.9, 0.6, 0.9), m["steel"])

    # --- in the bakery: the shop ---
    wall(b, "x", 3.6, BX0 + T, -9.5, 4.75, m["plaster"], [(-11.0, 1.2, 0.0, 2.2), (-16.4, 3.0, 1.2, 2.4)], t=0.16)
    wall(b, "z", -9.4, 3.6, BZ1 - T, 4.75, m["plaster"], [(5.0, 1.2, 0.0, 2.2)], t=0.16)
    b.box((-15.6, 0.5, 5.6), (6.4, 1.0, 0.7), m["green"], solid=True)            # the counter, its glass cases
    b.box((-14.6, 1.2, 5.65), (4.2, 0.45, 0.6), m["glass"])
    loaves(b, -16.6, -12.7, 5.65, 1.03, m, 9, ("icing", "crust", "crust_b", "flour"), deep=0.4, high=0.12)
    b.box((-17.9, 1.15, 5.6), (0.45, 0.3, 0.4), m["iron"])                       # the till
    b.box((-20.6, 1.0, 3.95), (4.0, 2.0, 0.5), m["wood"], solid=True)
    for y in (0.55, 1.05, 1.55, 2.02):
        loaves(b, -22.5, -18.7, 4.1, y, m, 7, high=0.2)
        b.box((-20.6, y - 0.02, 4.1), (4.0, 0.04, 0.5), m["wood"])
    for x, z in ((-11.2, 8.2), (-22.0, 7.0)):                                    # two tables in the light
        b.seen.disc(bl((x, 0.74, z)), 0.4, 0.05, m["wood"], axis="z", sides=10)
        b.box((x, 0.36, z), (0.08, 0.72, 0.08), m["iron"])
        b.hit((x, 0.38, z), (0.55, 0.76, 0.55))
        seat_at(b, x + 0.75, 0.04, z - 0.1, "w", m)
    seat_at(b, -11.9, 0.04, 8.3, "e", m)
    b.box((-14.2, 0.35, BZ1 - 0.65), (6.2, 0.7, 0.6), m["wood"], solid=True)     # the window: a cake for somebody
    b.seen.lathe(bl((-15.4, 0, BZ1 - 0.65))[:2], [(0.7, 0.34), (0.95, 0.34), (0.95, 0.24), (1.18, 0.24), (1.18, 0.14), (1.38, 0.14)], 10, m["icing"])
    loaves(b, -14.6, -11.3, BZ1 - 0.65, 0.7, m, 6, high=0.22, deep=0.4)
    for x in (-19.5, -15.0, -11.5):
        b.seen.lathe(bl((x, 0, 7.2))[:2], [(3.0, 0.32), (3.3, 0.2), (3.4, 0.05)], 8, m["lamp"])
        b.box((x, 4.05, 7.2), (0.03, 1.4, 0.03), m["iron"])
    # --- the bakehouse: the deck oven, mixers, benches, racks, flour ---
    b.box((-5.0, 1.35, -0.2), (6.4, 2.7, 3.0), m["steel"], solid=True)           # the oven, its mouths to the window
    b.box((-5.0, 2.9, -0.2), (6.6, 0.4, 3.2), m["green"])
    b.box((-8.9, 3.3, -3.0), (0.6, 0.6, 3.0), m["steel"])
    for i, x in enumerate((-7.1, -5.0, -2.9)):
        for j, y in enumerate((0.85, 1.45, 2.05)):
            hot = (i, j) in ((1, 1), (2, 0))
            b.box((x, y, 1.32), (1.8, 0.4, 0.06), m["fire" if hot else "iron"])
            b.box((x, y + 0.24, 1.38), (1.8, 0.05, 0.08), m["frame"])
    for x, z, sx in ((-6.4, 4.6, 3.2), (-2.4, 4.3, 2.4)):
        b.box((x, 0.44, z), (sx, 0.88, 1.1), m["wood"], solid=True)
        b.box((x, 0.9, z), (sx + 0.1, 0.05, 1.2), m["flour"])
        loaves(b, x - sx / 2 + 0.2, x + sx / 2 - 0.4, z + 0.1, 0.92, m, int(sx / 0.4), ("flour", "flour", "crust"), high=0.12)
    for x, z in ((-8.4, 7.6), (-7.5, 7.7), (-1.1, 7.4)):                         # racks on wheels by the window
        for kx in (-0.35, 0.35):
            for kz in (-0.28, 0.28):
                b.box((x + kx, 0.9, z + kz), (0.04, 1.8, 0.04), m["steel"])
        for y in (0.35, 0.75, 1.15, 1.55):
            b.box((x, y, z), (0.7, 0.03, 0.56), m["steel"])
            b.box((x, y + 0.08, z), (0.55, 0.12, 0.45), m["crust" if y != 0.75 else "crust_b"])
        b.hit((x, 0.9, z), (0.75, 1.8, 0.62))
    for x, z, s in ((-21.8, 1.6, 1.0), (-19.8, 2.0, 0.8)):                       # mixers in the back shop
        b.box((x, 0.75 * s, z - 0.35), (0.5, 1.5 * s, 0.4), m["frame"], solid=True)
        b.box((x, 1.45 * s, z), (0.45, 0.35, 1.0), m["frame"])
        b.seen.lathe(bl((x, 0, z + 0.2))[:2], [(0.2, 0.2), (0.45 * s, 0.38), (0.85 * s, 0.42)], 10, m["steel"])
        b.hit((x, 0.45, z + 0.2), (0.7, 0.9, 0.7))
    for x, z, n in ((-22.6, -4.4, 5), (-21.4, -4.6, 3), (-20.3, -4.7, 4)):       # flour on pallets
        b.box((x, 0.07, z), (1.05, 0.1, 1.05), m["wood"])
        for i in range(n):
            b.box((x + 0.04 * (i % 2), 0.22 + 0.2 * i, z), (0.95, 0.18, 0.9), m["flour"])
        b.hit((x, 0.1 + 0.1 * n, z), (1.0, 0.2 * n + 0.1, 1.0))
    table(b, -15.8, -1.0, 3.6, 1.2, m, top="wood", h=0.9)
    b.box((-15.0, 0.97, -1.0), (1.4, 0.1, 0.7), m["flour"])
    b.box((-10.0, 1.0, 1.4), (0.8, 2.0, 2.6), m["frame"], solid=True)            # the prover
    for i in range(6):
        b.box((-11.0, 0.12 + 0.17 * i, -4.9), (0.75, 0.15, 0.6), m["pencil"])    # bread trays by the shutter
    b.hit((-11.0, 0.55, -4.9), (0.75, 1.1, 0.6))
    for x, z in ((-18.0, -1.0), (-12.5, -2.5), (-5.0, 3.6), (-5.0, 6.6)):
        b.box((x, 4.66, z), (2.4, 0.1, 0.3), m["lamp"])

    # --- the pawnshop ---
    pw, pd = (2.9, 3.6, 1.0, 2.7), (7.4, 1.1, 0.0, 2.3)
    pz = FZ - T / 2
    wall(b, "x", pz, BX1, PX1, 4.4, m["brick"], [pw, pd], line=m["plaster"], out=1, glazed=[pw])
    wall(b, "x", pz, BX1, 2.2, 4.7, m["brick"], bottom=4.4)
    wall(b, "x", pz, 2.2, 6.6, 5.5, m["brick"], bottom=4.4)
    wall(b, "x", pz, 6.6, PX1, 4.95, m["brick"], bottom=4.4)
    for x0, x1, y in ((BX1, 2.2, 4.7), (2.2, 6.6, 5.5), (6.6, PX1, 4.95)):
        b.box(((x0 + x1) / 2, y + 0.06, pz), (x1 - x0 + 0.1, 0.12, T + 0.16), m["trim"])
    window(b, "x", pz, 1, pw, m, cols=3, rows=1, frame="iron", sill="trim", head="trim", solid=False)
    putp = face(b, "x", pz, 1)
    for i in range(11):
        putp(1.25 + 0.33 * i, 1.85, 0.2, (0.035, 1.7, 0.035), m["iron"])
    for y in (1.15, 2.55):
        putp(2.9, y, 0.2, (3.6, 0.05, 0.05), m["iron"])
    door(b, "x", pz, 1, pd, m, leaf="door_b", frame="iron")
    for i in range(5):                                                           # the folding gate, pushed back
        putp(8.0 + 0.09 * i, 1.2, 0.24, (0.03, 2.3, 0.05), m["iron"])
    putp(3.6, 3.65, 0.17, (5.6, 0.8, 0.06), m["sign_panel"])
    b.box((8.6, 3.0, FZ + 0.25), (0.16, 0.16, 0.4), m["iron"])                   # the one camera
    b.box((8.6, 3.1, FZ + 0.05), (0.1, 0.1, 0.3), m["steel"])
    b.beam((5.2, 4.75, FZ), (5.2, 4.95, FZ + 1.35), 0.07, 0.07, m["iron"])        # the three balls
    for dx, dz, y in ((0.0, 1.25, 4.05), (-0.34, 0.8, 4.4), (0.34, 0.8, 4.4)):
        b.seen.lathe(bl((5.2 + dx, 0, FZ + dz))[:2], [(y - 0.24, 0.0), (y - 0.17, 0.17), (y, 0.24), (y + 0.17, 0.17), (y + 0.24, 0.0)], 8, m["gilt"])
        b.box((5.2 + dx, y + 0.4, FZ + dz), (0.03, 0.4, 0.03), m["iron"])
    wall(b, "x", PZ0 + T / 2, BX1, PX1, 4.4, m["brick"], [(7.9, 1.1, 0.0, 2.2), (3.4, 1.2, 2.2, 3.0)], line=m["plaster"], out=-1)
    door(b, "x", PZ0 + T / 2, -1, (7.9, 1.1, 0.0, 2.2), m, leaf="door_b", frame="iron", light=False)
    window(b, "x", PZ0 + T / 2, -1, (3.4, 1.2, 2.2, 3.0), m, cols=4, rows=1, frame="iron", sill="trim", head=None)
    wall(b, "z", PX1 - T / 2, PZ0, FZ - T, 4.4, m["brick"], line=m["plaster"], out=1)
    b.box(((BX1 + PX1) / 2, 3.95, (PZ0 + FZ) / 2 - 0.1), (PX1 - BX1 - 0.1, 0.24, FZ - PZ0 - 0.4), m["roof"], solid=True, faces={"bottom": m["plaster"]})
    b.box((2.0, 4.5, 0.0), (1.2, 0.9, 1.0), m["steel"])
    # inside: cases down one side, the cage at the back, guitars, the back room full of other people's things
    wall(b, "x", 0.6, BX1, PX1 - T, 3.85, m["plaster"], [(3.4, 3.6, 1.05, 2.4), (8.0, 1.1, 0.0, 2.2)], t=0.14)
    b.box((3.4, 1.05, 0.7), (3.8, 0.07, 0.8), m["wood"], solid=True)
    for i in range(12):
        b.box((1.75 + 0.3 * i, 1.74, 0.6), (0.03, 1.32, 0.03), m["iron"])
    b.hit((3.4, 1.74, 0.6), (3.6, 1.3, 0.1))
    b.box((1.0, 0.5, 4.8), (0.8, 1.0, 5.0), m["wood"], solid=True)
    b.box((1.0, 0.92, 4.8), (0.84, 0.2, 4.9), m["glass"])
    for i, (z, r) in enumerate(((2.8, "gilt"), (3.5, "steel"), (4.3, "gilt"), (5.2, "green"), (6.4, "steel"))):
        b.box((1.0, 1.06, z), (0.3 + 0.05 * (i % 3), 0.1, 0.24), m[r])
    for i, (z, r) in enumerate(((2.4, "crust"), (3.3, "fire"), (4.1, "iron"), (5.1, "crust_b"), (6.2, "chair"))):   # guitars on the wall
        for y, rad in ((1.85, 0.2), (2.1, 0.15)):
            b.seen.disc(bl((0.12, y, z)), rad, 0.09, m[r], axis="x", sides=9)
        b.box((0.14, 2.6, z), (0.05, 0.9, 0.06), m["wood"])
    b.box((5.2, 0.45, 4.2), (1.1, 0.9, 2.6), m["wood"], solid=True)              # televisions, an accordion, a drum
    for z, h in ((3.4, 0.6), (4.3, 0.5), (5.0, 0.45)):
        b.box((5.2, 0.9 + h / 2, z), (0.8, h, 0.6), m["iron"])
        b.box((5.61, 0.92 + h / 2, z), (0.03, h * 0.7, 0.45), m["glass"])
    b.seen.lathe(bl((8.4, 0, 2.2))[:2], [(0.04, 0.4), (0.6, 0.4)], 10, m["rubber"])
    for x, z, s, r in ((1.0, -1.6, 1.6, "wood"), (4.6, -2.3, 2.2, "steel")):     # the back room
        b.box((x, 1.0, z), (1.2 if s < 2 else 2.8, 2.0, 1.4 if s < 2 else 0.7), m[r], solid=True)
    for x, z, h, r in ((2.6, -0.6, 0.5, "chair"), (3.4, -0.3, 0.7, "crust"), (2.9, -2.0, 0.9, "bin")):
        b.box((x, h / 2, z), (0.6, h, 0.5), m[r], solid=True)
    for z in (-1.4, 3.0, 6.4):
        b.box((4.8, 3.78, z), (1.8, 0.08, 0.25), m["lamp"])

    # --- the tax man ---
    tw, td = (12.3, 3.4, 0.8, 2.5), (15.0, 1.05, 0.0, 2.2)
    wall(b, "x", pz, PX1, XX1, 3.9, m["brick_b"], [tw, td], line=m["plaster"], out=1, glazed=[tw])
    window(b, "x", pz, 1, tw, m, cols=2, rows=1, frame="frame", sill="frame", head=None, solid=False)
    door(b, "x", pz, 1, td, m, leaf="chair", frame="frame")
    sheet(b, [(PX1 + 0.05, 4.7, FZ - 0.1), (PX1 + 0.05, 2.95, FZ + 1.15), (XX1 + 0.35, 2.95, FZ + 1.15), (XX1 + 0.05, 4.7, FZ - 0.1)], 0.16, m["shingle"], under=m["wood"])
    b.box(((PX1 + XX1) / 2, 2.72, FZ + 1.0), (XX1 - PX1, 0.2, 0.08), m["trim"])
    putp(12.6, 3.62, 1.18, (4.4, 0.7, 0.08), m["sign_panel"])
    b.box((12.6, 3.62, FZ + 0.7), (4.4, 0.6, 0.6), m["shingle"])
    wall(b, "z", XX1 - T / 2, XZ0, FZ - T, 3.9, m["brick_b"], [(3.0, 1.4, 1.2, 2.3)], line=m["plaster"], out=1)
    window(b, "z", XX1 - T / 2, 1, (3.0, 1.4, 1.2, 2.3), m, cols=2, rows=1, sill="trim", head=None)
    wall(b, "x", XZ0 + T / 2, PX1, XX1, 3.9, m["brick_b"], [(10.6, 1.05, 0.0, 2.2)], line=m["plaster"], out=-1)
    door(b, "x", XZ0 + T / 2, -1, (10.6, 1.05, 0.0, 2.2), m, leaf="door_b", frame="frame", light=False)
    b.box(((PX1 + XX1) / 2, 3.45, (XZ0 + FZ) / 2 - 0.05), (XX1 - PX1 - 0.1, 0.24, FZ - XZ0 - 0.3), m["roof"], solid=True, faces={"bottom": m["plaster"]})
    b.box((PX1 + 0.02, 1.7, (XZ0 + FZ) / 2), (0.05, 3.3, FZ - XZ0 - 0.5), m["plaster"])   # his side of the party wall
    b.box((11.2, 4.0, 1.6), (0.9, 0.8, 0.9), m["steel"])
    # the pencil, propped on two trestles, its point over the pavement
    p0, p1 = (15.0, 4.75, 2.2), (11.6, 7.4, 8.4)
    d = [p1[i] - p0[i] for i in range(3)]
    at = lambda t: tuple(p0[i] + d[i] * t for i in range(3))
    b.beam(at(0.1), at(0.84), 0.62, 0.62, m["pencil"])
    b.beam(at(0.03), at(0.1), 0.64, 0.64, m["steel"])
    b.beam(at(-0.04), at(0.03), 0.6, 0.6, m["rubber"])
    for a_, c_, w0, w1, r in ((0.84, 0.95, 0.62, 0.2, "wood"), (0.95, 0.99, 0.2, 0.04, "iron")):
        b.seen.beam(bl(at(a_)), bl(at(c_)), w0, w0, m[r], end_width=w1, end_height=w1)
    for t in (0.18, 0.66):
        x, y, z = at(t)
        for s in (-1, 1):
            b.beam((x + s * 0.5, 3.57, z + 0.1), (x, y - 0.25, z), 0.09, 0.09, m["iron"])
    # inside: his desk, the other desk, the chairs where you wait, the files
    for x, z, w in ((12.4, 4.6, "s"), (12.0, 1.8, "s")):
        b.box((x, 0.38, z), (1.6, 0.76, 0.8), m["desk"], solid=True)
        b.box((x - 0.4, 0.9, z), (0.45, 0.3, 0.3), m["iron"])
        b.box((x + 0.45, 0.8, z + 0.05), (0.32, 0.12, 0.4), m["sign_panel"])
        seat_at(b, x, 0.04, z - 0.85, "s", m)
        seat_at(b, x - 0.3, 0.04, z + 0.85, "n", m)
    for i in range(3):
        seat_at(b, 10.0, 0.04, 6.0 + 0.62 * i, "e", m)
    for i in range(5):
        b.box((15.4, 0.68, 4.6 + 0.5 * i - 0.2 * (i == 4)), (0.55, 1.36, 0.46), m["steel" if i % 3 else "bin"], solid=True)
    b.box((9.9, 0.55, 0.9), (0.35, 1.1, 0.35), m["frame"], solid=True)           # the water cooler
    b.seen.lathe(bl((9.9, 0, 0.9))[:2], [(1.1, 0.08), (1.2, 0.15), (1.5, 0.15)], 8, m["block"])
    b.box((9.55, 1.8, 3.6), (0.03, 0.7, 0.5), m["sign_panel"])
    for z in (2.2, 6.2):
        b.box((12.6, 3.3, z), (2.2, 0.08, 0.5), m["lamp"])

    # --- the yard: the flour silo, bays for the vans, bins; planters and a bench in front ---
    sx, sz = -21.9, -9.2
    for kx in (-0.9, 0.9):
        for kz in (-0.9, 0.9):
            b.box((sx + kx, 1.1, sz + kz), (0.14, 2.2, 0.14), m["steel"], solid=True)
    b.seen.lathe(bl((sx, 0, sz))[:2], [(1.2, 0.2), (2.3, 1.35), (7.4, 1.35), (8.0, 0.5), (8.15, 0.5)], 12, [m["steel"], m["frame"], m["steel"], m["steel"]])
    b.solid.lathe(bl((sx, 0, sz))[:2], [(1.2, 0.2), (2.3, 1.35), (7.4, 1.35), (8.15, 0.5)], 8, m["glazed"])
    b.beam((sx, 1.4, sz), (sx + 0.6, 4.2, BZ0), 0.14, 0.14, m["steel"])           # the pipe into the bakehouse
    for x in (-16.6, -13.0, -9.4, -5.8, -2.2):
        b.box((x, 0.047, -9.4), (0.09, 0.014, 5.0), m["paint_line"])
    for x, z in ((3.0, -4.4), (4.4, -4.3), (12.8, -1.6)):
        b.box((x, 0.6, z), (1.1, 1.2, 0.9), m["bin"], solid=True)
        b.box((x, 1.23, z), (1.16, 0.08, 0.96), m["iron"])
    b.box((-24.7, 0.9, -9.4), (0.16, 1.8, 6.0), m["brick"], solid=True)          # the yard wall, on the west only
    b.box((-4.9, 0.42, BZ1 + 1.7), (2.6, 0.07, 0.45), m["wood"])                  # a bench, facing the ovens
    b.box((-4.9, 0.2, BZ1 + 1.7), (2.2, 0.4, 0.1), m["iron"])
    b.hit((-4.9, 0.22, BZ1 + 1.7), (2.6, 0.45, 0.45))
    b.box((9.2, 0.3, 11.9), (1.2, 0.6, 0.6), m["paving"], solid=True)
    b.seen.lathe(bl((9.2, 0, 11.9))[:2], [(0.6, 0.35), (0.95, 0.45), (1.2, 0.0)], 7, m["green"], turn=14)
    b.box((17.4, 0.55, 11.6), (0.8, 1.1, 0.05), m["sign_panel"])                 # his board on the pavement
    b.beam((17.4, 0.0, 11.9), (17.4, 1.1, 11.62), 0.7, 0.04, m["wood"])

    notes = ("Oxgate south side: the Viaduct Street shops on a lot of 50 x 25 m. The bakery (24 x 15.5 m, 5.4 m, cream glazed "
             "brick, a rounded glass-block corner, a green sign fin to 9.7 m, an oven stack to 13 m): step-free double doors, a "
             "shop, and a bakehouse seen through its own window; two van shutters behind, a flour silo in the yard. A brown "
             "brick pawnshop (stepped front, barred window, three gilt balls, a cage, a back room) and the tax man's narrow "
             "office with a shingled hood and a seven-metre pencil on the roof. All three walkable, front and back. The vans' "
             "drive is at the east end. Blank sign boards (sign_panel).")
    finish(b, notes, (("front", 330, 16), ("back", 150, 24)), (0.0, 3.2, 0.0), zoom=1.08)


if __name__ == "__main__":
    build()
