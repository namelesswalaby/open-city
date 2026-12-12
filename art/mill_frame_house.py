"""An 1840s one-and-a-half-storey timber frame home on Tolvermill's Green, maintained and
repaired by a Wendwater shift worker (START_HERE.md, item 1). Nothing named or lettered.

Run with:  python art/build.py mill_frame_house
Writes mods/base/models/mill_frame_house.glb and its record to art/data/.

A 9 x 8 m main timber shell of weathered grey-buff clapboards with fresher replacement pine
board patches, muted sage-slate trim, a steep side-facing pitched roof (eaves at 3.95 m,
ridge at 6.52 m), a brick masonry chimney on the west gable wall, a small covered front
porch with repaired right-hand timber post and deck boards, and a small walkable rear
lean-to mudroom off the kitchen. Inside, a walkable ground floor (2.58 m ceiling) with a
centred front entrance, west living room and brick hearth, north-east kitchen, and a
straight east-side staircase rising to a hollow, full-headroom loft under the pitched roof.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the porch
and main door) to +z. Zero on the ground at threshold level, in the middle of the 9 x 8 m
main shell.

Roles: "boards", "board_line", "patch", "trim", "roof", "brick", "glass", "dark", "floor",
"timber", "counter", "cloth", "footing", "iron", "ceramic".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#d2c8b2",
    "board_line": "#b3a890",
    "patch": "#e3cba0",
    "trim": "#53675c",
    "roof": "#494d4a",
    "brick": "#8c4a3c",
    "glass": "#283237",
    "dark": "#1b1a18",
    "floor": "#846444",
    "timber": "#6a4e33",
    "counter": "#5c7063",
    "cloth": "#6e463b",
    "footing": "#787368",
    "iron": "#373a3c",
    "ceramic": "#e9e3d6",
}

oc.reset()
SHINY = ("glass", "roof", "iron", "ceramic")
m = {role: oc.mat(role, c, rough=0.40 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_frame_house")

WX, WZ = 9.0, 8.0                   # 9 m wide along x, 8 m deep along z
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20                            # exterior wall thickness
GF_CEIL = 2.58                      # ground-floor ceiling height
LOFT_Y = 2.72                       # loft walking floor height (0.14 m floor deck)
EAVES = 3.95                        # 1.5-storey knee-wall eaves height (1.23 m loft knee wall)
RISE = 2.45                         # steep roof rise (underside ridge 6.40 m, top ridge 6.52 m)

DOOR = (0.0, 1.32, 2.30)            # front door at z = +4.00: x, clear width, clear head
KITCHEN_DOOR = (1.55, 1.24, 2.25)   # doorway from kitchen into rear lean-to at z = -4.00
LEAN_DOOR = (1.55, 1.16, 2.15)      # exterior back doorway out of rear lean-to at z = -5.35

LIGHTS = (
    (-2.10, 2.38, 0.80),            # living room
    (1.30, 2.38, -1.80),            # kitchen
    (0.00, 5.40, 0.00),             # upstairs loft
)

# --- Main shell footing (flush at y = 0 threshold) and ground-floor planked deck.
b.box((0.0, -0.60, 0.0), (WX + 0.24, 1.20, WZ + 0.24), m["footing"], solid=True)
b.box((0.0, 0.01, 0.0), (WX - 2 * T, 0.02, WZ - 2 * T), m["floor"])
for i in range(1, int((WX - 2 * T) / 0.32)):
    b.box((W + T + 0.32 * i, 0.021, 0.0), (0.014, 0.004, WZ - 2 * T), m["dark"])

# --- Exterior walls of the 9 x 8 m shell up to EAVES (3.95 m) with real openings.
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-2.55, 1.50, 0.80, 2.25),
    (2.35, 1.35, 0.85, 2.25),
]
back_gaps = [
    (KITCHEN_DOOR[0], KITCHEN_DOOR[1], 0.0, KITCHEN_DOOR[2]),
    (-2.35, 1.20, 0.90, 2.20),
]
west_gaps = [
    (1.55, 1.20, 0.85, 2.22),
    (-2.65, 0.95, 0.95, 2.15),
]
east_gaps = [
    (1.10, 1.05, 1.35, 2.45),       # stair daylight window
    (-2.25, 1.05, 1.05, 2.20),      # east kitchen/landing window
]

b.wall("x", S - T / 2, W, E, EAVES, m["boards"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["boards"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["boards"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["boards"], gaps=east_gaps, thick=T)

# --- Hollow gable-end walls (W and E above y = EAVES) with walkable hollow loft & gable windows.
GABLE_WIN = (0.0, 1.10, 4.05, 5.20) # mid_z, width, sill, head
SLOPE = RISE / (WZ / 2)             # 0.6125 m drop per metre of |z|
Y_RIDGE = EAVES + RISE              # 6.40 m roof underside at z = 0


def y_roof_under(z_abs):
    return Y_RIDGE - SLOPE * abs(z_abs)


for x0, x1 in ((W, W + T), (E - T, E)):
    gw_half = GABLE_WIN[1] / 2
    y_gw = y_roof_under(gw_half)
    # South gable wing (z: +gw_half .. +S)
    b.slab(
        [(x0, S), (x1, S), (x1, gw_half), (x0, gw_half)],
        EAVES, y_gw, m["boards"], solid=True,
        bottom_y=[EAVES, EAVES, EAVES, EAVES],
        top_y=[EAVES + 0.02, EAVES + 0.02, y_gw, y_gw],
    )
    # North gable wing (z: -S .. -gw_half)
    b.slab(
        [(x0, -gw_half), (x1, -gw_half), (x1, N), (x0, N)],
        EAVES, y_gw, m["boards"], solid=True,
        bottom_y=[EAVES, EAVES, EAVES, EAVES],
        top_y=[y_gw, y_gw, EAVES + 0.02, EAVES + 0.02],
    )
    # Sill block below the loft gable window
    b.box(((x0 + x1) / 2, (EAVES + GABLE_WIN[2]) / 2, 0.0),
          (T, GABLE_WIN[2] - EAVES, GABLE_WIN[1]), m["boards"], solid=True)
    # Peak header above the loft gable window (two symmetric halves meeting at Y_RIDGE)
    b.slab(
        [(x0, gw_half), (x1, gw_half), (x1, 0.0), (x0, 0.0)],
        GABLE_WIN[3], Y_RIDGE, m["boards"], solid=True,
        bottom_y=[GABLE_WIN[3]] * 4,
        top_y=[y_gw, y_gw, Y_RIDGE, Y_RIDGE],
    )
    b.slab(
        [(x0, 0.0), (x1, 0.0), (x1, -gw_half), (x0, -gw_half)],
        GABLE_WIN[3], Y_RIDGE, m["boards"], solid=True,
        bottom_y=[GABLE_WIN[3]] * 4,
        top_y=[Y_RIDGE, Y_RIDGE, y_gw, y_gw],
    )


def lines(a0, a1, top_y, gaps, put):
    """Clapboard shadow lines every 0.25 m from a0 to a1, broken round openings and roofs."""
    for i in range(1, int(top_y / 0.25) + 1):
        y = 0.25 * i
        if y >= top_y - 0.05:
            continue
        cuts = sorted(
            (mid - w / 2 - 0.09, mid + w / 2 + 0.09)
            for mid, w, sill, head in gaps
            if sill - 0.09 < y < head + 0.09
        )
        u = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > u + 0.05:
                put((u + c0) / 2, y, c0 - u)
            u = max(u, c1)


PORCH_ROOF_BAND = [(0.0, 3.56, 2.48, 3.06)]
LEAN_ROOF_BAND = [(1.85, 3.46, 0.0, 3.05)]
CHIMNEY_BAND = [(-1.15, 1.28, 0.0, 7.0)]

lines(W + 0.16, E - 0.16, EAVES, front_gaps + PORCH_ROOF_BAND,
      lambda u, y, n: b.box((u, y, S + 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(W + 0.16, E - 0.16, EAVES, back_gaps + LEAN_ROOF_BAND,
      lambda u, y, n: b.box((u, y, N - 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(N + 0.16, S - 0.16, EAVES, west_gaps + CHIMNEY_BAND,
      lambda u, y, n: b.box((W - 0.01, y, u), (0.02, 0.02, n), m["board_line"]))
lines(N + 0.16, S - 0.16, EAVES, east_gaps,
      lambda u, y, n: b.box((E + 0.01, y, u), (0.02, 0.02, n), m["board_line"]))

# Gable-triangle clapboard lines on W and E ends, broken round chimney and loft windows.
for iy in range(1, int((Y_RIDGE - EAVES) / 0.25) + 1):
    gy = EAVES + 0.25 * iy
    half_span = (Y_RIDGE - gy) / SLOPE - 0.16
    if half_span <= 0.30:
        continue
    for gx, extra in ((W - 0.01, CHIMNEY_BAND), (E + 0.01, [])):
        cuts = sorted(
            (mid - w / 2 - 0.09, mid + w / 2 + 0.09)
            for mid, w, sill, head in [GABLE_WIN] + extra
            if sill - 0.09 < gy < head + 0.09
        )
        u = -half_span
        for c0, c1 in cuts + [(half_span, half_span)]:
            c0_clamped = min(c0, half_span)
            if c0_clamped > u + 0.06:
                b.box((gx, gy, (u + c0_clamped) / 2), (0.02, 0.02, c0_clamped - u), m["board_line"])
            u = max(u, c1)

# Patched clapboards: fresher replacement pine courses fitted by the shift worker.
for py in (0.38, 0.63, 0.88):
    b.box((3.55, py, S + 0.014), (1.42, 0.22, 0.016), m["patch"])    # front-east splash repair
for py in (1.13, 1.38):
    b.box((W - 0.014, py, 0.10), (0.016, 0.22, 1.35), m["patch"])    # west wall beside chimney
for py in (0.38, 0.63, 0.88):
    b.box((-0.65, py, N - 0.014), (1.30, 0.22, 0.016), m["patch"])   # rear wall beside lean-to
for py in (2.63, 2.88):
    b.box((E + 0.014, py, -0.55), (0.016, 0.22, 1.45), m["patch"])   # east upper wall patch

# Corner trim boards on the main 9 x 8 m shell.
for cx in (W + 0.07, E - 0.07):
    for cz in (N + 0.07, S - 0.07):
        b.box((cx, EAVES / 2, cz), (0.18, EAVES, 0.18), m["trim"])


def frame_window_x(z_face, out_dir, mid_x, w, sill, head):
    """Glass pane (seen only) and exterior sage-slate casing + sash bars on front/back wall."""
    h = head - sill
    ym = (sill + head) / 2
    b.box((mid_x, ym, z_face - out_dir * (T / 2)), (w, h, 0.04), m["glass"])
    b.box((mid_x, sill - 0.03, z_face + out_dir * 0.04), (w + 0.16, 0.07, 0.12), m["trim"])
    b.box((mid_x, head + 0.04, z_face + out_dir * 0.02), (w + 0.16, 0.09, 0.06), m["trim"])
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 + 0.04), ym, z_face + out_dir * 0.02), (0.08, h, 0.05), m["trim"])
    b.box((mid_x, ym, z_face - out_dir * (T / 2)), (w, 0.04, 0.06), m["trim"])
    b.box((mid_x, ym, z_face - out_dir * (T / 2)), (0.04, h, 0.06), m["trim"])


def frame_window_z(x_face, out_dir, mid_z, w, sill, head):
    """Glass pane (seen only) and exterior casing + sash bars on west/east wall."""
    h = head - sill
    ym = (sill + head) / 2
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.04, h, w), m["glass"])
    b.box((x_face + out_dir * 0.035, sill - 0.03, mid_z), (0.10, 0.07, w + 0.14), m["trim"])
    b.box((x_face + out_dir * 0.02, head + 0.04, mid_z), (0.05, 0.09, w + 0.14), m["trim"])
    for sz in (-1, 1):
        b.box((x_face + out_dir * 0.02, ym, mid_z + sz * (w / 2 + 0.035)), (0.05, h, 0.07), m["trim"])
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.06, 0.04, w), m["trim"])
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.06, h, 0.04), m["trim"])


# Main windows and loft gable windows.
frame_window_x(S, 1, -2.55, 1.50, 0.80, 2.25)
frame_window_x(S, 1, 2.35, 1.35, 0.85, 2.25)
frame_window_x(N, -1, -2.35, 1.20, 0.90, 2.20)
frame_window_z(W, -1, 1.55, 1.20, 0.85, 2.22)
frame_window_z(W, -1, -2.65, 0.95, 0.95, 2.15)
frame_window_z(E, 1, 1.10, 1.05, 1.35, 2.45)
frame_window_z(E, 1, -2.25, 1.05, 1.05, 2.20)
frame_window_z(W, -1, GABLE_WIN[0], GABLE_WIN[1], GABLE_WIN[2], GABLE_WIN[3])
frame_window_z(E, 1, GABLE_WIN[0], GABLE_WIN[1], GABLE_WIN[2], GABLE_WIN[3])

# Front entrance casing (clear 1.32 x 2.30 m opening, unglazed) + open interior door leaf.
for sx in (-1, 1):
    b.box((DOOR[0] + sx * (DOOR[1] / 2 + 0.05), DOOR[2] / 2, S + 0.02), (0.10, DOOR[2], 0.06), m["trim"])
b.box((DOOR[0], DOOR[2] + 0.05, S + 0.02), (DOOR[1] + 0.20, 0.10, 0.06), m["trim"])
# Pinned-open front door leaf swung flat against the interior front pier (x in [-1.74, -0.74]).
b.box((-1.24, 1.12, S - T - 0.04), (1.00, 2.22, 0.05), m["timber"])
b.box((-1.64, 1.02, S - T - 0.08), (0.04, 0.14, 0.04), m["iron"])

# --- Steep pitched roof slabs (hollow underside, side eaves 0.22 m, top ridge at 6.52 m).
ROOF_X = WX / 2 + 0.22              # 4.72 m (0.22 m side overhang)
ROOF_Z = WZ / 2 + 0.26              # 4.26 m (0.26 m front/back eave overhang)
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z   # 3.791 m underside at z = +-4.26
ROOF_THICK = 0.12                   # top ridge at 6.40 + 0.12 = 6.52 m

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
# Ridge cap (top at y = 6.56 m), eave fascias and gable rake trim (within x = +-4.73 m).
b.box((0.0, Y_RIDGE + ROOF_THICK + 0.015, 0.0), (2 * ROOF_X + 0.02, 0.05, 0.20), m["roof"])
for sz in (-1, 1):
    b.box((0.0, Y_EAVE + 0.05, sz * (ROOF_Z - 0.02)), (2 * ROOF_X, 0.10, 0.04), m["trim"])
for sx in (-1, 1):
    rx = sx * (ROOF_X - 0.03)
    b.beam((rx, Y_RIDGE + 0.05, 0.0), (rx, Y_EAVE + 0.05, ROOF_Z), 0.06, 0.10, m["trim"])
    b.beam((rx, Y_RIDGE + 0.05, 0.0), (rx, Y_EAVE + 0.05, -ROOF_Z), 0.06, 0.10, m["trim"])

# --- Brick masonry chimney on the west (-x) wall (z = -1.15), rising through loft and roof.
CZ_CHIM = -1.15
b.box((-4.22, 1.40, CZ_CHIM), (0.96, 2.80, 1.16), m["brick"], solid=True)      # ground-floor breast
b.box((-3.52, 0.03, CZ_CHIM), (0.48, 0.06, 1.36), m["brick"])                  # brick hearth apron
b.box((-3.78, 0.56, CZ_CHIM), (0.20, 0.96, 0.78), m["dark"])                   # firebox recess
b.box((-3.70, 1.16, CZ_CHIM), (0.28, 0.10, 1.24), m["timber"])                 # timber mantel shelf
# Cast-iron woodstove set on the hearth apron with flue into chimney breast.
b.box((-3.56, 0.34, CZ_CHIM), (0.44, 0.56, 0.52), m["iron"], solid=True)
b.box((-3.68, 0.86, CZ_CHIM), (0.14, 0.50, 0.14), m["iron"])
# Upper chimney stack tapering through the loft and above the roof slope (cap at y = 6.92 m).
b.box((-4.27, 4.84, CZ_CHIM), (0.80, 4.08, 0.92), m["brick"], solid=True)
b.box((-4.27, 6.84, CZ_CHIM), (0.88, 0.16, 1.02), m["brick"])
b.box((-4.27, 6.99, CZ_CHIM), (0.30, 0.16, 0.30), m["dark"])

# --- Small covered front porch (+z, projection 0.98 m; repaired post, rail and deck planks).
PW = 3.40
PZ = S + 0.96                       # porch deck front at z = 4.96, roof drip at z = 5.00
b.box((0.0, -0.60, (S + PZ) / 2), (PW + 0.12, 1.20, PZ - S), m["footing"], solid=True)
for i in range(4):
    pz_i = S + 0.12 + i * 0.24
    plank_mat = m["patch"] if i in (1, 2) else m["floor"]
    b.box((0.0, 0.012, pz_i), (PW - 0.04, 0.024, 0.21), plank_mat)

# Left post weathered trim; right post & right side-rail freshly replaced pine ("patch").
b.box((-1.54, 1.27, PZ - 0.10), (0.13, 2.54, 0.13), m["trim"], solid=True)
b.box((1.54, 1.27, PZ - 0.10), (0.13, 2.54, 0.13), m["patch"], solid=True)
b.box((0.0, 2.54, PZ - 0.10), (PW - 0.10, 0.12, 0.12), m["trim"])
for sx, rmat in ((-1, m["trim"]), (1, m["patch"])):
    rx = sx * 1.54
    b.box((rx, 0.86, (S + PZ - 0.10) / 2), (0.07, 0.06, PZ - S - 0.16), rmat, solid=True)
    b.box((rx, 0.18, (S + PZ - 0.10) / 2), (0.06, 0.05, PZ - S - 0.16), rmat)
    for bz in (S + 0.26, S + 0.54):
        b.box((rx, 0.52, bz), (0.04, 0.64, 0.04), rmat)

b.slab(
    [(-PW / 2 - 0.08, S + 0.98), (PW / 2 + 0.08, S + 0.98),
     (PW / 2 + 0.08, S), (-PW / 2 - 0.08, S)],
    2.56, 3.06, m["roof"], solid=True,
    bottom_y=[2.56, 2.56, 2.98, 2.98],
    top_y=[2.64, 2.64, 3.06, 3.06],
)
b.box((0.0, 2.60, S + 0.99), (PW + 0.18, 0.08, 0.02), m["trim"])

# --- Small rear lean-to mudroom (-z, x in [+0.20, +3.50], z in [-5.35, -4.00], walkable).
LX0, LX1 = 0.20, 3.50
LW = LX1 - LX0
LXM = (LX0 + LX1) / 2
LZ = N - 1.35                       # -5.35 m rear wall of lean-to
LT = 0.16

b.box((LXM, -0.60, (N + LZ) / 2), (LW + 0.16, 1.20, N - LZ + 0.12), m["footing"], solid=True)
b.box((LXM, 0.01, (N + LZ) / 2), (LW - 2 * LT, 0.02, N - LZ - LT), m["floor"])
b.wall("x", LZ + LT / 2, LX0, LX1, 2.40, m["boards"],
       gaps=[(LEAN_DOOR[0], LEAN_DOOR[1], 0.0, LEAN_DOOR[2])], thick=LT)
b.wall("z", LX0 + LT / 2, LZ + LT, N, 2.40, m["boards"], thick=LT)
b.wall("z", LX1 - LT / 2, LZ + LT, N, 2.40, m["boards"],
       gaps=[(-4.68, 0.68, 1.05, 1.95)], thick=LT)
# Sloped gable side cheeks connecting lean-to walls (2.40 m) up to shed roof slope (2.94 m at N).
for lx_a, lx_b in ((LX0, LX0 + LT), (LX1 - LT, LX1)):
    b.slab(
        [(lx_a, N), (lx_b, N), (lx_b, LZ), (lx_a, LZ)],
        2.40, 2.94, m["boards"], solid=True,
        bottom_y=[2.40, 2.40, 2.40, 2.40],
        top_y=[2.94, 2.94, 2.42, 2.42],
    )
frame_window_z(LX1, 1, -4.68, 0.68, 1.05, 1.95)
for sx in (-1, 1):
    b.box((LEAN_DOOR[0] + sx * (LEAN_DOOR[1] / 2 + 0.045), LEAN_DOOR[2] / 2, LZ - 0.02),
          (0.09, LEAN_DOOR[2], 0.05), m["trim"])
b.box((LEAN_DOOR[0], LEAN_DOOR[2] + 0.045, LZ - 0.02), (LEAN_DOOR[1] + 0.18, 0.09, 0.05), m["trim"])
# Pinned-open rear lean-to door leaf swung flat outside on the +x pier.
b.box((LEAN_DOOR[0] + LEAN_DOOR[1] + 0.02, 1.05, LZ - 0.04), (0.86, 2.08, 0.04), m["patch"])

b.slab(
    [(LX0 - 0.10, N), (LX1 + 0.10, N), (LX1 + 0.10, LZ - 0.15), (LX0 - 0.10, LZ - 0.15)],
    2.36, 3.02, m["roof"], solid=True,
    bottom_y=[2.94, 2.94, 2.36, 2.36],
    top_y=[3.02, 3.02, 2.44, 2.44],
)
# Shift worker's boot bench and coat rail inside lean-to (+x wall, clear of 1.16 m door lane).
b.box((LX1 - LT - 0.22, 0.22, -4.68), (0.38, 0.44, 0.92), m["patch"], solid=True)
b.box((LX1 - LT - 0.02, 1.62, -4.68), (0.04, 0.10, 0.86), m["trim"])

# --- Interior architecture: loft floor slabs (with stairwell opening), partition & staircase.
IW, IE, IN, IS = W + T, E - T, N + T, S - T     # x in [-4.30, +4.30], z in [-3.80, +3.80]
STAIR_X0 = 3.02                                 # clear stair tread x in [+3.02, +4.30] (1.28 m wide)
CHEEK_X = 2.94                                  # 0.16 m cheek wall x in [+2.86, +3.02]
STAIR_Z_BOT = 2.85                              # bottom nosing at z = +2.85 (0.95 m front landing)
STAIR_Z_TOP = -0.95                             # top arrival at z = -0.95 (3.80 m run, 35.6 deg)

# Loft floor in two solid slabs leaving the stairwell opening x in [+2.94, +4.30], z in [-0.95, +3.80].
LOFT_THICK = LOFT_Y - GF_CEIL                   # 0.14 m
LOFT_MID_Y = (GF_CEIL + LOFT_Y) / 2
# 1) Main loft floor slab (x: -4.30 .. +2.94, z: -3.80 .. +3.80)
b.box(((IW + CHEEK_X) / 2, LOFT_MID_Y, 0.0),
      (CHEEK_X - IW, LOFT_THICK, IS - IN), m["floor"], solid=True,
      faces={"bottom": m["boards"]})
# 2) North-east top stair landing slab (x: +2.94 .. +4.30, z: -3.80 .. -0.95)
b.box(((CHEEK_X + IE) / 2, LOFT_MID_Y, (IN + STAIR_Z_TOP) / 2),
      (IE - CHEEK_X, LOFT_THICK, STAIR_Z_TOP - IN), m["floor"], solid=True,
      faces={"bottom": m["boards"]})
# Loft floor plank lines across main loft.
for i in range(1, int((CHEEK_X - IW) / 0.34)):
    b.box((IW + 0.34 * i, LOFT_Y + 0.003, 0.0), (0.014, 0.004, IS - IN - 0.10), m["dark"])

# Under-stair cheek wall enclosing the triangle below the stair ramp (x = 2.94, z: -0.95 .. +2.65).
b.slab(
    [(CHEEK_X - 0.08, 2.65), (CHEEK_X + 0.08, 2.65),
     (CHEEK_X + 0.08, STAIR_Z_TOP), (CHEEK_X - 0.08, STAIR_Z_TOP)],
    0.0, LOFT_Y, m["boards"], solid=True,
    bottom_y=[0.0, 0.0, 0.0, 0.0],
    top_y=[0.18, 0.18, LOFT_Y, LOFT_Y],
)
b.wall("z", CHEEK_X, IN, STAIR_Z_TOP, GF_CEIL, m["boards"],
       gaps=[], thick=0.16)                     # encloses small pantry back of kitchen counter

# Straight staircase rising -z from (y=0.00, z=+2.85) to (y=2.72, z=-0.95), 1.28 m clear width.
N_STEPS = 14
STEP_RUN = (STAIR_Z_BOT - STAIR_Z_TOP) / N_STEPS
STEP_RISE = LOFT_Y / N_STEPS
STAIR_W = IE - STAIR_X0
STAIR_XM = (STAIR_X0 + IE) / 2

for i in range(N_STEPS):
    z_front = STAIR_Z_BOT - i * STEP_RUN
    z_back = z_front - STEP_RUN
    y_top = (i + 1) * STEP_RISE
    y_bot = i * STEP_RISE
    # Visible timber riser and slightly overhanging nosing tread (seen only).
    b.box((STAIR_XM, (y_bot + y_top) / 2, z_front - 0.015), (STAIR_W, STEP_RISE, 0.03), m["boards"])
    b.box((STAIR_XM, y_top - 0.02, (z_front + z_back) / 2 + 0.01),
          (STAIR_W, 0.04, STEP_RUN + 0.03), m["timber"])

# Smooth walkable collision ramp matching the exact step nosing line (35.6 deg <= 45 deg limit).
b.slab(
    [(STAIR_X0, STAIR_Z_BOT), (IE, STAIR_Z_BOT), (IE, STAIR_Z_TOP), (STAIR_X0, STAIR_Z_TOP)],
    0.0, LOFT_Y, m["timber"], solid=True, seen=False,
    bottom_y=[0.0, 0.0, LOFT_Y - 0.16, LOFT_Y - 0.16],
    top_y=[0.04, 0.04, LOFT_Y, LOFT_Y],
)
# Sloped stair handrail on the -x side + upstairs loft stairwell guardrail (0.94 m high).
b.box((CHEEK_X, 0.52, STAIR_Z_BOT - 0.04), (0.10, 1.04, 0.10), m["timber"], solid=True)
b.beam((CHEEK_X, 0.96, STAIR_Z_BOT - 0.04), (CHEEK_X, LOFT_Y + 0.92, STAIR_Z_TOP),
       0.07, 0.07, m["timber"], solid=True)
# Upstairs loft balustrade protecting the open stairwell (leaves z: -3.80 .. -0.95 completely open!).
b.box((CHEEK_X, LOFT_Y + 0.47, (STAIR_Z_TOP + IS) / 2),
      (0.10, 0.94, IS - STAIR_Z_TOP), m["timber"], solid=True)

# Partial ground-floor spine wall separating rear of living room and kitchen (z: -3.80 .. -0.85).
b.wall("z", -0.32, IN, -0.85, GF_CEIL, m["boards"], thick=0.16)
b.box((-0.32, GF_CEIL / 2, -0.85), (0.18, GF_CEIL, 0.08), m["trim"])
# Interior doorway trim around kitchen-to-lean-to opening at z = -3.80.
for sx in (-1, 1):
    b.box((KITCHEN_DOOR[0] + sx * (KITCHEN_DOOR[1] / 2 + 0.04), KITCHEN_DOOR[2] / 2, IN - 0.01),
          (0.08, KITCHEN_DOOR[2], 0.22), m["trim"])
b.box((KITCHEN_DOOR[0], KITCHEN_DOOR[2] + 0.04, IN - 0.01),
      (KITCHEN_DOOR[1] + 0.16, 0.08, 0.22), m["trim"])

# --- Ground-floor Living Room furnishings (west side, x in [-4.30, -0.40]; >= 1.45 m aisles).
# Woven floor rug in front of hearth (seen only).
b.box((-2.25, 0.024, -1.25), (2.10, 0.008, 2.50), m["cloth"])
# Two-seat upholstered sofa facing +z toward hearth & front window (x = -2.15, z = -2.95).
b.box((-2.15, 0.22, -2.95), (1.76, 0.40, 0.78), m["cloth"], solid=True)
b.box((-2.15, 0.58, -3.27), (1.76, 0.46, 0.16), m["cloth"], solid=True)
for sx in (-1, 1):
    b.box((-2.15 + sx * 0.81, 0.46, -2.95), (0.14, 0.26, 0.78), m["cloth"])
# Low timber coffee table (x = -2.15, z = -1.75) and stacked firewood crate beside hearth.
b.box((-2.15, 0.42, -1.75), (1.05, 0.05, 0.54), m["timber"], solid=True)
for sx in (-0.44, 0.44):
    for sz in (-0.20, 0.20):
        b.box((-2.15 + sx, 0.21, -1.75 + sz), (0.06, 0.40, 0.06), m["timber"])
b.box((-3.92, 0.22, -2.05), (0.52, 0.40, 0.44), m["timber"], solid=True)
# Armchair near front-west window overlooking the Green (x = -3.35, z = 2.55) & low bookshelf.
b.box((-3.35, 0.22, 2.55), (0.82, 0.40, 0.76), m["cloth"], solid=True)
b.box((-3.35, 0.56, 2.86), (0.82, 0.44, 0.14), m["cloth"])
b.box((-0.58, 0.62, -2.35), (0.34, 1.24, 1.40), m["timber"], solid=True)
for ry in (0.40, 0.80):
    b.box((-0.60, ry, -2.35), (0.30, 0.03, 1.32), m["boards"])

# --- Ground-floor Kitchen furnishings (x in [-0.24, +2.86]; leaves 1.38 m clear straight aisle).
# Work counter, sink and 4-burner stove along the +x stair/pantry wall (x in [+2.24, +2.86]).
b.box((2.55, 0.45, -2.10), (0.62, 0.90, 2.90), m["counter"], solid=True)
b.box((2.53, 0.92, -2.10), (0.66, 0.04, 2.96), m["timber"])
b.box((2.52, 0.945, -1.35), (0.48, 0.03, 0.62), m["dark"])              # sink basin
b.box((2.76, 1.06, -1.35), (0.05, 0.22, 0.05), m["iron"])               # tap
b.box((2.52, 0.95, -2.65), (0.52, 0.04, 0.72), m["iron"])               # 4-burner stove top
b.box((2.46, 1.06, -2.82), (0.18, 0.18, 0.18), m["ceramic"])            # kettle
b.box((2.68, 1.62, -1.85), (0.26, 0.04, 1.80), m["timber"])             # upper dish shelf
for pz in (-2.40, -1.95, -1.50):
    b.box((2.68, 1.72, pz), (0.18, 0.16, 0.22), m["ceramic"])

# Compact kitchen table and two tucked benches against the -0.24 spine wall (x in [-0.24, +0.84]).
b.box((0.30, 0.74, -2.15), (1.04, 0.05, 1.24), m["timber"], solid=True)
for sx in (-0.42, 0.42):
    for sz in (-0.52, 0.52):
        b.box((0.30 + sx, 0.37, -2.15 + sz), (0.06, 0.72, 0.06), m["timber"])
for sz in (-0.70, 0.70):
    b.box((0.30, 0.44, -2.15 + sz), (0.86, 0.04, 0.32), m["patch"], solid=True)
    b.box((0.30, 0.22, -2.15 + sz), (0.78, 0.40, 0.26), m["timber"])

# --- Upstairs Loft furnishings (LOFT_Y = 2.72 m; wide central walking space under 6.40 m ridge).
# Shift worker's single/three-quarter bed on west-south side (x in [-3.75, -1.75], z in [+0.85, +2.15]).
b.box((-2.75, LOFT_Y + 0.22, 1.50), (2.00, 0.36, 1.26), m["timber"], solid=True)
b.box((-2.75, LOFT_Y + 0.44, 1.50), (1.92, 0.14, 1.18), m["cloth"])
b.box((-3.42, LOFT_Y + 0.54, 1.50), (0.42, 0.10, 0.86), m["ceramic"])   # pillow
b.box((-3.71, LOFT_Y + 0.52, 1.50), (0.08, 0.72, 1.26), m["timber"])    # headboard
# Small workbench / repair desk under the west loft gable window (x = -3.96, z = 0.00).
b.box((-3.96, LOFT_Y + 0.74, 0.00), (0.56, 0.05, 1.24), m["patch"], solid=True)
for sz in (-0.54, 0.54):
    b.box((-3.96, LOFT_Y + 0.37, sz), (0.50, 0.72, 0.06), m["timber"], solid=True)
# Blanket chest on north-centre loft floor (x = -1.65, z = -2.25).
b.box((-1.65, LOFT_Y + 0.24, -2.25), (1.10, 0.48, 0.52), m["timber"], solid=True)

# --- Ceiling and ridge pendant lamps matching LIGHTS.
for lx, ly, lz in LIGHTS:
    anchor_y = Y_RIDGE if ly > LOFT_Y else GF_CEIL
    b.box((lx, (anchor_y + ly) / 2, lz), (0.025, anchor_y - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.06, 0.16), (ly + 0.05, 0.05)], 10, m["trim"])
    b.box((lx, ly - 0.05, lz), (0.07, 0.06, 0.07), m["ceramic"])

b.done(
    "Tolvermill 1840s frame house: 9 x 8 m one-and-a-half-storey timber home maintained by a "
    "shift worker, weathered clapboards with fresh pine repair patches, steep side-gable roof "
    "(ridge 6.52 m), west brick chimney and hearth, covered front porch with repaired post, "
    "small walkable rear lean-to. Walkable ground floor (living room, kitchen) and east stairs "
    "to a hollow full-headroom loft. Zero at floor centre threshold; front to +z. "
    "Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)