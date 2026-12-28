"""Stanehollow converted stone union meeting room (9.0 x 11.0 m dark quarry stone hall;
Open City small-town architecture 002, item 8). Shifts settle rotas and hold votes here.
Features tall side windows, steel tie-rod plates, folding chair storage trolley, a low
speaker dais with rota board, a clear central aisle, two exits, and unbaked movable
seating zones. No pub seating or branding.

Run with:  python art/build.py stanehollow_union_room

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 2640 total (2136 seen, 504 solid-colonly); GLB 153948 bytes; build_seconds 0.12 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [9.4, 12.4, 5.505] m.
  - previews: front and back Workbench renders inspected; both doorways visibly open and clear.
  - Wall footprint: 9.00 x 11.00 m (x: -4.50..+4.50, z: -5.50..+5.50), level floor y=0.00 m.
  - Overhangs: side eaves 0.20 m (<= 0.25 m); front/rear eaves 0.22 m; front steel hood
    0.85 m (<= 1.00 m); rear exit hood 0.55 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (0.00, 0.00, +5.50), 1.60 x 2.35 m, faces +z (main street entrance)
      REAR_DOOR centre (+2.35, 0.00, -5.50), 1.40 x 2.30 m, faces -z (rear shift exit)
  - Routes (0.70 x 1.80 m player):
      Central aisle 2.30 m wide (x: -1.15..+1.15) from DOOR to speaker dais (z=-3.30);
      2.26 m clear rear exit passage (x: +1.90..+4.16) past dais to REAR_DOOR.
  - Movable seating zones (unbaked, clear floor for game placement):
      SEAT_ZONE_WEST = x[-3.55..-1.25], z[-2.40..+2.80], facing (0, 0, -1)
      SEAT_ZONE_EAST = x[+1.25..+3.55], z[-2.40..+2.80], facing (0, 0, -1)
  - Reserved interaction positions (all >= 0.90 m apart):
      SPEAKER_POS     = (0.00, 0.14, -4.15), facing (0, 0, +1)
      BALLOT_DESK_POS = (+3.15, 0.00, +3.10), facing (0, 0, +1)
      CHAIR_RACK_POS  = (-2.75, 0.00, +4.00), facing (-1, 0, 0)
      ROTA_BOARD_POS  = (-2.55, 0.00, -4.20), facing (0, 0, -1)
  - LIGHTS:
      (-2.10, 3.22, +2.60), (+2.10, 3.22, +2.60), (-2.10, 3.22, -1.60),
      (+2.10, 3.22, -1.60), (0.00, 3.22, -3.85), (0.00, 2.52, +5.85)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#4d4f53",      # local dark quarry stone
    "footing": "#3b3d40",     # dark stone plinth
    "concrete": "#b9b2a4",    # pale limestone quoins, sills & lintels
    "seam": "#938d80",        # pale stone repair patches
    "roof": "#353b42",        # dark upland slate
    "steel": "#98a1a6",       # workmanlike steel entrance hood & chair trolley
    "galv": "#7e878c",        # galvanized rear hood & lamp shades
    "iron": "#292c2f",        # tie-rod plates, mullions & hardware
    "trim": "#3f4f4a",        # painted timber doors & dado rail
    "timber": "#795b3c",      # speaker dais, lectern & folding chair slats
    "counter": "#4a5953",     # ballot & rota desk body
    "floor": "#7a756c",       # worn timber/flagstone hall floor
    "glass": "#243138",       # tall side window glazing
    "dark": "#1d1f21",        # chalk rota noticeboard
    "tin_green": "#4b6951",   # painted ballot box
    "lamp": "#f3e8ce",        # warm hall pendants & porch bulkhead
}

oc.reset()
SHINY = ("glass", "roof", "steel", "galv", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("stanehollow_union_room")

WX, WZ = 9.0, 11.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.50..+4.50, z: -5.50..+5.50
T = 0.34
GF = 3.50
EAVES = 3.80
RISE = 1.35
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 5.15 m (ridge along Z)

IW, IE, IN, IS = W + T, E - T, N + T, S - T            # x: -4.16..+4.16, z: -5.16..+5.16

DOOR = (0.00, 1.60, 2.35)                               # front double-leaf entrance at z=+5.50
REAR_DOOR = (2.35, 1.40, 2.30)                          # rear shift exit at z=-5.50

SEAT_ZONE_WEST = ((-3.55, -1.25), (-2.40, 2.80))
SEAT_ZONE_EAST = ((1.25, 3.55), (-2.40, 2.80))

SPEAKER_POS = (0.00, 0.14, -4.15)
BALLOT_DESK_POS = (3.15, 0.00, 3.10)
CHAIR_RACK_POS = (-2.75, 0.00, 4.00)
ROTA_BOARD_POS = (-2.55, 0.00, -4.20)

LIGHTS = (
    (-2.10, 3.22, 2.60),
    (2.10, 3.22, 2.60),
    (-2.10, 3.22, -1.60),
    (2.10, 3.22, -1.60),
    (0.00, 3.22, -3.85),
    (0.00, 2.52, 5.85),
)

# --- 1. Level hall floor & stone plinth (y = -0.24..0.00 m).
b.box((0.0, -0.12, 0.0), (WX + 0.16, 0.24, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((DOOR[0], 0.002, S - 0.14), (DOOR[1], 0.004, 0.38), m["concrete"])
b.box((REAR_DOOR[0], 0.002, N + 0.14), (REAR_DOOR[1], 0.004, 0.38), m["concrete"])

# --- 2. Dark quarry stone walls (T = 0.34 m) with tall side windows & pale repairs.
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-2.80, 1.10, 1.25, 2.65),
    (2.80, 1.10, 1.25, 2.65),
]
back_gaps = [
    (REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]),
]
side_z = (-2.60, 0.20, 3.00)
west_gaps = [(z, 1.15, 1.05, 2.95) for z in side_z]
east_gaps = [(z, 1.15, 1.05, 2.95) for z in side_z]

b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=east_gaps, thick=T)
b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["concrete"], solid=True)

# Pale limestone quoins, repair bands & iron tie-rod patress plates.
for cx, sx in ((W, -1), (E, 1)):
    for cz, sz in ((N, -1), (S, 1)):
        for qi, qy in enumerate((0.28, 0.84, 1.40, 1.96, 2.52, 3.08)):
            qx = 0.38 if qi % 2 == 0 else 0.22
            qz = 0.22 if qi % 2 == 0 else 0.38
            b.box((cx - sx * (qx / 2 - 0.012), qy, cz - sz * (qz / 2 - 0.012)),
                  (qx, 0.36, qz), m["concrete"] if qi % 3 != 1 else m["seam"])
for tz in (-3.90, -1.20, 1.60, 4.30):
    b.box((W - 0.02, 3.42, tz), (0.04, 0.28, 0.16), m["iron"])
    b.box((E + 0.02, 3.42, tz), (0.04, 0.28, 0.16), m["iron"])
b.box((W - 0.01, 0.56, -1.20), (0.02, 0.36, 1.50), m["seam"])
b.box((E + 0.01, 0.62, 1.60), (0.02, 0.34, 1.40), m["seam"])
b.box((-1.60, 1.75, N - 0.01), (1.80, 0.42, 0.02), m["seam"])

# --- 3. Tall Side Windows, Front Windows & Two Open Exits.
def tall_win_z(x_face, out_dir, mid_z, w, sill, head):
    h, ym = head - sill, (sill + head) / 2
    gx = x_face - out_dir * 0.22
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    b.box((gx, ym, mid_z), (0.05, h, 0.04), m["iron"])
    b.box((gx, sill + h * 0.55, mid_z), (0.05, 0.04, w), m["iron"])
    b.box((x_face + out_dir * 0.015, head + 0.11, mid_z), (0.05, 0.22, w + 0.26), m["concrete"])
    b.box((x_face - out_dir * 0.06, sill - 0.04, mid_z), (0.22, 0.08, w + 0.16), m["concrete"])

for wz, ww, ws, wh in west_gaps:
    tall_win_z(W, -1, wz, ww, ws, wh)
for ez, ew, es, eh in east_gaps:
    tall_win_z(E, 1, ez, ew, es, eh)

for fx in (-2.80, 2.80):
    b.box((fx, 1.95, S - 0.22), (1.10, 1.40, 0.03), m["glass"])
    b.box((fx, 1.95, S - 0.22), (0.04, 1.40, 0.05), m["iron"])
    b.box((fx, 2.76, S + 0.015), (1.34, 0.22, 0.05), m["concrete"])
    b.box((fx, 1.21, S - 0.06), (1.24, 0.08, 0.22), m["concrete"])

# Front double-leaf entrance: lintel, two open leaves parked flat beside opening, steel hood (0.85 m).
b.box((DOOR[0], DOOR[2] + 0.12, S + 0.02), (DOOR[1] + 0.40, 0.24, 0.08), m["concrete"])
for sx in (-1, 1):
    b.box((sx * (DOOR[1] / 2 + 0.42), 1.15, S + 0.045), (0.76, 2.28, 0.045), m["trim"])
b.slab(
    [(-1.25, S + 0.85), (1.25, S + 0.85), (1.25, S), (-1.25, S)],
    2.48, 2.78, m["steel"], solid=True,
    bottom_y=[2.48, 2.48, 2.70, 2.70],
    top_y=[2.54, 2.54, 2.78, 2.78],
)
for bx in (-1.12, 1.12):
    b.beam((bx, 2.10, S + 0.02), (bx, 2.49, S + 0.78), 0.045, 0.045, m["iron"])

# Rear shift exit: lintel, open galvanized leaf parked east, steel rain hood (0.55 m).
b.box((REAR_DOOR[0], REAR_DOOR[2] + 0.11, N - 0.02), (REAR_DOOR[1] + 0.34, 0.22, 0.07), m["concrete"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.46, 1.12, N - 0.045), (0.84, 2.22, 0.045), m["galv"])
b.slab(
    [(REAR_DOOR[0] - 0.86, N), (REAR_DOOR[0] + 0.86, N),
     (REAR_DOOR[0] + 0.86, N - 0.55), (REAR_DOOR[0] - 0.86, N - 0.55)],
    2.44, 2.66, m["galv"], solid=True,
    bottom_y=[2.60, 2.60, 2.44, 2.44],
    top_y=[2.66, 2.66, 2.50, 2.50],
)

# --- 4. Front-Gable Slate Roof (ridge="z", side eaves 0.20 m <= 0.25 m).
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="z", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.20, WZ / 2 + 0.22
Y_EAVE = Y_RIDGE - SLOPE * ROOF_X
R_THICK = 0.08
b.slab([(-ROOF_X, ROOF_Z), (0.0, ROOF_Z), (0.0, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_EAVE, Y_RIDGE, Y_RIDGE, Y_EAVE],
       top_y=[Y_EAVE + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, Y_EAVE + R_THICK])
b.slab([(0.0, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, -ROOF_Z), (0.0, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_EAVE, Y_EAVE, Y_RIDGE],
       top_y=[Y_RIDGE + R_THICK, Y_EAVE + R_THICK, Y_EAVE + R_THICK, Y_RIDGE + R_THICK])
b.box((0.0, Y_RIDGE + R_THICK + 0.015, 0.0), (0.18, 0.04, 2 * ROOF_Z), m["concrete"])

# --- 5. Interior: Low Speaker Dais, Rota Board, Folding Chair Storage & Ballot Desk.
# A) Low speaker platform (x: -1.85..+1.85, z: -4.75..-3.35, height 0.14 m) & lectern.
b.box((0.0, 0.07, -4.05), (3.70, 0.14, 1.40), m["timber"], solid=True)
b.box((0.0, 0.62, -3.58), (0.56, 0.96, 0.42), m["counter"])
b.box((0.0, 1.12, -3.58), (0.62, 0.05, 0.46), m["timber"])
b.hit((0.0, 0.64, -3.58), (0.62, 1.00, 0.46))

# B) Wall-mounted rota & ballot chalkboards on north wall (no lettering).
b.box((-2.55, 1.65, IN + 0.04), (1.80, 1.12, 0.04), m["dark"])
b.box((-2.55, 1.08, IN + 0.07), (1.84, 0.05, 0.10), m["timber"])
b.box((0.00, 1.72, IN + 0.04), (2.20, 1.18, 0.04), m["dark"])
b.box((0.00, 1.12, IN + 0.07), (2.24, 0.05, 0.10), m["timber"])

# C) Folding chair storage trolley in southwest corner (x: -4.10..-3.36, z: +3.25..+5.05).
b.box((-3.73, 0.12, 4.15), (0.72, 0.08, 1.76), m["steel"])
for rz in (3.30, 5.00):
    b.box((-3.73, 0.62, rz), (0.70, 1.02, 0.05), m["iron"])
for ci in range(7):
    cz = 3.45 + ci * 0.23
    b.box((-3.73, 0.56, cz), (0.52, 0.86, 0.07), m["timber"])
    b.box((-3.73, 0.56, cz + 0.04), (0.54, 0.88, 0.02), m["iron"])
b.hit((-3.73, 0.56, 4.15), (0.74, 1.12, 1.80))

# D) Ballot & rota sign-in desk in southeast vestibule (x: +2.35..+3.95, z: +4.15..+4.75).
b.box((3.15, 0.42, 4.45), (1.56, 0.84, 0.56), m["counter"])
b.box((3.15, 0.86, 4.45), (1.60, 0.04, 0.60), m["timber"])
b.box((2.75, 1.02, 4.45), (0.34, 0.28, 0.30), m["tin_green"])       # ballot box
b.hit((3.15, 0.44, 4.45), (1.60, 0.88, 0.60))

# E) Subtle flush floor threshold strips marking the two unbaked movable seating zones.
for sx in (-2.40, 2.40):
    b.box((sx, 0.002, 0.20), (2.30, 0.004, 0.06), m["seam"])

# --- 6. Practical hall pendants & porch bulkhead matching LIGHTS.
for lx, ly, lz in LIGHTS[:5]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.05, 0.18), (ly + 0.05, 0.05)], 10, m["galv"])
    b.box((lx, ly - 0.05, lz), (0.08, 0.05, 0.08), m["lamp"])
px_l, py_l, pz_l = LIGHTS[5]
b.box((px_l, py_l + 0.04, pz_l), (0.28, 0.06, 0.14), m["iron"])
b.box((px_l, py_l, pz_l), (0.22, 0.05, 0.10), m["lamp"])

b.done(
    "Stanehollow union meeting room: 9.0 x 11.0 m dark quarry stone hall with pale stone "
    "repairs, iron tie-rod plates, tall side windows, 1.60 x 2.35 m front double entrance "
    "under 0.85 m steel hood, 1.40 x 2.30 m rear shift exit, 2.30 m central aisle, low "
    "speaker dais with rota boards, folding chair storage trolley, ballot desk, and two "
    "unbaked movable seating zones. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
