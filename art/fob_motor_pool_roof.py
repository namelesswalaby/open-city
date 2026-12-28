"""Clear-span service canopy, with knee braces outside both truck bays."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_perimeter_build as kit
from oc_painter import Skin


def paint(s, night):
    steel, rim, _ = kit.hardware(s, {})
    roof = kit.cladding(s, "standing seam", 12, 8, "#6e796c", 28)
    post = kit.patch(s, "column", 0.32, 4.3, 94, kit.SLATE)
    kit.hazard(post, 0, 0.6, 0.32, 0.54)
    fascia = kit.patch(s, "bay markers", 12, 0.3, 38, kit.SLATE)
    for x, label in ((3, "01"), (9, "02")):
        fascia.fill(kit.YELLOW, fascia.box(x - 0.48, 0, x + 0.48, 0.3))
        kit.stencil(fascia, label, x, 0.15, 0.5, 0.26, kit.DARK)
    return steel, rim, roof, post, fascia


def model(s, parts, far):
    steel, rim, roof, post, fascia = [r.uv() for r in parts]
    k = Skin(s)
    canopy = (-6, 6, 4.3, 4.6, -4, 4)
    boxes = [canopy]
    k.box(*canopy, rim, uvs={"U": roof, "S": fascia, "N": fascia})
    for x in (-5.6, 5.6):
        for z in (-3.6, 3.6):
            column = (x - 0.16, x + 0.16, 0, 4.3, z - 0.16, z + 0.16)
            k.box(*column, post, "NSEW")
            boxes.append(column)
            if not far:
                shoe = (x - 0.3, x + 0.3, 0, 0.36, z - 0.3, z + 0.3)
                k.box(*shoe, steel, "NSEWU")
                boxes.append(shoe)
                kit.beam(k, (x, 3.18, z), (x, 4.26, z * 0.62), 0.16, steel)
    for z in (-3.6, 3.6):
        girder = (-5.84, 5.84, 4.04, 4.3, z - 0.21, z + 0.21)
        k.box(*girder, steel, "NSEWD")
        boxes.append(girder)
    if not far:
        for x in range(-5, 6, 2):
            k.box(x - 0.06, x + 0.06, 4.18, 4.3, -3.39, 3.39, steel, "NSEWD")
        kit.solid(boxes)
    return k


kit.build(__file__, "Motor pool roof", 75, (512, 512), paint, model)
