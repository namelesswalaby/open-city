"""The family house on the home plot by the start (the PC's item 316; walaby, 2026-12-08: "we need a
proper like six bedroom house with a garage at a minimum. theres plenty of space there.").

Run with:  python art/build.py house
Writes mods/base/models/house.glb and its record to art/data/.

  house.glb   a two-storey family house of the town's own era, 16 x 12 m, with a garage for two cars
              (7.5 x 12 m) on its east side under two more bedrooms: rendered walls on a brick plinth,
              a pitched slate roof over the whole (ridge along x, 3 m over the eaves, overhanging
              0.5 m), two brick chimneys, white-framed windows, a green front door under a hood on
              posts, a roller door for the garage. Inside, from art/lib/house_plan.py: every room's
              walls and doorways, plank floors downstairs and carpet up, the stairs as steps with a
              rail, six beds, a dining table, a kitchen, a sofa, a hearth, two bathrooms, a desk, a
              wardrobe and a chest, a bench in the garage.

It is drawn only (no "solid-colonly" part): what is solid is the scene's "Solids", which
tools/make_house.py writes from the same plan. The window panes are the scene's "WindowLights".

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. Zero on the ground at the
middle of the hall, the front door to +Z.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import house_plan as P
from oc_game import Build, bl

COLOURS = {
    "wall": "#e6dcc6", "inner": "#efe8d8", "plinth": "#8e4a36", "trim": "#f3f1ea", "roof": "#4a4f57",
    "ridge": "#3a3e44", "brick": "#8e4a36", "pot": "#b0633f", "door": "#2f5a43", "floor": "#8a6a48",
    "carpet": "#7d6f8c", "ceiling": "#f2ede2", "step": "#a9a398", "garage_floor": "#8b8a86",
    "wood": "#6e4e32", "worktop": "#d8d2c4", "sofa": "#5a6e8a", "white": "#f4f4f0", "blanket": "#a8433c",
    "pillow": "#f4f1e8", "tile": "#c9d3d6", "hearth": "#6b6560",
}

oc.reset()
m = {role: oc.mat(role, colour, rough=0.85) for role, colour in COLOURS.items()}
b = Build("house", solid_name=None)

T_OUT = 0.32          # outer walls drawn a little proud of the solids' 0.3, on the same lines
for i, (axis, at, a, c, bottom, top, gaps, thick) in enumerate(P.WALLS):
    outer = i < 4
    b.wall(axis, at, a, c, top, m["wall"] if outer else m["inner"], gaps=gaps, thick=T_OUT if outer else thick + 0.01, bottom=bottom, solid=False)

# Floors: planks downstairs, carpet upstairs, concrete in the garage; the ceiling under the roof.
b.box(((P.X0 + P.X1) / 2, P.FLOOR0 + 0.006, 0), (P.X1 - P.X0 - 0.3, 0.012, P.Z1 - P.Z0 - 0.3), m["floor"])
b.box(((P.X1 + P.XG) / 2, P.GARAGE_FLOOR + 0.006, 0), (P.XG - P.X1 - 0.3, 0.012, P.Z1 - P.Z0 - 0.3), m["garage_floor"])
for x0, z0, x1, z1, y0, y1 in P.FLOORS[2:6]:
    b.box(((x0 + x1) / 2, y1 + 0.006, (z0 + z1) / 2), (x1 - x0, 0.012, z1 - z0), m["carpet"])
    b.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m["ceiling"])
b.box(((P.X0 + P.XG) / 2, P.EAVES + 0.1, 0), (P.XG - P.X0, 0.2, P.Z1 - P.Z0), m["ceiling"])
# The bathrooms tiled.
for name in ("Bathroom1", "Bathroom2"):
    (x, y, z), (sx, sy, sz) = P.ROOMS[name]
    b.box((x, P.FLOOR1 + 0.014, z), (sx, 0.01, sz), m["tile"])

# The stairs: steps over the scene's slope, and a rail round the stairwell upstairs.
SX0, SX1 = P.STAIRS["x"]
mid, size, ang, run, rise = P.stair_ramp()
for z_a, z_b, top in P.steps():          # (item 336: the nosings on the solid's slope, so a foot never sinks into a step)
    b.box(((SX0 + SX1) / 2, (P.FLOOR0 + top) / 2, (z_a + z_b) / 2), (SX1 - SX0, top - P.FLOOR0, abs(z_b - z_a)), m["wood"])
for x0, z0, x1, z1, y0, y1 in P.RAILS:
    b.box(((x0 + x1) / 2, y1 - 0.03, (z0 + z1) / 2), (max(x1 - x0, 0.08), 0.06, max(z1 - z0, 0.08)), m["wood"])
    for k in range(9):
        t = k / 8
        px, pz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        b.box((px, (y0 + y1) / 2, pz), (0.04, y1 - y0, 0.04), m["trim"])
b.beam((SX1 + 0.02, P.FLOOR0 + 0.95, P.STAIRS["foot_z"]), (SX1 + 0.02, P.FLOOR1 + 0.95, P.STAIRS["top_z"]), 0.06, 0.06, m["wood"])     # the handrail, on the open side

# The plinth: brick round the foot, proud of the render, broken at the two doors.
PL = 0.5
FZ = P.Z1 + T_OUT / 2 + 0.03
cuts = [(P.DOOR[0] - P.DOOR[1] / 2 - 0.1, P.DOOR[0] + P.DOOR[1] / 2 + 0.1),
        (P.GARAGE_DOOR[0] - P.GARAGE_DOOR[1] / 2 - 0.1, P.GARAGE_DOOR[0] + P.GARAGE_DOOR[1] / 2 + 0.1)]
x = P.X0 - 0.06
for c0, c1 in cuts + [(P.XG + 0.06, P.XG + 0.06)]:
    if c0 > x:
        b.box(((x + c0) / 2, PL / 2, FZ), (c0 - x, PL, 0.06), m["plinth"])
    x = c1
b.box(((P.X0 + P.XG) / 2, PL / 2, P.Z0 - T_OUT / 2 - 0.03), (P.XG - P.X0 + 0.12, PL, 0.06), m["plinth"])
for xx in (P.X0 - T_OUT / 2 - 0.03, P.XG + T_OUT / 2 + 0.03):
    b.box((xx, PL / 2, 0), (0.06, PL, P.Z1 - P.Z0 + 0.12), m["plinth"])
# A white band between the storeys, and corner boards.
for z in (P.Z1 + T_OUT / 2 + 0.02, P.Z0 - T_OUT / 2 - 0.02):
    b.box(((P.X0 + P.XG) / 2, P.FLOOR1 - 0.1, z), (P.XG - P.X0 + 0.1, 0.18, 0.05), m["trim"])
for xx in (P.X0 - T_OUT / 2 - 0.02, P.XG + T_OUT / 2 + 0.02):
    b.box((xx, P.FLOOR1 - 0.1, 0), (0.05, 0.18, P.Z1 - P.Z0 + 0.1), m["trim"])
for xx in (P.X0 - 0.1, P.X1, P.XG + 0.1):
    for z in (P.Z0 - 0.1, P.Z1 + 0.1):
        b.box((xx, (PL + P.EAVES) / 2, z), (0.2, P.EAVES - PL, 0.2), m["trim"])


def frame(axis, at, out, mid, width, sill, head):
    """A window's frame, sill and glazing bars, on the outer face."""
    h = head - sill
    my = (sill + head) / 2
    face = at + out * (T_OUT / 2 + 0.03)
    if axis == "x":
        for s in (-1, 1):
            b.box((mid + s * (width / 2 + 0.05), my, face), (0.1, h + 0.2, 0.06), m["trim"])
        b.box((mid, head + 0.05, face), (width + 0.2, 0.1, 0.06), m["trim"])
        b.box((mid, sill - 0.04, at + out * (T_OUT / 2 + 0.08)), (width + 0.3, 0.08, 0.16), m["trim"])
        b.box((mid, my, at + out * 0.03), (0.05, h, 0.03), m["trim"])
        b.box((mid, sill + h * 0.55, at + out * 0.03), (width, 0.05, 0.03), m["trim"])
    else:
        for s in (-1, 1):
            b.box((face, my, mid + s * (width / 2 + 0.05)), (0.06, h + 0.2, 0.1), m["trim"])
        b.box((face, head + 0.05, mid), (0.06, 0.1, width + 0.2), m["trim"])
        b.box((at + out * (T_OUT / 2 + 0.08), sill - 0.04, mid), (0.16, 0.08, width + 0.3), m["trim"])
        b.box((at + out * 0.03, my, mid), (0.03, h, 0.05), m["trim"])
        b.box((at + out * 0.03, sill + h * 0.55, mid), (0.03, 0.05, width), m["trim"])


OUTS = [1, -1, -1, 1]
for (axis, at, a, c, bottom, top, gaps, thick), out in zip(P.WALLS[:4], OUTS):
    for g in gaps:
        if any(abs(g[2] - s) < 1e-6 for s in (P.W0[0], P.W1[0])):
            frame(axis, at, out, *g)

# The front door: a green frame, a fanlight band, a stone step and a hood on two posts.
dx, dw, _, dh = P.DOOR
for s in (-1, 1):
    b.box((dx + s * (dw / 2 + 0.06), dh / 2, FZ), (0.12, dh + 0.12, 0.08), m["door"])
b.box((dx, dh + 0.08, FZ), (dw + 0.36, 0.16, 0.08), m["door"])
b.box((dx, 0.1, P.Z1 + 0.55), (1.9, 0.2, 0.9), m["step"])
HZ0, HZ1, HY = P.Z1 + 0.15, P.Z1 + 1.6, 2.75
for s in (-1, 1):
    b.box((dx + s * 1.05, HY / 2, HZ1 - 0.15), (0.14, HY, 0.14), m["trim"])
b.gable((dx, HY, (HZ0 + HZ1) / 2), (2.5, HZ1 - HZ0), 0.5, m["roof"], ridge="z", ends=m["trim"], solid=False)
# The garage's door frame and a lintel band (the roller itself is the scene's GarageDoor).
gx, gw, _, gh = P.GARAGE_DOOR
for s in (-1, 1):
    b.box((gx + s * (gw / 2 + 0.08), gh / 2, FZ), (0.16, gh + 0.1, 0.08), m["trim"])
b.box((gx, gh + 0.1, FZ), (gw + 0.4, 0.2, 0.08), m["trim"])
b.box((gx, gh + P.DRUM / 2, P.Z1 - 0.32), (gw + 0.2, P.DRUM, 0.32), m["trim"])      # the roller's drum box, inside, above the opening (item 336)

# Furniture.
for name, (at, size) in P.BEDS.items():
    x, y, z = at
    sx, sy, sz = size
    b.box((x, y - 0.1, z), (sx, sy - 0.2, sz), m["wood"])
    b.box((x - 0.15 * (1 if x < 0 else -1), y + 0.12, z), (sx * 0.8, 0.12, sz + 0.04), m["blanket"])
    hx = x - (sx / 2 - 0.25) * (1 if x < 0 else -1)
    b.box((hx, y + 0.22, z), (0.4, 0.14, sz * 0.8), m["pillow"])
    b.box((x - (sx / 2 + 0.03) * (1 if x < 0 else -1), y + 0.25, z), (0.06, sy + 0.5, sz), m["wood"])     # the headboard
for name, (at, size, role, solid) in P.FURNITURE.items():
    b.box(at, size, m["hearth" if role == "brick" else role])
# Chairs round the dining table.
tx, ty, tz = P.FURNITURE["DiningTable"][0]
for cx in (-0.7, 0.0, 0.7):
    for s in (-1, 1):
        b.box((tx + cx, P.FLOOR0 + 0.23, tz + s * 0.8), (0.42, 0.46, 0.42), m["wood"])
        b.box((tx + cx, P.FLOOR0 + 0.7, tz + s * 1.0), (0.42, 0.5, 0.05), m["wood"])

# The roof over the whole: gable walls, two slate slopes with their overhang, a ridge cap.
W, D = P.XG - P.X0, P.Z1 - P.Z0
CX = (P.X0 + P.XG) / 2
b.gable((CX, P.EAVES, 0), (W, D), P.RISE, m["roof"], ridge="x", ends=m["wall"], solid=False)
OVER = 0.5
slope = P.RISE / (D / 2)
eave_y = P.EAVES - OVER * slope
for s in (1, -1):
    b.beam((CX, eave_y + 0.1, s * (D / 2 + OVER)), (CX, P.EAVES + P.RISE + 0.1, 0), W + 2 * OVER, 0.14, m["roof"])
    b.box((CX, eave_y - 0.02, s * (D / 2 + OVER - 0.02)), (W + 2 * OVER, 0.22, 0.06), m["trim"])
b.beam((P.X0 - OVER, P.EAVES + P.RISE + 0.2, 0), (P.XG + OVER, P.EAVES + P.RISE + 0.2, 0), 0.3, 0.14, m["ridge"])
# Two chimneys up through the roof, on the ridge.
for chx in (-4.75, 4.0):
    top = P.EAVES + P.RISE + 1.0
    b.box((chx, top - 0.9, 0), (0.7, 1.8, 1.0), m["brick"])
    b.box((chx, top + 0.06, 0), (0.82, 0.12, 1.12), m["step"])
    for dz in (-0.22, 0.22):
        b.box((chx, top + 0.3, dz), (0.24, 0.36, 0.24), m["pot"])

b.done("The family house on the home plot by the start (item 316): two storeys, 16 x 12 m, a garage for two cars on its east side "
       "under two more bedrooms, a slate roof over the whole, six bedrooms, two bathrooms, a hall with stairs, living room, kitchen "
       "with a dining table, utility room and study. Drawn only (the scene's Solids, from art/lib/house_plan.py, are what is solid); "
       "the panes are the scene's WindowLights. Zero on the ground at the hall's middle, the door to +Z.",
       shots=(("front", 25, 22), ("back", 205, 22)), middle=bl((3.75, 4.0, 0)))
