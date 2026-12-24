"""Omni Mart, the filling stations at the motorway exits outside the city (the PC's item 376; walaby,
2026-12-09, afternoon: "omni mart should be a competing gas station/mini mart"; and "I see omni mart
being along the highway exits outside the city directly competing with mega corp gas stations/mini marts").

Run with:  python art/build.py omni_mart
Writes two models to mods/base/models/ and their records to art/data/:

  omni_mart_mark     the mark alone, 1 m tall, facing south (+Z): a plum tile, a lime ring on it, a
                     white road running away through the ring, plum dashes up it. For a modder's
                     sign or a prop.
  omni_mart_station  the whole station, zero on the ground under the canopy's middle, the road side
                     at +Z: a concrete forecourt 32 x 32 m (z -26 to +6); a canopy 22 x 11 m on two
                     columns, its fascia plum with a lime stripe, OMNI MART and the mark on its road
                     face, lit panels under it (role "canopy_light"); two pump islands under it, two
                     pumps each; the tall sign at x -12, z +5: two posts to 17.5 m, the mark and OMNI
                     MART on a board that faces along x both ways (seen from the motorway behind it and
                     the road in front), a price panel below; and the shop behind the pumps, 16 x 10 m
                     (front wall at z -14), glass across its front either side of a 2 m doorway at x 0,
                     a fascia with the mark and the name. Inside: three shelves, coolers along the back
                     wall, the counter west of the door with its till, a coffee counter. Walked in.

The brand's colours come from mods/base/brands/omni_mart.json ("colors": tile, ring, road, dash,
trim), so a mod that recolours the brand and runs this script recolours the station.
Measured the game's way (art/lib/oc_game.py): x east, y up, z south.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

with open(os.path.join(HERE, "..", "mods", "base", "brands", "omni_mart.json"), encoding="utf-8") as f:
    BRAND = json.load(f)
C = BRAND["colors"]

COLOURS = {
    "tile": C["tile"], "ring": C["ring"], "road": C["road"], "dash": C["dash"], "trim": C["trim"],
    "concrete": "#a7a49c", "kerb": "#d8d5cc", "stripe": "#d9b23a", "column": "#e9e6df", "canopy_light": "#f7f4e8",
    "underside": "#dcdad3", "wall": "#e6e0d2", "glass": "#2b3d48", "frame": "#3a3d42", "roof": "#4d4f52",
    "floor": "#cfd2d0", "ceiling": "#efeee8", "shelf": "#c8c3b5", "dark": "#1f2023", "metal": "#9aa0a5",
    "cooler": "#dfe3e6", "hose": "#151515", "screen": "#7fd0c0", "wood": "#8b6440",
    "goods_a": "#c8382c", "goods_b": "#e0a020", "goods_c": "#2e7d4f", "goods_d": "#3a6fb0", "goods_e": "#ece6d6",
    "goods_f": "#8a4fa0",
}
GLOSSY = ("glass", "cooler", "floor", "tile", "screen")
GOODS = ["goods_a", "goods_b", "goods_c", "goods_d", "goods_e", "goods_f"]


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8)
            for role, colour in COLOURS.items()}


def right_of(n):
    """The reader's right, on the ground, when looking at a face that faces n = (nx, nz)."""
    return (n[1], -n[0])


def mark(b, m, c, n, h, depth=0.08, solid=False):
    """Omni Mart's mark, `h` tall, its face at c (x, y, z) facing n (nx, nz): a plum tile with rounded
    corners, a lime ring on it, a white road running away through the ring, wide at the bottom and a point near the top, plum dashes up it."""
    cx, cy, cz = c
    nx, nz = n
    half, rc = h * 0.5, h * 0.12
    tile = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(5):
            a = math.radians(a0 + i * 22.5)
            tile.append((qx * (half - rc) + rc * math.cos(a), cy + qy * (half - rc) + rc * math.sin(a)))
    b.extrude([(cx - nx * depth, cz - nz * depth), (cx, cz)], tile, m["tile"], solid=solid)
    off = 0.012 + h * 0.01
    out = off + 0.02 + h * 0.015
    path = [(cx + nx * off, cz + nz * off), (cx + nx * out, cz + nz * out)]
    ro, ri, steps = h * 0.38, h * 0.27, 24                    # the ring, in quads round its middle
    for i in range(steps):
        a0, a1 = 2 * math.pi * i / steps, 2 * math.pi * (i + 1) / steps
        quad = [(ro * math.cos(a0), cy + ro * math.sin(a0)), (ro * math.cos(a1), cy + ro * math.sin(a1)),
                (ri * math.cos(a1), cy + ri * math.sin(a1)), (ri * math.cos(a0), cy + ri * math.sin(a0))]
        b.extrude(path, quad, m["ring"])
    # the road: running away from the reader to the far side of the ring, wide at the bottom, a point
    # near the top, a little prouder than the ring; plum dashes up its middle, smaller as they go
    out2 = out + 0.01 + h * 0.01
    path2 = [(cx + nx * off, cz + nz * off), (cx + nx * out2, cz + nz * out2)]
    b.extrude(path2, [(-h * 0.2, cy - h * 0.3), (h * 0.2, cy - h * 0.3), (h * 0.015, cy + h * 0.2), (-h * 0.015, cy + h * 0.2)], m["road"])
    out3 = out2 + 0.005 + h * 0.005
    path3 = [(cx + nx * out2, cz + nz * out2), (cx + nx * out3, cz + nz * out3)]
    for y0, y1, w0, w1 in ((-0.26, -0.15, 0.022, 0.017), (-0.1, -0.02, 0.014, 0.011), (0.03, 0.09, 0.009, 0.007)):
        b.extrude(path3, [(-h * w0, cy + h * y0), (h * w0, cy + h * y0), (h * w1, cy + h * y1), (-h * w1, cy + h * y1)], m["dash"])


# Painted letters, strokes on a grid 4 wide and 6 tall (art/megacorp.py's way, with the ones these words need).
LETTERS = {
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "N": [((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))],
    "I": [((0.5, 0), (0.5, 6))],
    "A": [((0, 0), (0, 4.5)), ((0, 4.5), (2, 6)), ((2, 6), (4, 4.5)), ((4, 4.5), (4, 0)), ((0, 3), (4, 3))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    " ": [],
}
WIDE = {"I": 1.0}


def word_wide(word, unit):
    return (sum(WIDE.get(ch, 4.0) for ch in word) + (len(word) - 1) * 1.5) * unit


def paint(b, mat, word, centre, right, unit, stroke):
    """`word` in painted strokes on a face: `centre` its middle (x, y, z), `right` the reader's right (dx, dz)."""
    wide = word_wide(word, unit)

    def at(u, v):
        a = u * unit - wide / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    u0 = 0.0
    for ch in word:
        for (ua, va), (ub, vb) in LETTERS[ch]:
            b.beam(at(u0 + ua, va), at(u0 + ub, vb), 0.04, stroke, mat)
            for uu, vv in ((ua, va), (ub, vb)):
                b.box(at(u0 + uu, vv), (stroke, stroke, 0.04), mat)
        u0 += WIDE.get(ch, 4.0) + 1.5


def face_word(b, mat, word, centre, n, unit, stroke):
    paint(b, mat, word, centre, right_of(n), unit, stroke)


# ---------------------------------------------------------------------------------------
# The mark alone.
m = start()
k = Build("omni_mart_mark")
mark(k, m, (0, 0.5, 0.03), (0, 1), 1.0, depth=0.06, solid=True)
k.done("Omni Mart's mark alone, 1 m tall: a plum tile, a lime ring, a white road running away through it, facing south (+Z), "
       "its middle 0.5 m up. Colours from mods/base/brands/omni_mart.json.", shots=(("front", 0, 0), ("back", 180, 0)), middle=bl((0, 0.5, 0)))


# ---------------------------------------------------------------------------------------
# The station, in four models that share one origin (the ground under the canopy's middle, the road
# side at +Z), so a block scene stands them with one transform: each is its own piece there, with its
# own box in the far view (core/block_scene.gd), and only the shop is walked into.
SHOTS = (("front", 20, 12), ("back", 200, 12))
m = start()
b = Build("omni_mart_forecourt")

# The forecourt, and the drive's painted arrows.
b.box((0, 0.03, -10.0), (32.0, 0.06, 32.0), m["concrete"], solid=True)
for x in (-8.0, 8.0):
    b.box((x, 0.065, 4.5), (0.25, 0.01, 2.0), m["kerb"])
    b.beam((x - 0.5, 0.065, 3.7), (x, 0.065, 3.2), 0.25, 0.01, m["kerb"])
    b.beam((x + 0.5, 0.065, 3.7), (x, 0.065, 3.2), 0.25, 0.01, m["kerb"])
for i in range(7):                                           # parking bays in front of the shop
    x = -9.0 + i * 3.0
    b.box((x, 0.065, -11.5), (0.15, 0.01, 4.5), m["kerb"])
b.done("Omni Mart's forecourt: concrete, 32 x 32 m, z -26 to +6 round the canopy's middle, painted arrows in from the road (+Z) and "
       "parking bays before the shop. Solid.", shots=SHOTS, middle=bl((0, 0.0, -10.0)))

# The pump islands and their pumps, under the canopy.
m = start()
b = Build("omni_mart_canopy")
ISLANDS = (-5.5, 5.5)
CAN_Y, CAN_H, CAN_X, CAN_Z = 5.2, 0.95, 22.0, 11.0
for ix in ISLANDS:
    b.box((ix, 0.12, 0.0), (7.0, 0.24, 1.5), m["kerb"], solid=True)
    for e in (-1, 1):
        b.box((ix + e * 3.4, 0.25, 0.0), (0.35, 0.5, 1.6), m["stripe"], solid=True)       # bollard ends
    b.box((ix, CAN_Y / 2, 0.0), (0.45, CAN_Y, 0.45), m["column"], solid=True)            # the canopy's column
    for px in (ix - 1.9, ix + 1.9):
        b.box((px, 1.1, 0.0), (1.0, 1.75, 0.6), m["tile"], solid=True)
        b.box((px, 2.05, 0.0), (1.05, 0.2, 0.65), m["ring"])
        for side in (-1, 1):
            b.box((px, 1.45, side * 0.31), (0.6, 0.3, 0.02), m["screen"])
            b.box((px, 0.8, side * 0.31), (0.7, 0.18, 0.02), m["road"])
            b.box((px + 0.42, 1.0, side * 0.35), (0.1, 0.35, 0.08), m["dark"])         # the nozzle in its holster
            b.beam((px + 0.42, 0.85, side * 0.35), (px + 0.3, 0.3, side * 0.42), 0.05, 0.05, m["hose"])

# The canopy: a white underside with lit panels, a plum fascia with a lime stripe all round.
b.box((0, CAN_Y + 0.05, 0), (CAN_X - 0.3, 0.1, CAN_Z - 0.3), m["underside"], solid=True)
b.box((0, CAN_Y + CAN_H / 2 + 0.05, 0), (CAN_X - 0.6, CAN_H - 0.1, CAN_Z - 0.6), m["roof"], solid=True)
for x in (-7.5, -2.5, 2.5, 7.5):
    for z in (-2.5, 2.5):
        b.box((x, CAN_Y - 0.01, z), (2.2, 0.04, 1.0), m["canopy_light"])
fy = CAN_Y + CAN_H / 2
for z in (-CAN_Z / 2, CAN_Z / 2):
    b.box((0, fy, z), (CAN_X, CAN_H, 0.12), m["tile"], solid=True)
    b.box((0, fy - 0.22, z + (0.07 if z > 0 else -0.07)), (CAN_X, 0.16, 0.03), m["ring"])
for x in (-CAN_X / 2, CAN_X / 2):
    b.box((x, fy, 0), (0.12, CAN_H, CAN_Z), m["tile"], solid=True)
    b.box((x + (0.07 if x > 0 else -0.07), fy - 0.22, 0), (0.03, 0.16, CAN_Z), m["ring"])
    mark(b, m, (x + (0.1 if x > 0 else -0.1), fy + 0.06, 0.0), (1 if x > 0 else -1, 0), 0.7, depth=0.03)
FZ = CAN_Z / 2 + 0.08
mark(b, m, (-6.2, fy + 0.06, FZ), (0, 1), 0.8, depth=0.03)
face_word(b, m["road"], "OMNI MART", (0.8, fy + 0.1, FZ + 0.03), (0, 1), 0.085, 0.07)

b.done("Omni Mart's canopy, 22 x 11 m at 5.2 m on two columns, over two islands of two pumps each; its plum fascia with a lime stripe, "
       "the mark on its ends, the mark and OMNI MART on its road face (+Z). Lit roles: canopy_light, ring, road (core/blocks/glow.gd).",
       shots=SHOTS, middle=bl((0, 3.0, 0)))

# The tall sign, for the motorway: two posts, the board up top facing along x both ways, a price panel.
m = start()
b = Build("omni_mart_sign")
SX, SZ = -12.0, 5.0
POST_H, BOARD_Y, BOARD_H, BOARD_W = 17.5, 15.4, 4.2, 4.4
b.box((SX, 0.3, SZ), (1.4, 0.6, 3.6), m["concrete"], solid=True)
for dz in (-1.3, 1.3):
    b.box((SX, POST_H / 2, SZ + dz), (0.35, POST_H, 0.35), m["trim"], solid=True)
b.box((SX, BOARD_Y, SZ), (0.5, BOARD_H, BOARD_W), m["tile"], solid=True)
b.box((SX, BOARD_Y + BOARD_H / 2 + 0.1, SZ), (0.6, 0.2, BOARD_W + 0.2), m["ring"])
b.box((SX, BOARD_Y - BOARD_H / 2 - 0.1, SZ), (0.6, 0.2, BOARD_W + 0.2), m["ring"])
PRICE_Y, PRICE_H = 11.6, 2.6
b.box((SX, PRICE_Y, SZ), (0.4, PRICE_H, BOARD_W - 0.4), m["road"], solid=True)
for e in (-1, 1):
    face = SX + e * 0.26
    n = (e, 0)
    mark(b, m, (face, BOARD_Y + 0.65, SZ), n, 2.3, depth=0.02)
    face_word(b, m["road"], "OMNI MART", (face + e * 0.03, BOARD_Y - 1.35, SZ), n, 0.075, 0.07)
    for i, y in enumerate((PRICE_Y + 0.75, PRICE_Y, PRICE_Y - 0.75)):            # three rows of prices: dark bars
        b.box((face, y, SZ - 0.9), (0.04, 0.45, 1.4), m["tile"])
        b.box((face, y, SZ + 0.85), (0.04, 0.5, 1.6), m["dark"])
        for d in range(3):
            b.box((face + e * 0.02, y, SZ + 0.35 + d * 0.5), (0.03, 0.34, 0.3), m["stripe"])

b.done("Omni Mart's tall sign at x -12, z +5 of the station: two posts to 17.5 m, a plum board facing along x both ways with the mark "
       "and OMNI MART, a price panel under it. Lit roles: ring, road.", shots=(("front", 90, 0), ("back", 270, 0)), middle=bl((SX, 9.0, SZ)))

# The shop, behind the pumps: 16 x 10 m, glass across the front, a fascia with the mark and the name.
m = start()
b = Build("omni_mart_shop")
W, E, N, S = -8.0, 8.0, -24.0, -14.0
SH, T = 4.2, 0.3
DOOR_W, DOOR_H = 2.0, 2.5
gaps = [(0.0, DOOR_W, 0.0, DOOR_H), (-4.3, 5.8, 0.5, 3.0), (4.3, 5.8, 0.5, 3.0)]
b.wall("x", S - T / 2, W, E, SH, m["wall"], gaps=gaps, thick=T)
for x in (-4.3, 4.3):
    b.box((x, 1.75, S - T / 2), (5.8, 2.5, 0.05), m["glass"])
    b.hit((x, 1.75, S - T / 2), (5.8, 2.5, 0.16))
    for xx in (x - 2.9, x - 1.0, x + 1.0, x + 2.9):
        b.box((xx, 1.75, S - 0.02), (0.1, 2.5, 0.16), m["frame"])
    b.box((x, 0.47, S - 0.02), (5.8, 0.08, 0.2), m["frame"])
    b.box((x, 3.03, S - 0.02), (5.8, 0.08, 0.2), m["frame"])
for side in (-1, 1):
    b.box((side * (DOOR_W / 2 + 0.06), DOOR_H / 2, S - T / 2), (0.12, DOOR_H, T + 0.06), m["frame"], solid=True)
b.box((0, DOOR_H + 0.06, S - T / 2), (DOOR_W + 0.24, 0.12, T + 0.06), m["frame"], solid=True)
b.box((0, (DOOR_H + 0.12 + 3.03) / 2, S - T / 2), (DOOR_W, 3.03 - DOOR_H - 0.12, 0.05), m["glass"])
b.box((0, 4.75, S + 0.12), (E - W + 0.4, 1.3, 0.25), m["tile"], solid=True)          # the fascia over the glass
b.box((0, 4.18, S + 0.26), (E - W + 0.4, 0.14, 0.04), m["ring"])
mark(b, m, (-4.6, 4.8, S + 0.26), (0, 1), 1.05, depth=0.02)
face_word(b, m["road"], "OMNI MART", (1.2, 4.82, S + 0.29), (0, 1), 0.12, 0.09)
b.box((0, 0.05, S + 1.2), (E - W, 0.1, 2.4), m["kerb"], solid=True)                  # the walk in front, a low step
b.wall("x", N + T / 2, W, E, SH, m["wall"], gaps=[(5.5, 1.0, 0.0, 2.2)], thick=T)
b.box((5.5, 1.1, N - 0.02), (1.0, 2.2, 0.06), m["dark"])                            # the back door (shut)
b.hit((5.5, 1.1, N + T / 2), (1.0, 2.2, T))
b.wall("z", W + T / 2, N + T, S - T, SH, m["wall"], thick=T)
b.wall("z", E - T / 2, N + T, S - T, SH, m["wall"], thick=T)
b.box((0, SH + 0.1, (N + S) / 2), (E - W, 0.2, S - N), m["roof"], solid=True)
b.box((0, SH + 0.45, N + 0.15), (E - W, 0.5, 0.3), m["tile"])                        # parapet
for x in (W + 0.15, E - 0.15):
    b.box((x, SH + 0.45, (N + S) / 2), (0.3, 0.5, S - N), m["tile"])
for x in (W - 0.02, E + 0.02):                                                      # the stripe round the sides
    b.box((x, 3.6, (N + S) / 2), (0.03, 0.18, S - N), m["ring"])
# Inside.
b.box((0, 0.02, (N + S) / 2), (E - W - 2 * T, 0.04, S - N - 2 * T), m["floor"])
b.box((0, SH - 0.25, (N + S) / 2), (E - W - 2 * T, 0.06, S - N - 2 * T), m["ceiling"])
for x in (-4.0, 0.0, 4.0):
    b.box((x, SH - 0.3, -19.0), (0.4, 0.05, 7.0), m["canopy_light"])                  # strip lights
for x in (1.5, 4.0, 6.5):                                                            # three shelves east of the door
    b.box((x, 0.8, -19.8), (0.9, 1.6, 4.6), m["shelf"], solid=True)
    for side in (-1, 1):
        for row, y in enumerate((0.4, 0.85, 1.3)):
            b.box((x + side * 0.5, y, -19.8), (0.12, 0.3, 4.4), m[GOODS[(int(x) + row + side) % len(GOODS)]])
    b.box((x, 1.66, -19.8), (0.94, 0.12, 4.64), m["tile"])
b.box((0.5, 1.05, N + T + 0.4), (14.0, 2.1, 0.8), m["cooler"], solid=True)          # coolers along the back
b.box((0.5, 1.05, N + T + 0.82), (13.6, 1.8, 0.04), m["glass"])
for i in range(9):
    x = -6.0 + 0.75 + i * 1.5
    b.box((x, 1.05, N + T + 0.85), (0.06, 1.9, 0.05), m["metal"])
    for row, y in enumerate((0.55, 1.05, 1.55)):
        b.box((x + 0.35, y, N + T + 0.7), (1.2, 0.28, 0.12), m[GOODS[(i + row) % len(GOODS)]])
mark(b, m, (-3.0, 3.2, N + T + 0.06), (0, 1), 0.8, depth=0.03)
b.box((-4.6, 0.5, -16.8), (3.6, 1.0, 0.8), m["tile"], solid=True)                   # the counter, west of the door
b.box((-4.6, 1.02, -16.8), (3.7, 0.04, 0.9), m["shelf"])
b.box((-3.8, 1.2, -16.9), (0.45, 0.3, 0.4), m["dark"])                               # the till
b.box((-3.8, 1.45, -17.05), (0.35, 0.2, 0.05), m["screen"])
b.box((-6.2, 1.25, -16.9), (0.6, 0.4, 0.4), m["goods_b"])                            # sweets and lighters by the till
b.box((-4.6, 1.5, -18.6), (3.6, 1.8, 0.4), m["shelf"], solid=True)                   # the cigarette wall behind it
b.box((-6.8, 0.5, -21.5), (0.8, 1.0, 3.0), m["wood"], solid=True)                     # the coffee counter on the west wall
b.box((-6.8, 1.2, -21.0), (0.5, 0.5, 0.4), m["dark"])
b.box((-6.8, 1.2, -22.2), (0.4, 0.4, 0.3), m["metal"])
# Out front: the ice chest, the bin, the air line.
b.box((-6.6, 0.55, S + 0.9), (1.5, 1.0, 0.8), m["road"], solid=True)
b.box((-6.6, 0.75, S + 1.31), (1.3, 0.3, 0.02), m["goods_d"])
b.box((6.8, 0.5, S + 0.9), (0.6, 1.0, 0.6), m["dark"], solid=True)
b.box((E + 0.6, 0.75, S + 1.2), (0.5, 1.5, 0.4), m["tile"], solid=True)                  # the air line
b.box((E + 0.6, 1.3, S + 1.41), (0.4, 0.3, 0.02), m["road"])

b.done("Omni Mart's shop, 16 x 10 m behind the pumps (front wall at z -14 of the station, facing +Z), glass either side of a 2 m doorway "
       "at x 0, a fascia with the mark and OMNI MART; inside three shelves, coolers along the back, the counter and till west of the door, "
       "a coffee counter. Walk-in. An ice chest, a bin and the air line out front. Lit roles: canopy_light (its strip lights), ring, road.",
       shots=SHOTS, middle=bl((0, 2.5, -19.0)))
