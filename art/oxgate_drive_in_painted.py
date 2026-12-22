"""The painted drive-in: today's `oxgate_drive_in` (screen tower, snack hut, ticket booth, speaker posts) drawn the
painted way. A screen with weather streaks and a patched panel, a menu over the snack counter, admission by the
booth. The sign bands are blank. Same hut, doorways and solid shape.

Run with:  python3 art/build.py oxgate_drive_in_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, oval, panel, repaint, shelf, words

SZ, HZ = -34.0, 18.0


def screen(sp):
    for x in (-8.0, -4.0, 0.0, 4.0, 8.0):
        panel(sp, x - 0.03, 4.9, x + 0.03, 16.3, "#d8d5cc", False)
    panel(sp, 4.4, 12.9, 7.6, 15.1, "#dedbd2")
    for x, y in ((-7.0, 6.2), (-6.6, 6.0), (2.5, 9.4)):
        oval(sp, x, y, 0.22, 0.16, "#b9b4a8")


def menu(sp):
    panel(sp, -3.6, 1.7, 3.6, 3.1, "#24272a")
    for i, text in enumerate(("POPCORN 3", "HOT DOG 4", "COLA 2", "NACHOS 4", "CANDY 2", "PICKLE 1")):
        words(sp, -2.4 + (i % 3) * 2.4, 2.65 - (i // 3) * 0.55, text, 0.24, "#f3ecd6")
    panel(sp, 4.4, 1.1, 5.6, 2.6, "#b83a32")
    panel(sp, 4.6, 1.7, 5.4, 2.4, "#f1d27a")


def counter(sp):
    for x, c in ((-3.0, "#f3ecd6"), (-1.2, "#b83a32"), (1.0, "#dba82a"), (2.9, "#f3ecd6")):
        panel(sp, x - 0.3, HZ - 2.7, x + 0.3, HZ - 2.1, c)


def hut_front(sp):
    words(sp, -3.6, 2.4, "SNACK BAR", 0.45, "#b83a32")
    card(sp, 3.4, 1.8, "NO OUTSIDE FOOD", "#e8d870", size=0.2)
    bins(sp, 5.6, 0.06, 1)


def fascia(sp):
    panel(sp, 8.8, 4.46, 23.2, 4.9, "#a8403a", False)


def booth(sp):
    words(sp, 16.0, 2.9, "TICKETS", 0.28, "#f2f0ea", "#b83a32")
    card(sp, 16.0, 0.8, "CARLOAD 12", size=0.2)


repaint(__file__, "oxgate_drive_in", 8791, "The painted drive-in picture house. The sign bands are blank.",
        rooms=((-6.7, 6.7, 0.0, 3.62, HZ - 4.2, HZ + 4.2),), model=("sign_panel",), kinds=dict(cmu_tan="block", concrete="plain"),
        drop=lambda b: b.role == "steel" and tuple(round(v, 2) for v in b.s) == (0.24, 1.48, 0.85),
        beams=tuple(((x, 0.4, SZ - 4.8), (x, 8.4, SZ - 0.3), 0.24, 0.4, "steel") for x in (-11.2, -6.7, -2.2, 2.2, 6.7, 11.2)),
        ribbon=True, far_faces=62,
        extra=(("S", -33.57, screen), ("S", 44.3, fascia), ("S", HZ - 4.18, menu), ("U", 1.12, counter), ("S", HZ + 4.5, hut_front), ("S", 43.8, booth)))
