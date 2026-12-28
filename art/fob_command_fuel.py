"""Paired horizontal fuel tanks in a bunded tray with a metered pump and red fire point."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_command_build as kit
import numpy as np
import oc_painter as op


def paint(p):
    kit.hardware(p)
    r = p.add("concrete", 3, 0.32, 130, "#aca899")
    r.mottle(0.018, 0.014, 0.29)
    op.weather(r, 0.03, 0.11, 3)
    r = p.add("curb", 6, 0.32, 84, "#b1aca1")
    for x in (0.07, 4.58):
        kit.hazard(r, x, 0.05, 1.35, 0.22)
    kit.stencil(r, "NO SMOKING", 3, 0.165, 2.52, 0.22, kit.DARK)
    r = p.add("tray", 6, 5, 33, "#827e70")
    r.mottle(0.04, 0.04, 0.21)
    r.shade(r.noise(0.6, 0.7) > 0.57, "#302d27", 0.65)
    r = p.add("tank", 3.2, 6.5, 58, "#9c9e78")
    r.mottle(0.12, 0.83, 0.19)
    for x in (0.62, 2.58):
        r.fill(kit.SLATE, abs(r.X - x) < 0.083)
        r.fill(kit.STEEL, abs(r.X - x - 0.028) < 0.028)
        r.fill(kit.RUST, (abs(r.X - x) < 0.145) & (r.noise(0.08, 0.3) > 0.69), 0.63)
    r = p.add("end", 1.64, 1.64, 146, "#a3a47e")
    d = np.hypot(r.X - 0.82, r.Y - 0.82)
    r.fill(kit.SLATE, (d > 0.72) | (abs(r.Y - 0.82) < 0.23))
    r.fill(kit.YELLOW, (r.Y < 0.54) & (r.Y > 0.48))
    kit.stencil(r, "FUEL", 0.82, 0.82, 1.1, 0.31)
    r.fill(kit.DARK, r.oval(0.82, 0.3, 0.09, 0.09))
    r.drip(0.82, 0.3, 0.29, 0.09)
    r = p.add("pump", 0.7, 1.5, 175, "#c3993b")
    r.fill(kit.SLATE, r.box(0.04, 0.88, 0.66, 1.42))
    display = r.box(0.11, 1.1, 0.59, 1.33)
    r.fill("#c0dbb2", display)
    digits = kit.stencil(r, "035", 0.35, 1.21, 0.38, 0.16, kit.DARK)
    p.lit(r, "#8bb880", display * (1 - digits))
    for x in (0.17, 0.35, 0.53):
        r.fill(kit.RUST if x < 0.2 else kit.WHITE, r.oval(x, 0.99, 0.05, 0.05))
    kit.vent(r, 0.09, 0.14, 0.52, 0.4)
    r = p.add("fire point", 0.68, 1.4, 155, "#bd3826")
    r.raised(0.03, 0.04, 0.65, 1.35, 0.03)
    kit.stencil(r, "FIRE", 0.34, 1.14, 0.5, 0.19)
    r.fill(kit.DARK, r.box(0.11, 0.13, 0.57, 0.94))
    r.fill("#e24825", r.box(0.22, 0.16, 0.46, 0.74))
    r.fill(kit.WHITE, r.box(0.22, 0.43, 0.46, 0.6))
    r.fill(kit.STEEL, r.box(0.27, 0.74, 0.41, 0.86))
    r.fill(kit.WHITE, r.line(0.32, 0.84, 0.52, 0.89, 0.034))
    p.add("red", 0.4, 1.4, 70, "#a32d22")


def model(m):
    if m.far:
        m.box("concrete", -3, 3, 0, 0.32, -2.5, 2.5, sides="NSEWU", faces={"U": "tray", "S": "curb"})
    else:
        m.box("tray", -3, 3, 0, 0.1, -2.5, 2.5, sides="UD")
        for a, b in [(-3, -2.82), (2.82, 3)]:
            m.box("concrete", a, b, 0, 0.32, -2.32, 2.32, sides="EWU")
        for a, b in [(-2.5, -2.32), (2.32, 2.5)]:
            m.box("concrete", -3, 3, 0, 0.32, a, b, sides="NSEWU", faces={"S": "curb"} if a > 0 else {})
    for x in (-1.32, 1.32):
        rings = [(-2.1, 1.04), (1.1, 1.04)] if m.far else [
            (-2.1, 0.82), (-1.9, 1.04), (0.9, 1.04), (1.1, 0.82)]
        kit.drum(m, x, 1.38, rings, "tank", "end")
        m.box("rail", x - 0.19, x + 0.19, 2.31, 2.6, -1.25, -0.86, sides="NSU" if m.far else "NSEWU")
        if not m.far:
            for z in (-1.48, 0.48):
                m.box("steel", x - 0.59, x + 0.59, 0.1, 0.62, z - 0.11, z + 0.11, sides="NSEW")
    m.box("rail", -0.35, 0.35, 0.1, 1.6, 1.48, 2.12, sides="SEWU" if m.far else "NSEWU", faces={"S": "pump"})
    m.box("red", 1.87, 2.55, 0.1, 1.5, 1.76, 2.15, sides="SEWU" if m.far else "NSEWU", faces={"S": "fire point"})
    if not m.far:
        # Hose hangs in a loop beside the nozzle.
        for x in (-0.74, -0.44):
            m.box("rubber", x, x + 0.07, 0.42, 1.27, 1.83, 1.9, sides="NSEW")
        for y in (0.38, 1.27):
            m.box("rubber", -0.74, -0.34, y, y + 0.07, 1.83, 1.9, sides="NSUDW")


if __name__ == "__main__":
    kit.build(__file__, 454, paint, model, (768, 768))
