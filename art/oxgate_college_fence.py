"""The chain-link fence round the workshops' yard of Oxgate's second college, a 10 m run: posts, a top rail, and the mesh as one
thin sheet the game draws half clear (mods/base/street/oxgate_yard_fence.json, "see_through"), as the bus shelter's glass is.

Run with:  python3 art/build.py oxgate_college_fence
Zero on the ground at its middle, along X. No solid of its own: a street thing takes it from its data file.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

oc.reset()
steel = oc.mat("steel", "#6c7276", rough=0.6)
mesh = oc.mat("mesh", "#8e9498", rough=0.8)
b = Build("oxgate_college_fence")
b.first = steel
for x in (-5.0, -1.67, 1.67, 5.0):
    b.beam((x, -0.4, 0), (x, 2.2, 0), 0.07, 0.07, steel)
b.beam((-5.0, 2.16, 0), (5.0, 2.16, 0), 0.05, 0.05, steel)
b.box((0, 1.08, 0), (10.0, 2.1, 0.012), mesh)
b.done("A chain-link fence, a 10 m run along X, 2.2 m high: four posts, a top rail, the mesh one sheet drawn half clear by the street thing's data.",
       shots=(("front", 26, 15), ("back", 206, 15)), middle=bl((0.0, 1.0, 0.0)))
