"""Western road open-fronted roadside produce stall (7.5 x 4.5 m rustic timber farmstand
with hinged awning shutter & tiered produce bins; pc-gemini-studio-003 Western road 9/12).
Passing motorists and cyclists browse shaded fruit and vegetable crates under a pitched
corrugated roof, pay at an east weigh-scale counter, and farmers restock from the
lockable rear dry-store bay.

Run with:  python art/build.py western_produce_stall

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 624 total (420 seen, 204 solid-colonly); GLB 43472 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [7.94, 5.69, 4.38] m.
  - previews: front and back Workbench renders inspected; open browsing apron, awning and rear door clean.
  - Wall footprint: 7.50 x 4.50 m open timber pavilion (x: -3.75..+3.75, z: -2.25..+2.25;
    rear dry-store enclosure z: -2.25..-1.05), level floor y=0.00 m.
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front hinged timber awning projects 0.95 m
    (<= 1.00 m, clear head height 2.38 m); rear eaves 0.24 m.
  - Entrances & circulation (open in seen & solid-colonly, flush at y=0.00 m):
      FRONT_OPEN  full 7.20 m open timber-posted front browsing apron at z=+2.25
      SIDE_OPEN   open 3.00 m east & west walk-in approaches (z: -1.05..+2.25)
      STORE_DOOR  centre (+1.90, 0.00, -2.25), 1.34 x 2.24 m, faces -z (rear restock)
  - Routes (0.70 x 1.80 m player):
      Open 1.90 m+ shaded front browsing walkway (z: +0.30..+2.25) across the entire stand,
      open walk-through at both ends, and direct rear restock entry into the dry store.
  - Reserved interaction positions (all >= 0.90 m apart):
      PRODUCE_WEST_POS   = (-1.90, 0.00, +1.35), facing (0, 0, -1)
      PRODUCE_CENTRE_POS = (0.00, 0.00, +1.35), facing (0, 0, -1)
      CHECKOUT_SCALE_POS = (+2.20, 0.00, +1.35), facing (0, 0, -1)
      RESTOCK_REAR_POS   = (+1.90, 0.00, -2.90), facing (0, 0, +1)
  - LIGHTS:
      (-2.00, 2.75, +0.90), (0.00, 2.75, +0.90), (+2.00, 2.75, +0.90)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#8e6942",      # rustic weathered barn-board timber
    "footing": "#6b655c",     # gravel/concrete plinth curb
    "floor": "#9a8262",       # rough-sawn timber deck floor
    "roof": "#6a747b",        # corrugated galvanized gable roof
    "trim": "#3d5e43",        # orchard-green awning shutter & trim
    "timber": "#b58d58",      # pale pine produce display crates
    "counter": "#4c5c4a",     # checkout weigh-scale counter
    "steel": "#aeb6ba",       # hanging produce scale & awning struts
    "iron": "#2b2e31",        # post brackets & hardware
    "brick": "#a43d2e",       # red orchard apples
    "tin_yellow": "#d8a03c",  # squash, corn & honey jars
    "tin_green": "#4f7348",   # leafy greens & cabbages
    "lamp": "#f7edd2",        # warm string-style pavilion bulbs
}

oc.reset()
SHINY = ("roof", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("western_produce_stall")

WX, WZ = 7.5, 4.5
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -3.75..+3.75, z: -2.25..+2.25
T = 0.22
EAVES = 2.85
RISE = 1.25
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 4.10 m (ridge along X)
STORE_Z = -1.05                                         # rear dry-store front wall

STORE_DOOR = (1.90, 1.34, 2.24)

PRODUCE_WEST_POS = (-1.90, 0.00, 1.35)
PRODUCE_CENTRE_POS = (0.00, 0.00, 1.35)
CHECKOUT_SCALE_POS = (2.20, 0.00, 1.35)
RESTOCK_REAR_POS = (1.90, 0.00, -2.90)

LIGHTS = (
    (-2.00, 2.75, 0.90),
    (0.00, 2.75, 0.90),
    (2.00, 2.75, 0.90),
)

# --- 1. Timber deck floor & stone plinth.
b.box((0.0, -0.10, 0.0), (WX + 0.14, 0.20, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Rear Dry-Store Enclosure (z: -2.25..-1.05) + Open Timber Pavilion Posts!
b.wall("x", N + T / 2, W, E, EAVES, m["siding"],
       gaps=[(STORE_DOOR[0], STORE_DOOR[1], 0.0, STORE_DOOR[2])], thick=T)
b.wall("x", STORE_Z, W, E, EAVES, m["siding"], thick=T)
b.wall("z", W + T / 2, N + T, STORE_Z, EAVES, m["siding"], thick=T)
b.wall("z", E - T / 2, N + T, STORE_Z, EAVES, m["siding"], thick=T)
# Open rear restock door leaf parked west.
b.box((STORE_DOOR[0] - STORE_DOOR[1] / 2 - 0.42, 1.10, N - 0.045), (0.78, 2.18, 0.045), m["trim"])
# Four stout rustic timber posts supporting the open front eave (+Z).
for px in (-3.60, -1.20, 1.20, 3.60):
    b.box((px, EAVES / 2, S - 0.14), (0.14, EAVES, 0.14), m["siding"], solid=True)
b.box((0.0, EAVES - 0.08, S - 0.14), (WX, 0.18, 0.16), m["siding"], solid=True)

# --- 3. Pitched Corrugated Roof (ridge="x") + Hinged-Up Green Timber Awning Shutter (0.95 m)!
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.22, WZ / 2 + 0.24
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z
R_THICK = 0.08
b.slab([(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_EAVE, Y_EAVE, Y_RIDGE, Y_RIDGE],
       top_y=[Y_EAVE + R_THICK, Y_EAVE + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK])
b.slab([(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE, Y_EAVE],
       top_y=[Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, Y_EAVE + R_THICK, Y_EAVE + R_THICK])
# Hinged-up green timber sun/rain shutter awning along front (+Z, projects 0.95 m <= 1.00 m).
b.slab([(-3.55, S + 0.95), (3.55, S + 0.95), (3.55, S), (-3.55, S)],
       2.38, 2.74, m["trim"], solid=True,
       bottom_y=[2.38, 2.38, 2.66, 2.66], top_y=[2.45, 2.45, 2.74, 2.74])
for sx in (-3.45, 0.00, 3.45):
    b.beam((sx, 2.02, S - 0.14), (sx, 2.40, S + 0.86), 0.04, 0.04, m["steel"])

# --- 4. Tiered Wooden Produce Display Bins & East Weigh-Scale Checkout Counter.
# Leaves full 1.90 m+ open browsing floor (z: +0.30..+2.25) across the entire stand!
b.box((-0.90, 0.42, -0.45), (4.70, 0.84, 0.90), m["timber"])
for cx, cmat in ((-2.60, m["brick"]), (-1.50, m["tin_yellow"]), (-0.40, m["tin_green"]), (0.70, m["brick"])):
    b.box((cx, 0.94, -0.45), (0.94, 0.22, 0.72), m["timber"])
    b.box((cx, 1.06, -0.45), (0.82, 0.06, 0.60), cmat)             # colourful seasonal produce
b.hit((-0.90, 0.50, -0.45), (4.74, 1.00, 0.94))
# East weigh-scale & honesty-box checkout counter (x: +1.65..+3.10, z: -0.90..-0.05).
b.box((2.38, 0.44, -0.48), (1.42, 0.88, 0.82), m["counter"])
b.box((2.38, 0.90, -0.48), (1.46, 0.04, 0.86), m["timber"])
b.box((2.15, 1.04, -0.46), (0.34, 0.24, 0.28), m["steel"])         # dial produce weigh scale
b.hit((2.38, 0.46, -0.48), (1.46, 0.92, 0.86))

# --- 5. Practical warm farmstand bulbs matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.14, 0.10, 0.14), m["lamp"])

b.done(
    "Western road produce stall: 7.5 x 4.5 m open-fronted timber farmstand with pitched "
    "corrugated roof, 0.95 m hinged orchard-green awning shutter, tiered wooden produce "
    "display bins, east weigh-scale checkout counter, 1.90 m+ shaded browsing walkway, and "
    "rear lockable dry-store (1.34 x 2.24 m door). Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
