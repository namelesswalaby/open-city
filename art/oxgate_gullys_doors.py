"""Oxgate's highway strip. The two glass leaves of Gully's front door, each hinged at its jamb.
They stand in the cafe's own metres (front +Z, zero on the ground at its middle), so the model goes at the cafe's place and
turn; mods/base/scripts/gullys_door.gd hangs it and swings it. The frame round them is in art/oxgate_gullys.py.

Run with:  python art/build.py oxgate_gullys_doors
Writes mods/base/models/oxgate_gullys_doors.glb and art/data/oxgate_gullys_doors.json.

They swing out, the way people leave, with the push bar inside and the pull outside: a real dining room this size does
(the International Building Code asks it of a room for fifty or more). The joint is at the leaf's outer face against the
jamb, so an open leaf stands clear of the frame. The finish gives the roles `chrome` and `glass` their look.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

HINGE_X = 0.835              # the jamb's inner face is at 0.84
SEAM = 0.01                  # from the middle to each leaf's edge
Z, THICK = 8.86, 0.06        # the leaves' middle, shut
Y0 = 0.08                    # the cafe's floor
FOOT, TOP = Y0 + 0.03, Y0 + 2.21       # over the threshold, under the head
STILE = 0.06

oc.reset()
frame, glass = oc.mat("chrome", "#afbdc2"), oc.mat("glass", "#253844")


def leaf(name, side):
    part = oc.Part(name, bl((side * HINGE_X, 0, Z + THICK / 2)))

    def box(x, y, z, w, h, d, material):
        part.box(bl((side * x, y, z)), (w, d, h), material)

    middle, tall = (FOOT + TOP) / 2, TOP - FOOT
    clear = HINGE_X - SEAM - 2 * STILE                                   # between the stiles
    cx = (HINGE_X + SEAM) / 2
    box(cx, middle, Z, clear, tall, .02, glass)
    for x in (SEAM + STILE / 2, HINGE_X - STILE / 2):
        box(x, middle, Z, STILE, tall, THICK, frame)                     # its stiles
    box(cx, FOOT + .12, Z, clear, .24, THICK, frame)                     # the kick rail
    box(cx, TOP - .04, Z, clear, .08, THICK, frame)                      # the top rail
    box(cx, Y0 + 1.02, Z - .07, .62, .04, .04, frame)                    # the push bar, inside
    for x in (cx - .28, cx + .28):
        box(x, Y0 + 1.02, Z - .04, .03, .04, .06, frame)
    box(SEAM + STILE / 2, Y0 + 1.10, Z + .075, .03, .40, .03, frame)     # the pull, outside
    for y in (.94, 1.26):
        box(SEAM + STILE / 2, Y0 + y, Z + .045, .03, .03, .04, frame)
    return part


record = oc.export("oxgate_gullys_doors", [leaf("leaf_w", -1), leaf("leaf_e", 1)],
                   notes="Oxgate's highway strip: the two glass leaves of Gully's front door, `leaf_w` and `leaf_e`, each with its "
                         "joint at its jamb, in the cafe's own metres. Hung and swung out by mods/base/scripts/gullys_door.gd. "
                         "Drawn only: the script's own box is what stops a body while they are shut.")
oc.preview("oxgate_gullys_doors", record["size_m"], shots=(("front", 25, 8), ("back", 205, 8)), middle=bl((0, 1.2, Z)))
