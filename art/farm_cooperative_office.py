"""Valley farm cooperative exchange & office (10.0 x 8.0 m warm-brick & dressed-limestone
stepped-parapet rural exchange building; pc-gemini-studio-003 Quarry & Farm 5/6). Farmers
check commodity rates on the wall-mounted price board, settle accounts at the oak member
teller counter, and consult in the rear-west cooperative meeting alcove.

Run with:  python art/build.py farm_cooperative_office

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1284 total (828 seen, 456 solid-colonly); GLB 78496 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [10.16, 9.405, 5.13] m.
  - previews: front and back Workbench renders inspected; stepped parapet, portico and doors clean.
  - Wall footprint: 10.00 x 8.00 m (x: -5.00..+5.00, z: -4.00..+4.00), level floor y=0.00 m.
  - Overhangs: side coping projections <= 0.14 m (<= 0.25 m); front stone-pilastered entry
    porch projects 0.85 m (<= 1.00 m); rear staff hood 0.55 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (0.00, 0.00, +4.00), 1.54 x 2.34 m, faces +z (main exchange portico)
      REAR_DOOR centre (+2.80, 0.00, -4.00), 1.36 x 2.26 m, faces -z (rear yard staff)
  - Routes (0.70 x 1.80 m player):
      2.40 m+ clear exchange hall from DOOR past central member teller counter and east
      commodity price board straight to REAR_DOOR and west meeting table alcove.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      TELLER_MEMBER_POS = (+1.60, 0.00, +1.50), facing (0, 0, -1)
      TELLER_CLERK_POS  = (+1.60, 0.00, -0.55), facing (0, 0, +1)
      PRICE_BOARD_POS   = (+3.65, 0.00, +2.00), facing (+1, 0, 0)
      MEETING_TABLE_POS = (-2.90, 0.00, -0.40), facing (0, 0, -1)  # unbaked boardroom chairs
      WAIT_BENCH_POS    = (-3.20, 0.00, +2.70), facing (0, 0, -1)  # unbaked waiting bench
  - LIGHTS:
      (-2.60, 3.10, +1.40), (+2.20, 3.10, +1.40), (-2.60, 3.10, -1.80),
      (+2.20, 3.10, -1.80), (0.00, 2.58, +4.42)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#92513f",       # warm valley civic brick facade
    "footing": "#69645c",     # dressed stone plinth
    "concrete": "#c7c0b2",    # limestone cornice, stepped parapet & quoins
    "roof": "#3f454c",        # recessed flat slate-membrane roof
    "trim": "#335243",        # cooperative deep-green doors & mullions
    "timber": "#825c38",      # solid oak teller counter & conference table
    "counter": "#45594e",     # paneled cooperative counter base
    "floor": "#948c7e",       # honed limestone exchange floor
    "dark": "#1d2221",        # large commodity price chalkboard
    "tin_yellow": "#cca148",  # brass teller rail & ledger binders
    "glass": "#24353e",       # tall civic sash windows
    "lamp": "#f6ecd2",        # warm civic office pendants
}

oc.reset()
SHINY = ("glass", "roof", "tin_yellow", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("farm_cooperative_office")

WX, WZ = 10.0, 8.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.00..+5.00, z: -4.00..+4.00
T = 0.32
GF = 3.35
PARAPET = 4.10

DOOR = (0.00, 1.54, 2.34)
REAR_DOOR = (2.80, 1.36, 2.26)

TELLER_MEMBER_POS = (1.60, 0.00, 1.50)
TELLER_CLERK_POS = (1.60, 0.00, -0.55)
PRICE_BOARD_POS = (3.65, 0.00, 2.00)
MEETING_TABLE_POS = (-2.90, 0.00, -0.40)
WAIT_BENCH_POS = (-3.20, 0.00, 2.70)

LIGHTS = (
    (-2.60, 3.10, 1.40),
    (2.20, 3.10, 1.40),
    (-2.60, 3.10, -1.80),
    (2.20, 3.10, -1.80),
    (0.00, 2.58, 4.42),
)

# --- 1. Dressed stone plinth & exchange hall floor.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Civic Brick Walls (0..4.10 m) with Stepped Limestone Front Parapet Pediment!
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-3.00, 1.90, 0.85, 2.50),
    (3.00, 1.90, 0.85, 2.50),
]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-2.20, 2.20, 1.00, 2.40)]
side_gaps = [(1.60, 1.60, 0.90, 2.45), (-1.60, 1.60, 0.90, 2.45)]

b.wall("x", S - T / 2, W, E, PARAPET, m["brick"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, PARAPET - 0.35, m["brick"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, PARAPET - 0.35, m["brick"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, PARAPET - 0.35, m["brick"], gaps=side_gaps, thick=T)

# Iconic raised central stepped civic parapet crown on +Z facade (x: -2.60..+2.60, y: 4.10..4.75 m)!
b.box((0.0, PARAPET + 0.32, S - T / 2), (5.20, 0.64, T), m["brick"], solid=True)
b.box((0.0, PARAPET + 0.68, S - T / 2), (5.40, 0.14, T + 0.14), m["concrete"])
b.box((-3.80, PARAPET + 0.06, S - T / 2), (2.56, 0.12, T + 0.12), m["concrete"])
b.box((3.80, PARAPET + 0.06, S - T / 2), (2.56, 0.12, T + 0.12), m["concrete"])
b.box((0.0, 3.45, S + 0.05), (WX + 0.16, 0.18, 0.14), m["concrete"])  # classical cornice belt
# Recessed flat roof slab.
b.box((0.0, GF + 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True,
      faces={"bottom": m["concrete"]})

# Front stone-pilastered entrance portico (projects 0.85 m <= 1.00 m), windows & rear door.
for px in (-1.18, 1.18):
    b.box((px, 1.32, S + 0.72), (0.24, 2.64, 0.24), m["concrete"], solid=True)
b.box((0.0, 2.74, S + 0.425), (2.84, 0.24, 0.85), m["concrete"], solid=True)
for gx in (-3.00, 3.00):
    b.box((gx, 1.675, S - 0.16), (1.90, 1.65, 0.03), m["glass"])
    b.box((gx, 1.675, S - 0.16), (0.05, 1.65, 0.06), m["trim"])
    b.box((gx, 2.58, S + 0.02), (2.12, 0.16, 0.06), m["concrete"])
    b.box((gx, 0.81, S + 0.02), (2.04, 0.08, 0.14), m["concrete"])
b.box((-2.20, 1.70, N + 0.16), (2.20, 1.40, 0.03), m["glass"])
for sz in (-1.60, 1.60):
    b.box((W + 0.16, 1.675, sz), (0.03, 1.55, 1.60), m["glass"])
    b.box((E - 0.16, 1.675, sz), (0.03, 1.55, 1.60), m["glass"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.42, 1.12, N - 0.045), (0.78, 2.22, 0.045), m["trim"])
b.box((REAR_DOOR[0], 2.46, N - 0.28), (1.84, 0.10, 0.55), m["concrete"], solid=True)

# --- 3. Interior: Member Teller Counter, East Commodity Price Board & West Meeting Table.
# A) Oak member teller counter (x: +0.20..+3.20, z: +0.15..+0.80) with brass rail.
b.box((1.70, 0.48, 0.48), (2.96, 0.96, 0.60), m["counter"])
b.box((1.70, 0.98, 0.48), (3.04, 0.05, 0.66), m["timber"])
b.box((1.70, 1.24, 0.72), (2.80, 0.05, 0.05), m["tin_yellow"])     # brass teller rail
b.hit((1.70, 0.52, 0.48), (3.04, 1.04, 0.66))
# B) Wall-mounted commodity grain & dairy rate chalkboard on east wall.
b.box((E - T - 0.04, 1.65, 2.00), (0.04, 1.25, 2.20), m["dark"])
b.box((E - T - 0.07, 1.00, 2.00), (0.10, 0.05, 2.24), m["timber"])
# C) West cooperative boardroom oak table (x: -3.70..-2.10, z: -2.40..-1.10; chairs unbaked!).
b.box((-2.90, 0.39, -1.75), (1.56, 0.78, 1.26), m["timber"])
b.hit((-2.90, 0.40, -1.75), (1.60, 0.80, 1.30))

# --- 4. Practical civic office pendants matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["trim"])
    b.box((lx, ly, lz), (0.24, 0.08, 0.24), m["lamp"])
px_l, py_l, pz_l = LIGHTS[4]
b.box((px_l, py_l, pz_l), (0.20, 0.12, 0.20), m["lamp"])

b.done(
    "Farm cooperative office: 10.0 x 8.0 m warm-brick and dressed-limestone rural civic "
    "exchange with stepped central front parapet pediment, 0.85 m stone-pilastered portico, "
    "1.54 x 2.34 m main entrance, 1.36 x 2.26 m rear yard door, oak member teller counter "
    "with brass rail, east commodity price chalkboard, and west cooperative meeting table. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
