"""The old county hospital, now flats, painted: five floors of brick ward, the sun porches at both ends, the new lift.

Run with:  python3 art/build.py oxgate_old_hospital_flats_painted
Today's shape and solid (art/oxgate_old_hospital_flats.py). People live where the wards were: blinds all at their own
height, a quilt airing in a sun porch, a bicycle and plants behind the glass, a mail wall where the admitting desk was.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

W, E, ZN, ZS = -27.0, 27.0, 2.0, 18.0            # the ward bar
SW, SE, SN = -9.0, 9.0, -16.0                    # the rear stem
T, FY, ST, PARA = 0.46, 0.72, 3.60, 19.65
FLOORS = [FY + k * ST for k in range(5)]
ROOF = FY + 5 * ST
DOOR, AMB, PASS = (0.0, 2.20, FY, FY + 3.30), (-6.50, 2.00, FY, FY + 2.35), (0.0, 3.60, FY, FY + 2.70)
BRICK, LIME, LIGHT, BRONZE, DOORRED = "#9e553c", "#d5cec0", "#e6e1d5", "#31363b", "#5b2d23"


def ward(r):
    """Brick, the limestone plinth, a belt under every floor and the parapet's coping; r's foot is the ground."""
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#c0a890", lively=0.38)
    r.mottle(4.5, 2.8, 0.13)
    r.fill(LIME, r.box(0, 0, r.mw, FY))
    r.shade(r.box(0, 0.36, r.mw, 0.40), "#6a6458", 0.7)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.6)) * r.noise(0.9, 0.3), "#3a3426", 0.6)
    for y in [f - 0.08 for f in FLOORS[1:]] + [ROOF + 0.04]:
        r.fill(LIGHT, r.box(0, y - 0.09, r.mw, y + 0.09))
        r.shade(r.box(0, y - 0.2, r.mw, y - 0.09), "#3a241a", 0.45)
    r.fill(LIGHT, r.box(0, PARA - 0.04 - 0.14, r.mw, PARA))
    r.shade(r.box(0, ROOF + 0.13, r.mw, ROOF + 0.5), "#3a241a", 0.2)


def window(r, c, floor, i, w=1.70):
    y0, y1 = floor + 0.90, floor + 2.80
    r.fill(LIGHT, r.box(c - w / 2 - 0.12, y1, c + w / 2 + 0.12, y1 + 0.18))
    r.raised(c - w / 2 - 0.12, y1, c + w / 2 + 0.12, y1 + 0.18, 0.03)
    r.fill("#4a3c34", r.box(c - w / 2, y0, c + w / 2, y1))
    blind = (0.0, 0.35, 0.55, 0.2, 0.0, 0.8, 0.1)[i % 7]
    for k, (a, b) in enumerate(((c - w / 2 + 0.07, c - 0.03), (c + 0.03, c + w / 2 - 0.07))):
        op.pane(r, a, y0 + 0.07, b, y1 - 0.07, blind, seed_x=i * 1.3 + k)
    r.fill(BRONZE, r.box(c - w / 2, (y0 + y1) / 2 - 0.03, c + w / 2, (y0 + y1) / 2 + 0.03))
    kind = (i * 5 + 2) % 13
    if kind == 3:                                                               # curtains
        col = ("#a8463a", "#d8b84a", "#5a7a9a", "#7a9a6a")[i % 4]
        r.fill(col, r.box(c - w / 2 + 0.07, y0 + 0.07, c - w / 2 + 0.38, y1 - 0.07), 0.9)
        r.fill(col, r.box(c + w / 2 - 0.38, y0 + 0.07, c + w / 2 - 0.07, y1 - 0.07), 0.9)
    elif kind == 7:                                                             # a window unit
        r.fill("#cbc3b1", r.box(c + 0.1, y0 + 0.05, c + w / 2 - 0.1, y0 + 0.55))
        for k in range(4):
            r.fill("#6d675c", r.box(c + 0.16, y0 + 0.12 + 0.1 * k, c + w / 2 - 0.16, y0 + 0.16 + 0.1 * k))
        r.drip(c + 0.5, y0 - 0.15, 1.0, 0.16, "#8a4a24", 0.55)
    elif kind == 10:                                                            # plants on the sill
        for k in range(4):
            x = c - w / 2 + 0.25 + 0.28 * k
            r.fill("#a85a34", r.box(x - 0.08, y0 + 0.07, x + 0.08, y0 + 0.22))
            r.fill("#4a7a3a", r.oval(x, y0 + 0.34, 0.13, 0.15))
    r.fill(LIGHT, r.box(c - w / 2 - 0.1, y0 - 0.14, c + w / 2 + 0.1, y0))
    r.shade(r.box(c - w / 2 - 0.08, y0 - 0.32, c + w / 2 + 0.08, y0 - 0.14), "#2a1a14", 0.45)
    r.drip(c - w / 2, y0 - 0.14, 0.5 + 0.12 * (i % 7), 0.12, "#3a241a", 0.45)
    r.drip(c + w / 2, y0 - 0.14, 0.4 + 0.09 * (i % 5), 0.1, "#e8d8c0", 0.3)


def elevation(s, name, length, xs, seed=0, px=24, floors=range(5), skip=()):
    r = ot.block(s, name, length, PARA, px)
    ward(r)
    i = seed
    for c in xs:
        for f in floors:
            if (round(c, 1), f) not in skip:
                window(r, c, FLOORS[f], i)
            i += 1
    for _ in range(int(length / 3)):
        r.drip(float(r.rng.uniform(0.3, length - 0.3)), PARA - 0.18, float(r.rng.uniform(0.8, 3.0)), float(r.rng.uniform(0.15, 0.4)), "#3a241a", 0.35)
    return r


def porch(s, name, width, bays, seed):
    """One face of a sun porch stack: brick aprons and piers, the glass between, five floors of it."""
    r = ot.block(s, name, width, ROOF + 0.26, 30 if width > 5 else 40)
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#c0a890", lively=0.38)
    r.mottle(3.0, 2.5, 0.13)
    r.fill(LIME, r.box(0, 0, width, FY))
    pier = 0.72 if width > 5 else 0.0
    end = pier if pier else 0.34
    for f, fy in enumerate(FLOORS):
        y0, y1 = fy + 1.04, fy + 3.58
        a0, a1 = (pier, width - pier) if pier else (0.2, width - 0.2)
        r.fill(BRONZE, r.box(a0, y0, a1, y1))
        step = (a1 - a0) / bays
        for k in range(bays):
            a, b = a0 + k * step + 0.05, a0 + (k + 1) * step - 0.05
            h = (f * 3 + k + seed) % 9
            op.pane(r, a, y0 + 0.06, b, fy + 2.52, 0.5 if h == 4 else 0.0, seed_x=k + f * 2.1)
            op.pane(r, a, fy + 2.60, b, y1 - 0.06, 0.0, seed_x=k + f * 2.1)
            if h == 1:                                                          # a quilt airing
                r.fill("#c8504a", r.box(a, y0 + 0.06, b, y0 + 0.75))
                for q in range(3):
                    r.fill(("#e8e0cc", "#d8b84a", "#5a7a9a")[q], r.box(a + 0.05 + q * 0.3, y0 + 0.2, a + 0.25 + q * 0.3, y0 + 0.6))
            elif h == 6:                                                        # a big plant
                r.fill("#3f6a34", r.oval((a + b) / 2, y0 + 0.75, step * 0.3, 0.55))
                r.fill("#a85a34", r.box((a + b) / 2 - 0.22, y0 + 0.06, (a + b) / 2 + 0.22, y0 + 0.4))
            elif h == 8 and f:                                                  # a bicycle, brought upstairs
                for x in (a + 0.2, b - 0.2):
                    r.fill("#24282a", np.maximum(r.oval(x, y0 + 0.4, 0.3, 0.3) - r.oval(x, y0 + 0.4, 0.22, 0.22), 0))
                r.fill("#c8402e", r.line(a + 0.2, y0 + 0.4, b - 0.3, y0 + 0.75, 0.06))
                r.fill("#c8402e", r.line(b - 0.3, y0 + 0.75, b - 0.2, y0 + 0.4, 0.06))
        r.fill(LIGHT, r.box(0, fy + 0.88, width, fy + 1.04))
        r.shade(r.box(0, fy + 0.7, width, fy + 0.88), "#3a241a", 0.45)
        r.drip(float(r.rng.uniform(0.5, width - 0.5)), fy + 0.88, 0.8, 0.3, "#3a241a", 0.4)
    r.fill(LIGHT, r.box(0, ROOF - 0.16, width, ROOF + 0.26))
    r.shade(r.box(0, ROOF - 0.3, width, ROOF - 0.16), "#3a241a", 0.45)
    r.shade(r.box(0, 0, end, ROOF), "#3a241a", 0.12)
    return r


def paint(s, st):
    p = {}
    p["frontw"] = elevation(s, "front west", 22.0, [4.0, 8.0, 12.0, 16.0, 20.0], seed=0, px=30)
    p["fronte"] = elevation(s, "front east", 22.0, [2.0, 6.0, 10.0, 14.0, 18.0], seed=4, px=30)
    r = p["centre"] = elevation(s, "front centre", 10.0, [2.6, 5.0, 7.4], seed=9, px=36, floors=range(1, 5))
    r.fill(LIGHT, r.box(1.0, FY, 9.0, 4.94))                                    # the carved stone doorway
    r.mottle(1.0, 0.7, 0.05)
    for y in (1.6, 2.5, 3.4, 4.08):
        r.shade(r.box(1.0, y, 9.0, y + 0.04), "#8a8272", 0.6)
    r.shade(r.box(3.6, FY, 6.4, 4.12), "#3a2c22", 0.35)
    r.drip(2.6, 4.0, 1.6, 0.4, "#8a7a62", 0.4)
    p["backbar"] = elevation(s, "back of the bar", 18.0, [4.0, 8.5, 13.0], seed=13, px=20)
    p["end"] = elevation(s, "ward end", 16.0, [], seed=2, px=16)
    p["stemw"] = elevation(s, "stem west", 18.0, [3.5, 7.5, 11.5, 15.2], seed=21, px=22)           # seen: left is north
    r = p["steme"] = elevation(s, "stem east", 18.0, [2.8, 6.5, 10.5, 14.5], seed=6, px=22, skip={(6.5, 0), (10.5, 0)})
    r.fill(LIME, r.box(18.0 - 8.5 - 1.3, FY + 2.35, 18.0 - 8.5 + 1.3, FY + 2.75))   # z -6.5 is 8.5 m along from the south end
    p["rear"] = elevation(s, "stem rear", 18.0, [2.8, 15.2], seed=17, px=22)
    p["porchf"] = porch(s, "porch front", 10.2, 6, 0)
    p["porchs"] = porch(s, "porch side", 3.4, 2, 4)

    p["parapet"] = r = ot.strip(s, "parapet inside", 8.0, PARA - ROOF, 40)
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#c0a890", lively=0.38)
    r.shade(r.box(0, 0, 8, 0.25), "#14100c", 0.55)
    p["cope"] = hm.coping(s, LIGHT)
    p["roof"] = hm.tar(s, "roof", 32.0, 16.0)
    p["light"] = r = ot.block(s, "stone", 2.0, 1.0, 40)
    r.fill(LIGHT)
    r.mottle(0.5, 0.4, 0.12)
    r.shade(r.box(0, 0, 2, 0.06), "#6a6252", 0.5)
    p["pilaster"] = r = ot.block(s, "pilaster", 0.76, 3.36, 48)
    r.fill(LIGHT)
    r.mottle(0.4, 0.5, 0.1)
    r.raised(0.14, 0.5, 0.62, 2.9, 0.05, sunk=True)
    r.fill("#c8c0ac", r.box(0, 3.1, 0.76, 3.36))
    r.shade((1 - op.ramp(r.Y, 0, 0.6)) * r.noise(0.3, 0.2), "#5a4a36", 0.6)
    p["sign"] = r = ot.block(s, "sign", 6.8, 0.64, 56)
    r.fill("#ece6d8")
    r.mottle(1.0, 0.3, 0.09)
    r.raised(0.06, 0.06, 6.74, 0.58, 0.04, sunk=True)
    for x in (0.8, 3.3, 6.0):
        r.drip(x, 0.6, 0.4, 0.14, "#8a7a5a", 0.4)
    p["transom"] = r = ot.block(s, "transom", 2.2, 0.8, 48)
    ot.glazing(r, 0.08, 0.1, 2.12, 0.72, 3, BRONZE)
    p["step"] = r = ot.block(s, "step", 5.8, 0.42, 48)
    r.fill(LIME)
    r.mottle(0.6, 0.3, 0.2)
    r.shade(r.box(0, 0, 5.8, 0.05), "#4a4438", 0.6)
    r.fill("#a8a294", r.oval(2.9, 0.2, 1.0, 0.14, 0.4), 0.6)
    p["riser"] = r = ot.block(s, "riser", 5.8, 0.18, 48)
    r.fill("#a9a294")
    r.shade(r.box(0, 0, 5.8, 0.06), "#3a3428", 0.6)
    p["iron"] = ot.flat(s, "bronze", BRONZE, 0.1)
    p["leaf"] = r = ot.block(s, "door leaf", 0.94, 2.46, 48)
    r.fill(DOORRED)
    r.mottle(0.1, 0.8, 0.18)
    ot.glazing(r, 0.14, 1.25, 0.8, 2.3, 1, "#3a2018")
    r.raised(0.14, 0.2, 0.8, 1.05, 0.05, sunk=True)
    r.fill("#c8a146", r.box(0.78, 1.0, 0.84, 1.18))
    p["gleaf"] = r = ot.block(s, "glass leaf", 0.9, 2.30, 40)
    r.fill(BRONZE)
    ot.glazing(r, 0.08, 0.14, 0.82, 2.2, 1, "#8a9298", False, True)
    r.fill("#c8ccd0", r.box(0.14, 1.0, 0.76, 1.07))
    p["walk"] = r = ot.block(s, "walk", 4.2, 4.2, 30)
    r.fill("#b4b0a6")
    r.mottle(0.9, 0.7, 0.14)
    for k in (1.4, 2.8):
        r.shade(r.box(k, 0, k + 0.04, 4.2), "#4a463c", 0.6)
        r.shade(r.box(0, k, 4.2, k + 0.04), "#4a463c", 0.6)
    p["ramp"] = r = ot.block(s, "ramp", 2.2, 8.7, 28)
    r.fill("#b4b0a6")
    r.mottle(0.6, 0.7, 0.16)
    for k in range(1, 40):
        r.shade(r.box(0.1, 0.22 * k, 2.1, 0.22 * k + 0.03), "#5a564c", 0.35)
    r.fill("#e0b030", r.box(0, 0, 2.2, 0.14))
    r.fill("#e0b030", r.box(0, 8.56, 2.2, 8.7))
    p["concrete"] = ot.flat(s, "concrete", "#96938b", 0.18)
    p["canopy"] = r = ot.strip(s, "canopy edge", 8.0, 0.36, 56)
    r.fill(LIME)
    r.mottle(1.2, 0.3, 0.14)
    r.shade(r.box(0, 0.08, 8, 0.12), "#6a6252", 0.6)
    r.drip(2.0, 0.36, 0.3, 0.3, "#6a5a48", 0.45)
    r.drip(5.7, 0.36, 0.25, 0.2, "#6a5a48", 0.45)
    p["under"] = r = ot.block(s, "canopy under", 5.2, 6.4, 20)
    r.fill("#cfc8ba")
    r.mottle(1.0, 1.0, 0.12)
    r.fill("#f5e3ba", r.box(1.0, 1.6, 3.4, 4.8))
    r.shade(r.box(2.15, 1.6, 2.25, 4.8), "#6a5a3a", 0.5)
    op.glows(r, 1.0, 1.6, 3.4, 4.8)
    p["pier"] = r = ot.block(s, "pier", 0.64, 4.30, 48)
    op.brick(r, BRICK, course=0.15, length=0.3, mortar="#c0a890", lively=0.4)
    r.fill(LIME, r.box(0, 0, 0.64, 0.8))
    r.fill(LIGHT, r.box(0, 4.05, 0.64, 4.3))
    r.shade((1 - op.ramp(r.Y, 0.8, 1.6)) * r.box(0, 0.8, 0.64, 1.6), "#3a241a", 0.45)
    # the new lift tower
    p["lift"] = r = ot.block(s, "lift back", 6.4, 22.9, 26)
    r.fill("#5a6269")
    r.mottle(2.0, 3.0, 0.1)
    for y in [1.4 + 1.2 * k for k in range(18)]:
        r.shade(r.box(0, y, 6.4, y + 0.04), "#14181c", 0.55)
    r.fill("#2c3136", r.box(1.9, 1.7, 4.5, 19.5))
    for k in range(5):
        for j in range(2):
            op.pane(r, 2.05 + 1.17 * j, FLOORS[k] + 0.55, 3.18 + 1.17 * j, FLOORS[k] + 3.35, seed_x=k + j)
    for x in (0.0, 2.0, 4.4, 6.26):
        r.fill("#2c3136", r.box(x, 0, x + 0.14, 22.9))
    for y in FLOORS[1:] + [ROOF]:
        r.fill("#2c3136", r.box(0, y - 0.11, 6.4, y + 0.11))
        r.drip(float(r.rng.uniform(0.3, 6.0)), y - 0.11, 1.4, 0.25, "#8a4a24", 0.35)
    r.fill("#2c3136", r.box(0, 22.55, 6.4, 22.9))
    p["liftside"] = r = ot.block(s, "lift side", 3.4, 22.9, 20)
    r.fill("#5a6269")
    r.mottle(1.2, 3.0, 0.1)
    for y in [1.4 + 1.2 * k for k in range(18)]:
        r.shade(r.box(0, y, 3.4, y + 0.04), "#14181c", 0.55)
    for y in FLOORS[1:] + [ROOF]:
        r.fill("#2c3136", r.box(0, y - 0.11, 3.4, y + 0.11))
    r.fill("#2c3136", r.box(0, 22.55, 3.4, 22.9))
    r.drip(1.0, 22.5, 6.0, 0.5, "#3a2a20", 0.3)

    # indoors: the ground floor, 3.36 high
    hi = FLOORS[1] - 0.24 - FY

    def plaster(name, length, px=30):
        r = ot.block(s, name, length, hi, px)
        hm.wall_in(r, "#ece7dc", "#7f9a8a", 1.1)
        r.shade(r.box(0, 1.06, length, 1.13), "#2a3a30", 0.6)
        ot.under(r, 0.3, 0.4)
        return r

    def inwin(r, x, w=1.70):
        ot.glazing(r, x - w / 2 + 0.05, 0.94, x + w / 2 - 0.05, 2.76, 2, BRONZE, day=True)
        r.fill(LIGHT, r.box(x - w / 2 - 0.1, 0.8, x + w / 2 + 0.1, 0.92))

    def flatdoor(r, x, n):
        r.fill("#e8e0cc", r.box(x - 0.62, 0, x + 0.62, 2.45))
        r.fill(DOORRED, r.box(x - 0.52, 0, x + 0.52, 2.35))
        r.raised(x - 0.4, 0.2, x + 0.4, 1.1, 0.05, sunk=True)
        r.raised(x - 0.4, 1.3, x + 0.4, 2.2, 0.05, sunk=True)
        r.fill("#c8a146", r.oval(x + 0.38, 1.18, 0.05, 0.05))
        r.letters(n, x, 1.72, 0.2, "#e8dcc0", thick=0.22, thin=0.18, serif=False)

    xl = E - W - 2 * T
    r = p["ifront"] = plaster("inside front", xl, 19)
    for x in (-23, -19, -15, -11, -7, 7, 11, 15, 19, 23):
        inwin(r, x - W - T)
    for x, c in ((-3.4, "#f0ead8"), (3.4, "#d8e0cc")):
        hm.poster(r, x - W - T - 0.6, 1.3, 1.2, 1.4, c, "#5a4030")
    r = p["ibackl"] = plaster("inside back", 18.0 - T, 26)                       # 1C to 1F, the old ward side
    for x, n in ((3.0, "1C"), (8.0, "1D"), (13.0, "1E")):
        flatdoor(r, x, n)
    r.fill("#8a9298", r.box(15.0, 0.25, 16.6, 0.95))                            # a radiator
    for k in range(10):
        r.shade(r.box(15.0 + 0.16 * k, 0.25, 15.04 + 0.16 * k, 0.95), "#24282a", 0.6)
    r = p["ipass"] = plaster("inside junction", SE - SW, 30)
    r.fill("#472c1c", r.box(1.0, 0.8, 5.6, 2.3))                                # the mail wall
    for i in range(7):
        for j in range(4):
            a, b = 1.15 + 0.63 * i, 0.9 + 0.34 * j
            r.fill("#c8a146", r.box(a, b, a + 0.55, b + 0.28))
            r.raised(a, b, a + 0.55, b + 0.28, 0.025)
    r.fill("#b08a58", r.box(12.6, 0.9, 16.4, 2.2))                              # the notice board
    for k in range(8):
        r.fill(("#f0ead8", "#e8d060", "#a8c8d8", "#e8a8a0")[k % 4], r.box(12.75 + 0.45 * k, 1.1 + 0.2 * (k % 3), 13.1 + 0.45 * k, 1.6 + 0.2 * (k % 3)))
    r = p["iend"] = plaster("inside end", ZS - ZN - 2 * T, 26)
    flatdoor(r, 4.0, "1A")
    flatdoor(r, 11.0, "1B")
    r = p["istem"] = plaster("inside stem", ZN - SN - T, 30)
    for x in (3.5, 7.5, 11.5, 15.2):
        inwin(r, x)
    for x in (9.5,):
        for k in (0, 1):                                                        # bicycles against the wall
            for dx in (-0.5, 0.5):
                cx = x + dx + 3.6 * k - 4.0
                r.fill("#24282a", np.maximum(r.oval(cx, 0.36, 0.34, 0.34) - r.oval(cx, 0.36, 0.26, 0.26), 0))
            r.fill(("#c8402e", "#3f6a9a")[k], r.line(x + 3.6 * k - 4.5, 0.36, x + 3.6 * k - 3.9, 0.85, 0.07))
            r.fill(("#c8402e", "#3f6a9a")[k], r.line(x + 3.6 * k - 3.9, 0.85, x + 3.6 * k - 3.5, 0.36, 0.07))
    r = p["isteme"] = plaster("inside stem east", ZN - SN, 30)
    for x in (2.8, 14.5):
        inwin(r, x)
    r.fill("#8a5a3a", r.box(5.0, 0.0, 6.4, 0.5))                                # the old porter's bench
    r.fill("#8a5a3a", r.box(5.0, 0.55, 6.4, 1.0))
    r = p["irear"] = plaster("inside rear", SE - SW - 2 * T, 30)
    for x in (-6.2, 6.2):
        inwin(r, x - SW - T)
    flatdoor(r, 6.0, "1G")
    flatdoor(r, 11.1, "1H")
    p["floor"] = r = ot.block(s, "floor", 18.0, 16.0, 30)
    hm.tiles(r, "#dad4c7", "#c2b8a4", 0.6)
    r.fill("#6a8a7a", r.box(0, 7.6, 18, 8.4), 0.6)                              # the line the porters followed
    r.mottle(3.0, 3.0, 0.1)
    p["ceil"] = r = ot.block(s, "ceiling", 18.0, 16.0, 16)
    hm.ceiling(r, lamps=[(x, z, 1.8, 0.4) for x in (4.5, 13.5) for z in (4.0, 12.0)])
    p["jamb"] = ot.flat(s, "jamb", LIME, 0.12)
    return p


def rail(t, r, a, b, w=0.06):
    """A sloped or level bar between two points: its top and both sides."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    dx, dz = x1 - x0, z1 - z0
    L = max(1e-6, (dx * dx + dz * dz) ** 0.5)
    nx, nz = -dz / L * w / 2, dx / L * w / 2
    uv = [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)]
    sh.shape(t, r, [(x0 + nx, y0 - w, z0 + nz), (x1 + nx, y1 - w, z1 + nz), (x1 + nx, y1, z1 + nz), (x0 + nx, y0, z0 + nz)], uv, 0.9)
    sh.shape(t, r, [(x1 - nx, y1 - w, z1 - nz), (x0 - nx, y0 - w, z0 - nz), (x0 - nx, y0, z0 - nz), (x1 - nx, y1, z1 - nz)], uv, 0.9)
    sh.shape(t, r, [(x0 + nx, y0, z0 + nz), (x1 + nx, y1, z1 + nz), (x1 - nx, y1, z1 - nz), (x0 - nx, y0, z0 - nz)], uv, 1.0)


def model(t, p, st, far):
    none = ()
    t.wall("south", ZS, W, -5.0, 0, PARA, p["frontw"])
    t.wall("south", ZS, 5.0, E, 0, PARA, p["fronte"])
    t.wall("south", ZS, -5.0, 5.0, 0, PARA, p["centre"], none if far else [DOOR])
    t.face("north", W, SW, 0, PARA, ZN, p["backbar"])
    t.face("north", SE, E, 0, PARA, ZN, p["backbar"])
    for way, x in (("west", W), ("east", E)):
        t.face(way, ZN, ZS, 0, PARA, x, p["end"])
    t.face("west", SN, ZN, 0, PARA, SW, p["stemw"])
    t.wall("east", SE, SN, ZN, 0, PARA, p["steme"], none if far else [AMB])
    t.face("north", SW, SE, 0, PARA, SN, p["rear"])
    # roof and parapet
    if far:
        t.flat_up(W, E, ZN, ZS, ROOF + 0.14, p["roof"], whole=True)
        t.flat_up(SW, SE, SN, ZN, ROOF + 0.14, p["roof"], whole=True)
    else:
        a, b = ROOF + 0.14, PARA
        t.flat_up(W + T, E - T, ZN + T, ZS - T, a, p["roof"], whole=True)
        t.flat_up(SW + T, SE - T, SN + T, ZN + T, a, p["roof"], whole=True)
        for way, at, lo, hi in (("south", ZN + T, W + T, SW + T), ("south", ZN + T, SE - T, E - T), ("north", ZS - T, W + T, E - T),
                                ("east", W + T, ZN + T, ZS - T), ("west", E - T, ZN + T, ZS - T), ("east", SW + T, SN + T, ZN + T),
                                ("west", SE - T, SN + T, ZN + T), ("south", SN + T, SW + T, SE - T)):
            t.face(way, lo, hi, a, b, at, p["parapet"], ground=False)
        for x0, x1, z0, z1 in ((W, E, ZS - T, ZS), (W, SW + T, ZN, ZN + T), (SE - T, E, ZN, ZN + T), (W, W + T, ZN + T, ZS - T),
                               (E - T, E, ZN + T, ZS - T), (SW, SW + T, SN + T, ZN), (SE - T, SE, SN + T, ZN), (SW, SE, SN, SN + T)):
            t.flat_up(x0, x1, z0, z1, b, p["cope"], whole=True)
    # the sun porches
    for s in (-1, 1):
        xin, xout = s * E, s * (E + 3.4)
        x0, x1 = min(xin, xout), max(xin, xout)
        top = ROOF + 0.26
        t.face("east" if s > 0 else "west", 4.9, 15.1, 0, top, xout, p["porchf"], whole=True)
        t.face("south", x0, x1, 0, top, 15.1, p["porchs"], whole=True)
        t.face("north", x0, x1, 0, top, 4.9, p["porchs"], whole=True)
        t.flat_up(x0, x1, 4.9, 15.1, top, p["roof"], whole=True)
    # the lift tower
    zc = SN - 1.70
    t.face("north", -3.2, 3.2, -0.0, 22.9, SN - 3.4, p["lift"], whole=True)
    for way, x in (("west", -3.2), ("east", 3.2)):
        t.face(way, SN - 3.4, SN, 0, 22.9, x, p["liftside"], whole=True)
    t.face("south", -3.2, 3.2, ROOF, 22.9, SN, p["liftside"], whole=True, ground=False)
    t.box((0.0, 22.75, zc), (6.6, 0.30, 3.6), p["iron"], sides="SNEWU" if far else "SNEWUD")
    # the ambulance porch, now the residents' way in
    for way, at, a, b in (("south", -3.3, 8.9, 14.1), ("north", -9.7, 8.9, 14.1), ("east", 14.1, -9.7, -3.3)):
        t.face(way, a, b, 3.92, 4.43, at, p["canopy"], ground=False)
    t.flat_up(8.9, 14.1, -9.7, -3.3, 4.43, p["roof"], whole=True)
    for z in (-9.3, -3.7):
        t.box((13.7, 2.05, z), (0.64, 4.30, 0.64), p["pier"], sides="SNEW")
    if far:
        return
    t.flat_up(8.9, 14.1, -9.7, -3.3, 3.92, p["under"], down=True, whole=True)
    # its landing and ramp
    t.flat_up(9.0, 13.2, -8.6, -4.4, FY, p["walk"], whole=True)
    t.face("east", -8.6, -4.4, 0, FY, 13.2, p["concrete"], whole=True)
    t.face("south", 9.0, 13.2, 0, FY, -4.4, p["concrete"], whole=True)
    t.face("north", 9.0, 10.3, 0, FY, -8.6, p["concrete"], whole=True)
    t.face("north", 12.5, 13.2, 0, FY, -8.6, p["concrete"], whole=True)
    r = p["ramp"]
    sh.shape(t, r, [(10.3, FY, -8.6), (12.5, FY, -8.6), (12.5, 0.02, -17.3), (10.3, 0.02, -17.3)], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 1.0)
    c = p["concrete"]
    sh.shape(t, c, [(12.5, 0, -8.6), (12.5, 0, -17.3), (12.5, 0.02, -17.3), (12.5, FY, -8.6)], [(0, 0), (c.mw, 0), (c.mw, 0.1), (0, c.mh)], 0.9)
    sh.shape(t, c, [(10.3, 0, -17.3), (10.3, 0, -8.6), (10.3, FY, -8.6), (10.3, 0.02, -17.3)], [(0, 0), (c.mw, 0), (c.mw, c.mh), (0, 0.1)], 0.9)
    t.flat_up(10.2, 12.6, -18.9, -17.3, 0.02, p["walk"], whole=True)
    ir = p["iron"]
    for x in (10.34, 12.46):
        rail(t, ir, (x, FY + 0.92, -8.6), (x, 0.92, -17.3))
        for frac in (0.25, 0.50, 0.75, 1.0):
            z, y = -8.6 - frac * 8.7, FY * (1 - frac)
            t.box((x, y + 0.46, z), (0.055, 0.92, 0.055), ir, sides="SNEW")
    for y in (FY + 0.92, FY + 0.48):
        for a, b in (((9.0, y, -8.56), (10.34, y, -8.56)), ((12.46, y, -8.56), (13.16, y, -8.56)),
                     ((13.16, y, -8.56), (13.16, y, -4.44)), ((13.16, y, -4.44), (9.0, y, -4.44))):
            rail(t, ir, a, b)
    for x, z in ((10.34, -8.56), (12.46, -8.56), (13.16, -8.56), (13.16, -6.5), (13.16, -4.44), (11.1, -4.44), (9.04, -4.44)):
        t.box((x, FY + 0.46, z), (0.055, 0.92, 0.055), ir, sides="SNEW")
    # the carved front doorway, its steps and rails
    for x in (-3.6, 3.6):
        t.box((x, 2.40, ZS + 0.20), (0.76, 3.36, 0.44), p["pilaster"], sides="SEW")
    t.box((0.0, 4.51, ZS + 0.24), (8.2, 0.86, 0.50), p["light"], sides="SEWUD")
    t.face("south", -3.4, 3.4, 4.19, 4.83, ZS + 0.52, p["sign"], whole=True, ground=False)
    t.face("south", -1.1, 1.1, FY + 2.52, FY + 3.30, ZS - 0.2, p["transom"], whole=True)
    for k in range(4):
        y = FY - k * 0.18
        z0, z1 = ZS + 0.17 + k * 0.40, ZS + 0.59 + k * 0.40
        t.flat_up(-2.9, 2.9, ZS if k == 0 else z0, z1, y, p["step"], whole=True)
        t.face("south", -2.9, 2.9, y - 0.18, y, z1, p["riser"], whole=True, ground=False)
        for way, x in (("west", -2.9), ("east", 2.9)):
            t.face(way, ZS if k == 0 else z0, z1, 0, y, x, p["concrete"], whole=True)
    for x in (-2.8, 2.8):
        rail(t, ir, (x, FY + 0.91, ZS + 0.2), (x, FY + 0.91, ZS + 0.59))
        rail(t, ir, (x, FY + 0.91, ZS + 0.59), (x, 0.18 + 0.91, ZS + 1.79))
        for z, y0, y1 in ((ZS + 0.2, FY, FY + 0.91), (ZS + 0.59, FY, FY + 0.91), (ZS + 1.79, 0.18, 1.09)):
            t.box((x, (y0 + y1) / 2, z), (0.055, y1 - y0, 0.055), ir, sides="SNEW")
    cv.reveals(t, "south", ZS, T, [DOOR], p["jamb"], y_from=FY)
    cv.reveals(t, "east", SE, T, [AMB], p["jamb"], y_from=FY)

    t.inside()
    a, b, c, d = W + T, E - T, ZN + T, ZS - T
    f, h = FY + 0.03, FLOORS[1] - 0.24
    t.wall("north", d, a, b, f, h, p["ifront"], [DOOR], Y0=FY)
    t.wall("south", c, a, SW + T, f, h, p["ibackl"], Y0=FY)
    t.wall("south", c, SE - T, b, f, h, p["ibackl"], Y0=FY)
    t.face("east", c, d, f, h, a, p["iend"], whole=True)
    t.face("west", c, d, f, h, b, p["iend"], whole=True)
    t.face("east", SN + T, ZN, f, h, SW + T, p["istem"], whole=True)
    t.wall("west", SE - T, SN + T, ZN, f, h, p["isteme"], [AMB], Y0=FY)
    t.face("south", SW + T, SE - T, f, h, SN + T, p["irear"], whole=True)
    # the junction: the wall with its wide passage, seen from the front hall and from the stem
    t.wall("south", ZN + T, SW + T, SE - T, f, h, p["ipass"], [PASS], Y0=FY)
    t.wall("north", ZN, SW + T, SE - T, f, h, p["ipass"], [PASS], Y0=FY)
    cv.reveals(t, "south", ZN + T, T, [PASS], p["jamb"], y_from=FY)
    for x0, x1, z0, z1 in ((a, SW + T, c, d), (SW + T, SE - T, c, d), (SE - T, b, c, d), (SW + T, SE - T, SN + T, c)):
        t.flat_up(x0, x1, z0, z1, f, p["floor"], whole=True)
        t.flat_up(x0, x1, z0, z1, h, p["ceil"], down=True, whole=True)
    for s in (-1, 1):
        x = s * 1.04
        for way, dx in (("east", 0.04), ("west", -0.04)):
            t.face(way, ZS - T - 0.95, ZS - T - 0.01, FY, FY + 2.46, x + dx, p["leaf"], whole=True)
        z = -6.50 + s * 0.94
        for way, dz in (("south", 0.04), ("north", -0.04)):
            t.face(way, SE - T - 0.91, SE - T - 0.01, FY, FY + 2.30, z + dz, p["gleaf"], whole=True)


ot.build(__file__, "oxgate_old_hospital_flats", {"": {"seed": 1931}}, paint, model,
         "The old county hospital as flats, painted: the five-floor brick ward bar and rear stem, stacked sun porches at "
         "both ends, the carved front doorway with a blank stone, the ambulance porch and ramp and the new lift tower; the "
         "ground floor walked in.")
