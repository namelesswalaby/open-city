"""Western road tractor & implement repair shop (11.0 x 10.0 m corrugated-steel high-bay
workshop with stepped east parts-counter annex; pc-gemini-studio-003 Western road 10/12).
Features a 3.80 x 3.60 m front service bay, 3.20 x 3.40 m rear yard bay, overhead yellow
gantry hoist beam, west mechanic's workbench & tool chest, and a separate east customer
parts-counter entrance.

Run with:  python art/build.py western_tractor_repair

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1380 total (840 seen, 540 solid-colonly); GLB 84256 bytes; build_seconds 0.08 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [11.44, 10.93, 6.17] m.
  - previews: front and back Workbench renders inspected; stepped roof, bays and doors clean.
  - Wall footprint: 11.00 x 10.00 m stepped plan (main high bay x: -5.50..+2.60, eaves
    4.40 m; east parts annex x: +2.60..+5.50, eaves 3.10 m), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front/rear eaves 0.24 m; parts door hood 0.65 m.
  - Doors & bays (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      SERVICE_BAY centre (-1.40, 0.00, +5.00), 3.80 x 3.60 m, faces +z (tractor drive-in)
      REAR_BAY    centre (-1.40, 0.00, -5.00), 3.20 x 3.40 m, faces -z (rear yard bay)
      PARTS_DOOR  centre (+4.00, 0.00, +5.00), 1.40 x 2.28 m, faces +z (customer parts)
      BAY_PASS    centre (+2.60, 0.00, -1.80), 1.44 x 2.30 m (interior annex to bay)
  - Routes (0.70 x 1.80 m player):
      Unobstructed 5.80 m wide drive-through repair bay (x: -4.25..+2.40) from SERVICE_BAY
      to REAR_BAY; 2.20 m clear parts lobby leading to PARTS_COUNTER and through BAY_PASS.
  - Reserved interaction positions (all >= 0.90 m apart):
      PARTS_COUNTER_POS = (+4.00, 0.00, +2.05), facing (0, 0, -1)
      PARTS_CLERK_POS   = (+4.00, 0.00, -0.05), facing (0, 0, +1)
      WORKBENCH_POS     = (-3.45, 0.00, +0.40), facing (-1, 0, 0)
      HOIST_BAY_POS     = (-1.40, 0.00, +0.40), facing (0, 0, +1)
  - LIGHTS:
      (-1.40, 4.10, +2.20), (-1.40, 4.10, -2.20), (+4.00, 2.86, +2.40),
      (+4.00, 2.86, -2.20), (-1.40, 3.92, +5.30)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#7b848b",      # weathered corrugated steel workshop cladding
    "footing": "#5b5a58",     # oil-stained concrete slab base
    "concrete": "#9f9c95",    # concrete service bay floor & bollards
    "roof": "#495158",        # dark ribbed steel roofs
    "galv": "#96a0a6",        # rolled shutter boxes & parts shelving
    "steel": "#b5bfc4",       # steel workbench top & press frame
    "iron": "#292c2f",        # structural I-columns & frames
    "trim": "#3b4c5c",        # slate-blue workshop trim & parts door
    "tin_yellow": "#d19b2e",  # safety-yellow overhead gantry hoist I-beam
    "brick": "#9e362a",       # red mechanic's rolling tool chest
    "tin_blue": "#355d7a",    # hydraulic oil drums
    "glass": "#24353e",       # parts shop & high clerestory glazing
    "lamp": "#f6f0dc",        # high-bay workshop lamps
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_tractor_repair")

WX, WZ = 11.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.50..+5.50, z: -5.00..+5.00
BXE = 2.60                                              # high bay x:-5.50..+2.60, annex +2.60..+5.50
T = 0.28
BAY_H = 4.40
BAY_RISE = 1.40
ANNEX_H = 3.10

SERVICE_BAY = (-1.40, 3.80, 3.60)
REAR_BAY = (-1.40, 3.20, 3.40)
PARTS_DOOR = (4.00, 1.40, 2.28)
BAY_PASS = (-1.80, 1.44, 2.30)

PARTS_COUNTER_POS = (4.00, 0.00, 2.05)
PARTS_CLERK_POS = (4.00, 0.00, -0.05)
WORKBENCH_POS = (-3.45, 0.00, 0.40)
HOIST_BAY_POS = (-1.40, 0.00, 0.40)

LIGHTS = (
    (-1.40, 4.10, 2.20),
    (-1.40, 4.10, -2.20),
    (4.00, 2.86, 2.40),
    (4.00, 2.86, -2.20),
    (-1.40, 3.92, 5.30),
)

# --- 1. Concrete workshop slab.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# --- 2. Main High-Bay Workshop Walls (x: -5.50..+2.60, y: 0..4.40 m).
b.wall("x", S - T / 2, W, BXE, BAY_H, m["siding"],
       gaps=[(SERVICE_BAY[0], SERVICE_BAY[1], 0.0, SERVICE_BAY[2])], thick=T)
b.wall("x", N + T / 2, W, BXE, BAY_H, m["siding"],
       gaps=[(REAR_BAY[0], REAR_BAY[1], 0.0, REAR_BAY[2])], thick=T)
b.wall("z", W + T / 2, N + T, S - T, BAY_H, m["siding"],
       gaps=[(-2.20, 2.00, 2.60, 3.55), (2.20, 2.00, 2.60, 3.55)], thick=T)
# Interior wall between high bay and east parts annex (open BAY_PASS at z=-1.80).
b.wall("z", BXE - T / 2, N + T, S - T, BAY_H, m["siding"],
       gaps=[(BAY_PASS[0], BAY_PASS[1], 0.0, BAY_PASS[2]), (2.00, 1.60, 1.15, 2.25)], thick=T)

# --- 3. Lower East Parts-Counter Lean-To Annex (x: +2.60..+5.50, y: 0..3.10 m).
b.wall("x", S - T / 2, BXE, E, ANNEX_H, m["siding"],
       gaps=[(PARTS_DOOR[0], PARTS_DOOR[1], 0.0, PARTS_DOOR[2])], thick=T)
b.wall("x", N + T / 2, BXE, E, ANNEX_H, m["siding"], gaps=[(4.05, 1.40, 1.25, 2.25)], thick=T)
b.wall("z", E - T / 2, N + T, S - T, ANNEX_H, m["siding"],
       gaps=[(2.20, 1.80, 1.05, 2.25), (-1.80, 1.60, 1.25, 2.25)], thick=T)

# Glazing, shutter housings & safety bollards.
for wz in (-2.20, 2.20):
    b.box((W + 0.14, 3.075, wz), (0.03, 0.95, 2.00), m["glass"])
b.box((BXE - 0.14, 1.70, 2.00), (0.03, 1.10, 1.60), m["glass"])     # internal viewing window to bay
b.box((4.05, 1.75, N + 0.14), (1.40, 1.00, 0.03), m["glass"])
b.box((E - 0.14, 1.65, 2.20), (0.03, 1.20, 1.80), m["glass"])
b.box((E - 0.14, 1.75, -1.80), (0.03, 1.00, 1.60), m["glass"])
b.box((SERVICE_BAY[0], 3.82, S + 0.14), (SERVICE_BAY[1] + 0.34, 0.40, 0.30), m["galv"])
b.box((REAR_BAY[0], 3.60, N - 0.14), (REAR_BAY[1] + 0.34, 0.36, 0.28), m["galv"])
for bx in (SERVICE_BAY[0] - SERVICE_BAY[1] / 2 - 0.10, SERVICE_BAY[0] + SERVICE_BAY[1] / 2 + 0.10):
    b.box((bx, 0.48, S + 0.16), (0.16, 0.96, 0.16), m["tin_yellow"], solid=True)
# Parts door leaf & canopy hood.
b.box((PARTS_DOOR[0] + PARTS_DOOR[1] / 2 + 0.42, 1.12, S + 0.045), (0.78, 2.22, 0.045), m["trim"])
b.slab([(PARTS_DOOR[0] - 0.88, S + 0.65), (PARTS_DOOR[0] + 0.88, S + 0.65),
        (PARTS_DOOR[0] + 0.88, S), (PARTS_DOOR[0] - 0.88, S)],
       2.44, 2.66, m["roof"], solid=True,
       bottom_y=[2.44, 2.44, 2.60, 2.60], top_y=[2.50, 2.50, 2.66, 2.66])

# --- 4. Stepped Roofs: Main Gable over High Bay + Lean-To Monopitch over East Annex.
BAY_W = BXE - W
BAY_CX = (W + BXE) / 2                                  # -1.45 m
Y_RIDGE = BAY_H + BAY_RISE                              # 5.80 m
SLOPE = BAY_RISE / (BAY_W / 2)
RZ = WZ / 2 + 0.24
R_THICK = 0.09
b.gable((BAY_CX, BAY_H, 0.0), (BAY_W, WZ), BAY_RISE, m["siding"], ridge="z", ends=m["siding"], solid=False)
XL = W - 0.22
YL = Y_RIDGE - SLOPE * (BAY_CX - XL)
b.slab([(XL, RZ), (BAY_CX, RZ), (BAY_CX, -RZ), (XL, -RZ)],
       YL, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[YL, Y_RIDGE, Y_RIDGE, YL], top_y=[YL + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, YL + R_THICK])
b.slab([(BAY_CX, RZ), (BXE + 0.16, RZ), (BXE + 0.16, -RZ), (BAY_CX, -RZ)],
       BAY_H - 0.10, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, BAY_H - 0.06, BAY_H - 0.06, Y_RIDGE],
       top_y=[Y_RIDGE + R_THICK, BAY_H + 0.03, BAY_H + 0.03, Y_RIDGE + R_THICK])
# East annex monopitch roof sloping from y=3.65 at BXE down to y=3.05 at E+0.22 + end spandrels.
for gz in (S - T / 2, N + T / 2):
    b.slab([(BXE, gz + T / 2), (E, gz + T / 2), (E, gz - T / 2), (BXE, gz - T / 2)],
           ANNEX_H, 3.65, m["siding"], solid=True,
           bottom_y=[ANNEX_H, ANNEX_H, ANNEX_H, ANNEX_H],
           top_y=[3.65, ANNEX_H + 0.02, ANNEX_H + 0.02, 3.65])
b.slab([(BXE, RZ), (E + 0.22, RZ), (E + 0.22, -RZ), (BXE, -RZ)],
       3.02, 3.74, m["roof"], solid=True,
       bottom_y=[3.65, 3.05, 3.05, 3.65], top_y=[3.74, 3.14, 3.14, 3.74])

# --- 5. Interior: Overhead Yellow Gantry Hoist Beam, Workbench, Oil Drums & Parts Counter.
# A) Overhead safety-yellow gantry hoist I-beam spanning high bay at y = 3.92 m.
b.box((BAY_CX, 3.92, 0.20), (BAY_W - 0.60, 0.28, 0.18), m["tin_yellow"])
b.box((-1.40, 3.68, 0.20), (0.36, 0.24, 0.28), m["iron"])          # chain hoist trolley
# B) West wall heavy steel workbench, red tool chest & blue hydraulic oil drums.
b.box((-4.78, 0.45, 0.60), (0.76, 0.90, 3.20), m["steel"])
b.box((-4.78, 0.56, -1.65), (0.64, 1.12, 0.94), m["brick"])        # red mechanic's tool chest
for dz in (-2.95, -3.65):
    b.seen.lathe((-4.78, -dz), [(0.0, 0.29), (0.90, 0.29)], 10, m["tin_blue"])
b.hit((-4.78, 0.56, -0.90), (0.82, 1.12, 6.20))
# C) East annex parts counter (x: +2.90..+5.18, z: +0.65..+1.25) & rear parts shelving.
b.box((4.04, 0.46, 0.95), (2.24, 0.92, 0.56), m["trim"])
b.box((4.04, 0.94, 0.95), (2.28, 0.04, 0.60), m["steel"])
b.hit((4.04, 0.48, 0.95), (2.28, 0.96, 0.60))
b.box((4.90, 0.90, -2.80), (0.54, 1.80, 2.80), m["galv"])          # spare parts racking
b.hit((4.90, 0.90, -2.80), (0.58, 1.80, 2.84))

# --- 6. Practical workshop lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.36, 0.08, 0.16), m["lamp"])

b.done(
    "Western road tractor repair shop: 11.0 x 10.0 m stepped corrugated-steel high-bay "
    "workshop with east parts-counter lean-to annex, 3.80 x 3.60 m front service bay with "
    "safety bollards, 3.20 x 3.40 m rear yard bay, overhead yellow gantry hoist beam, west "
    "workbench/tool chest/oil drums, and separate 1.40 x 2.28 m parts shop entrance. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
