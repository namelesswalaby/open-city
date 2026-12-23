"""The bike rack, painted: five inverted U hoops on two rails, in about 150 triangles.

Run with:  python3 art/build.py kit_bike_rack_painted
Today's size (art/kit_bike_rack.py), on art/lib/oc_yard.py. Legs and top bar are square all round: a single face goes edge-on
and the hoop reads as two hooks. Paint rubbed to bare steel where bikes lean and locks go. No solid shape.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd


def paint(s, st):
    p = {}
    p["hoop"] = r = ot.block(s, "hoop", 0.12, 0.9, 200)
    r.fill("#3a5c4c")
    r.mottle(0.06, 0.3, 0.18)
    r.light(r.box(0.02, 0, 0.045, 0.9, 0.01), "#d8f0e0", 0.35)
    r.shade(r.box(0.085, 0, 0.12, 0.9, 0.01), "#08120c", 0.45)
    r.fill("#a8aca8", r.oval(0.06, 0.62, 0.06, 0.09, 0.8), 0.7)                   # rubbed bare
    for k in range(3):
        r.fill("#8a4a20", r.oval(float(r.rng.uniform(0, 0.12)), float(r.rng.uniform(0.02, 0.3)), 0.02, 0.025, 0.8), 0.7)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.14), "#3a2a18", 0.6)
    p["top"] = r = ot.block(s, "hoop top", 0.1, 0.55, 200)
    r.fill("#44685a")
    r.mottle(0.05, 0.2, 0.15)
    r.fill("#a8aca8", r.oval(0.05, 0.27, 0.05, 0.16, 0.8), 0.8)
    r.light(r.box(0.02, 0, 0.04, 0.55, 0.01), alpha=0.35)
    p["bar"] = r = ot.block(s, "hoop bar", 0.55, 0.075, 200)
    r.fill("#3a5c4c")
    r.mottle(0.2, 0.05, 0.16)
    r.light(r.box(0, 0.045, 0.55, 0.062, 0.005), "#d8f0e0", 0.35)
    r.shade(r.box(0, 0, 0.55, 0.018, 0.005), "#08120c", 0.5)
    r.fill("#a8aca8", r.oval(0.3, 0.05, 0.12, 0.025, 0.8), 0.75)
    p["rail"] = r = ot.block(s, "rail", 4.0, 0.09, 100, wide=400)
    r.fill("#848b90")
    r.mottle(0.3, 0.05, 0.2)
    for x in (0.4, 1.2, 2.0, 2.8, 3.6):
        r.fill("#8a5a30", r.oval(x, 0.045, 0.1, 0.05, 0.8), 0.75)
        r.fill("#30343a", r.oval(x + 0.11, 0.045, 0.018, 0.018))
    return p


def model(t, p, st, far):
    for z in (-0.34, 0.34):
        yd.ground(t, p["rail"], -2.0, 2.0, z - 0.045, z + 0.045, 0.036)
    for x in (-1.6, -0.8, 0.0, 0.8, 1.6):
        for sz in (-1, 1):
            yd.beam(t, p["hoop"], (x, 0.0, sz * 0.34), (x, 0.815, sz * 0.25), 0.065)
        t.box((x, 0.8225, 0), (0.075, 0.075, 0.55), p["bar"], sides="SNEWUD",   # the top bar: closed, seen from every side
              per={"U": p["top"]})
    for x in (-1.945, 1.945):                                                     # the ties across the rails' ends
        yd.ground(t, p["rail"], x - 0.045, x + 0.045, -0.3, 0.3, 0.037)

ot.build(__file__, "kit_bike_rack", {"": dict(seed=631)}, paint, model,
         "The bike rack: five park-green inverted U hoops on two steel rails (4.0 x 0.77 x 0.86 m).", solid_shape=False)
yd.no_far(__file__)
