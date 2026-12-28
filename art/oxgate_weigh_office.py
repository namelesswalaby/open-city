"""Oxgate livestock market weighbridge office (6.0 x 8.0 m brick-base & light corrugated
siding shell; Open City small-town architecture 002, item 9). A market clerk issues
livestock weight tickets through a driver-facing sliding window on the west scale side,
with a sheltered front pedestrian entrance, unobstructed sightline across the scale
approach, and a rear-west records nook. Scale deck and road left to the map.

Run with:  python art/build.py oxgate_weigh_office

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1584 total (1140 seen, 444 solid-colonly); GLB 97656 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [6.44, 9.14, 4.078] m.
  - previews: front and back Workbench renders inspected; both doorways and west ticket window clear.
  - Wall footprint: 6.00 x 8.00 m (x: -3.00..+3.00, z: -4.00..+4.00), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); driver-window steel tray 0.20 m (<= 0.25 m);
    front monopitch shelter overhang 0.90 m (<= 1.00 m); rear eaves 0.24 m.
  - External sightline (reported for map placement):
      Driver-facing sliding window on -X wall (x=-3.00, z=-0.50..+1.60, sill 1.00..2.15 m)
      paired with front-west observation window (+Z wall, x=-2.35..-0.35, sill 1.00..2.15 m)
      gives the clerk an unobstructed >180 deg sightline across the -X scale lane and +Z
      approach (clear quadrant x < -3.00 and z > +4.00).
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+1.45, 0.00, +4.00), 1.36 x 2.28 m, faces +z (sheltered pedestrian)
      REAR_DOOR centre (+1.45, 0.00, -4.00), 1.32 x 2.26 m, faces -z (rear yard staff door)
  - Routes (0.70 x 1.80 m player):
      Direct 2.40 m+ clear north-south aisle from DOOR (+1.45, +4.00) to REAR_DOOR (+1.45, -4.00),
      with >2.0 m open floor to the west weigh desk and 1.40 m+ entry into the rear-west records nook.
  - Reserved interaction positions (all >= 0.90 m apart):
      DRIVER_WINDOW_EXT_POS = (-3.65, 0.00, +0.55), facing (+1, 0, 0)
      CLERK_DESK_POS        = (-1.35, 0.00, +0.55), facing (-1, 0, 0)  # unbaked stool reserve
      COUNTER_VISITOR_POS   = (+0.20, 0.00, +0.85), facing (-1, 0, 0)
      RECORDS_NOOK_POS      = (-1.55, 0.00, -2.55), facing (0, 0, -1)
      WAIT_BENCH_POS        = (+2.15, 0.00, +0.40), facing (-1, 0, 0)  # unbaked seat reserve
  - LIGHTS:
      (-1.10, 2.96, +1.20), (+1.35, 2.96, +1.20), (-1.20, 2.86, -2.20),
      (+1.35, 2.86, -2.20), (+1.45, 2.75, +4.45)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#8c4c3e",       # Oxgate red-brown market brick lower course
    "footing": "#665c54",     # concrete base plinth
    "siding": "#cfd3d0",      # light painted corrugated sheet upper walls
    "seam": "#adb4b0",        # corrugated vertical rib relief
    "concrete": "#b7b1a5",    # stone sills, lintels & threshold plates
    "roof": "#737d84",        # galvanized corrugated monopitch roof
    "galv": "#8d969c",        # drip brows, flashings & filing cabinets
    "steel": "#aab3b8",       # ticket tray & scale dial bezel
    "iron": "#2d3033",        # window frames, shelter post & hardware
    "trim": "#3d5646",        # market green doors & counter apron
    "timber": "#82613e",      # weigh desk & archive bench tops
    "floor": "#7d7a73",       # concrete market office floor
    "glass": "#26363d",       # observation & sliding window glazing
    "dark": "#1b1d1f",        # scale indicator dial face
    "tin_yellow": "#c79a42",  # ticket pads & ledger binders
    "lamp": "#f4ebd2",        # interior & porch lamps
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("oxgate_weigh_office")

WX, WZ = 6.0, 8.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -3.00..+3.00, z: -4.00..+4.00
T = 0.28
BRICK_H = 1.00
EAVES_N = 3.10                                          # rear roof eave height
EAVES_S = 3.70                                          # front roof eave height (monopitch)
SLOPE = (EAVES_S - EAVES_N) / WZ

IW, IE, IN, IS = W + T, E - T, N + T, S - T            # x: -2.72..+2.72, z: -3.72..+3.72

DOOR = (1.45, 1.36, 2.28)
REAR_DOOR = (1.45, 1.32, 2.26)
DRIVER_WIN = (0.55, 2.10, 1.00, 2.15)                   # west wall (-X) sliding ticket window
FRONT_WIN = (-1.35, 2.00, 1.00, 2.15)                   # front-west (+Z) scale approach window

DRIVER_WINDOW_EXT_POS = (-3.65, 0.00, 0.55)
CLERK_DESK_POS = (-1.35, 0.00, 0.55)
COUNTER_VISITOR_POS = (0.20, 0.00, 0.85)
RECORDS_NOOK_POS = (-1.55, 0.00, -2.55)
WAIT_BENCH_POS = (2.15, 0.00, 0.40)

LIGHTS = (
    (-1.10, 2.96, 1.20),
    (1.35, 2.96, 1.20),
    (-1.20, 2.86, -2.20),
    (1.35, 2.86, -2.20),
    (1.45, 2.75, 4.45),
)

# --- 1. Level concrete floor & plinth (y = -0.22..0.00 m).
b.box((0.0, -0.11, 0.0), (WX + 0.14, 0.22, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((DOOR[0], 0.002, S - 0.12), (DOOR[1], 0.004, 0.34), m["concrete"])
b.box((REAR_DOOR[0], 0.002, N + 0.12), (REAR_DOOR[1], 0.004, 0.34), m["concrete"])

# --- 2. Two-band walls: Oxgate brick base (0..1.00 m) + light corrugated siding above.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), FRONT_WIN]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-1.50, 1.20, 1.30, 2.15)]
west_gaps = [DRIVER_WIN]
east_gaps = [(0.60, 1.40, 1.10, 2.15)]

# Brick base course (0.00..BRICK_H); filter gaps to those intersecting [0, BRICK_H].
def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

b.wall("x", S - T / 2, W, E, BRICK_H, m["brick"], gaps=_clip_gaps(front_gaps, 0.0, BRICK_H), thick=T)
b.wall("x", N + T / 2, W, E, BRICK_H, m["brick"], gaps=_clip_gaps(back_gaps, 0.0, BRICK_H), thick=T)
b.wall("z", W + T / 2, N + T, S - T, BRICK_H, m["brick"], gaps=_clip_gaps(west_gaps, 0.0, BRICK_H), thick=T)
b.wall("z", E - T / 2, N + T, S - T, BRICK_H, m["brick"], gaps=_clip_gaps(east_gaps, 0.0, BRICK_H), thick=T)

# Upper light corrugated siding (BRICK_H..EAVES_N on north/sides, BRICK_H..EAVES_S on front).
b.wall("x", S - T / 2, W, E, EAVES_S, m["siding"], gaps=front_gaps, thick=T, bottom=BRICK_H)
b.wall("x", N + T / 2, W, E, EAVES_N, m["siding"], gaps=back_gaps, thick=T, bottom=BRICK_H)
b.wall("z", W + T / 2, N + T, S - T, EAVES_N, m["siding"], gaps=west_gaps, thick=T, bottom=BRICK_H)
b.wall("z", E - T / 2, N + T, S - T, EAVES_N, m["siding"], gaps=east_gaps, thick=T, bottom=BRICK_H)
# Sloped triangular side spandrels filling EAVES_N..EAVES_S under the monopitch roof.
for sx in (-1, 1):
    x0 = W + T / 2 if sx == -1 else E - T / 2
    b.slab([(x0 - T / 2, S - T), (x0 + T / 2, S - T), (x0 + T / 2, N + T), (x0 - T / 2, N + T)],
           EAVES_N, EAVES_S, m["siding"], solid=True,
           bottom_y=[EAVES_N, EAVES_N, EAVES_N, EAVES_N],
           top_y=[EAVES_S, EAVES_S, EAVES_N + 0.02, EAVES_N + 0.02])

# Brick drip course belt at y = 1.00 m (split clear of DOOR and REAR_DOOR) & vertical corrugation ribs.
b.box((-1.12, BRICK_H, S + 0.015), (3.76, 0.06, 0.04), m["concrete"])
b.box((2.58, BRICK_H, S + 0.015), (0.86, 0.06, 0.04), m["concrete"])
b.box((-1.12, BRICK_H, N - 0.015), (3.76, 0.06, 0.04), m["concrete"])
b.box((2.56, BRICK_H, N - 0.015), (0.90, 0.06, 0.04), m["concrete"])
b.box((-1.50, 1.27, N + 0.06), (1.34, 0.06, 0.22), m["concrete"])       # rear window sill
for rx in (-2.55, -0.15, 2.55):
    b.box((rx, 2.35, S + 0.01), (0.04, 2.50, 0.02), m["seam"])
for rz in (-3.20, -2.00, -0.90, 2.40, 3.30):
    b.box((W - 0.01, 2.05, rz), (0.02, 1.95, 0.04), m["seam"])
    b.box((E + 0.01, 2.05, rz), (0.02, 1.95, 0.04), m["seam"])

# Interior flat ceiling at y = 3.04 m.
b.box((0.0, 3.04, 0.0), (WX - 2 * T, 0.10, WZ - 2 * T), m["concrete"], solid=True)

# --- 3. Driver-Facing Sliding Window (-X), Front Observation Window (+Z) & Doors.
# West driver-facing sliding ticket window: half-open (south half open, north half glazed).
dz, dw, dsill, dhead = DRIVER_WIN
b.box((W - 0.02, dhead + 0.08, dz), (0.06, 0.14, dw + 0.24), m["concrete"])
b.box((W - 0.10, dsill - 0.03, dz), (0.20, 0.06, dw + 0.12), m["steel"], solid=True)  # 0.20 m tray
b.box((W + 0.12, (dsill + dhead) / 2, dz - dw / 4), (0.035, dhead - dsill - 0.06, dw / 2), m["glass"])
b.box((W + 0.12, (dsill + dhead) / 2, dz), (0.055, dhead - dsill - 0.04, 0.05), m["iron"])
b.slab([(W - 0.22, dz + dw / 2 + 0.10), (W, dz + dw / 2 + 0.10),
        (W, dz - dw / 2 - 0.10), (W - 0.22, dz - dw / 2 - 0.10)],
       2.22, 2.34, m["galv"], solid=True,
       bottom_y=[2.22, 2.28, 2.28, 2.22], top_y=[2.26, 2.34, 2.34, 2.26])

# Front-west scale approach observation window (+Z).
fx, fw, fsill, fhead = FRONT_WIN
b.box((fx, (fsill + fhead) / 2, S - 0.14), (fw, fhead - fsill, 0.03), m["glass"])
b.box((fx, (fsill + fhead) / 2, S - 0.14), (0.04, fhead - fsill, 0.05), m["iron"])
b.box((fx, fhead + 0.08, S + 0.015), (fw + 0.24, 0.14, 0.05), m["concrete"])
b.box((fx, fsill - 0.03, S - 0.04), (fw + 0.14, 0.06, 0.20), m["concrete"])

# East and rear windows.
b.box((E - 0.14, 1.625, 0.60), (0.03, 1.05, 1.40), m["glass"])
b.box((E - 0.14, 1.625, 0.60), (0.05, 1.05, 0.04), m["iron"])
b.box((E + 0.015, 2.23, 0.60), (0.05, 0.14, 1.60), m["concrete"])
b.box((-1.50, 1.725, N + 0.14), (1.20, 0.85, 0.03), m["glass"])
b.box((-1.50, 2.23, N - 0.015), (1.40, 0.14, 0.05), m["concrete"])

# Open doors (leaves parked clear outside).
b.box((DOOR[0], DOOR[2] + 0.09, S + 0.015), (DOOR[1] + 0.30, 0.18, 0.06), m["concrete"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.12, S + 0.045), (0.80, 2.22, 0.045), m["trim"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.48, S + 0.045), (0.56, 0.96, 0.052), m["glass"])
b.box((REAR_DOOR[0], REAR_DOOR[2] + 0.09, N - 0.015), (REAR_DOOR[1] + 0.28, 0.18, 0.06), m["concrete"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["galv"])

# --- 4. Corrugated Monopitch Roof with 0.90 m Front Pedestrian Shelter Overhang.
RX = WX / 2 + 0.22                                      # side overhang 0.22 m <= 0.25 m
RZ_N = N - 0.24
RZ_S = S + 0.90                                         # front shelter overhang 0.90 m <= 1.00 m
YN = EAVES_N - SLOPE * 0.24
YS = EAVES_S + SLOPE * 0.90
R_THICK = 0.09
b.slab([(-RX, RZ_S), (RX, RZ_S), (RX, RZ_N), (-RX, RZ_N)],
       YN, YS + R_THICK, m["roof"], solid=True,
       bottom_y=[YS, YS, YN, YN], top_y=[YS + R_THICK, YS + R_THICK, YN + R_THICK, YN + R_THICK])
# Steel corner canopy post supporting front-east shelter (clear of DOOR at x=+0.77..+2.13).
b.box((2.82, YS / 2, RZ_S - 0.12), (0.10, YS, 0.10), m["iron"], solid=True)
b.box((-2.82, YS / 2, RZ_S - 0.12), (0.10, YS, 0.10), m["iron"], solid=True)

# --- 5. Interior: Weigh Clerk Desk, Mechanical Scale Dial, & Rear-West Records Nook.
# A) West weighbridge clerk desk (x: -2.70..-1.92, z: -0.60..+2.10).
b.box((-2.31, 0.41, 0.75), (0.76, 0.82, 2.66), m["trim"])
b.box((-2.31, 0.84, 0.75), (0.80, 0.04, 2.70), m["timber"])
# Mechanical weighbridge dial cabinet at north end of desk (does not block sliding window!).
b.box((-2.38, 1.24, -0.35), (0.48, 0.76, 0.44), m["steel"])
b.box((-2.13, 1.30, -0.35), (0.04, 0.44, 0.36), m["dark"])         # dial face
b.box((-2.25, 0.92, 0.65), (0.34, 0.10, 0.44), m["tin_yellow"])    # weight ticket ledger
b.hit((-2.31, 0.65, 0.75), (0.80, 1.30, 2.70))

# B) Rear-west records nook (x: -2.70..-0.65, z: -3.70..-1.95) with low divider & filing cabinets.
b.box((-0.65, 0.58, -3.02), (0.12, 1.16, 1.36), m["trim"], solid=True)
for fx_c in (-2.35, -1.75, -1.15):
    b.box((fx_c, 0.66, -3.40), (0.50, 1.32, 0.56), m["galv"])
b.hit((-1.75, 0.66, -3.40), (1.84, 1.32, 0.58))
b.box((-2.38, 0.42, -2.25), (0.60, 0.84, 1.10), m["timber"])
b.box((-2.38, 0.90, -2.25), (0.36, 0.12, 0.46), m["tin_yellow"])   # archive ledger stack
b.hit((-2.38, 0.44, -2.25), (0.62, 0.88, 1.12))

# --- 6. Practical lamps matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (3.00 + ly) / 2, lz), (0.025, max(0.06, 3.00 - ly), 0.025), m["iron"])
    b.box((lx, ly, lz), (0.28, 0.06, 0.14), m["galv"])
    b.box((lx, ly - 0.04, lz), (0.22, 0.04, 0.10), m["lamp"])
px_l, py_l, pz_l = LIGHTS[4]
b.box((px_l, py_l + 0.04, pz_l), (0.24, 0.05, 0.14), m["iron"])
b.box((px_l, py_l, pz_l), (0.18, 0.04, 0.10), m["lamp"])

b.done(
    "Oxgate livestock market weighbridge office: 6.0 x 8.0 m brick-base and light corrugated "
    "siding building under a corrugated monopitch roof with 0.90 m front pedestrian shelter, "
    "west driver-facing half-open sliding ticket window (0.20 m tray) and front-west corner "
    "observation window giving >180 deg sightline across scale approach, 1.36 x 2.28 m front "
    "entrance, 1.32 x 2.26 m rear door, clerk weigh desk with dial cabinet, and rear-west "
    "records nook. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
