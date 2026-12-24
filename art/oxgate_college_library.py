"""Oxgate's second college: the library and student hall (`oxgate_college_library`).

60 x 34 m, two storeys, two buildings that share a wall. The library, 1973, is a concrete box
of books held out over a brick ground floor set back under it: tall slots for windows, no two
gaps the same, one great hooded window at the west end, and a brick stair tower that comes up
through the front. The students' hall was added on the east in 1997 when they had paid for it
with a dollar a week each: a green metal roof with its ridge well off the middle, low over the
terrace on the south, high at the back, on laminated timber frames.

Game axes (x east, y up, z south), front +Z, zero at the middle of the footprint on the
ground. The walls, stairs and furniture are `Painted`'s, in lib/oc_college.py: plain shapes, their detail in one painted image outside and one inside.

    python3 build.py oxgate_college_library      (run from the art folder)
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

NAME = "oxgate_college_library"
COLOURS = {k: MAIN[k] for k in ("buff_brick", "buff_dark", "bronze", "glass", "roof", "plaster", "ceiling", "iron", "lamp", "sign_panel", "wood", "hedge")}
COLOURS.update({
    "concrete": ("#b3aea2", 0.95),
    "carpet": ("#8a5a3c", 0.95),         # the library's, from the year it opened
    "carpet_up": ("#6b7355", 0.95),
    "door": ("#3d352c", 0.5),
    "quarry": ("#a2674a", 0.8),          # quarry tile in the students' hall
    "timber": ("#b98a50", 0.6),
    "metal_roof": ("#3f6350", 0.6),
    "white_sash": ("#e2dfd6", 0.5),
    "shelf": ("#6f5138", 0.7),
    "books_a": ("#7c3a31", 0.8),
    "books_b": ("#39546b", 0.8),
    "books_c": ("#8b7a45", 0.8),
    "seat": ("#c2662f", 0.7),
    "table": ("#d9d2c0", 0.6),
    "paving": ("#aba597", 0.95),
    "baize": ("#2f6f4e", 0.9),
})
BOOKS = ("books_a", "books_b", "books_c")

Y0, Y1, RF, PAR = 0.04, 4.4, 8.8, 9.5
X0, X1 = -30.0, 8.0                       # the library
GN, GS, UN, US = -13.6, 11.0, -16.4, 15.6 # ground floor walls set back, upper walls out over them
TX0, TX1, TS = -22.0, -17.4, 17.0         # the stair tower
HX, HN, HS = 29.6, -13.4, 13.6            # the students' hall
RIDGE = (-3.4, 9.2)                       # its ridge: z, height
NE, SE = 7.2, 4.1                         # its eaves


def hood(b, along, at, out, mid, w, sill, head, deep=0.75, t=0.22):
    """A concrete hood round a window, standing out from the wall."""
    f = at + out * deep / 2
    def put(u, y, su, sy):
        b.box((u, y, f) if along == "x" else (f, y, u), (su, sy, deep) if along == "x" else (deep, sy, su), "concrete")
    put(mid, head + t / 2, w + 2 * t, t)
    put(mid, sill - t / 2, w + 2 * t, t)
    put(mid - w / 2 - t / 2, (sill + head) / 2, t, head - sill)
    put(mid + w / 2 + t / 2, (sill + head) / 2, t, head - sill)


def library_shell(b):
    b.look.update(frame="bronze", sill=None, head=None)
    b.box(((X0 + 2.2 + X1) / 2, (Y0 - 1.5) / 2, (GN + GS) / 2), (X1 - X0 - 2.2, Y0 + 1.5, GS - GN), "concrete", solid=True, faces={"top": "carpet"})
    b.box(((TX0 + TX1) / 2, (Y0 - 1.5) / 2, (GS + TS) / 2), (TX1 - TX0, Y0 + 1.5, TS - GS), "concrete", solid=True)
    t, gx = 0.3, X0 + 2.2
    # ground floor: brick set back, glass by the way in
    b.face("x", GS - t / 2, 1, gx, TX0, Y0, Y1 - 0.5, "buff_brick", [win(-24.6, 3.4, 2.0, 3.4, bars=2, rails=0)], thick=t)
    b.face("x", GS - t / 2, 1, TX0, TX1, Y0, Y1 - 0.5, "buff_brick", [door(-19.7, 2.6, Y0, 2.6, "void")], thick=t)
    b.face("x", GS - t / 2, 1, TX1, X1, Y0, Y1 - 0.5, "bronze",
           [win(-14.6, 4.8, 0.45, 3.7, bars=2, rails=1), door(-9.6, 2.8, Y0, 2.6), win(-9.6, 2.8, 2.85, 3.7, bars=1, rails=0), win(-4.6, 6.2, 0.45, 3.7, bars=3, rails=1)], thick=t)
    b.box((3.4, 2.0, GS + 0.05), (7.0, 3.8, 0.24), "buff_brick", solid=True)      # behind this is the lending office
    b.face("z", gx + t / 2, -1, GN + t, GS - t, Y0, Y1 - 0.5, "buff_brick", [win(-8.6, 4.0, 1.2, 3.2, bars=2, rails=0), door(5.6, 1.2, Y0, 2.35, "shut", 1)], thick=t)
    b.face("x", GN + t / 2, -1, gx, X1, Y0, Y1 - 0.5, "buff_brick",
           [win(-22.4, 6.4, 1.2, 3.2, bars=3, rails=0), win(-11.0, 8.8, 1.2, 3.2, bars=4, rails=0), door(2.2, 2.6, Y0, 2.9, "rolled"), door(5.6, 1.2, Y0, 2.35, "door", 1)], thick=t)
    # columns under the overhang; the one by the tower was moved to miss a drain
    for x in (-28.9, -14.2, -8.9 + 1.7, -1.0, 5.6):
        b.box((x, 1.2, US - 1.1), (0.45, 5.6, 1.3), "concrete", solid=True)
    for x in (-27.0, -19.4, -12.6, -3.0, 4.8):
        b.box((x, 1.2, UN + 0.9), (0.45, 5.6, 1.0), "concrete", solid=True)
    for z in (-6.4, 3.4):
        b.box((X0 + 0.7, 1.2, z), (0.9, 5.6, 0.45), "concrete", solid=True)

    # upper storey: concrete, tall slots for windows, fifty winters run down under each
    b.look.update(sill="concrete")
    t = 0.4
    def slots(spec):
        return [win(x, w, Y1 + s, Y1 + h, bars=max(0, round(w / 1.4) - 1), rails=0) for x, w, s, h in spec]
    south = slots([(-28.4, 0.9, 0.7, 3.6), (-26.6, 0.9, 0.7, 3.6), (-24.0, 1.5, 0.7, 3.6)])
    south2 = slots([(-15.4, 0.9, 0.7, 3.6), (-13.9, 0.9, 0.7, 3.6), (-11.2, 0.9, 0.7, 3.6), (-7.6, 2.9, 0.7, 3.6), (-4.4, 0.9, 0.7, 3.6), (-1.9, 0.9, 0.7, 3.6), (-0.4, 0.9, 0.7, 3.6), (3.2, 2.1, 0.7, 3.6), (6.3, 0.9, 0.7, 3.6)])
    b.face("x", US - t / 2, 1, X0, TX0, Y1 - 0.5, PAR, "concrete", south, thick=t)
    b.face("x", US - t / 2, 1, TX1, X1, Y1 - 0.5, PAR, "concrete", south2, thick=t)
    hood(b, "x", US, 1, -7.6, 2.9, Y1 + 0.7, Y1 + 3.6)
    hood(b, "x", US, 1, 3.2, 2.1, Y1 + 0.7, Y1 + 3.6, deep=0.55)
    b.face("z", X0 + t / 2, -1, UN + t, US - t, Y1 - 0.5, PAR, "concrete",
           [win(3.6, 8.4, Y1 + 0.5, Y1 + 3.5, bars=4, rails=1)] + slots([(-13.2, 0.9, 0.7, 3.6), (-10.8, 0.9, 0.7, 3.6), (-5.4, 0.9, 0.7, 3.6)]), thick=t)
    b.box((X0 + 0.02, Y1 + 3.6, 3.6), (0.1, 0.2, 8.8), "concrete")
    north = slots([(-28.0, 0.9, 0.7, 3.6), (-24.9, 0.9, 0.7, 3.6), (-23.4, 0.9, 0.7, 3.6), (-20.3, 0.9, 0.7, 3.6), (-14.0, 4.2, 1.9, 3.5), (-8.8, 0.9, 0.7, 3.6), (-6.1, 0.9, 0.7, 3.6), (0.6, 4.2, 1.9, 3.5), (5.9, 0.9, 0.7, 3.6)])
    b.face("x", UN + t / 2, -1, X0, X1, Y1 - 0.5, PAR, "concrete", north, thick=t)
    b.face("z", X1 - t / 2, 1, UN + t, US - t, Y1 - 0.5, PAR, "concrete", [door(-8.4, 1.8, Y1, Y1 + 2.4, "void")], thick=t)
    b.face("z", X1 - 0.15, 1, GN + 0.3, GS - 0.3, Y0, Y1 - 0.5, "buff_brick", [door(3.2, 2.6, Y0, 2.7, "void")], thick=0.3)
    b.ring(X0, X1, UN, US, PAR, PAR + 0.1, 0.05, "bronze", thick=t)
    b.box((-9.6, Y1 - 0.02, US + 0.05), (6.4, 0.75, 0.12), "sign_panel")

    # the stair tower, brick, a slit up the front, higher than the rest
    b.look.update(sill=None)
    t, top = 0.3, 12.0
    b.face("x", TS - t / 2, 1, TX0, TX1, Y0, top, "buff_brick", [win(-20.9, 0.8, 1.0, 10.6, bars=0, rails=7) + (dict(kind="stair"),)], thick=t, inner="buff_brick")
    b.face("z", TX0 + t / 2, -1, GS, TS - t, Y0, top, "buff_brick", thick=t, inner="buff_brick")
    b.face("z", TX1 - t / 2, 1, GS, TS - t, Y0, top, "buff_brick", thick=t, inner="buff_brick")
    b.face("x", GS - 0.15, -1, TX0, TX1, Y1, top, "buff_brick", [door(-19.7, 2.6, Y1, Y1 + 2.6, "void")], thick=0.3, inner="buff_brick")
    b.box(((TX0 + TX1) / 2, top, (GS - 0.3 + TS) / 2), (TX1 - TX0 + 0.1, 0.3, TS - GS + 0.4), "concrete", solid=True)
    b.box((-18.6, 8.0, TS + 0.04), (1.4, 5.6, 0.12), "buff_dark")

    # floors and roof; a well in the middle under a skylight
    well = (-8.4, -0.6, -4.6, 3.8)
    hole = b.dogleg("z", TX0 + 0.35, TX1 - 0.35, GS + 0.7, 1, Y0, Y1, "concrete", land=1.35)
    b.floor(X0 + 0.4, X1 - 0.4, UN + 0.4, US - 0.4, Y1, "carpet_up", holes=[well, (TX0, TX1, GS + 0.7, US)], thick=0.5, under="soffit")
    b.floor(X0 + 0.4, X1 - 0.4, UN + 0.4, US - 0.4, RF, "roof", holes=[(-7.6, -1.6, -3.6, 2.6), (TX0, TX1, GS - 0.3, US)], thick=0.45)
    for p, q in (((-8.4, -4.6), (-0.6, -4.6)), ((-0.6, -4.6), (-0.6, 3.8)), ((-0.6, 3.8), (-8.4, 3.8)), ((-8.4, 3.8), (-8.4, -4.6))):
        b.rail(p, q, Y1, material="bronze")
    b.rail((TX0 + 0.4, GS + 0.65), ((TX0 + TX1) / 2, GS + 0.65), Y1, material="bronze")
    for s, z in ((1, 2.6), (-1, -3.6)):
        b.box((-4.6, RF + 0.3, z), (6.4, 0.7, 0.3), "concrete")
    for x in (-7.6, -1.6):
        b.box((x, RF + 0.3, -0.5), (0.3, 0.7, 6.4), "concrete")
    b.hip(-7.9, -1.3, -3.9, 2.9, RF + 0.65, 1.9, 0.3, 1.6, "glass", dx=1.2)
    b.box((-22.5, RF + 0.9, -9.0), (4.6, 1.8, 3.2), "concrete", solid=True, faces={"front": "vent", "right": "vent"})
    b.box((2.4, RF + 0.55, 8.8), (1.8, 1.1, 1.8), "bronze", solid=True)
    b.box((-14.6, RF + 0.4, -11.4), (1.0, 0.8, 1.0), "bronze")


def library_inside(b):
    # the ground floor: the desk by the door, papers, the short stacks, desks on the north side
    b.box((-3.0, 0.6, 7.2), (5.4, 1.12, 0.8), "shelf", solid=True)
    b.box((-3.0, 1.19, 7.2), (5.6, 0.06, 0.95), "table")
    b.box((-0.7, 0.6, 8.6), (0.8, 1.12, 2.0), "shelf", solid=True)
    b.box((-4.4, 1.42, 7.2), (0.45, 0.4, 0.35), "iron")
    b.wall("z", 0.4, 4.6, GS - 0.3, Y1 - 0.5, "plaster", gaps=[(6.0, 1.1, Y0, 2.3)], bottom=Y0)
    b.wall("x", 4.6, 0.4, X1 - 0.3, Y1 - 0.5, "plaster", bottom=Y0)
    b.table(4.2, 8.6, 1.8, 0.9, Y0)
    b.chair(4.2, 9.5, Y0, "-z", "seat")
    for i, x in enumerate((-26.4, -24.2, -22.0, -19.8, -17.6, -15.4)):
        b.shelf(x, -1.2 if i < 4 else -2.2, 0.6, 9.0 if i < 4 else 7.0, 2.1, Y0, "shelf", BOOKS[i % 3:] + BOOKS[:i % 3])
    for x in (-24.6, -19.4, -12.6, -7.4):
        b.table(x, -11.4, 2.6, 1.2, Y0, top="table")
        for dx in (-0.7, 0.7):
            b.chair(x + dx, -10.3, Y0, "-z", "seat")
    for x, z in ((-4.6, -1.6), (-6.4, 1.8)):                               # low seats under the skylight
        b.box((x, 0.25, z), (2.2, 0.44, 0.9), "seat", solid=True)
        b.box((x, 0.65, z + 0.38), (2.2, 0.5, 0.16), "seat")
    b.box((-12.4, 0.7, 6.2), (0.6, 1.3, 3.0), "shelf", solid=True, faces={"left": "books", "right": "books"})         # the newspapers
    b.box((-12.4, 1.38, 6.2), (0.75, 0.08, 3.1), "table")
    b.wall("z", 0.4, GN + 0.3, -5.4, Y1 - 0.5, "plaster", gaps=[(-7.0, 1.2, Y0, 2.3)], bottom=Y0)
    b.wall("x", -5.4, 0.4, X1 - 0.3, Y1 - 0.5, "plaster", bottom=Y0)
    for x in (2.0, 4.6):
        b.shelf(x, -8.0, 1.6, 0.6, 2.0, Y0, "iron", BOOKS)
    b.lights([(-20.0, 6.6), (-9.6, 8.4), (-20.0, -8.4), (-9.6, -8.4), (4.4, 0.0)], Y1 - 0.5, 2.4, 0.4)
    # upstairs: the long stacks, tables along the slots, the big window's armchairs
    for i, x in enumerate((-26.2, -23.8, -21.4, -19.0, -16.6, -14.2, -11.8)):
        z0, z1 = (-13.0, -3.6) if i < 3 else (-13.4, 1.6 + 1.2 * (i % 2))
        b.shelf(x, (z0 + z1) / 2, 0.6, z1 - z0, 2.2, Y1, "shelf", BOOKS[(i + 1) % 3:] + BOOKS[:(i + 1) % 3])
    for z in (1.6, 4.4, 7.0):
        b.box((-27.4, Y1 + 0.24, z), (1.0, 0.48, 1.0), "seat", solid=True)
        b.box((-26.95, Y1 + 0.65, z), (0.16, 0.5, 1.0), "seat")
    for x in (-13.6, -9.0, -4.0, 2.6):
        b.table(x, 11.6, 3.0, 1.3, Y1, top="table")
        for dx in (-0.8, 0.8):
            b.chair(x + dx, 10.5, Y1, "+z", "seat")
    for z in (-12.6, -1.8, 2.4):
        b.shelf(4.4, z, 4.2, 0.6, 2.2, Y1, "shelf", BOOKS)
    b.lights([(-24.0, 10.0), (-6.0, 9.0), (3.0, 6.0), (-20.2, -7.0), (-13.0, -7.0), (2.0, -8.0)], RF - 0.45, 0.4, 2.4)


def slope(z):
    """The underside of the students' hall's roof at z."""
    rz, ry = RIDGE
    return ry - (ry - SE) * (z - rz) / (HS - rz) if z > rz else ry - (ry - NE) * (rz - z) / (rz - HN)


def students_hall(b):
    t = 0.3
    b.look.update(frame="white_sash", sill="concrete", head=None, door="seat")
    b.box(((X1 + HX) / 2, (Y0 - 1.5) / 2, (HN + HS) / 2), (HX - X1, Y0 + 1.5, HS - HN), "concrete", solid=True, faces={"top": "quarry"})
    # (the east door at 28, clear of the last frame's post at x 26.8, which stood behind its middle when the door was at 27)
    b.face("x", HS - t / 2, 1, X1, HX, Y0, SE - 0.02, "buff_brick",
           [win(10.6, 3.4, 0.9, 3.4, bars=2, rails=1), door(14.6, 2.0, Y0, 2.6), win(18.6, 4.2, 0.5, 3.4, bars=2, rails=1), win(23.2, 3.2, 0.5, 3.4, bars=1, rails=1), door(28.0, 1.9, Y0, 2.6)], thick=t)
    b.face("x", HN + t / 2, -1, X1, HX, Y0, NE - 0.02, "buff_brick",
           [door(21.0, 2.6, Y0, 2.9, "roll"), win(12.0, 1.6, 1.8, 3.0, bars=1, rails=0), win(26.4, 2.2, 1.6, 3.0, bars=1, rails=0),
            win(12.6, 2.8, 5.2, 6.7, bars=2, rails=0), win(18.4, 2.8, 5.2, 6.7, bars=2, rails=0), win(26.0, 2.8, 5.2, 6.7, bars=2, rails=0)], thick=t)
    b.face("z", HX - t / 2, 1, HN + t, HS - t, Y0, SE - 0.02, "buff_brick", [win(9.4, 4.4, 0.5, 3.4, bars=2, rails=1), win(3.6, 5.0, 0.5, 3.4, bars=2, rails=1), door(-6.6, 1.2, Y0, 2.35, "shut", 1)], thick=t)
    # the gable over it: brick at the back, glass from the ridge down to the south
    def gable(zs, thick, mat, x):
        pts = [(-z, y) for z, y in zs]
        for part, m in ((b.seen, b.m[mat]), (b.solid, b.first)):
            part.plate(x, pts, thick, m, side=1)
    lo = SE - 0.02
    gable([(HN, lo), (HN, slope(HN) + 0.02), (-4.4, slope(-4.4) + 0.02), (-4.4, lo)], t, "buff_brick", HX)
    end = [(-4.4, lo), (-4.4, slope(-4.4) + 0.02), (RIDGE[0], RIDGE[1]), (HS - 0.4, slope(HS - 0.4)), (HS - 0.4, lo)]
    b.solid.plate(HX - 0.1, [(-z, y) for z, y in end], 0.1, b.first, side=1)
    b.quad([(HX - 0.06, y, z) for z, y in end], "gable_glass", (1, 0, 0))
    b.quad([(HX - 0.14, y, z) for z, y in end], "gable_glass~", (-1, 0, 0))
    # the roof, two leaves of metal
    rz, ry = RIDGE
    e = 1.3
    sd = (ry - SE) / (HS - rz)
    b.slab([(X1, rz), (HX + 0.35, rz), (HX + 0.35, HS + e), (X1, HS + e)], SE, ry, "metal_roof", solid=True,
           top_y=[ry + 0.26, ry + 0.26, SE + 0.26 - sd * e, SE + 0.26 - sd * e], bottom_y=[ry, ry, SE - sd * e, SE - sd * e])
    nd = (ry - NE) / (rz - HN)
    b.slab([(X1, HN - 0.7), (HX + 0.35, HN - 0.7), (HX + 0.35, rz), (X1, rz)], NE, ry, "metal_roof", solid=True,
           top_y=[NE + 0.25 - nd * 0.7, NE + 0.25 - nd * 0.7, ry + 0.25, ry + 0.25], bottom_y=[NE - nd * 0.7, NE - nd * 0.7, ry - 0.01, ry - 0.01])
    b.box(((X1 + HX) / 2 + 0.15, ry + 0.28, rz), (HX - X1 + 0.4, 0.12, 0.5), "metal_roof")
    # laminated timber frames
    for x in (11.6, 16.8, 22.0, 26.8):
        b.beam((x, ry - 0.24, rz), (x, SE - 0.2, HS - 0.3), 0.24, 0.46, "timber")
        b.beam((x, ry - 0.24, rz), (x, NE - 0.2, HN + 0.3), 0.24, 0.46, "timber")
        b.box((x, SE / 2 - 0.1, HS - 0.45), (0.24, SE - 0.2, 0.36), "timber", solid=True)
        b.box((x, (Y1 + ry) / 2 - 0.3, rz - 0.5), (0.24, ry - Y1 - 0.6, 0.24), "timber", solid=True)
        b.box((x, Y1 / 2 - 0.1, rz - 0.5), (0.3, Y1 - 0.2, 0.3), "timber", solid=True)

    # the gallery at the back, reached from the library and by a stair of its own
    b.floor(X1, HX - t, HN + t, rz - 0.3, Y1, "boards_floor", thick=0.35)
    end = b.flight("x", -3.6, -2.1, 24.4, -1, Y0, Y1, "timber", run=6.6)
    b.box((end - 0.75, Y1 - 0.12, -2.88), (1.5, 0.24, 1.64), "timber", solid=True)
    b.rail((X1 + 0.1, rz - 0.3), (end - 1.5, rz - 0.3), Y1)
    b.rail((end + 0.05, rz - 0.3), (HX - t, rz - 0.3), Y1)
    b.rail((end - 1.45, rz - 0.3), (end - 1.45, -2.1), Y1)
    b.rail((end - 1.45, -2.1), (end, -2.1), Y1)
    b.rail((end, -2.1), (24.4, -2.1), Y1, y1=Y0)
    # under it: the kitchen behind its counter, washrooms
    top = Y1 - 0.35
    b.wall("z", 14.6, HN + t, rz - 0.4, top, "plaster", bottom=Y0)
    b.wall("x", rz - 0.4, X1, 14.6, top, "plaster", gaps=[(9.6, 1.1, Y0, 2.3), (13.0, 1.1, Y0, 2.3)], bottom=Y0)
    b.wall("z", 11.3, HN + t, rz - 0.4, top, "plaster", bottom=Y0)
    for x in (8.9, 12.4):
        b.box((x, 1.0, -11.8), (0.06, 1.9, 2.0), "table", solid=True)
    b.box((25.6, 0.55, -5.6), (6.6, 1.06, 0.9), "timber", solid=True, faces={"front": "counter"})
    b.box((25.6, 1.12, -5.6), (6.8, 0.08, 1.1), "table")
    b.box((25.6, 3.0, -5.6), (6.8, 0.9, 0.3), "sign_panel")
    b.box((27.2, 0.95, -11.9), (3.6, 1.8, 0.9), "zinc", solid=True, faces={"front": "cupboards"})
    b.box((17.0, 0.95, -11.9), (2.6, 1.8, 0.9), "white_sash", solid=True)
    b.box((15.6, 1.0, -5.0), (0.9, 1.9, 1.3), "seat", solid=True, faces={"right": "machine", "left": "machine"})              # drinks machine
    # tables: pushed together in threes and ones, as people left them
    for x, z in ((11.0, 1.0), (11.0, 5.6), (15.6, 1.9), (17.1, 1.9), (18.6, 1.9), (22.6, 4.4), (26.6, 1.0), (26.2, 8.6), (19.4, 8.0), (11.8, 10.0)):
        b.table(x, z, 1.4, 1.4, Y0, top="table")
        for dz, f in ((-1.05, "+z"), (1.05, "-z")):
            if (x, dz) != (17.1, 1.05):
                b.chair(x + 0.1 * dz, z + dz, Y0, f, "seat")
    b.table(12.0, -8.4, 1.5, 2.8, Y1, top="baize", leg="timber", high=0.85)     # a pool table
    b.table(19.6, -9.0, 1.5, 2.8, Y1, top="baize", leg="timber", high=0.85)
    b.box((27.6, Y1 + 0.45, -8.4), (1.0, 0.9, 2.6), "seat", solid=True)
    b.lights([(14.2, 3.6), (24.4, 3.6)], 5.6, 0.7, 0.7)
    for x in (14.2, 24.4):
        b.box((x, 6.3, 3.6), (0.05, 1.4, 0.05), "iron")


def terrace(b):
    b.slab([(-16.8, 17.0), (30.0, 17.0), (30.0, HS), (X1, HS), (X1, GS), (-17.4, GS), (-17.4, 16.4)], -0.12, 0.03, "paving")
    for x, turn in ((18.6, 0), (23.4, 90)):
        b.table(x, 15.7, 1.6, 0.8, 0.03, top="timber")
        for z in (14.95, 16.45):
            b.box((x, 0.24, z), (1.6, 0.46, 0.32), "timber", solid=True)
    b.bench(-4.2, 13.2, 2.4)
    b.box((10.4, 0.35, 15.9), (3.6, 0.8, 1.2), "buff_brick", solid=True, faces={"top": "hedge"})
    b.bike_rack(-14.0, 16.2, 6)                                                    # (clear of the doors, whose opening starts at -11)
    b.box((-26.0, 0.3, 13.6), (5.0, 0.7, 1.4), "concrete", solid=True, faces={"top": "hedge"})


def op_wood(r, colour):
    cl.wood(colour)[3](r)


def build():
    c = {k: v[0] for k, v in COLOURS.items()}
    lo = SE - 0.02
    tops = [(0.0, slope(HS - 0.4)), (HS - 0.4 - RIDGE[0], RIDGE[1]), (HS + 4.0, slope(-4.4))]
    paint = {"books": cl.books(c["shelf"]), "gable_glass": cl.gable_glass(HS + 4.0, lo, tops, c["white_sash"]), "timber": cl.wood(c["timber"]), "shelf": cl.wood(c["shelf"]),
             "table": cl.plain(c["table"], wear=0.05), "soffit": ("strip", 1.2, cl._concrete(c["concrete"]), "world"), "boards_floor": ("strip", 1.4, cl._planks(c["wood"]), "world"),
             "vent": cl.vent("#7d7a72"), "machine": cl.machine("#3f6350"), "cupboards": cl.cupboards("#b9b4a4"), "zinc": cl.plain("#8f9492"),
             "counter": ("repeat", 2.2, 1.06, lambda r: (op_wood(r, c["timber"]), [r.raised(0.08 + i * 0.7, 0.14, 0.72 + i * 0.7, 0.98, 0.03) for i in range(3)]))}
    b = Painted(NAME, COLOURS, "buff_brick", seed=73, paint=paint, window="hall",
                indoors=[(X0 + 2.3, X1, GN + 0.1, GS - 0.1, -0.1, Y1 - 0.45), (X0 + 0.1, X1, UN + 0.1, US - 0.1, Y1 - 0.3, RF + 0.05), (-7.9, -1.3, -3.9, 2.9, RF - 0.5, RF + 0.64),
                         (TX0 + 0.1, TX1 - 0.1, GS - 0.1, TS - 0.1, -0.1, 11.85), (X1, HX - 0.1, HN + 0.1, HS - 0.1, -0.1, RIDGE[1] + 0.1)])
    b.soffits = ("soffit",)
    for x in (TX0, TX1):                              # the tower stands half in the rooms upstairs
        b.breaks[("z", x)] = ((US - 0.4,), (Y1 - 0.5, RF))
    b.breaks[("x", round(GS - 0.3, 2))] = ((), (RF,))
    b.outside.add(("z", X1))                          # the wall the two buildings share shows over the lower roof
    for part in (library_shell, library_inside, students_hall, terrace):
        part(b)
    b.finish("Oxgate's second college, the library and student hall. 60 x 34 m, two storeys. The library, 1973: a concrete upper "
             "floor held out over a brick and glass ground floor, a brick stair tower 12 m high, a light well under a skylight, stacks and "
             "tables on both floors. The student hall, 1997: a green metal roof with its ridge off the middle, a gallery, a kitchen counter, "
             "a terrace. Ways in on +Z: a 2.8 m door to the library, 2.0 and 1.9 m doors to the hall; the two join on both floors. Stairs in "
             "the tower and from the hall to the gallery (drawn as steps, solid as ramps). Blank sign boards (sign_panel).",
             middle=(0.0, 4.5, 0.0), shots=(("front", 30, 18), ("back", 214, 20)), zoom=1.25)


if __name__ == "__main__":
    build()
