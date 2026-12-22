"""The painted country church: today's `kit_country_church` (a 10 x 16 m white clapboard nave, a bell tower on its
front with an open belfry and a spire to 20 m) drawn the painted way. It belongs to a congregation that is raising
money for its roof: the thermometer by the steps is two thirds red, there is a potluck on Sunday, and somebody has
left a coat on a pew.

Same walls, doors, floor heights and solid shape as today's model, which is not changed: up the steps, through the
tower and the archway, down the aisle between twelve pews to the altar. It has a far copy, <name>_far.

Run with:  python3 art/build.py kit_country_church_painted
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
from oc_painter import NIGHT, SOOT, Sheet, Skin, mix, ramp

W, E, N, S, T = -5.0, 5.0, -8.0, 8.0, 0.28
FL, EAVE, RIDGE, SHAFT = 0.60, 4.90, 8.40, 10.40
TX, TZ1, TCZ = 1.90, 10.80, 9.40
DOOR = (0.0, 1.80, FL, FL + 2.50)
ARCH = (0.0, 2.20, FL, FL + 2.70)
WIN_ZS = (-5.25, -1.75, 1.75, 5.25)
SILL, HEAD = FL + 1.05, FL + 3.55

STYLES = {"": dict(seed=1874, boards="#efece2", trim="#fbfaf5", roof="#3f4448", stone="#8b887f", pew="#6a4428", floor="#82613f", cloth="#f3ead6")}
ST = STYLES[""]
GLASS = ("#2f5f8a", "#c79438", "#8a2f3a", "#3f7a5a", "#6a4a8a")


# ------------------------------------------------------------------ pictures
def lancet(r, x, y0, y1, wide, light=0.0):
    """A pointed stained-glass window in its casing, in the region's own metres."""
    h = y1 - y0
    spring = y1 - 0.55
    pane = lambda g: r.poly([(x - wide / 2 - g, y0 - g), (x + wide / 2 + g, y0 - g), (x + wide / 2 + g, spring), (x, y1 + g * 1.6), (x - wide / 2 - g, spring)])
    r.shade(pane(0.20), SOOT, 0.35)
    r.fill("#fbfaf5", pane(0.14))
    m = pane(0.0)
    r.fill("#27384a", m)
    q = wide / 4
    for i in range(4):
        for j in range(int(h / 0.34) + 1):
            c = GLASS[(i * 2 + j * 3 + (1 if i in (1, 2) else 0)) % len(GLASS)]
            cx = x - wide / 2 + i * q
            r.fill(mix(c, "#ffffff", light), m * r.box(cx + 0.015, y0 + j * 0.34 + 0.015, cx + q - 0.015, y0 + j * 0.34 + 0.325))
    r.fill("#f4d870", m * r.oval(x, spring - 0.25, 0.20, 0.20))
    r.fill("#f8f0d8", m * (r.box(x - 0.035, spring - 0.42, x + 0.035, spring - 0.08) + r.box(x - 0.13, spring - 0.24, x + 0.13, spring - 0.18)))
    r.fill("#fbfaf5", r.box(x - wide / 2 - 0.2, y0 - 0.20, x + wide / 2 + 0.2, y0 - 0.06))
    if not light:                                                              # seen from the street: lit from inside at night
        op.glows(r, x - wide / 2 + 0.02, y0, x + wide / 2 - 0.02, spring + 0.05)


def clad(w, top):
    r = w.r
    r.fill("#fbfaf4")                                                              # white, kept up: it is a church
    r.mottle(1.6, 0.8, 0.05)
    r.shade((r.Y / 0.38) % 1 < 0.09, "#8a8a80", 0.55)
    r.light((r.Y / 0.38) % 1 > 0.90, "#ffffff", 0.4)
    r.shade((1 - ramp(r.Y, FL, FL + 0.7)) * (0.4 + 0.6 * r.noise(0.5, 0.35)), SOOT, 0.35)


def side(w):
    r = w.r
    clad(w, EAVE)
    op.stone(r.cut(0, 0, r.mw, FL, r.name + " stone"), ST["stone"], h=0.3, w=0.6, vary=0.04)
    r.fill("#a9a59b", r.box(0, FL - 0.06, r.mw, FL + 0.06))
    for z in WIN_ZS:
        lancet(r, w.x(z), SILL, HEAD + 0.25, 1.25)
    w.corners(ST["trim"], 0.20, EAVE)
    r.fill(ST["trim"], r.box(0, EAVE - 0.22, r.mw, EAVE))
    w.drips(((-6.9, EAVE - 0.3, 0.8), (-3.4, EAVE - 0.3, 0.6), (0.1, EAVE - 0.3, 0.9), (3.5, EAVE - 0.3, 0.7), (6.9, EAVE - 0.3, 0.8)))


def gable(w, rear):
    r = w.r
    clad(w, RIDGE)
    w.corners(ST["trim"], 0.20, EAVE)
    r.fill(ST["trim"], r.box(0, EAVE - 0.12, r.mw, EAVE + 0.06))
    if rear:
        x = w.x(0.0)
        r.fill("#fbfaf5", r.oval(x, EAVE + 1.65, 0.75, 0.75))
        r.fill("#27384a", r.oval(x, EAVE + 1.65, 0.60, 0.60))
        for i in range(8):
            a = i * math.pi / 4
            r.fill(GLASS[i % 5], r.oval(x + math.cos(a) * 0.36, EAVE + 1.65 + math.sin(a) * 0.36, 0.17, 0.17))
        r.fill("#f4d870", r.oval(x, EAVE + 1.65, 0.16, 0.16))
        op.glows(r, x - 0.40, EAVE + 1.25, x + 0.40, EAVE + 2.05)                  # the rose window
        op.door(r, w.x(-3.3) - 0.52, FL, w.x(-3.3) + 0.52, FL + 2.15, ST["pew"], lights=False)
    else:
        r.fill("#1d1a18", w.box(-1.10, 1.10, FL, FL + 2.70))
    w.drips(((-4.0, EAVE - 0.2, 0.7), (3.8, EAVE - 0.2, 0.9)))


def tower_face(w, front):
    r = w.r
    clad(w, SHAFT)
    w.corners(ST["trim"], 0.18, SHAFT)
    r.fill(ST["trim"], r.box(0, SHAFT - 0.3, r.mw, SHAFT))
    for y in (FL + 3.6, 7.9):
        r.fill(ST["trim"], r.box(0, y, r.mw, y + 0.16))
    x = r.mw / 2
    if front:
        r.fill(ST["trim"], r.box(x - 1.12, FL, x + 1.12, FL + 2.74))
        r.fill(ST["trim"], r.poly([(x - 1.2, FL + 2.72), (x + 1.2, FL + 2.72), (x, FL + 3.45)]))
        r.fill("#c9c4b4", r.poly([(x - 0.86, FL + 2.80), (x + 0.86, FL + 2.80), (x, FL + 3.28)]))
        r.fill("#2a1e16", r.box(x - 0.90, FL, x + 0.90, FL + 2.50))                  # the open door, for the far copy (cut out up close)
        lancet(r, x, 5.40, 7.40, 1.05)
    else:
        lancet(r, x, 5.60, 7.10, 0.60)
    r.fill("#fbfaf5", r.oval(x, 9.2, 0.62, 0.62))                                  # the clock, stopped just before the service
    r.fill("#2a2824", r.oval(x, 9.2, 0.52, 0.52))
    r.fill("#f4f0e0", r.oval(x, 9.2, 0.47, 0.47))
    for i in range(12):
        a = i * math.pi / 6
        r.fill("#2a2824", r.oval(x + math.sin(a) * 0.38, 9.2 + math.cos(a) * 0.38, 0.03, 0.03))
    r.fill("#1d1a18", r.line(x, 9.2, x - 0.30, 9.38, 0.05))
    r.fill("#1d1a18", r.line(x, 9.2, x + 0.02, 9.62, 0.035))


def indoors_wall(r, windows=()):
    """Plaster, a dark panelled dado; `windows` are (x, y0, y1) in its own metres."""
    r.fill("#e6dfcc")
    r.mottle(1.4, 1.2, 0.06)
    r.fill("#7a5a3a", r.box(0, 0, r.mw, FL + 1.0))
    for i in range(int(r.mw / 0.5) + 1):
        r.shade(r.box(i * 0.5, FL, i * 0.5 + 0.05, FL + 0.92), NIGHT, 0.4)
    r.fill("#5a3f28", r.box(0, FL + 0.95, r.mw, FL + 1.06))
    for x, y0, y1 in windows:
        lancet(r, x, y0, y1, 1.25, 0.28)


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    for way in ("west", "east"):
        p[way] = Wall(s, way, N, S, 0.0, EAVE, 560, way + " wall")
        side(p[way])
    for key, way, rear in (("fgable", "south", False), ("rgable", "north", True)):
        p[key] = Wall(s, way, W, E, 0.0, RIDGE, 210, key)
        gable(p[key], rear)
    p["tfront"] = Wall(s, "south", -TX, TX, 0.0, SHAFT, 110, "tower front")
    tower_face(p["tfront"], True)
    p["tside"] = Wall(s, "west", S, TZ1, 0.0, SHAFT, 80, "tower side")
    tower_face(p["tside"], False)
    p["roof"] = s.place(420, 170, 16.9, 6.8, name="roof")
    oh.roofing(p["roof"], st["roof"], row=0.34, mend=1, moss=0.3)
    r = p["spire"] = s.place(40, 200, 0.9, 6.0, name="spire")
    r.fill("#e9e6dc")
    r.shade((r.Y / 0.3) % 1 < 0.12, SOOT, 0.3)
    r.light(r.box(0.1, 0, 0.3, 6.0), "#ffffff", 0.3)
    r.shade(r.noise(0.3, 1.2) ** 2, SOOT, 0.3)
    p["skirt"] = s.place(200, 22, 5.0, 1.1, name="footing")
    op.stone(p["skirt"], st["stone"], h=0.3, w=0.6, vary=0.04)
    r = p["step"] = s.place(80, 20, 2.55, 0.5, name="steps")
    r.fill("#a9a59b")
    r.mottle(0.3, 0.3, 0.2)
    r.shade(r.box(0, 0, 2.55, 0.06), NIGHT, 0.4)
    r = p["louvre"] = s.place(90, 24, 2.46, 0.56, name="belfry skirt")
    r.fill("#f4f2ea")
    for i in range(9):
        r.shade(r.box(0.1 + i * 0.26, 0.1, 0.26 + i * 0.26, 0.44), NIGHT, 0.55)

    # indoors
    r = p["inside"] = s.place(540, 180, 15.44, EAVE, name="nave wall indoors")
    indoors_wall(r, [(z + 7.72, SILL, HEAD + 0.25) for z in WIN_ZS])
    r = p["chancel"] = s.place(260, 135, 9.44, EAVE, name="chancel wall")
    indoors_wall(r)
    x = 4.72
    r.fill("#6a3a2a", r.box(x - 1.7, FL + 1.3, x + 1.7, FL + 3.7), 0.85)            # the hanging behind the altar
    for i in range(12):
        r.fill("#c79438", r.oval(x - 1.55 + i * 0.28, FL + 1.45, 0.07, 0.11))
    r.fill("#4a2c18", r.box(x - 0.09, FL + 1.85, x + 0.09, FL + 3.55) + r.box(x - 0.55, FL + 2.9, x + 0.55, FL + 3.08))
    for d in (-0.75, 0.75):                                                       # the flowers
        r.fill("#c9a23c", r.box(x + d - 0.12, FL + 1.33, x + d + 0.12, FL + 1.75))
        for i, c in enumerate(("#d83a5a", "#f8f0d0", "#f0b020", "#f8f0d0", "#8a4ab0")):
            r.fill(c, r.oval(x + d + (i - 2) * 0.11, FL + 1.88 + 0.08 * (i % 2), 0.11, 0.11))
    r.fill("#3a2616", r.box(x + 2.55, FL + 1.9, x + 3.55, FL + 3.4))                 # the hymn board
    for i, n in enumerate(("112", "47", "263", "9")):
        r.fill("#f4efde", r.box(x + 2.68, FL + 2.98 - i * 0.33, x + 3.42, FL + 3.25 - i * 0.33))
        r.letters(n, x + 3.05, FL + 3.02 - i * 0.33, 0.18, "#2a1c10", thick=0.2, thin=0.18)
    r = p["porch"] = s.place(150, 110, 5.0, 3.6, name="tower walls indoors")
    indoors_wall(r)
    for i, c in enumerate(("#8a3a34", "#35546c", "#6a6a40")):                     # coats on pegs
        x = 0.6 + i * 0.55
        r.fill(c, r.poly([(x - 0.24, FL + 1.1), (x + 0.24, FL + 1.1), (x + 0.12, FL + 2.0), (x - 0.12, FL + 2.0)]))
    r.fill("#f4efde", r.box(3.2, FL + 1.3, 4.3, FL + 2.2))
    r.letters("ROOF FUND", 3.75, FL + 1.95, 0.14, "#5a2a1c", thick=0.2, thin=0.17)
    r.letters("THANK YOU", 3.75, FL + 1.55, 0.13, "#2a4a2a", thick=0.2, thin=0.17)
    r = p["floor"] = s.place(90, 90, 2.4, 2.4, name="floor indoors")
    oh.planks(r, st["floor"], 0.16)
    r = p["carpet"] = s.place(36, 90, 1.75, 4.4, name="carpet")
    r.fill("#7d2724")
    r.fill("#c79438", r.box(0.12, 0, 0.2, 4.4) + r.box(1.55, 0, 1.63, 4.4))
    r.mottle(0.2, 0.3, 0.14)
    r = p["pew"] = s.place(100, 24, 3.1, 0.70, name="pew")
    oh.planks(r, st["pew"], 0.24)
    r = p["coat"] = s.place(36, 24, 0.9, 0.6, name="coat left behind")
    r.fill("#2f5a7a")
    r.shade(r.line(0.1, 0.45, 0.8, 0.2, 0.08) + r.line(0.2, 0.15, 0.6, 0.5, 0.06), NIGHT, 0.45)
    r.fill("#d9a23c", r.oval(0.62, 0.42, 0.05, 0.05))

    # by the steps
    r = p["notice"] = s.place(130, 84, 1.42, 0.96, name="notice board")
    r.fill("#fbfaf5")
    r.fill("#23262a", r.box(0.09, 0.09, 1.33, 0.87))
    r.letters("POTLUCK SUNDAY", 0.71, 0.66, 0.085, "#f4f0e0", thick=0.2, thin=0.17, serif=False)
    r.letters("BRING A DISH", 0.71, 0.45, 0.08, "#e8c860", thick=0.2, thin=0.17, serif=False)
    r.letters("ALL WELCOME", 0.71, 0.22, 0.085, "#f4f0e0", thick=0.2, thin=0.17, serif=False)
    r = p["fund"] = s.place(40, 130, 0.55, 1.70, name="roof fund")
    r.fill("#f4efde")
    r.letters("ROOF", 0.275, 1.48, 0.13, "#7a2a1c", thick=0.22, thin=0.18, serif=False)
    r.fill("#2a2824", r.box(0.19, 0.28, 0.36, 1.40) + r.oval(0.275, 0.24, 0.17, 0.17))
    r.fill("#e9e6dc", r.box(0.22, 0.30, 0.33, 1.37))
    r.fill("#c8302a", r.box(0.22, 0.24, 0.33, 1.02) + r.oval(0.275, 0.24, 0.13, 0.13))
    for i in range(6):
        r.fill("#2a2824", r.box(0.38, 0.45 + i * 0.18, 0.47, 0.47 + i * 0.18))

    p.update(oh.swatches(s, dict(trim=st["trim"], under="#c8c2b2", dark="#1b1d1f", wood=st["pew"], ceiling="#ede8dc", iron="#252729",
                                 brass="#d8ac40", bronze="#6e5630", stone_cap="#a9a59b")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def two(k, pts, uv):
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], uv)


def ring(k, uv, cx, cz, profile, sides, inward=False):
    """Rings of (y, radius) joined: a spire, a bell."""
    pt = lambda i, y, r: (cx + r * math.sin(2 * math.pi * (i + 0.5) / sides), y, cz + r * math.cos(2 * math.pi * (i + 0.5) / sides))
    for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
        for i in range(sides):
            q = [pt(i, y0, r0), pt(i + 1, y0, r0), pt(i + 1, y1, r1), pt(i, y1, r1)]
            k.quad([q[1], q[0], q[3], q[2]] if inward else q, uv)


def outside(k, p, far):
    tr, sk = p["trim"].uv(), p["skirt"]
    for way, at in (("west", W), ("east", E)):
        p[way].flat(k, at, N, S, 0.0, EAVE)
    f, b = p["fgable"], p["rgable"]
    f.holed(k, S, () if far else [ARCH], a=W, b=-TX, bottom=0.0, top=EAVE)
    f.holed(k, S, () if far else [ARCH], a=TX, b=E, bottom=0.0, top=EAVE)
    if not far:
        f.gable(k, S, EAVE, RIDGE)
        b.flat(k, N, W, E, 0.0, EAVE)
        b.gable(k, N, EAVE, RIDGE)
    else:
        f.gable(k, S, EAVE, RIDGE)
        b.flat(k, N, W, E, 0.0, EAVE)
        b.gable(k, N, EAVE, RIDGE)
    oh.gable_roof(k, p["roof"], p["trim"], "z", 0.0, -8.45, 8.45, 5.48, 4.564, 8.56, thick=0.16, far=far, board=0.24)
    # the tower
    t, ts = p["tfront"], p["tside"]
    t.holed(k, TZ1, () if far else [DOOR], bottom=0.0, top=SHAFT)
    k.west(S, TZ1, FL, SHAFT, -TX, ts.uv(S, TZ1, FL, SHAFT))
    k.east(S, TZ1, FL, SHAFT, TX, ts.uv(S, TZ1, FL, SHAFT))
    k.north(-TX, TX, EAVE, SHAFT, S, ts.uv(S, TZ1, EAVE, SHAFT))
    k.box(-2.08, 2.08, SHAFT, SHAFT + 0.28, TCZ - 1.58, TCZ + 1.58, tr, "SEW" if far else "NSEWUD")
    # the belfry
    bot, top = SHAFT + 0.28, 13.10
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 1.02, TCZ + sz * 1.02
            k.box(x - 0.18, x + 0.18, bot, top, z - 0.18, z + 0.18, tr, ("S" if sz > 0 else "N") if far else "NSEW")
    lv = p["louvre"].uv()
    if not far:
        k.box(-1.23, 1.23, bot, bot + 0.56, TCZ - 1.23, TCZ + 1.23, lv, "NSEWU", uvs={"U": p["under"].uv()})
    k.box(-1.38, 1.38, top, top + 0.32, TCZ - 1.38, TCZ + 1.38, tr, "SEW" if far else "NSEWUD")
    if not far:
        ring(k, p["bronze"].uv(), 0.0, TCZ, ((bot + 0.88, 0.52), (bot + 1.05, 0.44), (bot + 1.50, 0.30), (bot + 1.74, 0.10)), 8)
        k.box(-0.80, 0.80, bot + 1.75, bot + 1.89, TCZ - 0.08, TCZ + 0.08, p["wood"].uv(), "NSUD")
    ring(k, p["spire"].uv(), 0.0, TCZ, ((13.42, 1.18), (19.35, 0.04)) if far else ((13.42, 1.18), (14.07, 1.06), (19.35, 0.04)), 4 if far else 8)
    br = p["brass"].uv()
    k.box(-0.05, 0.05, 19.30, 20.54, TCZ - 0.05, TCZ + 0.05, br, "NSEW")
    k.box(-0.38, 0.38, 20.14, 20.23, TCZ - 0.04, TCZ + 0.04, br, "NS" if far else "NSEWUD")
    # the footing under the tower and the steps
    if far:
        k.south(-TX - 0.08, TX + 0.08, 0.0, FL, TZ1 + 0.08, sk.uv(0, 0, 4.0, 0.6))
        return
    k.box(-TX - 0.08, TX + 0.08, -0.5, FL, S, TZ1 + 0.08, sk.uv(0, 0, 4.0, 1.1), "SEW")
    for way, a, c, at in (("west", N, S, W - 0.08), ("east", N, S, E + 0.08), ("north", W, E, N - 0.08), ("south", W, -TX, S + 0.08), ("south", TX, E, S + 0.08)):
        step = 5.0
        n = max(1, math.ceil((c - a) / step))
        for i in range(n):
            a0, a1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
            getattr(k, way)(a0, a1, -0.5, FL, at, sk.uv(0, 0, a1 - a0, 1.1))
    cap = p["stone_cap"].uv()
    k.up(W - 0.08, W, N - 0.08, S + 0.08, FL, cap)
    k.up(E, E + 0.08, N - 0.08, S + 0.08, FL, cap)
    st_ = p["step"]
    for i in range(3):
        y, z = 0.45 - 0.15 * i, TZ1 + 0.22 + 0.34 * i
        k.up(-1.275, 1.275, z - 0.18, z + 0.18, y, st_.uv(0, 0, 2.55, 0.36))
        k.south(-1.275, 1.275, y - 0.15, y, z + 0.18, st_.uv(0, 0, 2.55, 0.16))
        k.east(z - 0.18, z + 0.18, 0.0, y, 1.275, st_.uv(0, 0, 0.36, 0.5))
        k.west(z - 0.18, z + 0.18, 0.0, y, -1.275, st_.uv(0, 0, 0.36, 0.5))
    k.south(-1.275, 1.275, 0.45, FL, TZ1 + 0.08, st_.uv(0, 0, 2.55, 0.16))
    ir = p["iron"].uv()
    for x in (-1.18, 1.18):                                                     # the handrails
        for z, y0 in ((TZ1 + 0.12, FL), (TZ1 + 1.20, 0.0)):
            two(k, [(x, y0, z - 0.03), (x, y0, z + 0.03), (x, y0 + 0.90, z + 0.03), (x, y0 + 0.90, z - 0.03)], ir)
        two(k, [(x, 1.45, TZ1 + 0.12), (x, 0.85, TZ1 + 1.20), (x, 0.91, TZ1 + 1.20), (x, 1.51, TZ1 + 0.12)], ir)
    # the back door's steps
    for i in range(3):
        y, z = 0.45 - 0.15 * i, N - 0.22 - 0.28 * i
        k.box(-3.95, -2.65, 0.0, y, z - 0.15, z + 0.15, st_.uv(0, 0, 1.3, 0.3), "NEWU")
    oh.jambs(k, tr, "south", -0.90, 0.90, FL, FL + 2.50, TZ1, T, sill=p["floor"].uv(0, 0, 1.8, 0.3))
    # the notice board and the roof fund
    sx, sz = 3.10, TZ1 + 0.90
    for dx in (-0.62, 0.62):
        k.box(sx + dx - 0.06, sx + dx + 0.06, 0.0, 2.10, sz - 0.06, sz + 0.06, tr, "NSEW")
    k.box(sx - 0.71, sx + 0.71, 1.07, 2.03, sz - 0.08, sz + 0.08, p["notice"].uv(), "NSEWUD", uvs={"N": tr, "E": tr, "W": tr, "U": tr, "D": tr})
    ro = p["roof"].uv(0, 0, 1.6, 0.6)
    two(k, [(sx - 0.81, 2.04, sz + 0.22), (sx + 0.81, 2.04, sz + 0.22), (sx + 0.81, 2.34, sz), (sx - 0.81, 2.34, sz)], ro)
    two(k, [(sx + 0.81, 2.04, sz - 0.22), (sx - 0.81, 2.04, sz - 0.22), (sx - 0.81, 2.34, sz), (sx + 0.81, 2.34, sz)], ro)
    k.plate("south", -1.80, -1.25, FL + 0.55, FL + 2.25, TZ1, p["fund"].uv())


def inside(k, p):
    k.start_inside()
    x, z0, z1 = E - T, N + T, S - T
    y0 = FL + 0.031
    wall, chancel, porch = p["inside"], p["chancel"], p["porch"]
    k.east(z0, z1, y0, EAVE, -x, wall.uv(0, FL, wall.mw, EAVE))
    k.west(z0, z1, y0, EAVE, x, wall.uv(0, FL, wall.mw, EAVE))
    k.south(-x, x, y0, EAVE, z0, chancel.uv(0, FL, chancel.mw, EAVE))
    for a, b, lo in ((-x, -1.10, y0), (1.10, x, y0), (-1.10, 1.10, FL + 2.70)):
        k.north(a, b, lo, EAVE, z1, chancel.uv(0, lo, b - a, EAVE))
    oh.floor(k, p["floor"], -x, x, z0, z1, y0, big=4.8)
    oh.floor(k, p["ceiling"], -x, x, z0, z1, EAVE, big=16.0, down=True)
    k.up(-0.875, 0.875, -4.80, 7.60, y0 + 0.014, p["carpet"].uv())
    wd = p["wood"].uv()
    oh.jambs(k, wd, "south", -1.10, 1.10, FL, FL + 2.70, S, T, sill=p["floor"].uv(0, 0, 2.2, 0.3))
    # the tower: a floor, its walls up to where the belfry's deck shuts it
    tx, ta, tb = TX - T, S, TZ1 - T
    k.up(-tx, tx, ta, tb, y0, p["floor"].uv(0, 0, 2.4, 2.4))
    pu = porch.uv(0, FL, 2.5, 3.6)
    plain = porch.uv(0.0, 3.0, 2.5, 3.6)
    for way, at in (("east", -tx), ("west", tx)):
        getattr(k, way)(ta, tb, y0, 3.6, at, pu)
        getattr(k, way)(ta, tb, 3.6, SHAFT, at, plain)
    for a, b, lo, hi in ((-tx, -0.90, y0, 3.6), (0.90, tx, y0, 3.6), (-0.90, 0.90, FL + 2.50, 3.6), (-tx, tx, 3.6, SHAFT)):
        k.north(a, b, lo, hi, tb, porch.uv(2.6, max(FL, min(lo, 3.0)), 2.6 + (b - a), min(3.6, max(hi if hi <= 3.6 else 3.6, 3.2))))
    k.south(-tx, -1.10, y0, FL + 2.70, ta, plain)
    k.south(1.10, tx, y0, FL + 2.70, ta, plain)
    k.south(-tx, tx, FL + 2.70, EAVE, ta, plain)
    k.south(-tx, tx, EAVE, SHAFT, ta + T, plain)
    k.down(-tx, tx, ta, tb, SHAFT, p["ceiling"].uv())
    # twelve pews, the chancel, the altar and the pulpit (all solid already)
    pew = p["pew"]
    for sx in (-1, 1):
        px = sx * 2.55
        for i in range(6):
            pz = 5.40 - i * 1.45
            a, b = px - 1.55, px + 1.55
            k.box(a, b, y0, FL + 0.46, pz - 0.22, pz + 0.22, pew.uv(0, 0, 3.1, 0.46), "NEWU", uvs={"U": pew.uv()})
            k.box(a, b, FL + 0.46, FL + 0.98, pz + 0.18, pz + 0.26, pew.uv(0, 0.1, 3.1, 0.62), "NSU")
            end = b if sx < 0 else a                                             # the end on the aisle
            k.plate("east" if sx < 0 else "west", pz - 0.24, pz + 0.32, y0, FL + 0.99, end, pew.uv(0, 0, 0.56, 0.7), proud=0.015)
    ch = FL + 0.38
    k.up(-x, x, -7.60, -4.80, ch, p["floor"].uv(0, 0, 2.4, 1.2))
    k.south(-x, x, FL, ch, -4.80, pew.uv(0, 0, 3.1, 0.38))
    k.box(-1.10, 1.10, ch, ch + 0.92, -6.825, -5.975, p["wood"].uv(), "NSEW")
    k.box(-1.15, 1.15, ch + 0.92, ch + 0.965, -6.86, -5.94, p["trim"].uv(), "NSEWU")
    k.box(-2.65, -1.75, ch, ch + 1.16, -5.71, -4.99, pew.uv(0, 0, 0.9, 0.7), "NSEWU")
    k.up(2.0, 2.9, -0.62 + 5.40 - 4 * 1.45 + 0.44, -0.62 + 5.40 - 4 * 1.45 + 0.80, FL + 0.47, p["coat"].uv())      # a coat left behind


def indoors(q):
    x, y, z = q
    if FL - 0.01 < y < EAVE + 0.01 and abs(x) < E - 0.2 and abs(z) < S - 0.2:
        return 1.12
    if FL - 0.01 < y < SHAFT and abs(x) < TX - 0.2 and S - 0.1 < z < TZ1 - 0.2:
        return 1.05
    return None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, far)
    if not far:
        inside(k, p)
    oh.bake(k, strength=0.28 if far else 0.55, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_country_church", STYLES, paint, model, "The painted country church: a congregation raising money for its roof.")
