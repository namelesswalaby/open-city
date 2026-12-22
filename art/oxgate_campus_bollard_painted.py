"""The campus fire lane bollard, painted: one green steel post that folds down on a hinge and is padlocked standing.

Run with:  python3 art/build.py oxgate_campus_bollard_painted
A six-sided post (1.0 x 0.11 m) on a bolted foot plate, the hasp and brass padlock a fire crew must undo. The reflective
band and the wear are paint. New: no plain model. The solid shape is the post itself.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

R = 0.063                                                        # corner radius: 0.11 across the flats
sys.modules["its own post"] = sh.own_solid("oxgate_campus_bollard_painted", [(-0.055, 0.055, 0.0, 1.0, -0.055, 0.055)])


def paint(s, st):
    p = {}
    p["post"] = r = ot.block(s, "post", 0.38, 1.0, 256)
    r.fill("#35563f")
    r.mottle(0.1, 0.3, 0.18)
    r.fill("#d9ddd0", r.box(0, 0.8, 0.38, 0.9, 0.004))           # the reflective band, a yellowed silver
    r.light(r.box(0, 0.855, 0.38, 0.875, 0.003), "#ffffff", 0.55)
    r.shade(r.box(0, 0.79, 0.38, 0.8, 0.003), "#0c160e", 0.6)
    r.shade(r.box(0, 0.9, 0.38, 0.91, 0.003), "#0c160e", 0.45)
    for k in range(7):                                           # bumper scrapes and chips
        x, y = float(r.rng.uniform(0.02, 0.36)), float(r.rng.uniform(0.3, 0.62))
        r.fill("#a9aea4", r.oval(x, y, 0.022, 0.006, 0.7), 0.7)
        r.fill("#8a4a20", r.oval(x + 0.012, y - 0.008, 0.012, 0.005, 0.7), 0.7)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.2), "#4a2e16", 0.65)
    r.light(yd.op.ramp(r.Y, 0.93, 1.0), "#fff1d0", 0.18)
    r.mottle(0.02, 0.025, 0.06)
    p["cap"] = r = yd.plain(s, "cap", "#41664c", 0.12, (0.13, 0.13), 40)
    r.fill("#a9aea4", r.oval(0.06, 0.075, 0.03, 0.02, 0.8), 0.6)
    p["foot"] = r = yd.plain(s, "foot", "#5c625e", 0.22, (0.24, 0.24), 56)
    for x in (0.035, 0.205):
        for y in (0.035, 0.205):
            r.fill("#8a5a30", r.oval(x, y, 0.028, 0.028, 0.7), 0.7)
            r.fill("#262a2c", r.oval(x, y, 0.013, 0.013))
    r.shade(r.oval(0.12, 0.12, 0.085, 0.085, 0.6), "#10140f", 0.55)
    p["hasp"] = r = yd.plain(s, "hasp", "#4a524c", 0.2, (0.09, 0.09), 32)
    p["lock"] = r = ot.block(s, "lock", 0.07, 0.09, 600)
    r.fill("#c29a42")
    r.mottle(0.03, 0.03, 0.2)
    r.fill("#b9bfc2", r.box(0.012, 0.06, 0.058, 0.09))           # the shackle
    r.shade(r.box(0.026, 0.06, 0.044, 0.078), "#14100a", 0.9)
    r.light(r.box(0.008, 0.008, 0.02, 0.055, 0.003), alpha=0.45)
    r.fill("#2a2014", r.oval(0.035, 0.026, 0.007, 0.011))
    return p


def model(t, p, st, far):
    n = 4 if far else 6
    rad = R if not far else 0.055 * math.sqrt(2)
    turn = math.pi / 4 if far else 0.0
    post = p["post"]
    ring = [(rad * math.sin(turn + math.tau * i / n), rad * math.cos(turn + math.tau * i / n)) for i in range(n)]
    for i in range(n):
        (ax, az), (bx, bz) = ring[i], ring[(i + 1) % n]
        a, b = post.mw * i / n, post.mw * (i + 1) / n
        sh.shape(t, post, [(ax, 0.0, az), (bx, 0.0, bz), (bx, 1.0, bz), (ax, 1.0, az)],
                 [(a, 0.0), (b, 0.0), (b, 1.0), (a, 1.0)])
    yd.disc(t, p["cap"], 0.0, 0.0, rad, 1.0, n, turn)
    if far:
        return
    yd.ground(t, p["foot"], -0.12, 0.12, -0.12, 0.12, 0.022)     # the bolted plate
    t.box((0, 0.011, 0), (0.24, 0.022, 0.24), p["hasp"], sides="SNEW")
    t.box((0, 0.13, 0.075), (0.05, 0.03, 0.05), p["hasp"], sides="SEWUD")        # the hasp's two ears, shut together
    t.box((0, 0.082, 0.098), (0.07, 0.09, 0.028), p["lock"], sides="SEW")        # the padlock hanging from them
    t.box((0, 0.082, 0.098), (0.07, 0.09, 0.028), p["hasp"], sides="N")


ot.build(__file__, "its own post", {"": dict(seed=904)}, paint, model,
         "The campus fire lane bollard: a padlocked green steel post with a reflective band (0.24 x 1.0 x 0.24 m).")
