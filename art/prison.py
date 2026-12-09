"""Wyrlstone State Prison: the state's maximum-security prison on open land west of the ring, beside
Megacorp's robot works (the PC's item 331; walaby, 2026-12-08: "if we want consequences, we will need
a prison. why dont we pit it here near the robot factory?"; "the prison is for capital crimes").
Grim and plain: grey concrete, steel, the state's dark green and its mark, razor wire.

Run with:  python art/build.py prison
Writes these models to mods/base/models/ and their records to art/data/:

  prison_cellblock   a cell block, walked into: 64 x 30 m, 11 m high, three tiers of cells (2.6 m
                     wide, 3 m deep) along both long walls round a hall open to the roof, galleries
                     with rails on the upper two tiers, stairs at the west end, a door in each end
                     wall, a strip of rooflight. Zero at the middle of its south face; the block north.
  prison_gatehouse   the gatehouse: 30 x 16 m, two storeys, with the sally port through its middle (a
                     bay 8 m wide and 5 m high, its outer and inner steel gates drawn raised), a
                     control room glazed over it, the state's mark and the prison's name on its
                     front. Zero at its middle on the ground; the way through runs along x.
  prison_house_*     the low blocks, each a solid box with slit windows, a flat roof, a green band and
                     its name in strokes over its door: canteen, workshop (MEGACORP over its loading
                     door: the inmates make parts for the works next door), infirmary, governor
                     (the governor's office and admin, three storeys), laundry (with a lean-to whose
                     roof is 2.3 m, climbed from a skip), visitors (the visitors' block, its door
                     to the car park). Zero at the middle of the front (south) face; the block north.
  prison_chapel      the chapel: 18 x 12 m, a pitched roof, a short square tower. Same zero.
  prison_tower       a watchtower: a concrete shaft 2.4 m square, a glazed cab 4 m square at 9 m
                     with a gallery and a rail, a flat roof. The searchlight is the block scene's
                     (a turning light). Zero on the ground at its middle.
  prison_fence       10 m of the perimeter fence: chain-link 3.8 m high on steel posts, a coil of
                     razor wire along the top. Solid as one panel 3.8 m high (climbed from a bin:
                     the climb's "most" is 2.4 m). Zero at its middle on the ground, along x.
  prison_court       a basketball court, 28 x 15 m, painted, a hoop at each end. Zero at its middle.
  prison_weights     the yard's weights: four benches with bars and a rack of plates, on a slab.
  prison_bin         a steel bin 2.2 x 1.5 m and 1.5 m high: the step up to the fence or a roof.
  prison_grate       a drain grate in the yard, 1.2 m square (drawn only).
  prison_staff       a staff house outside the wire: 9 x 8 m, one storey and a pitched roof.
  prison_stop        the prison bus's stop: a shelter and a pole with its plate.
  prison_sign        the sign at the road: a low concrete wall with the state's mark, WYRLSTONE and
                     STATE PRISON on both faces. Zero on the ground at its middle; faces north/south.

The colours are here (COLOURS): the state's own, not a company's. The name and the mark are made up.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9c9a94", "concrete_dark": "#6f6e6a", "slab": "#85847f", "roof": "#4b4d4f", "green": "#2f4a3a",
    "gold": "#c9a54a", "white": "#e4e2dc", "glass": "#232c31", "steel": "#8e9497", "steel_dark": "#3d4245",
    "bars": "#55595c", "wire": "#a9aeb0", "door": "#56605a", "paint_court": "#7a4e3a", "line": "#e9e6dc",
    "rubber": "#1c1c1d", "yellow": "#d8b23a", "red": "#9e2f28", "brick": "#7a5a4a", "tile": "#5a3f36",
    "grass": "#5b6b3f", "black": "#1e2022", "mattress": "#6a7a86",
}
GLOSSY = ("glass", "steel", "gold")


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.85) for role, colour in COLOURS.items()}


LETTERS = {
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "B": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (3.5, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "D": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (4, 4.5)), ((4, 4.5), (4, 1.5)), ((4, 1.5), (3, 0)), ((3, 0), (0, 0))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "F": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 3), (3, 3))],
    "G": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 3)), ((4, 3), (2, 3))],
    "H": [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 3), (4, 3))],
    "I": [((2, 0), (2, 6)), ((1, 6), (3, 6)), ((1, 0), (3, 0))],
    "K": [((0, 0), (0, 6)), ((0, 3), (4, 6)), ((0, 3), (4, 0))],
    "L": [((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "N": [((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))],
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "U": [((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 6))],
    "V": [((0, 6), (2, 0)), ((2, 0), (4, 6))],
    "W": [((0, 6), (1, 0)), ((1, 0), (2, 3)), ((2, 3), (3, 0)), ((3, 0), (4, 6))],
    "Y": [((0, 6), (2, 3)), ((4, 6), (2, 3)), ((2, 3), (2, 0))],
    " ": [],
}


def word(b, mat, text, centre, right, unit, tube):
    """`text` in strokes on a face: `centre` its middle (x, y, z), `right` the reader's right (dx, dz)."""
    wide = (len(text) * 4 + (len(text) - 1) * 1.5) * unit

    def at(u, v):
        a = u * unit - wide / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    for n, ch in enumerate(text):
        for (ua, va), (ub, vb) in LETTERS[ch]:
            b.beam(at(n * 5.5 + ua, va), at(n * 5.5 + ub, vb), tube, tube, mat)


def seal(b, m, c, n, r, depth=0.1):
    """The state's mark (made up): a dark green disc, a gold ring, a five-pointed gold star."""
    cx, cy, cz = c
    nx, nz = n
    rx, rz = -nz, nx
    steps = 18
    disc = [(r * math.cos(2 * math.pi * i / steps), cy + r * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
    b.extrude([(cx - nx * depth, cz - nz * depth), (cx, cz)], disc, m["green"])
    off = 0.02 + r * 0.02

    def at(u, v):
        return (cx + rx * u + nx * off, cy + v, cz + rz * u + nz * off)

    t = r * 0.07
    rr = r * 0.85
    pts = [at(rr * math.cos(2 * math.pi * i / steps), rr * math.sin(2 * math.pi * i / steps)) for i in range(steps + 1)]
    for a, z in zip(pts, pts[1:]):
        b.beam(a, z, t, t, m["gold"])
    star = []
    for k in range(10):
        ang = math.pi / 2 + k * math.pi / 5
        rad = r * (0.55 if k % 2 == 0 else 0.22)
        star.append(at(rad * math.cos(ang), rad * math.sin(ang)))
    star.append(star[0])
    for a, z in zip(star, star[1:]):
        b.beam(a, z, r * 0.08, r * 0.08, m["gold"])


def windows(b, m, w, d, floors, fh, every=3.0, slit=0.5):
    """Slit windows with bars on all four faces of a block w x d, its front at z 0."""
    for f in range(floors):
        y = f * fh + fh * 0.6
        k = -w / 2 + every / 2
        while k < w / 2:
            for z in (0.04, -d - 0.04):
                b.box((k, y, z), (slit, 1.2, 0.06), m["glass"])
            k += every
        k = -d + every / 2
        while k < 0:
            for x in (-w / 2 - 0.04, w / 2 + 0.04):
                b.box((x, y, k), (0.06, 1.2, slit), m["glass"])
            k += every


def door(b, m, x, z, wide=1.4, tall=2.4):
    b.box((x, tall / 2, z + 0.05), (wide, tall, 0.1), m["door"])
    b.box((x, tall + 0.4, z + 0.8), (wide + 1.2, 0.15, 1.6), m["concrete_dark"])


# ---------------------------------------------------------------------------------------
# The cell block: tiers of cells round a central hall, walked into.
CB_W, CB_D, TIER, TIERS = 64.0, 30.0, 3.2, 3
CB_H = TIER * TIERS + 1.6
CELL_W, CELL_D, GALLERY = 2.6, 3.0, 1.8
STAIR_X = -CB_W / 2 + 4.0          # the stairs run up along the west end wall's inside
END_DOOR = (-CB_D / 2, 2.4, 2.6)   # a door in each end wall: middle z, wide, tall

m = start()
c = Build("prison_cellblock")
W2 = CB_W / 2
c.box((0, 0.05, -CB_D / 2), (CB_W, 0.1, CB_D), m["slab"])
c.wall("x", 0.0, -W2, W2, CB_H, m["concrete"], gaps=[(0.0, 2.4, 0.0, 2.6)], thick=0.5)                 # the front, its door
c.wall("x", -CB_D, -W2, W2, CB_H, m["concrete"], thick=0.5)
c.wall("z", -W2, -CB_D, 0.0, CB_H, m["concrete"], gaps=[(END_DOOR[0], END_DOOR[1], 0.0, END_DOOR[2])], thick=0.5)
c.wall("z", W2, -CB_D, 0.0, CB_H, m["concrete"], gaps=[(END_DOOR[0], END_DOOR[1], 0.0, END_DOOR[2])], thick=0.5)
c.box((0, CB_H + 0.25, -CB_D / 2), (CB_W + 0.6, 0.5, CB_D + 0.6), m["roof"], solid=True)
c.box((0, CB_H + 0.55, -CB_D / 2), (CB_W - 12.0, 0.2, 3.0), m["glass"])                                 # the rooflight over the hall
for z in (0.3, -CB_D - 0.3):
    c.box((0, CB_H - 0.6, z), (CB_W + 0.6, 0.6, 0.1), m["green"])
windows(c, m, CB_W, CB_D, TIERS, TIER, every=CELL_W, slit=0.32)
door(c, m, 0.0, 0.0, 2.4, 2.6)
seal(c, m, (-W2 + 4.0, CB_H - 2.2, 0.3), (0, 1), 1.0)
word(c, m["white"], "BLOCK", (8.0, CB_H - 2.2, 0.3), (1, 0), 0.16, 0.1)
x0 = STAIR_X + 4.0                  # the cells run from here to the east end
n_cells = int((W2 - 0.5 - x0) / CELL_W)
for side, zwall in ((1, 0.0), (-1, -CB_D)):          # side 1: the south row (cells' backs on the front wall)
    front = zwall - side * (0.25 + CELL_D)            # the cells' barred fronts
    for t in range(TIERS):
        y0 = t * TIER
        if t > 0:                                     # the floor of this tier's cells, and its gallery
            c.box(((x0 + W2) / 2, y0 - 0.1, zwall - side * (0.25 + (CELL_D + GALLERY) / 2)), (W2 - x0, 0.2, CELL_D + GALLERY),
                  m["slab"], solid=True)
            gz = front - side * GALLERY
            c.box(((x0 + W2) / 2, y0 + 1.0, gz), (W2 - x0, 0.06, 0.06), m["steel"])                     # the gallery's rail
            c.box(((x0 + W2) / 2, y0 + 0.5, gz), (W2 - x0, 1.0, 0.08), m["bars"], solid=True, seen=False)
            for k in range(int((W2 - x0) / 2.0) + 1):
                c.box((x0 + k * 2.0, y0 + 0.5, gz), (0.05, 1.0, 0.05), m["steel"])
        for k in range(n_cells + 1):                  # the walls between the cells
            x = x0 + k * CELL_W
            c.box((x, y0 + TIER / 2 - 0.1, zwall - side * (0.25 + CELL_D / 2)), (0.2, TIER - 0.2, CELL_D), m["concrete"], solid=True)
        for k in range(n_cells):
            xm = x0 + (k + 0.5) * CELL_W
            c.box((xm, y0 + 0.5, zwall - side * 0.85), (1.9, 0.12, 0.8), m["mattress"])                # a bunk
            c.box((xm, y0 + TIER - 0.25, front), (CELL_W, 0.1, 0.1), m["bars"])
            for b_ in range(5):                       # the bars, a door's width left open in the third cell of each four
                bx = xm - CELL_W / 2 + 0.3 + b_ * 0.5
                if k % 4 == 2 and b_ >= 3:
                    continue
                c.box((bx, y0 + (TIER - 0.3) / 2, front), (0.05, TIER - 0.3, 0.05), m["bars"])
            if k % 4 != 2:
                c.box((xm, y0 + 1.4, front), (CELL_W - 0.2, 2.8, 0.06), m["bars"], solid=True, seen=False)
# the stairs: up the west end, two flights to the galleries
for t in range(TIERS - 1):
    steps = 16
    rise = TIER / steps
    for s in range(steps):
        z = -CB_D / 2 + (-1 if t % 2 == 0 else 1) * (-6.0 + s * 0.3)
        c.box((STAIR_X, t * TIER + rise * (s + 0.5), z), (2.4, rise, 0.3), m["concrete_dark"], solid=True)
    lz = -CB_D / 2 + (-1 if t % 2 == 0 else 1) * (-6.0 + steps * 0.3 + 1.0)
    c.box((STAIR_X + 1.0, (t + 1) * TIER - 0.1, lz), (4.4, 0.2, 2.2), m["slab"], solid=True)                 # the landing, joined to the galleries
    for side, zwall in ((1, 0.0), (-1, -CB_D)):
        c.box(((STAIR_X + x0) / 2 + 0.6, (t + 1) * TIER - 0.1, zwall - side * (0.25 + (CELL_D + GALLERY) / 2)),
              (x0 - STAIR_X + 1.2, 0.2, CELL_D + GALLERY), m["slab"], solid=True)
    c.box((STAIR_X, (t + 1) * TIER - 0.1, -CB_D / 2), (2.4, 0.2, CB_D - 2 * (0.25 + CELL_D + GALLERY)), m["slab"], solid=True)
for x in range(-24, 30, 8):                           # lamps under the roof over the hall
    c.box((x, CB_H - 0.4, -CB_D / 2), (1.2, 0.2, 0.5), m["white"])
c.box((14.0, 0.45, -CB_D / 2), (6.0, 0.9, 1.0), m["steel"], solid=True)                                   # a steel table, bolted down
for dz in (-1.2, 1.2):
    c.box((14.0, 0.25, -CB_D / 2 + dz), (6.0, 0.5, 0.4), m["steel"], solid=True)
c.done("Wyrlstone's cell block, walked into: 64 x 30 m, three tiers of cells along both long walls round a hall open to the roof, galleries "
       "with rails, stairs at the west end, a door in each end and in front. Zero at the middle of its south face; the block north. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 30, 20), ("back", 210, 20)), middle=bl((0, 5, -15)))


# ---------------------------------------------------------------------------------------
# The gatehouse and its sally port.
GH_W, GH_D, GH_H = 30.0, 16.0, 8.0
PORT_W, PORT_H = 8.0, 5.0
m = start()
g = Build("prison_gatehouse")
for sgn in (-1, 1):                                    # the two halves either side of the port (the way through runs along x)
    zc = sgn * (PORT_W / 2 + (GH_W / 2 - PORT_W / 2) / 2)
    g.box((0, GH_H / 2, zc), (GH_D, GH_H, GH_W / 2 - PORT_W / 2), m["concrete"], solid=True)
    for x in (-GH_D / 2 - 0.04, GH_D / 2 + 0.04):
        for k in range(3):
            g.box((x, 5.6, zc + (k - 1) * 3.0), (0.06, 1.2, 0.5), m["glass"])
g.box((0, PORT_H + (GH_H - PORT_H) / 2, 0), (GH_D, GH_H - PORT_H, PORT_W), m["concrete"], solid=True)    # over the port
g.box((-GH_D / 2 - 0.05, 6.4, 0), (0.1, 1.8, PORT_W + 4.0), m["glass"])                                 # the control room's glass
g.box((GH_D / 2 + 0.05, 6.4, 0), (0.1, 1.8, PORT_W + 4.0), m["glass"])
g.box((0, GH_H + 0.2, 0), (GH_D + 0.6, 0.4, GH_W + 0.6), m["roof"], solid=True)
for x in (-GH_D / 2 - 0.1, GH_D / 2 + 0.1):
    g.box((x, GH_H - 0.4, 0), (0.1, 0.5, GH_W + 0.6), m["green"])
for x in (-GH_D / 2 + 0.4, GH_D / 2 - 0.4):            # the two steel gates, raised into the frame
    g.box((x, PORT_H - 0.5, 0), (0.3, 1.0, PORT_W - 0.2), m["steel_dark"])
    for s in (-1, 1):
        g.box((x, PORT_H / 2, s * (PORT_W / 2 - 0.2)), (0.5, PORT_H, 0.4), m["yellow"])
g.box((0, 0.04, 0), (GH_D, 0.08, PORT_W), m["slab"])
for k in range(5):                                     # yellow lines across the port: stop here
    g.box((-GH_D / 2 + 2.0 + k * 3.0, 0.09, 0), (0.25, 0.02, PORT_W - 0.5), m["yellow"])
seal(g, m, (-GH_D / 2 - 0.15, 6.4, -11.0), (-1, 0), 1.0)
word(g, m["white"], "WYRLSTONE", (-GH_D / 2 - 0.2, PORT_H + 0.6, 0.0), (0, 1), 0.14, 0.09)
g.box((-GH_D / 2 - 0.12, PORT_H + 0.6, 0.0), (0.06, 1.2, PORT_W + 1.0), m["green"])
g.done("Wyrlstone's gatehouse: 30 x 16 m, two storeys, the sally port through its middle (8 m wide, 5 m high, its two gates raised), a "
       "glazed control room over it, the state's mark and WYRLSTONE on its outer face (-x). Zero at its middle on the ground; the way "
       "through runs along x. Solid shape: 'solid-colonly'.", shots=(("front", 290, 16), ("back", 110, 16)), middle=bl((0, 4, 0)))


# ---------------------------------------------------------------------------------------
# The low blocks.
HOUSES = {   # name: (wide, deep, floors, label, extras)
    "canteen": (40.0, 24.0, 1, "CANTEEN", ()),
    "workshop": (48.0, 28.0, 1, "WORKSHOP", ("loading",)),
    "infirmary": (30.0, 18.0, 2, "INFIRMARY", ("red",)),
    "governor": (32.0, 16.0, 3, "GOVERNOR", ("seal",)),
    "laundry": (30.0, 18.0, 1, "LAUNDRY", ("leanto", "flue")),
    "visitors": (26.0, 16.0, 1, "VISITORS", ("seal",)),
}
FH = 4.0
for name, (w, d, floors, label, extras) in HOUSES.items():
    m = start()
    h = Build("prison_house_" + name)
    top = floors * FH + 0.6
    h.box((0, top / 2, -d / 2), (w, top, d), m["concrete"], solid=True)
    h.box((0, top + 0.2, -d / 2), (w + 0.4, 0.4, d + 0.4), m["roof"])
    for z in (0.06, -d - 0.06):
        h.box((0, top - 0.5, z), (w + 0.1, 0.5, 0.1), m["green"])
    windows(h, m, w, d, floors, FH, every=3.0, slit=0.4)
    door(h, m, -w / 4, 0.0, 1.6)
    word(h, m["white"], label, (-w / 4, 3.4, 0.12), (1, 0), 0.09, 0.06)
    if "seal" in extras:
        seal(h, m, (w / 4, top - 2.0, 0.12), (0, 1), 0.9)
    if "red" in extras:                                   # a red cross by the infirmary's door
        h.box((-w / 4 + 3.0, 2.4, 0.1), (0.3, 1.0, 0.06), m["red"])
        h.box((-w / 4 + 3.0, 2.4, 0.1), (1.0, 0.3, 0.06), m["red"])
    if "loading" in extras:                               # the loading door, MEGACORP over it: what they make is for the works
        h.box((w / 4, 2.5, 0.07), (6.0, 5.0, 0.1), m["door"])
        for k in range(10):
            h.box((w / 4, 0.25 + k * 0.5, 0.13), (6.0, 0.04, 0.02), m["steel_dark"])
        word(h, m["gold"], "MEGACORP", (w / 4, 5.8, 0.12), (1, 0), 0.1, 0.06)
        h.box((w / 4, 0.4, 3.0), (5.0, 0.8, 6.0), m["slab"], solid=True)
    if "leanto" in extras:                                # a lean-to on its east end, roof 2.3 m: a skip below it is the way up
        h.box((w / 2 + 3.0, 1.1, -d / 2), (6.0, 2.2, 10.0), m["concrete_dark"], solid=True)
        h.box((w / 2 + 3.0, 2.25, -d / 2), (6.4, 0.1, 10.4), m["roof"], solid=True)
    if "flue" in extras:
        h.box((w / 4, top + 3.0, -d / 2), (1.2, 6.0, 1.2), m["steel"], solid=True)
    h.done("Wyrlstone's %s: %d x %d m, %d storey(s), slit windows, a flat roof, the green band, its name over the door. Zero at the "
           "middle of its front (south) face; the block north. Solid shape: 'solid-colonly'." % (name, w, d, floors),
           shots=(("front", 30, 10), ("back", 210, 10)), middle=bl((0, top / 2, -d / 2)))

m = start()
p = Build("prison_chapel")
p.box((0, 3.0, -6.0), (18.0, 6.0, 12.0), m["concrete"], solid=True)
p.gable((0, 6.0, -6.0), (18.6, 12.6), 3.5, m["roof"], ridge="x", ends=m["concrete"])
p.box((-6.0, 6.0, -2.0), (3.5, 12.0, 3.5), m["concrete"], solid=True)
p.box((-6.0, 12.15, -2.0), (3.9, 0.3, 3.9), m["roof"])
for x in (-2.0, 2.0, 6.0):
    p.box((x, 3.6, 0.04), (0.6, 3.2, 0.06), m["glass"])
door(p, m, -6.0, -0.2, 1.4)
word(p, m["white"], "CHAPEL", (2.0, 1.2, 0.08), (1, 0), 0.08, 0.05)
p.done("Wyrlstone's chapel: 18 x 12 m, a pitched roof, a square tower 12 m. Zero at the middle of its front face. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 10), ("back", 210, 10)), middle=bl((0, 4, -6)))


# ---------------------------------------------------------------------------------------
# The watchtower.
TW_CAB = 9.0
m = start()
t = Build("prison_tower")
t.box((0, TW_CAB / 2, 0), (2.4, TW_CAB, 2.4), m["concrete"], solid=True)
t.box((0, TW_CAB + 0.15, 0), (5.6, 0.3, 5.6), m["slab"], solid=True)                     # the gallery
for s in (-1, 1):
    t.box((s * 2.75, TW_CAB + 1.2, 0), (0.06, 0.06, 5.6), m["steel"])
    t.box((0, TW_CAB + 1.2, s * 2.75), (5.6, 0.06, 0.06), m["steel"])
t.box((0, TW_CAB + 0.3 + 1.0, 0), (4.0, 2.0, 4.0), m["glass"], solid=True)               # the cab
for sx in (-1, 1):
    for sz in (-1, 1):
        t.box((sx * 1.95, TW_CAB + 1.3, sz * 1.95), (0.15, 2.0, 0.15), m["steel_dark"])
t.box((0, TW_CAB + 0.55, 0), (4.05, 0.5, 4.05), m["concrete_dark"])
t.box((0, TW_CAB + 2.5, 0), (5.0, 0.4, 5.0), m["roof"], solid=True)
t.box((0, TW_CAB + 2.75, 0), (5.0, 0.1, 5.0), m["green"])
t.box((1.3, TW_CAB / 2, 0), (0.06, TW_CAB, 0.5), m["steel"])                              # a ladder up its side
t.done("Wyrlstone's watchtower: a concrete shaft, a glazed cab 4 m square at 9 m with a gallery and a rail, a flat roof (the searchlight is "
       "the block scene's). Zero on the ground at its middle. Solid shape: 'solid-colonly'.", shots=(("front", 30, 6), ("back", 210, 6)),
       middle=bl((0, 6, 0)))


# ---------------------------------------------------------------------------------------
# The fence: chain-link and razor wire.
FENCE_LEN, FENCE_H = 10.0, 3.8
m = start()
f = Build("prison_fence")
for x in (-FENCE_LEN / 2, 0.0, FENCE_LEN / 2):
    f.box((x, FENCE_H / 2 + 0.2, 0), (0.12, FENCE_H + 0.4, 0.12), m["steel_dark"])
for y in (0.1, FENCE_H):
    f.box((0, y, 0), (FENCE_LEN, 0.06, 0.06), m["steel_dark"])
k = -FENCE_LEN / 2
while k < FENCE_LEN / 2 - 0.01:                     # the chain-link's diamonds, as two runs of diagonals
    f.beam((k, 0.1, 0.02), (min(k + 1.0, FENCE_LEN / 2), 0.1 + min(1.0, FENCE_LEN / 2 - k) * (FENCE_H - 0.1), 0.02), 0.045, 0.02, m["wire"])
    f.beam((k + 1.0, 0.1, 0.02), (max(k, -FENCE_LEN / 2), 0.1 + min(1.0, k + 1.0 + FENCE_LEN / 2) * (FENCE_H - 0.1), 0.02), 0.045, 0.02, m["wire"])
    k += 0.5
coil = []
for s in range(49):                                  # razor wire: a coil along the top
    a = s / 48.0 * 2 * math.pi * 12
    coil.append((-FENCE_LEN / 2 + FENCE_LEN * s / 48.0, FENCE_H + 0.35 + 0.3 * math.sin(a), 0.3 * math.cos(a)))
for a_, b_ in zip(coil, coil[1:]):
    f.beam(a_, b_, 0.03, 0.03, m["wire"])
f.hit((0, FENCE_H / 2, 0), (FENCE_LEN, FENCE_H, 0.2))
f.done("Wyrlstone's fence: 10 m of chain-link 3.8 m high on steel posts, razor wire coiled along its top. Zero at its middle on the "
       "ground, along x. Solid as one panel. Solid shape: 'solid-colonly'.", shots=(("front", 20, 4), ("back", 200, 4)), middle=bl((0, 2, 0)))


# ---------------------------------------------------------------------------------------
# The yard: a court, the weights, a bin, a drain.
m = start()
y = Build("prison_court", solid_name=None)
y.box((0, 0.02, 0), (30.0, 0.04, 17.0), m["paint_court"])
for x in (-15.0, 15.0, 0.0):
    y.box((x, 0.05, 0), (0.1, 0.01, 15.0), m["line"])
for z in (-7.5, 7.5):
    y.box((0, 0.05, z), (28.0, 0.01, 0.1), m["line"])
for sx in (-1, 1):
    y.box((sx * 11.5, 0.05, 0), (5.8, 0.01, 4.9), m["slab"])
y.done("Wyrlstone's basketball court: 28 x 15 m, painted on the yard. Drawn only. Zero at its middle.",
       shots=(("front", 30, 20), ("back", 210, 20)), middle=bl((0, 0, 0)))

m = start()
hp = Build("prison_hoop")
hp.box((0, 1.6, 0), (0.18, 3.2, 0.18), m["steel_dark"], solid=True)
hp.beam((0, 3.2, 0), (0, 3.4, 1.0), 0.12, 0.12, m["steel_dark"])
hp.box((0, 3.5, 1.1), (1.8, 1.05, 0.06), m["white"])
hp.slab([(0.23 * math.cos(2 * math.pi * i / 12), 1.4 + 0.23 * math.sin(2 * math.pi * i / 12)) for i in range(12)], 3.04, 3.06, m["red"])
hp.done("Wyrlstone's basketball hoop: a post, a board and a ring at 3.05 m, facing +z. Zero on the ground at the post. Solid shape: 'solid-colonly'.",
        shots=(("front", 30, 3), ("back", 210, 3)), middle=bl((0, 2, 0.5)))

m = start()
wt = Build("prison_weights")
wt.box((0, 0.05, 0), (12.0, 0.1, 8.0), m["slab"])
for k in range(4):
    x = -4.5 + k * 3.0
    wt.box((x, 0.45, 0.5), (0.4, 0.15, 1.3), m["rubber"], solid=True)
    wt.box((x, 0.25, 0.5), (0.3, 0.4, 1.1), m["steel_dark"])
    for s in (-1, 1):
        wt.box((x + s * 0.4, 0.6, -0.1), (0.06, 1.0, 0.06), m["steel_dark"])
    wt.box((x, 1.1, -0.1), (1.9, 0.04, 0.04), m["steel"])
    for s in (-1, 1):
        wt.box((x + s * 0.8, 1.1, -0.1), (0.08, 0.44, 0.44), m["black"])
wt.box((0, 0.7, -3.2), (6.0, 1.4, 0.5), m["steel_dark"], solid=True)              # a rack of plates
for k in range(8):
    wt.box((-2.6 + k * 0.75, 1.0, -2.85), (0.08, 0.6, 0.6), m["black"])
wt.done("Wyrlstone's weights: four benches with bars and plates and a rack, on a slab 12 x 8 m. Zero at its middle. Solid shape: 'solid-colonly'.",
        shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 0.6, 0)))

m = start()
bn = Build("prison_bin")
bn.box((0, 0.75, 0), (2.2, 1.5, 1.5), m["green"], solid=True)
bn.box((0, 1.52, 0), (2.25, 0.05, 1.55), m["steel_dark"])
for x in (-0.8, 0.8):
    bn.box((x, 0.1, 0), (0.1, 0.2, 1.2), m["rubber"])
bn.done("Wyrlstone's bin: steel, 2.2 x 1.5 m and 1.5 m high: the step up to the fence or a roof. Zero on the ground at its middle. "
        "Solid shape: 'solid-colonly'.", shots=(("front", 30, 3), ("back", 210, 3)), middle=bl((0, 0.7, 0)))

m = start()
gr = Build("prison_grate", solid_name=None)
gr.box((0, 0.02, 0), (1.3, 0.04, 1.3), m["concrete_dark"])
for k in range(7):
    gr.box((-0.45 + k * 0.15, 0.045, 0), (0.06, 0.01, 1.0), m["black"])
gr.done("Wyrlstone's drain grate, 1.2 m square, in the yard (the drains under it are not built yet). Drawn only.",
        shots=(("front", 30, 1.5), ("back", 210, 1.5)), middle=bl((0, 0, 0)))


# ---------------------------------------------------------------------------------------
# Outside the wire: a staff house, the bus stop, the sign.
m = start()
sh = Build("prison_staff")
sh.box((0, 1.5, -4.0), (9.0, 3.0, 8.0), m["brick"], solid=True)
sh.gable((0, 3.0, -4.0), (9.6, 8.6), 2.2, m["tile"], ridge="x", ends=m["brick"])
for x in (-2.8, 2.8):
    sh.box((x, 1.6, 0.04), (1.4, 1.2, 0.06), m["glass"])
sh.box((0, 1.1, 0.05), (1.0, 2.2, 0.06), m["door"])
sh.box((0, 1.6, -8.04), (1.4, 1.2, 0.06), m["glass"])
sh.done("A Wyrlstone staff house outside the wire: 9 x 8 m, brick, one storey, a tiled pitched roof. Zero at the middle of its front face. "
        "Solid shape: 'solid-colonly'.", shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 2, -4)))

m = start()
st = Build("prison_stop")
st.box((0, 0.08, -0.8), (4.6, 0.16, 2.2), m["slab"], solid=True)
for x in (-2.1, 2.1):
    st.box((x, 1.3, -1.6), (0.1, 2.6, 0.1), m["steel_dark"])
st.box((0, 1.3, -1.7), (4.2, 2.4, 0.04), m["glass"])
st.box((0, 2.65, -0.9), (4.6, 0.12, 2.0), m["green"])
st.box((0, 0.55, -1.3), (3.0, 0.08, 0.4), m["steel"])
st.box((2.8, 1.5, 0.2), (0.08, 3.0, 0.08), m["steel_dark"])
st.box((2.8, 2.7, 0.2), (0.6, 0.6, 0.04), m["green"])
word(st, m["white"], "BUS", (2.8, 2.7, 0.23), (1, 0), 0.05, 0.03)
st.done("Wyrlstone's bus stop: a shelter and a pole with its plate, for the prison bus. Zero at the kerb's middle, the shelter behind (-z). "
        "Solid shape: 'solid-colonly'.", shots=(("front", 30, 3), ("back", 210, 3)), middle=bl((0, 1.3, -0.8)))

m = start()
sg = Build("prison_sign")
sg.box((0, 1.2, 0), (9.0, 2.4, 0.6), m["concrete"], solid=True)
sg.box((0, 2.45, 0), (9.2, 0.1, 0.7), m["concrete_dark"])
for s_ in (1, -1):
    z = s_ * 0.31
    seal(sg, m, (s_ * -3.4, 1.3, z), (0, s_), 0.8, depth=0.02)
    word(sg, m["white"], "WYRLSTONE", (s_ * 0.9, 1.6, z + s_ * 0.02), (s_, 0), 0.1, 0.07)
    word(sg, m["gold"], "STATE PRISON", (s_ * 0.9, 0.85, z + s_ * 0.02), (s_, 0), 0.06, 0.045)
sg.done("Wyrlstone's sign: a low concrete wall 9 m long, the state's mark, WYRLSTONE and STATE PRISON on both faces. Zero on the ground at "
        "its middle; its faces look north and south. Solid shape: 'solid-colonly'.", shots=(("front", 5, 5), ("back", 185, 5)), middle=bl((0, 1.2, 0)))
