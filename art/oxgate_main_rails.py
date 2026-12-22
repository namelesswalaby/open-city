"""Oxgate's railroad where it crosses Main Street, and Market Road (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_main_rails
Writes mods/base/models/oxgate_main_track_n.glb and _s: the single track from Cherry Street's line to Court Street's, either
side of Main, a ballast bed with ties and two rails, and timber panels level with the rails where the road goes over. Its path
is the plan's own (tools/plan_oxgate_slice.py, RAIL). oxgate_main_boards.glb: plywood
for the doorway of a shop to let. And oxgate_main_market.glb: Market Road, which comes into Main at a slant
beside the point building, with its pavement. Zero on the ground at the middle of the square each stands on. The track and the road have no bodies: the
bed is 12 cm high and the ground is what you stand on.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import oc_build as oc
from oc_game import Build, bl
import make_oxgate_main as M

S = M.plan()[0]


def ribbon(b, line, half, low, high, m):
    """A strip along [(x, z)], `half` to each side, its top at `high`."""
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        d = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / d * half, (bx - ax) / d * half
        slab(b, [(ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz)], low, high, m)


def slab(b, four, low, high, m):
    """A four-cornered slab of any plan, its top and its four sides."""
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(four, four[1:] + four[:1]))
    if area > 0:
        four = four[::-1]
    b.slab(four, low, high, m)


def track(side):
    oc.reset()
    m = {k: oc.mat(k, c, rough=r) for k, c, r in (("ballast", "#7d776d", .98), ("tie", "#4a3b2e", .95), ("rail", "#8b8580", .4), ("panel", "#5b4a39", .95))}
    b = Build("oxgate_main_track_%s" % side)
    b.first = m["ballast"]
    zs = [7850.0 + 5 * k for k in range(21)] if side == "n" else [7950.0 + 5 * k for k in range(21)]
    mid = (-7300.0, 7900.0) if side == "n" else (-7400.0, 8000.0)
    at = lambda z: (S.rail_x(z) - mid[0], z - mid[1])
    road = 7.0
    out = [z for z in zs if abs(z - 7950) >= road]
    out = sorted(out + [7950.0 + (road if side == "s" else -road)])
    line = [at(z) for z in out]
    ribbon(b, line, 1.9, -.1, .12, m["ballast"])
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        d = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / d, (bz - az) / d
        for k in range(int(d / .75)):
            x, z = ax + ux * (k + .5) * .75, az + uz * (k + .5) * .75
            w, h = 1.25, .11
            slab(b, [(x - uz * w - ux * h, z + ux * w - uz * h), (x - uz * w + ux * h, z + ux * w + uz * h), (x + uz * w + ux * h, z - ux * w + uz * h), (x + uz * w - ux * h, z - ux * w - uz * h)], .1, .17, m["tie"])
    every = [at(z) for z in zs]
    for e in (-.7525, .7525):
        shift = []
        for k, (x, z) in enumerate(every):
            (ax, az), (bx, bz) = every[max(0, k - 1)], every[min(len(every) - 1, k + 1)]
            d = math.hypot(bx - ax, bz - az)
            shift.append((x - (bz - az) / d * e, z + (bx - ax) / d * e))
        ribbon(b, [p for p, z in zip(shift, zs) if abs(z - 7950) >= road - 2.1], .036, .1, .3, m["rail"])
        ribbon(b, [p for p, z in zip(shift, zs) if abs(z - 7950) <= road + 1.0], .036, 0, .135, m["rail"])
    half = [at(z) for z in ([7943.0, 7950.0] if side == "n" else [7950.0, 7957.0])]
    ribbon(b, half, 1.6, -.05, .12, m["panel"])                          # over the road: timber, level with the rails
    b.done("Oxgate's railroad across Main Street, the %s side: ballast, ties, two rails and the timber panels in the road. No body. Zero on the ground at its square's middle." % ("north" if side == "n" else "south"),
           shots=(("top", 0, 60),), middle=bl((40 if side == "n" else 30, 0, 0)))


def market():
    """Its pavements only: the road is the map's own way, which comes into Main and Water Street's corner."""
    oc.reset()
    m = {k: oc.mat(k, c, rough=.95) for k, c in (("walk", "#8d8d88"), ("brick", "#7d6a5c"))}
    b = Build("oxgate_main_market")
    b.first = m["walk"]
    def at(z, off):                                                     # `off` metres to the side of the road's middle
        dx, dz = M.MARKET(z - .5) - M.MARKET(z + .5), -1.0
        return M.MARKET(z) - dz / math.hypot(dx, dz) * off, z + dx / math.hypot(dx, dz) * off
    ribbon(b, [at(z, 5.5) for z in (34, 26, 18, 10, 5)], .85, -.05, .05, m["walk"])            # the east side, open where the alley comes out
    ribbon(b, [at(z, 5.5) for z in (-5, -14, -23, -32, -41)], .85, -.05, .05, m["walk"])
    ribbon(b, [at(z, -5.5) for z in (30, 20, 10, 0, -10, -20, -30, -34)], .85, -.05, .05, m["walk"])
    edge = lambda z, side: M.MARKET(z) + side * 4.7 / (.768 if z > -4 else .642)
    slab(b, [(-39, 29), (-39, -9), (edge(-9, -1), -9), (edge(29, -1), 29)], -.05, .04, m["brick"])      # the point: brick, round the building
    slab(b, [(edge(39, 1), 39), (-4, 39), (-4, 14), (edge(14, 1), 14)], -.05, .04, m["brick"])          # and the corner across the road from it
    b.done("The pavements of Market Road, Oxgate, and the brick round the point building where it comes in to Main and Water Street. No road (the map's own), no body. Zero on the ground at its square's middle.",
           shots=(("top", 0, 60),), middle=bl((0, 0, 0)))


def boards():
    """Over the doorway of a wide shop that is to let, whose door the kit builds open: plywood, two battens and a notice."""
    oc.reset()
    m = {k: oc.mat(k, c, rough=.95) for k, c in (("ply", "#a88a5e"), ("ply_dark", "#8d714b"), ("paper", "#e6e1d2"))}
    b = Build("oxgate_main_boards")
    b.first = m["ply"]
    for k in range(3):
        b.box((-1.24 + 1.24 * k, 1.42, .1), (1.22, 2.84, .04), m["ply_dark" if k == 1 else "ply"], solid=True)
    for y in (.6, 2.2):
        b.box((0, y, .14), (3.7, .1, .05), m["ply_dark"])
    b.box((.5, 1.55, .125), (.42, .3, .01), m["paper"])
    b.done("Plywood over the doorway of a shop to let on Oxgate's Main Street, 3.7 m wide. A solid sheet. Zero on the pavement at the shop's front wall, looking to +Z.",
           shots=(("front", 0, 5),), middle=bl((0, 1.4, 0)))


for side in "ns":
    track(side)
boards()
market()
