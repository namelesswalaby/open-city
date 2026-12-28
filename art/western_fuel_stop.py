"""Western road rural fuel stop & forecourt canopy (8.0 x 5.0 m pay-kiosk with 4.40 m
deep drive-through fuel canopy & dual pump island; pc-gemini-studio-003 Western road 11/12).
Features a high-clearance (3.85 m) banded retro forecourt canopy over two unbranded
diesel/petrol dispensers on a concrete island, a bright glazed pay-kiosk with checkout
counter, motor-oil/snack shelf, and rear staff exit. No branding or posters.

Run with:  python art/build.py western_fuel_stop

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 972 total (636 seen, 336 solid-colonly); GLB 63220 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [8.5, 9.61, 4.59] m.
  - previews: front and back Workbench renders inspected; forecourt canopy, pumps and doors clean.
  - Wall footprint: 8.00 x 5.00 m enclosed pay-kiosk (x: -4.00..+4.00, z: -2.50..+2.50),
    plus 4.40 m working drive-through forecourt canopy (z: +2.50..+6.90, clear head height
    3.85 m) over concrete pump island at z=+5.00 m; level ground y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); working forecourt canopy projects 4.40 m (+Z)
    for drive-through fuelling clearance.
  - Doors (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      DOOR      centre (+1.65, 0.00, +2.50), 1.44 x 2.30 m, faces +z (forecourt pay-shop)
      REAR_DOOR centre (+2.20, 0.00, -2.50), 1.34 x 2.26 m, faces -z (rear staff/restroom)
  - Routes (0.70 x 1.80 m player):
      2.10 m+ open forecourt walk between pump island and kiosk; 2.10 m clear interior
      circulation from DOOR past checkout counter and motor-oil rack to REAR_DOOR.
  - Reserved interaction positions (all >= 0.90 m apart):
      PUMP_WEST_POS   = (-1.65, 0.00, +4.00), facing (0, 0, +1)
      PUMP_EAST_POS   = (+1.65, 0.00, +4.00), facing (0, 0, +1)
      PAY_COUNTER_POS = (-1.10, 0.00, +0.90), facing (0, 0, -1)
      CLERK_TILL_POS  = (-1.10, 0.00, -1.10), facing (0, 0, +1)
      OIL_SHELF_POS   = (+2.40, 0.00, +0.20), facing (+1, 0, 0)
  - LIGHTS:
      (-1.50, 2.95, +0.40), (+1.80, 2.95, +0.40), (-2.20, 3.78, +4.80),
      (0.00, 3.78, +4.80), (+2.20, 3.78, +4.80)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#e2dfd6",      # retro enamel-white blockwork kiosk
    "brick": "#a8382c",       # classic rural station red fascia stripe & pumps
    "footing": "#6a6864",     # concrete forecourt slab base
    "concrete": "#b2b0a9",    # brushed concrete forecourt & pump island curb
    "roof": "#494f55",        # flat dark membrane roof & canopy top
    "trim": "#2c3136",        # dark anodized storefront frames
    "steel": "#b8c0c4",       # pump nozzles, bollards & canopy columns
    "iron": "#282b2e",        # pump hoses & display screens
    "counter": "#465156",     # pay-kiosk counter body
    "timber": "#82613e",      # counter top
    "floor": "#8d8c87",       # tiled kiosk floor
    "glass": "#243640",       # wide forecourt-watching shopfront glass
    "tin_yellow": "#d4a238",  # motor-oil cans & safety curb caps
    "tin_blue": "#376485",    # windshield-wash cans
    "lamp": "#f8f2de",        # bright forecourt canopy downlights
}

oc.reset()
SHINY = ("glass", "roof", "steel", "iron", "brick", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_fuel_stop")

WX, WZ = 8.0, 5.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.00..+4.00, z: -2.50..+2.50
T = 0.26
GF = 3.15

DOOR = (1.65, 1.44, 2.30)
REAR_DOOR = (2.20, 1.34, 2.26)

PUMP_WEST_POS = (-1.65, 0.00, 4.00)
PUMP_EAST_POS = (1.65, 0.00, 4.00)
PAY_COUNTER_POS = (-1.10, 0.00, 0.90)
CLERK_TILL_POS = (-1.10, 0.00, -1.10)
OIL_SHELF_POS = (2.40, 0.00, 0.20)

LIGHTS = (
    (-1.50, 2.95, 0.40),
    (1.80, 2.95, 0.40),
    (-2.20, 3.78, 4.80),
    (0.00, 3.78, 4.80),
    (2.20, 3.78, 4.80),
)

# --- 1. Kiosk floor slab & forecourt concrete pad (z: -2.50..+6.90 m).
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, -0.12, S + 2.20), (WX + 0.40, 0.24, 4.40), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# --- 2. Pay-Kiosk Walls (0..3.15 m) with Wide Forecourt-Watching Shopfront Glass.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), (-1.50, 3.60, 0.55, 2.35)]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2])]
side_gaps = [(0.30, 2.00, 0.90, 2.30)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
# Kiosk flat roof & red retro fascia band.
b.box((0.0, GF + 0.16, 0.0), (WX + 0.44, 0.32, WZ + 0.36), m["siding"], solid=True,
      faces={"top": m["roof"]})
b.box((0.0, GF + 0.16, S + 0.19), (WX + 0.46, 0.14, 0.03), m["brick"])

# Glazing & open doors.
b.box((-1.50, 1.45, S - 0.13), (3.60, 1.80, 0.03), m["glass"])
b.box((-1.50, 1.45, S - 0.13), (0.05, 1.80, 0.06), m["trim"])
b.box((W + 0.13, 1.60, 0.30), (0.03, 1.40, 2.00), m["glass"])
b.box((E - 0.13, 1.60, 0.30), (0.03, 1.40, 2.00), m["glass"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.44, 1.13, S + 0.045), (0.80, 2.24, 0.045), m["trim"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["trim"])

# --- 3. Working Drive-Through Forecourt Fuel Canopy (3.85 m clear) & Dual Pump Island!
CAN_Z0, CAN_Z1 = S, S + 4.40
b.box((0.0, 4.10, (CAN_Z0 + CAN_Z1) / 2), (WX + 0.44, 0.50, CAN_Z1 - CAN_Z0), m["siding"], solid=True,
      faces={"top": m["roof"]})
# Iconic red retro station stripe wrapping canopy fascia (blank, no brand text).
b.box((0.0, 4.06, CAN_Z1 + 0.015), (WX + 0.46, 0.18, 0.03), m["brick"])
for sx in (-1, 1):
    b.box((sx * (E + 0.235), 4.06, (CAN_Z0 + CAN_Z1) / 2), (0.03, 0.18, CAN_Z1 - CAN_Z0 + 0.02), m["brick"])

# Concrete pump island at z = +5.00 m (x: -2.90..+2.90, z: +4.55..+5.45) + 2 canopy steel columns.
b.box((0.0, 0.08, 5.00), (5.80, 0.16, 0.90), m["concrete"], solid=True)
for cx in (-2.55, 2.55):
    b.box((cx, 1.98, 5.00), (0.24, 3.74, 0.24), m["steel"], solid=True)
# Two unbranded retro diesel/petrol fuel dispensers on the island (x = -1.35 and +1.35).
for px in (-1.35, 1.35):
    b.box((px, 0.92, 5.00), (0.74, 1.52, 0.50), m["brick"])
    b.box((px, 1.32, 5.00), (0.64, 0.42, 0.54), m["siding"])        # blank meter dial housing
    b.box((px, 1.32, 5.00), (0.42, 0.24, 0.56), m["iron"])          # meter readout screen
    b.box((px + 0.40, 0.98, 5.00), (0.08, 0.52, 0.10), m["iron"])   # nozzle & hose hang
    b.hit((px, 0.92, 5.00), (0.80, 1.56, 0.58))

# --- 4. Pay-Kiosk Interior: Checkout Counter & Motor-Oil / Snack Rack.
b.box((-1.15, 0.44, -0.15), (2.70, 0.88, 0.60), m["counter"])
b.box((-1.15, 0.90, -0.15), (2.74, 0.04, 0.64), m["timber"])
b.box((-0.45, 1.00, -0.15), (0.34, 0.16, 0.26), m["iron"])          # pay till
b.hit((-1.15, 0.46, -0.15), (2.74, 0.92, 0.64))
b.box((3.42, 0.72, 0.20), (0.50, 1.44, 1.90), m["steel"])           # motor oil & washer fluid rack
b.box((3.40, 1.04, -0.20), (0.42, 0.22, 0.70), m["tin_yellow"])
b.box((3.40, 1.04, 0.60), (0.42, 0.22, 0.70), m["tin_blue"])
b.hit((3.42, 0.72, 0.20), (0.54, 1.44, 1.94))

# --- 5. Practical kiosk & forecourt canopy downlights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.36, 0.06, 0.20), m["lamp"])

b.done(
    "Western road rural fuel stop: 8.0 x 5.0 m enamel-white pay-kiosk with retro red fascia "
    "stripe, 4.40 m drive-through forecourt canopy (3.85 m clear height), concrete pump "
    "island with two unbranded fuel dispensers, 1.44 x 2.30 m front door, 1.34 x 2.26 m rear "
    "staff door, checkout counter, and motor-oil rack. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
