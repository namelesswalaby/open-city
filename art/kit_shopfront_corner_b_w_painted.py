"""Main Street's shop front kit, painted: `kit_shopfront_corner_b_w`, the corner with the eight-sided tower (15 m wide,
three tall storeys, rail 14.55 m, copper cap 16.45 m), its side street on its left.

1924: a pale stone ground floor, red brick over it between flat stone columns, and a stone tower on the cut corner with
the way in beneath it. Its flaw: a storm put the chimney through the edge of the roof, and the hole was made good with
the bricks the yard had that week, which were the wrong ones.

The shape is made with its side street on the right, as the other corners are, and turned over when it is built.
Run with:  python3 art/build.py kit_shopfront_corner_b_w_painted
Writes kit_shopfront_corner_b_w_painted, the same with see-through shop windows (..._painted_glass), their _far, records,
the image (1024), its guide and layout, and pictures. Brushes and shared shape: art/lib/oc_painter_main.py. To repaint it
by hand: art/hand/README.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import FL, INK, flip, mix, ramp

BASE = "kit_shopfront_corner_b_w"
WALL = "#a85f4a"
STONE, PALE, SHADE = "#d5cdb9", "#ebe5d3", "#6f6656"
TRIM, LIT, DARK = "#2f4a45", "#93b3a6", "#111f1c"
COPPER = "#4f8a78"
DOOR = "#6a4526"
CX0, CZ0 = 3.70, 11.20                                       # where the cut corner begins on each street
MID, TOP = 5.10, 13.30
SHOPS = ((1.55, 2.85, 0.90, 4.05), (-2.35, 3.05, 0.90, 4.05))
SHOPE = ((8.50, 2.55, 0.90, 4.05), (4.10, 2.55, 0.90, 4.05), (-0.30, 2.55, 0.90, 4.05), (-5.35, 3.10, 0.90, 4.20))
BACK = ((-10.10, 1.65, 1.20, 3.85), (-13.00, 1.65, 1.20, 3.85))
LOBBY = (-5.75, 1.32)
UPX, UPZ = (2.25, 0.85, -1.65, -3.05, -5.75), (8.50, 4.10, -0.30, -4.55, -6.15, -10.10, -13.00)
UPS = ((6.10, 8.30), (9.80, 12.00))
PX, PZ = (3.35, -0.40, -4.35, -7.12), (10.80, 6.30, 1.90, -2.10, -8.35, -11.55, -14.55)
CX, CZ, R = 4.95, 12.45, 2.68                                # the tower: its middle and its reach
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "post": 0.09,
        "scene": {"shade": "#8a4a36", "wall": "#4a4035", "glow": "#a27a45", "cloth": "#41635c"}}


def blocks(r, w=0.92, h=0.42, gap=0.03):
    r.blocks(STONE, w, h, gap, "#8f8674", vary=0.035, tints=("#cbc2ac", "#e0d9c7", "#c6bda8"), chance=0.4, lip=0.035)
    r.mottle(1.2, 0.9, 0.07)


def ground(r, holes, side):
    """The stone ground floor from 0.08 to 5.10: deep joints, a grey foot, a flat arch over every window."""
    blocks(r, 0.96, 0.44, 0.045)
    r.at(0, 0.08)
    for x, w, y0, y1 in holes:
        a, b = x - w / 2, x + w / 2
        r.fill(PALE, r.box(a - 0.16, y0 - 0.02, b + 0.16, y1 + 0.02))
        r.raised(a - 0.16, y0 - 0.02, b + 0.16, y1 + 0.02, 0.03, a=0.5)
        r.fill(PALE, r.box(a - 0.16, y1, b + 0.16, y1 + 0.40))
        for k in range(-5, 6):
            c = x + (k + 0.5 * (1 if k < 0 else -1)) * w / 9
            if k:
                r.shade(r.line(c, y1, c + k * 0.035, y1 + 0.40, 0.025), SHADE, 0.6)
        r.light(r.box(a - 0.16, y1 + 0.37, b + 0.16, y1 + 0.42), "#ffffff", 0.4)
        r.shade(r.box(a - 0.05, y1 - 0.03, b + 0.05, y1 + 0.02), INK, 0.4)
        M.run_off(r, a - 0.1, b + 0.1, max(0.4, y0 - 0.18), n=6, long=(0.2, 0.5), a=(0.3, 0.55), colour="#7d7463")
    q = r.box(0, 0, r.mw, 0.58)
    r.fill("#8b8a84", q)
    r.shade(q * (r.noise(0.05, 0.05, 1) > 0.62), "#4f4e4a", 0.5)
    r.shade(q * ((r.X % 1.5) < 0.03), INK, 0.6)
    r.light(r.box(0, 0.53, r.mw, 0.59), "#ffffff", 0.45)
    r.shade(ramp(r.Y, 4.3, 5.1), SHADE, 0.4)
    r.shade(r.noise(1.0, 2.0, 3) ** 2, "#7d7463", 0.40)
    r.splash(0.5, a=0.45)


def upper(r, mids, wide, side):
    """The brick from 5.10 to 13.30, stone round its windows; on the side street, the part that was put back."""
    M.brick(r, chance=0.45, vary=0.05, high=0.105, long=0.34)
    r.mottle(1.9, 1.5, 0.08, warm=False)
    r.at(0, MID)
    r.shade(r.noise(1.0, 2.2, 3) ** 2, "#8a7468", 0.32)
    if side:                                                 # the wrong bricks: a bite out of the top, stepped down course by course
        c, row = CZ0 - 1.9, np.floor(r.Y / 0.21)
        half = 0.35 + 2.7 * ramp(r.Y, 8.6, 13.3) ** 0.8 + 0.17 * (row % 2) + 0.16 * np.sin(row * 2.3)
        x0, x1 = c - half, c + half + 0.3 * np.sin(row * 1.1)
        q = (r.X > x0) * (r.X < x1) * (r.Y > 8.6)
        v = r.Y / 0.13
        u = (r.X + 0.2 * (np.floor(v) % 2)) / 0.40
        r.fill("#7c868c", q)                                # (the wall's red goes over this: grey on it makes dark plum brick)
        r.fill("#99a2a4", q * ((np.floor(u) * 1.7 + np.floor(v) * 5.3) % 3 < 1), 0.85)
        r.shade(q * ((v % 1 < 0.14) | (u % 1 < 0.05)), "#fffaf0", 0.75)
        e = np.minimum(r.X - x0, x1 - r.X)
        r.shade(q * (e < 0.05), INK, 0.35)
        r.shade(q * r.noise(0.6, 1.4, 3) ** 2, "#8a7468", 0.35)
    for x, w in mids:
        for y0, y1 in UPS:
            a, b = x - w / 2, x + w / 2
            r.fill("#ffffff", r.box(a - 0.13, y1, b + 0.13, y1 + 0.27), 0.55)
            r.shade(r.box(a - 0.13, y1 - 0.03, b + 0.13, y1 + 0.02), INK, 0.4)
            for k in range(-4, 5):
                r.shade(r.line(x + k * w / 7, y1, x + k * w / 6, y1 + 0.27, 0.025) * r.box(a - 0.13, y1, b + 0.13, y1 + 0.27), "#6d5a50", 0.5)
            r.shade(r.box(a, y0 - 0.45, b, y0 - 0.16, soft=0.07), "#6d5a50", 0.42)
            M.run_off(r, a, b, y0 - 0.16, n=5, long=(0.3, 0.9), a=(0.25, 0.5))
        q = r.box(x - w / 2, 8.80, x + w / 2, 9.42)          # bricks laid on the slant between the two
        s = ((r.X + r.Y) / 0.21) % 1
        r.shade(q * (s < 0.14), "#5d4a40", 0.55)
        r.shade(q * ((((r.X - r.Y) / 0.21) % 1) < 0.10), "#5d4a40", 0.35)
        r.shade(r.box(x - w / 2, 9.36, x + w / 2, 9.42), INK, 0.4)
    r.shade(ramp(r.Y, 12.6, 13.3), "#5d4a40", 0.55)
    r.shade(1 - ramp(r.Y, 5.3, 6.0), "#6d5a50", 0.32)


def pilaster(r, high):
    """A flat stone column, 0.62 wide."""
    r.fill(PALE)
    r.mottle(0.4, 1.4, 0.05)
    for k in range(4):
        x = 0.13 + 0.12 * k
        r.shade(r.box(x - 0.025, 0.55, x + 0.025, high - 0.90), SHADE, 0.55)
        r.light(r.box(x + 0.027, 0.55, x + 0.05, high - 0.90), "#ffffff", 0.5)
    for y in (0.0, 0.32, high - 0.80, high - 0.16):
        r.fill("#f7f2e4", r.box(0, y, 0.62, y + 0.14))
        r.shade(r.box(0, y - 0.03, 0.62, y + 0.01), INK, 0.5)
    y = high - 0.42                                          # an eight-pointed rose on its head
    t = np.arctan2(r.Y - y, r.X - 0.31)
    d = np.hypot(r.X - 0.31, r.Y - y)
    r.shade((d < 0.21) * (0.5 + 0.5 * np.sin(t * 8)), SHADE, 0.6)
    r.fill("#f7f2e4", d < 0.06)
    r.shade(r.noise(0.4, 2.6, 3) ** 2, "#7d7463", 0.42)


def tower(r, windows):
    """One face of the tower, 2.05 x 8.20, two windows in the one that looks over the corner."""
    blocks(r, 0.70, 0.41, 0.022)
    for x in (0.0, 1.89):
        r.fill(PALE, r.box(x, 0, x + 0.16, 8.2))
        r.shade(r.box(x + 0.15 if x < 1 else x - 0.03, 0, x + 0.18 if x < 1 else x, 8.2), SHADE, 0.5)
    if windows:
        for i, (y0, y1) in enumerate(UPS):
            a, b, y0, y1 = 0.33, 1.72, y0 - MID, y1 - MID
            r.fill(PALE, r.box(a - 0.10, y0 - 0.10, b + 0.10, y1 + 0.26))
            r.raised(a - 0.10, y0 - 0.10, b + 0.10, y1 + 0.26, 0.03, a=0.6)
            q = r.cut(a, y0, b, y1, "tower window")
            q.__class__, q.own = M.Brush, (q.X, q.Y)
            M.sash(q, TRIM, LIT, DARK, lites=(3, 1), dress=(("curtain+lamp", "roller36+plant")[i],), seed=3.1 + i, warm=0.3 * (1 - i))
            r.shade(r.box(a, y1 - 0.12, b, y1), INK, 0.45)
            r.fill("#f7f2e4", r.box(a - 0.14, y0 - 0.16, b + 0.14, y0 - 0.02))
            r.shade(r.box(a - 0.14, y0 - 0.24, b + 0.14, y0 - 0.16), INK, 0.4)
            M.run_off(r, a, b, y0 - 0.18, n=5, long=(0.3, 0.8), a=(0.3, 0.5), colour="#7d7463")
    else:
        r.raised(0.36, 0.90, 1.69, 3.30, 0.04, sunk=True, a=0.5)
        r.raised(0.36, 4.60, 1.69, 7.00, 0.04, sunk=True, a=0.5)
    r.shade(ramp(r.Y, 7.5, 8.2), SHADE, 0.45)
    for _ in range(9):                                       # what comes off the copper
        r.drip(r.rng.uniform(0.05, 2.0), 8.2, r.rng.uniform(0.8, 3.4), r.rng.uniform(0.06, 0.16), "#5f9a84", r.rng.uniform(0.3, 0.6))


def cornice(r):
    r.fill(PALE)
    r.mottle(0.9, 0.2, 0.05)
    r.shade(r.box(0, 0.0, 7.5, 0.20), SHADE, 0.5)
    for k in range(30):
        r.fill("#f7f2e4", r.box(0.25 * k, 0.03, 0.25 * k + 0.13, 0.19))
        r.shade(r.box(0.25 * k + 0.13, 0.03, 0.25 * k + 0.17, 0.19), INK, 0.55)
    r.shade(r.box(0, 0.21, 7.5, 0.26), INK, 0.6)
    r.light(r.box(0, 0.44, 7.5, 0.52), "#ffffff", 0.45)
    r.shade(r.noise(0.6, 0.4, 3) ** 2, SHADE, 0.55)
    for _ in range(14):
        r.drip(r.rng.uniform(0, 7.5), 0.45, r.rng.uniform(0.2, 0.42), 0.08, "#5a5142", r.rng.uniform(0.3, 0.6))


def rail(r):
    """The stone wall along the roof, 5 x 0.84: long sunk panels."""
    r.fill(STONE)
    r.mottle(0.9, 0.4, 0.06)
    for k in range(2):
        r.raised(0.22 + 2.5 * k, 0.14, 2.28 + 2.5 * k, 0.62, 0.035, sunk=True, a=0.6)
    r.light(r.box(0, 0.72, 5.0, 0.84), "#ffffff", 0.45)
    r.shade(r.box(0, 0.66, 5.0, 0.71), INK, 0.4)
    r.shade(r.noise(0.5, 0.7, 3) ** 2, SHADE, 0.5)
    M.run_off(r, 0.1, 4.9, 0.72, n=14, long=(0.2, 0.6), a=(0.25, 0.5), colour="#6d6454")


def portal(r):
    """The stone over the way in, 5.40 x 1.75: a blank round between two sheaves."""
    r.fill(PALE)
    r.mottle(1.0, 0.7, 0.06)
    r.raised(0, 0, 5.4, 1.75, 0.05, a=0.5)
    r.raised(0.35, 0.28, 5.05, 1.40, 0.05, sunk=True, a=0.6)
    c, y = 2.70, 0.84
    r.shade(r.oval(c + 0.04, y - 0.04, 0.52, 0.52), SHADE, 0.7)
    r.fill("#f7f2e4", r.oval(c, y, 0.50, 0.50))
    r.shade(r.oval(c, y, 0.40, 0.40), "#8c8474", 0.45)
    r.fill(STONE, r.oval(c, y, 0.37, 0.37))
    for s in (-1, 1):
        for k in range(9):
            t = -0.55 + k * 1.1 / 8
            x1, y1 = c + s * (0.75 + 1.10 * math.cos(t)), y + 0.50 * math.sin(t)
            r.shade(r.line(c + s * 0.72, y - 0.02, x1, y1 - 0.02, 0.05), SHADE, 0.55)
            r.fill("#f7f2e4", r.line(c + s * 0.72, y, x1, y1, 0.035))
            r.fill("#f7f2e4", r.oval(x1, y1, 0.09, 0.05))
    r.shade(ramp(r.Y, 1.35, 1.75), SHADE, 0.4)
    r.shade(r.noise(0.7, 0.9, 3) ** 2, "#7d7463", 0.40)
    M.run_off(r, 0.3, 5.1, 1.7, n=12, long=(0.4, 1.2), a=(0.25, 0.5), colour="#7d7463")


def shaft(r):
    r.fill(PALE)
    r.shade(r.box(0.0, 0.42, 0.05, 3.0) + r.box(0.28, 0.42, 0.33, 3.0), SHADE, 0.55)
    r.light(r.box(0.10, 0.42, 0.20, 3.0), "#ffffff", 0.35)
    for y in (0.0, 0.18, 0.34, 3.02, 3.30):
        r.shade(r.box(0, y - 0.02, 0.33, y + 0.02), INK, 0.6)
    r.shade(r.noise(0.3, 1.4, 3) ** 2, "#7d7463", 0.4)


def copper(r):
    """One face of the cap: seams, and the weather on it."""
    r.fill(COPPER)
    r.fill("#9cc4ae", r.noise(0.9, 0.9, 3) ** 1.5, 0.6)
    r.fill("#54604a", (r.noise(0.7, 1.4, 3) > 0.66), 0.5)
    for k in range(4):
        x = r.mw * k / 3
        r.shade(r.box(x - 0.05, 0, x + 0.02, r.mh), "#1c2a24", 0.6)
        r.light(r.box(x + 0.02, 0, x + 0.07, r.mh), "#ffffff", 0.35)
    for y in (0.62, 0.80):
        r.shade(r.box(0, r.mh * y - 0.03, r.mw, r.mh * y), INK, 0.5)
        r.light(r.box(0, r.mh * y, r.mw, r.mh * y + 0.04), "#ffffff", 0.3)


def bronze(r):
    """A heavy leaf, 1.12 x 2.76, folded back."""
    r.fill(DOOR)
    r.mottle(0.3, 0.6, 0.12)
    for i in range(2):
        for j in range(3):
            x, y = 0.09 + 0.49 * i, 0.12 + 0.87 * j
            r.raised(x, y, x + 0.44, y + 0.78, 0.045, sunk=True, lit="#cf9a62", dark="#22130a", a=0.75)
    r.raised(0, 0, 1.12, 2.76, 0.03, lit="#cf9a62", dark="#22130a", a=0.7)


def brass(r):
    """A low brass rail with glass in it, along the counter."""
    r.fill("#8fa5a0")
    r.light(((r.X + r.Y * 0.8) % 0.8) < 0.14, "#ffffff", 0.35)
    for y in (0.0, 0.39):
        r.fill("#c79a4a", r.box(0, y, 2.4, y + 0.07))
        r.light(r.box(0, y + 0.045, 2.4, y + 0.07), "#fff0c0", 0.6)
    for k in range(3):
        r.fill("#c79a4a", r.box(0.8 * k, 0, 0.8 * k + 0.05, 0.46))


def paint():
    a = M.Atlas(1024, seed=1924)
    a.add("brick", (1024, 96), (25.6, 2.4), lambda r: M.side_wall(r, high=0.105, long=0.34), wrap=True)
    a.add("ge", (888, 170), (26.2, 5.02), lambda r: ground(r, [(CZ0 - z, w, y0, y1) for z, w, y0, y1 in SHOPE + BACK], True), label="side street, stone")
    a.add("ue", (888, 278), (26.2, 8.2), lambda r: upper(r, [(CZ0 - z, 1.26) for z in UPZ], 26.2, True), label="side street, brick")
    a.add("gs", (380, 170), (11.2, 5.02), lambda r: ground(r, [(x + 7.5, w, y0, y1) for x, w, y0, y1 in SHOPS] + [(LOBBY[0] + 7.5, LOBBY[1], 0.08, 3.65)], False), label="main street, stone")
    a.add("us", (380, 278), (11.2, 8.2), lambda r: upper(r, [(x + 7.5, 1.16) for x in UPX], 11.2, False), label="main street, brick")
    a.add("tower", (76, 278), (2.05, 8.2), lambda r: tower(r, True), label="tower, the corner")
    a.add("tower2", (60, 278), (2.05, 8.2), lambda r: tower(r, False), label="tower, its sides")
    a.add("pil", (22, 278), (0.62, 8.2), lambda r: pilaster(r, 8.2), label="flat column")
    look = dict(bulk=0.08, glass=2.28, head=2.40, base="", transom="lead")
    a.add("shop1", (124, 134), (2.95, 3.15), lambda r: M.display(r, LOOK, "steps", **look), label="shop window")
    a.add("shop2", (108, 134), (2.55, 3.15), lambda r: M.display(r, LOOK, "cafe", **look), label="shop window")
    a.add("shop3", (108, 134), (2.55, 3.15), lambda r: M.display(r, LOOK, "shelves", **look), label="shop window")
    a.add("shop4", (130, 140), (3.10, 3.30), lambda r: M.display(r, LOOK, "drape", **dict(look, glass=2.42, head=2.54)), label="shop window")
    a.add("lobby", (54, 146), (1.32, 3.57), lambda r: M.stair_door(r, DOOR, TRIM, "#cf9a62", "#22130a", high=2.40), label="door to the stairs")
    for i, w in enumerate((("roller40",), ("curtain+plant",), ("slats",), ("roller62+cooler",), ("drapes+lamp",))):
        a.add("up%d" % (i + 1), (44, 78), (1.21, 2.20), lambda r, w=w, i=i: M.sash(r, TRIM, LIT, DARK, lites=(3, 1), dress=w, seed=0.8 * i, warm=0.25 if "lamp" in w[0] else 0.0), label="window")
    a.add("cornice", (225, 18), (7.5, 0.52), cornice)
    a.add("rail", (150, 26), (5.0, 0.84), rail)
    a.add("portal", (180, 60), (5.40, 1.75), portal)
    a.add("shaft", (12, 112), (0.33, 3.5), shaft)
    a.add("copper", (60, 66), (2.0, 2.3), copper)
    a.add("sign", (240, 24), (9.8, 0.86), lambda r: (M.stone(r, "#e4dcc6"), r.raised(0, 0, 9.8, 0.86, 0.05, a=0.55), r.raised(0.14, 0.14, 9.66, 0.72, 0.03, sunk=True, a=0.4),
                                                  M.run_off(r, 0.2, 9.6, 0.84, n=14, long=(0.2, 0.6), a=(0.2, 0.45), colour="#7d7463")))
    M.indoors(a, 4.86, "#cdc9b0", "#51604f", px=23, first="home")
    a.add("marble", (90, 90), (3.0, 3.0), lambda r: M.checks(r, a="#dcd5c2", b="#8d9a8c", size=0.75), label="floor")
    a.add("glow", (70, 80), (2.55, 3.15), lambda r: M.street_glass(r, TRIM))
    a.add("counter", (72, 38), (2.1, 1.12), lambda r: M.counter(r, wood="#6a4627", top="#d9d0b8"))
    a.add("brass", (76, 15), (2.4, 0.46), brass)
    a.add("bronze", (44, 104), (1.12, 2.76), bronze, label="great door")
    a.add("leaf", (44, 104), (0.96, 2.30), lambda r: M.leaf(r, DOOR))
    a.add("rear", (52, 66), (1.40, 2.00), lambda r: M.rear_window(r))
    a.add("roof", (84, 84), (6.0, 6.0), M.roof)
    a.add("step", (64, 40), (2.0, 1.25), lambda r: M.step(r, "#8f8d86"))
    a.add("cream", (48, 48), (1.0, 1.0), lambda r: M.stone(r, STONE))
    a.add("pale", (48, 48), (1.0, 1.0), lambda r: M.stone(r, PALE, stains=0.25))
    a.add("trim", (40, 24), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#6a4627"))
    return a.paint(), a.sheet


def corners(uv):
    return [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 15.0)
    k.show = 8
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, pale, wood, step = p["cream"].uv(), p["pale"].uv(), p["wood"].uv(), p["step"].uv()
    side, brick = p["gs"].uv(0.05, 1.0, 0.35, 3.6), p["brick"].uv(0, 0, 0.3, 2.2)
    n = 0.37 / math.sqrt(2)                                  # the great stone's half thickness, along x and along z
    # --- the stone ground floor on both streets, its shop windows
    k.on("painted").facade(p["gs"], W, CX0, 0.08, MID, S, SHOPS + ((*LOBBY, 0.08, 3.65),), tint=1.2)
    k.side_facade(p["ge"], N, CZ0, 0.08, MID, E, SHOPE + BACK, tint=1.2)

    def stone_bay(way, uv, c, w, y0, y1, back):
        a, b = c - w / 2, c + w / 2
        if way == "S":
            k.south(a, b, y0, y1, S - back, uv)
            k.east(S - back, S, y0, y1, a, side, tint=0.72)
            k.west(S - back, S, y0, y1, b, side, tint=0.72)
            k.down(a, b, S - back, S, y1, side, tint=0.55)
        else:
            k.east(a, b, y0, y1, E - back, uv)
            k.south(E - back, E, y0, y1, a, side, tint=0.72)
            k.north(E - back, E, y0, y1, b, side, tint=0.72)
            k.down(E - back, E, a, b, y1, side, tint=0.55)
    for (x, w, y0, y1), q in zip(SHOPS, ("shop1", "shop1")):
        stone_bay("S", flip(p[q].uv()) if x < 0 else p[q].uv(), x, w, y0, y1, 0.20)
    stone_bay("S", p["lobby"].uv(), *LOBBY, 0.08, 3.65, 0.16)
    for (z, w, y0, y1), q in zip(SHOPE + BACK, ("shop2", "shop3", "shop2", "shop4", "rear", "rear")):
        stone_bay("E", p[q].uv(), z, w, y0, y1, 0.20)
    k.small = True
    for x, w, y0, _ in SHOPS:
        k.box(x - w / 2 - 0.13, x + w / 2 + 0.13, y0 - 0.18, y0, S - 0.20, S + 0.19, pale, "SUEW")
    for z, w, y0, _ in SHOPE + BACK:
        k.box(E - 0.20, E + 0.19, y0 - 0.18, y0, z - w / 2 - 0.13, z + w / 2 + 0.13, pale, "EUSN")
    k.box(LOBBY[0] - 0.80, LOBBY[0] + 0.80, 3.65, 3.91, S, S + 0.19, pale, "SUDEW")
    k.small = False
    # --- two floors of brick over it
    k.on("wall").facade(p["us"], W, CX0, MID, TOP, S, [(x, 1.16, a, b) for a, b in UPS for x in UPX], cut_y=(9.1,))
    k.side_facade(p["ue"], N, CZ0, MID, TOP, E, [(z, 1.26, a, b) for a, b in UPS for z in UPZ], cut_y=(9.1,))
    for f, (y0, y1) in enumerate(UPS):
        for way, mids, w, at in (("S", UPX, 1.16, S), ("E", UPZ, 1.26, E)):
            for i, c in enumerate(mids):
                q = i * 3 + f * 2 + (way == "E") * 4 + i * i
                uv = p["up%d" % (q % 5 + 1)].uv()
                k.on("wall").bay(way, flip(uv) if q % 3 == 1 else uv, c, w, y0, y1, at, back=0.13, reveal=brick)
                k.on("painted").small = True
                if way == "S":
                    k.box(c - w / 2 - 0.09, c + w / 2 + 0.09, y0 - 0.16, y0, S - 0.13, S + 0.15, pale, "SUD")
                else:
                    k.box(E - 0.13, E + 0.15, y0 - 0.16, y0, c - w / 2 - 0.09, c + w / 2 + 0.09, pale, "EUD")
                k.small = False
    k.on("painted").thin = True
    pl = p["pil"]
    for x in PX:
        x0, x1 = max(W, x - 0.31), x + 0.31
        k.box(x0, x1, MID, TOP, S, S + 0.22, pl.uv(), "SEW", uvs={q: pl.uv(0, 0, 0.2, 8.2) for q in "EW"}, vs=(0.5,))
    for z in PZ:
        k.box(E, E + 0.22, MID, TOP, max(N, z - 0.31), z + 0.31, pl.uv(), "ESN", uvs={q: pl.uv(0, 0, 0.2, 8.2) for q in "SN"}, vs=(0.5,))
    for z in (-7.25, -3.45):                                 # the two that go down to the walk
        k.box(E, E + 0.25, 0.08, 4.73, z - 0.28, z + 0.28, pl.uv(0, 0, 0.62, 4.6), "ESN", uvs={q: pl.uv(0, 0, 0.2, 4.6) for q in "SN"})
        k.box(E, E + 0.25, 5.59, TOP, z - 0.28, z + 0.28, pl.uv(), "ESN", uvs={q: pl.uv(0, 0, 0.2, 8.2) for q in "SN"}, vs=(0.5,))
    k.thin = False
    # --- the blank boards of stone, a course, the cornice, the wall along the roof
    sg = p["sign"].uv()
    k.box(-6.45, 3.35, 4.73, 5.59, S, S + 0.27, sg, "SUDEW", uvs={q: cream for q in "UDEW"})
    k.box(E, E + 0.27, 4.73, 5.59, -5.10, 8.70, sg, "EUDSN", uvs={q: cream for q in "UDSN"})
    c, ra = p["cornice"], p["rail"]
    for i in range(2):
        a, b = W + 11.65 * i / 2, W + 11.65 * (i + 1) / 2
        k.south(a, b, 13.22, 13.74, S + 0.53, c.uv(0, 0, 5.80, 0.52))
    k.west(S, S + 0.53, 13.22, 13.74, W, c.uv(0, 0, 0.53, 0.52))
    for i in range(4):
        a, b = N + (CZ0 + 0.45 - N) * i / 4, N + (CZ0 + 0.45 - N) * (i + 1) / 4
        k.east(a, b, 13.22, 13.74, E + 0.53, c.uv(0, 0, b - a, 0.52))
    k.north(E, E + 0.53, 13.22, 13.74, N, c.uv(0, 0, 0.53, 0.52))
    for f, y, t in ((k.down, 13.22, 0.7), (k.up, 13.74, 1.0)):
        f(W, 4.15, S, S + 0.53, y, pale, tint=t)
        f(E, E + 0.53, N, CZ0 + 0.45, y, pale, tint=t)
    for i in range(2):
        a, b = W + (CX0 - W) * i / 2, W + (CX0 - W) * (i + 1) / 2
        k.south(a, b, 13.71, 14.55, S, ra.uv())
        k.north(a, b, 13.71, 14.55, S - 0.52, ra.uv(), tint=0.85)
    for i in range(4):
        a, b = N + (CZ0 - N) * i / 4, N + (CZ0 - N) * (i + 1) / 4
        k.east(a, b, 13.71, 14.55, E, ra.uv())
        k.west(a, b, 13.71, 14.55, E - 0.52, ra.uv(), tint=0.85)
    k.up(W, CX0, S - 0.52, S, 14.55, pale)
    k.up(E - 0.52, E, N, CZ0, 14.55, pale)
    k.west(S - 0.52, S, 13.71, 14.55, W, ra.uv(0, 0, 0.5, 0.84))
    k.north(E - 0.52, E, 13.71, 14.55, N, ra.uv(0, 0, 0.5, 0.84))
    # --- the tower
    for i, q in enumerate(("tower2", "tower", "tower2")):
        M.ring(k, CX, CZ, ((R, MID), (R, TOP)), [-22.5 + 45 * i, 22.5 + 45 * i], p[q].uv())
    t0 = CZ0, CZ - R * math.sin(math.radians(22.5)), CX + R * math.cos(math.radians(22.5))
    bits = corners(p["tower2"].uv(0.02, 0.1, 0.14, 8.1))     # the slivers between it and the streets
    k.shape4([(t0[2], MID, t0[1]), (E, MID, t0[0]), (E, TOP, t0[0]), (t0[2], TOP, t0[1])], bits)
    k.shape4([(CX0, MID, S), (CX - R * math.sin(math.radians(22.5)), MID, CZ + R * math.cos(math.radians(22.5))),
              (CX - R * math.sin(math.radians(22.5)), TOP, CZ + R * math.cos(math.radians(22.5))), (CX0, TOP, S)], bits)
    full = [22.5 + 45 * i for i in range(9)]
    M.ring(k, CX, CZ, ((R, 13.22), (2.94, 13.30), (2.94, 13.78)), full, c.uv(0, 0, 7.5, 0.52))
    M.ring(k, CX, CZ, ((2.94, 13.78), (2.74, 13.80), (2.74, 14.55), (2.50, 14.56)), full, ra.uv(0.0, 0.0, 5.0, 0.84), turn=True)
    M.ring(k, CX, CZ, ((2.56, 14.55), (1.70, 15.45), (1.66, 15.85), (0.08, 16.45)), full, p["copper"].uv(), turn=True)
    # --- the way in: two columns, the great stone, the step
    for x, z in ((CX0 + 0.36, S - 0.36), (E - 0.36, CZ0 + 0.36)):
        M.ring(k, x, z, ((0.46, 0.08), (0.42, 0.42), (0.40, 3.10), (0.54, 3.36)), [45 * i for i in range(9)], p["shaft"].uv(), turn=True)
    k.east(S - 0.43, S, 0.08, 3.345, CX0, side, tint=0.85)
    k.south(E - 0.43, E, 0.08, 3.345, CZ0, side, tint=0.85)
    a, b, y0, y1 = (CX0, S), (E, CZ0), 3.345, 5.095
    k.shape4([(a[0] + n, y0, a[1] + n), (b[0] + n, y0, b[1] + n), (b[0] + n, y1, b[1] + n), (a[0] + n, y1, a[1] + n)], corners(p["portal"].uv()))
    k.shape4([(b[0] - n, y0, b[1] - n), (a[0] - n, y0, a[1] - n), (a[0] - n, y1, a[1] - n), (b[0] - n, y1, b[1] - n)], corners(pale), 0.95)
    k.shape4([(a[0] - n, y0, a[1] - n), (b[0] - n, y0, b[1] - n), (b[0] + n, y0, b[1] + n), (a[0] + n, y0, a[1] + n)], corners(pale), 0.7)
    k.shape4([(a[0] - n, y1, a[1] - n), (a[0] + n, y1, a[1] + n), (b[0] + n, y1, b[1] + n), (b[0] - n, y1, b[1] - n)], corners(pale))
    k.shape4([(a[0] - n, y0, a[1] - n), (a[0] + n, y0, a[1] + n), (a[0] + n, y1, a[1] + n), (a[0] - n, y1, a[1] - n)], corners(pale), 0.85)
    k.shape4([(b[0] + n, y0, b[1] + n), (b[0] - n, y0, b[1] - n), (b[0] - n, y1, b[1] - n), (b[0] + n, y1, b[1] + n)], corners(pale), 0.85)
    arc = [-28.0, 22.5, 67.5, 118.0]

    def fan(rad, y, uv, up, tint):
        for i in range(3):
            q = []
            for t in (arc[i + 1], arc[i]):
                x, z = CX + rad * math.cos(math.radians(t)), CZ + rad * math.sin(math.radians(t))
                m = (x + z - (CX0 + S)) / 2 + 0.12
                q.append(((x, y, z), (x - m, y, z - m)))
            pts = [q[0][0], q[1][0], q[1][1], q[0][1]]
            k.shape4(pts if up else [pts[1], pts[0], pts[3], pts[2]], corners(uv), tint)
    fan(R, MID, pale, False, 0.75)
    fan(2.90, 0.08, step, True, 1.0)
    M.ring(k, CX, CZ, ((2.90, -0.20), (2.90, 0.08)), arc, p["step"].uv(0, 0, 2.0, 0.28))
    # --- the slab's edge, the blank side, the alley
    u = p["step"]
    k.south(W, CX0, -0.45, 0.08, S, u.uv(0, 0, 2.0, 0.3))
    k.east(N, CZ0, -0.45, 0.08, E, u.uv(0, 0, 2.0, 0.3))
    k.party(13.85, 13.85, sides="W", thick=0.42)
    k.alley(13.72, (-1.85, 1.60, 2.38), low=[(3.10, 1.80, 1.35, 3.20, "rear")], floor2=MID, thick=0.42,
            up=[(x, 1.40, y, y + 2.0, "rear") for y in (6.20, 9.90) for x in (4.20, 0.40, -3.40)])
    k.on("painted").door_leaf(-1.13, N + 0.45, N + 1.70, 0.10, 2.36, p["leaf"].uv(), edge=wood)
    k.box(-2.90, -0.80, 0.0, 0.08, N - 0.96, N, step, "NUEW")
    k.up(-2.65, -1.05, N, N + 0.42, FL, step)
    # --- the roof, short of the tower
    rf = p["roof"]
    for i in range(2):
        for j in range(4):
            xs = [W + 0.42 + (CX0 - W - 0.42) * q / 2 for q in (i, i + 1)]
            zs = [N + (S - 0.52 - N) * q / 4 for q in (j, j + 1)]
            uv = rf.uv()
            k.up(xs[0], xs[1], zs[0], zs[1], 13.72, (uv[2] if i % 2 else uv[0], uv[3] if j % 2 else uv[1], uv[0] if i % 2 else uv[2], uv[1] if j % 2 else uv[3]))
    for j in range(4):
        k.up(CX0, E - 0.52, N + (CZ0 - N) * j / 4, N + (CZ0 - N) * (j + 1) / 4, 13.72, rf.uv(0, 0, 3.3, 6) if j % 2 else flip(rf.uv(2.7, 0, 6, 6)))
    # --- the hall
    x0, x1, top, z0, z1 = W + 0.43, E - 0.43, 4.94, N + 0.43, S - 0.43
    k.on("room")
    k.room_box = (x0, x1, 0.0, top, z0, z1)
    h, mb = p["room"], p["marble"].uv()
    for j in range(5):
        a_, b_ = z0 + (z1 - z0) * j / 5, z0 + (z1 - z0) * (j + 1) / 5
        k.east(a_, b_, FL, top, x0, h.uv(), vs=(0.25,))
    k.room_end(x0, CX0, FL, top, z1, SHOPS, way="north")
    k.room_end(z0, CZ0, FL, top, x1, SHOPE, way="west")
    gl = p["glow"].uv()
    for x, w, y0, y1 in SHOPS:
        k.north(x - w / 2, x + w / 2, y0, y1, z1 - 0.01, gl)
    for z, w, y0, y1 in SHOPE:
        k.west(z - w / 2, z + w / 2, y0, y1, x1 - 0.01, gl)
    k.stock_wall(x0, x1, top, z0, -1.85, 1.60, 2.38)
    for gx, gz, xa, xb, za, zb in ((3, 6, x0, CX0, z0, z1), (1, 5, CX0, x1, z0, CZ0)):
        for i in range(gx):
            for j in range(gz):
                q = (xa + (xb - xa) * i / gx, xa + (xb - xa) * (i + 1) / gx, za + (zb - za) * j / gz, za + (zb - za) * (j + 1) / gz)
                k.up(*q, FL, flip(mb) if (i + j) % 2 else mb)
                k.down(*q, top, p["tin" if (i + j) % 2 else "lamps"].uv())
    mid = (CX0 + (S - CZ0) / 2, S - (S - CZ0) / 2)
    for quad in ([(CX0, z1), (CX0 + S - z1, z1), mid, (CX0, CZ0)], [(CX0, CZ0), mid, (x1, CX0 + S - x1), (x1, CZ0)]):
        k.shape4([(x, FL, z) for x, z in quad], corners(mb))
        k.shape4([(x, top, z) for x, z in quad[::-1]], corners(p["tin"].uv()))
    ct, br = p["counter"], p["brass"]
    k.island(-5.50, -4.40, 1.20, -2.50, 7.70, ct.uv(), ct.uv(0, 0, 1.1, 1.12), ct.uv(0, 1.02, 2.1, 1.11))
    for i in range(3):
        a_, b_ = -2.30 + 9.8 * i / 3, -2.30 + 9.8 * (i + 1) / 3
        k.east(a_, b_, 1.20, 1.65, -4.46, br.uv())
        k.west(a_, b_, 1.20, 1.65, -4.54, br.uv())
    for z in (4.80, -2.20):
        k.island(-0.50, 1.70, 1.00, z - 0.60, z + 0.60, ct.uv(), ct.uv(0, 0, 2.1, 1.12), ct.uv(0, 1.02, 2.1, 1.11))
    d = p["bronze"].uv()
    k.box(2.49, 3.61, 0.10, 2.86, S - 0.545, S - 0.455, d, "NEWU", uvs={q: wood for q in "EWU"})
    k.box(E - 0.545, E - 0.455, 0.10, 2.86, 9.99, 11.11, d, "WNSU", uvs={q: wood for q in "NSU"})
    return k


if __name__ == "__main__":
    nm = M.build_set(BASE, (30,), paint, shape, WALL, ("us", "ue", "brick"), 13.85, 14.55,
                     "Main Street kit, painted: the corner of 1924 with its eight-sided tower, its side street on its left. `wall`, its brick, takes "
                     "the game's tint; outside 2 surfaces, its hall 1 in a part of its own (`inside`), one 1024-wide image painted by its script.",
                     mirror=True, west=True,
                     far={"roof": 13.72, "jut": 0.5, "lip": 0.3, "faces": 2, "size": (512, 256), "dome": (4.95, -2.55, COPPER, ((2.9, 13.3), (2.7, 14.6), (1.68, 15.6), (0.06, 16.45)))})
    M.pictures(nm, 30, 16.0, 15.0, ("front", "back", "in", -5.0), side=-1)
