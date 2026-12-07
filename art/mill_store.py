"""The mill village's general store, walked into (Windows 92; DEVLOG Windows 84, Part 4,
item 5). A kind of country store, not any real one: nothing named or lettered.

Run with:  python art/build.py mill_store
Writes mods/base/models/mill_store.glb and its record to art/data/.

A two-storey frame building 13 x 12 m of pale boards with its gable to the street, a blank
sign board, a tin awning on posts over the front, two display windows either side of an
open door. Inside, one room the whole ground floor (3.6 m to its ceiling): a counter along the
east side with the till end towards the door, shelves of goods behind it and along the back
wall, a free-standing shelf in the middle of the room, barrels and sacks by the door, a stove
with its pipe. The upper storey is closed (its windows dark).

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the door) to
the south (+z). Zero on the ground at the door's level, in the middle of the footprint. The
village (core/blocks/village.gd) turns it to face its street. The places the check walks to
(tools/mill_place.gd) are DOOR, COUNTER_FRONT and the lights; keep them in step.

Roles: "boards", "trim", "roof", "glass", "dark", "floor", "timber", "counter", "shelf",
"sign", "footing", and the goods' colours.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#e8dcc0", "board_line": "#cbbd9e", "trim": "#f3efe6", "roof": "#55514c", "glass": "#2a3238", "dark": "#1c1a18",
    "floor": "#8a6a48", "timber": "#6e5236", "counter": "#7b4f2e", "shelf": "#8c6b47", "sign": "#7a2e24",
    "footing": "#7d776c", "tin_red": "#a8382c", "tin_yellow": "#d6b04a", "tin_blue": "#3c5f8a",
    "tin_green": "#4d7a48", "sack": "#c9b48a", "barrel": "#6a4a2c", "iron": "#3b3d3f",
}

oc.reset()
m = {role: oc.mat(role, c, rough=0.4 if role in ("glass", "roof", "iron") else 0.9) for role, c in COLOURS.items()}
b = Build("mill_store")

WX, WZ = 13.0, 12.0                 # along the street, and deep
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.2
GF = 3.6                            # the ground floor's ceiling
EAVES = 6.6
DOOR = (0.0, 1.6, 2.5)              # x, width, head
SHOP_WIN = ((-3.9, 2.6), (3.9, 2.6))
COUNTER_FRONT = (2.0, 1.0)          # where a customer stands at the counter (x, z)
LIGHTS = ((0.0, 3.1, -1.0), (-3.0, 3.1, 2.5), (3.5, 3.1, -3.0))

# The footing (hides a falling bank under it) and the floor.
b.box((0, -0.75, 0), (WX + 0.3, 1.5, WZ + 0.3), m["footing"], solid=True)
b.box((0, 0.01, 0), (WX - 2 * T, 0.02, WZ - 2 * T), m["floor"])
for i in range(1, int((WX - 2 * T) / 0.3)):
    b.box((W + T + 0.3 * i, 0.021, 0), (0.015, 0.004, WZ - 2 * T), m["dark"])

# The walls: the front with the door and the shop windows, the sides and back with windows.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2])] + [(x, w, 0.7, 2.7) for x, w in SHOP_WIN]
b.wall("x", S - T / 2, W, E, EAVES, m["boards"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["boards"], gaps=[(-3.5, 1.1, 1.2, 2.5)], thick=T)
for x in (W + T / 2, E - T / 2):
    b.wall("z", x, N + T, S - T, EAVES, m["boards"], gaps=[(-2.0, 1.1, 1.0, 2.5), (2.5, 1.1, 1.0, 2.5)], thick=T)
# Clapboard lines outside, every 0.25 m, and corner boards.
UPPER = [(-3.5, 1.0, 4.55, 5.85), (0.0, 1.0, 4.55, 5.85), (3.5, 1.0, 4.55, 5.85)]
SIDE_UPPER = [(-3.0, 1.0, 4.55, 5.85), (0.0, 1.0, 4.55, 5.85), (3.0, 1.0, 4.55, 5.85)]
SIDE_GAPS = [(-2.0, 1.1, 1.0, 2.5), (2.5, 1.1, 1.0, 2.5)] + SIDE_UPPER


def lines(a0, a1, gaps, put):
    """Clapboard lines every 0.25 m from a0 to a1 along a wall, broken at its openings."""
    for i in range(1, int(EAVES / 0.25)):
        y = 0.25 * i
        cuts = sorted((mid - w / 2 - 0.1, mid + w / 2 + 0.1) for mid, w, sill, head in gaps if sill - 0.1 < y < head + 0.1)
        u = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > u:
                put((u + c0) / 2, y, c0 - u)
            u = max(u, c1)


lines(W, E, front_gaps + UPPER + [(0.0, 8.4, 3.3, 4.2)], lambda u, y, n: b.box((u, y, S + 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(W, E, [(-3.5, 1.1, 1.2, 2.5)] + UPPER, lambda u, y, n: b.box((u, y, N - 0.01), (n, 0.02, 0.02), m["board_line"]))
for x in (W - 0.01, E + 0.01):
    lines(N, S, SIDE_GAPS, lambda u, y, n, x=x: b.box((x, y, u), (0.02, 0.02, n), m["board_line"]))
for x in (W, E):
    for z in (N, S):
        b.box((x, EAVES / 2, z), (0.22, EAVES, 0.22), m["trim"])
# Glass in the windows (seen, not solid: the walls round them hold).
for x, w in SHOP_WIN:
    b.box((x, 1.7, S - T / 2), (w, 2.0, 0.04), m["glass"])
    b.box((x, 0.7, S + 0.05), (w + 0.2, 0.08, 0.15), m["trim"])
    b.box((x, 2.75, S + 0.02), (w + 0.2, 0.1, 0.06), m["trim"])
    b.box((x, 1.7, S - T / 2), (0.05, 2.0, 0.06), m["trim"])
for x in (-DOOR[1] / 2 - 0.06, DOOR[1] / 2 + 0.06):
    b.box((DOOR[0] + x, DOOR[2] / 2, S + 0.02), (0.12, DOOR[2], 0.06), m["trim"])
b.box((DOOR[0], DOOR[2] + 0.06, S + 0.02), (DOOR[1] + 0.24, 0.12, 0.06), m["trim"])
b.box((-3.5, 1.85, N + T / 2), (1.1, 1.3, 0.04), m["glass"])
for x in (W + T / 2, E - T / 2):
    for z in (-2.0, 2.5):
        b.box((x, 1.75, z), (0.04, 1.5, 1.1), m["glass"])
# The upper storey's windows, dark (it is closed).
for x in (-3.5, 0.0, 3.5):
    b.box((x, 5.2, S + 0.02), (1.0, 1.3, 0.04), m["glass"])
    b.box((x, 5.2, N - 0.02), (1.0, 1.3, 0.04), m["glass"])
for x in (W - 0.02, E + 0.02):
    for z in (-3.0, 0.0, 3.0):
        b.box((x, 5.2, z), (0.04, 1.3, 1.0), m["glass"])

# The ground floor's ceiling (solid: the upper storey is not walked into), the roof.
b.box((0, GF + 0.1, 0), (WX - 2 * T, 0.2, WZ - 2 * T), m["boards"], solid=True)
b.gable((0, EAVES, 0), (WX + 0.6, WZ + 0.6), 2.4, m["roof"], ridge="z", ends=m["boards"])

# The sign board over the awning, blank, and the tin awning on its posts.
b.box((0, 3.75, S + 0.06), (8.0, 0.8, 0.08), m["sign"])
for dy in (-0.37, 0.37):
    b.box((0, 3.75 + dy, S + 0.11), (8.2, 0.06, 0.04), m["trim"])
AZ = S + 1.9
b.seen.prism((0, -(S + AZ) / 2, 3.0, WX - 0.6, AZ - S), (0, -(S + AZ) / 2, 3.1, WX - 0.6, AZ - S), m["roof"])
for x in (-6.0, -2.0, 2.0, 6.0):
    b.box((x, 1.5, AZ - 0.1), (0.12, 3.0, 0.12), m["trim"], solid=True)
b.box((0, 2.95, AZ - 0.1), (WX - 0.6, 0.15, 0.14), m["trim"])

# --- Inside: one room.
IW, IE, IN, IS = W + T, E - T, N + T, S - T
# The counter along the east side, its end turned towards the door.
CX = 3.4
b.box((CX, 0.5, -1.0), (0.7, 1.0, 7.0), m["counter"], solid=True)
b.box((CX, 1.02, -1.0), (0.85, 0.05, 7.1), m["timber"])
b.box((CX + 1.0, 0.5, 2.85), (2.7, 1.0, 0.7), m["counter"], solid=True)
b.box((CX + 1.0, 1.02, 2.85), (2.8, 0.05, 0.85), m["timber"])
b.box((CX, 1.2, 1.4), (0.5, 0.35, 0.4), m["iron"])                  # the till
b.box((CX, 1.12, -3.0), (0.5, 0.15, 0.6), m["iron"])                # the scales' base
b.box((CX, 1.3, -3.0), (0.3, 0.06, 0.3), m["trim"])


def shelves(x0, x1, z0, z1, top, rows, seed):
    """A shelf unit (solid) with goods on each row: small tins and boxes in four colours."""
    b.box(((x0 + x1) / 2, top / 2, (z0 + z1) / 2), (x1 - x0, top, z1 - z0), m["shelf"], solid=True, seen=False)
    long_x = (x1 - x0) > (z1 - z0)
    for side in (0, 1):
        if long_x:
            b.box((x0 + 0.03 if side == 0 else x1 - 0.03, top / 2, (z0 + z1) / 2), (0.06, top, z1 - z0), m["shelf"])
        else:
            b.box(((x0 + x1) / 2, top / 2, z0 + 0.03 if side == 0 else z1 - 0.03), (x1 - x0, top, 0.06), m["shelf"])
    goods = ["tin_red", "tin_yellow", "tin_blue", "tin_green", "sack"]
    k = seed
    for r in range(rows):
        y = 0.25 + r * (top - 0.3) / rows
        b.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, 0.04, z1 - z0), m["shelf"])
        run = (x1 - x0) if long_x else (z1 - z0)
        u = 0.15
        while u < run - 0.15:
            k = (k * 7 + 3) % 11
            w = 0.14 + 0.03 * (k % 4)
            h = 0.16 + 0.04 * (k % 3)
            c = goods[k % len(goods)]
            if long_x:
                b.box((x0 + u, y + 0.02 + h / 2, (z0 + z1) / 2), (w, h, (z1 - z0) * 0.7), m[c])
            else:
                b.box(((x0 + x1) / 2, y + 0.02 + h / 2, z0 + u), ((x1 - x0) * 0.7, h, w), m[c])
            u += w + 0.05 + 0.02 * (k % 2)


shelves(IE - 0.5, IE, IN + 0.2, S - 2.6, 2.6, 5, 1)          # behind the counter, the east wall
shelves(IW + 0.2, IE - 1.2, IN, IN + 0.5, 2.6, 5, 4)         # the back wall
shelves(IW, IW + 0.5, IN + 1.0, 3.5, 2.4, 4, 6)              # the west wall
shelves(-2.6, -1.4, -3.5, 1.0, 1.6, 3, 9)                    # free-standing, the middle of the room
# Barrels and sacks by the door, a stove with its pipe to the ceiling.
for x, z in ((-1.6, 4.6), (-2.4, 4.9)):
    b.seen.lathe((x, -z), [(0.0, 0.3), (0.45, 0.36), (0.9, 0.3)], 12, m["barrel"])
    b.hit((x, 0.45, z), (0.6, 0.9, 0.6))
for x, z in ((1.4, 4.9), (1.9, 4.6)):
    b.box((x, 0.3, z), (0.5, 0.6, 0.35), m["sack"], solid=True)
b.seen.lathe((-4.2, 1.5), [(0.0, 0.32), (0.8, 0.32), (0.85, 0.2)], 10, m["iron"])     # the stove at (-4.2, -1.5)
b.box((-4.2, 0.4, -1.5), (0.6, 0.8, 0.6), m["iron"], solid=True, seen=False)
b.box((-4.2, 2.2, -1.5), (0.14, 2.8, 0.14), m["iron"])
# Lamps hanging from the ceiling, where the village puts its lights.
for x, y, z in LIGHTS:
    b.box((x, GF - 0.25, z), (0.02, 0.5, 0.02), m["iron"])
    b.box((x, y, z), (0.32, 0.12, 0.32), m["trim"])

b.done("The mill village's general store: frame, 13 x 12 m, two storeys, its gable and blank sign to the street, a tin awning; "
       "one room walked into on the ground floor: a counter, shelves of goods, barrels, a stove. Zero on the ground at the door's "
       "level in the middle; the front (the door) to +z. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)))
