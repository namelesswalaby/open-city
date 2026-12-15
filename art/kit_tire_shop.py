"""Midwest Kit: two-bay roadside tire shop with side customer counter (`kit_tire_shop`).

Built to the exact 24.00 x 18.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7550] west: frontage 24 m along X, depth 18 m along Z; no forecourt/drive).

Vehicle & walk-in clearances (verified against Borg 220: 1.98 x 5.90 m collision, 2.73 m
visible mirrors, 6.27 m visible length, 1.90 m tall, +-2.25 m exit-probe reach):
  * West two-bay service garage (x = -12.00 .. +3.60): two wide open drive-in bay doors
    on +Z at x = -7.60 and x = -0.60 (7.00 m centres), each 4.00 m wide x 3.60 m tall
    (clears Borg 220 mirrors by 0.635 m/side, collision width by 1.01 m/side, roof by 1.70 m).
  * Clear bay depth ahead of rear tire racks/benches: 13.80 m (z = -5.12 .. +8.68). Two-post
    hydraulic lift columns set outboard at bay_cx +- 2.40 m (4.80 m clear between posts so
    both +-2.25 m driver/passenger exit probes clear the columns cleanly).
  * East walk-in customer reception & side counter wing (x = +3.60 .. +12.00): open
    1.80 x 2.35 m front doorway (+Z at x = +7.80), broad storefront glass, side service
    counter, stacked tire display racks, waiting chairs, and an open 1.30 x 2.20 m door +
    viewing window into the service bays.
  * Blank fascia sign band (`sign_panel`, 18.00 x 1.15 m) over the bays & office.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block": "#e4e1d8",           # Painted concrete-block shop walls
    "brick": "#8d4332",           # Lower warm red-brick wainscot along reception front
    "red": "#b23228",             # Classic Midwest tire-shop crimson fascia stripe & lifts
    "gold": "#d8a42b",            # Secondary gold stripe & safety bay markings
    "sign_panel": "#f5f1e6",      # Blank fascia sign band
    "glass": "#243744",
    "aluminum": "#b4bbc0",
    "concrete": "#8e8d87",
    "shop_floor": "#7a7b77",      # Sealed concrete service-bay floor
    "tile": "#dfd9cc",            # Reception waiting-room tile floor
    "tire": "#1e2022",            # Rubber tire displays & racks
    "rim": "#adb3b8",             # Steel wheel hubs
    "steel": "#5e676f",           # Tire racks, air compressor, lift arms
    "counter": "#4c545b",         # Service counter base
    "counter_top": "#d8d3c8",
    "chair": "#345972",
    "door": "#d5d8dc",            # Stowed white sectional garage doors
    "door_side": "#444c52",
    "roof": "#3d4246",
    "lamp_shop": "#fff7e4",
    "dark": "#1b1d1f",
}

WX, WZ = 24.00, 18.00             # Exact 24.00 x 18.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -12.00 .. +12.00
N, S = -WZ / 2.0, WZ / 2.0        # -9.00 .. +9.00
T = 0.30
PART_X = 3.60                     # Partition between 2-bay workshop (West) & customer office (East)
BAY_XS = (-7.60, -0.60)           # Two wide drive-in service bays (7.00 m centres)
BAY_W, BAY_H = 4.00, 3.60
FLOOR_Y = 0.08
CEIL_Y = 4.85
ROOF_Y = 5.05
PARAPET_Y = 6.20


def _tire_rack(b, m, cx, cz, along="x", count=5):
    """Steel tire display rack stocked with black rubber tires."""
    if along == "x":
        span = count * 0.42 + 0.40
        b.box((cx, FLOOR_Y + 0.90, cz - 0.30), (span, 1.80, 0.08), m["steel"], solid=True)
        for sx in (-span / 2.0 + 0.05, span / 2.0 - 0.05):
            b.box((cx + sx, FLOOR_Y + 0.90, cz), (0.08, 1.80, 0.68), m["steel"])
        for ry in (0.48, 1.24):
            for k in range(count):
                tx = cx - (count - 1) * 0.20 + k * 0.40
                b.box((tx, FLOOR_Y + ry, cz), (0.28, 0.62, 0.62), m["tire"])
    else:
        span = count * 0.42 + 0.40
        b.box((cx + 0.30, FLOOR_Y + 0.90, cz), (0.08, 1.80, span), m["steel"], solid=True)
        for sz in (-span / 2.0 + 0.05, span / 2.0 - 0.05):
            b.box((cx, FLOOR_Y + 0.90, cz + sz), (0.68, 1.80, 0.08), m["steel"])
        for ry in (0.48, 1.24):
            for k in range(count):
                tz = cz - (count - 1) * 0.20 + k * 0.40
                b.box((cx, FLOOR_Y + ry, tz), (0.62, 0.62, 0.28), m["tire"])


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "lamp_shop", "rim")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_tire_shop")
    b.first = m["block"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m), Shop Floor & Customer Tile Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    # Sealed workshop floor in West service bay area
    b.box(((W + T + PART_X) / 2.0, FLOOR_Y + 0.012, 0.0), (PART_X - W - T - 0.12, 0.024, WZ - 2 * T), m["shop_floor"])
    # Yellow floor bay guide stripes (outboard at bay_cx +- 1.45 m, non-solid)
    for bx in BAY_XS:
        for sgn in (-1, 1):
            b.box((bx + sgn * 1.45, FLOOR_Y + 0.026, 1.60), (0.14, 0.008, 12.60), m["gold"])
    # Bright tiled waiting room floor in East customer wing
    b.box(((PART_X + E - T) / 2.0, FLOOR_Y + 0.014, 0.0), (E - PART_X - T - 0.12, 0.028, WZ - 2 * T), m["tile"])

    # --- 2. Outer Perimeter Walls (y = 0.08 .. 6.20 m) ---
    # South Front Wall (z = +9.00): 2 wide open 4.00 x 3.60 m service bays + open 1.80 x 2.35 m office door + showroom glass
    s_gaps = [
        (BAY_XS[0], BAY_W, FLOOR_Y, FLOOR_Y + BAY_H),
        (BAY_XS[1], BAY_W, FLOOR_Y, FLOOR_Y + BAY_H),
        (5.50, 2.20, 0.90, 3.15),           # Left reception display glass
        (7.80, 1.80, FLOOR_Y, FLOOR_Y + 2.35),   # Open walk-in customer entrance
        (7.80, 1.80, FLOOR_Y + 2.45, 3.15),      # Door transom
        (10.10, 2.20, 0.90, 3.15),          # Right reception display glass
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["block"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Brick lower wainscot on East customer reception front (x = +3.60 .. +12.00)
    for x0, x1 in ((3.60, 6.85), (8.75, 12.00)):
        b.box(((x0 + x1) / 2.0, 0.49, S + 0.02), (x1 - x0, 0.82, 0.06), m["brick"])
    # Service bay steel frames & yellow safety bollards outside the 4.00 m openings
    for bx in BAY_XS:
        for sgn in (-1, 1):
            b.box((bx + sgn * (BAY_W / 2.0 + 0.08), FLOOR_Y + BAY_H / 2.0, S + 0.02), (0.16, BAY_H, 0.14), m["red"])
            b.box((bx + sgn * (BAY_W / 2.0 + 0.24), FLOOR_Y + 0.55, S + 0.14), (0.18, 1.10, 0.18), m["gold"], solid=True)
        b.box((bx, FLOOR_Y + BAY_H + 0.10, S + 0.03), (BAY_W + 0.34, 0.20, 0.16), m["red"])
    # Reception storefront glass, aluminum mullions & swung-in door leaves
    for wx, ww in ((5.50, 2.20), (10.10, 2.20)):
        b.box((wx, 2.025, S - T / 2.0), (ww, 2.25, 0.05), m["glass"])
        b.hit((wx, 2.025, S - T / 2.0), (ww, 2.25, 0.12))
        b.box((wx, 0.90, S - 0.02), (ww + 0.10, 0.07, 0.12), m["aluminum"])
        b.box((wx, 3.16, S - 0.02), (ww + 0.10, 0.07, 0.12), m["aluminum"])
    b.box((7.80, 2.84, S - T / 2.0), (1.80, 0.62, 0.05), m["glass"])
    b.hit((7.80, 2.84, S - T / 2.0), (1.80, 0.62, 0.12))
    for ds in (-1, 1):
        b.box((7.80 + ds * 0.85, FLOOR_Y + 1.16, S - T - 0.45), (0.06, 2.30, 0.84), m["aluminum"])
    # Shallow aluminum rain eyebrow over customer entrance (strictly 0.55 m projection)
    b.box((7.80, 3.45, S + 0.28), (6.80, 0.18, 0.56), m["red"])

    # East Wall (+12.00): two large customer showroom windows
    e_win_zs = (4.50, 0.50)
    b.wall("z", E - T / 2.0, N, S, PARAPET_Y, m["block"],
           gaps=[(z, 2.80, 0.90, 3.15) for z in e_win_zs], thick=T, bottom=FLOOR_Y)
    b.box((E + 0.02, 0.49, 0.0), (0.06, 0.82, WZ), m["brick"])
    for wz in e_win_zs:
        b.box((E - T / 2.0, 2.025, wz), (0.05, 2.25, 2.80), m["glass"])
        b.hit((E - T / 2.0, 2.025, wz), (0.12, 2.25, 2.80))
        b.box((E + 0.02, 0.90, wz), (0.10, 0.07, 2.90), m["aluminum"])
        b.box((E + 0.02, 3.16, wz), (0.10, 0.07, 2.90), m["aluminum"])

    # West Wall (-12.00): high shop clerestory windows
    w_win_zs = (-4.00, 0.50, 5.00)
    b.wall("z", W + T / 2.0, N, S, PARAPET_Y, m["block"],
           gaps=[(z, 2.60, 2.80, 3.90) for z in w_win_zs], thick=T, bottom=FLOOR_Y)
    for wz in w_win_zs:
        b.box((W + T / 2.0, 3.35, wz), (0.05, 1.10, 2.60), m["glass"])
        b.hit((W + T / 2.0, 3.35, wz), (0.12, 1.10, 2.60))

    # North Rear Wall (-9.00): closed rear tire-delivery dock door & staff exit door
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["block"],
           gaps=[(-4.00, 2.80, FLOOR_Y, FLOOR_Y + 2.80), (7.80, 1.10, FLOOR_Y, FLOOR_Y + 2.15)],
           thick=T, bottom=FLOOR_Y)
    b.box((-4.00, FLOOR_Y + 1.40, N + T / 2.0), (2.80, 2.80, 0.12), m["door"], solid=True)
    b.box((7.80, FLOOR_Y + 1.075, N + T / 2.0), (1.10, 2.15, 0.10), m["door_side"], solid=True)

    # --- 3. Classic Crimson/Gold Fascia Stripes, Blank Sign Panel & Flat Roof ---
    # Prominent BLANK SIGN BAND (`sign_panel`, 18.00 x 1.15 m) over bays & reception
    b.box((0.0, 5.15, S + 0.04), (18.00, 1.15, 0.10), m["sign_panel"])
    for sy, sh, mat_s in ((4.26, 0.24, m["red"]), (5.92, 0.20, m["red"]), (4.06, 0.10, m["gold"])):
        b.box((0.0, sy, S + 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((0.0, sy, N - 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((E + 0.03, sy, 0.0), (0.06, sh, WZ + 0.06), mat_s)
        b.box((W - 0.03, sy, 0.0), (0.06, sh, WZ + 0.06), mat_s)
    # Flat dark roof deck inside parapets & coping
    b.box((0.0, ROOF_Y - 0.10, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.06, S - T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"])
    b.box((0.0, PARAPET_Y + 0.06, N + T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"])
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.06, 0.0), (T + 0.10, 0.12, WZ), m["aluminum"])
    b.box((7.50, ROOF_Y + 0.45, -3.50), (2.20, 0.85, 1.80), m["steel"])

    # --- 4. Interior Partition (West Workshop / East Customer Counter Wing) ---
    # Open 1.30 x 2.20 m shop access doorway (z = -2.20) + wide glazed viewing window (z = +3.60)
    b.wall("z", PART_X, N + T, S - T, CEIL_Y, m["block"],
           gaps=[(-2.20, 1.30, FLOOR_Y, FLOOR_Y + 2.20), (3.60, 4.40, 1.15, 2.85)],
           thick=0.24, bottom=FLOOR_Y)
    b.box((PART_X, 2.00, 3.60), (0.05, 1.70, 4.40), m["glass"])
    b.hit((PART_X, 2.00, 3.60), (0.12, 1.70, 4.40))

    # --- 5. Workshop Interior: Stowed Doors, Outboard 2-Post Lifts & Rear Tire Racks ---
    for bx in BAY_XS:
        # Stowed sectional overhead garage door at y = 4.25 m (2.35 m clear above Borg 220!)
        b.box((bx, 4.25, 6.20), (BAY_W - 0.08, 0.10, 3.40), m["door"])
        for sgn in (-1, 1):
            b.box((bx + sgn * (BAY_W / 2.0 - 0.04), 4.25, 6.20), (0.07, 0.07, 3.60), m["steel"])
            # Two-post hydraulic lift columns spaced cleanly outboard at bx +- 2.40 m (4.80 m clear!)
            b.box((bx + sgn * 2.40, FLOOR_Y + 1.80, 1.20), (0.28, 3.60, 0.34), m["red"], solid=True)
            b.box((bx + sgn * 2.10, FLOOR_Y + 0.10, 1.20), (0.36, 0.08, 0.14), m["steel"])
        b.box((bx, FLOOR_Y + 3.62, 1.20), (5.08, 0.18, 0.24), m["red"])
        # Bright high-bay workshop ceiling lights
        for lz in (-2.50, 3.20):
            b.box((bx, CEIL_Y - 0.06, lz), (1.80, 0.06, 0.60), m["lamp_shop"])

    # Rear workshop tire racks, red tool chest & compressor (all behind z = -6.80 -> 13.8 m clear bays!)
    _tire_rack(b, m, -8.80, -7.80, along="x", count=7)
    _tire_rack(b, m, 0.40, -7.80, along="x", count=6)
    b.box((-4.20, FLOOR_Y + 0.52, -7.75), (1.60, 1.04, 0.72), m["red"], solid=True)

    # --- 6. East Customer Reception & Side Service Counter (x = +3.85 .. +11.65) ---
    # Side counter running along the back-center (z = -0.20, x = +5.20 .. +10.20) leaving broad walkable lobby!
    b.box((7.80, FLOOR_Y + 0.52, -0.20), (5.20, 1.04, 0.90), m["counter"], solid=True)
    b.box((7.80, FLOOR_Y + 1.06, -0.20), (5.36, 0.08, 1.04), m["counter_top"], solid=True)
    # Tire display rack along East wall (x = +11.20, z = +3.20) visible through front/east glass!
    _tire_rack(b, m, 11.15, 3.20, along="z", count=6)
    # Waiting room chairs along West-front corner of lobby (x = +4.65, z = +5.20)
    for cz in (4.00, 5.10, 6.20):
        b.box((4.45, FLOOR_Y + 0.42, cz), (0.64, 0.12, 0.60), m["chair"], solid=True)
        b.box((4.18, FLOOR_Y + 0.68, cz), (0.12, 0.52, 0.60), m["chair"], solid=True)
    for lz in (-3.20, 2.20, 6.20):
        b.box((7.80, CEIL_Y - 0.06, lz), (2.40, 0.06, 0.65), m["lamp_shop"])

    notes = (
        "Midwest kit two-bay roadside tire shop (`kit_tire_shop`, exact 24.00 x 18.00 m Crossroads "
        "strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 6.20 m; no forecourt). "
        "West two-bay workshop has two wide open drive-in bays (4.00 x 3.60 m at x = -7.60 and -0.60; "
        "Borg 220 clears mirrors by 0.635 m/side and cab roof by 1.70 m), 13.80 m clear bay depth ahead "
        "of rear tire racks, stowed overhead doors, and outboard 2-post lifts (4.80 m clear between "
        "posts so +-2.25 m exit probes pass freely). East reception wing has open 1.80 x 2.35 m front "
        "door, glass front, side service counter, tire displays, waiting chairs, and interior door + "
        "window into the bays. Blank `sign_panel` (18.00 x 1.15 m). Front faces +Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_tire_shop", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_tire_shop", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
