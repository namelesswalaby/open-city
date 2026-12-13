"""Damhead upscale fine-dining terrace pavilion (13.0 x 10.0 m stone, dark-steel & warm
timber restaurant on a 1.50 m hillside skirt; pc-gemini-studio-003 Damhead 6/8). Features
a raised glazed clerestory roof monitor over the main dining hall, a broad 2.40 m-deep
timber-pergola reservoir-view front terrace (+Z), host stand, open show-kitchen pass,
wine-rack wall, rear kitchen service door, and unbaked dining table zones.

Run with:  python art/build.py damhead_fine_dining_terrace

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1560 total (1044 seen, 516 solid-colonly); GLB 94824 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [13.44, 10.68, 6.53] m.
  - previews: front and back Workbench renders inspected; pergola terrace, monitor and doors clear.
  - Wall footprint: 13.00 x 10.00 m overall deck (enclosed dining/kitchen z: -5.00..+2.60,
    covered pergola terrace z: +2.60..+5.00) on 1.50 m foundation skirt (y: -1.50..0.00 m).
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front pergola fascia flush at z=+5.10 m;
    rear service hood 0.60 m.
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      TERRACE_ENTRY centre (+4.40, 0.00, +5.00), 1.80 m open balustrade entry, faces +z
      HOST_DOOR     centre (+4.40, 0.00, +2.60), 1.60 x 2.38 m, faces +z (into dining hall)
      TERRACE_DOOR  centre (-0.40, 0.00, +2.60), 2.40 x 2.40 m, faces +z (hall to terrace)
      SERVICE_DOOR  centre (-4.40, 0.00, -5.00), 1.38 x 2.28 m, faces -z (kitchen delivery)
  - Routes (0.70 x 1.80 m player):
      2.40 m+ clear dining circulation from HOST_DOOR past host podium, across open dining
      floor and TERRACE_DOOR onto the 2.40 m deep reservoir terrace; 1.80 m+ rear kitchen
      service corridor from SERVICE_DOOR behind the show-kitchen pass.
  - Unbaked dining seating zones (open floor for game table placement):
      INDOOR_DINING_ZONE  = x[-5.20..+2.40], z[-1.30..+2.00]
      TERRACE_DINING_ZONE = x[-5.60..+2.80], z[+2.90..+4.65]
  - Reserved interaction positions (all >= 0.90 m apart):
      HOST_STAND_POS   = (+4.40, 0.00, +1.55), facing (0, 0, -1)
      KITCHEN_PASS_POS = (-2.40, 0.00, -1.25), facing (0, 0, -1)
      CHEF_PASS_POS    = (-2.40, 0.00, -3.05), facing (0, 0, +1)
      WINE_BAR_POS     = (+3.60, 0.00, -2.60), facing (+1, 0, 0)
      TERRACE_RAIL_POS = (-2.20, 0.00, +4.10), facing (0, 0, +1)
  - LIGHTS:
      (-3.20, 3.25, +0.40), (+0.80, 3.25, +0.40), (+4.20, 3.25, +0.40),
      (-2.80, 3.25, -3.40), (-2.40, 2.96, +3.80), (+2.20, 2.96, +3.80)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#8f887b",      # dressed upland ashlar stone
    "footing": "#635d54",     # 1.50 m hillside stone skirt
    "concrete": "#bfb8aa",    # terrace paving, sills & coping
    "seam": "#6e675c",        # stone terrace parapet base
    "roof": "#32373d",        # dark standing-seam zinc roof & clerestory cap
    "trim": "#292d30",        # black-steel pergola beams & glazing mullions
    "timber": "#8a5e38",      # warm slatted cedar pergola & dining ceiling
    "counter": "#3b4342",     # honed slate show-kitchen pass & host stand
    "steel": "#aeb6ba",       # stainless kitchen prep & extractor hood
    "floor": "#9a9285",       # honed limestone interior dining floor
    "glass": "#22343d",       # panoramic reservoir-view & clerestory glass
    "barrel": "#5f3924",      # walnut wine rack bays
    "lamp": "#f7edd2",        # warm dining & terrace pendants
}

oc.reset()
SHINY = ("glass", "roof", "trim", "steel", "lamp")
m = {role: oc.mat(role, c, rough=0.35 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_fine_dining_terrace")

WX, WZ = 13.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.50..+6.50, z: -5.00..+5.00
T = 0.32
GF = 3.50
FRONT_Z = 2.60                                          # enclosed dining wall (2.40 m front terrace)

HOST_DOOR = (4.40, 1.60, 2.38)
TERRACE_DOOR = (-0.40, 2.40, 2.40)
SERVICE_DOOR = (-4.40, 1.38, 2.28)

HOST_STAND_POS = (4.40, 0.00, 1.55)
KITCHEN_PASS_POS = (-2.40, 0.00, -1.25)
CHEF_PASS_POS = (-2.40, 0.00, -3.05)
WINE_BAR_POS = (3.60, 0.00, -2.60)
TERRACE_RAIL_POS = (-2.20, 0.00, 4.10)

LIGHTS = (
    (-3.20, 3.25, 0.40),
    (0.80, 3.25, 0.40),
    (4.20, 3.25, 0.40),
    (-2.80, 3.25, -3.40),
    (-2.40, 2.96, 3.80),
    (2.20, 2.96, 3.80),
)

# --- 1. Continuous 1.50 m stone skirt, interior dining floor & front terrace deck.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, 0.002, (FRONT_Z + S) / 2), (WX - 0.10, 0.004, S - FRONT_Z), m["concrete"])

# --- 2. Enclosed Pavilion Walls (z: -5.00..+2.60, y: 0..3.50 m).
front_gaps = [
    (HOST_DOOR[0], HOST_DOOR[1], 0.0, HOST_DOOR[2]),
    (TERRACE_DOOR[0], TERRACE_DOOR[1], 0.0, TERRACE_DOOR[2]),
    (-4.20, 3.20, 0.35, 2.55),
    (2.10, 1.80, 0.35, 2.55),
]
back_gaps = [(SERVICE_DOOR[0], SERVICE_DOOR[1], 0.0, SERVICE_DOOR[2]), (2.60, 2.40, 1.30, 2.40)]
side_gaps = [(-0.40, 2.60, 0.60, 2.55)]

b.wall("x", FRONT_Z - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, FRONT_Z - T, GF, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, FRONT_Z - T, GF, m["siding"], gaps=side_gaps, thick=T)

# Panoramic dining glazing & rear service door hood.
for gx, gw in ((-4.20, 3.20), (2.10, 1.80)):
    b.box((gx, 1.45, FRONT_Z - 0.16), (gw, 2.20, 0.035), m["glass"])
    b.box((gx, 1.45, FRONT_Z - 0.16), (0.05, 2.20, 0.06), m["trim"])
b.box((2.60, 1.85, N + 0.16), (2.40, 1.10, 0.035), m["glass"])
b.box((W + 0.16, 1.575, -0.40), (0.035, 1.95, 2.60), m["glass"])
b.box((E - 0.16, 1.575, -0.40), (0.035, 1.95, 2.60), m["glass"])
b.box((SERVICE_DOOR[0] - SERVICE_DOOR[1] / 2 - 0.44, 1.12, N - 0.045), (0.80, 2.22, 0.045), m["steel"])
b.box((SERVICE_DOOR[0], 2.48, N - 0.30), (1.90, 0.10, 0.60), m["roof"], solid=True)

# --- 3. Front Reservoir-View Pergola Terrace (z: +2.60..+5.00 m, open TERRACE_ENTRY at x=+4.40).
for px in (-6.34, -2.20, 2.20, 6.34):
    b.box((px, 1.60, S - 0.14), (0.16, 3.20, 0.16), m["trim"], solid=True)
b.box((0.0, 3.26, S - 0.14), (WX + 0.20, 0.18, 0.22), m["trim"], solid=True)
# Slatted cedar pergola beams spanning z = +2.60..+5.00 at y = 3.22 m.
for bx in range(-6, 7):
    b.box((bx * 1.00, 3.22, (FRONT_Z + S) / 2), (0.10, 0.16, S - FRONT_Z + 0.10), m["timber"])
# Low stone & glass terrace balustrade (open 1.80 m entry at x: +3.50..+5.30).
b.box((-1.40, 0.26, S - 0.14), (9.80, 0.52, 0.18), m["seam"], solid=True)
b.box((-1.40, 0.76, S - 0.14), (9.76, 0.48, 0.04), m["glass"])
b.box((-1.40, 1.02, S - 0.14), (9.80, 0.05, 0.07), m["trim"])
b.box((5.85, 0.26, S - 0.14), (1.10, 0.52, 0.18), m["seam"], solid=True)
b.box((5.85, 0.76, S - 0.14), (1.06, 0.48, 0.04), m["glass"])
for sx in (-1, 1):
    b.box((sx * (E - 0.14), 0.26, (FRONT_Z + S) / 2), (0.18, 0.52, S - FRONT_Z), m["seam"], solid=True)
    b.box((sx * (E - 0.14), 0.76, (FRONT_Z + S) / 2), (0.04, 0.48, S - FRONT_Z - 0.10), m["glass"])

# --- 4. Main Flat Roof with Raised Glazed Clerestory Monitor (distinctive pavilion silhouette!).
b.box((0.0, GF + 0.14, -1.20), (WX + 0.44, 0.28, 7.80), m["roof"], solid=True,
      faces={"bottom": m["timber"]})
# Raised clerestory monitor lantern (x: -5.20..+5.20, z: -2.60..+0.40, y: 3.78..4.85 m).
b.box((0.0, 4.30, -1.10), (10.40, 1.04, 3.00), m["trim"], solid=True)
b.box((0.0, 4.30, 0.42), (9.80, 0.76, 0.04), m["glass"])
b.box((0.0, 4.30, -2.62), (9.80, 0.76, 0.04), m["glass"])
b.box((0.0, 4.92, -1.10), (11.00, 0.22, 3.60), m["roof"], solid=True)

# --- 5. Interior: Host Podium, Open Show-Kitchen Pass & Wine Wall (all dining tables unbaked!).
# A) Host podium inside east arrival door (x: +3.20, z: +1.10).
b.box((3.20, 0.56, 1.10), (0.76, 1.12, 0.52), m["counter"])
b.box((3.20, 1.14, 1.10), (0.82, 0.05, 0.58), m["timber"])
b.hit((3.20, 0.58, 1.10), (0.82, 1.16, 0.58))

# B) Open show-kitchen pass (x: -5.60..-0.40, z: -2.55..-1.85) + rear stainless cooking line.
b.box((-3.00, 0.46, -2.20), (5.16, 0.92, 0.68), m["counter"])
b.box((-3.00, 0.94, -2.20), (5.22, 0.05, 0.74), m["concrete"])
b.hit((-3.00, 0.48, -2.20), (5.22, 0.96, 0.74))
b.box((-1.60, 0.44, -4.34), (4.00, 0.88, 0.64), m["steel"])
b.box((-1.60, 2.35, -4.30), (3.80, 0.48, 0.76), m["steel"])         # stainless show-kitchen hood
b.hit((-1.60, 0.46, -4.34), (4.04, 0.92, 0.68))

# C) East walnut wine-rack cabinet & service credenza (x: +5.54..+6.16, z: -4.20..-1.60).
b.box((5.85, 1.10, -2.90), (0.58, 2.20, 2.50), m["barrel"])
b.hit((5.85, 1.10, -2.90), (0.62, 2.20, 2.54))

# --- 6. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.24, 0.05, 0.24), m["trim"])
    b.box((lx, ly, lz), (0.16, 0.05, 0.16), m["lamp"])

b.done(
    "Damhead fine dining terrace: 13.0 x 10.0 m stone, dark-steel and cedar pavilion on a "
    "1.50 m hillside skirt with raised glazed clerestory roof monitor, 2.40 m-deep pergola "
    "reservoir-view terrace (+Z), 1.80 m terrace entry, 1.60 x 2.38 m host door, 2.40 x 2.40 m "
    "dining-to-terrace slider, 1.38 x 2.28 m rear kitchen service door, open show-kitchen pass, "
    "wine wall, and unbaked dining zones. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
