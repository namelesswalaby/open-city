"""The painted laundromat: today's `kit_laundromat_front` (6 x 14.2 m end bay, seven washers, stacked dryers, a folding
counter) drawn the painted way. Somebody runs it: prices over the machines, an out-of-order card, baskets and a soap box
left on the counter, a lost sock notice, bins out back. The sign band is blank. Same rooms, door and solid shape.

Run with:  python3 art/build.py kit_laundromat_front_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, oval, panel, repaint, shelf, words

SOAP = ("#3f7fb0", "#e8a13a", "#d8d3c8", "#b23a48", "#4f9a6a")


def washers(sp):
    for i in range(7):
        z = 3.45 - i * 1.25
        oval(sp, z, 0.76, 0.27, 0.27, "#c8ced2")
        oval(sp, z, 0.76, 0.19, 0.19, "#22303a")
        oval(sp, z - 0.06, 0.82, 0.05, 0.05, "#8fb0c0")
        words(sp, z, 1.14, str(i + 1), 0.12, "#f4efe2")
    card(sp, 0.95, 0.72, "OUT OF ORDER")


def dryers(sp):
    for i in range(5):
        z = 0.25 - i * 1.32
        for y in (0.64, 1.62):
            oval(sp, z, y, 0.31, 0.31, "#7b838a")
            oval(sp, z, y, 0.23, 0.23, "#22303a")
        words(sp, z, 1.05, "DRY %d" % (i + 1), 0.11, "#f4efe2")


def long_wall(sp):
    """The blank wall above the folding counter."""
    words(sp, 3.0, 2.65, "NO DYEING", 0.2, "#8c2f26", "#f3ecd6")
    words(sp, 1.3, 2.65, "WASH 3", 0.2, "#f3ecd6", "#2d6e7e")
    panel(sp, 3.5, 1.45, 4.3, 2.35, "#b08a58")
    card(sp, 3.9, 2.05, "LOST SOCKS", size=0.08)
    card(sp, 3.9, 1.65, "ROOM FOR RENT", "#e8d870", size=0.07)


def counter_top(sp):
    for x, z, col in ((-2.4, 1.6, "#3f7fb0"), (-2.3, 2.9, "#b23a48"), (-2.45, 3.1, "#e8e2d2")):
        panel(sp, x - 0.25, z - 0.28, x + 0.25, z + 0.28, col)
    panel(sp, -2.55, 2.1, -2.2, 2.45, "#e8a13a")


def machine(sp):
    words(sp, -0.65, 1.95 - 0.1, "SOAP", 0.18, "#f4efe2")
    for i, c in enumerate(SOAP):
        panel(sp, -1.0 + i * 0.17, 1.12, -0.88 + i * 0.17, 1.45, c, False)
    words(sp, -0.65, 0.65, "EXACT COINS", 0.1, "#f4efe2")


def rear(sp):
    bins(sp, -2.4, 0.08, 2)
    words(sp, 1.2, 2.5, "STAFF", 0.16, "#f3ecd6", "#424a50")


def front(sp):
    for i in range(4):                                                   # the machines seen through the glass
        x = -0.5 + i * 0.78
        panel(sp, x, 0.62, x + 0.68, 1.52, "#8d979e", False)
        oval(sp, x + 0.34, 1.0, 0.21, 0.21, "#1d272e")
        panel(sp, x, 1.34, x + 0.68, 1.46, "#2d6e7e", False)
    card(sp, 0.9, 2.0, "OPEN 6 TO 10")
    card(sp, 0.45, 1.75, "FLUFF AND FOLD", "#e8d870")


repaint(__file__, "kit_laundromat_front", 8701, "The painted laundromat. The sign band is blank.",
        rooms=((-2.73, 2.73, 0.0, 3.86, -6.88, 4.87),), model=("sign_panel",), kinds=dict(tile="tile", tile_stripe="tile"),
        extra=(("W", 1.96, washers), ("E", -1.94, dryers), ("E", -2.76, long_wall), ("U", 0.98, counter_top),
               ("S", -6.22, machine), ("N", -7.10, rear), ("S", 4.98, front)))
