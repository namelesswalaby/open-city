"""Western road working family farmhouse (11.0 x 9.0 m painted clapboard & brick-chimney
two-storey residence; pc-gemini-studio-003 Western road 1/12). Features a covered front
timber veranda (0.95 m), closed upper bedroom storey under a steep pitched gable roof,
brick chimney, walkable ground-floor parlour and farm kitchen with cast-iron stove, and
a rear mudroom exit.

Run with:  python art/build.py western_farmhouse

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1584 total (1032 seen, 552 solid-colonly); GLB 95472 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [11.44, 10.56, 8.63] m.
  - previews: front and back Workbench renders inspected; veranda, shutters and doors clean.
  - Wall footprint: 11.00 x 9.00 m (x: -5.50..+5.50, z: -4.50..+4.50), level floor y=0.00 m;
    closed upper storey y=3.05..5.45 m under pitched roof (ridge along X, Y_RIDGE=7.30 m).
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front veranda deck & roof 0.95 m (<= 1.00 m);
    rear mudroom hood 0.60 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (0.00, 0.00, +4.50), 1.44 x 2.30 m, faces +z (front veranda)
      REAR_DOOR centre (+2.40, 0.00, -4.50), 1.38 x 2.28 m, faces -z (rear mudroom)
  - Routes (0.70 x 1.80 m player):
      Open 2.40 m+ central passage from DOOR to REAR_DOOR with clear circulation into west
      parlour and east farm kitchen.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      STOVE_COOK_POS    = (+3.50, 0.00, -0.60), facing (+1, 0, 0)
      KITCHEN_TABLE_POS = (+1.60, 0.00, -1.50), facing (0, 0, +1)  # unbaked table reserve
      PARLOUR_SEAT_POS  = (-3.10, 0.00, +1.20), facing (-1, 0, 0)  # unbaked sofa reserve
      MUDROOM_BENCH_POS = (+4.10, 0.00, -3.40), facing (-1, 0, 0)
      PORCH_CHAIR_POS   = (-3.20, 0.00, +4.95), facing (0, 0, +1)  # unbaked porch seat
  - LIGHTS:
      (-2.80, 2.86, +1.40), (+2.80, 2.86, +1.40), (-2.80, 2.86, -1.80),
      (+2.60, 2.86, -2.00), (0.00, 2.52, +4.95)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#dfd9cb",      # weathered cream painted clapboard
    "footing": "#6d665c",     # fieldstone foundation plinth
    "brick": "#8d4b3d",       # warm valley red brick chimney & hearth
    "roof": "#474d52",        # weathered slate-grey pitched roof
    "trim": "#3d5547",        # forest-green farmhouse shutters & doors
    "timber": "#835f3c",      # oiled porch deck, posts & farm table counter
    "floor": "#8d7254",       # worn timber floorboards
    "counter": "#526358",     # painted farmhouse kitchen dresser
    "concrete": "#bdb6a8",    # stone sills & front steps threshold
    "iron": "#282b2e",        # cast-iron farm range stove & hardware
    "glass": "#25353d",       # multi-pane sash glazing
    "lamp": "#f6ebd0",        # warm farmhouse pendants & porch lamp
}

oc.reset()
SHINY = ("glass", "roof", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_farmhouse")

WX, WZ = 11.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.50..+5.50, z: -4.50..+4.50
T = 0.28
GF = 3.05
EAVES = 5.45
RISE = 1.85
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 7.30 m (ridge along X)

DOOR = (0.00, 1.44, 2.30)
REAR_DOOR = (2.40, 1.38, 2.28)

STOVE_COOK_POS = (3.50, 0.00, -0.60)
KITCHEN_TABLE_POS = (1.60, 0.00, -1.50)
PARLOUR_SEAT_POS = (-3.10, 0.00, 1.20)
MUDROOM_BENCH_POS = (4.10, 0.00, -3.40)
PORCH_CHAIR_POS = (-3.20, 0.00, 4.95)

LIGHTS = (
    (-2.80, 2.86, 1.40),
    (2.80, 2.86, 1.40),
    (-2.80, 2.86, -1.80),
    (2.60, 2.86, -2.00),
    (0.00, 2.52, 4.95),
)

# --- 1. Fieldstone plinth, timber floor & 0.95 m full-width front veranda deck.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, -0.14, S + 0.475), (WX, 0.28, 0.95), m["footing"], solid=True,
      faces={"top": m["timber"]})

# --- 2. Ground Storey (0..3.05 m) + Closed Upper Bedroom Storey (3.05..5.45 m).
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-3.20, 1.60, 0.85, 2.25),
    (3.20, 1.60, 0.85, 2.25),
]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-2.60, 1.80, 0.95, 2.25)]
side_gaps = [(1.20, 1.40, 0.90, 2.25), (-1.80, 1.40, 0.90, 2.25)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
# Closed upper bedroom floor (no fake walkable stairs).
b.box((0.0, (GF + EAVES) / 2, 0.0), (WX, EAVES - GF, WZ), m["siding"], solid=True)

# Ground & upper windows with green shutters on front elevation.
for gx in (-3.20, 3.20):
    b.box((gx, 1.55, S - 0.14), (1.60, 1.40, 0.03), m["glass"])
    b.box((gx - 0.98, 1.55, S + 0.02), (0.34, 1.42, 0.03), m["trim"])
    b.box((gx + 0.98, 1.55, S + 0.02), (0.34, 1.42, 0.03), m["trim"])
for ux in (-3.20, 0.00, 3.20):
    b.box((ux, 4.25, S + 0.02), (1.30, 1.35, 0.04), m["glass"])
    b.box((ux - 0.82, 4.25, S + 0.02), (0.30, 1.38, 0.03), m["trim"])
    b.box((ux + 0.82, 4.25, S + 0.02), (0.30, 1.38, 0.03), m["trim"])
    b.box((ux, 4.25, N - 0.02), (1.20, 1.25, 0.04), m["glass"])
b.box((-2.60, 1.60, N + 0.14), (1.80, 1.30, 0.03), m["glass"])
for sz in (-1.80, 1.20):
    b.box((W + 0.14, 1.575, sz), (0.03, 1.35, 1.40), m["glass"])
    b.box((E - 0.14, 1.575, sz), (0.03, 1.35, 1.40), m["glass"])

# Full-width covered front veranda roof (projects 0.95 m <= 1.00 m), posts & open center entry.
for px in (-5.35, -1.10, 1.10, 5.35):
    b.box((px, 1.30, S + 0.84), (0.14, 2.60, 0.14), m["timber"], solid=True)
# Low veranda railing left & right of center 2.06 m opening.
for rx in (-3.22, 3.22):
    b.box((rx, 0.84, S + 0.84), (4.10, 0.06, 0.08), m["timber"], solid=True)
    b.box((rx, 0.44, S + 0.84), (4.10, 0.05, 0.06), m["timber"])
b.slab([(-5.58, S + 0.96), (5.58, S + 0.96), (5.58, S), (-5.58, S)],
       2.58, 3.04, m["roof"], solid=True,
       bottom_y=[2.58, 2.58, 2.94, 2.94], top_y=[2.66, 2.66, 3.04, 3.04])
# Rear mudroom hood & open door leaf.
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.44, 1.12, N - 0.045), (0.80, 2.22, 0.045), m["trim"])
b.box((REAR_DOOR[0], 2.46, N - 0.30), (1.90, 0.10, 0.60), m["roof"], solid=True)

# --- 3. Steep Pitched Farmhouse Gable Roof (ridge="x") & Brick Chimney.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.24
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z
R_THICK = 0.09
b.slab([(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_EAVE, Y_EAVE, Y_RIDGE, Y_RIDGE],
       top_y=[Y_EAVE + R_THICK, Y_EAVE + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK])
b.slab([(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE, Y_EAVE],
       top_y=[Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, Y_EAVE + R_THICK, Y_EAVE + R_THICK])
b.box((0.0, Y_RIDGE + R_THICK + 0.02, 0.0), (2 * ROOF_X, 0.05, 0.18), m["concrete"])
# Red brick chimney rising cleanly through roof.
b.box((-2.60, 7.15, -0.40), (0.86, 2.40, 0.86), m["brick"], solid=True)

# --- 4. Interior: West Parlour Brick Hearth, East Cast-Iron Range Stove & Mudroom Bench.
b.box((-4.86, 1.52, -0.40), (0.68, 3.04, 1.50), m["brick"], solid=True)
b.box((4.78, 0.44, -0.60), (0.82, 0.88, 1.30), m["iron"])          # cast-iron farm range stove
b.box((4.96, 1.90, -0.60), (0.20, 2.10, 0.20), m["iron"])          # stove flue pipe
b.box((4.86, 0.44, 1.40), (0.64, 0.88, 2.10), m["counter"])        # painted kitchen dresser
b.box((4.86, 0.90, 1.40), (0.68, 0.05, 2.14), m["timber"])
b.hit((4.84, 0.50, 0.45), (0.84, 1.00, 3.60))
b.box((4.88, 0.24, -3.40), (0.52, 0.48, 1.36), m["timber"])        # mudroom boot bench
b.hit((4.88, 0.24, -3.40), (0.54, 0.48, 1.40))

# --- 5. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.box((lx, ly, lz), (0.20, 0.08, 0.20), m["lamp"])
px_l, py_l, pz_l = LIGHTS[4]
b.box((px_l, py_l, pz_l), (0.18, 0.12, 0.18), m["lamp"])

b.done(
    "Western road farmhouse: 11.0 x 9.0 m two-storey cream clapboard farmhouse with green "
    "shutters, brick chimney, 0.95 m full-width covered front timber veranda, 1.44 x 2.30 m "
    "front door, 1.38 x 2.28 m rear mudroom exit, brick parlour hearth, cast-iron farm range "
    "stove, and painted kitchen dresser. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
