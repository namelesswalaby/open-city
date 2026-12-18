"""Standing List Round 4: Stanehollow Stone Schoolhouse & Branch Library (`stanehollow_schoolhouse`).

Design sheet: staging/gemini/design_stanehollow_schoolhouse.md
8.5 x 7.5 m 1894 coursed-stone one-room rural schoolhouse & county branch library (+Z lane front,
-Z rear yard):
  * Coursed stone walls with dressed limestone corner quoins, plinth, steep Welsh-slate gable roof
    (6.05 m ridge) with stone gable verge coping, and a front-ridge open timber-and-copper school
    bell turret (6.95 m finial) holding a hanging bronze school bell.
  * Completely step-free flush entry (y = 0.04 m worn oak floor) through open 1.30 x 2.25 m
    painted-burgundy front door under a bracketed slate rain hood and 1.10 x 2.15 m rear door.
  * Walkable interior: north-wall framed green slate blackboard & oak librarian's circulation desk
    with brass lamp, east oak bookstacks filled with colourful book rows, and west oak reading
    table with 4 chairs & two 2030 public computer terminals facing the west daylight windows.
  * Exterior props: carved front gable limestone header tablet (`sign_panel`), navy steel outdoor
    book-return drop box on the front flagstone apron, and grounded oak bench beneath front-west window.

Run with Blender (exports mods/base/models/stanehollow_schoolhouse.glb and art/data/stanehollow_schoolhouse.json).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "art", "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone_wall": "#968f80",
    "limestone": "#d1cab9",
    "limestone_dk": "#aeaa9c",
    "slate_roof": "#3d434a",
    "copper_cap": "#547d6d",
    "bronze_bell": "#8c7246",
    "burgundy_door": "#6b2e32",
    "oak_floor": "#9c794e",
    "oak_dark": "#63462c",
    "oak_desk": "#825f3c",
    "chalk_green": "#2e4a3d",
    "plaster_in": "#e3ddcc",
    "cast_iron": "#2e3338",
    "book_drop_navy": "#26415c",
    "glass_dark": "#334752",
    "screen_glow": "#8cd4e4",
    "brass": "#bd9845",
    "book_red": "#9c3832",
    "book_blue": "#365a7d",
    "book_ochre": "#c29238",
    "book_green": "#3a664a",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "screen_glow", "brass", "bronze_bell", "copper_cap")
    m = {k: oc.mat(k, v, rough=0.36 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("stanehollow_schoolhouse")
    b.first = m["stone_wall"]

    W, D = 8.50, 7.50       # X: -4.25..+4.25, Z: -3.75..+3.75
    T = 0.36
    FLOOR_Y = 0.04
    EAVE_Y = 3.70
    RIDGE_Y = 6.05

    # --- 1. Footing Skirt, Exterior Aprons & Worn Oak Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["limestone_dk"], solid=True)
    b.box((0.0, 0.016, D / 2.0 + 0.65), (W + 0.24, 0.04, 1.30), m["limestone_dk"], solid=True)
    b.box((2.20, 0.016, -D / 2.0 - 0.50), (2.20, 0.04, 1.00), m["limestone_dk"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["oak_floor"], solid=True)

    # --- 2. Coursed Stone Outer Walls & Tall Schoolhouse Windows ---
    # South front wall (+Z, z = +3.57): center door (1.30 x 2.25) flanked by two tall windows (x = +-2.55)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["stone_wall"],
           gaps=[(0.0, 1.30, FLOOR_Y, FLOOR_Y + 2.25),
                 (-2.55, 1.20, 1.05, 2.85),
                 (2.55, 1.20, 1.05, 2.85)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # North rear wall (-Z, z = -3.57): open rear door at x = +2.20 (1.10 x 2.15)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["stone_wall"],
           gaps=[(2.20, 1.10, FLOOR_Y, FLOOR_Y + 2.15)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West & East side walls: two tall windows each (z = -1.55, +1.55; 1.20 x 1.80 m)
    side_gaps = [(-1.55, 1.20, 1.05, 2.85), (1.55, 1.20, 1.05, 2.85)]
    for side in (-1, 1):
        b.wall("z", side * (W / 2.0 - T / 2.0), -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["stone_wall"],
               gaps=side_gaps, thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed limestone plinth bands (broken at both doorways) & corner quoins
    for x0, x1 in ((-W / 2.0, -0.68), (0.68, W / 2.0)):
        b.box(((x0 + x1) / 2.0, 0.36, D / 2.0 + 0.02), (x1 - x0, 0.68, 0.05), m["limestone"])
    for x0, x1 in ((-W / 2.0, 1.62), (2.78, W / 2.0)):
        b.box(((x0 + x1) / 2.0, 0.36, -D / 2.0 - 0.02), (x1 - x0, 0.68, 0.05), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), 0.36, 0.0), (0.05, 0.68, D + 0.04), m["limestone"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k in range(5):
                qy = 0.92 + k * 0.52
                qw = 0.44 if k % 2 == 0 else 0.32
                qd = 0.32 if k % 2 == 0 else 0.44
                b.box((sx * (W / 2.0 - qw / 2.0 + 0.03), qy, sz * (D / 2.0 - qd / 2.0 + 0.03)),
                      (qw, 0.36, qd), m["limestone"])

    # Window glazing, limestone sills/lintels & iron mullions
    for wx in (-2.55, 2.55):
        b.box((wx, 1.95, D / 2.0 - T / 2.0), (1.16, 1.76, 0.06), m["glass_dark"], solid=True)
        b.box((wx, 1.00, D / 2.0 + 0.04), (1.44, 0.12, 0.20), m["limestone"])
        b.box((wx, 2.93, D / 2.0 + 0.02), (1.46, 0.18, 0.18), m["limestone"])
        b.box((wx, 1.95, D / 2.0 - T / 2.0 + 0.04), (0.045, 1.76, 0.05), m["cast_iron"])
        for ry in (1.65, 2.25):
            b.box((wx, ry, D / 2.0 - T / 2.0 + 0.04), (1.16, 0.045, 0.05), m["cast_iron"])
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        for wz in (-1.55, 1.55):
            b.box((wx, 1.95, wz), (0.06, 1.76, 1.16), m["glass_dark"], solid=True)
            b.box((wx + side * 0.14, 1.00, wz), (0.22, 0.12, 1.44), m["limestone"])
            b.box((wx + side * 0.10, 2.93, wz), (0.18, 0.18, 1.46), m["limestone"])
            b.box((wx + side * 0.04, 1.95, wz), (0.05, 1.76, 0.045), m["cast_iron"])
            for ry in (1.65, 2.25):
                b.box((wx + side * 0.04, ry, wz), (0.05, 0.045, 1.16), m["cast_iron"])

    # --- 3. Front & Rear Doors, Bracketed Rain Hood, Signs & Exterior Props ---
    # Front doorway (+Z, x = 0.0): limestone jambs, bracketed pitched slate rain hood, swung-in burgundy door
    for dx in (-0.70, 0.70):
        b.box((dx, 1.18, D / 2.0 + 0.02), (0.12, 2.28, 0.14), m["limestone"])
    b.box((0.0, 2.40, D / 2.0 + 0.03), (1.66, 0.22, 0.16), m["limestone"])
    b.box((-0.60, FLOOR_Y + 1.10, D / 2.0 - 0.80), (0.06, 2.18, 1.14), m["burgundy_door"])
    # Bracketed slate rain hood over front doorway (z = +3.75..+4.65)
    b.gable((0.0, 2.52, D / 2.0 + 0.45), (2.10, 0.96), 0.46, m["slate_roof"], ridge="z",
            ends=m["oak_dark"], solid=True)
    for bx in (-0.90, 0.90):
        b.beam((bx, 2.00, D / 2.0 + 0.06), (bx, 2.50, D / 2.0 + 0.76), 0.10, 0.12, m["oak_dark"])
    # Carved limestone schoolhouse date/name tablet (`sign_panel`) proud on front main gable
    b.box((0.0, 3.65, D / 2.0 + 0.46), (2.36, 0.44, 0.08), m["limestone"])
    b.box((0.0, 3.65, D / 2.0 + 0.51), (2.18, 0.32, 0.04), m["sign_panel"])
    # Rear yard door surround & swung-in burgundy door (-Z, x = +2.20)
    for dx in (-0.59, 0.59):
        b.box((2.20 + dx, 1.12, -D / 2.0 - 0.02), (0.10, 2.18, 0.12), m["limestone"])
    b.box((2.20, 2.28, -D / 2.0 - 0.02), (1.36, 0.18, 0.14), m["limestone"])
    b.box((2.70, FLOOR_Y + 1.06, -D / 2.0 + 0.76), (0.06, 2.08, 0.96), m["burgundy_door"])

    # Navy steel outdoor book-return drop box on front-east apron (x = +1.42, z = +4.25)
    b.box((1.42, 0.58, D / 2.0 + 0.50), (0.62, 1.12, 0.56), m["book_drop_navy"], solid=True)
    b.beam((1.42, 1.20, D / 2.0 + 0.22), (1.42, 1.12, D / 2.0 + 0.80), 0.66, 0.06, m["book_drop_navy"])
    b.box((1.42, 0.96, D / 2.0 + 0.79), (0.44, 0.10, 0.06), m["brass"])
    # Grounded oak reading bench beneath front-west window (x = -2.55, z = +4.28)
    b.box((-2.55, 0.46, D / 2.0 + 0.52), (1.46, 0.07, 0.44), m["oak_dark"], solid=True)
    b.box((-2.55, 0.78, D / 2.0 + 0.34), (1.46, 0.28, 0.06), m["oak_dark"])
    for lx in (-3.12, -1.98):
        b.box((lx, 0.23, D / 2.0 + 0.52), (0.08, 0.42, 0.40), m["cast_iron"], solid=True)

    # --- 4. Steep Welsh-Slate Gable Roof & Front-Ridge Open School Bell Turret ---
    b.box((0.0, EAVE_Y - 0.06, 0.0), (W - 0.20, 0.12, D - 0.20), m["plaster_in"], solid=True)
    b.gable((0.0, EAVE_Y, 0.0), (W + 0.80, D + 0.86), RIDGE_Y - EAVE_Y, m["slate_roof"], ridge="z",
            ends=m["stone_wall"], solid=True)
    for gz in (-D / 2.0 - 0.44, D / 2.0 + 0.44):
        for side in (-1, 1):
            b.beam((0.0, RIDGE_Y + 0.04, gz), (side * (W / 2.0 + 0.42), EAVE_Y - 0.02, gz),
                   0.13, 0.11, m["limestone"])
    # Square open timber-and-copper schoolhouse bell turret rising cleanly near front ridge (z = +2.10)
    BTZ = 2.10
    b.box((0.0, 5.82, BTZ), (1.04, 0.68, 1.04), m["oak_dark"])
    for bx in (-0.42, 0.42):
        for bz in (-0.42, 0.42):
            b.box((bx, 6.42, BTZ + bz), (0.12, 0.62, 0.12), m["oak_dark"])
    b.seen.prism((0.0, -BTZ, 6.72, 1.18, 1.18), (0.0, -BTZ, 7.22, 0.08, 0.08), m["copper_cap"])
    b.box((0.0, 7.34, BTZ), (0.05, 0.26, 0.05), m["brass"])
    b.seen.lathe((0.0, -BTZ), [(6.22, 0.22), (6.32, 0.16), (6.52, 0.12), (6.64, 0.0)],
                 10, m["bronze_bell"])

    # --- 5. Walkable Interior: Blackboard, Circulation Desk, Bookstacks & Study Table ---
    # Original framed green slate blackboard on north interior wall (x = -1.25, z = -3.34)
    b.box((-1.25, 1.72, -D / 2.0 + T + 0.04), (3.40, 1.24, 0.06), m["oak_dark"])
    b.box((-1.25, 1.72, -D / 2.0 + T + 0.08), (3.20, 1.04, 0.04), m["chalk_green"])
    # Librarian's oak circulation desk in front of blackboard (x = -1.25, z = -2.20)
    b.box((-1.25, FLOOR_Y + 0.44, -2.20), (2.20, 0.88, 0.72), m["oak_desk"], solid=True)
    b.box((-1.25, FLOOR_Y + 0.90, -2.20), (2.28, 0.06, 0.78), m["oak_dark"])
    b.seen.disc(bl((-2.00, FLOOR_Y + 1.08, -2.28)), 0.10, 0.32, m["brass"], axis="z", sides=8)

    # Two stocked east oak bookcases (x = +3.52, z = -1.30 and +1.50; clear of windows & aisle!)
    book_mats = [m["book_red"], m["book_blue"], m["book_ochre"], m["book_green"]]
    for bz in (-1.35, 1.45):
        b.box((3.52, FLOOR_Y + 0.92, bz), (0.56, 1.84, 2.00), m["oak_dark"], solid=True)
        for s_idx, sy in enumerate((0.40, 0.82, 1.24, 1.62)):
            b.box((3.22, FLOOR_Y + sy, bz), (0.14, 0.26, 1.78), book_mats[s_idx % 4])

    # West oak library reading table (x = -2.65, z = +0.40) + 4 chairs + 2 public computer terminals
    b.box((-2.65, FLOOR_Y + 0.74, 0.40), (1.16, 0.07, 2.50), m["oak_desk"], solid=True)
    for lx in (-0.48, 0.48):
        for lz in (-1.10, 1.10):
            b.box((-2.65 + lx, FLOOR_Y + 0.36, 0.40 + lz), (0.07, 0.72, 0.07), m["oak_dark"], solid=True)
    for cz in (-0.25, 1.05):
        # Two glowing 2030 public library computer terminals facing east toward seated readers
        b.box((-3.00, FLOOR_Y + 0.96, cz), (0.10, 0.38, 0.52), m["cast_iron"])
        b.box((-2.94, FLOOR_Y + 0.98, cz), (0.04, 0.28, 0.44), m["screen_glow"])
        # Grounded wooden chairs on east side of study table
        b.box((-1.82, FLOOR_Y + 0.44, cz), (0.44, 0.06, 0.44), m["oak_dark"], solid=True)
        b.box((-1.62, FLOOR_Y + 0.68, cz), (0.06, 0.44, 0.44), m["oak_dark"])
        for cpx in (-0.17, 0.17):
            for cpz in (-0.17, 0.17):
                b.box((-1.82 + cpx, FLOOR_Y + 0.21, cz + cpz), (0.045, 0.42, 0.045), m["oak_dark"])

    notes = (
        "Stanehollow Stone Schoolhouse & County Branch Library (`stanehollow_schoolhouse`, "
        "8.5 x 7.5 m, +Z lane front): 1894 coursed-stone one-room schoolhouse with dressed limestone "
        "quoins, plinth, tall mullioned windows, steep Welsh-slate gable roof (6.05 m ridge), and "
        "open front-ridge timber-and-copper bell turret (7.34 m finial) holding a bronze school bell. "
        "Step-free open 1.30 x 2.25 m burgundy front door under bracketed slate rain hood and "
        "1.10 x 2.15 m rear door. Walkable interior holds north green-slate blackboard, oak "
        "circulation desk, stocked east oak bookstacks, and west oak reading table with 4 chairs & "
        "two public terminals. Exterior features carved limestone header `sign_panel`, navy steel "
        "book-return drop box, and grounded oak reading bench."
    )
    record = oc.export("stanehollow_schoolhouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT stanehollow_schoolhouse:", rec["size_m"], "tris:", rec.get("triangles"))
