"""Oxgate livestock market feed store (10.0 x 12.0 m brick-base & light corrugated siding
warehouse; Open City small-town architecture 002, item 10). Farmers collect preordered
feed here: a low east order counter is separated from a tall 3.20 x 3.30 m west drive-up
loading opening under a 2.20 m covered working apron. Grouped pallets and feed sacks
leave wide handling aisles. No forklift.

Run with:  python art/build.py oxgate_feed_store

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 2520 total (1920 seen, 600 solid-colonly); GLB 147136 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [10.44, 14.48, 6.075] m.
  - previews: front and back Workbench renders inspected; loading bay, customer door and rear door open.
  - Wall footprint: 10.00 x 12.00 m (x: -5.00..+5.00, z: -6.00..+6.00), level floor y=0.00 m.
  - Overhangs / projections: side eaves 0.22 m (<= 0.25 m); rear eaves 0.24 m; front working
    loading canopy apron projects 2.20 m (z: +6.00..+8.20, clear head height 3.55 m, 4.85 m
    clear span between posts x=-4.85 and x=+0.20 in front of LOAD_BAY).
  - Doors & loading openings (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+3.10, 0.00, +6.00), 1.44 x 2.30 m, faces +z (customer order door)
      LOAD_BAY  centre (-2.10, 0.00, +6.00), 3.20 x 3.30 m, faces +z (drive-up loading)
      REAR_DOOR centre (-2.10, 0.00, -6.00), 2.40 x 2.80 m, faces -z (rear stock delivery)
  - Routes (0.70 x 1.80 m player):
      Customer enters DOOR (+3.10, +6.00) directly to low order counter (+3.10, +3.65) with
      >2.20 m clear lobby; straight 3.40 m+ west handling aisle connects LOAD_BAY to REAR_DOOR
      with >2.00 m cross-aisles between all grouped pallet positions.
  - Reserved interaction positions (all >= 0.90 m apart):
      ORDER_COUNTER_POS   = (+3.10, 0.00, +3.65), facing (0, 0, -1)
      ORDER_CLERK_POS     = (+3.10, 0.00, +1.55), facing (0, 0, +1)
      LOADING_CHECK_POS   = (-0.65, 0.00, +4.45), facing (-1, 0, 0)
      PALLET_WEST_POS     = (-2.45, 0.00, -0.80), facing (-1, 0, 0)
      PALLET_EAST_POS     = (+1.85, 0.00, -2.40), facing (+1, 0, 0)
      APRON_DRIVEUP_POS   = (-2.10, 0.00, +7.20), facing (0, 0, -1)
  - LIGHTS:
      (-2.10, 3.85, +2.60), (-2.10, 3.85, -2.40), (+2.85, 3.85, +3.40),
      (+2.65, 3.85, -2.20), (-2.10, 3.42, +7.10), (+3.10, 3.42, +7.10)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#8d4d3f",       # Oxgate market red-brown brick lower wall
    "footing": "#655d56",     # concrete slab base
    "siding": "#cfd4d1",      # light corrugated sheet upper walls
    "seam": "#adb4b0",        # corrugated vertical seam ribs
    "concrete": "#b9b3a7",    # lintels, sills & loading bollards
    "roof": "#707a82",        # corrugated galvanized roof & loading canopy
    "galv": "#8d969c",        # shutter housing & high bay lamp shades
    "steel": "#aab3b8",       # canopy purlins & order counter scales
    "iron": "#2c2f32",        # structural canopy posts, frames & sack trolley
    "trim": "#3d5747",        # market green order door & counter front
    "timber": "#8b6944",      # timber pallets & counter top
    "floor": "#7a7872",       # brushed concrete warehouse floor
    "glass": "#26363e",       # office & clerestory glazing
    "tin_yellow": "#c7a362",  # woven burlap grain & feed sacks
    "tin_green": "#597358",   # mineral & lucerne feed sacks
    "lamp": "#f4ecd4",        # high-bay & canopy lights
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("oxgate_feed_store")

WX, WZ = 10.0, 12.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.00..+5.00, z: -6.00..+6.00
T = 0.30
BRICK_H = 1.20
EAVES = 4.20
RISE = 1.50
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 5.70 m (ridge along Z)

IW, IE, IN, IS = W + T, E - T, N + T, S - T            # x: -4.70..+4.70, z: -5.70..+5.70

DOOR = (3.10, 1.44, 2.30)
LOAD_BAY = (-2.10, 3.20, 3.30)
REAR_DOOR = (-2.10, 2.40, 2.80)

ORDER_COUNTER_POS = (3.10, 0.00, 3.65)
ORDER_CLERK_POS = (3.10, 0.00, 1.55)
LOADING_CHECK_POS = (-0.65, 0.00, 4.45)
PALLET_WEST_POS = (-2.45, 0.00, -0.80)
PALLET_EAST_POS = (1.85, 0.00, -2.40)
APRON_DRIVEUP_POS = (-2.10, 0.00, 7.20)

LIGHTS = (
    (-2.10, 3.85, 2.60),
    (-2.10, 3.85, -2.40),
    (2.85, 3.85, 3.40),
    (2.65, 3.85, -2.20),
    (-2.10, 3.42, 7.10),
    (3.10, 3.42, 7.10),
)

def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

# --- 1. Level concrete floor slab & apron pad (y = -0.24..0.00 m).
b.box((0.0, -0.12, 0.0), (WX + 0.16, 0.24, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
# Flush covered loading apron concrete pad (+Z: 6.00..8.20 m).
b.box((0.0, -0.12, S + 1.10), (WX, 0.24, 2.20), m["footing"], solid=True,
      faces={"top": m["concrete"]})
b.box((DOOR[0], 0.002, S - 0.12), (DOOR[1], 0.004, 0.36), m["concrete"])

# --- 2. Brick lower walls (0..1.20 m) + light corrugated siding upper walls (1.20..4.20 m).
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (LOAD_BAY[0], LOAD_BAY[1], 0.0, LOAD_BAY[2]),
    (1.10, 1.30, 1.20, 2.30),
]
back_gaps = [
    (REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]),
    (2.40, 1.80, 2.40, 3.40),
]
west_gaps = [(-2.40, 2.20, 2.75, 3.55), (2.40, 2.20, 2.75, 3.55)]
east_gaps = [(-2.40, 2.20, 2.75, 3.55), (3.40, 1.50, 1.20, 2.30)]

for y0, y1, mat in ((0.0, BRICK_H, m["brick"]), (BRICK_H, EAVES, m["siding"])):
    b.wall("x", S - T / 2, W, E, y1, mat, gaps=_clip_gaps(front_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("x", N + T / 2, W, E, y1, mat, gaps=_clip_gaps(back_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", W + T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(west_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", E - T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(east_gaps, y0, y1), thick=T, bottom=y0)

# Corrugated vertical rib accents on side walls.
for rz in (-4.80, -3.60, -0.60, 0.60, 4.20):
    b.box((W - 0.01, 2.70, rz), (0.02, 2.90, 0.05), m["seam"])
    b.box((E + 0.01, 2.70, rz), (0.02, 2.90, 0.05), m["seam"])

# --- 3. Loading Bay Shutter Box, Doors, Windows & Covered Working Apron Canopy.
# Front drive-up loading bay steel lintel & rolled shutter drum above y = 3.30 m.
b.box((LOAD_BAY[0], LOAD_BAY[2] + 0.20, S + 0.14), (LOAD_BAY[1] + 0.36, 0.38, 0.32), m["galv"])
b.box((LOAD_BAY[0] - LOAD_BAY[1] / 2 - 0.08, 0.45, S + 0.16), (0.16, 0.90, 0.16), m["concrete"], solid=True)
b.box((LOAD_BAY[0] + LOAD_BAY[1] / 2 + 0.08, 0.45, S + 0.16), (0.16, 0.90, 0.16), m["concrete"], solid=True)
# Rear stock delivery bay lintel & shutter box.
b.box((REAR_DOOR[0], REAR_DOOR[2] + 0.18, N - 0.14), (REAR_DOOR[1] + 0.30, 0.34, 0.28), m["galv"])

# Front customer order door & open leaf parked east.
b.box((DOOR[0], DOOR[2] + 0.10, S + 0.02), (DOOR[1] + 0.30, 0.20, 0.06), m["concrete"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.46, 1.13, S + 0.045), (0.84, 2.24, 0.045), m["trim"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.46, 1.50, S + 0.045), (0.58, 0.96, 0.052), m["glass"])

# Glazed windows (front order window, east office window & high clerestories).
b.box((1.10, 1.75, S - 0.14), (1.30, 1.10, 0.03), m["glass"])
b.box((1.10, 2.38, S + 0.015), (1.50, 0.16, 0.05), m["concrete"])
b.box((1.10, 1.18, S - 0.04), (1.40, 0.06, 0.20), m["concrete"])
b.box((E - 0.14, 1.75, 3.40), (0.03, 1.10, 1.50), m["glass"])
b.box((E + 0.015, 2.38, 3.40), (0.05, 0.16, 1.70), m["concrete"])
for wz in (-2.40, 2.40):
    b.box((W + 0.14, 3.15, wz), (0.03, 0.80, 2.20), m["glass"])
b.box((E - 0.14, 3.15, -2.40), (0.03, 0.80, 2.20), m["glass"])
b.box((2.40, 2.90, N + 0.14), (1.80, 1.00, 0.03), m["glass"])

# Covered front working apron canopy (projects 2.20 m, clear head height 3.55 m).
CAN_Z0, CAN_Z1 = S, S + 2.20
b.slab([(-5.10, CAN_Z1), (5.10, CAN_Z1), (5.10, CAN_Z0), (-5.10, CAN_Z0)],
       3.55, 3.98, m["roof"], solid=True,
       bottom_y=[3.55, 3.55, 3.88, 3.88], top_y=[3.65, 3.65, 3.98, 3.98])
for px in (-4.85, 0.20, 4.85):
    b.box((px, 1.775, CAN_Z1 - 0.14), (0.14, 3.55, 0.14), m["iron"], solid=True)

# --- 4. Gable Corrugated Roof (ridge="z", side eaves 0.22 m <= 0.25 m).
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="z", ends=m["siding"], solid=False)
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
b.box((0.0, Y_RIDGE + R_THICK + 0.02, 0.0), (0.20, 0.05, 2 * ROOF_Z), m["galv"])

# --- 5. Interior: Separated Low Order Counter & Grouped Pallet/Sack Positions.
# A) Low order counter (x: +1.65..+4.68, z: +2.25..+2.85) + low safety divider at x=+1.15.
b.box((3.16, 0.42, 2.55), (3.00, 0.84, 0.56), m["trim"])
b.box((3.16, 0.86, 2.55), (3.04, 0.04, 0.60), m["timber"])
b.box((2.40, 0.96, 2.55), (0.34, 0.16, 0.28), m["steel"])          # order ledger & scale
b.box((1.15, 0.52, 3.85), (0.14, 1.04, 3.70), m["concrete"], solid=True)
b.hit((3.16, 0.44, 2.55), (3.04, 0.88, 0.60))

# B) Grouped timber pallets & stacked feed sacks (4 positions, leaving >= 3.20 m central aisle).
def sack_pallet(cx, cz, rows, mat_top):
    b.box((cx, 0.07, cz), (1.16, 0.14, 1.36), m["timber"])
    for r in range(rows):
        sy = 0.24 + r * 0.21
        for sx in (-0.28, 0.28):
            for sz in (-0.34, 0.34):
                b.box((cx + sx, sy, cz + sz), (0.50, 0.19, 0.60), mat_top if r % 2 else m["tin_yellow"])
    b.hit((cx, (0.14 + rows * 0.21) / 2, cz), (1.18, 0.14 + rows * 0.21, 1.38))

sack_pallet(-4.05, -2.80, 4, m["tin_yellow"])
sack_pallet(-4.05, 0.60, 3, m["tin_green"])
sack_pallet(3.85, -3.60, 4, m["tin_green"])
sack_pallet(3.85, -1.20, 3, m["tin_yellow"])

# Compact manual hand sack-truck parked beside west loading jamb (no forklift).
b.box((-4.42, 0.60, 4.75), (0.46, 1.20, 0.06), m["iron"])
b.box((-4.42, 0.06, 4.52), (0.46, 0.05, 0.42), m["steel"])
b.hit((-4.42, 0.60, 4.65), (0.48, 1.20, 0.46))

# --- 6. Practical high-bay & canopy lights matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (4.35 + ly) / 2, lz), (0.03, 4.35 - ly, 0.03), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.06, 0.22), (ly + 0.06, 0.06)], 10, m["galv"])
    b.box((lx, ly - 0.06, lz), (0.10, 0.06, 0.10), m["lamp"])
for lx, ly, lz in LIGHTS[4:]:
    b.box((lx, ly + 0.05, lz), (0.34, 0.06, 0.16), m["iron"])
    b.box((lx, ly, lz), (0.28, 0.05, 0.12), m["lamp"])

b.done(
    "Oxgate livestock market feed store: 10.0 x 12.0 m brick-base and light corrugated "
    "warehouse with a 2.20 m covered front loading apron (3.55 m clear height), 3.20 x 3.30 m "
    "drive-up loading bay, 2.40 x 2.80 m rear stock door, separated 1.44 x 2.30 m customer "
    "entrance and low 0.88 m order counter, plus 4 grouped feed-sack pallets with >3.20 m "
    "central handling space. No forklift. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
