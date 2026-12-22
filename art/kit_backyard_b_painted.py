"""Back yard B, painted: an above-ground pool, a small deck with two chairs and the parcel box, in two color versions.

Run with:  python3 art/build.py kit_backyard_b_painted
Today's size (art/kit_backyard_b.py), on art/lib/oc_yard.py. A family's one splurge: the liner patched, a float and a
swim ring left in, a towel over the rim, the grill-night chairs, a locker so nothing sits on the step. No solid shape.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

PX, PZ, RAD, IN = 1.35, 0.35, 2.34, 2.18


def paint(s, st):
    p = {}
    p["wall"] = r = ot.block(s, "pool wall", 14.7, 1.28, 68)
    r.fill(st["pool"])
    r.mottle(1.6, 0.6, 0.12)
    x = 0.0
    while x < 14.7:
        r.shade(r.box(x, 0, x + 0.05, 1.28, 0.02), "#4a5058", 0.3)                # corrugations
        r.light(r.box(x + 0.09, 0, x + 0.13, 1.28, 0.02), alpha=0.25)
        x += 0.204
    for y in (0.34, 0.52):
        r.fill(st["stripe"], r.box(0, y, 14.7, y + 0.1), 0.85)
    r.fill("#f0ede2", r.box(0, 1.17, 14.7, 1.28))
    r.shade(r.box(0, 1.1, 14.7, 1.17), "#4a4a50", 0.45)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.45), "#5a4c34", 0.7)
    for k in range(6):
        r.drip(float(r.rng.uniform(0.3, 14.4)), 1.14, 0.55, 0.07, "#7a4a20", 0.55)
    p["rim"] = r = yd.plain(s, "pool rim", "#e8e6dc", 0.2)
    p["water"] = r = ot.block(s, "water", 4.36, 4.36, 66)
    r.fill("#4f9fbd")
    r.shade(1 - r.oval(2.18, 2.18, 1.9, 1.9, 0.7), "#1f5878", 0.6)
    for k in range(70):
        x, y = float(r.rng.uniform(0.3, 4.0)), float(r.rng.uniform(0.3, 4.0))
        r.light(r.line(x, y, x + 0.22, y + float(r.rng.uniform(-0.07, 0.07)), 0.03, 0.02), "#d8f4f8", 0.55)
    for k in range(16):
        x, y = float(r.rng.uniform(0.5, 3.8)), float(r.rng.uniform(0.5, 3.8))
        r.fill(("#8a7a30", "#5c7a30")[k % 2], r.oval(x, y, 0.035, 0.025), 0.9)    # leaves fallen in
    for x, y, rad, c in ((1.45, 2.8, 0.42, st["ring"]),):                         # the swim ring
        r.shade(r.oval(x + 0.1, y - 0.1, rad, rad), "#174058", 0.5)
        r.fill(c, r.oval(x, y, rad, rad))
        r.light(r.oval(x - 0.1, y + 0.12, rad * 0.5, rad * 0.35, 0.8), alpha=0.5)
        r.fill("#4f9fbd", r.oval(x, y, rad * 0.45, rad * 0.45))
    p["float"] = r = ot.block(s, "float", 0.8, 1.7, 64)
    r.fill(st["float"])
    for k in range(5):
        r.shade(r.box(0, 0.3 * k + 0.28, 0.8, 0.3 * k + 0.33, 0.04), "#3a2430", 0.45)
    r.light(r.box(0.12, 0.1, 0.26, 1.6, 0.08), alpha=0.35)
    p["deck"] = yd.planks(s, "deck boards", "#94704e", 0.17, 2.7, 2.1, 72, up=True)
    p["skirt"] = r = ot.block(s, "deck skirt", 2.7, 0.47, 90)
    r.fill("#2c2016")
    for k in range(18):
        x = 0.16 * k
        r.fill("#76583c", r.line(x, 0, x + 0.42, 0.47, 0.035))
        r.fill("#8a6a48", r.line(x + 0.42, 0, x, 0.47, 0.035))
    r.fill("#9a7854", r.box(0, 0.36, 2.7, 0.47))
    for x in (0.0, 1.31, 2.61):
        r.fill("#6a4c34", r.box(x, 0, x + 0.09, 0.47))
    p["chair"] = r = ot.block(s, "chair back", 0.56, 0.52, 110)
    r.fill(st["chair"])
    r.mottle(0.2, 0.2, 0.14)
    for x in (0.1, 0.2, 0.3, 0.4):
        r.shade(r.box(x, 0.06, x + 0.045, 0.4, 0.015), "#3a3a40", 0.6)
    r.light(r.box(0, 0.45, 0.56, 0.52), alpha=0.35)
    p["seat"] = yd.plain(s, "chair", st["chair"], 0.2)
    p["parcel"] = r = ot.block(s, "parcel box", 0.64, 0.76, 120)
    r.fill("#3c464e")
    r.mottle(0.25, 0.25, 0.14)
    r.raised(0.05, 0.05, 0.59, 0.6, 0.02, sunk=True)
    r.fill("#14181c", r.box(0.16, 0.63, 0.48, 0.71))
    r.fill("#4ad6a7", r.box(0.22, 0.65, 0.34, 0.69))
    r.fill("#d8d4c4", r.box(0.12, 0.2, 0.34, 0.36), 0.9)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.25), "#3a2c1c", 0.6)
    p["ladder"] = yd.plain(s, "ladder", "#a6aeb6", 0.2)
    p["pump"] = r = ot.block(s, "pump", 0.55, 0.68, 100)
    r.fill("#3a4046")
    r.mottle(0.2, 0.2, 0.15)
    r.fill("#14181c", r.oval(0.27, 0.45, 0.16, 0.16))
    r.fill("#9aa0a4", r.oval(0.27, 0.45, 0.05, 0.05))
    r.fill("#c8b040", r.box(0.1, 0.12, 0.45, 0.18))
    p["towel"] = r = ot.block(s, "towel", 0.6, 0.9, 100)
    yd.cloth(r, st["towel"], 3, pegs=False, stripe="#f2ead6")
    return p


def pool(t, p, sides, inner):
    wall, step = p["wall"], math.tau / sides
    sh.round_wall(t, wall, PX, PZ, RAD, -0.06, 1.22, sides)
    water = p["water"]
    if not inner:
        yd.disc(t, water, PX, PZ, RAD, 1.2, sides)
        return
    for i in range(sides):
        a, b = i * step, (i + 1) * step
        pt = lambda rad, c, y: (PX + rad * math.sin(c), y, PZ + rad * math.cos(c))
        yd.quad(t, p["rim"], [pt(RAD, a, 1.22), pt(RAD, b, 1.22), pt(IN, b, 1.22), pt(IN, a, 1.22)])
        yd.quad(t, p["rim"], [pt(IN, b, 1.06), pt(IN, a, 1.06), pt(IN, a, 1.22), pt(IN, b, 1.22)])   # its inner lip
    yd.disc(t, water, PX, PZ, IN, 1.06, sides)


def model(t, p, st, far):
    if far:
        pool(t, p, 6, False)
        t.box((-2.5, 0.23, -1.65), (2.7, 0.47, 2.1), p["skirt"], sides="SEWU", per={"U": p["deck"]})
        t.box((-0.35, 0.46, -2.45), (0.64, 0.92, 0.52), p["parcel"], sides="SEW")
        return
    pool(t, p, 12, True)
    for lz in (PZ - 0.26, PZ + 0.26):                                             # the A-frame ladder over the west rim
        yd.beam(t, p["ladder"], (PX - 2.65, -0.04, lz), (PX - 2.32, 1.5, lz), 0.05)
        yd.beam(t, p["ladder"], (PX - 2.32, 1.48, lz), (PX - 1.98, 0.9, lz), 0.05)
    for y in (0.38, 0.74, 1.1):
        x = PX - 2.65 + (y + 0.04) / 1.54 * 0.33
        yd.quad(t, p["rim"], [(x - 0.07, y, PZ + 0.27), (x + 0.07, y, PZ + 0.27), (x + 0.07, y, PZ - 0.27),
                              (x - 0.07, y, PZ - 0.27)], both=True)
    t.box((PX - 2.25, 0.32, PZ + 1.65), (0.55, 0.68, 0.55), p["pump"], sides="SNEWU")
    yd.quad(t, p["float"], [(1.6, 1.09, 1.5), (2.3, 1.09, 1.2), (1.6, 1.09, -0.3), (0.9, 1.09, 0.0)])
    a = math.radians(50)                                                          # a towel thrown over the rim
    ex, ez, tx, tz = math.sin(a), math.cos(a), math.cos(a) * 0.3, -math.sin(a) * 0.3
    at = lambda rad, y, s: (PX + rad * ex + s * tx, y, PZ + rad * ez + s * tz)
    yd.quad(t, p["towel"], [at(RAD + 0.09, 0.55, -1), at(RAD + 0.06, 0.62, 1), at(RAD + 0.04, 1.25, 1), at(RAD + 0.04, 1.25, -1)],
            [(0, 0), (0.6, 0), (0.6, 0.7), (0, 0.7)])
    yd.quad(t, p["towel"], [at(RAD + 0.04, 1.25, -1), at(RAD + 0.04, 1.25, 1), at(IN - 0.02, 1.24, 1), at(IN - 0.02, 1.24, -1)],
            [(0, 0.7), (0.6, 0.7), (0.6, 0.9), (0, 0.9)])
    t.box((-2.5, 0.235, -1.65), (2.7, 0.47, 2.1), p["skirt"], sides="SNEWU", per={"U": p["deck"]})
    t.box((-2.5, 0.12, -0.42), (1.8, 0.24, 0.38), p["skirt"], sides="SEWU", per={"U": p["deck"]})
    for x, turn in ((-3.05, 0.1), (-1.95, -0.14)):                                # two chairs, not set straight
        t.box((x, 0.68, -1.75), (0.56, 0.42, 0.52), p["seat"], sides="SNEWU")
        yd.quad(t, p["chair"], [(x - 0.28, 0.89, -1.98 + turn), (x + 0.28, 0.89, -1.98 - turn),
                                (x + 0.28, 1.34, -2.1 - turn), (x - 0.28, 1.34, -2.1 + turn)], both=True)
    t.box((-0.35, 0.08, -2.45), (0.95, 0.18, 0.72), p["deck"], sides="SNEWU")
    t.box((-0.35, 0.54, -2.45), (0.64, 0.76, 0.52), p["parcel"], sides="SNEWU")


ot.build(__file__, "kit_backyard_b", {
    "": dict(seed=553, pool="#d4d0c4", stripe="#3f7f9c", ring="#d8573f", float="#e8a83c", chair="#e2ded2", towel="#c05a48"),
    "_b": dict(seed=561, pool="#b7a98c", stripe="#7a4f36", ring="#e8c23c", float="#c86a8a", chair="#5f8a7a", towel="#3f6ca0"),
}, paint, model, "Back yard with an above-ground pool, its ladder and pump, a small deck with two chairs and a parcel box "
    "(9.0 x 6.0 m, house side -Z, alley +Z, no grass).", solid_shape=False)
