"""Four round bales where the baler dropped them, painted: eight sides each, straw, net wrap and the rolled ends.

Today's size and places (art/kit_hay_bales.py). No solid shape.

Run with:  python3 art/build.py kit_hay_bales_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd
import math

BALES = ((-2.85, -1.65, 18.0, "a"), (0.45, -2.10, -42.0, "b"), (-1.10, 1.75, 67.0, "b"), (2.70, 1.15, 12.0, "a"))


def paint(s, st):
    p = {}
    for name, colour in (("a", "#bc9c56"), ("b", "#cbae68")):
        p[name] = r = ot.block(s, "bale " + name, 4.71, 1.2, 60, wide=280)
        r.fill(colour)
        r.mottle(0.7, 0.4, 0.18)
        for k in range(330):
            x, y = float(r.rng.uniform(0, 4.6)), float(r.rng.uniform(0.02, 1.18))
            r.fill(("#e6cd88", "#8a6e34", "#a88c48", "#d8ba6c")[k % 4], r.line(x, y, x + float(r.rng.uniform(0.06, 0.2)), y + float(r.rng.uniform(-0.02, 0.02)), 0.016), 0.8)
        for y in (0.22, 0.6, 0.98):
            r.shade(r.box(0, y, 4.71, y + 0.018), "#5a4420", 0.55)
        r.light(r.box(0, 0.0, 4.71, 1.2), alpha=0.04)
    p["end"] = r = ot.block(s, "bale end", 1.5, 1.5, 120)
    r.fill("#a8874a")
    r.mottle(0.4, 0.4, 0.2)
    pts = [(0.75 + (0.035 + i * 0.0049) * math.cos(i * 0.32), 0.75 + (0.035 + i * 0.0049) * math.sin(i * 0.32)) for i in range(140)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):                                   # the roll
        r.shade(r.line(ax, ay, bx, by, 0.03), "#4a3416", 0.6)
    for k in range(260):
        x, y = float(r.rng.uniform(0.05, 1.45)), float(r.rng.uniform(0.05, 1.45))
        r.fill(("#e2c880", "#7a5e2c", "#c4a35a")[k % 3], r.oval(x, y, 0.018, 0.012), 0.8)
    return p


def model(t, p, st, far):
    n = 6 if far else 8
    rad, half, cy = 0.75, 0.6, 0.71
    for gx, gz, yaw, name in BALES:
        ax, az = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        px, pz = -az, ax

        def ring(s):
            out = []
            for i in range(n):
                a = math.tau * (i + 0.5) / n - math.pi / 2
                c, sn = math.cos(a), math.sin(a)
                out.append((gx + s * ax * half + px * c * rad, max(0.0, cy + sn * rad), gz + s * az * half + pz * c * rad))
            return out
        a, b = ring(-1), ring(1)
        side = p[name]
        for i in range(n):
            j = (i + 1) % n
            u, v = side.mw * i / n, side.mw * (i + 1) / n
            yd.quad(t, side, [a[i], a[j], b[j], b[i]], [(u, 0), (v, 0), (v, side.mh), (u, side.mh)])
        end = p["end"]
        for pts, turn in ((a[::-1], False), (b, True)):
            for i in range(1, n - 1, 2):
                q = [pts[0], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]]
                at = []
                for x, y, z in q:
                    h = ((x - gx) * px + (z - gz) * pz) * (-1 if turn else 1)
                    at.append((0.75 + h, 0.75 + y - cy))
                yd.quad(t, end, q, at)


ot.build(__file__, "kit_hay_bales", {"": dict(seed=643)}, paint, model,
         "Four round hay bales, 1.5 m across, dropped where the baler left them (about 7.2 x 5.4 m).", solid_shape=False)
