"""Stanehollow's works and shops: the two blocks on the cross's west and south corners (Ada's
design, DEVLOG Windows 84, Part 3: "[71, 55] stanehollow_works: the quarry company's office with
a clock, the institute hall, a mason's yard of headstones and blocks" and "[72, 55]
stanehollow_shops: the co-op store (walked into), a post office, two cottages"; Part 5, items 6
and 7; the PC's item 54).

Run with:  python art/build.py stanehollow_works_shops
Writes five models to mods/base/models/ and their records to art/data/ (the two cottages are
art/stanehollow_pub.py's stone_cottage):

  stone_office       the quarry company's office: two storeys of the town's grey stone, 11 x 8 m,
                     slate roof, and over the door a raised stone front with the clock in it (a
                     cream face, black hands at ten to two, a stone ring). Door shut.
  stone_hall         the institute hall: one tall storey, 12 x 18 m, its gable to the street, a
                     double door (shut) between two tall windows, a name board and a date stone.
  mason_shed         the mason's shed: open to the yard, stone back and sides, a lean-to slate
                     roof on two posts, a stone banker (the mason's bench) inside. 8 x 5 m.
  mason_stones       what stands in the mason's yard: two rows of headstones, a stack of cut
                     blocks, a half-dressed block on trestles. All solid.
  stone_coop         the co-op store, walked into: one storey and a loft, 14 x 10 m, two big shop
                     windows and an open door under a long fascia board; inside, boards, a
                     counter along the back (solid) and a flat ceiling (solid).
  stone_post_office  the post office: two storeys, 7 x 7 m, a shop window, the door shut, a red
                     fascia, and a red post box by the door.

Each: zero on the ground at the middle of the front wall's face, the building to the north (-z),
as art/stanehollow_pub.py. The capitals below are what tools/make_stanehollow_works_shops.py
and tools/stanehollow_works.gd use.
The co-op, the company and the signs are the town's own, made up for it: no real firm's name,
colours or mark.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8e8c86", "stone_light": "#a7a49c", "stone_dark": "#4a4844", "slate": "#3d4247",
    "door": "#2f4a3a", "frame": "#e6e1d4", "glass": "#1f2a30", "boards": "#6b5038", "beam": "#3b2c1f",
    "clock": "#ece6d2", "iron": "#262422", "fascia": "#2c4a6a", "fascia_band": "#efece2",
    "red": "#a8241e", "red_dark": "#5e1410", "goods_a": "#c8a640", "goods_b": "#6a8a4a", "goods_c": "#a05a3a",
    "timber": "#5a4532",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("glass", "clock") else 0.92)
            for role, colour in COLOURS.items()}


T = 0.5                                # a stone wall's thickness
WIN_W, WIN_SILL, WIN_HEAD = 1.1, 0.9, 2.2
m = {}


def pane(b, along, at, mid, y0, y1, width):
    """Glass in a gap: drawn and solid (nobody walks through a window)."""
    yc, h = (y0 + y1) / 2, y1 - y0
    if along == "x":
        b.box((mid, yc, at), (width, h, 0.05), m["glass"])
        b.hit((mid, yc, at), (width, h, 0.12))
    else:
        b.box((at, yc, mid), (0.05, h, width), m["glass"])
        b.hit((at, yc, mid), (0.12, h, width))


def window(b, at, mid, y0, y1, width, outward=1):
    """A window in a wall along x standing at z = at: pane, a glazing bar, stone sill and lintel."""
    pane(b, "x", at, mid, y0, y1, width)
    face = at + outward * T / 2
    b.box((mid, (y0 + y1) / 2, face - outward * 0.12), (0.06, y1 - y0, 0.04), m["frame"])
    b.box((mid, y0 - 0.06, face), (width + 0.3, 0.12, 0.2), m["stone_light"])
    b.box((mid, y1 + 0.12, face - outward * 0.02), (width + 0.4, 0.24, 0.12), m["stone_light"])


def holed(b, along, at, a, c, top, material, gaps, thick=T):
    """A wall that keeps gaps stacked in one column apart (art/stanehollow_pub.py's; Build.wall
    fills each gap's column below its sill and above its head, closing the other)."""
    cols = {}
    for mid, width, sill, head in gaps:
        cols.setdefault(round(mid, 3), []).append((sill, head, width))
    pieces = []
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


def shut_door(b, x, z, w, h):
    b.box((x, h / 2, z), (w, h, 0.12), m["door"], solid=True)
    b.box((x, h + 0.18, z + T / 2 - 0.02), (w + 0.5, 0.36, 0.12), m["stone_light"])
    b.box((x, 0.04, z + T / 2 + 0.2), (w + 0.3, 0.08, 0.4), m["stone_light"])     # the step (low)


def quoins(b, W, E, N, S, top):
    for x in (W, E):
        for z in (S, N):
            for k in range(int(top / 0.62)):
                long = k % 2 == 0
                sx = 0.62 if long else 0.36
                y = 0.33 + k * 0.62
                dx = (sx / 2 - 0.02) * (1 if x == W else -1)
                b.box((x + dx, y, z - (0.01 if z == S else -0.01)), (sx, 0.56, 0.06), m["stone_light"])


def chimney(b, x, y, z):
    b.box((x, y, z), (0.9, 1.8, 1.2), m["stone"], solid=True)
    b.box((x, y + 0.95, z), (1.0, 0.1, 1.3), m["stone_light"])
    b.box((x, y + 1.15, z), (0.26, 0.3, 0.26), m["stone_dark"])


def back_and_gables(b, W, E, N, S, top, back_windows=(), up=None):
    """The back wall (windows shut in glass) and both gables, plain."""
    gaps = [(x, WIN_W, WIN_SILL, WIN_HEAD) for x in back_windows]
    if up is not None:
        gaps += [(x, 0.9, up + 0.6, up + 1.7) for x in back_windows]
    holed(b, "x", N + T / 2, W, E, top, m["stone"], gaps)
    for mid, width, sill, head in gaps:
        pane(b, "x", N + T / 2, mid, sill, head, width)
    b.wall("z", W + T / 2, N + T, S - T, top, m["stone"], thick=T)
    b.wall("z", E - T / 2, N + T, S - T, top, m["stone"], thick=T)


# ---------------------------------------------------------------------------------------
# The quarry company's office, with the clock.
OFF_W, OFF_D = 11.0, 8.0
OFF_UP = 3.0                           # the upper floor
OFF_EAVES = 6.0
OFF_DOOR_X = 0.0
OFF_WINDOWS = [-3.6, 3.6]
CLOCK_Y = OFF_EAVES + 1.25             # the clock face's middle, on the raised front over the door
CLOCK_R = 0.75

m = start()
o = Build("stone_office")
W, E, N, S = -OFF_W / 2, OFF_W / 2, -OFF_D, 0.0
gaps = [(OFF_DOOR_X, 1.2, 0.0, 2.3)] + [(x, WIN_W, WIN_SILL, WIN_HEAD) for x in OFF_WINDOWS] \
     + [(x, WIN_W, OFF_UP + 0.8, OFF_UP + 2.1) for x in OFF_WINDOWS + [OFF_DOOR_X]]
holed(o, "x", S - T / 2, W, E, OFF_EAVES, m["stone"], gaps)
shut_door(o, OFF_DOOR_X, S - T / 2, 1.2, 2.3)
for x in OFF_WINDOWS:
    window(o, S - T / 2, x, WIN_SILL, WIN_HEAD, WIN_W)
for x in OFF_WINDOWS + [OFF_DOOR_X]:
    window(o, S - T / 2, x, OFF_UP + 0.8, OFF_UP + 2.1, WIN_W)
o.box((OFF_DOOR_X, 2.95, S + 0.05), (3.4, 0.5, 0.1), m["iron"])                    # the company's board over the door
o.box((OFF_DOOR_X, 2.95, S + 0.11), (3.1, 0.08, 0.02), m["clock"])
back_and_gables(o, W, E, N, S, OFF_EAVES, back_windows=[-2.5, 2.5], up=OFF_UP)
o.box((0, OFF_UP + 0.1, -OFF_D / 2), (OFF_W - 2 * T, 0.2, OFF_D - 2 * T), m["boards"], solid=True)
o.gable((0, OFF_EAVES, -OFF_D / 2), (OFF_W + 0.4, OFF_D + 0.5), 2.5, m["slate"], ridge="x", ends=m["stone"])
o.box((0, OFF_EAVES + 2.55, -OFF_D / 2), (OFF_W + 0.4, 0.12, 0.26), m["stone_dark"])
quoins(o, W, E, N, S, OFF_EAVES)
chimney(o, W + 0.6, OFF_EAVES + 2.9, -OFF_D / 2)
chimney(o, E - 0.6, OFF_EAVES + 2.9, -OFF_D / 2)
# The raised front over the door: a stone face up through the eaves, a small gable on it, the clock.
o.box((0, OFF_EAVES + 1.0, S - 0.35), (3.2, 2.0, 0.7), m["stone"], solid=True)
o.gable((0, OFF_EAVES + 2.0, S - 0.35), (3.5, 0.9), 0.9, m["slate"], ridge="z", ends=m["stone"])
o.box((0, OFF_EAVES + 2.02, S + 0.02), (3.4, 0.12, 0.08), m["stone_light"])
o.box((0, CLOCK_Y, S + 0.03), (CLOCK_R * 1.5, CLOCK_R * 1.5, 0.04), m["clock"])     # the face: a square and
o.box((0, CLOCK_Y, S + 0.03), (CLOCK_R * 2.0, CLOCK_R * 1.05, 0.04), m["clock"])    # two bars make it round
o.box((0, CLOCK_Y, S + 0.03), (CLOCK_R * 1.05, CLOCK_R * 2.0, 0.04), m["clock"])
for k in range(16):                                                              # the stone ring
    a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
    r = CLOCK_R + 0.08
    o.beam((math.cos(a0) * r, CLOCK_Y + math.sin(a0) * r, S + 0.06), (math.cos(a1) * r, CLOCK_Y + math.sin(a1) * r, S + 0.06),
           0.1, 0.16, m["stone_light"])
for k in range(12):                                                              # the hour marks
    a = 2 * math.pi * k / 12
    o.beam((math.cos(a) * CLOCK_R * 0.78, CLOCK_Y + math.sin(a) * CLOCK_R * 0.78, S + 0.06),
           (math.cos(a) * CLOCK_R * 0.92, CLOCK_Y + math.sin(a) * CLOCK_R * 0.92, S + 0.06), 0.02, 0.05, m["iron"])
for ang, length in ((math.radians(150), 0.45), (math.radians(30), 0.65)):        # ten to two
    o.beam((0, CLOCK_Y, S + 0.07), (math.cos(ang) * length, CLOCK_Y + math.sin(ang) * length, S + 0.07), 0.02, 0.06, m["iron"])
o.done("Stanehollow's quarry company office: two storeys of grey stone, 11 x 8 m, slate roof; over the shut door a raised stone front "
       "with the clock (ten to two). Zero on the ground at the middle of the front face; the office to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 10), ("back", 200, 12)), middle=bl((0, 3.8, -4)))


# ---------------------------------------------------------------------------------------
# The institute hall: its gable to the street.
HALL_W, HALL_D = 12.0, 18.0
HALL_EAVES = 5.2
HALL_RISE = 4.0
HALL_DOOR_W = 2.0
HALL_WINDOWS = [-3.6, 3.6]

m = start()
h = Build("stone_hall")
W, E, N, S = -HALL_W / 2, HALL_W / 2, -HALL_D, 0.0
gaps = [(0.0, HALL_DOOR_W, 0.0, 2.8)] + [(x, 1.3, 1.2, 4.2) for x in HALL_WINDOWS]
holed(h, "x", S - T / 2, W, E, HALL_EAVES, m["stone"], gaps)
h.box((0, 1.4, S - T / 2), (HALL_DOOR_W, 2.8, 0.12), m["door"], solid=True)
h.box((0, 1.4, S - T / 2 + 0.07), (0.04, 2.8, 0.02), m["beam"])                   # the double door's meeting
h.box((0, 3.05, S - 0.02), (HALL_DOOR_W + 0.7, 0.5, 0.14), m["stone_light"])
h.box((0, 0.05, S + 0.3), (HALL_DOOR_W + 0.8, 0.1, 0.6), m["stone_light"])
for x in HALL_WINDOWS:
    window(h, S - T / 2, x, 1.2, 4.2, 1.3)
    h.box((x, 2.7, S - T / 2 - 0.12 + 0.25), (1.3, 0.06, 0.04), m["frame"])
h.box((0, 4.3, S + 0.06), (4.2, 0.6, 0.1), m["fascia"])                           # the name board
h.box((0, 4.3, S + 0.12), (3.8, 0.1, 0.02), m["fascia_band"])
h.box((0, HALL_EAVES + 1.6, S + 0.25), (1.0, 0.6, 0.08), m["stone_light"])         # the date stone in the gable (its face at S + 0.2)
h.box((0, HALL_EAVES + 1.6, S + 0.295), (0.7, 0.05, 0.02), m["stone_dark"])
# The front gable's stone (gable() with ends draws it), the back with two windows, the long sides with four each.
holed(h, "x", N + T / 2, W, E, HALL_EAVES, m["stone"], [(x, 1.3, 1.6, 4.2) for x in HALL_WINDOWS])
for x in HALL_WINDOWS:
    pane(h, "x", N + T / 2, x, 1.6, 4.2, 1.3)
side = [(z, 1.2, 1.6, 4.2) for z in (-3.5, -7.5, -11.5, -15.0)]
for xx in (W + T / 2, E - T / 2):
    holed(h, "z", xx, N + T, S - T, HALL_EAVES, m["stone"], side)
    for z, w, s0, s1 in side:
        pane(h, "z", xx, z, s0, s1, w)
h.gable((0, HALL_EAVES, -HALL_D / 2), (HALL_W + 0.5, HALL_D + 0.4), HALL_RISE, m["slate"], ridge="z", ends=m["stone"])
h.box((0, HALL_EAVES + HALL_RISE + 0.05, -HALL_D / 2), (0.3, 0.14, HALL_D + 0.4), m["stone_dark"])
h.box((0, 0.02, -HALL_D / 2), (HALL_W - 2 * T, 0.04, HALL_D - 2 * T), m["boards"])
quoins(h, W, E, N, S, HALL_EAVES)
h.done("Stanehollow's institute hall: one tall storey of grey stone, 12 x 18 m, its gable to the street, a double door (shut) between "
       "two tall windows, a name board and a date stone. Zero on the ground at the middle of the front face; the hall to the north. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 20, 10), ("back", 200, 12)), middle=bl((0, 4.0, -9)))


# ---------------------------------------------------------------------------------------
# The mason's shed: open to the yard (its front), stone back and sides, a lean-to roof.
SHED_W, SHED_D = 8.0, 5.0
SHED_BACK_H, SHED_FRONT_H = 3.6, 2.8

m = start()
s = Build("mason_shed")
W, E, N, S = -SHED_W / 2, SHED_W / 2, -SHED_D, 0.0
s.wall("x", N + T / 2, W, E, SHED_BACK_H, m["stone"], thick=T)
for xx in (W + T / 2, E - T / 2):
    s.wall("z", xx, N + T, S, SHED_FRONT_H, m["stone"], thick=T)
for x in (W + 2.6, E - 2.6):                                                       # two posts
    s.box((x, SHED_FRONT_H / 2, S - 0.2), (0.25, SHED_FRONT_H, 0.25), m["timber"], solid=True)
s.box((0, SHED_FRONT_H + 0.1, S - 0.2), (SHED_W, 0.22, 0.25), m["timber"])
s.beam((0, SHED_FRONT_H + 0.25, S + 0.4), (0, SHED_BACK_H + 0.25, N - 0.3), SHED_W + 0.4, 0.14, m["slate"], solid=True)
s.box((0.5, 0.45, N + 1.6), (3.0, 0.9, 1.0), m["stone_light"], solid=True)         # the banker
s.box((0.5, 1.1, N + 1.6), (0.8, 0.4, 0.5), m["stone"], solid=True)                # a stone on it
s.box((-2.6, 0.02, -SHED_D / 2), (2.4, 0.04, SHED_D - 1.0), m["stone_dark"])
s.done("Stanehollow's mason's shed: open to the yard, stone back and sides, a lean-to slate roof on two posts, a stone banker inside. "
       "8 x 5 m. Zero on the ground at the middle of its open front; the shed to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 1.8, -2.5)))


# ---------------------------------------------------------------------------------------
# What stands in the mason's yard. Zero at the middle of the front row.
STONES_ROWS = (0.0, -2.2)              # the two rows of headstones, along x
STONES_X = [-3.0, -1.8, -0.6, 0.6, 1.8, 3.0]
BLOCKS_AT = (6.0, -1.0)                # the stack of cut blocks (x, z)

m = start()
st = Build("mason_stones")
for r, z in enumerate(STONES_ROWS):
    for k, x in enumerate(STONES_X):
        hgt = 0.9 + 0.15 * ((k + r) % 3)
        st.box((x, hgt / 2, z), (0.7, hgt, 0.14), m["stone_light"] if (k + r) % 2 else m["stone"], solid=True)
        st.box((x, hgt + 0.06, z), (0.5, 0.12, 0.14), m["stone_light"], solid=True)    # a rounded-ish top
        st.box((x, 0.08, z + 0.1), (0.8, 0.16, 0.34), m["stone_dark"], solid=True)      # its foot
bx, bz = BLOCKS_AT
for k, (dx, dy, dz) in enumerate(((0, 0, 0), (1.25, 0, 0), (0, 0, 1.05), (1.25, 0, 1.05), (0.6, 1, 0.5))):
    st.box((bx + dx, 0.5 + dy, bz + dz), (1.2, 1.0, 1.0), m["stone"] if k % 2 else m["stone_light"], solid=True)
for dx in (-0.9, 0.9):                                                               # trestles and a half-dressed block
    st.box((-6.0 + dx, 0.45, -1.0), (0.12, 0.9, 1.0), m["timber"], solid=True)
st.box((-6.0, 1.2, -1.0), (2.2, 0.6, 0.9), m["stone"], solid=True)
st.box((-6.6, 1.55, -1.0), (0.9, 0.1, 0.9), m["stone_light"])
st.done("Stanehollow's mason's yard: two rows of headstones, a stack of cut blocks, a block on trestles. All solid. "
        "Zero at the middle of the front row of headstones. Solid shape: 'solid-colonly'.",
        shots=(("front", 25, 20), ("back", 205, 20)), middle=bl((0, 0.8, -1)))


# ---------------------------------------------------------------------------------------
# The co-op store, walked into.
COOP_W, COOP_D = 14.0, 10.0
COOP_CEIL = 3.6                        # the shop's ceiling (the loft's floor)
COOP_EAVES = 4.8
COOP_DOOR_X, COOP_DOOR_W, COOP_DOOR_H = 0.0, 1.5, 2.4
COOP_WINDOWS = [(-4.2, 4.2), (4.2, 4.2)]   # shop windows: middle x, width (sill 0.6, head 2.7)
COUNTER = (0.0, -7.6, 8.0, 0.8, 1.0)   # the counter: middle x, middle z, length, depth, height

m = start()
c = Build("stone_coop")
W, E, N, S = -COOP_W / 2, COOP_W / 2, -COOP_D, 0.0
gaps = [(COOP_DOOR_X, COOP_DOOR_W, 0.0, COOP_DOOR_H)] + [(x, w, 0.6, 2.7) for x, w in COOP_WINDOWS]
holed(c, "x", S - T / 2, W, E, COOP_EAVES, m["stone"], gaps)
for x, w in COOP_WINDOWS:
    pane(c, "x", S - T / 2, x, 0.6, 2.7, w)
    for k in (-1, 1):
        c.box((x + k * w / 6, 1.65, S - 0.13), (0.06, 2.1, 0.04), m["frame"])
    c.box((x, 0.55, S + 0.05), (w + 0.2, 0.12, 0.3), m["stone_light"])
for k in (-1, 1):
    c.box((COOP_DOOR_X + k * (COOP_DOOR_W / 2 + 0.12), COOP_DOOR_H / 2, S - 0.02), (0.24, COOP_DOOR_H, 0.12), m["stone_light"])
c.box((COOP_DOOR_X, 0.04, S + 0.25), (COOP_DOOR_W + 0.4, 0.08, 0.5), m["stone_light"])    # the step (low)
c.box((0, 3.2, S + 0.08), (COOP_W - 0.6, 0.7, 0.16), m["fascia"])                        # the fascia over the whole front
c.box((0, 3.2, S + 0.17), (COOP_W - 1.2, 0.12, 0.02), m["fascia_band"])
c.box((0, 3.52, S + 0.17), (COOP_W - 0.6, 0.05, 0.02), m["fascia_band"])
back_and_gables(c, W, E, N, S, COOP_EAVES, back_windows=[-4.5])
c.box((4.5, 1.05, N + T / 2), (1.0, 2.1, 0.12), m["door"], solid=True)                   # the back door, shut, in the wall
c.box((0, COOP_CEIL + 0.1, -COOP_D / 2), (COOP_W - 2 * T, 0.2, COOP_D - 2 * T), m["boards"], solid=True)
c.box((0, 0.02, -COOP_D / 2), (COOP_W - 2 * T, 0.04, COOP_D - 2 * T), m["boards"])
c.gable((0, COOP_EAVES, -COOP_D / 2), (COOP_W + 0.4, COOP_D + 0.5), 2.6, m["slate"], ridge="x", ends=m["stone"])
c.box((0, COOP_EAVES + 2.65, -COOP_D / 2), (COOP_W + 0.4, 0.12, 0.26), m["stone_dark"])
quoins(c, W, E, N, S, COOP_EAVES)
chimney(c, E - 0.6, COOP_EAVES + 3.0, -COOP_D / 2)
cx, cz, cl, cd, chh = COUNTER
c.box((cx, chh / 2, cz), (cl, chh, cd), m["timber"], solid=True)
c.box((cx, chh + 0.03, cz), (cl + 0.1, 0.06, cd + 0.1), m["beam"])
for k in range(3):                                                                   # shelves of goods behind it
    y = 1.0 + 0.55 * k
    c.box((0, y, N + T + 0.2), (COOP_W - 2 * T - 0.4, 0.05, 0.4), m["beam"])
    for j in range(22):
        x = W + T + 0.6 + j * (COOP_W - 2 * T - 1.2) / 21
        c.box((x, y + 0.18, N + T + 0.2), (0.22, 0.3, 0.22), m[("goods_a", "goods_b", "goods_c")[(j + k) % 3]])
for k in range(5):                                                                   # ceiling lamps' roses
    c.box((W + 2.5 + k * 2.25, COOP_CEIL - 0.05, -COOP_D / 2), (0.3, 0.1, 0.3), m["frame"])
c.done("Stanehollow's co-op store, walked into: one storey and a loft of grey stone, 14 x 10 m, two shop windows and an open door "
       "under a long fascia; inside, a counter along the back and shelves of goods. Zero on the ground at the middle of the front face; "
       "the store to the north. Solid shape: 'solid-colonly'.", shots=(("front", 20, 10), ("back", 200, 12)), middle=bl((0, 2.8, -5)))


# ---------------------------------------------------------------------------------------
# The post office.
PO_W, PO_D = 7.0, 7.0
PO_UP = 2.8
PO_EAVES = 5.4
PO_DOOR_X = 2.0
PO_WINDOW = (-1.2, 2.6)                # the shop window: middle x, width (sill 0.7, head 2.4)
POST_BOX = (3.4, 0.6)                  # the post box: x, z in front of the face

m = start()
po = Build("stone_post_office")
W, E, N, S = -PO_W / 2, PO_W / 2, -PO_D, 0.0
gaps = [(PO_DOOR_X, 1.0, 0.0, 2.1), (PO_WINDOW[0], PO_WINDOW[1], 0.7, 2.4), (-1.2, 0.9, PO_UP + 0.6, PO_UP + 1.7), (2.0, 0.9, PO_UP + 0.6, PO_UP + 1.7)]
holed(po, "x", S - T / 2, W, E, PO_EAVES, m["stone"], gaps)
shut_door(po, PO_DOOR_X, S - T / 2, 1.0, 2.1)
pane(po, "x", S - T / 2, PO_WINDOW[0], 0.7, 2.4, PO_WINDOW[1])
po.box((PO_WINDOW[0], 0.62, S + 0.05), (PO_WINDOW[1] + 0.2, 0.12, 0.3), m["stone_light"])
for x in (-1.2, 2.0):
    window(po, S - T / 2, x, PO_UP + 0.6, PO_UP + 1.7, 0.9)
po.box((0, 2.62, S + 0.08), (PO_W - 0.4, 0.42, 0.14), m["red"])                     # the fascia
po.box((0, 2.62, S + 0.16), (PO_W - 1.0, 0.08, 0.02), m["fascia_band"])
back_and_gables(po, W, E, N, S, PO_EAVES, back_windows=[0.0], up=PO_UP)
po.box((0, PO_UP + 0.1, -PO_D / 2), (PO_W - 2 * T, 0.2, PO_D - 2 * T), m["boards"], solid=True)
po.gable((0, PO_EAVES, -PO_D / 2), (PO_W + 0.4, PO_D + 0.5), 2.3, m["slate"], ridge="x", ends=m["stone"])
po.box((0, PO_EAVES + 2.35, -PO_D / 2), (PO_W + 0.4, 0.12, 0.26), m["stone_dark"])
chimney(po, W + 0.5, PO_EAVES + 2.7, -PO_D / 2)
pbx, pbz = POST_BOX
po.box((pbx, 0.7, pbz), (0.5, 1.4, 0.5), m["red"], solid=True)                     # the post box
po.box((pbx, 1.47, pbz), (0.6, 0.14, 0.6), m["red_dark"])
po.box((pbx, 1.12, pbz + 0.26), (0.32, 0.05, 0.02), m["iron"])                       # its slot
po.box((pbx, 0.03, pbz), (0.6, 0.06, 0.6), m["iron"])
po.done("Stanehollow's post office: two storeys of grey stone, 7 x 7 m, a shop window, the door shut, a red fascia, a red post box "
        "by the door. Zero on the ground at the middle of the front face; the post office to the north. Solid shape: 'solid-colonly'.",
        shots=(("front", 25, 10), ("back", 205, 12)), middle=bl((0, 2.8, -3.5)))
