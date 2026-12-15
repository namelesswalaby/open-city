"""Midwest Kit: glass-walled used-car lot sales office with covered stoop (`kit_used_car_office`).

Built to the exact 14.00 x 10.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[8350] west: frontage 14 m along X, depth 10 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 14.00 x 10.00 m (office shell 14.00 x 8.00 m at z = -5.00 .. +3.00 plus
    2.00 m covered concrete front stoop at z = +3.00 .. +5.00; eaves 3.25 m, hipped standing-seam
    roof 4.55 m).
  * 270-degree wrap-around lot-viewing windows on South (+Z), West (-X) and East (+X) walls,
    open 1.40 x 2.25 m central front doorway, blank `sign_panel` (11.20 x 0.82 m) mounted
    above the covered stoop roof fascia.
  * Walkable tiled interior (13.48 x 7.48 m): 3 sales/closing desks facing the lot windows,
    customer waiting chairs, rear wall key-hook cabinet & steel filing cabinets, and a wide
    4.20 m clear central walkway straight inside the front entrance.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "siding": "#e6e0d0",          # Clean painted cream-white lot office walls
    "brick": "#8d4e39",           # Warm brick lower waist plinth
    "navy": "#224163",            # Classic independent car-lot navy trim & roof
    "yellow": "#d8a42b",          # Bright accent fascia stripe
    "sign_panel": "#f6f3ea",      # Blank fascia sign band over front stoop
    "glass": "#263b48",
    "aluminum": "#bec4c8",
    "concrete": "#95948d",
    "tile": "#dfdacf",
    "plaster": "#efeae0",
    "desk": "#644732",
    "desk_top": "#e2ddd2",
    "chair": "#2f5778",
    "steel": "#6a727a",
    "door": "#424a52",
    "lamp_lot": "#fff6dc",
    "dark": "#1d1f21",
}

WX, WZ = 14.00, 10.00             # Exact 14.00 x 10.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -7.00 .. +7.00
N, S = -WZ / 2.0, WZ / 2.0        # -5.00 .. +5.00
FRONT_Z = 3.00                    # Office front wall recessed 2.00 m behind S = +5.00 covered stoop
T = 0.24
FLOOR_Y = 0.10
EAVE_Y = 3.25
RIDGE_Y = 4.55


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "lamp_lot")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_used_car_office")
    b.first = m["siding"]

    # --- 1. Concrete Foundation (-0.45 .. +0.10 m), Covered Front Stoop & Office Tile Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["tile"])

    # --- 2. Glass-Walled Office Perimeter (y = 0.10 .. 3.25 m) ---
    # South Front Wall (z = +3.00): OPEN 1.40 x 2.25 m center door + wide lot-viewing windows
    s_gaps = [
        (-3.85, 5.20, 0.72, 2.75),
        (0.00, 1.40, FLOOR_Y, FLOOR_Y + 2.25),
        (0.00, 1.40, FLOOR_Y + 2.33, 2.75),
        (3.85, 5.20, 0.72, 2.75),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W, E, EAVE_Y, m["siding"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    for x0, x1 in ((W, -0.75), (0.75, E)):
        b.box(((x0 + x1) / 2.0, 0.40, FRONT_Z + 0.02), (x1 - x0, 0.62, 0.06), m["brick"])
    for wx in (-3.85, 3.85):
        b.box((wx, 1.735, FRONT_Z - T / 2.0), (5.20, 2.03, 0.05), m["glass"])
        b.hit((wx, 1.735, FRONT_Z - T / 2.0), (5.20, 2.03, 0.12))
        b.box((wx, 0.72, FRONT_Z - 0.02), (5.28, 0.07, 0.12), m["aluminum"])
        b.box((wx, 2.76, FRONT_Z - 0.02), (5.28, 0.07, 0.12), m["aluminum"])
        b.box((wx, 1.735, FRONT_Z - 0.02), (0.06, 2.03, 0.10), m["aluminum"])
    b.box((0.0, 2.58, FRONT_Z - T / 2.0), (1.40, 0.36, 0.05), m["glass"])
    b.hit((0.0, 2.58, FRONT_Z - T / 2.0), (1.40, 0.36, 0.12))
    b.box((-0.65, FLOOR_Y + 1.10, FRONT_Z - T - 0.56), (0.06, 2.18, 1.05), m["aluminum"])

    # West (-7.00) & East (+7.00) Wrap-Around Lot-Viewing Windows
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N, FRONT_Z - T, EAVE_Y, m["siding"],
               gaps=[(-0.50, 5.40, 0.72, 2.75)], thick=T, bottom=FLOOR_Y)
        b.box((xf + sgn * 0.02, 0.40, (N + FRONT_Z - T) / 2.0), (0.06, 0.62, FRONT_Z - T - N), m["brick"])
        b.box((xf - sgn * (T / 2.0), 1.735, -0.50), (0.05, 2.03, 5.40), m["glass"])
        b.hit((xf - sgn * (T / 2.0), 1.735, -0.50), (0.12, 2.03, 5.40))
        b.box((xf + sgn * 0.02, 0.72, -0.50), (0.10, 0.07, 5.48), m["aluminum"])
        b.box((xf + sgn * 0.02, 2.76, -0.50), (0.10, 0.07, 5.48), m["aluminum"])

    # Rear North Wall (-5.00): closed rear door & utility box
    b.wall("x", N + T / 2.0, W + T, E - T, EAVE_Y, m["siding"],
           gaps=[(-4.20, 1.10, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((-4.20, FLOOR_Y + 1.075, N + T / 2.0), (1.10, 2.15, 0.10), m["door"], solid=True)

    # --- 3. Covered Front Stoop Posts, Hipped Metal Roof & Blank Roof-Edge Sign Band ---
    for px in (-6.75, -2.25, 2.25, 6.75):
        b.box((px, (FLOOR_Y + EAVE_Y) / 2.0, S - 0.18), (0.18, EAVE_Y - FLOOR_Y, 0.18), m["navy"], solid=True)
    # Continuous soffit slab covering both office & 2.00 m front stoop (+3.00 .. +5.00)
    b.box((0.0, EAVE_Y + 0.09, 0.0), (WX + 0.44, 0.18, WZ + 0.44), m["siding"], solid=True)
    b.box((0.0, EAVE_Y - 0.01, FRONT_Z + 1.00), (3.40, 0.04, 0.45), m["lamp_lot"])
    b.box((0.0, EAVE_Y + 0.10, S + 0.24), (WX + 0.48, 0.14, 0.06), m["yellow"])
    # Hipped dark-navy metal roof (y = 3.43 .. 4.55 m)
    b.seen.prism((0.0, 0.0, EAVE_Y + 0.18, WX + 0.48, WZ + 0.48),
                 (0.0, 0.0, RIDGE_Y, WX - 6.00, 0.50), m["navy"])
    b.solid.prism((0.0, 0.0, EAVE_Y + 0.18, WX + 0.48, WZ + 0.48),
                  (0.0, 0.0, RIDGE_Y, WX - 6.00, 0.50), m["siding"])
    # Prominent BLANK SIGN PANEL (`sign_panel`, 11.20 x 0.82 m) mounted over the front stoop roof edge!
    b.box((0.0, EAVE_Y + 0.62, S - 0.04), (11.20, 0.82, 0.16), m["sign_panel"])
    b.box((0.0, EAVE_Y + 1.06, S - 0.04), (11.40, 0.08, 0.20), m["navy"])

    # --- 4. Walkable Lot-Viewing Office Interior: 3 Sales Desks, Filing Cabinets & Waiting Chairs ---
    for dx, dz in ((-4.30, 0.20), (4.30, 0.20), (3.80, -2.90)):
        b.box((dx, FLOOR_Y + 0.38, dz), (1.80, 0.76, 0.88), m["desk"], solid=True)
        b.box((dx, FLOOR_Y + 0.78, dz), (1.92, 0.06, 0.96), m["desk_top"])
        b.box((dx, FLOOR_Y + 0.42, dz + 0.90), (0.58, 0.12, 0.54), m["chair"], solid=True)
    # Rear key-board & steel filing cabinet bank tucked against North wall (clear of center walkway!)
    for fx in (-1.20, 0.00, 1.20):
        b.box((fx, FLOOR_Y + 0.68, N + T + 0.36), (0.62, 1.36, 0.62), m["steel"], solid=True)
    b.box((0.0, FLOOR_Y + 1.75, N + T + 0.05), (2.20, 0.85, 0.08), m["desk"])
    for lx in (-3.6, 0.0, 3.6):
        b.box((lx, EAVE_Y - 0.04, -0.80), (1.60, 0.05, 0.50), m["lamp_lot"])

    notes = (
        "Midwest kit glass-walled used-car lot sales office (`kit_used_car_office`, exact 14.00 x 10.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, eaves 3.25 m, hipped roof "
        "4.55 m; no forecourt/lot). Office shell 14.00 x 8.00 m plus 2.00 m covered concrete front stoop "
        "inside footprint, 270-degree wrap-around lot-viewing windows, open 1.40 x 2.25 m front entrance "
        "(+Z), blank `sign_panel` (11.20 x 0.82 m) above stoop fascia, and walkable tiled interior with "
        "3 sales desks, waiting chairs, filing cabinets, key board, and 4.20 m clear central walkway. "
        "Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_used_car_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_used_car_office", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.2, 0.0)))


if __name__ == "__main__":
    build()
