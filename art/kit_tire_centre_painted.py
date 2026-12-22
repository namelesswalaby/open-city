"""The kit tyre centre, painted: today's shape and solid (art/kit_tire_centre.py).

Run with:  python3 art/build.py kit_tire_centre_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

F = 0.04
SLATE, CLAD, GOLD, STEEL, RED = "#3f5670", "#dfe2e2", "#d9a928", "#8b9096", "#a8452c"
BAYS = (-1.7, 4.1, 9.9)


def cladding(r, colour, ribs=0.45):
    r.fill(colour)
    r.mottle(1.4, 1.0, 0.05, warm=False)
    x = 0.2
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.04, r.mh), "#3a3430", 0.3)
        r.light(r.box(x + 0.04, 0, x + 0.09, r.mh), alpha=0.12)
        x += ribs
    ot.foot(r, 0.4)


def tyre(r, x, y, rx, ry):
    r.fill("#1d1c1b", r.oval(x, y, rx, ry))
    r.fill("#34322f", r.oval(x, y, rx * 0.7, ry * 0.7))
    r.fill("#9aa0a5", r.oval(x, y, rx * 0.42, ry * 0.42))
    r.fill("#4a4e52", r.oval(x, y, rx * 0.14, ry * 0.14))


def rack(r, n):
    r.fill("#5a5550", r.box(0, 0, r.mw, r.mh))
    step = r.mw / n
    for i in range(n):
        for y in (0.48, 1.32):
            tyre(r, (i + 0.5) * step, y, min(0.3, step * 0.46), 0.33)
    for y in (0.08, 0.90, 1.72):
        r.fill("#c0562c", r.box(0, y, r.mw, y + 0.08))


def sign(r, x0, y0, x1, y1):
    r.fill("#2a3848", r.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08))
    r.fill("#ebe5d8", r.box(x0, y0, x1, y1))
    r.shade(r.box(x0, y1 - 0.12, x1, y1), "#8a7a68", 0.45)


def paint(s, st):
    p = {}
    r = p["office"] = ot.block(s, "office front", 7.92, 4.6, 48)                    # x from -12.72
    cladding(r, SLATE)
    for c in (1.32, 6.32):
        ot.glazing(r, c - 1.1, 0.45, c + 1.1, 3.20, 2, "#c9ced2")
    ot.glazing(r, 2.82, F + 2.52, 4.82, 3.20, 2, "#c9ced2")
    r.fill("#c9ced2", r.box(2.72, 0, 4.92, F + 2.50))
    ot.under(r, 0.65, 1.2)
    r = p["fascia"] = ot.block(s, "office fascia", 8.2, 1.6, 48)                    # y from 4.6
    cladding(r, SLATE)
    r.fill(GOLD, r.box(0, 0.05, 8.2, 0.31))
    sign(r, 0.5, 0.43, 7.7, 1.33)
    r = p["shop"] = ot.block(s, "shop front", 17.8, 5.4, 40)                        # x from -4.8
    cladding(r, CLAD)
    for b in BAYS:
        u = b + 4.8
        r.fill(STEEL, r.box(u - 2.22, 0, u + 2.22, 3.74))
        r.fill("#2c2a28", r.box(u - 2.1, 0, u + 2.1, 3.60))                          # cut away up close, seen far off
    r.fill(GOLD, r.box(0, 3.91, 17.8, 4.13))
    sign(r, 8.9 - 7.25, 4.255, 8.9 + 7.25, 5.105)
    r.fill(SLATE, r.box(0, 5.22, 17.8, 5.4))
    r = p["west"] = ot.block(s, "west wall", 18.6, 6.2, 34)                         # u = z + 10
    cladding(r, SLATE)
    for z, y0, w in ((5.0, 0.45, 3.0), (1.0, 0.45, 3.0), (-5.5, 2.20, 2.8)):
        ot.glazing(r, z + 10 - w / 2, y0, z + 10 + w / 2, 3.20, 2, "#c9ced2")
    r.fill(GOLD, r.box(0, 4.65, 18.6, 4.91))
    r = p["north slate"] = ot.block(s, "office back", 8.2, 6.2, 34)                 # u = SPLIT - x
    cladding(r, SLATE)
    r = p["north clad"] = ot.block(s, "shop back", 17.8, 5.4, 34)                   # u = 13 - x
    cladding(r, CLAD)
    r.fill(STEEL, r.box(8.9 - 2.22, 0, 8.9 + 2.22, 3.74))
    r.fill("#2c2a28", r.box(8.9 - 2.1, 0, 8.9 + 2.1, 3.60))
    r = p["east"] = ot.block(s, "east wall", 20.0, 5.4, 32)                          # u = 10 - z
    cladding(r, CLAD)
    for z in (4.5, -3.5):
        ot.glazing(r, 10 - z - 1.8, 2.65, 10 - z + 1.8, 3.75, 3, STEEL)
    r.fill(SLATE, r.box(0, 5.22, 20, 5.4))
    r = p["step"] = ot.block(s, "roof step", 19.44, 1.3, 20)
    cladding(r, SLATE)
    p["slate"] = ot.flat(s, "slate", SLATE, 0.08)
    p["clad"] = ot.flat(s, "clad", "#c4c8c9", 0.06)
    p["steel"] = ot.flat(s, "steel", STEEL, 0.1)
    p["roof"] = r = ot.block(s, "roof", 17.5, 19.4, 10)
    r.fill("#55585c")
    r.mottle(2.0, 2.0, 0.1, warm=False)
    r = p["drum"] = ot.block(s, "rolled door", 4.2, 0.6, 48)
    r.fill("#424a52")
    for y in (0.1, 0.24, 0.38, 0.52):
        r.light(r.box(0, y, 4.2, y + 0.04), alpha=0.22)
    r = p["door"] = ot.block(s, "door leaf", 0.96, 2.32, 48)
    op.door(r, 0.04, 0.02, 0.92, 2.28, colour="#3e464e", lights=False)

    # indoors
    def room(name, mw, base, dado):
        r = p[name] = ot.block(s, name, mw, 4.6, 30)
        r.fill(base)
        r.mottle(1.2, 0.9, 0.05)
        r.fill(dado, r.box(0, 0, mw, 1.1))
        ot.under(r, 0.5)
        return r
    r = room("office front inside", 7.8, "#e6e2d6", SLATE)                          # u = -4.92 - x
    for x in (-11.4, -6.4):
        ot.glazing(r, -4.92 - x - 1.1, 0.41, -4.92 - x + 1.1, 3.16, 2, "#c9ced2", day=True)
    ot.glazing(r, 2.98, 2.48, 4.98, 3.16, 2, "#c9ced2", day=True)
    r = room("office west", 18.04, "#e6e2d6", SLATE)                                # u = 8.32 - z
    for z, y0, w in ((5.0, 0.41, 3.0), (1.0, 0.41, 3.0), (-5.5, 2.16, 2.8)):
        ot.glazing(r, 8.32 - z - w / 2, y0, 8.32 - z + w / 2, 3.16, 2, "#c9ced2", day=True)
    r = room("office back", 7.8, "#e6e2d6", SLATE)
    r = room("office side", 18.04, "#e6e2d6", SLATE)                                # the dividing wall, from the lounge: u = z + 9.72
    ot.glazing(r, 4.2 + 9.72 - 2.0, 1.01, 4.2 + 9.72 + 2.0, 2.51, 3, "#c9ced2", lit=False, day=True)
    for i, c in enumerate((2.0, 5.0)):
        r.fill("#c9ced2", r.box(c - 0.8, 2.0, c + 0.8, 3.1))
        tyre(r, c, 2.55, 0.42, 0.42)
    r = room("shop side", 19.44, "#cfd2d2", "#7d8288")                              # the dividing wall, from the bays: u = 9.72 - z
    ot.glazing(r, 9.72 - 4.2 - 2.0, 1.01, 9.72 - 4.2 + 2.0, 2.51, 3, STEEL, lit=False)
    for i in range(3):
        r.fill(RED, r.box(13.6 + 1.3 * i, 0, 14.6 + 1.3 * i, 1.4))
        for j in range(4):
            r.fill("#c9ced2", r.box(13.75 + 1.3 * i, 0.2 + 0.3 * j, 14.45 + 1.3 * i, 0.26 + 0.3 * j))
    r = room("shop wall", 19.44, "#cfd2d2", "#7d8288")
    for c in (3.0, 9.0, 15.0):
        for k in range(5):
            r.fill("#3a3634", r.box(c + 0.3 * k, 1.5, c + 0.3 * k + 0.08, 2.6 - 0.12 * k))
    r = room("shop east", 19.44, "#cfd2d2", "#7d8288")                              # u = z + 9.72
    for z in (4.5, -3.5):
        ot.glazing(r, z + 9.72 - 1.8, 2.61, z + 9.72 + 1.8, 3.71, 3, STEEL, day=True)
    p["tile"] = r = ot.block(s, "lounge floor", 7.8, 18.04, 24)
    r.fill("#c9c2b2")
    r.mottle(0.8, 0.8, 0.06)
    for i in range(1, 13):
        r.shade(r.box(i * 0.6, 0, i * 0.6 + 0.03, 18.04), "#8a7a68", 0.35)
    for i in range(1, 31):
        r.shade(r.box(0, i * 0.6, 7.8, i * 0.6 + 0.03), "#8a7a68", 0.35)
    p["concrete"] = r = ot.block(s, "shop floor", 17.4, 19.44, 20)                  # u = x + 4.68, v = 9.72 - z
    r.fill("#8f8d88")
    r.mottle(1.4, 1.4, 0.1)
    for b in BAYS:
        u = b + 4.68
        for d in (-2.1, 2.05):
            r.fill(GOLD, r.box(u + d, 0.5, u + d + 0.08, 17.5), 0.8)
        for k in range(3):
            r.shade(r.oval(u + r.rng.uniform(-1.2, 1.2), r.rng.uniform(5, 12), 0.7, 0.45, 0.8), "#4a4038", 0.6)
    for name, mw, mh in (("office ceiling", 7.8, 18.04), ("shop ceiling", 17.4, 19.44)):
        r = p[name] = ot.block(s, name, mw, mh, 12)
        r.fill("#d8d8d0")
        for i in range(1, int(mw / 1.2) + 1):
            r.shade(r.box(i * 1.2, 0, i * 1.2 + 0.08, mh), "#8a8a80", 0.3)
    for u, w in ((3.82, 1),):
        for v in (8.32 - 4.5, 8.32 + 3.5):
            p["office ceiling"].fill("#eef6ff", p["office ceiling"].box(u - 1.3, v - 0.25, u + 1.3, v + 0.25))
    for b in BAYS:
        for z in (4.5, -3.5):
            p["shop ceiling"].fill("#eef6ff", p["shop ceiling"].box(b + 4.68 - 1.3, 9.72 - z - 0.25, b + 4.68 + 1.3, 9.72 - z + 0.25))
    r = p["counter"] = ot.block(s, "counter", 4.6, 1.04, 48)
    r.fill(SLATE)
    r.mottle(0.8, 0.2, 0.08)
    r.fill(GOLD, r.box(0, 0.72, 4.6, 0.86))
    for i in range(1, 4):
        r.shade(r.box(i * 1.15, 0.05, i * 1.15 + 0.03, 0.7), "#101820", 0.6)
    p["top"] = ot.flat(s, "counter top", "#d8d1c5", 0.08)
    r = p["show tyre"] = ot.block(s, "tyre on show", 1.15, 0.84, 56)
    r.fill("#26241f")
    tyre(r, 0.575, 0.42, 0.42, 0.42)
    p["rubber"] = r = ot.flat(s, "rubber", "#242220", 0.15)
    p["chair"] = ot.flat(s, "chair", "#a8452c", 0.1)
    r = p["rack"] = ot.block(s, "tyre rack", 3.8, 1.8, 48)
    rack(r, 7)
    r = p["rack small"] = ot.block(s, "tyre rack small", 2.4, 1.8, 48)
    rack(r, 4)
    r = p["lift"] = ot.block(s, "lift post", 0.3, 3.7, 40)
    r.fill(RED)
    r.mottle(0.2, 0.5, 0.1)
    r.fill("#c9ced2", r.box(0.11, 0, 0.19, 3.7))
    r.fill("#2c2a28", r.box(0.02, 0.9, 0.28, 1.15))
    p["red"] = ot.flat(s, "lift", RED, 0.1)
    r = p["bench"] = ot.block(s, "work bench", 6.2, 0.92, 40)
    r.fill("#6a7076")
    for i in range(6):
        r.raised(0.08 + i, 0.08, 0.98 + i, 0.78, 0.04, sunk=True)
        r.fill("#2c2e30", r.box(0.35 + i, 0.6, 0.7 + i, 0.66))
    return p


def model(t, p, st, far):
    t.wall("south", 8.6, -12.72, -4.8, 0, 4.6, p["office"], [] if far else [(-8.9, 2.0, 0.0, F + 2.4)], Y0=0)
    t.face("south", -13, -4.8, 4.6, 6.2, 10.0, p["fascia"], whole=True, ground=False)
    t.flat_up(-13, -4.8, 8.6, 10.0, 6.2, p["slate"], whole=True)
    for way, x in (("west", -13.0), ("east", -4.8)):
        t.face(way, 8.6, 10.0, 4.6, 6.2, x, p["slate"], whole=True, ground=False)
    t.box((-12.7, (F + 4.6) / 2, 9.7), (0.6, 4.56, 0.6), p["slate"], sides="SNEW")
    t.face("west", -10, 8.6, 0, 6.2, -13.0, p["west"], whole=True)
    t.wall("north", -10, -13, -4.8, 0, 6.2, p["north slate"], [] if far else [(-8.9, 1.4, 0.0, F + 2.25)], Y0=0)
    t.wall("south", 10, -4.8, 13, 0, 5.4, p["shop"], [] if far else [(b, 4.2, 0.0, F + 3.6) for b in BAYS], Y0=0)
    t.wall("north", -10, -4.8, 13, 0, 5.4, p["north clad"], [] if far else [(4.1, 4.2, 0.0, F + 3.6)], Y0=0)
    t.face("east", -10, 10, 0, 5.4, 13.0, p["east"], whole=True)
    ot.parapet(t, p, -13, -4.68, -10, 8.6, 4.9, 6.2, 0.28, p["roof"], p["slate"], p["clad"])
    ot.parapet(t, p, -4.68, 13, -10, 10, 4.9, 5.4, 0.28, p["roof"], p["clad"], p["slate"])
    t.face("east", -9.72, 9.72, 4.9, 6.2, -4.68, p["step"], whole=True, ground=False)
    for way, z in (("south", 9.72), ("north", -10.0)):
        t.face(way, -4.8, -4.68, 5.4, 6.2, z, p["slate"], whole=True, ground=False)
    if far:
        return
    # the doorways' sides and heads
    for x, w, head, z0, z1 in ((-8.9, 2.0, 2.4, 8.32, 8.6), (-8.9, 1.4, 2.25, -10.0, -9.72), (4.1, 4.2, 3.6, -10.0, -9.72)) + tuple((b, 4.2, 3.6, 9.72, 10.0) for b in BAYS):
        t.face("east", z0, z1, F, F + head, x - w / 2, p["steel"], whole=True)
        t.face("west", z0, z1, F, F + head, x + w / 2, p["steel"], whole=True)
        t.flat_up(x - w / 2, x + w / 2, z0, z1, F + head, p["steel"], down=True, whole=True)
        t.flat_up(x - w / 2, x + w / 2, z0, z1, F, p["steel"], whole=True)
    t.flat_up(-13, -4.8, 8.6, 10.0, F, p["clad"], whole=True)
    t.flat_up(-13, -4.8, 8.6, 10.0, 4.6, p["clad"], down=True, whole=True)

    t.inside()
    t.flat_up(-12.72, -4.92, -9.72, 8.32, F + 0.02, p["tile"], whole=True)
    t.flat_up(-12.72, -4.92, -9.72, 8.32, 4.6, p["office ceiling"], down=True, whole=True)
    t.wall("north", 8.32, -12.72, -4.92, F, 4.6, p["office front inside"], [(-8.9, 2.0, 0.0, F + 2.4)], Y0=F)
    t.face("east", -9.72, 8.32, F, 4.6, -12.72, p["office west"], whole=True)
    t.wall("south", -9.72, -12.72, -4.92, F, 4.6, p["office back"], [(-8.9, 1.4, 0.0, F + 2.25)], Y0=F)
    door = [(-2.4, 1.5, 0.0, F + 2.3)]
    t.wall("west", -4.92, -9.72, 8.32, F, 4.6, p["office side"], door, Y0=F)
    t.flat_up(-4.68, 12.72, -9.72, 9.72, F + 0.02, p["concrete"], whole=True)
    t.flat_up(-4.68, 12.72, -9.72, 9.72, 4.6, p["shop ceiling"], down=True, whole=True)
    t.wall("east", -4.68, -9.72, 9.72, F, 4.6, p["shop side"], door, Y0=F)
    t.wall("north", 9.72, -4.68, 12.72, F, 4.6, p["shop wall"], [(b, 4.2, 0.0, F + 3.6) for b in BAYS], Y0=F)
    t.wall("south", -9.72, -4.68, 12.72, F, 4.6, p["shop wall"], [(4.1, 4.2, 0.0, F + 3.6)], Y0=F)
    t.face("west", -9.72, 9.72, F, 4.6, 12.72, p["shop east"], whole=True)
    # the passage through the dividing wall
    t.face("south", -4.92, -4.68, F, F + 2.3, -3.15, p["steel"], whole=True)
    t.face("north", -4.92, -4.68, F, F + 2.3, -1.65, p["steel"], whole=True)
    t.flat_up(-4.92, -4.68, -3.15, -1.65, F + 2.3, p["steel"], down=True, whole=True)
    t.flat_up(-4.92, -4.68, -3.15, -1.65, F + 0.02, p["steel"], whole=True)

    for way, x in (("east", -9.84), ("west", -7.96)):                               # the front doors, swung in
        for side in ("east", "west"):
            t.face(side, 7.42, 8.30, F, F + 2.34, x, p["door"], whole=True)
    for side in ("east", "west"):
        t.face(side, -9.70, -8.74, F, F + 2.19, -9.54, p["door"], whole=True)
    for b in BAYS:
        t.box((b, F + 3.42, 9.56), (4.2, 0.34, 0.26), p["drum"], sides="NSD")
    t.box((-7.6, F + 0.52, -0.2), (4.6, 1.04, 0.8), p["counter"], sides="SNEW", per={"E": p["slate"], "W": p["slate"]})
    t.box((-7.6, F + 1.07, -0.2), (4.72, 0.06, 0.92), p["top"])
    for z in (5.8, 4.2):
        t.box((-12.1, F + 0.42, z), (0.72, 0.84, 1.15), p["rubber"], per={"E": p["show tyre"]})
    for z in (2.2, 1.0):
        t.box((-11.95, F + 0.42, z), (0.76, 0.84, 0.78), p["chair"])
    t.box((-11.3, F + 0.9, -6.2), (2.4, 1.8, 0.72), p["steel"], per={"S": p["rack small"], "N": p["rack small"]})
    for b in BAYS:
        for s in (-1, 1):
            t.box((b + s * 2.4, F + 1.85, 1.8), (0.26, 3.7, 0.30), p["lift"], sides="SNEW")
            x = b + s * 2.25
            t.flat_up(x - 0.17, x + 0.17, 1.45, 2.15, F + 0.29, p["steel"], whole=True)
        t.box((b, F + 3.66, 1.8), (5.02, 0.16, 0.22), p["red"], sides="SNUD")
    for x in (-1.7, 9.9):
        t.box((x, F + 0.9, -9.15), (3.8, 1.8, 0.72), p["steel"], per={"S": p["rack"]})
    t.box((12.35, F + 0.46, -2.5), (0.62, 0.92, 6.2), p["steel"], per={"W": p["bench"]})


ot.build(__file__, "kit_tire_centre", {"": {"seed": 56}}, paint, model,
         "A tyre centre, painted: the customer lounge with its counter, three open service bays with lifts and racks, the rear drive-through.")
