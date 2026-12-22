"""Small shapes the painted fairground and park pieces share, on top of oc_shape.

    quad(t, piece, p0, p1, p2, p3)        # one face, the whole piece on it: bottom left, bottom right, top right, top left as seen
    beam(t, piece, a, b, wide, high)      # a square-cut timber or pipe from a to b: four sides (ends=True: six)
"""
import numpy as np

import oc_shape as sh


def quad(t, r, p0, p1, p2, p3, light=None):
    sh.shape(t, r, [p0, p1, p2, p3], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], light)


def beam(t, r, a, b, wide, high=None, ends=False, skip=""):
    """skip: "u" leaves out the top face, "d" the underside."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    length = np.linalg.norm(d)
    d /= length
    side = np.cross(d, (0.0, 1.0, 0.0))
    if np.linalg.norm(side) < 1e-6:
        side = np.array((1.0, 0.0, 0.0))
    side /= np.linalg.norm(side)
    up = np.cross(side, d)
    hw, hh = wide / 2, (high or wide) / 2
    for key, n, hn, hu in (("s", side, hw, hh), ("", -side, hw, hh), ("u", up, hh, hw), ("d", -up, hh, hw)):
        if key and key in skip:
            continue
        v = np.cross(n, d)
        pts = [a + n * hn - v * hu, b + n * hn - v * hu, b + n * hn + v * hu, a + n * hn + v * hu]
        sh.shape(t, r, [tuple(float(x) for x in p) for p in pts], [(0, 0), (min(length, r.mw) if not r.wrap else length, 0),
                                                                   (min(length, r.mw) if not r.wrap else length, r.mh), (0, r.mh)])
    if ends:
        for c, n in ((a, -d), (b, d)):
            x = np.cross((0.0, 1.0, 0.0), n)
            if np.linalg.norm(x) < 1e-6:
                x = side
            x /= np.linalg.norm(x)
            y = np.cross(n, x)
            pts = [c - x * hw - y * hh, c + x * hw - y * hh, c + x * hw + y * hh, c - x * hw + y * hh]
            quad(t, r, *[tuple(float(v) for v in p) for p in pts])


def globe(t, r, x, y, z, rad, high=None, sides=6):
    """A lamp globe or finial: two cones meeting round the middle."""
    import math
    high = high or rad
    for i in range(sides):
        a, b = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
        pa, pb = (x + rad * math.sin(a), y, z + rad * math.cos(a)), (x + rad * math.sin(b), y, z + rad * math.cos(b))
        u0, u1, m = r.mw * i / sides, r.mw * (i + 1) / sides, r.mh / 2
        sh.shape(t, r, [pa, pb, (x, y + high, z)], [(u0, m), (u1, m), ((u0 + u1) / 2, r.mh)], 1.0)
        sh.shape(t, r, [pb, pa, (x, y - high, z)], [(u1, m), (u0, m), ((u0 + u1) / 2, 0)], 0.85)


def drop_far(file):
    """oc_trade always writes a _far; a piece under 150 triangles does not carry one."""
    import os
    here = os.path.dirname(os.path.abspath(file))
    name = os.path.basename(file)[:-3] + "_far"
    for d, tails in ((os.path.join(here, "data"), ("", ".json", "_lit.json", "_sheet.png", "_sheet.png.import", "_layout.json", "_guide.png")),
                     (os.path.join(os.path.dirname(here), "mods", "base", "models"), (".glb",))):
        for tail in tails[1:] if d.endswith("data") else tails:
            if os.path.exists(os.path.join(d, name + tail)):
                os.remove(os.path.join(d, name + tail))
