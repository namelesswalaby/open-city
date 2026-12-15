"""Midwest Kit: standalone corner-glazed roadside pharmacy (`kit_roadside_pharmacy`).

Built to the exact 30.00 x 24.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7650] east: frontage 30 m along X, depth 24 m along Z; no forecourt/drive).

Features:
  * Exact wall footprint: 30.00 x 24.00 m (main parapet 5.95 m, raised South-West glazed
    entrance corner tower 7.45 m) in warm red-tan brick, cream EIFS stucco, and burgundy-red
    accent bands.
  * Glazed SW corner entrance with two open walk-in doorways (2.40 x 2.45 m on +Z at
    x = -10.50 and 2.00 x 2.45 m on -X at z = +8.50), wrap-around corner glazing, blank
    front & corner `sign_panel` fascia bands (14.0 x 1.15 m front, 7.6 x 1.10 m corner),
    and West-side drive-thru pharmacy window under a 0.70 m rain hood (y = 2.95 m).
  * Walkable tiled interior: front checkout counter near the glazed corner, 5 parallel
    stocked retail aisles (2.9 m clear between gondolas), elevated bright back prescription
    pharmacy counter along the rear wall with consultation divider and blank overhead
    `sign_panel`, and an open 1.60 x 2.25 m rear stock delivery door on -Z.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9e5942",           # Warm Midwest retail brick
    "stucco": "#eae3d4",          # Cream EIFS upper facade & corner tower
    "burgundy": "#802830",        # Classic standalone pharmacy burgundy accent stripe
    "sign_panel": "#f6f2e8",      # Blank front, corner & back-counter sign bands
    "glass": "#253946",
    "bronze": "#3a3632",          # Storefront window mullions & door frames
    "aluminum": "#b6bcc0",
    "concrete": "#8e8d87",
    "tile": "#e6e2d8",
    "tile_stripe": "#d4cbc0",
    "plaster": "#f0ece2",
    "shelf": "#dad6cc",
    "stock_a": "#376d8e",
    "stock_b": "#b54238",
    "stock_c": "#4c8a62",
    "stock_d": "#d49a35",
    "counter": "#584c45",
    "counter_top": "#e4dfd4",
    "rx_white": "#f3f5f6",        # Clean white back prescription counter & soffit
    "door": "#4d5258",
    "steel": "#788088",
    "roof": "#3e4246",
    "lamp_rx": "#f8fbff",
    "dark": "#1d1f21",
}

WX, WZ = 30.00, 24.00             # Exact 30.00 x 24.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -15.00 .. +15.00
N, S = -WZ / 2.0, WZ / 2.0        # -12.00 .. +12.00
T = 0.32
FLOOR_Y = 0.06
CEIL_Y = 4.45
ROOF_Y = 4.65
PARAPET_Y = 5.95
TOWER_Y = 7.45                    # Raised SW glazed corner entrance tower (-15..-6, +5..+12)


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "tile", "lamp_rx")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_roadside_pharmacy")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.06 m) & Bright Retail Tile Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, 0.0), (WX - 2 * T, 0.028, WZ - 2 * T), m["tile"])
    # Main customer cross-aisle tile accents
    b.box((0.0, FLOOR_Y + 0.022, 8.60), (26.00, 0.012, 1.40), m["tile_stripe"])
    b.box((-2.50, FLOOR_Y + 0.022, -6.20), (21.00, 0.012, 1.40), m["tile_stripe"])

    # --- 2. Outer Walls (y = 0.06 .. 5.95 m, with SW Glazed Corner Tower rising to 7.45 m) ---
    # South Front Wall (z = +12.00): OPEN 2.40 x 2.45 m SW corner door (-10.50) + wide glazed corner & front windows
    s_gaps = [
        (-13.25, 2.50, 0.55, 3.60),
        (-10.50, 2.40, FLOOR_Y, FLOOR_Y + 2.45),
        (-10.50, 2.40, FLOOR_Y + 2.55, 3.60),
        (-7.60, 2.80, 0.55, 3.60),
        (-1.20, 6.20, 1.00, 3.30),
        (7.80, 6.20, 1.00, 3.30),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Raised SW corner tower stucco parapet enclosed cleanly on all 4 sides (-15.0..-5.8, +5.0..+12.0, y = 4.20..7.45)
    b.box((-10.40, (4.20 + TOWER_Y) / 2.0, S - T / 2.0), (9.20, TOWER_Y - 4.20, T + 0.08), m["stucco"], solid=True)
    b.box((-10.40, (ROOF_Y + TOWER_Y) / 2.0, 5.16), (9.20, TOWER_Y - ROOF_Y, 0.32), m["stucco"], solid=True)
    b.box((-5.96, (ROOF_Y + TOWER_Y) / 2.0, 8.50), (0.32, TOWER_Y - ROOF_Y, 7.00), m["stucco"], solid=True)
    b.box((-10.40, TOWER_Y - 0.16, 8.50), (8.80, 0.24, 6.60), m["roof"], solid=True)
    # Glazed corner & front storefront windows
    for wx, ww, y0, y1 in ((-13.25, 2.50, 0.55, 3.60), (-7.60, 2.80, 0.55, 3.60),
                           (-1.20, 6.20, 1.00, 3.30), (7.80, 6.20, 1.00, 3.30)):
        b.box((wx, (y0 + y1) / 2.0, S - T / 2.0), (ww, y1 - y0, 0.05), m["glass"])
        b.hit((wx, (y0 + y1) / 2.0, S - T / 2.0), (ww, y1 - y0, 0.12))
        b.box((wx, y0, S - 0.02), (ww + 0.12, 0.07, 0.12), m["bronze"])
        b.box((wx, y1, S - 0.02), (ww + 0.12, 0.07, 0.12), m["bronze"])
    b.box((-10.50, 3.12, S - T / 2.0), (2.40, 0.96, 0.05), m["glass"])
    b.hit((-10.50, 3.12, S - T / 2.0), (2.40, 0.96, 0.12))
    for ds in (-1, 1):
        b.box((-10.50 + ds * 1.15, FLOOR_Y + 1.20, S - T - 0.54), (0.06, 2.38, 1.00), m["bronze"])
    # Shallow burgundy entrance eyebrow over the SW front corner door (0.65 m projection)
    b.box((-10.50, 3.85, S + 0.32), (8.40, 0.24, 0.65), m["burgundy"])

    # West Wall (-15.00): OPEN 2.00 x 2.45 m corner side door (+8.50), glazed corner, & drive-thru Rx window (-9.20)
    w_gaps = [
        (10.65, 1.80, 0.55, 3.60),
        (8.50, 2.00, FLOOR_Y, FLOOR_Y + 2.45),
        (8.50, 2.00, FLOOR_Y + 2.55, 3.60),
        (6.20, 2.00, 0.55, 3.60),
        (-9.20, 1.80, 1.12, 2.32),          # Drive-thru pharmacy pickup window
    ]
    b.wall("z", W + T / 2.0, N, S, PARAPET_Y, m["brick"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    b.box((W + T / 2.0, (4.20 + TOWER_Y) / 2.0, 8.50), (T + 0.08, TOWER_Y - 4.20, 7.00), m["stucco"], solid=True)
    for wz, ww, y0, y1 in ((10.65, 1.80, 0.55, 3.60), (6.20, 2.00, 0.55, 3.60), (-9.20, 1.80, 1.12, 2.32)):
        b.box((W + T / 2.0, (y0 + y1) / 2.0, wz), (0.05, y1 - y0, ww), m["glass"])
        b.hit((W + T / 2.0, (y0 + y1) / 2.0, wz), (0.12, y1 - y0, ww))
    b.box((W + T / 2.0, 3.12, 8.50), (0.05, 0.96, 2.00), m["glass"])
    b.hit((W + T / 2.0, 3.12, 8.50), (0.12, 0.96, 2.00))
    for ds in (-1, 1):
        b.box((W + T + 0.48, FLOOR_Y + 1.20, 8.50 + ds * 0.95), (0.90, 2.38, 0.06), m["bronze"])
    # West corner eyebrow & drive-thru Rx rain hood (0.65 m projection at y = 2.95 m -> clear of Borg 220!)
    b.box((W - 0.32, 3.85, 8.50), (0.65, 0.24, 6.20), m["burgundy"])
    b.box((W - 0.35, 2.98, -9.20), (0.70, 0.18, 3.40), m["burgundy"], solid=True)
    b.box((W - 0.12, 1.12, -9.20), (0.30, 0.10, 2.00), m["aluminum"], solid=True)

    # East Wall (+15.00) & North Rear Wall (-12.00) with OPEN 1.60 x 2.25 m rear delivery door (+11.00)
    b.box((E - T / 2.0, (FLOOR_Y + PARAPET_Y) / 2.0, 0.0), (T, PARAPET_Y - FLOOR_Y, WZ), m["brick"], solid=True)
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["brick"],
           gaps=[(11.00, 1.60, FLOOR_Y, FLOOR_Y + 2.25)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((11.00 + ds * 0.76, FLOOR_Y + 1.10, N + T + 0.42), (0.06, 2.20, 0.78), m["door"])

    # --- 3. Upper Stucco Cornice, Blank Sign Bands (`sign_panel`), Burgundy Stripes & Flat Roof ---
    # Cream stucco upper fascia band across main South wall & raised SW corner tower
    b.box((4.60, 4.95, S - 0.14), (20.80, 1.85, 0.32), m["stucco"])
    b.box((4.20, 4.95, S + 0.05), (14.00, 1.15, 0.10), m["sign_panel"])       # Main front blank sign band
    b.box((-10.40, 5.85, S + 0.07), (7.80, 1.15, 0.10), m["sign_panel"])      # SW corner tower front blank sign
    b.box((W - 0.07, 5.85, 8.50), (0.10, 1.15, 5.60), m["sign_panel"])        # SW corner tower West blank sign
    # Burgundy architectural belt courses & tower cornice
    b.box((0.0, 4.02, S + 0.04), (WX + 0.08, 0.18, 0.08), m["burgundy"])
    b.box((0.0, PARAPET_Y - 0.14, S + 0.04), (WX + 0.08, 0.22, 0.08), m["burgundy"])
    b.box((-10.40, TOWER_Y - 0.14, S + 0.06), (9.40, 0.26, 0.12), m["burgundy"])
    b.box((W - 0.06, TOWER_Y - 0.14, 8.50), (0.12, 0.26, 7.20), m["burgundy"])
    # Flat dark roof inside parapets & rooftop HVAC units
    b.box((0.0, ROOF_Y - 0.10, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    for rx in (-6.0, 6.0):
        b.box((rx, ROOF_Y + 0.45, -3.50), (2.40, 0.85, 2.00), m["steel"])

    # --- 4. Walkable Interior: Front Checkout, 5 Retail Aisles & Elevated Back Prescription Counter ---
    # 4a. Front Checkout Counter tucked near SW glazed corner (x = -11.2 .. -6.8, z = +4.20)
    # Leaves >3.6 m clear lobby directly inside BOTH open corner doors!
    b.box((-9.00, FLOOR_Y + 0.50, 4.20), (4.40, 1.00, 0.90), m["counter"], solid=True)
    b.box((-9.00, FLOOR_Y + 1.02, 4.20), (4.56, 0.08, 1.04), m["counter_top"], solid=True)
    for rx in (-10.20, -7.80):
        b.box((rx, FLOOR_Y + 1.22, 4.20), (0.45, 0.28, 0.40), m["dark"])

    # 4b. Five Parallel Stocked Retail Pharmacy Aisles (x = -4.0, -0.2, +3.6, +7.4, +11.2; 2.9 m clear between!)
    stock_mats = (m["stock_a"], m["stock_b"], m["stock_c"], m["stock_d"])
    for idx, gx in enumerate((-4.00, -0.20, 3.60, 7.40, 11.20)):
        b.box((gx, FLOOR_Y + 0.85, 1.20), (0.86, 1.70, 11.20), m["shelf"], solid=True)
        for k, sy in enumerate((0.42, 0.88, 1.34)):
            b.box((gx, FLOOR_Y + sy, 1.20), (0.94, 0.24, 10.60), stock_mats[(idx + k) % 4])

    # 4c. Elevated Back Prescription Pharmacy Counter (z = -8.20, x = -12.8 .. +4.5)
    # Clean white clinical counter, glass consultation screen, stocked prescription shelving behind, & blank header!
    b.box((-4.20, FLOOR_Y + 0.54, -8.20), (14.40, 1.08, 0.95), m["rx_white"], solid=True)
    b.box((-4.20, FLOOR_Y + 1.10, -8.20), (14.60, 0.08, 1.10), m["counter_top"], solid=True)
    b.box((-4.20, 3.55, -8.20), (14.80, 0.95, 0.35), m["burgundy"])
    b.box((-4.20, 3.55, -7.98), (11.20, 0.68, 0.08), m["sign_panel"])        # Blank back-counter Rx header
    # Behind-the-counter prescription bottle shelving bays along rear wall (z = -11.10)
    for rx in (-9.00, -3.50, 2.00):
        b.box((rx, FLOOR_Y + 1.15, -11.15), (4.60, 2.30, 0.55), m["rx_white"], solid=True)
    # Open rear stock aisle along East side (x = +7.5 .. +14.2) leading straight to rear door (+11.00, -12.00)!
    for lx in (-9.0, 0.0, 9.0):
        for lz in (-6.0, 1.0, 7.5):
            b.box((lx, CEIL_Y - 0.04, lz), (2.40, 0.06, 0.65), m["lamp_rx"])

    notes = (
        "Midwest kit standalone corner-glazed roadside pharmacy (`kit_roadside_pharmacy`, exact "
        "30.00 x 24.00 m Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet "
        "5.95 m, SW glazed corner tower 7.45 m; no forecourt/drive). Glazed SW corner entrance with "
        "two open doors (2.40 x 2.45 m on +Z, 2.00 x 2.45 m on -X), blank `sign_panel` fascia bands "
        "on front & corner, West drive-thru Rx window (0.70 m hood at y = 2.98 m, clear of Borg 220), "
        "walkable tiled interior with front checkout counter, 5 stocked retail aisles (2.9 m clear), "
        "elevated back prescription counter with blank header, and open 1.60 x 2.25 m rear delivery "
        "door (-Z). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_roadside_pharmacy", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_roadside_pharmacy", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 3.0, 0.0)))


if __name__ == "__main__":
    build()
