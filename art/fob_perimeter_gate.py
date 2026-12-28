"""Four nested steel leaves slide behind the left return."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_perimeter_build as kit
from oc_painter import Skin


def paint(s, night):
    steel, rim, _ = kit.hardware(s, {})
    panel = kit.slab(s, 1.5)
    kit.stencil(panel, "STOP", 0.89, 1.72, 0.94, 0.4, kit.DARK)
    leaf = kit.cladding(s, "slider", 1.32, 4.58, "#505e58", 80)
    leaf.shade(leaf.X % 0.165 < 0.035, kit.DARK, 0.66)
    for y in (0.19, 3.96):
        kit.hazard(leaf, 0, y, 1.32, 0.37)
    kit.stencil(leaf, "W", 0.66, 2.5, 0.84, 1)
    kit.stencil(leaf, "KEEP CLEAR", 0.66, 1.72, 1.17, 0.25)
    for y in (0.1, 4.47):
        kit.bolts(leaf, 0.1, 1.22, y, 0.04)
    return steel, rim, panel, leaf


def model(s, parts, far):
    steel, rim, panel, leaf = [r.uv() for r in parts]
    k = Skin(s)
    boxes = []
    for x in (-4, 2.5):
        wall = (x, x + 1.5, 0, 5, -0.4, 0)
        k.box(*wall, steel, uvs={"N": panel, "S": panel})
        boxes.append(wall)
        if not far:
            k.box(x, x + 1.5, 4.84, 5, 0, 0.04, rim, "SEWUD")
    for i in range(1 if far else 4):
        z = 0.4 - 0.095 * i
        x = -2.5 - 0.05 * i
        k.box(x - 1.32, x, 0.08, 4.66, 0.03 if far else z - 0.08, z, rim, uvs={"S": leaf})
    latch = (2.5, 2.68, 0, 4.84, 0, 0.4)
    k.box(*latch, rim)
    if not far:
        boxes.extend([latch, (-3.97, -2.5, 0.08, 4.66, 0.03, 0.4)])
        for y in (0, 4.66):
            rail = (-4, -2.5, y, y + 0.08, 0, 0.4)
            k.box(*rail, steel)
            boxes.append(rail)
        kit.solid(boxes)
    return k


kit.build(__file__, "Open sliding gate", 72, (512, 512), paint, model)
