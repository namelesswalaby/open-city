"""The shops' names on Oxgate's Main Street, first block (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_main_signs
Writes one model a side of the street, mods/base/models/oxgate_main_signs_1n.glb and _1s.glb, and their records.

Each shop has a pale board over its door, in a frame of its own colour, with its name in the game's alphabet
(art/lib/strokes.py). The boards are one surface, "face", so the block can light them all at night with one night glass.
The end walls, on Eleventh and Twelfth, have windows upstairs, and three of the four have the shop's name painted on the
brick for whoever comes along the side street (END); no two are alike.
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
# The end walls: shop number -> ([windows: (metres back from the front, height of the middle, width, height)], (words, metres back, height, how wide)).
END = {1577: ([(4.0, 6.2, 1.2, 1.9), (8.0, 6.2, 1.2, 1.9), (17.0, 6.2, 1.2, 1.9), (24.5, 6.2, 1.2, 1.9), (4.0, 9.6, 1.2, 1.7), (8.0, 9.6, 1.2, 1.7), (24.5, 9.6, 1.2, 1.7)], ("PLAZA ANNEX", 15.4, 9.7, 11.0)),
       1580: ([(5.2, 6.4, 1.0, 1.9), (12.5, 6.4, 1.0, 1.9), (15.0, 6.4, 1.0, 1.9)], ("TANNING", 6.4, 3.0, 6.4)),
       1510: ([(3.5, 9.6, 1.2, 1.7), (19.0, 9.6, 1.2, 1.7), (21.6, 6.2, 1.2, 1.9)], ("FUTONS", 10.6, 7.2, 11.5)),
       1511: ([(6.0, 5.9, 1.0, 1.7), (9.0, 5.9, 1.0, 1.7), (20.5, 5.9, 1.0, 1.7), (24.0, 2.6, 1.6, 0.8)], None)}


def side_paint(b, mat, text, centre, right, unit, stroke):
    """strokes.paint for a wall that looks along X: its corners are squares on the wall. (The library's lie across a wall
    that looks along Z, and here stood out of the brick as stubs.) `right` is the reader's right along z, 1 or -1."""
    at = lambda u, v: (centre[0], centre[1] + (v - 3) * unit, centre[2] + right * (u * unit - strokes.wide(text, unit) / 2))
    u0 = 0.0
    for ch in text:
        for x1, y1, x2, y2 in strokes.GLYPHS.get(ch, []):
            b.beam(at(u0 + x1, y1), at(u0 + x2, y2), 0.03, stroke, mat)
            for u, v in ((x1, y1), (x2, y2)):
                b.box(at(u0 + u, v), (0.03, stroke * .98, stroke * .98), mat)
        u0 += 4 + strokes.GAP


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
    m.update({"glass": oc.mat("glass", "#23323b", rough=0.32), "sill": oc.mat("sill", "#cfc8b8", rough=0.9), "wall_paint": oc.mat("wall_paint", "#d8ceb4", rough=0.95)})
    for s in (row[0], row[-1]):
        panes, words = END[s["no"]]
        e = (1 if s is row[-1] else -1) * (-1 if turned else 1)         # which way the wall looks, along x
        x = e * M.LOT
        for back, y, w, h in panes:
            b.box((x + e * 0.03, y, -back), (0.06, h + 0.24, w + 0.24), m["sill"])
            b.box((x + e * 0.05, y, -back), (0.06, h, w), m["glass"])
            b.box((x + e * 0.10, y - h / 2 - 0.12, -back), (0.2, 0.14, w + 0.4), m["sill"])
        if words:
            text, back, y, w = words
            unit = strokes.fit(text, w, 0.6)
            side_paint(b, m["wall_paint"], text, (x + e * 0.02, y, -back), -e, unit, unit * 1.1)
    b.done("Oxgate, Main Street, the first block's %s side: the names over its shops, west to east: %s." % ("south" if turned else "north", ", ".join(s["name"] for s in row)),
           shots=(("front", 0, 5),), middle=bl((0, 4.0, 0)))


for side, row in M.shops().items():
    signs("oxgate_main_signs_1" + side, row, side == "s")
