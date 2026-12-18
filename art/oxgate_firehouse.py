"""Standing List Round 6: Oxgate Two-Bay Neighborhood Fire House (`oxgate_firehouse`).

Design sheet: staging/gemini/design_oxgate_firehouse.md
Classic 12.4 x 10.4 m (+ 1.8 m concrete apparatus apron) 1924 two-storey red-brick &
Indiana-limestone Midwest neighborhood fire station (+Z street front, -Z rear hose yard):
  * Red-brick walls over dressed limestone base plinth, limestone belt course & bracketed upper
    cornice, stepped center front parapet with blank limestone-framed fascia `sign_panel`
    (4.80 x 0.56 m) & 3 gooseneck lamps, and a rear-east 9.95 m square brick hose-drying tower
    with limestone cap and louvered vent turret.
  * Two wide open 3.50 x 3.85 m drive-in apparatus bays (+Z, x = -3.35 & +1.05) with rolled-up
    red sectional door panels under limestone keystone lintels, red warning beacons, yellow
    corner bumper bollards, plus an east step-free 1.20 x 2.25 m pedestrian watch-office door
    (+Z, x = +4.65) and a 1.20 x 2.15 m rear crew door (-Z, x = +4.65).
  * Walkable ground floor (y = 0.04 m): full-depth dual apparatus bays with safety-yellow wheel
    guide stripes, west-wall turnout-gear lockers with coats & helmets, polished brass fire pole
    descending from the bunkroom ceiling hatch to a landing mat, rear SCBA air-pack bench &
    coiled hose rack, and east dispatcher watch desk with 2030 live stopped-train railroad
    crossing preemption status display.
  * Street apron props (+Z): cast-iron red street fire hydrant (west corner) and red municipal
    alarm pull-box post (east corner), plus blank street-level notice `sign_panel`.

Run with:  python3 art/build.py oxgate_firehouse
Writes mods/base/models/oxgate_firehouse.glb and art/data/oxgate_firehouse.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_red": "#8b3e30",
    "limestone": "#cfc9b8",
    "fire_red": "#b52b24",
    "dark_green": "#244235",
    "concrete_floor": "#9ea2a4",
    "apron_concrete": "#b4b6b2",
    "roof_dark": "#42464a",
    "plaster_in": "#e4dfd2",
    "safety_yellow": "#dfb124",
    "oak_wood": "#8d623b",
    "steel_grey": "#667078",
    "hose_tan": "#c9b892",
    "iron_dark": "#2a2f35",
    "brass": "#c89f3b",
    "glass_dark": "#2e4350",
    "beacon_red": "#e33b2e",
    "lamp_glow": "#f6e8aa",
    "screen_teal": "#42b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "fire_red", "beacon_red", "brass", "lamp_glow", "screen_teal", "safety_yellow")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_firehouse")
    b.first = m["brick_red"]

    W, D = 12.40, 10.40      # X: -6.20..+6.20, Z: -5.20..+5.20
    T = 0.32
    FLOOR_Y = 0.04
    BAY_CEIL = 4.20          # Ground-floor apparatus bay clear ceiling
    EAVE_Y = 7.20            # Upper bunkroom roof deck / cornice line
    APRON_D = 1.80           # Z: +5.20..+7.00

    # --- 1. Foundation Skirt, Apparatus Driveway Apron, Rear Pad, Bay Floor & Upper Floor/Roof ---
    b.box((0.0, -0.225, APRON_D / 2.0), (W + 0.24, 0.45, D + APRON_D + 0.24), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + APRON_D / 2.0), (W + 0.20, FLOOR_Y, APRON_D + 0.08), m["apron_concrete"], solid=True)
    b.box((4.65, 0.018, -D / 2.0 - 0.60), (2.20, 0.036, 1.20), m["apron_concrete"], solid=True)
    # Interior concrete apparatus slab + painted safety-yellow wheel-guide strips for both engine bays
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.16, FLOOR_Y, D - 0.16), m["concrete_floor"], solid=True)
    for bx in (-3.35, 1.05):
        for s in (-1.15, 1.15):
            b.box((bx + s, FLOOR_Y + 0.005, 0.45), (0.12, 0.01, 7.60), m["safety_yellow"])
    # Upper-floor slab (apparatus bay ceiling) & flat dark roof membrane behind parapets (above cornice slab)
    b.box((0.0, BAY_CEIL, 0.0), (W - 0.28, 0.22, D - 0.28), m["plaster_in"], solid=True)
    b.box((0.0, EAVE_Y + 0.06, 0.0), (W - 0.34, 0.12, D - 0.34), m["roof_dark"], solid=True)

    # --- 2. Outer Red-Brick Walls, Apparatus Bays, Pedestrian Doors & Bunkroom Windows ---
    # Front wall (+Z, z = +5.04):
    #   Bay 1 (-3.35, 3.50 x 3.85), Bay 2 (+1.05, 3.50 x 3.85), Watch door (+4.65, 1.20 x 2.25)
    #   Upper bunkroom windows (4 tall sash windows at y = 4.90..6.30)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_red"],
           gaps=[(-3.35, 3.50, FLOOR_Y, FLOOR_Y + 3.85),
                 (1.05, 3.50, FLOOR_Y, FLOOR_Y + 3.85),
                 (4.65, 1.20, FLOOR_Y, FLOOR_Y + 2.25),
                 (-4.35, 1.35, 4.90, 6.30),
                 (-1.65, 1.35, 4.90, 6.30),
                 (1.35, 1.35, 4.90, 6.30),
                 (4.35, 1.35, 4.90, 6.30)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear wall (-Z, z = -5.04): crew exit door (+4.65, 1.20 x 2.15) + bay & upper windows
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_red"],
           gaps=[(4.65, 1.20, FLOOR_Y, FLOOR_Y + 2.15),
                 (-3.35, 2.20, 1.25, 2.75),
                 (1.05, 2.20, 1.25, 2.75),
                 (-3.35, 1.45, 4.90, 6.30),
                 (1.05, 1.45, 4.90, 6.30)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West side wall (-X, x = -6.04): 2 ground bay windows + 2 upper bunkroom windows
    b.wall("z", -W / 2.0 + T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_red"],
           gaps=[(-2.10, 1.65, 1.35, 2.75),
                 (2.10, 1.65, 1.35, 2.75),
                 (-2.10, 1.45, 4.90, 6.30),
                 (2.10, 1.45, 4.90, 6.30)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # East side wall (+X, x = +6.04): watch-office front window + rear utility window + upper windows
    b.wall("z", W / 2.0 - T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_red"],
           gaps=[(2.20, 1.65, 1.05, 2.45),
                 (-1.60, 1.45, 1.35, 2.75),
                 (2.20, 1.45, 4.90, 6.30)],
           thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed Indiana limestone plinth piers (clear of bay and door openings) & continuous belt course
    for px, pw in [(-5.65, 1.12), (-1.15, 0.92), (3.42, 1.26), (5.73, 0.96)]:
        b.box((px, 0.34, D / 2.0 + 0.025), (pw, 0.60, 0.06), m["limestone"])
    b.box((-1.08, 0.34, -D / 2.0 - 0.025), (10.26, 0.60, 0.06), m["limestone"])
    b.box((5.73, 0.34, -D / 2.0 - 0.025), (0.96, 0.60, 0.06), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.025), 0.34, 0.0), (0.06, 0.60, D + 0.10), m["limestone"])
    # Continuous second-storey limestone belt course (y = 4.35) & top cornice band (y = 7.12)
    b.box((0.0, 4.35, 0.0), (W + 0.20, 0.18, D + 0.20), m["limestone"])
    b.box((0.0, 7.12, 0.0), (W + 0.32, 0.22, D + 0.32), m["limestone"])

    # --- 3. Stepped Front Parapet, Side/Rear Parapets, Blank Fascia Sign & Rear-East Hose Tower ---
    # Front parapet (+Z) with classic stepped municipal firehouse center crest (y = 7.20..7.95)
    b.box((0.0, 7.46, D / 2.0 - T / 2.0), (W + 0.04, 0.52, T), m["brick_red"], solid=True)
    b.box((0.0, 7.82, D / 2.0 - T / 2.0), (6.00, 0.38, T), m["brick_red"], solid=True)
    b.box((0.0, 8.04, D / 2.0 - T / 2.0), (6.16, 0.10, T + 0.12), m["limestone"], solid=True)
    for sx in (-4.60, 4.60):
        b.box((sx, 7.75, D / 2.0 - T / 2.0), (3.26, 0.10, T + 0.12), m["limestone"], solid=True)
    # Side & rear low parapets + limestone coping
    for side in (-1, 1):
        b.box((side * (W / 2.0 - T / 2.0), 7.42, -0.10), (T, 0.44, D - 0.20), m["brick_red"], solid=True)
        b.box((side * (W / 2.0 - T / 2.0), 7.67, -0.10), (T + 0.10, 0.09, D - 0.14), m["limestone"], solid=True)
    b.box((0.0, 7.42, -D / 2.0 + T / 2.0), (W - 0.20, 0.44, T), m["brick_red"], solid=True)
    b.box((0.0, 7.67, -D / 2.0 + T / 2.0), (W + 0.12, 0.09, T + 0.10), m["limestone"], solid=True)

    # Blank limestone-framed front parapet fascia sign_panel (4.80 x 0.56 m) + 3 gooseneck lamps
    b.box((0.0, 7.48, D / 2.0 + 0.04), (5.00, 0.68, 0.08), m["limestone"])
    b.box((0.0, 7.48, D / 2.0 + 0.075), (4.80, 0.56, 0.04), m["sign_panel"])
    for lx in (-1.70, 0.0, 1.70):
        b.box((lx, 7.90, D / 2.0 + 0.20), (0.045, 0.045, 0.34), m["iron_dark"])
        b.box((lx, 7.84, D / 2.0 + 0.34), (0.16, 0.09, 0.16), m["fire_red"])
        b.box((lx, 7.78, D / 2.0 + 0.34), (0.10, 0.04, 0.10), m["lamp_glow"])

    # Classic rear-east square brick hose-drying tower (x = +4.65, z = -3.70, rising from roof to y = 9.95)
    tx, tz = 4.65, -3.65
    b.box((tx, 8.45, tz), (2.50, 2.60, 2.50), m["brick_red"], solid=True)
    b.box((tx, 9.78, tz), (2.74, 0.14, 2.74), m["limestone"], solid=True)
    # Dark louvered drying-vent slots near top of tower on all 4 faces
    for s in (-1, 1):
        b.box((tx, 9.18, tz + s * 1.26), (1.10, 0.72, 0.05), m["iron_dark"])
        b.box((tx + s * 1.26, 9.18, tz), (0.05, 0.72, 1.10), m["iron_dark"])
    # Pyramidal dark-slate cap atop the hose tower
    b.seen.prism((tx, -tz, 9.85, 2.66, 2.66), (tx, -tz, 10.65, 0.10, 0.10), m["roof_dark"])
    b.solid.prism((tx, -tz, 9.85, 2.66, 2.66), (tx, -tz, 10.65, 0.10, 0.10), b.first)

    # --- 4. Apparatus Bay Doors, Bollards, Beacons, Pedestrian Doors & Framed Windows ---
    for bx in (-3.35, 1.05):
        # Dressed limestone bay lintel & keystone + steel jamb channels wrapping wall cleanly
        b.box((bx, FLOOR_Y + 3.96, D / 2.0 + 0.02), (3.86, 0.24, T + 0.10), m["limestone"])
        b.box((bx, FLOOR_Y + 4.00, D / 2.0 + 0.08), (0.34, 0.34, 0.14), m["limestone"])
        for dx in (-1.76, 1.76):
            b.box((bx + dx, FLOOR_Y + 1.92, D / 2.0 - T / 2.0), (0.08, 3.84, T + 0.06), m["iron_dark"])
        # Rolled-up fire-engine-red sectional overhead door panel tucked cleanly at top of bay (y = 3.55..3.88)
        b.box((bx, FLOOR_Y + 3.68, D / 2.0 - 0.14), (3.44, 0.34, 0.08), m["fire_red"])
        b.box((bx, FLOOR_Y + 3.68, D / 2.0 - 0.10), (2.80, 0.18, 0.04), m["glass_dark"])
        # Overhead recessed bay track bar inside ceiling
        b.box((bx, FLOOR_Y + 3.88, D / 2.0 - 1.90), (3.44, 0.08, 3.20), m["fire_red"])

    # Yellow steel apparatus bumper bollards flanking the two engine bays (+Z apron)
    for px in (-5.28, -1.15, 2.98):
        b.box((px, FLOOR_Y + 0.48, D / 2.0 + 0.36), (0.18, 0.96, 0.18), m["safety_yellow"], solid=True)
        b.box((px, FLOOR_Y + 0.96, D / 2.0 + 0.36), (0.20, 0.06, 0.20), m["fire_red"])
    # Red emergency turnout wall beacons above pier centers (with iron wall mounts)
    for rx in (-5.28, -1.15, 2.98):
        b.box((rx, 3.72, D / 2.0 + 0.08), (0.12, 0.16, 0.16), m["iron_dark"])
        b.box((rx, 3.84, D / 2.0 + 0.14), (0.16, 0.22, 0.16), m["beacon_red"])

    # Front pedestrian watch-office door (+Z, x = +4.65): wrapped frame + pinned-open dark-green door
    b.box((4.65, FLOOR_Y + 2.34, D / 2.0 + 0.02), (1.52, 0.18, T + 0.10), m["limestone"])
    for dx in (-0.61, 0.61):
        b.box((4.65 + dx, FLOOR_Y + 1.13, D / 2.0 - T / 2.0), (0.08, 2.26, T + 0.06), m["dark_green"])
    b.box((4.14, FLOOR_Y + 1.11, D / 2.0 - 0.80), (0.055, 2.20, 1.04), m["dark_green"])
    b.box((4.14, FLOOR_Y + 1.54, D / 2.0 - 0.80), (0.065, 1.04, 0.72), m["glass_dark"])
    b.box((4.19, FLOOR_Y + 1.04, D / 2.0 - 1.18), (0.05, 0.24, 0.045), m["brass"])
    # Flush canopy lamp above watch door + blank street notice board (sign_panel) beside it
    b.box((4.65, FLOOR_Y + 2.66, D / 2.0 + 0.08), (0.22, 0.14, 0.14), m["iron_dark"])
    b.box((4.65, FLOOR_Y + 2.63, D / 2.0 + 0.11), (0.14, 0.08, 0.08), m["lamp_glow"])
    b.box((3.52, 1.62, D / 2.0 + 0.03), (0.86, 1.02, 0.06), m["limestone"])
    b.box((3.52, 1.62, D / 2.0 + 0.06), (0.76, 0.90, 0.036), m["sign_panel"])

    # Rear crew door (-Z, x = +4.65) + rain hood + flush bulkhead lamp
    b.box((4.65, FLOOR_Y + 2.17, -D / 2.0 + T / 2.0), (1.30, 0.09, T + 0.06), m["dark_green"])
    for dx in (-0.61, 0.61):
        b.box((4.65 + dx, FLOOR_Y + 1.08, -D / 2.0 + T / 2.0), (0.08, 2.16, T + 0.06), m["dark_green"])
    b.box((4.65, FLOOR_Y + 2.52, -D / 2.0 - 0.42), (1.66, 0.08, 0.84), m["iron_dark"], solid=True)
    b.box((4.65, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((4.65, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def sash_win(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.05, pos), (w + 0.22, 0.11, T + 0.12), m["limestone"])
            b.box((center, y1 + 0.06, pos), (w + 0.24, 0.14, T + 0.12), m["limestone"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["dark_green"])
            b.box((center, yc, pos), (0.05, h - 0.04, 0.07), m["dark_green"])
            b.box((center, yc + 0.05, pos), (w - 0.04, 0.05, 0.07), m["dark_green"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.05, center), (T + 0.12, 0.11, w + 0.22), m["limestone"])
            b.box((pos, y1 + 0.06, center), (T + 0.12, 0.14, w + 0.24), m["limestone"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["dark_green"])
            b.box((pos, yc, center), (0.07, h - 0.04, 0.05), m["dark_green"])
            b.box((pos, yc + 0.05, center), (0.07, 0.05, w - 0.04), m["dark_green"])

    # Front upper bunkroom windows (+Z)
    for wx in (-4.35, -1.65, 1.35, 4.35):
        sash_win("x", D / 2.0 - T / 2.0, wx, 1.35, 4.90, 6.30)
    # Rear windows (-Z)
    for wx in (-3.35, 1.05):
        sash_win("x", -D / 2.0 + T / 2.0, wx, 2.20, 1.25, 2.75)
        sash_win("x", -D / 2.0 + T / 2.0, wx, 1.45, 4.90, 6.30)
    # West side windows (-X)
    for wz in (-2.10, 2.10):
        sash_win("z", -W / 2.0 + T / 2.0, wz, 1.65, 1.35, 2.75)
        sash_win("z", -W / 2.0 + T / 2.0, wz, 1.45, 4.90, 6.30)
    # East side windows (+X)
    sash_win("z", W / 2.0 - T / 2.0, 2.20, 1.65, 1.05, 2.45)
    sash_win("z", W / 2.0 - T / 2.0, -1.60, 1.45, 1.35, 2.75)
    sash_win("z", W / 2.0 - T / 2.0, 2.20, 1.45, 4.90, 6.30)

    # --- 5. Walkable Ground-Floor Interior: Turnout Lockers, Fire Pole, Hose Bench & Watch Desk ---
    # 5a. West-wall open turnout-gear lockers with bunker coats & helmets (x = -5.58, z = -1.20..+2.80)
    b.box((-5.58, FLOOR_Y + 1.02, 0.80), (0.58, 2.04, 3.80), m["fire_red"], solid=True)
    for lz in (-0.65, 0.30, 1.25, 2.20):
        b.box((-5.27, FLOOR_Y + 0.96, lz), (0.05, 1.92, 0.05), m["iron_dark"])
        # Hanging bunker coat & yellow reflective trim + red helmet on top shelf
        b.box((-5.42, FLOOR_Y + 1.05, lz - 0.45), (0.28, 0.92, 0.46), m["hose_tan"])
        b.box((-5.30, FLOOR_Y + 0.92, lz - 0.45), (0.08, 0.14, 0.44), m["safety_yellow"])
        b.box((-5.44, FLOOR_Y + 1.76, lz - 0.45), (0.24, 0.18, 0.24), m["fire_red"])

    # 5b. Polished brass fire pole descending cleanly from ceiling hatch to rubber landing mat (x = +2.55, z = -1.85)
    b.box((2.55, FLOOR_Y + 0.03, -1.85), (0.96, 0.06, 0.96), m["iron_dark"])
    b.box((2.55, FLOOR_Y + 2.08, -1.85), (0.10, 4.10, 0.10), m["brass"], solid=True)
    b.box((2.55, BAY_CEIL - 0.12, -1.85), (1.04, 0.08, 1.04), m["iron_dark"])

    # 5c. Rear SCBA air-pack bench & coiled canvas hose rack (-Z wall, x = -2.20, z = -4.52)
    b.box((-2.20, FLOOR_Y + 0.46, -4.52), (3.40, 0.92, 0.72), m["steel_grey"], solid=True)
    b.box((-2.20, FLOOR_Y + 0.94, -4.52), (3.46, 0.05, 0.78), m["oak_wood"], solid=True)
    for cx in (-3.35, -2.95, -2.55):
        b.box((cx, FLOOR_Y + 1.24, -4.52), (0.22, 0.56, 0.22), m["safety_yellow"])
    for hx in (-1.35, -0.85):
        b.box((hx, FLOOR_Y + 1.18, -4.52), (0.40, 0.42, 0.40), m["hose_tan"])

    # 5d. East Watch Office Desk & 2030 Stopped-Train Rail-Crossing Preemption Board (x = +4.55, z = +0.55)
    b.box((4.55, FLOOR_Y + 0.42, 0.55), (1.90, 0.84, 0.82), m["oak_wood"], solid=True)
    b.box((4.55, FLOOR_Y + 0.86, 0.55), (1.96, 0.05, 0.88), m["oak_wood"], solid=True)
    b.box((4.15, FLOOR_Y + 1.04, 0.55), (0.34, 0.30, 0.26), m["iron_dark"])
    b.box((5.05, FLOOR_Y + 1.02, 0.62), (0.26, 0.24, 0.20), m["brass"])
    # 2030 Live Rail-Crossing Preemption Telemetry Display on east wall (x = +5.82, z = -0.20)
    b.box((5.82, 1.92, -0.20), (0.08, 1.16, 2.20), m["iron_dark"])
    b.box((5.78, 1.92, -0.20), (0.04, 0.98, 2.02), m["screen_teal"])
    # Live First & Second Railroad crossing status bars (amber/red/green blocks)
    b.box((5.76, 2.15, -0.55), (0.04, 0.14, 0.86), m["safety_yellow"])
    b.box((5.76, 1.88, -0.55), (0.04, 0.14, 0.86), m["beacon_red"])
    b.box((5.76, 1.62, 0.35), (0.04, 0.14, 0.72), m["lamp_glow"])

    # Flush apparatus-bay ceiling light fixtures seated cleanly to ceiling (y = BAY_CEIL - 0.11)
    for lx in (-3.35, 1.05, 4.55):
        for lz in (-2.20, 2.10):
            b.box((lx, BAY_CEIL - 0.14, lz), (0.36, 0.06, 0.84), m["lamp_glow"])

    # --- 6. Exterior Street Apron Props (+Z): Red Fire Hydrant & Municipal Pull-Alarm Box ---
    # Classic cast-iron red fire hydrant on west apron corner (x = -5.55, z = +6.30)
    hx, hz = -5.55, D / 2.0 + 1.12
    b.box((hx, FLOOR_Y + 0.06, hz), (0.36, 0.12, 0.36), m["iron_dark"])
    b.box((hx, FLOOR_Y + 0.44, hz), (0.24, 0.68, 0.24), m["fire_red"], solid=True)
    b.box((hx, FLOOR_Y + 0.56, hz), (0.38, 0.14, 0.14), m["fire_red"])
    b.box((hx, FLOOR_Y + 0.82, hz), (0.28, 0.12, 0.28), m["fire_red"])
    b.box((hx, FLOOR_Y + 0.91, hz), (0.10, 0.08, 0.10), m["brass"])

    # Red municipal street alarm pull-box on cast-iron post (east apron corner, x = +5.65, z = +6.30)
    ax, az = 5.65, D / 2.0 + 1.12
    b.box((ax, FLOOR_Y + 0.06, az), (0.26, 0.12, 0.26), m["iron_dark"])
    b.box((ax, FLOOR_Y + 0.72, az), (0.10, 1.28, 0.10), m["iron_dark"], solid=True)
    b.box((ax, FLOOR_Y + 1.38, az), (0.30, 0.42, 0.24), m["fire_red"], solid=True)
    b.box((ax, FLOOR_Y + 1.38, az + 0.13), (0.18, 0.22, 0.04), m["sign_panel"])
    b.box((ax, FLOOR_Y + 1.72, az), (0.14, 0.24, 0.14), m["beacon_red"])

    b.done("oxgate_firehouse: 12.4x10.4m (+1.8m apron) 1924 two-bay brick & limestone neighborhood fire house "
           "with rear-east hose tower, stepped parapet & blank fascia sign, open drive-in bays with rolled-up red "
           "doors, turnout lockers, brass fire pole, 2030 rail-crossing preemption board, hydrant & alarm box")


if __name__ == "__main__":
    build()
