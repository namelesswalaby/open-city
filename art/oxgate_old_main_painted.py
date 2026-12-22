"""Old Main, the oldest hall of Oxgate's university, painted: brick, limestone, windows, clocks and the memorial hall.

Run with:  python3 art/build.py oxgate_old_main_painted
Today's shape and solid (art/oxgate_old_main.py), on art/lib/oc_trade.py. The tablet over the door stays blank. A
student has left a satchel on a bench by the archive cases, and ivy is taking the west wing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_public as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

BRICK, MORTAR, LIME, LDARK, SLATE, BRONZE = "#8c4434", "#bca890", "#d6cdb6", "#9a9280", "#464a54", "#4e4028"
OAK, PLASTER, COPPER, BRASS = "#7a5030", "#ddd6c2", "#5a8a78", "#c8a23f"
W, E, N, S, T = -35.0, 35.0, -30.0, 30.0, 0.48
SW, SE, SN, SS, PS = -21.0, 21.0, -13.0, 13.0, 19.6
F1, F2, F3, F4, EAVE, RIDGE = 1.44, 5.64, 9.64, 13.64, 17.64, 22.8
FL, CEIL = 1.47, 5.28
TZ, TW = 14.5, 5.2
FRONT = [(0.0, 3.4, F1, F1 + 3.4)]
REAR = [(0.0, 2.6, F1, F1 + 2.8)]
NXS = (-16.0, -10.5, -5.5, 5.5, 10.5, 16.0)


def brick_side(r, windows, dice, w=1.55, quoins=(), ivy=0.0):
    """A side of the hall: rock-faced basement, four storeys of windows, limestone belts."""
    cv.bricks(r, BRICK, MORTAR, course=0.16, length=0.5)
    base = r.box(0, 0, r.mw, F1)
    r.fill(LDARK, base)
    for k in range(3):
        r.shade(r.box(0, 0.48 * k, r.mw, 0.48 * k + 0.05), "#24201a", 0.6)
    x = 0.4
    while x < r.mw:
        for j in range(3):
            r.shade(r.box(x + 0.45 * (j % 2), 0.48 * j, x + 0.45 * (j % 2) + 0.04, 0.48 * j + 0.48), "#24201a", 0.55)
        x += 1.1
    for u, floors in windows:
        for fi in floors:
            y0, y1 = (F1, F2, F3, F4)[fi] + 0.9, (F1, F2, F3, F4)[fi] + 3.1
            cv.sash(r, u - w / 2, y0, u + w / 2, y1, "#3a4a3c", LIME, "round" if fi == 3 else "flat", 1,
                    float(dice.choice((0, 0, 0, 0.3, 0.55))), lamp=0.6 if dice.random() < 0.09 else 0.0, seed=u + fi)
    for u in quoins:
        y, k = F1, 0
        while y < EAVE - 0.3:
            half = 0.5 if k % 2 else 0.34
            r.fill(LIME, r.box(u - half, y + 0.03, u + half, y + 0.45))
            r.shade(r.box(u - half, y, u + half, y + 0.05), "#3a3020", 0.4)
            y += 0.45
            k += 1
    cv.band(r, F1 - 0.08, F1 + 0.08, LIME)
    for y in (F2, F4):
        cv.band(r, y - 0.12, y + 0.12, LIME)
    r.shade(r.box(0, EAVE - 0.8, r.mw, EAVE - 0.22), "#2a1810", 0.4)
    cv.weather(r, int(r.mw / 4), 0.4)
    if ivy:
        m = op.ramp(r.noise(0.5, 0.5), 0.42, 0.55) * np.clip(1.6 - r.Y / ivy - 0.6 * r.noise(2.0, 3.0), 0, 1)
        r.fill("#3e5c2c", np.clip(m, 0, 1), 0.92)
        r.fill("#6a8a3a", np.clip(m * op.ramp(r.noise(0.13, 0.13), 0.55, 0.7), 0, 1))


def clock_face(r, u, y, rad):
    r.fill(LIME, r.oval(u, y, rad + 0.28, rad + 0.28))
    r.fill(BRONZE, r.oval(u, y, rad + 0.1, rad + 0.1))
    r.fill("#f2ead0", r.oval(u, y, rad - 0.08, rad - 0.08))
    for k in range(12):
        a = k * math.pi / 6
        r.fill("#2a2418", r.line(u + (rad - 0.38) * math.sin(a), y + (rad - 0.38) * math.cos(a), u + (rad - 0.14) * math.sin(a),
                                 y + (rad - 0.14) * math.cos(a), 0.09 if k % 3 else 0.15))
    r.fill("#1c1812", r.line(u, y, u - rad * 0.5, y + rad * 0.32, 0.17) + r.line(u, y, u + rad * 0.62, y + rad * 0.4, 0.1))
    r.fill(BRONZE, r.oval(u, y, 0.14, 0.14))
    op.glows(r, u - rad * 0.7, y - rad * 0.7, u + rad * 0.7, y + rad * 0.7)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)
    every = (0, 1, 2, 3)
    p["end"] = r = ot.block(s, "wing front", 14.0, EAVE, 23)
    brick_side(r, [(u, every) for u in (3.4, 7.0, 10.6)], dice, quoins=(0.3, 13.7))
    p["end ivy"] = r = ot.block(s, "west wing front", 14.0, EAVE, 23)
    brick_side(r, [(u, every) for u in (3.4, 7.0, 10.6)], dice, quoins=(0.3, 13.7), ivy=9.0)
    p["outer"] = r = ot.block(s, "wing outer", 60.0, EAVE, 16.5)
    brick_side(r, [(6.0 + 6.0 * k, every) for k in range(9)], dice, quoins=(0.3, 59.7))
    p["inner"] = r = ot.block(s, "wing inner", 60.0, EAVE, 14)
    brick_side(r, [(u, every) for u in (6.0, 11.5, 48.5, 54.0)], dice, quoins=(0.3, 59.7), ivy=4.0)
    p["south"] = r = ot.block(s, "spine front", 42.0, EAVE, 18)                      # u = x + 21
    brick_side(r, [(21 - 15.9, (0,)), (21 + 15.9, (0,)), (21 - 16.0, (1, 2, 3)), (21 + 16.0, (1, 2, 3))], dice, w=2.0)
    p["north"] = r = ot.block(s, "spine back", 42.0, EAVE, 18)                       # u = 21 - x
    brick_side(r, [(21 - x, every) for x in NXS] + [(21.0, (1, 2, 3))], dice)
    r.fill(LIME, r.box(21 - 1.55, F1, 21 + 1.55, F1 + 3.1))
    r.fill("#24180e", r.box(21 - 1.3, F1, 21 + 1.3, F1 + 2.8))                       # cut away near; the far copy's door
    p["pavilion"] = r = ot.block(s, "entrance pavilion", 21.6, EAVE, 26)              # u = x + 10.8
    brick_side(r, [(10.8 - 6.8, (0,)), (10.8 + 6.8, (0,))] + [(10.8 + x, (1, 2, 3)) for x in (-6.8, -3.2, 0.0, 3.2, 6.8)], dice, quoins=(0.35, 21.25))
    r.fill(LIME, r.oval(10.8, F1 + 3.4, 2.4, 2.4) * r.box(7.9, F1 + 3.4, 13.7, 7.6))  # a pointed stone head
    r.fill(LIME, r.box(10.8 - 2.8, F1, 10.8 + 2.8, F1 + 4.3))
    r.shade(r.oval(10.8, F1 + 3.4, 2.0, 2.0) * (1 - r.oval(10.8, F1 + 3.4, 1.8, 1.8)), "#5a5040", 0.5)
    r.fill("#24180e", r.box(10.8 - 1.7, F1, 10.8 + 1.7, F1 + 3.4))
    p["cheek"] = r = ot.block(s, "pavilion side", PS - SS, EAVE, 18)
    brick_side(r, [], dice, quoins=(0.25, 6.3))

    # ---- the tower
    p["tower"] = r = ot.block(s, "clock tower", 10.4, 16.3, 28)                       # v = y - 17.5
    cv.bricks(r, BRICK, MORTAR, course=0.16, length=0.5)
    for y in (24.0, 27.6, 33.6):
        cv.band(r, y - 17.5 - 0.22, y - 17.5 + 0.22, LIME)
    for du in (-1.4, 1.4):
        u = 5.2 + du
        r.fill(LIME, r.box(u - 0.9, 6.8, u + 0.9, 9.0) + r.oval(u, 9.0, 0.9, 0.9) * r.box(u - 0.9, 9.0, u + 0.9, 10.0))
        r.fill("#1c1a18", r.box(u - 0.65, 7.0, u + 0.65, 9.0) + r.oval(u, 9.0, 0.65, 0.7) * r.box(u - 0.65, 9.0, u + 0.65, 9.8))
        for k in range(7):
            r.fill("#5a5448", r.box(u - 0.65, 7.1 + 0.34 * k, u + 0.65, 7.22 + 0.34 * k))
    clock_face(r, 5.2, 30.6 - 17.5, 1.75)
    for u in (3.9, 5.2, 6.5):
        cv.sash(r, u - 0.35, 2.4, u + 0.35, 4.4, "#3a4a3c", LIME, "round", 0, seed=u)
    cv.weather(r, 6, 0.3)
    p["lime"] = r = ot.strip(s, "limestone", 6.0, 0.55, 40)
    r.fill(LIME)
    r.mottle(0.5, 0.3, 0.1)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.03, 0.55), "#4a4030", 0.5)
    r.shade(r.box(0, 0, 6, 0.09), "#3a3020", 0.5)
    r.light(r.box(0, 0.47, 6, 0.55), alpha=0.35)
    p["quoin"] = r = ot.block(s, "buttress", 1.3, 17.4, 16)
    cv.ashlar(r, LIME, "#8f8672", 0.9, 0.5)
    cv.weather(r, 2, 0.3)
    p["stone"] = r = ot.flat(s, "dressed stone", "#cec5ae", 0.16, 64, 32)
    p["spire"] = r = ot.block(s, "spire slate", 11.0, 9.4, 22)
    op.shingles(r, SLATE, row=0.34, tab=0.42)
    r.mottle(3.0, 2.0, 0.1, warm=False)
    r.shade(r.box(0, 3.0, 11, 3.5), "#1c2028", 0.4)
    p["copper"] = r = ot.flat(s, "copper finial", COPPER, 0.22, 48, 32)
    p["slate"] = r = ot.block(s, "roof slate", 30.0, 9.0, 20)
    op.shingles(r, SLATE, row=0.36, tab=0.46)
    r.mottle(4.0, 2.5, 0.1, warm=False)
    for _ in range(14):
        r.fill("#6a6670", r.box(*(lambda x, y: (x, y, x + 0.46, y + 0.36))(float(r.rng.uniform(0, 29)), float(r.rng.uniform(0, 8.4)))), 0.7)
    r.shade((1 - op.ramp(r.Y, 0, 2.5)) * op.ramp(r.noise(1.4, 0.8), 0.5, 0.8), "#4a5a30", 0.5)
    p["gable"] = r = ot.block(s, "wing gable", 14.8, RIDGE - EAVE, 30)
    cv.bricks(r, BRICK, MORTAR, course=0.16, length=0.5)
    r.fill(LIME, r.oval(7.4, 1.9, 0.9, 0.9))
    r.fill("#2a303a", r.oval(7.4, 1.9, 0.68, 0.68))
    r.fill(LIME, r.box(7.36, 1.2, 7.44, 2.6) + r.box(6.7, 1.86, 8.1, 1.94))
    for a, b in (((0, 0), (7.4, 5.16)), ((7.4, 5.16), (14.8, 0))):
        r.fill(LIME, r.line(a[0], a[1], b[0], b[1], 0.55))
    p["front gable"] = r = ot.block(s, "front gable", 22.2, 4.8, 24)
    cv.ashlar(r, LIME, "#8f8672", 1.2, 0.45)
    for a, b in (((0, 0), (11.1, 4.8)), ((11.1, 4.8), (22.2, 0))):
        r.shade(r.line(a[0], a[1] - 0.3, b[0], b[1] - 0.3, 0.3), "#4a4030", 0.45)
    p["chimney"] = r = ot.block(s, "chimney", 1.35, 5.2, 36)
    cv.bricks(r, "#6e3428", MORTAR, course=0.16, length=0.45)
    r.shade(op.ramp(r.Y, 3.6, 5.2), "#14100c", 0.6)
    p["step"] = r = ot.strip(s, "tread", 6.0, 0.4, 36)
    r.fill("#c8c0aa")
    r.mottle(0.4, 0.2, 0.14)
    for x in (0.0, 2.0, 4.0):
        r.shade(r.box(x, 0, x + 0.025, 0.4), "#4a4438", 0.6)
    r.shade(r.oval(2.9, 0.2, 0.7, 0.16, 0.9), "#5a5040", 0.3)
    p["riser"] = r = ot.strip(s, "riser", 6.0, 0.18, 44)
    r.fill("#b2aa96")
    r.mottle(0.4, 0.2, 0.12)
    r.light(r.box(0, 0.13, 6, 0.18), alpha=0.5)
    r.shade(r.box(0, 0, 6, 0.05), "#2a2620", 0.5)
    p["bronze"] = ot.flat(s, "bronze", BRONZE, 0.2, 32, 24)
    p["lamp"] = r = ot.block(s, "lamp", 0.42, 0.42, 90)
    r.fill(BRONZE)
    r.fill("#f4e0a0", r.box(0.06, 0.06, 0.36, 0.36))
    r.fill(BRONZE, r.box(0.2, 0, 0.22, 0.42))
    op.glows(r, 0.06, 0.06, 0.36, 0.36)
    p["surround"] = r = ot.block(s, "door pier", 1.1, 5.2, 44)
    cv.ashlar(r, LIME, "#8f8672", 1.1, 0.5)
    r.raised(0.3, 0.7, 0.8, 3.9, 0.07, sunk=True)
    r.fill(LDARK, r.box(0, 0, 1.1, 0.4))
    p["tablet"] = r = ot.block(s, "blank tablet", 6.4, 0.9, 50)
    r.fill(LIME)
    r.fill("#e8e2cc", r.box(0.65, 0.16, 5.75, 0.74))
    r.raised(0.65, 0.16, 5.75, 0.74, 0.06, sunk=True)
    for u in (0.3, 6.1):
        r.fill(LDARK, r.oval(u, 0.45, 0.16, 0.16))
    r.mottle(1.0, 0.4, 0.08)
    p["leaf"] = r = ot.block(s, "oak door leaf", 1.48, 3.3, 52)
    cv.door(r, 0.04, 0.0, 1.44, 3.26, OAK, pair=False)
    for y in (0.5, 2.8):
        r.fill("#2a2418", r.box(0.04, y, 0.9, y + 0.09))

    # ---- the memorial hall
    p["floor"] = r = ot.block(s, "terrazzo floor", 42.0, 33.0, 14)                   # u = x + 21, v = 20 - z
    r.fill("#c6bcaa")
    r.mottle(0.1, 0.1, 0.18)
    r.mottle(2.4, 2.4, 0.08)
    for k in range(15):
        r.shade(r.box(3.0 * k, 0, 3.0 * k + 0.05, 33), "#4a4438", 0.45)
    for k in range(12):
        r.shade(r.box(0, 3.0 * k, 42, 3.0 * k + 0.05), "#4a4438", 0.45)
    cx, cy = 21.0, 17.0
    r.fill("#6e665a", r.box(cx - 3.2, cy - 3.2, cx + 3.2, cy + 3.2))
    r.fill("#c6bcaa", r.box(cx - 2.6, cy - 2.6, cx + 2.6, cy + 2.6))
    r.fill(BRASS, r.oval(cx, cy, 1.9, 1.9))
    r.fill("#24406a", r.oval(cx, cy, 1.6, 1.6))
    for k in range(8):
        a = k * math.pi / 4
        r.fill(BRASS, r.poly([(cx + 1.55 * math.sin(a), cy + 1.55 * math.cos(a)), (cx + 0.35 * math.sin(a + 1.2), cy + 0.35 * math.cos(a + 1.2)),
                              (cx + 0.35 * math.sin(a - 1.2), cy + 0.35 * math.cos(a - 1.2))]))
    r.shade(r.oval(cx, 3.0, 1.8, 3.5, 0.9) + r.oval(cx, 29.0, 1.4, 3.0, 0.9), "#3a3020", 0.25)
    p["ceiling"] = r = ot.strip(s, "beamed ceiling", 7.0, 7.0, 20)
    r.fill(PLASTER)
    r.mottle(1.4, 1.4, 0.07)
    for k in range(3):
        r.fill(OAK, r.box(2.33 * k, 0, 2.33 * k + 0.22, 7))
        r.shade(r.box(2.33 * k + 0.22, 0, 2.33 * k + 0.34, 7), "#4a3018", 0.5)
    r.fill("#fff0bc", r.oval(3.6, 3.5, 0.42, 0.42))
    r.fill(BRONZE, r.oval(3.6, 3.5, 0.52, 0.52) * (1 - r.oval(3.6, 3.5, 0.42, 0.42)))

    def hall(name, wide, px=30):
        r = ot.block(s, name, wide, CEIL - F1, px)
        cv.room(r, PLASTER, OAK, 1.5, "#3a2414")
        return r

    def pane(r, u, w, y0=0.9, y1=3.1):
        r.fill(LIME, r.box(u - w / 2 - 0.12, y0 - 0.14, u + w / 2 + 0.12, y1 + 0.14))
        ot.glazing(r, u - w / 2, y0, u + w / 2, y1, panes=2, frame="#3a4a3c", day=True)
        r.fill("#3a4a3c", r.box(u - w / 2, (y0 + y1) / 2, u + w / 2, (y0 + y1) / 2 + 0.07))

    def portrait(r, u, y, coat, hair):
        r.fill(BRASS, r.box(u - 0.55, y - 0.7, u + 0.55, y + 0.7))
        r.fill("#3a2c24", r.box(u - 0.45, y - 0.6, u + 0.45, y + 0.6))
        r.fill(coat, r.oval(u, y - 0.55, 0.34, 0.45) * r.box(u - 0.45, y - 0.6, u + 0.45, y))
        r.fill("#c89a78", r.oval(u, y + 0.12, 0.16, 0.2))
        r.fill(hair, r.oval(u, y + 0.26, 0.19, 0.11))
    p["front in"] = r = hall("front wall", 42.0, 22)                                  # u = 21 - x
    for x in (-15.9, -6.8, 6.8, 15.9):
        pane(r, 21 - x, 1.8 if abs(x) < 10 else 2.0)
    p["back in"] = r = hall("back wall", 42.0, 22)                                    # u = x + 21
    for x in NXS:
        pane(r, x + 21, 1.65)
    r.fill(LIME, r.box(19.45, 2.8, 22.55, 3.15))
    for u in (2.4, 39.6):
        r.fill(BRONZE, r.box(u - 1.3, 1.7, u + 1.3, 3.3))                             # rolls of honour
        for k in range(11):
            for c in (-0.6, 0.6):
                r.fill("#c8b47a", r.box(u + c - 0.42, 1.85 + 0.12 * k, u + c + 0.2 + 0.2 * ((k * 3) % 2), 1.9 + 0.12 * k), 0.85)
    p["end in"] = r = hall("end wall", SS - SN, 30)
    for u, coat, hair in ((3.0, "#1c1c28", "#d8d4cc"), (7.2, "#4a2430", "#3a2418"), (11.4, "#24304a", "#8a8a8a"),
                                         (18.0, "#2a3a2a", "#5a3a20"),
                          (22.6, "#1c1c28", "#1c1410")):
        portrait(r, u, 2.55, coat, hair)
    r.fill("#f0eadc", r.oval(14.6, 3.0, 0.38, 0.38))
    r.fill(BRONZE, r.oval(14.6, 3.0, 0.45, 0.45) * (1 - r.oval(14.6, 3.0, 0.38, 0.38)))
    r.fill("#1c1c22", r.line(14.6, 3.0, 14.4, 3.2, 0.05) + r.line(14.6, 3.0, 14.98, 2.98, 0.035))
    p["cheek in"] = r = hall("entrance side", PS - T - SS, 36)
    r.fill("#5a3a22", r.box(1.2, 1.7, 4.8, 3.3))                                       # student notices
    r.fill("#b8945c", r.box(1.3, 1.8, 4.7, 3.2))
    for x, y, c in ((1.45, 1.95, "#f0eadc"), (2.1, 2.4, "#e8d870"), (2.75, 1.9, "#a8c8d8"), (3.4, 2.45, "#e8a0a0"), (4.0, 2.0, "#f0eadc")):
        r.fill(c, r.box(x, y, x + 0.55, y + 0.68))
        for k in range(4):
            r.shade(r.box(x + 0.07, y + 0.12 + 0.11 * k, x + 0.47, y + 0.14 + 0.11 * k), "#303040", 0.55)
    p["column"] = r = ot.block(s, "hall column", 0.68, CEIL - F1, 50)
    r.fill(LIME)
    r.mottle(0.3, 0.8, 0.12)
    for u in (0.2, 0.34, 0.48):
        r.shade(r.box(u - 0.025, 0.55, u + 0.025, CEIL - F1 - 0.5), "#7a7058", 0.45)
    r.fill(LDARK, r.box(0, 0, 0.68, 0.4))
    r.fill(LIME, r.box(0, CEIL - F1 - 0.35, 0.68, CEIL - F1))
    r.shade(r.box(0, CEIL - F1 - 0.4, 0.68, CEIL - F1 - 0.35), "#3a3020", 0.6)
    p["beam"] = r = ot.strip(s, "oak beam", 4.0, 0.3, 40)
    r.fill(OAK)
    r.mottle(1.0, 0.06, 0.18)
    p["case"] = r = ot.block(s, "archive case base", 7.2, 1.08, 56)
    r.fill(OAK)
    r.mottle(0.1, 0.8, 0.14)
    for k in range(6):
        r.raised(0.12 + 1.18 * k, 0.14, 1.18 + 1.18 * k, 0.92, 0.05, sunk=True)
        r.fill(BRASS, r.box(0.52 + 1.18 * k, 0.7, 0.78 + 1.18 * k, 0.77))
    p["glass case"] = r = ot.block(s, "archive case", 6.9, 0.68, 70)
    r.fill("#5a7880")
    r.fill(OAK, r.box(0, 0, 6.9, 0.08) + r.box(0, 0.62, 6.9, 0.68))
    for k in range(5):
        r.fill(OAK, r.box(1.72 * k, 0, 1.72 * k + 0.06, 0.68))
    r.fill("#e8dcb8", r.box(0.3, 0.1, 0.8, 0.4) + r.box(1.0, 0.1, 1.45, 0.3))
    r.fill(BRASS, r.oval(2.6, 0.38, 0.2, 0.17) + r.box(2.55, 0.08, 2.65, 0.25) + r.box(2.4, 0.08, 2.8, 0.13))   # a cup
    r.fill("#8a2a28", r.box(3.8, 0.1, 4.0, 0.45) + r.box(4.05, 0.1, 4.2, 0.5))
    r.fill("#2a4a68", r.box(4.25, 0.1, 4.42, 0.42))
    r.fill("#d8d0bc", r.oval(5.9, 0.2, 0.18, 0.11))                                   # a skull from the old anatomy room
    r.fill("#2a2420", r.oval(5.85, 0.21, 0.035, 0.035) + r.oval(5.96, 0.21, 0.035, 0.035))
    r.light(r.line(0.4, 0, 1.0, 0.68, 0.14, 0.1) + r.line(4.8, 0, 5.4, 0.68, 0.2, 0.15), "#e8f4f4", 0.35)
    p["case top"] = ot.flat(s, "case glass", "#7a98a0", 0.12, 64, 32)
    p["satchel"] = r = ot.block(s, "satchel", 0.6, 0.45, 100)
    r.fill("#8a5a2a")
    r.fill("#6a4018", r.box(0, 0.22, 0.6, 0.45))
    r.fill(BRASS, r.box(0.14, 0.18, 0.2, 0.28) + r.box(0.4, 0.18, 0.46, 0.28))
    return p


def gable(t, r, a, b, apex, wide, high):
    sh.shape(t, r, [a, b, apex], [(0, 0), (wide, 0), (wide / 2, high)])


def roofs(t, p, far):
    eave, ridge = EAVE + 0.16, RIDGE + 0.16
    for x0, x1 in ((W, SW), (SE, E)):
        a, b, xm, c, d = x0 - 0.4, x1 + 0.4, (x0 + x1) / 2, N - 0.4, S + 0.4
        sh.shape(t, p["slate"], [(b, eave, d), (b, eave, c), (xm, ridge, c), (xm, ridge, d)], [(0, 0), (30, 0), (30, 9), (0, 9)])
        sh.shape(t, p["slate"], [(a, eave, c), (a, eave, d), (xm, ridge, d), (xm, ridge, c)], [(0, 0), (30, 0), (30, 9), (0, 9)])
        gable(t, p["gable"], (a, eave, d), (b, eave, d), (xm, ridge, d), 14.8, 5.16)
        gable(t, p["gable"], (b, eave, c), (a, eave, c), (xm, ridge, c), 14.8, 5.16)
    a, b, c, d = -27.0, 27.0, SN - 0.4, SS + 0.4
    sh.shape(t, p["slate"], [(a, eave, d), (b, eave, d), (b, ridge, 0), (a, ridge, 0)], [(0, 0), (30, 0), (30, 9), (0, 9)])
    sh.shape(t, p["slate"], [(b, eave, c), (a, eave, c), (a, ridge, 0), (b, ridge, 0)], [(0, 0), (30, 0), (30, 9), (0, 9)])
    # the cross gable over the entrance
    xa, xb, z0, z1, top = -11.1, 11.1, 1.1, 19.9, eave + 4.8
    sh.shape(t, p["slate"], [(xb, eave, z1), (xb, eave, z0), (0, top, z0), (0, top, z1)], [(0, 0), (18.8, 0), (18.8, 9), (0, 9)])
    sh.shape(t, p["slate"], [(xa, eave, z0), (xa, eave, z1), (0, top, z1), (0, top, z0)], [(0, 0), (18.8, 0), (18.8, 9), (0, 9)])
    gable(t, p["front gable"], (xa, eave, z1), (xb, eave, z1), (0, top, z1), 22.2, 4.8)


def cornice(t, p, x0, x1, z0, z1, sides, under=True):
    """The overhanging limestone cornice round a block, at the eaves."""
    o = 0.43
    a, b, c, d = x0 - o, x1 + o, z0 - o, z1 + o
    for q, way, at, lo, hi in (("S", "south", d, a, b), ("N", "north", c, a, b), ("E", "east", b, c, d), ("W", "west", a, c, d)):
        if q in sides:
            t.face(way, lo, hi, EAVE - 0.22, EAVE + 0.22, at, p["lime"], ground=False)
    if under:
        for u0, u1, v0, v1 in ((a, b, c, z0), (a, b, z1, d), (a, x0, z0, z1), (x1, b, z0, z1)):
            t.flat_up(u0, u1, v0, v1, EAVE - 0.22, p["stone"], down=True, whole=True)


def tower(t, p, far):
    w = 5.5 if far else TW                                                           # far: as wide as its buttresses
    a, b, c, d = -w, w, TZ - w, TZ + w
    for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo, hi, 17.5, 33.8, at, p["tower"], whole=True, ground=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 4.95, TZ + sz * 4.95
            if far:                                                                  # the pinnacle, one blade
                sh.shape(t, p["stone"], [(x - 0.65, 33.8, z), (x + 0.65, 33.8, z), (x, 37.8, z)], [(0, 0), (1, 0), (0.5, 0.7)])
                continue
            t.box((x, 26.2, z), (1.3, 17.4, 1.3), p["quoin"], sides="SNEW")
            base = [(x - 0.65, 34.9, z + 0.65), (x + 0.65, 34.9, z + 0.65), (x + 0.65, 34.9, z - 0.65), (x - 0.65, 34.9, z - 0.65)]
            for i in range(4):
                sh.shape(t, p["stone"], [base[i], base[(i + 1) % 4], (x, 37.8, z)], [(0, 0), (1, 0), (0.5, 0.7)])
    k = TW + 0.45
    for way, at, lo, hi in () if far else (("south", TZ + k, -k, k), ("north", TZ - k, -k, k), ("east", k, TZ - k, TZ + k), ("west", -k, TZ - k, TZ + k)):
        t.face(way, lo, hi, 33.38, 33.82, at, p["lime"], ground=False)
    if not far:
        t.flat_up(-k, k, TZ - k, TZ + k, 33.82, p["stone"], whole=True)
    h = TW + 0.3
    lo = [(-h, 33.82, TZ + h), (h, 33.82, TZ + h), (h, 33.82, TZ - h), (-h, 33.82, TZ - h)]
    hi = [(-0.21, 42.6, TZ + 0.21), (0.21, 42.6, TZ + 0.21), (0.21, 42.6, TZ - 0.21), (-0.21, 42.6, TZ - 0.21)]
    for i in range(4):
        j = (i + 1) % 4
        sh.shape(t, p["spire"], [lo[i], lo[j], hi[j], hi[i]], [(0, 0), (11, 0), (5.7, 9.4), (5.3, 9.4)])
    if not far:
        sh.cap(t, p["copper"], 0.0, TZ, 0.48, 42.5, 8, peak=2.0)


def outside(t, p, far):
    # the two wings
    for x0, x1, west in ((W, SW, True), (SE, E, False)):
        t.face("south", x0, x1, 0, EAVE, S, p["end ivy" if west else "end"], whole=True)
        t.face("north", x0, x1, 0, EAVE, N, p["end"], whole=True)
        outer, inner = (("west", W), ("east", SW)) if west else (("east", E), ("west", SE))
        t.face(outer[0], N, S, 0, EAVE, outer[1], p["outer"], whole=True)
        for z0, z1 in ((N, S),) if far else ((N, SN), (SS, S)):
            t.face(inner[0], z0, z1, 0, EAVE, inner[1], p["inner"], N, S, 0)
        if not far:
            cornice(t, p, x0, x1, N, S, "SNW" if west else "SNE", under=False)
            t.face("east" if west else "west", N, S, EAVE - 0.22, EAVE + 0.22, x1 + 0.43 if west else x0 - 0.43, p["lime"], ground=False)
    # the spine and the entrance pavilion
    for x0, x1 in ((SW, -10.8), (10.8, SE)):
        t.face("south", x0, x1, 0, EAVE, SS, p["south"], SW, SE, 0)
        if not far:
            t.face("south", x0, x1, EAVE - 0.22, EAVE + 0.22, SS + 0.43, p["lime"], ground=False)
    t.wall("north", SN, SW, SE, 0, EAVE, p["north"], [] if far else REAR)
    t.wall("south", PS, -10.8, 10.8, 0, EAVE, p["pavilion"], [] if far else FRONT)
    for way, x in (("west", -10.8), ("east", 10.8)):
        t.face(way, SS, PS, 0, EAVE, x, p["cheek"], whole=True)
    if not far:
        t.face("north", SW, SE, EAVE - 0.22, EAVE + 0.22, SN - 0.43, p["lime"], ground=False)
        t.face("south", -11.23, 11.23, EAVE - 0.22, EAVE + 0.22, PS + 0.43, p["lime"], ground=False)
        for way, x in (("west", -11.23), ("east", 11.23)):
            t.face(way, SS, PS + 0.43, EAVE - 0.22, EAVE + 0.22, x, p["lime"], ground=False)
    roofs(t, p, far)
    tower(t, p, far)
    for x in (-28.0, 28.0):
        for z in (-18.0, 18.0):
            if far:
                t.face("south", x - 0.7, x + 0.7, 19.6, 24.9, z, p["chimney"], whole=True, ground=False)
            else:
                t.box((x, 22.2, z), (1.35, 5.2, 1.35), p["chimney"], sides="SNEW")
                t.box((x, 24.9, z), (1.65, 0.28, 1.65), p["stone"], sides="SNEWUD")
    # the entrance: the steps, then near by the piers, the blank tablet, the walls and lamps
    if far:
        sh.shape(t, p["step"], [(-6.4, 0, 24.8), (6.4, 0, 24.8), (6.4, F1, 21.6), (-6.4, F1, 21.6)], [(0, 0), (6, 0), (6, 0.4), (0, 0.4)], 0.95)
        return
    for x in (-2.25, 2.25):
        t.box((x, 3.9, PS + 0.18), (1.1, 5.2, 0.48), p["surround"], sides="SEWU")
    t.box((0.0, 5.25, PS + 0.2), (6.4, 0.9, 0.54), p["tablet"], sides="SEWUD", per={"E": p["stone"], "W": p["stone"], "U": p["stone"], "D": p["stone"]})
    t.flat_up(-7.3, 7.3, PS, 21.65, F1 + 0.01, p["step"])
    for way, x in (("west", -7.2), ("east", 7.2)):
        t.face(way, PS, 21.6, 0, F1, x, p["cheek"], 0, 6.6, 0)
    cv.steps(t, p["step"], p["riser"], 0.0, 12.8, F1, 21.6, 0.4, 0.18, 8)
    for x in (-6.9, 6.9):
        t.box((x, 0.9, 23.2), (1.0, 1.8, 3.2), p["stone"], sides="SNEW")
        t.box((x, 1.88, 23.2), (1.16, 0.18, 3.36), p["stone"], sides="SNEWU")
        t.box((x, 2.6, 24.3), (0.18, 1.26, 0.18), p["bronze"], sides="SNEW")
        t.box((x, 3.42, 24.3), (0.42, 0.42, 0.42), p["lamp"], sides="SNEWUD")
    cv.steps(t, p["step"], p["riser"], 0.0, 4.2, F1, SN, 0.34, 0.18, 8, way=-1, open_sides=True)
    cv.reveals(t, p["stone"], "x", PS - T, PS, 0.0, 3.4, F1, 3.4)
    cv.reveals(t, p["stone"], "x", SN, SN + T, 0.0, 2.6, F1, 2.8)
    for x in (-1.6, 1.6):
        t.box((x, F1 + 1.66, PS - T - 0.78), (0.08, 3.3, 1.48), p["leaf"], sides="EW")
    for x in (-1.22, 1.22):
        t.box((x, F1 + 1.38, SN + T + 0.6), (0.08, 2.74, 1.12), p["leaf"], sides="EW")


def inside(t, p):
    a, b, c, d = SW, SE, SN + T, SS - T
    pa, pb, pd = -10.8 + T, 10.8 - T, PS - T
    for x0, x1, z0, z1 in ((a, b, c, d), (pa, pb, d, pd)):
        pts = [(x0, FL, z1), (x1, FL, z1), (x1, FL, z0), (x0, FL, z0)]
        sh.shape(t, p["floor"], pts, [(q[0] + 21, 20 - q[2]) for q in pts], 1.0)
        t.flat_up(x0, x1, z0, z1, CEIL, p["ceiling"], down=True)
    for x0, x1 in ((a, pa), (pb, b)):
        t.face("north", x0, x1, F1, CEIL, d, p["front in"], a, b, F1)
    t.wall("south", c, a, b, F1, CEIL, p["back in"], REAR)
    t.face("east", c, d, F1, CEIL, a, p["end in"], SN, SS, F1)
    t.face("west", c, d, F1, CEIL, b, p["end in"], SN, SS, F1)
    # the entrance bay
    t.wall("north", pd, pa, pb, F1, CEIL, p["front in"], FRONT, Y0=F1)
    t.face("east", d, pd, F1, CEIL, pa, p["cheek in"], whole=True)
    t.face("west", d, pd, F1, CEIL, pb, p["cheek in"], whole=True)
    for x in (-5.6, 5.6):
        for z in (-7.0, 0.0, 7.0, 14.0):
            t.box((x, (F1 + CEIL) / 2, z), (0.68, CEIL - F1, 0.68), p["column"], sides="SNEW")
    for z in (-7.0, 0.0, 7.0, 14.0):
        t.box((0.0, CEIL - 0.15, z), (20.0, 0.3, 0.36), p["beam"], sides="SND")
    for x in (-12.5, 12.5):
        t.box((x, F1 + 0.54, 0.0), (1.2, 1.08, 7.2), p["case"], sides="SNEWU", per={"S": p["beam"], "N": p["beam"], "U": p["beam"]})
        t.box((x, F1 + 1.42, 0.0), (1.06, 0.68, 6.9), p["glass case"], sides="SNEWU", per={"S": p["case top"], "N": p["case top"], "U": p["case top"]})
    t.face("east", 3.9, 4.5, F1, F1 + 0.45, -12.5 + 0.62, p["satchel"], whole=True, ground=False)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_old_main", {"": {"seed": 19}}, paint, model,
         "Old Main of Oxgate's university, painted: two brick wings under slate, the spine and entrance pavilion with a "
         "blank stone tablet, the clock and bell tower with its spire, ivy, the front and rear steps and oak doors, and "
         "the walkable memorial hall with its columns, archive cases, portraits and rolls of honour.")
