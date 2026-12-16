"""Parking Lot Kit: Double Row of 12 Painted Parking Bays (`kit_bay_rows`, 32.40 x 10.80 m).
Flat sheet of 12 cm wide white paint lines lying 1.5 cm above the ground, no collider.
Length along X (12 bays x 2.70 m = 32.40 m), width along Z (2 rows x 5.40 m = 10.80 m)
sharing a central spine line. Zero at middle on the ground; builders lay copies end to end.

Run with:  python3 art/build.py kit_bay_rows
Writes mods/base/models/kit_bay_rows.glb and art/data/kit_bay_rows.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

BAYS = 12
BAY_W = 2.70
BAY_D = 5.40
LINE_W = 0.12
LINE_Y = 0.015
LINE_T = 0.006


def build():
    oc.reset()
    paint = oc.mat("paint_white", "#ecebe4", rough=0.88)
    b = Build("kit_bay_rows", solid_name=None)
    b.first = paint

    total_x = BAYS * BAY_W  # 32.40 m
    half_x = total_x / 2.0

    # Continuous central spine line along X at z = 0 (32.40 m long)
    b.box((0.0, LINE_Y, 0.0), (total_x, LINE_T, LINE_W), paint)

    # 13 divider lines across X, split cleanly at the spine so there is zero z-fighting.
    # End stripes are flush inside [-16.20, +16.20] so copies placed 32.40 m apart tile seamlessly.
    arm_len = BAY_D - LINE_W / 2.0
    arm_z = (BAY_D + LINE_W / 2.0) / 2.0
    for i in range(BAYS + 1):
        if i == 0:
            x = -half_x + LINE_W / 4.0
            w = LINE_W / 2.0
        elif i == BAYS:
            x = half_x - LINE_W / 4.0
            w = LINE_W / 2.0
        else:
            x = -half_x + i * BAY_W
            w = LINE_W
        b.box((x, LINE_Y, -arm_z), (w, LINE_T, arm_len), paint)
        b.box((x, LINE_Y, arm_z), (w, LINE_T, arm_len), paint)

    notes = (
        "Parking Lot Kit: Double Row of 12 Painted Bays (`kit_bay_rows`, exact 32.40 x 10.80 m, "
        "length along X, zero on ground at middle, no collider). Flat 12 cm white paint lines "
        "hovering at y = 0.015 m (2 x 12 bays at 2.70 x 5.40 m sharing a central spine; flush "
        "half-width outer stripes so copies tile end-to-end every 32.40 m with zero z-fighting)."
    )
    record = oc.export("kit_bay_rows", [b.seen], notes=notes)
    oc.preview("kit_bay_rows", record["size_m"], shots=(("front", 30, 42), ("back", 210, 42)), middle=bl((0.0, 0.02, 0.0)))


if __name__ == "__main__":
    build()
