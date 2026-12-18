"""Standing List Round 6: Tolvermill Rural Post Office & Parcel Vestibule (`mill_post_office`).

Design sheet: staging/gemini/design_mill_post_office.md
Compact 7.6 x 6.4 m (+ 1.3 m front limestone/concrete apron) 1938 New Deal red-brick &
Indiana-limestone Midwest rural post office for Tolvermill (+Z Main Street, -Z carrier lane):
  * Red-brick walls over a dressed limestone base plinth, dressed limestone entrance surround,
    blank limestone-framed fascia `sign_panel` (3.80 x 0.44 m), blank exterior notice board
    `sign_panel`, twin brass entry lanterns, hipped dark-slate roof with cream wooden cornice
    and a central white-trimmed wooden vent cupola.
  * Completely step-free flush terrazzo entry (y = 0.04 m) through an open 1.30 x 2.25 m front
    lobby door (+Z) and a 1.10 x 2.15 m rear mail-carrier loading door (-Z) under a rain hood.
  * Walkable interior: NW classic oak postal service counter with brass teller bars & digital
    scale, rear mail-sorting table & canvas hamper, west bronze PO box wall & standing oak
    writing desk, and east 2030 24-hour shift-worker PIN parcel locker bay with teal status bar.
  * Exterior front apron (+Z): grounded postal-blue steel mail drop collection box on east flank
    and an aluminum flagpole on a dressed limestone plinth with brass ball finial on west flank.

Run with:  python3 art/build.py mill_post_office
Writes mods/base/models/mill_post_office.glb and art/data/mill_post_office.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_red": "#8f4234",
    "limestone": "#cfc9b8",
    "roof_slate": "#3f464d",
    "trim_cream": "#ede7d8",
    "postal_navy": "#223b59",
    "mailbox_blue": "#27538a",
    "terrazzo_floor": "#d7d2c6",
    "plaster_in": "#e8e2d3",
    "oak_wood": "#8f6239",
    "canvas_tan": "#c9ba9a",
    "steel_locker": "#46586b",
    "steel_pole": "#b7bfc7",
    "brass": "#c69e3e",
    "iron_dark": "#2d3238",
    "glass_dark": "#304552",
    "lamp_glow": "#f7e8aa",
    "screen_teal": "#45b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "brass", "steel_pole", "mailbox_blue", "lamp_glow", "screen_teal")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("mill_post_office")
    b.first = m["brick_red"]

    W, D = 7.60, 6.40        # X: -3.80..+3.80, Z: -3.20..+3.20
    T = 0.28
    FLOOR_Y = 0.04
    EAVE_Y = 3.60
    RIDGE_Y = 4.95
    APRON_D = 1.30           # Z: +3.20..+4.50

    # --- 1. Foundation Skirt, Front Apron, Rear Carrier Pad & Flush Terrazzo Floor ---
    b.box((0.0, -0.225, APRON_D / 2.0), (W + 0.20, 0.45, D + APRON_D + 0.20), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + APRON_D / 2.0), (W + 0.16, FLOOR_Y, APRON_D + 0.08), m["limestone"], solid=True)
    b.box((-2.10, 0.018, -D / 2.0 - 0.55), (2.10, 0.036, 1.10), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["terrazzo_floor"], solid=True)
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W - 0.24, 0.16, D - 0.24), m["plaster_in"], solid=True)

    # --- 2. Outer Red-Brick Walls, Limestone Plinth, Windows & Open Flush Doors ---
    # Front wall (+Z, z = +3.06): central open door (0.0, 1.30 x 2.25) + twin tall front sash windows
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_red"],
           gaps=[(0.0, 1.30, FLOOR_Y, FLOOR_Y + 2.25),
                 (-2.35, 1.20, 0.90, 2.45),
                 (2.35, 1.20, 0.90, 2.45)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear carrier wall (-Z, z = -3.06): loading door (-2.10, 1.10 x 2.15) + sorting-room window (+1.35, 1.80 x 1.25)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_red"],
           gaps=[(-2.10, 1.10, FLOOR_Y, FLOOR_Y + 2.15),
                 (1.35, 1.80, 1.10, 2.35)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with side windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_red"],
               gaps=[(-0.35, 1.40, 1.00, 2.35)], thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed Indiana limestone base plinth band (clear of doorways)
    for sx in (-2.25, 2.25):
        b.box((sx, 0.30, D / 2.0 + 0.02), (3.18, 0.52, 0.05), m["limestone"])
    b.box((-3.24, 0.30, -D / 2.0 - 0.02), (1.18, 0.52, 0.05), m["limestone"])
    b.box((1.12, 0.30, -D / 2.0 - 0.02), (5.42, 0.52, 0.05), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), 0.30, 0.0), (0.05, 0.52, D + 0.08), m["limestone"])

    # Corner limestone quoins accent bands on front corners
    for side in (-1, 1):
        qx = side * (W / 2.0 + 0.015)
        for qy in (0.95, 1.65, 2.35, 3.05):
            b.box((qx, qy, D / 2.0 - 0.14), (0.06, 0.32, 0.32), m["limestone"])

    # --- 3. Classical Limestone Entry Surround, Blank Fascia Sign, Hipped Slate Roof & Cupola ---
    # Limestone front entrance pilasters & pedimented hood over the doorway (+Z, x = 0.0)
    for sx in (-0.82, 0.82):
        b.box((sx, 1.38, D / 2.0 + 0.06), (0.28, 2.68, 0.14), m["limestone"])
    b.box((0.0, 2.74, D / 2.0 + 0.14), (2.10, 0.18, 0.32), m["limestone"], solid=True)
    # Blank front fascia sign_panel (3.80 x 0.44 m) framed in limestone right under the front cornice
    b.box((0.0, 3.20, D / 2.0 + 0.03), (3.96, 0.54, 0.07), m["limestone"])
    b.box((0.0, 3.20, D / 2.0 + 0.065), (3.80, 0.44, 0.04), m["sign_panel"])
    # Twin brass wall lanterns flanking the front doorway (with wall brackets)
    for lx in (-1.08, 1.08):
        b.box((lx, 2.22, D / 2.0 + 0.08), (0.08, 0.08, 0.16), m["iron_dark"])
        b.box((lx, 2.22, D / 2.0 + 0.18), (0.16, 0.24, 0.16), m["brass"])
        b.box((lx, 2.22, D / 2.0 + 0.19), (0.11, 0.16, 0.11), m["lamp_glow"])
    # Blank hours & community notice board beside front door (x = +1.36)
    b.box((1.36, 1.56, D / 2.0 + 0.025), (0.64, 0.82, 0.05), m["postal_navy"])
    b.box((1.36, 1.56, D / 2.0 + 0.05), (0.54, 0.72, 0.036), m["sign_panel"])

    # Cream wooden frieze & overhanging box cornice around all four walls
    b.box((0.0, EAVE_Y + 0.06, 0.0), (W + 0.56, 0.14, D + 0.56), m["trim_cream"], solid=True)
    # Hipped dark-slate roof with ridge along X via Part.prism
    OV = 0.32
    eave_top = EAVE_Y + 0.12
    b.seen.prism((0.0, 0.0, eave_top, W + 2.0 * OV, D + 2.0 * OV),
                 (0.0, 0.0, RIDGE_Y, 2.30, 0.08), m["roof_slate"])
    b.solid.prism((0.0, 0.0, eave_top, W + 2.0 * OV, D + 2.0 * OV),
                  (0.0, 0.0, RIDGE_Y, 2.30, 0.08), b.first)
    # Ridge cap strip
    b.box((0.0, RIDGE_Y + 0.02, 0.0), (2.40, 0.08, 0.12), m["trim_cream"])

    # Classic Midwest New Deal white wooden vent cupola centered on ridge (y = 4.78..6.26)
    b.box((0.0, 5.02, 0.0), (1.06, 0.44, 1.06), m["trim_cream"], solid=True)
    b.box((0.0, 5.42, 0.0), (0.86, 0.42, 0.86), m["trim_cream"], solid=True)
    # Louvered dark vents on all four cupola sides
    b.box((0.0, 5.42, 0.44), (0.52, 0.28, 0.04), m["iron_dark"])
    b.box((0.0, 5.42, -0.44), (0.52, 0.28, 0.04), m["iron_dark"])
    b.box((0.44, 5.42, 0.0), (0.04, 0.28, 0.52), m["iron_dark"])
    b.box((-0.44, 5.42, 0.0), (0.04, 0.28, 0.52), m["iron_dark"])
    # Pyramidal slate cupola cap + brass ball finial
    b.seen.prism((0.0, 0.0, 5.64, 1.12, 1.12), (0.0, 0.0, 6.04, 0.06, 0.06), m["roof_slate"])
    b.box((0.0, 6.14, 0.0), (0.05, 0.20, 0.05), m["brass"])
    b.box((0.0, 6.26, 0.0), (0.12, 0.12, 0.12), m["brass"])

    # --- 4. Doors & Framed Multi-Pane Sash Windows ---
    # Front lobby door (+Z, x = 0.0): frame wraps wall thickness cleanly + pinned-open postal-navy door leaf
    b.box((0.0, FLOOR_Y + 2.27, D / 2.0 - T / 2.0), (1.40, 0.09, T + 0.06), m["trim_cream"])
    for dx in (-0.66, 0.66):
        b.box((dx, FLOOR_Y + 1.13, D / 2.0 - T / 2.0), (0.08, 2.26, T + 0.06), m["trim_cream"])
    b.box((-0.56, FLOOR_Y + 1.11, D / 2.0 - 0.76), (0.055, 2.20, 1.06), m["postal_navy"])
    b.box((-0.56, FLOOR_Y + 1.54, D / 2.0 - 0.76), (0.065, 1.02, 0.76), m["glass_dark"])
    b.box((-0.51, FLOOR_Y + 1.04, D / 2.0 - 1.16), (0.05, 0.26, 0.045), m["brass"])

    # Rear carrier loading door (-Z, x = -2.10) + rain canopy + flush lamp
    b.box((-2.10, FLOOR_Y + 2.19, -D / 2.0), (1.24, 0.09, T + 0.08), m["trim_cream"])
    for dx in (-0.58, 0.58):
        b.box((-2.10 + dx, FLOOR_Y + 1.08, -D / 2.0), (0.08, 2.16, T + 0.08), m["trim_cream"])
    b.box((-2.10, FLOOR_Y + 2.50, -D / 2.0 - 0.42), (1.60, 0.08, 0.84), m["iron_dark"], solid=True)
    b.box((-2.10, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["iron_dark"])
    b.box((-2.10, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def sash_window(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.04, pos), (w + 0.18, 0.10, T + 0.12), m["limestone"])
            b.box((center, y1 + 0.05, pos), (w + 0.22, 0.14, T + 0.12), m["limestone"])
            b.box((center, y1 + 0.07, pos + (0.05 if pos > 0 else -0.05)), (0.20, 0.20, T + 0.10), m["limestone"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["trim_cream"])
            b.box((center, yc, pos), (0.05, h - 0.04, 0.07), m["trim_cream"])
            b.box((center, yc + 0.04, pos), (w - 0.04, 0.05, 0.07), m["trim_cream"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.04, center), (T + 0.12, 0.10, w + 0.18), m["limestone"])
            b.box((pos, y1 + 0.05, center), (T + 0.12, 0.14, w + 0.22), m["limestone"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["trim_cream"])
            b.box((pos, yc, center), (0.07, h - 0.04, 0.05), m["trim_cream"])
            b.box((pos, yc + 0.04, center), (0.07, 0.05, w - 0.04), m["trim_cream"])

    sash_window("x", D / 2.0 - T / 2.0, -2.35, 1.20, 0.90, 2.45)
    sash_window("x", D / 2.0 - T / 2.0, 2.35, 1.20, 0.90, 2.45)
    sash_window("x", -D / 2.0 + T / 2.0, 1.35, 1.80, 1.10, 2.35)
    sash_window("z", -W / 2.0 + T / 2.0, -0.35, 1.40, 1.00, 2.35)
    sash_window("z", W / 2.0 - T / 2.0, -0.35, 1.40, 1.00, 2.35)

    # --- 5. Walkable Interior: Oak Service Counter, PO Boxes, Sorting Room & 2030 Parcel Lockers ---
    # 5a. NW oak postal counter with limestone top & brass teller grille (x = -2.45..+0.45, z = -0.65)
    b.box((-1.00, FLOOR_Y + 0.46, -0.65), (2.90, 0.92, 0.72), m["oak_wood"], solid=True)
    b.box((-1.00, FLOOR_Y + 0.95, -0.60), (2.98, 0.06, 0.84), m["limestone"], solid=True)
    # Brass-framed service screen above counter with central pass-through opening
    for gx in (-2.38, -1.55, -0.45, 0.38):
        b.box((gx, FLOOR_Y + 1.54, -0.65), (0.06, 1.12, 0.06), m["oak_wood"])
    b.box((-1.00, FLOOR_Y + 2.12, -0.65), (2.90, 0.09, 0.09), m["oak_wood"])
    for bx in (-2.18, -1.96, -1.74, -0.22, 0.0, 0.22):
        b.box((bx, FLOOR_Y + 1.54, -0.65), (0.036, 1.08, 0.036), m["brass"])
    # Digital postage scale & stamp tray on counter
    b.box((-1.00, FLOOR_Y + 1.03, -0.58), (0.34, 0.10, 0.30), m["steel_locker"])
    b.box((-1.00, FLOOR_Y + 1.12, -0.46), (0.24, 0.08, 0.05), m["screen_teal"])
    # Blank rear postal notice & rate board behind counter
    b.box((0.95, 2.28, -D / 2.0 + T + 0.04), (1.80, 0.72, 0.05), m["oak_wood"])
    b.box((0.95, 2.28, -D / 2.0 + T + 0.065), (1.70, 0.62, 0.036), m["sign_panel"])

    # 5b. Rear carrier sorting table & wheeled canvas mail hamper (z = -2.35)
    b.box((1.25, FLOOR_Y + 0.44, -2.42), (2.10, 0.88, 0.76), m["oak_wood"], solid=True)
    b.box((1.25, FLOOR_Y + 1.24, -2.62), (2.06, 0.72, 0.32), m["oak_wood"])
    for sx in (0.40, 0.82, 1.24, 1.66, 2.08):
        b.box((sx, FLOOR_Y + 1.24, -2.56), (0.04, 0.68, 0.28), m["oak_wood"])
    # Canvas rolling mail hamper on west carrier lane
    b.box((-0.65, FLOOR_Y + 0.42, -2.20), (0.76, 0.72, 0.62), m["canvas_tan"], solid=True)
    b.box((-0.65, FLOOR_Y + 0.04, -2.20), (0.78, 0.08, 0.64), m["iron_dark"])

    # 5c. West bronze PO box wall (x = -3.30, z = +1.45) + freestanding oak writing desk
    b.box((-3.30, FLOOR_Y + 1.05, 1.45), (0.44, 2.10, 1.90), m["oak_wood"], solid=True)
    b.box((-3.07, FLOOR_Y + 1.15, 1.45), (0.04, 1.32, 1.64), m["brass"])
    for pz in (0.85, 1.25, 1.65, 2.05):
        b.box((-3.04, FLOOR_Y + 1.15, pz), (0.04, 1.32, 0.036), m["iron_dark"])
    for py in (0.80, 1.15, 1.50):
        b.box((-3.04, FLOOR_Y + py, 1.45), (0.04, 0.036, 1.64), m["iron_dark"])
    # Freestanding oak customer writing desk (x = -1.65, z = +1.45)
    for lx in (-1.92, -1.38):
        for lz in (0.98, 1.92):
            b.box((lx, FLOOR_Y + 0.50, lz), (0.06, 1.00, 0.06), m["oak_wood"])
    b.box((-1.65, FLOOR_Y + 1.02, 1.45), (0.64, 0.06, 1.10), m["oak_wood"], solid=True)
    b.box((-1.65, FLOOR_Y + 1.18, 1.45), (0.14, 0.26, 0.96), m["oak_wood"])

    # 5d. East 2030 24-Hour Shift-Worker PIN Parcel Locker Bay (x = +3.18, z = +1.20)
    b.box((3.20, FLOOR_Y + 1.02, 1.20), (0.60, 2.04, 2.30), m["steel_locker"], solid=True)
    b.box((2.88, FLOOR_Y + 1.92, 1.20), (0.05, 0.14, 2.24), m["postal_navy"])
    b.box((2.87, FLOOR_Y + 1.84, 1.20), (0.04, 0.045, 2.16), m["screen_teal"])
    # Locker compartment door seams & central badge/PIN kiosk screen
    for lz in (0.35, 0.85, 1.55, 2.05):
        b.box((2.89, FLOOR_Y + 0.92, lz), (0.04, 1.68, 0.036), m["iron_dark"])
    for ly in (0.55, 1.05, 1.48):
        b.box((2.89, FLOOR_Y + ly, 1.20), (0.04, 0.036, 2.22), m["iron_dark"])
    b.box((2.88, FLOOR_Y + 1.28, 1.20), (0.05, 0.42, 0.34), m["iron_dark"])
    b.box((2.86, FLOOR_Y + 1.32, 1.20), (0.036, 0.24, 0.26), m["screen_teal"])

    # Flush interior ceiling lamps seated cleanly to plaster ceiling (y = EAVE_Y - 0.16)
    for lx in (-1.65, 1.65):
        for lz in (-1.10, 1.20):
            b.box((lx, EAVE_Y - 0.19, lz), (0.32, 0.06, 0.32), m["lamp_glow"])

    # --- 6. Exterior Front Apron Props (+Z): Blue Mail Drop Box & Flagpole on Plinth ---
    # Grounded postal-blue steel mail collection box (east apron, x = +2.85, z = +3.95)
    mx, mz = 2.85, D / 2.0 + 0.78
    for lx in (-0.22, 0.22):
        for lz in (-0.22, 0.22):
            b.box((mx + lx, FLOOR_Y + 0.14, mz + lz), (0.06, 0.28, 0.06), m["postal_navy"])
    b.box((mx, FLOOR_Y + 0.72, mz), (0.58, 0.90, 0.58), m["mailbox_blue"], solid=True)
    b.box((mx, FLOOR_Y + 1.22, mz), (0.62, 0.14, 0.62), m["mailbox_blue"], solid=True)
    b.box((mx, FLOOR_Y + 1.04, mz + 0.31), (0.44, 0.18, 0.08), m["postal_navy"])
    b.box((mx, FLOOR_Y + 0.84, mz + 0.30), (0.34, 0.18, 0.036), m["sign_panel"])

    # Aluminum flagpole on dressed limestone plinth (west apron, x = -3.15, z = +4.02)
    fx, fz = -3.15, D / 2.0 + 0.82
    b.box((fx, FLOOR_Y + 0.26, fz), (0.54, 0.52, 0.54), m["limestone"], solid=True)
    b.box((fx, FLOOR_Y + 0.55, fz), (0.60, 0.08, 0.60), m["limestone"])
    b.box((fx, FLOOR_Y + 2.55, fz), (0.085, 3.96, 0.085), m["steel_pole"], solid=True)
    b.box((fx, FLOOR_Y + 4.58, fz), (0.15, 0.15, 0.15), m["brass"])
    # Plain muted postal-navy & cream municipal pennant (no real national/brand emblems)
    b.box((fx + 0.44, FLOOR_Y + 4.16, fz), (0.82, 0.46, 0.04), m["postal_navy"])
    b.box((fx + 0.44, FLOOR_Y + 4.16, fz), (0.82, 0.12, 0.045), m["trim_cream"])

    b.done("mill_post_office: 7.6x6.4m (+1.3m apron) 1938 brick & limestone rural post office with cupola, "
           "step-free entry, blank fascia & notice signs, oak teller counter, PO boxes, 2030 24-hour "
           "shift-worker PIN parcel lockers, blue mail drop box & flagpole")


if __name__ == "__main__":
    build()
