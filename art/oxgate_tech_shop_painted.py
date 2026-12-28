"""The college's welding and diesel hall, painted: buff brick, ribbed blue steel, a drive-in bay and two fume stacks.

Run with:  python3 art/build.py oxgate_tech_shop_painted
Today's shape and solid (art/oxgate_tech_shop.py). Night class works here: soot above the stacks, diesel on the apron,
coveralls on their hooks, slag burns round the weld tables and a chalk sketch of a trailer hitch left on the wall.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

BUFF, BLUE, BLUEDK, STEEL, ROOF, ALU, GALV = "#c4a678", "#46627c", "#2d4357", "#333940", "#3d4248", "#aeb6bd", "#9aa3aa"
YEL, CNC, RED, GREEN, CONC = "#d8ae2a", "#35668c", "#b5322a", "#3d6e4c", "#a5a29a"
FY, T, DECK, TOP = 0.04, 0.32, 5.79, 6.10
BAY, LOBBY, REAR = (-3.4, 4.2, FY, 3.84), (3.2, 1.8, FY, 2.39), (3.8, 1.4, FY, 2.29)


def ribbed(r, y0, y1, x1):
    r.fill(BLUE, r.box(0, y0, x1, y1))
    k = 0.0
    while k < x1:
        r.light(r.box(k, y0, k + 0.07, y1), alpha=0.22)
        r.shade(r.box(k + 0.16, y0, k + 0.24, y1), "#14202c", 0.4)
        k += 0.4
    r.shade(r.box(0, y0 - 0.14, x1, y0), "#2a1c10", 0.45)
    r.fill(STEEL, r.box(0, y0, x1, y0 + 0.08))
    for _ in range(int(x1 / 1.8)):
        r.drip(float(r.rng.uniform(0.3, x1 - 0.3)), y1, float(r.rng.uniform(0.5, 1.6)), float(r.rng.uniform(0.1, 0.25)), "#241c14", 0.4)


def facade(s, name, mw, px=40):
    r = ot.block(s, name, mw, 5.95, px)
    cv.brickwork(r, BUFF)
    cv.grime(r, runs=int(mw / 2.5), high=1.4, amount=0.35)
    ribbed(r, 4.10, 5.95, mw)
    r.fill("#8d8a82", r.box(0, 0, mw, 0.3))
    return r


def win(r, c, w, lo, hi, panes):
    r.fill("#8a867c", r.box(c - w / 2 - 0.1, lo - 0.18, c + w / 2 + 0.1, lo))
    r.shade(r.box(c - w / 2 - 0.1, lo - 0.3, c + w / 2 + 0.1, lo - 0.18), "#3a2c22", 0.4)
    r.fill("#8a867c", r.box(c - w / 2 - 0.1, hi, c + w / 2 + 0.1, hi + 0.2))
    ot.glazing(r, c - w / 2, lo, c + w / 2, hi, panes, ALU)
    r.drip(c - w / 2 + 0.15, lo - 0.18, 0.7, 0.2, "#4a4038", 0.5)


def paint(s, st):
    p = {}
    r = p["front"] = facade(s, "front", 14.0)
    win(r, 7.55, 1.8, 0.95, 2.65, 2)
    win(r, 12.45, 2.1, 0.95, 2.65, 3)
    for k in range(12):                                                          # hazard paint round the bay
        for x in (1.33, 5.87):
            r.fill((YEL, "#2a2620")[k % 2], r.box(x - 0.1, 0.32 * k, x + 0.1, 0.32 * k + 0.32))
    r.fill(STEEL, r.box(1.3, 3.84, 5.9, 4.0))
    r.shade(r.oval(3.6, 4.2, 2.2, 0.8, 0.8) * r.noise(0.5, 0.4), "#141008", 0.7)     # diesel smoke out of the door
    for m, w, sill, head in (BAY, LOBBY):                                          # dark within: what the far copy shows
        r.fill("#2a2622", r.box(7.0 + m - w / 2, 0, 7.0 + m + w / 2, head))
    r = p["back"] = facade(s, "back", 14.0)
    u = lambda x: 7.0 - x
    win(r, u(-3.4), 3.6, 2.10, 3.40, 4)
    win(r, u(0.4), 2.4, 2.10, 3.40, 3)
    r.fill(STEEL, r.box(u(4.6), 0, u(3.0), 2.4))
    r.fill("#8d9298", r.box(u(6.4), 1.0, u(5.7), 1.9))                              # the gas manifold and its pipe
    r.fill(RED, r.box(u(6.3), 1.6, u(5.8), 1.75))
    r.fill("#6c6a62", r.box(u(5.7), 1.4, u(2.2), 1.48))
    r.drip(u(1.6), 2.0, 1.6, 0.5, "#4a3a28", 0.4)
    r.fill("#2a2622", r.box(u(REAR[0]) - REAR[1] / 2, 0, u(REAR[0]) + REAR[1] / 2, REAR[3]))
    r = p["side"] = facade(s, "side", 10.0)
    for x in (2.8, 7.2):
        win(r, x, 2.8, 2.10, 3.40, 3)
    r.fill("#6c6a62", r.box(4.92, 0.3, 5.08, 4.1))                                 # a downpipe between them
    r.drip(5.0, 0.9, 0.7, 0.4, "#4a4a30", 0.6)

    p["roof"] = r = ot.block(s, "roof", 13.3, 9.3, 24)
    r.fill(ROOF)
    r.mottle(2.0, 2.0, 0.22)
    for k in range(1, 7):
        r.shade(r.box(1.9 * k, 0, 1.9 * k + 0.08, 9.3), "#14161a", 0.55)
    for x in (1.45, 3.25):
        r.shade(r.oval(x, 6.6, 1.5, 1.3, 0.8), "#0c0c0c", 0.6)                       # soot under the stacks
    for x, y in ((9.0, 3.0), (10.6, 6.2)):
        r.fill("#8a9096", r.box(x, y, x + 1.1, y + 0.9))
        r.raised(x + 0.1, y + 0.1, x + 1.0, y + 0.8, 0.07)
    p["inpar"] = r = ot.strip(s, "parapet inside", 6.0, 0.31, 48)
    r.fill(BLUEDK)
    r.mottle(1.0, 0.2, 0.2)
    p["cope"] = r = ot.strip(s, "coping", 6.0, 0.42, 48)
    r.fill("#3f464e")
    r.mottle(1.0, 0.2, 0.15)
    for k in range(3):
        r.light(r.box(2.0 * k, 0, 2.0 * k + 0.05, 0.42), alpha=0.5)
    p["sign"] = r = ot.block(s, "sign", 6.5, 0.96, 56)                              # blank until the college repaints it
    r.fill(STEEL)
    r.fill("#ece7da", r.box(0.13, 0.09, 6.37, 0.87))
    r.mottle(1.4, 0.4, 0.08)
    r.shade(r.box(0.13, 0.09, 6.37, 0.3) * r.noise(0.4, 0.2), "#5a5040", 0.4)
    for x in (0.7, 3.1, 5.6):
        r.drip(x, 0.87, 0.5, 0.1, "#7a5a38", 0.5)
    p["plate"] = r = ot.block(s, "plate", 0.64, 0.74, 64)
    r.fill(STEEL)
    r.fill("#ece7da", r.box(0.05, 0.06, 0.59, 0.68))
    r.fill("#c8402e", r.box(0.1, 0.55, 0.54, 0.62))
    for k in range(5):
        r.fill("#6a665c", r.box(0.1, 0.13 + 0.08 * k, 0.5 - 0.08 * (k % 3), 0.15 + 0.08 * k))
    p["iron"] = ot.flat(s, "iron", STEEL, 0.16)
    p["alu"] = r = ot.block(s, "roll door", 4.1, 3.4, 24)
    r.fill(ALU)
    for k in range(17):
        r.shade(r.box(0, 0.2 * k, 4.1, 0.2 * k + 0.05), "#3a4248", 0.5)
    r.shade(r.noise(0.8, 0.8) ** 2, "#4a4438", 0.4)
    p["yellow"] = r = ot.block(s, "yellow", 0.2, 1.04, 64)
    r.fill(YEL)
    r.mottle(0.1, 0.2, 0.15)
    r.shade((1 - op.ramp(r.Y, 0, 0.5)) * r.noise(0.06, 0.1), "#3a2a18", 0.9)
    p["canopytop"] = r = ot.block(s, "canopy top", 6.2, 1.6, 32)
    r.fill("#484e56")
    r.mottle(1.0, 0.5, 0.22)
    for _ in range(40):
        r.fill(("#8a7a2c", "#9a5a26")[int(r.rng.integers(2))], r.oval(float(r.rng.uniform(0.1, 6.1)), float(r.rng.uniform(0.9, 1.5)), 0.07, 0.05), 0.7)
    p["canopyunder"] = r = ot.block(s, "canopy under", 6.2, 1.6, 32)
    r.fill("#6a7078")
    r.fill("#f7e8bc", r.box(2.0, 0.65, 3.2, 0.95))
    op.glows(r, 2.0, 0.65, 3.2, 0.95)
    p["conc"] = r = ot.block(s, "apron", 14.24, 1.8, 40)
    r.fill(CONC)
    r.mottle(1.5, 0.8, 0.18)
    for k in range(1, 6):
        r.shade(r.box(2.4 * k, 0, 2.4 * k + 0.05, 1.8), "#3a362c", 0.6)
    for x, y, rad in ((3.3, 1.2, 0.8), (4.4, 0.6, 0.4), (2.4, 0.4, 0.3)):
        r.shade(r.oval(x, y, rad, rad * 0.6, 0.6) * r.noise(0.3, 0.3), "#14100a", 0.8)
    r.shade(r.oval(10.4, 1.0, 1.6, 0.8, 0.8), "#6a5a40", 0.2)
    for _ in range(14):
        r.fill("#d8d0bc", r.oval(float(r.rng.uniform(11, 13)), float(r.rng.uniform(0.3, 1.0)), 0.035, 0.02), 0.8)
    p["skirt"] = r = ot.strip(s, "footing", 6.0, 0.45, 40)
    r.fill("#8d8a82")
    r.mottle(1.0, 0.3, 0.2)
    r.shade(1 - op.ramp(r.Y, 0, 0.3), "#4a3c28", 0.6)
    p["bench"] = ot.flat(s, "bench seat", "#b3b0a8", 0.2)
    p["galv"] = r = ot.block(s, "stack", 2.1, 1.65, 40)
    r.fill(GALV)
    r.mottle(0.3, 0.6, 0.16)
    for y in (0.3, 0.9, 1.45):
        r.shade(r.box(0, y, 2.1, y + 0.05), "#2a2e32", 0.6)
        r.light(r.box(0, y + 0.05, 2.1, y + 0.1), alpha=0.4)
    r.shade(op.ramp(r.Y, 0.9, 1.65) * r.noise(0.2, 0.4), "#141210", 0.9)
    for n, col in (("green", GREEN), ("red", RED)):
        p[n] = r = ot.strip(s, n + " cylinder", 0.7, 1.28, 80)
        r.fill(col)
        r.mottle(0.1, 0.4, 0.14)
        r.light(r.box(0.12, 0, 0.18, 1.28), alpha=0.4)
        r.fill("#e8e4d8", r.box(0, 0.75, 0.7, 0.92))
        r.fill("#8a9298", r.box(0, 1.15, 0.7, 1.28))
        r.shade((1 - op.ramp(r.Y, 0, 0.35)) * r.noise(0.1, 0.1), "#2a1c10", 0.8)

    # inside
    xi, zi, hi = 14.0 - 2 * T, 10.0 - 2 * T, 5.57

    def lining(name, length):
        r = ot.block(s, name, length, hi, 30)
        cv.brickwork(r, "#b89c70")
        ribbed(r, 4.06, hi, length)
        r.shade((1 - op.ramp(r.Y, 0, 1.8)) * r.noise(0.7, 0.5), "#1c1610", 0.55)
        ot.under(r, 0.45, 0.9)
        return r
    r = p["ifront"] = lining("inside front", xi)
    for x, w, n in ((0.55, 1.8, 2), (5.45, 2.1, 3)):
        ot.glazing(r, 6.68 - x - w / 2, 0.91, 6.68 - x + w / 2, 2.61, n, ALU, day=True)
    r = p["iback"] = lining("inside back", xi)
    for x, w, n in ((-3.4, 3.6, 4), (0.4, 2.4, 3)):
        ot.glazing(r, x + 6.68 - w / 2, 2.06, x + 6.68 + w / 2, 3.36, n, ALU, day=True)
    for x, col in ((11.8, "#2a4a6a"), (12.45, "#4a5a3a"), (13.0, "#2a4a6a")):        # coveralls on hooks
        r.fill("#24282a", r.box(x - 0.03, 1.95, x + 0.03, 2.1))
        r.fill(col, r.poly([(x - 0.28, 1.85), (x + 0.28, 1.85), (x + 0.18, 0.55), (x - 0.18, 0.55)]))
        r.fill("#1c2024", r.box(x - 0.01, 0.55, x + 0.01, 1.2))
    r = p["iwest"] = lining("inside west", zi)
    for z in (-2.2, 2.2):
        ot.glazing(r, z + 4.68 - 1.4, 2.06, z + 4.68 + 1.4, 3.36, 3, ALU, day=True)
    chalk = "#e8e4d8"
    r.fill(chalk, r.box(6.0, 1.2, 7.6, 1.24), 0.75)                                 # the hitch, in chalk
    r.fill(chalk, r.line(7.6, 1.22, 8.2, 1.55, 0.04), 0.75)
    r.fill(chalk, r.oval(8.35, 1.6, 0.16, 0.16) - r.oval(8.35, 1.6, 0.11, 0.11), 0.75)
    r.fill(chalk, r.box(6.0, 0.95, 8.2, 0.98), 0.5)
    r = p["ieast"] = lining("inside east", zi)
    for z in (-2.2, 2.2):
        ot.glazing(r, 4.68 - z - 1.4, 2.06, 4.68 - z + 1.4, 3.36, 3, ALU, day=True)
    hm.poster(r, 4.2, 1.2, 0.8, 1.1, "#e8d060", "#2a2620")
    r.fill("#c8402e", r.box(8.5, 0.9, 8.8, 1.7))
    p["floor"] = r = ot.block(s, "floor", xi, zi, 32)
    r.fill("#8b8982")
    r.mottle(2.0, 2.0, 0.2)
    for k in range(1, 4):
        r.shade(r.box(3.34 * k, 0, 3.34 * k + 0.04, zi), "#3a362c", 0.55)
    v = lambda z: 4.68 - z
    for x in (-4.8, -2.0):
        r.fill(YEL, r.box(x + 6.68 - 0.07, v(4.4), x + 6.68 + 0.07, v(-3.2)), 0.9)
        r.shade(r.box(x + 6.68 - 0.07, v(4.4), x + 6.68 + 0.07, v(-3.2)) * r.noise(0.3, 0.3), "#2a2418", 0.6)
    for x, z, rad in ((-5.6, -3.5, 1.0), (-5.6, -1.7, 1.0), (-3.4, 2.4, 0.9)):
        r.shade(r.oval(x + 6.68, v(z), rad, rad, 0.7) * r.noise(0.4, 0.4), "#14100a", 0.9)
    for _ in range(160):                                                          # slag and filings
        x, z = float(r.rng.uniform(0.2, 2.6)), float(r.rng.uniform(-4.4, 0.2))
        r.fill(("#2a2620", "#c8ccd0", "#8a5a30")[int(r.rng.integers(3))], r.oval(x, v(z), 0.035, 0.025), 0.8)
    p["ceil"] = r = ot.block(s, "ceiling", xi, zi, 14)
    r.fill("#70767c")
    for k in range(9):
        r.fill("#3a4046", r.box(1.5 * k + 0.4, 0, 1.5 * k + 0.6, zi))
    for x in (-3.4, 3.4):
        for z in (-2.2, 2.2):
            u, w = x + 6.68, z + 4.68
            r.fill("#f7ecc8", r.box(u - 0.7, w - 0.25, u + 0.7, w + 0.25))
            op.glows(r, u - 0.7, w - 0.25, u + 0.7, w + 0.25)
    p["jamb"] = ot.flat(s, "jamb", STEEL, 0.14)
    p["screen"] = r = ot.block(s, "weld screen", 1.65, 2.3, 32)
    r.fill("#3c434a")
    r.raised(0.08, 0.08, 1.57, 2.22, 0.06)
    r.shade(r.oval(0.8, 1.0, 0.7, 0.6, 0.9) * r.noise(0.2, 0.2), "#0c0a08", 0.8)
    r.drip(1.3, 2.2, 1.0, 0.2, "#8a4a24", 0.45)
    p["steel"] = r = ot.block(s, "table", 0.95, 1.1, 48)
    r.fill("#4a5056")
    r.mottle(0.2, 0.2, 0.3)
    r.fill("#8a9298", r.box(0.1, 0.45, 0.8, 0.55))
    r.fill("#8a9298", r.box(0.4, 0.2, 0.5, 0.9))
    r.fill("#c8702e", r.oval(0.72, 0.85, 0.09, 0.09))
    p["curtain"] = r = ot.block(s, "curtain", 1.65, 0.44, 40)
    r.fill("#c4502a")
    for k in range(8):
        r.shade(r.box(0.21 * k, 0, 0.21 * k + 0.09, 0.44), "#4a1808", 0.45)
    r.shade(r.noise(0.2, 0.1) ** 2, "#1c0c04", 0.6)
    p["cnc"] = r = ot.block(s, "cnc front", 1.65, 2.1, 48)
    r.fill(CNC)
    r.mottle(0.4, 0.4, 0.14)
    r.raised(0.08, 0.08, 1.57, 2.02, 0.05)
    r.fill("#1c2830", r.box(0.28, 0.79, 1.38, 1.63))
    r.light(r.line(0.4, 0.85, 0.95, 1.6, 0.14, 0.05), alpha=0.25)
    r.fill("#c8ccd0", r.box(0.6, 0.92, 1.05, 1.02))
    r.fill(YEL, r.box(0.3, 0.55, 0.7, 0.68))
    ot.foot(r, 0.5)
    p["cncside"] = r = ot.block(s, "cnc side", 1.45, 2.1, 32)
    r.fill(CNC)
    r.mottle(0.4, 0.4, 0.14)
    for k in range(6):
        r.shade(r.box(0.3, 0.3 + 0.09 * k, 1.15, 0.34 + 0.09 * k), "#10202c", 0.7)
    ot.foot(r, 0.5)
    p["console"] = r = ot.block(s, "console", 0.34, 0.42, 96)
    r.fill(STEEL)
    r.fill("#8ad4e6", r.box(0.04, 0.16, 0.30, 0.38))
    for k in range(3):
        r.fill("#10505e", r.box(0.07, 0.2 + 0.055 * k, 0.24 - 0.05 * k, 0.22 + 0.055 * k))
    r.fill(RED, r.oval(0.09, 0.08, 0.04, 0.04))
    r.fill("#48c46a", r.oval(0.23, 0.08, 0.04, 0.04))
    p["beacon"] = ot.flat(s, "beacon", "#48c46a", 0.1)
    p["lockers"] = r = ot.block(s, "lockers", 3.2, 1.92, 48)
    r.fill(CNC)
    for k in range(8):
        x = 0.4 * k
        r.shade(r.box(x, 0, x + 0.025, 1.92), "#081018", 0.8)
        for y in (1.55, 1.63, 1.71):
            r.shade(r.box(x + 0.09, y, x + 0.31, y + 0.03), "#081018", 0.6)
        r.fill("#d0d4d8", r.box(x + 0.3, 0.9, x + 0.34, 1.05))
    for x, c in ((0.55, "#e8d060"), (2.15, "#e8e4d8")):
        r.fill(c, r.box(x, 1.1, x + 0.18, 1.3))
    ot.foot(r, 0.45)
    p["lockertop"] = ot.flat(s, "locker top", BLUEDK, 0.2)
    p["podium"] = r = ot.block(s, "podium", 0.76, 1.12, 56)
    r.fill("#4a5056")
    r.raised(0.08, 0.1, 0.68, 0.98, 0.05)
    r.fill("#e8e4d8", r.box(0.2, 1.0, 0.55, 1.1))
    return p


def coping(t, p, far):
    for way, at, a, b in (("south", 5.05, -7.06, 7.06), ("north", -5.05, -7.06, 7.06), ("east", 7.06, -5.05, 5.05), ("west", -7.06, -5.05, 5.05)):
        t.face(way, a, b, 5.945, TOP, at, p["cope"], whole=True, ground=False)


def model(t, p, st, far):
    # outside walls
    t.wall("south", 5.0, -7.0, 7.0, FY, 5.95, p["front"], [] if far else [BAY, LOBBY], Y0=0)
    t.wall("north", -5.0, -7.0, 7.0, FY, 5.95, p["back"], [] if far else [REAR], Y0=0)
    for way, x in (("east", 7.0), ("west", -7.0)):
        t.face(way, -5.0, 5.0, FY, 5.95, x, p["side"], Y0=0, whole=False)
    coping(t, p, far)
    if far:
        t.flat_up(-7.06, 7.06, -5.05, 5.05, TOP, p["roof"], whole=True)
    else:
        ot.parapet(t, p, -7.06, 7.06, -5.05, 5.05, DECK, TOP, 0.38, p["roof"], p["inpar"], p["cope"])
    # the stacks
    for x in (-5.0, -3.2):
        n = 6 if far else 8
        sh.round_wall(t, p["galv"], x, -2.5, 0.34, 5.73, 7.38, n)
        if not far:
            sh.round_wall(t, p["iron"], x, -2.5, 0.44, 7.38, 7.46, n)
        sh.cap(t, p["iron"], x, -2.5, 0.44 if not far else 0.36, 7.46 if not far else 7.38, n)
    t.face("south", -3.25, 3.25, 4.56, 5.52, 5.11, p["sign"], whole=True, ground=False)
    t.box((3.70, 3.05, 5.80), (6.2, 0.22, 1.6), p["iron"], sides="SEWU" if far else "SEWUD", per={"U": p["canopytop"], "D": p["canopyunder"]})
    t.flat_up(-7.12, 7.12, 5.0, 6.8, 0.036, p["conc"], whole=True)
    if far:
        t.box((1.40, 0.79, -5.75), (1.8, 1.5, 1.3), p["green"], sides="NEWU", per={"U": p["iron"]})
        return
    t.face("south", 1.54, 2.18, 1.31, 2.05, 5.11, p["plate"], whole=True, ground=False)
    for tx in (1.20, 6.20):
        a, b = (tx, 3.88, 5.02), (tx, 3.12, 6.42)
        pts = [b, a, (a[0], a[1] + 0.06, a[2]), (b[0], b[1] + 0.06, b[2])]
        uv = [(0, 0), (1.0, 0), (1.0, 0.1), (0, 0.1)]
        sh.shape(t, p["iron"], pts, uv, 0.9)
        sh.shape(t, p["iron"], [pts[1], pts[0], pts[3], pts[2]], uv, 0.9)
    # the frames of the two ways in, and the bollards
    for x in (-5.55, -1.25):
        t.box((x, 1.96, 5.02), (0.12, 3.84, 0.16), p["iron"], sides="SEW")
    t.box((-3.40, 3.90, 5.02), (4.42, 0.14, 0.16), p["iron"], sides="SEWUD")
    for x in (2.26, 4.14):
        t.box((x, 1.22, 5.02), (0.09, 2.38, 0.14), p["jamb"], sides="SEW")
    t.box((3.20, 2.42, 5.02), (1.98, 0.10, 0.14), p["jamb"], sides="SEWUD")
    for x in (-5.70, -1.10):
        t.box((x, 0.54, 5.36), (0.20, 1.04, 0.20), p["yellow"], sides="SNEWU")
    t.box((5.45, 0.46, 5.56), (1.66, 0.08, 0.46), p["bench"], sides="SNEWUD")
    for x in (4.82, 6.08):
        t.box((x, 0.23, 5.56), (0.14, 0.42, 0.42), p["iron"], sides="SNEW")
    # footing, the yard apron and the gas cage
    for way, at, a, b in (("south", 5.08, -7.08, 7.08), ("north", -5.08, -7.08, 7.08), ("east", 7.08, -5.08, 5.08), ("west", -7.08, -5.08, 5.08)):
        t.face(way, a, b, -0.45, 0.0, at, p["skirt"], whole=True, ground=False)
    t.flat_up(-0.1, 5.7, -6.7, -5.0, 0.036, p["conc"], whole=True)
    t.box((1.40, 1.56, -5.75), (1.80, 0.06, 1.30), p["iron"], sides="NEWUD")
    for x in (0.55, 2.25):
        for z in (-5.12, -6.38):
            t.box((x, 0.78, z), (0.06, 1.56, 0.06), p["iron"], sides="SNEW")
    for x, c in ((0.90, "green"), (1.22, "green"), (1.58, "red"), (1.90, "red")):
        sh.round_wall(t, p[c], x, -5.75, 0.11, 0.04, 1.32, 6)
        sh.cap(t, p["iron"], x, -5.75, 0.11, 1.32, 6, peak=0.06)
    cv.reveals(t, "south", 5.0, T, [BAY, LOBBY], p["jamb"], y_from=FY)
    cv.reveals(t, "north", -5.0, T, [REAR], p["jamb"], y_from=FY)

    t.inside()
    a, b, c, d, f = -6.68, 6.68, -4.68, 4.68, 0.045
    t.wall("north", d, a, b, f, 5.61, p["ifront"], [BAY, LOBBY], Y0=FY)
    t.wall("south", c, a, b, f, 5.61, p["iback"], [REAR], Y0=FY)
    t.face("east", c, d, f, 5.61, a, p["iwest"], whole=True)
    t.face("west", c, d, f, 5.61, b, p["ieast"], whole=True)
    t.flat_up(a, b, c, d, f, p["floor"], whole=True)
    t.flat_up(a, b, c, d, 5.60, p["ceil"], down=True, whole=True)
    for door, z0, z1 in ((BAY, d, 5.0), (LOBBY, d, 5.0), (REAR, -5.0, c)):
        t.flat_up(door[0] - door[1] / 2, door[0] + door[1] / 2, z0, z1, f, p["bench"], whole=True)
    # the crane, its trolley and hook, and the rolled-up bay door
    for z in (-1.20, 0.10):
        t.box((-2.40, 4.68, z), (8.2, 0.34, 0.20), p["yellow"], sides="SNEWUD")
    t.box((-2.80, 4.42, -0.55), (0.88, 0.42, 1.15), p["iron"], sides="SNEWD")
    t.box((-2.80, 3.85, -0.55), (0.20, 0.76, 0.20), p["yellow"], sides="SNEWD")
    t.box((-3.40, 4.18, 2.40), (4.10, 0.09, 3.40), p["alu"], sides="SNEWUD")
    # welding booths
    for z in (-4.40, -2.60, -0.80):
        t.box((-5.80, FY + 1.15, z), (1.65, 2.30, 0.10), p["screen"], sides="SNEU")
    for z in (-3.50, -1.70):
        t.box((-6.05, FY + 0.84, z), (0.95, 0.07, 1.10), p["iron"], sides="SNEUD", per={"U": p["steel"]})
        for dx in (-0.38, 0.38):
            for dz in (-0.44, 0.44):
                t.box((-6.05 + dx, FY + 0.41, z + dz), (0.06, 0.82, 0.06), p["iron"], sides="SNEW")
        t.box((-5.00, FY + 2.08, z), (0.06, 0.44, 1.65), p["curtain"], sides="EW")
    for x in (2.50, 5.10):
        t.box((x, FY + 1.05, -2.35), (1.65, 2.10, 1.45), p["cncside"], sides="SNEWU", per={"S": p["cnc"], "U": p["lockertop"]})
        t.box((x + 0.94, FY + 1.32, -1.78), (0.34, 0.42, 0.16), p["iron"], sides="SNEWUD", per={"S": p["console"]})
        t.box((x, FY + 2.21, -2.35), (0.14, 0.22, 0.14), p["beacon"], sides="SNEWU")
    t.box((6.36, FY + 0.96, 2.50), (0.56, 1.92, 3.20), p["lockertop"], sides="SNWU", per={"W": p["lockers"]})
    t.box((1.10, FY + 0.56, 2.20), (0.76, 1.12, 0.56), p["podium"], sides="SNEWU", per={"U": p["iron"]})


ot.build(__file__, "oxgate_tech_shop", {"": {"seed": 1974}}, paint, model,
         "The college's welding and diesel hall, painted: buff brick under ribbed blue steel with a blank board, the "
         "drive-in bay, the lobby door and canopy, two fume stacks and the gas cage; the shop walked in.")
