"""The motel on the old highway (Ada's design, DEVLOG Windows 57, Part 9 step 8; the
district `out_roads`, "motels, filling stations and car dealers on the old highway").

Run with:  python art/build.py motel
Writes four models to mods/base/models/ and their records to art/data/:

  motel_rooms.glb   a two-storey row of seven rooms, 28 m long and 9 m deep: on each floor
                    a door and a window a room, an air-conditioner box under each window,
                    a hipped roof, and along the front an open walkway on the upper floor
                    (a slab on posts, a rail) under a flat canopy. The doors are shut (the
                    rooms are not walked into). Zero on the ground at the middle of the
                    front wall; the rooms lie to the north (-z), the walkway to the south.
                    The scene (mods/base/blocks/motel.tscn) uses it three times, round the
                    car park: two along the back and one, turned, down the west side.
  motel_stair.glb   the stair up to the walkway: 18 steps rising 3 m to the west over 5.4 m,
                    1.2 m wide, a solid ramp under them, a rail. Zero on the ground at its
                    top end (where it meets the walkway), in the middle of its width.
  motel_office.glb  the office at the street corner: one storey, 12 x 10 m, a glass front
                    to the south with the door (open: walked in), a canopy over it, a flat
                    roof behind a raised band. Inside, a floor and a back wall with a
                    doorway to the keys' room. Zero on the ground at its middle.
  motel_sign.glb    the pole sign by the kerb: a pole 9.4 m tall, a panel 6.6 x 3 m with
                    MOTEL in tubes on both faces and a tube round its edge, a smaller
                    plate under it (a lit strip, for vacancy), and an arrow pointing in.
                    The panel faces east and west, along the street. The tubes are the
                    roles "neon", "neon_vac" and "neon_arrow", which the scene's glow.gd
                    lights. Zero on the ground at the foot of the pole.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south.

Roles: "wall", "wall_band", "trim", "door", "glass", "roof", "floor", "concrete", "rail",
"ac", "dark", "sign", "pole", "neon", "neon_vac", "neon_arrow". Colours are here.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "wall": "#e9dcc0", "wall_band": "#2f7f86", "trim": "#f4f1e8", "door": "#c0543a",
    "glass": "#22303a", "roof": "#6d4a3a", "floor": "#9a958a", "concrete": "#b8b4aa",
    "rail": "#2f7f86", "ac": "#c9c9c2", "dark": "#1d1d1f", "sign": "#f2efe4", "pole": "#5a5d60",
    "neon": "#ff3b5c", "neon_vac": "#4dff7a", "neon_arrow": "#ffb23b",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.4 if role in ("glass", "neon", "neon_vac", "neon_arrow") else 0.85)
            for role, colour in COLOURS.items()}


# ---------------------------------------------------------------------------------------
# The row of rooms.
ROOMS = 7
ROOM_W = 4.0
LEN = ROOMS * ROOM_W                 # 28 m along x
DEEP = 9.0                           # the rooms reach 9 m north of the front wall
FLOOR = 3.0
TOP = 2 * FLOOR                      # the eaves
T = 0.25                             # wall thickness
WALK = 2.2                           # the walkway's depth, south of the front wall
DOOR_W, DOOR_H = 0.95, 2.15
WIN_W, WIN_SILL, WIN_HEAD = 1.5, 1.0, 2.2

m = start()
b = Build("motel_rooms")
X0, X1 = -LEN / 2, LEN / 2
FRONT = -T / 2                       # the front wall's middle line (its face at z 0)
BACK = -DEEP + T / 2


def room_gaps(floor):
    y = floor * FLOOR
    out = []
    for i in range(ROOMS):
        mid = X0 + ROOM_W * (i + 0.5)
        out.append((mid - 0.85, DOOR_W, y, y + DOOR_H))
        out.append((mid + 0.85, WIN_W, y + WIN_SILL, y + WIN_HEAD))
    return out


for floor in range(2):
    y0, y1 = floor * FLOOR, (floor + 1) * FLOOR
    b.wall("x", FRONT, X0, X1, y1, m["wall"], gaps=room_gaps(floor), thick=T, bottom=y0)
    for i in range(ROOMS):
        mid = X0 + ROOM_W * (i + 0.5)
        # The door, shut: a solid panel in the gap, its frame, a number plate.
        dx = mid - 0.85
        b.box((dx, y0 + DOOR_H / 2, FRONT), (DOOR_W, DOOR_H, 0.12), m["door"], solid=True)
        b.box((dx, y0 + DOOR_H + 0.06, 0.03), (DOOR_W + 0.2, 0.12, 0.06), m["trim"])
        for side in (-1, 1):
            b.box((dx + side * (DOOR_W / 2 + 0.05), y0 + DOOR_H / 2, 0.03), (0.1, DOOR_H, 0.06), m["trim"])
        b.box((dx, y0 + 1.75, 0.05), (0.22, 0.14, 0.02), m["trim"])
        b.box((dx + 0.35, y0 + 1.0, 0.04), (0.06, 0.06, 0.04), m["dark"])           # the handle
        # The window: the pane, solid so nobody walks through it, its frame, a curtain line.
        wx = mid + 0.85
        b.box((wx, y0 + (WIN_SILL + WIN_HEAD) / 2, FRONT), (WIN_W, WIN_HEAD - WIN_SILL, 0.04), m["glass"])
        b.hit((wx, y0 + (WIN_SILL + WIN_HEAD) / 2, FRONT), (WIN_W, WIN_HEAD - WIN_SILL, 0.12))
        for dy in (WIN_SILL, WIN_HEAD):
            b.box((wx, y0 + dy, 0.03), (WIN_W + 0.16, 0.08, 0.06), m["trim"])
        for side in (-1, 1):
            b.box((wx + side * (WIN_W / 2 + 0.04), y0 + (WIN_SILL + WIN_HEAD) / 2, 0.03), (0.08, WIN_HEAD - WIN_SILL, 0.06), m["trim"])
        b.box((wx, y0 + (WIN_SILL + WIN_HEAD) / 2, 0.035), (0.04, WIN_HEAD - WIN_SILL, 0.03), m["trim"])
        # The air conditioner through the wall under the window.
        b.box((wx, y0 + 0.62, 0.28), (0.7, 0.45, 0.56), m["ac"], solid=True)
        b.box((wx, y0 + 0.62, 0.57), (0.6, 0.35, 0.02), m["dark"])
    # A coloured band along the front at each floor's top.
    b.box((0, y1 - 0.2, 0.02), (LEN, 0.4, 0.06), m["wall_band"])
b.wall("x", BACK, X0, X1, TOP, m["wall"], thick=T)
for x in (X0 + T / 2, X1 - T / 2):
    b.wall("z", x, -DEEP + T, -T, TOP, m["wall"], thick=T)
b.box((0, FLOOR, -DEEP / 2), (LEN - 2 * T, 0.2, DEEP - 2 * T), m["floor"], solid=True)     # the floor between (unseen, holds the rooms' shape)
b.box((0, TOP - 0.1, -DEEP / 2), (LEN, 0.2, DEEP), m["wall"], solid=True)
# Small high windows at the back, one a room on each floor.
for floor in range(2):
    for i in range(ROOMS):
        mid = X0 + ROOM_W * (i + 0.5)
        b.box((mid + 0.8, floor * FLOOR + 2.1, -DEEP - 0.01), (0.8, 0.5, 0.04), m["glass"])
# The roof: hipped-looking, a low gable along the row.
b.gable((0, TOP, -DEEP / 2), (LEN + 0.6, DEEP + 0.6), 1.7, m["roof"], ridge="x", ends=m["roof"])

# The walkway on the upper floor: a slab on posts, a rail, a flat canopy over it.
b.box((0, FLOOR - 0.1, WALK / 2), (LEN, 0.2, WALK), m["concrete"], solid=True)
b.box((0, FLOOR - 0.3, WALK - 0.08), (LEN, 0.25, 0.16), m["wall_band"])
POSTS = [X0 + 0.15 + (LEN - 0.3) * k / ROOMS for k in range(ROOMS + 1)]
for x in POSTS:
    b.box((x, TOP / 2 + 0.1, WALK - 0.12), (0.18, TOP + 0.2, 0.18), m["rail"], solid=True)
b.box((0, FLOOR + 1.0, WALK - 0.12), (LEN, 0.07, 0.07), m["rail"])                  # the handrail
b.box((0, FLOOR + 0.12, WALK - 0.12), (LEN, 0.05, 0.05), m["rail"])
for k in range(ROOMS * 8):
    x = X0 + 0.25 + (LEN - 0.5) * k / (ROOMS * 8 - 1)
    b.box((x, FLOOR + 0.55, WALK - 0.12), (0.03, 0.85, 0.03), m["rail"])
b.hit((0, FLOOR + 0.55, WALK - 0.12), (LEN, 1.1, 0.12))
b.box((0, TOP + 0.1, WALK / 2 + 0.15), (LEN + 0.3, 0.2, WALK + 0.3), m["trim"], solid=True)
b.box((0, TOP + 0.1, WALK + 0.31), (LEN + 0.3, 0.32, 0.04), m["wall_band"])
# A kerb along the foot of the walkway, where the car park stops.
b.box((0, 0.075, WALK / 2), (LEN, 0.15, WALK), m["concrete"], solid=True)

b.done("A motel's row of seven rooms: two storeys, 28 x 9 m, doors and windows on each floor, an upper walkway on posts under a canopy. "
       "Zero on the ground at the middle of the front wall; rooms to the north. Doors shut. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 3.5, -2.5)))


# ---------------------------------------------------------------------------------------
# The stair: rises to the west, its top at x 0 (where it meets the walkway's end).
m = start()
s = Build("motel_stair")
RUN, STEPS, SW = 5.4, 18, 1.2
for i in range(STEPS):
    f = (i + 0.5) / STEPS
    s.box((RUN - RUN * f, FLOOR * (i + 1) / STEPS - 0.05, 0), (RUN / STEPS + 0.02, 0.1, SW), m["concrete"])
s.beam((RUN, 0.0, 0), (0.0, FLOOR, 0), SW, 0.12, m["concrete"], solid=True, seen=False)
s.box((-0.4, FLOOR - 0.1, 0), (0.8, 0.2, SW), m["concrete"], solid=True)         # the landing onto the walkway
for z in (-SW / 2 - 0.03, SW / 2 + 0.03):
    s.beam((RUN, 0.15, z), (0.0, FLOOR + 0.15, z), 0.06, 0.3, m["rail"])          # the strings
    s.beam((RUN, 1.0, z), (0.0, FLOOR + 1.0, z), 0.06, 0.06, m["rail"])           # the rails
    for k in range(4):
        x = RUN * (1 - k / 3)
        s.box((x, FLOOR * (k / 3) + 0.5, z), (0.05, 1.0, 0.05), m["rail"])
s.hit((RUN / 2, FLOOR / 2 + 0.6, SW / 2 + 0.08), (RUN, FLOOR + 1.2, 0.08))
s.done("The motel's stair: 18 steps rising 3 m westward over 5.4 m, 1.2 m wide, with a solid ramp and rails. Zero on the ground under its top end.",
       shots=(("front", 20, 15), ("back", 200, 15)), middle=bl((2.7, 1.5, 0)))


# ---------------------------------------------------------------------------------------
# The office: 12 x 10, one storey, door in the glass front to the south.
m = start()
o = Build("motel_office")
OX, OZ, OH = 12.0, 10.0, 3.8
W, E, N, S = -OX / 2, OX / 2, -OZ / 2, OZ / 2
OFFICE_DOOR_X, OFFICE_DOOR_W, OFFICE_DOOR_H = -2.5, 1.8, 2.4
# The glass front: low wall, big panes, the door gap.
o.wall("x", S - T / 2, W, E, OH, m["wall"], gaps=[(OFFICE_DOOR_X, OFFICE_DOOR_W, 0.0, OFFICE_DOOR_H), (1.9, 6.4, 0.6, 2.8)], thick=T)
o.box((1.9, 1.7, S - T / 2), (6.4, 2.2, 0.05), m["glass"])
o.hit((1.9, 1.7, S - T / 2), (6.4, 2.2, 0.12))
for x in (-1.3, 1.9, 5.1):
    o.box((x, 1.7, S + 0.02), (0.1, 2.2, 0.08), m["trim"])
o.box((1.9, 2.84, S + 0.02), (6.6, 0.08, 0.08), m["trim"])
o.box((1.9, 0.56, S + 0.02), (6.6, 0.08, 0.08), m["trim"])
for side in (-1, 1):
    o.box((OFFICE_DOOR_X + side * (OFFICE_DOOR_W / 2 + 0.06), OFFICE_DOOR_H / 2, S + 0.02), (0.12, OFFICE_DOOR_H, 0.08), m["trim"])
o.box((OFFICE_DOOR_X, OFFICE_DOOR_H + 0.06, S + 0.02), (OFFICE_DOOR_W + 0.24, 0.12, 0.08), m["trim"])
# The other walls, a window on the west side to the car park.
o.wall("x", N + T / 2, W, E, OH, m["wall"], thick=T)
o.wall("z", W + T / 2, N + T, S - T, OH, m["wall"], gaps=[(0.0, 3.0, 1.0, 2.6)], thick=T)
o.box((W + T / 2, 1.8, 0.0), (0.05, 1.6, 3.0), m["glass"])
o.hit((W + T / 2, 1.8, 0.0), (0.12, 1.6, 3.0))
o.wall("z", E - T / 2, N + T, S - T, OH, m["wall"], thick=T)
# A band round the top, standing above the roof (it hides the flat roof, as these do).
for along, at, a, c in (("x", S + 0.05, W - 0.1, E + 0.1), ("x", N - 0.05, W - 0.1, E + 0.1),
                        ("z", W - 0.05, N, S), ("z", E + 0.05, N, S)):
    o.wall(along, at, a, c, OH + 0.7, m["wall_band"], thick=0.12, bottom=OH - 0.4, solid=False)
o.box((0, OH - 0.1, 0), (OX, 0.2, OZ), m["roof"], solid=True)
# The canopy over the door, on two posts.
o.box((OFFICE_DOOR_X, 2.95, S + 1.4), (3.4, 0.18, 2.8), m["trim"], solid=True)
o.box((OFFICE_DOOR_X, 3.1, S + 2.78), (3.4, 0.3, 0.06), m["wall_band"])
for dx in (-1.55, 1.55):
    o.box((OFFICE_DOOR_X + dx, 1.45, S + 2.65), (0.14, 2.9, 0.14), m["rail"], solid=True)
o.box((OFFICE_DOOR_X, 0.03, S + 1.4), (3.4, 0.06, 2.8), m["concrete"], solid=True)    # the slab under the canopy (low: walked over)
# Inside: the floor, the back wall with a doorway into the keys' room.
o.box((0, 0.02, 0), (OX - 2 * T, 0.04, OZ - 2 * T), m["floor"])
o.wall("x", -1.2, W + T, E - T, OH - 0.2, m["wall"], gaps=[(3.5, 1.0, 0.0, 2.2)], thick=0.15)
o.box((-3.0, 2.6, -1.1), (2.0, 0.6, 0.04), m["wall_band"])                        # a board behind the desk (for the keys)
for i in range(12):
    o.box((-3.8 + 0.15 * (i % 6) * 1.1, 2.5 + 0.2 * (i // 6), -1.06), (0.04, 0.08, 0.02), m["dark"])

o.done("The motel's office: one storey, 12 x 10 x 4.5 m, a glass front with an open door under a canopy, a back room. Walk-in. "
       "Zero on the ground at its middle. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 2.0, 0)))


# ---------------------------------------------------------------------------------------
# The pole sign. The panel faces east and west (along the street); tubes glow.
m = start()
g = Build("motel_sign")
POLE_H = 9.4
PW, PH, PD = 6.6, 3.0, 0.5             # the panel: along z, up, along x
PY = 7.6                               # the panel's middle
g.box((0, POLE_H / 2, 0), (0.4, POLE_H, 0.4), m["pole"], solid=True)
g.box((0, 0.2, 0), (1.0, 0.4, 1.0), m["concrete"], solid=True)                  # the footing
g.box((0, PY, 0), (PD, PH, PW), m["sign"], solid=True)
g.box((0, PY + PH / 2 + 0.1, 0), (PD + 0.1, 0.2, PW + 0.1), m["wall_band"])
g.box((0, PY - PH / 2 - 0.1, 0), (PD + 0.1, 0.2, PW + 0.1), m["wall_band"])

# MOTEL in tubes: strokes on a grid 4 wide and 6 tall.
LETTERS = {
    "M": [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 6), (2, 3)), ((4, 6), (2, 3))],
    "O": [((0, 0), (4, 0)), ((4, 0), (4, 6)), ((4, 6), (0, 6)), ((0, 6), (0, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "E": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3, 3)), ((0, 0), (4, 0))],
    "L": [((0, 6), (0, 0)), ((0, 0), (4, 0))],
}
U = 0.22
TUBE = 0.11
WORD = "MOTEL"
WIDE = (len(WORD) * 4 + (len(WORD) - 1) * 1.5) * U
for face in (1, -1):                   # +1 the east face (read from the east), -1 the west
    x = face * (PD / 2 + 0.05)
    right = -face                      # on the east face, the reader's right is north (-z)
    for n, ch in enumerate(WORD):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            za = right * ((u0 + ua) * U - WIDE / 2)
            zb = right * ((u0 + ub) * U - WIDE / 2)
            ya = PY - 3 * U + va * U
            yb = PY - 3 * U + vb * U
            if abs(za - zb) < 1e-6 and abs(ya - yb) < 1e-6:
                continue
            g.beam((x, ya, za), (x, yb, zb), 0.08, TUBE, m["neon"])
        # (round the strokes' ends: a little square at each corner)
        for (ua, va), (ub, vb) in LETTERS[ch]:
            for uu, vv in ((ua, va), (ub, vb)):
                g.box((x, PY - 3 * U + vv * U, right * ((u0 + uu) * U - WIDE / 2)), (0.08, TUBE, TUBE), m["neon"])
    # The tube round the panel's edge.
    for dy in (-PH / 2 + 0.18, PH / 2 - 0.18):
        g.box((x, PY + dy, 0), (0.08, 0.08, PW - 0.3), m["neon"])
    for dz in (-PW / 2 + 0.18, PW / 2 - 0.18):
        g.box((x, PY, dz), (0.08, PH - 0.3, 0.08), m["neon"])

# The vacancy plate under the panel, a green strip lit on both faces.
VY = 5.35
g.box((0, VY, 0), (0.3, 0.8, 4.2), m["sign"], solid=True)
for face in (1, -1):
    x = face * 0.18
    g.box((x, VY, 0), (0.06, 0.34, 3.4), m["neon_vac"])
# The arrow pointing in (to the west, the car park side), above the plate.
AY = 4.3
g.box((0, AY, -1.6), (0.25, 0.25, 3.6), m["pole"], solid=True)                    # its arm
for face in (1, -1):
    x = face * 0.16
    g.box((x, AY, -1.4), (0.06, 0.16, 2.6), m["neon_arrow"])
    g.beam((x, AY, -2.9), (x, AY + 0.45, -2.45), 0.06, 0.16, m["neon_arrow"])
    g.beam((x, AY, -2.9), (x, AY - 0.45, -2.45), 0.06, 0.16, m["neon_arrow"])

g.done("The motel's pole sign: a pole 9.4 m tall, a 6.6 x 3 m panel facing east and west with MOTEL in tubes on both faces, a vacancy strip and an arrow. "
       "Tube roles 'neon', 'neon_vac', 'neon_arrow' glow (core/blocks/glow.gd). Zero at the foot of the pole.",
       shots=(("front", 90, 10), ("back", 270, 10)), middle=bl((0, 6.5, 0)))
