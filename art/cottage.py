"""The cottage on a home plot (the PC's item 314; walaby, 2026-12-08: "could we make this more like a
house"). The player's home by the start: until now its scene (mods/base/homes/cottage.tscn) had no
Model, so core/home.gd drew its bare solid boxes.

Run with:  python art/build.py cottage
Writes mods/base/models/cottage.glb and its record to art/data/.

  cottage.glb   one room of 7 x 8 m under a pitched slate roof (the ridge along x, 2.4 m over the
                eaves, overhanging 0.5 m all round), rendered walls on a stone plinth, a brick chimney
                stack on the west gable, four window openings with white frames, sills and glazing
                bars (one each side of the door, one in each other wall), the doorway in the middle
                of the front (+Z) with its frame, a stone step and a small gabled hood on two posts.
                Inside: a plank floor and a ceiling.

It is drawn only: nothing in it is solid (no "solid-colonly" part). What is solid stays the scene's
"Solids" boxes, which core/home.gd puts on the home's still body, so the room, the door, the bed,
chest, wardrobe and drive keep the places core/home.gd and tools/check_homes.py expect. The window
panes are not here either: they are the scene's "WindowLights" (core/blocks/night_light.gd), lit
while the street lamps are.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. Zero on the ground at the
middle of the room; the floor's top at y 0.2 (the scene's Floor box).

Roles: "wall", "plinth", "trim", "roof", "ridge", "brick", "pot", "door_frame", "floor",
"ceiling", "step". Colours are here.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "wall": "#e8dfcb", "plinth": "#8b867c", "trim": "#f3f1ea", "roof": "#4a4f57", "ridge": "#3a3e44",
    "brick": "#8e4a36", "pot": "#b0633f", "door_frame": "#2f5a43", "floor": "#8a6a48",
    "ceiling": "#efe9dc", "step": "#a9a398",
}

oc.reset()
m = {role: oc.mat(role, colour, rough=0.85) for role, colour in COLOURS.items()}
b = Build("cottage", solid_name=None)

W, D = 7.0, 8.0                 # outside: x from -3.5 to 3.5, z from -4 to 4 (the scene's walls)
EAVES = 2.8                     # the walls' top
RISE = 2.4                      # the ridge over the eaves
OVER = 0.5                      # the roof's overhang, all round
T = 0.24                        # the walls drawn (the scene's solid walls are 0.2, on the same lines)
XS, ZS = 3.4, 3.9               # the walls' middle lines
DOOR_W, DOOR_H = 1.2, 2.3       # the doorway (the scene's jambs and lintel leave it)
WIN_W, SILL, HEAD = 1.0, 0.95, 2.05
FRONT_WIN = (-2.1, 2.1)
WEST_WIN, EAST_WIN, BACK_WIN = -1.6, 0.3, 0.0

win = [(x, WIN_W, SILL, HEAD) for x in FRONT_WIN]
b.wall("x", ZS, -W / 2, W / 2, EAVES, m["wall"], gaps=win + [(0.0, DOOR_W, 0.0, DOOR_H)], thick=T)
b.wall("x", -ZS, -W / 2, W / 2, EAVES, m["wall"], gaps=[(BACK_WIN, WIN_W, SILL, HEAD)], thick=T)
b.wall("z", -XS, -ZS + T / 2, ZS - T / 2, EAVES, m["wall"], gaps=[(WEST_WIN, WIN_W, SILL, HEAD)], thick=T)
b.wall("z", XS, -ZS + T / 2, ZS - T / 2, EAVES, m["wall"], gaps=[(EAST_WIN, WIN_W, SILL, HEAD)], thick=T)

# The plinth: a band of stone round the foot, proud of the render.
PL = 0.42
for z in (ZS + T / 2 + 0.03, -ZS - T / 2 - 0.03):
    for x0, x1 in ((-W / 2 - 0.06, -DOOR_W / 2 - 0.1), (DOOR_W / 2 + 0.1, W / 2 + 0.06)) if z > 0 else ((-W / 2 - 0.06, W / 2 + 0.06),):
        b.box(((x0 + x1) / 2, PL / 2, z), (x1 - x0, PL, 0.06), m["plinth"])
for x in (XS + T / 2 + 0.03, -XS - T / 2 - 0.03):
    b.box((x, PL / 2, 0), (0.06, PL, D + 0.12), m["plinth"])
# Corner boards, white, up each corner.
for x in (-W / 2 + 0.02, W / 2 - 0.02):
    for z in (-D / 2 + 0.02, D / 2 - 0.02):
        b.box((x, (PL + EAVES) / 2, z), (0.16, EAVES - PL, 0.16), m["trim"])
# A white band under the eaves, front and back.
for z in (D / 2 + 0.03, -D / 2 - 0.03):
    b.box((0, EAVES - 0.12, z), (W + 0.06, 0.24, 0.06), m["trim"])


def window_frame(face, along_at):
    """Frame, sill and glazing bars round a window opening, on the wall's outer face.
    face: "front", "back", "west", "east"; along_at: the window's middle along the wall."""
    out = {"front": (0, 1), "back": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
    mid_y = (SILL + HEAD) / 2
    h = HEAD - SILL
    if out[0] == 0:                      # a wall along x
        z = out[1] * (ZS + T / 2 + 0.03)
        zi = out[1] * ZS                  # the glazing bars sit in the pane's plane
        x = along_at
        for s in (-1, 1):
            b.box((x + s * (WIN_W / 2 + 0.05), mid_y, z), (0.1, h + 0.2, 0.06), m["trim"])
        b.box((x, HEAD + 0.05, z), (WIN_W + 0.2, 0.1, 0.06), m["trim"])
        b.box((x, SILL - 0.04, out[1] * (ZS + T / 2 + 0.08)), (WIN_W + 0.3, 0.08, 0.16), m["trim"])
        b.box((x, mid_y, zi + out[1] * 0.03), (0.05, h, 0.03), m["trim"])
        b.box((x, SILL + h * 0.55, zi + out[1] * 0.03), (WIN_W, 0.05, 0.03), m["trim"])
    else:                                # a wall along z
        xx = out[0] * (XS + T / 2 + 0.03)
        xi = out[0] * XS
        z = along_at
        for s in (-1, 1):
            b.box((xx, mid_y, z + s * (WIN_W / 2 + 0.05)), (0.06, h + 0.2, 0.1), m["trim"])
        b.box((xx, HEAD + 0.05, z), (0.06, 0.1, WIN_W + 0.2), m["trim"])
        b.box((out[0] * (XS + T / 2 + 0.08), SILL - 0.04, z), (0.16, 0.08, WIN_W + 0.3), m["trim"])
        b.box((xi + out[0] * 0.03, mid_y, z), (0.03, h, 0.05), m["trim"])
        b.box((xi + out[0] * 0.03, SILL + h * 0.55, z), (0.03, 0.05, WIN_W), m["trim"])


for x in FRONT_WIN:
    window_frame("front", x)
window_frame("back", BACK_WIN)
window_frame("west", WEST_WIN)
window_frame("east", EAST_WIN)

# The doorway: a dark green frame, and a fanlight band over it.
FZ = ZS + T / 2 + 0.03
for s in (-1, 1):
    b.box((s * (DOOR_W / 2 + 0.06), DOOR_H / 2, FZ), (0.12, DOOR_H + 0.12, 0.08), m["door_frame"])
b.box((0, DOOR_H + 0.08, FZ), (DOOR_W + 0.36, 0.16, 0.08), m["door_frame"])
# The stone step in front (over the scene's ramp, which goes from the floor down to the path).
b.box((0, 0.1, 4.42), (1.7, 0.2, 0.9), m["step"])
# The hood over the door: a little gabled roof on two white posts.
HZ0, HZ1, HY = 3.95, 5.3, 2.42
for s in (-1, 1):
    b.box((s * 0.95, HY / 2, 5.15), (0.12, HY, 0.12), m["trim"])
    b.box((s * 0.95, HY - 0.05, (HZ0 + HZ1) / 2), (0.1, 0.1, HZ1 - HZ0), m["trim"])      # the brackets back to the wall
b.box((0, HY - 0.05, 5.15), (2.0, 0.12, 0.12), m["trim"])
b.gable((0, HY, (HZ0 + HZ1) / 2), (2.2, HZ1 - HZ0), 0.45, m["roof"], ridge="z", ends=m["trim"], solid=False)

# Inside: a plank floor (its top just over the scene's floor box), and a ceiling under the roof.
b.box((0, 0.2, 0), (W - 2 * T - 0.4, 0.012, D - 2 * T - 0.4), m["floor"])
for i in range(9):
    zz = -D / 2 + T + 0.2 + (i + 0.5) * (D - 2 * T - 0.4) / 9
    b.box((0, 0.207, zz), (W - 2 * T - 0.4, 0.004, 0.02), m["ceiling"])               # the joins between planks
b.box((0, EAVES - 0.06, 0), (W - 2 * T, 0.06, D - 2 * T), m["ceiling"])

# The roof: the gable walls (a wedge in the walls' render), then two slopes of slate over it with
# their overhang, a ridge cap, and barge boards at the gable ends.
b.gable((0, EAVES, 0), (W, D), RISE, m["roof"], ridge="x", ends=m["wall"], solid=False)
slope = RISE / (D / 2)
eave_y = EAVES - OVER * slope
for s in (1, -1):
    a = (0, eave_y + 0.1, s * (D / 2 + OVER))
    c = (0, EAVES + RISE + 0.1, 0)
    b.beam(a, c, W + 2 * OVER, 0.14, m["roof"])
    b.box((0, eave_y - 0.02, s * (D / 2 + OVER - 0.02)), (W + 2 * OVER, 0.22, 0.06), m["trim"])     # the fascia
    for x in (-(W / 2 + OVER - 0.03), W / 2 + OVER - 0.03):
        b.beam((x, eave_y - 0.02, s * (D / 2 + OVER)), (x, EAVES + RISE - 0.02, 0), 0.06, 0.24, m["trim"])
b.beam((-(W / 2 + OVER), EAVES + RISE + 0.2, 0), (W / 2 + OVER, EAVES + RISE + 0.2, 0), 0.3, 0.14, m["ridge"])

# The chimney: a brick stack outside the west gable, up through the overhang, past the ridge.
CX, CZ, CW, CD = -3.82, -0.1, 0.62, 1.0
TOP = EAVES + RISE + 0.9
b.box((CX - 0.04, 0.9, CZ), (CW + 0.08, 1.8, CD + 0.3), m["brick"])                # the breast, wider at the foot
b.box((CX, TOP / 2, CZ), (CW, TOP, CD), m["brick"])
b.box((CX, TOP + 0.06, CZ), (CW + 0.12, 0.12, CD + 0.12), m["plinth"])           # the cap
for dz in (-0.22, 0.22):
    b.box((CX, TOP + 0.3, CZ + dz), (0.24, 0.36, 0.24), m["pot"])

b.done("The cottage on a home plot: one room, 7 x 8 m, rendered walls on a stone plinth, a pitched slate roof (ridge along x, "
       "2.4 m rise, 0.5 m overhang), a brick chimney on the west gable, framed windows on every side, a door to +Z with a step and a hood on posts. "
       "Drawn only (the scene's Solids are what is solid); the panes are the scene's WindowLights. Zero on the ground at the room's middle.",
       shots=(("front", 25, 14), ("back", 205, 14)), middle=bl((0, 2.6, 0)))
