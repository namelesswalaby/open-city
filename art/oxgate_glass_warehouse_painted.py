"""Oxgate Glass & Bottling Works' warehouse, painted: ribs, brick, dock doors and bumpers are pictures.

Run with:  python3 art/build.py oxgate_glass_warehouse_painted
Today's shape and solid (art/oxgate_glass_warehouse.py). The day shift is loading: one door in four is rolled half up on
cases of empties, pallets wait on the dock and the lift truck has left its black turns on the concrete.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

XW, XE, ZN, ZF = -79.0, 79.0, -98.0, 95.6          # the walls; ZF is the dock doors' wall
ZS = 98.0                                          # the apron's edge
BRICK, TOP, DECK = "#8d5142", 11.19, 10.76
DOORS = [-65.0 + 10.0 * k for k in range(14)]
VENTS = [(x, z) for x in (-52.0, -18.0, 18.0, 52.0) for z in (-66.0, -22.0, 22.0, 62.0)]


def wall_face(r, bay, at):
    ow.cladding(r, 4.2, 10.4, bay=bay, at=at)
    ow.brickband(r, 1.2, 4.2, BRICK)
    ow.concrete(r, 0.0, 1.2)
    r.fill("#d0c6b0", r.box(0, 4.14, r.mw, 4.34))
    r.shade(r.box(0, 3.92, r.mw, 4.14), "#2e1c14", 0.45)
    ow.coping(r, 10.4, TOP)


def cases(r, x, y, n, rows):
    for j in range(rows):
        for i in range(n - (j == rows - 1 and n > 2)):
            a, b = x + i * 0.62 + 0.05 * (j % 2), y + j * 0.36
            r.fill(("#b9883f", "#a8763a", "#c49a52")[(i + j) % 3], r.box(a, b, a + 0.58, b + 0.33))
            r.fill("#2e4a36", r.box(a + 0.08, b + 0.25, a + 0.5, b + 0.33))


def paint(s, st):
    p = {}
    p["plain"] = r = ot.strip(s, "warehouse wall", 32.0, TOP, 28)
    wall_face(r, 16.0, 8.0)
    ot.foot(r, 0.35)
    p["dock"] = r = ot.strip(s, "dock doors", 40.0, TOP)
    wall_face(r, 100.0, -50.0)
    for k in range(4):
        c = 5.0 + 10.0 * k
        r.fill("#34302a", r.box(c - 1.8, 1.2, c + 1.8, 4.95))
        r.fill("#dbd6c8", r.box(c - 1.55, 1.2, c + 1.55, 4.7))
        for y in np.arange(1.45, 4.6, 0.3):
            r.shade(r.box(c - 1.55, y, c + 1.55, y + 0.06), "#3a3630", 0.55)
        r.shade(r.box(c - 1.55, 1.2, c + 1.55, 2.1) * r.noise(0.5, 0.4), "#6a5238", 0.5)
        if k == 2:                                                              # half up, the morning's empties behind
            r.fill("#17140f", r.box(c - 1.55, 1.2, c + 1.55, 3.3))
            cases(r, c - 1.35, 1.22, 4, 4)
            r.fill("#8a8578", r.box(c - 1.55, 3.3, c + 1.55, 3.46))
        else:
            r.fill("#2c3136", r.box(c - 0.14, 1.45, c + 0.14, 1.58))
        for side in (-1, 1):                                                    # bumpers on the apron's face
            r.fill("#1e2022", r.box(c + side * 1.72 - 0.16, 0.7, c + side * 1.72 + 0.16, 1.25))
        r.fill("#d4a428", r.box(c - 1.8, 1.14, c + 1.8, 1.26))
        r.drip(c + 1.2, 6.4, 1.6, 0.2, "#6a4a30", 0.4)
    cases(r, 7.3, 1.22, 2, 3)
    cases(r, 37.4, 1.22, 3, 2)
    r.shade(r.box(0, 3.4, r.mw, 5.2) * op.ramp(r.Y, 3.4, 5.2), "#2a2018", 0.55)     # under the canopy
    p["apron"] = r = ot.strip(s, "dock floor", 24.0, 2.4)
    r.fill("#96908a")
    r.mottle(2.0, 0.8, 0.14)
    for x in np.arange(0, 24, 4.0):
        r.shade(r.box(x, 0, x + 0.07, 2.4), "#3a342c", 0.55)
    r.fill("#d4a428", r.box(0, 0.04, 24, 0.22), 0.85)
    for cx in (3.0, 11.5, 19.0):
        for q in (0.75, 1.15):
            r.fill("#2a2622", np.maximum(r.oval(cx, 0.2, q * 1.6, q) - r.oval(cx, 0.2, q * 1.6 - 0.14, q - 0.14), 0), 0.5)
    p["canopy"] = r = ot.strip(s, "canopy iron", 24.0, 3.2, 24)
    r.fill("#3b4046")
    r.mottle(2.0, 1.0, 0.16)
    for x in np.arange(0, 24, 0.8):
        r.shade(r.box(x, 0, x + 0.16, 3.2), "#10141a", 0.45)
    for x in (3.0, 9.5, 20.0):
        r.drip(x, 3.2, 2.6, 0.5, ow.RUSTY, 0.55)
    p["edge"] = r = ot.strip(s, "canopy edge", 24.0, 0.3, 40)
    r.fill("#4c535a")
    r.light(r.box(0, 0.22, 24, 0.3), "#c8d0d4", 0.5)
    for x in np.arange(0, 24, 3.0):
        r.drip(float(x), 0.28, 0.28, 0.5, ow.RUSTY, 0.5)
    p["roof"] = r = ot.block(s, "roof", 156.0, 192.0, wide=448)
    op.tar(r, seams=11.0)
    r.shade(1.0, "#3a3c42", 0.3)
    for x, z in VENTS:
        r.shade(r.box(x + 78 - 0.5, 96 - z - 3.6, x + 78 + 3.4, 96 - z + 0.5, 0.8), "#14100c", 0.45)
    p["cope"] = ot.flat(s, "coping", "#565d64", 0.12)
    p["sign"] = r = ot.block(s, "sign", 32.0, 2.2, wide=640)
    ow.signboard(r)
    p["iron"] = r = ot.block(s, "collar steel", 4.5, 0.5, wide=200)
    ow.steelwork(r)
    p["mouth"] = r = ot.block(s, "belt mouth", 3.96, 4.3, 40)
    ow.belt_mouth(r)
    p["vent"] = r = ot.block(s, "fan side", 3.1, 1.7, 36)
    ow.ventface(r)
    p["fan"] = r = ot.block(s, "fan top", 3.1, 3.1, 24)
    r.fill("#3a3f44")
    r.fill("#14171a", r.oval(1.55, 1.55, 1.15, 1.15))
    for q in (-1, 1):
        r.fill("#8a9096", r.line(0.6, 1.55 - 0.95 * q, 2.5, 1.55 + 0.95 * q, 0.34))
    r.fill("#8a9096", r.oval(1.55, 1.55, 0.3, 0.3))
    p["post"] = r = ot.block(s, "bollard", 0.22, 1.1, wide=16)
    r.fill("#d4a428")
    r.fill("#2a2622", r.box(0, 0.62, 0.22, 0.82))
    r.shade(r.box(0, 0, 0.22, 0.3) * r.noise(0.1, 0.1), "#4a3420", 0.7)
    return p


def model(t, p, st, far):
    t.stretch = True
    t.face("west", ZN, ZF, 0, TOP, XW, p["plain"], ground=False)
    t.face("east", ZN, ZF, 0, TOP, XE, p["plain"], ground=False)
    t.face("north", XW, XE, 0, TOP, ZN, p["plain"], ground=False)
    t.face("south", XW, -70.0, 0, TOP, ZF, p["plain"], ground=False)
    t.face("south", -70.0, 70.0, 0, TOP, ZF, p["dock"], ground=False)
    t.face("south", 70.0, XE, 0, TOP, ZF, p["plain"], A0=-70.0 + 16.0, ground=False)
    if far:
        t.flat_up(XW, XE, ZN, ZF, DECK, p["roof"], whole=True)
    else:
        ot.parapet(t, p, XW, XE, ZN, ZF, DECK, TOP, 0.56, p["roof"], p["cope"], p["cope"])
    t.flat_up(XW, XE, ZF, ZS, 1.2, p["apron"])
    t.face("south", XW, XE, 0, 1.2, ZS, p["plain"], A0=XW + 3.0)
    for way, x in (("west", XW), ("east", XE)):
        t.face(way, ZF, ZS, 0, 1.2, x, p["plain"])
    # the canopy
    a, b, z0, z1 = XW + 3.0, XE - 3.0, ZF, 98.7
    t.flat_up(a, b, z0, z1, 5.35, p["canopy"])
    t.face("south", a, b, 5.05, 5.35, z1, p["edge"], ground=False)
    t.face("south", -16.0, 16.0, 6.7, 8.9, ZF + 0.12, p["sign"], whole=True, ground=False)
    t.face("east", -25.0, 5.0, 6.7, 8.9, XE + 0.12, p["sign"], whole=True, ground=False)
    if far:
        for x, z in VENTS[1::3]:
            ow.vent(t, p["vent"], p["fan"], x, DECK, z)
        return
    t.flat_up(a, b, z0, z1, 5.05, p["canopy"], down=True)
    for way, x in (("west", a), ("east", b)):
        t.face(way, z0, z1, 5.05, 5.35, x, p["edge"], ground=False)
    for dx in DOORS:
        x = dx + 5.0
        cv.thin(t, p["iron"], [(x, 6.9, ZF), (x, 5.35, 98.45), (x, 5.45, 98.5), (x, 7.03, ZF)],
                [(0, 0), (3.4, 0), (3.4, 0.1), (0, 0.1)])
        for side in (-2.3, 2.3):
            t.box((dx + side, 0.55, 98.45), (0.22, 1.1, 0.22), p["post"], sides="SNEW")
    for x, z in VENTS:
        ow.vent(t, p["vent"], p["fan"], x, DECK, z)
    ow.collar(t, p["iron"], p["mouth"], XE, 1, 50.0)


ot.build(__file__, "oxgate_glass_warehouse", {"": {"seed": 1911}}, paint, model,
         "Oxgate Glass & Bottling Works' warehouse, painted: ribbed steel over a brick dado, fourteen dock doors under a "
         "long steel canopy, yellow bollards, roof fans, the conveyor collar on the east wall and two blank sign boards.")
