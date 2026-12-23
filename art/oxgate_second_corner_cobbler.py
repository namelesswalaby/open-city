"""Oxgate north side, the second corner: the cobbler's (`oxgate_second_corner_cobbler`).

The smallest of the four corner buildings: a dark red brick shop, 10 x 13 m, with a
slate mansard storey over it, its dormers set where the rooms needed them rather than in a
row. The cobbler's door stands back in a tiled porch at the +X end of the front, by the
corner, under a boot hung on a bracket; a long window turns the corner on to the side
street. Inside: a counter with a way round it, shelves of mended shoes, the bench and the
finishing machine at the back, the back door to the yard. The flat over has its own door
behind, shut.

Game axes (x east, y up, z south), front +Z, zero at the middle of the shop floor.

    python3 build.py oxgate_second_corner_cobbler      (run from the art folder)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_second_corner_cobbler"
COLOURS = {
    "brick": ("#7b3a2c", 0.9),        # dark red brick
    "brick_dark": ("#5a2a21", 0.9),
    "slate": ("#4a4f58", 0.85),       # the mansard
    "slate_dark": ("#363a41", 0.85),  # its flat top and the dormer cheeks' shadow
    "front": ("#3d1f1e", 0.5),        # oxblood paint on the cast-iron shopfront
    "trim": ("#d9d0bc", 0.7),         # dormer casings, cornice mouldings
    "cornice": ("#5b4a3c", 0.6),      # the wooden cornice, brown
    "glass": ("#7f9fa8", 0.2),
    "door": ("#2f3a2f", 0.55),
    "tile": ("#d6d0c2", 0.6),         # the porch floor, small hexagons read as one cream
    "floor": ("#6a5038", 0.8),        # old boards in the shop
    "plaster": ("#e2dac6", 0.9),
    "wood": ("#8a6440", 0.7),
    "leather": ("#5a3420", 0.6),      # the boot sign and the shoes
    "leather_b": ("#2a2422", 0.6),
    "leather_c": ("#8f6a3e", 0.6),
    "iron": ("#2a2d30", 0.6),
    "gilt": ("#c9a24a", 0.35),
    "concrete": ("#939089", 0.95),
    "lamp": ("#f6e7b0", 0.3),
    "sign_panel": ("#efe8d6", 0.5),
}

X0, X1, Z0, Z1 = -5.0, 5.0, -7.0, 6.0
T = 0.32
H1 = 4.0                              # the shop's height to the cornice
MB, MT = 4.45, 7.3                    # the mansard: bottom and top
IN = 0.8                              # how far it leans in


def window(b, along, at, out, mid, sill, head, w, m, bars=1):
    h, y = head - sill, (sill + head) / 2
    if along == "x":
        b.box((mid, y, at), (w, h, 0.05), m["glass"])
        b.hit((mid, y, at), (w, h, 0.1))
        b.box((mid, sill - 0.06, at + out * 0.2), (w + 0.16, 0.12, 0.2), m["brick_dark"])
        b.box((mid, head + 0.15, at + out * 0.02), (w + 0.4, 0.3, T + 0.04), m["brick_dark"])
        for i in range(bars):
            b.box((mid - w / 2 + w * (i + 1) / (bars + 1), y, at + out * 0.04), (0.05, h, 0.04), m["front"])
    else:
        b.box((at, y, mid), (0.05, h, w), m["glass"])
        b.hit((at, y, mid), (0.1, h, w))
        b.box((at + out * 0.2, sill - 0.06, mid), (0.2, 0.12, w + 0.16), m["brick_dark"])
        b.box((at + out * 0.02, head + 0.15, mid), (T + 0.04, 0.3, w + 0.4), m["brick_dark"])
        for i in range(bars):
            b.box((at + out * 0.04, y, mid - w / 2 + w * (i + 1) / (bars + 1)), (0.04, h, 0.05), m["front"])


def prism(b, lo, hi, mat, solid=True):
    """A box that leans in: lo and hi are (x0, x1, z0, z1, y) in the game's axes."""
    def p(r):
        x0, x1, z0, z1, y = r
        return ((x0 + x1) / 2, -(z0 + z1) / 2, y, x1 - x0, z1 - z0)
    b.seen.prism(p(lo), p(hi), mat)
    if solid:
        b.solid.prism(p(lo), p(hi), b.first)


def dormer(b, face, at, mid, w, m, sill=4.75, head=6.35, deep=1.2):
    """A dormer standing on the mansard: cheeks of slate, a casing, a little gable roof."""
    out = 1 if at > 0 else -1
    y = (sill + head) / 2
    h = head - sill
    if face == "x":                     # on the front or back, facing +z or -z
        zc = at - out * deep / 2
        b.box((mid, y, zc), (w + 0.3, h + 0.3, deep), m["slate_dark"])
        b.box((mid, y, at + out * 0.03), (w, h, 0.05), m["glass"])
        b.box((mid, y, at + out * 0.05), (w + 0.2, 0.08, 0.04), m["trim"])
        b.box((mid, sill - 0.05, at + out * 0.06), (w + 0.3, 0.1, 0.12), m["trim"])
        b.box((mid, head + 0.1, at + out * 0.05), (w + 0.36, 0.12, 0.1), m["trim"])
        b.gable((mid, head + 0.15, zc + out * 0.1), (w + 0.6, deep + 0.3), 0.55, m["slate"], ridge="z", ends=m["trim"], solid=False)
    else:                               # on a side, facing +x or -x
        xc = at - out * deep / 2
        b.box((xc, y, mid), (deep, h + 0.3, w + 0.3), m["slate_dark"])
        b.box((at + out * 0.03, y, mid), (0.05, h, w), m["glass"])
        b.box((at + out * 0.05, y, mid), (0.04, 0.08, w + 0.2), m["trim"])
        b.box((at + out * 0.06, sill - 0.05, mid), (0.12, 0.1, w + 0.3), m["trim"])
        b.box((at + out * 0.05, head + 0.1, mid), (0.1, 0.12, w + 0.36), m["trim"])
        b.gable((xc + out * 0.1, head + 0.15, mid), (deep + 0.3, w + 0.6), 0.55, m["slate"], ridge="x", ends=m["trim"], solid=False)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- floors ---
    RX0, RZ = 2.7, Z1 - 1.5                  # the porch: from x RX0 to the corner pier, back to RZ
    b.box((0.0, 0.025, -0.5), (X1 - X0, 0.05, Z1 - Z0), m["floor"])
    b.box(((RX0 + X1 - 0.6) / 2, 0.03, (RZ + Z1) / 2), (X1 - 0.6 - RX0, 0.06, Z1 - RZ), m["tile"])
    b.hit((0.0, 0.02, -0.5), (X1 - X0 + 1.0, 0.04, Z1 - Z0 + 1.0))
    b.box((-0.5, 0.02, Z0 - 1.8), (9.0, 0.04, 3.6), m["concrete"])
    for x, z, sx, sz in ((X0, -0.5, 0.2, 13.0), (X1, -0.5, 0.2, 13.0), (0.0, Z0, 10.0, 0.2), (0.0, Z1, 10.0, 0.2)):
        b.box((x, -0.8, z), (sx, 1.6, sz), m["brick_dark"])

    # --- the front: cast-iron shopfront, a recessed door at the corner end ---
    fz = Z1 - T / 2
    b.box((X0 + 0.3, H1 / 2, fz), (0.6, H1, T), m["brick"], solid=True)          # west pier
    b.box((X1 - 0.3, H1 / 2, fz), (0.6, H1, T), m["brick"], solid=True)          # the corner pier
    b.box((-0.85, 0.35, fz), (6.9, 0.7, T), m["front"], solid=True)               # stallriser
    b.box((-0.85, 1.75, fz), (6.8, 2.1, 0.06), m["glass"])
    b.hit((-0.85, 1.75, fz), (6.9, 2.1, 0.1))
    b.box((-0.85, 3.05, fz), (6.8, 0.5, 0.06), m["glass"])                        # transom lights
    b.box((-0.85, 2.82, fz + 0.03), (6.9, 0.08, 0.1), m["front"])
    b.box((0.9, 2.82, Z1 + 0.04), (8.4, 0.08, 0.06), m["front"])
    for px in (-4.3, -2.2, 0.05, 2.62):
        b.box((px, 1.65, Z1 + 0.03), (0.16, 3.3, 0.12), m["front"])
    b.box((0.0, 3.62, fz), (X1 - X0 - 1.2, 0.76, T), m["front"], solid=True)      # the fascia
    b.box((-0.9, 3.62, Z1 + 0.05), (5.8, 0.5, 0.04), m["sign_panel"])
    # the porch: glass on its west side, the door at its back, a gilt step edge
    b.box((RX0, 0.35, (RZ + Z1) / 2), (0.1, 0.7, Z1 - RZ), m["front"], solid=True)
    b.box((RX0, 1.75, (RZ + Z1) / 2), (0.05, 2.1, Z1 - RZ - 0.1), m["glass"])
    b.hit((RX0, 1.75, (RZ + Z1) / 2), (0.1, 2.1, Z1 - RZ))
    b.wall("x", RZ, RX0, X1 - 0.6, 3.3, m["front"], gaps=[(3.55, 1.3, 0.0, 2.4)], thick=0.12)
    b.box((3.55, 2.85, RZ), (1.2, 0.5, 0.05), m["glass"])
    b.box((2.95, 1.2, RZ - 0.45), (0.05, 2.35, 0.85), m["door"])                  # open, in
    b.box((3.55, 0.06, Z1 - 0.05), (1.6, 0.03, 0.1), m["gilt"])
    b.box(((RX0 + X1 - 0.6) / 2, 3.28, (RZ + Z1) / 2), (X1 - 0.6 - RX0, 0.06, Z1 - RZ), m["plaster"])  # porch ceiling
    # the boot on its bracket, off the corner pier
    b.beam((X1 + 0.05, 3.2, Z1 + 0.05), (X1 + 0.9, 3.2, Z1 + 0.9), 0.06, 0.06, m["iron"])
    b.beam((X1 + 0.05, 2.7, Z1 + 0.05), (X1 + 0.6, 3.2, Z1 + 0.6), 0.04, 0.04, m["iron"])
    b.box((X1 + 0.75, 2.75, Z1 + 0.75), (0.24, 0.7, 0.24), m["leather"])
    b.box((X1 + 0.62, 2.48, Z1 + 0.88), (0.5, 0.16, 0.24), m["leather"])
    b.box((X1 + 0.77, 3.12, Z1 + 0.77), (0.3, 0.06, 0.3), m["gilt"])

    # --- the side street (+X): the long window, a cellar hatch, brick ---
    ex = X1 - T / 2
    side_gaps = [(2.4, 3.6, 0.7, 2.9), (-4.4, 1.0, 1.0, 2.6)]
    b.wall("z", ex, Z0, Z1, H1, m["brick"], gaps=side_gaps, thick=T)
    window(b, "z", ex, 1, 2.4, 0.7, 2.9, 3.6, m, bars=2)
    window(b, "z", ex, 1, -4.4, 1.0, 2.6, 1.0, m)
    b.box((X1 + 0.05, 3.62, 2.6), (0.04, 0.45, 3.6), m["sign_panel"])
    b.box((X1 + 0.6, 0.12, -1.6), (1.1, 0.24, 1.4), m["iron"], solid=True)       # cellar hatch
    # --- the west wall: party wall, blank but for one small window high up ---
    wx = X0 + T / 2
    b.wall("z", wx, Z0, Z1, H1, m["brick"], gaps=[(-3.0, 0.9, 2.2, 3.2)], thick=T)
    window(b, "z", wx, -1, -3.0, 2.2, 3.2, 0.9, m, bars=0)
    # --- the back: the shop's back door open to the yard; the flat's door shut ---
    bz = Z0 + T / 2
    b.wall("x", bz, X0, X1, H1, m["brick"], gaps=[(-2.6, 1.2, 0.0, 2.3), (3.4, 1.0, 0.0, 2.2), (0.6, 1.1, 1.1, 2.6)], thick=T)
    window(b, "x", bz, -1, 0.6, 1.1, 2.6, 1.1, m)
    b.box((-2.6, 2.45, Z0 - 0.02), (1.5, 0.3, 0.1), m["brick_dark"])
    b.box((3.4, 1.1, Z0 - 0.02), (1.0, 2.2, 0.06), m["door"])
    b.hit((3.4, 1.1, Z0 + 0.15), (1.0, 2.2, 0.3))
    b.box((3.4, 2.55, Z0 - 0.45), (1.6, 0.08, 0.9), m["slate"])
    for zz in (Z0 - 0.82,):
        b.beam((2.7, 2.5, zz), (2.7, 2.1, Z0), 0.05, 0.05, m["iron"])
        b.beam((4.1, 2.5, zz), (4.1, 2.1, Z0), 0.05, 0.05, m["iron"])
    # --- the cornice: brown wood on brackets, a dentil band ---
    for x, z, sx, sz in ((0.0, Z1 + 0.05, X1 - X0 + 0.5, 0.5), (0.0, Z0 - 0.05, X1 - X0 + 0.5, 0.5),
                         (X0 - 0.05, -0.5, 0.5, Z1 - Z0 + 0.5), (X1 + 0.05, -0.5, 0.5, Z1 - Z0 + 0.5)):
        b.box((x, H1 + 0.3, z), (sx, 0.3, sz), m["cornice"])
        b.box((x, H1 + 0.08, z), (sx - 0.3 if sx > 1 else 0.3, 0.14, sz - 0.3 if sz > 1 else 0.3), m["trim"])
    for bx in (-4.6, -3.1, -1.4, 0.4, 2.0, 3.3, 4.6):
        b.box((bx, H1 + 0.05, Z1 + 0.18), (0.14, 0.35, 0.3), m["cornice"])
    for bz_ in (-6.4, -3.9, -1.2, 1.6, 4.1, 5.7):
        b.box((X1 + 0.18, H1 + 0.05, bz_), (0.3, 0.35, 0.14), m["cornice"])
    b.box((0.0, H1 / 2 + H1 / 2 + 0.2, -0.5), (X1 - X0 - 0.1, 0.5, Z1 - Z0 - 0.1), m["plaster"], solid=True)  # ceiling/floor

    # --- the mansard storey ---
    prism(b, (X0 - 0.05, X1 + 0.05, Z0 - 0.05, Z1 + 0.05, MB), (X0 + IN, X1 - IN, Z0 + IN, Z1 - IN, MT), m["slate"])
    b.box((0.0, MT + 0.06, -0.5), (X1 - X0 - 2 * IN + 0.1, 0.12, Z1 - Z0 - 2 * IN + 0.1), m["slate_dark"])
    tw, td = X1 - X0 - 2 * IN, Z1 - Z0 - 2 * IN
    for x, z, sx, sz in ((0.0, Z1 - IN, tw + 0.2, 0.2), (0.0, Z0 + IN, tw + 0.2, 0.2), (X0 + IN, -0.5, 0.2, td + 0.2), (X1 - IN, -0.5, 0.2, td + 0.2)):
        b.box((x, MT + 0.1, z), (sx, 0.2, sz), m["trim"])
    # dormers where the rooms are: two on the front of different widths, two on the side, one west, one back
    lean = 0.03
    dormer(b, "x", Z1 + 0.05 - lean, -2.9, 0.9, m)
    dormer(b, "x", Z1 + 0.05 - lean, 0.6, 1.7, m, sill=4.85)
    dormer(b, "z", X1 + 0.05 - lean, -3.6, 0.9, m)
    dormer(b, "z", X1 + 0.05 - lean, 1.3, 0.9, m, sill=4.95, head=6.25)
    dormer(b, "z", X0 - 0.05 + lean, 0.2, 0.8, m, sill=5.05, head=6.2)
    dormer(b, "x", Z0 - 0.05 + lean, -1.0, 1.1, m)
    # the chimney, at the back on the west, and a vent pipe
    b.box((-3.9, MT + 0.9, -5.2), (0.8, 2.0, 0.7), m["brick"])
    b.box((-3.9, MT + 1.95, -5.2), (0.95, 0.12, 0.85), m["brick_dark"])
    b.box((2.4, MT + 0.5, -2.0), (0.14, 1.0, 0.14), m["iron"])

    # --- inside the shop: counter with a way round, shelves of shoes, the bench, the machine ---
    b.box((-1.4, 0.5, 1.2), (6.6, 1.0, 0.7), m["wood"], solid=True)              # counter, x -4.7..1.9
    b.box((-1.4, 1.03, 1.2), (6.8, 0.06, 0.8), m["front"])
    b.box((-3.6, 1.2, 1.15), (0.45, 0.28, 0.35), m["iron"])                      # the till
    b.box((X0 + T + 0.2, 1.3, -1.8), (0.4, 2.6, 5.2), m["wood"], solid=True)     # shelves on the west wall
    for k, y in enumerate((0.5, 1.0, 1.5, 2.0)):
        b.box((X0 + T + 0.25, y, -1.8), (0.35, 0.03, 5.1), m["plaster"])
        for j in range(6):
            b.box((X0 + T + 0.25, y + 0.1, -4.1 + j * 0.9 + 0.15 * (k % 2)), (0.28, 0.17, 0.5),
                  m[("leather", "leather_b", "leather_c")[(j + k) % 3]])
    b.box((0.6, 0.45, Z0 + 0.75), (3.4, 0.9, 0.9), m["wood"], solid=True)        # the bench along the back
    b.wall("x", -5.4, 2.6, X1 - T, 3.9, m["plaster"], thick=0.12)                  # the flat's stair lobby
    b.wall("z", 2.6, Z0 + T, -5.4, 3.9, m["plaster"], thick=0.12)
    for lx in (-1.5, -0.7, 0.4, 1.9):
        b.box((lx, 1.0, Z0 + 0.7), (0.12, 0.2, 0.28), m["leather_b"])           # lasts
    b.box((3.6, 0.6, -3.4), (0.9, 1.2, 1.8), m["iron"], solid=True)              # the finishing machine
    for dz in (-0.6, 0.0, 0.6):
        b.seen.disc(bl((3.6, 1.35, -3.4 + dz)), 0.22, 0.08, m["leather_c"], axis="x", sides=8)
    b.box((-1.8, 0.4, -3.0), (0.4, 0.8, 0.4), m["wood"])                         # stool
    b.box((-0.5, 0.25, Z1 - 0.8), (4.6, 0.5, 0.6), m["front"])                   # the window's display step
    for k, sx in enumerate((-2.4, -1.5, -0.4, 0.5, 1.3)):
        b.box((sx, 0.6, Z1 - 0.8), (0.28, 0.2, 0.5), m[("leather", "leather_c", "leather_b")[k % 3]])
    b.hit((-0.5, 0.35, Z1 - 0.8), (4.6, 0.7, 0.6))
    for lz in (-3.5, 0.5, 3.6):
        b.box((0.0, 3.68, lz), (0.3, 0.12, 0.3), m["lamp"])
    # the yard: a bin, a bicycle against the wall
    b.box((1.8, 0.55, Z0 - 0.8), (0.8, 1.1, 0.7), m["door"], solid=True)
    b.seen.disc(bl((-4.0, 0.36, Z0 - 0.3)), 0.34, 0.04, m["iron"], axis="x", sides=10)
    b.seen.disc(bl((-4.0, 0.36, Z0 - 1.35)), 0.34, 0.04, m["iron"], axis="x", sides=10)
    b.beam((-4.0, 0.36, Z0 - 0.3), (-4.0, 0.85, Z0 - 0.85), 0.04, 0.04, m["door"])
    b.beam((-4.0, 0.85, Z0 - 0.85), (-4.0, 0.36, Z0 - 1.35), 0.04, 0.04, m["door"])

    notes = ("Oxgate north side, the second corner: the cobbler's. Dark red brick shop, 10 x 13 m, under a slate "
             "mansard storey (the flat, 7.3 m to its flat top) with six dormers placed where its rooms are, not in a "
             "row. Oxblood cast-iron shopfront; a step-free 1.3 m door at the back of a tiled porch at the +X end of "
             "the front, by the corner, under a boot sign on a bracket; a 4 m window turns on to the side street. "
             "Inside: a counter with a way round it, shelves of shoes, the bench and lasts, a finishing machine, "
             "the back door open to the yard. The flat's own back door is shut. Blank sign boards (sign_panel).")
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview(NAME, record["size_m"], shots=(("front", 40, 13), ("back", 205, 15)), middle=bl((0.0, 3.6, -0.5)))


if __name__ == "__main__":
    build()
