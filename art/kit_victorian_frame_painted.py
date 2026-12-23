"""The painted frame Victorian: today's `kit_victorian_frame` (12.0 x 17.0 m, ridge 10.75 m, turret finial 13.10 m)
drawn the painted way, in three paintings so a street of them does not match.

Same outside, porch, doors, floor and rooms, and exactly the same solid shape as today's model, which is not changed.
Shapes carry the outline and what sticks out or is touched: gables, turret and spire, bay, porch, steps, posts, rails.
Siding, windows, lace, trim, lattice and shingles are painted into one 1024 x 640 image a painting. The turret has eight
sides, not sixteen.

    kit_victorian_frame_painted      sage, turned spindles, lace curtains
    kit_victorian_frame_painted_b    mustard and brown, sawn boards, roller blinds
    kit_victorian_frame_painted_c    faded blue, a boarded porch, heavy drapes

Each keeps its own wall colour, near and far, and takes no tint from a block. The rooms are a part of their
own (`inside`), and each has a far copy, <name>_far, on the same image a quarter the size.

Run with:  python3 art/build.py kit_victorian_frame_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter as op
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, flip, mix, pane, ramp

NAME = "kit_victorian_frame_painted"
STYLES = {
    "": dict(seed=1893, wall="#afc2a6", trim="#f0e6cc", accent="#7d3328", sash="#2f4a40", door="#7d2f24", roof="#66625f", rail="spindle",
             curtain="lace", cloth="#f3ead6", stone="#b3a68e"),
    "_b": dict(seed=1896, wall="#d8b366", trim="#efe2c0", accent="#6d4526", sash="#5b2f22", door="#35564a", roof="#7b5445", rail="sawn",
               curtain="blind", cloth="#d8c08a", stone="#a89a88"),
    "_c": dict(seed=1901, wall="#a6bdca", trim="#ece7da", accent="#34495c", sash="#26323f", door="#a8752f", roof="#5b6258", rail="board",
               curtain="drape", cloth="#9c4a3c", stone="#b0a493"),
}

# the house, as in kit_victorian_frame.py
BW, BE, BN, BS = -4.80, 3.80, -6.80, 5.40
FLOOR, EAVE, RIDGE = 0.72, 7.12, 10.75
DECK = 0.745
PS, PE, PN = 7.40, 5.75, -0.40                      # the porch's south, east and north edges
TX, TZ, TR = 3.45, 4.95, 1.93                       # the turret
BAY, BZ0, BZ1 = -5.95, -1.50, 1.90
CEIL = 3.64


# ------------------------------------------------------------------ painting
def curtain(r, x0, y0, x1, y1, st, n):
    """What hangs in one light: lace drawn back, a roller blind, or heavy drapes."""
    kind, cloth = st["curtain"], st["cloth"]
    w, h = x1 - x0, y1 - y0
    if kind == "blind":
        b = y1 - h * (0.32, 0.62, 0.45, 0.18)[n % 4]
        r.fill(cloth, r.box(x0, b, x1, y1))
        r.shade(r.box(x0, b, x1, y1) * (0.5 + 0.5 * np.sin(r.X * 34)) * 0.12, SOOT)
        r.fill(mix(cloth, "#6b4a1c", 0.45), r.box(x0, b, x1, b + 0.05))
        r.fill("#f0e0b0", r.oval((x0 + x1) / 2, b - 0.05, 0.022, 0.03))
        return
    back = (0.16, 0.30, 0.22, 0.42)[n % 4]                                       # how far each side hangs in
    t = np.clip((r.Y - y0) / h, 0, 1)
    swing = back + (0.5 - back) * ramp(t, 0.35, 1.0) ** 1.6
    m = r.box(x0, y0, x1, y1) * np.maximum(r.X < x0 + w * swing, r.X > x1 - w * swing)
    r.fill(cloth, m, 0.72 if kind == "lace" else 0.92)
    r.shade(m * (0.5 + 0.5 * np.sin(r.X * 38 + r.Y * 3)), "#7d7466" if kind == "lace" else "#4a2018", 0.38)
    if kind == "lace":
        r.fill("#fffaf0", r.box(x0, y1 - h * 0.13, x1, y1) , 0.7)


def sash_window(r, st, n, lights=1, glow=0.0, life=None):
    """A tall window with all its trim, out to the edges of the piece: sill 0.15 m, jambs 0.12, hood 0.30."""
    x0, x1, y0, y1 = 0.12, r.mw - 0.12, 0.15, r.mh - 0.30
    trim, accent, sash = st["trim"], st["accent"], st["sash"]
    r.fill(trim)
    r.mottle(0.4, 0.8, 0.05)
    r.fill(mix(sash, "#000000", 0.4), r.box(x0, y0, x1, y1))
    r.fill(sash, r.box(x0 + 0.025, y0, x1 - 0.025, y1 - 0.025))
    w = (x1 - x0 - 0.06 * (lights + 1)) / lights
    mid = y0 + (y1 - y0) * 0.5
    for i in range(lights):
        a, b = x0 + 0.06 + i * (w + 0.06), x0 + 0.06 + i * (w + 0.06) + w
        pane(r, a, y0 + 0.07, b, y1 - 0.06, seed_x=n * 2.3 + i, warm=glow)
        curtain(r, a, y0 + 0.07, b, y1 - 0.06, st, n + i)
        if life == "plant":
            r.fill("#a5512f", r.poly([(a + 0.20, y0 + 0.07), (a + 0.42, y0 + 0.07), (a + 0.46, y0 + 0.26), (a + 0.16, y0 + 0.26)]))
            for k in range(9):
                q = (k - 4) * 0.07
                r.fill(("#5d8a45", "#7da657", "#476f3a")[k % 3], r.line(a + 0.31, y0 + 0.24, a + 0.31 + q, y0 + 0.56 - abs(q) * 0.5, 0.045))
        elif life == "lamp":
            r.fill("#ffdf9a", r.oval(a + w * 0.5, y0 + 0.62, 0.42, 0.42, 0.9), 0.4)
            r.fill("#f7cf7a", r.poly([(a + w * 0.5 - 0.17, y0 + 0.52), (a + w * 0.5 + 0.17, y0 + 0.52), (a + w * 0.5 + 0.09, y0 + 0.76), (a + w * 0.5 - 0.09, y0 + 0.76)]))
            r.fill("#7a4a24", r.box(a + w * 0.5 - 0.025, y0 + 0.07, a + w * 0.5 + 0.025, y0 + 0.52))
        r.fill(sash, r.box(a, mid - 0.03, b, mid + 0.03))
        r.fill(mix(sash, "#ffffff", 0.4), r.box(a, mid + 0.012, b, mid + 0.03), 0.8)
    if life == "cooler":
        op.cooler(r, x0 + 0.22, y0 + 0.02, 0.52, 0.32)
    m = r.box(x0, y0, x1, y1)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.02, 0.32)), NIGHT, 0.6)
    r.shade(m * (1 - ramp(r.X - x0, 0.0, 0.10)), NIGHT, 0.45)
    # jambs with a bead, corner blocks, the hood in the accent colour, the sill
    for a, b in ((0.0, x0), (x1, r.mw)):
        r.raised(a, y0, b, y1, 0.022, dark="#7a6a52")
        r.shade(r.box(a + 0.05, y0 + 0.05, a + 0.07, y1 - 0.02), STAIN, 0.45)
    r.fill(trim, r.box(0, y1, r.mw, r.mh))
    r.fill(accent, r.box(0.12, y1 + 0.045, r.mw - 0.12, y1 + 0.165))
    for cx in (0.06, r.mw - 0.06):
        r.fill(accent, r.oval(cx, y1 + 0.105, 0.042, 0.042))
        r.fill(mix(accent, "#ffe0a0", 0.5), r.oval(cx, y1 + 0.105, 0.018, 0.018))
    for a in np.arange(0.12 + 0.09, r.mw - 0.14, 0.18):
        r.fill(trim, r.oval(a + 0.02, y1 + 0.05, 0.065, 0.085), 0.9)
    r.light(r.box(0, r.mh - 0.05, r.mw, r.mh), "#fffdf0", 0.6)
    r.shade(r.box(0, y1 + 0.165, r.mw, y1 + 0.205), STAIN, 0.6)
    r.shade(r.box(0, y1, r.mw, y1 + 0.02), STAIN, 0.65)
    r.light(r.box(0, y0 - 0.035, r.mw, y0), "#fffdf0", 0.5)
    r.shade(r.box(0, 0, r.mw, 0.055), SOOT, 0.55)
    r.shade(ramp(r.noise(0.16, 0.5, 2), 0.6, 0.85) * r.box(0, 0, r.mw, y0 + 0.5), STAIN, 0.25)


def attic(r, st):
    """The pair of windows in a gable, under one hood."""
    r.fill(st["trim"])
    for i, a in enumerate((0.14, 0.99)):
        b = a + 0.77
        r.fill(st["sash"], r.box(a, 0.14, b, 1.50))
        pane(r, a + 0.05, 0.19, b - 0.05, 1.45, seed_x=i * 3)
        curtain(r, a + 0.05, 0.19, b - 0.05, 1.45, st, i + 1)
        r.fill(st["sash"], r.box(a, 0.80, b, 0.86))
        r.shade(r.box(a, 1.20, b, 1.50) * ramp(r.Y, 1.15, 1.5), NIGHT, 0.6)
    r.fill(st["accent"], r.box(0.10, 1.55, r.mw - 0.10, 1.65))
    r.shade(r.box(0, 1.50, r.mw, 1.53), STAIN, 0.7)
    r.shade(r.box(0, 0, r.mw, 0.06), SOOT, 0.6)


def spindles(r, st, x0, x1, y0, y1, step, kind):
    """Turned spindles, sawn boards or panels, with the dark behind them."""
    trim, accent = st["trim"], st["accent"]
    if kind == "board":
        r.fill(trim, r.box(x0, y0, x1, y1))
        n = max(1, int(round((x1 - x0) / 0.60)))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            r.fill(mix(accent, "#ffffff", 0.12), r.box(a + 0.05, y0 + 0.05, a + (x1 - x0) / n - 0.05, y1 - 0.05))
            r.raised(a + 0.05, y0 + 0.05, a + (x1 - x0) / n - 0.05, y1 - 0.05, 0.03, sunk=True)
        return
    r.fill("#2e2a26", r.box(x0, y0, x1, y1))
    r.fill("#4d4a3c", r.box(x0, y0, x1, y0 + (y1 - y0) * 0.35) * r.noise(0.3, 0.15), 0.6)
    n = max(1, int(round((x1 - x0) / step)))
    for i in range(n):
        c = x0 + (x1 - x0) * (i + 0.5) / n
        t = (r.Y - y0) / (y1 - y0)
        if kind == "spindle":
            half = 0.022 + 0.018 * np.abs(np.sin(t * math.pi * 3)) ** 2
        else:                                                                    # a sawn board with waists and a hole
            half = step * (0.43 - 0.16 * (np.exp(-((t - 0.28) / 0.09) ** 2) + np.exp(-((t - 0.72) / 0.09) ** 2)))
        m = r.box(x0, y0, x1, y1) * (np.abs(r.X - c) < half)
        r.fill(trim, m)
        r.shade(m * (r.X > c + half * 0.25), STAIN, 0.40)
        if kind == "sawn":
            r.fill("#2e2a26", r.oval(c, (y0 + y1) / 2, 0.032, 0.05))


def rail(r, st):
    """The porch railing, 2.4 x 0.86 m: hand rail, spindles, foot rail."""
    r.fill(st["trim"])
    spindles(r, st, 0, r.mw, 0.13, 0.74, 0.12 if st["rail"] == "spindle" else 0.20, st["rail"])
    r.light(r.box(0, 0.82, r.mw, 0.86), "#fffdf0", 0.5)
    r.fill(st["accent"], r.box(0, 0.765, r.mw, 0.80))
    r.shade(r.box(0, 0.68, r.mw, 0.74), NIGHT, 0.5)
    r.shade(r.box(0, 0.0, r.mw, 0.05), SOOT, 0.6)
    r.fill("#a3937c", ramp(r.noise(0.16, 0.15, 2), 0.7, 0.9) * r.box(0, 0.74, r.mw, 0.86), 0.5)


def frieze(r, st):
    """The porch's beam, 3.6 x 0.44: a moulded beam over a row of little spindles."""
    r.fill(st["trim"])
    spindles(r, st, 0, r.mw, 0.03, 0.17, 0.10, "spindle" if st["rail"] != "sawn" else "sawn")
    r.fill(st["accent"], r.box(0, 0.24, r.mw, 0.33))
    for a in np.arange(0.15, r.mw, 0.30):
        r.fill(mix(st["trim"], "#e8c57a", 0.35), r.oval(a, 0.285, 0.05, 0.03))
    r.light(r.box(0, 0.40, r.mw, 0.44), "#fffdf0", 0.5)
    r.shade(r.box(0, 0.345, r.mw, 0.37), STAIN, 0.5)
    r.shade(r.box(0, 0.17, r.mw, 0.20), STAIN, 0.6)


def column(r, st):
    """A turned post seen from any side: round where it is turned, square at the foot and the cap."""
    r.fill(st["trim"])
    x = (r.X / r.mw - 0.5) * 2
    turned = r.box(0, 0.42, r.mw, 2.52)
    r.shade(turned * np.clip(np.abs(x) ** 1.6, 0, 1), SOOT, 0.75)
    r.light(turned * np.clip(1 - np.abs(x + 0.25) / 0.35, 0, 1), "#fffdf0", 0.5)
    for y in (0.42, 0.62, 1.30, 1.44, 2.25, 2.46):
        r.fill(st["accent"], r.box(0, y, r.mw, y + 0.045))
        r.shade(r.box(0, y - 0.03, r.mw, y), NIGHT, 0.55)
    r.raised(0, 0, r.mw, 0.42, 0.02)
    r.raised(0, 2.52, r.mw, r.mh, 0.02)
    r.shade(r.box(0, 0, r.mw, 0.12), SOOT, 0.5)


def lattice(r, st):
    """Under the porch: the deck's edge, a board, crossed laths and the dark behind."""
    r.fill("#26231f")
    for s in (1, -1):
        d = (r.X + s * r.Y) / 0.17
        r.fill(mix(st["trim"], "#8a7a62", 0.30), (np.abs((d % 1) - 0.5) < 0.17), 0.95)
        r.shade((np.abs((d % 1) - 0.63) < 0.05), NIGHT, 0.4)
    for a in (0.0, r.mw / 2, r.mw):
        r.fill(st["trim"], r.box(a - 0.07, 0, a + 0.07, r.mh))
    r.fill(st["trim"], r.box(0, 0.82, r.mw, 0.94))
    r.fill("#8c7c68", r.box(0, 0.94, r.mw, r.mh))
    r.shade(r.box(0, 0.76, r.mw, 0.82), NIGHT, 0.5)
    r.shade((1 - ramp(r.Y, 0.1, 0.65)) * (0.5 + 0.5 * r.noise(0.3, 0.2)), "#6b5236", 0.75)


def boards(r, colour, wide, along=True, worn=0.4, warm=True):
    r.blocks(colour, 1.7, wide, 0.012, mix(colour, "#000000", 0.6), vary=0.05, offset=0.41)
    r.mottle(0.9, 0.5, 0.08, warm=warm)
    if worn:
        r.fill(mix(colour, "#cbb892", 0.6), ramp(r.noise(0.7, 0.16, 2), 0.64 - 0.05 * worn, 0.86 - 0.05 * worn), 0.4)


def leaf(r, st):
    op.door(r, 0.0, 0.0, r.mw, r.mh, st["door"])


def transom(r, st):
    """Over the front door: coloured glass in a moulded frame."""
    r.fill(st["trim"])
    r.fill(st["sash"], r.box(0.14, 0.08, r.mw - 0.14, 0.42))
    n = 7
    for i in range(n):
        a = 0.17 + (r.mw - 0.34) * i / n
        r.fill(("#c98d35", "#7c9a58", "#a8472f", "#d9c27a")[i * 3 % 4], r.box(a + 0.012, 0.11, a + (r.mw - 0.34) / n - 0.012, 0.39))
    r.fill("#e9d79a", r.oval(r.mw / 2, 0.25, 0.17, 0.12))
    r.fill("#8c3524", r.oval(r.mw / 2, 0.25, 0.08, 0.055))
    r.light(r.line(0.35, 0.05, 0.62, 0.45, 0.10, 0.03), "#ffffff", 0.35)
    r.fill(st["accent"], r.box(0.05, 0.46, r.mw - 0.05, 0.51))
    r.light(r.box(0, r.mh - 0.035, r.mw, r.mh), "#fffdf0", 0.6)
    r.shade(r.box(0, 0, r.mw, 0.03), NIGHT, 0.5)


def paper(r, st, kitchen=False):
    """A stretch of wall indoors, 3.0 x 2.89 m: striped paper over panelling in the parlour, tiles and shelf in the kitchen."""
    if kitchen:
        r.fill("#ece0bd")
        r.mottle(1.0, 1.0, 0.06)
        r.blocks("#dfe3cf", 0.15, 0.15, 0.012, "#b9b69c", vary=0.03, offset=0.0)
        top = r.box(0, 1.35, r.mw, r.mh)
        r.fill("#e8d5a4", top)
        r.shade(top * r.noise(0.9, 0.9), STAIN, 0.18)
        r.fill("#7c9a7a", r.box(0, 1.30, r.mw, 1.38))
        r.fill("#8a5d38", r.box(0.35, 1.95, 2.35, 2.00))
        r.shade(r.box(0.35, 1.82, 2.35, 1.95), NIGHT, 0.35)
        for i, c in enumerate(("#a8472f", "#d9c27a", "#5c7f86", "#efe6d2", "#7c9a58", "#c98d35")):
            r.fill(c, r.box(0.45 + i * 0.31, 2.00, 0.64 + i * 0.31, 2.20 + 0.07 * (i % 3)))
            r.shade(r.box(0.58 + i * 0.31, 2.00, 0.64 + i * 0.31, 2.20 + 0.07 * (i % 3)), NIGHT, 0.4)
    else:
        a = mix(st["wall"], "#f0dfb8", 0.62)
        r.fill(a)
        r.fill(mix(a, st["accent"], 0.30), ((r.X / 0.25) % 1 < 0.36), 0.8)
        for i in range(12):
            for j in range(4):
                r.fill(mix(a, st["accent"], 0.55), r.oval(0.17 + i * 0.25, 1.25 + j * 0.36 + (i % 2) * 0.18, 0.035, 0.06))
        r.mottle(1.2, 1.2, 0.05)
        r.shade(r.noise(0.8, 1.6) ** 2, STAIN, 0.25)
        r.fill("#6b4529", r.box(0, 0, r.mw, 0.98))
        for i in range(5):
            r.raised(0.05 + i * 0.6, 0.20, 0.55 + i * 0.6, 0.86, 0.03, lit="#b9855a", dark="#2c1a10", sunk=True)
        r.fill("#8a5d38", r.box(0, 0.93, r.mw, 1.0))
        r.fill("#c4963f", r.box(1.05, 1.55, 1.75, 2.10))                              # a picture nobody has straightened
        r.fill("#6f8794", r.box(1.11, 1.61, 1.69, 2.04))
        r.fill("#5f7348", r.box(1.11, 1.61, 1.69, 1.78))
        r.fill("#e8dcae", r.oval(1.52, 1.93, 0.05, 0.05))
    r.fill("#f0e6cc", r.box(0, r.mh - 0.14, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.18, r.mw, r.mh - 0.14), STAIN, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.05), NIGHT, 0.5)


def lit_window(r, st):
    """A window from inside: daylight through old curtains."""
    r.fill("#f0e6cc")
    r.fill("#cfdcd8", r.box(0.12, 0.12, r.mw - 0.12, r.mh - 0.14))
    r.fill("#93a878", r.box(0.12, 0.12, r.mw - 0.12, 0.62) * (0.7 + 0.3 * r.noise(0.2, 0.2)))
    for s in (0, 1):
        m = r.box(0.12, 0.12, 0.42, r.mh - 0.14) if s == 0 else r.box(r.mw - 0.42, 0.12, r.mw - 0.12, r.mh - 0.14)
        r.fill(st["cloth"], m, 0.85)
        r.shade(m * (0.5 + 0.5 * np.sin(r.X * 34)), SOOT, 0.35)
    r.fill("#f0e6cc", r.box(0.12, r.mh * 0.5 - 0.03, r.mw - 0.12, r.mh * 0.5 + 0.03))
    r.raised(0, 0, r.mw, r.mh, 0.03)


def hearth(r):
    """The chimney breast, 1.80 x 2.89 m: brick, a fire laid but not lit, a mantel, a mirror and a clock."""
    op.brick(r, "#9a5540")
    r.fill("#1b1613", r.box(0.42, 0.05, 1.38, 0.98))
    r.fill("#c4963f", r.box(0.42, 0.98, 1.38, 1.02))
    for i in range(4):
        r.fill("#6b4a30", r.line(0.55 + i * 0.08, 0.12 + i * 0.05, 1.22 - i * 0.05, 0.18 + i * 0.06, 0.10))
    r.fill("#5e3e25", r.box(0, 1.36, 1.8, 1.52))
    r.light(r.box(0, 1.49, 1.8, 1.52), "#ffd9a8", 0.5)
    r.shade(r.box(0, 1.24, 1.8, 1.36), NIGHT, 0.55)
    r.fill("#8a5d38", r.box(0.32, 1.66, 1.48, 2.60))
    r.fill("#8fa6a6", r.box(0.40, 1.74, 1.40, 2.52))
    r.light(r.line(0.5, 1.8, 1.1, 2.5, 0.16, 0.06), "#ffffff", 0.35)
    r.fill("#4a2c18", r.poly([(0.10, 1.52), (0.36, 1.52), (0.36, 1.74), (0.23, 1.86), (0.10, 1.74)]))
    r.fill("#f0e6cc", r.oval(0.23, 1.70, 0.075, 0.075))


def paint(st, png):
    s = Sheet(1024, 640, ss=4, seed=st["seed"])
    p = {}
    p["siding"] = s.place(1024, 128, 25.6, 3.2, wrap=True, name="walls boards")
    op.siding(p["siding"], "wall", board=0.16, worn=0.45)
    p["scales"] = s.place(1024, 72, 25.6, 1.8, wrap=True, name="gables fish-scale shingles")                         # fish-scale shingles for the gables
    r = p["scales"]
    op.shingles(r, "wall", row=0.18, tab=0.20)
    f, row = (r.Y / 0.18) % 1.0, np.floor(r.Y / 0.18)
    c = ((r.X / 0.20 + 0.5 * (row % 2)) % 1.0 - 0.5) * 2
    r.shade(1 - ramp(f - 0.42 * np.abs(c) ** 2.2, -0.10, 0.16), "#77726b", 0.6)
    for n in ("siding", "scales"):
        p[n].wash(st["wall"])                                                    # its own colour, near and far: no tint, so nothing jumps where they swap
    p["roof"] = s.place(1024, 96, 38.4, 4.0, wrap=True, name="roof")
    op.shingles(p["roof"], st["roof"], row=0.25, tab=0.40)
    win = lambda w, n, **k: sash_window(p.setdefault("win%d" % n if w == 1.05 else "w%d" % n, s.place(round((w + 0.24) * 54), 122, w + 0.24, 2.25, name=("window with a plant", "window with a lamp", "window", "window with a cooler", "wide window", "narrow window", "narrow window lit")[n])), st, n, **k)
    win(1.05, 0, life="plant")
    win(1.05, 1, glow=0.6, life="lamp")
    win(1.05, 2)
    win(1.05, 3, life="cooler")
    win(1.35, 4, lights=2, glow=0.35)
    win(0.76, 5)
    win(0.76, 6, glow=0.5)
    p["door"] = s.place(56, 122, 1.04, 2.26, name="front and back door")
    leaf(p["door"], st)
    p["column"] = s.place(10, 122, 0.18, 2.82, name="porch column")
    column(p["column"], st)
    p["hearth"] = s.place(76, 121, 1.80, 2.89, name="fireplace indoors")
    hearth(p["hearth"])
    for n in ("paper", "kitchen"):
        p[n] = s.place(120, 116, 3.0, 2.89, name={"paper": "parlour wall", "kitchen": "kitchen wall"}[n])
        paper(p[n], st, n == "kitchen")
    p["chimney"] = s.place(44, 116, 1.0, 2.6, name="chimney")
    op.brick(p["chimney"], "#9a5540")
    r = p["chimney"]
    r.shade(ramp(r.Y, 1.6, 2.6), NIGHT, 0.55)
    p["attic"] = s.place(74, 68, 1.90, 1.75, name="attic window")
    attic(p["attic"], st)
    p["floor"] = s.place(68, 68, 2.4, 2.4, name="floor indoors")
    boards(p["floor"], "#8a6242", 0.12)
    p["deck"] = s.place(80, 66, 2.4, 2.0, name="porch floor")
    boards(p["deck"], "#8c8172", 0.125, worn=0.9)
    p["lit"] = s.place(44, 68, 1.30, 2.05, name="window seen from indoors")
    lit_window(p["lit"], st)
    p["lattice"] = s.place(160, 50, 3.2, 1.0, name="lattice under the porch")
    lattice(p["lattice"], st)
    p["rail"] = s.place(134, 48, 2.4, 0.86, name="porch rail")
    rail(p["rail"], st)
    p["ceiling"] = s.place(72, 48, 3.0, 2.0, name="porch ceiling")
    boards(p["ceiling"], "#a9c0bc", 0.10, worn=0.0, warm=False)
    p["stone"] = s.place(110, 46, 2.8, 1.17, name="foundation")
    op.stone(p["stone"], st["stone"], h=0.29, w=0.56, vary=0.05, chance=0.6)
    p["stone"].shade(1 - ramp(p["stone"].Y, 0.4, 0.9), "#6b6a45", 0.45)
    p["transom"] = s.place(80, 28, 1.50, 0.55, name="coloured glass over the door")
    transom(p["transom"], st)
    p["frieze"] = s.place(180, 22, 3.6, 0.44, name="lace under the porch roof")
    frieze(p["frieze"], st)
    p["eaves"] = s.place(150, 18, 3.0, 0.36, name="brackets under the eaves")                                      # bracketed cornice under the roof, and the bargeboards
    r = p["eaves"]
    r.fill(st["trim"])
    r.fill(st["accent"], r.box(0, 0.05, 3.0, 0.14))
    for a in np.arange(0.0, 3.0, 0.375):
        r.fill(st["trim"], r.poly([(a + 0.12, 0.05), (a + 0.20, 0.02), (a + 0.27, 0.30), (a + 0.12, 0.30)]))
        r.shade(r.box(a + 0.27, 0.05, a + 0.31, 0.30), STAIN, 0.6)
    r.shade(r.box(0, 0.29, 3.0, 0.36), NIGHT, 0.45)
    p["step"] = s.place(96, 14, 2.2, 0.18, name="porch step")
    r = p["step"]
    r.fill("#7d7264")
    r.light(r.box(0, 0.14, 2.2, 0.18), "#f0e2c4", 0.35)
    r.shade(r.box(0, 0, 2.2, 0.05), NIGHT, 0.5)
    r.mottle(0.3, 0.1, 0.12)
    for n, c in (("trim", st["trim"]), ("accent", st["accent"]), ("dark", "#2e2a26"), ("brass", "#c4963f"), ("ground", "#8a7f70")):
        p[n] = s.place(14, 14, 0.5, 0.5, name="plain " + n)
        p[n].fill(c)
        p[n].mottle(0.2, 0.2, 0.05)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ shape
def corner(deg, r, y):
    a = math.radians(deg)
    return (TX + math.cos(a) * r, y, TZ + math.sin(a) * r)


def between(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def walls(k, p, far):
    """Siding, uncut but for the doors, and the pictures hung on it."""
    sid = p["siding"]
    one = dict(stretch=True) if far else {}

    def wall(way, a0, a1, y0, y1, at, start=0.0):
        pts = {"south": [(a0, y0, at), (a1, y0, at), (a1, y1, at), (a0, y1, at)], "north": [(a1, y0, at), (a0, y0, at), (a0, y1, at), (a1, y1, at)],
               "east": [(at, y0, a1), (at, y0, a0), (at, y1, a0), (at, y1, a1)], "west": [(at, y0, a0), (at, y0, a1), (at, y1, a1), (at, y1, a0)]}[way]
        k.strip(pts, sid, slide=5.3, start=start, v0=0.0 if y0 < 3 or far else (y0 - FLOOR) % 3.2, **one)
    if far:
        wall("south", BW, BE, FLOOR, EAVE, BS)
        wall("north", BW, BE, FLOOR, EAVE, BN, 9)
    else:
        for x0, x1, y0 in ((BW, -1.70, FLOOR), (-1.70, -0.50, 3.02), (-0.50, 2.0, FLOOR)):
            wall("south", x0, x1, y0, EAVE, BS, x0 - BW)
        for x0, x1, y0 in ((1.625, BE, FLOOR), (0.575, 1.625, 2.92), (BW, 0.575, FLOOR)):
            wall("north", x0, x1, y0, EAVE, BN, 9 + BE - x1)
    wall("east", BN, 3.2, FLOOR, EAVE, BE, 3)
    if far:
        wall("west", BN, BS, FLOOR, EAVE, BW, 14)
    else:
        wall("west", BN, BZ0, FLOOR, EAVE, BW, 14)
        wall("west", BZ1, BS, FLOOR, EAVE, BW, 14 + BZ1 - BN)
    wall("west", BZ0, BZ1, FLOOR, 6.90, BAY, 6)
    wall("north", BAY, BW, FLOOR, 6.90, BZ0, 11)
    wall("south", BAY, BW, FLOOR, 6.90, BZ1, 17)

    def win(way, mid, sill, n, w=1.29, h=2.25, at=None, slim=False):
        r = p[("w%d" if n > 3 else "win%d") % n]
        k.plate(way, mid - w / 2, mid + w / 2, sill - 0.15, sill - 0.15 + h, at, r.uv())
    # the front
    win("south", -3.25, 4.60, 1, at=BS)
    win("south", -1.10, 4.60, 2, at=BS)
    win("south", -3.25, 1.45, 0, at=BS)
    # the side with the bay
    win("west", 0.20, 1.40, 4, w=1.59, at=BAY)
    win("west", 0.20, 4.58, 4, w=1.59, at=BAY)
    win("west", -4.40, 4.60, 3, at=BW, h=2.15)
    if not far:
        win("west", -4.40, 1.45, 2, at=BW, h=2.15)
        for way, z in (("north", BZ0), ("south", BZ1)):
            win(way, -5.38, 1.45, 5, w=0.94, at=z, h=2.15)
            win(way, -5.38, 4.60, 6, w=0.94, at=z, h=2.15)
    # the porch side, and the back
    for z, n in ((1.10, 0), (-2.60, 2), (-5.20, 1)):
        if not far:
            win("east", z, 1.45, (n + 1) % 4 if n else 2, at=BE)
        win("east", z, 4.60, n, at=BE)
    win("north", -2.40, 4.60, 0, at=BN)
    win("north", 1.10, 4.60, 3, at=BN)
    win("north", -2.40, 1.45, 1, at=BN, h=2.15)


def turret(k, p, far):
    sid, roof = p["siding"], p["roof"]
    cs = [(-82.5 + 45 * i) for i in range(8)]
    top = 8.22 if far else 8.05
    for i in range(6):
        a, b = corner(cs[i], TR, FLOOR), corner(cs[i] + 45, TR, FLOOR)
        if i == 0:
            a = between(a, b, (BE - a[0]) / (b[0] - a[0]))
        if i == 5:
            b = between(a, b, (BS - a[2]) / (b[2] - a[2]))
        up = lambda q, y: (q[0], y, q[2])
        # seen from outside, going round from the east to the south runs right to left
        k.strip([b, a, up(a, top), up(b, top)], sid, slide=5.3, start=2.0 + i * 1.48, stretch=far)
        if 1 <= i <= 4:
            m, n = between(a, b, 0.5), cs[i] + 22.5
            nx, nz = math.cos(math.radians(n)), math.sin(math.radians(n))
            for sill, pic in ((4.62, "w5" if i % 2 else "w6"), (1.45, "w6" if i % 2 else "w5")):
                if far and sill < 2:
                    continue
                half = 0.50
                c = (m[0] + nx * 0.03, m[2] + nz * 0.03)
                l, r = (c[0] - nz * half, c[1] + nx * half), (c[0] + nz * half, c[1] - nx * half)
                k.thin.add(len(k.quads))
                k.quad([(l[0], sill - 0.15, l[1]), (r[0], sill - 0.15, r[1]), (r[0], sill + 2.05, r[1]), (l[0], sill + 2.05, l[1])], p[pic].uv())
    for i in range(8):
        a, b = cs[i], cs[i] + 45
        if i < 6 and not far:
            e = p["eaves"].uv(0.0, 0, 1.5, 0.36)
            k.quad([corner(b, TR + 0.02, 7.95), corner(a, TR + 0.02, 7.95), corner(a, 2.34, 8.28), corner(b, 2.34, 8.28)], e)
        if far:
            k.strip([corner(b, 2.36, 8.2), corner(a, 2.36, 8.2), corner(a, 0.05, 12.7), corner(b, 0.05, 12.7)], roof, "painted", start=i * 2.1, stretch=True)
            continue
        k.strip([corner(b, 2.36, 8.28), corner(a, 2.36, 8.28), corner(a, 1.78, 8.90), corner(b, 1.78, 8.90)], roof, "painted", start=i * 2.1)
        k.strip([corner(b, 1.78, 8.90), corner(a, 1.78, 8.90), corner(a, 0.05, 12.60), corner(b, 0.05, 12.60)], roof, "painted", start=i * 2.1 + 9, stretch=True)
    br = p["brass"].uv()
    for i in range(0 if far else 4):
        a, b = i * 90, i * 90 + 90
        k.quad([corner(b, 0.12, 12.40), corner(a, 0.12, 12.40), corner(a, 0.01, 13.10), corner(b, 0.01, 13.10)], br)


def roofs(k, p, far):
    roof, sc, ev = p["roof"], p["scales"], p["eaves"]
    X0, X1, Z0, Z1 = BW - 0.45, BE + 0.45, BN - 0.45, BS + 0.45
    mx = (BW + BE) / 2
    one = dict(stretch=far)
    k.strip([(X0, EAVE, Z0), (X0, EAVE, Z1), (mx, RIDGE, Z1), (mx, RIDGE, Z0)], roof, "painted", slide=7.2, **one)
    k.strip([(X1, EAVE, Z1), (X1, EAVE, Z0), (mx, RIDGE, Z0), (mx, RIDGE, Z1)], roof, "painted", slide=7.2, start=16, **one)
    # the cross gable, over the bay
    A0, A1, C0, C1, top = mx - 4.85, mx + 4.85, 0.2 - 3.1, 0.2 + 3.1, EAVE + 3.35
    k.strip([(A0, EAVE, C1), (A1, EAVE, C1), (A1, top, 0.2), (A0, top, 0.2)], roof, "painted", slide=7.2, start=5, **one)
    k.strip([(A1, EAVE, C0), (A0, EAVE, C0), (A0, top, 0.2), (A1, top, 0.2)], roof, "painted", slide=7.2, start=23, **one)
    # the four gable ends, in scales, a painted bargeboard up each edge
    for j, (a, b, c) in enumerate((((X0, EAVE, Z1), (X1, EAVE, Z1), (mx, RIDGE, Z1)), ((X1, EAVE, Z0), (X0, EAVE, Z0), (mx, RIDGE, Z0)),
                                   ((A0, EAVE, C0), (A0, EAVE, C1), (A0, top, 0.2)), ((A1, EAVE, C1), (A1, EAVE, C0), (A1, top, 0.2)))):
        a, b, c = np.array(a), np.array(b), np.array(c)
        e = (b - a) / np.linalg.norm(b - a) * 0.02
        k.strip([a, b, c + e, c - e], sc, slide=3.1, start=j * 5.7, **one)
        if far and j:
            continue
        n = np.cross(b - a, c - a)
        n = n / np.linalg.norm(n) * 0.03
        drop = np.array([0, 0.42, 0])
        foot = (b - a) * 0.5 * 0.42 / (c - a)[1]                                  # where the board's lower edge meets the eaves
        q = len(k.quads)
        k.quad([a + n + foot, c + n - drop, c + n, a + n], ev.uv(0, 0, 3.0, 0.36))
        k.quad([c + n - drop, b + n - foot, b + n, c + n], ev.uv(0, 0, 3.0, 0.36))
        k.thin.update((q, q + 1))
    k.plate("south", -1.575, 0.325, 7.50, 9.25, Z1, p["attic"].uv())
    k.plate("west", -0.75, 1.15, 7.45, 9.20, A0, p["attic"].uv())
    k.plate("east", -0.75, 1.15, 7.45, 9.20, A1, p["attic"].uv())
    if not far:
        k.plate("north", mx - 0.95, mx + 0.95, 7.50, 9.25, Z0, p["attic"].uv())
    t = p["trim"].uv()
    if far:
        k.down(X0, X1, BS, Z1, EAVE, t)
        k.down(X0, X1, Z0, BN, EAVE, t)
        k.down(A0, BW, BN, BS, EAVE, t)
        k.down(BE, A1, BN, BS, EAVE, t)
    else:
        k.down(X0, X1, BS, Z1, EAVE, t)
        k.down(X0, X1, Z0, BN, EAVE, t)
        k.down(A0, BW, BN, BS, EAVE, t)
        k.down(BE, A1, BN, BS, EAVE, t)
        for way, a0, a1, at in (("south", BW, 1.9, BS), ("north", BW, BE, BN), ("east", BN, 3.2, BE)):
            mid = (a0 + a1) / 2
            for x0, x1 in ((a0, mid), (mid, a1)):
                k.plate(way, x0, x1, EAVE - 0.36, EAVE, at, ev.uv(0, 0, 3.0, 0.36), proud=0.05)
        k.plate("west", BN, BZ0, EAVE - 0.36, EAVE, BW, ev.uv(0, 0, 3.0, 0.36), proud=0.05)
        k.plate("west", BZ1, BS, EAVE - 0.36, EAVE, BW, ev.uv(0, 0, 2.4, 0.36), proud=0.05)
        for x, z, ways in ((BW, BS, "WS"), (BW, BN, "WN"), (BE, BN, "EN")):        # corner boards
            for w in ways:
                if w in "SN":
                    a = (x, x + 0.16) if x < 0 else (x - 0.16, x)
                    k.plate({"S": "south", "N": "north"}[w], a[0], a[1], FLOOR, EAVE - 0.3, z, t)
                else:
                    a = (z, z + 0.16) if z < 0 else (z - 0.16, z)
                    k.plate({"E": "east", "W": "west"}[w], a[0], a[1], FLOOR, EAVE - 0.3, x, t)
        for way, a0, a1, at in (("west", BZ0, BZ1, BAY), ("north", BAY, BW, BZ0), ("south", BAY, BW, BZ1)):
            k.plate(way, a0, a1, 3.76, 4.06, at, ev.uv(0, 0, 3.0 * (a1 - a0) / 3.4, 0.36))
    # the bay's own roof
    x0, z0, z1 = BAY - 0.18, BZ0 - 0.16, BZ1 + 0.16
    k.strip([(x0, 6.98, z0), (x0, 6.98, z1), (BW, 7.50, z1), (BW, 7.50, z0)], roof, "painted", start=3)
    if not far:
        k.west(z0, z1, 6.82, 6.98, x0, ev.uv(0, 0.0, 3.0, 0.2))
        k.quad([(x0, 6.82, z1), (BW, 6.82, z1), (BW, 7.50, z1), (x0, 6.98, z1)], p["trim"].uv())
        k.quad([(BW, 6.82, z0), (x0, 6.82, z0), (x0, 6.98, z0), (BW, 7.50, z0)], p["trim"].uv())
        k.down(x0, BW, z0, z1, 6.82, p["trim"].uv())
    # the chimney
    c = p["chimney"]
    k.box(-3.33, -2.37, 8.2, 12.0, -2.88, -1.92, c.uv(), "NSEW")
    if not far:
        k.box(-3.42, -2.28, 11.95, 12.31, -2.97, -1.83, c.uv(0, 1.9, 1.0, 2.26), "NSEWD")
        k.up(-3.42, -2.28, -2.97, -1.83, 12.31, p["dark"].uv())


def porch(k, p, far):
    st, lat, deck, roof, tr = p["stone"], p["lattice"], p["deck"], p["roof"], p["trim"].uv()
    # what the house stands on
    for way, a0, a1, at in (("north", BW, BE, BN), ("west", BN, BZ0, BW), ("west", BZ1, BS, BW), ("west", BZ0, BZ1, BAY), ("east", BN, PN, BE),
                            ("north", BAY, BW, BZ0), ("south", BAY, BW, BZ1))[:5 if far else 7]:
        n = 1 if far else max(1, round((a1 - a0) / 3.4))
        for i in range(n):
            b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            getattr(k, way)(b0, b1, -0.45, FLOOR, at + (0.06 if way in ("south", "east") else -0.06), st.uv(0, 0, min(2.8, b1 - b0), 1.17))
    # the porch: skirt, deck, steps
    W0, S1, E1, N0 = -4.98, PS + 0.03, PE + 0.03, PN - 0.03
    xs = [W0, -2.17, -0.03, 2.9, E1]
    for a, b in ((xs[0], xs[1]), (xs[2], xs[3]), (xs[3], xs[4])):
        k.south(a, b, -0.26, DECK, S1, lat.uv(0, 0, b - a, 1.0))
    for a, b in ((N0, 3.5), (3.5, S1)):
        k.east(a, b, -0.26, DECK, E1, lat.uv(0, 0, 3.2, 1.0))
    if far:
        k.up(W0, E1, BS, S1, DECK, deck.uv())
        k.quad([(-2.2, 0, 8.44), (0, 0, 8.44), (0, FLOOR, S1), (-2.2, FLOOR, S1)], p["step"].uv())
    else:
        k.west(BS, S1, -0.26, DECK, W0, lat.uv(0, 0, 2.03, 1.0))
        k.north(BE, E1, -0.26, DECK, N0, lat.uv(0, 0, 1.98, 1.0))
        for i in range(4):
            a, b = W0 + (E1 - W0) * i / 4, W0 + (E1 - W0) * (i + 1) / 4
            uv = deck.uv()
            k.up(a, b, BS, S1, DECK, flip(uv) if i % 2 else uv)
        for a, b in ((N0, 2.4), (2.4, BS)):
            k.up(BE, E1, a, b, DECK, deck.uv())
        for i in range(4):
            y, z = FLOOR - 0.18 * i, PS + 0.26 * i
            k.up(-2.2, 0.0, z, z + 0.26, y, p["step"].uv(0, 0.06, 2.2, 0.17), tint=1.0)
            k.south(-2.2, 0.0, y - 0.18, y, z + 0.26, p["step"].uv())
        for x in (-2.26, 0.06):
            k.box(x - 0.09, x + 0.09, 0, 0.88, PS, PS + 1.04, tr, "SEWU")
    # posts, rails, the beam with its spindles, brackets
    col = p["column"].uv()
    fz, ez = PS - 0.16, PE - 0.16
    front, side = (-4.75, -2.25, 0.05, 2.85, ez), (4.60, 2.10, PN + 0.16)
    posts = [(x, fz) for x in front] + [(ez, z) for z in side]
    for x, z in posts:
        k.box(x - 0.09, x + 0.09, DECK, 3.42, z - 0.09, z + 0.09, col, "S" if far and z == fz and x != ez else "E" if far else "NSEW")
    rl = p["rail"]
    segs = [("x", -4.66, -2.34, fz), ("x", 0.14, 2.76, fz), ("x", 2.94, ez - 0.09, fz), ("z", 4.69, fz - 0.09, ez), ("z", 2.19, 4.51, ez), ("z", PN + 0.25, 2.01, ez)]
    if not far:
        segs += [("z", BS, fz - 0.09, -4.75), ("x", BE, ez - 0.09, PN + 0.16)]
    for axis, a, b, at in segs:
        uv = rl.uv(0, 0, min(2.4, b - a), 0.86)
        out, into, cap = (k.south, k.north, (a, b, at - 0.05, at + 0.05)) if axis == "x" else (k.east, k.west, (at - 0.05, at + 0.05, a, b))
        out(a, b, DECK, 1.60, at + 0.04, uv)
        if not far:
            into(a, b, DECK, 1.60, at - 0.04, uv)
            k.up(*cap, 1.605, tr)
    fr = p["frieze"]
    y0, y1 = 3.36, 3.80
    for a, b in ((-4.96, -1.35), (-1.35, 2.2), (2.2, PE)) if not far else ((-4.96, PE),):
        k.south(a, b, y0, y1, fz + 0.10, fr.uv())
        if not far:
            k.north(a, b, y0, y1, fz - 0.10, fr.uv())
    for a, b in ((PN, 3.5), (3.5, PS - 0.06)) if not far else ((PN, PS),):
        k.east(a, b, y0, y1, ez + 0.10, fr.uv())
        if not far:
            k.west(a, min(b, fz), y0, y1, ez - 0.10, fr.uv())
    if not far:
        k.down(-4.96, PE, fz - 0.10, fz + 0.10, y0, tr)
        k.down(ez - 0.10, ez + 0.10, PN, fz, y0, tr)
        k.west(fz - 0.10, fz + 0.10, y0, y1, -4.96, tr)
        k.north(ez - 0.10, ez + 0.10, y0, y1, PN, tr)
        ac = p["accent"].uv()
        for i, x in enumerate(front):
            for s in (-1, 1):
                if (i == 0 and s < 0) or (i == 4 and s > 0):
                    continue
                q = [(x + s * 0.09, 2.92, fz), (x + s * 0.13, 2.92, fz), (x + s * 0.52, y0, fz), (x + s * 0.09, y0, fz)]
                k.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], ac)
                k.quad([q[1], q[0], q[3], q[2]] if s > 0 else q, ac)
        for i, z in enumerate((fz,) + side):
            for s in (-1, 1):
                if (i == 0 and s > 0) or (i == 3 and s < 0):
                    continue
                q = [(ez, 2.92, z + s * 0.09), (ez, 2.92, z + s * 0.13), (ez, y0, z + s * 0.52), (ez, y0, z + s * 0.09)]
                k.quad(q, ac)
                k.quad([q[1], q[0], q[3], q[2]], ac)
    # its roof, and the blue ceiling that keeps the wasps off
    X0, X1, Z1, Z0 = -5.05, PE + 0.22, PS + 0.22, PN - 0.22
    k.strip([(X0, 3.88, Z1), (X1, 3.88, Z1), (BE, 4.42, BS), (X0, 4.42, BS)], roof, "painted", start=2)
    k.strip([(X1, 3.88, Z1), (X1, 3.88, Z0), (BE, 4.42, Z0), (BE, 4.42, BS)], roof, "painted", start=13)
    k.south(X0, X1, 3.72, 3.88, Z1, tr)
    k.east(Z0, Z1, 3.72, 3.88, X1, tr)
    if not far:
        k.strip([(X0, 3.72, BS), (X0, 3.72, Z1), (X0, 3.88, Z1), (X0, 4.42, BS)], p["scales"])
        k.strip([(X1, 3.72, Z0), (BE, 3.72, Z0), (BE, 4.42, Z0), (X1, 3.88, Z0)], p["scales"])
        c = p["ceiling"].uv()
        for i in range(3):
            a, b = X0 + (X1 - X0) * i / 3, X0 + (X1 - X0) * (i + 1) / 3
            k.down(a, b, BS, Z1, 3.72, flip(c) if i % 2 else c)
        k.down(BE, X1, Z0, 2.4, 3.72, c)
        k.down(BE, X1, 2.4, BS, 3.72, flip(c))
    # the back stoop
    if far:
        k.box(-0.14, 2.34, 0, DECK, BN - 1.43, BN, st.uv(0, 0, 2.5, 0.8), "NE")
        k.quad([(2.35, 3.30, BN - 1.55), (-0.15, 3.30, BN - 1.55), (-0.15, 3.82, BN), (2.35, 3.82, BN)], roof.uv(0, 0, 2.5, 1.6))
        return
    k.box(-0.14, 2.34, 0, DECK, BN - 1.43, BN, st.uv(0, 0, 2.5, 0.8), "NEW")
    k.up(-0.14, 2.34, BN - 1.43, BN, DECK, deck.uv(0, 0, 2.4, 1.4))
    for i in range(4):
        y, z = FLOOR - 0.18 * i, BN - 1.40 - 0.24 * i
        k.up(0.3, 1.9, z - 0.24, z, y, p["step"].uv(0, 0.06, 1.6, 0.17))
        k.north(0.3, 1.9, y - 0.18, y, z - 0.24, p["step"].uv(0, 0, 1.6, 0.18))
        k.east(z - 0.24, z, 0, y, 1.9, p["ground"].uv())
        k.west(z - 0.24, z, 0, y, 0.3, p["ground"].uv())
    for x in (0.05, 2.15):
        k.box(x - 0.09, x + 0.09, DECK, 3.26, BN - 1.37, BN - 1.19, col, "NSEW")
    a, b, z = -0.15, 2.35, BN - 1.55
    k.strip([(b, 3.38, z), (a, 3.38, z), (a, 3.82, BN), (b, 3.82, BN)], roof, "painted")
    k.north(a, b, 3.22, 3.38, z, tr)
    k.quad([(b, 3.22, BN), (b, 3.22, z), (b, 3.38, z), (b, 3.82, BN)][::1], tr)
    k.quad([(a, 3.22, z), (a, 3.22, BN), (a, 3.82, BN), (a, 3.38, z)], tr)
    k.down(a, b, z, BN, 3.22, p["ceiling"].uv(0, 0, 2.5, 1.5))


def doors(k, p):
    """The two open doorways: casing, jambs, transom, and the leaves folded back."""
    tr, lf, t = p["trim"].uv(), p["door"].uv(), 0.24
    k.plate("south", -1.85, -0.35, 3.02, 3.57, BS, p["transom"].uv(), proud=0.05)
    k.plate("south", -1.85, -1.70, DECK, 3.02, BS, tr, proud=0.05)
    k.plate("south", -0.50, -0.35, DECK, 3.02, BS, tr, proud=0.05)
    k.plate("north", 0.44, 0.575, DECK, 2.92, BN, tr, proud=0.05)
    k.plate("north", 1.625, 1.76, DECK, 2.92, BN, tr, proud=0.05)
    k.plate("north", 0.44, 1.76, 2.92, 3.12, BN, tr, proud=0.05)
    for x0, x1, z0, z1, top in ((-1.70, -0.50, BS - t, BS + 0.05, 3.02), (0.575, 1.625, BN - 0.05, BN + t, 2.92)):
        k.east(z0, z1, DECK, top, x0, tr)
        k.west(z0, z1, DECK, top, x1, tr)
        k.down(x0, x1, z0, z1, top, tr)
        k.up(x0, x1, z0, z1, DECK + 0.003, p["step"].uv())
    for x, z0, z1, h in ((-1.62, 4.07, 5.13, 3.00), (1.56, -6.54, -5.58, 2.90)):
        k.east(z0, z1, DECK, h, x + 0.03, lf)
        k.west(z0, z1, DECK, h, x - 0.03, flip(lf))
        (k.north if z0 > 0 else k.south)(x - 0.03, x + 0.03, DECK, h, z0 if z0 > 0 else z1, p["door"].uv(0.0, 0.2, 0.05, 1.0))


def inside(k, p):
    """The parlour in front, the kitchen behind, as wide and as high as today's."""
    k.start_inside()
    X0, X1, Z0, Z1, y0, mid = BW + 0.24, BE - 0.24, BN + 0.24, BS - 0.24, 0.748, -1.60

    def paper(way, a0, a1, at, room, lo=y0, hi=CEIL):
        r = p[room]
        n = max(1, round((a1 - a0) / 3.0))
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            w = min(3.0, b - a)
            uv = r.uv(0, lo - y0, w, hi - y0)
            getattr(k, way)(a, b, lo, hi, at, flip(uv) if i % 2 else uv)
    a, b = mid - 0.09, mid + 0.09
    paper("north", X0, -1.70, Z1, "paper")
    paper("north", -1.70, -0.50, Z1, "paper", 3.02)
    paper("north", -0.50, 1.70, Z1, "paper")
    paper("south", X0, 0.575, Z0, "kitchen")
    paper("south", 0.575, 1.625, Z0, "kitchen", 2.92)
    paper("south", 1.625, X1, Z0, "kitchen")
    paper("west", b, 3.1, X1, "paper")
    paper("west", Z0, a, X1, "kitchen")
    paper("east", BZ1, Z1, X0, "paper")
    paper("east", b, -1.40, X0, "paper")
    paper("east", Z0, a, X0, "kitchen")
    paper("south", X0, -0.40, b, "paper")
    paper("south", 1.60, X1, b, "paper")
    paper("south", -0.40, 1.60, b, "paper", 3.12)
    paper("north", X0, -0.40, a, "kitchen")
    paper("north", 1.60, X1, a, "kitchen")
    paper("north", -0.40, 1.60, a, "kitchen", 3.12)
    tr = p["trim"].uv()
    k.east(a, b, y0, 3.12, -0.40, tr)
    k.west(a, b, y0, 3.12, 1.60, tr)
    k.down(-0.40, 1.60, a, b, 3.12, tr)
    # the bay's alcove
    paper("east", BZ0 + 0.22, BZ1 - 0.22, BAY + 0.22, "paper")
    paper("south", BAY + 0.22, X0, BZ0 + 0.22, "paper")
    paper("north", BAY + 0.22, X0, BZ1 - 0.22, "paper")
    k.down(BAY + 0.22, X0, BZ0, BZ1, CEIL, tr)
    k.up(BAY + 0.22, X0, BZ0, BZ1, y0, p["floor"].uv(0, 0, 0.9, 2.4))
    k.north(X0 - 0.01, X0, y0, CEIL, BZ1 - 0.22, tr)
    # the turret's back, bulging into the corner of the parlour
    cs = [corner(d, TR, y0) for d in (142.5, 187.5, 232.5, 277.5)]
    cs[0] = between(cs[0], cs[1], (Z1 - cs[0][2]) / (cs[1][2] - cs[0][2]))
    for i in range(3):
        q, r = cs[i], cs[i + 1]
        k.quad([r, q, (q[0], CEIL, q[2]), (r[0], CEIL, r[2])], p["paper"].uv(0, 0, 1.48, 2.89))
    # floors and ceiling
    nx, nz = 3, 5
    for i in range(nx):
        for j in range(nz):
            x, z, dx, dz = X0 + (X1 - X0) * i / nx, Z0 + (Z1 - Z0) * j / nz, (X1 - X0) / nx, (Z1 - Z0) / nz
            uv = p["floor"].uv()
            k.up(x, x + dx, z, z + dz, y0, flip(uv) if (i + j) % 2 else uv)
    for z, w in ((Z0, a), (b, Z1)):
        for i in range(2):
            k.down(X0 + (X1 - X0) * i / 2, X0 + (X1 - X0) * (i + 1) / 2, z, w, CEIL, tr)
    # the chimney breast, and daylight in the windows
    h = p["hearth"]
    k.box(X0, X0 + 0.52, y0, CEIL, 2.30, 4.10, h.uv(0, 1.0, 0.40, 2.4), "ENS", uvs={"E": h.uv()})
    k.box(X0 + 0.02, X0 + 0.66, 2.14, 2.26, 2.18, 4.22, p["dark"].uv(), "ENSUD", uvs={s: h.uv(0, 1.37, 1.8, 1.50) for s in "ENSU"})
    lit = p["lit"].uv()
    for way, c, w, at in (("north", -3.25, 1.3, Z1), ("south", -2.40, 1.3, Z0), ("east", -4.40, 1.3, X0), ("west", 1.10, 1.3, X1), ("west", -2.60, 1.3, X1),
                          ("west", -5.20, 1.3, X1), ("east", 0.20, 1.6, BAY + 0.22)):
        k.plate(way, c - w / 2, c + w / 2, 1.38, 3.32, at, lit)


def indoors(q):
    x, y, z = q
    if y < 3.70 and y > 0.70 and ((BW + 0.2 < x < BE - 0.2 and BN + 0.2 < z < BS - 0.2) or (BAY + 0.1 < x < BW + 0.3 and BZ0 < z < BZ1)):
        return 1.10 + 0.14 * float(ramp(np.float32(z), 2.0, 5.0)) + 0.10 * float(ramp(np.float32(-z), 4.0, 6.6))
    return None


def weather(q, n):
    """Paler toward the south and the top, a green tinge low on the north side."""
    x, y, z = q
    if n[2] < -0.7 and y < 2.2:
        return (0.94, 0.98, 0.92)
    a = 0.96 + 0.04 * float(np.sin(x * 0.7 + z * 0.5 + y * 0.4))
    return (a, a, a * 0.99)


def model(s, p, far):
    k = Skin(s)
    walls(k, p, far)
    turret(k, p, far)
    roofs(k, p, far)
    porch(k, p, far)
    if not far:
        doors(k, p)
        inside(k, p)
    k.bake(strength=0.28 if far else 0.62, inside=None if far else indoors, tint_at=weather, inset=1.5 if far else 0.7)
    return k


def one_role(k):
    k.quads = [(pts, uv, t, "painted") for pts, uv, t, _ in k.quads]
    return k


def build(only=None):
    import kit_victorian_frame as today
    import oc_build as oc
    root = os.path.dirname(HERE)
    for tail, st in STYLES.items():
        if only is not None and tail not in only:
            continue
        name = NAME + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")
        solid = op.borrow_solid(today, name)
        s, p = paint(st, png)
        k = one_role(model(s, p, False))
        k.make(name, png, part="outside")
        k.make("inside", png, part="inside")
        solid.name = "solid-colonly"
        print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
        op.export_painted(name, root, "The painted frame Victorian. One role, `painted`, on one 1024 x 640 image, its walls in their own colour, so a block does not tint it; "
                          "the rooms are a part of their own, `inside`. Same solid shape as kit_victorian_frame.")
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        k = one_role(model(s, p, True))
        k.make(name + "_far", small)
        op.export_painted(name + "_far", root, "The painted frame Victorian from far off: the same image a quarter the size, one surface. No solid shape.")
        oc.reset()


if __name__ == "__main__":
    build(os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None)
