"""Two modest attached homes from Tolvermill's post-2005 expansion beyond the church,
built as affordable housing for working families commuting to Wendwater (START_HERE.md,
item 2). Nothing named or lettered.

Run with:  python art/build.py mill_glebe_duplex
Writes mods/base/models/mill_glebe_duplex.glb and its record to art/data/.

A 12.4 x 8.4 m two-storey semi-detached duplex under one shared moderate-pitch roof, built
with a modern pressed-brick plinth skirt, precast concrete sill band, smooth fibre-cement
panel siding, white uPVC casement windows and two independent mono-pitch covered front
porches. A full-height solid party wall along x = 0 separates the two households completely,
with a timber privacy screen and twin stoops at the back. Both ground floors (2.60 m
ceiling; upper bedroom storey closed) are walkable and furnished differently: the west home
(slate-blue doors, L-sofa, child's play table, family dining table, twin wheelie bins) and
the east home (terracotta doors, window planters, front sofa and bookcase, commuter desk,
peninsula breakfast bar and utility laundry run).

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the two
porches and main doors) to +z. Zero on the ground at threshold level, in the middle of the
12.4 x 8.4 m shell.

Roles: "siding", "seam", "brick", "concrete", "trim", "upvc", "roof", "glass", "dark",
"floor", "timber", "cabinet", "door_w", "door_e", "plant", "footing", "steel".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#dcd7cb",
    "seam": "#c1bcb0",
    "brick": "#9b5846",
    "concrete": "#b8b2a6",
    "trim": "#3b4347",
    "upvc": "#f1efe9",
    "roof": "#44494c",
    "glass": "#263137",
    "dark": "#1a1918",
    "floor": "#a5845d",
    "timber": "#7a5b3e",
    "cabinet": "#cdd2cf",
    "door_w": "#35546c",
    "door_e": "#8c3f32",
    "plant": "#4d6e46",
    "footing": "#78746a",
    "steel": "#9ba1a4",
}

oc.reset()
SHINY = ("glass", "roof", "steel", "upvc")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_glebe_duplex")

WX, WZ = 12.4, 8.4                  # 12.4 m wide (6.2 m per unit), 8.4 m deep
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20                            # exterior wall thickness
PT = 0.24                           # central fire-rated party wall thickness at x = 0
GF = 2.60                           # walkable ground-floor ceiling height
EAVES = 5.30                        # two-storey wall plate height
RISE = 1.45                         # shared side-gable roof rise (ridge around 6.75 m)

DOOR_W = (-4.35, 1.32, 2.28)        # West unit front entrance at z = +4.20: x, width, head
DOOR_E = (4.35, 1.32, 2.28)         # East unit front entrance at z = +4.20: x, width, head
BACK_DOOR_W = (-4.35, 1.16, 2.24)   # West unit rear garden doorway at z = -4.20
BACK_DOOR_E = (4.35, 1.16, 2.24)    # East unit rear garden doorway at z = -4.20

LIGHTS = (
    (-2.30, 2.38, 2.40),            # West unit front living room
    (-2.40, 2.38, -2.20),           # West unit rear kitchen-diner
    (2.30, 2.38, 2.40),             # East unit front living room
    (2.40, 2.38, -2.20),            # East unit rear kitchen & breakfast bar
)

# --- Foundation footing (flush at y = 0 threshold) and modern oak-laminate ground floors.
b.box((0.0, -0.60, 0.0), (WX + 0.24, 1.20, WZ + 0.24), m["footing"], solid=True)
for sx in (-1, 1):
    ux = sx * (PT / 2 + (WX / 2 - T - PT / 2) / 2)
    uw = WX / 2 - T - PT / 2
    b.box((ux, 0.01, 0.0), (uw, 0.02, WZ - 2 * T), m["floor"])
    for i in range(1, int(uw / 0.45)):
        px = sx * (PT / 2 + 0.45 * i)
        b.box((px, 0.021, 0.0), (0.012, 0.003, WZ - 2 * T), m["seam"])

# --- Exterior walls (physical gaps at all four doors and ground-floor windows) & party wall.
front_gaps = [
    (DOOR_W[0], DOOR_W[1], 0.0, DOOR_W[2]),
    (DOOR_E[0], DOOR_E[1], 0.0, DOOR_E[2]),
    (-1.80, 1.90, 0.96, 2.24),
    (1.80, 1.90, 0.96, 2.24),
]
back_gaps = [
    (BACK_DOOR_W[0], BACK_DOOR_W[1], 0.0, BACK_DOOR_W[2]),
    (BACK_DOOR_E[0], BACK_DOOR_E[1], 0.0, BACK_DOOR_E[2]),
    (-1.95, 1.60, 1.04, 2.18),
    (1.95, 1.60, 1.04, 2.18),
]
side_gaps = [
    (1.85, 0.86, 1.12, 2.18),
    (-1.65, 1.20, 0.98, 2.18),
]

b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=side_gaps, thick=T)

# Full-height solid fire-rated party wall completely separating West and East interiors.
b.box((0.0, EAVES / 2, 0.0), (PT, EAVES, WZ - 2 * T), m["siding"], solid=True)

# Ground-floor ceiling / first-floor deck (solid: upper bedroom storey is closed).
b.box((0.0, GF + 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["siding"], solid=True)

# --- Modern pressed-brick plinth skirt (y = 0..0.90 m) & precast concrete sill band.
for x0, x1 in ((W - 0.02, -5.09), (-3.61, 3.61), (5.09, E + 0.02)):
    b.box(((x0 + x1) / 2, 0.45, S + 0.014), (x1 - x0, 0.90, 0.028), m["brick"])
    b.box(((x0 + x1) / 2, 0.925, S + 0.020), (x1 - x0 + 0.02, 0.05, 0.04), m["concrete"])
for x0, x1 in ((W - 0.02, -5.01), (-3.69, 3.69), (5.01, E + 0.02)):
    b.box(((x0 + x1) / 2, 0.45, N - 0.014), (x1 - x0, 0.90, 0.028), m["brick"])
    b.box(((x0 + x1) / 2, 0.925, N - 0.020), (x1 - x0 + 0.02, 0.05, 0.04), m["concrete"])
for sx in (-1, 1):
    b.box((sx * (E + 0.014), 0.45, 0.0), (0.028, 0.90, WZ + 0.02), m["brick"])
    b.box((sx * (E + 0.020), 0.925, 0.0), (0.04, 0.05, WZ + 0.04), m["concrete"])

# Modern fibre-cement panel joints, storey band, corner trims & central party-wall pilaster.
for sz in (-1, 1):
    b.box((0.0, 2.74, sz * (S + 0.012)), (WX + 0.02, 0.10, 0.024), m["seam"])
    b.box((0.0, EAVES / 2, sz * (S + 0.016)), (0.24, EAVES, 0.032), m["brick"])
    # Shared central rainwater downpipe along the party-wall seam.
    b.box((0.15, EAVES / 2, sz * (S + 0.045)), (0.06, EAVES - 0.08, 0.06), m["trim"])
for sx in (-1, 1):
    b.box((sx * (E + 0.012), 2.74, 0.0), (0.024, 0.10, WZ + 0.02), m["seam"])
    for px in (-3.10, 3.10):
        b.box((px, 4.05, sx * (S + 0.01)), (0.03, 2.45, 0.02), m["seam"])
for cx in (W + 0.05, E - 0.05):
    for cz in (N + 0.05, S - 0.05):
        b.box((cx, (EAVES + 0.95) / 2, cz), (0.14, EAVES - 0.95, 0.14), m["trim"])

# Twin external smart utility meter cabinets & rear balanced-flue boiler vents.
for sx in (-1, 1):
    b.box((sx * 0.42, 1.32, S + 0.04), (0.32, 0.42, 0.08), m["steel"])
    b.box((sx * 0.85, 2.18, N - 0.05), (0.22, 0.22, 0.10), m["steel"])
    b.box((sx * 0.85, 2.18, N - 0.105), (0.12, 0.12, 0.02), m["dark"])


def upvc_window_x(z_face, out_dir, mid_x, w, sill, head, panes=2, surface=False):
    """Modern white uPVC casement window on a front/back wall (glass never solid)."""
    h = head - sill
    ym = (sill + head) / 2
    gz = z_face + out_dir * 0.018 if surface else z_face - out_dir * (T / 2)
    fz = z_face + out_dir * 0.028
    b.box((mid_x, ym, gz), (w, h, 0.03), m["glass"])
    b.box((mid_x, sill - 0.025, fz + out_dir * 0.015), (w + 0.14, 0.05, 0.09), m["concrete"])
    b.box((mid_x, head + 0.03, fz), (w + 0.10, 0.06, 0.05), m["upvc"])
    b.box((mid_x, sill + 0.02, fz), (w + 0.08, 0.04, 0.05), m["upvc"])
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 + 0.03), ym, fz), (0.06, h, 0.05), m["upvc"])
    if panes == 2:
        b.box((mid_x, ym, gz + out_dir * 0.01), (0.045, h, 0.045), m["upvc"])
    elif panes == 3:
        for dx in (-w / 6, w / 6):
            b.box((mid_x + dx, ym, gz + out_dir * 0.01), (0.04, h, 0.045), m["upvc"])


def upvc_window_z(x_face, out_dir, mid_z, w, sill, head, surface=False):
    """Modern white uPVC casement window on a west/east side wall."""
    h = head - sill
    ym = (sill + head) / 2
    gx = x_face + out_dir * 0.018 if surface else x_face - out_dir * (T / 2)
    fx = x_face + out_dir * 0.026
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    b.box((fx + out_dir * 0.012, sill - 0.025, mid_z), (0.08, 0.05, w + 0.12), m["concrete"])
    b.box((fx, head + 0.03, mid_z), (0.05, 0.06, w + 0.10), m["upvc"])
    for sz in (-1, 1):
        b.box((fx, ym, mid_z + sz * (w / 2 + 0.03)), (0.05, h, 0.06), m["upvc"])
    b.box((gx + out_dir * 0.01, ym, mid_z), (0.045, h, 0.04), m["upvc"])


# Ground-floor walk-past windows (real openings) and upper-storey bedroom casements (closed).
for sx in (-1, 1):
    upvc_window_x(S, 1, sx * 1.80, 1.90, 0.96, 2.24, panes=3)
    upvc_window_x(N, -1, sx * 1.95, 1.60, 1.04, 2.18, panes=2)
    upvc_window_z(sx * E, sx, 1.85, 0.86, 1.12, 2.18)
    upvc_window_z(sx * E, sx, -1.65, 1.20, 0.98, 2.18)
    # Upper-storey windows (mirrored per unit, dark glass on closed second floor).
    upvc_window_x(S, 1, sx * 1.80, 1.60, 3.35, 4.55, panes=2, surface=True)
    upvc_window_x(S, 1, sx * 4.35, 1.10, 3.35, 4.55, panes=2, surface=True)
    upvc_window_x(N, -1, sx * 1.95, 1.45, 3.35, 4.55, panes=2, surface=True)
    upvc_window_x(N, -1, sx * 4.35, 1.00, 3.45, 4.55, panes=2, surface=True)
    upvc_window_z(sx * E, sx, 0.0, 1.10, 3.40, 4.55, surface=True)

# --- Four exterior door frames & pinned-open household-coloured door leaves (no glass in gaps).
for door, dmat, sx in ((DOOR_W, m["door_w"], -1), (DOOR_E, m["door_e"], 1)):
    dx, dw, dh = door
    for side in (-1, 1):
        b.box((dx + side * (dw / 2 + 0.045), dh / 2, S + 0.02), (0.09, dh, 0.06), m["upvc"])
    b.box((dx, dh + 0.045, S + 0.02), (dw + 0.18, 0.09, 0.06), m["upvc"])
    # Pinned-open front door swung 90 deg flat against the outboard interior wall (clear of gap).
    b.box((sx * (E - T - 0.035), 1.10, S - T - 0.56), (0.05, 2.18, 0.96), dmat)
    b.box((sx * (E - T - 0.075), 1.02, S - T - 0.94), (0.04, 0.12, 0.04), m["steel"])

for bdoor, dmat, sx in ((BACK_DOOR_W, m["door_w"], -1), (BACK_DOOR_E, m["door_e"], 1)):
    dx, dw, dh = bdoor
    for side in (-1, 1):
        b.box((dx + side * (dw / 2 + 0.045), dh / 2, N - 0.02), (0.09, dh, 0.06), m["upvc"])
    b.box((dx, dh + 0.045, N - 0.02), (dw + 0.18, 0.09, 0.06), m["upvc"])
    # Pinned-open rear door swung 90 deg inwards flat against the blank rear-corner wall.
    b.box((sx * (E - T - 0.035), 1.08, N + T + 0.50), (0.05, 2.14, 0.90), dmat)
    b.box((sx * (E - T - 0.075), 1.00, N + T + 0.86), (0.04, 0.12, 0.04), m["steel"])

# --- Shared side-gable roof (side eaves 0.22 m <= 0.25 m) & twin modern plumbing vent stacks.
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=True)
for sx in (-1, 1):
    b.box((sx * (E + 0.015), EAVES + 0.62, 0.0), (0.03, 0.42, 0.34), m["upvc"])
    b.box((sx * (E + 0.028), EAVES + 0.62, 0.0), (0.02, 0.32, 0.24), m["dark"])

ROOF_X = WX / 2 + 0.22              # 6.42 m (0.22 m side overhang)
ROOF_Z = WZ / 2 + 0.25              # 4.45 m (0.25 m front/rear overhang)
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE              # 6.75 m underside at ridge
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z   # 5.214 m underside at z = +-4.45
ROOF_THICK = 0.08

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
b.box((0.0, Y_RIDGE + ROOF_THICK + 0.015, 0.0), (2 * ROOF_X + 0.02, 0.05, 0.18), m["roof"])
for sz in (-1, 1):
    b.box((0.0, Y_EAVE + 0.04, sz * (ROOF_Z - 0.02)), (2 * ROOF_X, 0.10, 0.04), m["trim"])
for sx in (-1, 1):
    rx = sx * (ROOF_X - 0.03)
    b.beam((rx, Y_RIDGE + 0.04, 0.0), (rx, Y_EAVE + 0.04, ROOF_Z), 0.06, 0.09, m["trim"])
    b.beam((rx, Y_RIDGE + 0.04, 0.0), (rx, Y_EAVE + 0.04, -ROOF_Z), 0.06, 0.09, m["trim"])
    # Modern cylindrical roof soil/HRV vent flue per unit near the central wet wall.
    b.seen.lathe((sx * 0.65, 1.55), [(6.10, 0.09), (6.72, 0.09), (6.76, 0.13), (6.80, 0.06)], 8, m["dark"])

# --- Two independent covered front porches (+z, projection 0.96 m <= 1.00 m) & rear stoops.
PW = 2.40
PZ = S + 0.94                       # concrete porch deck reaches z = +5.14, roof drip +5.16
for px, dmat in ((DOOR_W[0], m["door_w"]), (DOOR_E[0], m["door_e"])):
    b.box((px, -0.60, (S + PZ) / 2), (PW, 1.20, PZ - S), m["footing"], solid=True)
    b.box((px, 0.01, (S + PZ) / 2), (PW - 0.04, 0.02, PZ - S - 0.02), m["concrete"])
    b.box((px, 0.023, S + 0.36), (0.86, 0.008, 0.50), dmat)          # household welcome mat
    for side in (-1, 1):
        post_x = px + side * 1.08   # 2.05 m clear width between porch posts
        b.box((post_x, 1.25, PZ - 0.08), (0.11, 2.50, 0.11), m["trim"], solid=True)
    b.box((px, 2.52, PZ - 0.08), (PW - 0.06, 0.10, 0.11), m["trim"])
    b.slab(
        [(px - PW / 2 - 0.05, S + 0.96), (px + PW / 2 + 0.05, S + 0.96),
         (px + PW / 2 + 0.05, S), (px - PW / 2 - 0.05, S)],
        2.54, 2.94, m["roof"], solid=True,
        bottom_y=[2.54, 2.54, 2.87, 2.87],
        top_y=[2.61, 2.61, 2.94, 2.94],
    )
    b.box((px, 2.58, S + 0.97), (PW + 0.12, 0.07, 0.02), m["trim"])

# Separate rear garden concrete stoops, bracketed rain hoods & central timber privacy screen.
BZ = N - 0.85                       # rear stoops reach z = -5.05, hoods z = -4.68
for bx in (BACK_DOOR_W[0], BACK_DOOR_E[0]):
    b.box((bx, -0.60, (N + BZ) / 2), (2.10, 1.20, N - BZ), m["footing"], solid=True)
    b.box((bx, 0.01, (N + BZ) / 2), (2.06, 0.02, N - BZ - 0.02), m["concrete"])
    b.slab(
        [(bx - 0.78, N - 0.48), (bx + 0.78, N - 0.48),
         (bx + 0.78, N), (bx - 0.78, N)],
        2.36, 2.58, m["roof"], solid=True,
        bottom_y=[2.36, 2.36, 2.52, 2.52],
        top_y=[2.42, 2.42, 2.58, 2.58],
    )
    for side in (-1, 1):
        b.beam((bx + side * 0.68, 2.08, N - 0.02), (bx + side * 0.68, 2.37, N - 0.42),
               0.05, 0.05, m["trim"])

# Treated-timber rear patio privacy divider screen on the x = 0 party line.
b.box((0.0, 0.82, (N + BZ) / 2), (0.08, 1.64, N - BZ - 0.06), m["timber"], solid=True)
b.box((0.0, 0.85, BZ + 0.05), (0.11, 1.70, 0.11), m["trim"])

# Exterior household differences (kept completely clear of all four porch/door approaches):
# West #1: slatted commuter boot bench beside porch + twin wheeled refuse/recycling bins out back.
b.box((-2.48, 0.23, S + 0.26), (0.92, 0.46, 0.36), m["timber"], solid=True)
b.box((-2.48, 0.13, S + 0.26), (0.42, 0.22, 0.28), m["door_w"])
for bx, cap_mat in ((-5.76, m["trim"]), (-5.26, m["plant"])):
    b.box((bx, 0.46, N - 0.38), (0.42, 0.92, 0.48), m["trim"])
    b.box((bx, 0.94, N - 0.38), (0.45, 0.05, 0.51), cap_mat)
b.hit((-5.51, 0.48, N - 0.38), (0.96, 0.96, 0.52))

# East #2: two planted herb/shrub window boxes out front + slatted garden storage chest out back.
for px in (1.22, 2.38):
    b.box((px, 0.18, S + 0.25), (0.88, 0.36, 0.34), m["timber"])
    b.box((px, 0.44, S + 0.25), (0.76, 0.22, 0.24), m["plant"])
b.hit((1.80, 0.26, S + 0.25), (2.06, 0.52, 0.36))
b.box((5.54, 0.34, N - 0.38), (0.86, 0.68, 0.48), m["timber"], solid=True)
b.box((5.54, 0.70, N - 0.38), (0.90, 0.05, 0.52), m["trim"])

# --- Interior ground-floor architecture & furnishings (IW=-6.00..PW=-0.12 | PE=+0.12..IE=+6.00).
IW, PW, PE, IE = W + T, -PT / 2, PT / 2, E - T
IN, IS = N + T, S - T

# Mirrored enclosed stair & ground-floor WC core against the party wall (1 solid box per unit).
for sx in (-1, 1):
    cx = sx * (PT / 2 + 0.50)       # spans x: [-1.12, -0.12] and [+0.12, +1.12], z: [-0.35, +1.65]
    b.box((cx, GF / 2, 0.65), (1.00, GF, 2.00), m["siding"], solid=True)
    face_x = sx * 1.13
    for dz in (0.14, 1.14):         # closed WC door & enclosed upstairs fire door
        b.box((face_x, 1.02, dz), (0.03, 2.04, 0.76), m["upvc"])
        b.box((face_x + sx * 0.02, 0.98, dz + 0.28), (0.04, 0.04, 0.10), m["steel"])

# ==============================================================================
# UNIT 1 (WEST, x < 0): Young Wendwater shift-working family with a child
# ==============================================================================
# Entry hall coat rack & boot shelf on -x wall (shallow 0.26 m, leaves > 2.2 m clear hall).
b.box((IW + 0.13, 0.22, 2.62), (0.26, 0.44, 0.72), m["timber"], solid=True)
b.box((IW + 0.02, 1.66, 2.62), (0.04, 0.10, 0.72), m["upvc"])

# Living room: slate-blue L-shaped family corner sofa in front-party corner (2 clean hit boxes).
b.box((-1.30, 0.21, 3.54), (2.16, 0.38, 0.74), m["door_w"])
b.box((-1.30, 0.58, 3.84), (2.16, 0.38, 0.14), m["door_w"])          # back height 0.77 m < 0.96 m sill
b.box((-0.56, 0.21, 2.62), (0.72, 0.38, 1.10), m["door_w"])
b.box((-0.27, 0.58, 2.62), (0.14, 0.38, 1.10), m["door_w"])
b.hit((-1.30, 0.39, 3.54), (2.16, 0.78, 0.74))
b.hit((-0.56, 0.39, 2.62), (0.72, 0.78, 1.10))

# Coffee table, TV media unit against core +z wall, and child's low play table & toy tub.
b.box((-1.72, 0.41, 2.48), (0.92, 0.05, 0.48), m["timber"])
b.box((-1.72, 0.20, 2.48), (0.80, 0.38, 0.38), m["trim"])
b.hit((-1.72, 0.22, 2.48), (0.92, 0.44, 0.48))

b.box((-0.62, 0.26, 1.84), (0.88, 0.52, 0.36), m["timber"], solid=True)
b.box((-0.62, 0.82, 1.72), (0.92, 0.54, 0.05), m["dark"])            # wall-mounted flatscreen

b.box((-3.16, 0.44, 3.58), (0.62, 0.04, 0.62), m["upvc"])            # child's activity table
b.box((-3.16, 0.20, 3.58), (0.44, 0.40, 0.44), m["plant"])           # green toy storage tub
b.hit((-3.16, 0.23, 3.58), (0.62, 0.46, 0.62))

# Kitchen-diner: modern pale-sage fitted run along party wall + tall fridge + 4-seat family table.
b.box((-0.43, 0.45, -1.82), (0.62, 0.90, 2.74), m["cabinet"])
b.box((-0.45, 0.92, -1.82), (0.66, 0.04, 2.78), m["timber"])
b.box((-0.44, 0.945, -2.50), (0.46, 0.02, 0.58), m["steel"])         # stainless sink
b.box((-0.44, 0.945, -1.25), (0.48, 0.02, 0.58), m["dark"])          # induction hob
b.box((-0.44, 1.72, -1.25), (0.48, 0.14, 0.62), m["steel"])          # extractor hood
b.box((-0.30, 1.88, -2.50), (0.36, 0.64, 1.36), m["cabinet"])        # upper wall cupboards
b.box((-0.46, 0.92, -3.58), (0.66, 1.84, 0.68), m["steel"])           # tall fridge-freezer
b.hit((-0.45, 0.92, -2.18), (0.66, 1.84, 3.48))

# 4-seat family dining table & two tucked benches (1 grouped collision box; 2.86 m west aisle).
b.box((-2.48, 0.74, -2.55), (1.32, 0.05, 0.84), m["timber"])
for sx in (-0.56, 0.56):
    for sz in (-0.34, 0.34):
        b.box((-2.48 + sx, 0.36, -2.55 + sz), (0.06, 0.72, 0.06), m["trim"])
for sz in (-0.54, 0.54):
    b.box((-2.48, 0.44, -2.55 + sz), (1.16, 0.04, 0.30), m["door_w"])
    b.box((-2.48, 0.22, -2.55 + sz), (1.08, 0.40, 0.24), m["timber"])
b.hit((-2.48, 0.38, -2.55), (1.32, 0.76, 1.38))

# ==============================================================================
# UNIT 2 (EAST, x > 0): Two adult commuters (different layout, breakfast bar, desk)
# ==============================================================================
# Commuter home-office desk, monitor & tucked chair against +x outer wall.
b.box((IE - 0.30, 0.73, 0.35), (0.58, 0.05, 1.28), m["timber"])
for sz in (-0.56, 0.56):
    b.box((IE - 0.30, 0.36, 0.35 + sz), (0.52, 0.72, 0.05), m["trim"])
b.box((IE - 0.18, 0.98, 0.35), (0.05, 0.34, 0.54), m["dark"])        # desktop monitor
b.box((IE - 0.56, 0.45, 0.35), (0.38, 0.05, 0.42), m["door_e"])      # tucked desk chair
b.box((IE - 0.72, 0.66, 0.35), (0.05, 0.42, 0.40), m["trim"])
b.hit((IE - 0.38, 0.44, 0.35), (0.74, 0.88, 1.28))

# Living room: warm terracotta front sofa, party-wall bookcase, coffee table & TV console.
b.box((1.92, 0.21, 3.54), (1.84, 0.38, 0.74), m["door_e"])
b.box((1.92, 0.60, 3.84), (1.84, 0.40, 0.14), m["door_e"])           # back height 0.80 m < 0.96 m sill
for sx in (-0.85, 0.85):
    b.box((1.92 + sx, 0.46, 3.54), (0.14, 0.26, 0.74), m["door_e"])
b.hit((1.92, 0.40, 3.54), (1.84, 0.80, 0.74))

b.box((0.32, 0.92, 2.70), (0.36, 1.84, 1.12), m["timber"], solid=True)   # tall bookcase
for ry in (0.48, 0.94, 1.40):
    b.box((0.34, ry, 2.70), (0.32, 0.03, 1.04), m["upvc"])

b.box((1.92, 0.41, 2.48), (0.88, 0.05, 0.46), m["timber"])
b.box((1.92, 0.20, 2.48), (0.76, 0.38, 0.36), m["trim"])
b.hit((1.92, 0.22, 2.48), (0.88, 0.44, 0.46))

b.box((0.62, 0.26, 1.84), (0.88, 0.52, 0.36), m["timber"], solid=True)
b.box((0.62, 0.78, 1.82), (0.82, 0.48, 0.05), m["dark"])

# Kitchen & laundry: mirrored party-wall wet run + rear laundry counter + peninsula breakfast bar.
b.box((0.43, 0.45, -1.90), (0.62, 0.90, 2.86), m["cabinet"], solid=True)
b.box((0.45, 0.92, -1.90), (0.66, 0.04, 2.90), m["timber"])
b.box((0.44, 0.945, -2.55), (0.46, 0.02, 0.58), m["steel"])          # sink
b.box((0.44, 0.945, -1.65), (0.48, 0.02, 0.58), m["dark"])           # hob
b.box((0.44, 1.72, -1.65), (0.48, 0.14, 0.62), m["steel"])           # extractor hood
b.box((0.30, 1.88, -2.55), (0.36, 0.64, 1.32), m["cabinet"])

# Rear L-return laundry counter under window (front-loader washer detail) + tall fridge.
b.box((1.66, 0.45, -3.68), (1.84, 0.90, 0.62), m["cabinet"])
b.box((1.66, 0.92, -3.66), (1.88, 0.04, 0.66), m["timber"])
b.box((2.10, 0.45, -3.36), (0.58, 0.82, 0.03), m["upvc"])            # washing machine front
b.box((2.10, 0.46, -3.34), (0.32, 0.32, 0.03), m["trim"])
b.box((2.10, 0.46, -3.325), (0.24, 0.24, 0.02), m["glass"])
b.box((2.94, 0.92, -3.64), (0.66, 1.84, 0.68), m["steel"])
b.hit((2.01, 0.92, -3.66), (2.54, 1.84, 0.68))

# Peninsula breakfast bar (z = -1.25) with two tucked stools (1 grouped collision box).
b.box((1.50, 0.45, -1.22), (1.52, 0.90, 0.54), m["cabinet"])
b.box((1.50, 0.92, -1.28), (1.58, 0.05, 0.68), m["timber"])
for sx in (1.14, 1.86):
    b.seen.lathe((sx, 1.70), [(0.0, 0.14), (0.03, 0.14), (0.04, 0.035),
                              (0.60, 0.035), (0.61, 0.16), (0.66, 0.16)], 8, m["trim"])
b.hit((1.50, 0.47, -1.42), (1.58, 0.94, 0.94))

# --- Modern flush ceiling drum lamps matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.seen.lathe((lx, -lz), [(ly, 0.20), (GF, 0.22)], 10, m["upvc"])

b.done(
    "Tolvermill post-2005 Glebe duplex: 12.4 x 8.4 m two-storey attached commuter homes under "
    "a shared side-gable roof (ridge 6.83 m), pressed-brick plinth skirt, smooth fibre-cement "
    "siding, uPVC casements, two independent covered front porches and rear stoops. Solid x = 0 "
    "party wall separating two walkable, distinctly furnished ground floors (west family layout "
    "vs east commuter/breakfast-bar layout; upper storey closed). Zero at floor centre threshold; "
    "front to +z. Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 13), ("back", 205, 13)),
)