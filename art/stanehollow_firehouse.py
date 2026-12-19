"""Standing List Round 7: Stanehollow Volunteer Firehouse (`stanehollow_firehouse`).

Design sheet: staging/gemini/design_stanehollow_firehouse.md
Compact 8.6 x 7.8 m (+ 1.6 m concrete apparatus apron) 1962 quarry-limestone & barn-red
corrugated-steel single-bay rural volunteer firehouse (+Z Station Street, -Z rear yard):
  * Coursed Stanehollow quarry-limestone lower walls up to 1.35 m, barn-red steel upper walls,
    white trim, galvanized steel gable roof (5.95 m ridge) crowned by a front-ridge steel roof
    siren mast (y = 7.35 m) with yellow horn housing, blank front gable fascia `sign_panel`
    (4.80 x 0.56 m) lit by gooseneck lamps, and blank exterior notice board `sign_panel`.
  * Completely step-free flush concrete entry (y = 0.04 m): wide open 3.60 x 3.85 m apparatus
    bay (+Z, x = -1.65) with rolled-up white glazed sectional door, yellow steel bollards &
    red wall beacon; 1.15 x 2.20 m front volunteer duty door (+Z, x = +2.55); and 1.15 x 2.15 m
    rear hose-yard door (-Z, x = +2.55).
  * Walkable interior: full-depth concrete bay with yellow wheel-guide stripes, west high-flow
    tanker fill manifold, rear coiled hose rack, east open steel turnout-gear pegs (coats,
    yellow reflective stripes & red helmets), oak radio/pager desk, and 2030 quarry-blast &
    brush-fire weather telemetry board.
  * Street apron prop (+Z): grounded cast-iron red fire hydrant on west apron corner.

Run with:  python3 art/build.py stanehollow_firehouse
Writes mods/base/models/stanehollow_firehouse.glb and art/data/stanehollow_firehouse.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone_quarry": "#b7b1a2",
    "metal_red": "#96332a",
    "roof_galv": "#9aa2a8",
    "trim_white": "#eae6da",
    "fire_red": "#bd2c24",
    "concrete_floor": "#9da1a3",
    "apron_concrete": "#b5b7b3",
    "plaster_in": "#e4dfd2",
    "safety_yellow": "#dfb124",
    "oak_wood": "#8d623b",
    "steel_grey": "#667078",
    "hose_tan": "#c9b892",
    "iron_dark": "#2b3036",
    "brass": "#c69e3d",
    "glass_dark": "#2f4452",
    "beacon_red": "#e33b2e",
    "lamp_glow": "#f6e8aa",
    "screen_teal": "#42b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "fire_red", "beacon_red", "roof_galv", "brass", "lamp_glow", "screen_teal", "safety_yellow")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("stanehollow_firehouse")
    b.first = m["metal_red"]

    W, D = 8.60, 7.80        # X: -4.30..+4.30, Z: -3.90..+3.90
    T = 0.28
    FLOOR_Y = 0.04
    EAVE_Y = 4.30
    RIDGE_Y = 5.95
    APRON_D = 1.60           # Z: +3.90..+5.50

    # --- 1. Foundation Skirt, Apparatus Driveway Apron, Rear Pad & Flush Bay Floor ---
    b.box((0.0, -0.225, APRON_D / 2.0), (W + 0.20, 0.45, D + APRON_D + 0.20), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + APRON_D / 2.0), (W + 0.16, FLOOR_Y, APRON_D + 0.08), m["apron_concrete"], solid=True)
    b.box((2.55, 0.018, -D / 2.0 - 0.55), (2.10, 0.036, 1.10), m["apron_concrete"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["concrete_floor"], solid=True)
    # Yellow wheel-guide strips for the single pumper bay (x = -1.65)
    for s in (-1.15, 1.15):
        b.box((-1.65 + s, FLOOR_Y + 0.005, 0.30), (0.12, 0.01, 5.90), m["safety_yellow"])
    # Flat interior ceiling deck at eave line
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W - 0.24, 0.16, D - 0.24), m["plaster_in"], solid=True)

    # --- 2. Outer Walls (Barn-Red Steel + Coursed Quarry-Limestone Base Wainscot) ---
    # Front wall (+Z, z = +3.76): bay (-1.65, 3.60 x 3.85) + duty door (+2.55, 1.15 x 2.20)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["metal_red"],
           gaps=[(-1.65, 3.60, FLOOR_Y, FLOOR_Y + 3.85),
                 (2.55, 1.15, FLOOR_Y, FLOOR_Y + 2.20)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear wall (-Z, z = -3.76): crew door (+2.55, 1.15 x 2.15) + bay window (-1.65, 1.80 x 1.25)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["metal_red"],
           gaps=[(2.55, 1.15, FLOOR_Y, FLOOR_Y + 2.15),
                 (-1.65, 1.80, 1.45, 2.70)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with side windows
    b.wall("z", -W / 2.0 + T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["metal_red"],
           gaps=[(0.0, 1.60, 1.45, 2.70)], thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("z", W / 2.0 - T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["metal_red"],
           gaps=[(0.65, 1.50, 1.35, 2.60)], thick=T, bottom=FLOOR_Y, solid=True)

    # Coursed quarry-limestone lower walls up to y = 1.35 m (skipping bay and door spans)
    for px, pw in [(-3.88, 0.86), (1.06, 1.82), (3.72, 1.18)]:
        b.box((px, 0.69, D / 2.0 + 0.025), (pw, 1.30, 0.06), m["limestone_quarry"])
    b.box((-1.16, 0.69, -D / 2.0 - 0.025), (6.30, 1.30, 0.06), m["limestone_quarry"])
    b.box((3.72, 0.69, -D / 2.0 - 0.025), (1.18, 1.30, 0.06), m["limestone_quarry"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.025), 0.69, 0.0), (0.06, 1.30, D + 0.10), m["limestone_quarry"])
        # White corner trim boards above stone wainscot
        for cz in (-D / 2.0 + 0.07, D / 2.0 - 0.07):
            b.box((side * (W / 2.0 + 0.02), 2.82, cz), (0.08, 2.96, 0.14), m["trim_white"])

    # --- 3. Galvanized Gable Roof, White Rake Trim, Blank Fascia Sign & Volunteer Roof Siren Mast ---
    # Gable flush with front/rear walls (D + 0.02) so the front gable sign board sits cleanly proud of the wall
    b.gable((0.0, EAVE_Y, 0.0), (W + 0.56, D + 0.04), RIDGE_Y - EAVE_Y,
            m["roof_galv"], ridge="z", ends=m["metal_red"], solid=True)
    b.box((0.0, RIDGE_Y + 0.03, 0.0), (0.16, 0.08, D + 0.44), m["trim_white"])
    # White eave trim strips along sides & front/rear gable rake bargeboards
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.28), EAVE_Y - 0.03, 0.0), (0.06, 0.14, D + 0.40), m["trim_white"])
    for end_z in (-D / 2.0 - 0.10, D / 2.0 + 0.10):
        for side in (-1, 1):
            b.beam((0.0, RIDGE_Y + 0.02, end_z), (side * (W / 2.0 + 0.28), EAVE_Y - 0.02, end_z),
                   0.18, 0.09, m["trim_white"])

    # Blank white-framed front gable fascia sign_panel (4.10 x 0.54 m) + 2 gooseneck lamps
    b.box((0.0, 4.54, D / 2.0 + 0.05), (4.26, 0.66, 0.07), m["trim_white"])
    b.box((0.0, 4.54, D / 2.0 + 0.085), (4.10, 0.54, 0.04), m["sign_panel"])
    for lx in (-1.30, 1.30):
        b.box((lx, 4.98, D / 2.0 + 0.18), (0.04, 0.04, 0.30), m["iron_dark"])
        b.box((lx, 4.92, D / 2.0 + 0.31), (0.15, 0.08, 0.15), m["fire_red"])
        b.box((lx, 4.87, D / 2.0 + 0.31), (0.10, 0.04, 0.10), m["lamp_glow"])

    # Classic Midwest rural volunteer firehouse roof siren mast on front ridge (z = +2.35, y = 5.95..7.35)
    b.box((0.0, 6.08, 2.35), (0.52, 0.26, 0.52), m["iron_dark"], solid=True)
    b.box((0.0, 6.68, 2.35), (0.11, 1.10, 0.11), m["steel_grey"], solid=True)
    b.box((0.0, 7.26, 2.35), (0.46, 0.28, 0.46), m["safety_yellow"], solid=True)
    b.box((0.0, 7.26, 2.60), (0.28, 0.20, 0.10), m["iron_dark"])
    b.box((0.0, 7.26, 2.10), (0.28, 0.20, 0.10), m["iron_dark"])

    # --- 4. Apparatus Bay Door, Bollards, Beacon, Duty Door & Framed Windows ---
    # Apparatus bay (-1.65, 3.60 x 3.85): white trim frame wrapping wall thickness + rolled-up white glazed door
    b.box((-1.65, FLOOR_Y + 3.92, D / 2.0 - T / 2.0), (3.82, 0.16, T + 0.08), m["trim_white"])
    for dx in (-1.81, 1.81):
        b.box((-1.65 + dx, FLOOR_Y + 1.92, D / 2.0 - T / 2.0), (0.09, 3.84, T + 0.06), m["trim_white"])
    # Rolled-up white sectional door bottom panel tucked cleanly at bay header + interior overhead track
    b.box((-1.65, FLOOR_Y + 3.66, D / 2.0 - 0.14), (3.54, 0.36, 0.08), m["trim_white"])
    b.box((-1.65, FLOOR_Y + 3.66, D / 2.0 - 0.10), (2.90, 0.18, 0.04), m["glass_dark"])
    b.box((-1.65, FLOOR_Y + 3.86, D / 2.0 - 1.85), (3.54, 0.08, 3.10), m["trim_white"])
    # Yellow steel bay bumper bollards + red turnout beacon
    for px in (-3.65, 0.35):
        b.box((px, FLOOR_Y + 0.46, D / 2.0 + 0.34), (0.16, 0.92, 0.16), m["safety_yellow"], solid=True)
        b.box((px, FLOOR_Y + 0.94, D / 2.0 + 0.34), (0.18, 0.06, 0.18), m["fire_red"])
    b.box((0.46, 3.74, D / 2.0 + 0.08), (0.12, 0.14, 0.16), m["iron_dark"])
    b.box((0.46, 3.86, D / 2.0 + 0.14), (0.16, 0.22, 0.16), m["beacon_red"])

    # Front volunteer duty door (+Z, x = +2.55): wrapped frame, pinned-open red door, rain brow & blank notice board
    b.box((2.55, FLOOR_Y + 2.24, D / 2.0 - T / 2.0), (1.30, 0.10, T + 0.06), m["trim_white"])
    for dx in (-0.58, 0.58):
        b.box((2.55 + dx, FLOOR_Y + 1.11, D / 2.0 - T / 2.0), (0.08, 2.22, T + 0.06), m["trim_white"])
    b.box((2.06, FLOOR_Y + 1.09, D / 2.0 - 0.78), (0.055, 2.16, 1.02), m["fire_red"])
    b.box((2.06, FLOOR_Y + 1.52, D / 2.0 - 0.78), (0.065, 0.92, 0.68), m["glass_dark"])
    b.box((2.11, FLOOR_Y + 1.02, D / 2.0 - 1.16), (0.05, 0.22, 0.045), m["brass"])
    b.box((2.55, FLOOR_Y + 2.58, D / 2.0 + 0.38), (1.58, 0.08, 0.76), m["iron_dark"], solid=True)
    b.box((2.55, FLOOR_Y + 2.44, D / 2.0 + 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((2.55, FLOOR_Y + 2.41, D / 2.0 + 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])
    # Blank fire-danger & fundraiser notice board beside duty door (x = +1.12)
    b.box((1.12, 1.72, D / 2.0 + 0.03), (0.86, 1.02, 0.06), m["trim_white"])
    b.box((1.12, 1.72, D / 2.0 + 0.06), (0.76, 0.90, 0.036), m["sign_panel"])

    # Rear crew door (-Z, x = +2.55) + rain canopy + flush lamp
    b.box((2.55, FLOOR_Y + 2.19, -D / 2.0 + T / 2.0), (1.28, 0.09, T + 0.06), m["trim_white"])
    for dx in (-0.58, 0.58):
        b.box((2.55 + dx, FLOOR_Y + 1.08, -D / 2.0 + T / 2.0), (0.08, 2.16, T + 0.06), m["trim_white"])
    b.box((2.55, FLOOR_Y + 2.50, -D / 2.0 - 0.38), (1.56, 0.08, 0.76), m["iron_dark"], solid=True)
    b.box((2.55, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((2.55, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def framed_win(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.04, pos), (w + 0.18, 0.09, T + 0.10), m["limestone_quarry"])
            b.box((center, y1 + 0.04, pos), (w + 0.16, 0.09, T + 0.08), m["trim_white"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["trim_white"])
            b.box((center, yc, pos), (0.05, h - 0.04, 0.07), m["trim_white"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.04, center), (T + 0.10, 0.09, w + 0.18), m["limestone_quarry"])
            b.box((pos, y1 + 0.04, center), (T + 0.08, 0.09, w + 0.16), m["trim_white"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["trim_white"])
            b.box((pos, yc, center), (0.07, h - 0.04, 0.05), m["trim_white"])

    framed_win("x", -D / 2.0 + T / 2.0, -1.65, 1.80, 1.45, 2.70)
    framed_win("z", -W / 2.0 + T / 2.0, 0.0, 1.60, 1.45, 2.70)
    framed_win("z", W / 2.0 - T / 2.0, 0.65, 1.50, 1.35, 2.60)

    # --- 5. Walkable Interior: Tanker Manifold, Hose Rack, Turnout Pegs, Radio Desk & 2030 Telemetry ---
    # West wall tanker fill pipe manifold (-X, z = -1.95)
    b.box((-3.86, FLOOR_Y + 0.90, -1.95), (0.18, 1.80, 0.18), m["fire_red"], solid=True)
    b.box((-3.72, FLOOR_Y + 1.15, -1.95), (0.28, 0.16, 0.16), m["brass"])
    # Rear coiled fire-hose & tool workbench (-Z, x = -1.65, z = -3.28)
    b.box((-1.65, FLOOR_Y + 0.44, -3.28), (2.40, 0.88, 0.68), m["steel_grey"], solid=True)
    b.box((-1.65, FLOOR_Y + 0.90, -3.28), (2.46, 0.05, 0.74), m["oak_wood"], solid=True)
    for hx in (-2.35, -1.75, -1.15):
        b.box((hx, FLOOR_Y + 1.14, -3.28), (0.38, 0.40, 0.38), m["hose_tan"])
    # East wall volunteer turnout-gear rack (coats, yellow stripes & red helmets, x = +3.72, z = -1.65)
    b.box((3.72, FLOOR_Y + 1.00, -1.65), (0.54, 2.00, 2.50), m["steel_grey"], solid=True)
    for lz in (-2.35, -1.65, -0.95):
        b.box((3.56, FLOOR_Y + 1.02, lz), (0.26, 0.88, 0.46), m["hose_tan"])
        b.box((3.44, FLOOR_Y + 0.90, lz), (0.08, 0.14, 0.44), m["safety_yellow"])
        b.box((3.58, FLOOR_Y + 1.72, lz), (0.24, 0.18, 0.24), m["fire_red"])
    # East oak volunteer radio & pager desk (x = +2.65, z = +1.05) + 2030 Quarry-Blast & Fire-Index Board
    b.box((2.65, FLOOR_Y + 0.42, 1.05), (1.35, 0.84, 0.72), m["oak_wood"], solid=True)
    b.box((2.65, FLOOR_Y + 0.86, 1.05), (1.40, 0.05, 0.78), m["oak_wood"], solid=True)
    b.box((2.35, FLOOR_Y + 1.02, 1.05), (0.34, 0.26, 0.24), m["iron_dark"])
    b.box((2.95, FLOOR_Y + 0.98, 1.10), (0.22, 0.18, 0.18), m["brass"])
    # 2030 Quarry-Blast & Brush-Fire Weather Telemetry Display on east wall (x = +3.96, z = +2.15)
    b.box((3.96, 1.85, 2.15), (0.08, 0.92, 1.35), m["iron_dark"])
    b.box((3.92, 1.85, 2.15), (0.04, 0.76, 1.18), m["screen_teal"])
    b.box((3.90, 2.00, 2.15), (0.04, 0.14, 0.78), m["safety_yellow"])

    # Flush bay ceiling lamps seated cleanly to plaster ceiling (y = EAVE_Y - 0.16)
    for lx in (-1.65, 2.25):
        for lz in (-1.55, 1.55):
            b.box((lx, EAVE_Y - 0.19, lz), (0.34, 0.06, 0.78), m["lamp_glow"])

    # --- 6. Exterior Front Apron Prop (+Z): Cast-Iron Red Fire Hydrant ---
    hx, hz = -3.72, D / 2.0 + 0.95
    b.box((hx, FLOOR_Y + 0.06, hz), (0.34, 0.12, 0.34), m["iron_dark"])
    b.box((hx, FLOOR_Y + 0.44, hz), (0.22, 0.68, 0.22), m["fire_red"], solid=True)
    b.box((hx, FLOOR_Y + 0.56, hz), (0.36, 0.14, 0.14), m["fire_red"])
    b.box((hx, FLOOR_Y + 0.82, hz), (0.26, 0.12, 0.26), m["fire_red"])
    b.box((hx, FLOOR_Y + 0.90, hz), (0.10, 0.08, 0.10), m["brass"])

    b.done("stanehollow_firehouse: 8.6x7.8m (+1.6m apron) 1962 quarry-limestone & barn-red steel single-bay "
           "volunteer firehouse with roof siren mast, blank fascia & notice signs, open pumper bay, turnout "
           "pegs, hose bench, radio desk, 2030 quarry-blast/brush-fire weather board & street hydrant")


if __name__ == "__main__":
    build()
