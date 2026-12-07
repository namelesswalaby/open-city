"""Stanehollow's pub, the Plug and Feather, and the cottages beside it (Ada's design, DEVLOG
Windows 84, Part 3: "[71, 54] stanehollow_pub: the Plug and Feather (walked into: one bar room),
three cottages, a yard"; Part 5, item 4).

Run with:  python art/build.py stanehollow_pub
Writes two models to mods/base/models/ and their records to art/data/:

  stone_pub.glb      the Plug and Feather: two storeys of the quarry's grey stone, 15 x 8 m, a
                     slate roof between stone gables, a chimney on each gable. The front door is
                     open (no door hung: the pub is walked into), and the whole ground floor is
                     the one bar room: boards, beams, the bar counter along the back with a
                     shelf of bottles behind it, a fireplace in the west gable. The back door
                     to the yard is shut. The sign hangs from an iron bracket by the door: a
                     green board with a white feather crossed over a black plug, the same on
                     both faces, turned to be read along the street. Zero on the ground at the
                     middle of the front wall's face; the pub lies to the north (-z).
  stone_cottage.glb  one of the three cottages: two low storeys of the same stone, 6 x 6.5 m,
                     a door (shut: the cottages are not walked into) and windows to the street,
                     a slate roof, a chimney on its east gable. Zero as the pub's.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The numbers that
tools/make_stanehollow_pub.py and tools/stanehollow_pub.gd use are the capitals below.

Roles: "stone", "stone_light" (quoins, lintels, sills), "stone_dark" (the hearth, joints),
"slate", "door", "frame", "glass", "boards", "beam", "bar", "bottle", "iron", "sign",
"sign_white", "sign_black", "brass". The stone is the town's (art/dry_wall.py, and the walls of
mods/base/districts/quarry_town.json). The sign is the pub's own, made up here.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8e8c86", "stone_light": "#a7a49c", "stone_dark": "#4a4844", "slate": "#3d4247",
    "door": "#2f4a3a", "frame": "#e6e1d4", "glass": "#1f2a30", "boards": "#6b5038", "beam": "#3b2c1f",
    "bar": "#4e3524", "bottle": "#3f6a4a", "iron": "#262422", "sign": "#28503c", "sign_white": "#efece2",
    "sign_black": "#151515", "brass": "#b8913a",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("glass", "bottle", "brass") else 0.92)
            for role, colour in COLOURS.items()}


T = 0.5                                # a stone wall's thickness

# ---------------------------------------------------------------------------------------
# The pub.
PUB_W, PUB_D = 15.0, 8.0               # along x, along z (north of the front face)
GROUND = 3.2                           # the bar room's ceiling (the upper floor's top at GROUND + 0.2)
EAVES = 5.9
RISE = 2.8                             # the roof's ridge over the eaves
DOOR_X, DOOR_W, DOOR_H = -2.5, 1.3, 2.3       # the front door, open
BACK_DOOR_X = 4.5                      # the back door to the yard, shut
BAR = (3.0, -6.6, 7.0, 0.7, 1.1)       # the bar counter: middle x, middle z, length, depth, height
WIN_W, WIN_SILL, WIN_HEAD = 1.1, 0.9, 2.2
GROUND_WINDOWS = [-5.8, 1.0, 4.6]
UPPER_WINDOWS = [-5.8, 1.0, 4.6]       # (none over the door: a gap above another in one column fills it; a date stone there)
SIGN_AT = (-4.4, 3.9, 1.05)            # the sign board's middle (x, y, z)

m = start()
p = Build("stone_pub")
W, E, N, S = -PUB_W / 2, PUB_W / 2, -PUB_D, 0.0


def window(b, along, at, mid, y0, outward):
    """A sash window in a wall: the pane (solid, so nobody walks through it), the frame, a
    stone sill and lintel. `outward` is +1 or -1: which side of `at` is outside."""
    yc = y0 + (WIN_SILL + WIN_HEAD) / 2
    hgt = WIN_HEAD - WIN_SILL
    face = at + outward * T / 2
    if along == "x":
        b.box((mid, yc, at), (WIN_W, hgt, 0.05), m["glass"])
        b.hit((mid, yc, at), (WIN_W, hgt, 0.12))
        b.box((mid, yc, face - outward * 0.12), (0.06, hgt, 0.04), m["frame"])
        b.box((mid, yc, face - outward * 0.12), (WIN_W, 0.06, 0.04), m["frame"])
        b.box((mid, y0 + WIN_SILL - 0.06, face), (WIN_W + 0.3, 0.12, 0.2), m["stone_light"])
        b.box((mid, y0 + WIN_HEAD + 0.12, face - outward * 0.02), (WIN_W + 0.4, 0.24, 0.12), m["stone_light"])
    else:
        b.box((at, yc, mid), (0.05, hgt, WIN_W), m["glass"])
        b.hit((at, yc, mid), (0.12, hgt, WIN_W))
        b.box((face, y0 + WIN_SILL - 0.06, mid), (0.2, 0.12, WIN_W + 0.3), m["stone_light"])
        b.box((face - outward * 0.02, y0 + WIN_HEAD + 0.12, mid), (0.12, 0.24, WIN_W + 0.4), m["stone_light"])


def holed(b, along, at, a, c, top, material, gaps, thick=T):
    """A wall like Build.wall, but one that keeps gaps stacked in the same column apart (a
    window over a window, or over a door): Build.wall fills each gap's column below its sill
    and above its head, which closes the other gap in that column."""
    cols = {}
    for mid, width, sill, head in gaps:
        cols.setdefault(round(mid, 3), []).append((sill, head, width))
    pieces = []                                            # (from, to, bottom, top) along the wall
    cursor = a
    for mid in sorted(cols):
        colw = max(w for _, _, w in cols[mid])
        left, right = mid - colw / 2, mid + colw / 2
        if left > cursor:
            pieces.append((cursor, left, 0.0, top))
        y = 0.0
        for sill, head, width in sorted(cols[mid]):
            if sill > y:
                pieces.append((left, right, y, sill))
            if width < colw - 1e-6:
                pieces.append((left, mid - width / 2, sill, head))
                pieces.append((mid + width / 2, right, sill, head))
            y = head
        if y < top:
            pieces.append((left, right, y, top))
        cursor = right
    if cursor < c:
        pieces.append((cursor, c, 0.0, top))
    for p0, p1, y0, y1 in pieces:
        if along == "x":
            b.box(((p0 + p1) / 2, (y0 + y1) / 2, at), (p1 - p0, y1 - y0, thick), material, solid=True)
        else:
            b.box((at, (y0 + y1) / 2, (p0 + p1) / 2), (thick, y1 - y0, p1 - p0), material, solid=True)


# The front wall: the open door, the windows of both floors.
gaps = [(DOOR_X, DOOR_W, 0.0, DOOR_H)] + [(x, WIN_W, WIN_SILL, WIN_HEAD) for x in GROUND_WINDOWS] \
     + [(x, WIN_W, GROUND + 0.2 + WIN_SILL - 0.3, GROUND + 0.2 + WIN_HEAD - 0.4) for x in UPPER_WINDOWS]
holed(p, "x", S - T / 2, W, E, EAVES, m["stone"], gaps)
for x in GROUND_WINDOWS:
    window(p, "x", S - T / 2, x, 0.0, 1)
for x in UPPER_WINDOWS:
    window(p, "x", S - T / 2, x, GROUND + 0.2 - 0.3, 1)
# Fill the upper windows' gaps exactly (the window() pane is the sill-to-head of the ground floor's
# shape; the upper ones are a little shorter): solid panes over the whole gap.
for x in UPPER_WINDOWS:
    y0, y1 = GROUND + 0.2 + WIN_SILL - 0.3, GROUND + 0.2 + WIN_HEAD - 0.4
    p.hit((x, (y0 + y1) / 2, S - T / 2), (WIN_W, y1 - y0, 0.12))
# The doorway: a big lintel stone, a step, jambs of dressed stone.
p.box((DOOR_X, DOOR_H + 0.2, S - 0.02), (DOOR_W + 0.6, 0.4, 0.14), m["stone_light"])
for side in (-1, 1):
    p.box((DOOR_X + side * (DOOR_W / 2 + 0.12), DOOR_H / 2, S - 0.02), (0.24, DOOR_H, 0.12), m["stone_light"])
p.box((DOOR_X, 0.04, S + 0.25), (DOOR_W + 0.4, 0.08, 0.5), m["stone_light"])           # the step (low: walked over)
p.box((DOOR_X, GROUND + 1.3, S + 0.02), (0.9, 0.6, 0.08), m["stone_light"])           # the date stone over the door
p.box((DOOR_X, GROUND + 1.3, S + 0.065), (0.6, 0.05, 0.02), m["stone_dark"])             # its cut line
# The back wall, the back door shut.
p.wall("x", N + T / 2, W, E, EAVES, m["stone"], gaps=[(BACK_DOOR_X, 1.0, 0.0, 2.1), (-3.0, WIN_W, WIN_SILL, WIN_HEAD)], thick=T)
p.box((BACK_DOOR_X, 1.05, N + T / 2), (1.0, 2.1, 0.12), m["door"], solid=True)
window(p, "x", N + T / 2, -3.0, 0.0, -1)
# The gables, a window in the east one upstairs.
p.wall("z", W + T / 2, N + T, S - T, EAVES, m["stone"], thick=T)
p.wall("z", E - T / 2, N + T, S - T, EAVES, m["stone"], gaps=[(-4.0, WIN_W, GROUND + 0.9, GROUND + 2.0)], thick=T)
p.hit((E - T / 2, GROUND + 1.45, -4.0), (0.12, 1.1, WIN_W))
p.box((E - T / 2, GROUND + 1.45, -4.0), (0.05, 1.1, WIN_W), m["glass"])
p.gable((0, EAVES, -PUB_D / 2), (PUB_W + 0.5, PUB_D + 0.6), RISE, m["slate"], ridge="x", ends=m["stone"])
p.box((0, EAVES + RISE + 0.05, -PUB_D / 2), (PUB_W + 0.5, 0.14, 0.3), m["stone_dark"])    # the ridge tiles
# Quoins: lighter dressed stones up the four corners, every other one long.
for x in (W, E):
    for z in (S, N):
        for k in range(9):
            long = k % 2 == 0
            sx = 0.62 if long else 0.36
            y = 0.33 + k * 0.62
            dx = (sx / 2 - 0.02) * (1 if x == W else -1)
            dz = (0.36 / 2 - 0.02) * (1 if z == N else -1)
            p.box((x + dx, y, z - (0.01 if z == S else -0.01)), (sx, 0.56, 0.06), m["stone_light"])
            p.box((x - (0.01 if x == W else -0.01), y, z + dz * (1.7 if not long else 1.0)), (0.06, 0.56, 0.36 if long else 0.62), m["stone_light"])
# Chimneys on the gables.
for x in (W + 0.6, E - 0.6):
    p.box((x, EAVES + RISE + 0.6, -PUB_D / 2), (1.0, 2.2, 1.4), m["stone"], solid=True)
    p.box((x, EAVES + RISE + 1.75, -PUB_D / 2), (1.1, 0.12, 1.5), m["stone_light"])
    for dz in (-0.3, 0.3):
        p.box((x, EAVES + RISE + 2.0, -PUB_D / 2 + dz), (0.3, 0.4, 0.3), m["stone_dark"])
# The upper floor (seen from below as the bar room's ceiling) and the bar room's floor of boards.
p.box((0, GROUND + 0.1, -PUB_D / 2), (PUB_W - 2 * T, 0.2, PUB_D - 2 * T), m["boards"], solid=True)
p.box((0, 0.02, -PUB_D / 2), (PUB_W - 2 * T, 0.04, PUB_D - 2 * T), m["boards"])
for k in range(6):                                        # the beams across the ceiling
    x = W + T + 1.2 + k * (PUB_W - 2 * T - 2.4) / 5
    p.box((x, GROUND - 0.12, -PUB_D / 2), (0.28, 0.24, PUB_D - 2 * T), m["beam"])
# The bar: the counter along the back (solid), its top, a brass rail, the shelf of bottles.
bx, bz, bl_, bd, bh = BAR
p.box((bx, bh / 2, bz), (bl_, bh, bd), m["bar"], solid=True)
p.box((bx, bh + 0.03, bz + 0.05), (bl_ + 0.1, 0.06, bd + 0.2), m["beam"])
p.box((bx, 0.18, bz + bd / 2 + 0.12), (bl_, 0.04, 0.04), m["brass"])
for k in range(3):                                        # the pumps
    p.box((bx - 1.5 + 1.5 * k, bh + 0.3, bz + 0.1), (0.07, 0.5, 0.07), m["brass"])
    p.box((bx - 1.5 + 1.5 * k, bh + 0.6, bz + 0.1), (0.1, 0.16, 0.06), m["sign_white"])
p.box((bx, 1.7, N + T + 0.12), (bl_, 0.05, 0.24), m["beam"])                              # the shelf
p.box((bx, 2.2, N + T + 0.12), (bl_, 0.05, 0.24), m["beam"])
for k in range(28):
    p.box((bx - bl_ / 2 + 0.2 + k * (bl_ - 0.4) / 27, 1.86 + 0.5 * (k % 2), N + T + 0.12), (0.08, 0.26, 0.08), m["bottle"])
# The fireplace in the west gable: the chimney breast, the hearth, a dark firebox.
p.box((W + T + 0.3, GROUND / 2, -PUB_D / 2), (0.6, GROUND, 2.4), m["stone"], solid=True)
p.box((W + T + 0.62, 0.55, -PUB_D / 2), (0.06, 1.0, 1.2), m["stone_dark"])
p.box((W + T + 0.62, 1.15, -PUB_D / 2), (0.12, 0.2, 1.8), m["beam"])                      # the mantel
p.box((W + T + 1.0, 0.05, -PUB_D / 2), (0.8, 0.1, 1.8), m["stone_light"])                 # the hearth stone (low)
# The sign: an iron bracket out of the wall, the board hanging under it, turned to the street.
sx, sy, sz = SIGN_AT
p.box((sx, sy + 0.75, sz / 2), (0.06, 0.06, sz + 0.1), m["iron"], solid=False)
p.beam((sx, sy + 0.25, 0.0), (sx, sy + 0.75, sz * 0.8), 0.05, 0.05, m["iron"])
for dz in (-0.3, 0.3):
    p.box((sx, sy + 0.62, sz + dz), (0.02, 0.26, 0.02), m["iron"])
p.box((sx, sy, sz), (0.08, 1.0, 0.8), m["sign"])
p.box((sx, sy + 0.52, sz), (0.1, 0.05, 0.86), m["sign_white"])
p.box((sx, sy - 0.52, sz), (0.1, 0.05, 0.86), m["sign_white"])
for face in (1, -1):                                      # the same picture on both faces
    x = sx + face * 0.045
    # the plug: a black body, a cord, two brass pins
    p.beam((x, sy - 0.28, sz - 0.22), (x, sy + 0.02, sz + 0.12), 0.02, 0.2, m["sign_black"])
    p.beam((x, sy + 0.02, sz + 0.12), (x, sy + 0.14, sz + 0.26), 0.02, 0.06, m["brass"])
    p.beam((x, sy - 0.06, sz + 0.2), (x, sy + 0.06, sz + 0.34), 0.02, 0.05, m["brass"])
    p.beam((x, sy - 0.28, sz - 0.22), (x, sy - 0.4, sz - 0.34), 0.02, 0.04, m["sign_black"])
    # the feather: a quill crossing it, vanes along it
    p.beam((x * 1.0 + face * 0.005, sy - 0.38, sz + 0.24), (x + face * 0.005, sy + 0.4, sz - 0.2), 0.02, 0.025, m["sign_white"])
    for k in range(6):
        f = 0.25 + 0.11 * k
        cy, cz = sy - 0.38 + 0.78 * f, sz + 0.24 - 0.44 * f
        p.beam((x + face * 0.006, cy, cz), (x + face * 0.006, cy + 0.04, cz - 0.11 + 0.012 * k), 0.02, 0.05, m["sign_white"])
        p.beam((x + face * 0.006, cy, cz), (x + face * 0.006, cy - 0.1 + 0.01 * k, cz - 0.03), 0.02, 0.05, m["sign_white"])

p.done("Stanehollow's pub, the Plug and Feather: two storeys of grey stone, 15 x 8 m, slate roof, chimneys on both gables. "
       "Front door open; the ground floor is one bar room (bar, bottles, fireplace, beams). Back door shut. The sign hangs by the door. "
       "Zero on the ground at the middle of the front face; the pub to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 3.5, -4)))


# ---------------------------------------------------------------------------------------
# A cottage.
COT_W, COT_D = 6.0, 6.5
COT_UP = 2.6                           # the upper floor
COT_EAVES = 4.9
COT_DOOR_X = -1.4

m = start()
c = Build("stone_cottage")
W, E, N, S = -COT_W / 2, COT_W / 2, -COT_D, 0.0
holed(c, "x", S - T / 2, W, E, COT_EAVES, m["stone"],
      gaps=[(COT_DOOR_X, 1.0, 0.0, 2.1), (1.3, WIN_W, WIN_SILL, WIN_HEAD), (-1.4, 0.9, COT_UP + 0.6, COT_UP + 1.7), (1.3, 0.9, COT_UP + 0.6, COT_UP + 1.7)])
c.box((COT_DOOR_X, 1.05, S - T / 2), (1.0, 2.1, 0.12), m["door"], solid=True)
c.box((COT_DOOR_X, 2.28, S - 0.02), (1.5, 0.36, 0.12), m["stone_light"])
c.box((COT_DOOR_X + 0.3, 1.0, S - 0.15), (0.06, 0.06, 0.06), m["brass"])
c.box((COT_DOOR_X, 0.04, S + 0.2), (1.3, 0.08, 0.4), m["stone_light"])
window(c, "x", S - T / 2, 1.3, 0.0, 1)
for x in (-1.4, 1.3):
    y0, y1 = COT_UP + 0.6, COT_UP + 1.7
    c.box((x, (y0 + y1) / 2, S - T / 2), (0.9, y1 - y0, 0.05), m["glass"])
    c.hit((x, (y0 + y1) / 2, S - T / 2), (0.9, y1 - y0, 0.12))
    c.box((x, y0 - 0.06, S), (1.2, 0.12, 0.2), m["stone_light"])
    c.box((x, (y0 + y1) / 2, S - 0.12), (0.05, y1 - y0, 0.04), m["frame"])
c.wall("x", N + T / 2, W, E, COT_EAVES, m["stone"], thick=T, gaps=[(0.8, 0.9, 1.0, 2.0)])
c.hit((0.8, 1.5, N + T / 2), (0.9, 1.0, 0.12))
c.box((0.8, 1.5, N + T / 2), (0.9, 1.0, 0.05), m["glass"])
c.wall("z", W + T / 2, N + T, S - T, COT_EAVES, m["stone"], thick=T)
c.wall("z", E - T / 2, N + T, S - T, COT_EAVES, m["stone"], thick=T)
c.box((0, COT_UP + 0.1, -COT_D / 2), (COT_W - 2 * T, 0.2, COT_D - 2 * T), m["boards"], solid=True)
c.gable((0, COT_EAVES, -COT_D / 2), (COT_W + 0.4, COT_D + 0.5), 2.2, m["slate"], ridge="x", ends=m["stone"])
c.box((0, COT_EAVES + 2.25, -COT_D / 2), (COT_W + 0.4, 0.12, 0.26), m["stone_dark"])
c.box((E - 0.5, COT_EAVES + 2.6, -COT_D / 2), (0.8, 1.6, 1.1), m["stone"], solid=True)
c.box((E - 0.5, COT_EAVES + 3.42, -COT_D / 2), (0.9, 0.1, 1.2), m["stone_light"])
c.box((E - 0.5, COT_EAVES + 3.62, -COT_D / 2), (0.26, 0.3, 0.26), m["stone_dark"])
c.done("A Stanehollow cottage: two low storeys of grey stone, 6 x 6.5 m, door shut, windows to the street, slate roof, a chimney on its east gable. "
       "Zero on the ground at the middle of the front face; the cottage to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 2.6, -3.2)))
