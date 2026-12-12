"""Tolvermill's self-service laundromat: a late-1970s single-storey masonry commercial
building updated by 2030 with contactless payment technology, serving shift workers,
renters, seasonal labourers and households without laundry facilities. Nothing named or
lettered.

Run with:  python art/build.py mill_laundromat
Writes mods/base/models/mill_laundromat.glb and its record to art/data/.

A 9.0 x 8.0 m painted concrete-block and russet-brick wainscot shell with large dark-bronze
anodized storefront windows, a central recessed entrance (1.52 x 2.38 m clear opening)
beneath a shallow cantilevered weather canopy (0.74 m projection), a blank sign fascia for
future lettering, a low-pitched metal roof with functional make-up air and boiler-flue
ventilation, four west-wall hooded dryer exhaust vents, rear utility meters/piping and a
1.44 x 2.34 m rear maintenance entrance. Inside (3.05 m ceiling, speckled VCT tile floor):
six front-loading commercial washers on an east housekeeping curb and plumbing bulkhead,
four stacked dual-drum commercial dryers along the west wall, a central laminate folding
table, a rear-west wall-mounted detergent dispenser, a rear-east utility enclosure with
older coin changer and 2030 contactless payment terminal, four twin-tube fluorescent ceiling fixtures,
and a clear front-west bay reserved for Open City's 1.70 x 0.88 x 0.59 m interactive bench.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the street front to
+z. Zero on the ground at floor centre threshold level.

Roles: "siding", "seam", "brick", "concrete", "trim", "roof", "galv", "steel", "upvc",
"boards", "glass", "dark", "floor", "counter", "cabinet", "timber", "tin_blue",
"tin_yellow", "lamp", "footing".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#d2ccc0",
    "seam": "#b5afa2",
    "brick": "#824c3c",
    "concrete": "#a6a196",
    "trim": "#3a3632",
    "roof": "#4c5153",
    "galv": "#8e9699",
    "steel": "#b8bfc2",
    "upvc": "#e5e7e4",
    "boards": "#d8ceb8",
    "glass": "#263338",
    "dark": "#1a1a19",
    "floor": "#c7bea7",
    "counter": "#57756a",
    "cabinet": "#dedad0",
    "timber": "#635042",
    "tin_blue": "#3d7a9e",
    "tin_yellow": "#c99744",
    "lamp": "#f2eedc",
    "footing": "#767167",
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "upvc", "tin_blue", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_laundromat")

WX, WZ = 9.0, 8.0                   # 9.0 m wide along x, 8.0 m deep along z
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20                            # exterior masonry wall thickness
GF = 3.05                           # interior commercial acoustic ceiling height
EAVES = 3.48                        # exterior masonry wall-plate / side parapet height
RISE = 0.34                         # low-pitched roof rise (ridge underside 3.82 m)
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE

# Doorways (both exceed 1.40 m wide x 2.30 m high minimum clearance):
RECESS_X = 1.06                     # recessed entry vestibule half-width (x: -1.06 .. +1.06)
RECESS_Z = 3.10                     # inner entrance wall z (+0.90 m recessed from S = +4.00)
DOOR = (0.00, 1.52, 2.38)           # main front doorway at z = +3.10: x, clear width, head
BACK_DOOR = (0.00, 1.44, 2.34)      # rear maintenance entrance at z = -4.00: x, width, head

# Reserved interactive waiting bench (NOT baked into geometry or collision):
# Open City bench size: 1.70 m wide, 0.88 m high, 0.59 m deep, 0.45 m seat height.
BENCH_POS = (-2.60, 0.00, 3.40)     # base centre on y = 0 floor; faces -z (yaw 180 deg)
BENCH_FACING = (0.0, 0.0, -1.0)
BENCH_SIZE = (1.70, 0.88, 0.59)

WASHER_ZS = (3.05, 2.23, 1.41, 0.59, -0.23, -1.05)   # 6 east-wall front-load washers
DRYER_ZS = (0.58, -0.34, -1.26, -2.18)               # 4 west-wall stacked dryer columns

LIGHTS = (
    (-1.95, 2.96, 1.25),            # front-west waiting area & north dryers
    (-1.95, 2.96, -1.55),           # south dryers & rear corridor
    (1.85, 2.96, 1.55),             # north washers & central folding table
    (1.15, 2.96, -1.85),            # south washers, soap dispenser & payment kiosks
)

# --- 1. Monolithic foundation slab to y = -1.20 m (flush at y = 0.000) & VCT tile floor.
b.box((0.0, -0.60, 0.0), (WX + 0.24, 1.20, WZ + 0.24), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# Interior speckled VCT commercial flooring with dated 1970s teal-green perimeter border.
IW, IE, IN, IS = W + T, E - T, N + T, S - T         # x: -4.30..+4.30, z: -3.80..+3.80
b.box((0.0, 0.003, -0.35), (8.56, 0.006, 6.86), m["floor"])
b.box((-2.74, 0.003, 3.44), (3.10, 0.006, 0.72), m["floor"])
b.box((2.74, 0.003, 3.44), (3.10, 0.006, 0.72), m["floor"])
# Recessed vestibule quarry-brick welcome apron (z: +3.02 .. +4.00).
b.box((0.0, 0.003, 3.54), (2.10, 0.006, 0.92), m["brick"])

# Dated 1970s perimeter accent border strips & floor washdown drain grate near washers.
for bz, bw, bx in ((-3.52, 5.10, -0.80), (2.78, 6.20, 0.0)):
    b.box((bx, 0.0065, bz), (bw, 0.002, 0.14), m["counter"])
for bx, blen, bz in ((-3.22, 5.80, -0.35), (3.08, 5.00, 0.95)):
    b.box((bx, 0.0065, bz), (0.14, 0.002, blen), m["counter"])
b.box((2.98, 0.007, 0.59), (0.22, 0.003, 0.22), m["galv"])            # brass/galv floor drain
b.box((2.98, 0.009, 0.59), (0.16, 0.002, 0.16), m["dark"])

# --- 2. Masonry exterior shell, recessed front vestibule & real doorway/window openings.
FRONT_WIN_W = (-2.68, 2.76, 0.91, 2.45)
FRONT_WIN_E = (2.68, 2.76, 0.91, 2.45)

# Front (+z) masonry piers flanking the x in [-1.06, +1.06] recessed vestibule opening:
b.wall("x", S - T / 2, W, -RECESS_X, EAVES, m["siding"],
       gaps=[FRONT_WIN_W], thick=T)
b.wall("x", S - T / 2, RECESS_X, E, EAVES, m["siding"],
       gaps=[FRONT_WIN_E], thick=T)
# Continuous front masonry spandrel & sign parapet above the vestibule opening (y: 2.66..3.64).
b.box((0.0, (2.66 + 3.64) / 2, S - T / 2), (2 * RECESS_X, 3.64 - 2.66, T),
      m["siding"], solid=True)
b.box((-2.78, (EAVES + 3.64) / 2, S - T / 2), (WX / 2 - RECESS_X, 3.64 - EAVES, T),
      m["siding"], solid=True)
b.box((2.78, (EAVES + 3.64) / 2, S - T / 2), (WX / 2 - RECESS_X, 3.64 - EAVES, T),
      m["siding"], solid=True)

# Recessed vestibule side return cheeks (x = +-1.14, z: +3.20..+3.80) with sidelight windows
# and inner recessed entrance wall at z = +3.10 (gap: 1.52 x 2.38 m).
for sx in (-1, 1):
    b.wall("z", sx * (RECESS_X + 0.08), RECESS_Z + 0.10, S - T, GF, m["siding"],
           gaps=[(3.50, 0.42, 0.91, 2.38)], thick=0.16)
b.wall("x", RECESS_Z, -RECESS_X - 0.16, RECESS_X + 0.16, GF, m["siding"],
       gaps=[(DOOR[0], DOOR[1], 0.0, DOOR[2])], thick=0.20)
# Vestibule soffit ceiling slab sealing above the recessed alcove (y = 2.56..2.66).
b.box((0.0, 2.61, (RECESS_Z + 0.10 + S - T) / 2),
      (2 * RECESS_X, 0.10, (S - T) - (RECESS_Z + 0.10)), m["concrete"], solid=True)

# Rear (-z) masonry wall with 1.44 x 2.34 m maintenance entrance & rear-west high window.
back_gaps = [
    (BACK_DOOR[0], BACK_DOOR[1], 0.0, BACK_DOOR[2]),
    (-2.15, 1.40, 1.55, 2.35),
]
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)

# West (-x) wall (solid behind stacked dryers except high front-west window) & East (+x) wall
# (high clerestory daylight ribbon window above the 6-washer plumbing bulkhead).
west_gaps = [(2.35, 1.30, 1.20, 2.35)]
east_gaps = [(0.95, 3.40, 1.68, 2.38)]
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=east_gaps, thick=T)

# Late-1970s russet-brick wainscot apron (y = 0..0.86 m) & precast concrete sill ledge.
for x0, x1 in ((W - 0.02, -RECESS_X), (RECESS_X, E + 0.02)):
    b.box(((x0 + x1) / 2, 0.43, S + 0.014), (x1 - x0, 0.86, 0.028), m["brick"])
    b.box(((x0 + x1) / 2, 0.885, S + 0.022), (x1 - x0 + 0.02, 0.05, 0.044), m["concrete"])
for x0, x1 in ((W - 0.02, -BACK_DOOR[1] / 2 - 0.08), (BACK_DOOR[1] / 2 + 0.08, E + 0.02)):
    b.box(((x0 + x1) / 2, 0.43, N - 0.014), (x1 - x0, 0.86, 0.028), m["brick"])
    b.box(((x0 + x1) / 2, 0.885, N - 0.022), (x1 - x0 + 0.02, 0.05, 0.044), m["concrete"])
for sx in (-1, 1):
    b.box((sx * (E + 0.014), 0.43, 0.0), (0.028, 0.86, WZ + 0.02), m["brick"])
    b.box((sx * (E + 0.022), 0.885, 0.0), (0.044, 0.05, WZ + 0.04), m["concrete"])

# CMU horizontal block-course lines every 0.40 m above the brick wainscot & corner pilasters.
for y in (1.30, 1.70, 2.10, 2.50, 2.90, 3.30):
    if y > 2.55:
        b.box((0.0, y, N - 0.01), (WX - 0.24, 0.018, 0.016), m["seam"])
    for sx in (-1, 1):
        if not (sx == 1 and 1.62 < y < 2.44):
            b.box((sx * (E + 0.01), y, 0.0), (0.016, 0.018, WZ - 0.24), m["seam"])
for cx in (W + 0.06, E - 0.06):
    for cz in (N + 0.06, S - 0.06):
        top_p = 3.64 if cz > 0 else EAVES
        b.box((cx, (0.91 + top_p) / 2, cz), (0.16, top_p - 0.91, 0.16), m["siding"])
b.box((0.0, 3.67, S - T / 2 + 0.01), (WX + 0.08, 0.06, T + 0.08), m["trim"])  # parapet coping


# --- 3. Anodized-aluminum windows, doors, shallow canopy & blank sign fascia.
def alu_window_x(z_face, out_dir, mid_x, w, sill, head, panes=3):
    h = head - sill
    ym = (sill + head) / 2
    gz = z_face - out_dir * (T / 2)
    b.box((mid_x, ym, gz), (w, h, 0.03), m["glass"])
    b.box((mid_x, head - 0.025, gz), (w + 0.08, 0.055, T + 0.03), m["trim"])
    b.box((mid_x, sill + 0.025, gz), (w + 0.08, 0.055, T + 0.03), m["trim"])
    for sx in (-1, 1):
        b.box((mid_x + sx * (w / 2 - 0.025), ym, gz), (0.055, h, T + 0.03), m["trim"])
    for p in range(1, panes):
        mx = mid_x - w / 2 + p * (w / panes)
        b.box((mx, ym, gz), (0.045, h, 0.07), m["trim"])


def alu_window_z(x_face, out_dir, mid_z, w, sill, head, panes=2):
    h = head - sill
    ym = (sill + head) / 2
    gx = x_face - out_dir * (T / 2)
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    b.box((gx, head - 0.025, mid_z), (T + 0.03, 0.055, w + 0.08), m["trim"])
    b.box((gx, sill - 0.02, mid_z), (T + 0.05, 0.05, w + 0.10), m["concrete"])
    for sz in (-1, 1):
        b.box((gx, ym, mid_z + sz * (w / 2 - 0.025)), (T + 0.03, h, 0.055), m["trim"])
    for p in range(1, panes):
        mz = mid_z - w / 2 + p * (w / panes)
        b.box((gx, ym, mz), (0.07, h, 0.045), m["trim"])


alu_window_x(S, 1, FRONT_WIN_W[0], FRONT_WIN_W[1], FRONT_WIN_W[2], FRONT_WIN_W[3], panes=3)
alu_window_x(S, 1, FRONT_WIN_E[0], FRONT_WIN_E[1], FRONT_WIN_E[2], FRONT_WIN_E[3], panes=3)
alu_window_x(N, -1, -2.15, 1.40, 1.55, 2.35, panes=2)
alu_window_z(W, -1, 2.35, 1.30, 1.20, 2.35, panes=2)
alu_window_z(E, 1, 0.95, 3.40, 1.68, 2.38, panes=4)
for sx in (-1, 1):                              # recessed vestibule sidelights
    b.box((sx * (RECESS_X + 0.08), 1.645, 3.50), (0.03, 1.47, 0.42), m["glass"])
    b.box((sx * (RECESS_X + 0.08), 2.36, 3.50), (0.18, 0.05, 0.46), m["trim"])
    b.box((sx * (RECESS_X + 0.08), 0.92, 3.50), (0.18, 0.05, 0.46), m["concrete"])

# Recessed front entrance frame (1.52 x 2.38 m clear) + pinned-open aluminum/glass door leaf.
for sx in (-1, 1):
    b.box((sx * (DOOR[1] / 2 + 0.04), DOOR[2] / 2, RECESS_Z), (0.08, DOOR[2], 0.22), m["trim"])
b.box((0.0, DOOR[2] + 0.04, RECESS_Z), (DOOR[1] + 0.16, 0.08, 0.22), m["trim"])
# Door leaf pinned 90 deg open against west vestibule cheek (x = -0.99, outside +-0.76 gap).
b.box((-0.99, 1.15, 3.56), (0.045, 2.30, 0.78), m["trim"])
b.box((-0.99, 1.32, 3.56), (0.052, 1.62, 0.62), m["glass"])
b.box((-0.95, 1.04, 3.84), (0.04, 0.04, 0.18), m["steel"])             # push/pull bar

# Shallow cantilevered front weather canopy (projects 0.74 m to z = +4.74 <= 1.00 m limit).
CZ = S + 0.74
b.box((0.0, 2.68, (S + CZ) / 2), (8.56, 0.12, CZ - S), m["trim"], solid=True)
b.box((0.0, 2.615, (S + CZ - 0.04) / 2), (8.44, 0.015, CZ - S - 0.08), m["upvc"])
for lx in (-2.68, 0.0, 2.68):                                          # canopy soffit lights
    b.box((lx, 2.605, S + 0.36), (0.92, 0.015, 0.14), m["lamp"])
for rx in (-3.85, -1.35, 1.35, 3.85):                                  # steel canopy tie-rods
    b.beam((rx, 3.16, S + 0.02), (rx, 2.74, CZ - 0.08), 0.03, 0.03, m["steel"])

# Blank commercial sign fascia above canopy (7.04 x 0.60 m, ready for future signage).
b.box((0.0, 3.24, S + 0.035), (7.04, 0.60, 0.05), m["trim"])
b.box((0.0, 3.24, S + 0.065), (6.88, 0.48, 0.02), m["upvc"])

# Rear maintenance entrance frame (1.44 x 2.34 m clear), open steel door & rain hood.
for sx in (-1, 1):
    b.box((sx * (BACK_DOOR[1] / 2 + 0.045), BACK_DOOR[2] / 2, N - 0.02),
          (0.09, BACK_DOOR[2], 0.06), m["trim"])
b.box((0.0, BACK_DOOR[2] + 0.045, N - 0.02), (BACK_DOOR[1] + 0.18, 0.09, 0.06), m["trim"])
b.box((-BACK_DOOR[1] / 2 - 0.58, 1.14, N - 0.045), (0.98, 2.26, 0.045), m["galv"])
b.box((-BACK_DOOR[1] / 2 - 0.96, 1.02, N - 0.08), (0.04, 0.14, 0.04), m["trim"])
b.slab(
    [(-0.96, N), (0.96, N), (0.96, N - 0.48), (-0.96, N - 0.48)],
    2.42, 2.58, m["galv"],
    bottom_y=[2.53, 2.53, 2.42, 2.42],
    top_y=[2.58, 2.58, 2.47, 2.47],
)
b.box((0.0, 2.74, N - 0.04), (0.22, 0.12, 0.08), m["trim"])            # rear security light
b.box((0.0, 2.73, N - 0.085), (0.16, 0.08, 0.02), m["lamp"])

# --- 4. Acoustic ceiling, low-pitched metal roof & functional ventilation / exterior utilities.
b.box((0.0, GF + 0.07, -0.35), (WX - 2 * T, 0.14, WZ - 2 * T - 0.70), m["upvc"], solid=True)
b.box((-2.74, GF + 0.07, 3.45), (3.12, 0.14, 0.70), m["upvc"], solid=True)
b.box((2.74, GF + 0.07, 3.45), (3.12, 0.14, 0.70), m["upvc"], solid=True)

# Visual gable attic core + overhanging low-pitched roof planes (side eaves 0.18 m <= 0.25 m).
b.gable((0.0, EAVES, -0.10), (WX, WZ - 0.20), RISE, m["siding"],
        ridge="x", ends=m["siding"], solid=False)
ROOF_X = WX / 2 + 0.18              # 4.68 m (0.18 m side overhang)
ROOF_ZN = -WZ / 2 - 0.22            # -4.22 m (0.22 m rear eave overhang)
ROOF_ZS = S - T                     # +3.80 m (meets inner face of raised front parapet cleanly)
Y_EAVE_N = Y_RIDGE - SLOPE * abs(ROOF_ZN)
Y_EAVE_S = Y_RIDGE - SLOPE * abs(ROOF_ZS)
ROOF_THICK = 0.06

b.slab(
    [(-ROOF_X, ROOF_ZS), (ROOF_X, ROOF_ZS), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
    Y_EAVE_S, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_EAVE_S, Y_EAVE_S, Y_RIDGE, Y_RIDGE],
    top_y=[Y_EAVE_S + ROOF_THICK, Y_EAVE_S + ROOF_THICK,
           Y_RIDGE + ROOF_THICK, Y_RIDGE + ROOF_THICK],
)
b.slab(
    [(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, ROOF_ZN), (-ROOF_X, ROOF_ZN)],
    Y_EAVE_N, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE_N, Y_EAVE_N],
    top_y=[Y_RIDGE + ROOF_THICK, Y_RIDGE + ROOF_THICK,
           Y_EAVE_N + ROOF_THICK, Y_EAVE_N + ROOF_THICK],
)
b.box((0.0, Y_RIDGE + ROOF_THICK + 0.015, 0.0), (2 * ROOF_X, 0.04, 0.18), m["galv"])
b.box((0.0, Y_EAVE_N + 0.01, ROOF_ZN - 0.035), (2 * ROOF_X - 0.04, 0.07, 0.07), m["galv"])
b.box((W - 0.05, 1.72, N + 0.18), (0.06, 3.40, 0.06), m["galv"])       # rear-west downspout

# Rooftop functional ventilation:
# 1) Louvred make-up air intake unit over west dryer bank (x = -2.35, z = -0.75).
b.box((-2.35, 3.89, -0.75), (0.86, 0.14, 0.86), m["galv"])
b.box((-2.35, 4.09, -0.75), (0.98, 0.26, 0.98), m["galv"], solid=True)
b.box((-2.35, 4.24, -0.75), (1.06, 0.05, 1.06), m["roof"])
b.box((-2.85, 4.09, -0.75), (0.03, 0.18, 0.78), m["dark"])             # intake louvre grille
# 2) Commercial gas water-heater double-wall B-vent flue & utility exhaust over utility room.
b.seen.lathe((3.25, 2.75), [(3.64, 0.15), (3.72, 0.15), (3.74, 0.11),
                            (4.36, 0.11), (4.40, 0.18), (4.45, 0.05)], 10, m["galv"])
b.box((2.48, 3.80, -2.75), (0.46, 0.24, 0.46), m["galv"])
b.box((2.48, 3.95, -2.75), (0.54, 0.06, 0.54), m["roof"])

# Exterior west-wall (-x) commercial dryer exhaust hoods (aligned 1:1 with DRYER_ZS) & gas line.
for dz in DRYER_ZS:
    for hy in (0.68, 1.62):                                            # lower & upper drum vents
        b.box((W - 0.055, hy, dz), (0.11, 0.24, 0.24), m["galv"])
        b.box((W - 0.112, hy - 0.03, dz), (0.015, 0.16, 0.20), m["dark"])
    b.box((W - 0.025, 0.24, dz), (0.05, 0.10, 0.10), m["trim"])        # lint cleanout cap
b.box((W - 0.035, 0.38, -1.92), (0.04, 0.04, 4.16), m["trim"])         # exterior gas branch pipe

# Exterior rear-east (-z) utility connections behind the utility enclosure (x: +2.10..+4.30):
# Commercial gas meter + pressure regulator, 3-phase electric meter + riser, water backflow box.
b.box((2.58, 0.54, N - 0.11), (0.44, 0.52, 0.20), m["galv"])           # gas meter body
b.box((2.58, 0.94, N - 0.09), (0.16, 0.28, 0.12), m["trim"])           # regulator & manifold
b.box((2.38, 0.50, N - 0.07), (0.04, 1.00, 0.04), m["trim"])           # gas supply riser
b.box((3.48, 1.42, N - 0.06), (0.36, 0.48, 0.11), m["galv"])           # 3-phase electric meter
b.box((3.88, 1.36, N - 0.06), (0.28, 0.38, 0.10), m["trim"])           # main disconnect box
b.box((3.48, 2.50, N - 0.04), (0.05, 1.72, 0.05), m["galv"])           # rigid electrical mast
b.hit((3.16, 0.90, N - 0.10), (1.76, 1.80, 0.20))                      # single meter-bank collider


# --- 5. Interior Machines (recognizable low-poly silhouettes, zero hidden internals).
def drum_door_x(x_face, out_dir, cy, cz, radius):
    """Recognizable 8-sided chrome front-load drum bezel, dark glass bowl & latch handle."""
    n = 8
    r_in = radius * 0.80
    # Dark recessed drum glass backing plate + inner stainless drum paddle hint.
    b.box((x_face - out_dir * 0.008, cy, cz), (0.016, r_in * 1.55, r_in * 1.55), m["glass"])
    b.box((x_face - out_dir * 0.012, cy - r_in * 0.32, cz),
          (0.010, 0.045, r_in * 1.15), m["steel"])
    # 8-segment chrome bezel ring proud of the machine fascia (0 open edges, 0 winding errors).
    pts = [
        (cy + math.sin(math.tau * (i + 0.5) / n) * radius,
         cz + math.cos(math.tau * (i + 0.5) / n) * radius)
        for i in range(n)
    ]
    rx = x_face + out_dir * 0.022
    for i in range(n):
        y0, z0 = pts[i]
        y1, z1 = pts[(i + 1) % n]
        b.beam((rx, y0, z0), (rx, y1, z1), 0.042, 0.044, m["steel"])
    # Heavy commercial latch handle on the right side of the door ring.
    hz = cz + out_dir * (radius * 0.88)
    b.box((x_face + out_dir * 0.048, cy, hz), (0.032, 0.13, 0.042), m["trim"])


# A) Six Front-Loading Commercial Washing Machines along East (+x) wall (x: +3.34..+4.12).
# Concrete housekeeping curb (y = 0..0.10 m) & tiled plumbing bulkhead (x: +4.12..+4.30).
b.box((3.80, 0.05, 0.98), (1.00, 0.10, 5.00), m["concrete"])
b.box((4.21, 0.65, 0.98), (0.18, 1.10, 5.00), m["upvc"])
b.box((4.20, 1.21, 0.98), (0.20, 0.04, 5.02), m["steel"])              # stainless chase cap

for wz in WASHER_ZS:
    # Commercial stainless/enamel cabinet on curb (0.76 m wide, 0.78 m deep, y = 0.10..1.20 m).
    b.box((3.73, 0.16, wz), (0.76, 0.12, 0.76), m["dark"])             # recessed kick base
    b.box((3.73, 0.67, wz), (0.78, 0.90, 0.76), m["steel"])            # main stainless body
    b.box((3.335, 1.15, wz), (0.04, 0.12, 0.76), m["upvc"])            # angled control fascia
    b.box((3.75, 1.14, wz), (0.74, 0.04, 0.76), m["upvc"])             # top lid
    b.box((3.62, 1.165, wz - 0.18), (0.22, 0.02, 0.24), m["trim"])     # soap hopper hatch
    # Control strip: cycle buttons, status screen & retrofitted 2030 tap reader beside coin blank.
    b.box((3.312, 1.15, wz - 0.16), (0.015, 0.06, 0.22), m["dark"])
    b.box((3.310, 1.15, wz + 0.18), (0.018, 0.07, 0.10), m["tin_blue"])  # 2030 NFC reader pod
    b.box((3.312, 1.15, wz + 0.05), (0.015, 0.06, 0.08), m["galv"])    # blanked 1970s coin slide
    # Visible hot/cold water supply standpipes & drain hose behind machine into bulkhead.
    for dz, pmat in ((-0.12, m["brick"]), (0.0, m["tin_blue"]), (0.14, m["dark"])):
        b.box((4.16, 1.30, wz + dz), (0.03, 0.18, 0.03), pmat)
    drum_door_x(3.34, -1, 0.64, wz, 0.23)

# Single simplified collision box for entire 6-washer bank, curb & plumbing chase.
b.hit((3.785, 0.62, 0.98), (1.03, 1.24, 5.00))

# B) Four Stacked Commercial Dryer Units along West (-x) wall (x: -4.30..-3.48, z: -2.64..+1.04).
# Sloped sheet-metal exhaust plenum hood above the 4 columns sealing dust/ducts to west wall.
b.slab(
    [(IW, 1.06), (-3.48, 1.06), (-3.48, -2.66), (IW, -2.66)],
    1.98, 2.46, m["galv"],
    bottom_y=[1.98, 1.98, 1.98, 1.98],
    top_y=[2.46, 2.12, 2.12, 2.46],
)
for dz in DRYER_ZS:
    # Tall dual-pocket almond-enamel dryer cabinet (0.88 m wide, 0.82 m deep, 1.98 m high).
    b.box((-3.89, 0.08, dz), (0.80, 0.16, 0.88), m["dark"])            # lower lint-trap kick
    b.box((-3.89, 1.07, dz), (0.82, 1.82, 0.88), m["boards"])          # dual-pocket cabinet
    b.box((-3.475, 1.01, dz), (0.02, 0.14, 0.86), m["trim"])           # mid control divider
    b.box((-3.462, 1.01, dz + 0.20), (0.018, 0.08, 0.11), m["tin_blue"])  # 2030 dual-drum tap pad
    b.box((-3.464, 1.01, dz + 0.05), (0.015, 0.08, 0.09), m["galv"])   # legacy coin slot plate
    b.box((-3.475, 1.93, dz), (0.02, 0.06, 0.84), m["dark"])           # upper intake louvre
    drum_door_x(-3.48, 1, 0.53, dz, 0.25)                              # lower tumbler drum
    drum_door_x(-3.48, 1, 1.48, dz, 0.25)                              # upper tumbler drum

# Single simplified collision box for entire 4-unit stacked dryer bank + exhaust plenum.
b.hit((-3.855, 1.23, -0.80), (0.89, 2.46, 3.72))

# --- 6. Central Folding Table (x: -0.55..+0.45, z: -1.20..+1.30; >= 2.86 m side aisles!).
FT_XM, FT_ZM = -0.05, 0.05
FT_W, FT_L = 1.00, 2.50
b.box((FT_XM, 0.84, FT_ZM), (FT_W, 0.05, FT_L), m["cabinet"])          # wipe-clean laminate top
b.box((FT_XM, 0.84, FT_ZM), (FT_W + 0.02, 0.04, FT_L + 0.02), m["trim"],
      faces={"top": m["cabinet"]})                                     # protective rubber edge
b.box((FT_XM, 1.04, FT_ZM), (0.14, 0.03, FT_L - 0.16), m["cabinet"])   # raised sorting shelf
for sz in (-0.95, 0.0, 0.95):
    b.box((FT_XM, 0.94, FT_ZM + sz), (0.04, 0.18, 0.04), m["steel"])
for sx in (-0.42, 0.42):
    for sz in (-1.12, 0.0, 1.12):
        b.box((FT_XM + sx, 0.41, FT_ZM + sz), (0.05, 0.82, 0.05), m["steel"])
b.box((FT_XM, 0.22, FT_ZM), (FT_W - 0.14, 0.03, FT_L - 0.16), m["galv"])  # lower basket rack
# Two plastic laundry baskets tucked cleanly on the lower rack (no loose floor clutter).
for bz, bmat in ((-0.55, m["tin_blue"]), (0.55, m["upvc"])):
    b.box((FT_XM, 0.34, FT_ZM + bz), (0.54, 0.22, 0.38), bmat)
b.hit((FT_XM, 0.46, FT_ZM), (FT_W + 0.02, 0.92, FT_L + 0.02))          # 1 grouped table collider

# Small wheeled wire/steel laundry hamper parked neatly at north end of dryer bank (z = +1.40).
b.box((-3.88, 0.48, 1.40), (0.62, 0.36, 0.52), m["galv"])
for sx in (-0.26, 0.26):
    for sz in (-0.21, 0.21):
        b.box((-3.88 + sx, 0.16, 1.40 + sz), (0.03, 0.30, 0.03), m["steel"])
b.hit((-3.88, 0.34, 1.40), (0.66, 0.68, 0.56))

# --- 7. Rear-East Maintenance / Utility Enclosure, Detergent Dispenser & Payment Terminals.
# Enclosure spans x in [+2.10, +4.30], z in [-3.80, -1.52] (backs onto washer chase & rear meters).
UX0, UZ1 = 2.10, -1.52
b.box(((UX0 + IE) / 2, GF / 2, (IN + UZ1) / 2),
      (IE - UX0, GF, UZ1 - IN), m["siding"], solid=True)
# Locked painted-steel utility door on north face (x = +2.68, z = -1.52) with combustion louvres.
b.box((2.68, 1.03, UZ1 + 0.015), (0.78, 2.06, 0.03), m["trim"])
b.box((2.68, 1.03, UZ1 + 0.022), (0.70, 1.98, 0.02), m["galv"])
for ly in (0.46, 1.62):
    b.box((2.68, ly, UZ1 + 0.032), (0.50, 0.28, 0.015), m["dark"])      # boiler air louvres
b.box((2.39, 1.00, UZ1 + 0.036), (0.04, 0.10, 0.025), m["steel"])       # deadbolt latch

# Wall-mounted 4-column Detergent Dispenser on rear-west masonry pier (x = -3.35, z = -3.72, faces +z).
SOAP_X = -3.35
b.box((SOAP_X, 1.36, IN + 0.08), (0.62, 0.88, 0.16), m["upvc"])
b.box((SOAP_X, 1.36, IN + 0.162), (0.56, 0.80, 0.015), m["steel"])
for i, sx in enumerate((-0.18, -0.06, 0.06, 0.18)):
    pmat = m["tin_blue"] if i % 2 == 0 else m["tin_yellow"]
    b.box((SOAP_X + sx, 1.48, IN + 0.172), (0.08, 0.36, 0.01), pmat)    # soap packet columns
b.box((SOAP_X, 1.04, IN + 0.175), (0.46, 0.10, 0.03), m["dark"])        # packet pickup trough
b.hit((SOAP_X, 1.36, IN + 0.095), (0.62, 0.88, 0.19))

# Older 1980s Coin-Operated Bill/Quarter Changer on utility west face (x = +2.02, z = -1.90).
COIN_Z, NFC_Z = -1.90, -2.86
b.box((UX0 - 0.08, 1.29, COIN_Z), (0.16, 0.82, 0.46), m["timber"])
b.box((UX0 - 0.162, 1.34, COIN_Z), (0.015, 0.68, 0.38), m["steel"])     # stainless faceplate
b.box((UX0 - 0.172, 1.46, COIN_Z + 0.10), (0.015, 0.14, 0.12), m["dark"])  # bill acceptor throat
for dz in (COIN_Z - 0.10, COIN_Z + 0.10):
    b.box((UX0 - 0.174, 1.06, dz), (0.02, 0.09, 0.10), m["dark"])       # quarter dispense cups
b.box((UX0 - 0.175, 1.30, COIN_Z), (0.02, 0.05, 0.48), m["trim"])       # anti-pry steel bar

# Modern 2030 Contactless Payment Terminal mounted 0.96 m alongside coin machine (x = +2.03, z = -2.86).
b.box((UX0 - 0.07, 1.33, NFC_Z), (0.14, 0.72, 0.40), m["trim"])
b.box((UX0 - 0.142, 1.40, NFC_Z), (0.015, 0.38, 0.30), m["tin_blue"])   # bright touchscreen
b.box((UX0 - 0.155, 1.10, NFC_Z), (0.035, 0.12, 0.18), m["upvc"])       # angled NFC tap pad
# Retrofitted 2030 surface-mounted EMT steel conduit linking terminal, coin box & ceiling bus.
b.box((UX0 - 0.03, 1.71, (COIN_Z + NFC_Z) / 2), (0.025, 0.025, COIN_Z - NFC_Z), m["galv"])
b.box((UX0 - 0.03, 2.38, NFC_Z), (0.025, 1.34, 0.025), m["galv"])
# Single grouped collider covering both side-by-side payment kiosks on the x = +2.10 wall.
b.hit((UX0 - 0.095, 1.30, (COIN_Z + NFC_Z) / 2), (0.19, 0.86, 1.44))

# --- 8. Practical twin-tube commercial fluorescent ceiling fixtures matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, GF - 0.02, lz), (0.28, 0.04, 1.24), m["upvc"])          # white steel channel
    for dx in (-0.065, 0.065):
        b.box((lx + dx, ly, lz), (0.055, 0.04, 1.18), m["lamp"])       # twin diffuser tubes

b.done(
    "Tolvermill self-service laundromat: 9.0 x 8.0 m late-1970s single-storey CMU and brick "
    "masonry building updated with 2030 contactless payment. Large storefront windows, 0.90 m "
    "recessed entrance (1.52 x 2.38 m) under a 0.74 m cantilevered canopy, blank sign fascia, "
    "low-pitched metal roof with make-up air hood and B-vent boiler flue, four west dryer vents "
    "and 1.44 x 2.34 m rear maintenance entrance. Inside: six east front-load washers, four west "
    "stacked dryers, central folding table, rear-west detergent dispenser, rear-east utility "
    "enclosure with coin changer and contactless terminal, and clear front-west space for a bench "
    "at (-2.60, 0.00, 3.40) facing -z. Zero at floor centre; front to +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 13), ("back", 205, 13)),
)
