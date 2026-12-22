"""Saturday's yard sale, painted: two folding tables of somebody's things, the clothes rack, a bike and the sign.

Today's size (art/kit_yard_sale.py). The household is clearing out: baby things, records, a lamp, coats nobody will wear.
The cardboard sign is lettered by hand, with a price gone down once. No solid shape.

Run with:  python3 art/build.py kit_yard_sale_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd
import math


def paint(s, st):
    p = {}
    p["top"] = r = ot.block(s, "table top", 1.68, 0.74, 150)
    r.fill("#e2e0d8")
    r.mottle(0.4, 0.3, 0.14)
    for x, y, w, h, c in ((0.08, 0.08, 0.3, 0.3, "#2c2e36"), (0.12, 0.42, 0.26, 0.22, "#a8483c"), (0.46, 0.1, 0.2, 0.5, "#4a6a8a"),
                          (0.72, 0.36, 0.34, 0.26, "#d8b05c"), (0.78, 0.06, 0.24, 0.2, "#6a8a5a"), (1.1, 0.12, 0.3, 0.44, "#7a5a8a"),
                          (1.44, 0.3, 0.18, 0.34, "#c87a3c")):
        r.shade(r.box(x + 0.02, y - 0.025, x + w + 0.02, y + h - 0.025, 0.02), "#4a4438", 0.45)
        r.fill(c, r.box(x, y, x + w, y + h))
        r.raised(x, y, x + w, y + h, 0.012)
        r.fill("#f2ecd8", r.box(x + w - 0.07, y + 0.02, x + w - 0.01, y + 0.065))     # price stickers
    r.fill("#d8d4c8", r.oval(0.23, 0.23, 0.11, 0.11))
    r.fill("#26262c", r.oval(0.23, 0.23, 0.03, 0.03))
    p["edge"] = yd.plain(s, "table edge", "#b8b6ae", 0.3, metres=(1.68, 0.05), px=64)
    p["steel"] = yd.plain(s, "steel tube", "#5a6068", 0.25)
    for name, colour in (("card", "#b89364"), ("card2", "#96754d")):
        p[name] = r = ot.block(s, name + " box", 0.5, 0.34, 130)
        r.fill(colour)
        r.mottle(0.2, 0.15, 0.15)
        r.fill("#d8c49c", r.box(0.21, 0.0, 0.29, 0.34), 0.75)
        r.shade(r.box(0, 0.3, 0.5, 0.315), "#4a3218", 0.6)
        r.fill("#3a2c1c", r.line(0.04, 0.12, 0.17, 0.13, 0.02))
        r.fill("#3a2c1c", r.line(0.04, 0.07, 0.13, 0.075, 0.02))
    p["boxtop"] = r = ot.block(s, "open box", 0.5, 0.4, 130)
    r.fill("#a8855a")
    r.fill("#3a2e22", r.box(0.04, 0.04, 0.46, 0.36))
    for x, c in ((0.08, "#c85a48"), (0.17, "#e8d8a0"), (0.26, "#5a8aa8"), (0.35, "#8aa060")):
        r.fill(c, r.box(x, 0.07, x + 0.06, 0.32))
    p["base"] = r = yd.plain(s, "lamp base", "#3b6973", 0.2, metres=(0.14, 0.26))
    r.light(r.box(0.025, 0.02, 0.05, 0.24, 0.01), alpha=0.5)
    p["shade"] = r = ot.block(s, "lamp shade", 0.32, 0.24, 160)
    r.fill("#efe8d4")
    r.mottle(0.1, 0.1, 0.12)
    r.fill("#a8884a", r.box(0, 0.0, 0.32, 0.025))
    r.fill("#f8f4e4", r.box(0.2, 0.08, 0.28, 0.13))
    for name, colour, stripe in (("red", "#9c3e36", None), ("blue", "#3a5a7c", "#c8d0d8"), ("gold", "#c99a38", "#7a4a20")):
        p[name] = r = ot.block(s, name + " coat", 0.34, 0.66, 130)
        r.fill(colour)
        r.mottle(0.1, 0.25, 0.18)
        if stripe:
            for y in (0.2, 0.3):
                r.fill(stripe, r.box(0, y, 0.34, y + 0.03))
        r.shade(r.box(0.165, 0.03, 0.178, 0.56), "#18121a", 0.6)
        r.shade(r.oval(0.17, 0.64, 0.06, 0.07), "#18121a", 0.7)
        for x in (0.065, 0.265):
            r.shade(r.box(x, 0.05, x + 0.012, 0.48), "#18121a", 0.45)
    p["wheel"] = r = ot.block(s, "bike wheel", 0.6, 0.6, 130)
    r.fill("#232529")
    r.fill("#9aa0a6", r.oval(0.3, 0.3, 0.235, 0.235))
    r.fill("#3a3e46", r.oval(0.3, 0.3, 0.205, 0.205))
    for i in range(8):
        a = i * math.pi / 8
        r.fill("#aab0b6", r.line(0.3 - 0.2 * math.cos(a), 0.3 - 0.2 * math.sin(a), 0.3 + 0.2 * math.cos(a), 0.3 + 0.2 * math.sin(a), 0.012))
    r.fill("#c8ccd0", r.oval(0.3, 0.3, 0.045, 0.045))
    p["frame"] = yd.plain(s, "bike frame", "#b83c32", 0.3, metres=(0.04, 0.6))
    p["saddle"] = yd.plain(s, "saddle", "#26262a", 0.2, metres=(0.2, 0.05))
    p["stake"] = yd.plain(s, "stake", "#6b4f34", 0.3, metres=(0.05, 1.0))
    p["sign"] = r = ot.block(s, "yard sale sign", 0.68, 0.48, 300)
    r.fill("#cfa978")
    r.mottle(0.25, 0.2, 0.14)
    r.letters("YARD", 0.34, 0.29, 0.14, "#1c1a1a", thick=0.24, thin=0.18, serif=False, wobble=0.04)
    r.letters("SALE", 0.34, 0.12, 0.14, "#a8281e", thick=0.24, thin=0.18, serif=False, wobble=0.04)
    r.letters("8 - 2", 0.34, 0.03, 0.065, "#1c1a1a", thick=0.18, thin=0.16, serif=False, wobble=0.04)
    p["cardback"] = yd.plain(s, "cardboard back", "#b89364", 0.3, metres=(0.68, 0.48))
    return p


def wheel(t, p, x, z, n):
    pts = [(x + 0.3 * math.sin(math.tau * (i + 0.5) / n), 0.29 - 0.3 * math.cos(math.tau * (i + 0.5) / n), z) for i in range(n)]
    for i in range(1, n - 1, 2):
        q = [pts[0], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]]
        yd.quad(t, p["wheel"], q, [(a - x + 0.3, b - 0.29 + 0.3) for a, b, _ in q], both=True)


def lamp(t, p):
    lx, lz = -0.52, -0.32
    yd.beam(t, p["base"], (lx, 0.73, lz), (lx, 0.99, lz), 0.14)
    lo, hi = ((-0.16, 0.16), (0.16, 0.16), (0.16, -0.16), (-0.16, -0.16)), ((-0.08, 0.08), (0.08, 0.08), (0.08, -0.08), (-0.08, -0.08))
    for i in range(4):
        j = (i + 1) % 4
        yd.quad(t, p["shade"], [(lx + lo[i][0], 0.97, lz + lo[i][1]), (lx + lo[j][0], 0.97, lz + lo[j][1]),
                                (lx + hi[j][0], 1.21, lz + hi[j][1]), (lx + hi[i][0], 1.21, lz + hi[i][1])])
    yd.quad(t, p["shade"], [(lx + a, 1.21, lz + b) for a, b in hi])


def post(t, r, a, b, w, far):
    """A tube; from far off, one face seen from both sides."""
    if not far:
        yd.beam(t, r, a, b, w)
        return
    dx, dy = b[0] - a[0], b[1] - a[1]                                             # every one of these runs in an x-y plane
    k = w / 2 / math.hypot(dx, dy)
    side = lambda q, s: (q[0] + s * dy * k, q[1] - s * dx * k, q[2])
    yd.quad(t, r, [side(a, -1), side(a, 1), side(b, 1), side(b, -1)], both=True)


def model(t, p, st, far):
    for cx, cz in ((-1.10, -0.35), (1.00, -0.25)):
        t.box((cx, 0.705, cz), (1.68, 0.05, 0.74), p["edge"], sides="SNU" if far else "SNEWU", per={"U": p["top"]})
        for x in (cx - 0.68, cx + 0.68):
            if far:
                yd.quad(t, p["steel"], [(x - 0.02, 0, cz), (x + 0.02, 0, cz), (x + 0.02, 0.68, cz), (x - 0.02, 0.68, cz)], both=True)
                continue
            for z in (cz - 0.28, cz + 0.28):
                yd.beam(t, p["steel"], (x, 0.0, z), (x, 0.68, z), 0.042)
    for x, y, z, w, h, d, name, top in ((-1.58, 0.89, -0.38, 0.48, 0.32, 0.38, "card", "boxtop"), (-1.08, 0.86, -0.42, 0.40, 0.26, 0.34, "card2", "card2"),
                                        (0.84, 0.90, -0.24, 0.52, 0.34, 0.42, "card", "card"), (-1.78, 0.18, 0.38, 0.48, 0.36, 0.42, "card2", "boxtop")):
        t.box((x, y, z), (w, h, d), p[name], sides="SEU" if far else "SNEWU", per={"U": p[top]})
    if not far:
        lamp(t, p)
    rx, rz = 1.20, -1.22
    for x in (rx - 0.62, rx + 0.62):
        post(t, p["steel"], (x, 0.0, rz), (x, 1.52, rz), 0.045, far)
    if not far:
        t.box((rx, 0.03, rz), (1.30, 0.06, 0.24), p["steel"], sides="SNEWU")
    post(t, p["steel"], (rx - 0.65, 1.52, rz), (rx + 0.65, 1.52, rz), 0.045, far)
    for dx, name, y0, turn in ((-0.36, "red", 0.88, 0.05), (0.0, "blue", 0.92, -0.04), (0.36, "gold", 0.86, 0.06)):
        x = rx + dx
        yd.quad(t, p[name], [(x - 0.15, y0, rz - turn), (x + 0.15, y0, rz + turn), (x + 0.17, 1.5, rz + turn), (x - 0.17, 1.5, rz - turn)], both=True)
    bz = 0.76
    for x in (-0.58, 0.36):
        wheel(t, p, x, bz, 6 if far else 8)
    for a, b in (((-0.58, 0.29), (-0.18, 0.74)), ((-0.18, 0.74), (0.24, 0.76)), ((0.36, 0.29), (0.20, 0.88))) + (
            () if far else (((-0.58, 0.29), (-0.02, 0.3)), ((-0.02, 0.3), (0.24, 0.76)), ((-0.02, 0.3), (-0.2, 0.78)))):
        post(t, p["frame"], (a[0], a[1], bz), (b[0], b[1], bz), 0.035, far)
    if not far:
        yd.beam(t, p["steel"], (0.20, 0.88, bz - 0.22), (0.20, 0.88, bz + 0.22), 0.04)
        t.box((-0.20, 0.79, bz), (0.20, 0.05, 0.11), p["saddle"], sides="SNEWU")
    sx, sz = 1.62, 1.02
    post(t, p["stake"], (sx, 0.0, sz), (sx, 0.9, sz), 0.048, far)
    q = [(sx - 0.34, 0.55, sz + 0.05), (sx + 0.34, 0.53, sz + 0.05), (sx + 0.35, 1.01, sz + 0.05), (sx - 0.33, 1.03, sz + 0.05)]
    yd.quad(t, p["sign"], q)
    yd.quad(t, p["cardback"], [q[1], q[0], q[3], q[2]])


ot.build(__file__, "kit_yard_sale", {"": dict(seed=659)}, paint, model,
         "A yard sale: two folding tables of things, moving boxes, a lamp, a rack of coats, a bicycle and a hand-lettered "
         "cardboard sign (+Z to road).", solid_shape=False)
