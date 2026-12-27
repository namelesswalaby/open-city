"""Three-meter precast divider. Sloping toe, narrow cap and two forklift pockets."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_toadhop_build as kit
from oc_painter import Skin


def paint(s, night):
    face = kit.concrete(s, "formed face", 3, 0.85, 154)
    kit.hazard(face, 0.07, 0.43, 2.86, 0.32)
    face.fill(kit.SLATE, face.box(1.08, 0.407, 1.92, 0.778))
    kit.stencil(face, "W-04", 1.5, 0.59, 0.68, 0.225)
    for x in (0.18, 0.94, 2.06, 2.82):
        face.fill("#514e47", face.oval(x, 0.3, 0.022, 0.022))
        face.drip(x, 0.3, 0.16, 0.04)
    for x in (0.55, 2.45):
        face.fill(kit.DARK, face.box(x - 0.15, 0, x + 0.15, 0.095))
    cap = kit.concrete(s, "cap", 3, 0.18, 122)
    for x in (0.72, 2.28):
        cap.fill(kit.DARK, cap.oval(x, 0.09, 0.055, 0.038))
    end = kit.concrete(s, "end", 0.6, 0.85, 105)
    end.shade(end.box(0.26, 0, 0.34, 0.85), kit.DARK, 0.55)
    return face, cap, end


def model(s, parts, far):
    face, cap, end = parts
    k = Skin(s)
    profile = [(0, 0.30), (0.12, 0.30), (0.35, 0.14), (0.81, 0.11), (0.85, 0.09)]
    if far:
        profile = [profile[i] for i in (0, 2, 4)]
    for (y, z), (h, d) in zip(profile, profile[1:]):
        for side in (-1, 1):
            x = side * 1.5
            k.quad([(-x, y, z * side), (x, y, z * side), (x, h, d * side), (-x, h, d * side)],
                   face.uv(0, y, 3, h))
            k.quad([(x, y, side * z), (x, y, -side * z), (x, h, -side * d), (x, h, side * d)],
                   end.uv(0, y, 0.6, h))
    k.up(-1.5, 1.5, -0.09, 0.09, 0.85, cap.uv())
    k.down(-1.5, 1.5, -0.30, 0.30, 0, end.uv())
    return {"": k}


if __name__ == "__main__":
    kit.build(__file__, "Toadhop Jersey Barrier", [3, 0.85, 0.6], 1450, 410, (512, 320), paint, model)
