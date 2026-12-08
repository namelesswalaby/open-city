"""Stanehollow's terraced rows (Ada's design, DEVLOG Windows 84, Part 3: "stone_row (one scene,
seven squares, turned to face its street): two rows of six stone cottages, walled back yards,
sheds, washing"; Part 5, item 3; the PC's item 51).

Run with:  python art/build.py stone_row
Writes three models to mods/base/models/ and their records to art/data/. The row's eleven shut
cottages are the pub's stone_cottage (art/stanehollow_pub.py); these are what it lacked:

  stone_cottage_open.glb  the stone_cottage's twin, walked into: the same 6 x 6.5 m of grey stone
                          and slate, but its front door stands open (no leaf hung) onto one
                          kitchen-living room: boards, a beamed ceiling at 2.6 m, a black range
                          in the chimney breast of the east gable, a table. The back door to the
                          yard is shut. Zero on the ground at the middle of the front face; the
                          cottage to the north (-z), as the pub's.
  stone_privy.glb         the shed at the bottom of a back yard: a stone coal house and privy
                          under one lean-to slate roof, 2.4 x 1.6 m, two plank doors (shut). Zero
                          at the middle of its front face; the shed to the north.
  washing_line.glb        two posts 5 m apart and a line between them at 2 m, with washing on it
                          (sheets, shirts, a towel: not solid; the posts are). Zero on the ground
                          at the middle, the line along x.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The numbers that
tools/make_stone_row.py and tools/stone_row.gd use are the capitals below.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8e8c86", "stone_light": "#a7a49c", "stone_dark": "#4a4844", "slate": "#3d4247",
    "door": "#2f4a3a", "frame": "#e6e1d4", "glass": "#1f2a30", "boards": "#6b5038", "beam": "#3b2c1f",
    "range": "#1b1b1c", "brass": "#b8913a", "table": "#7a5a3c", "plank": "#5a4a3a", "post": "#4b3a2a",
    "line": "#d8d4c8", "sheet": "#ece9e0", "shirt_blue": "#5b7fa6", "shirt_red": "#a5483f", "towel": "#d9b44a",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("glass", "brass") else 0.92)
            for role, colour in COLOURS.items()}


T = 0.5                                # a stone wall's thickness
WIN_W, WIN_SILL, WIN_HEAD = 1.1, 0.9, 2.2

# ---------------------------------------------------------------------------------------
# The open cottage: stone_cottage's numbers (art/stanehollow_pub.py), the door left open.
COT_W, COT_D = 6.0, 6.5
COT_UP = 2.6                           # the upper floor (the room's ceiling)
COT_EAVES = 4.9
COT_DOOR_X, COT_DOOR_W, COT_DOOR_H = -1.4, 1.0, 2.1
BACK_DOOR_X = 0.8                      # the back door to the yard, shut
RANGE = (2.15, -3.25, 0.7, 1.0, 1.6)   # the range in the east gable's breast: middle x, middle z, depth, height, width
TABLE = (-0.6, -3.6, 1.4, 0.8, 0.9)    # the table: middle x, middle z, length (x), height, depth (z)

m = start()
c = Build("stone_cottage_open")
W, E, N, S = -COT_W / 2, COT_W / 2, -COT_D, 0.0
# The front wall, built in pieces so the door and the window under the upper windows stay apart.
up0, up1 = COT_UP + 0.6, COT_UP + 1.7
for p0, p1, y0, y1 in [
        (W, COT_DOOR_X - 0.5, 0.0, COT_EAVES),                       # west of the door, full height
        (COT_DOOR_X - 0.5, COT_DOOR_X + 0.5, COT_DOOR_H, up0),       # over the door, to the upper window's sill
        (COT_DOOR_X - 0.5, COT_DOOR_X + 0.5, up1, COT_EAVES),        # over the upper window
        (COT_DOOR_X - 0.5, COT_DOOR_X - 0.45, up0, up1),             # the upper window is 0.9 wide in a 1.0 column
        (COT_DOOR_X + 0.45, COT_DOOR_X + 0.5, up0, up1),
        (COT_DOOR_X + 0.5, 1.3 - WIN_W / 2, 0.0, COT_EAVES),         # between the door and the window
        (1.3 - WIN_W / 2, 1.3 + WIN_W / 2, 0.0, WIN_SILL),           # the window's column
        (1.3 - WIN_W / 2, 1.3 + WIN_W / 2, WIN_HEAD, up0),
        (1.3 - WIN_W / 2, 1.3 - 0.45, up0, up1),
        (1.3 + 0.45, 1.3 + WIN_W / 2, up0, up1),
        (1.3 - WIN_W / 2, 1.3 + WIN_W / 2, up1, COT_EAVES),
        (1.3 + WIN_W / 2, E, 0.0, COT_EAVES)]:
    if p1 - p0 > 0.01:
        c.box(((p0 + p1) / 2, (y0 + y1) / 2, S - T / 2), (p1 - p0, y1 - y0, T), m["stone"], solid=True)
# The window: pane (solid), frame, sill, lintel. The upper windows' panes.
yc = (WIN_SILL + WIN_HEAD) / 2
c.box((1.3, yc, S - T / 2), (WIN_W, WIN_HEAD - WIN_SILL, 0.05), m["glass"])
c.hit((1.3, yc, S - T / 2), (WIN_W, WIN_HEAD - WIN_SILL, 0.12))
c.box((1.3, yc, S - 0.12), (0.06, WIN_HEAD - WIN_SILL, 0.04), m["frame"])
c.box((1.3, WIN_SILL - 0.06, S), (WIN_W + 0.3, 0.12, 0.2), m["stone_light"])
c.box((1.3, WIN_HEAD + 0.12, S - 0.02), (WIN_W + 0.4, 0.24, 0.12), m["stone_light"])
for x in (COT_DOOR_X, 1.3):
    c.box((x, (up0 + up1) / 2, S - T / 2), (0.9, up1 - up0, 0.05), m["glass"])
    c.hit((x, (up0 + up1) / 2, S - T / 2), (0.9, up1 - up0, 0.12))
    c.box((x, up0 - 0.06, S), (1.2, 0.12, 0.2), m["stone_light"])
    c.box((x, (up0 + up1) / 2, S - 0.12), (0.05, up1 - up0, 0.04), m["frame"])
# The doorway: the lintel stone, the step (low: walked over), the door itself standing open
# against the inside of the wall to the west (a leaf turned back, not across the way in), solid
# where it is drawn (item 218: walked through, it read as being in the wall).
c.box((COT_DOOR_X, 2.28, S - 0.02), (1.5, 0.36, 0.12), m["stone_light"])
c.box((COT_DOOR_X, 0.04, S + 0.2), (1.3, 0.08, 0.4), m["stone_light"])
c.box((COT_DOOR_X - COT_DOOR_W / 2 + 0.05, COT_DOOR_H / 2, S - T - 0.5), (0.06, COT_DOOR_H, 0.95), m["door"], solid=True)   # solid as drawn (item 218)
# The back wall, the back door shut; the gables.
c.wall("x", N + T / 2, W, E, COT_EAVES, m["stone"], thick=T, gaps=[(BACK_DOOR_X, 0.9, 0.0, 2.0), (-1.6, 0.9, 1.0, 2.0)])
c.box((BACK_DOOR_X, 1.0, N + T / 2), (0.9, 2.0, 0.12), m["door"], solid=True)
c.hit((-1.6, 1.5, N + T / 2), (0.9, 1.0, 0.12))
c.box((-1.6, 1.5, N + T / 2), (0.9, 1.0, 0.05), m["glass"])
c.wall("z", W + T / 2, N + T, S - T, COT_EAVES, m["stone"], thick=T)
c.wall("z", E - T / 2, N + T, S - T, COT_EAVES, m["stone"], thick=T)
# The upper floor (the room's ceiling), beams under it, the floor of boards.
c.box((0, COT_UP + 0.1, -COT_D / 2), (COT_W - 2 * T, 0.2, COT_D - 2 * T), m["boards"], solid=True)
for k in range(4):
    x = W + T + 0.7 + k * (COT_W - 2 * T - 1.4) / 3
    c.box((x, COT_UP - 0.1, -COT_D / 2), (0.2, 0.2, COT_D - 2 * T), m["beam"])
c.box((0, 0.02, -COT_D / 2), (COT_W - 2 * T, 0.04, COT_D - 2 * T), m["boards"])
# The range in the east gable: the breast of stone to the ceiling, the black iron range in it.
rx, rz, rd, rh, rw = RANGE
c.box((E - T - 0.35, COT_UP / 2, rz), (0.7, COT_UP, 2.2), m["stone"], solid=True)
c.box((rx - 0.02, rh / 2, rz), (rd, rh, rw), m["range"], solid=True)
c.box((rx - rd / 2 - 0.01, rh * 0.55, rz), (0.03, 0.08, rw * 0.9), m["brass"])            # the rail
c.box((rx, rh + 0.6, rz), (0.08, 0.06, rw + 0.4), m["beam"])                               # the mantel shelf
# The table, solid; two stools (not solid: kicked about would be a prop's job).
tx, tz, tl, th, td = TABLE
c.box((tx, th - 0.03, tz), (tl, 0.06, td), m["table"], solid=True)
for dx in (-tl / 2 + 0.08, tl / 2 - 0.08):
    for dz in (-td / 2 + 0.08, td / 2 - 0.08):
        c.box((tx + dx, (th - 0.06) / 2, tz + dz), (0.07, th - 0.06, 0.07), m["table"], solid=True)
for dx in (-0.45, 0.45):
    c.box((tx + dx, 0.22, tz + td / 2 + 0.35), (0.3, 0.44, 0.3), m["table"])
# The roof, the ridge, the chimney on the east gable (over the range).
c.gable((0, COT_EAVES, -COT_D / 2), (COT_W + 0.4, COT_D + 0.5), 2.2, m["slate"], ridge="x", ends=m["stone"])
c.box((0, COT_EAVES + 2.25, -COT_D / 2), (COT_W + 0.4, 0.12, 0.26), m["stone_dark"])
c.box((E - 0.5, COT_EAVES + 2.6, -COT_D / 2), (0.8, 1.6, 1.1), m["stone"], solid=True)
c.box((E - 0.5, COT_EAVES + 3.42, -COT_D / 2), (0.9, 0.1, 1.2), m["stone_light"])
c.box((E - 0.5, COT_EAVES + 3.62, -COT_D / 2), (0.26, 0.3, 0.26), m["stone_dark"])
c.done("A Stanehollow cottage walked into: stone_cottage's twin, its front door open onto one kitchen-living room "
       "(boards, beams, a black range in the east gable, a table). Back door shut. "
       "Zero on the ground at the middle of the front face; the cottage to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 2.6, -3.2)))

# ---------------------------------------------------------------------------------------
# The shed at the bottom of the yard: coal house and privy under one lean-to.
PRIVY_W, PRIVY_D = 2.4, 1.6
PRIVY_FRONT_H, PRIVY_BACK_H = 2.2, 1.8         # the lean-to falls to the back (the yard wall)

m = start()
s = Build("stone_privy")
W, E, N, S = -PRIVY_W / 2, PRIVY_W / 2, -PRIVY_D, 0.0
s.box((0, PRIVY_FRONT_H / 2, S - 0.15), (PRIVY_W, PRIVY_FRONT_H, 0.3), m["stone"], solid=True)
s.box((0, PRIVY_BACK_H / 2, N + 0.15), (PRIVY_W, PRIVY_BACK_H, 0.3), m["stone"], solid=True)
for x in (W + 0.15, E - 0.15, 0.0):
    s.box((x, PRIVY_BACK_H / 2, -PRIVY_D / 2), (0.3 if x else 0.15, PRIVY_BACK_H, PRIVY_D - 0.6), m["stone"], solid=x != 0.0)
for x in (-0.6, 0.6):                                                        # the two plank doors, shut
    s.box((x, 0.9, S + 0.01), (0.75, 1.8, 0.04), m["plank"])
    s.box((x + 0.25, 0.95, S + 0.04), (0.05, 0.05, 0.04), m["range"])                       # a latch
s.beam((0, PRIVY_FRONT_H + 0.05, S + 0.25), (0, PRIVY_BACK_H + 0.05, N - 0.25), PRIVY_W + 0.3, 0.08, m["slate"], solid=True)
s.done("A Stanehollow back-yard shed: coal house and privy in grey stone under a lean-to slate roof, 2.4 x 1.6 m, two plank doors shut. "
       "Zero at the middle of the front face; the shed to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 10), ("back", 205, 10)), middle=bl((0, 1.0, -0.8)))

# ---------------------------------------------------------------------------------------
# A washing line: two posts, a line, the washing (not solid).
LINE_LONG, LINE_Y = 5.0, 2.0

m = start()
w = Build("washing_line")
for x in (-LINE_LONG / 2, LINE_LONG / 2):
    w.box((x, LINE_Y / 2 + 0.1, 0), (0.1, LINE_Y + 0.2, 0.1), m["post"], solid=True)
    w.box((x, LINE_Y + 0.1, 0), (0.08, 0.06, 0.6), m["post"])
w.box((0, LINE_Y, 0), (LINE_LONG, 0.02, 0.02), m["line"])
for x0, wide, drop, role in [(-2.1, 1.4, 1.1, "sheet"), (-0.55, 0.6, 0.7, "shirt_blue"), (0.2, 0.6, 0.7, "shirt_red"),
                             (0.95, 0.5, 0.55, "towel"), (1.55, 0.8, 1.0, "sheet")]:
    w.box((x0 + wide / 2, LINE_Y - drop / 2, 0.0), (wide, drop, 0.02), m[role])
    w.box((x0 + 0.05, LINE_Y + 0.02, 0.0), (0.03, 0.08, 0.04), m["post"])                  # a peg
w.done("A washing line: two posts 5 m apart, a line at 2 m with sheets, shirts and a towel on it (the washing not solid, the posts solid). "
       "Zero on the ground at the middle, the line along x. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 6), ("back", 205, 6)), middle=bl((0, 1.4, 0)))
