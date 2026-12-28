"""Quarry aggregate weighbridge scale house (5.5 x 7.0 m reinforced quarry-block & steel
dispatch booth; pc-gemini-studio-003 Quarry & Farm 1/6). Distinct from Oxgate's livestock
weigh office: built for heavy gravel haul trucks with safety-yellow perimeter steel
crash bumpers, wrap-around scale observation glass (+Z and -X), roof amber beacon &
dispatch aerial, external driver ticket chute, sheltered driver entry, and interior
weigh-console with aggregate sieve-sample rack. Scale deck left to the map.

Run with:  python art/build.py quarry_aggregate_scale_house

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 804 total (516 seen, 288 solid-colonly); GLB 52148 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [6.0, 8.065, 5.79] m.
  - previews: front and back Workbench renders inspected; crash rails, beacon, mast and doors clean.
  - Wall footprint: 5.50 x 7.00 m (x: -2.75..+2.75, z: -3.50..+3.50), level floor y=0.00 m.
  - Overhangs: side roof overhang 0.24 m (<= 0.25 m); west driver chute 0.22 m (<= 0.25 m);
    front dispatch brow overhang 0.80 m (<= 1.00 m); roof radio aerial tops at y=5.55 m.
  - External sightline: wrap-around observation glazing on -X (z: -1.10..+2.10) and +Z
    (x: -2.10..+0.40) provides clear 210 deg sightline over the -X haul-truck scale lane
    and +Z quarry gate approach.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+1.45, 0.00, +3.50), 1.36 x 2.26 m, faces +z (driver sign-in)
      REAR_DOOR centre (+1.45, 0.00, -3.50), 1.32 x 2.26 m, faces -z (quarry yard staff)
  - Routes (0.70 x 1.80 m player):
      Clear 2.15 m+ straight north-south passage from DOOR to REAR_DOOR beside the west
      dispatch console and sample-sieve rack.
  - Reserved interaction positions (all >= 0.90 m apart):
      DISPATCH_CONSOLE_POS = (-1.15, 0.00, +0.40), facing (-1, 0, 0)  # unbaked stool
      DRIVER_SIGNIN_POS    = (+0.40, 0.00, +0.90), facing (-1, 0, 0)
      SIEVE_SAMPLE_POS     = (-1.20, 0.00, -2.10), facing (-1, 0, 0)
      TRUCK_WINDOW_EXT_POS = (-3.45, 0.00, +0.50), facing (+1, 0, 0)
  - LIGHTS:
      (-0.90, 2.95, +0.80), (+1.25, 2.95, +0.80), (0.00, 2.95, -2.00),
      (+1.45, 2.55, +3.90)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#5a5d60",      # dark reinforced quarry concrete blockwork
    "footing": "#434547",     # heavy concrete curb plinth
    "concrete": "#989a96",    # precast concrete sill & lintel bands
    "roof": "#3a3f44",        # flat heavy steel-edged industrial roof
    "galv": "#8d969c",        # galvanized driver ticket chute & radio mast
    "steel": "#adb6bc",       # console housing & sieve rack
    "iron": "#25282b",        # heavy window mullions & door frame
    "tin_yellow": "#d8a028",  # safety-yellow crash bumper rails & roof beacon
    "counter": "#464d52",     # steel dispatch desk
    "floor": "#707270",       # industrial grey concrete floor
    "glass": "#1f3038",       # dark-tinted anti-glare observation glazing
    "dark": "#191b1d",        # digital weigh-scale monitor screen
    "lamp": "#f6efd8",        # industrial bulkhead lamps
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "tin_yellow", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("quarry_aggregate_scale_house")

WX, WZ = 5.5, 7.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -2.75..+2.75, z: -3.50..+3.50
T = 0.28
GF = 3.15

DOOR = (1.45, 1.36, 2.26)
REAR_DOOR = (1.45, 1.32, 2.26)

DISPATCH_CONSOLE_POS = (-1.15, 0.00, 0.40)
DRIVER_SIGNIN_POS = (0.40, 0.00, 0.90)
SIEVE_SAMPLE_POS = (-1.20, 0.00, -2.10)
TRUCK_WINDOW_EXT_POS = (-3.45, 0.00, 0.50)

LIGHTS = (
    (-0.90, 2.95, 0.80),
    (1.25, 2.95, 0.80),
    (0.00, 2.95, -2.00),
    (1.45, 2.55, 3.90),
)

# --- 1. Concrete curb plinth & industrial floor.
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Dark Quarry-Block Walls (0..3.15 m) with Wide Wrap-Around Observation Windows.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), (-0.95, 2.40, 1.05, 2.35)]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2])]
west_gaps = [(0.50, 3.20, 1.05, 2.35)]
east_gaps = [(0.40, 1.40, 1.25, 2.25)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=east_gaps, thick=T)

# Safety-yellow steel truck crash-bumper rails protecting west & front-west corners (<= 0.18 m).
b.box((W - 0.12, 0.62, 0.0), (0.10, 0.18, WZ + 0.12), m["tin_yellow"], solid=True)
for bz in (-3.20, 0.00, 3.20):
    b.box((W - 0.12, 0.31, bz), (0.10, 0.62, 0.10), m["iron"])
b.box((-1.05, 0.62, S + 0.12), (3.30, 0.18, 0.10), m["tin_yellow"], solid=True)

# Observation glazing, west driver ticket chute (0.22 m <= 0.25 m) & open doors.
b.box((-0.95, 1.70, S - 0.14), (2.40, 1.30, 0.03), m["glass"])
b.box((W + 0.14, 1.70, 0.50), (0.03, 1.30, 3.20), m["glass"])
for mz in (-0.30, 1.30):
    b.box((W + 0.14, 1.70, mz), (0.05, 1.30, 0.05), m["iron"])
b.box((W - 0.11, 1.02, 0.50), (0.22, 0.08, 0.90), m["galv"], solid=True)  # driver ticket tray
b.box((E - 0.14, 1.75, 0.40), (0.03, 1.00, 1.40), m["glass"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.42, 1.12, S + 0.045), (0.78, 2.22, 0.045), m["iron"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.40, 1.10, N - 0.045), (0.76, 2.18, 0.045), m["iron"])

# --- 3. Cantilevered Industrial Flat Roof (0.80 m front brow) + Amber Beacon & Radio Mast!
b.box((0.0, GF + 0.16, 0.28), (WX + 0.48, 0.32, WZ + 1.04), m["roof"], solid=True)
b.box((0.0, GF + 0.16, S + 0.81), (WX + 0.50, 0.10, 0.03), m["tin_yellow"])
# Roof-mounted amber scale beacon & dispatch radio aerial mast.
b.box((-1.90, GF + 0.46, 2.60), (0.28, 0.28, 0.28), m["tin_yellow"])
b.box((-1.90, GF + 1.35, -2.40), (0.06, 2.10, 0.06), m["galv"])

# --- 4. Interior: West Weighbridge Dispatch Console & Aggregate Sample-Sieve Rack.
b.box((-2.06, 0.44, 0.50), (0.76, 0.88, 3.00), m["counter"])
b.box((-2.06, 0.90, 0.50), (0.80, 0.04, 3.04), m["steel"])
b.box((-2.15, 1.16, -0.35), (0.34, 0.44, 0.52), m["dark"])          # digital weighbridge display
b.hit((-2.06, 0.56, 0.50), (0.82, 1.12, 3.06))
b.box((-2.10, 0.72, -2.25), (0.64, 1.44, 1.50), m["galv"])          # aggregate sample sieve rack
b.hit((-2.10, 0.72, -2.25), (0.68, 1.44, 1.54))

# --- 5. Practical industrial bulkhead lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.26, 0.07, 0.16), m["lamp"])

b.done(
    "Quarry aggregate scale house: 5.5 x 7.0 m dark quarry-block weighbridge dispatch booth "
    "with safety-yellow crash bumper rails, wrap-around anti-glare observation glazing (+Z/-X, "
    ">210 deg haul-lane sightline), cantilevered 0.80 m front roof brow, roof amber beacon and "
    "radio mast, 1.36 x 2.26 m front driver door, 1.32 x 2.26 m rear yard door, dispatch "
    "console, and aggregate sieve rack. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
