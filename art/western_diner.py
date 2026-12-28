"""Western road classic streamlined roadside diner (12.0 x 7.5 m brushed-stainless &
turquoise-enamel highway diner; pc-gemini-studio-003 Western road 12/12). Features a
stepped streamlined roof crown, continuous front ribbon windows, 0.85 m chrome-trimmed
entry canopy, long open lunch counter with pie case and coffee urns, rear kitchen
delivery door, and unbaked window-booth and counter-stool zones. No signage text.

Run with:  python art/build.py western_diner

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1136 total (764 seen, 372 solid-colonly); GLB 70904 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [12.32, 8.935, 4.665] m.
  - previews: front and back Workbench renders inspected; roof crown, stripes and doors clean.
  - Wall footprint: 12.00 x 7.50 m (x: -6.00..+6.00, z: -3.75..+3.75), level floor y=0.00 m.
  - Overhangs: side projections <= 0.18 m (<= 0.25 m); front streamlined entrance canopy
    projects 0.85 m (<= 1.00 m); rear kitchen hood 0.55 m.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR         centre (0.00, 0.00, +3.75), 1.50 x 2.32 m, faces +z (roadside entry)
      KITCHEN_DOOR centre (-4.10, 0.00, -3.75), 1.36 x 2.26 m, faces -z (rear kitchen)
  - Routes (0.70 x 1.80 m player):
      Wide 2.15 m+ customer promenade running full length between front window booths and
      the 7.20 m lunch counter; 1.75 m+ staff line behind counter to KITCHEN_DOOR.
  - Unbaked seating zones (open floor for game booths & counter stools):
      WEST_BOOTH_ZONE    = x[-5.50..-1.10], z[+1.90..+3.35]
      EAST_BOOTH_ZONE    = x[+1.10..+5.50], z[+1.90..+3.35]
      COUNTER_STOOL_LINE = x[-3.40..+3.40], z[+0.35], facing (0, 0, -1)
  - Reserved interaction positions (all >= 0.90 m apart):
      COUNTER_ORDER_A_POS = (-1.60, 0.00, +0.55), facing (0, 0, -1)
      COUNTER_ORDER_B_POS = (+1.60, 0.00, +0.55), facing (0, 0, -1)
      REGISTER_POS        = (+4.10, 0.00, +0.55), facing (0, 0, -1)
      SHORT_ORDER_COOK    = (0.00, 0.00, -2.05), facing (0, 0, +1)
  - LIGHTS:
      (-3.60, 2.96, +1.50), (0.00, 2.96, +1.50), (+3.60, 2.96, +1.50),
      (-2.20, 2.96, -1.80), (+2.20, 2.96, -1.80), (0.00, 2.52, +4.18)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#c2c9cc",      # brushed stainless-steel diner cladding
    "trim": "#3d858a",        # retro turquoise enamel accent bands
    "brick": "#b03d32",       # cherry-red diner stripe & stool-rail trim
    "footing": "#666562",     # concrete apron base
    "roof": "#7b848a",        # streamlined silver-grey stepped roof crown
    "steel": "#d4dce0",       # chrome trim moldings & stainless hood
    "iron": "#292c2f",        # window frames & griddle
    "counter": "#408085",     # turquoise enamel lunch counter front
    "concrete": "#e4dfd5",    # pale cream laminate counter top
    "floor": "#8d8d8a",       # terrazzo/checkerboard neutral diner floor
    "glass": "#223640",       # continuous ribbon diner windows
    "tin_yellow": "#d6a442",  # pie dome & mustard/condiment caddies
    "lamp": "#f8f0d6",        # warm retro diner pendants & canopy light
}

oc.reset()
SHINY = ("siding", "trim", "brick", "roof", "steel", "glass", "lamp")
m = {role: oc.mat(role, c, rough=0.30 if role in ("siding", "steel") else (0.38 if role in SHINY else 0.88))
     for role, c in COLOURS.items()}
b = Build("western_diner")

WX, WZ = 12.0, 7.5
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.00..+6.00, z: -3.75..+3.75
T = 0.26
GF = 3.20

DOOR = (0.00, 1.50, 2.32)
KITCHEN_DOOR = (-4.10, 1.36, 2.26)

COUNTER_ORDER_A_POS = (-1.60, 0.00, 0.55)
COUNTER_ORDER_B_POS = (1.60, 0.00, 0.55)
REGISTER_POS = (4.10, 0.00, 0.55)
SHORT_ORDER_COOK = (0.00, 0.00, -2.05)

LIGHTS = (
    (-3.60, 2.96, 1.50),
    (0.00, 2.96, 1.50),
    (3.60, 2.96, 1.50),
    (-2.20, 2.96, -1.80),
    (2.20, 2.96, -1.80),
    (0.00, 2.52, 4.18),
)

# --- 1. Concrete plinth & terrazzo diner floor.
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Stainless-Steel Diner Walls with Continuous Front Ribbon Windows!
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-3.55, 4.10, 0.90, 2.35),
    (3.55, 4.10, 0.90, 2.35),
]
back_gaps = [(KITCHEN_DOOR[0], KITCHEN_DOOR[1], 0.0, KITCHEN_DOOR[2]), (2.40, 2.00, 1.40, 2.30)]
side_gaps = [(1.25, 3.40, 0.90, 2.35)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)

# Retro turquoise & red horizontal enamel trim stripes wrapping the diner (split clear of doors!).
b.box((-3.55, 0.45, S + 0.015), (4.80, 0.22, 0.03), m["trim"])
b.box((3.55, 0.45, S + 0.015), (4.80, 0.22, 0.03), m["trim"])
b.box((0.0, 2.78, S + 0.02), (WX + 0.06, 0.26, 0.04), m["trim"])
b.box((0.0, 2.98, S + 0.025), (WX + 0.08, 0.10, 0.04), m["brick"])
for sx in (-1, 1):
    b.box((sx * (E + 0.02), 2.78, 0.0), (0.04, 0.26, WZ + 0.06), m["trim"])
    b.box((sx * (E + 0.025), 2.98, 0.0), (0.04, 0.10, WZ + 0.08), m["brick"])

# Ribbon glazing & streamlined chrome-banded entrance canopy (0.85 m <= 1.00 m).
for gx in (-3.55, 3.55):
    b.box((gx, 1.625, S - 0.13), (4.10, 1.45, 0.03), m["glass"])
    b.box((gx, 1.625, S - 0.13), (0.05, 1.45, 0.06), m["steel"])
b.box((W + 0.13, 1.625, 1.25), (0.03, 1.45, 3.40), m["glass"])
b.box((E - 0.13, 1.625, 1.25), (0.03, 1.45, 3.40), m["glass"])
b.box((2.40, 1.85, N + 0.13), (2.00, 0.90, 0.03), m["glass"])
b.box((0.0, 2.60, S + 0.425), (2.60, 0.22, 0.85), m["steel"], solid=True)
b.box((0.0, 2.60, S + 0.865), (2.64, 0.09, 0.03), m["brick"])
b.box((KITCHEN_DOOR[0] - KITCHEN_DOOR[1] / 2 - 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["steel"])
b.box((KITCHEN_DOOR[0], 2.44, N - 0.28), (1.80, 0.10, 0.55), m["roof"], solid=True)

# --- 3. Streamlined Stepped Barrel-Style Diner Roof Crown & Stainless Kitchen Vent!
b.box((0.0, GF + 0.12, 0.0), (WX + 0.32, 0.24, WZ + 0.32), m["steel"], solid=True,
      faces={"top": m["roof"]})
# Tapered streamlined diner roof crown (prism from 11.4 x 6.8 m up to 10.2 x 4.6 m at y = 3.96 m).
b.seen.prism((0.0, 0.0, GF + 0.24, 11.40, 6.80), (0.0, 0.0, GF + 0.76, 10.20, 4.60), m["roof"])
b.hit((0.0, GF + 0.46, 0.0), (10.00, 0.44, 4.40))
b.box((-1.60, GF + 0.95, -2.40), (0.90, 0.55, 0.90), m["steel"], solid=True)  # kitchen exhaust fan

# --- 4. Interior: Long Turquoise Lunch Counter, Pie Dome, Coffee Urns & Back-Bar Griddle.
# A) Long lunch counter (x: -3.40..+4.40, z: -0.95..-0.25; leaves >2.15 m front promenade!).
b.box((0.50, 0.48, -0.60), (7.76, 0.96, 0.64), m["counter"])
b.box((0.50, 0.98, -0.60), (7.84, 0.05, 0.72), m["concrete"])
b.box((-1.40, 1.18, -0.60), (0.48, 0.34, 0.40), m["tin_yellow"])    # glass pie display case
b.box((3.95, 1.10, -0.60), (0.34, 0.22, 0.28), m["steel"])          # chrome cash register
b.hit((0.50, 0.50, -0.60), (7.84, 1.00, 0.72))
# B) Rear stainless short-order griddle & coffee urn line (x: -2.40..+4.20, z: -3.48..-2.82).
b.box((0.90, 0.44, -3.15), (6.56, 0.88, 0.62), m["steel"])
b.box((-0.60, 0.94, -3.15), (2.20, 0.08, 0.52), m["iron"])          # flat-top diner griddle
b.box((-0.60, 2.35, -3.10), (3.40, 0.48, 0.76), m["steel"])         # stainless extractor hood
b.seen.lathe((2.60, 3.15), [(0.88, 0.16), (1.34, 0.16), (1.38, 0.11)], 10, m["steel"])  # coffee urn
b.hit((0.90, 0.46, -3.15), (6.60, 0.92, 0.66))

# --- 5. Practical retro diner lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.30, 0.08, 0.22), m["lamp"])

b.done(
    "Western road roadside diner: 12.0 x 7.5 m streamlined brushed-stainless and turquoise "
    "enamel highway diner with stepped roof crown, continuous front ribbon windows, 0.85 m "
    "chrome-trimmed entrance canopy, 1.50 x 2.32 m front door, 1.36 x 2.26 m rear kitchen "
    "door, 7.80 m lunch counter with pie case, back-bar griddle and coffee urn, and unbaked "
    "booth/stool zones. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
