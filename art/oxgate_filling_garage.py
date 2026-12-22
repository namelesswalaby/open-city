"""Oxgate Main at the mile road rear repair garage and covered tow-truck berth (oxgate_filling_garage).

Asymmetrical small-town American mechanic's repair shop and tow-truck shelter (~24.0 x 13.6 m, +Z yard front):
  * West-center painted cinder-block two-bay repair shop under a corrugated gable roof and ridge
    ventilator, featuring an open high-clearance west wrecker bay (4.20 x 3.85 m), an adjacent closed
    glazed sectional repair bay, an open walk-in mechanic's door (+Z), and an open rear yard door (-Z).
  * Walkable shop floor holding an orange steel I-beam engine-hoist gantry, mechanic's workbench with
    vise, blue horizontal air-compressor tank, and steel parts shelving.
  * Attached east (+X) high-clearance open-front covered tow-truck parking berth ("the tow truck lives
    behind") under a sloped galvanized roof with blank dispatch sign_panel fascia, safety-yellow column
    guards, wheel chock stop, tow-chain wall rack, and stacked orange recovery cones (strictly <= 30 x 18 m).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block_grey": "#cfc9bc",
    "band_orange": "#c94e23",
    "trim_teal": "#1f5a63",
    "roof_galv": "#747d86",
    "door_panel": "#ded9ce",
    "concrete": "#96928a",
    "floor_oil": "#7d7a73",
    "hoist_orange": "#d96220",
    "comp_blue": "#2b5e8a",
    "safety_yellow": "#e0ab26",
    "steel_dark": "#2b3036",
    "chrome": "#bcc4cc",
    "glass": "#2c4352",
    "bulb_warm": "#fff0b8",
    "sign_panel": "#f3efe2",
}

FLOOR_Y = 0.04
T = 0.28


def build():
    oc.reset()
    shiny = ("glass", "chrome", "roof_galv", "hoist_orange", "comp_blue", "safety_yellow", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_filling_garage")
    b.first = m["block_grey"]

    # Footprint strictly inside 30.0 x 18.0 m (overall ~24.0 x 13.5 m):
    # Enclosed two-bay shop: x = -11.80 .. +4.40 (16.20 m), z = -6.10 .. +5.30 (11.40 m), eaves 4.55 m
    # Covered east tow-truck berth: x = +4.40 .. +11.60 (7.20 m), z = -5.70 .. +4.90 (10.60 m), roof 4.38 -> 3.68 m
    x0, x1, x2 = -11.80, 4.40, 11.60
    z0, z1 = -6.10, 5.30
    zt0, zt1 = -5.70, 4.90
    h_shop = 4.55

    # --- 1. Sunken Footings (y <= 0.00) & Step-Free Walkable Concrete Floors ---
    b.box((-3.70, -0.22, -0.40), (16.24, 0.44, 11.44), m["concrete"], solid=True)
    b.box((8.00, -0.20, -0.40), (7.24, 0.40, 10.64), m["concrete"], solid=True)
    b.box((-7.80, -0.16, 6.00), (5.10, 0.32, 1.36), m["concrete"], solid=True)

    b.box((-3.70, FLOOR_Y / 2.0, -0.40), (16.14, FLOOR_Y, 11.34), m["floor_oil"], solid=True)
    b.box((8.00, FLOOR_Y / 2.0, -0.40), (7.20, FLOOR_Y, 10.60), m["concrete"], solid=True)
    b.box((-7.80, 0.02, 6.00), (5.10, 0.04, 1.36), m["concrete"], solid=True)
    b.box((2.35, 0.02, 5.82), (2.20, 0.04, 1.00), m["concrete"], solid=True)
    b.box((-4.40, 0.02, z0 - 0.52), (2.20, 0.04, 1.00), m["concrete"], solid=True)

    b.box((-3.70, h_shop - 0.12, -0.40), (15.56, 0.10, 10.76), m["door_panel"], solid=True)

    # --- 2. Enclosed Two-Bay Cinder-Block Repair Shop Walls ---
    # Front (+Z at z1 = +5.30):
    #   * Open high-clearance Bay 1 at x = -7.80 (4.20 x 3.82 m)
    #   * Closed sectional Bay 2 opening at x = -1.90 (3.60 x 3.35 m, filled with ribbed sectional door + window row!)
    #   * Open walk-in mechanic's steel door at x = +2.35 (1.30 x 2.28 m)
    b.wall("x", z1 - T / 2.0, x0, x1, h_shop, m["block_grey"],
           gaps=[
               (-7.80, 4.20, 0.00, 3.82),
               (-1.90, 3.60, 0.00, 3.35),
               (2.35, 1.30, 0.00, 2.28),
           ],
           thick=T, bottom=FLOOR_Y)

    # Bay 1 (-7.80): teal steel jambs + retracted overhead sectional door inside
    for jx1 in (-9.96, -5.64):
        b.box((jx1, 1.94, z1 + 0.03), (0.14, 3.86, 0.12), m["trim_teal"])
    b.box((-7.80, 3.90, z1 + 0.03), (4.46, 0.14, 0.12), m["trim_teal"])
    b.box((-7.80, 3.96, 2.85), (4.10, 0.08, 3.60), m["door_panel"])

    # Bay 2 (-1.90): closed cream ribbed sectional door with glazed eye-level lites!
    for jx2 in (-3.76, -0.04):
        b.box((jx2, 1.70, z1 + 0.03), (0.14, 3.38, 0.12), m["trim_teal"])
    b.box((-1.90, 3.42, z1 + 0.03), (3.86, 0.14, 0.12), m["trim_teal"])
    b.box((-1.90, 1.69, z1 - T / 2.0), (3.56, 3.32, 0.10), m["door_panel"], solid=True)
    for ry_rib in (0.68, 1.34, 2.68):
        b.box((-1.90, ry_rib, z1 - 0.06), (3.54, 0.04, 0.04), m["steel_dark"])
    for wx_p in (-3.00, -1.90, -0.80):
        b.box((wx_p, 2.02, z1 - 0.06), (0.86, 0.44, 0.05), m["glass"])

    # Open front walk-in personnel door (+2.35) swung inward + burnt-orange shop stripe & sign_panel
    for jxp in (1.66, 3.04):
        b.box((jxp, 1.16, z1 + 0.03), (0.09, 2.30, 0.10), m["trim_teal"])
    b.box((2.35, 2.33, z1 + 0.03), (1.48, 0.10, 0.10), m["trim_teal"])
    b.box((2.94, 1.12, z1 - T - 0.42), (0.06, 2.18, 0.78), m["trim_teal"], solid=True)

    b.box((-3.70, 4.18, z1 + 0.03), (16.24, 0.24, 0.05), m["band_orange"])
    b.box((-1.80, 4.02, z1 + 0.06), (5.80, 0.52, 0.08), m["trim_teal"])
    b.box((-1.80, 4.02, z1 + 0.11), (5.56, 0.38, 0.03), m["sign_panel"])

    # Rear (-Z at z0 = -6.10): open rear door at x = -4.40 (1.25 x 2.22 m) + two industrial steel sash windows
    b.wall("x", z0 + T / 2.0, x0, x1, h_shop, m["block_grey"],
           gaps=[
               (-8.60, 2.20, 1.15, 2.55),
               (-4.40, 1.25, 0.00, 2.22),
               (0.60, 2.20, 1.15, 2.55),
           ],
           thick=T, bottom=FLOOR_Y)
    for wx_r in (-8.60, 0.60):
        b.box((wx_r, 1.85, z0 + T / 2.0), (2.14, 1.36, 0.05), m["glass"], solid=True)
    b.box((-4.40, 2.28, z0 - 0.04), (1.44, 0.10, 0.12), m["steel_dark"])
    b.box((-3.38, 1.10, z0 - 0.08), (0.76, 2.14, 0.06), m["trim_teal"], solid=True)

    # West (-X at x0 = -11.80) wall with two high shop windows & East (+X at x1 = +4.40) wall with open door into tow berth!
    b.wall("z", x0 + T / 2.0, z0 + T, z1 - T, h_shop, m["block_grey"],
           gaps=[(-3.10, 2.20, 1.15, 2.55), (1.90, 2.20, 1.15, 2.55)], thick=T, bottom=FLOOR_Y)
    for wz_w in (-3.10, 1.90):
        b.box((x0 + T / 2.0, 1.85, wz_w), (0.05, 1.36, 2.14), m["glass"], solid=True)

    b.wall("z", x1 - T / 2.0, z0 + T, z1 - T, h_shop, m["block_grey"],
           gaps=[(1.60, 1.30, 0.00, 2.25)], thick=T, bottom=FLOOR_Y)

    # Corrugated galvanized gable roof (ridge along X) + off-center galvanized ridge ventilator hood!
    b.gable((-3.70, h_shop, -0.40), (16.76, 11.96), 1.30, m["roof_galv"], ridge="x", ends=m["block_grey"])
    b.box((-5.40, 6.02, -0.40), (1.45, 0.62, 1.10), m["roof_galv"], solid=True)
    b.box((-5.40, 6.36, -0.40), (1.62, 0.10, 1.26), m["steel_dark"])

    # --- 3. East High-Clearance Open-Front Covered Tow-Truck Berth (x = +4.40 .. +11.60) ---
    # Three steel H-columns along east edge (x = +11.38, height 3.66 m) with yellow concrete & pipe impact guards!
    for pz_t in (zt0 + 0.22, -0.40, zt1 - 0.22):
        b.box((11.38, 1.86, pz_t), (0.18, 3.64, 0.18), m["steel_dark"], solid=True)
        b.box((11.38, 0.50, pz_t), (0.30, 0.92, 0.30), m["safety_yellow"], solid=True)
    # Rear windbreak half-wall behind tow-truck berth (z = zt0 + 0.12, height 1.85 m) + yellow wheel-stop chock
    b.wall("x", zt0 + 0.14, x1, 11.30, 1.85, m["block_grey"], thick=0.22, bottom=FLOOR_Y)
    b.box((8.00, FLOOR_Y + 0.10, -4.15), (3.10, 0.18, 0.24), m["safety_yellow"], solid=True)

    # Longitudinal steel header beam & sloped corrugated tin roof over tow-truck berth (4.36 -> 3.66 m, 3.66 m clear!)
    b.box((11.38, 3.62, -0.40), (0.20, 0.18, 10.56), m["steel_dark"], solid=True)
    b.slab(
        [(x1 - 0.04, zt0 - 0.24), (x2 + 0.26, zt0 - 0.24), (x2 + 0.26, zt1 + 0.28), (x1 - 0.04, zt1 + 0.28)],
        3.66,
        4.48,
        m["roof_galv"],
        solid=True,
        top_y=[4.48, 3.78, 3.78, 4.48],
        bottom_y=[4.34, 3.66, 3.66, 4.34],
    )
    # Blank TOWING / WRECKER SERVICE fascia sign_panel across front eave of tow-truck berth + floodlight!
    b.beam((4.65, 4.40, zt1 + 0.30), (11.50, 3.74, zt1 + 0.30), 0.10, 0.38, m["band_orange"])
    b.beam((5.40, 4.33, zt1 + 0.36), (10.75, 3.81, zt1 + 0.36), 0.04, 0.24, m["sign_panel"])
    b.box((7.90, 4.18, zt1 + 0.42), (0.44, 0.18, 0.16), m["bulb_warm"])

    # Heavy tow-chain & recovery-hook wall rack along shared wall inside tow berth (x = +4.54, z = -1.60) + orange cones
    b.box((4.54, 1.55, -1.60), (0.16, 0.14, 2.40), m["steel_dark"])
    for cz_ch in (-2.40, -1.60, -0.80):
        b.beam((4.58, 1.50, cz_ch), (4.62, 0.55, cz_ch + 0.06), 0.07, 0.07, m["safety_yellow"])
    # Three nested orange recovery traffic cones beside front-east tow berth column (x = +10.82, z = +3.95)
    b.box((10.82, FLOOR_Y + 0.03, 3.95), (0.44, 0.05, 0.44), m["steel_dark"], solid=True)
    b.seen.lathe((10.82, -3.95), [(FLOOR_Y + 0.05, 0.17), (FLOOR_Y + 0.72, 0.05)], 8, m["band_orange"])

    # --- 4. Walkable Shop Interior: Orange Engine-Hoist Gantry, Workbench, Air Compressor & Rear Oil Drums ---
    # Orange steel A-frame overhead chain-hoist gantry spanning Bay 1 at z = -2.20 (clear headroom 3.45 m!)
    for gx_h in (-10.15, -5.45):
        b.box((gx_h, FLOOR_Y + 1.76, -2.20), (0.16, 3.52, 0.16), m["hoist_orange"], solid=True)
        b.box((gx_h, FLOOR_Y + 0.08, -2.20), (0.24, 0.12, 1.30), m["hoist_orange"], solid=True)
    b.box((-7.80, FLOOR_Y + 3.56, -2.20), (4.92, 0.22, 0.18), m["hoist_orange"], solid=True)
    b.box((-7.45, FLOOR_Y + 3.38, -2.20), (0.36, 0.24, 0.26), m["steel_dark"])

    # Heavy steel mechanic's workbench along west wall (-11.10, z = +0.80) + blue air-compressor tank (-11.05, z = -4.30)
    b.box((-11.05, FLOOR_Y + 0.46, 0.80), (0.82, 0.92, 2.80), m["steel_dark"], solid=True)
    b.box((-11.05, FLOOR_Y + 0.95, 0.80), (0.88, 0.06, 2.88), m["door_panel"])
    b.seen.disc(bl((-11.00, FLOOR_Y + 0.46, -4.30)), 0.34, 1.45, m["comp_blue"], axis="y", sides=10)
    b.box((-11.00, FLOOR_Y + 0.88, -4.15), (0.38, 0.34, 0.44), m["steel_dark"], solid=True)
    b.box((-11.00, FLOOR_Y + 0.44, -4.30), (0.48, 0.84, 1.40), m["comp_blue"], solid=True, seen=False)

    # Parts shelving along rear-east interior wall (x = +1.40, z = -5.45), leaving clear walk aisle front to back!
    b.box((1.40, FLOOR_Y + 1.05, -5.42), (3.80, 2.10, 0.62), m["steel_dark"], solid=True)
    for sy_sh in (0.60, 1.20, 1.80):
        b.box((1.40, FLOOR_Y + sy_sh, -5.40), (3.66, 0.06, 0.58), m["chrome"])

    # Two blue waste-oil drums on rear exterior concrete pad (x = -9.20, z = z0 - 0.56, no dumpsters!)
    b.box((-9.20, 0.04, z0 - 0.56), (1.85, 0.08, 0.92), m["concrete"], solid=True)
    for dx_dr in (-9.65, -8.75):
        b.seen.disc(bl((dx_dr, 0.52, z0 - 0.56)), 0.29, 0.88, m["comp_blue"], axis="z", sides=10)
        b.box((dx_dr, 0.52, z0 - 0.56), (0.38, 0.86, 0.38), m["comp_blue"], solid=True, seen=False)

    # Interior ceiling fluorescent strips
    for lx_g in (-7.80, -1.50, 2.20):
        b.box((lx_g, h_shop - 0.18, -0.40), (0.24, 0.08, 3.20), m["bulb_warm"])

    notes = (
        "Oxgate Main at the mile road rear repair garage and tow-truck berth (oxgate_filling_garage, "
        "asymmetrical 24.0 x 13.5 m footprint inside 30 x 18 m site, +Z yard front): painted cinder-block "
        "two-bay repair shop under a corrugated galvanized gable roof and ridge ventilator, with an open "
        "4.20 x 3.82 m high-clearance west wrecker bay, adjacent closed glazed sectional bay, open front "
        "and rear walk-in doors, orange steel engine-hoist gantry, mechanic's workbench, and blue air "
        "compressor, joined to a high-clearance east open-front covered tow-truck parking berth with blank "
        "dispatch sign_panel fascia, yellow column guards, wheel stop, tow-chain rack, and recovery cones. "
        "Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_filling_garage", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_filling_garage", record["size_m"])
    return record


if __name__ == "__main__":
    build()
