"""B-12 command hut. One continuous roof plane, with the standing seams in the paint."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_toadhop_build as kit
from oc_painter import Skin

import numpy as np
import oc_painter as op


def paint(s, night):
    steel, rim, lens = kit.hardware(s, night)
    walls = []
    for name in ("entry side", "bunk side"):
        r = kit.cladding(s, name, 13.6, 2.96, kit.SAND, 54)
        r.fill("#727455", r.box(0, 0, 13.6, 0.74), 0.84)
        for x in (1.62, 5.54, 8.16, 10.72):
            kit.glass(r, night, x - 0.87, 1.1, x + 0.87, 2.32, 2)
        if name == "entry side":
            op.door(r, 3.14, 0, 4.26, 2.29, kit.SLATE, glass=False)
            kit.stencil(r, "B-12", 3.7, 1.61, 0.84, 0.31)
            r.fill(kit.SLATE, r.box(4.33, 1.61, 4.54, 1.93))
            r.fill(kit.YELLOW, r.box(4.36, 1.83, 4.51, 1.88))
        else:
            kit.glass(r, night, 3.02, 1.1, 4.24, 2.32, 2)
        walls.append(r)
    end = kit.cladding(s, "end wall", 5.6, 2.96, "#747b5d", 64)
    end.fill(kit.SLATE, end.box(0, 0.32, 5.6, 1.64))
    kit.stencil(end, "B-12", 2.8, 0.98, 3.1, 0.94)
    end.fill(kit.YELLOW, end.box(0, 0.22, 5.6, 0.31))
    roof = kit.patch(s, "sealed roof", 14, 6, 35, "#687576")
    f = roof.X % 0.35
    roof.shade(f < 0.043, kit.DARK, 0.75)
    roof.light((f > 0.043) & (f < 0.07), kit.WHITE, 0.39)
    for y in (0.14, 3, 5.86):
        roof.shade(abs(roof.Y - y) < 0.032, kit.DARK, 0.58)
    ac = kit.patch(s, "condenser", 1.16, 0.78, 144, "#c3c5b4")
    ac.raised(0.02, 0.02, 1.14, 0.76, 0.028)
    ac.fill(kit.DARK, ac.oval(0.42, 0.39, 0.32, 0.32))
    a = np.arctan2(ac.Y - 0.39, ac.X - 0.42)
    ac.fill(kit.STEEL, ac.oval(0.42, 0.39, 0.29, 0.29) * (np.cos(5 * a) > 0.15))
    ac.fill("#989d90", ac.oval(0.42, 0.39, 0.09, 0.09))
    ac.fill(kit.DARK, ac.box(0.81, 0.16, 1.06, 0.63) * (ac.Y % 0.065 < 0.035))
    tread = kit.patch(s, "step nosing", 1.6, 0.3, 76, kit.STEEL)
    tread.fill(kit.YELLOW, tread.box(0, 0, 1.6, 0.065))
    return steel, rim, lens, *walls, end, roof, ac, tread


def model(s, parts, far):
    steel, rim, lens, front, back, end, roof, ac, tread = [r.uv() for r in parts]
    k = Skin(s)
    k.box(-6.8, 6.8, 0, 0.56, -3.3, 2.3, rim, "NSEWD")
    k.box(-6.8, 6.8, 0.56, 3.52, -3.3, 2.3, end, "NSEW", {"S": front, "N": back})
    k.box(-7, 7, 3.52, 3.8, -3.5, 2.5, rim, uvs={"U": roof})
    k.box(5.09, 6.25, 1.24, 2.02, 2.3, 2.83, steel, "SEWUD", {"S": ac})
    if far:
        k.box(-3.9, -2.3, 0, 0.54, 2.3, 3.5, steel, "SEWU")
    else:
        for x in (-6.76, -0.06, 6.76):
            for z in (-3.3, 2.3):
                k.box(x - 0.07, x + 0.07, 0, 3.52, z - 0.07, z + 0.07, rim, "NSEW")
        k.box(-3.76, -2.44, 2.99, 3.14, 2.3, 2.75, rim, "SEWUD", {"D": lens})
        for x in (5.25, 6.09):
            k.box(x - 0.045, x + 0.045, 1.16, 1.24, 2.3, 2.85, rim)
        k.box(6.31, 6.38, 0.48, 1.61, 2.31, 2.38, steel)
        k.box(6.25, 6.38, 1.56, 1.63, 2.31, 2.38, steel)
        boxes = [(-6.8, 6.8, 0, 3.52, -3.3, 2.3),
                 (-7, 7, 3.52, 3.8, -3.5, 2.5),
                 (5.09, 6.25, 1.24, 2.02, 2.3, 2.83)]
        for i in range(3):
            y, z = (i + 1) * 0.186, 3.5 - i * 0.32
            back_edge = 2.3 if i == 2 else z - 0.32
            k.box(-3.9, -2.3, y - 0.075, y, back_edge, z, steel, uvs={"U": tread})
            boxes.append((-3.9, -2.3, 0, y, back_edge, z))
        kit.solid(boxes)
        for x in (-3.87, -2.33):
            kit.beam(k, (x, 0.047, 3.47), (x, 0.475, 2.59), 0.09, rim)
            for y, z in ((1.08, 3.4), (1.46, 2.61)):
                k.box(x - 0.03, x + 0.03, 0, y, z - 0.03, z + 0.03, steel)
            kit.beam(k, (x, 1.08, 3.4), (x, 1.46, 2.61), 0.067, steel)
            k.box(x - 0.034, x + 0.034, 1.43, 1.49, 2.3, 2.61, steel)
    return {"": k}


if __name__ == "__main__":
    kit.build(__file__, "Toadhop Barracks", [14, 3.8, 7], 12000, 414, (1024, 768), paint, model)
