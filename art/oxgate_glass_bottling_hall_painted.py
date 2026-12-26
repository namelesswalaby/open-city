"""Oxgate Glass & Bottling Works' bottling hall, painted: brick, pilasters and steel sash are pictures.

Run with:  python3 art/build.py oxgate_glass_bottling_hall_painted
Today's shape and solid (art/oxgate_glass_bottling_hall.py), its five saw-tooth north lights kept. The fillers work
days: cases stacked by both doors, a lunch bench, a few sash lights propped open against the heat.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

XW, XE, ZN, ZS = -64.0, 64.0, -47.0, 47.0
BRICK, TOP, DECK = "#a46a52", 9.72, 9.16
TEETH = [(-42.0 + 17.0 * i, -26.0 + 17.0 * i) for i in range(5)]
HIGH, LOW = 8.8 + 3.7, 8.8 + 0.55


def wall(r):
    ow.works_brick(r, BRICK)
    ow.stone_cope(r, 9.45, TOP)
    r.shade(r.box(0, 8.9, r.mw, 9.45), "#4a2418", 0.45)


def bay(r, inside=False):
    """Sixteen metres: half a pilaster at each edge and a window between them."""
    wall(r)
    for a, b in ((0.0, 0.45), (15.55, 16.0)):
        r.fill("#7d4e3b", r.box(a, 0, b, 8.9), 0.75)
    r.shade(r.box(0.45, 0, 0.75, 8.9), "#2e1a12", 0.5)
    ow.factory_window(r, 2.2, 3.3, 13.8, 6.9, 12, 4)
    r.fill("#cfc7b4", r.box(2.0, 6.98, 14.0, 7.2))
    for x in (2.4, 9.0, 13.4):
        r.drip(x, 3.1, 1.9, 0.16, "#4a3026", 0.45)
    ot.foot(r, 0.35)


def crates(r, x, n, rows):
    for j in range(rows):
        for i in range(n - j % 2):
            a, b = x + i * 0.75 + 0.35 * (j % 2), 0.02 + j * 0.42
            r.fill(("#b9883f", "#a8763a", "#c49a52")[(i + j) % 3], r.box(a, b, a + 0.7, b + 0.39))
            r.fill("#2e4a36", r.box(a + 0.1, b + 0.3, a + 0.6, b + 0.39))


def paint(s, st):
    p = {}
    p["bay"] = r = ot.strip(s, "window bay", 16.0, TOP)
    bay(r)
    p["brick"] = r = ot.strip(s, "plain brick", 16.0, TOP, 30)
    wall(r)
    r.drip(5.0, 9.4, 6.0, 0.4, "#3a241c", 0.45)
    r.drip(11.5, 9.4, 3.0, 0.3, "#3a241c", 0.4)
    ot.foot(r, 0.35)
    for name, mirror in (("door west", 1), ("door east", -1)):
        p[name] = r = ot.block(s, name, 15.1, 7.2, 44)
        wall_y = r.mh
        ow.brickband(r, 1.2, wall_y, BRICK)
        ow.concrete(r, 0.0, 1.2)
        ow.factory_window(r, 1.75, 5.2, 13.35, 6.9, 12, 2)
        r.fill("#cfc7b4", r.box(5.55, 3.8, 9.55, 4.05))
        r.fill("#3f474f", r.box(5.85, 0.0, 9.25, 3.8))
        for x in (5.95, 7.6):
            r.raised(x, 0.2, x + 1.55, 1.7, 0.08)
            ow.factory_window(r, x + 0.2, 2.3, x + 1.35, 3.4, 2, 2)
        r.fill("#15181c", r.box(7.52, 0.0, 7.58, 3.8))
        r.fill("#c9a03a", r.box(7.2, 1.85, 7.38, 1.98))
        crates(r, 1.2 if mirror > 0 else 10.6, 4, 4)
        x = 10.3 if mirror > 0 else 2.0
        r.fill("#5a4028", r.box(x, 0.45, x + 2.4, 0.56))                        # the lunch bench, a pail left on it
        for a in (x + 0.15, x + 2.1):
            r.fill("#3a2a1a", r.box(a, 0.0, a + 0.14, 0.45))
        r.fill("#8a9096", r.box(x + 1.5, 0.56, x + 1.9, 0.9))
        ot.foot(r, 0.3)
    p["tooth glass"] = r = ot.strip(s, "north light", 16.0, 3.4, 32)
    r.fill("#555c63")
    for x in np.arange(0, 16, 4.0):
        ow.factory_window(r, x + 0.25, 0.45, x + 3.75, 3.05, 5, 2, lit=True)
    r.fill("#33383e", r.box(0, 3.15, 16, 3.4))
    p["tooth roof"] = r = ot.strip(s, "saw tooth roof", 16.0, 16.3, 16)
    r.fill("#565c62")
    for x in np.arange(0, 16, 1.0):
        r.shade(r.box(x, 0, x + 0.14, r.mh), "#1c2024", 0.4)
    r.mottle(4.0, 3.0, 0.14)
    for x in (2.4, 7.3, 13.1):
        r.drip(x, r.mh * 0.8, 9.0, 0.7, ow.RUSTY, 0.45)
    r.shade(1 - op.ramp(r.Y, 0.0, 1.6), "#201c18", 0.5)
    p["tooth end"] = r = ot.block(s, "saw tooth end", 16.0, 3.7, 32)
    r.fill("#8a9096")
    for x in np.arange(0, 16, 0.5):
        r.shade(r.box(x, 0, x + 0.1, 3.7), "#2c3136", 0.4)
    r.mottle(3.0, 1.0, 0.14)
    r.drip(5.0, 2.8, 2.4, 0.3, ow.RUSTY, 0.5)
    p["roof"] = r = ot.block(s, "deck", 127.0, 93.0, wide=384)
    op.tar(r, seams=9.0)
    r.shade(1.0, "#3a3c42", 0.3)
    p["cope"] = ot.flat(s, "coping", "#bcb5a7", 0.12)
    p["sign"] = r = ot.block(s, "sign", 26.0, 1.9, wide=520)
    ow.signboard(r)
    p["iron"] = r = ot.block(s, "collar steel", 4.5, 0.5, wide=200)
    ow.steelwork(r)
    p["mouth"] = r = ot.block(s, "belt mouth", 3.96, 4.3, 40)
    ow.belt_mouth(r)
    return p


def model(t, p, st, far):
    t.stretch = True
    for way, z in (("south", ZS), ("north", ZN)):
        t.face(way, XW, -56.0, 0, TOP, z, p["brick"], ground=False)
        t.face(way, -56.0, 56.0, 0, TOP, z, p["bay"], ground=False)
        t.face(way, 56.0, XE, 0, TOP, z, p["brick"], ground=False)
    for way, x in (("east", XE), ("west", XW)):
        t.face(way, ZN, -40.0, 0, TOP, x, p["brick"], ground=False)
        t.face(way, -40.0, -8.0, 0, TOP, x, p["bay"], ground=False)
        t.face(way, -8.0, 8.0, 0, TOP, x, p["brick"], ground=False)
        t.face(way, 8.0, 40.0, 0, TOP, x, p["bay"], ground=False)
        t.face(way, 40.0, ZS, 0, TOP, x, p["brick"], ground=False)
    if far:
        t.flat_up(XW, XE, ZN, ZS, DECK, p["roof"], whole=True)
    else:
        ot.parapet(t, p, XW, XE, ZN, ZS, DECK, TOP, 0.6, p["roof"], p["cope"], p["cope"])
    a, b = XW + 3.0, XE - 3.0
    for z0, z1 in TEETH:
        t.face("north", a, b, DECK, HIGH, z0 - 0.02, p["tooth glass"], Y0=HIGH - 3.4, ground=False)
        sh.shape(t, p["tooth roof"], [(a, LOW, z1), (b, LOW, z1), (b, HIGH, z0), (a, HIGH, z0)], [(0, 0), (b - a, 0), (b - a, 16.3), (0, 16.3)])
        for x, way in ((b, 1), (a, -1)):
            pts = [(x, DECK, z1), (x, DECK, z0), (x, HIGH, z0), (x, LOW, z1)]
            at = [(16, 0), (0, 0), (0, 3.34), (16, 0.19)]
            if way < 0:
                pts, at = [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]]
            sh.shape(t, p["tooth end"], pts, at)
    t.face("south", -13.0, 13.0, 6.65, 8.55, ZS + 0.12, p["sign"], whole=True, ground=False)
    t.face("west", 11.0, 33.0, 6.65, 8.55, XW - 0.12, p["sign"], whole=True, ground=False)
    if far:
        return
    for dx, r in ((-32.0, "door west"), (32.0, "door east")):
        t.face("south", dx - 7.55, dx + 7.55, 0, 7.2, ZS + 0.06, p[r], whole=True, ground=False)
    ow.collar(t, p["iron"], p["mouth"], XW, -1, 0.0)
    ow.collar(t, p["iron"], p["mouth"], XE, 1, 0.0)


ot.build(__file__, "oxgate_glass_bottling_hall", {"": {"seed": 1912}}, paint, model,
         "Oxgate Glass & Bottling Works' bottling hall, painted: red brick with pilasters and wide steel sash, five "
         "saw-tooth north lights, two service doors on the south, a conveyor collar at each end and two blank sign boards.")
