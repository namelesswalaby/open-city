"""Agricultural irrigation & pump supplier depot (10.0 x 10.0 m galvanized-steel & water-
blue trade warehouse with integrated open west pipe-rack bay; pc-gemini-studio-003
Quarry & Farm 4/6). Features an open-sided covered west pipe-storage rack holding
stacked PVC and aluminum irrigation mainlines, a front trade-counter showroom, brass
valve/fitting bins, pump display plinth, and rear loading bay.

Run with:  python art/build.py farm_irrigation_supplier

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1176 total (768 seen, 408 solid-colonly); GLB 73372 bytes; build_seconds 0.10 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [10.44, 10.94, 5.29] m.
  - previews: front and back Workbench renders inspected; roof gable, pipe bay and doors clean.
  - Wall footprint: 10.00 x 10.00 m overall roofed plan (enclosed trade hall x: -3.00..+5.00,
    open covered west pipe-rack bay x: -5.00..-3.00), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front/rear eaves 0.24 m; front door hood
    0.70 m (<= 1.00 m).
  - Doors & bays (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+2.40, 0.00, +5.00), 1.44 x 2.30 m, faces +z (trade counter entry)
      REAR_BAY  centre (-0.40, 0.00, -5.00), 2.60 x 2.80 m, faces -z (pipe/pump loading)
      PIPE_PASS centre (-3.00, 0.00, +1.80), 1.60 x 2.40 m, faces -x (hall to pipe rack)
  - Routes (0.70 x 1.80 m player):
      2.30 m+ clear trade showroom and warehouse flow from DOOR past trade counter and
      pump plinth to REAR_BAY and through PIPE_PASS to the covered west pipe-rack aisle.
  - Reserved interaction positions (all >= 0.90 m apart):
      TRADE_COUNTER_POS = (+2.40, 0.00, +1.65), facing (0, 0, -1)
      CLERK_COUNTER_POS = (+2.40, 0.00, -0.45), facing (0, 0, +1)
      PUMP_DISPLAY_POS  = (-1.00, 0.00, +2.40), facing (0, 0, +1)
      PIPE_RACK_POS     = (-4.00, 0.00, +1.80), facing (+1, 0, 0)
  - LIGHTS:
      (+2.20, 3.35, +2.20), (-0.60, 3.35, +2.20), (+1.80, 3.35, -2.00),
      (-0.60, 3.35, -2.00), (-4.00, 3.15, +0.00)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#cfd5d8",      # light galvanized corrugated warehouse walls
    "trim": "#2e6485",        # irrigation-blue fascia, counter & doors
    "tin_blue": "#3d85b0",    # blue PVC irrigation mainline pipe bundles
    "steel": "#b8c2c8",       # aluminum irrigation pipe bundles & fittings
    "footing": "#656460",     # concrete slab base
    "concrete": "#a8a7a2",    # brushed concrete floor & loading curb
    "roof": "#5c6770",        # corrugated galvanized gable roof
    "galv": "#8e989e",        # cantilever pipe-rack uprights & shutter box
    "iron": "#282c30",        # structural bay posts & pump motor housings
    "tin_yellow": "#cfa142",  # brass valve & sprinkler fitting bins
    "glass": "#233640",       # showroom windows
    "lamp": "#f6f0dc",        # high-bay trade lights
}

oc.reset()
SHINY = ("glass", "roof", "steel", "galv", "iron", "trim", "tin_blue", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("farm_irrigation_supplier")

WX, WZ = 10.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.00..+5.00, z: -5.00..+5.00
BXW = -3.00                                             # enclosed hall x:-3..+5; open pipe bay -5..-3
T = 0.28
EAVES = 3.80
RISE = 1.45
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 5.25 m (ridge along Z)

DOOR = (2.40, 1.44, 2.30)
REAR_BAY = (-0.40, 2.60, 2.80)
PIPE_PASS = (1.80, 1.60, 2.40)

TRADE_COUNTER_POS = (2.40, 0.00, 1.65)
CLERK_COUNTER_POS = (2.40, 0.00, -0.45)
PUMP_DISPLAY_POS = (-1.00, 0.00, 2.40)
PIPE_RACK_POS = (-4.00, 0.00, 1.80)

LIGHTS = (
    (2.20, 3.35, 2.20),
    (-0.60, 3.35, 2.20),
    (1.80, 3.35, -2.00),
    (-0.60, 3.35, -2.00),
    (-4.00, 3.15, 0.00),
)

# --- 1. Concrete warehouse & pipe-bay slab.
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# --- 2. Enclosed Trade Warehouse (x: -3.00..+5.00) + Open Covered West Pipe Bay (-5.00..-3.00).
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), (-0.60, 2.80, 0.70, 2.30)]
back_gaps = [(REAR_BAY[0], REAR_BAY[1], 0.0, REAR_BAY[2]), (3.00, 1.80, 1.60, 2.65)]
east_gaps = [(2.20, 2.20, 0.90, 2.30), (-2.20, 2.00, 1.70, 2.65)]
west_hall_gaps = [(PIPE_PASS[0], PIPE_PASS[1], 0.0, PIPE_PASS[2])]

b.wall("x", S - T / 2, BXW, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, BXW, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=east_gaps, thick=T)
b.wall("z", BXW + T / 2, N + T, S - T, EAVES, m["siding"], gaps=west_hall_gaps, thick=T)

# Open west pipe-bay steel posts & irrigation-blue fascia beam along x = -4.86 (sloped roof height 3.22 m).
for pz in (-4.82, 0.00, 4.82):
    b.box((W + 0.14, 1.61, pz), (0.16, 3.22, 0.16), m["iron"], solid=True)
b.box((W + 0.14, 3.10, 0.0), (0.18, 0.24, WZ), m["trim"], solid=True)
# Irrigation-blue horizontal accent band across front (+Z) above windows.
b.box((1.00, 3.35, S + 0.02), (8.04, 0.28, 0.04), m["trim"])

# Glazing, shutter box & front door hood.
b.box((-0.60, 1.50, S - 0.14), (2.80, 1.60, 0.03), m["glass"])
b.box((E - 0.14, 1.60, 2.20), (0.03, 1.40, 2.20), m["glass"])
b.box((E - 0.14, 2.175, -2.20), (0.03, 0.95, 2.00), m["glass"])
b.box((3.00, 2.125, N + 0.14), (1.80, 1.05, 0.03), m["glass"])
b.box((REAR_BAY[0], 2.98, N - 0.12), (REAR_BAY[1] + 0.30, 0.30, 0.24), m["galv"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.13, S + 0.045), (0.80, 2.24, 0.045), m["trim"])
b.slab([(DOOR[0] - 0.90, S + 0.70), (DOOR[0] + 0.90, S + 0.70),
        (DOOR[0] + 0.90, S), (DOOR[0] - 0.90, S)],
       2.46, 2.68, m["trim"], solid=True,
       bottom_y=[2.46, 2.46, 2.62, 2.62], top_y=[2.52, 2.52, 2.68, 2.68])

# --- 3. Continuous Gable Roof (ridge at x=+1.00, sweeping down over West Pipe Bay!).
RIDGE_X = 1.00
HALL_RISE = 1.16
HALL_SLOPE = HALL_RISE / 4.00
YR = EAVES + HALL_RISE
b.gable((RIDGE_X, EAVES, 0.0), (8.00, WZ), HALL_RISE, m["siding"], ridge="z", ends=m["siding"], solid=False)
ROOF_Z = WZ / 2 + 0.24
R_THICK = 0.09
YE_W = YR - HALL_SLOPE * (RIDGE_X - (W - 0.22))
YE_E = YR - HALL_SLOPE * ((E + 0.22) - RIDGE_X)
b.slab([(W - 0.22, ROOF_Z), (RIDGE_X, ROOF_Z), (RIDGE_X, -ROOF_Z), (W - 0.22, -ROOF_Z)],
       YE_W, YR + R_THICK, m["roof"], solid=True,
       bottom_y=[YE_W, YR, YR, YE_W], top_y=[YE_W + R_THICK, YR + R_THICK, YR + R_THICK, YE_W + R_THICK])
b.slab([(RIDGE_X, ROOF_Z), (E + 0.22, ROOF_Z), (E + 0.22, -ROOF_Z), (RIDGE_X, -ROOF_Z)],
       YE_E, YR + R_THICK, m["roof"], solid=True,
       bottom_y=[YR, YE_E, YE_E, YR], top_y=[YR + R_THICK, YE_E + R_THICK, YE_E + R_THICK, YR + R_THICK])

# --- 4. Covered West Pipe-Storage Rack (stacked blue PVC & aluminum pipes!) + Interior Counter.
# A) Cantilevered pipe cradles mounted against outer west wall of hall (x: -3.72..-3.02, z: -4.20..+0.40).
for rz in (-3.80, -1.90, 0.00):
    b.box((-3.12, 1.15, rz), (0.10, 2.30, 0.10), m["iron"])
    for ry in (0.65, 1.35, 2.05):
        b.box((-3.44, ry, rz), (0.66, 0.07, 0.07), m["galv"])
# Stacked long irrigation pipe bundles resting on the rack!
b.box((-3.46, 0.82, -1.90), (0.48, 0.26, 4.40), m["tin_blue"])     # blue PVC mainlines
b.box((-3.46, 1.52, -1.90), (0.44, 0.24, 4.40), m["steel"])        # aluminum sprinkler pipes
b.box((-3.46, 2.20, -1.90), (0.40, 0.22, 4.40), m["tin_blue"])
b.hit((-3.42, 1.15, -1.90), (0.76, 2.30, 4.50))

# B) Trade counter (x: +1.10..+4.68, z: +0.30..+0.92) & rear brass-fittings bin shelves.
b.box((2.89, 0.46, 0.61), (3.54, 0.92, 0.58), m["trim"])
b.box((2.89, 0.94, 0.61), (3.60, 0.05, 0.64), m["steel"])
b.hit((2.89, 0.48, 0.61), (3.60, 0.96, 0.64))
b.box((4.36, 0.92, -2.40), (0.58, 1.84, 3.20), m["galv"])
b.box((4.32, 1.10, -2.40), (0.48, 0.42, 2.80), m["tin_yellow"])    # brass valve & nozzle bins
b.hit((4.36, 0.92, -2.40), (0.62, 1.84, 3.24))

# C) Front showroom water-pump display plinth (x: -1.80..-0.20, z: +3.60..+4.40).
b.box((-1.00, 0.28, 4.00), (1.50, 0.56, 0.76), m["concrete"])
b.box((-1.00, 0.74, 4.00), (0.86, 0.36, 0.44), m["trim"])          # centrifugal irrigation pump
b.hit((-1.00, 0.48, 4.00), (1.54, 0.96, 0.80))

# --- 5. Practical warehouse lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.36, 0.07, 0.16), m["lamp"])

b.done(
    "Farm irrigation supplier: 10.0 x 10.0 m galvanized-steel and water-blue trade warehouse "
    "with open covered west pipe-rack bay holding stacked PVC and aluminum irrigation pipes, "
    "1.44 x 2.30 m front showroom door, 2.60 x 2.80 m rear loading bay, 1.60 x 2.40 m side "
    "pipe-bay pass, trade counter, brass fitting bins, and pump display plinth. Zero at floor "
    "centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
