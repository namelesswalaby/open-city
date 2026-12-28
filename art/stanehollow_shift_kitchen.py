"""Stanehollow early-shift takeaway kitchen in an adapted corner store (9.0 x 7.0 m dark quarry
stone shell; Open City small-town architecture 002, item 7). Serves shift workers through a
pavement hatch under a riveted steel rain hood and a short interior queue bending toward the
hot counter, with a separate rear bread-delivery route. No pub seating or branding.

Run with:  python art/build.py stanehollow_shift_kitchen

Verification status:
  - Blender 5.3.0 built the GLB in 0.13 s, 2492 triangles (2024 seen, 468 solid-colonly).
    Two previews rendered. Swept axis-aligned 0.70 x 1.80 m boxes at 0.01 m above floor
    along the customer queue to order, pickup and exit, and the delivery route to bread drop,
    hot counter and hatch staff position. No triangle bounds hit on either mesh. No Godot test.
  - Designed wall footprint: 9.00 x 7.00 m (x: -4.50..+4.50, z: -3.50..+3.50), floor at y=0.00 m.
  - Overhangs / projections: side eaves 0.20 m (<= 0.25 m); front/rear eaves 0.22 m; front
    pavement hatch steel rain hood 0.95 m (<= 1.00 m); front door hood 0.55 m; rear delivery
    canopy 0.55 m; extractor cowl top y=4.95 m.
  - Doors (open in both seen and solid-colonly, flush thresholds at y=0.00 m):
      DOOR          centre (+2.65, 0.00, +3.50), 1.44 x 2.30 m, faces +z (street front)
      DELIVERY_DOOR centre (-2.65, 0.00, -3.50), 1.36 x 2.28 m, faces -z (rear bread delivery)
      HATCH         centre (-1.65, 1.02..2.18, +3.50), 1.80 x 1.16 m, faces +z (pavement hatch)
  - Routes (checked analytically for 0.70 x 1.80 m player):
      Customer queue enters DOOR (+2.65, +3.50), moves -z along 1.51 m east lane past low steel
      queue rail (z=+1.45, x=+1.25..+2.65), bends west to hot counter (x=-0.35), exits south
      via 1.60 m lane between counter and rail and 1.71 m front lane back to DOOR.
      Bread delivery enters DELIVERY_DOOR (-2.65, -3.50) along straight 2.45 m kitchen aisle
      (x=-3.40..-0.95) to galvanized bread racks, griddle prep bench, hot counter and hatch.
  - Reserved interaction positions (all simultaneous marks >= 0.90 m apart):
      PAVEMENT_HATCH_POS    = (-1.65, 0.00, +4.25), facing (0, 0, -1)
      COUNTER_ORDER_POS     = (+0.45, 0.00, +0.35), facing (-1, 0, 0)
      COUNTER_PICKUP_POS    = (+0.45, 0.00, -0.85), facing (-1, 0, 0)
      CONDIMENT_SHELF_POS   = (+2.40, 0.00, -1.95), facing (0, 0, -1)
      WAIT_LEAN_POS         = (+3.25, 0.00, +0.40), facing (-1, 0, 0)  # unbaked standing wait
      BREAD_DROP_POS        = (-2.65, 0.00, -1.65), facing (-1, 0, 0)
      HOT_COUNTER_STAFF_POS = (-1.65, 0.00, +0.25), facing (+1, 0, 0)
      HATCH_STAFF_POS       = (-1.65, 0.00, +1.95), facing (0, 0, +1)
  - LIGHTS:
      (+2.60, 2.90, +2.05), (+1.55, 2.90, -0.85), (-2.15, 2.90, +1.25),
      (-2.35, 2.90, -1.65), (-1.65, 2.46, +3.85)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#4f5054",      # local dark quarry stone
    "footing": "#3d3f42",     # dark stone plinth & floor slab base
    "concrete": "#b8b2a4",    # pale limestone repair courses, lintels & sills
    "seam": "#948e82",        # pale mortar & secondary stone repair blocks
    "roof": "#353a40",        # dark upland slate roof
    "steel": "#9aa3a8",       # workmanlike steel rain hood, brackets & prep tops
    "galv": "#7f888d",        # galvanized extractor duct, canopies & bread racks
    "iron": "#2b2e31",        # heavy frames, queue rail & brackets
    "trim": "#43534c",        # painted utility door & window frames
    "timber": "#7a5a3a",      # counter top & condiment shelf
    "counter": "#4c5a54",     # painted hot-counter apron & partition
    "floor": "#78756e",       # level hard-wearing flagstone floor
    "glass": "#243137",       # window, hatch & sneeze-guard glazing
    "dark": "#1c1d1e",        # griddle plate & extractor recess
    "tin_yellow": "#c89a42",  # stacked bread crates & wrapped baps
    "tin_green": "#4b6b53",   # insulated tea urn & takeaway tins
    "lamp": "#f2e7cc",        # warm early-shift bulkhead & pendant lamps
}

oc.reset()
SHINY = ("glass", "roof", "steel", "galv", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("stanehollow_shift_kitchen")

WX, WZ = 9.0, 7.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -4.50..+4.50, z: -3.50..+3.50
T = 0.34
GF = 3.10
EAVES = 3.45
RISE = 1.15
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE                                  # 4.60 m

IW, IE, IN, IS = W + T, E - T, N + T, S - T            # x: -4.16..+4.16, z: -3.16..+3.16

DOOR = (2.65, 1.44, 2.30)                               # front customer door at z = +3.50
DELIVERY_DOOR = (-2.65, 1.36, 2.28)                     # rear bread delivery door at z = -3.50
HATCH = (-1.65, 1.80, 1.02, 2.18)                       # front pavement takeaway hatch

PAVEMENT_HATCH_POS = (-1.65, 0.00, 4.25)                # faces -z under rain hood
COUNTER_ORDER_POS = (0.45, 0.00, 0.35)                  # faces -x at hot counter
COUNTER_PICKUP_POS = (0.45, 0.00, -0.85)                # faces -x at hot counter
CONDIMENT_SHELF_POS = (2.40, 0.00, -1.95)               # faces -z at condiment shelf
WAIT_LEAN_POS = (3.25, 0.00, 0.40)                      # unbaked standing wait mark, faces -x
BREAD_DROP_POS = (-2.65, 0.00, -1.65)                   # faces -x at bread rack
HOT_COUNTER_STAFF_POS = (-1.65, 0.00, 0.25)             # faces +x behind hot counter
HATCH_STAFF_POS = (-1.65, 0.00, 1.95)                   # faces +z at pavement hatch

LIGHTS = (
    (2.60, 2.90, 2.05),
    (1.55, 2.90, -0.85),
    (-2.15, 2.90, 1.25),
    (-2.35, 2.90, -1.65),
    (-1.65, 2.46, 3.85),
)

# --- 1. Level flagstone floor & low stone plinth (y = -0.24..0.00 m).
b.box((0.0, -0.12, 0.0), (WX + 0.16, 0.24, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
# Flush dressed stone threshold plates at both doors.
b.box((DOOR[0], 0.002, S - 0.14), (DOOR[1], 0.004, 0.38), m["concrete"])
b.box((DELIVERY_DOOR[0], 0.002, N + 0.14), (DELIVERY_DOOR[1], 0.004, 0.38), m["concrete"])

# --- 2. Dark quarry stone walls (T = 0.34 m) with real openings & pale repair courses.
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    HATCH,
]
back_gaps = [
    (DELIVERY_DOOR[0], DELIVERY_DOOR[1], 0.0, DELIVERY_DOOR[2]),
    (1.50, 1.30, 1.45, 2.30),
]
east_gaps = [
    (1.35, 1.80, 0.90, 2.30),       # corner-store side display window
    (-1.65, 1.15, 1.25, 2.30),
]
west_gaps = [
    (-1.10, 1.40, 1.45, 2.30),      # high kitchen prep window
]

b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=east_gaps, thick=T)
b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["concrete"], solid=True)

# Pale limestone corner quoins and scattered repair patches (Stanehollow stone character).
for cx, sx in ((W, -1), (E, 1)):
    for cz, sz in ((N, -1), (S, 1)):
        for qi, qy in enumerate((0.26, 0.78, 1.30, 1.82, 2.34, 2.86)):
            qx = 0.38 if qi % 2 == 0 else 0.22
            qz = 0.22 if qi % 2 == 0 else 0.38
            b.box((cx - sx * (qx / 2 - 0.012), qy, cz - sz * (qz / 2 - 0.012)),
                  (qx, 0.34, qz), m["concrete"] if qi % 3 != 1 else m["seam"])
# Pale stone repair bands on front, east and west elevations (2 cm proud visual relief).
b.box((0.55, 0.56, S + 0.01), (1.35, 0.34, 0.02), m["seam"])
b.box((-3.35, 2.74, S + 0.01), (1.10, 0.28, 0.02), m["concrete"])
b.box((E + 0.01, 0.42, 1.35), (0.02, 0.32, 1.60), m["seam"])
b.box((W - 0.01, 0.68, 1.25), (0.02, 0.38, 1.45), m["seam"])

# --- 3. Pavement Takeaway Hatch, Steel Rain Hood, Corner Store Windows & Doors.
hx, hw, hsill, hhead = HATCH
# Heavy pale stone lintel and protruding stainless/concrete external serving sill.
b.box((hx, hhead + 0.11, S + 0.02), (hw + 0.36, 0.22, 0.08), m["concrete"])
b.box((hx, hsill - 0.04, S + 0.14), (hw + 0.18, 0.08, 0.36), m["steel"], solid=True)
# Steel hatch surround and half-open sliding sash parked on the west half (east half open!).
b.box((hx - hw / 2 + 0.03, (hsill + hhead) / 2, S - 0.08), (0.06, hhead - hsill, 0.16), m["iron"])
b.box((hx + hw / 2 - 0.03, (hsill + hhead) / 2, S - 0.08), (0.06, hhead - hsill, 0.16), m["iron"])
b.box((hx - hw / 4, (hsill + hhead) / 2, S - 0.10), (hw / 2 - 0.08, hhead - hsill - 0.08, 0.035), m["glass"])
b.box((hx - 0.02, (hsill + hhead) / 2, S - 0.10), (0.05, hhead - hsill - 0.06, 0.055), m["iron"])

# Workmanlike riveted steel rain hood over pavement hatch (projects 0.95 m <= 1.00 m).
HOOD_X0, HOOD_X1 = -2.95, -0.35
HOOD_Z0, HOOD_Z1 = S, S + 0.95
b.slab(
    [(HOOD_X0, HOOD_Z1), (HOOD_X1, HOOD_Z1), (HOOD_X1, HOOD_Z0), (HOOD_X0, HOOD_Z0)],
    2.40, 2.72, m["steel"], solid=True,
    bottom_y=[2.40, 2.40, 2.64, 2.64],
    top_y=[2.46, 2.46, 2.72, 2.72],
)
b.box(((HOOD_X0 + HOOD_X1) / 2, 2.38, HOOD_Z1 - 0.02), (HOOD_X1 - HOOD_X0, 0.07, 0.04), m["iron"])
for bx in (HOOD_X0 + 0.12, HOOD_X1 - 0.12):
    b.beam((bx, 2.02, S + 0.02), (bx, 2.42, HOOD_Z1 - 0.08), 0.045, 0.045, m["iron"])
    b.box((bx, 2.32, S + 0.02), (0.05, 0.66, 0.04), m["iron"])

# Front customer door: lintel, open glazed utility leaf parked east, and compact steel rain hood.
b.box((DOOR[0], DOOR[2] + 0.11, S + 0.02), (DOOR[1] + 0.34, 0.22, 0.07), m["concrete"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.46, 1.12, S + 0.045), (0.84, 2.22, 0.045), m["trim"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.46, 1.48, S + 0.045), (0.60, 1.04, 0.052), m["glass"])
b.slab(
    [(DOOR[0] - 0.88, S + 0.55), (DOOR[0] + 0.88, S + 0.55),
     (DOOR[0] + 0.88, S), (DOOR[0] - 0.88, S)],
    2.46, 2.68, m["galv"], solid=True,
    bottom_y=[2.46, 2.46, 2.62, 2.62],
    top_y=[2.52, 2.52, 2.68, 2.68],
)

# Rear bread delivery door: lintel, open galvanized steel leaf parked west, and steel canopy.
b.box((DELIVERY_DOOR[0], DELIVERY_DOOR[2] + 0.11, N - 0.02), (DELIVERY_DOOR[1] + 0.30, 0.22, 0.07), m["concrete"])
b.box((DELIVERY_DOOR[0] - DELIVERY_DOOR[1] / 2 - 0.46, 1.10, N - 0.045), (0.84, 2.18, 0.045), m["galv"])
b.slab(
    [(DELIVERY_DOOR[0] - 0.84, N), (DELIVERY_DOOR[0] + 0.84, N),
     (DELIVERY_DOOR[0] + 0.84, N - 0.55), (DELIVERY_DOOR[0] - 0.84, N - 0.55)],
    2.42, 2.64, m["galv"], solid=True,
    bottom_y=[2.58, 2.58, 2.42, 2.42],
    top_y=[2.64, 2.64, 2.48, 2.48],
)

# Recessed stone windows (east corner-store frontage, west kitchen, rear-east).
def stone_win_z(x_face, out_dir, mid_z, w, sill, head, mullions=1):
    h, ym = head - sill, (sill + head) / 2
    gx = x_face - out_dir * 0.22
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    for i in range(1, mullions + 1):
        mz = mid_z - w / 2 + w * i / (mullions + 1)
        b.box((gx, ym, mz), (0.05, h, 0.04), m["iron"])
    b.box((x_face + out_dir * 0.015, head + 0.10, mid_z), (0.05, 0.20, w + 0.26), m["concrete"])
    b.box((x_face - out_dir * 0.06, sill - 0.04, mid_z), (0.22, 0.08, w + 0.14), m["concrete"])

stone_win_z(E, 1, 1.35, 1.80, 0.90, 2.30, mullions=2)
stone_win_z(E, 1, -1.65, 1.15, 1.25, 2.30, mullions=1)
stone_win_z(W, -1, -1.10, 1.40, 1.45, 2.30, mullions=1)
# Rear-east window on -Z wall.
b.box((1.50, 1.875, N + 0.22), (1.30, 0.85, 0.03), m["glass"])
b.box((1.50, 1.875, N + 0.22), (0.04, 0.85, 0.05), m["iron"])
b.box((1.50, 2.40, N - 0.015), (1.54, 0.20, 0.05), m["concrete"])
b.box((1.50, 1.41, N + 0.06), (1.44, 0.08, 0.22), m["concrete"])

# --- 4. Pitched Dark Slate Roof (ridge="x", side eaves 0.20 m <= 0.25 m) & Steel Extractor Duct.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.20, WZ / 2 + 0.22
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
b.box((0.0, Y_RIDGE + R_THICK + 0.015, 0.0), (2 * ROOF_X, 0.04, 0.18), m["concrete"])

# Galvanized kitchen extractor riser & rain cowl on west roof slope (workmanlike silhouette).
b.box((-3.30, 4.18, 0.55), (0.44, 1.24, 0.44), m["galv"], solid=True)
b.box((-3.30, 4.88, 0.55), (0.58, 0.14, 0.58), m["steel"])

# --- 5. Interior: Short Bent Customer Queue, Hot Counter, Pavement Hatch Pass & Bread Delivery.
# A) Low steel queue divider rail (z = +1.45, x: +1.25..+2.65) bends queue from DOOR to counter.
#    Clearances: east lane 1.51 m, west exit lane 1.60 m, front lane 1.71 m.
for rx in (1.28, 1.95, 2.62):
    b.box((rx, 0.46, 1.45), (0.05, 0.92, 0.05), m["iron"])
b.box((1.95, 0.90, 1.45), (1.40, 0.045, 0.05), m["steel"])
b.box((1.95, 0.48, 1.45), (1.36, 0.035, 0.04), m["iron"])
b.hit((1.95, 0.46, 1.45), (1.40, 0.92, 0.08))

# B) Hot Serving Counter & Kitchen Divider (x: -0.95..-0.35, z: -1.75..+2.15) + low partitions
#    separating bread delivery completely from the customer floor.
b.box((-0.65, 0.44, 0.20), (0.58, 0.88, 3.88), m["counter"])
b.box((-0.65, 0.90, 0.20), (0.62, 0.04, 3.92), m["timber"])
# Hot-hold bain-marie trays, sneeze guard and compact cash till.
b.box((-0.65, 0.95, -0.35), (0.42, 0.08, 1.75), m["steel"])
for tz in (-0.95, -0.35, 0.25):
    b.box((-0.65, 1.00, tz), (0.34, 0.05, 0.48), m["galv"])
b.box((-0.38, 1.14, -0.35), (0.03, 0.42, 1.80), m["glass"])
for px in (-1.25, 0.55):
    b.box((-0.38, 1.14, px), (0.04, 0.44, 0.04), m["steel"])
b.box((-0.62, 1.01, 1.25), (0.28, 0.18, 0.26), m["iron"])          # shift till
# Insulated tea urn & takeaway bag stack on counter south end.
b.seen.lathe((-0.66, -1.75), [(0.92, 0.16), (1.38, 0.16), (1.42, 0.12)], 10, m["tin_green"])
# Low solid return partitions sealing kitchen from customer floor at north (-3.16..-1.75) & south (+2.15..+3.16).
b.box((-0.65, 0.55, -2.45), (0.16, 1.10, 1.42), m["counter"], solid=True)
b.box((-0.65, 0.55, 2.66), (0.16, 1.10, 1.02), m["counter"], solid=True)
b.hit((-0.65, 0.55, 0.20), (0.62, 1.10, 3.92))

# C) Front Pavement Hatch Serving Bench inside front-west wall (x: -2.65..-0.75, z: +2.60..+3.14).
b.box((-1.70, 0.45, 2.87), (1.88, 0.90, 0.52), m["counter"])
b.box((-1.70, 0.92, 2.87), (1.90, 0.04, 0.54), m["steel"])
b.box((-1.35, 0.99, 2.86), (0.52, 0.10, 0.34), m["tin_yellow"])    # stacked hot bap bags
b.hit((-1.70, 0.47, 2.87), (1.90, 0.94, 0.54))

# D) West Wall: Rear Galvanized Bread-Delivery Rack & Forward Griddle / Prep Bench.
#    Leaves 2.45 m clear kitchen & delivery aisle (x: -3.40..-0.95) from DELIVERY_DOOR to hatch!
#    1. Bread delivery rack (x: -4.12..-3.54, z: -2.45..-0.85):
for lx in (-4.08, -3.58):
    for lz in (-2.40, -0.90):
        b.box((lx, 0.72, lz), (0.04, 1.44, 0.04), m["iron"])
for sy in (0.28, 0.76, 1.24):
    b.box((-3.83, sy, -1.65), (0.52, 0.03, 1.54), m["galv"])
    for cz in (-2.12, -1.65, -1.18):
        b.box((-3.83, sy + 0.13, cz), (0.42, 0.22, 0.38), m["tin_yellow"])
#    2. Stainless prep bench, flat-top griddle & overhead steel hood (x: -4.12..-3.44, z: -0.45..+1.65):
b.box((-3.78, 0.44, 0.60), (0.64, 0.88, 2.08), m["galv"])
b.box((-3.78, 0.90, 0.60), (0.68, 0.04, 2.10), m["steel"])
b.box((-3.76, 0.96, 0.55), (0.54, 0.08, 1.10), m["dark"])          # cast-iron breakfast griddle
b.box((-3.74, 2.28, 0.55), (0.76, 0.42, 1.50), m["galv"])          # overhead steel extractor hood
b.box((-3.76, 2.79, 0.55), (0.42, 0.62, 0.42), m["galv"])          # duct up to ceiling
b.hit((-3.78, 0.72, -0.40), (0.68, 1.44, 4.10))                    # 1 grouped west rack+bench collider

# E) Rear-East Customer Condiment & Napkin Shelf (x: +1.20..+3.60, z: -3.14..-2.68).
b.box((2.40, 0.46, -2.91), (2.36, 0.92, 0.44), m["counter"])
b.box((2.40, 0.94, -2.91), (2.40, 0.04, 0.46), m["timber"])
b.box((1.75, 1.03, -2.90), (0.22, 0.14, 0.16), m["steel"])         # napkin dispenser
b.box((2.95, 1.02, -2.90), (0.34, 0.12, 0.20), m["tin_green"])     # brown sauce & vinegar tray
b.hit((2.40, 0.48, -2.91), (2.40, 0.96, 0.46))

# --- 6. Practical pendant lamps & sheltered hatch bulkhead matching LIGHTS.
for lx, ly, lz in LIGHTS[:4]:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.04, 0.17), (ly + 0.05, 0.05)], 10, m["galv"])
    b.box((lx, ly - 0.04, lz), (0.08, 0.04, 0.08), m["lamp"])
# Bulkhead lamp mounted under the front pavement steel rain hood.
hx_l, hy_l, hz_l = LIGHTS[4]
b.box((hx_l, hy_l + 0.05, hz_l), (0.28, 0.06, 0.14), m["iron"])
b.box((hx_l, hy_l, hz_l), (0.22, 0.05, 0.10), m["lamp"])

b.done(
    "Stanehollow early-shift takeaway kitchen: 9.0 x 7.0 m dark quarry stone corner store with "
    "pale stone repairs, 0.95 m steel rain hood over 1.80 x 1.16 m pavement hatch, 1.44 x 2.30 m "
    "front customer door, low steel queue rail bending to the hot serving counter, and separate "
    "1.36 x 2.28 m rear bread-delivery door feeding a 2.45 m kitchen aisle. Zero at floor centre; "
    "front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
