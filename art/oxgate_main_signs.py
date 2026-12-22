"""The shops' names on Oxgate's Main Street, first block (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_main_signs
Writes one model a side of the street, mods/base/models/oxgate_main_signs_1n.glb and _1s.glb, and their records.

Each shop has a pale board over its door, in a frame of its own colour, with its name in the game's alphabet
(art/lib/strokes.py). The boards are one surface, "face", so the block can light them all at night with one night glass.
What each says and where it hangs come from tools/make_oxgate_main.py, which reads the plan. Zero on the ground at the
middle of the row's front wall, the boards looking to +Z. Measured the game's way (art/lib/oc_game.py).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
import strokes
import make_oxgate_main as M

FACE = "#ede6d1"
TINTS = {"red": "#8c1d18", "navy": "#1d2a44", "green": "#22523a", "plum": "#4f2447", "brown": "#5a3a1e"}
# Each front's own blank panel: how far it stands from the wall line, its foot, its width.
PANEL = {"narrow": (0.0, 3.66, 7.2), "narrow_b": (0.01, 3.8, 7.1), "narrow_c": (1.49, 3.5, 7.2), "narrow_d": (0.08, 3.72, 6.8), "wide": (0.01, 3.82, 11.4), "wide_b": (0.08, 3.85, 11.4)}
TALL = 0.86


def signs(name, row, turned):
    """`turned`: the row looks north, so its west end is on the reader's right."""
    oc.reset()
    m = {"face": oc.mat("face", FACE, rough=0.5)}
    m.update({k: oc.mat(k, c, rough=0.7) for k, c in TINTS.items()})
    b = Build(name)
    b.first = m["face"]
    for k, s in enumerate(row):
        out, foot, width = PANEL[s["model"][len(M.KIT):]]
        x = (s["x0"] + s["x1"]) / 2 * (-1 if turned else 1)
        tint = m[list(TINTS)[(k * 2 + turned) % len(TINTS)]]
        y = foot + TALL / 2
        text = s["name"].upper()
        wide = min(width, strokes.wide(text, 0.085) + 1.4)   # a short name has a short board
        b.box((x, y, out + 0.05), (wide, TALL, 0.1), tint)
        b.box((x, y, out + 0.11), (wide - 0.16, TALL - 0.16, 0.03), m["face"])
        unit = strokes.fit(text, wide - 0.6, 0.085)
        strokes.paint(b, tint, text, (x, y, out + 0.13), (1, 0), unit, max(0.045, unit * 0.9))
    b.done("Oxgate, Main Street, the first block's %s side: the names over its shops, west to east: %s." % ("south" if turned else "north", ", ".join(s["name"] for s in row)),
           shots=(("front", 0, 5),), middle=bl((0, 4.0, 0)))


for side, row in M.shops().items():
    signs("oxgate_main_signs_1" + side, row, side == "s")
