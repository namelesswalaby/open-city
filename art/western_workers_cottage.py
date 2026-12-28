"""Western road farm worker's cottage (7.0 x 6.5 m limewashed stone & timber-porch
saltbox cottage; pc-gemini-studio-003 Western road 5/12). Features an asymmetrical
catslide/saltbox slate roof sweeping down over the rear scullery, a brick end chimney,
compact 0.75 m front timber storm hood, hearth, scullery sink, and rear garden exit.

Run with:  python art/build.py western_workers_cottage

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 852 total (516 seen, 336 solid-colonly); GLB 54760 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [7.6, 7.49, 6.14] m.
  - previews: front and back Workbench renders inspected; saltbox roof, chimney and doors clean.
  - Wall footprint: 7.00 x 6.50 m (x: -3.50..+3.50, z: -3.25..+3.25), level floor y=0.00 m.
  - Overhangs: side eaves 0.20 m (<= 0.25 m); front storm porch hood 0.75 m (<= 1.00 m);
    rear catslide eave 0.24 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+1.25, 0.00, +3.25), 1.34 x 2.26 m, faces +z (roadside entry)
      REAR_DOOR centre (+1.25, 0.00, -3.25), 1.32 x 2.26 m, faces -z (rear garden/scullery)
  - Routes (0.70 x 1.80 m player):
      Straight 2.20 m+ open passage from DOOR to REAR_DOOR past west brick hearth and
      north-west scullery sink bench.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      HEARTH_SEAT_POS   = (-1.50, 0.00, +1.00), facing (-1, 0, 0)  # unbaked chair reserve
      SCULLERY_SINK_POS = (-1.65, 0.00, -1.85), facing (-1, 0, 0)
      TABLE_NOOK_POS    = (+2.10, 0.00, +0.20), facing (+1, 0, 0)  # unbaked table reserve
  - LIGHTS:
      (-0.60, 2.68, +1.10), (+1.40, 2.68, +1.10), (-0.60, 2.50, -1.60),
      (+1.25, 2.40, +3.65)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#d8d1c2",      # warm limewashed stone walls
    "footing": "#6b655c",     # rubble plinth base
    "brick": "#8c4a3b",       # terracotta-red end chimney & hearth
    "roof": "#42484f",        # dark slate saltbox roof
    "trim": "#3b4f59",        # muted slate-blue cottage doors & window frames
    "timber": "#7c5a39",      # rustic porch brackets & scullery counter top
    "counter": "#586862",     # painted scullery cabinet
    "floor": "#82786a",       # worn flagstone cottage floor
    "concrete": "#bfb8aa",    # stone sills & lintels
    "glass": "#25343c",       # small cottage casement windows
    "lamp": "#f6ecd0",        # warm cottage lights
}

oc.reset()
SHINY = ("glass", "roof", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_workers_cottage")

WX, WZ = 7.0, 6.5
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -3.50..+3.50, z: -3.25..+3.25
T = 0.30
EAVES_S = 3.10                                          # taller front eave
EAVES_N = 2.45                                          # lower rear catslide/saltbox eave
RIDGE_Z = 0.85                                          # ridge offset forward for saltbox profile
Y_RIDGE = 4.65

DOOR = (1.25, 1.34, 2.26)
REAR_DOOR = (1.25, 1.32, 2.26)

HEARTH_SEAT_POS = (-1.50, 0.00, 1.00)
SCULLERY_SINK_POS = (-1.65, 0.00, -1.85)
TABLE_NOOK_POS = (2.10, 0.00, 0.20)

LIGHTS = (
    (-0.60, 2.68, 1.10),
    (1.40, 2.68, 1.10),
    (-0.60, 2.50, -1.60),
    (1.25, 2.40, 3.65),
)

# --- 1. Plinth & flagstone floor.
b.box((0.0, -0.12, 0.0), (WX + 0.12, 0.24, WZ + 0.12), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Limewashed Stone Walls following the Saltbox Profile.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), (-1.55, 1.40, 0.90, 2.15)]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-1.55, 1.25, 1.00, 2.05)]
east_gaps = [(0.20, 1.30, 0.95, 2.15)]

b.wall("x", S - T / 2, W, E, EAVES_S, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES_N, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES_N, m["siding"], thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES_N, m["siding"], gaps=east_gaps, thick=T)
# Upper saltbox side gable triangles (from EAVES_N up to EAVES_S at front and Y_RIDGE at RIDGE_Z).
for sx in (-1, 1):
    xm = W + T / 2 if sx == -1 else E - T / 2
    b.slab([(xm - T / 2, S), (xm + T / 2, S), (xm + T / 2, RIDGE_Z), (xm - T / 2, RIDGE_Z)],
           EAVES_N, Y_RIDGE, m["siding"], solid=True,
           bottom_y=[EAVES_N, EAVES_N, EAVES_N, EAVES_N],
           top_y=[EAVES_S, EAVES_S, Y_RIDGE, Y_RIDGE])
    b.slab([(xm - T / 2, RIDGE_Z), (xm + T / 2, RIDGE_Z), (xm + T / 2, N), (xm - T / 2, N)],
           EAVES_N, Y_RIDGE, m["siding"], solid=True,
           bottom_y=[EAVES_N, EAVES_N, EAVES_N, EAVES_N],
           top_y=[Y_RIDGE, Y_RIDGE, EAVES_N + 0.02, EAVES_N + 0.02])

# Glazing, front storm porch hood (0.75 m <= 1.00 m) & open doors.
b.box((-1.55, 1.525, S - 0.15), (1.40, 1.25, 0.03), m["glass"])
b.box((-1.55, 1.525, S - 0.15), (0.04, 1.25, 0.05), m["trim"])
b.box((-1.55, 2.22, S + 0.015), (1.60, 0.14, 0.05), m["concrete"])
b.box((-1.55, 1.525, N + 0.15), (1.25, 1.05, 0.03), m["glass"])
b.box((E - 0.15, 1.55, 0.20), (0.03, 1.20, 1.30), m["glass"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.42, 1.12, S + 0.045), (0.78, 2.22, 0.045), m["trim"])
b.slab([(DOOR[0] - 0.88, S + 0.75), (DOOR[0] + 0.88, S + 0.75),
        (DOOR[0] + 0.88, S), (DOOR[0] - 0.88, S)],
       2.42, 2.74, m["roof"], solid=True,
       bottom_y=[2.42, 2.42, 2.66, 2.66], top_y=[2.50, 2.50, 2.74, 2.74])
for bx in (DOOR[0] - 0.76, DOOR[0] + 0.76):
    b.beam((bx, 2.02, S + 0.02), (bx, 2.44, S + 0.68), 0.06, 0.06, m["timber"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.40, 1.10, N - 0.045), (0.76, 2.18, 0.045), m["trim"])

# --- 3. Asymmetrical Catslide / Saltbox Slate Roof & West Brick Chimney.
RX = WX / 2 + 0.20
RZ_S, RZ_N = S + 0.22, N - 0.24
SLOPE_S = (Y_RIDGE - EAVES_S) / (S - RIDGE_Z)
SLOPE_N = (Y_RIDGE - EAVES_N) / (RIDGE_Z - N)
YS = Y_RIDGE - SLOPE_S * (RZ_S - RIDGE_Z)
YN = Y_RIDGE - SLOPE_N * (RIDGE_Z - RZ_N)
R_THICK = 0.09
b.slab([(-RX, RZ_S), (RX, RZ_S), (RX, RIDGE_Z), (-RX, RIDGE_Z)],
       YS, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[YS, YS, Y_RIDGE, Y_RIDGE], top_y=[YS + R_THICK, YS + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK])
b.slab([(-RX, RIDGE_Z), (RX, RIDGE_Z), (RX, RZ_N), (-RX, RZ_N)],
       YN, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_RIDGE, YN, YN], top_y=[Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, YN + R_THICK, YN + R_THICK])
b.box((0.0, Y_RIDGE + R_THICK + 0.02, RIDGE_Z), (2 * RX, 0.05, 0.18), m["concrete"])
# West gable brick chimney stack.
b.box((W - 0.12, 2.95, 0.85), (0.56, 5.90, 1.05), m["brick"], solid=True)

# --- 4. Interior: West Brick Hearth & North-West Scullery Bench.
b.box((-2.92, 1.25, 0.85), (0.56, 2.50, 1.30), m["brick"], solid=True)
b.box((-2.88, 0.43, -1.85), (0.62, 0.86, 1.95), m["counter"])
b.box((-2.88, 0.88, -1.85), (0.66, 0.04, 2.00), m["timber"])
b.hit((-2.88, 0.45, -1.85), (0.66, 0.90, 2.00))

# --- 5. Practical cottage lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.18, 0.07, 0.18), m["lamp"])

b.done(
    "Western road workers cottage: 7.0 x 6.5 m limewashed stone saltbox cottage with "
    "asymmetrical catslide slate roof, external west brick chimney, 0.75 m timber-bracketed "
    "front storm hood, 1.34 x 2.26 m front door, 1.32 x 2.26 m rear scullery door, brick "
    "hearth, and scullery sink bench. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
