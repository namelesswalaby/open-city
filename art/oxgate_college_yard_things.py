"""What stands about the workshops' yard of Oxgate's second college: the driving class's four trailers, three steel boxes the
welders keep, two stacks of timber. One model for the lot, plain boxes in six colours (the drawing: art/map/plan_oxgate_campus.py).

Run with:  python3 art/build.py oxgate_college_yard_things
Zero on the land at the yard's (-2745, 7610) on the map; +X east, +Z south. Solid: `solid-colonly`. The yard falls 20 cm from its first
trailer to its last box, so each of them is made at the height of the gravel where it stands (tools/make_oxgate_college.py checks them).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

oc.reset()
m = {n: oc.mat(n, c, rough=0.85) for n, c in {"red": "#96463a", "grey": "#58687a", "cream": "#c4beae", "rust": "#765c4a", "dark": "#2e2c2a", "pine": "#b68c5a"}.items()}
b = Build("oxgate_college_yard_things")
b.first = m["dark"]
OX, OZ = -2745.0, 7610.0
for x, long, c, y in ((-2790, 13, "red", 0.138), (-2783, 9, "grey", 0.11), (-2776, 13, "cream", 0.081), (-2768, 11, "rust", 0.05)):     # box trailers, stood on their legs
    x, z = x + 1.3 - OX, 7608 + long / 2 - OZ
    b.box((x, y + 2.45, z), (2.55, 2.7, long), m[c], solid=True)
    b.box((x, y + 0.6, z + long / 2 - 2.0), (2.4, 1.0, 2.6), m["dark"], solid=True)                          # its two axles
    b.box((x, y + 0.55, z - long / 2 + 2.2), (1.9, 1.1, 0.2), m["dark"], solid=True)                        # its legs
for i, (c, y) in enumerate((("rust", -0.023), ("grey", -0.042), ("rust", -0.06))):                                                         # steel boxes, 6 m
    b.box((-2720 + i * 7 + 2.75 - OX, y + 1.3, 7615 - OZ), (2.45, 2.6, 6.0), m[c], solid=True)
for x0, z0, x1, z1, h in ((-2722, 7655, -2712, 7659, 1.6), (-2722, 7664, -2714, 7667, 1.0)):              # timber, on bearers
    x, z = (x0 + x1) / 2 - OX, (z0 + z1) / 2 - OZ
    b.box((x, 0.2 + h / 2, z), (x1 - x0, h, z1 - z0), m["pine"], solid=True)
    for s in (-0.35, 0.35):
        b.box((x + s * (x1 - x0), 0.08, z), (0.2, 0.26, z1 - z0), m["dark"])
b.done("The workshops' yard of the second college: four box trailers (13, 9, 13 and 11 m) for the driving class, three 6 m steel boxes, two stacks of timber.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0.0, 1.5, 20.0)))
