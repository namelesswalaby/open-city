"""Inspection desk W-04. Level entrance at x=2.1. Three open sight lines across the lanes."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_build as kit
from fob_bridgehead_build import BONE, GOLD, INK, SLATE, STEEL, stamp


def paint(p):
    p.lens()
    r = p.concrete("base", 4.7, 1.12, 80)
    for x in (0.24, 1.57, 3.13, 4.46):
        for y in (0.24, 0.91):
            r.fill("#605f54", r.oval(x, y, 0.029, 0.029))
            r.drip(x, y, 0.2, 0.04)
    r.fill(SLATE, r.box(0, 0.41, 4.7, 0.8))
    r.fill(GOLD, r.box(0, 0.32, 4.7, 0.38))
    stamp(r, "INSPECTION", 2.35, 0.61, 2.75, 0.265)
    r = p.add("header", 6.6, 0.86, 98, SLATE)
    r.shade(r.X % 1.1 < 0.022, INK, 0.75)
    r.fill(GOLD, r.box(4.67, 0, 6.16, 0.86))
    stamp(r, "TOADHOP", 2.34, 0.43, 3.64, 0.57)
    stamp(r, "04", 5.415, 0.43, 1.1, 0.57, INK)
    kit.bolts(r, 0.105, 0.038)
    r = p.add("ribbed", 4.2, 3.6, 46, "#728073")
    rib = r.X % 0.34
    r.shade(rib < 0.06, INK, 0.62)
    r.light((rib > 0.06) & (rib < 0.09), BONE, 0.55)
    r.shade(r.Y < 0.24, INK, 0.73)
    r = p.add("roof", 7, 5, 38, STEEL)
    r.shade(r.X % 0.48 < 0.04, INK, 0.65)
    r.shade(r.Y % 2.5 < 0.05, INK, 0.42)
    r = p.add("far windows", 4.2, 3.6, 49, SLATE)
    r.fill("#a7a597", r.Y < 1.12)
    r.fill(GOLD, r.box(0, 0.32, 4.2, 0.4))
    kit.op.window(r, 0.3, 1.12, 3.9, 2.74, blinds=(0.1,)*4, frame=INK, trim=STEEL, glow=0)
    p.sheet.lamps.clear()
    p.night[r] = lambda x, y: (((y > 1.22) & (y < 2.63) & (x > 0.4) & (x < 3.8)
                               & ((x - 0.3) % 0.9 > 0.08))[:, :, None] * kit.op.rgb("#8bb3c8"))
    r = p.concrete("floor", 6, 4, 29)
    r.shade((r.X % 0.6 < 0.025) | (r.Y % 0.6 < 0.025), INK, 0.45)
    r = p.add("desk", 3.45, 0.78, 84, "#817967")
    for x in (0.47, 2.87, 2.93):
        r.fill(BONE, r.box(x, 0.17, x + 0.28, 0.6))
        r.fill(INK, r.box(x + 0.035, 0.21, x + 0.23, 0.56) * (r.Y % 0.05 < 0.013))
    r = p.add("screen", 0.58, 0.36, 162, INK)
    r.fill("#85d8cd", r.box(0.07, 0.06, 0.41, 0.3) * (r.Y % 0.05 < 0.015))
    r.fill(GOLD, r.box(0.46, 0.06, 0.53, 0.3))
    kit.bolts(r, 0.025, 0.012)


def model(m):
    b = m.box
    b("slate", -3.5, 3.5, 3.6, 4, -2.5, 2.5, faces={"U": "roof"})
    b("ribbed", -3.3, 3.3, 0, 3.6, -2.2, -2.0, sides="NSEW")
    b("slate", -3.3, 3.3, 2.74, 3.6, 2, 2.2, faces={"S": "header"}, sides="NSEWD")
    b("slate", 1.4, 2.8, 2.35, 2.74, 2, 2.2, sides="NSD")
    b("slate", 2.8, 3.3, 0, 2.74, 2, 2.2, sides="NSEW")
    if m.far:
        for x in (-3.3, 3.1):
            b("far windows", x, x + 0.2, 0, 3.6, -2, 2, sides="EW")
        b("far windows", -3.3, 1.4, 0, 2.74, 2, 2.2, sides="NSEW")
        return

    # A low concrete wall and a rigid steel band wrap three sides. Thin
    # collision panes close the windows, leaving the door as the only route.
    b("base", -3.3, 1.4, 0, 1.12, 2, 2.2, sides="NSEWU")
    b("steel", -3.3, 1.4, 1.12, 1.19, 1.95, 2.34)
    for x in (-3.3, 0.98):
        b("slate", x, x + 0.42, 1.12, 2.74, 2, 2.2, sides="NSEW")
    for x in (-1.94, -0.99, -0.04):
        b("rim", x, x + 0.065, 1.19, 2.74, 2.07, 2.16, sides="NSEW", hit=False)
    pane = m.p["rim"].uv()
    m.solid.box(-2.88, 0.98, 1.12, 2.74, 2.09, 2.13, pane)
    for x in (-3.3, 3.1):
        b("base", x, x + 0.2, 0, 1.12, -2, 2, sides="EWU")
        b("slate", x, x + 0.2, 2.74, 3.6, -2, 2, sides="EWD")
        b("steel", x - 0.05, x + 0.25, 1.12, 1.19, -2, 2)
        for z in (-2, 1.6):
            b("slate", x, x + 0.2, 1.12, 2.74, z, z + 0.4, sides="NSEW")
        for z in (-0.82, -0.03, 0.76):
            b("rim", x + 0.06, x + 0.14, 1.19, 2.74, z, z + 0.06, sides="NSEW", hit=False)
        m.solid.box(x + 0.08, x + 0.12, 1.12, 2.74, -1.6, 1.6, pane)
    for x in (1.32, 2.8):
        b("gold", x, x + 0.08, 0, 2.35, 2.2, 2.24, sides="SEW", hit=False)
    b("rim", 1.2, 3, 2.4, 2.52, 2.2, 2.48, faces={"D": "light", "S": "light"})
    # The room can be hidden independently. The ground carries the walker.
    m.room.up(-3.1, 3.1, -2, 2, 0.015, m.p["floor"].uv())
    b("slate", -2.42, 0.86, 0.015, 0.97, 1.06, 1.72, sides="NSEW", room=True)
    b("steel", -2.5, 0.95, 0.97, 1.05, 1, 1.78, faces={"U": "desk"}, room=True)
    b("rim", -1.1, -0.98, 1.05, 1.25, 1.4, 1.49, room=True, hit=False)
    b("rim", -1.33, -0.75, 1.21, 1.57, 1.4, 1.48, faces={"N": "screen"}, room=True, hit=False)
    for x in (-1.45, 1.45):
        b("steel", x - 0.12, x + 0.12, 3.49, 3.6, -1.35, 1.35, room=True,
          faces={"D": "light"}, sides="NSEWD", hit=False)


if __name__ == "__main__":
    kit.build(__file__, 901, paint, model, (768, 768))
