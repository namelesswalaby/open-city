"""A picture of Main Street's painted shops in a row, from eye height across the road, to see that they read as one town.

Run with:  python3 art/build.py paint_main_row
Writes art/data/paint_main_row.png.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_painter_main as M

ROW = (("kit_shopfront_narrow", 7.5), ("kit_shopfront_wide", 12.0), ("kit_shopfront_narrow_b", 7.5), ("kit_shopfront_narrow_c", 7.5))

if __name__ == "__main__":
    x, at = -sum(w for _, w in ROW) / 2, []
    for _, w in ROW:
        at.append((x + w / 2, -15.0))
        x += w
    M.look([n + "_painted" for n, _ in ROW], (0.0, 1.7, 24.0), (0.0, 5.0, 0.0), 40, os.path.join(HERE, "data", "paint_main_row.png"), (1600, 700), at)
    print("OC_BUILD paint_main_row: art/data/paint_main_row.png")
