"""The painted two-car alley garage: today's `kit_alley_garage_2` (6.50 x 6.50 m, ridge 4.44 m, wide door to +Z, side door east),
painted the way kit_alley_garage_1_painted does the one-car one, in the same two paintings (and _far copies).

Run with:  python3 art/build.py kit_alley_garage_2_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import kit_alley_garage_1_painted as one

TWO = dict(W=3.25, S=3.25, eave=2.60, ridge=4.25, over=0.28, thick=0.16, cap=(0.18, 0.10, 0.14, 0.26), patch=1,
           door=5.00, lights=(-1.75, -0.60, 0.60, 1.75), light=0.86, windows=(-1.20,))

if __name__ == "__main__":
    one.build_all(__file__, "kit_alley_garage_2", TWO)
