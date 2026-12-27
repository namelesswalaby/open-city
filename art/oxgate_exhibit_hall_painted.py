"""Oxgate's fairgrounds exhibit hall, painted: the 1950s bowstring steel hall, its ribs, rust and fair tables as pictures.

Run with:  python3 art/build.py oxgate_exhibit_hall_painted
Today's shape and solid (art/oxgate_exhibit_hall.py). Fair week is half set up: pie and jam entries on the tables, rosettes
already on a few, quilts hung along the walls, and somebody's coat and coffee left on a table by the front door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_exhibit_hall import ARCH_H, E, FY, KNEE_Y, N, N_SEG, S, T, W, arch_pt

THICK, SPLIT, DW, DH = 0.34, 4.55, 5.6, 4.4
STEEL, BLUE, BLOCK = "#b9c0c4", "#2b5478", "#c6c1b3"
QUILTS = (("#9e3832", "#e8dfc8"), ("#36648b", "#d8b45c"), ("#4f7a52", "#efe6d2"), ("#7a4a6a", "#e8d8b8"))


def outer(x, y, n):
    """An arch point pushed out by the roof's thickness; n: segments."""
    ang = math.acos(max(-1.0, min(1.0, -x / 15.0)))
    nx, ny = -math.cos(ang) / 15.0, math.sin(ang) / ARCH_H
    k = THICK / math.hypot(nx, ny)
    return (x + nx * k, y + ny * k)


def arc(n):
    pts = [arch_pt(i * N_SEG / n) for i in range(n + 1)]
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return pts, run


def upper(n):
    """The arched part of an end wall: its outline from left to right."""
    xc = 15.0 * math.cos(math.asin((SPLIT - KNEE_Y) / ARCH_H))
    return [(-xc, SPLIT)] + [p for p in arc(n)[0] if p[1] > SPLIT + 0.05] + [(xc, SPLIT)]


def end_picture(r, front):
    """One end of the hall from outside, 30 x 11.7 m, x from the left as seen."""
    r.fill(STEEL)
    for k in range(61):
        r.shade(r.box(0.5 * k, SPLIT, 0.5 * k + 0.1, r.mh), "#5c666e", 0.35)
        r.light(r.box(0.5 * k + 0.12, SPLIT, 0.5 * k + 0.2, r.mh), "#ffffff", 0.25)
    r.mottle(4.0, 2.5, 0.08)
    for _ in range(26):
        r.drip(float(r.rng.uniform(1, 29)), float(r.rng.uniform(7.0, 10.8)), float(r.rng.uniform(0.6, 2.6)), float(r.rng.uniform(0.12, 0.4)), "#8a5a34", 0.4)
    low = r.box(0, 0, 30, SPLIT)
    r.fill(BLOCK, low)
    r.blocks(BLOCK, 0.8, 0.4, 0.025, "#8f8a7c", vary=0.04) if False else None
    for j in range(12):
        r.shade(r.box(0, 0.4 * j, 30, 0.4 * j + 0.03) * low, "#6a6456", 0.4)
        for k in range(38):
            x = 0.8 * k + (0.4 if j % 2 else 0.0)
            r.shade(r.box(x, 0.4 * j, x + 0.03, 0.4 * j + 0.4) * low, "#6a6456", 0.35)
    cv.band(r, SPLIT - 0.12, SPLIT + 0.14, BLUE)
    for x in (5.5, 24.5):                                                        # the two big steel windows
        r.fill(BLUE, r.box(x - 2.25, 1.05, x + 2.25, 3.35))
        ot.glazing(r, x - 2.1, 1.2, x + 2.1, 3.2, 5, "#59636a", lit=True)
        r.fill("#59636a", r.box(x - 2.1, 2.17, x + 2.1, 2.23))
        r.fill("#d8d3c4", r.box(x - 2.35, 0.9, x + 2.35, 1.07))
        r.drip(x - 2.1, 0.9, 0.7, 0.3, "#5a5044", 0.35)
        r.drip(x + 2.0, 0.9, 0.8, 0.3, "#5a5044", 0.35)
    r.fill(BLUE, r.box(9.4, 7.9, 20.6, 9.75))                                    # the transom band over the sign
    ot.glazing(r, 9.55, 8.05, 20.45, 9.6, 9, "#3a4650", lit=True)
    if front:                                                                    # two poster boards by the door
        for x, c in ((1.6, "#c9853a"), (28.4, "#3f6f8c")):
            r.fill("#5a4632", r.box(x - 0.75, 1.0, x + 0.75, 3.0))
            r.fill("#ece4cc", r.box(x - 0.65, 1.1, x + 0.65, 2.9))
            r.fill(c, r.box(x - 0.5, 1.75, x + 0.5, 2.55))
            r.fill("#e8c34c", r.oval(x, 2.2, 0.28, 0.28))
            for k in range(3):
                r.fill("#6a6258", r.box(x - 0.45, 1.25 + 0.14 * k, x + 0.45 - 0.2 * (k % 2), 1.31 + 0.14 * k))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.1)) * (0.4 + 0.6 * r.noise(1.2, 0.5)), "#6a5236", 0.45)
    r.fill("#23201c", r.box(12.2, 0, 17.8, 4.48))                                # the doorway and slid doors, for far off
    for x in (9.35, 17.85):
        r.fill("#414b55", r.box(x, 0, x + 2.8, 4.45))


def quilt(r, x, y, a, b):
    r.shade(r.box(x + 0.12, y - 0.12, x + 1.62, y + 1.6), "#3a2c22", 0.35)
    r.fill(a, r.box(x, y, x + 1.5, y + 1.7))
    r.fill(b, r.box(x + 0.14, y + 0.14, x + 1.36, y + 1.56))
    for i in range(3):
        for j in range(3):
            cx, cy = x + 0.35 + 0.4 * i, y + 0.42 + 0.43 * j
            r.fill(a, r.poly([(cx - 0.18, cy), (cx, cy + 0.19), (cx + 0.18, cy), (cx, cy - 0.19)]))
    r.fill("#8a6a40", r.box(x - 0.08, y + 1.7, x + 1.58, y + 1.78))


def paint(s, st):
    p = {}
    _, run = arc(N_SEG)
    total = run[-1]
    p["roof"] = r = ot.block(s, "roof", 50.0, total, 18)
    r.fill(STEEL)
    for k in range(100):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.13, total), "#5c666e", 0.3)
        r.light(r.box(0.5 * k + 0.16, 0, 0.5 * k + 0.26, total), "#ffffff", 0.25)
    r.mottle(9.0, 6.0, 0.12)
    for _ in range(14):                                                          # sheets replaced over the years
        x, y = 0.5 * int(r.rng.integers(96)), float(r.rng.uniform(2, total - 8))
        r.fill(("#cdd3d6", "#9aa2a6", "#a89484")[int(r.rng.integers(3))], r.box(x, y, x + 1.5, y + float(r.rng.uniform(2.5, 6))), 0.8)
    for y in range(4, int(total), 5):
        r.shade(r.box(0, y, 50, y + 0.1), "#5a5248", 0.35)
    for _ in range(70):                                                          # rust running down both sides from the crown
        x, side = float(r.rng.uniform(0, 49.5)), 1 if r.rng.random() < 0.5 else -1
        y0 = total / 2 + side * float(r.rng.uniform(0, total / 2 - 3))
        L, w = float(r.rng.uniform(1.5, 5.0)), float(r.rng.uniform(0.15, 0.45))
        r.fill("#8a5530", r.poly([(x, y0), (x + w, y0), (x + w * 0.6, y0 + side * L), (x + w * 0.4, y0 + side * L)]), 0.35)
    for z in (5.0, 15.0, 25.0, 35.0, 45.0):                                       # the ribs
        r.shade(r.box(z + 0.22, 0, z + 0.6, total), "#2c343c", 0.4)
        r.fill("#7f888f", r.box(z - 0.22, 0, z + 0.22, total))
        r.light(r.box(z - 0.22, 0, z - 0.1, total), "#ffffff", 0.45)
    r.shade((1 - op.ramp(r.Y, 0, 3.0)) + op.ramp(r.Y, total - 3.0, total), "#6a5a44", 0.35)
    p["front"] = r = ot.block(s, "front end", 30.0, 11.8, 32)
    end_picture(r, True)
    p["back"] = r = ot.block(s, "back end", 30.0, 11.8, 24)
    end_picture(r, False)
    p["side"] = r = ot.strip(s, "knee wall", 10.0, 3.2)
    r.fill(BLOCK)
    for j in range(8):
        r.shade(r.box(0, 0.4 * j, 10, 0.4 * j + 0.03), "#6a6456", 0.4)
        for k in range(12):
            x = 0.8 * k + (0.4 if j % 2 else 0.1)
            r.shade(r.box(x, 0.4 * j, x + 0.03, 0.4 * j + 0.4), "#6a6456", 0.35)
    r.mottle(1.6, 1.0, 0.08)
    r.fill(BLUE, r.box(0, 2.55, 10, 2.85))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * (0.4 + 0.6 * r.noise(1.0, 0.4)), "#6a5236", 0.45)
    r.shade(r.box(0, 2.95, 10, 3.2), "#2e2820", 0.45)
    r.drip(2.3, 3.0, 1.8, 0.25, "#8a5530", 0.35)
    r.drip(7.6, 3.0, 2.4, 0.3, "#8a5530", 0.3)
    p["trim"] = r = ot.strip(s, "roof edge", 4.0, 0.4, 40)
    r.fill("#8d959c")
    r.mottle(0.5, 0.2, 0.12)
    r.light(r.box(0, 0.3, 4, 0.4), alpha=0.4)
    p["blue"] = ot.flat(s, "blue", BLUE, 0.12)
    p["door"] = r = ot.block(s, "slid door", 2.8, 4.4, 40)
    r.fill("#414b55")
    r.mottle(1.0, 1.4, 0.1)
    for k in range(9):
        r.shade(r.box(0.32 * k, 0.1, 0.32 * k + 0.06, 4.3), "#1c242c", 0.5)
    for y in (0.1, 2.1, 4.15):
        r.fill("#59646e", r.box(0, y, 2.8, y + 0.16))
    r.fill("#59646e", r.line(0.1, 0.2, 2.7, 2.1, 0.14))
    r.shade(1 - op.ramp(r.Y, 0, 0.9), "#6a5236", 0.5)
    r.drip(1.9, 4.15, 1.4, 0.2, "#8a5530", 0.45)
    p["sign"] = r = ot.block(s, "sign", 14.4, 2.0, 40)
    r.fill(BLUE)
    r.fill("#f1ecdd", r.box(0.45, 0.2, 13.95, 1.8))
    r.raised(0.45, 0.2, 13.95, 1.8, 0.08, sunk=True)
    r.mottle(2.0, 0.6, 0.06)
    for x in (1.1, 13.3):                                                        # a star at each end, no words
        pts = [(x + (0.45 if i % 2 == 0 else 0.18) * math.sin(i * math.pi / 5), 1.0 + (0.45 if i % 2 == 0 else 0.18) * math.cos(i * math.pi / 5)) for i in range(10)]
        r.fill("#9e3832", r.poly(pts))
    r.drip(5.0, 0.22, 0.2, 0.2, "#8a5530", 0.5)
    p["vent"] = r = ot.strip(s, "vent", 3.0, 1.0, 40)
    r.fill("#a9b2b8")
    for k in range(24):
        r.shade(r.box(0.125 * k, 0.1, 0.125 * k + 0.05, 0.75), "#222a30", 0.6)
    r.fill(BLUE, r.box(0, 0.78, 3, 1.0))

    # inside
    p["vault"] = r = ot.block(s, "vault", 50.0, total, 10)
    r.fill("#8f969a")
    for k in range(100):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.16, total), "#454e56", 0.3)
    r.mottle(8.0, 5.0, 0.1)
    for z in range(0, 51, 5):                                                     # steel bows and their purlins
        r.fill("#4f5a62", r.box(z - 0.18, 0, z + 0.18, total))
    for y in (total * 0.2, total * 0.38, total * 0.62, total * 0.8):
        r.fill("#5c666e", r.box(0, y, 50, y + 0.2))
    for z in range(5, 50, 10):
        for y in (total * 0.33, total * 0.67):
            r.light(r.oval(z, y, 3.0, 2.6, 2.0), "#fff0c0", 0.35)
            r.fill("#fff6d4", r.oval(z, y, 0.5, 0.5))
    r.shade(1 - op.ramp(r.Y, 0, 4.0), "#4a4238", 0.3)
    r.shade(op.ramp(r.Y, total - 4.0, total), "#4a4238", 0.3)
    p["end in"] = r = ot.block(s, "end inside", 30.0, 11.5, 24)
    r.fill("#9aa1a5")
    for k in range(61):
        r.shade(r.box(0.5 * k, SPLIT, 0.5 * k + 0.14, r.mh), "#454e56", 0.3)
    r.fill("#cfc9ba", r.box(0, 0, 30, SPLIT))
    for j in range(12):
        r.shade(r.box(0, 0.4 * j, 30, 0.4 * j + 0.03), "#6a6456", 0.35)
    r.mottle(3.0, 2.0, 0.07)
    r.fill("#4f5a62", r.box(0, SPLIT - 0.1, 30, SPLIT + 0.2))
    for x in (5.5, 24.5):
        ot.glazing(r, x - 2.1, 1.2, x + 2.1, 3.2, 5, "#59636a", lit=False, day=True)
    ot.glazing(r, 9.55, 8.05, 20.45, 9.6, 9, "#3a4650", lit=False, day=True)
    for k in range(30):                                                          # bunting
        x = 4.0 + 0.75 * k
        y = 6.6 - 0.5 * math.sin(math.pi * (k % 10) / 10)
        r.fill(("#9e3832", "#e8dfc8", "#36648b")[k % 3], r.poly([(x, y), (x + 0.6, y), (x + 0.3, y - 0.55)]))
    p["wall in"] = r = ot.strip(s, "wall inside", 12.0, 3.2)
    r.fill("#cfc9ba")
    for j in range(8):
        r.shade(r.box(0, 0.4 * j, 12, 0.4 * j + 0.03), "#6a6456", 0.35)
    r.mottle(2.0, 1.0, 0.07)
    for k, (a, b) in enumerate(QUILTS):
        quilt(r, 0.6 + 3.0 * k, 0.85, a, b)
        r.fill("#f2ecd8", r.box(1.1 + 3.0 * k, 0.55, 1.6 + 3.0 * k, 0.75))
    r.fill("#c42f2a", r.oval(2.45, 2.2, 0.16, 0.16))
    r.shade(r.box(0, 2.95, 12, 3.2), "#2e2820", 0.4)
    p["floor"] = r = ot.block(s, "floor", 29.3, 49.3, 12)
    r.fill("#a9a59c")
    r.mottle(5.0, 5.0, 0.1)
    for k in range(1, 6):
        r.shade(r.box(0, 8.2 * k, 30, 8.2 * k + 0.1), "#5a564e", 0.45)
    r.shade(r.box(14.6, 0, 14.75, 50), "#5a564e", 0.45)
    r.shade(r.box(12.4, 0, 17.2, 50, 1.2) * r.noise(0.8, 2.0), "#6a5a44", 0.4)      # the walked way through
    for _ in range(260):
        x, y = float(r.rng.uniform(1, 28)), float(r.rng.uniform(1, 48))
        r.fill("#c9a85c", r.line(x, y, x + float(r.rng.uniform(-0.3, 0.3)), y + float(r.rng.uniform(-0.3, 0.3)), 0.05), 0.7)
    p["tops"] = []
    for n in range(3):
        cloth = ("#ebe5d8", "#36648b", "#9e3832")[n]
        r = ot.block(s, "table %d" % n, 1.12, 4.68, 40)
        r.fill("#efe9da")
        r.fill(cloth, r.box(0, 0, 0.1, 4.7) + r.box(1.02, 0, 1.12, 4.7))
        r.mottle(0.6, 0.9, 0.07)
        for k in range(9):
            y = 0.3 + 0.5 * k + float(r.rng.uniform(-0.08, 0.08))
            x = 0.56 + float(r.rng.uniform(-0.22, 0.22))
            kind = int((k + n * 2) % 5)
            r.shade(r.oval(x + 0.07, y - 0.07, 0.2, 0.2), "#4a3a2a", 0.4)
            if kind == 0:                                                        # a pie
                r.fill("#b8813a", r.oval(x, y, 0.2, 0.2))
                r.fill("#dca858", r.oval(x, y, 0.13, 0.13))
            elif kind == 1:                                                      # jars of jam
                for i in range(3):
                    r.fill(("#8f2438", "#c0661e", "#5a2a58")[i], r.oval(x - 0.24 + 0.22 * i, y, 0.09, 0.09))
                    r.fill("#d8d2c0", r.oval(x - 0.24 + 0.22 * i, y, 0.045, 0.045))
            elif kind == 2:                                                      # squash
                r.fill("#d9902c", r.oval(x, y, 0.24, 0.17))
                r.fill("#4f6a30", r.box(x + 0.2, y - 0.03, x + 0.3, y + 0.03))
            elif kind == 3:                                                      # entry cards
                r.fill("#fbf6e4", r.box(x - 0.2, y - 0.12, x + 0.1, y + 0.08))
                r.fill("#2f56a0" if n else "#c42f2a", r.oval(x + 0.18, y, 0.09, 0.09))
            elif n == 0:                                                         # a coat and a coffee
                r.fill("#5a4a3c", r.poly([(x - 0.35, y - 0.3), (x + 0.3, y - 0.2), (x + 0.2, y + 0.3), (x - 0.3, y + 0.22)]))
                r.fill("#f4f0e4", r.oval(x + 0.36, y + 0.3, 0.07, 0.07))
                r.fill("#4a2a18", r.oval(x + 0.36, y + 0.3, 0.045, 0.045))
        p["tops"].append(r)
    p["cloths"] = []
    for n, c in enumerate(("#ebe5d8", "#36648b", "#9e3832")):
        r = ot.strip(s, "cloth %d" % n, 4.6, 0.8, 24)
        r.fill(c)
        for k in range(16):
            r.shade(r.box(0.29 * k, 0, 0.29 * k + 0.1, 0.7, 0.05), "#2a1c18", 0.28)
        r.shade(r.box(0, 0, 4.6, 0.12), "#2a1c18", 0.4)
        p["cloths"].append(r)
    return p


def end(t, p, z, way, far, holes=()):
    """An end wall looking `way` ('south' or 'north'), its picture laid from the left as seen."""
    south = way == "south"
    r = p
    at = lambda x, y: ((x - W) if south else (E - x), y)
    for x0, x1, y0, y1 in __import__("oc_game").wall_pieces(W, E, 0.0, SPLIT, holes):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)] if south else [(x1, y0), (x0, y0), (x0, y1), (x1, y1)]
        sh.shape(t, r, [(x, y, z) for x, y in q], [at(x, y) for x, y in q])
    top = upper(6 if far else N_SEG)
    for (ax, ay), (bx, by) in zip(top, top[1:]):
        q = [(ax, SPLIT), (bx, SPLIT), (bx, by), (ax, ay)]
        if abs(ay - SPLIT) < 0.01:
            q = [(ax, SPLIT), (bx, SPLIT), (bx, by)]
        elif abs(by - SPLIT) < 0.01:
            q = [(ax, SPLIT), (bx, SPLIT), (ax, ay)]
        if not south:
            q = [(bx, SPLIT), (ax, SPLIT)] + ([(ax, ay), (bx, by)] if len(q) == 4 else [(bx, by) if abs(ay - SPLIT) < 0.01 else (ax, ay)])
        sh.shape(t, r, [(x, y, z) for x, y in q], [at(x, y) for x, y in q])


def model(t, p, st, far):
    n = 6 if far else N_SEG
    pts, run = arc(n)
    full = arc(N_SEG)[1][-1]
    k = full / run[-1]
    hole = [(0.0, DW, 0.0, FY + DH)]
    for i in range(n):                                                           # the roof and its edge at both ends
        a, b = pts[i], pts[i + 1]
        ao, bo = outer(*a, n), outer(*b, n)
        v0, v1 = run[i] * k, run[i + 1] * k
        sh.shape(t, p["roof"], [(ao[0], ao[1], N), (ao[0], ao[1], S), (bo[0], bo[1], S), (bo[0], bo[1], N)],
                 [(0, v0), (50, v0), (50, v1), (0, v1)])
        if not far:
            sh.shape(t, p["trim"], [(a[0], a[1], S), (b[0], b[1], S), (bo[0], bo[1], S), (ao[0], ao[1], S)], [(0, 0), (3, 0), (3, 0.4), (0, 0.4)])
            sh.shape(t, p["trim"], [(b[0], b[1], N), (a[0], a[1], N), (ao[0], ao[1], N), (bo[0], bo[1], N)], [(0, 0), (3, 0), (3, 0.4), (0, 0.4)])
    end(t, p["front"], S, "south", far, () if far else hole)
    end(t, p["back"], N, "north", far, () if far else hole)
    for way, x in (("east", E), ("west", W)):
        t.face(way, N, S, 0.0, KNEE_Y, x, p["side"], light=None)
    t.box((0.0, 6.2, S + 0.2), (14.4, 2.0, 0.18), p["sign"], sides="S" if far else "SEWUD", per={q: p["blue"] for q in "EWUD"})
    if far:
        return
    for z, out in ((S, 1), (N, -1)):
        for sgn in (-1, 1):
            t.box((sgn * (DW / 2 + 1.45), FY + DH / 2, z + out * 0.12), (2.8, DH, 0.14), p["door"], sides=("S" if out > 0 else "N") + "EWU")
        t.box((0.0, FY + DH + 0.18, z + out * 0.16), (11.8, 0.24, 0.24), p["blue"], sides=("S" if out > 0 else "N") + "EWUD")
        a, b = sorted((z, z - out * T))                                          # the door's sides and sill
        t.face("east", a, b, 0.0, FY + DH, -DW / 2, p["side"], A0=a, A1=b)
        t.face("west", a, b, 0.0, FY + DH, DW / 2, p["side"], A0=a, A1=b)
        t.flat_up(-DW / 2, DW / 2, a, b, FY + DH, p["trim"], down=True, whole=True)
        t.flat_up(-DW / 2, DW / 2, a, b, FY + 0.03, p["trim"], whole=True)
    for z in (-16.0, -8.0, 0.0, 8.0, 16.0):                                       # the turbine vents
        sh.round_wall(t, p["vent"], 0.0, z, 0.6, 11.65, 12.45, 6)
        sh.cap(t, p["blue"], 0.0, z, 0.66, 12.45, 6, 0.25)

    t.inside()
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        v0, v1 = run[i], run[i + 1]
        z0, z1 = N + T, S - T
        sh.shape(t, p["vault"], [(a[0], a[1], z1), (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1)],
                 [(0, v0), (50, v0), (50, v1), (0, v1)])
    end(t, p["end in"], S - T, "north", False, hole)
    end(t, p["end in"], N + T, "south", False, hole)
    for way, x in (("west", E - T), ("east", W + T)):
        t.face(way, N + T, S - T, 0.0, KNEE_Y, x, p["wall in"])
    for x0, x1 in ((W + T, W), (E, E - T)):
        t.flat_up(min(x0, x1), max(x0, x1), N + T, S - T, KNEE_Y, p["trim"], whole=True)
    t.flat_up(W + T, E - T, N + T, S - T, FY + 0.04, p["floor"], whole=True)
    for i, x in enumerate((-9.2, -4.6, 4.6, 9.2)):
        for j in range(6):
            z, c = -17.5 + j * 7.0, (i + j) % 3
            t.box((x, FY + 0.43, z), (1.1, 0.84, 4.64), p["cloths"][c], sides="SNEWU", per={"U": p["tops"][c]})


ot.build(__file__, "oxgate_exhibit_hall", {"": {"seed": 637}}, paint, model,
         "Oxgate's fairgrounds exhibit hall, painted: corrugated bowstring roof with five turbine vents, doors slid open at both "
         "ends, blank starred sign, and fair tables, quilts and bunting inside.")
