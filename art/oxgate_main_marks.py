"""The white paint on Oxgate's Main Street, a block at a time: the kerb parking's marks
(docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_main_marks
Writes mods/base/models/oxgate_main_marks_<block>.glb and its record, for every block built.

A block's own paint lies under a road that is a way (core/ways.gd draws it 8 cm up), so these are a model, 2 cm over the road. The
marks are where the plan has them (tools/make_oxgate_main.py kerb_marks). No body: they are driven on. The crosswalks are not
here: the game paints them on the road's own top (core/ways.gd junction_paint_of), one set, as every street's.
Zero on the ground at the middle of the block, on Main's middle line. Measured the game's way (art/lib/oc_game.py).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
import make_oxgate_main as M

TOP = 0.10

for n, block in sorted(M.BLOCKS.items()):
    oc.reset()
    m = oc.mat("paint_white", "#dcdad2", rough=0.9)
    b = Build("oxgate_main_marks_%d" % n)
    b.first = m
    marks = M.kerb_marks(block["MID"])
    for side, xs in marks.items():
        s = 1 if side == "s" else -1
        for x in xs:
            b.box((x, TOP - 0.005, s * 5.7), (0.12, 0.01, 2.3), m)
    b.done("Oxgate, Main Street, block %d's white paint: %d kerb parking spaces' marks. No body. Zero on the ground, on Main's middle line." % (n, sum(len(v) - 1 for v in marks.values())),
           shots=(("top", 0, 60),), middle=bl((0, 0, 0)))
