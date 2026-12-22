"""The painted parking bays, two rows of six: today's `kit_bay_rows_6` (16.20 x 10.80 m) exactly the way
kit_bay_rows_painted does twelve. Flat quads of worn line paint and an oil spot, no collider.

Run with:  python3 art/build.py kit_bay_rows_6_painted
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
from kit_bay_row_single_12_painted import BAY_D, BAY_W, LINE

BAYS = 6
HALF = BAYS * BAY_W / 2.0


def build():
    oc.reset()
    name = "kit_bay_rows_6_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")
    s, p = one.paint(png, 4123, 2 * BAY_D)
    k = op.Skin(s)
    for i in range(BAYS):
        x0 = -HALF + i * BAY_W + LINE / 2
        x1 = -HALF + (i + 1) * BAY_W - LINE / 2
        one.flat_x(k, p["short%d" % ((i * 3 + 2) % 4)].uv(), x0, x1, 0.0, LINE)
    for i in range(BAYS + 1):
        w = LINE / 2 if i in (0, BAYS) else LINE
        x = -HALF + i * BAY_W + (LINE / 4 if i == 0 else -LINE / 4 if i == BAYS else 0.0)
        uv = p["long%d" % ((i * 3) % 4)].uv()
        one.flat_z(k, op.flip(uv) if i % 2 else uv, -BAY_D, BAY_D, x, w)
    one.spot(k, p, -HALF + 1.55 * BAY_W, 1.15, 0.45, 8)
    one.spot(k, p, -HALF + 4.45 * BAY_W, -1.30, 0.30, 6)
    one.finish(k, name, png, "The painted double row of six bays: flat quads of worn line paint and two oil spots, 1.8 cm up, "
                             "no collider. Same size and height as kit_bay_rows_6.")


if __name__ == "__main__":
    build()
