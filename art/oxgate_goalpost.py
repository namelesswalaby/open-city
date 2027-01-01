"""A football goalpost for Oxgate University's field: one padded post behind the end line, a gooseneck to the crossbar
(5.6 m wide, 3.05 m up) and two uprights to 9.1 m, in the yellow they are painted.

Run with:  python3 art/build.py oxgate_goalpost
Zero on the ground under the crossbar's middle; the field is +Z, the post stands 1.4 m behind (-Z). Solid: all of it, so that a ball comes back off the crossbar.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

oc.reset()
yellow = oc.mat("yellow", "#e5b82a", rough=0.55)
pad = oc.mat("pad", "#7d2a2a", rough=0.9)
b = Build("oxgate_goalpost")
b.first = yellow
b.beam((0, -0.4, -1.4), (0, 2.2, -1.4), 0.2, 0.2, yellow, solid=True)         # the post
b.box((0, 1.0, -1.4), (0.5, 2.0, 0.5), pad, solid=True)                       # its pad
b.beam((0, 2.15, -1.4), (0, 3.05, -0.55), 0.18, 0.18, yellow, solid=True)                 # the neck, up and forward
b.beam((0, 3.05, -0.6), (0, 3.05, 0.02), 0.18, 0.18, yellow, solid=True)
b.beam((-2.87, 3.05, 0), (2.87, 3.05, 0), 0.14, 0.14, yellow, solid=True)                 # the crossbar
for x in (-2.82, 2.82):
    b.beam((x, 3.0, 0), (x, 9.1, 0), 0.11, 0.11, yellow, solid=True)
b.done("A football goalpost: one padded post 1.4 m behind, a gooseneck, a 5.6 m crossbar 3.05 m up and two uprights to 9.1 m.",
       shots=(("front", 26, 10), ("back", 206, 10)), middle=bl((0.0, 4.5, 0.0)))
