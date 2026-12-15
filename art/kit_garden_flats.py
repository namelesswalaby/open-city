"""Midwest Kit: three-storey brick walk-up garden apartment block (72.00 x 14.00 m),
with a walk-in stair entrance every 18.00 m, Colonial-Revival door hoods, and hipped roof.

Run with:  python3 art/build.py kit_garden_flats
Writes mods/base/models/kit_garden_flats.glb and art/data/kit_garden_flats.json.

A classic 1940s Midwest brick walk-up garden apartment block:
  * Footprint: 72.00 m wide along X (-36.00 .. +36.00) by 14.00 m deep along Z (-7.00 .. +7.00),
    with a 72.00 x 12.00 m three-storey brick building flanked by 1.00 m front and rear stoops.
  * Four walk-up stair entries spaced at EXACT 18.00 m intervals (x = -27.00, -9.00, +9.00, +27.00),
    each with 3 walkable concrete steps, a Colonial-Revival white `trim` pediment hood, an open
    walk-in front doorway (1.25 x 2.25 m, swung-in `door` leaf), stacked stairwell windows above,
    and a matching open rear courtyard stair doorway (-Z).
  * Three storeys of warm domestic red brick on a limestone foundation plinth, white `trim`
    cornice and window sashes, dark-green shutters, limestone sills, and a hipped dark-slate roof
    (eaves 9.54 m, ridge 12.10 m) with brick chimneys.
  * Four walkable straight-through ground-floor terrazzo stair halls furnished with brass
    mailbox banks, apartment doors, and interior stairs ascending toward the upper flats.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front stoops face +Z).
Zero on ground at the centre of the 72.00 x 14.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#964a38",
    "brick_dark": "#733628",
    "limestone": "#cfc7b7",
    "limestone_light": "#e0dacc",
    "concrete": "#929088",
    "trim": "#efe9dc",
    "shutter": "#2a4538",
    "door": "#4d2720",
    "glass": "#23343e",
    "roof": "#3a4046",
    "terrazzo": "#dad4c7",
    "plaster": "#ede8dc",
    "oak": "#6e4b2e",
    "brass": "#c8a045",
    "dark": "#1b1d1f",
}

WX, WZ = 72.00, 14.00
W, E = -WX / 2, WX / 2             # -36.00 .. +36.00
BN, BS = -6.00, 6.00               # 12.00 m masonry depth (+ 1.00 m front & rear stoops = 14.00 m!)
T = 0.34

FLOOR_Y = 0.54                     # 3 risers x 0.18 m
FLOOR_YS = (0.54, 3.54, 6.54, 9.54)   # 3 residential storeys -> eave 9.54 m
RIDGE_Y = 12.10
STAIR_XS = (-27.00, -9.00, 9.00, 27.00)  # EXACT 18.00 m stair door spacing!


def _apt_win_x(b, m, x, z_face, sgn, y0, y1, w=1.25, shutters=True):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face + sgn * 0.03), (w, h, 0.07), m["glass"])
    b.box((x, y0 - 0.06, z_face + sgn * 0.07), (w + 0.20, 0.12, 0.15), m["limestone_light"])
    b.box((x, y1 + 0.07, z_face + sgn * 0.05), (w + 0.22, 0.14, 0.12), m["limestone"])
    b.box((x, yc, z_face + sgn * 0.06), (w, 0.05, 0.04), m["trim"])
    b.box((x, yc, z_face + sgn * 0.06), (0.05, h, 0.04), m["trim"])
    if shutters:
        for ds in (-1, 1):
            b.box((x + ds * (w / 2 + 0.22), yc, z_face + sgn * 0.04), (0.38, h, 0.06), m["shutter"])


def _apt_win_z(b, m, z, x_face, sgn, y0, y1, w=1.20):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face + sgn * 0.03, yc, z), (0.07, h, w), m["glass"])
    b.box((x_face + sgn * 0.07, y0 - 0.06, z), (0.15, 0.12, w + 0.20), m["limestone_light"])
    b.box((x_face + sgn * 0.05, y1 + 0.07, z), (0.12, 0.14, w + 0.22), m["limestone"])
    b.box((x_face + sgn * 0.06, yc, z), (0.04, 0.05, w), m["trim"])
    b.box((x_face + sgn * 0.06, yc, z), (0.04, h, 0.05), m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "brass", "terrazzo") else 0.88)
         for role, c in COLOURS.items()}
    b = Build("kit_garden_flats")
    b.first = m["brick"]

    # --- Raised Limestone Plinth Foundation (-0.45 .. +0.54 m) ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, BS - BN), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, 0.0), (WX + 0.16, 0.10, BS - BN + 0.16), m["limestone_light"])

    # --- Ground-Floor Structure: 4 Walkable Straight-Through Stair Halls (every 18 m!) + 5 Apt Blocks ---
    # 5 solid ground-floor apartment blocks flanking the 4 open stair halls (each hall 3.40 m wide!)
    hall_half = 1.70
    block_spans = [
        (W, STAIR_XS[0] - hall_half),
        (STAIR_XS[0] + hall_half, STAIR_XS[1] - hall_half),
        (STAIR_XS[1] + hall_half, STAIR_XS[2] - hall_half),
        (STAIR_XS[2] + hall_half, STAIR_XS[3] - hall_half),
        (STAIR_XS[3] + hall_half, E),
    ]
    for x0, x1 in block_spans:
        xm, ww = (x0 + x1) / 2, x1 - x0
        b.box((xm, (FLOOR_Y + FLOOR_YS[1]) / 2, 0.0), (ww, FLOOR_YS[1] - FLOOR_Y, BS - BN), m["brick"], solid=True)

    # Open stair hall front (+Z) & rear (-Z) walls, stoops, Colonial pediment hoods & interiors!
    for sx in STAIR_XS:
        # Walkable terrazzo stair-hall floor & ceiling
        b.box((sx, FLOOR_Y + 0.015, 0.0), (hall_half * 2, 0.03, BS - BN - 2 * T), m["terrazzo"])
        b.box((sx, FLOOR_YS[1] - 0.14, 0.0), (hall_half * 2, 0.28, BS - BN - 2 * T), m["plaster"], solid=True)
        # Front (+Z) & Rear (-Z) open stair doorways (1.25 x 2.25 m)
        for sgn, zf in ((-1, BN), (1, BS)):
            b.wall("x", zf - sgn * (T / 2), sx - hall_half, sx + hall_half, FLOOR_YS[1], m["brick"],
                   gaps=[(sx, 1.25, FLOOR_Y, FLOOR_Y + 2.25)], thick=T, bottom=FLOOR_Y)
            # Swung-in painted stair `door` leaf folded flat inside hall
            b.box((sx + 0.56, FLOOR_Y + 1.11, zf - sgn * (T + 0.54)), (0.06, 2.20, 1.04), m["door"])
            # 3 walkable concrete stoop steps (depth 0.96 m -> exact +-7.00 m overall!)
            b.box((sx, (FLOOR_Y - 0.45) / 2, zf + sgn * 0.22), (2.20, FLOOR_Y + 0.45, 0.44), m["concrete"], solid=True)
            for k in range(3):
                st = FLOOR_Y - k * 0.18
                b.box((sx, st / 2, zf + sgn * (0.44 + k * 0.20 + 0.10)), (1.90, st, 0.20), m["concrete"], solid=True)
            # Colonial-Revival white `trim` pilasters & triangular pediment hood over each stair door!
            for dx in (-0.82, 0.82):
                b.box((sx + dx, FLOOR_Y + 1.25, zf + sgn * 0.07), (0.20, 2.50, 0.16), m["trim"])
            b.box((sx, FLOOR_Y + 2.58, zf + sgn * 0.36), (2.16, 0.20, 0.72), m["trim"])
            if sgn == 1:
                b.gable((sx, FLOOR_Y + 2.68, zf + 0.36), (2.20, 0.76), 0.58, m["roof"], ridge="z", ends=m["trim"])
        # Interior hall details: apartment doors on west/east hall walls, brass mailbox bank & flight hint
        for sgn_x in (-1, 1):
            b.box((sx + sgn_x * (hall_half - 0.05), FLOOR_Y + 1.08, 1.80), (0.08, 2.16, 0.96), m["door"])
        b.box((sx - hall_half + 0.10, FLOOR_Y + 1.35, 3.80), (0.14, 0.72, 1.10), m["brass"])
        # Interior wooden stair flight rising along east wall of stair hall toward closed 2nd floor
        for k in range(8):
            b.box((sx + 0.95, FLOOR_Y + (k + 1) * 0.20, -1.20 - k * 0.26), (1.10, 0.18, 0.26), m["oak"], solid=True)

    # --- Floors 2 & 3 Continuous Plain-Brick Upper Mass (y = 3.54 .. 9.54 m) ---
    b.box((0.0, (FLOOR_YS[1] + FLOOR_YS[3]) / 2, 0.0), (WX, FLOOR_YS[3] - FLOOR_YS[1], BS - BN), m["brick"], solid=True)

    # --- Rhythmic Apartment Windows & Stacked Stairwell Windows on ALL 3 Storeys! ---
    # Per 18.0 m unit centered on each stair sx: 2 apt windows left (-6.4, -3.6) and 2 right (+3.6, +6.4)
    apt_xs = []
    for sx in STAIR_XS:
        for dx in (-6.40, -3.60, 3.60, 6.40):
            apt_xs.append(sx + dx)
    for fi in range(3):
        wy0 = FLOOR_YS[fi] + 0.88
        wy1 = FLOOR_YS[fi] + 2.38
        for ux in apt_xs:
            _apt_win_x(b, m, ux, BS, 1, wy0, wy1, shutters=True)
            _apt_win_x(b, m, ux, BN, -1, wy0, wy1, shutters=False)
        if fi > 0:
            # Stacked tall stairwell windows above each of the 4 stair entries!
            for sx in STAIR_XS:
                _apt_win_x(b, m, sx, BS, 1, wy0 - 0.15, wy1 + 0.10, w=1.05, shutters=False)
                _apt_win_x(b, m, sx, BN, -1, wy0 - 0.15, wy1 + 0.10, w=1.05, shutters=False)
        # End-wall apartment windows (-36.0 & +36.0)
        for sgn, xf in ((-1, W), (1, E)):
            for uz in (-3.20, 3.20):
                _apt_win_z(b, m, uz, xf, sgn, wy0, wy1)

    # --- Classic White `trim` Eave Cornice, Hipped Dark-Slate Roof & Brick Chimneys ---
    b.box((0.0, FLOOR_YS[3] - 0.14, 0.0), (WX + 0.64, 0.30, BS - BN + 0.64), m["trim"], solid=True)
    b.seen.prism((0.0, 0.0, FLOOR_YS[3], WX + 0.84, BS - BN + 0.84),
                 (0.0, 0.0, RIDGE_Y, WX - 10.0, 0.24), m["roof"])
    b.solid.prism((0.0, 0.0, FLOOR_YS[3], WX + 0.84, BS - BN + 0.84),
                  (0.0, 0.0, RIDGE_Y, WX - 10.0, 0.24), b.first)
    # Four symmetrical brick chimneys rising along the roof ridge
    for cx in (-27.0, -9.0, 9.0, 27.0):
        b.box((cx, 11.40, -1.80), (1.05, 3.40, 1.05), m["brick_dark"], solid=True)
        b.box((cx, 13.18, -1.80), (1.26, 0.18, 1.26), m["limestone_light"])

    notes = (
        "Midwest kit three-storey red-brick walk-up garden apartment block (72.00 x 14.00 m overall "
        "footprint including front and rear stoops; eaves 9.54 m, hipped roof ridge 12.10 m). Four "
        "walk-up stair entries spaced at exact 18.00 m intervals (x = -27, -9, +9, +27 m) with 3-step "
        "stoops, Colonial-Revival white `trim` pediment hoods, open walk-in front and rear doors "
        "(1.25 x 2.25 m, swung-in `door` leaves), stacked stairwell windows, shuttered apartment "
        "windows, and four walkable straight-through terrazzo stair halls with mailbox banks and "
        "interior stairs. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_garden_flats", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_garden_flats", record["size_m"], shots=(("front", 26, 18), ("back", 206, 18)), middle=bl((0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
