"""The painted family restaurant: today's `kit_family_restaurant` (14 x 20 m, eaves 3.65 m, front gable to 6.05 m) drawn the
painted way. A sit-down place a family runs: green cafe curtains, plates of the day chalked and taped up, people in the
window seats, the pie counter at the back, grease drums and milk crates by the kitchen door.

Same doors (front pair and rear), windows, tables, chairs, host stand, counter and solid shape as today's model, which is
not changed. Brick, clapboard, the blank sign panel, windows and everything stacked out back are paint. It has a far
copy, <name>_far.

Run with:  python3 art/build.py kit_family_restaurant_painted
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

X, N, F, S, T = 7.0, -10.0, 8.2, 10.0, 0.28
BOT, FLOOR, EAVE, RIDGE, CEIL = -0.45, 0.08, 3.65, 6.05, 3.64
IX, IN, IF = X - T, N + T, F - T
FRONT_WIN, SIDE_Z = (-4.0, 4.0), (4.60, 1.20, -2.20)
SILL, HEAD = 0.85, 2.80
DOOR, REAR, STOCK = (0.0, 1.80, FLOOR, 2.43), (-4.40, 1.15, FLOOR, 2.23), (-4.40, 1.60, FLOOR, 2.38)
PASS = (1.40, 3.60, 1.10, 2.25)
POSTS = (-6.72, -2.35, 2.35, 6.72)
TABLES = tuple((x, z) for z in (4.50, 1.50, -1.50, -4.50) for x in (-4.75, 4.75))

STYLE = dict(seed=9131, trim="#f2eee4", green="#2b523e", brick="#9a503a", siding="#ebe4d4", timber="#543824", frame="#f2eee4")


def person(q, x, y, shirt, way=1):
    """Somebody at a table, seen from the side, y the table top."""
    q.fill(shirt, q.poly([(x - 0.22, y - 0.05), (x + 0.20, y - 0.05), (x + 0.13, y + 0.45), (x - 0.15, y + 0.45)]))
    q.fill("#c99a74", q.oval(x + 0.02 * way, y + 0.60, 0.13, 0.15))
    q.fill("#3c2616", q.oval(x - 0.03 * way, y + 0.67, 0.14, 0.10))
    q.fill(shirt, q.line(x, y + 0.26, x + 0.34 * way, y + 0.06, 0.09))


def dinerwindow(w, a0, a1, name, i, note=None, folk=()):
    """One wide dining window: the lamp-lit room, who is in, the half curtain on its rail, mullions."""
    def show(q, x0, y0, x1, y1):
        for k, fx in enumerate(folk):
            x = x0 + (x1 - x0) * fx
            person(q, x, y0 + 0.52, ("#56708c", "#8c3b34", "#c9a14e", "#4a6a4a")[(i + k) % 4], 1 if k == 0 else -1)
            q.fill("#7d5336", q.box(x - 0.4, y0 + 0.42, x + 0.75, y0 + 0.52))
            q.fill("#f3ecd6", q.oval(x + 0.42 * (1 if k == 0 else -1), y0 + 0.56, 0.14, 0.05))
        for k in range(max(1, int((x1 - x0) / 1.2))):
            x = x0 + (k + 0.5) * (x1 - x0) / max(1, int((x1 - x0) / 1.2))
            q.fill("#2a2624", q.box(x - 0.008, y1 - 0.30, x + 0.008, y1), 0.8)
            q.fill("#ffd98a", q.oval(x, y1 - 0.34, 0.26, 0.26, 0.9), 0.45)
            q.fill("#e8dfc4", q.poly([(x - 0.13, y1 - 0.40), (x + 0.13, y1 - 0.40), (x + 0.05, y1 - 0.28), (x - 0.05, y1 - 0.28)]))
        m = q.box(x0, y0, x1, y0 + 0.42)
        q.fill(STYLE["green"], m, 0.94)
        q.shade(m * (0.5 + 0.5 * np.sin(q.X * 30)), "#0c1a12", 0.4)
        q.fill("#c9a14e", q.box(x0, y0 + 0.42, x1, y0 + 0.46))
    q = fs.showwindow(w, a0, a1, SILL, HEAD, name, STYLE["frame"], 3, show, warm=0.65, back="#7a5034")
    if note:                                                              # taped inside the right-hand light, clear of the bars
        pane = (q.mw - 0.16) / 3
        card(q, note, q.mw - 0.08 - pane / 2, 1.30, pane - 0.14, 0.62)


def brickwork(w, a0, a1, top):
    op.brick(w.r, STYLE["brick"])
    fs.footing(w, a0, a1, BOT, FLOOR)
    r = w.r
    r.shade(w.box(a0, a1, EAVE - 0.45, top) * oh.ramp(r.Y, EAVE - 0.45 - BOT, EAVE - BOT), SOOT, 0.4)


def front(w):
    r = w.r
    brickwork(w, -X, X, EAVE)
    for i, (mid, note) in enumerate(zip(FRONT_WIN, ("BREAKFAST/ALL DAY", "SUNDAY/POT ROAST"))):
        dinerwindow(w, mid - 1.9, mid + 1.9, "front window %d" % (i + 1), i, note, (0.14,) if i else (0.12, 0.62))
        w.band(SILL - 0.19, SILL - 0.08, STYLE["trim"], mid - 2.0, mid + 2.0)
    w.doorway(DOOR[0], DOOR[1], DOOR[2], DOOR[3], STYLE, "front doorway", hall="#8a6a48")
    q = w.cut(-0.98, 0.98, 2.50, 2.98, "transom")
    q.fill(STYLE["trim"])
    op.pane(q, 0.08, 0.06, 1.88, 0.42, warm=0.8)
    q.letters("WELCOME", 0.98, 0.14, 0.2, "#f6edd2", thick=0.22, thin=0.15, serif=False, shade="#1d1a18")
    for a in (-1.55, 1.55):
        oh.lantern(w, a, 2.2)
    x = w.x(1.55)
    card(r, "HOURS/6 TO 9", x, 1.35 - BOT, 0.8, 0.6, tape=False)


def gable(w):
    r = w.r
    r.fill(STYLE["siding"])
    op.siding(r, STYLE["siding"], 0.2, 0.2)
    w.band(EAVE - 0.03, EAVE + 0.11, STYLE["green"])
    r.shade(oh.ramp(r.Y + np.abs(r.X - r.mw / 2) * 0.34, r.mh - 0.75, r.mh), SOOT, 0.5)
    q = w.cut(-3.40, 3.40, 3.72, 4.60, "sign panel")                    # blank: the restaurant's name goes on it
    q.fill(STYLE["green"])
    q.fill("#f5f0e2", q.box(0.10, 0.08, q.mw - 0.10, q.mh - 0.08))
    q.mottle(0.8, 0.3, 0.05)
    for x in (0.7, 2.9, 5.8):
        q.drip(x, q.mh - 0.08, 0.5, 0.07, STAIN, 0.28)
    x = w.x(0.0)
    r.fill(STYLE["green"], r.oval(x, 5.15 - w.y0, 0.42, 0.42))
    r.fill("#f5f0e2", r.oval(x, 5.15 - w.y0, 0.32, 0.32))
    r.letters("EAT", x, 5.04 - w.y0, 0.24, "#8c2f26", thick=0.24, thin=0.16, serif=False)


def side(w, east):
    r = w.r
    brickwork(w, N, F, EAVE)
    for i, z in enumerate(SIDE_Z):
        note = {True: ("PIE BY/THE SLICE", None, "HELP/WANTED"), False: (None, "KIDS EAT/FREE MONDAY", None)}[east][i]
        folk = {True: ((0.3,), (0.25, 0.72), ()), False: ((0.62,), (), (0.3, 0.7))}[east][i]
        dinerwindow(w, z - 1.2, z + 1.2, "side window %d" % (i + 1), i + int(east), note, folk)
        w.band(SILL - 0.19, SILL - 0.08, STYLE["trim"], z - 1.3, z + 1.3)
        w.drips(((z - 1.1, SILL - 0.2, 0.5), (z + 0.9, SILL - 0.2, 0.35)))
    if east:
        oh.ivy(w, -9.9, -5.2, FLOOR, 2.9)
        w.pipe(7.7, 0.1, EAVE - 0.1, "#d8d2c2")
    else:
        fs.meters(w, -6.6, BOT, 1)
        w.pipe(-9.6, 0.1, EAVE - 0.1, "#d8d2c2")
        x = w.x(-8.2)                                                    # the menu board's old twin, leaned out
        r.fill("#5a3c24", r.box(x - 0.55, FLOOR - BOT, x + 0.55, 1.5 - BOT))
        r.fill("#26332e", r.box(x - 0.47, 0.2 - BOT, x + 0.47, 1.42 - BOT))
        r.letters("FISH", x, 1.05 - BOT, 0.22, "#f0e6c8", thick=0.2, thin=0.14, serif=False)
        r.letters("FRIDAY", x, 0.62 - BOT, 0.2, "#e8c53a", thick=0.2, thin=0.14, serif=False)
    for z in (-7.4, 3.0, 7.6):
        r.drip(w.x(z), EAVE - BOT, r.rng.uniform(0.7, 1.6), 0.14, STAIN, 0.35)


def rear(w):
    r = w.r
    y = lambda v: v - BOT
    brickwork(w, -X, X, EAVE)
    r.fill(STYLE["siding"], w.box(-X, X, EAVE, RIDGE))
    for i in range(12):
        r.shade(w.box(-X, X, EAVE + i * 0.2, EAVE + i * 0.2 + 0.03), SOOT, 0.45)
    w.band(EAVE - 0.03, EAVE + 0.11, STYLE["green"])
    x = w.x(0.0)
    r.fill(STYLE["green"], r.box(x - 0.45, y(4.55), x + 0.45, y(5.25)))
    for i in range(5):
        r.fill("#c9c4b4", r.box(x - 0.37, y(4.63 + i * 0.12), x + 0.37, y(4.69 + i * 0.12)))
    w.doorway(REAR[0], REAR[1], REAR[2], REAR[3], STYLE, "rear doorway", hall="#6a5a46")
    x = w.x(2.8)                                                          # the kitchen fan and what it has dripped
    r.shade(r.box(x - 0.55, y(1.9), x + 0.85, y(2.85)), NIGHT, 0.45)
    r.fill("#788088", r.box(x - 0.65, y(2.0), x + 0.65, y(2.9)))
    r.raised(x - 0.65, y(2.0), x + 0.65, y(2.9), 0.06)
    for i in range(6):
        r.fill(DARK, r.box(x - 0.55, y(2.09 + i * 0.125), x + 0.55, y(2.15 + i * 0.125)))
    for dx in (-0.3, 0.05, 0.35):
        r.drip(x + dx, y(2.0), 1.6, 0.14, "#3a2a10", 0.65)
    for a, c in ((4.7, "#3a3d40"), (5.5, "#4a5a3a")):                     # grease drums
        x = w.x(a)
        r.fill(c, r.box(x - 0.3, y(FLOOR), x + 0.3, y(1.05)))
        r.fill("#6c7074", r.oval(x, y(1.05), 0.3, 0.07))
        for v in (0.38, 0.75):
            r.light(r.box(x - 0.3, y(v), x + 0.3, y(v + 0.05)), "#ffffff", 0.3)
        r.fill(DARK, r.oval(x, y(FLOOR), 0.5, 0.08), 0.8)
    for a, n, c in ((1.5, 4, "#a8472f"), (0.9, 2, "#3f5e8c"), (-6.0, 3, "#3f5e8c")):
        for i in range(n):
            x, b = w.x(a) - 0.27 + 0.05 * (i % 2), y(FLOOR + i * 0.32)
            r.fill(c, r.box(x, b, x + 0.52, b + 0.30))
            for j in range(4):
                r.shade(r.box(x + 0.06 + j * 0.12, b + 0.06, x + 0.13 + j * 0.12, b + 0.21), NIGHT, 0.65)
    for i, (dx, dy, word) in enumerate(((0, 0, "FLOUR"), (0.85, 0, "EGGS"), (0.4, 0.62, ""))):
        fs.carton(r, w.x(-1.4) - 0.8 + dx, y(FLOOR) + dy, 0.78, 0.6, word=word)
    oh.lantern(w, -3.3, 2.55)
    card(r, "DELIVERIES", w.x(-4.4), y(2.6), 1.4, 0.34, "#e9e2cc", "#2b2825", tape=False)
    w.pipe(-6.8, 0.1, EAVE - 0.1, "#d8d2c2")
    r.shade((1 - oh.ramp(r.Y, 0.5, 1.8)) * (0.3 + 0.7 * r.noise(0.7, 0.4)), STAIN, 0.5)
    for a in (-5.6, -2.4, 3.9, 6.2):
        r.drip(w.x(a), y(EAVE), r.rng.uniform(0.8, 1.8), 0.16, STAIN, 0.4)


# ------------------------------------------------------------------ indoors
def dining_wall(w, a0, a1):
    r = w.r
    r.fill("#efe6d0")
    r.mottle(1.4, 1.0, 0.06)
    m = w.box(a0, a1, FLOOR, 1.0)
    r.fill(STYLE["green"], m)
    r.shade(m * ((r.X / 0.16) % 1 < 0.12), NIGHT, 0.5)
    w.band(1.0, 1.08, STYLE["timber"])
    w.band(3.02, 3.10, STYLE["timber"])
    r.shade(oh.ramp(r.Y, r.mh - 0.55, r.mh), STAIN, 0.3)


def roomwindow(w, mid, wide, name):
    q = fs.daywindow(w, mid - wide / 2, mid + wide / 2, SILL, HEAD, name, STYLE["trim"], 3)
    m = q.box(0.08, 0.10, q.mw - 0.08, 0.52)
    q.fill(STYLE["green"], m, 0.94)
    q.shade(m * (0.5 + 0.5 * np.sin(q.X * 30)), "#0c1a12", 0.4)
    q.fill("#c9a14e", q.box(0.08, 0.52, q.mw - 0.08, 0.56))


def whitetile(w, a0, a1):
    r = w.r
    m = w.box(a0, a1, FLOOR, CEIL)
    r.fill("#dcdcd2", m)
    r.shade(m * (((r.X / 0.2) % 1 < 0.09) | ((r.Y / 0.2) % 1 < 0.09)), "#77786c", 0.45)
    r.shade(m * r.noise(0.9, 0.8), STAIN, 0.3)


def pinned(w, a, y, wide=0.7, high=0.55, i=0):
    r, x, v = w.r, w.x(a), y - w.y0
    r.shade(r.box(x - wide / 2 + 0.04, v - high / 2 - 0.05, x + wide / 2 + 0.04, v + high / 2 - 0.05), SOOT, 0.45)
    r.fill("#5a3c24", r.box(x - wide / 2, v - high / 2, x + wide / 2, v + high / 2))
    r.fill(("#8fb0c0", "#c9a14e", "#7c9a58", "#b56a54")[i % 4], r.box(x - wide / 2 + 0.06, v - high / 2 + 0.06, x + wide / 2 - 0.06, v + high / 2 - 0.06))
    r.fill("#4a5a48", r.poly([(x - wide / 2 + 0.08, v - high / 2 + 0.06), (x + wide / 2 - 0.08, v - high / 2 + 0.06), (x - 0.08 + 0.16 * (i % 2), v + high * 0.2)]))


def indoors(s, p):
    for way, name, east in (("east", "inwest", False), ("west", "ineast", True)):
        w = p[name] = Wall(s, way, IN, IF, FLOOR, CEIL, 480, "east wall indoors" if east else "west wall indoors")
        dining_wall(w, IN, IF)
        for i, z in enumerate(SIDE_Z):
            roomwindow(w, z, 2.4, "%s window %d" % (name, i + 1))
        for i, z in enumerate((6.7, 2.9, -0.5, -5.0)):
            pinned(w, z, 2.0, i=i + int(east))
        whitetile(w, IN, -6.7)
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 384, "front wall indoors")
    dining_wall(w, -IX, IX)
    for i, mid in enumerate(FRONT_WIN):
        roomwindow(w, mid, 3.8 if abs(mid) + 1.9 < IX else 3.5, "front window indoors %d" % (i + 1))
    fs.daywindow(w, -0.9, 0.9, 2.53, 2.93, "transom indoors", STYLE["trim"], 2)
    card(w.r, "THANK YOU", w.x(0.0), 3.3 - FLOOR, 1.4, 0.3, "#f3ecd6", "#2b523e", tape=False)
    w = p["pass"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 384, "kitchen wall from the dining room")
    dining_wall(w, -IX, IX)
    r = w.r
    x = w.x(1.4)
    r.fill("#8a9094", r.box(x - 1.9, 2.32 - FLOOR, x + 1.9, 2.42 - FLOOR))         # the ticket rail
    for i in range(7):
        a = x - 1.6 + i * 0.52
        r.fill("#f3ecd6", r.box(a, 2.14 - FLOOR, a + 0.16, 2.34 - FLOOR))
    card(r, "PIE - APPLE - CHERRY - LEMON", x, 2.75 - FLOOR, 3.5, 0.36, "#26332e", "#f0e6c8", tape=False)
    x = w.x(-1.9)                                                        # the specials board
    r.fill("#5a3c24", r.box(x - 0.65, 1.2, x + 0.65, 2.6))
    r.fill("#26332e", r.box(x - 0.57, 1.28, x + 0.57, 2.52))
    for i, line in enumerate(("TODAY", "MEATLOAF 6", "SOUP 2", "PIE 2")):
        r.letters(line, x, 2.28 - i * 0.3, 0.14, "#e8c53a" if not i else "#f0e6c8", thick=0.2, thin=0.14, serif=False)
    pinned(w, 5.2, 2.0, 0.9, 0.7, 2)
    card(r, "KITCHEN", w.x(-4.4), 2.75 - FLOOR, 1.1, 0.28, tape=False)
    w = p["kitchen"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 288, "kitchen wall from the kitchen")
    whitetile(w, -IX, IX)
    x = w.x(1.4)
    w.r.fill("#8a9094", w.r.box(x - 1.9, 2.32 - FLOOR, x + 1.9, 2.42 - FLOOR))
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 288, "back wall indoors")
    whitetile(w, -IX, IX)
    r = w.r
    a, b = w.span(-2.9, 4.9)
    for v in (1.55, 2.15):
        r.shade(r.box(a, v - 0.14, b, v - 0.04), NIGHT, 0.4)
        r.fill("#c9cccc", r.box(a, v - 0.04, b, v + 0.02))
        x = a + 0.1
        i = 0
        while x < b - 0.3:
            wide, high = 0.18 + 0.08 * ((i * 7) % 3), 0.2 + 0.1 * ((i * 5) % 3)
            r.fill(("#b9bdb8", "#c98d35", "#a8472f", "#d9d2bc", "#6a7a4a")[i % 5], r.box(x, v + 0.02, x + wide, v + 0.02 + high))
            x += wide + 0.1
            i += 1
    for i in range(6):
        x = w.x(-1.8 + i * 0.5)
        r.fill("#3a3d40", r.line(x, 2.95, x, 2.72, 0.035))
        r.fill("#4a4e52" if i % 3 else "#8a5a38", r.oval(x, 2.6, 0.17, 0.17))
    x = w.x(5.8)
    r.fill("#aeb6ba", r.box(x - 0.7, 0, x + 0.7, 2.25))                  # the cold store
    r.raised(x - 0.7, 0, x + 0.7, 2.25, 0.08)
    r.fill(DARK, r.box(x - 0.55, 1.0, x - 0.4, 1.35))
    r = p["floor"] = s.place(192, 222, 2 * IX, IF - IN, name="floor")   # y runs from the front to the back
    oh.planks(r, "#a67d54", 0.22, 0.5)
    r.fill("#6b473a", r.box(IX - 1.3, IF - 7.5, IX + 1.3, IF + 5.5), 0.92)
    for x in (IX - 1.2, IX + 1.12):
        r.fill("#c9a14e", r.box(x, IF - 7.5, x + 0.08, IF + 5.5), 0.8)
    m = r.box(0, IF + 6.6, r.mw, r.mh)
    r.fill("#8c5a48", m)
    r.shade(m * (((r.X / 0.25) % 1 < 0.08) | ((r.Y / 0.25) % 1 < 0.08)), NIGHT, 0.35)
    r.shade(r.oval(IX, 0.4, 1.4, 1.2, 0.8), STAIN, 0.45)
    for x, z in TABLES:
        r.shade(r.oval(x + IX, IF - z, 1.0, 1.5, 0.6), NIGHT, 0.35)
    r = p["ceiling"] = s.place(96, 110, 2 * IX, IF - IN, name="ceiling")
    r.fill("#e9e2cf")
    r.shade((r.Y / 3.0) % 1 < 0.08, "#543824", 0.9)
    r.shade(r.noise(1.8, 1.8) ** 2, STAIN, 0.3)


def fixtures(s, p):
    r = p["table"] = s.place(56, 40, 1.35, 0.95, name="table top")       # a cloth, two places laid
    r.fill("#7d5336")
    r.fill("#eee8dc", r.box(0.04, 0.04, 1.31, 0.91))
    r.shade((((r.X / 0.16) % 1 < 0.5) ^ ((r.Y / 0.16) % 1 < 0.5)) * r.box(0.04, 0.04, 1.31, 0.91), "#d8a8a0", 0.35)
    for y in (0.22, 0.73):
        r.fill("#f8f4e6", r.oval(0.62, y, 0.14, 0.14))
        r.fill("#c9a066", r.oval(0.62, y, 0.08, 0.08))
        r.fill("#4a2c18", r.oval(0.90, y, 0.05, 0.05))
        r.fill("#b9bfc2", r.box(0.40, y - 0.1, 0.43, y + 0.1))
    r.fill("#b63a2c", r.oval(1.14, 0.47, 0.05, 0.05))
    r.fill("#e0a92e", r.oval(1.14, 0.60, 0.04, 0.04))
    r = p["seat"] = s.place(36, 20, 0.90, 0.41, name="chair seat and legs")
    r.fill("#1d1612")
    r.fill("#345946", r.box(0, 0.31, r.mw, 0.41))
    for x in (0.02, 0.81):
        r.fill("#6a4a30", r.box(x, 0, x + 0.07, 0.33))
    r = p["back"] = s.place(36, 22, 0.90, 0.56, name="chair back")
    r.fill("#345946")
    r.mottle(0.2, 0.2, 0.1)
    r.raised(0.06, 0.08, 0.84, 0.48, 0.05)
    r.fill("#6a4a30", r.box(0, 0.50, r.mw, 0.56))
    r = p["stand"] = s.place(36, 36, 1.10, 1.16, name="host stand")
    r.fill("#543824")
    r.raised(0.1, 0.12, 1.0, 0.92, 0.05, sunk=True)
    card(r, "PLEASE WAIT TO BE SEATED", 0.55, 0.55, 0.86, 0.45, tape=False)
    r = p["counter"] = s.place(120, 30, 4.2, 1.04, name="counter front")
    r.fill("#543824")
    for x in np.arange(0.1, 3.7, 0.82):
        r.raised(x, 0.18, x + 0.72, 0.86, 0.04, sunk=True)
    r.fill("#c9a14e", r.box(0, 0.93, r.mw, 0.98))
    r.shade(r.box(0, 0, r.mw, 0.12), NIGHT, 0.6)
    r = p["countert"] = s.place(120, 24, 4.36, 0.88, name="counter top")
    r.fill("#eee8dc")
    r.mottle(0.2, 0.2, 0.06)
    for i, c in enumerate(("#c98d45", "#8c3a30", "#e8d27a")):
        r.fill("#cfe0e0", r.oval(0.55 + i * 0.66, 0.44, 0.29, 0.29))
        r.fill(c, r.oval(0.55 + i * 0.66, 0.44, 0.23, 0.23))
        r.shade(r.line(0.55 + i * 0.66, 0.44, 0.75 + i * 0.66, 0.50, 0.02), NIGHT, 0.6)
    r.fill("#3a3d40", r.box(3.2, 0.2, 3.8, 0.68))
    r.fill("#9aa096", r.box(3.27, 0.52, 3.73, 0.64))
    r = p["steelf"] = s.place(128, 24, 5.8, 0.92, name="kitchen counter front")
    r.fill("#aab3b7")
    r.mottle(0.8, 0.2, 0.1, warm=False)
    for x in np.arange(0.1, 5.0, 0.96):
        r.raised(x, 0.08, x + 0.86, 0.72, 0.04, sunk=True)
        r.fill(DARK, r.box(x + 0.28, 0.60, x + 0.58, 0.65))
    r = p["steelt"] = s.place(128, 36, 5.8, 1.6, name="kitchen counter top")
    r.fill("#aab3b7")
    r.fill("#33302f", r.box(3.2, 0.2, 5.4, 1.4))
    r.shade(r.noise(0.25, 0.25) * r.box(3.2, 0.2, 5.4, 1.4), "#6a3a18", 0.5)
    for x, y in ((0.6, 0.6), (1.3, 1.0), (2.1, 0.5)):
        r.fill("#c9a066", r.oval(x, y, 0.28, 0.28))
    for x, c in ((3.7, "#e8b04a"), (4.5, "#8a4a2c"), (5.0, "#f3ead6")):
        r.fill(c, r.oval(x, 0.8, 0.17, 0.17))
    r = p["leaf"] = s.place(24, 62, 0.84, 2.28, name="front door leaf")
    r.fill("#4c3525")
    op.pane(r, 0.12, 1.05, 0.72, 2.12, warm=0.5, lights=False)
    r.raised(0.1, 0.12, 0.74, 0.9, 0.04, sunk=True)
    r.fill("#c9a14e", r.box(0.1, 0.96, 0.74, 1.01))
    r = p["porch"] = s.place(192, 30, 2 * X, S - F, name="porch floor")
    r.fill("#929089")
    r.mottle(0.6, 0.4, 0.12)
    r.fill("#5a4a3a", r.box(6.0, 0.15, 8.0, 0.9))
    r.shade(r.oval(7.0, 0.2, 2.0, 0.8, 0.8), STAIN, 0.4)
    r = p["soffit"] = s.place(192, 30, 2 * X, S - F, name="porch ceiling")
    r.fill("#d8d2c0")
    r.shade((r.X / 0.4) % 1 < 0.08, SOOT, 0.4)
    r.fill("#fff1cc", r.box(5.3, 0.65, 8.7, 1.1))
    r = p["beam"] = s.place(256, 8, 2 * X, 0.20, name="porch beam")
    r.fill(STYLE["trim"])
    r.shade(r.box(0, 0, r.mw, 0.05), SOOT, 0.6)
    r = p["roof"] = s.place(480, 186, 20.72, 7.85, name="roof")
    oh.roofing(r, "#54504c", row=0.26, tab=0.4, mend=2, moss=0.25)
    r = p["under"] = s.place(64, 64, 3.0, 3.0, name="under the eaves")
    oh.planks(r, "#8a6c4c", 0.24)
    p.update(oh.swatches(s, dict(timber="#543824", trim=STYLE["trim"], green=STYLE["green"], brick=STYLE["brick"], cloth="#eee8dc",
                                 wood="#7d5336", steel="#788088", lamp="#fff1cc", concrete="#929089", plaster="#efe6d0", dark="#2a2c2e")))


def paint(st, png):
    s = Sheet(1024, 1216, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -X, X, BOT, EAVE, 512, "front")
    front(p["front"])
    p["gable"] = Wall(s, "south", -X, X, EAVE - 0.1, RIDGE, 448, "front gable")
    gable(p["gable"])
    p["rear"] = Wall(s, "north", -X, X, BOT, RIDGE, 480, "back")
    rear(p["rear"])
    for way in ("east", "west"):
        p[way] = Wall(s, way, N, F, BOT, EAVE, 640, way + " side")
        side(p[way], way == "east")
    indoors(s, p)
    fixtures(s, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shell(k, p, far):
    p["front"].holed(k, F, () if far else [DOOR])
    p["rear"].holed(k, N, () if far else [REAR], top=EAVE)
    p["rear"].gable(k, N, EAVE, RIDGE)
    p["gable"].gable(k, S, EAVE, RIDGE)
    p["east"].flat(k, X, N, F, BOT, EAVE)
    p["west"].flat(k, -X, N, F, BOT, EAVE)
    oh.gable_roof(k, p["roof"], p["trim"], "z", 0.0, -10.36, 10.36, 7.42, 3.67, 6.21, thick=0.16, under=p["under"], far=far)
    beam = p["beam"]
    end = beam.uv(0, 0, S - F, 0.20)
    k.box(-X, X, 3.53, 3.73, F, S, beam.uv(), "SEW", uvs={"E": end, "W": end})
    for x in POSTS:
        k.box(x - 0.12, x + 0.12, FLOOR, 3.53, S - 0.34, S - 0.10, p["timber"].uv(), "S" if far else "NSEW")


def furnishings(k, p):
    F_ = FLOOR
    wood, timber = p["wood"].uv(), p["timber"].uv()
    seat, back = p["seat"], p["back"]
    for x, z in TABLES:
        k.box(x - 0.675, x + 0.675, F_ + 0.70, F_ + 0.80, z - 0.475, z + 0.475, wood, "NSEWU", uvs={"U": p["table"].uv()})
        k.box(x - 0.07, x + 0.07, F_ + 0.01, F_ + 0.70, z - 0.07, z + 0.07, timber, "NSEW")
        for d in (-1, 1):
            c = z + d * 0.76
            end = seat.uv(0, 0, 0.44, 0.41)
            k.box(x - 0.45, x + 0.45, F_ + 0.08, F_ + 0.49, c - 0.22, c + 0.22, seat.uv(), "NEWU" if d < 0 else "SEWU",     # not the side under the table
                  uvs={"E": end, "W": end, "U": back.uv(0.06, 0.08, 0.84, 0.48)})
            b = c + d * 0.18
            k.box(x - 0.45, x + 0.45, F_ + 0.44, F_ + 1.00, b - 0.05, b + 0.05, back.uv(), "NSU", uvs={"U": timber})
    st = p["stand"]
    k.box(1.55, 2.65, F_, F_ + 1.16, 6.04, 6.66, st.uv(), "NSEW", uvs={"E": timber, "W": timber})
    k.box(1.50, 2.70, F_ + 1.15, F_ + 1.21, 6.00, 6.70, p["cloth"].uv(), "NSEWU")
    c = p["counter"]
    k.box(-0.70, 3.50, F_, F_ + 1.04, -6.58, -5.82, c.uv(), "NSEW", uvs={"E": timber, "W": timber})
    k.box(-0.78, 3.58, F_ + 1.03, F_ + 1.09, -6.64, -5.76, p["cloth"].uv(), "NSEWU", uvs={"U": p["countert"].uv()})
    sf = p["steelf"]
    k.box(-0.70, 5.10, F_, F_ + 0.92, -9.10, -7.50, sf.uv(), "NSEWU",
          uvs={"E": sf.uv(0, 0, 1.6, 0.92), "W": sf.uv(0, 0, 1.6, 0.92), "U": p["steelt"].uv()})


def inside(k, p):
    k.start_inside()
    k.up(-IX, IX, IN, IF, FLOOR + 0.012, p["floor"].uv(), vs=(0.33, 0.67))
    k.down(-IX, IX, IN, IF, CEIL - 0.01, p["ceiling"].uv(), vs=(0.33, 0.67))
    p["inwest"].flat(k, -IX, IN, IF, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IF, FLOOR, CEIL)
    p["infront"].holed(k, IF, [DOOR])
    p["inback"].holed(k, IN, [REAR])
    p["pass"].holed(k, -6.50, [STOCK, PASS])
    p["kitchen"].holed(k, -6.70, [STOCK, PASS])
    lamp = p["lamp"].uv()
    for z in (-3.0, 1.0, 5.0):
        k.down(-1.2, 1.2, z - 0.28, z + 0.28, CEIL - 0.04, lamp)
    for x in (-0.85, 0.85):
        oh.leaf(k, p["leaf"], "z", x, 7.05, 7.89, FLOOR + 0.02, 2.36, 0.03, 7.05)
    oh.leaf(k, p["leaf"], "z", -4.92, -9.69, -8.75, FLOOR + 0.01, 2.17, 0.03, -8.75)
    furnishings(k, p)


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    if not far:
        edge = p["concrete"].uv()
        k.up(-X, X, F, S, FLOOR, p["porch"].uv())
        k.south(-X, X, BOT, FLOOR, S, edge)
        k.east(F, S, BOT, FLOOR, X, edge)
        k.west(F, S, BOT, FLOOR, -X, edge)
        k.down(-X, X, F, S, 3.53, p["soffit"].uv())
        k.up(-X, X, F, S, 3.73, p["trim"].uv())
        for x in POSTS:
            k.box(x - 0.17, x + 0.17, FLOOR, FLOOR + 0.72, S - 0.39, S - 0.05, p["brick"].uv(), "NSEWU")
        trim = p["trim"].uv()
        oh.jambs(k, trim, "south", -0.9, 0.9, FLOOR, 2.43, F, T)
        oh.jambs(k, trim, "north", REAR[0] - 0.575, REAR[0] + 0.575, FLOOR, 2.23, N, T)
        timber = p["timber"].uv()
        oh.jambs(k, timber, "south", STOCK[0] - 0.8, STOCK[0] + 0.8, FLOOR, 2.38, -6.50, 0.20)
        oh.jambs(k, timber, "south", PASS[0] - 1.8, PASS[0] + 1.8, 1.10, 2.25, -6.50, 0.20, sill=p["cloth"].uv())
        inside(k, p)
    else:
        k.south(-X, X, BOT, FLOOR, S, p["concrete"].uv())
        k.up(-X, X, F, S, FLOOR, p["porch"].uv())
    oh.bake(k, strength=0.25 if far else 0.55, inset=1.5 if far else 0.8, inside=None if far else fs.inside_light(IX, IN, IF, CEIL))
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_family_restaurant", {"": STYLE}, paint, model, "The painted family restaurant.")
