"""The painted medical supply shop: today's `kit_medical_supply` (30 x 16 m, parapet 5.85 m, a flat canopy over the walk)
drawn the painted way. A family business that fits people out to stay at home: wheelchairs and walkers in the windows,
rental cards taped up, oxygen bottles chained in a cage by the back door.

Same doors (front, rear, and the stock room's), displays, counter and solid shape as today's model, which is not changed.
Block, stucco, stripes, windows, the blank sign panel and everything stored out back are paint. It has a far copy,
<name>_far.

Run with:  python3 art/build.py kit_medical_supply_painted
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
DARK, STEEL, card = fs.DARK, "#8c949a", fs.card

X, N, F, S, T = 15.0, -8.0, 6.6, 8.0, 0.30
BOT, FLOOR, CEIL, ROOF, TOP = -0.45, 0.02, 4.25, 4.47, 5.85
IX, IN, IF = X - T, N + T, F - T
WINS = (-10.80, 5.40), (-4.60, 5.20), (4.60, 5.20), (10.80, 5.40)
SILL, HEAD = 0.48, 3.15
DOOR, REAR, STOCK = (0.0, 2.60, FLOOR, 2.47), (-10.50, 2.00, FLOOR, 2.37), (-10.50, 2.20, FLOOR, 2.37)
ISLANDS = tuple((x, 3.2) for x in (-10.4, -5.2, 5.2, 10.4)) + tuple((x, -0.4) for x in (-5.2, 5.2, 10.4))
COLUMNS = (-14.75, -2.90, 2.90, 14.75)

STYLE = dict(seed=9111, trim="#bcc2c7", stucco="#eae8e2", block="#a9adb1", blue="#2b638a", teal="#3d858c", frame="#b4bbc0")


# ------------------------------------------------------------------ what is sold
def wheelchair(q, x, y, colour="#2b638a", size=1.0):
    k = size
    q.fill("#232426", q.oval(x, y + 0.34 * k, 0.34 * k, 0.34 * k))
    q.fill("#b9bfc2", q.oval(x, y + 0.34 * k, 0.28 * k, 0.28 * k))
    q.fill("#232426", q.oval(x, y + 0.34 * k, 0.06 * k, 0.06 * k))
    for a in (0.0, 1.05, 2.1):
        q.fill("#565c60", q.line(x - 0.27 * k * np.cos(a), y + 0.34 * k - 0.27 * k * np.sin(a), x + 0.27 * k * np.cos(a), y + 0.34 * k + 0.27 * k * np.sin(a), 0.025))
    q.fill("#232426", q.oval(x + 0.55 * k, y + 0.10 * k, 0.10 * k, 0.10 * k))
    q.fill(colour, q.box(x - 0.12 * k, y + 0.48 * k, x + 0.46 * k, y + 0.60 * k))
    q.fill(colour, q.box(x - 0.20 * k, y + 0.56 * k, x - 0.08 * k, y + 1.08 * k))
    for a, b, c, d in ((-0.22, 1.08, -0.36, 1.12), (0.40, 0.50, 0.58, 0.14), (-0.05, 0.78, 0.35, 0.76), (0.35, 0.76, 0.35, 0.60)):
        q.fill("#565c60", q.line(x + a * k, y + b * k, x + c * k, y + d * k, 0.05))


def walker(q, x, y):
    for a, b, c, d in ((-0.28, 0.0, -0.20, 0.92), (0.28, 0.0, 0.20, 0.92), (-0.20, 0.92, 0.20, 0.92), (-0.24, 0.45, 0.24, 0.45)):
        q.fill("#dfe4e6", q.line(x + a, y + b, x + c, y + d, 0.055))
    for s in (-1, 1):
        q.fill("#232426", q.oval(x + s * 0.28, y + 0.05, 0.065, 0.065))
        q.fill("#232426", q.box(x + s * 0.20 - 0.07, y + 0.88, x + s * 0.20 + 0.07, y + 0.96))


def crutches(q, x, y):
    for d in (0.0, 0.34):
        q.fill("#c9a066", q.line(x + d, y, x + d + 0.05, y + 1.45, 0.05))
        q.fill("#565c60", q.box(x + d - 0.08, y + 1.43, x + d + 0.18, y + 1.52))
        q.fill("#565c60", q.box(x + d - 0.03, y + 0.82, x + d + 0.11, y + 0.88))


def boxes_row(q, x0, x1, y, seed=0):
    x, i = x0, seed
    while x < x1 - 0.3:
        wide = 0.32 + 0.12 * ((i * 7) % 3)
        high = 0.24 + 0.09 * ((i * 5) % 3)
        c = ("#3b76a3", "#f2f3f0", "#458d8f", "#f2f3f0")[i % 4]
        q.fill(c, q.box(x, y, x + wide, y + high))
        q.fill("#c0432c" if c == "#f2f3f0" else "#f2f3f0", q.box(x + wide / 2 - 0.02, y + high * 0.3, x + wide / 2 + 0.02, y + high * 0.75))
        q.fill("#c0432c" if c == "#f2f3f0" else "#f2f3f0", q.box(x + wide / 2 - 0.06, y + high * 0.47, x + wide / 2 + 0.06, y + high * 0.58))
        q.shade(q.box(x, y, x + wide, y + 0.03), NIGHT, 0.5)
        x += wide + 0.06
        i += 1


def display(i):
    def show(q, x0, y0, x1, y1):
        q.fill("#e4e6e2", q.box(x0, y0 + 1.45, x1, y1), 0.45)             # a bright back wall
        q.fill("#8a9298", q.box(x0 + 0.25, y0 + 1.42, x1 - 0.25, y0 + 1.48))
        boxes_row(q, x0 + 0.35, x1 - 0.35, y0 + 1.48, i)
        if i == 0:
            wheelchair(q, x0 + 1.2, y0, "#2b638a")
            wheelchair(q, x0 + 2.9, y0, "#8c3b34")
            card(q, "WHEELCHAIR/RENTALS", x1 - 1.0, y0 + 0.8, 1.5, 0.75)
        elif i == 1:
            walker(q, x0 + 0.8, y0)
            walker(q, x0 + 1.7, y0)
            crutches(q, x0 + 2.4, y0)
            card(q, "WE BILL/YOUR PLAN", x1 - 1.2, y0 + 0.85, 1.8, 0.75, "#e8c53a", "#5a2418")
        elif i == 2:
            q.fill("#dfe4e6", q.box(x0 + 0.4, y0 + 0.45, x0 + 2.9, y0 + 0.62))          # a hospital bed, head up
            q.fill("#5c8aa8", q.box(x0 + 0.5, y0 + 0.60, x0 + 2.8, y0 + 0.82))
            q.fill("#5c8aa8", q.poly([(x0 + 0.5, y0 + 0.75), (x0 + 1.3, y0 + 0.82), (x0 + 0.65, y0 + 1.35), (x0 + 0.45, y0 + 1.25)]))
            q.fill("#f3f2ec", q.oval(x0 + 0.72, y0 + 1.15, 0.2, 0.13))
            for a in (0.4, 2.82):
                q.fill("#8a5d38", q.box(x0 + a, y0 + 0.1, x0 + a + 0.14, y0 + 1.05))
            for a in (0.55, 2.65):
                q.fill("#232426", q.oval(x0 + a, y0 + 0.1, 0.09, 0.09))
            card(q, "HOSPITAL BEDS/RENT OR BUY", x1 - 1.35, y0 + 0.9, 2.1, 0.75)
        else:
            for k in range(4):
                x = x0 + 0.55 + k * 0.45
                q.fill("#3f7a55", q.box(x - 0.15, y0, x + 0.15, y0 + 0.95))
                q.fill("#3f7a55", q.oval(x, y0 + 0.95, 0.15, 0.1))
                q.fill("#c9cccc", q.box(x - 0.05, y0 + 1.02, x + 0.05, y0 + 1.16))
                q.light(q.box(x - 0.1, y0 + 0.05, x - 0.05, y0 + 0.9), "#ffffff", 0.4)
            card(q, "OXYGEN/REFILLS", x1 - 1.3, y0 + 0.85, 1.7, 0.75, "#f3ecd6", "#2b638a")
            walker(q, x1 - 2.8, y0)
    return show


# ------------------------------------------------------------------ outside
def walls(w, a0, a1, base=0.98):
    r = w.r
    op.plaster(r, STYLE["stucco"])
    m = w.box(a0, a1, BOT, base)
    r.fill(STYLE["block"], m)
    r.shade(m * r.noise(0.07, 0.07, 1), SOOT, 0.25)
    r.shade(m * ((((r.Y - w.y0) / 0.24) % 1 < 0.1) | (((r.X + 0.3 * (((r.Y - w.y0) / 0.24).astype(int) % 2)) / 0.6) % 1 < 0.04)), SOOT, 0.45)
    w.band(base, base + 0.08, "#c9ccd0", a0, a1)
    w.band(4.05, 4.19, STYLE["teal"])
    w.band(5.55, 5.73, STYLE["blue"])
    w.band(TOP - 0.1, TOP + 0.12, "#bcc2c7")
    fs.footing(w, a0, a1, BOT, FLOOR)


def front(w):
    r = w.r
    walls(w, -X, X, 0.48)
    q = w.cut(-10.0, 10.0, 4.345, 5.495, "sign panel")                  # blank: the shop's name goes on it
    q.fill(STYLE["blue"])
    q.fill("#f7f5f0", q.box(0.10, 0.10, q.mw - 0.10, q.mh - 0.10))
    q.mottle(1.5, 0.5, 0.04)
    for x in (1.3, 6.9, 12.2, 18.5):
        q.drip(x, q.mh - 0.10, 0.7, 0.1, STAIN, 0.25)
    for i, (mid, wide) in enumerate(WINS):
        fs.showwindow(w, mid - wide / 2, mid + wide / 2, SILL, HEAD, "show window %d" % (i + 1), STYLE["frame"], 2, display(i), warm=0.45, back="#9aa6a4")
    w.doorway(DOOR[0], DOOR[1], DOOR[2], DOOR[3], STYLE, "front doorway", hall="#8a9092")
    q = w.cut(-1.38, 1.38, 2.62, 3.17, "transom")
    q.fill(STYLE["frame"])
    op.pane(q, 0.08, 0.06, 2.68, 0.49, warm=0.6)
    q.letters("COME IN", 1.38, 0.17, 0.22, "#f6f6f0", thick=0.22, thin=0.15, serif=False, shade="#1d1a18")
    r.shade(w.box(-X, X, 2.6, 3.50) * oh.ramp(r.Y, 2.6 - BOT, 3.50 - BOT), SOOT, 0.5)      # under the canopy
    r.shade(w.box(-X, X, 3.86, 4.0), SOOT, 0.4)


def side(w, east):
    r = w.r
    walls(w, N, F)
    fs.showwindow(w, 0.6, 5.0, SILL, HEAD, "side window", STYLE["frame"], 3, display(1 if east else 3), warm=0.4, back="#9aa6a4")
    w.band(0.36, 0.48, "#c9ccd0", 0.5, 5.1)
    w.drips(((0.7, 0.36, 0.5), (4.8, 0.36, 0.4)))
    if east:
        x = w.x(-3.6)
        for i, word in enumerate(("WALKERS", "CANES", "LIFT CHAIRS")):
            r.letters(word, x, 3.1 - i * 0.62 - BOT, 0.40, STYLE["blue"], thick=0.22, thin=0.14, serif=False, alpha=0.85)
        r.fill(STYLE["stucco"], oh.ramp(r.noise(0.2, 0.18), 0.6, 0.8) * w.box(-6, -1.4, 1.2, 3.7), 0.7)
    else:
        fs.meters(w, -4.2, BOT, 2)
        x = w.x(-1.6)                                                    # the condenser on the ground
        r.shade(r.box(x - 0.6, FLOOR - BOT, x + 0.75, 1.1 - BOT), NIGHT, 0.4)
        r.fill("#c9ccc8", r.box(x - 0.65, FLOOR - BOT, x + 0.6, 1.2 - BOT))
        for i in range(9):
            r.fill("#565d60", r.box(x - 0.55, 0.14 + i * 0.11 - BOT, x + 0.5, 0.19 + i * 0.11 - BOT))
    w.pipe(-7.7 if east else -7.6, 0.1, TOP - 0.3, "#b4bbc0", 0.14)
    for z in (-6.0, -2.0, 3.5, 5.9):
        r.drip(w.x(z), 5.55 - BOT, r.rng.uniform(0.6, 1.4), 0.14, STAIN, 0.3)


def rear(w):
    r = w.r
    op.brick(r, STYLE["block"], course=0.24, length=0.6, lively=0.3)
    w.band(5.55, 5.73, STYLE["blue"])
    w.band(4.05, 4.19, STYLE["teal"])
    w.band(TOP - 0.1, TOP + 0.12, "#bcc2c7")
    fs.footing(w, -X, X, BOT, FLOOR)
    y = lambda v: v - BOT
    w.doorway(REAR[0], REAR[1], REAR[2], REAR[3], STYLE, "rear doorway", hall="#5a6064")
    q = w.cut(7.9, 11.1, FLOOR, 2.98, "freight door")
    q.fill("#565d62")
    m = q.box(0.1, 0, 3.1, 2.8)
    q.fill("#78828a", m)
    q.shade(m * ((q.Y / 0.14) % 1 < 0.18), NIGHT, 0.5)
    q.light(m * (((q.Y / 0.14) % 1 > 0.8)), "#ffffff", 0.2)
    q.fill(DARK, q.box(1.45, 0.35, 1.75, 0.45))
    q.shade(m * q.noise(0.6, 0.3) * (1 - oh.ramp(q.Y, 0.2, 1.2)), STAIN, 0.6)
    card(r, "RECEIVING", w.x(9.5), y(3.35), 2.2, 0.45, "#e9e2cc", "#2b2825", tape=False)
    # the oxygen cage
    a, b = w.span(3.0, 6.2)
    r.fill("#4a5054", r.box(a, y(FLOOR), b, y(1.75)), 0.55)
    for i in range(8):
        x = a + 0.22 + i * 0.38
        r.fill("#3f7a55" if i % 3 else "#c9ccc8", r.box(x, y(FLOOR), x + 0.27, y(1.35)))
        r.fill("#3f7a55" if i % 3 else "#c9ccc8", r.oval(x + 0.135, y(1.35), 0.135, 0.09))
        r.fill(DARK, r.box(x + 0.09, y(1.43), x + 0.18, y(1.55)))
        r.light(r.box(x + 0.04, y(0.1), x + 0.09, y(1.3)), "#ffffff", 0.35)
    for x in np.arange(a, b + 0.01, 0.2):
        r.fill("#aab0b4", r.box(x - 0.012, y(FLOOR), x + 0.012, y(1.75)), 0.85)
    for v in (FLOOR, 0.9, 1.72):
        r.fill("#aab0b4", r.box(a, y(v), b, y(v + 0.05)))
    card(r, "OXYGEN/NO SMOKING", w.x(4.6), y(2.25), 1.9, 0.75, "#e8c53a", "#8c2f26", tape=False)
    # cartons waiting, ramps leaning, a returned bed frame
    x = w.x(-3.0)
    for dx, dy, word in ((0, 0, "BEDS"), (1.1, 0, ""), (2.2, 0, "LIFT"), (0.5, 0.8, ""), (1.65, 0.8, "")):
        fs.carton(r, x - 1.6 + dx, y(FLOOR) + dy, 1.0, 0.78, word=word)
    for i in range(3):
        x = w.x(-7.0 - i * 0.3)
        r.fill("#aab0b4", r.line(x - 0.6, y(FLOOR), x + 0.2, y(2.0 - i * 0.2), 0.16))
        r.shade(r.line(x - 0.57, y(FLOOR), x + 0.23, y(2.0 - i * 0.2), 0.05), NIGHT, 0.5)
    wheelchair(r, w.x(1.1), y(FLOOR), "#3a3d40", 1.1)
    fs.meters(w, 13.4, BOT, 2)
    oh.lantern(w, -8.8, 2.6)
    oh.lantern(w, 7.3, 2.9)
    for a in (-14.6, -0.8, 14.6):
        w.pipe(a, 0.1, TOP - 0.3, "#8f989e", 0.14)
    for a in (-12.6, -9.0, -5.5, -2.0, 3.5, 7.5, 12.0):
        r.drip(w.x(a), y(5.55), r.rng.uniform(0.8, 2.4), 0.2, STAIN, 0.4)
    r.shade((1 - oh.ramp(r.Y, 0.5, 2.0)) * (0.3 + 0.7 * r.noise(0.9, 0.5)), STAIN, 0.45)


# ------------------------------------------------------------------ indoors
def clinic_wall(w):
    r = w.r
    r.fill("#f0efe9")
    r.mottle(2.0, 1.4, 0.05)
    w.band(FLOOR, 0.2, "#6d7a84")
    w.band(1.0, 1.12, STYLE["teal"])
    r.shade(oh.ramp(r.Y, r.mh - 0.7, r.mh), STAIN, 0.25)


def racking(w, a0, a1, y=(1.45, 2.2, 2.95)):
    b0, b1 = w.span(a0, a1)
    fs.shelves(w.r, b0, b1, y, ("#3b76a3", "#e9ebe6", "#458d8f", "#e9ebe6"), "#8a9298")


def indoors(s, p):
    for way, name, east in (("east", "inwest", False), ("west", "ineast", True)):
        w = p[name] = Wall(s, way, IN, IF, FLOOR, CEIL, 384, "east wall indoors" if east else "west wall indoors")
        clinic_wall(w)
        fs.daywindow(w, 0.6, 5.0, SILL, HEAD, name + " window", STYLE["frame"], 3)
        racking(w, -3.3, -0.3)
        if east:
            for i, z in enumerate((-7.0, -5.4)):
                wheelchair(w.r, w.x(z), 1.2, ("#2b638a", "#8c3b34")[i])
                w.r.fill("#8a9298", w.r.box(w.x(z) - 0.6, 1.14, w.x(z) + 0.7, 1.2))
            card(w.r, "FITTING ROOM", w.x(5.6), 2.8, 0.9, 0.35, tape=False)
        else:
            racking(w, -7.4, -4.4)
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 768, "front wall indoors")
    clinic_wall(w)
    for i, (mid, wide) in enumerate(WINS):
        fs.daywindow(w, mid - wide / 2, mid + wide / 2, SILL, HEAD, "front window indoors %d" % (i + 1), STYLE["frame"], 2)
    fs.daywindow(w, -1.3, 1.3, 2.57, HEAD, "transom indoors", STYLE["frame"], 2)
    card(w.r, "EXIT", w.x(0.0), 3.55 - FLOOR, 0.8, 0.35, "#3f7a55", "#f3f6ee", tape=False)
    # the partition, from the floor side and from the stock room
    w = p["partition"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 768, "partition from the floor")
    clinic_wall(w)
    for a in (-7.6, -2.8, 1.5, 9.6):
        racking(w, a, a + 3.6)
    card(w.r, "CUSTOMER SERVICE", w.x(0.0), 3.55, 3.4, 0.5, "#2b638a", "#f6f6f0", tape=False)
    card(w.r, "STOCK - STAFF ONLY", w.x(-10.5), 2.75, 2.2, 0.4, tape=False)
    x = w.x(-13.3)                                                      # a poster of the back, with sore spot
    w.r.fill("#f3ecd6", w.r.box(x - 0.55, 1.3, x + 0.55, 2.9))
    for i in range(10):
        w.r.fill("#b9a88a", w.r.oval(x + 0.05 * np.sin(i * 0.7), 1.55 + i * 0.12, 0.11, 0.05))
    w.r.fill("#c0432c", w.r.oval(x + 0.02, 1.85, 0.2, 0.18), 0.5)
    w = p["stock"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 384, "partition from the stock room")
    clinic_wall(w)
    for a in (-7.0, -1.0, 5.0):
        racking(w, a, a + 5.0, (0.5, 1.4, 2.3))
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 384, "back wall indoors")
    clinic_wall(w)
    for a in (-7.6, 1.8, 10.6):
        racking(w, a, a + 3.8 if a < 10 else 14.4, (0.5, 1.4, 2.3))
    r = w.r
    a, b = w.span(8.0, 10.1)
    r.fill("#78828a", r.box(a, 0, b, 2.8))
    r.shade(r.box(a, 0, b, 2.8) * ((r.Y / 0.14) % 1 < 0.18), NIGHT, 0.5)
    r = p["floor"] = s.place(384, 184, 2 * IX, IF - IN, name="showroom floor")    # y runs from the front to the back
    r.fill("#e6e8e6")
    r.shade(((r.X / 0.6) % 1 < 0.04) | ((r.Y / 0.6) % 1 < 0.04), "#8a9294", 0.45)
    r.mottle(0.9, 0.9, 0.08, warm=False)
    r.shade(r.noise(2.5, 2.5) ** 2, STAIN, 0.3)
    r.fill("#c3d5de", r.box(IX - 1.7, IF - 6.3, IX + 1.7, IF + 1.9), 0.75)
    r.fill("#8c949a", r.box(0, IF + 3.8, r.mw, r.mh), 0.6)
    for x in (IX - 1.62, IX + 1.56):
        r.fill("#2b638a", r.box(x, IF - 6.3, x + 0.08, IF + 1.9), 0.8)
    r.shade(r.oval(IX, 0.5, 2.0, 1.4, 0.8), STAIN, 0.45)
    r = p["ceiling"] = s.place(96, 46, 2 * IX, IF - IN, name="ceiling")
    r.fill("#ecebe4")
    r.shade(((r.X / 1.2) % 1 < 0.07) | ((r.Y / 1.2) % 1 < 0.09), "#8a8c84", 0.45)


def fixtures(s, p):
    r = p["plinth"] = s.place(72, 14, 3.4, 0.32, name="display base")
    r.fill("#d4d8dc")
    r.fill("#2b638a", r.box(0, 0.19, r.mw, 0.25))
    r.shade(r.box(0, 0, r.mw, 0.07), NIGHT, 0.5)
    r = p["pegs"] = s.place(96, 26, 3.1, 0.8, name="display upright")     # peg board, things on hooks
    r.fill("#c9ced3")
    r.shade(((r.X / 0.15) % 1 < 0.2) * ((r.Y / 0.15) % 1 < 0.2), SOOT, 0.5)
    for i, x in enumerate((0.3, 0.75)):
        r.fill("#565c60", r.line(x, 0.08, x, 0.68, 0.045))
        r.fill("#c9a066", r.line(x, 0.68, x + 0.18, 0.68, 0.055))
    for x, c in ((1.3, "#3b76a3"), (1.62, "#f2f3f0"), (1.94, "#458d8f")):
        r.fill(c, r.box(x, 0.12, x + 0.26, 0.56))
        r.fill("#2a2c2e", r.box(x + 0.09, 0.56, x + 0.17, 0.62))
    for x in (2.45, 2.8):
        r.fill("#232426", r.oval(x, 0.46, 0.14, 0.2))
        r.fill("#c9ced3", r.oval(x, 0.46, 0.08, 0.13))
    r = p["stack"] = s.place(84, 14, 2.82, 0.34, name="display cartons")
    r.fill("#3a4a54")
    boxes_row(r, 0.02, 2.85, 0.02, 1)
    r = p["stacktop"] = s.place(56, 10, 2.0, 0.36, name="carton tops")
    r.fill("#dfe3e2")
    r.shade((r.X / 0.5) % 1 < 0.08, NIGHT, 0.5)
    r = p["counterf"] = s.place(160, 24, 7.6, 1.0, name="counter front")
    r.fill("#3e596e")
    for x in np.arange(0.15, 7.0, 1.23):
        r.raised(x, 0.18, x + 1.08, 0.82, 0.05, sunk=True)
    r.fill("#c9ced3", r.box(0, 0.88, r.mw, 0.95))
    r.shade(r.box(0, 0, r.mw, 0.11), NIGHT, 0.6)
    card(r, "PRESCRIPTIONS AND FITTINGS", 3.8, 0.5, 3.6, 0.36, "#f3ecd6", "#2b638a", tape=False)
    r = p["countert"] = s.place(160, 22, 7.8, 1.04, name="counter top")
    r.fill("#e4e6e4")
    r.mottle(0.3, 0.3, 0.06)
    r.fill("#2a2c2e", r.box(1.4, 0.35, 2.1, 0.8))
    r.fill("#f8f6ec", r.box(3.4, 0.2, 3.9, 0.75))
    r.fill("#c0432c", r.oval(5.1, 0.5, 0.17, 0.17))
    r.fill("#3b76a3", r.box(6.1, 0.2, 6.7, 0.6))
    r = p["rack"] = s.place(96, 46, 4.4, 2.1, name="stock shelving")
    r.fill("#4a5258")
    fs.shelves(r, 0.02, 4.38, (0.12, 0.72, 1.32), ("#3b76a3", "#e9ebe6", "#b08b5a", "#458d8f"), "#8a9298")
    r = p["unit"] = s.place(64, 24, 2.4, 0.85, name="roof unit side")
    r.fill("#8a9298")
    for i in range(6):
        r.fill("#33383b", r.box(0.2, 0.12 + i * 0.11, 1.4, 0.17 + i * 0.11))
    r.fill("#33383b", r.oval(1.9, 0.43, 0.3, 0.3))
    r.fill("#9aa2a7", r.oval(1.9, 0.43, 0.07, 0.07))
    r = p["glassdoor"] = s.place(28, 60, 1.05, 2.40, name="glass door")
    r.fill("#bcc2c7")
    op.pane(r, 0.08, 0.14, 0.97, 2.32, warm=0.3, lights=False)
    r.fill("#e9ebe6", r.box(0.08, 1.02, 0.97, 1.10))
    r = p["stockdoor"] = s.place(24, 56, 0.90, 2.30, name="stock door")
    r.fill("#525b63")
    r.raised(0.1, 0.1, 0.8, 1.0, 0.04, sunk=True)
    op.pane(r, 0.22, 1.35, 0.68, 1.95, lights=False)
    r = p["canopy"] = s.place(512, 10, 2 * X, 0.36, name="canopy edge")
    r.fill(STYLE["blue"])
    r.light(r.box(0, 0.30, r.mw, 0.36), "#ffffff", 0.4)
    r.fill(STYLE["teal"], r.box(0, 0.05, r.mw, 0.11))
    r.shade((r.X / 2.4) % 1 < 0.012, NIGHT, 0.5)
    r.shade(r.noise(1.5, 0.3) ** 2, STAIN, 0.3)
    r = p["soffit"] = s.place(240, 12, 2 * X, S - F, name="under the canopy")
    r.fill("#c9ced3")
    r.shade((r.X / 1.2) % 1 < 0.04, SOOT, 0.4)
    r.fill("#f5fbff", r.box(12.0, 0.45, 18.0, 0.95))
    r = p["apron"] = s.place(240, 12, 2 * X, S - F, name="front walk")
    r.fill("#959691")
    r.mottle(0.7, 0.5, 0.12)
    r.shade((r.X / 1.5) % 1 < 0.02, SOOT, 0.5)
    r.fill("#4a5258", r.box(13.6, 0.1, 16.4, 0.8))
    r.shade(r.oval(15.0, 0.2, 2.2, 0.8, 0.8), STAIN, 0.4)
    p.update(oh.swatches(s, dict(block=STYLE["block"], shelf="#d4d8dc", steel=STEEL, door="#525b63", lamp="#f5fbff",
                                 concrete="#959691", alu="#bcc2c7", plaster="#f0efe9", blue=STYLE["blue"])))


def paint(st, png):
    s = Sheet(1024, 1280, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -X, X, BOT, TOP + 0.12, 960, "front")
    front(p["front"])
    p["back"] = Wall(s, "north", -X, X, BOT, TOP + 0.12, 768, "back")
    rear(p["back"])
    for way in ("east", "west"):
        p[way] = Wall(s, way, N, F, BOT, TOP + 0.12, 448, way + " side")
        side(p[way], way == "east")
    p["roof"] = fs.roofpaint(s, 2 * IX, F - T - IN, 160, 4)
    p["parapet"] = fs.parapet_paint(s, 2 * IX, TOP - ROOF)
    indoors(s, p)
    fixtures(s, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shell(k, p, far):
    p["front"].holed(k, F, () if far else [DOOR], top=TOP)
    p["back"].holed(k, N, () if far else [REAR], top=TOP)
    p["east"].flat(k, X, N, F, BOT, TOP)
    p["west"].flat(k, -X, N, F, BOT, TOP)
    par = p["parapet"]
    k.up(-IX, IX, IN, IF, ROOF, p["roof"].uv())
    fs.coping(k, p["alu"].uv(), -X, X, N, F, TOP)
    fs.parapet_inside(k, par, -IX, IX, IN, IF, ROOF, TOP)
    can, unit = p["canopy"], p["unit"]
    end = can.uv(0, 0, S - F, 0.36)
    k.box(-X, X, 3.50, 3.86, F, S, can.uv(), "SEWUD", uvs={"E": end, "W": end, "U": p["concrete"].uv(), "D": p["soffit"].uv()})
    for x in COLUMNS:
        k.box(x - 0.15, x + 0.15, FLOOR, 3.50, S - 0.37, S - 0.07, p["block"].uv(), "S" if far else "NSEW")
    k.box(2.8, 5.2, ROOF, ROOF + 0.88, -3.45, -1.55, unit.uv(), "SN" if far else "NSEWU",
          uvs={s: unit.uv(0, 0, 1.9, 0.85) for s in "EW"} | {"U": p["steel"].uv()})


def fittings(k, p):
    for x, z in ISLANDS:
        k.box(x - 1.7, x + 1.7, FLOOR, FLOOR + 0.32, z - 0.65, z + 0.65, p["plinth"].uv(), "NSEWU",
              uvs={"U": p["shelf"].uv(), "E": p["plinth"].uv(0, 0, 1.3, 0.32), "W": p["plinth"].uv(0, 0, 1.3, 0.32)})
        k.box(x - 1.55, x + 1.55, FLOOR + 0.32, FLOOR + 1.12, z - 0.21, z + 0.21, p["pegs"].uv(), "NSEW",
              uvs={s: p["shelf"].uv() for s in "EW"})
        k.box(x - 1.41, x + 1.41, FLOOR + 1.12, FLOOR + 1.42, z - 0.18, z + 0.18, p["stack"].uv(), "NSEWU",
              uvs={"U": p["stacktop"].uv(), "E": p["shelf"].uv(), "W": p["shelf"].uv()})
    c = p["counterf"]
    k.box(-3.8, 3.8, FLOOR, FLOOR + 0.98, -2.35, -1.45, c.uv(), "NSEW", uvs={s: c.uv(0, 0, 0.9, 1.0) for s in "EW"})
    k.box(-3.9, 3.9, FLOOR + 0.98, FLOOR + 1.06, -2.42, -1.38, p["alu"].uv(), "NSEWU", uvs={"U": p["countert"].uv()})
    r = p["rack"]
    for x in (-4.0, 2.0):
        k.box(x - 2.2, x + 2.2, FLOOR, FLOOR + 2.10, -6.325, -5.475, r.uv(), "NSEWU",
              uvs={"E": r.uv(0, 0, 0.85, 2.1), "W": r.uv(0, 0, 0.85, 2.1), "U": p["steel"].uv()})


def inside(k, p):
    k.start_inside()
    k.up(-IX, IX, IN, IF, FLOOR + 0.012, p["floor"].uv(), us=(0.33, 0.67), vs=(0.5,))
    k.up(-1.3, 1.3, IF, F, FLOOR + 0.012, p["concrete"].uv())
    k.up(REAR[0] - 1.0, REAR[0] + 1.0, N, IN, FLOOR + 0.012, p["concrete"].uv())
    k.down(-IX, IX, IN, IF, CEIL, p["ceiling"].uv(), us=(0.33, 0.67))
    p["inwest"].flat(k, -IX, IN, IF, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IF, FLOOR, CEIL)
    p["infront"].holed(k, IF, [DOOR])
    p["inback"].holed(k, IN, [REAR])
    p["partition"].holed(k, -3.69, [STOCK])
    p["stock"].holed(k, -3.91, [STOCK])
    lamp = p["lamp"].uv()
    for x in (-9.0, 0.0, 9.0):
        for z in (-1.0, 3.5):
            k.down(x - 1.2, x + 1.2, z - 0.33, z + 0.33, CEIL - 0.03, lamp)
    for x in (-1.25, 1.25):
        oh.leaf(k, p["glassdoor"], "z", x, 5.21, 6.27, FLOOR + 0.02, 2.42, 0.03, 5.21)
    for x in (-11.46, -9.54):
        oh.leaf(k, p["stockdoor"], "z", x, -7.67, -6.77, FLOOR + 0.01, 2.31, 0.03, -6.77)
    fittings(k, p)


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    if not far:
        edge = p["concrete"].uv()
        k.up(-X, X, F, S, FLOOR, p["apron"].uv())
        k.south(-X, X, BOT, FLOOR, S, edge)
        k.east(F, S, BOT, FLOOR, X, edge)
        k.west(F, S, BOT, FLOOR, -X, edge)
        alu = p["alu"].uv()
        oh.jambs(k, alu, "south", -1.3, 1.3, FLOOR, 2.47, F, T)
        oh.jambs(k, alu, "north", REAR[0] - 1.0, REAR[0] + 1.0, FLOOR, 2.37, N, T)
        oh.jambs(k, p["door"].uv(), "south", STOCK[0] - 1.1, STOCK[0] + 1.1, FLOOR, 2.37, -3.69, 0.22)
        inside(k, p)
    else:
        k.south(-X, X, BOT, FLOOR, S, p["concrete"].uv())
        k.up(-X, X, F, S, FLOOR, p["apron"].uv())
    oh.bake(k, strength=0.25 if far else 0.55, inset=1.5 if far else 0.8, inside=None if far else fs.inside_light(IX, IN, IF, CEIL))
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_medical_supply", {"": STYLE}, paint, model, "The painted medical supply shop.")
