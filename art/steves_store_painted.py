"""The painted Steve's Food n Stuff country-town grocery (`steves_store_painted`): today's `steves_store`
(20.0 x 14.0 m brick shop with 7.4 m painted board false front, 6,232 drawn triangles in 30 roles) drawn the painted
way on `oc_trade` and `oc_painter_signs`.

Reads brand colors from `mods/base/brands/steves.json` when present (with exact fallback colors for sparse checkouts).
Preserves the red false-front sign board with the red-apple-on-cream-oval emblem and "STEVE'S" over "FOOD N STUFF",
green awning, outdoor produce stands, two shopfront display windows that glow at night, open 2.0 m front doorway at
`x = +0.8`, shut rear delivery door, and the complete walkable shop interior (`inside`): striped linoleum floor,
strip-lit ceiling, three long grocery gondolas, one short gondola, east wall shelving, ten-door back refrigerated
cooler under the interior apple emblem and "STEVE'S" lettering, two produce tables, and the checkout till counter with
register, scale, sweets and stool. Borrows the exact `solid-colonly` collider from `mods/base/models/steves_store.glb`.

Run with:  python3 art/build.py steves_store_painted
"""
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_build as oc
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND_PATH = os.path.join(HERE, "..", "mods", "base", "brands", "steves.json")
DEFAULT_BRAND = {
    "board": "#9e2b25",
    "letter": "#f4ead0",
    "leaf": "#3d7a3a",
    "apple": "#c8322a",
    "trim": "#2f5d36",
}
if os.path.exists(BRAND_PATH):
    with open(BRAND_PATH, encoding="utf-8") as _f:
        C = json.load(_f)["colors"]
else:
    C = DEFAULT_BRAND

BOARD, LETTER, LEAF, APPLE, TRIM = C["board"], C["letter"], C["leaf"], C["apple"], C["trim"]
STALK, BRICK, MORTAR, CORNICE = "#5a3b22", "#8a4a36", "#a88875", "#e8e0cc"
FRAME, ROOF, FLOOR, CEIL = "#ede6d3", "#4d4f52", "#d6cfbe", "#efeadf"
SHELF, WOOD, DARK, METAL, COOLER = "#c8c3b5", "#8b6440", "#1f2023", "#9aa0a5", "#dfe3e6"
GOODS = ("#c8382c", "#e0a020", "#2e7d4f", "#3a6fb0", "#ece6d6", "#8a4fa0")
VEG = ("#4f8a2e", "#e07a1e", "#b8221c", "#8a6a3a")

SX, SZ, SH, FRONT_H = 20.0, 14.0, 4.6, 7.4
W, E, N, S = -SX / 2, SX / 2, -SZ / 2, SZ / 2
T = 0.30
DOOR_X, DOOR_W, DOOR_H = 0.8, 2.0, 2.6
FRONT_HOLES = [(DOOR_X, DOOR_W, 0.0, DOOR_H)]
WIN = [(-5.2, 7.0), (6.2, 6.0)]
SILL, HEAD = 0.7, 3.2
AISLES = (-8.0, -5.0, -2.0)
SHORT = (6.0, -5.0, -1.2)
TILL = (5.2, 3.0)
GONDOLA_TOP = 1.90


def brick_course(r, y0, y1):
    sub = r.box(0, y0, r.mw, y1)
    r.blocks(BRICK, 0.36, 0.12, 0.022, MORTAR, vary=0.045,
             tints=("#7f4230", "#95523d", "#7a3e2c", "#8f4e3a"), chance=0.35, lip=0.03)
    if y0 > 0 or y1 < r.mh:
        pass
    r.mottle(1.8, 1.2, 0.065)


def paint_apple_mark(r, cx, cy, h):
    """Steve's apple mark: cream oval in a red rim, two-lobed red apple, brown stalk and green leaf."""
    rx, ry = h * 0.42, h * 0.50
    r.shade(r.oval(cx + 0.03 * h, cy - 0.04 * h, rx * 1.04, ry * 1.04), "#1a0e0a", 0.55)
    r.fill(BOARD, r.oval(cx, cy, rx, ry))
    r.fill(LETTER, r.oval(cx, cy, rx * 0.85, ry * 0.87))
    ar = h * 0.20
    apple_m = (r.oval(cx - ar * 0.42, cy - h * 0.02, ar, ar * 1.04)
               + r.oval(cx + ar * 0.42, cy - h * 0.02, ar, ar * 1.04)
               + r.oval(cx, cy - h * 0.10, ar * 0.92, ar * 0.92)).clip(0, 1)
    r.fill(APPLE, apple_m)
    r.light(r.oval(cx - ar * 0.48, cy + h * 0.05, ar * 0.32, ar * 0.42) * apple_m, "#ffd6cc", 0.42)
    r.fill(STALK, r.line(cx, cy + h * 0.12, cx + h * 0.04, cy + h * 0.27, h * 0.045))
    r.fill(LEAF, r.oval(cx + h * 0.13, cy + h * 0.26, h * 0.10, h * 0.05))


def paint_sign_board(r):
    """17.5 x 2.8 m red false-front sign board: green trim border, apple mark, STEVE'S over FOOD N STUFF."""
    r.fill(TRIM)
    r.fill(BOARD, r.box(0.15, 0.15, r.mw - 0.15, r.mh - 0.15))
    r.mottle(1.8, 0.6, 0.06)
    r.raised(0.15, 0.15, r.mw - 0.15, r.mh - 0.15, 0.05, sunk=True)
    # Apple mark at x_world = -6.3 -> u = 8.75 - 6.30 = 2.45, cy = 1.40, h = 2.10
    paint_apple_mark(r, 2.45, 1.40, 2.10)
    # STEVE'S over FOOD N STUFF centered on right portion (x_world = +1.6 -> u = 10.35)
    m_top = sg.write(r, "STEVE'S", "slab", 10.35, 1.48, 0.96, track=0.05)
    sg.raise_letters(r, m_top, LETTER, 0.032, lit="#fffaf0", dark="#3b120e")
    m_sub = sg.write(r, "FOOD N STUFF", "gothic", 10.35, 0.42, 0.56, track=0.07)
    sg.raise_letters(r, m_sub, LETTER, 0.022, lit="#fffaf0", dark="#3b120e")
    # Warm lamp glow pools from the 3 overhead gooseneck lamps (x = -6, 0, +6 -> u = 2.75, 8.75, 14.75)
    for lu in (2.75, 8.75, 14.75):
        r.light(r.oval(lu, r.mh - 0.35, 2.2, 0.95, 0.9), "#fff0c4", 0.18)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.35), "#260d0a", 0.25)


def paint_front(r):
    """20.0 x 7.4 m storefront: brick ground storey (0..4.6), cream clapboard false front (4.6..7.4),
    two lit grocery display windows, open doorway + fanlight at x = +0.8 (u = 10.8)."""
    brick_course(r, 0.0, SH)
    # Upper painted board false front (y = 4.60 .. 7.40)
    r.fill(FRAME, r.box(0, SH, SX, FRONT_H))
    for yk in np.arange(SH + 0.18, FRONT_H, 0.20):
        r.shade(r.box(0, yk - 0.02, SX, yk), "#8c826e", 0.34)
    r.fill(CORNICE, r.box(0, SH - 0.04, SX, SH + 0.12))
    r.fill(TRIM, r.box(0, FRONT_H - 0.18, SX, FRONT_H - 0.06))

    # Two large shopfront windows: (-5.2, 7.0) -> u = 1.3..8.3; (6.2, 6.0) -> u = 13.2..19.2, y = 0.7..3.2
    for wx, ww in WIN:
        u0, u1 = (wx - ww / 2) - W, (wx + ww / 2) - W
        um = (u0 + u1) / 2
        r.fill(FRAME, r.box(u0 - 0.14, SILL - 0.12, u1 + 0.14, HEAD + 0.12))
        ot.glazing(r, u0, SILL, u1, HEAD, panes=2, frame=FRAME, lit=True)
        r.fill(FRAME, r.box(u0, 2.21, u1, 2.29))
        # Colorful stacked produce/posters visible faintly inside lower window
        for k in range(5):
            px = u0 + 0.35 + k * (ww - 0.7) / 4.5
            r.fill(VEG[k % 4], r.box(px, SILL + 0.06, px + 0.65, SILL + 0.42), 0.35)
        r.shade(r.box(u0 - 0.10, SILL - 0.28, u1 + 0.10, SILL - 0.12), "#3d261c", 0.45)

    # Open doorway frame at x = +0.8 -> u = 10.8 (w = 2.0, h = 2.6) + glazed fanlight above (2.72..4.56)
    du0, du1 = (DOOR_X - DOOR_W / 2) - W, (DOOR_X + DOOR_W / 2) - W
    r.fill(FRAME, r.box(du0 - 0.14, 0.0, du1 + 0.14, SH - 0.06))
    r.fill("#22282d", r.box(du0, 0.0, du1, DOOR_H))
    ot.glazing(r, du0 + 0.04, DOOR_H + 0.14, du1 - 0.04, SH - 0.14, panes=2, frame=FRAME, lit=True)

    # Shadow under awning & sign board
    r.shade(r.box(0.4, 3.15, SX - 0.4, 3.85), "#261812", 0.42)
    r.shade(r.box(1.2, 4.42, SX - 1.2, 4.62), "#3a3226", 0.38)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.1)) * (0.4 + 0.6 * r.noise(1.4, 0.8)), "#3d2b20", 0.45)


def paint_gondola(r, seed_off=0):
    """Grocery shelf side: 3 tiers of brightly packaged tins, boxes, bottles & red top runner."""
    r.fill(SHELF)
    r.fill(BOARD, r.box(0, r.mh - 0.16, r.mw, r.mh))
    r.shade(r.box(0, 0, r.mw, 0.12), DARK, 0.55)
    for row, sy in enumerate((0.18, 0.72, 1.26)):
        r.fill("#9c978a", r.box(0, sy - 0.04, r.mw, sy))
        r.shade(r.box(0, sy + 0.38, r.mw, sy + 0.48), "#46423a", 0.42)
        ux = 0.08
        k = 0
        while ux < r.mw - 0.14:
            pw = float(r.rng.uniform(0.14, 0.34))
            ph = float(r.rng.uniform(0.24, 0.40))
            col = GOODS[(k + row + seed_off) % len(GOODS)]
            r.fill(col, r.box(ux, sy, min(r.mw - 0.06, ux + pw - 0.025), sy + ph))
            r.fill(LETTER, r.box(ux + 0.02, sy + ph * 0.38, min(r.mw - 0.08, ux + pw - 0.045), sy + ph * 0.64), 0.72)
            ux += pw
            k += 1


def paint_cooler(r):
    """15.0 x 2.1 m 10-door glass dairy & cold-drink cooler along back wall."""
    r.fill(COOLER)
    r.fill("#28363e", r.box(0.20, 0.16, 14.80, 1.96))
    for i in range(10):
        x0 = 0.20 + i * 1.46
        x1 = x0 + 1.42
        # Lit cold interior shelves & stocked milk jugs / cartons / bottles
        r.light(r.box(x0 + 0.04, 0.20, x1 - 0.04, 1.92), "#daf0fa", 0.36)
        for row, sy in enumerate((0.26, 0.78, 1.30)):
            r.fill(METAL, r.box(x0 + 0.04, sy - 0.03, x1 - 0.04, sy))
            for j in range(4):
                gx = x0 + 0.10 + j * 0.32
                col = GOODS[(i + row + j) % len(GOODS)]
                r.fill(col, r.box(gx, sy, gx + 0.25, sy + 0.38), 0.88)
        # Stainless door frame & dark handle
        r.fill(METAL, r.box(x0, 0.16, x0 + 0.05, 1.96) + r.box(x1 - 0.05, 0.16, x1, 1.96))
        r.fill(DARK, r.box(x1 - 0.12, 0.88, x1 - 0.07, 1.28))
    r.fill(METAL, r.box(0.20, 1.92, 14.80, 2.00) + r.box(0.0, 0.0, 15.0, 0.16))


def paint_produce_top(r):
    """Bins of fresh farm vegetables & fruit: cabbages, oranges, red apples, russet potatoes."""
    r.fill(WOOD)
    n_bins = 4
    bw = r.mw / n_bins
    for i in range(n_bins):
        x0, x1 = i * bw + 0.06, (i + 1) * bw - 0.06
        base_c = VEG[i % 4]
        r.fill(op.mix(base_c, "#1a140e", 0.30), r.box(x0, 0.06, x1, r.mh - 0.06))
        for _ in range(28):
            ox = float(r.rng.uniform(x0 + 0.08, x1 - 0.08))
            oy = float(r.rng.uniform(0.12, r.mh - 0.12))
            rad = float(r.rng.uniform(0.07, 0.13))
            c = op.mix(base_c, "#fff4d0" if r.rng.random() < 0.5 else "#26180e", float(r.rng.uniform(0.0, 0.24)))
            r.fill(c, r.oval(ox, oy, rad, rad * 0.9))
        r.fill(WOOD, r.box(x1, 0, x1 + 0.08, r.mh))


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "store front", SX, FRONT_H, px=34)
    paint_front(r)

    p["sign"] = r = ot.block(s, "steves sign board", 17.5, 2.8, px=42)
    paint_sign_board(r)

    p["back"] = r = ot.block(s, "store rear brick", SX, SH, px=24)
    brick_course(r, 0.0, SH)
    r.fill(CORNICE, r.box(0, SH - 0.24, SX, SH))
    # Shut dark back delivery door at x = -6.0 -> u = E - (-6.0) = 16.0 (w = 1.0, h = 2.2)
    r.fill("#32363a", r.box(15.42, 0.0, 16.58, 2.28))
    r.fill(DARK, r.box(15.50, 0.0, 16.50, 2.20))
    r.raised(15.58, 0.14, 16.42, 1.04, 0.04, sunk=True)
    r.raised(15.58, 1.18, 16.42, 2.06, 0.04, sunk=True)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.2)) * (0.4 + 0.6 * r.noise(1.4, 0.8)), "#3c2a1f", 0.48)

    p["side"] = r = ot.block(s, "store side brick", SZ, SH + 0.5, px=24)
    brick_course(r, 0.0, SH + 0.5)
    r.fill(MORTAR, r.box(0, 0, SZ, 0.50))
    r.fill(CORNICE, r.box(0, SH + 0.32, SZ, SH + 0.50))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.2)) * (0.4 + 0.6 * r.noise(1.4, 0.8)), "#3c2a1f", 0.48)

    p["false_back"] = r = ot.block(s, "false front rear", SX, FRONT_H - SH, px=18)
    r.fill("#cfc6b2")
    for yk in np.arange(0.22, FRONT_H - SH, 0.22):
        r.shade(r.box(0, yk - 0.02, SX, yk), "#7c7362", 0.35)

    p["awning"] = r = ot.block(s, "green awning", 6.0, 2.2, px=28)
    r.fill(TRIM)
    r.mottle(1.2, 0.8, 0.08)
    for sx in np.arange(0.0, 6.0, 0.60):
        r.light(r.box(sx, 0, sx + 0.28, 2.2), "#4c8554", 0.20)
    r.fill(LETTER, r.box(0, 0, 6.0, 0.24))

    p["produce"] = r = ot.block(s, "produce crates top", 3.6, 1.0, px=42)
    paint_produce_top(r)

    p["crate_side"] = r = ot.block(s, "wooden crate stand", 3.6, 0.9, px=36)
    r.fill(WOOD)
    r.mottle(0.8, 0.2, 0.12)
    for sy in (0.28, 0.58):
        r.shade(r.box(0, sy, 3.6, sy + 0.03), "#3a2414", 0.55)
    for sx in (1.2, 2.4):
        r.fill("#6f4e30", r.box(sx - 0.04, 0, sx + 0.04, 0.9))

    # Interior pieces (`inside`)
    p["floor"] = r = ot.block(s, "grocer lino floor", SX - 2 * T, SZ - 2 * T, px=18)
    r.fill(FLOOR)
    r.mottle(2.2, 2.2, 0.06)
    # Brown linoleum stripes every 2.0 m (x = -7, -5, ..., +9 -> u = x - (-9.7))
    for i in range(-4, 5):
        ux = (i * 2.0 + 1.0) - (W + T)
        r.fill("#8a6a3a", r.box(ux - 0.06, 0, ux + 0.06, r.mh), 0.75)
    r.shade(r.oval((DOOR_X - (W + T)), 1.4, 1.6, 1.4, 0.9), "#6a5c48", 0.30)

    p["ceil"] = r = ot.block(s, "grocer ceiling", SX - 2 * T, SZ - 2 * T, px=10)
    r.fill(CEIL)
    r.mottle(3.0, 3.0, 0.05)
    for lx in (-6.0, 0.0, 6.0):
        ux = lx - (W + T)
        r.light(r.oval(ux, r.mh / 2, 2.4, 4.8, 0.9), "#fff2cf", 0.55)
        r.fill("#fffaf0", r.box(ux - 0.22, 1.7, ux + 0.22, r.mh - 1.7))

    p["in_back"] = r = ot.block(s, "inside back wall", SX - 2 * T, SH - 0.25, px=28)
    r.fill("#f2ece0")
    r.mottle(1.8, 1.2, 0.05)
    # Shut storeroom door at x = -6.0 -> u = -6.0 - (-9.7) = 3.7
    r.fill(DARK, r.box(3.20, 0.0, 4.20, 2.20))
    # Interior Steve's apple mark at x = -3.0 (u = 6.7, y = 3.35) & red "STEVE'S" at x = +0.6 (u = 10.3, y = 3.10)
    paint_apple_mark(r, 6.70, 3.35, 1.00)
    m_in = sg.write(r, "STEVE'S", "slab", 10.30, 3.08, 0.56, track=0.05)
    r.fill(BOARD, m_in)
    ot.foot(r, 0.22)
    ot.under(r, 0.38, 0.45)

    p["in_front"] = r = ot.block(s, "inside front wall", SX - 2 * T, SH - 0.25, px=26)
    r.fill("#f2ece0")
    r.mottle(1.8, 1.2, 0.05)
    # Seen from inside looking South ("north" face): left is East (+9.7), right is West (-9.7), so u = 9.7 - x
    for wx, ww in WIN:
        uc = (E - T) - wx
        ot.glazing(r, uc - ww / 2, SILL, uc + ww / 2, HEAD, panes=2, frame=FRAME, day=True)
    ot.foot(r, 0.22)
    ot.under(r, 0.38, 0.45)

    p["in_side"] = r = ot.block(s, "inside side wall", SZ - 2 * T, SH - 0.25, px=24)
    r.fill("#f2ece0")
    r.mottle(1.6, 1.2, 0.05)
    r.fill(TRIM, r.box(0, 0, r.mw, 0.24))
    ot.foot(r, 0.22)
    ot.under(r, 0.38, 0.45)

    p["gondola"] = r = ot.block(s, "grocery gondola", 7.0, GONDOLA_TOP + 0.16, px=34)
    paint_gondola(r, seed_off=1)
    p["gondola_b"] = r = ot.block(s, "grocery gondola short", 3.8, GONDOLA_TOP + 0.16, px=34)
    paint_gondola(r, seed_off=4)

    p["cooler"] = r = ot.block(s, "ten door cooler", 15.0, 2.10, px=32)
    paint_cooler(r)

    p["till"] = r = ot.block(s, "till counter", 3.0, 1.04, px=36)
    r.fill(WOOD)
    r.mottle(0.8, 0.3, 0.10)
    for k in range(3):
        r.raised(0.14 + k * 0.94, 0.12, 0.96 + k * 0.94, 0.88, 0.04, sunk=True)
    r.fill(BOARD, r.box(0, 0.96, 3.0, 1.04))

    p["cornice"] = ot.flat(s, "cream cornice", CORNICE, 0.08)
    p["frame"] = ot.flat(s, "cream wood frame", FRAME, 0.08)
    p["trim_f"] = ot.flat(s, "forest green trim", TRIM, 0.08)
    p["board_f"] = ot.flat(s, "grocer red top", BOARD, 0.08)
    p["shelf_f"] = ot.flat(s, "shelf end", SHELF, 0.08)
    p["cooler_s"] = ot.flat(s, "cooler white", COOLER, 0.06)
    p["roof"] = ot.flat(s, "tar roof", ROOF, 0.14)
    p["dark"] = ot.flat(s, "dark iron", DARK, 0.08)
    p["metal"] = ot.flat(s, "scale metal", METAL, 0.08)
    p["sweets"] = ot.flat(s, "sweets box", "#e0a020", 0.12)
    return p


def outside(t, p, far):
    # 1. Storefront false-front south wall (0..7.4), rear brick wall (0..4.6), east/west brick side walls (0..5.1)
    t.wall("south", S, W, E, 0.0, FRONT_H, p["front"], [] if far else FRONT_HOLES)
    t.face("north", W, E, 0.0, SH + 0.30, N, p["back"], whole=True)
    t.face("north", W, E, SH + 0.10, FRONT_H, S - T, p["false_back"], whole=True, ground=False)
    t.face("west", N, S, 0.0, SH + 0.50, W, p["side"], whole=True)
    t.face("east", N, S, 0.0, SH + 0.50, E, p["side"], whole=True)
    t.flat_up(W, E, N, S - T, SH + 0.20, p["roof"], whole=True)

    # Top false-front cornice & corner pilasters (solid=True in today's model)
    t.box((0.0, FRONT_H + 0.12, S - T / 2 + 0.10), (SX + 0.60, 0.24, T + 0.50), p["cornice"],
          sides="SNEWU" if far else "SNEWUD")
    if not far:
        for cx in (W + 0.20, E - 0.20):
            t.box((cx, FRONT_H / 2, S + 0.08), (0.45, FRONT_H, 0.25), p["cornice"], sides="SEWU")

    # 2. Red sign board across the false front (c = (0, 5.95, S + 0.08), 17.5 x 2.8 m)
    t.box((0.0, 5.95, S + 0.09), (17.50, 2.80, 0.14), p["sign"],
          sides="S" if far else "SEWUD",
          per={"E": p["trim_f"], "W": p["trim_f"], "U": p["trim_f"], "D": p["trim_f"]})

    # 3. Sloped forest-green front awning + valance (x = -9.6..+9.6, z = 7.05..9.00, y = 3.90 -> 3.30)
    ax0, ax1, az0, az1 = W + 0.40, E - 0.40, S + 0.05, S + 2.00
    sh.shape(t, p["awning"], [(ax0, 3.30, az1), (ax1, 3.30, az1), (ax1, 3.90, az0), (ax0, 3.90, az0)],
             [(0, 0.24), (6.0, 0.24), (6.0, 2.2), (0, 2.2)])
    t.face("south", ax0, ax1, 3.00, 3.30, az1, p["awning"], Y0=3.00, whole=True, ground=False)
    if not far:
        sh.shape(t, p["awning"], [(ax1, 3.24, az1), (ax0, 3.24, az1), (ax0, 3.84, az0), (ax1, 3.84, az0)],
                 [(0, 0.24), (6.0, 0.24), (6.0, 2.2), (0, 2.2)], 0.72)
        for lx in (-6.0, 0.0, 6.0):
            t.box((lx, FRONT_H + 0.20, S + 0.60), (0.32, 0.14, 0.65), p["dark"], sides="SEWUD")

    # 4. Outdoor stepped wooden produce stands under both shop windows + doorway reveals
    for wx, ww in WIN:
        n_c = int(ww // 1.2)
        sw = n_c * 1.2
        t.box((wx, 0.37, S + 0.55), (sw - 0.10, 0.74, 0.60), p["crate_side"],
              sides="SEWU", per={"U": p["produce"]})
        if not far:
            t.box((wx, 0.88, S + 0.24), (sw - 0.10, 0.32, 0.32), p["crate_side"],
                  sides="SEWU", per={"U": p["produce"]})
            t.box((wx, SILL - 0.05, S + 0.05), (ww + 0.30, 0.10, 0.30), p["frame"], sides="SEWUD")

    if not far:
        t.flat_up(DOOR_X - 1.40, DOOR_X + 1.40, S, S + 1.20, 0.03, p["cornice"], whole=True)
        dl, dr = DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2
        t.face("east", S - T, S, 0.0, DOOR_H, dl, p["frame"], whole=True)
        t.face("west", S - T, S, 0.0, DOOR_H, dr, p["frame"], whole=True)
        t.flat_up(dl, dr, S - T, S, DOOR_H, p["frame"], down=True, whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    fl, cl = 0.03, SH - 0.25
    t.flat_up(a, b, c, d, fl, p["floor"], whole=True)
    t.flat_up(DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2, d, S, fl, p["floor"], whole=True)
    t.flat_up(a, b, c, d, cl, p["ceil"], down=True, whole=True)

    # Four interior shop walls (front cut for doorway at x = +0.8)
    t.wall("north", d, a, b, fl, cl, p["in_front"], FRONT_HOLES)
    t.face("south", a, b, fl, cl, c, p["in_back"], whole=True)
    t.face("east", c, d, fl, cl, a, p["in_side"], whole=True)
    t.face("west", c, d, fl, cl, b, p["in_side"], whole=True)

    # Three long grocery aisles (x = -8, -5, -2; z = -4.6..+2.4) + short aisle (x = +6; z = -5.0..-1.2)
    gh = GONDOLA_TOP + 0.16
    for ax in AISLES:
        t.box((ax, gh / 2, -1.10), (0.94, gh, 7.00), p["gondola"], sides="SNEWU",
              per={"S": p["shelf_f"], "N": p["shelf_f"], "U": p["board_f"]})
    sx, sz0, sz1 = SHORT
    t.box((sx, gh / 2, (sz0 + sz1) / 2), (0.94, gh, sz1 - sz0), p["gondola_b"], sides="SNEWU",
          per={"S": p["shelf_f"], "N": p["shelf_f"], "U": p["board_f"]})

    # East wall shelf (c = (9.4, 1.0, -1.5), size = (0.6, 2.0, 7.0))
    t.box((E - T - 0.30, 1.02, -1.50), (0.62, 2.04, 7.00), p["gondola"], sides="SNWU",
          per={"S": p["shelf_f"], "N": p["shelf_f"], "U": p["board_f"]})

    # Ten-door refrigerated cooler along back wall (c = (-0.5, 1.05, -6.3), size = (15.0, 2.10, 0.82))
    t.box((-0.50, 1.05, c + 0.42), (15.00, 2.10, 0.84), p["cooler"], sides="SEWU",
          per={"E": p["cooler_s"], "W": p["cooler_s"], "U": p["cooler_s"]})

    # Two wooden produce tables by west window (z = 4.6, 3.2; c = (-7.0, 0.48, z), size = (3.4, 0.96, 1.0))
    for pz in (4.60, 3.20):
        t.box((-7.00, 0.48, pz), (3.40, 0.96, 1.00), p["crate_side"], sides="SNEWU",
              per={"U": p["produce"]})

    # Checkout till counter east of doorway (TILL = (5.2, 3.0), size = (3.06, 1.04, 0.86)) + register, scale, sweets, stool
    tx, tz = TILL
    t.box((tx, 0.52, tz), (3.06, 1.04, 0.86), p["till"], sides="SNEWU", per={"U": p["board_f"]})
    t.box((tx + 0.70, 1.20, tz - 0.10), (0.45, 0.32, 0.40), p["dark"], sides="SNEWU")
    t.box((tx - 0.60, 1.10, tz), (0.50, 0.12, 0.35), p["metal"], sides="SNEWU")
    t.box((tx - 1.20, 1.15, tz + 0.10), (0.35, 0.22, 0.30), p["sweets"], sides="SNEWU")
    t.box((tx + 0.30, 0.35, tz - 0.90), (0.40, 0.70, 0.40), p["metal"], sides="SNEWU")


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    name = "steves_store_painted"
    png = os.path.join(here, "data", name + "_sheet.png")

    oc.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(root, "mods", "base", "models", "steves_store.glb"))
    for o in list(bpy.data.objects):
        if o.name != "solid-colonly":
            bpy.data.objects.remove(o)
    solid = bpy.data.objects["solid-colonly"]
    solid.parent = None
    solid.location = (0.0, 0.0, 0.0)
    solid.data.materials.clear()
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)

    s = op.Sheet(ot.WIDE, 4096, ss=2, seed=7805)
    p = paint(s, {})
    ot.pack(s)
    s.save(png)

    t = ot.T(s, False)
    outside(t, p, False)
    t.inside()
    inside(t, p)
    t.k.make(name, png, part="outside")
    t.k.make("inside", png, part="inside")
    print("OC_BUILD   of which outside %d, inside %d" % (2 * t.k.inner, 2 * (len(t.k.quads) - t.k.inner)))
    bad = ot.uncovered(solid, t.k)
    print("OC_BUILD   solid with nothing drawn within 0.4 m: %d %s" % (len(bad), bad[:12]))
    op.export_painted(
        name, root,
        "Painted Steve's Food n Stuff country-town grocer (`steves_store_painted`): 20 x 14 m brick shop with 7.4 m "
        "painted board false front, red sign board with apple mark and STEVE'S / FOOD N STUFF, green awning, outdoor "
        "produce stands, open front doorway and complete walkable grocery interior (`inside`) with three aisles, short "
        "aisle, wall shelf, ten-door back cooler, produce tables and till counter. Same solid shape as steves_store.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    tf = ot.T(s, True)
    outside(tf, p, True)
    tf.k.make(name + "_far", small)
    op.export_painted(
        name + "_far", root,
        "From far off: the same picture a quarter the size, one surface. No solid shape.",
    )
    oc.reset()


if __name__ == "__main__":
    build()
