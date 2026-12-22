"""The painted derelict house on Oxgate's Street: today's `oxgate_house_derelict` drawn the painted way. The family
packed up and went to the sea. They chalked it on the front, left a child's boat drawn on the wall and the heights
of their children by the door, and nobody has been back: the roof has come in at the back.

It stays walked into, as today: in at the open front door, past the door lying in the road, a bare room with a fallen
piece of roof and rubble in it, the chimney breast, and the floor above seen through the hole (and stood on by anyone
who can get up there). Same walls and solid shape as today's model (art/oxgate.py, not changed); nothing solid added.
It has a far copy, <name>_far.

Run with:  python3 art/build.py oxgate_house_derelict_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
import oc_house as oh
import oc_painter as op
import oxgate_house_old_painted as old
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

NAME = "oxgate_house_derelict_painted"
GROUND, EAVE, WALL_TOP, RIDGE, DOOR = 3.0, 5.6, 5.77, 7.75, -2.2
DOORWAY = (DOOR, 1.1, 0.0, 2.2)
HX, HZ = 0.5, -3.8                                  # the hole: x from HX to the east wall, z from the back to HZ
IX, IZ0, IZ1 = 3.7, -6.7, -0.3
ST = dict(seed=1881, brick="#7d5244", boards="#aaa894", trim="#c9c2b0", roof="#4a4a44", door="#56705a", cloth="#c9c2ae", paper="#a8b094", floor="#6b5038")
CHALK = "#e8e4d8"


def boat(r, x, y, s, c):
    r.fill(c, r.line(x - s, y, x + s, y, 0.03))
    r.fill(c, r.line(x - s, y, x - s * 0.6, y - s * 0.4, 0.03))
    r.fill(c, r.line(x + s, y, x + s * 0.6, y - s * 0.4, 0.03))
    r.fill(c, r.line(x - s * 0.6, y - s * 0.4, x + s * 0.6, y - s * 0.4, 0.03))
    r.fill(c, r.line(x, y, x, y + s * 1.3, 0.03))
    r.fill(c, r.line(x, y + s * 1.3, x + s * 0.8, y + s * 0.2, 0.03))
    for i in range(5):
        r.fill(c, r.line(x - s * 1.3 + i * s * 0.55, y - s * 0.62, x - s * 1.05 + i * s * 0.55, y - s * 0.55, 0.025))


def rot(r, amount=1.0):
    r.shade(ramp(r.noise(0.9, 1.1, 4), 0.45, 0.8), STAIN, 0.5 * amount)
    r.fill("#6a7048", (1 - ramp(r.Y, 0.0, 0.9)) * ramp(r.noise(0.35, 0.3), 0.45, 0.7), 0.6)


def broken(w, a, y0, y1, wide):
    r = w.r
    x0, x1 = w.span(a - wide / 2, a + wide / 2)
    b, t = y0 - w.y0, y1 - w.y0
    r.fill("#8a8578", r.box(x0 - 0.08, b - 0.1, x1 + 0.08, t + 0.08))
    r.fill("#121214", r.box(x0, b, x1, t))
    r.fill("#4a5a66", r.poly([(x0, b), (x0 + wide * 0.4, b), (x0, b + (t - b) * 0.5)]))
    r.fill("#4a5a66", r.poly([(x1, t), (x1 - wide * 0.4, t), (x1, t - (t - b) * 0.4)]))
    r.fill("#8a8578", r.line(x0 + 0.12, b + 0.08, x1 - 0.2, t - 0.1, 0.05))


def boarded(w, a, y0, y1, wide):
    r = w.r
    x0, x1 = w.span(a - wide / 2, a + wide / 2)
    b, t = y0 - w.y0, y1 - w.y0
    r.fill("#121214", r.box(x0, b, x1, t))
    n = max(3, int((t - b) / 0.28))
    for i in range(n):
        q = b + 0.12 + i * (t - b - 0.24) / (n - 1)
        d = 0.03 * (i % 2)
        r.shade(r.box(x0 - 0.1 + d, q - 0.15, x1 + 0.16 + d, q - 0.08), NIGHT, 0.6)
        r.fill(("#7a6a52", "#6c5e4a", "#857458")[i % 3], r.box(x0 - 0.125 + d, q - 0.1, x1 + 0.125 + d, q + 0.1))
        for nail in (x0 - 0.04 + d, x1 + 0.04 + d):
            r.fill("#241c16", r.oval(nail, q, 0.022, 0.022))
    r.fill("#6c5e4a", r.line(x0, b + 0.1, x1, t - 0.1, 0.17))


# ------------------------------------------------------------------ outside
def walls(w):
    r = w.r
    w.boards("#c8c4b6", 0.25, 0.95)
    r.shade(1.0, ST["boards"])
    op.brick(r.cut(0, 0, r.mw, GROUND, r.name + " brick"), ST["brick"], course=0.12, length=0.36, lively=0.6)
    w.band(GROUND - 0.08, GROUND + 0.09, "#5a3428")
    rot(r)


def front(w):
    r = w.r
    walls(w)
    for x in (0.6, 2.6):
        old.lintels(w, x, 1.2, 2.2, 0.9)
        boarded(w, x, 0.9, 2.2, 1.2)
    for x in (-2.4, 0.0, 2.4):
        broken(w, x, 3.7, 5.0, 1.0)
    old.lintels(w, DOOR, 1.1, 2.02, -1.0)
    r.letters("GONE TO", w.x(-0.75), 1.75, 0.2, CHALK, thick=0.16, thin=0.14)
    r.letters("THE SEA", w.x(-0.75), 1.45, 0.2, CHALK, thick=0.16, thin=0.14)
    boat(r, w.x(-0.75), 1.05, 0.28, CHALK)
    r.fill("#b9b2a0", w.box(-0.9, 0.9, 3.12, 3.55))
    r.letters("FOR RENT", w.x(0.0), 3.2, 0.27, "#7a2a20", thick=0.2, thin=0.16)
    r.fill("#7a2a20", r.line(w.x(-0.85), 3.17, w.x(0.85), 3.50, 0.035))
    w.corners(ST["trim"], 0.13)
    w.drips(((0.6, 0.7, 1.0), (2.6, 0.7, 1.2), (-2.4, 3.6, 1.0), (1.3, 5.5, 1.6), (-3.5, 2.9, 1.2)))
    r.shade(ramp(r.Y, EAVE - 0.6, EAVE), SOOT, 0.55)


def back(w):
    r = w.r
    walls(w)
    old.lintels(w, -1.5, 1.2, 2.2, 0.9)
    broken(w, -1.5, 0.9, 2.2, 1.2)
    for x in (-1.5, 1.5):
        broken(w, x, 3.7, 5.0, 1.0)
    for i in range(5):                                                          # the back door, boarded
        y = 0.04 + i * 0.41
        r.fill(("#7a6a52", "#6c5e4a")[i % 2], w.box(1.5, 2.5, y, y + 0.38))
    r.fill("#241c16", r.line(w.x(1.55), 0.2, w.x(2.45), 1.9, 0.09))
    oh.ivy(w, -3.9, -2.2, 0.0, 4.6, colour="#55722f")
    w.corners(ST["trim"], 0.13)
    w.drips(((-1.5, 0.7, 1.0), (0.4, 5.5, 1.8), (2.6, 2.9, 1.2)))


def end(w, side):
    r = w.r
    walls(w)
    w.corners(ST["trim"], 0.13, WALL_TOP)
    x = r.mw / 2
    r.fill(ST["trim"], r.oval(x, 6.45, 0.38, 0.38))
    r.fill("#121214", r.oval(x, 6.45, 0.29, 0.29))
    w.drips(((-5.2, 2.9, 1.6), (-2.0, 5.5, 2.0), (-4.4, 5.6, 1.2)))
    if side == "east":
        oh.ivy(w, -6.9, -4.2, 0.0, 5.4, colour="#55722f")
    else:
        r.shade(w.box(-4.1, -2.9, 3.1, RIDGE, 0.2) * ramp(r.noise(0.6, 0.9), 0.3, 0.7), SOOT, 0.55)


# ------------------------------------------------------------------ inside
def bare(w, seed):
    """The rooms: paper coming off the plaster, pale squares where their pictures were."""
    r = w.r
    r.fill(ST["paper"])
    r.fill(mix(ST["paper"], "#ffffff", 0.18), ((r.X / 0.3) % 1 < 0.35), 0.6)
    r.fill("#a89a82", ramp(r.noise(0.8, 0.9, 4), 0.56, 0.62))
    r.shade(ramp(r.noise(0.5, 0.7, 3), 0.5, 0.8), STAIN, 0.45)
    r.fill("#5a4632", r.box(0, 0, r.mw, 0.16))
    r.fill("#5a4632", r.box(0, GROUND + 0.2, r.mw, GROUND + 0.34))
    rot(r, 0.6)


def pale(w, a, y, wide, high):
    w.r.light(w.box(a - wide / 2, a + wide / 2, y - high / 2, y + high / 2), "#f4eed8", 0.35)


def paint(st, png):
    s = Sheet(1024, 768, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -4.0, 4.0, 0.0, EAVE, 380, "front")
    front(p["front"])
    p["back"] = Wall(s, "north", -4.0, 4.0, 0.0, EAVE, 300, "back")
    back(p["back"])
    for side, wide in (("west", 250), ("east", 220)):
        p[side] = Wall(s, side, -7.0, 0.0, 0.0, RIDGE, wide, side + " end")
        end(p[side], side)

    # indoors: each wall from the ground to the roof (way: where it faces)
    w = p["ifront"] = Wall(s, "north", -IX, IX, 0.0, EAVE, 240, "front wall indoors")
    bare(w, 1)
    for x in (0.6, 2.6):
        boarded(w, x, 0.9, 2.2, 1.2)
    for x in (-2.4, 0.0, 2.4):
        broken(w, x, 3.7, 5.0, 1.0)
    pale(w, -0.7, 1.75, 0.6, 0.45)
    for i, (h, name) in enumerate(((1.05, "ADA 6"), (1.34, "SAM 9"), (0.82, "PIP 3"))):      # their heights, by the door
        w.r.fill("#2a241c", w.box(-1.60, -1.42, h, h + 0.025))
        w.r.letters(name, w.x(-1.12), h - 0.06, 0.12, "#2a241c", thick=0.2, thin=0.18)
    w = p["iback"] = Wall(s, "south", -IX, IX, 0.0, EAVE, 220, "back wall indoors")
    bare(w, 2)
    broken(w, -1.5, 0.9, 2.2, 1.2)
    for x in (-1.5, 1.5):
        broken(w, x, 3.7, 5.0, 1.0)
    for i in range(5):
        w.r.fill(("#6a5a44", "#5c503e")[i % 2], w.box(1.5, 2.5, 0.04 + i * 0.41, 0.42 + i * 0.41))
    boat(w.r, w.x(0.3), 1.35, 0.5, "#2f4a70")
    for side, way, seed in (("iwest", "east", 3), ("ieast", "west", 4)):
        w = p[side] = Wall(s, way, IZ0, IZ1, 0.0, RIDGE, 210, side + " wall")
        bare(w, seed)
        pale(w, -1.7, 1.7, 0.9, 0.65)
        pale(w, -5.4, 1.6, 0.5, 0.7)
        w.r.fill("#8a7c66", w.r.box(0, EAVE + 0.1, w.r.mw, w.r.mh))
        w.r.shade(ramp(w.r.noise(0.6, 0.5), 0.4, 0.8), SOOT, 0.45)

    r = p["roof"] = s.place(260, 130, 8.5, 4.4, name="roof")
    oh.roofing(r, st["roof"], row=0.24, mend=0, moss=0.8)
    for cx, cy, rx in ((1.9, 2.6, 0.45), (6.1, 1.4, 0.3), (3.2, 3.6, 0.25)):
        r.fill("#16120e", r.oval(cx, cy, rx, rx * 0.6))
    r = p["under"] = s.place(100, 60, 4.0, 2.4, name="under the roof")
    oh.planks(r, "#5c4a38", 0.22)
    for i in range(5):
        r.fill("#32261a", r.box(0.3 + i * 0.85, 0, 0.45 + i * 0.85, 2.4))
    r = p["floor"] = s.place(90, 90, 2.4, 2.4, name="floor indoors")
    oh.planks(r, st["floor"], 0.18)
    rot(r, 0.8)
    r = p["slab"] = s.place(90, 120, 2.6, 3.5, name="fallen roof")
    oh.roofing(r, st["roof"], row=0.24, mend=0, moss=0.3)
    r.fill("#5c4a38", r.poly([(0, 3.5), (1.1, 3.5), (0.7, 2.6), (0, 2.9)]))
    r.fill("#5c4a38", r.poly([(2.6, 0), (2.6, 1.3), (1.8, 0.6), (1.5, 0)]))
    r = p["chimney"] = s.place(50, 110, 1.0, 3.0, name="chimney")
    op.brick(r, st["brick"], course=0.12, length=0.33, lively=0.55)
    r.shade(ramp(r.Y, 2.0, 3.0), SOOT, 0.4)
    r = p["rubble"] = s.place(40, 40, 0.8, 0.8, name="rubble")
    op.brick(r, "#6e6458", course=0.13, length=0.22, lively=0.6)
    r = p["chest"] = s.place(54, 30, 0.9, 0.5, name="chest")
    oh.planks(r, "#5a4632", 0.13)
    r.fill("#241c14", r.box(0, 0.33, 0.9, 0.36) + r.box(0.12, 0, 0.16, 0.5) + r.box(0.74, 0, 0.78, 0.5))
    r.letters("BOOKS", 0.45, 0.09, 0.14, CHALK, thick=0.18, thin=0.15, serif=False)
    r = p["door"] = s.place(56, 112, 1.05, 2.15, name="door in the road")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], lights=False)
    r.fill("#8a8a7a", ramp(r.noise(0.4, 0.5), 0.55, 0.75), 0.5)
    p.update(oh.swatches(s, dict(trim=st["trim"], soot="#2a2420", beam="#3b2c1f", leaf="#5d7a3a", leaf2="#4a6430")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def two(k, pts, uv):
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], uv)


def weeds(k, p, x, z, size, n=5):
    for i in range(n):
        a = i * 2.4
        bx, bz = x + math.cos(a) * size * 0.3, z + math.sin(a) * size * 0.25
        tx, tz = bx + math.cos(a) * size * 0.2, bz + math.sin(a) * size * 0.2
        h, wd = size * (0.7 + 0.35 * (i % 3) / 2), size * 0.16
        two(k, [(bx - wd, 0.0, bz), (bx + wd, 0.0, bz), (tx, h, tz), (tx, h, tz)], p["leaf" if i % 2 else "leaf2"].uv())


def outside(k, p, far):
    tr, beam = p["trim"].uv(), p["beam"].uv()
    p["front"].holed(k, 0.0, () if far else [DOORWAY])
    p["back"].flat(k, -7.0, -4.0, 4.0, 0.0, EAVE)
    for side, at in (("west", -4.0), ("east", 4.0)):
        p[side].flat(k, at, -7.0, 0.0, 0.0, WALL_TOP)
        p[side].gable(k, at, WALL_TOP, RIDGE)
    roof, z_r = p["roof"], -3.5
    k.quad([(-4.25, 5.55, 0.3), (4.25, 5.55, 0.3), (4.25, 7.82, z_r), (-4.25, 7.82, z_r)], roof.uv(0, 0, 8.5, 4.4))
    k.quad([(HX, 5.55, -7.3), (-4.25, 5.55, -7.3), (-4.25, 7.82, z_r), (HX, 7.82, z_r)], roof.uv(0, 0, 4.75, 4.4))
    k.south(-4.25, 4.25, 5.43, 5.57, 0.3, tr)
    k.north(-4.25, HX, 5.43, 5.57, -7.3, tr)
    for x in (1.2, 2.4, 3.6):                                                   # the rafters left over the hole
        two(k, [(x - 0.07, 5.58, -7.3), (x + 0.07, 5.58, -7.3), (x + 0.07, 7.78, z_r), (x - 0.07, 7.78, z_r)], beam)
    # the chimney
    k.box(-3.9, -3.1, 7.3, 9.1, -4.0, -3.0, p["chimney"].uv(), "NSEWU", uvs={"U": p["soot"].uv()})
    # the door, off and lying before the step
    k.up(-1.825, -0.775, 0.425, 2.575, 0.08, p["door"].uv())
    if not far:
        k.south(-1.825, -0.775, 0.02, 0.08, 2.575, beam)
        oh.jambs(k, tr, "south", DOOR - 0.55, DOOR + 0.55, 0.0, 2.2, 0.0, 0.3, sill=p["floor"].uv(0, 0, 1.1, 0.3))
        for x, z, size in ((-3.5, 0.3, 0.5), (-0.6, 0.25, 0.4), (1.7, 0.28, 0.45), (3.6, 0.3, 0.45), (4.15, -2.0, 0.3), (-4.15, -4.5, 0.3)):
            weeds(k, p, x, z, size, 3)


def inside(k, p):
    k.start_inside()
    y0 = 0.04
    front, back, west, east = p["ifront"], p["iback"], p["iwest"], p["ieast"]
    front.holed(k, IZ1, [DOORWAY], bottom=y0, top=GROUND)
    back.flat(k, IZ0, -IX, IX, y0, GROUND)
    west.flat(k, -IX, IZ0, IZ1, y0, GROUND)
    east.flat(k, IX, IZ0, IZ1, y0, GROUND)
    # above the floor boards (seen through the hole)
    front.flat(k, IZ1, -IX, IX, 3.2, EAVE)
    back.flat(k, IZ0, -IX, IX, 3.2, EAVE)
    for w, at in ((west, -IX), (east, IX)):
        w.flat(k, at, IZ0, IZ1, 3.2, EAVE)
        w.gable(k, at, EAVE, RIDGE)
    under, z_r = p["under"], -3.5
    k.quad([(IX, 5.6, 0.0), (-IX, 5.6, 0.0), (-IX, 7.7, z_r), (IX, 7.7, z_r)], under.uv(0, 0, 4.0, 2.4))
    k.quad([(-IX, 5.6, -7.0), (HX, 5.6, -7.0), (HX, 7.7, z_r), (-IX, 7.7, z_r)], under.uv(0, 0, 4.0, 2.4))
    # the floor, the floor above with its hole (both sides), and the joists
    oh.floor(k, p["floor"], -IX, IX, IZ0, IZ1, y0, big=2.6)
    for a, b, c, d in ((-IX, HX, IZ0, IZ1), (HX, IX, HZ, IZ1)):
        oh.floor(k, p["under"], a, b, c, d, GROUND, big=4.2, down=True)
        oh.floor(k, p["floor"], a, b, c, d, 3.2, big=3.7)
    edge = p["beam"].uv()
    k.north(HX, IX, GROUND, 3.2, HZ, edge)
    k.east(IZ0, HZ, GROUND, 3.2, HX, edge)
    k.south(HX, IX, GROUND, 3.2, IZ0, edge)                                     # no slit to the outside where the floor is gone
    k.west(IZ0, HZ, GROUND, 3.2, IX, edge)
    for x in (-3.2, -1.6, 0.0):
        k.box(x - 0.09, x + 0.09, 2.8, GROUND, IZ0, IZ1, edge, "EWD")
    for x in (1.6, 3.2):                                                        # two joists down
        k.box(x - 0.09, x + 0.09, 2.8, GROUND, HZ, IZ1, edge, "NEWD")
        two(k, [(x - 0.39, 0.3, -6.3), (x - 0.21, 0.3, -6.3), (x + 0.09, 2.9, HZ), (x - 0.09, 2.9, HZ)], edge)
    # what fell, and what was left
    two(k, [(1.0, 0.18, -6.2), (3.6, 0.18, -6.2), (3.3, 2.83, -4.0), (0.7, 2.83, -4.0)], p["slab"].uv())
    rub = p["rubble"].uv()
    for x, z, size in ((1.0, -5.9, 0.5), (3.0, -4.6, 0.4), (1.6, -4.4, 0.3), (3.2, -6.3, 0.45)):
        k.box(x - size * 0.8, min(IX, x + size * 0.8), y0, size, z - size * 0.6, z + size * 0.6, rub, "NSEWU")
    k.box(-2.65, -1.75, y0, 0.5, -5.75, -5.25, p["chest"].uv(), "NSEWU", uvs={"U": p["beam"].uv()})
    br = p["chimney"]
    for a, b in ((y0, GROUND), (3.2, 7.3)):                                    # the chimney breast, bare brick
        k.box(-IX, -3.1, a, b, -4.0, -3.0, br.uv(), "NSE")
    k.plate("east", -3.8, -3.2, y0, 0.6, -3.1, p["soot"].uv())                  # where the fire was
    weeds(k, p, 2.6, -5.2, 0.45)


def indoors(q):
    x, y, z = q
    if -0.01 < y < 7.6 and abs(x) < 3.75 and -6.75 < z < -0.25:
        return 1.05
    return None


def model(s, p, far):
    k = Skin(s)
    outside(k, p, far)
    if not far:
        inside(k, p)
    oh.bake(k, strength=0.28 if far else 0.55, inside=None if far else indoors, inset=1.5 if far else 0.6)
    return k


def build():
    root = os.path.dirname(HERE)
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    solid = old.today_solid(NAME, "oxgate_house_derelict")
    s, p = paint(ST, png)
    k = model(s, p, False)
    k.make(NAME, png, part="outside")
    k.make("inside", png, part="inside")
    print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
    solid.name = "solid-colonly"
    op.export_painted(NAME, root, "The painted derelict Oxgate house on the Street: they went to the sea. One role, `painted`, in its own colours; "
                      "the room and the floor above are a part of their own, `inside`. Same solid shape as oxgate_house_derelict.")
    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    model(s, p, True).make(NAME + "_far", small)
    op.export_painted(NAME + "_far", root, "From far off: the same picture a quarter the size, one surface. No solid shape.")
    oc.reset()


if __name__ == "__main__":
    build()
