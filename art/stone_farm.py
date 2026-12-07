"""Stanehollow's hill farm and its walled fields (Ada's design, DEVLOG Windows 84, Part 3:
"[70, 55] stone_farm: a hill farm: house, barn, walled yard, a stile" and "[70, 53], [73, 53],
[70, 56], [73, 56] walled_field: dry-stone walls, a field barn, a gate: the town's edge"; Part 5,
item 8; the PC's item 55).

Run with:  python art/build.py stone_farm
Writes three models to mods/base/models/ and their records to art/data/:

  stone_farmhouse.glb  a long, low farmhouse of the town's grey stone, 12 x 7 m, two storeys:
                       the door (shut) under a little gabled porch, two windows either side of it
                       and four above, slate roof with its ridge along the house, a chimney on
                       each gable. Zero on the ground at the middle of the front face; the house
                       lies to the north (-z).
  stone_barn.glb       the farm's barn, 16 x 9 m: a tall cart doorway open in the middle of its
                       long front (4 m wide, 4 m high: a car drives in, a person walks in), slit
                       vents high in the walls, a slate roof on a stone gable at each end. Inside,
                       one room open to the roof: a flagged floor, hay stacked solid at the east
                       end, a hay loft over the west end on two posts. Zero as the house's.
  field_barn.glb       a small field barn, 8 x 5 m: an open doorway (2 m wide) in its front, a
                       slit vent either side, slate roof, hay inside at the back. Zero as the
                       house's.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The capitals below are the
numbers tools/make_stone_farm.py and tools/stone_farm.gd use.

Roles: "stone", "stone_light", "stone_dark", "slate", "door", "frame", "glass", "boards",
"flags", "hay". The stone is the town's (art/stanehollow_pub.py). No real farm is copied.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8e8c86", "stone_light": "#a7a49c", "stone_dark": "#4a4844", "slate": "#3d4247",
    "door": "#3f4a3a", "frame": "#e6e1d4", "glass": "#1f2a30", "boards": "#6b5038",
    "flags": "#7a776f", "hay": "#b89a52",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role == "glass" else 0.92)
            for role, colour in COLOURS.items()}


def quoins(b, m, x0, x1, z, courses, at_back=False):
    """Light dressed stones up the two front (or back) corners, long and short in turn."""
    for x in (x0, x1):
        for k in range(courses):
            sx = 0.6 if k % 2 == 0 else 0.34
            b.box((x + (sx / 2 - 0.02) * (1 if x == x0 else -1), 0.33 + k * 0.66, z + (0.01 if at_back else -0.01)),
                  (sx, 0.6, 0.06), m["stone_light"])


def slit(b, m, along, at, mid, y, outward):
    """A slit vent high in a barn wall: a dark slot with a light stone either end."""
    face = at + outward * 0.3
    if along == "x":
        b.box((mid, y, face), (0.18, 0.9, 0.04), m["stone_dark"])
        for e in (-1, 1):
            b.box((mid, y + e * 0.55, face), (0.5, 0.2, 0.06), m["stone_light"])
    else:
        b.box((face, y, mid), (0.04, 0.9, 0.18), m["stone_dark"])
        for e in (-1, 1):
            b.box((face, y + e * 0.55, mid), (0.06, 0.2, 0.5), m["stone_light"])


# ---------------------------------------------------------------------------------------
# The farmhouse.
FH_W, FH_D = 12.0, 7.0
FH_UP = 2.7                            # the upper floor
FH_EAVES = 5.3
FT = 0.5

m = start()
h = Build("stone_farmhouse")
W, E, N, S = -FH_W / 2, FH_W / 2, -FH_D, 0.0
down = [(x, 1.1, 0.9, 2.1) for x in (-4.0, -2.0, 2.0, 4.0)]
up = [(x, 1.0, FH_UP + 0.6, FH_UP + 1.7) for x in (-4.0, -1.4, 1.4, 4.0)]
h.wall("x", S - FT / 2, W, E, FH_UP + 0.2, m["stone"], thick=FT, gaps=[(0.0, 1.0, 0.0, 2.2)] + down)
h.wall("x", S - FT / 2, W, E, FH_EAVES, m["stone"], thick=FT, gaps=up, bottom=FH_UP + 0.2)
h.box((0.0, 1.1, S - FT / 2), (1.0, 2.2, 0.12), m["door"], solid=True)
for x, ww, sill, head in down + up:
    yc, hg = (sill + head) / 2, head - sill
    h.box((x, yc, S - FT / 2), (ww, hg, 0.05), m["glass"])
    h.hit((x, yc, S - FT / 2), (ww, hg, 0.12))
    h.box((x, yc, S - 0.12), (0.05, hg, 0.04), m["frame"])
    h.box((x, yc, S - 0.12), (ww, 0.05, 0.04), m["frame"])
    h.box((x, sill - 0.06, S), (ww + 0.3, 0.12, 0.2), m["stone_light"])
    h.box((x, head + 0.12, S - 0.02), (ww + 0.4, 0.24, 0.12), m["stone_light"])
# The porch: two stone cheeks and a little slate gable over the door (the person walks into it
# and stops at the shut door).
for side in (-1, 1):
    h.box((side * 0.95, 1.1, S + 0.75), (0.3, 2.2, 1.5), m["stone"], solid=True)
h.gable((0.0, 2.3, S + 0.8), (2.4, 1.7), 0.9, m["slate"], ridge="z", ends=m["stone"])
h.box((0.0, 0.05, S + 0.75), (1.6, 0.1, 1.5), m["stone_light"])
h.wall("x", N + FT / 2, W, E, FH_EAVES, m["stone"], thick=FT, gaps=[(-2.5, 0.9, 1.0, 2.0), (3.0, 0.9, 0.0, 2.1)])
h.hit((-2.5, 1.5, N + FT / 2), (0.9, 1.0, 0.12))
h.box((-2.5, 1.5, N + FT / 2), (0.9, 1.0, 0.05), m["glass"])
h.box((3.0, 1.05, N + FT / 2), (0.9, 2.1, 0.12), m["door"], solid=True)              # the back door, shut
h.wall("z", W + FT / 2, N + FT, S - FT, FH_EAVES, m["stone"], thick=FT)
h.wall("z", E - FT / 2, N + FT, S - FT, FH_EAVES, m["stone"], thick=FT)
h.box((0, FH_UP + 0.1, -FH_D / 2), (FH_W - 2 * FT, 0.2, FH_D - 2 * FT), m["boards"], solid=True)
h.gable((0, FH_EAVES, -FH_D / 2), (FH_W + 0.4, FH_D + 0.5), 2.3, m["slate"], ridge="x", ends=m["stone"])
h.box((0, FH_EAVES + 2.35, -FH_D / 2), (FH_W + 0.4, 0.12, 0.26), m["stone_dark"])
for x in (W + 0.5, E - 0.5):
    h.box((x, FH_EAVES + 2.6, -FH_D / 2), (0.8, 1.8, 1.1), m["stone"], solid=True)
    h.box((x, FH_EAVES + 3.52, -FH_D / 2), (0.9, 0.1, 1.2), m["stone_light"])
    h.box((x, FH_EAVES + 3.72, -FH_D / 2), (0.26, 0.3, 0.26), m["stone_dark"])
quoins(h, m, W, E, S, 8)
h.done("Stanehollow's farmhouse: long and low, two storeys of grey stone, 12 x 7 m, the door shut in a little stone porch, "
       "slate roof, chimneys on both gables. Zero on the ground at the middle of the front face; the house to the north. "
       "Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 3.0, -3.5)))


# ---------------------------------------------------------------------------------------
# The barn.
BA_W, BA_D = 16.0, 9.0
BA_EAVES = 4.8
BA_RISE = 3.0
BT = 0.6
CART_W, CART_H = 4.0, 4.0              # the cart doorway, open, at x 0 in the front
HAY_X = (5.0, 7.4)                     # the hay stacked at the east end: x from, to (inside the east wall)
HAY_H = 2.4
LOFT = (-7.4, -4.0, 2.6)               # the hay loft over the west end: x from, to, its floor's top

m = start()
b = Build("stone_barn")
W, E, N, S = -BA_W / 2, BA_W / 2, -BA_D, 0.0
b.wall("x", S - BT / 2, W, E, BA_EAVES, m["stone"], thick=BT, gaps=[(0.0, CART_W, 0.0, CART_H)])
for side in (-1, 1):                                                                    # the doorway's dressed jambs
    b.box((side * (CART_W / 2 + 0.2), CART_H / 2, S - 0.02), (0.4, CART_H, 0.14), m["stone_light"])
b.box((0, CART_H + 0.25, S - 0.02), (CART_W + 0.9, 0.5, 0.16), m["boards"])              # a timber lintel
b.wall("x", N + BT / 2, W, E, BA_EAVES, m["stone"], thick=BT)
b.wall("z", W + BT / 2, N + BT, S - BT, BA_EAVES, m["stone"], thick=BT)
b.wall("z", E - BT / 2, N + BT, S - BT, BA_EAVES, m["stone"], thick=BT)
for x in (-5.5, -3.5, 3.5, 5.5):
    slit(b, m, "x", S - BT / 2, x, 2.9, 1)
    slit(b, m, "x", N + BT / 2, x, 2.9, -1)
for x, out in ((W + BT / 2, -1), (E - BT / 2, 1)):
    slit(b, m, "z", x, -BA_D / 2, 3.2, out)
b.gable((0, BA_EAVES, -BA_D / 2), (BA_W + 0.5, BA_D + 0.6), BA_RISE, m["slate"], ridge="x", ends=m["stone"])
b.box((0, BA_EAVES + BA_RISE + 0.05, -BA_D / 2), (BA_W + 0.5, 0.14, 0.3), m["stone_dark"])
b.box((0, 0.02, -BA_D / 2), (BA_W - 2 * BT, 0.04, BA_D - 2 * BT), m["flags"])
hx0, hx1 = HAY_X                                                                        # the hay, solid
b.box(((hx0 + hx1) / 2, HAY_H / 2, -BA_D / 2), (hx1 - hx0, HAY_H, BA_D - 2 * BT - 0.4), m["hay"], solid=True)
for k in range(3):
    b.box(((hx0 + hx1) / 2, 0.4 + k * 0.8, -BT - 0.25), (hx1 - hx0 + 0.02, 0.04, 0.02), m["stone_dark"])
lx0, lx1, ly = LOFT                                                                     # the loft on two posts
b.box(((lx0 + lx1) / 2, ly - 0.1, -BA_D / 2), (lx1 - lx0, 0.2, BA_D - 2 * BT), m["boards"], solid=True)
for z in (-2.0, -7.0):
    b.box((lx1 - 0.15, (ly - 0.2) / 2, z), (0.25, ly - 0.2, 0.25), m["boards"], solid=True)
b.box(((lx0 + lx1) / 2, ly + 0.7, -BA_D / 2), (lx1 - lx0 - 0.4, 1.4, BA_D - 2 * BT - 0.6), m["hay"])
for x in (-4.0, 0.0, 4.0):                                                              # the roof's tie beams, seen inside
    b.box((x, BA_EAVES - 0.1, -BA_D / 2), (0.24, 0.24, BA_D - 2 * BT), m["boards"])
quoins(b, m, W, E, S, 7)
b.done("Stanehollow's farm barn: grey stone, 16 x 9 m, a tall cart doorway open in its front (a car drives in), slit vents, "
       "slate roof. One room open to the roof: hay stacked at the east end, a hay loft over the west. Zero on the ground at the "
       "middle of the front face; the barn to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 3.0, -4.5)))


# ---------------------------------------------------------------------------------------
# The field barn.
FB_W, FB_D = 8.0, 5.0
FB_EAVES = 3.4
FBT = 0.5
FB_DOOR_W, FB_DOOR_H = 2.0, 2.4        # the open doorway in its front, at x 0

m = start()
f = Build("field_barn")
W, E, N, S = -FB_W / 2, FB_W / 2, -FB_D, 0.0
f.wall("x", S - FBT / 2, W, E, FB_EAVES, m["stone"], thick=FBT, gaps=[(0.0, FB_DOOR_W, 0.0, FB_DOOR_H)])
f.box((0, FB_DOOR_H + 0.15, S - 0.02), (FB_DOOR_W + 0.6, 0.3, 0.14), m["stone_light"])
f.wall("x", N + FBT / 2, W, E, FB_EAVES, m["stone"], thick=FBT)
f.wall("z", W + FBT / 2, N + FBT, S - FBT, FB_EAVES, m["stone"], thick=FBT)
f.wall("z", E - FBT / 2, N + FBT, S - FBT, FB_EAVES, m["stone"], thick=FBT)
for x in (-2.6, 2.6):
    slit(f, m, "x", S - FBT / 2, x, 2.2, 1)
f.gable((0, FB_EAVES, -FB_D / 2), (FB_W + 0.4, FB_D + 0.5), 2.0, m["slate"], ridge="x", ends=m["stone"])
f.box((0, FB_EAVES + 2.05, -FB_D / 2), (FB_W + 0.4, 0.12, 0.24), m["stone_dark"])
f.box((0, 0.02, -FB_D / 2), (FB_W - 2 * FBT, 0.04, FB_D - 2 * FBT), m["flags"])
f.box((0, 0.8, N + FBT + 0.75), (FB_W - 2 * FBT - 0.4, 1.6, 1.4), m["hay"], solid=True)  # hay at the back
quoins(f, m, W, E, S, 5)
f.done("Stanehollow's field barn: a small grey stone barn, 8 x 5 m, an open doorway in its front, slit vents, slate roof, "
       "hay at the back. Zero on the ground at the middle of the front face; the barn to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 2.0, -2.5)))
