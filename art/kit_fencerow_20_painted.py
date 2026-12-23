"""Twenty meters of farm wire fence, painted: six split cedar posts, one leaning, and three wires.

Run with:  python3 art/build.py kit_fencerow_20_painted
Today's shape and solid (art/kit_fencerow_20.py), on art/lib/oc_yard.py. A farmer set these by hand and has not got round
to the one the frost heaved over. Three-sided posts, the wires stapled round it.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

XS, LEAN = (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0), 3


def paint(s, st):
    p = {}
    for name, colour in (("post", "#8a7058"), ("grey", "#76695a")):
        p[name] = r = ot.block(s, name, 0.3, 1.46, 150)
        r.fill(colour)
        r.mottle(0.1, 0.5, 0.2)
        r.mottle(0.02, 0.3, 0.2)
        for k in range(7):
            x, y = float(r.rng.uniform(0, 0.3)), float(r.rng.uniform(0.2, 1.4))
            r.shade(r.line(x, y, x + 0.01, y - float(r.rng.uniform(0.2, 0.6)), 0.008), "#241810", 0.75)
        r.shade(1 - yd.op.ramp(r.Y, 0.15, 0.55), "#4a4a26", 0.65)
        r.light(yd.op.ramp(r.Y, 1.25, 1.46), "#e8e0cc", 0.3)
        for y in (0.58, 0.96, 1.34):
            r.fill("#7a4a2a", r.box(0.02, y - 0.012, 0.28, y + 0.012), 0.8)         # rust under each staple
    p["end"] = r = ot.block(s, "post end", 0.16, 0.16, 180)
    r.fill("#a08a6c")
    for rad in (0.06, 0.035):
        r.shade(r.oval(0.08, 0.08, rad, rad), "#5a4430", 0.4)
    p["wire"] = r = yd.plain(s, "wire", "#99a0a6", 0.3, metres=(1.0, 0.1), px=48)
    r.mottle(0.1, 0.1, 0.2)
    return p


def at(i, y):
    """Where post i is at height y: the fourth leans."""
    if i != LEAN:
        return (XS[i], y, 0.0)
    t = max(0.0, (y + 0.2) / 1.46)
    return (XS[i] + 0.24 * t, y, 0.34 * t)


def model(t, p, st, far):
    for i in range(len(XS)):
        w, top = (0.095, 1.3) if i in (0, 5) else (0.08, 1.26)
        corner = ((-w, w * 0.55), (w, w * 0.55), (0.0, -w * 0.9))
        low = [(at(i, -0.2)[0] + a, -0.2, at(i, -0.2)[2] + b) for a, b in corner]
        high = [(at(i, top)[0] + a, top, at(i, top)[2] + b) for a, b in corner]
        r = p["grey" if i % 2 else "post"]
        for k in range(3):
            j = (k + 1) % 3
            yd.quad(t, r, [low[k], low[j], high[j], high[k]])
        sh.shape(t, p["end"], high, [(0.0, 0.0), (0.16, 0.0), (0.08, 0.16)])
    for wy in (0.38, 0.76, 1.14):
        for i, j in ((0, 2), (2, 3), (3, 4), (4, 5)):                               # straight runs need no break at a post
            a, b = at(i, wy), at(j, wy)
            yd.quad(t, p["wire"], [(a[0], wy - 0.012, a[2]), (b[0], wy - 0.012, b[2]), (b[0], wy + 0.012, b[2]),
                                   (a[0], wy + 0.012, a[2])], both=True)


ot.build(__file__, "kit_fencerow_20", {"": dict(seed=619)}, paint, model,
         "Twenty meters of farm wire fence: six weathered posts every four meters, one leaning, and three wires.")
yd.no_far(__file__)
