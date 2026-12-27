"""The painted twin of oxgate_office_block_1920s: the Fifth Street Building, eight floors round a light court, 30 x 36 m.

Run with:  python3 art/build.py oxgate_office_block_1920s_painted
Writes mods/base/models/oxgate_office_block_1920s_painted.glb, its image, guide and record in art/data/, and a far copy, _far.

Real shape: the U, the cornice, the marquee, the sunk shop windows, the two open doorways, the doors, desk and penthouse.
Paint: the stone and brick, every upper window, the cornice's brackets, the lifts, the tenants' board. Same footprint, doors,
floor and solid shape as today's. What shows in the windows follows docs/towns/oxgate_slice.md: lawyers on three and four,
court reporters on five, claims on six, seven to let, an architect on eight; a campaign office in the corner shop.
The boards over the shops and the door are left blank for the signs. The lobby is a part of its own, `hall`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
from oc_game import wall_pieces
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, borrow_solid, export_painted, flip, mix, ramp
from oxgate_bank_tower_painted import deck
from oxgate_courthouse_painted import Side, flat

NAME = "oxgate_office_block_1920s_painted"
PNG = os.path.join(HERE, "data", NAME + "_sheet.png")

LIME, LIGHT, DEEP = "#d9ccb2", "#ece2cb", "#a39478"
BRICK, BRICK_NEW, BRONZE, GOLD = "#a3573c", "#b8714f", "#3a3a33", "#c79a45"
OAK, PLASTER, GREEN, NAVY, RED = "#7c5332", "#e8dfc9", "#3f5b4c", "#2c3f63", "#a8392e"

HW, HD = 15.0, 18.0
Y0, BELT, CORNICE, TOP = 0.04, 8.09, 28.80, 31.38
SHAFT = 8.40
FL, CE = 0.07, 4.43
BASE = BELT - Y0                                                # how tall the painted street floors are
CELL, HALF = 6.4, 10.2                                          # an office bay: wider than any it fills; three floors


class Wall(Side):
    """A side of the building, or of the light court, whose face is `deep` from the middle (less than nothing: beyond it)."""

    def __init__(self, k, way, wide, deep):
        self.k, self.way, self.wide, self.deep = k, way, wide, deep


# ------------------------------------------------------------------ paint
def rustic(r):
    r.blocks(LIME, 1.25, 0.575, 0.060, DEEP, vary=0.024, tints=[mix(LIME, "#b79f78", 0.25), mix(LIME, "#ffffff", 0.18)], chance=0.30, lip=0.07)
    r.mottle(1.8, 1.2, 0.07)


def surround(r, x0, y0, x1, y1, w=0.22):
    r.fill(LIGHT, r.box(x0 - w, y0 - 0.10, x1 + w, y1 + w))
    r.raised(x0 - w, y0 - 0.10, x1 + w, y1 + w, 0.05)


def shopfront(r, cx, w, y0, y1, show):
    """A plate-glass window in bronze, with what the shop has put in it."""
    x0, x1 = cx - w / 2, cx + w / 2
    surround(r, x0, y0, x1, y1)
    r.fill(BRONZE, r.box(x0, y0, x1, y1))
    n = 3
    s = (w - 0.10 * (n + 1)) / n
    for i in range(n):
        a = x0 + 0.10 + i * (s + 0.10)
        op.pane(r, a, y0 + 0.42, a + s, y1 - 0.86, seed_x=i * 1.7 + cx, warm=0.45)
        op.pane(r, a, y1 - 0.76, a + s, y1 - 0.10, seed_x=i + cx, warm=0.25)
        f = ((r.X - a) / 0.20) % 1.0                                              # ribbed glass over the bar
        r.light(r.box(a, y1 - 0.76, a + s, y1 - 0.10) * ramp(np.abs(f - 0.5), 0.2, 0.5), "#cfe6e6", 0.22)
    r.fill(mix(BRONZE, "#8a7a55", 0.5), r.box(x0, y0, x1, y0 + 0.36))
    for i in range(n):
        a = x0 + 0.10 + i * (s + 0.10)
        r.raised(a, y0 + 0.06, a + s, y0 + 0.31, 0.03, sunk=True)
    g0, g1 = y0 + 0.42, y1 - 0.86
    if show == "vote":                                                           # the campaign office: bunting, and one face nobody has filled in yet
        for i in range(n):
            a = x0 + 0.10 + i * (s + 0.10)
            for j in range(5):
                c = a + s * (j + 0.5) / 5
                r.fill((RED, "#efe6d0", NAVY)[(i * 5 + j) % 3], r.oval(c, g1, s / 9.4, 0.34) * (r.Y < g1))
        for j, (dx, h) in enumerate(((-1.95, 1.20), (0.0, 1.45), (1.95, 1.20)) if w > 5 else ((-0.85, 1.05), (0.85, 1.05))):
            r.fill("#efe6d0", r.box(cx + dx - 0.52, g0 + 0.12, cx + dx + 0.52, g0 + 0.12 + h))
            r.fill((NAVY, RED, NAVY)[j], r.box(cx + dx - 0.47, g0 + 0.17, cx + dx + 0.47, g0 + 0.60))
            r.letters("VOTE", cx + dx, g0 + 0.24, 0.27, "#f6efdc", thick=0.26, thin=0.18, serif=False, gap=0.16, squeeze=0.8)
            r.fill(mix("#efe6d0", NAVY, 0.45), r.oval(cx + dx, g0 + 0.98, 0.19, 0.23) + r.box(cx + dx - 0.33, g0 + 0.60, cx + dx + 0.33, g0 + 0.76))
    elif show == "homes":                                                        # Aldridge Properties: cards of what is to let
        for i in range(n):
            a = x0 + 0.10 + i * (s + 0.10)
            for j in range(4):
                for q in range(2):
                    if (i * 8 + j * 2 + q) % 7 == 5:
                        continue
                    cx0, cy0 = a + 0.16 + j * (s - 0.2) / 4, g0 + 0.55 + q * 0.62
                    r.fill("#efe7d2", r.box(cx0, cy0, cx0 + 0.34, cy0 + 0.46))
                    r.fill(("#7f9a76", "#a87a5c", "#8a98a8")[(i + j + q) % 3], r.box(cx0 + 0.04, cy0 + 0.19, cx0 + 0.30, cy0 + 0.41))
                    r.shade(r.box(cx0 + 0.05, cy0 + 0.06, cx0 + 0.27, cy0 + 0.10), SOOT, 0.7)
    elif show == "desk":                                                         # the phone bank: folding tables, a lamp, a heap of leaflets
        for i in range(n):
            a = x0 + 0.10 + i * (s + 0.10)
            r.fill("#8d7350", r.box(a, g0 + 0.36, a + s, g0 + 0.44))
            r.shade(r.box(a, g0, a + s, g0 + 0.36), NIGHT, 0.6)
            for q in range(3):
                r.fill(("#efe6d0", RED, NAVY)[(q + i) % 3], r.box(a + 0.2 + q * 0.5, g0 + 0.44, a + 0.5 + q * 0.5, g0 + 0.56 + 0.08 * ((q + i) % 3)))
    else:                                                                        # blinds, let down to three heights
        for i in range(n):
            a = x0 + 0.10 + i * (s + 0.10)
            b = g1 - (g1 - g0) * (0.35, 0.8, 0.55)[i]
            r.fill("#cdbb92", r.box(a, b, a + s, g1))
            f = (r.Y / 0.10) % 1.0
            r.shade(r.box(a, b, a + s, g1) * (1 - ramp(f, 0.0, 0.5)), "#5a4a30", 0.55)
    m = r.box(x0, y0, x1, y1)
    r.shade(m * ramp(r.Y, y1 - 0.45, y1), NIGHT, 0.55)
    r.fill(LIGHT, r.box(x0 - 0.26, y0 - 0.16, x1 + 0.26, y0))
    r.shade(r.box(x0 - 0.26, y0 - 0.16, x1 + 0.26, y0 - 0.11), STAIN, 0.6)


def mezzanine(r, cx, w, blinds, gilt=""):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, 5.06, 7.41
    surround(r, x0, y0, x1, y1, 0.18)
    op.window(r, x0, y0, x1, y1, blinds, frame=BRONZE, trim=None, runs=True, seed_x=cx)
    if gilt:
        r.letters(gilt, cx, y0 + 0.62, 0.30, "#e6bd5e", thick=0.22, thin=0.14, serif=False, gap=0.24)


def street_front(sheet):
    """The two street floors, Main side, in one piece: 30 m."""
    r = sheet.place(960, 258, 2 * HW, BASE, name="main street front lower two floors")
    rustic(r)
    c = HW
    shopfront(r, c - 9.5, 6.2, 0.50, 4.06, "homes")
    shopfront(r, c + 9.5, 6.2, 0.50, 4.06, "vote")
    for s in (-1, 1):                                                             # lintel the sign board sits on
        r.fill(LIGHT, r.box(c + s * 9.5 - 3.1, 4.16, c + s * 9.5 + 3.1, 4.90))
        r.raised(c + s * 9.5 - 3.1, 4.16, c + s * 9.5 + 3.1, 4.90, 0.05, sunk=True)
    mezzanine(r, c - 9.5, 5.4, (0.2, 0.0, 0.45, 0.3), "ALDRIDGE")
    mezzanine(r, c + 9.5, 5.4, (0.0, 0.6, 0.0, 0.25))
    # the way in: two piers, a stone hood, bronze and lamplight round the open door
    r.fill(LIGHT, r.box(c - 2.55, 0, c + 2.55, 4.72))
    for s in (-1, 1):
        a = c + s * 2.05
        r.raised(a - 0.38, 0.55, a + 0.38, 3.05, 0.06, sunk=True)
        r.fill(BRONZE, r.box(a - 0.11, 1.75, a + 0.11, 2.45))                      # a lantern on each pier
        r.fill("#f8dfa0", r.box(a - 0.07, 1.82, a + 0.07, 2.38))
        r.light(r.oval(a, 2.1, 0.55, 0.8, 0.9), "#ffd98a", 0.35)
        r.fill(mix(LIGHT, STAIN, 0.35), r.box(a - 0.46, 0, a + 0.46, 0.42))
    r.fill(BRONZE, r.box(c - 1.50, 0, c + 1.50, 3.40))
    r.fill(NIGHT, r.box(c - 1.20, 0, c + 1.20, 2.80))
    for i in range(4):
        op.pane(r, c - 1.40 + i * 0.71, 2.90, c - 0.75 + i * 0.71, 3.32, warm=0.8)
    r.fill(GOLD, r.box(c - 1.50, 2.82, c + 1.50, 2.87))
    r.shade(r.box(c - 2.4, 2.75, c + 2.4, 3.25) * ramp(r.Y, 2.6, 3.25), NIGHT, 0.45)
    r.fill(LIGHT, r.box(c - 2.75, 4.50, c + 2.75, 4.86))                           # the hood
    r.light(r.box(c - 2.75, 4.76, c + 2.75, 4.86), alpha=0.5)
    r.shade(r.box(c - 2.75, 4.36, c + 2.75, 4.50), SOOT, 0.6)
    r.fill(mix(LIME, STAIN, 0.2), r.box(c - 0.75, 3.78, c + 0.75, 4.28))
    r.raised(c - 0.75, 3.78, c + 0.75, 4.28, 0.04, sunk=True)
    r.letters("1926", c, 3.88, 0.30, "#5c4c36", thick=0.2, thin=0.14)
    mezzanine(r, c, 4.2, (0.3, 0.3, 0.0))
    for x in (0.0, 2 * HW - 0.9):                                                  # corner piers
        for i in range(7):
            r.fill(mix(LIGHT, LIME, 0.3 + 0.3 * float(r.rng.random())), r.box(x, i * 1.15 + 0.03, x + 0.9, i * 1.15 + 1.12))
            r.raised(x, i * 1.15 + 0.03, x + 0.9, i * 1.15 + 1.12, 0.06, a=0.45)
    op.weather(r, top=0.40, foot=0.45, runs=16)
    return r


def side_bay(sheet, kind):
    """A bay of the Fifth Street side: shop window below, offices above."""
    r = sheet.place(272, 258, 8.5, BASE, name=("side street bay with leaflets", "side street bay with blinds")[kind])
    rustic(r)
    shopfront(r, 4.25, 5.6, 0.50, 4.06, ("desk", "blinds")[kind])
    r.fill(LIGHT, r.box(1.45, 4.16, 7.05, 4.90))
    r.raised(1.45, 4.16, 7.05, 4.90, 0.05, sunk=True)
    mezzanine(r, 4.25, 5.0, ((0.0, 0.35, 0.35), (0.7, 0.0, 0.2))[kind])
    op.weather(r, top=0.40, foot=0.45, runs=5)
    return r


def corner_bay(sheet):
    """The corner shop's own door, 1.4 x 2.35 m and open, 7 m from the corner."""
    r = sheet.place(312, 258, 9.75, BASE, name="corner shop door the dark part is the opening")
    rustic(r)
    shopfront(r, 3.35, 3.4, 0.50, 3.10, "vote")
    r.fill(LIGHT, r.box(6.05, 0, 7.95, 3.20))
    r.raised(6.05, 0, 7.95, 3.20, 0.05)
    r.fill(BRONZE, r.box(6.20, 0, 7.80, 3.02))
    r.fill(NIGHT, r.box(6.30, 0, 7.70, 2.35))
    op.pane(r, 6.28, 2.46, 7.72, 2.94, warm=0.7)
    r.fill(LIGHT, r.box(5.90, 3.20, 8.10, 3.44))
    r.shade(r.box(5.90, 3.08, 8.10, 3.20), SOOT, 0.6)
    r.fill("#efe6d0", r.box(8.35, 1.05, 9.15, 2.25))                               # a bill pasted by the door, and the ghost of the last one
    r.fill(NAVY, r.box(8.40, 1.10, 9.10, 1.50))
    r.letters("VOTE", 8.75, 1.18, 0.23, "#f6efdc", thick=0.26, thin=0.18, serif=False, gap=0.14, squeeze=0.75)
    r.fill(mix("#efe6d0", RED, 0.6), r.oval(8.75, 1.86, 0.20, 0.25))
    mezzanine(r, 7.0, 4.4, (0.0, 0.5, 0.15))
    for i in range(7):
        r.fill(mix(LIGHT, LIME, 0.3 + 0.3 * float(r.rng.random())), r.box(0, i * 1.15 + 0.03, 0.9, i * 1.15 + 1.12))
        r.raised(0, i * 1.15 + 0.03, 0.9, i * 1.15 + 1.12, 0.06, a=0.45)
    op.weather(r, top=0.40, foot=0.45, runs=6)
    return r


def back_bay(sheet, kind):
    """The alley sides: cheaper stone, a wired window high up, an old opening filled with brick."""
    r = sheet.place(160, 160, 8.0, BASE, name=("alley wall", "alley wall with a steel door")[kind])
    r.blocks(mix(LIME, STAIN, 0.14), 1.25, 0.575, 0.05, DEEP, vary=0.035, tints=[mix(LIME, STAIN, 0.3)], chance=0.3)
    r.mottle(1.4, 1.6, 0.12)
    op.window(r, 2.7, 5.3, 5.3, 7.1, (0.0, 0.0), frame="#5c5a50", trim=None, runs=True)
    f = np.maximum(ramp(np.abs(((r.X + r.Y) / 0.16) % 1 - 0.5), 0.36, 0.5), ramp(np.abs(((r.X - r.Y) / 0.16) % 1 - 0.5), 0.36, 0.5))
    r.light(r.box(2.8, 5.4, 5.2, 7.0) * f, "#b8c4bc", 0.25)
    if kind:
        r.fill("#4d5a52", r.box(3.3, 0, 4.7, 2.5))
        r.raised(3.3, 0, 4.7, 2.5, 0.05)
        r.raised(3.45, 0.2, 4.55, 1.1, 0.04, sunk=True)
        r.fill(GOLD, r.box(4.46, 1.05, 4.56, 1.25))
        r.fill("#2f2a26", r.box(3.75, 2.75, 4.25, 2.95))
        r.light(r.oval(4.0, 2.5, 0.9, 0.7, 0.9), "#ffd98a", 0.3)
        r.shade(r.box(3.1, 0, 4.9, 0.7) * r.noise(0.4, 0.4), "#7a4a30", 0.5)
    else:
        r.fill(LIME, r.box(2.4, 0.9, 5.6, 3.9))
        r.fill(BRICK_NEW, r.box(2.6, 1.0, 5.4, 3.7))
        for y in np.arange(1.0, 3.7, 0.15):
            r.shade(r.box(2.6, y, 5.4, y + 0.04), "#6a3c28", 0.5)
        r.raised(2.6, 1.0, 5.4, 3.7, 0.07, sunk=True)
    r.fill("#5b5148", r.box(7.2, 0, 7.42, BASE))                                    # a downpipe and what it has leaked
    r.light(r.box(7.25, 0, 7.30, BASE), alpha=0.35)
    r.drip(7.1, 4.6, 3.4, 0.35, "#4f5a40", 0.5)
    op.weather(r, top=0.35, foot=0.65, runs=6)
    return r


def office(sheet, high, kind):
    """Three floors of one bay. high: floors six to eight; else three to five."""
    r = sheet.place(140, 224, CELL, HALF, name="offices floors %s, painting %d" .replace(",", "") % ("6 to 8" if high else "3 to 5", kind + 1))
    op.brick(r, BRICK, course=0.17, length=0.40, lively=0.5)
    c = CELL / 2
    for i in range(3):
        y = i * 3.4
        x0, x1, y0, y1 = c - 1.2, c + 1.2, y + 0.70, y + 2.74
        n = i + 3 * kind + 9 * high
        blinds = ((0.0, 0.35), (0.5, 0.5), (0.15, 0.0), (0.3, 0.8), (0.0, 0.0), (0.6, 0.2))[n % 6]
        floor = i + (6 if high else 3)
        if floor == 7:
            blinds = (0.0, 0.0)
        op.window(r, x0, y0, x1, y1, blinds, frame=BRONZE, trim=None, runs=False, seed_x=n * 1.3, lights=floor != 7,
                  glow=0.5 if floor == 8 or (floor in (3, 4) and kind == 1) else 0.0)
        if floor == 7:
            if kind == 1:                                                        # to let
                r.fill("#efe6d0", r.box(c - 0.98, y0 + 0.22, c - 0.12, y0 + 1.06))
                for word, y in (("FOR", 0.68), ("RENT", 0.31)):
                    r.letters(word, c - 0.55, y0 + y, 0.23, RED, thick=0.26, thin=0.2, serif=False, gap=0.16)
        elif floor == 8:                                                         # the architect: a tilted board and a lamp in every light
            r.fill("#e9e2cf", r.poly([(c + 0.25, y0 + 0.20), (c + 0.95, y0 + 0.20), (c + 1.02, y0 + 0.72), (c + 0.32, y0 + 0.72)]))
            r.fill("#f8dfa0", r.oval(c + 0.5, y0 + 1.0, 0.13, 0.10, 0.4))
        elif floor in (3, 4) and kind != 0:                                      # lawyers: paper to the sills
            for q in range(3):
                r.fill(("#cbb78e", "#a88a5e", "#ded2b4")[q], r.box(c - 1.05 + q * 0.31, y0 + 0.09, c - 0.78 + q * 0.31, y0 + 0.30 + 0.12 * ((q + n) % 3)))
        elif floor == 6 and kind == 2:
            op.cooler(r, c + 0.22, y0 + 0.05, 0.78, 0.42)
        r.fill(LIGHT, r.box(x0 - 0.10, y0 - 0.16, x1 + 0.10, y0 + 0.01))           # stone sill, stone head with a key
        r.shade(r.box(x0 - 0.10, y0 - 0.16, x1 + 0.10, y0 - 0.11), STAIN, 0.6)
        r.shade(r.box(x0 - 0.05, y0 - 0.42, x1 + 0.05, y0 - 0.16) * ramp(r.Y, y0 - 0.42, y0 - 0.16), "#4a2a20", 0.6)
        r.fill(LIME, r.box(x0 - 0.14, y1, x1 + 0.14, y1 + 0.24))
        r.fill(LIGHT, r.poly([(c - 0.13, y1 - 0.03), (c + 0.13, y1 - 0.03), (c + 0.20, y1 + 0.32), (c - 0.20, y1 + 0.32)]))
        r.shade(r.box(x0 - 0.14, y1, x1 + 0.14, y1 + 0.05), STAIN, 0.6)
        for x in (x0, x1):
            r.drip(x, y0 - 0.16, r.rng.uniform(0.35, 0.8), 0.12, "#4a2a20", 0.45)
    if high:                                                                      # a stone band ties the top floor together
        r.fill(LIGHT, r.box(0, 6.80, CELL, 7.06))
        r.light(r.box(0, 6.98, CELL, 7.06), alpha=0.4)
        r.shade(r.box(0, 6.62, CELL, 6.80), "#4a2a20", 0.55)
        r.shade(flat(r, ramp(r.Y, HALF - 0.9, HALF)), SOOT, 0.6)
    elif kind == 2:                                                              # where a lorry of bricks did not quite match
        r.fill(BRICK_NEW, r.box(0.2, 3.42, 1.75, 5.20), 0.8)
        r.fill(BRICK_NEW, r.box(1.7, 3.6, 2.0, 4.6), 0.8)
        for y in np.arange(3.42, 5.2, 0.17):
            r.shade(r.box(0.2, y, 1.75, y + 0.045), "#6a3c28", 0.45)
    r.shade(r.noise(1.4, 3.0) * flat(r, np.ones_like(r.X * 1.0)), SOOT, 0.18)
    return r


def quoin(sheet):
    r = sheet.place(16, 224, 0.5, HALF, name="brick corner")
    op.brick(r, BRICK, course=0.17, length=0.40, lively=0.4)
    for i in range(12):
        if i % 2:
            r.fill(LIME, r.box(0, i * 0.85 + 0.03, 0.5, i * 0.85 + 0.82), 0.95)
            r.raised(0, i * 0.85 + 0.03, 0.5, i * 0.85 + 0.82, 0.05, a=0.4)
    return r


def strips(sheet):
    p = {}
    r = p["frieze"] = sheet.place(1024, 32, 40.0, 0.90, wrap=True, name="cornice brackets")
    r.fill(LIME)
    r.mottle(1.6, 0.5, 0.06)
    f = (r.X / 1.0) % 1.0
    r.shade(flat(r, ramp(r.Y, 0.30, 0.90)), SOOT, 0.55)
    r.fill(LIGHT, (np.abs(f - 0.5) < 0.17) * (r.Y > 0.20) * 1.0)
    r.shade((np.abs(f - 0.70) < 0.04) * (r.Y > 0.20) * 1.0, NIGHT, 0.55)
    r.shade((np.abs(f - 0.5) < 0.17) * (r.Y > 0.20) * (r.Y < 0.32) * 1.0, STAIN, 0.6)
    r.fill(LIGHT, r.box(0, 0, 40, 0.13))
    r = p["corona"] = sheet.place(1024, 24, 28.0, 0.52, wrap=True, name="ledges")
    r.fill(LIGHT)
    r.light(r.box(0, 0.36, 28, 0.52), alpha=0.4)
    r.shade(r.box(0, 0, 28, 0.10), STAIN, 0.65)
    r.mottle(1.6, 0.4, 0.06)
    for _ in range(46):
        r.drip(r.rng.uniform(0.2, 27.8), 0.52, r.rng.uniform(0.2, 0.5), r.rng.uniform(0.06, 0.18), STAIN, r.rng.uniform(0.25, 0.6))
    r = p["parapet"] = sheet.place(1024, 32, 30.0, 0.95, wrap=True, name="wall round the roof")
    r.blocks(LIME, 1.25, 0.95, 0.05, DEEP, vary=0.03)
    r.fill(LIGHT, r.box(0, 0.76, 30, 0.95))
    r.shade(r.box(0, 0.66, 30, 0.76), SOOT, 0.55)
    r.shade(flat(r, 1 - ramp(r.Y, 0, 0.4)), SOOT, 0.4)
    r.mottle(1.4, 0.5, 0.08)
    return p


def small_pieces(sheet):
    p = {}
    r = p["tar"] = sheet.place(128, 128, 8.0, 8.0, name="flat roof")
    op.tar(r)
    r = p["pent"] = sheet.place(112, 56, 5.6, 2.8, name="lift house on the roof")
    op.brick(r, "#864731", course=0.17, length=0.40)
    r.fill("#5a5f5a", r.box(0.6, 0, 1.6, 2.1))
    r.raised(0.6, 0, 1.6, 2.1, 0.06)
    r.fill(NIGHT, r.box(2.7, 0.9, 4.9, 2.1))
    r.fill("#8c8676", r.box(2.7, 0.9, 4.9, 2.1) * ramp((r.Y / 0.2) % 1.0, 0.3, 0.8))
    op.weather(r, top=0.4, foot=0.5, runs=5)
    r = p["marquee"] = sheet.place(152, 16, 4.8, 0.42, name="edge of the porch roof")
    r.fill(BRONZE)
    r.fill(GOLD, r.box(0, 0.35, 4.8, 0.39) + r.box(0, 0.03, 4.8, 0.06), 0.9)
    f = (r.X / 0.16) % 1.0
    r.light(r.box(0, 0.08, 4.8, 0.33) * ramp(np.abs(f - 0.5), 0.25, 0.5), "#8fa090", 0.3)
    r = p["under"] = sheet.place(152, 68, 4.8, 2.1, name="lights under the porch roof")
    r.fill(mix(BRONZE, "#8a7a55", 0.3))
    for i in range(6):
        for j in range(3):
            a, b = 0.12 + i * 0.77, 0.12 + j * 0.65
            r.fill("#f8e2ac" if (i + j * 2) % 9 != 4 else "#6d624c", r.box(a, b, a + 0.70, b + 0.56))
            r.shade(r.box(a, b, a + 0.70, b + 0.56) * (1 - r.oval(a + 0.35, b + 0.28, 0.5, 0.42, 0.7)), "#b07c38", 0.55)
    r = p["board"] = sheet.place(168, 16, 5.4, 0.52, name="blank sign board")
    r.fill("#e9dfc8")
    r.mottle(0.9, 0.3, 0.07)
    r.fill(BRONZE, r.box(0, 0, 5.4, 0.05) + r.box(0, 0.47, 5.4, 0.52) + r.box(0, 0, 0.05, 0.52) + r.box(5.35, 0, 5.4, 0.52))
    r.shade(flat(r, ramp(r.Y, 0.3, 0.5)), SOOT, 0.4)
    r = p["plain"] = sheet.place(48, 32, 3.0, 2.0, name="plain stone")
    r.fill(LIGHT)
    r.mottle(0.8, 0.8, 0.07)
    r = p["dim"] = sheet.place(48, 32, 3.0, 2.0, name="undersides")
    r.fill(mix(LIME, STAIN, 0.35))
    r.mottle(0.8, 0.8, 0.07)
    r = p["bronze"] = sheet.place(32, 32, 1.0, 1.0, name="bronze")
    r.fill(BRONZE)
    r.mottle(0.3, 0.6, 0.12)
    r.light(r.box(0.2, 0, 0.3, 1.0, 0.05), "#8fa090", 0.3)
    r = p["leaf"] = sheet.place(48, 128, 0.96, 2.74, name="front door")
    r.fill(BRONZE)
    op.pane(r, 0.13, 0.85, 0.83, 2.56, warm=0.35, lights=False)
    r.raised(0.10, 0.82, 0.86, 2.59, 0.03, sunk=True, lit=GOLD, dark="#1c1c18", a=0.9)
    r.raised(0.12, 0.28, 0.84, 0.72, 0.03, lit=GOLD, dark="#1c1c18", a=0.7)
    r.fill(GOLD, r.box(0.06, 0.03, 0.90, 0.22) + r.box(0.84, 0.95, 0.89, 1.55))
    return p


def inside_wall(r):
    """Plaster over a green marble dado, a picture rail, a moulding at the top."""
    H = r.mh
    op.plaster(r, PLASTER)
    r.fill(GREEN, r.box(0, 0, r.mw, 1.15))
    r.light(r.box(0, 0.2, r.mw, 1.1) * (1 - ramp(np.abs(r.noise(0.9, 0.5, 4) - 0.5), 0.0, 0.04)), "#a9c0ae", 0.45)
    for x in np.arange(0, r.mw + 0.01, 1.0):
        r.shade(r.box(x - 0.015, 0.18, x + 0.015, 1.10), NIGHT, 0.5)
    r.fill("#23332b", r.box(0, 0, r.mw, 0.18))
    r.fill(GOLD, r.box(0, 1.10, r.mw, 1.15), 0.8)
    r.fill(mix(PLASTER, "#ffffff", 0.35), r.box(0, H - 0.32, r.mw, H))
    r.shade(r.box(0, H - 0.38, r.mw, H - 0.32), STAIN, 0.6)


def lobby_pieces(sheet):
    p = {}
    H = CE - FL
    r = p["plaster"] = sheet.place(192, 120, 7.0, H, name="lobby wall")
    inside_wall(r)
    for c in (1.75, 5.25):                                                        # a brass lamp and two framed views of the county
        r.light(r.oval(c, 2.9, 0.9, 0.8, 0.9), "#ffe2a0", 0.5)
        r.fill(GOLD, r.box(c - 0.05, 2.35, c + 0.05, 2.62))
        r.fill("#fbeec4", r.poly([(c - 0.16, 2.62), (c + 0.16, 2.62), (c + 0.25, 2.92), (c - 0.25, 2.92)]))
    r.fill("#4a3020", r.box(2.80, 1.75, 4.20, 2.75))
    r.fill("#9fb0a8", r.box(2.90, 1.85, 4.10, 2.65))
    r.fill("#6f7f5c", r.box(2.90, 1.85, 4.10, 2.65) * (r.Y < 2.10 + 0.09 * np.sin(r.X * 6)))
    r = p["glazed"] = sheet.place(224, 120, 8.0, H, name="shop window from indoors")
    inside_wall(r)
    r.fill("#4a3a26", r.box(0.8, 0.42, 7.2, 4.08))
    for i in range(3):
        a = 1.0 + i * 2.05
        r.fill("#c9dadb", r.box(a, 0.62, a + 1.90, 3.95))
        r.fill("#efe8d0", r.box(a, 0.62, a + 1.90, 3.95) * (1 - ramp(r.Y, 1.6, 3.2)), 0.8)
        r.fill("#a58f78", r.box(a, 0.62, a + 1.90, 3.95) * (r.Y < 1.75 + 0.4 * np.sign(np.sin(r.X * 1.9 + 1)) * 0.5), 0.8)       # the shops over the road
        r.fill("#8c8c86", r.box(a, 0.62, a + 1.90, 1.0), 0.9)
        r.fill("#4a3a26", r.box(a, 3.10, a + 1.90, 3.20))
    r = p["lifts"] = sheet.place(224, 120, 8.0, H, name="lifts and tenants board")
    inside_wall(r)
    for c in (1.35, 6.65):
        r.fill(LIGHT, r.box(c - 1.0, 0, c + 1.0, 3.35))
        r.raised(c - 1.0, 0, c + 1.0, 3.35, 0.06)
        r.fill(mix(BRONZE, "#8a7a55", 0.55), r.box(c - 0.75, 0, c + 0.75, 2.55))
        r.fill(NIGHT, r.box(c - 0.015, 0, c + 0.015, 2.55))
        for s in (-1, 1):
            r.raised(c + s * 0.38 - 0.30, 0.2, c + s * 0.38 + 0.30, 2.4, 0.04, lit=GOLD, a=0.8)
            for q in range(5):
                r.fill(GOLD, r.line(c + s * 0.66, 0.45 + q * 0.38, c + s * 0.10, 0.72 + q * 0.38, 0.05), 0.85)
        r.fill(GOLD, r.oval(c, 2.72, 0.42, 0.42) * (r.Y > 2.72))
        r.fill("#f7ecce", r.oval(c, 2.72, 0.35, 0.35) * (r.Y > 2.72))
        r.fill(RED, r.line(c, 2.72, c + (0.22 if c < 4 else -0.12), 2.97, 0.05))
    r.fill(OAK, r.box(2.75, 1.25, 5.25, 3.55))
    r.raised(2.75, 1.25, 5.25, 3.55, 0.06)
    r.fill("#1f2622", r.box(2.90, 1.40, 5.10, 3.40))
    r.letters("TENANTS", 4.0, 3.08, 0.22, GOLD, thick=0.2, thin=0.15, serif=False, gap=0.24)
    for q, name in enumerate(("DESIGN", "", "CLAIMS", "COURT", "LAW", "LAW", "ALDRIDGE")):
        y = 2.78 - q * 0.205
        r.letters(str(8 - q), 3.10, y, 0.13, "#efe6d0", thick=0.26, thin=0.2, serif=False)
        if name:
            r.letters(name, 4.15, y, 0.13, "#efe6d0", thick=0.24, thin=0.2, serif=False, gap=0.2)
    r = p["floor"] = sheet.place(144, 144, 6.0, 6.0, name="lobby floor")
    r.fill("#d8d0bd")
    r.mottle(0.08, 0.08, 0.14)
    r.mottle(1.8, 1.8, 0.06)
    for e, w, col in ((0.10, 0.22, GREEN), (0.40, 0.05, GOLD)):
        r.fill(col, r.box(e, e, 6 - e, 6 - e) - r.box(e + w, e + w, 6 - e - w, 6 - e - w), 0.9)
    r.fill("#b8896a", (np.abs(r.X - 3) + np.abs(r.Y - 3) < 0.9).astype(np.float32), 0.75)
    r.fill(GREEN, (np.abs(r.X - 3) + np.abs(r.Y - 3) < 0.45).astype(np.float32), 0.85)
    r = p["ceiling"] = sheet.place(112, 112, 6.0, 6.0, name="lobby ceiling")
    r.fill(PLASTER)
    r.fill(mix(PLASTER, "#ffffff", 0.3), r.box(0, 0, 6, 0.35) + r.box(0, 5.65, 6, 6) + r.box(0, 0, 0.35, 6) + r.box(5.65, 0, 6, 6))
    r.raised(0.35, 0.35, 5.65, 5.65, 0.14, sunk=True, a=0.5)
    r.raised(1.2, 1.2, 4.8, 4.8, 0.08, a=0.35)
    r.light(r.oval(3, 3, 2.2, 2.2, 0.9), "#ffe9b4", 0.6)
    r.fill(GOLD, r.oval(3, 3, 0.62, 0.62))
    r.fill("#fff3cf", r.oval(3, 3, 0.52, 0.52, 0.1))
    r = p["desk"] = sheet.place(128, 36, 3.8, 1.04, name="porter's desk".replace("'", ""))
    r.fill(OAK)
    r.mottle(1.2, 0.12, 0.16)
    for i in range(4):
        r.raised(0.12 + i * 0.92, 0.20, 0.92 + i * 0.92, 0.86, 0.06, sunk=True, lit="#c08a56", dark="#2a170c")
    r.fill("#3c2415", r.box(0, 0, 3.8, 0.12))
    r.fill(GOLD, r.box(0, 0.96, 3.8, 1.0), 0.8)
    r = p["desktop"] = sheet.place(128, 32, 3.8, 0.9, name="top of the desk")
    r.fill(mix(OAK, "#ffd9a0", 0.12))
    r.mottle(1.2, 0.10, 0.16)
    r.fill(GREEN, r.box(1.2, 0.12, 2.6, 0.70))
    r.fill("#efe6d0", r.box(1.45, 0.20, 1.95, 0.58) + r.box(2.9, 0.3, 3.3, 0.6))
    return p


def paint():
    s = Sheet(1024, 1280, ss=4, seed=1926)
    p = {"front": street_front(s), "side": [side_bay(s, i) for i in range(2)], "corner": corner_bay(s), "back": [back_bay(s, i) for i in range(2)],
         "office": [[office(s, high, i) for i in range(3)] for high in (False, True)], "quoin": quoin(s)}
    p.update(strips(s))
    p.update(small_pieces(s))
    p.update(lobby_pieces(s))
    s.save(PNG)
    return s, p


# ------------------------------------------------------------------ shape
def outline(d):
    """The U from above, `d` metres out from its walls, the way round that keeps the outside on the right hand."""
    return [(-HW - d, HD + d), (HW + d, HD + d), (HW + d, -HD - d), (5 - d, -HD - d), (5 - d, 4 - d), (-5 + d, 4 - d), (-5 + d, -HD - d), (-HW - d, -HD - d)]


def course(k, y0, y1, d, strip):
    pts = outline(d)
    for i, ((ax, az), (bx, bz)) in enumerate(zip(pts, pts[1:] + pts[:1])):
        w = abs(bx - ax) + abs(bz - az)
        k.quad([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], strip.uv(3 * i, 0, 3 * i + w, strip.mh))


def shelf(k, y, d0, d1, uv, up):
    a, b = outline(d0), outline(d1)
    for i in range(8):
        j = (i + 1) % 8
        (ax, az), (bx, bz), (cx, cz), (ex, ez) = a[i], a[j], b[j], b[i]
        pts = [(ex, y, ez), (cx, y, cz), (bx, y, bz), (ax, y, az)] if up else [(ax, y, az), (bx, y, bz), (cx, y, cz), (ex, y, ez)]
        k.quad(pts, uv)


def pictured(f, r, u0, u1, holes, recess, p):
    """A painted wall with holes cut in it: [(middle, width, sill, head)]. Those in `recess` get the wall's own paint back, sunk 0.24 m."""
    def uv(a, b, y0, y1):
        return r.uv(a - u0, y0 - Y0, b - u0, y1 - Y0)
    for a, b, y0, y1 in wall_pieces(u0, u1, Y0, BELT, holes):
        f.front(a, b, y0, y1, 0, uv(a, b, y0, y1))
    st, dim = p["plain"], p["dim"].uv()
    for m, w, y0, y1 in holes:
        d = 0.24 if (m, w, y0, y1) in recess else 0.48
        a, b = m - w / 2, m + w / 2
        if d == 0.24:
            f.front(a, b, y0, y1, -d, uv(a, b, y0, y1))
            f.top(a, b, -d, 0, y0, st.uv(0, 0, 3.0, d))
        f.right(-d, 0, y0, y1, a, st.uv(0, 0, d, 2.0))
        f.left(-d, 0, y0, y1, b, st.uv(0, 0, d, 2.0))
        f.under(a, b, -d, 0, y1, dim)


def shaft(f, p, rng, bays, corners, tint=1.0):
    """bays: [(middle, left edge, right edge)]; corners: [(u, which way it is laid)] the stones at a street corner."""
    last = [-1, -1]
    for c, a, b in bays:
        for high in (0, 1):
            pick = (last[high] + 1 + int(rng.integers(2))) % 3
            last[high] = pick
            y0 = SHAFT + HALF * high
            lo = BELT + 0.42 if not high else y0                                  # the belt hides the first hand's breadth
            f.front(a, b, lo, y0 + HALF, 0, p["office"][high][pick].uv(CELL / 2 + a - c, lo - y0, CELL / 2 + b - c, HALF), tint=tint)
    for a, b, turned in corners:
        for high in (0, 1):
            uv = p["quoin"].uv()
            f.front(a, b, SHAFT + HALF * high, SHAFT + HALF * (high + 1), 0, flip(uv) if turned else uv, tint=tint)


def bays(centres, a, b):
    cuts = [a] + [(m + n) / 2 for m, n in zip(centres, centres[1:])] + [b]
    return list(zip(centres, cuts, cuts[1:]))


def hall(k, p):
    x0, z0, H = HW - 0.48, HD - 0.48, CE - FL
    fl, ce = p["floor"].uv(), p["ceiling"].uv()
    xs, zs = np.linspace(-x0, x0, 6), np.linspace(-z0, z0, 7)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            k.up(a, b, c, d, FL, fl)
            k.down(a, b, c, d, CE, ce)
    pl, gl, li = p["plaster"], p["glazed"], p["lifts"]

    def plain(f, a, b, y0=FL, y1=CE):
        n = max(1, round((b - a) / 7.0))
        for i in range(n):
            c, d = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            f.back(c, d, y0, y1, -0.48, pl.uv(0, y0 - FL, min(7.0, d - c), y1 - FL))
    f = Wall(k, "S", HW, HD)
    for s in (-1, 1):
        f.back(s * 9.5 - 4, s * 9.5 + 4, FL, CE, -0.48, gl.uv())
        plain(f, *sorted((s * 1.2, s * 5.5)))
        plain(f, *sorted((s * 13.5, s * x0)))
    plain(f, -1.2, 1.2, 2.84, CE)
    f = Wall(k, "E", HD, HW)                                                     # u is -z
    plain(f, -z0, -11.7)
    plain(f, -11.7, -10.3, 2.39, CE)
    plain(f, -10.3, -8.0)
    for c in (-4.0, 4.5, 12.5):
        f.back(c - 4, c + 4, FL, CE, -0.48, gl.uv())
    plain(f, 0.0, 0.5)
    plain(f, 16.5, z0)
    plain(Wall(k, "W", HD, HW), -z0, z0)
    f = Wall(k, "N", HW, HD)
    f.back(-4, 4, FL, CE, -0.48, li.uv())
    plain(f, -x0, -4)
    plain(f, 4, x0)
    de, br = p["desk"].uv(), p["bronze"].uv()
    k.box(-1.9, 1.9, FL, 1.08, 11.35, 12.25, de, "NSEWU", uvs={"U": p["desktop"].uv(), "E": p["desk"].uv(0, 0, 0.9, 1.04), "W": p["desk"].uv(0, 0, 0.9, 1.04)})
    le = p["leaf"].uv()
    for s in (-1, 1):
        k.box(s * 1.14 - 0.035, s * 1.14 + 0.035, FL, 2.79, 16.54, 17.50, br, "NSEW", uvs={"E": le, "W": flip(le)})


def shape(s, p):
    k = Skin(s)
    rng = np.random.default_rng(5)
    st, plain, dim, co = p["plain"], p["plain"].uv(), p["dim"].uv(), p["corona"]
    south, east, north, west = Wall(k, "S", HW, HD), Wall(k, "E", HD, HW), Wall(k, "N", HW, HD), Wall(k, "W", HD, HW)
    # the stone the building stands on
    for f in (south, east, north, west):
        f.front(-f.wide - 0.1, f.wide + 0.1, -0.21, Y0, 0.1, co.uv(0, 0, 2 * f.wide + 0.2, 0.25))
        f.top(-f.wide - 0.1, f.wide + 0.1, -0.02, 0.1, Y0, st.uv(0, 0, 3.0, 0.12))
    south.top(-1.2, 1.2, -0.48, 0, Y0 + 0.002, st.uv(0, 0, 2.4, 0.48))
    east.top(-11.7, -10.3, -0.48, 0, Y0 + 0.002, st.uv(0, 0, 1.4, 0.48))
    # street floors
    shops = [(m, 6.2, 0.54, 4.10) for m in (-9.5, 9.5)]
    pictured(south, p["front"], -HW, HW, shops + [(0.0, 2.4, Y0, 2.84)], shops, p)
    pictured(east, p["corner"], -18.0, -8.25, [(-11.0, 1.4, Y0, 2.39)], [], p)
    for i, (a, b) in enumerate(((-8.25, 0.25), (0.25, 8.75), (8.25 + 0.5, 17.25))):
        h = [(a + 4.25, 5.6, 0.54, 4.10)]
        pictured(east, p["side"][i % 2], a, b, h, h, p)
    east.front(17.25, 18.0, Y0, BELT, 0, p["corner"].uv(0, 0, 0.75, BASE))
    for i in range(4):
        west.front(-18 + 9 * i + 1.0, -18 + 9 * i + 9.0, Y0, BELT, 0, p["back"][(i == 2) * 1].uv())
        west.front(-18 + 9 * i, -18 + 9 * i + 1.0, Y0, BELT, 0, p["back"][0].uv(0.2, 0, 1.2, BASE))
        north.front(-15 + 7.5 * i, -15 + 7.5 * i + 7.5, Y0, BELT, 0, p["back"][(i == 1) * 1].uv(0.25, 0, 7.75, BASE))
    # boards over the shops, left blank; the marquee
    bo, br = p["board"].uv(), p["bronze"].uv()
    for f, m, w in ((south, -9.5, 5.4), (south, 9.5, 5.4), (east, -4.0, 5.0), (east, 4.5, 5.0), (east, 12.5, 4.6)):
        f.box(m - w / 2, m + w / 2, 4.27, 4.83, 0, 0.10, br, "FLRTU", uvs={"F": bo})
    ma, un = p["marquee"], p["under"].uv()
    south.box(-2.4, 2.4, 3.24, 3.66, 0, 2.10, br, "FLRTU", uvs={"F": ma.uv(), "L": ma.uv(0, 0, 2.1, 0.42), "R": ma.uv(0, 0, 2.1, 0.42), "U": un})
    south.box(-1.9, 1.9, 3.24, 3.72, 2.08, 2.16, br, "FBLRTU", uvs={"F": p["board"].uv(0.8, 0, 4.6, 0.52)})
    # belt, and the roof at the bottom of the light court
    for f in (south, east, north, west):
        f.front(-f.wide - 0.36, f.wide + 0.36, BELT, 8.51, 0.36, co.uv(0, 0, 2 * f.wide + 0.72, 0.52))
        f.top(-f.wide - 0.36, f.wide + 0.36, 0, 0.36, 8.51, plain)
        f.under(-f.wide - 0.36, f.wide + 0.36, 0, 0.36, BELT, dim)
    deck(k, p, -5, 5, -18.36, 4, 8.62, 11.0)
    north.front(-5, 5, 8.51, 8.62, 0.36, co.uv(0, 0, 10, 0.2))
    # brick
    shaft(south, p, rng, bays((-12.0, -7.2, -2.4, 2.4, 7.2, 12.0), -14.5, 14.5), [(-15, -14.5, False), (14.5, 15, True)])
    zs = (-14.5, -9.2, -3.9, 1.4, 6.7, 12.0, 15.6)
    shaft(west, p, rng, bays(zs, -17.5, 17.5), [(-18, -17.5, False), (17.5, 18, True)])
    shaft(east, p, rng, bays(tuple(-z for z in reversed(zs)), -17.5, 17.5), [(-18, -17.5, False), (17.5, 18, True)])
    shaft(north, p, rng, bays((-12.0, -7.8), -14.5, -5), [(-15, -14.5, False)])
    shaft(north, p, rng, bays((7.8, 12.0), 5, 14.5), [(14.5, 15, True)])
    shaft(Wall(k, "N", 5, -4), p, rng, bays((-2.2, 2.2), -5, 5), [], 0.88)
    court = (-14.5, -9.2, -3.9, 0.8)
    shaft(Wall(k, "W", 18, -5), p, rng, bays(court, -17.5, 4.0), [(-18, -17.5, False)], 0.92)
    shaft(Wall(k, "E", 18, -5), p, rng, bays(tuple(-z for z in reversed(court)), -4.0, 17.5), [(17.5, 18, True)], 0.92)
    # cornice, parapet, roof
    course(k, CORNICE, 29.70, 0.25, p["frieze"])
    shelf(k, CORNICE, 0.0, 0.25, dim, False)
    shelf(k, 29.70, 0.25, 0.95, dim, False)
    course(k, 29.70, 30.21, 0.95, co)
    shelf(k, 30.21, 0.15, 0.95, plain, True)
    course(k, 30.21, TOP, 0.15, p["parapet"])
    shelf(k, TOP, -0.40, 0.15, plain, True)
    deck(k, p, -14.6, 14.6, 4.4, 17.6, TOP + 0.01)
    deck(k, p, -14.6, -5.4, -17.6, 4.4, TOP + 0.01)
    deck(k, p, 5.4, 14.6, -17.6, 4.4, TOP + 0.01)
    pe = p["pent"].uv()
    k.box(-12.8, -7.2, TOP, 34.16, 6.8, 13.2, pe, "NSEW")
    k.box(-12.95, -7.05, 34.14, 34.36, 6.65, 13.35, co.uv(0, 0, 6, 0.52), "NSEWUD", uvs={"U": p["tar"].uv(0, 0, 5.9, 6.7), "D": dim})
    k.start_inside()
    hall(k, p)
    return k


def inside(q):
    """The lobby: daylight near the two streets, lamps further in."""
    x, y, z = q
    if abs(x) < 14.54 and abs(z) < 17.54 and 0.03 < y < 4.5:
        return 0.98 + 0.14 * max(0.0, max(x / 14.5, z / 17.5))
    return None


def air(q, n):
    if inside(q) is not None:
        return (1, 1, 1)
    t = float(ramp(np.float32(q[1]), 3.0, 24.0))
    if abs(q[0]) < 5.01 and q[2] < 4.01 and 8.55 < q[1] < 31:                       # the light court gets little of what it is named for
        t = 0.45 + 0.55 * float(ramp(np.float32(q[1]), 9.0, 28.0))
        return (0.70 + 0.30 * t, 0.70 + 0.30 * t, 0.74 + 0.26 * t)
    return (0.95 + 0.05 * t, 0.93 + 0.07 * t, 0.90 + 0.10 * t)


def far(k, p):
    """From across town: the near one's own faces, taken square on, on the bare U and its cornice."""
    small = k.sheet.small()
    ppm = 5.4
    sheet = Sheet(512, 256, ss=1)
    pic, h = {}, int(TOP * ppm)
    for side, half, name in (("S", 16.0, "main street side"), ("W", 19.0, "side street side"), ("N", 16.0, "back wing")):
        w, c0 = int(2 * half * ppm), 0
        a = op.elevation(k, small, side, w / ppm / 2, h / ppm, ppm, w, h)
        if side == "N":                                                          # one wing's end is enough: x from 15 to 5 as it is seen
            c0 = w // 2 - int(15 * ppm)
            a = a[:, c0:c0 + int(10 * ppm)]
        r = pic[side] = sheet.place(a.shape[1], h, a.shape[1] / ppm, h / ppm, name=name)
        r.px[:] = a
        op.far_lamps(r, k, side, w / ppm / 2, h / ppm, ppm, w, h, (c0, 0))
    pieces = {}
    for name, src, w, hh in (("roof", "tar", 96, 40), ("lift house", "pent", 48, 24)):
        r = pieces[src] = sheet.place(w, hh, 1, 1, name=name)
        x, y, sw, sh = p[src].rect
        cut = small[y:y + sh, x:x + sw]
        r.px[:] = cut[np.linspace(0, sh - 1, hh).astype(int)][:, np.linspace(0, sw - 1, w).astype(int)]
    png = PNG.replace("_sheet", "_far_sheet")
    sheet.save(png)
    m = Skin(sheet)
    roof = pieces["tar"].uv()
    rs, rw, rn = pic["S"], pic["W"], pic["N"]
    south, east, north, west = Wall(m, "S", HW, HD), Wall(m, "E", HD, HW), Wall(m, "N", HW, HD), Wall(m, "W", HD, HW)
    south.front(-HW, HW, 0, TOP, 0, rs.uv(rs.mw / 2 - HW, 0, rs.mw / 2 + HW, TOP))
    for f in (east, west):
        f.front(-HD, HD, 0, TOP, 0, rw.uv(rw.mw / 2 - HD, 0, rw.mw / 2 + HD, TOP))
    south.box(-2.4, 2.4, 3.24, 3.66, 0, 2.10, rs.uv(rs.mw / 2 - 2.4, 3.2, rs.mw / 2 + 2.4, 3.7), "FLRTU", uvs={"T": roof, "U": roof})
    tip = rn.uv(0.1, 0, rn.mw - 0.1, TOP)
    north.front(-15, -5, 0, TOP, 0, tip)
    north.front(5, 15, 0, TOP, 0, flip(tip))
    north.front(-5, 5, 0, 8.51, 0, rn.uv(0.1, 0, rn.mw - 0.1, 8.51))
    m.up(-5, 5, -18, 4, 8.51, roof, tint=0.7)
    Wall(m, "N", 5, -4).front(-5, 5, 8.51, TOP, 0, rn.uv(0.1, 8.6, rn.mw - 0.1, TOP), tint=0.75)
    c = rw.mw / 2
    Wall(m, "W", 18, -5).front(-18, 4, 8.51, TOP, 0, rw.uv(c - 18, 8.6, c + 4, TOP), tint=0.82)
    Wall(m, "E", 18, -5).front(-4, 18, 8.51, TOP, 0, rw.uv(c - 4, 8.6, c + 18, TOP), tint=0.82)
    m.up(-HW, HW, 4, HD, TOP, roof)
    m.up(-HW, -5, -HD, 4, TOP, roof)
    m.up(5, HW, -HD, 4, TOP, roof)
    pts = outline(0.95)
    band = rs.uv(rs.mw / 2 - 14.5, 29.72, rs.mw / 2 + 14.5, 30.2)
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
        m.quad([(ax, 29.70, az), (bx, 29.70, bz), (bx, 30.21, bz), (ax, 30.21, az)], band)
    shelf(m, 29.70, 0.0, 0.95, rs.uv(6, 29.0, 7, 29.3), False)
    shelf(m, 30.21, 0.0, 0.95, band, True)
    m.box(-12.8, -7.2, TOP, 34.36, 6.8, 13.2, pieces["pent"].uv(), "NSEWU", uvs={"U": roof})
    m.colours = [[np.ones(3) * t] * 4 for _, _, t, _ in m.quads]
    oc.reset()
    m.make(NAME + "_far", png)
    export_painted(NAME + "_far", os.path.dirname(HERE), "The painted Fifth Street Building from far off: the near model's own faces, taken square on, on the "
                   "bare U and its cornice. No solid shape.")


def build():
    import oxgate_office_block_1920s as today
    solid = borrow_solid(today, NAME)
    s, p = paint()
    k = shape(s, p)
    k.bake(strength=0.55, inside=inside, tint_at=air, inset=1.0)
    k.make(NAME, PNG, part="outside")
    k.make("hall", PNG, part="inside")
    solid.name = "solid-colonly"
    export_painted(NAME, os.path.dirname(HERE), "The painted twin of oxgate_office_block_1920s. One material, one 1024 x %d image painted by this script, shade "
                   "baked in the corner colours. Same solid shape as today's model. The lobby is a part of its own, `hall`, to be hidden by distance. The "
                   "boards over the shops and the door are blank, for the signs." % s.h)
    print("OC_BUILD   of which outside %d, hall %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
    far(k, p)


if __name__ == "__main__":
    build()
