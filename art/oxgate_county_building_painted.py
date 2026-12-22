"""Oxgate's county building and jail, painted: 1970s precast, smoked glass, jail brick and the lobby are pictures.

Run with:  python3 art/build.py oxgate_county_building_painted
Today's shape and solid (art/oxgate_county_building.py), on art/lib/oc_trade.py. The signs stay blank. Somebody has left
the mop out in the lobby, a sock is drying in one cell window and the ball is still up on the yard.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_public as cv
import oc_painter as op
import oc_trade as ot

PRECAST, SHADE_C, BRICK, BRONZE, STEEL, ORANGE = "#cfc6b0", "#aca38e", "#6e4438", "#4a3c2a", "#8a9096", "#d8702a"
PLASTER, WOOD, TERRAZZO = "#ddd6c2", "#8a5c34", "#b8b0a0"
W, E, N, S, T = -38.0, 38.0, -16.4, 16.4, 0.42
FY, FL, GF, OFF, PAR, JAIL, CEIL = 0.08, 0.14, 4.4, 12.6, 13.6, 8.8, 4.4
DOOR = [(0.0, 3.4, FY, FY + 2.8)]
WINS = (-28.0, -18.0, -9.0, 9.0, 18.0, 28.0)
SPX, SP = 20.7, [(20.7, 6.4, 0.0, 4.2)]
YX0, YX1, YZ0, YZ1 = -30.0, 16.0, -14.5, -2.0


def precast(r, wide=2.0):
    r.fill(PRECAST)
    r.mottle(0.25, 0.25, 0.09)
    r.mottle(3.0, 2.2, 0.07)
    x = wide
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.05, r.mh), "#5a5444", 0.45)
        x += wide
    y = GF
    while y < r.mh - 0.2:
        r.shade(r.box(0, y, r.mw, y + 0.06), "#5a5444", 0.45)
        y += 3.8


def smoked(r, x0, y0, x1, y1, step=2.0, blinds=True):
    """A ribbon of dark bronze glass: lights every `step` metres, a few with blinds half down."""
    r.fill(BRONZE, r.box(x0, y0, x1, y1))
    x, k = x0 + 0.05, 0
    while x < x1 - 0.3:
        b = min(x + step - 0.1, x1 - 0.05)
        op.pane(r, x, y0 + 0.08, b, y1 - 0.08, seed_x=k * 1.7, blind=(0, 0, 0.35, 0, 0.6, 0, 0)[(k * 3) % 7] if blinds else 0,
                warm=0.6 if k % 11 == 4 else 0.0)
        x += step
        k += 1
    r.shade(r.box(x0, y0, x1, y1), "#6a4a20", 0.22)


def slit(r, u, y, lamp=False):
    r.fill("#8a857a", r.box(u - 0.23, y - 0.88, u + 0.23, y - 0.76))
    r.fill("#24282c", r.box(u - 0.15, y - 0.77, u + 0.15, y + 0.77))
    op.pane(r, u - 0.11, y - 0.72, u + 0.11, y + 0.72, lights=True, warm=0.7 if lamp else 0.0, seed_x=u)
    r.fill("#8a9096", r.box(u - 0.015, y - 0.72, u + 0.015, y + 0.72))
    r.shade(r.box(u - 0.2, y - 1.4, u + 0.2, y - 0.88), "#2a140c", 0.3)


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "office front", 76.0, PAR, 13.2)
    precast(r)
    for x in WINS:
        u = x - W
        r.fill(SHADE_C, r.box(u - 3.0, 0.72, u + 3.0, 3.5))
        smoked(r, u - 2.8, 0.9, u + 2.8, 3.3, 1.4)
    r.fill("#8a857a", r.box(0, 0, 76, 0.6))
    for y in (6.4, 10.2):
        smoked(r, 2.0, y - 0.975, 74.0, y + 0.975, 2.0)
        r.shade(r.box(2.0, y - 1.35, 74.0, y - 0.975), "#3a3428", 0.45)
    r.fill(SHADE_C, r.box(0, OFF + 0.1, 76, PAR))
    cv.band(r, PAR - 0.18, PAR, PRECAST)
    r.fill("#141418", r.box(38 - 1.7, 0, 38 + 1.7, FY + 2.8))                      # cut away near; the far copy's door
    r.shade(r.box(33.0, 0, 43.0, 3.4), "#3a3428", 0.3)
    cv.weather(r, 24, 0.35)
    p["fin"] = r = ot.block(s, "sun fin", 0.72, OFF - GF + 0.2, 30)
    r.fill(PRECAST)
    r.mottle(0.3, 1.6, 0.12)
    r.drip(0.36, r.mh, 3.0, 0.2, "#5a5448", 0.35)
    r.drip(0.2, r.mh * 0.55, 1.6, 0.14, "#5a5448", 0.3)
    p["sign"] = r = ot.block(s, "blank sign", 18.0, 1.35, 30)
    r.fill("#ece7d6")
    r.mottle(2.0, 0.8, 0.06)
    r.raised(0.12, 0.1, 17.88, 1.25, 0.1, sunk=True)
    for x in (0.55, 17.45):
        r.fill(BRONZE, r.oval(x, 0.68, 0.09, 0.09))
    r.drip(0.55, 0.6, 0.6, 0.12, "#8a5a30", 0.5)
    p["side"] = r = ot.block(s, "office side", 16.4, PAR, 24)
    precast(r, 2.73)
    for y in (6.4, 10.2):
        for u in (2.0, 6.2, 10.4):
            smoked(r, u, y - 0.95, u + 2.6, y + 0.95, 1.3)
    r.fill("#8a857a", r.box(0, 0, 16.4, 0.6))
    r.fill(SHADE_C, r.box(0, OFF + 0.1, 16.4, PAR))
    cv.band(r, PAR - 0.18, PAR, PRECAST)
    cv.weather(r, 7, 0.4)
    p["over"] = r = ot.block(s, "office back", 76.0, PAR - JAIL, 12)
    precast(r)
    smoked(r, 6.0, 1.2, 30.0, 2.6, 2.0)
    cv.weather(r, 14, 0.25)

    def jail(r):
        cv.bricks(r, BRICK, "#9a8c7c", course=0.2, length=0.62)
        r.fill("#8a857a", r.box(0, JAIL - 0.3, r.mw, JAIL))
        r.shade(r.box(0, JAIL - 0.42, r.mw, JAIL - 0.3), "#2a140c", 0.5)
    p["rear"] = r = ot.block(s, "jail rear", 76.0, JAIL, 13.2)                     # u = 38 - x
    jail(r)
    for k, x in enumerate(range(-33, 15, 4)):
        for j, y in enumerate((2.6, 6.4)):
            slit(r, E - x, y, (k * 2 + j) % 9 == 3)
    r.fill("#d8d4c8", r.box(E + 5 - 0.1, 5.75, E + 5 + 0.07, 6.15))                # the sock
    u = E - SPX
    r.fill(STEEL, r.box(u - 3.4, 0, u + 3.4, 4.42))
    r.fill("#101214", r.box(u - 3.2, 0, u + 3.2, 4.2))
    r.fill("#9aa0a4", r.box(3.0, 0.4, 4.4, 1.8))                                    # louvres and a meter
    for k in range(5):
        r.shade(r.box(3.1, 0.55 + 0.22 * k, 4.3, 0.63 + 0.22 * k), "#14181a", 0.7)
    cv.weather(r, 24, 0.5)
    p["jail side"] = r = ot.block(s, "jail side", 16.4, JAIL, 24)
    jail(r)
    for u in (2.9, 6.6, 10.3, 14.0):
        for y in (2.6, 6.4):
            slit(r, u, y, u > 13 and y > 3)
    cv.weather(r, 6, 0.5)
    p["jail roof"] = r = ot.block(s, "jail roof", 76.0, 16.4, 12)
    r.fill("#55524c")
    r.mottle(2.0, 2.0, 0.14)
    for k in range(1, 4):
        r.shade(r.box(0, 4.1 * k, 76, 4.1 * k + 0.12), "#1a1814", 0.5)
    p["roof"] = r = ot.block(s, "office roof", 38.0, 8.2, 16)
    r.fill("#505256")
    r.mottle(1.6, 1.6, 0.14)
    for k in range(1, 6):
        r.shade(r.box(6.3 * k, 0, 6.3 * k + 0.1, 8.2), "#14161a", 0.5)
    p["cope"] = r = ot.strip(s, "coping", 6.0, 0.6, 30)
    r.fill(SHADE_C)
    r.mottle(0.5, 0.3, 0.1)
    for k in range(3):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.05, 0.6), "#4a4434", 0.6)
    p["plant"] = r = ot.block(s, "penthouse", 12.0, 2.5, 26)
    precast(r, 1.5)
    for x in (1.0, 7.4):
        r.fill("#6a6e72", r.box(x, 0.5, x + 3.2, 1.9))
        for k in range(6):
            r.shade(r.box(x, 0.6 + 0.21 * k, x + 3.2, 0.68 + 0.21 * k), "#14181a", 0.65)
    cv.door(r, 5.2, 0.0, 6.2, 2.1, "#5a5e62", glass=False, pair=False)
    p["canopy"] = r = ot.block(s, "canopy front", 9.6, 0.55, 80)
    r.fill(SHADE_C)
    r.mottle(1.0, 0.3, 0.08)
    r.fill("#ece7d6", r.box(1.0, 0.05, 8.6, 0.5))
    r.raised(1.05, 0.08, 8.55, 0.47, 0.035, sunk=True)
    p["shade"] = ot.flat(s, "dark precast", "#9a917e", 0.14)
    p["post"] = r = ot.block(s, "canopy post", 0.42, 3.5, 40)
    r.fill(SHADE_C)
    r.mottle(0.2, 0.6, 0.14)
    cv.weather(r, 0, 0.6)
    p["bronze"] = ot.flat(s, "bronze", BRONZE, 0.2, 32, 24)
    p["leaf"] = r = ot.block(s, "lobby door leaf", 1.2, 2.76, 56)
    cv.door(r, 0.04, 0.0, 1.16, 2.72, BRONZE, pair=False, brass="#c8c8c0")
    p["steel"] = ot.flat(s, "galvanised", "#a8aeb2", 0.16, 32, 24)
    p["orange"] = ot.flat(s, "orange", ORANGE, 0.14, 32, 24)
    p["inner door"] = r = ot.block(s, "sally port door", 6.4, 4.2, 40)
    cv.bricks(r, BRICK, "#9a8c7c", course=0.2, length=0.62)
    r.fill("#c8a020", r.box(0.6, 0, 5.8, 4.05))
    r.fill("#3c4248", r.box(0.8, 0, 5.6, 3.9))
    for k in range(1, 9):
        r.shade(r.box(0.8, 0.43 * k, 5.6, 0.43 * k + 0.05), "#0c0e10", 0.6)
    r.fill("#101418", r.box(1.4, 2.5, 2.2, 2.9) + r.box(4.2, 2.5, 5.0, 2.9))
    r.fill("#c83a30", r.oval(6.1, 2.4, 0.09, 0.09))
    r.fill("#8a9096", r.box(5.95, 1.3, 6.3, 1.8))
    ot.under(r, 0.5, 1.0)
    p["port wall"] = r = ot.block(s, "sally port wall", 9.2, 4.2, 30)
    cv.bricks(r, BRICK, "#9a8c7c", course=0.2, length=0.62)
    r.fill(ORANGE, r.box(0, 0.9, 9.2, 1.1), 0.8)
    r.fill("#6a6e72", r.box(0, 3.5, 9.2, 3.62))
    cv.weather(r, 3, 0.5)
    ot.under(r, 0.55, 1.2)
    p["port floor"] = r = ot.block(s, "sally port floor", 6.4, 9.2, 24)
    r.fill("#8a887e")
    r.mottle(0.8, 0.8, 0.16)
    r.fill("#d8b820", r.box(0.7, 0, 0.85, 9.2) + r.box(5.55, 0, 5.7, 9.2), 0.85)
    r.shade(r.oval(3.2, 4.0, 0.9, 1.8, 0.9), "#141210", 0.45)
    p["yard"] = r = ot.block(s, "exercise yard", YX1 - YX0, YZ1 - YZ0, 20)
    r.fill("#8c8a82")
    r.mottle(0.9, 0.9, 0.16)
    white = "#e8e4d8"
    r.fill(white, r.box(1.2, 1.2, 17.2, 1.35) + r.box(1.2, 11.15, 17.2, 11.3) + r.box(17.05, 1.2, 17.2, 11.3) + r.box(1.2, 1.2, 1.35, 11.3), 0.85)
    r.fill("#a85a3a", r.box(1.35, 4.6, 6.6, 7.9), 0.75)
    r.fill(white, r.oval(6.6, 6.25, 1.75, 1.75) * (1 - r.oval(6.6, 6.25, 1.6, 1.6)))
    r.fill(ORANGE, r.oval(11.3, 3.1, 0.2, 0.2))                                      # the ball
    for x in (24.0, 31.0, 38.0):                                                     # benches and a weight mat
        r.shade(r.box(x, 9.6, x + 3.0, 10.4), "#2a241c", 0.55)
    r.fill("#38506a", r.box(30.0, 3.0, 35.0, 6.0), 0.8)

    # ---- the lobby
    p["floor"] = r = ot.strip(s, "lobby floor", 8.0, 8.0, 28)
    r.fill(TERRAZZO)
    r.mottle(0.1, 0.1, 0.18)
    r.mottle(2.0, 2.0, 0.08)
    for k in range(4):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.035, 8) + r.box(0, 2.0 * k, 8, 2.0 * k + 0.035), "#4a4438", 0.5)
    p["ceiling"] = r = ot.strip(s, "lobby ceiling", 8.0, 4.0, 16)
    r.fill("#dcd8c8")
    r.mottle(1.0, 1.0, 0.07)
    for k in range(7):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.04, 4), "#6a6458", 0.45)
    for k in range(3):
        r.shade(r.box(0, 1.33 * k, 8, 1.33 * k + 0.04), "#6a6458", 0.45)
    r.fill("#fff6c8", r.box(2.5, 1.45, 4.7, 2.55))
    r.shade(r.oval(6.6, 3.2, 0.5, 0.4, 0.8), "#8a7040", 0.14)
    p["wall"] = r = ot.strip(s, "lobby wall", 6.0, CEIL - FL, 40)
    cv.room(r, PLASTER, "#8a6238", 1.2, "#4a3422")
    r.fill("#c8742a", r.box(0, 1.55, 6.0, 1.85))                                     # the 1970s stripe
    r.fill("#8a4a20", r.box(0, 1.38, 6.0, 1.5))
    p["pane in"] = r = ot.block(s, "lobby window", 5.8, 2.6, 36)
    r.fill(BRONZE)
    ot.glazing(r, 0.14, 0.14, 5.66, 2.46, panes=4, frame=BRONZE, day=True)
    r.shade(r.box(0.14, 0.14, 5.66, 2.46), "#6a4a20", 0.2)
    p["notices"] = r = ot.block(s, "county notices", 3.2, 1.8, 60)
    r.fill("#5a3a22")
    r.fill("#b8945c", r.box(0.1, 0.1, 3.1, 1.7))
    for x, y, c in ((0.25, 0.3, "#f0eadc"), (0.85, 0.8, "#e8d870"), (1.5, 0.25, "#a8c8d8"), (1.7, 0.95, "#f0eadc"), (2.4, 0.6, "#e8a0a0")):
        r.fill(c, r.box(x, y, x + 0.5, y + 0.64))
        for k in range(4):
            r.shade(r.box(x + 0.06, y + 0.12 + 0.11 * k, x + 0.42, y + 0.135 + 0.11 * k), "#303040", 0.55)
        r.fill("#c03a30", r.oval(x + 0.25, y + 0.6, 0.03, 0.03))
    p["clock"] = r = ot.block(s, "clock and flag", 2.4, 2.8, 56)
    r.fill(PLASTER)
    r.fill("#8a6238", r.oval(1.7, 2.2, 0.4, 0.4))
    r.fill("#f0eadc", r.oval(1.7, 2.2, 0.32, 0.32))
    r.fill("#1c1c22", r.line(1.7, 2.2, 1.7, 2.45, 0.035) + r.line(1.7, 2.2, 1.56, 2.08, 0.05))
    cv.flag(r, 0.35, 0.1, 1.1, 2.4)
    p["mop"] = r = ot.block(s, "mop and sign", 1.4, 1.7, 56)
    r.fill(PLASTER)
    r.fill("#8a6238", r.box(0, 0, 1.4, 1.2))
    r.fill("#a8884a", r.line(0.3, 0.25, 0.55, 1.65, 0.05))
    r.fill("#d8d4c4", r.poly([(0.12, 0.3), (0.44, 0.34), (0.5, 0.02), (0.05, 0.02)]))
    r.fill("#e8c020", r.poly([(0.75, 0.02), (1.3, 0.02), (1.14, 0.75), (0.9, 0.75)]))
    r.fill("#1c1c14", r.oval(1.02, 0.5, 0.07, 0.07) + r.line(0.92, 0.2, 1.1, 0.36, 0.05))
    p["counter"] = r = ot.strip(s, "county counter", 3.5, 1.1, 60)
    r.fill(WOOD)
    r.mottle(0.12, 0.8, 0.14)
    for k in range(3):
        r.raised(0.1 + 1.15 * k, 0.14, 1.1 + 1.15 * k, 0.9, 0.045, sunk=True)
    r.fill("#c8742a", r.box(0, 0.96, 3.5, 1.1))
    p["top"] = r = ot.block(s, "counter top", 14.0, 1.0, 40)
    r.fill("#c8c0ac")
    r.mottle(0.4, 0.3, 0.14)
    for x in (1.2, 4.6, 8.1, 11.6):
        r.fill("#f0ecdc", r.box(x, 0.2, x + 0.45, 0.75))
        r.fill("#2a2c30", r.box(x + 0.7, 0.45, x + 1.2, 0.85))
        r.fill("#b8a888", r.box(x - 0.6, 0.25, x - 0.2, 0.6))
    r.fill("#c83a30", r.oval(7.0, 0.35, 0.14, 0.14))                                  # take a number
    r.fill("#f0ecdc", r.box(6.93, 0.1, 7.07, 0.3))
    p["bench"] = r = ot.strip(s, "lobby bench", 4.8, 0.48, 40)
    r.fill(WOOD)
    r.mottle(1.2, 0.08, 0.16)
    for k in range(4):
        r.fill("#4a3422", r.box(1.2 * k, 0, 1.2 * k + 0.07, 0.48))
    r.shade(r.box(0, 0.22, 4.8, 0.25), "#20140a", 0.7)
    return p


def outside(t, p, far):
    t.wall("south", S, W, E, 0, PAR, p["front"], [] if far else DOOR)
    for way, x in (("west", W), ("east", E)):
        t.face(way, 0, S, 0, PAR, x, p["side"], whole=True)
        t.face(way, N, 0, 0, JAIL, x, p["jail side"], whole=True)
    t.face("north", W, E, JAIL, PAR, 0, p["over"], whole=True, ground=False)
    t.wall("north", N, W, E, 0, JAIL, p["rear"], [] if far else SP)
    t.flat_up(W, E, N, 0, JAIL, p["jail roof"], whole=True)
    # the office roof inside its parapet, and the penthouse
    t.flat_up(W + 0.6, E - 0.6, 0.6, S - 0.6, 12.96, p["roof"], whole=True)
    if not far:
        for way, at, a0, a1 in (("south", 0.6, W + 0.6, E - 0.6), ("north", S - 0.6, W + 0.6, E - 0.6), ("east", W + 0.6, 0.6, S - 0.6), ("west", E - 0.6, 0.6, S - 0.6)):
            t.face(way, a0, a1, 12.96, PAR, at, p["cope"], ground=False)
        for x0, x1, z0, z1 in ((W, E, 0.0, 0.6), (W, E, S - 0.6, S), (W, W + 0.6, 0.6, S - 0.6), (E - 0.6, E, 0.6, S - 0.6)):
            t.flat_up(x0, x1, z0, z1, PAR, p["cope"])
    t.box((-20.0, 14.15, 8.0), (12.0, 2.5, 7.0), p["plant"], sides="SEWU" if far else "SNEWU", per={"U": p["cope"]})
    # sun fins and the blank sign across them
    for x in () if far else range(-36, 37, 4):
        t.box((x, (GF + OFF) / 2, S + 0.36), (0.48, OFF - GF + 0.2, 0.72), p["fin"], sides="SEW")
    t.box((0, 11.95, S + 0.8), (18.0, 1.35, 0.14), p["sign"], sides="S" if far else "SEWUD")
    # the entrance canopy on its posts
    t.box((0, 3.65, S + 0.72), (9.6, 0.55, 1.44), p["canopy"], sides="SEWU" if far else "SEWUD", per={"E": p["shade"], "W": p["shade"], "U": p["shade"], "D": p["shade"]})
    for x in (-4.4, 4.4):
        t.box((x, 1.75, S + 1.18), (0.42, 3.5, 0.42), p["post"], sides="SEW" if far else "SNEW")
    # the exercise yard on the jail roof
    t.flat_up(YX0, YX1, YZ0, YZ1, JAIL + 0.2, p["yard"], whole=True)
    top = JAIL + 3.4
    for y in (top,) if far else (JAIL + 1.1, JAIL + 2.25, top):
        for z in (YZ0, YZ1):
            cv.strut(t, p["steel"], (YX0, y, z), (YX1, y, z), 0.09)
        for x in (YX0, YX1):
            cv.strut(t, p["steel"], (x, y, YZ0), (x, y, YZ1), 0.09)
    if far:
        return
    for x in range(-30, 17, 4):
        for z in (YZ0, YZ1):
            cv.strut(t, p["steel"], (x, JAIL, z), (x, JAIL + 3.4, z), 0.12)
    for z in (-11.4, -8.3, -5.2):
        for x in (YX0, YX1):
            cv.strut(t, p["steel"], (x, JAIL, z), (x, JAIL + 3.4, z), 0.12)
    cv.strut(t, p["steel"], (-27.5, JAIL, -8.75), (-27.5, JAIL + 3.3, -8.75), 0.18)
    t.box((-26.8, JAIL + 3.15, -8.75), (0.1, 1.1, 1.65), p["cope"], sides="SNEWU")
    t.box((-26.35, JAIL + 2.85, -8.75), (0.55, 0.08, 0.55), p["orange"], sides="SNEUD")
    # the sally port
    a, b = SPX - 3.2, SPX + 3.2
    t.face("east", N, -7.2, 0, 4.2, a, p["port wall"], whole=True)
    t.face("west", N, -7.2, 0, 4.2, b, p["port wall"], whole=True)
    t.face("north", a, b, 0, 4.2, -7.45, p["inner door"], whole=True)
    t.flat_up(a, b, N, -7.45, 0.12, p["port floor"], whole=True)
    t.flat_up(a, b, N, -7.45, 4.2, p["port floor"], light=0.5, down=True, whole=True)
    t.box((SPX, 4.05, N - 0.14), (5.6, 0.34, 0.28), p["steel"], sides="NEWUD")
    for x in (SPX - 2.75, SPX + 2.75):
        t.box((x, 0.55, N - 0.35), (0.22, 1.1, 0.22), p["orange"], sides="SNEWU")
    cv.reveals(t, p["bronze"], "x", S - T, S, 0.0, 3.4, FY, 2.8)
    for x in (-1.62, 1.62):
        t.box((x, FY + 1.4, S - T - 0.6), (0.08, 2.76, 1.2), p["leaf"], sides="EW")


def inside(t, p):
    a, b, c, d = W + T, E - T, 0.5, S - T
    t.flat_up(a, b, c, d, FL, p["floor"])
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True)
    t.wall("north", d, a, b, FL, CEIL, p["wall"], DOOR)
    t.face("south", a, b, FL, CEIL, c, p["wall"])
    t.face("east", c, d, FL, CEIL, a, p["wall"])
    t.face("west", c, d, FL, CEIL, b, p["wall"])
    for x in WINS:
        t.face("north", x - 2.9, x + 2.9, 0.8, 3.4, d - 0.02, p["pane in"], whole=True, ground=False)
    for x in (-24.0, 6.0):
        t.face("south", x, x + 3.2, 1.9, 3.7, c + 0.02, p["notices"], whole=True, ground=False)
    t.face("south", -1.2, 1.2, FL, FL + 2.8, c + 0.02, p["clock"], whole=True, ground=False)
    t.face("south", 33.0, 34.4, FL, FL + 1.7, c + 0.03, p["mop"], whole=True, ground=False)
    t.box((0, FY + 0.55, 4.2), (14.0, 1.1, 1.0), p["counter"], sides="SNEW")
    t.flat_up(-7.0, 7.0, 3.7, 4.7, FY + 1.1, p["top"], whole=True)
    for x in (-14.0, 14.0):
        t.box((x, FY + 0.24, 9.0), (4.8, 0.48, 0.7), p["bench"], sides="SNEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_county_building", {"": {"seed": 77}}, paint, model,
         "Oxgate's county building and jail, painted: the 1970s precast office front with sun fins, smoked glass, blank "
         "signs and canopy, the walkable lobby with its counter and benches, the shut brick jail with slit windows, its "
         "fenced rooftop yard and hoop, and the open sally port with the steel door inside.")
