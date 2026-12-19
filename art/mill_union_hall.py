"""Standing List Round 7: Tolvermill Workers' Union & Village Meeting Hall (`mill_union_hall`).

Design sheet: staging/gemini/design_mill_union_hall.md
Compact 9.6 x 7.6 m (+ 1.5 m covered front porch) 1948 Midwest brick-base & sage-clapboard
workers' union local & village meeting hall (+Z Main Street, -Z rear lane):
  * Red-brick lower foundation plinth, muted sage-grey horizontal clapboard walls, crisp white
    trim & rake bargeboards, pitched dark-shingle gable roof (5.45 m ridge), blank front gable
    fascia `sign_panel` (4.60 x 0.56 m) lit by 3 gooseneck lamps, and full-width sloped covered
    porch on 4 white square columns seated on red-brick piers.
  * Completely step-free flush maple floor (y = 0.04 m): open 1.45 x 2.25 m front double entry
    (+Z, x = 0.0) and 1.15 x 2.15 m rear kitchen/exit door (-Z, x = +2.85) under a rain hood.
  * Walkable interior: north low raised speaker stage with oak podium & blank wall banner
    `sign_panel`, two orderly banks of grounded navy-and-steel assembly chairs flanking a wide
    center aisle, east coffee-urn & potluck serving counter with twin 40-cup urns, and SW 2030
    shift-coach ETA & meeting bulletin screen.
  * Covered front porch props (+Z): blank glass-front bulletin board `sign_panel`, west grounded
    slatted porch bench, and east trash/ash drum.

Run with:  python3 art/build.py mill_union_hall
Writes mods/base/models/mill_union_hall.glb and art/data/mill_union_hall.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_red": "#8c4234",
    "clapboard_sage": "#b5bcb2",
    "trim_white": "#ede9dc",
    "union_navy": "#243b57",
    "roof_shingle": "#3d4248",
    "porch_wood": "#8d7152",
    "maple_floor": "#b08b5a",
    "plaster_in": "#eae4d6",
    "oak_wood": "#8f6339",
    "stainless": "#aeb6bc",
    "ceramic_cream": "#ebe7db",
    "iron_dark": "#2c3137",
    "brass": "#c69e3d",
    "glass_dark": "#314753",
    "lamp_glow": "#f6e8aa",
    "screen_teal": "#44b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "stainless", "brass", "lamp_glow", "screen_teal", "ceramic_cream")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("mill_union_hall")
    b.first = m["clapboard_sage"]

    W, D = 9.60, 7.60        # X: -4.80..+4.80, Z: -3.80..+3.80
    T = 0.28
    FLOOR_Y = 0.04
    EAVE_Y = 3.70
    RIDGE_Y = 5.45
    PORCH_D = 1.50           # Z: +3.80..+5.30

    # --- 1. Foundation Skirt, Flush Timber Porch Deck, Rear Exit Pad & Maple Hall Floor ---
    b.box((0.0, -0.225, PORCH_D / 2.0), (W + 0.24, 0.45, D + PORCH_D + 0.24), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + PORCH_D / 2.0), (W + 0.18, FLOOR_Y, PORCH_D + 0.08), m["porch_wood"], solid=True)
    b.box((2.85, 0.018, -D / 2.0 - 0.55), (2.10, 0.036, 1.10), m["porch_wood"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["maple_floor"], solid=True)
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W - 0.24, 0.16, D - 0.24), m["plaster_in"], solid=True)

    # --- 2. Outer Walls (Sage Clapboard + Red-Brick Foundation Plinth) ---
    # Front wall (+Z, z = +3.66): central double door (0.0, 1.45 x 2.25) + twin front windows (±3.05, 1.45 x 1.45)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["clapboard_sage"],
           gaps=[(0.0, 1.45, FLOOR_Y, FLOOR_Y + 2.25),
                 (-3.05, 1.45, 0.96, 2.41),
                 (3.05, 1.45, 0.96, 2.41)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear wall (-Z, z = -3.66): exit door (+2.85, 1.15 x 2.15) + rear kitchen window (-1.95, 1.60 x 1.20)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["clapboard_sage"],
           gaps=[(2.85, 1.15, FLOOR_Y, FLOOR_Y + 2.15),
                 (-1.95, 1.60, 1.15, 2.35)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with 3 evenly spaced tall hall windows each
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["clapboard_sage"],
               gaps=[(-2.10, 1.20, 1.00, 2.45),
                     (0.0, 1.20, 1.00, 2.45),
                     (2.10, 1.20, 1.00, 2.45)],
               thick=T, bottom=FLOOR_Y, solid=True)

    # Red-brick foundation plinth band around building (clear of doors) + white corner boards
    for sx in (-2.76, 2.76):
        b.box((sx, 0.36, D / 2.0 + 0.025), (4.06, 0.64, 0.06), m["brick_red"])
    b.box((-1.27, 0.36, -D / 2.0 - 0.025), (7.06, 0.64, 0.06), m["brick_red"])
    b.box((4.11, 0.36, -D / 2.0 - 0.025), (1.40, 0.64, 0.06), m["brick_red"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.025), 0.36, 0.0), (0.06, 0.64, D + 0.10), m["brick_red"])
        for cz in (-D / 2.0 + 0.07, D / 2.0 - 0.07):
            b.box((side * (W / 2.0 + 0.02), 2.20, cz), (0.08, 3.04, 0.14), m["trim_white"])

    # --- 3. Pitched Shingle Gable Roof, White Rake Trim, Blank Gable Fascia Sign & Covered Porch ---
    # Gable flush with front/rear walls so front gable fascia sign sits cleanly proud
    b.gable((0.0, EAVE_Y, 0.0), (W + 0.56, D + 0.04), RIDGE_Y - EAVE_Y,
            m["roof_shingle"], ridge="z", ends=m["clapboard_sage"], solid=True)
    b.box((0.0, RIDGE_Y + 0.03, 0.0), (0.16, 0.08, D + 0.44), m["trim_white"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.28), EAVE_Y - 0.03, 0.0), (0.06, 0.14, D + 0.40), m["trim_white"])
    for end_z in (-D / 2.0 - 0.10, D / 2.0 + 0.10):
        for side in (-1, 1):
            b.beam((0.0, RIDGE_Y + 0.02, end_z), (side * (W / 2.0 + 0.28), EAVE_Y - 0.02, end_z),
                   0.18, 0.09, m["trim_white"])

    # Blank navy-framed front gable fascia sign_panel (4.50 x 0.56 m) + 3 gooseneck lamps
    b.box((0.0, 4.02, D / 2.0 + 0.05), (4.68, 0.68, 0.07), m["union_navy"])
    b.box((0.0, 4.02, D / 2.0 + 0.085), (4.50, 0.56, 0.04), m["sign_panel"])
    for lx in (-1.55, 0.0, 1.55):
        b.box((lx, 4.46, D / 2.0 + 0.18), (0.04, 0.04, 0.30), m["iron_dark"])
        b.box((lx, 4.40, D / 2.0 + 0.31), (0.15, 0.08, 0.15), m["union_navy"])
        b.box((lx, 4.35, D / 2.0 + 0.31), (0.10, 0.04, 0.10), m["lamp_glow"])

    # Full-width covered front porch (+Z, z = +3.80..+5.30): 4 brick plinths, white columns, sloped roof
    for px in (-4.45, -1.45, 1.45, 4.45):
        b.box((px, FLOOR_Y + 0.36, D / 2.0 + PORCH_D - 0.16), (0.34, 0.72, 0.34), m["brick_red"], solid=True)
        b.box((px, FLOOR_Y + 0.75, D / 2.0 + PORCH_D - 0.16), (0.38, 0.07, 0.38), m["trim_white"])
        b.box((px, FLOOR_Y + 1.82, D / 2.0 + PORCH_D - 0.16), (0.16, 2.08, 0.16), m["trim_white"], solid=True)
    b.box((0.0, 2.92, D / 2.0 + PORCH_D - 0.16), (W + 0.24, 0.18, 0.18), m["trim_white"], solid=True)
    b.beam((0.0, 3.56, D / 2.0 - 0.02), (0.0, 2.98, D / 2.0 + PORCH_D + 0.16),
           W + 0.44, 0.09, m["roof_shingle"], solid=True)
    # Flush porch bulkhead lamp mounted cleanly against front wall above entry
    b.box((0.0, 2.92, D / 2.0 + 0.06), (0.22, 0.14, 0.12), m["iron_dark"])
    b.box((0.0, 2.89, D / 2.0 + 0.09), (0.14, 0.08, 0.08), m["lamp_glow"])

    # --- 4. Doors, Blank Porch Bulletin Case & Multi-Pane Hall Windows ---
    # Front assembly double doorway (+Z, x = 0.0): wrapped frame + pinned-open union-navy glazed door
    b.box((0.0, FLOOR_Y + 2.27, D / 2.0 - T / 2.0), (1.56, 0.09, T + 0.06), m["trim_white"])
    for dx in (-0.74, 0.74):
        b.box((dx, FLOOR_Y + 1.13, D / 2.0 - T / 2.0), (0.08, 2.26, T + 0.06), m["trim_white"])
    b.box((-0.64, FLOOR_Y + 1.11, D / 2.0 - 0.80), (0.055, 2.20, 1.08), m["union_navy"])
    b.box((-0.64, FLOOR_Y + 1.52, D / 2.0 - 0.80), (0.065, 1.04, 0.76), m["glass_dark"])
    b.box((-0.59, FLOOR_Y + 1.04, D / 2.0 - 1.20), (0.05, 0.26, 0.045), m["brass"])
    # Blank glass-fronted union & village bulletin board beside entry (x = +1.38)
    b.box((1.38, 1.66, D / 2.0 + 0.03), (0.86, 1.02, 0.06), m["union_navy"])
    b.box((1.38, 1.66, D / 2.0 + 0.06), (0.76, 0.90, 0.036), m["sign_panel"])

    # Rear kitchen/fire-exit door (-Z, x = +2.85) + rain hood + flush lamp
    b.box((2.85, FLOOR_Y + 2.17, -D / 2.0 + T / 2.0), (1.28, 0.09, T + 0.06), m["trim_white"])
    for dx in (-0.59, 0.59):
        b.box((2.85 + dx, FLOOR_Y + 1.08, -D / 2.0 + T / 2.0), (0.08, 2.16, T + 0.06), m["trim_white"])
    b.box((2.85, FLOOR_Y + 2.50, -D / 2.0 - 0.40), (1.60, 0.08, 0.80), m["iron_dark"], solid=True)
    b.box((2.85, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((2.85, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def hall_win(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.04, pos), (w + 0.18, 0.09, T + 0.10), m["trim_white"])
            b.box((center, y1 + 0.04, pos), (w + 0.18, 0.09, T + 0.10), m["trim_white"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["trim_white"])
            b.box((center, yc, pos), (0.05, h - 0.04, 0.07), m["trim_white"])
            b.box((center, yc + 0.04, pos), (w - 0.04, 0.05, 0.07), m["trim_white"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.04, center), (T + 0.10, 0.09, w + 0.18), m["trim_white"])
            b.box((pos, y1 + 0.04, center), (T + 0.10, 0.09, w + 0.18), m["trim_white"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["trim_white"])
            b.box((pos, yc, center), (0.07, h - 0.04, 0.05), m["trim_white"])
            b.box((pos, yc + 0.04, center), (0.07, 0.05, w - 0.04), m["trim_white"])

    hall_win("x", D / 2.0 - T / 2.0, -3.05, 1.45, 0.96, 2.41)
    hall_win("x", D / 2.0 - T / 2.0, 3.05, 1.45, 0.96, 2.41)
    hall_win("x", -D / 2.0 + T / 2.0, -1.95, 1.60, 1.15, 2.35)
    for side in (-1, 1):
        for wz in (-2.10, 0.0, 2.10):
            hall_win("z", side * (W / 2.0 - T / 2.0), wz, 1.20, 1.00, 2.45)

    # --- 5. Walkable Interior: Stage & Podium, Assembly Chairs, Coffee Counter & 2030 Coach Board ---
    # 5a. North raised oak speaker platform (y = 0.04..0.28) + side step + lectern + blank wall banner
    b.box((0.0, FLOOR_Y + 0.12, -2.65), (3.40, 0.24, 1.50), m["oak_wood"], solid=True)
    b.box((-1.95, FLOOR_Y + 0.06, -2.65), (0.50, 0.12, 0.90), m["oak_wood"], solid=True)
    # Oak speaker podium with brass microphone stand
    b.box((0.0, FLOOR_Y + 0.78, -2.22), (0.64, 1.08, 0.48), m["oak_wood"], solid=True)
    b.box((0.0, FLOOR_Y + 1.35, -2.22), (0.72, 0.06, 0.56), m["oak_wood"])
    b.box((0.18, FLOOR_Y + 1.50, -2.14), (0.04, 0.26, 0.04), m["brass"])
    # Blank framed hall banner / projection board on north wall
    b.box((0.0, 2.28, -D / 2.0 + T + 0.04), (2.70, 0.95, 0.05), m["union_navy"])
    b.box((0.0, 2.28, -D / 2.0 + T + 0.065), (2.56, 0.82, 0.036), m["sign_panel"])

    # 5b. Two orderly banks of grounded assembly chairs flanking a wide 2.20 m center aisle
    for cx in (-2.85, -2.15, -1.45, 1.45, 2.15):
        for cz in (-0.35, 0.75, 1.85):
            b.box((cx, FLOOR_Y + 0.22, cz), (0.38, 0.44, 0.36), m["iron_dark"])
            b.box((cx, FLOOR_Y + 0.45, cz), (0.42, 0.05, 0.40), m["union_navy"])
            b.box((cx, FLOOR_Y + 0.72, cz + 0.17), (0.42, 0.44, 0.05), m["union_navy"])

    # 5c. East coffee-urn & potluck serving bar (x = +3.98, z = -0.35)
    b.box((3.98, FLOOR_Y + 0.44, -0.35), (0.74, 0.88, 3.20), m["oak_wood"], solid=True)
    b.box((3.98, FLOOR_Y + 0.90, -0.35), (0.80, 0.05, 3.28), m["trim_white"], solid=True)
    # Twin 40-cup stainless coffee urns & stacked cream ceramic mugs
    for uz in (-1.25, -0.55):
        b.box((3.98, FLOOR_Y + 1.22, uz), (0.32, 0.58, 0.32), m["stainless"])
        b.box((3.98, FLOOR_Y + 1.54, uz), (0.28, 0.06, 0.28), m["iron_dark"])
    for mz in (0.25, 0.65):
        b.box((3.98, FLOOR_Y + 1.02, mz), (0.34, 0.20, 0.30), m["ceramic_cream"])

    # 5d. SW 2030 Wendwater Works-Coach ETA & Hall Schedule Display (x = -4.44, z = +2.65)
    b.box((-4.44, 1.78, 2.65), (0.08, 0.86, 1.24), m["iron_dark"])
    b.box((-4.40, 1.78, 2.65), (0.04, 0.70, 1.08), m["screen_teal"])

    # Flush interior ceiling lamps seated cleanly to plaster ceiling (y = EAVE_Y - 0.16)
    for lx in (-2.25, 2.25):
        for lz in (-1.55, 1.55):
            b.box((lx, EAVE_Y - 0.19, lz), (0.34, 0.06, 0.74), m["lamp_glow"])

    # --- 6. Exterior Covered Front Porch Props (+Z): Grounded Bench & Galvanized Ash/Trash Drum ---
    # West grounded slatted oak porch bench (x = -2.95, z = +4.48)
    bx0, bz0 = -2.95, D / 2.0 + 0.68
    for lx in (-0.62, 0.62):
        b.box((bx0 + lx, FLOOR_Y + 0.22, bz0 + 0.18), (0.05, 0.44, 0.05), m["iron_dark"])
        b.box((bx0 + lx, FLOOR_Y + 0.44, bz0 - 0.19), (0.05, 0.88, 0.05), m["iron_dark"])
    b.box((bx0, FLOOR_Y + 0.45, bz0), (1.46, 0.06, 0.44), m["oak_wood"], solid=True)
    b.box((bx0, FLOOR_Y + 0.78, bz0 - 0.16), (1.46, 0.28, 0.05), m["oak_wood"])
    # East galvanized metal ash/trash drum (x = +3.35, z = +4.48)
    b.box((3.35, FLOOR_Y + 0.44, D / 2.0 + 0.68), (0.48, 0.88, 0.48), m["stainless"], solid=True)
    b.box((3.35, FLOOR_Y + 0.90, D / 2.0 + 0.68), (0.52, 0.06, 0.52), m["iron_dark"])

    b.done("mill_union_hall: 9.6x7.6m (+1.5m covered porch) 1948 brick-base & sage-clapboard workers' union "
           "and village meeting hall with blank gable fascia & bulletin signs, step-free entry, raised speaker "
           "stage & podium, assembly chairs, coffee-urn serving bar, 2030 works-coach ETA display & porch bench")


if __name__ == "__main__":
    build()
