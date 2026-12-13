"""Open City Bank, the city's old bank (item 324; walaby, 2026-12-08: "how about a bank, Open City bank?").
It stands in the Towers by the Circle (mods/base/lore/streets.json, circle_towers, 1963-84: "insurance
companies, a bank, and Megacorp"), a tower of that era's code (docs/building_codes.md): a glass slab with
stone ends over a stone podium. The mark is made up and the bank's own, not Megacorp's: a bottle-green
lozenge with a gold keyhole in it.

Run with:  python art/build.py bank
Writes five models to mods/base/models/ and their records to art/data/:

  bank_tower        the building: a podium 60 x 30 m (x -30..30, z -14..16) of pale stone on a dark
                    granite plinth, OPEN CITY BANK in big lit bronze letters across its front, a glass
                    slab of 18 floors (x -24..24, z -14..2) with stone ends to 77 m, the mark lit on
                    its plant room. Walked in, seamlessly:
                      - the steps (z 18..24) up to a landing (z 16..18) at the hall's floor, 4 m up;
                        a revolving door at x 0 (its drum's sides solid, its wings drawn only) and a
                        side door each side (x -6, +6);
                      - the banking hall (x -28..28, z 4..16, 7 m tall): the long counter on z 4 from
                        x -20 to 16 with glass screens and six tellers' windows, a queue of rope posts,
                        three desks on the west side, a waiting bench on the east, a clock on the back
                        wall over the tellers;
                      - the manager's office (x -28..-20, z -10..4), its door from the hall at x -24;
                      - the staff door (x 22, on z 4) to the back: the tellers' side and the back
                        office (z -14..4), the stairs down at x 26..28.4 (z -12..-6, falling to -z);
                      - below the hall (floor 0, ceiling 3.7): the dock room (x 18..30, z -14..-2),
                        its roller shutter on the east side (x 30, z -5.2..-2) to the loading bay, and
                        the vault (x 0..18, z -14..-4): a round doorway in its east wall at z -9, a
                        hall of safe-deposit boxes on its three other walls;
                      - four cash machines set into the plinth's front (x -22, -19, 19, 22).
                    Zero on the ground at the block's middle. Solid shape: 'solid-colonly'.
  bank_vault_door   the vault's round steel door, 2.9 m across and 0.7 thick, its zero at its hinge,
                    its leaf along +x (0 to 2.9), its face to +z. Solid.
  bank_vault_gate   the steel bar gate inside the vault's doorway, 2.2 x 2.6 m, zero at its hinge,
                    along +x. Solid.
  bank_cash_trolley a steel trolley with bricks of banknotes on two shelves, 1.4 x 0.7 m. Solid.
  bank_van          the bank's armoured van, parked: 7 m along z (its cab to +Z), bottle green with
                    a gold band and the mark on its sides, slit windows, rear doors. Solid.

Lit roles (the scene's core/blocks/glow.gd lights them): "neon_word" (the letters), "neon_mark" (the
keyhole), "neon_window" (lit offices, one bay in four, low), "neon_screen" (the cash machines' screens),
"neon_clock" (the hall clock's face).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#d9d3c4", "granite": "#2c2b2e", "glass": "#33403f", "tower_glass": "#3b4844", "spandrel": "#2a2d2b",
    "bronze": "#8a6a3c", "green": "#1d4a37", "gold": "#cfa24a", "marble": "#e6e0d3", "floor_dark": "#3b3a37",
    "wood": "#6a4a30", "carpet": "#6e2430", "steel": "#9da3a8", "vault": "#b9bdc1", "dark": "#18191b",
    "cash": "#6f9a62", "band_paper": "#efe9d8", "leather": "#3a2a20", "rope": "#7a1f2a", "concrete": "#a9a69e",
    "yellow": "#e3b41f", "tyre": "#151516", "plaster": "#ece8de", "paper": "#f4f2ea",
    "neon_word": "#f2c16a", "neon_mark": "#f2c16a", "neon_window": "#ffe2a8", "neon_screen": "#7fd0ff", "neon_clock": "#fbf6e6",
}
GLOSSY = ("glass", "tower_glass", "marble", "bronze", "vault", "steel", "neon_word", "neon_mark", "neon_screen", "gold")


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.25 if role in GLOSSY else 0.8) for role, colour in COLOURS.items()}


def right_of(n):
    return (n[1], -n[0])


def mark(b, m, c, n, r, lit=False, depth=0.12):
    """The bank's mark: a green lozenge (a square on its point) of half-diagonal r, its face at c
    facing n, a gold rim and a gold keyhole (a disc over a tapering slot)."""
    cx, cy, cz = c
    nx, nz = n
    rx, rz = right_of(n)
    b.extrude([(cx - nx * depth, cz - nz * depth), (cx, cz)], [(0, cy - r), (r, cy), (0, cy + r), (-r, cy)], m["green"])
    off = 0.02 + r * 0.02

    def at(u, v):
        return (cx + rx * u + nx * off, cy + v, cz + rz * u + nz * off)

    gold = m["neon_mark" if lit else "gold"]
    t = r * 0.06
    rim = [(0, -r * 0.86), (r * 0.86, 0), (0, r * 0.86), (-r * 0.86, 0), (0, -r * 0.86)]
    for (ua, va), (ub, vb) in zip(rim, rim[1:]):
        b.beam(at(ua, va), at(ub, vb), t, t, gold)
    k = 10
    hr = r * 0.2
    for i in range(k):                                        # the keyhole's round head, as a ring of short bars filled
        a0 = 2 * math.pi * i / k
        b.beam(at(0, r * 0.12), at(hr * math.cos(a0), r * 0.12 + hr * math.sin(a0)), r * 0.12, r * 0.05, gold)
    b.beam(at(0, r * 0.1), at(0, -r * 0.42), r * 0.14, r * 0.05, gold)        # the slot
    b.beam(at(0, -r * 0.3), at(0, -r * 0.44), r * 0.24, r * 0.05, gold)


LETTERS = {
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "N": [((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))],
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "I": [((2, 0), (2, 6)), ((1, 0), (3, 0)), ((1, 6), (3, 6))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "Y": [((0, 6), (2, 3)), ((4, 6), (2, 3)), ((2, 3), (2, 0))],
    "B": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (3.6, 5.2)), ((3.6, 5.2), (3.6, 3.8)), ((3.6, 3.8), (3, 3)),
          ((0, 3), (3.2, 3)), ((3.2, 3), (4, 2.2)), ((4, 2.2), (4, 0.8)), ((4, 0.8), (3.2, 0)), ((3.2, 0), (0, 0))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "K": [((0, 0), (0, 6)), ((4, 6), (0, 3)), ((0, 3), (4, 0))],
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    " ": [],
}


def tubes(b, mat, word, centre, right, unit, tube=0.11):
    wide = (len(word) * 4 + (len(word) - 1) * 1.5) * unit

    def at(u, v):
        a = u * unit - wide / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    for n, ch in enumerate(word):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            b.beam(at(u0 + ua, va), at(u0 + ub, vb), tube, tube, mat)
            for uu, vv in ((ua, va), (ub, vb)):
                b.box(at(u0 + uu, vv), (tube, tube, tube), mat)


T = 0.3
# The plan (block metres: x east, z south; the street the bank fronts is to the south).
PW, PE, PN, PS = -30.0, 30.0, -14.0, 16.0       # the podium
HALL = 4.0                                       # the hall's floor
HALL_TOP = 11.0                                  # its ceiling
ROOF = 11.6                                      # the podium's roof
LOW_TOP = HALL - 0.3                             # the lower floor's ceiling
COUNTER_Z = 4.0
COUNTER = (-20.0, 16.0)
WINDOWS = [-17.0, -11.0, -5.0, 1.0, 7.0, 13.0]    # the tellers' windows (tills behind each)
STAFF_DOOR = 22.0
OFFICE = (-28.0, -20.0, -10.0, 4.0)              # x0, x1, z0, z1
OFFICE_DOOR = -24.0
STAIR_X = (26.0, 28.4)
STAIR_Z = (-12.0, -6.0)                          # the foot (floor 0) at z -12, the top (the hall) at z -6
STEPS = 20
DOCK = (18.0, 30.0, -14.0, -2.0)
VAULT = (0.0, 18.0, -14.0, -4.0)
VAULT_DOOR_Z = -9.0
VAULT_R = 1.45                                   # the round door's radius; its middle 1.6 up
SHUTTER = (-3.6, 3.2, 3.4)                       # the roller shutter on x 30: middle z, width, height
ATMS = [-22.0, -19.0, 19.0, 22.0]
TOWER = (-24.0, 24.0, -14.0, 2.0)
FLOOR = 3.6
FLOORS = 18
TOWER_TOP = ROOF + FLOOR * FLOORS                # 76.4

m = start()
t = Build("bank_tower")

# --- The plinth (0..HALL) and the lower floor.
t.box((0, 0.02, (PN + PS) / 2), (PE - PW - 2 * T, 0.04, PS - PN - 2 * T), m["floor_dark"])
t.wall("x", PS - T / 2, PW, PE, HALL, m["granite"], thick=T)                                      # the plinth's front
t.wall("x", PN + T / 2, PW, PE, HALL, m["granite"], thick=T)
t.wall("z", PW + T / 2, PN + T, PS - T, HALL, m["granite"], thick=T)
t.wall("z", PE - T / 2, PN + T, PS - T, HALL, m["granite"], thick=T,
       gaps=[(SHUTTER[0], SHUTTER[1], 0.0, SHUTTER[2])])                                          # the loading bay's opening
# the roller shutter, drawn rolled up into its box over the opening; a yellow edge
t.box((PE + 0.25, SHUTTER[2] + 0.3, SHUTTER[0]), (0.5, 0.6, SHUTTER[1] + 0.4), m["steel"], solid=True)
for s_ in (-1, 1):
    t.box((PE + 0.1, SHUTTER[2] / 2, SHUTTER[0] + s_ * (SHUTTER[1] / 2 + 0.1)), (0.25, SHUTTER[2], 0.2), m["yellow"], solid=True)
# the hall's floor slab, holed over the stairs
hx0, hx1 = STAIR_X[0] - 0.2, STAIR_X[1] + 0.2
hz0, hz1 = STAIR_Z[0] - 0.4, STAIR_Z[1]
for (x0, x1, z0, z1) in ((PW, hx0, PN, PS), (hx1, PE, PN, PS), (hx0, hx1, PN, hz0), (hx0, hx1, hz1, PS)):
    t.box(((x0 + x1) / 2, HALL - 0.15, (z0 + z1) / 2), (x1 - x0, 0.3, z1 - z0), m["concrete"], solid=True)
t.box((0, HALL + 0.01, 10.0), (PE - PW - 2 * T, 0.02, 12.0 - 2 * T), m["marble"])                # the hall's marble
t.box((-4.0, HALL + 0.01, -5.0), (48.0 - 2 * T, 0.02, 18.0 - 2 * T), m["floor_dark"])            # the back's floor
# the dock room's walls: west (with the vault's front in it) and north is the plinth
dx0, dx1, dz0, dz1 = DOCK
vx0, vx1, vz0, vz1 = VAULT
t.wall("x", dz1 + T / 2, dx0, PE - T, LOW_TOP, m["plaster"], thick=T)                              # the dock's south wall
t.wall("z", vx1 + 0.35, vz0 + 0.0, vz1, LOW_TOP, m["vault"], thick=0.7,
       gaps=[(VAULT_DOOR_Z, 2.2, 0.0, 2.9)])                                                      # the vault's armoured east wall, its doorway
t.wall("z", dx0, vz1, dz1, LOW_TOP, m["plaster"], thick=T)                                        # the dock's west wall south of the vault
t.wall("x", vz1 - T / 2, vx0, vx1, LOW_TOP, m["vault"], thick=0.7)                                # the vault's south wall
t.wall("z", vx0 - 0.35, vz0, vz1, LOW_TOP, m["vault"], thick=0.7)                                 # its west wall
t.box(((vx0 + vx1) / 2, 0.03, (vz0 + vz1) / 2), (vx1 - vx0, 0.04, vz1 - vz0), m["steel"])        # the vault's steel floor
# the round doorway's frame: a ring of steel on the dock's side
for i in range(16):
    a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
    r = VAULT_R + 0.12
    t.beam((vx1 + 0.72, 1.6 + r * math.sin(a0), VAULT_DOOR_Z + r * math.cos(a0)),
           (vx1 + 0.72, 1.6 + r * math.sin(a1), VAULT_DOOR_Z + r * math.cos(a1)), 0.06, 0.24, m["steel"])
# safe-deposit boxes on the vault's north, south and west walls: little steel doors with brass locks
for (along, at, a, b_, face) in (("x", PN + T + 0.06, vx0 + 0.3, vx1 - 0.6, 1), ("x", vz1 - T / 2 - 0.41, vx0 + 0.3, vx1 - 2.6, -1),
                                 ("z", vx0 + 0.06, vz0 + 0.4, vz1 - 0.8, 1)):
    n_cols = int((b_ - a) / 0.62)
    for c_ in range(n_cols):
        u = a + 0.31 + c_ * 0.62
        for r_ in range(7):
            y = 0.35 + r_ * 0.42
            if along == "x":
                t.box((u, y, at + face * 0.02), (0.56, 0.36, 0.04), m["vault"])
                t.box((u + 0.18, y, at + face * 0.05), (0.05, 0.05, 0.03), m["gold"])
            else:
                t.box((at + face * 0.02, y, u), (0.04, 0.36, 0.56), m["vault"])
                t.box((at + face * 0.05, y, u + 0.18), (0.03, 0.05, 0.05), m["gold"])
    if along == "x":
        t.box(((a + b_) / 2, 1.55, at - face * 0.15), (b_ - a, 3.1, 0.3), m["steel"], solid=True)
    else:
        t.box((at - face * 0.15, 1.55, (a + b_) / 2), (0.3, 3.1, b_ - a), m["steel"], solid=True)
t.box(((vx0 + vx1) / 2, 0.45, (vz0 + vz1) / 2 + 1.0), (6.0, 0.9, 1.2), m["steel"], solid=True)   # a table to open a box at
for x in (4.0, 10.0, 15.0):                                                                       # the vault's lamps
    t.box((x, LOW_TOP - 0.1, -9.0), (1.2, 0.08, 0.3), m["neon_clock"])
# the dock room: a cage counter where the van's bags are signed for, a lamp
t.box((21.5, 0.55, -3.0), (4.0, 1.1, 0.8), m["steel"], solid=True)
for z in (-12.0, -6.0):
    t.box((22.0, LOW_TOP - 0.1, z), (1.2, 0.08, 0.3), m["neon_clock"])
# the stairs down: a step a box (the body steps up each riser), falling from the hall at z -6 to the floor at -12
rise = HALL / STEPS
run = (STAIR_Z[1] - STAIR_Z[0]) / STEPS
for s_ in range(STEPS):
    z_a = STAIR_Z[0] + s_ * run
    top = rise * (s_ + 1)
    t.box(((STAIR_X[0] + STAIR_X[1]) / 2, top / 2, z_a + run / 2), (STAIR_X[1] - STAIR_X[0], top, run), m["concrete"], solid=True)
t.wall("z", STAIR_X[0] - 0.15, STAIR_Z[0], STAIR_Z[1], LOW_TOP, m["plaster"], thick=0.3)           # the stair's wall below (the dock's side)
for x in (STAIR_X[0] - 0.12, STAIR_X[1] + 0.12):                                                  # the rails round the stairwell, above
    t.box((x, HALL + 0.5, (hz0 + hz1) / 2), (0.08, 1.0, hz1 - hz0), m["steel"], solid=True)
t.box(((hx0 + hx1) / 2, HALL + 0.5, hz0 - 0.04), (hx1 - hx0, 1.0, 0.08), m["steel"], solid=True)

# --- The podium above the plinth: the hall's walls.
FRONT = PS
t.wall("x", FRONT - T / 2, PW, PE, ROOF, m["stone"], thick=T, bottom=HALL,
       gaps=[(0.0, 3.4, HALL, HALL + 3.2), (-6.0, 2.0, HALL, HALL + 2.6), (6.0, 2.0, HALL, HALL + 2.6),
             (-18.0, 14.0, HALL + 0.9, HALL + 3.7), (18.0, 14.0, HALL + 0.9, HALL + 3.7)])
for x in (-18.0, 18.0):                                                                           # the hall's front windows
    t.box((x, HALL + 2.3, FRONT - 0.15), (14.0, 2.8, 0.05), m["glass"])
    t.hit((x, HALL + 2.3, FRONT - 0.15), (14.0, 2.8, 0.16))
    for k in range(6):
        t.box((x - 7.0 + k * 2.8, HALL + 2.3, FRONT - 0.1), (0.14, 2.8, 0.18), m["bronze"], solid=True)
t.wall("x", PN + T / 2, PW, PE, ROOF, m["stone"], thick=T, bottom=HALL)
t.wall("z", PW + T / 2, PN + T, PS - T, ROOF, m["stone"], thick=T, bottom=HALL)
t.wall("z", PE - T / 2, PN + T, PS - T, ROOF, m["stone"], thick=T, bottom=HALL)
t.box((0, HALL_TOP + 0.15, (PN + PS) / 2), (PE - PW, 0.3, PS - PN), m["plaster"], solid=True)    # the ceiling
t.box((0, ROOF - 0.15, (PN + PS) / 2), (PE - PW + 0.6, 0.3, PS - PN + 0.6), m["stone"], solid=True)
t.box((0, ROOF + 0.3, (PN + PS) / 2), (PE - PW + 1.0, 0.3, PS - PN + 1.0), m["granite"], solid=True)  # the coping
# the name in big letters on the podium's front, over the doors
tubes(t, m["neon_word"], "OPEN CITY BANK", (0.0, HALL + 5.4, FRONT + 0.22), (1, 0), 0.5, tube=0.3)
mark(t, m, (-26.0, HALL + 5.4, FRONT + 0.12), (0, 1), 1.6, lit=True)
mark(t, m, (26.0, HALL + 5.4, FRONT + 0.12), (0, 1), 1.6, lit=True)
# the revolving door: a drum of glass, its sides solid, its four wings drawn only
for side in (-1, 1):
    pts = [(side * 1.6 * math.sin(a), FRONT + 1.6 * math.cos(a)) for a in
           [math.radians(d) for d in range(40, 141, 20)]]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        t.beam((xa, HALL + 1.35, za), (xb, HALL + 1.35, zb), 0.05, 2.7, m["glass"], solid=True)
for a in (0, 90):
    ca, sa = math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45))
    t.beam((-1.5 * ca, HALL + 1.35, FRONT - 1.5 * sa), (1.5 * ca, HALL + 1.35, FRONT + 1.5 * sa), 0.04, 2.6, m["glass"])
t.box((0, HALL + 1.35, FRONT), (0.1, 2.7, 0.1), m["bronze"])
t.box((0, HALL + 2.8, FRONT), (3.4, 0.2, 3.4), m["bronze"])
t.box((0, HALL + 3.6, FRONT + 1.6), (18.0, 0.25, 3.2), m["bronze"], solid=True)                  # the canopy
for x in (-6.0, 6.0):                                                                             # the side doors' leaves, drawn open
    for s_ in (-1, 1):
        t.box((x + s_ * 1.0, HALL + 1.3, FRONT - 0.5), (0.05, 2.5, 0.9), m["glass"])
# the landing and the steps up from the street
t.box((0, HALL - 0.15, FRONT + 1.0), (28.0, 0.3, 2.0), m["granite"], solid=True)
t.box((0, HALL / 2, FRONT + 1.0), (28.0, HALL - 0.3, 2.0), m["granite"], solid=True)
for s_ in range(STEPS):
    top = HALL - rise * (s_ + 1)
    z_a = FRONT + 2.0 + s_ * 0.3
    if top > 0.01:
        t.box((0, top / 2, z_a + 0.15), (28.0, top, 0.3), m["stone"], solid=True)
for x in (-14.2, 14.2):                                                                           # the cheeks of the steps
    t.slab([(x - 0.3, FRONT), (x + 0.3, FRONT), (x + 0.3, FRONT + 8.0), (x - 0.3, FRONT + 8.0)], 0.0, HALL + 0.9,
           m["granite"], solid=True, top_y=[HALL + 0.9, HALL + 0.9, 0.9, 0.9])
# the cash machines in the plinth's front
for x in ATMS:
    t.box((x, 1.2, FRONT + 0.06), (1.1, 1.9, 0.12), m["steel"])
    t.box((x, 1.55, FRONT + 0.13), (0.55, 0.4, 0.02), m["neon_screen"])
    t.box((x, 1.05, FRONT + 0.16), (0.5, 0.06, 0.18), m["dark"])                                  # the keypad's shelf
    t.box((x, 2.3, FRONT + 0.1), (1.1, 0.2, 0.1), m["green"])

# --- Inside the hall.
cx0, cx1 = COUNTER
t.box(((cx0 + cx1) / 2, HALL + 0.55, COUNTER_Z), (cx1 - cx0, 1.1, 0.7), m["wood"], solid=True)    # the long counter
t.box(((cx0 + cx1) / 2, HALL + 1.12, COUNTER_Z), (cx1 - cx0 + 0.1, 0.05, 0.8), m["marble"])
t.box(((cx0 + cx1) / 2, HALL + 1.9, COUNTER_Z - 0.2), (cx1 - cx0, 1.5, 0.03), m["glass"])          # the glass screen, a slot at each window
t.hit(((cx0 + cx1) / 2, HALL + 1.9, COUNTER_Z - 0.2), (cx1 - cx0, 1.5, 0.12))
t.box(((cx0 + cx1) / 2, HALL + 2.7, COUNTER_Z - 0.2), (cx1 - cx0, 0.1, 0.12), m["bronze"])
for i, x in enumerate(WINDOWS):
    t.box((x, HALL + 1.2, COUNTER_Z - 0.2), (0.7, 0.12, 0.05), m["dark"])                           # the slot under the glass
    if i < len(WINDOWS) - 1:
        t.box((x + 3.0, HALL + 1.9, COUNTER_Z - 0.2), (0.1, 1.5, 0.12), m["bronze"])
    t.box((x, HALL + 2.95, COUNTER_Z - 0.18), (0.8, 0.3, 0.04), m["green"])                        # the window's number board
    t.box((x, HALL + 2.95, COUNTER_Z - 0.15), (0.12 + 0.05 * (i + 1), 0.16, 0.02), m["gold"])
    t.box((x, HALL + 1.2, COUNTER_Z - 0.75), (0.45, 0.2, 0.4), m["dark"])                          # the till behind it
    t.box((x, HALL + 0.45, COUNTER_Z - 1.4), (0.45, 0.9, 0.45), m["leather"])                       # the teller's stool
# the wall between the hall and the back, east of the counter, with the staff door
t.wall("x", COUNTER_Z, cx1, PE - T, HALL_TOP, m["plaster"], thick=T, bottom=HALL,
       gaps=[(STAFF_DOOR, 1.2, HALL, HALL + 2.3)])
t.box((STAFF_DOOR, HALL + 1.15, COUNTER_Z + 0.1), (1.2, 2.3, 0.04), m["wood"])                     # STAFF: a wooden leaf drawn shut-ish
t.box((STAFF_DOOR, HALL + 2.6, COUNTER_Z + 0.18), (1.0, 0.18, 0.02), m["paper"])
t.wall("x", COUNTER_Z, cx0, cx1, HALL_TOP, m["plaster"], thick=T, bottom=HALL + 3.1)               # over the counter, to the ceiling
# the clock over the tellers
for i in range(20):
    a0, a1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
    t.beam((-2.0 + 1.0 * math.cos(a0), HALL + 5.2 + 1.0 * math.sin(a0), COUNTER_Z + 0.25),
           (-2.0 + 1.0 * math.cos(a1), HALL + 5.2 + 1.0 * math.sin(a1), COUNTER_Z + 0.25), 0.12, 0.12, m["bronze"])
t.extrude([(-2.0, COUNTER_Z + 0.16), (-2.0, COUNTER_Z + 0.2)], [(0.95 * math.cos(2 * math.pi * i / 16), HALL + 5.2 + 0.95 * math.sin(2 * math.pi * i / 16)) for i in range(16)], m["neon_clock"])
t.beam((-2.0, HALL + 5.2, COUNTER_Z + 0.27), (-2.0, HALL + 5.85, COUNTER_Z + 0.27), 0.06, 0.03, m["dark"])
t.beam((-2.0, HALL + 5.2, COUNTER_Z + 0.27), (-1.55, HALL + 4.95, COUNTER_Z + 0.27), 0.08, 0.03, m["dark"])
mark(t, m, (8.0, HALL + 5.2, COUNTER_Z + 0.2), (0, 1), 1.2)
# the queue: brass posts and red ropes, a serpentine before the windows
POSTS = [(x, z) for z in (7.0, 9.0) for x in (-8.0, -4.0, 0.0, 4.0, 8.0)]
for x, z in POSTS:
    t.box((x, HALL + 0.5, z), (0.08, 1.0, 0.08), m["gold"])
    t.box((x, HALL + 0.03, z), (0.36, 0.06, 0.36), m["gold"])
for z in (7.0, 9.0):
    for xa, xb in zip((-8.0, -4.0, 0.0, 4.0), (-4.0, 0.0, 4.0, 8.0)):
        if z == 9.0 and xa == -8.0:
            continue                                                                              # the way into the queue
        t.beam((xa, HALL + 0.85, z), (xb, HALL + 0.85, z), 0.05, 0.05, m["rope"])
# desks on the west side, each with a chair either side
for z in (7.0, 10.5, 14.0):
    t.box((-24.0, HALL + 0.38, z), (2.0, 0.76, 1.0), m["wood"], solid=True)
    t.box((-24.0, HALL + 0.79, z), (2.1, 0.04, 1.1), m["leather"])
    t.box((-23.6, HALL + 0.85, z - 0.2), (0.4, 0.06, 0.3), m["paper"])
    for dx in (-1.6, 1.6):
        t.box((-24.0 + dx, HALL + 0.25, z), (0.5, 0.5, 0.5), m["leather"])
        t.box((-24.0 + dx * 1.15, HALL + 0.7, z), (0.08, 0.5, 0.5), m["leather"])
# the waiting bench on the east side, and a plant each end
t.box((22.0, HALL + 0.22, 12.0), (5.0, 0.44, 0.6), m["leather"], solid=True)
t.box((22.0, HALL + 0.65, 12.3), (5.0, 0.6, 0.1), m["leather"])
for x in (18.8, 25.2):
    t.box((x, HALL + 0.35, 12.0), (0.6, 0.7, 0.6), m["granite"], solid=True)
    t.box((x, HALL + 1.1, 12.0), (0.8, 0.9, 0.8), m["green"])
t.box((22.0, HALL + 0.6, 7.0), (2.0, 1.2, 0.8), m["wood"], solid=True)                            # a writing table for slips
# the hall's lamps: long bronze-and-white fittings under the ceiling
for x in (-18.0, -6.0, 6.0, 18.0):
    t.box((x, HALL_TOP - 0.35, 10.0), (6.0, 0.12, 0.8), m["neon_clock"])
    t.box((x, HALL_TOP - 0.2, 10.0), (6.2, 0.2, 1.0), m["bronze"])
# the manager's office
ox0, ox1, oz0, oz1 = OFFICE
t.wall("x", oz1, ox0 + T, ox1, HALL_TOP, m["plaster"], thick=T, bottom=HALL, gaps=[(OFFICE_DOOR, 1.1, HALL, HALL + 2.3)])
t.wall("z", ox1, oz0, oz1, HALL_TOP, m["plaster"], thick=T, bottom=HALL)
t.wall("x", oz0, ox0 + T, ox1, HALL_TOP, m["plaster"], thick=T, bottom=HALL)
t.box(((ox0 + ox1) / 2, HALL + 0.01, (oz0 + oz1) / 2), (ox1 - ox0 - 0.6, 0.02, oz1 - oz0 - 0.6), m["carpet"])
t.box((-24.0, HALL + 0.4, -5.0), (2.6, 0.8, 1.2), m["wood"], solid=True)                         # the manager's desk
t.box((-24.0, HALL + 0.82, -5.0), (2.7, 0.04, 1.3), m["leather"])
t.box((-24.0, HALL + 0.55, -6.4), (0.7, 1.1, 0.7), m["leather"], solid=True)                      # the chair
t.box((-24.0, HALL + 1.1, -6.8), (0.7, 1.0, 0.12), m["leather"])
t.box((-27.4, HALL + 1.0, -2.0), (0.6, 2.0, 2.4), m["wood"], solid=True)                          # cabinets
t.box((-27.4, HALL + 0.6, 1.5), (0.6, 1.2, 1.6), m["steel"], solid=True)                          # the office safe
mark(t, m, (-24.0, HALL + 2.6, oz0 + 0.2), (0, 1), 0.7)
t.box((-24.0, HALL_TOP - 0.3, -3.0), (1.2, 0.1, 1.2), m["neon_clock"])
# the back: the tellers' side, the back office's desks and cabinets
for x in (-14.0, -6.0, 2.0, 10.0):
    t.box((x, HALL + 0.38, -8.0), (1.8, 0.76, 0.9), m["wood"], solid=True)
    t.box((x, HALL + 0.25, -9.0), (0.5, 0.5, 0.5), m["leather"])
for x in (-18.0, -16.6, -15.2, 14.0, 15.4):
    t.box((x, HALL + 0.7, -13.5), (1.2, 1.4, 0.6), m["steel"], solid=True)
for x in (-12.0, 0.0, 12.0, 23.0):
    t.box((x, HALL_TOP - 0.3, -6.0), (4.0, 0.1, 0.6), m["neon_clock"])

# --- The tower: a glass slab with stone ends, over the podium's back.
tx0, tx1, tz0, tz1 = TOWER
t.box(((tx0 + tx1) / 2 , (ROOF + TOWER_TOP) / 2, (tz0 + tz1) / 2), (tx1 - tx0 - 2.4, TOWER_TOP - ROOF, tz1 - tz0 - 0.4),
      m["tower_glass"], solid=True)
for x in (tx0 + 0.6, tx1 - 0.6):                                                                  # the stone ends, blank, as the era built them
    t.box((x, (ROOF + TOWER_TOP + 2.0) / 2, (tz0 + tz1) / 2), (1.2, TOWER_TOP + 2.0 - ROOF, tz1 - tz0), m["stone"], solid=True)
for k in range(FLOORS + 1):
    y = ROOF + FLOOR * k
    for z in (tz0 - 0.05, tz1 + 0.05):
        t.box(((tx0 + tx1) / 2, y, z), (tx1 - tx0 - 2.4, 0.9, 0.12), m["spandrel"])
x = tx0 + 1.2 + 1.5
while x < tx1 - 1.2:                                                                              # the mullions, close, as the 60s drew them
    for z in (tz0 - 0.1, tz1 + 0.1):
        t.box((x, (ROOF + TOWER_TOP) / 2, z), (0.16, TOWER_TOP - ROOF, 0.2), m["bronze"])
    x += 3.0
for k in range(1, FLOORS):                                                                        # lit offices: one bay in four
    for f, nz in enumerate((1, -1)):
        for bay in range(14):
            if (k * 7 + f * 3 + bay * 5 + k * bay) % 4 != 0:
                continue
            u = tx0 + 1.2 + 1.5 + bay * 3.0
            y = ROOF + FLOOR * k + FLOOR / 2
            t.box((u + 1.5, y, nz * 0.0 + (tz1 + 0.04 if nz > 0 else tz0 - 0.04)), (2.8, 2.4, 0.05), m["neon_window"])
# the plant room on top, the mark lit front and back
t.box(((tx0 + tx1) / 2, TOWER_TOP + 3.0, (tz0 + tz1) / 2), (tx1 - tx0 - 14.0, 6.0, tz1 - tz0 - 3.0), m["stone"], solid=True)
for nz in (1, -1):
    mark(t, m, (0.0, TOWER_TOP + 3.0, (tz0 + tz1) / 2 + nz * ((tz1 - tz0 - 3.0) / 2 + 0.1)), (0, nz), 2.6, lit=True)
t.box(((tx0 + tx1) / 2, TOWER_TOP + 0.15, (tz0 + tz1) / 2), (tx1 - tx0, 0.3, tz1 - tz0 + 0.4), m["granite"], solid=True)

t.done("Open City Bank: a glass slab of 18 floors with stone ends (to 76 m, a plant room to 82 with the bank's mark lit) over a stone podium 60 x 30 m on a "
       "granite plinth, OPEN CITY BANK in big lit letters across its front. Walked in: steps to a revolving door and two side doors, the banking hall "
       "4 m up (the counter with glass screens and six tellers' windows, a queue of rope posts, desks, a bench, a clock), the manager's office, a staff "
       "door to the back, stairs down to the dock room (its shutter to the loading bay on the east side) and the vault (a round doorway, safe-deposit "
       "boxes on three walls). Four cash machines in the plinth's front. Zero on the ground at the block's middle; the front at z +16.",
       shots=(("front", 25, 10), ("back", 205, 10)), middle=bl((0, 30.0, 0)))


# ---------------------------------------------------------------------------------------
# The vault's round door: its zero at the hinge, the leaf along +x, its face to +z.
m = start()
d = Build("bank_vault_door")
R = VAULT_R
pts = [(R + R * math.cos(2 * math.pi * i / 24), 1.6 + R * math.sin(2 * math.pi * i / 24)) for i in range(24)]
d.extrude([(0.0, -0.35), (0.0, 0.35)], pts, m["vault"], solid=True)      # the plug (u is left of the path: -x)
for i in range(24):                                                                               # the bolts round its edge
    a = 2 * math.pi * i / 24
    if i % 2 == 0:
        d.box((R + (R - 0.12) * math.cos(a), 1.6 + (R - 0.12) * math.sin(a), 0.38), (0.1, 0.1, 0.06), m["steel"])
d.box((R, 1.6, 0.4), (0.5, 0.5, 0.1), m["steel"])                                                 # the hub
for a in (0, 60, 120):                                                                            # the wheel's spokes
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    d.beam((R - 0.7 * ca, 1.6 - 0.7 * sa, 0.5), (R + 0.7 * ca, 1.6 + 0.7 * sa, 0.5), 0.07, 0.07, m["gold"])
d.box((0.1, 1.6, 0.0), (0.3, 1.6, 0.9), m["steel"], solid=True)                                    # the hinge's barrel
for y in (1.0, 2.2):
    d.box((0.1, y, 0.0), (0.4, 0.3, 1.0), m["dark"])
d.done("Open City Bank's vault door: a round steel plug 2.9 m across and 0.7 m thick, a ring of bolts and a brass wheel on its face (+z), the hinge's "
       "barrel at its zero; the leaf along +x. The scene's VaultDoor node is its hinge and turns it.", shots=(("front", 0, 10), ("back", 180, 10)),
       middle=bl((R, 1.6, 0)))

# The gate inside the doorway: bars on a frame, its zero at the hinge, along +x.
m = start()
g = Build("bank_vault_gate")
GW, GH = 2.2, 2.6
g.box((GW / 2, 0.05, 0), (GW, 0.1, 0.08), m["steel"])
g.box((GW / 2, GH - 0.05, 0), (GW, 0.1, 0.08), m["steel"])
g.box((GW / 2, GH / 2, 0), (GW, 0.08, 0.08), m["steel"])
for k in range(12):
    g.box((0.05 + k * (GW - 0.1) / 11, GH / 2, 0), (0.04, GH, 0.04), m["steel"])
g.hit((GW / 2, GH / 2, 0), (GW, GH, 0.1))
g.box((GW - 0.12, 1.1, 0.08), (0.12, 0.25, 0.1), m["gold"])                                       # the lock
g.done("Open City Bank's vault gate: steel bars on a frame, 2.2 x 2.6 m, its zero at the hinge, the leaf along +x. The scene's VaultGate node turns it.",
       middle=bl((GW / 2, GH / 2, 0)))

# A cash trolley: a steel frame and two shelves of banknote bricks.
m = start()
c = Build("bank_cash_trolley")
c.box((0, 0.12, 0), (1.4, 0.04, 0.7), m["steel"], solid=True)
c.box((0, 0.62, 0), (1.4, 0.04, 0.7), m["steel"], solid=True)
for x in (-0.68, 0.68):
    for z in (-0.33, 0.33):
        c.box((x, 0.55, z), (0.04, 1.1, 0.04), m["steel"])
        c.box((x, 0.05, z), (0.1, 0.1, 0.1), m["tyre"])
c.box((0.72, 1.0, 0), (0.04, 0.04, 0.7), m["steel"])
c.hit((0, 0.55, 0), (1.4, 1.1, 0.7))
for y0 in (0.14, 0.64):
    for i in range(6):
        for j in range(3):
            for h in range(3):
                x = -0.55 + i * 0.22
                z = -0.22 + j * 0.22
                y = y0 + 0.05 + h * 0.1
                c.box((x, y, z), (0.2, 0.09, 0.18), m["cash"])
                c.box((x, y, z), (0.04, 0.095, 0.185), m["band_paper"])
c.done("A cash trolley in Open City Bank's vault: a steel frame on castors, two shelves stacked with bricks of banknotes in paper bands. Zero on the ground at its middle.",
       middle=bl((0, 0.5, 0)))

# The armoured van, parked.
m = start()
v = Build("bank_van")
v.box((0, 1.45, -0.6), (2.4, 2.3, 5.4), m["green"], solid=True)                                    # the armoured box
v.box((0, 1.15, 2.6), (2.3, 1.7, 1.6), m["green"], solid=True)                                     # the cab
v.box((0, 1.75, 3.42), (2.0, 0.6, 0.04), m["glass"])                                               # the windscreen
for s_ in (-1, 1):
    v.box((s_ * 1.21, 1.5, -0.6), (0.03, 0.3, 5.4), m["gold"])                                     # the band
    mark(v, m, (s_ * 1.23, 1.95, -0.6), (s_, 0), 0.45)
    v.box((s_ * 1.16, 1.8, 2.6), (0.03, 0.35, 0.9), m["glass"])                                    # the cab's side windows
    for z in (-2.0, 0.8):
        v.box((s_ * 1.21, 2.1, z), (0.03, 0.12, 0.6), m["dark"])                                   # the slit windows
    for z in (-2.2, 2.4):
        v.box((s_ * 1.05, 0.45, z), (0.4, 0.9, 0.9), m["tyre"])
v.box((0, 1.45, -3.32), (2.2, 2.0, 0.04), m["steel"])                                              # the rear doors
v.box((0, 1.45, -3.36), (0.04, 2.0, 0.04), m["dark"])
v.box((0, 0.35, 3.45), (2.3, 0.3, 0.1), m["steel"])
v.box((0, 0.35, -3.4), (2.3, 0.3, 0.12), m["steel"])
v.done("Open City Bank's armoured van, parked: 7 m along z (its cab to +Z), bottle green with a gold band and the mark on its sides, slit windows, "
       "steel rear doors. It stands; it is not driven.", shots=(("front", 60, 10), ("back", 240, 10)), middle=bl((0, 1.4, 0)))
