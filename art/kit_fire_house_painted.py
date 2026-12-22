"""The campus fire house, painted: a limestone ground floor with two arched bays, Old Main's brick over it, the hose tower.

Run with:  python3 art/build.py kit_fire_house_painted
Today's size, openings, rooms and solid shape (art/kit_fire_house.py), on art/lib/oc_campus.py, so it stands with the
halls and is no twin of the town's firehouse. The tablet stays blank. The student company has left its coats on the
lockers, chili on the ring and a hand of cards in the watch office.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

W, E, N, S, T, FL, F2, CEIL, ROOF, PAR = -15.0, 15.0, -11.0, 11.0, 0.42, 0.08, 5.0, 4.64, 8.9, 9.9
BAYS = [(-6.8, 4.4, FL, FL + 4.1), (1.4, 4.4, FL, FL + 4.1)]
FRONT = BAYS + [(10.4, 1.4, FL, FL + 2.4)]
BACK = [(10.4, 1.6, FL, FL + 2.35)]
UP = (5.85, 7.95)
SIDE_Z = (-6.2, -1.8, 2.6, 6.8)
TX, TZ = -12.7, -8.7
RED = "#a82420"


def storeys(r, wide):
    """Limestone to the belt, brick above, the courses between."""
    cv.ashlar(r.cut(0, 0, wide, F2, "ground"), oc.LIME, oc.JOINT, 1.3, 0.55)
    cv.bricks(r.cut(0, F2, wide, PAR, "upper"), oc.BRICK, oc.MORTAR, course=0.16, length=0.48)
    r.shade(r.box(0, 0, wide, 0.5), "#4a4438", 0.45)
    cv.band(r, F2 - 0.13, F2 + 0.13, "#e5dfd2")
    cv.band(r, ROOF - 0.09, ROOF + 0.21, "#e5dfd2")
    cv.band(r, PAR - 0.12, PAR, "#e5dfd2")


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)

    def upper(r, u, seed):
        cv.sash(r, u - 0.75, UP[0], u + 0.75, UP[1], frame=oc.FRAME, stone=oc.LIME, bars=1,
                blind=float(dice.choice((0, 0, 0.3, 0.5))), lamp=0.6 if seed % 5 == 2 else 0.0, seed=seed)

    def lower(r, u, w, y0, y1, seed):
        r.shade(r.box(u - w / 2 - 0.22, y0 - 0.2, u + w / 2 + 0.22, y1 + 0.3), "#6a5a40", 0.2)
        cv.sash(r, u - w / 2, y0, u + w / 2, y1, frame=oc.FRAME, stone="#e5dfd2", bars=2, blind=0.0, lamp=0.5 if seed % 2 else 0.0, seed=seed)

    def arch(r, u):
        """The bay's voussoirs and keystone over its square opening, and the red lamps' brackets."""
        for k in range(11):
            a = -2.6 + 0.47 * k
            r.fill("#e5dfd2" if k % 2 else "#c4bba4", r.poly([(u + a * 0.93, 4.18), (u + (a + 0.45) * 0.93, 4.18), (u + (a + 0.45) * 1.03, 4.84), (u + a * 1.03, 4.84)]))
        r.fill("#e5dfd2", r.poly([(u - 0.22, 4.16), (u + 0.22, 4.16), (u + 0.34, 4.98), (u - 0.34, 4.98)]))
        r.shade(r.box(u - 2.55, 4.1, u + 2.55, 4.18), "#3a3024", 0.6)
        r.fill("#2a2c30", r.box(u - 2.32, 0, u + 2.32, 4.2))
        r.fill("#141210", r.box(u - 2.2, 0, u + 2.2, 4.18))
        for d in (-2.65, 2.65):
            r.fill("#2a2c30", r.box(u + d - 0.16, 3.25, u + d + 0.16, 3.42))
            r.light(r.oval(u + d, 3.55, 0.3, 0.3, 0.7), "#ff9070", 0.4)

    p["front"] = r = ot.block(s, "front", 30.0, PAR, 34)                          # u = x + 15
    storeys(r, 30.0)
    for x, _, _, _ in BAYS:
        arch(r, x + 15)
    for i, x in enumerate((7.4, 13.1)):
        lower(r, x + 15, 1.5, 1.35, 3.2, i + 1)
    for i, x in enumerate((-11.6, -6.8, -2.7, 1.4, 7.4, 10.4, 13.1)):
        upper(r, x + 15, i + 3)
    r.fill("#e5dfd2", r.box(24.52, 2.48, 26.28, 2.72))
    cv.weather(r, 9, 0.35, 3)
    p["back"] = r = ot.block(s, "back", 30.0, PAR, 24)                            # u = 15 - x
    storeys(r, 30.0)
    for i, x in enumerate((-6.8, -1.5, 3.8)):
        lower(r, 15 - x, 1.6, 1.55, 3.55, i)
    for i, x in enumerate((-6.8, -1.5, 3.8, 10.4)):
        upper(r, 15 - x, i + 11)
    r.fill("#1c1c20", r.box(3.8, 0, 5.4, 2.43))
    r.fill("#e5dfd2", r.box(3.64, 2.37, 5.56, 2.59))
    r.fill("#3a4048", r.box(1.4, 0.2, 2.6, 1.5))                                  # the gas meter and a downpipe
    r.fill("#4a4440", r.box(28.6, 0, 28.76, 9.0))
    cv.weather(r, 11, 0.45, 4)
    for name, seed in (("side east", 5), ("side west", 6)):
        p[name] = r = ot.block(s, name, 22.0, PAR, 26)                            # east u = 11 - z, west u = z + 11
        storeys(r, 22.0)
        for i, z in enumerate(SIDE_Z):
            u = 11 - z if name == "side east" else z + 11
            lower(r, u, 1.5, 1.45, 3.45, i + seed)
            upper(r, u, i + seed + 4)
        oc.quoin_column(r, 0.36, 0.6, F2 - 0.3, (0.36, 0.22))
        cv.weather(r, 7, 0.4, seed)
    p["crest"] = r = ot.block(s, "crest", 13.6, 1.24, 40)
    cv.bricks(r, oc.BRICK, oc.MORTAR, course=0.16, length=0.48)
    r.fill("#e5dfd2", r.box(2.3, 0.14, 11.3, 1.04))
    r.fill("#ece6d8", r.box(2.55, 0.25, 11.05, 0.93))
    r.raised(2.55, 0.25, 11.05, 0.93, 0.07, sunk=True)
    for u in (1.2, 12.4):                                                         # a carved roundel each side, axes crossed
        r.fill(oc.LIME, r.oval(u, 0.6, 0.46, 0.46))
        r.fill(oc.LDARK, r.line(u - 0.3, 0.35, u + 0.3, 0.85, 0.08) + r.line(u - 0.3, 0.85, u + 0.3, 0.35, 0.08))
    r.mottle(1.4, 0.5, 0.08)
    p["lime"] = oc.coping(s, "#e5dfd2")
    p["under"] = oc.small(s, "shaded stone", "#a69e8a")
    p["roof"] = oc.flat_roof(s, "#47494c")
    p["tower"] = r = ot.block(s, "hose tower", 4.6, 8.7, 40)                       # v = y - 8.9
    cv.bricks(r, oc.BRICK, oc.MORTAR, course=0.16, length=0.48)
    r.fill("#e5dfd2", r.oval(2.3, 7.1, 0.82, 0.82) * r.box(1.4, 7.1, 3.2, 8.0))  # the louvred slit, arched
    r.fill("#e5dfd2", r.box(1.6, 2.5, 3.0, 7.1))
    r.fill("#30353a", r.box(1.75, 2.6, 2.85, 7.1))
    r.fill("#30353a", r.oval(2.3, 7.1, 0.55, 0.55) * r.box(1.7, 7.1, 2.9, 7.8))
    for k in range(17):
        r.fill("#7a7468", r.box(1.75, 2.75 + 0.26 * k, 2.85, 2.86 + 0.26 * k))
    r.fill("#e5dfd2", r.box(1.45, 2.28, 3.15, 2.5))
    r.fill("#ece6d8", r.oval(2.3, 1.2, 0.72, 0.72))                               # the company's clock, stopped at ten to four
    r.fill("#3a3428", r.oval(2.3, 1.2, 0.6, 0.6))
    r.fill("#f0ece0", r.oval(2.3, 1.2, 0.52, 0.52))
    r.fill("#1c1a16", r.line(2.3, 1.2, 2.0, 1.45, 0.06) + r.line(2.3, 1.2, 2.55, 1.16, 0.08))
    r.drip(2.3, 2.3, 1.6, 0.6, "#4a3a2a", 0.35)
    r.shade(r.box(0, 8.3, 4.6, 8.7), "#2a1810", 0.4)
    p["pier"] = r = ot.block(s, "tower pier", 0.5, 8.7, 40)
    cv.ashlar(r, oc.LIME, oc.JOINT, 0.6, 0.45)
    cv.weather(r, 1, 0.2, 8)
    p["slate"] = r = oc.slate_roof(s, "tower slate", 5.1, 3.0, 36)
    p["brass"] = r = oc.small(s, "brass", "#d6ab45", 0.2)
    p["plinth"] = oc.stone_plinth(s, 0.53)
    p["apron"] = r = ot.block(s, "apron", 16.6, 1.2, 36)
    r.fill("#929088")
    r.mottle(1.2, 0.4, 0.18)
    r.mottle(0.1, 0.1, 0.1)
    for x in (2.3, 6.3, 10.5, 14.5):
        r.shade(r.line(x, 0.0, x + 0.3, 1.2, 0.2, 0.15), "#201c18", 0.35)
    for u in (4.2, 12.4):                                                         # keep clear
        for k in range(8):
            r.fill("#d4a42c", r.line(u - 2.2 + 0.56 * k, 0.1, u - 1.9 + 0.56 * k, 0.5, 0.09), 0.8)
    p["stripe"] = r = ot.block(s, "bumper", 0.22, 1.15, 56)
    r.fill("#d4a42c")
    for k in range(4):
        r.fill("#1c1c1e", r.line(-0.05, 0.05 + 0.32 * k, 0.27, 0.27 + 0.32 * k, 0.1))
    p["beacon"] = r = oc.small(s, "red lamp", "#e8382c", 0.1)
    op.glows(r, 0, 0, r.mw, r.mh)
    p["bay door"] = r = ot.block(s, "stowed door", 4.2, 3.8, 40)
    r.fill(RED)
    r.mottle(1.0, 0.8, 0.14)
    for k in range(5):
        r.shade(r.box(0, 0.76 * k, 4.2, 0.76 * k + 0.05), "#300806", 0.7)
        for i in range(4):
            r.raised(0.12 + 1.02 * i, 0.12 + 0.76 * k, 1.02 + 1.02 * i, 0.66 + 0.76 * k, 0.05, sunk=True)
    for i in range(4):
        r.fill("#23343e", r.box(0.2 + 1.02 * i, 2.4, 0.94 + 1.02 * i, 2.9))
    r.fill("#8a9094", r.box(0, 0, 0.1, 3.8) + r.box(4.1, 0, 4.2, 3.8))
    p["door"] = r = ot.block(s, "door leaf", 1.3, 2.34, 52)
    cv.door(r, 0.05, 0.0, 1.25, 2.3, "#8f221d", pair=False)

    # ---- inside
    def hall(name, wide, extra, px=30):
        r = ot.block(s, name, wide, CEIL - FL, px)
        cv.room(r, "#e6e0d0", None, 0, "#3a2a18")
        cv.bricks(r.cut(0, 0, wide, 1.4, name + " tiles"), "#c8c0ac", "#8a8478", course=0.14, length=0.3)
        r.fill("#8e3a2f", r.box(0, 1.4, wide, 1.52))
        extra(r)
        return r

    def window_in(r, u, w, y0, y1):
        r.fill(oc.OAK, r.box(u - w / 2 - 0.1, y0 - 0.1, u + w / 2 + 0.1, y1 + 0.1))
        r.fill("#c8dce4", r.box(u - w / 2, y0, u + w / 2, y1))
        r.fill(oc.FRAME, r.box(u - 0.03, y0, u + 0.03, y1) + r.box(u - w / 2, (y0 + y1) / 2 - 0.03, u + w / 2, (y0 + y1) / 2 + 0.03))
        r.light(r.line(u - w / 3, y0 + 0.2, u, y1 - 0.2, 0.2, 0.15), alpha=0.35)

    def reel(r, u, y):
        r.fill("#d8c8a0", r.oval(u, y, 0.52, 0.52))
        for k in (0.42, 0.3, 0.18):
            r.shade(r.oval(u, y, k + 0.03, k + 0.03) * (1 - r.oval(u, y, k, k)), "#5a4020", 0.7)
        r.fill(RED, r.oval(u, y, 0.1, 0.1))

    def hoses(r):                                                                 # the back wall of the hall, u = x + 14.58
        for x in (-6.8, -1.5, 3.8):
            window_in(r, x + 14.58, 1.6, 1.47, 3.47)
        for u in (5.3, 6.5, 10.6):
            reel(r, u, 2.5)
        r.fill("#9aa0a4", r.box(0.6, 3.6, 6.6, 3.7) + r.box(0.6, 3.95, 6.6, 4.05))    # a ladder on its brackets
        for k in range(16):
            r.fill("#9aa0a4", r.box(0.8 + 0.38 * k, 3.6, 0.86 + 0.38 * k, 4.05))
        r.fill("#1c1c20", r.box(24.18, 0, 25.78, 2.27))
        r.fill(oc.OAK, r.box(24.0, 2.27, 25.96, 2.45))
    p["in back"] = hall("hall back", 29.16, hoses)

    def front_in(r):                                                              # seen from within: u = 14.58 - x
        for x, w, _, _ in FRONT:
            u = 14.58 - x
            r.fill("#2a2c30", r.box(u - w / 2 - 0.12, 0, u + w / 2 + 0.12, 4.3 if w > 2 else 2.44))
            r.fill("#141210", r.box(u - w / 2, 0, u + w / 2, 4.18 if w > 2 else 2.32))
        for x in (7.4, 13.1):
            window_in(r, 14.58 - x, 1.5, 1.27, 3.12)
        r.fill(RED, r.oval(10.6, 2.2, 0.3, 0.3))                                  # the bell, and a slate of the week's calls
        r.fill("#2a2c30", r.box(9.8, 2.8, 11.4, 3.7))
        for k in range(5):
            r.fill("#d8e4d8", r.box(9.95, 2.9 + 0.15 * k, 10.7 + 0.1 * (k % 3), 2.94 + 0.15 * k), 0.8)
    p["in front"] = hall("hall front", 29.16, front_in)

    def west_in(r):                                                               # u = 10.58 - z seen from within
        for z in SIDE_Z:
            window_in(r, 10.58 + z, 1.5, 2.3, 3.37)
    p["in west"] = hall("hall west", 21.16, west_in, 24)

    def watch_in(r):                                                              # the watch office's east wall, u = z + 10.58
        for z in SIDE_Z:
            window_in(r, 10.58 + z, 1.5, 1.37, 3.37)
        r.fill(oc.OAK, r.box(2.0, 0.8, 3.0, 0.9))                                 # the ring with the chili on it
        r.fill("#54585c", r.box(2.2, 0.9, 2.8, 1.25))
        r.fill("#e8e4d4", r.box(10.9, 1.8, 12.3, 2.9))                            # the district map
        for k in range(5):
            r.fill("#6a8a5a", r.box(11.0 + 0.25 * k, 1.9 + 0.1 * (k % 3), 11.18 + 0.25 * k, 2.6), 0.6)
        r.fill(RED, r.oval(11.6, 2.4, 0.07, 0.07))
        r.fill(oc.OAK, r.box(15.3, 0.74, 17.1, 0.84) + r.box(15.4, 0, 15.5, 0.74) + r.box(16.9, 0, 17.0, 0.74))   # the card table
        for k in range(5):
            r.fill("#f0ece0", r.box(15.55 + 0.3 * k, 0.86, 15.7 + 0.3 * k, 1.06))
    p["in east"] = hall("watch office", 21.16, watch_in, 30)

    def partition(name, doors):                                                   # u as seen: each side its own picture
        def draw(r):
            for u in doors:
                r.fill("#8e3a2f", r.box(u - 1.34, 0, u + 1.34, 2.74))
            reel(r, 10.6, 2.3)
            for k in range(4):                                                    # helmets on their pegs
                r.fill(RED if k % 2 else "#e0b030", r.oval(18.2 + 0.55 * k, 2.1, 0.22, 0.17) * r.box(17.8, 2.1, 20.6, 2.4))
        return hall(name, 21.16, draw, 24)
    p["part west"] = partition("partition, hall side", (5.08, 13.08))             # u = z + 10.58
    p["part east"] = partition("partition, office side", (8.08, 16.08))           # u = 10.58 - z
    p["lockers"] = r = ot.block(s, "turnout lockers", 13.2, 2.04, 52)
    r.fill("#4c5459")
    for k in range(11):
        u = 1.2 * k
        r.fill("#22272b", r.box(u + 0.08, 0.1, u + 1.12, 1.94))
        if k % 4 != 3:
            r.fill("#c8a468", r.poly([(u + 0.28, 1.5), (u + 0.92, 1.5), (u + 1.02, 0.55), (u + 0.18, 0.55)]))
            r.fill("#e8e040", r.box(u + 0.2, 0.75, u + 1.0, 0.82) + r.box(u + 0.26, 1.2, u + 0.94, 1.26), 0.9)
        r.fill(("#e0b030", RED, "#1c1c1e")[k % 3], r.oval(u + 0.6, 1.7, 0.26, 0.2) * r.box(u, 1.66, u + 1.2, 2.0))
        r.fill("#1c1a18", r.box(u + 0.28, 0.1, u + 0.56, 0.38) + r.box(u + 0.64, 0.1, u + 0.92, 0.38))
    p["locker side"] = oc.small(s, "locker steel", "#4c5459", 0.2)
    p["floor"] = r = ot.block(s, "apparatus floor", 29.16, 21.16, 24)             # v = 10.58 - z
    r.fill("#7a7871")
    r.mottle(2.0, 2.0, 0.18)
    r.mottle(0.15, 0.15, 0.08)
    for bx in (-6.8, 1.4):
        u = bx + 14.58
        for d in (-1.85, 1.85):
            r.fill("#d4a42c", r.box(u + d - 0.07, 2.18, u + d + 0.07, 18.58), 0.9)
        r.shade(r.oval(u + 0.2, 7.0, 0.7, 1.1, 0.7), "#14110c", 0.5)
        for d in (-1.0, 1.0):
            r.shade(r.line(u + d, 3.0, u + d, 21.0, 0.34, 0.2), "#1c1a16", 0.25)
    r.fill("#24262a", r.oval(6.0 + 14.58, 10.58 - 1.0, 0.65, 0.65))              # the mat under the pole
    r.fill("#6a5a48", r.box(20.3, 0, 29.16, 21.16), 0.35)                         # linoleum in the watch office
    p["ceiling"] = r = ot.block(s, "plank ceiling", 29.16, 21.16, 14)
    r.fill("#d8d2c0")
    r.mottle(1.5, 1.5, 0.1)
    for k in range(8):
        r.shade(r.box(3.6 * k, 0, 3.6 * k + 0.3, 21.16), "#5a5448", 0.4)
    r.fill("#24262a", r.oval(6.0 + 14.58, 10.58 + 1.0, 0.7, 0.7))                # the hole the pole drops through
    p["lamp"] = r = ot.block(s, "hanging lamp", 0.8, 0.8, 40)
    r.fill("#2a2c30")
    r.fill("#fff1cc", r.oval(0.4, 0.4, 0.34, 0.34))
    op.glows(r, 0.1, 0.1, 0.7, 0.7)
    return p


def pyramid(t, r, cx, cz, half, y0, y1, tip):
    lo = [(cx - half, y0, cz + half), (cx + half, y0, cz + half), (cx + half, y0, cz - half), (cx - half, y0, cz - half)]
    hi = [(cx - tip, y1, cz + tip), (cx + tip, y1, cz + tip), (cx + tip, y1, cz - tip), (cx - tip, y1, cz - tip)]
    for i in range(4):
        j = (i + 1) % 4
        sh.shape(t, r, [lo[i], lo[j], hi[j], hi[i]], [(0, 0), (r.mw, 0), (r.mw * 0.52, r.mh), (r.mw * 0.48, r.mh)])


def tower(t, p, far):
    a, b, c, d = TX - 2.3, TX + 2.3, TZ - 2.3, TZ + 2.3
    for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo, hi, ROOF, 17.6, at, p["tower"], whole=True, ground=False)
    if not far:
        for x in (-2.15, 2.15):
            for z in (-2.15, 2.15):
                sides = ("E" if x > 0 else "W") + ("S" if z > 0 else "N")
                t.box((TX + x, (ROOF + 17.6) / 2, TZ + z), (0.5, 17.6 - ROOF, 0.5), p["pier"], sides=sides)
    t.box((TX, 17.55, TZ), (5.16, 0.36, 5.16), p["lime"], sides="SNEW" if far else "SNEWUD")
    pyramid(t, p["slate"], TX, TZ, 2.55, 17.73, 19.35, 0.1)
    if not far:
        pyramid(t, p["brass"], TX, TZ, 0.16, 19.25, 19.65, 0.0)


def outside(t, p, far):
    for way, at, half, r, holes in (("south", S, 15.0, p["front"], FRONT), ("north", N, 15.0, p["back"], BACK),
                                    ("east", E, 11.0, p["side east"], []), ("west", W, 11.0, p["side west"], [])):
        if far or not holes:
            t.face(way, -half, half, 0, PAR, at, r, whole=True)
        else:
            t.wall(way, at, -half, half, FL, PAR, r, holes, Y0=0.0)
            t.face(way, -half, half, 0.0, FL, at, p["under"], whole=True)
        t.face(way, -half, half, -0.45, 0.0, at, p["plinth"], whole=True, ground=False)
    tower(t, p, far)
    t.box((-2.7, PAR + 0.62, S - 0.22), (13.6, 1.24, 0.44), p["crest"], sides="SN" if far else "SNEW")
    if far:
        t.flat_up(W, E, N, S, ROOF + 0.37, p["roof"], whole=True)
        oc.ring(t, p["lime"], W, E, N, S, ROOF - 0.09, ROOF + 0.21, 0.25, under=None, top=False)
        t.flat_up(-9.75, 4.35, S - 0.46, S + 0.1, PAR + 1.41, p["lime"], whole=True)
        return
    t.box((-2.7, PAR + 1.32, S - 0.18), (14.1, 0.18, 0.56), p["lime"], sides="SNEWUD")
    for y, h, out in ((F2, 0.26, 0.15), (ROOF + 0.06, 0.3, 0.25)):
        oc.ring(t, p["lime"], W, E, N, S, y - h / 2, y + h / 2, out, under=p["under"])
    t.flat_up(W + T, E - T, N + T, S - T, ROOF + 0.37, p["roof"], whole=True)
    a, b, c, d = W + T, E - T, N + T, S - T
    for way, at, lo, hi in (("south", c, a, b), ("north", d, a, b), ("east", a, c, d), ("west", b, c, d)):
        t.face(way, lo, hi, ROOF + 0.37, PAR, at, p["under"], whole=True, ground=False)
    for u0, u1, v0, v1 in ((W - 0.09, E + 0.09, N - 0.09, c), (W - 0.09, E + 0.09, d, S + 0.09), (W - 0.09, a, c, d), (b, E + 0.09, c, d)):
        t.flat_up(u0, u1, v0, v1, PAR + 0.16, p["lime"], whole=True)
    for way, at, half in (("south", S + 0.09, E + 0.09), ("north", N - 0.09, E + 0.09), ("east", E + 0.09, S + 0.09), ("west", W - 0.09, S + 0.09)):
        t.face(way, -half, half, PAR, PAR + 0.16, at, p["lime"], whole=True, ground=False)
    # the apron, the bays' dressing and the reveals
    sh.shape(t, p["apron"], [(-11.0, 0.01, S + 1.2), (5.6, 0.01, S + 1.2), (5.6, FL, S), (-11.0, FL, S)], [(0, 0), (16.6, 0), (16.6, 1.2), (0, 1.2)])
    for x, _, _, _ in BAYS:
        t.box((x, 4.32, S + 0.06), (4.96, 0.28, 0.18), p["lime"], sides="SEWUD")
        for d in (-2.28, 2.28):
            t.box((x + d, 0.65, S + 0.08), (0.2, 1.15, 0.22), p["stripe"], sides="SEWU")
        for d in (-2.65, 2.65):
            t.box((x + d, 3.55, S + 0.14), (0.22, 0.28, 0.22), p["beacon"], sides="SEWUD")
    for at_out, at_in, holes in ((S, S - T, FRONT), (N, N + T, BACK)):
        a, b = sorted((at_out, at_in))
        for mid, w, _, head in holes:
            cv.reveals(t, p["under"], "x", a, b, mid, w, FL, head - FL)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    t.flat_up(a, b, c, d, FL + 0.03, p["floor"], whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FL, CEIL, p["in front"], FRONT, Y0=FL)
    t.wall("south", c, a, b, FL, CEIL, p["in back"], BACK, Y0=FL)
    t.face("east", c, d, FL, CEIL, a, p["in west"], whole=True)
    t.face("west", c, d, FL, CEIL, b, p["in east"], whole=True)
    doors = [(2.5, 2.4, FL, FL + 2.6), (-5.5, 2.4, FL, FL + 2.6)]
    for way, at in (("west", 5.08), ("east", 5.32)):
        t.wall(way, at, c, d, FL, CEIL, p["part " + way], sorted(doors), Y0=FL)
    for z, w, _, _ in doors:
        cv.reveals(t, p["under"], "z", 5.08, 5.32, z, w, FL, 2.6)
    t.box((a + 0.42, FL + 1.02, 0.0), (0.66, 2.04, 13.2), p["locker side"], sides="SNEU", per={"E": p["lockers"]})
    yd.beam(t, p["brass"], (6.0, FL, 1.0), (6.0, CEIL, 1.0), 0.11)
    for x, _, _, _ in BAYS:                                                       # the doors, rolled back overhead
        t.flat_up(x - 2.1, x + 2.1, S - 4.5, S - 0.7, 4.33, p["bay door"], down=True, whole=True)
        t.face("north", x - 2.1, x + 2.1, 4.33, 4.43, S - 4.5, p["bay door"], whole=True, ground=False)
    for x in (-10.8, -2.7, 9.9):
        for z in (-5.0, 3.0):
            t.flat_up(x - 0.4, x + 0.4, z - 0.4, z + 0.4, CEIL - 0.03, p["lamp"], down=True, whole=True)
    # someone coming out the watch office leaves its doors open
    t.box((11.04, FL + 1.18, S - T - 0.62), (0.06, 2.34, 1.18), p["door"], sides="EW")
    t.box((11.12, FL + 1.16, N + T + 0.66), (0.06, 2.3, 1.3), p["door"], sides="EW")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "kit_fire_house", {"": {"seed": 1912}}, paint, model,
         "The campus fire house, painted: limestone ground floor with two arched engine bays, brick upper floor, a crest "
         "with a blank tablet, the hose tower, the apparatus hall with lockers and pole, the watch office.")
