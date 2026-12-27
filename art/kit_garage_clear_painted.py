"""The painted pickup garage: today's `kit_garage_clear` (4.9 x 7.6 m, open alley door, side door) drawn the painted way.
Somebody's: an oil stain where the truck sits, a tool board with the outlines drawn and two tools missing, paint tins,
a calendar. Same opening, doors and solid shape.

Run with:  python3 art/build.py kit_garage_clear_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, oval, panel, repaint, words


def toolboard(sp):
    panel(sp, -2.0, 1.45, -0.75, 2.4, "#a8845a")
    for x, h, c in ((-1.85, 0.6, "#3a3e42"), (-1.6, 0.45, "#b23228"), (-1.35, 0.7, "#2a2c2e"), (-1.1, 0.3, "#c8a045")):
        panel(sp, x, 2.25 - h, x + 0.09, 2.25, c)
        panel(sp, x - 0.05, 2.2, x + 0.14, 2.3, c)
    panel(sp, 0.85, 1.45, 1.55, 2.3, "#f5f3ec")
    panel(sp, 0.85, 2.1, 1.55, 2.3, "#b23228", False)
    for i, c in enumerate(("#4c6a9a", "#b23228", "#e6e0d0", "#4a735c")):
        panel(sp, 1.65 + i * 0.14, 1.0, 1.77 + i * 0.14, 1.2, c)


def floor(sp):
    oval(sp, 0.1, 0.9, 0.55, 0.8, "#4a4944")
    oval(sp, 0.25, 0.7, 0.22, 0.3, "#2e2d2b")
    oval(sp, -0.4, 1.9, 0.14, 0.18, "#3c3b37")


def bench(sp):
    panel(sp, -1.1, -3.5, -0.6, -3.2, "#b23228")
    for x in (0.2, 0.5, 0.8):
        oval(sp, x, -3.35, 0.11, 0.11, "#6a727a")


def front(sp):
    words(sp, 0.0, 2.62, "NO PARKING IN ALLEY", 0.11, "#1d1f21", "#f5f3ec")


def side(sp):
    bins(sp, -3.0, 0.08, 2)


repaint(__file__, "kit_garage_clear", 8761, "The painted pickup garage.",
        rooms=((-2.3, 2.3, 0.0, 2.92, -3.65, 3.65),), kinds=dict(workbench="boards"),
        density=(64, 48), far_faces=30,
        extra=(("S", -3.64, toolboard), ("U", 0.08, floor), ("U", 1.03, bench), ("S", 3.8, front), ("E", 2.45, side)))
