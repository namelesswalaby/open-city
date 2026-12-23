"""The roadside ditch and the culvert under a field drive, painted: grass banks, silt, cattails and the pipe's mouth.

Today's size (art/kit_ditch_culvert.py): invert at 0, lips at 0.68, the drive at 0.74. A can and a hubcap have washed
down to the pipe. No solid shape.

Run with:  python3 art/build.py kit_ditch_culvert_painted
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
    for name, colour, blade in (("upper", "#5a7a44", "#8fae5c"), ("damp", "#40592f", "#6f8c42")):
        p[name] = r = ot.block(s, name + " bank", 9.4, 0.72, 55, wide=520)
        r.fill(colour)
        r.mottle(0.9, 0.3, 0.2)
        for k in range(520):
            x, y = float(r.rng.uniform(0, 9.35)), float(r.rng.uniform(0, 0.62))
            r.fill((blade, "#2c3c1e", "#a89a5c")[0 if k % 5 < 3 else (1 if k % 5 == 3 else 2)],
                   r.line(x, y, x + float(r.rng.uniform(-0.03, 0.03)), y + float(r.rng.uniform(0.04, 0.11)), 0.025), 0.85)
    p["silt"] = r = ot.block(s, "silt", 9.4, 0.68, 55, wide=520)
    r.fill("#46432f")
    r.mottle(0.8, 0.3, 0.22)
    r.light(r.line(0.2, 0.3, 4.0, 0.36, 0.06, 0.03), "#9ab0b8", 0.45)               # a thread of water
    r.light(r.line(4.6, 0.4, 9.2, 0.33, 0.09, 0.03), "#9ab0b8", 0.45)
    for k in range(90):
        x, y = float(r.rng.uniform(0, 9.4)), float(r.rng.uniform(0.02, 0.66))
        r.fill(("#8a8270", "#2a261c", "#b0a488")[k % 3], r.oval(x, y, 0.035, 0.022), 0.8)
    r.fill("#c8ccd0", r.oval(7.6, 0.18, 0.1, 0.1))                                 # the hubcap
    r.fill("#7a828a", r.oval(7.6, 0.18, 0.045, 0.045))
    r.fill("#b8402c", r.box(2.3, 0.46, 2.45, 0.53))                                # the can
    p["cut"] = r = ot.block(s, "earth face", 3.1, 0.68, 100, wide=310)
    r.fill("#6a5a44")
    r.mottle(0.5, 0.2, 0.22)
    for k in range(80):
        x, y = float(r.rng.uniform(0, 3.1)), float(r.rng.uniform(0, 0.6))
        r.fill(("#9a8a6c", "#42372a")[k % 2], r.oval(x, y, 0.03, 0.022), 0.85)
    r.fill("#57743e", r.box(0, 0.6, 3.1, 0.68))
    p["gravel"] = r = ot.block(s, "gravel drive", 2.6, 3.16, 70)
    r.fill("#9c9689")
    r.mottle(0.6, 0.6, 0.15)
    for k in range(420):
        x, y = float(r.rng.uniform(0, 2.6)), float(r.rng.uniform(0, 3.16))
        r.fill(("#cbc5b4", "#6e685c", "#857d6c")[k % 3], r.oval(x, y, 0.024, 0.018), 0.85)
    for x in (0.65, 1.95):
        r.shade(r.box(x - 0.2, 0, x + 0.2, 3.16, 0.15), "#5a4a34", 0.4)              # ruts
    p["pipe"] = r = ot.block(s, "corrugated pipe", 1.8, 0.44, 100)
    r.fill("#8a9298")
    for x in (0.02, 0.1, 0.18, 0.26, 0.34):
        r.shade(r.box(0, x, 1.8, x + 0.035), "#2c3236", 0.6)
        r.light(r.box(0, x + 0.04, 1.8, x + 0.06), alpha=0.4)
    r.mottle(0.3, 0.2, 0.2)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.44), "#5a3a1c", 0.25)
    p["bore"] = r = ot.block(s, "pipe mouth", 0.6, 0.6, 130)
    r.fill("#8a9298")
    r.fill("#14171a", r.oval(0.3, 0.3, 0.235, 0.235))
    r.fill("#3a2e1e", r.oval(0.3, 0.12, 0.16, 0.06))
    p["reed"] = yd.plain(s, "reed", "#5c7c3c", 0.3, metres=(0.04, 1.0))
    p["head"] = yd.plain(s, "cattail head", "#63402a", 0.35, metres=(0.06, 0.22))
    return p


def model(t, p, st, far):
    x0, x1 = -6.0, 3.4
    prof = ((-1.55, 0.68, "upper"), (-0.91, 0.365, "damp"), (-0.33, 0.06, "silt"), (0.33, 0.06, "damp"), (0.91, 0.365, "upper"), (1.55, 0.68, None))
    for (za, ya, name), (zb, yb, _) in zip(prof, prof[1:]):
        r = p[name]
        pts = [(x0, yb, zb), (x1, yb, zb), (x1, ya, za), (x0, ya, za)]
        at = yd.size(r)
        if za < -0.3 and yb < ya:                                                  # the far bank: grass stands up it
            at = [at[3], at[2], at[1], at[0]]
        yd.quad(t, r, pts, at)
        if name != "silt":                                             # its back, or the lip is see-through
            yd.quad(t, p["cut"], [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)])
    for x, way in ((x0, "west"), (3.4, "east")):                                   # the cut ends of the banks
        for sz in (-1, 1):
            if way == "east":
                continue
            q = [(x, 0.0, sz * 0.33), (x, 0.0, sz * 1.55), (x, 0.68, sz * 1.55), (x, 0.06, sz * 0.33)]
            if sz > 0:
                q = [q[1], q[0], q[3], q[2]]
            yd.quad(t, p["cut"], q, [(0, 0), (1.22, 0), (1.22, 0.68), (0, 0.06)])
    for z in (-0.96, 0.96):
        t.box((4.7, 0.33, z), (2.6, 0.66, 1.2), p["cut"], sides="SNEW")
    t.box((4.7, 0.6, 0.0), (2.6, 0.12, 0.8), p["cut"], sides="EW")
    t.box((4.7, 0.70, 0.0), (2.6, 0.08, 3.16), p["gravel"], sides="SNEWU", per={"S": p["cut"], "N": p["cut"], "E": p["cut"], "W": p["cut"]})
    cy, rad, n = 0.31, 0.29, 6 if far else 8
    ring = [(cy + rad * math.cos(math.tau * i / n), rad * math.sin(math.tau * i / n)) for i in range(n)]
    pipe = p["pipe"]
    for i in range(n):
        (ya, za), (yb, zb) = ring[i], ring[(i + 1) % n]
        u, v = pipe.mw * i / n, pipe.mw * (i + 1) / n
        yd.quad(t, pipe, [(3.02, ya, za), (3.4, ya, za), (3.4, yb, zb), (3.02, yb, zb)], [(u, 0), (u, pipe.mh), (v, pipe.mh), (v, 0)], both=True)
    pts = [(3.04, y, z) for y, z in ring]
    for i in range(1, n - 1, 2):
        q = [pts[0], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]]
        yd.quad(t, p["bore"], q, [(0.3 + z, 0.3 + y - cy) for _, y, z in q], both=True)
    for cx, cz, y0, h in ((-4.10, 0.42, 0.10, 0.96), (-3.82, 0.56, 0.16, 0.84), (-0.85, -0.46, 0.12, 1.02),
                          (-0.58, -0.38, 0.08, 0.86), (1.65, 0.48, 0.13, 0.92)):
        if far:
            yd.quad(t, p["head"], [(cx - 0.03, y0, cz), (cx + 0.03, y0, cz), (cx + 0.03, y0 + h, cz), (cx - 0.03, y0 + h, cz)], both=True)
            continue
        yd.quad(t, p["reed"], [(cx - 0.02, y0, cz), (cx + 0.02, y0, cz), (cx + 0.02, y0 + h, cz), (cx - 0.02, y0 + h, cz)], both=True)
        yd.quad(t, p["reed"], [(cx, y0, cz + 0.02), (cx, y0, cz - 0.02), (cx + 0.12, y0 + h * 0.8, cz - 0.02), (cx + 0.12, y0 + h * 0.8, cz + 0.02)], both=True)
        yd.beam(t, p["head"], (cx, y0 + h - 0.29, cz), (cx, y0 + h - 0.07, cz), 0.056)


ot.build(__file__, "kit_ditch_culvert", {"": dict(seed=653)}, paint, model,
         "Twelve metres of roadside ditch: grass banks, silt and cattails, a gravel field drive over a corrugated culvert "
         "(invert at y 0, lips at 0.68; +Z to road).", solid_shape=False)
