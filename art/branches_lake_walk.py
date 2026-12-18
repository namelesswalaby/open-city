"""The Branches: the public walk from the parking to the reservoir (item 602; walaby, 2026-12-18: "the reservoir
needs to be accessible to the public too").

Three parts, all on heights measured in the game and kept in art/data/branches_lake_walk_heights.json (written by
the item's probe; the road's from the map's own run for branches_lake_ramp):
  - a raised concrete sidewalk 1.4 m wide on the lake-side ramp's east side, inside its cutting (the road's level
    strip reaches 6.5 m from its middle, the wall stands beyond), from the opening up to the service road;
  - a marked crossing over the Damhead service road, ten bars, each laid on its three measured heights (the
    road there is not flat: the cut's bank meets it);
  - a crushed-stone path 2 m wide north over the grass to the reservoir's edge, 6 cm over the ground every 2 m,
    ending on the bank where the ground is still above the water (30 m).

Built in world metres less (6800, 0, -5300), the middle of the square the ramp runs through ([68, -53]); set
into mods/base/blocks/branches_ramp_flank.tscn under a node that stands at height 0.

Run with:  python art/build.py branches_lake_walk
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

ROOT = os.path.dirname(HERE)
OX, OZ = 6800.0, -5300.0
COLOURS = {"concrete": "#bdb8ae", "kerb": "#9e998f", "stone": "#b8ab92", "paint": "#f2f0e8"}


def ramp_run():
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    return next(w["run"] for w in m["ways"] if w["name"] == "branches_lake_ramp")


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=0.95) for r, c in COLOURS.items()}
    b = Build("branches_lake_walk")
    b.first = m["concrete"]
    data = json.load(open(os.path.join(HERE, "data", "branches_lake_walk_heights.json"), encoding="utf-8"))
    L = lambda x, z: (x - OX, z - OZ)

    # The sidewalk: offset 4.7 to 6.1 m east of the ramp's middle, mitred at its places, its top 0.15 m over the road.
    run = ramp_run()
    pts = [(p[0], p[1], p[2]) for p in run]
    # Start it 9 m down from the junction, at the service road's south edge.
    a, c = pts[0], pts[1]
    t = 9.0 / math.hypot(c[0] - a[0], c[1] - a[1])
    pts[0] = (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t)
    norms = []
    for i in range(len(pts)):
        segs = []
        for j in (i - 1, i):
            if 0 <= j < len(pts) - 1:
                dx, dz = pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]
                n = math.hypot(dx, dz)
                segs.append((dz / n * -1.0, dx / n))          # east of the way down (it runs south, +z)
        ex = sum(s[0] for s in segs) / len(segs)
        ez = sum(s[1] for s in segs) / len(segs)
        k = math.hypot(ex, ez)
        norms.append((-ex / k, -ez / k) if ex < 0 else (ex / k, ez / k))
    for i in range(len(pts) - 1):
        (x0, z0, y0), (x1, z1, y1) = pts[i], pts[i + 1]
        (e0x, e0z), (e1x, e1z) = norms[i], norms[i + 1]
        quad = [L(x0 + e0x * 4.7, z0 + e0z * 4.7), L(x1 + e1x * 4.7, z1 + e1z * 4.7),
                L(x1 + e1x * 6.1, z1 + e1z * 6.1), L(x0 + e0x * 6.1, z0 + e0z * 6.1)]
        b.slab(quad, 0, 0, m["concrete"], solid=True,
               top_y=[y0 + 0.15, y1 + 0.15, y1 + 0.15, y0 + 0.15], bottom_y=[y0 - 0.3, y1 - 0.3, y1 - 0.3, y0 - 0.3])

    # The crossing: each bar 0.6 m wide, from its west end to its middle to its east end, on the road's own heights.
    for bar in data["bars"]:
        for (xa, za, ya, _), (xb, zb, yb, __) in zip(bar, bar[1:]):
            # across the bar (the service road's north, as the probe laid them)
            nx, nz = 0.158 * 0.3, -0.987 * 0.3
            quad = [L(xa - nx, za - nz), L(xb - nx, zb - nz), L(xb + nx, zb + nz), L(xa + nx, za + nz)]
            # (the road's drawn strip lies 0.08 m over the ground measured here: core/ways.gd LIFT; the paint lies on it)
            b.slab(quad, 0, 0, m["paint"], top_y=[ya + 0.10, yb + 0.10, yb + 0.10, ya + 0.10],
                   bottom_y=[ya + 0.06, yb + 0.06, yb + 0.06, ya + 0.06])

    # The path to the water: 2 m wide, its edges and middle on the measured ground, 6 cm over it, to where the ground
    # is still 0.3 m over the water.
    path = [p for p in data["path"] if None not in p[2]]
    end = next((i for i, p in enumerate(path) if p[2][1] < data["water"] + 0.3), len(path)) - 1
    for i in range(end):
        (xa, za, ha, _), (xb, zb, hb, __) = path[i], path[i + 1]
        for side in (0, 1):            # the west half and the east half, each on its own two heights
            u0, u1 = (-1.0, 0.0) if side == 0 else (0.0, 1.0)
            ya0, ya1 = ha[side], ha[side + 1]
            yb0, yb1 = hb[side], hb[side + 1]
            quad = [L(xa + u0, za), L(xa + u1, za), L(xb + u1, zb), L(xb + u0, zb)]
            b.slab(quad, 0, 0, m["stone"], solid=True, top_y=[ya0 + 0.06, ya1 + 0.06, yb1 + 0.06, yb0 + 0.06],
                   bottom_y=[ya0 - 0.3, ya1 - 0.3, yb1 - 0.3, yb0 - 0.3])
    last = path[end]
    print("OC_NOTE path from z %.0f to z %.0f (%d places), ends on the ground at %.2f m" % (path[0][1], last[1], end + 1, last[2][1]))

    notes = ("The Branches' walk to the water, item 602: the ramp's east sidewalk, the crossing over the service road "
             "and the path to the reservoir's edge, on heights measured in the game (art/data/branches_lake_walk_heights.json).")
    record = oc.export("branches_lake_walk", [b.seen, b.solid], notes=notes)
    oc.preview("branches_lake_walk", record["size_m"], shots=(("north", 160, 30), ("east", 80, 30)), middle=bl((-35.0, 30.0, -150.0)))


if __name__ == "__main__":
    build()
