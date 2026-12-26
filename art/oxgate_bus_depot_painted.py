"""Oxgate's 1954 bus depot, painted: cream enamel, tan brick, the ribbon windows and the chrome are pictures.

Run with:  python3 art/build.py oxgate_bus_depot_painted
Today's shape and solid (art/oxgate_bus_depot.py). A ticket agent's window with the stool pushed back, parcels waiting by
the scale, pie under a dome at the lunch counter, oil on all three coach bays, and every sign panel blank.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

CREAM, COBALT, DEEP, TAN, CHROME = "#ebe5d6", "#214b7a", "#183659", "#b5956d", "#c8cfd4"
TEAL, CORAL, YELLOW = "#2e6f73", "#c75842", "#d8a928"
X0, X1, Z0, Z1, TH = -11.5, 8.5, -1.5, 8.5, 0.32
CX, FY, ROOF, PARA = -1.5, 0.04, 4.65, 5.40
FRONT = [(CX, 2.2, FY, 2.44)]
BACK = [(-6.2, 1.8, FY, 2.39), (3.2, 1.8, FY, 2.39)]


def ribbon(r, x0, x1, y0, y1, bays, lit=True, day=False):
    ot.glazing(r, x0 + 0.07, y0 + 0.08, x1 - 0.07, y1 - 0.08, bays, CHROME, lit=lit, day=day)
    r.light(r.box(x0, y1 - 0.07, x1, y1 - 0.02), "#ffffff", 0.5)
    r.shade(r.box(x0, y0 - 0.09, x1, y0), "#4a3c2c", 0.45)


def wall(r, windows):
    """One face of the terminal, left to right as seen. windows: (left, right, sill, head, bays)."""
    r.fill(CREAM)
    r.mottle(2.5, 1.5, 0.07)
    for k in range(1, int(r.mw / 1.25) + 1):                                    # the enamel panels' joints
        r.shade(r.box(1.25 * k, 0.95, 1.25 * k + 0.035, ROOF), "#8a7c60", 0.35)
    for y in (2.05, 3.35):
        r.shade(r.box(0, y, r.mw, y + 0.035), "#8a7c60", 0.3)
    op.brick(r.cut(0, 0, r.mw, 0.95, name="wainscot %d" % int(r.mw * 10)), TAN)
    r.fill(CHROME, r.box(0, 0.93, r.mw, 0.99))
    for x0, x1, y0, y1, bays in windows:
        ribbon(r, x0, x1, y0, y1, bays)
    for _ in range(9):
        r.drip(float(r.rng.uniform(0, r.mw)), ROOF, float(r.rng.uniform(0.6, 2.2)), 0.16, "#8a6a48", 0.3)
    cv.grime(r, 4)


def paint(s, st):
    p = {}
    wide, deep = X1 - X0, Z1 - Z0
    p["front"] = r = ot.block(s, "street front", wide, ROOF, 46)
    u = lambda x: x - X0
    wall(r, [(u(-8.6), u(-3.4), 0.95, 3.15, 4), (u(0.4), u(7.2), 0.95, 3.15, 5), (u(CX - 1.1), u(CX + 1.1), 2.52, 3.15, 2)])
    for x in (CX - 1.14, CX + 1.14):
        r.fill(CHROME, r.box(u(x) - 0.05, 0, u(x) + 0.05, 2.5))
    p["back"] = r = ot.block(s, "platform front", wide, ROOF, 46)
    u = lambda x: X1 - x
    wall(r, [(u(a + w / 2), u(a - w / 2), 0.95, 3.05, n) for a, w, n in ((-9.1, 2.6, 2), (-1.5, 5.8, 4), (6.25, 2.7, 2))])
    for x in (-6.2, 3.2):
        r.fill(CHROME, r.box(u(x) - 0.98, 0, u(x) + 0.98, 2.47))
    p["side"] = r = ot.block(s, "side wall", deep, ROOF, 46)
    wall(r, [(2.1, 7.9, 1.35, 3.15, 4)])
    p["fascia"] = r = ot.strip(s, "cobalt fascia", 5.0, PARA - ROOF, 110)
    r.fill(COBALT)
    r.mottle(1.0, 0.4, 0.1, warm=False)
    for y in (0.07, 0.39, 0.68):
        r.fill(CHROME, r.box(0, y, 5.0, y + 0.06))
        r.shade(r.box(0, y - 0.04, 5.0, y), "#0a1020", 0.5)
    for k in range(4):
        r.shade(r.box(1.25 * k, 0, 1.25 * k + 0.02, 0.75), "#0a1020", 0.4)
    p["roof"] = r = ot.block(s, "roof", wide, deep, 14)
    op.tar(r, 2.5)
    r.mottle(3.0, 3.0, 0.14)
    p["vent"] = r = ot.block(s, "plant room", 4.4, 1.14, 40)
    r.fill("#525c66")
    r.mottle(1.0, 0.4, 0.12)
    for k in range(9):
        r.shade(r.box(0.4, 0.2 + 0.08 * k, 2.2, 0.23 + 0.08 * k), "#10141a", 0.6)
    r.fill("#38414a", r.box(2.8, 0, 3.7, 0.9))
    r.fill(CHROME, r.box(0, 1.06, 4.4, 1.14))
    r.drip(3.9, 1.05, 0.9, 0.15, "#7a4a2a", 0.5)
    p["marquee"] = r = ot.block(s, "marquee", 7.6, 0.96, 80)
    r.fill(COBALT)
    r.fill(CHROME, r.box(0, 0.88, 7.6, 0.96))
    r.fill(CHROME, r.box(0, 0, 7.6, 0.08))
    r.fill("#f3efe4", r.box(0.5, 0.11, 7.1, 0.85))
    r.raised(0.5, 0.11, 7.1, 0.85, 0.05, sunk=True)
    r.mottle(1.5, 0.4, 0.08)
    r.drip(5.8, 0.82, 0.55, 0.14, "#6a5a48", 0.45)
    p["soffit"] = r = ot.block(s, "soffit", 7.6, 2.3, 30)
    r.fill("#cfc8b6")
    r.mottle(1.0, 1.0, 0.08)
    for x in (1.7, 3.8, 5.9):
        r.fill("#f7ebb8", r.box(x - 0.55, 0.97, x + 0.55, 1.33))
        op.glows(r, x - 0.55, 0.97, x + 0.55, 1.33)
    p["tower"] = r = ot.block(s, "blade tower", 1.48, 4.8, 80)
    r.fill(COBALT)
    r.mottle(0.6, 1.2, 0.1, warm=False)
    for x in (0.03, 1.36):
        r.fill(CHROME, r.box(x, 0, x + 0.09, 4.8))
    r.fill("#f3efe4", r.box(0.26, 0.74, 1.22, 4.34))
    r.raised(0.26, 0.74, 1.22, 4.34, 0.06, sunk=True)
    r.fill(CHROME, r.oval(0.74, 4.56, 0.12, 0.12))
    for y in (1.6, 3.4):
        r.drip(0.5, y, 1.0, 0.1, "#8a7a68", 0.35)
    p["cream"] = ot.flat(s, "cream", CREAM, 0.1)
    p["cobalt"] = ot.flat(s, "cobalt", COBALT, 0.12)
    p["deep"] = ot.flat(s, "deep blue", DEEP, 0.12)
    p["chrome"] = r = ot.flat(s, "chrome", CHROME, 0.12)
    p["steel"] = ot.flat(s, "steel", "#38414a", 0.14)
    p["yellow"] = r = ot.flat(s, "yellow", YELLOW, 0.2)
    p["deck"] = r = ot.strip(s, "canopy roof", 6.0, 8.2, 22)
    r.fill("#4a535c")
    r.mottle(2.0, 2.0, 0.12, warm=False)
    for k in range(6):
        r.fill("#38414a", r.box(k, 0, k + 0.14, 8.2))
    for _ in range(8):
        r.drip(float(r.rng.uniform(0, 6)), float(r.rng.uniform(3, 8.2)), float(r.rng.uniform(1, 3)), 0.25, "#7a4a2a", 0.4)
    p["ceil canopy"] = r = ot.block(s, "canopy soffit", 23.6, 8.2, 20)
    r.fill("#8c928f")
    r.mottle(2.0, 2.0, 0.09)
    for k in range(20):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.08, 8.2), "#20262a", 0.45)
    for x in (4.6, 11.8, 19.0):
        r.light(r.oval(x, 3.2, 2.2, 1.2, 1.4), "#ffe9a8", 0.45)
        r.fill("#f7ebb8", r.box(x - 1.2, 3.04, x + 1.2, 3.36))
        op.glows(r, x - 1.2, 3.04, x + 1.2, 3.36)
    p["edge"] = r = ot.strip(s, "canopy edge", 4.0, 0.4, 90)
    r.fill(COBALT)
    r.fill(CHROME, r.box(0, 0.3, 4, 0.37))
    r.mottle(1.0, 0.2, 0.12)
    p["sign"] = r = ot.block(s, "bay sign", 1.3, 0.44, 90)
    r.fill(COBALT)
    r.fill("#f3efe4", r.box(0.05, 0.04, 1.25, 0.4))
    r.fill("#8c3a30", r.oval(0.24, 0.22, 0.1, 0.1))
    r.mottle(0.4, 0.2, 0.08)
    p["walk"] = r = ot.block(s, "sidewalk", 21.6, 2.5, 24)
    r.fill("#9c9a93")
    r.mottle(1.4, 1.4, 0.1)
    for k in range(15):
        r.fill("#706c64", r.box(1.5 * k, 0, 1.5 * k + 0.05, 2.5))
    for _ in range(30):
        r.fill("#55524c", r.oval(float(r.rng.uniform(0, 21)), float(r.rng.uniform(0.2, 2.3)), 0.05, 0.04), 0.7)
    p["platform"] = r = ot.block(s, "platform", 23.0, 2.7, 26)
    r.fill("#9c9a93")
    r.mottle(1.4, 1.4, 0.1)
    for k in range(1, 12):
        r.fill("#706c64", r.box(2.0 * k, 0, 2.0 * k + 0.05, 2.7))
    r.fill(YELLOW, r.box(0, 2.39, 23, 2.69))                                    # the curb: far from the door, seen from the north
    for k in range(115):
        r.fill("#a8801c", r.oval(0.1 + 0.2 * k, 2.54, 0.05, 0.05))
    p["apron"] = r = ot.block(s, "bus apron", 24.4, 6.4, 24)
    r.fill("#494d52")
    r.mottle(2.0, 2.0, 0.14)
    r.mottle(0.2, 0.2, 0.12)
    for x in (-10.0, -3.6, 3.6, 10.0):
        r.fill(YELLOW, r.box(x + 12.2 - 0.07, 0.3, x + 12.2 + 0.07, 6.1), 0.9)
    for x in (-7.2, 0.0, 7.2):                                                  # oil where the engines stand, tire tracks
        for _ in range(9):
            r.fill("#1c1c20", r.oval(x + 12.2 + float(r.rng.uniform(-0.5, 0.5)), float(r.rng.uniform(0.6, 3.6)), float(r.rng.uniform(0.1, 0.5)), float(r.rng.uniform(0.1, 0.4))), 0.45)
        for dx in (-1.0, 1.0):
            r.shade(r.box(x + 12.2 + dx - 0.18, 0, x + 12.2 + dx + 0.18, 6.4), "#1a1a1e", 0.25)
    p["floor"] = r = ot.block(s, "terrazzo", wide, deep, 34)
    r.fill("#d7d2c6")
    r.mottle(0.1, 0.1, 0.14)
    r.mottle(2.0, 2.0, 0.07)
    for k in range(10):
        r.fill("#a89c84", r.box(2.0 * k, 0, 2.0 * k + 0.03, 10))
    for k in range(5):
        r.fill("#a89c84", r.box(0, 2.0 * k, 20, 2.0 * k + 0.03))
    r.shade(r.box(CX - X0 - 1.0, 0, CX - X0 + 1.0, 9.6), "#6a5a44", 0.14)       # the path from door to door
    p["ceiling"] = r = ot.block(s, "ceiling", wide, deep, 20)
    r.fill("#ebe6da")
    r.mottle(2.0, 2.0, 0.06)
    for k in range(1, 16):
        r.shade(r.box(1.25 * k, 0, 1.25 * k + 0.03, 10), "#8a806c", 0.3)
    for x in (5.0, 10.0, 15.0):
        for z in (3.0, 7.0):
            r.light(r.oval(x, z, 1.6, 0.8, 0.9), "#ffe9a8", 0.4)
            r.fill("#f7ebb8", r.box(x - 1.1, z - 0.12, x + 1.1, z + 0.12))
            op.glows(r, x - 1.1, z - 0.12, x + 1.1, z + 0.12)
    for name, long, u, holes in (("in front", wide - 2 * TH, lambda x: (X1 - TH) - x, "front"), ("in back", wide - 2 * TH, lambda x: x - (X0 + TH), "back"),
                                 ("in side", deep - 2 * TH, None, "side")):
        p[name] = r = ot.block(s, name, long, ROOF - 0.28, 30)
        r.fill("#e6dfcc")
        r.mottle(2.0, 2.0, 0.07)
        op.brick(r.cut(0, 0, long, 0.95, name="dado " + name), TAN)
        r.fill(TEAL, r.box(0, 0.95, long, 1.08))
        if holes == "front":
            for a, b, n in ((-8.6, -3.4, 4), (0.4, 7.2, 5)):
                ribbon(r, max(0.05, u(b)), u(a), 0.95, 3.15, n, lit=False, day=True)
            ribbon(r, u(CX + 1.1), u(CX - 1.1), 2.52, 3.15, 2, lit=False, day=True)
        elif holes == "back":
            for a, w, n in ((-9.1, 2.6, 2), (-1.5, 5.8, 4), (6.25, 2.7, 2)):
                ribbon(r, u(a - w / 2), u(a + w / 2), 0.95, 3.05, n, lit=False, day=True)
            r.fill("#c9a24a", r.oval(u(0.8), 3.6, 0.45, 0.45))                  # the depot clock
            r.fill("#f4efdc", r.oval(u(0.8), 3.6, 0.37, 0.37))
            r.fill("#22222a", r.line(u(0.8), 3.6, u(0.8) - 0.18, 3.74, 0.05))
            r.fill("#22222a", r.line(u(0.8), 3.6, u(0.8) + 0.1, 3.9, 0.035))
        else:
            ribbon(r, 2.1 - TH, 7.9 - TH, 1.35, 3.15, 4, lit=False, day=True)
        ot.under(r, 0.35, 0.8)
    p["board"] = r = ot.block(s, "fares board", 3.36, 1.0, 80)
    r.fill(DEEP)
    r.fill("#f3efe4", r.box(0.08, 0.06, 3.28, 0.94))
    r.mottle(0.8, 0.3, 0.07)
    for k in range(5):                                                          # ruled rows, chalk long wiped
        r.shade(r.box(0.2, 0.16 + 0.15 * k, 3.16, 0.175 + 0.15 * k), "#6a6a60", 0.55)
        r.fill("#c8503c", r.oval(0.3, 0.23 + 0.15 * k, 0.035, 0.035))
    p["teller"] = r = ot.block(s, "ticket front", 4.8, 1.0, 60)
    r.fill(COBALT)
    r.mottle(0.6, 0.6, 0.1)
    for k in range(6):
        r.raised(0.1 + 0.79 * k, 0.14, 0.8 + 0.79 * k, 0.84, 0.05, sunk=True)
    r.fill(CHROME, r.box(0, 0.92, 4.8, 1.0))
    p["counter"] = r = ot.block(s, "lunch counter", 3.4, 0.96, 60)
    r.fill(CREAM)
    r.mottle(0.6, 0.6, 0.1)
    for y in (0.16, 0.34, 0.72):
        r.fill(CHROME, r.box(0, y, 3.4, y + 0.06))
    r.fill(CORAL, r.box(0, 0.46, 3.4, 0.6))
    cv.grime(r, 2, 0.3)
    p["coral"] = ot.flat(s, "coral", CORAL, 0.14)
    p["teal"] = r = ot.strip(s, "teal seat", 3.2, 0.44, 80)
    r.fill(TEAL)
    r.mottle(0.3, 0.2, 0.14)
    for k in range(1, 6):
        r.shade(r.box(0.533 * k, 0, 0.533 * k + 0.025, 0.44), "#082226", 0.6)
    r.light(r.box(0, 0.36, 3.2, 0.4), "#c8e8e8", 0.3)
    p["kiosk"] = r = ot.block(s, "tap kiosk", 0.68, 1.84, 100)
    r.fill(DEEP)
    r.fill(CHROME, r.box(0.07, 0.82, 0.61, 1.66))
    r.fill("#42baa8", r.box(0.1, 0.86, 0.58, 1.62))
    for k in range(5):
        r.fill("#e8fff8", r.box(0.15, 0.96 + 0.12 * k, 0.53 - 0.07 * (k % 3), 1.0 + 0.12 * k), 0.8)
    r.fill("#e8b83c", r.oval(0.34, 0.56, 0.13, 0.13))
    r.fill(DEEP, r.oval(0.34, 0.56, 0.06, 0.06))
    op.glows(r, 0.1, 0.86, 0.58, 1.62)
    p["lockers"] = r = ot.block(s, "lockers", 2.4, 1.96, 60)
    r.fill(COBALT)
    for i in range(5):
        for j in range(3):
            x, y = 0.06 + 0.47 * i, 0.06 + 0.63 * j
            r.raised(x, y, x + 0.43, y + 0.59, 0.04)
            r.fill(CHROME, r.oval(x + 0.34, y + 0.3, 0.035, 0.035))
            for k in range(3):
                r.shade(r.box(x + 0.1, y + 0.44 + 0.04 * k, x + 0.33, y + 0.455 + 0.04 * k), "#0a1424", 0.6)
    r.drip(1.3, 1.3, 0.6, 0.08, "#c8a070", 0.5)
    p["vending"] = r = ot.block(s, "vending", 0.96, 1.88, 80)
    r.fill(CORAL)
    r.mottle(0.3, 0.5, 0.12)
    r.fill("#f7ebb8", r.box(0.1, 0.7, 0.68, 1.7))
    for j in range(4):
        r.fill("#5a4a38", r.box(0.1, 0.74 + 0.25 * j, 0.68, 0.77 + 0.25 * j))
        for i in range(4):
            r.fill(("#2e6f73", "#d8a928", "#214b7a", "#397335")[(i + j) % 4], r.box(0.13 + 0.14 * i, 0.77 + 0.25 * j, 0.23 + 0.14 * i, 0.94 + 0.25 * j))
    r.fill(CHROME, r.box(0.74, 0.9, 0.88, 1.5))
    r.fill("#22222a", r.box(0.2, 0.2, 0.7, 0.45))
    op.glows(r, 0.1, 0.7, 0.68, 1.7)
    p["parcel"] = r = ot.block(s, "parcels", 0.8, 0.5, 70)
    r.fill("#b08a5a")
    r.mottle(0.2, 0.2, 0.14)
    r.fill("#e8dcc0", r.box(0.34, 0, 0.44, 0.5))
    r.fill("#f3efe4", r.box(0.08, 0.2, 0.3, 0.34))
    r.fill("#8c3a30", r.oval(0.62, 0.3, 0.07, 0.05))
    p["pie"] = r = ot.block(s, "pie", 0.36, 0.2, 100)
    r.fill("#c8d8dc")
    r.fill("#c07a30", r.oval(0.18, 0.07, 0.15, 0.06))
    r.fill("#7a2c28", r.oval(0.18, 0.07, 0.05, 0.025))
    r.light(r.line(0.06, 0.1, 0.14, 0.18, 0.02), "#ffffff", 0.7)
    p["timetable"] = r = ot.block(s, "route map", 1.12, 0.84, 90)
    r.fill(COBALT)
    r.fill("#f3efe4", r.box(0.06, 0.06, 1.06, 0.78))
    for c, pts in (("#c8503c", ((0.14, 0.2), (0.45, 0.5), (0.98, 0.58))), (TEAL, ((0.2, 0.68), (0.55, 0.36), (0.95, 0.18))), ("#d8a928", ((0.14, 0.46), (0.98, 0.4)))):
        for a, b in zip(pts, pts[1:]):
            r.fill(c, r.line(*a, *b, 0.035))
        for a in pts:
            r.fill("#22222a", r.oval(*a, 0.03, 0.03))
    return p


def bench(t, p, x, z, long, double):
    t.box((x, 0.46, z), (long, 0.07, 0.94 if double else 0.44), p["teal"], sides="SNEWUD")
    t.box((x, 0.76, z if double else z - 0.16), (long, 0.34, 0.09), p["teal"], sides="SNEWU")
    for ax in (-long * 0.38, long * 0.38):
        t.box((x + ax, 0.22, z), (0.06, 0.44, 0.8 if double else 0.44), p["chrome"], sides="SNEW")


def depot(t, p, far):
    wide = X1 - X0
    t.wall("south", Z1, X0, X1, 0, ROOF, p["front"], [] if far else FRONT, Y0=0)
    t.wall("north", Z0, X0, X1, 0, ROOF, p["back"], [] if far else BACK, Y0=0)
    for way, x in (("west", X0), ("east", X1)):
        t.face(way, Z0, Z1, 0, ROOF, x, p["side"], whole=True)
    # the cobalt parapet, a ring a little proud of the walls
    ox0, ox1, oz0, oz1 = X0 - 0.08, X1 + 0.08, Z0 - 0.02, Z1 + 0.08
    t.face("south", ox0, ox1, ROOF, PARA, oz1, p["fascia"], ground=False)
    t.face("north", ox0, ox1, ROOF, PARA, oz0, p["fascia"], ground=False)
    for way, x in (("west", ox0), ("east", ox1)):
        t.face(way, oz0, oz1, ROOF, PARA, x, p["fascia"], ground=False)
    if far:
        t.flat_up(ox0, ox1, oz0, oz1, PARA - 0.1, p["roof"], whole=True)
    else:
        ot.parapet(t, p, ox0, ox1, oz0, oz1, ROOF + 0.02, PARA, 0.4, p["roof"], p["deep"], p["chrome"])
        t.box((2.8, 5.21, 2.8), (4.4, 1.14, 3.0), p["vent"], sides="SNEWU", per={"U": p["steel"]})
    # marquee and blade tower
    t.box((CX, 3.92, 9.65), (7.6, 0.96, 2.3), p["marquee"], sides="SEW" if far else "SEWUD", per={"U": p["deep"], "D": p["soffit"]})
    t.box((CX, 7.05, 8.55), (1.48, 4.8, 1.32), p["tower"], sides="SNEW" if not far else "SNEW", per={"E": p["cobalt"], "W": p["cobalt"]})
    t.box((CX, 9.56, 8.55), (1.12, 0.36, 1.48), p["cream"], sides="SNEWU")
    if not far:
        t.box((CX, 9.82, 8.55), (0.68, 0.2, 1.58), p["chrome"], sides="SNEWU")
        for side in (-1.2, 1.2):
            t.box((CX + side, 5.75, 8.55), (0.96, 0.72, 0.62), p["deep"], sides="SNEWU", per={"U": p["chrome"]})
    # the coach canopy
    t.flat_up(-11.8, 11.8, -9.7, -1.5, 5.06, p["deck"])
    t.flat_up(-11.8, 11.8, -9.7, -1.5, 4.66, p["ceil canopy"], down=True, whole=True)
    t.face("north", -11.8, 11.8, 4.66, 5.1, -9.74, p["edge"], ground=False)
    for way, x in (("west", -11.8), ("east", 11.8)):
        t.face(way, -9.7, -1.5, 4.66, 5.06, x, p["edge"], ground=False)
    for cx in (-10.8, -3.6, 3.6, 10.8):
        cv.post(t, cx, -3.6, 0.04, 4.68, 0.28, p["deep"])
        if far:
            continue
        t.box((cx, 0.3, -3.6), (0.42, 0.56, 0.42), p["yellow"], sides="SNEWU")
        sh.shape(t, p["steel"], [(cx + 0.11, 4.24, -3.6), (cx + 0.11, 4.6, -9.4), (cx + 0.11, 4.68, -9.4), (cx + 0.11, 4.68, -3.6)], [(0, 0), (1, 0), (1, 0.1), (0, 0.6)])
        sh.shape(t, p["steel"], [(cx - 0.11, 4.6, -9.4), (cx - 0.11, 4.24, -3.6), (cx - 0.11, 4.68, -3.6), (cx - 0.11, 4.68, -9.4)], [(0, 0), (1, 0), (1, 0.6), (0, 0.1)])


def street(t, p):
    t.flat_up(-12.3, 9.3, 8.5, 11.0, 0.04, p["walk"], whole=True)
    t.flat_up(-11.5, 11.5, -4.2, -1.5, 0.044, p["platform"], whole=True)
    t.flat_up(-12.2, 12.2, -10.6, -4.2, 0.04, p["apron"], whole=True)
    for x in (-7.2, 0.0, 7.2):
        t.box((x, 0.1, -4.65), (2.4, 0.16, 0.24), p["yellow"], sides="SNEWU")
        for side in (-0.48, 0.48):
            cv.post(t, x + side, -4.15, 4.2, 4.66, 0.05, p["chrome"], sides="SN")
        t.box((x, 4.02, -4.15), (1.3, 0.44, 0.09), p["sign"], sides="SNEWUD", per={k: p["cobalt"] for k in "EWUD"})
    for x in (-11.2, 11.2):
        for z in (-3.95, -2.05):
            t.box((x, 0.5, z), (0.16, 1.0, 0.16), p["yellow"], sides="SNEWU")
    bench(t, p, -6.1, 9.65, 2.1, False)
    bench(t, p, 3.4, 9.65, 2.1, False)
    for x in (6.11, 7.19):
        cv.post(t, x, 9.85, 0.04, 2.04, 0.08, p["steel"])
    t.box((6.65, 1.48, 9.85), (1.12, 0.84, 0.1), p["timetable"], sides="SNEWU", per={k: p["cobalt"] for k in "EWU"})


def inside(t, p):
    a, b, c, d = X0 + TH, X1 - TH, Z0 + TH, Z1 - TH
    top = ROOF - 0.28
    t.flat_up(X0, X1, Z0, Z1, FY + 0.01, p["floor"], whole=True)
    t.flat_up(a, b, c, d, top, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FY, top, p["in front"], FRONT, Y0=0)
    t.wall("south", c, a, b, FY, top, p["in back"], BACK, Y0=0)
    for way, x in (("east", a), ("west", b)):
        t.face(way, c, d, FY, top, x, p["in side"], whole=True)
    # ticket and parcel counter, the glass screen as posts and a rail
    t.box((-8.75, 0.54, 3.6), (0.76, 1.0, 4.8), p["teller"], sides="SNEW", per={"S": p["cobalt"], "N": p["cobalt"]})
    t.box((-8.75, 1.08, 3.6), (0.9, 0.08, 4.92), p["chrome"], sides="SNEWU")
    for z in (1.25, 2.8, 4.4, 5.95):
        cv.post(t, -8.75, z, 1.12, 2.34, 0.1, p["chrome"])
    t.box((-8.75, 2.34, 3.6), (0.12, 0.1, 4.8), p["chrome"], sides="SNEWUD")
    t.face("east", 1.92, 5.28, 2.15, 3.15, a + 0.06, p["board"], whole=True, ground=False)
    t.box((-8.75, 0.14, 0.55), (0.9, 0.2, 0.9), p["steel"], sides="SNEWU")
    cv.post(t, -9.12, 0.55, 0.08, 1.36, 0.12, p["chrome"])
    t.box((-8.75, 0.49, 0.55), (0.8, 0.5, 0.6), p["parcel"], sides="SNEWU")
    t.box((-8.7, 0.9, 0.5), (0.5, 0.32, 0.4), p["parcel"], sides="SNEWU")
    for z in (1.4, 4.1):
        bench(t, p, -3.2, z, 3.1, True)
    bench(t, p, 1.6, 2.75, 2.8, True)
    t.box((-4.8, 0.96, 6.8), (0.68, 1.84, 0.44), p["kiosk"], sides="SNEWU", per={k: p["deep"] for k in "EWU"})
    # the lunch counter, its prep line, urn, stools and pie
    t.box((5.4, 0.52, 5.2), (0.74, 0.96, 3.4), p["counter"], sides="SNEW", per={"S": p["cream"], "N": p["cream"]})
    t.box((5.4, 1.04, 5.2), (0.88, 0.08, 3.52), p["coral"], sides="SNEWU")
    t.box((6.9, 0.56, 5.2), (0.72, 1.04, 3.4), p["chrome"], sides="SNEWU")
    sh.round_wall(t, p["chrome"], 6.9, 5.6, 0.19, 1.08, 1.6, 8)
    sh.cap(t, p["steel"], 6.9, 5.6, 0.19, 1.6, 8, peak=0.12)
    t.box((5.4, 1.18, 4.3), (0.36, 0.2, 0.36), p["pie"], sides="SNEWU")
    for z in (3.95, 4.78, 5.62, 6.45):
        cv.post(t, 4.55, z, 0.04, 0.68, 0.1, p["chrome"])
        sh.round_wall(t, p["chrome"], 4.55, z, 0.19, 0.66, 0.75, 6)
        sh.cap(t, p["coral"], 4.55, z, 0.19, 0.75, 6)
    t.box((6.55, 1.02, 0.65), (2.4, 1.96, 0.56), p["lockers"], sides="SNEWU", per={k: p["cobalt"] for k in "NEWU"})
    t.box((7.5, 0.98, 2.25), (0.76, 1.88, 0.96), p["coral"], sides="SNEWU")
    t.face("west", 1.77, 2.73, 0.04, 1.92, 7.11, p["vending"], whole=True)


def model(t, p, st, far):
    t.stretch = False
    depot(t, p, far)
    if far:
        t.flat_up(-12.2, 12.2, -10.6, -4.2, 0.04, p["apron"], whole=True)
        return
    street(t, p)
    cv.reveals(t, "south", Z1, TH, FRONT, p["chrome"])
    cv.reveals(t, "north", Z0, TH, BACK, p["chrome"])
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_bus_depot", {"": {"seed": 1954}}, paint, model,
         "Oxgate's 1954 bus depot, painted: cream enamel and tan brick under a cobalt fascia, the front marquee and blade "
         "tower with blank sign panels, the three-bay coach canopy, and the walkable waiting room with ticket counter, "
         "benches, lunch counter, lockers and vending.")
