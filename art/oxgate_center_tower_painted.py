"""Oxgate Center Tower, painted: bank, three shops, office lobby and hotel drop-off under fourteen precast storeys.

Run with:  python3 art/build.py oxgate_center_tower_painted
Today's shape and solid (art/oxgate_center_tower.py). Windows, fronts, lifts and shelves are pictures; the piers, belt,
parapets, penthouse, drive-through piers and the furniture are shapes. Somebody works here: the guard's coffee and paper,
deposit slips at the bank, the hotel's bell and a guest's bags left by the desk.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_trade as ot
from oxgate_center_tower import (BELT_TOP_Y, CROWN_H, DROP_X, E, F2_Y, FLOOR_Y, N, OFF_TOP_Y, PODIUM_H, S, T, TW_CX,
                                 TW_CZ, TW_E, TW_N, TW_S, TW_W, W)

PRE, WARM, DARK, GRAN, BRONZE, BRASS = "#d8d1c4", "#dfd6c7", "#aba395", "#3e4247", "#463c31", "#c49c49"
ACC, SIGN, PLASTER, WALNUT, OAK, MARBLE = "#2d4c5c", "#eae4d6", "#ece7de", "#583726", "#8d613e", "#e5e0d6"
LOW = 4.56                                                                  # the ground floor's ceiling
DECK, RDECK = PODIUM_H - 0.12, CROWN_H - 0.2
HW = 16.4


def concrete(r, colour=PRE, joint=1.4):
    r.fill(colour)
    y = joint
    while y < r.mh:
        r.shade(r.box(0, y, r.mw, y + 0.05), "#6a6050", 0.3)
        y += joint
    r.mottle(5.0, 4.0, 0.08)
    r.mottle(0.5, 1.8, 0.04)


def dirty(r, high=1.2, amount=0.4, runs=10):
    r.shade((1 - op.ramp(r.Y, 0.0, high)) * (0.35 + 0.65 * r.noise(1.2, 0.5)), "#4e4230", amount)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0.3, r.mw - 0.3)), r.mh, float(r.rng.uniform(0.8, 3.0)), float(r.rng.uniform(0.15, 0.6)), "#6a5c48", 0.22)


def window(r, x0, y0, x1, y1, seed, blind=0.0, frame=BRONZE):
    r.fill(frame, r.box(x0 - 0.09, y0 - 0.1, x1 + 0.09, y1 + 0.1))
    op.pane(r, x0, y0, x1, y1, seed_x=seed, blind=blind, lights=True)
    r.light(r.box(x0 - 0.09, y0 - 0.1, x1 + 0.09, y0 - 0.03), alpha=0.5)
    r.shade(r.box(x0 - 0.1, y0 - 0.35, x1 + 0.1, y0 - 0.1), "#4a3c2c", 0.3)


def board(r, x0, y0, x1, y1, trim):
    r.shade(r.box(x0 + 0.1, y0 - 0.15, x1 + 0.1, y0), "#2a2018", 0.45)
    r.fill(trim, r.box(x0, y0, x1, y1))
    r.fill(SIGN, r.box(x0 + 0.3, y0 + 0.16, x1 - 0.3, y1 - 0.16))
    r.raised(x0 + 0.3, y0 + 0.16, x1 - 0.3, y1 - 0.16, 0.08)
    r.mottle(2.0, 0.6, 0.04)


def show(r, x0, x1, y0, y1, step, seed, wares=None):
    """A lit display window with mullions; wares: colours of things on show."""
    r.fill(BRONZE, r.box(x0 - 0.08, y0 - 0.08, x1 + 0.08, y1 + 0.08))
    n = max(1, round((x1 - x0) / step))
    w = (x1 - x0) / n
    for i in range(n):
        op.pane(r, x0 + i * w + 0.04, y0, x0 + (i + 1) * w - 0.04, y1, seed_x=seed + i, lights=True)
    if wares:
        x = x0 + 0.2
        while x < x1 - 0.45:
            h = float(r.rng.uniform(0.2, 0.7))
            r.fill(wares[int(r.rng.integers(len(wares)))], r.box(x, y0 + 0.05, x + float(r.rng.uniform(0.2, 0.4)), y0 + h), 0.75)
            x += float(r.rng.uniform(0.45, 0.75))


def paint(s, st):
    p = {}
    # ------------------------------------------------ the ground floor's fronts
    def ground(name, long, px):
        r = ot.block(s, name, long, LOW, px)
        concrete(r, PRE, 1.14)
        return r

    def base(r):
        r.fill(GRAN, r.box(0, 0, r.mw, 0.6))
        r.shade(r.box(0, 0.56, r.mw, 0.62), "#14161a", 0.6)
        dirty(r)

    # south, west half: x = world x - DROP_X (0..34): three shops
    p["south a"] = r = ground("shops", 34.0, 30)
    base(r)
    for k, (mid, c, wares) in enumerate(((-17.3, "#335444", ("#7a4a2a", "#2a2420", "#a86a3a", "#d8d0bc")),
                                          (-8.0, "#6b3438", ("#d8a85a", "#e8d8b8", "#b8483a", "#c98a4a")),
                                          (1.3, "#2f445c", ("#c0661e", "#4f7a52", "#9e3832", "#d8d2c0")))):
        x = mid - DROP_X
        r.fill(c, r.box(x - 4.5, 3.0, x + 4.5, 3.9))
        r.fill(c, r.box(x - 4.55, 0, x - 4.3, 3.0) + r.box(x + 4.3, 0, x + 4.55, 3.0))
        board(r, x - 2.8, 3.1, x + 2.8, 3.8, c)
        for a, b in ((x - 4.1, x - 1.45), (x + 1.45, x + 4.1)):
            show(r, a, b, 0.72, 2.6, 1.35, k * 7 + a, wares)
        r.fill(BRONZE, r.box(x - 1.32, 0, x - 1.2, 2.72) + r.box(x + 1.2, 0, x + 1.32, 2.72) + r.box(x - 1.32, 2.6, x + 1.32, 2.72))
        r.fill("#e8c870", r.oval(x + 1.9, 2.3, 0.08, 0.08))
    # south, east half: x = world x - 4 (0..34): the bank
    p["south b"] = r = ground("bank", 34.0, 30)
    base(r)
    for sx in (-1, 1):
        a, b = 18.0 + sx * 7.8 - 4.8, 18.0 + sx * 7.8 + 4.8
        show(r, a, b, 0.66, 3.0, 1.6, 40 + sx)
        r.fill(GRAN, r.box(a - 0.1, 0, b + 0.1, 0.6))
    r.fill(GRAN, r.box(12.4, 3.0, 23.6, 4.2) + r.box(15.9, 0, 16.4, 3.0) + r.box(19.6, 0, 20.1, 3.0))
    board(r, 12.8, 3.1, 23.2, 4.12, GRAN)
    for x in (16.15, 19.85):
        r.fill(BRASS, r.oval(x, 2.3, 0.14, 0.22))
    r.fill(BRASS, r.box(14.7, 1.3, 15.2, 1.7))                              # night deposit
    r.fill("#2a241a", r.box(14.8, 1.52, 15.1, 1.58))
    # east side street: x = S - world z (0..38)
    p["east"] = r = ground("east front", 38.0, 27)
    base(r)
    at = lambda z: S - z
    show(r, at(17.0), at(3.0), 0.66, 3.0, 1.75, 60)
    show(r, at(-12.4), at(-17.6), 0.66, 3.0, 1.75, 66)
    r.fill(BRONZE, r.box(at(-4.1), 3.05, at(-13.9), 4.2))
    board(r, at(-4.9), 3.15, at(-13.1), 4.1, BRONZE)
    r.fill(BRONZE, r.box(at(-7.2), 0, at(-7.38), 2.9) + r.box(at(-10.62), 0, at(-10.8), 2.9) + r.box(at(-7.2), 2.8, at(-10.8), 2.96))
    r.fill("#2f56a0", r.box(at(-5.9), 1.1, at(-6.5), 1.6))                   # a mailbox sticker and the hours card
    r.fill("#e8e2d0", r.box(at(-11.3), 1.3, at(-11.7), 1.9))
    # the hotel's front, on the drive-through: x = world z - N (0..38)
    p["west"] = r = ground("hotel front", 38.0, 27)
    base(r)
    for sz in (-1, 1):
        a, b = 19 + sz * 8.5 - 4.8, 19 + sz * 8.5 + 4.8
        show(r, a, b, 0.5, 3.2, 1.6, 80 + sz)
        r.light(r.box(a, 0.5, b, 3.2), "#ffd890", 0.12)
    r.fill(ACC, r.box(14.5, 2.95, 23.5, 4.15) + r.box(17.3, 0, 17.6, 2.95) + r.box(20.4, 0, 20.7, 2.95))
    board(r, 15.0, 3.08, 23.0, 4.05, ACC)
    r.shade(r.box(0, 3.4, r.mw, LOW) * op.ramp(r.Y, 3.4, LOW), "#2a2018", 0.35)
    for x in (10.0, 19.0, 28.0):
        r.light(r.oval(x, 3.9, 1.4, 0.8, 0.8), "#ffe6b0", 0.5)
    p["north"] = r = ot.strip(s, "alley wall", 17.0, LOW, 24)
    concrete(r, PRE, 1.14)
    base(r)
    r.fill("#8a8f92", r.box(2.0, 2.4, 3.6, 3.1))                              # a louvre and a meter box
    for k in range(5):
        r.shade(r.box(2.05, 2.46 + 0.13 * k, 3.55, 2.5 + 0.13 * k), "#22262a", 0.7)
    r.fill("#59646e", r.box(9.0, 0.9, 9.8, 1.9))
    r.fill("#6a6258", r.box(13.0, 0.6, 13.14, LOW))
    r.drip(9.4, 0.9, 0.7, 0.5, "#3a3026", 0.5)

    # ------------------------------------------------ the podium's second floor, one wrapped strip
    up = PODIUM_H - LOW
    p["upper"] = r = s.place(1024, round(up * 30.5), 33.6, up, wrap=True, name="second floor")
    concrete(r, PRE, 1.4)
    r.fill(DARK, r.box(0, 0, 33.6, 0.36))
    r.shade(r.box(0, 0.36, 33.6, 0.44), "#3a3226", 0.6)
    for k in range(8):
        window(r, 4.2 * k + 0.16, 6.2 - LOW, 4.2 * k + 4.04, 8.6 - LOW, 100 + k * 1.7, blind=(0.0, 0.3, 0.6, 0.0, 0.15, 0.0, 0.45, 0.0)[k])
    r.fill(DARK, r.box(0, up - 0.42, 33.6, up - 0.28))
    r.shade(r.box(0, up - 0.6, 33.6, up - 0.42), "#4a3c2c", 0.4)
    dirty(r, 0.0001, 0.0, 14)

    # ------------------------------------------------ the tower
    high = OFF_TOP_Y - PODIUM_H
    for n, name in enumerate(("office s", "office e")):
        p[name] = r = ot.block(s, name, 34.0, high, 15)
        concrete(r, PRE, 3.8)
        for k in range(7):
            y0, y1 = k * 3.8 + 0.9, k * 3.8 + 3.05
            r.fill(BRONZE, r.box(1.7, y0 - 0.14, 32.3, y1 + 0.14))
            x = 1.8
            i = 0
            while x < 32.0:
                x1 = min(x + 4.4, 32.2)
                blind = float(r.rng.choice([0.0, 0.0, 0.3, 0.6]))
                op.pane(r, x + 0.08, y0, (x + x1) / 2 - 0.06, y1, seed_x=n * 11 + k * 7 + i, blind=blind, lights=True)
                op.pane(r, (x + x1) / 2 + 0.06, y0, x1 - 0.08, y1, seed_x=n * 11 + k * 5 + i + 0.5, blind=blind * 0.7, lights=True)
                x, i = x1, i + 1
            r.shade(r.box(1.7, y0 - 0.5, 32.3, y0 - 0.14), "#5a4c3a", 0.3)
        dirty(r, 2.0, 0.3, 16)
    hh = CROWN_H - BELT_TOP_Y
    for n, name in enumerate(("hotel s", "hotel e")):
        p[name] = r = ot.block(s, name, 2 * HW, hh, 15)
        concrete(r, WARM, 3.4)
        for k in range(5):
            y0, y1 = k * 3.4 + 0.85, k * 3.4 + 2.65
            x, i = 2.0, 0
            while x < 2 * HW - 3.0:
                window(r, x + 0.3, y0, x + 3.0, y1, n * 13 + k * 3 + i, blind=float(r.rng.choice([0.0, 0.35, 0.7])))
                r.fill(BRONZE, r.box(x + 1.6, y0, x + 1.7, y1))
                x, i = x + 3.6, i + 1
        dirty(r, 0.8, 0.25, 12)
        r.fill(ACC, r.box(0, hh - 0.45, 2 * HW, hh))
        r.fill(DARK, r.box(6.2, 55.6 - BELT_TOP_Y - 1.1, 26.6, 55.6 - BELT_TOP_Y + 1.1))
        r.fill(SIGN, r.box(6.4, 55.6 - BELT_TOP_Y - 0.97, 26.4, 55.6 - BELT_TOP_Y + 0.97))
        r.drip(9.0, 55.6 - BELT_TOP_Y - 1.1, 2.5, 0.4, "#6a5c48", 0.3)
    p["pier"] = r = ot.block(s, "pier", 1.3, high, 15)
    concrete(r, DARK, 3.8)
    r.shade(r.box(1.05, 0, 1.3, high), "#4a4234", 0.3)
    r.light(r.box(0, 0, 0.18, high), alpha=0.35)
    p["belt"] = r = ot.strip(s, "belt", 8.6, BELT_TOP_Y - OFF_TOP_Y + 0.14, 30)
    r.fill(ACC)
    r.mottle(1.0, 0.6, 0.12)
    r.fill(BRASS, r.box(0, 1.5, 8.6, 1.64))
    for k in range(5):
        r.shade(r.box(1.72 * k, 0, 1.72 * k + 0.06, 1.5), "#0e1a22", 0.55)
    p["accent"] = ot.flat(s, "accent", ACC, 0.1)
    p["granite"] = ot.flat(s, "granite", GRAN, 0.18)
    p["precast"] = ot.flat(s, "precast", PRE, 0.08)
    p["dark"] = ot.flat(s, "dark precast", DARK, 0.08)
    p["bronze"] = ot.flat(s, "bronze", BRONZE, 0.12)
    p["brass"] = ot.flat(s, "brass", BRASS, 0.14)
    p["foliage"] = r = ot.flat(s, "foliage", "#3b693c", 0.3)
    p["house"] = r = ot.block(s, "penthouse", 16.0, 3.6, 28)
    concrete(r, DARK, 1.2)
    for x in (2.0, 10.6):
        r.fill("#6a6e70", r.box(x, 0.8, x + 3.2, 2.9))
        for k in range(9):
            r.shade(r.box(x + 0.1, 0.9 + 0.22 * k, x + 3.1, 0.98 + 0.22 * k), "#1c2024", 0.7)
    r.fill("#4a5258", r.box(7.2, 0, 8.3, 2.2))
    dirty(r, 0.8, 0.45, 6)
    p["roof"] = r = ot.block(s, "roof", 32.0, 32.0, 10)
    op.tar(r)
    for x, y, w, h in ((4, 3, 5, 3), (22, 6, 4, 6), (6, 24, 7, 3)):
        r.fill("#7a7e80", r.box(x, y, x + w, y + h), 0.55)
    r.shade(r.oval(26, 26, 4, 3, 2.0), "#201c18", 0.4)

    # ------------------------------------------------ inside
    def room(name, long, colour, dado, px=26):
        r = s.place(1024, round(LOW * px), 1024 / px, LOW, wrap=True, name=name)
        r.fill(colour)
        r.mottle(3.0, 2.0, 0.07)
        r.fill(dado, r.box(0, 0, r.mw, 1.0))
        for i in range(int(r.mw / 0.8)):
            r.shade(r.box(0.8 * i, 0.1, 0.8 * i + 0.05, 0.9), "#1c120a", 0.4)
        r.fill("#8a7a62", r.box(0, 1.0, r.mw, 1.08))
        r.shade(r.box(0, LOW - 0.9, r.mw, LOW) * op.ramp(r.Y, LOW - 0.9, LOW), "#4a3c2c", 0.35)
        return r
    p["plaster"] = room("lobby wall", 0, PLASTER, "#4a5254", 24)
    p["green"] = room("shop green", 0, "#cfd6c4", "#335444", 24)
    p["burgundy"] = room("shop burgundy", 0, "#e6d4c4", "#6b3438", 24)
    p["navy"] = room("shop navy", 0, "#ccd2da", "#2f445c", 24)
    p["hotel wall"] = r = room("hotel wall", 0, "#dfd2bc", WALNUT, 24)
    for k in range(5):
        x = 3.0 + 8.4 * k
        r.fill(BRASS, r.box(x, 1.9, x + 1.6, 3.1))
        r.fill(("#5a7a8a", "#a86a4a", "#6a8a5a", "#c49a5c", "#7a5a7a")[k], r.box(x + 0.1, 2.0, x + 1.5, 3.0))
    p["bank wall"] = r = room("bank wall", 0, "#e8e0ce", WALNUT, 24)
    r.fill(BRASS, r.oval(14.0, 3.0, 0.8, 0.8))
    r.fill("#f4efe0", r.oval(14.0, 3.0, 0.66, 0.66))
    r.fill("#2a2420", r.line(14.0, 3.0, 14.0, 3.5, 0.06) + r.line(14.0, 3.0, 14.35, 2.85, 0.07))

    def lifts(name, long, cars, colour, door):
        r = ot.block(s, name, long, LOW, 40)
        r.fill(colour)
        r.blocks(colour, 1.6, 1.1, 0.02, "#8a8474", vary=0.04)
        for x in cars:
            r.fill(BRONZE, r.box(x - 1.05, 0, x + 1.05, 2.72))
            r.fill(door, r.box(x - 0.92, 0, x + 0.92, 2.56))
            r.shade(r.box(x - 0.02, 0, x + 0.02, 2.56), "#1c1408", 0.8)
            r.light(r.box(x - 0.7, 0.1, x - 0.45, 2.45), "#fff0c8", 0.35)
            r.fill("#1c1812", r.box(x - 0.35, 2.82, x + 0.35, 3.04))
            r.fill("#f6c860", r.box(x - 0.22, 2.88, x - 0.12, 2.98))
            r.fill(BRASS, r.box(x + 1.14, 1.1, x + 1.26, 1.4))
        return r
    # x = world z - (N + T) on the office lobby's west wall; on the hotel's east wall x = world z - (N + T) too, mirrored
    p["lifts"] = lifts("office lifts", 0.86 - (N + T), [z - (N + T) for z in (-15.0, -11.0, -7.0, -3.0)], "#d8d4c8", "#8a6a44")
    p["hotel lifts"] = lifts("hotel lifts", 2.87 - (N + T), [2.87 - z for z in (-10.5, -5.5)], "#dfd2bc", "#b89048")

    def floor(name, mw, mh, colour, tile, vein):
        r = ot.block(s, name, mw, mh, 11)
        r.fill(colour)
        r.blocks(colour, tile, tile, 0.06, vein, vary=0.05, offset=0.0)
        r.mottle(4.0, 4.0, 0.08)
        r.light(r.box(0, 0, mw, mh, 1.0) * r.noise(2.0, 2.0), alpha=0.15)
        return r
    p["marble"] = floor("marble floor", 32.0, 20.0, MARBLE, 1.6, "#3b4c47")
    p["boards"] = r = ot.block(s, "shop floor", 9.2, 16.0, 17)
    r.fill("#8d613e")
    for i in range(46):
        r.shade(r.box(0.2 * i, 0, 0.2 * i + 0.025, 16), "#2a1a0c", 0.45)
    r.mottle(2.0, 3.0, 0.14)
    r.light(r.box(4.0, 0, 5.2, 16, 0.6) * r.noise(0.6, 1.5), "#e8c890", 0.3)
    p["apron"] = r = ot.block(s, "drive", 8.0, 38.0, 9)
    r.fill("#6a6c6e")
    r.blocks("#6a6c6e", 2.0, 2.0, 0.06, "#2e3034", vary=0.05)
    r.shade(r.box(2.3, 0, 3.0, 38, 0.3) + r.box(4.6, 0, 5.3, 38, 0.3), "#1c1a18", 0.3)
    r.shade(r.oval(3.8, 18, 0.8, 1.4, 0.5), "#100c08", 0.45)
    p["ceil"] = r = ot.block(s, "ceiling", 76.0, 38.0, 6)
    r.fill("#cfc9bc")
    for i in range(0, 76, 3):
        r.shade(r.box(i, 0, i + 0.15, 38), "#5a5448", 0.4)
    r.mottle(5.0, 5.0, 0.07)
    # lamps where today's are, seen from under
    for x, z, w, d in ((14, 10.5, 3.2, 4.5), (22, 10.5, 3.2, 4.5), (30, 10.5, 3.2, 4.5), (18, -9, 4, 8), (29, -9, 4, 8), (-21, -6, 5, 9),
                       (-17.33, 11.5, 4, 6), (-8, 11.5, 4, 6), (1.34, 11.5, 4, 6), (-34, -10, 1.2, 1.2), (-34, 0, 1.2, 1.2), (-34, 10, 1.2, 1.2)):
        a, b = x - W, z - N
        r.light(r.box(a - w / 2 - 0.8, b - d / 2 - 0.8, a + w / 2 + 0.8, b + d / 2 + 0.8, 0.8), "#ffe8b0", 0.45)
        r.fill("#fff6d4", r.box(a - w / 2, b - d / 2, a + w / 2, b + d / 2))

    def shelves(name, ground, colours, tall):
        r = ot.block(s, name, 9.0, 2.1, 40)
        r.fill(WALNUT)
        r.fill(ground, r.box(0.1, 0.1, 8.9, 2.0))
        for y in (0.12, 0.6, 1.08, 1.56):
            r.fill("#3e2618", r.box(0.1, y - 0.06, 8.9, y))
            x = 0.18
            while x < 8.6:
                w, h = float(r.rng.uniform(0.12, 0.34)), float(r.rng.uniform(*tall))
                r.fill(colours[int(r.rng.integers(len(colours)))], r.box(x, y, x + w, y + h))
                r.fill("#efe9d8", r.box(x + w * 0.2, y + h * 0.3, x + w * 0.8, y + h * 0.55), 0.8)
                x += w + float(r.rng.uniform(0.02, 0.12))
        for x in (3.0, 6.0):
            r.fill("#4a2e1c", r.box(x, 0, x + 0.08, 2.1))
        return r
    p["shoes"] = shelves("shoe shelves", "#b8ac92", ("#7a4a2a", "#2a2420", "#a86a3a", "#5a3a5a", "#d8d0bc"), (0.14, 0.26))
    p["bread"] = shelves("bakery shelves", "#d8c8a8", ("#c98a4a", "#d8a85a", "#a86a32", "#b8483a"), (0.14, 0.3))
    p["tins"] = shelves("hardware shelves", "#9aa0a8", ("#c0661e", "#4f7a52", "#9e3832", "#36648b", "#d8d2c0"), (0.2, 0.4))
    p["oak"] = r = ot.strip(s, "oak", 3.6, 1.1, 40)
    r.fill(OAK)
    r.mottle(1.2, 0.1, 0.16)
    for i in range(4):
        r.raised(0.9 * i + 0.1, 0.14, 0.9 * i + 0.8, 0.92, 0.05, sunk=True)
    p["walnut"] = r = ot.strip(s, "walnut", 3.6, 1.1, 40)
    r.fill(WALNUT)
    r.mottle(1.2, 0.1, 0.18)
    for i in range(4):
        r.raised(0.9 * i + 0.1, 0.14, 0.9 * i + 0.8, 0.92, 0.05, sunk=True)

    def top(name, mw, mh, colour):
        r = ot.block(s, name, mw, mh, min(48, 500 / mw))
        r.fill(colour)
        r.mottle(mw / 4, mh / 2, 0.08)
        r.raised(0.03, 0.03, mw - 0.03, mh - 0.03, 0.04)
        return r

    def paper(r, x, y, w=0.3, h=0.22, c="#f6f2e4"):
        r.shade(r.box(x + 0.02, y - 0.02, x + w + 0.02, y + h - 0.02), "#2a2018", 0.35)
        r.fill(c, r.box(x, y, x + w, y + h))
        for k in range(3):
            r.fill("#6a6a70", r.box(x + 0.03, y + 0.04 + 0.05 * k, x + w - 0.04, y + 0.055 + 0.05 * k))
    p["counter top"] = r = top("shop top", 3.54, 0.96, MARBLE)
    r.fill("#3a3a40", r.box(0.4, 0.25, 0.9, 0.7))                            # the till
    r.fill("#8fd0a0", r.box(0.48, 0.55, 0.82, 0.66))
    paper(r, 2.2, 0.3)
    r.fill("#d8d2c0", r.oval(3.0, 0.55, 0.1, 0.1))
    p["teller top"] = r = top("teller top", 14.7, 1.18, MARBLE)
    for k, x in enumerate((1.2, 4.9, 8.4, 11.6)):
        paper(r, x + 0.3 * (k % 2), 0.2, c="#e4ecd8")
        r.fill("#2a2420", r.line(x + 0.8, 0.25, x + 1.1, 0.45, 0.04))
    r.fill("#5a8a60", r.box(6.6, 0.55, 7.0, 0.75))
    p["desk top"] = r = top("desk top", 2.5, 1.0, OAK)
    paper(r, 0.3, 0.25)
    paper(r, 0.75, 0.45)
    r.fill("#2a2d30", r.box(1.5, 0.5, 2.1, 0.66))
    r.fill("#f4f0e4", r.oval(0.25, 0.75, 0.08, 0.08))
    p["guard top"] = r = top("guard top", 1.55, 5.55, MARBLE)
    paper(r, 0.4, 1.2, 0.7, 0.9, "#e8e4d6")                                  # the paper, and his coffee
    r.fill("#2a2420", r.box(0.45, 1.9, 1.05, 2.02))
    r.fill("#f4f0e4", r.oval(1.2, 2.45, 0.11, 0.11))
    r.fill("#4a2a18", r.oval(1.2, 2.45, 0.075, 0.075))
    r.fill("#2a2d30", r.box(0.25, 3.3, 1.0, 3.9))
    r.fill("#5a7a9a", r.box(0.32, 3.38, 0.93, 3.82))
    p["hotel top"] = r = top("hotel top", 6.58, 1.24, MARBLE)
    r.fill(BRASS, r.oval(1.1, 0.5, 0.13, 0.13))
    r.fill("#f6e0a0", r.oval(1.1, 0.5, 0.04, 0.04))
    paper(r, 2.4, 0.4, 0.7, 0.45, "#7d2d28")
    paper(r, 4.6, 0.3)
    r.fill("#2a2d30", r.box(5.4, 0.6, 6.0, 0.95))
    p["sofa"] = r = ot.strip(s, "sofa", 3.4, 0.8, 40)
    r.fill("#8a4a3a")
    r.mottle(0.4, 0.3, 0.12)
    for k in range(4):
        r.shade(r.box(0.85 * k, 0, 0.85 * k + 0.05, 0.8), "#2a100a", 0.6)
    p["bag"] = r = ot.block(s, "bags", 0.8, 0.6, 56)
    r.fill("#5a4632")
    r.raised(0.05, 0.05, 0.75, 0.55, 0.05)
    for x in (0.2, 0.56):
        r.fill("#2a1c10", r.box(x, 0, x + 0.06, 0.6))
    r.fill("#d9902c", r.box(0.3, 0.2, 0.48, 0.36))
    p["door"] = r = ot.block(s, "door", 0.95, 2.62, 48)
    r.fill(BRONZE)
    op.pane(r, 0.12, 0.35, 0.83, 2.45, seed_x=3.0, lights=True)
    r.fill(BRASS, r.box(0.12, 1.15, 0.83, 1.22))
    return p


# ------------------------------------------------------------------ shapes
def ring_top(t, r, x0, x1, z0, z1, y, wide):
    for u0, u1, v0, v1 in ((x0, x1, z0, z0 + wide), (x0, x1, z1 - wide, z1), (x0, x0 + wide, z0 + wide, z1 - wide), (x1 - wide, x1, z0 + wide, z1 - wide)):
        t.flat_up(u0, u1, v0, v1, y, r, whole=True)


def sides(t, x0, x1, z0, z1, y0, y1, ns, ew=None, inward=False):
    """Four walls of a block, each showing its picture whole; inward: seen from within (a parapet's back)."""
    ew = ew or ns
    for way, at, a, b, r in (("south", z1, x0, x1, ns), ("north", z0, x0, x1, ns), ("east", x1, z0, z1, ew), ("west", x0, z0, z1, ew)):
        if inward:
            way = {"south": "north", "north": "south", "east": "west", "west": "east"}[way]
        t.face(way, a, b, y0, y1, at, r, whole=not r.wrap, ground=False, Y0=y0)


def model(t, p, st, far):
    door = lambda *h: () if far else h
    sh_ = FLOOR_Y + 2.6
    # the ground floor's outer walls (the drive-through's side stays open)
    t.wall("south", S, DROP_X, 4.0, 0, LOW, p["south a"], door((-17.3, 2.4, 0, sh_), (-8.0, 2.4, 0, sh_), (1.3, 2.4, 0, sh_)))
    t.wall("south", S, 4.0, E, 0, LOW, p["south b"], door((22.0, 3.2, 0, FLOOR_Y + 2.8)))
    t.wall("east", E, N, S, 0, LOW, p["east"], door((-9.0, 3.2, 0, FLOOR_Y + 2.8)))
    t.wall("north", N, DROP_X, E, 0, LOW, p["north"], door((-22.0, 1.6, 0, FLOOR_Y + 2.35)))
    t.wall("west", DROP_X, N, S, 0, LOW, p["west"], door((0.0, 2.8, 0, FLOOR_Y + 2.7)))
    # the second floor, its parapet and deck
    sides(t, W, E, N, S, LOW, PODIUM_H, p["upper"])
    if far:
        t.flat_up(W, E, N, S, PODIUM_H, p["roof"], whole=True)
    else:
        sides(t, W + 0.44, E - 0.44, N + 0.44, S - 0.44, DECK, PODIUM_H, p["precast"], inward=True)
        ring_top(t, p["precast"], W, E, N, S, PODIUM_H, 0.44)
        t.flat_up(W + 0.44, E - 0.44, N + 0.44, S - 0.44, DECK, p["roof"], whole=True)
    for pz in (-18.1, -7.0, 7.0, 18.1):
        t.box((W + 0.45, FLOOR_Y + 2.26, pz), (0.86, 4.52, 0.9), p["granite"], sides="SNEW")
    # the tower: offices, belt, hotel, crown, penthouse
    sides(t, TW_W, TW_E, TW_N, TW_S, DECK, OFF_TOP_Y, p["office s"], p["office e"])
    sides(t, TW_W - 0.2, TW_E + 0.2, TW_N - 0.2, TW_S + 0.2, OFF_TOP_Y, BELT_TOP_Y + 0.14, p["belt"])
    hx0, hx1, hz0, hz1 = TW_CX - HW, TW_CX + HW, TW_CZ - HW, TW_CZ + HW
    sides(t, hx0, hx1, hz0, hz1, BELT_TOP_Y, CROWN_H, p["hotel s"], p["hotel e"])
    ring_top(t, p["dark"], TW_W - 0.2, TW_E + 0.2, TW_N - 0.2, TW_S + 0.2, BELT_TOP_Y + 0.14, 0.8)
    t.box((TW_CX, 58.4, TW_CZ), (16.0, 3.6, 14.0), p["house"], sides="SNEW")
    if far:
        t.flat_up(hx0, hx1, hz0, hz1, CROWN_H, p["roof"], whole=True)
        t.flat_up(TW_CX - 8, TW_CX + 8, TW_CZ - 7, TW_CZ + 7, 60.3, p["bronze"], whole=True)
        return
    ring_top(t, p["accent"], hx0, hx1, hz0, hz1, CROWN_H, 0.48)
    sides(t, hx0 + 0.48, hx1 - 0.48, hz0 + 0.48, hz1 - 0.48, RDECK, CROWN_H, p["accent"], inward=True)
    t.flat_up(hx0 + 0.48, hx1 - 0.48, hz0 + 0.48, hz1 - 0.48, RDECK, p["roof"], whole=True)
    t.box((TW_CX, 60.28, TW_CZ), (16.3, 0.16, 14.3), p["bronze"], sides="SNEWUD")
    mid, tall = (PODIUM_H + OFF_TOP_Y) / 2, OFF_TOP_Y - PODIUM_H
    for u in (TW_W + 0.7, TW_CX - 6.0, TW_CX + 6.0, TW_E - 0.7):
        for sgn, z in ((1, TW_S), (-1, TW_N)):
            t.box((u, mid, z + sgn * 0.14), (1.3, tall, 0.28), p["pier"], sides=("S" if sgn > 0 else "N") + "EW")
    for u in (TW_N + 0.7, TW_CZ - 6.0, TW_CZ + 6.0, TW_S - 0.7):
        for sgn, x in ((1, TW_E), (-1, TW_W)):
            t.box((x + sgn * 0.14, mid, u), (0.28, tall, 1.3), p["pier"], sides=("E" if sgn > 0 else "W") + "SN")
    # the drive-through's floor and ceiling
    t.flat_up(W, DROP_X, N, S, FLOOR_Y, p["apron"], whole=True)
    t.flat_up(W, DROP_X, N, S, LOW, p["ceil"], down=True, whole=True)
    cv.reveals(t, "south", S, T, ((-17.3, 2.4, 0, sh_), (-8.0, 2.4, 0, sh_), (1.3, 2.4, 0, sh_), (22.0, 3.2, 0, FLOOR_Y + 2.8)), p["bronze"])
    cv.reveals(t, "east", E, T, ((-9.0, 3.2, 0, FLOOR_Y + 2.8),), p["bronze"])
    cv.reveals(t, "north", N, T, ((-22.0, 1.6, 0, FLOOR_Y + 2.35),), p["bronze"])
    cv.reveals(t, "west", DROP_X, T, ((0.0, 2.8, 0, FLOOR_Y + 2.7),), p["bronze"])

    # ------------------------------------------------------------- inside
    t.inside()
    y = FLOOR_Y
    t.flat_up(DROP_X, E, N, S, LOW, p["ceil"], down=True, whole=True)

    def wall(way, at, a, b, r, holes=()):
        t.wall(way, at, a, b, y, LOW, r, holes, Y0=0.0)
    iz, iE, ix = S - T, E - T, DROP_X + T
    for x0, x1, key, mid, goods in ((-21.87, -12.77, "green", -17.3, "shoes"), (-12.55, -3.44, "burgundy", -8.0, "bread"), (-3.22, 5.86, "navy", 1.3, "tins")):
        t.flat_up(x0, x1, 3.13, iz, y + 0.01, p["boards"], whole=True)
        wall("south", 3.13, x0, x1, p[key])
        wall("east", x0, 3.13, iz, p[key])
        wall("west", x1, 3.13, iz, p[key])
        wall("north", iz, x0, x1, p[key], ((mid, 2.4, 0, sh_),))
        cx = (x0 + x1) / 2
        t.box((cx, y + 0.5, 6.2), (3.4, 1.0, 0.85), p["oak"], sides="SNEW")
        t.box((cx, y + 1.03, 6.2), (3.54, 0.06, 0.96), p["counter top"], sides="SNEWU", per={q: p["brass"] for q in "SNEW"})
        for sx, rx, face in ((-1, x0 + 0.45, "E"), (1, x1 - 0.45, "W")):
            t.box((rx, y + 1.05, 11.5), (0.6, 2.1, 9.0), p["walnut"], sides="SNU" + face, per={face: p[goods]})
        for sx in (-1, 1):
            t.box((mid + sx * 1.12, y + 1.26, S - T - 0.52), (0.07, 2.52, 0.92), p["door"], sides="EW")
    # the bank
    t.flat_up(6.14, iE, 1.14, iz, y + 0.01, p["marble"], whole=True)
    wall("south", 1.14, 6.14, iE, p["bank wall"])
    wall("east", 6.14, 1.14, iz, p["bank wall"])
    wall("west", iE, 1.14, iz, p["bank wall"])
    wall("north", iz, 6.14, iE, p["bank wall"], ((22.0, 3.2, 0, FLOOR_Y + 2.8),))
    for sx in (-1, 1):
        t.box((22.0 + sx * 1.52, y + 1.36, S - T - 0.56), (0.08, 2.72, 1.04), p["door"], sides="EW")
    t.box((22.0, y + 0.54, 5.2), (14.5, 1.08, 1.05), p["walnut"], sides="SNEW")
    t.box((22.0, y + 1.11, 5.2), (14.7, 0.06, 1.18), p["teller top"], sides="SNEWU", per={q: p["brass"] for q in "SNEW"})
    for tx in (17.0, 20.5, 24.0, 27.5):
        t.box((tx, y + 1.45, 5.2), (0.08, 0.64, 0.85), p["brass"], sides="SEWU")
    t.box((14.5, y + 0.52, 11.5), (2.4, 1.04, 0.9), p["walnut"], sides="SNEW")
    t.box((14.5, y + 1.07, 11.5), (2.52, 0.06, 1.02), p["desk top"], sides="SNEWU", per={q: p["brass"] for q in "SNEW"})
    for bz in (9.0, 14.0):
        t.box((32.5, y + 0.38, bz), (1.8, 0.76, 1.0), p["oak"], sides="SNEWU", per={"U": p["desk top"]})
    # the office lobby: lifts on its west wall
    t.flat_up(12.14, iE, N + T, 0.86, y + 0.01, p["marble"], whole=True)
    t.face("east", N + T, 0.86, y, LOW, 12.14, p["lifts"], Y0=0.0)
    wall("north", 0.86, 12.14, iE, p["plaster"])
    wall("south", N + T, 12.14, iE, p["plaster"])
    wall("west", iE, N + T, 0.86, p["plaster"], ((-9.0, 3.2, 0, FLOOR_Y + 2.8),))
    for sz in (-1, 1):
        t.box((E - T - 0.56, y + 1.36, -9.0 + sz * 1.52), (1.04, 2.72, 0.08), p["door"], sides="SN")
    t.box((22.5, y + 0.54, -9.0), (1.4, 1.08, 5.4), p["granite"], sides="SNEW")
    t.box((22.5, y + 1.11, -9.0), (1.55, 0.06, 5.55), p["guard top"], sides="SNEWU", per={q: p["brass"] for q in "SNEW"})
    for pz in (-15.5, -2.5):
        t.box((30.0, y + 0.26, pz), (3.6, 0.52, 0.8), p["oak"], sides="SNEWU")
        t.box((34.2, y + 0.38, pz), (0.9, 0.76, 0.9), p["granite"], sides="SNEW")
        t.box((34.2, y + 1.0, pz), (1.02, 0.58, 1.02), p["foliage"], sides="SNEWU")
    # the hotel lobby, an L round the first shop
    t.flat_up(ix, -12.14, N + T, 2.87, y + 0.01, p["marble"], whole=True)
    t.flat_up(ix, -22.13, 2.87, iz, y + 0.01, p["marble"], whole=True)
    wall("east", ix, N + T, iz, p["hotel wall"], ((0.0, 2.8, 0, FLOOR_Y + 2.7),))
    wall("north", iz, ix, -22.13, p["hotel wall"])
    wall("west", -22.13, 2.87, iz, p["hotel wall"])
    wall("north", 2.87, -22.13, -12.14, p["hotel wall"])
    t.face("west", N + T, 2.87, y, LOW, -12.14, p["hotel lifts"], Y0=0.0)
    wall("south", N + T, ix, -12.14, p["hotel wall"], ((-22.0, 1.6, 0, FLOOR_Y + 2.35),))
    for sz in (-1, 1):
        t.box((DROP_X + T + 0.54, y + 1.32, sz * 1.32), (0.98, 2.64, 0.08), p["door"], sides="SN")
    t.box((-20.0, y + 0.54, -6.5), (6.4, 1.08, 1.1), p["accent"], sides="SNEW")
    t.box((-20.0, y + 1.11, -6.5), (6.58, 0.06, 1.24), p["hotel top"], sides="SNEWU", per={q: p["brass"] for q in "SNEW"})
    t.box((-23.5, y + 0.28, -13.5), (3.4, 0.56, 1.1), p["sofa"], sides="SNEWU")
    t.box((-23.5, y + 0.8, -13.95), (3.4, 0.5, 0.2), p["sofa"], sides="SNEWU")
    t.box((-23.5, y + 0.26, -11.5), (1.4, 0.52, 0.8), p["walnut"], sides="SNEWU")
    for x, z, w, h in ((-16.3, -5.0, 0.8, 0.6), (-15.6, -4.6, 0.5, 0.42)):    # a guest's bags
        t.box((x, y + h / 2, z), (w, h, 0.34), p["bag"], sides="SNEWU")


ot.build(__file__, "oxgate_center_tower", {"": {"seed": 552}}, paint, model,
         "Oxgate Center Tower, painted: a bank hall, three shops, an office lobby and a hotel lobby with its drive-through under "
         "a two-storey podium; offices, belt, hotel floors and penthouse above, blank sign boards.")
