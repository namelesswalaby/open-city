"""Four precast panels per span. Half posts join at the repeat."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_perimeter_build as kit
from oc_painter import Skin


def paint(s, night):
    steel, rim, _ = kit.hardware(s, {})
    panel = kit.slab(s, 2.5)
    kit.stencil(panel, "W", 0.48, 1.48, 0.29, 0.32)
    return panel, steel, rim


def model(s, parts, far):
    panel, steel, rim = [r.uv() for r in parts]
    k = Skin(s)
    for i in range(4):
        x = -5 + 2.5 * i
        k.box(x, x + 2.5, 0, 4.84, -0.22, 0.22, panel, "NS")
    k.box(-5, 5, 0, 4.84, -0.22, 0.22, steel, "EW")
    cap = (-5, 5, 4.84, 5, -0.3, 0.3)
    k.box(*cap, rim)
    if not far:
        boxes = [cap, (-5, 5, 0, 4.84, -0.22, 0.22)]
        for x in (-5, -2.5, 0, 2.5, 5):
            post = (max(-5, x - 0.09), min(5, x + 0.09), 0, 4.84, -0.28, 0.28)
            k.box(*post, steel, "NSEW")
            boxes.append(post)
        kit.solid(boxes)
    return k


kit.build(__file__, "Perimeter wall", 71, (512, 512), paint, model)
