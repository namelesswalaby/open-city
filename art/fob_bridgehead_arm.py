"""Closed boom. Post center X=-1.95, hinge X=-1.75 at Y=0.95. Both states use a 4.05 m arm."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_build as kit
from fob_bridgehead_build import BONE, GOLD, INK, SLATE, STEEL, stamp


def paint(p):
    p.lens("tip", "#ff2717")
    r = p.add("cabinet", 0.62, 1.04, 202, GOLD)
    r.fill(SLATE, r.box(0.04, 0.06, 0.58, 0.71))
    r.raised(0.04, 0.06, 0.58, 0.71, 0.018, sunk=True)
    stamp(r, "04", 0.31, 0.48, 0.31, 0.22)
    r.fill(INK, r.box(0.14, 0.14, 0.48, 0.29) * (r.Y % 0.032 < 0.016))
    kit.bolts(r, 0.08, 0.016)
    r = p.add("tape", 3.85, 0.19, 111, BONE)
    r.fill(kit.RED, (r.X - 0.63 * r.Y) % 0.64 < 0.31)
    r.shade((r.Y < 0.015) | (r.Y > 0.177), INK, 0.6)
    r.fill("#b6b4a1", r.noise(0.036, 0.015) > 0.78, 0.74)
    r = p.add("hub", 0.27, 0.27, 298, SLATE)
    for radius, c in ((0.127, INK), (0.103, STEEL), (0.07, INK), (0.041, GOLD)):
        r.fill(c, r.oval(0.135, 0.135, radius, radius))
    kit.bolts(r, 0.024, 0.014)


def model(m, up=False):
    b = m.box
    x = 0 if up else -1.95
    b("rim", x - 0.35, x + 0.35, 0, 0.1, -0.25, 0.25, sides="NSEWU")
    b("gold", x - 0.31, x + 0.31, 0.1, 1.14, -0.22, 0.055,
      faces={"S": "cabinet", "N": "cabinet"}, sides="NSEW")
    b("rim", x - 0.335, x + 0.335, 1.14, 1.2, -0.24, 0.07)
    # Rotate the whole beam, including the UVs, 90 degrees around the axle.
    start = len(m.out.quads)
    hit_start = len(m.solid.quads)
    pivot = x + 0.2
    b("steel", pivot, pivot + 3.85, 0.855, 1.045, 0.075, 0.195,
      faces={"S": "tape", "N": "tape"}, sides="NSUD")
    b("tip", pivot + 3.85, pivot + 4.05, 0.84, 1.06, 0.055, 0.215, sides="NSEUD")
    if not m.far:
        b("rim", pivot + 3.79, pivot + 3.85, 0.84, 1.06, 0.055, 0.215, sides="NSWUD")
        b("gold", pivot, pivot + 0.36, 0.838, 1.062, 0.06, 0.21, sides="NSEUD")
    if up:
        for skin, i in ((m.out, start), (m.solid, hit_start)):
            for points, _, _, _ in skin.quads[i:]:
                points[:] = [(pivot - (v - 0.95), 0.95 + u - pivot, z) for u, v, z in points]
    b("slate", pivot - 0.135, pivot + 0.135, 0.815, 1.085, 0.055, 0.245, faces={"S": "hub"})


if __name__ == "__main__":
    kit.build(__file__, 904, paint, model, (512, 384))
