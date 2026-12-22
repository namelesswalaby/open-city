"""The sign at the edge of Oxgate, painted: the welcome board, four club plaques and the school's champions board.

Today's size and solid (art/kit_town_limit_sign.py). The clubs are made up; their plaques hang a little unloved, and the
school board has had a new year painted under the old ones.

Run with:  python3 art/build.py kit_town_limit_sign_painted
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
    p["welcome"] = r = ot.block(s, "welcome board", 2.44, 1.08, 200, wide=488)
    r.fill("#ebe8de")
    r.fill("#296342", r.box(0.07, 0.07, 2.37, 1.01))
    r.mottle(0.8, 0.5, 0.13)
    r.light(r.box(0.11, 0.11, 2.33, 0.125), alpha=0.7)
    r.light(r.box(0.11, 0.955, 2.33, 0.97), alpha=0.7)
    r.letters("WELCOME TO", 1.22, 0.76, 0.13, "#f2ecd8", thick=0.2, thin=0.12, serif=False)
    r.letters("OXGATE", 1.22, 0.38, 0.31, "#fff6de", thick=0.22, thin=0.12, gap=0.16, shade="#10301e")
    r.letters("POP. 4180", 1.22, 0.17, 0.12, "#e8d9a0", thick=0.2, thin=0.13, serif=False)
    for x, y in ((0.16, 0.2), (2.28, 0.86)):
        r.drip(x, y, 0.3, 0.05, "#5a3a1c", 0.6)
    r.shade(r.oval(1.93, 0.33, 0.028, 0.028), "#14100c", 0.9)                      # somebody's target practice
    p["back"] = r = yd.plain(s, "board back", "#9aa0a2", 0.25, metres=(2.44, 1.08))
    for x in (0.2, 2.2):
        r.fill("#5a6066", r.box(x, 0, x + 0.04, 1.08))
    p["steel"] = r = yd.plain(s, "post", "#484e54", 0.3)
    r.drip(0.5, 0.9, 0.7, 0.15, "#6a3a18", 0.6)
    p["concrete"] = yd.plain(s, "footing", "#9c988e", 0.3, metres=(0.2, 0.2))
    for k, colour in enumerate(("#2b466b", "#7d302c", "#c49432", "#2d6b66")):
        p["club%d" % k] = r = ot.block(s, "club plaque %d" % k, 0.46, 0.46, 200)
        r.fill(colour)
        r.fill("#e8e2cc", r.oval(0.23, 0.23, 0.195, 0.195))
        r.fill(colour, r.oval(0.23, 0.23, 0.17, 0.17))
        ink = "#f4ecd2"
        if k == 0:                                                                # a sheaf
            for dx in (-0.07, -0.035, 0, 0.035, 0.07):
                r.fill(ink, r.line(0.23 - dx * 0.4, 0.11, 0.23 + dx, 0.33, 0.018))
            r.fill(ink, r.box(0.19, 0.17, 0.27, 0.2))
        elif k == 1:                                                              # a star
            tips = [(0.23 + (0.12 if i % 2 == 0 else 0.05) * math.sin(i * math.pi / 5),
                     0.23 + (0.12 if i % 2 == 0 else 0.05) * math.cos(i * math.pi / 5)) for i in range(10)]
            r.fill(ink, r.poly(tips))
        elif k == 2:                                                              # an open book
            r.fill(ink, r.poly([(0.11, 0.17), (0.22, 0.14), (0.22, 0.29), (0.11, 0.32)]))
            r.fill(ink, r.poly([(0.24, 0.14), (0.35, 0.17), (0.35, 0.32), (0.24, 0.29)]))
        else:                                                                     # a lamp's flame over a bar
            r.fill(ink, r.oval(0.23, 0.26, 0.04, 0.07))
            r.fill(ink, r.box(0.13, 0.13, 0.33, 0.17))
        r.mottle(0.2, 0.2, 0.16)
        r.drip(0.23, 0.06, 0.06, 0.03, "#5a3a1c", 0.6)
    p["champ"] = r = ot.block(s, "champions board", 2.06, 0.36, 230, wide=474)
    r.fill("#234a34")
    r.fill("#efeae0", r.box(0.05, 0.045, 2.01, 0.315))
    r.letters("STATE CHAMPIONS", 1.03, 0.19, 0.095, "#234a34", thick=0.22, thin=0.14, serif=False)
    r.letters("VOLLEYBALL 2027 - 2029", 1.03, 0.07, 0.075, "#7d302c", thick=0.2, thin=0.14, serif=False)
    r.mottle(0.5, 0.2, 0.1)
    return p


def plate(t, front, back, x, y, w, h, z0, z1, edge):
    t.box((x, y, (z0 + z1) / 2), (w, h, z1 - z0), edge, sides="SNEWU", per={"S": front, "N": back})


def model(t, p, st, far):
    for x in (-1.0, 1.0):
        yd.beam(t, p["steel"], (x, 0.0, 0.0), (x, 3.1, 0.0), 0.1, ends=True)
        if not far:
            t.box((x, 0.06, 0.0), (0.2, 0.12, 0.2), p["concrete"], sides="SNEWU")
    plate(t, p["welcome"], p["back"], 0.0, 2.505, 2.44, 1.08, 0.05, 0.11, p["back"])
    plate(t, p["champ"], p["back"], 0.0, 1.02, 2.06, 0.36, 0.05, 0.11, p["steel"])
    if not far:
        yd.quad(t, p["steel"], [(-1.14, 1.53, 0.075), (1.14, 1.53, 0.075), (1.14, 1.59, 0.075), (-1.14, 1.59, 0.075)], both=True)
    for k, x in enumerate((-0.84, -0.28, 0.28, 0.84)):
        r = p["club%d" % k]
        n = 4 if far else 8
        pts = [(x + 0.23 * math.sin(math.tau * (i + 0.5) / n), 1.56 + 0.23 * math.cos(math.tau * (i + 0.5) / n), 0.11) for i in range(n)][::-1]
        for i in range(1, n - 1, 2):
            q = [pts[0], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]]
            yd.quad(t, r, q, [(a - x + 0.23, b - 1.56 + 0.23) for a, b, _ in q])
        if not far:
            back = [(a, b, 0.1) for a, b, _ in pts][::-1]
            for i in (1, 3, 5):
                yd.quad(t, p["steel"], [back[0], back[i], back[i + 1], back[min(i + 2, 7)]])


ot.build(__file__, "kit_town_limit_sign", {"": dict(seed=647)}, paint, model,
         "The town-limit sign: two steel posts, a welcome board lettered for Oxgate, four made-up club plaques and the "
         "school's champions board (collision on the posts only, +Z to road).")
