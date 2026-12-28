"""Open truss, forward-facing segmented reflector and equipment cabinet."""
from math import cos, sin, pi
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_perimeter_build as kit
from oc_painter import Skin


def paint(s, night):
    steel, rim, _ = kit.hardware(s, {})
    dish = kit.patch(s, "reflector", 1, 1, 150, "#d8d8c9")
    dish.shade(dish.X < 0.025, kit.SLATE, 0.4)
    dish.shade(dish.Y > 0.96, kit.DARK, 0.4)
    red = kit.patch(s, "beacon", 0.3, 0.3, 180, "#f32318")
    night[red] = lambda x, y: kit.op.rgb("#ff160a")
    cab = kit.patch(s, "receiver", 1.4, 1.6, 128, "#606c58")
    cab.raised(0.06, 0.08, 1.34, 1.5, 0.035)
    for i in range(9):
        y = 0.2 + 0.055 * i
        cab.fill(kit.DARK, cab.box(0.22, y, 1.16, y + 0.03))
    kit.stencil(cab, "RX", 0.7, 1.15, 0.58, 0.32)
    kit.hazard(cab, 0.16, 0.78, 1.08, 0.14)
    return steel, rim, dish, red, cab


def model(s, parts, far):
    steel, rim, dish, red, cab = [r.uv() for r in parts]
    k = Skin(s)
    cabinet = (-0.7, 0.7, 0, 1.6, 0.66, 1.5)
    lamp = (-0.16, 0.16, 13.68, 14, -0.16, 0.16)
    stem = (-0.12, 0.12, 10.4, 13.68, -0.12, 0.12)
    boxes = [cabinet, lamp, stem]
    k.box(*cabinet, rim, "NSEWU", {"S": cab})
    k.box(*lamp, red, "NSEWU")
    k.box(*stem, steel, "NSEW")
    for x in (-0.84, 0.84):
        for z in (-0.84, 0.84):
            leg = (x - 0.08, x + 0.08, 0, 10.4, z - 0.08, z + 0.08)
            k.box(*leg, rim, "NSEW")
            boxes.append(leg)
        for i in range(2 if far else 6):
            h = 5 if far else 1.67
            y = 0.2 + i * h
            d = 0.84 * (-1)**i
            if far:
                q = [(d, y, x), (d, y + 0.24, x), (-d, y + h, x), (-d, y + h - 0.24, x)]
                k.quad(q if d*x > 0 else q[::-1], steel)
                k.quad([(c, b, a) for a, b, c in (q if d*x < 0 else q[::-1])], steel)
            else:
                kit.beam(k, (x, y, d), (x, y + h, -d), 0.1, steel)
                kit.beam(k, (d, y, x), (-d, y + h, x), 0.1, steel)
    deck = (-1, 1, 10.34, 10.5, -1.5, 1)
    boxes.append(deck)
    k.box(*deck, rim, "UD" if far else "NSEWUD")
    # Strips across the dish, with a concave center and a darker back.
    count = 5 if far else 12
    def point(i, side):
        a = pi * i / count
        x = -1.5 * cos(a)
        return (x, 12 + side * max(0.025, 1.5 * sin(a)), 0.12 + 0.22 * x*x)

    for i in range(count):
        q = [point(i, -1), point(i + 1, -1), point(i + 1, 1), point(i, 1)]
        k.quad(q, dish)
        k.quad([(x, y, z - 0.022) for x, y, z in q[::-1]], steel)
    if not far:
        for i in range(6):
            x = i * 0.5 - 1.25
            h = (2.25 - x*x)**0.5
            z = 0.12 + 0.22 * x*x
            boxes.append((x - 0.25, x + 0.25, 12 - h, 12 + h, z - 0.09, z + 0.09))
        for b in [(-0.05, 0.05, 11.95, 12.05, 0.1, 1.24),
                  (-0.16, 0.16, 11.84, 12.16, 1.24, 1.48)]:
            k.box(*b, rim)
            boxes.append(b)
        kit.solid(boxes)
    return k


kit.build(__file__, "Radar mast", 74, (512, 512), paint, model)
