"""Oxgate Beepis neighbourhood two-storey housing office and repair-van maintenance wing (oxgate_housing_office).

Asymmetrical small-town American company-town rental office and trades workshop (~23.0 x 14.9 m, +Z Mill Street front):
  * East two-storey red-brick and Indiana-limestone office block (parapet 7.75 m, stepped front-east
    company header to 8.45 m) with a projecting limestone-column front entry porch (+Z), open double
    front doors, brass night-rent drop box, blank company sign_panel fascia, and two tiers of office
    windows.
  * Step-free walkable terrazzo ground-floor rent lobby with oak-and-brass rent payment counter and
    teller wickets, tenant waiting bench, steel ledger filing cabinets, walkable east flight of stairs
    up to the second-floor estate clerks' gallery, and an open rear dispatch door (-Z).
  * Set-back one-storey west (-X) tradesmen's plumbing and carpentry repair wing opening onto the rear
    repair-van parking lot (-Z) through a wide 3.20 x 3.10 m roll-up van-loading bay under a steel
    canopy hood, stocked with pipe racks, paint cans, and spare house window sashes (strictly <= 28 x 18 m).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_company": "#8f3f2f",
    "limestone": "#cfc6b2",
    "beepis_gold": "#d99e2b",
    "block_paint": "#d8d1c0",
    "roof_tar": "#363a40",
    "concrete": "#98948c",
    "terrazzo": "#cfc9bc",
    "oak_wood": "#7c5433",
    "wood_dark": "#523620",
    "brass": "#c99b38",
    "cabinet_green": "#355943",
    "steel_galv": "#8e97a0",
    "steel_dark": "#2a2f35",
    "plaster": "#ebe6da",
    "glass": "#2c4454",
    "bulb_warm": "#fff1bd",
    "sign_panel": "#f4f0e4",
}

FLOOR_Y = 0.04
FL2_Y = 3.90
T = 0.30


def build():
    oc.reset()
    shiny = ("glass", "brass", "beepis_gold", "steel_galv", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_housing_office")
    b.first = m["brick_company"]

    # Footprint strictly inside 28.0 x 18.0 m (overall ~22.9 x 14.8 m):
    # East 2-storey brick rent office: x = -4.50 .. +10.90 (15.40 m), z = -6.50 .. +5.50 (12.00 m), h2 = 7.70 m
    # Front-east entry portico (+Z):   x = +1.40 .. +5.40 (4.00 m),  z = +5.50 .. +6.95 (1.45 m)
    # West 1-storey repair-van wing:   x = -11.50 .. -4.50 (7.00 m), z = -7.00 .. +3.10 (10.10 m), h1 = 4.15 m
    xw0, xm, xe1 = -11.50, -4.50, 10.90
    zo0, zo1 = -6.50, 5.50
    zw0, zw1 = -7.00, 3.10
    h1, h2 = 4.15, 7.70

    # --- 1. Sunken Footings (y <= 0.00) & Step-Free Walkable Ground Floors ---
    b.box((3.20, -0.24, -0.50), (15.44, 0.48, 12.04), m["limestone"], solid=True)
    b.box((-8.00, -0.22, -1.95), (7.04, 0.44, 10.14), m["concrete"], solid=True)
    b.box((3.40, -0.20, 6.22), (4.04, 0.40, 1.48), m["limestone"], solid=True)

    b.box((3.20, FLOOR_Y / 2.0, -0.50), (15.32, FLOOR_Y, 11.92), m["terrazzo"], solid=True)
    b.box((-8.00, FLOOR_Y / 2.0, -1.95), (6.94, FLOOR_Y, 10.04), m["concrete"], solid=True)
    b.box((3.40, 0.02, 6.22), (4.04, 0.04, 1.48), m["limestone"], solid=True)
    b.box((-8.00, 0.02, zw0 - 0.48), (4.40, 0.04, 0.96), m["concrete"], solid=True)
    b.box((3.80, 0.02, zo0 - 0.50), (2.40, 0.04, 0.98), m["concrete"], solid=True)

    # Second-floor slab inside 2-storey office (x = -4.20 .. +10.60, leaving stairwell void at x = +8.80..+10.55, z = -3.60..+2.80!)
    b.box((2.15, FL2_Y - 0.09, -0.50), (12.66, 0.18, 11.36), m["oak_wood"], solid=True)
    b.box((9.55, FL2_Y - 0.09, 4.00), (2.14, 0.18, 2.36), m["oak_wood"], solid=True)
    b.box((9.55, FL2_Y - 0.09, -5.00), (2.14, 0.18, 2.36), m["oak_wood"], solid=True)

    # Ceilings
    b.box((3.20, h2 - 0.12, -0.50), (14.76, 0.10, 11.36), m["plaster"], solid=True)
    b.box((-8.00, h1 - 0.10, -1.95), (6.40, 0.10, 9.50), m["plaster"], solid=True)

    # --- 2. East Two-Storey Red-Brick & Limestone Rent Office Walls ---
    # Front (+Z at zo1 = +5.50):
    #   Ground floor: wide rent-office windows (-1.40, +7.65) + open double doors (+3.40, 1.70 x 2.42 m)
    #   Second floor: four tall 6-over-6 sash office windows (-2.20, +1.50, +5.20, +8.65)
    b.wall("x", zo1 - T / 2.0, xm, xe1, h2, m["brick_company"],
           gaps=[
               (-1.45, 3.30, 0.78, 2.58),
               (3.40, 1.70, 0.00, 2.42),
               (7.65, 3.10, 0.78, 2.58),
               (-2.15, 1.55, 4.70, 6.48),
               (1.55, 1.55, 4.70, 6.48),
               (5.25, 1.55, 4.70, 6.48),
               (8.65, 1.55, 4.70, 6.48),
           ],
           thick=T, bottom=FLOOR_Y)

    # Ground-floor windows & mullions + brass night RENT DROP box beside entrance
    for wx_g, ww_g in ((-1.45, 3.30), (7.65, 3.10)):
        b.box((wx_g, 1.68, zo1 - T / 2.0), (ww_g - 0.06, 1.76, 0.06), m["glass"], solid=True)
        b.box((wx_g, 0.73, zo1 + 0.04), (ww_g + 0.18, 0.10, 0.14), m["limestone"])
        b.box((wx_g, 2.64, zo1 + 0.04), (ww_g + 0.18, 0.12, 0.12), m["limestone"])
        b.box((wx_g, 1.68, zo1 - 0.04), (0.07, 1.76, 0.08), m["limestone"])
    # Brass night-rent payment slot beside front door
    b.box((1.95, 1.32, zo1 + 0.04), (0.36, 0.46, 0.08), m["brass"])

    # Upper-floor windows with limestone sills & lintels
    for wx_u in (-2.15, 1.55, 5.25, 8.65):
        b.box((wx_u, 5.59, zo1 - T / 2.0), (1.49, 1.74, 0.06), m["glass"], solid=True)
        b.box((wx_u, 4.65, zo1 + 0.04), (1.74, 0.10, 0.14), m["limestone"])
        b.box((wx_u, 6.54, zo1 + 0.04), (1.74, 0.12, 0.12), m["limestone"])
        b.box((wx_u, 5.59, zo1 - 0.04), (1.48, 0.05, 0.06), m["limestone"])

    # Open oak-and-glass front double doors swung inward + projecting limestone entry portico
    for side in (-1, 1):
        b.box((3.40 + side * 0.79, 1.18, zo1 - T - 0.42), (0.06, 2.30, 0.80), m["oak_wood"], solid=True)
    for px_p in (1.68, 5.12):
        b.box((px_p, 1.48, 6.72), (0.34, 2.88, 0.34), m["limestone"], solid=True)
    b.box((3.40, 3.06, 6.24), (4.16, 0.30, 1.56), m["limestone"], solid=True)
    b.box((3.40, 3.26, 6.24), (3.92, 0.12, 1.42), m["roof_tar"], solid=True)
    # Blank front portico sign_panel & company gold frieze band across building front
    b.box((3.40, 3.06, 7.04), (3.40, 0.20, 0.04), m["sign_panel"])
    b.box((3.20, 3.72, zo1 + 0.04), (15.44, 0.34, 0.08), m["limestone"])
    b.box((-0.60, 3.72, zo1 + 0.09), (6.40, 0.24, 0.04), m["beepis_gold"])
    b.box((-0.60, 3.72, zo1 + 0.12), (5.90, 0.18, 0.03), m["sign_panel"])

    # Stepped asymmetric front-east corner parapet crest (x = +5.20 .. +10.90 rising to 8.38 m with company plaque!)
    b.box((8.05, 8.04, zo1 - T / 2.0), (5.70, 0.68, T), m["brick_company"], solid=True)
    b.box((8.05, 8.44, zo1 - 0.10), (5.84, 0.14, 0.38), m["limestone"], solid=True)
    b.box((8.05, 7.98, zo1 + 0.05), (3.60, 0.44, 0.08), m["beepis_gold"])
    b.box((8.05, 7.98, zo1 + 0.10), (3.36, 0.30, 0.03), m["sign_panel"])

    # East (+X at xe1 = +10.90) two-storey brick wall with ground & upper windows
    b.wall("z", xe1 - T / 2.0, zo0 + T, zo1 - T, h2, m["brick_company"],
           gaps=[
               (-3.20, 1.50, 0.92, 2.45),
               (2.20, 1.50, 0.92, 2.45),
               (-3.20, 1.50, 4.70, 6.45),
               (2.20, 1.50, 4.70, 6.45),
           ],
           thick=T, bottom=FLOOR_Y)
    for wz_e in (-3.20, 2.20):
        for wy_e, wh_e in ((1.685, 1.49), (5.575, 1.71)):
            b.box((xe1 - T / 2.0, wy_e, wz_e), (0.06, wh_e, 1.44), m["glass"], solid=True)
            b.box((xe1 + 0.04, wy_e - wh_e * 0.5 - 0.05, wz_e), (0.14, 0.10, 1.68), m["limestone"])

    # Rear (-Z at zo0 = -6.50): open rear dispatch walk-in door at x = +3.80 (1.30 x 2.26 m) + ground/upper windows
    b.wall("x", zo0 + T / 2.0, xm, xe1, h2, m["brick_company"],
           gaps=[
               (-1.40, 1.60, 0.95, 2.45),
               (3.80, 1.30, 0.00, 2.26),
               (7.80, 1.60, 0.95, 2.45),
               (-1.40, 1.55, 4.70, 6.45),
               (3.80, 1.55, 4.70, 6.45),
               (7.80, 1.55, 4.70, 6.45),
           ],
           thick=T, bottom=FLOOR_Y)
    for wx_r in (-1.40, 7.80):
        b.box((wx_r, 1.70, zo0 + T / 2.0), (1.54, 1.46, 0.06), m["glass"], solid=True)
    for wx_ru in (-1.40, 3.80, 7.80):
        b.box((wx_ru, 5.575, zo0 + T / 2.0), (1.49, 1.71, 0.06), m["glass"], solid=True)
        b.box((wx_ru, 4.65, zo0 - 0.04), (1.72, 0.10, 0.14), m["limestone"])
    # Open rear dispatch door swung outward + metal rain canopy
    b.box((3.80, 2.32, zo0 - 0.04), (1.48, 0.10, 0.12), m["limestone"])
    b.beam((3.80, 2.62, zo0 - 0.02), (3.80, 2.42, zo0 - 0.78), 1.72, 0.08, m["steel_galv"])
    b.box((4.86, 1.12, zo0 - 0.08), (0.80, 2.18, 0.06), m["cabinet_green"], solid=True)

    # Shared west wall of 2-storey brick block at x = xm (-4.50):
    #   Ground-level interior doorway (z = -2.40, 1.45 x 2.28 m) into repair-van maintenance wing,
    #   plus exposed front corner stretch (z = zw1..zo1) and upper-storey west windows (y = 4.70..6.45)!
    b.wall("z", xm + T / 2.0, zo0 + T, zo1 - T, h2, m["brick_company"],
           gaps=[
               (-2.40, 1.45, 0.00, 2.28),
               (-3.60, 1.50, 4.70, 6.45),
               (1.20, 1.50, 4.70, 6.45),
           ],
           thick=T, bottom=FLOOR_Y)
    for wz_wu in (-3.60, 1.20):
        b.box((xm + T / 2.0, 5.575, wz_wu), (0.06, 1.71, 1.44), m["glass"], solid=True)
        b.box((xm - 0.04, 4.65, wz_wu), (0.14, 0.10, 1.68), m["limestone"])

    # Two-storey roof tar deck & limestone parapet coping + rooftop HVAC unit
    b.box((3.20, h2 + 0.06, -0.50), (14.96, 0.12, 11.56), m["roof_tar"], solid=True)
    for along_c, at_c, a_c, b_c in (
        ("x", zo1 - 0.12, xm - 0.06, 5.20),
        ("x", zo0 + 0.12, xm - 0.06, xe1 + 0.06),
        ("z", xm + 0.12, zo0, zo1),
        ("z", xe1 - 0.12, zo0, zo1 - 0.30),
    ):
        b.wall(along_c, at_c, a_c, b_c, h2 + 0.18, m["limestone"], thick=0.30, bottom=h2 - 0.02)
    b.box((1.20, h2 + 0.48, -2.40), (1.85, 0.72, 1.45), m["steel_galv"], solid=True)

    # --- 3. Set-Back West One-Storey Trades & Repair-Van Workshop Wing (x = -11.50 .. -4.50, z = -7.00 .. +3.10) ---
    # Front (+Z at zw1 = +3.10): shop window (-8.00) + painted buff block masonry
    b.wall("x", zw1 - T / 2.0, xw0, xm, h1, m["block_paint"],
           gaps=[(-8.00, 2.20, 1.05, 2.38)], thick=T, bottom=FLOOR_Y)
    b.box((-8.00, 1.715, zw1 - T / 2.0), (2.14, 1.29, 0.05), m["glass"], solid=True)
    b.box((-8.00, 1.01, zw1 + 0.04), (2.34, 0.08, 0.12), m["limestone"])

    # West (-X at xw0 = -11.50): two industrial steel shop windows
    b.wall("z", xw0 + T / 2.0, zw0 + T, zw1 - T, h1, m["block_paint"],
           gaps=[(-4.30, 1.80, 1.15, 2.45), (0.30, 1.80, 1.15, 2.45)], thick=T, bottom=FLOOR_Y)
    for wz_s in (-4.30, 0.30):
        b.box((xw0 + T / 2.0, 1.80, wz_s), (0.05, 1.26, 1.74), m["glass"], solid=True)

    # Rear (-Z at zw0 = -7.00, facing the repair-van parking lot!):
    #   Wide open 3.20 x 3.10 m roll-up repair-van loading bay at x = -8.00!
    b.wall("x", zw0 + T / 2.0, xw0, xm, h1, m["block_paint"],
           gaps=[(-8.00, 3.20, 0.00, 3.10)], thick=T, bottom=FLOOR_Y)
    for jx_v in (-9.66, -6.34):
        b.box((jx_v, 1.56, zw0 - 0.03), (0.14, 3.12, 0.12), m["cabinet_green"])
    b.box((-8.00, 3.16, zw0 - 0.03), (3.46, 0.14, 0.12), m["cabinet_green"])
    # Retracted sectional door inside ceiling + cantilevered rear galvanized van-loading hood & dispatch sign_panel!
    b.box((-8.00, 3.24, -5.10), (3.10, 0.08, 2.90), m["block_paint"])
    b.beam((-8.00, 3.55, zw0 - 0.02), (-8.00, 3.32, zw0 - 1.05), 3.80, 0.10, m["steel_galv"], solid=True)
    b.box((-8.00, 3.68, zw0 - 0.05), (3.60, 0.34, 0.08), m["beepis_gold"])
    b.box((-8.00, 3.68, zw0 - 0.10), (3.38, 0.22, 0.03), m["sign_panel"])

    # Flat tar roof & coping on 1-storey repair wing
    b.box((-8.00, h1 + 0.06, -1.95), (6.66, 0.12, 9.76), m["roof_tar"], solid=True)
    for along_w, at_w, a_w, b_w in (
        ("x", zw1 - 0.10, xw0, xm),
        ("x", zw0 + 0.10, xw0, xm),
        ("z", xw0 + 0.10, zw0, zw1),
    ):
        b.wall(along_w, at_w, a_w, b_w, h1 + 0.20, m["limestone"], thick=0.22, bottom=h1 - 0.02)

    # Rear repair-van yard details: stacked house-siding timber rack & two round galvanized refuse cans (no dumpsters!)
    b.box((-0.80, 0.48, zo0 - 0.46), (2.20, 0.88, 0.56), m["oak_wood"], solid=True)
    for cx_can in (5.55, 6.22):
        b.seen.disc(bl((cx_can, 0.42, zo0 - 0.50)), 0.25, 0.76, m["steel_galv"], axis="z", sides=10)
        b.seen.disc(bl((cx_can, 0.82, zo0 - 0.50)), 0.27, 0.06, m["steel_dark"], axis="z", sides=10)
        b.box((cx_can, 0.42, zo0 - 0.50), (0.34, 0.74, 0.34), m["steel_galv"], solid=True, seen=False)

    # --- 4. Walkable Interior: Rent Teller Counter, Waiting Bench, Walkable Stair to 2nd Floor & Van Parts Bay ---
    # Ground-floor rent counter (x = -3.40 .. +1.40, z = -0.60) leaving wide clear lobby & corridor x = +1.80 .. +5.40!
    b.box((-1.00, FLOOR_Y + 0.50, -0.60), (4.80, 1.00, 0.76), m["oak_wood"], solid=True)
    b.box((-1.00, FLOOR_Y + 1.03, -0.60), (4.92, 0.06, 0.86), m["wood_dark"])
    # Brass-and-glass teller wicket screen atop rent counter with two open payment windows
    for px_t in (-3.20, -1.75, -0.25, 1.20):
        b.box((px_t, FLOOR_Y + 1.42, -0.60), (0.10, 0.72, 0.10), m["brass"])
    b.box((-1.00, FLOOR_Y + 1.76, -0.60), (4.60, 0.08, 0.10), m["brass"])
    for gx_t in (-2.48, 0.48):
        b.box((gx_t, FLOOR_Y + 1.44, -0.60), (1.32, 0.62, 0.04), m["glass"])

    # Tenant oak waiting bench inside front-east window (+6.90, z = +4.45) & green ledger filing cabinets behind counter
    b.box((6.90, FLOOR_Y + 0.43, 4.45), (2.40, 0.06, 0.48), m["oak_wood"], solid=True)
    b.box((6.90, FLOOR_Y + 0.74, 4.66), (2.40, 0.52, 0.06), m["wood_dark"], solid=True)
    for lx_wb in (5.90, 7.90):
        b.box((lx_wb, FLOOR_Y + 0.22, 4.45), (0.10, 0.40, 0.44), m["wood_dark"], solid=True)
    for fx_cab in (-2.80, -1.60, -0.40):
        b.box((fx_cab, FLOOR_Y + 0.68, -4.85), (0.86, 1.36, 0.68), m["cabinet_green"], solid=True)

    # Walkable straight interior staircase along east wall (x = +9.60, rising from z = +2.65 up to z = -3.45 -> 6.10 m run
    # for 3.86 m rise = 32.3 deg slope, well inside a player body's 46 deg walkable ramp!)
    n_steps = 16
    for st_i in range(n_steps):
        sy = FLOOR_Y + (st_i + 0.5) * (FL2_Y - FLOOR_Y) / n_steps
        sz = 2.50 - st_i * (5.80 / n_steps)
        b.box((9.65, sy, sz), (1.62, (FL2_Y - FLOOR_Y) / n_steps, 0.40), m["oak_wood"])
    b.beam((9.65, FLOOR_Y + 0.02, 2.68), (9.65, FL2_Y - 0.02, -3.42), 1.62, 0.14, m["oak_wood"], solid=True, seen=False)
    # Stair balustrade rail guarding stairwell on 2nd floor
    b.box((8.78, FL2_Y + 0.48, -0.40), (0.08, 0.96, 6.20), m["wood_dark"], solid=True)
    b.beam((8.78, FLOOR_Y + 0.92, 2.65), (8.78, FL2_Y + 0.92, -3.40), 0.08, 0.08, m["wood_dark"], solid=True)

    # Two clerk desks on 2nd-floor ledger gallery
    for dx_2 in (-1.20, 3.40):
        b.box((dx_2, FL2_Y + 0.38, 1.80), (1.60, 0.76, 0.84), m["oak_wood"], solid=True)

    # West repair-van workshop interior: plumbing-pipe & spare window-sash rack along west wall (x = -10.70, z = -1.20)
    b.box((-10.72, FLOOR_Y + 0.96, -1.20), (0.76, 1.92, 4.40), m["steel_dark"], solid=True)
    for py_pipe in (0.55, 1.15, 1.72):
        b.box((-10.68, FLOOR_Y + py_pipe, -1.20), (0.68, 0.08, 4.30), m["brass"] if py_pipe < 1.0 else m["steel_galv"])
    # Tradesman's parts bench along front wall of repair wing (-8.00, z = +2.25)
    b.box((-8.00, FLOOR_Y + 0.45, 2.25), (2.80, 0.90, 0.74), m["oak_wood"], solid=True)

    # Warm interior ceiling lights
    for lx_lt, ly_lt, lz_lt in ((2.40, FL2_Y - 0.24, 2.00), (2.40, FL2_Y - 0.24, -3.20), (2.40, h2 - 0.18, 0.0), (-8.00, h1 - 0.16, -2.00)):
        b.box((lx_lt, ly_lt, lz_lt), (2.10, 0.08, 0.24), m["bulb_warm"])

    notes = (
        "Oxgate Beepis neighbourhood two-storey housing office and repair-van workshop (oxgate_housing_office, "
        "asymmetrical 22.8 x 14.7 m footprint inside 28 x 18 m site, +Z Mill Street front): two-storey company "
        "red-brick and Indiana-limestone rent office with stepped front-east company header, projecting "
        "limestone entry porch, open front double doors, brass night-rent drop slot, blank sign_panel plaques, "
        "walkable terrazzo rent-counter lobby, walkable east staircase to second-floor ledger gallery, and "
        "open rear dispatch door, joined to a set-back one-storey west plumbing and carpentry repair wing "
        "with a wide open 3.20 x 3.10 m rear van-loading bay, steel hood, and pipe racks. Solid collider: "
        "solid-colonly."
    )
    record = oc.export("oxgate_housing_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_housing_office", record["size_m"])
    return record


if __name__ == "__main__":
    build()
