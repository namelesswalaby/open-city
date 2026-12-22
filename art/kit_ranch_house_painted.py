"""The painted ranch house: today's `kit_ranch_house` (living wing 11.4 x 8.2 m, garage 6.0 x 7.4 m, ridge 4.96 m) drawn the
painted way, in three paintings, each with somebody else living in it.

    kit_ranch_house_painted      a beekeeper: jars in the picture window, the suit by the door, hives along the garage
    kit_ranch_house_painted_b    a model railway builder: a layout in the window, a crossing sign in the yard
    kit_ranch_house_painted_c    somebody who fosters dogs: a dog at every window, a kennel, paws up the garage door

Same walls, doors, floors and solid shape as today's model, which is not changed (the things left outside are solid too).
Each wall is one picture, windows and all (art/lib/oc_house.py). Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_ranch_house_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

X0, X1, Z0, Z1 = -8.60, 2.80, -4.20, 4.00           # the living wing
GX, GZ0, GZ1 = 8.80, -2.00, 5.40                    # the garage, east of it
FLOOR, EAVE, RIDGE, GRIDGE = 0.26, 2.95, 4.80, 4.50
CEIL, T = 2.79, 0.24
SILL, HEAD = FLOOR + 0.78, FLOOR + 2.15
FRONT_DOOR, BACK_DOOR = (1.10, 1.12, 0.0, FLOOR + 2.15), (-1.30, 1.80, 0.0, FLOOR + 2.15)

STYLES = {
    "": dict(who="bees", seed=1961, siding="#e8d7a0", trim="#f6f1e0", shutter="#8a5a22", brick="#a86f4a", roof="#575048", door="#d9a02c",
             cloth="#f3ead6", paper="#ead9a8", paper2="#d8c48a", floor="#9a7248"),
    "_b": dict(who="trains", seed=1954, siding="#a9bdb2", trim="#ece8d8", shutter="#7c2f28", brick="#8c5446", roof="#414448", door="#2f5a48",
               cloth="#d8c8a0", paper="#c9c4a8", paper2="#9fae9a", floor="#7d5a3a"),
    "_c": dict(who="dogs", seed=1972, siding="#b9d0e0", trim="#f4f2ea", shutter="#d2674a", brick="#b07b58", roof="#66605a", door="#c8503c",
               cloth="#f4e2c0", paper="#e8e0cc", paper2="#c4d4c0", floor="#a07c54"),
}


# ------------------------------------------------------------------ the people's things
def jar(r, x, y, s=0.17):
    r.fill("#8a5a14", r.box(x, y, x + s * 0.8, y + s))
    r.fill("#f0a824", r.box(x + 0.015, y + 0.012, x + s * 0.8 - 0.015, y + s * 0.82))
    r.light(r.box(x + 0.03, y + 0.03, x + 0.055, y + s * 0.75), "#fff2b0", 0.7)
    r.fill("#e9e4d6", r.box(x - 0.008, y + s, x + s * 0.8 + 0.008, y + s + 0.035))


def bee(r, x, y, s=0.10):
    for side in (-1, 1):
        r.fill("#eef4f6", r.oval(x + side * s * 0.25, y + s * 0.62, s * 0.34, s * 0.45), 0.9)
    r.fill("#1f1a12", r.oval(x, y, s, s * 0.66))
    r.fill("#f2b824", r.oval(x, y, s * 0.88, s * 0.52))
    for dx in (-0.25, 0.32):
        r.fill("#1f1a12", r.box(x + dx * s, y - s * 0.55, x + (dx + 0.24) * s, y + s * 0.55))


def engine(r, x, y, s=1.0, colour="#b8372c"):
    r.fill("#161514", r.box(x, y + 0.04 * s, x + 0.42 * s, y + 0.08 * s))
    r.fill(colour, r.box(x, y + 0.08 * s, x + 0.14 * s, y + 0.30 * s))
    r.fill("#2a2c30", r.box(x + 0.14 * s, y + 0.08 * s, x + 0.40 * s, y + 0.21 * s))
    r.fill("#f2d98a", r.box(x + 0.035 * s, y + 0.18 * s, x + 0.105 * s, y + 0.26 * s))
    r.fill("#161514", r.box(x + 0.29 * s, y + 0.21 * s, x + 0.35 * s, y + 0.31 * s))
    for q in (0.05, 0.19, 0.33):
        r.fill("#161514", r.oval(x + q * s, y + 0.04 * s, 0.045 * s, 0.045 * s))
    for i in range(3):
        r.fill("#e6e4dc", r.oval(x + (0.32 - 0.09 * i) * s, y + (0.37 + 0.035 * i) * s, (0.035 + 0.012 * i) * s, (0.03 + 0.01 * i) * s), 0.85)


def truck(r, x, y, colour, s=1.0):
    r.fill(colour, r.box(x, y + 0.05 * s, x + 0.30 * s, y + 0.19 * s))
    r.shade(r.box(x + 0.11 * s, y + 0.05 * s, x + 0.19 * s, y + 0.19 * s), NIGHT, 0.4)
    for q in (0.06, 0.24):
        r.fill("#161514", r.oval(x + q * s, y + 0.04 * s, 0.035 * s, 0.035 * s))


def dog(r, x, y, s=1.0, coat="#b97a3c", ears="hang", muzzle="#efe0c4"):
    """A dog's chest, head and paws on a sill at (x, y)."""
    dark = mix(coat, "#000000", 0.45)
    r.fill(coat, r.oval(x, y + 0.08 * s, 0.22 * s, 0.24 * s))
    r.fill(muzzle, r.oval(x, y + 0.06 * s, 0.10 * s, 0.17 * s))
    r.fill(coat, r.oval(x, y + 0.40 * s, 0.17 * s, 0.16 * s))
    for d in (-1, 1):
        if ears == "hang":
            r.fill(dark, r.oval(x + d * 0.17 * s, y + 0.38 * s, 0.065 * s, 0.14 * s))
        else:
            r.fill(dark, r.poly([(x + d * 0.04 * s, y + 0.50 * s), (x + d * 0.19 * s, y + 0.66 * s), (x + d * 0.17 * s, y + 0.42 * s)]))
        r.fill("#16110e", r.oval(x + d * 0.07 * s, y + 0.44 * s, 0.022 * s, 0.026 * s))
        r.fill(muzzle, r.oval(x + d * 0.13 * s, y + 0.02 * s, 0.07 * s, 0.05 * s))
    r.fill(muzzle, r.oval(x, y + 0.33 * s, 0.095 * s, 0.075 * s))
    r.fill("#16110e", r.oval(x, y + 0.37 * s, 0.042 * s, 0.030 * s))
    r.fill("#e0707a", r.oval(x, y + 0.27 * s, 0.032 * s, 0.045 * s))


def paw(r, x, y, s, colour="#6a4a2e", a=0.75):
    r.fill(colour, r.oval(x, y, s * 0.55, s * 0.45), a)
    for dx, dy in ((-0.62, 0.48), (-0.22, 0.78), (0.22, 0.78), (0.62, 0.48)):
        r.fill(colour, r.oval(x + dx * s, y + dy * s, s * 0.19, s * 0.23), a)


def notice(w, a, y, wide, high, lines, back="#f4ecd2", ink="#2a211c"):
    """A hand-made sign, its middle at (a, y): lines of (text, letter height)."""
    r, x, b = w.r, w.x(a), y - w.y0
    r.shade(r.box(x - wide / 2 + 0.04, b - high / 2 - 0.05, x + wide / 2 + 0.05, b + high / 2 - 0.04), SOOT, 0.55)
    r.fill(ink, r.box(x - wide / 2, b - high / 2, x + wide / 2, b + high / 2))
    r.fill(back, r.box(x - wide / 2 + 0.025, b - high / 2 + 0.025, x + wide / 2 - 0.025, b + high / 2 - 0.025))
    gap = (high - sum(h for _, h in lines)) / (len(lines) + 1)
    top = b + high / 2
    for text, h in lines:
        top -= gap + h
        r.letters(text, x, top, h, ink, thick=0.2, thin=0.16, serif=False)


# ------------------------------------------------------------------ the walls
def clad(w, st, top=EAVE, brick_to=None):
    """Clapboard over a concrete footing. brick_to: (a, b) the stretch that has a brick skirt."""
    w.boards("#e4e0d2", 0.17, 0.2)
    r = w.r
    r.shade(1.0, st["siding"])
    if brick_to:
        x0, x1 = w.span(*brick_to)
        op.brick(r.cut(x0, 0.0, x1, FLOOR + 0.76, r.name + " brick"), st["brick"], course=0.11, length=0.34, lively=0.35)
        w.band(FLOOR + 0.76, FLOOR + 0.85, "#c9c2b0", *brick_to)
    r.fill("#a29d90", r.box(0, 0, r.mw, FLOOR))
    r.shade(r.box(0, FLOOR - 0.03, r.mw, FLOOR), SOOT, 0.5)
    w.grime(top, 0.5, 0.2)


def shutters(w, mid, width, st, wide=0.42):
    r = w.r
    for d in (-1, 1):
        a = mid + d * (width / 2 + 0.15 + wide / 2)
        x0, x1 = w.span(a - wide / 2, a + wide / 2)
        y0, y1 = SILL - w.y0, HEAD - w.y0
        r.shade(r.box(x0 + 0.04, y0 - 0.06, x1 + 0.04, y1 - 0.04), SOOT, 0.5)
        r.fill(st["shutter"], r.box(x0, y0, x1, y1))
        for y in (y0 + 0.08, (y0 + y1) / 2 + 0.04):
            r.shade(r.box(x0 + 0.07, y, x1 - 0.07, y + (y1 - y0) / 2 - 0.14) * ((r.Y / 0.085) % 1 < 0.4), NIGHT, 0.42)
        r.raised(x0, y0, x1, y1, 0.035)


def front(w, st):
    who = st["who"]
    clad(w, st, brick_to=(X0, 0.48))
    r = w.r
    glass = dict(bees=("lace", "roller:0.25"), trains=("roller:0.3", "none"), dogs=("lace", "drape"))[who]
    for mid, width, hang, lights, name in ((-6.45, 1.35, glass[0], 2, "bedroom window"), (-2.55, 2.85, glass[1], 3, "picture window")):
        w.window(mid, SILL, HEAD, width, st, hang=hang, lights=lights, glow=0.25 if lights == 3 else 0.0, name=name)
    shutters(w, -6.45, 1.35, st)
    shutters(w, -2.55, 2.85, st, wide=0.36)
    w.doorway(1.10, 1.12, 0.0, FLOOR + 2.15, st, "front doorway", hall=mix(st["paper"], "#3a2a1c", 0.5))
    y = SILL - w.y0 + 0.06
    r.shade(w.box(-1.6, 2.8, 2.45, EAVE, 0.15), SOOT, 0.4)                       # under the porch roof
    if who == "bees":
        for i in range(7):
            jar(r, w.x(-3.85 + i * 0.41), y, 0.30 if i % 2 else 0.24)
        for i in range(5):
            jar(r, w.x(-3.55 + i * 0.44), y + 0.62, 0.20)
        r.fill("#8a5d38", w.box(-3.92, -1.18, SILL + 0.62, SILL + 0.66))
        jar(r, w.x(-6.85), y, 0.2)
        notice(w, -0.42, 1.72, 1.30, 0.66, (("HONEY", 0.26), ("PAY IN TIN", 0.13)), "#f6dc7a")
        x = w.x(2.22)                                                            # the suit, hung to air, and its veil
        r.shade(r.poly([(x - 0.26, 0.55), (x + 0.36, 0.55), (x + 0.30, 1.85), (x - 0.20, 1.85)]), SOOT, 0.35)
        for d in (-1, 1):
            r.fill("#eeeadb", r.box(x + d * 0.10 - 0.09, 0.50, x + d * 0.10 + 0.09, 1.25))
            r.fill("#e6e1d0", r.line(x + d * 0.16, 1.82, x + d * 0.34, 1.12, 0.12))
            r.fill("#c99a34", r.oval(x + d * 0.34, 1.08, 0.075, 0.09))
        r.fill("#f2efe2", r.poly([(x - 0.21, 1.12), (x + 0.21, 1.12), (x + 0.16, 1.92), (x - 0.16, 1.92)]))
        r.fill("#c9c4b2", r.box(x - 0.008, 1.14, x + 0.008, 1.90))
        r.fill("#4a4c48", r.oval(x, 2.10, 0.14, 0.17), 0.95)
        r.fill("#d8c48a", r.oval(x, 2.25, 0.28, 0.07))
        r.fill("#d8c48a", r.oval(x, 2.30, 0.15, 0.09))
        for a, q in ((-0.1, 2.55), (0.25, 1.45), (-4.6, 1.9), (-5.3, 2.6), (-4.4, 1.3)):
            bee(r, w.x(a), q, 0.075)
    elif who == "trains":
        r.fill("#9cc4dc", w.box(-3.86, -1.24, SILL + 0.45, HEAD - 0.12), 0.75)   # a painted sky behind the layout
        for a, rad, c in ((-3.35, 0.55, "#5f7a42"), (-2.45, 0.75, "#748c4a"), (-1.6, 0.48, "#56703c")):
            r.fill(c, r.oval(w.x(a), y + 0.14, rad, rad * 0.8) * r.box(0, y, r.mw, HEAD))
        r.fill("#f2f0e8", r.oval(w.x(-2.45), y + 0.66, 0.17, 0.09))
        r.fill("#171412", r.oval(w.x(-1.6), y + 0.20, 0.21, 0.27) * r.box(0, y + 0.19, r.mw, HEAD))
        r.fill("#5a4632", w.box(-3.86, -1.24, SILL + 0.06, SILL + 0.25))
        r.fill("#c9c6bc", w.box(-3.86, -1.24, SILL + 0.21, SILL + 0.235))
        engine(r, w.x(-3.05), y + 0.17, 1.15)
        for i, c in enumerate(("#d9a13f", "#35648a", "#4f7a48")):
            truck(r, w.x(-2.45 + i * 0.36), y + 0.17, c, 1.1)
        for a, c in ((-6.85, "#b8372c"), (-6.45, "#35648a"), (-6.05, "#d9a13f")):
            for q in (0.06, 0.52, 0.98):
                truck(r, w.x(a) - 0.15, SILL + q, c if q < 0.9 else "#4f7a48")
        for q in (0.03, 0.49, 0.95):
            r.fill("#8a5d38", w.box(-7.1, -5.8, SILL + q, SILL + q + 0.035))
        notice(w, -0.42, 1.75, 1.40, 0.40, (("PLATFORM 2", 0.14),), "#24416a", "#f2ecd8")
        x = w.x(-0.42)                                                           # the station clock, stopped at teatime
        r.fill("#2a2622", r.oval(x, 2.34, 0.24, 0.24))
        r.fill("#f4eedc", r.oval(x, 2.34, 0.19, 0.19))
        r.fill("#1d1a18", r.line(x, 2.34, x + 0.13, 2.32, 0.03))
        r.fill("#1d1a18", r.line(x, 2.34, x, 2.19, 0.03))
        x = w.x(2.20)                                                            # the guard's cap and flag by the door
        r.fill("#1f2c48", r.oval(x, 1.95, 0.20, 0.13) * r.box(0, 1.93, r.mw, 3))
        r.fill("#1f2c48", r.box(x - 0.22, 1.87, x + 0.22, 1.94))
        r.fill("#d9b04a", r.box(x - 0.17, 1.95, x + 0.17, 1.99))
        r.fill("#8a5d38", r.line(x - 0.05, 0.6, x - 0.05, 1.55, 0.035))
        r.fill("#4f8c44", r.poly([(x - 0.04, 1.55), (x + 0.30, 1.44), (x - 0.04, 1.22)]))
    else:
        dog(r, w.x(-6.75), y, 0.95, "#2c2724", "prick", "#d8c3a0")
        dog(r, w.x(-6.12), y, 0.70, "#e8ddc8", "hang", "#f6f0e2")
        dog(r, w.x(-3.45), y, 1.45, "#b97a3c")
        dog(r, w.x(-2.55), y, 1.05, "#ece6d8", "prick", "#f8f4ea")
        r.fill("#3a2c22", r.oval(w.x(-2.47), y + 0.47, 0.07, 0.08))
        dog(r, w.x(-1.65), y, 1.30, "#4a3426", "hang", "#c99a68")
        for a, q in ((-3.68, 1.75), (-1.42, 1.55)):                               # nose smears
            r.fill("#e8eef0", r.oval(w.x(a), q, 0.09, 0.06), 0.3)
        notice(w, -0.42, 1.78, 1.46, 0.72, (("5 DOGS", 0.24), ("ALL FRIENDLY", 0.12)))
        x = w.x(2.22)                                                            # leads on their hooks
        r.fill("#6b4529", r.box(x - 0.36, 1.90, x + 0.36, 1.99))
        for i, c in enumerate(("#c8503c", "#3f6fb0", "#4f8c44")):
            a = x - 0.24 + i * 0.24
            r.fill(c, r.line(a, 1.92, a - 0.06, 1.05 + i * 0.12, 0.035))
            r.fill(c, r.line(a, 1.92, a + 0.06, 1.05 + i * 0.12, 0.035))
            r.fill("#c9c9c2", r.oval(a, 1.02 + i * 0.12, 0.045, 0.045))
        for a, q in ((0.3, 0.55), (0.45, 0.85), (1.85, 0.62), (1.75, 0.95), (-0.2, 0.48)):
            paw(r, w.x(a), q, 0.085)
    oh.lantern(w, 1.95 if who == "trains" else 0.20, 2.28)
    oh.number(w, dict(bees="31", trains="4472", dogs="88")[who], 1.10, FLOOR + 2.34, "#2b2825", 0.13)
    w.corners(st["trim"], 0.12)
    w.drips(((-7.3, 1.0, 0.5), (-4.4, 2.9, 0.6), (-0.9, 1.0, 0.4)))


def back(w, st):
    who = st["who"]
    clad(w, st)
    r = w.r
    w.window(-6.20, SILL, HEAD, 1.20, st, hang=dict(bees="roller:0.3", trains="blind:0.5", dogs="sheet:stripes")[who], name="back bedroom window")
    w.window(1.10, SILL + 0.20, HEAD, 1.25, st, hang=dict(bees="drape", trains="blind:0.25", dogs="none")[who], lights=2, name="kitchen window")
    w.doorway(-1.30, 1.80, 0.0, FLOOR + 2.15, st, "back doorway", hall=mix(st["paper"], "#3a2a1c", 0.5))
    y = SILL + 0.26
    if who == "bees":
        for a in (0.72, 1.02, 1.38):
            jar(r, w.x(a), y, 0.22)
        for a, q in ((-3.3, 1.6), (-3.9, 2.2), (-4.7, 1.4)):
            bee(r, w.x(a), q, 0.08)
    elif who == "trains":
        engine(r, w.x(1.3), y, 1.0, "#35648a")
    else:
        dog(r, w.x(0.80), y, 0.8, "#d9b06a")
        for i in range(8):
            paw(r, w.x(-3.4 + (i % 2) * 0.16 + i * 0.09), 0.5 + i * 0.11, 0.07)
    oh.meter(w, -7.6, 1.10)
    oh.lantern(w, -2.55, 2.10)
    w.pipe(2.62, 0.05, EAVE - 0.1)
    w.corners(st["trim"], 0.12)
    w.drips(((-5.2, 1.0, 0.6), (0.2, 2.8, 0.7), (-3.6, 2.9, 0.5)))


def gable_end(w, st, top):
    r = w.r
    w.band(EAVE - 0.04, EAVE + 0.06, st["trim"])
    r.shade(ramp(r.Y + op.np.abs(r.X - r.mw / 2) * (top - EAVE) / (r.mw / 2), top - 0.5, top), SOOT, 0.55)
    x, b = r.mw / 2, (EAVE + top) / 2 - 0.15
    r.fill(st["trim"], r.box(x - 0.26, b - 0.22, x + 0.26, b + 0.22))
    for i in range(5):
        r.fill("#3a3833", r.box(x - 0.20, b - 0.17 + i * 0.075, x + 0.20, b - 0.13 + i * 0.075))


def west(w, st):
    who = st["who"]
    clad(w, st, top=None)
    gable_end(w, st, RIDGE)
    for z, i in ((-1.75, 0), (1.75, 1)):
        hang = dict(bees=("lace", "roller:0.5"), trains=("blind:0.6", "sheet:stars"), dogs=("card", "drape"))[who][i]
        w.window(z, SILL + 0.25, HEAD, 1.15, st, hang=hang, lights=2, name="side window")
    if who == "dogs":
        dog(w.r, w.x(1.95), SILL + 0.31, 0.85, "#8a8f96", "prick", "#e8e8e4")
    if who == "trains":
        truck(w.r, w.x(-1.9), SILL + 0.31, "#b8372c", 1.4)
    w.corners(st["trim"], 0.12, EAVE)


def east(w, st):
    clad(w, st, top=None)
    gable_end(w, st, RIDGE)
    w.corners(st["trim"], 0.12, EAVE)


def garage_front(w, st):
    who = st["who"]
    clad(w, st, top=None)
    gable_end(w, st, GRIDGE)
    r = w.r
    a, b = 3.375, 8.225
    r.fill(st["trim"], w.box(a - 0.12, b + 0.12, 0.0, 2.45))
    r.fill("#e6e2d6", w.box(a, b, 0.08, 2.33))
    for i in range(1, 4):
        r.shade(w.box(a, b, 0.08 + i * 0.54 - 0.02, 0.08 + i * 0.54 + 0.02), NIGHT, 0.45)
        r.light(w.box(a, b, 0.08 + i * 0.54 - 0.05, 0.08 + i * 0.54 - 0.02), "#ffffff", 0.35)
    for k in range(4):
        x = w.x(5.8 - 1.74 + k * 1.16)
        r.fill("#24343d", r.box(x - 0.38, 1.82, x + 0.38, 2.16))
        r.light(r.line(x - 0.2, 1.84, x + 0.05, 2.14, 0.07), "#cfe0ea", 0.4)
        r.raised(x - 0.38, 1.82, x + 0.38, 2.16, 0.03, sunk=True)
    r.shade(w.box(a, b, 2.22, 2.33, 0.04), NIGHT, 0.45)
    r.shade((1 - ramp(r.Y, 0.08, 0.7)) * w.box(a, b, 0.08, 0.8) * (0.4 + r.noise(0.5, 0.3)), STAIN, 0.45)
    for z0, z1 in ((2.80, 3.32), (8.28, 8.80)):
        x0, x1 = w.span(z0, z1)
        op.brick(r.cut(max(0, x0), 0.0, min(r.mw, x1), 2.38, "garage pier %d" % z0), st["brick"], course=0.11, length=0.30, lively=0.35)
        w.band(2.38, 2.46, "#c9c2b0", z0, z1)
    if who == "bees":
        x = w.x(5.8)                                                             # one great bee, painted by hand
        bee(r, x, 1.05, 0.55)
        r.letters("BEES", x, 3.04, 0.28, "#5a3a10", thick=0.22, thin=0.18, serif=False)
        for dx, q in ((-1.6, 1.0), (-1.2, 1.35), (1.25, 0.75), (1.7, 1.3)):
            bee(r, x + dx, q, 0.09)
    elif who == "trains":
        x = w.x(5.8)
        for i in range(16):
            r.fill("#6b4a30", r.box(w.x(a) + 0.1 + i * 0.30, 0.25, w.x(a) + 0.24 + i * 0.30, 0.39))
        r.fill("#3a3632", w.box(a, b, 0.39, 0.45))
        engine(r, x + 0.35, 0.45, 3.0)
        for i, c in enumerate(("#d9a13f", "#35648a")):
            truck(r, x - 0.75 - i * 1.05, 0.33, c, 3.0)
    else:
        for dx, q, s in ((-2.0, 0.40, 0.15), (-1.75, 0.82, 0.15), (-1.98, 1.2, 0.14), (-1.66, 1.55, 0.13), (1.35, 0.36, 0.11),
                         (1.58, 0.62, 0.11), (1.36, 0.86, 0.10), (0.2, 0.3, 0.09), (-0.2, 0.52, 0.09)):
            paw(r, w.x(5.8) + dx, q, s)
        r.shade(w.box(3.4, 4.6, 0.1, 0.9) * ((r.X / 0.09) % 1 < 0.18) * ramp(r.noise(0.3, 0.6), 0.45, 0.7), STAIN, 0.75)   # scratches
    w.drips(((4.0, 2.33, 0.4), (7.5, 2.33, 0.5)))


def garage_side(w, st):
    who = st["who"]
    clad(w, st)
    w.window(0.5, 1.15, 2.15, 1.05, st, hang=dict(bees="none", trains="blind:0.7", dogs="none")[who], name="garage window")
    if who == "bees":
        for i in range(5):
            jar(w.r, w.x(0.10 + i * 0.20), 1.21, 0.16)
    elif who == "dogs":
        dog(w.r, w.x(0.45), 1.21, 0.75, "#3a3230", "hang", "#c9a070")
    else:
        truck(w.r, w.x(0.35), 1.24, "#4f7a48", 1.3)
    w.corners(st["trim"], 0.12)
    w.drips(((-1.0, 2.9, 0.8), (3.4, 2.9, 0.6)))


def garage_back(w, st):
    clad(w, st, top=None)
    gable_end(w, st, GRIDGE)
    r = w.r
    x = w.x(5.8)
    r.fill(st["trim"], r.box(x - 0.60, 0.0, x + 0.60, 2.25))
    r.fill(st["door"], r.box(x - 0.50, 0.08, x + 0.50, 2.15))
    for q0, q1 in ((0.25, 0.95), (1.15, 1.95)):
        r.raised(x - 0.36, q0, x + 0.36, q1, 0.035, sunk=True)
    r.fill("#c9a24a", r.oval(x + 0.36, 1.05, 0.04, 0.04))
    w.corners(st["trim"], 0.12, EAVE)


def brickwork(r, st):
    op.brick(r, st["brick"], course=0.11, length=0.30, lively=0.35)
    r.shade(1 - ramp(r.Y, 0.0, 0.5), SOOT, 0.35)


# ------------------------------------------------------------------ indoors
def room(r, st, which):
    who = st["who"]
    hang = dict(
        bees=dict(a=(("shelf", 1.45, 1.55), ("landscape", 0.55, 1.95)), b=(("family", 1.4, 1.55),)),
        trains=dict(a=(("shelf", 1.45, 1.35), ("shelf", 1.45, 1.90)), b=(("clock", 0.7, 1.8), ("landscape", 2.0, 1.6))),
        dogs=dict(a=(("hooks", 0.9, 1.7), ("drawings", 2.1, 1.55)), b=(("family", 1.4, 1.55),)))[who][which]
    oh.papered(r, st["paper"] if which == "a" else st["paper2"], "#f6ecc6" if who == "bees" and which == "a" else None, hang=hang)


def paint(st, png):
    who = st["who"]
    s = Sheet(1024, 640, ss=4, seed=st["seed"])
    p = {}
    for key, way, a0, a1, top, wide, f, name in (
            ("front", "south", X0, X1, EAVE, 500, front, "front"), ("back", "north", X0, X1, EAVE, 420, back, "back"),
            ("west", "west", Z0, Z1, RIDGE, 300, west, "west end"), ("east", "east", Z0, Z1, RIDGE, 210, east, "east end"),
            ("gfront", "south", X1, GX, GRIDGE, 270, garage_front, "garage front"), ("gside", "east", GZ0, GZ1, EAVE, 250, garage_side, "garage side"),
            ("gback", "north", X1, GX, GRIDGE, 170, garage_back, "garage back")):
        p[key] = Wall(s, way, a0, a1, 0.0, top, wide, name)
        f(p[key], st)
    p["porchwall"] = s.place(52, 110, 1.40, 2.95, name="porch side of the garage")
    brickwork(p["porchwall"], st)
    p["roof"] = s.place(300, 124, 12.5, 5.15, name="roof")
    oh.roofing(p["roof"], st["roof"], mend=2 if who == "dogs" else 1, moss=0.2)
    p["skirt"] = s.place(96, 18, 2.6, 0.45, name="footing")
    op.stone(p["skirt"], "#a29d90", h=0.23, w=0.9)
    r = p["concrete"] = s.place(96, 60, 3.0, 1.8, name="porch and patio")
    r.fill("#aaa598")
    r.mottle(0.5, 0.5, 0.12)
    r.shade(ramp(r.noise(0.4, 0.4), 0.5, 0.8), STAIN, 0.35)
    if who == "dogs":
        for i in range(11):
            paw(r, 0.3 + i * 0.23, 0.5 + 0.55 * ((i * 0.618) % 1), 0.085, a=0.6)
    p["chimney"] = s.place(52, 60, 1.35, 1.55, name="chimney")
    brickwork(p["chimney"], st)
    r = p["planter"] = s.place(128, 34, 3.2, 0.84, name="planter front")
    brickwork(r, st)
    r.fill("#c9c2b0", r.box(0, 0.74, r.mw, r.mh))
    r.shade(r.box(0, 0.68, r.mw, 0.74), SOOT, 0.55)
    if who == "trains":                                                          # a garden line runs round the planter
        r.fill("#5a4632", r.box(0, 0.20, r.mw, 0.27))
        r.fill("#c9c6bc", r.box(0, 0.27, r.mw, 0.30))
        engine(r, 2.25, 0.30, 0.85)
        for i, c in enumerate(("#d9a13f", "#35648a", "#4f7a48", "#d9a13f")):
            truck(r, 1.85 - i * 0.36, 0.30, c)
    r = p["soil"] = s.place(100, 28, 3.0, 0.8, name="planter top")
    r.fill("#c9c2b0")
    r.fill("#4a3c2e", r.box(0.12, 0.12, 2.88, 0.68))
    r.mottle(0.08, 0.08, 0.3)
    for i in range(36):
        x, y = r.rng.uniform(0.2, 2.8), r.rng.uniform(0.18, 0.62)
        if who == "bees":
            r.fill(("#8a68b8", "#a888d0", "#5d8a45", "#f0c030")[i % 4], r.oval(x, y, 0.07, 0.07))
        elif who == "trains":
            r.fill(("#5d8a45", "#476f3a", "#7da657", "#8a7a5a")[i % 4], r.oval(x, y, 0.09, 0.08))
        elif i < 8:                                                              # dug over, and balls left in the holes
            r.shade(r.oval(x, y, 0.16, 0.13), NIGHT, 0.5)
            r.fill("#c8e040", r.oval(x, y, 0.065, 0.065))
    r = p["plant"] = s.place(30, 26, 0.55, 0.45, name="bush")
    r.fill(dict(bees="#5d7a45", trains="#3f6939", dogs="#8a8a4a")[who])
    r.mottle(0.07, 0.07, 0.45)
    if who == "bees":
        for i in range(14):
            r.fill(("#8a68b8", "#b498da")[i % 2], r.oval(r.rng.uniform(0.04, 0.5), r.rng.uniform(0.15, 0.42), 0.03, 0.05))

    # indoors
    p["rooma"] = s.place(96, 84, 2.9, 2.51, name="room wall")
    room(p["rooma"], st, "a")
    p["roomb"] = s.place(96, 84, 2.9, 2.51, name="other room wall")
    room(p["roomb"], st, "b")
    r = p["garage"] = s.place(96, 96, 2.9, 2.87, name="garage wall")
    r.blocks("#b8b4a6", 0.40, 0.20, 0.012, "#8d897c", vary=0.03, offset=0.5)
    r.shade(1 - ramp(r.Y, 0.0, 0.9), STAIN, 0.35)
    r = p["gshelf"] = s.place(108, 76, 2.7, 1.9, name="shelves in the garage")   # one wall of them, not all four
    r.fill("#5e452e")
    r.fill("#b9986a", r.box(0.05, 0.05, 2.65, 1.85))
    r.mottle(0.3, 0.3, 0.1)
    for q in (0.10, 0.70, 1.30):
        r.shade(r.box(0.05, q - 0.14, 2.65, q - 0.06), NIGHT, 0.4)
        r.fill("#6b4a30", r.box(0, q - 0.06, 2.7, q))
        for i in range(9 if who == "bees" else 6 if who == "trains" else 3):
            if who == "bees":
                jar(r, 0.15 + i * 0.27, q, 0.24)
            elif who == "trains":
                truck(r, 0.18 + i * 0.42, q, ("#b8372c", "#35648a", "#d9a13f", "#4f7a48", "#7a5a8a", "#b8372c")[i], 1.1)
            else:                                                                # sacks of dinner
                x = 0.25 + i * 0.82
                c = ("#e0a92e", "#c8503c", "#3f6fb0")[(i + int(q * 2)) % 3]
                r.fill(c, r.poly([(x, q), (x + 0.55, q), (x + 0.47, q + 0.44), (x + 0.08, q + 0.44)]))
                r.fill("#efe7d2", r.oval(x + 0.27, q + 0.2, 0.11, 0.08))
                r.shade(r.box(x + 0.10, q + 0.36, x + 0.45, q + 0.40), NIGHT, 0.4)
    r = p["day"] = s.place(40, 36, 1.3, 1.15, name="window from indoors")
    oh.daylight(r, st, dict(bees="lace", trains=None, dogs="drape")[who])
    r = p["gdoor"] = s.place(120, 62, 4.85, 2.51, name="garage door from inside")
    r.fill("#d8d4c8")
    for i in range(1, 4):
        r.shade(r.box(0, i * 0.54, r.mw, i * 0.54 + 0.04), NIGHT, 0.4)
    r.fill("#6d716e", r.box(0.25, 0, 0.32, r.mh))
    r.fill("#6d716e", r.box(4.53, 0, 4.60, r.mh))
    p["floor"] = s.place(70, 70, 2.4, 2.4, name="floor indoors")
    oh.planks(p["floor"], st["floor"], 0.15)
    r = p["table"] = s.place(90, 40, 2.4, 1.1, name="table top")
    if who == "trains":                                                          # the other layout, on the dining table
        r.fill("#6a8a48")
        r.mottle(0.2, 0.2, 0.25)
        r.fill("#c9c6bc", r.oval(1.2, 0.55, 1.05, 0.45) * (1 - r.oval(1.2, 0.55, 0.95, 0.37)))
        r.fill("#7fb2d6", r.oval(1.5, 0.55, 0.3, 0.18))
        engine(r, 0.55, 0.12, 0.9)
    elif who == "bees":
        oh.planks(r, "#a5845d", 0.18)
        for i in range(10):
            jar(r, 0.2 + i * 0.21, 0.25 + 0.4 * (i % 2), 0.2)
    else:
        oh.planks(r, "#a5845d", 0.18)
        for x, c in ((0.5, "#b8402f"), (1.2, "#3f6fb0"), (1.9, "#4f8c44")):
            r.fill(c, r.oval(x, 0.55, 0.22, 0.22))
            r.fill("#8a5a30", r.oval(x, 0.55, 0.14, 0.14))
    r = p["cupboard"] = s.place(90, 34, 2.4, 0.92, name="kitchen cupboards")
    r.fill(mix(st["shutter"], "#ffffff", 0.35))
    for i in range(4):
        r.raised(0.06 + i * 0.6, 0.12, 0.54 + i * 0.6, 0.80, 0.03, sunk=True)
        r.fill("#4a443c", r.box(0.22 + i * 0.6, 0.66, 0.38 + i * 0.6, 0.69))
    r = p["sofa"] = s.place(32, 26, 1.0, 0.8, name="sofa")
    r.fill(dict(bees="#b8862e", trains="#35546c", dogs="#8a6a48")[who])
    r.mottle(0.12, 0.12, 0.2)
    r.shade(r.box(0.48, 0, 0.52, 0.8), NIGHT, 0.4)
    if who == "dogs":
        dog(r, 0.3, 0.1, 0.8, "#d9b06a")

    # outside
    if who == "bees":
        r = p["hive"] = s.place(36, 58, 0.55, 0.90, name="bee hive")
        for i, c in enumerate(("#e9e4d2", "#e8c24a", "#8fb4c0")):
            r.fill(c, r.box(0, i * 0.27, r.mw, i * 0.27 + 0.27))
            r.shade(r.box(0, i * 0.27, r.mw, i * 0.27 + 0.035), NIGHT, 0.55)
            r.shade(r.box(0.19, i * 0.27 + 0.17, 0.36, i * 0.27 + 0.20), NIGHT, 0.5)
        r.fill("#1d1a14", r.box(0.14, 0.05, 0.41, 0.09))
        r.fill("#6d716e", r.box(0, 0.81, r.mw, 0.90))
        bee(r, 0.14, 0.16, 0.05)
        bee(r, 0.42, 0.45, 0.05)
    elif who == "trains":
        r = p["post"] = s.place(16, 64, 0.20, 0.80, name="crossing post")
        r.fill("#ece8dc")
        for i in range(4):
            r.fill("#b8372c", r.box(0, i * 0.2, r.mw, i * 0.2 + 0.1))
        r = p["cross"] = s.place(120, 24, 1.30, 0.26, name="crossing sign")
        r.fill("#f2eee0")
        r.raised(0.01, 0.01, 1.29, 0.25, 0.02)
        r.letters("CROSSING", 0.65, 0.05, 0.16, "#1d1a18", thick=0.22, thin=0.18, serif=False)
        r = p["lamp"] = s.place(36, 18, 0.60, 0.30, name="crossing lamps")
        r.fill("#1d1c1b")
        for x in (0.15, 0.45):
            r.fill("#e8402c", r.oval(x, 0.15, 0.10, 0.10))
            r.light(r.oval(x - 0.03, 0.18, 0.035, 0.035), "#ffffff", 0.6)
    else:
        r = p["kennel"] = s.place(56, 52, 1.0, 0.95, name="kennel front")
        oh.planks(r, "#c8503c", 0.13)
        r.fill("#f2ecd8", r.oval(0.5, 0.38, 0.27, 0.27))
        r.fill("#f2ecd8", r.box(0.23, 0.0, 0.77, 0.38))
        r.fill("#1d1612", r.oval(0.5, 0.38, 0.22, 0.22))
        r.fill("#1d1612", r.box(0.28, 0.0, 0.72, 0.38))
        dog(r, 0.5, 0.06, 0.75, "#e8ddc8")
        r.letters("REX", 0.5, 0.72, 0.17, "#f6f0e0", thick=0.22, thin=0.18, serif=False)
    p.update(oh.swatches(s, dict(trim=st["trim"], dark="#1f1e1d", timber="#7a5b3e", ceiling="#e6e0d2", top="#d9d2c0", iron="#2a2c2e", roofcol=st["roof"])))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def outside(k, p, st, far, hits):
    who = st["who"]
    tr = p["trim"].uv()
    p["front"].holed(k, Z1, () if far else [FRONT_DOOR])
    p["back"].holed(k, Z0, () if far else [BACK_DOOR])
    for key, at in (("west", X0), ("east", X1)):
        w = p[key]
        w.flat(k, at, Z0, Z1 if key == "west" else GZ0, 0.0, EAVE)
        w.gable(k, at, EAVE, RIDGE)
    for key, at in (("gfront", GZ1), ("gback", GZ0)):
        p[key].flat(k, at, X1, GX, 0.0, EAVE)
        p[key].gable(k, at, EAVE, GRIDGE)
    p["gside"].flat(k, GX, GZ0, GZ1, 0.0, EAVE)
    k.west(Z1, GZ1, 0.0, EAVE, X1, p["porchwall"].uv())
    oh.gable_roof(k, p["roof"], p["trim"], "x", -0.10, -9.15, 3.35, 4.65, 2.862, 4.96, thick=0.16, far=far, board=0.18)
    oh.gable_roof(k, p["roof"], p["trim"], "z", 5.80, -2.45, 5.88, 3.45, 2.878, 4.66, thick=0.16, far=far, board=0.18)
    # the porch roof, flatter than the house's
    k.quad([(-1.6, 2.84, 5.5), (2.8, 2.84, 5.5), (2.8, 3.11, Z1), (-1.6, 3.11, Z1)], p["roof"].uv(0, 0, 4.4, 1.5))
    k.south(-1.6, 2.8, 2.68, 2.84, 5.5, tr)
    if not far:
        k.quad([(2.8, 2.68, 5.5), (-1.6, 2.68, 5.5), (-1.6, 2.95, Z1), (2.8, 2.95, Z1)], tr)
        k.quad([(-1.6, 2.95, Z1), (-1.6, 2.68, 5.5), (-1.6, 2.84, 5.5), (-1.6, 3.11, Z1)], tr)
    # the chimney
    k.box(-4.475, -3.125, 4.27, 5.82, -0.86, -0.14, p["chimney"].uv(), "NSEW")
    k.box(-4.54, -3.06, 5.82, 5.94, -0.92, -0.08, p["top"].uv(), "SU" if far else "NSEWU")
    # the planter and what grows in it
    side = p["planter"].uv(0, 0, 0.8, 0.84)
    k.box(-4.15, -0.95, 0.0, 0.84, Z1, 4.82, p["planter"].uv(), "SU" if far else "SEWU", uvs={"U": p["soil"].uv(), "E": side, "W": side})
    # the post under the porch roof
    k.box(-1.47, -1.33, FLOOR, 2.70, 5.20, 5.30, p["iron"].uv(), "S" if far else "NSEW")
    if not far:
        for x in (-3.45, -2.55, -1.65):
            k.box(x - 0.26, x + 0.26, 0.82, 1.02 if who == "trains" else 1.14, 4.22, 4.62, p["plant"].uv(), "NSEWU")
    # porch floor, step, patio
    k.up(-1.6, X1, Z1, 5.42, FLOOR, p["concrete"].uv())
    k.south(-1.6, X1, 0.0, FLOOR, 5.42, p["skirt"].uv())
    if not far:
        k.west(Z1, 5.42, 0.0, FLOOR, -1.6, p["skirt"].uv(0, 0, 1.4, 0.45))
        k.box(0.225, 1.975, 0.0, 0.14, 5.42, 5.74, p["concrete"].uv(0, 0, 1.7, 0.4), "SEWU")
        k.box(-3.8, 1.2, 0.0, 0.14, -6.8, Z0, p["concrete"].uv(), "NEWU")
        for way, a, b, at in (("south", X0, -1.6, Z1), ("north", X0, X1, Z0), ("west", Z0, Z1, X0), ("east", GZ0, GZ1, GX), ("south", X1, GX, GZ1)):
            getattr(k, way)(a, b, -0.45, 0.0, at, p["skirt"].uv())
        for (x, w, _, h), z, way in ((FRONT_DOOR, Z1, "south"), (BACK_DOOR, Z0, "north")):
            oh.jambs(k, tr, way, x - w / 2, x + w / 2, FLOOR, h, z, T, sill=p["timber"].uv())

    # what is left outside
    if who == "bees":
        for z0, top in ((3.55, 0.90), (2.55, 0.63), (1.55, 0.90)):
            k.box(8.80, 9.24, 0.0, top, z0, z0 + 0.5, p["hive"].uv(0, 0.9 - top, 0.55, 0.9), "SE" if far else "NSEU", uvs={"U": p["top"].uv()})
            hits.append(((9.02, top / 2, z0 + 0.25), (0.44, top, 0.50)))
        k.box(3.45, 4.00, 0.0, 0.90, GZ1 + 0.01, GZ1 + 0.47, p["hive"].uv(), "SU" if far else "SEWU", uvs={"U": p["top"].uv()})
        hits.append(((3.725, 0.45, GZ1 + 0.24), (0.55, 0.90, 0.46)))
    elif who == "trains":
        x, z = 8.70, 5.55
        k.box(x - 0.07, x + 0.07, 0.0, 2.30, z - 0.07, z + 0.07, p["post"].uv(), "S" if far else "NSEW")
        hits.append(((x, 1.15, z), (0.14, 2.30, 0.14)))
        for i, d in enumerate((1, -1)):                                          # the two boards of the sign, crossed
            a, b = 0.50, 0.34 * d
            zz = z + 0.09 + 0.012 * i
            q = [(x - a, 2.0 - b - 0.11, zz), (x + a, 2.0 + b - 0.11, zz), (x + a, 2.0 + b + 0.11, zz), (x - a, 2.0 - b + 0.11, zz)]
            k.quad(q, p["cross"].uv())
            if not far:
                k.quad([q[1], q[0], q[3], q[2]], p["top"].uv())
        k.south(x - 0.30, x + 0.30, 1.25, 1.55, z + 0.08, p["lamp"].uv())
    else:
        x0, x1, z0, z1 = -7.90, -6.90, 4.15, 5.25
        m = (x0 + x1) / 2
        k.box(x0, x1, 0.0, 0.70, z0, z1, p["kennel"].uv(0, 0, 1.0, 0.70), "SE" if far else "NSEW", uvs={"N": p["dark"].uv()})
        k.quad([(x0, 0.70, z1), (x1, 0.70, z1), (m + 0.01, 0.95, z1), (m - 0.01, 0.95, z1)], p["kennel"].uv(0, 0.70, 1.0, 0.95))
        for d in (-1, 1):
            a, b = (z1 + 0.06, z0) if d > 0 else (z0, z1 + 0.06)
            k.quad([(m + d * 0.60, 0.65, a), (m + d * 0.60, 0.65, b), (m, 0.99, b), (m, 0.99, a)], p["roofcol"].uv())
        hits.append(((m, 0.42, (z0 + z1) / 2), (1.0, 0.84, 1.2)))


def inside(k, p, st, hits):
    k.start_inside()
    y0 = FLOOR + 0.025
    ix0, ix1, iz0, iz1 = X0 + T, X1 - T, Z0 + T, Z1 - T
    head = FLOOR + 2.15
    a, b, day = p["rooma"], p["roomb"], p["day"].uv()
    inner_door = [(0.80, 1.00, 0.0, FLOOR + 2.10)]
    oh.papers(k, a, "north", ix0, ix1, iz1, y0, CEIL, [(1.10, 1.12, 0.0, head)])
    oh.papers(k, b, "south", ix0, ix1, iz0, y0, CEIL, [(-1.30, 1.80, 0.0, head)])
    oh.papers(k, b, "east", iz0, iz1, ix0, y0, CEIL)
    oh.papers(k, a, "west", iz0, iz1, ix1, y0, CEIL, inner_door)
    door = [(0.20, 1.25, 0.0, head)]
    oh.papers(k, a, "east", iz0, iz1, -4.32, y0, CEIL, door)
    oh.papers(k, b, "west", iz0, iz1, -4.48, y0, CEIL, door)
    tm = p["timber"].uv()
    k.north(-4.48, -4.32, y0, head, 0.825, tm)
    k.south(-4.48, -4.32, y0, head, -0.425, tm)
    k.down(-4.48, -4.32, -0.425, 0.825, head, tm)
    oh.jambs(k, tm, "east", 0.30, 1.30, FLOOR, FLOOR + 2.10, X1, T, sill=tm)
    oh.floor(k, p["floor"], ix0, ix1, iz0, iz1, y0, big=3.6)
    oh.floor(k, p["ceiling"], ix0, ix1, iz0, iz1, CEIL, big=12.0, down=True)
    for way, c, w, at, s0, s1 in (("north", -6.45, 1.35, iz1, SILL, HEAD), ("north", -2.55, 2.85, iz1, SILL, HEAD),
                                  ("south", -6.20, 1.20, iz0, SILL, HEAD), ("south", 1.10, 1.25, iz0, SILL + 0.2, HEAD),
                                  ("east", -1.75, 1.15, ix0, SILL + 0.25, HEAD), ("east", 1.75, 1.15, ix0, SILL + 0.25, HEAD)):
        k.plate(way, c - w / 2 - 0.08, c + w / 2 + 0.08, s0 - 0.08, s1 + 0.08, at, day)
    # the kitchen counter (solid already), a table, a sofa, a bed
    cup, top, sofa = p["cupboard"].uv(), p["top"].uv(), p["sofa"].uv()
    k.box(-0.35, 2.05, y0, 1.18, -2.56, -1.84, cup, "NSEW")
    k.box(-0.40, 2.10, 1.18, 1.24, -2.60, -1.80, top, "NSEWU")
    k.box(-3.25, -1.25, 0.94, 1.02, 0.20, 1.30, tm, "NSEWUD", uvs={"U": p["table"].uv()})
    for x in (-3.10, -1.40):
        k.box(x - 0.05, x + 0.05, y0, 0.94, 0.35, 1.15, tm, "NSEW")
    hits.append(((-2.25, 0.65, 0.75), (2.0, 0.76, 1.1)))
    k.box(-3.9, -1.5, y0, 0.70, 2.60, 3.30, sofa, "NEWU")
    k.box(-3.9, -1.5, 0.70, 1.15, 3.10, 3.30, sofa, "NEWU")
    hits.append(((-2.7, 0.60, 2.95), (2.4, 0.66, 0.70)))
    k.box(-8.36, -6.40, y0, 0.80, -3.20, -1.60, sofa, "NSEU")
    hits.append(((-7.38, 0.54, -2.40), (1.96, 0.52, 1.60)))

    # the garage
    g, ceil = p["garage"], p["ceiling"].uv()
    gx1, gz0, gz1 = GX - T, GZ0 + T, 5.22
    oh.papers(k, g, "west", gz0, gz1, gx1, 0.08, EAVE, [(0.5, 1.05, 1.15, 2.15)])
    oh.papers(k, g, "south", X1, gx1, gz0, 0.08, EAVE)
    oh.papers(k, g, "east", gz0, Z1, X1, 0.08, EAVE, inner_door)
    k.east(Z1, gz1, 0.08, EAVE, X1 + T, g.uv(0, 0, 1.2, g.mh))
    k.north(3.375, 8.225, 0.08, 2.33, gz1 + 0.01, p["gdoor"].uv(0, 0, 4.85, 2.25))
    for x0, x1 in ((X1 + T, 3.375), (8.225, gx1)):
        k.north(x0, x1, 0.08, 2.33, gz1 + 0.01, g.uv(0, 0, 0.5, 2.25))
    k.north(X1 + T, gx1, 2.33, EAVE, gz1 + 0.01, g.uv(0, 0, 2.9, 0.62))
    k.plate("south", 4.3, 7.0, 0.25, 2.15, gz0, p["gshelf"].uv())
    k.up(X1, gx1, gz0, gz1, 0.09, p["concrete"].uv())
    k.down(X1, gx1, gz0, gz1, EAVE - 0.005, ceil)
    k.box(7.75, gx1, 0.09, 0.95, 1.4, 3.6, tm, "NSWU", uvs={"U": p["table"].uv()})
    hits.append(((8.155, 0.52, 2.5), (0.81, 0.86, 2.2)))


def indoors(q):
    x, y, z = q
    if 0.0 < y < EAVE and ((X0 + 0.2 < x < X1 - 0.2 and Z0 + 0.2 < z < Z1 - 0.2) or (X1 - 0.02 < x < GX - 0.2 and GZ0 + 0.2 < z < GZ1 - 0.15)):
        return 1.10
    return None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    if not far:
        inside(k, p, st, hits)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_ranch_house", STYLES, paint, model, "The painted ranch house.")
