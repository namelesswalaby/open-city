"""Shapes oc_trade does not have, for painted buildings that are new: slanted and arched faces, round silos and posts,
and a solid shape of their own (oc_trade borrows one from an older script; a new building has none to lend).

    sys.modules["its own walls"] = own_solid(name, boxes)      # before oc_trade.build(__file__, "its own walls", ...)
    shape(t, piece, points, on_piece)                          # 3 or 4 corners, each at its own place (metres) on a piece
    round_wall(t, piece, cx, cz, r, y0, y1, sides)             # a silo, a post: one face a side, the piece wrapped round
    cap(t, piece, cx, cz, r, y, sides, peak)                   # its flat or coned top
"""
import math
import types

import numpy as np

import oc_build as oc
from oc_game import Build


def own_solid(name, boxes, extra=None):
    """A stand-in for today's script, whose solid shape is these boxes: (x0, x1, y0, y1, z0, z1)."""
    def build():
        b = Build(name)
        m = oc.mat("own_solid", "#808080")
        b.first = m
        b.seen.box((0, 0, 0), (0.1, 0.1, 0.1), m)
        for x0, x1, y0, y1, z0, z1 in boxes:
            b.hit(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
        if extra:
            extra(b)
        oc.export(name, [b.seen, b.solid])
    return types.SimpleNamespace(build=build)


def _light(pts):
    p = [np.array(q, float) for q in pts]
    n = np.cross(p[1] - p[0], p[-1] - p[0])
    if np.linalg.norm(n) < 1e-9:
        n = np.cross(p[2] - p[1], p[0] - p[1])
    n /= np.linalg.norm(n) or 1
    if n[1] > 0.6:
        return 1.0
    if n[1] < -0.6:
        return 0.62
    return 0.9 + 0.1 * max(0.0, n[2]) / 1.0 + 0.04 * max(0.0, -n[2]) - 0.02 * max(0.0, -n[0])


def shape(t, r, pts, at, light=None):
    """pts: 3 or 4 corners, counter-clockwise seen from outside (bottom left first). at: the same corners in metres on r."""
    pts, at = list(pts), list(at)
    if len(pts) == 3:
        pts.append(pts[2])
        at.append(at[2])
    uv = [r.uv(a, b, a, b)[:2] for a, b in at]
    t.k.quad_uv(pts, uv)
    v = (_light(pts) if light is None else light) * (0.86 if t.indoors else 1.0)
    cols = []
    for p in pts:
        w = v if t.indoors or p[1] > 2.2 else v * (0.82 + 0.18 * max(0.0, p[1]) / 2.2)
        cols.append(np.clip(np.array([w ** 0.9, w, w ** 1.07]), 0, 1))
    t.k.colours.append(cols)


def round_wall(t, r, cx, cz, rad, y0, y1, sides, turn=0.0, u0=0.0, skip=(), top=None):
    """top: the radius at y1, where it tapers (4 sides, turn pi/4, is a square chimney or a pyramid).
    A wrapped strip (or a block the whole way round) on `sides` faces; its height y1 - y0 is shown on 0..r.mh."""
    step = 2 * math.pi / sides
    for i in range(sides):
        if i in skip:
            continue
        a, b = turn + i * step, turn + (i + 1) * step
        pa, pb = (cx + rad * math.sin(a), cz + rad * math.cos(a)), (cx + rad * math.sin(b), cz + rad * math.cos(b))
        ua, ub = u0 + r.mw * i / sides, u0 + r.mw * (i + 1) / sides
        light = 0.94 + 0.06 * math.cos((a + b) / 2 - 0.4)
        k = rad if top is None else top
        qa, qb = (cx + k * math.sin(a), cz + k * math.cos(a)), (cx + k * math.sin(b), cz + k * math.cos(b))
        shape(t, r, [(pa[0], y0, pa[1]), (pb[0], y0, pb[1]), (qb[0], y1, qb[1]), (qa[0], y1, qa[1])],
              [(ua, 0), (ub, 0), (ub, r.mh), (ua, r.mh)], light)


def cap(t, r, cx, cz, rad, y, sides, peak=0.0, turn=0.0, down=False):
    """Triangles to the middle, the piece laid flat over them; peak: how high the middle stands. down: seen from below."""
    step = 2 * math.pi / sides
    for i in range(sides):
        a, b = turn + i * step, turn + (i + 1) * step
        pts = [(cx + rad * math.sin(a), y, cz + rad * math.cos(a)), (cx + rad * math.sin(b), y, cz + rad * math.cos(b)), (cx, y + peak, cz)]
        at = [(r.mw * (0.5 + 0.5 * math.sin(c)), r.mh * (0.5 - 0.5 * math.cos(c))) for c in (a, b)] + [(r.mw / 2, r.mh / 2)]
        if down:
            shape(t, r, pts[::-1], at[::-1], 0.62)
            continue
        shape(t, r, pts, at, 0.95 + 0.05 * math.cos((a + b) / 2 - 0.4))


def beam(t, r, a, b, w, h, ends=False):
    """A square member from a to b, w across and level, h the other way: four faces, r running along it (stretched over
    the length if a block, its first metres if a strip)."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    long = float(np.linalg.norm(d))
    d /= long
    side = np.cross((0.0, 1.0, 0.0), d)
    side = np.array((1.0, 0.0, 0.0)) if np.linalg.norm(side) < 1e-6 else side / np.linalg.norm(side)
    up = np.cross(d, side)
    s, u = side * w / 2, up * h / 2
    ring = (s - u, s + u, -s + u, -s - u)
    run = r.mw if not r.wrap else long
    for i in range(4):
        p, q = ring[i], ring[(i + 1) % 4]
        high = min(r.mh, h if i % 2 == 0 else w)
        shape(t, r, [tuple(a + q), tuple(b + q), tuple(b + p), tuple(a + p)], [(0, high), (run, high), (run, 0), (0, 0)])
    if ends:
        for at, order in ((b, (0, 1, 2, 3)), (a, (3, 2, 1, 0))):
            shape(t, r, [tuple(at + ring[i]) for i in order], [(0, 0), (min(r.mw, w), 0), (min(r.mw, w), min(r.mh, h)), (0, min(r.mh, h))])


def frustum(t, r, x, z, w0, d0, y0, w1, d1, y1, dx=0.0, dz=0.0, top=True, under=None):
    """A heap, a mound, a hopper: a w0 x d0 foot at y0 and a w1 x d1 top at y1 (its middle shifted by dx, dz), every
    side wearing the whole of r. top: close it (True: with r; a piece: with that)."""
    lo = [(x - w0 / 2, y0, z + d0 / 2), (x + w0 / 2, y0, z + d0 / 2), (x + w0 / 2, y0, z - d0 / 2), (x - w0 / 2, y0, z - d0 / 2)]
    hi = [(x + dx - w1 / 2, y1, z + dz + d1 / 2), (x + dx + w1 / 2, y1, z + dz + d1 / 2),
          (x + dx + w1 / 2, y1, z + dz - d1 / 2), (x + dx - w1 / 2, y1, z + dz - d1 / 2)]
    whole = [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)]
    for i in range(4):
        j = (i + 1) % 4
        shape(t, r, [lo[i], lo[j], hi[j], hi[i]], whole)
    if top:
        p = r if top is True else top
        shape(t, p, hi, [(0, 0), (p.mw, 0), (p.mw, p.mh), (0, p.mh)])
    if under:
        shape(t, under, [lo[3], lo[2], lo[1], lo[0]], [(0, 0), (under.mw, 0), (under.mw, under.mh), (0, under.mh)])


def disc(t, r, x, y, z, rad, way, sides=8):
    """A flat many-sided disc facing "S" or "N" (a wheel, a dial), the whole of r across it."""
    k = 1 if way == "S" else -1
    a = [k * (i + 0.5) * 2 * math.pi / sides for i in range(sides)]
    pts = [(x + rad * math.sin(q), y + rad * math.cos(q), z) for q in a][::-1]
    at = [(r.mw * (0.5 + 0.5 * k * math.sin(q)), r.mh * (0.5 + 0.5 * math.cos(q))) for q in a][::-1]
    for i in range(1, sides - 1):
        shape(t, r, [pts[0], pts[i], pts[i + 1]], [at[0], at[i], at[i + 1]], 0.95)
