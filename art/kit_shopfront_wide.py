"""Midwest Kit: wide three-storey Main Street brick commercial building (exact 12.00 x 30.00 m),
flat blank party walls to tile wall-to-wall along Main Street.

Run with:  python3 art/build.py kit_shopfront_wide
Writes mods/base/models/kit_shopfront_wide.glb and art/data/kit_shopfront_wide.json.

A classic 1900s Midwest Main Street three-storey commercial block (exact 12.00 m wide along X
by 30.00 m deep along Z, zero projections past +-6.00 m so copies tile flush wall-to-wall):
  * Three storeys: tall ground-floor retail emporium (ceiling 4.20 m) and two upper office or
    apartment storeys (cornice 12.50 m, central parapet crest 13.15 m).
  * Warm buff-ochre brick with Indiana limestone belt courses, window sills and lintels, four
    upper window bays per floor separated by brick pilasters, bracketed `trim` cornice, blank
    storefront sign frieze, recessed central vestibule with open walk-in double entrance
    (2.00 x 2.40 m, swung-in `door` leaves inside), flanking 3.6 m display windows, and a
    street-level upstairs stair door (`door`) at the east end.
  * Rear alley face (-Z): open walk-in delivery doorway (1.60 x 2.30 m) with concrete stoop
    and upper alley windows. Both side walls blank and flat.
  * Game-painted roles: `trim` and `door` (brick, limestone, glass keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (Main Street front
faces +Z, alley faces -Z). Zero on ground at grade in the centre of the 12.00 x 30.00 m lot.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Fixed masonry / glazing / interior roles
    "brick": "#a47452",
    "brick_dark": "#80583c",
    "limestone": "#d4cdbd",
    "glass": "#23323b",
    "transom": "#c89640",
    "sign_panel": "#ebe4d6",
    "roof": "#424649",
    "concrete": "#929088",
    "floor": "#826242",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "shelf": "#6b5540",
    "iron": "#282b2e",
    "dark": "#1d1f21",
    # Game-painted roles for shopfronts
    "trim": "#2b3e4f",
    "door": "#5e2924",
}

WX, WZ = 12.00, 30.00              # EXACT 12.00 m tiling pitch along X!
W, E = -WX / 2, WX / 2             # -6.00 .. +6.00
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
T = 0.30
FLOOR_Y = 0.08
FLOOR2_Y = 4.30
FLOOR3_Y = 7.80
ROOF_Y = 11.30
PARAPET_Y = 12.50


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_wide")
    b.first = m["brick"]

    # --- Concrete foundation slab (-0.45 .. +0.08 m, strictly +-6.00) & hardwood floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # --- Blank flat side party walls (strictly flush at x = -6.00 and +6.00, zero projections!) ---
    for xx in (W + T / 2, E - T / 2):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.50) / 2, 0.0), (T, ROOF_Y + 0.50 - FLOOR_Y, WZ), m["brick_dark"], solid=True)
        b.box((xx, (ROOF_Y + 0.50 + PARAPET_Y) / 2, S - 1.60), (T, PARAPET_Y - (ROOF_Y + 0.50), 3.20), m["brick"], solid=True)
        in_x = xx + (T / 2 + 0.01 if xx < 0 else -(T / 2 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.16) / 2, 0.0), (0.02, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- Main Street ground-floor storefront (+Z = +15.00) ---
    # Shop vestibule centred at x = -0.75; upstairs stair door tucked at far east end x = +5.05
    SHOP_X = -0.75
    STAIR_X = 5.05
    # Flush edge brick piers strictly inside +-6.00 + pier dividing shopfront from stair entry
    b.box((W + 0.24, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (0.48, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    b.box((E - 0.20, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (0.40, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    b.box((4.25, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (0.42, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)

    # Recessed double-door shop vestibule (z = +13.70 .. +15.00, x = -1.80 .. +0.30)
    VES_Z = S - 1.30
    for wx, ww in ((-3.66, 3.68), (2.18, 3.70)):
        b.box((wx, FLOOR_Y + 0.36, S - 0.15), (ww, 0.72, 0.24), m["trim"], solid=True)
        b.box((wx, 1.90, S - 0.15), (ww, 2.20, 0.05), m["glass"])
        b.hit((wx, 1.90, S - 0.15), (ww, 2.20, 0.12))
        b.box((wx, 3.36, S - 0.15), (ww, 0.56, 0.05), m["transom"])
        b.hit((wx, 3.36, S - 0.15), (ww, 0.56, 0.12))
        b.box((wx, 3.04, S - 0.08), (ww + 0.08, 0.12, 0.14), m["trim"])
        # Central storefront mullion dividing each wide window
        b.box((wx, 1.90, S - 0.09), (0.09, 2.24, 0.10), m["trim"])
    # Vestibule side glass cheeks
    for vx in (-1.82, 0.32):
        b.box((vx, FLOOR_Y + 0.36, (VES_Z + S) / 2), (0.14, 0.72, 1.30), m["trim"], solid=True)
        b.box((vx, 1.90, (VES_Z + S) / 2), (0.05, 2.20, 1.24), m["glass"])
        b.hit((vx, 1.90, (VES_Z + S) / 2), (0.12, 2.20, 1.24))
    # Recessed vestibule transom & OPEN 2.00 x 2.40 m double shop doorway with swung-in `door` leaves
    b.box((SHOP_X, 3.12, VES_Z), (2.20, 1.32, 0.18), m["trim"], solid=True)
    b.box((SHOP_X, 3.36, S - 0.15), (2.14, 0.56, 0.05), m["transom"])
    for sgn in (-1, 1):
        b.box((SHOP_X + sgn * 0.96, FLOOR_Y + 1.20, VES_Z - 0.52), (0.06, 2.36, 0.92), m["door"])
    # East stair door to upper storeys (shut painted `door` + transom)
    b.box((STAIR_X, FLOOR_Y + 1.15, S - 0.16), (1.12, 2.30, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 3.08, S - 0.15), (1.12, 0.64, 0.05), m["glass"])
    b.box((STAIR_X, 2.46, S - 0.08), (1.20, 0.12, 0.14), m["trim"])
    # Storefront lintel, long blank sign frieze, and limestone belt course (strictly width = 12.00)
    b.box((0.0, 3.74, S - 0.08), (WX, 0.24, 0.26), m["trim"], solid=True)
    b.box((0.0, 4.06, S - 0.03), (WX - 0.40, 0.44, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.04, S - 0.02), (WX, 0.22, 0.26), m["limestone"])

    # --- Floors 2 & 3 Main Street facade (+Z, y = 4.30 .. 12.50, 4 paired bays & brick pilasters) ---
    bay_xs = (-4.20, -1.40, 1.40, 4.20)
    b.wall("x", S - T / 2, W, E, FLOOR3_Y, m["brick"],
           gaps=[(x, 1.55, 5.05, 7.00) for x in bay_xs], thick=T, bottom=FLOOR2_Y)
    b.wall("x", S - T / 2, W, E, PARAPET_Y, m["brick"],
           gaps=[(x, 1.55, 8.55, 10.45) for x in bay_xs], thick=T, bottom=FLOOR3_Y)
    for y0, y1 in ((5.05, 7.00), (8.55, 10.45)):
        yc, h = (y0 + y1) / 2, y1 - y0
        for ux in bay_xs:
            b.box((ux, yc, S - T / 2), (1.55, h, 0.05), m["glass"])
            b.hit((ux, yc, S - T / 2), (1.55, h, 0.12))
            b.box((ux, y0 - 0.06, S + 0.04), (1.76, 0.12, 0.14), m["limestone"])
            b.box((ux, y1 + 0.10, S + 0.03), (1.80, 0.20, 0.12), m["limestone"])
            b.box((ux, yc, S - 0.05), (0.09, h, 0.06), m["trim"])       # twin-window centre mullion
            b.box((ux, yc, S - 0.05), (1.55, 0.05, 0.05), m["trim"])
    # Subtle full-height brick pilasters rising strictly inside +-6.00 between the 4 bays
    for px in (-5.72, -2.80, 0.0, 2.80, 5.72):
        b.box((px, (FLOOR2_Y + 11.45) / 2, S + 0.04), (0.48, 11.45 - FLOOR2_Y, 0.10), m["brick"])
    # Limestone upper string course at 3rd floor & full-width bracketed `trim` cornice + central crest
    b.box((0.0, FLOOR3_Y + 0.04, S + 0.03), (WX, 0.16, 0.14), m["limestone"])
    b.box((0.0, PARAPET_Y - 0.18, S + 0.28), (WX, 0.42, 0.58), m["trim"], solid=True)
    b.box((0.0, PARAPET_Y - 0.62, S + 0.09), (WX, 0.14, 0.20), m["trim"])
    for bx in [-5.60 + 0.80 * k for k in range(15)]:
        b.box((bx, PARAPET_Y - 0.46, S + 0.16), (0.14, 0.30, 0.28), m["trim"])
    # Central stepped pediment crest crowning the parapet (x = -2.4 .. +2.4, y = 12.50 .. 13.15)
    b.box((0.0, PARAPET_Y + 0.30, S - 0.06), (4.60, 0.60, 0.38), m["brick"], solid=True)
    b.box((0.0, PARAPET_Y + 0.64, S - 0.02), (4.90, 0.14, 0.48), m["limestone"], solid=True)

    # --- Rear alley facade (-Z = -15.00): open walk-in loading door + 2 floors of alley windows ---
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(-2.20, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (2.40, 1.50, 1.25, 2.75)], thick=T, bottom=FLOOR_Y)
    b.box((2.40, 2.00, N + T / 2), (1.50, 1.50, 0.05), m["glass"])
    b.hit((2.40, 2.00, N + T / 2), (1.50, 1.50, 0.12))
    b.box((-2.20, FLOOR_Y + 2.38, N - 0.02), (1.84, 0.16, 0.12), m["limestone"])
    b.box((-2.20 + 0.72, FLOOR_Y + 1.15, N + T + 0.68), (0.06, 2.26, 1.32), m["door"])
    b.box((-2.20, FLOOR_Y / 2, N - 0.50), (2.10, FLOOR_Y, 1.00), m["concrete"], solid=True)
    # Upstairs alley windows (floors 2 and 3)
    alley_xs = (-3.60, 0.0, 3.60)
    b.wall("x", N + T / 2, W, E, FLOOR3_Y, m["brick_dark"],
           gaps=[(x, 1.15, 5.10, 6.80) for x in alley_xs], thick=T, bottom=FLOOR2_Y)
    b.wall("x", N + T / 2, W, E, ROOF_Y + 0.50, m["brick_dark"],
           gaps=[(x, 1.15, 8.60, 10.30) for x in alley_xs], thick=T, bottom=FLOOR3_Y)
    for y0, y1 in ((5.10, 6.80), (8.60, 10.30)):
        for ux in alley_xs:
            b.box((ux, (y0 + y1) / 2, N + T / 2), (1.15, y1 - y0, 0.05), m["glass"])
            b.hit((ux, (y0 + y1) / 2, N + T / 2), (1.15, y1 - y0, 0.12))
            b.box((ux, y0 - 0.05, N - 0.03), (1.32, 0.10, 0.10), m["limestone"])
            b.box((ux, y1 + 0.06, N - 0.03), (1.34, 0.12, 0.10), m["limestone"])

    # --- Floor slabs, flat roof, and walkable ground-floor retail emporium interior ---
    b.box((0.0, FLOOR2_Y - 0.14, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    # Central row of cast-iron columns down the 12 m shop floor + counters & shelving aisles
    for cz in (-4.0, 2.0, 8.0):
        b.box((0.0, (FLOOR_Y + FLOOR2_Y - 0.28) / 2, cz), (0.24, FLOOR2_Y - 0.28 - FLOOR_Y, 0.24), m["iron"], solid=True)
    b.box((3.80, FLOOR_Y + 0.48, 3.00), (0.90, 0.96, 6.40), m["counter"], solid=True)
    for sx in (-3.20, 1.50):
        b.box((sx, FLOOR_Y + 0.85, 4.50), (0.80, 1.70, 5.20), m["shelf"], solid=True)
        b.box((sx, FLOOR_Y + 0.85, -2.50), (0.80, 1.70, 5.20), m["shelf"], solid=True)
    b.wall("x", -8.00, W + T, E - T, FLOOR2_Y - 0.28, m["plaster"],
           gaps=[(-1.60, 2.20, FLOOR_Y, FLOOR_Y + 2.40)], thick=0.20, bottom=FLOOR_Y)

    notes = (
        "Midwest kit wide three-storey Main Street brick commercial building (exact 12.00 m wide "
        "along X by 30.00 m deep along Z, blank flat side party walls so copies tile wall-to-wall; "
        "cornice 12.50 m, central crest 13.15 m). Buff-ochre brick with limestone trim, recessed "
        "double-door vestibule (2.00 x 2.40 m), twin 3.7 m display windows, blank sign frieze, "
        "upstairs stair door, four paired window bays on floors 2-3, open walk-in rear alley loading "
        "door (1.60 x 2.30 m), and walkable columned retail interior. Game-painted roles: `trim`, "
        "`door`. Front faces +Z; zero on ground at lot centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_shopfront_wide", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_wide", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
