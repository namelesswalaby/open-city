"""Bridgehead, looking along -Z. Road center X=0, lanes to +/-7, walks to +/-11.
The boom stands open. The booth and its inspection island move together independently.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_toadhop_build as kit
from oc_painter import Skin

import oc_painter as op


def paint(s, night):
    steel, rim, lens = kit.hardware(s, night)
    booth = kit.cladding(s, "inspection booth", 2.5, 2.8, kit.SAND, 94)
    kit.glass(booth, night, 0.17, 1.15, 2.33, 2.46, 3)
    booth.fill(kit.SLATE, booth.box(0, 0.08, 2.5, 0.87))
    kit.stencil(booth, "W-04", 1.25, 0.48, 1.47, 0.43)
    door = kit.cladding(s, "staff entrance", 2.5, 2.8, kit.SAND, 70)
    op.door(door, 0.7, 0, 1.8, 2.22, kit.SLATE, glass=False)
    base = kit.concrete(s, "island", 3, 0.34, 85)
    kit.hazard(base, 0.08, 0.05, 2.84, 0.24)
    post = kit.patch(s, "columns", 0.48, 5.3, 64, kit.SLATE)
    kit.hazard(post, 0, 0.65, 0.48, 0.56)
    for y in (0.22, 1.46, 4.88):
        kit.bolts(post, 0.065, 0.415, y, 0.04)
    panel = kit.patch(s, "overhead legend", 7.2, 1.12, 92, kit.SLATE)
    panel.raised(0, 0, 7.2, 1.12, 0.045)
    kit.stencil(panel, "TOADHOP", 2.62, 0.59, 4.6, 0.66)
    panel.fill(kit.YELLOW, panel.box(5.22, 0.06, 7.13, 1.06))
    kit.stencil(panel, "04", 6.16, 0.57, 1.52, 0.76, kit.DARK)
    boom = kit.patch(s, "reflective boom", 0.16, 3.96, 81, kit.WHITE)
    boom.fill("#ac3e2d", (boom.Y + boom.X * 0.65) % 0.65 < 0.31)
    deck = kit.concrete(s, "walkway", 3, 6, 33)
    return steel, rim, lens, booth, door, base, post, panel, boom, deck


def model(s, parts, far):
    steel, rim, lens, booth, door, base, post, panel, boom, deck = [r.uv() for r in parts]
    frame, island = Skin(s), Skin(s)
    for x in (-11.5, 11.5):
        w = 0.4 if far else 0.24
        frame.box(x - w, x + w, 0 if far else 0.6, 5.36, -0.38, 0.38, post, "NSEW")
        if not far:
            frame.box(x - 0.4, x + 0.4, 0, 0.66, -0.86, 0.86, deck, uvs={"S": base, "N": base})
            for d in (-0.32, 0.32):
                kit.beam(frame, (x, 4.8, d), (x * 0.77, 5.42, d), 0.15, steel)
    frame.box(-12, 12, 5.28, 5.51, -0.43, 0.43, rim, "NSUD" if far else "NSEWUD")
    frame.box(-12, 12, 6.28, 6.5, -0.43, 0.43, rim, "NSUD" if far else "NSEWUD")
    if far:
        for side in (-1, 1):
            for i in range(3):
                x, z = side * (3.55 + i * 2.8), side * (6.35 + i * 2.8)
                a, b = (5.49, 6.28) if i % 2 == 0 else (6.28, 5.49)
                brace = [(x, a - 0.1, 0), (z, b - 0.1, 0), (z, b + 0.1, 0), (x, a + 0.1, 0)]
                frame.quad(brace, steel)
                frame.quad(brace[::-1], steel)
    else:
        for i in range(16):
            x = 1.48 * (i - 8)
            a, b = (5.42, 6.39) if i % 2 == 0 else (6.39, 5.42)
            kit.beam(frame, (x, a, 0), (x + 1.48, b, 0), 0.14, steel)
    frame.box(-3.6, 3.6, 5.33, 6.45, -0.51, 0.51, rim, "NS" if far else "NSEWUD", uvs={"S": panel, "N": panel})
    if not far:
        for x in (-5.25, -1.75, 1.75, 5.25):
            frame.box(x - 0.53, x + 0.53, 5.09, 5.28, -0.36, 0.36, steel, "NSEWD", {"D": lens})
    island.box(12, 15, 0, 0.34, -3, 3, base, "NSEWU", {"U": deck, "E": rim, "W": rim})
    island.box(12.25, 14.75, 0.34, 3.14, -1.55, 1.15, booth, "NSEW", {"E": door})
    island.box(12, 15, 3.14, 3.36, -1.84, 1.44, rim)
    island.box(12.26, 12.42, 1.1 if not far else 0.34, 5.06, 2.14, 2.3, boom, "NSEWU")
    if not far:
        # The booth and both post shoes sit outside the 22 m through route.
        boxes = [(-12, 12, 5.28, 6.5, -0.43, 0.43),
                 (12, 15, 0, 0.34, -3, 3),
                 (12.25, 14.75, 0.34, 3.14, -1.55, 1.15),
                 (12, 15, 3.14, 3.36, -1.84, 1.44),
                 (12.12, 12.58, 0.34, 1.42, 1.93, 2.49),
                 (12.26, 12.42, 1.42, 5.06, 2.14, 2.3)]
        for x in (-11.5, 11.5):
            boxes.append((x - 0.4, x + 0.4, 0, 0.66, -0.86, 0.86))
            boxes.append((x - 0.24, x + 0.24, 0.66, 5.28, -0.38, 0.38))
        kit.solid(boxes)
        island.box(12.12, 12.58, 0.34, 1.42, 1.93, 2.49, steel, "NSEWU")
        island.box(12.04, 12.26, 1.28, 1.39, -1.49, 1.1, rim)
        for x in (13.15, 14.45):
            island.box(x - 0.085, x + 0.085, 0.34, 1.2, 2.41, 2.58, post, "NSEWU")
    return {"": frame, "_booth_island": island}


if __name__ == "__main__":
    kit.build(__file__, "Toadhop Bridgehead", [27, 6.5, 6], 17000, 413, (768, 512), paint, model)
