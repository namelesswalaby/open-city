"""Megacorp, the city's conglomerate, and Mega Mart, its big retail store (item 271; walaby,
2026-12-08: "maybe there's a megacorp called Megacorp and their logo is an M inside of a circle";
"a big retail store thats like mega mart or something, maybe they have a big tower downtown").

Run with:  python art/build.py megacorp
Writes eight models to mods/base/models/ and their records to art/data/:

  megacorp_mark       the mark alone, 1 m across, facing south (+Z): a navy disc, a gold ring
                      inside its edge and a white M. For a modder's sign or a prop.
  mega_mart_store     the store: a box 64 x 36 m, 10 m to the roof, a navy band along the
                      top of its front, a raised navy panel over the entrance with the mark
                      and MEGA MART in tubes, a glass entrance 20 m wide with a 4 m doorway
                      under a canopy, bollards before it. Inside, one wide shop floor:
                      ten aisles of shelves full of goods, six checkouts by the door, two
                      pallets of the brand's own goods, the mark on the back wall. A shut
                      goods door in the east wall, a shut fire door in the back.
                      Zero on the ground at its middle; the front wall at z +18. Walked in.
  mega_mart_sign      the plaza's pylon by the road (item 282): two legs, a crown with the mark
                      4.4 m across facing east and west (along the street), MEGA MART under
                      it, and four made-up tenants' panels below.
  mega_mart_billboard a billboard on two legs, 9 x 4.2 m, facing south: the mark and
                      MEGA MART on white. Its back is plain.
  megacorp_billboard  the same with MEGACORP.
  megacorp_van        a parked delivery van, 6.4 m long (along z, its cab to +Z), white
                      with a navy stripe, the mark on both sides. It stands; it is not driven.
  megacorp_tower      the head office: 28 x 28 m, 108 m to the top of its crown, a mast to
                      118. A glazed lobby 6 m tall with a 3 m doorway in its south front, a
                      reception desk and the lift core inside; 23 floors of glass and dark
                      bands over it; a navy crown with the mark lit on all four faces and a
                      gold ring of light round its top. Zero on the ground at its middle; the
                      lobby's front at z +14. The lobby is walked in.
  megacorp_sign       the low stone sign before the tower: 9 m long, the mark and MEGACORP
                      in lit letters, facing south.

The brand's colours come from mods/base/brands/megacorp.json ("colors": disc, letter, ring),
so a mod that recolours the brand and runs this script recolours every mark.
Measured the game's way (art/lib/oc_game.py): x east, y up, z south.

Lit roles (the scenes' core/blocks/glow.gd lights them): "neon_mark" (the M), "neon_ring" (the
ring and the crown's band), "neon_word" (the words), "neon_red" (the mast's tip), "neon_window" (the tower's lit offices,
about one window bay in four, at a low glow).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

with open(os.path.join(HERE, "..", "mods", "base", "brands", "megacorp.json"), encoding="utf-8") as f:
    BRAND = json.load(f)
C = BRAND["colors"]

COLOURS = {
    "mark_disc": C["disc"], "mark_letter": C["letter"], "mark_ring": C["ring"],
    "neon_mark": C["letter"], "neon_ring": C["ring"], "neon_word": C["letter"], "neon_red": "#ff2a20", "neon_window": "#ffe2a8",
    "band": C["disc"], "stripe": C["ring"],
    "wall": "#e4e1d8", "trim": "#d9dcde", "glass": "#2a3e4c", "roof": "#5a5d60", "floor": "#dcd9d2",
    "concrete": "#b4b1a9", "dark": "#1c1d20", "metal": "#9da3a8", "shelf": "#c9ccd0", "card": "#b08d5c",
    "goods_a": "#c8382c", "goods_b": "#e0a020", "goods_c": "#2e7d4f", "goods_d": "#3a6fb0", "goods_e": "#ece6d6",
    "spandrel": "#1d2a38", "tower_glass": "#3d5a73", "stone": "#c9c3b5", "paper": "#f4f3ee", "tyre": "#18181a",
}
GLOSSY = ("glass", "tower_glass", "neon_mark", "neon_ring", "neon_word", "neon_red", "floor", "mark_disc")
GOODS = ["goods_a", "goods_b", "goods_c", "goods_d", "goods_e", "band"]


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8)
            for role, colour in COLOURS.items()}


def right_of(n):
    """The reader's right, on the ground, when looking at a face that faces n = (nx, nz)."""
    return (n[1], -n[0])


def mark(b, m, c, n, r, lit=False, depth=0.12, solid=False):
    """The Megacorp mark: a navy disc of radius r whose face is at c (x, y, z) facing n (nx, nz),
    a gold ring inside its edge and a white M. lit: the ring and the M are the glowing roles."""
    cx, cy, cz = c
    nx, nz = n
    rx, rz = right_of(n)
    steps = 24 if r >= 1.5 else 12 if r < 0.5 else 16      # fewer sides on the small ones (the frame rate is short)
    disc = [(r * math.cos(2 * math.pi * i / steps), cy + r * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
    b.extrude([(cx - nx * depth, cz - nz * depth), (cx, cz)], disc, m["mark_disc"], solid=solid)
    off = 0.02 + r * 0.02

    def at(u, v):
        return (cx + rx * u + nx * off, cy + v, cz + rz * u + nz * off)

    ring_m = m["neon_ring" if lit else "mark_ring"]
    letter_m = m["neon_mark" if lit else "mark_letter"]
    t = r * 0.07
    rr = r * 0.86
    pts = [at(rr * math.cos(2 * math.pi * i / steps), rr * math.sin(2 * math.pi * i / steps)) for i in range(steps + 1)]
    for a, z in zip(pts, pts[1:]):
        b.beam(a, z, t, t, ring_m)
    t = r * 0.11
    w, h = r * 0.42, r * 0.40
    strokes = [(-w, -h), (-w, h), (0.0, -h * 0.15), (w, h), (w, -h)]
    for (ua, va), (ub, vb) in zip(strokes, strokes[1:]):
        b.beam(at(ua, va), at(ub, vb), t, t, letter_m)
    for u, v in strokes:
        b.box(at(u, v), (t, t, t), letter_m)


# Letters in tubes, strokes on a grid 4 wide and 6 tall (the mall's, art/mall.py, and five more).
LETTERS = {
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "G": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 3)), ((4, 3), (2, 3))],
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
    # item 282: the rest the plaza's tenants need
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    "N": [((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))],
    "I": [((2, 0), (2, 6)), ((1, 0), (3, 0)), ((1, 6), (3, 6))],
    "L": [((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "H": [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 3), (4, 3))],
    "W": [((0, 6), (1, 0)), ((1, 0), (2, 3)), ((2, 3), (3, 0)), ((3, 0), (4, 6))],
    "K": [((0, 0), (0, 6)), ((4, 6), (0, 3)), ((0, 3), (4, 0))],
    "D": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (4, 4.5)), ((4, 4.5), (4, 1.5)), ((4, 1.5), (3, 0)), ((3, 0), (0, 0))],
    "U": [((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 6))],
    "Y": [((0, 6), (2, 3)), ((4, 6), (2, 3)), ((2, 3), (2, 0))],
    "V": [((0, 6), (2, 0)), ((2, 0), (4, 6))],
    "F": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3, 3))],
    " ": [],
}


def tubes(b, mat, word, centre, right, unit, tube=0.11):
    """`word` in tubes on a face: `centre` the word's middle (x, y, z), `right` the reader's
    right as (dx, dz) on the ground, `unit` the grid's step in metres."""
    wide = (len(word) * 4 + (len(word) - 1) * 1.5) * unit

    def at(u, v):
        a = u * unit - wide / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    for n, ch in enumerate(word):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            b.beam(at(u0 + ua, va), at(u0 + ub, vb), tube, tube, mat)
            for uu, vv in ((ua, va), (ub, vb)):
                b.box(at(u0 + uu, vv), (tube, tube, tube), mat)


def word_wide(word, unit):
    return (len(word) * 4 + (len(word) - 1) * 1.5) * unit


def bollards(b, m, z, xs=(-2.1, -0.7, 0.7, 2.1)):
    """Steel bollards before a doorway, 1.4 m apart: a person walks between, a car does not."""
    for x in xs:
        b.box((x, 0.5, z), (0.25, 1.0, 0.25), m["metal"], solid=True)
        b.box((x, 0.85, z), (0.27, 0.12, 0.27), m["stripe"])


def glazed(b, m, x0, x1, z, top, door=None, door_top=2.8):
    """A glass front from x0 to x1 at z, `top` high, with an open doorway (centre, width)."""
    spans = [(x0, x1)] if door is None else [(x0, door[0] - door[1] / 2), (door[0] + door[1] / 2, x1)]
    for a, c in spans:
        if c - a < 0.05:
            continue
        b.box(((a + c) / 2, (0.3 + top) / 2, z), (c - a, top - 0.3, 0.05), m["glass"])
        b.hit(((a + c) / 2, (0.3 + top) / 2, z), (c - a, top - 0.3, 0.16))
        b.box(((a + c) / 2, 0.15, z), (c - a, 0.3, 0.3), m["dark"], solid=True)
    if door is not None:
        b.box((door[0], (door_top + top) / 2, z), (door[1] + 0.2, top - door_top, 0.05), m["glass"])
        b.hit((door[0], (door_top + top) / 2, z), (door[1] + 0.2, top - door_top, 0.16))
        for side in (-1, 1):
            b.box((door[0] + side * (door[1] / 2 + 0.08), door_top / 2, z), (0.14, door_top, 0.22), m["trim"], solid=True)
        b.box((door[0], door_top + 0.05, z), (door[1] + 0.3, 0.12, 0.22), m["trim"], solid=True)
    x = x0 + 2.0
    while x < x1 - 0.5:                                                      # mullions
        if door is None or abs(x - door[0]) > door[1] / 2 + 0.3:
            b.box((x, top / 2, z + 0.04), (0.12, top, 0.18), m["trim"], solid=True)
        x += 2.5


T = 0.3

# ---------------------------------------------------------------------------------------
# The mark alone.
m = start()
k = Build("megacorp_mark")
mark(k, m, (0, 0.5, 0.03), (0, 1), 0.5, depth=0.06, solid=True)
k.done("The Megacorp mark alone: a navy disc 1 m across, a gold ring inside its edge and a white M, facing south (+Z), its middle 0.5 m up. "
       "Colours from mods/base/brands/megacorp.json.", shots=(("front", 0, 0), ("back", 180, 0)), middle=bl((0, 0.5, 0)))


# ---------------------------------------------------------------------------------------
# The Mega Mart store.
SX, SZ, SH = 64.0, 36.0, 10.0
W, E, N, S = -SX / 2, SX / 2, -SZ / 2, SZ / 2
GLASS_W = 20.0
DOOR = (0.0, 4.0)
AISLES = [-28.0, -22.0, -16.0, -10.0, 10.0, 16.0, 22.0, 28.0]   # long aisles, z -15 to +4
SHORT_AISLES = [-4.0, 4.0]                                     # short ones either side of the walk in, z -15 to -4
CHECKOUTS = [-22.0, -17.0, -12.0, 12.0, 17.0, 22.0]
CHECKOUT_Z = 10.0
PALLETS = [-6.0, 6.0]
PALLET_Z = 8.0

m = start()
b = Build("mega_mart_store")
b.wall("x", S - T / 2, W, E, SH, m["wall"], gaps=[(0.0, GLASS_W, 0.0, 6.0)], thick=T)
glazed(b, m, -GLASS_W / 2, GLASS_W / 2, S - T / 2, 6.0, door=DOOR, door_top=3.0)
b.box((0, SH - 0.9, S + 0.1), (SX, 1.8, 0.2), m["band"])                              # the navy band along the front's top
b.box((0, 9.6, S + 0.35), (32.0, 5.2, 0.6), m["band"], solid=True)                   # the raised panel over the entrance, to 12.2 m
b.box((0, 12.3, S + 0.35), (32.4, 0.2, 0.8), m["stripe"])
mark(b, m, (-12.5, 9.6, S + 0.7), (0, 1), 2.1, lit=True)
tubes(b, m["neon_word"], "MEGA MART", (3.5, 9.6, S + 0.75), (1, 0), 0.42, tube=0.16)
b.box((0, 4.2, S + 2.0), (GLASS_W + 2.0, 0.3, 4.0), m["trim"], solid=True)          # the canopy over the entrance
b.box((0, 4.0, S + 4.0), (GLASS_W + 2.0, 0.4, 0.1), m["band"])
for side in (-1, 1):
    b.box((side * (GLASS_W / 2 + 0.6), 2.05, S + 3.7), (0.3, 4.1, 0.3), m["metal"], solid=True)
b.box((0, 0.03, S + 2.0), (GLASS_W + 2.0, 0.06, 4.0), m["concrete"])
bollards(b, m, S + 5.0)
b.wall("x", N + T / 2, W, E, SH, m["wall"], thick=T)
b.box((20.0, 1.05, N - 0.02), (1.8, 2.1, 0.06), m["dark"])                            # a fire door (shut)
b.wall("z", W + T / 2, N + T, S - T, SH, m["wall"], thick=T)
b.wall("z", E - T / 2, N + T, S - T, SH, m["wall"], thick=T)
b.box((E + 0.02, 2.0, -8.0), (0.06, 4.0, 4.0), m["metal"])                           # the goods door in the east wall (shut)
b.box((E + 0.05, 4.3, -8.0), (0.1, 0.3, 4.4), m["stripe"])
b.box((0, SH - 0.1, 0), (SX, 0.2, SZ), m["roof"], solid=True)
for along, at, a, c in (("x", N - 0.05, W - 0.05, E + 0.05), ("z", W - 0.05, N, S), ("z", E + 0.05, N, S)):
    b.wall(along, at, a, c, SH + 0.6, m["band"], thick=0.1, bottom=SH - 1.2, solid=False)
# Inside: one wide shop floor.
b.box((0, 0.02, 0), (SX - 2 * T, 0.04, SZ - 2 * T), m["floor"])
b.box((0, SH - 0.35, 0), (SX - 2 * T, 0.1, SZ - 2 * T), m["trim"])                    # the ceiling
for x in (-24.0, -8.0, 8.0, 24.0):                                                    # light strips in the ceiling
    b.box((x, SH - 0.42, 0), (0.6, 0.05, SZ - 6.0), m["paper"])
mark(b, m, (0, 6.0, N + T + 0.13), (0, 1), 2.5)                                       # the mark on the back wall
b.box((0, 3.0, N + T + 0.03), (40.0, 0.5, 0.05), m["band"])


def gondola(x, z0, z1):
    """An aisle of shelves along z, full of goods on both sides, a navy strip along its top."""
    mid, long = (z0 + z1) / 2, z1 - z0
    b.box((x, 0.95, mid), (1.0, 1.9, long), m["shelf"], solid=True)
    i = int(abs(x) * 7 + z0)
    for side in (-1, 1):
        for row, y in enumerate((0.45, 0.95, 1.45)):
            b.box((x + side * 0.55, y, mid), (0.12, 0.34, long - 0.2), m[GOODS[(i + row + side) % len(GOODS)]])
    b.box((x, 2.0, mid), (1.04, 0.2, long + 0.04), m["band"])


for x in AISLES:
    gondola(x, -15.0, 4.0)
for x in SHORT_AISLES:
    gondola(x, -15.0, -4.0)
for x in CHECKOUTS:
    b.box((x, 0.5, CHECKOUT_Z), (0.9, 1.0, 3.0), m["trim"], solid=True)
    b.box((x, 1.02, CHECKOUT_Z + 0.6), (0.92, 0.04, 1.6), m["dark"])                 # the belt
    b.box((x - 0.35, 1.75, CHECKOUT_Z - 1.2), (0.06, 1.5, 0.06), m["metal"])          # the lane's pole
    mark(b, m, (x - 0.35, 2.7, CHECKOUT_Z - 1.15), (0, 1), 0.3, depth=0.05)
for x in PALLETS:                                                                     # the brand's own goods, on pallets
    b.box((x, 0.08, PALLET_Z), (1.3, 0.16, 1.3), m["card"], solid=True)
    b.box((x, 0.76, PALLET_Z), (1.2, 1.2, 1.2), m["band"], solid=True)
    b.box((x, 1.4, PALLET_Z), (1.22, 0.06, 1.22), m["stripe"])
    mark(b, m, (x, 0.8, PALLET_Z + 0.62), (0, 1), 0.42, depth=0.03)
    mark(b, m, (x, 0.8, PALLET_Z - 0.62), (0, -1), 0.42, depth=0.03)
b.done("Mega Mart, the city's big retail store (Megacorp's): 64 x 36 x 10 m, a navy band along its front, a raised navy panel over the entrance with "
       "the Megacorp mark and MEGA MART in tubes (lit), a glass entrance 20 m wide with a 4 m doorway under a canopy, bollards. Inside one shop floor: "
       "ten aisles of goods, six checkouts, two pallets of the brand's goods, the mark on the back wall. Walk-in. Zero on the ground at its middle; "
       "front wall at z +18. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 5.0, 0)))


# ---------------------------------------------------------------------------------------
# The pylon sign (item 282, from walaby's photo of a strip plaza): a tall pylon by the road, its
# crown the anchor store's (the Megacorp mark over MEGA MART), and a stack of the plaza's tenants'
# panels below, each its own colour with its name in lit tubes. The tenants are our own, made up.
TENANTS = (("PIPS NAILS", "#b0306a"), ("SUDSY WASH", "#2a74b8"), ("HOT WOK", "#b8281e"), ("VIDEO DEN", "#3b2f6b"))
m = start()
for n, (_, colour) in enumerate(TENANTS):
    m["tenant_%d" % n] = oc.mat("tenant_%d" % n, colour, rough=0.4)
g = Build("mega_mart_sign")
for z in (-2.6, 2.6):
    g.box((0, 6.6, z), (0.45, 13.2, 0.45), m["metal"], solid=True)
    g.box((0, 0.2, z), (1.1, 0.4, 1.1), m["concrete"], solid=True)
g.box((0, 0.9, 0), (0.6, 1.4, 5.6), m["stone"], solid=True)                              # a stone plinth between the legs
g.box((0, 13.6, 0), (0.6, 5.2, 5.2), m["band"], solid=True)                               # the crown
g.box((0, 16.3, 0), (0.7, 0.2, 5.4), m["stripe"])                                         # its gold cap
g.box((0, 10.2, 0), (0.55, 1.5, 6.8), m["band"], solid=True)                              # MEGA MART's panel
g.box((0, 9.38, 0), (0.6, 0.12, 6.9), m["stripe"])
for face in (1, -1):
    mark(g, m, (face * 0.32, 13.6, 0), (face, 0), 2.2, lit=True, depth=0.28)
    tubes(g, m["neon_word"], "MEGA MART", (face * 0.3, 10.2, 0), right_of((face, 0)), 0.125, tube=0.08)
TOP = 8.9
for n, (word, _) in enumerate(TENANTS):
    y = TOP - 0.55 - n * 1.3
    g.box((0, y, 0), (0.5, 1.15, 6.2), m["tenant_%d" % n], solid=True)
    g.box((0, y - 0.62, 0), (0.55, 0.1, 6.3), m["metal"])                                 # the frame between panels
    unit = min(0.1, 5.4 / (len(word) * 5.5))
    for face in (1, -1):
        tubes(g, m["neon_word"], word, (face * 0.27, y, 0), right_of((face, 0)), unit, tube=0.07)
g.done("Mega Mart's plaza's pylon sign, 16.4 m: two legs on a stone plinth, a navy crown with the Megacorp mark 4.4 m across at 13.6 m, MEGA MART in tubes "
       "on a navy panel at 10.2 m, and four made-up tenants' panels below (each its own colour, its name in lit tubes), all facing east and west "
       "(lit roles 'neon_mark', 'neon_ring', 'neon_word'). Zero on the ground between the legs.",
       shots=(("front", 90, 10), ("back", 270, 10)), middle=bl((0, 9.0, 0)))


# ---------------------------------------------------------------------------------------
# The billboards.
def billboard(name, word):
    m = start()
    d = Build(name)
    PW, PH, PY = 9.0, 4.2, 7.0
    for x in (-3.0, 3.0):
        d.box((x, PY / 2, -0.3), (0.35, PY, 0.35), m["metal"], solid=True)
        d.box((x, 0.2, -0.3), (0.9, 0.4, 0.9), m["concrete"], solid=True)
    d.box((0, PY, 0), (PW + 0.3, PH + 0.3, 0.3), m["dark"], solid=True)                 # the frame, its back plain
    d.box((0, PY, 0.17), (PW, PH, 0.04), m["paper"])
    d.box((0, PY - PH / 2 + 0.35, 0.2), (PW, 0.5, 0.04), m["band"])
    mark(d, m, (-2.9, PY + 0.25, 0.25), (0, 1), 1.55, depth=0.06)
    unit = min(0.13, 5.2 / (len(word) * 5.5))
    tubes(d, m["band"], word, (1.55, PY + 0.25, 0.22), (1, 0), unit, tube=unit * 0.6)
    d.box((0, PY - PH / 2 - 0.35, 0.6), (PW, 0.1, 1.0), m["metal"])                   # the walkway the lamps hang from
    for x in (-3.0, 0.0, 3.0):
        d.box((x, PY + PH / 2 + 0.3, 0.7), (0.5, 0.15, 0.3), m["metal"])
    d.done("A billboard: a 9 x 4.2 m panel at 7 m on two legs, facing south: the Megacorp mark and %s on white, a navy strip under; "
           "its back plain. Zero on the ground between the legs." % word,
           shots=(("front", 0, 8), ("back", 180, 8)), middle=bl((0, 6.0, 0)))


billboard("mega_mart_billboard", "MEGA MART")
billboard("megacorp_billboard", "MEGACORP")


# ---------------------------------------------------------------------------------------
# A parked delivery van.
m = start()
v = Build("megacorp_van")
v.box((0, 1.85, -0.9), (2.3, 2.6, 4.4), m["paper"], solid=True)                       # the box body
v.box((0, 1.45, 2.2), (2.2, 1.8, 1.8), m["paper"], solid=True)                        # the cab
v.box((0, 1.85, 3.12), (1.9, 0.75, 0.05), m["glass"])                                 # the windscreen
for side in (-1, 1):
    v.box((side * 1.11, 1.9, 2.3), (0.03, 0.6, 1.1), m["glass"])
    v.box((side * 1.16, 0.75, -0.9), (0.03, 0.3, 4.4), m["band"])                     # the stripe
    mark(v, m, (side * 1.17, 2.0, -0.9), (side, 0), 0.85, depth=0.03)
    for z in (-2.2, 2.0):
        v.box((side * 1.0, 0.4, z), (0.35, 0.8, 0.8), m["tyre"], solid=True)
v.box((0, 0.35, 3.15), (2.2, 0.3, 0.12), m["dark"])
v.box((0, 0.55, -3.12), (2.3, 0.3, 0.12), m["dark"])
v.done("A Megacorp delivery van, parked: 6.4 m long along z (cab to +Z), white with a navy stripe and the mark on both sides. It stands; it is not driven. "
       "Zero on the ground at its middle.", shots=(("front", 60, 10), ("back", 240, 10)), middle=bl((0, 1.5, 0)))


# ---------------------------------------------------------------------------------------
# The Megacorp tower.
TX, TZ = 28.0, 28.0
tw, te, tn, ts = -TX / 2, TX / 2, -TZ / 2, TZ / 2
LOBBY = 6.0
FLOOR = 4.0
FLOORS = 23
GLASS_TOP = LOBBY + FLOOR * FLOORS          # 98
CROWN = 10.0
CORE = 8.0

m = start()
t = Build("megacorp_tower")
# The lobby: glazed at the front with a doorway, stone on the other three sides.
t.wall("x", ts - T / 2, tw, te, LOBBY, m["stone"], gaps=[(0.0, 20.0, 0.0, 5.0)], thick=T)
glazed(t, m, -10.0, 10.0, ts - T / 2, 5.0, door=(0.0, 3.0), door_top=3.0)
t.wall("x", tn + T / 2, tw, te, LOBBY, m["stone"], thick=T)
t.wall("z", tw + T / 2, tn + T, ts - T, LOBBY, m["stone"], thick=T)
t.wall("z", te - T / 2, tn + T, ts - T, LOBBY, m["stone"], thick=T)
for side in (-1, 1):                                                                  # tall glass on the lobby's sides (outside the stone)
    t.box((side * (te + 0.04), 3.0, 2.0), (0.05, 4.4, 18.0), m["glass"])
t.box((0, 0.02, 0), (TX - 2 * T, 0.04, TZ - 2 * T), m["floor"])
t.box((0, LOBBY - 0.15, 0), (TX, 0.3, TZ), m["stone"], solid=True)                   # the lobby's ceiling, the first floor's slab
t.box((0, GLASS_TOP / 2 + LOBBY / 2, -3.0), (CORE, GLASS_TOP - 0.1, CORE), m["stone"], solid=True)   # the lift core, all the way up
for x in (-1.6, 1.6):
    t.box((x, 1.3, -3.0 + CORE / 2 + 0.02), (1.4, 2.6, 0.05), m["metal"])            # the lift doors
t.box((0, 0.55, 5.5), (5.0, 1.1, 1.0), m["band"], solid=True)                         # the reception desk
t.box((0, 1.12, 5.5), (5.2, 0.05, 1.2), m["stone"])
mark(t, m, (0, 3.6, -3.0 + CORE / 2 + 0.1), (0, 1), 1.0)                              # the mark over the lifts
t.box((0, 0.03, ts + 2.5), (12.0, 0.06, 5.0), m["concrete"])                          # the steps' landing
t.box((0, 5.6, ts + 1.5), (14.0, 0.3, 3.0), m["band"], solid=True)                    # a canopy over the doors
# The floors above: glass, a dark band at each floor, stone fins at the corners.
t.box((0, (LOBBY + GLASS_TOP) / 2, 0), (TX - 0.4, GLASS_TOP - LOBBY, TZ - 0.4), m["tower_glass"], solid=True)
for k in range(FLOORS + 1):
    y = LOBBY + FLOOR * k
    for along, at in (("x", ts), ("x", tn), ("z", tw), ("z", te)):
        if along == "x":
            t.box((0, y, at), (TX, 0.7, 0.2), m["spandrel"])
        else:
            t.box((at, y, 0), (0.2, 0.7, TZ), m["spandrel"])
for x in (tw, te):
    for z in (tn, ts):
        t.box((x, GLASS_TOP / 2, z), (1.2, GLASS_TOP, 1.2), m["stone"])
for x in (-7.0, 0.0, 7.0):                                                            # mullion fins up the faces
    for z, fz in ((ts + 0.1, 1), (tn - 0.1, -1)):
        t.box((x, (LOBBY + GLASS_TOP) / 2, z), (0.3, GLASS_TOP - LOBBY, 0.3), m["spandrel"])
    for xx in (tw - 0.1, te + 0.1):
        t.box((xx, (LOBBY + GLASS_TOP) / 2, x), (0.3, GLASS_TOP - LOBBY, 0.3), m["spandrel"])
# Lit offices: about one window bay in four, the same ones every night (the scene glows "neon_window").
for k in range(1, FLOORS):
    for f, (nx, nz) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):
        for bay, u in enumerate((-10.5, -3.5, 3.5, 10.5)):
            if (k * 7 + f * 3 + bay * 5 + k * bay) % 4 != 0:
                continue
            y = LOBBY + FLOOR * k - FLOOR / 2
            if nz:
                t.box((u, y, nz * (TZ / 2 - 0.12)), (6.0, 2.6, 0.05), m["neon_window"])
            else:
                t.box((nx * (TX / 2 - 0.12), y, u), (0.05, 2.6, 6.0), m["neon_window"])
# The crown: navy, the mark lit on each face, a ring of light round its top, a mast.
CW = TX - 4.0
t.box((0, GLASS_TOP + CROWN / 2, 0), (CW, CROWN, CW), m["band"], solid=True)
t.box((0, GLASS_TOP + CROWN + 0.15, 0), (CW + 0.6, 0.3, CW + 0.6), m["stone"], solid=True)
for n in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    mark(t, m, (n[0] * (CW / 2 + 0.15), GLASS_TOP + CROWN / 2, n[1] * (CW / 2 + 0.15)), n, 4.2, lit=True, depth=0.15)
for along, at in (("x", CW / 2 + 0.35), ("x", -CW / 2 - 0.35), ("z", CW / 2 + 0.35), ("z", -CW / 2 - 0.35)):
    if along == "x":
        t.box((0, GLASS_TOP + CROWN + 0.45, at), (CW + 0.8, 0.18, 0.18), m["neon_ring"])
    else:
        t.box((at, GLASS_TOP + CROWN + 0.45, 0), (0.18, 0.18, CW + 0.8), m["neon_ring"])
t.box((0, GLASS_TOP + CROWN + 5.0, 0), (0.5, 10.0, 0.5), m["metal"], solid=True)
t.box((0, GLASS_TOP + CROWN + 10.2, 0), (0.7, 0.5, 0.7), m["neon_red"])
t.done("The Megacorp tower, the head office downtown: 28 x 28 m, 23 floors of glass and dark bands over a glazed lobby 6 m tall, a navy crown to 108 m "
       "with the Megacorp mark lit on all four faces and a gold ring of light round its top, a mast to 118 m with a red light. The lobby (a 3 m doorway in the "
       "south front, a reception desk, the lift core) is walked in. Zero on the ground at its middle; the lobby's front at z +14. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 8), ("back", 200, 8)), middle=bl((0, 50.0, 0)))


# ---------------------------------------------------------------------------------------
# The low stone sign before the tower.
m = start()
s = Build("megacorp_sign")
s.box((0, 1.2, 0), (9.0, 2.4, 0.8), m["stone"], solid=True)
s.box((0, 2.45, 0), (9.2, 0.1, 1.0), m["band"])
mark(s, m, (-3.2, 1.25, 0.42), (0, 1), 0.9, lit=True, depth=0.04)
tubes(s, m["neon_word"], "MEGACORP", (1.0, 1.25, 0.45), (1, 0), 0.13, tube=0.09)
s.done("The Megacorp sign before the tower: a stone block 9 x 2.4 m, the mark and MEGACORP in lit letters on its south face. Zero on the ground at its middle.",
       shots=(("front", 0, 8), ("back", 180, 8)), middle=bl((0, 1.2, 0)))
