"""Flood salvage. A stripped washer, mismatched tires and a faded drum ahead of a tarped pile."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w


def paint(p):
    p.add("iron", 0.3, 0.3, 140, "#413b34")
    p.add("rubber", 0.4, 0.2, 140, "#343538")
    r = p.add("tread", 2.3, 0.18, 118, "#424142")
    r.shade((r.X + abs(r.Y - 0.09) * 0.7) % 0.09 < 0.025, "#140f12", 0.84)
    r.shade(r.Y % 0.06 < 0.016, w.INK, 0.78)
    r = p.add("oil", 2.2, 0.96, 104, "#487672")
    r.fill("#d6ad64", abs(r.Y - 0.51) < 0.14)
    r.fill(w.RUST, r.noise(0.19, 0.26) + 0.25 * (r.Y < 0.18) > 0.58)
    for v in (0.29, 0.71):
        r.shade(abs(r.Y - v) < 0.027, w.INK, 0.76)
        r.light(abs(r.Y - v - 0.022) < 0.007, w.BONE, 0.6)
    r = p.add("enamel", 0.8, 0.96, 128, "#d1cdb9")
    r.fill(w.RUST, (r.Y < 0.26) & (r.noise(0.15, 0.12) > 0.51))
    r.raised(0.08, 0.12, 0.72, 0.88, 0.027, sunk=True)
    r = p.add("washer", 0.8, 0.96, 244, "#dedbc7")
    r.fill("#4d5b57", r.Y > 0.79)
    r.raised(0.028, 0.815, 0.35, 0.941, 0.017, sunk=True)
    for x in (0.49, 0.595, 0.7):
        r.fill(w.INK, r.oval(x, 0.872, 0.051, 0.051))
        r.fill(w.BONE, r.oval(x, 0.883, 0.042, 0.042))
        r.fill(w.INK, r.line(x, 0.88, x + 0.015, 0.91, 0.009))
    for radius, color in ((0.32, "#867c6c"), (0.303, "#f0ead5"), (0.245, "#62645f"),
                          (0.224, "#181e24"), (0.173, "#303b41")):
        r.fill(color, r.oval(0.4, 0.415, radius, radius))
    r.fill("#738783", r.oval(0.33, 0.51, 0.084, 0.037), 0.68)
    r.fill(w.INK, r.box(0.655, 0.36, 0.697, 0.465))
    r.fill(w.RUST, r.noise(0.1, 0.09) + 0.26 * (r.Y < 0.16) > 0.74)
    for x in (0.21, 0.25, 0.73):
        r.drip(x, 0.8, 0.36, 0.037, w.RUST)
    r = p.add("cover", 2.6, 1.48, 122)
    w.tarp(r, "#477a97")
    r.fill("#b5b5a0", r.box(1.69, 0.25, 2.14, 0.53), 0.72)
    for x in (0.43, 2.29):
        r.fill("#40362d", abs(r.X - x) < 0.032)
        r.fill("#d5ac6a", abs(r.X - x) < 0.019)


def model(m):
    m.box("enamel", -1.5, -0.7, 0, 0.96, 0.15, 0.91, faces={"S": "washer"}, solid=True)
    if not m.far:
        m.box("iron", -1.47, -0.73, 0.96, 0.975, 0.17, 0.89)
        m.box("enamel", -1.49, -0.71, 0.975, 1.015, 0.15, 0.91)
        m.box("iron", -0.846, -0.803, 0.36, 0.465, 0.91, 0.958)
    x, z = 1.145, 0.48
    m.turn(x, z, 8 if m.far else 12, [(0, 0.355), (0.96, 0.355, "oil")])
    m.disk("iron", x, 0.96, z, 0.355, 8 if m.far else 12)
    m.drum_hit(x, z, 0.355, 0.96)
    if m.far:
        m.turn(-0.1, 0.61, 8, [(0, 0.39), (0.48, 0.39, "tread")])
        m.disk("rubber", -0.1, 0.48, 0.61, 0.39, 8)
    else:
        for x, z, y in ((-0.1, 0.61, 0), (0.025, 0.51, 0.24)):
            m.turn(x, z, 12, [(y, 0.336), (y + 0.04, 0.39, "rubber"), (y + 0.2, 0.39, "tread"),
                              (y + 0.24, 0.336, "rubber"), (y + 0.24, 0.19, "rubber"),
                              (y, 0.19, "rubber"), (y, 0.336, "rubber")])
            m.turn(x, z, 8, [(y, 0.38), (y + 0.24, 0.38, "iron")], True)
            m.disk("iron", x, y + 0.24, z, 0.38, 8, True)
    # A high box under the left side makes the sheet fall in uneven folds.
    ridge = [(-1.3, 0.88), (-0.98, 1.4), (-0.3, 1.37), (0.22, 1.12), (0.97, 1.16), (1.3, 0.62)]
    for (a, h), (b, k) in zip(ridge, ridge[1:]):
        for side, front, bottom in ((1, 0.02, 0.135), (-1, -0.9, -1)):
            pts = [(a, 0, bottom), (b, 0, bottom), (b, k, front), (a, h, front)]
            m.out.quad(pts[::side], m.p["cover"].uv(a + 1.3, 0, b + 1.3, 1.48))
        m.out.quad([(a, h, 0.02), (b, k, 0.02), (b, k, -0.9), (a, h, -0.9)],
                   m.p["cover"].uv(a + 1.3, 0, b + 1.3, 1.48))
        m.hit(a, b, 0, (h + k) / 2, -0.98, 0.1)
    for x, h in (ridge[0], ridge[-1]):
        pts = [(x, 0, 0.135), (x, 0, -1), (x, h, -0.9), (x, h, 0.02)]
        m.out.quad(pts if x > 0 else pts[::-1], m.p["cover"].uv())


if __name__ == "__main__":
    w.build(__file__, 834, paint, model, (512, 640))
