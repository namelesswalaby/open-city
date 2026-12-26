"""The farm co-op, painted: a tin shed with a feed porch, the diesel pump and the propane cage.

Run with:  python3 art/build.py oxgate_coop_store_painted
Today's shape and solid (art/oxgate_coop_store.py). Somebody runs it: a coffee pot by the till, a yellow cat asleep on
the feed, muddy boot prints to the counter, hoses and fence wire on pegs, a pump that has dribbled for years.
"""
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

X0, X1, Z0, Z1 = -14.0, 22.0, -19.0, 17.0
CX, CZ, T, FY, EAVES, RIDGE = 4.0, -1.0, 0.32, 0.08, 7.20, 11.80
DOOR = (-5.5, 2.40, FY, FY + 2.50)
TIN, RIB, GREEN, ROOFC, DARK, WOOD, YEL = "#c4c7c9", "#9da2a6", "#2e5e3e", "#4a5258", "#2d3238", "#8a663e", "#d8a828"
SACKS = ("#c9b386", "#b53c32", "#36628c", "#c9b386", "#b53c32")


def tin(r, wain=True, y0=0.0):
    """Corrugated sheet, ribs up and down, with the green band along its foot and years of rust."""
    r.fill(TIN)
    r.mottle(3.5, 2.5, 0.1)
    k = 0.0
    while k < r.mw:
        r.light(r.box(k, 0, k + 0.09, r.mh), alpha=0.35)
        r.shade(r.box(k + 0.2, 0, k + 0.29, r.mh), "#4a4e52", 0.4)
        k += 0.4
    for x in np.arange(2.4, r.mw, 2.4):
        r.shade(r.box(x, 0, x + 0.05, r.mh), "#3a3e42", 0.45)
    if wain:
        m = r.box(0, 0, r.mw, 1.9 - y0)
        r.fill(GREEN, m, 0.93)
        r.fill("#c9cdc9", r.box(0, 1.9 - y0, r.mw, 1.97 - y0))
        r.shade((1 - op.ramp(r.Y, 0.0, 0.7)) * r.noise(0.8, 0.3), "#5a4a30", 0.6)
    for _ in range(int(r.mw / 1.6)):
        x = float(r.rng.uniform(0.2, r.mw - 0.2))
        r.drip(x, float(r.rng.uniform(r.mh * 0.5, r.mh)), float(r.rng.uniform(0.8, 3.0)), float(r.rng.uniform(0.1, 0.3)), "#8a4a24", 0.4)
    r.shade(op.ramp(r.Y, r.mh - 0.6, r.mh), "#1c1c1c", 0.35)


def shop_window(r, c, lo, hi, i):
    r.fill("#c9cdc9", r.box(c - 1.95, lo - 0.14, c + 1.95, hi + 0.16))
    ot.glazing(r, c - 1.8, lo, c + 1.8, hi, 3, GREEN)
    if i:                                                                       # seed packets and a work glove on show
        for k in range(8):
            x = c - 1.55 + 0.4 * k
            r.fill(("#e8d060", "#c8402e", "#5a8a44", "#e8e4d8")[k % 4], r.box(x, lo + 0.1, x + 0.28, lo + 0.5))
    else:                                                                       # a chain saw and a feed tub
        r.fill("#e0702a", r.box(c - 1.4, lo + 0.1, c - 0.7, lo + 0.5))
        r.fill("#c8ccd0", r.box(c - 0.7, lo + 0.22, c + 0.2, lo + 0.36))
        r.fill("#2f5a8a", r.box(c + 0.6, lo + 0.08, c + 1.4, lo + 0.6))


def paint(s, st):
    p = {}
    r = p["front"] = ot.block(s, "front", 36.0, EAVES, 27)
    tin(r)
    for i, x in enumerate((-10.0, 0.5)):
        shop_window(r, x - X0, 0.90, 2.90, i)
    for c, col, i in ((-13.0 - X0, "#f0ead8", 0), (-2.9 - X0, "#e8d060", 1)):    # notices, hand-lettered
        r.fill(col, r.box(c - 0.45, 1.4, c + 0.45, 2.5))
        for k in range(5):
            r.fill("#3a342c", r.box(c - 0.35, 1.55 + 0.18 * k, c + 0.35 - 0.12 * ((k + i) % 3), 1.59 + 0.18 * k))
    p["side"] = r = ot.block(s, "side", 36.0, EAVES, 22)
    tin(r)
    for x in (6.0, 18.0, 30.0):
        r.fill("#c9cdc9", r.box(x - 1.05, 4.6, x + 1.05, 5.8))
        ot.glazing(r, x - 0.95, 4.7, x + 0.95, 5.7, 2, DARK)
    p["gable"] = r = ot.block(s, "gable", 36.0, RIDGE - EAVES, 24)
    tin(r, False)
    for x in (4.5, 31.5):
        r.fill(DARK, r.box(x - 0.7, 0.4, x + 0.7, 1.5))
        for k in range(5):
            r.fill("#8a8e92", r.box(x - 0.62, 0.48 + 0.2 * k, x + 0.62, 0.58 + 0.2 * k))
    p["sign"] = r = ot.block(s, "sign", 18.0, 2.2, 40)
    r.fill("#f2ece0")
    r.mottle(2.5, 1.0, 0.09)
    r.raised(0.18, 0.18, 17.82, 2.02, 0.08, sunk=True)
    r.fill(GREEN, r.box(0.45, 0.4, 17.55, 0.54))
    r.fill(GREEN, r.box(0.45, 1.66, 17.55, 1.80))
    for x, side in ((2.0, 1), (16.0, -1)):                                      # an ear of wheat at each end
        r.fill("#c89a2a", r.line(x, 0.65, x, 1.55, 0.07))
        for k in range(4):
            for q in (-1, 1):
                r.fill("#d8aa32", r.oval(x + 0.14 * q, 0.95 + 0.17 * k, 0.1, 0.13))
    for x in (0.9, 5.2, 9.6, 13.1, 17.0):
        r.drip(x, 2.1, float(r.rng.uniform(0.7, 1.8)), 0.3, "#8a5a38", 0.45)
    p["roof"] = r = ot.block(s, "roof", 37.2, 19.3, 22)
    r.fill(ROOFC)
    r.mottle(4.0, 5.0, 0.18)
    for k in range(int(37.2 / 0.6)):
        r.light(r.box(0.6 * k, 0, 0.6 * k + 0.07, 19.3), alpha=0.28)
        r.shade(r.box(0.6 * k + 0.07, 0, 0.6 * k + 0.15, 19.3), "#14181c", 0.45)
    for y in (6.4, 12.8):
        r.shade(r.box(0, y, r.mw, y + 0.08), "#14181c", 0.5)
    for _ in range(36):
        r.drip(float(r.rng.uniform(0.3, 36.8)), float(r.rng.uniform(4, 19)), float(r.rng.uniform(2, 8)), float(r.rng.uniform(0.15, 0.5)), "#8a4a28", 0.45)
    for x in (8.0, 24.0):                                                       # two clear sheets for daylight
        r.fill("#b8c4c0", r.box(x, 5.0, x + 1.2, 12.0), 0.7)
    p["green"] = r = ot.flat(s, "green", GREEN, 0.14)
    p["edge"] = ot.flat(s, "slab edge", "#807c74", 0.16)
    p["apron"] = r = ot.block(s, "apron", 36.6, 40.4, 14)
    r.fill("#9a968e")
    r.mottle(4.0, 4.0, 0.16)
    for k in range(1, 8):
        r.shade(r.box(4.6 * k, 0, 4.6 * k + 0.08, 40.4), "#3a362c", 0.5)
        r.shade(r.box(0, 5.0 * k, 36.6, 5.0 * k + 0.08), "#3a362c", 0.5)
    for _ in range(30):
        r.shade(r.oval(float(r.rng.uniform(2, 30)), float(r.rng.uniform(1, 4)), 0.5, 0.35, 0.3), "#4a3a22", 0.4)
    r = p["porchtop"] = ot.block(s, "porch roof", 20.4, 4.2, 24)
    r.fill(GREEN)
    r.mottle(2.0, 1.0, 0.16)
    for k in range(34):
        r.light(r.box(0.6 * k, 0, 0.6 * k + 0.07, 4.2), alpha=0.3)
        r.shade(r.box(0.6 * k + 0.07, 0, 0.6 * k + 0.15, 4.2), "#0c140e", 0.45)
    for x in (3.0, 9.4, 15.1, 18.7):
        r.drip(x, 4.2, 2.6, 0.35, "#8a4a28", 0.5)
    p["porchunder"] = r = ot.block(s, "porch under", 20.4, 4.2, 20)
    r.fill("#7a6248")
    for k in range(14):
        r.shade(r.box(0, 0.3 * k, 20.4, 0.3 * k + 0.04), "#2a1c10", 0.55)
    for x in (4.0, 10.2, 16.4):
        r.fill("#f5e3ba", r.oval(x, 2.0, 0.22, 0.22))
        op.glows(r, x - 0.2, 1.8, x + 0.2, 2.2)
    p["wood"] = r = ot.block(s, "post", 0.2, 3.5, 64)
    r.fill(WOOD)
    r.mottle(0.06, 0.8, 0.24)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.7)), "#3a3426", 0.5)
    p["pallet"] = r = ot.block(s, "pallet", 1.35, 0.18, 48)
    r.fill("#9e7a4c")
    r.fill("#2a1c10", r.box(0.12, 0.05, 0.58, 0.13))
    r.fill("#2a1c10", r.box(0.77, 0.05, 1.23, 0.13))
    p["pallettop"] = ot.flat(s, "pallet top", "#9e7a4c", 0.22)
    for n, col in (("tan", "#c9b386"), ("red", "#b53c32"), ("blue", "#36628c")):
        p["sack " + n] = r = ot.block(s, "sacks " + n, 1.18, 0.88, 48)
        r.fill(col)
        r.mottle(0.2, 0.2, 0.14)
        for k in range(4):
            y = 0.22 * k
            r.shade(r.box(0, y, 1.18, y + 0.035), "#2a1c10", 0.65)
            r.light(r.box(0.05, y + 0.14, 1.13, y + 0.19), alpha=0.4)
            r.shade(r.box(0.56 + 0.1 * (k % 2), y, 0.6 + 0.1 * (k % 2), y + 0.22), "#2a1c10", 0.5)
            r.fill("#f0ead8", r.box(0.2 + 0.12 * (k % 3), y + 0.06, 0.48 + 0.12 * (k % 3), y + 0.15), 0.8)
    p["cat"] = r = ot.block(s, "sack top", 1.1, 1.0, 48)
    r.fill("#c9b386")
    r.mottle(0.25, 0.25, 0.14)
    r.shade(r.box(0.53, 0, 0.57, 1.0), "#2a1c10", 0.5)
    r.fill("#d8922e", r.oval(0.62, 0.48, 0.27, 0.19))                            # the cat
    r.fill("#d8922e", r.oval(0.36, 0.55, 0.12, 0.11))
    r.fill("#d8922e", r.poly([(0.27, 0.62), (0.3, 0.76), (0.37, 0.65)]))
    r.fill("#d8922e", r.poly([(0.37, 0.65), (0.46, 0.75), (0.46, 0.6)]))
    r.fill("#a8641c", r.line(0.82, 0.4, 0.5, 0.3, 0.07))
    for x in (0.55, 0.68):
        r.fill("#a8641c", r.line(x, 0.34, x + 0.03, 0.62, 0.035))
    p["door"] = r = ot.block(s, "barn door", 4.6, 4.3, 40)
    r.fill(GREEN)
    r.mottle(1.0, 1.0, 0.14)
    for k in range(16):
        r.shade(r.box(0.29 * k, 0, 0.29 * k + 0.035, 4.3), "#0c140e", 0.5)
    for m in (r.box(0.1, 2.08, 4.5, 2.22), r.box(2.23, 0.1, 2.37, 4.2), r.line(0.15, 0.15, 2.2, 2.05, 0.12), r.line(2.4, 0.15, 4.45, 2.05, 0.12),
              r.line(0.15, 4.15, 2.2, 2.25, 0.12), r.line(2.4, 4.15, 4.45, 2.25, 0.12)):
        r.fill("#c9cdc9", m)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.8)) * r.noise(0.5, 0.3), "#5a4a30", 0.7)
    r.drip(1.0, 4.2, 1.6, 0.25, "#8a4a24", 0.45)
    p["iron"] = ot.flat(s, "iron", DARK, 0.1)
    p["yellow"] = r = ot.block(s, "yellow", 0.3, 2.1, 56)
    r.fill(YEL)
    r.mottle(0.1, 0.4, 0.16)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.5)) * r.noise(0.1, 0.1), "#4a3a20", 0.8)
    p["tank"] = r = ot.block(s, "diesel tank", 5.8, 2.3, 30)
    r.fill(TIN)
    r.light(r.box(0, 1.5, 5.8, 1.85), alpha=0.6)
    r.shade(1 - op.ramp(r.Y, 0, 1.0), "#3a3e42", 0.6)
    for x in (0.25, 2.9, 5.5):
        r.shade(r.box(x, 0, x + 0.07, 2.3), "#2a2e32", 0.7)
    r.fill("#c8402e", r.box(2.2, 0.85, 3.6, 1.35))
    r.letters("DIESEL", 2.9, 0.96, 0.28, "#f0ead8", thick=0.2, thin=0.16, serif=False)
    r.drip(4.4, 1.0, 0.9, 0.35, "#8a4a24", 0.55)
    p["tankend"] = r = ot.block(s, "tank end", 2.6, 2.3, 30)
    r.fill(TIN)
    r.shade(1 - op.ramp(r.Y, 0, 1.0), "#3a3e42", 0.6)
    r.raised(0.2, 0.2, 2.4, 2.1, 0.08)
    r.fill(DARK, r.oval(1.3, 1.15, 0.16, 0.16))
    p["pump"] = r = ot.block(s, "diesel pump", 0.95, 1.65, 64)
    r.fill("#2c6b3f")
    r.raised(0.05, 0.05, 0.9, 1.6, 0.03)
    r.fill("#f2ece0", r.box(0.15, 1.0, 0.8, 1.45))
    r.fill("#24282a", r.box(0.22, 1.2, 0.73, 1.38))
    for k in range(4):
        r.fill("#d8dcd0", r.box(0.26 + 0.11 * k, 1.23, 0.33 + 0.11 * k, 1.35))
    r.fill("#1c2024", r.line(0.72, 0.9, 0.82, 0.25, 0.05))
    r.fill("#1c2024", r.box(0.66, 0.85, 0.8, 1.0))
    r.shade((1 - op.ramp(r.Y, 0, 0.5)) * r.noise(0.2, 0.2), "#14100a", 0.8)
    p["canopy"] = r = ot.strip(s, "canopy edge", 6.0, 0.26, 56)
    r.fill(ROOFC)
    r.fill("#c8402e", r.box(0, 0.08, 6, 0.18))
    r.shade(r.noise(0.5, 0.2), "#14181c", 0.25)
    p["canopyunder"] = r = ot.block(s, "canopy under", 4.8, 6.2, 20)
    r.fill("#c9cdc9")
    r.mottle(1.0, 1.0, 0.14)
    r.fill("#f5e3ba", r.box(1.9, 1.4, 2.9, 4.8))
    op.glows(r, 1.9, 1.4, 2.9, 4.8)
    p["conc"] = ot.flat(s, "concrete", "#8a867e", 0.22)
    p["cyl"] = r = ot.strip(s, "cylinder", 1.3, 0.46, 96)
    r.fill("#eeece6")
    r.fill("#c8ccd0", r.box(0, 0, 1.3, 0.07))
    r.fill("#36628c", r.box(0.15, 0.17, 0.55, 0.3))
    r.shade(r.box(0, 0.4, 1.3, 0.46), "#6a6e72", 0.4)
    r.drip(0.9, 0.4, 0.3, 0.1, "#8a4a24", 0.55)

    # the store inside
    hi = EAVES - FY
    xi = 4.0 - T / 2 - (X0 + T)
    zi = Z1 - T - (Z0 + T)

    def lining(name, length, px=28):
        r = ot.block(s, name, length, hi, px)
        tin(r, False)
        r.fill("#a8845a", r.box(0, 0, length, 2.6))
        for k in range(int(length / 0.3) + 1):
            r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.03, 2.6), "#3a2410", 0.45)
        r.fill("#6a4a2c", r.box(0, 2.6, length, 2.74))
        ot.foot(r, 0.35)
        return r
    r = p["ifront"] = lining("inside front", xi)
    for x in (-10.0, 0.5):
        u = xi - (x - (X0 + T))
        ot.glazing(r, u - 1.75, 0.9 - FY, u + 1.75, 2.9 - FY, 3, GREEN, day=True)
    r = p["iback"] = lining("inside back", xi)
    for k, x in enumerate(np.arange(1.0, 7.0, 1.2)):                             # hoses and wire on pegs
        col = ("#3f6a4a", "#8a9298", "#c8402e", "#8a9298", "#2a2620")[k % 5]
        r.fill(col, np.maximum(r.oval(x, 1.7, 0.45, 0.45) - r.oval(x, 1.7, 0.3, 0.3), 0))
        r.fill(DARK, r.box(x - 0.04, 2.1, x + 0.04, 2.35))
    for k in range(9):                                                          # long tools in a row
        x = 9.0 + 0.45 * k
        r.fill("#c8a46a", r.box(x, 0.35, x + 0.07, 2.2))
        r.fill("#4a5056", r.box(x - 0.12, 0.1, x + 0.19, 0.45))
    hm.poster(r, 14.2, 1.0, 1.3, 1.4, "#e8d060", "#5a3a20")
    p["iwest"] = r = lining("inside west", zi, 24)
    for y in (0.5, 1.2, 1.9):
        r.fill("#6a4a2c", r.box(4.0, y, 30.0, y + 0.09))
        x = 4.15
        while x < 29.4:
            w, h = float(r.rng.uniform(0.25, 0.7)), float(r.rng.uniform(0.2, 0.55))
            r.fill(("#2f5a8a", "#c8a038", "#8a3a30", "#e0d8c4", "#3f6a4a", "#c9b386")[int(r.rng.integers(6))], r.box(x, y + 0.09, x + w, y + 0.09 + h))
            x += w + float(r.rng.uniform(0.05, 0.3))
    p["ieast"] = r = lining("inside east", zi, 24)
    for k in range(20):                                                         # sacks stacked against the warehouse wall
        for j in range(4 - (k % 7 == 3)):
            x, y = 6.0 + 1.05 * k, 0.02 + 0.34 * j
            r.fill(SACKS[(k + j) % 5], r.box(x, y, x + 1.0, y + 0.32))
            r.shade(r.box(x, y, x + 1.0, y + 0.05), "#2a1c10", 0.55)
    r.fill("#c9cdc9", r.box(31.0, 0, 33.0, 2.5))                                 # the door through to the warehouse, shut
    r.raised(31.1, 0.1, 32.9, 2.4, 0.07, sunk=True)
    p["floor"] = r = ot.block(s, "floor", xi, zi, 20)
    r.fill("#8d8980")
    r.mottle(2.5, 2.5, 0.18)
    for k in range(1, 6):
        r.shade(r.box(0, 6.0 * k, xi, 6.0 * k + 0.06), "#3a362c", 0.55)
    for k in range(34):                                                         # boot prints from the door to the till
        x, y = DOOR[0] - (X0 + T) + 0.18 * (-1) ** k + float(r.rng.uniform(-0.1, 0.1)), zi - 0.4 - 0.29 * k
        r.shade(r.oval(x, y, 0.08, 0.15), "#4a3a22", max(0.1, 0.6 - 0.015 * k))
    p["ceil"] = r = ot.block(s, "ceiling", xi, zi, 12)
    r.fill("#b8bcb8")
    for k in range(10):
        r.fill("#6a7278", r.box(0, 3.6 * k + 1.0, xi, 3.6 * k + 1.3))
    for x in (4.5, 13.0):
        for y in (6.0, 15.0, 24.0, 31.0):
            r.fill("#f5e3ba", r.box(x - 0.3, y - 1.0, x + 0.3, y + 1.0))
            op.glows(r, x - 0.3, y - 1.0, x + 0.3, y + 1.0)
    p["jamb"] = ot.flat(s, "jamb", GREEN, 0.14)
    p["counter"] = r = ot.block(s, "counter", 8.0, 1.04, 48)
    r.fill(WOOD)
    for k in range(27):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.03, 1.04), "#2a1c10", 0.55)
    r.fill("#f0ead8", r.box(1.5, 0.4, 2.3, 0.85))
    r.fill(GREEN, r.box(4.0, 0.35, 5.4, 0.75))
    ot.foot(r, 0.4)
    p["top"] = r = ot.block(s, "counter top", 8.2, 1.1, 40)
    r.fill("#a98456")
    r.mottle(1.2, 0.15, 0.18)
    r.fill("#f0ead8", r.box(2.0, 0.25, 2.8, 0.85))
    r.fill("#24282a", r.box(5.2, 0.25, 5.8, 0.85))                               # the till and the coffee
    r.fill("#8a9298", r.oval(6.6, 0.55, 0.24, 0.24))
    r.fill("#3a2414", r.oval(6.6, 0.55, 0.16, 0.16))
    for x in (7.1, 7.45):
        r.fill("#c8402e", r.oval(x, 0.4, 0.11, 0.11))
    p["shelf"] = r = ot.block(s, "shelf unit", 9.0, 1.9, 40)
    hm.goods(r, 0.47, "#4a3826")
    p["shelftop"] = ot.flat(s, "shelf top", "#8a663e", 0.2)
    return p


def stack(t, p, x, z, sack, far):
    y = FY + 0.18
    if not far:
        t.box((x, FY + 0.09, z), (1.35, 0.18, 1.25), p["pallet"], sides="SNEWU", per={"U": p["pallettop"]})
    t.box((x, y + 0.43, z), (1.12, 0.86, 1.0), p[sack], sides="SNEWU", per={"U": p["cat"] if x == 1.8 else p[sack]})


def model(t, p, st, far):
    none = ()
    # the slab
    ax0, ax1, az0, az1 = CX - 18.3, CX + 18.3, -19.2, 21.2
    t.flat_up(ax0, ax1, az0, az1, FY, p["apron"], whole=True)
    if not far:
        for way, at, a, b in (("south", az1, ax0, ax1), ("north", az0, ax0, ax1), ("east", ax1, az0, az1), ("west", ax0, az0, az1)):
            t.face(way, a, b, -0.45, FY, at, p["edge"], whole=True, ground=False)
    # the shed
    t.wall("south", Z1, X0, X1, FY, EAVES, p["front"], none if far else [DOOR])
    t.face("north", X0, X1, FY, EAVES, Z0, p["side"], whole=True)
    for way, x in (("west", X0), ("east", X1)):
        t.face(way, Z0, Z1, FY, EAVES, x, p["side"], whole=True)
    g = [(-18.0, EAVES), (18.0, EAVES), (0.0, RIDGE)]
    sh.shape(t, p["gable"], [(CX + x, y, Z1) for x, y in g], [(x + 18, y - EAVES) for x, y in g], 1.0)
    sh.shape(t, p["gable"], [(CX - x, y, Z0) for x, y in g], [(x + 18, y - EAVES) for x, y in g], 0.95)
    # the roof
    r = p["roof"]
    z0, z1 = Z0 - 0.6, Z1 + 0.6
    lo, hi = EAVES - 4.6 * 0.65 / 18.0 + 0.22, RIDGE + 0.22
    east, west = CX + 18.65, CX - 18.65
    uv = [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)]
    sh.shape(t, r, [(east, lo, z1), (east, lo, z0), (CX, hi, z0), (CX, hi, z1)], uv, 0.92)
    sh.shape(t, r, [(west, lo, z0), (west, lo, z1), (CX, hi, z1), (CX, hi, z0)], uv, 1.0)
    if not far:
        t.box((CX, RIDGE + 0.26, CZ), (0.36, 0.18, 37.2), p["green"], sides="SNEWU")
    if not far:
        g2 = p["green"]
        ev = [(0, 0), (g2.mw, 0), (g2.mw, g2.mh), (0, g2.mh)]
        for x, a, b in ((west, west, X0), (east, X1, east)):
            t.flat_up(a, b, z0, z1, lo - 0.22, p["porchunder"], down=True, whole=True)
        for z, south in ((z1, True), (z0, False)):
            for x in (west, east):
                pts = [(x, lo - 0.22, z), (CX, hi - 0.22, z), (CX, hi, z), (x, lo, z)]
                if (x < CX) != south:
                    pts = [pts[1], pts[0], pts[3], pts[2]]
                sh.shape(t, g2, pts, ev, 0.9)
    # the blank board on the front gable
    t.box((CX, 7.60, Z1 + 0.18), (18.0, 2.20, 0.16), p["green"], sides="SEWUD" if not far else "S", per={"S": p["sign"]})
    # the porch: a lean-to roof on four posts
    pz, ya, yb = Z1 + 4.1, 4.30, 3.55
    r = p["porchtop"]
    sh.shape(t, r, [(-14.2, yb, pz), (6.2, yb, pz), (6.2, ya, Z1), (-14.2, ya, Z1)], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 1.0)
    t.face("south", -14.2, 6.2, yb - 0.25, yb, pz, p["green"], whole=True, ground=False)
    if not far:
        u = p["porchunder"]
        sh.shape(t, u, [(-14.2, ya - 0.25, Z1), (6.2, ya - 0.25, Z1), (6.2, yb - 0.25, pz), (-14.2, yb - 0.25, pz)],
                 [(0, 0), (u.mw, 0), (u.mw, u.mh), (0, u.mh)], 0.8)
        g2 = p["green"]
        ev = [(0, 0), (g2.mw, 0), (g2.mw, g2.mh), (0, g2.mh)]
        sh.shape(t, g2, [(6.2, yb - 0.25, pz), (6.2, ya - 0.25, Z1), (6.2, ya, Z1), (6.2, yb, pz)], ev, 0.9)
        sh.shape(t, g2, [(-14.2, ya - 0.25, Z1), (-14.2, yb - 0.25, pz), (-14.2, yb, pz), (-14.2, ya, Z1)], ev, 0.9)
    for x in (-13.6, -8.5, -2.5, 5.6):
        t.box((x, 1.75, Z1 + 3.70), (0.20, 3.50, 0.20), p["wood"], sides="SEW" if far else "SNEW")
    for x, sack in ((-11.4, "sack tan"), (-9.6, "sack red"), (-0.5, "sack blue"), (1.8, "sack tan"), (3.9, "sack red")):
        if not far:
            stack(t, p, x, Z1 + 1.45, sack, far)
    if far:
        for x, sack in ((-10.5, "sack red"), (1.8, "sack tan")):
            t.box((x, FY + 0.53, Z1 + 1.45), (3.0, 0.9, 1.1), p[sack], sides="SEWU")
    # the diesel pump under its canopy, and the bulk tank
    t.box((-22.5, 4.35, 8.0), (4.8, 0.26, 6.2), p["canopy"], sides="SNEWU" if far else "SNEWUD", per={"U": p["roof"], "D": p["canopyunder"]})
    t.box((-22.5, 1.05, 8.0), (0.95, 1.65, 0.72), p["pump"], sides="SNEWU", per={"U": p["iron"]})
    for z in (5.8, 10.2):
        t.box((-22.5, 2.2, z), (0.22, 4.2, 0.22), p["iron"], sides="S" if far else "SNEW")
    t.box((-22.5, 1.45, -3.0), (2.6, 2.3, 5.8), p["tank"], sides="SNEWU", per={"S": p["tankend"], "N": p["tankend"]})
    # the propane cage
    PX, PZ = -15.4, 12.5
    y = p["yellow"]
    t.box((PX, 2.12, PZ), (2.0, 0.08, 4.1), y, sides="SNEWU" if far else "SNEWUD")
    if far:
        t.box((PX, 1.10, PZ), (2.0, 2.0, 4.1), y, sides="SNEW")
    for dz in () if far else (-2.0, 2.0):
        for dx in (-0.95, 0.95):
            t.box((PX + dx, 1.10, PZ + dz), (0.08, 2.08, 0.08), y, sides="SNEW")
    if far:
        return
    t.box((-22.5, 0.12, 8.0), (2.4, 0.24, 5.4), p["conc"], sides="SNEWU")
    for z, o in ((5.8, -0.65), (10.2, 0.65)):
        t.box((-22.5, 0.525, z + o), (0.20, 1.15, 0.20), y, sides="SNEWU")
    for z in (-4.8, -1.2):
        t.box((-22.5, 0.35, z), (2.8, 0.70, 0.5), p["conc"], sides="SNEWU")
    t.box((PX, 0.12, PZ), (2.2, 0.08, 4.4), p["conc"], sides="SNEWU")
    for dx in (-0.95, 0.95):
        t.box((PX + dx, 1.10, PZ), (0.08, 2.08, 0.08), y, sides="SNEW")
    t.box((PX, 1.15, PZ), (1.96, 0.06, 4.06), y, sides="SNEWUD")
    for dz in (-1.5, -1.0, -0.5, 0.5, 1.0, 1.5):
        t.box((PX - 0.95, 1.12, PZ + dz), (0.035, 1.96, 0.035), p["iron"], sides="EW")
    for yy in (0.48, 0.82, 1.48, 1.82):
        t.box((PX - 0.95, yy, PZ), (0.035, 0.035, 4.0), p["iron"], sides="WEU")
        for ez in (-2.0, 2.0):
            t.box((PX, yy, PZ + ez), (1.9, 0.035, 0.035), p["iron"], sides="SNU")
    for dz in (-1.4, -0.7, 0.0, 0.7, 1.4):
        for base in (0.16, 1.18):
            sh.round_wall(t, p["cyl"], PX, PZ + dz, 0.21, base, base + 0.46, 6)
            sh.cap(t, p["cyl"], PX, PZ + dz, 0.21, base + 0.46, 6, peak=0.12)
    # the barn door on its track
    t.box((12.0, 4.55, Z1 + 0.18), (9.6, 0.18, 0.22), p["iron"], sides="SEWUD")
    t.box((12.0, 2.25, Z1 + 0.12), (4.6, 4.3, 0.16), p["green"], sides="SEWU", per={"S": p["door"]})
    cv.reveals(t, "south", Z1, T, [DOOR], p["jamb"], y_from=FY)

    t.inside()
    a, b, c, d = X0 + T, 4.0 - T / 2, Z0 + T, Z1 - T
    f, h = FY + 0.04, EAVES
    t.wall("north", d, a, b, f, h, p["ifront"], [DOOR], Y0=FY)
    t.face("south", a, b, f, h, c, p["iback"], whole=True)
    t.face("east", c, d, f, h, a, p["iwest"], whole=True)
    t.face("west", c, d, f, h, b, p["ieast"], whole=True)
    t.flat_up(a, b, c, d, f, p["floor"], whole=True)
    t.flat_up(a, b, c, d, h, p["ceil"], down=True, whole=True)
    t.flat_up(DOOR[0] - 1.2, DOOR[0] + 1.2, d, Z1, f, p["conc"], whole=True)
    t.box((-5.5, FY + 0.46, 6.0), (8.0, 0.92, 0.90), p["counter"], sides="SNEW")
    t.box((-5.5, FY + 0.98, 6.0), (8.2, 0.12, 1.10), p["shelftop"], sides="SNEWU", per={"U": p["top"]})
    for x in (-11.0, 1.0):
        t.box((x, FY + 0.95, 9.5), (1.10, 1.90, 9.0), p["shelftop"], sides="SNEWU", per={"E": p["shelf"], "W": p["shelf"]})


ot.build(__file__, "oxgate_coop_store", {"": {"seed": 1958}}, paint, model,
         "The farm co-op, painted: the corrugated shed with a blank board in its gable, the feed porch and pallets, the "
         "barn door, the diesel pump, tank and propane cage; the store walked in.")
