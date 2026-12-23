"""Market Road's pavements, painted: poured walks with a worn kerb, and old brick round the point building.

Run with:  python3 art/build.py oxgate_main_market_painted
Today's shape (art/oxgate_main_rails.py, market()): no road and no body. People use it: chalk hopscotch, gum,
a patched trench where the water main was mended, bricks reset a shade too new, leaves in the joints.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from make_oxgate_main import MARKET

LONG, WIDTH, ROW = 12.0, 1.7, 4.0
# (offset from the road's middle, the z of each joint): as today's
WALKS = ((5.5, (34, 26, 18, 10, 5)), (5.5, (-5, -14, -23, -32, -41)), (-5.5, (30, 20, 10, 0, -10, -20, -30, -34)))


def walk(s, name, lively):
    """Poured concrete, the kerb along the foot of the picture."""
    r = ot.strip(s, name, LONG, WIDTH)
    r.fill("#908e87")
    r.mottle(2.5, 0.9, 0.13)
    for k in range(8):
        x = 1.5 * k
        if (k + lively * 3) % 7 == 2:                                             # a slab poured again, paler
            r.fill("#a5a39a", r.box(x, 0.24, x + 1.5, WIDTH), 0.7)
        r.shade(r.box(x, 0.2, x + 0.04, WIDTH), "#3c3830", 0.6)
        r.light(r.box(x + 0.04, 0.2, x + 0.07, WIDTH), alpha=0.25)
    r.fill("#a8a69c", r.box(0, 0, LONG, 0.2), 0.8)                                # the kerb
    r.shade(r.box(0, 0.2, LONG, 0.235), "#3c3830", 0.6)
    r.shade(r.box(0, 0, LONG, 0.2) * r.noise(0.5, 0.2), "#4a4438", 0.35)
    if lively:
        for k, (x, y) in enumerate(((2.0, 0.85), (2.4, 0.85), (2.8, 0.65), (2.8, 1.05), (3.2, 0.85), (3.6, 0.65), (3.6, 1.05), (4.0, 0.85))):
            col = ("#e8e4d0", "#d8b8b0", "#b8ccd8")[k % 3]                      # hopscotch
            r.fill(col, r.box(x, y - 0.2, x + 0.4, y + 0.2) - r.box(x + 0.05, y - 0.15, x + 0.35, y + 0.15), 0.6)
        r.fill("#5a5650", r.oval(9.0, 1.1, 0.34, 0.34))
        r.fill("#77726a", r.oval(9.0, 1.1, 0.27, 0.27))
        for k in range(-2, 3):
            r.shade(r.box(8.78, 1.08 + 0.09 * k, 9.22, 1.11 + 0.09 * k), "#2a2620", 0.6)
        r.drip(9.0, 0.8, 0.6, 0.3, "#8a5a38", 0.35)
    else:
        r.fill("#6e6c68", r.poly([(6.2, 0.24), (7.1, 0.24), (7.35, WIDTH), (6.4, WIDTH)]), 0.75)   # the water main's trench
        x, y = 10.4, 1.7
        for _ in range(7):                                                        # a crack
            nx, ny = x + float(r.rng.uniform(-0.25, 0.3)), y - float(r.rng.uniform(0.12, 0.28))
            r.shade(r.line(x, y, nx, ny, 0.028), "#2a2620", 0.7)
            x, y = nx, ny
    for _ in range(45):                                                          # gum
        r.shade(r.oval(float(r.rng.uniform(0.2, 11.8)), float(r.rng.uniform(0.3, 1.6)), 0.035, 0.03), "#46423a", 0.65)
    for _ in range(9):                                                           # weeds in the joints
        x, y = 1.5 * int(r.rng.integers(8)) + 0.02, float(r.rng.uniform(0.3, 1.6))
        r.fill("#5d6a34", r.oval(x, y, 0.06, 0.13, 0.5), 0.85)
    r.mottle(0.05, 0.05, 0.05, octaves=1)
    return r


def bricks(s):
    """Running bond, 8 m by 4 m before it comes round again."""
    r = ot.strip(s, "brick", 8.0, ROW)
    r.fill("#5f554c")
    tones = ("#7d6a5c", "#86705f", "#76655a", "#6c5a50", "#8a6a54", "#7a6a62")
    bw, bh = 0.25, 0.125
    for j in range(int(ROW / bh)):
        for i in range(-1, int(8.0 / bw)):
            x, y = i * bw + (j % 2) * bw / 2, j * bh
            col = tones[((i % 32) * 7 + j * 13 + (i % 32) * j) % 6]
            m = r.box(x + 0.012, y + 0.012, x + bw, y + bh)
            if i < 0:                                                             # the last brick comes round to the start
                col = tones[(31 * 7 + j * 13 + 31 * j) % 6]
                m = r.box(x + 0.012, y + 0.012, x + bw, y + bh) + r.box(x + 8.012, y + 0.012, x + 8.0 + bw, y + bh)
            r.fill(col, m)
    r.fill("#9a7058", r.box(2.0, 1.0, 3.125, 1.5), 0.28)                            # reset a shade too new
    r.mottle(2.0, 1.3, 0.2)
    for x, y, a in ((5.6, 2.9, 0.35), (1.2, 3.2, 0.25), (6.8, 0.8, 0.2)):
        r.shade(r.oval(x, y, 0.55, 0.4, 0.8) * r.noise(0.2, 0.2), "#2a2016", a * 1.1)
    for _ in range(70):                                                           # leaves and grit
        x, y = float(r.rng.uniform(0.2, 7.8)), float(r.rng.uniform(0.1, ROW - 0.1))
        r.fill(("#a8792c", "#8a5526", "#6a6a34")[int(r.rng.integers(3))], r.oval(x, y, 0.06, 0.04), 0.8)
    r.mottle(0.06, 0.06, 0.06, octaves=1)
    return r


def paint(s, st):
    return {"a": walk(s, "walk a", 0), "b": walk(s, "walk b", 1), "brick": bricks(s),
            "edge": ot.flat(s, "kerb face", "#77756d", 0.2)}


def model(t, p, st, far):
    # the walks: each length a flat top and the faces that show
    for n, (off, zs) in enumerate(WALKS):
        line = [(MARKET(z) + off * .768, z + off * .64) for z in zs]
        u = 3.7 * n
        for k, ((ax, az), (bx, bz)) in enumerate(zip(line, line[1:])):
            d = math.hypot(bx - ax, bz - az)
            nx, nz = -(bz - az) / d * .85, (bx - ax) / d * .85
            am, ap, bm, bp = (ax - nx, az - nz), (ax + nx, az + nz), (bx - nx, bz - nz), (bx + nx, bz + nz)
            r = p["b" if (k + n) % 3 == 1 else "a"]
            near, away = (0, WIDTH) if off > 0 else (WIDTH, 0)                    # the kerb on the road's side
            pt = lambda q, y: (q[0], y, q[1])
            sh.shape(t, r, [pt(am, .05), pt(ap, .05), pt(bp, .05), pt(bm, .05)],
                     [(u, near), (u, away), (u + d, away), (u + d, near)], 1.22)
            u += d
            if far:
                continue
            faces = [(ap, am)] if k == 0 else []
            faces += [(am, bm), (bp, ap)] + ([(bm, bp)] if k == len(line) - 2 else [])
            e = p["edge"]
            for a, b in faces:
                sh.shape(t, e, [pt(a, -.05), pt(b, -.05), pt(b, .05), pt(a, .05)], [(0, 0), (e.mw, 0), (e.mw, e.mh), (0, e.mh)], 1.0)
    # the brick round the point building, in rows to the road's slant
    edge = lambda z, side: MARKET(z) + side * 4.7 / .768
    r = p["brick"]
    for z0, z1, left, right in ((-9, 29, lambda z: -39.0, lambda z: edge(z, -1)), (14, 39, lambda z: edge(z, 1), lambda z: -4.0)):
        z = z0
        while z < z1 - 1e-6:
            b = min(z1, z + ROW)
            pts = [(left(b), .04, b), (right(b), .04, b), (right(z), .04, z), (left(z), .04, z)]
            sh.shape(t, r, pts, [(q[0] + 40.0, (b - q[2])) for q in pts], 1.22)
            z = b
        if far:
            continue
        ring = [(left(z1), z1), (right(z1), z1), (right(z0), z0), (left(z0), z0)]
        e = p["edge"]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            sh.shape(t, e, [(a[0], -.05, a[1]), (b[0], -.05, b[1]), (b[0], .04, b[1]), (a[0], .04, a[1])],
                     [(0, 0), (e.mw, 0), (e.mw, e.mh), (0, e.mh)], 1.0)


ot.build(__file__, "oxgate_main_rails", {"": {"seed": 1868}}, paint, model,
         "Market Road's pavements, painted: poured walks with kerbs, chalk and gum, and old brick round the point building. "
         "No road (the map's own), no body, as today's.", solid_shape=False)
