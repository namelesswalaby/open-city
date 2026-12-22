"""Two-storey 1930s Vitrolite and buff-brick narrow shopfront (7.50 x 30.00 m).

Streamlined small-town diner and service shopfront with flat blank side party walls at +/-3.75 m:
- Glossy dark Vitrolite ground-floor front with stainless speed-bars, west-side recessed walk-in
  shop entrance, wide asymmetric centre-east counter window with glass-block transom band, and a
  far-east upstairs door.
- Second floor in mottled amber-buff brick with one single casement window on the west and a wide
  three-part horizontal ribbon window on the east, glazed green tile coping (8.12 m), and an
  off-centre west stepped pylon crest rising to 8.52 m.
- Walkable shop interior with east counter, rear partition, and open rear alley delivery door.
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
    "brick": "#c39b66",
    "brick_party": "#8f714a",
    "vitrolite": "#22252b",
    "steel": "#b8c0c7",
    "stone": "#dad3c3",
    "tile_cope": "#365646",
    "glass": "#20323c",
    "transom": "#6e9498",
    "sign_panel": "#f2ece0",
    "roof": "#3e4246",
    "concrete": "#918f87",
    "floor": "#948978",
    "tile": "#d8d2c5",
    "plaster": "#ece7db",
    "counter": "#5e4a38",
    "shelf": "#705944",
    "trim": "#384850",
    "door": "#4a2f26",
}

WX, WZ = 7.50, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.28
FLOOR_Y = 0.08
FLOOR2_Y = 3.95
ROOF_Y = 7.60
PARAPET_Y = 8.12


def build():
    oc.reset()
    shiny = ("vitrolite", "steel", "glass", "transom", "tile_cope")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_narrow_f")
    b.first = m["brick"]

    # Foundation (-0.45 .. +0.08 m) & walkable terrazzo-toned shop floor strictly within +/-3.75 m
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Flat blank side party walls strictly flush at x = +/-3.75 m
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.25) / 2.0, -0.02), (T, ROOF_Y + 0.25 - FLOOR_Y, WZ - 0.04), m["brick_party"], solid=True)
        b.box((xx, (ROOF_Y + 0.25 + PARAPET_Y) / 2.0, S - 1.44), (T, PARAPET_Y - (ROOF_Y + 0.25), 2.80), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.15) / 2.0, 0.0), (0.03, FLOOR2_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Streamlined 1930s Vitrolite & Brushed-Steel Ground-Floor Front (+Z = +15.00) ---
    # West Vitrolite pylon pier (-3.75 .. -2.96, width 0.79 m) with three horizontal steel speed-bars
    b.box((-3.355, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (0.79, FLOOR2_Y - FLOOR_Y, T), m["vitrolite"], solid=True)
    for sy in (0.95, 1.15, 1.35):
        b.box((-3.355, sy, S + 0.02), (0.76, 0.05, 0.05), m["steel"])
    # Stair divider pier (+2.42 .. +2.68) & east end pier (+3.46 .. +3.75)
    b.box((2.55, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (0.26, FLOOR2_Y - FLOOR_Y, T), m["vitrolite"], solid=True)
    b.box((3.605, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (0.29, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)

    # Wide centre-east counter/display window (-1.40 .. +2.42, width 3.82 m, split 2.58 + 1.24 m)
    b.box((0.51, FLOOR_Y + 0.28, S - 0.13), (3.82, 0.56, 0.24), m["vitrolite"], solid=True)
    b.box((0.51, FLOOR_Y + 0.32, S + 0.01), (3.76, 0.06, 0.04), m["steel"])
    b.box((0.51, 1.74, S - 0.14), (3.82, 2.20, 0.05), m["glass"])
    b.hit((0.51, 1.74, S - 0.14), (3.82, 2.20, 0.14))
    b.box((0.51, 3.12, S - 0.13), (3.82, 0.44, 0.06), m["transom"])
    b.box((0.51, 2.87, S - 0.08), (3.86, 0.08, 0.14), m["steel"])
    b.box((1.18, 1.74, S - 0.09), (0.07, 2.22, 0.09), m["steel"])
    for gx in (-0.75, 0.05, 0.85, 1.65):
        b.box((gx, 3.12, S - 0.09), (0.04, 0.44, 0.04), m["steel"])

    # West-side recessed walk-in shop entrance (-2.96 .. -1.40, centre -2.18, depth 1.20 m)
    SHOP_X = -2.18
    VES_Z = S - 1.20
    b.box((SHOP_X, FLOOR_Y + 0.015, (VES_Z + S) / 2.0), (1.52, 0.026, 1.18), m["tile"])
    b.box((SHOP_X, 3.36, (VES_Z + S) / 2.0), (1.56, 0.10, 1.20), m["plaster"])
    for vx in (-2.91, -1.45):
        b.box((vx, FLOOR_Y + 0.28, (VES_Z + S) / 2.0), (0.10, 0.56, 1.18), m["vitrolite"], solid=True)
        b.box((vx, 1.74, (VES_Z + S) / 2.0), (0.05, 2.20, 1.12), m["glass"])
        b.hit((vx, 1.74, (VES_Z + S) / 2.0), (0.11, 2.20, 1.12))
    # Open walk-in 1.36 x 2.32 m entrance at VES_Z
    b.box((SHOP_X, 2.90, VES_Z), (1.56, 1.00, 0.16), m["trim"], solid=True)
    b.box((SHOP_X, 2.88, VES_Z + 0.05), (1.32, 0.56, 0.05), m["transom"])
    b.box((SHOP_X - 0.62, FLOOR_Y + 1.14, VES_Z - 0.54), (0.06, 2.24, 1.04), m["door"])

    # Far-east upstairs/service door (+2.68 .. +3.46, width 0.78 m? Make +2.62..+3.46 = 0.84 m, shut)
    STAIR_X = 3.07
    b.box((STAIR_X, FLOOR_Y + 1.10, S - 0.18), (0.78, 2.20, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.80, S - 0.16), (0.78, 0.88, 0.05), m["transom"])
    b.box((STAIR_X, 2.32, S - 0.11), (0.82, 0.08, 0.13), m["trim"])

    # Vitrolite sign fascia band, proud asymmetric sign_panel & vertical stainless fin on west
    b.box((-0.14, 3.65, S - 0.06), (7.22, 0.56, 0.24), m["vitrolite"], solid=True)
    b.box((-0.25, 3.66, S + 0.07), (5.70, 0.50, 0.08), m["sign_panel"])
    b.box((0.0, 3.38, S + 0.04), (WX, 0.09, 0.24), m["trim"], solid=True)
    b.box((-3.08, 4.35, S + 0.08), (0.14, 1.70, 0.18), m["steel"])
    b.box((0.0, FLOOR2_Y + 0.06, S + 0.03), (WX, 0.14, 0.22), m["stone"])

    # --- 2. Asymmetric Second-Floor Buff-Brick Windows & West Stepped Pylon Crest (8.52 m) ---
    # West single casement (-2.18, 1.24 m) + wide east 3-part horizontal ribbon window (+1.10, 2.92 m)
    f2_gaps = [
        (-2.18, 1.24, 4.78, 6.62),
        (1.10, 2.92, 4.78, 6.62),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=f2_gaps, thick=T, bottom=FLOOR2_Y)
    for ux, uw, wy0, wy1 in f2_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.15))
        b.box((ux, wy0 - 0.07, S + 0.04), (uw + 0.16, 0.13, 0.16), m["stone"])
        b.box((ux, wy1 + 0.07, S + 0.03), (uw + 0.16, 0.14, 0.14), m["stone"])
        b.box((ux, yc + 0.18, S - 0.05), (uw, 0.06, 0.05), m["trim"])
    for mx in (-0.64, 0.64):
        b.box((1.10 + mx, 5.70, S - 0.05), (0.07, 1.84, 0.06), m["trim"])

    # Horizontal cast-stone speed band, green glazed tile coping & off-centre west pylon (8.52 m)
    b.box((0.0, 7.42, S + 0.03), (WX, 0.14, 0.16), m["stone"])
    b.box((0.0, PARAPET_Y + 0.05, S - 0.03), (WX, 0.10, 0.34), m["tile_cope"])
    PYLON_X = -2.18
    b.box((PYLON_X, 8.30, S - 0.04), (2.40, 0.32, 0.30), m["brick"], solid=True)
    b.box((PYLON_X, 8.48, S - 0.03), (2.52, 0.08, 0.36), m["tile_cope"])
    for rx in (PYLON_X - 0.36, PYLON_X, PYLON_X + 0.36):
        b.box((rx, 7.90, S + 0.04), (0.12, 0.78, 0.08), m["stone"])

    # --- 3. Walkable Diner/Service Interior, Exhaust Duct & Open Rear Alley Door (-Z) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    # Asymmetric east rooftop kitchen exhaust fan box
    b.box((1.75, ROOF_Y + 0.44, -5.40), (1.30, 0.72, 1.40), m["steel"], solid=True)

    # Interior lunch/service counter on east wall, leaving clear west aisle from front to back
    b.box((2.48, FLOOR_Y + 0.50, 2.80), (0.92, 1.00, 8.40), m["counter"], solid=True)
    b.box((3.18, FLOOR_Y + 0.90, -4.00), (0.50, 1.80, 3.80), m["shelf"], solid=True)
    b.wall("x", -8.20, W + T, E - T, FLOOR2_Y - 0.24, m["plaster"],
           gaps=[(-1.20, 1.85, FLOOR_Y, FLOOR_Y + 2.34)], thick=0.20, bottom=FLOOR_Y)

    # Rear alley wall (-Z = -15.00): open 1.25 x 2.24 m walk-in doorway + windows + exhaust riser
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_party"],
           gaps=[(-1.25, 1.25, FLOOR_Y, FLOOR_Y + 2.24), (1.75, 1.35, 1.35, 2.70)],
           thick=T, bottom=FLOOR_Y)
    b.box((1.75, 2.025, N + T / 2.0), (1.35, 1.35, 0.06), m["glass"])
    b.hit((1.75, 2.025, N + T / 2.0), (1.35, 1.35, 0.15))
    b.box((1.75, 1.29, N - 0.03), (1.50, 0.12, 0.12), m["stone"])
    b.box((-1.25 - 0.56, FLOOR_Y + 1.10, N + T + 0.54), (0.06, 2.20, 1.04), m["door"])
    b.box((-1.25, FLOOR_Y / 2.0, N - 0.45), (1.70, FLOOR_Y, 0.90), m["concrete"], solid=True)
    b.box((2.95, 5.10, N - 0.14), (0.34, 5.40, 0.28), m["steel"])

    alley_2f = [(-1.90, 1.20, 4.80, 6.55), (1.15, 1.50, 4.80, 6.55)]
    b.wall("x", N + T / 2.0, W, E, ROOF_Y + 0.25, m["brick_party"], gaps=alley_2f, thick=T, bottom=FLOOR2_Y)
    for ux, uw, wy0, wy1 in alley_2f:
        b.box((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (uw, wy1 - wy0, 0.06), m["glass"])
        b.hit((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (uw, wy1 - wy0, 0.15))
        b.box((ux, wy0 - 0.06, N - 0.03), (uw + 0.16, 0.12, 0.12), m["stone"])

    notes = (
        "Two-storey 1930s Vitrolite and buff-brick narrow shopfront (7.50 x 30.00 m, "
        "flat blank side party walls at +/-3.75 m, glazed green tile coping 8.12 m, west stepped "
        "pylon crest 8.52 m). Glossy Vitrolite storefront with stainless speed-bars, west-side "
        "recessed walk-in shop entrance, wide centre-east counter window with glass-block transom, "
        "asymmetric second-floor ribbon and casement windows, walkable diner/shop interior, and "
        "open rear alley delivery door. Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_narrow_f", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_narrow_f", record["size_m"], shots=(("front", 28, 17), ("back", 208, 17)), middle=bl((0.0, 4.2, 0.0)))


if __name__ == "__main__":
    build()
