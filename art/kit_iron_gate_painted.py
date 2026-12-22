"""The park's iron gate, painted: two posts with ball caps and two arched leaves standing open into the park.

Run with:  python3 art/build.py kit_iron_gate_painted
Goes with kit_iron_fence_5_painted and takes the same 5 m. The leaves are see-through painted faces, swung right back to
-z, so the way in (4.7 m) is clear. A chain and an open padlock hang from the left leaf where the keeper left them.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits
import oc_cutout
from kit_iron_fence_5_painted import IRON, rusted, bars

LEAF, X = 2.3, 2.42


def leaves(r):
    """One leaf, hinge at u = 0: the tops climb to the meeting stile; a ring under the arch and a chain at the end."""
    rusted(r)
    top = lambda u: 1.36 + 0.5 * np.sin(min(1.0, u / LEAF) * np.pi / 2) ** 2
    mask = bars(r, 0.02, LEAF - 0.02, top)
    mask = np.maximum(mask, r.box(0.0, 0.07, 0.06, 1.45) + r.box(LEAF - 0.07, 0.07, LEAF, 1.8))
    mask = np.maximum(mask, r.line(0.0, 0.66, LEAF, 0.66, 0.05))
    mask = np.maximum(mask, np.clip(r.oval(LEAF / 2, 0.92, 0.24, 0.24) - r.oval(LEAF / 2, 0.92, 0.18, 0.18), 0, 1))
    chain = r.box(0, 0, 0.001, 0.001) * 0
    for k in range(6):
        x, y = LEAF - 0.12 - 0.012 * k, 1.0 - 0.07 * k
        chain = np.maximum(chain, np.clip(r.oval(x, y, 0.035, 0.05) - r.oval(x, y, 0.014, 0.028), 0, 1))
    lock = r.box(LEAF - 0.24, 0.5, LEAF - 0.14, 0.6)
    r.fill("#8d959c", chain)
    r.fill("#c8a23f", lock)
    return np.clip(mask + chain + lock, 0, 1)


def paint(s, st):
    p = {"iron": ot.block(s, "iron post", 0.5, 1.9, 90), "ball": ot.flat(s, "ball cap", "#3a4a42", 0.2)}
    rusted(p["iron"])
    p["iron"].fill("#4a5a50", p["iron"].box(0, 1.6, 0.5, 1.66))
    p["ball"].light(p["ball"].oval(0.35, 0.5, 0.12, 0.1, 0.6), "#b8c8bc", 0.7)
    return p


def model(t, p, st, far):
    for x in (-X, X):
        t.box((x, 0.95, 0.0), (0.16, 1.9, 0.16), p["iron"], sides="SNEW")
        bits.globe(t, p["ball"], x, 1.99, 0.0, 0.13, 0.12, 6)
    if far:
        return
    for side, x in enumerate((-X + 0.06, X - 0.06)):
        cut.quad(t, [(x, 0, -0.06), (x, 0, -0.06 - LEAF), (x, 1.9, -0.06 - LEAF), (x, 1.9, -0.06)], [(0, 0), (LEAF, 0), (LEAF, 1.9), (0, 1.9)],
                 0.95 if side else 0.9)


if __name__ == "__main__":
    name = os.path.basename(__file__)[:-3]
    cut = oc_cutout.Cutout(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", name + "_cutout.png"), LEAF, 1.9, 160, leaves, base=IRON)
    boxes = [(s * X - 0.08, s * X + 0.08, 0.0, 1.9, -0.08, 0.08) for s in (-1, 1)]
    boxes += [(s * (X - 0.06) - 0.04, s * (X - 0.06) + 0.04, 0.0, 1.45, -0.06 - LEAF, -0.06) for s in (-1, 1)]
    sys.modules["iron_gate_solid"] = sh.own_solid(name, boxes)
    ot.build(__file__, "iron_gate_solid", {"": {"seed": 242}}, paint, model,
             "The park's iron gate: two posts with ball caps, two arched see-through leaves standing open into the park (-z).")
    bits.drop_far(__file__)
