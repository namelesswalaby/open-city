"""Three-storey 1902 painted-brick narrow shopfront with projecting wood bay (7.50 x 30.00 m).

Tall slim Main Street commercial building with flat blank side party walls at +/-3.75 m:
- Far-west upstairs apartment stair door, wide west-centre display window, east-side recessed
  walk-in shop entrance, and a narrow east showcase window.
- Second floor with a half-level west stair window, a projecting painted-wood bay window over
  the main display, and a single tall sash window on the east.
- Third floor with three unequally spaced flat-headed windows, a bracketed wood cornice (11.55 m),
  and an off-centre stepped false-front crest peaking at 12.02 m.
- Walkable narrow shop interior, rear partition, and open rear alley delivery doorway.
- Recolourable roles: trim, door, sign_panel.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_paint": "#b6b2a3",
    "brick_shade": "#948f80",
    "brick_party": "#7d776a",
    "slate": "#575c5f",
    "glass": "#21323c",
    "transom": "#547275",
    "sign_panel": "#f2ede1",
    "roof": "#3d4145",
    "concrete": "#908e86",
    "floor": "#826445",
    "tile": "#d3cdc0",
    "plaster": "#ebe6da",
    "counter": "#5c412a",
    "shelf": "#6f533a",
    "trim": "#2f433d",
    "door": "#522a21",
}

WX, WZ = 7.50, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.28
FLOOR_Y = 0.08
FLOOR2_Y = 4.05
FLOOR3_Y = 7.75
ROOF_Y = 11.00
PARAPET_Y = 11.55


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_narrow_e")
    b.first = m["brick_paint"]

    # Foundation (-0.45 .. +0.08 m) & walkable narrow plank floor strictly within +/-3.75 m
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Flat blank side party walls strictly flush at x = +/-3.75 m
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.28) / 2.0, -0.02), (T, ROOF_Y + 0.28 - FLOOR_Y, WZ - 0.04), m["brick_party"], solid=True)
        b.box((xx, (ROOF_Y + 0.28 + PARAPET_Y) / 2.0, S - 1.44), (T, PARAPET_Y - (ROOF_Y + 0.28), 2.80), m["brick_shade"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.15) / 2.0, 0.0), (0.03, FLOOR2_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Asymmetric Ground-Floor Storefront (+Z = +15.00) ---
    # Piers: west (-3.75..-3.45), stair divider (-2.51..-2.21), east (-3.37..+3.75)
    for px, pw in ((-3.60, 0.30), (-2.36, 0.30), (3.56, 0.38)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (pw, FLOOR2_Y - FLOOR_Y, T), m["brick_paint"], solid=True)
        b.box((px, FLOOR_Y + 0.26, S - 0.12), (pw, 0.52, 0.28), m["slate"])

    # Far-west upstairs apartment stair door (-3.45 .. -2.51, width 0.94 m, shut)
    STAIR_X = -2.98
    b.box((STAIR_X, FLOOR_Y + 1.12, S - 0.18), (0.94, 2.24, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.84, S - 0.16), (0.94, 0.92, 0.05), m["glass"])
    b.box((STAIR_X, 2.34, S - 0.11), (0.98, 0.09, 0.13), m["trim"])

    # Wide west-centre display window (-2.21 .. +0.85, width 3.06 m, split 2.04 + 1.02 m)
    b.box((-0.68, FLOOR_Y + 0.30, S - 0.14), (3.06, 0.60, 0.22), m["trim"], solid=True)
    b.box((-0.68, 1.80, S - 0.14), (3.06, 2.24, 0.05), m["glass"])
    b.hit((-0.68, 1.80, S - 0.14), (3.06, 2.24, 0.14))
    b.box((-0.68, 3.20, S - 0.14), (3.06, 0.44, 0.05), m["transom"])
    b.box((-0.68, 2.95, S - 0.08), (3.10, 0.09, 0.13), m["trim"])
    b.box((-0.17, 1.80, S - 0.09), (0.07, 2.26, 0.09), m["trim"])

    # Slim east showcase window (+2.39 .. +3.37, width 0.98 m)
    b.box((2.88, FLOOR_Y + 0.30, S - 0.14), (0.98, 0.60, 0.22), m["trim"], solid=True)
    b.box((2.88, 1.80, S - 0.14), (0.98, 2.24, 0.05), m["glass"])
    b.hit((2.88, 1.80, S - 0.14), (0.98, 2.24, 0.14))
    b.box((2.88, 3.20, S - 0.14), (0.98, 0.44, 0.05), m["transom"])
    b.box((2.88, 2.95, S - 0.08), (1.02, 0.09, 0.13), m["trim"])

    # East-side recessed walk-in shop entrance (+0.85 .. +2.39, centre +1.62, depth 1.25 m)
    SHOP_X = 1.62
    VES_Z = S - 1.25
    b.box((SHOP_X, FLOOR_Y + 0.015, (VES_Z + S) / 2.0), (1.50, 0.026, 1.24), m["tile"])
    b.box((SHOP_X, 3.44, (VES_Z + S) / 2.0), (1.54, 0.12, 1.25), m["plaster"])
    for vx in (0.90, 2.34):
        b.box((vx, FLOOR_Y + 0.30, (VES_Z + S) / 2.0), (0.10, 0.60, 1.22), m["trim"], solid=True)
        b.box((vx, 1.80, (VES_Z + S) / 2.0), (0.05, 2.24, 1.16), m["glass"])
        b.hit((vx, 1.80, (VES_Z + S) / 2.0), (0.11, 2.24, 1.16))
    # Open walk-in 1.36 x 2.34 m doorway at VES_Z (clear height 0.08 .. 2.42 m)
    b.box((SHOP_X, 2.96, VES_Z), (1.56, 1.08, 0.16), m["trim"], solid=True)
    b.box((SHOP_X, 2.94, VES_Z + 0.05), (1.32, 0.62, 0.05), m["transom"])
    b.box((SHOP_X + 0.62, FLOOR_Y + 1.14, VES_Z - 0.56), (0.06, 2.26, 1.08), m["door"])

    # Storefront lintel, asymmetric shop sign board & slate belt course
    b.box((0.0, 3.52, S - 0.04), (WX, 0.20, 0.26), m["trim"], solid=True)
    b.box((0.56, 3.86, S + 0.05), (5.56, 0.44, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.08, S + 0.03), (WX, 0.18, 0.22), m["slate"])

    # --- 2. Second Floor: Projecting Wood Bay Window + East Sash + West Stair Window ---
    f2_gaps = [
        (-2.98, 0.72, 4.58, 6.10),
        (2.22, 1.22, 4.80, 6.85),
    ]
    b.wall("x", S - T / 2.0, W, E, FLOOR3_Y, m["brick_paint"], gaps=f2_gaps, thick=T, bottom=FLOOR2_Y)
    for ux, uw, wy0, wy1 in f2_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.15))
        b.box((ux, wy0 - 0.07, S + 0.04), (uw + 0.16, 0.13, 0.16), m["slate"])
        b.box((ux, wy1 + 0.08, S + 0.04), (uw + 0.18, 0.16, 0.15), m["brick_shade"])
        b.box((ux, yc, S - 0.05), (uw, 0.06, 0.05), m["trim"])

    # Projecting 3-sided wood-framed bay window at OX = -0.68 (width 2.36 m, z out to S + 0.48)
    OX = -0.68
    bay_poly = [(OX - 1.18, S - 0.02), (OX + 1.18, S - 0.02), (OX + 0.80, S + 0.48), (OX - 0.80, S + 0.48)]
    b.slab(bay_poly, 4.72, 5.20, m["trim"], solid=True)
    b.slab([(OX - 0.84, S - 0.02), (OX + 0.84, S - 0.02), (OX + 0.52, S + 0.32), (OX - 0.52, S + 0.32)],
           4.46, 4.72, m["trim"])
    b.slab(bay_poly, 6.92, 7.14, m["trim"], solid=True)
    b.slab([(OX - 1.24, S - 0.02), (OX + 1.24, S - 0.02), (OX + 0.86, S + 0.52), (OX - 0.86, S + 0.52)],
           7.14, 7.42, m["slate"],
           bottom_y=[7.14, 7.14, 7.14, 7.14], top_y=[7.46, 7.46, 7.22, 7.22])
    b.box((OX, 6.06, S + 0.44), (1.42, 1.72, 0.06), m["glass"], solid=True)
    for sgn in (-1, 1):
        b.beam((OX + sgn * 0.78, 6.06, S + 0.46), (OX + sgn * 1.14, 6.06, S + 0.01), 0.07, 1.72, m["glass"], solid=True)
        b.box((OX + sgn * 0.78, 6.06, S + 0.46), (0.11, 1.76, 0.11), m["trim"])
        b.box((OX + sgn * 1.14, 6.06, S + 0.04), (0.11, 1.76, 0.11), m["trim"])

    b.box((0.0, FLOOR3_Y + 0.06, S + 0.03), (WX, 0.14, 0.18), m["brick_shade"])

    # --- 3. Third Floor: Three Unequally Spaced Sash Windows & Stepped False-Front Crest ---
    f3_gaps = [
        (-2.68, 0.96, 8.45, 10.35),
        (-0.56, 1.44, 8.45, 10.45),
        (2.22, 1.22, 8.45, 10.35),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick_paint"], gaps=f3_gaps, thick=T, bottom=FLOOR3_Y)
    for ux, uw, wy0, wy1 in f3_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.15))
        b.box((ux, wy0 - 0.07, S + 0.04), (uw + 0.16, 0.13, 0.16), m["slate"])
        b.box((ux, wy1 + 0.08, S + 0.04), (uw + 0.18, 0.16, 0.15), m["brick_shade"])
        b.box((ux, yc, S - 0.05), (uw, 0.06, 0.05), m["trim"])
        b.box((ux, yc, S - 0.05), (0.06, wh, 0.05), m["trim"])

    # Vertical brick corner & divider strips strictly inside +/-3.75 m
    for px, pw in ((-3.58, 0.34), (-2.12, 0.24), (3.58, 0.34)):
        b.box((px, (FLOOR2_Y + 0.18 + 11.10) / 2.0, S + 0.03), (pw, 11.10 - (FLOOR2_Y + 0.18), 0.08), m["brick_shade"])

    # Bracketed painted-wood cornice strictly within +/-3.75 m (11.55 m) & off-centre crest (12.02 m)
    b.box((0.0, 11.34, S + 0.18), (WX, 0.28, 0.44), m["trim"], solid=True)
    b.box((0.0, 11.02, S + 0.08), (WX, 0.12, 0.20), m["trim"])
    for bx in [-3.44 + 0.86 * k for k in range(9)]:
        b.box((bx, 11.18, S + 0.15), (0.12, 0.24, 0.24), m["trim"])
    b.box((0.0, PARAPET_Y + 0.05, S - 0.03), (WX, 0.10, 0.34), m["slate"])

    CREST_X = -0.56
    b.box((CREST_X, 11.77, S - 0.04), (3.40, 0.38, 0.30), m["brick_paint"], solid=True)
    b.box((CREST_X, 11.98, S - 0.03), (3.54, 0.08, 0.36), m["slate"])

    # --- 4. Walkable Shop Interior, Slabs, West Chimney & Open Rear Alley Door (-Z) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    b.box((-3.05, (ROOF_Y + 11.95) / 2.0, -7.80), (0.68, 11.95 - ROOF_Y, 0.68), m["brick_party"], solid=True)
    b.box((-3.05, 11.98, -7.80), (0.78, 0.08, 0.78), m["slate"])

    # Interior sales counter & bookcases along west wall, leaving wide clear east walk-through aisle
    b.box((-2.72, FLOOR_Y + 0.48, 3.20), (0.90, 0.96, 7.60), m["counter"], solid=True)
    b.box((-2.92, FLOOR_Y + 0.94, -3.40), (0.58, 1.88, 5.20), m["shelf"], solid=True)
    b.wall("x", -8.60, W + T, E - T, FLOOR2_Y - 0.24, m["plaster"],
           gaps=[(0.95, 1.85, FLOOR_Y, FLOOR_Y + 2.36)], thick=0.20, bottom=FLOOR_Y)

    # Rear alley wall (-Z = -15.00): open 1.25 x 2.24 m walk-in delivery door + upper windows
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_party"],
           gaps=[(1.05, 1.25, FLOOR_Y, FLOOR_Y + 2.24), (-1.75, 1.25, 1.30, 2.75)],
           thick=T, bottom=FLOOR_Y)
    b.box((-1.75, 2.025, N + T / 2.0), (1.25, 1.45, 0.06), m["glass"])
    b.hit((-1.75, 2.025, N + T / 2.0), (1.25, 1.45, 0.15))
    b.box((-1.75, 1.24, N - 0.03), (1.40, 0.12, 0.12), m["slate"])
    b.box((1.05 + 0.56, FLOOR_Y + 1.10, N + T + 0.54), (0.06, 2.20, 1.04), m["door"])
    b.box((1.05, FLOOR_Y / 2.0, N - 0.45), (1.70, FLOOR_Y, 0.90), m["concrete"], solid=True)

    alley_xs = (-1.95, 1.35)
    for yb, yt, wy0, wy1 in ((FLOOR2_Y, FLOOR3_Y, 4.85, 6.70), (FLOOR3_Y, ROOF_Y + 0.28, 8.50, 10.25)):
        b.wall("x", N + T / 2.0, W, E, yt, m["brick_party"],
               gaps=[(x, 1.20, wy0, wy1) for x in alley_xs], thick=T, bottom=yb)
        for ux in alley_xs:
            b.box((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (1.20, wy1 - wy0, 0.06), m["glass"])
            b.hit((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (1.20, wy1 - wy0, 0.15))
            b.box((ux, wy0 - 0.06, N - 0.03), (1.36, 0.12, 0.12), m["slate"])

    notes = (
        "Three-storey 1902 painted-brick narrow shopfront with projecting wood bay (7.50 x 30.00 m, "
        "flat blank side party walls at +/-3.75 m, cornice 11.55 m, off-centre crest 12.02 m). "
        "West apartment stair door, wide west-centre display window, east-side recessed walk-in shop "
        "entrance, projecting wood-framed second-floor bay window, three unequal third-floor sash "
        "windows, walkable narrow shop interior, and open rear alley delivery door. "
        "Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_narrow_e", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_narrow_e", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 5.8, 0.0)))


if __name__ == "__main__":
    build()
