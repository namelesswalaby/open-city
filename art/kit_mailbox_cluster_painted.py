"""The lane's mailboxes, painted: three of different ages on one welded frame, the paper tube and the parcel locker.

Today's size and solid (art/kit_mailbox_cluster.py). The old box has rusted and lost its flag's pride, the middle one is
stuffed past shutting, the new white one belongs to whoever just moved in.

Run with:  python3 art/build.py kit_mailbox_cluster_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd


def paint(s, st):
    p = {}
    p["steel"] = r = yd.plain(s, "welded steel", "#4a5056", 0.25)
    r.drip(0.5, 0.95, 0.6, 0.1, "#7a4420", 0.7)
    for name, colour, rust in (("old", "#8a7866", 14), ("mid", "#383d44", 4), ("new", "#eae8e0", 0)):
        p[name] = r = ot.block(s, name + " box side", 0.5, 0.25, 150)
        r.fill(colour)
        r.mottle(0.2, 0.1, 0.12)
        r.light(r.box(0, 0.19, 0.5, 0.215, 0.01), alpha=0.4)
        r.shade(r.box(0, 0.0, 0.5, 0.035, 0.008), "#1c1a18", 0.55)
        for x in (0.03, 0.46):
            r.shade(r.box(x, 0.02, x + 0.012, 0.23), "#202428", 0.45)
        for k in range(rust):
            x, y = float(r.rng.uniform(0.02, 0.48)), float(r.rng.uniform(0.01, 0.2))
            r.fill("#8a4a20", r.oval(x, y, 0.03, 0.02, 0.8), 0.85)
            r.drip(x, y, 0.09, 0.02, "#6a3414", 0.6)
        p[name + "f"] = r = ot.block(s, name + " box front", 0.22, 0.25, 180)
        r.fill(colour)
        r.mottle(0.08, 0.08, 0.1)
        r.raised(0.018, 0.02, 0.202, 0.215, 0.012)
        r.fill("#23262a", r.box(0.07, 0.15, 0.15, 0.175))
        if rust:
            r.shade(r.line(0.02, 0.06, 0.2, 0.1, 0.012), "#6a3414", 0.6)
    p["mail"] = r = ot.block(s, "letters poking out", 0.18, 0.09, 200)
    r.fill("#efe9d8")
    r.fill("#c9b48a", r.box(0.0, 0.0, 0.11, 0.05))
    r.fill("#b84a3c", r.box(0.13, 0.05, 0.16, 0.075))
    for y in (0.02, 0.035):
        r.fill("#4a4a58", r.box(0.02, y, 0.09, y + 0.005))
    p["flag"] = yd.plain(s, "red flag", "#c43028", 0.15, metres=(0.16, 0.12))
    p["flagold"] = yd.plain(s, "faded flag", "#a0584a", 0.35, metres=(0.16, 0.12))
    p["tube"] = r = ot.block(s, "paper tube", 0.44, 0.16, 200)
    r.fill("#d98c2b")
    r.mottle(0.15, 0.06, 0.18)
    r.fill("#3a2c14", r.box(0.07, 0.055, 0.37, 0.105))
    r.fill("#e8c884", r.box(0.09, 0.07, 0.35, 0.09))
    r.shade(r.box(0, 0, 0.44, 0.03, 0.01), "#3a2408", 0.55)
    p["mouth"] = r = ot.block(s, "tube mouth", 0.16, 0.16, 200)
    r.fill("#c07a24")
    r.fill("#17120c", r.box(0.025, 0.025, 0.135, 0.135, 0.01))
    r.fill("#d8d2c0", r.oval(0.08, 0.06, 0.045, 0.028))
    p["locker"] = r = ot.block(s, "locker side", 0.46, 0.62, 140)
    r.fill("#4d5762")
    r.mottle(0.2, 0.25, 0.14)
    r.raised(0.03, 0.03, 0.43, 0.59, 0.015)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.18), "#2a2018", 0.55)
    p["front"] = r = ot.block(s, "locker door", 0.46, 0.62, 220)
    r.fill("#4d5762")
    r.mottle(0.2, 0.25, 0.12)
    r.fill("#2c333b", r.box(0.05, 0.11, 0.41, 0.47))
    r.raised(0.05, 0.11, 0.41, 0.47, 0.012, sunk=True)
    r.fill("#98a2aa", r.box(0.33, 0.26, 0.37, 0.33))
    r.fill("#14343a", r.box(0.08, 0.5, 0.38, 0.58))
    r.fill("#36c9c2", r.box(0.1, 0.525, 0.36, 0.555))
    r.fill("#e8e2d0", r.box(0.09, 0.18, 0.2, 0.25), 0.85)                         # a parcel notice taped on
    p["solar"] = r = ot.block(s, "solar cap", 0.48, 0.46, 100)
    r.fill("#1d2d45")
    for x in (0.12, 0.24, 0.36):
        r.light(r.box(x, 0, x + 0.008, 0.46), "#9ab4d8", 0.4)
    r.light(r.box(0, 0.22, 0.48, 0.228), "#9ab4d8", 0.4)
    return p


def mailbox(t, p, name, x, lean, far):
    """A round-topped box, 0.22 wide and 0.5 deep, its door to +Z."""
    y = 1.08
    prof = ((-0.11, 0.0), (0.11, 0.0), (0.11 + lean, 0.16), (0.0 + lean, 0.25), (-0.11 + lean, 0.16))
    pts = lambda z: [(x + a, y + b, z) for a, b in prof]
    a, b = pts(0.25), pts(-0.25)
    side, front = p[name], p[name + "f"]
    at = [(front.mw * (q[0] + 0.11), q[1]) for q in prof]
    for face, z, order in ((a, 0.25, (0, 1, 2, 4)), (b, -0.25, (1, 0, 4, 2))):
        quad = [face[i] for i in order]
        ot_at = [(front.mw / 2 + (q[0] - x) * (1 if z > 0 else -1), q[1] - y) for q in quad]
        yd.sh.shape(t, front, quad, ot_at)
        tri = [face[i] for i in ((4, 2, 3) if z > 0 else (2, 4, 3))]
        yd.sh.shape(t, front, tri, [(front.mw / 2 + (q[0] - x) * (1 if z > 0 else -1), min(q[1] - y, front.mh)) for q in tri])
    for i, j in ((1, 2), (2, 3), (3, 4), (4, 0), (0, 1)):
        yd.quad(t, side, [a[i], b[i], b[j], a[j]])


def model(t, p, st, far):
    yd.beam(t, p["steel"], (-0.35, 0.0, 0.0), (-0.35, 1.05, 0.0), 0.1)
    t.box((-0.35, 1.05, 0.0), (1.16, 0.06, 0.08), p["steel"], sides="SNEWUD")
    if not far:
        for x in (-0.78, 0.08):
            yd.beam(t, p["steel"], (-0.35, 0.74, 0.0), (x, 1.04, 0.0), 0.04)
    for name, x, lean in (("old", -0.76, -0.035), ("mid", -0.35, 0.0), ("new", 0.06, 0.0)):
        if far:
            t.box((x, 1.205, 0), (0.22, 0.25, 0.5), p[name], sides="SNEWU", per={"S": p[name + "f"]})
        else:
            mailbox(t, p, name, x, lean, far)
    if not far:
        for x, col, y0 in ((-0.35, "flag", 1.14), (0.06, "flag", 1.14)):
            u = x + 0.125
            yd.quad(t, p[col], [(u, y0, 0.12), (u, y0, 0.07), (u, y0 + 0.2, 0.07), (u, y0 + 0.2, 0.12)], both=True)
            yd.quad(t, p[col], [(u, y0 + 0.13, 0.07), (u, y0 + 0.13, -0.03), (u, y0 + 0.22, -0.03), (u, y0 + 0.22, 0.07)], both=True)
        yd.quad(t, p["flagold"], [(-0.66, 1.2, 0.02), (-0.65, 1.04, -0.06), (-0.65, 1.07, -0.11), (-0.66, 1.22, -0.03)], both=True)
        yd.quad(t, p["mail"], [(-0.44, 1.1, 0.27), (-0.26, 1.085, 0.27), (-0.26, 1.17, 0.253), (-0.44, 1.185, 0.253)], both=True)
    t.box((0.06, 0.93, 0.02), (0.16, 0.16, 0.44), p["tube"], sides="SNEWD", per={"S": p["mouth"]})
    lx = 0.78
    yd.beam(t, p["steel"], (lx, 0.0, 0.0), (lx, 0.79, 0.0), 0.09)
    t.box((lx, 1.09, 0.0), (0.46, 0.62, 0.44), p["locker"], sides="SNEWD", per={"S": p["front"]})
    t.box((lx, 1.42, 0.0), (0.48, 0.04, 0.46), p["solar"], sides="SNEWU")


ot.build(__file__, "kit_mailbox_cluster", {"": dict(seed=641)}, paint, model,
         "The lane's mailboxes: three of different ages on a welded frame, a newspaper tube and a solar parcel locker "
         "(collision on the frame's post only, +Z to road).")
