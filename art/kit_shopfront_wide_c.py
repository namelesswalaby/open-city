"""Two-storey 1920s tapestry-brick and cast-stone wide shopfront (12.00 x 30.00 m).

Asymmetric Main Street commercial building with flat blank side party walls at +/-6.00 m:
- Off-centre recessed shop vestibule on the west-centre with an open walk-in double doorway,
  flanked by a smaller west display window and a wide east showroom picture window over green
  glazed bulkhead tiles, plus a separate east stair door with a half-level landing window above.
- Second floor with unequal steel-casement window groups, tapestry-brick piers with stepped
  cast-stone caps, and an off-centre stepped parapet crest over the east showroom bay (9.02 m).
- Walkable ground-floor showroom, rear stockroom partition, and open rear alley delivery door.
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
    "brick": "#7c4230",
    "brick_dark": "#5e3123",
    "cast_stone": "#ddd5c3",
    "stone_dark": "#b6ad9a",
    "tile_bulk": "#29443c",
    "glass": "#22333d",
    "transom": "#527570",
    "sign_panel": "#efe9dc",
    "roof": "#3f4347",
    "concrete": "#918f87",
    "floor": "#876949",
    "plaster": "#eae5d9",
    "counter": "#5c422c",
    "shelf": "#6e543d",
    "trim": "#2f3b40",
    "door": "#4f2a20",
}

WX, WZ = 12.00, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.30
FLOOR_Y = 0.08
FLOOR2_Y = 4.30
ROOF_Y = 7.90
PARAPET_Y = 8.45


def build():
    oc.reset()
    shiny = ("glass", "transom", "tile_bulk")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_wide_c")
    b.first = m["brick"]

    # Foundation (-0.45 .. +0.08 m) & walkable showroom floor strictly within +/-6.00 m
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Flat blank side party walls strictly flush at x = +/-6.00 m (inset 0.04 m behind +Z piers)
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.35) / 2.0, -0.02), (T, ROOF_Y + 0.35 - FLOOR_Y, WZ - 0.04), m["brick_dark"], solid=True)
        b.box((xx, (ROOF_Y + 0.35 + PARAPET_Y) / 2.0, S - 1.54), (T, PARAPET_Y - (ROOF_Y + 0.35), 3.00), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.16) / 2.0, 0.0), (0.03, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Asymmetric Ground-Floor Storefront (+Z = +15.00) ---
    # Piers: west (-6.00..-5.44), mid (-0.94..-0.46), stair divider (+4.28..+4.64), east (+5.64..+6.00)
    for px, pw in ((-5.72, 0.56), (-0.70, 0.48), (4.46, 0.36), (5.82, 0.36)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (pw, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
        b.box((px, FLOOR_Y + 0.30, S - 0.13), (pw, 0.60, 0.30), m["cast_stone"])

    # West display window (-5.44 .. -2.94, width 2.50 m)
    b.box((-4.19, FLOOR_Y + 0.30, S - 0.15), (2.50, 0.60, 0.24), m["tile_bulk"], solid=True)
    b.box((-4.19, 1.84, S - 0.15), (2.50, 2.32, 0.05), m["glass"])
    b.hit((-4.19, 1.84, S - 0.15), (2.50, 2.32, 0.14))
    b.box((-4.19, 3.34, S - 0.15), (2.50, 0.52, 0.05), m["transom"])
    b.box((-4.19, 3.04, S - 0.09), (2.54, 0.10, 0.14), m["trim"])

    # Wide East showroom picture window (-0.46 .. +4.28, width 4.74 m)
    b.box((1.91, FLOOR_Y + 0.26, S - 0.15), (4.74, 0.52, 0.24), m["tile_bulk"], solid=True)
    b.box((1.91, 1.80, S - 0.15), (4.74, 2.40, 0.05), m["glass"])
    b.hit((1.91, 1.80, S - 0.15), (4.74, 2.40, 0.14))
    b.box((1.91, 3.34, S - 0.15), (4.74, 0.52, 0.05), m["transom"])
    b.box((1.91, 3.04, S - 0.09), (4.78, 0.10, 0.14), m["trim"])
    # Asymmetric vertical mullion splitting showroom window into 3.16 m + 1.58 m panes
    b.box((2.70, 1.80, S - 0.10), (0.08, 2.42, 0.10), m["trim"])

    # Off-centre recessed shop vestibule (-2.94 .. -0.94, width 2.00 m, depth 1.35 m)
    SHOP_X = -1.94
    VES_Z = S - 1.35
    b.box((SHOP_X, FLOOR_Y + 0.015, (VES_Z + S) / 2.0), (1.96, 0.026, 1.34), m["cast_stone"])
    b.box((SHOP_X, 3.62, (VES_Z + S) / 2.0), (2.00, 0.12, 1.35), m["plaster"])
    for vx in (-2.88, -1.00):
        b.box((vx, FLOOR_Y + 0.28, (VES_Z + S) / 2.0), (0.12, 0.56, 1.32), m["tile_bulk"], solid=True)
        b.box((vx, 1.82, (VES_Z + S) / 2.0), (0.05, 2.36, 1.26), m["glass"])
        b.hit((vx, 1.82, (VES_Z + S) / 2.0), (0.12, 2.36, 1.26))
    # Open walk-in 1.84 x 2.42 m double doorway at VES_Z (header above y = 2.50)
    b.box((SHOP_X, 3.08, VES_Z), (2.02, 1.16, 0.18), m["trim"], solid=True)
    b.box((SHOP_X, 3.06, VES_Z + 0.06), (1.80, 0.72, 0.05), m["transom"])
    for sgn in (-1, 1):
        b.box((SHOP_X + sgn * 0.86, FLOOR_Y + 1.20, VES_Z - 0.48), (0.06, 2.36, 0.88), m["door"])

    # Recessed upstairs stair door on the east (+4.64 .. +5.64, shut)
    STAIR_X = 5.14
    b.box((STAIR_X, FLOOR_Y + 1.12, S - 0.20), (1.00, 2.24, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.86, S - 0.18), (1.00, 1.04, 0.05), m["glass"])
    b.box((STAIR_X, 2.36, S - 0.13), (1.04, 0.10, 0.14), m["trim"])
    b.box((STAIR_X, 3.55, S - 0.06), (0.86, 0.26, 0.18), m["cast_stone"])

    # Storefront lintel, asymmetric sign band (spanning shop portion only) & slim marquee hood
    b.box((0.0, 3.72, S - 0.04), (WX, 0.22, 0.28), m["trim"], solid=True)
    b.box((-0.58, 4.08, S + 0.04), (9.76, 0.48, 0.08), m["sign_panel"])
    b.box((STAIR_X, 4.08, S + 0.03), (0.82, 0.36, 0.06), m["cast_stone"])
    b.box((-0.58, 3.66, S + 0.22), (9.84, 0.10, 0.42), m["trim"])
    for rx in (-2.94, -0.70, 4.30):
        b.beam((rx, 3.70, S + 0.40), (rx, 4.38, S + 0.02), 0.05, 0.05, m["trim"])
    b.box((0.0, FLOOR2_Y + 0.10, S + 0.03), (WX, 0.22, 0.24), m["stone_dark"])

    # --- 2. Asymmetric Second-Floor Casement Windows & Stepped Parapet (to 9.02 m) ---
    # Four unequal window openings, including a half-level lower stair landing window on the east
    upper_gaps = [
        (-4.19, 2.10, 5.10, 7.05),
        (-1.94, 1.46, 5.10, 7.05),
        (1.88, 3.72, 5.10, 7.22),
        (5.14, 0.86, 4.72, 6.42),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=upper_gaps, thick=T, bottom=FLOOR2_Y)

    for ux, uw, wy0, wy1 in upper_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.16))
        b.box((ux, wy0 - 0.07, S + 0.05), (uw + 0.18, 0.14, 0.18), m["cast_stone"])
        b.box((ux, wy1 + 0.09, S + 0.04), (uw + 0.16, 0.18, 0.16), m["stone_dark"])
        b.box((ux, yc + 0.18, S - 0.06), (uw, 0.06, 0.06), m["trim"])
        if uw > 3.0:
            for mx in (-0.94, 0.0, 0.94):
                b.box((ux + mx, yc, S - 0.06), (0.07, wh, 0.06), m["trim"])
        elif uw > 1.8:
            b.box((ux, yc, S - 0.06), (0.07, wh, 0.06), m["trim"])

    # Tapestry-brick vertical piers & geometric cast-stone caps strictly inside +/-6.00 m
    for px, pw, top_h in ((-5.72, 0.56, 8.62), (-2.94, 0.40, 8.62), (-0.70, 0.46, 8.96), (4.36, 0.44, 8.96), (5.82, 0.36, 8.62)):
        b.box((px, (FLOOR2_Y + 0.22 + top_h) / 2.0, S + 0.05), (pw, top_h - (FLOOR2_Y + 0.22), 0.12), m["brick"])
        b.box((px, top_h + 0.08, S + 0.06), (pw + 0.04 if abs(px) < 5.5 else pw, 0.16, 0.18), m["cast_stone"])

    # Cast-stone parapet coping & off-centre stepped Art-Moderne tablet over east showroom (9.02 m)
    b.box((0.0, PARAPET_Y + 0.06, S - 0.04), (WX, 0.12, 0.38), m["cast_stone"])
    SHOW_MID = 1.83
    b.box((SHOW_MID, 8.70, S - 0.06), (5.10, 0.48, 0.34), m["brick"], solid=True)
    b.box((SHOW_MID, 8.96, S - 0.04), (5.20, 0.12, 0.40), m["cast_stone"])
    for rx in (SHOW_MID - 0.55, SHOW_MID, SHOW_MID + 0.55):
        b.box((rx, 8.20, S + 0.05), (0.16, 0.96, 0.10), m["cast_stone"])
    b.box((-4.19, 7.75, S + 0.04), (0.42, 0.42, 0.08), m["cast_stone"])

    # --- 3. Walkable Shop Interior, Floor Slabs, Roof Details & Rear Alley Door (-Z) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    # Asymmetric rooftop skylight kerb and brick flue chimney on west rear
    b.box((1.55, ROOF_Y + 0.28, -1.80), (2.40, 0.34, 3.20), m["stone_dark"], solid=True)
    b.box((1.55, ROOF_Y + 0.48, -1.80), (2.24, 0.08, 3.04), m["glass"])
    b.box((-5.15, (ROOF_Y + 8.98) / 2.0, N + 1.10), (0.76, 8.98 - ROOF_Y, 0.76), m["brick_dark"], solid=True)
    b.box((-5.15, 9.00, N + 1.10), (0.86, 0.08, 0.86), m["cast_stone"])

    # Interior sales counter on west wall + low showroom display islands + rear stockroom partition
    b.box((-4.65, FLOOR_Y + 0.50, 2.20), (1.00, 1.00, 7.40), m["counter"], solid=True)
    b.box((2.10, FLOOR_Y + 0.44, 6.20), (2.40, 0.88, 1.20), m["shelf"], solid=True)
    b.box((4.85, FLOOR_Y + 0.92, -1.20), (0.65, 1.84, 6.20), m["shelf"], solid=True)
    b.wall("x", -8.20, W + T, E - T, FLOOR2_Y - 0.24, m["plaster"],
           gaps=[(0.80, 2.20, FLOOR_Y, FLOOR_Y + 2.42)], thick=0.22, bottom=FLOOR_Y)

    # Rear alley wall (-Z = -15.00): open 1.55 x 2.30 m walk-in delivery door + asymmetric windows
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(1.15, 1.55, FLOOR_Y, FLOOR_Y + 2.30), (-3.30, 1.45, 1.30, 2.75), (4.10, 1.10, 1.45, 2.75)],
           thick=T, bottom=FLOOR_Y)
    for ax, aw, ay, ah in ((-3.30, 1.45, 2.025, 1.45), (4.10, 1.10, 2.10, 1.30)):
        b.box((ax, ay, N + T / 2.0), (aw, ah, 0.06), m["glass"])
        b.hit((ax, ay, N + T / 2.0), (aw, ah, 0.16))
        b.box((ax, ay - ah / 2.0 - 0.06, N - 0.03), (aw + 0.16, 0.12, 0.12), m["cast_stone"])
    b.box((1.15 + 0.70, FLOOR_Y + 1.15, N + T + 0.66), (0.06, 2.26, 1.28), m["door"])
    b.box((1.15, FLOOR_Y / 2.0, N - 0.48), (2.05, FLOOR_Y, 0.96), m["concrete"], solid=True)

    alley_2f = [(-3.75, 1.35, 5.15, 6.95), (-0.45, 1.35, 5.15, 6.95), (3.35, 1.65, 5.15, 6.95)]
    b.wall("x", N + T / 2.0, W, E, ROOF_Y + 0.35, m["brick_dark"], gaps=alley_2f, thick=T, bottom=FLOOR2_Y)
    for ux, uw, wy0, wy1 in alley_2f:
        b.box((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (uw, wy1 - wy0, 0.06), m["glass"])
        b.hit((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (uw, wy1 - wy0, 0.16))
        b.box((ux, wy0 - 0.06, N - 0.03), (uw + 0.16, 0.12, 0.12), m["cast_stone"])

    notes = (
        "Two-storey 1920s tapestry-brick and cast-stone wide shopfront (12.00 x 30.00 m, "
        "flat blank side party walls at +/-6.00 m, stepped east parapet crest 9.02 m). "
        "Off-centre recessed shop vestibule with open walk-in double doorway, wide east showroom "
        "window over green glazed tile bulkhead, east stair door with half-level landing window, "
        "walkable showroom interior, and open rear alley delivery door. Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_wide_c", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_wide_c", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 4.5, 0.0)))


if __name__ == "__main__":
    build()
