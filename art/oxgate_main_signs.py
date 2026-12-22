"""The shops' names on Oxgate's Main Street, a block at a time (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_main_signs            every block
           python art/build.py oxgate_main_signs -- 3 4     those blocks only
Writes one model a side of the street that has shops, mods/base/models/oxgate_main_signs_<block><n or s>.glb, and its record.

Each shop has a pale board over its door, in a frame of its own colour, with its name in the game's alphabet
(art/lib/strokes.py). The boards are one surface, "face", so the block can light them all at night with one night glass.
The end walls, on the side streets, have windows upstairs, and some have the shop's name painted on the brick for whoever
comes along (END in the block's file, or drawn from the shop's number); a corner shop has a front of its own there.
What each says and where it hangs come from tools/make_oxgate_main.py, which reads the plan. Zero on the ground at the
middle of the row's front wall, the boards looking to +Z. Measured the game's way (art/lib/oc_game.py).
"""
import os
import random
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
PANEL = {"narrow": (0.0, 3.66, 7.2), "narrow_b": (0.01, 3.8, 7.1), "narrow_c": (1.49, 3.5, 7.2), "narrow_d": (0.08, 3.72, 6.8), "wide": (0.01, 3.82, 11.4), "wide_b": (0.08, 3.85, 11.4), "vacant": (0.0, 3.66, 7.2),
         "corner": (0.09, 3.72, 14.0), "corner_b": (0.09, 3.72, 14.0), "corner_k": (0.09, 3.72, 14.0), "corner_b_k": (0.09, 3.72, 14.0)}
TALL = 0.86
END = {no: e for block in M.BLOCKS.values() for no, e in block.get("END", {}).items()}
FLOORS = {"narrow": (5.9,), "narrow_b": (6.4,), "narrow_c": (6.1,), "narrow_d": (), "vacant": (5.9,), "wide": (6.2, 9.6), "wide_b": (6.2, 9.6)}      # the middle of the windows upstairs


def end_wall(s):
    """A shop's end wall, the same each time from its number: ([windows], the painted name or None), as END has them."""
    if s["no"] in END:
        return END[s["no"]]
    pick, deep = random.Random(s["no"]), s["deep"]
    floors = FLOORS[s["model"][len(M.KIT):]]
    words = None
    if s["name"] and pick.random() < .6:
        text = s["name"].upper() if len(s["name"]) < 14 else s["name"].upper().split(" ")[-1 if len(s["name"].split(" ")[0]) < 4 else 0]
        w = min(deep * .42, len(text) * 1.05)
        words = (text, round(pick.uniform(w / 2 + 2.0, deep - w / 2 - 3.0), 1), round((floors[0] + floors[1]) / 2 if len(floors) > 1 and pick.random() < .5 else 3.1 if floors else 2.6, 1), round(w, 1))
    panes = []
    for y in floors:
        back = pick.uniform(2.6, 5.0)
        while back < deep - 2.0:
            if pick.random() < .75 and not (words and abs(y - words[2]) < 2.4 and abs(back - words[1]) < words[3] / 2 + 1.0):
                panes.append((round(back, 1), y, 1.1, 1.8))
            back += pick.choice((3.6, 4.2, 6.4))
    if not floors and not words:
        panes = [(round(deep * .72, 1), 2.7, 1.6, .8)]
    return panes, words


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


def signs(name, row, turned, where="", boards=(), ends=None):
    """`turned`: the row looks north (or up its own street), so its west end is on the reader's right. `boards`: words for a
    big building's own blank boards, [(x, y, z, how wide, text)]. `ends`: which of the row's two ends has nothing against it."""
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
        text = s["name"].upper() or "FOR RENT"
        wide = min(width, strokes.wide(text, 0.085) + 1.4)   # a short name has a short board
        b.box((x, y, out + 0.05), (wide, TALL, 0.1), tint)
        b.box((x, y, out + 0.11), (wide - 0.16, TALL - 0.16, 0.03), m["face"])
        unit = strokes.fit(text, wide - 0.6, 0.085)
        strokes.paint(b, tint, text, (x, y, out + 0.13), (1, 0), unit, max(0.045, unit * 0.9))
    m.update({"glass": oc.mat("glass", "#23323b", rough=0.32), "sill": oc.mat("sill", "#cfc8b8", rough=0.9), "wall_paint": oc.mat("wall_paint", "#d8ceb4", rough=0.95)})
    for x, y, z, w, text in boards:
        unit = strokes.fit(text, w, 0.4)
        strokes.paint(b, m["wall_paint"], text, (x, y, z), (1, 0), unit, max(0.05, unit))
    for k, s in enumerate((row[0], row[-1])):
        if "corner" in s["model"] or not (ends or (True, True))[k]:
            continue
        panes, words = end_wall(s)
        e = (1 if s is row[-1] else -1) * (-1 if turned else 1)         # which way the wall looks, along x
        x = (s["x1"] if s is row[-1] else s["x0"]) * (-1 if turned else 1)
        for back, y, w, h in panes:
            b.box((x + e * 0.03, y, -back), (0.06, h + 0.24, w + 0.24), m["sill"])
            b.box((x + e * 0.05, y, -back), (0.06, h, w), m["glass"])
            b.box((x + e * 0.10, y - h / 2 - 0.12, -back), (0.2, 0.14, w + 0.4), m["sill"])
        if words:
            text, back, y, w = words
            unit = strokes.fit(text, w, 0.6)
            side_paint(b, m["wall_paint"], text, (x + e * 0.02, y, -back), -e, unit, unit * 1.1)
    b.done("Oxgate, %s, %s: the names over its shops, west to east: %s." % (where or "Main Street", name.split("_")[-1] + (", the %s side" % ("south" if turned else "north") if not where else ""), ", ".join(s["name"] or "to let" for s in row)),
           shots=(("front", 0, 5),), middle=bl((0, 4.0, 0)))


ONLY = [int(a) for a in sys.argv[sys.argv.index("--") + 1:] if a.isdigit()] if "--" in sys.argv else []
for n, block in sorted(M.BLOCKS.items()):
    if ONLY and n not in ONLY:
        continue
    for side, row in M.shops(block["MID"]).items():
        big = M.bigs(block["MID"], side)
        walls = [b[6] for b in big] + [b[6] + 2 * M.BIG[k][2] for b in big for k in M.BIG if M.BIG[k][0] == b[1]]       # where a big building stands against the row
        boards = [(b[2] + x, y, z - b[3] - b[7], w, text) for b in big for x, y, z, w, text in b[5]]
        signs("oxgate_main_signs_%d%s" % (n, side), row, side == "s", "", boards, [all(abs(w - e) > 0.6 for w in walls) for e in (row[0]["x0"], row[-1]["x1"])])
    for row in M.rear(block["MID"]):
        signs("oxgate_main_signs_%d%s%s" % (n, row["side"], row["key"]), row["shops"], row["face"] in "ne", {"n": "Cherry Street", "s": "Court Street", "e": "Fourth Street, on the green", "w": "Fifth Street, on the green"}[row["face"]])
