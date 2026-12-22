"""The painted parking bays, two rows: today's `kit_bay_rows` (2 x 12 bays, 32.40 x 10.80 m) the way
kit_bay_row_single_12_painted does one row. Each divider is one quad across both rows; the spine fills between them, so nothing
lies on anything else.

Run with:  python3 art/build.py kit_bay_rows_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
import oc_painter as op
import kit_bay_row_single_12_painted as one
from kit_bay_row_single_12_painted import BAYS, BAY_D, BAY_W, HALF, LINE


def build():
    oc.reset()
    name = "kit_bay_rows_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")
    s, p = one.paint(png, 4117, 2 * BAY_D)
    k = op.Skin(s)
    for i in range(BAYS):
        x0 = -HALF + i * BAY_W + LINE / 2
        x1 = -HALF + (i + 1) * BAY_W - LINE / 2
        one.flat_x(k, p["short%d" % ((i * 3 + 2) % 4)].uv(), x0, x1, 0.0, LINE)
    one.dividers(k, p, -BAY_D, BAY_D)
    one.spot(k, p, -HALF + 4.55 * BAY_W, 1.15, 0.45, 8)
    one.spot(k, p, -HALF + 9.45 * BAY_W, -1.30, 0.30, 6)
    one.finish(k, name, png, "The painted double row of bays: flat quads of worn line paint and two oil spots, 1.8 cm up, no "
                             "collider. Same size and height as kit_bay_rows.")


if __name__ == "__main__":
    build()
