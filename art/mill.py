"""The grist mill of the mill village, from reference photographs walaby supplied (made on
the Mac at his word, 2026-12-06; the PC places it on its creek and owns its look).

Run with:  python art/build.py mill
Writes three models to mods/base/models/ and their records to art/data/:

  mill.glb         the mill: four floors of board siding on a full storey of sandstone
                   blocks that stands in the creek, with the race's arched outlets at water
                   level; windows in even rows (five across the long sides); a low metal
                   roof with its gables to the creek and the street; a lower stone wing to
                   the east; on the street side a long tin porch on thin posts, benches and
                   a blank sign board. Inside, walked into through the door: the ground
                   floor with the millstones on their hurst (the bed stone, the tun round
                   the runner, the hopper on its horse), timber posts and girders, and
                   stairs up through the three floors above. The wheel pit on the west
                   side: two stone walls the wheel turns between.
  mill_wheel.glb   the water wheel, 5.2 m across and 1.4 m wide: rims, spokes, buckets,
                   the axle. Its zero is the axle's middle; it turns about its own x.
  mill_stones.glb  the runner stone with its rynd and spindle. Its zero is the middle of
                   the stone's underside; it turns about its own y (up).

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The street is to
the south (+z), the creek to the north (-z). Zero is on the street's level (the ground
floor) in the middle of the frame building's footprint; the stone storey reaches 4.5 m
below it, to the creek bed.

The scene that puts these together, with the wheel and the stones turning, is
mods/base/blocks/mill.tscn. The places below (WHEEL_AT, STONES_AT) are where the scene sets
the two turning models, and tools/mill.gd checks that they agree.

Roles: "siding", "trim", "stone", "stone_dark", "roof", "glass", "timber", "floor", "dark",
"millstone", "iron", "sign", "sign_ink", "bench". Colours are here, with the roles.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "siding": "#9a3b32", "trim": "#e8e4da", "stone": "#bba47c", "stone_dark": "#8a7658",
    "roof": "#c9ccc6", "glass": "#262e34", "timber": "#7a5a3a", "floor": "#8c704e",
    "dark": "#1d1a18", "millstone": "#a19a8e", "iron": "#4a4c4e", "sign": "#efece2",
    "sign_ink": "#2f6b3a", "bench": "#5a4632",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.5 if role in ("glass", "roof", "iron") else 0.9) for role, colour in COLOURS.items()}


# The frame building: 14 x 11, four floors of 3 m on a stone storey 4.5 m deep.
FX, FZ = 14.0, 11.0
W, E, N, S = -FX / 2, FX / 2, -FZ / 2, FZ / 2
FLOOR = 3.0
FLOORS = 3                         # three storeys of board (walaby's reference, Windows 90)
EAVES = FLOOR * FLOORS
BASE = -4.5                       # the creek bed at the stone storey's foot
T = 0.2                           # a frame wall's thickness
STONES_AT = (-4.5, 0.0)           # the millstones' middle (x, z) on the ground floor
HURST = 0.5                       # the hurst's top: the bed stone stands on it
BED = 0.3                         # the bed stone's thickness
RUNNER_Y = HURST + BED + 0.02     # where the runner stone's underside is
WHEEL_AT = (W - 0.3 - 1.0, -1.7, -2.5)       # the wheel's axle, outside the west wall
WHEEL_R = 2.6
DOOR_X = -2.8                     # the main door, in the street side

m = start()
b = Build("mill")

# --- The stone storey: one solid block of sandstone under the whole building, its top the
# --- ground floor. Courses are drawn as a darker band every 0.6 m on the creek side.
SX, SZ = FX + 0.6, FZ + 0.6
b.box((0, (BASE + 0.0) / 2, 0), (SX, -BASE, SZ), m["stone"], solid=True)
for i in range(1, 8):
    y = BASE + 0.6 * i
    b.box((0, y, N - 0.3 - 0.01), (SX + 0.02, 0.05, 0.04), m["stone_dark"])
    b.box((W - 0.3 - 0.01, y, 0), (0.04, 0.05, SZ + 0.02), m["stone_dark"])
b.box((0, 0.12, 0), (SX + 0.1, 0.24, SZ + 0.1), m["stone_dark"])            # the top course, a little proud
# The race's outlets: round arches at water level on the creek side.
for x in (1.5, 4.6):
    b.arch("x", N - 0.3 - 0.03, x, 1.7, BASE, BASE + 1.3, m["dark"], m["stone_dark"], depth=0.1, ring=0.3)
# The wheel pit on the west side: the wheel turns between the stone storey's face and an
# outer stone wall, with 0.2 to 0.3 m to spare either side.
b.box((W - 0.3 - 2.15, (BASE - 0.8) / 2, WHEEL_AT[2]), (0.5, -BASE - 0.8, 6.4), m["stone"], solid=True)
b.box((W - 0.3 - 0.15, WHEEL_AT[1], WHEEL_AT[2]), (0.3, 0.6, 0.6), m["iron"])     # the axle's bearing on the wall

# --- The frame walls, with windows in even rows and the doors on the ground floor.
WIN_W, WIN_H, SILL = 1.0, 1.6, 0.9
LONG = (-5.6, -2.8, 0.0, 2.8, 5.6)
SHORT = (-3.3, 0.0, 3.3)


def gaps_for(face, floor):
    y = floor * FLOOR
    if face == "S" and floor == 0:
        return [(DOOR_X, 1.6, y, y + 2.4), (2.8, 1.2, y, y + 2.2)] + [(x, WIN_W, y + SILL, y + SILL + WIN_H) for x in (-5.6, 0.0, 5.6)]
    if face == "S" and floor == 1:
        return []                                                       # the sign board is here
    across = LONG if face in ("N", "S") else SHORT
    return [(x, WIN_W, y + SILL, y + SILL + WIN_H) for x in across]


def window(face, at, mid, sill):
    """A six-over-six window: the pane, its white frame, two muntins up and three across;
    something solid in the gap so nobody falls out."""
    out = 0.12
    if face in ("N", "S"):
        z = at + (out if face == "S" else -out)
        b.box((mid, sill + WIN_H / 2, at), (WIN_W, WIN_H, 0.04), m["glass"])
        b.hit((mid, sill + WIN_H / 2, at), (WIN_W, WIN_H, 0.1))
        for dy in (-WIN_H / 2, WIN_H / 2):
            b.box((mid, sill + WIN_H / 2 + dy, z), (WIN_W + 0.2, 0.1, 0.06), m["trim"])
        for dx in (-WIN_W / 2, WIN_W / 2):
            b.box((mid + dx, sill + WIN_H / 2, z), (0.1, WIN_H + 0.2, 0.06), m["trim"])
        for dx in (-WIN_W / 6, WIN_W / 6):
            b.box((mid + dx, sill + WIN_H / 2, z - (0.01 if face == "S" else -0.01)), (0.03, WIN_H, 0.03), m["trim"])
        for k in (1, 2, 3):
            b.box((mid, sill + WIN_H * k / 4, z - (0.01 if face == "S" else -0.01)), (WIN_W, 0.03 if k != 2 else 0.06, 0.03), m["trim"])
    else:
        x = at + (out if face == "E" else -out)
        b.box((at, sill + WIN_H / 2, mid), (0.04, WIN_H, WIN_W), m["glass"])
        b.hit((at, sill + WIN_H / 2, mid), (0.1, WIN_H, WIN_W))
        for dy in (-WIN_H / 2, WIN_H / 2):
            b.box((x, sill + WIN_H / 2 + dy, mid), (0.06, 0.1, WIN_W + 0.2), m["trim"])
        for dz in (-WIN_W / 2, WIN_W / 2):
            b.box((x, sill + WIN_H / 2, mid + dz), (0.06, WIN_H + 0.2, 0.1), m["trim"])
        for dz in (-WIN_W / 6, WIN_W / 6):
            b.box((x, sill + WIN_H / 2, mid + dz), (0.03, WIN_H, 0.03), m["trim"])
        for k in (1, 2, 3):
            b.box((x, sill + WIN_H * k / 4, mid), (0.03, 0.03 if k != 2 else 0.06, WIN_W), m["trim"])


for floor in range(FLOORS):
    y0, y1 = floor * FLOOR, (floor + 1) * FLOOR
    for face, along, at, a, c in (("N", "x", N + T / 2, W, E), ("S", "x", S - T / 2, W, E),
                                  ("W", "z", W + T / 2, N + T, S - T), ("E", "z", E - T / 2, N + T, S - T)):
        gaps = gaps_for(face, floor)
        b.wall(along, at, a, c, y1, m["siding"], gaps=gaps, thick=T, bottom=y0)
        for mid, width, sill, head in gaps:
            if head - sill < 2.0:
                window(face, at, mid, sill)
# Battens up the siding between the window columns, and white corner boards.
for x in (-4.2, -1.4, 1.4, 4.2):
    for z in (N - 0.02, S + 0.02):
        b.box((x, EAVES / 2, z), (0.08, EAVES, 0.04), m["siding"])
for z in (-1.65, 1.65, -4.4, 4.4):
    for x in (W - 0.02, E + 0.02):
        b.box((x, EAVES / 2, z), (0.04, EAVES, 0.08), m["siding"])
for x in (W, E):
    for z in (N, S):
        b.box((x, EAVES / 2, z), (0.16, EAVES, 0.16), m["trim"])
# The doors' frames.
for x, width, head in ((DOOR_X, 1.6, 2.4), (2.8, 1.2, 2.2)):
    b.box((x, head + 0.06, S + 0.06), (width + 0.24, 0.12, 0.08), m["trim"])
    for dx in (-width / 2 - 0.06, width / 2 + 0.06):
        b.box((x + dx, head / 2, S + 0.06), (0.12, head, 0.08), m["trim"])

# --- The roof: low, metal, its gables to the creek and to the street, a little overhang.
b.gable((0, EAVES, 0), (FX + 0.8, FZ + 0.8), 1.9, m["roof"], ridge="z", ends=m["siding"])
b.box((0, EAVES - 0.02, 0), (FX - 2 * T, 0.04, FZ - 2 * T), m["floor"])            # the top floor's ceiling

# --- The sign board on the street side, over the porch (left blank: no real name).
b.box((0, 4.75, S + 0.08), (11.2, 1.5, 0.08), m["sign"])
for dy in (-0.62, 0.62):
    b.box((0, 4.75 + dy, S + 0.13), (10.8, 0.05, 0.02), m["sign_ink"])

# --- The porch: a long tin roof on thin posts the length of the street side, benches.
PZ = S + 3.5
b.beam((W - 0.3, 3.45, S + 0.1), (W - 0.3, 3.0, PZ + 0.2), 0.1, 0.1, m["trim"])
b.seen.prism((0, -(S + PZ) / 2, 3.2, FX + 0.6, PZ - S + 0.3), (0, -(S + PZ) / 2, 3.32, FX + 0.6, PZ - S + 0.3), m["roof"])
b.solid.prism((0, -(S + PZ) / 2, 3.2, FX + 0.6, PZ - S + 0.3), (0, -(S + PZ) / 2, 3.32, FX + 0.6, PZ - S + 0.3), m["stone"])
for i in range(7):
    x = -6.9 + 2.3 * i
    b.box((x, 1.6, PZ - 0.1), (0.12, 3.2, 0.12), m["trim"], solid=True)
b.box((0, 3.1, PZ - 0.1), (FX + 0.4, 0.18, 0.14), m["trim"])
b.box((0, 0.06, (S + PZ) / 2), (FX + 0.4, 0.12, PZ - S), m["timber"])       # the porch's boards
for x in (0.0, 5.6):
    b.box((x, 0.45, S + 0.45), (1.6, 0.06, 0.4), m["bench"], solid=True)
    for dx in (-0.7, 0.7):
        b.box((x + dx, 0.22, S + 0.45), (0.06, 0.44, 0.36), m["bench"])
    b.box((x, 0.75, S + 0.27), (1.6, 0.3, 0.04), m["bench"])

# --- The motor tower to the east, on the shore at the dam's end (walaby's reference,
# Windows 90: "the first floor ... is right on the shore and that's where the motor is"): a
# tower of squared blocks from the creek bed to the board storeys' eaves, its ground floor
# level with the mill's, a low pale metal roof; at the creek side the turbine's outlet arch
# at the water, and over it the intake from the pool. MOTOR_AT is the middle of its ground
# floor, which the set's check reads (tools/mill_place.gd).
WX0, WX1, WZ0, WZ1, WH = E + 0.3, E + 4.2, N - 0.3, 1.5, EAVES
MOTOR_AT = ((WX0 + WX1) / 2, 0.0, (WZ0 + WZ1) / 2)
b.box(((WX0 + WX1) / 2, (BASE + WH) / 2, (WZ0 + WZ1) / 2), (WX1 - WX0, WH - BASE, WZ1 - WZ0), m["stone"], solid=True)
b.box(((WX0 + WX1) / 2, WH + 0.06, (WZ0 + WZ1) / 2), (WX1 - WX0 + 0.3, 0.12, WZ1 - WZ0 + 0.3), m["stone_dark"])
b.gable(((WX0 + WX1) / 2, WH + 0.12, (WZ0 + WZ1) / 2), (WX1 - WX0 + 0.6, WZ1 - WZ0 + 0.6), 1.1, m["roof"], ridge="z", ends=m["stone"])
# The block face: a course line every 0.45 m on the three faces that show, and the joints
# between blocks staggered course by course on the creek face.
for i in range(1, int((WH - BASE) / 0.45)):
    y = BASE + 0.45 * i
    b.box(((WX0 + WX1) / 2, y, WZ0 - 0.01), (WX1 - WX0 + 0.02, 0.04, 0.03), m["stone_dark"])
    b.box((WX1 + 0.01, y, (WZ0 + WZ1) / 2), (0.03, 0.04, WZ1 - WZ0 + 0.02), m["stone_dark"])
    b.box(((WX0 + WX1) / 2, y, WZ1 + 0.01), (WX1 - WX0 + 0.02, 0.04, 0.03), m["stone_dark"])
    for k in range(3):
        x = WX0 + 0.5 + (0.45 if i % 2 else 0.0) + 1.0 * k
        if x < WX1 - 0.2:
            b.box((x, y + 0.225, WZ0 - 0.01), (0.04, 0.45, 0.03), m["stone_dark"])
b.arch("x", WZ0 - 0.03, (WX0 + WX1) / 2, 1.5, BASE, BASE + 1.1, m["dark"], m["stone_dark"], depth=0.1, ring=0.3)
b.box(((WX0 + WX1) / 2, BASE + 2.6, WZ0 - 0.15), (2.2, 1.2, 0.3), m["iron"])          # the intake's gate
for k in range(FLOORS):
    for x in (WX0 + 1.0, WX1 - 1.0):
        b.box((x, FLOOR * k + 1.6, WZ0 - 0.03), (0.8, 1.2, 0.08), m["dark"])
    b.box((WX1 + 0.03, FLOOR * k + 1.6, (WZ0 + WZ1) / 2), (0.08, 1.2, 0.9), m["dark"])

# --- Inside. The ground floor's boards (the stone block under them is solid).
b.box((0, 0.02, 0), (FX - 2 * T, 0.04, FZ - 2 * T), m["floor"])
# The upper floors, each with a hole over the stair that comes up to it. Two stair lanes on
# the north side: lane A (z -5.25 to -4.05) rises to the east, lane B (z -3.95 to -2.75) to
# the west; the floors 1 and 3 are reached by lane A, 2 by lane B.
LANE_A, LANE_B = (-5.25, -4.05), (-3.95, -2.75)
SX0, SX1 = -1.0, 3.2                                       # the stairs' run, in x
IN_W, IN_E, IN_N, IN_S = W + T, E - T, N + T, S - T


def floor_slab(y, hole):
    """A floor 0.2 thick whose top is at y, with a rectangular hole (x0, x1, z0, z1)."""
    hx0, hx1, hz0, hz1 = hole
    for x0, x1, z0, z1 in ((IN_W, IN_E, hz1, IN_S), (IN_W, IN_E, IN_N, hz0), (IN_W, hx0, hz0, hz1), (hx1, IN_E, hz0, hz1)):
        if x1 - x0 > 0.01 and z1 - z0 > 0.01:
            b.box(((x0 + x1) / 2, y - 0.1, (z0 + z1) / 2), (x1 - x0, 0.2, z1 - z0), m["floor"], solid=True)


def stair(y, lane, east):
    """Fifteen steps of 0.2 up the lane, to the east or the west, and one solid ramp under
    them that a body walks up."""
    z0, z1 = lane
    zc, wide = (z0 + z1) / 2, z1 - z0
    n = 15
    for i in range(n):
        f = (i + 0.5) / n
        x = SX0 + (SX1 - SX0) * f if east else SX1 - (SX1 - SX0) * f
        b.box((x, y + 0.2 * (i + 1) - 0.05, zc), ((SX1 - SX0) / n + 0.02, 0.1, wide), m["timber"])
    lo, hi = (SX0, SX1) if east else (SX1, SX0)
    b.beam((lo, y, zc), (hi, y + FLOOR, zc), wide, 0.12, m["timber"], solid=True, seen=False)
    for zz in (z0 + 0.03, z1 - 0.03):
        b.beam((lo, y + 0.05, zz), (hi, y + FLOOR + 0.05, zz), 0.06, 0.25, m["timber"])     # the strings


for k in range(1, FLOORS):
    lane = LANE_A if k % 2 == 1 else LANE_B
    floor_slab(k * FLOOR, (SX0, SX1, lane[0], lane[1]))
    stair((k - 1) * FLOOR, lane, east=(k % 2 == 1))
# Timber posts on every floor and the girders they carry.
for k in range(FLOORS):
    y0 = k * FLOOR
    for x in (-2.4, 2.4):
        for z in (-1.8, 1.8):
            b.box((x, y0 + FLOOR / 2, z), (0.3, FLOOR, 0.3), m["timber"], solid=True)
    for z in (-1.8, 1.8):
        b.box((0, y0 + FLOOR - 0.38, z), (FX - 2 * T, 0.36, 0.3), m["timber"])
# The millstones' hurst (the frame they stand on), the bed stone, the tun round the runner,
# and the hopper on its horse above it. The runner itself is mill_stones.glb.
hx, hz = STONES_AT
b.box((hx, HURST / 2, hz), (2.6, HURST, 2.6), m["timber"], solid=True)
b.seen.lathe(bl((hx, 0, hz))[:2], [(HURST, 0.62), (HURST + BED, 0.62)], 16, m["millstone"])
for i in range(8):
    a = math.tau * i / 8
    b.box((hx + math.cos(a) * 0.78, HURST + 0.2, hz + math.sin(a) * 0.78), (0.34, 0.4, 0.34), m["timber"], solid=True)
# (the tun is kept low, below the runner's top, so the runner is seen turning)
b.seen.prism((hx, -hz, 1.5, 0.2, 0.2), (hx, -hz, 2.1, 0.9, 0.9), m["timber"])    # the hopper
for dx in (-0.55, 0.55):
    for dz in (-0.55, 0.55):
        b.box((hx + dx, HURST + 0.6 + 0.7, hz + dz), (0.08, 1.4, 0.08), m["timber"])   # the horse's legs
b.box((hx + 0.6, 0.9, hz + 1.0), (0.3, 0.9, 0.3), m["timber"])             # a meal spout's box
b.box((hx + 0.6, 0.35, hz + 1.5), (0.5, 0.6, 0.5), m["bench"])               # a sack under it

b.done("The grist mill: four floors of board siding 14 x 12 x 11 m on a sandstone storey reaching 4.5 m below the street, a stone wing, a porch. "
       "Walk-in ground floor with the millstones; stairs to three floors above. Zero on the street level at the middle of the frame building. "
       "Solid shape: 'solid-colonly'. Made from reference photographs walaby supplied.",
       shots=(("front", 25, 10), ("back", 205, 10)), middle=bl((1.5, 3.0, 0.0)))


# --- The water wheel. Zero at the axle; it turns about x.
m = start()
w = Build("mill_wheel", solid_name=None)
HALF = 0.7
R_IN = 2.05
for side in (-HALF, HALF):
    n = 20
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        w.beam((side, math.sin(a0) * (WHEEL_R - 0.12), math.cos(a0) * (WHEEL_R - 0.12)),
               (side, math.sin(a1) * (WHEEL_R - 0.12), math.cos(a1) * (WHEEL_R - 0.12)), 0.12, 0.24, m["timber"])
        w.beam((side, math.sin(a0) * R_IN, math.cos(a0) * R_IN), (side, math.sin(a1) * R_IN, math.cos(a1) * R_IN), 0.1, 0.14, m["timber"])
    for i in range(8):
        a = math.tau * (i + (0.5 if side > 0 else 0)) / 8
        w.beam((side, math.sin(a) * 0.3, math.cos(a) * 0.3), (side, math.sin(a) * (WHEEL_R - 0.2), math.cos(a) * (WHEEL_R - 0.2)), 0.12, 0.16, m["timber"])
for i in range(24):
    a = math.tau * i / 24
    w.beam((0, math.sin(a) * R_IN, math.cos(a) * R_IN), (0, math.sin(a + 0.12) * WHEEL_R, math.cos(a + 0.12) * WHEEL_R), 2 * HALF, 0.06, m["timber"])
w.box((0.3, 0, 0), (2.0, 0.32, 0.32), m["iron"])                           # the axle, reaching to the wall's bearing
w.box((0, 0, 0), (2 * HALF + 0.2, 0.7, 0.7), m["timber"])                   # the hub
w.done("The mill's water wheel: 5.2 m across, 1.4 m wide, 20-sided rims, 16 spokes, 24 buckets. Zero at the axle; it turns about its own x. No solid shape: it turns.",
       shots=(("front", 90, 8), ("back", 30, 15)), middle=(0, 0, 0))


# --- The runner stone. Zero at the middle of its underside; it turns about y.
m = start()
r = Build("mill_stones", solid_name=None)
r.seen.lathe((0, 0), [(0.0, 0.6), (0.24, 0.6), (0.28, 0.5)], 16, m["millstone"])
r.seen.lathe((0, 0), [(0.28, 0.12), (0.30, 0.12)], 8, m["dark"])           # the eye
r.box((0, 0.31, 0), (0.6, 0.06, 0.08), m["iron"])                           # the rynd across the eye
r.box((0, 0.7, 0), (0.07, 0.8, 0.07), m["iron"])                            # the spindle up to the hopper's shoe
r.box((0.52, 0.14, 0), (0.12, 0.2, 0.2), m["stone_dark"])                   # a lifting notch, so the turning shows
r.done("The mill's runner stone, 1.2 m across, with its rynd and spindle. Zero at the middle of its underside; it turns about its own y.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=(0, 0, 0.3))
