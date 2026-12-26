"""The painted flagship dealership: today's `kit_large_showroom` (60 x 35 m, showroom, waiting room, service wing)
drawn the painted way. Offers in the glass, a bell to ring at the desks, coffee going stale in the waiting room, tyres
and a tool wall in the workshop. The sign bands are blank. Same rooms, drive-in openings and solid shape.

Run with:  python3 art/build.py kit_large_showroom_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, oval, panel, repaint, shelf, words


def glass(sp):
    for x, text in ((-27.2, "0 PERCENT"), (-16.1, "TRADE INS WELCOME"), (-4.6, "THE NEW MODELS"), (4.2, "SERVICE WHILE U WAIT")):
        words(sp, x, 3.3, text, 0.36, "#f5f4f0")
    for x, text in ((-28.2, "CERTIFIED"), (-17.9, "ASK ABOUT LEASING"), (-2.4, "ONE OWNER"), (5.6, "FREE COFFEE")):
        card(sp, x, 1.3, text, "#e8d870", size=0.24)


def facade(sp):
    words(sp, -22.5, 4.65, "SHOWROOM ENTRY", 0.26, "#f5f4f0", "#32373e")
    words(sp, 14.5, 4.1, "SERVICE DRIVE", 0.3, "#f5f4f0", "#1e4d7a")
    words(sp, 21.0, 4.1, "BAY 2", 0.3, "#f5f4f0", "#1e4d7a")
    words(sp, 26.4, 4.1, "BAY 3", 0.3, "#f5f4f0", "#1e4d7a")


def back(sp):
    bins(sp, -27.0, 0.04, 4)
    bins(sp, 2.0, 0.04, 2)
    crates(sp, 11.0, 0.04, 4, "#8a6a42")
    crates(sp, 11.8, 0.04, 3, "#30363c")
    for i in range(6):                                                   # worn tyres stacked against the workshop
        for j in range(4 - i % 3):
            oval(sp, 17.6 + i * 0.82, 0.22 + j * 0.36, 0.4, 0.17, "#17181a")
            oval(sp, 17.6 + i * 0.82, 0.22 + j * 0.36, 0.15, 0.05, "#4a4c50")
    words(sp, -11.0, 2.7, "STAFF ONLY", 0.24, "#f5f4f0", "#32373e")


def offices(sp):
    words(sp, -11.0, 3.2, "FINANCE OFFICE", 0.36, "#1e4d7a", "#f5f4f0")
    words(sp, -25.5, 3.0, "SALESPERSON OF THE MONTH", 0.22, "#8c2f26", "#f5f4f0")
    panel(sp, -26.0, 1.5, -25.0, 2.55, "#d9b34a")
    oval(sp, -25.5, 2.15, 0.2, 0.25, "#caa080")
    for x in (3.8, 5.6):
        card(sp, x, 1.9, "RATES FROM 4.9", size=0.2)


def lounge(sp):
    words(sp, 10.6, 3.2, "CUSTOMERS PAST THIS LINE", 0.24, "#8c2f26", "#f5f4f0")
    words(sp, -2.0, 3.3, "PLEASE WAIT HERE", 0.3, "#1e4d7a", "#f5f4f0")


def bench_wall(sp):
    for z in range(-9, 5, 2):
        for k, c in enumerate(("#c23b2e", "#c9ced2", "#d8a42b", "#c9ced2")):
            panel(sp, z + k * 0.34, 1.35, z + k * 0.34 + 0.1, 2.15 - 0.1 * (k % 2), c)
    words(sp, 8.0, 2.4, "WEAR EYE PROTECTION", 0.24, "#1d1f21", "#d8a42b")


def counter(sp):
    for x, z, c in ((-6.8, 12.5, "#f5f4f0"), (-5.7, 12.7, "#1e4d7a"), (3.0, 4.5, "#c23b2e"), (5.8, 4.6, "#f5f4f0")):
        panel(sp, x - 0.25, z - 0.18, x + 0.25, z + 0.18, c)


repaint(__file__, "kit_large_showroom", 8741, "The painted flagship dealership. The sign bands are blank.",
        sheet=2048, rooms=((-29.72, 29.72, 0.0, 5.6, -17.22, 17.22),), model=("sign_panel",),
        kinds=dict(precast="block", wood="boards"), far_faces=48,
        extra=(("S", 17.38, glass), ("S", 17.5, facade), ("N", -17.5, back), ("S", -9.39, offices), ("W", 8.27, lounge),
               ("W", 29.05, bench_wall), ("U", 1.14, counter), ("U", 1.02, counter)))
