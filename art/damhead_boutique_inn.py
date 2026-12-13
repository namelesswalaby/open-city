"""Damhead upscale boutique inn (14.0 x 10.0 m dressed upland stone & slate-dormer hotel
on a 1.50 m foundation skirt; pc-gemini-studio-003 Damhead 5/8). Distinct from the
smaller guesthouse: features a stately two-storey stone elevation with three upper slate
dormer gables (closed guestroom floor, no fake stairs), a 0.95 m stone-and-timber front
portico, walkable reception lobby, luggage bell-rack, fireside lounge bar, and rear
garden/service exit.

Run with:  python art/build.py damhead_boutique_inn

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1836 total (1284 seen, 552 solid-colonly); GLB 108632 bytes; build_seconds 0.11 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [14.44, 11.58, 10.25] m.
  - previews: front and back Workbench renders inspected; portico, dormers and doors clean.
  - Wall footprint: 14.00 x 10.00 m (x: -7.00..+7.00, z: -5.00..+5.00) on 1.50 m skirt
    (y: -1.50..0.00 m); closed upper guestroom floor y=3.20..5.80 m under steep slate roof
    with 3 front dormer projections.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front portico canopy 0.95 m (<= 1.00 m);
    rear service hood 0.60 m.
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      DOOR      centre (0.00, 0.00, +5.00), 1.64 x 2.38 m, faces +z (main hotel portico)
      REAR_DOOR centre (-1.20, 0.00, -5.00), 1.40 x 2.28 m, faces -z (rear garden/service)
  - Routes (0.70 x 1.80 m player):
      2.60 m+ central axis from DOOR through reception lobby to REAR_DOOR; >2.20 m clear
      passage into the east lounge bar and west luggage/check-in zone.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      RECEPTION_GUEST_POS = (-2.90, 0.00, +1.05), facing (0, 0, -1)
      RECEPTION_CLERK_POS = (-2.90, 0.00, -1.15), facing (0, 0, +1)
      LUGGAGE_DROP_POS    = (-4.90, 0.00, +2.85), facing (-1, 0, 0)
      LOUNGE_BAR_POS      = (+4.10, 0.00, -0.80), facing (+1, 0, 0)
      FIRESIDE_SEAT_A_POS = (+3.60, 0.00, +2.60), facing (0, 0, +1)  # unbaked lounge reserve
      FIRESIDE_SEAT_B_POS = (+5.20, 0.00, +2.60), facing (0, 0, +1)  # unbaked lounge reserve
  - LIGHTS:
      (0.00, 3.00, +2.60), (-3.10, 3.00, +0.40), (+3.60, 3.00, +1.60),
      (+3.60, 3.00, -2.00), (-1.20, 3.00, -2.80), (0.00, 2.58, +5.48)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#938b7d",      # warm upland ashlar stone
    "footing": "#655f55",     # 1.50 m hillside stone skirt
    "concrete": "#bfb8a8",    # dressed quoins, string courses & lintels
    "seam": "#736c61",        # end chimneys & hearth masonry
    "roof": "#363d45",        # dark slate pitched roof & dormer roofs
    "trim": "#2f473e",        # heritage deep-green hotel joinery & dormers
    "timber": "#7f5836",      # walnut reception desk, portico beam & bar top
    "counter": "#3d4c45",     # painted bar & reception body
    "floor": "#9f9789",       # honed limestone lobby floor
    "glass": "#23343d",       # sash & lounge bay glazing
    "tin_yellow": "#c9a14a",  # brass luggage rail & key rack
    "dark": "#1b1c1d",        # fireplace opening
    "lamp": "#f6ecd2",        # warm hotel pendants & portico lantern
}

oc.reset()
SHINY = ("glass", "roof", "trim", "tin_yellow", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_boutique_inn")

WX, WZ = 14.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -7.00..+7.00, z: -5.00..+5.00
T = 0.34
GF = 3.20
EAVES = 5.75
RISE = 1.95
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 7.70 m (ridge along X)

DOOR = (0.00, 1.64, 2.38)
REAR_DOOR = (-1.20, 1.40, 2.28)

RECEPTION_GUEST_POS = (-2.90, 0.00, 1.05)
RECEPTION_CLERK_POS = (-2.90, 0.00, -1.15)
LUGGAGE_DROP_POS = (-4.90, 0.00, 2.85)
LOUNGE_BAR_POS = (4.10, 0.00, -0.80)
FIRESIDE_SEAT_A_POS = (3.60, 0.00, 2.60)
FIRESIDE_SEAT_B_POS = (5.20, 0.00, 2.60)

LIGHTS = (
    (0.00, 3.00, 2.60),
    (-3.10, 3.00, 0.40),
    (3.60, 3.00, 1.60),
    (3.60, 3.00, -2.00),
    (-1.20, 3.00, -2.80),
    (0.00, 2.58, 5.48),
)

# --- 1. Continuous 1.50 m foundation skirt & lobby floor.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Ground Storey Walls (0.00..3.20 m) + Closed Upper Guestroom Storey (3.20..5.75 m).
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-4.20, 2.60, 0.70, 2.38),
    (4.20, 2.60, 0.70, 2.38),
]
back_gaps = [
    (REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]),
    (3.80, 2.40, 1.00, 2.35),
    (-4.50, 1.80, 1.00, 2.35),
]
side_gaps = [(1.80, 1.60, 0.85, 2.35), (-1.80, 1.60, 0.85, 2.35)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)

# Closed upper guestroom floor (3.20..5.75 m) & dressed stone belt course.
b.box((0.0, (GF + EAVES) / 2, 0.0), (WX, EAVES - GF, WZ), m["siding"], solid=True)
b.box((0.0, GF, 0.0), (WX + 0.14, 0.16, WZ + 0.14), m["concrete"])

# Ground & upper windows (symmetrical boutique sash rhythm).
for gx in (-4.20, 4.20):
    b.box((gx, 1.54, S - 0.17), (2.60, 1.68, 0.035), m["glass"])
    b.box((gx, 1.54, S - 0.17), (0.05, 1.68, 0.06), m["trim"])
    b.box((gx, 2.48, S + 0.02), (2.84, 0.18, 0.06), m["concrete"])
for gx, gw in ((3.80, 2.40), (-4.50, 1.80)):
    b.box((gx, 1.675, N + 0.17), (gw, 1.35, 0.035), m["glass"])
for sz in (-1.80, 1.80):
    b.box((W + 0.17, 1.60, sz), (0.035, 1.50, 1.60), m["glass"])
    b.box((E - 0.17, 1.60, sz), (0.035, 1.50, 1.60), m["glass"])
# Five upper-floor guestroom windows on front and rear.
for ux in (-5.00, -2.50, 0.00, 2.50, 5.00):
    b.box((ux, 4.48, S + 0.02), (1.35, 1.45, 0.04), m["glass"])
    b.box((ux, 5.26, S + 0.03), (1.55, 0.14, 0.07), m["concrete"])
    b.box((ux, 3.70, S + 0.03), (1.45, 0.08, 0.10), m["concrete"])
    b.box((ux, 4.48, N - 0.02), (1.25, 1.35, 0.04), m["glass"])

# Front stone-and-timber hotel portico (projects 0.95 m <= 1.00 m, clear of 1.64 m DOOR).
for px in (-1.25, 1.25):
    b.box((px, 1.32, S + 0.82), (0.22, 2.64, 0.22), m["concrete"], solid=True)
b.box((0.0, 2.68, S + 0.475), (2.96, 0.20, 0.95), m["timber"], solid=True)
b.slab([(-1.55, S + 0.98), (1.55, S + 0.98), (1.55, S), (-1.55, S)],
       2.78, 3.16, m["roof"], solid=True,
       bottom_y=[2.78, 2.78, 3.06, 3.06], top_y=[2.86, 2.86, 3.16, 3.16])
# Rear service door hood & open leaf.
b.box((REAR_DOOR[0] - REAR_DOOR[1] / 2 - 0.44, 1.12, N - 0.045), (0.80, 2.22, 0.045), m["trim"])
b.box((REAR_DOOR[0], 2.48, N - 0.30), (1.90, 0.10, 0.60), m["roof"], solid=True)

# --- 3. Steep Slate Roof (ridge="x") + Three Front Dormers + Twin End Chimneys.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.24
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
b.box((0.0, Y_RIDGE + R_THICK + 0.02, 0.0), (2 * ROOF_X, 0.05, 0.20), m["concrete"])
# Three classic slate roof dormers along front slope (+Z).
for dx in (-4.00, 0.00, 4.00):
    b.box((dx, 6.45, 3.10), (1.35, 1.15, 1.35), m["trim"])
    b.box((dx, 6.45, 3.79), (1.05, 0.85, 0.04), m["glass"])
    b.gable((dx, 7.02, 3.10), (1.50, 1.48), 0.48, m["roof"], ridge="z", ends=m["trim"], solid=False)
# Twin end stone chimneys.
for sx in (-1, 1):
    b.box((sx * 6.55, 7.65, -0.20), (0.76, 2.20, 1.10), m["seam"], solid=True)

# --- 4. Ground Lobby Interior: Reception Desk, Luggage Bell-Rack & Lounge Bar.
# A) Walnut hotel reception desk (x: -4.20..-1.60, z: -0.50..+0.25) + brass key board behind.
b.box((-2.90, 0.50, -0.12), (2.56, 1.00, 0.72), m["counter"])
b.box((-2.90, 1.02, -0.12), (2.62, 0.05, 0.78), m["timber"])
b.hit((-2.90, 0.52, -0.12), (2.62, 1.04, 0.78))
b.box((-2.90, 1.55, -2.40), (1.60, 0.90, 0.08), m["timber"])
b.box((-2.90, 1.55, -2.35), (1.30, 0.65, 0.04), m["tin_yellow"])  # brass room-key pigeonholes

# B) Luggage drop plinth & brass bell-rail along west wall (x: -6.64..-5.95, z: +2.00..+3.70).
b.box((-6.30, 0.24, 2.85), (0.64, 0.48, 1.66), m["timber"])
b.box((-6.30, 1.55, 2.85), (0.06, 0.06, 1.56), m["tin_yellow"])
b.hit((-6.30, 0.40, 2.85), (0.68, 0.80, 1.70))

# C) East lounge bar counter (x: +4.95..+6.64, z: -2.40..+0.60) + east hearth breast.
b.box((5.25, 0.50, -0.90), (0.62, 1.00, 2.90), m["counter"])
b.box((5.25, 1.02, -0.90), (0.68, 0.05, 2.96), m["timber"])
b.hit((5.25, 0.52, -0.90), (0.68, 1.04, 2.96))

# --- 5. Practical lobby & portico lights matching LIGHTS.
for lx, ly, lz in LIGHTS[:5]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["trim"])
    b.box((lx, ly, lz), (0.24, 0.08, 0.24), m["lamp"])
px_l, py_l, pz_l = LIGHTS[5]
b.box((px_l, py_l, pz_l), (0.20, 0.14, 0.20), m["lamp"])

b.done(
    "Damhead boutique inn: 14.0 x 10.0 m stately two-storey stone hotel on a 1.50 m skirt "
    "with steep slate roof, three front roof dormers, twin end chimneys, 0.95 m front "
    "stone-and-timber portico, 1.64 x 2.38 m main door, 1.40 x 2.28 m rear service door, "
    "reception desk with brass key board, luggage bell-rack, and east lounge bar. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
