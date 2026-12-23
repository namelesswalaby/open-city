"""The Megacorp Robot Manufacturing Center, the MRMC: Megacorp's robot works west of the ring, on
the north side of the east-west motorway (the PC's item 320; walaby, 2026-12-08: "a location for
the Megacorp Robot Manufacturing Center, or MRMC"). Grounded, not sleek: big grey sheds with
sawtooth and vaulted roofs, an office block with the mark, a test track, loading bays.

Run with:  python art/build.py mrmc
Writes these models to mods/base/models/ and their records to art/data/:

  mrmc_shed_saw    a shed 90 x 70 m, 10 m to the eaves, a sawtooth roof of seven teeth whose glazed
                   faces look north; grey profiled cladding, the amber stripe, two roller doors and a
                   staff door in front, four loading docks with black shelters at the back. Zero at
                   the middle of its front (south) face; the shed to the north. Solid as one box.
  mrmc_shed_vault  a shed 90 x 70 m, 9 m to the eaves, three barrel vaults running front to back,
                   a strip of glass under them, two roller doors. Zero and solid as the other.
  mrmc_assembly    the factory floor (left for the Mac's item 321: robots on the lines): a hollow
                   hall 90 x 70 m, 12 m high, walked into through an open roller door in front and
                   a doorway at each end; inside, a painted floor, two conveyor lines 70 m long with
                   robot arms beside them and half-built robots on the belts, lamps under the roof.
                   Zero at the middle of its front face; the hall to the north.
  mrmc_office      the office block: 34 x 22 m, eleven floors and a plant crown, 46 m, ribbons of
                   glass, the mark and MEGACORP at the top on its front and its west side, a glazed
                   entrance under a canopy. Zero at the middle of its front face; the block behind.
  mrmc_showroom    a glass pavilion 36 x 18 m, 7 m high, walked into through its doors: a stone
                   floor and three plinths (robots stand on them in the block scene). Zero at the
                   middle of its front face; the pavilion behind.
  mrmc_track       the test track: a loop of tarmac 8 m wide round an 88 x 60 m oval, white edges,
                   amber and white kerbs on the bends, a start line. Drawn only. Zero at its middle.
  mrmc_robot       a chunky boxy robot, 2.3 m: a tracked base, a grey torso with the amber stripe,
                   a head with a glowing visor, two arms with claws. Zero on the ground at its
                   middle, facing south (+z). Solid as one box.
  mrmc_van         a driverless van, 5.6 m: a box body, no driver's door, a lidar on the roof, the
                   navy band and the mark. Zero on the ground at its middle, its front to the south.
  mrmc_lorry       an articulated lorry, 16.5 m: a white cab and a navy box trailer with the amber
                   stripe and the mark. Zero on the ground at its middle, its front to the south.
  mrmc_hut         the guard hut at the gate: 4.2 x 3 m, glass all round over a dado, a flat navy
                   roof with the amber stripe. Zero at the middle of its front face.
  mrmc_sign        the sign at the gate: a navy monolith 6 m wide, the mark, MRMC and MEGACORP
                   ROBOTICS on both faces. Zero on the ground at its middle; faces north and south.
  mrmc_fence       10 m of the works' fence: a steel palisade 3 m high, bars you see through, its
                   top bent out. Zero at its middle on the ground, along x. Solid as one panel.

The gate's barrier, the car parks and the lorry yard are Wendwater's (art/pharma_works.py), which
are not branded. The colours come from mods/base/brands/megacorp.json (the mark's, and the MRMC's
own in its "companies" entry), so a mod that recolours the brand recolours the works on a rebuild.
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
MC = [c for c in BRAND["companies"] if c["id"] == "mrmc"][0]["colors"]

COLOURS = {
    "mark_disc": C["disc"], "mark_letter": C["letter"], "mark_ring": C["ring"],
    "band": C["disc"], "stripe": MC["stripe"], "word": MC["letters"],
    "panel": MC["cladding"], "panel_rib": "#878d90", "roof": MC["roof"], "glass": "#26323b",
    "frame": "#5b6266", "steel": "#b9bec1", "steel_dark": "#4a5054", "concrete": "#b3b0a8",
    "floor": "#8d9092", "walkway": "#3f8f4f", "line": "#e8e6df", "yellow": "#e3b532", "red": "#c23a2e",
    "rubber": "#1b1b1c", "white": "#e9ebea", "tarmac": "#34363a", "kerb_white": "#eceae4",
    "visor": "#24303a", "stone": "#c9c4ba", "black": "#202224", "door": "#7f878b",
}
GLOSSY = ("glass", "steel", "mark_disc", "visor")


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


# Letters as strokes on a grid 4 wide and 6 tall (art/pharma_works.py's, and the ones these words add).
LETTERS = {
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "G": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 3)), ((4, 3), (2, 3))],
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
    "B": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (3.5, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    "I": [((2, 0), (2, 6)), ((1, 6), (3, 6)), ((1, 0), (3, 0))],
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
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


def ribs(b, m, w, d, h, every=1.0):
    """Profiled cladding: thin upright ribs on all four faces of a shed w x d, its front at z 0."""
    k = -w / 2 + every / 2
    while k < w / 2:
        for z in (0.06, -d - 0.06):
            b.box((k, h / 2, z), (0.12, h, 0.06), m["panel_rib"])
        k += every * 3
    k = -d + every / 2
    while k < 0:
        for x in (-w / 2 - 0.06, w / 2 + 0.06):
            b.box((x, h / 2, k), (0.06, h, 0.12), m["panel_rib"])
        k += every * 3


def roller(b, m, x, z, wide, tall, face=1):
    """A roller door, shut, on a face at z looking along +z (face 1) or -z (face -1)."""
    b.box((x, tall / 2, z + face * 0.06), (wide, tall, 0.1), m["door"])
    for k in range(int(tall / 0.5)):
        b.box((x, 0.25 + k * 0.5, z + face * 0.12), (wide, 0.04, 0.02), m["frame"])
    b.box((x, tall + 0.2, z + face * 0.25), (wide + 0.6, 0.4, 0.4), m["steel_dark"])
    for dx in (-1, 1):
        b.box((x + dx * (wide / 2 + 0.6), 0.6, z + face * 0.6), (0.25, 1.2, 0.25), m["yellow"])


# ---------------------------------------------------------------------------------------
# The sheds.
SHED_W, SHED_D = 90.0, 70.0
SAW_H, TOOTH, TOOTH_RISE = 10.0, 10.0, 3.5
DOCKS = [-30.0, -10.0, 10.0, 30.0]


def saw_roof(b, m, h):
    """Seven teeth across the shed, each glazed on its north face (north lights)."""
    for k in range(int(SHED_D / TOOTH)):
        zs, zn = -k * TOOTH, -(k + 1) * TOOTH                       # the tooth's low south edge and its high north edge
        b.beam((0.0, h, zs), (0.0, h + TOOTH_RISE, zn + 0.1), SHED_W, 0.2, m["roof"])
        b.box((0.0, h + TOOTH_RISE / 2, zn + 0.05), (SHED_W, TOOTH_RISE, 0.1), m["glass"])
        for x in (-SHED_W / 2, SHED_W / 2):                         # the tooth's ends, closed
            b.extrude([(x - 0.05, 0.0), (x + 0.05, 0.0)], [(-zs, h), (-zn, h), (-zn, h + TOOTH_RISE)], m["panel"])
    b.hit((0, h + TOOTH_RISE / 2, -SHED_D / 2), (SHED_W, TOOTH_RISE, SHED_D))


m = start()
s = Build("mrmc_shed_saw")
s.box((0, SAW_H / 2, -SHED_D / 2), (SHED_W, SAW_H, SHED_D), m["panel"], solid=True)
ribs(s, m, SHED_W, SHED_D, SAW_H - 1.6)
saw_roof(s, m, SAW_H)
for z, f in ((0.05, 1), (-SHED_D - 0.05, -1)):
    s.box((0, SAW_H - 0.8, z), (SHED_W + 0.1, 1.6, 0.1), m["band"])
    s.box((0, SAW_H - 1.85, z), (SHED_W + 0.1, 0.4, 0.1), m["stripe"])
for x in (-SHED_W / 2 - 0.05, SHED_W / 2 + 0.05):
    s.box((x, SAW_H - 0.8, -SHED_D / 2), (0.1, 1.6, SHED_D + 0.1), m["band"])
    s.box((x, SAW_H - 1.85, -SHED_D / 2), (0.1, 0.4, SHED_D + 0.1), m["stripe"])
for x in (-22.0, 22.0):
    roller(s, m, x, 0.0, 6.0, 6.0)
s.box((0.0, 1.1, 0.07), (1.2, 2.2, 0.1), m["glass"])
s.box((0.0, 2.45, 0.6), (2.0, 0.12, 1.2), m["steel"])
for x in DOCKS:                                                               # the loading docks at the back
    z = -SHED_D
    s.box((x, 0.6, z - 1.5), (4.0, 1.2, 3.0), m["concrete"], solid=True)       # the dock's raised apron
    s.box((x, 2.4, z - 0.1), (3.2, 3.2, 0.1), m["door"])
    s.box((x, 2.6, z - 0.45), (4.0, 4.2, 0.7), m["black"])                     # the shelter round it
    s.box((x, 2.6, z - 0.82), (3.0, 3.4, 0.06), m["door"])
    for dx in (-1.2, 1.2):
        s.box((x + dx, 0.9, z - 3.05), (0.35, 0.5, 0.15), m["rubber"])
    s.box((x + 2.6, 4.9, z - 0.3), (0.4, 0.4, 0.2), m["red"])
mark(s, m, (-SHED_W / 2 + 4.5, SAW_H - 0.8, 0.2), (0, 1), 0.7)
s.done("The MRMC's sawtooth shed: 90 x 70 m, 10 m to the eaves, seven teeth glazed to the north, grey cladding, the amber stripe, two "
       "roller doors in front, four loading docks at the back. Zero at the middle of its front face; the shed to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 16), ("back", 210, 16)), middle=bl((0, 6, -35)))

VAULT_H, VAULTS, VAULT_RISE = 9.0, 3, 6.0
m = start()
v = Build("mrmc_shed_vault")
v.box((0, VAULT_H / 2, -SHED_D / 2), (SHED_W, VAULT_H, SHED_D), m["panel"], solid=True)
ribs(v, m, SHED_W, SHED_D, VAULT_H - 1.6)
span = SHED_W / VAULTS
for k in range(VAULTS):
    xc = -SHED_W / 2 + span * (k + 0.5)
    sec = [(span / 2 * math.cos(math.pi * i / 12), VAULT_H + VAULT_RISE * math.sin(math.pi * i / 12)) for i in range(13)]
    v.extrude([(xc, 0.3), (xc, -SHED_D - 0.3)], sec, m["roof"], solid=True)
    v.box((xc, VAULT_H + VAULT_RISE + 0.15, -SHED_D / 2), (2.0, 0.3, SHED_D - 6.0), m["glass"])       # a rooflight on the crown
for z, f in ((0.05, 1), (-SHED_D - 0.05, -1)):
    v.box((0, VAULT_H - 0.8, z), (SHED_W + 0.1, 1.6, 0.1), m["band"])
    v.box((0, VAULT_H - 1.85, z), (SHED_W + 0.1, 0.4, 0.1), m["stripe"])
    v.box((0, 5.6, z), (SHED_W - 6.0, 1.0, 0.08), m["glass"])
for x in (-30.0, 30.0):
    roller(v, m, x, 0.0, 6.0, 5.0)
v.box((0.0, 1.1, 0.07), (1.2, 2.2, 0.1), m["glass"])
mark(v, m, (0.0, VAULT_H - 0.8, 0.2), (0, 1), 0.7)
v.done("The MRMC's vaulted shed: 90 x 70 m, 9 m to the eaves, three barrel vaults front to back with rooflights, a strip of glass, "
       "two roller doors. Zero at the middle of its front face; the shed to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 16), ("back", 210, 16)), middle=bl((0, 6, -35)))


# ---------------------------------------------------------------------------------------
# The assembly hall: the factory floor, walked into.
AS_H = 12.0
LINES = [-24.0, -46.0]                 # the conveyor lines' middles (z), each 70 m along x
FRONT_DOOR = (-20.0, 8.0, 6.5)         # an open roller door in front: middle x, wide, tall
END_DOOR = (-35.0, 6.0, 5.0)           # a doorway in each end wall: middle z, wide, tall

m = start()
a = Build("mrmc_assembly")
W2 = SHED_W / 2
a.box((0, 0.05, -SHED_D / 2), (SHED_W, 0.1, SHED_D), m["floor"])                 # the painted floor
for z in (-14.0, -35.0, -56.0):                                                   # green walkways, yellow edges
    a.box((0, 0.11, z), (SHED_W - 4.0, 0.01, 2.4), m["walkway"])
    for dz in (-1.3, 1.3):
        a.box((0, 0.12, z + dz), (SHED_W - 4.0, 0.01, 0.12), m["yellow"])
a.wall("x", 0.0, -W2, W2, AS_H, m["panel"], gaps=[(FRONT_DOOR[0], FRONT_DOOR[1], 0.0, FRONT_DOOR[2]), (10.0, 1.4, 0.0, 2.4)], thick=0.4)
a.wall("x", -SHED_D, -W2, W2, AS_H, m["panel"], thick=0.4)
a.wall("z", -W2, -SHED_D, 0.0, AS_H, m["panel"], gaps=[(END_DOOR[0], END_DOOR[1], 0.0, END_DOOR[2])], thick=0.4)
a.wall("z", W2, -SHED_D, 0.0, AS_H, m["panel"], gaps=[(END_DOOR[0], END_DOOR[1], 0.0, END_DOOR[2])], thick=0.4)
for z in (0.25, -SHED_D - 0.25):                                                  # the band, the stripe and high windows outside
    a.box((0, AS_H - 0.8, z), (SHED_W + 0.4, 1.6, 0.1), m["band"])
    a.box((0, AS_H - 1.85, z), (SHED_W + 0.4, 0.4, 0.1), m["stripe"])
    a.box((0, 8.0, z), (SHED_W - 10.0, 1.4, 0.08), m["glass"])
for x in (-W2 - 0.25, W2 + 0.25):
    a.box((x, AS_H - 0.8, -SHED_D / 2), (0.1, 1.6, SHED_D + 0.4), m["band"])
    a.box((x, AS_H - 1.85, -SHED_D / 2), (0.1, 0.4, SHED_D + 0.4), m["stripe"])
a.box((0, AS_H + 0.2, -SHED_D / 2), (SHED_W + 0.4, 0.4, SHED_D + 0.4), m["roof"], solid=True)      # the roof
for z in (-12.0, -28.0, -44.0, -60.0):
    a.box((0, AS_H + 0.5, z), (SHED_W - 10.0, 0.3, 3.0), m["glass"])                                # rooflights
    for x in range(-35, 36, 10):                                                                     # lamps under the roof
        a.box((x, AS_H - 1.4, z), (1.6, 0.25, 0.6), m["white"])
x0, x1 = FRONT_DOOR[0] - FRONT_DOOR[1] / 2, FRONT_DOOR[0] + FRONT_DOOR[1] / 2                       # the roller door, up
a.box((FRONT_DOOR[0], FRONT_DOOR[2] + 0.6, 0.4), (FRONT_DOOR[1] + 0.6, 1.2, 0.8), m["steel_dark"])
for z in LINES:                                                                                      # the conveyor lines
    a.box((0, 0.45, z), (70.0, 0.9, 1.4), m["steel_dark"], solid=True)
    a.box((0, 0.93, z), (70.0, 0.06, 1.2), m["rubber"])
    for k in range(15):
        a.box((-35.0 + k * 5.0, 0.98, z), (0.1, 0.04, 1.2), m["steel"])
    for k in range(7):                                                                               # robot arms, alternate sides
        x = -30.0 + k * 10.0
        side = 1 if k % 2 == 0 else -1
        bz = z + side * 2.2
        a.box((x, 0.4, bz), (1.2, 0.8, 1.2), m["stripe"], solid=True)
        a.box((x, 1.6, bz), (0.5, 1.8, 0.5), m["stripe"])
        a.beam((x, 2.5, bz), (x + 0.6, 3.1, bz - side * 1.4), 0.4, 0.4, m["stripe"])
        a.beam((x + 0.6, 3.1, bz - side * 1.4), (x + 0.4, 1.6, z), 0.3, 0.3, m["steel"])
        a.box((x + 0.4, 1.45, z), (0.5, 0.3, 0.5), m["steel_dark"])
    for k in range(6):                                                                               # half-built robots on the belt
        x = -27.0 + k * 11.0
        a.box((x, 1.35, z), (1.0, 0.8, 0.8), m["panel"])
        a.box((x, 1.85, z), (0.6, 0.25, 0.5), m["steel_dark"])
    for x in (-36.0, 36.0):                                                                          # yellow guard rails at the ends
        a.box((x, 0.55, z), (0.1, 1.1, 2.6), m["yellow"])
a.box((32.0, 3.0, -8.0), (12.0, 6.0, 6.0), m["glass"])                                               # the foreman's glazed office
a.box((32.0, 6.1, -8.0), (12.4, 0.2, 6.4), m["band"])
a.box((32.0, 3.0, -8.0), (12.0, 6.0, 6.0), m["glass"], solid=True, seen=False)
mark(a, m, (W2 - 4.0, AS_H - 0.8, 0.35), (0, 1), 0.7)
a.done("The MRMC's assembly hall, the factory floor: hollow, 90 x 70 m, 12 m high, an open roller door and a staff door in front, a "
       "doorway at each end; two conveyor lines with robot arms and half-built robots, walkways, lamps under the roof. Zero at the "
       "middle of its front face; the hall to the north. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 20), ("back", 210, 20)), middle=bl((0, 6, -35)))


# ---------------------------------------------------------------------------------------
# The office block.
OF_W, OF_D, OF_FLOOR, OF_FLOORS = 34.0, 22.0, 3.8, 11
OF_H = OF_FLOOR * OF_FLOORS + 1.0

m = start()
o = Build("mrmc_office")
o.box((0, OF_H / 2, -OF_D / 2), (OF_W, OF_H, OF_D), m["concrete"], solid=True)
for f in range(OF_FLOORS):
    y = f * OF_FLOOR + 2.2
    for z in (0.05, -OF_D - 0.05):
        o.box((0, y, z), (OF_W - 1.6, 2.3, 0.08), m["glass"])
    for x in (-OF_W / 2 - 0.05, OF_W / 2 + 0.05):
        o.box((x, y, -OF_D / 2), (0.08, 2.3, OF_D - 1.6), m["glass"])
for k in range(11):                                                            # the fins on front and back
    x = -OF_W / 2 + 0.8 + k * (OF_W - 1.6) / 10
    for z in (0.25, -OF_D - 0.25):
        o.box((x, OF_H / 2, z), (0.3, OF_H, 0.5), m["concrete"])
o.box((0, OF_H + 2.5, -OF_D / 2), (OF_W - 6.0, 5.0, OF_D - 6.0), m["steel_dark"], solid=True)     # the plant crown
for z in (0.3, -OF_D - 0.3):
    o.box((0, OF_H - 0.4, z), (OF_W + 0.6, 0.8, 0.1), m["stripe"])
mark(o, m, (-8.0, OF_H + 2.5, -3.0 + 0.4), (0, 1), 2.2)                          # the mark and MEGACORP, high on the front
word(o, m["word"], "MEGACORP", (5.0, OF_H + 2.5, -3.0 + 0.45), (1, 0), 0.42, 0.22)
o.box((0, OF_H + 2.5, -3.0 + 0.2), (OF_W - 5.0, 5.0, 0.3), m["band"], solid=True)
mark(o, m, (-OF_W / 2 + 2.6, OF_H + 2.5, -OF_D / 2), (-1, 0), 2.2)               # and on its west side
o.box((0, 2.0, 0.6), (10.0, 4.0, 0.1), m["glass"])                                # the entrance
o.box((0, 4.3, 3.0), (14.0, 0.4, 6.0), m["band"], solid=True)
o.box((0, 4.05, 6.0), (14.0, 0.15, 0.1), m["stripe"])
for x in (-6.5, 6.5):
    o.box((x, 2.1, 5.6), (0.3, 4.2, 0.3), m["steel"])
o.done("The MRMC's office block: 34 x 22 m, eleven floors and a plant crown (46 m), ribbons of glass between concrete fins, the mark and "
       "MEGACORP high on its front, the mark on its west side, a glazed entrance under a canopy. Zero at the middle of its front face; "
       "the block behind it. Solid shape: 'solid-colonly'.", shots=(("front", 25, 30), ("back", 205, 30)), middle=bl((0, 22, -11)))


# ---------------------------------------------------------------------------------------
# The showroom.
SR_W, SR_D, SR_H = 36.0, 18.0, 7.0
PLINTHS = [(-11.0, -9.0), (0.0, -10.0), (11.0, -9.0)]

m = start()
r = Build("mrmc_showroom")
r.box((0, 0.15, -SR_D / 2), (SR_W + 2.0, 0.3, SR_D + 2.0), m["stone"], solid=True)
r.wall("x", 0.0, -SR_W / 2, SR_W / 2, SR_H, m["glass"], gaps=[(0.0, 3.2, 0.0, 3.0)], thick=0.12, bottom=0.3)
r.wall("x", -SR_D, -SR_W / 2, SR_W / 2, SR_H, m["glass"], thick=0.12, bottom=0.3)
r.wall("z", -SR_W / 2, -SR_D, 0.0, SR_H, m["glass"], thick=0.12, bottom=0.3)
r.wall("z", SR_W / 2, -SR_D, 0.0, SR_H, m["glass"], thick=0.12, bottom=0.3)
for k in range(10):                                                            # mullions
    x = -SR_W / 2 + k * SR_W / 9
    for z in (0.0, -SR_D):
        r.box((x, SR_H / 2, z), (0.15, SR_H, 0.2), m["frame"])
r.box((0, SR_H + 0.3, -SR_D / 2), (SR_W + 3.0, 0.6, SR_D + 3.0), m["white"], solid=True)
r.box((0, SR_H + 0.1, 1.45), (SR_W + 3.0, 0.2, 0.1), m["stripe"])
for x, z in PLINTHS:
    r.slab([(px + x, pz + z) for px, pz in ring(2.2, 16)], 0.3, 0.8, m["white"], solid=True)
    r.slab([(px + x, pz + z) for px, pz in ring(2.25, 16)], 0.78, 0.82, m["stripe"])
mark(r, m, (-SR_W / 2 + 3.0, SR_H - 1.0, 0.15), (0, 1), 0.9)
r.done("The MRMC's showroom: a glass pavilion 36 x 18 m, 7 m high, doors in front, a stone floor and three plinths. Zero at the middle "
       "of its front face; the pavilion behind. Solid shape: 'solid-colonly'.", shots=(("front", 30, 10), ("back", 210, 10)), middle=bl((0, 3, -9)))


# ---------------------------------------------------------------------------------------
# The test track.
TR_STRAIGHT, TR_R, TR_WIDE = 14.0, 26.0, 8.0


def track_line(steps=16):
    """The track's middle line round the oval, as places (x, z)."""
    pts = []
    for k in range(steps + 1):                                                  # the east bend
        t = -math.pi / 2 + math.pi * k / steps
        pts.append((TR_STRAIGHT + TR_R * math.cos(t), TR_R * math.sin(t)))
    for k in range(steps + 1):                                                  # the west bend
        t = math.pi / 2 + math.pi * k / steps
        pts.append((-TR_STRAIGHT + TR_R * math.cos(t), TR_R * math.sin(t)))
    return pts + [pts[0]]


m = start()
t = Build("mrmc_track", solid_name=None)
line = track_line()
for p, q in zip(line, line[1:]):
    t.beam((p[0], 0.03, p[1]), (q[0], 0.03, q[1]), TR_WIDE + 0.6, 0.04, m["tarmac"])
for off in (-TR_WIDE / 2 + 0.3, TR_WIDE / 2 - 0.3):
    for n, (p, q) in enumerate(zip(line, line[1:])):
        dx, dz = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dz) or 1.0
        nx, nz = -dz / L, dx / L
        a_, b_ = (p[0] + nx * off, 0.06, p[1] + nz * off), (q[0] + nx * off, 0.06, q[1] + nz * off)
        bend = abs(p[0]) > TR_STRAIGHT - 0.1 and abs(q[0]) > TR_STRAIGHT - 0.1
        t.beam(a_, b_, 0.6 if bend else 0.15, 0.06 if bend else 0.01, m["stripe" if bend and n % 2 else ("kerb_white" if bend else "line")])
t.box((0, 0.06, -TR_R), (0.6, 0.01, TR_WIDE), m["line"])                      # the start line
for k in range(4):
    t.box((0.8 + k * 0.0, 0.065, -TR_R - TR_WIDE / 2 + 1 + k * 2), (0.6, 0.01, 1.0), m["black"])
t.done("The MRMC's test track: a loop of tarmac 8 m wide round an 88 x 60 m oval, white edges, amber and white kerbs on the bends, a "
       "start line. Drawn only. Zero at its middle.", shots=(("front", 30, 60), ("back", 210, 60)), middle=bl((0, 0, 0)))


# ---------------------------------------------------------------------------------------
# A robot, a driverless van and a lorry.
m = start()
b = Build("mrmc_robot")
for x in (-0.55, 0.55):                                                         # the tracks
    b.box((x, 0.3, 0), (0.35, 0.6, 1.3), m["rubber"])
    b.box((x, 0.3, 0), (0.37, 0.2, 1.1), m["steel_dark"])
b.box((0, 0.75, 0), (1.0, 0.4, 0.9), m["steel_dark"])
b.box((0, 1.4, 0), (1.2, 0.9, 0.8), m["panel"])                                  # the torso
b.box((0, 1.3, 0.41), (1.22, 0.18, 0.02), m["stripe"])
b.box((0.35, 1.65, 0.41), (0.2, 0.2, 0.02), m["red"])
b.box((0, 2.05, 0), (0.7, 0.42, 0.6), m["panel"])                                 # the head
b.box((0, 2.07, 0.31), (0.55, 0.13, 0.02), m["glass"])                            # its visor (lit at night)
b.box((0, 2.32, 0), (0.06, 0.25, 0.06), m["steel_dark"])
for x in (-0.75, 0.75):                                                         # the arms
    b.box((x, 1.5, 0.1), (0.25, 0.25, 0.55), m["steel_dark"])
    b.box((x, 1.2, 0.35), (0.22, 0.6, 0.22), m["stripe"])
    for dx in (-0.08, 0.08):
        b.box((x + dx, 0.8, 0.42), (0.06, 0.25, 0.1), m["steel"])
b.hit((0, 1.15, 0), (1.7, 2.3, 1.3))
b.done("The MRMC's robot: chunky and boxy, 2.3 m, a tracked base, a grey torso with the amber stripe, a head with a visor, two arms with "
       "claws. Zero on the ground at its middle, facing south. Solid as one box. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 2), ("back", 210, 2)), middle=bl((0, 1.2, 0)))

VAN_L, VAN_W = 5.6, 2.1
m = start()
n = Build("mrmc_van")
n.box((0, 1.45, 0), (VAN_W, 2.0, VAN_L), m["white"])
n.box((0, 2.5, VAN_L / 2 - 1.2), (VAN_W - 0.1, 0.1, 2.2), m["white"])
n.box((0, 1.9, VAN_L / 2 + 0.01), (VAN_W - 0.3, 0.7, 0.02), m["glass"])          # a dark band where a windscreen would be
for x in (-VAN_W / 2 - 0.01, VAN_W / 2 + 0.01):
    n.box((x, 1.0, 0), (0.02, 0.35, VAN_L - 0.4), m["band"])
    n.box((x, 0.8, 0), (0.02, 0.1, VAN_L - 0.4), m["stripe"])
    mark(n, m, (x, 1.8, -0.8), (1 if x > 0 else -1, 0), 0.4, depth=0.02)
for z in (VAN_L / 2 - 1.0, -VAN_L / 2 + 1.0):
    for x in (-0.85, 0.85):
        n.box((x, 0.35, z), (0.3, 0.7, 0.7), m["rubber"])
n.slab([(px, pz + 0.3) for px, pz in ring(0.3, 12)], 2.45, 2.75, m["black"])      # the lidar
n.box((0, 2.5, -VAN_L / 2 + 0.6), (1.6, 0.1, 0.25), m["stripe"])
for x in (-0.75, 0.75):
    n.box((x, 0.9, VAN_L / 2 + 0.01), (0.35, 0.15, 0.02), m["white"])
    n.box((x, 0.9, -VAN_L / 2 - 0.01), (0.3, 0.2, 0.02), m["red"])
n.hit((0, 1.3, 0), (VAN_W, 2.6, VAN_L))
n.done("The MRMC's driverless van: 5.6 m, a white box body with no driver's door, the navy band and amber stripe, the mark, a lidar on "
       "the roof. Zero on the ground at its middle, its front to the south. Solid as one box. Solid shape: 'solid-colonly'.",
       shots=(("front", 35, 4), ("back", 215, 4)), middle=bl((0, 1.2, 0)))

TR_LEN, TR_W = 16.5, 2.55
m = start()
l = Build("mrmc_lorry")
L2 = TR_LEN / 2
l.box((0, 0.9, 0), (1.0, 0.3, TR_LEN - 0.4), m["steel_dark"])
for z in (L2 - 1.2, L2 - 4.4, -L2 + 1.6, -L2 + 2.9, -L2 + 4.2):
    for x in (-1.0, 1.0):
        l.box((x, 0.5, z), (0.45, 1.0, 1.0), m["rubber"])
l.box((0, 1.9, L2 - 1.1), (TR_W, 2.2, 2.0), m["white"])
l.box((0, 2.4, L2 - 0.08), (TR_W - 0.3, 0.9, 0.04), m["glass"])
l.box((0, 1.0, L2 + 0.03), (TR_W - 0.2, 0.3, 0.1), m["steel_dark"])
l.box((0, 2.65, -1.5), (TR_W, 2.7, TR_LEN - 4.0), m["band"])
for x in (-TR_W / 2 - 0.01, TR_W / 2 + 0.01):
    l.box((x, 1.5, -1.5), (0.02, 0.25, TR_LEN - 4.2), m["stripe"])
    mark(l, m, (x, 2.8, -1.5), (1 if x > 0 else -1, 0), 0.9, depth=0.02)
l.hit((0, 2.0, 0), (TR_W, 4.0, TR_LEN))
l.done("The MRMC's lorry: a white cab and a navy box trailer with the amber stripe and the mark, 16.5 m. Zero on the ground at its "
       "middle, its front to the south. Solid as one box. Solid shape: 'solid-colonly'.", shots=(("front", 35, 12), ("back", 215, 12)), middle=bl((0, 2, 0)))


# ---------------------------------------------------------------------------------------
# The gate: the guard hut and the sign.
m = start()
h = Build("mrmc_hut")
h.box((0, 0.15, -1.5), (4.6, 0.3, 3.4), m["concrete"], solid=True)
h.box((0, 0.75, -1.5), (4.2, 0.9, 3.0), m["panel"], solid=True)
h.box((0, 2.0, -1.5), (4.2, 1.6, 3.0), m["glass"], solid=True)
for x in (-2.1, 0.0, 2.1):
    h.box((x, 2.0, 0.02), (0.1, 1.6, 0.06), m["frame"])
h.box((0, 3.0, -1.5), (5.0, 0.4, 3.8), m["band"])
h.box((0, 3.22, -1.5), (5.0, 0.06, 3.8), m["stripe"])
h.box((2.4, 1.6, 0.2), (0.3, 0.3, 0.2), m["steel_dark"])                        # a camera on its corner
h.done("The MRMC's guard hut: 4.2 x 3 m, glass all round over a grey dado, a flat navy roof with the amber stripe, a camera. Zero at "
       "the middle of its front face. Solid shape: 'solid-colonly'.", shots=(("front", 35, 4), ("back", 215, 4)), middle=bl((0, 1.6, -1.5)))

SIGN_W, SIGN_H = 6.0, 3.6
m = start()
g = Build("mrmc_sign")
g.box((0, 0.2, 0), (SIGN_W + 0.6, 0.4, 1.2), m["concrete"], solid=True)
g.box((0, 0.4 + SIGN_H / 2, 0), (SIGN_W, SIGN_H, 0.5), m["band"], solid=True)
g.box((0, 0.55, 0), (SIGN_W + 0.02, 0.22, 0.52), m["stripe"])
for s_ in (1, -1):
    z = s_ * 0.26
    mark(g, m, (-1.8, 2.6, z), (0, s_), 0.9, depth=0.02)
    word(g, m["word"], "MRMC", (s_ * 0.9, 2.6, z + s_ * 0.02), (s_, 0), 0.13, 0.09)
    word(g, m["mark_ring"], "MEGACORP ROBOTICS", (0, 1.15, z + s_ * 0.02), (s_, 0), 0.04, 0.035)
g.done("The MRMC's gate sign: a navy monolith 6 m wide, the mark, MRMC and MEGACORP ROBOTICS on both faces. Zero on the ground at its "
       "middle; its faces look north and south. Solid shape: 'solid-colonly'.", shots=(("front", 5, 3), ("back", 185, 3)), middle=bl((0, 2, 0)))


# ---------------------------------------------------------------------------------------
# The fence: a palisade you see through.
FENCE_LEN, FENCE_H = 10.0, 3.0
m = start()
f = Build("mrmc_fence")
for x in (-FENCE_LEN / 2, FENCE_LEN / 2):
    f.box((x, FENCE_H / 2, 0), (0.14, FENCE_H, 0.14), m["steel_dark"])
for y in (0.4, FENCE_H - 0.4):
    f.box((0, y, 0.06), (FENCE_LEN, 0.08, 0.05), m["steel_dark"])
k = -FENCE_LEN / 2 + 0.25
while k < FENCE_LEN / 2:
    f.box((k, FENCE_H / 2 - 0.1, 0.1), (0.07, FENCE_H - 0.2, 0.03), m["frame"])
    f.beam((k, FENCE_H - 0.2, 0.1), (k, FENCE_H + 0.15, -0.15), 0.07, 0.03, m["frame"])       # the top bent out
    k += 0.5
f.hit((0, FENCE_H / 2, 0), (FENCE_LEN, FENCE_H, 0.2))
f.done("The MRMC's fence: 10 m of steel palisade, 3 m high, bars you see through, its top bent out. Zero at its middle on the ground, "
       "along x. Solid as one panel. Solid shape: 'solid-colonly'.", shots=(("front", 20, 4), ("back", 200, 4)), middle=bl((0, 1.5, 0)))
