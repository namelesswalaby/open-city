"""The painted grocery: today's `kit_grocery` (34 x 30 m, canopy over the walk, front parapet to 6.55 m) drawn the painted
way. The neighbourhood's supermarket: fruit stacked in the windows, the week's prices pasted on the glass, pallets and a
baler out by the dock.

Same doors (two in front, one behind, the back room's), aisles, checkouts, coolers and solid shape as today's model, which
is not changed. Brick, stripes, windows, the blank sign band, the shut dock door and everything stacked out back are
paint. It has a far copy, <name>_far.

Run with:  python3 art/build.py kit_grocery_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import kit_furniture_store_painted as fs
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

np = op.np
DARK, card = fs.DARK, fs.card

X, N, F, S, T = 17.0, -15.0, 13.0, 15.0, 0.34
BOT, FLOOR, CEIL, ROOF, PAR, TOP = -0.45, 0.08, 4.54, 4.97, 5.55, 6.55
IX, IN, IF = X - T, N + T, F - T
DOORS = tuple((x, 2.60, FLOOR, 2.59) for x in (-8.50, 8.50))
GLASS = ((-15.80, -9.80), (-7.20, 7.20), (9.80, 15.80))
REAR, STOCK = (-8.00, 2.20, FLOOR, 2.58), (-8.00, 2.40, FLOOR, 2.58)
COLUMNS = (-16.60, -11.40, -5.60, 0.0, 5.60, 11.40, 16.60)
CHECKS = (-11.0, -3.80, 3.80, 11.0)
AISLES = (-11.0, -5.50, 0.0, 5.50, 11.0)
GOODS = ("#a33c32", "#365c7d", "#c99636", "#3f7848", "#e6e2d6")

STYLE = dict(seed=9141, trim="#b2b8bd", brick="#b08963", block="#c9c3b6", green="#245940", amber="#cf8b2c", frame="#aab1b6")


# ------------------------------------------------------------------ what is sold
def fruit(q, x0, x1, y, colour, rows=4, r=0.11):
    """A heap on a slant of crate."""
    q.fill("#8a6a44", q.box(x0, y, x1, y + 0.22))
    q.shade(q.box(x0, y + 0.09, x1, y + 0.12), NIGHT, 0.5)
    for row in range(rows):
        x = x0 + r + row * r * 0.9
        while x < x1 - r - row * r * 0.9 + 0.01:
            v = y + 0.22 + r * 0.7 + row * r * 1.45
            q.fill(colour, q.oval(x, v, r, r))
            q.light(q.oval(x - r * 0.3, v + r * 0.3, r * 0.3, r * 0.3), "#ffffff", 0.45)
            x += r * 1.9


def cans(q, x0, x1, y, seed=0):
    x, i = x0, seed
    while x < x1 - 0.18:
        c = GOODS[i % len(GOODS)]
        high = 0.24 + 0.08 * ((i * 3) % 3)
        q.fill(c, q.box(x, y, x + 0.19, y + high))
        q.fill("#f3ecd6", q.box(x, y + high * 0.3, x + 0.19, y + high * 0.65), 0.75)
        x += 0.23
        i += 1


def window(k):
    def show(q, x0, y0, x1, y1):
        q.fill("#ece6d4", q.box(x0, y0 + 1.25, x1, y1), 0.45)
        if k == 1:
            for i, c in enumerate(("#c0392b", "#e08a1e", "#7da03c", "#e8c53a", "#8c2f4a", "#d8482f")):
                x = x0 + 0.5 + i * (x1 - x0 - 1.0) / 6
                fruit(q, x, x + (x1 - x0 - 1.0) / 6 - 0.35, y0, c)
            pane = (q.mw - 0.16) / 6                                      # one card to a light, clear of the bars
            for i, text in ((0, "PEACHES/2 FOR 1"), (2, "SWEET CORN"), (3, "EGGS 1.19"), (5, "BREAD/3 FOR 2")):
                card(q, text, 0.08 + pane * (i + 0.5), y0 + 1.82, pane - 0.3, 0.72, "#f3ecd6" if i in (0, 3) else "#e8c53a", "#8c2f26")
        else:
            for row, y in enumerate((y0 + 0.05, y0 + 0.62, y0 + 1.19)):
                q.fill("#8a8478", q.box(x0 + 0.2, y - 0.05, x1 - 0.2, y))
                cans(q, x0 + 0.3, x1 - 0.3, y, row * 3 + k)
            card(q, "WE DELIVER" if k else "FRESH MEAT/CUT DAILY", 0.08 + (q.mw - 0.16) * (0.75 if k else 0.25), y0 + 1.85, 2.5, 0.68, "#c0432c", "#fff0d0")
    return show


# ------------------------------------------------------------------ outside
def front(w):
    r = w.r
    op.brick(r, STYLE["brick"])
    w.band(4.04, 4.32, STYLE["green"])
    w.band(5.96, 6.08, STYLE["amber"])
    w.band(6.08, 6.36, STYLE["green"])
    w.band(TOP - 0.02, TOP + 0.16, "#b2b8bd")
    q = w.cut(-14.6, 14.6, 4.46, 5.90, "sign band")                    # blank: the store's name goes on it
    q.fill(STYLE["green"])
    q.fill("#f4efe2", q.box(0.12, 0.12, q.mw - 0.12, q.mh - 0.12))
    q.mottle(2.0, 0.6, 0.05)
    for x in (1.4, 8.3, 15.0, 21.9, 27.4):
        q.drip(x, q.mh - 0.12, 0.85, 0.12, STAIN, 0.28)
    for k, (a, b) in enumerate(GLASS):
        fs.showwindow(w, a, b, 0.84, 3.44, "show window %d" % (k + 1), STYLE["frame"], max(2, int((b - a) / 2.4)), window(k), warm=0.55, back="#8a8a72")
        r.shade(w.box(a - 0.1, b + 0.1, FLOOR, 0.70) * r.noise(0.6, 0.3), STAIN, 0.35)
        w.band(0.72, 0.84, "#c9ccd0", a - 0.1, b + 0.1)
    for i, door in enumerate(DOORS):
        x = door[0]
        w.doorway(x, door[1], door[2], door[3], STYLE, "front doorway %d" % (i + 1), hall="#7a7a62")
        q = w.cut(x - 1.30, x + 1.30, 2.60, 3.47, "transom %d" % (i + 1))
        q.fill(STYLE["frame"])
        op.pane(q, 0.08, 0.14, 2.52, 0.80, warm=0.7)
        q.letters("IN" if not i else "OUT", 1.30, 0.34, 0.3, "#f6f6ee", thick=0.22, thin=0.15, serif=False, shade="#1d1a18")
    r.shade(w.box(-X, X, 2.6, 3.56) * oh.ramp(r.Y, 2.6 - BOT, 3.56 - BOT), SOOT, 0.5)
    fs.footing(w, -X, X, BOT, FLOOR)
    for x in (-15.0, -4.0, 6.0, 13.5):
        r.drip(w.x(x), TOP - 0.02 - BOT, r.rng.uniform(0.5, 1.0), 0.14, STAIN, 0.3)


def side(w, east):
    r = w.r
    op.brick(r, STYLE["block"], course=0.26, length=0.64, lively=0.25)
    m = w.box(N, F, BOT, 1.36)
    r.fill(STYLE["brick"], m)
    r.shade(m * ((((r.Y + w.y0) / 0.1) % 1 < 0.18) | (((r.X + 0.16 * (((r.Y + w.y0) / 0.1).astype(int) % 2)) / 0.32) % 1 < 0.05)), SOOT, 0.45)
    w.band(1.36, 1.44, "#d8d2c4")
    w.band(PAR - 0.08, PAR + 0.14, "#b2b8bd")
    fs.footing(w, N, F, BOT, FLOOR)
    y = lambda v: v - BOT
    if east:                                                              # the painted produce, sun-faded
        x = w.x(1.0)
        r.fill("#e9dfc4", r.box(x - 6.5, y(2.0), x + 6.5, y(4.5)), 0.93)
        r.raised(x - 6.5, y(2.0), x + 6.5, y(4.5), 0.1)
        r.letters("FRESH PRODUCE", x - 0.9, y(3.15), 0.82, STYLE["green"], thick=0.22, thin=0.14, serif=False)
        r.letters("EVERY MORNING", x - 0.9, y(2.35), 0.48, STYLE["amber"], thick=0.22, thin=0.14, serif=False)
        for dx, dy, c in ((5.1, 3.0, "#c0392b"), (5.75, 2.8, "#e08a1e"), (5.4, 2.45, "#7da03c")):
            r.fill(c, r.oval(x + dx, y(dy), 0.42, 0.4))
        r.fill(STYLE["block"], oh.ramp(r.noise(0.2, 0.18), 0.66, 0.84) * w.box(-6, 8, 2.0, 4.6), 0.6)
    else:
        fs.meters(w, -9.0, BOT, 2)
        for a in (-3.0, 1.2):                                             # condensers
            x = w.x(a)
            r.shade(r.box(x - 0.8, y(FLOOR), x + 1.0, y(1.2)), NIGHT, 0.4)
            r.fill("#c9ccc8", r.box(x - 0.9, y(FLOOR), x + 0.85, y(1.32)))
            for i in range(10):
                r.fill("#565d60", r.box(x - 0.78, y(0.2 + i * 0.105), x + 0.73, y(0.25 + i * 0.105)))
            w.pipe(a + 0.6, 1.3, 4.6, "#c9ccc8", 0.07)
    w.pipe(-14.6, 0.1, PAR - 0.2, "#b2b8bd", 0.14)
    w.pipe(11.8 if east else -11.8, 0.1, PAR - 0.2, "#b2b8bd", 0.14)
    for z in (-11.0, -6.5, -2.0, 4.0, 9.0):
        r.drip(w.x(z), y(PAR - 0.1), r.rng.uniform(0.9, 2.2), 0.2, STAIN, 0.35)


def rear(w):
    r = w.r
    op.brick(r, STYLE["block"], course=0.26, length=0.64, lively=0.25)
    w.band(PAR - 0.08, PAR + 0.14, "#b2b8bd")
    fs.footing(w, -X, X, BOT, FLOOR)
    y = lambda v: v - BOT
    w.doorway(REAR[0], REAR[1], REAR[2], REAR[3], STYLE, "rear doorway", hall="#5a6064")
    card(r, "DELIVERIES", w.x(-8.0), y(3.15), 1.8, 0.4, "#e9e2cc", "#2b2825", tape=False)
    q = w.cut(5.75, 9.25, FLOOR, 3.95, "dock door")
    q.fill("#4a5258")
    m = q.box(0.15, 0.57, 3.35, 3.67)
    q.fill("#858d91", m)
    q.shade(m * ((q.Y / 0.31) % 1 < 0.14), NIGHT, 0.6)
    q.light(m * ((q.Y / 0.31) % 1 > 0.85), "#ffffff", 0.2)
    q.fill("#2a2624", q.box(0.15, 0, 3.35, 0.57))
    q.fill("#cf8b2c", q.box(0.15, 0.45, 3.35, 0.57) * ((q.X + q.Y) / 0.3 % 1 < 0.5))
    q.letters("DOCK 1", 1.75, 2.45, 0.34, "#e9ebe6", thick=0.22, thin=0.15, serif=False)
    q.shade(m * q.noise(0.7, 0.4) * (1 - oh.ramp(q.Y, 0.6, 1.8)), STAIN, 0.6)
    # pallets of crates, the bale of cardboard, the bins
    for a, n in ((2.6, 4), (1.0, 3), (-0.6, 5)):
        x = w.x(a)
        r.fill("#7a5a34", r.box(x - 0.7, y(FLOOR), x + 0.7, y(0.24)))
        for i in range(n):
            for k in range(2):
                b = y(0.24 + i * 0.3)
                c = GOODS[(i + k + n) % 4]
                r.fill(c, r.box(x - 0.68 + k * 0.7, b, x - 0.04 + k * 0.7, b + 0.27))
                for j in range(4):
                    r.shade(r.box(x - 0.6 + k * 0.7 + j * 0.14, b + 0.05, x - 0.52 + k * 0.7 + j * 0.14, b + 0.18), NIGHT, 0.6)
    x = w.x(12.6)
    for i in range(3):
        b = y(FLOOR + i * 0.55)
        r.fill("#b08b5a", r.box(x - 0.9 + 0.08 * i, b, x + 0.9 - 0.05 * i, b + 0.52))
        r.shade(r.box(x - 0.9, b, x + 0.9, b + 0.52) * ((r.Y / 0.08) % 1 < 0.3), SOOT, 0.45)
        for dx in (-0.45, 0.45):
            r.fill("#3a3a36", r.box(x + dx - 0.02, b, x + dx + 0.02, b + 0.52))
    for a, c in ((-12.3, "#3d5a44"), (-15.0, "#3f4a68")):
        x = w.x(a)
        r.shade(r.box(x - 1.0, y(FLOOR), x + 1.25, y(1.55)), NIGHT, 0.45)
        r.fill(c, r.box(x - 1.1, y(0.22), x + 1.05, y(1.65)))
        r.fill("#2a2e30", r.box(x - 1.2, y(1.6), x + 1.15, y(1.82)))
        for dx in (-0.65, 0.3):
            r.raised(x + dx - 0.25, y(0.45), x + dx + 0.45, y(1.4), 0.05)
        r.shade(r.box(x - 1.1, y(0.22), x + 1.05, y(1.65)) * r.noise(0.3, 0.3), RUST, 0.6)
        for dx in (-0.85, 0.8):
            r.fill(DARK, r.oval(x + dx, y(0.18), 0.15, 0.15))
    fs.meters(w, -4.6, BOT, 2)
    oh.lantern(w, -6.2, 2.7)
    oh.lantern(w, 10.2, 3.2)
    for a in (-16.6, -10.2, 4.4, 16.6):
        w.pipe(a, 0.1, PAR - 0.2, "#8f938f", 0.14)
    for a in (-13.0, -7.0, -2.0, 3.0, 11.0, 14.6):
        r.drip(w.x(a), y(PAR - 0.1), r.rng.uniform(0.9, 2.6), 0.22, STAIN, 0.4)
    r.shade((1 - oh.ramp(r.Y, 0.5, 2.2)) * (0.3 + 0.7 * r.noise(0.9, 0.5)), STAIN, 0.45)


# ------------------------------------------------------------------ indoors
def store_wall(w):
    r = w.r
    r.fill("#efeae0")
    r.mottle(2.5, 1.5, 0.05)
    w.band(FLOOR, 0.3, STYLE["green"])
    w.band(3.55, 3.85, STYLE["green"])
    w.band(3.85, 3.95, STYLE["amber"])
    r.shade(oh.ramp(r.Y, r.mh - 0.6, r.mh), STAIN, 0.25)


def shelving(w, a0, a1, rows=(0.45, 1.15, 1.85, 2.55)):
    b0, b1 = w.span(a0, a1)
    fs.shelves(w.r, b0, b1, rows, GOODS, "#8a8478")


def aisle_names(w, places, names, y=3.02):
    for a, text in zip(places, names):
        card(w.r, text, w.x(a), y, 2.4, 0.42, "#245940", "#f4efe2", tape=False)


def indoors(s, p):
    for way, name, east in (("east", "inwest", False), ("west", "ineast", True)):
        w = p[name] = Wall(s, way, IN, IF, FLOOR, CEIL, 448, "east wall indoors" if east else "west wall indoors")
        store_wall(w)
        if east:
            a, b = w.span(-7.0, 9.0)                                     # greens over the produce tables
            w.r.fill("#2f4a34", w.r.box(a, 1.1, b, 2.6))
            x, i = a + 0.3, 0
            while x < b - 0.3:
                for v in (1.45, 2.05):
                    w.r.fill(("#7da03c", "#c0392b", "#e08a1e", "#5d8a45", "#8c2f4a")[(i + int(v * 2)) % 5], w.r.oval(x, v, 0.28, 0.22))
                x += 0.55
                i += 1
            aisle_names(w, (1.0,), ("PRODUCE",))
        else:
            for a in (-9.6, -2.6, 4.4):
                shelving(w, a, a + 6.4)
            aisle_names(w, (1.0,), ("BAKERY",), 3.25)
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 640, "front wall indoors")
    store_wall(w)
    for k, (a, b) in enumerate(GLASS):
        fs.daywindow(w, a, b, 0.84, 3.44, "front window indoors %d" % (k + 1), STYLE["frame"], max(2, int((b - a) / 2.4)))
    for i, door in enumerate(DOORS):
        fs.daywindow(w, door[0] - 1.3, door[0] + 1.3, 2.74, 3.43, "transom indoors %d" % (i + 1), STYLE["frame"], 2)
        card(w.r, "EXIT", w.x(door[0]), 4.1, 0.9, 0.32, "#3f7a55", "#f3f6ee", tape=False)
    w = p["partition"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 640, "back room wall from the floor")
    store_wall(w)
    card(w.r, "STAFF ONLY", w.x(-8.0), 2.95, 1.6, 0.36, tape=False)
    aisle_names(w, (-13.4, -3.0, 3.5, 10.0), ("FROZEN", "DAIRY", "MEAT", "DELI"), 3.05)
    w = p["stock"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 448, "back room wall from the stock room")
    store_wall(w)
    for a in (-15.5, -5.5, 1.5, 8.5):
        shelving(w, a, a + 6.0)
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 448, "back wall indoors")
    store_wall(w)
    for a in (-15.8, -5.8, 0.8, 9.8):
        shelving(w, a, a + 5.6)
    r = p["floor"] = s.place(448, 366, 2 * IX, IF - IN, name="shop floor")        # y runs from the front to the back
    r.fill("#e3dfd4")
    r.shade(((r.X / 0.6) % 1 < 0.045) | ((r.Y / 0.6) % 1 < 0.045), "#8a8880", 0.45)
    r.mottle(1.0, 1.0, 0.09)
    r.shade(r.noise(3.0, 3.0) ** 2, STAIN, 0.3)
    for z in (6.80, -7.80):
        r.fill("#c8c2b3", r.box(0.45, IF - z - 0.3, r.mw - 0.45, IF - z + 0.3))
    for x in (-8.5, 8.5):
        r.shade(r.oval(x + IX, 0.6, 1.6, 2.0, 0.8), STAIN, 0.45)
    for x in AISLES:
        r.shade(r.box(x + IX - 0.75, IF - 5.6, x + IX + 0.75, IF + 6.6, 0.15), NIGHT, 0.2)
    r.fill("#8c949a", r.box(0, IF + 10.3, r.mw, r.mh), 0.7)
    r = p["ceiling"] = s.place(128, 105, 2 * IX, IF - IN, name="ceiling")
    r.fill("#ece8dc")
    r.shade(((r.X / 1.2) % 1 < 0.09) | ((r.Y / 1.2) % 1 < 0.09), "#8a8878", 0.45)
    for x in np.arange(4.0, r.mw - 2, 6.3):
        for y in np.arange(1.5, r.mh - 2, 3.2):
            r.fill("#ffffff", r.box(x, y, x + 0.5, y + 2.0))


def fixtures(s, p):
    for n in (0, 1):
        r = p["aisle%d" % n] = s.place(384, 66, 12.2, 2.1, name="aisle shelves %d" % (n + 1))
        r.fill("#d4cfc4")
        for row, v in enumerate((0.16, 0.66, 1.16, 1.66)):
            x, i = 0.1, row * 5 + n * 3
            while x < 11.9:
                run = 3 + (i % 3)
                c = GOODS[(i + row) % len(GOODS)]
                high = (0.26, 0.34, 0.40)[(i * 2 + n) % 3]
                for k in range(run):
                    if x > 11.85:
                        break
                    r.fill(c, r.box(x, v, x + 0.21, v + high))
                    r.fill("#f3ecd6" if c != "#e6e2d6" else "#a33c32", r.box(x, v + high * 0.35, x + 0.21, v + high * 0.62), 0.8)
                    x += 0.25
                x += 0.06
                i += 1
            r.fill("#8a8478", r.box(0, v - 0.06, r.mw, v))
            r.fill("#f3ecd6", r.box(0, v - 0.05, r.mw, v - 0.015) * ((r.X / 0.7) % 1 < 0.25))
    r = p["aisleend"] = s.place(36, 66, 1.16, 2.1, name="aisle end")
    r.fill("#d4cfc4")
    cans(r, 0.08, 1.1, 0.2, 1)
    cans(r, 0.08, 1.1, 0.68, 3)
    card(r, "2 FOR 1", 0.58, 1.55, 1.0, 0.45, "#e8c53a", "#8c2f26", tape=False)
    r = p["aisletop"] = s.place(16, 160, 1.16, 12.2, name="aisle top")
    r.fill("#c6c1b4")
    for i in range(18):
        r.fill("#b08b5a", r.box(0.2, 0.2 + i * 0.67, 0.95, 0.7 + i * 0.67), 0.9 if i % 3 else 0.0)
    r = p["checkf"] = s.place(96, 30, 3.2, 0.96, name="checkout side")
    r.fill("#3b454a")
    r.fill("#b2b8bd", r.box(0, 0.86, r.mw, 0.92))
    r.fill(STYLE["green"], r.box(0, 0.5, r.mw, 0.68))
    r.raised(0.15, 0.14, 3.05, 0.44, 0.04, sunk=True)
    r = p["checkt"] = s.place(32, 96, 1.05, 3.2, name="checkout top")    # y runs from the front to the back
    r.fill("#aab1b6")
    r.fill("#1b1d1f", r.box(0.18, 0.2, 0.86, 3.0))
    r.shade(r.box(0.18, 0.2, 0.86, 3.0) * ((r.Y / 0.14) % 1 < 0.12), "#565c60", 0.7)
    for x, y, c in ((0.3, 1.9, "#a33c32"), (0.55, 2.3, "#c99636"), (0.35, 2.55, "#e6e2d6")):
        r.fill(c, r.box(x, y, x + 0.24, y + 0.2))
    r = p["till"] = s.place(20, 16, 0.42, 0.36, name="till")
    r.fill("#b2b8bd")
    r.fill("#26332e", r.box(0.06, 0.16, 0.36, 0.31))
    r.fill("#9fe0a0", r.box(0.1, 0.2, 0.28, 0.25))
    r = p["binf"] = s.place(96, 28, 3.6, 0.96, name="produce table side")
    r.fill("#8a6849")
    r.shade(((r.Y / 0.19) % 1 < 0.1) | ((r.X / 0.9) % 1 < 0.04), NIGHT, 0.5)
    card(r, "PICK YOUR OWN", 1.8, 0.55, 1.7, 0.36, tape=False)
    r = p["bint"] = s.place(44, 104, 1.5, 3.6, name="produce heaps")
    r.fill("#5a4430")
    for k, c in enumerate(("#c0392b", "#e08a1e", "#7da03c", "#e8c53a")):
        for i in range(6):
            for j in range(5):
                x, y = 0.18 + i * 0.23 + 0.05 * (j % 2), 0.16 + k * 0.9 + j * 0.15
                r.fill(c, r.oval(x, y, 0.11, 0.1))
                r.light(r.oval(x - 0.03, y + 0.03, 0.035, 0.035), "#ffffff", 0.4)
    r = p["cooler"] = s.place(384, 46, 19.6, 2.3, name="cold cases")
    r.fill("#d8e2e6")
    r.fill("#233540", r.box(0.15, 0.45, r.mw - 0.15, 1.95))
    for row, v in enumerate((0.55, 1.05, 1.5)):
        x, i = 0.3, row
        while x < r.mw - 0.5:
            r.fill(GOODS[(i * 3 + row) % len(GOODS)], r.box(x, v, x + 0.26, v + 0.3))
            r.fill("#f8f8f0", r.box(x, v + 0.1, x + 0.26, v + 0.2), 0.7)
            x += 0.33
            i += 1
        r.fill("#c9d4d8", r.box(0.15, v - 0.07, r.mw - 0.15, v - 0.02))
    for x in np.arange(0.15, r.mw, 1.6):
        r.fill("#c9d4d8", r.box(x, 0.45, x + 0.09, 1.95))
        r.light(r.line(x + 0.35, 0.7, x + 0.8, 1.8, 0.16), "#dff0f0", 0.3)
    r.fill("#f5fbff", r.box(0.15, 1.95, r.mw - 0.15, 2.05))
    r.fill("#8a949a", r.box(0, 0, r.mw, 0.3))
    r.shade((r.X / 0.12) % 1 < 0.3, SOOT, 0.25)
    r = p["unit"] = s.place(64, 26, 2.6, 1.05, name="roof unit side")
    r.fill("#858d91")
    for i in range(7):
        r.fill("#33383b", r.box(0.2, 0.14 + i * 0.11, 1.5, 0.19 + i * 0.11))
    r.fill("#33383b", r.oval(2.1, 0.52, 0.34, 0.34))
    r.fill("#9aa2a7", r.oval(2.1, 0.52, 0.08, 0.08))
    r = p["unittop"] = s.place(52, 44, 2.6, 2.2, name="roof unit top")
    r.fill("#858d91")
    r.fill("#1b1d1f", r.box(0.35, 0.35, 2.25, 1.85))
    for dx in (0.85, 1.75):
        r.fill("#565c60", r.oval(dx, 1.1, 0.4, 0.4))
    r = p["leaf"] = s.place(26, 64, 0.96, 2.44, name="shop door leaf")
    r.fill("#3d464b")
    op.pane(r, 0.09, 0.2, 0.87, 2.34, warm=0.4, lights=False)
    r.fill("#b2b8bd", r.box(0.09, 1.05, 0.87, 1.13))
    r = p["backdoor"] = s.place(24, 60, 0.96, 2.44, name="rear door leaf")
    r.fill("#525b63")
    r.raised(0.1, 0.1, 0.86, 1.1, 0.04, sunk=True)
    op.pane(r, 0.24, 1.5, 0.72, 2.1, lights=False)
    r = p["canopy"] = s.place(640, 10, 2 * X, 0.36, name="canopy edge")
    r.fill(STYLE["green"])
    r.fill(STYLE["amber"], r.box(0, 0, r.mw, 0.09))
    r.light(r.box(0, 0.31, r.mw, 0.36), "#ffffff", 0.35)
    r.shade((r.X / 2.4) % 1 < 0.012, NIGHT, 0.5)
    r.shade(r.noise(1.5, 0.3) ** 2, STAIN, 0.3)
    r = p["soffit"] = s.place(256, 16, 2 * X, S - F, name="under the canopy")
    r.fill("#d4cfc0")
    r.shade((r.X / 1.2) % 1 < 0.05, SOOT, 0.4)
    for x in (8.5, 25.5):
        r.fill("#fff6e0", r.box(x - 1.5, 0.75, x + 1.5, 1.25))
    r = p["apron"] = s.place(256, 16, 2 * X, S - F, name="front walk")
    r.fill("#95938b")
    r.mottle(0.8, 0.6, 0.12)
    r.shade((r.X / 1.7) % 1 < 0.025, SOOT, 0.5)
    for x in (8.5, 25.5):
        r.fill("#3f3a32", r.box(x - 1.2, 0.2, x + 1.2, 1.1))
        r.shade(r.oval(x, 0.3, 2.0, 0.9, 0.8), STAIN, 0.35)
    p.update(oh.swatches(s, dict(brick=STYLE["brick"], shelf="#d4cfc4", steel="#858d91", alu="#b2b8bd", amber=STYLE["amber"],
                                 lamp="#fffbe8", concrete="#95938b", plaster="#efeae0", door="#3d464b", green=STYLE["green"])))


def paint(st, png):
    s = Sheet(1024, 1728, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -X, X, BOT, TOP + 0.16, 1008, "front")
    front(p["front"])
    p["back"] = Wall(s, "north", -X, X, BOT, PAR + 0.14, 896, "back")
    rear(p["back"])
    for way in ("east", "west"):
        p[way] = Wall(s, way, N, F, BOT, PAR + 0.14, 640, way + " side")
        side(p[way], way == "east")
    p["roof"] = fs.roofpaint(s, 2 * IX, IF - IN, 256, 6)
    p["parapet"] = fs.parapet_paint(s, 2 * IX, PAR - ROOF)
    r = p["behind"] = s.place(384, 24, 2 * X, TOP - ROOF, name="back of the front parapet")
    op.brick(r, "#9a7656")
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.7), SOOT, 0.5)
    for x in np.arange(2.0, r.mw - 1, 4.2):
        r.fill("#5a5e62", r.line(x, 0.0, x + 0.9, r.mh - 0.3, 0.14))
    indoors(s, p)
    fixtures(s, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shell(k, p, far):
    p["front"].holed(k, F, () if far else list(DOORS), top=TOP)
    p["back"].holed(k, N, () if far else [REAR], top=PAR)
    p["east"].flat(k, X, N, F, BOT, PAR)
    p["west"].flat(k, -X, N, F, BOT, PAR)
    par, alu = p["parapet"], p["alu"].uv()
    k.up(-IX, IX, IN, IF, ROOF, p["roof"].uv())
    k.up(-X, -IX, N, F - T, PAR, alu)
    k.up(IX, X, N, F - T, PAR, alu)
    k.up(-IX, IX, N, IN, PAR, alu)
    k.up(-X, X, IF, F, TOP, alu)
    k.south(-IX, IX, ROOF, PAR, IN, par.uv())
    k.east(IN, IF, ROOF, PAR, -IX, par.uv())
    k.west(IN, IF, ROOF, PAR, IX, par.uv())
    k.north(-X, X, ROOF, TOP, IF, p["behind"].uv())
    for x, way in ((X, "east"), (-X, "west")):                          # the ends of the front parapet, above the sides
        getattr(k, way)(IF, F, PAR, TOP, x, p["brick"].uv())
    can = p["canopy"]
    end = can.uv(0, 0, S - F, 0.36)
    k.box(-X, X, 3.56, 3.92, F, S, can.uv(), "SEWUD", uvs={"E": end, "W": end, "U": p["concrete"].uv(), "D": p["soffit"].uv()})
    for x in COLUMNS:
        k.box(x - 0.11, x + 0.11, FLOOR, 3.56, S - 0.35, S - 0.13, p["brick"].uv(), "S" if far else "NSEW")
    unit, top = p["unit"], p["unittop"].uv()
    for x, z in ((-9.5, -3.5), (0.0, -5.5), (9.5, -3.5)):
        end = unit.uv(0, 0, 2.2, 1.05)
        k.box(x - 1.3, x + 1.3, ROOF, ROOF + 1.07, z - 1.1, z + 1.1, unit.uv(), "SN" if far else "NSEWU", uvs={"E": end, "W": end, "U": top})


def fittings(k, p):
    shelf, alu = p["shelf"].uv(), p["alu"].uv()
    f = p["checkf"]
    for x in CHECKS:
        k.box(x - 0.525, x + 0.525, FLOOR, FLOOR + 0.97, 7.8, 11.0, f.uv(), "NSEWU",
              uvs={"N": f.uv(0, 0, 1.05, 0.96), "S": f.uv(0, 0, 1.05, 0.96), "U": p["checkt"].uv()})
        k.box(x + 0.01, x + 0.43, FLOOR + 0.97, FLOOR + 1.34, 10.10, 10.50, p["till"].uv(), "NSEWU", uvs={"U": alu})
    end = p["aisleend"].uv()
    for i, x in enumerate(AISLES):
        k.box(x - 0.58, x + 0.58, FLOOR, FLOOR + 2.10, -6.60, 5.60, p["aisle%d" % (i % 2)].uv(), "NSEWU",
              uvs={"N": end, "S": end, "U": p["aisletop"].uv()})
    b = p["binf"]
    for z in (-3.0, 2.0):
        k.box(14.15, 15.65, FLOOR, FLOOR + 1.12, z - 1.8, z + 1.8, b.uv(), "NSEWU",
              uvs={"N": b.uv(0, 0, 1.5, 0.96), "S": b.uv(0, 0, 1.5, 0.96), "U": p["bint"].uv()})
    c = p["cooler"]
    side_ = c.uv(0, 0, 1.05, 2.3)
    k.box(-4.60, 15.00, FLOOR, FLOOR + 2.30, -10.075, -9.0, c.uv(), "SEWU", uvs={"E": side_, "W": side_, "U": p["steel"].uv()})
    k.box(-16.30, -10.50, FLOOR, FLOOR + 2.30, -10.075, -9.0, c.uv(0, 0, 5.8, 2.3), "SEWU", uvs={"E": side_, "W": side_, "U": p["steel"].uv()})


def inside(k, p):
    k.start_inside()
    k.up(-IX, IX, IN, IF, FLOOR + 0.012, p["floor"].uv(), us=(0.25, 0.5, 0.75), vs=(0.33, 0.67))
    for x, z0, z1 in ((-8.5, IF, F), (8.5, IF, F), (-8.0, N, IN)):
        k.up(x - 1.3, x + 1.3, z0, z1, FLOOR + 0.012, p["concrete"].uv())
    k.down(-IX, IX, IN, IF, CEIL, p["ceiling"].uv(), us=(0.25, 0.5, 0.75), vs=(0.33, 0.67))
    p["inwest"].flat(k, -IX, IN, IF, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IF, FLOOR, CEIL)
    p["infront"].holed(k, IF, list(DOORS))
    p["inback"].holed(k, IN, [REAR])
    p["partition"].holed(k, -10.08, [STOCK])
    p["stock"].holed(k, -10.32, [STOCK])
    for x, _, _, _ in DOORS:
        for d in (-1.24, 1.24):
            oh.leaf(k, p["leaf"], "z", x + d, 11.94, 12.90, FLOOR + 0.02, 2.54, 0.03, 11.94)
    for x in (-9.04, -6.96):
        oh.leaf(k, p["backdoor"], "z", x, -14.63, -13.65, FLOOR + 0.01, 2.52, 0.03, -13.65)
    fittings(k, p)


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    door = p["door"].uv()
    k.box(-9.4, -6.6, FLOOR + 2.58, FLOOR + 2.74, N - 1.0, N, door, "NEWUD" if not far else "NU")   # the hood over the delivery door
    for x in (5.75, 9.25):
        if not far:
            k.box(x - 0.12, x + 0.12, FLOOR, 1.23, N - 0.28, N - 0.04, p["amber"].uv(), "NEWU")
    if not far:
        edge = p["concrete"].uv()
        k.up(-X, X, F, S, FLOOR, p["apron"].uv(), us=(0.25, 0.5, 0.75))
        k.south(-X, X, BOT, FLOOR, S, edge)
        k.east(F, S, BOT, FLOOR, X, edge)
        k.west(F, S, BOT, FLOOR, -X, edge)
        alu = p["alu"].uv()
        for x, _, _, _ in DOORS:
            oh.jambs(k, alu, "south", x - 1.3, x + 1.3, FLOOR, 2.59, F, T)
        oh.jambs(k, alu, "north", -9.1, -6.9, FLOOR, 2.58, N, T)
        oh.jambs(k, p["door"].uv(), "south", -9.2, -6.8, FLOOR, 2.58, -10.08, 0.24)
        inside(k, p)
    else:
        k.south(-X, X, BOT, FLOOR, S, p["concrete"].uv())
        k.up(-X, X, F, S, FLOOR, p["apron"].uv())
    oh.bake(k, strength=0.25 if far else 0.55, inset=1.5 if far else 0.8, inside=None if far else fs.inside_light(IX, IN, IF, CEIL))
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_grocery", {"": STYLE}, paint, model, "The painted grocery.")
