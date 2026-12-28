"""Western road orchard fruit packhouse (11.0 x 9.0 m weathered timber & orchard-green
sorting shed with clerestory roof light; pc-gemini-studio-003 Western road 8/12). Pickers
deliver harvest bins at the wide rear bay; fruit is sorted along a central timber grading
table under natural clerestory daylight and stacked in crates by the covered front
dispatch canopy.

Run with:  python art/build.py western_orchard_packhouse

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1272 total (828 seen, 444 solid-colonly); GLB 79524 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [11.44, 11.04, 5.008] m.
  - previews: front and back Workbench renders inspected; clerestory, dispatch canopy and bays clean.
  - Wall footprint: 11.00 x 9.00 m (x: -5.50..+5.50, z: -4.50..+4.50), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front working dispatch canopy projects
    1.80 m (z: +4.50..+6.30, clear head height 3.20 m); rear eaves 0.24 m.
  - Doors & bays (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DISPATCH_BAY centre (-2.20, 0.00, +4.50), 2.80 x 2.90 m, faces +z (packed crate bay)
      STAFF_DOOR   centre (+3.40, 0.00, +4.50), 1.40 x 2.28 m, faces +z (office/staff door)
      HARVEST_BAY  centre (-2.20, 0.00, -4.50), 2.80 x 2.90 m, faces -z (orchard bin drop)
  - Routes (0.70 x 1.80 m player):
      2.20 m+ clear perimeter circulation around the central sorting table connecting
      HARVEST_BAY, DISPATCH_BAY, cold-store alcove, and STAFF_DOOR.
  - Reserved interaction positions (all >= 0.90 m apart):
      SORTING_WEST_POS   = (-1.30, 0.00, +0.20), facing (+1, 0, 0)
      SORTING_EAST_POS   = (+1.30, 0.00, +0.20), facing (-1, 0, 0)
      CRATE_STACK_POS    = (-3.40, 0.00, +2.40), facing (-1, 0, 0)
      PACK_CLIPBOARD_POS = (+3.40, 0.00, +2.40), facing (0, 0, -1)
  - LIGHTS:
      (-2.20, 3.45, +1.80), (+2.20, 3.45, +1.80), (-2.20, 3.45, -1.80),
      (+2.20, 3.45, -1.80), (-2.20, 3.08, +5.40), (+3.40, 3.08, +5.40)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#9d7a52",      # weathered vertical orchard-timber siding
    "footing": "#69645c",     # concrete slab base
    "concrete": "#b8b3a8",    # dispatch apron & sills
    "roof": "#687279",        # corrugated galvanized sawtooth/clerestory roof
    "trim": "#3d5e43",        # orchard-green doors, fascia & crate accents
    "timber": "#b58e5c",      # pale pine fruit crates & sorting table
    "counter": "#4e5e4f",     # sorting conveyor bed & tally desk
    "floor": "#7d7a74",       # level brushed concrete packing floor
    "iron": "#2c2f32",        # canopy steel posts & sliding track
    "galv": "#929ca2",        # cold-store insulated door & flashing
    "glass": "#263840",       # clerestory daylight strip & side windows
    "tin_yellow": "#d2a246",  # golden orchard pears/apples in crates
    "brick": "#9e3c2e",       # red apples in sorted crates
    "lamp": "#f6edd4",        # bright sorting-bay lights
}

oc.reset()
SHINY = ("glass", "roof", "iron", "galv", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_orchard_packhouse")

WX, WZ = 11.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.50..+5.50, z: -4.50..+4.50
T = 0.28
EAVES_S = 3.60
EAVES_N = 4.65                                          # clerestory high side at north (-Z)
SLOPE = (EAVES_N - EAVES_S) / WZ

DISPATCH_BAY = (-2.20, 2.80, 2.90)
STAFF_DOOR = (3.40, 1.40, 2.28)
HARVEST_BAY = (-2.20, 2.80, 2.90)

SORTING_WEST_POS = (-1.30, 0.00, 0.20)
SORTING_EAST_POS = (1.30, 0.00, 0.20)
CRATE_STACK_POS = (-3.40, 0.00, 2.40)
PACK_CLIPBOARD_POS = (3.40, 0.00, 2.40)

LIGHTS = (
    (-2.20, 3.45, 1.80),
    (2.20, 3.45, 1.80),
    (-2.20, 3.45, -1.80),
    (2.20, 3.45, -1.80),
    (-2.20, 3.08, 5.40),
    (3.40, 3.08, 5.40),
)

# --- 1. Concrete floor slab & 1.80 m covered front dispatch apron.
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, -0.12, S + 0.90), (WX, 0.24, 1.80), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# --- 2. Timber Packhouse Walls with High North Clerestory Strip (for soft sorting daylight!).
front_gaps = [
    (DISPATCH_BAY[0], DISPATCH_BAY[1], 0.0, DISPATCH_BAY[2]),
    (STAFF_DOOR[0], STAFF_DOOR[1], 0.0, STAFF_DOOR[2]),
    (1.10, 1.60, 1.15, 2.25),
]
back_gaps = [
    (HARVEST_BAY[0], HARVEST_BAY[1], 0.0, HARVEST_BAY[2]),
    (0.00, 9.60, 3.55, 4.40),                           # continuous north clerestory glass strip!
]
side_gaps = [(0.40, 2.20, 1.40, 2.45)]

b.wall("x", S - T / 2, W, E, EAVES_S, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES_N, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES_S, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES_S, m["siding"], gaps=side_gaps, thick=T)
for sx in (-1, 1):
    xm = W + T / 2 if sx == -1 else E - T / 2
    b.slab([(xm - T / 2, S - T), (xm + T / 2, S - T), (xm + T / 2, N + T), (xm - T / 2, N + T)],
           EAVES_S, EAVES_N, m["siding"], solid=True,
           bottom_y=[EAVES_S, EAVES_S, EAVES_S, EAVES_S],
           top_y=[EAVES_S + 0.02, EAVES_S + 0.02, EAVES_N, EAVES_N])

# Clerestory & side glazing + open orchard-green staff door leaf.
b.box((0.0, 3.975, N + 0.14), (9.60, 0.85, 0.03), m["glass"])
for mx in (-3.20, 0.00, 3.20):
    b.box((mx, 3.975, N + 0.14), (0.06, 0.85, 0.06), m["trim"])
b.box((1.10, 1.70, S - 0.14), (1.60, 1.10, 0.03), m["glass"])
b.box((W + 0.14, 1.925, 0.40), (0.03, 1.05, 2.20), m["glass"])
b.box((E - 0.14, 1.925, 0.40), (0.03, 1.05, 2.20), m["glass"])
b.box((STAFF_DOOR[0] + STAFF_DOOR[1] / 2 + 0.44, 1.12, S + 0.045), (0.80, 2.22, 0.045), m["trim"])

# --- 3. Monopitch Clerestory Roof + 1.80 m Covered Front Dispatch Canopy.
RX = WX / 2 + 0.22
RZ_N, RZ_S = N - 0.24, S + 0.24
YN = EAVES_N + SLOPE * 0.24
YS = EAVES_S - SLOPE * 0.24
R_THICK = 0.09
b.slab([(-RX, RZ_S), (RX, RZ_S), (RX, RZ_N), (-RX, RZ_N)],
       YS, YN + R_THICK, m["roof"], solid=True,
       bottom_y=[YS, YS, YN, YN], top_y=[YS + R_THICK, YS + R_THICK, YN + R_THICK, YN + R_THICK])
# Working front dispatch canopy (projects 1.80 m, clear height 3.20 m).
b.slab([(-5.58, S + 1.80), (5.58, S + 1.80), (5.58, S), (-5.58, S)],
       3.20, 3.55, m["roof"], solid=True,
       bottom_y=[3.20, 3.20, 3.46, 3.46], top_y=[3.28, 3.28, 3.55, 3.55])
for px in (-5.35, 0.40, 5.35):
    b.box((px, 1.60, S + 1.66), (0.14, 3.20, 0.14), m["iron"], solid=True)

# --- 4. Interior: Central Fruit Grading/Sorting Table, Stacked Orchard Crates & Cold-Store Box.
# A) Central sorting conveyor bench (x: -0.55..+0.55, z: -1.80..+2.00; >2.00 m clear all around!).
b.box((0.0, 0.44, 0.10), (1.06, 0.88, 3.76), m["counter"])
b.box((0.0, 0.90, 0.10), (1.10, 0.05, 3.80), m["timber"])
for fz, fmat in ((-1.10, m["brick"]), (0.10, m["tin_yellow"]), (1.20, m["brick"])):
    b.box((0.0, 1.00, fz), (0.64, 0.18, 0.56), m["timber"])
    b.box((0.0, 1.09, fz), (0.54, 0.04, 0.46), fmat)               # sorted apples & pears
b.hit((0.0, 0.50, 0.10), (1.12, 1.00, 3.82))

# B) Stacked pine fruit crates along west wall (x: -5.18..-4.36, z: -2.60..+2.60).
for cz, rows, fmat in ((-1.60, 3, m["brick"]), (0.00, 2, m["tin_yellow"]), (1.60, 3, m["brick"])):
    for r in range(rows):
        b.box((-4.76, 0.22 + r * 0.40, cz), (0.76, 0.36, 1.10), m["timber"])
    b.box((-4.76, 0.40 + (rows - 1) * 0.40, cz), (0.64, 0.04, 0.96), fmat)
b.hit((-4.76, 0.62, 0.00), (0.82, 1.24, 4.40))

# C) Insulated cold-store chamber in rear-east corner (closed unit, x: +2.60..+5.20, z: -4.20..-1.60).
b.box((3.90, 1.45, -2.90), (2.56, 2.90, 2.56), m["galv"], solid=True)
b.box((3.90, 1.15, -1.60), (1.20, 2.10, 0.06), m["trim"])          # insulated cold-store door

# D) Packhouse tally desk near staff door (x: +2.80..+4.20, z: +0.60..+1.30).
b.box((3.50, 0.44, 0.95), (1.36, 0.88, 0.64), m["counter"])
b.hit((3.50, 0.44, 0.95), (1.40, 0.88, 0.68))

# --- 5. Practical packhouse lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.34, 0.06, 0.14), m["lamp"])

b.done(
    "Western road orchard packhouse: 11.0 x 9.0 m weathered timber fruit sorting shed with "
    "high north clerestory daylight strip, 1.80 m covered front dispatch canopy (3.20 m clear), "
    "2.80 x 2.90 m front dispatch and rear harvest bays, 1.40 x 2.28 m staff door, central "
    "fruit grading table, stacked apple/pear crates, and rear-east cold-store chamber. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
