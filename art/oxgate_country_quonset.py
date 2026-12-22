"""A steel hut on Meadow Lane that came home from the war and never left, 1946. Original design.

Run with:  python3 art/build.py oxgate_country_quonset
Writes mods/base/models/oxgate_country_quonset.glb, its _far model, and their records to art/data/.

He bought it at the surplus sale for a workshop, slept in it one winter while the house was being drawn, and the house
was never built. His wife made him put a proper front on it, with clapboards and window boxes and a porch, so from the
road it is a cottage and from anywhere else it is half a barrel. The room on the east was let into the curve in 1961.

Walk-in: porch, front room, kitchen, bedroom, bathroom, the workshop at the back with its own wide door (2.4 m wide,
2.3 m high), and the sewing room on the side. The tin, its rust, the clapboards and the trim are painted into one image.
Measured the game's way (x east, y up, z south); the road is to +z. Zero on the ground in the middle of the hut.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painted import Painted, door, win

h = Painted("oxgate_country_quonset", {
    "tin": "#a3a9a4", "siding": "#d9cfa8", "roof": "#5f6f63", "trim": "#f0ebdc", "door": "#3f6f78", "plaster": "#d8cfb4", "wood": "#775639",
    "floor": "#8d6a45", "lino": "#b7a184", "stone": "#96928a", "rust": "#8a5a3c", "sofa": "#8c5a3f", "deck": "#8b8172", "patch": "#c2c6c0",
}, {"tin": ("tin", 0.16), "siding": ("laps", 0.15), "roof": ("seams", 0.45), "floor": "boards", "lino": "tiles", "deck": ("boards", 0.13)}, seed=1946)
FY = h.floor_y = 0.3
R, CY = 3.75, 0.75                                              # the curve: its radius, and the height of its centre
N, S = -6.8, 5.2
T = 0.16
TOP = CY + R
h.b(-R - 0.1, R + 0.1, -0.6, FY, N, S, "stone", far=True)
h.floor(-R + 0.1, R - 0.1, -0.2, S - T, FY, way="z")
h.floor(-R + 0.1, -0.5, -3.0, -0.2, FY, "lino")
h.floor(-0.5, R - 0.1, -3.0, -0.2, FY, way="z")

# ---- the half barrel: nine flats a side to the player, straight for the first of them ---------------------------------------------------
K = 10
arc = [(R * math.cos(math.pi * i / K), CY + R * math.sin(math.pi * i / K)) for i in range(K + 1)]
inner = [((R - 0.12) * math.cos(math.pi * i / K), CY + (R - 0.12) * math.sin(math.pi * i / K)) for i in range(K + 1)]
D = (1.35, 3.95)                                                # where the sewing room is let into the east side
RUST = {0: [(0, 12, 0, 0.3, "rust", 0.55), (3.1, 3.5, 0, 0.8, "rust", 0.4)], 9: [(0, 12, 0.92, 1.2, "rust", 0.55), (6.6, 7.4, 0.5, 1.2, "rust", 0.35)],
        2: [(4.6, 6.2, 0.1, 0.9, "patch", 0.8)], 6: [(9.0, 10.2, 0.2, 1.0, "rust", 0.3)], 7: [(1.4, 2.6, 0, 1.0, "patch", 0.7)]}


def flat(i, z0, z1):
    """One flat of the barrel, outside and in, between z0 and z1."""
    (x0, y0), (x1, y1), (a0, b0), (a1, b1) = arc[i], arc[i + 1], inner[i], inner[i + 1]
    L = math.dist(arc[i], arc[i + 1])
    v = ((x1 - x0) / L, (y1 - y0) / L, 0)
    m, n = (x0 + x1) / 2, (y0 + y1) / 2
    marks = []
    for u0, u1, v0, v1, role, k in RUST.get(i, ()):
        o = x0 * v[0] + y0 * v[1]
        marks.append((u0 + N, u1 + N, o + v0, o + v1, h.colours[role], k))
    pic = h.picture((x0, y0, z0), (0, 0, 1), v, z1 - z0, L, "tin", marks=marks, scale=0.7)
    h.quad([(x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0)], pic, (m, n - CY, 0), True)
    h.quad([(a0, b0, z0), (a0, b0, z1), (a1, b1, z1), (a1, b1, z0)], "plaster", (-m, CY - n, 0))
    h.sheet("x", z0, z1, [(x0, y0), (x1, y1), (a1, b1), (a0, b0)], "tin", solid=True, seen=False)


for i in range(K):
    if i < 2:                                                   # the sewing room's way through the east side
        flat(i, N, D[0])
        flat(i, D[1], S)
    else:
        flat(i, N, S)
for s in (-1, 1):                                               # the short straight side under the curve
    x = s * R
    for z0, z1 in ([(N, D[0]), (D[1], S)] if s > 0 else [(N, S)]):
        h.quad([(x, FY, z0), (x, FY, z1), (x, CY, z1), (x, CY, z0)], h.picture((x, FY, z0), (0, 0, 1), (0, 1, 0), z1 - z0, CY - FY, "tin", grime=0.4, scale=0.7), (s, 0, 0), True)
        x2 = s * (R - 0.12)
        h.quad([(x2, FY, z0), (x2, FY, z1), (x2, CY, z1), (x2, CY, z0)], "plaster", (-s, 0, 0))
        h.b(s * (R - 0.12), x, FY, CY, z0, z1, "tin", seen=False)


# ---- the ends ----------------------------------------------------------------------------------------------------------------------------------
def edge(x):
    return CY + math.sqrt(max(0.0, (R - 0.06) ** 2 - x * x))


def end(z, out, skin, wins, d0, d1, head, r):
    """An end wall with one doorway: a piece either side of it and one over it."""
    P = [(x, y) for x, y in ((r * math.cos(math.pi * i / K), CY + r * math.sin(math.pi * i / K)) for i in range(K + 1))]

    def at(x):
        for (a, b), (c, d) in zip(P, P[1:]):
            if c <= x <= a:
                return b + (d - b) * (a - x) / (a - c)
        return CY
    left = [(-r, FY), (d0, FY), (d0, at(d0))] + [p for p in P if p[0] < d0]
    right = [(d1, FY), (r, FY)] + [p for p in P if p[0] > d1] + [(d1, at(d1))]
    over = [(d0, head), (d1, head), (d1, at(d1))] + [p for p in P if d0 < p[0] < d1] + [(d0, at(d0))]
    for o, a, b in ((left, -r, d0), (right, d1, r), (over, d0, d1)):
        h.gable_end("x", z, out, o, skin, thick=T, windows=[w for w in wins if a <= w["mid"] < b], shade=0)


G = (FY + 0.85, FY + 2.05)
end(S - T / 2, 1, "siding", [win(-2.05, 1.1, *G), win(1.95, 0.9, FY + 0.95, FY + 2.05), win(-0.1, 0.8, FY + 2.8, FY + 3.4, lights=2, hung=False)], -0.8, 0.3, FY + 2.2, R + 0.05)
end(N + T / 2, -1, "tin", [win(2.4, 0.9, FY + 1.0, FY + 1.8, lights=2, hung=False), win(0.2, 0.8, FY + 2.9, FY + 3.4, lights=2, hung=False)], -2.0, 0.4, FY + 2.3, R - 0.02)
for x0, x1, y0, y1, z, o in ((-0.93, -0.8, FY, FY + 2.33, S, 1), (0.3, 0.43, FY, FY + 2.33, S, 1), (-0.8, 0.3, FY + 2.2, FY + 2.33, S, 1),
                             (-2.12, -2.0, FY, FY + 2.42, N, -1), (0.4, 0.52, FY, FY + 2.42, N, -1), (-2.0, 0.4, FY + 2.3, FY + 2.42, N, -1)):
    h.line("x", x0, x1, y0, y1, z, o, "trim", 0.03, True)
h.b(0.25, 0.3, FY + 0.02, FY + 2.17, S - T - 1.05, S - T, "door", solid=False)
h.b(0.6, 2.95, FY + 0.05, FY + 2.35, N - 0.1, N - 0.04, "door", solid=False)          # the workshop's door, slid along its rail
h.b(-2.1, 3.0, FY + 2.42, FY + 2.5, N - 0.12, N - 0.02, "stone", solid=False)
for x, w in ((-2.05, 1.2), (1.95, 1.0)):                        # window boxes
    h.b(x - w / 2, x + w / 2, FY + 0.52, FY + 0.74, S, S + 0.24, "door", solid=False)
    h.b(x - w / 2 + 0.05, x + w / 2 - 0.05, FY + 0.74, FY + 0.9, S + 0.04, S + 0.2, "plant", solid=False)

# ---- the porch ------------------------------------------------------------------------------------------------------------------------------------
P0, P1, PZ = -2.9, 0.9, S + 1.9
h.b(P0, P1, -0.4, FY, S, PZ, "deck", far=True)
h.roof("x", P0 - 0.25, P1 + 0.25, [(S - 0.02, FY + 2.78), (PZ + 0.25, FY + 2.36)], thick=0.12)
for x in (P0 + 0.1, -1.15, P1 - 0.1):
    h.post(x, PZ - 0.1, FY, FY + 2.28, 0.11, "trim")
h.steps("z", PZ + 0.35, PZ, 0, FY, -0.2, 1.5, "deck")
h.rail((P0 + 0.1, PZ - 0.1), (-1.15, PZ - 0.1), FY, "trim")
h.chair(-2.35, S + 0.75, "S", solid=True)
h.b(-1.75, -1.35, FY, FY + 0.5, S + 0.5, S + 0.9, "wood")

# ---- the sewing room, 1961 ------------------------------------------------------------------------------------------------------------------------
Q, QT = 5.6, FY + 2.3
qk = dict(skin="siding", thick=0.14, ends=0.1, shade=0.4, foot=("stone", FY - 0.04))
h.b(R - 0.2, Q, -0.6, FY, D[0], D[1], "stone")
h.floor(R - 0.3, Q - 0.14, D[0] + 0.14, D[1] - 0.14, FY, way="z")
h.wall("z", Q - 0.07, 1, D[0], D[1], 0.0, QT, [win(2.5, 1.5, FY + 0.8, FY + 2.0, lights=3, hung=False)], **qk)
XI = 2.9                                                        # its sides run in under the curve
h.wall("x", D[1] - 0.07, 1, XI, Q - 0.14, 0.0, QT, [win(4.75, 0.7, FY + 0.9, FY + 2.0)], **qk)
h.wall("x", D[0] + 0.07, -1, XI, Q - 0.14, 0.0, QT, **qk)
slope = lambda x: QT + 0.12 + (Q - x) * 0.17
for z, o in ((D[1] - 0.07, 1), (D[0] + 0.07, -1)):
    h.gable_end("x", z, o, [(XI, QT), (Q, QT), (Q, slope(Q) - 0.1), (XI, slope(XI) - 0.1)], "siding", thick=0.14)
h.roof("z", D[0] - 0.2, D[1] + 0.2, [(2.2, slope(2.2)), (Q + 0.3, slope(Q + 0.3))], thick=0.1)
h.b(4.75, 5.4, FY, FY + 0.76, 1.6, 3.0, "wood")
h.b(4.95, 5.25, FY + 0.76, FY + 1.05, 2.05, 2.5, "dark", solid=False)
h.chair(4.4, 2.3, "E")

# ---- rooms -------------------------------------------------------------------------------------------------------------------------------------------
def across(z, gaps, a0=None, top=99.0):
    """A wall across the barrel from a0 to its east side, cut to the curve or to `top`."""
    r = R - 0.13
    P = [(r * math.cos(math.pi * i / K), CY + r * math.sin(math.pi * i / K)) for i in range(K + 1)]

    def at(x):
        for (a, b), (c, d) in zip(P, P[1:]):
            if c <= x <= a:
                return min(top, b + (d - b) * (a - x) / (a - c))
        return CY
    P += [(x, top) for x in (-math.sqrt(max(0, r * r - (top - CY) ** 2)), math.sqrt(max(0, r * r - (top - CY) ** 2))) if top < CY + r]
    P.sort(reverse=True)
    marks, x = [], -r if a0 is None else a0
    for m, w in sorted(gaps):
        marks += [(x, m - w / 2, FY), (m - w / 2, m + w / 2, FY + 2.15)]
        x = m + w / 2
    marks.append((x, r, FY))
    for a, b, y in marks:
        o = [(a, y), (b, y), (b, at(b))] + [(p[0], min(top, p[1])) for p in P if a < p[0] < b] + [(a, at(a))]
        h.sheet("x", z - 0.05, z + 0.05, o, "plaster", solid=True)


across(-0.2, [(-1.5, 1.1), (0.9, 1.0)])
across(-3.0, [(0.55, 1.05), (2.0, 1.0)])
CI = FY + 2.5                                                  # a low ceiling over the back rooms, where he keeps the skis
h.inner("z", 0.0, -2.95, -0.25, [], top=CI)
h.b(-2.9, 2.9, CI, CI + 0.1, -2.95, -0.25, "plaster")
across(-5.0, [], 1.2, CI)                                       # the bathroom, taken out of the workshop
h.inner("z", 1.2, -5.05, -3.05, [], top=CI)
h.b(1.2, 2.9, CI, CI + 0.08, -5.05, -3.05, "plaster")
h.floor(1.26, R - 0.1, -4.95, -3.05, FY, "lino")
h.bath(2.45, -4.55, "S", 1.6)
h.toilet(3.0, -3.6, "W")
h.basin(1.5, -3.95, "E")
h.sofa(-2.6, 1.3, "E", 1.8)
h.sofa(2.55, 0.65, "W", 0.8)
h.stove(-2.7, 3.4, "E", TOP + 0.5)
h.table(1.7, 3.9, 1.1, 0.8, "NW")
h.counter(-2.45, -1.6, "E", 2.4, sink=0.3, stove=-0.75)
h.fridge(-0.45, -2.55, "S")
h.bed(2.35, -1.15, "W", 1.4)
h.b(-3.1, -2.4, FY, FY + 0.95, -6.2, -3.6, "wood")              # the bench in the workshop
h.b(2.3, 3.1, FY, FY + 1.7, -6.4, -5.4, "door")
h.b(-0.6, 0.0, FY, FY + 0.55, -4.6, -3.9, "stone")

h.done(
    "Oxgate country quonset: a surplus steel hut of 1946 made into a home, for Meadow Lane and Track Lane. A half barrel 7.5 m across and 12.0 m long, 4.5 m high, with "
    "a clapboard front and a porch 3.8 x 1.9 m, and a sewing room 1.9 x 2.6 m on the east. Floor top 0.3. Walk-in: porch, front room, kitchen, bedroom, bathroom, sewing room, "
    "workshop (its own door, 2.4 x 2.3 m, at the back). The outside is painted in one image. Road to +z; zero on the ground in the middle of the hut.",
    start=(-0.2, 8.6), cuts=(FY + 1.7,),
    rooms={"porch": (-0.2, FY, 6.2), "front room": (0.0, FY, 2.4), "kitchen": (-1.2, FY, -1.4), "bedroom": (0.8, FY, -0.8), "bathroom": (2.1, FY, -3.6), "sewing room": (4.0, FY, 2.9), "workshop": (0.2, FY, -5.6),
           "back": (-0.8, 0, -8.0)},
)
