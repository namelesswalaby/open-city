"""Four-storey brick university dormitory, painted in two campus sister-hall versions.

Run with:  python3 art/build.py kit_dormitory_painted
Today's shape and solid (art/kit_dormitory.py), on art/lib/oc_campus.py. Two face each other across the residence
green and a third stands nearby, so `_painted` is warm red campus brick with aluminum sashes and teal lounge sofas,
and `_painted_b` is warm buff-tan campus brick with hunter-green sashes and maroon lounge sofas. All hall-name tablets
stay blank.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_trade as ot

W, E = -36.00, 36.00
N, S = -15.00, 15.00
BAR_W, BAR_E = -26.00, 26.00
BAR_N, BAR_S = -10.00, 10.00
LOB_W, LOB_E, LOB_S = -8.50, 8.50, 12.60
T = 0.36

FL = 0.10
FYS = (0.10, 3.60, 6.95, 10.30, 13.65)
TOP = 14.35
COPE_Y = 14.49
DECK_Y = 13.89
CEIL = 3.28

STYLES = {
    "": {
        "seed": 73,
        "brick": "#8f4938",
        "tints": ("#7b3b2c", "#a15843"),
        "mortar": "#bca890",
        "stone": "#d6cdb6",
        "plinth": "#959186",
        "frame": "#aeb5bc",
        "door": "#5a3822",
        "plaster": "#e8e2d2",
        "dado": "#8c7d68",
        "sofa": "#355664",
        "sofa_hi": "#466c7c",
        "rug": "#7d382d",
        "rug_trim": "#d6c39a",
        "coat": "#2c425c",
    },
    "_b": {
        "seed": 89,
        "brick": "#a66d4d",
        "tints": ("#8f5b3e", "#b87e5c"),
        "mortar": "#c8b8a0",
        "stone": "#ded7c5",
        "plinth": "#8e8b82",
        "frame": "#3a4c3e",
        "door": "#704a2b",
        "plaster": "#e3e4d8",
        "dado": "#6d7d73",
        "sofa": "#68323a",
        "sofa_hi": "#7f414a",
        "rug": "#2a4158",
        "rug_trim": "#c9b37e",
        "coat": "#6a3a2c",
    },
}


def dorm_bricks(r, st):
    r.blocks(st["brick"], 0.48, 0.16, 0.022, st["mortar"], vary=0.07, tints=st["tints"], chance=0.26, lip=0.05)
    r.mottle(3.0, 2.2, 0.09)


def dorm_window(r, st, dice, cx, y0, y1, w=1.70, seed=0.0, wide_lounge=False):
    stone, frame = st["stone"], st["frame"]
    x0, x1 = cx - w / 2, cx + w / 2
    r.fill(stone, r.box(x0 - 0.10, y1, x1 + 0.10, y1 + 0.14))
    r.shade(r.box(x0 - 0.08, y1 - 0.05, x1 + 0.08, y1), "#2a1e16", 0.35)
    r.fill(frame, r.box(x0, y0, x1, y1))
    if wide_lounge:
        panes = 3
        pw = w / panes
        for i in range(panes):
            a, b = x0 + i * pw + 0.05, x0 + (i + 1) * pw - 0.05
            op.pane(r, a, y0 + 0.06, b, y1 - 0.06, seed_x=seed + i * 1.7, warm=0.72, lights=True, blind=0.12)
        r.fill(frame, r.box(x0, y0 + (y1 - y0) * 0.68, x1, y0 + (y1 - y0) * 0.68 + 0.05))
    else:
        blind = float(dice.choice((0.0, 0.0, 0.18, 0.35, 0.55, 0.78)))
        lit = bool(dice.random() < 0.58)
        warm = float(dice.choice((0.25, 0.55, 0.85))) if lit else 0.0
        half = (x0 + x1) / 2
        for i, (a, b) in enumerate(((x0 + 0.05, half - 0.025), (half + 0.025, x1 - 0.05))):
            b_i = blind if i == 0 else float(np.clip(blind + dice.choice((-0.15, 0.0, 0.15)), 0.0, 0.85))
            op.pane(r, a, y0 + 0.06, b, y1 - 0.06, blind=b_i, seed_x=seed + i * 1.3, warm=warm, lights=lit)
        ym = (y0 + y1) / 2
        r.fill(frame, r.box(x0, ym - 0.028, x1, ym + 0.028))
        if dice.random() < 0.14:                                                 # a student's box fan in the lower sash
            r.fill("#cfd4d8", r.box(half + 0.08, y0 + 0.08, x1 - 0.10, ym - 0.06))
            r.fill("#565c62", r.oval((half + x1) / 2 - 0.01, (y0 + ym) / 2, 0.22, 0.22))
    r.fill("#e5dfd0", r.box(x0 - 0.12, y0 - 0.13, x1 + 0.12, y0))
    r.shade(r.box(x0 - 0.10, y0 - 0.27, x1 + 0.10, y0 - 0.13), "#332419", 0.42)


def base_facade(r, st, wide):
    dorm_bricks(r, st)
    r.fill(st["plinth"], r.box(0, 0, wide, 0.52))
    cv.band(r, 0.48, 0.64, st["stone"])
    cv.band(r, 3.50, 3.70, st["stone"])
    cv.band(r, 13.60, 13.76, st["stone"])
    r.shade(r.box(0, TOP - 0.22, wide, TOP), "#2b1d14", 0.32)


def paint_portal_trim(r, st, mid, dw, dh, lamp_side=1):
    stone = st["stone"]
    r.fill(stone, r.box(mid - dw / 2 - 0.24, FL, mid + dw / 2 + 0.24, FL + dh + 0.26))
    r.shade(r.box(mid - dw / 2 - 0.24, FL + dh + 0.22, mid + dw / 2 + 0.24, FL + dh + 0.30), "#2c2016", 0.4)
    r.fill("#1d1814", r.box(mid - dw / 2, FL, mid + dw / 2, FL + dh))
    for side in ((-1, 1) if lamp_side == 0 else (lamp_side,)):
        lx = mid + side * (dw / 2 + 0.58)
        r.fill("#3b4046", r.box(lx - 0.14, 1.92, lx + 0.14, 2.46))
        r.fill("#f7e4ad", r.box(lx - 0.09, 1.99, lx + 0.09, 2.39))
        op.glows(r, lx - 0.09, 1.99, lx + 0.09, 2.39)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 3)

    # Front & rear 17.5 m bar wings (4 window columns x 4 storeys, asymmetric pairs)
    for tag, seed_off in (("bar sw", 1), ("bar se", 19), ("bar nw", 37), ("bar ne", 53)):
        r = p[tag] = ot.block(s, tag, 17.5, TOP, 24)
        base_facade(r, st, 17.5)
        xs = (3.0, 7.0, 11.0, 15.0) if "w" in tag else (2.5, 6.5, 10.5, 14.5)
        for fi in range(4):
            y0, y1 = (1.05, 2.75) if fi == 0 else (FYS[fi] + 0.85, FYS[fi] + 2.45)
            for k, ux in enumerate(xs):
                dorm_window(r, st, dice, ux, y0, y1, seed=seed_off + fi * 5 + k)
        for dx in ((0.85,) if "w" in tag else (16.65,)):                         # rainwater downspout
            r.fill("#585e64", r.box(dx - 0.05, 0.5, dx + 0.05, 13.7))
            for by in (2.2, 5.4, 8.8, 12.2):
                r.fill("#3d4248", r.box(dx - 0.09, by, dx + 0.09, by + 0.08))
        cv.weather(r, 5, 0.38)

    # Central projecting front lobby pavilion (17.0 m wide x 14.35 m tall)
    r = p["lobby"] = ot.block(s, "front lobby", 17.0, TOP, 26)
    base_facade(r, st, 17.0)
    for ux in (8.5 - 5.20, 8.5 + 5.20):
        dorm_window(r, st, dice, ux, 0.85, 2.85, w=3.20, seed=ux + 3, wide_lounge=True)
    paint_portal_trim(r, st, 8.5, 2.60, 2.50, lamp_side=0)
    r.shade(r.box(5.1, 2.62, 11.9, 3.04), "#241a12", 0.45)                       # canopy shadow
    for fi in (1, 2, 3):
        y0, y1 = FYS[fi] + 0.85, FYS[fi] + 2.45
        for k, ux in enumerate((2.5, 6.5, 10.5, 14.5)):
            dorm_window(r, st, dice, ux, y0, y1, seed=90 + fi * 7 + k)
    for u in (0.38, 16.62):
        oc.quoin_column(r, u, 0.68, 13.55, (0.36, 0.26))
    cv.weather(r, 5, 0.36)

    # North central rear quad wall (17.0 m wide, open 2.00 x 2.40 m rear quad door)
    r = p["north mid"] = ot.block(s, "rear mid", 17.0, TOP, 24)
    base_facade(r, st, 17.0)
    paint_portal_trim(r, st, 8.5, 2.00, 2.40, lamp_side=1)
    r.shade(r.box(6.7, 2.55, 10.3, 2.92), "#241a12", 0.42)
    for ux in (2.0, 15.0):
        dorm_window(r, st, dice, ux, 1.05, 2.75, seed=130 + ux)
    for fi in (1, 2, 3):
        y0, y1 = FYS[fi] + 0.85, FYS[fi] + 2.45
        for k, ux in enumerate((2.5, 6.5, 10.5, 14.5)):
            dorm_window(r, st, dice, ux, y0, y1, seed=150 + fi * 7 + k)
    cv.weather(r, 5, 0.4)

    # West and East 30.0 m end wing walls (open 2.00 x 2.40 m corridor doors)
    for tag, seed_off, lamp_s in (("end w", 210, -1), ("end e", 260, 1)):
        r = p[tag] = ot.block(s, tag, 30.0, TOP, 24)
        base_facade(r, st, 30.0)
        paint_portal_trim(r, st, 15.0, 2.00, 2.40, lamp_side=lamp_s)
        r.shade(r.box(13.1, 2.55, 16.9, 2.90), "#241a12", 0.42)
        for uz in (-11.5, -6.5, 6.5, 11.5):
            dorm_window(r, st, dice, 15.0 + uz, 1.05, 2.75, seed=seed_off + uz)
        for fi in (1, 2, 3):
            y0, y1 = FYS[fi] + 0.85, FYS[fi] + 2.45
            for k, uz in enumerate((-11.5, -6.5, 0.0, 6.5, 11.5)):
                dorm_window(r, st, dice, 15.0 + uz, y0, y1, seed=seed_off + 20 + fi * 6 + k)
        for u in (0.38, 29.62):
            oc.quoin_column(r, u, 0.68, 13.55, (0.36, 0.26))
        cv.weather(r, 7, 0.4)

    # 10.0 m North/South wing end faces (2 asymmetric versions)
    for tag, seed_off in (("wing a", 310), ("wing b", 345)):
        r = p[tag] = ot.block(s, tag, 10.0, TOP, 24)
        base_facade(r, st, 10.0)
        for fi in range(4):
            y0, y1 = (1.05, 2.75) if fi == 0 else (FYS[fi] + 0.85, FYS[fi] + 2.45)
            for k, ux in enumerate((2.60, 7.40)):
                dorm_window(r, st, dice, ux, y0, y1, seed=seed_off + fi * 3 + k)
        for u in (0.35, 9.65):
            oc.quoin_column(r, u, 0.68, 13.55, (0.34, 0.24))
        cv.weather(r, 3, 0.38)

    # 5.0 m inner return cheeks (also mapped for 2.6 m lobby pavilion returns)
    r = p["cheek"] = ot.block(s, "wing cheek", 5.0, TOP, 22)
    base_facade(r, st, 5.0)
    r.fill("#585e64", r.box(4.35, 0.5, 4.45, 13.7))
    cv.weather(r, 2, 0.42)

    # Blank hall-name stone tablet, canopies, penthouses, roofs, and door leaf
    r = p["tablet"] = ot.block(s, "blank tablet", 5.20, 0.56, 48)
    r.fill(st["stone"])
    r.fill("#ebe5d4", r.box(0.24, 0.09, 4.96, 0.47))
    r.raised(0.24, 0.09, 4.96, 0.47, 0.05, sunk=True)
    for u in (0.12, 5.08):
        r.fill(oc.LDARK, r.oval(u, 0.28, 0.07, 0.07))
    r.mottle(0.8, 0.3, 0.07)

    p["lime"] = oc.coping(s, st["stone"])
    r = p["soffit"] = ot.block(s, "canopy soffit", 4.0, 2.0, 24)
    r.fill(op.mix(st["stone"], "#6e6658", 0.32))
    r.mottle(0.8, 0.5, 0.08)
    r.fill("#fff2c6", r.box(1.4, 0.72, 2.6, 1.28))
    op.glows(r, 1.4, 0.72, 2.6, 1.28)
    p["steel"] = oc.small(s, "steel post", "#4a5258", 0.12)
    p["roof"] = oc.flat_roof(s, "#45494e")
    p["under"] = oc.small(s, "door reveal", "#9c9484", 0.1)

    r = p["penthouse"] = ot.block(s, "roof house", 5.40, 2.80, 36)
    dorm_bricks(r, st)
    r.shade(r.box(0, 0, 5.4, 2.8), "#2c1e18", 0.16)
    r.fill("#485058", r.box(0.85, 0.08, 1.85, 2.15))                             # steel roof-stair door
    r.raised(0.93, 0.16, 1.77, 2.07, 0.04, sunk=True)
    r.fill("#666e76", r.box(2.65, 0.95, 4.55, 2.10))                             # mechanical exhaust louver
    for k in range(7):
        r.fill("#2f343a", r.box(2.73, 1.03 + 0.15 * k, 4.47, 1.10 + 0.15 * k))
    cv.weather(r, 3, 0.32)

    r = p["door"] = ot.block(s, "entrance door", 1.18, 2.44, 48)
    cv.door(r, 0.04, 0.0, 1.14, 2.40, st["door"], glass=True, pair=False, brass="#c8a848")

    # ---- inside: corridor, student commons lounge, desk & sofas
    r = p["hall"] = oc.wall_strip(s, "corridor wall", 11.4, CEIL - FL, 30)
    cv.room(r, st["plaster"], st["dado"], 1.12, "#4a3826")
    for dx in (2.2, 7.9):                                                        # closed student room doors
        cv.door(r, dx - 0.48, 0.0, dx + 0.48, 2.16, st["door"], glass=False, pair=False, brass="#c8a848")
        r.fill("#c8a848", r.box(dx - 0.10, 1.58, dx + 0.10, 1.66))               # brass number plate
    r.fill("#6e4b2e", r.box(4.25, 1.22, 6.05, 2.32))                             # cork hall bulletin board
    r.fill("#b4834e", r.box(4.33, 1.30, 5.97, 2.24))
    for fx, fy, fw, fh, fc in ((4.44, 1.76, 0.36, 0.38, "#f0ead8"), (4.90, 1.68, 0.44, 0.44, "#d8e6ec"),
                               (5.45, 1.80, 0.38, 0.34, "#f2d894"), (4.55, 1.36, 0.48, 0.28, "#e6c4b8"),
                               (5.18, 1.38, 0.36, 0.34, "#d8ecd8")):
        r.fill(fc, r.box(fx, fy, fx + fw, fy + fh))
    r.fill("#9e2a24", r.box(10.15, 0.88, 10.58, 1.72))                           # recessed fire-extinguisher box
    r.fill("#d8e4ea", r.box(10.22, 0.96, 10.51, 1.64))
    r.fill("#b8241e", r.box(10.30, 1.00, 10.43, 1.50))

    r = p["lounge s"] = ot.block(s, "lounge front inside", 16.28, CEIL - FL, 28)
    cv.room(r, st["plaster"], st["dado"], 1.12, "#4a3826")
    for ux in (8.14 - 5.20, 8.14 + 5.20):
        ot.glazing(r, ux - 1.60, 0.75, ux + 1.60, 2.75, panes=3, frame=st["frame"], day=True)

    r = p["lounge w"] = ot.block(s, "lounge mailbox wall", 10.04, CEIL - FL, 30)
    cv.room(r, st["plaster"], st["dado"], 1.12, "#4a3826")
    r.fill("#5c3d24", r.box(1.50, 1.18, 4.90, 2.48))                             # brass student mailbox bank
    r.fill("#8c7034", r.box(1.58, 1.26, 4.82, 2.40))
    for i in range(10):
        for j in range(5):
            bx, by = 1.64 + 0.315 * i, 1.31 + 0.215 * j
            r.fill("#b99648", r.box(bx, by, bx + 0.27, by + 0.175))
            r.shade(r.box(bx + 0.03, by + 0.09, bx + 0.24, by + 0.14), "#2b2010", 0.55)
            if (i * 3 + j) % 4 == 0:
                r.fill("#f2eee2", r.box(bx + 0.05, by + 0.03, bx + 0.21, by + 0.10))
    r.fill("#f0eadc", r.oval(6.15, 2.38, 0.28, 0.28))                            # wall clock by the front desk
    r.fill("#222428", r.line(6.15, 2.38, 6.15, 2.56, 0.03) + r.line(6.15, 2.38, 6.32, 2.34, 0.025))
    cv.figure_coat(r, 8.15, 0.92, st["coat"], st["coat"])

    r = p["lounge e"] = ot.block(s, "lounge sofa wall", 10.04, CEIL - FL, 30)
    cv.room(r, st["plaster"], st["dado"], 1.12, "#4a3826")
    for u, sky, hill in ((3.2, "#b4cad8", "#6d844c"), (7.0, "#dec498", "#88643c")):
        r.fill("#6a4628", r.box(u - 1.25, 1.48, u + 1.25, 2.72))
        r.fill("#ece6d6", r.box(u - 1.13, 1.60, u + 1.13, 2.60))
        r.fill(sky, r.box(u - 1.00, 1.72, u + 1.00, 2.48))
        r.fill(hill, r.box(u - 1.00, 1.72, u + 1.00, 2.04))
    for lx in (1.35, 5.10, 8.85):
        r.fill("#7a5c32", r.box(lx - 0.11, 2.05, lx + 0.11, 2.45))
        r.fill("#fff0be", r.box(lx - 0.08, 2.12, lx + 0.08, 2.38))
        op.glows(r, lx - 0.08, 2.12, lx + 0.08, 2.38)

    r = p["floor"] = ot.strip(s, "terrazzo", 8.0, 8.0, 22)
    r.fill("#d5cfc1")
    r.mottle(0.14, 0.14, 0.16)
    r.mottle(2.0, 2.0, 0.07)
    for k in range(4):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.04, 8) + r.box(0, 2.0 * k, 8, 2.0 * k + 0.04), "#625b4e", 0.38)

    r = p["rug"] = ot.block(s, "commons rug", 3.8, 4.8, 30)
    r.fill(st["rug"])
    r.mottle(0.8, 0.8, 0.1)
    r.fill(st["rug_trim"], r.box(0.14, 0.14, 3.66, 0.28) + r.box(0.14, 4.52, 3.66, 4.66) +
           r.box(0.14, 0.14, 0.28, 4.66) + r.box(3.52, 0.14, 3.66, 4.66))

    r = p["ceiling"] = ot.strip(s, "acoustic ceiling", 8.0, 8.0, 20)
    r.fill("#eae6da")
    r.mottle(0.12, 0.12, 0.07)
    for k in range(8):
        r.shade(r.box(1.0 * k, 0, 1.0 * k + 0.04, 8) + r.box(0, 1.0 * k, 8, 1.0 * k + 0.04), "#76746a", 0.3)
    for x, y in ((1.2, 1.6), (5.2, 5.6)):
        r.fill("#f5fbff", r.box(x, y, x + 2.2, y + 0.72))
        op.glows(r, x, y, x + 2.2, y + 0.72)

    p["oak"] = oc.oak(s, "desk oak", "#6e4b2e")
    r = p["desk"] = ot.block(s, "reception desk", 2.80, 1.04, 48)
    r.fill("#6e4b2e")
    r.mottle(0.12, 0.7, 0.16)
    for k in range(3):
        r.raised(0.12 + 0.88 * k, 0.12, 0.90 + 0.88 * k, 0.88, 0.04, sunk=True)
    r.fill("#4a301a", r.box(0, 0, 2.80, 0.09) + r.box(0, 0.96, 2.80, 1.04))

    r = p["desk top"] = ot.block(s, "desk top", 2.80, 0.90, 48)
    r.fill("#7b5434")
    r.mottle(0.8, 0.1, 0.16)
    r.fill("#2b4c3c", r.box(0.55, 0.16, 1.45, 0.72))                             # desk blotter & open sign-in book
    r.fill("#f2ede0", r.box(1.65, 0.22, 2.22, 0.64))
    r.shade(r.box(1.93, 0.22, 1.95, 0.64), "#5a5244", 0.5)
    r.fill("#d2ad4c", r.oval(0.32, 0.44, 0.09, 0.09))                            # brass desk bell

    r = p["sofa"] = ot.block(s, "lounge sofa", 2.40, 0.72, 48)
    r.fill(st["sofa"])
    r.mottle(0.5, 0.4, 0.1)
    for k in range(3):
        r.raised(0.18 + 0.68 * k, 0.14, 0.82 + 0.68 * k, 0.64, 0.04)
    r.fill("#2a221c", r.box(0, 0, 2.40, 0.10))

    r = p["sofa top"] = ot.block(s, "sofa cushions", 2.40, 0.92, 44)
    r.fill(st["sofa"])
    for k in range(3):
        r.fill(st["sofa_hi"], r.box(0.18 + 0.68 * k, 0.16, 0.82 + 0.68 * k, 0.76))
    r.fill("#efe9d8", r.box(1.66, 0.26, 2.04, 0.58))                             # student notebook left on the cushion
    return p


def outside(t, p, far):
    # Projecting West & East end wings (30 m deep)
    end_hole = () if far else [(0.0, 2.00, FL, FL + 2.40)]
    t.wall("west", W, N, S, 0.0, TOP, p["end w"], end_hole)
    t.wall("east", E, N, S, 0.0, TOP, p["end e"], end_hole)
    for way, zf, a, b in (("south", S, "wing a", "wing b"), ("north", N, "wing b", "wing a")):
        t.face(way, W, BAR_W, 0.0, TOP, zf, p[a], whole=True)
        t.face(way, BAR_E, E, 0.0, TOP, zf, p[b], whole=True)
    for way, xf in (("east", BAR_W), ("west", BAR_E)):
        for z0, z1 in ((N, BAR_N), (BAR_S, S)):
            t.face(way, z0, z1, 0.0, TOP, xf, p["cheek"], whole=True)

    # Main bar South wings & central projecting front lobby pavilion (+Z)
    t.face("south", BAR_W, LOB_W, 0.0, TOP, BAR_S, p["bar sw"], whole=True)
    t.face("south", LOB_E, BAR_E, 0.0, TOP, BAR_S, p["bar se"], whole=True)
    lob_hole = () if far else [(0.0, 2.60, FL, FL + 2.50)]
    t.wall("south", LOB_S, LOB_W, LOB_E, 0.0, TOP, p["lobby"], lob_hole)
    t.face("west", BAR_S, LOB_S, 0.0, TOP, LOB_W, p["cheek"], Z0_a := BAR_S, BAR_S + 5.0, 0.0)
    t.face("east", BAR_S, LOB_S, 0.0, TOP, LOB_E, p["cheek"], BAR_S, BAR_S + 5.0, 0.0)
    t.face("south", -2.60, 2.60, FL + 2.94, FL + 3.50, LOB_S + 0.05, p["tablet"], whole=True, ground=False)

    # Main bar North rear quad facade (-Z)
    t.face("north", LOB_E, BAR_E, 0.0, TOP, BAR_N, p["bar ne"], whole=True)
    t.face("north", BAR_W, LOB_W, 0.0, TOP, BAR_N, p["bar nw"], whole=True)
    rear_hole = () if far else [(0.0, 2.00, FL, FL + 2.40)]
    t.wall("north", BAR_N, LOB_W, LOB_E, 0.0, TOP, p["north mid"], rear_hole)

    # Four cantilevered concrete canopies & front steel posts
    t.box((0.0, FL + 2.78, LOB_S + 1.15), (6.40, 0.28, 2.30), p["lime"],
          sides="SEWU" if far else "SEWUD", per={"D": p["soffit"]})
    t.box((W - 0.90, FL + 2.66, 0.0), (1.80, 0.24, 3.60), p["lime"],
          sides="SNWU" if far else "SNWUD", per={"D": p["soffit"]})
    t.box((E + 0.90, FL + 2.66, 0.0), (1.80, 0.24, 3.60), p["lime"],
          sides="SNEU" if far else "SNEUD", per={"D": p["soffit"]})
    t.box((0.0, FL + 2.66, BAR_N - 0.85), (3.40, 0.24, 1.70), p["lime"],
          sides="NEWU" if far else "NEWUD", per={"D": p["soffit"]})
    if not far:
        for px in (-2.90, 2.90):
            t.box((px, 1.37, LOB_S + 2.10), (0.18, 2.74, 0.18), p["steel"], sides="SNEW")

    # Roof decks, parapet coping, and two rooftop stair/elevator penthouses
    if far:
        t.flat_up(BAR_W, BAR_E, BAR_N, BAR_S, TOP, p["roof"])
        t.flat_up(W, BAR_W, N, S, TOP, p["roof"])
        t.flat_up(BAR_E, E, N, S, TOP, p["roof"])
        t.flat_up(LOB_W, LOB_E, BAR_S, LOB_S, TOP, p["roof"])
    else:
        t.flat_up(BAR_W + 0.4, BAR_E - 0.4, BAR_N + 0.4, BAR_S - 0.4, DECK_Y, p["roof"])
        t.flat_up(W + 0.4, BAR_W + 0.4, N + 0.4, S - 0.4, DECK_Y, p["roof"])
        t.flat_up(BAR_E - 0.4, E - 0.4, N + 0.4, S - 0.4, DECK_Y, p["roof"])
        t.flat_up(LOB_W + 0.4, LOB_E - 0.4, BAR_S - 0.4, LOB_S - 0.4, DECK_Y, p["roof"])
        o = 0.08
        copes = (
            (W - o, BAR_W + o, N - o, N + 0.4), (W - o, BAR_W + o, S - 0.4, S + o),
            (BAR_E - o, E + o, N - o, N + 0.4), (BAR_E - o, E + o, S - 0.4, S + o),
            (W - o, W + 0.4, N + 0.4, S - 0.4), (E - 0.4, E + o, N + 0.4, S - 0.4),
            (BAR_W - 0.4, BAR_W + o, N + 0.4, BAR_N + 0.4), (BAR_W - 0.4, BAR_W + o, BAR_S - 0.4, S - 0.4),
            (BAR_E - o, BAR_E + 0.4, N + 0.4, BAR_N + 0.4), (BAR_E - o, BAR_E + 0.4, BAR_S - 0.4, S - 0.4),
            (BAR_W + o, BAR_E - o, BAR_N - o, BAR_N + 0.4),
            (BAR_W + o, LOB_W + 0.4, BAR_S - 0.4, BAR_S + o), (LOB_E - 0.4, BAR_E - o, BAR_S - 0.4, BAR_S + o),
            (LOB_W - o, LOB_E + o, LOB_S - 0.4, LOB_S + o),
            (LOB_W - o, LOB_W + 0.4, BAR_S + o, LOB_S - 0.4), (LOB_E - 0.4, LOB_E + o, BAR_S + o, LOB_S - 0.4),
        )
        for x0, x1, z0, z1 in copes:
            t.flat_up(x0, x1, z0, z1, COPE_Y, p["lime"], whole=True)
        inners = (
            ("south", N + 0.4, W + 0.4, BAR_W - 0.4), ("north", S - 0.4, W + 0.4, BAR_W - 0.4),
            ("south", N + 0.4, BAR_E + 0.4, E - 0.4), ("north", S - 0.4, BAR_E + 0.4, E - 0.4),
            ("east", W + 0.4, N + 0.4, S - 0.4), ("west", E - 0.4, N + 0.4, S - 0.4),
            ("west", BAR_W - 0.4, N + 0.4, BAR_N + 0.4), ("west", BAR_W - 0.4, BAR_S - 0.4, S - 0.4),
            ("east", BAR_E + 0.4, N + 0.4, BAR_N + 0.4), ("east", BAR_E + 0.4, BAR_S - 0.4, S - 0.4),
            ("south", BAR_N + 0.4, BAR_W - 0.4, BAR_E + 0.4),
            ("north", BAR_S - 0.4, BAR_W - 0.4, LOB_W + 0.4), ("north", BAR_S - 0.4, LOB_E - 0.4, BAR_E + 0.4),
            ("north", LOB_S - 0.4, LOB_W + 0.4, LOB_E - 0.4),
            ("east", LOB_W + 0.4, BAR_S - 0.4, LOB_S - 0.4), ("west", LOB_E - 0.4, BAR_S - 0.4, LOB_S - 0.4),
        )
        for way, at, a, b in inners:
            t.face(way, a, b, DECK_Y, COPE_Y, at, p["lime"], ground=False)

    for px in (-22.0, 22.0):
        t.box((px, 15.15, 0.0), (5.40, 2.80, 4.60), p["penthouse"], sides="SNEW")
        t.box((px, 16.61, 0.0), (5.70, 0.18, 4.90), p["lime"],
              sides="SNEWU" if far else "SNEWUD", per={"U": p["lime"]})

    if far:
        return

    # Doorway reveals & grade thresholds
    cv.reveals(t, p["under"], "x", LOB_S - T, LOB_S, 0.0, 2.60, FL, 2.50, floor=False)
    t.flat_up(-1.40, 1.40, LOB_S - T, LOB_S + 0.35, FL, p["floor"])
    cv.reveals(t, p["under"], "x", BAR_N, BAR_N + T, 0.0, 2.00, FL, 2.40, floor=False)
    t.flat_up(-1.10, 1.10, BAR_N - 0.25, BAR_N + T, FL, p["floor"])
    cv.reveals(t, p["under"], "z", W, W + T, 0.0, 2.00, FL, 2.40, floor=False)
    t.flat_up(W - 0.25, W + T, -1.10, 1.10, FL, p["floor"])
    cv.reveals(t, p["under"], "z", E - T, E, 0.0, 2.00, FL, 2.40, floor=False)
    t.flat_up(E - T, E + 0.25, -1.10, 1.10, FL, p["floor"])


def inside(t, p):
    w_in, e_in = W + T, E - T
    s_in, n_in = LOB_S - T, BAR_N + T

    # Terrazzo floors & acoustic ceilings across the full 71.28 m corridor, commons lounge & rear quad passage
    t.flat_up(w_in, e_in, -2.20, 2.20, FL + 0.015, p["floor"])
    t.flat_up(-8.48, 8.48, 2.20, BAR_S, FL + 0.015, p["floor"])
    t.flat_up(-8.14, 8.14, BAR_S, s_in, FL + 0.015, p["floor"])
    t.flat_up(-3.00, 3.00, n_in, -2.20, FL + 0.015, p["floor"])
    t.flat_up(2.90, 6.70, 5.30, 10.10, FL + 0.025, p["rug"], whole=True)

    t.flat_up(w_in, e_in, -2.20, 2.20, CEIL, p["ceiling"], down=True)
    t.flat_up(-8.48, 8.48, 2.20, s_in, CEIL, p["ceiling"], down=True)
    t.flat_up(-3.00, 3.00, n_in, -2.20, CEIL, p["ceiling"], down=True)

    # Long east-west corridor walls (z = -2.20 and z = +2.20)
    t.wall("south", -2.20, w_in, -3.00, FL, CEIL, p["hall"], Y0=FL)
    t.wall("south", -2.20, 3.00, e_in, FL, CEIL, p["hall"], Y0=FL)
    t.wall("north", 2.20, w_in, -8.48, FL, CEIL, p["hall"], Y0=FL)
    t.wall("north", 2.20, 8.48, e_in, FL, CEIL, p["hall"], Y0=FL)

    # West & East corridor end walls with open 2.00 x 2.40 m doors
    t.wall("east", w_in, -2.20, 2.20, FL, CEIL, p["hall"], [(0.0, 2.00, FL, FL + 2.40)], Y0=FL)
    t.wall("west", e_in, -2.20, 2.20, FL, CEIL, p["hall"], [(0.0, 2.00, FL, FL + 2.40)], Y0=FL)

    # Rear quad passage walls (x = +-3.00, z = -9.64..-2.20) & rear door wall
    t.wall("east", -3.00, n_in, -2.20, FL, CEIL, p["hall"], Y0=FL)
    t.wall("west", 3.00, n_in, -2.20, FL, CEIL, p["hall"], Y0=FL)
    t.wall("south", n_in, -3.00, 3.00, FL, CEIL, p["hall"], [(0.0, 2.00, FL, FL + 2.40)], Y0=FL)

    # Central student commons lounge walls
    t.face("east", 2.20, BAR_S, FL, CEIL, -8.48, p["lounge w"], 2.20, s_in, FL)
    t.face("east", BAR_S, s_in, FL, CEIL, -8.14, p["lounge w"], 2.20, s_in, FL)
    t.face("north", -8.48, -8.14, FL, CEIL, BAR_S, p["hall"], ground=False)
    t.face("west", 2.20, BAR_S, FL, CEIL, 8.48, p["lounge e"], 2.20, s_in, FL)
    t.face("west", BAR_S, s_in, FL, CEIL, 8.14, p["lounge e"], 2.20, s_in, FL)
    t.face("north", 8.14, 8.48, FL, CEIL, BAR_S, p["hall"], ground=False)
    t.wall("north", s_in, -8.14, 8.14, FL, CEIL, p["lounge s"], [(0.0, 2.60, FL, FL + 2.50)], Y0=FL)

    # Eight swung-in entrance door leaves (matching plain model positions)
    for ds in (-1, 1):
        t.box((ds * 1.22, FL + 1.22, LOB_S - T - 0.62), (0.07, 2.44, 1.18), p["door"], sides="EW")
        t.box((ds * 0.94, FL + 1.18, BAR_N + T + 0.48), (0.06, 2.34, 0.90), p["door"], sides="EW")
        t.box((W + T + 0.48, FL + 1.18, ds * 0.94), (0.90, 2.34, 0.06), p["door"], sides="SN")
        t.box((E - T - 0.48, FL + 1.18, ds * 0.94), (0.90, 2.34, 0.06), p["door"], sides="SN")

    # Front reception desk (-5.60, FL + 0.52, 5.60) & two facing student lounge sofas (5.20, FL + 0.36, 6.20 / 9.20)
    t.box((-5.60, FL + 0.52, 5.60), (2.80, 1.04, 0.90), p["desk"], sides="SNEWU",
          per={"U": p["desk top"], "W": p["oak"], "E": p["oak"]})
    for zc, back_z in ((6.20, 5.84), (9.20, 9.56)):
        t.box((5.20, FL + 0.22, zc), (2.40, 0.44, 0.92), p["sofa"], sides="SNEWU", per={"U": p["sofa top"]})
        t.box((5.20, FL + 0.58, back_z), (2.40, 0.28, 0.20), p["sofa"], sides="SNEWU")
        for ax in (5.20 - 1.08, 5.20 + 1.08):
            t.box((ax, FL + 0.52, zc), (0.24, 0.16, 0.88), p["sofa"], sides="SNEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "kit_dormitory", STYLES, paint, model,
         "Midwest four-storey brick university dormitory, painted in two campus sister-hall versions: H-bar residence "
         "wings with lit student rooms, concrete entrance canopies, blank hall-name tablet, rooftop stair penthouses, "
         "and walkable full-length terrazzo corridor and student commons lounge.")
