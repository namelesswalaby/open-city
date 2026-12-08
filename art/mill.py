"""The grist mill of the mill village, from reference photographs walaby supplied (made on
the Mac at his word, 2026-12-06; the PC places it on its creek and owns its look).

Run with:  python art/build.py mill
Writes three models to mods/base/models/ and their records to art/data/:

  mill.glb         the mill: four floors of board siding on a full storey of sandstone
                   blocks that stands in the creek, with the race's arched outlets at water
                   level; windows in even rows (five across the long sides); a low metal
                   roof with its gables to the creek and the street; a lower stone wing to
                   the east; on the street side a long tin porch on thin posts, benches and
                   a blank sign board; from the reference (Windows 92) the porch raised
                   0.3 m with ramps (two at the front, and inside each door), a timber deck
                   off its west end and a railed boardwalk out over the tailrace to the
                   bank, old millstones set about the yard as garden stones. Inside, walked into through the door: the ground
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

# (Item 269: the stone and concrete were a flat yellow and cream in walaby's photos; greyer, as the covered bridge's.)
COLOURS = {
    "siding": "#9a3b32", "trim": "#e8e4da", "stone": "#8c8170", "stone_dark": "#6c6354",
    "roof": "#c9ccc6", "glass": "#262e34", "timber": "#7a5a3a", "floor": "#8c704e",
    "dark": "#1d1a18", "millstone": "#a19a8e", "iron": "#4a4c4e", "sign": "#efece2",
    "sign_ink": "#2f6b3a", "bench": "#5a4632", "motor": "#3e5b4b",
    # The motor room's windows (P58): their own role, so the block scene lights every one of them
    # at night with the room's electric lamp (a NightGlass with share 1), not some, as the mill's.
    "glass_motor": "#262e34",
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
# Item 69, the works the drive turns (core/blocks/mill_drive.gd), placed in mods/base/blocks/mill.tscn
# and the set (mods/base/sets/mill_falls.tscn) by these numbers, checked by tools/mill_place.gd:
SHAFT_AT = (-6.1, -2.2, -2.5)     # the upright shaft: x, its foot's y (in the stone storey, by the wheel's axle), z
BELT_Y = 1.28                     # the belt's middle over the ground floor, round the shaft and the runner's spindle
BELT_R = 0.48                     # the shaft's pulley; the spindle's is 0.12 (30 rpm to 120)
GATE = (1.2, 1.0, 1.8, 2.4)       # the sluice gate: width, height, its stem's length, the crest over the leaf's foot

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
    if face == "E" and floor == 0:                                      # the door into the motor tower (item 67)
        return [(-2.2, 1.2, y, y + 2.2), (3.3, WIN_W, y + SILL, y + SILL + WIN_H)]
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
PY = 0.3                           # the porch deck's top over the street (walaby's reference: ramps up to it)
b.beam((W - 0.3, 3.45, S + 0.1), (W - 0.3, 3.0, PZ + 0.2), 0.1, 0.1, m["trim"])
b.seen.prism((0, -(S + PZ) / 2, 3.2, FX + 0.6, PZ - S + 0.3), (0, -(S + PZ) / 2, 3.32, FX + 0.6, PZ - S + 0.3), m["roof"])
b.solid.prism((0, -(S + PZ) / 2, 3.2, FX + 0.6, PZ - S + 0.3), (0, -(S + PZ) / 2, 3.32, FX + 0.6, PZ - S + 0.3), m["stone"])
for i in range(7):
    x = -6.9 + 2.3 * i
    b.box((x, 1.6, PZ - 0.1), (0.12, 3.2, 0.12), m["trim"], solid=True)
b.box((0, 3.1, PZ - 0.1), (FX + 0.4, 0.18, 0.14), m["trim"])
b.box((0, PY / 2, (S + PZ) / 2), (FX + 0.4, PY, PZ - S), m["timber"], solid=True)   # the porch's deck, raised (reference)
for k in range(1, 12):
    b.box((-FX / 2 - 0.2 + 1.2 * k, PY + 0.003, (S + PZ) / 2), (0.02, 0.006, PZ - S), m["dark"])     # board joints
for x in (0.0, 5.6):
    b.box((x, PY + 0.45, S + 0.45), (1.6, 0.06, 0.4), m["bench"], solid=True)
    for dx in (-0.7, 0.7):
        b.box((x + dx, PY + 0.22, S + 0.45), (0.06, 0.44, 0.36), m["bench"])
    b.box((x, PY + 0.75, S + 0.27), (1.6, 0.3, 0.04), m["bench"])

# --- From walaby's reference photographs (Windows 92): shapes and colours only, nothing named
# --- or lettered. The porch's ramps, old millstones set about as garden stones, a timber deck
# --- and a boardwalk with rails out over the tailrace to the creek's bank. The places are in
# --- this model's frame and are read by tools/mill_place.gd (RAMP_FRONT, RAMP_FRONT2, DECK,
# --- WALK, WALK_END, UPRIGHT_STONES).
RAMP_LONG = 2.6                    # every ramp's run: 0.3 m over 2.6 m, under 7 degrees
RAMP_FRONT = (-3.45, 1.6)          # the front ramp's middle x and width: between two porch posts, by the main door
RAMP_FRONT2 = (3.45, 1.6)          # the second, between the next two posts east of the door (the porch's east end
                                   # runs onto the bridge approach's slope, so no ramp there)


def ramp(p0, p1, width, along):
    """A solid timber ramp whose top runs from p0 (x, y, z) to p1, `width` across; drawn
    as boards with a dark joint every 0.3 m and an edge board each side."""
    h = 0.16
    b.beam((p0[0], p0[1] - h / 2, p0[2]), (p1[0], p1[1] - h / 2, p1[2]), width, h, m["timber"], solid=True)
    run = math.dist((p0[0], p0[2]), (p1[0], p1[2]))
    for i in range(1, int(run / 0.3)):
        f = i * 0.3 / run
        c = tuple(p0[k] + (p1[k] - p0[k]) * f for k in range(3))
        size = (width, 0.006, 0.02) if along == "z" else (0.02, 0.006, width)
        b.box((c[0], c[1] + 0.004, c[2]), size, m["dark"])
    for side in (-1, 1):
        off = (side * (width / 2 + 0.04), 0.05, 0) if along == "z" else (0, 0.05, side * (width / 2 + 0.04))
        b.beam(tuple(p0[k] + off[k] for k in range(3)), tuple(p1[k] + off[k] for k in range(3)), 0.08, 0.12, m["trim"])


# The porch's two ramps down to the yard, and one inside each door down to the ground floor.
fx, fw = RAMP_FRONT
ramp((fx, PY, PZ - 0.05), (fx, 0.0, PZ + RAMP_LONG), fw, "z")
fx2, fw2 = RAMP_FRONT2
ramp((fx2, PY, PZ - 0.05), (fx2, 0.0, PZ + RAMP_LONG), fw2, "z")
for x, width in ((DOOR_X, 1.7), (2.8, 1.3)):
    ramp((x, PY, S + 0.12), (x, 0.04, S - T - RAMP_LONG), width, "z")

# The deck off the porch's west end, over the wheel pit's tail, and the boardwalk from it out
# over the tailrace to a landing on the creek's bank; rails (solid) all round but where the
# deck meets the porch and the boardwalk.
DECK = (-13.3, -FX / 2 - 0.2, 2.0, PZ)                 # x0, x1, z0, z1
WALK = (-13.3, -11.3, -9.0, 2.0)                       # the boardwalk
WALK_END = (-14.3, -10.3, -11.5, -9.0)                 # its landing
RAIL_H = 1.05


def boards(rect, y):
    x0, x1, z0, z1 = rect
    b.box(((x0 + x1) / 2, y - 0.09, (z0 + z1) / 2), (x1 - x0, 0.18, z1 - z0), m["timber"], solid=True)
    long_x = (x1 - x0) > (z1 - z0)
    n = int(((x1 - x0) if not long_x else (z1 - z0)) / 0.25)
    for i in range(1, n):
        if long_x:
            b.box(((x0 + x1) / 2, y + 0.003, z0 + 0.25 * i), (x1 - x0, 0.006, 0.02), m["dark"])
        else:
            b.box((x0 + 0.25 * i, y + 0.003, (z0 + z1) / 2), (0.02, 0.006, z1 - z0), m["dark"])
    for x in (x0 + 0.15, x1 - 0.15):
        z = z0 + 0.15
        while z < z1:
            b.box((x, (y - 0.18 - 4.5) / 2, z), (0.2, y - 0.18 + 4.5, 0.2), m["timber"])   # posts down to the bed
            z += 2.0


def rail(a, b2):
    """A rail from a (x, z) to b2 at the deck's level: posts every 1.5 m, a top rail and a mid
    one; solid to the top rail's height, so nobody walks off."""
    y = PY
    run = math.dist(a, b2)
    n = max(1, int(run / 1.5))
    for i in range(n + 1):
        f = i / n
        x, z = a[0] + (b2[0] - a[0]) * f, a[1] + (b2[1] - a[1]) * f
        b.box((x, y + RAIL_H / 2, z), (0.1, RAIL_H, 0.1), m["timber"])
    for h in (RAIL_H, RAIL_H * 0.5):
        b.beam((a[0], y + h, a[1]), (b2[0], y + h, b2[1]), 0.08, 0.06, m["trim"] if h == RAIL_H else m["timber"])
    b.beam((a[0], y + RAIL_H / 2, a[1]), (b2[0], y + RAIL_H / 2, b2[1]), 0.1, RAIL_H, m["timber"], solid=True, seen=False)


boards(DECK, PY)
boards(WALK, PY)
boards(WALK_END, PY)
dx0, dx1, dz0, dz1 = DECK
wx0, wx1, wz0, wz1 = WALK
ex0, ex1, ez0, ez1 = WALK_END
rail((dx0, dz1), (dx1, dz1))                   # the deck's street side
rail((dx0, dz0), (dx0, dz1))                   # its west side
rail((wx1, dz0), (dx1, dz0))                   # its creek side, past the boardwalk
rail((wx0, wz0), (wx0, wz1))                   # the boardwalk's two sides
rail((wx1, wz0), (wx1, wz1))
rail((ex0, ez0), (ex1, ez0))                   # the landing's three
rail((ex0, ez0), (ex0, ez1))
rail((ex1, ez0), (ex1, ez1))
rail((ex0, ez1), (wx0, ez1))
rail((wx1, ez1), (ex1, ez1))
b.box((-FX / 2 - 0.2 + 0.05, PY / 2, 3.75), (0.1, PY, 3.5), m["timber"])         # the deck meets the stone storey


# Old millstones set about the yard as garden stones: two stood on edge against the porch,
# three laid flat in a bed of dark earth with low green planting, two stacked by the east ramp.
MILLSTONE = "#9d968a"
m["old_stone"] = oc.mat("old_stone", MILLSTONE, rough=0.95)
m["earth"] = oc.mat("earth", "#4a3b2c", rough=1.0)
m["leaf"] = oc.mat("leaf", "#4f6b3a", rough=0.9)
UPRIGHT_STONES = ((-5.6, PZ + 0.35), (5.2, PZ + 0.35))


def stone_flat(x, z, r, y=0.0, thick=0.22):
    b.seen.lathe(bl((x, y, z))[:2], [(y, r), (y + thick, r), (y + thick + 0.02, r - 0.05)], 18, m["old_stone"], turn=3.0)
    b.seen.lathe(bl((x, y, z))[:2], [(y + thick + 0.021, r * 0.2), (y + thick + 0.025, r * 0.2)], 8, m["dark"])     # the eye
    for k in range(6):                                                                                             # furrows
        a = math.tau * k / 6
        b.beam((x + math.cos(a) * r * 0.25, y + thick + 0.025, z + math.sin(a) * r * 0.25),
               (x + math.cos(a + 0.5) * r * 0.9, y + thick + 0.025, z + math.sin(a + 0.5) * r * 0.9), 0.04, 0.006, m["stone_dark"])


def stone_upright(x, z, r, thick=0.24):
    """On edge, its faces to the yard (along z), leaning a little back on the porch."""
    ring = [(r * math.cos(math.tau * k / 18), r + r * math.sin(math.tau * k / 18)) for k in range(18)]
    b.extrude([(x, z - thick / 2), (x, z + thick / 2)], ring, m["old_stone"])
    b.box((x, r, z + thick / 2 + 0.006), (r * 0.36, r * 0.36, 0.01), m["dark"])                                  # the eye
    b.hit((x, r * 0.9, z), (r * 1.6, r * 1.8, thick))


for x, z in UPRIGHT_STONES:
    stone_upright(x, z, 0.62)
b.box((-6.6, 0.03, 13.2), (3.6, 0.06, 4.2), m["earth"])                                 # the bed
for x, z, r in ((-7.4, 12.3, 0.55), (-5.8, 13.4, 0.6), (-7.0, 14.5, 0.5)):
    stone_flat(x, z, r, y=0.0, thick=0.1)
for x, z, h in ((-8.0, 11.5, 0.5), (-5.2, 11.6, 0.4), (-5.3, 14.9, 0.55), (-8.1, 14.6, 0.45), (-6.4, 15.0, 0.35)):
    b.box((x, h / 2 + 0.05, z), (0.7, h, 0.6), m["leaf"])                              # low planting
stone_flat(7.9, 12.0, 0.6, y=0.0)
stone_flat(7.9, 12.0, 0.55, y=0.24)
b.hit((7.9, 0.25, 12.0), (1.1, 0.5, 1.1))


# --- The motor tower to the east, on the shore at the dam's end (walaby's reference,
# Windows 90: "the first floor ... is right on the shore and that's where the motor is"): a
# tower of squared blocks from the creek bed to the board storeys' eaves, its ground floor
# level with the mill's, a low pale metal roof; at the creek side the turbine's outlet arch
# at the water, and over it the intake from the pool. MOTOR_AT is the middle of its ground
# floor, which the set's check reads (tools/mill_place.gd).
WX0, WX1, WZ0, WZ1, WH = E + 0.3, E + 4.2, N - 0.3, 1.5, EAVES
MOTOR_AT = ((WX0 + WX1) / 2, 0.0, (WZ0 + WZ1) / 2)
# Solid below the ground floor and above the motor room; the motor room itself, the tower's
# first floor on the shore (item 67), is walked into through a door in the mill's east wall.
MROOM = FLOOR                      # the motor room's height, the mill's ground storey
MW = 0.35                          # its walls' thickness
MDOOR_Z, MDOOR_W, MDOOR_H = -2.2, 1.2, 2.2      # the door from the mill (in both walls)
b.box(((WX0 + WX1) / 2, BASE / 2, (WZ0 + WZ1) / 2), (WX1 - WX0, -BASE, WZ1 - WZ0), m["stone"], solid=True)
b.box(((WX0 + WX1) / 2, (MROOM + WH) / 2, (WZ0 + WZ1) / 2), (WX1 - WX0, WH - MROOM, WZ1 - WZ0), m["stone"], solid=True)
b.wall("z", E + MW / 2, WZ0, WZ1, MROOM, m["stone"], gaps=[(MDOOR_Z, MDOOR_W, 0.0, MDOOR_H)], thick=MW)    # the west wall, against the mill
b.wall("z", WX1 - MW / 2, WZ0, WZ1, MROOM, m["stone"], thick=MW)
b.wall("x", WZ0 + MW / 2, E, WX1, MROOM, m["stone"], thick=MW)
b.wall("x", WZ1 - MW / 2, E, WX1, MROOM, m["stone"], thick=MW)
b.box(((E + WX1) / 2, 0.02, (WZ0 + WZ1) / 2), (WX1 - E - 2 * MW, 0.04, WZ1 - WZ0 - 2 * MW), m["floor"])
b.box((E + 0.15, MDOOR_H + 0.06, MDOOR_Z), (0.5, 0.12, MDOOR_W + 0.24), m["trim"])       # the door's lintel
# The motor (walaby's reference: "that's where the motor is"): the turbine's generator, a
# drum painted machine green on an iron plinth, its shaft going down through the floor to the
# turbine in the outlet below, a handwheel on the governor, and the switchboard on the far wall
# with its dials and a knife switch. MOTOR_AT stays the room's middle; GEN_AT is the drum's.
GEN_AT = ((WX0 + WX1) / 2 + 0.2, (WZ0 + WZ1) / 2 - 0.9)
gx, gz = GEN_AT
b.box((gx, 0.15, gz), (1.9, 0.3, 1.9), m["iron"], solid=True)                            # the plinth
b.seen.lathe(bl((gx, 0, gz))[:2], [(0.3, 0.72), (0.38, 0.8), (1.25, 0.8), (1.35, 0.72), (1.45, 0.5), (1.75, 0.5), (1.85, 0.2), (2.2, 0.2)], 16, m["motor"])
b.hit((gx, 1.1, gz), (1.6, 2.2, 1.6))
for i in range(8):                                                                         # its cooling ribs
    a = math.tau * i / 8
    b.box((gx + math.cos(a) * 0.82, 0.82, gz + math.sin(a) * 0.82), (0.08, 0.8, 0.08), m["iron"])
b.seen.lathe(bl((gx, 0, gz))[:2], [(2.2, 0.06), (2.6, 0.06)], 8, m["iron"])               # the shaft's top
b.box((gx + 1.15, 0.6, gz + 0.9), (0.45, 1.2, 0.45), m["iron"], solid=True)               # the governor's column
b.seen.lathe(bl((gx + 1.15, 0, gz + 0.9))[:2], [(1.2, 0.3), (1.26, 0.3)], 12, m["iron"])   # its handwheel
b.box((WX1 - MW - 0.15, 1.3, (WZ0 + WZ1) / 2 + 1.6), (0.3, 1.9, 1.6), m["motor"], solid=True)    # the switchboard
for k, dz in enumerate((-0.45, 0.0, 0.45)):
    b.seen.lathe(bl((WX1 - MW - 0.31, 0, (WZ0 + WZ1) / 2 + 1.6 + dz))[:2], [(1.7, 0.13), (1.72, 0.13)], 12, m["trim"])   # its dials (lathe is upright: a flat disc seen from above and the side)
b.box((WX1 - MW - 0.33, 1.05, (WZ0 + WZ1) / 2 + 1.6), (0.06, 0.35, 0.5), m["dark"])     # the knife switch's slate
b.box((WX1 - MW - 0.40, 1.05, (WZ0 + WZ1) / 2 + 1.6), (0.12, 0.05, 0.3), m["iron"])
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
    pane = m["glass_motor"] if k == 0 else m["dark"]          # the motor room's (the first floor) are glass, lit
    for x in (WX0 + 1.0, WX1 - 1.0):
        b.box((x, FLOOR * k + 1.6, WZ0 - 0.03), (0.8, 1.2, 0.08), pane)
    b.box((WX1 + 0.03, FLOOR * k + 1.6, (WZ0 + WZ1) / 2), (0.08, 1.2, 0.9), pane)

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
# (the bed stone is its own model since item 69, mill_stone_bed.glb, so the drive can name it)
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
w.seen.obj.name = "wheel_mesh"      # (not mill_*: only the scene's node carries the drive's name, item 69)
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
r.seen.obj.name = "runner_mesh"
r.seen.lathe((0, 0), [(0.0, 0.6), (0.24, 0.6), (0.28, 0.5)], 16, m["millstone"])
r.seen.lathe((0, 0), [(0.28, 0.12), (0.30, 0.12)], 8, m["dark"])           # the eye
r.box((0, 0.31, 0), (0.6, 0.06, 0.08), m["iron"])                           # the rynd across the eye
r.box((0, 0.7, 0), (0.07, 0.8, 0.07), m["iron"])                            # the spindle up to the hopper's shoe
r.box((0.52, 0.14, 0), (0.12, 0.2, 0.2), m["stone_dark"])                   # a lifting notch, so the turning shows
# The belt's small pulley on the spindle (item 69): the belt from the shaft (mill_belt in the
# scene) runs round it at BELT_Y over the floor, the runner's 120 rpm from the shaft's 30.
PULLEY_Y = BELT_Y - RUNNER_Y
r.seen.lathe((0, 0), [(PULLEY_Y - 0.1, 0.15), (PULLEY_Y - 0.08, 0.15), (PULLEY_Y - 0.08, 0.12), (PULLEY_Y + 0.08, 0.12),
                      (PULLEY_Y + 0.08, 0.15), (PULLEY_Y + 0.1, 0.15)], 12, m["iron"])
r.box((0.1, PULLEY_Y, 0), (0.06, 0.16, 0.04), m["trim"])                     # a white mark on its rim
r.done("The mill's runner stone, 1.2 m across, with its rynd and spindle and the belt's small pulley (r 0.12 m) on the spindle. "
       "Zero at the middle of its underside; it turns about its own y. In the scene it is mill_stone_runner (item 69).",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=(0, 0, 0.3))


# --- Item 69: the rest of the works, each its own model so the drive (core/blocks/mill_drive.gd)
# --- can turn or lift it by its node's name in mods/base/blocks/mill.tscn and the set.
# The bed stone: the fixed one under the runner (mill_stone_bed). Zero at its underside's middle.
m = start()
bs = Build("mill_stone_bed", solid_name=None)
bs.seen.obj.name = "bed_mesh"
bs.seen.lathe((0, 0), [(0.0, 0.62), (BED - 0.02, 0.62), (BED, 0.58)], 16, m["millstone"])
bs.seen.lathe((0, 0), [(BED + 0.001, 0.1), (BED + 0.004, 0.1)], 8, m["dark"])      # the eye the spindle comes up through
for k in range(8):                                                                    # its dressed furrows, seen past the runner
    a = math.tau * k / 8
    bs.beam((math.cos(a) * 0.15, BED + 0.003, math.sin(a) * 0.15), (math.cos(a + 0.6) * 0.6, BED + 0.003, math.sin(a + 0.6) * 0.6),
            0.05, 0.006, m["stone_dark"])
bs.done("The mill's bed stone, 1.24 m across and 0.3 thick: the fixed stone under the runner, on the hurst. Zero at its underside's middle. "
        "In the scene it is mill_stone_bed (item 69); it does not move.", shots=(("front", 30, 30), ("back", 210, 30)), middle=(0, 0.15, 0))

# The upright shaft (mill_shaft): from the pit gear below the floor, where the wheel's axle meets
# it inside the stone storey, up through the ground floor to a bearing under the floor above; the
# belt's big pulley on it at BELT_Y. Zero at its foot on its axis; it turns about its own y.
m = start()
sh = Build("mill_shaft", solid_name=None)
sh.seen.obj.name = "shaft_mesh"     # (not mill_*: the drive would turn it twice)
FOOT = SHAFT_AT[1]                                                      # the shaft's foot (game y), its zero
top = FLOOR - 0.2 - FOOT                                                # to the underside of the floor above
sh.seen.lathe((0, 0), [(0.0, 0.14), (top, 0.14)], 8, m["timber"])   # eight-sided, so its turning shows
for y in (0.15 - FOOT, top - 0.15):                                      # iron bands at the floor and at the top
    sh.seen.lathe((0, 0), [(y - 0.06, 0.16), (y + 0.06, 0.16)], 8, m["iron"])
sh.seen.lathe((0, 0), [(0.25, 0.7), (0.4, 0.7), (0.5, 0.25)], 16, m["iron"])     # the crown gear at its foot
for k in range(16):
    a = math.tau * k / 16
    sh.box((math.cos(a) * 0.72, 0.3, math.sin(a) * 0.72), (0.1, 0.12, 0.1), m["iron"])
py = BELT_Y - FOOT                                                      # the big pulley: rim, four arms, hub
sh.seen.lathe((0, 0), [(py - 0.1, 0.52), (py - 0.08, 0.52), (py - 0.08, BELT_R), (py + 0.08, BELT_R), (py + 0.08, 0.52), (py + 0.1, 0.52)], 20, m["iron"])
for k in range(4):
    a = math.tau * k / 4
    sh.beam((math.cos(a) * 0.15, py, math.sin(a) * 0.15), (math.cos(a) * (BELT_R - 0.04), py, math.sin(a) * (BELT_R - 0.04)), 0.06, 0.05, m["iron"])
sh.seen.lathe((0, 0), [(py - 0.12, 0.2), (py + 0.12, 0.2)], 8, m["iron"])
sh.box((BELT_R - 0.02, py, 0), (0.05, 0.17, 0.05), m["trim"])           # a white mark on the rim
sh.done("The mill's upright shaft, %.1f m, eight-sided timber with iron bands, the crown gear at its foot (in the stone storey) and the belt's "
        "big pulley (r %.2f m) at %.2f m over the ground floor. Zero at its foot on its axis; it turns about its own y. In the scene it is mill_shaft "
        "(item 69)." % (top, BELT_R, BELT_Y), shots=(("front", 30, 15), ("back", 210, 15)), middle=(0, top / 2, 0))

# The sluice gate (mill_gate): a timber leaf in iron guides low in the dam's upstream face,
# under the pool; it lifts on its iron stem. Zero at the leaf's foot, in the middle of its
# face; it lifts along its own y. The frame it slides in is mill_headgate.glb (not named mill_*:
# it does not move).
m = start()
g = Build("mill_gate", solid_name=None)
g.seen.obj.name = "gate_mesh"       # (not mill_*: the drive would lift it twice)
GW, GH = GATE[0], GATE[1]
for k in range(5):                                                      # five planks, a dark joint between
    g.box((0, GH * (k + 0.5) / 5, 0), (GW, GH / 5 - 0.012, 0.12), m["timber"])
for y in (0.15, GH / 2, GH - 0.15):                                     # iron straps across
    g.box((0, y, -0.065), (GW + 0.02, 0.08, 0.02), m["iron"])
g.box((0, GH + 0.1, 0), (0.3, 0.2, 0.14), m["iron"])                   # the stem's shoe
g.box((0, GH + 0.2 + GATE[2] / 2, 0), (0.07, GATE[2], 0.07), m["iron"])          # the stem, up to the headstock
g.done("The mill's sluice gate: a timber leaf %.1f x %.1f m with iron straps and its stem; zero at the leaf's foot; it lifts along its own y. "
       "In the set it is mill_gate (item 69), low in the dam's upstream face, under the pool." % (GW, GH), shots=(("front", 180, 10), ("back", 0, 10)),
       middle=(0, GH, 0))

m = start()
hg = Build("mill_headgate", solid_name=None)
hg.seen.obj.name = "headgate_mesh"
for dx in (-GW / 2 - 0.08, GW / 2 + 0.08):                              # the guides, from the bed to the crest
    hg.box((dx, (GATE[3] - 0.3) / 2, 0.05), (0.14, GATE[3] + 0.3, 0.18), m["iron"])
hg.box((0, GH / 2, 0.08), (GW, GH, 0.04), m["dark"])                    # the culvert's mouth behind the leaf
hg.box((0, -0.1, 0.0), (GW + 0.5, 0.2, 0.3), m["iron"])                 # the sill
hg.box((0, GATE[3] + 0.45, 0.05), (GW + 0.6, 0.12, 0.3), m["iron"])    # the headstock on the crest, on two legs
for dx in (-GW / 2 - 0.2, GW / 2 + 0.2):
    hg.box((dx, GATE[3] + 0.2, 0.05), (0.1, 0.5, 0.1), m["iron"])
hg.seen.lathe(bl((0, 0, 0.05))[:2], [(GATE[3] + 0.6, 0.32), (GATE[3] + 0.64, 0.32)], 12, m["iron"])     # the handwheel
hg.done("The mill's headgate frame: iron guides up the dam's upstream face from the bed to the crest, the culvert's dark mouth, the sill, "
        "and the headstock with its handwheel on the crest. Zero at the leaf's foot (as mill_gate). It does not move.",
        shots=(("front", 180, 10), ("back", 0, 10)), middle=(0, 1.5, 0))
