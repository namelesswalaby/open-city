"""The painted brick church of Oxgate: today's `oxgate_church_brick` (1890s gothic, a 45 m spire on its south-west
corner, front steps and a side ramp) drawn the painted way. There was a wedding on Saturday and the confetti is still
on the steps; on Friday there is soup for whoever comes.

Same walls, doors, floor heights and solid shape as today's model, which is not changed: up the steps or the ramp,
down the aisle between fourteen pews to the chancel. It has a far copy, <name>_far.

Run with:  python3 art/build.py oxgate_church_brick_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, Sheet, Skin, mix

W, E, N, S, T = -7.5, 7.5, -11.4, 10.4, 0.44
FL, EAVE, RIDGE = 0.72, 8.8, 16.5
TCX, TCZ, TW = -7.2, 9.4, 5.4
TX0, TX1, TZ0, TZ1 = TCX - TW / 2, TCX + TW / 2, TCZ - TW / 2, TCZ + TW / 2
DOOR = (1.40, 2.40, FL, FL + 3.00)
SIDE = (7.40, 1.60, FL, FL + 2.45)
WEST_WINS = (-8.2, -3.6, 1.0, 4.8)
EAST_WINS = (-8.2, -3.6, 1.0, 4.4)
BUTTRESS = (-10.2, -5.9, -1.3, 2.8, 5.8)
APSE_WINS = ((-2.0, 1.30, 6.40), (0.0, 1.60, 6.80), (2.0, 1.30, 6.40))

STYLES = {"": dict(seed=1893, brick="#8c3d32", lime="#cfc7b6", slate="#3a414b", pew="#6a4428", floor="#7a593a")}
ST = STYLES[""]
GLASS = ("#2f5f8a", "#c79438", "#8a2f3a", "#3f7a5a", "#6a4a8a")
CONFETTI = ("#f0b0c8", "#f8f4e8", "#f0d060", "#90c0e8", "#e86888")


# ------------------------------------------------------------------ pictures
def confetti(r, x0, y0, x1, y1, n, size=0.06):
    for _ in range(n):
        x, y = r.rng.uniform(x0, x1), r.rng.uniform(y0, y1)
        r.fill(CONFETTI[int(r.rng.integers(len(CONFETTI)))], r.oval(x, y, size, size * 0.8))


def brickwork(r):
    op.brick(r, ST["brick"], course=0.24, length=0.55)


def lancet(r, x, y0, y1, wide, light=0.0, hood=True):
    """A pointed window of coloured glass in a stone surround, in the region's own metres."""
    spring = y1 - wide * 0.55
    pane = lambda g: r.poly([(x - wide / 2 - g, y0 - g), (x + wide / 2 + g, y0 - g), (x + wide / 2 + g, spring), (x, y1 + g * 1.6), (x - wide / 2 - g, spring)])
    r.shade(pane(0.34), SOOT, 0.35)
    r.fill(ST["lime"], pane(0.24 if hood else 0.16))
    m = pane(0.0)
    r.fill("#222a38", m)
    if not light:                                           # (the ones painted light are the same windows from inside)
        op.glows(r, x - wide / 2, y0, x + wide / 2, spring)
    q = wide / 3
    for i in range(3):
        for j in range(int((y1 - y0) / 0.42) + 1):
            c = GLASS[(i * 2 + j * 3) % len(GLASS)]
            cx = x - wide / 2 + i * q
            r.fill(mix(c, "#ffffff", light), m * r.box(cx + 0.02, y0 + j * 0.42 + 0.02, cx + q - 0.02, y0 + j * 0.42 + 0.40))
    r.fill("#f4d870", m * r.oval(x, spring - 0.15, wide * 0.22, wide * 0.22))
    r.fill(ST["lime"], m * r.box(x - 0.04, y0, x + 0.04, spring - 0.45))
    r.fill(ST["lime"], r.box(x - wide / 2 - 0.3, y0 - 0.22, x + wide / 2 + 0.3, y0 - 0.04))


def base(r, w_):
    r.fill("#8e887b", r.box(0, 0, w_, FL))
    for i in range(int(w_ / 0.9) + 1):
        r.shade(r.box(i * 0.9, 0, i * 0.9 + 0.03, FL), NIGHT, 0.35)
    r.fill(ST["lime"], r.box(0, FL - 0.08, w_, FL + 0.08))
    r.shade(r.box(0, 0, w_, 1.6, 0.6) * (0.4 + 0.6 * r.noise(0.7, 0.5)), SOOT, 0.35)


def side(w, wins):
    r = w.r
    brickwork(r)
    for z in wins:
        lancet(r, w.x(z), FL + 1.50, FL + 7.10, 1.55)
    base(r, r.mw)
    r.fill(ST["lime"], r.box(0, EAVE - 0.28, r.mw, EAVE))
    for x in (1.2, 6.5, 11.0, 15.4, 20.0):
        r.shade(r.box(x, EAVE - 2.0, x + 0.25, EAVE - 0.28, 0.2) * r.noise(0.25, 3), "#e8e0d0", 0.35)


def louvres(r, x, y0, y1, wide):
    spring = y1 - wide * 0.55
    shape = lambda g: r.poly([(x - wide / 2 - g, y0 - g), (x + wide / 2 + g, y0 - g), (x + wide / 2 + g, spring), (x, y1 + g * 1.5), (x - wide / 2 - g, spring)])
    r.fill(ST["lime"], shape(0.22))
    m = shape(0.0)
    r.fill("#22262c", m)
    y = y0 + 0.3
    while y < y1 - 0.4:
        r.fill("#a9a294", m * r.box(x - wide / 2, y, x + wide / 2, y + 0.16))
        y += 0.6


def tower_face(w, clock, door_side=False):
    r = w.r
    brickwork(r)
    for by in (8.8, 14.2):
        r.fill(ST["lime"], r.box(0, by - 0.14, r.mw, by + 0.14))
        r.shade(r.box(0, by - 0.4, r.mw, by - 0.14), NIGHT, 0.3)
    base(r, r.mw)
    x = r.mw / 2
    lancet(r, x, 3.0, 7.2, 1.2)
    lancet(r, x, 10.0, 13.2, 0.8, hood=False)
    if clock:
        r.fill(ST["lime"], r.oval(x, 16.2, 1.20, 1.20))
        r.fill("#f4efdc", r.oval(x, 16.2, 0.98, 0.98))
        for i in range(12):
            a = i * math.pi / 6
            r.fill("#2a2824", r.oval(x + math.sin(a) * 0.80, 16.2 + math.cos(a) * 0.80, 0.07, 0.07))
        r.fill("#1d1a18", r.line(x, 16.2, x + 0.45, 16.45, 0.12))
        r.fill("#1d1a18", r.line(x, 16.2, x - 0.05, 16.98, 0.09))
    else:
        lancet(r, x, 15.0, 17.2, 0.7, hood=False)


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    p["west"] = Wall(s, "west", N, S, 0.0, EAVE, 480, "west wall")
    side(p["west"], WEST_WINS)
    p["east"] = Wall(s, "east", N, S, 0.0, EAVE, 480, "east wall")
    side(p["east"], EAST_WINS)
    w = p["front"] = Wall(s, "south", W, E, 0.0, RIDGE, 290, "front")
    r = w.r
    brickwork(r)
    base(r, r.mw)
    for dx, wide, top in ((-1.5, 1.15, 8.55), (0.0, 1.45, 9.15), (1.5, 1.15, 8.55)):
        lancet(r, w.x(1.40 + dx), 4.90, top, wide)
    x = w.x(1.40)
    hood = lambda g: r.poly([(x - 1.7 - g, FL + 3.0), (x + 1.7 + g, FL + 3.0), (x, FL + 4.45 + g)])
    r.fill(ST["lime"], hood(0.1) + r.box(x - 1.56, FL, x + 1.56, FL + 3.1))
    r.fill("#b8ae9a", r.poly([(x - 1.2, FL + 3.15), (x + 1.2, FL + 3.15), (x, FL + 4.1)]))
    r.fill("#1d1a18", w.box(0.2, 2.6, FL, FL + 3.0))
    r.fill(ST["lime"], r.oval(w.x(0.0), 11.9, 1.35, 1.35))                        # the rose window
    r.fill("#222a38", r.oval(w.x(0.0), 11.9, 1.10, 1.10))
    for i in range(8):
        a = i * math.pi / 4
        r.fill(GLASS[i % 5], r.oval(w.x(0.0) + math.cos(a) * 0.68, 11.9 + math.sin(a) * 0.68, 0.30, 0.30))
    r.fill("#f4d870", r.oval(w.x(0.0), 11.9, 0.32, 0.32))
    for d in (-1.0, 1.0):                                                         # white ribbon and flowers by the door
        bx = x + d * 1.38
        r.fill("#f8f4e8", r.line(bx, FL + 2.3, bx - 0.15, FL + 1.3, 0.09) + r.line(bx, FL + 2.3, bx + 0.15, FL + 1.4, 0.09))
        for i, c in enumerate(("#f0b0c8", "#f8f4e8", "#e86888", "#f8f4e8", "#f0b0c8")):
            r.fill(c, r.oval(bx + (i - 2) * 0.12, FL + 2.35 + 0.1 * (i % 2), 0.15, 0.15))
    w = p["rear"] = Wall(s, "north", W, E, 0.0, RIDGE, 170, "rear")
    brickwork(w.r)
    base(w.r, w.r.mw)
    w = p["apse"] = Wall(s, "north", -4.5, 4.5, 0.0, 11.0, 130, "apse")
    brickwork(w.r)
    base(w.r, w.r.mw)
    for ax, aw, atop in APSE_WINS:
        lancet(w.r, w.x(ax), 2.80, atop, aw)

    p["tfront"] = Wall(s, "south", TX0, TX1, 0.0, 18.0, 96, "tower front")
    tower_face(p["tfront"], True)
    p["tside"] = Wall(s, "west", TZ0, TZ1, 0.0, 18.0, 96, "tower side")
    tower_face(p["tside"], False)
    r = p["belfry"] = s.place(100, 130, 5.04, 7.0, name="belfry")
    brickwork(r)
    louvres(r, 2.52, 1.4, 5.8, 2.1)
    r = p["roof"] = s.place(360, 170, 22.7, 11.6, name="roof")
    oh.roofing(r, st["slate"], row=0.5, tab=0.6, mend=2, moss=0.25)
    r = p["spire"] = s.place(40, 250, 2.0, 17.5, name="spire")
    r.fill(st["slate"])
    r.shade((r.Y / 0.55) % 1 < 0.14, NIGHT, 0.4)
    r.mottle(0.5, 1.0, 0.2)
    for y in (4.0, 9.0, 13.5):
        r.light(r.box(0, y, 2.0, y + 0.35), "#b0b4b8", 0.35)
    r = p["butt"] = s.place(24, 180, 0.8, 6.0, name="buttress")
    brickwork(r)
    r.fill("#8e887b", r.box(0, 0, 0.8, 0.9))
    r.fill(ST["lime"], r.box(0, 5.55, 0.8, 6.0))
    r.shade(r.box(0, 5.35, 0.8, 5.55), NIGHT, 0.35)
    r = p["plinth"] = s.place(200, 30, 5.0, 0.72, name="footing")
    op.stone(r, "#8e887b", h=0.36, w=0.9, vary=0.04)
    r = p["lime"] = s.place(110, 14, 3.6, 0.36, name="cut stone")
    r.fill(st["lime"])
    r.mottle(0.4, 0.2, 0.12)
    r = p["step"] = s.place(150, 24, 3.6, 0.56, name="step tread")
    r.fill("#c2baa8")
    r.mottle(0.4, 0.3, 0.14)
    r.shade(r.box(0, 0, 3.6, 0.06), NIGHT, 0.45)
    confetti(r, 0.3, 0.1, 3.3, 0.5, 46)
    r = p["ramp"] = s.place(42, 200, 1.4, 8.64, name="ramp")
    r.fill("#a5a198")
    r.mottle(0.4, 0.8, 0.14)
    for i in range(1, 7):
        r.shade(r.box(0, i * 1.25, 1.4, i * 1.25 + 0.05), NIGHT, 0.4)
    r.shade(r.box(0.45, 0, 0.6, 8.64, 0.1) + r.box(0.9, 0, 1.05, 8.64, 0.1), SOOT, 0.2)     # wheel tracks
    confetti(r, 0.1, 6.0, 1.3, 8.6, 24)

    r = p["sign"] = s.place(160, 92, 1.96, 1.18, name="notice board")
    r.fill(st["lime"])
    r.fill("#f0ebdc", r.box(0.12, 0.11, 1.84, 1.07))
    r.letters("OXGATE CHAPEL", 0.98, 0.86, 0.13, "#3a1c14", thick=0.2, thin=0.17)
    r.letters("SOUP FRIDAY", 0.98, 0.58, 0.12, "#1c3a5a", thick=0.2, thin=0.17, serif=False)
    r.letters("BELLS WEDNESDAY", 0.98, 0.37, 0.095, "#2a2a2a", thick=0.2, thin=0.17, serif=False)
    r.letters("LOVE TO JO AND SAM", 0.98, 0.17, 0.095, "#a02a5a", thick=0.2, thin=0.17, serif=False)

    # indoors
    r = p["inside"] = s.place(420, 156, 20.92, EAVE - FL, name="nave wall indoors")
    r.fill("#e6dfcc")
    r.mottle(1.6, 1.4, 0.06)
    r.fill("#7a5a3a", r.box(0, 0, r.mw, 1.3))
    for i in range(int(r.mw / 0.6) + 1):
        r.shade(r.box(i * 0.6, 0, i * 0.6 + 0.06, 1.2), NIGHT, 0.4)
    r.fill("#5a3f28", r.box(0, 1.25, r.mw, 1.4))
    for z in (-8.2, -3.6, 1.0, 4.6):
        lancet(r, z - (N + T), 1.50, 7.10, 1.55, 0.28, hood=False)
    r = p["chancel"] = s.place(240, 150, 14.12, EAVE - FL, name="chancel wall")
    r.fill("#e6dfcc")
    r.mottle(1.6, 1.4, 0.06)
    r.fill("#7a5a3a", r.box(0, 0, r.mw, 1.3))
    for x in (1.4, 12.72):
        r.fill("#7a2a30", r.box(x - 0.8, 2.2, x + 0.8, 6.0))
        r.fill("#e8c860", r.box(x - 0.1, 3.0, x + 0.1, 5.2) + r.box(x - 0.45, 4.4, x + 0.45, 4.6))
    r = p["apsein"] = s.place(150, 130, 8.12, 7.08, name="apse wall indoors")
    r.fill("#d8ccb0")
    r.mottle(1.2, 1.2, 0.08)
    for ax, aw, atop in APSE_WINS:
        lancet(r, ax + 4.06, 2.08, atop - FL, aw, 0.3, hood=False)
    r.fill("#c9a03a", r.box(3.97, 3.2, 4.15, 6.4) + r.box(3.2, 5.0, 4.92, 5.18))
    r = p["sidein"] = s.place(36, 90, 2.2, 7.08, name="apse side indoors")
    r.fill("#d8ccb0")
    r.fill("#7a5a3a", r.box(0, 0, 2.2, 1.3))
    r = p["floor"] = s.place(90, 90, 2.4, 2.4, name="floor indoors")
    oh.planks(r, st["floor"], 0.16)
    r = p["carpet"] = s.place(40, 200, 2.4, 19.2, name="carpet")
    r.fill("#802424")
    r.fill("#c9a03a", r.box(0.15, 0, 0.27, 19.2) + r.box(2.13, 0, 2.25, 19.2))
    r.mottle(0.3, 0.5, 0.14)
    confetti(r, 0.1, 13.0, 2.3, 19.0, 60, 0.05)
    r = p["pew"] = s.place(130, 26, 4.2, 0.80, name="pew")
    oh.planks(r, st["pew"], 0.27)
    r = p["end"] = s.place(20, 36, 0.56, 1.12, name="pew end")
    oh.planks(r, st["pew"], 0.3)
    r.fill("#f8f4e8", r.oval(0.28, 0.85, 0.14, 0.12) + r.line(0.28, 0.85, 0.16, 0.35, 0.07) + r.line(0.28, 0.85, 0.40, 0.40, 0.07))
    r.fill("#f0b0c8", r.oval(0.28, 0.87, 0.06, 0.06))
    r = p["roofin"] = s.place(120, 90, 8.0, 6.0, name="roof indoors")
    oh.planks(r, "#6a5038", 0.5)
    for i in range(5):
        r.fill("#3a281a", r.box(i * 1.9, 0, i * 1.9 + 0.22, 6.0))
    r = p["cloth"] = s.place(60, 26, 2.5, 1.04, name="altar")
    r.fill("#f4efe0")
    r.fill("#6a4428", r.box(0, 0, 2.5, 0.35))
    r.fill("#c9a03a", r.box(1.17, 0.42, 1.33, 0.98) + r.box(0.98, 0.72, 1.52, 0.84) + r.box(0, 0.36, 2.5, 0.42))

    p.update(oh.swatches(s, dict(trim=st["lime"], under="#8e887b", dark="#1b1d1f", wood=st["pew"], iron="#25282b", brass="#d8ac40",
                                 door="#4a2c1c", slate=st["slate"], brickdark="#6b2d24")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def two(k, pts, uv):
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], uv)


def bar(k, uv, a, b, wide=0.06):
    """A rail or a slanting board from a to b (x, y, z), seen from both sides."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    two(k, [(x0, y0 - wide / 2, z0), (x1, y1 - wide / 2, z1), (x1, y1 + wide / 2, z1), (x0, y0 + wide / 2, z0)], uv)


def post(k, uv, x, z, y0, y1, along="z", wide=0.07):
    dx, dz = (wide / 2, 0) if along == "x" else (0, wide / 2)
    two(k, [(x - dx, y0, z - dz), (x + dx, y0, z + dz), (x + dx, y1, z + dz), (x - dx, y1, z - dz)], uv)


def plain(k, p, way, a0, a1, y0, y1, at):
    """Bare brick, from the foot of the belfry's picture: the tower's faces that look over or into the nave."""
    f = getattr(k, way)
    y = y0
    while y < y1 - 1e-6:
        top = min(y1, y + 1.0)
        f(a0, a1, y, top, at, p["belfry"].uv(0, 0.06, min(5.04, a1 - a0), 0.06 + top - y))
        y = top


def ring(k, uv, cx, cz, profile, sides):
    pt = lambda i, y, r: (cx + r * math.sin(2 * math.pi * (i + 0.5) / sides), y, cz + r * math.cos(2 * math.pi * (i + 0.5) / sides))
    for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
        for i in range(sides):
            k.quad([pt(i, y0, r0), pt(i + 1, y0, r0), pt(i + 1, y1, r1), pt(i, y1, r1)], uv)


def outside(k, p, far):
    tr, ir, lime = p["trim"].uv(), p["iron"].uv(), p["lime"].uv()
    w, e, f, b, a = p["west"], p["east"], p["front"], p["rear"], p["apse"]
    w.flat(k, W, N, S, 0.0, EAVE)
    if far:
        e.flat(k, E, N, S, 0.0, EAVE)
        f.flat(k, S, TX1, E, 0.0, EAVE)
    else:
        e.holed(k, E, [SIDE], bottom=0.0, top=EAVE)
        f.holed(k, S, [DOOR], a=TX1, b=E, bottom=0.0, top=EAVE)
    f.gable(k, S, EAVE, RIDGE)
    b.flat(k, N, W, E, 0.0, EAVE)
    b.gable(k, N, EAVE, RIDGE)
    oh.gable_roof(k, p["roof"], p["slate"], "z", 0.0, N - 0.45, S + 0.45, 8.0, 8.51, 16.72, thick=0.22, far=far, board=0.28)
    # the apse
    az = N - 2.2
    a.flat(k, az, -4.5, 4.5, 0.0, 7.8)
    a.gable(k, az, 7.8, 11.0)
    k.east(az, N, -0.5 if not far else 0.0, 7.8, 4.5, p["butt"].uv(0, 2.0, 0.8, 5.0))
    k.west(az, N, -0.5 if not far else 0.0, 7.8, -4.5, p["butt"].uv(0, 2.0, 0.8, 5.0))
    ro = p["roof"].uv(0, 0, 2.2, 5.5)
    k.quad([(4.5, 7.8, N), (4.5, 7.8, az), (0.0, 11.0, az), (0.0, 11.0, N)], ro)
    k.quad([(-4.5, 7.8, az), (-4.5, 7.8, N), (0.0, 11.0, N), (0.0, 11.0, az)], ro)
    # the tower
    tf, ts = p["tfront"], p["tside"]
    tf.flat(k, TZ1, TX0, TX1, 0.0, 18.0)
    ts.flat(k, TX0, TZ0, TZ1, 0.0, 18.0)
    if far:
        k.east(TZ0, TZ1, 8.8, 18.0, TX1, p["brickdark"].uv())
        k.north(TX0, TX1, 8.8, 18.0, TZ0, p["brickdark"].uv())
        k.east(S, TZ1, 0.0, 8.8, TX1, p["brickdark"].uv())
    else:
        plain(k, p, "east", S, TZ1, 0.0, 8.8, TX1)
        plain(k, p, "east", TZ0, TZ1, 8.8, 18.0, TX1)
        plain(k, p, "north", TX0, TX1, 8.8, 18.0, TZ0)
    k.box(TX0 - 0.24, TX1 + 0.24, 17.86, 18.14, TZ0 - 0.24, TZ1 + 0.24, lime, "NSEW" if far else "NSEWUD")
    if not far:
        bd = p["butt"].uv(0, 1.0, 0.8, 5.3)
        for x, z, sides, y0 in ((TCX - 2.862, TCZ + 2.862, "NSEW", 0.0), (TCX - 2.862, TCZ - 2.862, "NW", 0.0),
                                (TCX + 2.862, TCZ + 2.862, "SE", 0.0), (TCX + 2.862, TCZ - 2.862, "NE", 12.0)):
            k.box(x - 0.38, x + 0.38, y0, 19.0, z - 0.38, z + 0.38, bd, sides + "U", uvs={"U": lime})
    hb = (TW - 0.36) / 2
    bf = p["belfry"].uv()
    k.box(TCX - hb, TCX + hb, 18.0, 25.0, TCZ - hb, TCZ + hb, bf, "NSEW")
    hc = TW / 2 + 0.18
    k.box(TCX - hc, TCX + hc, 24.96, 25.44, TCZ - hc, TCZ + hc, lime, "NSEW" if far else "NSEWUD")
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = TCX + sx * 2.52, TCZ + sz * 2.52
            if not far:
                k.box(px - 0.36, px + 0.36, 25.44, 27.9, pz - 0.36, pz + 0.36, lime, "NSEW")
                ring(k, lime, px, pz, ((27.9, 0.50), (29.6, 0.02)), 4)
    ring(k, p["spire"].uv(), TCX, TCZ, ((25.4, 2.55), (42.6, 0.03)) if far else ((25.4, 2.55), (33.6, 1.42), (38.2, 0.78), (42.6, 0.03)), 4 if far else 8)
    br = p["brass"].uv()
    k.box(TCX - 0.07, TCX + 0.07, 42.5, 45.0, TCZ - 0.07, TCZ + 0.07, br, "NSEW")
    k.box(TCX - 0.55, TCX + 0.55, 44.08, 44.22, TCZ - 0.07, TCZ + 0.07, br, "NS" if far else "NSEWUD")
    # the front gable's coping and its cross
    for sx in (-1, 1):
        if not far:
            bar(k, tr, (sx * 7.75, EAVE - 0.15, S + 0.12), (0.0, RIDGE + 0.22, S + 0.12), 0.34)
    if not far:
        k.box(-0.07, 0.07, 16.7, 18.55, S + 0.03, S + 0.17, tr, "NSEW")
        k.box(-0.45, 0.45, 17.91, 18.05, S + 0.03, S + 0.17, tr, "NSEWUD")
    if far:
        k.south(-0.4, 3.2, 0.0, FL, S + 1.5, p["step"].uv())
        k.up(-0.4, 3.2, S, S + 1.5, FL, p["step"].uv())
        return
    # the buttresses
    low, high = p["butt"].uv(), p["butt"].uv(0, 2.0, 0.8, 6.0)
    for bz in BUTTRESS:
        for wall, out, way in ((W, -1, "west"), (E, 1, "east")):
            x0, x1 = sorted((wall, wall + out * 0.78))
            k.box(x0, x1, -0.5, 5.36, bz - 0.34, bz + 0.34, low, "NS" + ("W" if out < 0 else "E") + "U", uvs={"U": lime})
            x0, x1 = sorted((wall, wall + out * 0.50))
            k.box(x0, x1, 5.36, EAVE - 0.3, bz - 0.29, bz + 0.29, high, "NS" + ("W" if out < 0 else "E") + "U", uvs={"U": lime})
    # the footing
    ft = p["plinth"]
    for way, a0, a1, at in (("west", N, S, W - 0.15), ("east", N, S, E + 0.15), ("north", W, E, N - 0.15), ("south", TX1, 0.2, S + 0.15), ("south", 2.6, E, S + 0.15)):
        n = max(1, math.ceil((a1 - a0) / 5.0))
        for i in range(n):
            c0, c1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            getattr(k, way)(c0, c1, -0.5, FL, at, ft.uv(0, 0, c1 - c0, 0.72))
    k.up(W - 0.15, W, N, S, FL, lime)
    k.up(E, E + 0.15, N, S, FL, lime)
    oh.jambs(k, tr, "south", 0.2, 2.6, FL, FL + 3.0, S, T, sill=p["floor"].uv(0, 0, 2.4, 0.4))
    oh.jambs(k, tr, "east", SIDE[0] - 0.8, SIDE[0] + 0.8, FL, FL + 2.45, E, T, sill=p["floor"].uv(0, 0, 1.6, 0.4))
    # the steps
    st_ = p["step"]
    k.up(-0.4, 3.2, S, S + 1.5, FL, st_.uv())
    k.east(S, S + 1.5, 0.0, FL, 3.2, lime)
    k.west(S, S + 1.5, 0.0, FL, -0.4, lime)
    k.south(-0.4, 3.2, 0.54, FL, S + 1.5, lime)
    for i in range(3):
        y, z0 = 0.54 - 0.18 * i, S + 1.5 + 0.36 * i
        k.up(-0.4, 3.2, z0, z0 + 0.36, y, st_.uv())
        k.south(-0.4, 3.2, y - 0.18, y, z0 + 0.36, lime)
        k.east(z0, z0 + 0.36, 0.0, y, 3.2, lime)
        k.west(z0, z0 + 0.36, 0.0, y, -0.4, lime)
    for x in (-0.28, 3.08):
        bar(k, ir, (x, FL + 0.91, S + 0.15), (x, FL + 0.91, S + 1.5))
        bar(k, ir, (x, FL + 0.91, S + 1.5), (x, 1.09, S + 2.59))
        for z, y in ((S + 0.15, FL), (S + 1.5, FL), (S + 2.59, 0.18)):
            post(k, ir, x, z, y, y + 0.91)
    # the ramp
    conc = p["ramp"].uv(0, 0, 1.4, 1.4)
    k.up(E, E + 2.4, 6.2, 8.6, FL, conc)
    k.east(6.2, 8.6, 0.0, FL, E + 2.4, conc)
    k.south(E, E + 2.4, 0.0, FL, 8.6, conc)
    k.north(E, E + 0.95, 0.0, FL, 6.2, conc)
    x0, x1, z0, z1 = E + 0.95, E + 2.35, -2.44, 6.2
    k.quad([(x0, 0.02, z0), (x0, FL, z1), (x1, FL, z1), (x1, 0.02, z0)][::-1], p["ramp"].uv())
    k.quad([(x1, -0.15, z1), (x1, -0.15, z0), (x1, 0.02, z0), (x1, FL, z1)], conc)
    k.quad([(x0, -0.15, z0), (x0, -0.15, z1), (x0, FL, z1), (x0, 0.02, z0)], conc)
    k.up(x0 - 0.05, x1 + 0.05, z0 - 1.5, z0, 0.02, conc)
    for x in (x0 + 0.08, x1 - 0.08):
        bar(k, ir, (x, 0.93, z0), (x, FL + 0.91, z1))
        for i in range(4):
            t = i / 3.0
            y = 0.02 + (FL - 0.02) * t
            post(k, ir, x, z0 + (z1 - z0) * t, y, y + 0.91)
    for a_, b_ in (((E + 0.04, z1), (x0 + 0.08, z1)), ((x1 - 0.08, z1), (x1 - 0.08, 8.54)), ((E + 0.04, 8.54), (x1 - 0.08, 8.54))):
        bar(k, ir, (a_[0], FL + 0.91, a_[1]), (b_[0], FL + 0.91, b_[1]))
        post(k, ir, b_[0], b_[1], FL, FL + 0.91)
    # the notice board
    sx, sz = 5.60, 12.60
    k.box(sx - 1.05, sx + 1.05, 0.0, 0.99, sz - 0.21, sz + 0.21, p["butt"].uv(0, 1.0, 0.8, 2.0), "NSEWU", uvs={"U": lime})
    k.box(sx - 0.98, sx + 0.98, 0.99, 2.17, sz - 0.11, sz + 0.11, p["sign"].uv(), "NSEW", uvs={"N": tr, "E": tr, "W": tr})
    k.box(sx - 1.09, sx + 1.09, 2.15, 2.29, sz - 0.17, sz + 0.17, lime, "NSEWU")


def inside(k, p):
    k.start_inside()
    x, z0, z1 = E - T, N + T, S - T
    y0 = FL + 0.045
    walls, ch, ap, sd = p["inside"], p["chancel"], p["apsein"], p["sidein"]
    h = EAVE - FL
    # side walls (the tower stands inside the south-west corner)
    k.west(z0, z1, y0, EAVE, x, walls.uv(0, 0, walls.mw, h))
    k.east(z0, TZ0, y0, EAVE, -x, walls.uv(0, 0, TZ0 - z0, h))
    plain(k, p, "north", -x, TX1, y0, 8.8, TZ0)
    plain(k, p, "east", TZ0, z1, y0, 8.8, TX1)
    # front wall, round its door
    for a, b, lo in ((TX1, 0.2, y0), (2.6, x, y0), (0.2, 2.6, FL + 3.0)):
        k.north(a, b, lo, EAVE, z1, ch.uv(2.6, lo - FL, 2.6 + min(6.0, b - a), h))
    for a, b, lo in ((-x, -3.4, y0), (3.4, x, y0), (-3.4, 3.4, 7.60)):
        k.south(a, b, lo, EAVE, z0, ch.uv(a + x, lo - FL, b + x, h) if lo == y0 else ch.uv(3.7, lo - FL, 10.4, h))
    oh.jambs(k, p["trim"].uv(), "south", -3.4, 3.4, FL, 7.60, z0, T)
    # the roof from below, its gables and tie beams
    ro = p["roofin"]
    n = 3
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        k.quad([(x, EAVE, b), (x, EAVE, a), (0.0, RIDGE, a), (0.0, RIDGE, b)][::-1], ro.uv())
        k.quad([(-x, EAVE, a), (-x, EAVE, b), (0.0, RIDGE, b), (0.0, RIDGE, a)][::-1], ro.uv())
    for z, way in ((z0, 1), (z1, -1)):
        q = [(-way * x, EAVE, z), (way * x, EAVE, z), (way * 0.02, RIDGE, z), (-way * 0.02, RIDGE, z)]
        k.quad(q, ch.uv(2.8, 5.2, 3.6, 6.4))
    for z in (-8.2, -3.6, 1.0, 5.6):
        k.box(-x, x, EAVE - 0.30, EAVE, z - 0.14, z + 0.14, p["wood"].uv(), "NSD")
    # floors
    oh.floor(k, p["floor"], -x, x, z0, TZ0, y0, big=4.8)
    oh.floor(k, p["floor"], TX1, x, TZ0, z1, y0, big=4.8)
    k.up(-1.2, 1.2, -6.9, z1 - 0.2, y0 + 0.02, p["carpet"].uv())
    # the apse
    az = N - 2.2 + T
    ax = 4.06
    k.south(-ax, ax, FL, 7.8, az, ap.uv())
    k.east(az, N, FL, 7.8, -ax, sd.uv())
    k.west(az, N, FL, 7.8, ax, sd.uv())
    k.down(-ax, ax, az, N, 7.8, p["under"].uv())
    k.up(-ax, ax, az, z0, y0, p["floor"].uv(0, 0, 2.4, 1.2))
    # the raised chancel and its two steps
    fl = p["floor"].uv(0, 0, 2.4, 1.2)
    cy = FL + 0.54
    oh.floor(k, p["floor"], -x, x, -11.9, -7.7, cy, big=4.8)
    k.south(-x, x, FL, cy, -7.7, p["pew"].uv(0, 0, 4.2, 0.54))
    for i in range(2):
        top, a = FL + 0.18 * (2 - i), -7.69 + 0.36 * i
        k.up(-2.6, 2.6, a, a + 0.37, top, fl)
        k.south(-2.6, 2.6, FL, top, a + 0.37, p["pew"].uv(0, 0, 4.2, 0.3))
    k.box(-1.25, 1.25, cy, cy + 1.07, -12.5, -11.5, p["wood"].uv(), "SEWU", uvs={"S": p["cloth"].uv(), "U": p["trim"].uv()})
    k.box(-3.55, -2.45, cy, cy + 1.24, -9.35, -8.25, p["pew"].uv(0, 0, 1.1, 0.8), "NSEWU")
    # fourteen pews
    pew = p["pew"]
    for row in range(7):
        pz = -5.60 + row * 1.85
        for px in (-3.85, 3.85):
            a, b = px - 2.1, px + 2.1
            k.box(a, b, y0, FL + 0.49, pz - 0.24, pz + 0.24, pew.uv(0, 0, 4.2, 0.45), "NU", uvs={"U": pew.uv()})
            k.box(a, b, FL + 0.62, FL + 1.10, pz + 0.18, pz + 0.26, pew.uv(0, 0.1, 4.2, 0.6), "NSU")
            end = b if px < 0 else a
            way = "east" if px < 0 else "west"
            k.plate(way, pz - 0.24, pz + 0.32, y0, FL + 1.12, end, p["end"].uv(), proud=0.015)
    # the front doors, swung open
    for dx in (-1.12, 1.12):
        two(k, [(1.4 + dx, y0, z1 - 1.10), (1.4 + dx, y0, z1), (1.4 + dx, FL + 2.90, z1), (1.4 + dx, FL + 2.90, z1 - 1.10)], p["door"].uv())


def indoors(q):
    x, y, z = q
    if FL - 0.01 < y < RIDGE - 0.3 and abs(x) < E - 0.2 and N + 0.2 < z < S - 0.2:
        return 1.18
    if FL - 0.01 < y < 7.9 and abs(x) < 4.3 and N - 2.0 < z <= N + 0.2:
        return 1.20
    return None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, far)
    if not far:
        inside(k, p)
    oh.bake(k, strength=0.25 if far else 0.50, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_church_brick", STYLES, paint, model, "The painted brick church of Oxgate: a wedding on Saturday, soup on Friday.")
