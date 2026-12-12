"""An older 1840s Tolvermill timber frame house acquired by Megacorp Properties in 2005
and left vacant for 25 years while land-banked for redevelopment (START_HERE.md, item 3).
Nothing named or lettered.

Run with:  python art/build.py mill_boarded_house
Writes mods/base/models/mill_boarded_house.glb and its record to art/data/.

Reuses the 9 x 8 m one-and-a-half-storey shell, steep side-gable roof (eaves 3.95 m, ridge
6.52 m), west brick chimney, front porch and north-east rear lean-to proportions of
art/mill_frame_house.py. Intentionally closed with zero hidden interior geometry. Exterior
shows 25 years of vacancy held stable by cheap corporate maintenance: weathered clapboards
with damp base staining and mismatched grey fibre-cement/OSB patches, OSB-boarded windows,
galvanised steel security screens bolted over both entrances, a sagging front-west porch
corner shored with concrete blocks and a steel screw-jack prop, a missing west porch
railing, a tar-and-tarp patched roof, sagging/rusted gutters, a pulled utility meter and a
strapped chimney crown.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the porch
and sealed main door) to +z. Zero on the ground at threshold level, in the middle of the
9 x 8 m main shell.

Roles: "boards", "board_line", "stain", "concrete", "osb", "timber", "trim", "roof", "tar",
"tarp", "brick", "glass", "dark", "floor", "footing", "steel", "iron", "rust", "notice".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#bfb8a6",
    "board_line": "#9e9786",
    "stain": "#827e6f",
    "concrete": "#959690",
    "osb": "#be9e66",
    "timber": "#947648",
    "trim": "#48554e",
    "roof": "#434644",
    "tar": "#242628",
    "tarp": "#3c5669",
    "brick": "#78453a",
    "glass": "#232b2f",
    "dark": "#181817",
    "floor": "#6f5941",
    "footing": "#726e64",
    "steel": "#8d9497",
    "iron": "#36393b",
    "rust": "#694636",
    "notice": "#c4622d",
}

oc.reset()
SHINY = ("glass", "roof", "steel", "iron", "tarp")
m = {role: oc.mat(role, c, rough=0.42 if role in SHINY else 0.90) for role, c in COLOURS.items()}
b = Build("mill_boarded_house")

WX, WZ = 9.0, 8.0                   # matches mill_frame_house 9 x 8 m main shell
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
EAVES = 3.95                        # 1.5-storey knee-wall eaves height
RISE = 2.45                         # steep side-gable roof rise (top ridge 6.52 m)
SLOPE = RISE / (WZ / 2)             # 0.6125 m drop per metre of |z|
Y_RIDGE = EAVES + RISE              # 6.40 m underside at ridge

DOOR = (0.0, 1.32, 2.30)            # sealed front entrance at z = +4.00
LEAN_DOOR = (1.55, 1.16, 2.15)      # sealed rear lean-to entrance at z = -5.35

# --- Closed main shell & footing (no interior rooms, stairs or hidden interior faces).
b.box((0.0, -0.60, -0.06), (WX + 0.24, 1.20, WZ + 0.12), m["footing"], solid=True)
b.box((0.0, EAVES / 2, 0.0), (WX, EAVES, WZ), m["boards"], solid=True)
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["boards"], ridge="x", ends=m["boards"], solid=True)

# --- Closed north-east rear lean-to shell (matches mill_frame_house footprint: x +0.20..+3.50).
LX0, LX1 = 0.20, 3.50
LW = LX1 - LX0
LXM = (LX0 + LX1) / 2
LZ = N - 1.35                       # -5.35 m rear lean-to face

b.box((LXM, -0.60, (N + LZ) / 2), (LW + 0.16, 1.20, N - LZ + 0.12), m["footing"], solid=True)
b.slab(
    [(LX0, N), (LX1, N), (LX1, LZ), (LX0, LZ)],
    0.0, 2.94, m["boards"], solid=True,
    bottom_y=[0.0, 0.0, 0.0, 0.0],
    top_y=[2.94, 2.94, 2.40, 2.40],
)
b.slab(
    [(LX0 - 0.10, N), (LX1 + 0.10, N), (LX1 + 0.10, LZ - 0.15), (LX0 - 0.10, LZ - 0.15)],
    2.36, 3.02, m["roof"], solid=True,
    bottom_y=[2.94, 2.94, 2.36, 2.36],
    top_y=[3.02, 3.02, 2.44, 2.44],
)
# Bitumen flashing strip where the lean-to roof meets the rear main wall.
b.box((LXM, 3.04, N - 0.09), (LW + 0.16, 0.12, 0.18), m["tar"])

# --- Damp base splash staining, clapboard shadow lines, corner trim & mismatched repairs.
b.box((0.0, 0.16, S + 0.008), (WX - 0.20, 0.32, 0.016), m["stain"])
b.box((-2.15, 0.16, N - 0.008), (4.50, 0.32, 0.016), m["stain"])
for sx in (-1, 1):
    b.box((sx * (E + 0.008), 0.16, 0.0), (0.016, 0.32, WZ - 0.20), m["stain"])
# Vertical rust & roof-water stain down the front-west corner below the sagging gutter.
b.box((W + 0.26, 1.82, S + 0.009), (0.34, 3.55, 0.016), m["stain"])
b.box((W - 0.009, 1.82, S - 0.24), (0.016, 3.55, 0.30), m["stain"])

FRONT_GAPS = [
    (DOOR[0], DOOR[1] + 0.16, 0.0, DOOR[2] + 0.12),
    (-2.55, 1.66, 0.74, 2.34),
    (2.35, 1.51, 0.79, 2.34),
    (0.0, 3.60, 2.36, 3.08),
]
BACK_GAPS = [
    (-2.35, 1.36, 0.84, 2.28),
    (LXM, LW + 0.24, 0.0, 3.12),
]
WEST_GAPS = [
    (1.55, 1.36, 0.79, 2.30),
    (-2.65, 1.11, 0.89, 2.24),
    (-1.15, 1.28, 0.0, 7.0),
]
EAST_GAPS = [
    (1.10, 1.21, 1.29, 2.53),
    (-2.25, 1.21, 0.99, 2.28),
]
GABLE_WIN = (0.0, 1.10, 4.05, 5.20)


def lines(a0, a1, top_y, gaps, put):
    """Clapboard courses every 0.30 m along exterior walls, broken round casings and patches."""
    for i in range(1, int(top_y / 0.30) + 1):
        y = 0.30 * i
        if y >= top_y - 0.06:
            continue
        cuts = sorted(
            (mid - w / 2 - 0.06, mid + w / 2 + 0.06)
            for mid, w, sill, head in gaps
            if sill - 0.06 < y < head + 0.06
        )
        u = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > u + 0.06:
                put((u + c0) / 2, y, c0 - u)
            u = max(u, c1)


lines(W + 0.16, E - 0.16, EAVES, FRONT_GAPS,
      lambda u, y, n: b.box((u, y, S + 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(W + 0.16, E - 0.16, EAVES, BACK_GAPS,
      lambda u, y, n: b.box((u, y, N - 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(N + 0.16, S - 0.16, EAVES, WEST_GAPS,
      lambda u, y, n: b.box((W - 0.01, y, u), (0.02, 0.02, n), m["board_line"]))
lines(N + 0.16, S - 0.16, EAVES, EAST_GAPS,
      lambda u, y, n: b.box((E + 0.01, y, u), (0.02, 0.02, n), m["board_line"]))

for iy in range(1, int((Y_RIDGE - EAVES) / 0.30) + 1):
    gy = EAVES + 0.30 * iy
    half_span = (Y_RIDGE - gy) / SLOPE - 0.16
    if half_span <= 0.30:
        continue
    for gx, extra in ((W - 0.01, [(-1.15, 1.28, 0.0, 7.0)]), (E + 0.01, [])):
        cuts = sorted(
            (mid - w / 2 - 0.08, mid + w / 2 + 0.08)
            for mid, w, sill, head in [GABLE_WIN] + extra
            if sill - 0.08 < gy < head + 0.08
        )
        u = -half_span
        for c0, c1 in cuts + [(half_span, half_span)]:
            c0_c = min(c0, half_span)
            if c0_c > u + 0.06:
                b.box((gx, gy, (u + c0_c) / 2), (0.02, 0.02, c0_c - u), m["board_line"])
            u = max(u, c1)

# Mismatched corporate stabilization siding patches (grey fibre-cement strips & raw OSB sheets).
for py in (0.46, 0.76):
    b.box((-3.55, py, S + 0.015), (1.36, 0.24, 0.018), m["concrete"]) # front-west rot patch
b.box((3.58, 0.62, S + 0.015), (1.28, 0.56, 0.020), m["osb"])         # front-east OSB sheet patch
b.box((-0.72, 0.85, N - 0.015), (1.22, 0.92, 0.020), m["osb"])        # rear wall OSB patch
for py in (1.35, 1.65):
    b.box((E + 0.015, py, -0.55), (0.018, 0.24, 1.48), m["concrete"]) # east wall cement boards
b.box((LX0 - 0.012, 0.72, -4.68), (0.020, 0.86, 0.96), m["concrete"]) # lean-to west patch

# Main corner trim boards.
for cx in (W + 0.07, E - 0.07):
    for cz in (N + 0.07, S - 0.07):
        b.box((cx, EAVES / 2, cz), (0.18, EAVES, 0.18), m["trim"])


# --- Boarded windows (original casings + dark glass reveal + cut OSB sheets & clamping battens).
def boarded_window_x(z_face, out_dir, mid_x, w, sill, head, top_gap=0.0, battens=2):
    h = head - sill
    ym = (sill + head) / 2
    b.box((mid_x, ym, z_face + out_dir * 0.010), (w, h, 0.020), m["glass"])
    b.box((mid_x, sill - 0.03, z_face + out_dir * 0.04), (w + 0.16, 0.07, 0.10), m["trim"])
    b.box((mid_x, head + 0.04, z_face + out_dir * 0.022), (w + 0.16, 0.08, 0.05), m["trim"])
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 + 0.04), ym, z_face + out_dir * 0.022), (0.08, h, 0.05), m["trim"])
    bh = h - top_gap
    bym = sill + bh / 2
    b.box((mid_x, bym, z_face + out_dir * 0.036), (w + 0.04, bh, 0.024), m["osb"])
    if battens >= 2:
        for frac in (0.24, 0.76):
            by = sill + bh * frac
            b.box((mid_x, by, z_face + out_dir * 0.058), (w + 0.22, 0.09, 0.024), m["timber"])
    elif battens == 1:
        b.box((mid_x, bym, z_face + out_dir * 0.058), (w + 0.20, 0.09, 0.024), m["timber"])


def boarded_window_z(x_face, out_dir, mid_z, w, sill, head, top_gap=0.0, grate=False):
    h = head - sill
    ym = (sill + head) / 2
    b.box((x_face + out_dir * 0.010, ym, mid_z), (0.020, h, w), m["glass"])
    b.box((x_face + out_dir * 0.035, sill - 0.03, mid_z), (0.09, 0.07, w + 0.14), m["trim"])
    b.box((x_face + out_dir * 0.022, head + 0.04, mid_z), (0.05, 0.08, w + 0.14), m["trim"])
    for sz in (-1, 1):
        b.box((x_face + out_dir * 0.022, ym, mid_z + sz * (w / 2 + 0.035)), (0.05, h, 0.07), m["trim"])
    sheet_mat = m["steel"] if grate else m["osb"]
    bh = h - top_gap
    bym = sill + bh / 2
    b.box((x_face + out_dir * 0.036, bym, mid_z), (0.024, bh, w + 0.04), sheet_mat)
    for frac in (0.25, 0.75):
        by = sill + bh * frac
        bar_mat = m["iron"] if grate else m["timber"]
        b.box((x_face + out_dir * 0.056, by, mid_z), (0.022, 0.08, w + 0.20), bar_mat)


boarded_window_x(S, 1, -2.55, 1.50, 0.80, 2.25, top_gap=0.0, battens=2)
boarded_window_x(S, 1, 2.35, 1.35, 0.85, 2.25, top_gap=0.10, battens=2)
boarded_window_x(N, -1, -2.35, 1.20, 0.90, 2.20, top_gap=0.08, battens=2)
boarded_window_z(W, -1, 1.55, 1.20, 0.85, 2.22, top_gap=0.0)
boarded_window_z(W, -1, -2.65, 0.95, 0.95, 2.15, top_gap=0.11)
boarded_window_z(E, 1, 1.10, 1.05, 1.35, 2.45, top_gap=0.09)
boarded_window_z(E, 1, -2.25, 1.05, 1.05, 2.20, top_gap=0.0)
# Loft gable openings fitted with galvanized steel corporate security screens (keeps birds out).
boarded_window_z(W, -1, GABLE_WIN[0], GABLE_WIN[1], GABLE_WIN[2], GABLE_WIN[3], grate=True)
boarded_window_z(E, 1, GABLE_WIN[0], GABLE_WIN[1], GABLE_WIN[2], GABLE_WIN[3], grate=True)
# Lean-to east side window boarded with a single OSB offcut.
boarded_window_z(LX1, 1, -4.68, 0.68, 1.05, 1.95, top_gap=0.0)


# --- Secured entrances: galvanized steel vacant-property security screens & blank warning plate.
def secured_door_x(z_face, out_dir, mid_x, w, h):
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 + 0.05), h / 2, z_face + out_dir * 0.025), (0.10, h, 0.06), m["trim"])
    b.box((mid_x, h + 0.05, z_face + out_dir * 0.025), (w + 0.20, 0.10, 0.06), m["trim"])
    b.box((mid_x, h / 2, z_face + out_dir * 0.012), (w, h, 0.024), m["dark"])
    # Galvanized steel security door panel bolted over the doorway + twin locking channels.
    b.box((mid_x, h / 2, z_face + out_dir * 0.036), (w + 0.06, h - 0.02, 0.026), m["steel"])
    for ry in (0.55, 1.72):
        b.box((mid_x, ry, z_face + out_dir * 0.058), (w + 0.16, 0.08, 0.024), m["iron"])
    # Tamper-shrouded padlock box and unlettered orange/grey corporate property notice plate.
    b.box((mid_x + 0.44, 1.05, z_face + out_dir * 0.062), (0.14, 0.18, 0.04), m["iron"])
    b.box((mid_x, 1.46, z_face + out_dir * 0.054), (0.34, 0.24, 0.012), m["concrete"])
    b.box((mid_x, 1.53, z_face + out_dir * 0.061), (0.30, 0.06, 0.008), m["notice"])


secured_door_x(S, 1, DOOR[0], DOOR[1], DOOR[2])
secured_door_x(LZ, -1, LEAN_DOOR[0], LEAN_DOOR[1], LEAN_DOOR[2])

# Disconnected electric service on east-rear corner: meter pulled, blank steel lock-off plate.
b.box((E + 0.03, 1.52, -3.32), (0.06, 0.36, 0.26), m["steel"])
b.box((E + 0.065, 1.52, -3.32), (0.015, 0.16, 0.16), m["iron"])
b.box((E + 0.022, 2.38, -3.32), (0.035, 1.36, 0.035), m["rust"])

# --- Steep pitched roof (ridge 6.52 m), tar flashing, battened tarp patch & failing gutters.
ROOF_X = WX / 2 + 0.22              # 4.72 m (0.22 m side overhang)
ROOF_Z = WZ / 2 + 0.26              # 4.26 m (0.26 m front/back overhang)
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z   # 3.791 m underside at z = +-4.26
ROOF_THICK = 0.12                   # top ridge at 6.52 m

b.slab(
    [(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_EAVE, Y_EAVE, Y_RIDGE, Y_RIDGE],
    top_y=[Y_EAVE + ROOF_THICK, Y_EAVE + ROOF_THICK, Y_RIDGE + ROOF_THICK, Y_RIDGE + ROOF_THICK],
)
b.slab(
    [(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE, Y_EAVE],
    top_y=[Y_RIDGE + ROOF_THICK, Y_RIDGE + ROOF_THICK, Y_EAVE + ROOF_THICK, Y_EAVE + ROOF_THICK],
)
b.box((0.0, Y_RIDGE + ROOF_THICK + 0.015, 0.0), (2 * ROOF_X + 0.02, 0.05, 0.20), m["roof"])
for sx in (-1, 1):
    rx = sx * (ROOF_X - 0.03)
    b.beam((rx, Y_RIDGE + 0.05, 0.0), (rx, Y_EAVE + 0.05, ROOF_Z), 0.06, 0.10, m["trim"])
    b.beam((rx, Y_RIDGE + 0.05, 0.0), (rx, Y_EAVE + 0.05, -ROOF_Z), 0.06, 0.10, m["trim"])


def roof_y_top(z_val):
    return Y_RIDGE + ROOF_THICK - SLOPE * abs(z_val)


# Corporate leak-stop roof patches:
# 1) Heavy blue-grey weather tarp battened over front-west roof slope (x: -3.40..-0.60, z: +0.85..+3.35).
TZ0, TZ1 = 0.85, 3.35
TY0, TY1 = roof_y_top(TZ0) + 0.015, roof_y_top(TZ1) + 0.015
b.slab(
    [(-3.40, TZ1), (-0.60, TZ1), (-0.60, TZ0), (-3.40, TZ0)],
    TY1, TY0 + 0.02, m["tarp"],
    bottom_y=[TY1, TY1, TY0, TY0],
    top_y=[TY1 + 0.02, TY1 + 0.02, TY0 + 0.02, TY0 + 0.02],
)
for bx in (-3.32, -2.00, -0.68):
    b.beam((bx, TY0 + 0.032, TZ0 + 0.04), (bx, TY1 + 0.032, TZ1 - 0.04), 0.07, 0.03, m["timber"])

# 2) Black bitumen/felt repair patches over the east rear slope and around the west chimney saddle.
BZ0, BZ1 = -1.20, -2.95
BY0, BY1 = roof_y_top(BZ0) + 0.012, roof_y_top(BZ1) + 0.012
b.slab(
    [(0.90, BZ0), (3.10, BZ0), (3.10, BZ1), (0.90, BZ1)],
    BY1, BY0 + 0.018, m["tar"],
    bottom_y=[BY0, BY0, BY1, BY1],
    top_y=[BY0 + 0.018, BY0 + 0.018, BY1 + 0.018, BY1 + 0.018],
)
CZ0, CZ1 = -0.50, -1.80
CY0, CY1 = roof_y_top(CZ0) + 0.014, roof_y_top(CZ1) + 0.014
b.slab(
    [(-4.68, CZ0), (-3.65, CZ0), (-3.65, CZ1), (-4.68, CZ1)],
    CY1, CY0 + 0.02, m["tar"],
    bottom_y=[CY0, CY0, CY1, CY1],
    top_y=[CY0 + 0.02, CY0 + 0.02, CY1 + 0.02, CY1 + 0.02],
)

# Deteriorating gutters & downspouts:
# Front gutter sags 0.15 m toward the west (-x) corner where a hanger rusted through.
b.beam((ROOF_X - 0.04, Y_EAVE + 0.04, ROOF_Z + 0.04),
       (-0.40, Y_EAVE + 0.02, ROOF_Z + 0.04), 0.10, 0.08, m["iron"])
b.beam((-0.40, Y_EAVE + 0.02, ROOF_Z + 0.04),
       (-ROOF_X + 0.06, Y_EAVE - 0.13, ROOF_Z + 0.07), 0.10, 0.08, m["rust"])
# West-front downspout: upper elbow rusted, lower pipe kicked outward at bottom clip.
b.beam((-4.34, Y_EAVE - 0.16, ROOF_Z + 0.04), (-4.34, 2.35, S + 0.06), 0.07, 0.07, m["rust"])
b.beam((-4.34, 2.30, S + 0.06), (-4.42, 0.18, S + 0.15), 0.07, 0.07, m["rust"])
# Rear gutter broken into two rusted runs with a missing gap beside the lean-to.
b.beam((-ROOF_X + 0.05, Y_EAVE + 0.03, -ROOF_Z - 0.04),
       (-0.35, Y_EAVE - 0.03, -ROOF_Z - 0.05), 0.10, 0.08, m["rust"])
b.beam((0.45, Y_EAVE + 0.04, -ROOF_Z - 0.04),
       (ROOF_X - 0.05, Y_EAVE + 0.03, -ROOF_Z - 0.04), 0.10, 0.08, m["iron"])

# --- Neglected west brick chimney (spalled crown, missing flue pot, steel stabilization bands).
CZ_CHIM = -1.15
b.box((-4.27, 3.30, CZ_CHIM), (0.86, 6.60, 1.04), m["brick"], solid=True)
b.box((-4.71, 4.95, CZ_CHIM), (0.02, 2.85, 0.56), m["stain"])            # mortar wash staining
# Eroded uneven brick courses at the neglected crown (y = 6.60 .. 6.79 m; clay pot missing).
b.box((-4.27, 6.66, CZ_CHIM - 0.12), (0.82, 0.12, 0.74), m["brick"])
b.box((-4.24, 6.75, CZ_CHIM + 0.16), (0.54, 0.08, 0.36), m["brick"])
b.box((-4.27, 6.62, CZ_CHIM), (0.36, 0.06, 0.36), m["dark"])             # open choked flue
# Two galvanized steel corporate tension straps bolted round the upper stack to hold loose bricks.
for sy in (5.65, 6.28):
    b.box((-4.27, sy, CZ_CHIM), (0.91, 0.06, 1.09), m["steel"])

# --- Sagging front porch (+z, PW = 3.40 m): west pier settled 0.11 m, shored with blocks & jack.
PW = 3.40
PX_W, PX_E = -PW / 2, PW / 2        # -1.70 .. +1.70
PZ = S + 0.96                       # +4.96 m porch deck edge

# Subsiding brick/footing base under east & centre; concrete cinder-block shoring under west corner.
b.box((0.28, -0.645, (S + PZ) / 2), (PW - 0.56, 1.09, PZ - S - 0.04), m["footing"], solid=True)
b.box((-1.46, -0.34, PZ - 0.22), (0.46, 0.48, 0.40), m["concrete"], solid=True)
b.box((-1.44, -0.09, PZ - 0.22), (0.40, 0.05, 0.34), m["timber"])        # timber shim pack

# Tilted porch deck slab: level at house/east (y = 0.02), sagging to y = -0.09 at front-west corner.
b.slab(
    [(PX_W, PZ), (PX_E, PZ), (PX_E, S), (PX_W, S)],
    -0.21, 0.02, m["floor"], solid=True,
    bottom_y=[-0.21, -0.10, -0.10, -0.13],
    top_y=[-0.09, 0.02, 0.02, -0.01],
)
# One mismatched OSB repair board nailed over a rotted deck plank near the threshold.
b.box((-0.38, 0.022, S + 0.34), (0.94, 0.016, 0.24), m["osb"])

# Porch posts: east post plumb; original west post leaning slightly outward; steel screw-jack prop beside it.
b.box((1.54, 1.28, PZ - 0.10), (0.13, 2.52, 0.13), m["trim"], solid=True)
b.beam((-1.54, -0.08, PZ - 0.08), (-1.59, 2.41, PZ - 0.12), 0.13, 0.13, m["trim"])
# Cheap galvanized steel adjustable jack post installed by corporate maintenance to arrest the sag.
b.box((-1.24, -0.05, PZ - 0.12), (0.16, 0.03, 0.16), m["steel"])
b.beam((-1.24, -0.04, PZ - 0.12), (-1.24, 2.44, PZ - 0.12), 0.075, 0.075, m["steel"])
b.box((-1.24, 1.35, PZ - 0.12), (0.11, 0.16, 0.11), m["iron"])          # screw-jack collar
b.hit((-1.41, 1.20, PZ - 0.11), (0.48, 2.52, 0.18))                      # single post+prop collider

# Tilted front header beam & sagging mono-pitch porch roof (east drip 2.56 m, west drip 2.42 m).
b.beam((-1.64, 2.41, PZ - 0.10), (1.64, 2.54, PZ - 0.10), 0.12, 0.12, m["trim"])
PR_X0, PR_X1 = PX_W - 0.08, PX_E + 0.08
PR_Z0, PR_Z1 = S, S + 0.98
b.slab(
    [(PR_X0, PR_Z1), (PR_X1, PR_Z1), (PR_X1, PR_Z0), (PR_X0, PR_Z0)],
    2.42, 3.06, m["roof"], solid=True,
    bottom_y=[2.42, 2.56, 2.98, 2.92],
    top_y=[2.50, 2.64, 3.06, 3.00],
)


def porch_roof_top(px, pz):
    u = (px - PR_X0) / (PR_X1 - PR_X0)
    v = (pz - PR_Z0) / (PR_Z1 - PR_Z0)
    y_back = 3.00 + u * (3.06 - 3.00)
    y_front = 2.50 + u * (2.64 - 2.50)
    return y_back + v * (y_front - y_back)


# Bitumen patch over the strained west porch roof seam (planar offset 0.008 m above roof top).
PT_OUTLINE = [(-1.74, S + 0.94), (-0.45, S + 0.94), (-0.45, S + 0.05), (-1.74, S + 0.05)]
pt_bot = [porch_roof_top(px, pz) + 0.008 for px, pz in PT_OUTLINE]
pt_top = [y + 0.016 for y in pt_bot]
b.slab(PT_OUTLINE, min(pt_bot), max(pt_top), m["tar"], bottom_y=pt_bot, top_y=pt_top)

# Intact east (+x) porch railing vs MISSING west (-x) railing section (only wall stub & stump left).
b.box((1.54, 0.86, (S + PZ - 0.10) / 2), (0.07, 0.06, PZ - S - 0.16), m["trim"])
b.box((1.54, 0.18, (S + PZ - 0.10) / 2), (0.06, 0.05, PZ - S - 0.16), m["trim"])
for bz in (S + 0.26, S + 0.54):
    b.box((1.54, 0.52, bz), (0.04, 0.64, 0.04), m["trim"])
b.hit((1.54, 0.46, (S + PZ - 0.10) / 2), (0.10, 0.90, PZ - S - 0.16))

# Missing west railing remnants: short broken top-rail stub at house wall & one rotted baluster stump.
b.box((-1.54, 0.82, S + 0.11), (0.07, 0.06, 0.20), m["trim"])
b.box((-1.54, 0.08, S + 0.26), (0.04, 0.20, 0.04), m["stain"])

b.done(
    "Tolvermill vacant boarded frame house: 9 x 8 m 1.5-storey 1840s cottage bought by Megacorp "
    "Properties in 2005 and mothballed for 25 years. Reuses mill_frame_house proportions (ridge "
    "6.52 m, west brick chimney, front porch, rear lean-to) with closed exterior-only geometry: "
    "sagging shored front-west porch with missing railing, OSB-boarded windows, steel-screened "
    "doors, tar-and-tarp patched roof, sagging rusted gutters and strapped chimney. Zero at "
    "floor centre threshold; front to +z. Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)