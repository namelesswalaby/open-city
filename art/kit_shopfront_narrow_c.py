"""Midwest Main Street Kit (Item 553): 1962 Aluminum-Slipcover Narrow Shopfront (`kit_shopfront_narrow_c`,
exact 7.50 x 30.00 m, blank flat side party walls, parapet 9.15 m).
An 1890s brick shopfront covered in 1962 with a ribbed aluminum upper slipcover—with a missing
top-right aluminum panel revealing the old red brick and one arched Victorian window behind it!
Below: a 1960s tilted-glass angled storefront under a flat metal canopy with blank `sign_panel`,
walkable shop, and rear alley door. Game-painted roles: `trim`, `door`, `sign_panel`.

Run with:  python3 art/build.py kit_shopfront_narrow_c
Writes mods/base/models/kit_shopfront_narrow_c.glb and art/data/kit_shopfront_narrow_c.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8b4234",
    "brick_dark": "#6b3226",
    "limestone": "#cfc8b8",
    "alum_panel": "#c8ccd0",
    "alum_rib": "#a4aab0",
    "alum_trim": "#565e66",
    "glass": "#233440",
    "sign_panel": "#ece6d8",
    "roof": "#3f4348",
    "concrete": "#929088",
    "floor": "#8a7c68",
    "plaster": "#ebe6da",
    "counter": "#615446",
    "trim": "#2e5c55",
    "door": "#525a62",
}

WX, WZ = 7.50, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.28
FLOOR_Y = 0.08
FLOOR2_Y = 4.10
ROOF_Y = 8.15
PARAPET_Y = 9.15


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "alum_panel", "alum_rib") else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_narrow_c")
    b.first = m["brick"]

    # Foundation & walkable linoleum/terrazzo ground floor
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Blank flat side party walls strictly flush at +/-3.75
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.45) / 2.0, 0.0), (T, ROOF_Y + 0.45 - FLOOR_Y, WZ), m["brick_dark"], solid=True)
        b.box((xx, (ROOF_Y + 0.45 + PARAPET_Y) / 2.0, S - 1.50), (T, PARAPET_Y - (ROOF_Y + 0.45), 3.00), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.15) / 2.0, 0.0), (0.02, FLOOR2_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. 1960s Tilted-Glass Ground Storefront (+Z = +15.0) & Flat Cantilevered Metal Canopy ---
    # Open 1.30 x 2.30 m walk-in shop entry recessed on left-of-centre (x = -1.65, z = +13.65)
    # and a sweeping 1960s angled display window tilting inward from (x=+3.50, z=+14.95) to (x=-0.95, z=+13.65)!
    b.box((W + 0.22, (FLOOR_Y + FLOOR2_Y) / 2.0, S - 0.14), (0.44, FLOOR2_Y - FLOOR_Y, 0.28), m["trim"], solid=True)
    b.box((E - 0.22, (FLOOR_Y + FLOOR2_Y) / 2.0, S - 0.14), (0.44, FLOOR2_Y - FLOOR_Y, 0.28), m["trim"], solid=True)
    # Left small return window (x = -3.30..-2.35)
    b.box((-2.82, FLOOR_Y + 0.28, S - 0.55), (0.96, 0.56, 0.90), m["trim"], solid=True)
    b.box((-2.82, 1.98, S - 0.16), (0.94, 2.75, 0.06), m["glass"])
    b.hit((-2.82, 1.98, S - 0.16), (0.94, 2.75, 0.14))
    # Tilted 1960s wide display glass angling smoothly back to the recessed door!
    b.beam((3.45, 1.98, S - 0.18), (-0.95, 1.98, S - 1.35), 0.07, 2.75, m["glass"])
    b.beam((3.45, 0.36, S - 0.18), (-0.95, 0.36, S - 1.35), 0.18, 0.56, m["trim"], solid=True)
    b.hit((1.25, 1.98, S - 0.76), (4.40, 2.75, 0.90))
    # Recessed open shop doorway at x = -1.65, z = +13.65 (1.30 x 2.30 m clear!)
    b.box((-1.65, 2.98, S - 1.35), (1.42, 1.24, 0.14), m["alum_trim"], solid=True)
    b.box((-1.05, FLOOR_Y + 1.15, S - 1.88), (0.06, 2.26, 0.96), m["door"])
    # Flat 1962 cantilevered metal canopy (width exact 7.50 m, projecting 1.45 m to z = +16.45, y = 3.58 m)
    b.box((0.0, 3.68, S + 0.68), (WX, 0.34, 1.50), m["alum_trim"], solid=True)
    b.box((0.0, 3.74, S + 1.45), (WX - 0.30, 0.42, 0.08), m["sign_panel"])

    # --- 2. Upper Storey: Old 1890s Brick Wall + 1962 Ribbed Aluminum Slipcover with Fallen Panel! ---
    # Underlying 1890s brick front wall (with the old right-side arched window revealed where the panel fell!)
    b.wall("x", S - T / 2.0, W + T, E - T, PARAPET_Y, m["brick"],
           gaps=[(2.20, 1.12, 5.45, 7.85)], thick=T, bottom=FLOOR2_Y)
    # Revealed 1890s arched Victorian window & stone sill/hood at x = +2.20, y = 5.45..7.85!
    b.box((2.20, 6.65, S - T / 2.0), (1.12, 2.40, 0.06), m["glass"])
    b.hit((2.20, 6.65, S - T / 2.0), (1.12, 2.40, 0.16))
    b.box((2.20, 5.38, S + 0.05), (1.34, 0.14, 0.16), m["limestone"])
    b.box((2.20, 7.94, S + 0.05), (1.36, 0.18, 0.16), m["limestone"])
    b.box((2.20, 8.12, S + 0.05), (0.90, 0.18, 0.14), m["limestone"])

    # 1962 Ribbed Aluminum Slipcover sheathing the upper facade — EXCEPT top-right cutout (x = +1.05..+3.55, y = 5.20..9.00)!
    # Left full-height slipcover section (x = -3.75..+1.05, y = 4.05..9.05)
    b.box((-1.35, 6.55, S + 0.14), (4.80, 5.00, 0.12), m["alum_panel"])
    # Lower-right surviving slipcover band beneath the fallen panel (x = +1.05..+3.75, y = 4.05..5.15)
    b.box((2.40, 4.60, S + 0.14), (2.70, 1.10, 0.12), m["alum_panel"])
    # Narrow right edge trim strip (x = +3.55..+3.75, y = 4.05..9.05)
    b.box((3.65, 6.55, S + 0.14), (0.20, 5.00, 0.12), m["alum_panel"])
    # Crisp vertical anodized aluminum ribs across the surviving slipcover panels!
    for rx in (-3.45, -2.85, -2.25, -1.65, -1.05, -0.45, 0.15, 0.75):
        b.box((rx, 6.55, S + 0.22), (0.09, 4.96, 0.06), m["alum_rib"])
    for rx in (1.35, 1.95, 2.55, 3.15):
        b.box((rx, 4.60, S + 0.22), (0.09, 1.06, 0.06), m["alum_rib"])
    # Exposed aluminum furring Z-channels visible across the gap where the 1962 panel fell off!
    for fy in (5.65, 7.15, 8.55):
        b.box((2.30, fy, S + 0.07), (2.45, 0.05, 0.04), m["alum_trim"])
    # Top 1962 metal coping trim (broken cleanly at the missing panel!)
    b.box((-1.35, 9.10, S + 0.16), (4.80, 0.14, 0.24), m["alum_trim"])

    # --- 3. Interior Ceiling, Shop Counter & Rear Alley Wall (-Z = -15.0) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    b.box((1.95, FLOOR_Y + 0.48, 1.50), (1.30, 0.96, 5.80), m["counter"], solid=True)
    b.wall("x", N + T / 2.0, W + T, E - T, ROOF_Y + 0.45, m["brick_dark"],
           gaps=[(-1.65, 1.15, FLOOR_Y, FLOOR_Y + 2.20),
                 (-1.65, 1.10, 5.10, 7.20), (1.65, 1.10, 5.10, 7.20)],
           thick=T, bottom=FLOOR_Y)
    for wx in (-1.65, 1.65):
        b.box((wx, 6.15, N + T / 2.0), (1.10, 2.10, 0.06), m["glass"])
        b.hit((wx, 6.15, N + T / 2.0), (1.10, 2.10, 0.16))
    b.box((-1.15, FLOOR_Y + 1.10, N + T + 0.48), (0.06, 2.18, 0.94), m["door"])
    b.box((-1.65, 0.04, N - 0.45), (1.50, 0.12, 0.90), m["concrete"], solid=True)

    notes = (
        "Midwest Main Street Kit: 1962 Aluminum-Slipcover Narrow Shopfront (`kit_shopfront_narrow_c`, "
        "exact 7.50 x 30.00 m, parapet 9.15 m, blank flat side party walls strictly +/-3.75 m, street "
        "+Z). 1890s brick upper front clad in ribbed aluminum slipcover panels with a missing upper-right "
        "panel exposing the old brick and one arched Victorian window; 1960s tilted-glass angled ground "
        "storefront with open walk-in door (-1.65, 0.08, +13.65, 1.30 x 2.30 m) under a flat metal "
        "canopy & blank `sign_panel`, and open rear alley door (-1.65, 0.08, -15.00). Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_narrow_c", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_narrow_c", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 4.6, 0.0)))


if __name__ == "__main__":
    build()
