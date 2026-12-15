"""Midwest Kit: highway furniture gallery & showroom (`kit_furniture_store`).

Built to the exact 30.00 x 20.00 m Crossroads main-drag footprint (`tools/plan_oxgate_crossroads.py`,
Main south: frontage 30 m along X, depth 20 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 30.00 x 20.00 m (warm cream-tan brick & walnut-cedar showroom facade, 5.80 m
    parapet rising to a 6.55 m central entry crest with blank `sign_panel` 14.00 x 1.15 m; no
    forecourt).
  * Broad 10.0 m West & East showcase display windows (sill 0.28 m to 3.60 m) flanking a 1.20 m
    recessed timber-soffit front vestibule with open 2.40 x 2.55 m double entrance doors (+Z).
  * Walkable showroom floor arranged in four distinct room vignettes with rugs, low half-wall
    room dividers, and a wide 4.80 m clear central oak promenade:
    - Front-West: Living Room group (terracotta sofa, armchair, walnut coffee table, rug).
    - Front-East: Formal Dining group (long oak table, 6 upholstered chairs, credenza, rug).
    - Rear-West: Bedroom Suite group (queen headboard bed, nightstands, dresser, rug).
    - Rear-East: Open Showroom Desk & Rear Delivery Staging Bay with an open 2.60 x 2.40 m
      passage straight to an open 3.20 x 3.00 m rear delivery bay door (-Z, +8.50) and an open
      1.40 x 2.25 m rear staff door (-Z, -8.50).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b89b78",           # Warm blonde Midwest showroom brick
    "cedar": "#6e472d",           # Rich walnut-cedar fascia & entry soffit
    "stone": "#ded8ca",           # Cream limestone coping, piers & entry portal
    "sign_panel": "#f6f2e8",      # Prominent blank gallery sign panel
    "glass": "#223442",
    "bronze": "#4c4338",          # Architectural bronze storefront mullions
    "concrete": "#908e88",
    "wood_floor": "#b59066",      # Warm oak showroom promenade floor
    "carpet": "#cfc6b8",          # Neutral oatmeal vignette carpeting
    "rug_rust": "#8f4938",
    "rug_sage": "#586e5c",
    "rug_navy": "#3b4e66",
    "plaster": "#efeae0",
    "sofa_rust": "#964e3b",       # Upholstered sofa & armchair
    "sofa_cream": "#dfd7c8",      # Bed & dining chair upholstery
    "oak": "#7c5534",             # Dining table, coffee table, dresser, credenza
    "bed_blue": "#48617a",
    "steel": "#6b737c",           # Rear delivery bay door frame & bumpers
    "door": "#4d3c2e",
    "roof": "#494745",
    "lamp_warm": "#fff1cc",
}

WX, WZ = 30.00, 20.00             # Exact 30.00 x 20.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -15.00 .. +15.00
N, S = -WZ / 2.0, WZ / 2.0        # -10.00 .. +10.00
VEST_Z = S - 1.20                 # Recessed 1.20 m entry vestibule (+8.80)
T = 0.28
FLOOR_Y = 0.06
CEIL_Y = 4.40
PARAPET_Y = 5.80
CREST_Y = 6.55


def _living_group(b, m, cx, cz):
    """Living room showroom vignette: rug, 3-seat sofa, armchair & walnut coffee table."""
    b.box((cx, FLOOR_Y + 0.016, cz), (5.20, 0.016, 4.20), m["rug_rust"])
    # 3-seat sofa facing front window (+Z)
    b.box((cx, FLOOR_Y + 0.34, cz - 1.15), (2.50, 0.56, 0.92), m["sofa_rust"], solid=True)
    b.box((cx, FLOOR_Y + 0.72, cz - 1.48), (2.50, 0.44, 0.24), m["sofa_rust"], solid=True)
    # Walnut coffee table
    b.box((cx, FLOOR_Y + 0.32, cz + 0.35), (1.45, 0.46, 0.78), m["oak"], solid=True)
    # Matching lounge armchair angled on West side
    b.box((cx - 1.95, FLOOR_Y + 0.38, cz + 0.35), (0.90, 0.64, 0.90), m["sofa_cream"], solid=True)


def _dining_group(b, m, cx, cz):
    """Formal dining room vignette: rug, oak banquet table, 6 chairs & sideboard."""
    b.box((cx, FLOOR_Y + 0.016, cz), (5.20, 0.016, 4.20), m["rug_sage"])
    b.box((cx, FLOOR_Y + 0.76, cz), (2.60, 0.08, 1.15), m["oak"], solid=True)
    b.box((cx - 0.95, FLOOR_Y + 0.38, cz), (0.14, 0.72, 0.85), m["oak"], solid=True)
    b.box((cx + 0.95, FLOOR_Y + 0.38, cz), (0.14, 0.72, 0.85), m["oak"], solid=True)
    for ox in (-0.85, 0.0, 0.85):
        for sz in (-0.82, 0.82):
            b.box((cx + ox, FLOOR_Y + 0.45, cz + sz), (0.50, 0.82, 0.48), m["sofa_cream"], solid=True)


def _bedroom_group(b, m, cx, cz):
    """Bedroom suite vignette: rug, queen bed with walnut headboard, nightstands & dresser."""
    b.box((cx, FLOOR_Y + 0.016, cz), (5.20, 0.016, 4.40), m["rug_navy"])
    b.box((cx, FLOOR_Y + 0.34, cz - 0.10), (1.85, 0.56, 2.15), m["bed_blue"], solid=True)
    b.box((cx, FLOOR_Y + 0.78, cz - 1.22), (2.00, 1.32, 0.14), m["oak"], solid=True)
    b.box((cx, FLOOR_Y + 0.64, cz - 0.82), (1.55, 0.16, 0.46), m["sofa_cream"])
    for sx in (-1.35, 1.35):
        b.box((cx + sx, FLOOR_Y + 0.32, cz - 0.90), (0.56, 0.58, 0.48), m["oak"], solid=True)
    b.box((cx - 2.10, FLOOR_Y + 0.46, cz + 1.35), (0.56, 0.88, 1.55), m["oak"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_furniture_store")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.06 m) & Showroom Flooring ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.010, (N + VEST_Z) / 2.0), (WX - 2 * T, 0.020, VEST_Z - N - T), m["carpet"])
    # Broad 4.80 m central oak showroom promenade from front doors straight back
    b.box((0.0, FLOOR_Y + 0.014, 1.80), (4.80, 0.014, 14.00), m["wood_floor"])

    # --- 2. Outer Brick Showroom Shell & Broad Showcase Frontage (+Z) ---
    # South Front Wing Walls (z = +10.00, West -15..-3.2 & East +3.2..+15) with huge 10.0 m display glass!
    b.wall("x", S - T / 2.0, W, -3.20, PARAPET_Y, m["brick"],
           gaps=[(-9.10, 10.00, 0.30, 3.60)], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, 3.20, E, PARAPET_Y, m["brick"],
           gaps=[(9.10, 10.00, 0.30, 3.60)], thick=T, bottom=FLOOR_Y)
    for wx in (-9.10, 9.10):
        b.box((wx, 1.95, S - T / 2.0), (10.00, 3.30, 0.06), m["glass"])
        b.hit((wx, 1.95, S - T / 2.0), (10.00, 3.30, 0.14))
        for mx in (-3.33, 0.0, 3.33):
            b.box((wx + mx, 1.95, S - 0.02), (0.08, 3.30, 0.10), m["bronze"])
        b.box((wx, 0.28, S + 0.02), (10.14, 0.10, 0.12), m["stone"])

    # Central Recessed Entry Vestibule (x = -3.20 .. +3.20, z = +8.80 .. +10.00):
    #   OPEN 2.40 x 2.55 m front double doors (0.00) + side lights + cedar soffit!
    b.wall("x", VEST_Z - T / 2.0, -3.20, 3.20, CEIL_Y, m["stone"],
           gaps=[(-2.10, 1.40, 0.30, 3.45), (0.00, 2.40, FLOOR_Y, FLOOR_Y + 2.55),
                 (0.00, 2.40, FLOOR_Y + 2.67, 3.45), (2.10, 1.40, 0.30, 3.45)],
           thick=T, bottom=FLOOR_Y)
    for sx in (-2.10, 2.10):
        b.box((sx, 1.875, VEST_Z - T / 2.0), (1.40, 3.15, 0.05), m["glass"])
        b.hit((sx, 1.875, VEST_Z - T / 2.0), (1.40, 3.15, 0.12))
    b.box((0.0, 3.08, VEST_Z - T / 2.0), (2.40, 0.72, 0.05), m["glass"])
    b.hit((0.0, 3.08, VEST_Z - T / 2.0), (2.40, 0.72, 0.12))
    for ds in (-1, 1):
        b.box((ds * 1.14, FLOOR_Y + 1.25, VEST_Z - T - 0.52), (0.06, 2.46, 1.00), m["door"])
    # Vestibule cheek walls (inset cleanly inside -3.20 & +3.20)
    for sgn in (-1, 1):
        b.wall("z", sgn * (3.20 - T / 2.0), VEST_Z, S - T, CEIL_Y, m["stone"], thick=T, bottom=FLOOR_Y)
    # Recessed cedar entry soffit & warm entry light
    b.box((0.0, CEIL_Y - 0.10, (VEST_Z + S) / 2.0), (6.40, 0.20, S - VEST_Z), m["cedar"], solid=True)
    b.box((0.0, CEIL_Y - 0.21, (VEST_Z + S) / 2.0), (3.40, 0.04, 0.45), m["lamp_warm"])

    # Central Raised Entry Pediment / Crest (x = -7.60 .. +7.60, y = CEIL_Y .. CREST_Y) + BLANK `sign_panel`
    b.box((0.0, (CEIL_Y + CREST_Y) / 2.0, S - 0.62), (15.20, CREST_Y - CEIL_Y, 1.24), m["brick"], solid=True)
    b.box((0.0, CEIL_Y + 0.16, S + 0.02), (WX - 0.08, 0.36, 0.08), m["cedar"])
    b.box((0.0, 5.45, S + 0.05), (14.00, 1.15, 0.12), m["sign_panel"])
    b.box((0.0, CREST_Y + 0.08, S - 0.62), (15.40, 0.16, 1.36), m["stone"])

    # West (-15.00) & East (+15.00) Brick Walls (inset between N+T and S-T) with showroom side display glass
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N + T, S - T, PARAPET_Y, m["brick"],
               gaps=[(5.50, 4.60, 0.45, 3.40), (-1.50, 3.80, 2.20, 3.40)], thick=T, bottom=FLOOR_Y)
        for wz, ww, yb, yt in ((5.50, 4.60, 0.45, 3.40), (-1.50, 3.80, 2.20, 3.40)):
            wh = yt - yb
            b.box((xf - sgn * (T / 2.0), yb + wh / 2.0, wz), (0.05, wh, ww), m["glass"])
            b.hit((xf - sgn * (T / 2.0), yb + wh / 2.0, wz), (0.12, wh, ww))
            b.box((xf + sgn * 0.02, yb - 0.02, wz), (0.10, 0.08, ww + 0.12), m["stone"])

    # North Rear Alley Wall (-10.00): OPEN 3.20 x 3.00 m rear delivery bay door (+8.50) + OPEN 1.40 x 2.25 m staff door (-8.50)
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["brick"],
           gaps=[(-8.50, 1.40, FLOOR_Y, FLOOR_Y + 2.25), (8.50, 3.20, FLOOR_Y, FLOOR_Y + 3.00)],
           thick=T, bottom=FLOOR_Y)
    b.box((-8.50 - 0.64, FLOOR_Y + 1.10, N + T + 0.50), (0.06, 2.18, 0.96), m["door"])
    # Rear delivery bay steel lintel, rolled-up sectional door inside & dock bumper pads
    b.box((8.50, FLOOR_Y + 3.06, N - 0.03), (3.44, 0.14, 0.12), m["steel"])
    b.box((8.50, FLOOR_Y + 2.84, N + T + 0.16), (3.20, 0.34, 0.26), m["door"])
    for bs in (-1.85, 1.85):
        b.box((8.50 + bs, FLOOR_Y + 0.65, N - 0.05), (0.24, 0.85, 0.12), m["bronze"])

    # Roof Deck & Perimeter Stone Coping
    b.box((0.0, CEIL_Y + 0.16, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["roof"], solid=True)
    b.box((-11.30, PARAPET_Y + 0.07, S - 0.16), (7.50, 0.14, 0.38), m["stone"])
    b.box((11.30, PARAPET_Y + 0.07, S - 0.16), (7.50, 0.14, 0.38), m["stone"])
    b.box((0.0, PARAPET_Y + 0.07, N + 0.16), (WX + 0.08, 0.14, 0.38), m["stone"])
    for xf in (W + 0.16, E - 0.16):
        b.box((xf, PARAPET_Y + 0.07, 0.0), (0.38, 0.14, WZ - 0.66), m["stone"])

    # --- 3. Walkable Showroom Room Vignettes, Sales Desk & Rear Delivery Staging Bay ---
    # 3 Styled Room Vignettes with low backdrop room-divider screens (clear 4.80 m central boulevard!)
    _living_group(b, m, -8.80, 5.20)
    _dining_group(b, m, 8.80, 5.20)
    _bedroom_group(b, m, -8.80, -2.40)
    # Low plaster vignette backdrop partitions (z = +1.30 on West & East, keeping center open!)
    b.box((-8.80, FLOOR_Y + 1.15, 1.30), (6.40, 2.30, 0.18), m["plaster"], solid=True)
    b.box((8.80, FLOOR_Y + 1.15, 1.30), (6.40, 2.30, 0.18), m["plaster"], solid=True)
    # Central gallery credenza & lamp display set deep at z = -4.20 (visible straight through open front doors!)
    b.box((0.00, FLOOR_Y + 0.44, -4.40), (3.40, 0.88, 0.72), m["oak"], solid=True)
    b.box((0.00, FLOOR_Y + 0.91, -4.40), (3.52, 0.06, 0.82), m["stone"])

    # Rear Delivery & Stock Staging Wall (z = -5.60) on East side with OPEN 2.60 x 2.40 m loading passage (+4.20)
    b.wall("x", -5.60, 1.60, E - T, CEIL_Y, m["plaster"],
           gaps=[(4.20, 2.60, FLOOR_Y, FLOOR_Y + 2.40)], thick=0.22, bottom=FLOOR_Y)
    b.wall("z", 1.60, N + T, -5.60, CEIL_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)

    # Warm showroom ceiling lighting
    for lx in (-8.80, 0.00, 8.80):
        for lz in (5.20, -1.50):
            b.box((lx, CEIL_Y - 0.06, lz), (3.40, 0.06, 0.50), m["lamp_warm"])

    notes = (
        "Midwest kit highway furniture gallery & showroom (`kit_furniture_store`, exact 30.00 x 20.00 m "
        "Crossroads Main south footprint from `tools/plan_oxgate_crossroads.py`; parapet 5.80 m, "
        "entry crest 6.55 m; no forecourt). Blonde brick, walnut-cedar fascia, stone coping, blank "
        "`sign_panel` (14.00 x 1.15 m), broad 10.0 m West/East showcase display windows, and a 1.20 m "
        "recessed vestibule with open 2.40 x 2.55 m front double doors (+Z). Walkable showroom features "
        "a 4.80 m clear central oak promenade, living/dining/bedroom furniture vignettes with rugs and "
        "low backdrop dividers, central showroom desk, and a rear delivery staging bay with an open "
        "2.60 x 2.40 m interior passage to an open 3.20 x 3.00 m rear delivery bay door (+8.50, -Z) "
        "plus an open 1.40 x 2.25 m rear staff exit (-8.50, -Z). Front faces +Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_furniture_store", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_furniture_store", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.9, 0.0)))


if __name__ == "__main__":
    build()
