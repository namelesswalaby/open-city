"""The outside iron fire stair for a three-storey brick house, painted: treads, chequer plate, rails and bracing are pictures.

Run with:  python3 art/build.py kit_fire_stair_3_painted
The layout of art/kit_fire_stair.py (house face at -x, landings at 0.72, 3.92 and 7.12 m, ground flight from +z), on
art/lib/oc_trade.py and oc_cutout.py. As that one, no collider: the builder adds it. Somebody on the middle floor keeps
tomatoes on the landing.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits
import oc_cutout

IRON, DECK = "#30363a", "#4a5157"
LANDINGS = ((0.72, 2.34, 3.84), (3.92, -3.84, -2.34), (7.12, 2.34, 3.84))
FLIGHTS = ((0.50, 0.0, 4.92, 0.72, 3.84, 4), (0.50, 0.72, 2.34, 3.92, -2.34, 18), (-0.48, 3.92, -2.34, 7.12, 2.34, 18))


def plate(r):
    r.fill(DECK)
    r.mottle(0.5, 0.5, 0.14, warm=False)
    r.fill("#7a4a2c", r.noise(0.3, 0.3) > 0.66, 0.7)


def steel(r):
    """Rail: u 0..6, y 0..1.05. Brace, above it: u 0..7.6, y 1.2..4.4."""
    r.fill(IRON)
    r.mottle(0.4, 0.4, 0.14, warm=False)
    r.fill("#7a4a2c", r.noise(0.16, 0.1) > 0.7, 0.8)
    mask = r.box(0, 0.98, 6.0, 1.05) + r.box(0, 0.5, 6.0, 0.545)
    x = 0.02
    while x < 6.0:
        mask = mask + r.box(x, 0.0, x + 0.028, 1.0)
        x += 0.3
    for x0, x1 in ((0.0, 3.8), (3.8, 7.6)):
        mask = mask + r.line(x0, 4.38, x1, 1.22, 0.06)
        if x0 == 0.0:                                                            # crossed only below the middle landing
            mask = mask + r.line(x0, 1.22, x1, 4.38, 0.06)
    return np.clip(mask, 0, 1)


def paint(s, st):
    p = {}
    for n, steps in (("short", 4), ("long", 18)):
        long = 1.3 if steps == 4 else 5.7
        p[n] = r = ot.block(s, n + " flight treads", 0.92, long, 44 if steps == 4 else 40)
        r.fill("#14181a")
        for k in range(steps):
            y = k * long / steps
            tread = r.box(0.06, y + 0.04, 0.86, y + long / steps * 0.82)
            r.fill(DECK, tread)
            r.fill("#8a949a", r.box(0.06, y + long / steps * 0.72, 0.86, y + long / steps * 0.82), 0.8)
            r.shade(tread * r.noise(0.12, 0.08), "#6a4a34", 0.6)
        r.fill(IRON, r.box(0, 0, 0.06, long) + r.box(0.86, 0, 0.92, long))
    p["deck"] = r = ot.block(s, "landing", 2.18, 1.5, 48)
    plate(r)
    for j in range(16):
        for k in range(23):
            x, y = 0.06 + k * 0.095, 0.06 + j * 0.095
            r.light(r.line(x, y, x + 0.04, y + (0.035 if (j + k) % 2 else -0.035), 0.012), "#aab4ba", 0.45)
    p["iron"] = r = ot.strip(s, "iron section", 6.0, 0.2, 40)
    r.fill(IRON)
    r.mottle(0.7, 0.1, 0.18, warm=False)
    r.fill("#7a4a2c", r.noise(0.3, 0.1) > 0.68, 0.75)
    p["pot"] = ot.flat(s, "clay pot", "#a4552f", 0.2)
    p["leaf"] = r = ot.flat(s, "tomato plant", "#3f6a34", 0.45)
    r.fill("#c23a2e", r.oval(0.3, 0.3, 0.09, 0.07) + r.oval(0.7, 0.45, 0.09, 0.07))
    return p


def rail(t, a, b, h=1.02):
    """A see-through rail from foot a to foot b."""
    n = min(6.0, math.dist(a, b))
    cut.quad(t, [a, b, (b[0], b[1] + h, b[2]), (a[0], a[1] + h, a[2])], [(0, 0), (n, 0), (n, 1.05), (0, 1.05)])


def model(t, p, st, far):
    for x in (-1.04, 1.04):
        t.box((x, 2.485, -3.78), (0.12, 4.97, 0.12), p["iron"], sides="SNEW")
        t.box((x, 4.085, 3.78), (0.12, 8.17, 0.12), p["iron"], sides="SNEW")
    if far:
        for y, z0, z1 in LANDINGS:
            t.box((0.0, y - 0.06, (z0 + z1) / 2), (2.18, 0.12, z1 - z0), p["iron"], sides="SNEWU", per={"U": p["deck"]})
        for fx, y0, z0, y1, z1, steps in FLIGHTS:
            a, b = fx - 0.46, fx + 0.46
            pts = [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)] if z1 < z0 else [(b, y0, z0), (a, y0, z0), (a, y1, z1), (b, y1, z1)]
            bits.quad(t, p["short" if steps == 4 else "long"], *pts)
            bits.quad(t, p["iron"], pts[1], pts[0], pts[3], pts[2])                # and from below
        return
    for i, (y, z0, z1) in enumerate(LANDINGS):
        t.box((0.0, y - 0.06, (z0 + z1) / 2), (2.18, 0.12, z1 - z0), p["iron"], sides="SNEWUD", per={"U": p["deck"], "D": p["deck"]})
        rail(t, (1.04, y, z0), (1.04, y, z1))
        end = z0 if z0 < 0 else z1
        rail(t, (-1.04, y, end), (1.04 if i else 0.02, y, end))
    for fx, y0, z0, y1, z1, steps in FLIGHTS:
        r = p["short" if steps == 4 else "long"]
        a, b = fx - 0.46, fx + 0.46
        if z1 < z0:                                                              # climbing away from +z
            low, high = [(a, y0, z0), (b, y0, z0)], [(b, y1, z1), (a, y1, z1)]
        else:
            low, high = [(b, y0, z0), (a, y0, z0)], [(a, y1, z1), (b, y1, z1)]
        sh.shape(t, r, low + high, [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)])
        down = [(x, y - 0.2, z) for x, y, z in (low[1], low[0], high[1], high[0])]
        sh.shape(t, r, down, [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 0.6)
        for x, out in ((a, -1), (b, 1)):
            q = [(x, y0 - 0.2, z0), (x, y1 - 0.2, z1), (x, y1, z1), (x, y0, z0)]
            if (z1 < z0) != (out > 0):
                q = [q[1], q[0], q[3], q[2]]
            bits.quad(t, p["iron"], *q)
            rail(t, (x, y0, z0), (x, y1, z1))
    for z0, z1, y0, y1, u0 in ((-3.76, 3.76, 0.72, 3.86, 0.0), (-3.76, 3.76, 3.98, 7.06, 3.8)):
        cut.quad(t, [(1.04, y0, z1), (1.04, y0, z0), (1.04, y1, z0), (1.04, y1, z1)], [(u0, 1.2), (u0 + 3.8, 1.2), (u0 + 3.8, 4.4), (u0, 4.4)])
    for x, z, k in ((0.72, -3.55, 1.0), (0.38, -3.6, 0.75)):                      # the tomatoes
        t.box((x, 3.92 + 0.13 * k, z), (0.26 * k, 0.26 * k, 0.26 * k), p["pot"], sides="SNEWU")
        bits.globe(t, p["leaf"], x, 3.92 + 0.47 * k, z, 0.2 * k, 0.24 * k, 5)


if __name__ == "__main__":
    name = os.path.basename(__file__)[:-3]
    cut = oc_cutout.Cutout(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", name + "_cutout.png"), 7.6, 4.4, 72, steel, base=IRON)
    ot.build(__file__, "kit_fire_stair", {"": {"seed": 243}}, paint, model,
             "Outside iron fire stair for a three-storey brick house: landings at 0.72, 3.92 and 7.12 m, see-through rails and "
             "bracing, house face at -x, tomatoes on the middle landing.", solid_shape=False)
