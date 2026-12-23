"""The stair in Oxgate's gorge (`oxgate_gorge_stair`): from Water Street's pavement, on the south side of Main's bridge, down to the
riverside park, 27.2 m below (tools/oxgate_gorge.py; tools/plan_oxgate_landing.py drew it).

Run with:  python3 art/build.py oxgate_gorge_stair
Writes mods/base/models/oxgate_gorge_stair.glb and art/data/oxgate_gorge_stair.json.

One straight flight of 153 steps in eight parts, with a rest between each two (Codex, New Crucible row 428: the drawing's turn hid five
steps, so there is no turn). Risers 7 in and treads 11 in, no more than 12 ft of rise between rests, rails both sides (IBC 1011: the
building code's own numbers, worked to here, not signed off by anybody). It stands on a concrete base cut into the bank, and starts from
a lookout level with the street. Measured the game's way: +X east, +Y up, +Z south; zero is the park's ground at the stair's foot.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {"concrete": "#c3bcac", "edge": "#ddd6c4", "base": "#98917f", "steel": "#31443f", "lamp": "#f2e5b8"}
STEPS, FLIGHTS = 153, 8
RISE = 27.2                         # Water Street at 29.2 m, the park at 2.0
RISER, TREAD, REST = RISE / STEPS, 11 * 0.0254, 1.22
HALF = 1.5
FOOT_X, RIM_X, FACE = -8116.0, -8058.0, 56.0        # where the foot stands, and the bank it lies on (tools/oxgate_gorge.py)


def bank(x):
    t = max(0.0, min(1.0, (RIM_X - (FOOT_X + x)) / FACE))
    return RISE * (1 - t * t * (3 - 2 * t))


def levels():
    """[(x from, x to, height)], foot to top: every tread and rest, then the lookout."""
    out, x, n = [], 0.0, 0
    for f in range(FLIGHTS):
        for k in range(STEPS // FLIGHTS + (f < STEPS % FLIGHTS)):
            n += 1
            wide = TREAD
            if k == STEPS // FLIGHTS + (f < STEPS % FLIGHTS) - 1:
                wide = REST if f < FLIGHTS - 1 else (RIM_X + 0.4 - FOOT_X) - x
            out.append((x, x + wide, n * RISER))
            x += wide
    return out


def rail(b, m, p, q, z):
    b.beam((p[0], p[1] + 0.92, z), (q[0], q[1] + 0.92, z), 0.06, 0.06, m["steel"])
    b.beam((p[0], p[1] + 0.50, z), (q[0], q[1] + 0.50, z), 0.04, 0.04, m["steel"])
    b.hit(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.5, z), (0.1, 1.0, 0.08)) if abs(q[0] - p[0]) < 0.2 else None
    n = max(1, int(abs(q[0] - p[0]) / 1.6))
    for k in range(n + 1):
        t = k / n
        b.box((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + 0.45, z), (0.05, 0.95, 0.05), m["steel"])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=0.4 if r == "steel" else 0.9) for r, c in COLOURS.items()}
    b = Build("oxgate_gorge_stair")
    b.first = m["concrete"]
    L = levels()
    for x0, x1, h in L:
        low = min(h - 0.5, bank(x0) - 0.8, bank(x1) - 0.8)
        b.box(((x0 + x1) / 2, (h + low) / 2, 0.0), (x1 - x0, h - low, HALF * 2), m["concrete"], solid=True)
        b.box((x0 + 0.03, h - 0.02, 0.0), (0.07, 0.05, HALF * 2 - 0.1), m["edge"])
    runs, start = [], (L[0][0], 0.0)
    for x0, x1, h in L:                                               # rails: each flight's slope, then its rest
        if x1 - x0 > TREAD * 1.5:
            runs += [(start, (x0, h)), ((x0, h), (x1, h))]
            start = (x1, h)
    for side in (-1, 1):
        z = side * (HALF + 0.12)
        for p, q in runs:
            b.beam((p[0], p[1] - 0.12, z), (q[0], q[1] - 0.12, z), 0.24, 0.55, m["base"], solid=True)
            rail(b, m, p, q, z)
    for f, (x0, x1, h) in enumerate(l for l in L if l[1] - l[0] > TREAD * 1.5):       # a lamp at every other rest
        if f % 2:
            b.box(((x0 + x1) / 2, h + 1.5, HALF + 0.12), (0.08, 3.0, 0.08), m["steel"])
            b.box(((x0 + x1) / 2, h + 3.05, HALF + 0.05), (0.3, 0.14, 0.3), m["lamp"])
    record = oc.export("oxgate_gorge_stair", [b.seen, b.solid], notes="The stair from Water Street down to Oxgate's riverside park: 153 steps in eight flights. Solid collider: `solid-colonly`.")
    print("levels", len(L), "top from", round(L[-1][0], 2), "to", round(L[-1][1], 2), "least over the bank %.2f" % min(h - max(bank(x0), bank(x1)) for x0, x1, h in L))
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_gorge_stair", record["size_m"], shots=(("front", 200, 16),), middle=bl((28.0, 12.0, 0.0)))


if __name__ == "__main__":
    build()
