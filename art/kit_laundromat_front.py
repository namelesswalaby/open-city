"""Midwest Kit: grocery-attached end-bay laundromat (`kit_laundromat_front`).

Built to the exact 6.00 x 14.20 m Bottom Road grocery end-bay footprint in Oxgate
detail drawing 3 (`tools/plan_oxgate_flats.py`: x0+36..x0+42, depth 14.2 m flush with
the front of `kit_grocery`). Zero overhangs past x = -3.00 .. +3.00 so the flat blank
West party wall butts seamlessly against `kit_grocery`'s East wall while the East wall
faces the parking lot.

Features:
  * Exact wall & canopy footprint: 6.00 m wide (-3.00 .. +3.00) x 14.20 m deep
    (-7.10 .. +7.10), consisting of a 12.20 m shop shell (-7.10 .. +5.10) and a
    2.00 m covered front sidewalk canopy (+5.10 .. +7.10) matching `kit_grocery`.
  * Wide plate-glass front storefront (3.15 x 2.50 m) and open walk-in front doorway
    (1.40 x 2.35 m at x = -1.65) beneath a blank sign fascia (`sign_panel`, 5.20 x 0.95 m).
  * Bright walkable tiled interior (clear interior 5.52 x 11.72 m): a row of 7 stainless
    front-load washers along the East wall (clearly visible through the front glass),
    6 stacked commercial dryers along the rear-West wall, folding counter, change/soap
    machine at the back, and a wide 3.50 m clear customer aisle down the middle.
  * Rear wall (-Z): closed utility door and commercial dryer exhaust louvers.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b08963",           # Matches kit_grocery warm tan-buff brick
    "block": "#c9c3b6",           # Painted concrete block matching kit_grocery
    "accent": "#2d6e7e",          # Classic Midwest coin-laundry teal-blue stripe
    "sign_panel": "#f4efe2",      # Blank cream sign fascia band
    "glass": "#233540",
    "aluminum": "#b2b8bd",
    "concrete": "#95938b",
    "tile": "#e6e3da",
    "tile_stripe": "#bcc8cc",
    "drywall": "#eeeae2",
    "roof": "#3f4347",
    "steel": "#c8ced2",           # Brushed stainless washer/dryer cabinets
    "steel_dark": "#7b838a",
    "drum_glass": "#2a3842",      # Circular washer/dryer porthole windows
    "counter": "#d8d3c8",         # Laminate folding table
    "bench": "#5b7d8a",           # Waiting bench
    "door": "#424a50",
    "lamp_shop": "#fff8e8",
    "dark": "#1d2022",
}

WX, WZ = 6.00, 14.20              # Exact 6.00 x 14.20 m end-bay footprint
W, E = -WX / 2.0, WX / 2.0        # -3.00 .. +3.00
N, S = -WZ / 2.0, WZ / 2.0        # -7.10 .. +7.10
FRONT_Z = 5.10                    # Storefront wall recessed 2.00 m under covered front canopy
T = 0.24                          # Wall thickness -> 5.52 x 11.72 m clear interior
FLOOR_Y = 0.08
CEIL_Y = 3.85
ROOF_Y = 4.05
PARAPET_Y = 5.40                  # Cleanly steps slightly under kit_grocery's 5.55/6.55 m parapet


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "tile", "steel", "drum_glass", "lamp_shop")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_laundromat_front")
    b.first = m["brick"]

    # --- 1. Concrete Foundation Slab (-0.45 .. +0.08 m) & Bright Tile Interior Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["tile"])
    # Subtle pale-blue tiled aisle runner straight from front doorway to rear wall
    b.box((-0.10, FLOOR_Y + 0.022, (N + FRONT_Z) / 2.0), (1.80, 0.014, FRONT_Z - N - 1.00), m["tile_stripe"])

    # --- 2. Side Walls (West = flat blank party wall against grocery; East = parking-lot wall) ---
    # West party wall (strictly flush at x = -3.00, zero outward projections!)
    b.box((W + T / 2.0, (FLOOR_Y + PARAPET_Y) / 2.0, (N + FRONT_Z) / 2.0),
          (T, PARAPET_Y - FLOOR_Y, FRONT_Z - N), m["block"], solid=True)
    b.box((W + T + 0.015, (FLOOR_Y + CEIL_Y) / 2.0, (N + FRONT_Z) / 2.0),
          (0.03, CEIL_Y - FLOOR_Y, FRONT_Z - N - 2 * T), m["drywall"])

    # East parking-lot wall (flush at x = +3.00 with brick wainscot & high clerestory windows)
    e_win_zs = (-3.60, -0.40, 2.60)
    b.wall("z", E - T / 2.0, N, FRONT_Z, PARAPET_Y, m["block"],
           gaps=[(z, 2.20, 2.55, 3.55) for z in e_win_zs], thick=T, bottom=FLOOR_Y)
    b.box((E - T - 0.015, (FLOOR_Y + 2.50) / 2.0, (N + FRONT_Z) / 2.0),
          (0.03, 2.50 - FLOOR_Y, FRONT_Z - N - 2 * T), m["drywall"])
    # Lower brick wainscot panel inset strictly flush at x = +3.00
    b.box((E - 0.02, 0.72, (N + FRONT_Z) / 2.0), (0.04, 1.28, FRONT_Z - N - 0.04), m["brick"])
    for wz in e_win_zs:
        b.box((E - T / 2.0, 3.05, wz), (0.05, 1.00, 2.20), m["glass"])
        b.hit((E - T / 2.0, 3.05, wz), (0.12, 1.00, 2.20))
        b.box((E - 0.04, 2.55, wz), (0.08, 0.07, 2.26), m["aluminum"])
        b.box((E - 0.04, 3.55, wz), (0.08, 0.07, 2.26), m["aluminum"])

    # --- 3. Rear Utility Wall (-Z = -7.10): steel service door + dryer exhaust louvers ---
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["block"],
           gaps=[(1.20, 1.10, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((1.20, FLOOR_Y + 1.075, N + T / 2.0), (1.10, 2.15, 0.10), m["door"], solid=True)
    b.box((1.20, FLOOR_Y + 2.24, N - 0.01), (1.28, 0.14, 0.06), m["concrete"])
    # Commercial dryer exhaust louver bank on rear exterior (-X half)
    for lx in (-2.00, -1.25, -0.50):
        b.box((lx, 2.40, N - 0.03), (0.50, 0.50, 0.08), m["steel_dark"])
    # Aluminum perimeter coping (strictly within x = -3.00 .. +3.00)
    b.box((0.0, PARAPET_Y + 0.06, N + T / 2.0), (WX, 0.12, T + 0.06), m["aluminum"])
    b.box((W + T / 2.0, PARAPET_Y + 0.06, (N + FRONT_Z) / 2.0), (T, 0.12, FRONT_Z - N), m["aluminum"])
    b.box((E - T / 2.0, PARAPET_Y + 0.06, (N + FRONT_Z) / 2.0), (T, 0.12, FRONT_Z - N), m["aluminum"])

    # --- 4. South Plate-Glass Storefront (z = +5.10) & Covered Canopy (+5.10 .. +7.10) ---
    # Open walk-in front doorway: 1.40 m wide x 2.35 m tall at x = -1.65 (x = -2.35 .. -0.95)
    # Wide display glass: x = -0.75 .. +2.55 (3.30 m wide x 2.50 m tall, low 0.48 m brick bulkhead)
    DOOR_X, DOOR_W, DOOR_H = -1.65, 1.40, 2.35
    WIN_X, WIN_W = 0.90, 3.30
    f_gaps = [
        (DOOR_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H),
        (DOOR_X, DOOR_W, FLOOR_Y + DOOR_H + 0.08, FLOOR_Y + 2.98),
        (WIN_X, WIN_W, FLOOR_Y + 0.48, FLOOR_Y + 2.98),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W + T, E - T, CEIL_Y, m["brick"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    # Plate-glass display window + door transom glass
    b.box((WIN_X, FLOOR_Y + 1.73, FRONT_Z - T / 2.0), (WIN_W, 2.50, 0.05), m["glass"])
    b.hit((WIN_X, FLOOR_Y + 1.73, FRONT_Z - T / 2.0), (WIN_W, 2.50, 0.12))
    b.box((DOOR_X, FLOOR_Y + 2.71, FRONT_Z - T / 2.0), (DOOR_W, 0.54, 0.05), m["glass"])
    b.hit((DOOR_X, FLOOR_Y + 2.71, FRONT_Z - T / 2.0), (DOOR_W, 0.54, 0.12))
    # Aluminum storefront mullions (full-height door jambs; window mullions stop cleanly at brick sill!)
    for mx in (-2.38, -0.92):
        b.box((mx, FLOOR_Y + 1.50, FRONT_Z - 0.03), (0.07, 3.00, 0.10), m["aluminum"])
    for mx in (-0.75, 0.35, 1.45, 2.55):
        b.box((mx, FLOOR_Y + 1.73, FRONT_Z - 0.03), (0.07, 2.54, 0.10), m["aluminum"])
    b.box((WIN_X, FLOOR_Y + 0.48, FRONT_Z - 0.03), (WIN_W + 0.08, 0.07, 0.10), m["aluminum"])
    b.box((0.0, FLOOR_Y + 2.40, FRONT_Z - 0.03), (WX - 0.60, 0.08, 0.10), m["aluminum"])
    b.box((0.0, FLOOR_Y + 2.98, FRONT_Z - 0.03), (WX - 0.60, 0.08, 0.10), m["aluminum"])
    # Swung-in aluminum-framed glass door leaf folded cleanly flat inside against West pier
    b.box((-2.34, FLOOR_Y + 1.15, FRONT_Z - T - 0.60), (0.06, 2.28, 1.10), m["aluminum"])

    # Upper front parapet & BLANK SIGN BAND (`sign_panel`, 5.20 x 0.95 m) flush within x = -3..+3
    b.box((0.0, (CEIL_Y + PARAPET_Y) / 2.0, FRONT_Z - 0.16), (WX, PARAPET_Y - CEIL_Y, 0.32), m["brick"], solid=True)
    b.box((0.0, 4.62, FRONT_Z + 0.03), (5.20, 0.95, 0.08), m["sign_panel"])
    b.box((0.0, 5.20, FRONT_Z + 0.04), (WX, 0.14, 0.10), m["accent"])
    b.box((0.0, 4.04, FRONT_Z + 0.04), (WX, 0.12, 0.10), m["accent"])
    b.box((0.0, PARAPET_Y + 0.06, FRONT_Z - 0.14), (WX, 0.12, 0.36), m["aluminum"])

    # Covered 2.00 m front sidewalk canopy (z = +5.10 .. +7.10, headroom 3.25 m)
    b.box((0.0, 3.45, (FRONT_Z + S) / 2.0), (WX, 0.36, S - FRONT_Z), m["block"], solid=True)
    b.box((0.0, 3.60, S - 0.04), (WX, 0.12, 0.10), m["accent"])
    b.box((0.0, 3.26, (FRONT_Z + S) / 2.0), (2.40, 0.03, 0.50), m["lamp_shop"])
    # Slender outer canopy support posts flush at x = +-2.84 (never wider than 6.00 m!)
    for cx in (-2.84, 2.84):
        b.box((cx, (FLOOR_Y + 3.28) / 2.0, S - 0.22), (0.28, 3.28 - FLOOR_Y, 0.28), m["brick"], solid=True)

    # Flat dark roof slab inside parapets & rooftop vent/HVAC unit
    b.box((0.0, ROOF_Y - 0.10, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.24, FRONT_Z - N - 2 * T), m["roof"], solid=True)
    b.box((0.0, ROOF_Y + 0.42, -2.50), (1.80, 0.80, 1.50), m["steel_dark"])

    # --- 5. Bright Laundromat Interior: Visible Row of Washers, Stacked Dryers, Folding Table & Clear Aisle ---
    # Overhead fluorescent shop light troffers along the ceiling centerline
    for lz in (-4.40, -1.40, 1.60, 3.80):
        b.box((0.0, CEIL_Y - 0.03, lz), (1.80, 0.05, 0.55), m["lamp_shop"])

    # Row of 7 Stainless Front-Load Washers along East wall (x = +1.96 .. +2.74, z = -4.20 .. +3.60)
    # Positioned directly inside the big front glass window so the row reads unmistakably from the street!
    b.box((2.35, FLOOR_Y + 0.10, -0.30), (0.82, 0.20, 8.80), m["concrete"], solid=True)   # raised concrete plinth
    for k in range(7):
        wz = 3.45 - k * 1.25
        # Stainless cabinet (0.76 deep x 1.04 tall x 1.06 wide along Z)
        b.box((2.34, FLOOR_Y + 0.72, wz), (0.76, 1.04, 1.06), m["steel"], solid=True)
        # Upper control bezel + coin slot strip
        b.box((1.95, FLOOR_Y + 1.12, wz), (0.04, 0.18, 0.96), m["accent"])
        # Circular front-loading glass drum door facing West (-X) into the aisle
        b.box((1.94, FLOOR_Y + 0.68, wz), (0.06, 0.54, 0.54), m["steel_dark"])
        b.box((1.91, FLOOR_Y + 0.68, wz), (0.04, 0.40, 0.40), m["drum_glass"])

    # Row of 5 Tall Stacked Commercial Dryers along rear-West wall (x = -2.74 .. -1.94, z = -5.40 .. +0.85)
    # Leaves a wide 3.88 m clear customer aisle between East washers (+1.94) and West dryers (-1.94)!
    for k in range(5):
        dz = 0.25 - k * 1.32
        b.box((-2.34, FLOOR_Y + 1.04, dz), (0.80, 2.08, 1.16), m["steel"], solid=True)
        b.box((-1.93, FLOOR_Y + 1.04, dz), (0.04, 0.16, 1.08), m["accent"])
        for dy in (0.56, 1.54):
            b.box((-1.92, FLOOR_Y + dy, dz), (0.05, 0.62, 0.62), m["steel_dark"])
            b.box((-1.89, FLOOR_Y + dy, dz), (0.04, 0.46, 0.46), m["drum_glass"])

    # Front-West Laminate Folding Counter & Waiting Bench tucked against West wall (z = +1.4 .. +3.6)
    # Clear of the front doorway (-2.35 .. -0.95) and leaves >2.9 m open floor right inside the entry!
    b.box((-2.36, FLOOR_Y + 0.45, 2.30), (0.74, 0.90, 2.10), m["counter"], solid=True)
    b.box((-2.36, FLOOR_Y + 0.91, 2.30), (0.78, 0.05, 2.16), m["aluminum"])

    # Rear-wall Soap Vending Machine & Coin Changer (tucked at z = -6.50, clear of aisle)
    b.box((-0.65, FLOOR_Y + 0.95, N + T + 0.34), (1.10, 1.90, 0.64), m["accent"], solid=True)
    b.box((-0.65, FLOOR_Y + 1.25, N + T + 0.67), (0.86, 0.72, 0.04), m["sign_panel"])
    b.box((0.55, FLOOR_Y + 1.25, N + T + 0.22), (0.60, 0.80, 0.36), m["steel_dark"], solid=True)

    notes = (
        "Midwest kit grocery-attached end-bay laundromat (`kit_laundromat_front`, exact 6.00 x 14.20 m "
        "footprint matching Oxgate drawing 3 Bottom Road grocery end bay; zero overhang past x +-3.00 so "
        "the blank West party wall butts flush against `kit_grocery`). Shop shell 6.00 x 12.20 m plus "
        "2.00 m covered front walkway canopy, blank sign fascia (`sign_panel`, 5.20 x 0.95 m), open "
        "1.40 x 2.35 m front doorway, 3.30 x 2.50 m front display window revealing a bright tiled interior "
        "with 7 stainless front-load washers along the East wall, 5 stacked commercial dryers along the "
        "rear-West wall, folding counter, soap/change machines, and a 3.88 m clear central walkway aisle. "
        "Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_laundromat_front", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_laundromat_front", record["size_m"], shots=(("front", 30, 16), ("back", 210, 16)), middle=bl((0.0, 2.4, 0.0)))


if __name__ == "__main__":
    build()
