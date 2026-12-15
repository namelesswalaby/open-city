"""Midwest Kit: modern glass-front auto dealership showroom (`kit_showroom`).

Built to the exact 34.00 x 20.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7750] west: frontage 34 m along X, depth 20 m along Z; no forecourt/lot). Built new
rather than reusing `art/car_dealer.py` (`car_dealer_showroom` is 30 x 16 m, carries fixed
neon 'CARS' tubes instead of a blank sign, and lacks a vehicle-width showroom entrance).

Vehicle & walk-in clearances (verified against Borg 220: 1.98 x 5.90 m collision, 2.73 m
visible mirrors, 6.27 m visible length, 1.90 m tall):
  * Clear vehicle showroom entrance on +Z at x = -11.50: 4.20 m wide x 3.40 m tall open
    drive-in portal (Borg 220 clears mirrors by 0.735 m/side, collision by 1.11 m/side,
    cab roof by 1.50 m) leading straight onto a 33.3 x 13.5 m open terrazzo display floor.
  * Central pedestrian double entrance on +Z at x = 0.0: 2.40 m wide x 2.55 m tall beneath
    a raised brushed-aluminum portal arch (8.20 m) and blank fascia `sign_panel` (22.0 x 1.30 m).
  * Full-height 4.70 m showroom curtain-wall glazing wrapping the South front and front halves
    of the West and East walls.
  * Walkable interior: polished terrazzo floor with flush display inlay pads, reception desk,
    4 rear sales desks, glass-walled finance office, customer lounge seating, and an open
    1.60 x 2.30 m rear service door on -Z.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cladding": "#d8dce0",        # Brushed silver-aluminum composite dealership panels
    "charcoal": "#2c3136",        # Modern charcoal steel piers & mullion frames
    "accent": "#1e5684",          # Clean dealership cobalt-blue accent stripe
    "sign_panel": "#f6f5f2",      # Blank dealership fascia sign band
    "glass": "#283e4d",
    "aluminum": "#c4cacf",
    "concrete": "#8e908c",
    "terrazzo": "#e4e3de",        # Polished pale showroom terrazzo floor
    "pad": "#cfd3d6",             # Flush vehicle display floor inlays
    "plaster": "#f0efea",
    "desk": "#5c4a3c",            # Walnut sales desks & reception podium
    "desk_top": "#e2ded4",
    "chair": "#2f4d66",
    "steel": "#6a727a",
    "door": "#42484e",
    "roof": "#3a3e42",
    "lamp_show": "#f7fbff",
    "dark": "#1b1d1f",
}

WX, WZ = 34.00, 20.00             # Exact 34.00 x 20.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -17.00 .. +17.00
N, S = -WZ / 2.0, WZ / 2.0        # -10.00 .. +10.00
T = 0.30
FLOOR_Y = 0.04                    # Flush level showroom floor so cars roll smoothly inside!
CEIL_Y = 5.40
ROOF_Y = 5.60
PARAPET_Y = 7.10
PORTAL_Y = 8.20                   # Raised central dealership entrance arch


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "cladding", "terrazzo", "lamp_show")
    m = {role: oc.mat(role, c, rough=0.24 if role in shiny else 0.85) for role, c in COLOURS.items()}
    b = Build("kit_showroom")
    b.first = m["cladding"]

    # --- 1. Level Concrete Foundation (-0.45 .. +0.04 m) & Polished Terrazzo Showroom Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["terrazzo"])
    # Flush display floor inlays for 3 featured vehicles (0.008 m thick, non-solid visual zones)
    for px in (-11.50, -3.50, 9.50):
        b.box((px, FLOOR_Y + 0.022, 2.20), (4.80, 0.008, 7.20), m["pad"])

    # --- 2. Full-Height Glass Front (+Z = +10.00) with Clear Car Entrance (-11.50) & Pedestrian Door (0.0) ---
    CAR_X, CAR_W, CAR_H = -11.50, 4.20, 3.40
    PED_X, PED_W, PED_H = 0.00, 2.40, 2.55
    s_gaps = [
        (-15.05, 2.60, 0.30, 4.95),
        (CAR_X, CAR_W, FLOOR_Y, FLOOR_Y + CAR_H),          # Clear drive-in car entrance!
        (CAR_X, CAR_W, FLOOR_Y + CAR_H + 0.14, 4.95),      # Transom glass above car entrance
        (-5.30, 7.40, 0.30, 4.95),
        (PED_X, PED_W, FLOOR_Y, FLOOR_Y + PED_H),          # Central pedestrian double entrance!
        (PED_X, PED_W, FLOOR_Y + PED_H + 0.14, 4.95),
        (8.90, 14.40, 0.30, 4.95),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["cladding"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Full-height showroom glass panes & crisp charcoal curtain-wall mullions
    for wx, ww, y0, y1 in ((-15.05, 2.60, 0.30, 4.95), (CAR_X, CAR_W, FLOOR_Y + CAR_H + 0.14, 4.95),
                           (-5.30, 7.40, 0.30, 4.95), (PED_X, PED_W, FLOOR_Y + PED_H + 0.14, 4.95),
                           (8.90, 14.40, 0.30, 4.95)):
        b.box((wx, (y0 + y1) / 2.0, S - T / 2.0), (ww, y1 - y0, 0.05), m["glass"])
        b.hit((wx, (y0 + y1) / 2.0, S - T / 2.0), (ww, y1 - y0, 0.12))
    # Horizontal transoms & rhythmic vertical mullions (never crossing open doors!)
    b.box((0.0, 4.96, S - 0.02), (WX - 0.80, 0.10, 0.14), m["charcoal"])
    for mx in (-16.40, -13.68, -9.32, -5.30, -1.28, 1.28, 5.20, 8.90, 12.60, 16.20):
        b.box((mx, 2.62, S - 0.02), (0.10, 4.70, 0.14), m["charcoal"])
    # Swung-in aluminum pedestrian doors & stowed glass sectional car door overhead at y = 4.65 m
    for ds in (-1, 1):
        b.box((PED_X + ds * 1.15, FLOOR_Y + 1.26, S - T - 0.56), (0.06, 2.48, 1.05), m["aluminum"])
    b.box((CAR_X, 4.65, 7.50), (CAR_W - 0.10, 0.08, 3.20), m["aluminum"])
    # Highlighted steel portal frame around clear car entrance (-11.50)
    b.box((CAR_X, FLOOR_Y + CAR_H + 0.07, S + 0.02), (CAR_W + 0.24, 0.14, 0.18), m["accent"])

    # --- 3. Side Walls (Glazed Front Halves, Solid Rear Office Halves) & Rear Service Wall ---
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N, S, PARAPET_Y, m["cladding"],
               gaps=[(4.20, 9.60, 0.30, 4.95)], thick=T, bottom=FLOOR_Y)
        b.box((xf - sgn * (T / 2.0), 2.625, 4.20), (0.05, 4.65, 9.60), m["glass"])
        b.hit((xf - sgn * (T / 2.0), 2.625, 4.20), (0.12, 4.65, 9.60))
        for mz in (1.00, 4.20, 7.40):
            b.box((xf + sgn * 0.02, 2.625, mz), (0.12, 4.65, 0.09), m["charcoal"])
    # North Rear Wall (-10.00): inset between side walls (W+T..E-T) for zero corner z-fighting!
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["charcoal"],
           gaps=[(-11.50, 3.80, FLOOR_Y, FLOOR_Y + 3.20), (11.50, 1.60, FLOOR_Y, FLOOR_Y + 2.30)],
           thick=T, bottom=FLOOR_Y)
    b.box((-11.50, FLOOR_Y + 1.60, N + T / 2.0), (3.80, 3.20, 0.12), m["aluminum"], solid=True)
    for ds in (-1, 1):
        b.box((11.50 + ds * 0.76, FLOOR_Y + 1.12, N + T + 0.44), (0.06, 2.24, 0.80), m["door"])

    # --- 4. Architectural Dealership Fascia, Raised Entry Arch, Blank Sign Band & Flat Roof ---
    # Raised central silver-aluminum dealership portal arch over the pedestrian entrance (x = -4.2 .. +4.2)
    b.box((0.0, (PARAPET_Y + PORTAL_Y) / 2.0, S - 0.16), (8.40, PORTAL_Y - PARAPET_Y, 0.42), m["cladding"], solid=True)
    b.box((0.0, PORTAL_Y - 0.12, S + 0.06), (8.60, 0.22, 0.14), m["accent"])
    b.box((0.0, 3.25, S + 0.36), (6.40, 0.22, 0.72), m["charcoal"])           # Sleek entry eyebrow canopy
    # Prominent BLANK SIGN PANEL (`sign_panel`, 22.00 x 1.30 m) across the upper South showroom fascia!
    b.box((0.0, 6.08, S + 0.06), (22.00, 1.30, 0.12), m["sign_panel"])
    b.box((0.0, 5.26, S + 0.04), (WX + 0.08, 0.18, 0.08), m["accent"])
    b.box((0.0, PARAPET_Y - 0.10, S + 0.04), (WX + 0.08, 0.18, 0.08), m["charcoal"])
    # Flat dark roof inside parapets & rooftop HVAC units
    b.box((0.0, ROOF_Y - 0.10, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    for rx in (-8.0, 8.0):
        b.box((rx, ROOF_Y + 0.45, -4.50), (2.60, 0.85, 2.00), m["steel"])

    # --- 5. Walkable Showroom Interior: Sales Desks, Reception Podium & Glass Finance Office ---
    # Rear Sales Desks lined along z = -6.60 (leaving massive 14.5 m clear display floor in front!)
    for dx in (-11.50, -6.20, -0.90, 4.40):
        b.box((dx, FLOOR_Y + 0.38, -6.60), (1.90, 0.76, 0.90), m["desk"], solid=True)
        b.box((dx, FLOOR_Y + 0.78, -6.60), (2.00, 0.06, 0.98), m["desk_top"])
        # Low office partition screen behind desk + customer chair
        b.box((dx, FLOOR_Y + 0.65, -7.80), (2.40, 1.30, 0.10), m["plaster"], solid=True)
        b.box((dx, FLOOR_Y + 0.44, -5.45), (0.60, 0.12, 0.56), m["chair"], solid=True)
    # Central Reception Podium tucked cleanly at x = +3.20, z = +4.20 (clear of both entrances!)
    b.box((3.20, FLOOR_Y + 0.54, 4.20), (2.60, 1.08, 0.76), m["desk"], solid=True)
    b.box((3.20, FLOOR_Y + 1.10, 4.20), (2.76, 0.08, 0.90), m["desk_top"])
    # Glazed Finance / Manager Office in NE corner (x = +8.5 .. +16.7, z = -9.7 .. -4.8) with open doorway!
    b.wall("x", -4.80, 8.50, E - T, 3.40, m["plaster"],
           gaps=[(10.20, 1.25, FLOOR_Y, FLOOR_Y + 2.25), (13.60, 3.60, 1.00, 2.65)], thick=0.16, bottom=FLOOR_Y)
    b.box((13.60, 1.825, -4.80), (3.60, 1.65, 0.05), m["glass"])
    b.wall("z", 8.50, N + T, -4.80, 3.40, m["plaster"], gaps=[(-7.20, 2.40, 1.00, 2.65)], thick=0.16, bottom=FLOOR_Y)
    b.box((8.50, 1.825, -7.20), (0.05, 1.65, 2.40), m["glass"])
    # Bright showroom high-bay linear ceiling lights
    for lx in (-11.0, -3.5, 4.0, 11.5):
        for lz in (-3.0, 3.8):
            b.box((lx, CEIL_Y - 0.06, lz), (2.60, 0.06, 0.70), m["lamp_show"])

    notes = (
        "Midwest kit modern glass-front auto dealership showroom (`kit_showroom`, exact 34.00 x 20.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 7.10 m, central "
        "portal arch 8.20 m; no forecourt/lot). Clear vehicle showroom entrance on +Z at x = -11.50 "
        "(4.20 x 3.40 m open portal; Borg 220 clears mirrors by 0.735 m/side and roof by 1.50 m) onto "
        "a 33.3 x 13.5 m open terrazzo display floor, plus central 2.40 x 2.55 m pedestrian double "
        "entrance, full-height 4.70 m showroom curtain glass, blank `sign_panel` (22.0 x 1.30 m), "
        "reception podium, 4 rear sales desks, glazed finance office, and open 1.60 x 2.30 m rear "
        "service door (-Z). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_showroom", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_showroom", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 3.6, 0.0)))


if __name__ == "__main__":
    build()
