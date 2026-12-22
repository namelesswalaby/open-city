"""The painted farmhouse: today's `kit_farmhouse` (10 x 7.6 m, eaves 5.95 m, ridge 9.1 m, a porch across the front, a
mudroom out the back) drawn the painted way, in two paintings, each with somebody else living in it.

    kit_farmhouse_painted      the egg farm: hens on the porch and in the windows, a sign, baskets, a coop by the back door
    kit_farmhouse_painted_b    a kite maker: kites in the windows, one stuck on the porch roof, a windsock at the steps

Same walls, doors, floors and solid shape as today's model, which is not changed (the things left outside are solid
too). The ground floor and mudroom are walked into; upstairs is paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_farmhouse_painted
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
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

W, E, N, S, T = -5.0, 5.0, -3.8, 3.8, 0.24
FLOOR, CEIL, EAVE, RIDGE = 0.45, 3.10, 5.95, 9.10
PZ = 6.20                                           # the porch's front edge
LX0, LX1, LZ0 = 0.60, 5.0, -6.40                    # the mudroom
GF, UF = (1.23, 2.75), (4.02, 5.45)                 # sill and head, each storey
DOOR, BACK = (0.0, 1.15, 0.0, 2.70), (2.60, 1.05, 0.0, 2.60)

STYLES = {
    "": dict(who="eggs", seed=1888, siding="#f1ead8", trim="#fbf8ee", shutter="#a8402f", brick="#93503e", roof="#4a4c50", porch="#8f8c80",
             door="#3f6a4c", cloth="#f3ead6", paper="#efe0b0", paper2="#c9d4b4", floor="#96704a", metal="#8a9296"),
    "_b": dict(who="kites", seed=1911, siding="#b8d4e0", trim="#f8f4e8", shutter="#e0a030", brick="#8a5446", roof="#3e444c", porch="#7a8288",
               door="#c8503c", cloth="#f4e2c0", paper="#dfe8e4", paper2="#e8cfa8", floor="#8a6444", metal="#b06048"),
}
BRIGHT = ("#d8402f", "#f0b020", "#2f70b8", "#3f9a58", "#8a4ab0", "#f06a20")


# ------------------------------------------------------------------ their things
def hen(r, x, y, s=1.0, coat="#c8702c", left=False):
    d = -1 if left else 1
    dark = mix(coat, "#000000", 0.35)
    for q in (-0.05, 0.05):
        r.fill("#d9a020", r.box(x + q * s - 0.012 * s, y, x + q * s + 0.012 * s, y + 0.09 * s))
    r.fill(dark, r.poly([(x - d * 0.12 * s, y + 0.17 * s), (x - d * 0.28 * s, y + 0.40 * s), (x - d * 0.06 * s, y + 0.30 * s)]))
    r.fill(coat, r.oval(x, y + 0.19 * s, 0.17 * s, 0.12 * s))
    r.fill(dark, r.oval(x - d * 0.02 * s, y + 0.19 * s, 0.09 * s, 0.065 * s))
    r.fill(coat, r.oval(x + d * 0.13 * s, y + 0.32 * s, 0.065 * s, 0.095 * s))
    r.fill("#d02a20", r.oval(x + d * 0.13 * s, y + 0.425 * s, 0.035 * s, 0.035 * s))
    r.fill("#e8a820", r.poly([(x + d * 0.18 * s, y + 0.36 * s), (x + d * 0.26 * s, y + 0.33 * s), (x + d * 0.18 * s, y + 0.31 * s)]))
    r.fill("#16110e", r.oval(x + d * 0.15 * s, y + 0.355 * s, 0.014 * s, 0.014 * s))


def basket(r, x, y, s=1.0):
    for i in range(5):
        r.fill("#f4e6cc" if i % 2 else "#d8a878", r.oval(x + (i - 2) * 0.062 * s, y + (0.15 + 0.025 * (i % 2)) * s, 0.044 * s, 0.058 * s))
    r.fill("#9a6a34", r.poly([(x - 0.20 * s, y + 0.15 * s), (x + 0.20 * s, y + 0.15 * s), (x + 0.14 * s, y), (x - 0.14 * s, y)]))
    for i in range(3):
        r.fill("#6a4420", r.box(x - 0.17 * s, y + (0.035 + i * 0.045) * s, x + 0.17 * s, y + (0.048 + i * 0.045) * s))


def kite(r, x, y, s, a, b, tail=True):
    """A diamond, s across and 1.3 s tall, its cross stick at y."""
    pts = [(x, y - s * 0.85), (x + s * 0.5, y), (x, y + s * 0.45), (x - s * 0.5, y)]
    r.fill("#2a2420", r.poly([(x, y - s * 0.90), (x + s * 0.54, y), (x, y + s * 0.49), (x - s * 0.54, y)]))
    r.fill(a, r.poly(pts))
    r.fill(b, r.poly([pts[0], pts[1], (x, y)]))
    r.fill(b, r.poly([pts[2], pts[3], (x, y)]))
    r.fill("#3a2a1c", r.box(x - s * 0.015, y - s * 0.85, x + s * 0.015, y + s * 0.45))
    r.fill("#3a2a1c", r.box(x - s * 0.5, y - s * 0.015, x + s * 0.5, y + s * 0.015))
    if tail:
        last = (x, y - s * 0.85)
        for i in range(1, 5):
            at = (x + math.sin(i * 1.7) * s * 0.18, y - s * 0.85 - i * s * 0.2)
            r.fill("#3a3228", r.line(*last, *at, max(0.012, s * 0.015)))
            r.fill(BRIGHT[i % 6], r.poly([(at[0] - s * 0.09, at[1] + s * 0.04), (at[0], at[1]), (at[0] - s * 0.09, at[1] - s * 0.04)]))
            r.fill(BRIGHT[i % 6], r.poly([(at[0] + s * 0.09, at[1] + s * 0.04), (at[0], at[1]), (at[0] + s * 0.09, at[1] - s * 0.04)]))
            last = at


def board(r, x, y, wide, high, lines, back, ink):
    r.fill(ink, r.box(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    r.fill(back, r.box(x - wide / 2 + 0.035, y - high / 2 + 0.035, x + wide / 2 - 0.035, y + high / 2 - 0.035))
    gap = (high - sum(h for _, h in lines)) / (len(lines) + 1)
    top = y + high / 2
    for text, h in lines:
        top -= gap + h
        r.letters(text, x, top, h, ink, thick=0.2, thin=0.15)


# ------------------------------------------------------------------ the walls
def clad(w, st, top):
    r = w.r
    w.boards("#e8e4d8", 0.18, 0.2)
    r.shade(1.0, st["siding"])
    op.brick(r.cut(0, 0, r.mw, FLOOR, r.name + " brick"), st["brick"], course=0.11, length=0.34, lively=0.4)
    r.fill(st["trim"], r.box(0, FLOOR, r.mw, FLOOR + 0.10))
    r.shade(r.box(0, FLOOR - 0.05, r.mw, FLOOR), SOOT, 0.55)
    w.grime(top, 0.5, 0.2)


def windows(w, st, mids, storey, width, hangs, name, lives=None):
    r = w.r
    sill, head = storey
    for i, mid in enumerate(mids):
        w.window(mid, sill, head, width, st, hang=hangs[i], life=lives[i] if lives else (), lights=2, glow=0.25 if i == 0 and storey == GF else 0.0, name=name)
        for d in (-1, 1):
            a = mid + d * (width / 2 + 0.38)
            x0, x1 = w.span(a - 0.23, a + 0.23)
            y0, y1 = sill - w.y0, head - w.y0
            r.shade(r.box(x0 + 0.05, y0 - 0.07, x1 + 0.05, y1 - 0.05), SOOT, 0.55)
            r.fill(st["shutter"], r.box(x0, y0, x1, y1))
            for q in (y0 + 0.08, (y0 + y1) / 2 + 0.04):
                r.shade(r.box(x0 + 0.07, q, x1 - 0.07, q + (y1 - y0) / 2 - 0.14) * ((r.Y / 0.09) % 1 < 0.4), NIGHT, 0.42)
            r.raised(x0, y0, x1, y1, 0.035)


def front(w, st):
    who, r = st["who"], w.r
    clad(w, st, EAVE)
    y = GF[0] + 0.06
    windows(w, st, (-3.05, 3.05), GF, 1.15, dict(eggs=("lace", "roller:0.3"), kites=("none", "drape"))[who], "parlour window")
    windows(w, st, (-3.05, 0.0, 3.05), UF, 1.08, dict(eggs=("lace", "drape", "roller:0.4"), kites=("blind:0.3", "none", "sheet:stripes"))[who], "bedroom window",
            lives=((), ("lamp",), ()) if who == "eggs" else None)
    w.doorway(0.0, 1.15, 0.0, 2.70, st, "front doorway", hall=mix(st["paper"], "#3a2a1c", 0.5))
    r.shade(w.box(-4.9, 4.9, 2.95, 3.55, 0.15), SOOT, 0.45)                      # under the porch roof
    if who == "eggs":
        hen(r, w.x(-3.35), y, 1.25, "#c8702c")
        hen(r, w.x(-2.75), y, 1.05, "#f2ead8", left=True)
        basket(r, w.x(3.05), y, 1.5)
        for q in (3.30, 2.75):
            hen(r, w.x(q), UF[0] + 0.06, 0.9, "#f2ead8" if q < 3 else "#8a4a28", left=q > 3)
        board(r, w.x(1.55), 2.0, 1.00, 0.70, (("EGGS", 0.27), ("BY THE DOZEN", 0.085)), "#f8e8b8", "#8a2a1c")
    else:
        for a, q, s, i in ((-3.35, 2.15, 0.55, 0), (-2.75, 1.85, 0.42, 2), (2.80, 2.20, 0.46, 4), (3.35, 1.85, 0.50, 1)):
            kite(r, w.x(a), q, s, BRIGHT[i], BRIGHT[(i + 3) % 6], tail=False)
        for a, q, s, i in ((-3.05, 4.95, 0.70, 2), (0.0, 4.85, 0.62, 1), (3.05, 4.95, 0.55, 3)):
            kite(r, w.x(a), q, s, BRIGHT[i], BRIGHT[(i + 1) % 6], tail=False)
        board(r, w.x(1.55), 2.0, 1.05, 0.60, (("KITES", 0.25), ("MENDED TOO", 0.09)), "#f8f0d4", "#2a5a8a")
        for a, q, s, i in ((-1.55, 3.95, 0.55, 0), (1.5, 3.98, 0.40, 5), (-4.55, 3.9, 0.35, 3)):
            kite(r, w.x(a), q, s, BRIGHT[i], BRIGHT[(i + 2) % 6])
        kite(r, w.x(-1.55), 2.15, 0.62, BRIGHT[5], BRIGHT[2])
    oh.lantern(w, -1.05, 2.25)
    oh.number(w, "7" if who == "eggs" else "19", 0.0, 2.90, "#2b2825", 0.17)
    w.corners(st["trim"], 0.16)
    w.drips(((-4.4, 1.1, 0.5), (1.9, 3.9, 0.6), (-1.6, 5.8, 0.8), (4.3, 1.1, 0.4)))


def back(w, st):
    who, r = st["who"], w.r
    clad(w, st, EAVE)
    windows(w, st, (-2.60,), GF, 1.15, ("roller:0.35",), "kitchen window")
    windows(w, st, (-2.60, 2.60), UF, 1.08, dict(eggs=("lace", "blind:0.5"), kites=("sheet:stars", "blind:0.6"))[who], "back bedroom window")
    if who == "eggs":
        basket(r, w.x(-2.6), GF[0] + 0.06, 1.3)
    else:
        kite(r, w.x(-2.6), 2.2, 0.6, BRIGHT[3], BRIGHT[1], tail=False)
        kite(r, w.x(0.0), 4.9, 0.7, BRIGHT[0], BRIGHT[1])
    oh.meter(w, -4.3, 1.3)
    w.pipe(-4.75, 0.05, EAVE - 0.1)
    w.corners(st["trim"], 0.16)
    w.drips(((-2.6, 1.1, 0.6), (0.3, 5.8, 1.0)))


def side(w, st, way):
    who, r = st["who"], w.r
    clad(w, st, None)
    hang = dict(eggs=("lace", "roller:0.5"), kites=("blind:0.55", "none"))[who]
    windows(w, st, (-1.65, 1.65), GF, 1.10, hang, "side window")
    windows(w, st, (-1.65, 1.65), UF, 1.05, hang[::-1], "side bedroom window")
    if who == "eggs":
        hen(r, w.x(1.65), GF[0] + 0.06, 1.1, "#3a302a")
    else:
        kite(r, w.x(-1.65), 2.2, 0.55, BRIGHT[4], BRIGHT[1], tail=False)
        kite(r, w.x(1.65), 4.95, 0.6, BRIGHT[5], BRIGHT[3], tail=False)
        if way == "east":
            kite(r, w.x(0.0), 4.1, 1.15, BRIGHT[0], BRIGHT[1])
    if who == "eggs" and way == "west":                                          # the hex sign: a great hen in a ring
        x = w.x(0.0)
        r.fill("#a8402f", r.oval(x, 3.45, 0.56, 0.56))
        r.fill("#f8e8b8", r.oval(x, 3.45, 0.47, 0.47))
        hen(r, x - 0.02, 3.12, 1.6, "#c8702c")
    w.band(EAVE - 0.05, EAVE + 0.07, st["trim"])
    r.shade(ramp(r.Y + op.np.abs(r.X - r.mw / 2) * (RIDGE - EAVE) / 3.8, RIDGE - 0.6, RIDGE), SOOT, 0.55)
    x = r.mw / 2
    r.fill(st["trim"], r.box(x - 0.34, 7.02, x + 0.34, 7.90))
    for i in range(6):
        r.fill("#3a3833", r.box(x - 0.26, 7.09 + i * 0.13, x + 0.26, 7.15 + i * 0.13))
    w.corners(st["trim"], 0.16, EAVE)
    w.drips(((-2.6, 1.0, 0.6), (2.9, 5.8, 1.0), (0.4, 7.0, 0.7)))


def ell_wall(w, st, which):
    who, r = st["who"], w.r
    clad(w, st, 2.95)
    if which == "north":
        w.doorway(2.60, 1.05, 0.0, 2.60, st, "mudroom doorway", hall=mix(st["paper2"], "#3a2a1c", 0.5))
        oh.lantern(w, 1.55, 2.20)
        if who == "eggs":
            board(r, w.x(4.2), 1.75, 1.05, 0.45, (("COLLECT AT 7", 0.10),), "#f8e8b8", "#5a2a1c")
        else:
            kite(r, w.x(4.25), 2.0, 0.55, BRIGHT[2], BRIGHT[0])
    elif which == "east":
        w.window(-5.10, GF[0], GF[1], 0.95, st, hang="lace" if who == "eggs" else "roller:0.45", name="mudroom window")
    else:
        if who == "eggs":
            r.fill("#6b4529", r.box(0.4, 1.9, r.mw - 0.4, 1.98))
            for i, c in enumerate(("#35546c", "#8c3f32")):
                x = 0.8 + i * 0.9
                r.fill(c, r.poly([(x - 0.3, 1.0), (x + 0.3, 1.0), (x + 0.2, 1.9), (x - 0.2, 1.9)]))
        else:
            for i in range(3):
                kite(r, 0.55 + i * 0.75, 1.85 - 0.2 * (i % 2), 0.55, BRIGHT[i * 2], BRIGHT[i * 2 + 1], tail=False)
    w.corners(st["trim"], 0.10, 2.95)


# ------------------------------------------------------------------ indoors
def room(r, st, which):
    who = st["who"]
    hang = dict(eggs=dict(a=(("family", 1.45, 1.65),), b=(("shelf", 1.45, 1.6), ("clock", 2.4, 2.1))),
                kites=dict(a=(("drawings", 0.8, 1.65), ("drawings", 2.1, 1.75)), b=(("shelf", 1.45, 1.5), ("shelf", 1.45, 2.05))))[who][which]
    oh.papered(r, st["paper"] if which == "a" else st["paper2"], "#fbf3d8" if which == "a" and who == "eggs" else None,
               "#c9b48a" if which == "a" else None, hang=hang)


def paint(st, png):
    who = st["who"]
    s = Sheet(1024, 768, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", W, E, 0.0, EAVE, 400, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", W, E, 0.0, EAVE, 300, "back")
    back(p["back"], st)
    for way, wide in (("west", 250), ("east", 230)):
        p[way] = Wall(s, way, N, S, 0.0, RIDGE, wide, way + " end")
        side(p[way], st, way)
    for key, way, a0, a1, top, wide in (("lnorth", "north", LX0, LX1, 2.95, 150), ("least", "east", LZ0, N, 3.68, 90), ("lwest", "west", LZ0, N, 3.68, 90)):
        p[key] = Wall(s, way, a0, a1, 0.0, top, wide, "mudroom " + way)
        ell_wall(p[key], st, way)
    p["roof"] = s.place(330, 165, 10.9, 5.55, name="roof")
    oh.roofing(p["roof"], st["roof"], row=0.26, mend=1, moss=0.2)
    p["proof"] = s.place(300, 80, 10.56, 2.75, name="porch roof")
    r = p["proof"]
    r.fill(st["metal"])
    r.mottle(0.8, 0.6, 0.15)
    r.shade(ramp(r.noise(0.5, 0.9), 0.55, 0.85), "#7a4a2a", 0.45)
    for i in range(13):
        x = 0.14 + i * 0.857
        r.light(r.box(x - 0.035, 0, x, r.mh), "#ffffff", 0.45)
        r.shade(r.box(x, 0, x + 0.07, r.mh), NIGHT, 0.45)
    p["deck"] = s.place(120, 60, 3.4, 1.7, name="porch boards")
    oh.planks(p["deck"], st["porch"], 0.14)
    p["rail"] = s.place(150, 34, 3.67, 0.84, name="porch rail")
    oh.railing(p["rail"], st["trim"], step=0.24)
    p["skirt"] = s.place(110, 20, 2.8, 0.50, name="footing")
    op.brick(p["skirt"], st["brick"], course=0.11, length=0.34, lively=0.4)
    p["chimney"] = s.place(40, 80, 0.90, 1.90, name="chimney")
    op.brick(p["chimney"], st["brick"], course=0.11, length=0.28, lively=0.45)
    p["chimney"].shade(ramp(p["chimney"].Y, 1.1, 1.9), SOOT, 0.5)

    p["rooma"] = s.place(96, 88, 2.9, 2.65, name="room wall")
    room(p["rooma"], st, "a")
    p["roomb"] = s.place(96, 88, 2.9, 2.65, name="other room wall")
    room(p["roomb"], st, "b")
    p["day"] = s.place(40, 46, 1.3, 1.6, name="window from indoors")
    oh.daylight(p["day"], st, dict(eggs="lace", kites=None)[who])
    p["floor"] = s.place(70, 70, 2.4, 2.4, name="floor indoors")
    oh.planks(p["floor"], st["floor"], 0.16)
    r = p["door"] = s.place(40, 86, 1.04, 2.21, name="front door")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], lights=False)
    r = p["hearth"] = s.place(60, 96, 1.7, 2.65, name="hearth")
    op.brick(r, st["brick"], course=0.11, length=0.30, lively=0.45)
    r.fill("#171210", r.box(0.37, 0.05, 1.33, 1.0))
    r.fill("#e8701c", r.oval(0.85, 0.22, 0.26, 0.18), 0.85)
    r.fill("#ffc030", r.oval(0.85, 0.18, 0.13, 0.10))
    r.fill("#4a3322", r.box(0, 1.08, 1.7, 1.22))
    for i, c in enumerate(("#e9e4d6", "#8a5a24", "#e9e4d6")):
        r.fill(c, r.box(0.3 + i * 0.5, 1.22, 0.46 + i * 0.5, 1.45))
    r = p["table"] = s.place(70, 44, 1.6, 1.0, name="table top")
    oh.planks(r, "#a5845d", 0.18)
    if who == "eggs":
        for x in (0.4, 1.15):
            basket(r, x, 0.3, 1.5)
    else:
        kite(r, 0.55, 0.55, 0.7, BRIGHT[0], BRIGHT[1], tail=False)
        kite(r, 1.25, 0.45, 0.45, BRIGHT[2], BRIGHT[3], tail=False)
    r = p["cupboard"] = s.place(90, 34, 2.4, 0.92, name="kitchen cupboards")
    r.fill(mix(st["shutter"], "#ffffff", 0.35))
    for i in range(4):
        r.raised(0.06 + i * 0.6, 0.12, 0.54 + i * 0.6, 0.80, 0.03, sunk=True)
        r.fill("#4a443c", r.box(0.22 + i * 0.6, 0.66, 0.38 + i * 0.6, 0.69))
    r = p["sofa"] = s.place(32, 26, 1.0, 0.8, name="sofa")
    r.fill(dict(eggs="#7a8a4a", kites="#a8502f")[who])
    r.mottle(0.12, 0.12, 0.2)
    r.shade(r.box(0.48, 0, 0.52, 0.8), NIGHT, 0.4)

    colours = dict(trim=st["trim"], under="#c8c2b2", dark="#1f1e1d", wood="#7a5b3e", top="#d9d2c0", soot="#2a2422")
    if who == "eggs":
        colours.update(white="#f2ead8", brown="#c8702c", red="#d02a20", beak="#e8a820")
        r = p["sign"] = s.place(120, 40, 1.8, 0.60, name="hanging sign")
        board(r, 0.9, 0.3, 1.8, 0.60, (("FRESH EGGS", 0.19),), "#f8e8b8", "#8a2a1c")
        r = p["coop"] = s.place(70, 56, 1.3, 1.05, name="hen coop")
        oh.planks(r, "#b8503a", 0.14)
        r.fill("#f2ead8", r.box(0.42, 0.0, 0.88, 0.62))
        r.fill("#1d1612", r.box(0.48, 0.0, 0.82, 0.55))
        hen(r, 0.65, 0.04, 1.0, "#c8702c")
        r.fill("#f2ead8", r.box(0.1, 0.72, 0.38, 0.92))
        r.fill("#3a3a34", r.box(0.13, 0.75, 0.35, 0.89))
        r = p["eggs"] = s.place(36, 24, 0.55, 0.36, name="egg basket")
        r.fill("#9a6a34")
        for i in range(3):
            r.fill("#6a4420", r.box(0, 0.05 + i * 0.09, 0.55, 0.08 + i * 0.09))
        for i in range(6):
            r.fill("#f4e6cc" if i % 2 else "#d8a878", r.oval(0.06 + i * 0.087, 0.30, 0.045, 0.06))
    else:
        for i, (a, b) in enumerate(((0, 1), (2, 3), (4, 1), (5, 2))):
            r = p["kite%d" % i] = s.place(48, 48, 1.0, 1.0, name="kite %d" % i)
            r.fill(BRIGHT[a])
            r.fill(BRIGHT[b], r.box(0.5, 0, 1.0, 0.5) + r.box(0, 0.5, 0.5, 1.0))
            r.fill("#2a2420", r.box(0.48, 0, 0.52, 1.0) + r.box(0, 0.48, 1.0, 0.52))
        r = p["sock"] = s.place(60, 20, 1.2, 0.40, name="windsock")
        r.fill("#f8f0d4")
        for i in range(3):
            r.fill("#d8402f", r.box(i * 0.4, 0, i * 0.4 + 0.2, 0.40))
    p.update(oh.swatches(s, colours))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def diamond(k, piece, x, y, z, s, lean=0.0, both=True, flat=None):
    """A kite in the air: facing south at z, or lying on the slope flat = (y at z0, z0, fall a metre)."""
    u0, v0, u1, v1 = piece.uv()
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    pts = [(x + lean, y - s * 0.75), (x + s * 0.5, y), (x - lean * 0.5, y + s * 0.55), (x - s * 0.5, y)]
    uv = [(um, v0), (u1, vm), (um, v1), (u0, vm)]
    if flat:
        y0, z0, fall = flat
        ps = [(a, y0 - (z0 + (y - b) - z0) * fall, z0 + (y - b)) for a, b in pts]
    else:
        ps = [(a, b, z) for a, b in pts]
    k.quad_uv(ps, uv)
    if both:
        k.quad_uv([ps[0], ps[3], ps[2], ps[1]], [uv[0], uv[3], uv[2], uv[1]])


def bird(k, p, x, y, z, way, coat, far=False):
    """A hen of blocks, sitting at (x, z) on y, its head to way (+1 east, -1 west)."""
    c = p[coat].uv()
    k.box(x - 0.17, x + 0.17, y + 0.07, y + 0.30, z - 0.11, z + 0.11, c, "NSEWUD")
    hx = x + way * 0.17
    k.box(hx - 0.07, hx + 0.07, y + 0.24, y + 0.47, z - 0.065, z + 0.065, c, "NSEWU")
    k.box(hx - 0.02, hx + 0.02, y + 0.47, y + 0.53, z - 0.05, z + 0.05, p["red"].uv(), "NSEWU")
    b = sorted((hx + way * 0.07, hx + way * 0.14))
    k.box(b[0], b[1], y + 0.35, y + 0.39, z - 0.025, z + 0.025, p["beak"].uv(), "NSEWU")
    k.box(x - 0.05, x + 0.05, y, y + 0.07, z - 0.04, z + 0.04, p["beak"].uv(), "NSEW")


def outside(k, p, st, far, hits):
    who = st["who"]
    tr, dk = p["trim"].uv(), p["dark"].uv()
    p["front"].holed(k, S, () if far else [DOOR])
    ell_hole = ((LX0 + LX1) / 2, LX1 - LX0, 0.0, 2.95)
    p["back"].holed(k, N, [ell_hole])
    for way, at in (("west", W), ("east", E)):
        p[way].flat(k, at, N, S, 0.0, EAVE)
        p[way].gable(k, at, EAVE, RIDGE)
    p["lnorth"].holed(k, LZ0, () if far else [BACK])
    for key, at in (("least", LX1), ("lwest", LX0)):
        p[key].flat(k, at, LZ0, N, 0.0, 2.95)
        p[key].shape(k, at, [(LZ0, 2.95), (N, 2.95), (N, 3.68), (LZ0, 2.97)] if key == "lwest" else [(N, 2.95), (LZ0, 2.95), (LZ0, 2.97), (N, 3.68)])
    oh.gable_roof(k, p["roof"], p["trim"], "x", 0.0, -5.45, 5.45, 4.28, 5.712, 9.26, thick=0.16, far=far, board=0.22)
    # the mudroom's roof
    q = [(LX1 + 0.25, 3.05, LZ0 - 0.25), (LX0 - 0.25, 3.05, LZ0 - 0.25), (LX0 - 0.25, 3.82, -3.75), (LX1 + 0.25, 3.82, -3.75)]
    k.quad(q, p["proof"].uv(0, 0, 4.9, 2.75))
    k.north(LX0 - 0.25, LX1 + 0.25, 2.91, 3.05, LZ0 - 0.25, tr)
    if not far:
        k.quad([(x, y - 0.14, z) for x, y, z in (q[1], q[0], q[3], q[2])], p["under"].uv())
        for x, d in ((LX0 - 0.25, -1), (LX1 + 0.25, 1)):
            e = [(x, 2.91, LZ0 - 0.25), (x, 3.68, -3.75), (x, 3.82, -3.75), (x, 3.05, LZ0 - 0.25)]
            k.quad(e if d < 0 else [e[1], e[0], e[3], e[2]], tr)
    # the chimney
    k.box(-1.03, -0.17, 8.55, 10.40, -0.43, 0.43, p["chimney"].uv(), "NSEW")
    k.box(-1.09, -0.11, 10.40, 10.54, -0.49, 0.49, p["skirt"].uv(0, 0.3, 1.0, 0.45), "SW" if far else "NSEWU")
    k.box(-0.91, -0.29, 10.54, 10.65, -0.31, 0.31, p["soot"].uv(), "SW" if far else "NSEWU")

    # the porch: floor, roof, beam, posts, rails, steps
    k.up(-5.08, 5.08, S, PZ + 0.06, FLOOR + 0.01, p["deck"].uv())
    k.south(-5.08, 5.08, 0.0, FLOOR + 0.01, PZ + 0.06, p["skirt"].uv())
    top = [(-5.28, 2.98, 6.46), (5.28, 2.98, 6.46), (5.28, 3.58, S), (-5.28, 3.58, S)]
    k.quad(top, p["proof"].uv())
    k.south(-5.28, 5.28, 2.86, 2.98, 6.46, tr)
    post_xs = (-4.82, -2.95, -1.15, 1.15, 2.95, 4.82)
    for x in post_xs:
        k.box(x - 0.08, x + 0.08, FLOOR, 2.82, PZ - 0.20, PZ - 0.04, tr, "S" if far else "NSEW")
    k.box(-5.06, 5.06, 2.82, 3.00, PZ - 0.22, PZ - 0.02, tr, "S" if far else "NSDEW")
    for a, b in ((-4.82, -1.15), (1.15, 4.82)):
        oh.rail(k, p["rail"], tr, "x", a, b, PZ - 0.12, FLOOR, 1.32, sides=1 if far else 2, top=not far)
    if not far:
        k.quad([(5.28, 2.86, 6.46), (-5.28, 2.86, 6.46), (-5.28, 3.43, S), (5.28, 3.43, S)], p["under"].uv())
        for x, d in ((-5.28, -1), (5.28, 1)):
            e = [(x, 2.86, 6.46), (x, 3.43, S), (x, 3.58, S), (x, 2.98, 6.46)]
            k.quad(e if d > 0 else [e[1], e[0], e[3], e[2]], tr)
        for x, way in ((-5.08, "west"), (5.08, "east")):
            getattr(k, way)(S, PZ + 0.06, 0.0, FLOOR + 0.01, x, p["skirt"].uv(0, 0, 2.4, 0.5))
        for x in (-4.82, 4.82):
            oh.rail(k, p["rail"], tr, "z", S, PZ - 0.16, x, FLOOR, 1.32)
    for i, top_y in enumerate((0.34, 0.19) if not far else (0.34,)):
        z = PZ + 0.20 + i * 0.32
        k.box(-1.10, 1.10, 0.0, top_y, z - 0.17, z + 0.17, p["deck"].uv(0, 0, 2.2, 0.34), "SEWU")
        if not far:
            zz = LZ0 - 0.20 - i * 0.30
            k.box(1.925, 3.275, 0.0, top_y, zz - 0.16, zz + 0.16, p["deck"].uv(0, 0, 1.35, 0.32), "NEWU")

    # the footing below the ground, and the doorways' sides
    if not far:
        for way, a, b, at in (("south", W, E, S), ("north", W, LX0, N), ("west", N, S, W), ("east", N, S, E),
                              ("north", LX0, LX1, LZ0), ("west", LZ0, N, LX0), ("east", LZ0, N, LX1)):
            getattr(k, way)(a, b, -0.5, 0.0, at, p["skirt"].uv())
        for (x, w, _, h), z, way in ((DOOR, S, "south"), (BACK, LZ0, "north")):
            oh.jambs(k, tr, way, x - w / 2, x + w / 2, FLOOR, h, z, T, sill=p["wood"].uv())

    # what is out
    if who == "eggs":
        k.south(-4.0, -2.2, 2.20, 2.80, PZ + 0.03, p["sign"].uv())
        k.box(-1.0, 0.45, 0.0, 1.05, -4.85, -3.85, p["coop"].uv(), "NWU", uvs={"U": p["soot"].uv(), "W": p["coop"].uv(0, 0, 0.35, 1.05)})
        hits.append(((-0.275, 0.525, -4.35), (1.45, 1.05, 1.0)))
        k.box(1.45, 2.05, 0.0, 0.34, PZ + 0.10, PZ + 0.52, p["eggs"].uv(), "SU" if far else "SEWU")
        hits.append(((1.75, 0.17, PZ + 0.31), (0.60, 0.34, 0.42)))
        if not far:
            k.box(3.6, 4.2, FLOOR, 0.80, 3.95, 4.37, p["eggs"].uv(), "SEWU")
            bird(k, p, -3.6, FLOOR + 0.01, 5.0, 1, "brown")
            bird(k, p, -1.9, FLOOR + 0.01, 5.55, -1, "white")
            bird(k, p, 2.2, 1.32, PZ - 0.12, 1, "white")                         # up on the rail
            bird(k, p, -0.7, 0.34, PZ + 0.20, 1, "brown")
            bird(k, p, -1.75, 1.05, -4.5, -1, "brown")
            bird(k, p, -0.3, 1.05, -4.35, 1, "white")
    else:
        diamond(k, p["kite0"], -3.4, 0, 0, 1.5, both=False, flat=(3.58 - (4.9 - S) * 0.225 + 0.03, 4.9, 0.225))      # came down on the porch roof
        diamond(k, p["kite1"], 4.6, 7.4, 6.35, 1.3, lean=0.25)                                                        # one flying off the porch
        k.quad([(4.80, 2.98, 6.30), (4.83, 2.98, 6.30), (4.88, 6.45, 6.35), (4.85, 6.45, 6.35)], dk)
        diamond(k, p["kite2"], -2.3, 7.9, 1.75, 1.1, lean=-0.2)                                                       # and one in the roof
        if not far:
            diamond(k, p["kite3"], 2.2, 2.45, PZ + 0.02, 0.62)
            diamond(k, p["kite0"], -2.05, 2.40, PZ + 0.02, 0.55)
            diamond(k, p["kite2"], 3.9, 2.40, PZ + 0.02, 0.50)
        x, z = -5.55, PZ + 0.20
        k.box(x - 0.04, x + 0.04, 0.0, 2.2, z - 0.04, z + 0.04, p["wood"].uv(), "S" if far else "NSEW")
        hits.append(((x, 1.1, z), (0.08, 2.2, 0.08)))
        a, b = (x + 0.05, 2.20, 0.18), (x + 1.15, 1.98, 0.07)                    # the windsock, filling
        ring = lambda c: [(c[0], c[1] - c[2], z + c[2]), (c[0], c[1] - c[2], z - c[2]), (c[0], c[1] + c[2], z - c[2]), (c[0], c[1] + c[2], z + c[2])]
        ra, rb = ring(a), ring(b)
        for i, j in ((3, 0), (2, 3), (1, 2), (0, 1)):
            if not far or i == 3:
                k.quad([ra[j], rb[j], rb[i], ra[i]], p["sock"].uv())


def inside(k, p, st, hits):
    k.start_inside()
    y0 = FLOOR + 0.045
    ix0, ix1, iz0, iz1 = W + T, E - T, N + T, S - T
    a, b, day = p["rooma"], p["roomb"], p["day"].uv()
    door, back_door, arch = [(0.0, 1.15, 0.0, 2.70)], [(2.60, 1.10, 0.0, 2.65)], [(0.0, 2.20, 0.0, 2.80)]
    oh.papers(k, a, "north", ix0, ix1, iz1, y0, CEIL, door)
    oh.papers(k, b, "south", ix0, ix1, iz0, y0, CEIL, back_door)
    oh.papers(k, a, "east", iz0, iz1, ix0, y0, CEIL)
    oh.papers(k, b, "west", iz0, iz1, ix1, y0, CEIL)
    oh.papers(k, a, "east", iz0, iz1, -1.32, y0, CEIL, arch)
    oh.papers(k, a, "west", iz0, iz1, -1.48, y0, CEIL, arch)
    wd = p["wood"].uv()
    k.north(-1.48, -1.32, y0, 2.80, 1.10, wd)
    k.south(-1.48, -1.32, y0, 2.80, -1.10, wd)
    k.down(-1.48, -1.32, -1.10, 1.10, 2.80, wd)
    oh.jambs(k, wd, "north", 2.05, 3.15, FLOOR, 2.65, N, T, sill=wd)
    oh.floor(k, p["floor"], ix0, ix1, iz0, iz1, y0, big=3.6)
    oh.floor(k, p["under"], ix0, ix1, iz0, iz1, CEIL, big=12.0, down=True)
    for way, at, mids, w_ in (("north", iz1, (-3.05, 3.05), 1.15), ("south", iz0, (-2.60,), 1.15), ("east", ix0, (-1.65, 1.65), 1.10),
                              ("west", ix1, (-1.65, 1.65), 1.10)):
        for c in mids:
            k.plate(way, c - w_ / 2 - 0.08, c + w_ / 2 + 0.08, GF[0] - 0.08, GF[1] + 0.08, at, day)
    # the mudroom
    lx0, lx1, lz0 = LX0 + T, LX1 - T, LZ0 + T
    oh.papers(k, b, "south", lx0, lx1, lz0, y0, 2.95, [(2.60, 1.05, 0.0, 2.60)])
    oh.papers(k, b, "east", lz0, N, lx0, y0, 2.95)
    oh.papers(k, b, "west", lz0, N, lx1, y0, 2.95, [(-5.10, 0.95, GF[0], GF[1])])
    oh.papers(k, b, "north", LX0 + T, LX1 - T, N, y0, 2.95, back_door)
    k.up(lx0, lx1, lz0, N, y0, p["floor"].uv())
    k.down(lx0, lx1, lz0, N, 2.95, p["under"].uv())
    k.plate("west", -5.65, -4.55, GF[0] - 0.08, GF[1] + 0.08, lx1, day)
    # the front door, swung in; the hearth (solid already)
    oh.leaf(k, p["door"], "z", 0.535, 2.50, 3.54, y0, 2.66, 0.03, 2.50)
    k.box(ix0, ix0 + 0.50, y0, CEIL, -0.85, 0.85, p["hearth"].uv(), "NSE", uvs={"N": p["hearth"].uv(0, 0, 0.3, 2.65), "S": p["hearth"].uv(1.4, 0, 1.7, 2.65)})
    # a sofa by the fire, a table in the kitchen, the counter
    sofa, top = p["sofa"].uv(), p["top"].uv()
    k.box(-2.75, -2.05, y0, 0.95, -1.0, 1.0, sofa, "NSWU")
    k.box(-2.25, -2.05, 0.95, 1.45, -1.0, 1.0, sofa, "NSEWU")
    hits.append(((-2.40, 0.97, 0.0), (0.70, 0.98, 2.0)))
    k.box(0.4, 2.0, 1.17, 1.25, -0.5, 0.5, wd, "NSEWUD", uvs={"U": p["table"].uv()})
    for x in (0.5, 1.9):
        k.box(x - 0.05, x + 0.05, y0, 1.17, -0.4, 0.4, wd, "NSEW")
    hits.append(((1.2, 0.85, 0.0), (1.6, 0.80, 1.0)))
    k.box(ix1 - 0.62, ix1, y0, 1.37, -3.2, -0.9, p["cupboard"].uv(), "NSW")
    k.box(ix1 - 0.66, ix1, 1.37, 1.43, -3.22, -0.88, top, "NSWU")
    hits.append(((ix1 - 0.33, 0.94, -2.05), (0.66, 0.98, 2.34)))
    k.box(4.1, lx1, y0, 0.95, -4.9, -4.0, wd, "NSWU")
    hits.append(((4.43, 0.72, -4.45), (0.66, 0.46, 0.9)))


def indoors(q):
    x, y, z = q
    if 0.3 < y < CEIL + 0.02 and ((abs(x) < 4.82 and abs(z) < 3.62) or (LX0 + 0.2 < x < LX1 - 0.2 and LZ0 + 0.2 < z < N + 0.01)):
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
    oh.houses(__file__, "kit_farmhouse", STYLES, paint, model, "The painted farmhouse.")
