"""Parking Lot Kit: Single Row of 12 Painted Parking Bays (`kit_bay_row_single_12`, 32.40 x 5.40 m).
One kerb-side row of 12 bays (2.70 x 5.40 m each): flat 12 cm white paint lines lying 1.5 cm above
ground, no collider. Length along X (32.40 m), depth along Z (5.40 m), back stop stripe at -Z kerb
edge, open bay entry facing +Z. Zero at middle on the ground.

Run with:  python3 art/build.py kit_bay_row_single_12
Writes mods/base/models/kit_bay_row_single_12.glb and art/data/kit_bay_row_single_12.json.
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
    b = Build("kit_bay_row_single_12", solid_name=None)
    b.first = paint

    total_x = BAYS * BAY_W  # 32.40 m
    half_x = total_x / 2.0
    half_z = BAY_D / 2.0    # 2.70 m

    # Back stop line along -Z kerb edge (z = -2.64)
    b.box((0.0, LINE_Y, -half_z + LINE_W / 2.0), (total_x, LINE_T, LINE_W), paint)

    # 13 divider lines from back line (+0.12) to +Z entry edge (+2.70)
    arm_len = BAY_D - LINE_W
    arm_z = LINE_W / 2.0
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
        b.box((x, LINE_Y, arm_z), (w, LINE_T, arm_len), paint)

    notes = (
        "Parking Lot Kit: Single Row of 12 Painted Bays (`kit_bay_row_single_12`, exact 32.40 x 5.40 m, "
        "length along X, zero on ground at middle, no collider). Flat 12 cm white paint lines "
        "hovering at y = 0.015 m (12 bays at 2.70 x 5.40 m with back stop line along -Z kerb edge "
        "and open entry facing +Z; tiles end-to-end every 32.40 m)."
    )
    record = oc.export("kit_bay_row_single_12", [b.seen], notes=notes)
    oc.preview("kit_bay_row_single_12", record["size_m"], shots=(("front", 30, 42), ("back", 210, 42)), middle=bl((0.0, 0.02, 0.0)))


if __name__ == "__main__":
    build()
