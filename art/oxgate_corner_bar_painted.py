"""Oxgate's corner bar, painted: red pressed brick, emerald woodwork, the oriel over the cut corner, the keeper's flat.

Run with:  python3 art/build.py oxgate_corner_bar_painted
Today's size, doors and solid (art/oxgate_corner_bar.py): the open corner door, the open alley door, the room with its
bar, stools, three booths and pool table. The signs stay blank. The keeper lives upstairs: his wash hangs in one window,
his cat sits in another; downstairs his apron is on its hook and last night's glasses are still out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

BRICK, STONE, GREEN, BRONZE, WOOD, CREAM = "#8d4335", "#cfc8b8", "#1e4435", "#3a3834", "#5b3222", "#f4efe2"
X0, X1, Z0, Z1, CH, WT = -6.6, 6.6, -5.0, 5.0, 2.4, 0.34
HG, TOP, CEIL, ROOF = 3.95, 8.15, 3.73, 7.8
POLY = [(X0, Z1), (X1 - CH, Z1), (X1, Z1 - CH), (X1, Z0), (X0, Z0)]        # round, each wall seen left to right
CHAM = CH * math.sqrt(2)
D = math.sqrt(0.5)
DOOR = (CHAM / 2 - 0.78, CHAM / 2 + 0.78, 2.36)                             # on the cut corner, metres from its left
BACK = (X1 - (-4.2 + 0.62), X1 - (-4.2 - 0.62), 2.24)                       # on the alley wall, the same


def brick(r, ground=True):
    r.blocks(BRICK, 0.3, 0.11, 0.016, "#b9a893", vary=0.09, tints=("#7a352a", "#a05040"), chance=0.2, lip=0.05)
    r.mottle(2.2, 1.6, 0.14)
    if ground:
        r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.8), "#3a2a20", 0.55)
    for k in range(int(r.mw * 1.5)):
        r.drip(float(r.rng.uniform(0.2, r.mw - 0.2)), 7.6, float(r.rng.uniform(0.4, 1.6)), float(r.rng.uniform(0.06, 0.16)), "#4a2a20", 0.35)


def window(r, u, k):
    """A flat's sash, 1.08 x 1.82 about u, its stone lintel, keystone and sill."""
    x0, x1, y0, y1 = u - 0.54, u + 0.54, 4.91, 6.73
    r.shade(r.box(x0 - 0.12, y0 - 0.3, x1 + 0.12, y0, 0.08), "#2a1a14", 0.45)
    for box in ((x0 - 0.17, y1, x1 + 0.17, y1 + 0.24), (u - 0.14, y1, u + 0.14, y1 + 0.34), (x0 - 0.13, y0 - 0.14, x1 + 0.13, y0)):
        r.fill(STONE, r.box(*box))
        r.raised(*box, 0.02)
    r.fill(GREEN, r.box(x0 - 0.07, y0, x1 + 0.07, y1))
    op.pane(r, x0, y0 + 0.02, x1, y1 - 0.02, seed_x=u * 1.7 + k, lights=True)
    r.fill(GREEN, r.box(x0, 5.79, x1, 5.85))
    r.fill(GREEN, r.box(u - 0.022, y0, u + 0.022, y1))
    if k == 1:                                                                    # drawn curtains
        r.fill("#b8905c", r.box(x0 + 0.03, 5.86, x0 + 0.26, y1 - 0.03))
        r.fill("#b8905c", r.box(x1 - 0.26, 5.86, x1 - 0.03, y1 - 0.03))
    if k == 2:                                                                    # the wash on a string
        r.fill("#d8d4c4", r.box(x0 + 0.04, 5.56, x1 - 0.04, 5.575))
        for dx, c in ((0.08, "#e8e4da"), (0.36, "#5d7fa4"), (0.68, "#b45446")):
            r.fill(c, r.box(x0 + dx, 5.16, x0 + dx + 0.22, 5.56))
    if k == 3:                                                                    # the cat
        r.fill("#c8823c", r.oval(u - 0.25, 5.08, 0.17, 0.15))
        r.fill("#c8823c", r.oval(u - 0.25, 5.3, 0.09, 0.09))
        for dx in (-0.32, -0.18):
            r.fill("#c8823c", r.poly([(u + dx - 0.04, 5.34), (u + dx + 0.04, 5.34), (u + dx, 5.45)]))


def shopfront(r, a, b, posts, sign, ribs):
    """The tavern front from a to b: bulkhead, glass, amber transom, the blank sign."""
    r.fill(GREEN, r.box(a, 0, b, 3.83))
    for x in ribs:
        r.raised(x, 0.14, x + 0.9, 0.78, 0.04, sunk=True)
    r.fill(STONE, r.box(a, 0.9, b, 0.98))
    for x0, x1 in zip(posts, posts[1:]):
        op.pane(r, x0 + 0.14, 0.98, x1 - 0.14, 2.52, seed_x=x0, lights=True)
        r.fill("#c79e5e", r.box(x0 + 0.14, 2.62, x1 - 0.14, 3.13))
        for k in range(1, 6):
            x = x0 + 0.14 + (x1 - x0 - 0.28) * k / 6
            r.shade(r.box(x, 2.62, x + 0.025, 3.13), "#3a2a14", 0.75)
        r.fill(GREEN, r.box((x0 + x1) / 2 - 0.03, 0.98, (x0 + x1) / 2 + 0.03, 2.52))
        r.fill("#d8a448", r.oval(x0 + 0.55, 1.55, 0.16, 0.2, 0.8), 0.45)            # lamps inside
    for x in posts:
        r.fill("#282c30", r.box(x - 0.08, 0, x + 0.08, 3.83))
        r.light(r.box(x - 0.05, 0.1, x - 0.02, 3.8), alpha=0.25)
    r.fill("#282c30", r.box(a, 2.5, b, 2.6))
    s0, s1 = sign
    r.fill("#cfa042", r.box(s0 - 0.1, 3.19, s1 + 0.1, 3.82))
    r.fill(CREAM, r.box(s0, 3.25, s1, 3.76))
    r.raised(s0, 3.25, s1, 3.76, 0.02)
    r.mottle(1.0, 0.4, 0.08)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.5), "#3a2a18", 0.55)
    r.shade(r.box(a, 3.02, b, 3.19, 0.06), "#1a120c", 0.35)


def paint(s, st):
    p = {}
    p["south"] = r = ot.block(s, "front wall", X1 - CH - X0, TOP, 58)
    brick(r)
    shopfront(r, 0.7, 10.1, (0.72, 3.05, 5.4, 7.75, 10.08), (2.6, 8.2), (1.0, 2.0, 3.35, 4.4, 5.7, 6.7, 8.1, 9.05))
    for k, x in enumerate((-4.8, -2.2, 0.4, 2.75)):
        window(r, x - X0, (0, 1, 3, 0)[k])
    p["corner"] = r = ot.block(s, "corner wall", CHAM, TOP, 80)
    brick(r)
    r.fill(GREEN, r.box(0, 0, CHAM, 3.83))
    for x0 in (0.12, DOOR[1] + 0.14):
        r.raised(x0, 0.16, x0 + 0.66, 0.9, 0.04, sunk=True)
        r.raised(x0, 1.1, x0 + 0.66, 2.3, 0.04, sunk=True)
    r.fill("#c79e5e", r.box(DOOR[0], 2.44, DOOR[1], 3.08))
    for k in range(1, 5):
        r.shade(r.box(DOOR[0] + 0.312 * k, 2.44, DOOR[0] + 0.312 * k + 0.03, 3.08), "#3a2a14", 0.75)
    r.fill("#282c30", r.box(DOOR[0] - 0.1, DOOR[2], DOOR[1] + 0.1, 2.44))
    r.fill("#cfa042", r.box(0.2, 3.3, CHAM - 0.2, 3.38))
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.4), "#3a2a18", 0.5)
    p["east"] = r = ot.block(s, "side wall", Z1 - CH - Z0, TOP, 58)
    brick(r)
    shopfront(r, 0.7, 6.8, (0.72, 2.74, 4.76, 6.78), (1.65, 5.85), (1.0, 2.0, 3.0, 4.0, 5.0))
    for k, z in enumerate((-3.4, -1.1, 1.15)):
        window(r, Z1 - CH - z, (0, 2, 1)[k])
    p["north"] = r = ot.block(s, "alley wall", X1 - X0, TOP, 50)
    brick(r)
    for k, x in enumerate((-4.2, -1.2, 1.8, 4.5)):
        window(r, X1 - x, (0, 0, 1, 0)[k])
    r.fill("#282c30", r.box(BACK[0] - 0.1, 0, BACK[1] + 0.1, BACK[2] + 0.14))
    r.fill("#8e8a80", r.box(3.2, 1.0, 3.9, 1.7))                                   # the meter box
    r.drip(3.55, 1.0, 0.6, 0.3, "#2a1a10", 0.5)
    r.fill("#3a3834", r.box(12.5, 0, 12.62, 7.7))                                  # downpipe
    for y in (1.2, 3.0, 4.8, 6.6):
        r.fill("#282c30", r.box(12.46, y, 12.66, y + 0.07))
    p["west"] = r = ot.block(s, "blind wall", Z1 - Z0, TOP, 50)
    brick(r)
    for k, z in enumerate((-2.4, 0.2, 2.8)):
        window(r, z - Z0, (1, 0, 0)[k])
    r.fill("#a86858", r.box(1.4, 1.0, 8.6, 3.4, 0.05), 0.55)                       # where a painted advertisement has weathered off
    r.mottle(0.9, 0.5, 0.12)
    p["stack"] = r = ot.block(s, "chimney", 0.94, 8.72, 50)
    brick(r)
    r.shade(yd.op.ramp(r.Y, 7.8, 8.7), "#140c0a", 0.45)                           # soot
    p["belt"] = r = ot.block(s, "stone belt", 13.4, 0.24, 36)
    r.fill(STONE)
    r.mottle(1.0, 0.2, 0.15)
    r.shade(r.box(0, 0, 13.4, 0.06), "#3a3228", 0.55)
    p["cornice"] = r = ot.block(s, "tin cornice", 13.6, 0.5, 60)
    r.fill(BRONZE)
    r.fill(STONE, r.box(0, 0.42, 13.6, 0.5))
    for k in range(34):
        r.fill("#5a5650", r.box(0.4 * k + 0.08, 0.06, 0.4 * k + 0.2, 0.3))
        r.raised(0.4 * k + 0.08, 0.06, 0.4 * k + 0.2, 0.3, 0.025)
    r.mottle(1.2, 0.3, 0.14)
    p["coping"] = yd.plain(s, "coping", STONE, 0.18, metres=(3.6, 0.5))
    p["crest"] = r = ot.block(s, "corner crest", 3.5, 0.66, 70)
    brick(r, False)
    r.fill(STONE, r.box(0, 0.54, 3.5, 0.66))
    r.fill(STONE, r.oval(1.75, 0.28, 0.2, 0.2))
    p["roof"] = r = ot.block(s, "roof", 13.2, 10.0, 24)
    r.fill("#55595e")
    r.mottle(1.6, 1.6, 0.2)
    for x in (2.2, 4.4, 6.6, 8.8, 11.0):
        r.shade(r.box(x, 0, x + 0.07, 10), "#16181a", 0.5)
    p["bay"] = r = ot.block(s, "oriel front", 2.3, 2.76, 90)
    r.fill(GREEN)
    for x in (0.18, 0.86, 1.54):
        op.pane(r, x, 0.62, x + 0.58, 2.24, seed_x=x * 3, lights=True)
        r.fill(GREEN, r.box(x, 1.66, x + 0.58, 1.72))
        r.raised(x, 0.14, x + 0.58, 0.46, 0.03, sunk=True)
    r.fill("#cfa042", r.box(0, 2.38, 2.3, 2.44))
    p["bayside"] = r = ot.block(s, "oriel side", 0.6, 2.76, 90)
    r.fill(GREEN)
    op.pane(r, 0.1, 0.62, 0.5, 2.24, seed_x=7.1, lights=True)
    r.raised(0.1, 0.14, 0.5, 0.46, 0.03, sunk=True)
    p["copper"] = r = yd.plain(s, "copper cap", "#4e7c6d", 0.3, metres=(2.5, 0.5))
    for k in range(8):
        r.drip(0.3 * k + 0.15, 0.45, 0.4, 0.07, "#2a4a40", 0.6)
    p["blade"] = r = ot.block(s, "blade sign", 0.96, 3.0, 90)
    r.fill(GREEN)
    r.fill("#cfa042", r.box(0.06, 0.06, 0.9, 2.94))
    r.fill(CREAM, r.box(0.11, 0.13, 0.85, 2.87))
    r.mottle(0.4, 0.8, 0.08)
    r.drip(0.3, 2.87, 0.9, 0.08, "#6a4a2a", 0.4)
    p["iron"] = yd.plain(s, "iron", "#2c3034", 0.2)
    p["door"] = r = ot.block(s, "alley door", 1.1, 2.2, 80)
    r.fill(GREEN)
    r.raised(0.12, 0.2, 0.98, 0.95, 0.04, sunk=True)
    r.raised(0.12, 1.15, 0.98, 2.0, 0.04, sunk=True)
    r.fill("#c4cbd0", r.box(0.82, 1.0, 0.98, 1.07))
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.5), "#3a2a18", 0.6)
    p["hatch"] = r = ot.block(s, "cellar hatch", 1.84, 1.6, 60)
    r.fill("#34383c")
    r.mottle(0.5, 0.4, 0.2)
    r.fill("#121416", r.box(0.9, 0, 0.94, 1.6))
    for x in (0.7, 1.1):
        r.fill("#8a9298", r.box(x, 0.5, x + 0.05, 0.8))
    p["keg"] = r = ot.block(s, "keg", 1.76, 0.6, 90)
    r.fill("#aab2b8")
    r.mottle(0.3, 0.2, 0.18)
    for y in (0.08, 0.44):
        r.fill("#4a5056", r.box(0, y, 1.76, y + 0.07))
    for k in range(8):
        r.light(r.box(0.22 * k + 0.05, 0, 0.22 * k + 0.09, 0.6), alpha=0.3)
    p["kegtop"] = r = ot.block(s, "keg top", 0.48, 0.48, 100)
    r.fill("#8e969c")
    r.fill("#4a5056", r.oval(0.24, 0.24, 0.07, 0.07))
    p["apron"] = r = ot.block(s, "paving", 3.2, 3.2, 50)
    r.fill("#929089")
    r.mottle(0.6, 0.6, 0.18)
    for x in (1.06, 2.12):
        r.shade(r.box(x, 0, x + 0.025, 3.2), "#3a382e", 0.6)
        r.shade(r.box(0, x, 3.2, x + 0.025), "#3a382e", 0.6)
    # ---- the room ----
    for name, length in (("in_s", X1 - CH - X0), ("in_c", CHAM), ("in_e", Z1 - CH - Z0), ("in_n", X1 - X0), ("in_w", Z1 - Z0)):
        p[name] = r = ot.block(s, "room " + name, length, CEIL, 46)
        r.fill("#c9b48e")
        r.mottle(1.2, 1.0, 0.14)
        r.fill("#2a4a3a", r.box(0, 0, length, 1.2))
        for k in range(int(length / 0.3)):
            r.shade(r.box(0.3 * k, 0.1, 0.3 * k + 0.025, 1.1), "#0c1a12", 0.6)
        r.fill(WOOD, r.box(0, 1.18, length, 1.28))
        r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.4), "#2a1c10", 0.5)
        ot.under(r, 0.5, 0.5)
    for name, spans in (("in_s", ((0.6, 2.9), (3.3, 5.3), (5.7, 7.65), (7.95, 9.95))), ("in_e", ((0.9, 2.65), (2.95, 4.65), (4.95, 6.7)))):
        for a, b in spans:                                                        # the windows, from indoors
            ot.glazing(p[name], a, 1.32, b, 2.5, 2, GREEN, day=True)
            p[name].fill("#e0b060", p[name].box(a, 2.62, b, 3.1))
    r = p["in_c"]
    r.fill(WOOD, r.box(DOOR[0] - 0.12, 0, DOOR[1] + 0.12, DOOR[2] + 0.1))
    r = p["in_n"]
    r.fill(WOOD, r.box(BACK[0] - 0.1, 0, BACK[1] + 0.1, BACK[2] + 0.1))
    r = p["in_w"]                                                                 # darts, the coat hooks, the old photographs
    r.fill("#1a1410", r.oval(2.2, 1.95, 0.32, 0.32))
    for rad, c in ((0.27, "#d8ccb0"), (0.19, "#a83828"), (0.11, "#2a6a44"), (0.04, "#a83828")):
        r.fill(c, r.oval(2.2, 1.95, rad, rad))
    for k in range(5):
        x = 4.2 + 0.75 * k
        y = 1.75 + (0.18 if k % 2 else 0.0)
        r.fill("#3a2414", r.box(x, y, x + 0.55, y + 0.45))
        r.fill("#b8a47c", r.box(x + 0.05, y + 0.05, x + 0.5, y + 0.4))
        r.shade(r.oval(x + 0.2 + 0.08 * (k % 3), y + 0.2, 0.07, 0.11), "#3a2a18", 0.7)
    r.fill("#4a3a2a", r.box(7.9, 1.7, 9.6, 1.76))
    r.fill("#e8e2d0", r.poly([(8.1, 1.7), (8.5, 1.7), (8.62, 0.9), (8.0, 0.9)]))   # the apron on its hook
    r.fill("#5a4a3a", r.oval(9.1, 1.82, 0.2, 0.11))                                # his hat
    p["floor"] = r = ot.block(s, "floor boards", 13.2, 10.0, 38)
    r.fill("#6a4a34")
    for k in range(50):
        r.shade(r.box(0, 0.2 * k, 13.2, 0.2 * k + 0.016), "#20140c", 0.6)
        for j in range(5):
            x = float(r.rng.uniform(0, 13.1))
            r.shade(r.box(x, 0.2 * k, x + 0.016, 0.2 * k + 0.2), "#20140c", 0.5)
    r.mottle(1.4, 1.4, 0.2)
    for x, y, rad in ((11.4, 1.2, 1.4), (4.3, 6.0, 1.6), (10.5, 8.0, 0.8)):
        r.light(r.oval(x, y, rad, rad * 0.6, 0.9), "#d8b080", 0.18)
    p["ceiling"] = r = ot.block(s, "tin ceiling", 13.2, 10.0, 26)
    r.fill("#b8ae98")
    r.mottle(2.0, 2.0, 0.14)
    for k in range(22):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.04, 10), "#4a4030", 0.45)
    for k in range(17):
        r.shade(r.box(0, 0.6 * k, 13.2, 0.6 * k + 0.04), "#4a4030", 0.45)
    p["counter"] = r = ot.block(s, "bar front", 6.2, 1.08, 80)
    r.fill(WOOD)
    r.mottle(0.1, 0.5, 0.16)
    for k in range(6):
        r.raised(0.15 + k, 0.3, 0.95 + k, 0.92, 0.05, sunk=True)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.25), "#1a0c06", 0.6)
    p["bartop"] = r = ot.block(s, "bar top", 6.36, 0.8, 80)
    r.fill("#6e3a24")
    r.mottle(1.0, 0.1, 0.15)
    r.light(r.box(0, 0.5, 6.36, 0.56, 0.02), alpha=0.3)
    for x, y in ((0.7, 0.25), (1.6, 0.55), (3.1, 0.3), (4.9, 0.2), (5.4, 0.6)):   # glasses, rings
        r.fill("#d8c890", r.oval(x, y, 0.07, 0.07))
        r.fill("#a87828", r.oval(x, y, 0.045, 0.045))
        r.shade(r.oval(x + 0.18, y + 0.04, 0.08, 0.08), "#1a0a04", 0.35)
    r.fill("#e8e4d8", r.box(2.2, 0.4, 2.6, 0.62))                                  # the towel
    r.fill("#a83828", r.box(2.2, 0.48, 2.6, 0.52))
    p["brass"] = yd.plain(s, "brass", "#cfa042", 0.25)
    p["backbar"] = r = ot.block(s, "back bar", 5.8, 2.64, 80)
    r.fill(WOOD)
    r.mottle(0.1, 1.0, 0.15)
    r.fill("#6e8a92", r.box(0.5, 1.33, 5.3, 2.5))
    r.light(r.line(0.8, 1.4, 1.9, 2.4, 0.12, 0.12), alpha=0.25)
    for y in (1.3, 1.82):
        r.fill("#f0c870", r.box(0.6, y, 5.2, y + 0.06))
        for k in range(27):
            x = 0.66 + 0.17 * k + float(r.rng.uniform(-0.02, 0.02))
            h = float(r.rng.uniform(0.26, 0.4))
            c = ("#2a5a34", "#8a4a1c", "#c8b060", "#5a2a20", "#a8c0c8")[int(r.rng.integers(0, 5))]
            r.fill(c, r.box(x, y + 0.06, x + 0.11, y + 0.06 + h * 0.65))
            r.fill(c, r.box(x + 0.035, y + 0.06, x + 0.075, y + 0.06 + h))
            r.fill("#e8dcc0", r.box(x + 0.015, y + 0.12, x + 0.095, y + 0.2))
    for k in range(6):
        r.raised(0.2 + 0.92 * k, 0.15, 0.95 + 0.92 * k, 1.0, 0.05, sunk=True)
    p["vinyl"] = r = ot.block(s, "red vinyl", 1.24, 0.6, 80)
    r.fill("#8f2b26")
    r.mottle(0.2, 0.2, 0.14)
    for k in range(1, 6):
        r.shade(r.box(0.21 * k, 0, 0.21 * k + 0.018, 0.6), "#3a0c0a", 0.6)
    r.light(r.box(0, 0.45, 1.24, 0.5, 0.04), alpha=0.25)
    p["wood"] = r = yd.planks(s, "booth wood", WOOD, 0.14, 1.24, 0.9, 70)
    p["table"] = r = ot.block(s, "booth table", 0.86, 1.24, 80)
    r.fill("#6e3a24")
    r.mottle(0.1, 0.5, 0.18)
    r.fill("#d8c890", r.oval(0.3, 0.4, 0.07, 0.07))
    r.fill("#efe8d6", r.box(0.46, 0.7, 0.68, 0.92))
    p["chrome"] = yd.plain(s, "chrome", "#c4cbd0", 0.2)
    p["felt"] = r = ot.block(s, "pool felt", 2.44, 1.36, 80)
    r.fill(WOOD)
    r.fill("#2b6f44", r.box(0.11, 0.11, 2.33, 1.25))
    r.mottle(0.5, 0.4, 0.12)
    for x in (0.13, 1.22, 2.31):
        for y in (0.13, 1.23):
            r.fill("#0c0a08", r.oval(x, y, 0.065, 0.065))
    for x, y, c in ((0.7, 0.66, "#f0ece0"), (1.6, 0.7, "#d8a020"), (1.72, 0.55, "#a82820"), (1.78, 0.85, "#181818"), (2.0, 0.4, "#2848a0")):
        r.fill(c, r.oval(x, y, 0.036, 0.036))
    r.fill("#c8a870", r.line(0.35, 0.3, 1.5, 0.52, 0.025, 0.025))                  # a cue left lying
    p["lamp"] = yd.plain(s, "lamp glow", "#f9e8a8", 0.05)
    return p


def wall(t, r, a, b, y0, y1, u0=0.0, v0=None, both=False):
    """A face from a to b (x, z), a on the left as seen; the piece from u0 across and v0 (its height there) up."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    v0 = y0 if v0 is None else v0
    yd.quad(t, r, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
            [(u0, v0), (u0 + length, v0), (u0 + length, v0 + y1 - y0), (u0, v0 + y1 - y0)], both)


def along(a, b, u):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return (a[0] + (b[0] - a[0]) * u / d, a[1] + (b[1] - a[1]) * u / d)


def holed(t, r, a, b, top, hole=None):
    """A whole wall with a doorway (from, to, head) left open."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    if hole is None:
        wall(t, r, a, b, 0.0, top)
        return
    u0, u1, head = hole
    wall(t, r, a, along(a, b, u0), 0.0, top)
    wall(t, r, along(a, b, u1), b, 0.0, top, u1)
    wall(t, r, along(a, b, u0), along(a, b, u1), head, top, u0)


def out(grow):
    """The footprint, its walls moved out by grow."""
    g, k = grow, grow * (math.sqrt(2) - 1)
    return [(X0 - g, Z1 + g), (X1 - CH + k, Z1 + g), (X1 + g, Z1 - CH + k), (X1 + g, Z0 - g), (X0 - g, Z0 - g)]


def slab(t, r, pts, y, at_box=(X0, Z1), down=False):
    """A flat floor, roof or ceiling over the five-cornered plan."""
    for q in ((0, 1, 2, 3), (0, 3, 4, 4)):
        c = [pts[i] for i in q]
        if down:
            c = c[::-1]
        yd.quad(t, r, [(x, y, z) for x, z in c], [(min(r.mw, max(0, x - at_box[0])), min(r.mh, max(0, at_box[1] - z))) for x, z in c])


def band(t, r, grow, y0, y1, cap=True, under=True):
    """A moulding round the building, proud of the wall by grow."""
    a, b = out(grow), out(0.0)
    for i in range(5):
        j = (i + 1) % 5
        wall(t, r, a[i], a[j], y0, y1, 0.0, 0.0)
        for y, on, flip in ((y1, cap, False), (y0, under, True)):
            if on:
                q = [(a[i][0], y, a[i][1]), (a[j][0], y, a[j][1]), (b[j][0], y, b[j][1]), (b[i][0], y, b[i][1])]
                if flip:
                    q = [q[1], q[0], q[3], q[2]]
                n = math.hypot(a[j][0] - a[i][0], a[j][1] - a[i][1])
                yd.quad(t, r, q, [(0, 0), (n, 0), (n, 0.08), (0, 0.08)])


def turned(cx, cz, wide, deep):
    """The corners of a box set across the cut corner: front left, front right, back right, back left (x, z)."""
    t, n = (D, -D), (D, D)
    return [(cx + t[0] * u + n[0] * v, cz + t[1] * u + n[1] * v)
            for u, v in ((-wide / 2, deep / 2), (wide / 2, deep / 2), (wide / 2, -deep / 2), (-wide / 2, -deep / 2))]


def lid(t, r, c, y, down=False):
    q = [(x, y, z) for x, z in c]
    yd.quad(t, r, q[::-1] if down else q)


def outside(t, p, far):
    walls = (("south", None), ("corner", DOOR), ("east", None), ("north", BACK), ("west", None))
    for i, (name, hole) in enumerate(walls):
        holed(t, p[name], POLY[i], POLY[(i + 1) % 5], TOP, None if far else hole)
    slab(t, p["roof"], POLY, ROOF)
    bay = turned(5.76, 4.16, 2.3, 0.92)
    wall(t, p["bay"], bay[0], bay[1], 4.36, 7.12, 0.0, 0.0)
    wall(t, p["bayside"], bay[3], bay[0], 4.36, 7.12, 0.0, 0.0)
    wall(t, p["bayside"], bay[1], bay[2], 4.36, 7.12, 0.0, 0.0)
    cap = turned(5.82, 4.22, 2.54, 1.12)
    lid(t, p["copper"], cap, 7.4 if far else 7.32)
    bx = 4.02
    for sx, a, b in ((1, (bx + 0.11, Z1 + 1.22), (bx + 0.11, Z1 + 0.26)), (-1, (bx - 0.11, Z1 + 0.26), (bx - 0.11, Z1 + 1.22))):
        wall(t, p["blade"], a, b, 4.15, 7.15, 0.0, 0.0)
    t.box((-6.2, 4.36, Z0 - 0.24), (0.94, 8.72, 0.62), p["stack"], sides="NEWU", per={"U": p["coping"]})
    if far:
        for i in (0, 1, 2):                                                       # the dark cornice still reads
            wall(t, p["cornice"], out(0.05)[i], out(0.05)[i + 1], 7.65, 8.15, 0.0, 0.0)
        return
    wall(t, p["blade"], (bx - 0.11, Z1 + 1.22), (bx + 0.11, Z1 + 1.22), 4.15, 7.15, 0.0, 0.0)
    t.box((bx, 7.16, Z1 + 0.74), (0.22, 0.02, 0.96), p["iron"], sides="U")
    for y in (4.55, 6.75):
        yd.beam(t, p["iron"], (bx, y, Z1), (bx, y, Z1 + 0.3), 0.08)
    for k, (y0, y1, c) in enumerate(((7.12, 7.32, cap), (4.18, 4.36, turned(5.79, 4.19, 2.42, 1.02)))):
        r = p["copper" if k == 0 else "iron"]
        for i, j in ((0, 1), (1, 2), (3, 0)):
            wall(t, r, c[i], c[j], y0, y1, 0.0, 0.0)
        lid(t, r, c, y0, True)
    band(t, p["belt"], 0.1, HG - 0.12, HG + 0.12)
    band(t, p["cornice"], 0.26, 7.65, 8.15)
    for i in range(5):                                                            # the parapet's inner face
        j = (i + 1) % 5
        wall(t, p["coping"], POLY[j], POLY[i], ROOF, TOP, 0.0, 0.0)
    crest = turned(5.4, 3.8, 3.48, 0.36)
    wall(t, p["crest"], crest[0], crest[1], 8.15, 8.81, 0.0, 0.0)
    wall(t, p["crest"], crest[2], crest[3], 8.15, 8.81, 0.0, 0.0)
    wall(t, p["crest"], crest[3], crest[0], 8.15, 8.81, 0.0, 0.0)
    wall(t, p["crest"], crest[1], crest[2], 8.15, 8.81, 0.0, 0.0)
    lid(t, p["coping"], crest, 8.81)
    # the alley: the open door, its hood, the cellar hatch and the kegs
    wall(t, p["door"], (-4.76, Z0 - 1.05), (-4.76, Z0 - 0.02), 0.02, 2.2, 0.0, 0.0, both=True)
    t.box((-4.2, 2.56, Z0 - 0.44), (1.84, 0.1, 0.9), p["iron"], sides="NEWUD")
    t.box((1.8, 0.2, Z0 - 0.72), (1.84, 0.4, 1.44), p["iron"], sides="NEW")
    yd.quad(t, p["hatch"], [(2.72, 0.4, Z0 - 1.44), (0.88, 0.4, Z0 - 1.44), (0.88, 0.68, Z0), (2.72, 0.68, Z0)])
    for x in (0.88, 2.72):
        q = [(x, 0.4, Z0 - 1.44), (x, 0.4, Z0), (x, 0.68, Z0)]
        sh.shape(t, p["iron"], q if x > 1 else q[::-1], [(0, 0), (1.0, 0), (1.0, 0.28)])
        sh.shape(t, p["iron"], q[::-1] if x > 1 else q, [(0, 0), (1.0, 0), (1.0, 0.28)])
    for kx, y in ((3.55, 0.32), (4.15, 0.32), (3.85, 0.92)):
        t.box((kx, y, Z0 - 0.45), (0.44, 0.6, 0.44), p["keg"], sides="NEWSU", per={"U": p["kegtop"]})
    # paving: at the corner door and the alley door
    c = [(X1 - CH - 0.2, Z1 + 0.3), (X1 + 0.3, Z1 + 0.3), (X1 + 0.3, Z1 - CH - 0.2), (X1, Z1 - CH), (X1 - CH, Z1)]
    for q in ((0, 1, 2, 3), (0, 3, 4, 4)):
        yd.quad(t, p["apron"], [(c[i][0], 0.038, c[i][1]) for i in q], [(c[i][0] - 3.8, 5.3 - c[i][1]) for i in q])
    yd.ground(t, p["apron"], -5.4, -3.0, Z0 - 1.1, Z0, 0.04)


def room(t, p):
    inner = [(X0 + WT, Z1 - WT), (X1 - CH - WT * 0.41, Z1 - WT), (X1 - WT, Z1 - CH - WT * 0.41), (X1 - WT, Z0 + WT), (X0 + WT, Z0 + WT)]
    mid = CHAM / 2
    ilen = math.hypot(inner[2][0] - inner[1][0], inner[2][1] - inner[1][1])
    holes = [None, (ilen / 2 - 0.78, ilen / 2 + 0.78, DOOR[2]), None, (BACK[0] - WT, BACK[1] - WT, BACK[2]), None]
    for i, name in enumerate(("in_s", "in_c", "in_e", "in_n", "in_w")):
        j = (i + 1) % 5
        a, b = inner[j], inner[i]                                                 # seen from within, so right to left
        hole = holes[i]
        if hole:
            n = math.hypot(b[0] - a[0], b[1] - a[1])
            hole = (n - hole[1], n - hole[0], hole[2])
        holed(t, p[name], a, b, CEIL, hole)
    slab(t, p["floor"], POLY, 0.04)
    slab(t, p["ceiling"], inner, CEIL, down=True)
    # the doorways' sides, so the wall has its thickness
    for i, u0, u1, head in ((1, DOOR[0], DOOR[1], DOOR[2]), (3, BACK[0], BACK[1], BACK[2])):
        a, b = POLY[i], POLY[i + 1]
        n = (-(b[1] - a[1]) / math.hypot(b[0] - a[0], b[1] - a[1]), (b[0] - a[0]) / math.hypot(b[0] - a[0], b[1] - a[1]))
        n = n if n[0] * (-a[0]) + n[1] * (-a[1]) > 0 else (-n[0], -n[1])
        pts = [along(a, b, u) for u in (u0, u1)]
        deep = [(x + n[0] * WT, z + n[1] * WT) for x, z in pts]
        wall(t, p["wood"], pts[0], deep[0], 0.0, head, 0.0, 0.0, both=True)
        wall(t, p["wood"], deep[1], pts[1], 0.0, head, 0.0, 0.0, both=True)
        lid(t, p["wood"], [pts[0], pts[1], deep[1], deep[0]], head, True)
        lid(t, p["wood"], [pts[0], pts[1], deep[1], deep[0]], head)
    # the bar
    t.box((-2.3, 0.56, -1.65), (6.2, 1.04, 0.64), p["counter"], sides="SNEW")
    t.box((-2.3, 1.12, -1.65), (6.36, 0.09, 0.8), p["counter"], sides="SNEWUD", per={"U": p["bartop"]})
    yd.beam(t, p["brass"], (-5.35, 0.2, -1.24), (0.75, 0.2, -1.24), 0.06)
    for x in (-3.6, -1.0):
        yd.beam(t, p["brass"], (x, 1.16, -1.65), (x, 1.6, -1.65), 0.12, ends=True)
    t.box((-2.3, 1.36, -4.35), (5.8, 2.64, 0.56), p["wood"], sides="SEWU", per={"S": p["backbar"]})
    for x in (-4.8, -3.8, -2.8, -1.8, -0.8, 0.2):                                  # stools
        yd.beam(t, p["chrome"], (x, 0.04, -0.82), (x, 0.74, -0.82), 0.09)
        t.box((x, 0.79, -0.82), (0.38, 0.1, 0.38), p["vinyl"], sides="SNEWUD")
    for x in (-4.5, -1.8, 0.9):                                                   # booths
        t.box((x, 0.74, 3.88), (0.86, 0.08, 1.24), p["wood"], sides="SNEWUD", per={"U": p["table"]})
        yd.beam(t, p["iron"], (x, 0.04, 3.88), (x, 0.7, 3.88), 0.14)
        for s in (-1, 1):
            t.box((x + s * 0.82, 0.27, 3.88), (0.52, 0.46, 1.24), p["wood"], sides="SNEW")
            t.box((x + s * 0.82, 0.5, 3.88), (0.52, 0.04, 1.24), p["vinyl"], sides="U")
            t.box((x + s * 1.04, 0.82, 3.88), (0.14, 0.68, 1.24), p["wood"], sides="SNEWU", per={("W" if s > 0 else "E"): p["vinyl"]})
        yd.beam(t, p["iron"], (x, 2.66, 3.88), (x, CEIL, 3.88), 0.03)
        t.box((x, 2.55, 3.88), (0.28, 0.22, 0.28), p["lamp"], sides="SNEWD")
    px, pz = 3.55, -2.25                                                          # the pool table
    t.box((px, 0.79, pz), (2.44, 0.26, 1.36), p["wood"], sides="SNEWUD", per={"U": p["felt"]})
    for dx in (-0.98, 0.98):
        for dz in (-0.48, 0.48):
            yd.beam(t, p["wood"], (px + dx, 0.04, pz + dz), (px + dx, 0.66, pz + dz), 0.16)
    t.box((px, 2.5, pz), (1.36, 0.22, 0.38), p["copper"], sides="SNEWU")
    t.box((px, 2.39, pz), (1.24, 0.01, 0.28), p["lamp"], sides="D")
    for dx in (-0.45, 0.45):
        yd.beam(t, p["iron"], (px + dx, 2.6, pz), (px + dx, CEIL, pz), 0.03)


def model(t, p, st, far):
    outside(t, p, far)
    if not far:
        t.inside()
        room(t, p)


ot.build(__file__, "oxgate_corner_bar", {"": dict(seed=677)}, paint, model,
         "Oxgate's corner bar: red brick and emerald woodwork, an oriel over the cut corner's open door, a flat upstairs, "
         "the alley door, and the room with its bar, booths and pool table.")
