"""Marsh overlook. Trail at +Z, floor at 1.5 m, 2 m between entrance posts."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w


def paint(p):
    w.timber(p)
    r = p.add("planks", 7, 5, 62, "#b7966e")
    r.mottle(0.76, 0.022, 0.28)
    for i in range(25):
        y = i * 0.2
        r.fill(["#704628", "#d8c7a4", "#dba559"][i % 3], r.box(0, y, 7, y + 0.2), 0.23)
        r.fill(w.INK, r.box(0, y, 7, y + 0.018))
        r.light(r.box(0, y + 0.018, 7, y + 0.037), w.BONE, 0.48)
        x = (1.95, 3.5, 5.05)[i % 3]
        r.fill(w.INK, r.box(x, y, x + 0.02, y + 0.2))
        for u in (0.12, x - 0.07, x + 0.07, 6.88):
            for v in (0.055, 0.16):
                r.fill(w.INK, r.oval(u, y + v, 0.023, 0.023))
    r.shade(w.op.ramp(abs(r.X - 3.5), 2.9, 3.5), "#344235", 0.54)


def model(m):
    m.box("beam", -3.5, 3.5, 1.28, 1.5, -2.5, 2.5, faces={"U": "planks"}, solid=True)
    for s in (-1, 1):
        for z in (-2.4, 2.4):
            x = s * 3.4
            m.box("pile", x - 0.096, x + 0.096, 0, 2.48, z - 0.096, z + 0.096, sides="NSEW", solid=True)
            if not m.far:
                m.beam("beam", (x, 0.56, z), (s * 2.48, 1.29, z), 0.13, 0.16, solid=True)
        x = s * 1.09
        m.box("pile", x - 0.09, x + 0.09, 0, 2.48, 2.31, 2.49, sides="NSEW", solid=True)
        if not m.far:
            for x, z in ((s * 3.4, 0), (s * 1.09, -2.4)):
                m.box("pile", x - 0.09, x + 0.09, 0, 2.48, z - 0.09, z + 0.09, sides="NSEW", solid=True)
            m.box("beam", s * 1.09 - 0.11, s * 1.09 + 0.11, 1.08, 1.28, -2.5, 2.5, solid=True)
    for y in ([2.48] if m.far else [1.87, 2.17, 2.48]):
        key = "rail" if y == 2.48 else "worn"
        h = 0.12 if y == 2.48 else 0.09
        d = 0 if y == 2.48 else 0.052
        m.box(key, -3.5 + d, 3.5 - d, y, y + h, -2.5 + d, -2.3 - d, sides="NSUD" if m.far else "NSEWUD")
        for s in (-1, 1):
            a, b = sorted((s * (1 + d), s * (3.5 - d)))
            m.box(key, a, b, y, y + h, 2.3 + d, 2.5 - d, sides="NSUD" if m.far else "NSEWUD")
            a, b = sorted((s * (3.3 + d), s * (3.5 - d)))
            m.box(key, a, b, y, y + h, -2.3, 2.3, sides="EWUD")
    # The rails stop a body even between crosspieces. Preserve the open space below the deck.
    m.hit(-3.5, 3.5, 1.5, 2.6, -2.5, -2.3)
    for a, b in ((-3.5, -1), (1, 3.5)):
        m.hit(a, b, 1.5, 2.6, 2.3, 2.5)
    for x in (-3.5, 3.3):
        m.hit(x, x + 0.2, 1.5, 2.6, -2.3, 2.3)


if __name__ == "__main__":
    w.build(__file__, 831, paint, model, (512, 640))
