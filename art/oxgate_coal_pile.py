"""A heap of coal in the yard of Oxgate University's heating plant: about 11 by 8 m and 3 m high, lumpy, as a loader leaves it.

Run with:  python3 art/build.py oxgate_coal_pile
Zero on the ground under its middle. Solid: itself, so it is climbed and driven into.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

oc.reset()
coal = oc.mat("coal", "#1d1e21", rough=0.55)
dull = oc.mat("dull", "#2a2a2c", rough=0.8)
b = Build("oxgate_coal_pile")
b.first = coal
N = 12


def ring(k, share, height):
    """A point of one of the heap's rings, `share` of the way out, `height` up: each a little off the true oval."""
    a = math.tau * k / N
    off = 1.0 + 0.11 * math.sin(k % N * 2.3) + 0.07 * math.sin(k % N * 4.1 + 1.0)
    return (5.4 * share * off * math.cos(a), 4.0 * share * off * math.sin(a), height * (1.0 + 0.09 * math.sin(k % N * 3.1 + share * 5.0)))


BANDS = ((1.0, -0.15), (0.66, 1.5), (0.34, 2.5), (0.06, 3.1))
for k in range(N):
    for (s0, h0), (s1, h1) in zip(BANDS, BANDS[1:]):
        a, c, d, e = ring(k, s1, h1), ring(k, s0, h0), ring(k + 1, s0, h0), ring(k + 1, s1, h1)
        pts = [(p[0], p[1]) for p in (a, c, d, e)]
        b.slab(pts, -0.3, 0, coal if (k + int(s0 * 3)) % 3 else dull, solid=True, bottom_y=[-0.3] * 4, top_y=[a[2], c[2], d[2], e[2]])
top = [ring(k, BANDS[-1][0], BANDS[-1][1]) for k in range(N)]
b.slab([(p[0], p[1]) for p in top], -0.3, 0, coal, solid=True, top_y=[p[2] for p in top], bottom_y=[-0.3] * N)
b.done("A heap of coal about 11 by 8 m and 3 m high.", shots=(("front", 26, 22), ("back", 206, 22)), middle=bl((0.0, 1.2, 0.0)))
