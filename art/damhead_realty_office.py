"""Damhead lakeside estate-agency & realty office (8.0 x 8.0 m dressed ashlar stone
showroom on a 1.50 m foundation skirt; pc-gemini-studio-003 Damhead 8/8). Prospective
lakeside buyers inspect blank illuminated listing frames in the glazed bronze showcase
bay, view a central architectural reservoir contour-model table, and meet agents at a
rear consultation desk.

Run with:  python art/build.py damhead_realty_office

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1212 total (816 seen, 396 solid-colonly); GLB 75064 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [8.16, 9.275, 5.75] m.
  - previews: front and back Workbench renders inspected; parapet skylight, bay and doors clean.
  - Wall footprint: 8.00 x 8.00 m (x: -4.00..+4.00, z: -4.00..+4.00) on 1.50 m stone skirt
    (y: -1.50..0.00 m); dressed stone parapet with recessed slate roof & central skylight.
  - Overhangs: side projections <= 0.12 m (<= 0.25 m); front bronze showcase bay projects
    0.48 m (<= 1.00 m); front entry hood 0.72 m; rear staff hood 0.55 m.
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      DOOR      centre (+2.10, 0.00, +4.00), 1.44 x 2.30 m, faces +z (Upper Street front)
      REAR_DOOR centre (+2.10, 0.00, -4.00), 1.36 x 2.28 m, faces -z (rear staff exit)
  - Routes (0.70 x 1.80 m player):
      Straight 2.40 m+ east circulation axis from DOOR to REAR_DOOR; >1.65 m clear loop
      around the central architectural contour-model table to the consultation desk.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      MODEL_TABLE_POS   = (-0.35, 0.00, +2.35), facing (0, 0, -1)
      AGENT_DESK_POS    = (-2.45, 0.00, -3.15), facing (0, 0, +1)  # unbaked agent chair
      CLIENT_SEAT_A_POS = (-2.45, 0.00, -1.20), facing (0, 0, -1)  # unbaked client seat
      PLAN_CHEST_POS    = (+2.20, 0.00, +0.00), facing (+1, 0, 0)
  - LIGHTS:
      (-1.50, 3.05, +1.80), (+1.90, 3.05, +1.80), (-2.10, 3.05, -2.00),
      (+1.90, 3.05, -2.00), (+2.10, 2.52, +4.38)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#9c9588",      # dressed pale Damhead ashlar stone
    "footing": "#666056",     # 1.50 m hillside stone skirt
    "concrete": "#c4bdb0",    # parapet coping, quoins & sills
    "roof": "#363d45",        # dark slate recessed roof & door hoods
    "trim": "#2c3436",        # dark bronze showcase bay & door frames
    "timber": "#825a37",      # walnut agent desk, plan chest & table base
    "floor": "#aaa396",       # honed limestone showroom floor
    "glass": "#22343d",       # showcase bay & skylight glazing
    "tin_blue": "#3d6d82",    # reservoir contour water on model table
    "tin_green": "#547054",   # hillside contour massing on model table
    "tin_yellow": "#c8a14c",  # brass frame trim on blank listing cards
    "lamp": "#f7edd4",        # showroom pendants & backlit card glow
}

oc.reset()
SHINY = ("glass", "roof", "trim", "tin_yellow", "lamp")
m = {role: oc.mat(role, c, rough=0.35 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_realty_office")

WX, WZ = 8.0, 8.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.00..+4.00, z: -4.00..+4.00
T = 0.34
GF = 3.25
PARAPET = 3.85

DOOR = (2.10, 1.44, 2.30)
REAR_DOOR = (2.10, 1.36, 2.28)
BAY_OPEN = (-1.40, 3.10, 0.45, 2.40)

MODEL_TABLE_POS = (-0.35, 0.00, 2.35)
AGENT_DESK_POS = (-2.45, 0.00, -3.15)
CLIENT_SEAT_A_POS = (-2.45, 0.00, -1.20)
PLAN_CHEST_POS = (2.20, 0.00, 0.00)

LIGHTS = (
    (-1.50, 3.05, 1.80),
    (1.90, 3.05, 1.80),
    (-2.10, 3.05, -2.00),
    (1.90, 3.05, -2.00),
    (2.10, 2.52, 4.38),
)

# --- 1. Continuous 1.50 m foundation skirt & limestone showroom floor.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Dressed Ashlar Stone Walls with Raised Classical Parapet (0..3.85 m).
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), BAY_OPEN]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-1.60, 1.80, 1.00, 2.30)]
west_gaps = [(0.40, 2.20, 0.85, 2.35)]
east_gaps = [(2.00, 1.40, 0.85, 2.35)]

b.wall("x", S - T / 2, W, E, PARAPET, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, PARAPET, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, PARAPET, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, PARAPET, m["siding"], gaps=east_gaps, thick=T)

# Crisp stone parapet coping & recessed roof deck with central pyramid-glass skylight lantern.
b.box((0.0, PARAPET + 0.06, S - T / 2), (WX + 0.16, 0.12, T + 0.10), m["concrete"])
b.box((0.0, PARAPET + 0.06, N + T / 2), (WX + 0.16, 0.12, T + 0.10), m["concrete"])
b.box((W + T / 2, PARAPET + 0.06, 0.0), (T + 0.10, 0.12, WZ + 0.16), m["concrete"])
b.box((E - T / 2, PARAPET + 0.06, 0.0), (T + 0.10, 0.12, WZ + 0.16), m["concrete"])
b.box((0.0, GF + 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True,
      faces={"bottom": m["concrete"]})
# Central skylight roof lantern (x: -1.60..+1.60, z: -1.60..+1.60, rising to y=4.45 m).
b.box((0.0, GF + 0.56, 0.0), (3.10, 0.64, 3.10), m["trim"], solid=True)
b.box((0.0, GF + 0.58, 1.56), (2.70, 0.44, 0.03), m["glass"])
b.box((0.0, GF + 0.58, -1.56), (2.70, 0.44, 0.03), m["glass"])
b.box((0.0, GF + 0.94, 0.0), (3.30, 0.12, 3.30), m["roof"], solid=True)

# --- 3. Front Bronze Showcase Bay (projects 0.48 m <= 1.00 m), Windows & Doors.
BX, BW, BZ = -1.40, 3.24, S + 0.48
b.box((BX, 0.225, (S + BZ) / 2), (BW, 0.45, BZ - S), m["concrete"], solid=True)
for sx in (-1, 1):
    px = BX + sx * (BW / 2 - 0.05)
    b.box((px, 1.44, BZ - 0.05), (0.09, 1.98, 0.09), m["trim"], solid=True)
    b.box((px, 1.44, (S + BZ - 0.05) / 2), (0.035, 1.94, BZ - S - 0.10), m["glass"])
b.box((BX, 1.44, BZ - 0.03), (BW - 0.16, 1.94, 0.035), m["glass"])
for mx in (-0.54, 0.54):
    b.box((BX + mx, 1.44, BZ - 0.03), (0.05, 1.96, 0.06), m["trim"])
b.box((BX, 2.48, (S + BZ) / 2), (BW + 0.10, 0.12, BZ - S + 0.08), m["trim"], solid=True)
# Three backlit blank property listing cards suspended inside the showcase bay (no lettering).
for cx in (BX - 0.92, BX, BX + 0.92):
    b.box((cx, 1.38, S + 0.18), (0.58, 0.78, 0.03), m["tin_yellow"])
    b.box((cx, 1.38, S + 0.20), (0.50, 0.70, 0.02), m["lamp"])

# Side & rear windows + open doors with hoods.
b.box((W + 0.17, 1.60, 0.40), (0.035, 1.50, 2.20), m["glass"])
b.box((E - 0.17, 1.60, 2.00), (0.035, 1.50, 1.40), m["glass"])
b.box((-1.60, 1.65, N + 0.17), (1.80, 1.30, 0.035), m["glass"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.13, S + 0.045), (0.80, 2.24, 0.045), m["trim"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.45, S + 0.045), (0.56, 1.15, 0.052), m["glass"])
b.box((DOOR[0], 2.50, S + 0.36), (1.96, 0.10, 0.72), m["roof"], solid=True)
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.42, 1.12, N - 0.045), (0.78, 2.22, 0.045), m["trim"])
b.box((REAR_DOOR[0], 2.46, N - 0.28), (1.80, 0.10, 0.55), m["roof"], solid=True)

# --- 4. Interior: Architectural Reservoir Contour-Model Table, Agent Desk & Plan Chest.
# A) Central contour-model table (x: -1.10..+0.40, z: +0.55..+1.65; >1.65 m clear all around!).
b.box((-0.35, 0.40, 1.10), (1.46, 0.80, 1.06), m["timber"])
b.box((-0.35, 0.84, 1.10), (1.50, 0.06, 1.10), m["tin_blue"])       # miniature reservoir water
b.box((-0.35, 0.91, 0.85), (1.28, 0.10, 0.46), m["tin_green"])      # hillside contour step
b.hit((-0.35, 0.46, 1.10), (1.50, 0.92, 1.10))

# B) Rear-west walnut consultation desk (x: -3.45..-1.45, z: -2.60..-1.95).
b.box((-2.45, 0.41, -2.28), (1.96, 0.82, 0.62), m["timber"])
b.hit((-2.45, 0.42, -2.28), (2.00, 0.84, 0.66))

# C) East wall architectural flat-file plan chest (x: +3.08..+3.64, z: -1.10..+1.10).
b.box((3.36, 0.46, 0.00), (0.56, 0.92, 2.16), m["timber"])
b.hit((3.36, 0.46, 0.00), (0.58, 0.92, 2.20))

# --- 5. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.22, 0.04, 0.22), m["trim"])
    b.box((lx, ly, lz), (0.14, 0.04, 0.14), m["lamp"])

b.done(
    "Damhead realty office: 8.0 x 8.0 m dressed ashlar stone showroom on a 1.50 m skirt "
    "with raised parapet, central skylight roof lantern, 0.48 m projecting bronze showcase "
    "bay with blank backlit listing frames, 1.44 x 2.30 m front entrance, 1.36 x 2.28 m rear "
    "staff door, central reservoir contour-model table, agent consultation desk, and east "
    "plan chest. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
