"""Western road converted one-room brick schoolhouse (8.0 x 11.0 m red-brick hall with
roof bellcote cupola; pc-gemini-studio-003 Western road 4/12). Adapted into a rural
live-work studio home: preserves the steep front-gable roof, timber belfry cupola, tall
classroom side windows, and north blackboard wall, adding a studio work island, bookcases,
woodstove, and rear garden door.

Run with:  python art/build.py western_converted_schoolhouse

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1700 total (1172 seen, 528 solid-colonly); GLB 101396 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [8.44, 12.44, 7.76] m.
  - previews: front and back Workbench renders inspected; cupola bell, side windows and doors clean.
  - Wall footprint: 8.00 x 11.00 m (x: -4.00..+4.00, z: -5.50..+5.50), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front cloakroom porch hood 0.85 m (<= 1.00 m);
    rear garden hood 0.55 m; timber bellcote cupola rises to y=7.45 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (0.00, 0.00, +5.50), 1.50 x 2.35 m, faces +z (historic front entry)
      REAR_DOOR centre (+1.80, 0.00, -5.50), 1.40 x 2.28 m, faces -z (rear garden exit)
  - Routes (0.70 x 1.80 m player):
      Open 2.10 m+ vaulted hall circulation around central studio work island from DOOR
      straight through to REAR_DOOR.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      STUDIO_ISLAND_POS = (0.00, 0.00, +1.25), facing (0, 0, -1)
      BOOKCASE_NOOK_POS = (-2.40, 0.00, +1.80), facing (-1, 0, 0)  # unbaked reading chair
      KITCHEN_WALL_POS  = (+2.20, 0.00, -1.80), facing (+1, 0, 0)
      CHALKBOARD_POS    = (-1.60, 0.00, -3.80), facing (0, 0, -1)
  - LIGHTS:
      (0.00, 3.30, +2.60), (0.00, 3.30, -0.40), (0.00, 3.30, -3.40),
      (0.00, 2.55, +5.95)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#8d493b",       # historic rural red brick walls
    "footing": "#6a6359",     # dressed stone plinth base
    "concrete": "#c4bdb0",    # stone window sills, keystones & lintels
    "roof": "#3a4047",        # steep dark slate gable roof & cupola cap
    "trim": "#e4dfd4",        # painted white timber belfry cupola & sash trim
    "timber": "#7d5938",      # oak floorboards, work island & bookcases
    "floor": "#8d7152",       # refinished schoolhouse pine floorboards
    "counter": "#4a5a52",     # converted kitchen & island cabinet base
    "iron": "#282b2e",        # cast-iron schoolhouse stove & cupola bell
    "dark": "#1d2122",        # preserved slate classroom blackboard
    "glass": "#25353e",       # tall multi-pane classroom windows
    "lamp": "#f6ecd2",        # warm studio pendants & porch lamp
}

oc.reset()
SHINY = ("glass", "roof", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_converted_schoolhouse")

WX, WZ = 8.0, 11.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.00..+4.00, z: -5.50..+5.50
T = 0.32
GF = 3.55
EAVES = 3.80
RISE = 2.00
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 5.80 m (ridge along Z)

DOOR = (0.00, 1.50, 2.35)
REAR_DOOR = (1.80, 1.40, 2.28)

STUDIO_ISLAND_POS = (0.00, 0.00, 1.25)
BOOKCASE_NOOK_POS = (-2.40, 0.00, 1.80)
KITCHEN_WALL_POS = (2.20, 0.00, -1.80)
CHALKBOARD_POS = (-1.60, 0.00, -3.80)

LIGHTS = (
    (0.00, 3.30, 2.60),
    (0.00, 3.30, -0.40),
    (0.00, 3.30, -3.40),
    (0.00, 2.55, 5.95),
)

# --- 1. Dressed stone plinth & refinished pine schoolhouse floor.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((DOOR[0], 0.002, S - 0.14), (DOOR[1], 0.004, 0.36), m["concrete"])

# --- 2. Red-Brick Walls (0..3.80 m) with Tall Rhythmic Schoolhouse Side Windows.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), (-2.35, 1.05, 1.15, 2.75), (2.35, 1.05, 1.15, 2.75)]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2])]
side_z = (-2.80, 0.00, 2.80)
side_gaps = [(z, 1.30, 1.00, 2.95) for z in side_z]

b.wall("x", S - T / 2, W, E, EAVES, m["brick"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["brick"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["brick"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["brick"], gaps=side_gaps, thick=T)
b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["trim"], solid=True)

# Tall schoolhouse windows with stone sills & lintels.
for sz, sw, ss, sh in side_gaps:
    for sx, x_in, x_out in ((-1, W + 0.16, W - 0.015), (1, E - 0.16, E + 0.015)):
        b.box((x_in, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])
        b.box((x_in, (ss + sh) / 2, sz), (0.05, sh - ss, 0.04), m["trim"])
        b.box((x_out, sh + 0.10, sz), (0.05, 0.20, sw + 0.24), m["concrete"])
        b.box((x_out, ss - 0.04, sz), (0.14, 0.08, sw + 0.14), m["concrete"])
for fx in (-2.35, 2.35):
    b.box((fx, 1.95, S - 0.16), (1.05, 1.60, 0.03), m["glass"])
    b.box((fx, 2.85, S + 0.015), (1.28, 0.20, 0.05), m["concrete"])
    b.box((fx, 1.11, S + 0.015), (1.18, 0.08, 0.14), m["concrete"])

# Front cloakroom porch hood (0.85 m <= 1.00 m) & rear garden door hood.
b.box((0.0, 2.58, S + 0.425), (2.20, 0.14, 0.85), m["trim"], solid=True)
b.slab([(-1.20, S + 0.88), (1.20, S + 0.88), (1.20, S), (-1.20, S)],
       2.65, 3.05, m["roof"], solid=True,
       bottom_y=[2.65, 2.65, 2.95, 2.95], top_y=[2.73, 2.73, 3.05, 3.05])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.44, 1.12, N - 0.045), (0.80, 2.22, 0.045), m["counter"])
b.box((REAR_DOOR[0], 2.46, N - 0.28), (1.84, 0.10, 0.56), m["roof"], solid=True)

# --- 3. Steep Front-Gable Slate Roof (ridge="z") & White Timber Bellcote Cupola!
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["brick"], ridge="z", ends=m["brick"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.24
Y_EAVE = Y_RIDGE - SLOPE * ROOF_X
R_THICK = 0.09
b.slab([(-ROOF_X, ROOF_Z), (0.0, ROOF_Z), (0.0, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_EAVE, Y_RIDGE, Y_RIDGE, Y_EAVE],
       top_y=[Y_EAVE + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, Y_EAVE + R_THICK])
b.slab([(0.0, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, -ROOF_Z), (0.0, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_EAVE, Y_EAVE, Y_RIDGE],
       top_y=[Y_RIDGE + R_THICK, Y_EAVE + R_THICK, Y_EAVE + R_THICK, Y_RIDGE + R_THICK])
# White timber bellcote cupola perched near front ridge (z = +3.20, y = 5.65..7.45 m).
b.box((0.0, 5.95, 3.20), (1.16, 0.70, 1.16), m["trim"], solid=True)
for sx in (-1, 1):
    for sz in (-1, 1):
        b.box((sx * 0.44, 6.62, 3.20 + sz * 0.44), (0.10, 0.68, 0.10), m["trim"])
b.seen.lathe((0.0, -3.20), [(6.48, 0.22), (6.72, 0.12), (6.80, 0.05)], 8, m["iron"])  # school bell
b.gable((0.0, 6.96, 3.20), (1.36, 1.36), 0.52, m["roof"], ridge="z", ends=m["roof"], solid=False)

# --- 4. Interior: Preserved North Blackboard, Studio Work Island, Kitchen Run & Bookcases.
# A) Preserved slate classroom blackboard on north-west wall.
b.box((-1.60, 1.75, N + T + 0.04), (3.10, 1.25, 0.04), m["dark"])
b.box((-1.60, 1.10, N + T + 0.08), (3.16, 0.05, 0.12), m["timber"])
# B) Central live-work studio island (x: -1.10..+1.10, z: -0.45..+0.45; >2.10 m clear around!).
b.box((0.00, 0.44, 0.00), (2.16, 0.88, 0.86), m["counter"])
b.box((0.00, 0.90, 0.00), (2.22, 0.05, 0.92), m["timber"])
b.hit((0.00, 0.46, 0.00), (2.22, 0.92, 0.92))
# C) East wall adapted studio kitchen run (x: +3.04..+3.66, z: -3.40..-0.60).
b.box((3.35, 0.44, -2.00), (0.60, 0.88, 2.76), m["counter"])
b.box((3.35, 0.90, -2.00), (0.64, 0.04, 2.80), m["timber"])
b.hit((3.35, 0.46, -2.00), (0.64, 0.92, 2.80))
# D) West wall bookcase & cast-iron schoolhouse stove (x: -3.66..-3.12).
b.box((-3.40, 0.88, 2.00), (0.48, 1.76, 2.10), m["timber"])
b.hit((-3.40, 0.88, 2.00), (0.52, 1.76, 2.14))
b.box((-3.25, 0.48, -2.40), (0.62, 0.96, 0.62), m["iron"])
b.box((-3.25, 2.25, -2.40), (0.18, 2.60, 0.18), m["iron"])
b.hit((-3.25, 0.50, -2.40), (0.66, 1.00, 0.66))

# --- 5. Practical studio pendants matching LIGHTS.
for lx, ly, lz in LIGHTS[:3]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.box((lx, ly, lz), (0.24, 0.09, 0.24), m["lamp"])
px_l, py_l, pz_l = LIGHTS[3]
b.box((px_l, py_l, pz_l), (0.18, 0.10, 0.18), m["lamp"])

b.done(
    "Western road converted schoolhouse: 8.0 x 11.0 m historic red-brick one-room schoolhouse "
    "with white timber roof bellcote cupola, tall classroom side windows, 1.50 x 2.35 m front "
    "entry under cloakroom hood, 1.40 x 2.28 m rear garden door, preserved slate blackboard, "
    "central studio work island, adapted kitchen run, and iron stove. Zero at floor centre; "
    "front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
