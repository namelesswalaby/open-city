"""Five metres of iron park fence: bars, spear heads and rails on one see-through painted face, three posts modelled.

Run with:  python3 art/build.py kit_iron_fence_5_painted
On art/lib/oc_trade.py and oc_cutout.py. Black paint gone green-black and chipped to rust at the feet. kit_iron_gate_painted
is the same park's gate. Origin on the ground at the middle, the run along x.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits
import oc_cutout

IRON = "#2b3531"


def rusted(r):
    r.fill(IRON)
    r.mottle(0.25, 0.25, 0.18, warm=False)
    r.fill("#7a4a2c", (r.noise(0.09, 0.12) > 0.68) * (1 - np.clip((r.Y - 0.1) / 0.5, 0, 1)), 0.85)
    r.fill("#6a4430", r.noise(0.07, 0.07) > 0.76, 0.6)


def bars(r, x0, x1, top, step=0.13):
    """Upright bars with spear heads between x0 and x1; top(x): how high each stands. Two rails tie them."""
    mask = r.box(0, 0, 0.001, 0.001) * 0
    n = int(round((x1 - x0) / step))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        h = top(x)
        mask = np.maximum(mask, r.box(x - 0.016, 0.07, x + 0.016, h - 0.09))
        mask = np.maximum(mask, r.poly([(x - 0.038, h - 0.1), (x, h), (x + 0.038, h - 0.1), (x, h - 0.14)]))
        r.light(r.box(x - 0.012, 0.07, x - 0.004, h - 0.1), "#7a8a82", 0.55)
    for i in range(64):                                                          # the rails follow the bars' tops
        a, b = x0 + i * (x1 - x0) / 64, x0 + (i + 1) * (x1 - x0) / 64
        for y0, y1 in ((0.14, 0.14), (top(a) - 0.24, top(b) - 0.24)):
            mask = np.maximum(mask, r.line(a, y0, b, y1, 0.055))
    return mask


def paint(s, st):
    p = {"iron": ot.block(s, "iron post", 0.5, 1.5, 90)}
    rusted(p["iron"])
    return p


def model(t, p, st, far):
    for x in (-2.45, 0.0, 2.45):
        t.box((x, 0.71, 0.0), (0.09, 1.42, 0.09), p["iron"], sides="SNEWU")
    if not far:
        cut.quad(t, [(-2.5, 0, 0), (2.5, 0, 0), (2.5, 1.35, 0), (-2.5, 1.35, 0)], [(0, 0), (5, 0), (5, 1.35), (0, 1.35)])


if __name__ == "__main__":
    name = os.path.basename(__file__)[:-3]
    cut = oc_cutout.Cutout(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", name + "_cutout.png"), 5.0, 1.35, 104,
                           lambda r: (rusted(r), bars(r, 0.0, 5.0, lambda x: 1.3))[1], base=IRON)
    sys.modules["iron_fence_solid"] = sh.own_solid(name, [(-2.5, 2.5, 0.0, 1.35, -0.05, 0.05)])
    ot.build(__file__, "iron_fence_solid", {"": {"seed": 241}}, paint, model,
             "Five metres of iron park fence: see-through painted bars with spear heads, three posts. Chains end to end.")
    bits.drop_far(__file__)
