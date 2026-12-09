"""Steve's Food n Stuff, the country towns' grocer (the PC's item 377; walaby, 2026-12-09, afternoon:
"a competing grocery chain called Steve's Food n Stuff"; and "steves should only have like
three locations and maybe its in more of the rural towns and not the city").

Run with:  python art/build.py steves
Writes two models to mods/base/models/ and their records to art/data/:

  steves_mark    the mark alone, 1 m tall, facing south (+Z): a cream oval in a red rim, a red
                 apple on it with a brown stalk and a green leaf. For a modder's sign or a prop.
  steves_store   the shop, 20 x 14 m, in the Street's way of building (brick below, a painted
                 board front above): brick walls 4.6 m to the roof, a false front to 7.4 m with
                 a cornice, the red sign board across it with the mark and STEVE'S over FOOD N
                 STUFF in painted letters, two shop windows either side of a 2 m doorway at
                 x +0.8, a green awning, produce stands under the windows. Inside, one shop
                 floor: three aisles of shelves to the west, a short one and a wall shelf to the
                 east, a glass-doored cooler along the back wall, produce tables by the west
                 window, the till counter east of the door with its register, the mark on the
                 back wall. A shut door in the back. Zero on the ground at its middle; the front
                 wall at z +7. Walked in.

The brand's colours come from mods/base/brands/steves.json ("colors": board, letter, leaf,
apple, trim), so a mod that recolours the brand and runs this script recolours the shop.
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

with open(os.path.join(HERE, "..", "mods", "base", "brands", "steves.json"), encoding="utf-8") as f:
    BRAND = json.load(f)
C = BRAND["colors"]

COLOURS = {
    "board": C["board"], "letter": C["letter"], "leaf": C["leaf"], "apple": C["apple"], "trim": C["trim"],
    "stalk": "#5a3b22", "brick": "#8a4a36", "mortar": "#b9ab94", "cornice": "#e8e0cc", "glass": "#2b3d48",
    "frame": "#ede6d3", "roof": "#4d4f52", "floor": "#d6cfbe", "ceiling": "#efeadf", "shelf": "#c8c3b5",
    "wood": "#8b6440", "dark": "#1f2023", "metal": "#9aa0a5", "cooler": "#dfe3e6", "paper": "#f6f4ec",
    "goods_a": "#c8382c", "goods_b": "#e0a020", "goods_c": "#2e7d4f", "goods_d": "#3a6fb0", "goods_e": "#ece6d6",
    "goods_f": "#8a4fa0", "veg_green": "#4f8a2e", "veg_orange": "#e07a1e", "veg_red": "#b8221c", "veg_brown": "#8a6a3a",
}
GLOSSY = ("glass", "cooler", "floor", "apple")
GOODS = ["goods_a", "goods_b", "goods_c", "goods_d", "goods_e", "goods_f"]
VEG = ["veg_green", "veg_orange", "veg_red", "veg_brown"]


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8)
            for role, colour in COLOURS.items()}


def right_of(n):
    """The reader's right, on the ground, when looking at a face that faces n = (nx, nz)."""
    return (n[1], -n[0])


def mark(b, m, c, n, h, depth=0.08, solid=False):
    """Steve's mark, `h` tall, its face at c (x, y, z) facing n (nx, nz): a cream oval in a red rim,
    a red apple on it, a brown stalk, a green leaf."""
    cx, cy, cz = c
    nx, nz = n
    rx, rz = right_of(n)
    a, v = h * 0.42, h * 0.5                       # the oval's half-width and half-height
    steps = 20
    oval = [(a * math.cos(2 * math.pi * i / steps), cy + v * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
    b.extrude([(cx - nx * depth, cz - nz * depth), (cx, cz)], oval, m["board"], solid=solid)
    inner = [(a * 0.86 * math.cos(2 * math.pi * i / steps), cy + v * 0.88 * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
    off = 0.012 + h * 0.01
    b.extrude([(cx, cz), (cx + nx * off, cz + nz * off)], inner, m["letter"])

    def at(u, w, out):
        return (cx + rx * u + nx * out, cy + w, cz + rz * u + nz * out)

    # the apple: two lobes side by side and a round bottom, each a short disc, proud of the cream
    r = h * 0.2
    for du, dw, rr in ((-r * 0.42, -h * 0.02, r), (r * 0.42, -h * 0.02, r), (0.0, -h * 0.1, r * 0.92)):
        lobe = [(du + rr * math.cos(2 * math.pi * i / 16), cy + dw + rr * math.sin(2 * math.pi * i / 16)) for i in range(16)]
        b.extrude([(cx + nx * off, cz + nz * off), (cx + nx * (off + 0.03 + h * 0.02), cz + nz * (off + 0.03 + h * 0.02))], lobe, m["apple"])
    out = off + 0.04 + h * 0.03
    b.beam(at(0.0, h * 0.14, out), at(h * 0.03, h * 0.27, out), 0.02, h * 0.035, m["stalk"])
    b.beam(at(h * 0.03, h * 0.22, out), at(h * 0.19, h * 0.3, out), 0.02, h * 0.07, m["leaf"])


# Painted letters, strokes on a grid 4 wide and 6 tall (art/megacorp.py's, with the ones these
# words need, and the apostrophe one wide).
LETTERS = {
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "V": [((0, 6), (2, 0)), ((2, 0), (4, 6))],
    "F": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3, 3))],
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "D": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (4, 4.5)), ((4, 4.5), (4, 1.5)), ((4, 1.5), (3, 0)), ((3, 0), (0, 0))],
    "N": [((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))],
    "U": [((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 6))],
    "'": [((0.5, 6), (0.5, 4.4))],
    " ": [],
}
WIDE = {"'": 1.0}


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


# ---------------------------------------------------------------------------------------
# The mark alone.
m = start()
k = Build("steves_mark")
mark(k, m, (0, 0.5, 0.03), (0, 1), 1.0, depth=0.06, solid=True)
k.done("Steve's Food n Stuff's mark alone, 1 m tall: a cream oval in a red rim, a red apple with a brown stalk and a green leaf, facing south (+Z), "
       "its middle 0.5 m up. Colours from mods/base/brands/steves.json.", shots=(("front", 0, 0), ("back", 180, 0)), middle=bl((0, 0.5, 0)))


# ---------------------------------------------------------------------------------------
# The shop.
SX, SZ, SH, FRONT_H = 20.0, 14.0, 4.6, 7.4
W, E, N, S = -SX / 2, SX / 2, -SZ / 2, SZ / 2
T = 0.3
DOOR_X, DOOR_W, DOOR_H = 0.8, 2.0, 2.6
WIN = [(-5.2, 7.0), (6.2, 6.0)]              # the shop windows: (middle, width), sill 0.7, head 3.2
SILL, HEAD = 0.7, 3.2
AISLES = [-8.0, -5.0, -2.0]                  # long aisles along z, z -5 to +2.5
SHORT = (6.0, -5.0, -1.2)                    # a short one east of the till
TILL = (5.2, 3.0)                            # the counter's middle
GONDOLA_TOP = 1.9

m = start()
b = Build("steves_store")
gaps = [(DOOR_X, DOOR_W, 0.0, DOOR_H)] + [(x, w, SILL, HEAD) for x, w in WIN]
b.wall("x", S - T / 2, W, E, SH, m["brick"], gaps=gaps, thick=T)
b.wall("x", S - T / 2, W, E, FRONT_H, m["frame"], thick=T, bottom=SH)                 # the painted board front over the brick
b.box((0, FRONT_H + 0.12, S - T / 2 + 0.1), (SX + 0.6, 0.24, T + 0.5), m["cornice"], solid=True)
b.box((0, FRONT_H - 0.1, S - T / 2 + 0.05), (SX + 0.3, 0.12, T + 0.3), m["trim"])
b.box((0, SH + 0.05, S + 0.05), (SX + 0.2, 0.14, 0.22), m["cornice"])                # the string course where brick meets board
for x in (W + 0.2, E - 0.2):                                                            # pilasters at the corners
    b.box((x, FRONT_H / 2, S + 0.08), (0.45, FRONT_H, 0.25), m["cornice"], solid=True)
for x, w in WIN:                                                                        # the windows: glass, a painted frame, a sill
    b.box((x, (SILL + HEAD) / 2, S - T / 2), (w, HEAD - SILL, 0.05), m["glass"])
    b.hit((x, (SILL + HEAD) / 2, S - T / 2), (w, HEAD - SILL, 0.16))
    b.box((x, SILL - 0.05, S + 0.05), (w + 0.3, 0.1, 0.3), m["frame"], solid=True)
    b.box((x, HEAD + 0.06, S - 0.02), (w + 0.2, 0.12, 0.2), m["frame"])
    for xx in (x - w / 2, x + w / 2, x):
        b.box((xx, (SILL + HEAD) / 2, S - 0.02), (0.1, HEAD - SILL, 0.16), m["frame"])
    b.box((x, 2.25, S - 0.02), (w, 0.08, 0.14), m["frame"])
for side in (-1, 1):                                                                    # the door's frame; the doorway stays open
    b.box((DOOR_X + side * (DOOR_W / 2 + 0.06), DOOR_H / 2, S - T / 2), (0.12, DOOR_H, T + 0.06), m["frame"], solid=True)
b.box((DOOR_X, DOOR_H + 0.06, S - T / 2), (DOOR_W + 0.24, 0.12, T + 0.06), m["frame"], solid=True)
b.box((DOOR_X, (DOOR_H + 0.12 + SH) / 2, S - T / 2), (DOOR_W, SH - DOOR_H - 0.12, 0.05), m["glass"])  # the fanlight
b.box((DOOR_X, 0.02, S + 0.6), (DOOR_W + 0.8, 0.04, 1.2), m["cornice"])              # the step's worn slab
# The sign board across the false front.
BOARD_Y, BOARD_H, BOARD_W = 5.95, 2.5, 17.2
FACE = S + 0.12
b.box((0, BOARD_Y, S + 0.05), (BOARD_W + 0.3, BOARD_H + 0.3, 0.1), m["trim"], solid=True)
b.box((0, BOARD_Y, FACE), (BOARD_W, BOARD_H, 0.06), m["board"])
mark(b, m, (-6.3, BOARD_Y, FACE + 0.04), (0, 1), 2.1, depth=0.03)
paint(b, m["letter"], "STEVE'S", (1.6, BOARD_Y + 0.42, FACE + 0.05), (1, 0), 0.22, 0.16)
paint(b, m["letter"], "FOOD N STUFF", (1.6, BOARD_Y - 0.72, FACE + 0.05), (1, 0), 0.105, 0.085)
for x in (-6.0, 0.0, 6.0):                                                              # gooseneck lamps over the board
    b.beam((x, FRONT_H - 0.05, S + 0.15), (x, FRONT_H + 0.25, S + 0.8), 0.05, 0.05, m["dark"])
    b.box((x, FRONT_H + 0.2, S + 0.85), (0.35, 0.12, 0.3), m["dark"])
# The awning over the windows and the door, on brackets.
AW_Y, AW_D = 3.55, 2.0
b.slab([(W + 0.4, S + 0.1), (E - 0.4, S + 0.1), (E - 0.4, S + AW_D), (W + 0.4, S + AW_D)], AW_Y - 0.08, AW_Y,
       m["trim"], top_y=[AW_Y + 0.35, AW_Y + 0.35, AW_Y - 0.25, AW_Y - 0.25], bottom_y=[AW_Y + 0.27, AW_Y + 0.27, AW_Y - 0.33, AW_Y - 0.33])
b.box((0, AW_Y - 0.45, S + AW_D - 0.02), (SX - 0.8, 0.3, 0.04), m["letter"])          # its valance
for x in (W + 1.0, 0.0 - 1.4, E - 1.0):
    b.beam((x, AW_Y - 0.9, S + 0.05), (x, AW_Y + 0.2, S + AW_D - 0.15), 0.06, 0.06, m["dark"])
# Produce out front, under the windows: stepped stands of crates.
for x, w in WIN:
    for i in range(int(w // 1.2)):
        cx = x - w / 2 + 0.6 + i * 1.2 + (w % 1.2) / 2
        b.box((cx, 0.35, S + 0.55), (1.1, 0.7, 0.6), m["wood"], solid=True)
        b.box((cx, 0.73, S + 0.55), (1.0, 0.08, 0.5), m[VEG[i % len(VEG)]])
        b.box((cx, 0.7, S + 0.25), (1.1, 0.6, 0.06), m["wood"])
        b.box((cx, 1.03, S + 0.25), (1.0, 0.08, 0.3), m[VEG[(i + 2) % len(VEG)]])
# The other walls, brick, and the roof behind the false front.
b.wall("x", N + T / 2, W, E, SH, m["brick"], gaps=[(-6.0, 1.0, 0.0, 2.2)], thick=T)
b.box((-6.0, 1.1, N - 0.02), (1.0, 2.2, 0.06), m["dark"])                             # the back door (shut)
b.hit((-6.0, 1.1, N + T / 2), (1.0, 2.2, T))
b.wall("z", W + T / 2, N + T, S - T, SH + 0.5, m["brick"], thick=T)
b.wall("z", E - T / 2, N + T, S - T, SH + 0.5, m["brick"], thick=T)
b.box((0, SH + 0.15, N + T / 2), (SX, 0.3, T), m["cornice"])
b.box((0, SH + 0.1, 0), (SX - 2 * T, 0.2, SZ - 2 * T), m["roof"], solid=True)
for x in (W + 0.4, E - 0.4):
    b.box((x, 0.25, 0), (0.5, 0.5, SZ + 0.02), m["mortar"])                            # a plinth course
# Inside: one shop floor.
b.box((0, 0.02, 0), (SX - 2 * T, 0.04, SZ - 2 * T), m["floor"])
for i in range(-4, 5):                                                                  # a dark stripe in the lino every 2 m
    b.box((i * 2.0 + 1.0, 0.045, 0), (0.12, 0.01, SZ - 2 * T), m["veg_brown"])
b.box((0, SH - 0.25, 0), (SX - 2 * T, 0.06, SZ - 2 * T), m["ceiling"])
for x in (-6.0, 0.0, 6.0):
    b.box((x, SH - 0.3, -0.5), (0.4, 0.05, SZ - 4.0), m["paper"])                     # strip lights
mark(b, m, (-3.0, 3.4, N + T + 0.08), (0, 1), 1.0, depth=0.04)                       # the mark on the back wall, over the cooler
paint(b, m["board"], "STEVE'S", (0.6, 3.4, N + T + 0.06), (1, 0), 0.09, 0.07)


def gondola(x, z0, z1):
    """An aisle of shelves along z, goods on both sides, a red strip along its top."""
    mid, long = (z0 + z1) / 2, z1 - z0
    b.box((x, GONDOLA_TOP / 2, mid), (0.9, GONDOLA_TOP, long), m["shelf"], solid=True)
    i = int(abs(x) * 3 + z0 + 9)
    for side in (-1, 1):
        for row, y in enumerate((0.4, 0.9, 1.4)):
            b.box((x + side * 0.5, y, mid), (0.12, 0.32, long - 0.2), m[GOODS[(i + row + side) % len(GOODS)]])
    b.box((x, GONDOLA_TOP + 0.08, mid), (0.94, 0.16, long + 0.04), m["board"])


for x in AISLES:
    gondola(x, -4.6, 2.4)
gondola(SHORT[0], SHORT[1], SHORT[2])
# a wall shelf down the east wall
b.box((E - T - 0.3, 1.0, -1.5), (0.6, 2.0, 7.0), m["shelf"], solid=True)
for row, y in enumerate((0.45, 0.95, 1.45)):
    b.box((E - T - 0.62, y, -1.5), (0.06, 0.32, 6.8), m[GOODS[(row + 3) % len(GOODS)]])
# the cooler along the back wall: a white case, glass doors, goods behind them
b.box((-0.5, 1.05, N + T + 0.4), (15.0, 2.1, 0.8), m["cooler"], solid=True)
b.box((-0.5, 1.05, N + T + 0.82), (14.6, 1.8, 0.04), m["glass"])
for i in range(10):
    x = -7.5 + 0.75 + i * 1.5
    b.box((x, 1.05, N + T + 0.85), (0.06, 1.9, 0.05), m["metal"])
    b.box((x - 0.05, 1.05, N + T + 0.88), (0.04, 0.4, 0.04), m["dark"])                # a handle
    for row, y in enumerate((0.55, 1.05, 1.55)):
        b.box((x + 0.35, y, N + T + 0.7), (1.2, 0.28, 0.12), m[GOODS[(i + row) % len(GOODS)]])
# produce tables by the west window
for i, z in enumerate((4.6, 3.2)):
    b.box((-7.0, 0.45, z), (3.4, 0.9, 1.0), m["wood"], solid=True)
    for j in range(3):
        b.box((-8.1 + j * 1.1, 0.95, z), (1.0, 0.12, 0.85), m[VEG[(i + j) % len(VEG)]])
# the till: a counter east of the door, the register on it, a stool behind
tx, tz = TILL
b.box((tx, 0.5, tz), (3.0, 1.0, 0.8), m["wood"], solid=True)
b.box((tx, 1.02, tz), (3.1, 0.04, 0.9), m["board"])
b.box((tx + 0.7, 1.2, tz - 0.1), (0.45, 0.3, 0.4), m["dark"])                          # the register
b.box((tx + 0.7, 1.45, tz - 0.25), (0.35, 0.2, 0.05), m["cooler"])
b.box((tx - 0.6, 1.1, tz), (0.5, 0.12, 0.35), m["metal"])                              # the scale
b.box((tx - 1.2, 1.15, tz + 0.1), (0.35, 0.22, 0.3), m["goods_b"])                    # sweets by the till
b.box((tx + 0.3, 0.35, tz - 0.9), (0.4, 0.7, 0.4), m["metal"])                          # a stool, behind
b.done("Steve's Food n Stuff, the country towns' grocer: 20 x 14 m, brick walls to 4.6 m and a painted board false front to 7.4 m, the red sign board "
       "with the apple mark and STEVE'S over FOOD N STUFF, two shop windows and a 2 m doorway at x +0.8, a green awning, produce out front. Inside: "
       "three aisles and a short one, a wall shelf, a glass-doored cooler along the back wall, produce tables, the till east of the door. Walk-in. "
       "Zero on the ground at its middle; front wall at z +7. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 3.5, 0)))
