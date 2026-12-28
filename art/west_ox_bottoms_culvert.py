"""Ditch crossing. Open galvanized pipe, wet stone headwalls and compacted gravel above."""
import os
import sys
from math import cos, sin, tau

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_bottoms_build as w
import oc_painter as op
import numpy as np


def paint(p):
    r = p.add("stone", 4, 1.2, 114)
    r.blocks("#948977", .49, .235, .024, "#514c3c", vary=.14, lip=.02,
             tints=("#7f8275", "#b39b7a", "#745c4e"), chance=.41)
    r.mottle(.081, .063, .24)
    r.fill("#34432d", r.Y < .14 + r.noise(.32, .17) * .23, .67)
    op.weather(r, .14, .42, 8)
    r = p.add("gravel", 4, 1.6, 72, "#aa987d")
    r.mottle(.036, .024, .33)
    r.shade(abs(r.Y - .8) > .62, "#604e37", .48)
    r = p.add("pipe", 2, .6, 157, "#98978e")
    r.shade((1 + np.cos(r.X * tau / .091)) / 2, "#282926", .84)
    r.light((r.X % .091 > .039) & (r.X % .091 < .056), "#ece7d6", .6)
    r.fill(w.RUST, r.noise(.16, .22) > .57, .72)
    p.add("lip", .43, .12, 188, "#b6ae95")


def model(m):
    # Project a ring into a rectangle. Each octant ends on a corner or
    # midpoint, keeping continuous masonry UVs and a real hole at both ends.
    n = 8 if m.far else 16
    ring = [(cos(tau*i/n), sin(tau*i/n)) for i in range(n)]

    def rim(i, radius, z):
        u, v = ring[i % n]
        if radius is None:
            t = max(abs(u), abs(v))
            return (2*u/t, .6 + .6*v/t, z)
        return (radius*u, .55 + radius*v, z)

    for i in range(n):
        j = i+1
        for s in (-1, 1):
            z = s if m.far else s * .8
            pts = [rim(i, .506, z), rim(i, None, z), rim(j, None, z), rim(j, .506, z)][::s]
            uv = [m.p["stone"].uv(x+2, y, 4, 1.2)[:2] for x, y, _ in pts]
            m.out.quad_uv(pts, uv)
            m.solid.quad(pts, (0, 0, 1, 1))
            # Rolled rim and projecting steel sleeve.
            m.skin([rim(i, .442, s), rim(i, .506, s), rim(j, .506, s), rim(j, .442, s)][::s], "lip")
            if m.far:
                continue
            m.skin([rim(i, .506, z), rim(j, .506, z), rim(j, .506, s), rim(i, .506, s)][::s], "pipe",
                   m.p["pipe"].uv(0, 0, abs(s-z), .48))
        m.skin([rim(i, .442, -1), rim(i, .442, 1), rim(j, .442, 1), rim(j, .442, -1)], "pipe")
    d = 1 if m.far else .8
    m.box("stone", -2, 2, 0, 1.2, -d, d, sides="EWUD", faces={"U": "gravel"}, solid=False)
    m.solid.box(-2, 2, 0, 1.2, -d, d, (0, 0, 1, 1), sides="EWUD")


if __name__ == "__main__":
    w.build(__file__, 855, paint, model, (512, 512))
