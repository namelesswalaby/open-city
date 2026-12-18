"""Standing List Round 6: Stanehollow General Store, Butcher & Lunch Counter (`stanehollow_store`).

Design sheet: staging/gemini/design_stanehollow_store.md
Compact 8.4 x 7.0 m (+ 1.5 m covered timber front porch) 1898 coursed-limestone & cream-clapboard
Midwest quarry-village general store (+Z Station Street, -Z rear supply alley):
  * Coursed quarry-stone base walls up to window-sill height, cream horizontal-clapboard upper
    walls, stepped wooden false-front parapet on +Z with blank forest-green framed fascia
    `sign_panel` (5.20 x 0.62 m) and three gooseneck lamps, pitched standing-seam forest-green
    gable roof (5.10 m ridge), and full-width sloped covered timber porch on 4 braced cedar posts.
  * Completely step-free flush timber entry (y = 0.04 m) through an open 1.30 x 2.25 m front
    store door (+Z) and a 1.20 x 2.15 m rear delivery door (-Z) under a metal rain hood.
  * Walkable interior: NW slanted-glass butcher & quarry-lunch deli counter with butcher cuts,
    cheddar wheels, slicer & coffee urn; center double-sided grocery gondola & oak barrels; east
    3-door lit dairy/beverage reach-in cooler; SW oak checkout counter with brass register &
    2030 county-quarry shift-tab tap terminal.
  * Front porch props (+Z): west slatted harvest produce crate & grounded oak bench; east white
    bagged-ice cooler chest & stacked firewood rack; blank porch notice board `sign_panel`.

Run with:  python3 art/build.py stanehollow_store
Writes mods/base/models/stanehollow_store.glb and art/data/stanehollow_store.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone_quarry": "#b5afa0",
    "clapboard_cream": "#e0d6be",
    "forest_green": "#284c3a",
    "roof_green": "#2f5743",
    "porch_wood": "#8f7150",
    "oak_floor": "#82613f",
    "plaster_in": "#e7e0ce",
    "oak_wood": "#93683f",
    "deli_white": "#eae7de",
    "stainless": "#aeb6bc",
    "ice_white": "#eef1f4",
    "apple_red": "#b8362c",
    "squash_org": "#d47c2a",
    "can_blue": "#36648b",
    "can_gold": "#cfa13a",
    "cheese_yel": "#e0bc4a",
    "glass_dark": "#314854",
    "iron_dark": "#2c3136",
    "brass": "#c29b3e",
    "lamp_glow": "#f7e8aa",
    "screen_teal": "#45b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "stainless", "ice_white", "deli_white", "brass", "lamp_glow", "screen_teal")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("stanehollow_store")
    b.first = m["clapboard_cream"]

    W, D = 8.40, 7.00        # X: -4.20..+4.20, Z: -3.50..+3.50
    T = 0.28
    FLOOR_Y = 0.04
    EAVE_Y = 3.55
    RIDGE_Y = 5.10
    PORCH_D = 1.50           # Z: +3.50..+5.00

    # --- 1. Foundation Skirt, Flush Timber Porch Deck, Rear Delivery Pad & Interior Floor ---
    b.box((0.0, -0.225, PORCH_D / 2.0), (W + 0.20, 0.45, D + PORCH_D + 0.20), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + PORCH_D / 2.0), (W + 0.16, FLOOR_Y, PORCH_D + 0.08), m["porch_wood"], solid=True)
    b.box((2.35, 0.018, -D / 2.0 - 0.55), (2.20, 0.036, 1.10), m["limestone_quarry"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["oak_floor"], solid=True)
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W - 0.24, 0.16, D - 0.24), m["plaster_in"], solid=True)

    # --- 2. Outer Walls (Cream Clapboard + Coursed Quarry-Stone Lower Wainscot) ---
    # Front wall (+Z, z = +3.36): central door (0.0, 1.30 x 2.25) + twin storefront windows (±2.55, 1.85 x 1.35)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["clapboard_cream"],
           gaps=[(0.0, 1.30, FLOOR_Y, FLOOR_Y + 2.25),
                 (-2.55, 1.85, 0.96, 2.31),
                 (2.55, 1.85, 0.96, 2.31)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear supply wall (-Z, z = -3.36): delivery door (+2.35, 1.20 x 2.15) + prep window (-1.65, 1.60 x 1.20)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["clapboard_cream"],
           gaps=[(2.35, 1.20, FLOOR_Y, FLOOR_Y + 2.15),
                 (-1.65, 1.60, 1.08, 2.28)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with side windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["clapboard_cream"],
               gaps=[(-0.45, 1.45, 1.05, 2.25)], thick=T, bottom=FLOOR_Y, solid=True)

    # Coursed Stanehollow quarry-limestone base wainscot up to sill height (y = 0.04..0.94, clear of doorways)
    for sx in (-2.44, 2.44):
        b.box((sx, 0.49, D / 2.0 + 0.025), (3.56, 0.90, 0.06), m["limestone_quarry"])
    b.box((-1.23, 0.49, -D / 2.0 - 0.025), (5.98, 0.90, 0.06), m["limestone_quarry"])
    b.box((3.59, 0.49, -D / 2.0 - 0.025), (1.26, 0.90, 0.06), m["limestone_quarry"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.025), 0.49, 0.0), (0.06, 0.90, D + 0.10), m["limestone_quarry"])
        # Corner forest-green timber trim boards
        for cz in (-D / 2.0 + 0.08, D / 2.0 - 0.08):
            b.box((side * (W / 2.0 + 0.02), 2.25, cz), (0.08, 2.66, 0.14), m["forest_green"])

    # --- 3. Gable Standing-Seam Roof, Stepped False-Front Parapet & Covered Timber Porch ---
    # Main gable roof (ridge along Z, tucked cleanly BEHIND the false-front parapet at z = +3.22)
    b.gable((0.0, EAVE_Y, -0.24), (W + 0.44, D - 0.12), RIDGE_Y - EAVE_Y,
            m["roof_green"], ridge="z", ends=m["clapboard_cream"], solid=True)
    b.box((0.0, RIDGE_Y + 0.03, -0.24), (0.14, 0.08, D - 0.06), m["forest_green"])

    # Classic Midwest stepped false-front wooden parapet (+Z, z = +3.36, y = 3.55..5.15)
    b.box((0.0, 4.02, D / 2.0 - T / 2.0), (W + 0.12, 0.96, T), m["clapboard_cream"], solid=True)
    b.box((0.0, 4.82, D / 2.0 - T / 2.0), (5.80, 0.66, T), m["clapboard_cream"], solid=True)
    # Forest-green bracketed cornice caps across parapet tiers
    b.box((0.0, 5.18, D / 2.0 - 0.08), (5.96, 0.11, 0.42), m["forest_green"], solid=True)
    for sx in (-3.56, 3.56):
        b.box((sx, 4.53, D / 2.0 - 0.08), (1.42, 0.10, 0.40), m["forest_green"], solid=True)
    # Blank false-front main fascia sign_panel (5.20 x 0.62 m) framed in forest green
    b.box((0.0, 4.46, D / 2.0 + 0.03), (5.38, 0.76, 0.07), m["forest_green"])
    b.box((0.0, 4.46, D / 2.0 + 0.065), (5.20, 0.62, 0.04), m["sign_panel"])
    # Three brass gooseneck fascia lamps above the sign board
    for lx in (-1.80, 0.0, 1.80):
        b.box((lx, 4.92, D / 2.0 + 0.18), (0.04, 0.04, 0.32), m["iron_dark"])
        b.box((lx, 4.86, D / 2.0 + 0.32), (0.15, 0.08, 0.15), m["forest_green"])
        b.box((lx, 4.81, D / 2.0 + 0.32), (0.10, 0.04, 0.10), m["lamp_glow"])

    # Full-width covered timber front porch (+Z, z = +3.50..+5.00): 4 posts, beam, knee braces, sloped metal roof
    post_xs = (-3.95, -1.25, 1.25, 3.95)
    for px in post_xs:
        b.box((px, FLOOR_Y + 0.05, D / 2.0 + PORCH_D - 0.14), (0.20, 0.10, 0.20), m["limestone_quarry"])
        b.box((px, FLOOR_Y + 1.40, D / 2.0 + PORCH_D - 0.14), (0.14, 2.66, 0.14), m["porch_wood"], solid=True)
        for s in (-1, 1):
            if (px == -3.95 and s == -1) or (px == 3.95 and s == 1):
                continue
            b.beam((px, 2.38, D / 2.0 + PORCH_D - 0.14),
                   (px + s * 0.38, 2.74, D / 2.0 + PORCH_D - 0.14), 0.06, 0.06, m["porch_wood"])
    # Porch header beam + sloped forest-green metal canopy roof
    b.box((0.0, 2.78, D / 2.0 + PORCH_D - 0.14), (W + 0.24, 0.16, 0.16), m["forest_green"], solid=True)
    b.beam((0.0, 3.44, D / 2.0 - 0.02), (0.0, 2.84, D / 2.0 + PORCH_D + 0.18),
           W + 0.44, 0.09, m["roof_green"], solid=True)
    # Flush porch bulkhead lamp mounted cleanly against front wall above the door
    b.box((0.0, 2.86, D / 2.0 + 0.06), (0.22, 0.14, 0.12), m["iron_dark"])
    b.box((0.0, 2.83, D / 2.0 + 0.09), (0.14, 0.08, 0.08), m["lamp_glow"])

    # --- 4. Doors, Storefront Windows & Blank Porch Notice Board ---
    # Front customer door (+Z, x = 0.0): frame wraps wall thickness cleanly + pinned-open glazed timber door
    b.box((0.0, FLOOR_Y + 2.27, D / 2.0 - T / 2.0), (1.40, 0.09, T + 0.06), m["forest_green"])
    for dx in (-0.66, 0.66):
        b.box((dx, FLOOR_Y + 1.13, D / 2.0 - T / 2.0), (0.08, 2.26, T + 0.06), m["forest_green"])
    b.box((-0.56, FLOOR_Y + 1.11, D / 2.0 - 0.78), (0.055, 2.20, 1.06), m["forest_green"])
    b.box((-0.56, FLOOR_Y + 1.54, D / 2.0 - 0.78), (0.065, 1.04, 0.76), m["glass_dark"])
    b.box((-0.51, FLOOR_Y + 1.04, D / 2.0 - 1.18), (0.05, 0.24, 0.045), m["brass"])

    # Blank porch daily-specials & notice chalkboard (sign_panel) beside front doorway (x = +1.12)
    b.box((1.12, 1.62, D / 2.0 + 0.025), (0.76, 0.96, 0.05), m["forest_green"])
    b.box((1.12, 1.62, D / 2.0 + 0.05), (0.66, 0.86, 0.036), m["sign_panel"])

    # Rear delivery door (-Z, x = +2.35) + rain hood + flush bulkhead lamp
    b.box((2.35, FLOOR_Y + 2.17, -D / 2.0 + T / 2.0), (1.30, 0.09, T + 0.06), m["forest_green"])
    for dx in (-0.61, 0.61):
        b.box((2.35 + dx, FLOOR_Y + 1.08, -D / 2.0 + T / 2.0), (0.08, 2.16, T + 0.06), m["forest_green"])
    b.box((2.35, FLOOR_Y + 2.50, -D / 2.0 - 0.42), (1.66, 0.08, 0.84), m["iron_dark"], solid=True)
    b.box((2.35, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((2.35, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def framed_win(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.04, pos), (w + 0.18, 0.09, T + 0.10), m["limestone_quarry"])
            b.box((center, y1 + 0.04, pos), (w + 0.16, 0.09, T + 0.08), m["forest_green"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["forest_green"])
            b.box((center, yc, pos), (0.05, h - 0.04, 0.07), m["forest_green"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.04, center), (T + 0.10, 0.09, w + 0.18), m["limestone_quarry"])
            b.box((pos, y1 + 0.04, center), (T + 0.08, 0.09, w + 0.16), m["forest_green"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["forest_green"])
            b.box((pos, yc, center), (0.07, h - 0.04, 0.05), m["forest_green"])

    framed_win("x", D / 2.0 - T / 2.0, -2.55, 1.85, 0.96, 2.31)
    framed_win("x", D / 2.0 - T / 2.0, 2.55, 1.85, 0.96, 2.31)
    framed_win("x", -D / 2.0 + T / 2.0, -1.65, 1.60, 1.08, 2.28)
    framed_win("z", -W / 2.0 + T / 2.0, -0.45, 1.45, 1.05, 2.25)
    framed_win("z", W / 2.0 - T / 2.0, -0.45, 1.45, 1.05, 2.25)

    # --- 5. Walkable Interior: Butcher/Deli Case, Grocery Gondola, Dairy Cooler & Checkout ---
    # 5a. NW butcher & quarry-lunch deli counter (x = -1.75, z = -1.95)
    b.box((-1.75, FLOOR_Y + 0.44, -1.95), (2.50, 0.88, 0.84), m["deli_white"], solid=True)
    b.box((-1.75, FLOOR_Y + 0.91, -1.95), (2.56, 0.06, 0.90), m["oak_wood"], solid=True)
    # Slanted glass refrigerated meat/cheese display dome + cheese wheels & butcher parcels
    b.box((-2.15, FLOOR_Y + 1.18, -1.62), (1.56, 0.48, 0.04), m["glass_dark"])
    b.box((-2.15, FLOOR_Y + 1.42, -1.84), (1.56, 0.04, 0.48), m["glass_dark"])
    for gx in (-2.93, -1.37):
        b.box((gx, FLOOR_Y + 1.18, -1.84), (0.04, 0.50, 0.48), m["stainless"])
    for ix, imat in [(-2.65, m["cheese_yel"]), (-2.30, m["apple_red"]), (-1.95, m["deli_white"]), (-1.62, m["cheese_yel"])]:
        b.box((ix, FLOOR_Y + 1.02, -1.90), (0.26, 0.14, 0.34), imat)
    # Stainless meat slicer & hot coffee urn on east end of deli counter
    b.box((-0.88, FLOOR_Y + 1.10, -1.92), (0.34, 0.32, 0.32), m["stainless"])
    b.box((-0.88, FLOOR_Y + 1.16, -2.26), (0.24, 0.44, 0.24), m["stainless"])
    # Rear butcher chopping block & blank deli menu board (-Z wall)
    b.box((-2.95, FLOOR_Y + 0.46, -2.85), (0.84, 0.92, 0.70), m["oak_wood"], solid=True)
    b.box((-1.65, 2.66, -D / 2.0 + T + 0.04), (2.30, 0.64, 0.05), m["forest_green"])
    b.box((-1.65, 2.66, -D / 2.0 + T + 0.065), (2.20, 0.54, 0.036), m["sign_panel"])

    # 5b. Center double-sided wooden grocery gondola (x = +0.55, z = +0.25) + twin oak barrels
    b.box((0.55, FLOOR_Y + 0.72, 0.25), (0.76, 1.44, 2.50), m["oak_wood"], solid=True)
    for sy in (0.42, 0.84, 1.24):
        for sside in (-0.28, 0.28):
            b.box((0.55 + sside, FLOOR_Y + sy + 0.10, -0.45), (0.22, 0.18, 0.84), m["can_blue"])
            b.box((0.55 + sside, FLOOR_Y + sy + 0.10, 0.45), (0.22, 0.18, 0.84), m["can_gold"])
            b.box((0.55 + sside, FLOOR_Y + sy + 0.10, 1.12), (0.22, 0.18, 0.38), m["apple_red"])
    # Twin banded oak dry-goods barrels near front west window
    for bx in (-3.30, -2.65):
        b.box((bx, FLOOR_Y + 0.42, 2.55), (0.50, 0.84, 0.50), m["oak_wood"], solid=True)
        for by in (0.22, 0.62):
            b.box((bx, FLOOR_Y + by, 2.55), (0.53, 0.045, 0.53), m["iron_dark"])

    # 5c. East 3-door stainless dairy & beverage reach-in cooler (x = +3.52, z = -0.35)
    b.box((3.52, FLOOR_Y + 1.05, -0.35), (0.72, 2.10, 2.70), m["stainless"], solid=True)
    b.box((3.14, FLOOR_Y + 1.12, -0.35), (0.04, 1.56, 2.46), m["lamp_glow"])
    b.box((3.12, FLOOR_Y + 1.12, -0.35), (0.04, 1.54, 2.42), m["glass_dark"])
    for dz in (-1.18, -0.35, 0.48):
        b.box((3.10, FLOOR_Y + 1.12, dz), (0.05, 1.58, 0.05), m["stainless"])
        b.box((3.08, FLOOR_Y + 1.12, dz + 0.34), (0.045, 0.36, 0.045), m["iron_dark"])

    # 5d. SW oak checkout counter with brass register & 2030 Quarry-Tab Tap Terminal (x = -2.45, z = +1.35)
    b.box((-2.45, FLOOR_Y + 0.44, 1.35), (1.70, 0.88, 0.72), m["oak_wood"], solid=True)
    b.box((-2.45, FLOOR_Y + 0.90, 1.35), (1.76, 0.05, 0.78), m["limestone_quarry"], solid=True)
    b.box((-2.85, FLOOR_Y + 1.06, 1.35), (0.36, 0.28, 0.32), m["brass"])
    # 2030 Quarry-Tab & Co-Op Badge Reader Terminal
    b.box((-1.92, FLOOR_Y + 1.08, 1.48), (0.26, 0.30, 0.22), m["iron_dark"])
    b.box((-1.92, FLOOR_Y + 1.12, 1.60), (0.20, 0.16, 0.036), m["screen_teal"])

    # Flush interior ceiling lamps seated cleanly to plaster ceiling (y = EAVE_Y - 0.16)
    for lx in (-2.00, 1.75):
        for lz in (-1.35, 1.35):
            b.box((lx, EAVE_Y - 0.19, lz), (0.34, 0.06, 0.34), m["lamp_glow"])

    # --- 6. Exterior Covered Front Porch Props (+Z, z ∈ [+3.50, +5.00]) ---
    # West porch: slatted wooden produce display bin (apples & squash) + grounded oak porch bench
    b.box((-3.15, FLOOR_Y + 0.40, D / 2.0 + 0.56), (1.10, 0.80, 0.62), m["oak_wood"], solid=True)
    b.box((-3.40, FLOOR_Y + 0.84, D / 2.0 + 0.56), (0.44, 0.14, 0.46), m["apple_red"])
    b.box((-2.88, FLOOR_Y + 0.84, D / 2.0 + 0.56), (0.44, 0.14, 0.46), m["squash_org"])
    # Grounded oak porch bench under west window (with backrest support uprights)
    bx0, bz0 = -1.78, D / 2.0 + 0.62
    for lx in (-0.54, 0.54):
        b.box((bx0 + lx, FLOOR_Y + 0.22, bz0 + 0.18), (0.05, 0.44, 0.05), m["iron_dark"])
        b.box((bx0 + lx, FLOOR_Y + 0.44, bz0 - 0.19), (0.05, 0.88, 0.05), m["iron_dark"])
    b.box((bx0, FLOOR_Y + 0.45, bz0), (1.28, 0.06, 0.44), m["oak_wood"], solid=True)
    b.box((bx0, FLOOR_Y + 0.78, bz0 - 0.16), (1.28, 0.28, 0.05), m["oak_wood"])

    # East porch: white insulated bagged-ice chest + open-frame stacked firewood rack
    b.box((2.15, FLOOR_Y + 0.46, D / 2.0 + 0.56), (1.30, 0.92, 0.66), m["ice_white"], solid=True)
    b.box((2.15, FLOOR_Y + 0.95, D / 2.0 + 0.56), (1.34, 0.07, 0.70), m["ice_white"])
    b.box((2.15, FLOOR_Y + 0.62, D / 2.0 + 0.90), (0.82, 0.24, 0.036), m["sign_panel"])
    # Open steel frame firewood rack showing stacked split logs cleanly
    fx0, fz0 = 3.40, D / 2.0 + 0.54
    b.box((fx0, FLOOR_Y + 0.05, fz0), (0.80, 0.06, 0.42), m["iron_dark"])
    for sx in (-0.38, 0.38):
        b.box((fx0 + sx, FLOOR_Y + 0.48, fz0), (0.05, 0.88, 0.42), m["iron_dark"])
    b.box((fx0, FLOOR_Y + 0.90, fz0), (0.80, 0.05, 0.42), m["iron_dark"])
    for ly in (0.20, 0.42, 0.64):
        b.box((fx0, FLOOR_Y + ly, fz0), (0.70, 0.18, 0.36), m["porch_wood"], solid=True)

    b.done("stanehollow_store: 8.4x7.0m (+1.5m covered porch) 1898 quarry-limestone & cream-clapboard "
           "general store with stepped false-front parapet, blank fascia & notice signs, step-free entry, "
           "butcher/lunch deli case, grocery gondola, dairy cooler, 2030 quarry-tab terminal & porch props")


if __name__ == "__main__":
    build()
