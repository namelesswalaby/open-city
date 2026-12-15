"""Midwest Kit: older mid-century standalone drugstore (`kit_drugstore`).

Built to the exact 30.00 x 22.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7950] west: frontage 30 m along X, depth 22 m along Z; no forecourt/lot). Deliberately
distinct in era and silhouette from the newer corner-tower `kit_roadside_pharmacy`.

Features:
  * Exact footprint: 30.00 x 22.00 m (older 1950s Midwest buff-orange brick storefront with
    hunter-green glazed structural-tile bulkhead, stepped central parapet crest to 6.80 m,
    main parapet 5.80 m, and a 1.60 m recessed central front vestibule inside the 22 m depth).
  * Open 2.20 x 2.35 m central double doors (+Z at z = +9.40) flanked by broad storefront
    display windows beneath a blank cream sign fascia (`sign_panel`, 22.0 x 1.15 m).
  * Walkable vintage linoleum-tiled interior: 6 LOW stocked shelving aisles (height 1.28 m so
    sightlines remain open across the whole floor, 3.2 m clear aisle spacing), a front-East
    sundries/fountain counter with 5 stools, a rear walnut apothecary/prescription counter
    with blank overhead `sign_panel`, and an open 1.50 x 2.20 m rear alley door (-Z).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b5744a",           # Older 1950s Midwest buff-terracotta commercial brick
    "brick_dark": "#8a5332",
    "tile_green": "#224e3b",      # Classic glazed hunter-green vitrolite storefront bulkhead
    "trim": "#dfd8c8",            # Cast-stone parapet coping & stepped crest trim
    "sign_panel": "#f4efe0",      # Blank drugstore sign band
    "glass": "#243742",
    "aluminum": "#bec4c8",        # Ribbed aluminum storefront trim
    "concrete": "#8f8e88",
    "floor": "#e2ddd0",           # Vintage cream linoleum tile floor
    "floor_accent": "#c8d2c8",    # Pale sage cross-aisle runner
    "plaster": "#efeae0",
    "wood": "#64442e",            # Older dark-walnut apothecary & front counter wood
    "counter_top": "#e4dfd2",
    "shelf": "#d4cec2",           # Low drugstore display gondolas
    "stock_a": "#36688a",
    "stock_b": "#a83e36",
    "stock_c": "#4c845a",
    "stock_d": "#cc9634",
    "stool_red": "#96342c",
    "door": "#4c4640",
    "steel": "#747c84",
    "roof": "#3d4145",
    "lamp_store": "#fff6dc",
    "dark": "#1d1f21",
}

WX, WZ = 30.00, 22.00             # Exact 30.00 x 22.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -15.00 .. +15.00
N, S = -WZ / 2.0, WZ / 2.0        # -11.00 .. +11.00
VEST_Z = 9.40                     # Recessed central entry door at z = +9.40 (1.60 m inside S)
T = 0.32
FLOOR_Y = 0.08
CEIL_Y = 4.35
ROOF_Y = 4.55
PARAPET_Y = 5.80
CREST_Y = 6.80                    # Stepped mid-century central parapet crest


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "tile_green", "lamp_store")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_drugstore")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m) & Vintage Linoleum Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + VEST_Z) / 2.0), (WX - 2 * T, 0.028, VEST_Z - N - 2 * T), m["floor"])
    # Outer front showcase wings floor (+9.40 .. +10.68) flanking the central vestibule (-3.2 .. +3.2)
    for sx in (-9.10, 9.10):
        b.box((sx, FLOOR_Y + 0.014, 10.04), (11.20, 0.028, 1.28), m["floor"])
    # Pale sage central cross-aisle stripe from recessed front door straight to rear apothecary counter
    b.box((0.0, FLOOR_Y + 0.022, 1.20), (3.20, 0.012, 16.00), m["floor_accent"])

    # --- 2. Outer Older-Era Brick Frontage with Recessed Center Vestibule ---
    # 2a. Flanking Front Showcase Walls (z = +11.00, x = -15.0..-3.2 and +3.2..+15.0)
    for sgn, x0, x1 in ((-1, W, -3.20), (1, 3.20, E)):
        win_c = (x0 + x1) / 2.0
        b.wall("x", S - T / 2.0, x0, x1, PARAPET_Y, m["brick"],
               gaps=[(win_c, 9.60, 0.72, 3.30)], thick=T, bottom=FLOOR_Y)
        # Hunter-green glazed structural-tile bulkhead below the big showcase window!
        b.box((win_c, 0.39, S + 0.02), (11.60, 0.62, 0.06), m["tile_green"])
        b.box((win_c, 2.01, S - T / 2.0), (9.60, 2.58, 0.05), m["glass"])
        b.hit((win_c, 2.01, S - T / 2.0), (9.60, 2.58, 0.12))
        b.box((win_c, 0.72, S - 0.02), (9.70, 0.08, 0.12), m["aluminum"])
        b.box((win_c, 3.31, S - 0.02), (9.70, 0.08, 0.12), m["aluminum"])
        for mx in (-3.20, 0.0, 3.20):
            b.box((win_c + mx, 2.01, S - 0.02), (0.07, 2.58, 0.10), m["aluminum"])

    # 2b. Recessed Vestibule Cheek Glass Walls (x = +-3.20, z = +9.40..+10.66, clear of front brick!)
    for sx in (-3.20, 3.20):
        b.box((sx, 0.39, 10.03), (0.20, 0.62, 1.26), m["tile_green"], solid=True)
        b.box((sx, 2.01, 10.03), (0.06, 2.58, 1.26), m["glass"])
        b.hit((sx, 2.01, 10.03), (0.14, 2.58, 1.26))
    # Entry wall across x = -3.20 .. +3.20 at z = +9.40 with OPEN 2.20 x 2.35 m double door!
    b.wall("x", VEST_Z - T / 2.0, -3.20, 3.20, CEIL_Y, m["brick"],
           gaps=[(0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.35), (0.0, 2.20, FLOOR_Y + 2.45, 3.30),
                 (-2.05, 1.50, 0.72, 3.30), (2.05, 1.50, 0.72, 3.30)], thick=T, bottom=FLOOR_Y)
    for wx in (-2.05, 2.05):
        b.box((wx, 2.01, VEST_Z - T / 2.0), (1.50, 2.58, 0.05), m["glass"])
        b.hit((wx, 2.01, VEST_Z - T / 2.0), (1.50, 2.58, 0.12))
    b.box((0.0, 2.92, VEST_Z - T / 2.0), (2.20, 0.76, 0.05), m["glass"])
    b.hit((0.0, 2.92, VEST_Z - T / 2.0), (2.20, 0.76, 0.12))
    for ds in (-1, 1):
        b.box((ds * 1.05, FLOOR_Y + 1.16, VEST_Z - T - 0.50), (0.06, 2.30, 0.92), m["aluminum"])
    # Vestibule ceiling (strictly inset inside +-3.20 and z <= S-T) & spanning upper front brick parapet
    b.box((0.0, 3.60, 10.04), (6.36, 0.24, 1.28), m["plaster"], solid=True)
    b.box((0.0, 3.47, 10.04), (2.40, 0.04, 0.45), m["lamp_store"])
    b.box((0.0, (3.70 + PARAPET_Y) / 2.0, S - T / 2.0), (6.40, PARAPET_Y - 3.70, T), m["brick"], solid=True)

    # 2c. West, East & Rear North Walls (side walls stop at S-T so front brick owns SE/SW corners cleanly!)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N, S - T, PARAPET_Y, m["brick_dark"],
               gaps=[(5.60, 4.20, 0.72, 3.30)], thick=T, bottom=FLOOR_Y)
        b.box((xf - sgn * (T / 2.0), 2.01, 5.60), (0.05, 2.58, 4.20), m["glass"])
        b.hit((xf - sgn * (T / 2.0), 2.01, 5.60), (0.12, 2.58, 4.20))
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["brick_dark"],
           gaps=[(10.50, 1.50, FLOOR_Y, FLOOR_Y + 2.20)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((10.50 + ds * 0.71, FLOOR_Y + 1.08, N + T + 0.40), (0.06, 2.16, 0.74), m["door"])

    # --- 3. Older Stepped Parapet Crest, Blank Sign Band (`sign_panel`), Canopy Trim & Flat Roof ---
    # Stepped central mid-century parapet crest (x = -6.5 .. +6.5, y = 5.80 .. 6.80)
    b.box((0.0, (PARAPET_Y + CREST_Y) / 2.0, S - T / 2.0), (13.00, CREST_Y - PARAPET_Y, T + 0.04), m["brick"], solid=True)
    b.box((0.0, CREST_Y + 0.08, S - T / 2.0), (13.30, 0.16, T + 0.16), m["trim"])
    # Prominent BLANK SIGN BAND (`sign_panel`, 22.00 x 1.15 m) framed in hunter-green & ribbed aluminum!
    b.box((0.0, 4.65, S + 0.05), (22.00, 1.15, 0.10), m["sign_panel"])
    b.box((0.0, 3.92, S + 0.04), (WX + 0.08, 0.18, 0.08), m["tile_green"])
    b.box((0.0, 5.38, S + 0.04), (WX + 0.08, 0.14, 0.08), m["aluminum"])
    # Flat dark roof inside cast-stone coped parapets & rooftop HVAC
    b.box((0.0, ROOF_Y - 0.10, (N + VEST_Z) / 2.0), (WX - 2 * T, 0.24, VEST_Z - N - 2 * T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.07, S - T / 2.0), (WX + 0.12, 0.14, T + 0.12), m["trim"])
    b.box((0.0, PARAPET_Y + 0.07, N + T / 2.0), (WX + 0.12, 0.14, T + 0.12), m["trim"])
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.07, 0.0), (T + 0.12, 0.14, WZ), m["trim"])
    b.box((-5.00, ROOF_Y + 0.45, -3.50), (2.20, 0.85, 1.80), m["steel"])

    # --- 4. Walkable Drugstore Interior: LOW Shelves (1.28 m), Soda/Sundries Counter & Back Apothecary Counter ---
    # 4a. Six LOW Stocked Shelving Gondolas (height 1.28 m so you see right over them from the street!)
    # Placed in West & Center-West bays (x = -11.4, -7.8, -4.2) and East-Center bays (x = +3.8, +7.4)
    # Leaving a huge 6.4 m wide central aisle straight from the recessed front doors to the back counter!
    stock_mats = (m["stock_a"], m["stock_b"], m["stock_c"], m["stock_d"])
    for idx, gx in enumerate((-11.40, -7.80, -4.20, 3.80, 7.40)):
        b.box((gx, FLOOR_Y + 0.64, 0.80), (0.84, 1.28, 9.60), m["shelf"], solid=True)
        for k, sy in enumerate((0.40, 0.86, 1.22)):
            b.box((gx, FLOOR_Y + sy, 0.80), (0.90, 0.22, 9.00), stock_mats[(idx + k) % 4])

    # 4b. Old-Fashioned Front-East Sundries / Fountain Counter with 5 Red Stools (x = +11.6, z = +1.8)
    b.box((12.40, FLOOR_Y + 0.48, 1.80), (0.90, 0.96, 6.20), m["wood"], solid=True)
    b.box((12.35, FLOOR_Y + 0.98, 1.80), (1.06, 0.08, 6.36), m["counter_top"], solid=True)
    for k in range(5):
        sz = -0.60 + k * 1.20
        b.box((11.45, FLOOR_Y + 0.34, sz), (0.08, 0.68, 0.08), m["aluminum"])
        b.box((11.45, FLOOR_Y + 0.70, sz), (0.36, 0.10, 0.36), m["stool_red"], solid=True)

    # 4c. Rear Walnut Apothecary & Prescription Counter (z = -7.20, x = -9.50 .. +6.50)
    b.box((-1.50, FLOOR_Y + 0.52, -7.20), (13.60, 1.04, 0.92), m["wood"], solid=True)
    b.box((-1.50, FLOOR_Y + 1.06, -7.20), (13.80, 0.08, 1.06), m["counter_top"], solid=True)
    b.box((-1.50, 3.45, -7.20), (13.60, 0.80, 0.24), m["tile_green"])
    b.box((-1.50, 3.45, -7.05), (9.80, 0.56, 0.06), m["sign_panel"])
    for rx in (-6.00, -1.50, 3.00):
        b.box((rx, FLOOR_Y + 1.12, -10.15), (4.00, 2.24, 0.52), m["wood"], solid=True)
    for lx in (-9.0, 0.0, 9.0):
        for lz in (-5.0, 1.5, 6.8):
            b.box((lx, CEIL_Y - 0.04, lz), (2.20, 0.06, 0.60), m["lamp_store"])

    notes = (
        "Midwest kit older mid-century drugstore (`kit_drugstore`, exact 30.00 x 22.00 m Crossroads "
        "strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 5.80 m, stepped central crest "
        "6.80 m; no forecourt). Warm buff-orange commercial brick over hunter-green glazed tile "
        "bulkheads, recessed 1.60 m central front vestibule inside footprint with open 2.20 x 2.35 m "
        "double doors, blank `sign_panel` (22.0 x 1.15 m), walkable vintage linoleum-tiled floor with "
        "5 low stocked aisles (1.28 m high for clear sightlines, 2.8-6.4 m aisles), front-East walnut "
        "fountain/sundries counter with 5 stools, rear walnut prescription counter with blank header, "
        "and open 1.50 x 2.20 m rear alley door (-Z). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_drugstore", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_drugstore", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
