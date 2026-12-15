"""Midwest Kit: single-storey neighbourhood grocery store (34.00 x 30.00 m), glass storefront
under a blank sign band, flat roof, rear delivery door, and walkable checkout & grocery aisles.

Run with:  python3 art/build.py kit_grocery
Writes mods/base/models/kit_grocery.glb and art/data/kit_grocery.json.

A classic Midwest neighbourhood supermarket:
  * Footprint: 34.00 m wide along X (-17.00 .. +17.00) by 30.00 m deep along Z (-15.00 .. +15.00)
    including a 2.00 m covered front sidewalk canopy along +Z.
  * One tall commercial storey (sales ceiling 4.60 m, flat dark roof 4.80 m with rooftop HVAC
    units, front parapet rising to 6.55 m) in warm tan-buff brick and painted block.
  * Full-width aluminum-mullioned plate-glass storefront (+Z) beneath a bold BLANK cream sign
    band (`sign_panel`, 28.0 x 1.35 m) accented in hunter-green and warm amber stripes, with two
    wide open walk-in entrance doorways (2.60 x 2.50 m at x = -8.50 and +8.50).
  * Rear alley wall (-Z): open walk-in delivery door (2.20 x 2.50 m, swung-in steel `door` leaf)
    plus a closed roll-up truck dock bay with concrete dock apron and rubber bumpers.
  * Walkable tiled interior: 4 checkout counters, 5 parallel stocked grocery shelving aisles with
    4.2 m clear walkways, front produce display bins, rear refrigerated cooler wall, and open
    back-room passage to the rear delivery door.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (glass front faces +Z).
Zero on ground at the centre of the 34.00 x 30.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b08963",
    "brick_dark": "#8a6849",
    "block": "#c9c3b6",
    "green": "#245940",
    "amber": "#cf8b2c",
    "sign_panel": "#f4efe2",
    "glass": "#233540",
    "aluminum": "#b2b8bd",
    "concrete": "#95938b",
    "tile": "#e3dfd4",
    "tile_stripe": "#c8c2b3",
    "roof": "#3f4347",
    "plaster": "#efeae0",
    "shelf": "#d4cfc4",
    "stock_red": "#a33c32",
    "stock_blue": "#365c7d",
    "stock_gold": "#c99636",
    "stock_green": "#3f7848",
    "cooler": "#d8e2e6",
    "checkout": "#3b454a",
    "door": "#3d464b",
    "hvac": "#858d91",
    "dark": "#1b1d1f",
}

WX, WZ = 34.00, 30.00
W, E = -WX / 2, WX / 2             # -17.00 .. +17.00
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
FRONT_Z = 13.00                    # Storefront wall recessed 2.00 m under front canopy (z = +13..+15)
T = 0.34

FLOOR_Y = 0.08
CEIL_Y = 4.65
ROOF_Y = 4.85
PARAPET_Y = 5.55
SIGN_TOP_Y = 6.55


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "tile", "cooler")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_grocery")
    b.first = m["brick"]

    # --- Concrete Foundation Slab (-0.45 .. +0.08 m) & Bright Supermarket Tile Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["tile"])
    # Subtle floor aisle accent stripes along main front & rear cross-aisles
    b.box((0.0, FLOOR_Y + 0.022, 6.80), (WX - 1.60, 0.014, 0.60), m["tile_stripe"])
    b.box((0.0, FLOOR_Y + 0.022, -7.80), (WX - 1.60, 0.014, 0.60), m["tile_stripe"])

    # --- Exterior Side Walls (-X = -17.00 & +X = +17.00) & Rear Wall (-Z = -15.00) ---
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf - sgn * (T / 2), (FLOOR_Y + PARAPET_Y) / 2, (N + FRONT_Z) / 2),
              (T, PARAPET_Y - FLOOR_Y, FRONT_Z - N), m["block"], solid=True)
        # Brick wainscot band along lower side walls + aluminum roof coping
        b.box((xf + sgn * 0.02, 0.72, (N + FRONT_Z) / 2), (0.08, 1.28, FRONT_Z - N), m["brick"])
        b.box((xf - sgn * (T / 2), PARAPET_Y + 0.07, (N + FRONT_Z) / 2), (T + 0.14, 0.14, FRONT_Z - N + 0.14), m["aluminum"])

    # Rear Alley Delivery Wall (-Z = -15.00): OPEN 2.20 x 2.50 m delivery door (-8.0) + closed roll-up dock (+7.5)
    b.wall("x", N + T / 2, W, E, PARAPET_Y, m["block"],
           gaps=[(-8.00, 2.20, FLOOR_Y, FLOOR_Y + 2.50)], thick=T, bottom=FLOOR_Y)
    b.box((0.0, PARAPET_Y + 0.07, N + T / 2), (WX + 0.14, 0.14, T + 0.14), m["aluminum"])
    # Open rear delivery doorway steel lintel, hood & swung-in `door` leaves
    b.box((-8.00, FLOOR_Y + 2.66, N - 0.50), (2.80, 0.16, 1.00), m["door"])
    for ds in (-1, 1):
        b.box((-8.00 + ds * 1.04, FLOOR_Y + 1.22, N + T + 0.52), (0.06, 2.44, 0.98), m["door"])
    # Closed overhead truck loading dock bay (+7.50) with concrete dock bumper bollards
    b.box((7.50, 2.20, N - 0.02), (3.20, 3.10, 0.14), m["hvac"], solid=True)
    for ry in (1.20, 1.85, 2.50, 3.15):
        b.box((7.50, ry, N - 0.08), (3.20, 0.05, 0.05), m["dark"])
    for bx in (5.75, 9.25):
        b.box((bx, 0.65, N - 0.16), (0.24, 1.15, 0.24), m["amber"], solid=True)

    # --- Full-Width Glass Storefront (+Z = +13.00) & Cantilevered Covered Front Canopy (+13..+15) ---
    # Two wide open walk-in entrances at x = -8.50 (IN) and x = +8.50 (OUT), each 2.60 x 2.50 m!
    # Low warm-tan brick bulkhead knee walls between openings & flush end piers
    b.box((W + 0.60, (FLOOR_Y + 3.60) / 2, FRONT_Z - T / 2), (1.20, 3.60 - FLOOR_Y, T), m["brick"], solid=True)
    b.box((E - 0.60, (FLOOR_Y + 3.60) / 2, FRONT_Z - T / 2), (1.20, 3.60 - FLOOR_Y, T), m["brick"], solid=True)
    win_spans = [(-15.80, -9.80), (-7.20, 7.20), (9.80, 15.80)]
    for x0, x1 in win_spans:
        xm, ww = (x0 + x1) / 2, x1 - x0
        b.box((xm, FLOOR_Y + 0.38, FRONT_Z - 0.14), (ww, 0.76, 0.24), m["brick"], solid=True)
        b.box((xm, 2.15, FRONT_Z - 0.14), (ww, 2.62, 0.06), m["glass"])
        b.hit((xm, 2.15, FRONT_Z - 0.14), (ww, 2.62, 0.14))
        b.box((xm, 0.85, FRONT_Z - 0.08), (ww, 0.09, 0.14), m["aluminum"])
        b.box((xm, 3.44, FRONT_Z - 0.08), (ww, 0.10, 0.14), m["aluminum"])
        # Rhythmic vertical aluminum storefront mullions every ~2.4 m
        n_m = max(2, int(ww / 2.4))
        for k in range(n_m + 1):
            mx = x0 + ww * k / n_m
            b.box((mx, 2.15, FRONT_Z - 0.08), (0.08, 2.64, 0.12), m["aluminum"])
    # Open doorway aluminum headers & transom glass above both 2.60 x 2.50 m open entries
    for dx in (-8.50, 8.50):
        b.box((dx, FLOOR_Y + 2.58, FRONT_Z - 0.08), (2.68, 0.14, 0.16), m["aluminum"], solid=True)
        b.box((dx, 3.04, FRONT_Z - 0.14), (2.60, 0.78, 0.06), m["glass"])
        b.hit((dx, 3.04, FRONT_Z - 0.14), (2.60, 0.78, 0.14))
        # Open sliding/swung-in storefront `door` panels parked cleanly beside each threshold
        for ds in (-1, 1):
            b.box((dx + ds * 1.24, FLOOR_Y + 1.24, FRONT_Z - 0.58), (0.06, 2.44, 0.96), m["door"])

    # Cantilevered Front Walkway Canopy (z = +13.00 .. +15.00, y = 3.55 .. 3.92 m) & Support Columns
    b.box((0.0, 3.74, (FRONT_Z + S) / 2), (WX, 0.36, S - FRONT_Z), m["green"], solid=True)
    b.box((0.0, 3.60, S + 0.02), (WX + 0.08, 0.10, 0.08), m["amber"])
    for cx in (-16.60, -11.40, -5.60, 0.0, 5.60, 11.40, 16.60):
        b.box((cx, (FLOOR_Y + 3.56) / 2, S - 0.24), (0.22, 3.56 - FLOOR_Y, 0.22), m["brick"], solid=True)

    # Tall Front Parapet & Prominent BLANK Cream Sign Band (`sign_panel`, y = 4.45 .. 5.95 m!)
    b.box((0.0, (3.92 + SIGN_TOP_Y) / 2, FRONT_Z - T / 2), (WX, SIGN_TOP_Y - 3.92, T), m["brick"], solid=True)
    b.box((0.0, 4.18, FRONT_Z + 0.06), (WX + 0.10, 0.28, 0.14), m["green"])
    b.box((0.0, 6.22, FRONT_Z + 0.06), (WX + 0.10, 0.28, 0.14), m["green"])
    b.box((0.0, 6.02, FRONT_Z + 0.07), (WX + 0.08, 0.12, 0.12), m["amber"])
    b.box((0.0, 5.18, FRONT_Z + 0.06), (29.20, 1.44, 0.12), m["sign_panel"])     # BLANK grocery sign band!
    b.box((0.0, SIGN_TOP_Y + 0.08, FRONT_Z - T / 2), (WX + 0.18, 0.16, T + 0.18), m["aluminum"])

    # --- Flat Built-Up Roof, Interior Ceiling & Rooftop HVAC Units ---
    b.box((0.0, CEIL_Y, (N + FRONT_Z) / 2), (WX - 2 * T, 0.22, FRONT_Z - N - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, (N + FRONT_Z) / 2), (WX - 2 * T, 0.24, FRONT_Z - N - 2 * T), m["roof"], solid=True)
    for hx, hz in ((-9.50, -3.50), (0.0, -5.50), (9.50, -3.50)):
        b.box((hx, ROOF_Y + 0.62, hz), (2.60, 1.05, 2.20), m["hvac"], solid=True)
        b.box((hx, ROOF_Y + 1.18, hz), (1.90, 0.10, 1.50), m["dark"])

    # --- Walkable Grocery Interior: Checkouts, 5 Stocked Aisles, Produce & Rear Refrigerated Coolers ---
    # 4 front checkout lanes (z = +9.40, generous gaps between them for walking!)
    for cx in (-11.0, -3.80, 3.80, 11.0):
        b.box((cx, FLOOR_Y + 0.48, 9.40), (1.05, 0.96, 3.20), m["checkout"], solid=True)
        b.box((cx, FLOOR_Y + 0.99, 9.40), (0.68, 0.06, 2.80), m["dark"])
        b.box((cx + 0.22, FLOOR_Y + 1.16, 10.30), (0.42, 0.36, 0.40), m["aluminum"])
    # 5 long double-sided grocery gondola shelf aisles (x = -11.0, -5.5, 0.0, +5.5, +11.0 -> 4.2 m walkways!)
    stock_mats = (m["stock_red"], m["stock_blue"], m["stock_gold"], m["stock_green"])
    for idx, gx in enumerate((-11.0, -5.50, 0.0, 5.50, 11.0)):
        b.box((gx, FLOOR_Y + 1.05, -0.50), (1.10, 2.10, 12.20), m["shelf"], solid=True)
        # Coloured stocked product bands along both faces of each shelf gondola
        for k, sy in enumerate((0.55, 1.08, 1.60)):
            smat = stock_mats[(idx + k) % len(stock_mats)]
            b.box((gx, FLOOR_Y + sy, -0.50), (1.22, 0.32, 11.70), smat)
    # Sunny East-side produce display tables (x = +14.8, clear of outer aisle!)
    for pz in (-3.0, 2.0):
        b.box((14.90, FLOOR_Y + 0.48, pz), (1.50, 0.96, 3.60), m["brick_dark"], solid=True)
        b.box((14.90, FLOOR_Y + 1.04, pz), (1.36, 0.22, 3.30), m["stock_green"])
    # Rear back-room partition wall (z = -10.20) with wide open passage (-8.00) to rear delivery door + coolers!
    b.wall("x", -10.20, W + T, E - T, CEIL_Y - 0.12, m["plaster"],
           gaps=[(-8.00, 2.40, FLOOR_Y, FLOOR_Y + 2.50)], thick=0.24, bottom=FLOOR_Y)
    # Long illuminated refrigerated dairy & frozen cooler cases along rear sales wall (x = -4.5 .. +15.0)
    b.box((5.20, FLOOR_Y + 1.15, -9.55), (19.60, 2.30, 1.05), m["cooler"], solid=True)
    b.box((5.20, FLOOR_Y + 1.22, -8.98), (18.80, 1.48, 0.06), m["glass"])
    b.box((-13.40, FLOOR_Y + 1.15, -9.55), (5.80, 2.30, 1.05), m["cooler"], solid=True)
    b.box((-13.40, FLOOR_Y + 1.22, -8.98), (5.20, 1.48, 0.06), m["glass"])

    notes = (
        "Midwest kit single-storey neighbourhood grocery store (34.00 x 30.00 m footprint including "
        "2.00 m covered front walkway; flat roof 4.85 m, front sign parapet 6.55 m). Full-width "
        "plate-glass storefront under a hunter-green/amber canopy and prominent BLANK cream sign band "
        "(`sign_panel`, 29.2 x 1.44 m), two wide open walk-in entrances (2.60 x 2.50 m), rear open "
        "delivery doorway (2.20 x 2.50 m) plus closed truck dock bay, rooftop HVAC units, and walkable "
        "supermarket interior with 4 checkout lanes, 5 stocked shelving aisles (4.2 m clear walkways), "
        "produce bins, and rear refrigerated coolers. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_grocery", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_grocery", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 3.2, 0.0)))


if __name__ == "__main__":
    build()
