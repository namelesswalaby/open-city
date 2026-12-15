"""Midwest Kit: three-storey highway interior-corridor hotel (`kit_road_hotel`).

Built to the exact 60.00 x 14.00 m Crossroads main-drag footprint (`tools/plan_oxgate_crossroads.py`,
Main north: frontage 60 m along X, depth 14 m along Z, three storeys; no forecourt/lot).

Features:
  * Exact footprint: 60.00 x 14.00 m (three storeys: floor 1 at 0.08 m, floors 2-3 at 3.80 m
    & 7.00 m, eaves 10.20 m, hipped roof 12.60 m, central pediment crest 13.40 m).
  * Sheltered central front entrance (+Z) recessed 2.60 m inside the 14 m footprint under
    the upper-floor overhang (4 limestone/brick piers, open 2.40 x 2.50 m glass double doors)
    beneath a prominent blank fascia sign band (`sign_panel`, 11.40 x 1.15 m).
  * Walkable 24.0 x 10.7 m central hotel lobby: mahogany/stone reception desk, dedicated
    West luggage space with brass bellman's luggage cart & padded luggage bench, East lounge
    seating & breakfast sideboard, shut elevator doors, and an open rear garden/parking exit
    (1.60 x 2.25 m on -Z). Upper floors & flanking guest wings modelled as clean shells.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stucco": "#e6dfd0",          # Warm sand-cream hotel upper storeys
    "brick": "#8d4d3a",           # Ground-floor red-brown brick base & entry piers
    "limestone": "#d8d0c0",       # Belt courses, window sills, entry cornice
    "navy": "#253e59",            # Accent fascia trim & lounge upholstery
    "roof": "#42474c",            # Dark architectural slate hipped roof
    "sign_panel": "#f5f1e6",      # Blank sign band over central sheltered entry
    "glass": "#253845",
    "bronze": "#3a342e",
    "brass": "#c29c46",           # Bellman's luggage cart & elevator trim
    "concrete": "#908f89",
    "tile": "#e3ded2",            # Lobby porcelain tile floor
    "rug": "#384f63",             # Lounge carpet inlay
    "plaster": "#f0ece2",
    "wood": "#5d3d2b",            # Reception desk & luggage bench frame
    "marble": "#e8e4da",
    "elevator": "#8c939a",        # Shut stainless elevator doors
    "ac": "#c4c6c2",
    "lamp_hotel": "#fff4d6",
    "dark": "#1c1e20",
}

WX, WZ = 60.00, 14.00             # Exact 60.00 x 14.00 m Crossroads Main north footprint
W, E = -WX / 2.0, WX / 2.0        # -30.00 .. +30.00
N, S = -WZ / 2.0, WZ / 2.0        # -7.00 .. +7.00
LOBBY_W, LOBBY_E = -12.00, 12.00  # 24.0 m central walkable lobby
ENTRY_Z = 4.40                    # Sheltered front entry recessed 2.60 m inside S = +7.00
T = 0.32
F1_Y = 0.08
F2_Y = 3.80
F3_Y = 7.00
EAVE_Y = 10.20
ROOF_Y = 12.60


def _hotel_win(b, m, x, y0, z_face, sgn):
    """Standard framed hotel guestroom window with limestone sill & PTAC louver below."""
    b.box((x, y0 + 1.48, z_face + sgn * 0.02), (1.90, 1.48, 0.06), m["glass"])
    b.box((x, y0 + 0.72, z_face + sgn * 0.05), (2.06, 0.08, 0.12), m["limestone"])
    b.box((x, y0 + 2.24, z_face + sgn * 0.05), (2.06, 0.10, 0.12), m["limestone"])
    b.box((x, y0 + 0.44, z_face + sgn * 0.03), (0.86, 0.34, 0.06), m["ac"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "marble", "elevator", "lamp_hotel")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_road_hotel")
    b.first = m["stucco"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m) & Central Lobby Tile Floor ---
    b.box((0.0, (F1_Y - 0.45) / 2.0, 0.0), (WX, F1_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, F1_Y + 0.014, (N + ENTRY_Z) / 2.0), (LOBBY_E - LOBBY_W - 0.30, 0.028, ENTRY_Z - N - 2 * T), m["tile"])
    # Inset lounge carpet on East lobby side (+5.6 .. +11.2, +0.022 clear of tile)
    b.box((8.40, F1_Y + 0.022, -0.60), (5.40, 0.014, 7.20), m["rug"])

    # --- 2. Ground Floor (y = 0.08 .. 3.80): Solid Flanking Guest Wings + Open Central Sheltered Lobby ---
    # 2a. West & East Solid Ground-Floor Guestroom Wings (-30..-12 and +12..+30, full depth -7..+7)
    for sx, x0, x1 in ((-1, W, LOBBY_W), (1, LOBBY_E, E)):
        b.box(((x0 + x1) / 2.0, (F1_Y + F2_Y) / 2.0, 0.0), (x1 - x0, F2_Y - F1_Y, WZ), m["brick"], solid=True)
        for k in range(4):
            wx = x0 + 2.25 + k * 4.50
            _hotel_win(b, m, wx, F1_Y + 0.20, S, 1)
            _hotel_win(b, m, wx, F1_Y + 0.20, N, -1)

    # 2b. Sheltered Central Lobby Entry Wall (z = +4.40, x = -12..+12): OPEN 2.40 x 2.50 m glass double doors!
    b.wall("x", ENTRY_Z - T / 2.0, LOBBY_W, LOBBY_E, F2_Y, m["brick"],
           gaps=[(-7.20, 6.20, 0.45, 3.15), (0.00, 2.40, F1_Y, F1_Y + 2.50),
                 (0.00, 2.40, F1_Y + 2.60, 3.15), (7.20, 6.20, 0.45, 3.15)], thick=T, bottom=F1_Y)
    for wx, ww in ((-7.20, 6.20), (7.20, 6.20)):
        b.box((wx, 1.80, ENTRY_Z - T / 2.0), (ww, 2.70, 0.05), m["glass"])
        b.hit((wx, 1.80, ENTRY_Z - T / 2.0), (ww, 2.70, 0.12))
        b.box((wx, 0.45, ENTRY_Z - 0.02), (ww + 0.10, 0.08, 0.12), m["bronze"])
        b.box((wx, 3.16, ENTRY_Z - 0.02), (ww + 0.10, 0.08, 0.12), m["bronze"])
    b.box((0.0, 2.92, ENTRY_Z - T / 2.0), (2.40, 0.50, 0.05), m["glass"])
    b.hit((0.0, 2.92, ENTRY_Z - T / 2.0), (2.40, 0.50, 0.12))
    for ds in (-1, 1):
        b.box((ds * 1.15, F1_Y + 1.24, ENTRY_Z - T - 0.54), (0.06, 2.44, 1.00), m["bronze"])

    # Sheltered Loggia Support Piers along z = +6.68 (framing the 6.40 m wide central entrance mouth!)
    for px in (-11.60, -3.40, 3.40, 11.60):
        b.box((px, (F1_Y + F2_Y) / 2.0, S - 0.34), (0.68, F2_Y - F1_Y, 0.68), m["brick"], solid=True)
        b.box((px, F1_Y + 0.30, S - 0.34), (0.78, 0.60, 0.78), m["limestone"])
    b.box((0.0, F2_Y - 0.06, (ENTRY_Z + S) / 2.0), (6.00, 0.04, 0.60), m["lamp_hotel"])

    # 2c. Lobby Rear Wall (z = -7.00, x = -12..+12): OPEN 1.60 x 2.25 m rear exit (+8.20) + lounge window
    b.wall("x", N + T / 2.0, LOBBY_W, LOBBY_E, F2_Y, m["brick"],
           gaps=[(8.20, 1.60, F1_Y, F1_Y + 2.25), (2.00, 4.40, 0.85, 2.85)], thick=T, bottom=F1_Y)
    b.box((2.00, 1.85, N + T / 2.0), (4.40, 2.00, 0.05), m["glass"])
    b.hit((2.00, 1.85, N + T / 2.0), (4.40, 2.00, 0.12))
    for ds in (-1, 1):
        b.box((8.20 + ds * 0.76, F1_Y + 1.10, N + T + 0.42), (0.06, 2.20, 0.78), m["bronze"])

    # --- 3. Upper Two Storeys (y = 3.80 .. 10.20 m): Clean Full-Width Hotel Shell + 12 Window Bays/Floor ---
    b.box((0.0, (F2_Y + EAVE_Y) / 2.0, 0.0), (WX, EAVE_Y - F2_Y, WZ), m["stucco"], solid=True)
    # Limestone belt courses at floor 2 (3.80) & eaves (10.10)
    for by in (F2_Y, EAVE_Y - 0.10):
        b.box((0.0, by, 0.0), (WX + 0.24, 0.24, WZ + 0.24), m["limestone"])
    # 12 rhythmic guestroom windows along both South & North facades on floors 2 & 3
    for y0 in (F2_Y + 0.10, F3_Y + 0.10):
        for k in range(12):
            wx = -27.50 + k * 5.00
            _hotel_win(b, m, wx, y0, S, 1)
            _hotel_win(b, m, wx, y0, N, -1)
    # Side stairwell windows on West (-30) & East (+30) end walls
    for sgn, xf in ((-1, W), (1, E)):
        for y0 in (F2_Y + 0.30, F3_Y + 0.30):
            b.box((xf + sgn * 0.02, y0 + 1.35, 0.0), (0.06, 1.80, 2.20), m["glass"])

    # --- 4. Hipped Architectural Roof (10.20 .. 12.60 m) & Central Entry Pediment with Blank Sign Band ---
    b.seen.prism((0.0, 0.0, EAVE_Y + 0.04, WX + 0.56, WZ + 0.56),
                 (0.0, 0.0, ROOF_Y, WX - 12.00, 0.60), m["roof"])
    b.solid.prism((0.0, 0.0, EAVE_Y + 0.04, WX + 0.56, WZ + 0.56),
                  (0.0, 0.0, ROOF_Y, WX - 12.00, 0.60), m["stucco"])
    # Central projecting entrance crown gable/parapet above the sheltered door (x = -7.0 .. +7.0)
    b.box((0.0, 11.45, S - 0.10), (14.00, 2.50, 0.60), m["stucco"], solid=True)
    b.box((0.0, 12.80, S - 0.08), (14.40, 0.24, 0.72), m["navy"])
    # Prominent BLANK SIGN PANEL (`sign_panel`, 11.40 x 1.15 m) on the central hotel crown!
    b.box((0.0, 11.45, S + 0.24), (11.40, 1.15, 0.10), m["sign_panel"])
    # Secondary blank sign valance right over the sheltered ground-floor portico!
    b.box((0.0, 4.18, S + 0.14), (8.60, 0.54, 0.08), m["sign_panel"])

    # --- 5. Walkable Lobby Interior: Reception Desk, Dedicated Luggage Space & East Lounge ---
    # 5a. Central Front Reception Desk (z = -2.40, x = -3.80 .. +3.80) facing the sheltered doors
    b.box((0.0, F1_Y + 0.54, -2.40), (7.60, 1.08, 0.92), m["wood"], solid=True)
    b.box((0.0, F1_Y + 1.10, -2.40), (7.80, 0.08, 1.08), m["marble"], solid=True)
    b.box((0.0, F1_Y + 1.95, -5.80), (5.60, 2.40, 0.16), m["wood"])            # Wood backdrop feature wall
    # 5b. Dedicated West Luggage Holding Space (x = -11.5 .. -5.2, z = -4.2 .. +1.6)
    # Brass bellman's luggage cart + padded luggage benches + twin shut stainless elevator doors!
    b.box((-7.60, F1_Y + 0.14, 0.40), (1.20, 0.16, 0.72), m["rug"], solid=True)       # luggage cart deck
    for sx in (-0.54, 0.54):
        b.box((-7.60 + sx, F1_Y + 0.96, 0.40), (0.06, 1.60, 0.06), m["brass"])
    b.box((-7.60, F1_Y + 1.76, 0.40), (1.14, 0.06, 0.06), m["brass"])                 # top hanging bar
    b.box((-10.80, F1_Y + 0.42, 0.80), (1.20, 0.16, 2.80), m["wood"], solid=True)     # luggage rack bench
    # Twin shut stainless elevator doors on rear-West lobby wall (-8.60 & -6.40, z = -6.58)
    for ex in (-8.80, -6.60):
        b.box((ex, F1_Y + 1.15, N + T + 0.05), (1.35, 2.30, 0.10), m["elevator"])
        b.box((ex, F1_Y + 2.34, N + T + 0.07), (1.55, 0.12, 0.12), m["brass"])
    # 5c. East Lobby Lounge Sofas & Breakfast Sideboard (x = +6.2 .. +11.2)
    b.box((8.60, F1_Y + 0.42, 1.60), (2.40, 0.32, 0.86), m["navy"], solid=True)
    b.box((8.60, F1_Y + 0.72, 2.00), (2.40, 0.58, 0.16), m["navy"], solid=True)
    b.box((8.60, F1_Y + 0.34, 0.20), (1.40, 0.42, 0.72), m["wood"], solid=True)       # coffee table
    b.box((11.25, F1_Y + 0.48, -2.40), (0.85, 0.96, 4.20), m["wood"], solid=True)     # breakfast sideboard
    for lx in (-7.0, 0.0, 7.0):
        b.box((lx, F2_Y - 0.10, 0.40), (2.40, 0.06, 0.70), m["lamp_hotel"])

    notes = (
        "Midwest kit three-storey highway interior-corridor hotel (`kit_road_hotel`, exact 60.00 x "
        "14.00 m Crossroads Main north footprint from `tools/plan_oxgate_crossroads.py`, eaves "
        "10.20 m, hipped roof 12.60 m, entry crest 13.40 m; no forecourt/lot). Central 2.60 m "
        "recessed sheltered entrance loggia (+Z) with 4 brick/limestone piers and open 2.40 x 2.50 m "
        "glass double doors beneath blank `sign_panel` bands (11.4 x 1.15 m crown, 8.6 x 0.54 m "
        "portico). Walkable 24.0 x 10.7 m lobby with mahogany/marble reception desk, West luggage "
        "holding space (brass bellman's cart, luggage bench, shut elevators), East lounge & breakfast "
        "sideboard, and open 1.60 x 2.25 m rear exit (-Z). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_road_hotel", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_road_hotel", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 5.5, 0.0)))


if __name__ == "__main__":
    build()
