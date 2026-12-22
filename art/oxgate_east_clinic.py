"""Oxgate east side: Station Street East outpatient clinic (`oxgate_east_clinic`).

Fits within the 30 x 24 m clinic plot (built footprint 27.2 x 20.4 m including the west covered
ambulance bay and front patient drop-off canopy). Game axes (x east, y up, z south), front +Z on
Station Street East, west -X ambulance drive-through bay, zero at ground floor middle.

Features:
  * Asymmetric front (+Z): off-centre step-free patient canopy at x = +2.6 m over a 1.70 x 2.40 m
    open entrance doorway, bronze-framed donor plaque beside the door, brick planter bed with
    shrubs on the west front, sun-shaded waiting-room window bank, and a projecting east wing
    with frosted exam windows and a geometric medical cross relief.
  * Covered side ambulance bay (-X, x = -14.4 .. -9.0 m): 3.75 m clear-height steel canopy on
    outer columns with yellow bollards, asphalt pull-through pad, red emergency beacon light, and
    wide 2.10 x 2.42 m open double trauma doors leading straight into the triage corridor.
  * Walkable interior (y = 0.00 .. 4.30 m): sunny waiting room with seating rows, reception desk,
    stretcher-width triage corridor, three open walk-in exam rooms with padded tables and sink
    counters, rear 1.25 x 2.30 m staff door, and fenced medical gas tank pad behind (-Z).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_east_clinic"
COLOURS = {
    "brick": ("#c9bc9f", 0.86),
    "brick_base": ("#92856d", 0.90),
    "fascia_blue": ("#2e546e", 0.50),
    "steel": ("#5c666e", 0.45),
    "steel_dark": ("#2d3338", 0.54),
    "bronze": ("#6b533b", 0.48),
    "glass": ("#7ea2ad", 0.20),
    "glass_frosted": ("#9cb5bc", 0.42),
    "floor_clinic": ("#cad2d1", 0.58),
    "plaster": ("#eceae2", 0.88),
    "counter_wood": ("#8f6b47", 0.68),
    "exam_teal": ("#2e7d78", 0.55),
    "chair_blue": ("#386282", 0.65),
    "cross_red": ("#b8352f", 0.55),
    "cross_white": ("#efede6", 0.60),
    "oxygen_white": ("#e5e8ea", 0.42),
    "shrub": ("#4b733b", 0.85),
    "hazard": ("#d6a52e", 0.58),
    "concrete": ("#9a978f", 0.92),
    "asphalt": ("#494a4d", 0.92),
    "roof": ("#4b5054", 0.92),
    "lamp": ("#f5e8bc", 0.25),
    "sign_panel": ("#f2ede0", 0.48),
}

X0, X1 = -9.00, 12.60        # 21.60 m main building (+ 5.40 m west ambulance bay = 27.00 m <= 30 m)
Z0, Z1 = -8.00, 7.60         # 15.60 m main core (+ 0.90 m east wing step + canopy & rear pad = 20.4 m <= 24 m)
EZ1 = 8.50                   # east exam wing steps forward 0.90 m on +Z (x = +6.40 .. +12.60 m)
T = 0.30
ROOF_Y = 4.30
PAR_Y = 4.95
EAST_PAR = 5.45


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- 1. Ground Floor Slabs, L-Stepped Footing, Front Walk & West Ambulance Drive ---
    b.box(((-9.00 + 6.40) / 2.0, -0.80, (Z0 + Z1) / 2.0), (15.40, 1.60, Z1 - Z0), m["brick_base"], solid=True)
    b.box(((6.40 + X1) / 2.0, -0.80, (Z0 + EZ1) / 2.0), (6.20, 1.60, EZ1 - Z0), m["brick_base"], solid=True)
    b.box(((-9.00 + 6.40) / 2.0, 0.02, (Z0 + Z1) / 2.0), (15.30, 0.04, Z1 - Z0 - 0.10), m["floor_clinic"], solid=True)
    b.box(((6.40 + X1) / 2.0, 0.02, (Z0 + EZ1) / 2.0), (6.10, 0.04, EZ1 - Z0 - 0.10), m["floor_clinic"], solid=True)

    # Front sidewalk apron (+Z), rear service pad (-Z), and west ambulance asphalt lane (-X)
    b.box((1.80, -0.36, Z1 + 1.35), (21.80, 0.72, 2.70), m["concrete"], solid=True)
    b.box((2.00, -0.36, Z0 - 1.15), (16.50, 0.72, 2.30), m["concrete"], solid=True)
    b.box((-11.75, -0.36, -0.80), (5.50, 0.72, 13.60), m["asphalt"], solid=True)

    # --- 2. Asymmetric Front (+Z): Waiting-Room Windows, Patient Canopy, Donor Plaque & East Wing ---
    fz = Z1 - T / 2.0
    front_main_gaps = [
        (-4.20, 6.20, 0.85, 3.15),    # wide waiting-room ribbon window
        (2.40, 1.70, 0.00, 2.42),     # step-free 1.70 x 2.42 m main patient entrance!
    ]
    b.wall("x", fz, X0, 6.40, PAR_Y, m["brick"], gaps=front_main_gaps, thick=T)
    b.box((-4.20, 2.00, fz), (6.16, 2.28, 0.06), m["glass"])
    b.hit((-4.20, 2.00, fz), (6.20, 2.30, 0.12))
    for mx in (-6.25, -4.20, -2.15):
        b.box((mx, 2.00, Z1 + 0.04), (0.08, 2.32, 0.10), m["steel_dark"])
    # Horizontal aluminum sun-louver brow over waiting-room window
    b.box((-4.20, 3.24, Z1 + 0.35), (6.50, 0.14, 0.72), m["fascia_blue"])

    # Brick planter bed with green shrubs beneath the waiting-room window
    b.box((-4.20, 0.28, Z1 + 0.45), (6.30, 0.56, 0.86), m["brick_base"], solid=True)
    b.box((-4.20, 0.68, Z1 + 0.45), (5.90, 0.34, 0.66), m["shrub"])

    # Off-Centre Patient Entrance Canopy (x = +0.20 .. +5.40 m, z = +7.60 .. +10.20 m)
    b.box((2.60, 3.46, Z1 + 1.32), (5.00, 0.38, 2.68), m["fascia_blue"], solid=True)
    b.box((2.60, 3.46, Z1 + 2.70), (4.10, 0.28, 0.06), m["sign_panel"])
    b.box((0.40, 1.70, Z1 + 2.42), (0.24, 3.40, 0.24), m["steel_dark"], solid=True)
    b.box((4.80, 1.70, Z1 + 2.42), (0.24, 3.40, 0.24), m["steel_dark"], solid=True)
    b.box((2.60, 3.25, Z1 + 1.30), (1.40, 0.05, 0.90), m["lamp"])
    # Sliding glass clinic doors parked open + prominent corporate donor plaque beside the door!
    for sx in (-1.20, 1.20):
        b.box((2.40 + sx, 1.21, Z1 + 0.04), (0.76, 2.40, 0.07), m["steel_dark"])
    b.box((4.15, 1.48, Z1 + 0.05), (0.86, 0.62, 0.06), m["bronze"])
    b.box((4.15, 1.48, Z1 + 0.08), (0.74, 0.50, 0.04), m["sign_panel"])

    # Projecting East Exam Wing (+Z at EZ1 = +8.50 m, x = +6.40 .. +12.60 m, taller 5.45 m parapet)
    efz = EZ1 - T / 2.0
    b.wall("x", efz, 6.40, X1, EAST_PAR, m["brick"],
           gaps=[(8.20, 1.05, 1.25, 2.95), (10.80, 1.05, 1.25, 2.95)], thick=T)
    b.wall("z", 6.40 + T / 2.0, Z1 - T, EZ1, EAST_PAR, m["brick"], thick=T)
    b.wall("z", 6.40 + T / 2.0, Z0, Z1 - T, EAST_PAR, m["brick"], bottom=ROOF_Y, thick=T)
    for wx in (8.20, 10.80):
        b.box((wx, 2.10, efz), (1.01, 1.68, 0.06), m["glass_frosted"])
        b.hit((wx, 2.10, efz), (1.05, 1.70, 0.12))
    # Geometric medical cross emblem on upper east wing pier (no text)
    b.box((9.50, 4.15, EZ1 + 0.05), (1.28, 1.28, 0.08), m["cross_white"])
    b.box((9.50, 4.15, EZ1 + 0.09), (0.92, 0.30, 0.06), m["cross_red"])
    b.box((9.50, 4.15, EZ1 + 0.09), (0.30, 0.92, 0.06), m["cross_red"])

    # --- 3. West Wall (-X) & Covered Side Ambulance Bay ("ambulances at the side") ---
    wx = X0 + T / 2.0
    # Wide 2.10 x 2.45 m open double ambulance stretcher portal at z = -0.80 m!
    b.wall("z", wx, Z0, Z1, PAR_Y, m["brick"],
           gaps=[(-0.80, 2.10, 0.00, 2.45), (4.40, 1.60, 1.15, 2.85), (-5.20, 1.40, 1.25, 2.85)], thick=T)
    for wz, ww in ((4.40, 1.60), (-5.20, 1.40)):
        b.box((wx, 2.02, wz), (0.06, 1.66, ww - 0.04), m["glass_frosted"])
        b.hit((wx, 2.02, wz), (0.12, 1.68, ww))
    # Open double trauma doors swung flat back inside the ambulance vestibule cheeks
    for sz in (-1.02, 1.02):
        b.box((X0 + T + 0.45, 1.20, -0.80 + sz), (0.92, 2.38, 0.06), m["fascia_blue"])

    # High-Clearance Cantilevered Ambulance Port Canopy (x = -14.30 .. -9.00 m, clear height 3.78 m!)
    b.box((-11.65, 3.98, -0.80), (5.40, 0.40, 8.20), m["fascia_blue"], solid=True)
    b.box((-14.32, 3.98, -0.80), (0.08, 0.34, 4.80), m["sign_panel"])
    b.box((-9.06, 2.74, -0.80), (0.12, 0.22, 0.56), m["cross_red"])   # ambulance entry beacon
    b.box((-11.50, 3.75, -0.80), (1.60, 0.05, 3.20), m["lamp"])
    for pz in (-4.30, 2.70):
        b.box((-13.85, 1.90, pz), (0.30, 3.80, 0.30), m["steel_dark"], solid=True)
        b.box((-13.85, 0.55, pz + (0.65 if pz < 0 else -0.65)), (0.18, 1.10, 0.18), m["hazard"], solid=True)

    # --- 4. East Wall (+X), Rear Wall (-Z) & Fenced Medical Oxygen Tank Pad ---
    ex = X1 - T / 2.0
    b.wall("z", ex, Z0, EZ1, EAST_PAR, m["brick"],
           gaps=[(4.20, 1.10, 1.25, 2.95), (0.00, 1.10, 1.25, 2.95), (-4.20, 1.10, 1.25, 2.95)], thick=T)
    for wz in (4.20, 0.00, -4.20):
        b.box((ex, 2.10, wz), (0.06, 1.68, 1.06), m["glass_frosted"])
        b.hit((ex, 2.10, wz), (0.12, 1.70, 1.10))

    bz = Z0 + T / 2.0
    b.wall("x", bz, X0, X1, PAR_Y, m["brick"],
           gaps=[(2.40, 1.30, 0.00, 2.35), (-4.50, 1.40, 1.30, 2.85), (8.60, 1.20, 1.30, 2.85)], thick=T)
    b.wall("x", bz, 6.40, X1, EAST_PAR, m["brick"], bottom=PAR_Y, thick=T)
    for wx, ww in ((-4.50, 1.40), (8.60, 1.20)):
        b.box((wx, 2.08, bz), (ww - 0.04, 1.52, 0.06), m["glass_frosted"])
        b.hit((wx, 2.08, bz), (ww, 1.54, 0.12))
    b.box((2.40, 2.50, Z0 - 0.50), (1.90, 0.12, 1.05), m["fascia_blue"], solid=True)

    # Vertical white cryogenic medical oxygen tank & protective steel fence pen on rear-west pad
    b.seen.lathe((-1.60, -Z0 + 1.15), [(0.00, 0.52), (2.45, 0.52), (2.75, 0.0)], 12, m["oxygen_white"])
    b.hit((-1.60, 1.38, Z0 - 1.15), (1.10, 2.75, 1.10))
    for fx in (-2.75, -0.45):
        b.box((fx, 0.85, Z0 - 1.15), (0.08, 1.70, 2.10), m["steel"], solid=True)
    b.box((-1.60, 0.85, Z0 - 2.18), (2.38, 1.70, 0.08), m["steel"], solid=True)

    # --- 5. Roof Slabs, Blue Metal Parapet Coping Strips & Rooftop Air-Handling Units ---
    b.box(((-9.00 + 6.40) / 2.0, ROOF_Y - 0.15, (Z0 + Z1) / 2.0), (15.00, 0.30, Z1 - Z0 - 0.30), m["roof"], solid=True)
    b.box(((6.40 + X1) / 2.0, ROOF_Y + 0.25, (Z0 + EZ1) / 2.0), (5.80, 0.30, EZ1 - Z0 - 0.30), m["roof"], solid=True)
    # Main wing parapet coping strips (y = PAR_Y + 0.07)
    cw = T + 0.10
    b.box(((-9.00 + 6.40) / 2.0, PAR_Y + 0.07, Z1 - T / 2.0), (15.50, 0.14, cw), m["fascia_blue"])
    b.box(((-9.00 + 6.40) / 2.0, PAR_Y + 0.07, Z0 + T / 2.0), (15.50, 0.14, cw), m["fascia_blue"])
    b.box((X0 + T / 2.0, PAR_Y + 0.07, (Z0 + Z1) / 2.0), (cw, 0.14, Z1 - Z0 + 0.12), m["fascia_blue"])
    # East taller exam-wing parapet coping strips (y = EAST_PAR + 0.07)
    b.box(((6.40 + X1) / 2.0, EAST_PAR + 0.07, EZ1 - T / 2.0), (6.32, 0.14, cw), m["fascia_blue"])
    b.box(((6.40 + X1) / 2.0, EAST_PAR + 0.07, Z0 + T / 2.0), (6.32, 0.14, cw), m["fascia_blue"])
    b.box((X1 - T / 2.0, EAST_PAR + 0.07, (Z0 + EZ1) / 2.0), (cw, 0.14, EZ1 - Z0 + 0.12), m["fascia_blue"])
    b.box((6.40 + T / 2.0, EAST_PAR + 0.07, (Z0 + EZ1) / 2.0), (cw, 0.14, EZ1 - Z0 + 0.12), m["fascia_blue"])
    # Rooftop HVAC units resting directly on the dark roof membrane
    b.box((-3.20, ROOF_Y + 0.48, -2.50), (2.40, 0.96, 1.80), m["steel"], solid=True)
    b.box((9.20, ROOF_Y + 0.82, -2.80), (1.80, 0.85, 1.50), m["steel"], solid=True)

    # --- 6. Walkable Clinic Interior: Waiting Room, Reception, Stretcher Corridor & 3 Exam Rooms ---
    # Stretcher-width east-west triage corridor runs along z = -0.80 m (clear width 2.50 m: z = -2.05 .. +0.45 m)
    # Waiting room sits in front-west (x = -8.6 .. +0.8, z = +1.0 .. +7.2 m)
    for row_z in (3.00, 5.20):
        b.box((-4.40, 0.42, row_z), (4.60, 0.84, 0.62), m["chair_blue"], solid=True)
    # Check-in reception counter facing the main +2.40 m front entrance & waiting area (z = +1.20 m)
    b.box((3.20, 0.54, 1.20), (3.40, 1.08, 0.78), m["counter_wood"], solid=True)
    b.box((3.20, 1.38, 1.48), (3.20, 0.56, 0.04), m["glass_frosted"])

    # North triage and exam rooms partition along z = -2.20 m (open 1.25 m doors to Trauma Room 1, Rear Exit, Exam 2)
    b.wall("x", -2.20, X0 + T, X1 - T, ROOF_Y - 0.22, m["plaster"],
           gaps=[(-5.20, 1.35, 0.0, 2.28), (2.40, 1.60, 0.0, 2.32), (8.80, 1.25, 0.0, 2.28)], thick=0.18)
    b.wall("z", -1.20, Z0 + T, -2.20, ROOF_Y - 0.22, m["plaster"], thick=0.18)
    b.wall("z", 5.60, Z0 + T, -2.20, ROOF_Y - 0.22, m["plaster"], thick=0.18)

    # East front Exam Room 3 partition (x = +6.40 m, z = +0.50 .. EZ1 - T, open 1.25 m doorway at z = +2.80 m)
    b.wall("z", 6.40, 0.50, EZ1 - T, ROOF_Y - 0.22, m["plaster"],
           gaps=[(2.80, 1.25, 0.0, 2.28)], thick=0.18)

    # Furnish Trauma Room 1 (-5.6, -5.4), Exam Room 2 (+9.2, -5.4), and Exam Room 3 (+9.6, +5.2)
    for ex_x, ex_z in ((-5.60, -5.40), (9.20, -5.40), (9.60, 5.20)):
        b.box((ex_x, 0.44, ex_z), (0.86, 0.88, 1.95), m["exam_teal"], solid=True)
        b.box((ex_x, 0.94, ex_z - 0.68), (0.76, 0.14, 0.46), m["cross_white"])
        b.box((ex_x + 1.85, 0.46, ex_z), (0.62, 0.92, 1.60), m["counter_wood"], solid=True)

    for lx in (-5.0, 1.5, 8.5):
        for lz in (-4.8, 0.0, 4.5):
            b.box((lx, ROOF_Y - 0.24, lz), (1.30, 0.06, 0.55), m["lamp"])

    notes = (
        "Station Street East outpatient clinic (27.1 x 20.4 m within the 30 x 24 m plot; main "
        "parapet 5.09 m, projecting east exam wing 5.59 m). Step-free front patient canopy (+Z) "
        "with 1.70 x 2.42 m open doorway, donor plaque beside the door, planted shrub bed, and "
        "geometric medical cross relief. High-clearance 3.78 m west ambulance bay canopy (-X) "
        "with bollards and 2.10 x 2.45 m double trauma doors opening straight into a walkable "
        "stretcher corridor, waiting room, reception counter, three furnished exam rooms, rear "
        "staff exit, and fenced medical oxygen tank pad. Solid shape: solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (34.5, 24.0, 8.5), shots=(("front", 326, 17), ("back", 146, 17)), middle=bl((-0.8, 2.5, 0.0)))


if __name__ == "__main__":
    build()
