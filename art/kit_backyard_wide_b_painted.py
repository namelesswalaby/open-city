"""The wide back yard B, painted: junk under a tarp, pavers on a pallet, a wheelbarrow, a basketball hoop by the alley, a
flower bed half dug and a rain barrel, in two color versions.

Run with:  python3 art/build.py kit_backyard_wide_b_painted
Today's size (art/kit_backyard_wide_b.py), on art/lib/oc_yard.py. Somebody meant to finish this weekend: half the bed is
planted, the shovel stands in the rest, the pavers have waited since spring. No solid shape.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd

HX, HZ = 4.1, 3.7
PLANTS = ((-0.6, 0.46), (0.15, 0.56), (0.95, 0.4), (1.65, 0.5))


def paint(s, st):
    p = {}
    p["tarp"] = r = ot.block(s, "tarp", 7.0, 1.3, 80)
    r.fill(st["tarp"])
    r.mottle(1.0, 0.5, 0.18)
    for k in range(34):
        x, y = float(r.rng.uniform(0, 7)), float(r.rng.uniform(0.1, 1.3))
        dx, dy = float(r.rng.uniform(-0.5, 0.5)), float(r.rng.uniform(0.15, 0.6))
        r.shade(r.line(x, y, x + dx, y - dy, 0.05, 0.05), "#0c2038", 0.5)
        r.light(r.line(x + 0.07, y, x + dx + 0.07, y - dy, 0.035, 0.035), "#e8f4ff", 0.35)
    r.fill("#d8c890", r.line(0, 0.62, 7.0, 0.7, 0.025))                          # the rope round it
    for x in (0.4, 1.9, 3.1, 4.6, 6.2):
        r.fill("#c0c4c8", r.oval(x, 0.12, 0.035, 0.035))
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.25), "#3a3020", 0.6)
    p["wood"] = yd.plain(s, "wood", "#8a6a48", 0.25)
    p["pallet"] = r = ot.block(s, "pallet", 1.25, 0.16, 120)
    r.fill("#8a6a48")
    r.mottle(0.3, 0.05, 0.2)
    for x in (0.12, 0.72):
        r.fill("#1c140c", r.box(x, 0.035, x + 0.4, 0.11))
    p["pavers"] = r = ot.block(s, "pavers", 1.12, 0.56, 120)
    r.fill("#aaa598")
    r.mottle(0.2, 0.1, 0.18)
    for k in range(7):
        r.shade(r.box(0, 0.08 * k, 1.12, 0.08 * k + 0.014), "#2a2820", 0.8)
        x = 0.56 + float(r.rng.uniform(-0.05, 0.05))
        r.shade(r.box(x, 0.08 * k, x + 0.015, 0.08 * k + 0.08), "#2a2820", 0.7)
    p["slab"] = yd.plain(s, "slab", "#b4afa2", 0.25, metres=(0.56, 0.56))
    p["barrow"] = r = yd.plain(s, "barrow", st["barrow"], 0.24)
    r.shade(r.box(0, 0.86, 1.0, 0.92), "#2a1008", 0.5)
    for k in range(7):
        r.fill("#8a4a22", r.oval(float(r.rng.uniform(0, 1)), float(r.rng.uniform(0, 0.8)), 0.09, 0.05, 0.8), 0.8)
    p["tray"] = r = ot.block(s, "barrow tray", 0.68, 0.96, 90)
    r.fill(st["barrow"])
    r.fill("#1a1210", r.box(0.06, 0.06, 0.62, 0.9), 0.55)
    r.fill("#8a8272", r.oval(0.34, 0.42, 0.22, 0.26, 0.6), 0.9)                   # set mortar in the bottom
    p["steel"] = yd.plain(s, "steel", "#4a5058", 0.25, px=32)
    p["wheel"] = r = ot.block(s, "barrow wheel", 0.38, 0.38, 150)
    r.fill("#2a2c30")
    r.fill("#14161a", r.oval(0.19, 0.19, 0.19, 0.19))
    r.fill("#34363a", r.oval(0.19, 0.19, 0.14, 0.14))
    r.fill("#c0a040", r.oval(0.19, 0.19, 0.06, 0.06))
    p["board"] = r = ot.block(s, "backboard", 1.35, 0.92, 90)
    r.fill("#eceae2")
    r.mottle(0.4, 0.3, 0.12)
    r.fill("#d45526", r.box(0.44, 0.14, 0.91, 0.5))
    r.fill("#eceae2", r.box(0.485, 0.185, 0.865, 0.455))
    r.shade(r.oval(0.8, 0.52, 0.11, 0.11, 0.7), "#6a5030", 0.45)                  # ball marks
    r.shade(r.oval(0.45, 0.7, 0.1, 0.1, 0.7), "#6a5030", 0.3)
    r.drip(0.3, 0.9, 0.5, 0.05, "#7a4a20", 0.5)
    for x0, y0, x1, y1 in ((0, 0, 1.35, 0.04), (0, 0.88, 1.35, 0.92), (0, 0, 0.04, 0.92), (1.31, 0, 1.35, 0.92)):
        r.fill("#4a5058", r.box(x0, y0, x1, y1))
    p["net"] = r = ot.block(s, "net", 1.5, 0.38, 100)
    r.fill("#3a3c40")
    x = 0.0
    while x < 1.5:
        r.fill("#e4e2d8", r.line(x, 0, x + 0.12, 0.32, 0.018))
        r.fill("#e4e2d8", r.line(x + 0.12, 0, x, 0.32, 0.018))
        x += 0.12
    r.fill("#d45526", r.box(0, 0.31, 1.5, 0.38))
    p["soil"] = r = ot.block(s, "soil", 5.4, 1.35, 60)
    yd.earth(r, "#6e5238")
    for x in (-0.6, 0.15, 0.95, 1.65):
        r.shade(r.oval(x + 1.2, 0.67, 0.3, 0.3, 0.7), "#2a1c10", 0.6)
    r.light(r.noise(0.08, 0.08) ** 4, "#c8a070", 0.5)
    p["dug"] = r = ot.block(s, "dug dirt", 2.6, 0.7, 70)
    yd.earth(r, "#7a5a3c")
    p["plant"] = r = ot.block(s, "plant", 0.5, 0.56, 130)
    yd.leaves(r, "#4a7c3a", 16, big=0.06)
    for k in range(14):
        x, y = float(r.rng.uniform(0.04, 0.46)), float(r.rng.uniform(0.3, 0.52))
        r.fill(st["flower"], r.oval(x, y, 0.045, 0.04))
        r.fill("#7a4a18", r.oval(x, y, 0.014, 0.012))
    p["stone"] = yd.plain(s, "edge stone", "#a8a296", 0.3, metres=(0.45, 0.16))
    p["barrel"] = r = ot.block(s, "barrel", 2.1, 1.0, 64)
    r.fill(st["barrel"])
    r.mottle(0.6, 0.4, 0.2)
    for y in (0.14, 0.5, 0.86):
        r.shade(r.box(0, y - 0.04, 2.1, y), "#101820", 0.55)
        r.light(r.box(0, y, 2.1, y + 0.03), alpha=0.35)
    r.drip(0.5, 0.86, 0.5, 0.06, "#4a3420", 0.6)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.3), "#4a3a28", 0.6)
    p["lid"] = r = ot.block(s, "barrel lid", 0.68, 0.68, 100)
    r.fill("#2c3338")
    r.light(r.oval(0.34, 0.34, 0.3, 0.3), alpha=0.18)
    r.fill("#3ec9b8", r.box(0.26, 0.28, 0.42, 0.4))
    return p


TARP_BASE = ((-5.4, -0.05, 2.15), (-3.9, -0.05, 2.3), (-2.85, -0.05, 2.05), (-2.95, -0.05, 0.85), (-3.95, -0.05, 0.6), (-5.45, -0.05, 0.6))
TARP_TOP = ((-4.95, 0.98, 1.75), (-3.95, 1.18, 1.7), (-3.15, 0.46, 1.75), (-3.2, 0.5, 1.15), (-4.05, 0.86, 1.02), (-5.05, 0.9, 1.0))


def model(t, p, st, far):
    yd.ground(t, p["soil"], -1.2, 4.2, -3.43, -2.08)
    wx, wz = -2.35, 0.1
    pole = (HX, HZ)
    if far:
        yd.heap(t, p["tarp"], [TARP_BASE[i] for i in (0, 2, 3, 5)], [TARP_TOP[i] for i in (0, 2, 3, 5)])
        t.box((-4.6, 0.36, -0.85), (1.2, 0.72, 1.02), p["pavers"], sides="SEWU", per={"U": p["slab"]})
        yd.quad(t, p["barrow"], [(wx, 0.2, wz + 0.5), (wx, 0.2, wz - 0.55), (wx, 0.73, wz - 0.55), (wx, 0.73, wz + 0.5)], both=True)
        yd.quad(t, p["steel"], [(HX - 0.08, 0, HZ), (HX + 0.08, 0, HZ), (HX + 0.08, 3.5, HZ), (HX - 0.08, 3.5, HZ)], both=True)
        yd.quad(t, p["board"], [(HX + 0.68, 2.99, HZ - 0.66), (HX - 0.68, 2.99, HZ - 0.66), (HX - 0.68, 3.91, HZ - 0.66),
                                (HX + 0.68, 3.91, HZ - 0.66)], both=True)
        yd.quad(t, p["plant"], [(-0.8, 0.02, -2.75), (1.9, 0.02, -2.75), (1.9, 0.5, -2.75), (-0.8, 0.5, -2.75)], both=True)
        t.box((-5.4, 0.5, -3.6), (0.6, 1.0, 0.6), p["barrel"], sides="S")
        return
    yd.heap(t, p["tarp"], TARP_BASE, TARP_TOP)
    t.box((-4.6, 0.08, -0.85), (1.25, 0.16, 1.1), p["pallet"], sides="SNEWU", per={"U": p["wood"]})
    t.box((-4.6, 0.44, -0.85), (1.12, 0.56, 0.96), p["pavers"], sides="SNEWU", per={"U": p["slab"]})
    t.box((-4.85, 0.84, -0.92), (0.56, 0.24, 0.56), p["pavers"], sides="SNEWU", per={"U": p["slab"]})
    ring = lambda w, z0, z1, y0, y1: [(wx - w, y0, wz + z1), (wx + w, y0, wz + z1), (wx + w, y1, wz + z0), (wx - w, y1, wz + z0)]
    low, high = ring(0.24, -0.3, 0.36, 0.38, 0.38), ring(0.36, -0.52, 0.5, 0.72, 0.72)
    yd.heap(t, p["barrow"], low, high, lid=False)
    yd.quad(t, p["tray"], high)
    for dx in (-0.24, 0.24):
        yd.beam(t, p["wood"], (wx + dx, 0.34, wz - 0.55), (wx + dx, 0.56, wz + 0.78), 0.05)
        yd.quad(t, p["steel"], [(wx + dx - 0.025, 0, wz + 0.28), (wx + dx + 0.025, 0, wz + 0.28), (wx + dx + 0.025, 0.42, wz + 0.28),
                                (wx + dx - 0.025, 0.42, wz + 0.28)], both=True)
    yd.quad(t, p["wheel"], [(wx, 0.0, wz - 0.37), (wx, 0.0, wz - 0.75), (wx, 0.38, wz - 0.75), (wx, 0.38, wz - 0.37)], both=True)
    yd.beam(t, p["steel"], (pole[0], -0.05, pole[1]), (pole[0], 3.52, pole[1]), 0.14)
    yd.beam(t, p["steel"], (HX, 3.3, HZ), (HX, 3.3, HZ - 0.62), 0.1)
    yd.quad(t, p["board"], [(HX + 0.68, 2.99, HZ - 0.66), (HX - 0.68, 2.99, HZ - 0.66), (HX - 0.68, 3.91, HZ - 0.66),
                            (HX + 0.68, 3.91, HZ - 0.66)], both=True)
    n, cz, net = 6, HZ - 0.93, p["net"]                                           # the rim and its net, one band
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        at = lambda c, rad, y: (HX + rad * math.sin(c), y, cz + rad * math.cos(c))
        yd.quad(t, net, [at(a, 0.15, 2.7), at(b, 0.15, 2.7), at(b, 0.25, 3.08), at(a, 0.25, 3.08)],
                [(net.mw * i / n, 0), (net.mw * (i + 1) / n, 0), (net.mw * (i + 1) / n, net.mh), (net.mw * i / n, net.mh)], both=True)
    yd.heap(t, p["dug"], ((2.45, 0.0, -2.35), (3.95, 0.0, -2.42), (3.85, 0.0, -3.35), (2.55, 0.0, -3.3)),
            ((2.9, 0.3, -2.72), (3.45, 0.34, -2.75), (3.4, 0.28, -2.98), (2.95, 0.26, -2.95)))
    for x, h in PLANTS:
        for dx, dz in ((0.25, 0.07), (-0.07, 0.25)):
            yd.quad(t, p["plant"], [(x - dx, 0.0, -2.75 - dz), (x + dx, 0.0, -2.75 + dz), (x + dx, h, -2.75 + dz),
                                    (x - dx, h, -2.75 - dz)], both=True)
    for sx, turn in ((-0.9, 0.03), (-0.1, -0.02), (0.7, 0.04), (1.5, -0.05)):
        t.box((sx, 0.08, -2.02 + turn), (0.45, 0.16, 0.16), p["stone"], sides="SNU")
    yd.beam(t, p["wood"], (3.06, 0.3, -2.7), (3.22, 1.36, -2.62), 0.05, ends=True)   # the shovel, stuck in the dirt
    yd.quad(t, p["steel"], [(2.93, 0.14, -2.71), (3.17, 0.12, -2.71), (3.2, 0.42, -2.69), (2.96, 0.44, -2.69)], both=True)
    yd.sh.round_wall(t, p["barrel"], -5.4, -3.6, 0.34, -0.04, 0.96, 8)
    yd.disc(t, p["lid"], -5.4, -3.6, 0.34, 0.96, 8)


ot.build(__file__, "kit_backyard_wide_b", {
    "": dict(seed=553, tarp="#2f659a", barrow="#a83c2e", flower="#e0ac34", barrel="#38627e"),
    "_b": dict(seed=577, tarp="#54764a", barrow="#3f6a92", flower="#c05888", barrel="#8a5432"),
}, paint, model, "Wide back yard with junk under a tarp, pavers on a pallet, a wheelbarrow, a basketball hoop on a pole, a "
    "flower bed half planted with the shovel in it, and a rain barrel (13.0 x 9.0 m, house side -Z, alley +Z, no grass).",
    solid_shape=False)
