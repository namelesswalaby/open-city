"""Standing List Round 7: Damhead Civic Public Library (`damhead_library`).

Design sheet: staging/gemini/design_damhead_library.md
Compact 9.4 x 7.4 m (+ 1.5 m flush limestone front terrace) Midwest brick-and-Indiana-limestone
civic library branch for Damhead's civic campus (+Z greenway/campus front, -Z book-van lane):
  * Warm heritage-brick walls over dressed Indiana limestone base plinth, projecting limestone
    entrance portico with blank frieze `sign_panel` (4.20 x 0.48 m) & twin bronze sconces,
    hipped dark-slate roof crowned by a glazed daylight clerestory monitor along the ridge.
  * Completely step-free flush terrazzo & oak entry (y = 0.04 m): wide open 1.50 x 2.30 m front
    civic door (+Z, x = 0.0) and 1.10 x 2.15 m rear book-van receiving door (-Z, x = -2.85).
  * Walkable interior: NW oak circulation desk with limestone top & banker's lamp, two tall
    east double-sided oak book stacks filled with cloth-bound books, west sunlit oak reading
    table with four chairs & emerald banker's lamps, and central 2030 silent self-check &
    drowned-valley archive touch table.
  * Front terrace props (+Z): east 24-hour forest-green & bronze book return drop box, west
    limestone-and-cedar reading bench, and blank civic events notice board `sign_panel`.

Run with:  python3 art/build.py damhead_library
Writes mods/base/models/damhead_library.glb and art/data/damhead_library.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_warm": "#9b5a44",
    "limestone": "#d6d0bf",
    "roof_slate": "#3d444b",
    "bronze_dark": "#3b352e",
    "terrazzo_floor": "#dcd6c8",
    "oak_floor": "#9a744a",
    "plaster_in": "#ece6d8",
    "oak_wood": "#8f653b",
    "book_navy": "#263f5c",
    "book_burgundy": "#782c32",
    "book_green": "#2b5941",
    "book_ochre": "#c29236",
    "banker_green": "#21704b",
    "dropbox_green": "#244e43",
    "brass": "#c7a042",
    "glass_dark": "#314854",
    "lamp_glow": "#f7e9ad",
    "screen_teal": "#45b8a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "brass", "banker_green", "lamp_glow", "screen_teal", "dropbox_green")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("damhead_library")
    b.first = m["brick_warm"]

    W, D = 9.40, 7.40        # X: -4.70..+4.70, Z: -3.70..+3.70
    T = 0.30
    FLOOR_Y = 0.04
    EAVE_Y = 3.95
    RIDGE_Y = 5.30
    TERRACE_D = 1.50         # Z: +3.70..+5.20

    # --- 1. Foundation Skirt, Limestone Front Terrace, Rear Pad & Flush Interior Floor ---
    b.box((0.0, -0.225, TERRACE_D / 2.0), (W + 0.24, 0.45, D + TERRACE_D + 0.24), m["bronze_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + TERRACE_D / 2.0), (W + 0.20, FLOOR_Y, TERRACE_D + 0.08), m["limestone"], solid=True)
    b.box((-2.85, 0.018, -D / 2.0 - 0.55), (2.10, 0.036, 1.10), m["limestone"], solid=True)
    # Interior terrazzo lobby & warm oak reading floor
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.14, FLOOR_Y, D - 0.14), m["terrazzo_floor"], solid=True)
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W - 0.28, 0.16, D - 0.28), m["plaster_in"], solid=True)

    # --- 2. Outer Brick Walls, Limestone Base Plinth, Windows & Open Flush Doors ---
    # Front wall (+Z, z = +3.55): central civic door (0.0, 1.50 x 2.30) + twin tall front reading windows (±3.00)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_warm"],
           gaps=[(0.0, 1.50, FLOOR_Y, FLOOR_Y + 2.30),
                 (-3.00, 2.00, 0.78, 2.83),
                 (3.00, 2.00, 0.78, 2.83)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Rear wall (-Z, z = -3.55): book-van door (-2.85, 1.10 x 2.15) + rear stack window (+1.85, 2.20 x 1.50)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["brick_warm"],
           gaps=[(-2.85, 1.10, FLOOR_Y, FLOOR_Y + 2.15),
                 (1.85, 2.20, 1.25, 2.75)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with wide reading-room windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["brick_warm"],
               gaps=[(0.0, 2.40, 0.85, 2.80)], thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed Indiana limestone base plinth & corner quoins
    for sx in (-2.74, 2.74):
        b.box((sx, 0.36, D / 2.0 + 0.025), (3.96, 0.64, 0.06), m["limestone"])
    b.box((-4.07, 0.36, -D / 2.0 - 0.025), (1.30, 0.64, 0.06), m["limestone"])
    b.box((1.22, 0.36, -D / 2.0 - 0.025), (6.98, 0.64, 0.06), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.025), 0.36, 0.0), (0.06, 0.64, D + 0.10), m["limestone"])
        # Tall vertical corner limestone pilasters
        for cz in (-D / 2.0 + 0.18, D / 2.0 - 0.18):
            b.box((side * (W / 2.0 + 0.02), EAVE_Y / 2.0 + 0.04, cz), (0.08, EAVE_Y - 0.08, 0.36), m["limestone"])

    # --- 3. Projecting Limestone Portico, Blank Frieze Sign, Hipped Slate Roof & Clerestory Monitor ---
    # Projecting classical limestone entrance frame (+Z, x = -1.65..+1.65)
    for sx in (-1.05, 1.05):
        b.box((sx, 1.58, D / 2.0 + 0.12), (0.34, 3.08, 0.26), m["limestone"], solid=True)
    b.box((0.0, 3.16, D / 2.0 + 0.22), (2.75, 0.24, 0.48), m["limestone"], solid=True)
    # Blank limestone-framed frieze sign_panel (4.20 x 0.48 m) across upper front wall + twin bronze sconces
    b.box((0.0, 3.56, D / 2.0 + 0.04), (4.38, 0.58, 0.08), m["limestone"])
    b.box((0.0, 3.56, D / 2.0 + 0.075), (4.20, 0.48, 0.04), m["sign_panel"])
    for lx in (-1.38, 1.38):
        b.box((lx, 2.38, D / 2.0 + 0.08), (0.08, 0.08, 0.16), m["bronze_dark"])
        b.box((lx, 2.38, D / 2.0 + 0.18), (0.16, 0.28, 0.16), m["bronze_dark"])
        b.box((lx, 2.38, D / 2.0 + 0.20), (0.10, 0.18, 0.10), m["lamp_glow"])
    # Blank glass-front civic lecture & hours notice board beside portico (x = +1.52)
    b.box((1.52, 1.62, D / 2.0 + 0.03), (0.76, 0.94, 0.06), m["bronze_dark"])
    b.box((1.52, 1.62, D / 2.0 + 0.06), (0.66, 0.84, 0.036), m["sign_panel"])

    # Continuous limestone eaves cornice + hipped dark-slate roof via Part.prism
    b.box((0.0, EAVE_Y + 0.08, 0.0), (W + 0.64, 0.18, D + 0.64), m["limestone"], solid=True)
    OV = 0.36
    eave_top = EAVE_Y + 0.16
    b.seen.prism((0.0, 0.0, eave_top, W + 2.0 * OV, D + 2.0 * OV),
                 (0.0, 0.0, RIDGE_Y, 3.80, 0.90), m["roof_slate"])
    b.solid.prism((0.0, 0.0, eave_top, W + 2.0 * OV, D + 2.0 * OV),
                  (0.0, 0.0, RIDGE_Y, 3.80, 0.90), b.first)

    # Raised glazed daylight clerestory monitor along the ridge (y = 5.20..6.22)
    b.box((0.0, 5.56, 0.0), (3.90, 0.72, 1.44), m["limestone"], solid=True)
    for s in (-1, 1):
        b.box((0.0, 5.62, s * 0.72), (3.40, 0.44, 0.05), m["glass_dark"])
        for mx in (-1.15, 0.0, 1.15):
            b.box((mx, 5.62, s * 0.73), (0.06, 0.46, 0.06), m["bronze_dark"])
    b.box((0.0, 5.98, 0.0), (4.24, 0.10, 1.76), m["bronze_dark"], solid=True)
    b.seen.prism((0.0, 0.0, 6.02, 4.24, 1.76), (0.0, 0.0, 6.46, 3.20, 0.08), m["roof_slate"])

    # --- 4. Doors & Tall Architectural Multi-Pane Reading Windows ---
    # Front bronze-framed civic entry (+Z, x = 0.0) wrapping wall cleanly + pinned-open glazed door leaf
    b.box((0.0, FLOOR_Y + 2.32, D / 2.0 - T / 2.0), (1.62, 0.09, T + 0.06), m["bronze_dark"])
    for dx in (-0.76, 0.76):
        b.box((dx, FLOOR_Y + 1.15, D / 2.0 - T / 2.0), (0.08, 2.30, T + 0.06), m["bronze_dark"])
    b.box((-0.66, FLOOR_Y + 1.13, D / 2.0 - 0.84), (0.055, 2.24, 1.12), m["bronze_dark"])
    b.box((-0.66, FLOOR_Y + 1.38, D / 2.0 - 0.84), (0.065, 1.48, 0.82), m["glass_dark"])
    b.box((-0.61, FLOOR_Y + 1.06, D / 2.0 - 1.24), (0.05, 0.30, 0.045), m["brass"])

    # Rear book-van receiving door (-Z, x = -2.85) + bronze canopy + flush lamp
    b.box((-2.85, FLOOR_Y + 2.17, -D / 2.0 + T / 2.0), (1.22, 0.09, T + 0.06), m["bronze_dark"])
    for dx in (-0.56, 0.56):
        b.box((-2.85 + dx, FLOOR_Y + 1.08, -D / 2.0 + T / 2.0), (0.08, 2.16, T + 0.06), m["bronze_dark"])
    b.box((-2.85, FLOOR_Y + 2.50, -D / 2.0 - 0.42), (1.60, 0.08, 0.84), m["bronze_dark"], solid=True)
    b.box((-2.85, FLOOR_Y + 2.38, -D / 2.0 - 0.08), (0.18, 0.12, 0.10), m["bronze_dark"])
    b.box((-2.85, FLOOR_Y + 2.35, -D / 2.0 - 0.10), (0.12, 0.06, 0.08), m["lamp_glow"])

    def tall_win(axis, pos, center, w, y0, y1):
        yc = 0.5 * (y0 + y1)
        h = y1 - y0
        if axis == "x":
            b.box((center, yc, pos), (w - 0.06, h - 0.06, 0.05), m["glass_dark"])
            b.box((center, y0 - 0.05, pos), (w + 0.22, 0.11, T + 0.12), m["limestone"])
            b.box((center, y1 + 0.06, pos), (w + 0.24, 0.14, T + 0.12), m["limestone"])
            for s in (-1, 1):
                b.box((center + s * (w / 2.0 + 0.03), yc, pos), (0.07, h + 0.04, T + 0.06), m["bronze_dark"])
            for mx in (-w / 6.0, w / 6.0):
                b.box((center + mx, yc, pos), (0.05, h - 0.04, 0.07), m["bronze_dark"])
            b.box((center, y0 + h * 0.66, pos), (w - 0.04, 0.05, 0.07), m["bronze_dark"])
        else:
            b.box((pos, yc, center), (0.05, h - 0.06, w - 0.06), m["glass_dark"])
            b.box((pos, y0 - 0.05, center), (T + 0.12, 0.11, w + 0.22), m["limestone"])
            b.box((pos, y1 + 0.06, center), (T + 0.12, 0.14, w + 0.24), m["limestone"])
            for s in (-1, 1):
                b.box((pos, yc, center + s * (w / 2.0 + 0.03)), (T + 0.06, h + 0.04, 0.07), m["bronze_dark"])
            for mz in (-w / 6.0, w / 6.0):
                b.box((pos, yc, center + mz), (0.07, h - 0.04, 0.05), m["bronze_dark"])
            b.box((pos, y0 + h * 0.66, center), (0.07, 0.05, w - 0.04), m["bronze_dark"])

    tall_win("x", D / 2.0 - T / 2.0, -3.00, 2.00, 0.78, 2.83)
    tall_win("x", D / 2.0 - T / 2.0, 3.00, 2.00, 0.78, 2.83)
    tall_win("x", -D / 2.0 + T / 2.0, 1.85, 2.20, 1.25, 2.75)
    tall_win("z", -W / 2.0 + T / 2.0, 0.0, 2.40, 0.85, 2.80)
    tall_win("z", W / 2.0 - T / 2.0, 0.0, 2.40, 0.85, 2.80)

    # --- 5. Walkable Interior: Circulation Desk, Oak Book Stacks, Reading Table & 2030 Archive Table ---
    # 5a. NW oak circulation & reference desk (x = -1.95, z = -1.75)
    b.box((-1.95, FLOOR_Y + 0.46, -1.75), (2.70, 0.92, 0.78), m["oak_wood"], solid=True)
    b.box((-1.95, FLOOR_Y + 0.95, -1.75), (2.78, 0.06, 0.86), m["limestone"], solid=True)
    b.box((-2.55, FLOOR_Y + 1.12, -1.72), (0.36, 0.30, 0.22), m["bronze_dark"])
    b.box((-1.35, FLOOR_Y + 1.09, -1.72), (0.24, 0.24, 0.16), m["banker_green"])
    # Wheeled wooden book-return cart behind circulation desk
    b.box((-0.95, FLOOR_Y + 0.44, -2.65), (0.84, 0.78, 0.46), m["oak_wood"], solid=True)

    # 5b. East double-sided oak book stacks (2 tall rows at x = +1.75 and +3.45, z = -0.35)
    book_mats = [m["book_navy"], m["book_burgundy"], m["book_green"], m["book_ochre"]]
    for ri, rx in enumerate((1.75, 3.45)):
        b.box((rx, FLOOR_Y + 0.92, -0.35), (0.64, 1.84, 3.10), m["oak_wood"], solid=True)
        for si, sy in enumerate((0.40, 0.86, 1.32, 1.72)):
            bmat = book_mats[(ri + si) % 4]
            bmat2 = book_mats[(ri + si + 2) % 4]
            for sside in (-0.25, 0.25):
                b.box((rx + sside, FLOOR_Y + sy, -1.10), (0.18, 0.28, 1.32), bmat)
                b.box((rx + sside, FLOOR_Y + sy, 0.42), (0.18, 0.28, 1.32), bmat2)

    # 5c. West sunlit oak reading table with twin emerald banker's lamps & 4 chairs (x = -2.65, z = +1.35)
    tx, tz = -2.65, 1.35
    for lx in (-0.95, 0.95):
        for lz in (-0.42, 0.42):
            b.box((tx + lx, FLOOR_Y + 0.38, tz + lz), (0.08, 0.76, 0.08), m["oak_wood"])
    b.box((tx, FLOOR_Y + 0.78, tz), (2.20, 0.06, 1.04), m["oak_wood"], solid=True)
    for bx in (-0.52, 0.52):
        b.box((tx + bx, FLOOR_Y + 0.92, tz), (0.06, 0.24, 0.06), m["brass"])
        b.box((tx + bx, FLOOR_Y + 1.04, tz), (0.24, 0.12, 0.16), m["banker_green"])
    for cx in (-3.15, -2.15):
        for s in (-1, 1):
            cz = tz + s * 0.72
            b.box((cx, FLOOR_Y + 0.22, cz), (0.38, 0.44, 0.38), m["oak_wood"])
            b.box((cx, FLOOR_Y + 0.64, cz + s * 0.17), (0.38, 0.44, 0.05), m["oak_wood"])

    # 5d. 2030 Silent Self-Check & Drowned-Valley Interactive Map Table (x = +0.10, z = +1.35)
    b.box((0.10, FLOOR_Y + 0.42, 1.35), (0.56, 0.84, 0.44), m["bronze_dark"], solid=True)
    b.box((0.10, FLOOR_Y + 0.86, 1.35), (1.36, 0.08, 0.92), m["bronze_dark"], solid=True)
    b.box((0.10, FLOOR_Y + 0.91, 1.35), (1.18, 0.036, 0.76), m["screen_teal"])

    # Flush interior ceiling lamps seated cleanly to plaster ceiling (y = EAVE_Y - 0.16)
    for lx in (-2.45, 0.0, 2.45):
        for lz in (-1.45, 1.45):
            b.box((lx, EAVE_Y - 0.19, lz), (0.34, 0.06, 0.34), m["lamp_glow"])

    # --- 6. Exterior Front Terrace Props (+Z): 24-Hour Book Return Drop Box & Reading Bench ---
    # East 24-hour forest-green & bronze book return drop box (x = +3.55, z = +4.55)
    dx0, dz0 = 3.55, D / 2.0 + 0.85
    b.box((dx0, FLOOR_Y + 0.05, dz0), (0.76, 0.10, 0.76), m["bronze_dark"])
    b.box((dx0, FLOOR_Y + 0.62, dz0), (0.72, 1.06, 0.72), m["dropbox_green"], solid=True)
    b.box((dx0, FLOOR_Y + 1.20, dz0), (0.78, 0.12, 0.78), m["bronze_dark"], solid=True)
    b.box((dx0, FLOOR_Y + 0.98, dz0 + 0.38), (0.48, 0.16, 0.10), m["brass"])
    b.box((dx0, FLOOR_Y + 0.70, dz0 + 0.37), (0.42, 0.22, 0.036), m["sign_panel"])

    # West grounded limestone-and-oak terrace reading bench (x = -3.15, z = +4.55)
    bx0, bz0 = -3.15, D / 2.0 + 0.85
    for lx in (-0.62, 0.62):
        b.box((bx0 + lx, FLOOR_Y + 0.22, bz0), (0.20, 0.44, 0.46), m["limestone"], solid=True)
        b.box((bx0 + lx, FLOOR_Y + 0.62, bz0 - 0.20), (0.05, 0.44, 0.05), m["bronze_dark"])
    b.box((bx0, FLOOR_Y + 0.46, bz0), (1.56, 0.06, 0.48), m["oak_wood"], solid=True)
    b.box((bx0, FLOOR_Y + 0.78, bz0 - 0.18), (1.56, 0.26, 0.05), m["oak_wood"])

    b.done("damhead_library: 9.4x7.4m (+1.5m terrace) brick & Indiana limestone civic library with projecting "
           "portico, blank frieze & events signs, hipped slate roof & daylight clerestory monitor, step-free "
           "entry, circulation desk, stocked oak book stacks, reading table, 2030 drowned-valley archive "
           "table, book-return drop box & bench")


if __name__ == "__main__":
    build()
