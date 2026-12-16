"""Parking Lot Kit: Double Row of 6 Painted Parking Bays (`kit_bay_rows_6`, 16.20 x 10.80 m).
Half-length companion to `kit_bay_rows`: flat 12 cm white paint lines lying 1.5 cm above ground,
no collider. Length along X (6 bays x 2.70 m = 16.20 m), width along Z (2 rows x 5.40 m = 10.80 m)
sharing a central spine line. Zero at middle on the ground.

Run with:  python3 art/build.py kit_bay_rows_6
Writes mods/base/models/kit_bay_rows_6.glb and art/data/kit_bay_rows_6.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

BAYS = 6
BAY_W = 2.70
BAY_D = 5.40
LINE_W = 0.12
LINE_Y = 0.015
LINE_T = 0.006


def build():
    oc.reset()
    paint = oc.mat("paint_white", "#ecebe4", rough=0.88)
    b = Build("kit_bay_rows_6", solid_name=None)
    b.first = paint

    total_x = BAYS * BAY_W  # 16.20 m
    half_x = total_x / 2.0

    # Continuous central spine line along X at z = 0 (16.20 m long)
    b.box((0.0, LINE_Y, 0.0), (total_x, LINE_T, LINE_W), paint)

    # 7 divider lines across X, split cleanly at the spine; flush half-stripes on ends for seamless tiling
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
        "Parking Lot Kit: Double Row of 6 Painted Bays (`kit_bay_rows_6`, exact 16.20 x 10.80 m, "
        "length along X, zero on ground at middle, no collider). Flat 12 cm white paint lines "
        "hovering at y = 0.015 m (2 x 6 bays at 2.70 x 5.40 m sharing a central spine; flush "
        "half-width outer stripes tile seamlessly with `kit_bay_rows` at 16.20 m spacing)."
    )
    record = oc.export("kit_bay_rows_6", [b.seen], notes=notes)
    oc.preview("kit_bay_rows_6", record["size_m"], shots=(("front", 30, 42), ("back", 210, 42)), middle=bl((0.0, 0.02, 0.0)))


if __name__ == "__main__":
    build()
