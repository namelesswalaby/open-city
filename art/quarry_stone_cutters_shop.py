"""Quarry masons' stone-cutters & dressing shop (10.0 x 11.0 m heavy upland stone &
steel-framed workshop; pc-gemini-studio-003 Quarry & Farm 2/6). Features an extended
front banker-mason shelter with an overhead steel monorail hoist beam projecting over the
cutting apron, a 3.20 x 3.20 m main stone bay, heavy stone-dressing banker blocks, A-frame
dressed-slab racks, a customer sample desk, and a rear quarry-block delivery bay.

Run with:  python art/build.py quarry_stone_cutters_shop

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1128 total (696 seen, 432 solid-colonly); GLB 70308 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [10.44, 12.09, 6.17] m.
  - previews: front and back Workbench renders inspected; monorail hoist, bankers and bays clean.
  - Wall footprint: 10.00 x 11.00 m overall roofed plan (enclosed stone shop z: -5.50..+3.30,
    covered front banker-mason apron z: +3.30..+5.50), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); overhead monorail hoist beam projects 0.85 m
    past front gable eave (y=3.70 m).
  - Doors & bays (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      FRONT_BAY    centre (-1.40, 0.00, +3.30), 3.20 x 3.20 m, faces +z (under hoist rail)
      OFFICE_DOOR  centre (+3.20, 0.00, +3.30), 1.40 x 2.28 m, faces +z (sample desk entry)
      REAR_BAY     centre (-1.40, 0.00, -5.50), 2.80 x 3.00 m, faces -z (raw quarry blocks)
  - Routes (0.70 x 1.80 m player):
      Straight 3.40 m+ heavy-block handling corridor from REAR_BAY through FRONT_BAY under
      the overhead monorail hoist, with >1.80 m clear aisles around dressing bankers and
      sample counter.
  - Reserved interaction positions (all >= 0.90 m apart):
      BANKER_WORK_POS  = (-2.60, 0.00, +0.40), facing (-1, 0, 0)
      HOIST_RIG_POS    = (-1.40, 0.00, +4.40), facing (0, 0, -1)
      SLAB_RACK_POS    = (+1.35, 0.00, -2.00), facing (+1, 0, 0)
      SAMPLE_DESK_POS  = (+3.20, 0.00, +1.85), facing (0, 0, -1)
  - LIGHTS:
      (-1.40, 3.85, +0.60), (-1.40, 3.85, -2.80), (+3.00, 3.55, +1.20),
      (-1.40, 3.55, +4.40)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#5f6165",      # dark dressed quarry stone walls
    "footing": "#47494c",     # heavy concrete workshop slab
    "concrete": "#b5b1a6",    # pale cut limestone blocks, quoins & sills
    "seam": "#8a867c",        # dressed sandstone slabs on A-frame rack
    "roof": "#3a4047",        # dark slate/steel industrial gable roof
    "steel": "#9ea8ae",       # overhead monorail hoist I-beam & saw frame
    "iron": "#282b2e",        # heavy columns, gantry trolley & hardware
    "timber": "#7f5c3a",      # heavy oak mason banker trestles & sample desk
    "floor": "#7a7975",       # stone-dust concrete floor
    "trim": "#3d4e59",        # painted mason office door & window frames
    "glass": "#24343c",       # high workshop windows
    "lamp": "#f5eed6",        # industrial workshop lights
}

oc.reset()
SHINY = ("glass", "roof", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("quarry_stone_cutters_shop")

WX, WZ = 10.0, 11.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.00..+5.00, z: -5.50..+5.50
FRONT_Z = 3.30                                          # enclosed shop front wall; +3.30..+5.50 covered apron
T = 0.34
EAVES = 4.20
RISE = 1.60
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 5.80 m (ridge along Z)

FRONT_BAY = (-1.40, 3.20, 3.20)
OFFICE_DOOR = (3.20, 1.40, 2.28)
REAR_BAY = (-1.40, 2.80, 3.00)

BANKER_WORK_POS = (-2.60, 0.00, 0.40)
HOIST_RIG_POS = (-1.40, 0.00, 4.40)
SLAB_RACK_POS = (1.35, 0.00, -2.00)
SAMPLE_DESK_POS = (3.20, 0.00, 1.85)

LIGHTS = (
    (-1.40, 3.85, 0.60),
    (-1.40, 3.85, -2.80),
    (3.00, 3.55, 1.20),
    (-1.40, 3.55, 4.40),
)

# --- 1. Heavy concrete workshop slab & covered front banker apron.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Quarry Stone Walls (z: -5.50..+3.30) + Open Covered Front Apron Columns (z = +5.35).
front_gaps = [
    (FRONT_BAY[0], FRONT_BAY[1], 0.0, FRONT_BAY[2]),
    (OFFICE_DOOR[0], OFFICE_DOOR[1], 0.0, OFFICE_DOOR[2]),
]
back_gaps = [(REAR_BAY[0], REAR_BAY[1], 0.0, REAR_BAY[2]), (2.60, 1.80, 1.80, 2.90)]
side_gaps = [(-2.60, 2.00, 1.90, 3.10), (0.80, 2.00, 1.90, 3.10)]

b.wall("x", FRONT_Z - T / 2, W, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, FRONT_Z - T, EAVES, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, FRONT_Z - T, EAVES, m["siding"], gaps=side_gaps, thick=T)

# Three heavy steel-and-stone columns supporting the extended front gable apron (z = +5.32).
for px in (-4.82, 1.40, 4.82):
    b.box((px, EAVES / 2, S - 0.16), (0.26, EAVES, 0.26), m["iron"], solid=True)
b.box((0.0, EAVES - 0.14, S - 0.16), (WX, 0.28, 0.28), m["iron"], solid=True)

# Pale dressed stone lintels, glazing & open office door leaf.
b.box((FRONT_BAY[0], FRONT_BAY[2] + 0.16, FRONT_Z + 0.02), (FRONT_BAY[1] + 0.44, 0.30, 0.10), m["concrete"])
b.box((REAR_BAY[0], REAR_BAY[2] + 0.16, N - 0.02), (REAR_BAY[1] + 0.40, 0.30, 0.10), m["concrete"])
b.box((OFFICE_DOOR[0] + OFFICE_DOOR[1] / 2 + 0.42, 1.12, FRONT_Z + 0.045), (0.78, 2.22, 0.045), m["trim"])
for sz, sw, ss, sh in side_gaps:
    b.box((W + 0.17, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])
    b.box((E - 0.17, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])
b.box((2.60, 2.35, N + 0.17), (1.80, 1.10, 0.03), m["glass"])

# --- 3. Extended Gable Roof (ridge="z") + Projecting Overhead Steel Monorail Hoist Beam!
b.gable((0.0, EAVES, -1.10), (WX, 8.80), RISE, m["siding"], ridge="z", ends=m["siding"], solid=False)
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
# Overhead steel monorail hoist beam running full length at x=-1.40, projecting 0.85 m past front!
b.box((-1.40, 3.74, 0.45), (0.20, 0.30, 11.80), m["steel"])
b.box((-1.40, 3.48, 4.40), (0.36, 0.26, 0.36), m["iron"])          # hoist trolley over front apron

# --- 4. Interior: Heavy Mason Banker Blocks, Dressed Slab A-Frame Rack & Sample Desk.
# A) Two oak banker-mason trestles with rough-cut limestone blocks along west wall (x: -4.60..-3.50).
for bz in (-1.60, 0.80):
    b.box((-4.05, 0.42, bz), (0.96, 0.84, 1.40), m["timber"])
    b.box((-4.05, 1.06, bz), (0.76, 0.46, 1.10), m["concrete"])     # half-dressed ashlar block
    b.hit((-4.05, 0.64, bz), (1.00, 1.28, 1.44))
# B) East-rear A-frame dressed stone slab rack (x: +2.60..+4.50, z: -4.40..-0.80).
b.box((3.55, 0.14, -2.60), (1.60, 0.28, 3.20), m["iron"])
b.box((3.55, 0.96, -2.60), (0.36, 1.50, 2.90), m["seam"])           # stacked cut stone slabs
b.box((3.08, 0.86, -2.60), (0.18, 1.30, 2.70), m["concrete"])
b.hit((3.55, 0.85, -2.60), (1.64, 1.70, 3.24))
# C) Front-east stone sample & order desk (x: +2.20..+4.40, z: +0.60..+1.25).
b.box((3.30, 0.44, 0.92), (2.10, 0.88, 0.62), m["timber"])
for sx_b, smat in ((2.65, m["concrete"]), (3.30, m["seam"]), (3.95, m["siding"])):
    b.box((sx_b, 0.98, 0.92), (0.36, 0.18, 0.36), smat)             # dressed stone sample cubes
b.hit((3.30, 0.48, 0.92), (2.14, 0.96, 0.66))

# --- 5. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.36, 0.08, 0.16), m["lamp"])

b.done(
    "Quarry stone cutters shop: 10.0 x 11.0 m heavy quarry-stone and steel masons workshop "
    "with extended 2.20 m covered front banker apron, projecting overhead steel monorail hoist "
    "beam, 3.20 x 3.20 m front stone bay, 2.80 x 3.00 m rear block bay, 1.40 x 2.28 m sample "
    "office door, mason banker blocks, A-frame slab rack, and stone sample desk. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
