"""The painted used car office: today's `kit_used_car_office` (14 x 10 m, three desks under a low hip roof) drawn the
painted way. Somebody will sell you anything off the lot: offers taped across the glass, a key board, coffee rings on the
desks, a calendar. The sign band is blank. Same room, door and solid shape.

Run with:  python3 art/build.py kit_used_car_office_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, oval, panel, repaint, words


def front(sp):
    words(sp, -3.85, 2.25, "WE FINANCE", 0.36, "#f6f3ea")
    words(sp, 3.85, 2.25, "CASH FOR CARS", 0.34, "#f6f3ea")
    card(sp, -5.2, 1.4, "NO MONEY DOWN", "#e8d870", size=0.17)
    card(sp, -2.4, 1.05, "ASK INSIDE", size=0.14)
    card(sp, 2.6, 1.4, "RUNS GOOD", "#f3ecd6", size=0.17)
    card(sp, 5.2, 1.05, "AS IS", "#e8d870", size=0.2)


def back(sp):
    bins(sp, 4.6, 0.1, 2)
    words(sp, -4.2, 2.45, "PRIVATE", 0.2, "#f6f3ea", "#224163")


def keyboard(sp):
    """The wall behind the filing cabinets: every key on the lot."""
    for i in range(8):
        for j in range(3):
            x, y = -0.9 + i * 0.26, 1.5 + j * 0.2
            panel(sp, x - 0.03, y - 0.09, x + 0.03, y, "#c8a045", False)
            panel(sp, x - 0.06, y, x + 0.06, y + 0.05, ("#b23228", "#e6e0d0", "#224163")[(i + j) % 3], False)
    words(sp, 3.2, 2.3, "ALL SALES FINAL", 0.2, "#8c2f26", "#f6f3ea")
    panel(sp, 1.9, 1.3, 2.6, 2.0, "#f3ecd6")
    panel(sp, 1.9, 1.78, 2.6, 2.0, "#b23228", False)


def desks(sp):
    for x, z in ((-4.3, 0.2), (4.3, 0.2), (3.8, -2.9)):
        panel(sp, x - 0.7, z - 0.25, x - 0.2, z + 0.3, "#f3ecd6")
        panel(sp, x + 0.1, z - 0.2, x + 0.5, z + 0.15, "#224163")
        oval(sp, x + 0.7, z + 0.2, 0.09, 0.09, "#6a4020")


repaint(__file__, "kit_used_car_office", 8731, "The painted used car office. The sign band is blank.",
        rooms=((-6.76, 6.76, 0.0, 3.27, -4.76, 2.76),), model=("sign_panel", "navy"), kinds=dict(tile="tile", siding="boards", desk="boards"),
        extra=(("S", 2.905, front), ("N", -5.0, back), ("S", -4.76, keyboard), ("U", 0.91, desks)))
