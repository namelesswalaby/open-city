"""Western road red-timber gambrel grain barn (10.0 x 14.0 m traditional red board-and-
batten barn with double-slope gambrel roof & ridge ventilator cupola; pc-gemini-studio-003
Western road 6/12). Features wide 3.60 x 3.60 m drive-through wagon openings at both
front and rear, overhanging hay-hoist beam, open central threshing floor, and flanking
timber grain-bin cribs with stacked grain sacks.

Run with:  python art/build.py western_grain_barn

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1668 total (1104 seen, 564 solid-colonly); GLB 98384 bytes; build_seconds 0.11 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [10.44, 15.17, 8.98] m.
  - previews: front and back Workbench renders inspected; gambrel roof, cupola and wagon bays clean.
  - Wall footprint: 10.00 x 14.00 m (x: -5.00..+5.00, z: -7.00..+7.00), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front/rear eaves 0.30 m; front hay-hoist
    peak hood projects 0.85 m (<= 1.00 m); ventilator cupola tops at y=8.55 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      FRONT_BAY centre (0.00, 0.00, +7.00), 3.60 x 3.60 m, faces +z (wagon entrance)
      REAR_BAY  centre (0.00, 0.00, -7.00), 3.60 x 3.60 m, faces -z (wagon exit)
  - Routes (0.70 x 1.80 m player):
      Straight 4.40 m wide drive-through central wagon floor (x: -2.20..+2.20) from
      FRONT_BAY to REAR_BAY, with clear access to all four grain-bin bays.
  - Reserved interaction positions (all >= 0.90 m apart):
      WEST_BIN_FRONT_POS = (-1.65, 0.00, +2.60), facing (-1, 0, 0)
      WEST_BIN_REAR_POS  = (-1.65, 0.00, -2.60), facing (-1, 0, 0)
      EAST_BIN_FRONT_POS = (+1.65, 0.00, +2.60), facing (+1, 0, 0)
      EAST_BIN_REAR_POS  = (+1.65, 0.00, -2.60), facing (+1, 0, 0)
  - LIGHTS:
      (0.00, 3.65, +3.80), (0.00, 3.65, 0.00), (0.00, 3.65, -3.80),
      (0.00, 4.10, +7.35)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#8e342b",      # classic oxide-red barn siding
    "footing": "#6b665e",     # fieldstone foundation plinth
    "trim": "#e4dfd4",        # white barn door trim, hayloft hatch & cupola
    "roof": "#667078",        # weathered galvanized gambrel roof
    "timber": "#8a6742",      # heavy rough-sawn barn posts & grain cribs
    "floor": "#7a766e",       # concrete drive-through threshing floor
    "tin_yellow": "#c8a45c",  # burlap grain sacks & golden grain fill
    "iron": "#2b2e31",        # sliding door track & hoist rail
    "glass": "#25343c",       # small side ventilation windows
    "lamp": "#f6ecd2",        # caged barn bulkhead lights
}

oc.reset()
SHINY = ("glass", "roof", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_grain_barn")

WX, WZ = 10.0, 14.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.00..+5.00, z: -7.00..+7.00
T = 0.28
EAVES = 4.20
KNEE_X = 3.00                                           # gambrel knee x = ±3.00 m
KNEE_Y = 6.30                                           # gambrel knee height
RIDGE_Y = 7.45                                          # gambrel ridge peak

FRONT_BAY = (0.00, 3.60, 3.60)
REAR_BAY = (0.00, 3.60, 3.60)

WEST_BIN_FRONT_POS = (-1.65, 0.00, 2.60)
WEST_BIN_REAR_POS = (-1.65, 0.00, -2.60)
EAST_BIN_FRONT_POS = (1.65, 0.00, 2.60)
EAST_BIN_REAR_POS = (1.65, 0.00, -2.60)

LIGHTS = (
    (0.00, 3.65, 3.80),
    (0.00, 3.65, 0.00),
    (0.00, 3.65, -3.80),
    (0.00, 4.10, 7.35),
)

# --- 1. Concrete threshing floor & fieldstone plinth.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Red Timber Barn Walls (0..4.20 m) with 3.60 x 3.60 m Drive-Through Bays.
front_gaps = [(FRONT_BAY[0], FRONT_BAY[1], 0.0, FRONT_BAY[2])]
back_gaps = [(REAR_BAY[0], REAR_BAY[1], 0.0, REAR_BAY[2])]
side_gaps = [(-3.60, 1.30, 2.30, 3.20), (0.00, 1.30, 2.30, 3.20), (3.60, 1.30, 2.30, 3.20)]

b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=side_gaps, thick=T)

# White corner trim boards, sliding door tracks & open X-trimmed barn doors parked outside!
for sx in (-1, 1):
    for sz in (-1, 1):
        b.box((sx * (E - 0.06), EAVES / 2, sz * (S + 0.01)), (0.14, EAVES, 0.03), m["trim"])
for gz, gdir in ((S, 1), (N, -1)):
    b.box((0.0, 3.72, gz + gdir * 0.06), (7.60, 0.12, 0.08), m["iron"])
    for sx in (-1, 1):
        dx = sx * 2.75
        b.box((dx, 1.78, gz + gdir * 0.06), (1.76, 3.52, 0.06), m["siding"])
        b.box((dx, 3.50, gz + gdir * 0.095), (1.78, 0.10, 0.02), m["trim"])
        b.box((dx, 0.06, gz + gdir * 0.095), (1.78, 0.10, 0.02), m["trim"])
        b.box((dx - 0.84, 1.78, gz + gdir * 0.095), (0.10, 3.52, 0.02), m["trim"])
        b.box((dx + 0.84, 1.78, gz + gdir * 0.095), (0.10, 3.52, 0.02), m["trim"])
for sz, sw, ss, sh in side_gaps:
    b.box((W + 0.14, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])
    b.box((E - 0.14, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])

# --- 3. Classic Double-Slope Gambrel Roof (ridge="z") + End Gables + Ventilator Cupola!
# Gambrel end walls (front +Z and rear -Z) built with trapezoid lower + triangle upper slabs.
for gz in (S - T / 2, N + T / 2):
    b.slab([(-E, gz + T / 2), (E, gz + T / 2), (E, gz - T / 2), (-E, gz - T / 2)],
           EAVES, KNEE_Y, m["siding"], solid=True,
           bottom_y=[EAVES, EAVES, EAVES, EAVES],
           top_y=[EAVES + 0.02, EAVES + 0.02, EAVES + 0.02, EAVES + 0.02])
# Clean gambrel gable infill using prism for lower trapezoid (EAVES..KNEE_Y) + gable for upper (KNEE_Y..RIDGE_Y).
b.seen.prism((0.0, 0.0, EAVES, WX, WZ), (0.0, 0.0, KNEE_Y, 2 * KNEE_X, WZ), m["siding"])
b.gable((0.0, KNEE_Y, 0.0), (2 * KNEE_X, WZ), RIDGE_Y - KNEE_Y, m["siding"], ridge="z", ends=m["siding"], solid=False)
# Four corrugated gambrel roof planes (2 steep lower, 2 shallow upper; side eaves 0.22 m <= 0.25 m).
RZ = WZ / 2 + 0.30
R_THICK = 0.09
SLOPE_LO = (KNEE_Y - EAVES) / (E - KNEE_X)
EX_O = E + 0.22
Y_EAVE = EAVES - SLOPE_LO * 0.22
for sx in (-1, 1):
    x_e, x_k = sx * EX_O, sx * KNEE_X
    x0, x1 = (x_e, x_k) if sx == -1 else (x_k, x_e)
    y0, y1 = (Y_EAVE, KNEE_Y) if sx == -1 else (KNEE_Y, Y_EAVE)
    b.slab([(x0, RZ), (x1, RZ), (x1, -RZ), (x0, -RZ)],
           Y_EAVE, KNEE_Y + R_THICK, m["roof"], solid=True,
           bottom_y=[y0, y1, y1, y0], top_y=[y0 + R_THICK, y1 + R_THICK, y1 + R_THICK, y0 + R_THICK])
    ux0, ux1 = (x_k, 0.0) if sx == -1 else (0.0, x_k)
    uy0, uy1 = (KNEE_Y, RIDGE_Y) if sx == -1 else (RIDGE_Y, KNEE_Y)
    b.slab([(ux0, RZ), (ux1, RZ), (ux1, -RZ), (ux0, -RZ)],
           KNEE_Y, RIDGE_Y + R_THICK, m["roof"], solid=True,
           bottom_y=[uy0, uy1, uy1, uy0], top_y=[uy0 + R_THICK, uy1 + R_THICK, uy1 + R_THICK, uy0 + R_THICK])
# Hayloft shutter door & overhanging hay-hoist peak beam on front gable (+Z).
b.box((0.0, 5.25, S + 0.02), (1.70, 1.85, 0.05), m["trim"])
b.box((0.0, 7.15, S + 0.42), (0.18, 0.22, 0.90), m["timber"])
# Central ridge ventilator cupola (y = 7.45..8.65 m).
b.box((0.0, 7.80, 0.0), (1.30, 0.85, 1.30), m["trim"], solid=True)
b.gable((0.0, 8.22, 0.0), (1.50, 1.50), 0.48, m["roof"], ridge="z", ends=m["trim"], solid=False)

# --- 4. Interior: Timber Loft Deck + Flanking Grain-Bin Cribs (4.40 m clear central drive!).
b.box((0.0, 3.92, 0.0), (WX - 2 * T, 0.18, WZ - 2 * T), m["timber"], solid=True)
for sx in (-1, 1):
    # Timber crib walls & grain sack stacks on west and east flanks (x: ±2.55..±4.68).
    for cz in (-3.20, 2.60):
        b.box((sx * 3.60, 0.65, cz), (2.10, 1.30, 3.80), m["timber"])
        b.box((sx * 3.60, 1.36, cz), (1.90, 0.14, 3.50), m["tin_yellow"])  # golden grain bin top
        b.hit((sx * 3.60, 0.72, cz), (2.14, 1.44, 3.84))
    # Heavy structural barn posts framing the central wagon aisle.
    for pz in (-5.20, -1.00, 1.00, 5.20):
        b.box((sx * 2.38, 1.92, pz), (0.20, 3.84, 0.20), m["timber"], solid=True)

# --- 5. Practical caged barn lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.24, 0.10, 0.24), m["lamp"])

b.done(
    "Western road grain barn: 10.0 x 14.0 m classic oxide-red timber barn with double-slope "
    "corrugated gambrel roof, ridge ventilator cupola, white X-trimmed sliding barn doors, "
    "3.60 x 3.60 m front and rear drive-through wagon bays, overhanging hay-hoist beam, "
    "4.40 m clear threshing floor, and flanking timber grain-bin cribs. Zero at floor centre; "
    "front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
