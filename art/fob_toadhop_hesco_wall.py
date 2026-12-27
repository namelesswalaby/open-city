"""Two lifts of four wire baskets. End planes sit exactly at +/-2 m."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_toadhop_build as kit
from oc_painter import Skin

import numpy as np
import oc_painter as op


def paint(s, night):
    r = kit.patch(s, "liner and mesh", 4, 2.2, 119, "#b5a37e")
    x, y = r.X, r.Y
    u, v = x % 1, y % 1.1
    r.shade((1 - np.sin(np.pi * u) * np.sin(np.pi * v / 1.1)), "#4e422e", 0.43)
    r.mottle(0.065, 0.32, 0.16)
    # Recessed wire shadows beside zinc highlights, with spiral joins between cages.
    for a in (x, y):
        r.shade((a + 0.014) % 0.1 < 0.014, "#29261f", 0.75)
        r.fill("#9faaa5", a % 0.1 < 0.011)
    for a in (u, v):
        r.fill("#545951", a < 0.034)
        r.fill("#d1ceba", a < 0.012)
    r.fill("#d1d3ca", (u < 0.045) & ((y + x * 0.42) % 0.052 < 0.017))
    op.weather(r, 0.09, 0.36, 7)
    top = kit.patch(s, "washed gravel", 4, 1.2, 95, "#887e6e")
    # Aggregate at two scales with a dark seam between cells.
    top.mottle(0.043, 0.04, 0.64, octaves=2)
    top.fill("#cdc1a9", top.noise(0.085, 0.064) > 0.68, 0.76)
    top.shade(top.X % 1 < 0.04, kit.DARK, 0.86)
    edge = kit.patch(s, "galvanized rim", 0.38, 0.08, 130, "#939891")
    edge.raised(0, 0, 0.38, 0.08, 0.014)
    return r, top, edge


def model(s, parts, far):
    r, top, edge = parts
    k = Skin(s)
    if far:
        k.box(-2, 2, 0, 2.2, -0.6, 0.6, r.uv(), uvs={"U": top.uv(), "D": top.uv(),
              "W": r.uv(0, 0, 1, 2.2), "E": r.uv(3, 0, 4, 2.2)})
        return {"": k}
    for side in (-1, 1):
        face = k.south if side == 1 else k.north
        face(-2, 2, 0, 2.17, side * 0.57, r.uv(), us=(0.25, 0.5, 0.75), vs=(0.5,))
    k.up(-2, 2, -0.57, 0.57, 2.17, top.uv())
    for x in (-1.98, -1, 0, 1, 1.98):
        k.box(x - 0.02, x + 0.02, 2.17, 2.2, -0.57, 0.57, edge.uv(), "EWU")
    for side in (-1, 1):
        (k.east if side == 1 else k.west)(-0.57, 0.57, 0, 2.17, side * 2, r.uv(0, 0, 1, 2.2))
        a, b = sorted((side * 0.55, side * 0.60))
        for y in (1.06, 2.16):
            k.box(-2, 2, y, y + 0.04, a, b, edge.uv(), "SUDWE" if side == 1 else "NUDWE")
    k.down(-2, 2, -0.57, 0.57, 0, top.uv())
    return {"": k}


if __name__ == "__main__":
    kit.build(__file__, "Toadhop Blast Wall", [4, 2.2, 1.2], 15800, 411, (512, 512), paint, model)
