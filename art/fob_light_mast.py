"""Four floodlights on a stepped pole with a serviced base."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_perimeter_build as kit
from oc_painter import Skin


def paint(s, night):
    steel, rim, lens = kit.hardware(s, night)
    foot = kit.concrete(s, "foundation", 1.6, 0.38, 115)
    hatch = kit.patch(s, "disconnect", 0.5, 1.2, 190, "#667066")
    hatch.raised(0.05, 0.1, 0.45, 1.1, 0.025)
    kit.hazard(hatch, 0, 0.81, 0.5, 0.16)
    kit.stencil(hatch, "480 V", 0.25, 0.65, 0.35, 0.13)
    for y in (0.2, 0.25, 0.3, 0.35):
        hatch.fill(kit.DARK, hatch.box(0.1, y, 0.4, y + 0.024))
    return steel, rim, lens, foot, hatch


def model(s, parts, far):
    steel, rim, lens, foot, hatch = [r.uv() for r in parts]
    k = Skin(s)
    base = (-0.8, 0.8, 0, 0.38, -0.8, 0.8)
    pole = (-0.12, 0.12, 0.38, 11.88, -0.12, 0.12)
    k.box(*base, foot, "NSEWU")
    k.box(*pole, steel, "NSEWU")
    boxes = [base, pole]
    for y in (10.9, 11.5):
        bar = (-0.71, 0.71, y + 0.17, y + 0.33, -0.06, 0.2)
        k.box(*bar, steel)
        boxes.append(bar)
        for x in (-0.43, 0.43):
            head = (x - 0.37, x + 0.37, y, y + 0.5, 0.2, 0.54)
            k.box(*head, rim, "NSEWUD", {"S": lens})
            boxes.append(head)
            if not far:
                k.box(x - 0.37, x + 0.37, y + 0.46, y + 0.5, 0.54, 0.72, rim)
    if not far:
        for b in [(-0.25, 0.25, 0.38, 1.58, -0.25, 0.25),
                  (-0.18, 0.18, 1.58, 6, -0.18, 0.18)]:
            k.box(*b, rim, uvs={"S": hatch if b[3] < 2 else rim})
            boxes.append(b)
        kit.solid(boxes)
    return k


kit.build(__file__, "Floodlight mast", 73, (512, 256), paint, model)
