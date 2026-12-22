"""The painted strip dealership: today's `kit_showroom` (34 x 20 m, a drive-in door beside the people's door) drawn the
painted way. Offers lettered on the glass, four desks with paperwork, a coffee ring on the reception podium, bins and
cartons out back. The sign band is blank. Same room, openings and solid shape.

Run with:  python3 art/build.py kit_showroom_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, oval, panel, repaint, words


def glass(sp):
    words(sp, 6.3, 3.7, "DRIVE IT HOME TODAY", 0.45, "#f6f5f2")
    words(sp, 13.6, 3.7, "LOW MILES", 0.42, "#f6f5f2")
    words(sp, -5.3, 3.7, "WE BUY CARS", 0.46, "#f6f5f2")
    card(sp, -7.2, 1.3, "NO CREDIT CHECK", "#e8d870", size=0.22)
    card(sp, 3.6, 1.3, "FREE FLOOR MATS", size=0.22)
    card(sp, 14.0, 1.3, "ASK FOR A TEST DRIVE", "#e8d870", size=0.18)


def facade(sp):
    words(sp, -11.5, 4.45, "DRIVE IN", 0.3, "#f6f5f2", "#1e5684")
    words(sp, 0.0, 3.0, "WELCOME", 0.26, "#f6f5f2", "#2c3136")


def back(sp):
    bins(sp, -16.0, 0.04, 3)
    crates(sp, 7.0, 0.04, 4, "#8a6a42")
    crates(sp, 7.8, 0.04, 2, "#2f4d66")
    words(sp, 11.5, 2.65, "DELIVERIES", 0.26, "#f6f5f2", "#42484e")
    words(sp, -11.5, 3.6, "KEEP CLEAR", 0.36, "#d8a42b")


def inside_back(sp):
    words(sp, -5.0, 3.8, "A HANDSHAKE IS A CONTRACT", 0.4, "#1e5684")
    for x in (-15.0, -13.9):
        panel(sp, x, 1.8, x + 0.8, 2.8, "#d9b34a")
        panel(sp, x + 0.08, 1.9, x + 0.72, 2.7, "#f6f5f2")


def office(sp):
    words(sp, 11.0, 2.9, "FINANCE", 0.3, "#1e5684", "#f6f5f2")


def desks(sp):
    for x in (-11.5, -6.2, -0.9, 4.4):
        panel(sp, x - 0.7, -6.85, x - 0.25, -6.35, "#f6f5f2")
        panel(sp, x + 0.15, -6.75, x + 0.55, -6.45, "#2f4d66")
        oval(sp, x + 0.75, -6.55, 0.09, 0.09, "#6a4020")
    panel(sp, 2.4, 4.0, 2.9, 4.45, "#f6f5f2")


repaint(__file__, "kit_showroom", 8751, "The painted strip dealership. The sign band is blank.",
        rooms=((-16.72, 16.72, 0.0, 5.42, -9.72, 9.72),), model=("sign_panel",), kinds=dict(desk="boards"), colours=dict(charcoal="#565d66"),
        extra=(("S", 9.875, glass), ("S", 10.0, facade), ("N", -10.0, back), ("S", -9.7, inside_back), ("S", -4.72, office),
               ("U", 0.85, desks), ("U", 1.18, desks)))
