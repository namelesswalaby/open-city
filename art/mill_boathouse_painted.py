"""Tolvermill 1852 Mill-Pond Skiff & Boathouse, painted (`mill_boathouse_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Keeps the exact 8.4 x 7.0 m weathered-sage
board-and-batten timber boathouse on sandstone river piers, calm mill-pond water basin & bank
apron, split Welsh-slate gable roof with louvered ridge cupola (7.42 m) & projecting +Z tackle-loft
hoist beam, open +Z creek-lane double doors, open +X dock doorway, twin open -Z water boat-slip
portals holding two moored wooden skiffs beside the walkable U-shaped interior timber catwalk,
attached east cedar landing dock on timber pilings, freestanding pond-rules notice board, and
exact solid collision shape of `mill_boathouse`.

Run with:  python3 art/build.py mill_boathouse_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

BX0, BX1 = -4.20, 4.20
BZ0, BZ1 = -4.20, 2.80
WT = 0.26
DECK_Y = 0.24
EAVE_Y = 3.65
RIDGE_Y = 6.10

FRONT_DOOR = [(0.0, 2.10, DECK_Y, 2.59)]
WATER_SLIPS = [(-1.90, 2.70, 0.0, 2.75), (1.90, 2.70, 0.0, 2.75)]
EAST_DOOR = [(1.25, 1.20, DECK_Y, 2.48)]


def paint_sage_batten(r, corners=True):
    r.fill("#5d7362")
    r.mottle(1.3, 1.0, 0.09)
    x = 0.28
    while x < r.mw - 0.05:
        r.shade(r.box(x, 0, x + 0.022, r.mh), "#344438", 0.52)
        r.light(r.box(x + 0.022, 0, x + 0.048, r.mh), "#7a917f", 0.24)
        x += 0.28
    if corners:
        r.fill("#ebe5d5", r.box(0, 0, 0.15, r.mh) + r.box(r.mw - 0.15, 0, r.mw, r.mh))
    ot.foot(r, 0.28)
    ot.under(r, 0.36, 0.35)


def paint_win(r, cx, cy, w=1.08, h=1.22):
    y0, y1 = cy - h / 2, cy + h / 2
    r.fill("#ebe5d5", r.box(cx - w / 2 - 0.06, y0 - 0.05, cx + w / 2 + 0.06, y1 + 0.06))
    r.fill("#423020", r.box(cx - w / 2 - 0.09, y0 - 0.11, cx + w / 2 + 0.09, y0 - 0.04))
    op.pane(r, cx - w / 2 + 0.04, y0 + 0.04, cx + w / 2 - 0.04, y1 - 0.04, seed_x=cx + cy, warm=0.52, lights=True)
    r.fill("#ebe5d5", r.box(cx - 0.025, y0 + 0.04, cx + 0.025, y1 - 0.04))
    r.fill("#ebe5d5", r.box(cx - w / 2 + 0.04, cy - 0.025, cx + w / 2 - 0.04, cy + 0.025))


def paint(s, st):
    p = {}

    # Front wall (+Z = +2.80, 8.40 x 3.65 m)
    r = p["front"] = s.place(420, 184, BX1 - BX0, EAVE_Y, name="boathouse front wall")
    paint_sage_batten(r)
    paint_win(r, 4.20 - 3.05, 1.92)
    paint_win(r, 4.20 + 3.05, 1.92)
    r.fill("#ebe5d5", r.box(4.20 - 1.16, DECK_Y, 4.20 + 1.16, 2.70))
    r.fill("#1e2824", r.box(4.20 - 1.05, DECK_Y, 4.20 + 1.05, 2.59))

    # Water-side rear wall (-Z = -4.20, 8.40 x 3.65 m) with twin slip portals
    r = p["back"] = s.place(420, 184, BX1 - BX0, EAVE_Y, name="boathouse slip wall")
    paint_sage_batten(r)
    r.fill("#ebe5d5", r.box(0.65, 2.75, 7.75, 2.90))

    # West wall (-X = -4.20, 7.00 x 3.65 m; u = z - (-4.20) = z + 4.20)
    r = p["west"] = s.place(350, 184, BZ1 - BZ0, EAVE_Y, name="boathouse west wall")
    paint_sage_batten(r)
    paint_win(r, -2.45 + 4.20, 1.92, w=1.18)
    paint_win(r, 0.85 + 4.20, 1.92, w=1.18)

    # East dock wall (+X = +4.20, 7.00 x 3.65 m; viewer at +X sees +Z on left -> u = 2.80 - z)
    r = p["east"] = s.place(350, 184, BZ1 - BZ0, EAVE_Y, name="boathouse east wall")
    paint_sage_batten(r)
    paint_win(r, 2.80 - (-2.10), 1.92, w=1.24)
    r.fill("#ebe5d5", r.box(2.80 - 1.92, DECK_Y, 2.80 - 0.58, 2.58))
    r.fill("#1e2824", r.box(2.80 - 1.85, DECK_Y, 2.80 - 0.65, 2.48))
    # Hanging orange lifebuoy at z = -0.20 -> u = 3.00, y = 1.68
    ring = np.clip(r.oval(3.00, 1.68, 0.28, 0.28) - r.oval(3.00, 1.68, 0.14, 0.14), 0, 1)
    r.fill("#d95626", ring)
    r.fill("#f5f0e4", ring * (r.box(2.96, 1.38, 3.04, 1.98) + r.box(2.70, 1.64, 3.30, 1.72)))

    # Front gable (+Z, 8.40 x 2.45 m) with tackle-loft hatch & MILL POND BOATHOUSE fascia board
    gh = RIDGE_Y - EAVE_Y
    r = p["gable_front"] = s.place(420, 128, BX1 - BX0, gh, name="boathouse front gable")
    paint_sage_batten(r, corners=False)
    r.fill("#ebe5d5", r.box(4.20 - 0.64, 1.13 - 0.56, 4.20 + 0.64, 1.13 + 0.56))
    r.fill("#1f3247", r.box(4.20 - 0.55, 1.13 - 0.48, 4.20 + 0.55, 1.13 + 0.48))
    r.fill("#ebe5d5", r.box(4.18, 1.13 - 0.48, 4.22, 1.13 + 0.48))

    r = p["gable_back"] = s.place(360, 112, BX1 - BX0, gh, name="boathouse rear gable")
    paint_sage_batten(r, corners=False)
    paint_win(r, 4.20, 1.07, w=0.96, h=0.82)

    r = p["front_sign"] = s.place(340, 56, 3.58, 0.58, name="boathouse gable sign")
    sg.panel(r, "painted", "MILL POND BOATHOUSE", "#1f3247", sub="SKIFFS • OARS • TACKLE • EST. 1852", seed=1852)

    r = p["rules_sign"] = s.place(160, 104, 1.32, 0.86, name="dock landing sign")
    r.fill("#1f3247")
    sg.frame_of(r, "#ebe5d5", 0.04)
    r.fill("#f7f1df", sg.write(r, "BOAT LANDING", "gothic", 0.66, 0.56, 0.12, track=0.04))
    r.fill("#e8c872", sg.write(r, "NO WAKE IN BASIN", "gothic", 0.66, 0.36, 0.085, track=0.04))
    r.fill("#ebe5d5", sg.write(r, "DAYLIGHT LAUNCH ONLY", "gothic", 0.66, 0.18, 0.075, track=0.03))

    # Split Welsh-slate roof, calm pond water, gravel bank, sandstone piers, cedar dock & wooden skiffs
    r = p["slate"] = ot.strip(s, "welsh slate roof", 3.6, 2.8, px=56)
    op.shingles(r, "#2e343d", 0.18, 0.28)

    r = p["water"] = ot.strip(s, "mill pond water", 4.0, 4.0, px=44)
    r.fill("#264754")
    r.mottle(1.4, 0.8, 0.10, warm=False)
    r.light(op.ramp(np.sin(r.Y * 14.0 + r.noise(0.8, 0.4) * 4.0), 0.65, 1.0), "#6b96a6", 0.20)

    r = p["bank"] = ot.strip(s, "gravel bank apron", 3.2, 2.2, px=48)
    yd.earth(r, "#666257")

    r = p["stone"] = ot.strip(s, "sandstone retaining wall", 2.8, 0.6, px=52)
    op.stone(r, "#857f73")

    p["cedar_deck"] = yd.planks(s, "cedar dock planks", "#8c5f38", 0.18, 2.8, 2.0, px=56)
    p["catwalk"] = yd.planks(s, "interior catwalk", "#755a3e", 0.18, 2.6, 1.8, px=52)
    p["timber"] = yd.planks(s, "dark boathouse timber", "#423020", 0.16, 2.0, 0.4, px=48)
    p["navy"] = ot.flat(s, "navy door leaf", "#1f3247", 0.05, 48, 48, (0.8, 0.8))
    p["cream"] = ot.flat(s, "cream trim", "#ebe5d5", 0.04, 48, 48, (0.8, 0.8))
    p["skiff_red"] = yd.planks(s, "red cedar skiff", "#8f3229", 0.12, 1.8, 0.48, px=56)
    p["iron"] = ot.flat(s, "hoist iron", "#222529", 0.06, 32, 32, (0.4, 0.4))

    r = p["cupola"] = s.place(96, 64, 1.06, 0.48, name="boathouse cupola")
    r.fill("#ebe5d5")
    r.fill("#1f3247", r.box(0.14, 0.06, 0.92, 0.42))
    for ly in np.linspace(0.11, 0.37, 4):
        r.fill("#0e1824", r.box(0.18, float(ly), 0.88, float(ly) + 0.03))

    r = p["in_sage"] = ot.strip(s, "boathouse inner wall", 3.2, EAVE_Y, px=44)
    paint_sage_batten(r, corners=False)

    r = p["lamp"] = s.place(32, 32, 0.20, 0.20, name="boathouse marine lamp")
    r.fill("#ffebb8")
    r.sheet.lamps.append((r, 0.02, 0.02, 0.18, 0.18))
    return p


def add_moored_skiff(t, p, cx, cz, hull_piece, far):
    t.box((cx, 0.22, cz), (1.32, 0.36, 3.60), hull_piece, sides="SNEWU", per={"U": p["catwalk"]})
    if not far:
        t.box((cx, 0.24, cz - 2.10), (0.86, 0.34, 0.72), hull_piece, sides="SNEWU")
        t.box((cx, 0.24, cz + 2.04), (1.02, 0.34, 0.56), hull_piece, sides="SNEWU")
        for dz in (-1.10, 0.0, 1.10):
            t.box((cx, 0.41, cz + dz), (1.24, 0.05, 0.28), p["cream"], sides="SNEWU")


def model(t, p, st, far):
    # 1. Front gravel bank apron, calm mill-pond water basin & sandstone retaining wall/piers
    t.box((0.95, -0.05, 3.88), (11.50, 0.14, 2.15), p["stone"], sides="SNEWU", per={"U": p["bank"]})
    t.box((0.95, 0.02, -1.25), (11.50, 0.08, 8.15), p["stone"], sides="SNEWU", per={"U": p["water"]})
    t.box((0.95, 0.14, BZ1), (11.40, 0.32, 0.36), p["stone"], sides="SNEWU")
    for px in (BX0 + 0.25, 0.0, BX1 - 0.25):
        for pz in (BZ0 + 0.25, -0.70, BZ1 - 0.20):
            t.box((px, 0.14, pz), (0.52, 0.32, 0.52), p["stone"], sides="SNEWU")

    # Threshold plank ramp & east cedar landing dock (x = 4.20..6.15, z = -4.20..2.80)
    t.box((0.0, 0.12, BZ1 + 0.44), (2.70, 0.16, 0.96), p["catwalk"], sides="SNEWU")
    dx0, dx1 = BX1, 6.15
    t.box((0.5 * (dx0 + dx1), DECK_Y - 0.04, -0.70), (dx1 - dx0, 0.10, BZ1 - BZ0), p["timber"], sides="SNEWU",
          per={"U": p["cedar_deck"]})
    for pz in (-3.95, -1.60, 0.70, 2.55):
        sh.round_wall(t, p["timber"], dx1 - 0.16, pz, 0.13, -0.05, 0.98, 8)
        sh.cap(t, p["cream"], dx1 - 0.16, pz, 0.13, 0.98, 8)
    t.box((BX1 + 0.50, 0.50, -0.55), (0.58, 0.16, 1.65), p["catwalk"], sides="SNEWU")

    # Freestanding pond-rules notice board at (5.20, BZ1 + 0.85)
    nx, nz = 5.20, BZ1 + 0.85
    for ddx in (-0.64, 0.64):
        t.box((nx + ddx, 0.98, nz), (0.10, 1.96, 0.10), p["timber"], sides="SNEWU")
    t.box((nx, 1.42, nz), (1.32, 0.86, 0.10), p["navy"], sides="SNEWUD", per={"S": p["rules_sign"]})

    # Two moored skiffs in the west (-1.88) and east (+1.88) water slips
    add_moored_skiff(t, p, -1.88, -2.05, p["cedar_deck"], far)
    add_moored_skiff(t, p, 1.88, -1.80, p["skiff_red"], far)

    # 2. Main boathouse exterior walls
    if far:
        t.face("south", BX0, BX1, DECK_Y, EAVE_Y, BZ1, p["front"], whole=True)
        t.wall("north", BZ0, BX0, BX1, DECK_Y, EAVE_Y, p["back"], WATER_SLIPS)
        t.face("east", BZ0, BZ1, DECK_Y, EAVE_Y, BX1, p["east"], whole=True)
    else:
        t.wall("south", BZ1, BX0, BX1, DECK_Y, EAVE_Y, p["front"], FRONT_DOOR)
        t.wall("north", BZ0, BX0, BX1, DECK_Y, EAVE_Y, p["back"], WATER_SLIPS)
        t.wall("east", BX1, BZ0, BZ1, DECK_Y, EAVE_Y, p["east"], EAST_DOOR)
    t.face("west", BZ0, BZ1, DECK_Y, EAVE_Y, BX0, p["west"], whole=True)

    # Front door rain hood, front signboard, gable ends, tackle-loft hoist beam & Welsh-slate roof
    t.box((0.0, 2.83, BZ1 + 0.50), (2.96, 0.12, 0.96), p["slate"], sides="SNEWUD")
    t.box((0.0, 3.68, BZ1 + 0.07), (3.58, 0.58, 0.10), p["navy"], sides="SNEWUD", per={"S": p["front_sign"]})

    gh = RIDGE_Y - EAVE_Y
    sh.shape(t, p["gable_front"], [(BX0, EAVE_Y, BZ1), (BX1, EAVE_Y, BZ1), (0.0, RIDGE_Y, BZ1)],
             [(0, 0), (8.4, 0), (4.2, gh)])
    sh.shape(t, p["gable_back"], [(BX1, EAVE_Y, BZ0), (BX0, EAVE_Y, BZ0), (0.0, RIDGE_Y, BZ0)],
             [(0, 0), (8.4, 0), (4.2, gh)])
    t.box((0.0, 5.58, BZ1 + 0.45), (0.16, 0.16, 1.10), p["timber"], sides="SNEWUD")

    rz0, rz1 = BZ0 - 0.46, BZ1 + 0.48
    rx = BX1 + 0.44
    slope = (RIDGE_Y - EAVE_Y) / 4.20
    ye = EAVE_Y - slope * 0.44
    rt = 0.18
    uv_r = p["slate"].uv(0, 0, rz1 - rz0, math.hypot(rx, RIDGE_Y - ye))
    t.quad([(rx, ye + rt, rz1), (rx, ye + rt, rz0), (0.0, RIDGE_Y + rt, rz0), (0.0, RIDGE_Y + rt, rz1)], uv_r, 0.96)
    t.quad([(-rx, ye + rt, rz0), (-rx, ye + rt, rz1), (0.0, RIDGE_Y + rt, rz1), (0.0, RIDGE_Y + rt, rz0)], uv_r, 0.96)
    t.quad([(rx, ye, rz0), (rx, ye, rz1), (0.0, RIDGE_Y, rz1), (0.0, RIDGE_Y, rz0)], p["timber"].uv(), 0.65)
    t.quad([(-rx, ye, rz1), (-rx, ye, rz0), (0.0, RIDGE_Y, rz0), (0.0, RIDGE_Y, rz1)], p["timber"].uv(), 0.65)
    t.face("east", rz0, rz1, ye, ye + rt, rx, p["cream"], whole=True, ground=False)
    t.face("west", rz0, rz1, ye, ye + rt, -rx, p["cream"], whole=True, ground=False)
    t.box((0.0, RIDGE_Y + rt + 0.02, -0.70), (0.24, 0.14, rz1 - rz0 + 0.06), p["slate"], sides="SNEWU")

    # Louvered ridge cupola at z = -0.70 (peak 7.42 m)
    cz_c = -0.70
    t.box((0.0, 6.26, cz_c), (1.26, 0.56, 1.26), p["cream"], sides="SNEWU")
    t.box((0.0, 6.68, cz_c), (1.06, 0.48, 1.06), p["cupola"], sides="SNEW")
    sh.frustum(t, p["slate"], 0.0, cz_c, 1.32, 1.32, 6.94, 0.14, 0.14, 7.36, top=p["iron"], under=p["cream"])
    t.box((0.0, 7.42, cz_c), (0.06, 0.24, 0.06), p["iron"], sides="SNEWU")

    if far:
        return

    # Swung-open navy double doors flanking front doorway
    for sx in (-1.59, 1.59):
        t.box((sx, 1.40, BZ1 + 0.06), (0.98, 2.30, 0.07), p["navy"], sides="SNEWU")

    # Walkable `inside` boathouse basin & U-shaped catwalk
    t.inside()
    t.box((0.0, DECK_Y - 0.04, 1.82), (BX1 - BX0 - 0.20, 0.10, 1.95), p["timber"], sides="SNEWU", per={"U": p["catwalk"]})
    t.box((BX0 + 0.58, DECK_Y - 0.04, -1.65), (0.92, 0.10, 5.10), p["timber"], sides="SNEWU", per={"U": p["catwalk"]})
    t.box((0.0, DECK_Y - 0.04, -1.65), (0.76, 0.10, 5.10), p["timber"], sides="SNEWU", per={"U": p["catwalk"]})
    t.box((BX1 - 0.58, DECK_Y - 0.04, -1.65), (0.92, 0.10, 5.10), p["timber"], sides="SNEWU", per={"U": p["catwalk"]})

    ix0, ix1, iz0, iz1 = BX0 + WT, BX1 - WT, BZ0 + WT, BZ1 - WT
    t.wall("north", iz1, ix0, ix1, DECK_Y, EAVE_Y, p["in_sage"], FRONT_DOOR)
    t.wall("south", iz0, ix0, ix1, DECK_Y, EAVE_Y, p["in_sage"], WATER_SLIPS)
    t.face("east", iz0, iz1, DECK_Y, EAVE_Y, ix0, p["in_sage"])
    t.wall("west", ix1, iz0, iz1, DECK_Y, EAVE_Y, p["in_sage"], EAST_DOOR)

    # Interior tackle bench & twin hanging marine lamps
    t.box((-2.85, 0.52, 2.05), (1.75, 0.62, 0.66), p["catwalk"], sides="SNEWU")
    for lz in (-2.00, 1.20):
        t.box((0.0, 2.84, lz), (0.20, 0.20, 0.20), p["lamp"], sides="SNEWUD")


ot.build(
    __file__,
    "mill_boathouse",
    {"": dict(seed=4707)},
    paint,
    model,
    "Tolvermill's 1852 weathered-sage Mill-Pond Skiff & Boathouse (8.4 x 7.0 m + east cedar dock), painted on one sheet.",
)
