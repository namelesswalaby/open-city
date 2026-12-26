"""The Housing Authority's 1972 senior apartments, painted: eleven floors of buff brick between concrete bands.

Run with:  python3 art/build.py oxgate_senior_tower_painted
Today's shape and solid (art/oxgate_senior_tower.py). Old people live here: a chair and tomato pots on one balcony, a
flag towel on another, some blinds down, a jigsaw half done in the common room and a walker parked by the mailboxes.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_trade as ot

W, E, ZN, ZS = -25.00, 25.00, -10.00, 6.00
CW, CE, CS, CAN = -16.00, 16.00, 14.00, 19.20
FLOOR, ST, N = 0.04, 3.10, 11
ROOF, PARA, CRT, T = FLOOR + 11 * 3.10, 35.10, 2.86, 0.38
BAYS = [-21.0 + i * 6.0 for i in range(8)]
BRICK, BAND, DARK, ALU = "#9a826a", "#bab6ad", "#8c8880", "#a4acb3"
REAR = [(0.0, 2.00, FLOOR, FLOOR + 2.35)]
PASS = [(0.0, 4.00, FLOOR, FLOOR + 2.60)]
DOOR = [(0.0, 2.20, FLOOR, FLOOR + 2.40)]


def brick70(r):
    op.brick(r, BRICK, course=0.15, length=0.5, mortar="#bdac94", lively=0.3)
    r.mottle(5.0, 2.0, 0.08)


def band(r, y0, y1):
    r.fill(BAND, r.box(0, y0, r.mw, y1))
    r.light(r.box(0, y1 - 0.05, r.mw, y1), alpha=0.5)


def flats(r):
    """Four flats side by side, one floor high: a bay every six metres."""
    brick70(r)
    for k in range(4):
        c = 6.0 * k + 3.0
        for x0, x1, y0, y1, blind in ((c - 2.40, c - 0.30, 0.91, 2.39, (0.0, 0.3, 0.55, 0.2)[k]), (c + 0.47, c + 2.23, 0.17, 2.36, (0.2, 0.0, 0.0, 0.45)[k])):
            r.fill(ALU, r.box(x0 - 0.06, y0 - 0.04, x1 + 0.06, y1 + 0.06))
            op.pane(r, x0, y0, x1, y1, blind, seed_x=k * 2.3, lights=True)
            r.fill(ALU, r.box((x0 + x1) / 2 - 0.035, y0, (x0 + x1) / 2 + 0.035, y1))
        r.fill(BAND, r.box(c - 2.44, 0.83, c - 0.26, 0.92))
        r.drip(c - 2.3, 0.83, 0.6, 0.12, "#5a4a3a", 0.45)
        r.drip(c - 0.5, 0.83, 0.4, 0.09, "#5a4a3a", 0.35)
    r.fill("#c8504a", r.box(15.9, 1.3, 16.5, 1.55))                              # a towel over a balcony door's handle
    r.shade(r.box(0, 2.75, 24, 2.93), "#2a1c14", 0.4)
    band(r, 2.93, 3.1)
    band(r, 0.0, 0.17)


def paint(s, st):
    p = {}
    p["flats"] = r = ot.strip(s, "flats", 24.0, ST, 42)
    flats(r)
    p["brick"] = r = ot.strip(s, "brick", 8.0, ST, 40)
    brick70(r)
    band(r, 2.93, 3.1)
    band(r, 0.0, 0.17)
    r.drip(2.5, 2.93, 1.4, 0.3, "#4a3c30", 0.35)
    p["end"] = r = ot.block(s, "end", ZS - ZN, ROOF - FLOOR - ST, 17)
    brick70(r)
    u = 8.0                                                                     # the stair slits
    for i in range(N - 1):
        y = ST * i
        band(r, y - 0.17, y + 0.17)
        r.fill(ALU, r.box(u - 0.78, y + 0.62, u + 0.78, y + 2.58))
        op.pane(r, u - 0.7, y + 0.7, u + 0.7, y + 2.5, seed_x=i * 1.7)
        r.fill(ALU, r.box(u - 0.04, y + 0.7, u + 0.04, y + 2.5))
    band(r, ST * 10 - 0.17, ST * 10)
    for x in (2.0, 11.0, 13.8):
        r.drip(x, ST * 10, float(r.rng.uniform(5, 14)), 0.5, "#4a3c30", 0.35)
    p["parapet"] = r = ot.strip(s, "parapet", 8.0, PARA - ROOF, 40)
    brick70(r)
    band(r, 0.0, 0.17)
    band(r, 0.82, 0.96)
    p["cope"] = hm.coping(s, BAND)
    p["roof"] = hm.tar(s, "roof", 50.0, 16.0)
    p["bfront"] = r = ot.block(s, "balcony", 2.28, 1.08, 40)
    r.fill(BAND)
    r.mottle(0.7, 0.3, 0.1)
    r.fill("#353a3f", r.box(0, 0.98, 2.28, 1.08))
    r.shade(r.box(0, 0.16, 2.28, 0.2), "#3a362c", 0.6)
    r.drip(0.3, 0.98, 0.6, 0.1, "#5a4a3a", 0.4)
    r.drip(1.9, 0.98, 0.8, 0.14, "#5a4a3a", 0.35)
    p["pots"] = r = ot.block(s, "balcony with tomatoes", 2.28, 1.08, 40)
    r.fill(BAND)
    r.mottle(0.7, 0.3, 0.1)
    r.fill("#353a3f", r.box(0, 0.98, 2.28, 1.08))
    r.fill("#3a5a8a", r.box(0.2, 0.45, 0.9, 1.08))                               # a towel hung out
    r.fill("#f0ead8", r.box(0.2, 0.62, 0.9, 0.72))
    for x in (1.4, 1.75, 2.05):
        r.fill("#4a7a3a", r.oval(x, 0.98, 0.17, 0.1))
        r.fill("#c8402e", r.oval(x + 0.04, 0.96, 0.04, 0.04))
    p["bside"] = r = ot.block(s, "balcony side", 1.15, 1.08, 30)
    r.fill("#aaa69d")
    r.mottle(0.5, 0.3, 0.1)
    r.fill("#353a3f", r.box(0, 0.98, 1.15, 1.08))
    p["under"] = ot.flat(s, "concrete under", DARK, 0.12)
    p["pent"] = r = ot.block(s, "penthouse", 13.0, 4.46, 24)
    r.fill(DARK)
    r.mottle(2.0, 1.5, 0.12)
    for k in range(1, 4):
        r.shade(r.box(0, 1.1 * k, 13, 1.1 * k + 0.05), "#3a382f", 0.5)
    r.fill("#4a5056", r.box(1.2, 0.9, 2.3, 3.0))
    r.fill("#4a5056", r.box(8.6, 1.8, 11.6, 3.2))
    for k in range(7):
        r.shade(r.box(8.7, 1.9 + 0.18 * k, 11.5, 1.97 + 0.18 * k), "#14161a", 0.7)
    for x in (3.0, 7.0, 12.0):
        r.drip(x, 4.46, float(r.rng.uniform(1.5, 3.5)), 0.4, "#4a3c30", 0.45)

    cw = CE - CW
    p["cfront"] = r = ot.block(s, "common front", cw, CRT - FLOOR, 30)
    brick70(r)
    for c in (cw / 2 - 9.5, cw / 2 + 9.5):
        r.fill(ALU, r.box(c - 4.5, 0.45, c + 4.5, 2.48))
        ot.glazing(r, c - 4.4, 0.55, c + 4.4, 2.42, 3, ALU)
        for k in (-2.0, 2.3):
            r.fill("#8a5a3a", r.box(c + k - 0.3, 0.55, c + k + 0.3, 0.8))
            r.fill("#4a7a3a", r.oval(c + k, 1.0, 0.35, 0.3))
    hm.doorframe(r, cw / 2, 2.2, 2.40, ALU)
    hm.old(r, 0.8, 5)
    p["cside"] = r = ot.block(s, "common side", CS - ZS, CRT - FLOOR, 30)
    brick70(r)
    r.fill(ALU, r.box(1.7, 0.45, 6.3, 2.48))
    ot.glazing(r, 1.8, 0.55, 6.2, 2.42, 3, ALU)
    hm.old(r, 0.8, 3)
    p["fascia"] = r = ot.strip(s, "fascia", 8.0, 0.52, 40)
    r.fill(BAND)
    r.mottle(1.0, 0.3, 0.12)
    for k in range(4):
        r.shade(r.box(2 * k, 0, 2 * k + 0.03, 0.52), "#4a463c", 0.6)
    r.drip(2.7, 0.5, 0.4, 0.15, "#6a5a48", 0.4)
    p["soffit"] = r = ot.block(s, "soffit", 13.4, CAN - CS, 24)
    r.fill("#a8a49a")
    r.mottle(2.0, 1.0, 0.12)
    r.light(r.oval(6.7, 2.4, 2.6, 1.8, 0.8), "#fff0c0", 0.55)
    r.fill("#f5e3ba", r.box(4.9, 1.5, 8.5, 3.3))
    op.glows(r, 4.9, 1.5, 8.5, 3.3)
    p["post"] = ot.flat(s, "post", DARK, 0.14)
    p["sign"] = r = ot.block(s, "sign", 5.4, 0.62, 56)
    r.fill("#ece6d8")
    r.raised(0.06, 0.06, 5.34, 0.56, 0.04, sunk=True)
    for x in (0.7, 2.9, 4.6):
        r.drip(x, 0.58, 0.3, 0.1, "#8a7a5a", 0.35)
    p["walk"] = r = ot.block(s, "walk", 7.6, 2.2, 24)
    r.fill("#b4b0a6")
    r.mottle(0.8, 0.6, 0.14)
    for k in range(1, 5):
        r.shade(r.box(1.52 * k, 0, 1.52 * k + 0.04, 2.2), "#4a463c", 0.6)

    # indoors
    xl = E - W - 2 * T
    p["lobby"] = r = ot.strip(s, "lobby wall", 8.0, 2.93, 40)
    hm.wall_in(r, "#ece7dc", "#8a9a86", 1.0)
    hm.poster(r, 1.4, 1.35, 0.8, 1.0, "#f0ead8", "#8a3a30")
    r.fill("#865d38", r.box(4.6, 0, 5.8, 2.2))                                   # a flat's door
    r.raised(4.75, 0.2, 5.65, 2.05, 0.05, sunk=True)
    r.fill("#c8b070", r.oval(5.55, 1.05, 0.05, 0.05))
    r.letters("1C", 5.2, 1.65, 0.16, "#e8dcc0", thick=0.22, thin=0.18, serif=False)
    p["lift"] = r = ot.block(s, "lifts", 15.24, 2.93, 36)
    hm.wall_in(r, "#ece7dc", "#8a9a86", 1.0)
    for x in (6.0, 7.9):
        r.fill("#5a6066", r.box(x - 0.08, 0, x + 1.38, 2.4))
        r.fill("#a4acb3", r.box(x, 0, x + 1.3, 2.3))
        r.shade(r.box(x + 0.63, 0, x + 0.67, 2.3), "#1a1e22", 0.8)
    r.fill("#f5e3ba", r.oval(7.55, 1.3, 0.07, 0.07))
    p["lfloor"] = r = ot.strip(s, "lobby floor", 8.0, 4.0, 28)
    hm.tiles(r, "#dad4c7", "#b8ac98", 0.5)
    p["lceil"] = r = ot.strip(s, "lobby ceiling", 8.0, 4.0, 14)
    hm.ceiling(r, lamps=[(4.0, 2.0, 1.6, 0.4)])
    cxl = cw - 2 * T
    p["icfront"] = r = ot.block(s, "common front in", cxl, CRT - 0.09 - FLOOR, 30)
    hm.wall_in(r, "#e8dcc4", "#8a9a86", 0.55)
    for c in (cxl / 2 - 9.5, cxl / 2 + 9.5):
        ot.glazing(r, c - 4.4, 0.55, c + 4.4, 2.42, 3, ALU, day=True)
        for k in (-4.7, 4.55):
            r.fill("#a86a4a", r.box(c + k, 0.5, c + k + 0.25, 2.55))
    p["icback"] = r = ot.block(s, "common back in", cxl, CRT - 0.09 - FLOOR, 30)
    hm.wall_in(r, "#e8dcc4", "#8a9a86", 0.55)
    r.fill("#865d38", r.box(3.0, 1.1, 6.4, 2.4))
    r.fill("#c8a878", r.box(3.1, 1.2, 6.3, 2.3))
    for x, y, c in ((3.3, 1.8, "#f0ead8"), (4.1, 1.45, "#d8b84a"), (4.9, 1.75, "#f0ead8"), (5.6, 1.35, "#8ab0c8")):
        r.fill(c, r.box(x, y, x + 0.55, y + 0.4))
    r.letters("BINGO FRI", cxl - 6.0, 1.75, 0.28, "#8a3a30", thick=0.22, thin=0.16, serif=False)
    hm.poster(r, 1.0, 1.2, 0.8, 1.0)
    p["icside"] = r = ot.block(s, "common side in", CS - ZS - T, CRT - 0.09 - FLOOR, 30)
    hm.wall_in(r, "#e8dcc4", "#8a9a86", 0.55)
    ot.glazing(r, 1.6, 0.55, 6.0, 2.42, 3, ALU, day=True)
    p["cfloor"] = r = ot.block(s, "common floor", cxl, CS - ZS - T, 24)
    hm.tiles(r, "#dad4c7", None, 0.45, "#a8a294")
    for c in (cxl / 2 - 8.5, cxl / 2 + 8.5):
        r.fill("#8a5a4a", r.box(c - 2.0, 2.4, c + 2.0, 5.4))
        r.fill("#c8a878", r.box(c - 1.75, 2.65, c + 1.75, 5.15))
    p["cceil"] = r = ot.block(s, "common ceiling", cxl, CS - ZS - T, 14)
    hm.ceiling(r, lamps=[(x, 3.8, 1.8, 0.4) for x in (5.0, 11.0, 20.6, 26.6)])
    p["jamb"] = ot.flat(s, "jamb", ALU, 0.1)
    p["door"] = r = ot.block(s, "door leaf", 0.94, 2.34, 46)
    r.fill(ALU)
    ot.glazing(r, 0.1, 0.3, 0.84, 2.18, 1, "#8a9298", False, True)
    r.fill("#353a3f", r.box(0.08, 1.05, 0.86, 1.12))
    p["oak"] = ot.flat(s, "oak", "#865d38", 0.18)
    p["table"] = r = ot.block(s, "table", 2.4, 1.4, 50)
    r.fill("#865d38")
    r.mottle(0.8, 0.1, 0.16)
    r.fill("#c8d8b8", r.box(0.5, 0.3, 1.5, 1.05))                                # the jigsaw
    for _ in range(40):
        x, y = float(r.rng.uniform(0.55, 2.0)), float(r.rng.uniform(0.25, 1.2))
        r.fill(("#5a8ab0", "#8ab05a", "#d8c060", "#f0ead8")[int(r.rng.integers(4))], r.box(x, y, x + 0.07, y + 0.07))
    r.fill("#f0ead8", r.oval(2.0, 1.0, 0.13, 0.13))
    r.fill("#5a3a20", r.oval(2.0, 1.0, 0.09, 0.09))
    p["mail"] = r = ot.block(s, "mailboxes", 3.4, 1.35, 56)
    r.fill(ALU)
    for i in range(10):
        for j in range(4):
            a, b = 0.06 + 0.33 * i, 0.06 + 0.32 * j
            r.raised(a, b, a + 0.3, b + 0.29, 0.025)
            r.fill("#353a3f", r.box(a + 0.08, b + 0.18, a + 0.22, b + 0.2))
    r.fill("#f0ead8", r.box(2.4, 0.5, 2.8, 0.85))
    return p


def model(t, p, st, far):
    none = ()
    zm = (ZN + ZS) / 2
    # the ten floors of flats
    for way, at in (("south", ZS), ("north", ZN)):
        for f in range(1, N):
            y0 = FLOOR + ST * f
            slide = 6.0 * ((f * 3) % 4)
            t.face(way, W, E, y0, y0 + ST, at, p["flats"], W + 1.0 - slide, E - 1.0 + slide, y0, ground=False)
    y0 = FLOOR + ST
    for way, x in (("west", W), ("east", E)):
        t.face(way, ZN, ZS, y0, ROOF, x, p["end"], whole=True, ground=False)
    # the balconies
    for f in range(1, N):
        fy = FLOOR + ST * f
        for i, bx in enumerate(BAYS):
            for sg, face, z in ((1, "south", ZS), (-1, "north", ZN)):
                x = bx + 1.35 * sg
                front = z + sg * 1.15
                skin = p["pots"] if (i * 3 + f * 5 + (sg > 0)) % 11 == 0 else p["bfront"]
                if far:
                    continue
                t.face(face, x - 1.13, x + 1.13, fy, fy + 1.08, front, skin, whole=True, ground=False)
                for way, side in (("east", x + 1.13), ("west", x - 1.13)):
                    t.face(way, min(z, front), max(z, front), fy, fy + 1.08, side, p["bside"], whole=True, ground=False)
                t.flat_up(x - 1.13, x + 1.13, min(z, front), max(z, front), fy, p["under"], down=True)
    # the top: parapet, roof and the lift house
    for way, at, a, b in (("south", ZS, W, E), ("north", ZN, W, E), ("east", E, ZN, ZS), ("west", W, ZN, ZS)):
        t.face(way, a, b, ROOF, PARA + 0.14, at, p["parapet"], ground=False)
    if far:
        t.flat_up(W, E, ZN, ZS, ROOF + 0.3, p["roof"], whole=True)
    else:
        ot.parapet(t, p, W, E, ZN, ZS, ROOF + 0.26, PARA + 0.14, 0.45, p["roof"], p["parapet"], p["cope"])
    top = PARA + 3.67
    t.box((0.0, (ROOF + 0.26 + top) / 2, -2.0), (13.0, top - ROOF - 0.26, 7.6), p["pent"], sides="SNEWU", per={"U": p["roof"]})
    # the ground floor under them and the common room
    t.wall("north", ZN, W, E, 0, FLOOR + ST, p["brick"], none if far else REAR, Y0=FLOOR)
    for a, b in ((W, CW), (CE, E)):
        t.wall("south", ZS, a, b, 0, FLOOR + ST, p["brick"], Y0=FLOOR)
    t.face("south", CW, CE, CRT, FLOOR + ST, ZS, p["brick"], None, None, FLOOR, ground=False)
    for way, x in (("west", W), ("east", E)):
        t.face(way, ZN, ZS, 0, FLOOR + ST, x, p["brick"], None, None, FLOOR)
    t.wall("south", CS, CW, CE, 0, CRT, p["cfront"], none if far else DOOR, Y0=FLOOR)
    for way, x in (("west", CW), ("east", CE)):
        t.face(way, ZS, CS, 0, CRT, x, p["cside"], None, None, FLOOR)
    x0, x1, z1 = CW - 0.3, CE + 0.3, CS + 0.3
    for way, at, a, b in (("south", z1, x0, x1), ("east", x1, ZS, z1), ("west", x0, ZS, z1)):
        t.face(way, a, b, CRT - 0.09, CRT + 0.23, at, p["fascia"], ground=False)
    t.flat_up(x0, x1, ZS, z1, CRT + 0.23, p["roof"], whole=True)
    # the drop-off canopy
    for way, at, a, b in (("south", CAN, -6.7, 6.7), ("east", 6.7, CS - 0.32, CAN), ("west", -6.7, CS - 0.32, CAN)):
        t.face(way, a, b, 3.62, 4.14, at, p["fascia"], ground=False)
    t.face("south", -6.7, 6.7, 2.96, 3.62, CS + 0.32, p["fascia"], ground=False)
    t.flat_up(-6.7, 6.7, CS - 0.32, CAN, 4.14, p["roof"], whole=True)
    t.face("south", -2.7, 2.7, 3.61, 4.23, CAN + 0.08, p["sign"], whole=True, ground=False)
    for px in (-6.20, 6.20):
        t.box((px, 1.81, CAN - 0.45), (0.56, 3.62, 0.56), p["post"], sides="SEW" if far else "SNEW")
    if far:
        return
    t.face("north", -2.7, 2.7, 4.14, 4.23, CAN, p["fascia"], whole=True, ground=False)
    t.flat_up(-6.7, 6.7, CS + 0.3, CAN, 3.62, p["soffit"], down=True, whole=True, light=1.1)
    t.flat_up(-6.7, 6.7, CS - 0.32, CS + 0.32, 2.96, p["under"], down=True)
    t.flat_up(-3.8, 3.8, CS, CS + 2.2, 0.035, p["walk"], whole=True)
    t.flat_up(-1.6, 1.6, ZN - 2.0, ZN, 0.035, p["walk"])
    cv.reveals(t, "south", CS, T, DOOR, p["jamb"], y_from=FLOOR)
    cv.reveals(t, "north", ZN, T, REAR, p["jamb"], y_from=FLOOR)

    t.inside()
    a, b, c, d = W + T, E - T, ZN + T, ZS - T
    top = FLOOR + ST - 0.17
    t.wall("south", c, a, b, FLOOR + 0.03, top, p["lobby"], REAR)
    t.wall("north", d, a, b, FLOOR + 0.03, top, p["lobby"], PASS)
    t.face("east", c, d, FLOOR + 0.03, top, a, p["lift"], whole=True)
    t.face("west", c, d, FLOOR + 0.03, top, b, p["lift"], whole=True)
    t.flat_up(a, b, c, d, FLOOR + 0.03, p["lfloor"])
    t.flat_up(a, b, c, d, top, p["lceil"], down=True)
    cv.reveals(t, "south", ZS, T, PASS, p["jamb"], y_from=FLOOR)
    ca, cb, cz = CW + T, CE - T, CS - T
    ch = CRT - 0.09
    t.wall("north", cz, ca, cb, FLOOR + 0.03, ch, p["icfront"], DOOR)
    t.wall("south", ZS, ca, cb, FLOOR + 0.03, ch, p["icback"], PASS)
    t.face("east", ZS, cz, FLOOR + 0.03, ch, ca, p["icside"], whole=True)
    t.face("west", ZS, cz, FLOOR + 0.03, ch, cb, p["icside"], whole=True)
    t.flat_up(ca, cb, ZS, cz, FLOOR + 0.03, p["cfloor"], whole=True)
    t.flat_up(ca, cb, ZS, cz, ch, p["cceil"], down=True, whole=True)
    for s in (-1, 1):
        for way, dx in (("east", 0.03), ("west", -0.03)):
            t.face(way, cz - 0.95, cz - 0.01, FLOOR, 2.39, s * 1.05 + dx, p["door"], whole=True)
    for x in (-8.5, 8.5):
        t.box((x, FLOOR + 0.73, 10.0), (2.40, 0.08, 1.40), p["table"], sides="SNEWU", per={q: p["oak"] for q in "SNEW"})
        for dx in (-1.0, 1.0):
            t.box((x + dx, FLOOR + 0.35, 10.0), (0.12, 0.70, 1.1), p["oak"], sides="SNEW")
    t.box((5.20, FLOOR + 1.15, 6.45), (3.40, 1.35, 0.42), p["mail"], sides="SEWU", per={q: p["jamb"] for q in "EWU"})
    # a walker left by the mailboxes
    for dx in (0.0, 0.5):
        t.box((7.4 + dx, FLOOR + 0.45, 6.7), (0.04, 0.9, 0.04), p["jamb"], sides="SNEW")
    t.box((7.65, FLOOR + 0.9, 6.7), (0.54, 0.05, 0.05), p["post"], sides="SNEWU")


ot.build(__file__, "oxgate_senior_tower", {"": {"seed": 647}}, paint, model,
         "The 1972 Housing Authority senior apartments, painted: eleven floors with their small concrete balconies, the "
         "glazed common room and the drop-off canopy with a blank board; common room and lift lobby walked in.")
