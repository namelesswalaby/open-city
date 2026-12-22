"""The kit drugstore, painted, two paintings: today's shape and solid (art/kit_drugstore.py).

Run with:  python3 art/build.py kit_drugstore_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

F = 0.08
STOCK = ("#b4533f", "#d8b24a", "#4f7d8c", "#7a9a57", "#e8ddc4", "#8c5f86")


def shelves(r, x0, y0, x1, y1, n):
    r.fill("#c9b896", r.box(x0, y0, x1, y1))
    step = (y1 - y0) / n
    for j in range(n):
        y, x = y0 + j * step + 0.07, x0 + 0.08
        r.shade(r.box(x0, y0 + (j + 1) * step - 0.09, x1, y0 + (j + 1) * step), "#5a4636", 0.6)
        while x < x1 - 0.14:
            w = r.rng.uniform(0.1, 0.34)
            r.fill(STOCK[r.rng.integers(len(STOCK))], r.box(x, y, min(x + w, x1 - 0.05), y + step * r.rng.uniform(0.4, 0.75)))
            x += w + 0.04
        r.fill("#8c6a48", r.box(x0, y0 + j * step, x1, y0 + j * step + 0.07))


def paint(s, st):
    p = {}

    def brick(name, mw, mh, colour, px):
        r = p[name] = ot.block(s, name, mw, mh, px)
        op.brick(r, colour)
        ot.foot(r, 0.25)
        return r

    def window(r, a, w, panes):
        r.fill(st["trim"], r.box(a - w / 2 - 0.14, 3.3, a + w / 2 + 0.14, 3.48))
        ot.glazing(r, a - w / 2, 0.72, a + w / 2, 3.30, panes, "#aeb4b8")

    r = brick("front", 30.0, 5.8, st["brick"], 33)
    for c in (5.9, 24.1):
        r.fill(st["tile"], r.box(c - 5.8, F, c + 5.8, 0.70))
        for i in range(29):
            r.shade(r.box(c - 5.8 + 0.4 * i, F, c - 5.77 + 0.4 * i, 0.70), "#202820", 0.5)
        window(r, c, 9.6, 3)
        for k in range(14):                                                        # what is stood in the window
            x = c - 4.4 + 0.65 * k
            r.fill(STOCK[k % 6], r.box(x, 0.8, x + r.rng.uniform(0.2, 0.4), 0.8 + r.rng.uniform(0.25, 0.75)), 0.8)
    r.fill("#2c2a28", r.box(11.8, 0, 18.2, 3.48))                                # the recessed front: cut away up close, seen far off
    for c in (13.9, 16.1):
        ot.glazing(r, c - 0.55, 0.72, c + 0.55, 3.30, 1, "#aeb4b8")
    r.fill(st["tile"], r.box(0, 3.83, 30, 4.01))
    r.fill("#aeb4b8", r.box(0, 5.31, 30, 5.45))
    r.fill(st["tile"], r.box(3.9, 4.02, 26.1, 5.30))                               # the blank sign: 22 x 1.15
    r.fill(st["sign"], r.box(4.0, 4.075, 26.0, 5.225))
    r.shade(r.box(4.0, 5.1, 26.0, 5.225), "#8a7a68", 0.45)
    r.fill(st["trim"], r.box(0, 5.66, 30, 5.8))
    r = brick("crest", 13.0, 1.16, st["brick"], 33)
    r.fill(st["trim"], r.box(0, 1.0, 13, 1.16))
    for name in ("west", "east"):
        r = brick(name, 21.68, 5.8, st["side"], 30)                                # west: u = z + 11; east: u = 10.68 - z
        u = 5.6 + 11 if name == "west" else 10.68 - 5.6
        window(r, u, 4.2, 2)
        r.fill(st["trim"], r.box(0, 5.66, 21.68, 5.8))
        r.shade(r.box(0, 4.55, 21.68, 4.62), "#4a2a1c", 0.4)
    r = brick("back", 29.36, 5.8, st["side"], 30)                                  # u = (E - T) - x
    u = 14.68 - 10.5
    r.fill(st["trim"], r.box(u - 0.9, 0, u + 0.9, 2.36))
    r.fill(st["trim"], r.box(0, 5.66, 29.36, 5.8))
    r = p["cheek"] = ot.block(s, "vestibule side", 1.3, 3.48, 48)
    r.fill(st["trim"])
    r.fill(st["tile"], r.box(0, 0, 1.3, 0.7))
    ot.glazing(r, 0.08, 0.72, 1.22, 3.30, 1, "#aeb4b8")
    r = p["entry"] = ot.block(s, "entry", 6.4, 3.48, 56)
    op.brick(r, st["brick"])
    for c in (1.15, 5.25):
        window(r, c, 1.5, 1)
    ot.glazing(r, 2.1, 2.53, 4.3, 3.30, 2, "#aeb4b8")
    r.fill("#aeb4b8", r.box(2.02, 0, 4.38, 2.52))
    r = p["soffit"] = ot.block(s, "vestibule ceiling", 6.4, 1.28, 40)
    r.fill("#d8d2c2")
    r.fill("#fff4d0", r.box(2.0, 0.42, 4.4, 0.87))
    p["trim"] = ot.flat(s, "stone", st["trim"], 0.08)
    p["tile"] = ot.flat(s, "tile", st["tile"], 0.08)
    p["roof"] = r = ot.block(s, "roof", 29.3, 19.8, 7)
    r.fill("#494d52")
    r.mottle(2.0, 2.0, 0.12, warm=False)
    p["plant"] = ot.flat(s, "roof plant", "#8b9096", 0.1)
    p["metal"] = ot.flat(s, "metal", "#aeb4b8", 0.08)

    # indoors
    def inner(name, mw):
        r = p[name] = ot.block(s, name, mw, 4.27, 30)
        r.fill(st["plaster"])
        r.mottle(1.2, 0.9, 0.04)
        r.fill(st["tile"], r.box(0, 0, mw, 0.14))
        ot.under(r, 0.5)
        return r
    r = inner("front inside", 29.36)                                               # u = (E - T) - x
    for c in (-9.1, 9.1):
        ot.glazing(r, 14.68 - c - 4.8, 0.64, 14.68 - c + 4.8, 3.22, 3, "#aeb4b8", day=True)
    r.fill(st["plaster"], r.box(11.48, 0, 17.88, 3.5))
    r = inner("back inside", 29.36)                                                # u = x - (W + T)
    u = 10.5 + 14.68
    r.fill(st["tile"], r.box(u - 0.9, 0, u + 0.9, 2.3))
    shelves(r, 1.2, 2.45, 22.0, 3.7, 2)
    for name in ("west inside", "east inside"):
        r = inner(name, 21.36)                                                     # west: u = 10.68 - z; east: u = z + 10.68
        u = 10.68 - 5.6 if name == "west inside" else 5.6 + 10.68
        ot.glazing(r, u - 2.1, 0.64, u + 2.1, 3.22, 2, "#aeb4b8", day=True)
        a = 7.0 if name == "west inside" else 2.0
        shelves(r, a, 0.14, a + 10.0, 2.4, 4)
    r = inner("entry inside", 6.4)
    for c in (1.15, 5.25):
        ot.glazing(r, c - 0.75, 0.64, c + 0.75, 3.22, 1, "#aeb4b8", day=True)
    ot.glazing(r, 2.1, 2.45, 4.3, 3.22, 2, "#aeb4b8", day=True)
    p["floor"] = r = ot.block(s, "shop floor", 29.36, 21.36, 20)                   # u = x - (W + T), v = 10.68 - z
    r.fill(st["floor"])
    r.mottle(0.9, 0.9, 0.06)
    for i in range(1, 49):
        r.shade(r.box(i * 0.6, 0, i * 0.6 + 0.025, 21.36), "#8a7a68", 0.3)
    for i in range(1, 36):
        r.shade(r.box(0, i * 0.6, 29.36, i * 0.6 + 0.025), "#8a7a68", 0.3)
    r.fill(st["aisle"], r.box(14.68 - 1.6, 10.68 - 9.08, 14.68 + 1.6, 10.68 + 6.8), 0.8)
    p["ceiling"] = r = ot.block(s, "ceiling", 29.36, 21.36, 10)
    r.fill("#e8e2d4")
    r.mottle(1.5, 1.5, 0.04)
    for x in (-9.0, 0.0, 9.0):
        for z in (-5.0, 1.5, 6.8):
            u, v = 14.68 + x, 10.68 - z
            r.light(r.box(u - 1.4, v - 0.7, u + 1.4, v + 0.7, 0.3), "#fff0c0", 0.5)
            r.fill("#fff4d0", r.box(u - 1.1, v - 0.3, u + 1.1, v + 0.3))
    for i, name in enumerate(("aisle goods", "aisle goods other")):
        r = p["goods%d" % i] = ot.block(s, name, 9.6, 1.28, 44)
        shelves(r, 0, 0, 9.6, 1.28, 3)
    p["shelf end"] = r = ot.block(s, "aisle end", 0.84, 1.28, 44)
    shelves(r, 0, 0, 0.84, 1.28, 3)
    p["wood"] = r = ot.block(s, "walnut", 4.0, 1.2, 40)
    r.fill("#6b4026")
    r.mottle(0.8, 0.2, 0.1)
    for i in range(4):
        r.raised(0.1 + i, 0.14, 0.9 + i, 0.82, 0.04, sunk=True)
    r = p["counter"] = ot.block(s, "rear counter", 13.6, 1.04, 40)
    r.fill("#6b4026")
    r.mottle(0.8, 0.2, 0.1)
    for i in range(11):
        r.raised(0.1 + 1.23 * i, 0.14, 0.1 + 1.23 * i + 1.1, 0.86, 0.04, sunk=True)
    r = p["cabinet"] = ot.block(s, "medicine cabinet", 4.0, 2.24, 40)
    r.fill("#6b4026")
    for i in range(4):
        shelves(r, 0.1 + i, 0.75, 0.9 + i, 2.14, 3)
        r.raised(0.1 + i, 0.1, 0.9 + i, 0.66, 0.04, sunk=True)
    r = p["header"] = ot.block(s, "counter header", 13.6, 0.8, 30)
    r.fill(st["tile"])
    r.fill(st["sign"], r.box(1.9, 0.12, 11.7, 0.68))
    p["top"] = ot.flat(s, "counter top", st["top"], 0.08)
    p["red"] = ot.flat(s, "stool", st["stool"], 0.1)
    p["door"] = r = ot.block(s, "rear door leaf", 0.74, 2.16, 50)
    op.door(r, 0.03, 0.02, 0.71, 2.12, colour="#424a52", glass=False, lights=False)
    return p


def model(t, p, st, far):
    t.wall("south", 11, -15, 15, 0, 5.8, p["front"], [] if far else [(0.0, 6.4, 0.0, 3.48)])
    t.face("west", -11, 10.68, 0, 5.8, -15, p["west"], whole=True)
    t.face("east", -11, 10.68, 0, 5.8, 15, p["east"], whole=True)
    for x, a0, a1 in ((-15, 10.68, 11), (15, 10.68, 11)):
        t.face("west" if x < 0 else "east", a0, a1, 0, 5.8, x, p["trim"], whole=True)
    for a0, a1 in ((-15, -14.68), (14.68, 15)):
        t.face("north", a0, a1, 0, 5.8, -11, p["trim"], whole=True)
    t.wall("north", -11, -14.68, 14.68, 0, 5.8, p["back"], [] if far else [(10.5, 1.5, 0.0, F + 2.2)])
    ot.parapet(t, p, -15, 15, -11, 11, 4.57, 5.8, 0.32, p["roof"], p["trim"], p["trim"])
    t.face("south", -6.5, 6.5, 5.8, 6.96, 11.02, p["crest"], whole=True, ground=False)
    t.box((0, 6.38, 10.84), (13.0, 1.16, 0.32), p["trim"], sides="NEWU")
    t.box((-5, 5.0, -3.5), (2.2, 0.85, 1.8), p["plant"])
    if far:
        return
    # the vestibule
    t.flat_up(-3.3, 3.3, 9.4, 11, F, p["tile"], whole=True)
    t.flat_up(-3.2, 3.2, 9.4, 11, 3.48, p["soffit"], down=True, whole=True)
    t.face("east", 9.4, 10.68, F, 3.48, -3.1, p["cheek"], whole=True)
    t.face("west", 9.4, 10.68, F, 3.48, 3.1, p["cheek"], whole=True)
    for x in (-3.2, 3.2):                                                          # the front wall's edge
        t.face("east" if x < 0 else "west", 10.68, 11, 0, 3.48, x, p["trim"], whole=True)
    t.wall("south", 9.4, -3.2, 3.2, F, 3.48, p["entry"], [(0.0, 2.2, 0.0, F + 2.35)], Y0=0)
    for way, x in (("east", -1.1), ("west", 1.1)):
        t.face(way, 9.08, 9.4, F, F + 2.35, x, p["metal"], whole=True)
    t.flat_up(-1.1, 1.1, 9.08, 9.4, F + 2.35, p["metal"], down=True, whole=True)
    for way, x in (("east", 9.75), ("west", 11.25)):
        t.face(way, -11, -10.68, F, F + 2.2, x, p["tile"], whole=True)
    t.flat_up(9.75, 11.25, -11, -10.68, F + 2.2, p["tile"], down=True, whole=True)

    t.inside()
    t.flat_up(-14.68, 14.68, -10.68, 10.68, F + 0.02, p["floor"], whole=True)
    t.flat_up(-14.68, 14.68, -10.68, 9.08, 4.35, p["ceiling"], down=True, whole=True)
    for a0, a1 in ((-14.68, -3.2), (3.2, 14.68)):                                  # over the two show windows
        t.flat_up(a0, a1, 9.08, 10.68, 4.35, p["trim"], down=True, whole=True)
    t.wall("north", 10.68, -14.68, 14.68, F, 4.35, p["front inside"], [(0.0, 6.4, 0.0, 3.48)], Y0=F)
    t.face("west", 9.4, 10.68, F, 3.48, -3.3, p["cheek"], whole=True)
    t.face("east", 9.4, 10.68, F, 3.48, 3.3, p["cheek"], whole=True)
    t.wall("north", 9.08, -3.2, 3.2, F, 4.35, p["entry inside"], [(0.0, 2.2, 0.0, F + 2.35)], Y0=F)
    t.wall("south", -10.68, -14.68, 14.68, F, 4.35, p["back inside"], [(10.5, 1.5, 0.0, F + 2.2)], Y0=F)
    t.face("east", -10.68, 10.68, F, 4.35, -14.68, p["west inside"], whole=True)
    t.face("west", -10.68, 10.68, F, 4.35, 14.68, p["east inside"], whole=True)
    for x in (-1.05, 1.05):
        for way in ("east", "west"):
            t.face(way, 8.12, 9.04, F, F + 2.3, x, p["metal"], whole=True)
    for x in (9.79, 11.21):
        for way in ("east", "west"):
            t.face(way, -10.97, -10.23, F, F + 2.16, x, p["door"], whole=True)
    for i, x in enumerate((-11.4, -7.8, -4.2, 3.8, 7.4)):
        g = p["goods%d" % (i % 2)]
        t.box((x, F + 0.64, 0.8), (0.84, 1.28, 9.6), p["shelf end"], per={"E": g, "W": g, "U": p["wood"]})
    t.box((12.4, F + 0.48, 1.8), (0.9, 0.96, 6.2), p["wood"], sides="SNEW")
    t.box((12.35, F + 0.98, 1.8), (1.06, 0.08, 6.36), p["top"])
    for k in range(5):
        z = -0.6 + 1.2 * k
        for way in ("south", "north"):
            t.face(way, 11.41, 11.49, F, F + 0.66, z, p["metal"], whole=True)
        t.box((11.45, F + 0.70, z), (0.36, 0.10, 0.36), p["red"])
    t.box((-1.5, F + 0.52, -7.2), (13.6, 1.04, 0.92), p["wood"], sides="SNEW", per={"S": p["counter"]})
    t.box((-1.5, F + 1.06, -7.2), (13.8, 0.08, 1.06), p["top"])
    t.box((-1.5, 3.45, -7.2), (13.6, 0.8, 0.24), p["header"], sides="SNEWD")
    for x in (-6.0, -1.5, 3.0):
        t.box((x, F + 1.12, -10.15), (4.0, 2.24, 0.52), p["cabinet"], sides="SEWU", per={"U": p["wood"]})


ot.build(__file__, "kit_drugstore",
         {"": {"seed": 53, "brick": "#c0814a", "side": "#a56c42", "tile": "#355847", "trim": "#dcd3c0", "sign": "#ece6d6", "plaster": "#e8e0cc",
               "floor": "#cfc3ab", "aisle": "#a9b89c", "top": "#d8d1c5", "stool": "#a8322c"},
          "_b": {"seed": 54, "brick": "#96503c", "side": "#80483a", "tile": "#2f445c", "trim": "#d5d0c4", "sign": "#e2e6e8", "plaster": "#dfe0d8",
                 "floor": "#bfc4c0", "aisle": "#8a9db0", "top": "#c9ced2", "stool": "#2f5a86"}},
         paint, model, "A mid-century drugstore, painted: show windows, a recessed front, five low aisles, the fountain counter and the rear counter.")
