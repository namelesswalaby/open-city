"""Western road mid-century rural ranch home (13.0 x 8.0 m low-slung single-storey brick
wainscot & horizontal cedar-siding home with integrated east carport; pc-gemini-studio-003
Western road 3/12). Features a sweeping low-pitched roof, wide front picture window,
open living/kitchen interior with brick fireplace, rear patio slider, and sheltered
carport side entry.

Run with:  python art/build.py western_ranch_home

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1080 total (636 seen, 444 solid-colonly); GLB 66684 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [13.44, 8.7, 5.14] m.
  - previews: front and back Workbench renders inspected; carport, picture window and doors clean.
  - Wall footprint: 13.00 x 8.00 m overall (enclosed house x: -6.50..+2.60, z: -4.00..+4.00;
    open drive-through carport x: +2.60..+6.50, clear width 3.60 m), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front/rear eaves 0.35 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR         centre (-0.40, 0.00, +4.00), 1.44 x 2.30 m, faces +z (front road entry)
      PATIO_DOOR   centre (-2.60, 0.00, -4.00), 1.80 x 2.30 m, faces -z (rear garden patio)
      CARPORT_DOOR centre (+2.60, 0.00, -1.20), 1.36 x 2.26 m, faces +x (from carport)
  - Routes (0.70 x 1.80 m player):
      2.60 m+ open living/dining/kitchen flow connecting DOOR, PATIO_DOOR and CARPORT_DOOR;
      3.60 m wide unobstructed drive-through east carport bay.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      PICTURE_LOUNGE_POS = (-3.80, 0.00, +1.80), facing (0, 0, +1)  # unbaked sofa reserve
      HEARTH_SEAT_POS    = (-4.40, 0.00, -0.40), facing (-1, 0, 0)  # unbaked armchair
      KITCHEN_BAR_POS    = (+0.20, 0.00, -1.20), facing (+1, 0, 0)
      CARPORT_DROP_POS   = (+3.50, 0.00, -1.20), facing (-1, 0, 0)
  - LIGHTS:
      (-3.60, 2.74, +1.40), (-0.40, 2.74, +1.40), (-2.60, 2.74, -1.80),
      (+0.60, 2.74, -1.80), (+4.50, 2.74, +0.00)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#c2a886",      # warm horizontal cedar/tan ranch siding
    "brick": "#8d4e3d",       # mid-century ranch brick wainscot & hearth
    "footing": "#6b655e",     # concrete slab base
    "concrete": "#b9b3a7",    # carport drive pad & window sills
    "roof": "#494744",        # low-pitched brown-charcoal shingle roof
    "trim": "#e0dbd0",        # crisp cream ranch fascia & window frames
    "timber": "#7f5b3a",      # walnut kitchen cabinets & carport posts
    "floor": "#947a5b",       # warm oak strip flooring
    "counter": "#5b645c",     # peninsula kitchen counter
    "glass": "#24353e",       # wide front picture window & patio glazing
    "lamp": "#f6ecd2",        # interior & carport ceiling fixtures
}

oc.reset()
SHINY = ("glass", "roof", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_ranch_home")

WX, WZ = 13.0, 8.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.50..+6.50, z: -4.00..+4.00
HXE = 2.60                                              # house ends at +2.60, carport +2.60..+6.50
T = 0.28
BRICK_H = 0.95
GF = 2.85
EAVES = 3.00
RISE = 1.15
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 4.15 m (ridge along X)

DOOR = (-0.40, 1.44, 2.30)
PATIO_DOOR = (-2.60, 1.80, 2.30)
CARPORT_DOOR = (-1.20, 1.36, 2.26)

PICTURE_LOUNGE_POS = (-3.80, 0.00, 1.80)
HEARTH_SEAT_POS = (-4.40, 0.00, -0.40)
KITCHEN_BAR_POS = (0.20, 0.00, -1.20)
CARPORT_DROP_POS = (3.50, 0.00, -1.20)

LIGHTS = (
    (-3.60, 2.74, 1.40),
    (-0.40, 2.74, 1.40),
    (-2.60, 2.74, -1.80),
    (0.60, 2.74, -1.80),
    (4.50, 2.74, 0.00),
)

def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

# --- 1. Concrete foundation slab, oak house floor & concrete carport drive pad.
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box(((HXE + E) / 2, 0.002, 0.0), (E - HXE, 0.004, WZ), m["concrete"])

# --- 2. House Walls (x: -6.50..+2.60): Brick wainscot (0..0.95 m) + cedar siding (0.95..3.00 m).
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), (-3.80, 3.40, 0.75, 2.25)]
back_gaps = [(PATIO_DOOR[0], PATIO_DOOR[1], 0.0, PATIO_DOOR[2]), (0.80, 1.80, 1.00, 2.25)]
west_gaps = [(1.60, 1.50, 0.95, 2.25)]
east_house_gaps = [(CARPORT_DOOR[0], CARPORT_DOOR[1], 0.0, CARPORT_DOOR[2])]

for y0, y1, mat in ((0.0, BRICK_H, m["brick"]), (BRICK_H, EAVES, m["siding"])):
    b.wall("x", S - T / 2, W, HXE, y1, mat, gaps=_clip_gaps(front_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("x", N + T / 2, W, HXE, y1, mat, gaps=_clip_gaps(back_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", W + T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(west_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", HXE - T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(east_house_gaps, y0, y1), thick=T, bottom=y0)

# Open east carport support posts (x = +6.36, clear 3.60 m drive-through span!).
for pz in (-3.82, 0.00, 3.82):
    b.box((E - 0.14, EAVES / 2, pz), (0.16, EAVES, 0.16), m["timber"], solid=True)
# Continuous ceiling soffit across house & carport.
b.box((0.0, GF + 0.08, 0.0), (WX - 0.12, 0.16, WZ - 0.12), m["trim"], solid=True)

# Picture window & other glazing.
b.box((-3.80, 1.50, S - 0.14), (3.40, 1.50, 0.03), m["glass"])
for mx in (-4.80, -2.80):
    b.box((mx, 1.50, S - 0.14), (0.05, 1.50, 0.06), m["trim"])
b.box((-3.80, 0.72, S - 0.02), (3.56, 0.07, 0.20), m["concrete"])
b.box((0.80, 1.625, N + 0.14), (1.80, 1.25, 0.03), m["glass"])
b.box((W + 0.14, 1.60, 1.60), (0.03, 1.30, 1.50), m["glass"])
# Open front door leaf parked east.
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.13, S + 0.045), (0.80, 2.24, 0.045), m["timber"])

# --- 3. Low-Pitched Sweeping Ranch Roof (ridge="x") & Wide Brick Chimney.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.35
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
b.box((-5.75, 3.85, -0.40), (0.80, 2.10, 1.40), m["brick"], solid=True)

# --- 4. Interior: West Brick Hearth & East Kitchen Peninsula (clear 2.60 m+ flow).
b.box((-5.85, 1.42, -0.40), (0.66, 2.84, 1.60), m["brick"], solid=True)
b.box((1.00, 0.44, -3.36), (2.50, 0.88, 0.62), m["timber"])        # north kitchen wall run
b.box((1.00, 0.90, -3.36), (2.54, 0.04, 0.66), m["concrete"])
b.hit((1.00, 0.46, -3.36), (2.54, 0.92, 0.66))
b.box((1.30, 0.44, 0.65), (1.90, 0.88, 0.68), m["counter"])        # kitchen peninsula
b.box((1.30, 0.90, 0.65), (1.94, 0.04, 0.72), m["concrete"])
b.hit((1.30, 0.46, 0.65), (1.94, 0.92, 0.72))

# --- 5. Practical ceiling lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.20, 0.06, 0.20), m["lamp"])

b.done(
    "Western road ranch home: 13.0 x 8.0 m low-slung single-storey brick-wainscot and cedar "
    "ranch home with integrated 3.60 m drive-through east carport, wide front picture window, "
    "1.44 x 2.30 m front door, 1.80 x 2.30 m rear patio door, 1.36 x 2.26 m carport side "
    "door, brick hearth, and kitchen peninsula. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
