"""Oxgate's downtown brewery and beer garden, painted: brick freight warehouse, taproom, copper kettles and picnic yard.

Run with:  python3 art/build.py oxgate_brewery_painted
Today's shape and solid (art/oxgate_brewery.py), and real see-through glass on the three brewhouse windows. The brewer
has chalked up what is on tap, hung his apron by the kettles and left a few empties out in the garden.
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

W0, W1, N, S, T, FY, GF, TOP = -28.0, 28.0, -12.0, 35.8, 0.44, 0.08, 5.0, 9.6
HIGH = 10.65                                                                     # the parapet's outer face runs up to here
GZ0 = -37.8
BRICK, DARK, LIME, STEEL = "#854033", "#622d23", "#ccc6b8", "#25292e"
DOOR = (-11.0, 2.6, FY, FY + 2.8)
GLASS = [(7.0, 5.2, 0.75, 4.35), (15.0, 5.2, 0.75, 4.35), (23.0, 4.2, 0.75, 4.35)]
S_HOLES = [DOOR] + GLASS
N_HOLES = [(-11.0, 2.8, FY, FY + 2.7)]
TABLES = [(x, z) for x in (-22.0, -11.0, 0.0, 11.0, 22.0) for z in (-19.0, -29.8)]


def outer(r, holes_painted, u, windows):
    """A long wall from the ground to the parapet's top; u: metres along x to metres along the picture."""
    ow.brickband(r, 0.45, TOP, BRICK)
    ow.concrete(r, 0.0, 0.45)
    ow.brickband(r, TOP, HIGH, DARK)
    ow.stone_cope(r, 4.85, 5.15)
    r.fill(DARK, r.box(0, TOP - 0.25, r.mw, TOP))
    for x in range(-24, 25, 8):                                                  # the upper storey's warehouse sash
        if x < 24:
            a = u(x + 4.0)
            r.fill(LIME, r.box(a - 1.85, 5.96, a + 1.85, 6.15))
            r.fill(LIME, r.box(a - 1.85, 8.46, a + 1.85, 8.64))
            ow.factory_window(r, a - 1.7, 6.14, a + 1.7, 8.46, 6, 3, lit=x in (-16, 0))
    for x, w, y0, y1 in windows:
        a = u(x)
        r.fill(LIME, r.box(a - w / 2 - 0.15, y0 - 0.16, a + w / 2 + 0.15, y0))
        r.fill(STEEL if x > 3 else LIME, r.box(a - w / 2 - 0.15, y1, a + w / 2 + 0.15, y1 + 0.2))
        cv.window(r, a, y0, w, y1 - y0, panes=4, transom=0.72, lit=True)
    cv.grime(r, 16, 1.3, 0.35)


def inner(r):
    r.fill("#8e4a3a")
    ow.brickband(r, 0.0, r.mh, "#94584a")
    r.fill("#5a3f2a", r.box(0, 0, r.mw, 1.3))                                    # the wainscot
    for x in np.arange(0, r.mw, 0.4):
        r.shade(r.box(x, 0, x + 0.04, 1.3), "#1c1008", 0.5)
    r.fill("#3e2a1a", r.box(0, 1.28, r.mw, 1.42))
    r.shade(op.ramp(r.Y, 3.2, r.mh), "#181010", 0.45)


def cask(r, x, y, rad):
    r.fill("#8a5e34", r.oval(x, y, rad, rad))
    r.fill("#3a3228", np.maximum(r.oval(x, y, rad, rad) - r.oval(x, y, rad * 0.88, rad * 0.88), 0))
    r.fill("#a87844", r.oval(x, y, rad * 0.6, rad * 0.6))
    r.fill("#2a2018", r.oval(x, y - rad * 0.3, 0.05, 0.05))


def paint(s, st):
    p = {}
    w = W1 - W0
    p["south"] = r = ot.block(s, "south", w, HIGH, wide=1000)
    outer(r, True, lambda x: x - W0, [(-21.0, 4.4, 0.85, 4.1), (-2.0, 4.4, 0.85, 4.1)] + GLASS)
    a = -11.0 - W0
    r.fill(STEEL, r.box(a - 1.45, 0, a + 1.45, 3.0))
    r.fill("#3a3028", r.box(a - 1.3, 0, a + 1.3, 2.88))
    p["north"] = r = ot.block(s, "north", w, HIGH, wide=900)
    u = lambda x: W1 - x
    outer(r, False, u, [(-20.0, 4.0, 0.9, 3.8), (0.0, 4.0, 0.9, 3.8)])
    r.fill(LIME, r.box(u(-11) - 1.55, 2.78, u(-11) + 1.55, 3.02))
    p["side"] = r = ot.block(s, "side", S - N, HIGH, wide=720)
    ow.brickband(r, 0.45, TOP, BRICK)
    ow.concrete(r, 0.0, 0.45)
    ow.brickband(r, TOP, HIGH, DARK)
    ow.stone_cope(r, 4.85, 5.15)
    for k in range(6):
        x = 4.0 + 8.0 * k
        r.fill(LIME, r.box(x - 1.85, 8.46, x + 1.85, 8.64))
        ow.factory_window(r, x - 1.7, 6.14, x + 1.7, 8.46, 6, 3, lit=k == 2)
        r.fill("#4a2018", r.box(x - 1.3, 1.0, x + 1.3, 3.4), 0.55)               # bricked-up freight doors
        r.fill(LIME, r.box(x - 1.45, 3.4, x + 1.45, 3.6))
    cv.grime(r, 14, 1.3, 0.35)
    p["south in"] = r = ot.block(s, "south inside", w - 2 * T, GF - FY, wide=900)
    inner(r)
    u = lambda x: W1 - T - x
    for x in (-21.0, -2.0):
        cv.window(r, u(x), 0.77, 4.4, 3.25, panes=4, transom=0.72, lit=False, day=True)
    for x, ww, y0, y1 in S_HOLES[1:]:
        r.fill(STEEL, r.box(u(x) - ww / 2 - 0.12, y0 - FY - 0.12, u(x) + ww / 2 + 0.12, y1 - FY + 0.12))
    p["north in"] = r = ot.block(s, "north inside", w - 2 * T, GF - FY, wide=900)
    inner(r)
    u = lambda x: x - W0 - T
    for x in (-20.0, 0.0):
        cv.window(r, u(x), 0.82, 4.0, 2.9, panes=4, transom=0.72, lit=False, day=True)
    for k in range(9):                                                           # casks stacked along the back wall
        cask(r, u(9.0) + 0.95 * k, 0.45, 0.45)
    for k in range(8):
        cask(r, u(9.0) + 0.47 + 0.95 * k, 1.25, 0.45)
    r.fill("#23282a", r.box(u(-6.6), 1.7, u(-4.0), 3.3))                          # what is on tap, in chalk
    for j in range(5):
        r.fill("#e4dcc0", r.box(u(-6.4), 1.9 + 0.26 * j, u(-5.0) - 0.2 * (j % 3), 1.98 + 0.26 * j), 0.8)
        r.fill("#e8c060", r.box(u(-4.6), 1.9 + 0.26 * j, u(-4.2), 1.98 + 0.26 * j), 0.8)
    p["bar wall"] = r = ot.block(s, "bar wall", S - N - 2 * T, GF - FY, wide=640)
    inner(r)
    z = lambda v: v - N - T
    r.fill("#3e2a1a", r.box(z(9.5), 1.3, z(22.5), 3.3))
    for y in (1.75, 2.45):
        r.fill("#8a6a44", r.box(z(9.7), y, z(22.3), y + 0.08))
        for x in np.arange(z(10.0), z(22.0), 0.4):
            r.fill(("#c98a2c", "#e8e4d0", "#7a3a20", "#d8b050")[int(r.rng.integers(4))], r.box(x, y + 0.08, x + 0.22, y + 0.5))
    for x in np.arange(z(13.0), z(19.5), 0.8):                                    # taps
        r.fill("#c8ced2", r.box(x, 0.9, x + 0.08, 1.45))
        r.fill("#8c3a30", r.oval(x + 0.04, 1.5, 0.09, 0.14))
    p["brew wall"] = r = ot.block(s, "brew wall", S - N - 2 * T, GF - FY, wide=640)
    inner(r)
    for y in (3.3, 3.75):
        r.fill("#c9d0d4", r.box(0, y, r.mw, y + 0.12))
        r.fill("#b86b3a", r.box(0, y - 0.2, r.mw, y - 0.12))
        for x in np.arange(2, r.mw, 5.0):
            r.fill("#8c3a30", r.oval(x, y + 0.06, 0.2, 0.2))
    for x in (8.0, 9.2):                                                          # aprons on their pegs
        r.fill("#4a5a46", r.poly([(x, 0.9), (x + 0.8, 0.9), (x + 0.6, 2.0), (x + 0.2, 2.0)]))
    for x in np.arange(22.0, 30.0, 0.9):                                          # sacks of malt
        r.fill("#b8a070", r.oval(x, 0.45, 0.42, 0.55))
        r.fill("#6a5434", r.box(x - 0.2, 0.4, x + 0.2, 0.55))
    p["floor"] = r = ot.block(s, "floor", w - 2 * T, S - N - 2 * T, wide=800)
    r.fill("#7a6652")
    r.mottle(2.5, 2.5, 0.14)
    for y in np.arange(0, r.mh, 0.3):
        r.shade(r.box(0, y, r.mw, y + 0.04), "#1e1208", 0.4)
    bx = lambda x: x - W0 - T
    bz = lambda v: r.mh - (v - N - T)
    r.fill("#8a877f", r.box(bx(3.0), bz(34.9), bx(25.0), bz(21.0)))               # the brewhouse floor and its drain
    for x in np.arange(bx(3.0), bx(25.0), 1.2):
        r.shade(r.box(x, bz(34.9), x + 0.04, bz(21.0)), "#2a2620", 0.45)
    r.fill("#33373b", r.box(bx(4.0), bz(28.3), bx(24.0), bz(28.0)))
    for x, v in ((-11, 14), (-11, 21), (-4, 14), (-4, 21)):
        r.shade(r.oval(bx(x), bz(v), 2.0, 1.6, 0.8), "#2a1c10", 0.3)
    p["ceiling"] = r = ot.block(s, "ceiling", w - 2 * T, S - N - 2 * T, wide=480)
    r.fill("#6a4e34")
    r.mottle(2.0, 2.0, 0.16)
    for y in np.arange(1.0, r.mh, 4.0):
        r.fill("#3a281a", r.box(0, y, r.mw, y + 0.4))
    for x in np.arange(5.0, r.mw, 8.0):
        for y in np.arange(3.0, r.mh, 8.0):
            r.light(r.oval(x, y, 1.8, 1.8, 0.9), "#ffd890", 0.6)
            r.fill("#ffeaa8", r.oval(x, y, 0.35, 0.35))
            op.glows(r, x - 0.4, y - 0.4, x + 0.4, y + 0.4)
    p["jamb"] = r = ot.strip(s, "jamb", 4.0, 0.44, 70)
    ow.brickband(r, 0.0, 0.44, BRICK)
    p["dark"] = r = ot.strip(s, "parapet brick", 8.0, 1.05, 50)
    ow.brickband(r, 0.0, 1.05, DARK)
    p["lime"] = ot.flat(s, "limestone", LIME, 0.14)
    p["pier"] = r = ot.block(s, "pier", 0.85, 4.6, 48)
    ow.brickband(r, 0.0, 4.6, DARK)
    r.fill(LIME, r.box(0, 4.42, 0.85, 4.6))
    r.fill(LIME, r.box(0, 0.0, 0.85, 0.2))
    p["tar"] = r = ot.block(s, "roof", 54.8, S - N - 1.2, wide=400)
    op.tar(r, 3.0)
    for x, y in ((14.0, 12.0), (20.0, 12.0), (40.0, 30.0)):
        r.fill("#8a9096", r.box(x, y, x + 2.4, y + 1.8))
        r.shade(r.box(x + 2.4, y - 0.4, x + 3.0, y + 1.6), "#000000", 0.4)
    p["steel"] = ot.flat(s, "dark steel", STEEL, 0.16)
    p["canopy"] = r = ot.strip(s, "canopy edge", 6.4, 0.24, 80)
    r.fill(STEEL)
    r.light(r.box(0, 0.19, 6.4, 0.24), alpha=0.35)
    for x in np.arange(0.2, 6.4, 0.5):
        r.fill("#8a5030", r.oval(x, 0.08, 0.03, 0.03))
    p["sign"] = r = ot.block(s, "sign", 11.5, 1.25, 60)
    ow.signboard(r)
    p["door"] = r = ot.block(s, "door leaf", 1.12, 2.76, 80)
    r.fill("#3a3028")
    r.raised(0.14, 0.2, 0.98, 1.0, 0.07, sunk=True)
    op.pane(r, 0.18, 1.2, 0.94, 2.55, lights=False)
    r.fill("#c8a850", r.box(0.9, 1.05, 1.0, 1.25))
    p["bar"] = r = ot.strip(s, "bar front", 7.0, 1.12, 70)
    r.fill("#6e4b2b")
    for x in np.arange(0.1, 7, 1.0):
        r.raised(x, 0.18, x + 0.82, 0.9, 0.06, sunk=True)
    r.fill("#c9a03a", r.box(0, 0.08, 7, 0.14))
    r.mottle(1.0, 0.2, 0.16)
    p["bar top"] = r = ot.block(s, "bar top", 1.1, 14.0, 48)
    r.fill("#8a6238")
    r.mottle(0.4, 2.0, 0.14)
    for y in (1.5, 3.2, 6.0, 9.4, 12.1):
        x = float(r.rng.uniform(0.2, 0.8))
        r.fill("#e8b840", r.oval(x, y, 0.09, 0.09))
        r.fill("#f4f0e4", r.oval(x, y, 0.05, 0.05))
    p["picnic"] = r = ot.block(s, "table top", 2.4, 0.9, 60)
    r.fill("#9c7448")
    r.mottle(0.6, 0.1, 0.18)
    for y in (0.22, 0.45, 0.68):
        r.shade(r.box(0, y, 2.4, y + 0.025), "#2a1808", 0.65)
    r.shade(r.oval(1.6, 0.5, 0.14, 0.14), "#4a3020", 0.4)
    p["wood"] = r = ot.strip(s, "table edge", 2.4, 0.1, 60)
    r.fill("#7d5c3b")
    r.mottle(0.5, 0.1, 0.2)
    p["trestle"] = r = ot.block(s, "trestle", 1.7, 0.76, 50)
    r.fill("#7d5c3b")
    r.fill("#5a4028", r.box(0.7, 0, 1.0, 0.76))
    r.fill("#5a4028", r.box(0, 0.35, 1.7, 0.45))
    p["fence"] = r = ot.strip(s, "fence", 6.0, 2.1, 56)
    r.fill("#7d5c3b")
    r.mottle(1.0, 1.0, 0.14)
    for x in np.arange(0, 6, 0.2):
        r.shade(r.box(x, 0, x + 0.025, 2.1), "#20140a", 0.7)
        r.fill("#8c6a46" if int(x * 5) % 7 == 0 else "#7d5c3b", r.box(x + 0.05, 0, x + 0.17, 2.1), 0.4)
    for y in (0.35, 1.65):
        r.fill("#5a4028", r.box(0, y, 6, y + 0.12))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.5), "#3a3020", 0.45)
    p["gravel"] = r = ot.block(s, "gravel", 62.0, GZ0 * -1 + N, wide=700)
    r.fill("#928b7e")
    r.mottle(5.0, 5.0, 0.14)
    r.mottle(0.3, 0.3, 0.16)
    for _ in range(160):
        x, y = float(r.rng.uniform(0, 62)), float(r.rng.uniform(0, r.mh))
        r.fill(("#b8b2a4", "#6a645a")[int(r.rng.integers(2))], r.oval(x, y, 0.12, 0.1))
    for x, z in TABLES:
        r.shade(r.oval(x + 31.0, r.mh - (z - GZ0), 2.2, 1.6, 0.8), "#4a4030", 0.35)
    r.shade(r.line(20.0, r.mh, 20.0, 0.0, 2.0, 0.8), "#5a5040", 0.3)              # the worn way from the back door
    p["lampbulb"] = r = ot.block(s, "bulb", 0.16, 0.2, 100)
    r.fill("#f7dc7a")
    r.light(r.oval(0.08, 0.08, 0.06, 0.08), "#fff8d8", 1.0)
    op.glows(r, 0, 0, 0.16, 0.2)
    for name, c in (("steel tank", "#c2c9d0"), ("copper", "#b86b3a")):
        p[name] = r = ot.strip(s, name, 8.9, 4.0, 40)
        r.fill(c)
        for x in (0.8, 3.0, 5.3, 7.6):
            r.light(r.box(x, 0, x + 0.45, 4), "#ffffff", 0.45)
            r.shade(r.box(x + 1.0, 0, x + 1.7, 4), "#20140c", 0.3)
        for y in (0.5, 2.0, 3.3):
            r.fill("#4a4e54" if name == "steel tank" else "#7a4420", r.box(0, y, 8.9, y + 0.09))
        r.fill("#24282c", r.oval(2.2, 1.2, 0.34, 0.34))                           # the hatch and its gauge
        r.fill("#e8e4d8", r.oval(2.2, 2.6, 0.2, 0.2))
    return p


def shell(t, p, far):
    t.wall("south", S, W0, W1, 0, HIGH, p["south"], [] if far else S_HOLES, Y0=0)
    t.wall("north", N, W0, W1, 0, HIGH, p["north"], [] if far else N_HOLES, Y0=0)
    for way, x in (("east", W1), ("west", W0)):
        t.face(way, N, S, 0, HIGH, x, p["side"], whole=True)
    t.flat_up(-27.4, 27.4, N + 0.6, S - 0.6, TOP + 0.4, p["tar"], whole=True)
    mid, deep = (N + S) / 2, S - N
    if far:
        for way, z in (("north", S - 0.7), ("south", N + 0.7)):
            t.face(way, W0, W1, TOP + 0.4, HIGH, z, p["dark"], ground=False)
        for way, x in (("west", W1 - 0.7), ("east", W0 + 0.7)):
            t.face(way, N, S, TOP + 0.4, HIGH, x, p["dark"], ground=False)
        return
    for z, inward in ((N + 0.35, "south"), (S - 0.35, "north")):
        t.face(inward, W0 + 0.7, W1 - 0.7, TOP + 0.4, HIGH, z + (0.35 if inward == "south" else -0.35), p["dark"], ground=False)
        t.box((0.0, TOP + 1.14, z), (56.4, 0.18, 0.84), p["lime"], sides="SNEWU")
    for x, inward in ((W0 + 0.35, "east"), (W1 - 0.35, "west")):
        t.face(inward, N + 0.7, S - 0.7, TOP + 0.4, HIGH, x + (0.35 if inward == "east" else -0.35), p["dark"], ground=False)
        t.box((x, TOP + 1.14, mid), (0.84, 0.18, deep - 0.8), p["lime"], sides="EWU")
    for x in range(-24, 25, 8):
        for z, out, way in ((N, -1, "north"), (S, 1, "south")):
            t.box((x, (GF + TOP) / 2, z + out * 0.2), (0.85, TOP - GF, 0.4), p["pier"], sides=("S" if out > 0 else "N") + "EWD")


def front(t, p, far):
    t.box((-11.0, 3.3, S + 1.0), (6.4, 0.24, 2.0), p["canopy"], sides="SEW" if far else "SEWUD", per={"U": p["steel"], "D": p["steel"]} if not far else None)
    if far:
        t.flat_up(-14.2, -7.8, S, S + 2.0, 3.42, p["steel"], whole=True)
    t.face("south", -16.75, -5.25, 3.725, 4.975, S + 0.07, p["sign"], whole=True, ground=False)
    if far:
        return
    cv.reveals(t, "south", S, T, S_HOLES, p["jamb"])
    cv.reveals(t, "north", N, T, N_HOLES, p["jamb"])
    for x, w, z0, z1 in ((-11.0, 2.6, S - T, S), (-11.0, 2.8, N, N + T)):         # the two thresholds
        t.flat_up(x - w / 2, x + w / 2, z0, z1, FY + 0.04, p["lime"], whole=True)
    for x, w, y0, y1 in GLASS:
        t.box((x, 0.68, S + 0.08), (w + 0.3, 0.16, 0.24), p["lime"], sides="SEWUD")
        t.box((x, 4.42, S + 0.08), (w + 0.3, 0.18, 0.24), p["steel"], sides="SEWUD")
        for k in (-1, 0, 1):
            m = x + k * w / 4
            cv.thin(t, p["steel"], [(m - 0.045, y0, S - T / 2 + 0.02), (m + 0.045, y0, S - T / 2 + 0.02),
                                    (m + 0.045, y1, S - T / 2 + 0.02), (m - 0.045, y1, S - T / 2 + 0.02)], [(0, 0), (0.09, 0), (0.09, 0.7), (0, 0.7)])
    for sx in (-1, 1):
        x, z = -11.0 + sx * 1.22, S - T - 0.58
        cv.thin(t, p["door"], [(x, FY, z + 0.56), (x, FY, z - 0.56), (x, 2.84, z - 0.56), (x, 2.84, z + 0.56)],
                [(0, 0), (1.12, 0), (1.12, 2.76), (0, 2.76)])


def wire(t, p, a, b, h=0.04):
    cv.thin(t, p["steel"], [a, b, (b[0], b[1] + h, b[2]), (a[0], a[1] + h, a[2])], [(0, 0), (0.9, 0), (0.9, 0.04), (0, 0.04)])


def bulb(t, p, x, z, along_x):
    a, b = ((x - 0.08, z), (x + 0.08, z)) if along_x else ((x, z - 0.08), (x, z + 0.08))
    cv.thin(t, p["lampbulb"], [(a[0], 3.85, a[1]), (b[0], 3.85, b[1]), (b[0], 4.05, b[1]), (a[0], 4.05, a[1])],
            [(0, 0), (0.16, 0), (0.16, 0.2), (0, 0.2)])


def garden(t, p, far):
    t.flat_up(-31.0, 31.0, GZ0, N, 0.08, p["gravel"], whole=True)
    for c, size, sides in (((0.0, 1.05, GZ0), (62.0, 2.1, 0.18), "SN"), ((31.0, 1.05, (GZ0 + N) / 2), (0.18, 2.1, N - GZ0), "EW"),
                           ((-31.0, 1.05, -28.0), (0.18, 2.1, 19.6), "EW")):
        t.box(c, size, p["fence"], sides=sides if far else sides + "U" + ("EW" if sides == "SN" else "SN"))
    if far:
        for x, z in TABLES[::2]:
            t.flat_up(x - 1.2, x + 1.2, z - 0.9, z + 0.9, 0.8, p["picnic"], whole=True)
        return
    for x, z in TABLES:
        t.box((x, 0.78, z), (2.4, 0.1, 0.9), p["wood"], sides="SNEWU", per={"U": p["picnic"]})
        for s in (-1, 1):
            t.box((x, 0.45, z + s * 0.8), (2.4, 0.08, 0.34), p["wood"], sides="SNEWU", per={"U": p["picnic"]})
            lx = x + s * 0.85
            cv.thin(t, p["trestle"], [(lx, 0.08, z + 0.8), (lx, 0.08, z - 0.8), (lx, 0.74, z - 0.8), (lx, 0.74, z + 0.8)],
                    [(0, 0), (1.7, 0), (1.7, 0.76), (0, 0.76)])
    for x in (-24.0, -8.0, 8.0, 24.0):
        for z in (-15.0, -34.5):
            t.box((x, 2.1, z), (0.16, 4.2, 0.16), p["steel"], sides="SNEW")
        wire(t, p, (x, 4.03, -15.0), (x, 4.03, -34.5))
        for z in (-17.5, -21.0, -24.5, -28.0, -31.5):
            bulb(t, p, x, z, True)
    for z in (-15.0, -34.5):
        wire(t, p, (-24.0, 4.03, z), (24.0, 4.03, z))
        for x in range(-20, 21, 5):
            bulb(t, p, float(x), z, True)


def vessel(t, p, x, z, r, ys, piece, legs, leg, dy):
    """A brew vessel on four legs: ys = (the bottom's point, the barrel's foot, its head, the crown)."""
    low, foot, head, top = ys
    sh.round_wall(t, piece, x, z, 0.25, low, foot, 10, top=r)
    sh.round_wall(t, piece, x, z, r, foot, head, 10)
    sh.round_wall(t, piece, x, z, r, head, top, 10, top=0.4)
    sh.cap(t, p["steel"], x, z, 0.4, top, 10)
    for lx in (-legs, legs):
        for lz in (-legs, legs):
            t.box((x + lx, FY + dy / 2, z + lz), (leg, dy, leg), p["steel"], sides="SNEW")


def inside(t, p):
    a, b, c, d = W0 + T, W1 - T, N + T, S - T
    t.flat_up(a, b, c, d, FY + 0.04, p["floor"], whole=True)
    t.wall("north", d, a, b, FY, GF, p["south in"], S_HOLES, Y0=FY)
    t.wall("south", c, a, b, FY, GF, p["north in"], N_HOLES, Y0=FY)
    t.face("east", c, d, FY, GF, a, p["bar wall"], whole=True)
    t.face("west", c, d, FY, GF, b, p["brew wall"], whole=True)
    t.flat_up(a, b, c, d, GF - 0.01, p["ceiling"], down=True, whole=True)
    t.box((-19.0, FY + 0.56, 16.0), (1.1, 1.12, 14.0), p["bar"], sides="SNEWU", per={"U": p["bar top"]})
    for x, z in ((-11.0, 14.0), (-11.0, 21.0), (-4.0, 14.0), (-4.0, 21.0)):
        t.box((x, FY + 0.76, z), (2.2, 0.08, 1.2), p["wood"], sides="SNEWU", per={"U": p["picnic"]})
        for s in (-0.9, 0.9):
            cv.thin(t, p["trestle"], [(x + s, FY, z + 0.55), (x + s, FY, z - 0.55), (x + s, FY + 0.72, z - 0.55), (x + s, FY + 0.72, z + 0.55)],
                    [(0, 0), (1.7, 0), (1.7, 0.76), (0, 0.76)])
    for x in (6.5, 11.0, 15.5, 20.0):
        vessel(t, p, x, 31.2, 1.42, (FY + 0.6, FY + 1.45, FY + 4.25, FY + 4.7), p["steel tank"], 0.92, 0.14, 1.6)
    for x in (9.0, 17.5):
        vessel(t, p, x, 24.5, 1.65, (FY + 0.3, FY + 0.4, FY + 3.2, FY + 4.4), p["copper"], 1.05, 0.18, 0.56)
        t.box((x, FY + 4.66, 24.5), (0.5, 0.6, 0.5), p["copper"], sides="SNEW")     # the steam pipe up


def model(t, p, st, far):
    t.stretch = False
    shell(t, p, far)
    front(t, p, far)
    garden(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


def glass(name, png, s, p):
    cv.see_through([(x - w / 2, x + w / 2, y0, y1, S - T / 2) for x, w, y0, y1 in GLASS], alpha=0.25)


ot.build(__file__, "oxgate_brewery", {"": {"seed": 1904}}, paint, model,
         "Oxgate's brewery and beer garden, painted: the two-storey brick freight warehouse, the walkable taproom with "
         "its bar, fermenters and copper kettles behind real see-through glass (node `glass`), and the fenced garden with "
         "picnic tables and string lights.", parts=glass)
