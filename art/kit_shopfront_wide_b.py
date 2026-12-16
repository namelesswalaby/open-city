"""Midwest Main Street Kit (Section J): 1910s White Glazed Terracotta 3-Storey Wide Shopfront
(`kit_shopfront_wide_b`, exact 12.00 x 30.00 m, blank flat side party walls strictly at +/-6.00 m).

Same tiling pitch, ground line (FLOOR_Y = 0.08), walkable ground-floor shop, rear alley door,
and game-painted roles (`trim`, `door`, `sign_panel`) as `kit_shopfront_wide`, with a completely
distinct 1910s Chicago-school facade of gleaming cream-white glazed terracotta:
- Three tall storeys rising to a clean projecting classical terracotta cornice (12.80 m) with
  dentil course and stepped scalloped-look attic parapet (13.95 m — taller than `kit_shopfront_wide`),
- Wide Chicago-style tripartite windows separated by fluted white terracotta piers,
- Bronze-framed ground-floor display windows, recessed central vestibule with open 2.0 x 2.4 m
  double entrance, East stair door to flats, and proud blank `sign_panel` frieze.

Run with:  python3 art/build.py kit_shopfront_wide_b
Writes mods/base/models/kit_shopfront_wide_b.glb and art/data/kit_shopfront_wide_b.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "terracotta": "#f0ece0",
    "terracotta_shade": "#d8d1c1",
    "brick_party": "#7c5848",
    "glass": "#23333d",
    "transom": "#48706e",
    "sign_panel": "#f4efe2",
    "roof": "#424649",
    "concrete": "#929088",
    "floor": "#846444",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "trim": "#2b3b38",
    "door": "#4a2c22",
}

WX, WZ = 12.00, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.30
FLOOR_Y = 0.08
FLOOR2_Y = 4.40
FLOOR3_Y = 8.10
ROOF_Y = 11.90
PARAPET_Y = 13.40


def build():
    oc.reset()
    shiny = ("terracotta", "glass", "transom")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_wide_b")
    b.first = m["terracotta"]

    # Foundation & hardwood shop floor (strictly +-6.00 m!)
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Blank flat side party walls strictly flush at x = ±6.00 (inset 0.04 m behind +Z terracotta front piers to prevent z-fight!)
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.50) / 2.0, -0.02), (T, ROOF_Y + 0.50 - FLOOR_Y, WZ - 0.04), m["brick_party"], solid=True)
        b.box((xx, (ROOF_Y + 0.50 + PARAPET_Y) / 2.0, S - 1.52), (T, PARAPET_Y - (ROOF_Y + 0.50), 2.96), m["terracotta_shade"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.16) / 2.0, 0.0), (0.04, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. 1910s Ground-Floor Storefront (+Z = +15.0) ---
    SHOP_X = -0.75
    STAIR_X = 5.05
    VES_Z = S - 1.30
    for px, pw in ((W + 0.28, 0.56), (E - 0.24, 0.48), (4.22, 0.44)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (pw, FLOOR2_Y - FLOOR_Y, T), m["terracotta"], solid=True)
    for wx, ww in ((-3.62, 3.60), (2.16, 3.68)):
        b.box((wx, FLOOR_Y + 0.34, S - 0.15), (ww, 0.68, 0.24), m["trim"], solid=True)
        b.box((wx, 1.92, S - 0.15), (ww, 2.24, 0.05), m["glass"])
        b.hit((wx, 1.92, S - 0.15), (ww, 2.24, 0.14))
        b.box((wx, 3.38, S - 0.15), (ww, 0.54, 0.05), m["transom"])
        b.box((wx, 3.06, S - 0.08), (ww + 0.08, 0.12, 0.14), m["trim"])
    for vx in (-1.80, 0.30):
        b.box((vx, FLOOR_Y + 0.34, (VES_Z + S) / 2.0), (0.14, 0.68, 1.30), m["trim"], solid=True)
        b.box((vx, 1.92, (VES_Z + S) / 2.0), (0.05, 2.24, 1.24), m["glass"])
        b.hit((vx, 1.92, (VES_Z + S) / 2.0), (0.12, 2.24, 1.24))
    # Open walk-in 2.0 x 2.4 m double shop entrance with swung-in `door` leaves
    b.box((SHOP_X, 3.16, VES_Z), (2.20, 1.36, 0.18), m["trim"], solid=True)
    for sgn in (-1, 1):
        b.box((SHOP_X + sgn * 0.96, FLOOR_Y + 1.20, VES_Z - 0.52), (0.06, 2.36, 0.92), m["door"])
    b.box((STAIR_X, FLOOR_Y + 1.15, S - 0.16), (1.12, 2.30, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 3.08, S - 0.15), (1.12, 0.64, 0.05), m["glass"])
    # Storefront lintel, proud blank `sign_panel` frieze & molded terracotta belt course
    b.box((0.0, 3.74, S - 0.04), (WX, 0.24, 0.28), m["trim"], solid=True)
    b.box((0.0, 4.10, S + 0.04), (WX - 0.44, 0.46, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.08, S + 0.04), (WX, 0.26, 0.30), m["terracotta_shade"])

    # --- 2. Floors 2 & 3 White Glazed Terracotta Chicago-School Facade (+Z, 3 Wide Tripartite Bays!) ---
    bay_xs = (-3.65, 0.0, 3.65)
    b.wall("x", S - T / 2.0, W, E, FLOOR3_Y, m["terracotta"],
           gaps=[(x, 2.65, 5.10, 7.25) for x in bay_xs], thick=T, bottom=FLOOR2_Y)
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["terracotta"],
           gaps=[(x, 2.65, 8.80, 10.95) for x in bay_xs], thick=T, bottom=FLOOR3_Y)
    for y0, y1 in ((5.10, 7.25), (8.80, 10.95)):
        yc, h = (y0 + y1) / 2.0, y1 - y0
        for ux in bay_xs:
            b.box((ux, yc, S - T / 2.0), (2.65, h, 0.06), m["glass"])
            b.hit((ux, yc, S - T / 2.0), (2.65, h, 0.16))
            b.box((ux, y0 - 0.08, S + 0.06), (2.86, 0.16, 0.18), m["terracotta_shade"])
            b.box((ux, y1 + 0.09, S + 0.06), (2.86, 0.18, 0.18), m["terracotta_shade"])
            # Chicago tripartite mullions (wide central pane flanked by two slim side sashes!)
            for mx in (-0.72, 0.72):
                b.box((ux + mx, yc, S - 0.05), (0.08, h, 0.06), m["trim"])
    # Continuous fluted white terracotta piers strictly inside ±6.00 m
    for px in (-5.62, -1.82, 1.82, 5.62):
        b.box((px, (FLOOR2_Y + 12.10) / 2.0, S + 0.06), (0.64, 12.10 - FLOOR2_Y, 0.14), m["terracotta"])
    # Decorative glazed spandrel panels between 2F & 3F
    for ux in bay_xs:
        b.box((ux, 8.05, S + 0.04), (2.50, 0.92, 0.10), m["terracotta_shade"])

    # --- 3. Distinct Classical White Terracotta Cornice, Dentil Course & Stepped Attic Crest (to 14.05 m!) ---
    b.box((0.0, 12.35, S + 0.24), (WX, 0.36, 0.56), m["terracotta"], solid=True)
    b.box((0.0, 12.02, S + 0.14), (WX, 0.14, 0.28), m["terracotta_shade"])
    for dx in [-5.50 + 0.55 * k for k in range(21)]:
        b.box((dx, 12.12, S + 0.20), (0.14, 0.18, 0.22), m["terracotta"])
    # Stepped classical terracotta attic crest rising above cornice to 14.05 m (distinct from wide_a's 13.15 m!)
    b.box((0.0, 13.05, S - 0.05), (WX, 0.95, 0.34), m["terracotta"], solid=True)
    b.box((0.0, 13.78, S - 0.04), (5.80, 0.54, 0.38), m["terracotta"], solid=True)
    b.box((0.0, 13.78, S + 0.18), (4.20, 0.34, 0.05), m["sign_panel"])

    # --- 4. Walkable Shop Interior, Floor Slabs, Flat Roof & Open Rear Alley Door (-Z) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["roof"], solid=True)
    b.box((-2.80, FLOOR_Y + 0.50, -3.50), (4.20, 1.00, 0.90), m["counter"], solid=True)
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_party"],
           gaps=[(-2.20, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (2.40, 1.50, 1.25, 2.75)], thick=T, bottom=FLOOR_Y)
    b.box((2.40, 2.00, N + T / 2.0), (1.50, 1.50, 0.06), m["glass"])
    b.hit((2.40, 2.00, N + T / 2.0), (1.50, 1.50, 0.16))
    b.box((-2.20 + 0.72, FLOOR_Y + 1.15, N + T + 0.68), (0.06, 2.26, 1.32), m["door"])
    b.box((-2.20, FLOOR_Y / 2.0, N - 0.50), (2.10, FLOOR_Y, 1.00), m["concrete"], solid=True)
    b.box((0.0, (FLOOR2_Y + ROOF_Y + 0.50) / 2.0, N + T / 2.0), (WX, ROOF_Y + 0.50 - FLOOR2_Y, T), m["brick_party"], solid=True)
    for wy in (6.15, 9.85):
        for ux in (-3.60, 0.0, 3.60):
            b.box((ux, wy, N - 0.06), (1.30, 1.80, 0.12), m["glass"])

    notes = (
        "Midwest Main Street Kit (Section J): 1910s White Glazed Terracotta Wide Shopfront "
        "(`kit_shopfront_wide_b`, exact 12.00 x 30.00 m, blank flat side party walls strictly +/-6.00 m, "
        "+Z Main St front, attic crest 14.05 m). Gleaming cream-white glazed terracotta facade, "
        "3 wide Chicago tripartite window bays per floor, dentil cornice & stepped crest with blank "
        "`sign_panel`, walkable ground-floor shop (open 2.0 x 2.4 m double front & 1.6 x 2.3 m rear "
        "alley door), game-painted roles `trim`, `door`, `sign_panel`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_wide_b", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_wide_b", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 6.5, 0.0)))


if __name__ == "__main__":
    build()
