"""The painted hillside duplex at Damhead: today's `damhead_hillside_duplex` (two homes side by side, stone below,
lime render above, a slate gable over each, a view deck over the water) drawn the painted way, three times, each
time with two other households in it.

    damhead_hillside_duplex_painted      west a runner, east a baker
    damhead_hillside_duplex_painted_b    west someone who watches birds, east someone who mends nets
    damhead_hillside_duplex_painted_c    west an astronomer, east a potter

Same walls, four doors, floor heights and solid shape as today's model, which is not changed: both ground floors are
walked into, front to back, past their kitchen run and hearth. Upstairs is paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py damhead_hillside_duplex_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_house as oh
import oc_main_homes as mh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, Sheet, Skin, mix, ramp

W, E, N, S, T = -6.0, 6.0, -4.5, 4.5, 0.32
GF, EAVE, RIDGE = 3.10, 5.50, 7.10
FRONT = ((-3.0, 1.44, 0.0, 2.30), (3.0, 1.44, 0.0, 2.30))
BACK = ((-3.0, 1.40, 0.0, 2.28), (3.0, 1.40, 0.0, 2.28))

BASE = dict(trim="#f4efe2", stone="#918a7c", slate="#3f464e", wood="#8a623c", floor="#9c9488", cloth="#f3ead6")
STYLES = {
    "": dict(BASE, seed=2201, render="#e6dcc4", a=dict(who="runner", door="#2f7a8c", paper="#d8e4dc"), b=dict(who="baker", door="#b0482f", paper="#efdcae")),
    "_b": dict(BASE, seed=2233, render="#cfdadc", stone="#8a8a80", a=dict(who="birds", door="#4a6a3a", paper="#dbe2c4"),
               b=dict(who="nets", door="#2f4f78", paper="#d6dce4")),
    "_c": dict(BASE, seed=2267, render="#e8cfb4", stone="#968878", a=dict(who="stars", door="#3b3560", paper="#c6c8dc"),
               b=dict(who="potter", door="#9a6a24", paper="#e8d2bc")),
}
# per household: what hangs in the windows downstairs and up, what is on the walls indoors
HANG = dict(runner=("roller:0.3", "blind:0.3"), baker=("lace", "lace"), birds=("blind:0.45", "none"), nets=("drape", "roller:0.5"),
            stars=("sheet:stars", "none"), potter=("none", "drape"))
INDOOR = dict(runner=(("poster", 0.8, 1.7), ("clock", 2.2, 2.1)), baker=(("shelf", 0.9, 1.6), ("shelf", 2.4, 1.9)),
              birds=(("landscape", 0.9, 1.75), ("landscape", 2.3, 1.75)), nets=(("family", 1.0, 1.7), ("clock", 2.4, 1.9)),
              stars=(("drawings", 1.0, 1.7), ("poster2", 2.3, 1.7)), potter=(("shelf", 1.5, 1.55), ("shelf", 1.5, 2.1)))


# ------------------------------------------------------------------ their things
def loaf(r, x, y, s=1.0):
    r.fill("#b8742c", r.oval(x, y + 0.08 * s, 0.17 * s, 0.09 * s))
    for i in range(3):
        r.fill("#e8b868", r.line(x + (i - 1.3) * 0.08 * s, y + 0.06 * s, x + (i - 0.7) * 0.08 * s, y + 0.14 * s, 0.022 * s))


def shoes(r, x, y, c):
    for d in (-0.13, 0.13):
        r.fill("#f4f0e4", r.box(x + d - 0.11, y, x + d + 0.12, y + 0.035))
        r.fill(c, r.poly([(x + d - 0.10, y + 0.035), (x + d + 0.12, y + 0.035), (x + d + 0.02, y + 0.10), (x + d - 0.10, y + 0.14)]))


def bird(r, x, y, coat, s=1.0, left=False):
    d = -1 if left else 1
    r.fill(coat, r.oval(x, y + 0.09 * s, 0.11 * s, 0.075 * s))
    r.fill(coat, r.oval(x + d * 0.09 * s, y + 0.17 * s, 0.055 * s, 0.055 * s))
    r.fill(coat, r.poly([(x - d * 0.09 * s, y + 0.08 * s), (x - d * 0.24 * s, y + 0.15 * s), (x - d * 0.08 * s, y + 0.14 * s)]))
    r.fill("#e8a020", r.poly([(x + d * 0.13 * s, y + 0.20 * s), (x + d * 0.20 * s, y + 0.17 * s), (x + d * 0.13 * s, y + 0.155 * s)]))
    r.fill("#14100e", r.oval(x + d * 0.10 * s, y + 0.185 * s, 0.014 * s, 0.014 * s))
    r.fill("#e8dcc0", r.oval(x + d * 0.02 * s, y + 0.065 * s, 0.065 * s, 0.04 * s))


def net(r, x0, y0, x1, y1):
    m = r.box(x0, y0, x1, y1)
    lines = (((r.X + r.Y) / 0.17) % 1 < 0.10) | (((r.X - r.Y) / 0.17) % 1 < 0.10)
    r.fill("#c8b888", m * lines)
    r.fill("#8a623c", r.box(x0 - 0.05, y1 - 0.03, x1 + 0.05, y1 + 0.03))
    for i, c in enumerate(("#d8482f", "#f0c030", "#d8482f", "#3f8a6a")):
        r.fill(c, r.oval(x0 + (x1 - x0) * (i + 0.5) / 4, y1 - 0.10 - 0.07 * (i % 2), 0.09, 0.11))


def star(r, x, y, s, c="#f8e8a0"):
    r.fill(c, r.poly([(x, y + s), (x + s * 0.25, y + s * 0.25), (x + s, y), (x + s * 0.25, y - s * 0.25), (x, y - s), (x - s * 0.25, y - s * 0.25),
                      (x - s, y), (x - s * 0.25, y + s * 0.25)]))


def pot(r, x, y, s=1.0, glaze="#3f7a80"):
    r.fill(glaze, r.oval(x, y + 0.13 * s, 0.13 * s, 0.13 * s))
    r.fill(glaze, r.box(x - 0.055 * s, y + 0.22 * s, x + 0.055 * s, y + 0.32 * s))
    r.fill(mix(glaze, "#ffffff", 0.4), r.box(x - 0.08 * s, y + 0.30 * s, x + 0.08 * s, y + 0.34 * s))
    r.fill("#f0dca0", r.box(x - 0.12 * s, y + 0.11 * s, x + 0.12 * s, y + 0.14 * s))


def board(r, x, y, wide, high, lines, back, ink):
    r.fill(ink, r.box(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    r.fill(back, r.box(x - wide / 2 + 0.035, y - high / 2 + 0.035, x + wide / 2 - 0.035, y + high / 2 - 0.035))
    gap = (high - sum(h for _, h in lines)) / (len(lines) + 1)
    top = y + high / 2
    for text, h in lines:
        top -= gap + h
        r.letters(text, x, top, h, ink, thick=0.2, thin=0.15)


def theirs(w, who, side, face):
    """What one household puts round its half of a wall. side: -1 west, 1 east. face: front or back."""
    r = w.r
    X = lambda a: w.x(side * a)
    if face == "front":
        if who == "runner":
            shoes(r, X(4.85), 0.86, "#e8502a")
            shoes(r, X(1.15), 0.72, "#2f9ad0")
            r.fill("#c89a30", r.box(min(X(1.95), X(2.15)), 1.45, max(X(1.95), X(2.15)), 1.65))
            for i, a in enumerate((4.25, 3.75, 3.25, 2.75, 2.25)):               # numbers pinned over the door
                r.fill("#f6f2e4", r.box(X(a) - 0.17, 2.72, X(a) + 0.17, 3.0))
                r.letters(("26", "118", "7", "403", "55")[i], X(a), 2.78, 0.16, ("#c02a20", "#20407a")[i % 2], thick=0.2, thin=0.18)
        elif who == "baker":
            for q in (-0.3, 0.05, 0.4):
                loaf(r, X(1.15) + q, 0.73, 1.2)
            loaf(r, X(4.85) - 0.2, 0.87, 1.1)
            loaf(r, X(4.85) + 0.2, 0.87, 1.0)
            board(r, X(3.0), 2.82, 1.5, 0.42, (("BREAD", 0.22),), "#f8e6b0", "#7a2a14")
        elif who == "birds":
            for q, c in ((-0.35, "#c8502c"), (0.1, "#3f6ab0"), (0.45, "#d8b020")):
                bird(r, X(1.15) + q, 0.73, c, 1.3, left=q > 0)
            bird(r, X(4.85), 0.88, "#4a4a44", 1.5)
            x = X(1.95)
            r.fill("#8a5a30", r.box(x - 0.16, 1.55, x + 0.16, 1.95))
            r.fill("#5a3a20", r.poly([(x - 0.21, 1.93), (x + 0.21, 1.93), (x, 2.14)]))
            r.fill("#160f0a", r.oval(x, 1.78, 0.055, 0.055))
            bird(r, x + 0.05, 2.12, "#c8502c", 1.0)
        elif who == "nets":
            a, b = sorted((X(2.35), X(4.0)))
            net(r, a, 2.55, b, 3.0)
            net(r, min(X(1.95), X(2.15)) - 0.05, 0.5, max(X(1.95), X(2.15)) + 0.05, 2.1)
        elif who == "stars":
            for a, y, s in ((4.3, 2.75, 0.13), (3.7, 3.0, 0.08), (2.2, 2.8, 0.15), (1.7, 2.5, 0.07), (0.6, 2.75, 0.10)):
                star(r, X(a), y, s)
            x = X(1.15)                                                          # a telescope in the window
            r.fill("#c89a30", r.line(x - 0.35, 1.25, x + 0.3, 1.85, 0.13))
            r.fill("#6a4a24", r.line(x - 0.05, 1.5, x - 0.25, 0.75, 0.04))
            r.fill("#6a4a24", r.line(x - 0.05, 1.5, x + 0.2, 0.75, 0.04))
        else:
            for q, s, g in ((-0.35, 1.5, "#3f7a80"), (0.1, 1.1, "#b0482f"), (0.45, 1.3, "#d8a840")):
                pot(r, X(1.15) + q, 0.73, s, g)
            pot(r, X(4.85), 0.88, 1.7, "#5a6a9a")
            board(r, X(3.0), 2.82, 1.5, 0.42, (("POTS", 0.22),), "#f4e4cc", "#6a3a1c")
    elif who == "runner":
        shoes(r, X(1.2), 1.12, "#6ac040")
    elif who == "baker":
        loaf(r, X(1.2) - 0.2, 1.13, 1.2)
        loaf(r, X(1.2) + 0.2, 1.13, 1.0)
    elif who == "birds":
        bird(r, X(1.2), 1.12, "#3f6ab0", 1.4)
    elif who == "nets":
        a, b = sorted((X(4.2), X(5.6)))
        net(r, a, 0.7, b, 2.2)
    elif who == "stars":
        star(r, X(1.2), 1.7, 0.2)
    else:
        for i in range(3):
            pot(r, X(1.2) - 0.35 + i * 0.35, 1.12, 1.0 + 0.2 * (i % 2), ("#3f7a80", "#b0482f", "#d8a840")[i])


# ------------------------------------------------------------------ the walls
def house(st, side):
    h = st["a" if side < 0 else "b"]
    return h, dict(st, door=h["door"])


def clad(w, st, top):
    """Render over everything, stone for the ground storey, the course between."""
    r = w.r
    r.fill(st["render"])
    r.mottle(1.4, 1.0, 0.07)
    r.mottle(0.2, 0.2, 0.04)
    op.stone(r.cut(0, 0, r.mw, GF, r.name + " stone"), st["stone"], h=0.42, w=0.85, vary=0.03)
    r.shade(r.box(0, GF - 0.20, r.mw, GF - 0.06), SOOT, 0.5)
    r.fill("#cfc8b8", r.box(0, GF - 0.07, r.mw, GF + 0.09))
    w.grime(top, 0.55, 0.25)


def front(w, st):
    r = w.r
    clad(w, st, None)
    for side in (-1, 1):
        h, hs = house(st, side)
        low, up = HANG[h["who"]]
        w.window(side * 1.15, 0.70, 2.30, 1.40, hs, hang=low, lights=2, name="front window %d" % side)
        w.window(side * 4.85, 0.85, 2.30, 1.15, hs, hang=low, name="end window %d" % side)
        w.window(side * 3.0, 3.62, 5.07, 3.40, hs, hang=up, lights=4, glow=0.2 if side < 0 else 0.0, name="upper window %d" % side)
        w.doorway(side * 3.0, 1.44, 0.0, 2.30, hs, "front doorway %d" % side, hall=mix(h["paper"], "#3a2a1c", 0.5))
        theirs(w, h["who"], side, "front")
        oh.lantern(w, side * 2.02, 2.05)
        oh.number(w, "5" if side < 0 else "6", side * 3.0, 2.37, "#f4efe2", 0.16)
    x = w.x(0.0)                                                                  # the party wall shows as a pilaster
    r.shade(r.box(x + 0.09, 0, x + 0.17, 5.9), SOOT, 0.4)
    r.fill(st["stone"], r.box(x - 0.09, 0, x + 0.09, 5.9), 0.8)
    w.drips(((-4.6, 3.5, 0.6), (1.1, 3.5, 0.5), (5.2, 5.4, 0.8), (-0.8, 5.4, 0.7)))


def back(w, st):
    clad(w, st, None)
    for side in (-1, 1):
        h, hs = house(st, side)
        low, up = HANG[h["who"]]
        w.window(side * 1.2, 1.10, 2.28, 1.20, hs, hang=low, name="kitchen window %d" % side)
        w.window(side * 3.0, 3.75, 4.95, 2.20, hs, hang=up, lights=3, name="back upper %d" % side)
        w.doorway(side * 3.0, 1.40, 0.0, 2.28, hs, "back doorway %d" % side, hall=mix(h["paper"], "#3a2a1c", 0.5))
        x0, x1 = w.span(side * 4.1 - 0.39, side * 4.1 + 0.39)                     # the plank beside each door
        op.door(w.r, x0, 0.02, x1, 2.23, h["door"], lights=False)
        theirs(w, h["who"], side, "back")
        oh.meter(w, side * 5.6, 1.35)
    w.pipe(-0.3, 0.05, EAVE)
    w.drips(((-1.2, 1.0, 0.6), (4.6, 3.6, 0.8), (-5.2, 5.4, 0.9)))


def side(w, st, way):
    s = -1 if way == "west" else 1
    h, hs = house(st, s)
    low, _ = HANG[h["who"]]
    clad(w, st, EAVE)
    w.window(0.60, 0.95, 2.28, 1.50, hs, hang=low, lights=2, name="side window " + way)
    r = w.r
    if h["who"] == "nets":
        a, b = sorted((w.x(-3.6), w.x(-1.6)))
        net(r, a, 0.5, b, 2.2)
    elif h["who"] == "potter":
        for i in range(5):
            pot(r, w.x(0.0) + i * 0.3, 0.96, 0.9 + 0.3 * (i % 2), ("#3f7a80", "#b0482f", "#d8a840", "#5a6a9a")[i % 4])
    elif h["who"] == "baker":
        loaf(r, w.x(0.3), 0.97, 1.3)
        loaf(r, w.x(0.95), 0.97, 1.1)
    elif h["who"] == "birds":
        bird(r, w.x(0.3), 0.97, "#c8502c", 1.3)
    elif h["who"] == "stars":
        star(r, w.x(-2.4), 4.6, 0.35)
        star(r, w.x(-1.6), 3.9, 0.16)
    else:
        r.fill("#2a2c30", r.oval(w.x(-2.6), 1.35, 0.55, 0.55))                    # a wheel off a bicycle, hung up
        op_c = w.x(-2.6)
        r.fill(st["stone"], r.oval(op_c, 1.35, 0.46, 0.46))
        for dx, dy in ((0.46, 0), (0, 0.46), (0.33, 0.33), (0.33, -0.33)):
            r.fill("#c8ccd0", r.line(op_c - dx, 1.35 - dy, op_c + dx, 1.35 + dy, 0.02))
    w.drips(((-3.0, 3.0, 0.7), (2.4, 5.4, 0.9)))


def room(r, paper, who, turn):
    hang = tuple((what, x + turn, y) for what, x, y in INDOOR[who])
    oh.papered(r, paper, None, mh.hexed(mix(paper, "#8a7a60", 0.35)), hang=hang)


def paint(st, png):
    s = Sheet(1024, 768, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", W, E, 0.0, RIDGE, 560, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", W, E, 0.0, RIDGE, 460, "back")
    back(p["back"], st)
    for way in ("west", "east"):
        p[way] = Wall(s, way, N, S, 0.0, EAVE, 250, way + " end")
        side(p[way], st, way)
    p["roof"] = s.place(240, 150, 9.5, 3.45, name="roof")
    oh.roofing(p["roof"], st["slate"], row=0.24, mend=1, moss=0.25)
    p["deck"] = s.place(200, 24, 12.0, 0.95, name="deck boards")
    oh.planks(p["deck"], st["wood"], 0.15)
    p["skirt"] = s.place(240, 32, 12.16, 1.50, name="hill footing")
    op.stone(p["skirt"], st["stone"], h=0.42, w=0.85, vary=0.03)
    p["skirt"].shade(p["skirt"].Y * 0 + 1, SOOT, 0.3)
    p["screen"] = s.place(30, 70, 0.95, 2.10, name="deck screen")
    oh.planks(p["screen"], st["wood"], 0.14)
    p["chimney"] = s.place(50, 70, 1.30, 2.40, name="chimney")
    op.stone(p["chimney"], "#736c61", h=0.3, w=0.55, vary=0.035)
    p["chimney"].shade(ramp(p["chimney"].Y, 1.6, 2.4), SOOT, 0.55)

    for key, side_ in (("a", -1), ("b", 1)):
        h = st[key]
        r = p["room" + key] = s.place(100, 90, 3.0, 2.7, name="room wall " + key)
        room(r, h["paper"], h["who"], 0.0)
    p["day"] = s.place(36, 44, 1.3, 1.6, name="window from indoors")
    oh.daylight(p["day"], st, None)
    p["floor"] = s.place(60, 60, 2.4, 2.4, name="floor indoors")
    oh.planks(p["floor"], st["floor"], 0.3)
    r = p["hearth"] = s.place(56, 96, 1.56, 3.10, name="hearth")
    op.stone(r, "#736c61", h=0.3, w=0.55, vary=0.035)
    r.fill("#171210", r.box(0.33, 0.05, 1.23, 0.95))
    r.fill("#e8701c", r.oval(0.78, 0.2, 0.24, 0.17), 0.85)
    r.fill("#ffc030", r.oval(0.78, 0.17, 0.12, 0.09))
    r.fill("#4a3322", r.box(0, 1.05, 1.56, 1.2))
    r = p["cupboard"] = s.place(110, 30, 3.2, 0.92, name="kitchen cupboards")
    r.fill("#5a6a64")
    r.fill("#bab3a5", r.box(0, 0.86, 3.2, 0.92))
    for i in range(5):
        r.raised(0.06 + i * 0.63, 0.10, 0.57 + i * 0.63, 0.80, 0.03, sunk=True)
        r.fill("#d8d2c0", r.box(0.22 + i * 0.63, 0.66, 0.40 + i * 0.63, 0.69))

    p.update(oh.swatches(s, dict(trim=st["trim"], under="#c8c2b2", dark="#1f1e1d", wood=st["wood"], top="#bab3a5", slate=st["slate"])))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def outside(k, p, st, far):
    tr, wd = p["trim"].uv(), p["wood"].uv()
    f, b = p["front"], p["back"]
    f.holed(k, S, () if far else FRONT, top=EAVE)
    b.holed(k, N, () if far else BACK, top=EAVE)
    for u0, u1 in ((W, 0.0), (0.0, E)):
        f.gable(k, S, EAVE, RIDGE, u0, u1)
        b.gable(k, N, EAVE, RIDGE, u0, u1)
    p["west"].flat(k, W, N, S, 0.0, EAVE)
    p["east"].flat(k, E, N, S, 0.0, EAVE)
    for cx, l, r in ((-3.0, 0.22, 0.0), (3.0, 0.0, 0.22)):
        oh.gable_roof(k, p["roof"], p["trim"], "z", cx, -4.74, 4.74, 3.0 + max(l, r), 5.39, 7.19, thick=0.09, far=far, board=0.18,
                      sides=(-1, 1))
    k.box(-0.45, 0.45, 5.6, 7.65, -2.05, -0.75, p["chimney"].uv(), "NSEW")
    if not far:
        k.up(-0.45, 0.45, -2.05, -0.75, 7.65, p["dark"].uv())
    # the deck, its screen, the footing under it all, the hoods
    k.up(W, E, S, S + 0.95, 0.0, p["deck"].uv())
    k.south(W, E, -0.20, 0.0, S + 0.95, p["skirt"].uv(0, 1.2, 12.0, 1.4))
    k.south(-6.08, 6.08, -1.5, -0.20, S + 0.08, p["skirt"].uv(0, 0, 12.16, 1.3))
    k.north(-6.08, 6.08, -1.5, 0.0, N - 0.08, p["skirt"].uv())
    k.west(N - 0.08, S + 0.08, -1.5, 0.0, -6.08, p["skirt"].uv(0, 0, 9.16, 1.5))
    k.east(N - 0.08, S + 0.08, -1.5, 0.0, 6.08, p["skirt"].uv(0, 0, 9.16, 1.5))
    k.box(-0.07, 0.07, 0.0, 2.10, S, S + 0.93, p["screen"].uv(), "SEW" if far else "SEWU")
    for x in (-3.0, 3.0):
        k.box(x - 1.0, x + 1.0, 2.43, 2.53, S, S + 0.84, p["slate"].uv(), "SU" if far else "SEWUD")
        if not far:
            k.box(x - 0.95, x + 0.95, 2.39, 2.49, N - 0.60, N, p["slate"].uv(), "NEWUD")
    if not far:
        k.up(-6.08, -6.0, N - 0.08, S + 0.08, 0.0, p["top"].uv())
        k.up(6.0, 6.08, N - 0.08, S + 0.08, 0.0, p["top"].uv())
        k.up(W, E, N - 0.08, N, 0.0, p["top"].uv())
        for doors, z, way in ((FRONT, S, "south"), (BACK, N, "north")):
            for x, w, _, h in doors:
                oh.jambs(k, tr, way, x - w / 2, x + w / 2, 0.0, h, z, T, sill=wd)


def inside(k, p, st):
    k.start_inside()
    y0, ceil = 0.02, GF - 0.02
    iz0, iz1 = N + T, S - T
    for key, side_, x0, x1 in (("a", -1, W + T, -0.14), ("b", 1, 0.14, E - T)):
        r = p["room" + key]
        front_door = [(side_ * 3.0, 1.44, 0.0, 2.30)]
        back_door = [(side_ * 3.0, 1.40, 0.0, 2.28)]
        oh.papers(k, r, "north", x0, x1, iz1, y0, ceil, front_door)
        oh.papers(k, r, "south", x0, x1, iz0, y0, ceil, back_door)
        oh.papers(k, r, "east", iz0, iz1, x0, y0, ceil)
        oh.papers(k, r, "west", iz0, iz1, x1, y0, ceil)
        oh.floor(k, p["floor"], x0, x1, iz0, iz1, y0, big=3.6)
        oh.floor(k, p["under"], x0, x1, iz0, iz1, ceil, big=12.0, down=True)
        day = p["day"].uv()
        for c, w, s0, s1 in ((side_ * 1.15, 1.40, 0.70, 2.30), (side_ * 4.85, 1.15, 0.85, 2.30)):
            k.plate("north", c - w / 2, c + w / 2, s0, s1, iz1, day)
        k.plate("south", side_ * 1.2 - 0.6, side_ * 1.2 + 0.6, 1.10, 2.28, iz0, day)
        k.plate("east" if side_ < 0 else "west", -0.15, 1.35, 0.95, 2.28, x0 if side_ < 0 else x1, day)
        # the kitchen run and the hearth: both solid already
        a, c = sorted((side_ * 5.05, side_ * E - side_ * T))
        k.box(a, c, y0, 0.90, -2.80, 0.40, p["cupboard"].uv(), "NSE" if side_ < 0 else "NSW", uvs={"N": p["wood"].uv(), "S": p["wood"].uv()})
        k.up(min(side_ * 5.03, c), max(side_ * 5.03, a) if side_ < 0 else c, -2.82, 0.42, 0.92, p["top"].uv())
        h0, h1 = sorted((side_ * 0.14, side_ * 0.64))
        k.box(h0, h1, y0, ceil, 0.32, 1.88, p["hearth"].uv(), "NSW" if side_ < 0 else "NSE",
              uvs={"N": p["hearth"].uv(0, 0, 0.3, 3.1), "S": p["hearth"].uv(1.26, 0, 1.56, 3.1)})


def indoors(q):
    x, y, z = q
    if -0.01 < y < GF and abs(x) < E - 0.2 and abs(z) < S - 0.2:
        return 1.10
    return None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far)
    if not far:
        inside(k, p, st)
    oh.bake(k, strength=0.28 if far else 0.55, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "damhead_hillside_duplex", STYLES, paint, model, "The painted hillside duplex at Damhead.")
