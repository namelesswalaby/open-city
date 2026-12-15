"""Midwest Kit: single-storey medical supply showroom (`kit_medical_supply`).

Built to the exact 30.00 x 16.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7550] east: frontage 30 m along X, depth 16 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 30.00 x 16.00 m (showroom shell z = -8.00 .. +6.60 plus 1.40 m flush
    covered level entry apron z = +6.60 .. +8.00; parapet 5.85 m).
  * Zero-step broad level entrance (FLOOR_Y = 0.02 m) with wide 2.60 x 2.45 m open central
    double doorway (+Z) and full-width storefront display glazing beneath a blank fascia
    sign band (`sign_panel`, 20.00 x 1.15 m).
  * Walkable clinical-tiled showroom with wide 2.6-4.0 m wheelchair-friendly aisles, low
    medical-equipment display platforms, stocked shelving racks, customer service/fitting
    counter, open 2.20 x 2.35 m interior stock-room doorway, and open 2.00 x 2.35 m rear
    stock/delivery door on -Z (plus closed roll-up freight door).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stucco": "#eae8e2",          # Clean off-white clinical retail upper wall
    "block": "#b8bcc0",           # Pale split-face architectural grey concrete block base
    "blue": "#2b638a",            # Calm clinical-blue fascia accent & signage frame
    "teal": "#3d858c",            # Secondary medical accent band
    "sign_panel": "#f7f5f0",      # Blank fascia sign band
    "glass": "#263c4a",
    "aluminum": "#bcc2c7",
    "concrete": "#959691",
    "tile": "#e6e8e6",            # Bright seamless clinical vinyl floor
    "tile_path": "#d2dfe5",       # Subtle blue-grey guide aisle strip
    "plaster": "#f0f0ec",
    "shelf": "#d4d8dc",
    "box_blue": "#3b76a3",        # Medical supply cartons on display shelves
    "box_white": "#f2f3f0",
    "box_teal": "#458d8f",
    "counter": "#3e596e",
    "counter_top": "#e4e6e4",
    "steel": "#78828a",
    "door": "#525b63",
    "roof": "#3e4347",
    "lamp_clinic": "#f5fbff",
    "dark": "#1d2022",
}

WX, WZ = 30.00, 16.00             # Exact 30.00 x 16.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -15.00 .. +15.00
N, S = -WZ / 2.0, WZ / 2.0        # -8.00 .. +8.00
FRONT_Z = 6.60                    # Storefront recessed 1.40 m under flush entry canopy (to +8.00)
T = 0.30
FLOOR_Y = 0.02                    # Broad zero-step level ADA threshold!
CEIL_Y = 4.25
ROOF_Y = 4.45
PARAPET_Y = 5.85


def _display_island(b, m, cx, cz):
    """Low showroom display fixture with medical supply cartons & mobility-aid plinth."""
    b.box((cx, FLOOR_Y + 0.16, cz), (3.40, 0.32, 1.30), m["shelf"], solid=True)
    b.box((cx, FLOOR_Y + 0.72, cz), (3.10, 0.80, 0.42), m["shelf"], solid=True)
    for k, bx in enumerate((-1.05, 0.0, 1.05)):
        bm = (m["box_blue"], m["box_white"], m["box_teal"])[k % 3]
        b.box((cx + bx, FLOOR_Y + 1.24, cz), (0.72, 0.34, 0.36), bm)


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "tile", "lamp_clinic")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.86) for role, c in COLOURS.items()}
    b = Build("kit_medical_supply")
    b.first = m["stucco"]

    # --- 1. Level Zero-Step Foundation (-0.45 .. +0.02 m) & Seamless Showroom Tile ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.024, FRONT_Z - N - 2 * T), m["tile"])
    b.box((0.0, FLOOR_Y + 0.020, 2.20), (3.40, 0.012, 8.20), m["tile_path"])

    # --- 2. Outer Walls (y = 0.02 .. 5.85 m) ---
    # South Front Storefront (z = +6.60): wide 2.60 x 2.45 m level central entrance + 4 broad display windows
    s_gaps = [
        (-10.80, 5.40, 0.48, 3.15),
        (-4.60, 5.20, 0.48, 3.15),
        (0.00, 2.60, FLOOR_Y, FLOOR_Y + 2.45),
        (0.00, 2.60, FLOOR_Y + 2.55, 3.15),
        (4.60, 5.20, 0.48, 3.15),
        (10.80, 5.40, 0.48, 3.15),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W, E, PARAPET_Y, m["stucco"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Lower grey split-face block bulkhead across front below display glass
    for x0, x1 in ((W, -1.35), (1.35, E)):
        b.box(((x0 + x1) / 2.0, 0.25, FRONT_Z + 0.02), (x1 - x0, 0.46, 0.06), m["block"])
    for wx, ww in ((-10.80, 5.40), (-4.60, 5.20), (4.60, 5.20), (10.80, 5.40)):
        b.box((wx, 1.815, FRONT_Z - T / 2.0), (ww, 2.67, 0.05), m["glass"])
        b.hit((wx, 1.815, FRONT_Z - T / 2.0), (ww, 2.67, 0.12))
        b.box((wx, 0.48, FRONT_Z - 0.02), (ww + 0.10, 0.07, 0.12), m["aluminum"])
        b.box((wx, 3.16, FRONT_Z - 0.02), (ww + 0.10, 0.07, 0.12), m["aluminum"])
        b.box((wx, 1.815, FRONT_Z - 0.02), (0.07, 2.67, 0.10), m["aluminum"])
    b.box((0.0, 2.86, FRONT_Z - T / 2.0), (2.60, 0.56, 0.05), m["glass"])
    b.hit((0.0, 2.86, FRONT_Z - T / 2.0), (2.60, 0.56, 0.12))
    # Wide open sliding/swung-in entrance doors clear of the 2.60 m opening
    for ds in (-1, 1):
        b.box((ds * 1.25, FLOOR_Y + 1.22, FRONT_Z - T - 0.56), (0.06, 2.40, 1.05), m["aluminum"])

    # West & East Side Walls (-15.00, +15.00): split-face block base + front return windows
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N, FRONT_Z, PARAPET_Y, m["stucco"],
               gaps=[(2.80, 4.40, 0.48, 3.15)], thick=T, bottom=FLOOR_Y)
        b.box((xf + sgn * 0.02, 0.50, (N + FRONT_Z) / 2.0), (0.06, 0.96, FRONT_Z - N), m["block"])
        b.box((xf - sgn * (T / 2.0), 1.815, 2.80), (0.05, 2.67, 4.40), m["glass"])
        b.hit((xf - sgn * (T / 2.0), 1.815, 2.80), (0.12, 2.67, 4.40))

    # Rear North Stock Wall (-8.00): OPEN 2.00 x 2.35 m rear stock door (-10.50) + closed roll-up freight bay (+9.50)
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["block"],
           gaps=[(-10.50, 2.00, FLOOR_Y, FLOOR_Y + 2.35), (9.50, 3.00, FLOOR_Y, FLOOR_Y + 2.80)],
           thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((-10.50 + ds * 0.96, FLOOR_Y + 1.15, N + T + 0.48), (0.06, 2.30, 0.90), m["door"])
    b.box((9.50, FLOOR_Y + 1.40, N + T / 2.0), (3.00, 2.80, 0.12), m["steel"], solid=True)

    # --- 3. Covered Level Front Entry Apron (+6.60 .. +8.00), Blank Sign Band & Flat Roof ---
    # Flush continuous 1.40 m cantilevered clinical canopy reaching z = +8.00
    b.box((0.0, 3.68, (FRONT_Z + S) / 2.0), (WX, 0.36, S - FRONT_Z), m["blue"], solid=True)
    b.box((0.0, 3.49, (FRONT_Z + S) / 2.0), (6.00, 0.04, 0.50), m["lamp_clinic"])
    # Outer canopy columns tucked cleanly at edges & flanking entrance (wide 5.6 m clear center!)
    for cx in (-14.75, -2.90, 2.90, 14.75):
        b.box((cx, (FLOOR_Y + 3.52) / 2.0, S - 0.22), (0.30, 3.50, 0.30), m["block"], solid=True)
    # Prominent BLANK SIGN PANEL (`sign_panel`, 20.00 x 1.15 m) & clinical blue/teal fascia bands
    b.box((0.0, 4.92, FRONT_Z + 0.04), (20.00, 1.15, 0.10), m["sign_panel"])
    for sy, sh, mat_s in ((4.12, 0.14, m["teal"]), (5.64, 0.18, m["blue"])):
        b.box((0.0, sy, FRONT_Z + 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((0.0, sy, N - 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((W - 0.03, sy, (N + FRONT_Z) / 2.0), (0.06, sh, FRONT_Z - N), mat_s)
        b.box((E + 0.03, sy, (N + FRONT_Z) / 2.0), (0.06, sh, FRONT_Z - N), mat_s)
    # Dark flat roof inside aluminum-coped parapets & rooftop HVAC
    b.box((0.0, ROOF_Y - 0.10, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.24, FRONT_Z - N - 2 * T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.06, FRONT_Z - T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"])
    b.box((0.0, PARAPET_Y + 0.06, N + T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"])
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.06, (N + FRONT_Z) / 2.0), (T + 0.10, 0.12, FRONT_Z - N), m["aluminum"])
    b.box((4.00, ROOF_Y + 0.45, -2.50), (2.40, 0.85, 1.90), m["steel"])

    # --- 4. Walkable Showroom Interior: Displays, Service Counter & Rear Stock Room ---
    # Rear Stock Room Partition Wall (z = -3.80) with OPEN 2.20 x 2.35 m Stock Door at x = -10.50!
    b.wall("x", -3.80, W + T, E - T, CEIL_Y, m["plaster"],
           gaps=[(-10.50, 2.20, FLOOR_Y, FLOOR_Y + 2.35)], thick=0.22, bottom=FLOOR_Y)
    # Customer Service & Fitting Counter directly facing the broad front entrance (z = -1.90)
    b.box((0.0, FLOOR_Y + 0.50, -1.90), (7.60, 1.00, 0.90), m["counter"], solid=True)
    b.box((0.0, FLOOR_Y + 1.02, -1.90), (7.80, 0.08, 1.04), m["counter_top"], solid=True)
    # Six low medical-equipment showroom display islands (3 West, 3 East) leaving 2.6-4.0 m wide aisles!
    for dx in (-10.40, -5.20, 5.20, 10.40):
        _display_island(b, m, dx, 3.20)
    for dx in (-5.20, 5.20, 10.40):
        _display_island(b, m, dx, -0.40)
    # Rear stock room storage shelving tucked on the East half (leaving straight path from stock door to rear door!)
    for sx in (-4.00, 2.00):
        b.box((sx, FLOOR_Y + 1.05, -5.90), (4.40, 2.10, 0.85), m["steel"], solid=True)
    for lx in (-9.0, 0.0, 9.0):
        for lz in (-1.0, 3.5):
            b.box((lx, CEIL_Y - 0.04, lz), (2.40, 0.06, 0.65), m["lamp_clinic"])

    notes = (
        "Midwest kit single-storey medical supply showroom (`kit_medical_supply`, exact 30.00 x 16.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 5.85 m; no forecourt). "
        "Zero-step broad level entrance (FLOOR_Y = 0.02 m) under 1.40 m flush front canopy with open "
        "2.60 x 2.45 m double doorway, full-width storefront display glazing, blank `sign_panel` "
        "(20.0 x 1.15 m), walkable clinical-tiled showroom with 2.6-4.0 m wheelchair-friendly aisles, "
        "7 low supply display islands, 7.60 m service/fitting counter, open 2.20 x 2.35 m stock-room "
        "doorway, and open 2.00 x 2.35 m rear stock delivery door (-Z). Front faces +Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_medical_supply", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_medical_supply", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.6, 0.0)))


if __name__ == "__main__":
    build()
