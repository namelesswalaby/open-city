"""Quarry & contractor equipment rental depot (11.0 x 9.0 m charcoal-steel & safety-orange
fascia tool-hire depot; pc-gemini-studio-003 Quarry & Farm 3/6). Features a bright front
glazed tool-hire counter & display showroom separated from a 3.40 x 3.20 m plant pickup
bay under a 1.40 m cantilevered steel canopy, steel tool-cage racking, and a 3.00 x 3.00 m
rear return bay.

Run with:  python art/build.py quarry_equipment_rental

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1008 total (648 seen, 360 solid-colonly); GLB 63164 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [11.5, 10.67, 4.74] m.
  - previews: front and back Workbench renders inspected; canopy, orange fascia and bays clean.
  - Wall footprint: 11.00 x 9.00 m (x: -5.50..+5.50, z: -4.50..+4.50), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front cantilevered steel weather canopy
    projects 1.40 m (z: +4.50..+5.90, clear head height 3.35 m); rear eaves 0.22 m.
  - Doors & bays (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR     centre (+3.10, 0.00, +4.50), 1.50 x 2.32 m, faces +z (contractor hire desk)
      BAY_DOOR centre (-2.10, 0.00, +4.50), 3.40 x 3.20 m, faces +z (plant pickup bay)
      REAR_BAY centre (-2.10, 0.00, -4.50), 3.00 x 3.00 m, faces -z (rear yard return)
  - Routes (0.70 x 1.80 m player):
      Straight 4.00 m+ plant loading lane from BAY_DOOR to REAR_BAY; 2.20 m+ clear
      showroom circulation from DOOR past hire counter and tool display racks.
  - Reserved interaction positions (all >= 0.90 m apart):
      HIRE_COUNTER_POS  = (+3.10, 0.00, +1.55), facing (0, 0, -1)
      HIRE_CLERK_POS    = (+3.10, 0.00, -0.55), facing (0, 0, +1)
      TOOL_RACK_POS     = (+4.00, 0.00, +3.10), facing (+1, 0, 0)
      PLANT_STAGING_POS = (-2.10, 0.00, +0.40), facing (-1, 0, 0)
  - LIGHTS:
      (-2.10, 3.65, +1.80), (-2.10, 3.65, -1.80), (+3.00, 3.35, +2.00),
      (+3.00, 3.35, -2.00), (-2.10, 3.30, +5.20), (+3.10, 3.30, +5.20)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#4c5156",      # industrial charcoal-grey ribbed steel cladding
    "footing": "#5c5b58",     # heavy concrete depot slab
    "concrete": "#9a9994",    # brushed concrete workshop floor & bollards
    "roof": "#3a3f44",        # flat industrial steel deck roof
    "trim": "#c95b24",        # safety-orange equipment-rental fascia & counter trim
    "tin_yellow": "#d8a028",  # yellow hire generators & plate compactors
    "steel": "#aeb7bd",       # steel tool shelving & counter top
    "galv": "#8c969c",        # rolled shutter box & rear equipment cage
    "iron": "#25282b",        # storefront frames & canopy beams
    "counter": "#3b4045",     # charcoal hire counter body
    "glass": "#22343d",       # wide showroom storefront glazing
    "lamp": "#f6f0dc",        # bright depot high-bay lights
}

oc.reset()
SHINY = ("glass", "roof", "steel", "galv", "iron", "trim", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("quarry_equipment_rental")

WX, WZ = 11.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.50..+5.50, z: -4.50..+4.50
T = 0.28
GF = 4.10

DOOR = (3.10, 1.50, 2.32)
BAY_DOOR = (-2.10, 3.40, 3.20)
REAR_BAY = (-2.10, 3.00, 3.00)

HIRE_COUNTER_POS = (3.10, 0.00, 1.55)
HIRE_CLERK_POS = (3.10, 0.00, -0.55)
TOOL_RACK_POS = (4.00, 0.00, 3.10)
PLANT_STAGING_POS = (-2.10, 0.00, 0.40)

LIGHTS = (
    (-2.10, 3.65, 1.80),
    (-2.10, 3.65, -1.80),
    (3.00, 3.35, 2.00),
    (3.00, 3.35, -2.00),
    (-2.10, 3.30, 5.20),
    (3.10, 3.30, 5.20),
)

# --- 1. Heavy concrete depot slab.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# --- 2. Charcoal Steel Depot Walls (0..4.10 m) with Safety-Orange Fascia Band!
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (BAY_DOOR[0], BAY_DOOR[1], 0.0, BAY_DOOR[2]),
    (1.00, 1.80, 0.55, 2.35),
]
back_gaps = [(REAR_BAY[0], REAR_BAY[1], 0.0, REAR_BAY[2]), (2.60, 2.00, 1.80, 2.90)]
west_gaps = [(0.00, 2.60, 2.40, 3.35)]
east_gaps = [(2.10, 2.40, 0.60, 2.35)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=east_gaps, thick=T)

# Flat industrial roof parapet with bold safety-orange fascia band + 1.40 m cantilevered canopy!
b.box((0.0, GF + 0.18, 0.0), (WX + 0.44, 0.36, WZ + 0.44), m["roof"], solid=True)
b.box((0.0, GF + 0.18, S + 0.235), (WX + 0.46, 0.22, 0.03), m["trim"])
for sx in (-1, 1):
    b.box((sx * (E + 0.235), GF + 0.18, 0.0), (0.03, 0.22, WZ + 0.46), m["trim"])
# Cantilevered front steel weather canopy (projects 1.40 m, clear height 3.35 m, no front posts!).
b.box((0.0, 3.45, S + 0.70), (WX + 0.20, 0.18, 1.40), m["iron"], solid=True)
b.box((0.0, 3.45, S + 1.415), (WX + 0.22, 0.12, 0.03), m["trim"])

# Glazing, shutter housings & safety bollards.
b.box((1.00, 1.45, S - 0.14), (1.80, 1.80, 0.03), m["glass"])
b.box((E - 0.14, 1.475, 2.10), (0.03, 1.75, 2.40), m["glass"])
b.box((W + 0.14, 2.875, 0.00), (0.03, 0.95, 2.60), m["glass"])
b.box((2.60, 2.35, N + 0.14), (2.00, 1.10, 0.03), m["glass"])
b.box((BAY_DOOR[0], 3.30, S + 0.12), (BAY_DOOR[1] + 0.30, 0.24, 0.24), m["galv"])
b.box((REAR_BAY[0], 3.16, N - 0.12), (REAR_BAY[1] + 0.30, 0.30, 0.24), m["galv"])
for bx in (BAY_DOOR[0] - BAY_DOOR[1] / 2 - 0.10, BAY_DOOR[0] + BAY_DOOR[1] / 2 + 0.10):
    b.box((bx, 0.46, S + 0.16), (0.16, 0.92, 0.16), m["tin_yellow"], solid=True)
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.14, S + 0.045), (0.82, 2.26, 0.045), m["iron"])

# --- 3. Interior: Hire Counter, Yellow Plant Equipment Staging & Steel Tool Racking.
# A) East hire counter (x: +1.40..+5.18, z: +0.20..+0.84) with safety-orange front accent.
b.box((3.29, 0.46, 0.52), (3.74, 0.92, 0.60), m["counter"])
b.box((3.29, 0.94, 0.52), (3.80, 0.05, 0.66), m["steel"])
b.box((3.29, 0.72, 0.83), (3.74, 0.10, 0.02), m["trim"])
b.hit((3.29, 0.48, 0.52), (3.80, 0.96, 0.66))
# B) Rear-east heavy tool cage racking (x: +2.60..+5.18, z: -4.18..-3.45).
b.box((3.89, 1.00, -3.82), (2.54, 2.00, 0.68), m["galv"])
b.hit((3.89, 1.00, -3.82), (2.58, 2.00, 0.72))
# C) West wall hire plant staging: compact yellow generators & plate compactors (x: -5.18..-4.20).
for pz in (-2.20, 0.00, 2.20):
    b.box((-4.68, 0.44, pz), (0.88, 0.88, 1.10), m["tin_yellow"])
    b.box((-4.68, 0.94, pz), (0.72, 0.12, 0.88), m["iron"])
b.hit((-4.68, 0.50, 0.00), (0.94, 1.00, 5.60))

# --- 4. Practical depot lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.38, 0.07, 0.16), m["lamp"])

b.done(
    "Quarry equipment rental depot: 11.0 x 9.0 m charcoal-steel contractor hire depot with "
    "safety-orange fascia, 1.40 m cantilevered front canopy (3.35 m clear), 3.40 x 3.20 m "
    "plant pickup bay, 3.00 x 3.00 m rear return bay, 1.50 x 2.32 m showroom door, hire "
    "counter, rear tool cage, and staged yellow hire equipment. Zero at floor centre; "
    "front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
