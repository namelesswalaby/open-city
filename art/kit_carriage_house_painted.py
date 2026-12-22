"""The painted carriage house: today's `kit_carriage_house` (7.0 x 8.0 m, eaves 3.60 m, ridge 6.55 m, cupola to 8.25 m)
drawn the painted way. Two uses of the same old stable.

    kit_carriage_house_painted      somebody's repair shop: a sign over the doors, tools on every wall, a stovepipe, lumber
                                    in the loft
    kit_carriage_house_painted_b    a room let upstairs: curtains and a lamp in the hay door, a window box, an air
                                    conditioner and a mailbox round the back, and a hoop over the doors for the family below

Same doorways, floor, loft and solid shape as today's model, which is not changed. Boards, window bars, braces, hinges and
everything hung on a wall are paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_carriage_house_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

W, S, BASE, FLOOR, EAVE = 3.5, 4.0, -0.10, 0.08, 3.60
SIDE = 3.74                                   # where the side walls meet the underside of the roof
TOP = 6.53                                    # and the gables
IX, IZ, CEIL = 3.28, 3.78, 3.05
CAR = (0.0, 3.00, FLOOR, 2.63)                # the carriage doorway: middle, width, sill, head
YARD = (-1.60, 0.96, FLOOR, 2.23)             # the door to the house's yard
SIDE_WINDOWS = (-1.75, 1.75)

STYLES = {
    "": dict(seed=4201, wall="#6f877a", trim="#e9e3d2", door="#7c2f27", roof="#474c52", shop=True),
    "_b": dict(seed=4217, wall="#c29c62", trim="#e6ddc8", door="#3f5e6c", roof="#5c4b44", shop=False),
}


def windows(st):
    """What hangs in each window and what is on its sill: (side lo, side hi) for each side, the back, the attic."""
    if st["shop"]:
        return dict(east=(("none", ("bottles",)), ("blind:0.3", ())), west=(("none", ()), ("card", ())),
                    back=("roller:0.45", ("plant",)), attic=("none", ("boxes",)))
    return dict(east=(("none", ("boxes",)), ("sheet:stripes", ())), west=(("blind:0.7", ()), ("none", ("bottles",))),
                back=("lace", ("cat",)), attic=("drape", ("lamp",)))


def stone_foot(w, top):
    r = w.r
    m = w.box(w.a0, w.a1, BASE, top)
    r.fill("#9b958a", m)
    r.shade(m * r.noise(0.5, 0.25), STAIN, 0.45)
    for i, y in enumerate((BASE, 0.15)):
        r.shade(w.box(w.a0, w.a1, y + 0.22, y + 0.25), SOOT, 0.55)
        for x in op.np.arange(0.2 + i * 0.3, r.mw, 0.75):
            r.shade(r.box(x, y - w.y0, x + 0.03, y - w.y0 + 0.24) * m, SOOT, 0.55)
    w.band(top, top + 0.06, "#c3bcac")


def clad(w, st, top, foot):
    """Clapboard, its stone foot, corner boards and the frieze under the loft."""
    w.boards(st["wall"], 0.22, 0.25 if st["shop"] else 0.4)
    r = w.r
    if foot:
        stone_foot(w, 0.40)
    w.corners(st["trim"], 0.14, min(top, EAVE))
    w.band(3.44, 3.60, st["trim"])
    w.grime(3.44, 0.35 if foot else 0.55, 0.0)


def leaf(r, x0, x1, y0, y1, st, hung=0):
    """One carriage door: upright boards, a rail, the cross brace below, two strap hinges, on a region r in its metres."""
    m = r.box(x0, y0, x1, y1)
    r.fill(st["door"], m)
    r.shade(m * ((r.X - x0) / 0.182 % 1 < 0.08), NIGHT, 0.6)
    r.shade(m * r.noise(0.16, 1.1, 2), STAIN, 0.4)
    t = st["trim"]
    mid = y0 + (y1 - y0) * 0.49
    r.fill(t, r.line(x0 + 0.08, y0 + 0.10, x1 - 0.08, mid - 0.03, 0.09) * m)
    r.fill(t, r.line(x0 + 0.08, mid - 0.03, x1 - 0.08, y0 + 0.10, 0.09) * m)
    for q in (y0 + 0.02, mid - 0.05, y1 - 0.11):
        r.shade(r.box(x0, q - 0.035, x1, q), NIGHT, 0.45)
        r.fill(t, r.box(x0, q, x1, q + 0.09))
    for q in (x0, x1 - 0.08):
        r.fill(t, r.box(q, y0, q + 0.08, y1))
    left = (x0 + x1) / 2 < r.mw / 2 if r.mw > 2 else hung < 0       # hinged on the side away from the doorway
    hinge, way = (x0, 1) if left else (x1, -1)
    for q in (y0 + 0.50, y1 - 0.45):
        a, b = sorted((hinge, hinge + way * 0.70))
        r.fill("#26272b", r.box(a, q - 0.035, b, q + 0.035))
        r.fill("#77787c", r.oval(hinge + way * 0.60, q, 0.022, 0.022))
    r.fill("#26272b", r.oval((x0 + x1) / 2 + 0.02, mid + 0.25, 0.045, 0.06))


def shut_window(w, st, mid, sill, head, wide, hang, life, name):
    h = dict(trim=st["trim"], cloth="#d9a13f" if st["shop"] else "#b5524a")
    w.window(mid, sill, head, wide, h, hang, life, lights=1, name=name, cross=True)


def front(w, st):
    clad(w, st, TOP, False)
    r = w.r
    w.doorway(CAR[0], CAR[1], CAR[2], CAR[3], st, "carriage doorway", hall="#4b3b2a")
    for side in (-1, 1):                                             # seen on the far copy; the near one has real leaves over these
        a, b = w.span(side * 1.61, side * 3.07)
        r.shade(r.box(a + 0.05, 0, b + 0.07, 2.62), NIGHT, 0.5)
        leaf(r, a, b, FLOOR - w.y0, 2.58 - w.y0, st)
    # the hay door, or what it became
    x0, x1 = w.span(-0.68, 0.68)
    y0, y1 = 3.72 - w.y0, 5.22 - w.y0
    r.fill(st["trim"], r.box(x0 - 0.13, y0 - 0.12, x1 + 0.13, y1 + 0.15))
    r.raised(x0 - 0.13, y0 - 0.12, x1 + 0.13, y1 + 0.15, 0.03)
    if st["shop"]:
        r.fill(st["door"], r.box(x0, y0, x1, y1))
        r.shade(r.box(x0, y0, x1, y1) * ((r.X - x0) / 0.17 % 1 < 0.09), NIGHT, 0.6)
        for a in (x0, (x0 + x1) / 2):
            r.fill(st["trim"], r.line(a + 0.06, y0 + 0.08, a + 0.62, y1 - 0.08, 0.075))
        r.fill(NIGHT, r.box((x0 + x1) / 2 - 0.015, y0, (x0 + x1) / 2 + 0.015, y1))
        for q in (y0 + 0.30, y1 - 0.30):
            for a, b in ((x0, x0 + 0.45), (x1 - 0.45, x1)):
                r.fill("#26272b", r.box(a, q - 0.03, b, q + 0.03))
        w.drips(((-0.4, 3.62, 0.8), (0.5, 3.62, 1.0)))
    else:
        cut = r.cut(x0, y0, x1, y1, "the room over the hay door")
        cut.fill("#8a5a34")
        for i, (a, b) in enumerate(((0.05, 0.66), (0.70, 1.31))):
            op.pane(cut, a, 0.05, b, 1.45, seed_x=i * 2.1, warm=0.55)
            oh.hang_in(cut, a, 0.05, b, 1.45, dict(cloth="#b5524a"), "drape", i)
            cut.fill(st["trim"], cut.box(a, 0.73, b, 0.78))
            cut.fill(st["trim"], cut.box((a + b) / 2 - 0.015, 0.05, (a + b) / 2 + 0.015, 1.45))
        oh.life_in(cut, 0.70, 0.05, 1.31, 1.45, "lamp")
    # over the doors
    if st["shop"]:
        a, b = w.span(-1.35, 1.35)
        q = r.cut(a, 2.86 - w.y0, b, 3.36 - w.y0, "sign")
        q.fill("#2e3a38")
        q.mottle(0.6, 0.2, 0.15)
        q.fill("#d9b45c", op.np.maximum(q.box(0.04, 0.04, 2.66, 0.46) - q.box(0.08, 0.08, 2.62, 0.42), 0))
        q.letters("REPAIRS", 1.35, 0.13, 0.25, "#f2e6c4", thick=0.22, thin=0.13, serif=False)
        q.fill("#c9a98a", op.ramp(q.noise(0.12, 0.1, 2), 0.72, 0.9), 0.5)
        r.shade(w.box(-1.35, 1.35, 2.77, 2.86), SOOT, 0.5)
    else:
        oh.number(w, "12", 1.95, 2.95, "#2b2825", 0.26)
    oh.lantern(w, -1.95, 2.98)
    # up in the peak
    x, y = w.x(0.0), 5.95 - w.y0
    r.fill(st["trim"], r.oval(x, y, 0.22, 0.22))
    r.fill("#26282a", r.oval(x, y, 0.15, 0.15))
    for i in range(3):
        r.fill("#8d8a80", r.box(x - 0.14, y - 0.09 + i * 0.08, x + 0.14, y - 0.055 + i * 0.08))
    r.drip(x, y - 0.2, 0.7, 0.12, RUST, 0.5)
    w.drips(((-2.9, 3.44, 1.0), (2.6, 3.44, 0.8)))


def back(w, st):
    clad(w, st, TOP, True)
    r = w.r
    win = windows(st)
    w.doorway(YARD[0], YARD[1], YARD[2], YARD[3], st, "yard doorway", hall="#4b3b2a")
    shut_window(w, st, 1.35, 1.15, 2.40, 1.00, *win["back"], "back window")
    shut_window(w, st, 0.0, 4.00, 5.10, 0.86, *win["attic"], "attic window")
    w.pipe(3.22, 0.2, 3.44, "#8a8478")
    if st["shop"]:
        a, b = w.span(2.2, 3.0)                                      # a sheet of tin over a rotten patch
        m = r.box(a, 0.45 - w.y0, b, 1.5 - w.y0)
        r.fill("#8c8f8c", m)
        r.shade(m * ((r.X / 0.1) % 1 < 0.4), SOOT, 0.4)
        r.fill(RUST, m * op.ramp(r.noise(0.25, 0.3), 0.45, 0.75), 0.65)
        oh.meter(w, -0.78, 1.3)
    else:
        oh.meter(w, -0.78, 1.3)
        oh.meter(w, 2.55, 1.3)                                       # the room upstairs pays its own
        oh.number(w, "12 B", -1.60, 2.55, "#2b2825", 0.20)
    oh.lantern(w, -2.35, 1.95)
    w.drips(((2.9, 3.44, 1.1), (-2.7, 3.44, 0.7), (1.35, 0.95, 0.5)))


def flank(w, st, which):
    clad(w, st, SIDE, True)
    r = w.r
    for z, (hang, life) in zip(SIDE_WINDOWS, windows(st)[which]):
        shut_window(w, st, z, 1.15, 2.40, 1.00, hang, life, "%s window %s" % (which, "north" if z < 0 else "south"))
    w.pipe(3.75 if which == "east" else -3.75, 0.2, 3.44, "#8a8478")
    if which == "east":
        if st["shop"]:
            oh.ivy(w, -3.9, -2.7, 0.0, 2.6)
        else:
            oh.ivy(w, 2.6, 3.9, 0.0, 3.0)
    elif st["shop"]:
        for i in range(4):                                           # hubcaps nailed up
            x, y = w.x(-0.75 + i * 0.5), 2.0 + 0.18 * (i % 2) - w.y0
            r.shade(r.oval(x + 0.03, y - 0.04, 0.2, 0.2), NIGHT, 0.5)
            r.fill("#b9bec0", r.oval(x, y, 0.19, 0.19))
            r.fill("#6f7476", r.oval(x, y, 0.11, 0.11))
            r.fill("#d9dcda", r.oval(x, y, 0.05, 0.05))
    w.drips(((-0.6, 3.44, 1.3), (1.0, 3.44, 0.9), (-2.9, 3.44, 0.7), (2.9, 1.0, 0.5)))


# ------------------------------------------------------------------ indoors
def inner_window(r, st, u, sill, head, wide):
    q = r.cut(u - wide / 2 - 0.1, sill - FLOOR - 0.1, u + wide / 2 + 0.1, head - FLOOR + 0.1, "window indoors %d" % round(u * 100))
    oh.daylight(q, dict(trim=st["trim"]), None if st["shop"] else "drape")


def bicycle(r, x, y, colour):
    for c in (x, x + 1.05):
        r.fill("#232222", r.oval(c, y, 0.33, 0.33))
        r.fill("#8c7a62", r.oval(c, y, 0.28, 0.28))
        r.fill("#c9cccc", r.oval(c, y, 0.04, 0.04))
    for a, b, d, e in ((0, 0, 0.45, 0.42), (0.45, 0.42, 0.90, 0.42), (0.90, 0.42, 1.05, 0.0), (0, 0, 0.55, 0.0), (0.55, 0.0, 0.45, 0.42), (0.55, 0.0, 0.90, 0.42)):
        r.fill(colour, r.line(x + a, y + b, x + d, y + e, 0.045))
    r.fill("#232222", r.box(x + 0.34, y + 0.44, x + 0.56, y + 0.50))
    r.fill("#232222", r.line(x + 0.90, y + 0.42, x + 0.98, y + 0.60, 0.04))


def bare(r, st):
    """Old matchboard walls, studs, a dado of grime."""
    oh.planks(r, "#8f7458" if st["shop"] else "#9a8468", 0.24)
    r.shade(r.noise(1.2, 1.4), STAIN, 0.35)
    for x in op.np.arange(0.06, r.mw, 1.1):
        r.shade(r.box(x + 0.10, 0, x + 0.15, r.mh), NIGHT, 0.45)
        r.fill("#a5855c", r.box(x, 0, x + 0.10, r.mh), 0.7)
    r.shade(op.ramp(r.Y, 2.0, r.mh), NIGHT, 0.5)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.5), SOOT, 0.5)


def tools(r, x, st):
    """A board of tools on their outlines, from x, 2 m wide."""
    r.fill("#b59a6c", r.box(x, 1.0, x + 2.0, 2.15))
    r.raised(x, 1.0, x + 2.0, 2.15, 0.035)
    for i in range(int(2.0 / 0.1)):
        for j in range(10):
            r.shade(r.oval(x + 0.05 + i * 0.1, 1.06 + j * 0.11, 0.008, 0.008), NIGHT, 0.6)
    steel, grip = "#aab0b0", "#a8472f"
    for i in range(5):                                               # spanners, biggest first
        a, h = x + 0.14 + i * 0.13, 0.55 - i * 0.07
        r.fill(steel, r.line(a, 2.0 - h, a, 1.95, 0.035))
        r.fill(steel, r.oval(a, 2.0 - h, 0.045, 0.05))
        r.fill(steel, r.oval(a, 1.95, 0.045, 0.05))
    r.fill("#c89a5c", r.line(x + 0.95, 1.30, x + 0.95, 1.92, 0.05))
    r.fill("#55585a", r.box(x + 0.82, 1.88, x + 1.08, 2.02))
    r.fill(steel, r.poly([(x + 1.22, 1.45), (x + 1.85, 1.62), (x + 1.85, 1.95), (x + 1.22, 1.62)]))
    r.fill(grip, r.box(x + 1.80, 1.55, x + 1.95, 2.02))
    for i in range(4):
        a = x + 0.25 + i * 0.16
        r.fill(steel, r.box(a - 0.008, 1.12, a + 0.008, 1.32))
        r.fill(grip, r.box(a - 0.025, 1.30, a + 0.025, 1.43))
    r.fill("#232222", r.oval(x + 1.55, 1.25, 0.18, 0.18))
    r.fill("#b59a6c", r.oval(x + 1.55, 1.25, 0.11, 0.11))


def shelves(r, x, wide, st, rows=(0.55, 1.15, 1.75)):
    tins = ("#5c7f86", "#c98d35", "#a8472f", "#d9d2bc", "#6a7a4a", "#b08b5a")
    for y in rows:
        a = x + 0.05
        while a < x + wide - 0.35:
            wd, hi = r.rng.uniform(0.16, 0.42), r.rng.uniform(0.14, 0.40)
            r.fill(tins[r.rng.integers(6)], r.box(a, y, a + wd, y + hi))
            r.fill("#efe6d2", r.box(a + wd * 0.2, y + hi * 0.35, a + wd * 0.8, y + hi * 0.6), 0.8 if st["shop"] else 0.3)
            a += wd + r.rng.uniform(0.01, 0.10)
        r.shade(r.box(x, y - 0.20, x + wide, y - 0.06), NIGHT, 0.5)
        r.fill("#c09a66", r.box(x, y - 0.06, x + wide, y))


def indoor_paint(s, st, p):
    wide, deep, high = 2 * IX, 2 * IZ, CEIL - FLOOR
    r = p["inback"] = s.place(246, 112, wide, high, name="back wall indoors")
    bare(r, st)
    inner_window(r, st, IX + 1.35, 1.15, 2.40, 1.0)
    if st["shop"]:
        tools(r, 2.45, st)
        shelves(r, 4.95, 1.5, st, (1.25, 1.85))
    else:
        shelves(r, 2.3, 1.5, st, (1.3, 1.9))
        for x, c in ((5.2, "#b08b5a"), (5.7, "#a07a4a")):
            r.fill(c, r.box(x, 0, x + 0.55, 0.45))
    r = p["infront"] = s.place(180, 82, wide, high, name="front wall indoors")
    bare(r, st)
    r = p["inwest"] = s.place(276, 108, deep, high, name="west wall indoors")   # u runs from the doors (0) to the back
    bare(r, st)
    for z in SIDE_WINDOWS:
        inner_window(r, st, IZ - z, 1.15, 2.40, 1.0)
    if st["shop"]:
        shelves(r, 2.75, 1.9, st)
        for i in range(4):                                           # tyres in a stack
            r.fill("#232222", r.box(0.15, i * 0.24, 0.85, i * 0.24 + 0.21))
            r.shade(r.box(0.15, i * 0.24, 0.85, i * 0.24 + 0.05), NIGHT, 0.6)
        r.fill("#8a8f8f", r.line(3.0, 2.55, 5.6, 2.55, 0.04))
    else:
        bicycle(r, 2.95, 0.35, "#a8472f")
        bicycle(r, 0.20, 1.75, "#3f6fb0")
    r = p["ineast"] = s.place(276, 108, deep, high, name="east wall indoors")   # u runs from the back (0) to the doors
    bare(r, st)
    for z in SIDE_WINDOWS:
        inner_window(r, st, z + IZ, 1.15, 2.40, 1.0)
    if st["shop"]:
        tools(r, 2.8, st)
        bicycle(r, 6.1, 0.35, "#3f7a55")
        r.fill("#3a3d42", r.box(3.0, 0.0, 4.1, 0.75))                # the big red chest's poor cousin
        for y in (0.12, 0.33, 0.54):
            r.fill("#8c3b34", r.box(3.05, y, 4.05, y + 0.17))
            r.fill("#c9cccc", r.box(3.35, y + 0.11, 3.75, y + 0.13))
    else:
        for x, y, wd, hi in ((2.7, 0, 0.7, 0.5), (3.45, 0, 0.6, 0.62), (2.85, 0.5, 0.6, 0.42), (4.2, 0, 0.5, 0.4)):
            r.fill("#b08b5a", r.box(x, y, x + wd, y + hi))
            r.fill("#d9cba4", r.box(x, y + hi * 0.45, x + wd, y + hi * 0.6))
            r.shade(r.box(x, y, x + wd, y + 0.03), NIGHT, 0.6)
        r.fill("#c9a24a", r.line(6.3, 0.05, 6.55, 1.7, 0.05))
        r.fill("#a8472f", r.poly([(6.1, 0.0), (6.55, 0.0), (6.42, 0.35), (6.2, 0.35)]))


def paint(st, png):
    s = Sheet(1024, 704, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -W, W, BASE, TOP, 350, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", -W, W, BASE, TOP, 320, "back")
    back(p["back"], st)
    for way in ("east", "west"):
        p[way] = Wall(s, way, -S, S, BASE, SIDE, 340, way + " side")
        flank(p[way], st, way)
    r = p["roof"] = s.place(320, 182, 8.72, 4.96, name="roof")
    oh.roofing(r, st["roof"], row=0.22, tab=0.34, mend=2 if st["shop"] else 1, moss=0.3)
    r.shade(r.box(0, r.mh - 0.16, r.mw, r.mh), NIGHT, 0.3)
    r = p["under"] = s.place(64, 64, 3.0, 3.0, name="under the eaves")
    oh.planks(r, "#8a6c4c", 0.24)
    for side, name in ((-1, "leafa"), (1, "leafb")):
        r = p[name] = s.place(74, 126, 1.46, 2.50, name="carriage door " + ("left" if side < 0 else "right"))
        leaf(r, 0.0, 1.46, 0.0, 2.50, st, side)
        if st["shop"] and side > 0:
            r.fill("#e9e2cc", r.box(0.30, 1.55, 1.16, 2.05))
            r.letters("KNOCK", 0.73, 1.71, 0.17, "#2b2825", thick=0.22, thin=0.13, serif=False)
    r = p["louvre"] = s.place(58, 44, 1.28, 0.96, name="cupola side")
    r.fill(st["trim"])
    r.mottle(0.4, 0.4, 0.08)
    r.fill("#26282a", r.box(0.26, 0.30, 1.02, 0.86))
    for i in range(5):
        r.fill("#8d8a80", r.box(0.26, 0.34 + i * 0.105, 1.02, 0.385 + i * 0.105))
    r.shade(r.box(0, 0, 1.28, 0.22), SOOT, 0.5)
    r = p["cuproof"] = s.place(64, 40, 1.56, 1.05, name="cupola roof")
    oh.roofing(r, st["roof"], row=0.14, tab=0.22)
    r = p["apron"] = s.place(96, 20, 3.8, 0.8, name="alley apron")
    r.fill("#98958c")
    r.mottle(0.5, 0.5, 0.15)
    r.shade(op.ramp(r.noise(0.5, 0.4), 0.55, 0.8), NIGHT, 0.45)
    p["floor"] = s.place(96, 96, 3.28, 3.78, name="floor")
    r = p["floor"]
    r.fill("#908c83")
    r.mottle(0.9, 0.9, 0.14)
    r.shade(op.ramp(r.noise(0.55, 0.55), 0.56, 0.78), "#4a3c30", 0.7 if st["shop"] else 0.4)
    r = p["ceiling"] = s.place(70, 70, 3.2, 3.2, name="loft floor from below")
    oh.planks(r, "#8a6c4c", 0.26)
    r.shade(1.0, NIGHT, 0.2)
    indoor_paint(s, st, p)
    r = p["yard"] = s.place(44, 100, 0.90, 2.10, name="yard door")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], glass=True, lights=False)
    r = p["bench"] = s.place(84, 34, 2.2, 0.9, name="workbench front")
    oh.planks(r, "#8a6440", 0.15)
    for a in (0.08, 0.80, 1.52):
        r.raised(a, 0.45, a + 0.6, 0.76, 0.03, sunk=True)
        r.fill("#c9a14e", r.box(a + 0.22, 0.60, a + 0.38, 0.64))
        r.shade(r.box(a, 0.06, a + 0.6, 0.38), NIGHT, 0.6)
    r.shade(r.box(0, 0.80, 2.2, 0.84), NIGHT, 0.6)
    r = p["top"] = s.place(84, 28, 2.2, 0.72, name="workbench top")
    oh.planks(r, "#a07c52", 0.18, 0.8)
    r.shade(op.ramp(r.noise(0.3, 0.2), 0.55, 0.8), "#3a2c20", 0.6)
    for x, c in ((0.3, "#55585a"), (0.75, "#a8472f"), (1.3, "#d9d2bc")):
        r.fill(c, r.box(x, 0.2, x + 0.25, 0.42))
    r.fill("#aab0b0", r.line(1.65, 0.15, 2.0, 0.55, 0.04))
    p.update(oh.swatches(s, dict(trim=st["trim"], concrete="#98958c", iron="#2b2d30", brass="#c8a045", timber="#7a5a3c",
                                 pipe="#4a4744", box="#b5524a" if not st["shop"] else "#6f7476", unit="#cbc3b1", green="#4d6e46")))
    if not st["shop"]:
        r = p["flowers"] = s.place(60, 16, 1.5, 0.32, name="window box")
        r.fill("#7a5a3c")
        r.fill("#4d6e46", r.box(0, 0.17, 1.5, 0.32))
        for i in range(26):
            r.fill(("#d8482f", "#f2dc8c", "#e98fae")[i % 3], r.oval(0.04 + i * 0.056, 0.23 + 0.05 * (i % 2), 0.035, 0.035))
        r = p["grille"] = s.place(36, 26, 0.6, 0.42, name="air conditioner")
        r.fill("#cbc3b1")
        for i in range(5):
            r.fill("#6d675c", r.box(0.05, 0.06 + i * 0.07, 0.55, 0.095 + i * 0.07))
        p.update(oh.hoop_paint(s))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def inner_wall(k, r, way, at, half, holes=()):
    """A wall indoors, floor to loft, less its holes. The picture is as wide as the wall."""
    from oc_game import wall_pieces
    u = (lambda a: a + half) if way in ("south", "west") else (lambda a: half - a)
    for a, b, y0, y1 in wall_pieces(-half, half, FLOOR, CEIL, holes):
        x0, x1 = sorted((u(a), u(b)))
        getattr(k, way)(a, b, y0, y1, at, r.uv(x0, y0 - FLOOR, x1, y1 - FLOOR))


def model(s, p, st, far, hits):
    k = Skin(s)
    tr = p["trim"].uv()
    f, b = p["front"], p["back"]
    f.holed(k, S, () if far else [CAR], top=SIDE)
    f.gable(k, S, SIDE, TOP)
    b.holed(k, -S, () if far else [YARD], top=SIDE)
    b.gable(k, -S, SIDE, TOP)
    p["east"].flat(k, W, -S, S, BASE, SIDE)
    p["west"].flat(k, -W, -S, S, BASE, SIDE)
    oh.gable_roof(k, p["roof"], p["trim"], "z", 0.0, -4.36, 4.36, 3.88, 3.60, 6.69, thick=0.16, under=p["under"], far=far, board=0.16)
    # the cupola
    for way, at in (("south", 0.64), ("north", -0.64), ("east", 0.64), ("west", -0.64)):
        getattr(k, way)(-0.64, 0.64, 6.24, 7.20, at, p["louvre"].uv())
    base, tip = [(-0.78, 0.78), (0.78, 0.78), (0.78, -0.78), (-0.78, -0.78)], [(-0.05, 0.05), (0.05, 0.05), (0.05, -0.05), (-0.05, -0.05)]
    for i in range(4):
        j = (i + 1) % 4
        k.quad([(base[i][0], 7.20, base[i][1]), (base[j][0], 7.20, base[j][1]), (tip[j][0], 7.90, tip[j][1]), (tip[i][0], 7.90, tip[i][1])], p["cuproof"].uv())
    if far:
        oh.bake(k, strength=0.25, inset=1.2)
        return k
    k.down(-0.78, 0.78, -0.78, 0.78, 7.20, tr)
    brass = p["brass"].uv()
    for a, c in (((-0.07, 0.0), (0.07, 0.0)), ((0.0, 0.07), (0.0, -0.07))):
        q = [(a[0], 7.86, a[1]), (c[0], 7.86, c[1]), (c[0] * 0.05, 8.25, c[1] * 0.05), (a[0] * 0.05, 8.25, a[1] * 0.05)]
        k.quad(q, brass)
        k.quad([q[1], q[0], q[3], q[2]], brass)
    # the frieze, all the way round
    k.box(-3.58, 3.58, 3.44, 3.60, S, S + 0.08, tr, "SUDEW")
    k.box(-3.58, 3.58, 3.44, 3.60, -S - 0.08, -S, tr, "NUDEW")
    k.box(W, W + 0.08, 3.44, 3.60, -S, S, tr, "ED")
    k.box(-W - 0.08, -W, 3.44, 3.60, -S, S, tr, "WD")
    for x in (-W, W):                                                # corner boards
        for z in (-S, S):
            k.box(x - 0.07, x + 0.07, FLOOR, 3.44, z - 0.07, z + 0.07, tr, ("E" if x > 0 else "W") + ("S" if z > 0 else "N"))
    # the alley front
    k.box(-1.64, 1.64, 2.63, 2.79, S, S + 0.11, tr, "SEWUD")
    for x in (-1.56, 1.56):
        k.box(x - 0.06, x + 0.06, FLOOR, 2.63, S, S + 0.07, tr, "SEW")
    for side, name in ((-1, "leafa"), (1, "leafb")):
        cx = side * 2.34
        k.box(cx - 0.73, cx + 0.73, FLOOR, 2.58, S, S + 0.09, p[name].uv(), "SEWU", uvs={"E": tr, "W": tr, "U": tr})
    k.box(-0.79, 0.79, 3.62, 3.73, S, S + 0.15, tr, "SEWUD")
    k.box(-0.80, 0.80, 5.22, 5.36, S, S + 0.15, tr, "SEWUD")
    k.box(-0.08, 0.08, 5.55, 5.73, S, S + 0.86, p["timber"].uv(), "SEWUD")
    k.box(-0.06, 0.06, 5.31, 5.55, S + 0.62, S + 0.84, p["iron"].uv(), "NSEWD")
    k.box(-2.05, -1.85, 2.84, 3.14, S, S + 0.17, p["iron"].uv(), "SEWUD")
    if not st["shop"]:
        oh.hoop(k, p, "south", 0.0, 2.95, S)
    # the alley apron
    ap = p["apron"].uv()
    k.quad([(-1.9, 0.01, S + 0.70), (1.9, 0.01, S + 0.70), (1.9, FLOOR, S), (-1.9, FLOOR, S)], ap)
    edge = p["concrete"].uv()
    k.south(-1.9, 1.9, -0.12, 0.01, S + 0.70, edge)
    k.quad([(1.9, -0.12, S + 0.70), (1.9, -0.12, S), (1.9, FLOOR, S), (1.9, 0.01, S + 0.70)], edge)
    k.quad([(-1.9, -0.12, S), (-1.9, -0.12, S + 0.70), (-1.9, 0.01, S + 0.70), (-1.9, FLOOR, S)], edge)
    # sills and hoods: what throws a shadow
    for z in SIDE_WINDOWS:
        for x, side in ((W, "E"), (-W, "W")):
            a, c = sorted((x, x + (0.11 if x > 0 else -0.11)))
            k.box(a, c, 1.06, 1.15, z - 0.63, z + 0.63, tr, side + "NSUD")
            k.box(a, c, 2.40, 2.52, z - 0.64, z + 0.64, tr, side + "NSUD")
    for mid, half, y0, y1 in ((1.35, 0.63, 1.15, 2.40), (0.0, 0.56, 4.00, 5.10)):
        k.box(mid - half, mid + half, y0 - 0.09, y0, -S - 0.11, -S, tr, "NEWUD")
        k.box(mid - half - 0.01, mid + half + 0.01, y1, y1 + 0.12, -S - 0.11, -S, tr, "NEWUD")
    k.box(-2.20, -1.00, 2.23, 2.37, -S - 0.10, -S, tr, "NEWUD")      # over the yard door
    k.box(-2.20, -1.00, BASE, FLOOR, -S - 0.45, -S, edge, "NEWU")    # its step
    k.box(-2.44, -2.26, 1.80, 2.10, -S - 0.14, -S, p["iron"].uv(), "NEWUD")        # the yard lamp
    if st["shop"]:                                                   # the stove's pipe, out through the roof, and its cap
        pipe = p["pipe"].uv()
        k.box(2.05, 2.27, 4.90, 6.25, -1.95, -1.73, pipe, "NSEW")
        k.box(1.98, 2.34, 6.25, 6.33, -2.02, -1.66, pipe, "NSEWUD")
        k.box(1.96, 2.36, 4.86, 5.02, -2.04, -1.64, p["iron"].uv(), "NSEWU")
    else:
        k.box(-0.75, 0.75, 3.74, 4.02, S + 0.10, S + 0.34, p["flowers"].uv(), "SEWUD",
              uvs={"U": p["green"].uv(), "D": p["timber"].uv(), "E": p["timber"].uv(), "W": p["timber"].uv()})
        unit = p["unit"].uv()
        k.box(-0.30, 0.30, 3.98, 4.40, -S - 0.36, -S, unit, "NEWUD", uvs={"N": p["grille"].uv()})
        for x in (-0.22, 0.18):
            k.box(x, x + 0.04, 3.66, 3.98, -S - 0.30, -S - 0.26, p["iron"].uv(), "NSEW")
        k.box(-0.95, -0.62, 1.05, 1.32, -S - 0.18, -S, p["box"].uv(), "NEWUD")
    k.start_inside()
    oh.floor(k, p["floor"], -IX, IX, -IZ, IZ, FLOOR, big=3.8)
    k.up(-1.5, 1.5, IZ, S, FLOOR, p["apron"].uv(0, 0, 3.0, 0.22))     # the two thresholds
    k.up(-2.08, -1.12, -S, -IZ, FLOOR, p["apron"].uv(0, 0, 0.96, 0.22))
    oh.floor(k, p["ceiling"], -IX, IX, -IZ, IZ, CEIL, big=3.3, down=True)
    inner_wall(k, p["inback"], "south", -IZ, IX, [YARD])
    inner_wall(k, p["infront"], "north", IZ, IX, [CAR])
    inner_wall(k, p["inwest"], "east", -IX, IZ)
    inner_wall(k, p["ineast"], "west", IX, IZ)
    oh.jambs(k, tr, "south", -1.5, 1.5, FLOOR, 2.63, S, S - IZ)
    oh.jambs(k, tr, "north", -2.08, -1.12, FLOOR, 2.23, -S, S - IZ)
    wood = p["timber"].uv()
    for z in (-2.4, -0.8, 0.8, 2.4):                                  # joists under the loft
        k.box(-IX, IX, 2.91, CEIL, z - 0.07, z + 0.07, wood, "NSD")
    for z in (-1.20, -0.64):                                          # the ladder
        k.box(-IX + 0.05, -IX + 0.11, FLOOR, CEIL, z - 0.04, z + 0.04, wood, "ENS")
    for i in range(7):
        y = 0.50 + i * 0.36
        k.box(-IX + 0.07, -IX + 0.12, y - 0.025, y + 0.025, -1.16, -0.68, wood, "EUD")
    oh.leaf(k, p["yard"], "z", -2.04, -3.75, -2.85, 0.09, 2.19, 0.03, -2.85)
    k.box(1.0, 3.2, FLOOR, 0.98, -3.70, -2.98, p["bench"].uv(), "SEWU", uvs={"U": p["top"].uv(), "E": wood, "W": wood})
    iron = p["iron"].uv()
    k.box(1.15, 1.35, 0.98, 1.14, -3.14, -2.96, iron, "NSEWU")        # a vise, or what a lodger's family left on it
    k.box(1.21, 1.29, 1.02, 1.07, -2.96, -2.80, iron, "SEWUD")
    k.box(2.55, 2.95, 0.98, 1.20, -3.55, -3.25, p["box"].uv(), "NSEWU")
    oh.bake(k, strength=0.5, inset=0.7,
            inside=lambda q: 0.98 if abs(q[0]) < IX + 0.005 and abs(q[2]) < IZ + 0.005 and 0.0 < q[1] < CEIL + 0.02 else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_carriage_house", STYLES, paint, model, "The painted carriage house, a repair shop or a let room.")
