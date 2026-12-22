"""The dumpster pen behind a shop, painted: block walls, two plank gates swung open, two dumpsters and the yellow posts.

Run with:  python3 art/build.py kit_dumpster_pen_painted
Today's shape and solid (art/kit_dumpster_pen.py), on art/lib/oc_yard.py. The shop's closing shift comes out here: grease
on the pad, broken-down boxes left leaning, a bag that did not make it in, one lid that never shuts. The gates stay open.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd


def paint(s, st):
    p = {}
    p["block"] = r = ot.block(s, "block wall", 6.0, 2.18, 84)
    r.blocks("#b4ac9e", 0.4, 0.2, 0.018, "#7e776a", vary=0.06, tints=("#a89e8e", "#bfb8aa"), chance=0.25, lip=0.06)
    r.mottle(1.8, 1.0, 0.16)
    r.shade(1 - yd.op.ramp(r.Y, 0.06, 0.6), "#4a3e2c", 0.75)
    for k in range(7):
        r.drip(float(r.rng.uniform(0.2, 5.8)), 2.08, float(r.rng.uniform(0.3, 1.1)), 0.09, "#4a4438", 0.4)
    r.fill("#3d4349", r.box(0, 2.08, 6.0, 2.18))
    r.light(r.box(0, 2.155, 6.0, 2.18), alpha=0.3)
    for x in (1.3, 4.1):                                                          # where the dumpsters hit it
        r.shade(r.line(x, 1.3, x + 0.7, 1.36, 0.035), "#24402e", 0.6)
    p["cope"] = yd.plain(s, "coping", "#474e55", 0.2, metres=(1.0, 0.3))
    p["end"] = r = ot.block(s, "wall end", 0.22, 2.18, 100)
    r.fill("#a49c8e")
    r.mottle(0.1, 0.4, 0.2)
    r.fill("#3d4349", r.box(0, 2.08, 0.22, 2.18))
    for y in range(1, 10):
        r.shade(r.box(0, 0.2 * y, 0.22, 0.2 * y + 0.016), "#4a453c", 0.6)
    r.shade(1 - yd.op.ramp(r.Y, 0.06, 0.6), "#4a3e2c", 0.7)
    p["pad"] = r = ot.block(s, "pad", 4.0, 6.0, 56)
    r.fill("#9d9a92")
    r.mottle(1.2, 1.2, 0.18)
    r.mottle(0.08, 0.08, 0.1)
    for y in (2.0, 4.0):
        r.shade(r.box(0, y, 4.0, y + 0.03), "#3a3830", 0.6)
    for x, y, rad in ((1.6, 2.4, 0.5), (2.6, 1.5, 0.3), (2.1, 4.6, 0.4), (3.0, 0.6, 0.22)):
        r.shade(r.oval(x, y, rad, rad * 1.3, 0.7), "#2a241c", 0.55)
    for k in range(40):
        r.fill(("#d8d2c0", "#8a6a40", "#4a7a9a", "#a84030")[k % 4],
               r.oval(float(r.rng.uniform(0.25, 3.75)), float(r.rng.uniform(0.1, 3.0)), 0.03, 0.02), 0.85)
    p["gate"] = r = yd.planks(s, "gate boards", "#80603f", 0.155, 1.72, 1.96, 90, up=True)
    for y in (0.04, 1.84):
        r.fill("#3d4349", r.box(0, y, 1.72, y + 0.09))
    r.fill("#3d4349", r.line(0.05, 0.08, 1.67, 1.88, 0.07))
    for x in (0.0, 1.66):
        r.fill("#3d4349", r.box(x, 0, x + 0.06, 1.96))
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.45), "#3a2c1c", 0.6)
    p["edge"] = yd.plain(s, "gate edge", "#3d4349", 0.2, px=32)
    p["tub"] = r = ot.block(s, "dumpster side", 2.05, 1.32, 100)
    r.fill("#2f5c40")
    r.mottle(0.6, 0.5, 0.18)
    r.fill("#24482f", r.box(0, 1.2, 2.05, 1.32))
    r.light(r.box(0, 1.19, 2.05, 1.215), alpha=0.4)
    for x in (0.35, 1.0, 1.65):
        r.raised(x, 0.14, x + 0.1, 1.14, 0.02)
    for x in (0.02, 1.83):
        r.fill("#2c3236", r.box(x, 0.5, x + 0.2, 0.68))                           # the fork pockets
        r.fill("#101416", r.box(x + 0.04, 0.54, x + 0.16, 0.63))
    for k in range(10):
        x, y = float(r.rng.uniform(0.05, 2.0)), float(r.rng.choice((0.1, 0.2, 1.18)))
        r.fill("#8a4a20", r.oval(x, y, 0.08, 0.045, 0.8), 0.85)
        r.drip(x, y, 0.2, 0.04, "#6a3414", 0.55)
    r.shade(r.line(0.5, 0.75, 1.5, 0.9, 0.02), "#c8d0c0", 0.5)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.3), "#3a2c1c", 0.6)
    p["lid"] = r = ot.block(s, "lids", 2.0, 1.68, 70)
    r.fill("#25282c")
    r.mottle(0.5, 0.5, 0.2)
    r.fill("#08090a", r.box(0.975, 0, 1.025, 1.68))
    for x in (0.2, 0.45, 0.7, 1.22, 1.47, 1.72):
        r.light(r.box(x, 0.12, x + 0.05, 1.56, 0.015), "#aab4bc", 0.3)
    r.light(r.oval(0.5, 1.2, 0.3, 0.25, 0.9), "#cfd4d0", 0.18)
    p["post"] = r = yd.plain(s, "bollard", "#dba92a", 0.2, metres=(0.18, 1.12))
    r.shade(r.noise(0.04, 0.08) ** 3 * r.box(0, 0.2, 0.18, 0.7), "#2a2218", 0.8)
    r.fill("#2a2620", r.box(0, 0.86, 0.18, 0.94))
    p["bag"] = r = yd.plain(s, "trash bag", "#22242a", 0.3, metres=(0.6, 0.5))
    r.light(r.line(0.1, 0.4, 0.3, 0.2, 0.04, 0.04), "#9aa4b0", 0.4)
    r.light(r.line(0.35, 0.42, 0.5, 0.25, 0.03, 0.03), "#9aa4b0", 0.3)
    p["box"] = r = ot.block(s, "flat boxes", 0.9, 1.0, 100)
    r.fill("#a8825a")
    r.mottle(0.3, 0.3, 0.14)
    for x in (0.3, 0.62):
        r.shade(r.box(x, 0, x + 0.015, 1.0), "#4a3218", 0.7)
    r.fill("#d8c49c", r.box(0.4, 0.0, 0.5, 1.0), 0.8)                             # packing tape
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.3), "#3a2c1c", 0.6)
    return p


def model(t, p, st, far):
    yd.ground(t, p["pad"], -2.0, 2.0, -3.0, 3.0, 0.06)
    t.box((0, -0.045, 0), (4.0, 0.21, 6.0), p["pad"], sides="S")
    side = lambda x0, x1, z0, z1, per, sides: t.box(((x0 + x1) / 2, 1.12, (z0 + z1) / 2), (x1 - x0, 2.12, z1 - z0), p["block"],
                                                    sides=sides, per=per)
    side(-2.0, 2.0, -3.0, -2.78, {"U": p["cope"]}, "SNEWU")
    for x0, x1 in ((-2.0, -1.78), (1.78, 2.0)):
        side(x0, x1, -2.78, 3.0, {"U": p["cope"], "S": p["end"]}, "SEWU")
    for x in (-1.86, 1.86):                                                       # the two gates, standing open
        yd.quad(t, p["gate"], [(x, 0.08, 4.76), (x, 0.08, 3.02), (x, 2.04, 3.02), (x, 2.04, 4.76)], both=True)
    for x in (-2.22, 2.22):
        t.box((x, 0.56, 3.12), (0.18, 1.12, 0.18), p["post"], sides="SNEWU")
    for cz in (-1.65, 0.65):
        t.box((0, 0.74, cz), (2.05, 1.32, 1.65), p["tub"], sides="SNEWU", per={"U": p["lid"]})
    yd.quad(t, p["lid"], [(0.03, 1.43, 1.47), (1.0, 1.43, 1.47), (1.0, 1.72, -0.17), (0.03, 1.72, -0.17)],
            [(1.0, 0), (2.0, 0), (2.0, 1.68), (1.0, 1.68)], both=True)                # the lid that never shuts
    yd.heap(t, p["bag"], ((0.95, 0.06, 2.3), (1.55, 0.06, 2.4), (1.6, 0.06, 1.85), (1.05, 0.06, 1.75)),
            ((1.18, 0.5, 2.15), (1.38, 0.46, 2.18), (1.4, 0.52, 1.98), (1.22, 0.55, 1.96)))
    yd.quad(t, p["box"], [(-1.45, 0.06, 2.55), (-1.45, 0.06, 1.65), (-1.76, 1.02, 1.65), (-1.76, 1.02, 2.55)], both=True)


ot.build(__file__, "kit_dumpster_pen", {"": dict(seed=611)}, paint, model,
         "The dumpster pen: three block walls, two plank gates swung open, two dumpsters with black lids, yellow posts, a bag "
         "and flat boxes (4 x 6 m pad, gates open to +Z).")
yd.no_far(__file__)
