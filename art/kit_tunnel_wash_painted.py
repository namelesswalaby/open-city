"""The painted tunnel car wash: today's `kit_tunnel_wash` (10 x 26 m, open at both ends, an office down the west side)
drawn the painted way. Prices beside the way in, soap scum and drain grates on the wet floor, the price board and the
till in the office. The sign band is blank. Same openings, rooms and solid shape.

Run with:  python3 art/build.py kit_tunnel_wash_painted
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import NIGHT, bins, card, crates, oval, panel, repaint, words

BAY = 1.55


def strips(r, colour):
    """Cloth strips hung side by side."""
    r.fill(colour)
    r.shade((r.X / 0.24) % 1 < 0.2, NIGHT, 0.75)
    r.mottle(0.1, 0.5, 0.2)


def front(sp):
    panel(sp, -2.45, 0.8, -1.0, 2.9, "#1f5f8b")
    for i, text in enumerate(("WASH 8", "PLUS WAX 11", "THE WORKS 15")):
        words(sp, -1.72, 2.5 - i * 0.45, text, 0.2, "#f5f2e8")
    words(sp, -3.3, 3.55, "OFFICE", 0.22, "#f5f2e8", "#1f5f8b")
    words(sp, BAY, 3.76, "PUT IT IN NEUTRAL", 0.22, "#1c2024", "#d9a528")


def back(sp):
    words(sp, BAY, 3.76, "EXIT", 0.24, "#1c2024", "#d9a528")
    words(sp, -3.3, 2.6, "STAFF", 0.22, "#f5f2e8", "#1f5f8b")
    bins(sp, -2.4, 0.06, 1)


def floor(sp):
    for z in (9.0, 3.0, -3.0, -9.0):
        panel(sp, BAY - 0.8, z - 0.18, BAY + 0.8, z + 0.18, "#30353a")
        for i in range(7):
            panel(sp, BAY - 0.75 + i * 0.23, z - 0.14, BAY - 0.66 + i * 0.23, z + 0.14, "#12151a", False)
    for x, z in ((0.6, 6.5), (2.4, 4.2), (1.2, -1.0), (2.2, -6.0)):
        oval(sp, x, z, 0.35, 0.6, "#8b949a")


def office(sp):
    words(sp, 7.6, 3.4, "NOT RESPONSIBLE FOR ANTENNAS", 0.2, "#8c2f26", "#f5f2e8")
    card(sp, 6.0, 2.2, "TOKENS", "#e8d870", size=0.24)


def till(sp):
    panel(sp, -4.45, 8.4, -3.95, 8.9, "#1c2024")
    panel(sp, -4.4, 6.4, -4.0, 6.9, "#f5f2e8")


repaint(__file__, "kit_tunnel_wash", 8771, "The painted tunnel car wash. The sign band is blank.",
        rooms=((-4.72, 4.72, 0.0, 4.5, -12.72, 12.72),), model=("sign_panel",), flat=("curtain_a", "curtain_b"),
        add=tuple(((BAY, 3.05, z), (3.34, 1.0, 0.06), c) for z, c in ((6.0, "strip_a"), (4.4, "strip_b"), (-1.2, "strip_a"), (-6.2, "strip_b"))),
        colours=dict(strip_a="#2b7cb3", strip_b="#d44b3c"), skin=dict(strip_a=strips, strip_b=strips), kinds=dict(block="block", tile="tile", counter="boards"),
        extra=(("S", 13.0, front), ("N", -13.0, back), ("U", 0.08, floor), ("E", -4.72, office), ("U", 1.06, till)))
