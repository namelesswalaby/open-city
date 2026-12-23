"""The painted Emergency Department: today's `oxgate_emergency` (50 x 62 m, ambulance lane under a canopy) drawn the
painted way. Rows of dark glass with their frames, scuffs at gurney height, the hand gel and the take-a-number sign at
the desk, a painted bay in the lane. The sign panel is blank. Same ground floor, doors and solid shape.

Run with:  python3 art/build.py oxgate_emergency_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, oval, panel, repaint, words


def north(sp):
    words(sp, -8.0, 3.45, "AMBULANCE", 0.75, "#f7f6f2", "#b02a2a")
    words(sp, 8.0, 3.95, "WALK IN", 0.75, "#f7f6f2", "#b02a2a")
    words(sp, -18.0, 2.0, "NO PARKING", 0.9, "#b02a2a")
    words(sp, -1.0, 1.9, "NO SMOKING", 0.45, "#1d1f21", "#d9a528")


def south(sp):
    words(sp, 0.0, 3.0, "HOSPITAL", 0.6, "#f7f6f2", "#365773")
    bins(sp, -20.0, 0.04, 3)
    crates(sp, 18.0, 0.04, 3, "#365773")


def lane(sp):
    for x in (-15.0, -1.0):
        panel(sp, x - 0.09, -30.4, x + 0.09, -23.4, "#d9a528", False)
    panel(sp, -15.0, -27.0, -1.0, -26.82, "#d9a528", False)
    for x, z in ((-8.0, -26.0), (-7.0, -28.4), (8.5, -26.6)):
        oval(sp, x, z, 0.7, 0.45, "#4e504d")


def inside_north(sp):
    words(sp, 12.0, 3.1, "TAKE A NUMBER", 0.5, "#b02a2a", "#f7f6f2")
    words(sp, -14.0, 3.1, "TRAUMA", 0.55, "#f7f6f2", "#b02a2a")
    for x in (-23.0, -3.0, 3.0, 22.0):
        panel(sp, x, 1.2, x + 0.3, 1.7, "#e8f0f2")
        panel(sp, x + 0.08, 1.05, x + 0.22, 1.2, "#365773", False)


def middle(sp):
    panel(sp, -22.0, 0.9, 13.0, 1.02, "#365773", False)
    words(sp, -4.0, 2.9, "TRIAGE", 0.6, "#365773", "#f7f6f2")


repaint(__file__, "oxgate_emergency", 8781, "The painted Emergency Department. The sign panel is blank.",
        sheet=2048, rooms=((-24.66, 24.66, 0.0, 4.5, -22.66, 30.66),), model=("sign_panel",), thin=("glass",),
        kinds=dict(precast="plain", terrazzo="tile"), ceiling="#d9dcd8",
        extra=(("N", -23.0, north), ("S", 31.0, south), ("U", 0.0, lane), ("S", -22.64, inside_north), ("E", 0.12, middle),
               ("W", -0.12, middle)))
