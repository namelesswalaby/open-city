"""The police station: the first buildings made as models and assembled in a Godot scene
(mods/base/blocks/police_station.tscn) instead of being drawn as boxes from a list.

Run with:  python art/build.py police_station
Writes three models to mods/base/models/ and their records to art/data/:

  police_station.glb   the station and jail: a three-storey brick block whose ground floor
                       is rooms (see the list by "Inside the block"), a single-storey front
                       office you walk into, a canopy, a sign board, two blue lamps, and a
                       mast on the roof. The two upper floors are solid.
                       Its zero is on the ground in the middle of its footprint; the
                       front door faces the front (-Y here, +Z in the game).
  police_garage.glb    a two-bay garage you can drive into. Zero in the middle of its floor.
  yard_wall.glb        six metres of yard wall with a pier at one end, to be set end to
                       end. It reaches 1.5 m below its zero so that a run of them can
                       step down a slope with no gap underneath.

Buildings are measured here as the game sees them: x to the east, y up, z to the south,
in metres from the model's zero (the helpers below turn that into Blender's axes).

What you bump into is a second object in each file, "solid-colonly" (or
"solid-convcolonly" for a plain box). Godot's importer turns an object with that ending
into a StaticBody3D with a collision shape and leaves its mesh out, so the walls you see
and the walls you hit are listed together, one line each, in wall().

Roles: "brick", "footing", "stone", "trim", "glass", "roof", "metal", "dark", "blue",
"white", "floor", "ceiling", "inner", "bars", "door", "garage", "garage_floor", "wall".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

T = 0.25          # an outer wall's thickness
INNER = 0.16      # an inner wall's


def start():
    oc.reset()
    return {
        "brick": oc.mat("brick", "#8a5a48"),
        "footing": oc.mat("footing", "#5a3b30"),
        "stone": oc.mat("stone", "#a8a090"),
        "trim": oc.mat("trim", "#c9c2b0"),
        "glass": oc.mat("glass", "#26323e", rough=0.3),
        "roof": oc.mat("roof", "#4b4b4b"),
        "metal": oc.mat("metal", "#9a9a9a", rough=0.6),
        "dark": oc.mat("dark", "#3a3a40"),
        "blue": oc.mat("blue", "#2a4fb0", rough=0.5),
        "white": oc.mat("white", "#e6e6e1", rough=0.5),
        "floor": oc.mat("floor", "#6f6a60"),
        "ceiling": oc.mat("ceiling", "#cdc8ba"),
        "inner": oc.mat("inner", "#8f959a"),
        "bars": oc.mat("bars", "#4a4f55", rough=0.5),
        "door": oc.mat("door", "#2f3b52"),
        "garage": oc.mat("garage", "#7a6f66"),
        "garage_floor": oc.mat("garage_floor", "#55524c"),
        "wall": oc.mat("wall", "#8a8478"),
    }


class Build:
    """Two parts: what is seen and what is solid. Boxes are given the game's way:
    centre (x, y, z) and size (along x, up, along z)."""

    def __init__(self, name, solid_name="solid-colonly"):
        self.seen = oc.Part(name)
        self.solid = oc.Part(solid_name)
        self.any = None

    def box(self, c, s, material, solid=False, seen=True):
        self.any = self.any or material
        if seen:
            self.seen.box((c[0], -c[2], c[1]), (s[0], s[2], s[1]), material)
        if solid:
            self.solid.box((c[0], -c[2], c[1]), (s[0], s[2], s[1]), self.any)

    def hit(self, c, s):
        """Something solid that is not drawn (one thin wall standing in for a row of bars)."""
        self.box(c, s, self.any, solid=True, seen=False)

    def wall(self, along, at, a, b, top, material, gaps=(), thick=T, bottom=0.0):
        """A wall from a to b along "x" or "z", standing at `at` on the other axis, from
        `bottom` to `top`, with gaps: (middle, width, sill, head). Solid."""
        cuts = sorted(gaps)
        cursor = a
        pieces = []
        for mid, width, sill, head in cuts:
            left, right = mid - width / 2, mid + width / 2
            if left > cursor:
                pieces.append((cursor, left, bottom, top))
            if head < top:
                pieces.append((left, right, head, top))
            if sill > bottom:
                pieces.append((left, right, bottom, sill))
            cursor = right
        if cursor < b:
            pieces.append((cursor, b, bottom, top))
        for p0, p1, y0, y1 in pieces:
            mid, long = (p0 + p1) / 2, p1 - p0
            if along == "x":
                self.box((mid, (y0 + y1) / 2, at), (long, y1 - y0, thick), material, solid=True)
            else:
                self.box((at, (y0 + y1) / 2, mid), (thick, y1 - y0, long), material, solid=True)

    def bars(self, along, at, a, b, top, material, gap=0.14):
        """A run of upright bars with two rails, and one thin solid wall for all of them."""
        n = max(2, int(round((b - a) / gap)) + 1)
        for i in range(n):
            p = a + (b - a) * i / (n - 1)
            c = (p, top / 2, at) if along == "x" else (at, top / 2, p)
            self.box(c, (0.045, top, 0.045), material)
        mid, long = (a + b) / 2, b - a
        for y in (0.14, top * 0.55):
            self.box((mid, y, at) if along == "x" else (at, y, mid), (long, 0.06, 0.06) if along == "x" else (0.06, 0.06, long), material)
        self.hit((mid, top / 2, at) if along == "x" else (at, top / 2, mid), (long, top, 0.08) if along == "x" else (0.08, top, long))

    def fitting(self, x, y, z, material):
        """A strip lamp's fitting on a ceiling (the light itself is a node in the Godot scene)."""
        self.box((x, y - 0.035, z), (1.3, 0.07, 0.34), material)

    def done(self, name, notes):
        record = oc.export(name, [self.seen, self.solid], notes=notes)
        oc.preview(name, record["size_m"])
        return record


# --- The station. Zero at the middle of its footprint: the block runs 19 m either side
# --- in x and from z = -14.5 (the back) to z = 5.5; the front office from 5.5 to 14.5.
m = start()
s = Build("police_station")

# The main block: 38 x 10 x 20. The ground floor is rooms (the police side to the west, the
# jail to the east, a corridor between two bands of rooms); the two floors above are solid.
BX, BZ, BH = 38.0, 20.0, 10.0
bz = -4.5                                   # its middle in z
south, north = bz + BZ / 2, bz - BZ / 2
GF = 3.3                                    # the ground floor's ceiling
H = GF - 0.02
STAFF, VISIT = -2.0, 1.9                    # the two doors from the front office, in x
YARD_Z, SALLY_Z = -8.0, 2.5                 # the two doors in the east wall, in z


def door(mid, width=1.0):
    return (mid, width, 0.0, 2.1)


s.box((0, (GF + BH) / 2, bz), (BX, BH - GF, BZ), m["brick"], solid=True)
s.wall("x", north + T / 2, -BX / 2, BX / 2, GF, m["brick"], gaps=[door(0.0, 1.2)])
s.wall("x", south - T / 2, -BX / 2, BX / 2, GF, m["brick"], gaps=[door(STAFF), door(VISIT)])
s.wall("z", -BX / 2 + T / 2, north + T, south - T, GF, m["brick"])
s.wall("z", BX / 2 - T / 2, north + T, south - T, GF, m["brick"], gaps=[door(YARD_Z, 1.1), door(SALLY_Z, 1.2)])
s.box((0, 0.02, bz), (BX - 0.5, 0.02, BZ - 0.5), m["floor"])
s.box((0, GF - 0.02, bz), (BX - 0.5, 0.02, BZ - 0.5), m["ceiling"])
s.box((0, -1.0, bz), (BX, 2.0, BZ), m["footing"])                           # below the ground, for a slope


def plinth(along, at, a, b, gaps=()):
    """A stone plinth along the foot of an outer wall, broken at doors."""
    runs, cursor = [], a
    for mid, width in sorted(gaps):
        runs.append((cursor, mid - width / 2))
        cursor = mid + width / 2
    runs.append((cursor, b))
    for p0, p1 in runs:
        if p1 - p0 > 0.05:
            if along == "x":
                s.box(((p0 + p1) / 2, 0.45, at), (p1 - p0, 0.9, 0.2), m["stone"])
            else:
                s.box((at, 0.45, (p0 + p1) / 2), (0.2, 0.9, p1 - p0), m["stone"])


plinth("x", north - 0.05, -BX / 2 - 0.15, BX / 2 + 0.15, gaps=[(0.0, 1.5)])
plinth("x", south + 0.05, -BX / 2 - 0.15, -13.0)
plinth("x", south + 0.05, 3.0, BX / 2 + 0.15)
plinth("z", -BX / 2 - 0.05, north, south)
plinth("z", BX / 2 + 0.05, north, -0.5, gaps=[(YARD_Z, 1.4)])                # (the garage stands against the rest)
s.box((0, 3.75, bz), (BX + 0.16, 0.22, BZ + 0.16), m["trim"])               # a string course over the ground floor
s.box((0, BH - 0.2, bz), (BX + 0.5, 0.4, BZ + 0.5), m["trim"])              # cornice
for x, z, sx, sz in ((0, bz - BZ / 2 + 0.15, BX, 0.3), (0, bz + BZ / 2 - 0.15, BX, 0.3),
                     (-BX / 2 + 0.15, bz, 0.3, BZ - 0.6), (BX / 2 - 0.15, bz, 0.3, BZ - 0.6)):
    s.box((x, BH + 0.35, z), (sx, 0.7, sz), m["brick"], solid=True)         # parapet
s.box((0, BH + 0.03, bz), (BX - 0.6, 0.06, BZ - 0.6), m["roof"], solid=True)

# Windows: a pane a hand's breadth proud of the wall and a stone sill under it.
for floor in range(3):
    y = 1.15 + 3.3 * floor
    for j in range(7):
        x = -BX / 2 + BX / 7 * (j + 0.5)
        if not (floor == 0 and abs(x - (-5.0)) < 8.6):                      # the front office stands against these
            s.box((x, y + 0.85, south + 0.03), (2.4, 1.7, 0.08), m["glass"])
            s.box((x, y - 0.08, south + 0.1), (2.7, 0.16, 0.24), m["trim"])
        if not (floor == 0 and j == 3):                                     # the back door is here
            s.box((x, y + 0.85, north - 0.03), (2.4, 1.7, 0.08), m["glass"])
            s.box((x, y - 0.08, north - 0.1), (2.7, 0.16, 0.24), m["trim"])
    for j in range(3):
        z = north + BZ / 3 * (j + 0.5)
        for side in (-1, 1):
            if side == 1 and floor == 0 and z > -3.0:
                continue                                                    # the garage stands against this one
            s.box((side * (BX / 2 + 0.03), y + 0.85, z), (0.08, 1.7, 2.4), m["glass"])
            s.box((side * (BX / 2 + 0.1), y - 0.08, z), (0.24, 0.16, 2.7), m["trim"])
# The back door, to the yard (an open doorway), and its step.
s.box((0, 2.3, north - 0.08), (1.7, 0.24, 0.18), m["trim"])
s.box((0, 0.08, north - 0.5), (2.0, 0.16, 1.0), m["stone"], solid=True)

# On the roof: a stair hut, three coolers, and the mast with its arm and two dishes.
s.box((-12, BH + 1.3, -9), (4.0, 2.6, 3.0), m["stone"], solid=True)
s.box((-12, BH + 2.65, -9), (4.3, 0.12, 3.3), m["roof"], solid=True)
s.box((-12, BH + 1.05, -7.46), (1.0, 2.1, 0.08), m["door"])
for x, z in ((-2, -11), (1, -11), (-2, -8.5)):
    s.box((x, BH + 0.5, z), (1.6, 0.9, 1.2), m["metal"], solid=True)
    s.box((x, BH + 0.97, z), (1.2, 0.05, 0.8), m["dark"])
s.box((14, BH + 7.0, -10.5), (0.4, 14.0, 0.4), m["metal"], solid=True)
s.box((14, BH + 12.0, -10.5), (3.2, 0.22, 0.22), m["metal"])
s.box((12.6, BH + 12.5, -10.5), (0.5, 0.8, 0.15), m["white"])
s.box((15.4, BH + 12.5, -10.5), (0.5, 0.8, 0.15), m["white"])
s.box((14, BH + 14.15, -10.5), (0.12, 0.3, 0.12), m["blue"])

# The front office: 16 x 4.2 x 9, its back wall the block's front. You walk into it.
OX, OH = -5.0, 4.2                          # its middle in x, and its height
w, e, n_, f = OX - 8.0, OX + 8.0, 5.5, 14.5                                 # west, east, back and front faces
door_x, win_x = OX - 3.0, OX + 3.5
s.wall("x", f - T / 2, w, e, OH, m["stone"], gaps=[(door_x, 1.8, 0.0, 2.3), (win_x, 5.0, 0.9, 2.5)])
s.wall("x", n_ + T / 2, w, e, OH, m["stone"], gaps=[door(STAFF), door(VISIT)])
s.wall("z", w + T / 2, n_ + T, f - T, OH, m["stone"])
s.wall("z", e - T / 2, n_ + T, f - T, OH, m["stone"])
s.box((OX, OH + 0.15, 10.0), (16.4, 0.3, 9.4), m["trim"], solid=True)       # the roof and its edge
s.box((OX, OH + 0.32, 10.0), (15.8, 0.05, 8.8), m["roof"], solid=True)
s.box((OX, OH - 0.03, 10.0), (15.5, 0.02, 8.5), m["ceiling"])
s.box((OX, 0.02, 10.0), (15.5, 0.02, 8.5), m["floor"])
s.box((OX, -0.75, 10.0), (16.0, 1.5, 9.0), m["footing"])
# Round the door and the window: a frame, a sill, a canopy, the sign board, the blue lamps.
s.box((door_x, 2.36, f + 0.02), (2.1, 0.12, 0.3), m["trim"])
s.box((win_x, 0.86, f + 0.06), (5.3, 0.1, 0.3), m["trim"])
s.box((door_x, 2.62, f + 0.7), (3.2, 0.14, 1.4), m["blue"], solid=True)
s.box((OX, OH + 0.75, f - 0.15), (9.0, 0.9, 0.25), m["blue"], solid=True)
s.box((OX, OH + 0.75, f - 0.01), (7.6, 0.26, 0.04), m["white"])
for x in (door_x - 2.6, door_x + 2.6):
    s.box((x, 1.5, f + 0.4), (0.22, 3.0, 0.22), m["dark"], solid=True)
    s.box((x, 3.3, f + 0.4), (0.5, 0.6, 0.5), m["blue"])
    s.box((x, 3.64, f + 0.4), (0.6, 0.08, 0.6), m["dark"])

# Inside the front office (the lobby): the front desk is a walled corner with a wide
# opening over a sill, a door at its side for the staff, and the staff door behind it.
OT = OH - 0.04
s.wall("x", 8.6, -5.0, 0.5, OT, m["inner"], thick=INNER, gaps=[(-2.25, 4.0, 1.05, 2.2)])
s.wall("z", -5.0, n_ + T, 8.6, OT, m["inner"], thick=INNER, gaps=[door(7.3, 0.9)])
s.wall("z", 0.5, n_ + T, 8.6, OT, m["inner"], thick=INNER)

# Inside the block. Its rooms, in metres from the model's zero:
#   corridor            z -5.25 to -3.25, the whole length; a barred gate across it at x = 1
#   squad room          x -18.75 to -5, south of the corridor
#   interview 1 and 2   x -5 to -2 and -2 to 1, z -3.25 to 1.5
#   records             x -5 to 1, z 1.5 to 5.25 (behind the front desk)
#   visitation          x 1 to 5, south of the corridor, split by a glazed sill at z = 1
#   booking             x 5 to 18.75, south of the corridor; in it the property room
#                       (x 5 to 8.5, z 1.5 to 5.25) and two holding cells (x 10.5 to 16.5, z 2.6 to 5.25)
#   lockers, evidence, armoury, dispatch   north of the corridor, x -18.75, -14, -9.5, -6 to -1
#   back hall           x -1 to 1, from the yard door to the corridor
#   control room        x 1 to 5, z -9.5 to -5.25, a window onto the day room
#   kitchen             x 1 to 5, z -14.25 to -9.5
#   day room            x 5 to 18.75, z -11.25 to -5.25, and five cells north of it
X0, X1, Z0, Z1 = -BX / 2 + T, BX / 2 - T, north + T, south - T
CS, CN = -3.25, -5.25                       # the corridor's two walls
CB, HB = -11.25, 2.6                        # the line of the cell block's bars, and the holding cells'


def iw(along, at, a, b, gaps=()):
    s.wall(along, at, a, b, H, m["inner"], gaps=gaps, thick=INNER)


def cell_front(z, x0, x1, swing):
    """Bars across a cell's front with a gateway at its east end, the gate standing open."""
    gate = x1 - 0.9
    s.bars("x", z, x0, gate - 0.5, 2.3, m["bars"])
    s.bars("x", z, gate + 0.5, x1, 2.3, m["bars"])
    s.bars("z", gate + 0.5, min(z + swing * 0.05, z + swing * 1.0), max(z + swing * 0.05, z + swing * 1.0), 2.2, m["bars"])


iw("x", CS, X0, X1, gaps=[door(-12.0), door(-3.5), door(-0.5), door(3.0), door(12.0)])
iw("x", CN, X0, X1, gaps=[door(-16.4), door(-11.75), door(-7.75), door(-3.5), (0.0, 2.0 - INNER, 0.0, H), door(3.0), door(8.0)])
for x in (-14.0, -9.5, -6.0, -1.0):
    iw("z", x, Z0, CN)
iw("z", 1.0, Z0, Z1, gaps=[door(-4.25)])                                    # the jail begins here
s.bars("x", CS - 0.14, 1.1, 2.0, 2.1, m["bars"])                            # its gate, open against the wall
iw("z", 5.0, Z0, Z1, gaps=[door(-10.4), (-7.4, 3.0, 1.0, 2.2), (-4.25, 2.0 - INNER, 0.0, H)])
iw("x", -9.5, 1.0, 5.0)
CELLS = [(5.0 + 2.75 * i, 5.0 + 2.75 * (i + 1)) for i in range(5)]
for x0, x1 in CELLS:
    if x0 > 5.0:
        iw("z", x0, Z0, CB)
    cell_front(CB, x0 + INNER / 2, min(x1, X1) - INNER / 2, 1)
s.wall("x", CB, 5.0, X1, H, m["inner"], thick=INNER, bottom=2.3)
iw("z", -5.0, CS, Z1, gaps=[door(3.4)])
iw("z", -2.0, CS, 1.5)
iw("x", 1.5, -5.0, 1.0)
iw("x", 1.0, 1.0, 5.0, gaps=[(3.0, 3.4, 1.0, 2.2)])
iw("x", 1.5, 5.0, 8.5)
iw("z", 8.5, 1.5, Z1, gaps=[door(3.4)])
HOLD = [(10.5, 13.5), (13.5, 16.5)]
for x in (10.5, 13.5, 16.5):
    iw("z", x, HB, Z1)
for x0, x1 in HOLD:
    cell_front(HB, x0 + INNER / 2, x1 - INNER / 2, -1)
s.wall("x", HB, 10.5, 16.5, H, m["inner"], thick=INNER, bottom=2.3)

# Lamp fittings, one under each of the scene's room lamps: (x, z), then the ceiling's height.
LAMPS = [(OX - 3.875, 10.0, OH), (OX + 3.875, 10.0, OH), (-2.25, 7.2, OH),
         (-15.0, 1.0, GF), (-8.5, 1.0, GF), (-2.0, 3.4, GF), (-3.5, -0.9, GF), (-0.5, -0.9, GF), (3.0, 1.0, GF),
         (12.0, -0.5, GF), (6.75, 3.4, GF), (13.5, 3.9, GF), (-10.0, -4.25, GF), (10.0, -4.25, GF),
         (-16.4, -9.75, GF), (-11.75, -9.75, GF), (-7.75, -9.75, GF), (-3.5, -9.75, GF), (0.0, -9.75, GF),
         (3.0, -7.4, GF), (3.0, -11.9, GF), (9.0, -8.25, GF), (15.0, -8.25, GF), (12.0, -12.75, GF)]
for x, z, top in LAMPS:
    s.fitting(x, top - 0.04, z, m["white"])

s.done("police_station", "The police station and jail: brick block 38 x 10 x 20 m whose ground floor is rooms (police side, jail side, five cells and two holding cells), and a walk-in front office 16 x 4.2 x 9 m. "
       "Zero on the ground at the middle of the footprint; the front door faces front. Solid shape: 'solid-colonly'.")


# --- The garage: 14 x 4.6 x 12, two bays open to the front. Zero in the middle of its floor.
m = start()
g = Build("police_garage")
GX, GH, GZ = 14.0, 4.6, 12.0
bays = (-3.2, 3.2)
g.wall("x", GZ / 2 - T / 2, -GX / 2, GX / 2, GH, m["garage"], gaps=[(b, 4.4, 0.0, 3.4) for b in bays])
g.wall("x", -GZ / 2 + T / 2, -GX / 2, GX / 2, GH, m["garage"])
g.wall("z", -GX / 2 + T / 2, -GZ / 2 + T, GZ / 2 - T, GH, m["garage"], gaps=[(-3.0, 1.2, 0.0, 2.1)])   # the door into booking
g.wall("z", GX / 2 - T / 2, -GZ / 2 + T, GZ / 2 - T, GH, m["garage"], gaps=[(0.0, 5.0, 2.6, 3.6)])
g.box((GX / 2 - T / 2, 3.1, 0.0), (0.06, 1.0, 5.0), m["glass"])              # a high strip of window on the east side
g.box((0, GH + 0.15, 0), (GX + 0.4, 0.3, GZ + 0.4), m["trim"], solid=True)
g.box((0, GH + 0.32, 0), (GX - 0.2, 0.05, GZ - 0.2), m["roof"], solid=True)
g.box((0, GH - 0.03, 0), (GX - 0.5, 0.02, GZ - 0.5), m["ceiling"])
g.box((0, 0.02, 0), (GX - 0.5, 0.02, GZ - 0.5), m["garage_floor"])
g.box((0, -0.75, 0), (GX, 1.5, GZ), m["footing"])
for b in bays:
    g.box((b, 3.55, GZ / 2 + 0.12), (4.7, 0.36, 0.3), m["metal"])            # the roller door, rolled up
    g.box((b, 3.33, GZ / 2 - 0.05), (4.4, 0.14, 0.06), m["dark"])
    g.box((b, 4.05, GZ / 2 + 0.02), (1.2, 0.5, 0.04), m["blue"])             # a bay plate
for x in (-3.4, 3.4):
    g.fitting(x, GH - 0.04, 0.0, m["white"])
g.done("police_garage", "Two-bay garage, 14 x 4.6 x 12 m, open to the front. Zero in the middle of its floor. Solid shape: 'solid-colonly'.")


# --- Six metres of yard wall, with a pier at its west end.
m = start()
y = Build("yard_wall", "solid-convcolonly")
y.box((0, 1.1, 0), (6.0, 2.2, 0.35), m["wall"])
y.box((0, 2.26, 0), (6.0, 0.12, 0.5), m["trim"])
y.box((-2.75, 1.25, 0), (0.5, 2.5, 0.55), m["wall"])
y.box((-2.75, 2.56, 0), (0.62, 0.12, 0.67), m["trim"])
y.box((0, -0.75, 0), (6.0, 1.5, 0.35), m["footing"])
y.hit((0, 0.35, 0), (6.0, 3.7, 0.5))
y.done("yard_wall", "Six metres of yard wall 2.2 m high, a pier at the west end, reaching 1.5 m below zero for slopes. Solid shape: 'solid-convcolonly'.")
