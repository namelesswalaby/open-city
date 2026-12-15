"""Midwest Kit: four-storey brick industrial warehouse bay (EXACT 20.00 x 40.00 m repeat along X),
blank flat end walls, street-level freight loading doors under a steel canopy, walkable floor.

Run with:  python3 art/build.py kit_warehouse_bay
Writes mods/base/models/kit_warehouse_bay.glb and art/data/kit_warehouse_bay.json.

One modular bay of a 1910s Midwest railroad / wholesale brick warehouse built to repeat end-to-end:
  * Footprint: EXACT 20.00 m along X (-10.00 .. +10.00, zero projections past +-10.00) by
    40.00 m along Z (-20.00 .. +20.00). Both end walls (-X and +X) are completely blank and flat
    with flush half-pilasters so copies tile wall-to-wall into long freight blocks.
  * Four storeys of warm buff-brown warehouse brick (roof 16.00 m, limestone-coped brick parapet
    17.00 m) with concrete lintels/sills, steel-sash industrial windows on floors 2-4, and a
    continuous tie-rod steel loading canopy along both +Z and -Z (exact 20.00 m wide).
  * Street level (+Z): two wide open walk-in/drive-in loading bays (3.20 x 3.20 m at x = -6.60
    and 0.00) with yellow pier guards and stowed overhead shutters, plus a closed roll-up bay
    (+6.60) and open personnel entry; rear alley/rail side (-Z) mirrors with an open center bay.
  * Walkable concrete warehouse floor with heavy-timber posts and stacked wooden freight crates
    clear of the central through-lane.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9d6d4e",
    "brick_dark": "#7a533a",
    "brick_trim": "#b37e5b",
    "concrete": "#929088",
    "limestone": "#cfc7b7",
    "floor": "#7a7870",
    "steel": "#353d42",
    "steel_dark": "#252a2e",
    "shutter": "#6c7378",
    "glass": "#23343e",
    "hazard": "#d4a42c",
    "timber": "#6e4e31",
    "crate": "#a37b4b",
    "crate_dark": "#805e36",
    "door": "#3b4744",
    "roof": "#3d4145",
    "dark": "#1b1d1f",
}

WX, WZ = 20.00, 40.00              # EXACT 20.00 m tiling pitch along X!
W, E = -WX / 2, WX / 2             # -10.00 .. +10.00
N, S = -WZ / 2, WZ / 2             # -20.00 .. +20.00
T = 0.44

FLOOR_Y = 0.08
FLOOR_YS = (0.08, 4.60, 8.40, 12.20, 16.00)   # 4 storeys -> roof at 16.00 m
PARAPET_Y = 17.00


def _wh_win(b, m, x, z_face, sgn, y0, y1, w=2.90):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2)), (w, h, 0.06), m["glass"])
    b.box((x, y0 - 0.08, z_face + sgn * 0.06), (w + 0.24, 0.16, 0.18), m["limestone"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.05), (w + 0.28, 0.20, 0.14), m["steel"])
    for mx in (-w * 0.25, 0.0, w * 0.25):
        b.box((x + mx, yc, z_face - sgn * 0.06), (0.06, h, 0.06), m["steel"])
    for frac in (0.33, 0.67):
        b.box((x, y0 + h * frac, z_face - sgn * 0.06), (w, 0.06, 0.06), m["steel"])


def _loading_canopy(b, m, z_face, sgn):
    """Exact 20.00 m wide cantilevered steel loading canopy along +Z or -Z (strictly +-10.00 along X)."""
    depth = 1.60
    zm = z_face + sgn * (depth / 2)
    b.box((0.0, 3.88, zm), (WX, 0.16, depth), m["steel_dark"], solid=True)
    b.box((0.0, 3.92, z_face + sgn * depth), (WX, 0.24, 0.12), m["steel"])
    for tx in (-7.50, -2.50, 2.50, 7.50):
        b.beam((tx, 4.95, z_face), (tx, 3.96, z_face + sgn * (depth - 0.15)), 0.07, 0.07, m["steel"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role == "glass" else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_warehouse_bay")
    b.first = m["brick"]

    # --- Concrete Foundation Slab (-0.45 .. +0.08 m, STRICTLY 20.00 m wide) & Warehouse Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, 0.0), (WX - 2 * T, 0.028, WZ - 2 * T), m["floor"])

    # --- Completely Blank Flat End Party Walls (-X = -10.00 & +X = +10.00, ZERO projections!) ---
    for xx in (W + T / 2, E - T / 2):
        b.box((xx, (FLOOR_Y + PARAPET_Y) / 2, 0.0), (T, PARAPET_Y - FLOOR_Y, WZ), m["brick_dark"], solid=True)

    # --- Ground Floor Street Front (+Z = +20.00): 2 Open Loading Bays (-6.6, 0.0) + 1 Closed Bay (+6.6) ---
    b.wall("x", S - T / 2, W, E, FLOOR_YS[1], m["brick"],
           gaps=[(-6.60, 3.20, FLOOR_Y, FLOOR_Y + 3.20),
                 (0.00, 3.20, FLOOR_Y, FLOOR_Y + 3.20),
                 (6.60, 3.20, FLOOR_Y, FLOOR_Y + 3.20)],
           thick=T, bottom=FLOOR_Y)
    for bx in (-6.60, 0.00, 6.60):
        b.box((bx, FLOOR_Y + 3.34, S + 0.05), (3.56, 0.28, 0.18), m["steel"])
        for ds in (-1.68, 1.68):
            b.box((bx + ds, 0.65, S + 0.08), (0.18, 1.15, 0.20), m["hazard"])
    # Stowed overhead steel shutters inside the 2 open bays; closed ribbed shutter in bay +6.60
    for bx in (-6.60, 0.00):
        b.box((bx, 3.65, S - 1.90), (3.10, 0.12, 2.80), m["shutter"])
    b.box((6.60, FLOOR_Y + 1.60, S - 0.18), (3.20, 3.20, 0.12), m["shutter"], solid=True)
    for ry in (0.75, 1.40, 2.05, 2.70):
        b.box((6.60, ry, S - 0.11), (3.20, 0.05, 0.05), m["steel_dark"])
    _loading_canopy(b, m, S, 1)

    # --- Ground Floor Rear Alley/Rail Side (-Z = -20.00): Open Center Loading Bay + 2 Closed Bays ---
    b.wall("x", N + T / 2, W, E, FLOOR_YS[1], m["brick"],
           gaps=[(-6.60, 3.20, FLOOR_Y, FLOOR_Y + 3.20),
                 (0.00, 3.20, FLOOR_Y, FLOOR_Y + 3.20),
                 (6.60, 3.20, FLOOR_Y, FLOOR_Y + 3.20)],
           thick=T, bottom=FLOOR_Y)
    for bx in (-6.60, 0.00, 6.60):
        b.box((bx, FLOOR_Y + 3.34, N - 0.05), (3.56, 0.28, 0.18), m["steel"])
        for ds in (-1.68, 1.68):
            b.box((bx + ds, 0.65, N - 0.08), (0.18, 1.15, 0.20), m["hazard"])
    b.box((0.00, 3.65, N + 1.90), (3.10, 0.12, 2.80), m["shutter"])
    for bx in (-6.60, 6.60):
        b.box((bx, FLOOR_Y + 1.60, N + 0.18), (3.20, 3.20, 0.12), m["shutter"], solid=True)
        for ry in (0.75, 1.40, 2.05, 2.70):
            b.box((bx, ry, N + 0.11), (3.20, 0.05, 0.05), m["steel_dark"])
    _loading_canopy(b, m, N, -1)

    # --- Upper Three Warehouse Storeys (Floors 2, 3, 4, y = 4.60 .. 16.00 m) + Parapet & Flat Roof ---
    # Closed upper masonry mass capped cleanly at ROOF_Y = 16.00 m so dark roof shows inside parapets!
    b.box((0.0, (FLOOR_YS[1] + FLOOR_YS[4]) / 2, 0.0), (WX - 2 * T, FLOOR_YS[4] - FLOOR_YS[1], WZ - 0.56), m["brick"], solid=True)
    bay_xs = (-7.50, -2.50, 2.50, 7.50)
    for sgn, zf in ((-1, N), (1, S)):
        for k in (1, 2, 3):
            y_bot = FLOOR_YS[k]
            y_top = PARAPET_Y if k == 3 else FLOOR_YS[k + 1]
            wy0 = y_bot + 0.80
            wy1 = y_bot + 2.95
            b.wall("x", zf - sgn * (T / 2), W, E, y_top, m["brick"],
                   gaps=[(x, 2.90, wy0, wy1) for x in bay_xs], thick=T, bottom=y_bot, solid=False)
            for ux in bay_xs:
                _wh_win(b, m, ux, zf, sgn, wy0, wy1)
        # Flush half-pilasters at +-10.00 + full pilasters at -5, 0, +5 starting above floor-2 belt course!
        for px, pw in ((W + 0.24, 0.48), (-5.00, 0.90), (0.0, 0.90), (5.00, 0.90), (E - 0.24, 0.48)):
            b.box((px, (FLOOR_YS[1] + PARAPET_Y - 0.55) / 2, zf + sgn * 0.08),
                  (pw, PARAPET_Y - 0.55 - FLOOR_YS[1], 0.18), m["brick_trim"])
        # Continuous concrete belt course at floor 2 & corbelled parapet cornice + coping (EXACT 20.00 m!)
        b.box((0.0, FLOOR_YS[1], zf + sgn * 0.08), (WX, 0.24, 0.22), m["limestone"])
        b.box((0.0, PARAPET_Y - 0.36, zf + sgn * 0.14), (WX, 0.26, 0.32), m["brick_trim"])
        b.box((0.0, PARAPET_Y + 0.08, zf + sgn * 0.02), (WX, 0.16, 0.52), m["limestone"])

    # Flat Built-Up Dark Roof tucked inside masonry parapets (strictly within +-10.00!)
    b.box((0.0, FLOOR_YS[4] + 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)

    # --- Walkable Ground-Floor Warehouse Interior: Heavy Timber Posts & Stacked Freight Crates ---
    b.box((0.0, FLOOR_YS[1] - 0.18, 0.0), (WX - 2 * T, 0.36, WZ - 2 * T), m["timber"], solid=True)
    for cx in (-4.20, 4.20):
        for cz in (-13.0, -6.5, 0.0, 6.5, 13.0):
            b.box((cx, (FLOOR_Y + FLOOR_YS[1] - 0.36) / 2, cz), (0.34, FLOOR_YS[1] - 0.36 - FLOOR_Y, 0.34), m["timber"], solid=True)
        b.box((cx, FLOOR_YS[1] - 0.50, 0.0), (0.36, 0.34, WZ - 2 * T), m["timber"])
    # Wooden shipping crates tucked cleanly in the east storage bay (x = +6.80, leaving open lanes clear!)
    for cz in (-9.5, -3.5, 2.5, 8.5):
        b.box((7.20, FLOOR_Y + 0.65, cz), (2.20, 1.30, 2.20), m["crate"], solid=True)
        b.box((7.10, FLOOR_Y + 1.80, cz + 0.10), (1.60, 1.00, 1.60), m["crate_dark"], solid=True)

    notes = (
        "Midwest kit four-storey brick industrial warehouse bay (EXACT 20.00 m repeat width along X "
        "by 40.00 m deep along Z; roof 16.00 m, limestone-coped parapet 17.00 m). Both end walls "
        "(-X, +X) completely blank and flat with flush half-pilasters so copies tile wall-to-wall. "
        "Street level (+Z) features two open 3.20 x 3.20 m freight loading bays with stowed shutters "
        "and yellow bumper guards plus one closed roll-up bay under a continuous 20.00 m steel "
        "loading canopy; rear (-Z) mirrors with an open center bay. Walkable concrete warehouse floor "
        "with heavy-timber posts and stacked shipping crates. Zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_warehouse_bay", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_warehouse_bay", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0, 8.5, 0.0)))


if __name__ == "__main__":
    build()
