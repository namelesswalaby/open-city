"""A farm's wire fence, a 20 m run: the field line of the country round Oxgate (mods/base/street/fencerow.json;
tools/make_region.py, OXGATE_FENCEROWS; the PC's Windows 385).

Run with:  python art/build.py fencerow
Writes mods/base/models/fencerow.glb and art/data/fencerow.json.

The fence is Gemini's `kit_fencerow_20` (art/kit_fencerow_20.py: six weathered timber posts every 4 m, three wires,
the post at +2 m leaning), built again as one seen part and nothing else. A street thing's model is drawn whole, so
the kit model's own solid box drew as a dark wall 20 m long; a street thing takes what is solid from its data file.
The wires are 3 cm where the kit's are 1.8, to be seen from across a field.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

POST_H = 1.26
POST_XS = (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0)
WIRE_YS = (0.38, 0.76, 1.14)
LEANS = 3                   # the post at x = +2.0 m


def at(px, y, idx):
    """A point `y` up post `idx`: the leaning one goes about 11 degrees toward +Z and +X."""
    if idx != LEANS:
        return (px, y, 0.0)
    t = max(0.0, (y + 0.20) / (POST_H + 0.20))
    return (px + 0.24 * t, y, 0.34 * t)


oc.reset()
timber = oc.mat("wood_post", "#6e5a47", rough=0.94)
timber_dark = oc.mat("wood_weathered", "#5a4b3c", rough=0.95)
wire = oc.mat("fence_wire", "#9ba3ab", rough=0.45)
b = Build("fencerow")
for idx, px in enumerate(POST_XS):
    w = 0.15 if idx in (0, 5) else 0.125
    b.beam(at(px, -0.20, idx), at(px, POST_H + (0.04 if idx in (0, 5) else 0.0), idx), w, w, timber_dark if idx % 2 else timber)
for wy in WIRE_YS:
    for i in range(len(POST_XS) - 1):
        b.beam(at(POST_XS[i], wy, i), at(POST_XS[i + 1], wy, i + 1), 0.03, 0.03, wire)
b.done("A farm's wire fence, a 20 m run along X, 1.26 m tall, zero on the ground at its middle: six weathered timber posts "
       "every 4 m (footings to -0.20 m), three wires 3 cm thick, the post at +2 m leaning about 11 degrees. Gemini's "
       "`kit_fencerow_20` as one seen part with no solid of its own: the street thing `base:fencerow`.",
       shots=(("front", 26, 15), ("back", 206, 15)), middle=bl((0.0, 0.65, 0.0)))
