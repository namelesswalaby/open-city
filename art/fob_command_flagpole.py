"""Plain slate and olive field flag. Folded cloth flies toward +Z from a bolted pedestal."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_command_build as kit
import math
import numpy as np


def paint(p):
    r = p.add("cloth", 1.4, 1.02, 224, "#394d58")
    r.fill("#838759", r.Y < 0.46 + r.X * 0.17)
    r.light((r.X < 0.058) | (r.Y < 0.017) | (r.Y > 1.003) | (r.X > 1.38), kit.WHITE, 0.61)
    r.shade((r.X % 0.029 < 0.015) & (abs(r.Y - 0.03) < 0.006), kit.DARK, 0.68)
    r.shade(0.22 + 0.18 * np.sin(r.X * 14 + r.Y * 3), kit.DARK, 0.87)
    p.add("pole", 0.46, 3, 56, "#b5bab0")
    p.add("shoe", 0.5, 0.6, 77, kit.SLATE)
    p.add("rope", 0.1, 2, 42, kit.SAND)
    r = p.add("stone", 1.2, 0.32, 122, "#aba79a")
    r.mottle(0.016, 0.014, 0.18)
    r.raised(0, 0, 1.2, 0.32, 0.032)
    r = p.add("pad", 1.2, 1.2, 91, "#aba79a")
    r.mottle(0.023, 0.016, 0.21)


def model(m):
    m.box("stone", -0.6, 0.6, 0, 0.24, -1, 0.2, sides="NSEWU", faces={"U": "pad"})
    m.box("shoe", -0.23, 0.23, 0.24, 0.48, -0.63, -0.17, sides="NSEWU")
    if m.far:
        m.box("pole", -0.074, 0.074, 0.48, 9, -0.474, -0.326, sides="NSEWU")
    else:
        for x in (-0.17, 0.17):
            for z in (-0.57, -0.23):
                m.box("pole", x - 0.026, x + 0.026, 0.48, 0.54, z - 0.026, z + 0.026, sides="NSEWU")
        # Rotate the lathe from the common trailer axle to vertical.
        first = len(m.out.quads)
        kit.drum(m, 0, 0, [(0.48, 0.126), (1.24, 0.126), (1.3, 0.092),
                           (8.8, 0.057), (8.84, 0.096), (9, 0.058)], "pole", "shoe", solid=False)
        for pts, _, _, _ in m.out.quads[first:]:
            pts[:] = [(x, z, -0.4 - y) for x, y, z in pts]
        m.solid.quads.extend(m.out.quads[first:])
        m.box("shoe", -0.05, 0.05, 1.4, 1.58, -0.62, -0.47)
        m.box("rope", -0.014, 0.014, 1.56, 8.84, -0.577, -0.55, sides="NSEW", solid=False)
        m.box("shoe", -0.032, 0.032, 8.79, 8.86, -0.61, -0.4, solid=False)
    count = 4 if m.far else 12

    def edge(t, top):
        x = 0.14 * math.sin(t * 8.6) + t * (top - 0.5) * 0.12
        return (x, 7.71 + top * 1.02 - 0.16 * t + 0.055 * math.sin(t * 9), -0.36 + t * 1.36)

    for i in range(count):
        a, b = i / count, (i + 1) / count
        pts = [edge(a, 0), edge(b, 0), edge(b, 1), edge(a, 1)]
        uv = m.p["cloth"].uv(a * 1.4, 0, b * 1.4, 1.02)
        m.out.quad(pts, uv)
        m.out.quad(pts[::-1], (uv[0], uv[3], uv[2], uv[1]))


if __name__ == "__main__":
    kit.build(__file__, 456, paint, model, (512, 512))
