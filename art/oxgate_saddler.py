"""Oxgate livestock market saddler & harness repair workshop (7.0 x 9.0 m brick-base & light
corrugated siding shop; Open City small-town architecture 002, item 12). Features a deep
projecting timber display window, compact customer pickup counter with open sightlines into
the workshop, leather cutting bench, side-lit stitching station under a wide west window,
and a rear yard entrance.

Run with:  python art/build.py oxgate_saddler

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1800 total (1272 seen, 528 solid-colonly); GLB 106528 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [7.4, 10.2, 5.155] m.
  - previews: front and back Workbench renders inspected; front/rear doors and bay clean.
  - Wall footprint: 7.00 x 9.00 m (x: -3.50..+3.50, z: -4.50..+4.50), level floor y=0.00 m.
  - Overhangs: side eaves 0.20 m (<= 0.25 m); front/rear eaves 0.22 m; front timber display
    bay 0.52 m (<= 1.00 m); front door hood 0.65 m; rear yard door hood 0.55 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+1.85, 0.00, +4.50), 1.40 x 2.28 m, faces +z (street entrance)
      REAR_DOOR centre (+1.65, 0.00, -4.50), 1.36 x 2.26 m, faces -z (rear yard entrance)
  - Routes (0.70 x 1.80 m player):
      Straight 2.55 m east aisle (x: +0.45..+3.02) connects DOOR to REAR_DOOR past the open
      pickup counter; >1.70 m clear floor around the side-lit stitching station and cutting bench.
  - Reserved interaction positions (all >= 0.90 m apart):
      PICKUP_COUNTER_POS   = (-0.65, 0.00, +2.45), facing (0, 0, -1)
      COUNTER_STAFF_POS    = (-0.65, 0.00, +0.45), facing (0, 0, +1)
      STITCH_STATION_POS   = (-1.85, 0.00, -1.35), facing (-1, 0, 0)  # unbaked stool reserve
      CUTTING_BENCH_POS    = (-1.95, 0.00, -2.55), facing (0, 0, -1)
      HARNESS_RACK_POS     = (+2.20, 0.00, -0.30), facing (+1, 0, 0)
  - LIGHTS:
      (-1.10, 3.05, +2.40), (+1.70, 3.05, +2.40), (-1.75, 3.05, -1.35),
      (+1.65, 3.05, -2.40), (+1.85, 2.48, +4.85)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#8d4e3f",       # Oxgate red-brown brick base
    "footing": "#645c55",     # concrete plinth
    "siding": "#d1d5d0",      # light corrugated siding upper walls
    "seam": "#aeb4ae",        # vertical corrugated ribs
    "concrete": "#b8b1a5",    # sills & lintels
    "roof": "#6f7981",        # corrugated galvanized gable roof
    "galv": "#8e979d",        # rear hood & lamp shades
    "iron": "#2c2e31",        # door hardware, stitching clamp & window mullions
    "trim": "#5c432c",        # stained timber display bay & door joinery
    "timber": "#8a6640",      # oak cutting bench, display shelf & counter top
    "counter": "#4c5a4b",     # painted pickup counter body
    "barrel": "#693f22",      # tanned saddle & harness leather hides
    "tin_yellow": "#c79a44",  # brass buckles & waxed linen thread spools
    "floor": "#7a746a",       # workshop board/concrete floor
    "glass": "#25343c",       # deep display & side workshop glazing
    "lamp": "#f5ecd2",        # warm workshop pendants
}

oc.reset()
SHINY = ("glass", "roof", "galv", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("oxgate_saddler")

WX, WZ = 7.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -3.50..+3.50, z: -4.50..+4.50
T = 0.28
BRICK_H = 1.05
GF = 3.25
EAVES = 3.50
RISE = 1.30
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 4.80 m (ridge along Z)

IW, IE, IN, IS = W + T, E - T, N + T, S - T            # x: -3.22..+3.22, z: -4.22..+4.22

DOOR = (1.85, 1.40, 2.28)
REAR_DOOR = (1.65, 1.36, 2.26)
BAY_OPEN = (-1.25, 2.30, 0.72, 2.28)

PICKUP_COUNTER_POS = (-0.65, 0.00, 2.45)
COUNTER_STAFF_POS = (-0.65, 0.00, 0.45)
STITCH_STATION_POS = (-1.85, 0.00, -1.35)
CUTTING_BENCH_POS = (-1.95, 0.00, -2.55)
HARNESS_RACK_POS = (2.20, 0.00, -0.30)

LIGHTS = (
    (-1.10, 3.05, 2.40),
    (1.70, 3.05, 2.40),
    (-1.75, 3.05, -1.35),
    (1.65, 3.05, -2.40),
    (1.85, 2.48, 4.85),
)

def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

# --- 1. Level floor & plinth (y = -0.22..0.00 m).
b.box((0.0, -0.11, 0.0), (WX + 0.14, 0.22, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((DOOR[0], 0.002, S - 0.12), (DOOR[1], 0.004, 0.34), m["concrete"])
b.box((REAR_DOOR[0], 0.002, N + 0.12), (REAR_DOOR[1], 0.004, 0.34), m["concrete"])

# --- 2. Brick lower base (0..1.05 m) + light corrugated siding (1.05..3.50 m).
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), BAY_OPEN]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-1.55, 1.40, 1.25, 2.25)]
west_gaps = [(-1.35, 2.60, 1.05, 2.25), (2.25, 1.10, 1.15, 2.25)]
east_gaps = [(-2.35, 1.20, 1.25, 2.25)]

for y0, y1, mat in ((0.0, BRICK_H, m["brick"]), (BRICK_H, EAVES, m["siding"])):
    b.wall("x", S - T / 2, W, E, y1, mat, gaps=_clip_gaps(front_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("x", N + T / 2, W, E, y1, mat, gaps=_clip_gaps(back_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", W + T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(west_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", E - T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(east_gaps, y0, y1), thick=T, bottom=y0)

b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["concrete"], solid=True)

# --- 3. Deep Timber Display Window (+Z, projects 0.52 m), Side Workshop Windows & Doors.
BX, BW, BZ = -1.25, 2.44, S + 0.52
b.box((BX, 0.36, (S + BZ) / 2), (BW, 0.72, BZ - S), m["brick"], solid=True)
b.box((BX, 0.74, (S + BZ - 0.22) / 2), (BW - 0.06, 0.05, BZ - S + 0.28), m["timber"], solid=True)
for sx in (-1, 1):
    px = BX + sx * (BW / 2 - 0.05)
    b.box((px, 1.52, BZ - 0.05), (0.10, 1.56, 0.10), m["trim"], solid=True)
    b.box((px, 1.52, (S + BZ - 0.05) / 2), (0.04, 1.52, BZ - S - 0.10), m["glass"])
b.box((BX, 1.52, BZ - 0.03), (BW - 0.16, 1.52, 0.035), m["glass"])
for mx in (-0.42, 0.42):
    b.box((BX + mx, 1.52, BZ - 0.03), (0.05, 1.54, 0.06), m["trim"])
b.slab([(BX - BW / 2 - 0.06, BZ + 0.04), (BX + BW / 2 + 0.06, BZ + 0.04),
        (BX + BW / 2 + 0.06, S), (BX - BW / 2 - 0.06, S)],
       2.30, 2.54, m["roof"], solid=True,
       bottom_y=[2.30, 2.30, 2.48, 2.48], top_y=[2.36, 2.36, 2.54, 2.54])
# Saddle horse & harness collar resting in the deep display window.
b.box((BX - 0.48, 0.94, S + 0.14), (0.58, 0.34, 0.34), m["timber"])
b.box((BX - 0.48, 1.14, S + 0.14), (0.52, 0.16, 0.38), m["barrel"])       # display leather saddle
b.box((BX + 0.46, 0.98, S + 0.16), (0.34, 0.42, 0.18), m["barrel"])       # horse collar

# Side & rear windows.
for wz, ww, ws, wh in west_gaps:
    b.box((W + 0.14, (ws + wh) / 2, wz), (0.03, wh - ws, ww), m["glass"])
    b.box((W + 0.14, (ws + wh) / 2, wz), (0.05, wh - ws, 0.04), m["iron"])
    b.box((W - 0.015, wh + 0.08, wz), (0.05, 0.16, ww + 0.24), m["concrete"])
    b.box((W + 0.04, ws - 0.03, wz), (0.20, 0.06, ww + 0.14), m["concrete"])
b.box((E - 0.14, 1.75, -2.35), (0.03, 1.00, 1.20), m["glass"])
b.box((E + 0.015, 2.33, -2.35), (0.05, 0.16, 1.40), m["concrete"])
b.box((-1.55, 1.75, N + 0.14), (1.40, 1.00, 0.03), m["glass"])
b.box((-1.55, 2.33, N - 0.015), (1.60, 0.16, 0.05), m["concrete"])

# Front & rear open doors with hoods.
b.box((DOOR[0], DOOR[2] + 0.10, S + 0.02), (DOOR[1] + 0.30, 0.20, 0.06), m["concrete"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.12, S + 0.045), (0.80, 2.22, 0.045), m["trim"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.50, S + 0.045), (0.54, 0.96, 0.052), m["glass"])
b.slab([(DOOR[0] - 0.88, S + 0.65), (DOOR[0] + 0.88, S + 0.65),
        (DOOR[0] + 0.88, S), (DOOR[0] - 0.88, S)],
       2.44, 2.66, m["roof"], solid=True,
       bottom_y=[2.44, 2.44, 2.60, 2.60], top_y=[2.50, 2.50, 2.66, 2.66])

b.box((REAR_DOOR[0], REAR_DOOR[2] + 0.10, N - 0.02), (REAR_DOOR[1] + 0.30, 0.20, 0.06), m["concrete"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["trim"])
b.slab([(REAR_DOOR[0] - 0.84, N), (REAR_DOOR[0] + 0.84, N),
        (REAR_DOOR[0] + 0.84, N - 0.55), (REAR_DOOR[0] - 0.84, N - 0.55)],
       2.40, 2.62, m["galv"], solid=True,
       bottom_y=[2.56, 2.56, 2.40, 2.40], top_y=[2.62, 2.62, 2.46, 2.46])

# --- 4. Front-Gable Corrugated Roof (ridge="z", side eaves 0.20 m <= 0.25 m).
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="z", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.20, WZ / 2 + 0.22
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
b.box((0.0, Y_RIDGE + R_THICK + 0.02, 0.0), (0.18, 0.05, 2 * ROOF_Z), m["galv"])

# --- 5. Interior: Open Pickup Counter, Side-Lit Stitching Station & Leather Cutting Bench.
# A) Compact customer pickup counter (x: -1.80..+0.45, z: +1.15..+1.75; open above for workshop view!).
b.box((-0.68, 0.42, 1.45), (2.20, 0.84, 0.56), m["counter"])
b.box((-0.68, 0.86, 1.45), (2.24, 0.04, 0.60), m["timber"])
b.box((-1.30, 0.94, 1.45), (0.36, 0.12, 0.28), m["barrel"])       # repaired bridle for pickup
b.box((0.05, 0.94, 1.45), (0.28, 0.12, 0.22), m["iron"])          # receipt box
b.hit((-0.68, 0.44, 1.45), (2.24, 0.88, 0.60))

# B) Side-lit stitching station under wide west window (x: -3.18..-2.48, z: -2.45..-0.25).
b.box((-2.83, 0.42, -1.35), (0.66, 0.84, 2.16), m["timber"])
b.box((-2.72, 1.04, -1.35), (0.16, 0.38, 0.22), m["trim"])        # saddler's stitching pony
b.box((-2.95, 0.94, -0.70), (0.24, 0.14, 0.34), m["tin_yellow"])  # brass buckles & thread tray
b.hit((-2.83, 0.55, -1.35), (0.68, 1.10, 2.20))

# C) Heavy leather cutting bench along north-west wall (x: -3.05..-0.95, z: -4.18..-3.36).
b.box((-2.00, 0.43, -3.77), (2.06, 0.86, 0.78), m["trim"])
b.box((-2.00, 0.88, -3.77), (2.10, 0.06, 0.82), m["timber"])
for hx in (-2.60, -2.30):
    b.box((hx, 1.00, -3.78), (0.20, 0.20, 0.68), m["barrel"])     # rolled leather hides
b.hit((-2.00, 0.48, -3.77), (2.10, 0.96, 0.82))

# D) East wall harness hanging rail (x: +3.04..+3.20, z: -1.60..+0.90; 2.55 m aisle clear!).
b.box((3.12, 1.62, -0.35), (0.10, 0.12, 2.50), m["timber"])
for hz in (-1.20, -0.35, 0.50):
    b.box((3.04, 1.24, hz), (0.14, 0.68, 0.30), m["barrel"])      # hanging leather traces
b.hit((3.08, 1.25, -0.35), (0.24, 1.10, 2.54))

# --- 6. Practical workshop pendants matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.05, 0.17), (ly + 0.05, 0.05)], 10, m["galv"])
    b.box((lx, ly - 0.05, lz), (0.08, 0.05, 0.08), m["lamp"])
px_l, py_l, pz_l = LIGHTS[4]
b.box((px_l, py_l + 0.04, pz_l), (0.26, 0.05, 0.14), m["iron"])
b.box((px_l, py_l, pz_l), (0.20, 0.04, 0.10), m["lamp"])

b.done(
    "Oxgate saddler & harness workshop: 7.0 x 9.0 m brick-base and light corrugated siding "
    "shop with deep 0.52 m projecting timber display window, 1.40 x 2.28 m front door, "
    "1.36 x 2.26 m rear yard entrance, compact open pickup counter with clear sightline into "
    "the workshop, side-lit stitching station under wide west window, and north-west leather "
    "cutting bench. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
