"""Oxgate's downtown parking garage, painted: four open concrete decks, three ramps, the stair tower and four shops.

Run with:  python3 art/build.py oxgate_parking_garage_painted
Today's shape and solid (art/oxgate_parking_garage.py): every deck, ramp, column, step and opening is where it was. Stall
lines, wheel stops, lamps, oil and lane arrows are paint. The attendant is in his booth, coffee on the sill.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_parking_garage import E, FLOOR_Y, LEVEL_YS, N, RX0, RX1, RZ0, RZ1, S, SLAB_T, TX0, TX1, TZ0, TZ1, W

CONC, LIGHT, DARK, BRICK, LIME, BLUE, YEL = "#b5b0a6", "#cbc6bc", "#878279", "#8d4939", "#dcd5c7", "#2d5266", "#dba82a"
TOW = 14.4
L2, CEIL = LEVEL_YS[1], LEVEL_YS[1] - SLAB_T
SHOPS = ((-36.0, -21.12, -28.5, "#345746", ("#c0661e", "#d8d0bc", "#4f7a52", "#36648b"), "hardware"),
         (-20.88, -6.12, -13.5, "#6e3338", ("#c98a4a", "#d8a85a", "#a86a32", "#b8483a"), "bakery"),
         (-5.88, 8.88, 1.5, "#2f445c", ("#e8e2d0", "#c42f2a", "#2a2420", "#d8a02c"), "records"),
         (9.12, 24.0, 16.5, "#a6783c", ("#7a4a2a", "#2a2420", "#a86a3a", "#5a3a5a"), "shoes"))
DOORS = tuple((x, 2.4, 0.0, FLOOR_Y + 2.6) for x in (-28.5, -13.5, 1.5, 16.5))


def concrete(r, colour=CONC):
    r.fill(colour)
    r.mottle(4.0, 2.5, 0.1)
    r.mottle(0.5, 0.5, 0.06)


def stall_row(r, z_back, sgn, x0, x1):
    """z_back: the kerb end of the row (world z); sgn: which way the car bay runs out from it (+1 south)."""
    at = lambda x, z: (x - W, S - z)
    x = x0
    while x <= x1 + 0.05:
        a, b = at(x - 0.07, z_back + sgn * 6.2), at(x + 0.07, z_back)
        r.fill("#e8e6df", r.box(a[0], min(a[1], b[1]), b[0], max(a[1], b[1])), 0.85)
        if x + 2.5 <= x1 + 0.05:
            cx, cy = at(x + 1.25, z_back + sgn * 0.9)
            r.shade(r.box(cx - 0.85, cy - 0.3, cx + 0.95, cy - 0.1), "#14120e", 0.6)
            r.fill("#c8c2b4", r.box(cx - 0.9, cy - 0.12, cx + 0.9, cy + 0.12))
            ox, oy = at(x + 1.25 + float(r.rng.uniform(-0.3, 0.3)), z_back + sgn * float(r.rng.uniform(2.0, 4.0)))
            r.shade(r.oval(ox, oy, float(r.rng.uniform(0.2, 0.6)), float(r.rng.uniform(0.3, 0.9)), 0.3), "#0e0c0a", float(r.rng.uniform(0.15, 0.55)))
        x += 2.5


def asphalt(r, rows, roof=False):
    at = lambda x, z: (x - W, S - z)
    r.fill("#6a6c6e" if roof else "#56595d")
    r.mottle(9.0, 6.0, 0.16 if roof else 0.1)
    r.mottle(0.6, 0.6, 0.06)
    for z_back, sgn, x0, x1 in rows:
        stall_row(r, z_back, sgn, x0, x1)
    for x, z, way in ((-28.0, -7.4, -1), (-6.0, -7.4, -1), (16.0, -7.4, -1), (-28.0, 5.8, 1), (-6.0, 5.8, 1), (16.0, 5.8, 1)):
        cx, cy = at(x, z)
        r.fill("#e8e6df", r.box(cx - 1.3, cy - 0.12, cx + 0.7, cy + 0.12) if way > 0 else r.box(cx - 0.7, cy - 0.12, cx + 1.3, cy + 0.12), 0.8)
        r.fill("#e8e6df", r.poly([(cx + way * 0.5, cy + 0.5), (cx + way * 1.5, cy), (cx + way * 0.5, cy - 0.5)]), 0.8)
    for z in (-0.6, -2.8):                                                  # tyre tracks into the ramp's foot
        cx, cy = at(-24.0, z)
        r.shade(r.box(cx - 6, cy - 0.25, cx + 4, cy + 0.25, 0.2) * r.noise(2.0, 0.3), "#0e0c0a", 0.4)
    if roof:
        for x, z, rx in ((-30, 7, 2.2), (12, -10, 3.0), (28, 2, 1.5)):
            cx, cy = at(x, z)
            r.shade(r.oval(cx, cy, rx, rx * 0.55, 0.3), "#24303c", 0.5)


def brickface(r):
    cv.brickwork(r, BRICK)


def paint(s, st):
    p = {}
    north, south = (N + 0.32, 1, -35.0, 32.5), (S - 0.32, -1, -35.0, 20.0)
    p["ground"] = r = ot.block(s, "ground floor", E - W, S - N, 11)
    asphalt(r, ((N + 0.32, 1, -35.0, 22.5), (9.8, -1, -35.0, 20.0)))
    p["deck"] = r = ot.block(s, "deck", E - W, S - N, 11)
    asphalt(r, (north, south))
    p["roofdeck"] = r = ot.block(s, "top deck", E - W, S - N, 11)
    asphalt(r, (north, south), True)
    p["ceil"] = r = ot.block(s, "ceilings", E - W, S - N, 7)
    r.fill("#b0aca2")
    for i in range(12):
        x = -35.0 + 7.5 * i - W
        r.shade(r.box(x - 0.3, 0, x + 0.3, S - N), "#4a463c", 0.4)
    r.mottle(5.0, 4.0, 0.12)
    for lx in (-28.0, -12.0, 8.0, 24.0):
        for lz in (-9.0, 6.2):
            a, b = lx - W, S - lz
            r.light(r.box(a - 3.2, b - 1.6, a + 3.2, b + 1.6, 1.5), "#e4f0ff", 0.55)
            r.fill("#f4fbff", r.box(a - 1.8, b - 0.25, a + 1.8, b + 0.25))
    p["spandrel"] = r = ot.strip(s, "crash wall", 15.0, 1.45, 30)
    concrete(r, LIGHT)
    r.shade(r.box(0, 0.24, 15, 0.3), "#4a463c", 0.5)
    for x in (0.0, 7.5):
        r.shade(r.box(x, 0, x + 0.06, 1.45), "#4a463c", 0.55)
    r.light(r.box(0, 1.34, 15, 1.45), alpha=0.5)
    for _ in range(9):
        r.drip(float(r.rng.uniform(0.3, 14.7)), float(r.rng.choice([1.3, 0.3])), float(r.rng.uniform(0.3, 1.1)), float(r.rng.uniform(0.1, 0.5)), "#5a5040", 0.35)
    p["entry sign"] = r = ot.block(s, "entry sign", 12.0, 0.9, 40)
    r.fill(BLUE)
    r.fill("#eae4d6", r.box(0.18, 0.12, 11.82, 0.78))
    r.raised(0.18, 0.12, 11.82, 0.78, 0.05)
    for x in (0.7, 11.3):
        r.fill(YEL, r.poly([(x - 0.3, 0.25), (x + 0.3, 0.45), (x - 0.3, 0.65)]))
    r.mottle(1.0, 0.4, 0.05)
    p["cable"] = ot.flat(s, "cable", "#454c54", 0.15)
    p["column"] = r = ot.block(s, "column", 0.46, 3.4, 40)
    concrete(r, DARK)
    for i in range(5):
        r.fill(YEL, r.poly([(0, 0.25 * i), (0.46, 0.25 * i + 0.2), (0.46, 0.25 * i + 0.32), (0, 0.25 * i + 0.12)]))
    r.fill("#1c1a16", r.box(0, 1.3, 0.46, 1.34))
    r.light(r.box(0, 1.3, 0.06, 3.4), alpha=0.35)
    r.shade((1 - op.ramp(r.Y, 0, 0.5)), "#2a241c", 0.4)
    p["ramp"] = r = ot.block(s, "ramp", RX1 - RX0, 5.6, 16)
    concrete(r, "#8c8880")
    for i in range(48):
        r.shade(r.box(0.5 * i, 0.15, 0.5 * i + 0.09, 5.45), "#2a2620", 0.3)
    r.shade(r.box(0, 1.1, 24, 1.9, 0.25) + r.box(0, 3.7, 24, 4.5, 0.25), "#14120e", 0.3)
    r.fill(YEL, r.box(0, 0, 24, 0.16) + r.box(0, 5.44, 24, 5.6))
    p["kerb"] = r = ot.strip(s, "kerb", 8.0, 1.15, 24)
    concrete(r, DARK)
    for i in range(10):
        r.fill(YEL, r.poly([(0.8 * i, 0.82), (0.8 * i + 0.4, 0.82), (0.8 * i + 0.7, 1.15), (0.8 * i + 0.3, 1.15)]))
    r.drip(3.0, 0.9, 0.6, 0.6, "#3a3026", 0.4)
    p["slab"] = r = ot.strip(s, "slab edge", 6.0, SLAB_T, 40)
    concrete(r, CONC)
    r.shade(r.box(0, 0, 6, 0.05), "#3a362c", 0.6)

    def block_face(name, long, high, px, fn):
        r = ot.block(s, name, long, high, px)
        fn(r)
        return r
    p["east in"] = block_face("east wall", 29.0, CEIL, 18, lambda r: (concrete(r, LIGHT), r.fill(YEL, r.box(0, 1.0, 29, 1.16)),
                                                                     cv.grime(r, 10, 1.0, 0.4)))
    p["fire"] = r = ot.strip(s, "fire wall", 12.0, CEIL, 24)
    concrete(r, CONC)
    r.fill(YEL, r.box(0, 1.0, 12, 1.16))
    r.fill("#c82d26", r.box(5.6, 1.3, 6.0, 2.1))                              # an extinguisher box, a level number bar
    r.fill("#e8e2d0", r.box(5.66, 1.75, 5.94, 2.0))
    r.fill(BLUE, r.box(1.0, 2.2, 3.0, 2.7))
    r.shade((1 - op.ramp(r.Y, 0, 0.8)), "#2a241c", 0.45)

    # ------------------------------------------------ Main Street
    for i, name in enumerate(("front west", "front east")):
        p[name] = r = ot.block(s, name, 31.0, CEIL, 30)
        brickface(r)
        base = -38.0 + 31.0 * i
        for x0, x1, door, accent, goods, kind in SHOPS:
            if not (base <= door < base + 31.0):
                continue
            m = door - base
            r.fill(accent, r.box(m - 7.3, 2.62, m + 7.3, 3.14))
            r.fill("#eae4d6", r.box(m - 3.2, 2.7, m + 3.2, 3.06))
            r.raised(m - 3.2, 2.7, m + 3.2, 3.06, 0.04)
            r.shade(r.box(m - 7.3, 2.52, m + 7.3, 2.62), "#2a1a14", 0.5)
            for a, b in ((m - 6.7, m - 1.55), (m + 1.55, m + 6.7)):
                r.fill(LIME, r.box(a - 0.12, 0, b + 0.12, 0.6))
                r.fill(accent, r.box(a - 0.1, 0.6, b + 0.1, 2.56))
                w = (b - a) / 3
                for k in range(3):
                    op.pane(r, a + k * w + 0.05, 0.68, a + (k + 1) * w - 0.05, 2.46, seed_x=door + k + a, lights=True)
                x = a + 0.3
                while x < b - 0.5:
                    r.fill(goods[int(r.rng.integers(len(goods)))], r.box(x, 0.72, x + float(r.rng.uniform(0.25, 0.45)), float(r.rng.uniform(1.0, 1.5))), 0.75)
                    x += float(r.rng.uniform(0.55, 0.9))
            r.fill(accent, r.box(m - 1.32, 0, m - 1.2, 2.62) + r.box(m + 1.2, 0, m + 1.32, 2.62))
        r.shade((1 - op.ramp(r.Y, 0, 0.7)) * (0.3 + 0.7 * r.noise(1.0, 0.3)), "#3a2e20", 0.45)
    p["brick"] = r = ot.strip(s, "plain brick", 9.0, CEIL, 32)
    brickface(r)
    cv.grime(r, 5, 1.0, 0.45)

    # ------------------------------------------------ the stair tower, outside
    def tower_face(name, long, colour, glass=None, sign=None, joint=False):
        r = ot.block(s, name, long, TOW, 30)
        if colour == BRICK:
            brickface(r)
        else:
            concrete(r, colour)
            y = LEVEL_YS[1]
            while y < TOW:
                r.shade(r.box(0, y - SLAB_T, long, y - SLAB_T + 0.05), "#4a463c", 0.5)
                y += 3.4
        if glass:
            a, b = glass
            r.fill(LIME, r.box(a - 0.25, 3.75, b + 0.25, 13.45))
            for k in range(3):
                for j in range(7):
                    x0, y0 = a + k * (b - a) / 3, 4.0 + j * 1.3
                    op.pane(r, x0 + 0.05, y0 + 0.05, x0 + (b - a) / 3 - 0.05, y0 + 1.25, seed_x=j * 1.9 + k + long, lights=True)
        if sign:
            a, b = sign
            r.fill(BLUE, r.box(a - 0.15, 12.9, b + 0.15, 14.2))
            r.fill("#eae4d6", r.box(a, 13.02, b, 14.08))
            r.raised(a, 13.02, b, 14.08, 0.08)
        cv.band(r, TOW - 0.3, TOW, LIME)
        r.shade((1 - op.ramp(r.Y, 0, 1.0)), "#3a2e20", 0.35)
        for _ in range(6):
            r.drip(float(r.rng.uniform(0.4, long - 0.4)), TOW - 0.3, float(r.rng.uniform(0.8, 3.0)), float(r.rng.uniform(0.2, 0.5)), "#4a4034", 0.3)
        return r
    p["tower s"] = r = tower_face("tower south", TX1 - TX0, BRICK, (27.5 - TX0 - 2.3, 27.5 - TX0 + 2.3), (31.0 - TX0 - 5.2, 31.0 - TX0 + 5.2))
    d = 32.2 - TX0
    r.fill(LIME, r.box(d - 1.35, 0, d + 1.35, 2.9))
    r.light(r.oval(d, 2.7, 1.2, 0.5, 0.5), "#ffe6b0", 0.5)
    p["tower e"] = tower_face("tower east", TZ1 - TZ0, BRICK, (TZ1 - 14.5 - 2.4, TZ1 - 14.5 + 2.4), (TZ1 - 14.5 - 3.6, TZ1 - 14.5 + 3.6))
    p["tower n"] = r = tower_face("tower north", TX1 - TX0, LIGHT)
    for ly in LEVEL_YS:
        x = TX1 - 27.5
        r.fill(BLUE, r.box(x - 1.05, ly, x + 1.05, ly + 2.55))
        r.fill("#eae4d6", r.box(x + 1.3, ly + 1.5, x + 1.9, ly + 2.1))
        r.fill(BLUE, r.poly([(x + 1.42, ly + 1.65), (x + 1.6, ly + 1.95), (x + 1.78, ly + 1.65)]))
    p["tower w"] = tower_face("tower west", TZ1 - TZ0, LIGHT)
    p["roof"] = r = ot.block(s, "tower roof", 14.4, 9.4, 14)
    op.tar(r)
    r.fill("#6a6e70", r.box(9.0, 3.0, 12.0, 6.0))
    p["lime"] = ot.flat(s, "limestone", LIME, 0.1)

    # ------------------------------------------------ the booth
    p["booth"] = r = ot.block(s, "booth", 3.4, 2.2, 56)
    r.fill(BLUE)
    for x0 in (0.14, 1.24, 2.34):
        r.fill("#1c2a34", r.box(x0 - 0.05, 0.9, x0 + 0.97, 1.95))
        op.pane(r, x0, 0.95, x0 + 0.92, 1.9, seed_x=x0, lights=True)
    r.fill("#b07a5a", r.oval(1.7, 1.45, 0.14, 0.17))                            # the attendant and his coffee
    r.fill("#3a4a62", r.poly([(1.35, 0.95), (2.05, 0.95), (1.92, 1.28), (1.48, 1.28)]))
    r.fill("#c8a02c", r.box(1.54, 1.55, 1.9, 1.66))
    r.fill("#f4f0e4", r.box(2.6, 0.95, 2.74, 1.13))
    r.fill(YEL, r.box(0, 0.7, 3.4, 0.82))
    cv.grime(r, 3, 0.5, 0.4)
    p["booth end"] = r = ot.block(s, "booth end", 1.9, 2.2, 56)
    r.fill(BLUE)
    r.fill("#1c2a34", r.box(0.2, 0.9, 1.7, 1.95))
    op.pane(r, 0.27, 0.95, 1.63, 1.9, seed_x=5.0, lights=True)
    r.fill(YEL, r.box(0, 0.7, 1.9, 0.82))
    r.fill("#e8e2d0", r.box(0.6, 0.25, 1.3, 0.6))
    p["yellow"] = r = ot.strip(s, "yellow", 3.0, 0.4, 40)
    r.fill(YEL)
    for i in range(8):
        r.fill("#24221c", r.poly([(0.4 * i, 0), (0.4 * i + 0.16, 0), (0.4 * i + 0.36, 0.4), (0.4 * i + 0.2, 0.4)]))
    r.mottle(0.3, 0.2, 0.12)

    # ------------------------------------------------ inside: the shops
    for x0, x1, door, accent, goods, kind in SHOPS:
        r = ot.block(s, kind + " wall", 15.0, CEIL, 24)
        r.fill("#ece7de")
        r.fill(accent, r.box(0, 0, 15, 1.0))
        r.fill("#8a7a62", r.box(0, 1.0, 15, 1.08))
        r.mottle(2.0, 1.4, 0.07)
        for x in (2.0, 11.0):
            r.fill(accent, r.box(x, 1.55, x + 2.0, 2.55))
            r.fill("#e8e2d0", r.box(x + 0.12, 1.67, x + 1.88, 2.43))
            r.fill(goods[1], r.oval(x + 1.0, 2.05, 0.4, 0.3))
        r.shade(r.box(0, CEIL - 0.6, 15, CEIL) * op.ramp(r.Y, CEIL - 0.6, CEIL), "#4a3c2c", 0.35)
        p[kind] = r
        p[kind + " shelf"] = r = ot.block(s, kind + " shelves", 6.2, 2.0, 40)
        r.fill("#4c3120")
        r.fill("#c8b89c", r.box(0.1, 0.1, 6.1, 1.9))
        for y in (0.12, 0.57, 1.02, 1.47):
            r.fill("#3e2618", r.box(0.1, y - 0.05, 6.1, y))
            x = 0.18
            while x < 5.8:
                w, h = float(r.rng.uniform(0.12, 0.32)), float(r.rng.uniform(0.16, 0.36))
                r.fill(goods[int(r.rng.integers(len(goods)))], r.box(x, y, x + w, y + h))
                if kind == "records":
                    r.fill("#14120e", r.oval(x + w / 2, y + h / 2, w * 0.35, w * 0.35))
                x += w + float(r.rng.uniform(0.02, 0.1))
        p[kind + " top"] = r = ot.block(s, kind + " counter", 3.94, 0.96, 60)
        r.fill(LIME)
        r.mottle(1.0, 0.3, 0.08)
        r.fill("#2a2d30", r.box(0.4, 0.2, 0.95, 0.72))
        r.fill("#8fd0a0", r.box(0.48, 0.55, 0.87, 0.68))
        for k in range(4):
            r.fill(goods[k], r.box(2.1 + 0.4 * k, 0.3 + 0.08 * (k % 2), 2.4 + 0.4 * k, 0.62))
    p["oak"] = r = ot.strip(s, "oak", 3.8, 0.96, 40)
    r.fill("#8a5e3b")
    r.mottle(1.2, 0.1, 0.16)
    for i in range(4):
        r.raised(0.95 * i + 0.1, 0.12, 0.95 * i + 0.85, 0.82, 0.05, sunk=True)
    p["boards"] = r = ot.block(s, "shop floor", 15.0, 8.6, 30)
    r.fill("#8a6a48")
    for i in range(44):
        r.shade(r.box(0, 0.2 * i, 15, 0.2 * i + 0.025), "#2a1a0c", 0.45)
    r.mottle(2.0, 2.0, 0.14)
    r.light(r.oval(7.5, 1.0, 1.4, 4.0, 1.0) * r.noise(0.6, 1.0), "#e8c890", 0.3)
    p["shop ceil"] = r = ot.block(s, "shop ceiling", 15.0, 8.6, 20)
    r.fill("#d8d4c8")
    r.mottle(2.0, 2.0, 0.07)
    r.light(r.box(3.0, 2.4, 12.0, 6.4, 1.6), "#ffe8b0", 0.5)
    r.fill("#fff6d4", r.box(3.75, 2.9, 11.25, 3.15) + r.box(3.75, 5.5, 11.25, 5.75))

    # ------------------------------------------------ inside: the stair tower
    p["stairwell"] = r = ot.strip(s, "stairwell", 6.8, 3.4, 30)
    concrete(r, "#d0ccc0")
    r.fill("#5a6a70", r.box(0, 0, 6.8, 1.1))
    r.fill("#c82d26", r.box(0, 1.1, 6.8, 1.18))
    r.shade(r.box(0, 0, 6.8, 0.25), "#2a241c", 0.45)
    r.drip(2.0, 3.0, 1.6, 0.3, "#6a5a44", 0.3)
    r.fill("#e8e2d0", r.box(4.6, 1.7, 5.4, 2.4))
    for k in range(4):
        r.fill("#4a5a62", r.box(4.68, 1.8 + 0.14 * k, 5.3 - 0.1 * (k % 2), 1.86 + 0.14 * k))
    p["lift"] = r = ot.block(s, "lift doors", 4.2, 3.4, 40)
    concrete(r, DARK)
    r.fill("#2a2e32", r.box(1.35, 0, 2.85, 2.45))
    r.fill("#9aa2a8", r.box(1.45, 0, 2.75, 2.3))
    r.shade(r.box(2.08, 0, 2.12, 2.3), "#1c2024", 0.8)
    r.fill("#f6c860", r.box(1.95, 2.33, 2.25, 2.43))
    r.fill("#c8a02c", r.box(3.0, 1.05, 3.14, 1.35))
    r.fill("#e8e2d0", r.box(0.45, 1.3, 1.1, 1.75))                              # an out-of-order card, taped on
    r.fill("#c42f2a", r.box(0.52, 1.55, 1.03, 1.66))
    p["step"] = r = ot.block(s, "step", 1.56, 0.33, 60)
    concrete(r, LIGHT)
    r.fill(YEL, r.box(0, 0.25, 1.56, 0.33))
    r.shade(r.oval(0.78, 0.15, 0.4, 0.14, 0.1), "#3a2e20", 0.3)
    p["landing"] = r = ot.block(s, "landing", 13.2, 8.4, 16)
    concrete(r, "#aaa69c")
    r.shade(r.oval(3.5, 4.0, 1.6, 2.4, 1.2), "#3a3024", 0.3)
    r.fill("#d8d2c0", r.line(8.0, 2.0, 8.3, 2.1, 0.12))
    p["under"] = ot.flat(s, "soffit", "#8a867c", 0.14)
    p["steel"] = ot.flat(s, "steel", "#454c54", 0.18)
    return p


# ------------------------------------------------------------------ shapes
def plane(t, r, x0, x1, z0, z1, y, down=False):
    """A level face over (x0..x1, z0..z1) showing that part of a plan of the whole lot."""
    pts = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
    at = [(x - W, S - z) for x, _, z in pts]
    if down:
        pts, at = pts[::-1], at[::-1]
    sh.shape(t, r, pts, at)


def slope(t, r, pts, L, h):
    sh.shape(t, r, pts, [(0, 0), (L, 0), (L, h), (0, h)])


def crash_wall(t, p, way, at, a0, a1, y0, y1, inner, cables, far):
    """A perimeter beam, its outer face at `at` looking `way`; cables: (y, ...) strung above it."""
    out = 1 if way in ("south", "east") else -1
    back = {"south": "north", "north": "south", "east": "west", "west": "east"}[way]
    t.face(way, a0, a1, y0, y1, at, p["spandrel"], ground=False, Y0=y0)
    if far:
        return
    t.face(back, a0, a1, y1 - inner, y1, at - out * 0.32, p["spandrel"], ground=False, Y0=y1 - 1.45)
    b0, b1 = sorted((at, at - out * 0.32))
    if way in ("south", "north"):
        t.flat_up(a0, a1, b0, b1, y1, p["spandrel"], whole=True)
    else:
        t.flat_up(b0, b1, a0, a1, y1, p["spandrel"], whole=True)
    for y in cables:
        for face_way in (way, back):
            t.face(face_way, a0, a1, y - 0.035, y + 0.035, at - out * 0.16, p["cable"], whole=True, ground=False)


def from_far(t, p):
    """Decks, their beams, a few columns, the tower and Main Street: nothing else reads from far off."""
    for k, y in enumerate(LEVEL_YS[1:]):
        plane(t, p["roofdeck"] if k == 2 else p["deck"], W, E, N, S if k < 2 else S, y + 0.015)
        for way, a0, a1, at in (("north", W, E, N), ("south", W, TX0, S), ("west", N, S, W), ("east", N, TZ0, E)):
            t.face(way, a0, a1, y - SLAB_T, y + 1.15, at, p["spandrel"], ground=False, Y0=y - SLAB_T)
    plane(t, p["ground"], W, E, N, 10.0, FLOOR_Y + 0.015)
    for x in (-35.0, -20.0, -5.0, 10.0):
        t.face("south", x - 0.23, x + 0.23, L2, LEVEL_YS[3], S - 0.34, p["column"], whole=True, ground=False)
        t.face("north", x - 0.23, x + 0.23, 0.0, LEVEL_YS[3], N + 0.34, p["column"], whole=True, ground=False)
    for way, a0, a1, at, r in (("south", W, -7.0, S, "front west"), ("south", -7.0, TX0, S, "front east"), ("west", 10.0, S, W, "brick"),
                               ("east", N, -14.2, E, "east in"), ("east", 0.2, 10.0, E, "east in")):
        t.face(way, a0, a1, 0, CEIL, at, p[r], whole=r.startswith("front"))
    for way, a0, a1, at, r in (("south", TX0, TX1, TZ1, "tower s"), ("east", TZ0, TZ1, TX1, "tower e"),
                               ("north", TX0, TX1, TZ0, "tower n"), ("west", TZ0, TZ1, TX0, "tower w")):
        t.face(way, a0, a1, 0, TOW, at, p[r], whole=True)
    t.flat_up(TX0, TX1, TZ0, TZ1, TOW, p["roof"], whole=True)


def model(t, p, st, far):
    t.stretch = True
    if far:
        return from_far(t, p)
    tower_z = TZ1
    # ------------------------------------------------ floors, decks, ceilings
    plane(t, p["ground"], W, E, N, 10.0, FLOOR_Y + 0.015)
    strips = ((W, E, N, RZ0), (W, RX0, RZ0, RZ1), (RX1, E, RZ0, RZ1), (W, E, RZ1, TZ0), (W, TX0, TZ0, S))
    for k, y in enumerate(LEVEL_YS[1:]):
        for x0, x1, z0, z1 in strips:
            plane(t, p["roofdeck"] if k == 2 else p["deck"], x0, x1, z0, z1, y + 0.015)
            plane(t, p["ceil"], x0, x1, z0, z1, y - SLAB_T, down=True)
        if not far:                                                            # the slab's edges round the ramp's well
            t.face("south", RX0, RX1, y - SLAB_T, y, RZ0, p["slab"], ground=False)
            t.face("north", RX0, RX1, y - SLAB_T, y, RZ1, p["slab"], ground=False)
            t.face("east", RZ0, RZ1, y - SLAB_T, y, RX0, p["slab"], whole=True, ground=False)
            t.face("west", RZ0, RZ1, y - SLAB_T, y, RX1, p["slab"], whole=True, ground=False)
        cables = (y + 1.65, y + 2.15)
        top = y + 1.15
        crash_wall(t, p, "north", N, W, E, y - SLAB_T, top, 1.15, cables, far)
        crash_wall(t, p, "south", S, W, TX0, y - SLAB_T, top, 1.15, cables, far)
        crash_wall(t, p, "west", W, N, S, y - SLAB_T, top, 1.15, cables, far)
        crash_wall(t, p, "east", E, N, TZ0, y - SLAB_T, top, 1.15, cables, far)
    t.face("east", -13.0, -1.0, L2 + 0.13, L2 + 1.03, E + 0.04, p["entry sign"], whole=True, ground=False)
    crash_wall(t, p, "north", N, W, E, 0.0, FLOOR_Y + 1.155, 1.15, (), far)
    crash_wall(t, p, "west", W, N, 10.0, 0.0, FLOOR_Y + 1.155, 1.15, (), far)
    # ------------------------------------------------ columns
    xs = [-35.0 + i * 7.5 for i in range(10)]
    top = LEVEL_YS[3] + 1.15
    cols = [(x, N + 0.34, 0.0) for x in xs] + [(x, S - 0.34, L2) for x in xs if x <= 20.0]
    cols += [(x, z, 0.0) for x in (-35.0, -20.0, 10.0, 25.0) for z in (-4.35, 2.75)]
    cols += [(W + 0.34, z, 0.0) for z in (-10.0, 0.0, 10.0)] + [(E - 0.34, z, 0.0) for z in (-16.0, 4.0)]
    for x, z, y0 in (cols if not far else cols[::3]):
        y1 = LEVEL_YS[3] if z in (-4.35, 2.75) else top
        y = y0
        while y < y1 - 0.1:                                                     # one face a storey, so the bands repeat
            step = y1 - y if far else min(3.4, y1 - y)
            for way, a, at in (("south", x, z + 0.23), ("north", x, z - 0.23), ("east", z, x + 0.23), ("west", z, x - 0.23)):
                t.face(way, a - 0.23, a + 0.23, y, y + step, at, p["column"], whole=True, ground=False)
            y += step
    # ------------------------------------------------ ramps and their kerbs
    for k in range(3):
        lo, hi = LEVEL_YS[k], LEVEL_YS[k + 1]
        z0, z1 = RZ0 + 0.2, RZ1 - 0.2
        slope(t, p["ramp"], [(RX0, lo + 0.02, z1), (RX1, hi + 0.02, z1), (RX1, hi + 0.02, z0), (RX0, lo + 0.02, z0)], 24.0, 5.6)
        slope(t, p["under"], [(RX0, lo - SLAB_T, z0), (RX1, hi - SLAB_T, z0), (RX1, hi - SLAB_T, z1), (RX0, lo - SLAB_T, z1)], 1.0, 0.7)
        for a, b in ((RZ0, RZ0 + 0.2), (RZ1 - 0.2, RZ1)):
            slope(t, p["kerb"], [(RX0, lo - SLAB_T, b), (RX1, hi - SLAB_T, b), (RX1, hi + 0.85, b), (RX0, lo + 0.85, b)], 8.0, 1.15)
            slope(t, p["kerb"], [(RX1, hi - SLAB_T, a), (RX0, lo - SLAB_T, a), (RX0, lo + 0.85, a), (RX1, hi + 0.85, a)], 8.0, 1.15)
            slope(t, p["slab"], [(RX0, lo + 0.85, b), (RX1, hi + 0.85, b), (RX1, hi + 0.85, a), (RX0, lo + 0.85, a)], 6.0, SLAB_T)
            for x, y, way in ((RX0, lo, "west"), (RX1, hi, "east")):
                t.face(way, a, b, y - SLAB_T, y + 0.85, x, p["kerb"], whole=True, ground=False)
    # ------------------------------------------------ Main Street, the side street, the booth
    door = () if far else DOORS
    t.wall("south", S, W, -7.0, 0, CEIL, p["front west"], door)
    t.wall("south", S, -7.0, TX0, 0, CEIL, p["front east"], door)
    t.wall("west", W, 10.0, S, 0, CEIL, p["brick"])
    t.wall("east", E, N, 10.0, 0, CEIL, p["east in"], ((-12.0, 4.4, 0.0, CEIL), (-2.0, 4.4, 0.0, CEIL)))
    # ------------------------------------------------ the stair tower
    t.wall("south", tower_z, TX0, TX1, 0, TOW, p["tower s"], () if far else ((32.2, 2.2, 0.0, FLOOR_Y + 2.6),))
    t.wall("east", TX1, TZ0, TZ1, 0, TOW, p["tower e"])
    doors4 = () if far else tuple((27.5, 1.8, ly if ly > 1 else 0.0, ly + 2.4) for ly in LEVEL_YS)
    t.wall("north", TZ0, TX0, TX1, 0, TOW, p["tower n"], doors4)
    t.wall("west", TX0, TZ0, TZ1, 0, TOW, p["tower w"])
    t.box((31.0, TOW + 0.06, 14.5), (14.4, 0.28, 9.4), p["lime"], sides="SNEWUD", per={"U": p["roof"]})
    if far:
        return
    # booth
    t.box((34.45, FLOOR_Y + 0.1, -7.0), (5.8, 0.2, 2.7), p["yellow"], sides="SNEWU", per={"U": p["slab"]})
    t.box((34.6, FLOOR_Y + 1.3, -7.0), (3.4, 2.2, 1.9), p["booth"], sides="SNEW", per={"E": p["booth end"], "W": p["booth end"]})
    t.box((34.6, FLOOR_Y + 2.46, -7.0), (3.7, 0.12, 2.2), p["yellow"], sides="SNEWU", per={"U": p["under"]})
    for sz in (-1, 1):
        t.box((32.1, FLOOR_Y + 0.55, -7.0 + sz * 1.1), (0.36, 1.1, 0.36), p["yellow"], sides="SNEWU")
    cv.reveals(t, "south", S, 0.44, DOORS, p["lime"])
    cv.reveals(t, "east", E, 0.44, ((-12.0, 4.4, 0.0, CEIL), (-2.0, 4.4, 0.0, CEIL)), p["slab"])
    cv.reveals(t, "south", TZ1, 0.4, ((32.2, 2.2, 0.0, FLOOR_Y + 2.6),), p["lime"])
    cv.reveals(t, "north", TZ0, 0.4, tuple((27.5, 1.8, ly, ly + 2.4) for ly in LEVEL_YS), p["steel"])
    # the fire wall, seen from the garage, and the east wall's inner face
    t.face("north", W, TX0, 0, CEIL, 9.84, p["fire"])
    t.wall("west", E - 0.44, N, 10.0, 0, CEIL, p["east in"], ((-12.0, 4.4, 0.0, CEIL), (-2.0, 4.4, 0.0, CEIL)))

    # ------------------------------------------------------------- inside
    t.inside()
    for i, (x0, x1, mid, accent, goods, kind) in enumerate(SHOPS):
        z0, z1 = 10.16, S - 0.44
        t.flat_up(x0, x1, z0, z1, FLOOR_Y + 0.01, p["boards"], whole=True)
        t.flat_up(x0, x1, z0, z1, CEIL - 0.01, p["shop ceil"], down=True, whole=True)
        t.face("south", x0, x1, 0, CEIL, z0, p[kind], whole=True)
        t.face("east", z0, z1, 0, CEIL, x0, p[kind], whole=True)
        t.face("west", z0, z1, 0, CEIL, x1, p[kind], whole=True)
        t.wall("north", z1, x0, x1, 0, CEIL, p[kind], (DOORS[i],))
        cx = (-36.0 + 15.0 * i) + 7.5
        t.box((cx, FLOOR_Y + 0.48, 12.2), (3.8, 0.96, 0.85), p["oak"], sides="SNEW")
        t.box((cx, FLOOR_Y + 0.99, 12.2), (3.94, 0.06, 0.96), p[kind + " top"], sides="SNEWU", per={q: p["lime"] for q in "SNEW"})
        for sx, rx, face in ((-1, -36.0 + 15.0 * i + 0.55, "E"), (1, -21.0 + 15.0 * i - 0.55, "W")):
            t.box((rx, FLOOR_Y + 1.0, 14.5), (0.58, 2.0, 6.2), p["oak"], sides="SNU" + face, per={face: p[kind + " shelf"]})
        for sx in (-1, 1):
            t.box((mid + sx * 1.12, FLOOR_Y + 1.26, S - 0.94), (0.07, 2.52, 0.92), p["steel"], sides="EW")
    # the tower's insides: walls, landings, the lift shaft, the switchback stair
    ix0, ix1, iz0, iz1 = TX0 + 0.4, TX1 - 0.4, TZ0 + 0.4, TZ1 - 0.4
    for y in (0.0, 3.4, 6.8, 10.2):
        y1 = min(y + 3.4, TOW - 0.28)
        ly = LEVEL_YS[int(round(y / 3.4))]
        t.wall("north", iz1, ix0, ix1, y, y1, p["stairwell"], ((32.2, 2.2, 0.0, FLOOR_Y + 2.6),) if y == 0 else (), Y0=y)
        t.wall("south", iz0, ix0, ix1, y, y1, p["stairwell"], ((27.5, 1.8, ly if y else 0.0, ly + 2.4),), Y0=y)
        t.wall("east", ix0, iz0, iz1, y, y1, p["stairwell"], Y0=y)
        t.wall("west", ix1, iz0, iz1, y, y1, p["stairwell"], Y0=y)
    t.flat_up(ix0, ix1, iz0, iz1, FLOOR_Y + 0.01, p["landing"], whole=True)
    t.flat_up(ix0, ix1, iz0, iz1, TOW - 0.29, p["under"], down=True, whole=True)
    for y in (0.0, 3.4, 6.8, 10.2):
        t.face("west", 12.3, 16.5, y, min(y + 3.4, TOW - 0.28), 34.45, p["lift"], Y0=y, A0=12.3, A1=16.5)
    for way, z in (("north", 12.3), ("south", 16.5)):
        t.face(way, 34.45, 37.55, 0, TOW - 0.28, z, p["stairwell"])
    for y in LEVEL_YS[1:]:
        for x0, x1, z0, z1 in ((ix0, 37.6, 10.4, 12.4), (30.4, 34.4, 12.4, 18.6)):
            t.flat_up(x0, x1, z0, z1, y, p["landing"], whole=True)
            t.flat_up(x0, x1, z0, z1, y - 0.24, p["under"], down=True, whole=True)
        t.face("south", ix0, 30.4, y - 0.24, y, 12.4, p["slab"], ground=False)
        t.face("west", 12.4, 18.6, y - 0.24, y, 30.4, p["slab"], ground=False)
        t.face("south", 30.4, 34.4, y - 0.24, y, 18.6, p["slab"], ground=False)
    for k in range(3):
        lo, hi = LEVEL_YS[k], LEVEL_YS[k + 1]
        dy = (hi - lo) / 18
        mid = lo + 9 * dy
        for n in range(9):
            for x, ty, tz, north in ((25.78, lo + (n + 1) * dy, 12.55 + n * 0.3, True), (29.22, mid + (n + 1) * dy, 14.95 - n * 0.3, False)):
                z0, z1 = tz - 0.16, tz + 0.16
                t.flat_up(x - 0.78, x + 0.78, z0, z1, ty, p["step"], whole=True)
                t.face("north" if north else "south", x - 0.78, x + 0.78, ty - dy, ty, z0 if north else z1, p["step"], whole=True, ground=False)
                for way, fx in (("east", x + 0.78), ("west", x - 0.78)):
                    t.face(way, z0, z1, ty - dy, ty, fx, p["slab"], whole=True, ground=False)
        for x, z_lo, z_hi, y0, y1 in ((25.78, 12.4, 15.1, lo, mid), (29.22, 15.1, 12.4, mid, hi)):
            a, b = (x - 0.78, x + 0.78) if z_hi > z_lo else (x + 0.78, x - 0.78)
            slope(t, p["under"], [(a, y0 - 0.02, z_lo), (b, y0 - 0.02, z_lo), (b, y1 - dy, z_hi), (a, y1 - dy, z_hi)], 1.0, 0.7)
        t.box((27.6, mid - 0.11, 16.45), (5.6, 0.22, 2.7), p["slab"], sides="SNEWUD", per={"U": p["landing"], "D": p["under"]})
        t.box((27.5, mid, 13.75), (0.14, 3.4, 2.7), p["steel"], sides="SNEW")


ot.build(__file__, "oxgate_parking_garage", {"": {"seed": 554}}, paint, model,
         "Oxgate's downtown parking garage, painted: four open decks on columns, three ramps, a pay booth at the side-street "
         "entrance and exit, four shops on Main Street and the glazed stair and lift tower, blank sign boards.")
