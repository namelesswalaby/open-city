"""Wendwater Laboratories' works north of the city: Megacorp's pharmaceutical company (the PC's
item 287; walaby, 2026-12-08: a big drug company's works outside the city, "another big employment
hub"). Clean, newer than anything in Tolvermill: pale cladding, the Megacorp navy, the company's
teal, steel and glass.

Run with:  python art/build.py pharma_works
Writes these models to mods/base/models/ and their records to art/data/:

  pharma_hall       a production hall, 80 x 40 m, 12 m to the parapet: pale cladding panels, a navy
                    band and a teal stripe under it, a strip of high windows, three roller doors
                    (shut) and a staff door, plant on the flat roof. Zero at the middle of its front
                    face; the hall to the north. Solid as one box.
  pharma_lab        the lab block: three floors, 50 x 20 m, white with ribbons of glass, a glazed
                    entrance under a canopy, the mark and WENDWATER over it. Zero at the middle of its
                    front face; the block to the north.
  pharma_tank       a process tank: steel, 7 m across, 14 m tall, on a concrete plinth, a caged
                    ladder. Zero on the ground at its middle.
  pharma_stack      a stack: 2.4 m across, 32 m tall, two red bands at its top, on a plinth. Zero on
                    the ground at its middle.
  pharma_piperack   40 m of pipe rack: steel frames every 8 m, five pipes at 6 m (drawn only, the
                    legs solid). Zero on the ground at its middle, its length along x.
  pharma_gatehouse  the gatehouse: a glazed hut 6 x 4 m and a canopy over the lane beside it.
                    Zero at the middle of the hut's front (south) face; the lane to its east.
  pharma_barrier    the barrier: a post and a 6 m boom, down, red and white (drawn only: who may
                    pass is the game's, the Mac's item 288). Zero at the post's foot, the boom along +x.
  pharma_sign       the sign at the gate: a navy monolith 5 m wide, the mark, WENDWATER in white and
                    A MEGACORP COMPANY under it, both faces. Zero on the ground at its middle; its
                    faces look north and south.
  pharma_fence      10 m of the works' fence: tall welded mesh on dark green posts, 2.6 m (solid).
                    Zero at its middle on the ground, its length along x.
  pharma_car_park   a staff car park: 90 x 40 m of tarmac with white bays in four rows, drawn only.
                    Zero at its middle, its length along x.
  pharma_yard       the lorry yard's concrete, 90 x 40 m, its joints and a yellow line, drawn only.
                    Zero at its middle, its length along x.
  pharma_trailer    a box trailer and its tractor, parked: white, the teal stripe, 16.5 m. Zero on
                    the ground at its middle, its front to the south (+z). Solid as one box.

The colours come from mods/base/brands/megacorp.json (the mark's, and Wendwater's own in its
"companies" entry), so a mod that recolours the brand recolours the works when it is rebuilt.
The capitals below are what tools/make_pharma_works.py uses.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

with open(os.path.join(HERE, "..", "mods", "base", "brands", "megacorp.json"), encoding="utf-8") as f:
    BRAND = json.load(f)
C = BRAND["colors"]
WW = [c for c in BRAND["companies"] if c["id"] == "wendwater"][0]
WC = WW["colors"]

COLOURS = {
    "mark_disc": C["disc"], "mark_letter": C["letter"], "mark_ring": C["ring"],
    "band": C["disc"], "stripe": WC["stripe"], "word": WC["letters"],
    "panel": WC["cladding"], "panel_seam": "#b9bec2", "white": "#eef0ee", "glass": "#2c4352",
    "frame": "#8c949a", "roof": "#7d8286", "plant": "#a7adb1", "steel": "#c3c8cb", "steel_dark": "#5d6368",
    "concrete": "#b8b5ad", "concrete_joint": "#8f8c85", "tarmac": "#3a3c3f", "line": "#e8e6df",
    "yellow": "#e3b532", "red": "#c23a2e", "post": "#2f4a3a", "mesh": "#5d7466", "door": "#9aa3a8",
    "rubber": "#1b1b1c", "cab": "#e9ebea",
}
GLOSSY = ("glass", "steel", "mark_disc")


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8)
            for role, colour in COLOURS.items()}


def mark(b, m, c, n, r, depth=0.12):
    """The Megacorp mark (art/megacorp.py's, drawn the same way): a navy disc of radius r, its face
    at c (x, y, z) looking along n (nx, nz), a gold ring inside its edge and a white M."""
    cx, cy, cz = c
    nx, nz = n
    rx, rz = -nz, nx
    steps = 16
    disc = [(r * math.cos(2 * math.pi * i / steps), cy + r * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
    b.extrude([(cx - nx * depth, cz - nz * depth), (cx, cz)], disc, m["mark_disc"])
    off = 0.02 + r * 0.02

    def at(u, v):
        return (cx + rx * u + nx * off, cy + v, cz + rz * u + nz * off)

    t = r * 0.07
    rr = r * 0.86
    pts = [at(rr * math.cos(2 * math.pi * i / steps), rr * math.sin(2 * math.pi * i / steps)) for i in range(steps + 1)]
    for a, z in zip(pts, pts[1:]):
        b.beam(a, z, t, t, m["mark_ring"])
    t = r * 0.11
    w, h = r * 0.42, r * 0.40
    strokes = [(-w, -h), (-w, h), (0.0, -h * 0.15), (w, h), (w, -h)]
    for (ua, va), (ub, vb) in zip(strokes, strokes[1:]):
        b.beam(at(ua, va), at(ub, vb), t, t, m["mark_letter"])


# Letters as strokes on a grid 4 wide and 6 tall (art/megacorp.py's, the ones these words need).
LETTERS = {
    "W": [((0, 6), (1, 0)), ((1, 0), (2, 3)), ((2, 3), (3, 0)), ((3, 0), (4, 6))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "N": [((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))],
    "D": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (4, 4.5)), ((4, 4.5), (4, 1.5)), ((4, 1.5), (3, 0)), ((3, 0), (0, 0))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "G": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 3)), ((4, 3), (2, 3))],
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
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


def ring(r, steps):
    return [(r * math.cos(2 * math.pi * i / steps), r * math.sin(2 * math.pi * i / steps)) for i in range(steps)]


def moved(outline, x, z):
    return [(px + x, pz + z) for px, pz in outline]


# ---------------------------------------------------------------------------------------
# The production hall.
HALL_W, HALL_D, HALL_H = 80.0, 40.0, 12.0
HALL_DOORS = [-26.0, 0.0, 26.0]        # the roller doors' middles (5 m wide, 5.5 m tall)

m = start()
h = Build("pharma_hall")
N = -HALL_D
h.box((0, HALL_H / 2, -HALL_D / 2), (HALL_W, HALL_H, HALL_D), m["panel"], solid=True)
for y in (3.0, 6.0, 9.0):                                                     # the panels' seams, all round
    h.box((0, y, 0.03), (HALL_W, 0.06, 0.06), m["panel_seam"])
    h.box((0, y, N - 0.03), (HALL_W, 0.06, 0.06), m["panel_seam"])
    for x in (-HALL_W / 2 - 0.03, HALL_W / 2 + 0.03):
        h.box((x, y, -HALL_D / 2), (0.06, 0.06, HALL_D), m["panel_seam"])
for z, s in ((0.05, 1), (N - 0.05, -1)):                                     # the band, the stripe, the windows
    h.box((0, HALL_H - 0.9, z), (HALL_W + 0.1, 1.8, 0.1), m["band"])
    h.box((0, HALL_H - 2.05, z), (HALL_W + 0.1, 0.3, 0.1), m["stripe"])
    h.box((0, 7.6, z), (HALL_W - 8.0, 1.2, 0.08), m["glass"])
for x, s in ((-HALL_W / 2 - 0.05, -1), (HALL_W / 2 + 0.05, 1)):
    h.box((x, HALL_H - 0.9, -HALL_D / 2), (0.1, 1.8, HALL_D + 0.1), m["band"])
    h.box((x, HALL_H - 2.05, -HALL_D / 2), (0.1, 0.3, HALL_D + 0.1), m["stripe"])
for x in HALL_DOORS:                                                          # roller doors, down
    h.box((x, 2.75, 0.06), (5.0, 5.5, 0.1), m["door"])
    for k in range(11):
        h.box((x, 0.25 + k * 0.5, 0.12), (5.0, 0.04, 0.02), m["frame"])
    h.box((x, 5.7, 0.2), (5.6, 0.4, 0.4), m["steel_dark"])
    for dx in (-2.0, 2.0):                                                    # yellow bollards either side
        h.box((x + dx * 1.5, 0.6, 0.6), (0.25, 1.2, 0.25), m["yellow"])
h.box((13.0, 1.1, 0.07), (1.2, 2.2, 0.1), m["glass"])                         # the staff door
h.box((13.0, 2.45, 0.6), (2.0, 0.12, 1.2), m["steel"])
mark(h, m, (-HALL_W / 2 + 4.0, HALL_H - 0.9, 0.2), (0, 1), 0.75)
for x, z, sx, sz, top in ((-20, -12, 10, 6, 2.5), (10, -26, 8, 8, 3.2), (24, -10, 6, 4, 2.0)):   # plant on the roof
    h.box((x, HALL_H + top / 2, z), (sx, top, sz), m["plant"])
    for k in range(int(sx / 2)):
        h.box((x - sx / 2 + 1 + k * 2, HALL_H + top + 0.05, z), (1.2, 0.1, sz - 0.6), m["steel_dark"])
for x in (-30.0, -10.0, 10.0, 30.0):                                          # rooflights
    h.box((x, HALL_H + 0.2, -HALL_D / 2), (3.0, 0.4, HALL_D - 8.0), m["glass"])
h.box((0, HALL_H + 0.3, 0.0), (HALL_W, 0.6, 0.3), m["panel"])                 # the parapet's edge
h.done("Wendwater's production hall: 80 x 40 m, 12 m to the parapet, pale cladding, the navy band and teal stripe, high windows, "
       "three roller doors shut, plant on the roof. Zero at the middle of its front face; the hall to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 14), ("back", 210, 14)), middle=bl((0, 6, -20)))


# ---------------------------------------------------------------------------------------
# The lab block.
LAB_W, LAB_D, LAB_FLOOR, LAB_FLOORS = 50.0, 20.0, 4.2, 3
LAB_H = LAB_FLOOR * LAB_FLOORS + 0.8

m = start()
b = Build("pharma_lab")
b.box((0, LAB_H / 2, -LAB_D / 2), (LAB_W, LAB_H, LAB_D), m["white"], solid=True)
for f in range(LAB_FLOORS):
    y = f * LAB_FLOOR + 2.3
    for z in (0.05, -LAB_D - 0.05):
        b.box((0, y, z), (LAB_W - 2.0, 2.2, 0.08), m["glass"])
    for x in (-LAB_W / 2 - 0.05, LAB_W / 2 + 0.05):
        b.box((x, y, -LAB_D / 2), (0.08, 2.2, LAB_D - 2.0), m["glass"])
    for k in range(13):                                                       # mullions on the front
        b.box((-LAB_W / 2 + 1.0 + k * (LAB_W - 2.0) / 12, y, 0.1), (0.12, 2.2, 0.08), m["frame"])
b.box((0, LAB_H - 0.25, 0.08), (LAB_W + 0.2, 0.5, 0.12), m["stripe"])
b.box((0, 1.6, 0.4), (8.0, 3.2, 0.1), m["glass"])                             # the entrance
b.box((0, 3.6, 2.4), (10.0, 0.3, 4.8), m["white"])                            # its canopy
for x in (-4.6, 4.6):
    b.box((x, 1.75, 4.4), (0.25, 3.5, 0.25), m["steel"])
b.box((0, LAB_H - 3.2, 0.3), (24.0, 3.6, 0.3), m["band"])                     # the name board over it
mark(b, m, (-9.5, LAB_H - 3.2, 0.5), (0, 1), 1.4)
word(b, m["word"], "WENDWATER", (2.5, LAB_H - 3.2, 0.5), (1, 0), 0.32, 0.16)
b.box((14.0, LAB_H + 1.4, -10.0), (8.0, 2.8, 6.0), m["plant"])                # plant on the roof
b.done("Wendwater's lab block: three floors, 50 x 20 m, white with ribbons of glass, a glazed entrance under a canopy, the mark and "
       "WENDWATER over it. Zero at the middle of its front face; the block to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 10), ("back", 205, 10)), middle=bl((0, 6, -10)))


# ---------------------------------------------------------------------------------------
# A process tank and a stack.
TANK_R, TANK_H = 3.5, 14.0

m = start()
t = Build("pharma_tank")
t.slab(ring(TANK_R + 0.8, 8), 0.0, 0.6, m["concrete"], solid=True)
t.slab(ring(TANK_R, 16), 0.6, TANK_H, m["steel"], solid=True)
t.slab(ring(TANK_R - 0.4, 16), TANK_H, TANK_H + 0.7, m["steel"])
for y in (4.0, 8.0, 12.0):
    t.slab(ring(TANK_R + 0.05, 16), y, y + 0.15, m["steel_dark"])
for dx in (-0.25, 0.25):                                                      # the ladder and its cage
    t.box((dx, (TANK_H + 1.6) / 2, TANK_R + 0.35), (0.05, TANK_H + 1.6, 0.05), m["yellow"])
for k in range(int(TANK_H / 0.4)):
    t.box((0, 0.8 + k * 0.4, TANK_R + 0.35), (0.5, 0.04, 0.04), m["yellow"])
for y in range(3, int(TANK_H) + 1, 2):
    t.box((0, y, TANK_R + 0.8), (0.9, 0.05, 0.05), m["yellow"])
t.box((0, TANK_H + 1.4, 0), (TANK_R * 2 - 1.0, 0.05, 0.05), m["yellow"])      # the rail on top
t.done("Wendwater's process tank: steel, 7 m across, 14 m tall, on a plinth, a caged ladder. Zero on the ground at its middle. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 30, 8), ("back", 210, 8)), middle=bl((0, 7, 0)))

STACK_R, STACK_H = 1.2, 32.0
m = start()
s = Build("pharma_stack")
s.slab(ring(2.4, 8), 0.0, 1.0, m["concrete"], solid=True)
s.slab(ring(STACK_R, 12), 1.0, STACK_H, m["steel"], solid=True)
for y in (STACK_H - 4.0, STACK_H - 1.5):
    s.slab(ring(STACK_R + 0.03, 12), y, y + 1.0, m["red"])
s.slab(ring(STACK_R + 0.25, 12), STACK_H - 6.0, STACK_H - 5.8, m["steel_dark"])
s.done("Wendwater's stack: 2.4 m across, 32 m tall, two red bands at its top. Zero on the ground at its middle. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 16, 0)))


# ---------------------------------------------------------------------------------------
# The pipe rack.
RACK_LEN, RACK_Y = 40.0, 6.0

m = start()
p = Build("pharma_piperack")
for k in range(6):
    x = -RACK_LEN / 2 + k * 8.0
    for z in (-1.5, 1.5):
        p.box((x, RACK_Y / 2, z), (0.3, RACK_Y, 0.3), m["steel_dark"], solid=True)
    p.box((x, RACK_Y, 0), (0.3, 0.3, 3.4), m["steel_dark"])
for z, r, col in ((-1.1, 0.25, "steel"), (-0.5, 0.18, "yellow"), (0.1, 0.3, "steel"), (0.7, 0.15, "stripe"), (1.2, 0.2, "white")):
    p.box((0, RACK_Y + 0.15 + r, z), (RACK_LEN, r * 2, r * 2), m[col])
p.done("Wendwater's pipe rack: 40 m, steel frames every 8 m, five pipes at 6 m. Zero on the ground at its middle, along x. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 12), ("back", 210, 12)), middle=bl((0, 4, 0)))


# ---------------------------------------------------------------------------------------
# The gatehouse, the barrier and the sign.
m = start()
g = Build("pharma_gatehouse")
g.box((0, 0.15, -2.0), (6.4, 0.3, 4.4), m["concrete"], solid=True)
g.box((0, 0.75, -2.0), (6.0, 0.9, 4.0), m["white"], solid=True)
g.box((0, 2.05, -2.0), (6.0, 1.7, 4.0), m["glass"], solid=True)
for x in (-3.0, 0.0, 3.0):
    g.box((x, 2.05, 0.02), (0.12, 1.7, 0.08), m["frame"])
g.box((0, 3.1, -2.0), (6.6, 0.4, 4.6), m["band"])
g.box((0, 3.32, -2.0), (6.6, 0.06, 4.6), m["stripe"])
g.box((7.5, 5.2, -2.0), (12.0, 0.4, 7.0), m["white"])                         # the canopy over the lane
for x in (2.0, 13.0):
    for z in (-5.0, 1.0):
        g.box((x, 2.5, z), (0.3, 5.0, 0.3), m["steel"], solid=True)
g.box((7.5, 4.85, 1.45), (12.0, 0.3, 0.1), m["stripe"])
g.done("Wendwater's gatehouse: a glazed hut 6 x 4 m and a canopy over the lane to its east. Zero at the middle of the hut's front face. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 35, 10), ("back", 215, 10)), middle=bl((4, 2, -2)))

m = start()
r = Build("pharma_barrier", solid_name=None)
r.box((0, 0.55, 0), (0.45, 1.1, 0.45), m["yellow"])
r.box((0, 1.0, 0), (0.6, 0.3, 0.6), m["steel_dark"])
for k in range(6):
    r.box((0.5 + k + 0.5, 1.0, 0), (1.0, 0.12, 0.12), m["red" if k % 2 == 0 else "white"])
r.box((6.3, 0.5, 0), (0.15, 1.0, 0.15), m["steel_dark"])                     # the rest at its tip
r.done("Wendwater's gate barrier: a post and a 6 m boom, down, red and white, drawn only. Zero at the post's foot, the boom along +x.",
       shots=(("front", 30, 2), ("back", 210, 2)), middle=bl((3, 1, 0)))

SIGN_W, SIGN_H = 5.0, 3.4
m = start()
n = Build("pharma_sign")
n.box((0, 0.2, 0), (SIGN_W + 0.6, 0.4, 1.2), m["concrete"], solid=True)
n.box((0, 0.4 + SIGN_H / 2, 0), (SIGN_W, SIGN_H, 0.5), m["band"], solid=True)
n.box((0, 0.5, 0), (SIGN_W + 0.02, 0.18, 0.52), m["stripe"])
for s_ in (1, -1):
    z = s_ * 0.26
    mark(n, m, (0, 2.85, z), (0, s_), 0.75, depth=0.02)
    word(n, m["word"], "WENDWATER", (0, 1.65, z + s_ * 0.02), (s_, 0), 0.075, 0.06)
    word(n, m["mark_ring"], "A MEGACORP COMPANY", (0, 1.05, z + s_ * 0.02), (s_, 0), 0.032, 0.03)
n.done("Wendwater's gate sign: a navy monolith 5 m wide, the mark, WENDWATER and A MEGACORP COMPANY on both faces. Zero on the ground "
       "at its middle; its faces look north and south. Solid shape: 'solid-colonly'.", shots=(("front", 5, 3), ("back", 185, 3)), middle=bl((0, 2, 0)))


# ---------------------------------------------------------------------------------------
# The fence.
FENCE_LEN, FENCE_H = 10.0, 2.6

m = start()
f = Build("pharma_fence")
for x in (-FENCE_LEN / 2, 0.0, FENCE_LEN / 2):
    f.box((x, FENCE_H / 2 + 0.05, 0), (0.1, FENCE_H + 0.1, 0.1), m["post"])
f.box((0, FENCE_H / 2, 0), (FENCE_LEN, FENCE_H, 0.04), m["mesh"], solid=True)
for y in (0.1, FENCE_H / 2, FENCE_H - 0.05):
    f.box((0, y, 0.03), (FENCE_LEN, 0.05, 0.03), m["post"])
f.done("Wendwater's fence: 10 m of tall welded mesh on dark green posts, 2.6 m. Zero at its middle on the ground, its length along x. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 20, 4), ("back", 200, 4)), middle=bl((0, 1.3, 0)))


# ---------------------------------------------------------------------------------------
# The car park and the lorry yard: drawn only.
PARK_W, PARK_D = 90.0, 40.0
BAY_W, BAY_D = 2.6, 5.0

m = start()
c = Build("pharma_car_park", solid_name=None)
c.box((0, 0.02, 0), (PARK_W, 0.03, PARK_D), m["tarmac"])
for z0 in (-PARK_D / 2 + BAY_D, -2.5, 2.5, PARK_D / 2 - BAY_D):
    c.box((0, 0.04, z0), (PARK_W - 6.0, 0.01, 0.12), m["line"])
for zc in (-PARK_D / 2 + BAY_D / 2, -5.0, 5.0, PARK_D / 2 - BAY_D / 2):
    x = -PARK_W / 2 + 3.0
    while x <= PARK_W / 2 - 3.0:
        c.box((x, 0.04, zc), (0.12, 0.01, BAY_D - 0.4), m["line"])
        x += BAY_W
c.box((0, 0.045, 0), (PARK_W - 10.0, 0.01, 0.15), m["yellow"])
c.done("Wendwater's staff car park: 90 x 40 m of tarmac, white bays in four rows, drawn only. Zero at its middle, along x.",
       shots=(("front", 30, 40), ("back", 210, 40)), middle=bl((0, 0, 0)))

m = start()
y_ = Build("pharma_yard", solid_name=None)
y_.box((0, 0.02, 0), (PARK_W, 0.03, PARK_D), m["concrete"])
for k in range(1, 9):
    y_.box((-PARK_W / 2 + k * 10.0, 0.04, 0), (0.08, 0.01, PARK_D), m["concrete_joint"])
for zj in (-10.0, 0.0, 10.0):
    y_.box((0, 0.04, zj), (PARK_W, 0.01, 0.08), m["concrete_joint"])
y_.box((0, 0.045, PARK_D / 2 - 1.0), (PARK_W - 4.0, 0.01, 0.2), m["yellow"])
y_.done("Wendwater's lorry yard: 90 x 40 m of concrete, joints and a yellow line, drawn only. Zero at its middle, along x.",
        shots=(("front", 30, 40), ("back", 210, 40)), middle=bl((0, 0, 0)))


# ---------------------------------------------------------------------------------------
# A box trailer and its tractor, parked.
TR_LEN, TR_W = 16.5, 2.55

m = start()
l = Build("pharma_trailer")
L2 = TR_LEN / 2
l.box((0, 0.9, 0), (1.0, 0.3, TR_LEN - 0.4), m["steel_dark"])
for z in (L2 - 1.2, L2 - 4.4, -L2 + 1.6, -L2 + 2.9, -L2 + 4.2):
    for x in (-1.0, 1.0):
        l.box((x, 0.5, z), (0.45, 1.0, 1.0), m["rubber"])
l.box((0, 1.9, L2 - 1.1), (TR_W, 2.2, 2.0), m["cab"])
l.box((0, 2.4, L2 - 0.08), (TR_W - 0.3, 0.9, 0.04), m["glass"])
l.box((0, 1.0, L2 + 0.03), (TR_W - 0.2, 0.3, 0.1), m["steel_dark"])
l.box((0, 2.65, -1.5), (TR_W, 2.7, TR_LEN - 4.0), m["white"])                 # the box
for x in (-TR_W / 2 - 0.01, TR_W / 2 + 0.01):
    l.box((x, 1.6, -1.5), (0.02, 0.3, TR_LEN - 4.2), m["stripe"])
l.hit((0, 2.0, 0), (TR_W, 4.0, TR_LEN))
l.done("Wendwater's box trailer and tractor, parked: white, the teal stripe, 16.5 m. Zero on the ground at its middle, its front to the south. "
       "Solid as one box. Solid shape: 'solid-colonly'.", shots=(("front", 35, 12), ("back", 215, 12)), middle=bl((0, 2, 0)))
