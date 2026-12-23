"""The painted furniture store: today's `kit_furniture_store` (30 x 20 m, parapet 5.80 m, entry crest 6.55 m) drawn the
painted way. A family furniture place by the highway: room sets lit up in both long windows, sale cards taped to the glass,
mattresses in their plastic and flat cartons out back by the bay.

Same doors (front pair, rear bay, rear staff door), stock room, room sets and solid shape as today's model, which is not
changed. Brick, the walnut band, the blank sign panel, windows, rugs and everything stacked out back are paint. It has a far
copy, <name>_far. The other painted stores borrow this file's shop windows and odds and ends.

Run with:  python3 art/build.py kit_furniture_store_painted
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

np = op.np
DARK, STEEL = "#2a2c2e", "#8c949a"


# ------------------------------------------------------------------ odds and ends for any store
def card(q, text, x, y, wide, high=0.45, paper="#f3ecd6", ink="#8c2f26", tape=True):
    """A card taped up."""
    q.fill(paper, q.box(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    q.shade(q.box(x - wide / 2, y - high / 2, x + wide / 2, y - high / 2 + 0.04), SOOT, 0.45)
    if tape:
        for s in (-1, 1):
            q.fill("#c9b98a", q.box(x + s * wide / 2 - 0.09, y + high / 2 - 0.06, x + s * wide / 2 + 0.09, y + high / 2 + 0.06), 0.85)
    lines = text.split("/")
    size = min(high * 0.62 / len(lines), min(wide * 0.9 / max(1.0, len(t) * 0.86) for t in lines))
    for i, t in enumerate(lines):
        q.letters(t, x, y + (len(lines) / 2 - i - 1) * size * 1.4 + size * 0.2, size, ink, thick=0.22, thin=0.15, serif=False)


def showwindow(w, a0, a1, y0, y1, name, frame="#4c4338", lights=3, show=None, warm=0.6, back="#6b4a34"):
    """A long display window in its metal frame: what is set out behind it (show(q, x0, y0, x1, y1)), then the glass."""
    q = w.cut(a0 - 0.08, a1 + 0.08, y0 - 0.14, y1 + 0.08, name)
    x0, b, x1, t = 0.08, 0.14, q.mw - 0.08, q.mh - 0.08
    q.fill(frame)
    q.raised(0, 0, q.mw, q.mh, 0.04)
    op.pane(q, x0, b, x1, t, seed_x=a0, warm=warm)
    m = q.box(x0, b, x1, t)
    q.fill(back, m * oh.ramp(t - q.Y, 0.0, 1.6), 0.55)
    q.fill("#e9c88a", m * q.oval((x0 + x1) / 2, b + 0.9, (x1 - x0) * 0.6, 1.9, 0.8), 0.40)
    q.fill(mix(back, "#c9a878", 0.5), q.box(x0, b, x1, b + 0.22))
    if show:
        show(q, x0, b + 0.16, x1, t)
    s = (q.X - x0) + (q.Y - b) * 0.55
    for at, wide, a in ((0.30, 0.55, 0.22), (0.42, 0.18, 0.18), (0.82, 0.40, 0.20)):
        q.light(m * np.clip(1 - np.abs(s - at * (x1 - x0)) / wide, 0, 1), "#dff0f0", a)
    for x in np.linspace(x0, x1, lights + 1)[1:-1]:
        q.fill(frame, q.box(x - 0.045, b, x + 0.045, t))
        q.light(q.box(x - 0.045, b, x - 0.015, t), "#ffffff", 0.3)
    q.shade(m * (1 - oh.ramp(t - q.Y, 0.0, 0.35)), NIGHT, 0.6)
    return q


def daywindow(w, a0, a1, y0, y1, name, frame="#4c4338", lights=3, ground="#77736a", green="#8f9c72"):
    """The same window from indoors: the day, the lot, parked roofs."""
    q = w.cut(a0 - 0.08, a1 + 0.08, y0 - 0.10, y1 + 0.08, name)
    x0, b, x1, t = 0.08, 0.10, q.mw - 0.08, q.mh - 0.08
    q.fill(frame)
    m = q.box(x0, b, x1, t)
    q.fill("#c4dbe2", m)
    q.light(m * oh.ramp(q.Y, b + 0.5, t), "#ffffff", 0.3)
    q.fill(green, q.box(x0, b, x1, b + 0.95) * (0.75 + 0.25 * q.noise(0.6, 0.3)))
    q.fill(ground, q.box(x0, b, x1, b + 0.55))
    for i, x in enumerate(np.arange(x0 + 0.5, x1 - 1.3, 2.1)):
        c = ("#8c3b34", "#56708c", "#d9d2bc", "#4a5a48")[i % 4]
        q.fill(c, q.box(x, b + 0.55, x + 1.3, b + 0.85))
        q.fill(c, q.box(x + 0.3, b + 0.85, x + 1.0, b + 1.08))
        for d in (0.28, 1.02):
            q.fill(DARK, q.oval(x + d, b + 0.55, 0.13, 0.13))
    for x in np.linspace(x0, x1, lights + 1)[1:-1]:
        q.fill(frame, q.box(x - 0.04, b, x + 0.04, t))
    q.raised(0, 0, q.mw, q.mh, 0.035)
    return q


def footing(w, a0, a1, bot, floor):
    r = w.r
    m = w.box(a0, a1, bot, floor)
    r.fill("#918f87", m)
    r.shade(m * r.noise(0.5, 0.25), STAIN, 0.45)
    r.shade(w.box(a0, a1, floor - 0.04, floor), SOOT, 0.5)
    r.shade((1 - oh.ramp(r.Y - (floor - bot), 0.0, 0.8)) * w.box(a0, a1, floor, floor + 0.9) * (0.3 + 0.7 * r.noise(0.6, 0.3)), STAIN, 0.5)


def carton(r, x, y, wide, high, colour="#b08b5a", word=""):
    """A carton seen face on, x its left, y its foot, in the piece's metres."""
    m = r.box(x, y, x + wide, y + high)
    r.fill(colour, m)
    r.light(r.box(x, y + high - 0.05, x + wide, y + high), "#fff0d0", 0.4)
    r.shade(r.box(x, y, x + 0.04, y + high), NIGHT, 0.4)
    r.shade(r.box(x, y, x + wide, y + 0.05), NIGHT, 0.55)
    r.fill("#d9cba4", r.box(x + wide * 0.42, y, x + wide * 0.56, y + high), 0.7)
    if word:
        r.letters(word, x + wide / 2, y + high * 0.3, min(high * 0.28, wide / (len(word) + 1)), "#5a3c24", thick=0.22, thin=0.15, serif=False)


def shelves(r, x0, x1, rows, colours, deep="#3a3d40"):
    """Racking with cartons on it."""
    for y in rows:
        a = x0 + 0.08
        while a < x1 - 0.45:
            wide, high = r.rng.uniform(0.3, 0.75), r.rng.uniform(0.28, 0.55)
            carton(r, a, y, min(wide, x1 - a - 0.05), high, colours[r.rng.integers(len(colours))])
            a += wide + r.rng.uniform(0.03, 0.2)
        r.fill(deep, r.box(x0, y - 0.07, x1, y))
    for x in np.arange(x0, x1 + 0.01, max(1.0, (x1 - x0) / max(1, round((x1 - x0) / 2.2)))):
        r.fill(deep, r.box(x - 0.035, 0, x + 0.035, rows[-1] + 0.6))


def meters(w, a, bot, n=2):
    """Electric meters and their conduit on a back wall."""
    r, x = w.r, w.x(a)
    r.fill("#8f938f", r.box(x - 0.02, 1.6 - bot, x + 0.02 + 0.5 * (n - 1), 3.9 - bot))
    r.fill("#767e83", r.box(x - 0.2, 1.0 - bot, x + 0.5 * n - 0.3, 1.55 - bot))
    for i in range(n):
        c = x + i * 0.5
        r.fill("#a4a7a0", r.box(c - 0.17, 1.55 - bot, c + 0.17, 2.0 - bot))
        r.raised(c - 0.17, 1.55 - bot, c + 0.17, 2.0 - bot, 0.03)
        r.fill("#dfe6e4", r.oval(c, 1.8 - bot, 0.12, 0.12))
        r.fill("#50585a", r.oval(c, 1.8 - bot, 0.08, 0.07))


def roofpaint(s, wide, deep, px, seed_units=5):
    r = s.place(px, round(px * deep / wide), wide, deep, name="roof")
    op.tar(r, 3.0)
    for i in range(seed_units):
        x, y = r.rng.uniform(1.5, wide - 2.5), r.rng.uniform(1.5, deep - 2.5)
        r.fill(NIGHT, r.box(x + 0.25, y - 0.25, x + 1.25, y + 0.75), 0.4)
        r.fill("#9aa1a4", r.box(x, y, x + 1.0, y + 1.0))
        r.fill("#565d60", r.oval(x + 0.5, y + 0.5, 0.36, 0.36))
        r.fill("#9aa1a4", r.oval(x + 0.5, y + 0.5, 0.09, 0.09))
    return r


def coping(k, uv, x0, x1, z0, z1, y, t=0.34):
    """The cap on a parapet, seen from above."""
    k.up(x0, x1, z1 - t, z1, y, uv)
    k.up(x0, x1, z0, z0 + t, y, uv)
    k.up(x0, x0 + t, z0 + t, z1 - t, y, uv)
    k.up(x1 - t, x1, z0 + t, z1 - t, y, uv)


def parapet_inside(k, r, x0, x1, z0, z1, y0, y1):
    """The parapet's inner faces, seen from the roof and from across the road."""
    k.south(x0, x1, y0, y1, z0, r.uv())
    k.north(x0, x1, y0, y1, z1, r.uv())
    k.east(z0, z1, y0, y1, x0, r.uv())
    k.west(z0, z1, y0, y1, x1, r.uv())


def parapet_paint(s, wide, high, colour="#b9b4a6"):
    r = s.place(384, 18, wide, high, name="parapet from the roof")
    r.fill(colour)
    r.mottle(2.0, 0.5, 0.1)
    r.shade(1 - oh.ramp(r.Y, 0.0, high * 0.4), SOOT, 0.55)
    r.light(r.box(0, high - 0.09, r.mw, high), "#ffffff", 0.3)
    r.shade(r.box(0, 0, r.mw, high) * ((r.X / 2.4) % 1 < 0.02), NIGHT, 0.4)
    return r


def inside_light(x, z0, z1, ceil):
    return lambda q: 1.04 if abs(q[0]) < x + 0.005 and z0 - 0.005 < q[2] < z1 + 0.005 and 0.0 < q[1] < ceil + 0.02 else None


# ------------------------------------------------------------------ this store
X, N, S, T = 15.0, -10.0, 10.0, 0.28
BOT, FLOOR, CEIL, ROOF, TOP, CREST = -0.45, 0.06, 4.40, 4.70, 5.80, 6.55
IX, IN, IS = X - T, N + T, S - T
VZ, VI = 8.80, 8.52                       # the recessed entry wall: its face, and its back
CHEEK = 2.92
WIN = (4.10, 14.10, 0.30, 3.60)           # one long window: from, to (either side of the middle), sill, head
SIDE_WIN = ((5.50, 4.60, 0.45, 3.40), (-1.50, 3.80, 2.20, 3.40))
STAFF, BAY = (-8.50, 1.40, FLOOR, 2.31), (8.50, 3.20, FLOOR, 3.06)
DOORS = (0.0, 2.40, FLOOR, 2.61)
PASS = (4.20, 2.60, FLOOR, 2.46)

STYLE = dict(seed=9101, trim="#ded8ca", cedar="#6e472d", brick="#b89b78", frame="#4c4338")


def sofa_shape(q, x, y, wide, colour):
    q.fill(mix(colour, "#000000", 0.25), q.box(x, y + 0.25, x + wide, y + 1.0))
    q.fill(colour, q.box(x + 0.28, y + 0.25, x + wide - 0.28, y + 0.65))
    for i in range(3):
        a = x + 0.3 + i * (wide - 0.6) / 3
        q.raised(a, y + 0.62, a + (wide - 0.6) / 3, y + 0.98, 0.06)
    for a in (x, x + wide - 0.3):
        q.fill(colour, q.box(a, y + 0.25, a + 0.3, y + 0.78))
        q.light(q.oval(a + 0.15, y + 0.78, 0.17, 0.08), "#ffe0c0", 0.4)
    for a in (x + 0.1, x + wide - 0.2):
        q.fill("#3c2616", q.box(a, y, a + 0.1, y + 0.25))


def lamp_shape(q, x, y, tall=1.6):
    q.fill("#ffdf9a", q.oval(x, y + tall, 0.8, 0.75, 0.9), 0.45)
    q.fill("#3c2616", q.box(x - 0.025, y, x + 0.025, y + tall))
    q.fill("#f7d994", q.poly([(x - 0.3, y + tall - 0.15), (x + 0.3, y + tall - 0.15), (x + 0.17, y + tall + 0.25), (x - 0.17, y + tall + 0.25)]))


def living_set(q, x0, y0, x1, y1):
    q.fill("#8f4938", q.box(x0 + 0.6, y0 - 0.12, x1 - 1.4, y0 + 0.06))
    lamp_shape(q, x0 + 0.7, y0)
    sofa_shape(q, x0 + 1.3, y0, 2.8, "#a2563e")
    q.fill("#5a3a24", q.box(x0 + 4.5, y0 + 0.42, x0 + 5.7, y0 + 0.55))
    for a in (4.6, 5.5):
        q.fill("#5a3a24", q.box(x0 + a, y0, x0 + a + 0.1, y0 + 0.42))
    q.fill("#476f3a", q.oval(x0 + 5.1, y0 + 0.78, 0.22, 0.26))
    sofa_shape(q, x0 + 6.0, y0, 1.6, "#d8cfbc")
    lamp_shape(q, x0 + 8.1, y0, 1.5)
    q.fill("#c4963f", q.box(x0 + 2.0, y0 + 1.55, x0 + 3.3, y0 + 2.45))
    q.fill("#8fb0c0", q.box(x0 + 2.1, y0 + 1.65, x0 + 3.2, y0 + 2.35))
    q.fill("#5f7348", q.poly([(x0 + 2.1, y0 + 1.65), (x0 + 3.2, y0 + 1.65), (x0 + 2.6, y0 + 2.1)]))
    card(q, "3 PIECES/599", x0 + 5.1, y0 + 2.1, 1.5, 0.85)
    card(q, "FREE DELIVERY", x1 - 1.45, y0 + 2.7, 2.3, 0.45, "#e8c53a", "#5a2418")
    card(q, "SALE", x1 - 0.9, y0 + 1.6, 1.2, 0.6, "#c0432c", "#fff0d0")


def dining_set(q, x0, y0, x1, y1):
    q.fill("#586e5c", q.box(x0 + 2.2, y0 - 0.12, x1 - 1.6, y0 + 0.06))
    card(q, "SALE", x0 + 0.95, y0 + 1.6, 1.2, 0.6, "#c0432c", "#fff0d0")
    card(q, "NO PAYMENTS/TIL SPRING", x0 + 1.7, y0 + 2.7, 2.6, 0.7, "#e8c53a", "#5a2418")
    q.fill("#7c5534", q.box(x0 + 3.0, y0 + 0.75, x0 + 6.4, y0 + 0.9))
    for a in (3.3, 5.95):
        q.fill("#5a3a24", q.box(x0 + a, y0, x0 + a + 0.16, y0 + 0.75))
    for i in range(4):
        x = x0 + 3.35 + i * 0.82
        q.fill("#dfd7c8", q.box(x, y0 + 0.5, x + 0.5, y0 + 1.35))
        q.fill("#5a3a24", q.box(x + 0.02, y0, x + 0.09, y0 + 0.5))
        q.fill("#5a3a24", q.box(x + 0.41, y0, x + 0.48, y0 + 0.5))
        q.fill("#f3ecd6", q.oval(x + 0.62, y0 + 0.96, 0.14, 0.05))
    for x in (x0 + 4.1, x0 + 5.3):
        q.fill("#c9a14e", q.box(x - 0.02, y0 + 0.9, x + 0.02, y0 + 1.25))
        q.fill("#ffdf9a", q.oval(x, y0 + 1.33, 0.05, 0.08))
    q.fill("#2a2624", q.box(x0 + 4.68, y0 + 2.5, x0 + 4.72, y1))
    q.fill("#ffdf9a", q.oval(x0 + 4.7, y0 + 2.3, 0.8, 0.55, 0.9), 0.55)
    q.fill("#e8dfc4", q.poly([(x0 + 4.3, y0 + 2.3), (x0 + 5.1, y0 + 2.3), (x0 + 4.85, y0 + 2.6), (x0 + 4.55, y0 + 2.6)]))
    q.fill("#6e472d", q.box(x0 + 7.0, y0, x0 + 9.2, y0 + 1.1))
    for i in range(3):
        q.raised(x0 + 7.08 + i * 0.7, y0 + 0.15, x0 + 7.72 + i * 0.7, y0 + 0.95, 0.05, sunk=True)
    for i, c in enumerate(("#a8472f", "#d9c27a", "#56708c")):
        q.fill(c, q.oval(x0 + 7.4 + i * 0.6, y0 + 1.3, 0.14, 0.22))


def brickwork(w, a0, a1, top):
    op.brick(w.r, STYLE["brick"])
    footing(w, a0, a1, BOT, FLOOR)
    w.band(top - 0.14, top + 0.02, STYLE["trim"])


def front(w):
    r = w.r
    brickwork(w, -X, X, TOP)
    # the crest, its cap, and the walnut band right across
    r.fill("#c6ab86", w.box(-7.6, 7.6, CEIL, CREST), 0.35)
    for a in (-7.6, 7.45):
        r.shade(w.box(a, a + 0.15, TOP, CREST), SOOT, 0.4)
    w.band(CREST - 0.02, CREST + 0.16, STYLE["trim"], -7.7, 7.7)
    w.band(4.38, 4.74, STYLE["cedar"])
    r.shade(w.box(-X, X, 4.38, 4.74) * (((r.X / 0.3) % 1) < 0.08), NIGHT, 0.5)
    q = w.cut(-7.0, 7.0, 4.88, 6.03, "sign panel")                       # blank: the store's name goes on it
    q.fill("#4c4338")
    q.fill("#f6f2e8", q.box(0.09, 0.09, q.mw - 0.09, q.mh - 0.09))
    q.mottle(1.2, 0.5, 0.05)
    for x in (0.8, 4.4, 9.9, 13.1):
        q.drip(x, q.mh - 0.09, 0.6, 0.09, STAIN, 0.3)
    for i, (a, show) in enumerate(((-WIN[1], living_set), (WIN[0], dining_set))):
        showwindow(w, a, a + 10.0, WIN[2], WIN[3], "show window %d" % (i + 1), STYLE["frame"], 3, show)
        r.shade(w.box(a - 0.1, a + 10.1, WIN[3] + 0.08, WIN[3] + 0.2), SOOT, 0.4)
        w.band(0.16, 0.30, STYLE["trim"], a - 0.12, a + 10.12)
        r.shade(w.box(a, a + 10.0, FLOOR, 0.16) * r.noise(0.4, 0.2), STAIN, 0.4)
    for a in (-14.6, -3.66, 3.66, 14.6):                                  # stone lamps between
        x, y = w.x(a), 2.6 - BOT
        r.light(r.oval(x, y, 0.5, 0.8, 0.9), "#ffd890", 0.35)
        r.fill("#3a3128", r.box(x - 0.13, y - 0.3, x + 0.13, y + 0.3))
        r.fill("#ffe6a6", r.box(x - 0.08, y - 0.22, x + 0.08, y + 0.2))
    # what the far copy shows of the entry
    q = w.cut(-3.2, 3.2, FLOOR, CEIL, "entry from far off")
    q.fill("#ded8ca")
    q.shade(1 - oh.ramp(4.3 - q.Y, 0.0, 1.6), NIGHT, 0.65)
    for a, b in ((0.4, 1.8), (4.6, 6.0)):
        op.pane(q, a, 0.25, b, 3.4, warm=0.5)
    q.fill("#2b2018", q.box(2.0, 0, 4.4, 2.55))
    op.pane(q, 2.0, 2.65, 4.4, 3.4, warm=0.5)
    for x in (-13.0, -5.5, 2.0, 11.0):
        r.drip(w.x(x), TOP - 0.14 - BOT, r.rng.uniform(0.7, 1.5), 0.14, STAIN, 0.35)


def vestibule(s, p):
    """The wall at the back of the porch, and the cheeks either side of it."""
    w = p["entry"] = Wall(s, "south", -CHEEK, CHEEK, FLOOR, CEIL, 200, "entry wall")
    r = w.r
    r.fill("#ded8ca")
    op.stone(r, "#ded8ca", h=0.55, w=1.1)
    for a in (-2.10, 2.10):
        q = w.cut(a - 0.78, a + 0.78, 0.24, 3.52, "sidelight %d" % (1 + (a > 0)))
        q.fill("#4c4338")
        op.pane(q, 0.08, 0.06, 1.48, 3.21, seed_x=a, warm=0.6)
        q.fill("#4c4338", q.box(0.74, 0.06, 0.82, 3.21))
        if a < 0:
            card(q, "OPEN/10 TO 8", 0.78, 1.5, 1.0, 0.6)
        else:
            card(q, "MATTRESS/SALE", 0.78, 1.5, 1.2, 0.7, "#c0432c", "#fff0d0")
    q = w.cut(-1.28, 1.28, 2.61, 3.52, "transom")
    q.fill("#4c4338")
    op.pane(q, 0.08, 0.10, 2.48, 0.84, seed_x=1.0, warm=0.7)
    q.letters("COME ON IN", 1.28, 0.34, 0.24, "#f6edd2", thick=0.2, thin=0.14, serif=False, shade="#1d1a18")
    r.shade(oh.ramp(r.Y, 3.0, 4.34), NIGHT, 0.45)
    c = p["cheek"] = s.place(36, 100, 1.2, 4.34, name="entry cheek")
    op.stone(c, "#ded8ca", h=0.55, w=0.9)
    card(c, "WE HAUL/THE OLD/ONE AWAY", 0.6, 1.7, 0.9, 0.9)
    c.shade(oh.ramp(c.Y, 3.0, 4.34), NIGHT, 0.45)
    c.shade(1 - oh.ramp(c.Y, 0.0, 0.5), STAIN, 0.45)
    r = p["soffit"] = s.place(96, 20, 6.4, 1.3, name="entry soffit")
    r.fill(STYLE["cedar"])
    r.shade((r.X / 0.25) % 1 < 0.1, NIGHT, 0.5)
    r.fill("#fff1cc", r.box(1.5, 0.45, 4.9, 0.85))
    r = p["mat"] = s.place(96, 28, 5.84, 1.2, name="entry floor")
    r.fill("#908e88")
    r.mottle(0.6, 0.5, 0.12)
    r.fill("#3f3830", r.box(1.6, 0.15, 4.2, 1.0))
    r.shade(r.box(1.7, 0.25, 4.1, 0.9) * ((r.X / 0.1) % 1 < 0.4), NIGHT, 0.4)


def side(w, east):
    r = w.r
    brickwork(w, N, S, TOP)
    w.band(4.38, 4.56, STYLE["cedar"])
    for i, (z, wide, sill, head) in enumerate(SIDE_WIN):
        def show(q, x0, y0, x1, y1, i=i):
            if i == 0:
                sofa_shape(q, x0 + 0.4, y0, 2.4, "#56708c" if east else "#6f7a45")
                lamp_shape(q, x1 - 0.8, y0)
                card(q, "SALE", x1 - 1.0, y0 + 2.2, 1.2, 0.55, "#c0432c", "#fff0d0")
            else:
                for j, c in enumerate(("#a8472f", "#d9c27a", "#56708c", "#6f7a45", "#8f4938")):
                    q.fill(c, q.box(x0 + 0.25 + j * 0.68, y0, x0 + 0.78 + j * 0.68, y1 - 0.2))
                    q.shade(q.box(x0 + 0.25 + j * 0.68, y0, x0 + 0.34 + j * 0.68, y1), NIGHT, 0.4)
        showwindow(w, z - wide / 2, z + wide / 2, sill, head, "side window %d" % (i + 1), STYLE["frame"], 3 if i == 0 else 4, show)
        w.band(sill - 0.14, sill, STYLE["trim"], z - wide / 2 - 0.12, z + wide / 2 + 0.12)
        w.drips(((z - wide / 2, sill - 0.14, 0.6), (z + wide / 2 - 0.3, sill - 0.14, 0.4)))
    if east:                                                              # the old painted words, going
        x = w.x(-6.6)
        r.letters("BEDS", x, 3.05 - BOT, 0.8, "#f1e8d4", thick=0.22, thin=0.13, serif=False, alpha=0.7)
        r.letters("SOFAS", x, 2.05 - BOT, 0.8, "#f1e8d4", thick=0.22, thin=0.13, serif=False, alpha=0.7)
        r.letters("TABLES", x, 1.05 - BOT, 0.8, "#f1e8d4", thick=0.22, thin=0.13, serif=False, alpha=0.7)
        r.fill(STYLE["brick"], oh.ramp(r.noise(0.25, 0.2), 0.55, 0.78) * w.box(-10, -3, 0.9, 4.0), 0.75)
    else:
        oh.ivy(w, -9.9, -7.0, FLOOR, 3.6)
        meters(w, -5.6, BOT, 1)
    w.pipe(-9.7 if east else -4.9, 0.1, TOP - 0.2, "#8f938f", 0.14)
    for z in (-8.0, -3.4, 1.6, 8.6):
        r.drip(w.x(z), TOP - 0.14 - BOT, r.rng.uniform(0.8, 1.8), 0.16, STAIN, 0.35)


def rear(w):
    r = w.r
    op.brick(r, "#a89377")
    footing(w, -X, X, BOT, FLOOR)
    w.band(TOP - 0.14, TOP + 0.02, STYLE["trim"])
    y = lambda v: v - BOT
    # the doors as the far copy sees them
    w.doorway(STAFF[0], STAFF[1], STAFF[2], STAFF[3], STYLE, "staff doorway", hall="#4b3b2a")
    q = w.cut(BAY[0] - 1.75, BAY[0] + 1.75, FLOOR, 3.20, "bay doorway")
    q.fill(STEEL)
    q.fill("#2b2620", q.box(0.15, 0, 3.35, 3.0))
    q.fill("#4d3c2e", q.box(0.15, 2.64, 3.35, 3.0))
    q.shade((q.Y / 0.09 % 1 < 0.2) * q.box(0.15, 2.64, 3.35, 3.0), NIGHT, 0.5)
    for d in (-1.85, 1.85):                                               # dock bumpers
        x = w.x(BAY[0] + d)
        r.fill("#2a2624", r.box(x - 0.14, y(0.22), x + 0.14, y(1.10)))
        r.light(r.box(x - 0.14, y(1.02), x + 0.14, y(1.10)), "#ffffff", 0.3)
    r.fill("#c9a13a", r.box(w.x(10.2), y(FLOOR), w.x(6.8), y(0.2)) * ((r.X + r.Y) / 0.3 % 1 < 0.5))
    x = w.x(BAY[0])
    card(r, "DELIVERIES", x, y(3.55), 2.6, 0.5, "#e9e2cc", "#2b2825", tape=False)
    # mattresses in their plastic, leaning
    for i, a in enumerate((4.6, 3.2, 1.9)):
        x = w.x(a)
        m = r.poly([(x - 0.75, y(FLOOR)), (x + 0.75, y(FLOOR)), (x + 0.95, y(2.25 - i * 0.12)), (x - 0.55, y(2.35 - i * 0.12))])
        r.shade(np.roll(m, (0, int(0.25 * r.nx / r.mw)), (0, 1)), NIGHT, 0.35)
        r.fill(("#d9dcda", "#c9d2dc", "#e2ddd0")[i], m)
        r.shade(m * ((r.Y / 0.4) % 1 < 0.08), "#56646e", 0.6)
        r.light(m * np.clip(1 - np.abs(((r.X + r.Y * 0.6) % 1.3) - 0.3) / 0.12, 0, 1), "#ffffff", 0.7)
    # flattened cartons, a heap of crates, an old sofa waiting for the truck
    for i, c in enumerate(("#b08b5a", "#a07a4a", "#bb9868", "#98744a")):
        x = w.x(-0.2 - i * 0.35)
        r.fill(c, r.poly([(x - 0.8, y(FLOOR)), (x + 0.7, y(FLOOR)), (x + 0.85, y(1.5 - i * 0.14)), (x - 0.65, y(1.55 - i * 0.14))]))
        r.shade(r.line(x - 0.7, y(0.8), x + 0.75, y(0.76), 0.025), SOOT, 0.6)
    sofa_shape(r, w.x(-3.9), y(FLOOR), 2.6, "#7a6a4a")
    r.shade(r.box(w.x(-3.9), y(FLOOR), w.x(-3.9) + 2.6, y(1.1)) * r.noise(0.3, 0.2), "#3a2c20", 0.6)
    x = w.x(-5.2)
    for i, (dx, dy) in enumerate(((0, 0), (0.95, 0), (0.4, 0.75))):
        carton(r, x + dx - 0.5, y(FLOOR) + dy, 0.9, 0.72, word="SOFA" if i != 1 else "LAMP")
    meters(w, -11.5, BOT, 2)
    oh.lantern(w, -7.4, 2.45)
    oh.lantern(w, 10.6, 2.9)
    for a in (-14.6, -1.8, 14.6):
        w.pipe(a, 0.1, TOP - 0.2, "#8f938f", 0.14)
    for a in (-12.8, -9.5, -6.0, -2.5, 1.0, 6.0, 11.0, 13.6):
        r.drip(w.x(a), y(TOP - 0.14), r.rng.uniform(0.9, 2.6), 0.2, STAIN, 0.4)
    r.shade((1 - oh.ramp(r.Y, 0.5, 2.2)) * (0.3 + 0.7 * r.noise(0.9, 0.5)), STAIN, 0.5)


def showroom_wall(w, a0, a1, colour="#efe6d2"):
    r = w.r
    r.fill(colour)
    r.mottle(2.0, 1.4, 0.06)
    w.band(FLOOR, 0.22, STYLE["cedar"])
    w.band(3.82, 3.92, STYLE["cedar"])
    r.shade(oh.ramp(r.Y, r.mh - 0.7, r.mh), STAIN, 0.3)


def prints(w, places, y=2.3):
    for i, a in enumerate(places):
        x, v = w.x(a), y - w.y0
        r = w.r
        r.shade(r.box(x - 0.55, v - 0.48, x + 0.65, v + 0.36), SOOT, 0.4)
        r.fill("#c4963f", r.box(x - 0.6, v - 0.42, x + 0.6, v + 0.42))
        r.fill(("#8fb0c0", "#c9a14e", "#7c9a58", "#b56a54")[i % 4], r.box(x - 0.52, v - 0.34, x + 0.52, v + 0.34))
        r.fill("#4a5a48", r.poly([(x - 0.5, v - 0.34), (x + 0.5, v - 0.34), (x - 0.1 + 0.2 * (i % 2), v + 0.1)]))


def indoors(s, p):
    for way, name, east in (("east", "inwest", False), ("west", "ineast", True)):
        w = p[name] = Wall(s, way, IN, IS, FLOOR, CEIL, 512, "east wall indoors" if east else "west wall indoors")
        showroom_wall(w, IN, IS)
        for i, (z, wide, sill, head) in enumerate(SIDE_WIN):
            daywindow(w, z - wide / 2, z + wide / 2, sill, head, "%s window indoors %d" % (name, i + 1), STYLE["frame"], 3 if i == 0 else 4)
        prints(w, (8.8, -4.0, 2.0) if east else (8.8, 1.9, -4.2))
        r = w.r
        for k, c in enumerate(("#8f4938", "#586e5c", "#3b4e66", "#c9a14e", "#7a6a8a")):   # rugs hung on a rail
            x = w.x(-8.8 + k * 0.75) if not east else w.x(-4.9 + k * 0.0) + k * 0.7
            if not east:
                r.fill(c, r.box(x - 0.3, 0.6, x + 0.3, 2.9))
                r.raised(x - 0.24, 0.7, x + 0.24, 2.8, 0.05)
        if not east:
            a, b = w.span(-9.2, -5.4)
            r.fill(DARK, r.box(a, 2.9, b, 2.98))
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 640, "front wall indoors")
    showroom_wall(w, -IX, IX)
    for i, a in enumerate((-WIN[1], WIN[0])):
        daywindow(w, a, a + 10.0, WIN[2], WIN[3], "front window indoors %d" % (i + 1), STYLE["frame"], 3)
    w = p["invest"] = Wall(s, "north", -CHEEK, CHEEK, FLOOR, CEIL, 144, "entry wall indoors")
    showroom_wall(w, -CHEEK, CHEEK)
    for a in (-2.10, 2.10):
        daywindow(w, a - 0.7, a + 0.7, 0.30, 3.45, "sidelight indoors %d" % (1 + (a > 0)), STYLE["frame"], 2, "#908e88", "#b9b4a6")
    daywindow(w, -1.2, 1.2, 2.73, 3.45, "transom indoors", STYLE["frame"], 2, "#908e88", "#b9b4a6")
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 640, "back wall indoors")
    showroom_wall(w, -IX, IX, "#d8d2c2")
    r = w.r
    for a in (-7.0, -2.4):
        b0, b1 = w.span(a, a + 4.0)
        shelves(r, b0, b1, (0.5, 1.4, 2.3), ("#b08b5a", "#a07a4a", "#bb9868"))
    b0, b1 = w.span(2.0, 6.3)
    shelves(r, b0, b1, (0.4, 1.3, 2.2), ("#b08b5a", "#c9d2dc", "#a07a4a"))
    b0, b1 = w.span(10.6, 14.4)
    shelves(r, b0, b1, (0.4, 1.3, 2.2), ("#b08b5a", "#c9d2dc", "#a07a4a"))
    for i in range(5):                                                    # fabric swatches and a sign
        x = w.x(-13.9 + i * 0.6)
        r.fill(("#964e3b", "#dfd7c8", "#48617a", "#586e5c", "#c9a14e")[i], r.box(x - 0.25, 1.2, x + 0.25, 2.2))
    card(r, "ASK ABOUT FABRICS", w.x(-12.7), 2.65, 3.0, 0.5, tape=False)
    card(r, "STAFF ONLY", w.x(-8.5), 2.7, 1.3, 0.4, tape=False)
    w = p["screen"] = Wall(s, "south", -3.2, 3.2, FLOOR, 2.36, 128, "room divider")
    r = w.r
    r.fill("#e4dccb")
    r.mottle(1.0, 0.8, 0.07)
    prints(w, (-1.6, 0.2), 1.5)
    r.fill(STYLE["cedar"], r.box(0, 2.2, r.mw, 2.3))
    r.fill(STYLE["cedar"], r.box(0, 0, r.mw, 0.12))
    card(r, "599", 5.6, 1.0, 0.9, 0.5, "#e8c53a", "#5a2418", tape=False)
    w = p["stock"] = Wall(s, "south", 1.49, IX, FLOOR, CEIL, 224, "stock room wall from the floor")
    showroom_wall(w, 1.49, IX)
    card(w.r, "PICK UP HERE", w.x(PASS[0]), 3.1, 2.4, 0.5, "#e9e2cc", "#2b2825", tape=False)
    prints(w, (7.2, 9.4), 2.1)
    r = p["floor"] = s.place(416, 262, 2 * IX, VI - IN, name="showroom floor")   # y runs from the front to the back
    r.fill("#cfc6b8")
    r.mottle(0.5, 0.5, 0.12)
    r.shade(r.noise(2.5, 2.5), STAIN, 0.2)
    at = lambda x, z: (x + IX, VI - z)
    a, _ = at(-2.4, 0)
    r.fill("#b59066", r.box(a, VI - 8.8, a + 4.8, VI + 5.2))
    r.shade(r.box(a, VI - 8.8, a + 4.8, VI + 5.2) * (((r.X / 0.2) % 1 < 0.09) | ((r.Y / 1.7 + np.floor(r.X / 0.2) * 0.37) % 1 < 0.03)), STAIN, 0.6)
    for cx, cz, deep, c in ((-8.8, 5.2, 4.2, "#8f4938"), (8.8, 5.2, 4.2, "#586e5c"), (-8.8, -2.4, 4.4, "#3b4e66")):
        x, y = at(cx, cz)
        r.fill(c, r.box(x - 2.6, y - deep / 2, x + 2.6, y + deep / 2))
        for d, col in ((0.18, "#d9c9a0"), (0.42, "#d9c9a0")):
            r.fill(col, np.maximum(r.box(x - 2.6 + d, y - deep / 2 + d, x + 2.6 - d, y + deep / 2 - d) - r.box(x - 2.6 + d + 0.09, y - deep / 2 + d + 0.09, x + 2.6 - d - 0.09, y + deep / 2 - d - 0.09), 0), 0.8)
    r.shade(r.box(IX + 1.6, VI + 5.6, r.mw, r.mh), "#7a7468", 0.5)
    r.shade(r.oval(IX, 0.6, 2.2, 1.6, 0.8), STAIN, 0.45)
    r = p["ceiling"] = s.place(128, 82, 2 * IX, VI - IN, name="ceiling")
    r.fill("#e6e0cc")
    r.shade(((r.X / 1.2) % 1 < 0.06) | ((r.Y / 1.2) % 1 < 0.08), "#8a8268", 0.5)
    r.shade(r.noise(3.0, 3.0) ** 2, STAIN, 0.3)


def furniture(s, p):
    r = p["sofaf"] = s.place(72, 26, 2.5, 0.9, name="sofa front")
    r.fill("#964e3b")
    r.mottle(0.3, 0.3, 0.1)
    r.shade(r.box(0, 0, r.mw, 0.16), NIGHT, 0.7)
    for x in np.arange(0, r.mw + 0.01, r.mw / 3):
        r.shade(r.box(x - 0.025, 0.16, x + 0.025, r.mh), NIGHT, 0.45)
    r.light(r.box(0, 0.7, r.mw, 0.82), "#ffd9c0", 0.35)
    r = p["bedtop"] = s.place(44, 52, 1.85, 2.15, name="bed top")         # y up is toward the headboard
    r.fill("#48617a")
    r.shade(((r.X / 0.37) % 1 < 0.07) | ((r.Y / 0.37) % 1 < 0.07), NIGHT, 0.3)
    r.fill("#efe9da", r.box(0, 1.45, r.mw, r.mh))
    r.fill("#d8cfbc", r.box(0, 1.4, r.mw, 1.55))
    r = p["drawers"] = s.place(44, 24, 1.55, 0.88, name="dresser front")
    r.fill("#7c5534")
    r.mottle(0.5, 0.1, 0.12)
    for y in (0.08, 0.34, 0.60):
        for x in (0.08, 0.80):
            r.raised(x, y, x + 0.67, y + 0.2, 0.035, sunk=True)
            r.fill("#c9a14e", r.box(x + 0.25, y + 0.08, x + 0.42, y + 0.13))
    r = p["wood"] = s.place(64, 32, 2.6, 1.15, name="table top")
    r.fill("#7c5534")
    r.shade(r.noise(1.2, 0.08), "#3a2414", 0.45)
    r.fill("#f3ecd6", r.oval(0.5, 0.6, 0.19, 0.19))
    r.fill("#f3ecd6", r.oval(2.1, 0.55, 0.19, 0.19))
    r.fill("#56708c", r.oval(1.3, 0.57, 0.14, 0.14))
    r.fill("#476f3a", r.oval(1.3, 0.62, 0.2, 0.16), 0.8)
    r = p["chair"] = s.place(18, 30, 0.5, 0.82, name="dining chair")
    r.fill("#dfd7c8")
    r.mottle(0.15, 0.15, 0.08)
    r.shade(r.box(0, 0, r.mw, 0.36), NIGHT, 0.55)
    for x in (0.0, 0.43):
        r.fill("#5a3a24", r.box(x, 0, x + 0.07, 0.4))
    r.fill("#5a3a24", r.box(0, 0.38, r.mw, 0.45))
    r.raised(0.05, 0.48, 0.45, 0.78, 0.04)
    r = p["credenza"] = s.place(84, 24, 3.4, 0.88, name="sales desk front")
    r.fill("#7c5534")
    for i in range(4):
        r.raised(0.1 + i * 0.83, 0.12, 0.85 + i * 0.83, 0.76, 0.05, sunk=True)
    r.shade(r.box(0, 0, r.mw, 0.1), NIGHT, 0.6)
    r = p["desk"] = s.place(84, 22, 3.52, 0.82, name="sales desk top")
    r.fill("#ded8ca")
    r.mottle(0.3, 0.3, 0.08)
    r.fill("#f8f4e6", r.box(0.4, 0.2, 0.8, 0.65))
    r.fill("#2a2c2e", r.box(1.6, 0.3, 2.1, 0.7))
    r.fill("#a8472f", r.oval(2.8, 0.45, 0.18, 0.18))
    r.fill("#56708c", r.box(3.0, 0.2, 3.3, 0.45))
    p.update(oh.swatches(s, dict(rust="#964e3b", cream="#dfd7c8", oak="#7c5534", walnut="#5a3a24", bed="#48617a", stone="#ded8ca",
                                 door="#4d3c2e", lamp="#fff1cc", concrete="#908e88", steel=STEEL, cedar="#6e472d", plaster="#efe6d2")))


def paint(st, png):
    s = Sheet(1024, 1280, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -X, X, BOT, CREST + 0.18, 900, "front")
    front(p["front"])
    p["back"] = Wall(s, "north", -X, X, BOT, TOP + 0.02, 768, "back")
    rear(p["back"])
    for way, name in (("east", "east"), ("west", "west")):
        p[name] = Wall(s, way, N, S, BOT, TOP + 0.02, 500, way + " side")
        side(p[name], way == "east")
    vestibule(s, p)
    p["roof"] = roofpaint(s, 2 * IX, 2 * (S - T), 192)
    p["parapet"] = parapet_paint(s, 2 * IX, TOP - ROOF)
    indoors(s, p)
    furniture(s, p)
    s.save(png)
    return s, p


def shell(k, p, far):
    front_ = p["front"]
    front_.holed(k, S, () if far else [(0.0, 2 * CHEEK, FLOOR, CEIL)], top=TOP)
    front_.flat(k, S, -7.6, 7.6, TOP, CREST)
    p["back"].holed(k, N, () if far else [STAFF, BAY], top=TOP)
    p["east"].flat(k, X, N, S, BOT, TOP)
    p["west"].flat(k, -X, N, S, BOT, TOP)
    stone, par = p["stone"].uv(), p["parapet"]
    k.up(-IX, IX, IN, IS, ROOF, p["roof"].uv())
    k.box(-7.6, 7.6, TOP, CREST, S - 1.24, S, par.uv(), "NEW")            # the crest from behind
    k.up(-7.7, 7.7, S - 1.30, S + 0.06, CREST + 0.02, stone)
    coping(k, stone, -X, X, N, S, TOP)
    parapet_inside(k, par, -IX, IX, IN, IS, ROOF, TOP)


def block(k, x0, x1, y0, y1, z0, z1, uv, sides="NSEWU", **uvs):
    k.box(x0, x1, y0, y1, z0, z1, uv, sides, uvs=uvs)


def sets(k, p):
    """The room sets and the sales desk, box for box what is solid."""
    F = FLOOR
    rust, cream, oak, walnut = (p[n].uv() for n in ("rust", "cream", "oak", "walnut"))
    # living room
    cx, cz = -8.8, 5.2
    block(k, cx - 1.25, cx + 1.25, F + 0.06, F + 0.62, cz - 1.61, cz - 0.69, rust, "SEWU", S=p["sofaf"].uv())
    block(k, cx - 1.25, cx + 1.25, F + 0.50, F + 0.94, cz - 1.60, cz - 1.36, rust)
    block(k, cx - 0.725, cx + 0.725, F + 0.09, F + 0.55, cz - 0.04, cz + 0.74, walnut, "NSEWU", U=p["wood"].uv())
    block(k, cx - 2.40, cx - 1.50, F + 0.06, F + 0.70, cz - 0.10, cz + 0.80, cream)
    # dining room
    cx, cz = 8.8, 5.2
    block(k, cx - 1.30, cx + 1.30, F + 0.72, F + 0.80, cz - 0.575, cz + 0.575, oak, "NSEWUD", U=p["wood"].uv())
    for dx in (-0.95, 0.95):
        block(k, cx + dx - 0.07, cx + dx + 0.07, F + 0.02, F + 0.72, cz - 0.425, cz + 0.425, walnut, "NSEW")
    for dx in (-0.85, 0.0, 0.85):
        for dz in (-0.82, 0.82):
            c = p["chair"].uv()
            block(k, cx + dx - 0.25, cx + dx + 0.25, F + 0.04, F + 0.86, cz + dz - 0.24, cz + dz + 0.24, c, "NSEWU", U=p["cream"].uv())
    # bedroom
    cx, cz = -8.8, -2.4
    block(k, cx - 0.925, cx + 0.925, F + 0.06, F + 0.62, cz - 1.175, cz + 0.975, p["bed"].uv(), "SEWU", U=p["bedtop"].uv())
    block(k, cx - 1.0, cx + 1.0, F + 0.12, F + 1.44, cz - 1.29, cz - 1.15, oak)
    for dx in (-1.35, 1.35):
        block(k, cx + dx - 0.28, cx + dx + 0.28, F + 0.03, F + 0.61, cz - 1.14, cz - 0.66, oak, S=p["drawers"].uv(0, 0, 0.75, 0.88))
    block(k, cx - 2.38, cx - 1.82, F + 0.02, F + 0.90, cz + 0.575, cz + 2.125, oak, E=p["drawers"].uv())
    # dividers, the sales desk
    for cx in (-8.8, 8.8):
        k.south(cx - 3.2, cx + 3.2, FLOOR, 2.36, 1.39, p["screen"].r.uv())
        k.north(cx - 3.2, cx + 3.2, FLOOR, 2.36, 1.21, p["screen"].r.uv())
        block(k, cx - 3.2, cx + 3.2, FLOOR, 2.36, 1.21, 1.39, p["cedar"].uv(), "EWU")
    block(k, -1.70, 1.70, F, F + 0.88, -4.76, -4.04, oak, "NSEW", S=p["credenza"].uv())
    block(k, -1.76, 1.76, F + 0.88, F + 0.94, -4.81, -3.99, p["stone"].uv(), "NSEWU", U=p["desk"].uv())


def inside(k, p):
    k.start_inside()
    k.up(-IX, IX, IN, VI, FLOOR + 0.015, p["floor"].uv(), us=(0.33, 0.67), vs=(0.33, 0.67))
    k.up(-CHEEK, CHEEK, VI, VI + 0.01, FLOOR + 0.015, p["concrete"].uv())
    k.down(-IX, IX, IN, VI, CEIL - 0.01, p["ceiling"].uv(), us=(0.33, 0.67))
    k.down(-IX, -3.2, VI, IS, CEIL - 0.01, p["plaster"].uv())
    k.down(3.2, IX, VI, IS, CEIL - 0.01, p["plaster"].uv())
    k.up(-IX, -3.2, VI, IS, FLOOR + 0.015, p["concrete"].uv())
    k.up(3.2, IX, VI, IS, FLOOR + 0.015, p["concrete"].uv())
    p["inwest"].flat(k, -IX, IN, IS, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IS, FLOOR, CEIL)
    p["infront"].holed(k, IS, [(0.0, 6.4, FLOOR, CEIL)])
    p["invest"].holed(k, VI, [DOORS])
    for x, way in ((-3.2, "west"), (3.2, "east")):                       # the porch's cheeks, from the showroom
        getattr(k, way)(VI, IS, FLOOR, CEIL, x, p["plaster"].uv())
    p["inback"].holed(k, IN, [STAFF, BAY])
    # the stock room
    p["stock"].holed(k, -5.49, [PASS])
    p["inback"].holed(k, -5.71, [PASS], a=1.71, b=IX)
    plaster = p["plaster"].uv()
    k.west(IN, -5.49, FLOOR, CEIL, 1.49, plaster)
    k.east(IN, -5.71, FLOOR, CEIL, 1.71, plaster)
    oh.jambs(k, p["cedar"].uv(), "south", 2.90, 5.50, FLOOR, 2.46, -5.49, 0.22)
    lamp = p["lamp"].uv()
    for x in (-8.8, 0.0, 8.8):
        for z in (5.2, -1.5):
            k.down(x - 1.7, x + 1.7, z - 0.25, z + 0.25, CEIL - 0.04, lamp)
    block(k, BAY[0] - 1.6, BAY[0] + 1.6, FLOOR + 2.67, FLOOR + 3.01, IN + 0.03, IN + 0.29, p["door"].uv(), "SEWD")
    door = p["door"]
    for x in (-1.14, 1.14):
        oh.leaf(k, door, "z", x, 7.50, 8.50, FLOOR + 0.02, 2.52, 0.03, 7.50)
    oh.leaf(k, door, "z", -9.14, IN + 0.02, IN + 0.98, FLOOR + 0.01, 2.24, 0.03, IN + 0.98)
    sets(k, p)


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    if not far:
        mat_, soffit = p["mat"], p["soffit"]
        p["entry"].holed(k, VZ, [DOORS])
        k.east(VZ, S, FLOOR, CEIL, -CHEEK, p["cheek"].uv())
        k.west(VZ, S, FLOOR, CEIL, CHEEK, p["cheek"].uv())
        k.down(-CHEEK, CHEEK, VZ, S, CEIL - 0.2, soffit.uv())
        k.north(-CHEEK, CHEEK, CEIL - 0.2, CEIL, S, p["cedar"].uv())
        k.up(-CHEEK, CHEEK, VZ, S, FLOOR + 0.012, mat_.uv())
        stone = p["stone"].uv()
        oh.jambs(k, stone, "south", -1.2, 1.2, FLOOR, 2.61, VZ, T)
        oh.jambs(k, stone, "north", STAFF[0] - 0.7, STAFF[0] + 0.7, FLOOR, 2.31, N, T)
        oh.jambs(k, p["steel"].uv(), "north", BAY[0] - 1.6, BAY[0] + 1.6, FLOOR, 3.06, N, T)
        inside(k, p)
    else:
        k.south(-7.7, 7.7, CREST, CREST + 0.16, S + 0.02, p["stone"].uv())
    oh.bake(k, strength=0.25 if far else 0.55, inset=1.5 if far else 0.8, inside=None if far else inside_light(IX, IN, IS, CEIL))
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_furniture_store", {"": STYLE}, paint, model, "The painted furniture store.")
