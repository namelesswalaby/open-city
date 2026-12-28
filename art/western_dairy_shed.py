"""Western road working dairy milking shed (8.0 x 12.0 m whitewashed concrete-block &
corrugated-iron parlour with continuous ridge vent; pc-gemini-studio-003 Western road 7/12).
Separates a clean front milkroom housing a stainless bulk cooler tank from a rear
walk-through milking parlour with tubular steel stalls, central pit drain, and wide
stock entry/exit gates. No animals or scripted equipment.

Run with:  python art/build.py western_dairy_shed

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1632 total (1008 seen, 624 solid-colonly); GLB 98088 bytes; build_seconds 0.10 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [8.44, 12.89, 5.28] m.
  - previews: front and back Workbench renders inspected; ridge vent, milkroom and stock gates clean.
  - Wall footprint: 8.00 x 12.00 m (x: -4.00..+4.00, z: -6.00..+6.00), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front/rear eaves 0.24 m; front milkroom
    door hood 0.65 m (<= 1.00 m).
  - Doors & gates (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      MILKROOM_DOOR centre (+1.90, 0.00, +6.00), 1.44 x 2.30 m, faces +z (tanker/staff)
      PARLOUR_DOOR  centre (+1.90, 0.00, +2.00), 1.36 x 2.26 m (interior milkroom-parlour)
      STOCK_IN      centre (-1.40, 0.00, -6.00), 2.20 x 2.50 m, faces -z (rear stock entry)
      STOCK_OUT     centre (+1.80, 0.00, -6.00), 2.20 x 2.50 m, faces -z (rear stock exit)
  - Routes (0.70 x 1.80 m player):
      2.10 m+ clear access from MILKROOM_DOOR past stainless bulk tank through PARLOUR_DOOR
      into the 2.20 m central parlour aisle straight to rear stock gates.
  - Reserved interaction positions (all >= 0.90 m apart):
      BULK_TANK_VALVE_POS = (+0.10, 0.00, +4.00), facing (-1, 0, 0)
      WASH_TROUGH_POS     = (+2.60, 0.00, +3.60), facing (+1, 0, 0)
      PARLOUR_AISLE_POS   = (+0.20, 0.00, -1.80), facing (-1, 0, 0)
  - LIGHTS:
      (+1.20, 2.96, +4.00), (-2.00, 2.96, +4.00), (0.00, 3.05, -0.50),
      (0.00, 3.05, -3.80), (+1.90, 2.50, +6.38)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#dfddd6",      # hygienic whitewashed concrete blockwork
    "upper": "#c4cac8",       # pale galvanized upper cladding
    "footing": "#6b6862",     # concrete apron base
    "concrete": "#b7b4ac",    # sills, lintels & parlour curbs
    "roof": "#737d85",        # corrugated galvanized roof & ridge vent
    "galv": "#929ca2",        # tubular milking stalls & canopies
    "steel": "#bcc5ca",       # stainless bulk milk cooler tank & wash sink
    "iron": "#2c2f32",        # frames & hardware
    "trim": "#3d596b",        # slate-blue dairy door & milkroom trim
    "floor": "#7d7f7c",       # washdown non-slip concrete floor
    "dark": "#1d2022",        # central floor drainage channel
    "glass": "#263740",       # high parlour & milkroom windows
    "lamp": "#f5f0de",        # bright moisture-proof dairy strip lights
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.32 if role == "steel" else (0.38 if role in SHINY else 0.88))
     for role, c in COLOURS.items()}
b = Build("western_dairy_shed")

WX, WZ = 8.0, 12.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.00..+4.00, z: -6.00..+6.00
T = 0.28
BLOCK_H = 1.65
EAVES = 3.30
RISE = 1.35
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE                                  # 4.65 m (ridge along Z)

MILKROOM_DOOR = (1.90, 1.44, 2.30)
PARLOUR_DOOR = (1.90, 1.36, 2.26)
STOCK_IN = (-1.40, 2.20, 2.50)
STOCK_OUT = (1.80, 2.20, 2.50)

BULK_TANK_VALVE_POS = (0.10, 0.00, 4.00)
WASH_TROUGH_POS = (2.60, 0.00, 3.60)
PARLOUR_AISLE_POS = (0.20, 0.00, -1.80)

LIGHTS = (
    (1.20, 2.96, 4.00),
    (-2.00, 2.96, 4.00),
    (0.00, 3.05, -0.50),
    (0.00, 3.05, -3.80),
    (1.90, 2.50, 6.38),
)

def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

# --- 1. Concrete washdown floor & central parlour drain.
b.box((0.0, -0.12, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.20, 0.002, -2.00), (0.28, 0.004, 7.20), m["dark"])

# --- 2. Two-band Dairy Walls: Whitewashed Blockwork (0..1.65 m) + Galvanized Upper (1.65..3.30 m).
front_gaps = [(MILKROOM_DOOR[0], MILKROOM_DOOR[1], 0.0, MILKROOM_DOOR[2]), (-1.50, 1.80, 1.35, 2.30)]
back_gaps = [(STOCK_IN[0], STOCK_IN[1], 0.0, STOCK_IN[2]), (STOCK_OUT[0], STOCK_OUT[1], 0.0, STOCK_OUT[2])]
side_gaps = [(-3.60, 1.80, 1.75, 2.55), (-0.40, 1.80, 1.75, 2.55), (3.60, 1.60, 1.40, 2.35)]

for y0, y1, mat in ((0.0, BLOCK_H, m["siding"]), (BLOCK_H, EAVES, m["upper"])):
    b.wall("x", S - T / 2, W, E, y1, mat, gaps=_clip_gaps(front_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("x", N + T / 2, W, E, y1, mat, gaps=_clip_gaps(back_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", W + T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(side_gaps, y0, y1), thick=T, bottom=y0)
    b.wall("z", E - T / 2, N + T, S - T, y1, mat, gaps=_clip_gaps(side_gaps, y0, y1), thick=T, bottom=y0)

# Glazing, open milkroom door leaf & canopy hood.
b.box((-1.50, 1.825, S - 0.14), (1.80, 0.95, 0.03), m["glass"])
for sz, sw, ss, sh in side_gaps:
    b.box((W + 0.14, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])
    b.box((E - 0.14, (ss + sh) / 2, sz), (0.03, sh - ss, sw), m["glass"])
b.box((MILKROOM_DOOR[0] + MILKROOM_DOOR[1] / 2 + 0.44, 1.13, S + 0.045), (0.80, 2.24, 0.045), m["trim"])
b.slab([(MILKROOM_DOOR[0] - 0.88, S + 0.65), (MILKROOM_DOOR[0] + 0.88, S + 0.65),
        (MILKROOM_DOOR[0] + 0.88, S), (MILKROOM_DOOR[0] - 0.88, S)],
       2.46, 2.68, m["galv"], solid=True,
       bottom_y=[2.46, 2.46, 2.62, 2.62], top_y=[2.52, 2.52, 2.68, 2.68])

# --- 3. Corrugated Gable Roof (ridge="z") with Continuous Raised Ventilation Ridge Monitor!
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["upper"], ridge="z", ends=m["upper"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.24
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
# Continuous raised ridge ventilator cap over milking parlour (z: -5.20..+1.80).
b.box((0.0, Y_RIDGE + 0.34, -1.70), (1.10, 0.10, 7.00), m["galv"], solid=True)
for vz in (-4.80, -2.60, -0.40, 1.40):
    b.box((-0.44, Y_RIDGE + 0.16, vz), (0.06, 0.32, 0.06), m["iron"])
    b.box((0.44, Y_RIDGE + 0.16, vz), (0.06, 0.32, 0.06), m["iron"])

# --- 4. Interior: Front Milkroom (Stainless Bulk Cooler Tank) & Rear Milking Parlour Stalls.
# Divider wall at z = +2.00 separating clean milkroom (+2.00..+5.72) from milking parlour (-5.72..+2.00).
b.wall("x", 2.00, W + T, E - T, 3.10, m["siding"],
       gaps=[(PARLOUR_DOOR[0], PARLOUR_DOOR[1], 0.0, PARLOUR_DOOR[2])], thick=0.16)
# Stainless bulk milk cooler tank in west milkroom (x: -3.45..-0.95, z: +3.10..+4.90).
b.box((-2.20, 0.72, 4.00), (2.40, 1.24, 1.60), m["steel"])
b.box((-2.20, 1.42, 4.00), (0.56, 0.18, 0.56), m["galv"])          # tank top agitator hatch
b.hit((-2.20, 0.72, 4.00), (2.44, 1.44, 1.64))
# Milkroom stainless wash sink along east wall (x: +3.12..+3.70, z: +3.00..+4.20).
b.box((3.41, 0.44, 3.60), (0.56, 0.88, 1.16), m["steel"])
b.hit((3.41, 0.44, 3.60), (0.58, 0.88, 1.20))

# Parlour tubular galvanized stall divider rail along west bay (x = -1.20, z: -4.20..+0.80)
# leaving wide 2.60 m+ central-east parlour walkway!
for sz in (-4.00, -2.40, -0.80, 0.80):
    b.box((-1.20, 0.65, sz), (0.06, 1.30, 0.06), m["iron"])
    b.box((-2.45, 0.65, sz), (2.44, 0.06, 0.06), m["galv"])
b.box((-1.20, 1.22, -1.60), (0.06, 0.06, 4.86), m["galv"])
b.hit((-2.45, 0.65, -1.60), (2.54, 1.30, 4.90))

# --- 5. Practical moisture-proof strip lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.36, 0.06, 0.14), m["lamp"])

b.done(
    "Western road dairy shed: 8.0 x 12.0 m whitewashed blockwork and galvanized-iron milking "
    "parlour with continuous raised ridge ventilator, clean front milkroom (1.44 x 2.30 m door) "
    "housing a stainless bulk milk cooler tank and wash sink, interior 1.36 x 2.26 m parlour "
    "door, tubular stall rails, central drain, and dual 2.20 x 2.50 m rear stock gates. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
