"""Standing List Round 6: Damhead Upper Street Ice Cream & Custard Parlor (`damhead_ice_cream`).

Design sheet: staging/gemini/design_damhead_ice_cream.md
Compact 7.0 x 6.0 m (+ 1.6 m paved front patio apron) Midwest brick-and-limestone ice cream &
frozen custard corner parlor on Damhead's Upper Street / rail-trail 8:30 summer evening walk:
  * Warm cream-painted brick facade over a dressed Indiana limestone plinth, deep lake-teal
    wood storefront trim, stepped center parapet with limestone coping, blank parapet fascia
    `sign_panel` (4.20 x 0.50 m), blank walk-up flavour board `sign_panel`, and a cantilevered
    cream-and-teal striped awning over the walk-up service window and counter sill.
  * Completely step-free flush terrazzo entry (y = 0.04 m) through an open 1.25 x 2.25 m front
    customer door (+Z) and a 1.05 x 2.15 m rear alley dairy-delivery door (-Z).
  * Walkable interior: L-shaped teal & marble service counter with slanted glass dipping
    cabinet (8 colourful custard tubs), waffle-cone baker & brass register; rear twin stainless
    batch-freezer machines & blank wall menu board; two west trail-view banquette tables; and
    a 2030 silent trail-pager & reservoir sunset screen beside the walk-up hatch.
  * Front patio apron (+Z): two grounded iron bistro tables with four grounded patio chairs and
    a trailside inverted-U bike hitch rail on the west flank.

Run with:  python3 art/build.py damhead_ice_cream
Writes mods/base/models/damhead_ice_cream.glb and art/data/damhead_ice_cream.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_cream": "#d9ccb4",
    "limestone": "#c8c2b2",
    "teal_trim": "#235a60",
    "awning_cream": "#efe9d8",
    "awning_teal": "#2a757a",
    "terrazzo_floor": "#ded9cc",
    "tile_teal": "#397d80",
    "plaster_in": "#eee8da",
    "roof_dark": "#474b4f",
    "marble_top": "#edeae2",
    "stainless": "#aeb6bc",
    "custard_van": "#f2e4b8",
    "custard_choc": "#633d28",
    "custard_berry": "#c95b72",
    "custard_mint": "#78b895",
    "cone_tan": "#c9924b",
    "glass_dark": "#334d59",
    "iron_dark": "#2b3036",
    "brass": "#c49c3f",
    "lamp_glow": "#f6e8ae",
    "screen_teal": "#45b5a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "marble_top", "stainless", "brass", "lamp_glow", "screen_teal", "tile_teal")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("damhead_ice_cream")
    b.first = m["brick_cream"]

    W, D = 7.00, 6.00        # X: -3.50..+3.50, Z: -3.00..+3.00
    T = 0.26
    FLOOR_Y = 0.04
    EAVE_Y = 3.70
    PATIO_D = 1.60           # Z: +3.00..+4.60

    # --- 1. Foundation Skirt, Paved Patio Apron, Alley Apron & Flush Interior Floor ---
    b.box((0.0, -0.225, PATIO_D / 2.0), (W + 0.20, 0.45, D + PATIO_D + 0.20), m["iron_dark"], solid=True)
    # Front limestone patio apron (+Z) and rear concrete service pad (-Z)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + PATIO_D / 2.0), (W + 0.16, FLOOR_Y, PATIO_D + 0.08), m["limestone"], solid=True)
    b.box((2.00, 0.018, -D / 2.0 - 0.55), (2.00, 0.036, 1.10), m["limestone"], solid=True)
    # Interior terrazzo floor
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["terrazzo_floor"], solid=True)
    # Flat ceiling & recessed roof deck inside parapet
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W - 0.20, 0.16, D - 0.20), m["plaster_in"], solid=True)
    b.box((0.0, EAVE_Y + 0.02, 0.0), (W - 0.14, 0.12, D - 0.14), m["roof_dark"], solid=True)

    # --- 2. Outer Brick Walls, Limestone Plinth, Windows & Open Flush Doors ---
    # South street front (+Z, z = +2.87): open door (-1.75, 1.25 x 2.25) + walk-up window (+1.35, 2.30 x 1.30)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_cream"],
           gaps=[(-1.75, 1.25, FLOOR_Y, FLOOR_Y + 2.25),
                 (1.35, 2.30, 1.02, 2.32)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # North rear alley wall (-Z, z = -2.87): delivery door (+2.00, 1.05 x 2.15) + prep window (-1.30, 1.50 x 1.15)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_cream"],
           gaps=[(2.00, 1.05, FLOOR_Y, FLOOR_Y + 2.15),
                 (-1.30, 1.50, 1.10, 2.25)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West side wall (-X, x = -3.37): trail-view banquette window (z = +0.20, 2.20 x 1.35)
    b.wall("z", -W / 2.0 + T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_cream"],
           gaps=[(0.20, 2.20, 0.95, 2.30)], thick=T, bottom=FLOOR_Y, solid=True)
    # East side wall (+X, x = +3.37): east window (z = +0.60, 1.40 x 1.20)
    b.wall("z", W / 2.0 - T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_cream"],
           gaps=[(0.60, 1.40, 1.05, 2.25)], thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed limestone base plinth band (skipping doorway spans cleanly)
    b.box((-2.95, 0.34, D / 2.0 + 0.02), (1.16, 0.60, 0.05), m["limestone"])
    b.box((1.22, 0.34, D / 2.0 + 0.02), (4.62, 0.60, 0.05), m["limestone"])
    b.box((-1.05, 0.34, -D / 2.0 - 0.02), (4.96, 0.60, 0.05), m["limestone"])
    b.box((3.04, 0.34, -D / 2.0 - 0.02), (0.98, 0.60, 0.05), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), 0.34, 0.0), (0.05, 0.60, D + 0.08), m["limestone"])

    # Corner brick pilasters on front facade (+Z)
    for sx in (-W / 2.0 + 0.22, W / 2.0 - 0.22):
        b.box((sx, EAVE_Y / 2.0 + 0.02, D / 2.0 + 0.03), (0.44, EAVE_Y, 0.08), m["brick_cream"])
        b.box((sx, EAVE_Y - 0.14, D / 2.0 + 0.06), (0.50, 0.12, 0.12), m["limestone"])

    # --- 3. Stepped Front Parapet, Side Parapets, Limestone Coping & Roof HVAC Curb ---
    # Front parapet (+Z) with stepped central crest (y = 3.70..4.65)
    b.box((0.0, 3.98, D / 2.0 - 0.13), (W + 0.04, 0.56, 0.26), m["brick_cream"], solid=True)
    b.box((0.0, 4.44, D / 2.0 - 0.13), (4.80, 0.36, 0.26), m["brick_cream"], solid=True)
    # Continuous limestone belt cornice & coping caps
    b.box((0.0, 3.72, D / 2.0 + 0.07), (W + 0.18, 0.12, 0.16), m["limestone"])
    b.box((0.0, 4.65, D / 2.0 - 0.13), (4.92, 0.09, 0.34), m["limestone"], solid=True)
    for sx in (-2.95, 2.95):
        b.box((sx, 4.29, D / 2.0 - 0.13), (1.22, 0.09, 0.34), m["limestone"], solid=True)
    # Side and rear low parapets + limestone coping
    for side in (-1, 1):
        b.box((side * (W / 2.0 - 0.13), 3.92, -0.10), (0.26, 0.44, D - 0.20), m["brick_cream"], solid=True)
        b.box((side * (W / 2.0 - 0.13), 4.17, -0.10), (0.32, 0.08, D - 0.16), m["limestone"], solid=True)
    b.box((0.0, 3.92, -D / 2.0 + 0.13), (W - 0.20, 0.44, 0.26), m["brick_cream"], solid=True)
    b.box((0.0, 4.17, -D / 2.0 + 0.13), (W + 0.08, 0.08, 0.32), m["limestone"], solid=True)
    # Recessed rooftop condenser box (cleanly behind parapet)
    b.box((1.65, 3.98, -1.25), (1.10, 0.56, 0.90), m["stainless"], solid=True)
    b.box((1.65, 4.28, -1.25), (0.96, 0.05, 0.76), m["iron_dark"])

    # Blank parapet fascia sign_panel (4.20 x 0.50 m, teal frame)
    b.box((0.0, 4.18, D / 2.0 + 0.03), (4.36, 0.62, 0.07), m["teal_trim"])
    b.box((0.0, 4.18, D / 2.0 + 0.065), (4.20, 0.50, 0.04), m["sign_panel"])
    # Brass gooseneck fascia lamps (3 lamps with wall arms)
    for lx in (-1.50, 0.0, 1.50):
        b.box((lx, 4.52, D / 2.0 + 0.18), (0.04, 0.04, 0.32), m["brass"])
        b.box((lx, 4.46, D / 2.0 + 0.32), (0.14, 0.08, 0.14), m["teal_trim"])
        b.box((lx, 4.41, D / 2.0 + 0.32), (0.10, 0.04, 0.10), m["lamp_glow"])

    # --- 4. Doors, Storefront Walk-Up Window, Striped Awning & Blank Flavour Board ---
    # Front customer door frame + pinned-open lake-teal glazed door (+Z, x = -1.75)
    b.box((-1.75, FLOOR_Y + 2.29, D / 2.0), (1.42, 0.09, T + 0.08), m["teal_trim"])
    for dx in (-0.67, 0.67):
        b.box((-1.75 + dx, FLOOR_Y + 1.13, D / 2.0), (0.09, 2.26, T + 0.08), m["teal_trim"])
    # Door leaf pinned cleanly open inward against west interior jamb (x = -2.30, z = +2.24)
    b.box((-2.28, FLOOR_Y + 1.11, D / 2.0 - 0.62), (0.055, 2.20, 1.06), m["teal_trim"])
    b.box((-2.28, FLOOR_Y + 1.55, D / 2.0 - 0.62), (0.065, 1.08, 0.78), m["glass_dark"])
    b.box((-2.23, FLOOR_Y + 1.04, D / 2.0 - 1.02), (0.05, 0.24, 0.045), m["brass"])
    # Transom lite above front door
    b.box((-1.75, FLOOR_Y + 2.58, D / 2.0 - 0.06), (1.30, 0.42, 0.06), m["glass_dark"])
    b.box((-1.75, FLOOR_Y + 2.82, D / 2.0), (1.42, 0.08, T + 0.08), m["teal_trim"])
    for dx in (-0.67, 0.0, 0.67):
        b.box((-1.75 + dx, FLOOR_Y + 2.58, D / 2.0 - 0.02), (0.06, 0.42, 0.08), m["teal_trim"])

    # Walk-up service window (+Z, x = +1.35, w = 2.30, y = 1.02..2.32) with cantilevered limestone sill
    b.box((1.35, 0.99, D / 2.0 + 0.16), (2.48, 0.07, 0.46), m["limestone"], solid=True)
    for bx in (0.35, 1.35, 2.35):
        b.box((bx, 0.86, D / 2.0 + 0.14), (0.08, 0.20, 0.24), m["limestone"])
    b.box((1.35, 2.36, D / 2.0), (2.46, 0.09, T + 0.08), m["teal_trim"])
    for sx in (0.16, 2.54):
        b.box((sx, 1.67, D / 2.0), (0.09, 1.34, T + 0.08), m["teal_trim"])
    # Left pane fixed glass; right pane slid slightly open as walk-up service hatch
    b.box((0.82, 1.67, D / 2.0 - 0.07), (1.16, 1.24, 0.05), m["glass_dark"])
    b.box((1.92, 1.98, D / 2.0 - 0.05), (1.12, 0.62, 0.05), m["glass_dark"])
    b.box((1.36, 1.67, D / 2.0 - 0.04), (0.06, 1.28, 0.08), m["teal_trim"])
    b.box((1.92, 1.65, D / 2.0 - 0.04), (1.14, 0.05, 0.07), m["teal_trim"])
    # Teal wainscot panel below walk-up sill
    b.box((1.35, 0.78, D / 2.0 + 0.02), (2.30, 0.34, 0.05), m["teal_trim"])

    # Blank walk-up flavour menu board (sign_panel, 0.86 x 1.06 m) between door and window
    b.box((-0.48, 1.65, D / 2.0 + 0.025), (0.96, 1.16, 0.05), m["teal_trim"])
    b.box((-0.48, 1.65, D / 2.0 + 0.05), (0.86, 1.06, 0.036), m["sign_panel"])

    # Cantilevered cream-and-teal striped canvas awning across the full storefront (+Z)
    AWN_N = 8
    awn_w = 5.90 / AWN_N
    for i in range(AWN_N):
        ax = -2.95 + (i + 0.5) * awn_w
        mat = m["awning_teal"] if i % 2 == 0 else m["awning_cream"]
        # Continuous sloped canvas stripe from front wall (y=3.24, z=3.00) to front lip (y=2.66, z=4.14)
        b.beam((ax, 3.24, D / 2.0 + 0.01), (ax, 2.66, D / 2.0 + 1.14), awn_w, 0.055, mat)
        # Front valance drop
        b.box((ax, 2.53, D / 2.0 + 1.14), (awn_w + 0.002, 0.24, 0.045), mat)
    # Triangular awning side cheeks (closed canvas ends)
    for side in (-1, 1):
        cx = side * 2.93
        b.seen.plate(cx, [(-(D / 2.0 + 0.01), 3.24), (-(D / 2.0 + 1.14), 2.66), (-(D / 2.0 + 0.01), 2.66)],
                     0.045, m["awning_teal"], side=side)
    # Dark-iron awning brackets tucked cleanly beneath the awning frame
    for bx in (-2.78, -0.45, 2.78):
        b.box((bx, 2.65, D / 2.0 + 0.54), (0.045, 0.045, 1.08), m["iron_dark"])
        b.beam((bx, 2.38, D / 2.0 - 0.02), (bx, 2.65, D / 2.0 + 0.62), 0.04, 0.04, m["iron_dark"])
    # Flush under-awning bulkhead lights seated against front wall
    for lx in (-1.75, 1.35):
        b.box((lx, 2.88, D / 2.0 + 0.06), (0.20, 0.14, 0.12), m["iron_dark"])
        b.box((lx, 2.85, D / 2.0 + 0.09), (0.14, 0.08, 0.08), m["lamp_glow"])

    # Side & rear windows + rear alley door (-Z)
    def framed_window(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.03, pos), (w + 0.14, 0.08, T + 0.10), m["limestone"])
            b.box((center, y1 + 0.03, pos), (w + 0.14, 0.08, T + 0.10), m["limestone"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["teal_trim"])
            b.box((center, yc, pos), (0.05, h - 0.04, 0.07), m["teal_trim"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.03, center), (T + 0.10, 0.08, w + 0.14), m["limestone"])
            b.box((pos, y1 + 0.03, center), (T + 0.10, 0.08, w + 0.14), m["limestone"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["teal_trim"])
            b.box((pos, yc, center), (0.07, h - 0.04, 0.05), m["teal_trim"])

    framed_window("z", -W / 2.0 + T / 2.0, 0.20, 2.20, 0.95, 2.30)
    framed_window("z", W / 2.0 - T / 2.0, 0.60, 1.40, 1.05, 2.25)
    framed_window("x", -D / 2.0 + T / 2.0, -1.30, 1.50, 1.10, 2.25)

    # Rear dairy-delivery door (-Z, x = +2.00) + rain hood + bulkhead lamp
    b.box((2.00, FLOOR_Y + 2.19, -D / 2.0), (1.20, 0.09, T + 0.08), m["teal_trim"])
    for dx in (-0.56, 0.56):
        b.box((2.00 + dx, FLOOR_Y + 1.08, -D / 2.0), (0.08, 2.16, T + 0.08), m["teal_trim"])
    b.box((2.00, FLOOR_Y + 2.48, -D / 2.0 - 0.36), (1.50, 0.08, 0.72), m["iron_dark"], solid=True)
    b.box((2.00, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((2.00, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    # --- 5. Walkable Interior: Dipping Cabinet, Batch Freezers, Banquettes & 2030 Pager ---
    # 5a. L-shaped service counter & glass dipping cabinet (x = -0.15..+2.25, z = -0.35)
    # Main dipping case body (teal paneled base + marble serving ledge)
    b.box((0.90, FLOOR_Y + 0.44, -0.35), (2.20, 0.88, 0.82), m["teal_trim"], solid=True)
    b.box((0.90, FLOOR_Y + 0.91, -0.25), (2.28, 0.06, 0.94), m["marble_top"], solid=True)
    # Recessed stainless cold well + 8 colourful frozen-custard tubs
    b.box((0.65, FLOOR_Y + 0.94, -0.38), (1.60, 0.06, 0.62), m["stainless"])
    tub_mats = [m["custard_van"], m["custard_choc"], m["custard_berry"], m["custard_mint"],
                m["custard_berry"], m["custard_van"], m["custard_mint"], m["custard_choc"]]
    for ti, tmat in enumerate(tub_mats):
        col = ti % 4
        row = ti // 4
        tx = 0.05 + col * 0.38
        tz = -0.52 + row * 0.28
        b.box((tx, FLOOR_Y + 0.99, tz), (0.28, 0.08, 0.20), tmat)
    # Slanted glass sneeze guard over dipping tubs
    b.box((0.65, FLOOR_Y + 1.24, -0.08), (1.62, 0.32, 0.04), m["glass_dark"])
    b.box((0.65, FLOOR_Y + 1.40, -0.22), (1.62, 0.04, 0.32), m["glass_dark"])
    for gx in (-0.16, 1.46):
        b.box((gx, FLOOR_Y + 1.18, -0.22), (0.04, 0.46, 0.34), m["stainless"])
    # Brass register & waffle-cone baker on east end of counter
    b.box((1.78, FLOOR_Y + 1.07, -0.32), (0.34, 0.26, 0.30), m["brass"])
    b.box((1.78, FLOOR_Y + 1.15, -0.16), (0.28, 0.12, 0.04), m["screen_teal"])
    b.box((1.88, FLOOR_Y + 1.01, -0.62), (0.24, 0.14, 0.24), m["stainless"])
    # Walk-up counter return wing along front-east interior (+Z, x = +1.35, z = +2.38)
    b.box((1.35, FLOOR_Y + 0.45, 2.38), (2.20, 0.90, 0.56), m["teal_trim"], solid=True)
    b.box((1.35, FLOOR_Y + 0.92, 2.38), (2.26, 0.05, 0.62), m["marble_top"], solid=True)

    # 5b. Rear stainless batch-freezer & milkshake prep bar (z = -2.42, x = -0.50..+1.15)
    b.box((0.25, FLOOR_Y + 0.44, -2.42), (1.80, 0.88, 0.64), m["stainless"], solid=True)
    b.box((0.25, FLOOR_Y + 0.90, -2.42), (1.84, 0.05, 0.68), m["marble_top"], solid=True)
    # Twin upright frozen-custard batch freezers
    for fx in (-0.28, 0.32):
        b.box((fx, FLOOR_Y + 1.32, -2.44), (0.48, 0.82, 0.54), m["stainless"])
        b.box((fx, FLOOR_Y + 1.38, -2.15), (0.32, 0.26, 0.05), m["iron_dark"])
        b.box((fx, FLOOR_Y + 1.48, -2.11), (0.045, 0.16, 0.045), m["teal_trim"])
    # Milkshake spindle & stacked waffle-cone sleeve stand
    b.box((0.88, FLOOR_Y + 1.15, -2.40), (0.24, 0.46, 0.22), m["teal_trim"])
    b.box((0.88, FLOOR_Y + 1.04, -2.30), (0.12, 0.20, 0.12), m["stainless"])
    for cx in (-1.35, -1.15):
        b.box((cx, FLOOR_Y + 1.12, -2.46), (0.12, 0.42, 0.12), m["cone_tan"])
    # Blank rear overhead menu board (sign_panel, 2.20 x 0.68 m)
    b.box((0.35, 2.48, -D / 2.0 + T + 0.04), (2.30, 0.78, 0.05), m["teal_trim"])
    b.box((0.35, 2.48, -D / 2.0 + T + 0.065), (2.20, 0.68, 0.036), m["sign_panel"])

    # 5c. West indoor trail-view banquette booths (2 grounded pedestal tables + 2 benches)
    for bz in (0.45, -1.25):
        # Upholstered teal bench against west wall
        b.box((-2.90, FLOOR_Y + 0.22, bz), (0.56, 0.44, 1.24), m["teal_trim"], solid=True)
        b.box((-3.12, FLOOR_Y + 0.66, bz), (0.12, 0.52, 1.24), m["teal_trim"], solid=True)
        # Marble pedestal table + two grounded iron stools facing it
        b.box((-2.15, FLOOR_Y + 0.37, bz), (0.12, 0.74, 0.12), m["iron_dark"])
        b.box((-2.15, FLOOR_Y + 0.03, bz), (0.44, 0.06, 0.44), m["iron_dark"])
        b.box((-2.15, FLOOR_Y + 0.76, bz), (0.72, 0.05, 1.08), m["marble_top"], solid=True)
        for sz in (bz - 0.28, bz + 0.28):
            b.box((-1.55, FLOOR_Y + 0.22, sz), (0.08, 0.44, 0.08), m["iron_dark"])
            b.box((-1.55, FLOOR_Y + 0.025, sz), (0.28, 0.05, 0.28), m["iron_dark"])
            b.box((-1.55, FLOOR_Y + 0.46, sz), (0.34, 0.05, 0.34), m["teal_trim"])

    # 5d. 2030 Silent Trail-Pager & Reservoir Sunset Display (inside front wall, x = -0.45)
    b.box((-0.45, 1.65, D / 2.0 - T - 0.04), (0.64, 0.84, 0.06), m["iron_dark"])
    b.box((-0.45, 1.67, D / 2.0 - T - 0.06), (0.54, 0.68, 0.036), m["screen_teal"])
    b.box((-0.45, 1.18, D / 2.0 - T - 0.06), (0.36, 0.06, 0.08), m["brass"])

    # Flush ceiling lamps seated cleanly to plaster ceiling (y = EAVE_Y - 0.16)
    for lx in (-1.55, 1.05):
        for lz in (-1.10, 1.15):
            b.box((lx, EAVE_Y - 0.19, lz), (0.28, 0.06, 0.28), m["lamp_glow"])

    # --- 6. Exterior Front Patio Props (+Z): Grounded Bistro Tables, Chairs & Trail Bike Rail ---
    for tx in (0.72, 2.62):
        tz = D / 2.0 + 1.02
        # Bistro table (iron cross base, center stem, marble top)
        b.box((tx, FLOOR_Y + 0.025, tz), (0.48, 0.05, 0.06), m["iron_dark"])
        b.box((tx, FLOOR_Y + 0.025, tz), (0.06, 0.05, 0.48), m["iron_dark"])
        b.box((tx, FLOOR_Y + 0.38, tz), (0.06, 0.72, 0.06), m["iron_dark"])
        b.box((tx, FLOOR_Y + 0.75, tz), (0.70, 0.05, 0.70), m["marble_top"], solid=True)
        # Pair of crisp 4-legged iron bistro chairs flanking each table
        for s in (-1, 1):
            cx = tx + s * 0.54
            for leg_x in (-0.14, 0.14):
                for leg_z in (-0.14, 0.14):
                    b.box((cx + leg_x, FLOOR_Y + 0.22, tz + leg_z), (0.04, 0.44, 0.04), m["iron_dark"])
            b.box((cx, FLOOR_Y + 0.45, tz), (0.38, 0.045, 0.38), m["teal_trim"])
            b.box((cx + s * 0.17, FLOOR_Y + 0.70, tz), (0.045, 0.46, 0.36), m["teal_trim"])

    # West trailside cyclist bike-hitch rack (2 grounded teal inverted-U hoops on base bar)
    b.box((-2.95, FLOOR_Y + 0.025, D / 2.0 + 0.96), (0.96, 0.05, 0.12), m["iron_dark"], solid=True)
    for rx in (-3.25, -2.65):
        for rz in (D / 2.0 + 0.72, D / 2.0 + 1.20):
            b.box((rx, FLOOR_Y + 0.41, rz), (0.045, 0.78, 0.045), m["teal_trim"])
        b.box((rx, FLOOR_Y + 0.80, D / 2.0 + 0.96), (0.045, 0.045, 0.52), m["teal_trim"])

    b.done("damhead_ice_cream: 7.0x6.0m (+1.6m patio) Upper Street frozen custard & ice cream parlor, "
           "step-free entry, walk-up hatch, striped awning, glass dipping case, batch freezers, booths, "
           "2030 silent trail-pager & patio bistro tables")


if __name__ == "__main__":
    build()
