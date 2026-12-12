"""Tolvermill's shift cafe across Main Street from the general store, facing the village
green (START_HERE.md, first delivery). A 2000s cafe conversion of a one-storey timber
village building where early and late shift workers grab hot food and coffee in the ten
minutes before the 05:40, 13:40 and 21:40 Wendwater works bus. Nothing named or lettered.

Run with:  python art/build.py mill_cafe
Writes mods/base/models/mill_cafe.glb and its record to art/data/.

A one-storey frame shell 7 x 8 m of weathered cream clapboards with muted green trim, a
shallow side-facing gable (ridge along x, side eaves 0.21 m), a bracketed metal porch
canopy over the centred front door (projection 0.88 m), two big front windows overlooking
the green, booth windows along the recognizable south/west side, a short rooftop kitchen
exhaust vent, and an open rear service doorway. Inside, one ground-floor room (3.0 m to
its ceiling) with a clear 1.56 m entrance and a straight, unobstructed route to the
service counter, a framed kitchen pass into the rear cooking bay, two dining booths along
the -x wall, and three window stools at a front bar along the +x front window.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the main
door) to +z. Zero on the ground at threshold level, centred on the 7 x 8 m shell.

Roles: "boards", "board_line", "trim", "roof", "glass", "dark", "floor", "timber",
"counter", "seat", "steel", "sign", "footing", "iron", "ceramic", "pastry".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#e6dbc1",
    "board_line": "#c8bba0",
    "trim": "#486b58",
    "roof": "#4f5450",
    "glass": "#293438",
    "dark": "#1b1a18",
    "floor": "#876746",
    "timber": "#6d5034",
    "counter": "#556e5d",
    "seat": "#7c3b2e",
    "steel": "#9aa0a2",
    "sign": "#314b3d",
    "footing": "#7a756a",
    "iron": "#383b3d",
    "ceramic": "#ebe5d8",
    "pastry": "#c99648",
}

oc.reset()
SHINY = ("glass", "roof", "iron", "steel", "ceramic")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_cafe")

WX, WZ = 7.0, 8.0                   # 7 m frontage along x, 8 m depth along z
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20                            # exterior wall thickness
GF = 3.00                           # interior ceiling height
EAVES = 3.20                        # wall plate / eaves height
RISE = 1.15                         # shallow side-facing gable rise (ridge at y = 4.35)

DOOR = (0.0, 1.56, 2.35)            # main front entrance: x, clear width, clear head
BACK_DOOR = (2.45, 1.05, 2.25)      # rear service doorway: x, clear width, clear head
FRONT_WIN = ((-2.05, 1.80), (2.05, 1.80))
BOOTH_WIN = (2.77, 0.79)            # z centres of the two -x booth windows
COUNTER_FRONT = (0.0, -0.30)        # where a customer stands at the counter (x, z)
LIGHTS = (
    (0.0, 2.65, 1.65),              # front dining room, booths and window bar
    (-0.15, 2.65, -1.15),           # service counter and kitchen pass
    (-0.50, 2.65, -3.05),           # rear kitchen bay behind the pass
)

# --- Footing (flush at y = 0 threshold, 0.12 m margin) and planked floor.
b.box((0.0, -0.60, 0.0), (WX + 0.24, 1.20, WZ + 0.24), m["footing"], solid=True)
b.box((0.0, 0.01, 0.0), (WX - 2 * T, 0.02, WZ - 2 * T), m["floor"])
for i in range(1, int((WX - 2 * T) / 0.30)):
    b.box((W + T + 0.30 * i, 0.021, 0.0), (0.014, 0.004, WZ - 2 * T), m["dark"])

# --- Exterior walls with real physical gaps at every door and window.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2])] + [(x, w, 0.80, 2.35) for x, w in FRONT_WIN]
back_gaps = [(BACK_DOOR[0], BACK_DOOR[1], 0.0, BACK_DOOR[2]), (-2.25, 1.10, 1.15, 2.15)]
west_gaps = [(z, 1.16, 0.82, 2.25) for z in BOOTH_WIN] + [(-2.85, 0.90, 1.20, 2.15)]
east_gaps = [(1.10, 1.40, 1.05, 2.25), (-1.65, 0.95, 1.20, 2.15)]

b.wall("x", S - T / 2, W, E, EAVES, m["boards"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["boards"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["boards"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["boards"], gaps=east_gaps, thick=T)


def lines(a0, a1, top_y, gaps, put):
    """Clapboard shadow lines every 0.25 m from a0 to a1, broken cleanly round openings."""
    for i in range(1, int(top_y / 0.25)):
        y = 0.25 * i
        cuts = sorted(
            (mid - w / 2 - 0.09, mid + w / 2 + 0.09)
            for mid, w, sill, head in gaps
            if sill - 0.09 < y < head + 0.09
        )
        u = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > u + 0.04:
                put((u + c0) / 2, y, c0 - u)
            u = max(u, c1)


# Front (+z), back (-z) and side (-x, +x) clapboards, plus gable-triangle clapboards.
CANOPY_BAND = [(0.0, 2.84, 2.52, 3.16)]
BACK_HOOD_BAND = [(BACK_DOOR[0], 1.56, 2.28, 2.66)]
lines(W + 0.14, E - 0.14, EAVES, front_gaps + CANOPY_BAND,
      lambda u, y, n: b.box((u, y, S + 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(W + 0.14, E - 0.14, EAVES, back_gaps + BACK_HOOD_BAND,
      lambda u, y, n: b.box((u, y, N - 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(N + 0.14, S - 0.14, EAVES, west_gaps,
      lambda u, y, n: b.box((W - 0.01, y, u), (0.02, 0.02, n), m["board_line"]))
lines(N + 0.14, S - 0.14, EAVES, east_gaps,
      lambda u, y, n: b.box((E + 0.01, y, u), (0.02, 0.02, n), m["board_line"]))

# Corner trim boards (tucked within 0.02 m of the shell corners).
for cx in (W + 0.07, E - 0.07):
    for cz in (N + 0.07, S - 0.07):
        b.box((cx, EAVES / 2, cz), (0.18, EAVES, 0.18), m["trim"])
b.box((0.0, 0.10, S + 0.015), (WX - 1.60, 0.20, 0.03), m[" foot_trim"] if " foot_trim" in m else m["trim"], seen=False)


def frame_window_x(z_face, out_dir, mid_x, w, sill, head, mullion=True):
    """Glass and muted-green exterior casing on a front/back wall (glass never solid)."""
    h = head - sill
    ym = (sill + head) / 2
    b.box((mid_x, ym, z_face - out_dir * (T / 2)), (w, h, 0.04), m["glass"])
    b.box((mid_x, sill - 0.03, z_face + out_dir * 0.04), (w + 0.16, 0.07, 0.12), m["trim"])
    b.box((mid_x, head + 0.04, z_face + out_dir * 0.02), (w + 0.16, 0.09, 0.06), m["trim"])
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 + 0.04), ym, z_face + out_dir * 0.02), (0.08, h, 0.05), m["trim"])
    if mullion:
        b.box((mid_x, ym, z_face - out_dir * (T / 2)), (0.05, h, 0.06), m["trim"])


def frame_window_z(x_face, out_dir, mid_z, w, sill, head, mullion=False):
    """Glass and muted-green exterior casing on a west/east side wall (within 0.08 m overhang)."""
    h = head - sill
    ym = (sill + head) / 2
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.04, h, w), m["glass"])
    b.box((x_face + out_dir * 0.035, sill - 0.03, mid_z), (0.10, 0.07, w + 0.14), m["trim"])
    b.box((x_face + out_dir * 0.02, head + 0.04, mid_z), (0.05, 0.09, w + 0.14), m["trim"])
    for sz in (-1, 1):
        b.box((x_face + out_dir * 0.02, ym, mid_z + sz * (w / 2 + 0.035)), (0.05, h, 0.07), m["trim"])
    if mullion:
        b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.06, h, 0.05), m["trim"])


# Big front windows overlooking the green, rear kitchen window, and side windows.
for x, w in FRONT_WIN:
    frame_window_x(S, 1, x, w, 0.80, 2.35, mullion=True)
frame_window_x(N, -1, -2.25, 1.10, 1.15, 2.15, mullion=False)
for z in BOOTH_WIN:
    frame_window_z(W, -1, z, 1.16, 0.82, 2.25, mullion=True)
frame_window_z(W, -1, -2.85, 0.90, 1.20, 2.15, mullion=False)
frame_window_z(E, 1, 1.10, 1.40, 1.05, 2.25, mullion=True)
frame_window_z(E, 1, -1.65, 0.95, 1.20, 2.15, mullion=False)

# Front entrance casing (clear opening 1.56 x 2.35 m, NO glass in entrance).
for sx in (-1, 1):
    b.box((DOOR[0] + sx * (DOOR[1] / 2 + 0.05), DOOR[2] / 2, S + 0.02), (0.10, DOOR[2], 0.06), m["trim"])
b.box((DOOR[0], DOOR[2] + 0.05, S + 0.02), (DOOR[1] + 0.20, 0.10, 0.06), m["trim"])

# Rear service doorway casing (clear opening 1.05 x 2.25 m) + open timber door leaf flat against wall.
for sx in (-1, 1):
    b.box((BACK_DOOR[0] + sx * (BACK_DOOR[1] / 2 + 0.05), BACK_DOOR[2] / 2, N - 0.02), (0.10, BACK_DOOR[2], 0.06), m["trim"])
b.box((BACK_DOOR[0], BACK_DOOR[2] + 0.05, N - 0.02), (BACK_DOOR[1] + 0.20, 0.10, 0.06), m["trim"])
# Pinned-open rear service door leaf swung 180 deg flat against the exterior wall clear of the gap.
b.box((BACK_DOOR[0] - BACK_DOOR[1] - 0.06, 1.10, N - 0.045), (0.98, 2.18, 0.05), m["trim"])
b.box((BACK_DOOR[0] - BACK_DOOR[1] - 0.42, 1.02, N - 0.08), (0.04, 0.14, 0.04), m["iron"])

# --- Ceiling, shallow side-facing gable roof (side eaves 0.21 m <= 0.25 m), and kitchen vent.
b.box((0.0, GF + 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["boards"], solid=True)

# Flush attic gable core (ridge along x) so the cream gable walls align cleanly with W and E walls.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["boards"], ridge="x", ends=m["boards"], solid=True)
for iy in (1, 2, 3):
    gy = EAVES + 0.25 * iy
    span = WZ * (1.0 - (gy - EAVES) / RISE) - 0.35
    if span > 0.6:
        for gx in (W - 0.01, E + 0.01):
            if abs(gy - 3.70) > 0.18:
                b.box((gx, gy, 0.0), (0.02, 0.02, span), m["board_line"])
# Small louvered gable-end vents on both side gables.
for gx, out_dir in ((W, -1), (E, 1)):
    b.box((gx + out_dir * 0.02, 3.72, 0.0), (0.04, 0.42, 0.56), m["trim"])
    b.box((gx + out_dir * 0.035, 3.72, 0.0), (0.02, 0.30, 0.44), m["dark"])

# Overhanging pitched roof planes: side eaves 0.20 m (x = +-3.70), front/back eaves 0.25 m (z = +-4.25).
ROOF_X = WX / 2 + 0.20              # 3.70 m (0.20 m side overhang)
ROOF_Z = WZ / 2 + 0.25              # 4.25 m (0.25 m front/rear overhang)
EAVE_DROP = RISE * (ROOF_Z / (WZ / 2))
Y_RIDGE = EAVES + RISE              # 4.35 m underside at ridge
Y_EAVE = Y_RIDGE - EAVE_DROP        # 3.128 m underside at z = +-4.25 (meets wall top 3.20 m at z = +-4.00)
ROOF_THICK = 0.08

b.slab(
    [(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, ROOF_Z), (-ROOF_X, ROOF_Z)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE, Y_EAVE],
    top_y=[Y_RIDGE + ROOF_THICK, Y_RIDGE + ROOF_THICK, Y_EAVE + ROOF_THICK, Y_EAVE + ROOF_THICK],
)
b.slab(
    [(-ROOF_X, -ROOF_Z), (ROOF_X, -ROOF_Z), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_EAVE, Y_EAVE, Y_RIDGE, Y_RIDGE],
    top_y=[Y_EAVE + ROOF_THICK, Y_EAVE + ROOF_THICK, Y_RIDGE + ROOF_THICK, Y_RIDGE + ROOF_THICK],
)
# Ridge cap, green eave fascias and gable rake boards (max |x| = 3.71 m <= 3.75 m limit).
b.box((0.0, Y_RIDGE + ROOF_THICK + 0.01, 0.0), (2 * ROOF_X + 0.02, 0.05, 0.18), m["roof"])
for sz in (-1, 1):
    b.box((0.0, Y_EAVE + 0.04, sz * (ROOF_Z - 0.02)), (2 * ROOF_X, 0.10, 0.04), m["trim"])
for sx in (-1, 1):
    rx = sx * (ROOF_X - 0.03)
    b.beam((rx, Y_RIDGE + 0.03, 0.0), (rx, Y_EAVE + 0.03, ROOF_Z), 0.06, 0.09, m["trim"])
    b.beam((rx, Y_RIDGE + 0.03, 0.0), (rx, Y_EAVE + 0.03, -ROOF_Z), 0.06, 0.09, m["trim"])

# Short rooftop kitchen exhaust vent over the rear cooking line.
VX, VZ = -0.35, -3.15
b.box((VX, 3.55, VZ), (0.50, 0.24, 0.50), m["iron"])
b.box((VX, 3.96, VZ), (0.34, 0.88, 0.34), m["steel"], solid=True)
b.box((VX, 4.43, VZ), (0.26, 0.08, 0.26), m["dark"])
b.box((VX, 4.50, VZ), (0.48, 0.06, 0.48), m["steel"])

# Side utility meter box on the recognizable -x (Bridge Road) rear corner (max x = -3.58).
b.box((W - 0.04, 1.45, -3.45), (0.08, 0.38, 0.28), m["steel"])
b.box((W - 0.025, 2.25, -3.45), (0.04, 1.25, 0.04), m["iron"])

# --- Small metal front porch canopy on brackets (projection 0.88 m <= 1.00 m limit) & blank sign.
CW_HALF = 1.36
CZ = S + 0.86                       # canopy deck reaches z = 4.86 (fascia to 4.88)
b.slab(
    [(-CW_HALF, S), (CW_HALF, S), (CW_HALF, CZ), (-CW_HALF, CZ)],
    2.48, 2.74, m["roof"], solid=True,
    bottom_y=[2.68, 2.68, 2.48, 2.48],
    top_y=[2.74, 2.74, 2.54, 2.54],
)
b.box((0.0, 2.51, CZ + 0.01), (2 * CW_HALF + 0.02, 0.08, 0.02), m["trim"])
for rx in (-1.20, -0.40, 0.40, 1.20):
    b.beam((rx, 2.755, S + 0.02), (rx, 2.555, CZ - 0.01), 0.035, 0.025, m["iron"])
for sx in (-1, 1):
    bx = sx * 0.98                  # centred on the solid piers between door and front windows
    b.box((bx, 2.34, S + 0.03), (0.07, 0.76, 0.06), m["trim"])
    b.beam((bx, 2.66, S + 0.04), (bx, 2.49, CZ - 0.08), 0.06, 0.06, m["trim"])
    b.beam((bx, 2.00, S + 0.04), (bx, 2.51, CZ - 0.18), 0.06, 0.06, m["trim"])

# Blank sign board above the front porch canopy (unlettered, matching village store style).
b.box((0.0, 2.95, S + 0.035), (3.40, 0.30, 0.05), m["sign"])
for dy in (-0.16, 0.16):
    b.box((0.0, 2.95 + dy, S + 0.05), (3.50, 0.04, 0.04), m["trim"])

# Small metal rain hood on brackets over the rear service door (projects 0.45 m to z = -4.45).
BZ = N - 0.45
b.slab(
    [(BACK_DOOR[0] - 0.72, BZ), (BACK_DOOR[0] + 0.72, BZ),
     (BACK_DOOR[0] + 0.72, N), (BACK_DOOR[0] - 0.72, N)],
    2.36, 2.56, m["roof"], solid=True,
    bottom_y=[2.36, 2.36, 2.50, 2.50],
    top_y=[2.41, 2.41, 2.55, 2.55],
)
for sx in (-1, 1):
    bx = BACK_DOOR[0] + sx * 0.62
    b.beam((bx, 2.08, N - 0.03), (bx, 2.37, BZ + 0.06), 0.05, 0.05, m["trim"])

# --- Interior room (IW = -3.30 .. IE = +3.30, IN = -3.80 .. IS = +3.80).
IW, IE, IN, IS = W + T, E - T, N + T, S - T

# 1. Service counter across the rear of the dining room (leaves 1.25 m passage on +x side).
C_X0, C_X1 = IW, 2.05               # x: -3.30 .. +2.05 (5.35 m wide; x: +2.05 .. +3.30 open corridor)
C_Z = -1.28                         # counter body z: -1.60 .. -0.96 (front face at z = -0.96)
C_W = C_X1 - C_X0
C_XM = (C_X0 + C_X1) / 2
b.box((C_XM, 0.49, C_Z), (C_W, 0.98, 0.64), m["counter"], solid=True)
b.box((C_XM, 0.07, -0.95), (C_W, 0.14, 0.03), m["dark"])
b.box((C_XM + 0.02, 1.005, C_Z + 0.03), (C_W + 0.06, 0.05, 0.76), m["timber"])
for i in range(7):
    b.box((-3.05 + i * 0.82, 0.52, -0.95), (0.05, 0.82, 0.02), m["trim"])

# Countertop items: glass pie/bap case, till, twin coffee urns and stacked mugs/trays.
b.box((-0.75, 1.05, -1.20), (1.08, 0.04, 0.42), m["timber"])
b.box((-0.75, 1.48, -1.20), (1.08, 0.03, 0.42), m["steel"])
b.box((-0.75, 1.26, -1.00), (1.04, 0.39, 0.02), m["glass"])
for sx in (-1, 1):
    b.box((-0.75 + sx * 0.52, 1.26, -1.20), (0.02, 0.39, 0.40), m["glass"])
b.box((-0.75, 1.25, -1.20), (1.00, 0.02, 0.34), m["steel"])
for px in (-1.05, -0.75, -0.45):
    b.box((px, 1.11, -1.20), (0.20, 0.07, 0.22), m["pastry"])
    b.box((px, 1.30, -1.20), (0.18, 0.06, 0.20), m["pastry"])

# Till / register at x = +0.50 (facing the straight walk-in line).
b.box((0.50, 1.14, -1.16), (0.38, 0.22, 0.34), m["iron"])
b.box((0.50, 1.29, -1.22), (0.30, 0.14, 0.08), m["dark"])
b.box((0.50, 1.30, -1.175), (0.24, 0.10, 0.02), m["ceramic"])

# Twin stainless coffee urns for shift rush + stacked trays on the -x return end.
for ux in (1.32, 1.72):
    b.seen.lathe((ux, 1.30), [(1.03, 0.13), (1.46, 0.13), (1.50, 0.09)], 10, m["steel"])
    b.box((ux, 1.15, -1.14), (0.04, 0.06, 0.08), m["dark"])
b.box((-2.45, 1.06, -1.20), (0.48, 0.06, 0.34), m["iron"])
for mx in (-1.95, -1.78):
    b.seen.lathe((mx, 1.22), [(1.03, 0.045), (1.13, 0.05)], 8, m["ceramic"])

# 2. Kitchen partition wall with framed kitchen pass (z = -2.35; leaves +x corridor open).
PASS = (-0.25, 2.20, 1.02, 2.05)    # mid_x, width, sill, head
b.wall("x", -2.35, IW, C_X1, GF, m["boards"], gaps=[PASS], thick=0.16)
b.box((C_X1 - 0.04, GF / 2, -2.35), (0.08, GF, 0.18), m["trim"])
# Stainless pass counter, side casings, heat-lamp bar and plates ready for pickup.
b.box((PASS[0], PASS[2] + 0.02, -2.35), (PASS[1] + 0.12, 0.05, 0.40), m["steel"])
for sx in (-1, 1):
    b.box((PASS[0] + sx * (PASS[1] / 2 + 0.04), (PASS[2] + PASS[3]) / 2, -2.35),
          (0.08, PASS[3] - PASS[2], 0.20), m["trim"])
b.box((PASS[0], PASS[3] + 0.04, -2.35), (PASS[1] + 0.24, 0.08, 0.20), m["trim"])
b.box((PASS[0], PASS[3] - 0.05, -2.35), (PASS[1] - 0.16, 0.06, 0.14), m["steel"])
for px in (-0.70, -0.20, 0.30):
    b.seen.lathe((px, 2.35), [(1.065, 0.11), (1.09, 0.13)], 10, m["ceramic"])

# Blank menu chalkboard mounted above the kitchen pass facing the entrance.
b.box((PASS[0], 2.54, -2.25), (2.36, 0.54, 0.05), m["trim"])
b.box((PASS[0], 2.54, -2.22), (2.22, 0.42, 0.02), m["dark"])

# Rear kitchen cooking line visible through the pass (leaves rear service door corridor clear).
b.box((-1.25, 0.45, -3.48), (4.10, 0.90, 0.64), m["steel"], solid=True)
b.box((-0.35, 0.93, -3.46), (1.35, 0.06, 0.54), m["iron"])          # flat-top griddle
b.box((-2.35, 0.92, -3.46), (0.76, 0.04, 0.48), m["dark"])          # prep sink basin
b.box((-0.35, 2.12, -3.40), (1.56, 0.34, 0.72), m["steel"])         # exhaust hood
b.box((-0.35, 2.64, -3.28), (0.34, 0.72, 0.34), m["steel"])         # riser duct to roof vent
b.box((-2.25, 1.58, -2.46), (1.40, 0.04, 0.26), m["timber"])        # kitchen storage shelf

# 3. Two dining booths along the -x (Bridge Road) wall: x in [-3.30, -1.60].
BX0, BX1 = IW, -1.60
BW = BX1 - BX0                      # 1.70 m booth width; leaves central room 4.90 m / 2.72 m clear
BXM = (BX0 + BX1) / 2


def booth_bench(z_seat, z_back, back_h):
    """One upholstered booth bench with timber base, red-brown seat cushion and back."""
    b.box((BXM, 0.20, z_seat), (BW, 0.40, 0.44), m["timber"])
    b.box((BXM, 0.43, z_seat), (BW - 0.02, 0.07, 0.46), m["seat"])
    b.box((BXM, back_h / 2, z_back), (BW, back_h, 0.10), m["timber"])
    b.box((BXM, 0.46 + (back_h - 0.50) / 2, z_back + (0.05 if z_seat > z_back else -0.05)),
          (BW - 0.04, back_h - 0.50, 0.05), m["seat"])


# Booth 1 (front, z = 1.75 .. 3.78; front bench back kept below y = 0.80 front window sill).
booth_bench(3.50, 3.74, 0.79)
b.hit((BXM, 0.40, 3.53), (BW, 0.80, 0.52))

# Shared double-sided divider bench between Booth 1 and Booth 2 at z = 1.78.
b.box((BXM, 0.54, 1.78), (BW, 1.08, 0.14), m["timber"])
for sz in (-1, 1):
    b.box((BXM, 0.20, 1.78 + sz * 0.28), (BW, 0.40, 0.42), m["timber"])
    b.box((BXM, 0.43, 1.78 + sz * 0.28), (BW - 0.02, 0.07, 0.44), m["seat"])
    b.box((BXM, 0.74, 1.78 + sz * 0.08), (BW - 0.04, 0.56, 0.05), m["seat"])
b.hit((BXM, 0.54, 1.78), (BW, 1.08, 1.00))

# Booth 2 north bench (facing +z, back at z = -0.20).
booth_bench(0.06, -0.18, 1.08)
b.hit((BXM, 0.54, 0.03), (BW, 1.08, 0.52))

# Two booth tables aligned with the two -x side windows (z = 2.77 and z = 0.79).
for tz in BOOTH_WIN:
    b.box((BXM + 0.03, 0.73, tz), (BW - 0.08, 0.05, 0.62), m["timber"], solid=True)
    b.box((BXM + 0.03, 0.36, tz), (0.12, 0.70, 0.12), m["iron"])
    b.box((BXM + 0.03, 0.02, tz), (0.42, 0.03, 0.42), m["iron"])
    b.box((IW + 0.08, 0.82, tz), (0.10, 0.14, 0.16), m["steel"])    # napkin & condiment caddy

# 4. Front window counter bar and three window stools overlooking the village green (+x front).
WB_X0, WB_X1 = 1.12, IE - 0.06      # x: +1.12 .. +3.24 (leaves 2.72 m clear entry corridor to x = -1.60)
WB_W = WB_X1 - WB_X0
WB_XM = (WB_X0 + WB_X1) / 2
b.box((WB_XM, 0.94, IS - 0.21), (WB_W, 0.05, 0.42), m["timber"], solid=True)
for sx in (WB_X0 + 0.08, WB_X1 - 0.08):
    b.box((sx, 0.46, IS - 0.20), (0.06, 0.92, 0.36), m["trim"], solid=True)
b.box((WB_XM, 0.22, IS - 0.36), (WB_W - 0.12, 0.04, 0.04), m["iron"])  # footrest rail

for sx in (1.48, 2.18, 2.88):
    sz = IS - 0.78                  # z = +3.02
    b.seen.lathe(
        (sx, -sz),
        [(0.0, 0.16), (0.03, 0.16), (0.04, 0.04), (0.64, 0.04), (0.65, 0.18), (0.71, 0.18)],
        10,
        [m["iron"], m["iron"], m["iron"], m["iron"], m["seat"]],
    )
    b.hit((sx, 0.36, sz), (0.34, 0.72, 0.34))

# 5. Wall coat hook rail on the +x dining wall (0.06 m shallow, keeps floor completely clear).
b.box((IE - 0.02, 1.68, 2.10), (0.04, 0.12, 0.90), m["trim"])
for hz in (1.78, 2.10, 2.42):
    b.box((IE - 0.05, 1.66, hz), (0.05, 0.05, 0.03), m["iron"])

# 6. Ceiling pendant lamps matching LIGHTS coordinates.
for lx, ly, lz in LIGHTS:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.06, 0.18), (ly + 0.05, 0.05)], 10, m["trim"])
    b.box((lx, ly - 0.05, lz), (0.08, 0.06, 0.08), m["ceramic"])

b.done(
    "Tolvermill shift cafe: one-storey frame conversion, 7 x 8 m, weathered cream clapboards "
    "and muted green trim, shallow side-facing gable (side eaves 0.21 m), bracketed front metal "
    "canopy (0.88 m), big front windows facing the green, short kitchen vent, rear service door. "
    "Walk-in ground floor: 1.56 x 2.35 m centred entrance, straight unobstructed route to the "
    "service counter, framed kitchen pass and cooking line, two -x booths, three +x front window "
    "stools. Zero on ground at threshold in middle; front to +z. Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 12), ("back", 205, 12)),
)
