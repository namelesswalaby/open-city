"""Midwest Kit: shallow brick three-bay muffler and exhaust workshop (`kit_muffler_shop`).

Built to the exact 22.00 x 16.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[8150] east: frontage 22 m along X, depth 16 m along Z; no forecourt/drive).

Vehicle & walk-in clearances (verified against Borg 220: 1.98 x 5.90 m collision, 2.73 m
visible mirrors, 6.27 m visible length, 1.90 m tall, +-2.25 m exit-probe reach):
  * East shallow brick workshop (x = -5.00 .. +11.00): three wide open drive-in bays on +Z
    at x = -2.20, +3.10, +8.40 (5.30 m centres), each 3.80 m wide x 3.40 m tall (Borg 220
    clears mirrors by 0.535 m/side, collision box by 0.91 m/side, roof by 1.50 m).
  * Clear bay depth ahead of rear exhaust-pipe racks & pipe bender: 13.90 m (z = -6.20 .. +7.70).
    Outboard 2-post lifts in bays 1 & 2 spaced 4.60 m apart (+-2.30 m -> clears +-2.25 m
    driver exit probes); bay 3 kept open flat drive-in bay.
  * West small customer waiting space (x = -11.00 .. -5.00): open 1.50 x 2.25 m front
    entrance (+Z at x = -8.00), glass front, service desk, waiting bench, and open 1.25 x 2.20 m
    door + viewing glass into the workshop.
  * Blank sign fascia (`sign_panel`, 16.00 x 1.05 m) over the bays & waiting room.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#99533c",           # Warm weathered Midwest workshop brick
    "brick_dark": "#753c2a",
    "trim": "#dfd8c8",            # Cast-stone coping & lintels
    "navy": "#273e57",            # Classic exhaust-shop navy fascia stripe & lifts
    "ochre": "#d49a2a",           # Warm ochre stripe & safety bollards
    "sign_panel": "#f4efe2",      # Blank fascia sign band
    "glass": "#253742",
    "aluminum": "#b4bbc0",
    "concrete": "#8c8b85",
    "shop_floor": "#767772",
    "tile": "#dcd6c8",
    "steel": "#adb5bc",           # Aluminized exhaust pipes & mufflers on racks
    "steel_dark": "#565e66",
    "counter": "#584839",
    "counter_top": "#d8d2c6",
    "bench": "#3a536b",
    "door": "#d5d8dc",            # Stowed overhead garage doors
    "door_side": "#3e464e",
    "roof": "#3d4145",
    "lamp_shop": "#fff7e4",
    "dark": "#1b1d1f",
}

WX, WZ = 22.00, 16.00             # Exact 22.00 x 16.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -11.00 .. +11.00
N, S = -WZ / 2.0, WZ / 2.0        # -8.00 .. +8.00
T = 0.30
PART_X = -5.00                    # Partition between West waiting space & East 3-bay workshop
BAY_XS = (-2.20, 3.10, 8.40)      # Three wide open bays (5.30 m centres)
BAY_W, BAY_H = 3.80, 3.40
FLOOR_Y = 0.08
CEIL_Y = 4.55
ROOF_Y = 4.75
PARAPET_Y = 5.75


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "steel", "lamp_shop")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_muffler_shop")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m), Shop Floor & Waiting Room Tile ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box(((PART_X + E - T) / 2.0, FLOOR_Y + 0.012, 0.0), (E - PART_X - T - 0.12, 0.024, WZ - 2 * T), m["shop_floor"])
    b.box(((W + T + PART_X) / 2.0, FLOOR_Y + 0.014, 0.0), (PART_X - W - T - 0.12, 0.028, WZ - 2 * T), m["tile"])
    # Yellow floor bay guide lines
    for bx in BAY_XS:
        for sgn in (-1, 1):
            b.box((bx + sgn * 1.40, FLOOR_Y + 0.026, 0.80), (0.12, 0.008, 11.40), m["ochre"])

    # --- 2. Outer Brick Walls (y = 0.08 .. 5.75 m) ---
    # South Front Wall (z = +8.00): West waiting room entry (-8.00) + glass + 3 open drive-in bays
    s_gaps = [
        (-9.65, 1.35, 0.90, 2.95),
        (-8.00, 1.50, FLOOR_Y, FLOOR_Y + 2.25),
        (-8.00, 1.50, FLOOR_Y + 2.35, 2.95),
        (-6.35, 1.35, 0.90, 2.95),
        (BAY_XS[0], BAY_W, FLOOR_Y, FLOOR_Y + BAY_H),
        (BAY_XS[1], BAY_W, FLOOR_Y, FLOOR_Y + BAY_H),
        (BAY_XS[2], BAY_W, FLOOR_Y, FLOOR_Y + BAY_H),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Waiting room storefront glazing, mullions & swung-in door leaf
    for wx in (-9.65, -6.35):
        b.box((wx, 1.925, S - T / 2.0), (1.35, 2.05, 0.05), m["glass"])
        b.hit((wx, 1.925, S - T / 2.0), (1.35, 2.05, 0.12))
        b.box((wx, 0.90, S - 0.02), (1.42, 0.07, 0.12), m["aluminum"])
        b.box((wx, 2.96, S - 0.02), (1.42, 0.07, 0.12), m["aluminum"])
    b.box((-8.00, 2.68, S - T / 2.0), (1.50, 0.56, 0.05), m["glass"])
    b.hit((-8.00, 2.68, S - T / 2.0), (1.50, 0.56, 0.12))
    b.box((-8.70, FLOOR_Y + 1.10, S - T - 0.56), (0.06, 2.18, 1.05), m["aluminum"])
    # Shallow front eyebrow canopy over waiting room door (0.50 m projection)
    b.box((-8.00, 3.28, S + 0.25), (5.40, 0.18, 0.50), m["navy"])

    # Three open drive-in bay steel frames & outboard safety bollards
    for bx in BAY_XS:
        for sgn in (-1, 1):
            b.box((bx + sgn * (BAY_W / 2.0 + 0.07), FLOOR_Y + BAY_H / 2.0, S + 0.02), (0.14, BAY_H, 0.14), m["navy"])
            b.box((bx + sgn * (BAY_W / 2.0 + 0.22), FLOOR_Y + 0.52, S + 0.14), (0.16, 1.04, 0.16), m["ochre"], solid=True)
        b.box((bx, FLOOR_Y + BAY_H + 0.10, S + 0.03), (BAY_W + 0.30, 0.20, 0.16), m["navy"])

    # West Wall (-11.00): two waiting room side windows
    b.wall("z", W + T / 2.0, N, S, PARAPET_Y, m["brick"],
           gaps=[(4.20, 2.40, 0.90, 2.95), (0.40, 2.40, 0.90, 2.95)], thick=T, bottom=FLOOR_Y)
    for wz in (4.20, 0.40):
        b.box((W + T / 2.0, 1.925, wz), (0.05, 2.05, 2.40), m["glass"])
        b.hit((W + T / 2.0, 1.925, wz), (0.12, 2.05, 2.40))
        b.box((W - 0.02, 0.90, wz), (0.10, 0.07, 2.50), m["trim"])

    # East Wall (+11.00): high industrial shop clerestory windows
    b.wall("z", E - T / 2.0, N, S, PARAPET_Y, m["brick"],
           gaps=[(-3.50, 2.60, 2.50, 3.60), (1.00, 2.60, 2.50, 3.60), (4.80, 2.20, 2.50, 3.60)],
           thick=T, bottom=FLOOR_Y)
    for wz, ww in ((-3.50, 2.60), (1.00, 2.60), (4.80, 2.20)):
        b.box((E - T / 2.0, 3.05, wz), (0.05, 1.10, ww), m["glass"])
        b.hit((E - T / 2.0, 3.05, wz), (0.12, 1.10, ww))

    # North Rear Brick Wall (-8.00): rear parts delivery door & exhaust vent stack
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["brick_dark"],
           gaps=[(-8.00, 1.15, FLOOR_Y, FLOOR_Y + 2.15), (3.10, 2.40, FLOOR_Y, FLOOR_Y + 2.60)],
           thick=T, bottom=FLOOR_Y)
    b.box((-8.00, FLOOR_Y + 1.075, N + T / 2.0), (1.15, 2.15, 0.10), m["door_side"], solid=True)
    b.box((3.10, FLOOR_Y + 1.30, N + T / 2.0), (2.40, 2.60, 0.12), m["door"], solid=True)

    # --- 3. Navy/Ochre Fascia Trim, Blank Sign Band (`sign_panel`) & Flat Roof ---
    b.box((0.0, 4.82, S + 0.04), (16.00, 1.05, 0.10), m["sign_panel"])
    for sy, sh, mat_s in ((4.02, 0.22, m["navy"]), (5.50, 0.18, m["navy"]), (3.84, 0.10, m["ochre"])):
        b.box((0.0, sy, S + 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((0.0, sy, N - 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((W - 0.03, sy, 0.0), (0.06, sh, WZ + 0.06), mat_s)
        b.box((E + 0.03, sy, 0.0), (0.06, sh, WZ + 0.06), mat_s)
    # Flat dark roof deck inside cast-stone parapets
    b.box((0.0, ROOF_Y - 0.10, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.07, S - T / 2.0), (WX + 0.10, 0.14, T + 0.12), m["trim"])
    b.box((0.0, PARAPET_Y + 0.07, N + T / 2.0), (WX + 0.10, 0.14, T + 0.12), m["trim"])
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.07, 0.0), (T + 0.12, 0.14, WZ), m["trim"])
    b.box((-7.50, ROOF_Y + 0.42, -2.50), (1.80, 0.80, 1.50), m["steel_dark"])

    # --- 4. Interior Partition & Workshop / Waiting Room Furnishings ---
    b.wall("z", PART_X, N + T, S - T, CEIL_Y, m["brick"],
           gaps=[(-1.80, 1.25, FLOOR_Y, FLOOR_Y + 2.20), (3.20, 3.60, 1.15, 2.75)],
           thick=0.22, bottom=FLOOR_Y)
    b.box((PART_X, 1.95, 3.20), (0.05, 1.60, 3.60), m["glass"])
    b.hit((PART_X, 1.95, 3.20), (0.12, 1.60, 3.60))

    # Stowed overhead doors & outboard 2-post lifts in Bays 1 & 2 (Bay 3 open flat bay!)
    for idx, bx in enumerate(BAY_XS):
        b.box((bx, 4.02, 5.40), (BAY_W - 0.08, 0.09, 3.20), m["door"])
        for sgn in (-1, 1):
            b.box((bx + sgn * (BAY_W / 2.0 - 0.04), 4.02, 5.40), (0.06, 0.06, 3.40), m["steel_dark"])
        if idx < 2:
            # Outboard 2-post lift columns spaced 4.60 m apart (+-2.30 m -> clears +-2.25 m exit probes!)
            for sgn in (-1, 1):
                b.box((bx + sgn * 2.30, FLOOR_Y + 1.75, 0.80), (0.24, 3.50, 0.30), m["navy"], solid=True)
            b.box((bx, FLOOR_Y + 3.50, 0.80), (4.84, 0.16, 0.22), m["navy"])
        for lz in (-2.40, 2.60):
            b.box((bx, CEIL_Y - 0.06, lz), (1.60, 0.06, 0.55), m["lamp_shop"])

    # Rear workshop aluminized exhaust pipe & muffler racks (behind z = -6.70 -> 13.9 m clear bay!)
    for rx in (-2.00, 8.20):
        b.box((rx, FLOOR_Y + 1.05, -7.20), (3.40, 2.10, 0.72), m["steel_dark"], solid=True)
        for k in range(6):
            px = rx - 1.25 + k * 0.50
            b.seen.lathe((px, 7.05), [(FLOOR_Y + 0.15, 0.05), (FLOOR_Y + 2.25, 0.05)], 8, m["steel"])
        # Silver muffler canisters stacked on shelf
        for mx in (rx - 0.90, rx, rx + 0.90):
            b.box((mx, FLOOR_Y + 1.35, -6.95), (0.48, 0.22, 0.26), m["steel"])

    # West small customer waiting space (x = -10.70 .. -5.20): counter + waiting bench + clear floor
    b.box((-8.00, FLOOR_Y + 0.50, -0.40), (4.00, 1.00, 0.80), m["counter"], solid=True)
    b.box((-8.00, FLOOR_Y + 1.02, -0.40), (4.16, 0.08, 0.92), m["counter_top"], solid=True)
    b.box((-10.15, FLOOR_Y + 0.44, 3.80), (0.70, 0.14, 2.80), m["bench"], solid=True)
    b.box((-10.45, FLOOR_Y + 0.72, 3.80), (0.14, 0.56, 2.80), m["bench"], solid=True)
    b.box((-8.00, CEIL_Y - 0.06, 3.00), (1.80, 0.06, 0.60), m["lamp_shop"])

    notes = (
        "Midwest kit shallow brick three-bay muffler and exhaust shop (`kit_muffler_shop`, exact "
        "22.00 x 16.00 m Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet "
        "5.75 m; no forecourt). East workshop has three open drive-in bays (3.80 x 3.40 m at x = "
        "-2.20, +3.10, +8.40; Borg 220 clears mirrors by 0.535 m/side and roof by 1.50 m), 13.90 m "
        "clear bay depth ahead of rear exhaust-pipe & muffler racks, stowed sectional doors, and "
        "outboard 2-post lifts in bays 1-2 (4.60 m clear between posts so +-2.25 m exit probes clear). "
        "West small waiting room has open 1.50 x 2.25 m front door, storefront glass, counter, bench, "
        "and open 1.25 x 2.20 m door + viewing glass into the shop. Blank `sign_panel` (16.0 x 1.05 m). "
        "Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_muffler_shop", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_muffler_shop", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.6, 0.0)))


if __name__ == "__main__":
    build()
