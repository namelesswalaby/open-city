"""Standing List Round 3: Tolvermill Valley Walk-In Clinic (`mill_clinic`).

Design sheet: staging/gemini/design_mill_clinic.md
11.0 x 10.0 m single-storey buff-brick and pale-sage clapboard rural walk-in clinic (+Z front,
-Z rear supply/ambulance apron):
  * Warm buff-brick wainscot (y = 0.00..1.15 m), pale-sage clapboard siding above (1.15..3.40 m),
    white fascia trim, hipped charcoal-shingle roof (5.25 m ridge) with rear rooftop HVAC unit,
    and a 5.4 x 2.4 m covered front drop-off canopy on three grounded white columns & brick piers.
  * Completely zero-step flush entry (y = 0.04 m vinyl floor) through an open 1.50 x 2.30 m front
    glazed aluminium door (+Z) and a flush 1.20 x 2.20 m rear supply/ambulance door (-Z).
  * Walkable interior: front-east waiting room with 6 grounded teal-vinyl clinical chairs, birch
    pamphlet table, and 2030 automated blood-pressure cuff kiosk; central L-shaped oak-and-laminate
    reception desk with lowered wheelchair wing; north-west open exam bay with teal padded exam
    table, stainless sink counter & wall eye chart (`sign_panel`); north-east lab/blood-draw alcove
    with phlebotomy chair & upright vaccine refrigerator.
  * Exterior props: front canopy blank `sign_panel` fascia, front-west clinic-hours post
    (`sign_panel`), and grounded waiting bench beneath the front triple window.

Run with Blender (exports mods/base/models/mill_clinic.glb and art/data/mill_clinic.json).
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
    "buff_brick": "#bda07c",
    "brick_cap": "#d9d2c4",
    "sage_siding": "#b7c4b5",
    "white_trim": "#f2efe7",
    "shingle_roof": "#42474e",
    "teal_accent": "#2c6b74",
    "teal_vinyl": "#367b82",
    "alum_frame": "#aeb6bd",
    "stainless": "#b4bcc4",
    "vinyl_floor": "#d6cfc2",
    "concrete": "#aba69c",
    "oak_desk": "#8c6b46",
    "birch_wood": "#ccb38d",
    "glass_dark": "#334854",
    "kiosk_cyan": "#88d4e6",
    "cabinet_white": "#eae7df",
    "dark_metal": "#353a40",
    "lamp_glow": "#f6f2dc",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("alum_frame", "stainless", "glass_dark", "kiosk_cyan", "lamp_glow", "teal_vinyl")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("mill_clinic")
    b.first = m["sage_siding"]

    W, D = 11.00, 10.00     # X: -5.50..+5.50, Z: -5.00..+5.00
    T = 0.28
    FLOOR_Y = 0.04
    WAIN_Y = 1.15           # buff-brick wainscot height
    EAVE_Y = 3.40
    RIDGE_Y = 5.25

    # --- 1. Footing Skirt, Zero-Step Concrete Aprons & Clinical Vinyl Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["concrete"], solid=True)
    # Front drop-off & sidewalk apron (+Z, z = +5.00..+7.60) + rear supply apron (-Z)
    b.box((0.0, 0.016, D / 2.0 + 1.30), (W + 0.24, 0.04, 2.60), m["concrete"], solid=True)
    b.box((2.80, 0.016, -D / 2.0 - 0.85), (3.00, 0.04, 1.70), m["concrete"], solid=True)
    # Interior seamless clinical vinyl floor (y = 0.00..0.04 m)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.08, FLOOR_Y, D - 0.08), m["vinyl_floor"], solid=True)

    # --- 2. Outer Walls (Buff Brick Wainscot 0.04..1.15 + Sage Clapboard 1.15..3.40) ---
    # South front wall (+Z, z = +4.86): open 1.50 x 2.30 m door at x = -1.50 + triple waiting window at x = +2.60
    s_gaps = [(-1.50, 1.50, FLOOR_Y, FLOOR_Y + 2.30), (2.60, 2.80, 1.15, 2.65)]
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, WAIN_Y, m["buff_brick"],
           gaps=[(-1.50, 1.50, FLOOR_Y, WAIN_Y)], thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["sage_siding"],
           gaps=s_gaps, thick=T, bottom=WAIN_Y, solid=True)

    # North rear wall (-Z, z = -4.86): open 1.20 x 2.20 m supply door at x = +2.80 + rear lab window at x = -2.20
    n_gaps = [(2.80, 1.20, FLOOR_Y, FLOOR_Y + 2.20), (-2.20, 1.80, 1.15, 2.55)]
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, WAIN_Y, m["buff_brick"],
           gaps=[(2.80, 1.20, FLOOR_Y, WAIN_Y)], thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["sage_siding"],
           gaps=n_gaps, thick=T, bottom=WAIN_Y, solid=True)

    # West (-X) & East (+X) side walls: two windows each (z = -2.0, +2.0; 1.40 x 1.40 m)
    ew_gaps = [(-2.00, 1.40, 1.15, 2.55), (2.00, 1.40, 1.15, 2.55)]
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, WAIN_Y, m["buff_brick"],
               thick=T, bottom=FLOOR_Y, solid=True)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["sage_siding"],
               gaps=ew_gaps, thick=T, bottom=WAIN_Y, solid=True)

    # Continuous stone water-table cap atop brick wainscot (broken cleanly at both doorways!)
    b.box((-3.88, WAIN_Y + 0.02, D / 2.0 + 0.02), (3.26, 0.07, 0.08), m["brick_cap"])
    b.box((2.38, WAIN_Y + 0.02, D / 2.0 + 0.02), (6.26, 0.07, 0.08), m["brick_cap"])
    b.box((-1.65, WAIN_Y + 0.02, -D / 2.0 - 0.02), (7.70, 0.07, 0.08), m["brick_cap"])
    b.box((4.45, WAIN_Y + 0.02, -D / 2.0 - 0.02), (2.10, 0.07, 0.08), m["brick_cap"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), WAIN_Y + 0.02, 0.0), (0.08, 0.07, D + 0.06), m["brick_cap"])
    # White corner trim boards & fascia cornice
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (W / 2.0 + 0.01), (WAIN_Y + EAVE_Y) / 2.0, sz * (D / 2.0 + 0.01)),
                  (0.14, EAVE_Y - WAIN_Y, 0.14), m["white_trim"])
    b.box((0.0, EAVE_Y - 0.08, 0.0), (W + 0.14, 0.18, D + 0.14), m["white_trim"])

    # Window glazing & aluminium mullions
    def add_win(along, at, mid, width, sill=1.15, head=2.55, panes=2):
        h = head - sill
        cy = (sill + head) / 2.0
        sign = 1 if at > 0 else -1
        if along == "x":
            b.box((mid, cy, at), (width - 0.04, h - 0.04, 0.06), m["glass_dark"], solid=True)
            b.box((mid, head + 0.04, at + sign * 0.12), (width + 0.16, 0.09, 0.12), m["white_trim"])
            for i in range(1, panes):
                mx = mid - width / 2.0 + width * i / panes
                b.box((mx, cy, at + sign * 0.04), (0.045, h, 0.05), m["alum_frame"])
        else:
            b.box((at, cy, mid), (0.06, h - 0.04, width - 0.04), m["glass_dark"], solid=True)
            b.box((at + sign * 0.12, head + 0.04, mid), (0.12, 0.09, width + 0.16), m["white_trim"])
            for i in range(1, panes):
                mz = mid - width / 2.0 + width * i / panes
                b.box((at + sign * 0.04, cy, mz), (0.05, h, 0.045), m["alum_frame"])

    add_win("x", D / 2.0 - T / 2.0, 2.60, 2.80, 1.15, 2.65, panes=3)
    add_win("x", -D / 2.0 + T / 2.0, -2.20, 1.80, 1.15, 2.55, panes=2)
    for side in (-1, 1):
        for wz in (-2.00, 2.00):
            add_win("z", side * (W / 2.0 - T / 2.0), wz, 1.40, 1.15, 2.55, panes=2)

    # --- 3. Front Drop-Off Canopy (+Z), Open Doors & Exterior Signs ---
    # Front aluminium storefront entry frame & swung-in open glazed door (x = -1.50, 1.50 x 2.30 m)
    for dx in (-0.78, 0.78):
        b.box((-1.50 + dx, 1.20, D / 2.0 + 0.02), (0.07, 2.32, 0.12), m["alum_frame"])
    b.box((-1.50, 2.38, D / 2.0 + 0.02), (1.64, 0.08, 0.12), m["alum_frame"])
    b.box((-2.20, FLOOR_Y + 1.12, D / 2.0 - 0.86), (0.06, 2.22, 1.12), m["alum_frame"])
    b.box((-2.20, FLOOR_Y + 1.32, D / 2.0 - 0.86), (0.08, 1.40, 0.86), m["glass_dark"])

    # Deep 2.40 m covered drop-off canopy spanning x = -4.20..+1.20, z = +5.00..+7.40 (y = 3.15..3.52 m)
    CX, CW, CD = -1.50, 5.40, 2.40
    CZ_OUT = D / 2.0 + CD
    b.box((CX, 3.24, D / 2.0 + CD / 2.0), (CW, 0.20, CD), m["white_trim"], solid=True)
    # Shallow hipped canopy roof cap merging cleanly into main roof eave
    b.seen.prism((CX, -(D / 2.0 + CD / 2.0), 3.34, CW + 0.24, CD + 0.20),
                 (CX, -(D / 2.0 + 0.20), 4.08, CW - 1.20, 0.30), m["shingle_roof"])
    # Two grounded white square columns on buff-brick pier plinths framing the wide drop-off opening
    for px in (-4.00, 1.00):
        b.box((px, 0.56, CZ_OUT - 0.22), (0.42, 1.12, 0.42), m["buff_brick"], solid=True)
        b.box((px, 1.15, CZ_OUT - 0.22), (0.48, 0.07, 0.48), m["brick_cap"])
        b.box((px, 2.18, CZ_OUT - 0.22), (0.20, 2.00, 0.20), m["white_trim"], solid=True)
    # Teal accent fascia band neatly framing the blank clinic `sign_panel` on all four sides
    b.box((CX, 3.26, CZ_OUT + 0.03), (CW + 0.08, 0.54, 0.06), m["teal_accent"])
    b.box((CX, 3.26, CZ_OUT + 0.08), (4.50, 0.40, 0.05), m["sign_panel"])

    # Rear supply/ambulance door (-Z, x = +2.80) + rain hood
    for dx in (-0.64, 0.64):
        b.box((2.80 + dx, 1.14, -D / 2.0 - 0.02), (0.08, 2.22, 0.10), m["alum_frame"])
    b.box((2.80, 2.42, -D / 2.0 - 0.42), (1.76, 0.12, 0.84), m["teal_accent"], solid=True)
    b.box((3.34, FLOOR_Y + 1.08, -D / 2.0 + 0.78), (0.06, 2.12, 1.04), m["alum_frame"])

    # Exterior front-west clinic-hours post (`sign_panel`, x = -4.75, z = +6.65)
    for px in (-5.06, -4.44):
        b.box((px, 0.96, 6.65), (0.07, 1.92, 0.07), m["teal_accent"], solid=True)
    b.box((-4.75, 1.48, 6.65), (0.74, 0.88, 0.10), m["teal_accent"], solid=True)
    b.box((-4.75, 1.48, 6.72), (0.64, 0.78, 0.04), m["sign_panel"])
    # Grounded steel-and-oak drop-off waiting bench beneath front triple window (x = +2.60, z = +5.55)
    b.box((2.60, 0.46, D / 2.0 + 0.55), (1.70, 0.07, 0.44), m["oak_desk"], solid=True)
    b.box((2.60, 0.78, D / 2.0 + 0.37), (1.70, 0.28, 0.06), m["oak_desk"])
    for lx in (1.92, 3.28):
        b.box((lx, 0.23, D / 2.0 + 0.55), (0.08, 0.42, 0.40), m["dark_metal"], solid=True)

    # --- 4. Hipped Charcoal-Shingle Roof & Rear Rooftop HVAC Unit ---
    b.box((0.0, EAVE_Y - 0.06, 0.0), (W - 0.18, 0.12, D - 0.18), m["white_trim"], solid=True)
    b.seen.prism((0.0, 0.0, EAVE_Y, W + 0.74, D + 0.74),
                 (0.0, 0.0, RIDGE_Y, 2.60, 1.20), m["shingle_roof"])
    b.solid.prism((0.0, 0.0, EAVE_Y, W + 0.74, D + 0.74),
                  (0.0, 0.0, RIDGE_Y, 2.60, 1.20), b.first)
    # Compact metal rooftop HVAC unit on rear slope (-Z, seated cleanly into roof)
    b.box((-1.80, 4.42, -2.10), (1.20, 0.76, 1.00), m["alum_frame"])
    b.box((-1.80, 4.46, -2.62), (0.86, 0.48, 0.05), m["dark_metal"])

    # --- 5. Walkable Interior: Waiting Room, Reception, Exam Bay & Lab Alcove ---
    # 5a. Front-East Waiting Room (x = +0.40..+5.10, z = +1.00..+4.60): 6 teal chairs + coffee table + BP kiosk
    for cx in (1.40, 2.40, 3.40):
        # Row against front window facing north (-Z)
        b.box((cx, FLOOR_Y + 0.44, 4.18), (0.56, 0.07, 0.50), m["teal_vinyl"], solid=True)
        b.box((cx, FLOOR_Y + 0.74, 4.40), (0.56, 0.54, 0.07), m["teal_vinyl"], solid=True)
        for lx in (-0.22, 0.22):
            for lz in (-0.20, 0.20):
                b.box((cx + lx, FLOOR_Y + 0.21, 4.18 + lz), (0.045, 0.42, 0.045), m["dark_metal"])
    for cz in (1.40, 2.40, 3.40):
        # Row along east wall facing west (-X)
        b.box((4.78, FLOOR_Y + 0.44, cz), (0.50, 0.07, 0.56), m["teal_vinyl"], solid=True)
        b.box((5.00, FLOOR_Y + 0.74, cz), (0.07, 0.54, 0.56), m["teal_vinyl"], solid=True)
        for lx in (-0.20, 0.20):
            for lz in (-0.22, 0.22):
                b.box((4.78 + lx, FLOOR_Y + 0.21, cz + lz), (0.045, 0.42, 0.045), m["dark_metal"])
    # Birch waiting-room coffee table with pamphlet stack
    b.box((2.40, FLOOR_Y + 0.42, 2.65), (1.10, 0.06, 0.64), m["birch_wood"], solid=True)
    for lx in (-0.46, 0.46):
        for lz in (-0.24, 0.24):
            b.box((2.40 + lx, FLOOR_Y + 0.20, 2.65 + lz), (0.05, 0.40, 0.05), m["birch_wood"])
    # 2030 Automated Blood-Pressure Cuff Kiosk (x = +4.45, z = +0.15, east side)
    b.box((4.55, FLOOR_Y + 0.68, 0.15), (0.78, 1.36, 0.72), m["cabinet_white"], solid=True)
    b.box((4.14, FLOOR_Y + 1.04, 0.15), (0.06, 0.36, 0.48), m["kiosk_cyan"])  # glowing readout screen
    b.box((3.90, FLOOR_Y + 0.44, 0.15), (0.48, 0.08, 0.48), m["teal_vinyl"], solid=True)  # attached seat
    b.box((3.90, FLOOR_Y + 0.22, 0.15), (0.14, 0.40, 0.14), m["dark_metal"])

    # 5b. Central-West L-Shaped Oak Reception & Check-In Counter (x = -4.90..-0.90, z = +0.50..+1.90)
    b.box((-2.90, FLOOR_Y + 0.52, 1.25), (3.40, 1.04, 0.68), m["oak_desk"], solid=True)
    b.box((-2.90, FLOOR_Y + 1.06, 1.25), (3.48, 0.06, 0.76), m["cabinet_white"])
    # Lowered wheelchair check-in desk wing on east end of counter (y = 0.78 m)
    b.box((-0.78, FLOOR_Y + 0.38, 1.25), (0.86, 0.76, 0.68), m["oak_desk"], solid=True)
    b.box((-0.78, FLOOR_Y + 0.78, 1.25), (0.90, 0.05, 0.74), m["cabinet_white"])
    b.box((-3.20, FLOOR_Y + 1.24, 1.20), (0.44, 0.34, 0.08), m["dark_metal"])  # reception monitor

    # Half-height clinical partition dividing NW exam bay from NE lab alcove (z = -4.72..-0.70, x = +0.10)
    b.box((0.10, FLOOR_Y + 1.35, -2.70), (0.16, 2.70, 4.00), m["white_trim"], solid=True)

    # 5c. North-West Open Exam & Treatment Bay (x = -5.10..-0.10, z = -4.70..-0.70)
    # Padded teal medical examination table on white steel base (x = -3.20, z = -2.75)
    b.box((-3.20, FLOOR_Y + 0.36, -2.75), (1.30, 0.72, 0.64), m["cabinet_white"], solid=True)
    b.box((-3.20, FLOOR_Y + 0.78, -2.75), (1.84, 0.14, 0.74), m["teal_vinyl"], solid=True)
    b.box((-3.95, FLOOR_Y + 0.90, -2.75), (0.46, 0.12, 0.68), m["cabinet_white"])  # exam paper pillow
    # Rolling doctor's stool grounded beside table
    b.seen.disc(bl((-2.40, FLOOR_Y + 0.54, -1.75)), 0.18, 0.08, m["teal_vinyl"], axis="z", sides=8)
    b.box((-2.40, FLOOR_Y + 0.26, -1.75), (0.08, 0.50, 0.08), m["stainless"])
    b.seen.disc(bl((-2.40, FLOOR_Y + 0.05, -1.75)), 0.22, 0.06, m["dark_metal"], axis="z", sides=6)
    # Stainless exam sink counter along north wall (-Z) & eye chart (`sign_panel`) on partition wall
    b.box((-2.60, FLOOR_Y + 0.44, -4.38), (2.20, 0.88, 0.66), m["cabinet_white"], solid=True)
    b.box((-2.60, FLOOR_Y + 0.90, -4.38), (2.26, 0.06, 0.70), m["stainless"])
    b.box((-0.02, 1.72, -2.75), (0.04, 0.74, 0.48), m["sign_panel"])   # wall eye chart

    # 5d. North-East Lab & Blood-Draw Alcove (x = +0.20..+5.10, z = -4.70..-0.70, clear to rear door x = +2.80!)
    # Phlebotomy blood-draw armchair on east side (x = +4.40, z = -2.40)
    b.box((4.40, FLOOR_Y + 0.44, -2.40), (0.68, 0.10, 0.66), m["teal_vinyl"], solid=True)
    b.box((4.68, FLOOR_Y + 0.82, -2.40), (0.12, 0.74, 0.66), m["teal_vinyl"], solid=True)
    b.box((4.40, FLOOR_Y + 0.22, -2.40), (0.58, 0.38, 0.58), m["dark_metal"], solid=True)
    b.box((4.32, FLOOR_Y + 0.70, -2.02), (0.48, 0.06, 0.16), m["birch_wood"])   # blood-draw armrest
    # Upright white vaccine & sample refrigerator against partition wall (x = +0.62, z = -4.25)
    b.box((0.62, FLOOR_Y + 0.96, -4.25), (0.82, 1.92, 0.76), m["cabinet_white"], solid=True)
    b.box((0.62, FLOOR_Y + 1.16, -3.85), (0.64, 1.18, 0.04), m["glass_dark"])
    # Four ceiling clinical LED light panels
    for lx in (-2.60, 2.40):
        for lz in (-2.40, 2.40):
            b.box((lx, EAVE_Y - 0.14, lz), (1.20, 0.06, 0.60), m["lamp_glow"])

    notes = (
        "Tolvermill Valley Walk-In Clinic (`mill_clinic`, 11.0 x 10.0 m + 5.4 x 2.4 m covered front "
        "drop-off canopy, +Z front): buff-brick wainscot, pale-sage clapboard siding, white trim, "
        "hipped charcoal-shingle roof (5.25 m ridge) with rear HVAC unit, zero-step 1.50 x 2.30 m "
        "open front glazed door and flush 1.20 x 2.20 m rear supply/ambulance door. Walkable interior "
        "holds a front-east waiting room (6 grounded teal clinical chairs, birch pamphlet table, 2030 "
        "automated blood-pressure kiosk), L-shaped oak reception desk with wheelchair wing, NW open "
        "exam bay (teal exam table, stool, stainless sink counter, eye chart `sign_panel`), and NE "
        "blood-draw alcove & vaccine refrigerator. Exterior carries front canopy fascia `sign_panel`, "
        "front-west hours post (`sign_panel`), and grounded waiting bench."
    )
    record = oc.export("mill_clinic", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT mill_clinic:", rec["size_m"], "tris:", rec.get("triangles"))
