"""Oxgate's second college: the classroom wing (`oxgate_college_classroom_wing`).

30 x 70 m, two storeys, 1958. One room deep: every classroom has the west light and opens on a
corridor glazed towards a court on the east. The south end is the way in, a two-storey glass
hall with an open stair. A lecture theatre, a brick wedge that widens and climbs to the east,
pushes into the court near the south end; the laboratories close it at the north, with their
flues on the roof. In 1991 a lift was put in, in a brick that nearly matches, and two rooms lost
half their glass to insulated panels.

Game axes (x east, y up, z south), front (the glass hall) +Z, zero at the middle of the
footprint on the ground. The walls, stairs and furniture are `Hall`'s, in the main hall's script.

    python3 build.py oxgate_college_classroom_wing      (run from the art folder)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_college as cl
from oc_college import Painted
from oxgate_college_main_hall import COLOURS as MAIN, door, win

NAME = "oxgate_college_classroom_wing"
COLOURS = {k: MAIN[k] for k in ("buff_brick", "buff_dark", "concrete", "glass", "roof", "plaster", "ceiling", "lino", "wood", "chalkboard", "iron", "lamp", "hedge", "sign_panel")}
COLOURS.update({
    "aluminium": ("#b4bab9", 0.4),
    "panel": ("#4f8079", 0.6),           # the enamelled panels under the glass
    "panel_new": ("#cfcabb", 0.7),       # what was put in for glass in 1991
    "brick_new": ("#b98f62", 0.9),       # the lift's brick
    "door": ("#a4502f", 0.6),
    "seat": ("#c08a3a", 0.7),
    "paving": ("#aaa598", 0.95),
    "bark": ("#5c4a38", 0.95),
    "leaves": ("#6d8a45", 0.95),
})

Y0, Y1, RF = 0.04, 3.9, 7.5
T = 0.3
WX, KX, EX = -14.6, -4.5, -1.0            # west face, corridor wall, court face
N, S = -34.6, 33.0                        # the classroom bar
HX1, HN, HS = 5.0, 27.4, 34.0             # the glass hall
LX1, LN, LS = 13.0, -33.6, -19.0          # the laboratories
CUTS = [N, -26.4, -16.6, -8.6, 1.6, 9.4, 19.6, S]


def bar(b):
    """The classrooms and their corridor."""
    # the west side: seven rooms a floor, no two the same length
    ops = []
    for i, (a, c) in enumerate(zip(CUTS, CUTS[1:])):
        w, m = c - a - 1.5, (a + c) / 2 + (0.25 if i % 2 else -0.15)
        for y in (Y0, Y1):
            if (i, y) in ((2, Y0), (5, Y1)):                      # half the glass gone to panels
                ops.append(win(m - w / 4, w / 2, y + 0.9, y + 3.0, bars=2, rails=0))
                b.box((WX - 0.03, y + 1.95, m + w / 4), (0.04, 2.1, w / 2), "panel_new", faces={"left": "panel_new"})
            elif (i, y) == (0, Y0):                               # the boiler room: a high window
                ops.append(win(m, 3.0, 2.1, 3.0, bars=1, rails=0))
            else:
                ops.append(win(m, w, y + 0.9, y + 3.0, bars=max(3, round(w / 1.5)), rails=1) + (dict(panel=("panel", 0.76), runs=0.1),))
        if i:
            b.box((WX - 0.12, RF / 2, a), (0.34, RF, 0.5), "buff_brick")
    b.face("z", WX + T / 2, -1, N, S, Y0, RF, "buff_brick", ops, thick=T)
    b.box((WX - 0.2, 3.55, -2.2), (0.5, 0.1, 47.0), "concrete")          # a sunshade, but for the last room each end
    # south and north ends: blank brick, and a door by the bicycles
    b.face("x", S - T / 2, 1, WX + T, KX, Y0, RF, "buff_brick", [win(-6.3, 1.2, 0.9, 6.9, bars=0, rails=6)], thick=T)
    b.box((-10.6, 5.6, S + 0.06), (4.6, 1.2, 0.12), "sign_panel")
    b.face("x", N + T / 2, -1, WX + T, EX - T, Y0, RF, "buff_brick",
           [door(-2.8, 1.8, Y0, 2.35), win(-2.8, 1.8, Y1 + 0.5, Y1 + 2.9, bars=1), win(-11.2, 2.4, Y1 + 0.9, Y1 + 3.0, bars=1, rails=0)], thick=T)
    b.box((-2.8, 2.75, N), (3.0, 0.16, 0.8), "concrete")
    # the corridor's court side: glass, and brick where something stands against it
    g = [win(-13.8, 7.2, y + 0.7, y + 2.9, bars=4, rails=1) for y in (Y0, Y1)]
    g += [win(-6.2, 3.0, Y0 + 0.7, Y0 + 2.9, bars=1, rails=1), win(-4.6, 6.4, Y1 + 0.7, Y1 + 2.9, bars=3, rails=1), door(-3.2, 1.9, Y0, 2.4)]
    g += [win(1.6, 3.2, y + 0.7, y + 2.9, bars=1, rails=1) for y in (Y0, Y1)]
    g += [win(z, w, Y1 + 1.1, Y1 + 2.9, bars=1, rails=0) for z, w in ((11.4, 2.2), (16.6, 3.0), (21.0, 2.2))]
    g += [win(25.6, 2.0, Y0 + 0.7, Y0 + 2.9), door(10.6, 1.7, Y0, 2.4, "void"), door(-20.05, 1.7, Y0, 2.5, "void"), door(-20.05, 1.7, Y1, Y1 + 2.5, "void"),
          door(-27.6, 1.5, Y0, 2.4, "void"), door(-27.6, 1.5, Y1, Y1 + 2.4, "void"), door(5.9, 1.2, Y0, 2.3, "shut", 1), door(5.9, 1.2, Y1, Y1 + 2.3, "shut", 1)]
    b.face("z", EX - T / 2, 1, N, HN, Y0, RF, "buff_brick", g, thick=T)


def glass_hall(b):
    hz, hx = HS - 0.1, HX1 - 0.1
    b.face("x", hz, 1, KX, HX1, Y0, RF, "aluminium",
           [win(-2.35, 4.1, 0.5, 7.2, bars=3, rails=4), door(1.4, 2.2, Y0, 2.5), win(1.4, 2.2, 2.75, 7.2, bars=1, rails=2), win(3.75, 2.2, 0.5, 7.2, bars=1, rails=4)], thick=0.2, inner=None)
    b.face("z", hx, 1, HN, HS - 0.2, Y0, RF, "aluminium", [win(30.6, 6.0, 0.5, 7.2, bars=4, rails=4)], thick=0.2, inner=None)
    b.face("x", HN + T / 2, -1, EX, HX1 - 0.2, Y0, RF, "buff_brick", [door(3.4, 1.2, Y0, 2.35)], thick=T)
    b.face("z", KX + 0.1, -1, S, HS - 0.2, Y0, RF, "buff_brick", thick=0.2)
    b.box((1.4, 2.95, 34.48), (4.6, 0.22, 1.0), "concrete", solid=True)     # the porch slab, on one leaning post
    b.beam((3.3, 0.0, 34.85), (3.0, 2.86, 34.7), 0.12, 0.12, "iron", solid=True)
    b.box((1.4, 3.28, 34.85), (3.4, 0.4, 0.06), "sign_panel")
    b.bench(4.2, 31.4, 2.4, along="z", y=Y0)
    b.box((-4.3, 1.7, 29.2), (0.06, 1.1, 2.4), "sign_panel", faces={"right": "notices"})                 # the notice board


def theatre(b):
    """The lecture theatre: a wedge, wider and higher to the east."""
    x0, x1 = EX, 13.2
    n0, s0, n1, s1, h0, h1 = 9.0, 24.2, 7.4, 26.9, 4.3, 7.0
    north = lambda x: n0 + (n1 - n0) * (x - x0) / (x1 - x0)
    south = lambda x: s0 + (s1 - s0) * (x - x0) / (x1 - x0)

    def lean(p, q, hp, hq):
        """A wall between two (x, z) corners whose top slopes, T thick to its left."""
        dx, dz = q[0] - p[0], q[1] - p[1]
        d = (dx * dx + dz * dz) ** 0.5
        ox, oz = -dz / d * T, dx / d * T
        b.slab([p, q, (q[0] + ox, q[1] + oz), (p[0] + ox, p[1] + oz)], -1.4, hp, "buff_brick", solid=True, top_y=[hp, hq, hq, hp], bottom_y=[-1.4] * 4)
    lean((x0, n0), (x1, n1), h0, h1)
    lean((x1, s1), (x0, s0), h1, h0)
    b.face("z", x1 - T / 2, 1, n1 + 0.28, s1 - 0.28, -1.4, h1, "buff_brick", [door(24.6, 1.6, Y0 + 1.9, 4.2)], thick=T)
    b.box((x1 + 0.05, 4.4, 13.6), (0.14, 3.4, 8.0), "buff_dark")           # a panel of brick laid proud
    b.slab([(x0, n0 - 0.4), (x1 + 0.4, n1 - 0.45), (x1 + 0.4, s1 + 0.45), (x0, s0 + 0.4)], h0, h1, "concrete", solid=True,
           top_y=[h0 + 0.3, h1 + 0.38, h1 + 0.38, h0 + 0.3], bottom_y=[h0 - 0.02, h1 + 0.06, h1 + 0.06, h0 - 0.02])
    b.levels.append((x0, x1 + 0.5, n1, s1, Y0 + 1.9))                         # its back wall stands on the top step
    # its floor: flat by the board, then broad steps up to the back door
    b.slab([(x0, n0 + 0.2), (3.6, north(3.6) + 0.2), (3.6, south(3.6) - 0.2), (x0, s0 - 0.2)], -0.5, Y0, "lino", solid=True)
    n, step = 6, 1.5
    for i in range(n):
        a, y = 3.6 + step * i, Y0 + 1.9 * (i + 1) / n
        c = a + step + (0.35 if i == n - 1 else 0.0)
        za, zc = north(a) + 0.2, south(a) - 0.2
        b.box(((a + c) / 2, (y - 0.5) / 2, (za + zc) / 2), (c - a, y + 0.5, zc - za), "lino", solid=True)
        for zz in (11.4, 22.4):                                            # a half step in each aisle
            b.box((a - 0.2, y - 0.24, zz), (0.4, 0.16, 1.3), "wood")
        if i == n - 1:
            break
        for lo, hi in ((za + 0.25, 10.7), (12.1, 21.7), (23.1, zc - 0.25)):
            zm, w = (lo + hi) / 2, hi - lo
            b.box((a + 0.95, y + 0.23, zm), (0.42, 0.46, w), "seat", solid=True)
            b.box((a + 1.13, y + 0.68, zm), (0.07, 0.5, w), "seat", faces={"front": "none", "back": "none"})
            b.box((a + 0.42, y + 0.72, zm), (0.38, 0.05, w), "wood", faces={"front": "none", "back": "none", "bottom": "none"})
            b.box((a + 0.27, y + 0.36, zm), (0.06, 0.7, w), "wood", faces={"front": "none", "back": "none", "top": "none"})
            b.hit((a + 0.42, y + 0.37, zm), (0.4, 0.74, w))
    for zz in (11.4, 22.4):                                              # what a player walks up in the aisles
        b.slab([(2.1, zz - 0.65), (2.1, zz + 0.65), (11.1, zz + 0.65), (11.1, zz - 0.65)], 0.0, 1.0, b.first, solid=True, seen=False,
               top_y=[Y0, Y0, Y0 + 1.9, Y0 + 1.9], bottom_y=[-0.2, -0.2, 1.0, 1.0])
    b.box((EX + 0.04, 2.2, 17.4), (0.08, 1.6, 7.0), "chalkboard")
    b.box((1.0, 0.6, 14.2), (0.7, 1.1, 1.9), "wood", solid=True)
    # outside its back door: a landing, and steps down along the wall
    b.box((14.05, 0.72, 24.65), (1.7, 2.44, 1.9), "concrete", solid=True)
    b.flight("z", 13.25, 14.85, 20.8, 1, 0.0, Y0 + 1.9, "concrete", run=2.9, ground=True)
    b.rail((14.8, 20.9), (14.8, 23.7), 0.0, y1=Y0 + 1.9)
    b.rail((14.8, 23.7), (14.8, 25.5), Y0 + 1.9)
    b.rail((14.8, 25.55), (13.3, 25.55), Y0 + 1.9)


def laboratories(b):
    b.face("x", LS - T / 2, 1, EX, LX1, Y0, 8.1, "buff_brick",
           [win(1.0, 1.4, 1.2, 6.8, bars=0, rails=5), win(6.4, 5.4, 1.0, 3.0, bars=3, rails=0), win(6.4, 5.4, 4.9, 6.9, bars=3, rails=0), win(11.2, 1.6, 4.9, 6.9, rails=0)], thick=T)
    b.face("x", LN + T / 2, -1, EX, LX1, Y0, 8.1, "buff_brick",
           [win(1.2, 1.6, 4.9, 6.9, rails=0), win(9.2, 4.4, 4.9, 6.9, bars=2, rails=0), door(5.0, 2.4, Y0, 2.7, "rolled"), win(9.8, 3.2, 1.6, 3.0, bars=2, rails=0)], thick=T)
    b.face("z", LX1 - T / 2, 1, LN + T, LS - T, Y0, 8.1, "buff_brick",
           [win(-29.6, 4.6, 1.0, 3.0, bars=3, rails=0), win(-23.4, 3.6, 4.9, 6.9, bars=2, rails=0), win(-29.6, 4.6, 4.9, 6.9, bars=3, rails=0), door(-22.4, 1.2, Y0, 2.35, "door", 1)], thick=T)
    b.ring(EX, LX1, LN, LS, 8.1, 8.24, 0.06, "aluminium", skip="w")
    b.face("z", EX - T / 2 + 0.02, -1, LN, LS, RF, 8.1, "buff_brick", thick=T - 0.02, inner=None)
    b.floor(EX, LX1 - T, LN + T, LS - T, RF, "roof")
    for x, h in ((4.6, 1.9), (5.8, 1.9), (7.6, 1.4), (10.4, 2.4)):
        b.drum((x, -31.4), [(RF, 0.22), (RF + h, 0.22), (RF + h + 0.05, 0.34), (RF + h + 0.3, 0.0)], 8, "aluminium")
    b.box((8.6, RF + 0.6, -24.6), (3.0, 1.2, 2.0), "concrete", solid=True)
    for y in (Y0, Y1):
        for x in (4.8, 7.6, 10.4):
            b.table(x, -28.2, 1.2, 4.4, y, top="iron", leg="wood", high=0.92)
            b.box((x, y + 1.12, -28.2), (0.24, 0.4, 3.6), "aluminium")
        b.box((7.6, y + 0.45, -19.7), (6.4, 0.9, 0.7), "wood", solid=True)


def floors_and_rooms(b):
    sh = b.dogleg("x", 30.4, 33.7, -0.2, -1, Y0, Y1, "concrete", land=1.35)
    nh = b.dogleg("z", -0.95, 2.4, -20.7, -1, Y0, Y1, "concrete", land=1.35)
    b.floor(WX + T, KX, N + T, S - T, Y1, "lino")
    b.floor(KX, EX - T, N + T, HN, Y1, "lino")
    b.floor(EX - T, LX1 - T, LN + T, LS - T, Y1, "lino", holes=[nh])
    b.floor(KX, HX1 - 0.2, HN, HS - 0.2, Y1, "lino", holes=[(sh[2], sh[3], 30.4, HS), (1.5, HX1, 29.2, HS)])
    b.rail((1.45, 29.15), (HX1 - 0.25, 29.15), Y1)
    b.rail((1.45, 29.15), (1.45, HS - 0.3), Y1)
    b.rail((sh[2] + 0.1, 30.35), (-0.2, 30.35), Y1)
    b.rail((-0.15, 30.4), (-0.15, 31.95), Y1)
    b.rail((nh[0], -20.65), (0.65, -20.65), Y1)
    b.box(((WX + EX) / 2 - 0.1, RF + 0.18, (N + S) / 2), (EX - WX + 0.7, 0.36, S - N + 0.7), "concrete", solid=True, faces={"top": "roof"})
    b.box(((KX + HX1) / 2 + 0.1, RF + 0.3, (HN + HS) / 2 + 0.05), (HX1 - KX + 0.7, 0.4, HS - HN + 0.6), "concrete", solid=True, faces={"top": "roof"})
    for z, w in ((-28.0, 1.2), (-10.0, 0.8), (12.0, 1.2), (14.2, 0.8)):
        b.box((-9.4, RF + 0.36 + w / 2, z), (w, w, w), "aluminium")
    b.box((-12.6, RF + 1.6, -31.6), (1.3, 2.6, 1.3), "buff_brick", solid=True)    # the boiler's flue
    # the lift of 1991
    b.box((0.35, 4.55, 5.9), (2.7, 9.3, 2.6), "brick_new", solid=True)
    b.box((0.35, 9.3, 5.9), (2.9, 0.2, 2.8), "concrete")
    b.box((0.36, 0.0, 5.9), (2.78, 0.5, 2.7), "concrete")

    walls = ((CUTS[1:-1], [-27.6, -18.0, -10.0, 0.2, 8.0, 18.2, 21.0], Y0),
             ([-26.4, -16.6, 1.6, 9.4, 19.6], [-32.0, -25.0, -9.0, 2.9, 10.8, 26.8], Y1))
    for cross, doors, y in walls:
        top = y + 3.6
        for z in cross:
            b.wall("x", z, WX + T, KX, top, "plaster", bottom=y)
        b.wall("z", KX, N + T, S - T, top, "plaster", gaps=[(z, 1.1, y, y + 2.25) for z in doors], bottom=y)
        b.lights([(-2.8, z) for z in (-30.0, -14.0, -2.0, 13.0, 24.0)], top, 0.3, 2.0)
        top = min(top, RF - 0.2)
        b.wall("z", 2.55, -24.98, LS - T, top, "plaster", bottom=y)           # the north stair's walls
        b.wall("x", -25.05, EX, 2.62, top, "plaster", bottom=y)
        b.wall("z", 2.55, LN + T, -25.13, top, "plaster", gaps=[(-29.6, 1.2, y, y + 2.25)], bottom=y)
    x0, x1 = WX + T, KX - 0.1
    b.classroom(x0, x1, -26.3, -16.7, Y0, "+z", 4, 2)
    b.classroom(x0, x1, -8.5, 1.5, Y0, "-z", 4, 2)
    b.classroom(x0, x1, 9.5, 19.5, Y0, "+z", 4, 2, top="plaster")
    b.classroom(x0, x1, 1.7, 9.3, Y1, "+z", 2, 2)
    b.classroom(x0, x1, 9.5, 19.5, Y1, "-z", 4, 2)
    b.classroom(x0, x1, -26.3, -16.7, Y1, "-z", 4, 2, top="plaster")
    b.box((-11.6, 1.2, -31.0), (3.2, 2.3, 2.0), "panel", solid=True)          # the boiler
    b.beam((-12.6, 2.3, -31.2), (-12.6, 3.65, -31.2), 0.5, 0.5, "aluminium")
    b.table(-9.6, 26.0, 3.0, 1.4, Y0)                                         # the staff room, south end
    for x in (-10.4, -8.8):
        b.chair(x, 25.0, Y0, "+z", "seat")
    b.box((-13.4, 0.95, 32.2), (1.2, 1.8, 0.7), "panel", solid=True, faces={"back": "machine", "front": "machine"})
    b.table(-2.7, -30.4, 0.6, 3.0, Y1)
    for z, w in ((-22.6, 5.6), (-13.4, 3.8), (4.2, 4.2), (13.4, 6.0)):      # lockers, where there is no door
        b.box((KX + 0.29, 0.95, z), (0.42, 1.8, w), "panel", solid=True, faces={"right": "lockers", "left": "lockers"})


def court(b):
    b.slab([(EX, -18.9), (12.6, -18.9), (12.6, 3.4), (9.4, 6.4), (EX, 8.4)], -0.1, 0.03, "paving")
    b.box((13.2, 0.3, -7.4), (0.4, 0.9, 13.0), "buff_brick", solid=True)       # a sitting wall towards the car park
    b.box((13.2, 0.78, -7.4), (0.6, 0.08, 13.1), "concrete")
    b.box((6.6, 0.22, -11.2), (3.0, 0.5, 3.0), "concrete", solid=True, faces={"top": "hedge"})
    b.drum((6.4, -11.0), [(0.4, 0.16), (2.6, 0.11), (2.9, 0.1)], 6, "bark", solid_r=0.14)
    b.drum((6.3, -11.0), [(2.3, 0.5), (3.1, 1.7), (4.4, 2.0), (5.6, 1.1), (6.2, 0.0)], 7, "leaves")
    b.bench(3.6, -9.6, 2.0, along="z")
    b.bench(8.6, -3.2, 2.0)
    b.bike_rack(8.2, 33.4, 7)
    b.box((9.6, 0.35, 30.2), (6.0, 0.8, 1.0), "hedge", solid=True)
    b.slab([(-1.2, 35.0), (11.4, 35.0), (11.4, 32.4), (5.0, 32.4), (5.0, 34.0), (-1.2, 34.0)], -0.1, 0.03, "paving")


def build():
    paint = {"notices": cl.notices(), "lockers": cl.lockers(COLOURS["panel"][0]), "machine": cl.machine("#4f8079"), "panel_new": cl.panels(COLOURS["panel_new"][0])}
    e = 0.1
    b = Painted(NAME, COLOURS, "buff_brick", seed=58, paint=paint, window="hall",
                indoors=[(WX + e, EX - e, N + e, S - e, -0.1, RF - 0.05), (KX + e, HX1 - 0.15, HN + e, HS - 0.15, -0.1, RF + 0.05), (EX - 0.2, LX1 - e, LN + e, LS - e, -0.1, RF - 0.05),
                         (EX - 0.2, 12.95, 7.4, 26.6, -0.1, 7.1)])
    b.look.update(frame="aluminium", sill=None, head=None)
    for x0, x1, z0, z1 in ((WX, EX, N, S), (KX, HX1, S, HS), (EX, HX1, HN, S), (EX, LX1, LN, LS)):
        b.box(((x0 + x1) / 2, (Y0 - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, Y0 + 1.5, z1 - z0), "concrete", solid=True, faces={"top": "lino"})
    for part in (bar, glass_hall, theatre, laboratories, floors_and_rooms, court):
        part(b)
    b.finish("Oxgate's second college, the classroom wing. 30 x 70 m, two storeys, flat roofs at 7.9 m, 1958: buff brick, aluminium "
             "ribbon windows, blue-green panels. Way in at the south end (+Z) through a 2.2 m door into a two-storey glass hall with an "
             "open stair; also from the court, the north end and the laboratories. One room deep, the corridor along the court. A wedge-"
             "shaped lecture theatre with stepped seats, laboratories with flues, a second stair at the north, a lift shaft of 1991 (its "
             "doors are shut). Blank sign boards (sign_panel).", middle=(0.0, 4.0, 0.0), shots=(("front", 38, 20), ("back", 222, 22)))


if __name__ == "__main__":
    build()
