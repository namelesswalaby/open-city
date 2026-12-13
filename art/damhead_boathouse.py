"""Damhead hotel rowing-equipment boathouse (9.0 x 13.0 m twin-bay timber frame on a local
stone masonry plinth and 1.50 m foundation skirt; Open City small-town architecture 002,
item 2). Stores oars, sculls, riggers and repair trestles overnight without baked boats
or water. Nothing named or lettered.

Run with:  python art/build.py damhead_boathouse

The hotel's landing continues from the launch apron. The block fixes its deck
0.65 m above the reservoir so grading the bank cannot tip the landing.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#6e563d",      # weathered dark-stained boathouse timber boarding
    "board_line": "#533f2c",  # horizontal board shadow lines
    "brick": "#878073",       # local stone 0.85 m flood/splash masonry plinth
    "concrete": "#a8a090",    # dressed stone plinth coping, sill & launch apron
    "footing": "#696358",     # 1.50 m stone foundation skirt
    "floor": "#847e73",       # brushed concrete/flagstone level equipment floor
    "roof": "#41484e",        # dark slate twin pitched roofs
    "trim": "#3d5448",        # painted doors, bargeboards & window frames
    "timber": "#8a6845",      # structural trusses, repair trestles & oar shafts
    "galv": "#8f979a",        # central valley gutter & hardware
    "iron": "#35383a",        # sliding door track, brackets & lamps
    "glass": "#263338",       # high side & lake-watch glazing
    "tin_yellow": "#c98e32",  # buoyancy aids & oar blade tips
    "tin_blue": "#396182",    # hotel crew blade stripe & kit bags
    "lamp": "#f2ebd6",        # caged overhead boathouse lamps
}

oc.reset()
SHINY = ("glass", "roof", "galv", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_boathouse")

WX, WZ = 9.0, 13.0                  # two 4.50 m pitched bays side by side, 13.0 m deep
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.26                            # masonry plinth / timber frame wall thickness
PLINTH_H = 0.85                     # dressed stone masonry plinth height above y = 0.000
EAVES = 3.30                        # outer & central valley eaves height
RISE = 1.25                         # twin gable roof rise (ridges at y = 4.55 m)
BAY_W = WX / 2                      # 4.50 m per bay
SLOPE = RISE / (BAY_W / 2)          # 1.25 / 2.25 m
Y_RIDGE = EAVES + RISE

# Required sill & apron heights:
#   - Lake-facing opening sill height: y = 0.000 m (level with interior floor)
#   - Lakeward stone threshold apron top: y = 0.000 m (z = +6.50..+6.95 m; skirt base y = -1.500 m)
#   - Rear dry staff door threshold height: y = 0.000 m at z = -6.50 m
LAKE_OPENING = (-2.10, 3.60, 2.75)  # wide lake-facing opening at +Z (x: -3.90..-0.30)
STAFF_DOOR = (2.25, 1.38, 2.28)     # separate dry staff entrance at -Z (x: +1.56..+2.94)

OAR_RACK_POS = (-3.10, 0.00, 1.20)  # faces -x toward west-wall oar & scull racks
TRESTLE_POS_N = (0.95, 0.00, 1.85)  # faces +x toward north hull-repair trestle
TRESTLE_POS_S = (0.95, 0.00, -1.25) # faces +x toward south hull-repair trestle
BENCH_POS = (3.00, 0.00, 4.10)      # faces +x toward east rigger/varnish workbench

LIGHTS = (
    (-2.25, 3.18, 2.60),
    (-2.25, 3.18, -2.60),
    (2.25, 3.18, 2.60),
    (2.25, 3.18, -2.60),
)

# --- 1. Continuous 1.50 m stone foundation skirt + flush 0.45 m lakeward launch apron.
APRON_Z0, APRON_Z1 = N - 0.12, S + 0.45
b.box((0.0, -0.75, (APRON_Z0 + APRON_Z1) / 2),
      (WX + 0.24, 1.50, APRON_Z1 - APRON_Z0), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((LAKE_OPENING[0], 0.002, S + 0.22), (LAKE_OPENING[1] + 0.40, 0.004, 0.44), m["concrete"])
for jz in (-3.25, 0.0, 3.25):
    b.box((0.0, 0.002, jz), (WX - 2 * T - 0.10, 0.003, 0.02), m["footing"])

# --- 2. Masonry plinth (y = 0..0.85 m) & twin-bay timber walls above (y = 0.85..3.30 m).
front_gaps = [
    (LAKE_OPENING[0], LAKE_OPENING[1], 0.0, LAKE_OPENING[2]),
    (2.25, 2.00, 1.05, 2.25),       # east bay lake-watch mullioned window
]
back_gaps = [
    (STAFF_DOOR[0], STAFF_DOOR[1], 0.0, STAFF_DOOR[2]),
    (-2.25, 1.60, 1.35, 2.30),      # west bay rear high ventilation/daylight window
]
west_gaps = [(-3.20, 1.40, 1.85, 2.55), (0.0, 1.40, 1.85, 2.55), (3.20, 1.40, 1.85, 2.55)]
east_gaps = [(-3.20, 1.40, 1.20, 2.35), (0.50, 1.40, 1.20, 2.35), (4.10, 1.60, 1.15, 2.35)]

# Build exterior walls in two clean non-overlapping vertical bands: stone plinth + timber upper.
for along, at, a0, a1, gaps in (
    ("x", S - T / 2, W, E, front_gaps),
    ("x", N + T / 2, W, E, back_gaps),
    ("z", W + T / 2, N + T, S - T, west_gaps),
    ("z", E - T / 2, N + T, S - T, east_gaps),
):
    b.wall(along, at, a0, a1, EAVES, m["siding"], gaps=gaps, thick=T)
for x0, x1 in ((W - 0.015, -3.91), (-0.29, E + 0.015)):
    b.box(((x0 + x1) / 2, PLINTH_H / 2, S - T / 2), (x1 - x0, PLINTH_H, T + 0.03), m["brick"])
for x0, x1 in ((W - 0.015, 1.55), (2.95, E + 0.015)):
    b.box(((x0 + x1) / 2, PLINTH_H / 2, N + T / 2), (x1 - x0, PLINTH_H, T + 0.03), m["brick"])
for sx in (-1, 1):
    b.box((sx * (E - T / 2), PLINTH_H / 2, 0.0), (T + 0.03, PLINTH_H, WZ - 2 * T), m["brick"])

# Dressed stone plinth coping ledge at y = 0.85 m & timber clapboard shadow lines above.
for x0, x1 in ((W - 0.02, -3.92), (-0.28, E + 0.02)):
    b.box(((x0 + x1) / 2, PLINTH_H, S + 0.02), (x1 - x0, 0.06, 0.04), m["concrete"])
for x0, x1 in ((W - 0.02, 1.54), (2.96, E + 0.02)):
    b.box(((x0 + x1) / 2, PLINTH_H, N - 0.02), (x1 - x0, 0.06, 0.04), m["concrete"])
for sx in (-1, 1):
    b.box((sx * (E + 0.02), PLINTH_H, 0.0), (0.04, 0.06, WZ + 0.04), m["concrete"])
    for ly in (1.20, 1.55, 2.65, 3.00):
        b.box((sx * (E + 0.01), ly, 0.0), (0.016, 0.02, WZ - 0.16), m["board_line"])

# --- 3. Wide Lake-Facing Opening (+Z), Dry Rear Staff Door (-Z) & Windows.
# Heavy sliding timber boathouse door leaf parked clear across the central front pier (x: -0.26..+1.54?
# Note east window starts at +1.25, so park two 1.80 m folding leaves: one folded flat outside at
# x in [-0.26, +0.94] below/beside window, or two vertical bi-fold packs on outer piers!).
b.box((LAKE_OPENING[0], 2.86, S + 0.04), (4.10, 0.10, 0.08), m["iron"]) # overhead sliding track
b.box((-4.18, 1.38, S + 0.05), (0.52, 2.70, 0.07), m["trim"])           # west bi-fold door pack
b.box((0.02, 1.38, S + 0.05), (0.56, 2.70, 0.07), m["trim"])            # centre bi-fold door pack
for jx in (-3.92, -0.28):
    b.box((jx, 1.375, S - T / 2), (0.05, 2.75, T + 0.04), m["trim"])

# Front east lake-watch window & rear west high window + side windows.
def win_x(z_face, out_dir, mid_x, w, sill, head, mullions=2):
    h, ym = head - sill, (sill + head) / 2
    gz = z_face - out_dir * (T / 2)
    b.box((mid_x, ym, gz), (w, h, 0.03), m["glass"])
    b.box((mid_x, sill - 0.03, z_face + out_dir * 0.03), (w + 0.14, 0.06, 0.08), m["trim"])
    b.box((mid_x, head + 0.035, z_face + out_dir * 0.02), (w + 0.14, 0.07, 0.05), m["trim"])
    for p in range(1, mullions + 1):
        mx = mid_x - w / 2 + p * (w / (mullions + 1))
        b.box((mx, ym, gz), (0.045, h, 0.06), m["trim"])

def win_z(x_face, out_dir, mid_z, w, sill, head):
    h, ym = head - sill, (sill + head) / 2
    gx = x_face - out_dir * (T / 2)
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    b.box((x_face + out_dir * 0.025, sill - 0.03, mid_z), (0.07, 0.06, w + 0.12), m["trim"])
    b.box((x_face + out_dir * 0.02, head + 0.035, mid_z), (0.05, 0.07, w + 0.12), m["trim"])
    b.box((gx, ym, mid_z), (0.06, h, 0.045), m["trim"])

win_x(S, 1, 2.25, 2.00, 1.05, 2.25, mullions=2)
win_x(N, -1, -2.25, 1.60, 1.35, 2.30, mullions=1)
for wz, ww, ws, wh in west_gaps:
    win_z(W, -1, wz, ww, ws, wh)
for ez, ew, es, eh in east_gaps:
    win_z(E, 1, ez, ew, es, eh)

# Rear dry staff entrance casing, pinned-open timber door leaf & bracketed slate hood.
for sx in (-1, 1):
    b.box((STAFF_DOOR[0] + sx * (STAFF_DOOR[1] / 2 + 0.045), STAFF_DOOR[2] / 2, N - 0.02),
          (0.09, STAFF_DOOR[2], 0.06), m["trim"])
b.box((STAFF_DOOR[0], STAFF_DOOR[2] + 0.045, N - 0.02),
      (STAFF_DOOR[1] + 0.18, 0.09, 0.06), m["trim"])
b.box((STAFF_DOOR[0] - STAFF_DOOR[1] / 2 - 0.52, 1.11, N - 0.045), (0.92, 2.20, 0.045), m["trim"])
b.slab(
    [(STAFF_DOOR[0] - 0.88, N), (STAFF_DOOR[0] + 0.88, N),
     (STAFF_DOOR[0] + 0.88, N - 0.58), (STAFF_DOOR[0] - 0.88, N - 0.58)],
    2.40, 2.64, m["roof"], solid=True,
    bottom_y=[2.58, 2.58, 2.40, 2.40],
    top_y=[2.64, 2.64, 2.46, 2.46],
)

# --- 4. Twin Pitched Timber Bays Roof (two parallel ridge="z" gables, open interior trusses).
IW, IE, IN, IS = W + T, E - T, N + T, S - T     # x: -4.24..+4.24, z: -6.24..+6.24
ROOF_Z = WZ / 2 + 0.22                          # 6.72 m
OUT_X = WX / 2 + 0.20                           # 4.70 m (0.20 m side overhang <= 0.25 m)
Y_OUT_EAVE = Y_RIDGE - SLOPE * (OUT_X - 2.25)   # 3.189 m at outer eaves
R_THICK = 0.07

for bay_cx, x_out, x_val in ((-2.25, -OUT_X, -0.02), (2.25, OUT_X, 0.02)):
    # Outer slope and inner valley slope for each bay (mutually disjoint along x = 0!).
    xa0, xa1 = (x_out, bay_cx) if bay_cx < 0 else (bay_cx, x_out)
    ya0, ya1 = (Y_OUT_EAVE, Y_RIDGE) if bay_cx < 0 else (Y_RIDGE, Y_OUT_EAVE)
    b.slab([(xa0, ROOF_Z), (xa1, ROOF_Z), (xa1, -ROOF_Z), (xa0, -ROOF_Z)],
           Y_OUT_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
           bottom_y=[ya0, ya1, ya1, ya0],
           top_y=[ya0 + R_THICK, ya1 + R_THICK, ya1 + R_THICK, ya0 + R_THICK])

    xb0, xb1 = (bay_cx, x_val) if bay_cx < 0 else (x_val, bay_cx)
    yb_v = Y_RIDGE - SLOPE * abs(bay_cx - x_val)
    yb0, yb1 = (Y_RIDGE, yb_v) if bay_cx < 0 else (yb_v, Y_RIDGE)
    b.slab([(xb0, ROOF_Z), (xb1, ROOF_Z), (xb1, -ROOF_Z), (xb0, -ROOF_Z)],
           yb_v, Y_RIDGE + R_THICK, m["roof"], solid=True,
           bottom_y=[yb0, yb1, yb1, yb0],
           top_y=[yb0 + R_THICK, yb1 + R_THICK, yb1 + R_THICK, yb0 + R_THICK])

    # Visual timber gable triangles on +Z and -Z faces (seen only so zero roof-slab overlap).
    b.gable((bay_cx, EAVES, 0.0), (BAY_W - 0.04, WZ), RISE - 0.02, m["siding"],
            ridge="z", ends=m["siding"], solid=False)
    # Open interior timber tie-beams & king-posts keeping full 3.30 m headroom below!
    for tz in (-3.20, 0.0, 3.20):
        b.box((bay_cx, EAVES + 0.06, tz), (BAY_W - 0.30, 0.12, 0.10), m["timber"])
        b.box((bay_cx, (EAVES + 0.12 + Y_RIDGE - 0.06) / 2, tz),
              (0.10, Y_RIDGE - EAVES - 0.18, 0.09), m["timber"])

# Central valley galvanized box gutter & two internal valley support posts (x = 0, z = +-2.60).
b.box((0.0, EAVES + 0.02, 0.0), (0.22, 0.14, WZ + 0.40), m["galv"])
b.box((0.0, EAVES - 0.10, 0.0), (0.20, 0.18, WZ - 2 * T), m["timber"])
for pz in (-2.60, 2.60):
    b.box((0.0, 0.08, pz), (0.26, 0.16, 0.26), m["concrete"], solid=True)
    b.box((0.0, (0.16 + EAVES - 0.19) / 2, pz), (0.20, EAVES - 0.35, 0.20),
          m["timber"], solid=True)

# --- 5. Interior Equipment: Wall Oar/Scull Racks, Empty Hull Repair Trestles & Workbench.
# A) West-wall cantilevered oar & scull racks (x in [-4.22, -3.70], z in [-5.10, +5.10]):
for rz in (-4.60, -2.30, 0.0, 2.30, 4.60):
    b.box((-4.18, 1.35, rz), (0.08, 1.70, 0.08), m["timber"])
    for ry in (0.72, 1.24, 1.76):
        b.box((-3.94, ry, rz), (0.48, 0.05, 0.06), m["iron"])
# 6 stored wooden sweep oars & sculls (3.80 m shafts + painted blades, strictly inside rack AABB).
for ry, z_off in ((0.78, -1.80), (0.78, 2.10), (1.30, -1.95), (1.30, 1.95), (1.82, -1.70), (1.82, 2.05)):
    b.box((-3.88, ry, z_off), (0.045, 0.045, 3.40), m["timber"])
    b.box((-3.88, ry, z_off + 1.92), (0.025, 0.16, 0.56), m["tin_blue"])
    b.box((-3.88, ry, z_off + 2.14), (0.027, 0.16, 0.12), m["tin_yellow"])
b.hit((-3.95, 1.12, 0.0), (0.54, 2.24, 10.30))

# Rear-west rigger & spare rudder storage shelf (x in [-3.35, -0.85], z in [-6.22, -5.68]):
b.box((-2.10, 0.92, -5.95), (2.46, 0.04, 0.50), m["timber"])
b.box((-2.10, 1.52, -5.95), (2.46, 0.04, 0.50), m["timber"])
for lx in (-3.25, -2.10, -0.95):
    b.box((lx, 0.80, -5.95), (0.06, 1.60, 0.48), m["iron"])
for rx in (-2.85, -2.10, -1.35):
    b.box((rx, 1.02, -5.95), (0.44, 0.16, 0.32), m["galv"])             # aluminium outrigger frames
b.hit((-2.10, 0.82, -5.95), (2.50, 1.64, 0.54))

# B) Two Empty Padded Timber Repair Trestles in East Bay (x = +2.10, z = +1.85 and z = -1.25):
# Spaced 3.10 m apart for supporting an inverted shell — NO boat baked!
for tz in (1.85, -1.25):
    b.box((2.10, 0.80, tz), (1.32, 0.08, 0.14), m["timber"])            # main cross-bearer
    b.box((2.10, 0.85, tz), (0.96, 0.03, 0.15), m["tin_blue"])          # canvas hull-pad sling
    for sx in (-0.54, 0.54):
        b.beam((2.10 + sx, 0.78, tz), (2.10 + sx - 0.04, 0.02, tz - 0.28), 0.07, 0.07, m["timber"])
        b.beam((2.10 + sx, 0.78, tz), (2.10 + sx - 0.04, 0.02, tz + 0.28), 0.07, 0.07, m["timber"])
        b.box((2.10 + sx, 0.24, tz), (0.06, 0.05, 0.46), m["timber"])
    b.hit((2.10, 0.44, tz), (1.36, 0.88, 0.64))

# C) East-wall varnish & rigger repair workbench (x in [+3.60, +4.22], z in [+2.80, +5.40]):
b.box((3.91, 0.88, 4.10), (0.60, 0.05, 2.56), m["timber"])
for lx in (3.66, 4.16):
    for lz in (2.92, 4.10, 5.28):
        b.box((lx, 0.43, lz), (0.07, 0.86, 0.07), m["timber"])
b.box((3.74, 0.96, 4.85), (0.16, 0.12, 0.14), m["iron"])                # rigger vice
for vz, vmat in ((3.35, m["tin_yellow"]), (3.65, m["tin_blue"])):
    b.seen.lathe((3.96, -vz), [(0.905, 0.07), (1.08, 0.07)], 8, vmat)   # marine spar-varnish tins
b.hit((3.91, 0.46, 4.10), (0.62, 0.92, 2.60))

# Buoyancy-aid / lifejacket drying pegs along rear-east wall (x in [+3.86, +4.22], z in [-4.50, -2.30]):
b.box((4.20, 1.65, -3.40), (0.04, 0.12, 2.16), m["timber"])
for jz in (-4.20, -3.66, -3.14, -2.60):
    b.box((4.03, 1.36, jz), (0.28, 0.54, 0.36), m["tin_yellow"])
b.hit((4.04, 1.38, -3.40), (0.36, 0.66, 2.18))

# --- 6. Caged overhead boathouse lamps matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, (EAVES + 0.04 + ly) / 2, lz), (0.025, EAVES + 0.04 - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.05, 0.19), (ly + 0.05, 0.05)], 10, m["galv"])
    b.box((lx, ly - 0.05, lz), (0.08, 0.05, 0.08), m["lamp"])

# The rowing crew carries shells straight through the wide bay. Leave the
# outer edge clear for boarding, with mooring posts outboard of the planks.
cx = LAKE_OPENING[0]
for i in range(48):
    b.box((cx, -0.08, APRON_Z1 + (i + 0.5) * 0.32), (3.6, 0.16, 0.312), m["timber"])
b.hit((cx, -0.12, APRON_Z1 + 7.68), (3.6, 0.24, 15.36))
for side in (-1, 1):
    b.box((cx + side * 1.60, -0.26, APRON_Z1 + 7.68), (0.18, 0.20, 15.36), m["board_line"])
    for z in (10.0, 14.0, 18.0, 22.0):
        x = cx + side * 1.91
        b.box((x, -3.25, z), (0.22, 7.20, 0.22), m["board_line"], solid=True)
        b.box((x, 0.30, z), (0.24, 0.12, 0.24), m["galv"])

b.done(
    "Damhead hotel boathouse: 9.0 x 13.0 m twin pitched timber bays on a 0.85 m stone plinth "
    "and 1.50 m foundation skirt. One wide 3.60 x 2.75 m lake-facing opening at +z (required "
    "sill y = 0.000 m, flush 0.45 m launch apron y = 0.000 m), separate 1.38 x 2.28 m dry rear "
    "staff door at -z, west oar/scull wall racks, two empty hull-repair trestles and east "
    "repair bench. Timber rowing landing at the launch sill. Zero at floor centre; +z lake front. "
    "Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 13), ("back", 205, 13)),
)
