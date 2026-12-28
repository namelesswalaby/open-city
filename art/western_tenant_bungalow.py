"""Western road tenant farmer's bungalow (8.0 x 7.5 m single-storey board-and-batten
cottage with recessed front corner porch; pc-gemini-studio-003 Western road 2/12).
Low-slung rural silhouette with corrugated galvanized roof, corner timber porch, compact
open living/kitchen interior with woodstove and sink bench, and rear yard door.

Run with:  python art/build.py western_tenant_bungalow

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1020 total (624 seen, 396 solid-colonly); GLB 64352 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [8.44, 8.3, 5.39] m.
  - previews: front and back Workbench renders inspected; recessed porch and both doors clean.
  - Wall footprint: 8.00 x 7.50 m (x: -4.00..+4.00, z: -3.75..+3.75) with recessed
    front-east porch (x: +1.20..+4.00, z: +2.35..+3.75), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front/rear eaves 0.24 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+2.20, 0.00, +2.35), 1.36 x 2.26 m, faces +z (recessed porch)
      REAR_DOOR centre (+2.20, 0.00, -3.75), 1.34 x 2.26 m, faces -z (rear garden door)
  - Routes (0.70 x 1.80 m player):
      Direct 2.40 m+ straight route from recessed porch through DOOR to REAR_DOOR;
      open 3.80 m living/kitchen floor with unbaked dining & lounge seat reserves.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      KITCHEN_SINK_POS = (-2.30, 0.00, -1.50), facing (-1, 0, 0)
      WOODSTOVE_POS    = (-2.20, 0.00, +1.50), facing (-1, 0, 0)
      LIVING_SEAT_POS  = (+0.20, 0.00, +1.20), facing (-1, 0, 0)  # unbaked sofa reserve
      PORCH_CHAIR_POS  = (+3.15, 0.00, +3.05), facing (0, 0, +1)  # unbaked porch seat
  - LIGHTS:
      (-1.40, 2.66, +0.40), (+1.80, 2.66, +0.40), (-1.40, 2.66, -2.00),
      (+2.20, 2.62, +3.10)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#98a095",      # weathered sage-grey board-and-batten timber
    "seam": "#7d857a",        # vertical batten strips
    "footing": "#6a645b",     # concrete pier/plinth base
    "roof": "#778087",        # corrugated tin roof
    "trim": "#d8d4c8",        # off-white window & porch fascia trim
    "timber": "#7d5b3b",      # porch deck, post & kitchen counter top
    "counter": "#58685c",     # painted kitchenette base
    "floor": "#8b7255",       # pine floorboards
    "brick": "#8d4e3e",       # small stove chimney stack
    "iron": "#282b2d",        # woodstove & flue
    "glass": "#25343c",       # sash windows
    "lamp": "#f5ebd0",        # warm interior & porch lights
}

oc.reset()
SHINY = ("glass", "roof", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_tenant_bungalow")

WX, WZ = 8.0, 7.5
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.00..+4.00, z: -3.75..+3.75
T = 0.26
GF = 2.80
EAVES = 2.95
RISE = 1.25
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 4.20 m (ridge along X)
PX, PZ = 1.20, 2.35                                     # recessed front-east porch corner

DOOR = (2.20, 1.36, 2.26)
REAR_DOOR = (2.20, 1.34, 2.26)

KITCHEN_SINK_POS = (-2.30, 0.00, -1.50)
WOODSTOVE_POS = (-2.20, 0.00, 1.50)
LIVING_SEAT_POS = (0.20, 0.00, 1.20)
PORCH_CHAIR_POS = (3.15, 0.00, 3.05)

LIGHTS = (
    (-1.40, 2.66, 0.40),
    (1.80, 2.66, 0.40),
    (-1.40, 2.66, -2.00),
    (2.20, 2.62, 3.10),
)

# --- 1. Plinth, floor & recessed porch timber deck.
b.box((0.0, -0.12, 0.0), (WX + 0.12, 0.24, WZ + 0.12), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box(((PX + E) / 2, 0.002, (PZ + S) / 2), (E - PX, 0.004, S - PZ), m["timber"])

# --- 2. L-Plan Bungalow Walls (recessed corner porch at x:+1.20..+4.00, z:+2.35..+3.75).
b.wall("x", S - T / 2, W, PX, EAVES, m["siding"], gaps=[(-1.40, 1.80, 0.85, 2.15)], thick=T)
b.wall("z", PX - T / 2, PZ, S - T, EAVES, m["siding"], thick=T)
b.wall("x", PZ - T / 2, PX, E, EAVES, m["siding"],
       gaps=[(DOOR[0], DOOR[1], 0.0, DOOR[2])], thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"],
       gaps=[(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-1.60, 1.50, 0.95, 2.15)], thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"],
       gaps=[(1.30, 1.25, 0.90, 2.15), (-1.50, 1.25, 0.95, 2.15)], thick=T)
b.wall("z", E - T / 2, N + T, PZ - T, EAVES, m["siding"], gaps=[(-0.70, 1.30, 0.90, 2.15)], thick=T)
# Corner porch post at (+3.86, 0..2.95, +3.62) & ceiling slab.
b.box((E - 0.14, EAVES / 2, S - 0.14), (0.14, EAVES, 0.14), m["timber"], solid=True)
b.box((0.0, GF + 0.08, 0.0), (WX - 0.10, 0.16, WZ - 0.10), m["trim"], solid=True)

# Vertical batten trim & window glazing.
for bx in (-3.20, -0.20, 0.60):
    b.box((bx, 1.48, S + 0.01), (0.04, 2.85, 0.02), m["seam"])
b.box((-1.40, 1.50, S - 0.13), (1.80, 1.30, 0.03), m["glass"])
b.box((-1.40, 2.20, S + 0.015), (1.96, 0.10, 0.05), m["trim"])
b.box((-1.60, 1.55, N + 0.13), (1.50, 1.20, 0.03), m["glass"])
for wz in (-1.50, 1.30):
    b.box((W + 0.13, 1.54, wz), (0.03, 1.22, 1.25), m["glass"])
b.box((E - 0.13, 1.525, -0.70), (0.03, 1.25, 1.30), m["glass"])
# Open rear door leaf & small rear drip hood.
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["timber"])
b.box((REAR_DOOR[0], 2.40, N - 0.28), (1.76, 0.08, 0.56), m["roof"], solid=True)

# --- 3. Low-Slung Corrugated Gable Roof (ridge="x", side eaves 0.22 m <= 0.25 m) & Brick Flue.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.24
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z
R_THICK = 0.08
b.slab([(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_EAVE, Y_EAVE, Y_RIDGE, Y_RIDGE],
       top_y=[Y_EAVE + R_THICK, Y_EAVE + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK])
b.slab([(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE, Y_EAVE],
       top_y=[Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, Y_EAVE + R_THICK, Y_EAVE + R_THICK])
b.box((-3.20, 4.35, 1.50), (0.56, 1.60, 0.56), m["brick"], solid=True)

# --- 4. Interior: West Woodstove & Compact Kitchenette Run.
b.box((-3.32, 0.42, 1.50), (0.66, 0.84, 0.72), m["iron"])          # cast-iron woodstove
b.box((-3.32, 1.80, 1.50), (0.18, 2.00, 0.18), m["iron"])          # stove pipe
b.box((-3.40, 0.43, -1.50), (0.60, 0.86, 2.40), m["counter"])      # kitchenette sink run
b.box((-3.40, 0.88, -1.50), (0.64, 0.04, 2.44), m["timber"])
b.hit((-3.38, 0.46, 0.00), (0.72, 0.92, 4.70))

# --- 5. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.18, 0.07, 0.18), m["lamp"])

b.done(
    "Western road tenant bungalow: 8.0 x 7.5 m single-storey sage board-and-batten cottage "
    "with recessed front-east corner porch, corrugated tin gable roof, brick chimney, "
    "1.36 x 2.26 m porch door, 1.34 x 2.26 m rear yard door, woodstove, and compact "
    "kitchenette run. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
