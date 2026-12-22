"""The painted park shelter: today's `kit_park_shelter` (12 x 8 m, posts, trussed roof, four picnic tables) drawn the
painted way. Weathered timber, a standing-seam roof, gum and spills on the floor, initials in the tables. Same open
sides and solid shape.

Run with:  python3 art/build.py kit_park_shelter_painted
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import NIGHT, oval, panel, repaint, words


def seams(r):
    r.shade((r.X % 0.92) < 0.11, NIGHT, 0.55)
    r.mottle(0.6, 0.4, 0.1)


def floor(sp):
    for x, z, rx in ((-2.6, 0.2, 0.5), (3.1, 1.4, 0.35), (0.4, -2.2, 0.7), (-4.4, 2.6, 0.25), (4.9, -2.4, 0.4)):
        oval(sp, x, z, rx, rx * 0.7, "#77756c")


def tops(sp):
    for x in (-2.75, 2.75):
        for z in (-1.55, 1.55):
            oval(sp, x - 0.5, z + 0.1, 0.16, 0.12, "#6e4b2c")
            words(sp, x + 0.55, z, "J+R" if False else "KM", 0.16, "#3f2a18")


repaint(__file__, "kit_park_shelter", 8801, "The painted park shelter.",
        flat=(), no_beams=("roof_rib",), ribbon=True, drop=lambda b: b.role == "stone_cap",
        swatch=dict(roof=seams), kinds=dict(table="boards", timber="boards"), density=(64, 48), model=("table",), edges=("table",), far_ground=("timber",), far_faces=48, far_skip=("table", "stone"),
        extra=(("U", 0.1, floor), ("U", 0.87, tops)))
