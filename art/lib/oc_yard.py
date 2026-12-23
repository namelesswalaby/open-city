"""Small things that stand many times over town (yards, pens, racks, gates), painted: thin rails, two-sided cloth and
panels, ground patches and the pictures they share, on top of art/lib/oc_trade.py and art/lib/oc_shape.py.
"""
import math
import os

import numpy as np

import oc_painter as op
import oc_shape as sh
import oc_trade as ot


def size(r, a0=0.0, b0=0.0, a1=None, b1=None):
    a1, b1 = r.mw if a1 is None else a1, r.mh if b1 is None else b1
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def quad(t, r, pts, at=None, both=False):
    """pts: bottom left, bottom right, top right, top left; the whole piece over them unless at says where."""
    at = at or size(r)
    sh.shape(t, r, pts, at)
    if both:
        sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]], at)


def beam(t, r, p, q, w, deep=None, ends=False):
    """A square rail or post from p to q, any way it runs: four faces."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    d /= np.linalg.norm(d)
    u = np.cross((0, 1, 0) if abs(d[1]) < 0.9 else (0, 0, 1), d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    u, v = u * w / 2, v * (deep or w) / 2
    c = (-u - v, u - v, u + v, -u + v)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        sh.shape(t, r, [tuple(p + a), tuple(p + b), tuple(q + b), tuple(q + a)], size(r))
    if ends:
        sh.shape(t, r, [tuple(q + k) for k in c], size(r))


def ground(t, r, x0, x1, z0, z1, y=0.02):
    """A patch lying on the game's own ground."""
    quad(t, r, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)])


def ring(t, r, cx, cz, rad, y0, y1, sides, turn=0.0):
    """A thin band round a middle, seen from both sides (a net's rope, a hoop)."""
    for i in range(sides):
        a, b = turn + math.tau * i / sides, turn + math.tau * (i + 1) / sides
        pa, pb = (cx + rad * math.sin(a), cz + rad * math.cos(a)), (cx + rad * math.sin(b), cz + rad * math.cos(b))
        quad(t, r, [(pa[0], y0, pa[1]), (pb[0], y0, pb[1]), (pb[0], y1, pb[1]), (pa[0], y1, pa[1])], both=True)


def disc(t, r, cx, cz, rad, y, sides, turn=0.0):
    """A flat round top seen from above, as few faces as can be (sides even: sides - 2 triangles), the piece laid over it."""
    pts = [(cx + rad * math.sin(turn + math.tau * i / sides), y, cz + rad * math.cos(turn + math.tau * i / sides)) for i in range(sides)]
    for i in range(1, sides - 1, 2):
        c = [pts[0], pts[i], pts[i + 1], pts[min(i + 2, sides - 1)]]
        quad(t, r, c, [(r.mw * (0.5 + (q[0] - cx) / rad / 2), r.mh * (0.5 - (q[2] - cz) / rad / 2)) for q in c])


def heap(t, r, base, top, lid=True):
    """A lumpy mound (a tarp over junk, a pile of dirt): base and top are rings of (x, y, z), as many in one as the other,
    going round from the south west eastwards. The piece is wrapped round the sides and laid over the top (4 or 6 points)."""
    n = len(base)
    for i in range(n):
        j = (i + 1) % n
        a, b = r.mw * i / n, r.mw * (i + 1) / n
        quad(t, r, [base[i], base[j], top[j], top[i]], [(a, 0), (b, 0), (b, r.mh * 0.8), (a, r.mh * 0.8)])
    if lid:
        xs, zs = [q[0] for q in top], [q[2] for q in top]
        at = lambda q: (r.mw * (q[0] - min(xs)) / (max(xs) - min(xs)), r.mh * (0.35 + 0.65 * (max(zs) - q[2]) / (max(zs) - min(zs))))
        for i in range(1, n - 1, 2):
            c = [top[0], top[i], top[i + 1], top[min(i + 2, n - 1)]]
            quad(t, r, c, [at(q) for q in c])


def no_far(file, tails=("",)):
    """A small piece has no far copy: take away the one oc_trade.build has just written."""
    here = os.path.dirname(os.path.abspath(file))
    for tail in tails:
        name = os.path.basename(file)[:-3] + tail + "_far"
        for f in (("data", name + ".json"), ("data", name + "_sheet.png"), ("..", "mods", "base", "models", name + ".glb")):
            if os.path.exists(os.path.join(here, *f)):
                os.remove(os.path.join(here, *f))


# ---- the pictures ----

def plain(s, name, colour, grime=0.18, metres=(1.0, 1.0), px=64):
    """Paint, plastic or metal: big faded patches, dirt along the foot, a little grit."""
    r = s.place(px, px, *metres, name=name)
    r.fill(colour)
    r.mottle(metres[0] / 2, metres[1] / 2, grime)
    r.shade(1 - op.ramp(r.Y, 0.0, metres[1] * 0.3), "#6a5640", 0.45)
    r.light(op.ramp(r.Y, metres[1] * 0.75, metres[1]), "#fff1d0", 0.18)
    r.mottle(metres[0] / 14, metres[1] / 14, 0.05)
    return r


def planks(s, name, colour, board, mw, mh, px=90, up=False):
    """Weathered boards; up: they stand on end."""
    r = ot.block(s, name, mw, mh, px)
    r.fill(colour)
    r.mottle(mw / 3, mh / 3, 0.16)
    r.mottle(*((0.04, 0.5) if up else (0.5, 0.04)), 0.14)
    a = board
    while a < (mw if up else mh):
        r.shade(r.box(a, 0, a + 0.014, mh) if up else r.box(0, a, mw, a + 0.014), "#2a1b0e", 0.75)
        r.light(r.box(a + 0.016, 0, a + 0.03, mh) if up else r.box(0, a + 0.016, mw, a + 0.03), alpha=0.25)
        a += board
    return r


def earth(r, colour="#54402e"):
    r.fill(colour)
    r.mottle(0.6, 0.6, 0.22)
    r.mottle(0.07, 0.07, 0.18)


def leaves(r, colour, count, fruit=None, spots=0, big=0.09):
    """A mass of leaves, lit from above; fruit: a colour dotted through it."""
    r.fill(colour)
    r.mottle(0.35, 0.3, 0.22)
    for k in range(count):
        x, y = float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(0, r.mh))
        r.shade(r.oval(x, y - big * 0.4, big, big * 0.6, 0.3), "#1c3018", 0.55)
        r.light(r.oval(x, y + big * 0.25, big * 0.75, big * 0.45, 0.3), "#d8ea80", 0.3)
    for k in range(spots):
        x, y = float(r.rng.uniform(0.05, r.mw - 0.05)), float(r.rng.uniform(0.05, r.mh * 0.8))
        r.fill(fruit, r.oval(x, y, 0.035, 0.035))


def cloth(r, colour, folds=4, pegs=True, stripe=None):
    r.fill(colour)
    r.mottle(r.mw / 2, r.mh, 0.1)
    for i in range(folds):
        x = r.mw * (i + 0.5) / folds + float(r.rng.uniform(-0.04, 0.04))
        r.shade(r.line(x, 0, x + 0.03, r.mh * 0.95, 0.05, 0.05), "#4a4658", 0.3)
        r.light(r.line(x + 0.09, 0, x + 0.1, r.mh * 0.9, 0.04, 0.04), alpha=0.25)
    if stripe:
        for y in (0.12, 0.24):
            r.fill(stripe, r.box(0, y, r.mw, y + 0.05), 0.8)
    r.shade(r.box(0, 0, r.mw, 0.035), "#4a3a30", 0.45)
    if pegs:
        for x in (0.06, r.mw - 0.06):
            r.fill("#b58a52", r.box(x - 0.018, r.mh - 0.09, x + 0.018, r.mh))
