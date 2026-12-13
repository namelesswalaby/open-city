"""Damhead upscale U-shaped glass courtyard home (12.0 x 10.0 m modernist stone & glazed
pavilion on a 1.50 m hillside skirt; pc-gemini-studio-003 Damhead 2/8). Wraps a sheltered
open-sky stone courtyard facing the reservoir (+Z) with floor-to-ceiling glazing, a flat
cantilevered zinc roof, solid stone outer flank walls, west living wing, and east kitchen
studio.

Run with:  python art/build.py damhead_glass_courtyard_home

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1668 total (1032 seen, 636 solid-colonly); GLB 98940 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [12.48, 11.16, 5.01] m.
  - previews: front and back Workbench renders inspected; U-courtyard, sliders and rear door clear.
  - Wall footprint: 12.00 x 10.00 m U-plan (x: -6.00..+6.00, z: -5.00..+5.00) on 1.50 m
    foundation skirt (y: -1.50..0.00 m); open-sky courtyard x: -2.40..+2.40, z: +0.60..+5.00.
  - Overhangs: roof fascia projects 0.24 m on sides (<= 0.25 m) and 0.40 m front/back.
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      REAR_DOOR       centre (0.00, 0.00, -5.00), 1.50 x 2.35 m, faces -z (street arrival)
      COURT_DOOR      centre (0.00, 0.00, +0.60), 2.40 x 2.40 m, faces +z (gallery to court)
      EAST_COURT_DOOR centre (+2.40, 0.00, +2.80), 1.44 x 2.35 m, faces -x (studio to court)
      COURT_FRONT     open 4.80 m reservoir-view terrace opening at z=+5.00
  - Routes (0.70 x 1.80 m player):
      Axial sightline & 2.40 m clear passage from REAR_DOOR through gallery and COURT_DOOR
      into the courtyard; >2.0 m open flow into west living wing and east kitchen studio.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      COURT_BENCH_POS   = (-1.45, 0.00, +3.10), facing (+1, 0, 0)  # unbaked courtyard seat
      LIVING_LOUNGE_POS = (-4.15, 0.00, +1.80), facing (+1, 0, 0)  # unbaked lounge reserve
      KITCHEN_BAR_POS   = (+4.10, 0.00, +0.40), facing (+1, 0, 0)
      GALLERY_ENTRY_POS = (0.00, 0.00, -2.40), facing (0, 0, +1)
  - LIGHTS:
      (0.00, 2.98, -2.40), (-4.15, 2.98, +1.60), (+4.15, 2.98, +1.60),
      (-4.15, 2.98, -2.40), (+4.15, 2.98, -2.40), (0.00, 2.55, -5.30)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#a39c8f",      # pale dressed limestone flank walls
    "footing": "#6b655b",     # 1.50 m hillside stone skirt
    "concrete": "#c4bdb0",    # crisp concrete coping & courtyard pavers
    "roof": "#33383d",        # dark standing-seam zinc flat fascia roof
    "trim": "#2a2e31",        # slim bronze-black curtain-wall mullions
    "timber": "#8a6542",      # warm oak interior ceiling & kitchen cabinetry
    "floor": "#9f998d",       # honed pale stone floor
    "glass": "#22343d",       # floor-to-ceiling courtyard & view glazing
    "seam": "#636b5e",        # low courtyard mossy-stone planter curb
    "tin_green": "#4a6649",   # courtyard architectural shrubs
    "counter": "#444a4b",     # honed slate kitchen counter & hearth
    "lamp": "#f7edd6",        # recessed architectural lights
}

oc.reset()
SHINY = ("glass", "roof", "trim", "lamp")
m = {role: oc.mat(role, c, rough=0.35 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_glass_courtyard_home")

WX, WZ = 12.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.00..+6.00, z: -5.00..+5.00
T = 0.30
GF = 3.15
CXW, CXE, CZ = -2.40, 2.40, 0.60                        # courtyard bounds x:-2.40..+2.40, z:+0.60..+5.00

REAR_DOOR = (0.00, 1.50, 2.35)
COURT_DOOR = (0.00, 2.40, 2.40)
EAST_COURT_DOOR = (2.80, 1.44, 2.35)

COURT_BENCH_POS = (-1.45, 0.00, 3.10)
LIVING_LOUNGE_POS = (-4.15, 0.00, 1.80)
KITCHEN_BAR_POS = (4.10, 0.00, 0.40)
GALLERY_ENTRY_POS = (0.00, 0.00, -2.40)

LIGHTS = (
    (0.00, 2.98, -2.40),
    (-4.15, 2.98, 1.60),
    (4.15, 2.98, 1.60),
    (-4.15, 2.98, -2.40),
    (4.15, 2.98, -2.40),
    (0.00, 2.55, -5.30),
)

# --- 1. Continuous 1.50 m foundation skirt & courtyard/interior stone deck.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, 0.002, 2.80), (4.76, 0.004, 4.36), m["concrete"])     # lighter courtyard paving

# --- 2. U-Shaped Perimeter Walls (solid stone flanks, glazed front & courtyard walls).
# Rear (-Z) solid stone wall with arrival door and two slim high strip windows.
b.wall("x", N + T / 2, W, E, GF, m["siding"],
       gaps=[(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]),
             (-3.90, 2.20, 1.65, 2.55), (3.90, 2.20, 1.65, 2.55)], thick=T)
# Outer West & East solid stone privacy walls.
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=[(-2.20, 1.80, 1.25, 2.55)], thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=[(-2.20, 1.80, 1.25, 2.55)], thick=T)

# Front (+Z) ends of the two wings: floor-to-ceiling reservoir-view glazing!
b.wall("x", S - T / 2, W, CXW, GF, m["siding"], gaps=[(-4.20, 2.60, 0.30, 2.65)], thick=T)
b.wall("x", S - T / 2, CXE, E, GF, m["siding"], gaps=[(4.20, 2.60, 0.30, 2.65)], thick=T)

# Inner U-Courtyard walls (glazed curtain walls with wide open doors!).
b.wall("x", CZ - T / 2, CXW, CXE, GF, m["siding"],
       gaps=[(COURT_DOOR[0], COURT_DOOR[1], 0.0, COURT_DOOR[2]),
             (-1.75, 0.90, 0.25, 2.55), (1.75, 0.90, 0.25, 2.55)], thick=T)
b.wall("z", CXW - T / 2, CZ, S - T, GF, m["siding"], gaps=[(2.80, 3.20, 0.25, 2.55)], thick=T)
b.wall("z", CXE + T / 2, CZ, S - T, GF, m["siding"],
       gaps=[(EAST_COURT_DOOR[0], EAST_COURT_DOOR[1], 0.0, EAST_COURT_DOOR[2]),
             (1.30, 1.00, 0.25, 2.55)], thick=T)

# Glazing panels & slim bronze mullions (zero glass across open doors!).
for gx in (-4.20, 4.20):
    b.box((gx, 1.475, S - 0.15), (2.60, 2.35, 0.035), m["glass"])
    b.box((gx, 1.475, S - 0.15), (0.05, 2.35, 0.06), m["trim"])
b.box((CXW - 0.15, 1.40, 2.80), (0.035, 2.30, 3.20), m["glass"])
for mz in (1.90, 3.70):
    b.box((CXW - 0.15, 1.40, mz), (0.06, 2.30, 0.05), m["trim"])
b.box((CXE + 0.15, 1.40, 1.30), (0.035, 2.30, 1.00), m["glass"])
for gx in (-1.75, 1.75):
    b.box((gx, 1.40, CZ - 0.15), (0.90, 2.30, 0.035), m["glass"])
for gx in (-3.90, 3.90):
    b.box((gx, 2.10, N + 0.15), (2.20, 0.90, 0.035), m["glass"])
b.box((W + 0.15, 1.90, -2.20), (0.035, 1.30, 1.80), m["glass"])
b.box((E - 0.15, 1.90, -2.20), (0.035, 1.30, 1.80), m["glass"])
# Open rear cedar door leaf & sleek cantilevered arrival canopy.
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.45, 1.15, N - 0.045), (0.84, 2.28, 0.045), m["timber"])
b.box((0.0, 2.58, N - 0.38), (2.40, 0.10, 0.76), m["roof"], solid=True)

# --- 3. U-Shaped Flat Cantilevered Dark-Zinc Roof (leaves central courtyard open to the sky!).
# Rear bar roof (x: -6.24..+6.24, z: -5.40..+0.80).
b.box((0.0, GF + 0.18, -2.30), (WX + 0.48, 0.36, 6.20), m["roof"], solid=True,
      faces={"bottom": m["timber"]})
# West wing roof (x: -6.24..-2.20, z: +0.80..+5.40).
b.box((-4.22, GF + 0.18, 3.10), (4.04, 0.36, 4.60), m["roof"], solid=True,
      faces={"bottom": m["timber"]})
# East wing roof (x: +2.20..+6.24, z: +0.80..+5.40).
b.box((4.22, GF + 0.18, 3.10), (4.04, 0.36, 4.60), m["roof"], solid=True,
      faces={"bottom": m["timber"]})
# Light cedar pergola slats spanning high across the front edge of the courtyard (z: +4.55..+5.25).
for pz in (4.65, 4.90, 5.15):
    b.box((0.0, GF + 0.10, pz), (4.40, 0.14, 0.08), m["timber"])

# --- 4. Courtyard Planter & Interior Fixtures (clear 1.60 m+ circulation everywhere).
# Low offset stone planter in courtyard north-west (x: +0.40..+1.80, z: +3.35..+4.35; 2.40 m clear west!).
b.box((1.10, 0.22, 3.85), (1.36, 0.44, 0.96), m["seam"], solid=True)
b.box((1.10, 0.56, 3.85), (1.06, 0.34, 0.68), m["tin_green"])

# West living wing stone hearth along outer west wall (x: -5.68..-5.12, z: +0.60..+2.60).
b.box((-5.40, 0.24, 1.60), (0.56, 0.48, 2.00), m["counter"], solid=True)
b.box((-5.52, 1.55, 1.60), (0.34, 2.20, 1.00), m["siding"], solid=True)

# East kitchen studio counter run along outer east wall (x: +5.04..+5.68, z: -0.60..+2.80).
b.box((5.36, 0.44, 1.10), (0.62, 0.88, 3.36), m["timber"])
b.box((5.36, 0.90, 1.10), (0.66, 0.05, 3.40), m["counter"])
b.hit((5.36, 0.46, 1.10), (0.66, 0.92, 3.40))

# --- 5. Practical recessed lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.22, 0.04, 0.22), m["trim"])
    b.box((lx, ly, lz), (0.14, 0.04, 0.14), m["lamp"])

b.done(
    "Damhead glass courtyard home: 12.0 x 10.0 m modernist U-shaped stone and glass pavilion "
    "on a 1.50 m hillside skirt, wrapping a sheltered open-sky courtyard facing the reservoir "
    "(+Z) under a flat dark-zinc roof with cedar pergola, 1.50 x 2.35 m rear arrival door, "
    "2.40 x 2.40 m courtyard slider, 1.44 x 2.35 m east studio slider, west hearth, and east "
    "kitchen run. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
