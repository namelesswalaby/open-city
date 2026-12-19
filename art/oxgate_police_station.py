"""Standing List Round 7: Oxgate Downtown Municipal Police Station (`oxgate_police_station`).

Design sheet: staging/gemini/design_oxgate_police_station.md
Classic 11.6 x 9.6 m (+ 1.6 m limestone entry plaza) 1956 mid-century Indiana-limestone &
buff-brick Midwest municipal police station a block off Oxgate's courthouse green (+Z street
front, -Z rear patrol alley / sally port):
  * Buff-brick walls over dressed limestone plinth, projecting limestone entrance surround &
    cantilevered brushed-aluminum marquee, continuous mid-century second-storey ribbon windows,
    blank upper parapet frieze `sign_panel` (4.80 x 0.56 m), recessed dark roof deck with
    rooftop mechanical penthouse and tall municipal radio antenna mast (y = 10.6 m).
  * Completely step-free flush terrazzo lobby (y = 0.04 m): open 1.60 x 2.30 m front glass-and-
    aluminum lobby door (+Z, x = 0.0), open 3.40 x 3.20 m rear patrol sally-port bay (-Z,
    x = -2.85) with rolled-up steel door & yellow bollards, and 1.15 x 2.15 m rear officers' door.
  * Walkable ground floor: limestone & oak desk-sergeant counter with framed security glass &
    dispatch terminals, west waiting benches & blank bulletin board `sign_panel`, east 2030
    traffic-citation & public street-camera-map kiosk, and rear patrol briefing table.
  * Front plaza props (+Z): iconic twin glowing police-blue glass globe lanterns on dressed
    limestone pedestals flanking the entry, 4 steel security bollards, blank precinct notice
    board `sign_panel`, and an east emergency intercom call post with blue beacon.

Run with:  python3 art/build.py oxgate_police_station
Writes mods/base/models/oxgate_police_station.glb and art/data/oxgate_police_station.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_buff": "#c7b28f",
    "limestone": "#d6d0c0",
    "police_navy": "#203654",
    "globe_blue": "#3686d6",
    "aluminum": "#b8c0c7",
    "terrazzo_floor": "#dad5c9",
    "concrete_floor": "#9ea2a4",
    "roof_dark": "#3f4348",
    "plaster_in": "#e8e3d6",
    "oak_wood": "#8f653b",
    "steel_grey": "#667078",
    "safety_yellow": "#dfb124",
    "iron_dark": "#2b3036",
    "brass": "#c69e3d",
    "glass_dark": "#2f4654",
    "lamp_glow": "#f6e8aa",
    "screen_teal": "#42b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "globe_blue", "aluminum", "brass", "lamp_glow", "screen_teal", "safety_yellow")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_police_station")
    b.first = m["brick_buff"]

    W, D = 11.60, 9.60       # X: -5.80..+5.80, Z: -4.80..+4.80
    T = 0.30
    FLOOR_Y = 0.04
    MID_CEIL = 3.90
    EAVE_Y = 7.00
    PLAZA_D = 1.60           # Z: +4.80..+6.40

    # --- 1. Foundation Skirt, Limestone Entry Plaza, Rear Alley Pad & Interior Floors ---
    b.box((0.0, -0.225, PLAZA_D / 2.0), (W + 0.24, 0.45, D + PLAZA_D + 0.24), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + PLAZA_D / 2.0), (W + 0.20, FLOOR_Y, PLAZA_D + 0.08), m["limestone"], solid=True)
    b.box((0.0, 0.018, -D / 2.0 - 0.65), (W - 0.80, 0.036, 1.30), m["concrete_floor"], solid=True)
    # Interior terrazzo front lobby & concrete rear patrol sally-port slab
    b.box((0.0, FLOOR_Y / 2.0, 1.40), (W - 0.16, FLOOR_Y, D / 2.0 + 1.20), m["terrazzo_floor"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, -2.50), (W - 0.16, FLOOR_Y, D / 2.0 - 0.40), m["concrete_floor"], solid=True)
    # Yellow wheel-guide strips for rear cruiser sally port (-Z, x = -2.85)
    for s in (-1.10, 1.10):
        b.box((-2.85 + s, FLOOR_Y + 0.005, -2.85), (0.12, 0.01, 3.60), m["safety_yellow"])
    # Ground-floor ceiling slab & recessed dark roof membrane (seated cleanly above cornice slab)
    b.box((0.0, MID_CEIL, 0.0), (W - 0.28, 0.22, D - 0.28), m["plaster_in"], solid=True)
    b.box((0.0, EAVE_Y + 0.08, 0.0), (W - 0.34, 0.12, D - 0.34), m["roof_dark"], solid=True)

    # --- 2. Outer Buff-Brick Walls, Mid-Century Ribbon Windows, Lobby Entry & Rear Sally Port ---
    # Front wall (+Z, z = +4.65): lobby door (0.0, 1.60 x 2.30), twin ground lobby windows (±3.65),
    #   and wide mid-century second-storey ribbon windows (-3.35, 0.0, +3.35)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_buff"],
           gaps=[(0.0, 1.60, FLOOR_Y, FLOOR_Y + 2.30),
                 (-3.65, 2.30, 1.05, 2.60),
                 (3.65, 2.30, 1.05, 2.60),
                 (-3.55, 2.70, 4.65, 6.05),
                 (0.0, 2.70, 4.65, 6.05),
                 (3.55, 2.70, 4.65, 6.05)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear wall (-Z, z = -4.65): sally-port bay (-2.85, 3.40 x 3.20), officers' door (+3.95, 1.15 x 2.15),
    #   and second-storey rear windows
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_buff"],
           gaps=[(-2.85, 3.40, FLOOR_Y, FLOOR_Y + 3.20),
                 (3.95, 1.15, FLOOR_Y, FLOOR_Y + 2.15),
                 (1.35, 2.00, 1.15, 2.55),
                 (-2.85, 2.60, 4.65, 6.05),
                 (2.55, 2.60, 4.65, 6.05)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with ground & upper ribbon windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_buff"],
               gaps=[(2.05, 2.10, 1.10, 2.55),
                     (-1.95, 2.10, 1.10, 2.55),
                     (2.05, 2.40, 4.65, 6.05),
                     (-1.95, 2.40, 4.65, 6.05)],
               thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed Indiana limestone plinth & horizontal mid-century civic bands
    for sx in (-3.32, 3.32):
        b.box((sx, 0.36, D / 2.0 + 0.025), (5.00, 0.64, 0.06), m["limestone"])
    b.box((-5.20, 0.36, -D / 2.0 - 0.025), (1.28, 0.64, 0.06), m["limestone"])
    b.box((1.12, 0.36, -D / 2.0 - 0.025), (4.54, 0.64, 0.06), m["limestone"])
    b.box((5.18, 0.36, -D / 2.0 - 0.025), (1.28, 0.64, 0.06), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.025), 0.36, 0.0), (0.06, 0.64, D + 0.10), m["limestone"])
    # Continuous limestone mid-belt spandrel band (y = 4.10) & upper cornice (y = 6.92)
    b.box((0.0, 4.10, 0.0), (W + 0.18, 0.22, D + 0.18), m["limestone"])
    b.box((0.0, 6.92, 0.0), (W + 0.28, 0.20, D + 0.28), m["limestone"])

    # --- 3. Mid-Century Limestone Entry Surround, Parapet, Blank Frieze Sign & Rooftop Radio Mast ---
    # Projecting central vertical limestone entry bay framing (+Z, x = ±1.42, stopping cleanly under upper cornice at y = 6.92)
    for sx in (-1.42, 1.42):
        b.box((sx, 3.48, D / 2.0 + 0.08), (0.36, 6.88, 0.20), m["limestone"], solid=True)
    # Cantilevered brushed-aluminum mid-century entrance marquee above front doors (y = 3.12)
    b.box((0.0, 3.12, D / 2.0 + 0.72), (3.40, 0.22, 1.44), m["aluminum"], solid=True)
    b.box((0.0, 3.12, D / 2.0 + 1.45), (3.44, 0.12, 0.04), m["police_navy"])
    # Flush marquee downlights on underside
    for lx in (-0.85, 0.85):
        b.box((lx, 2.99, D / 2.0 + 0.85), (0.24, 0.04, 0.24), m["lamp_glow"])

    # Upper limestone parapet band around all four sides + raised front civic tablet crest
    b.box((0.0, 7.30, D / 2.0 - T / 2.0), (W + 0.04, 0.62, T), m["limestone"], solid=True)
    b.box((0.0, 7.72, D / 2.0 - T / 2.0), (5.80, 0.30, T), m["limestone"], solid=True)
    b.box((0.0, 7.91, D / 2.0 - T / 2.0), (5.96, 0.09, T + 0.10), m["aluminum"], solid=True)
    for side in (-1, 1):
        b.box((side * (W / 2.0 - T / 2.0), 7.24, -0.10), (T, 0.48, D - 0.20), m["limestone"], solid=True)
    b.box((0.0, 7.24, -D / 2.0 + T / 2.0), (W - 0.20, 0.48, T), m["limestone"], solid=True)

    # Blank navy-framed front parapet frieze sign_panel (4.80 x 0.54 m) + 3 brushed-aluminum lamps
    b.box((0.0, 7.36, D / 2.0 + 0.04), (4.98, 0.66, 0.07), m["police_navy"])
    b.box((0.0, 7.36, D / 2.0 + 0.075), (4.80, 0.54, 0.04), m["sign_panel"])
    for lx in (-1.65, 0.0, 1.65):
        b.box((lx, 7.76, D / 2.0 + 0.18), (0.045, 0.045, 0.30), m["iron_dark"])
        b.box((lx, 7.70, D / 2.0 + 0.31), (0.16, 0.08, 0.16), m["aluminum"])
        b.box((lx, 7.65, D / 2.0 + 0.31), (0.10, 0.04, 0.10), m["lamp_glow"])

    # Rooftop mechanical penthouse curb & municipal police radio antenna mast (y = 7.14..10.60)
    b.box((-2.25, 7.64, -1.65), (2.40, 1.00, 1.80), m["steel_grey"], solid=True)
    b.box((-2.25, 8.16, -1.65), (2.52, 0.08, 1.92), m["aluminum"])
    # Radio mast on east roof corner
    rx0, rz0 = 3.45, -2.35
    b.box((rx0, 7.32, rz0), (0.64, 0.36, 0.64), m["steel_grey"], solid=True)
    b.box((rx0, 8.95, rz0), (0.11, 2.95, 0.11), m["aluminum"], solid=True)
    for ay in (9.45, 10.05):
        b.box((rx0, ay, rz0), (0.96, 0.05, 0.05), m["aluminum"])
        b.box((rx0, ay, rz0), (0.05, 0.05, 0.96), m["aluminum"])
    b.box((rx0, 10.50, rz0), (0.14, 0.18, 0.14), m["globe_blue"])

    # --- 4. Doors, Rear Sally Port, Blank Precinct Notice Board & Ribbon Windows ---
    # Front lobby anodized-aluminum glazed entry (+Z, x = 0.0) wrapping wall cleanly
    b.box((0.0, FLOOR_Y + 2.32, D / 2.0 - T / 2.0), (1.72, 0.09, T + 0.06), m["aluminum"])
    for dx in (-0.81, 0.81):
        b.box((dx, FLOOR_Y + 1.15, D / 2.0 - T / 2.0), (0.08, 2.30, T + 0.06), m["aluminum"])
    b.box((-0.70, FLOOR_Y + 1.13, D / 2.0 - 0.86), (0.055, 2.24, 1.14), m["aluminum"])
    b.box((-0.70, FLOOR_Y + 1.32, D / 2.0 - 0.86), (0.065, 1.54, 0.86), m["glass_dark"])
    b.box((-0.65, FLOOR_Y + 1.06, D / 2.0 - 1.28), (0.05, 0.30, 0.045), m["brass"])
    # Blank precinct hours & public records notice board beside front entry (x = +1.96)
    b.box((1.96, 1.66, D / 2.0 + 0.03), (0.82, 0.98, 0.06), m["police_navy"])
    b.box((1.96, 1.66, D / 2.0 + 0.06), (0.72, 0.86, 0.036), m["sign_panel"])

    # Rear patrol sally-port drive-in bay (-Z, x = -2.85, 3.40 x 3.20) + rolled-up steel door & bollards
    b.box((-2.85, FLOOR_Y + 3.26, -D / 2.0 + T / 2.0), (3.64, 0.16, T + 0.08), m["steel_grey"])
    for dx in (-1.71, 1.71):
        b.box((-2.85 + dx, FLOOR_Y + 1.60, -D / 2.0 + T / 2.0), (0.08, 3.20, T + 0.06), m["iron_dark"])
    b.box((-2.85, FLOOR_Y + 3.02, -D / 2.0 + 0.14), (3.34, 0.32, 0.08), m["steel_grey"])
    for px in (-4.72, -0.98):
        b.box((px, FLOOR_Y + 0.45, -D / 2.0 - 0.32), (0.16, 0.90, 0.16), m["safety_yellow"], solid=True)

    # Rear officers' door (-Z, x = +3.95) + rain hood + flush lamp
    b.box((3.95, FLOOR_Y + 2.17, -D / 2.0 + T / 2.0), (1.28, 0.09, T + 0.06), m["aluminum"])
    for dx in (-0.58, 0.58):
        b.box((3.95 + dx, FLOOR_Y + 1.08, -D / 2.0 + T / 2.0), (0.08, 2.16, T + 0.06), m["aluminum"])
    b.box((3.95, FLOOR_Y + 2.50, -D / 2.0 - 0.40), (1.60, 0.08, 0.80), m["iron_dark"], solid=True)
    b.box((3.95, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((3.95, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def ribbon_win(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.04, pos), (w + 0.16, 0.09, T + 0.10), m["limestone"])
            b.box((center, y1 + 0.04, pos), (w + 0.16, 0.09, T + 0.10), m["limestone"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["aluminum"])
            for mx in (-w / 6.0, w / 6.0):
                b.box((center + mx, yc, pos), (0.05, h - 0.04, 0.07), m["aluminum"])
            b.box((center, y0 + h * 0.32, pos), (w - 0.04, 0.05, 0.07), m["aluminum"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.04, center), (T + 0.10, 0.09, w + 0.16), m["limestone"])
            b.box((pos, y1 + 0.04, center), (T + 0.10, 0.09, w + 0.16), m["limestone"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["aluminum"])
            for mz in (-w / 6.0, w / 6.0):
                b.box((pos, yc, center + mz), (0.07, h - 0.04, 0.05), m["aluminum"])
            b.box((pos, y0 + h * 0.32, center), (0.07, 0.05, w - 0.04), m["aluminum"])

    # Front ground & upper ribbon windows (+Z)
    for wx in (-3.65, 3.65):
        ribbon_win("x", D / 2.0 - T / 2.0, wx, 2.30, 1.05, 2.60)
    for wx in (-3.55, 0.0, 3.55):
        ribbon_win("x", D / 2.0 - T / 2.0, wx, 2.70, 4.65, 6.05)
    # Rear ground & upper windows (-Z)
    ribbon_win("x", -D / 2.0 + T / 2.0, 1.35, 2.00, 1.15, 2.55)
    for wx in (-2.85, 2.55):
        ribbon_win("x", -D / 2.0 + T / 2.0, wx, 2.60, 4.65, 6.05)
    # Side ground & upper windows (-X and +X)
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        for wz in (2.05, -1.95):
            ribbon_win("z", wx, wz, 2.10, 1.10, 2.55)
            ribbon_win("z", wx, wz, 2.40, 4.65, 6.05)

    # --- 5. Walkable Ground-Floor Interior: Desk Sergeant Window, Waiting Benches & 2030 Kiosk ---
    # 5a. Mid-century limestone & oak Desk Sergeant Counter with bullet-glass screen (x = +0.55, z = -0.25)
    b.box((0.55, FLOOR_Y + 0.48, -0.25), (4.20, 0.96, 0.86), m["oak_wood"], solid=True)
    b.box((0.55, FLOOR_Y + 0.99, -0.25), (4.28, 0.06, 0.94), m["limestone"], solid=True)
    # Aluminum-framed security glass partition above desk with brass speak-through grille & tray
    b.box((0.55, FLOOR_Y + 1.66, -0.15), (4.10, 1.24, 0.05), m["glass_dark"])
    b.box((0.55, FLOOR_Y + 2.30, -0.15), (4.22, 0.08, 0.10), m["aluminum"])
    for gx in (-1.50, -0.10, 1.25, 2.60):
        b.box((gx, FLOOR_Y + 1.66, -0.15), (0.06, 1.28, 0.08), m["aluminum"])
    b.box((0.58, FLOOR_Y + 1.54, -0.11), (0.28, 0.28, 0.04), m["brass"])
    b.box((0.58, FLOOR_Y + 1.03, -0.02), (0.48, 0.04, 0.34), m["aluminum"])
    # Twin dispatch monitors behind the counter
    for dx in (-0.45, 1.45):
        b.box((dx, FLOOR_Y + 1.16, -0.45), (0.42, 0.30, 0.18), m["iron_dark"])
        b.box((dx, FLOOR_Y + 1.16, -0.35), (0.34, 0.22, 0.036), m["screen_teal"])

    # 5b. West public waiting benches & blank community alerts bulletin board (x = -3.75, z = +2.35)
    for bz in (1.55, 3.05):
        for lx in (-4.45, -3.05):
            b.box((lx, FLOOR_Y + 0.22, bz), (0.06, 0.44, 0.44), m["iron_dark"])
        b.box((-3.75, FLOOR_Y + 0.46, bz), (1.72, 0.06, 0.48), m["oak_wood"], solid=True)
    b.box((-5.42, 1.72, 2.30), (0.06, 1.02, 1.86), m["police_navy"])
    b.box((-5.39, 1.72, 2.30), (0.036, 0.90, 1.74), m["sign_panel"])

    # 5c. East 2030 Traffic-Citation & Public Street-Camera Map Kiosk (x = +4.45, z = +2.35)
    b.box((4.45, FLOOR_Y + 0.84, 2.35), (0.64, 1.68, 0.56), m["steel_grey"], solid=True)
    b.box((4.12, FLOOR_Y + 1.24, 2.35), (0.05, 0.62, 0.46), m["iron_dark"])
    b.box((4.10, FLOOR_Y + 1.26, 2.35), (0.036, 0.48, 0.38), m["screen_teal"])
    b.box((4.45, FLOOR_Y + 1.72, 2.35), (0.68, 0.08, 0.60), m["police_navy"])

    # 5d. Rear patrol shift-briefing table & evidence intake counter (x = +1.95, z = -3.15)
    b.box((1.95, FLOOR_Y + 0.42, -3.15), (2.20, 0.84, 1.00), m["oak_wood"], solid=True)
    b.box((1.95, FLOOR_Y + 0.86, -3.15), (2.26, 0.05, 1.06), m["limestone"], solid=True)

    # Flush lobby ceiling fixtures seated cleanly to plaster ceiling (y = MID_CEIL - 0.11)
    for lx in (-2.95, 0.55, 3.65):
        for lz in (-2.15, 2.15):
            b.box((lx, MID_CEIL - 0.14, lz), (0.42, 0.06, 0.84), m["lamp_glow"])

    # --- 6. Exterior Front Plaza Props (+Z): Twin Police-Blue Globe Lanterns, Bollards & Call Post ---
    # Iconic twin glowing police-blue glass globes on dressed limestone pedestals flanking the marquee
    for gx in (-1.65, 1.65):
        gz = D / 2.0 + 0.92
        b.box((gx, FLOOR_Y + 0.56, gz), (0.44, 1.12, 0.44), m["limestone"], solid=True)
        b.box((gx, FLOOR_Y + 1.16, gz), (0.50, 0.08, 0.50), m["limestone"])
        b.box((gx, FLOOR_Y + 1.38, gz), (0.14, 0.38, 0.14), m["iron_dark"])
        b.box((gx, FLOOR_Y + 1.74, gz), (0.34, 0.36, 0.34), m["globe_blue"])
        b.box((gx, FLOOR_Y + 1.95, gz), (0.14, 0.08, 0.14), m["brass"])
    # Four dark-steel plaza security bollards along front edge
    for bx in (-4.75, -2.75, 2.75, 4.15):
        b.box((bx, FLOOR_Y + 0.44, D / 2.0 + 1.25), (0.16, 0.88, 0.16), m["iron_dark"], solid=True)
        b.box((bx, FLOOR_Y + 0.82, D / 2.0 + 1.25), (0.17, 0.08, 0.17), m["aluminum"])
    # East emergency intercom call post with blue beacon (x = +5.15, z = +5.85)
    cx0, cz0 = 5.15, D / 2.0 + 1.05
    b.box((cx0, FLOOR_Y + 0.98, cz0), (0.28, 1.96, 0.24), m["police_navy"], solid=True)
    b.box((cx0, FLOOR_Y + 1.22, cz0 + 0.13), (0.18, 0.36, 0.04), m["aluminum"])
    b.box((cx0, FLOOR_Y + 2.08, cz0), (0.20, 0.24, 0.20), m["globe_blue"])

    b.done("oxgate_police_station: 11.6x9.6m (+1.6m plaza) 1956 mid-century limestone & buff-brick municipal "
           "police station with twin glowing blue entry globes, cantilevered aluminum marquee, ribbon windows, "
           "rooftop radio mast, rear sally port, desk-sergeant counter & 2030 citation/camera-map kiosk")


if __name__ == "__main__":
    build()
