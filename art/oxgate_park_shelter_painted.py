"""The park shelter house, painted: a 1936 limestone and timber pavilion, a hearth at one end and the concession at the other.

Run with:  python3 art/build.py oxgate_park_shelter_painted
Today's size, openings, rooms and solid shape (art/oxgate_park_shelter.py), on art/lib/oc_trade.py. Courses, shingles,
soot, carved initials and the park crew's notices are paint; the posts, braces, tables and grills are thin rails.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

STONE, DARK = "#c9bfa6", "#a69c87"
F, EAVE, RIDGE = 0.05, 3.00, 5.35
ROOF = (-5.65, 6.15, -4.6, 4.6)
TOP = (-2.35, 2.85, -0.06, 0.06)
POSTS = [(x, z) for x in (-4.35, -1.40) for z in (-3.90, 3.90)]
TABLES = [(x, z) for x in (-2.85, 0.05) for z in (-1.75, 1.75)]
FRONT_HOLES = [(2.85, 1.70, 0.98, 2.02), (4.80, 1.20, F, F + 2.20)]
BACK_HOLES = [(2.85, 1.10, F, F + 2.15)]


def paint(s, st):
    p = {}

    def stone(name, mw, mh, px=56, soot=False):
        r = ot.block(s, name, mw, mh, px)
        op.stone(r, STONE, 0.3, 0.72, vary=0.05, chance=0.4)
        r.mottle(1.2, 0.8, 0.12)
        ot.foot(r, 0.45)
        r.fill("#8c846f", r.box(0, 0.58, mw, 0.63), 0.8)            # the water table course
        r.shade(r.box(0, 0, mw, 0.58), "#7a7060", 0.3)
        return r

    p["front"] = r = stone("front wall", 4.2, 2.95)
    ot.under(r, 0.45, 0.45)
    r.fill("#4a3624", r.box(0.54, 2.29, 1.96, 2.75))                 # over the hatch: a blank menu board
    r.fill("#e8e0c8", r.box(0.60, 2.34, 1.90, 2.70))
    r.fill("#4a3624", r.box(2.88, 2.43, 3.52, 2.69))                 # and a blank restroom plate
    r.fill("#dfe4e0", r.box(2.93, 2.47, 3.47, 2.65))
    r.fill("#8c846f", r.box(2.51, 2.25, 3.89, 2.37))                 # the door's lintel
    r.fill("#8c846f", r.box(0.33, 2.02, 2.17, 2.2))
    for k in range(5):                                               # tape and torn league notices beside the hatch
        x = 0.06 + 0.07 * (k % 3)
        r.fill(["#e6dcc0", "#c9d6c0", "#e0b8a0"][k % 3], r.box(x, 1.1 + 0.17 * k, x + 0.16, 1.3 + 0.17 * k), 0.8)
    p["back"] = r = stone("back wall", 4.2, 2.95, 48)
    ot.under(r, 0.45, 0.45)
    r.fill("#8c846f", r.box(2.31, 2.2, 3.59, 2.32))
    r.fill("#2f4636", r.box(1.1, 1.25, 1.85, 1.8))                   # the park crew's own board
    r.fill("#d8d2ba", r.box(1.17, 1.32, 1.78, 1.73), 0.9)
    p["east"] = r = stone("east wall", 7.8, 2.95, 44)
    ot.under(r, 0.45, 0.45)
    for x in (2.25, 5.55):                                           # the high frosted windows
        r.fill("#4a3624", r.box(x - 0.66, 1.95, x + 0.66, 2.65))
        r.fill("#8ba4ac", r.box(x - 0.54, 2.01, x + 0.54, 2.59))
        r.light(r.line(x - 0.45, 2.05, x + 0.1, 2.55, 0.14, 0.1), alpha=0.3)
        r.fill("#4a3624", r.box(x - 0.02, 2.01, x + 0.02, 2.59))
        op.glows(r, x - 0.54, 2.01, x + 0.54, 2.59)
    r.fill("#5a6a50", r.oval(6.9, 0.25, 0.9, 0.35, 0.8), 0.45)       # damp and moss at the downspout
    p["west"] = r = stone("west wall", 7.8, 2.95, 44)
    ot.under(r, 0.55, 0.6)
    r.shade(r.oval(2.0, 1.3, 0.5, 0.3, 0.8), "#5a4636", 0.3)         # where backs lean
    for k in range(9):                                               # chalk scores from the ballfield
        x = 5.0 + 0.11 * k
        r.fill("#f2efe2", r.line(x, 1.25, x + 0.03, 1.55, 0.018), 0.75)
    p["chim"] = r = stone("chimney", 2.3, 3.0)
    r.shade(r.box(0, 0, 2.3, 3.0) * op.ramp(r.Y, 1.5, 3.0), "#3a302a", 0.25)
    p["hearth"] = r = stone("hearth", 2.3, 3.0)
    r.shade(r.oval(1.15, 1.75, 0.55, 0.75, 0.7), "#181210", 0.75)    # soot climbing from the fire
    r.fill("#8c846f", r.box(0.55, 1.45, 1.75, 1.6))
    p["brick"] = r = ot.block(s, "firebox", 0.98, 0.92, 80)
    op.brick(r, "#4a3a34", lively=0.25)
    r.shade(r.oval(0.49, 0.2, 0.55, 0.7, 0.8), "#0c0806", 0.85)
    r.fill("#b8b0a4", r.oval(0.5, 0.05, 0.32, 0.07, 0.6), 0.8)       # old ash
    r.fill("#c8601c", r.oval(0.58, 0.07, 0.07, 0.035, 0.7), 0.7)
    p["cap"] = yd.plain(s, "cap stone", DARK, 0.2, (1.0, 0.6), 48)
    p["roof"] = r = ot.block(s, "shingles", 11.8, 3.9, 42)
    op.shingles(r, "#4b4e50", 0.26, 0.34)
    r.mottle(2.0, 1.2, 0.18)
    r.fill("#5a6a48", r.oval(2.6, 0.4, 1.6, 0.5, 0.9), 0.4)          # moss where the oak overhangs
    r.fill("#73685c", r.box(8.2, 1.2, 9.3, 2.0), 0.55)               # a patch of newer repair
    r.light(op.ramp(r.Y, 3.0, 3.9), "#fff1d0", 0.15)
    r.fill("#323538", r.box(0, 0, 11.8, 0.09))
    p["soffit"] = r = ot.block(s, "soffit", 11.8, 9.2, 26)
    r.fill("#6e5239")
    r.mottle(0.1, 2.0, 0.18)
    for k in range(17):
        x = 0.35 + 0.7 * k
        r.shade(r.box(x, 0, x + 0.13, 9.2), "#24170c", 0.65)
        r.light(r.box(x + 0.13, 0, x + 0.16, 9.2), alpha=0.18)
    r.fill("#4a3624", r.box(0, 4.48, 11.8, 4.72))
    r.shade(1 - op.ramp(r.X, 7.0, 7.4) * 1.0, "#2a1c10", 0.12)
    p["oak"] = r = ot.block(s, "oak", 0.5, 3.0, 64)
    r.fill("#64472f")
    r.mottle(0.05, 0.6, 0.22)
    r.mottle(0.3, 0.3, 0.12)
    for x in (0.14, 0.37):
        r.shade(r.line(x, 0.1, x + 0.02, 2.2, 0.012), "#20140a", 0.7)
    r.fill("#b89470", r.oval(0.25, 1.1, 0.09, 0.07, 0.6), 0.6)       # initials cut and weathered
    r.fill("#4a3624", r.line(0.18, 1.06, 0.32, 1.15, 0.015), 0.9)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.5), "#2a1c10", 0.4)
    p["beam"] = r = yd.planks(s, "beam", "#5e432d", 0.5, 6.3, 0.24, 48)
    p["cedar"] = r = yd.planks(s, "cedar top", "#9a7048", 0.24, 1.9, 0.72, 64)
    r.shade(r.oval(0.5, 0.4, 0.12, 0.09, 0.7), "#3a2010", 0.5)
    r.fill("#e8e0c8", r.box(1.3, 0.2, 1.46, 0.34), 0.85)             # a paper plate left behind
    p["edge"] = yd.plain(s, "cedar edge", "#855e3c", 0.2, (1.9, 0.08), 96)
    p["floor"] = r = ot.block(s, "slab", 12.0, 9.0, 36)
    r.fill("#9e9a90")
    r.mottle(2.0, 2.0, 0.16)
    r.mottle(0.12, 0.12, 0.07)
    for x in (3.0, 6.0, 9.0):
        r.shade(r.box(x, 0, x + 0.03, 9.0), "#4a463e", 0.55)
    r.shade(r.box(0, 4.5, 12.0, 4.53), "#4a463e", 0.55)
    for tx, tz in TABLES:                                            # the worn and spilled ground under the tables
        r.shade(r.oval(tx + 6.0, 4.5 - tz, 1.2, 0.9, 0.9), "#5a5244", 0.3)
        r.shade(r.oval(tx + 6.3, 4.3 - tz, 0.18, 0.13, 0.6), "#3a2c1c", 0.4)
    r.shade(r.oval(1.4, 4.5, 0.9, 1.3, 0.9), "#1c1612", 0.4)         # ash trodden out of the hearth
    p["concrete"] = yd.plain(s, "slab edge", "#8d897e", 0.2, (12.0, 0.45), 24)
    p["iron"] = r = yd.plain(s, "iron", "#2f3338", 0.25, (0.6, 0.6), 48)
    r.fill("#8a4a20", r.oval(0.2, 0.15, 0.12, 0.08, 0.8), 0.55)
    p["grate"] = r = yd.plain(s, "grate", "#54585c", 0.2, (0.48, 0.36), 80)
    for k in range(9):
        r.fill("#15171a", r.box(0.035 + 0.047 * k, 0.03, 0.055 + 0.047 * k, 0.33))
    p["steel"] = yd.plain(s, "steel", "#b4bcc2", 0.05, (0.8, 0.8), 48)
    p["ceil"] = yd.plain(s, "ceiling", "#d8d2c0", 0.1, (3.6, 7.2), 24)
    p["frost"] = r = ot.block(s, "frosted window inside", 1.2, 0.6, 48)
    r.fill("#4a3624")
    r.fill("#bcd4da", r.box(0.06, 0.06, 1.14, 0.54))
    r.fill("#4a3624", r.box(0.58, 0.06, 0.62, 0.54))
    p["copper"] = r = yd.plain(s, "copper", "#5c8a78", 0.3, (1.4, 0.9), 40)
    for k in range(6):
        r.shade(r.line(0.1 + 0.24 * k, 0.0, 0.2 + 0.2 * k, 0.9, 0.03, 0.03), "#24403a", 0.45)
    p["louvre"] = r = ot.block(s, "louvre", 1.16, 0.62, 72)
    r.fill("#5e432d")
    r.fill("#1c1a18", r.box(0.14, 0.1, 1.02, 0.52))
    for k in range(4):
        r.fill("#6e5239", r.box(0.14, 0.13 + 0.1 * k, 1.02, 0.18 + 0.1 * k))
    p["sign"] = r = ot.block(s, "park name board, blank", 3.54, 0.5, 72)
    r.fill("#4a3624")
    r.fill("#e8e0c8", r.box(0.07, 0.06, 3.47, 0.44))
    r.mottle(0.6, 0.2, 0.1)
    r.shade(r.box(0.07, 0.06, 3.47, 0.11), "#7a6a50", 0.35)
    p["lamp"] = r = ot.block(s, "lamp", 0.3, 0.2, 80)
    r.fill("#f5e2a4")
    op.glows(r, 0.02, 0.02, 0.28, 0.18)
    p["kiosk"] = r = ot.block(s, "kiosk", 0.92, 1.95, 80)
    r.fill("#2f3338")
    r.mottle(0.3, 0.5, 0.12)
    r.fill("#aab4ba", r.box(0.08, 1.04, 0.56, 1.72))
    r.fill("#15171a", r.box(0.2, 1.2, 0.46, 1.6))
    r.fill("#2ec4b6", r.box(0.6, 1.78, 0.86, 1.92))
    r.fill("#2ec4b6", r.box(0.16, 1.79, 0.56, 1.91), 0.9)
    r.fill("#e8f4ee", r.box(0.2, 1.83, 0.42, 1.87), 0.9)
    op.glows(r, 0.16, 1.79, 0.56, 1.91)
    r.fill("#e0c030", r.oval(0.72, 0.6, 0.08, 0.08))                 # a sticker
    r.fill("#c8ced2", r.box(0.05, 0.08, 0.87, 0.14), 0.6)
    p["inner"] = r = ot.block(s, "plaster", 7.2, 2.85, 40)
    op.plaster(r, "#ded8c8")
    ot.foot(r, 0.35)
    ot.under(r, 0.35, 0.4)
    r.fill("#5a7a6a", r.box(0, 0.0, 7.2, 1.1), 0.75)                 # painted dado
    r.fill("#f0e8d0", r.box(0.7, 1.4, 1.25, 2.1))                    # a price list and the rota
    r.fill("#e8c8a0", r.box(5.6, 1.45, 6.1, 2.0))
    for k in range(5):
        r.fill("#4a4440", r.box(0.78, 1.5 + 0.11 * k, 1.15, 1.53 + 0.11 * k), 0.7)
    p["tile"] = r = ot.block(s, "floor inside", 3.6, 7.2, 36)
    r.fill("#8e867a")
    r.mottle(0.8, 0.8, 0.18)
    for k in range(9):
        r.shade(r.box(0, 0.8 * k, 3.6, 0.8 * k + 0.02), "#3a362e", 0.4)
        r.shade(r.box(0.8 * (k % 5), 0, 0.8 * (k % 5) + 0.02, 7.2), "#3a362e", 0.3)
    p["oakfront"] = r = yd.planks(s, "counter front", "#6a4a30", 0.3, 2.4, 0.88, 48, up=True)
    p["cooler"] = r = ot.block(s, "cooler", 0.86, 1.84, 64)
    r.fill("#36617d")
    r.fill("#1c2c38", r.box(0.07, 0.3, 0.79, 1.7))
    for k in range(4):
        for i in range(6):
            r.fill(["#c04030", "#e0c040", "#50a060", "#d0d8e0"][(i + k) % 4], r.box(0.1 + 0.11 * i, 0.4 + 0.33 * k, 0.17 + 0.11 * i, 0.6 + 0.33 * k), 0.85)
    r.light(r.line(0.15, 0.4, 0.6, 1.65, 0.1, 0.08), alpha=0.2)
    op.glows(r, 0.07, 0.3, 0.79, 1.7)
    return p


def stonebox(t, p, x0, x1, y0, y1, z0, z1, sides="SNEW", top=None):
    """A block of masonry showing its piece at true size from the ground up."""
    for q in sides:
        if q == "U":
            t.flat_up(x0, x1, z0, z1, y1, top or p["cap"], whole=True)
            continue
        way, r = ot.SIDES[q], p["hearth"] if q == "E" and x1 < -4.5 else p["chim"]
        a0, a1 = (x0, x1) if q in "SN" else (z0, z1)
        at = {"S": z1, "N": z0, "E": x1, "W": x0}[q]
        mid = (r.mw - (a1 - a0)) / 2
        t.face(way, a0, a1, y0, y1, at, r, a0 - mid, a1 + mid, 0.0)


def slope(t, r, a, b, c, d):
    """A roof face: eave a to b, ridge c to d, its shingles running level."""
    import numpy as np
    wide = np.linalg.norm(np.subtract(b, a))
    top = np.linalg.norm(np.subtract(c, d))
    rise = np.linalg.norm(np.subtract(d, a) - np.subtract(b, a) * np.dot(np.subtract(d, a), np.subtract(b, a)) / wide ** 2)
    x0 = (r.mw - wide) / 2
    sh.shape(t, r, [a, b, c, d], [(x0, 0), (x0 + wide, 0), (x0 + wide / 2 + top / 2, min(rise, r.mh)), (x0 + wide / 2 - top / 2, min(rise, r.mh))])


def pyramid(t, r, cx, cz, half, y0, y1, tip=0.05):
    lo = [(cx - half, y0, cz + half), (cx + half, y0, cz + half), (cx + half, y0, cz - half), (cx - half, y0, cz - half)]
    hi = [(cx - tip, y1, cz + tip), (cx + tip, y1, cz + tip), (cx + tip, y1, cz - tip), (cx - tip, y1, cz - tip)]
    for i in range(4):
        j = (i + 1) % 4
        sh.shape(t, r, [lo[i], lo[j], hi[j], hi[i]], [(0, 0), (r.mw, 0), (r.mw * 0.55, r.mh), (r.mw * 0.45, r.mh)])


def table(t, p, cx, cz):
    t.box((cx, F + 0.74, cz), (1.90, 0.06, 0.72), p["edge"], sides="SNEWUD", per={"U": p["cedar"]})
    for dz in (-0.56, 0.56):
        t.box((cx, F + 0.42, cz + dz), (1.90, 0.055, 0.26), p["edge"], sides="SNUD", per={"U": p["cedar"]})
    for x in (cx - 0.64, cx + 0.64):
        yd.beam(t, p["oak"], (x, F + 0.36, cz - 0.66), (x, F + 0.36, cz + 0.66), 0.075)
        for k in (-1, 1):
            yd.beam(t, p["oak"], (x, F, cz + k * 0.54), (x, F + 0.72, cz + k * 0.20), 0.075)


def chimney(t, p):
    lo = [(-5.74, 2.95, 1.08), (-4.56, 2.95, 1.08), (-4.56, 2.95, -1.08), (-5.74, 2.95, -1.08)]
    hi = [(-5.58, 6.06, 0.67), (-4.72, 6.06, 0.67), (-4.72, 6.06, -0.67), (-5.58, 6.06, -0.67)]
    r = p["chim"]
    for i in range(4):
        j = (i + 1) % 4
        sh.shape(t, r, [lo[i], lo[j], hi[j], hi[i]], [(0, 0), (r.mw * (1 if i % 2 else 0.55), 0), (r.mw * (0.86 if i % 2 else 0.47), 3.0), (r.mw * (0.14 if i % 2 else 0.08), 3.0)])
    t.box((-5.15, 6.13, 0.0), (1.02, 0.14, 1.50), p["cap"], sides="SNEWUD")
    if not t.far:
        t.box((-5.15, 6.26, 0.0), (0.48, 0.14, 0.72), p["brick"], sides="SNEWU")


def roof(t, p, far):
    x0, x1, z0, z1 = ROOF
    a0, a1, b0, b1 = TOP
    sw, se, ne, nw = (x0, EAVE, z1), (x1, EAVE, z1), (x1, EAVE, z0), (x0, EAVE, z0)
    tsw, tse, tne, tnw = (a0, RIDGE, b1), (a1, RIDGE, b1), (a1, RIDGE, b0), (a0, RIDGE, b0)
    slope(t, p["roof"], sw, se, tse, tsw)
    slope(t, p["roof"], ne, nw, tnw, tne)
    slope(t, p["roof"], se, ne, tne, tse)
    slope(t, p["roof"], nw, sw, tsw, tnw)
    t.flat_up(x0, x1, z0, z1, EAVE - 0.11, p["soffit"], down=True, whole=True)
    for way, at, a, b in (("south", z1, x0, x1), ("north", z0, x0, x1), ("east", x1, z0, z1), ("west", x0, z0, z1)):
        t.face(way, a, b, EAVE - 0.11, EAVE + 0.03, at, p["beam"], whole=True, ground=False)
    t.flat_up(a0, a1, b0, b1, RIDGE, p["cap"], whole=True)
    t.box((0.25, 5.42, 0.0), (1.16, 0.50, 1.16), p["louvre"], sides="SNEW")
    pyramid(t, p["copper"], 0.25, 0.0, 0.69, 5.66, 6.22)
    if not far:
        t.box((0.25, 6.27, 0.0), (0.12, 0.14, 0.12), p["copper"])


def model(t, p, st, far):
    x0, x1, z0, z1 = 1.60, 5.80, -3.90, 3.90
    # the slab
    t.flat_up(-6.0, 6.0, -4.5, 4.5, F, p["floor"], whole=True)
    for way, at, a in (("south", 4.5, 6.0), ("north", -4.5, 6.0), ("east", 6.0, 4.5), ("west", -6.0, 4.5)):
        t.face(way, -a, a, -0.45, F, at, p["concrete"], whole=True, ground=False)
    # the masonry core, outside
    if far:
        t.face("south", x0, x1, F, EAVE - 0.11, z1, p["front"], whole=True)
        t.face("north", x0, x1, F, EAVE - 0.11, z0, p["back"], whole=True)
    else:
        t.wall("south", z1, x0, x1, F, EAVE - 0.11, p["front"], FRONT_HOLES, Y0=0.0)
        t.wall("north", z0, x0, x1, F, EAVE - 0.11, p["back"], BACK_HOLES, Y0=0.0)
    t.face("east", z0, z1, F, EAVE - 0.11, x1, p["east"], whole=True)
    t.face("west", z0, z1, F, EAVE - 0.11, x0, p["west"], whole=True)
    roof(t, p, far)
    chimney(t, p)
    if far:
        stonebox(t, p, -5.75, -4.55, F, EAVE - 0.05, -1.15, 1.15)
        for x, z in POSTS:
            yd.beam(t, p["oak"], (x, F, z), (x, EAVE - 0.1, z), 0.3)
        return
    # the hearth: back, two piers, lintel, the fire between them
    stonebox(t, p, -5.75, -5.18, F, F + 2.90, -1.15, 1.15, "SNW")
    t.face("east", -0.49, 0.49, F + 0.16, F + 1.45, -5.17, p["brick"], whole=True)
    for k in (-1, 1):
        stonebox(t, p, -5.18, -4.55, F, F + 1.45, *sorted((0.49 * k, 1.15 * k)), sides="SNE")
    stonebox(t, p, -5.18, -4.55, F + 1.45, F + 2.90, -1.15, 1.15, "SNE")
    t.box((-4.82, F + 0.08, 0.0), (0.74, 0.16, 0.98), p["cap"], sides="SEU")
    t.box((-4.88, F + 0.23, 0.0), (0.38, 0.05, 0.64), p["grate"], sides="SNEU")
    t.box((-4.44, F + 1.60, 0.0), (0.28, 0.12, 2.42), p["cap"], sides="SNEUD")
    for gz in (-2.90, 2.90):                                          # the charcoal grills
        yd.beam(t, p["iron"], (-5.45, F, gz), (-5.45, F + 0.80, gz), 0.09)
        t.box((-5.45, F + 0.89, gz), (0.48, 0.20, 0.36), p["iron"], sides="SNEWUD", per={"U": p["grate"]})
    # posts on their piers, braces, tie beams, lamps, tables
    for x, z in POSTS:
        t.box((x, F + 0.44, z), (0.46, 0.88, 0.46), p["cap"], sides="SNEW")
        t.box((x, F + 0.92, z), (0.54, 0.08, 0.54), p["cap"], sides="SNEWU")
        yd.beam(t, p["oak"], (x, F + 0.95, z), (x, 2.78, z), 0.22)
        for dx in (-0.52, 0.52):
            yd.beam(t, p["oak"], (x, 2.30, z), (x + dx, 2.80, z), 0.10)
        yd.beam(t, p["oak"], (x, 2.30, z), (x, 2.80, z + (-0.52 if z > 0 else 0.52)), 0.10)
    for z in (-3.90, 3.90):
        t.box((-1.42, 2.82, z), (6.26, 0.20, 0.22), p["beam"], sides="SNDEW")
    for x in (-4.35, -1.40):
        t.box((x, 2.82, 0.0), (0.22, 0.20, 7.60), p["beam"], sides="EWD")
    for x in (-2.85, 0.05):
        yd.beam(t, p["iron"], (x, 2.70, 0.0), (x, 2.89, 0.0), 0.05)
        t.box((x, 2.66, 0.0), (0.18, 0.10, 0.18), p["lamp"], sides="SNEWD")
    for x, z in TABLES:
        table(t, p, x, z)
    # the hatch's ledge and shutter hood, the park's name, the drinking fountain
    t.box((2.85, 0.95, z1 + 0.08), (1.84, 0.07, 0.44), p["edge"], sides="SEWUD", per={"U": p["cedar"]})
    t.box((2.85, 2.10, z1 + 0.08), (1.80, 0.20, 0.22), p["iron"], sides="SEWUD")
    t.box((-1.40, 2.66, 4.63), (3.54, 0.46, 0.06), p["sign"], sides="S")
    t.face("north", -3.17, 0.37, 2.43, 2.89, 4.60, p["sign"], whole=True, ground=False)
    t.box((1.44, F + 0.52, 1.90), (0.32, 1.04, 0.92), p["iron"], sides="SNWU")
    t.face("west", 1.44, 2.36, F, F + 1.95, 1.27, p["kiosk"], whole=True)
    t.box((1.44, F + 1.38, 1.72), (0.28, 0.68, 0.44), p["steel"], sides="SN")
    t.box((1.44, F + 1.88, 1.90), (0.24, 0.34, 0.68), p["iron"], sides="SNEU")
    for dy, dz in ((0.70, 0.24), (0.94, -0.22)):
        t.box((1.30, F + dy, 1.90 + dz), (0.34, 0.16, 0.34), p["steel"], sides="SNWUD")
    # through the walls: the reveals of the hatch and the two doors
    for at_out, at_in, holes in ((z1, z1 - 0.3, FRONT_HOLES), (z0, z0 + 0.3, BACK_HOLES)):
        a, b = sorted((at_out, at_in))
        for mid, w, sill, head in holes:
            l, h = mid - w / 2, mid + w / 2
            t.face("east", a, b, sill, head, l, p["cap"], whole=True)
            t.face("west", a, b, sill, head, h, p["cap"], whole=True)
            t.flat_up(l, h, a, b, head, p["cap"], down=True, whole=True)
            if sill > 0.5:
                t.flat_up(l, h, a, b, sill, p["cedar"], whole=True)
    # ---- the rooms ----
    t.inside()
    top = 2.86
    t.flat_up(x0 + 0.3, x1 - 0.3, z0 + 0.3, z1 - 0.3, F + 0.005, p["tile"], whole=True)
    t.flat_up(x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05, top, p["ceil"], down=True, whole=True)
    t.wall("north", z1 - 0.3, x0 + 0.3, x1 - 0.3, F, top, p["inner"], FRONT_HOLES, Y0=0.0)
    t.wall("south", z0 + 0.3, x0 + 0.3, x1 - 0.3, F, top, p["inner"], BACK_HOLES, Y0=0.0)
    t.face("east", z0 + 0.3, z1 - 0.3, F, top, x0 + 0.3, p["inner"], whole=True)
    t.face("west", z0 + 0.3, z1 - 0.3, F, top, x1 - 0.3, p["inner"], whole=True)
    for z in (-1.65, 1.65):
        t.face("west", z - 0.6, z + 0.6, 2.05, 2.65, x1 - 0.31, p["frost"], whole=True, ground=False)
    for way, at in (("west", 3.84), ("east", 4.06)):                  # the wall between the stand and the restroom
        t.face(way, z0 + 0.3, z1 - 0.3, F, top, at, p["inner"], whole=True)
    t.box((2.28, F + 0.44, -0.35), (0.66, 0.88, 2.40), p["oakfront"], sides="SNE")
    t.box((2.28, F + 0.90, -0.35), (0.72, 0.05, 2.46), p["steel"], sides="SNEU")
    t.box((3.40, F + 0.92, -1.60), (0.72, 1.84, 0.86), p["steel"], sides="SNEWU", per={"W": p["cooler"]})
    t.box((4.52, F + 1.15, 2.40), (0.94, 2.30, 0.18), p["inner"], sides="SNEWU")      # the privacy screen
    t.box((5.28, F + 0.78, -0.60), (0.44, 0.24, 0.68), p["steel"], sides="SNWUD")
    t.face("west", -0.88, -0.32, F + 1.10, F + 1.82, 5.49, p["steel"], whole=True)
    for x, z in ((2.85, 0.50), (4.80, 0.20)):
        t.box((x, top - 0.04, z), (0.40, 0.08, 0.26), p["lamp"], sides="SNEWD")


ot.build(__file__, "oxgate_park_shelter", {"": dict(seed=1936)}, paint, model,
         "The park shelter house: a limestone hearth and chimney, an open timber picnic pavilion, the concession and restroom (12.0 x 9.0 m).")
