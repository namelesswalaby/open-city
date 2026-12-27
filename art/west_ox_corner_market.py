"""Oxbow Cash Market, a striped canvas shade over the barred displays and ice chest."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op

PLAN = w.Building(-4.85, 4.85, -3.82, 2.45, 0.16, 3.51, 1.34, 8, "#9d4534", "#c8b79a", "market")


def paint(p):
    PLAN.walls(p, [(-3.17, 2.46), (-0.67, 1.78), (3.44, 2.03)])
    w.tin(p.add("roof", 10, 6.63, 38), "#8c8270", 0.94)
    a = p.add("awning", 9.62, 1.65, 47, w.BONE)
    a.fill("#ac4734", (a.X % 0.74 < 0.37), 0.93)
    a.shade(a.noise(0.29, 1.6), "#88654c", 0.55)
    a.shade(a.X % 0.37 < 0.024, w.INK, 0.53)
    op.weather(a, 0.15, 0.45, 6)
    r = p.add("fascia", 9.94, 1.02, 90, "#dabd67")
    r.fill("#923528", r.box(0.04, 0.04, 9.9, 0.98))
    r.fill("#e9c983", r.box(0.09, 0.09, 9.85, 0.93))
    w.lettering(r, "OXBOW", "poster", 2.11, 0.52, 3.65, 0.71, "#8d281c")
    w.lettering(r, "CASH MARKET", "gothic", 6.93, 0.51, 5.43, 0.61, "#293834")
    op.weather(r, 0.10, 0.17, 5)
    r = p.add("freezer", 1.77, 1.17, 134, "#dadbd1")
    for x in (0.085, 0.93):
        r.raised(x, 0.12, x + 0.74, 1.09, 0.045, sunk=True)
        r.fill("#586766", r.box(x + 0.59, 0.3, x + 0.65, 0.56))
    w.lettering(r, "ICE", "slab", 0.88, 0.75, 1.35, 0.49, "#296482")
    op.weather(r, 0.13, 0.34)
    w.lettering(p["front"], "CASH ONLY", "gothic", 4.1, 0.5, 1.8, 0.26)


def model(m):
    PLAN.shell(m)
    PLAN.flat(m, 3.7)
    m.box("block", -4.98, 4.98, 0, 0.16, 2.45, 4, sides="SEWU")
    m.slope("awning", -4.81, 4.81, 2.45, 3.97, 2.97, 2.52, 0.055)
    m.box("awning", -4.81, 4.81, 2.29, 2.52, 3.935, 3.97, sides="SN")
    m.box("iron", -4.97, 4.97, 2.98, 4, 2.46, 2.73, faces={"S": "fascia"})
    m.box("ceiling", -4.51, -2.74, 0.16, 1.33, 2.52, 3.4, faces={"S": "freezer"})
    if not m.far:
        m.box("iron", -4.54, -2.71, 1.33, 1.385, 2.48, 3.43)
        # Steel grille stands clear of the emissive glass.
        for center, width in ((-3.17, 2.46), (-0.67, 1.78), (3.44, 2.03)):
            a, b = center - width / 2, center + width / 2
            for i in range(1, round(width / 0.24)):
                x = a + width * i / round(width / 0.24)
                m.box("iron", x - 0.021, x + 0.021, 0.89, 2.24, 2.46, 2.5, sides="NSEW", solid=False)
            for y in (1.15, 1.96):
                m.box("iron", a, b, y, y + 0.044, 2.5, 2.54, sides="NSUD", solid=False)
        for x in (-4.73, -1.75, 2.14, 4.73):
            m.box("iron", x - 0.037, x + 0.037, 2.37, 2.46, 2.45, 3.95)
        m.box("iron", -0.96, 0.35, 2.54, 2.63, 3.18, 3.41, faces={"D": "porch bulb"})


if __name__ == "__main__":
    w.build(__file__, 827, paint, model)
