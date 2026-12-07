"""Stanehollow's chapel, its graveyard and the manse (Ada's design, DEVLOG Windows 84, Part 3:
"[72, 54] stanehollow_chapel: a plain stone chapel (walked into), its graveyard behind a wall,
the manse"; Part 5, item 5).

Run with:  python art/build.py stanehollow_chapel
Writes three models to mods/base/models/ and their records to art/data/:

  stone_chapel.glb   a plain chapel of the quarry's grey stone, 11 x 17 m, its gable to the
                     street: the front is the gable, with the double doorway open in its middle
                     (no doors hung: the chapel is walked into), a tall window either side, a
                     round window high in the gable and a date stone over the door. Three tall
                     windows down each long side. Inside, one room open to a boarded ceiling at
                     6.4 m: a flagged floor, two blocks of eight pews either side of the aisle,
                     a raised platform and pulpit at the far end, a plain table before it. The
                     back door is shut. A slate roof, the ridge along the chapel. Zero on the
                     ground at the middle of the front face; the chapel lies to the north (-z).
  stone_manse.glb    the minister's house: two storeys, 9 x 8 m, a door (shut) in the middle under
                     a small stone hood, windows either side and above, slate roof, a chimney on
                     each gable. Zero as the chapel's.
  headstones.glb     the graveyard's stones: five rows of headstones in two halves either side of a
                     path, two chest tombs, all solid, all low. Zero at the middle of the path, on
                     the ground; the path runs along x.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The capitals below are the
numbers tools/make_stanehollow_chapel.py and tools/stanehollow_chapel.gd use.

Roles: "stone", "stone_light", "stone_dark", "slate", "door", "frame", "glass", "boards",
"pew", "flags", "plaster", "moss". The stone is the town's (art/stanehollow_pub.py).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8e8c86", "stone_light": "#a7a49c", "stone_dark": "#4a4844", "slate": "#3d4247",
    "door": "#3a2f2a", "frame": "#e6e1d4", "glass": "#1f2a30", "boards": "#6b5038", "pew": "#4e3524",
    "flags": "#7a776f", "plaster": "#d9d3c4", "moss": "#5d6650",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role == "glass" else 0.92)
            for role, colour in COLOURS.items()}


T = 0.6                                # the chapel's walls are thick

# ---------------------------------------------------------------------------------------
# The chapel.
CH_W, CH_D = 11.0, 17.0                # across (x), along (z, north of the front face)
EAVES = 6.6
RISE = 3.6
CEILING = 6.4                          # the boarded ceiling inside
DOOR_W, DOOR_H = 1.8, 2.8              # the double doorway in the front gable, open, at x 0
BACK_DOOR_X = 3.6                      # the back door (in the north gable), shut
FRONT_WINDOWS = [-3.2, 3.2]
SIDE_WINDOWS = [-4.0, -8.5, -13.0]     # z of the long sides' windows
TALL_SILL, TALL_HEAD, TALL_W = 1.4, 4.9, 1.2
PEW_X = 2.75                           # each block's middle, either side of the aisle
PEW_LEN = 3.5
PEW_ROWS = [-3.4 - 1.15 * k for k in range(8)]    # the seat's middle z of each row
PLATFORM = (0.0, -15.1, 6.0, 2.0, 0.5)            # middle x, middle z, width, depth, height
TABLE_Z = -13.0                        # the table before the platform

m = start()
p = Build("stone_chapel")
W, E, N, S = -CH_W / 2, CH_W / 2, -CH_D, 0.0


def tall_window(b, along, at, mid, outward, sill=TALL_SILL, head=TALL_HEAD, width=TALL_W):
    """A tall window in a wall: the pane (solid), glazing bars, a stone sill and a head stone."""
    yc, hgt = (sill + head) / 2, head - sill
    face = at + outward * T / 2
    if along == "x":
        b.box((mid, yc, at), (width, hgt, 0.05), m["glass"])
        b.hit((mid, yc, at), (width, hgt, 0.14))
        b.box((mid, yc, face - outward * 0.14), (0.06, hgt, 0.04), m["frame"])
        for k in range(1, 4):
            b.box((mid, sill + k * hgt / 4, face - outward * 0.14), (width, 0.05, 0.04), m["frame"])
        b.box((mid, sill - 0.07, face), (width + 0.3, 0.14, 0.22), m["stone_light"])
        b.box((mid, head + 0.18, face - outward * 0.02), (width + 0.5, 0.36, 0.14), m["stone_light"])
    else:
        b.box((at, yc, mid), (0.05, hgt, width), m["glass"])
        b.hit((at, yc, mid), (0.14, hgt, width))
        b.box((face - outward * 0.14, yc, mid), (0.04, hgt, 0.06), m["frame"])
        for k in range(1, 4):
            b.box((face - outward * 0.14, sill + k * hgt / 4, mid), (0.04, 0.05, width), m["frame"])
        b.box((face, sill - 0.07, mid), (0.22, 0.14, width + 0.3), m["stone_light"])
        b.box((face - outward * 0.02, head + 0.18, mid), (0.14, 0.36, width + 0.5), m["stone_light"])


# The front gable: the open doorway, two tall windows; the gable's triangle is the roof's end.
p.wall("x", S - T / 2, W, E, EAVES, m["stone"], thick=T,
       gaps=[(0.0, DOOR_W, 0.0, DOOR_H)] + [(x, TALL_W, TALL_SILL, TALL_HEAD) for x in FRONT_WINDOWS])
for x in FRONT_WINDOWS:
    tall_window(p, "x", S - T / 2, x, 1)
# The doorway's dressings: jambs, a lintel, a step, the date stone over it, a round window high up.
for side in (-1, 1):
    p.box((side * (DOOR_W / 2 + 0.15), DOOR_H / 2, S - 0.02), (0.3, DOOR_H, 0.14), m["stone_light"])
p.box((0, DOOR_H + 0.25, S - 0.02), (DOOR_W + 0.8, 0.5, 0.16), m["stone_light"])
p.box((0, 0.04, S + 0.3), (DOOR_W + 0.8, 0.08, 0.6), m["stone_light"])                  # the step (low)
p.box((0, DOOR_H + 1.1, S + 0.03), (1.2, 0.6, 0.08), m["stone_light"])                 # the date stone
p.box((0, DOOR_H + 1.1, S + 0.075), (0.8, 0.05, 0.02), m["stone_dark"])
p.box((0, EAVES + 1.4, S + 0.33), (1.5, 1.5, 0.1), m["stone_light"])                  # the round window's ring...
p.box((0, EAVES + 1.4, S + 0.34), (1.06, 1.06, 0.12), m["glass"])                      # ...and its glass
for k in range(8):                                                                      # rounded off at its corners
    import math
    a = math.pi / 4 * k + math.pi / 8
    p.box((0.72 * math.cos(a), EAVES + 1.4 + 0.72 * math.sin(a), S + 0.36), (0.36, 0.36, 0.1), m["stone_light"])
# The back gable, its door shut.
p.wall("x", N + T / 2, W, E, EAVES, m["stone"], thick=T, gaps=[(BACK_DOOR_X, 1.0, 0.0, 2.2)])
p.box((BACK_DOOR_X, 1.1, N + T / 2), (1.0, 2.2, 0.14), m["door"], solid=True)
# The long sides, three tall windows each.
for x, out in ((W + T / 2, -1), (E - T / 2, 1)):
    p.wall("z", x, N + T, S - T, EAVES, m["stone"], thick=T, gaps=[(z, TALL_W, TALL_SILL, TALL_HEAD) for z in SIDE_WINDOWS])
    for z in SIDE_WINDOWS:
        tall_window(p, "z", x, z, out)
# The roof, the ridge along the chapel, and its tiles.
p.gable((0, EAVES, -CH_D / 2), (CH_W + 0.6, CH_D + 0.6), RISE, m["slate"], ridge="z", ends=m["stone"])
p.box((0, EAVES + RISE + 0.05, -CH_D / 2), (0.3, 0.14, CH_D + 0.6), m["stone_dark"])
p.box((0, EAVES + RISE + 0.5, S + 0.4), (0.5, 0.9, 0.5), m["stone_light"])            # the finial on the front gable
# Quoins up the four corners.
for x in (W, E):
    for z in (S, N):
        for k in range(10):
            long = k % 2 == 0
            y = 0.33 + k * 0.64
            sx = 0.66 if long else 0.38
            dx = (sx / 2 - 0.02) * (1 if x == W else -1)
            p.box((x + dx, y, z - (0.01 if z == S else -0.01)), (sx, 0.58, 0.06), m["stone_light"])
            p.box((x - (0.01 if x == W else -0.01), y, z + (0.2 if z == N else -0.2) * (1.0 if long else 1.6)), (0.06, 0.58, 0.38 if long else 0.66), m["stone_light"])
# Inside: the flagged floor, the boarded ceiling (solid), its beams.
p.box((0, 0.02, -CH_D / 2), (CH_W - 2 * T, 0.04, CH_D - 2 * T), m["flags"])
p.box((0, CEILING + 0.08, -CH_D / 2), (CH_W - 2 * T, 0.16, CH_D - 2 * T), m["boards"], solid=True)
for k in range(5):
    p.box((0, CEILING - 0.12, -2.5 - k * 3.0), (CH_W - 2 * T, 0.24, 0.3), m["pew"])
p.box((W + T + 0.01, 1.0, -CH_D / 2), (0.02, 2.0, CH_D - 2 * T), m["boards"])          # the boarded dado
p.box((E - T - 0.01, 1.0, -CH_D / 2), (0.02, 2.0, CH_D - 2 * T), m["boards"])
for x in (W + T + 0.012, E - T - 0.012):
    p.box((x, 4.2, -CH_D / 2), (0.02, 4.4, CH_D - 2 * T), m["plaster"])
# The pews: two blocks either side of the aisle, each a solid seat and a back.
for side in (-1, 1):
    for z in PEW_ROWS:
        p.box((side * PEW_X, 0.23, z), (PEW_LEN, 0.46, 0.45), m["pew"], solid=True)
        p.box((side * PEW_X, 0.72, z - 0.25), (PEW_LEN, 0.56, 0.07), m["pew"], solid=True)
        for e in (-1, 1):
            p.box((side * PEW_X + e * PEW_LEN / 2, 0.5, z - 0.05), (0.07, 1.0, 0.6), m["pew"])
# The platform at the far end, its rail, the pulpit on it, the table before it.
px, pz, pw, pd, ph = PLATFORM
p.box((px, ph / 2, pz), (pw, ph, pd), m["boards"], solid=True)
p.box((px, ph + 0.5, pz + pd / 2 - 0.05), (pw, 0.06, 0.06), m["pew"])
for k in range(7):
    p.box((px - pw / 2 + k * pw / 6, ph + 0.25, pz + pd / 2 - 0.05), (0.05, 0.5, 0.05), m["pew"])
p.box((px, ph + 0.6, pz - 0.2), (1.2, 1.2, 0.9), m["pew"], solid=True)                 # the pulpit
p.box((px, ph + 1.22, pz + 0.05), (1.3, 0.05, 0.5), m["boards"])
p.box((0, 0.4, TABLE_Z), (1.8, 0.8, 0.8), m["pew"], solid=True)                         # the table
p.box((0, 0.82, TABLE_Z), (1.9, 0.04, 0.9), m["frame"])                                 # its cloth
p.done("Stanehollow's chapel: plain grey stone, 11 x 17 m, its gable to the street; the double doorway open (walked into), tall windows, "
       "a round window in the gable. One room inside: pews either side of the aisle, a platform and pulpit, a boarded ceiling at 6.4 m. "
       "Back door shut. Zero on the ground at the middle of the front face; the chapel to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 4.5, -8.5)))


# ---------------------------------------------------------------------------------------
# The manse.
MA_W, MA_D = 9.0, 8.0
MA_UP = 2.8
MA_EAVES = 5.6
MT = 0.5
WS, WH, WW = 0.9, 2.2, 1.1             # a window's sill, head and width (the ground floor)

m = start()
h = Build("stone_manse")
W, E, N, S = -MA_W / 2, MA_W / 2, -MA_D, 0.0
up = [(x, WW, MA_UP + 0.7, MA_UP + 1.9) for x in (-2.6, 0.0, 2.6)]
down = [(x, WW, WS, WH) for x in (-2.6, 2.6)]
# Build.wall fills a gap's column above its head, so the front is drawn as two bands of wall.
h.wall("x", S - MT / 2, W, E, MA_UP + 0.2, m["stone"], thick=MT, gaps=[(0.0, 1.0, 0.0, 2.2)] + down)
h.wall("x", S - MT / 2, W, E, MA_EAVES, m["stone"], thick=MT, gaps=up, bottom=MA_UP + 0.2)
h.box((0.0, 1.1, S - MT / 2), (1.0, 2.2, 0.12), m["door"], solid=True)
h.box((0.0, 2.45, S + 0.25), (1.6, 0.12, 0.6), m["stone_light"])                        # the hood over the door
for side in (-1, 1):
    h.box((side * 0.7, 2.3, S + 0.3), (0.12, 0.2, 0.5), m["stone_light"])
h.box((0.0, 0.05, S + 0.3), (1.4, 0.1, 0.6), m["stone_light"])
for x, ww, sill, head in down + up:
    yc, hg = (sill + head) / 2, head - sill
    h.box((x, yc, S - MT / 2), (ww, hg, 0.05), m["glass"])
    h.hit((x, yc, S - MT / 2), (ww, hg, 0.12))
    h.box((x, yc, S - 0.12), (0.05, hg, 0.04), m["frame"])
    h.box((x, yc, S - 0.12), (ww, 0.05, 0.04), m["frame"])
    h.box((x, sill - 0.06, S), (ww + 0.3, 0.12, 0.2), m["stone_light"])
    h.box((x, head + 0.12, S - 0.02), (ww + 0.4, 0.24, 0.12), m["stone_light"])
h.wall("x", N + MT / 2, W, E, MA_EAVES, m["stone"], thick=MT, gaps=[(1.5, 0.9, 1.0, 2.0)])
h.hit((1.5, 1.5, N + MT / 2), (0.9, 1.0, 0.12))
h.box((1.5, 1.5, N + MT / 2), (0.9, 1.0, 0.05), m["glass"])
h.wall("z", W + MT / 2, N + MT, S - MT, MA_EAVES, m["stone"], thick=MT)
h.wall("z", E - MT / 2, N + MT, S - MT, MA_EAVES, m["stone"], thick=MT)
h.box((0, MA_UP + 0.1, -MA_D / 2), (MA_W - 2 * MT, 0.2, MA_D - 2 * MT), m["boards"], solid=True)
h.gable((0, MA_EAVES, -MA_D / 2), (MA_W + 0.4, MA_D + 0.5), 2.5, m["slate"], ridge="x", ends=m["stone"])
h.box((0, MA_EAVES + 2.55, -MA_D / 2), (MA_W + 0.4, 0.12, 0.26), m["stone_dark"])
for x in (W + 0.5, E - 0.5):
    h.box((x, MA_EAVES + 2.8, -MA_D / 2), (0.8, 1.8, 1.2), m["stone"], solid=True)
    h.box((x, MA_EAVES + 3.72, -MA_D / 2), (0.9, 0.1, 1.3), m["stone_light"])
    h.box((x, MA_EAVES + 3.92, -MA_D / 2), (0.26, 0.3, 0.26), m["stone_dark"])
for x in (W, E):                                                                         # quoins
    for k in range(8):
        sx = 0.6 if k % 2 == 0 else 0.34
        h.box((x + (sx / 2 - 0.02) * (1 if x == W else -1), 0.33 + k * 0.66, S - 0.01), (sx, 0.6, 0.06), m["stone_light"])
h.done("Stanehollow's manse: two storeys of grey stone, 9 x 8 m, the door shut under a stone hood, slate roof, chimneys on both gables. "
       "Zero on the ground at the middle of the front face; the house to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 3.0, -4.0)))


# ---------------------------------------------------------------------------------------
# The headstones.
STONE_ROWS = [-9.0, -6.5, -4.0, 3.5, 6.0]  # z of each row (the path along z 0, 2.4 m wide, is clear)
STONE_X = [-8.5 + 1.9 * k for k in range(10)]
TOMBS = [(-3.5, 8.6), (4.0, 8.6)]          # (x, z) of the two chest tombs

m = start()
g = Build("headstones")
import random
rng = random.Random(54)
for z in STONE_ROWS:
    for x in STONE_X:
        if rng.random() < 0.12:
            continue                                   # a gap in the row
        tall = rng.uniform(0.75, 1.15)
        wide = rng.uniform(0.55, 0.8)
        lean = rng.uniform(-0.06, 0.06)
        g.box((x + lean, tall / 2, z), (wide, tall, 0.12), m["stone_light"] if rng.random() < 0.6 else m["stone"], solid=True)
        g.box((x + lean, tall + 0.05, z), (wide * 0.7, 0.1, 0.12), m["stone_light"])
        if rng.random() < 0.4:
            g.box((x + lean, tall * 0.25, z + 0.065), (wide * 0.9, tall * 0.4, 0.01), m["moss"])
        g.box((x, 0.02, z + 0.8), (wide + 0.2, 0.04, 1.6), m["moss"])          # the grave's mound, low
for x, z in TOMBS:
    g.box((x, 0.45, z), (1.0, 0.9, 2.1), m["stone"], solid=True)
    g.box((x, 0.94, z), (1.2, 0.08, 2.3), m["stone_light"])
g.box((0, 0.015, 0), (20.0, 0.03, 2.4), m["flags"])                                   # the path's flags
g.done("Stanehollow's graveyard: five rows of grey headstones either side of a flagged path, two chest tombs, all solid and low. "
       "Zero at the middle of the path; the path runs along x. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 25), ("back", 205, 25)), middle=bl((0, 0.6, 0)))
