"""Oxgate Main at the mile road owner-operated filling station and quick-lube bay (oxgate_filling_station).

Asymmetrical small-town American 1950s/1960s porcelain-enamel and brick filling station (~22.6 x 14.7 m, +Z Main front):
  * West taller painted brick and cream porcelain quick-lube bay with a wide open 3.60 x 3.35 m
    drive-in overhead doorway, hydraulic floor lift rails, rolling red mechanic's tool cabinet, and
    stacked tyres, joined to a lower projecting east plate-glass attendant's office with open front
    and rear walk-through doors, cash counter, vintage red soda cooler, and motor-oil can display rack.
  * Offset front-east steel forecourt fuel canopy (4.45 m clear height) shifted clear of the west lube
    bay approach, sheltering a raised concrete island with two cream-and-orange fuel pumps, squeegee
    stand, yellow bollards, and soffit light strips.
  * Tall front-east roadside round emblem pole sign with blank sign_panel face, plus an east-side
    cast-iron air-and-water hose pedestal (fits strictly inside 25 x 16 m front station box).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "enamel_cream": "#f0eadb",
    "enamel_orange": "#cf4f24",
    "trim_teal": "#1e5e68",
    "brick_tan": "#a87958",
    "roof_tar": "#3b3f45",
    "concrete": "#9a968e",
    "asphalt_pad": "#686a6e",
    "tile_floor": "#b8b0a0",
    "chrome": "#c2cad1",
    "steel_dark": "#2a2f35",
    "safety_yellow": "#e0ab26",
    "tool_red": "#bd2e24",
    "tyre_black": "#202226",
    "glass": "#2b4354",
    "bulb_warm": "#fff1bd",
    "sign_panel": "#f5f1e6",
}

FLOOR_Y = 0.04
T = 0.26


def add_fuel_pump(b, cx, base_y, cz, m):
    """Retro-modern small-town two-tone fuel dispenser with hose loop and top globe/header."""
    b.box((cx, base_y + 0.56, cz), (0.86, 1.12, 0.52), m["enamel_cream"], solid=True)
    b.box((cx, base_y + 1.24, cz), (0.90, 0.24, 0.56), m["enamel_orange"], solid=True)
    b.box((cx, base_y + 0.22, cz), (0.88, 0.42, 0.54), m["trim_teal"])
    for side_z in (-0.27, 0.27):
        b.box((cx, base_y + 0.82, cz + side_z), (0.58, 0.34, 0.03), m["steel_dark"])
        b.box((cx, base_y + 0.84, cz + side_z * 1.06), (0.44, 0.16, 0.02), m["sign_panel"])
    # Hanging black fuel hose on east side of dispenser
    b.beam((cx + 0.45, base_y + 1.06, cz), (cx + 0.48, base_y + 0.38, cz + 0.08), 0.04, 0.04, m["tyre_black"])


def build():
    oc.reset()
    shiny = ("glass", "chrome", "enamel_orange", "trim_teal", "bulb_warm", "safety_yellow")
    m = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_filling_station")
    b.first = m["enamel_cream"]

    # Footprint strictly inside 25.0 x 16.0 m (overall ~22.5 x 14.6 m):
    # West lube bay:       x = -11.10 .. -2.30 (8.80 m), z = -7.05 .. -0.35 (6.70 m), parapet 4.48 m
    # East glass office:   x = -2.30  .. +4.50 (6.80 m), z = -7.05 .. +0.35 (7.40 m), parapet 3.86 m
    # East fuel canopy:    x = -2.10  .. +10.50 (12.60 m), z = +1.45 .. +6.95 (5.50 m), clear 4.42 m, top 4.94 m
    # Roadside pole sign:  x = +10.55, z = +6.35, height 7.15 m
    xb0, xm, xo1 = -11.10, -2.30, 4.50
    zb0, zb1, zo1 = -7.05, -0.35, 0.35
    h_bay, h_off = 4.35, 3.72

    # --- 1. Sunken Footings (y <= 0.00) & Step-Free Walkable Floors / Forecourt Apron ---
    b.box((-6.70, -0.22, -3.70), (8.84, 0.44, 6.74), m["concrete"], solid=True)
    b.box((1.10, -0.22, -3.35), (6.84, 0.44, 7.44), m["concrete"], solid=True)
    b.box((4.20, -0.20, 4.10), (13.40, 0.40, 6.20), m["concrete"], solid=True)

    b.box((-6.70, FLOOR_Y / 2.0, -3.70), (8.74, FLOOR_Y, 6.64), m["concrete"], solid=True)
    b.box((1.10, FLOOR_Y / 2.0, -3.35), (6.74, FLOOR_Y, 7.34), m["tile_floor"], solid=True)
    # Concrete forecourt pad under fuel canopy & approach apron outside lube bay
    b.box((4.20, 0.02, 4.10), (13.40, 0.04, 6.20), m["concrete"], solid=True)
    b.box((-6.70, 0.02, 0.65), (5.20, 0.04, 1.96), m["concrete"], solid=True)

    # Interior ceilings
    b.box((-6.70, h_bay - 0.10, -3.70), (8.24, 0.10, 6.14), m["enamel_cream"], solid=True)
    b.box((1.10, h_off - 0.10, -3.35), (6.24, 0.10, 6.84), m["enamel_cream"], solid=True)

    # --- 2. West Taller Single-Bay Service & Lube Wing (x = -11.10 .. -2.30) ---
    # Front (+Z at zb1 = -0.35): wide open 3.60 x 3.32 m drive-in service bay doorway at x = -6.70!
    b.wall("x", zb1 - T / 2.0, xb0, xm, h_bay, m["enamel_cream"],
           gaps=[(-6.70, 3.60, 0.00, 3.32)], thick=T, bottom=FLOOR_Y)
    for sx_j in (-8.56, -4.84):
        b.box((sx_j, 1.68, zb1 + 0.03), (0.14, 3.36, 0.12), m["trim_teal"])
    b.box((-6.70, 3.38, zb1 + 0.03), (3.86, 0.14, 0.12), m["trim_teal"])
    # Open sectional overhead garage door retracted horizontally under bay ceiling!
    b.box((-6.70, 3.46, -2.35), (3.52, 0.08, 3.20), m["enamel_cream"])
    for gx_tr in (-8.48, -4.92):
        b.box((gx_tr, 3.46, -2.35), (0.06, 0.08, 3.30), m["steel_dark"])

    # Rear (-Z at zb0 = -7.05) & West (-X at xb0 = -11.10) tan-brick walls with steel workshop windows
    b.wall("x", zb0 + T / 2.0, xb0, xm, h_bay, m["brick_tan"],
           gaps=[(-6.70, 2.10, 1.15, 2.55)], thick=T, bottom=FLOOR_Y)
    b.box((-6.70, 1.85, zb0 + T / 2.0), (2.04, 1.36, 0.05), m["glass"], solid=True)

    b.wall("z", xb0 + T / 2.0, zb0 + T, zb1 - T, h_bay, m["brick_tan"],
           gaps=[(-3.70, 2.20, 1.15, 2.55)], thick=T, bottom=FLOOR_Y)
    b.box((xb0 + T / 2.0, 1.85, -3.70), (0.05, 1.36, 2.14), m["glass"], solid=True)

    # Interior divider wall at x = xm (-2.30) with open 1.25 x 2.25 m passway at z = -4.20 between office and bay!
    b.wall("z", xm - T / 2.0, zb0 + T, zb1 - T, h_bay, m["brick_tan"],
           gaps=[(-4.20, 1.25, 0.00, 2.25)], thick=T, bottom=FLOOR_Y)

    # Flat tar roof & porcelain cream-and-orange parapet fascia on taller west lube wing
    b.box((-6.70, h_bay + 0.06, -3.70), (8.52, 0.12, 6.42), m["roof_tar"], solid=True)
    b.box((-6.70, h_bay + 0.22, zb1 - 0.08), (8.92, 0.32, 0.24), m["enamel_orange"], solid=True)
    b.box((-6.70, h_bay + 0.22, zb1 + 0.06), (5.80, 0.22, 0.03), m["sign_panel"])
    b.box((xb0 + 0.10, h_bay + 0.18, -3.70), (0.22, 0.24, 6.76), m["enamel_orange"], solid=True)

    # --- 3. East Projecting Porcelain & Glass Attendant's Office (x = -2.30 .. +4.50, z = -7.05 .. +0.35) ---
    # Front (+Z at zo1 = +0.35): open walk-in front door (-0.85, 1.30 x 2.28) + wide corner display glass (+2.15)
    b.wall("x", zo1 - T / 2.0, xm, xo1, h_off, m["enamel_cream"],
           gaps=[
               (-0.85, 1.30, 0.00, 2.28),
               (2.25, 3.60, 0.58, 2.58),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((2.25, 1.58, zo1 - T / 2.0), (3.54, 1.96, 0.05), m["glass"], solid=True)
    b.box((2.25, 0.54, zo1 + 0.04), (3.72, 0.08, 0.12), m["chrome"])
    for mx_m in (1.05, 2.25, 3.45):
        b.box((mx_m, 1.58, zo1 + 0.02), (0.06, 1.98, 0.08), m["chrome"])
    # Open office front door swung inward
    for jx in (-1.53, -0.17):
        b.box((jx, 1.15, zo1 + 0.03), (0.08, 2.30, 0.10), m["chrome"])
    b.box((-0.85, 2.32, zo1 + 0.03), (1.44, 0.09, 0.10), m["chrome"])
    b.box((-1.44, 1.12, zo1 - T - 0.38), (0.06, 2.18, 0.72), m["chrome"], solid=True)

    # Short west return wall of projecting office nose (z = zb1 .. zo1 at x = xm)
    b.wall("z", xm + T / 2.0, zb1 - T, zo1, h_off, m["enamel_cream"], thick=T, bottom=FLOOR_Y)

    # East (+X at xo1 = +4.50): wrap-around front glass window (-1.65) + solid tan-brick rear half
    b.wall("z", xo1 - T / 2.0, zb0 + T, zo1 - T, h_off, m["enamel_cream"],
           gaps=[(-1.65, 3.20, 0.58, 2.58)], thick=T, bottom=FLOOR_Y)
    b.box((xo1 - T / 2.0, 1.58, -1.65), (0.05, 1.96, 3.14), m["glass"], solid=True)
    b.box((xo1 + 0.04, 0.54, -1.65), (0.12, 0.08, 3.32), m["chrome"])

    # Rear (-Z at zb0 = -7.05): open rear walk-through door (+2.20, 1.25 x 2.22 m) facing the tow/repair garage behind!
    b.wall("x", zb0 + T / 2.0, xm, xo1, h_off, m["brick_tan"],
           gaps=[
               (-0.35, 1.40, 1.05, 2.28),
               (2.20, 1.25, 0.00, 2.22),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((-0.35, 1.665, zb0 + T / 2.0), (1.34, 1.19, 0.05), m["glass"], solid=True)
    b.box((2.20, 2.27, zb0 - 0.04), (1.42, 0.10, 0.12), m["steel_dark"])
    b.box((3.22, 1.09, zb0 - 0.08), (0.76, 2.14, 0.06), m["trim_teal"], solid=True)

    # Teal porcelain base stripe & orange/teal top parapet fascia on office wing + blank sign_panel
    b.box((2.25, 0.28, zo1 + 0.03), (3.80, 0.44, 0.05), m["trim_teal"])
    b.box((xo1 + 0.03, 0.28, -1.65), (0.05, 0.44, 3.40), m["trim_teal"])
    b.box((1.10, h_off + 0.06, -3.35), (6.52, 0.12, 7.12), m["roof_tar"], solid=True)
    b.box((1.10, h_off + 0.24, zo1 - 0.08), (6.92, 0.34, 0.22), m["trim_teal"], solid=True)
    b.box((1.35, h_off + 0.24, zo1 + 0.05), (4.80, 0.22, 0.03), m["sign_panel"])
    b.box((xo1 - 0.08, h_off + 0.24, -3.35), (0.22, 0.34, 7.46), m["trim_teal"], solid=True)

    # --- 4. Offset Front-East Fuel Island Canopy, Two Pumps & Tall Mile-Road Pole Sign ---
    # Canopy roof deck (x = -2.10 .. +10.50, z = +1.45 .. +6.95, y = 4.44 .. 4.92 m — 4.44 m clear headroom!)
    cx_can, cz_can = 4.20, 4.20
    cw_can, cd_can = 12.60, 5.50
    b.box((cx_can, 4.68, cz_can), (cw_can, 0.46, cd_can), m["enamel_cream"], solid=True)
    b.box((cx_can, 4.82, cz_can), (cw_can + 0.10, 0.14, cd_can + 0.10), m["enamel_orange"])
    b.box((cx_can, 4.54, cz_can), (cw_can + 0.08, 0.10, cd_can + 0.08), m["trim_teal"])
    b.box((cx_can, 4.68, 6.99), (6.40, 0.22, 0.03), m["sign_panel"])

    # Raised concrete pump island (x = +0.10 .. +8.30, z = +4.20, height 0.14 m)
    b.box((4.20, 0.11, cz_can), (8.20, 0.14, 1.32), m["concrete"], solid=True)
    # Two stout steel canopy columns on the island + yellow steel U-bollards at island ends
    for px_col in (0.95, 7.45):
        b.box((px_col, 2.30, cz_can), (0.28, 4.28, 0.28), m["enamel_cream"], solid=True)
        b.box((px_col, 0.55, cz_can), (0.34, 0.76, 0.34), m["trim_teal"])
    for bx_bol in (0.32, 8.08):
        for bz_bol in (cz_can - 0.38, cz_can + 0.38):
            b.box((bx_bol, 0.50, bz_bol), (0.10, 0.72, 0.10), m["safety_yellow"], solid=True)
        b.box((bx_bol, 0.84, cz_can), (0.10, 0.10, 0.86), m["safety_yellow"], solid=True)

    # Two retro-modern fuel dispensers + central squeegee & trash cabinet
    add_fuel_pump(b, 2.45, 0.18, cz_can, m)
    add_fuel_pump(b, 5.95, 0.18, cz_can, m)
    b.box((4.20, 0.52, cz_can), (0.56, 0.70, 0.48), m["trim_teal"], solid=True)

    # Warm glowing canopy soffit light fixtures
    for lx_s in (1.40, 4.20, 7.00):
        b.box((lx_s, 4.43, cz_can), (1.70, 0.05, 0.36), m["bulb_warm"])

    # Tall front-east mile-road round porcelain pole sign (x = +11.10, z = +6.35, clear east of canopy eave!)
    sx_p, sz_p = 11.10, 6.35
    b.box((sx_p, 0.12, sz_p), (0.68, 0.48, 0.68), m["concrete"], solid=True)
    b.box((sx_p, 3.15, sz_p), (0.20, 5.80, 0.20), m["steel_dark"], solid=True)
    b.seen.disc(bl((sx_p, 6.18, sz_p)), 0.96, 0.22, m["enamel_orange"], axis="y", sides=14)
    b.seen.disc(bl((sx_p, 6.18, sz_p)), 0.80, 0.26, m["sign_panel"], axis="y", sides=14)
    b.box((sx_p, 6.18, sz_p), (1.28, 1.28, 0.20), m["enamel_orange"], solid=True, seen=False)
    # Lower price placard hung under the round sign disc
    b.box((sx_p, 4.86, sz_p), (1.36, 0.58, 0.14), m["trim_teal"], solid=True)
    b.box((sx_p, 4.86, sz_p + 0.08), (1.20, 0.42, 0.03), m["sign_panel"])
    b.box((sx_p, 4.86, sz_p - 0.08), (1.20, 0.42, 0.03), m["sign_panel"])

    # Cast-iron red FREE AIR & WATER hose stand beside east office wall (x = +5.35, z = -2.20)
    b.box((5.35, 0.02, -2.20), (0.64, 0.08, 0.64), m["concrete"], solid=True)
    b.box((5.35, 0.72, -2.20), (0.20, 1.36, 0.20), m["tool_red"], solid=True)
    b.seen.disc(bl((5.35, 1.48, -2.20)), 0.20, 0.16, m["tool_red"], axis="y", sides=10, cap=m["sign_panel"])
    b.seen.disc(bl((5.48, 0.86, -2.20)), 0.22, 0.06, m["tyre_black"], axis="x", sides=10)

    # --- 5. Walkable Interior: Office Cash Counter, Soda Chest, Oil Rack & Service-Bay Hydraulic Lift ---
    # Office counter at x = +0.55, z = -4.80 (leaving wide clear path from front door -0.85 to rear door +2.20 & side door!)
    b.box((0.55, FLOOR_Y + 0.46, -4.85), (1.95, 0.92, 0.74), m["trim_teal"], solid=True)
    b.box((0.55, FLOOR_Y + 0.95, -4.85), (2.05, 0.06, 0.82), m["enamel_cream"])
    b.box((0.85, FLOOR_Y + 1.14, -4.85), (0.42, 0.32, 0.38), m["steel_dark"], solid=True)
    # Vintage red chest soda cooler along east rear wall (x = +3.82, z = -4.80)
    b.box((3.82, FLOOR_Y + 0.44, -4.80), (0.76, 0.88, 1.50), m["tool_red"], solid=True)
    b.box((3.82, FLOOR_Y + 0.90, -4.80), (0.78, 0.05, 1.52), m["chrome"])
    # Quart oil-can display rack inside front-east glass corner (x = +3.45, z = -0.55)
    b.box((3.45, FLOOR_Y + 0.56, -0.55), (0.96, 1.12, 0.48), m["steel_dark"], solid=True)
    for oy_shelf in (0.38, 0.76, 1.14):
        b.box((3.45, FLOOR_Y + oy_shelf, -0.55), (0.88, 0.14, 0.40), m["enamel_orange"])

    # West lube bay: low drive-over red steel H-frame hydraulic lift tracks & center cylinder + rolling tool chest & tyres
    b.seen.disc(bl((-6.70, FLOOR_Y + 0.06, -3.70)), 0.24, 0.12, m["chrome"], axis="z", sides=10)
    for rx_lift in (-7.55, -5.85):
        b.box((rx_lift, FLOOR_Y + 0.07, -3.70), (0.34, 0.10, 3.90), m["tool_red"], solid=True)
    # Red rolling mechanic's tool cabinet & stack of tyres against west wall (x = -10.35)
    b.box((-10.38, FLOOR_Y + 0.54, -4.90), (0.66, 1.08, 1.36), m["tool_red"], solid=True)
    for ty_k in range(4):
        b.seen.disc(bl((-10.32, FLOOR_Y + 0.14 + ty_k * 0.24, -1.85)), 0.34, 0.22, m["tyre_black"], axis="z", sides=10)
    b.box((-10.32, FLOOR_Y + 0.48, -1.85), (0.46, 0.92, 0.46), m["tyre_black"], solid=True, seen=False)

    # Interior fluorescent ceiling lights
    b.box((-6.70, h_bay - 0.16, -3.70), (0.24, 0.08, 2.40), m["bulb_warm"])
    b.box((1.35, h_off - 0.16, -2.50), (1.80, 0.08, 0.24), m["bulb_warm"])

    notes = (
        "Oxgate Main at the mile road owner-run filling station (oxgate_filling_station, asymmetrical "
        "22.6 x 14.5 m footprint inside 25 x 16 m site, +Z Main Street front): taller west brick-and-enamel "
        "quick-lube bay with open 3.60 x 3.32 m drive-in doorway, floor lift rails, rolling tool chest, "
        "and tyre stack, joined to a lower projecting east plate-glass office with open front and rear "
        "walk-through doors, counter, vintage red soda cooler, and oil-can display rack, plus an offset "
        "front-east 4.44 m clear fuel canopy over two two-tone fuel pumps, tall round roadside pole sign "
        "with blank sign_panel faces, and red air-and-water hose stand. Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_filling_station", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_filling_station", record["size_m"])
    return record


if __name__ == "__main__":
    build()
