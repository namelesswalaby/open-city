"""The police garage, painted: two bays of the motor pool, their roller doors up, the night shift's gear along the walls.

Run with:  python3 art/build.py police_garage_painted
Today's size, openings and solid shape (the garage in art/police_station.py), on art/lib/oc_trade.py. That script builds
as it is read, so its solid boxes are said again here. Block, the bench, tools and oil are paint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

T, GX, GH, GZ = 0.25, 14.0, 4.6, 12.0
BAYS = [(-3.2, 4.4, 0.0, 3.4), (3.2, 4.4, 0.0, 3.4)]
DOOR = (-3.0, 1.2, 0.0, 2.1)                                     # the door into booking, west
STRIP = (0.0, 5.0, 2.6, 3.6)                                     # the high window, east
IX, IZ = GX / 2 - T, GZ / 2 - T


def walls():
    """The solid boxes, as Build.wall cuts them."""
    out = []
    for along, at, a, b, gaps in (("x", GZ / 2 - T / 2, -7.0, 7.0, BAYS), ("x", -GZ / 2 + T / 2, -7.0, 7.0, []),
                                  ("z", -GX / 2 + T / 2, -IZ, IZ, [DOOR]), ("z", GX / 2 - T / 2, -IZ, IZ, [STRIP])):
        cursor, pieces = a, []
        for mid, width, sill, head in gaps:
            left, right = mid - width / 2, mid + width / 2
            if left > cursor:
                pieces.append((cursor, left, 0.0, GH))
            if head < GH:
                pieces.append((left, right, head, GH))
            if sill > 0.0:
                pieces.append((left, right, 0.0, sill))
            cursor = right
        if cursor < b:
            pieces.append((cursor, b, 0.0, GH))
        for p0, p1, y0, y1 in pieces:
            k0, k1 = at - T / 2, at + T / 2
            out.append((p0, p1, y0, y1, k0, k1) if along == "x" else (k0, k1, y0, y1, p0, p1))
    out.append((-7.2, 7.2, GH, GH + 0.3, -6.2, 6.2))             # the roof
    out.append((-6.9, 6.9, GH + 0.295, GH + 0.345, -5.9, 5.9))   # the tar on it, 4.5 cm proud: the plain garage's second roof box (Iteration 1073)
    return out


sys.modules["its own walls"] = sh.own_solid("police_garage_painted", walls())


def paint(s, st):
    p = {}

    def block(name, mw, px=48):
        r = ot.block(s, name, mw, GH, px)
        op.brick(r, "#8a7a6c", course=0.2, length=0.5, lively=0.35)
        r.mottle(1.6, 1.2, 0.14)
        ot.foot(r, 0.5)
        r.fill("#2a3a6a", r.box(0, 3.72, mw, 3.98), 0.9)          # the department's blue band
        r.fill("#d8d4c6", r.box(0, 3.98, mw, 4.04), 0.8)
        ot.under(r, 0.5, 0.45)
        return r

    p["front"] = r = block("front", GX)
    for mid, w, _, head in BAYS:                                  # door tracks and the striped posts beside each bay
        for x in (mid - w / 2 + 7.0 - 0.1, mid + w / 2 + 7.0 + 0.1):
            r.fill("#d8b020", r.box(x - 0.1, 0.0, x + 0.1, 1.15))
            for k in range(4):
                r.fill("#1c1c1e", r.line(x - 0.09, 0.08 + 0.3 * k, x + 0.09, 0.24 + 0.3 * k, 0.09))
            r.fill("#5a5e62", r.box(x - 0.05, 1.15, x + 0.05, head))
    r.fill("#2a2c30", r.box(6.85, 1.35, 7.15, 1.8))               # a keypad between the bays
    r.fill("#9ab0a0", r.box(6.9, 1.62, 7.1, 1.74))
    p["farfront"] = r = block("front from far", GX, 20)
    for mid, w, _, head in BAYS:
        r.fill("#1e1d1c", r.box(mid + 7.0 - w / 2, 0, mid + 7.0 + w / 2, head))
        r.fill("#8a9094", r.box(mid + 7.0 - w / 2 - 0.15, head - 0.05, mid + 7.0 + w / 2 + 0.15, head + 0.35))
    p["back"] = r = block("back", GX, 36)
    r.fill("#5a6066", r.box(2.0, 2.6, 3.2, 3.3))                  # an extractor and its black streak
    for k in range(5):
        r.fill("#2a2e32", r.box(2.06, 2.68 + 0.12 * k, 3.14, 2.73 + 0.12 * k))
    r.drip(2.6, 2.6, 2.2, 0.5, "#241e18", 0.6)
    r.fill("#5a4a40", r.box(11.0, 0.0, 11.14, 4.6))               # a downpipe
    p["west"] = r = block("west", GZ, 44)
    r.fill("#c9c2b0", r.box(8.3, 2.1, 9.7, 2.3))                  # the booking door's lintel
    r.fill("#d8d4c6", r.box(9.85, 1.4, 10.35, 1.95))              # a blank notice by it
    r.shade(r.oval(10.4, 0.1, 0.6, 0.25, 0.8), "#2a1c10", 0.5)    # where the smokers stand
    p["east"] = r = block("east", GZ, 44)
    r.fill("#c9c2b0", r.box(3.3, 2.45, 8.7, 2.6))
    r.fill("#c9c2b0", r.box(3.3, 3.6, 8.7, 3.72))
    r.fill("#4a6a3a", r.oval(1.2, 0.2, 1.1, 0.4, 0.8), 0.45)
    p["glass"] = r = ot.block(s, "strip window", 5.0, 1.0, 56)
    ot.glazing(r, 0.08, 0.08, 4.92, 0.92, panes=5)
    p["footing"] = yd.plain(s, "footing", "#5a3b30", 0.25, (14.0, 1.5), 24)
    p["trim"] = r = yd.plain(s, "roof edge", "#c9c2b0", 0.12, (14.4, 0.3), 40)
    for x in (1.7, 5.9, 11.2):
        r.drip(x, 0.3, 0.3, 0.22, "#5a4636", 0.6)
    p["roof"] = r = ot.block(s, "tar roof", 13.8, 11.8, 22)
    op.tar(r)
    r.fill("#8a8f92", r.box(9.5, 7.0, 11.0, 8.2))                 # a patched hatch
    p["metal"] = r = ot.block(s, "roller door", 4.7, 0.36, 64)
    r.fill("#9a9a9a")
    for k in range(5):
        r.shade(r.box(0, 0.05 + 0.07 * k, 4.7, 0.07 + 0.07 * k), "#3a3a40", 0.55)
    r.mottle(0.5, 0.1, 0.18)
    r.fill("#8a5a30", r.oval(3.9, 0.06, 0.5, 0.08, 0.8), 0.55)
    p["dark"] = yd.plain(s, "door's foot", "#3a3a40", 0.2, (4.4, 0.14), 24)
    p["plate"] = r = ot.block(s, "bay plate, blank", 1.2, 0.5, 64)
    r.fill("#2a4fb0")
    r.fill("#e6e6e1", r.box(0.08, 0.08, 1.12, 0.42))
    r.fill("#2a4fb0", r.box(0.12, 0.12, 1.08, 0.38))
    r.mottle(0.3, 0.2, 0.14)
    p["ceil"] = r = ot.block(s, "garage ceiling", 13.5, 11.5, 22)
    r.fill("#a8a498")
    r.mottle(2.0, 2.0, 0.16)
    for x in (2.2, 6.75, 11.3):
        r.shade(r.box(x, 0, x + 0.25, 11.5), "#4a463e", 0.5)
    r.shade(r.oval(3.4, 3.0, 1.6, 1.4, 0.9), "#2a241e", 0.3)      # exhaust
    p["floor"] = r = ot.block(s, "garage floor", 13.5, 11.5, 36)
    r.fill("#5c584f")
    r.mottle(2.0, 2.0, 0.18)
    r.mottle(0.12, 0.12, 0.08)
    for x in (3.55, 9.95):                                       # a parking bay: lines, tire marks, the drip
        for d in (-1.75, 1.75):
            r.fill("#d8b830", r.box(x + d - 0.05, 2.0, x + d + 0.05, 9.6), 0.8)
        for d in (-0.8, 0.8):
            r.shade(r.line(x + d, 0.0, x + d * 1.1, 8.0, 0.3, 0.2), "#1c1a16", 0.3)
        r.shade(r.oval(x + 0.1, 6.3, 0.55, 0.75, 0.7), "#14110c", 0.55)
    r.fill("#2a2a2a", r.oval(6.75, 6.0, 0.25, 0.25))              # the drain
    p["lamp"] = r = ot.block(s, "strip lamp", 1.3, 0.34, 48)
    r.fill("#e6e6e1")
    r.fill("#fff6d8", r.box(0.08, 0.06, 1.22, 0.28))
    op.glows(r, 0.08, 0.06, 1.22, 0.28)

    def inner(name, mw, px=44):
        r = ot.block(s, name, mw, GH, px)
        op.brick(r, "#9aa0a4", course=0.2, length=0.5, lively=0.15)
        r.mottle(1.6, 1.0, 0.12)
        r.fill("#2a3a6a", r.box(0, 0, mw, 1.1), 0.55)
        ot.foot(r, 0.4)
        ot.under(r, 0.4, 0.5)
        return r

    def tires(r, x, n):
        for k in range(n):
            y = 0.02 + 0.27 * k
            r.fill("#17171a", r.box(x, y, x + 0.75, y + 0.25, 0.05))
            r.fill("#3a3a40", r.box(x + 0.06, y + 0.1, x + 0.69, y + 0.14))

    p["in_back"] = r = inner("inside, back", 13.5)
    r.fill("#7a5a3a", r.box(1.2, 0.92, 5.0, 1.05))                # the bench, its vise and legs
    for x in (1.3, 3.1, 4.85):
        r.fill("#3a3e42", r.box(x, 0, x + 0.09, 0.92))
    r.fill("#8a3a2a", r.box(1.5, 0.3, 2.8, 0.75))
    r.fill("#54585c", r.box(4.2, 1.05, 4.6, 1.3))
    r.fill("#a8855a", r.box(1.4, 1.5, 4.7, 2.8))                  # the tool board
    for k in range(9):
        x = 1.6 + 0.34 * k
        r.fill("#2c3034", r.line(x, 1.7 + 0.1 * (k % 3), x + 0.05, 2.45, 0.06))
        r.fill("#2c3034", r.oval(x + 0.05, 2.5, 0.09, 0.08))
    r.fill("#c03028", r.box(3.55, 1.05, 3.8, 1.35))               # a coffee can
    tires(r, 6.3, 4)
    tires(r, 7.2, 3)
    r.fill("#c03028", r.oval(9.4, 1.9, 0.45, 0.45))               # the hose reel
    r.fill("#1c1c1e", r.oval(9.4, 1.9, 0.3, 0.3))
    r.fill("#c03028", r.oval(9.4, 1.9, 0.08, 0.08))
    for k in range(3):                                            # cones from the last parade
        x = 10.6 + 0.45 * k
        r.fill("#e06820", r.poly([(x, 0.05), (x + 0.36, 0.05), (x + 0.21, 0.72), (x + 0.15, 0.72)]))
        r.fill("#f0e8d8", r.box(x + 0.09, 0.32, x + 0.27, 0.42))
    p["in_side"] = r = inner("inside, sides", 11.5)
    r.fill("#c9c2b0", r.box(1.9, 2.1, 3.3, 2.3))                  # the booking door's lintel, seen from within
    r.fill("#d8d4c6", r.box(4.2, 1.3, 5.4, 2.2))                  # the roster and the key board
    for k in range(6):
        r.fill("#4a4440", r.box(4.3, 1.4 + 0.12 * k, 5.2, 1.44 + 0.12 * k), 0.7)
    r.fill("#5a4030", r.box(5.8, 1.4, 6.5, 2.0))
    for k in range(8):
        r.fill("#d0b050", r.oval(5.92 + 0.16 * (k % 4), 1.55 + 0.28 * (k // 4), 0.035, 0.07))
    r.fill("#4a5a50", r.box(7.6, 0, 9.6, 2.0))                    # lockers
    for k in range(4):
        r.shade(r.box(7.6 + 0.5 * k, 0, 7.63 + 0.5 * k, 2.0), "#101410", 0.7)
        r.fill("#1c201e", r.box(7.75 + 0.5 * k, 1.6, 7.95 + 0.5 * k, 1.75))
    p["in_front"] = r = inner("inside, front", 13.5, 36)
    r.fill("#c03028", r.box(6.6, 0.9, 6.9, 1.6))                  # an extinguisher between the doors
    r.fill("#1c1c1e", r.box(6.68, 1.6, 6.82, 1.72))
    for x in (0.05, 6.1, 12.95):
        r.fill("#d8b020", r.box(x, 0, x + 0.15, 1.2), 0.85)
    p["reveal"] = yd.plain(s, "reveal", "#8a8076", 0.2, (0.6, 2.4), 32)
    return p


def model(t, p, st, far):
    if far:
        t.face("south", -7, 7, 0, GH, 6.0, p["farfront"], whole=True)
    else:
        t.wall("south", 6.0, -7, 7, 0, GH, p["front"], BAYS)
    t.face("north", -7, 7, 0, GH, -6.0, p["back"], whole=True)
    if far:
        t.face("west", -6, 6, 0, GH, -7.0, p["west"], whole=True)
        t.face("east", -6, 6, 0, GH, 7.0, p["east"], whole=True)
    else:
        t.wall("west", -7.0, -6, 6, 0, GH, p["west"], [DOOR])
        t.wall("east", 7.0, -6, 6, 0, GH, p["east"], [STRIP])
        t.face("east", -2.5, 2.5, 2.6, 3.6, 6.97, p["glass"], whole=True, ground=False)
    for way, at, a in (("south", 6.0, 7.0), ("north", -6.0, 7.0), ("east", 7.0, 6.0), ("west", -7.0, 6.0)):
        t.face(way, -a, a, -1.5, 0.0, at, p["footing"], whole=True, ground=False)
    for way, at, a in (("south", 6.2, 7.2), ("north", -6.2, 7.2), ("east", 7.2, 6.2), ("west", -7.2, 6.2)):
        t.face(way, -a, a, GH, GH + 0.3, at, p["trim"], whole=True, ground=False)
    top = GH + 0.3
    if far:
        t.flat_up(-7.2, 7.2, -6.2, 6.2, top, p["roof"], whole=True)
        return
    t.flat_up(-6.9, 6.9, -5.9, 5.9, top + 0.045, p["roof"], whole=True)
    for x0, x1, z0, z1 in ((-7.2, 7.2, 5.9, 6.2), (-7.2, 7.2, -6.2, -5.9), (-7.2, -6.9, -5.9, 5.9), (6.9, 7.2, -5.9, 5.9)):
        t.flat_up(x0, x1, z0, z1, top, p["trim"], whole=True)
    for x0, x1, z0, z1 in ((-7.2, 7.2, 6.0, 6.2), (-7.2, 7.2, -6.2, -6.0), (-7.2, -7.0, -6.0, 6.0), (7.0, 7.2, -6.0, 6.0)):
        t.flat_up(x0, x1, z0, z1, GH, p["trim"], down=True, whole=True)
    for mid, w, _, head in BAYS:                                  # the roller doors, rolled up, and a plate over each
        t.box((mid, 3.55, 6.12), (4.7, 0.36, 0.3), p["metal"], sides="SEWUD")
        t.box((mid, 3.33, 5.95), (4.4, 0.14, 0.06), p["dark"], sides="SNEWD")
        t.box((mid, 4.05, 6.02), (1.2, 0.5, 0.04), p["plate"], sides="SEWUD")
    for mid, w, sill, head in BAYS:                               # the reveals
        l, h = mid - w / 2, mid + w / 2
        t.face("east", IZ, 6.0, 0, head, l, p["reveal"], whole=True)
        t.face("west", IZ, 6.0, 0, head, h, p["reveal"], whole=True)
        t.flat_up(l, h, IZ, 6.0, head, p["reveal"], down=True, whole=True)
    for x0, x1, gap in ((-7.0, -IX, DOOR), (IX, 7.0, STRIP)):
        mid, w, sill, head = gap
        a, b = mid - w / 2, mid + w / 2
        t.face("south", x0, x1, sill, head, a, p["reveal"], whole=True)
        t.face("north", x0, x1, sill, head, b, p["reveal"], whole=True)
        t.flat_up(x0, x1, a, b, head, p["reveal"], down=True, whole=True)
        if sill > 0:
            t.flat_up(x0, x1, a, b, sill, p["reveal"], whole=True)
    t.inside()
    t.flat_up(-IX, IX, -IZ, IZ, 0.03, p["floor"], whole=True)
    t.flat_up(-IX, IX, -IZ, IZ, GH - 0.04, p["ceil"], down=True, whole=True)
    t.face("south", -IX, IX, 0, GH, -IZ, p["in_back"], whole=True)
    t.wall("north", IZ, -IX, IX, 0, GH, p["in_front"], BAYS)
    t.wall("east", -IX, -IZ, IZ, 0, GH, p["in_side"], [DOOR])
    t.wall("west", IX, -IZ, IZ, 0, GH, p["in_side"], [STRIP])
    t.face("west", -2.5, 2.5, 2.6, 3.6, 6.93, p["glass"], whole=True, ground=False)
    for x in (-3.4, 3.4):
        t.box((x, GH - 0.075, 0.0), (1.3, 0.07, 0.34), p["lamp"], sides="SNEWD")


ot.build(__file__, "its own walls", {"": dict(seed=741)}, paint, model,
         "The police garage: two bays open to the front, a door into booking (14.4 x 4.9 x 12.4 m, footing 1.5 m down).")
