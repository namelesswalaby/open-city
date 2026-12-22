"""The painted one-car garage: today's `kit_garage` (4.2 x 6.4 m, eaves 2.75 m, ridge 4.20 m, a drive-in doorway 2.72 x
2.25 m and a side door) drawn the painted way. Three households.

    kit_garage_painted      everything has a place: bins with labels, bikes on hooks, a hose reel, a swept floor
    kit_garage_painted_b    a car that is nearly finished, and has been for years: primer, hubcaps, a spare door, oil
    kit_garage_painted_c    where a band practises: foam on the walls, a drum kit, blankets over the windows, a flyer

Same doorways, floor and solid shape as today's model, which is not changed, so a car drives in as it did. What hangs or
stands against a wall is paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_garage_painted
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

W, S, BASE, FLOOR, EAVE, RIDGE = 2.1, 3.2, -0.10, 0.08, 2.75, 4.20
IX, IZ = 1.90, 3.00
LOW = RIDGE - IX * (RIDGE - EAVE) / W
CAR = (0.0, 2.72, FLOOR, 2.33)                # the drive-in doorway: middle, width, sill, head
SIDE_DOOR = (1.15, 1.00, FLOOR, 2.18)         # in the west wall, along z

STYLES = {
    "": dict(seed=5101, kind="tidy", wall="#dcd5c0", trim="#f0ede2", door="#4c6456", roof="#4a4e52"),
    "_b": dict(seed=5113, kind="car", wall="#8c9ca3", trim="#d6d0c0", door="#8a3f30", roof="#5b4a42"),
    "_c": dict(seed=5129, kind="band", wall="#8b6f86", trim="#d9d2c4", door="#c7953a", roof="#3f4348"),
}
FLAT = ("#d8482f", "#3f6fb0", "#e0a92e", "#4f8c44", "#d9d2bc")


def wall(w, st, eave=None):
    kind = st["kind"]
    w.boards(st["wall"], 0.19, {"tidy": 0.1, "car": 0.6, "band": 0.35}[kind])
    if kind == "car":
        w.peel(0.2)
    r = w.r
    m = w.box(w.a0, w.a1, BASE, 0.20)
    r.fill("#98958c", m)
    r.shade(m * r.noise(0.4, 0.2), STAIN, 0.45)
    w.band(0.20, 0.27, st["trim"])
    w.corners(st["trim"], 0.14, EAVE)
    if eave:
        w.grime(eave, 0.3 if kind == "tidy" else 0.6, 0.0)


def vent(w, st, y):
    r, x, b = w.r, w.x(0.0), y - w.y0
    r.shade(r.box(x - 0.22, b - 0.31, x + 0.31, b + 0.24), SOOT, 0.5)
    r.fill(st["trim"], r.box(x - 0.26, b - 0.27, x + 0.26, b + 0.27))
    r.fill("#26282a", r.box(x - 0.18, b - 0.19, x + 0.18, b + 0.19))
    for i in range(4):
        r.fill("#8d8a80", r.box(x - 0.18, b - 0.17 + i * 0.1, x + 0.18, b - 0.13 + i * 0.1))


def flyer(r, x, y):
    r.fill("#f0e8d0", r.box(x, y, x + 0.42, y + 0.56))
    r.fill("#d8482f", r.oval(x + 0.21, y + 0.36, 0.13, 0.13))
    r.fill("#1f2430", r.oval(x + 0.21, y + 0.36, 0.05, 0.05))
    for q, a in ((0.15, 0.34), (0.08, 0.28)):
        r.fill("#2b2825", r.box(x + 0.21 - a / 2, y + q, x + 0.21 + a / 2, y + q + 0.035))


def front(w, st):
    wall(w, st)
    r = w.r
    w.doorway(CAR[0], CAR[1], CAR[2], CAR[3], st, "car doorway", hall="#4b4034")
    r.shade(w.box(-W, W, 3.55, RIDGE), SOOT, 0.12)
    vent(w, st, 3.40)
    if st["kind"] == "tidy":
        oh.number(w, "24", 1.75, 1.62, "#2b2825", 0.22)
    elif st["kind"] == "car":
        a, b = w.span(-0.85, 0.85)
        q = r.cut(a, 2.56 - w.y0, b, 2.98 - w.y0, "sign")
        q.fill("#e8e0c8")
        q.letters("NO PARKING", 0.85, 0.12, 0.18, "#8c2f22", thick=0.22, thin=0.13, serif=False)
        q.shade(op.ramp(q.noise(0.3, 0.2), 0.5, 0.8), RUST, 0.6)
        w.drips(((-0.8, 2.56, 0.8), (1.6, 2.5, 1.0), (-1.75, 3.0, 0.7)))
    else:
        flyer(r, w.x(1.52), 1.15 - w.y0)
        flyer(r, w.x(-1.94), 1.35 - w.y0)
        oh.fairy(w, -1.5, 1.5, 2.62)


def back(w, st):
    wall(w, st)
    vent(w, st, 3.40)
    hang = {"tidy": "roller:0.3", "car": "card", "band": "sheet:tartan"}[st["kind"]]
    w.window(0.0, 1.15, 2.12, 0.96, dict(trim=st["trim"], cloth="#c9bd9c"), hang, (), name="back window", cross=True)
    w.drips(((0.45, 1.0, 0.6), (-1.4, 3.0, 1.0)))


def east(w, st):
    wall(w, st, EAVE)
    r = w.r
    kind = st["kind"]
    hang, life = {"tidy": ("none", ("plant",)), "car": ("none", ("bottles",)), "band": ("sheet:stars", ())}[kind]
    w.window(0.0, 1.15, 2.12, 0.96, dict(trim=st["trim"], cloth="#c9bd9c"), hang, life, name="side window", cross=True)
    if kind == "tidy":
        c, q = w.x(1.9), 1.05 - w.y0                                 # the hose, wound up
        for g in (0.30, 0.24, 0.18):
            r.fill("#3f7a45", r.oval(c, q, g, g))
            r.fill(mix(st["wall"], "#000000", 0.25), r.oval(c, q, g - 0.03, g - 0.03))
        r.fill("#7a5b3e", r.box(c - 0.06, q + 0.22, c + 0.06, q + 0.38))
        w.pipe(-3.0, 0.2, EAVE - 0.05)
    elif kind == "car":
        for i, z in enumerate((-2.2, -1.35)):                        # tyres that will do for somebody
            c = w.x(z)
            for j in range(3 - i):
                q = r.box(c - 0.36, 0.22 + j * 0.25 - w.y0, c + 0.36, 0.44 + j * 0.25 - w.y0)
                r.fill("#232222", q)
                r.shade(r.box(c - 0.36, 0.22 + j * 0.25 - w.y0, c + 0.36, 0.28 + j * 0.25 - w.y0), NIGHT, 0.7)
        w.pipe(3.0, 0.2, EAVE - 0.05, "#7d6a58")
        w.drips(((1.4, 2.7, 1.4), (2.3, 2.7, 0.9)))
    else:
        flyer(r, w.x(1.5), 1.0 - w.y0)
        flyer(r, w.x(2.05), 1.1 - w.y0)
        r.fill("#e85aa0", r.line(w.x(-1.2), 0.9 - w.y0, w.x(-2.2), 1.5 - w.y0, 0.07), 0.8)     # chalk and paint, an arrow
        r.fill("#e85aa0", r.line(w.x(-2.2), 1.5 - w.y0, w.x(-1.9), 1.5 - w.y0, 0.07), 0.8)
        r.fill("#e85aa0", r.line(w.x(-2.2), 1.5 - w.y0, w.x(-2.1), 1.2 - w.y0, 0.07), 0.8)
        w.pipe(-3.0, 0.2, EAVE - 0.05)


def west(w, st):
    wall(w, st, EAVE)
    r = w.r
    w.doorway(SIDE_DOOR[0], SIDE_DOOR[1], SIDE_DOOR[2], SIDE_DOOR[3], st, "side doorway", hall="#4b4034")
    oh.lantern(w, 0.25, 2.0)
    if st["kind"] == "tidy":
        oh.meter(w, -1.0, 1.2)
        oh.ivy(w, -3.1, -1.9, 0.0, 2.3)
    elif st["kind"] == "car":
        a = w.box(-2.4, -0.9, 0.5, 1.75)
        r.fill("#8c8f8c", a)
        r.shade(a * ((r.X / 0.1) % 1 < 0.4), SOOT, 0.4)
        r.fill(RUST, a * op.ramp(r.noise(0.25, 0.3), 0.45, 0.75), 0.65)
    else:
        oh.meter(w, -1.0, 1.2)
        x, y = w.x(-2.2), 1.3 - w.y0
        r.fill("#f2dc8c", r.oval(x, y, 0.42, 0.42), 0.9)             # their mark, sprayed
        r.fill(st["wall"], r.oval(x, y, 0.33, 0.33))
        r.fill("#f2dc8c", r.poly([(x + 0.10, y + 0.46), (x - 0.18, y - 0.04), (x + 0.02, y - 0.02), (x - 0.10, y - 0.46), (x + 0.20, y + 0.06), (x, y + 0.04)]))


# ------------------------------------------------------------------ indoors
def studs(r, st):
    kind = st["kind"]
    oh.planks(r, {"tidy": "#a08462", "car": "#7d6a55", "band": "#6b5a58"}[kind], 0.2)
    r.shade(r.noise(1.0, 1.1), STAIN, {"tidy": 0.2, "car": 0.55, "band": 0.35}[kind])
    for x in op.np.arange(0.05, r.mw, 0.9):
        r.shade(r.box(x + 0.09, 0, x + 0.13, r.mh), NIGHT, 0.45)
        r.fill("#a98a62", r.box(x, 0, x + 0.09, r.mh), 0.7)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.4), SOOT, 0.5)


def foam(r, x0, y0, x1, y1):
    m = r.box(x0, y0, x1, y1)
    r.fill("#383640", m)
    r.light(m * (((r.X + r.Y) / 0.16) % 1 < 0.5) * (((r.X - r.Y) / 0.16) % 1 < 0.5), "#8a86a0", 0.35)
    r.shade(m * (((r.X + r.Y) / 0.16) % 1 > 0.5) * (((r.X - r.Y) / 0.16) % 1 > 0.5), NIGHT, 0.55)


def bins(r, x, y, n, labels=True):
    for i in range(n):
        a = x + i * 0.55
        r.fill(FLAT[i % 5], r.box(a, y, a + 0.48, y + 0.34))
        r.fill("#c9cccc", r.box(a - 0.01, y + 0.34, a + 0.49, y + 0.40))
        if labels:
            r.fill("#f6f1e2", r.box(a + 0.12, y + 0.12, a + 0.36, y + 0.22))
        r.shade(r.box(a, y, a + 0.48, y + 0.05), NIGHT, 0.5)


def bike(r, x, y, colour):
    for c in (x, x + 0.95):
        r.fill("#232222", r.oval(c, y, 0.30, 0.30))
        r.fill("#8c7a62", r.oval(c, y, 0.25, 0.25))
    for a, b, d, e in ((0, 0, 0.42, 0.38), (0.42, 0.38, 0.82, 0.38), (0.82, 0.38, 0.95, 0), (0, 0, 0.5, 0), (0.5, 0, 0.42, 0.38), (0.5, 0, 0.82, 0.38)):
        r.fill(colour, r.line(x + a, y + b, x + d, y + e, 0.045))
    r.fill("#232222", r.box(x + 0.32, y + 0.40, x + 0.52, y + 0.46))


def drums(r, x):
    r.fill("#b0303a", r.oval(x, 0.45, 0.42, 0.42))
    r.fill("#e9e4d6", r.oval(x, 0.45, 0.34, 0.34))
    r.fill("#2b2825", r.oval(x, 0.45, 0.09, 0.09))
    for dx, y, w, h in ((-0.55, 0.62, 0.22, 0.14), (0.52, 0.55, 0.25, 0.30), (-0.24, 0.92, 0.20, 0.12), (0.24, 0.92, 0.20, 0.12)):
        r.fill("#b0303a", r.box(x + dx - w, y, x + dx + w, y + h))
        r.fill("#c9cccc", r.box(x + dx - w, y + h - 0.035, x + dx + w, y + h + 0.015))
        r.fill("#8a8f8f", r.line(x + dx, y, x + dx, 0.0, 0.025))
    for dx, y in ((-0.85, 1.25), (0.85, 1.35)):
        r.fill("#8a8f8f", r.line(x + dx, y, x + dx, 0.0, 0.025))
        r.fill("#d9b04a", r.poly([(x + dx - 0.30, y - 0.02), (x + dx, y + 0.06), (x + dx + 0.30, y - 0.02), (x + dx, y - 0.01)]))


def inner_window(r, st, u, hang):
    q = r.cut(u - 0.58, 1.05 - FLOOR, u + 0.58, 2.22 - FLOOR, "window indoors %d" % round(u * 100))
    oh.daylight(q, dict(trim=st["trim"], cloth="#c9bd9c"), hang)


def indoors(s, st, p):
    kind = st["kind"]
    hang = {"tidy": None, "car": None, "band": "sheet:tartan"}[kind]
    r = p["inback"] = s.place(152, 164, 2 * IX, RIDGE - FLOOR, name="back wall indoors")    # u = x + IX
    studs(r, st)
    if kind == "band":
        foam(r, 0.15, 0.9, 1.25, 2.4)
        foam(r, 2.55, 0.9, 3.65, 2.4)
    inner_window(r, st, IX, hang)
    if kind == "tidy":
        r.fill("#c09a66", r.box(0.3, 2.35, 3.5, 2.41))
        bins(r, 0.45, 2.41, 5)
        r.fill("#c9a14e", r.line(0.45, 0.95, 0.55, 2.0, 0.05))       # the broom
        r.fill("#b08b5a", r.poly([(0.25, 0.95), (0.70, 0.95), (0.60, 1.20), (0.36, 1.20)]))
    elif kind == "car":
        for i in range(5):
            x, y = 0.55 + i * 0.66, 2.65 + 0.2 * (i % 2)
            r.fill("#c4c9ca", r.oval(x, y, 0.22, 0.22))
            r.fill("#6f7476", r.oval(x, y, 0.13, 0.13))
            r.fill("#e3e6e4", r.oval(x, y, 0.05, 0.05))
        r.fill("#b59a6c", r.box(2.6, 1.05, 3.6, 2.0))
        for i in range(5):
            r.fill("#aab0b0", r.line(2.72 + i * 0.17, 1.9, 2.72 + i * 0.17, 1.3 + i * 0.07, 0.04))
    r = p["infront"] = s.place(56, 60, 2 * IX, RIDGE - FLOOR, name="front wall indoors")
    studs(r, st)
    deep, high = 2 * IZ, LOW - FLOOR
    r = p["ineast"] = s.place(232, 104, deep, high, name="east wall indoors")    # u = z + IZ: the doors at the right
    studs(r, st)
    if kind == "band":
        foam(r, 0.3, 0.5, 2.3, 2.3)
        foam(r, 3.7, 0.5, 5.2, 2.3)
    inner_window(r, st, IZ, hang)
    if kind == "tidy":
        bike(r, 0.55, 1.65, "#a8472f")
        bike(r, 3.95, 1.65, "#3f6fb0")
        bins(r, 3.8, 0.0, 4)
        bins(r, 0.3, 0.0, 3)
    elif kind == "car":
        r.fill("#8c2f22", r.poly([(0.3, 0.05), (1.75, 0.05), (1.75, 1.05), (1.35, 1.55), (0.45, 1.55), (0.3, 1.05)]))    # a spare door
        r.fill("#8fa6b0", r.poly([(0.45, 1.10), (1.55, 1.10), (1.28, 1.45), (0.55, 1.45)]))
        r.fill("#c9cccc", r.box(1.40, 0.82, 1.62, 0.90))
        r.fill("#8d8a80", r.poly([(3.9, 0.0), (5.6, 0.0), (5.5, 1.15), (4.0, 1.25)]))   # and a bonnet in primer
        r.shade(r.line(4.75, 0.1, 4.75, 1.1, 0.04), NIGHT, 0.4)
        r.fill("#b08b5a", r.box(2.2, 2.0, 3.6, 2.06))
        for i in range(6):
            r.fill(FLAT[i % 5], r.box(2.28 + i * 0.21, 2.06, 2.44 + i * 0.21, 2.30))
    else:
        r.fill("#1f2430", r.box(0.45, 1.82, 2.35, 2.32))             # the banner
        r.letters("LATE BUS", 1.40, 1.93, 0.27, "#f2dc8c", thick=0.22, thin=0.13, serif=False)
        drums(r, 1.3)
        for x in (4.0, 4.45):                                        # guitars on hooks
            r.fill("#a5602c" if x < 4.2 else "#3f6fb0", r.oval(x, 1.05, 0.17, 0.20))
            r.fill("#a5602c" if x < 4.2 else "#3f6fb0", r.oval(x, 1.32, 0.12, 0.13))
            r.fill("#3c2616", r.box(x - 0.025, 1.4, x + 0.025, 2.05))
    r = p["inwest"] = s.place(232, 104, deep, high, name="west wall indoors")    # u = IZ - z: the doors at the left
    studs(r, st)
    if kind == "band":
        foam(r, 0.3, 0.5, 1.3, 2.3)
        foam(r, 3.4, 0.5, 5.7, 2.3)
        r.fill("#6a3f3a", r.box(3.6, 0.0, 5.4, 0.75))                # the settee everyone sleeps on
        r.fill("#55322e", r.box(3.6, 0.40, 5.4, 0.46))
    elif kind == "tidy":
        r.fill("#c09a66", r.box(3.2, 1.55, 5.7, 1.61))
        bins(r, 3.3, 1.61, 4)
        for i, x in enumerate((3.4, 3.8, 4.2, 4.6)):
            r.fill("#c89a5c", r.line(x, 0.35, x, 1.40, 0.045))
            r.fill("#8f9494", r.box(x - 0.14 + 0.02 * i, 0.20, x + 0.14 - 0.02 * i, 0.40))
    else:
        r.fill("#8c3b34", r.box(3.4, 0.0, 4.7, 1.0))                 # the big tool chest
        for y in (0.15, 0.42, 0.69):
            r.fill("#c9cccc", r.box(3.6, y + 0.14, 4.5, y + 0.17))
        r.fill("#d9a13f", r.line(5.0, 2.3, 5.0, 1.4, 0.05))          # the hoist's chain
        r.fill("#8a8f8f", r.box(4.85, 1.2, 5.15, 1.42))


def paint(st, png):
    kind = st["kind"]
    s = Sheet(512, 800, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -W, W, BASE, RIDGE, 210, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", -W, W, BASE, RIDGE, 168, "back")
    back(p["back"], st)
    p["east"] = Wall(s, "east", -S, S, BASE, EAVE, 232, "east side")
    east(p["east"], st)
    p["west"] = Wall(s, "west", -S, S, BASE, EAVE, 232, "west side")
    west(p["west"], st)
    r = p["roof"] = s.place(240, 102, 7.12, 2.99, name="roof")
    oh.roofing(r, st["roof"], row=0.21, mend=2 if kind == "car" else 0, moss=0.4 if kind == "car" else 0.1)
    r.shade(r.box(0, r.mh - 0.14, r.mw, r.mh), NIGHT, 0.3)
    r = p["under"] = s.place(56, 56, 2.4, 2.4, name="under the roof")
    oh.planks(r, "#8a6c4c", 0.22)
    for x in (0.3, 1.1, 1.9):
        r.shade(r.box(x, 0, x + 0.12, r.mh), NIGHT, 0.45)
    indoors(s, st, p)
    r = p["floor"] = s.place(96, 150, 3.8, 6.0, name="floor")
    r.fill("#908c83")
    r.mottle(0.9, 0.9, 0.12)
    r.shade(op.ramp(r.noise(0.55, 0.55), 0.58, 0.8), "#3a3028", {"tidy": 0.15, "car": 0.85, "band": 0.25}[kind])
    if kind == "tidy":
        for x in (0.6, 3.2):
            r.fill("#e0c24a", r.box(x - 0.04, 1.2, x + 0.04, 5.6), 0.7)
    elif kind == "car":
        r.shade(r.oval(1.9, 3.4, 0.55, 0.8, 0.5), NIGHT, 0.7)
    else:
        r.fill("#8c3b34", r.box(0.7, 2.6, 3.1, 5.6))                 # a rug off somebody's landing
        r.fill("#d9c27a", op.np.maximum(r.box(0.82, 2.72, 2.98, 5.48) - r.box(0.90, 2.80, 2.90, 5.40), 0))
        r.mottle(0.4, 0.4, 0.15)
        for a, b, d, e in ((0.9, 5.0, 2.0, 4.0), (2.0, 4.0, 1.6, 2.2), (2.8, 5.2, 3.2, 3.0)):
            r.fill("#1f1e1e", r.line(a, b, d, e, 0.035))
    r = p["bench"] = s.place(96, 36, 2.48, 0.87, name="bench front")
    if kind == "band":
        r.fill("#232226")
        for a in (0.04, 0.86, 1.68):                                 # amplifiers, three of them
            r.fill("#4a4850", r.box(a + 0.04, 0.05, a + 0.72, 0.62))
            r.shade((r.box(a + 0.04, 0.05, a + 0.72, 0.62)) * ((r.X / 0.06) % 1 < 0.5), NIGHT, 0.4)
            r.fill("#c8a045", r.box(a + 0.04, 0.66, a + 0.72, 0.80))
            for i in range(4):
                r.fill("#232226", r.oval(a + 0.16 + i * 0.15, 0.73, 0.035, 0.035))
    else:
        oh.planks(r, "#8a6440" if kind == "tidy" else "#6a5238", 0.15)
        for a in (0.10, 0.90, 1.70):
            r.raised(a, 0.45, a + 0.68, 0.76, 0.03, sunk=True)
            r.fill("#c9a14e", r.box(a + 0.26, 0.60, a + 0.42, 0.64))
            r.shade(r.box(a, 0.06, a + 0.68, 0.38), NIGHT, 0.6)
        r.shade(r.box(0, 0.79, 2.48, 0.82), NIGHT, 0.6)
    r = p["top"] = s.place(96, 28, 2.48, 0.72, name="bench top")
    oh.planks(r, "#a07c52" if kind != "band" else "#232226", 0.18, 0.8)
    if kind == "car":
        r.shade(op.ramp(r.noise(0.3, 0.2), 0.5, 0.75), "#3a2c20", 0.7)
    for x, c in ((0.25, "#55585a"), (0.75, "#a8472f"), (1.35, "#d9d2bc"), (1.95, "#3f6fb0")):
        r.fill(c, r.box(x, 0.2, x + (0.3 if kind != "tidy" else 0.22), 0.46))
    r = p["stowed"] = s.place(84, 66, 2.66, 2.15, name="garage door, rolled up")
    r.fill(st["door"])
    for y in (0.0, 0.54, 1.08, 1.61):
        r.raised(0.06, y + 0.05, 2.60, y + 0.50, 0.04)
    r.shade(r.noise(0.6, 0.6), STAIN, 0.4)
    for x in (0.0, 2.58):
        r.fill("#3a3c40", r.box(x, 0, x + 0.08, 2.15))
    r = p["leaf"] = s.place(36, 86, 0.88, 2.06, name="side door")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], glass=kind != "band", lights=False)
    r = p["apron"] = s.place(72, 16, 3.1, 0.6, name="apron")
    r.fill("#8c8980")
    r.mottle(0.5, 0.5, 0.15)
    r.shade(op.ramp(r.noise(0.5, 0.3), 0.55, 0.8), NIGHT, 0.5 if kind == "car" else 0.2)
    p.update(oh.swatches(s, dict(trim=st["trim"], iron="#2b2d30", lamp="#ffe6a6", dark="#2a2c2e", timber="#7a5a3c", edge="#8c8980")))
    if kind == "tidy":
        s.lamps.clear()
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def gabled(k, r, way, at, holes=()):
    """An inside wall under the roof: a rectangle to where the roof comes down, less the doorway, and the triangle above."""
    from oc_game import wall_pieces
    u = (lambda x: x + IX) if way == "south" else (lambda x: IX - x)
    for a, b, y0, y1 in wall_pieces(-IX, IX, FLOOR, LOW, holes):
        x0, x1 = sorted((u(a), u(b)))
        getattr(k, way)(a, b, y0, y1, at, r.uv(x0, y0 - FLOOR, x1, y1 - FLOOR))
    a0, a1 = (-IX, IX) if way == "south" else (IX, -IX)
    pts = [(a0, LOW, at), (a1, LOW, at), (a1 * 0.015, RIDGE, at), (a0 * 0.015, RIDGE, at)]
    k.quad_uv(pts, [r.uv(u(x), y - FLOOR, u(x), y - FLOOR)[:2] for x, y, _ in pts])


def model(s, p, st, far, hits):
    k = Skin(s)
    tr = p["trim"].uv()
    f, b = p["front"], p["back"]
    f.holed(k, S, () if far else [CAR], top=EAVE)
    f.gable(k, S, EAVE, RIDGE)
    b.holed(k, -S, top=EAVE)
    b.gable(k, -S, EAVE, RIDGE)
    p["east"].flat(k, W, -S, S, BASE, EAVE)
    p["west"].holed(k, -W, () if far else [SIDE_DOOR])
    oh.gable_roof(k, p["roof"], p["trim"], "z", 0.0, -3.56, 3.56, 2.46, 2.631, 4.33, thick=0.13, under=p["under"], far=far, board=0.13)
    ap, edge = p["apron"].uv(), p["edge"].uv()
    k.quad([(-1.55, 0.01, S + 0.55), (1.55, 0.01, S + 0.55), (1.55, FLOOR, S), (-1.55, FLOOR, S)], ap)
    if far:
        oh.bake(k, strength=0.25, inset=0.8)
        return k
    k.south(-1.55, 1.55, -0.12, 0.01, S + 0.55, edge)
    k.quad([(1.55, -0.12, S + 0.55), (1.55, -0.12, S), (1.55, FLOOR, S), (1.55, 0.01, S + 0.55)], edge)
    k.quad([(-1.55, -0.12, S), (-1.55, -0.12, S + 0.55), (-1.55, 0.01, S + 0.55), (-1.55, FLOOR, S)], edge)
    k.box(-0.09, 0.09, 4.33, 4.40, -3.58, 3.58, p["dark"].uv(), "EWU")
    oh.jambs(k, tr, "south", -1.36, 1.36, FLOOR, CAR[3], S, S - IZ)
    oh.jambs(k, tr, "west", SIDE_DOOR[0] - 0.5, SIDE_DOOR[0] + 0.5, FLOOR, SIDE_DOOR[3], -W, W - IX)
    k.box(-0.16, 0.16, 2.46, 2.60, S, S + 0.34, p["iron"].uv(), "SEWUD", uvs={"D": p["lamp"].uv()})    # the lamp over the doors
    k.start_inside()
    k.up(-IX, IX, -IZ, IZ, FLOOR, p["floor"].uv())
    k.up(-1.36, 1.36, IZ, S, FLOOR, p["apron"].uv(0, 0, 2.7, 0.2))    # the two thresholds
    k.up(-W, -IX, SIDE_DOOR[0] - 0.5, SIDE_DOOR[0] + 0.5, FLOOR, p["apron"].uv(0, 0, 1.0, 0.2))
    gabled(k, p["inback"], "south", -IZ)
    gabled(k, p["infront"], "north", IZ, [CAR])
    from oc_game import wall_pieces
    w = p["inwest"]                                                  # faces east, u = IZ - z
    for a, b0, y0, y1 in wall_pieces(-IZ, IZ, FLOOR, LOW, [SIDE_DOOR]):
        k.east(a, b0, y0, y1, -IX, w.uv(IZ - b0, y0 - FLOOR, IZ - a, y1 - FLOOR))
    k.west(-IZ, IZ, FLOOR, LOW, IX, p["ineast"].uv())
    wood = p["timber"].uv()
    for z in (-2.0, -0.2):                                            # tie beams
        k.box(-IX, IX, 2.60, 2.74, z - 0.06, z + 0.06, wood, "NSD")
    k.box(-1.33, 1.33, 2.44, 2.52, 0.48, 2.63, p["trim"].uv(), "NSD", uvs={"D": p["stowed"].uv(), "N": p["iron"].uv(), "S": p["iron"].uv()})
    k.box(-1.24, 1.24, FLOOR, 0.95, -2.98, -2.26, p["bench"].uv(), "SEWU", uvs={"U": p["top"].uv(), "E": wood, "W": wood})
    oh.leaf(k, p["leaf"], "z", -1.85, -0.25, 0.63, 0.10, 2.14, 0.03, -0.25)
    oh.bake(k, strength=0.45, inset=0.6,
            inside=lambda q: 0.98 if abs(q[0]) < IX + 0.005 and abs(q[2]) < IZ + 0.005 and 0.0 < q[1] < RIDGE else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_garage", STYLES, paint, model, "The painted one-car garage, three households.")
