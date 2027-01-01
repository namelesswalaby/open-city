"""What people on the street have in their hands for a moment (core/moves.gd, "props" in mods/base/figures/person.json): a paper
cup of coffee, a cigarette and a folding map of the city.

Run with:  python3 art/build.py carried_things
Nobody bumps into these: nothing is solid. The cup and the cigarette have zero where the fingers go round them, standing up
(+Y); the cigarette's lit end is up. The map has zero at its middle, 44 cm wide and 30 cm high, its face on +Z.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl


def cup():
    oc.reset()
    paper, sleeve, lid = oc.mat("paper", "#efece2", rough=0.8), oc.mat("sleeve", "#8a5c38", rough=0.95), oc.mat("lid", "#2c2623", rough=0.5)
    b = Build("carried_coffee_cup", solid_name=None)
    b.seen.lathe((0, 0), [(-0.06, 0.031), (0.06, 0.042)], 10, paper)
    b.seen.lathe((0, 0), [(-0.028, 0.0350), (-0.026, 0.0362), (0.020, 0.0403), (0.022, 0.0390)], 10, sleeve)
    b.seen.lathe((0, 0), [(0.056, 0.042), (0.058, 0.0455), (0.065, 0.0445), (0.067, 0.039), (0.073, 0.037)], 10, lid)
    b.box((0, 0.0735, 0.027), (0.014, 0.003, 0.006), paper)          # (the hole it is drunk from)
    b.done("A paper cup of coffee with a card sleeve and a dark lid, 13 cm high.", shots=(("front", 30, 20),), middle=bl((0, 0, 0)))


def cigarette():
    oc.reset()
    white, cork, ash, lit = oc.mat("paper", "#f3f0e6", rough=0.9), oc.mat("filter", "#c98b4c", rough=0.9), oc.mat("ash", "#77716b", rough=1.0), oc.mat("lit", "#e2501c", rough=1.0)
    b = Build("carried_cigarette", solid_name=None)
    for y0, y1, r, m in ((-0.029, -0.007, 0.0046, cork), (-0.007, 0.046, 0.0044, white), (0.046, 0.049, 0.0045, lit), (0.049, 0.054, 0.0040, ash)):
        b.seen.lathe((0, 0), [(y0, r), (y1, r)], 6, m)
    b.done("A cigarette, 8 cm long, lit.", shots=(("front", 30, 20),), middle=bl((0, 0.01, 0)))


def city_map():
    oc.reset()
    names = {"paper": "#e6dec2", "cover": "#b5452f", "street": "#fbf8ee", "avenue": "#d98a58", "park": "#a3c78b", "water": "#8cb6d2"}
    m = {n: oc.mat(n, c, rough=0.95) for n, c in names.items()}
    b = Build("carried_map", solid_name=None)
    wide, high, folds = 0.44, 0.30, 6

    def fold(x):                                            # how far a place across the sheet stands forward: six panels, in and out
        u = (x + wide / 2) / wide * folds
        k = min(int(u), folds - 1)
        return 0.013 * ((u - k) if k % 2 == 0 else 1 - (u - k))

    def patch(x0, x1, y0, y1, material, lift, back=0.0006):    # one colour, cut where the sheet is folded
        cuts = [x0] + [c for c in (-wide / 2 + wide * i / folds for i in range(1, folds)) if x0 < c < x1] + [x1]
        for a, c in zip(cuts, cuts[1:]):
            za, zc = fold(a), fold(c)
            b.slab([(a, za + back), (c, zc + back), (c, zc + lift), (a, za + lift)], y0, y1, material)

    patch(-wide / 2, wide / 2, -high / 2, high / 2, m["paper"], 0.0012, back=0.0)
    patch(-wide / 2 + wide / folds, -wide / 2 + 2 * wide / folds, -high / 2, high / 2, m["cover"], 0.0006, back=-0.0008)      # (the cover, on the back)
    patch(0.055, 0.15, 0.025, 0.105, m["park"], 0.0018)
    patch(-wide / 2, wide / 2, -0.098, -0.068, m["water"], 0.0018)
    for i in range(7):
        x = -0.19 + i * 0.062
        patch(x - 0.0025, x + 0.0025, -high / 2, high / 2, m["avenue" if i == 3 else "street"], 0.0024)
    for i in range(5):
        y = -0.125 + i * 0.062
        patch(-wide / 2, wide / 2, y - 0.0025, y + 0.0025, m["avenue" if i == 2 else "street"], 0.0026)
    b.done("A folding map of the city, 44 by 30 cm, in six folds, with a red cover.", shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 0, 0)))


cup()
cigarette()
city_map()
