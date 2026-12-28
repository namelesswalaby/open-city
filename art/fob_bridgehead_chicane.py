"""Squat weave block. Cast chamfers, opposite chevrons and two recessed lifting eyes."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_build as kit
from fob_bridgehead_build import GOLD, INK, SLATE, STEEL, stamp


def paint(p):
    r = p.concrete("face", 3, 1, 152)
    band = r.box(0.046, 0.13, 2.954, 0.88)
    r.fill(INK, band)
    r.fill(GOLD, band * ((r.X - abs(r.Y - 0.505) * 0.82) % 0.72 < 0.35))
    r.fill("#aca799", band * (r.noise(0.025, 0.04) > 0.71), 0.87)
    for x in (0.13, 1.17, 1.83, 2.87):
        r.fill(INK, r.oval(x, 0.21, 0.028, 0.028))
        r.drip(x, 0.21, 0.18, 0.04)
    r = p.concrete("top", 3, 0.84, 116)
    for x in (0.61, 2.39):
        r.fill(INK, r.oval(x, 0.42, 0.098, 0.088))
        r.fill(STEEL, r.box(x - 0.015, 0.33, x + 0.015, 0.51))
    r = p.concrete("end", 1, 1, 137)
    r.fill(SLATE, r.box(0.11, 0.23, 0.89, 0.78))
    stamp(r, "04", 0.5, 0.505, 0.57, 0.35)


def model(m):
    face, end, cap = (m.p[key] for key in ("face", "end", "top"))
    profile = [(0, 1.46, 0.46), (0.06, 1.5, 0.5), (0.91, 1.5, 0.5), (1, 1.42, 0.42)]
    if m.far:
        profile = [(0, 1.5, 0.5)] + profile[2:]
    for (y, x, z), (h, u, v) in zip(profile, profile[1:]):
        for s in (-1, 1):
            m.out.quad([(-s*x, y, s*z), (s*x, y, s*z), (s*u, h, s*v), (-s*u, h, s*v)], face.uv(0, y, 3, h))
            m.out.quad([(s*x, y, s*z), (s*x, y, -s*z), (s*u, h, -s*v), (s*u, h, s*v)], end.uv(0, y, 1, h))
    m.out.up(-1.42, 1.42, -0.42, 0.42, 1, cap.uv())
    _, x, z = profile[0]
    m.out.down(-x, x, -z, z, 0, cap.uv())
    m.solid.quads.extend(m.out.quads)


if __name__ == "__main__":
    kit.build(__file__, 906, paint, model)
