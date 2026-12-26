"""The old brick school, now flats, painted: big classroom windows, the bell cupola, the gym kept as a community hall.

Run with:  python3 art/build.py oxgate_school_flats_painted
Today's shape and solid (art/oxgate_school_flats.py). Families live in the classrooms: a paper rainbow still in one
window, a cat bed in another, a bike by the lockers that stayed, chalk on the gym floor where the tots' group meets.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

W, E, ZN, ZS = -27.0, 27.0, 1.0, 17.0
GW, GE, GN = -13.0, 13.0, -18.0
T, FY, FY2, ROOF, PARA, GROOF, GPARA = 0.44, 0.72, 4.72, 8.72, 9.58, 7.20, 7.98
RX, RZ, RH = 3.22, 15.79, 4.32                                   # the recessed doorway: half width, back face, head
DOOR, BACKDOOR = (0.0, 2.40, FY, FY + 2.50), (0.0, 2.00, FY, FY + 2.30)
SIDE, PASS = (9.00, 2.00, FY, FY + 2.35), (0.0, 3.20, FY, FY + 2.60)
BRICK, LIME, LIGHT, TRIM, DOORRED, BRONZE = "#984a37", "#d6cfc0", "#e6e1d5", "#2b443b", "#5f2c24", "#34393e"


def school(r, y0=0.0, top=PARA, belts=True):
    """Brick on the limestone plinth with the school's stone belts; r's foot is y0 above the ground."""
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#bfa28c", lively=0.4)
    r.mottle(4.0, 2.4, 0.13)
    if y0 < FY:
        r.fill(LIME, r.box(0, 0, r.mw, FY - y0))
        r.shade(r.box(0, 0.36 - y0, r.mw, 0.40 - y0), "#6a6458", 0.7)
        r.shade((1 - op.ramp(r.Y, 0.0, 0.6)) * r.noise(0.9, 0.3), "#3a3426", 0.6)
    if belts:
        for y in (FY + 0.04, FY2 - 0.06, ROOF + 0.04, PARA - 0.04):
            if y - y0 > -0.1:
                r.fill(LIGHT, r.box(0, y - y0 - 0.09, r.mw, y - y0 + 0.09))
                r.shade(r.box(0, y - y0 - 0.22, r.mw, y - y0 - 0.09), "#3a241a", 0.45)
    for _ in range(int(r.mw / 3)):
        r.drip(float(r.rng.uniform(0.2, r.mw - 0.2)), top - y0 - 0.2, float(r.rng.uniform(0.6, 2.2)), float(r.rng.uniform(0.15, 0.4)), "#3a241a", 0.35)


def bank(r, c, y0, y1, w, i):
    """A tall bank of classroom panes, three across, with a transom; someone's life behind it."""
    r.fill(LIGHT, r.box(c - w / 2 - 0.14, y1, c + w / 2 + 0.14, y1 + 0.24))
    r.raised(c - w / 2 - 0.14, y1, c + w / 2 + 0.14, y1 + 0.24, 0.035)
    r.fill(TRIM, r.box(c - w / 2, y0, c + w / 2, y1))
    step = w / 3
    blind = (0.35, 0.0, 0.55, 0.25, 0.0, 0.45, 0.1)[i % 7]
    mid = y0 + (y1 - y0) * 0.66
    for k in range(3):
        a, b = c - w / 2 + step * k + 0.08, c - w / 2 + step * (k + 1) - 0.08
        op.pane(r, a, y0 + 0.1, b, mid - 0.05, max(0.0, blind * 1.5 - 0.5), seed_x=i + k)
        op.pane(r, a, mid + 0.05, b, y1 - 0.08, min(1.0, blind * 1.8) if (i + k) % 3 else 0.0, seed_x=i + k)
    kind = (i * 5 + 1) % 9
    if kind == 2:                                                               # a child's paper rainbow
        for k, col in enumerate(("#c8402e", "#e0a030", "#5a8a44", "#3f6a9a")):
            r.fill(col, np.maximum(r.oval(c, y0 + 0.2, 0.55 - 0.1 * k, 0.55 - 0.1 * k) - r.oval(c, y0 + 0.2, 0.45 - 0.1 * k, 0.45 - 0.1 * k), 0) * r.box(c - 1, y0 + 0.2, c + 1, y0 + 1))
    elif kind == 5:                                                             # plants along the sill
        for k in range(6):
            x = c - w / 2 + 0.4 + 0.5 * k
            r.fill("#a85a34", r.box(x - 0.09, y0 + 0.08, x + 0.09, y0 + 0.26))
            r.fill("#4a7a3a", r.oval(x, y0 + 0.4, 0.15, 0.17 + 0.05 * (k % 2)))
    elif kind == 7:                                                             # curtains
        col = ("#a8463a", "#d8b84a", "#5a7a9a")[i % 3]
        for a in (c - w / 2 + 0.08, c + w / 2 - 0.55):
            r.fill(col, r.box(a, y0 + 0.1, a + 0.47, mid - 0.05), 0.9)
    r.fill(LIGHT, r.box(c - w / 2 - 0.12, y0 - 0.16, c + w / 2 + 0.12, y0))
    r.shade(r.box(c - w / 2 - 0.1, y0 - 0.34, c + w / 2 + 0.1, y0 - 0.16), "#2a1a14", 0.45)
    for x in (c - w / 2, c, c + w / 2):
        r.drip(x, y0 - 0.16, float(r.rng.uniform(0.3, 0.9)), 0.14, "#3a241a", 0.45)


LOW, HIGH = (FY + 0.90, FY + 3.35), (FY2 + 0.85, FY2 + 3.20)


def elevation(s, name, length, xs, seed=0, px=26, y0=0.0, top=PARA, floors=(LOW, HIGH), w=4.40, belts=True):
    r = ot.block(s, name, length, top - y0, px)
    school(r, y0, top, belts)
    i = seed
    for c in xs:
        for lo, hi in floors:
            bank(r, c, lo - y0, hi - y0, w, i)
            i += 1
    return r


def paint(s, st):
    p = {}
    p["frontw"] = elevation(s, "front west", 23.6, [5.0, 11.0, 17.5], 0, 30)             # x = c - 27
    p["fronte"] = elevation(s, "front east", 23.6, [6.1, 12.6, 18.6], 3, 30)             # x = c + 3.4
    p["centre"] = elevation(s, "front centre", 6.8, [3.4], 2, 34, RH, PARA + 0.55, (HIGH,), belts=True)
    p["rear"] = elevation(s, "rear wing", 14.0, [5.0, 10.5], 8, 24)                      # seen from the north
    p["rear2"] = elevation(s, "rear wing 2", 14.0, [3.5, 9.0], 12, 24)
    p["westend"] = elevation(s, "west end", 16.0, [4.0, 12.0], 6, 26, w=3.20)
    r = p["eastend"] = elevation(s, "east end", 16.0, [4.0, 12.0], 10, 30, floors=(HIGH,), w=3.20)  # seen: u = 17 - z
    bank(r, 12.8, FY + 0.95, FY + 3.25, 2.80, 4)
    bank(r, 3.2, FY + 0.95, FY + 3.25, 2.80, 7)
    r.fill(LIGHT, r.box(8.0 - 1.2, FY + 2.35, 8.0 + 1.2, FY + 2.62))                     # the residents' door, z = 9
    r.fill(BRONZE, r.box(8.0 + 1.35, FY + 1.82, 8.0 + 3.25, FY + 2.38))                  # z = 6.7: the blank plaque
    r.fill("#ece6d8", r.box(8.0 + 1.42, FY + 1.89, 8.0 + 3.18, FY + 2.31))
    p["gymw"] = elevation(s, "gym side", 19.0, [4.5, 9.5, 14.5], 14, 22, top=GPARA, floors=((FY + 2.80, FY + 5.30),), w=3.20, belts=False)
    p["gymn"] = elevation(s, "gym back", 26.0, [13 - 7.5, 13 + 7.5], 18, 22, top=GPARA, floors=((FY + 2.80, FY + 5.30),), w=4.0, belts=False)
    p["over"] = r = ot.block(s, "over the gym", 26.0, PARA - GROOF, 20)
    school(r, GROOF, PARA)

    p["recess"] = r = ot.block(s, "doorway wall", 2 * RX, RH, 50)
    r.fill(LIME)
    r.mottle(1.2, 0.8, 0.14)
    for y in (1.3, 2.3, 3.3):
        r.shade(r.box(0, y, 2 * RX, y + 0.03), "#6a6252", 0.7)
    r.fill(LIGHT, r.box(RX - 1.45, FY, RX + 1.45, FY + 2.6))
    r.fill(LIGHT, r.oval(RX, FY + 2.55, 1.45, 1.0))
    r.fill(TRIM, r.oval(RX, FY + 2.6, 1.2, 0.8) * r.box(0, FY + 2.6, 2 * RX, RH))
    op.pane(r, RX - 1.1, FY + 2.68, RX + 1.1, FY + 3.25)
    for k in range(-2, 3):
        r.fill(TRIM, r.line(RX, FY + 2.66, RX + 0.55 * k, FY + 3.38, 0.05))
    for x in (0.9, 2 * RX - 0.9):                                              # lamps by the door
        r.fill(BRONZE, r.box(x - 0.14, 2.45, x + 0.14, 2.95))
        r.fill("#f5e3ba", r.box(x - 0.09, 2.52, x + 0.09, 2.85))
        op.glows(r, x - 0.09, 2.52, x + 0.09, 2.85)
    r.shade(op.ramp(r.Y, RH - 1.2, RH), "#2a1c14", 0.45)
    p["reveal"] = r = ot.block(s, "doorway side", ZS - RZ, RH, 50)
    r.fill(LIME)
    r.mottle(0.5, 0.8, 0.14)
    for y in (1.3, 2.3, 3.3):
        r.shade(r.box(0, y, 2, y + 0.03), "#6a6252", 0.7)
    r.shade(op.ramp(r.Y, RH - 1.2, RH), "#2a1c14", 0.45)
    p["parapet"] = r = ot.strip(s, "parapet inside", 8.0, PARA - ROOF, 40)
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#bfa28c", lively=0.4)
    r.shade(r.box(0, 0, 8, 0.22), "#14100c", 0.55)
    p["cope"] = hm.coping(s, LIGHT)
    p["roof"] = hm.tar(s, "roof", 32.0, 16.0)
    p["stone"] = r = ot.block(s, "stone", 3.4, 2.0, 40)
    r.fill(LIME)
    r.mottle(0.7, 0.6, 0.14)
    r.raised(0.3, 0.3, 3.1, 1.7, 0.08, sunk=True)
    r.fill("#4a5a50", r.oval(1.7, 1.0, 0.45, 0.45))
    r.fill("#e8e0cc", r.oval(1.7, 1.0, 0.36, 0.36))                             # the clock that still runs
    r.fill("#1c1a18", r.line(1.7, 1.0, 1.7, 1.3, 0.04))
    r.fill("#1c1a18", r.line(1.7, 1.0, 1.92, 0.92, 0.05))
    r.drip(0.6, 1.9, 1.0, 0.3, "#7a6a52", 0.45)
    p["light"] = r = ot.block(s, "light stone", 2.0, 1.0, 40)
    r.fill(LIGHT)
    r.mottle(0.5, 0.4, 0.12)
    r.shade(r.box(0, 0, 2, 0.06), "#6a6252", 0.5)
    p["slate"] = r = ot.block(s, "slate", 1.6, 1.4, 56)
    op.shingles(r, "#384149", row=0.16, tab=0.24)
    r.mottle(0.6, 0.5, 0.2)
    p["bell"] = r = ot.block(s, "bell", 0.8, 0.9, 50)
    r.fill("#8a6a34")
    r.light(r.box(0.15, 0, 0.28, 0.9), "#f0d890", 0.6)
    r.shade(r.box(0.55, 0, 0.8, 0.9), "#2a2010", 0.5)
    r.fill("#5a4420", r.box(0, 0.08, 0.8, 0.16))
    p["sign"] = r = ot.block(s, "sign", 5.8, 0.46, 72)
    r.fill("#ece6d8")
    r.mottle(1.0, 0.2, 0.08)
    r.raised(0.05, 0.05, 5.75, 0.41, 0.03, sunk=True)
    for x in (0.6, 2.9, 5.1):
        r.drip(x, 0.43, 0.3, 0.12, "#8a7a5a", 0.4)
    p["step"] = r = ot.block(s, "step", 6.4, 0.44, 40)
    r.fill(LIME)
    r.mottle(0.6, 0.3, 0.2)
    r.shade(r.box(0, 0, 6.4, 0.05), "#4a4438", 0.6)
    r.fill("#a8a294", r.oval(3.2, 0.2, 1.1, 0.15, 0.4), 0.6)
    p["riser"] = r = ot.block(s, "riser", 6.4, 0.18, 40)
    r.fill("#a9a294")
    r.shade(r.box(0, 0, 6.4, 0.06), "#3a3428", 0.6)
    p["iron"] = ot.flat(s, "bronze", BRONZE, 0.1)
    p["leaf"] = r = ot.block(s, "door leaf", 0.96, 2.44, 48)
    r.fill(DOORRED)
    r.mottle(0.1, 0.8, 0.18)
    ot.glazing(r, 0.16, 1.3, 0.8, 2.25, 1, "#3a2018")
    r.raised(0.14, 0.2, 0.82, 1.1, 0.05, sunk=True)
    r.fill("#c89f42", r.box(0.76, 1.0, 0.86, 1.14))
    p["gleaf"] = r = ot.block(s, "glass leaf", 0.94, 2.30, 40)
    r.fill(BRONZE)
    ot.glazing(r, 0.08, 0.14, 0.86, 2.2, 1, "#8a9298", False, True)
    r.fill("#c8ccd0", r.box(0.14, 1.0, 0.80, 1.07))
    p["walk"] = r = ot.block(s, "walk", 2.8, 4.4, 30)
    r.fill("#b4b0a6")
    r.mottle(0.9, 0.7, 0.14)
    for k in (1.1, 2.2, 3.3):
        r.shade(r.box(0, k, 2.8, k + 0.04), "#4a463c", 0.6)
    p["ramp"] = r = ot.block(s, "ramp", 2.2, 8.0, 28)
    r.fill("#b4b0a6")
    r.mottle(0.6, 0.7, 0.16)
    for k in range(1, 36):
        r.shade(r.box(0.1, 0.22 * k, 2.1, 0.22 * k + 0.03), "#5a564c", 0.35)
    r.fill("#e0b030", r.box(0, 0, 2.2, 0.14))
    p["concrete"] = ot.flat(s, "concrete", "#9a978f", 0.18)
    p["metal"] = r = ot.block(s, "metal", 2.4, 1.05, 30)
    r.fill("#929aa2")
    r.mottle(0.6, 0.4, 0.12)
    for k in range(7):
        r.shade(r.box(0.2, 0.15 + 0.11 * k, 1.4, 0.2 + 0.11 * k), "#1c2024", 0.7)
    r.fill("#3c4248", r.oval(1.95, 0.52, 0.36, 0.36))
    r.drip(1.0, 1.0, 0.8, 0.3, "#8a4a24", 0.45)
    p["chimney"] = r = ot.block(s, "chimney", 1.7, 11.3, 24)
    op.brick(r, "#753627", course=0.15, length=0.42, mortar="#a8917c", lively=0.4)
    r.shade(op.ramp(r.Y, 8.5, 11.3), "#14100c", 0.6)
    r.mottle(1.0, 1.6, 0.14)
    p["treads"] = r = ot.block(s, "stair treads", 1.1, 7.2, 30)
    r.fill("#24282a")
    for k in range(18):
        r.fill("#6a7278", r.box(0.08, 0.4 * k + 0.05, 1.02, 0.4 * k + 0.3))

    # indoors
    hi = FY2 - 0.24 - FY

    def hall(name, length, px=30, high=hi):
        r = ot.block(s, name, length, high, px)
        hm.wall_in(r, "#ece7dc", "#8a9a86", 1.2)
        ot.under(r, 0.3, 0.4)
        return r

    def lockers(r, x0, n):
        for k in range(n):
            a = x0 + 0.42 * k
            col = ("#4a7a8a", "#4a7a8a", "#4a7a8a", "#c8a038")[(k * 5) % 7 % 4]
            r.fill(col, r.box(a, 0.08, a + 0.4, 1.95))
            r.raised(a, 0.08, a + 0.4, 1.95, 0.025)
            for j in range(3):
                r.fill("#1c2a30", r.box(a + 0.1, 1.68 + 0.06 * j, a + 0.3, 1.71 + 0.06 * j))

    def inwin(r, x, w, lo, high):
        ot.glazing(r, x - w / 2 + 0.06, lo - FY, x + w / 2 - 0.06, high - FY, 3, TRIM, day=True)

    xl = E - W - 2 * T
    r = p["ifrontw"] = hall("hall front west", -3.58 - (W + T), 26)
    for x in (-22.0, -16.0, -9.5):
        inwin(r, x - W - T, 4.4, *LOW)
    r = p["ifronte"] = hall("hall front east", (E - T) - 3.58, 26)
    for x in (9.5, 16.0, 22.0):
        inwin(r, x - 3.58, 4.4, *LOW)
    p["idoor"] = r = hall("hall doorway", 7.16, 34)
    hm.doorframe(r, 3.58, 2.4, 2.50, TRIM)
    r.fill("#8a3a30", r.box(0.4, 1.9, 1.9, 2.5))                                # a fire bell and an old pennant
    r.fill("#c8a038", r.poly([(5.2, 2.6), (6.8, 2.35), (5.2, 2.1)]))
    r = p["iback"] = hall("hall back", xl, 19)
    for x in (-22.0, -16.5, 16.5, 22.0):
        inwin(r, x - W - T, 4.4, *LOW)
    lockers(r, 14.5, 18)
    lockers(r, 31.5, 18)
    r = p["iwest"] = hall("hall west end", ZS - ZN - 2 * T, 28)
    lockers(r, 1.0, 10)
    hm.poster(r, 8.0, 1.3, 1.4, 1.6, "#d8e0cc", "#3a5a40")
    for x in (4.0 - T, 12.0 - T):
        inwin(r, x, 3.2, *LOW)
    r = p["ieast"] = hall("hall east end", ZS - ZN - 2 * T, 28)                  # u = 16.56 - z from the north end
    r.fill("#b08a58", r.box(1.0, 1.0, 3.2, 2.3))
    for k in range(6):
        r.fill(("#f0ead8", "#e8d060", "#a8c8d8")[k % 3], r.box(1.15 + 0.34 * k, 1.2 + 0.25 * (k % 3), 1.4 + 0.34 * k, 1.7 + 0.25 * (k % 3)))

    def gym(name, length, px=24):
        r = ot.block(s, name, length, GROOF - 0.14 - FY, px)
        hm.wall_in(r, "#e8e0cc", "#8a3a30", 1.9)
        for k in range(int(length / 1.2)):
            r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.04, 1.9), "#2a1410", 0.45)     # the padded wall
        ot.under(r, 0.3, 0.6)
        return r
    r = p["igym"] = gym("gym side in", 19.0 - T)
    for z in (-13.5, -8.5, -3.5):
        inwin(r, z - GN - T, 3.2, FY + 2.8, FY + 5.3)
    r = p["igymn"] = gym("gym back in", GE - GW - 2 * T)
    for x in (-7.5, 7.5):
        inwin(r, x - GW - T, 4.0, FY + 2.8, FY + 5.3)
    hm.doorframe(r, -GW - T, 2.0, 2.30, BRONZE)
    r.fill("#24302c", r.box(3.0, 0.95, 6.2, 1.85))                              # the group's chalk board
    for k in range(3):
        r.fill("#d8dcd0", r.box(3.3, 1.1 + 0.22 * k, 5.4 - 0.4 * k, 1.16 + 0.22 * k), 0.75)
    r = p["igyms"] = gym("gym front in", GE - GW - 2 * T)
    for x in (3.4, r.mw - 3.4):                                                 # the hoops
        r.fill("#f0ead8", r.box(x - 0.9, 3.4, x + 0.9, 4.5))
        r.fill("#c8402e", np.maximum(r.box(x - 0.35, 3.55, x + 0.35, 4.05) - r.box(x - 0.27, 3.63, x + 0.27, 3.97), 0))
        r.fill("#e0802a", r.box(x - 0.32, 3.45, x + 0.32, 3.55))
        for k in range(5):
            r.fill("#d8d4c8", r.line(x - 0.3 + 0.15 * k, 3.45, x - 0.18 + 0.09 * k, 3.0, 0.02))
    for k in range(6):                                                          # folded chairs, stacked
        r.fill("#6a7278", r.box(7.0 + 0.16 * k, 0.1, 7.1 + 0.16 * k, 1.15))
    p["floor"] = r = ot.block(s, "hall floor", 27.0, ZS - ZN - 2 * T, 28)
    hm.tiles(r, "#dad4c7", "#c8bea8", 0.6)
    r.fill("#6a7a6a", r.box(0, 0, 27, 0.5))
    r.mottle(3.0, 3.0, 0.1)
    p["gfloor"] = r = ot.block(s, "gym floor", GE - GW - 2 * T, ZN - GN - T, 30)
    r.fill("#b58b52")
    for k in range(int((ZN - GN) / 0.18)):
        r.shade(r.box(0, 0.18 * k, r.mw, 0.18 * k + 0.02), "#4a3018", 0.4)
    r.mottle(2.5, 0.2, 0.2)
    cx, cy = r.mw / 2, r.mh / 2
    for m in (np.maximum(r.box(2, 1.5, r.mw - 2, r.mh - 1.5) - r.box(2.1, 1.6, r.mw - 2.1, r.mh - 1.6), 0),
              r.box(2, cy - 0.05, r.mw - 2, cy + 0.05), np.maximum(r.oval(cx, cy, 1.8, 1.8) - r.oval(cx, cy, 1.7, 1.7), 0),
              np.maximum(r.box(cx - 1.8, 1.5, cx + 1.8, 5.5) - r.box(cx - 1.7, 1.6, cx + 1.7, 5.4), 0),
              np.maximum(r.box(cx - 1.8, r.mh - 5.5, cx + 1.8, r.mh - 1.5) - r.box(cx - 1.7, r.mh - 5.4, cx + 1.7, r.mh - 1.6), 0)):
        r.fill("#8a3a30", m, 0.9)
    for x, y, col in ((5.0, 4.0, "#e8e4d8"), (6.2, 4.6, "#e8d060"), (5.6, 3.1, "#a8c8d8")):
        r.fill(col, np.maximum(r.oval(x, y, 0.5, 0.5) - r.oval(x, y, 0.43, 0.43), 0), 0.8)
    p["ceil"] = r = ot.block(s, "ceiling", 27.0, ZS - ZN - 2 * T, 14)
    hm.ceiling(r, lamps=[(x, z, 2.0, 0.4) for x in (5.0, 13.5, 22.0) for z in (4.0, 11.0)])
    p["gceil"] = r = ot.block(s, "gym ceiling", GE - GW - 2 * T, ZN - GN - T, 14)
    r.fill("#cfc8b8")
    for k in range(1, 7):
        r.fill("#6a7278", r.box(0, 2.7 * k, r.mw, 2.7 * k + 0.25))              # the trusses
    for x in (6.0, 19.0):
        for z in (4.0, 9.5, 15.0):
            r.fill("#f5e3ba", r.oval(x, z, 0.45, 0.45))
            op.glows(r, x - 0.4, z - 0.4, x + 0.4, z + 0.4)
    p["jamb"] = ot.flat(s, "jamb", LIME, 0.12)
    p["mail"] = r = ot.block(s, "mailboxes", 2.8, 1.35, 56)
    r.fill("#929aa2")
    for i in range(8):
        for j in range(4):
            a, b = 0.06 + 0.34 * i, 0.06 + 0.32 * j
            r.raised(a, b, a + 0.31, b + 0.29, 0.025)
            r.fill("#c89f42", r.box(a + 0.1, b + 0.18, a + 0.21, b + 0.21))
    p["oak"] = ot.flat(s, "oak", "#875c38", 0.22)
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
    t.face("south", W, -3.4, 0, PARA, ZS, p["frontw"], whole=True)
    t.face("south", 3.4, E, 0, PARA, ZS, p["fronte"], whole=True)
    t.face("south", -3.4, 3.4, RH, PARA + 0.55, ZS, p["centre"], whole=True, ground=False)
    t.wall("south", RZ, -RX, RX, 0, RH, p["recess"], none if far else [DOOR])
    for way, x in (("east", -RX), ("west", RX)):
        t.face(way, RZ, ZS, 0, RH, x, p["reveal"], whole=True)
    t.face("north", W, GW, 0, PARA, ZN, p["rear2"], whole=True)
    t.face("north", GE, E, 0, PARA, ZN, p["rear"], whole=True)
    t.face("north", GW, GE, GROOF, PARA, ZN, p["over"], whole=True, ground=False)
    t.face("west", ZN, ZS, 0, PARA, W, p["westend"], whole=True)
    t.wall("east", E, ZN, ZS, 0, PARA, p["eastend"], none if far else [SIDE])
    for way, x in (("west", GW), ("east", GE)):
        t.face(way, GN, ZN, 0, GPARA, x, p["gymw"], whole=True)
    t.wall("north", GN, GW, GE, 0, GPARA, p["gymn"], none if far else [BACKDOOR])
    # roofs inside their parapets
    a, b = ROOF + 0.14, PARA
    if far:
        t.flat_up(W, E, ZN, ZS, a, p["roof"], whole=True)
        t.flat_up(GW, GE, GN, ZN, GROOF + 0.14, p["roof"], whole=True)
    else:
        ot.parapet(t, p, W, E, ZN, ZS, a, b, T, p["roof"], p["parapet"], p["cope"])
        ga, gb = GROOF + 0.14, GPARA
        t.flat_up(GW + T, GE - T, GN + T, ZN, ga, p["roof"], whole=True)
        for way, at, lo, hi in (("south", GN + T, GW + T, GE - T), ("east", GW + T, GN + T, ZN), ("west", GE - T, GN + T, ZN)):
            t.face(way, lo, hi, ga, gb, at, p["parapet"], ground=False)
        for x0, x1, z0, z1 in ((GW, GE, GN, GN + T), (GW, GW + T, GN + T, ZN), (GE - T, GE, GN + T, ZN)):
            t.flat_up(x0, x1, z0, z1, gb, p["cope"], whole=True)
        for way, x in (("east", -3.4), ("west", 3.4)):                          # the parapet's raised middle
            t.face(way, ZS - T, ZS, PARA, PARA + 0.55, x, p["parapet"], whole=True, ground=False)
        t.face("north", -3.4, 3.4, PARA, PARA + 0.55, ZS - T, p["parapet"], whole=True, ground=False)
        t.flat_up(-3.4, 3.4, ZS - T, ZS, PARA + 0.55, p["cope"], whole=True)
    if far:                                                                    # the cupola and chimney as blocks
        t.box((0.0, ROOF + 2.0, 9.5), (3.4, 3.9, 3.4), p["stone"], sides="SNEW")
        for i in range(4):
            a0, a1 = (i - 0.5) * math.pi / 2, (i + 0.5) * math.pi / 2
            pa, pb = [(2.5 * math.sin(c), ROOF + 3.95, 9.5 + 2.5 * math.cos(c)) for c in (a0, a1)]
            r = p["slate"]
            sh.shape(t, r, [pa, pb, (0.0, ROOF + 5.4, 9.5)], [(0, 0), (r.mw, 0), (r.mw / 2, r.mh)], 0.95)
        t.box((GW - 0.95, 5.4, -10.5), (1.7, 11.3, 1.7), p["chimney"], sides="SNEWU")
        return
    # the bell cupola
    t.box((0.0, ROOF + 1.05, 9.5), (3.4, 2.0, 3.4), p["stone"], sides="SNEWU")
    for x in (-1.15, 1.15):
        for z in (8.35, 10.65):
            t.box((x, ROOF + 2.85, z), (0.28, 1.65, 0.28), p["light"], sides="SNEW")
    t.box((0.0, ROOF + 3.85, 9.5), (3.6, 0.34, 3.6), p["light"], sides="SNEWUD")
    r = p["slate"]
    for i in range(8):
        a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4
        pa, pb = [(1.95 * math.sin(c), ROOF + 4.0, 9.5 + 1.95 * math.cos(c)) for c in (a0, a1)]
        sh.shape(t, r, [pa, pb, (0.0, ROOF + 5.35, 9.5)], [(0, 0), (r.mw, 0), (r.mw / 2, r.mh)], 0.92 + 0.08 * math.cos(a0))
    t.box((0.0, ROOF + 5.4, 9.5), (0.08, 0.6, 0.08), p["iron"], sides="SNEW")
    t.box((0.0, ROOF + 2.85, 9.5), (0.8, 0.9, 0.8), p["bell"], sides="SNEWU")
    # chimney, and the flats' heating boxes on the gym
    t.box((GW - 0.95, 5.4, -10.5), (1.7, 11.3, 1.7), p["chimney"], sides="SNEWU")
    t.box((GW - 0.95, 11.12, -10.5), (1.92, 0.22, 1.92), p["light"], sides="SNEWU")
    for x in (-5.5, 5.5):
        t.box((x, GROOF + 0.65, -9.0), (2.4, 1.05, 1.8), p["metal"], sides="SNEWU")
    # the front doorway: pilasters, lintel, blank board, steps
    for x in (-3.6, 3.6):
        t.box((x, FY + 2.05, ZS + 0.14), (0.62, 4.2, 0.36), p["light"], sides="SEW")
    t.box((0.0, FY + 3.92, ZS + 0.18), (8.1, 0.68, 0.42), p["light"], sides="SEWUD")
    t.face("south", -2.9, 2.9, FY + 3.69, FY + 4.15, ZS + 0.43, p["sign"], whole=True, ground=False)
    t.flat_up(-RX, RX, RZ, ZS - 0.02, RH, p["light"], down=True, whole=True)
    for k in range(4):
        y, hw = FY - k * 0.18, (6.40 - k * 0.12) / 2
        z0, z1 = ZS + 0.14 + k * 0.42, ZS + 0.58 + k * 0.42
        t.flat_up(-hw, hw, RZ if k == 0 else z0, z1, y, p["step"], whole=True)
        t.face("south", -hw, hw, y - 0.18, y, z1, p["riser"], whole=True, ground=False)
        for way, x in (("west", -hw), ("east", hw)):
            t.face(way, ZS if k == 0 else z0, z1, 0, y, x, p["concrete"], whole=True)
    # the residents' side door: canopy, landing and ramp
    t.box((E + 1.15, FY + 2.88, 9.0), (2.4, 0.16, 4.6), p["iron"], sides="SNEUD")
    ir = p["iron"]
    for x in (-2.9, 2.9):
        rail(t, ir, (x, FY + 0.92, ZS + 0.2), (x, 0.92, ZS + 1.8), 0.07)
        for z, y0, y1 in ((ZS + 0.25, FY, FY + 0.9), (ZS + 1.8, 0.0, 0.92)):
            t.box((x, (y0 + y1) / 2, z), (0.07, y1 - y0, 0.07), ir, sides="SNEW")
    for z in (7.1, 10.9):
        rail(t, ir, (E + 0.02, FY + 3.95, z), (E + 2.1, FY + 2.96, z))
    t.box((E + 0.55, FY + 0.62, 10.45), (0.22, 1.24, 0.22), ir, sides="SNEWU")
    t.flat_up(E, E + 2.8, 6.8, 11.2, FY, p["walk"], whole=True)
    t.face("east", 6.8, 11.2, 0, FY, E + 2.8, p["concrete"], whole=True)
    t.face("north", E, E + 2.8, 0, FY, 6.8, p["concrete"], whole=True)
    t.face("south", E, E + 0.5, 0, FY, 11.2, p["concrete"], whole=True)
    r, c = p["ramp"], p["concrete"]
    x0, x1 = E + 0.5, E + 2.7
    sh.shape(t, r, [(x0, 0.02, 19.2), (x1, 0.02, 19.2), (x1, FY, 11.2), (x0, FY, 11.2)], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 1.0)
    sh.shape(t, c, [(x1, 0, 19.2), (x1, 0, 11.2), (x1, FY, 11.2), (x1, 0.02, 19.2)], [(0, 0), (c.mw, 0), (c.mw, c.mh), (0, 0.1)], 0.9)
    sh.shape(t, c, [(x0, 0, 11.2), (x0, 0, 19.2), (x0, 0.02, 19.2), (x0, FY, 11.2)], [(0, 0), (c.mw, 0), (c.mw, 0.1), (0, c.mh)], 0.9)
    t.flat_up(E + 0.4, E + 2.8, 19.0, 20.2, 0.03, p["walk"], whole=True)
    xr = E + 2.66
    rail(t, ir, (xr, FY + 0.92, 11.2), (xr, 0.92, 19.1))
    rail(t, ir, (xr, FY + 0.92, 6.84), (xr, FY + 0.92, 11.2))
    rail(t, ir, (E + 0.1, FY + 0.92, 6.84), (xr, FY + 0.92, 6.84))
    for z, y in ((6.84, FY), (9.0, FY), (11.2, FY), (13.8, 0.48), (16.4, 0.24), (19.05, 0.02)):
        t.box((xr, y + 0.46, z), (0.055, 0.92, 0.055), ir, sides="SNEW")
    # the back steps
    for k in range(4):
        y, zc = FY - k * 0.18, GN - 0.28 - k * 0.34
        t.flat_up(-1.4, 1.4, zc - 0.18, GN if k == 0 else zc + 0.18, y, p["step"], whole=True)
        t.face("north", -1.4, 1.4, y - 0.18, y, zc - 0.18, p["riser"], whole=True, ground=False)
        for way, x in (("west", -1.4), ("east", 1.4)):
            t.face(way, zc - 0.18, GN if k == 0 else zc + 0.18, 0, y, x, p["concrete"], whole=True)
    # the fire stair on the west end
    t.box((W - 0.8, FY2, 9.0), (1.5, 0.18, 2.6), ir, sides="SNWUD")
    r = p["treads"]
    xa, xb = W - 1.35, W - 0.25
    pts = [(xa, 0.1, 13.8), (xb, 0.1, 13.8), (xb, FY2, 7.8), (xa, FY2, 7.8)]
    sh.shape(t, r, pts, [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 1.0)
    sh.shape(t, r, pts[::-1], [(0, r.mh), (r.mw, r.mh), (r.mw, 0), (0, 0)], 0.6)
    for x in (W - 1.52, W - 0.08):
        for z in (7.8, 10.2):
            t.box((x, FY2 / 2, z), (0.12, FY2 + 0.2, 0.12), ir, sides="SNEW")
    rail(t, ir, (W - 1.5, FY2 + 1.05, 7.7), (W - 1.5, 1.1, 13.8))
    rail(t, ir, (W - 1.5, FY2 + 1.05, 7.7), (W - 1.5, FY2 + 1.05, 10.3))
    cv.reveals(t, "south", RZ, 0.38, [DOOR], p["jamb"], y_from=FY)
    cv.reveals(t, "east", E, T, [SIDE], p["jamb"], y_from=FY)
    cv.reveals(t, "north", GN, T, [BACKDOOR], p["jamb"], y_from=FY)

    t.inside()
    a, b, c, d = W + T, E - T, ZN + T, ZS - T
    f, h = FY + 0.03, FY2 - 0.24
    dz, dx = RZ - 0.38, 3.58
    t.face("north", a, -dx, f, h, d, p["ifrontw"], whole=True)
    t.face("north", dx, b, f, h, d, p["ifronte"], whole=True)
    t.wall("north", dz, -dx, dx, f, h, p["idoor"], [DOOR], Y0=FY)
    for way, x in (("west", -dx), ("east", dx)):
        t.face(way, dz, d, f, h, x, p["jamb"], whole=True)
    t.wall("south", c, a, b, f, h, p["iback"], [PASS], Y0=FY)
    t.face("east", c, d, f, h, a, p["iwest"], whole=True)
    t.wall("west", b, c, d, f, h, p["ieast"], [SIDE], Y0=FY)
    cv.reveals(t, "south", c, T, [PASS], p["jamb"], y_from=FY)
    for x0, x1, z0, z1 in ((a, 0.0, c, dz), (0.0, b, c, dz), (a, -dx, dz, d), (dx, b, dz, d)):
        t.flat_up(x0, x1, z0, z1, f, p["floor"], whole=True)
        t.flat_up(x0, x1, z0, z1, h, p["ceil"], down=True, whole=True)
    # the old gym
    ga, gb, gc, gh = GW + T, GE - T, GN + T, GROOF - 0.14
    t.face("east", gc, ZN, f, gh, ga, p["igym"], whole=True)
    t.face("west", gc, ZN, f, gh, gb, p["igym"], whole=True)
    t.wall("south", gc, ga, gb, f, gh, p["igymn"], [BACKDOOR], Y0=FY)
    t.wall("north", ZN, ga, gb, f, gh, p["igyms"], [PASS], Y0=FY)
    t.flat_up(ga, gb, gc, ZN, f, p["gfloor"], whole=True)
    t.flat_up(ga, gb, gc, ZN, gh, p["gceil"], down=True, whole=True)
    for s in (-1, 1):
        for way, ox in (("east", 0.04), ("west", -0.04)):
            t.face(way, 14.57, 15.53, FY, FY + 2.44, s * 1.15 + ox, p["leaf"], whole=True)
        z = 9.0 + s * 0.92
        for way, oz in (("south", 0.04), ("north", -0.04)):
            t.face(way, E - T - 0.95, E - T - 0.01, FY, FY + 2.30, z + oz, p["gleaf"], whole=True)
    oak = {q: p["oak"] for q in "SNEW"}
    t.box((24.6, FY + 1.18, 12.6), (2.8, 1.35, 0.45), p["mail"], sides="SNEWU", per={"E": p["oak"], "W": p["oak"], "U": p["oak"]})
    t.box((24.6, FY + 0.28, 12.6), (2.9, 0.50, 0.55), p["oak"], sides="SNEWU")


ot.build(__file__, "oxgate_school_flats", {"": {"seed": 1926}}, paint, model,
         "The old school as flats, painted: two floors of tall classroom windows, the recessed stone doorway with a blank "
         "board, the bell cupola, the residents' side door and ramp; the ground-floor hall and the old gym walked in.")
