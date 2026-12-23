"""The painted shoe outlet: today's `kit_shoe_outlet` (30 x 20 m, parapet 6.20 m, the entry's raised front 7.30 m) drawn the
painted way. A discount shoe place off the highway: pairs on stands the length of both windows, the sale painted on
cards, racks of boxes inside and flattened cartons out back.

Same doors (front, rear, and the stock room's), racks, benches, checkout and solid shape as today's model, which is not
changed. Block, stripes, windows, the blank sign panel and everything stacked out back are paint. It has a far copy,
<name>_far.

Run with:  python3 art/build.py kit_shoe_outlet_painted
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

X, N, S, T = 15.0, -10.0, 10.0, 0.32
BOT, FLOOR, CEIL, ROOF, TOP, TOWER = -0.45, 0.06, 4.55, 4.77, 6.20, 7.30
IX, IN, IS = X - T, N + T, S - T
TW = 4.30                                  # half the raised front
WIN = (2.20, 13.40, 0.56, 3.45)            # one long window: from, to (either side of the middle), sill, head
DOOR, REAR, STOCK = (0.0, 2.40, FLOOR, 2.51), (0.0, 1.60, FLOOR, 2.31), (0.0, 2.20, FLOOR, 2.41)
RACKS = (-12.20, -8.40, -3.60, 3.60, 8.40, 12.20)
BENCHES = tuple((x, z) for x in (-6.0, 6.0) for z in (2.8, -1.6))

STYLE = dict(seed=9121, trim="#e2ddd2", block="#c6b9a3", stucco="#eee7d8", orange="#c45a28", teal="#26545e", frame="#4a443c")
SHOES = ("#6b3f24", "#232426", "#b53f32", "#e6e2d6", "#2f5f87", "#c9a066", "#4a5a3a")


# ------------------------------------------------------------------ what is sold
def shoe(q, x, y, colour, boot=False, way=1, k=1.0):
    """One shoe seen from the side, its sole at y."""
    pts = [(0, 0.04), (0.50, 0.04), (0.52, 0.13), (0.34, 0.17), (0.22, 0.25), (0.02, 0.24)]
    if boot:
        pts = [(0, 0.04), (0.50, 0.04), (0.52, 0.15), (0.27, 0.19), (0.24, 0.46), (0.02, 0.46)]
    q.fill(colour, q.poly([(x + way * a * k, y + b * k) for a, b in pts]))
    a, b = sorted((x, x + way * 0.52 * k))
    q.fill("#3a2a1c" if colour != "#e6e2d6" else "#9a9484", q.box(a, y, b, y + 0.055 * k))
    q.light(q.line(x + way * 0.08 * k, y + 0.19 * k, x + way * 0.38 * k, y + 0.12 * k, 0.03), "#ffffff", 0.35)


def stands(kind):
    def show(q, x0, y0, x1, y1):
        q.fill("#efe7d6", q.box(x0, y0 + 0.9, x1, y1), 0.35)
        for row, (y, inset) in enumerate(((y0 + 0.02, 0.3), (y0 + 0.85, 0.9), (y0 + 1.55, 0.5))):
            x, i = x0 + inset, row * 3 + kind
            while x < x1 - 3.1 if row else x < x1 - 1.0:
                if row:
                    q.fill("#8a6a44", q.box(x - 0.05, y - 0.08, x + 0.66, y))
                    q.fill("#4a3624", q.box(x + 0.26, y - 0.45 - 0.3 * (row == 2), x + 0.34, y - 0.08), 0.8)
                else:
                    carton_w = 0.6
                    q.fill(("#b53f32", "#2f5f87", "#d49a2a", "#e6e2d6")[i % 4], q.box(x, y, x + carton_w, y + 0.22))
                    y_ = y + 0.22
                shoe(q, x + 0.05, y if row else y_, SHOES[(i * 3) % len(SHOES)], boot=(i % 4 == 1 and kind == 1), way=1, k=1.05)
                x += 1.05
                i += 1
        if kind == 0:
            card(q, "BUY ONE PAIR/SECOND HALF OFF", x1 - 1.65, y0 + 1.75, 2.7, 0.85, "#e8c53a", "#5a2418")
            card(q, "SALE", x1 - 1.5, y0 + 0.75, 1.5, 0.6, "#c0432c", "#fff0d0")
        else:
            card(q, "WORK BOOTS/ALL SIZES", x1 - 1.65, y0 + 1.75, 2.6, 0.85)
            card(q, "NEW FOR SCHOOL", x1 - 1.6, y0 + 0.75, 2.4, 0.5, "#e8c53a", "#5a2418")
    return show


# ------------------------------------------------------------------ outside
def walls(w, a0, a1, upper=True):
    r = w.r
    if upper:
        op.plaster(r, STYLE["stucco"])
    base = w.box(a0, a1, BOT, 4.08 if upper else TOP)
    r.fill(STYLE["block"], base)
    course = ((r.Y + w.y0) / 0.30) % 1 < 0.08
    joint = ((r.X + 0.4 * (((r.Y + w.y0) / 0.30).astype(int) % 2)) / 0.8) % 1 < 0.03
    r.shade(base * (course | joint), SOOT, 0.45)
    r.shade(base * r.noise(0.8, 0.3, 2), STAIN, 0.3)
    r.shade(base * r.noise(0.05, 0.05, 1), SOOT, 0.2)
    w.band(TOP - 0.1, TOP + 0.12, "#b8bfc4")
    fs.footing(w, a0, a1, BOT, FLOOR)


def front(w):
    r = w.r
    walls(w, -X, X)
    r.fill(STYLE["stucco"], w.box(-TW, TW, 5.9, TOWER) , 1.0)
    for a in (-TW, TW - 0.14):
        r.shade(w.box(a, a + 0.14, TOP, TOWER), SOOT, 0.4)
    w.band(4.08, 4.28, STYLE["orange"])
    w.band(5.86, 6.04, STYLE["teal"])
    w.band(TOWER - 0.23, TOWER, STYLE["orange"], -4.4, 4.4)
    q = w.cut(-11.0, 11.0, 4.425, 5.675, "sign panel")                  # blank: the shop's name goes on it
    q.fill(STYLE["teal"])
    q.fill("#f6f2e8", q.box(0.10, 0.10, q.mw - 0.10, q.mh - 0.10))
    q.mottle(1.5, 0.5, 0.05)
    for x in (1.1, 7.7, 13.6, 20.4):
        q.drip(x, q.mh - 0.10, 0.75, 0.1, STAIN, 0.28)
    for i, a in enumerate((-WIN[1], WIN[0])):
        fs.showwindow(w, a, a + 11.2, WIN[2], WIN[3], "show window %d" % (i + 1), STYLE["frame"], 3, stands(i), warm=0.5, back="#8a6a4a")
        r.shade(w.box(a - 0.1, a + 11.3, WIN[3] + 0.08, WIN[3] + 0.22), SOOT, 0.4)
        w.band(0.42, 0.56, STYLE["trim"], a - 0.12, a + 11.32)
    w.doorway(DOOR[0], DOOR[1], DOOR[2], DOOR[3], STYLE, "front doorway", hall="#8a7458")
    q = w.cut(-1.28, 1.28, 2.69, 3.46, "transom")
    q.fill(STYLE["frame"])
    op.pane(q, 0.08, 0.08, 2.48, 0.69, warm=0.6)
    q.letters("WALK IN", 1.28, 0.27, 0.24, "#f6edd2", thick=0.22, thin=0.15, serif=False, shade="#1d1a18")
    for a in (-14.2, 14.2):
        x, y = w.x(a), 2.6 - BOT
        r.light(r.oval(x, y, 0.5, 0.8, 0.9), "#ffd890", 0.35)
        r.fill("#3a3128", r.box(x - 0.13, y - 0.3, x + 0.13, y + 0.3))
        r.fill("#ffe6a6", r.box(x - 0.08, y - 0.22, x + 0.08, y + 0.2))
    for x in (-13.0, -6.0, 8.0, 12.5):
        r.drip(w.x(x), TOP - 0.1 - BOT, r.rng.uniform(0.6, 1.3), 0.14, STAIN, 0.3)


def side(w, east):
    r = w.r
    walls(w, N, S, False)
    w.band(4.08, 4.28, STYLE["orange"])
    w.band(5.86, 6.04, STYLE["teal"])
    x = w.x(1.0)
    r.fill(STYLE["teal"], r.box(x - 5.0, 1.55 - BOT, x + 5.0, 3.55 - BOT), 0.92)
    r.raised(x - 5.0, 1.55 - BOT, x + 5.0, 3.55 - BOT, 0.09)
    r.letters("SHOES" if east else "BOOTS", x - 1.2, 2.05 - BOT, 1.05, "#f6f2e8", thick=0.22, thin=0.14, serif=False, shade="#c45a28")
    shoe(r, x + 2.4, 2.1 - BOT, "#c9a066", boot=not east, k=4.0 if east else 2.6)
    r.fill(STYLE["teal"], oh.ramp(r.noise(0.25, 0.2), 0.68, 0.85) * w.box(-4, 6, 1.6, 3.5), 0.0)
    r.fill(STYLE["block"], oh.ramp(r.noise(0.2, 0.18), 0.66, 0.84) * w.box(-4, 6, 1.55, 3.55), 0.6)
    if not east:
        fs.meters(w, -6.6, BOT, 2)
    else:
        oh.ivy(w, -9.9, -7.4, FLOOR, 3.4)
    w.pipe(-9.6 if east else -8.6, 0.1, TOP - 0.2, "#b8bfc4", 0.14)
    for z in (-8.0, -4.4, 3.6, 8.2):
        r.drip(w.x(z), TOP - 0.1 - BOT, r.rng.uniform(0.8, 1.8), 0.16, STAIN, 0.3)


def rear(w):
    r = w.r
    walls(w, -X, X, False)
    w.band(5.86, 6.04, STYLE["teal"])
    y = lambda v: v - BOT
    w.doorway(REAR[0], REAR[1], REAR[2], REAR[3], STYLE, "rear doorway", hall="#5a5048")
    card(r, "DELIVERIES RING BELL", w.x(0.0), y(2.8), 2.8, 0.45, "#e9e2cc", "#2b2825", tape=False)
    q = w.cut(7.95, 11.05, FLOOR, 2.95, "freight door")
    q.fill("#565d62")
    m = q.box(0.15, 0, 2.95, 2.75)
    q.fill("#747c84", m)
    q.shade(m * ((q.Y / 0.14) % 1 < 0.18), NIGHT, 0.5)
    q.light(m * ((q.Y / 0.14) % 1 > 0.8), "#ffffff", 0.2)
    q.fill(DARK, q.box(1.4, 0.35, 1.7, 0.45))
    q.shade(m * q.noise(0.6, 0.3) * (1 - oh.ramp(q.Y, 0.2, 1.2)), STAIN, 0.6)
    # a stack of shoe boxes off the truck, on its skid
    x = w.x(5.2)
    r.fill("#7a5a34", r.box(x - 1.35, y(FLOOR), x + 1.35, y(0.2)))
    for row, n in enumerate((6, 6, 5, 3)):
        for i in range(n):
            a = x - 1.3 + i * 0.43 + 0.06 * (row % 2)
            fs.carton(r, a, y(0.2 + row * 0.27), 0.40, 0.25, SHOES[(i + row * 2) % len(SHOES)] if (i + row) % 3 else "#b08b5a")
    # the bin, the bales
    x = w.x(-8.6)
    r.shade(r.box(x - 1.3, y(FLOOR), x + 1.55, y(1.55)), NIGHT, 0.45)
    r.fill("#3d5a44", r.box(x - 1.4, y(0.2), x + 1.35, y(1.65)))
    r.fill("#2a3d30", r.box(x - 1.5, y(1.6), x + 1.45, y(1.8)))
    for dx in (-0.9, -0.2, 0.5):
        r.raised(x + dx - 0.2, y(0.45), x + dx + 0.4, y(1.4), 0.05)
    r.shade(r.box(x - 1.4, y(0.2), x + 1.35, y(1.65)) * r.noise(0.3, 0.3), RUST, 0.6)
    for dx in (-1.1, 1.05):
        r.fill(DARK, r.oval(x + dx, y(0.17), 0.14, 0.14))
    for i, a in enumerate((-4.4, -5.5, -4.9)):
        x, b = w.x(a), y(FLOOR + (0.62 if i == 2 else 0))
        r.fill("#b08b5a", r.box(x - 0.5, b, x + 0.5, b + 0.6))
        r.shade(r.box(x - 0.5, b, x + 0.5, b + 0.6) * ((r.Y / 0.07) % 1 < 0.3), SOOT, 0.45)
        for dx in (-0.25, 0.25):
            r.fill("#3a3a36", r.box(x + dx - 0.015, b, x + dx + 0.015, b + 0.6))
    fs.meters(w, 13.2, BOT, 2)
    oh.lantern(w, -2.0, 2.6)
    oh.lantern(w, 11.8, 2.9)
    for a in (-14.6, -11.6, 2.6, 14.6):
        w.pipe(a, 0.1, TOP - 0.2, "#8f938f", 0.14)
    for a in (-13.0, -7.0, -3.0, 4.0, 8.0, 12.0):
        r.drip(w.x(a), y(TOP - 0.1), r.rng.uniform(0.9, 2.6), 0.2, STAIN, 0.4)
    r.shade((1 - oh.ramp(r.Y, 0.5, 2.2)) * (0.3 + 0.7 * r.noise(0.9, 0.5)), STAIN, 0.45)


# ------------------------------------------------------------------ indoors
def outlet_wall(w):
    r = w.r
    r.fill("#f0ece2")
    r.mottle(2.0, 1.4, 0.05)
    w.band(FLOOR, 0.22, STYLE["teal"])
    w.band(3.35, 3.52, STYLE["orange"])
    r.shade(oh.ramp(r.Y, r.mh - 0.7, r.mh), STAIN, 0.28)


def boxwall(w, a0, a1, rows=(0.35, 0.95, 1.55, 2.15)):
    b0, b1 = w.span(a0, a1)
    fs.shelves(w.r, b0, b1, rows, ("#b53f32", "#2f5f87", "#d49a2a", "#e6e2d6"), "#8a8478")


def indoors(s, p):
    for way, name, east in (("east", "inwest", False), ("west", "ineast", True)):
        w = p[name] = Wall(s, way, IN, IS, FLOOR, CEIL, 384, "east wall indoors" if east else "west wall indoors")
        outlet_wall(w)
        for a in (-9.3, -4.9) + (-0.5, 3.9):
            boxwall(w, a, a + 4.0)
        card(w.r, "MENS" if east else "WOMENS", w.x(-1.0), 3.95, 2.0, 0.55, "#26545e", "#f6f2e8", tape=False)
        card(w.r, "KIDS" if east else "CLEARANCE", w.x(7.9), 2.7, 1.8, 0.55, "#c0432c", "#fff0d0", tape=False)
        x = w.x(7.9)
        for i in range(3):
            w.r.fill("#8a8478", w.r.box(x - 1.0, 0.7 + i * 0.55, x + 1.0, 0.75 + i * 0.55))
            for k in range(2):
                shoe(w.r, x - 0.8 + k * 0.95, 0.75 + i * 0.55, SHOES[(i * 2 + k) % len(SHOES)], k=1.1)
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 640, "front wall indoors")
    outlet_wall(w)
    for i, a in enumerate((-WIN[1], WIN[0])):
        fs.daywindow(w, a, a + 11.2, WIN[2], WIN[3], "front window indoors %d" % (i + 1), STYLE["frame"], 3)
    fs.daywindow(w, -1.2, 1.2, 2.61, 3.30, "transom indoors", STYLE["frame"], 2)
    card(w.r, "THANK YOU", w.x(0.0), 3.75, 2.0, 0.42, "#f6f2e8", "#c45a28", tape=False)
    w = p["partition"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 640, "partition from the floor")
    outlet_wall(w)
    for a in (-14.0, -9.2, 4.4, 9.2):
        boxwall(w, a, a + 4.4)
    for a in (-3.0, 3.0):
        x = w.x(a)
        w.r.fill("#cfe0e4", w.r.box(x - 0.6, 0.15, x + 0.6, 2.3))
        w.r.light(w.r.line(x - 0.35, 0.4, x + 0.25, 2.0, 0.22), "#ffffff", 0.6)
        w.r.raised(x - 0.6, 0.15, x + 0.6, 2.3, 0.07, sunk=True)
    card(w.r, "STOCK ROOM", w.x(0.0), 2.85, 1.9, 0.4, "#26545e", "#f6f2e8", tape=False)
    w = p["stock"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 384, "partition from the stock room")
    outlet_wall(w)
    for a in (-13.5, -7.5, 2.5, 8.5):
        boxwall(w, a, a + 5.0)
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 384, "back wall indoors")
    outlet_wall(w)
    for a in (-14.2, 1.6):
        boxwall(w, a, a + 5.8, (0.5, 1.3, 2.1, 2.9))
    r = w.r
    a, b = w.span(8.1, 10.9)
    r.fill("#747c84", r.box(a, 0, b, 2.75))
    r.shade(r.box(a, 0, b, 2.75) * ((r.Y / 0.14) % 1 < 0.18), NIGHT, 0.5)
    r = p["floor"] = s.place(384, 254, 2 * IX, IS - IN, name="showroom floor")    # y runs from the front to the back
    r.fill("#827c72")
    r.mottle(0.25, 0.25, 0.14)
    r.shade(r.noise(2.5, 2.5), STAIN, 0.2)
    r.fill("#b6956c", r.box(IX - 2.1, IS - 9.4, IX + 2.1, r.mh))
    r.shade(r.box(IX - 2.1, IS - 9.4, IX + 2.1, r.mh) * (((r.X / 0.2) % 1 < 0.09) | ((r.Y / 1.7 + np.floor(r.X / 0.2) * 0.37) % 1 < 0.03)), STAIN, 0.6)
    r.fill("#8e8d87", r.box(0, IS + 5.4, r.mw, r.mh))
    for x, z in BENCHES:                                                # the little floor mirrors
        y = IS - z
        r.fill("#c9dde2", r.box(x + IX - 0.6, y - 1.0, x + IX + 0.6, y - 0.62))
        r.raised(x + IX - 0.6, y - 1.0, x + IX + 0.6, y - 0.62, 0.06)
    r.shade(r.oval(IX, 0.5, 2.2, 1.6, 0.8), STAIN, 0.45)
    r = p["ceiling"] = s.place(96, 62, 2 * IX, IS - IN, name="ceiling")
    r.fill("#e8e4d8")
    r.shade(((r.X / 1.2) % 1 < 0.07) | ((r.Y / 1.2) % 1 < 0.09), "#8a8268", 0.45)


def fixtures(s, p):
    for n in (0, 1):                                                    # two racks' worth of boxes, so no two neighbours match
        r = p["rack%d" % n] = s.place(256, 50, 8.4, 1.64, name="shoe rack %d" % (n + 1))
        r.fill("#4a443c")
        for row, y in enumerate((0.10, 0.56, 1.02)):
            x, i = 0.08, row + n * 2
            while x < 8.0:
                c = ("#b53f32", "#2f5f87", "#d49a2a", "#e6e2d6")[(i * (n + 1)) % 4]
                r.fill(c, r.box(x, y, x + 0.54, y + 0.24))
                r.fill("#f6f2e8", r.box(x + 0.18, y + 0.07, x + 0.36, y + 0.17))
                r.shade(r.box(x, y, x + 0.54, y + 0.04), NIGHT, 0.5)
                if i % 3 == 0:
                    shoe(r, x + 0.02, y + 0.24, SHOES[(i + row) % len(SHOES)], k=0.95)
                x += 0.60
                i += 1
            r.fill("#d8d3c8", r.box(0, y - 0.05, r.mw, y))
        r.fill("#d8d3c8", r.box(0, 1.56, r.mw, 1.64))
        for x in (0.0, 2.75, 5.55, 8.32):
            r.fill("#d8d3c8", r.box(x, 0, x + 0.08, 1.64))
    r = p["racktop"] = s.place(16, 128, 0.94, 8.4, name="rack top")
    r.fill("#d8d3c8")
    for i in range(14):
        r.fill(("#b53f32", "#2f5f87", "#d49a2a", "#e6e2d6")[(i * 3) % 4], r.box(0.14, 0.2 + i * 0.58, 0.80, 0.66 + i * 0.58))
    r = p["rackend"] = s.place(20, 36, 0.94, 1.64, name="rack end")
    r.fill("#d8d3c8")
    card(r, "7 TO 12", 0.47, 1.2, 0.8, 0.35, "#c0432c", "#fff0d0", tape=False)
    r.shade(r.box(0, 0, r.mw, 0.12), NIGHT, 0.5)
    r = p["benchw"] = s.place(56, 10, 2.2, 0.36, name="bench frame")
    r.fill("#6b4b32")
    r.shade(r.box(0.2, 0, 2.0, 0.26), NIGHT, 0.6)
    r = p["cush"] = s.place(56, 20, 2.26, 0.74, name="bench cushion")
    r.fill("#26545e")
    r.shade((r.X / 0.565) % 1 < 0.05, NIGHT, 0.6)
    r.light(r.box(0.1, 0.2, 2.16, 0.55, 0.15), "#cfe6e6", 0.2)
    r = p["plinthf"] = s.place(200, 16, 9.6, 0.56, name="window riser")
    r.fill("#6b4b32")
    r.shade((r.X / 0.8) % 1 < 0.04, NIGHT, 0.5)
    r.fill("#d49a2a", r.box(0, 0.44, r.mw, 0.49))
    r = p["plintht"] = s.place(200, 20, 9.6, 0.85, name="window riser top")
    r.fill("#8a6a44")
    for i in range(16):
        x = 0.25 + i * 0.58
        c = SHOES[(i * 3) % len(SHOES)]
        for dy in (0.0, 0.22):
            r.shade(r.oval(x + 0.04, 0.3 + dy + 0.03 * (i % 2), 0.2, 0.09), NIGHT, 0.4)
            r.fill(c, r.oval(x, 0.34 + dy + 0.03 * (i % 2), 0.2, 0.085))
            r.fill("#2a1c10", r.oval(x - 0.07, 0.34 + dy + 0.03 * (i % 2), 0.08, 0.05))
    r = p["counterf"] = s.place(96, 24, 4.6, 1.0, name="checkout front")
    r.fill("#4c433c")
    for x in (0.12, 1.62, 3.12):
        r.raised(x, 0.18, x + 1.36, 0.82, 0.05, sunk=True)
    r.fill(STYLE["orange"], r.box(0, 0.86, r.mw, 0.94))
    r.shade(r.box(0, 0, r.mw, 0.11), NIGHT, 0.6)
    card(r, "CHECKOUT", 2.3, 0.5, 2.2, 0.36, "#f6f2e8", "#26545e", tape=False)
    r = p["countert"] = s.place(96, 22, 4.76, 1.02, name="checkout top")
    r.fill("#e2ddd2")
    r.fill("#2a2c2e", r.box(0.9, 0.3, 1.5, 0.8))
    r.fill("#b53f32", r.box(2.2, 0.25, 2.8, 0.7))
    r.fill("#f8f6ec", r.box(3.2, 0.2, 3.6, 0.8))
    r = p["shelving"] = s.place(144, 42, 7.6, 2.2, name="stock shelving")
    r.fill("#4a443c")
    fs.shelves(r, 0.02, 7.58, (0.12, 0.82, 1.52), ("#b53f32", "#2f5f87", "#b08b5a", "#e6e2d6"), "#747c84")
    r = p["unit"] = s.place(56, 22, 2.2, 0.85, name="roof unit side")
    r.fill("#747c84")
    for i in range(6):
        r.fill("#33383b", r.box(0.2, 0.12 + i * 0.11, 1.3, 0.17 + i * 0.11))
    r.fill("#33383b", r.oval(1.75, 0.43, 0.28, 0.28))
    r = p["door"] = s.place(24, 56, 0.96, 2.30, name="stock door")
    r.fill(STYLE["teal"])
    r.raised(0.1, 0.1, 0.86, 1.0, 0.04, sunk=True)
    op.pane(r, 0.24, 1.35, 0.72, 1.95, lights=False)
    r = p["glassdoor"] = s.place(28, 60, 1.00, 2.38, name="glass door")
    r.fill("#3a3530")
    op.pane(r, 0.08, 0.14, 0.92, 2.30, warm=0.3, lights=False)
    r.fill("#b8bfc4", r.box(0.08, 1.02, 0.92, 1.10))
    r = p["eyebrow"] = s.place(96, 8, 5.2, 0.22, name="entry canopy edge")
    r.fill(STYLE["teal"])
    r.light(r.box(0, 0.17, r.mw, 0.22), "#ffffff", 0.35)
    r = p["step"] = s.place(64, 16, 5.2, 0.7, name="under the entry canopy")
    r.fill("#1f444c")
    r.fill("#fff6e0", r.box(1.8, 0.2, 3.4, 0.5))
    p.update(oh.swatches(s, dict(steel="#747c84", lamp="#fff6e0", concrete="#8e8d87", alu="#b8bfc4", plaster="#f0ece2",
                                 orange=STYLE["orange"], wood="#6b4b32", teal=STYLE["teal"])))


def paint(st, png):
    s = Sheet(1024, 1408, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -X, X, BOT, TOWER, 930, "front")
    front(p["front"])
    p["back"] = Wall(s, "north", -X, X, BOT, TOP + 0.12, 768, "back")
    rear(p["back"])
    for way in ("east", "west"):
        p[way] = Wall(s, way, N, S, BOT, TOP + 0.12, 500, way + " side")
        side(p[way], way == "east")
    p["roof"] = fs.roofpaint(s, 2 * IX, IS - IN, 192, 4)
    p["parapet"] = fs.parapet_paint(s, 2 * IX, TOP - ROOF)
    indoors(s, p)
    fixtures(s, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shell(k, p, far):
    p["front"].holed(k, S, () if far else [DOOR], top=TOP)
    p["front"].flat(k, S + 0.04, -TW, TW, TOP, TOWER)
    p["back"].holed(k, N, () if far else [REAR], top=TOP)
    p["east"].flat(k, X, N, S, BOT, TOP)
    p["west"].flat(k, -X, N, S, BOT, TOP)
    par = p["parapet"]
    k.up(-IX, IX, IN, IS, ROOF, p["roof"].uv())
    fs.coping(k, p["alu"].uv(), -X, X, N, S, TOP)
    fs.parapet_inside(k, par, -IX, IX, IN, IS, ROOF, TOP)
    k.box(-TW, TW, TOP, TOWER, S - 0.36, S + 0.04, par.uv(), "NEW", uvs={"E": par.uv(0, 0, 0.6, 1.0), "W": par.uv(0, 0, 0.6, 1.0)})
    k.up(-4.4, 4.4, S - 0.42, S + 0.10, TOWER, p["orange"].uv())
    unit = p["unit"]
    k.box(-7.1, -4.9, ROOF, ROOF + 0.88, -4.9, -3.1, unit.uv(), "SN" if far else "NSEWU",
          uvs={s: unit.uv(0, 0, 1.8, 0.85) for s in "EW"} | {"U": p["steel"].uv()})
    e = p["eyebrow"]
    end = e.uv(0, 0, 0.7, 0.22)
    k.box(-2.6, 2.6, 3.54, 3.76, S, S + 0.70, e.uv(), "SEWUD", uvs={"E": end, "W": end, "U": p["teal"].uv(), "D": p["step"].uv()})


def fittings(k, p):
    end = p["rackend"].uv()
    for i, x in enumerate(RACKS):
        r = p["rack%d" % (i % 2)].uv()
        k.box(x - 0.47, x + 0.47, FLOOR, FLOOR + 1.64, -3.60, 4.80, r, "NSEWU", uvs={"N": end, "S": end, "U": p["racktop"].uv()})
    b, c = p["benchw"], p["cush"]
    for x, z in BENCHES:
        k.box(x - 1.10, x + 1.10, FLOOR, FLOOR + 0.39, z - 0.34, z + 0.34, b.uv(), "NSEW",
              uvs={s: b.uv(0, 0, 0.68, 0.36) for s in "EW"})
        k.box(x - 1.13, x + 1.13, FLOOR + 0.39, FLOOR + 0.49, z - 0.37, z + 0.37, p["teal"].uv(), "NSEWU", uvs={"U": c.uv()})
    for x in (-7.8, 7.8):
        f = p["plinthf"]
        k.box(x - 4.8, x + 4.8, FLOOR, FLOOR + 0.56, 8.705, 9.555, f.uv(), "NEWU",
              uvs={"E": f.uv(0, 0, 0.85, 0.56), "W": f.uv(0, 0, 0.85, 0.56), "U": p["plintht"].uv()})
    f = p["counterf"]
    k.box(-13.50, -8.90, FLOOR, FLOOR + 0.98, 6.16, 7.04, f.uv(), "NSEW", uvs={s: f.uv(0, 0, 0.9, 1.0) for s in "EW"})
    k.box(-13.58, -8.82, FLOOR + 0.98, FLOOR + 1.06, 6.09, 7.11, p["alu"].uv(), "NSEWU", uvs={"U": p["countert"].uv()})
    r = p["shelving"]
    for x in (-8.0, 8.0):
        k.box(x - 3.8, x + 3.8, FLOOR, FLOOR + 2.20, -8.25, -7.35, r.uv(), "NSEWU",
              uvs={"E": r.uv(0, 0, 0.9, 2.2), "W": r.uv(0, 0, 0.9, 2.2), "U": p["steel"].uv()})


def inside(k, p):
    k.start_inside()
    k.up(-IX, IX, IN, IS, FLOOR + 0.012, p["floor"].uv(), us=(0.33, 0.67), vs=(0.33, 0.67))
    k.down(-IX, IX, IN, IS, CEIL, p["ceiling"].uv(), us=(0.33, 0.67))
    p["inwest"].flat(k, -IX, IN, IS, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IS, FLOOR, CEIL)
    p["infront"].holed(k, IS, [DOOR])
    p["inback"].holed(k, IN, [REAR])
    p["partition"].holed(k, -5.29, [STOCK])
    p["stock"].holed(k, -5.51, [STOCK])
    lamp = p["lamp"].uv()
    for x in (-9.0, 0.0, 9.0):
        for z in (-2.0, 4.2):
            k.down(x - 1.2, x + 1.2, z - 0.33, z + 0.33, CEIL - 0.03, lamp)
    for x in (-1.15, 1.15):
        oh.leaf(k, p["glassdoor"], "z", x, 8.64, 9.64, FLOOR + 0.02, 2.45, 0.03, 8.64)
    for x in (-1.05, 1.05):
        oh.leaf(k, p["door"], "z", x, -6.42, -5.46, FLOOR + 0.01, 2.36, 0.03, -6.42)
    for x in (-0.76, 0.76):
        oh.leaf(k, p["door"], "z", x, IN + 0.02, IN + 0.80, FLOOR + 0.01, 2.26, 0.03, IN + 0.80)
    fittings(k, p)


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    if not far:
        alu = p["alu"].uv()
        oh.jambs(k, alu, "south", -1.2, 1.2, FLOOR, 2.51, S, T)
        oh.jambs(k, alu, "north", -0.8, 0.8, FLOOR, 2.31, N, T)
        oh.jambs(k, p["teal"].uv(), "south", -1.1, 1.1, FLOOR, 2.41, -5.29, 0.22)
        inside(k, p)
    oh.bake(k, strength=0.25 if far else 0.55, inset=1.5 if far else 0.8, inside=None if far else fs.inside_light(IX, IN, IS, CEIL))
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_shoe_outlet", {"": STYLE}, paint, model, "The painted shoe outlet.")
