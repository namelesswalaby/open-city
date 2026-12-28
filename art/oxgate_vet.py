"""Oxgate market-day livestock veterinary examination bay (9.0 x 10.0 m brick-dado & light
corrugated siding shell; Open City small-town architecture 002, item 11). Provides separate
wide stock entrance and exit gates on a non-slip level floor, a west wash point, an east
clean supplies room, and a protected staff route behind tubular steel rails. No animals or
scripted equipment.

Run with:  python art/build.py oxgate_vet

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1956 total (1368 seen, 588 solid-colonly); GLB 117692 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [9.4, 11.3, 5.405] m.
  - previews: front and back Workbench renders inspected; stock gates and staff doors clearly open.
  - Wall footprint: 9.00 x 10.00 m (x: -4.50..+4.50, z: -5.00..+5.00), level floor y=0.00 m.
  - Overhangs: side eaves 0.20 m (<= 0.25 m); front/rear eaves 0.22 m; front staff door
    canopy 0.75 m (<= 1.00 m); rear staff door canopy 0.55 m.
  - Gate & door clearances (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      STOCK_IN_GATE   centre (-1.60, 0.00, +5.00), 2.60 m wide x 2.80 m high, faces +z
      STOCK_OUT_GATE  centre (-1.60, 0.00, -5.00), 2.60 m wide x 2.80 m high, faces -z
      STAFF_DOOR      centre (+2.45, 0.00, +5.00), 1.38 m wide x 2.28 m high, faces +z
      STAFF_REAR_DOOR centre (+2.45, 0.00, -5.00), 1.34 m wide x 2.26 m high, faces -z
      SUPPLIES_DOOR   centre (+2.45, 0.00, -0.80), 1.36 m wide x 2.26 m high (interior)
  - Routes (0.70 x 1.80 m player):
      Stock lane runs straight from STOCK_IN_GATE to STOCK_OUT_GATE (3.15 m+ clear width
      past west wash trough to protective rail at x=+0.65). Protected east staff route runs
      straight from STAFF_DOOR (+2.45, +5.00) through SUPPLIES_DOOR (+2.45, -0.80) and a
      1.97 m clean supplies aisle to STAFF_REAR_DOOR (+2.45, -5.00).
  - Reserved interaction positions (all >= 0.90 m apart):
      EXAM_BAY_VET_POS  = (+1.45, 0.00, +1.50), facing (-1, 0, 0)
      WASH_POINT_POS    = (-2.75, 0.00, +1.90), facing (-1, 0, 0)
      SUPPLIES_BENCH_POS= (+2.65, 0.00, -2.85), facing (+1, 0, 0)
      RECORDS_DESK_POS  = (+2.25, 0.00, -1.75), facing (-1, 0, 0)
  - LIGHTS:
      (-1.60, 3.32, +2.20), (-1.60, 3.32, -2.20), (+2.45, 3.22, +2.20),
      (+2.45, 3.22, -2.80), (+2.45, 2.52, +5.40)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#8a4d40",       # wash-down brick dado (0..1.35 m)
    "footing": "#635c56",     # concrete plinth
    "siding": "#d2d7d5",      # light corrugated sheet upper walls
    "seam": "#afb6b3",        # corrugated vertical ribs & floor drainage grate
    "concrete": "#b9b4a9",    # sills, lintels & non-slip curb
    "roof": "#707a82",        # corrugated galvanized gable roof
    "galv": "#8e989e",        # tubular stock rails, gates & wash trough
    "steel": "#b5bfc4",       # stainless exam/supplies benches & cabinet
    "iron": "#2c2f32",        # door hardware & hose reel bracket
    "trim": "#3d5c55",        # clinic-green staff doors & partition trim
    "floor": "#777976",       # scored non-slip concrete floor
    "floor_clean": "#969c99", # pale clean supplies room floor
    "glass": "#263840",       # high daylight windows
    "dark": "#1d2022",        # floor drain channel
    "tin_blue": "#436d8c",    # sterilizing trays & supply bins
    "lamp": "#f4efe0",        # bright clinical bay lights
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("oxgate_vet")

WX, WZ = 9.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.50..+4.50, z: -5.00..+5.00
T = 0.30
BRICK_H = 1.35
GF = 3.45
EAVES = 3.80
RISE = 1.25
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 5.05 m (ridge along X)

IW, IE, IN, IS = W + T, E - T, N + T, S - T            # x: -4.20..+4.20, z: -4.70..+4.70

STOCK_IN_GATE = (-1.60, 2.60, 2.80)
STOCK_OUT_GATE = (-1.60, 2.60, 2.80)
STAFF_DOOR = (2.45, 1.38, 2.28)
STAFF_REAR_DOOR = (2.45, 1.34, 2.26)
SUPPLIES_DOOR = (2.45, 1.36, 2.26)

EXAM_BAY_VET_POS = (1.45, 0.00, 1.50)
WASH_POINT_POS = (-2.75, 0.00, 1.90)
SUPPLIES_BENCH_POS = (2.65, 0.00, -2.85)
RECORDS_DESK_POS = (2.25, 0.00, -1.75)

LIGHTS = (
    (-1.60, 3.32, 2.20),
    (-1.60, 3.32, -2.20),
    (2.45, 3.22, 2.20),
    (2.45, 3.22, -2.80),
    (2.45, 2.52, 5.40),
)

def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

# --- 1. Level non-slip floor & drainage strip (y = -0.22..0.00 m).
b.box((0.0, -0.11, 0.0), (WX + 0.16, 0.22, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
# Distinct clean supplies floor finish (4 mm flush inset visual layer).
b.box((2.48, 0.002, -2.75), (3.40, 0.004, 3.85), m["floor_clean"])
# Recessed stock-bay central floor drain grate along x = -1.60.
b.box((-1.60, 0.002, 0.0), (0.28, 0.004, 8.60), m["dark"])
for gz in (-3.6, -2.4, -1.2, 0.0, 1.2, 2.4, 3.6):
    b.box((-1.60, 0.004, gz), (0.26, 0.004, 0.06), m["galv"])

# --- 2. Brick dado (0..1.35 m) + light corrugated siding (1.35..3.80 m).
front_gaps = [
    (STOCK_IN_GATE[0], STOCK_IN_GATE[1], 0.0, STOCK_IN_GATE[2]),
    (STAFF_DOOR[0], STAFF_DOOR[1], 0.0, STAFF_DOOR[2]),
]
back_gaps = [
    (STOCK_OUT_GATE[0], STOCK_OUT_GATE[1], 0.0, STOCK_OUT_GATE[2]),
    (STAFF_REAR_DOOR[0], STAFF_REAR_DOOR[1], 0.0, STAFF_REAR_DOOR[2]),
]
west_gaps = [(-1.80, 1.80, 2.20, 3.10), (1.80, 1.80, 2.20, 3.10)]
east_gaps = [(-2.60, 1.50, 1.40, 2.45), (1.80, 1.50, 1.40, 2.45)]

for y0, y1, mat in ((0.0, BRICK_H, m["brick"]), (BRICK_H, EAVES, m["siding"])):
    b.wall("x", S - T / 2, W, E, y1, mat, gaps=_clip_gaps(front_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("x", N + T / 2, W, E, y1, mat, gaps=_clip_gaps(back_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", W + T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(west_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", E - T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(east_gaps, y0, y1), thick=T, bottom=y0)

b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["concrete"], solid=True)

# --- 3. Wide Stock Gates, Staff Doors, Canopies & Windows.
for gx, gw, gh, gz, gdir in (
    (STOCK_IN_GATE[0], STOCK_IN_GATE[1], STOCK_IN_GATE[2], S, 1),
    (STOCK_OUT_GATE[0], STOCK_OUT_GATE[1], STOCK_OUT_GATE[2], N, -1),
):
    b.box((gx, gh + 0.12, gz + gdir * 0.02), (gw + 0.40, 0.24, 0.08), m["concrete"])
    # Open tubular galvanized stock gate leaf parked flat against west exterior wall.
    lx = gx - gw / 2 - 0.72
    for ry in (0.35, 0.85, 1.35):
        b.box((lx, ry, gz + gdir * 0.06), (1.30, 0.06, 0.05), m["galv"])
    b.box((lx - 0.62, 0.85, gz + gdir * 0.06), (0.06, 1.30, 0.06), m["iron"])
    b.box((lx + 0.62, 0.85, gz + gdir * 0.06), (0.06, 1.30, 0.06), m["iron"])

# Front & rear staff doors with canopies.
b.box((STAFF_DOOR[0], STAFF_DOOR[2] + 0.10, S + 0.02), (STAFF_DOOR[1] + 0.30, 0.20, 0.06), m["concrete"])
b.box((STAFF_DOOR[0] + STAFF_DOOR[1] / 2 + 0.44, 1.12, S + 0.045), (0.80, 2.22, 0.045), m["trim"])
b.box((STAFF_DOOR[0] + STAFF_DOOR[1] / 2 + 0.44, 1.50, S + 0.045), (0.54, 0.96, 0.052), m["glass"])
b.slab([(STAFF_DOOR[0] - 0.90, S + 0.75), (STAFF_DOOR[0] + 0.90, S + 0.75),
        (STAFF_DOOR[0] + 0.90, S), (STAFF_DOOR[0] - 0.90, S)],
       2.48, 2.72, m["galv"], solid=True,
       bottom_y=[2.48, 2.48, 2.66, 2.66], top_y=[2.54, 2.54, 2.72, 2.72])

b.box((STAFF_REAR_DOOR[0], STAFF_REAR_DOOR[2] + 0.10, N - 0.02), (STAFF_REAR_DOOR[1] + 0.30, 0.20, 0.06), m["concrete"])
b.box((STAFF_REAR_DOOR[0] + STAFF_REAR_DOOR[1] / 2 + 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["trim"])
b.slab([(STAFF_REAR_DOOR[0] - 0.84, N), (STAFF_REAR_DOOR[0] + 0.84, N),
        (STAFF_REAR_DOOR[0] + 0.84, N - 0.55), (STAFF_REAR_DOOR[0] - 0.84, N - 0.55)],
       2.44, 2.66, m["galv"], solid=True,
       bottom_y=[2.60, 2.60, 2.44, 2.44], top_y=[2.66, 2.66, 2.50, 2.50])

for wz, ww, ws, wh in west_gaps:
    b.box((W + 0.14, (ws + wh) / 2, wz), (0.03, wh - ws, ww), m["glass"])
    b.box((W - 0.015, wh + 0.08, wz), (0.05, 0.14, ww + 0.20), m["concrete"])
for ez, ew, es, eh in east_gaps:
    b.box((E - 0.14, (es + eh) / 2, ez), (0.03, eh - es, ew), m["glass"])
    b.box((E + 0.015, eh + 0.08, ez), (0.05, 0.14, ew + 0.20), m["concrete"])
    b.box((E - 0.04, es - 0.03, ez), (0.20, 0.06, ew + 0.14), m["concrete"])

# --- 4. Side-Gable Corrugated Roof (ridge="x", side eaves 0.20 m <= 0.25 m).
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.20, WZ / 2 + 0.22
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
b.box((0.0, Y_RIDGE + R_THICK + 0.02, 0.0), (2 * ROOF_X, 0.05, 0.20), m["galv"])

# --- 5. Interior: Protected Staff Route, Tubular Stock Rail, Wash Point & Clean Supplies Room.
# A) Clean supplies room enclosure (x: +0.65..+4.20, z: -4.70..-0.80) with open SUPPLIES_DOOR.
b.wall("z", 0.72, IN, -0.80, GF, m["siding"], gaps=[(-2.75, 1.40, 1.25, 2.25)], thick=0.16)
b.box((0.72, 1.75, -2.75), (0.03, 1.00, 1.40), m["glass"])          # observation window to exam bay
b.wall("x", -0.80, 0.72, IE, GF, m["siding"],
       gaps=[(SUPPLIES_DOOR[0], SUPPLIES_DOOR[1], 0.0, SUPPLIES_DOOR[2])], thick=0.16)

# B) Protected east staff tubular galvanized rail (x = +0.72, z: -0.72..+4.70) shielding staff walkway.
for rz in (-0.65, 0.65, 1.95, 3.25, 4.55):
    b.box((0.72, 0.62, rz), (0.07, 1.24, 0.07), m["iron"])
for ry in (0.45, 0.85, 1.20):
    b.box((0.72, ry, 1.95), (0.05, 0.05, 5.28), m["galv"])
b.hit((0.72, 0.62, 1.95), (0.14, 1.24, 5.34))

# C) West Wash Point beside stock lane (x: -4.18..-3.56, z: +1.05..+2.75; 3.15 m+ lane remains).
b.box((-3.87, 0.44, 1.90), (0.58, 0.88, 1.64), m["galv"])
b.box((-3.84, 0.89, 1.90), (0.48, 0.06, 1.46), m["dark"])           # deep wash basin
b.box((-4.10, 1.18, 1.90), (0.06, 0.48, 0.06), m["steel"])          # standpipe & hose bracket
b.box((-4.08, 1.42, 1.35), (0.12, 0.34, 0.34), m["tin_blue"])       # coiled washdown hose
b.hit((-3.87, 0.60, 1.90), (0.62, 1.20, 1.68))

# D) Clean Supplies Room fixtures (leaving 1.97 m clear central aisle x: +1.58..+3.55).
b.box((3.86, 0.44, -2.85), (0.60, 0.88, 2.50), m["steel"])          # stainless supplies bench
b.box((3.92, 1.68, -2.85), (0.38, 0.78, 1.80), m["steel"])          # wall medicine cabinet
b.box((3.84, 0.94, -2.40), (0.38, 0.12, 0.56), m["tin_blue"])       # sterile tray box
b.hit((3.86, 0.90, -2.85), (0.64, 1.80, 2.54))
b.box((1.22, 0.42, -2.65), (0.56, 0.84, 1.30), m["trim"])           # vet record desk
b.hit((1.22, 0.44, -2.65), (0.58, 0.88, 1.34))

# --- 6. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.box((lx, ly, lz), (0.42, 0.07, 0.18), m["steel"])
    b.box((lx, ly - 0.04, lz), (0.36, 0.04, 0.12), m["lamp"])
px_l, py_l, pz_l = LIGHTS[4]
b.box((px_l, py_l + 0.04, pz_l), (0.28, 0.06, 0.14), m["iron"])
b.box((px_l, py_l, pz_l), (0.22, 0.04, 0.10), m["lamp"])

b.done(
    "Oxgate market-day livestock veterinary examination bay: 9.0 x 10.0 m brick-dado and light "
    "corrugated siding clinic with separate 2.60 x 2.80 m stock entrance and exit gates, "
    "non-slip drained level floor, west wash point, protected east staff walkway behind "
    "tubular steel rails (1.38 x 2.28 m front and 1.34 x 2.26 m rear staff doors), and clean "
    "supplies room. No animals or scripted equipment. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
