"""Flush inset lights leave the full landing surface level."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_perimeter_build as kit
from oc_painter import Skin

import numpy as np


def lights(x, y):
    # Four recessed fixtures along each edge.
    a, b = abs(x - 8), abs(y - 8)
    return (np.maximum(a, b) - 7.58)**2 + (np.minimum(a, b) % 3.6 - 1.8)**2


def paint(s, night):
    r = kit.concrete(s, "landing deck", 16, 16, 56)
    x, y = abs(r.X - 8), abs(r.Y - 8)
    radius = np.sqrt(x*x + y*y)
    r.shade((x % 4 < 0.04) | (y % 4 < 0.04), kit.DARK, 0.7)
    r.shade(abs(radius - 3.8) < 0.21, kit.DARK, 0.13)
    wear = r.noise(0.06, 0.04) < 0.81
    r.fill(kit.YELLOW, (abs(radius - 6.3) < 0.21) & wear)
    r.fill(kit.WHITE, (x < 2.6) & (y < 3.5) & ((x > 1.36) | (y < 0.6)) & wear)
    r.fill(kit.WHITE, (np.maximum(x, y) > 7.05) & (np.maximum(x, y) < 7.18) & wear)
    d = lights(r.X, r.Y)
    r.fill(kit.DARK, d < 0.24**2)
    r.fill("#c5fff1", d < 0.15**2)
    night[r] = lambda x, y: (lights(x, y) < 0.15**2)[..., None] * kit.op.rgb("#54ffd7")
    edge = kit.patch(s, "slab edge", 16, 0.3, 40, "#797b76")
    edge.shade(edge.X % 4 < 0.05, kit.DARK, 0.6)
    return r, edge


def model(s, parts, far):
    deck, edge = [r.uv() for r in parts]
    k = Skin(s)
    pad = (-8, 8, 0, 0.3, -8, 8)
    k.box(*pad, edge, "NSEWU" if far else "NSEWUD", {"U": deck})
    if not far:
        kit.solid([pad])
    return k


kit.build(__file__, "Helipad", 76, (1024, 1024), paint, model)
