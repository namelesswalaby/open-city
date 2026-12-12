"""A detached residential timber garage in Tolvermill belonging to a shift worker who
maintains their own vehicles to save money. Nothing named or lettered.

Run with:  python art/build.py mill_garage
Writes mods/base/models/mill_garage.glb and its record to art/data/.

A 5.5 x 7.5 m one-storey timber-framed garage on an oil-stained brushed concrete slab,
clad in weathered buff-cream clapboards with muted green trim, splash-rotted lower courses
repaired with galvanized flashing and fresher pine patch boards, and a front-gabled
corrugated metal roof with one newer galvanized replacement sheet and bitumen seam mastic.
The front (+z) features a wide, permanently open 3.20 x 2.50 m vehicle portal with steel
jamb rub-guards and a metal drip hood; the east (+x) side has a separate 1.08 x 2.22 m
pedestrian door with a pinned-open timber leaf and bracketed rain hood. Inside, an open
raftered bay gives full drive-in and door-swing clearance for a full-sized sedan alongside
an east-wall daylight workbench (cast-iron vice, 2-drawer steel tool chest, wall spanner
board), a 4-tier parts/fluids shelf with stacked seasonal tyres, axle stands and a tucked
trolley jack, and three practical overhead shop-light battens.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the open
vehicle entrance) to +z. Zero on the ground at slab threshold level, centred on the
5.5 x 7.5 m shell.

Roles: "boards", "board_line", "patch", "stain", "trim", "roof", "galv", "tar", "glass",
"dark", "concrete", "footing", "timber", "iron", "tool_red", "jug_blue", "cardboard",
"lamp".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#d1c8b2",
    "board_line": "#b2a891",
    "patch": "#e2cda3",
    "stain": "#857f6f",
    "trim": "#496354",
    "roof": "#4e5456",
    "galv": "#8e9699",
    "tar": "#242628",
    "glass": "#283338",
    "dark": "#1b1b1a",
    "concrete": "#979287",
    "footing": "#787368",
    "timber": "#6d5136",
    "iron": "#373a3c",
    "tool_red": "#9e362b",
    "jug_blue": "#3a6289",
    "cardboard": "#b89968",
    "lamp": "#f0ebd9",
}

oc.reset()
SHINY = ("glass", "roof", "galv", "iron", "tool_red", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_garage")

WX, WZ = 5.5, 7.5                   # 5.5 m wide along x, 7.5 m deep along z
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.18                            # exterior timber stud wall thickness
EAVES = 2.85                        # side wall-plate height
RISE = 1.15                         # front-gable roof rise (ridge underside 4.00 m)
SLOPE = RISE / (WX / 2)             # roof drop per metre of |x|
Y_RIDGE = EAVES + RISE              # 4.00 m roof underside along x = 0

BAY_DOOR = (-0.35, 3.20, 2.50)      # open front vehicle portal at z = +3.75: x, width, head
SIDE_DOOR = (2.18, 1.08, 2.22)      # east pedestrian entrance at x = +2.75: z, width, head

LIGHTS = (
    (-0.35, 2.68, 1.25),            # vehicle bay rear / cabin shop light
    (-0.35, 2.68, -1.55),           # vehicle bay front / engine-work shop light
    (1.75, 2.54, -0.20),            # dedicated task light over east workbench
)

# --- 1. Monolithic concrete slab & front driveway apron footing (flush at y = 0.000).
# Extends 0.12 m round sides/back and 0.30 m out front (+z) as a smooth drive-in apron.
PAD_Z0, PAD_Z1 = N - 0.12, S + 0.30
b.box((0.0, -0.60, (PAD_Z0 + PAD_Z1) / 2),
      (WX + 0.24, 1.20, PAD_Z1 - PAD_Z0), m["footing"], solid=True,
      faces={"top": m["concrete"]})
# Slab control joints and a thin galvanized oil drip tray under the engine bay (seen only).
for jz in (-1.25, 1.25):
    b.box((-0.30, 0.002, jz), (WX - 2 * T - 0.70, 0.003, 0.016), m["footing"])
b.box((-0.35, 0.002, 0.25), (1.10, 0.003, 1.65), m["stain"])          # old concrete oil stain
b.box((-0.35, 0.004, -1.35), (0.76, 0.006, 1.02), m["galv"])          # sheet-metal oil drip pan
b.box((-0.35, 0.0075, -1.35), (0.58, 0.002, 0.78), m["tar"])          # sump oil film in pan

# --- 2. Exterior walls up to EAVES (2.85 m) with real openings and disjoint corner joins.
front_gaps = [
    (BAY_DOOR[0], BAY_DOOR[1], 0.0, BAY_DOOR[2]),
    (2.00, 0.74, 1.14, 2.06),       # front-east workshop daylight window
]
back_gaps = [
    (-0.35, 1.36, 1.16, 2.08),      # rear bay alignment & daylight window
]
west_gaps = [
    (-0.40, 1.36, 1.14, 2.08),      # west cross-light window over engine bay
]
east_gaps = [
    (SIDE_DOOR[0], SIDE_DOOR[1], 0.0, SIDE_DOOR[2]),
    (-0.30, 1.64, 1.08, 2.08),      # wide daylight window directly over workbench
]

b.wall("x", S - T / 2, W, E, EAVES, m["boards"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["boards"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["boards"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["boards"], gaps=east_gaps, thick=T)


def y_roof_under(x_abs):
    return Y_RIDGE - SLOPE * abs(x_abs)


# Hollow front (+z) and rear (-z) gable-end triangles above y = EAVES (keeps rafters hollow).
GW = WX / 2 - 0.025                 # 2.725 m -> roof underside is EAVES + 0.010 m (exact planar touch)
GY_EDGE = y_roof_under(GW)
for z0, z1 in ((S - T, S), (N, N + T)):
    b.slab(
        [(-GW, z1), (0.0, z1), (0.0, z0), (-GW, z0)],
        EAVES, Y_RIDGE, m["boards"], solid=True,
        bottom_y=[EAVES, EAVES, EAVES, EAVES],
        top_y=[GY_EDGE, Y_RIDGE, Y_RIDGE, GY_EDGE],
    )
    b.slab(
        [(0.0, z1), (GW, z1), (GW, z0), (0.0, z0)],
        EAVES, Y_RIDGE, m["boards"], solid=True,
        bottom_y=[EAVES, EAVES, EAVES, EAVES],
        top_y=[Y_RIDGE, GY_EDGE, GY_EDGE, Y_RIDGE],
    )


def lines(a0, a1, top_y, gaps, put):
    """Clapboard shadow lines every 0.25 m along exterior walls, broken round openings."""
    for i in range(1, int(top_y / 0.25) + 1):
        y = 0.25 * i
        if y >= top_y - 0.05:
            continue
        cuts = sorted(
            (mid - w / 2 - 0.08, mid + w / 2 + 0.08)
            for mid, w, sill, head in gaps
            if sill - 0.08 < y < head + 0.08
        )
        u = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > u + 0.05:
                put((u + c0) / 2, y, c0 - u)
            u = max(u, c1)


FRONT_HOOD_BAND = [(BAY_DOOR[0], BAY_DOOR[1] + 0.36, 2.50, 2.84)]
SIDE_HOOD_BAND = [(SIDE_DOOR[0], SIDE_DOOR[1] + 0.32, 2.22, 2.54)]

lines(W + 0.14, E - 0.14, EAVES, front_gaps + FRONT_HOOD_BAND,
      lambda u, y, n: b.box((u, y, S + 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(W + 0.14, E - 0.14, EAVES, back_gaps,
      lambda u, y, n: b.box((u, y, N - 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(N + 0.14, S - 0.14, EAVES, west_gaps,
      lambda u, y, n: b.box((W - 0.01, y, u), (0.02, 0.02, n), m["board_line"]))
lines(N + 0.14, S - 0.14, EAVES, east_gaps + SIDE_HOOD_BAND,
      lambda u, y, n: b.box((E + 0.01, y, u), (0.02, 0.02, n), m["board_line"]))

# Gable-triangle clapboard courses & small louvered gable attic vents on front and back ends.
GABLE_VENT = (0.0, 0.46, 3.24, 3.68)
for iy in (1, 2, 3):
    gy = EAVES + 0.25 * iy
    half_span = (Y_RIDGE - gy) / SLOPE - 0.18
    if half_span <= 0.30:
        continue
    for gz in (S + 0.01, N - 0.01):
        if GABLE_VENT[2] - 0.06 < gy < GABLE_VENT[3] + 0.06:
            v_edge = GABLE_VENT[1] / 2 + 0.07
            if half_span > v_edge + 0.08:
                seg = half_span - v_edge
                for sx in (-1, 1):
                    b.box((sx * (v_edge + seg / 2), gy, gz), (seg, 0.02, 0.02), m["board_line"])
        else:
            b.box((0.0, gy, gz), (2 * half_span, 0.02, 0.02), m["board_line"])

for gz, out_dir in ((S, 1), (N, -1)):
    b.box((0.0, 3.46, gz + out_dir * 0.02), (0.46, 0.44, 0.04), m["trim"])
    b.box((0.0, 3.46, gz + out_dir * 0.035), (0.34, 0.32, 0.02), m["dark"])

# Economical exterior maintenance & repairs:
# Splash-stained base skirt, bolted galvanized rot-repair kick flashing on west/rear base,
# and fresher pine replacement clapboards on front-east pier and rear lower wall.
b.box((W - 0.012, 0.11, 0.0), (0.016, 0.22, WZ - 0.24), m["galv"])    # west base rot flashing
b.box((0.0, 0.11, N - 0.012), (WX - 0.24, 0.22, 0.016), m["stain"])
b.box((-1.45, 0.11, N - 0.015), (2.20, 0.22, 0.018), m["galv"])       # galvanized sill repair strip
b.box((E + 0.012, 0.12, -0.55), (0.016, 0.24, 4.10), m["stain"])
for py in (0.38, 0.63):
    b.box((2.00, py, S + 0.014), (1.16, 0.22, 0.016), m["patch"])     # front-east pier board repair
for py in (0.63, 0.88):
    b.box((1.35, py, N - 0.014), (1.65, 0.22, 0.016), m["patch"])     # rear-east board replacement
for py in (1.38, 1.63):
    b.box((W - 0.014, py, 2.05), (0.016, 0.22, 1.40), m["patch"])     # west wall patch

# Exterior corner trim boards.
for cx in (W + 0.06, E - 0.06):
    for cz in (N + 0.06, S - 0.06):
        b.box((cx, EAVES / 2, cz), (0.16, EAVES, 0.16), m["trim"])


# --- 3. Windows, permanently open vehicle portal & separate east pedestrian entrance.
def frame_window_x(z_face, out_dir, mid_x, w, sill, head, mullions=1):
    h = head - sill
    ym = (sill + head) / 2
    b.box((mid_x, ym, z_face - out_dir * (T / 2)), (w, h, 0.03), m["glass"])
    b.box((mid_x, sill - 0.03, z_face + out_dir * 0.035), (w + 0.14, 0.06, 0.10), m["trim"])
    b.box((mid_x, head + 0.035, z_face + out_dir * 0.02), (w + 0.14, 0.07, 0.05), m["trim"])
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 + 0.035), ym, z_face + out_dir * 0.02), (0.07, h, 0.05), m["trim"])
    if mullions == 1:
        b.box((mid_x, ym, z_face - out_dir * (T / 2)), (0.04, h, 0.05), m["trim"])


def frame_window_z(x_face, out_dir, mid_z, w, sill, head, mullions=1):
    h = head - sill
    ym = (sill + head) / 2
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.03, h, w), m["glass"])
    b.box((x_face + out_dir * 0.035, sill - 0.03, mid_z), (0.09, 0.06, w + 0.14), m["trim"])
    b.box((x_face + out_dir * 0.02, head + 0.035, mid_z), (0.05, 0.07, w + 0.14), m["trim"])
    for sz in (-1, 1):
        b.box((x_face + out_dir * 0.02, ym, mid_z + sz * (w / 2 + 0.035)), (0.05, h, 0.07), m["trim"])
    if mullions == 1:
        b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.05, h, 0.04), m["trim"])
    elif mullions == 2:
        for dz in (-w / 6, w / 6):
            b.box((x_face - out_dir * (T / 2), ym, mid_z + dz), (0.05, h, 0.04), m["trim"])


frame_window_x(S, 1, 2.00, 0.74, 1.14, 2.06, mullions=0)
frame_window_x(N, -1, -0.35, 1.36, 1.16, 2.08, mullions=1)
frame_window_z(W, -1, -0.40, 1.36, 1.14, 2.08, mullions=1)
frame_window_z(E, 1, -0.30, 1.64, 1.08, 2.08, mullions=2)

# Permanently open vehicle portal casing (kept strictly outside clear 3.20 x 2.50 m opening).
BX_L = BAY_DOOR[0] - BAY_DOOR[1] / 2
BX_R = BAY_DOOR[0] + BAY_DOOR[1] / 2
for jx, sx in ((BX_L, -1), (BX_R, 1)):
    b.box((jx + sx * 0.055, BAY_DOOR[2] / 2, S - T / 2), (0.11, BAY_DOOR[2], T + 0.05), m["trim"])
    # Galvanized steel bumper/mirror rub-guards bolted round lower portal jambs (y = 0..0.92 m).
    b.box((jx + sx * 0.045, 0.46, S - T / 2), (0.09, 0.92, T + 0.07), m["galv"])
    # Empty iron hinge pintles left on outer jambs from the unshipped heavy timber doors.
    for hy in (0.48, 1.98):
        b.box((jx + sx * 0.08, hy, S + 0.045), (0.04, 0.12, 0.05), m["iron"])

# Heavy structural timber lintel & short corrugated drip hood over open vehicle entrance.
b.box((BAY_DOOR[0], BAY_DOOR[2] + 0.09, S - T / 2),
      (BAY_DOOR[1] + 0.28, 0.18, T + 0.06), m["timber"])
b.slab(
    [(BX_L - 0.16, S + 0.36), (BX_R + 0.16, S + 0.36),
     (BX_R + 0.16, S), (BX_L - 0.16, S)],
    2.64, 2.80, m["roof"],
    bottom_y=[2.64, 2.64, 2.75, 2.75],
    top_y=[2.68, 2.68, 2.80, 2.80],
)
for sx in (-1, 1):
    hx = BAY_DOOR[0] + sx * (BAY_DOOR[1] / 2 + 0.08)
    b.beam((hx, 2.48, S + 0.03), (hx, 2.65, S + 0.30), 0.05, 0.05, m["iron"])
# Exterior dusk bulkhead work lamp centred on the front gable above the drip hood.
b.box((BAY_DOOR[0], 2.98, S + 0.03), (0.24, 0.14, 0.08), m["iron"])
b.box((BAY_DOOR[0], 2.97, S + 0.075), (0.18, 0.09, 0.03), m["lamp"])

# Separate east pedestrian entrance (+x at z = +2.18, clear 1.08 x 2.22 m) + pinned-open door.
for sz in (-1, 1):
    b.box((E + 0.02, SIDE_DOOR[2] / 2, SIDE_DOOR[0] + sz * (SIDE_DOOR[1] / 2 + 0.045)),
          (0.05, SIDE_DOOR[2], 0.09), m["trim"])
b.box((E + 0.02, SIDE_DOOR[2] + 0.045, SIDE_DOOR[0]),
      (0.05, 0.09, SIDE_DOOR[1] + 0.18), m["trim"])
# Timber door leaf swung 180 deg flat against the front-east exterior pier (z: +2.78..+3.68).
b.box((E + 0.04, 1.09, SIDE_DOOR[0] + SIDE_DOOR[1] / 2 + 0.51), (0.045, 2.16, 0.90), m["trim"])
b.box((E + 0.075, 1.00, SIDE_DOOR[0] + SIDE_DOOR[1] / 2 + 0.84), (0.035, 0.12, 0.04), m["iron"])
# Compact rain hood over pedestrian door (projects 0.22 m to x = +2.97, matching side eaves).
b.slab(
    [(E, SIDE_DOOR[0] + 0.68), (E + 0.22, SIDE_DOOR[0] + 0.68),
     (E + 0.22, SIDE_DOOR[0] - 0.68), (E, SIDE_DOOR[0] - 0.68)],
    2.32, 2.48, m["galv"],
    bottom_y=[2.44, 2.32, 2.32, 2.44],
    top_y=[2.48, 2.36, 2.36, 2.48],
)

# --- 4. Corrugated metal gable roof (ridge="z", hollow underside) & mismatched repair panel.
ROOF_X = WX / 2 + 0.22              # 2.97 m (0.22 m side overhang)
ROOF_Z = WZ / 2 + 0.24              # 3.99 m (0.24 m front/rear verge overhang)
Y_EAVE = y_roof_under(ROOF_X)       # 2.758 m underside at x = +-2.97
ROOF_THICK = 0.06                   # top ridge at 4.06 m

# West (-x) and East (+x) roof slopes (mutually disjoint along x = 0, sit at/above walls).
b.slab(
    [(-ROOF_X, ROOF_Z), (0.0, ROOF_Z), (0.0, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_EAVE, Y_RIDGE, Y_RIDGE, Y_EAVE],
    top_y=[Y_EAVE + ROOF_THICK, Y_RIDGE + ROOF_THICK,
           Y_RIDGE + ROOF_THICK, Y_EAVE + ROOF_THICK],
)
b.slab(
    [(0.0, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, -ROOF_Z), (0.0, -ROOF_Z)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_RIDGE, Y_EAVE, Y_EAVE, Y_RIDGE],
    top_y=[Y_RIDGE + ROOF_THICK, Y_EAVE + ROOF_THICK,
           Y_EAVE + ROOF_THICK, Y_RIDGE + ROOF_THICK],
)

# Newer bright-galvanized corrugated replacement panel on west slope + bitumen mastic lap seam.
GX0, GX1 = -2.85, -0.55
GY0 = y_roof_under(abs(GX0)) + ROOF_THICK + 0.004
GY1 = y_roof_under(abs(GX1)) + ROOF_THICK + 0.004
b.slab(
    [(GX0, -0.35), (GX1, -0.35), (GX1, -2.55), (GX0, -2.55)],
    GY0, GY1 + 0.010, m["galv"],
    bottom_y=[GY0, GY1, GY1, GY0],
    top_y=[GY0 + 0.010, GY1 + 0.010, GY1 + 0.010, GY0 + 0.010],
)
b.beam((GX1, GY1 + 0.012, -0.33), (GX1, GY1 + 0.012, -2.57), 0.12, 0.012, m["tar"])

# Corrugated standing ribs running down the -x and +x slopes, ridge flashing & bargeboards.
for iz in range(13):
    rz = -3.60 + iz * 0.60
    for sx in (-1, 1):
        rib_mat = m["galv"] if (sx == -1 and -2.55 <= rz <= -0.35) else m["roof"]
        b.beam((sx * 0.08, y_roof_under(0.08) + ROOF_THICK + 0.016, rz),
               (sx * (ROOF_X - 0.04), Y_EAVE + ROOF_THICK + 0.016, rz),
               0.05, 0.022, rib_mat)

b.box((0.0, Y_RIDGE + ROOF_THICK + 0.016, 0.0), (0.22, 0.04, 2 * ROOF_Z + 0.02), m["galv"])
for sz in (-1, 1):
    vz = sz * (ROOF_Z - 0.03)
    for sx in (-1, 1):
        b.beam((0.0, Y_RIDGE + 0.03, vz), (sx * ROOF_X, Y_EAVE + 0.03, vz), 0.05, 0.09, m["trim"])
# Side galvanized eaves gutters & rear corner downspouts.
for sx in (-1, 1):
    b.box((sx * (ROOF_X + 0.035), Y_EAVE - 0.01, 0.0), (0.07, 0.06, 2 * ROOF_Z - 0.08), m["galv"])
    b.box((sx * (E + 0.06), 1.38, N + 0.22), (0.055, 2.72, 0.055), m["galv"])
    b.beam((sx * (ROOF_X + 0.02), Y_EAVE - 0.02, N + 0.22),
           (sx * (E + 0.06), 2.68, N + 0.22), 0.055, 0.055, m["galv"])

# --- 5. Exposed interior roof rafters, raised collar ties (y = 3.22 m) & stored spare lumber.
IW, IE, IN, IS = W + T, E - T, N + T, S - T     # x in [-2.57, +2.57], z in [-3.57, +3.57]
for rz in (-2.55, -0.85, 0.85, 2.55):
    for sx in (-1, 1):
        b.beam((0.0, Y_RIDGE - 0.04, rz), (sx * IW, y_roof_under(abs(IW)) - 0.04, rz),
               0.06, 0.10, m["timber"])
    # Raised collar tie at y = 3.22 m (leaves 3.17 m full headroom over the car bay).
    tie_x = (Y_RIDGE - 3.22) / SLOPE - 0.08
    b.box((0.0, 3.22, rz), (2 * tie_x, 0.09, 0.05), m["timber"])

# Thrifty DIY detail: two spare pine repair boards stored across the rear two collar ties.
for lx, lw in ((0.72, 0.22), (1.02, 0.18)):
    b.box((lx, 3.285, -1.70), (lw, 0.035, 2.10), m["patch"])

# Parking-bay wall guards: rear timber bumper-stop rail & west rubber door-edge guard strip.
b.box((-0.35, 0.52, IN + 0.035), (2.70, 0.18, 0.07), m["timber"])
b.box((IW + 0.015, 0.72, -0.10), (0.03, 0.14, 3.20), m["tar"])

# --- 6. East-wall workbench, vice, modest tool chest, spanner board & 4-tier parts shelving.
# Workbench under the east daylight window: x in [+1.95, +2.56], z in [-1.42, +1.08] (2.50 x 0.61 m).
WB_X0, WB_X1 = 1.95, IE - 0.01
WB_Z0, WB_Z1 = -1.42, 1.08
WB_W, WB_D = WB_X1 - WB_X0, WB_Z1 - WB_Z0
WB_XM, WB_ZM = (WB_X0 + WB_X1) / 2, (WB_Z0 + WB_Z1) / 2

b.box((WB_XM, 0.885, WB_ZM), (WB_W, 0.05, WB_D), m["timber"])          # thick plank worktop
b.box((WB_XM + 0.02, 0.24, WB_ZM), (WB_W - 0.06, 0.035, WB_D - 0.10), m["boards"])
for lx in (WB_X0 + 0.05, WB_X1 - 0.05):
    for lz in (WB_Z0 + 0.06, WB_ZM, WB_Z1 - 0.06):
        b.box((lx, 0.43, lz), (0.075, 0.86, 0.075), m["timber"])
# Single clean collision volume for the entire workbench assembly.
b.hit((WB_XM, 0.46, WB_ZM), (WB_W, 0.92, WB_D))

# Cast-iron bench vice bolted to the front-north bench corner (x = 2.02, z = +0.86).
b.box((2.04, 0.96, 0.86), (0.18, 0.10, 0.14), m["iron"])
b.box((1.94, 0.98, 0.86), (0.04, 0.12, 0.15), m["iron"])               # movable front jaw
b.box((1.88, 0.96, 0.86), (0.08, 0.025, 0.025), m["galv"])             # lead screw spindle
b.box((1.85, 0.96, 0.86), (0.02, 0.22, 0.02), m["galv"])               # vice Tommy bar

# Modest red 2-drawer steel mechanic's tool chest on the south end of the workbench.
b.box((2.30, 1.07, -1.04), (0.36, 0.32, 0.58), m["tool_red"])
b.box((2.30, 1.24, -1.04), (0.37, 0.03, 0.59), m["tool_red"])          # closed lid
for dy in (1.00, 1.12):
    b.box((2.115, dy, -1.04), (0.015, 0.09, 0.50), m["iron"])
    b.box((2.105, dy + 0.02, -1.04), (0.015, 0.02, 0.36), m["galv"])   # drawer pull
# Battery charger / oil filter cartons on the lower workbench shelf.
b.box((2.28, 0.36, 0.35), (0.32, 0.20, 0.38), m["iron"])
b.box((2.28, 0.35, -0.45), (0.34, 0.18, 0.44), m["cardboard"])

# Wall-mounted spanner & socket pegboard between east window and pedestrian door (z: +0.60..+1.38).
b.box((IE - 0.015, 1.48, 0.99), (0.025, 0.68, 0.78), m["dark"])
b.box((IE - 0.028, 1.81, 0.99), (0.02, 0.04, 0.80), m["trim"])
for i, wz in enumerate((0.72, 0.86, 1.00, 1.14, 1.26)):
    wh = 0.34 - i * 0.04
    b.box((IE - 0.035, 1.54, wz), (0.015, wh, 0.032), m["galv"])       # graded spanner set

# 4-tier parts & fluids shelving + tucked jack/axle-stands in north-east strip:
# x in [+2.03, +2.56], z in [-3.53, -1.52] (disjoint from workbench at z = -1.42 and walls!).
SH_X0, SH_X1 = 2.03, IE - 0.01
SH_Z0, SH_Z1 = -3.53, -1.92
SH_W, SH_D = SH_X1 - SH_X0, SH_Z1 - SH_Z0
SH_XM, SH_ZM = (SH_X0 + SH_X1) / 2, (SH_Z0 + SH_Z1) / 2

for lx in (SH_X0 + 0.025, SH_X1 - 0.025):
    for lz in (SH_Z0 + 0.025, SH_Z1 - 0.025):
        b.box((lx, 0.91, lz), (0.045, 1.82, 0.045), m["iron"])
for sy in (0.08, 0.64, 1.18, 1.72):
    b.box((SH_XM, sy, SH_ZM), (SH_W, 0.035, SH_D), m["timber"])

# Shelf contents: two stacked spare seasonal tyres (bottom), coolant jugs, waste-oil can, part boxes.
for ty in (0.10, 0.31):
    b.seen.lathe((SH_XM - 0.02, -(SH_Z0 + 0.44)),
                 [(ty, 0.14), (ty + 0.01, 0.25), (ty + 0.19, 0.25), (ty + 0.20, 0.14)],
                 10, [m["iron"], m["tar"], m["iron"]])
b.box((SH_XM, 0.26, SH_Z1 - 0.34), (0.36, 0.32, 0.42), m["dark"])      # sealed waste-oil jerrycan
for jz in (-3.22, -2.92, -2.62):
    b.box((SH_XM - 0.02, 0.80, jz), (0.24, 0.28, 0.18), m["jug_blue"]) # coolant & screenwash jugs
for bz, bw in ((-2.22, 0.38), (-3.05, 0.52), (-2.38, 0.44)):
    by = 0.79 if bz == -2.22 else 1.33
    b.box((SH_XM, by, bz), (0.34, 0.24, bw), m["cardboard"])           # filter & brake-pad cartons
# Pair of red steel axle stands on second shelf + compact trolley jack tucked at z = -1.68.
for az in (-2.08, -2.36):
    b.box((SH_XM - 0.04, 1.32, az), (0.20, 0.24, 0.20), m["tool_red"])
    b.box((SH_XM - 0.04, 1.48, az), (0.06, 0.10, 0.12), m["iron"])
b.box((2.26, 0.09, -1.68), (0.48, 0.14, 0.24), m["tool_red"])          # low-profile hydraulic jack
b.box((2.46, 0.58, -1.68), (0.035, 0.96, 0.035), m["iron"])            # upright pump handle
# Single clean collider enclosing the shelving unit and tucked trolley jack.
b.hit(((1.95 + SH_X1) / 2, 0.91, (-3.53 + -1.50) / 2), (SH_X1 - 1.95, 1.82, -1.50 - (-3.53)))

# --- 7. Practical overhead shop-light battens matching LIGHTS.
for lx, ly, lz in LIGHTS:
    hang_top = y_roof_under(abs(lx)) - 0.02
    for dz in (-0.42, 0.42):
        b.box((lx, (ly + 0.05 + hang_top) / 2, lz + dz),
              (0.02, hang_top - (ly + 0.05), 0.02), m["iron"])
    b.box((lx, ly + 0.04, lz), (0.22, 0.05, 1.18), m["galv"])          # steel reflector hood
    for dx in (-0.055, 0.055):
        b.box((lx + dx, ly, lz), (0.04, 0.035, 1.12), m["lamp"])       # twin LED/fluorescent tubes

b.done(
    "Tolvermill shift-worker's detached residential garage: 5.5 x 7.5 m weathered timber frame "
    "on an oil-stained concrete slab, corrugated metal front-gable roof (ridge 4.06 m) with "
    "galvanized repair panel, permanently open 3.20 x 2.50 m front vehicle entrance, separate "
    "1.08 x 2.22 m east pedestrian door, clear full-sized sedan bay, daylight workbench with "
    "vice and tool chest, 4-tier parts shelving and three shop lights. Zero at slab centre "
    "threshold; front to +z. Solid shape: 'solid-colonly'.",
    shots=(("front", 26, 14), ("back", 206, 14)),
)
