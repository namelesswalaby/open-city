"""Tolvermill village general store, painted (`mill_store_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Keeps the exact footprint (13 x 12 m, two
storeys, eaves 6.6 m, gable ridge 9.0 m along Z), open front doorway (0, 1.6 x 2.5 m at z = +6.0),
tin street awning on 4 posts, walkable ground-floor `inside` room (east L-counter, till & scales,
4 stocked dry-goods & grocery shelf units, wooden barrels & grain sacks, cast-iron stove & pipe,
3 ceiling lamps), and exact solid collision shape of `mill_store`.

Run with:  python3 art/build.py mill_store_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_house as oh
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

WX, WZ = 13.0, 12.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20
GF = 3.60
EAVES = 6.60
RISE = 2.40
RIDGE_Y = EAVES + RISE
DOOR = (0.0, 1.60, 2.50)
DOOR_HOLE = [(0.0, 1.60, 0.0, 2.50)]
LIGHTS = ((0.0, 3.1, -1.0), (-3.0, 3.1, 2.5), (3.5, 3.1, -3.0))


def paint_clapboards(r, tone="#e8dcc0", trim="#f3efe6", corners=True):
    r.fill(tone)
    r.mottle(1.6, 0.9, 0.07)
    y = 0.22
    while y < r.mh - 0.05:
        r.shade(r.box(0, y - 0.014, r.mw, y), "#6a5c46", 0.42)
        r.light(r.box(0, y, r.mw, y + 0.018), "#fbf6ea", 0.25)
        y += 0.22
    if corners:
        r.fill(trim, r.box(0, 0, 0.18, r.mh) + r.box(r.mw - 0.18, 0, r.mw, r.mh))
    ot.foot(r, 0.28)
    ot.under(r, 0.35, 0.35)


def paint_sash(r, cx, y0, y1, w, trim="#f3efe6", upper_closed=False):
    r.fill(trim, r.box(cx - w / 2 - 0.08, y0 - 0.07, cx + w / 2 + 0.08, y1 + 0.09))
    r.shade(r.box(cx - w / 2 - 0.10, y0 - 0.11, cx + w / 2 + 0.10, y0 - 0.07), op.SOOT, 0.45)
    op.pane(r, cx - w / 2 + 0.04, y0 + 0.04, cx + w / 2 - 0.04, y1 - 0.04,
            seed_x=cx + y0, warm=0.12 if upper_closed else 0.52, lights=not upper_closed)
    r.fill(trim, r.box(cx - 0.025, y0 + 0.04, cx + 0.025, y1 - 0.04))
    ym = 0.5 * (y0 + y1)
    r.fill(trim, r.box(cx - w / 2 + 0.04, ym - 0.025, cx + w / 2 - 0.04, ym + 0.025))


def paint(s, st):
    p = {}

    # Front wall (+Z, 13.0 x 6.6 m)
    r = p["front"] = s.place(520, 264, WX, EAVES, name="store front wall")
    paint_clapboards(r)
    # Two shop display windows at x = ±3.9 (u = 6.5 ± 3.9 = 2.6 and 10.4), w = 2.6, y = 0.7..2.7
    for ux, note1, note2 in ((2.6, "FLOUR & COFFEE", "CANNED GOODS"), (10.4, "HARDWARE", "TOOLS & SEEDS")):
        r.fill("#f3efe6", r.box(ux - 1.38, 0.62, ux + 1.38, 2.80))
        op.pane(r, ux - 1.26, 0.72, ux + 1.26, 2.68, seed_x=ux, warm=0.58, lights=True)
        r.fill("#f3efe6", r.box(ux - 0.03, 0.72, ux + 0.03, 2.68))
        # Stacked dry goods & tins seen inside window
        for k in range(8):
            bx = ux - 1.12 + k * 0.28
            col = ("#a8382c", "#d6b04a", "#3c5f8a", "#4d7a48", "#c9b48a")[k % 5]
            r.fill(col, r.box(bx, 0.74, bx + 0.22, 1.06), 0.80)
        r.fill("#f7f1de", r.box(ux - 0.56, 1.88, ux + 0.56, 2.34))
        r.fill("#7a2e24", sg.write(r, note1, "gothic", ux, 2.13, sg.fitted(note1, "gothic", 1.00, 0.11)))
        r.fill("#2b2620", sg.write(r, note2, "gothic", ux, 1.95, sg.fitted(note2, "gothic", 1.00, 0.09)))
    # Doorway casing (u = 6.5, w = 1.6, h = 2.5) with dark hall fill for _far LOD
    r.fill("#f3efe6", r.box(6.5 - 0.92, 0.0, 6.5 + 0.92, 2.62))
    r.fill("#282018", r.box(6.5 - 0.80, 0.0, 6.5 + 0.80, 2.50))
    # Upper-storey closed dark windows at x = -3.5, 0.0, +3.5
    for ux in (3.0, 6.5, 10.0):
        paint_sash(r, ux, 4.55, 5.85, 1.00, upper_closed=True)
    # Shadow under front awning
    r.shade(r.box(0.3, 2.65, 12.7, 3.05), op.SOOT, 0.38)

    # Rear wall (-Z, 13.0 x 6.6 m)
    r = p["back"] = s.place(440, 224, WX, EAVES, name="store rear wall")
    paint_clapboards(r)
    # Viewer at -Z sees +X on left -> x = -3.5 is at u = 6.5 - (-3.5) = 10.0
    paint_sash(r, 10.0, 1.20, 2.50, 1.10, upper_closed=False)
    for ux in (3.0, 6.5, 10.0):
        paint_sash(r, ux, 4.55, 5.85, 1.00, upper_closed=True)

    # Side walls (±X, 12.0 x 6.6 m)
    for way, turn in (("west", False), ("east", True)):
        r = p[way] = s.place(420, 232, WZ, EAVES, name="store " + way + " wall")
        paint_clapboards(r)
        for gz in (-2.0, 2.5):
            uz = (6.0 - gz) if turn else (gz + 6.0)
            paint_sash(r, uz, 1.00, 2.50, 1.10, upper_closed=False)
        for gz in (-3.0, 0.0, 3.0):
            uz = (6.0 - gz) if turn else (gz + 6.0)
            paint_sash(r, uz, 4.55, 5.85, 1.00, upper_closed=True)

    # Gable triangle clapboards (13.0 x 2.4 m)
    r = p["gable"] = s.place(390, 96, WX, RISE, name="store gable triangle")
    paint_clapboards(r, corners=False)
    r.fill("#3c3832", r.box(6.15, 0.75, 6.85, 1.55))
    for ly in np.linspace(0.83, 1.45, 6):
        r.fill("#cbbd9e", r.box(6.20, float(ly), 6.80, float(ly) + 0.03))

    # Oxblood painted general store signboard (8.0 x 0.80 m)
    r = p["sign"] = s.place(480, 56, 8.0, 0.80, name="general store sign")
    sg.panel(r, "painted", "GENERAL STORE", "#7a2e24", sub="DRY GOODS • HARDWARE • GROCERIES", seed=92)

    # Corrugated tin roof & street awning, stone bank footing, white posts
    r = p["roof"] = ot.strip(s, "tin roof", 4.0, 3.2, px=56)
    r.fill("#57534e")
    r.mottle(1.2, 1.2, 0.14)
    for x in np.arange(0.20, 4.0, 0.20):
        r.shade(r.box(float(x), 0, float(x) + 0.03, 3.2), "#2e2c29", 0.45)
        r.light(r.box(float(x) + 0.03, 0, float(x) + 0.06, 3.2), "#85807a", 0.22)

    r = p["footing"] = ot.strip(s, "stone footing", 3.6, 1.5, px=48)
    op.stone(r, "#7d776c")

    p["trim"] = ot.flat(s, "white trim", "#f3efe6", 0.05, 48, 48, (0.6, 0.6))
    p["iron"] = ot.flat(s, "cast iron", "#36383a", 0.07, 48, 48, (0.6, 0.6))

    # ---------------- Indoors ----------------
    p["floor"] = yd.planks(s, "store plank floor", "#8a6a48", 0.24, 3.2, 2.4, px=56)
    p["ceil"] = yd.planks(s, "store plank ceiling", "#dfd6c0", 0.26, 3.2, 2.4, px=44)

    r = p["in_wall"] = ot.strip(s, "store indoor wall", 4.0, GF, px=44)
    r.fill("#e8e0cc")
    r.mottle(1.2, 1.0, 0.06)
    r.fill("#9c8362", r.box(0, 0, 4.0, 0.95))
    for x in np.arange(0.18, 4.0, 0.18):
        r.shade(r.box(float(x), 0, float(x) + 0.014, 0.95), "#54422d", 0.45)
    r.fill("#6e5236", r.box(0, 0.95, 4.0, 1.01))

    # Oak counter front & timber top
    r = p["counter"] = s.place(280, 72, 3.5, 1.0, name="oak store counter")
    r.fill("#7b4f2e")
    r.mottle(0.8, 0.35, 0.10)
    for i in range(4):
        r.raised(0.10 + i * 0.85, 0.14, 0.85 + i * 0.85, 0.84, 0.03)
    r.fill("#5c3a20", r.box(0, 0.92, 3.5, 1.0))

    p["wood_top"] = yd.planks(s, "counter timber top", "#6e5236", 0.22, 2.4, 0.85, px=56)

    # Stocked country store shelves (dry goods, canned tomatoes, coffee tins, flour sacks — zero dairy!)
    r = p["shelves"] = s.place(320, 180, 4.5, 2.6, name="stocked grocery shelves")
    r.fill("#8c6b47")
    r.fill("#302419", r.box(0.08, 0.10, 4.42, 2.52))
    cols = ("#a8382c", "#d6b04a", "#3c5f8a", "#4d7a48", "#c9b48a")
    for row, sy in enumerate(np.linspace(0.14, 2.04, 5)):
        r.fill("#8c6b47", r.box(0.04, float(sy) - 0.04, 4.46, float(sy)))
        x = 0.12
        k = row * 7 + 3
        while x < 4.30:
            k = (k * 7 + 3) % 13
            pw = 0.15 + 0.04 * (k % 4)
            ph = 0.22 + 0.05 * (k % 3)
            r.fill(cols[k % 5], r.box(x, float(sy), min(4.36, x + pw), float(sy) + ph))
            r.fill("#f4eedc", r.box(x + 0.02, float(sy) + ph * 0.35, min(4.34, x + pw - 0.02), float(sy) + ph * 0.68), 0.78)
            x += pw + 0.04

    # Staved oak barrel & burlap grain sack
    r = p["barrel"] = s.place(96, 96, 1.0, 0.9, name="oak dry goods barrel")
    r.fill("#6e4c2d")
    r.mottle(0.3, 0.4, 0.12)
    for x in np.arange(0.11, 1.0, 0.11):
        r.shade(r.box(float(x), 0, float(x) + 0.014, 0.9), "#2c1d10", 0.65)
    for hy in (0.12, 0.44, 0.76):
        r.fill("#343638", r.box(0, hy, 1.0, hy + 0.05))

    r = p["sack"] = s.place(64, 64, 0.6, 0.6, name="burlap flour sack")
    r.fill("#c9b48a")
    r.mottle(0.15, 0.15, 0.14)
    r.fill("#7a2e24", sg.write(r, "FLOUR", "gothic", 0.30, 0.30, 0.09))

    r = p["lamp"] = s.place(36, 36, 0.32, 0.16, name="store hanging lamp")
    r.fill("#f7f0d8")
    r.light(r.box(0.03, 0.02, 0.29, 0.14), "#ffffff", 0.5)
    r.sheet.lamps.append((r, 0.02, 0.02, 0.30, 0.14))
    return p


def model(t, p, st, far):
    # Stone bank footing (y = -1.50..0.00)
    t.box((0.0, -0.75, 0.0), (WX + 0.30, 1.50, WZ + 0.30), p["footing"], sides="SNEWU")

    # Four clapboard walls up to EAVES = 6.60 m
    if far:
        t.face("south", W, E, 0.0, EAVES, S, p["front"], whole=True)
    else:
        t.wall("south", S, W, E, 0.0, EAVES, p["front"], DOOR_HOLE)
        t.face("east", S - T, S, 0.0, DOOR[2], -DOOR[1] / 2, p["trim"], whole=True, ground=False)
        t.face("west", S - T, S, 0.0, DOOR[2], DOOR[1] / 2, p["trim"], whole=True, ground=False)
        t.flat_up(-DOOR[1] / 2, DOOR[1] / 2, S - T, S, DOOR[2], p["trim"], down=True, whole=True)

    t.face("north", W, E, 0.0, EAVES, N, p["back"], whole=True)
    t.face("west", N, S, 0.0, EAVES, W, p["west"], whole=True)
    t.face("east", N, S, 0.0, EAVES, E, p["east"], whole=True)

    # Gable ends facing +Z and -Z (ridge along Z at x = 0, y = 9.00 m) & pitched roof slopes
    sh.shape(t, p["gable"], [(W, EAVES, S), (E, EAVES, S), (0.0, RIDGE_Y, S)], [(0, 0), (WX, 0), (WX / 2, RISE)])
    sh.shape(t, p["gable"], [(E, EAVES, N), (W, EAVES, N), (0.0, RIDGE_Y, N)], [(0, 0), (WX, 0), (WX / 2, RISE)])

    rx = WX / 2 + 0.30
    rz = WZ / 2 + 0.30
    slope_len = math.hypot(rx, RISE)
    uv_roof = p["roof"].uv(0, 0, 2 * rz, slope_len)
    # East (+X) & West (-X) roof slopes + soffit undersides
    t.quad([(rx, EAVES, rz), (rx, EAVES, -rz), (0.0, RIDGE_Y, -rz), (0.0, RIDGE_Y, rz)], uv_roof, 0.96)
    t.quad([(-rx, EAVES, -rz), (-rx, EAVES, rz), (0.0, RIDGE_Y, rz), (0.0, RIDGE_Y, -rz)], uv_roof, 0.96)
    t.quad([(rx, EAVES, -rz), (rx, EAVES, rz), (0.0, RIDGE_Y, rz), (0.0, RIDGE_Y, -rz)], uv_roof, 0.65)
    t.quad([(-rx, EAVES, rz), (-rx, EAVES, -rz), (0.0, RIDGE_Y, -rz), (0.0, RIDGE_Y, rz)], uv_roof, 0.65)

    # General store signboard & corrugated tin street awning on 4 posts
    t.box((0.0, 3.75, S + 0.06), (8.00, 0.80, 0.10), p["trim"], sides="SNEWUD", per={"S": p["sign"]})
    az = S + 1.90
    t.box((0.0, 3.05, 0.5 * (S + az)), (WX - 0.60, 0.12, az - S), p["trim"], sides="SNEWUD",
          per={"U": p["roof"], "D": p["ceil"]})
    for px in (-6.0, -2.0, 2.0, 6.0):
        t.box((px, 1.50, az - 0.10), (0.12, 3.00, 0.12), p["trim"], sides="SNEW")

    if far:
        return

    # Walkable ground-floor room (`inside` node)
    t.inside()
    iw, ie, in_, is_ = W + T, E - T, N + T, S - T
    t.flat_up(iw, ie, in_, is_, 0.02, p["floor"])
    t.flat_up(iw, ie, in_, is_, GF, p["ceil"], down=True)
    t.face("south", iw, ie, 0.0, GF, in_, p["in_wall"])
    t.wall("north", is_, iw, ie, 0.0, GF, p["in_wall"], DOOR_HOLE)
    t.face("east", in_, is_, 0.0, GF, iw, p["in_wall"])
    t.face("west", in_, is_, 0.0, GF, ie, p["in_wall"])

    # East L-shaped oak counter, till & scales
    cx = 3.40
    t.box((cx, 0.50, -1.00), (0.72, 1.00, 7.00), p["counter"], sides="SNEWU", per={"U": p["wood_top"]})
    t.box((cx + 1.00, 0.50, 2.85), (2.72, 1.00, 0.72), p["counter"], sides="SNEWU", per={"U": p["wood_top"]})
    t.box((cx, 1.20, 1.40), (0.48, 0.35, 0.40), p["iron"], sides="SNEWU")
    t.box((cx, 1.12, -3.00), (0.48, 0.16, 0.58), p["iron"], sides="SNEWU")

    # Four stocked shelf units matching exact solid volumes
    t.box((ie - 0.25, 1.30, -0.80), (0.50, 2.60, 6.80), p["wood_top"], sides="SNWU", per={"W": p["shelves"]})
    t.box((-0.50, 1.30, in_ + 0.25), (11.20, 2.60, 0.50), p["wood_top"], sides="SEWU", per={"S": p["shelves"]})
    t.box((iw + 0.25, 1.20, -0.65), (0.50, 2.40, 8.30), p["wood_top"], sides="SNEU", per={"E": p["shelves"]})
    t.box((-2.00, 0.80, -1.25), (1.20, 1.60, 4.50), p["wood_top"], sides="SNEWU",
          per={"E": p["shelves"], "W": p["shelves"]})

    # Barrels, grain sacks, cast-iron stove + flue pipe, and 3 hanging lamps
    for bx, bz in ((-1.6, 4.6), (-2.4, 4.9)):
        sh.round_wall(t, p["barrel"], bx, bz, 0.32, 0.02, 0.90, 8)
        sh.cap(t, p["wood_top"], bx, bz, 0.32, 0.90, 8)
    for sx, sz in ((1.4, 4.9), (1.9, 4.6)):
        t.box((sx, 0.30, sz), (0.50, 0.60, 0.35), p["sack"], sides="SNEWU")
    sh.round_wall(t, p["iron"], -4.2, -1.5, 0.32, 0.02, 0.84, 8)
    sh.cap(t, p["iron"], -4.2, -1.5, 0.32, 0.84, 8)
    t.box((-4.2, 2.22, -1.5), (0.14, 2.76, 0.14), p["iron"], sides="SNEW")
    for lx, ly, lz in LIGHTS:
        t.box((lx, 0.5 * (ly + GF), lz), (0.03, GF - ly, 0.03), p["iron"], sides="SNEW")
        t.box((lx, ly, lz), (0.32, 0.12, 0.32), p["lamp"], sides="SNEWUD")


sys.modules["mill_store"] = oh.Script(os.path.join(HERE, "mill_store.py"))
ot.build(
    __file__,
    "mill_store",
    {"": dict(seed=4701)},
    paint,
    model,
    "Tolvermill's 13 x 12 m two-storey clapboard general store, painted on one sheet.",
)
