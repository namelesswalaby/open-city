"""Standing List Round 3: Stanehollow Stone Village Hall & Reading Room (`stanehollow_village_hall`).

Design sheet: staging/gemini/design_stanehollow_village_hall.md
9.0 x 12.0 m single-storey 1911 coursed-stone village hall (+Z front, -Z rear catering yard):
  * Coursed gritstone/limestone walls with dressed corner quoins, stone plinth, steep Welsh-slate
    gable roof (6.70 m ridge) crowned by a louvered timber-and-copper ridge ventilator (7.75 m),
    and a projecting 4.0 x 1.8 m gabled front entrance vestibule porch.
  * Completely step-free flush entry (y = 0.04 m oiled-pine floor) through wide open 1.60 x 2.30 m
    forest-green double porch doors and inner vestibule opening, plus an open 1.15 x 2.15 m flush
    rear catering/fire door (-Z).
  * Walkable interior: north raised 0.40 m oak speaker's stage with two front steps, wooden lectern,
    and rolled projector screen; wide 2.4+ m center aisle flanked by four grounded folding supper
    tables and benches; east kitchenette tea-urn serving counter with stainless tea urn & mugs;
    three exposed dark-oak roof trusses with hanging hall lamps.
  * Exterior props: front porch carved limestone name tablet (`sign_panel`), circular front gable
    oculus window, and front-east glazed green village notice board (`sign_panel`) above a grounded
    oak waiting bench.

Run with Blender (exports mods/base/models/stanehollow_village_hall.glb and art/data/stanehollow_village_hall.json).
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
    "stone_wall": "#948e80",
    "limestone": "#cfc8b8",
    "limestone_dk": "#b0a999",
    "slate_roof": "#3d434a",
    "copper_patina": "#547d6d",
    "green_door": "#2f5440",
    "pine_floor": "#a68256",
    "oak_dark": "#5c422c",
    "oak_table": "#8c6b46",
    "plaster_in": "#e2dccb",
    "cast_iron": "#2e3338",
    "stainless": "#b0b8bf",
    "ceramic": "#f2efe6",
    "glass_dark": "#334752",
    "lamp_glow": "#f6e5a8",
    "screen_white": "#ece9df",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("stainless", "glass_dark", "lamp_glow", "copper_patina", "ceramic")
    m = {k: oc.mat(k, v, rough=0.35 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("stanehollow_village_hall")
    b.first = m["stone_wall"]

    W, D = 9.00, 12.00      # X: -4.50..+4.50, Z: -6.00..+6.00
    T = 0.38                # thick dressed stone walls
    FLOOR_Y = 0.04
    EAVE_Y = 3.90
    RIDGE_Y = 6.70
    PW, PD = 4.00, 1.80     # front gabled vestibule porch (Z: +6.00..+7.80)
    P_EAVE = 2.85
    P_RIDGE = 4.20

    # --- 1. Footing Skirt, Exterior Aprons & Walkable Oiled-Pine Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["limestone_dk"], solid=True)
    b.box((0.0, -0.225, D / 2.0 + PD / 2.0), (PW + 0.16, 0.45, PD + 0.16), m["limestone_dk"], solid=True)
    # Front stone entrance terrace spanning porch & side bench + rear concrete catering pad
    b.box((0.0, 0.016, D / 2.0 + 1.45), (W + 0.24, 0.04, 2.90), m["limestone_dk"], solid=True)
    b.box((2.60, 0.016, -D / 2.0 - 0.50), (2.20, 0.04, 1.00), m["limestone_dk"], solid=True)
    # Oiled-pine interior hall + vestibule floor slab (y = 0.00..0.04 m)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["pine_floor"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + PD / 2.0), (PW - 0.12, FLOOR_Y, PD + 0.24), m["limestone_dk"], solid=True)

    # --- 2. Main Hall Stone Walls & Tall Side Windows ---
    # South main wall (+Z, z = +5.81): open 1.60 x 2.30 m arch into vestibule
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["stone_wall"],
           gaps=[(0.0, 1.60, FLOOR_Y, FLOOR_Y + 2.30)], thick=T, bottom=FLOOR_Y, solid=True)
    # North rear wall (-Z, z = -5.81): open 1.15 x 2.15 m rear door at x = +2.60
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["stone_wall"],
           gaps=[(2.60, 1.15, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y, solid=True)
    # West & East side walls with three tall hall windows each (z = -3.0, 0.0, +3.0; 1.30 x 1.90 m)
    side_gaps = [(-3.00, 1.30, 1.15, 3.05), (0.0, 1.30, 1.15, 3.05), (3.00, 1.30, 1.15, 3.05)]
    b.wall("z", -W / 2.0 + T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["stone_wall"],
           gaps=side_gaps, thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("z", W / 2.0 - T / 2.0, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["stone_wall"],
           gaps=side_gaps, thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed limestone plinth bands & alternating corner quoins
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), 0.36, 0.0), (0.05, 0.68, D + 0.04), m["limestone"])
    b.box((-3.25, 0.36, D / 2.0 + 0.02), (2.50, 0.68, 0.05), m["limestone"])
    b.box((3.25, 0.36, D / 2.0 + 0.02), (2.50, 0.68, 0.05), m["limestone"])
    b.box((-1.28, 0.36, -D / 2.0 - 0.02), (6.44, 0.68, 0.05), m["limestone"])
    b.box((3.88, 0.36, -D / 2.0 - 0.02), (1.24, 0.68, 0.05), m["limestone"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k in range(6):
                qy = 0.94 + k * 0.48
                qw = 0.46 if k % 2 == 0 else 0.34
                qd = 0.34 if k % 2 == 0 else 0.46
                b.box((sx * (W / 2.0 - qw / 2.0 + 0.03), qy, sz * (D / 2.0 - qd / 2.0 + 0.03)),
                      (qw, 0.36, qd), m["limestone"])

    # Side window glazing, mullions, limestone sills & lintels
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        for wz in (-3.00, 0.0, 3.00):
            b.box((wx, 2.10, wz), (0.06, 1.86, 1.26), m["glass_dark"], solid=True)
            b.box((wx + side * 0.14, 1.10, wz), (0.24, 0.12, 1.54), m["limestone"])
            b.box((wx + side * 0.10, 3.13, wz), (0.20, 0.18, 1.56), m["limestone"])
            b.box((wx + side * 0.04, 2.10, wz), (0.05, 1.86, 0.045), m["cast_iron"])
            for ry in (1.76, 2.44):
                b.box((wx + side * 0.04, ry, wz), (0.05, 0.045, 1.26), m["cast_iron"])

    # Rear door surround & swung-open green door leaf (-Z, x = +2.60)
    for dx in (-0.62, 0.62):
        b.box((2.60 + dx, 1.12, -D / 2.0 - 0.02), (0.10, 2.18, 0.12), m["limestone"])
    b.box((2.60, 2.28, -D / 2.0 - 0.02), (1.42, 0.18, 0.14), m["limestone"])
    b.box((3.10, FLOOR_Y + 1.06, -D / 2.0 + 0.78), (0.06, 2.08, 0.98), m["green_door"])

    # --- 3. Projecting Gabled Stone Front Porch Vestibule (+Z, z = +6.00..+7.80) ---
    PT = 0.32
    PZ_OUT = D / 2.0 + PD
    b.wall("x", PZ_OUT - PT / 2.0, -PW / 2.0, PW / 2.0, P_EAVE, m["stone_wall"],
           gaps=[(0.0, 1.60, FLOOR_Y, FLOOR_Y + 2.30)], thick=PT, bottom=FLOOR_Y, solid=True)
    for side in (-1, 1):
        b.wall("z", side * (PW / 2.0 - PT / 2.0), D / 2.0, PZ_OUT - PT, P_EAVE, m["stone_wall"],
               thick=PT, bottom=FLOOR_Y, solid=True)
    # Porch stone doorway surround & swung-open double forest-green doors (clear 1.60 m entry!)
    for dx in (-0.86, 0.86):
        b.box((dx, 1.20, PZ_OUT + 0.02), (0.14, 2.32, 0.14), m["limestone"])
    b.box((0.0, 2.44, PZ_OUT + 0.03), (2.06, 0.24, 0.16), m["limestone"])
    for side in (-1, 1):
        b.box((side * 0.76, FLOOR_Y + 1.12, PZ_OUT - 0.56), (0.06, 2.20, 0.74), m["green_door"])
    # Porch pitched slate gable roof & stone gable wall + verge coping + corner quoins
    b.gable((0.0, P_EAVE, D / 2.0 + PD / 2.0 - 0.05), (PW + 0.44, PD + 0.42),
            P_RIDGE - P_EAVE, m["slate_roof"], ridge="z", ends=m["stone_wall"], solid=True)
    # Porch gable front face sits at z = (6.85 + 1.11) = +7.96 m; add limestone verge coping & quoins
    PG_Z = D / 2.0 + PD / 2.0 - 0.05 + (PD + 0.42) / 2.0  # exact +7.96 m
    for side in (-1, 1):
        b.beam((0.0, P_RIDGE + 0.04, PG_Z + 0.02),
               (side * (PW / 2.0 + 0.24), P_EAVE - 0.02, PG_Z + 0.02),
               0.12, 0.11, m["limestone"])
        for k in range(4):
            qy = 0.55 + k * 0.56
            b.box((side * (PW / 2.0 - 0.14), qy, PZ_OUT - 0.12), (0.34, 0.36, 0.30), m["limestone"])
    # Carved limestone name tablet (`sign_panel`) proud of porch gable face (z = +8.00 / +8.05)
    b.box((0.0, 3.12, PG_Z + 0.05), (2.56, 0.46, 0.08), m["limestone"])
    b.box((0.0, 3.12, PG_Z + 0.10), (2.38, 0.34, 0.04), m["sign_panel"])
    # Porch interior ceiling deck
    b.box((0.0, P_EAVE - 0.06, D / 2.0 + PD / 2.0), (PW - 0.24, 0.10, PD - 0.16), m["plaster_in"], solid=True)

    # --- 4. Steep Welsh-Slate Main Gable Roof, Front Gable Oculus & Ridge Ventilator ---
    # Main roof wedge spanning z = -6.45 .. +6.45 (overhang 0.45 m each end, 0.42 m eaves)
    b.gable((0.0, EAVE_Y, 0.0), (W + 0.84, D + 0.90),
            RIDGE_Y - EAVE_Y, m["slate_roof"], ridge="z", ends=m["stone_wall"], solid=True)
    # Stone verge coping strips along front & rear gable rakes
    for gz in (-D / 2.0 - 0.44, D / 2.0 + 0.44):
        for side in (-1, 1):
            b.beam((0.0, RIDGE_Y + 0.04, gz), (side * (W / 2.0 + 0.44), EAVE_Y - 0.02, gz),
                   0.14, 0.12, m["limestone"])
    # Circular limestone-trimmed oculus window high in the front (+Z) main gable (y = 5.15 m)
    b.seen.disc(bl((0.0, 5.15, D / 2.0 + 0.46)), 0.56, 0.14, m["limestone"], axis="y", sides=12)
    b.seen.disc(bl((0.0, 5.15, D / 2.0 + 0.51)), 0.42, 0.08, m["glass_dark"], axis="y", sides=12)
    b.box((0.0, 5.15, D / 2.0 + 0.54), (0.84, 0.05, 0.04), m["cast_iron"])
    b.box((0.0, 5.15, D / 2.0 + 0.54), (0.05, 0.84, 0.04), m["cast_iron"])
    # Central louvered timber-and-copper ridge ventilator cupola (y = 6.50..7.75 m)
    b.box((0.0, 6.84, 0.0), (1.04, 0.68, 1.04), m["oak_dark"])
    b.box((0.0, 6.96, 0.0), (1.08, 0.28, 1.08), m["cast_iron"])
    b.seen.prism((0.0, 0.0, 7.18, 1.24, 1.24), (0.0, 0.0, 7.68, 0.10, 0.10), m["copper_patina"])
    b.box((0.0, 7.78, 0.0), (0.05, 0.24, 0.05), m["cast_iron"])

    # --- 5. Exterior Front-East Village Notice Board (`sign_panel`) & Waiting Bench ---
    # Mounted cleanly on the front-east wall bay (x = +3.15, z = +6.04) clear of the porch!
    b.box((3.20, 1.72, D / 2.0 + 0.07), (1.26, 0.88, 0.12), m["green_door"], solid=True)
    b.box((3.20, 1.72, D / 2.0 + 0.14), (1.12, 0.74, 0.04), m["sign_panel"])
    # Grounded oak waiting bench on front-east stone wall apron (x = +3.20, z = +6.52)
    b.box((3.20, 0.46, D / 2.0 + 0.52), (1.60, 0.07, 0.44), m["oak_dark"], solid=True)
    b.box((3.20, 0.78, D / 2.0 + 0.34), (1.60, 0.28, 0.06), m["oak_dark"])
    for lx in (2.56, 3.84):
        b.box((lx, 0.23, D / 2.0 + 0.52), (0.10, 0.42, 0.40), m["cast_iron"], solid=True)

    # --- 6. Walkable Interior: Raised Stage, Lectern, Supper Tables, Tea Urn & Trusses ---
    # Exposed dark-oak collar-tie roof trusses (z = -3.0, 0.0, +3.0) + hanging enamel hall lamps
    for tz in (-3.00, 0.0, 3.00):
        b.box((0.0, EAVE_Y + 0.06, tz), (W - 0.72, 0.22, 0.18), m["oak_dark"])
        b.box((0.0, EAVE_Y + 0.90, tz), (0.16, 1.50, 0.16), m["oak_dark"])
        b.box((0.0, EAVE_Y - 0.42, tz), (0.05, 0.72, 0.05), m["cast_iron"])
        b.seen.disc(bl((0.0, EAVE_Y - 0.78, tz)), 0.24, 0.10, m["lamp_glow"], axis="z", sides=8)

    # North Raised Timber Speaker's Stage (x = -4.05..+1.55, z = -5.58..-3.30, y = 0.04..0.44 m)
    # Leaves x = +1.55..+4.12 completely flush at floor level straight to the rear catering door!
    b.box((-1.25, 0.24, -4.44), (5.60, 0.40, 2.28), m["oak_dark"], solid=True)
    # Two broad flush timber steps up onto the stage front (z = -3.30..-2.66)
    b.box((-1.25, 0.14, -2.82), (2.40, 0.20, 0.32), m["oak_table"], solid=True)
    b.box((-1.25, 0.24, -3.14), (2.40, 0.40, 0.32), m["oak_table"], solid=True)
    # Oak Speaker's Lectern standing cleanly on stage (x = -1.25, z = -3.95, y = 0.44..1.58)
    b.box((-1.25, 0.98, -3.95), (0.64, 1.08, 0.46), m["oak_table"], solid=True)
    b.beam((-1.25, 1.54, -4.16), (-1.25, 1.46, -3.72), 0.72, 0.06, m["oak_dark"])
    # Rolled projector screen & township banner rail on north stage wall
    b.box((-1.25, 2.85, -5.54), (2.80, 0.14, 0.14), m["cast_iron"])
    b.box((-1.25, 2.00, -5.58), (2.64, 1.56, 0.04), m["screen_white"])

    # Four grounded folding supper tables + side benches flanking a wide 2.60 m center aisle
    for tx, tz in ((-2.85, 0.60), (-2.85, 3.30), (2.85, 2.80)):
        b.box((tx, FLOOR_Y + 0.74, tz), (1.80, 0.06, 0.86), m["oak_table"], solid=True)
        for lx in (-0.78, 0.78):
            for lz in (-0.34, 0.34):
                b.box((tx + lx, FLOOR_Y + 0.36, tz + lz), (0.05, 0.72, 0.05), m["cast_iron"], solid=True)
        # Paired grounded wooden benches flanking each table
        for bz in (tz - 0.68, tz + 0.68):
            b.box((tx, FLOOR_Y + 0.44, bz), (1.64, 0.05, 0.30), m["oak_dark"], solid=True)
            for lx in (-0.66, 0.66):
                b.box((tx + lx, FLOOR_Y + 0.21, bz), (0.06, 0.42, 0.26), m["oak_dark"], solid=True)

    # East Kitchenette Serving Counter & Stainless Tea Urn (x = +3.60, z = -1.60)
    b.box((3.62, FLOOR_Y + 0.44, -1.60), (0.86, 0.88, 2.50), m["green_door"], solid=True)
    b.box((3.62, FLOOR_Y + 0.90, -1.60), (0.92, 0.06, 2.56), m["oak_table"], solid=True)
    # Gleaming stainless tea urn + ceramic mug cluster on counter
    b.seen.disc(bl((3.56, FLOOR_Y + 1.18, -1.30)), 0.18, 0.50, m["stainless"], axis="z", sides=10)
    b.seen.disc(bl((3.56, FLOOR_Y + 1.45, -1.30)), 0.19, 0.05, m["cast_iron"], axis="z", sides=10)
    for mz in (-2.05, -1.88, -1.72):
        b.seen.disc(bl((3.52, FLOOR_Y + 0.99, mz)), 0.045, 0.11, m["ceramic"], axis="z", sides=6)

    notes = (
        "Stanehollow Stone Village Hall & Township Reading Room (`stanehollow_village_hall`, "
        "9.0 x 12.0 m + 4.0 x 1.8 m front gabled stone porch, +Z front): 1911 coursed stone hall "
        "with dressed limestone quoins, steep Welsh-slate gable roof (6.70 m ridge), louvered "
        "copper-capped ridge ventilator (7.75 m), circular front gable oculus, step-free 1.60 x 2.30 m "
        "open forest-green double porch doors, and flush 1.15 x 2.15 m rear catering door. Walkable "
        "interior features a 0.40 m raised oak speaker's stage with two steps, lectern & projector "
        "screen, wide 2.6+ m center aisle, grounded supper tables & benches, east kitchenette tea-urn "
        "counter, and exposed dark-oak roof trusses. Exterior props include a porch gable limestone "
        "name tablet (`sign_panel`), front-east glazed notice cabinet (`sign_panel`), and waiting bench."
    )
    record = oc.export("stanehollow_village_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT stanehollow_village_hall:", rec["size_m"], "tris:", rec.get("triangles"))
