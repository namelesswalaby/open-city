"""The wide back yard A, painted: a patio with its table, chairs and grill, a trampoline and the mower robot's dock, in two
color versions.

Run with:  python3 art/build.py kit_backyard_wide_a_painted
Today's size (art/kit_backyard_wide_a.py), on art/lib/oc_yard.py. The yard that hosts: four chairs pushed back as the
people left them, supper things still on the table, grease under the grill. No solid shape.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

TX, TZ, RX, RZ, RAD = -0.5, -2.5, 3.3, 1.6, 1.92


def paint(s, st):
    p = {}
    p["patio"] = r = ot.block(s, "patio", 7.0, 3.2, 72)
    r.fill("#b2ada0")
    r.mottle(1.6, 1.2, 0.16)
    r.mottle(0.08, 0.08, 0.08)
    for x in (1.75, 3.5, 5.25):
        r.shade(r.box(x, 0, x + 0.025, 3.2), "#3a3830", 0.7)
    r.shade(r.box(0, 1.58, 7.0, 1.61), "#3a3830", 0.7)
    r.shade(r.line(4.1, 0.1, 4.9, 1.5, 0.015), "#3a3830", 0.6)
    r.shade(r.oval(0.95, 1.4, 0.55, 0.4, 0.8), "#4a3a20", 0.6)                    # grease under the grill
    r.shade(r.oval(3.5, 1.5, 1.2, 1.0, 0.9), "#6a5a40", 0.2)
    for k in range(14):
        r.fill("#6f7a34", r.oval(float(r.rng.uniform(0, 7)), float(r.rng.choice((0.02, 1.6, 3.18))), 0.07, 0.035), 0.9)
    p["table"] = r = ot.block(s, "table top", 1.35, 1.35, 120)
    r.fill(st["table"])
    r.mottle(0.4, 0.4, 0.1)
    r.shade(r.box(0, 0, 1.35, 0.05), "#6a6254", 0.5)
    r.fill("#f2efe6", r.oval(0.4, 0.9, 0.18, 0.18))
    r.fill("#a8482c", r.oval(0.43, 0.9, 0.09, 0.06))
    r.fill("#f2efe6", r.oval(0.95, 0.42, 0.18, 0.18))
    r.fill("#b8322c", r.oval(0.95, 1.0, 0.07, 0.07))
    r.fill("#c8d0d4", r.oval(0.95, 1.0, 0.03, 0.03))
    r.fill("#d8b030", r.oval(0.55, 0.45, 0.05, 0.05))
    r.fill("#3a3c40", r.oval(0.68, 0.68, 0.04, 0.04))                             # the umbrella's hole, and no umbrella
    p["leg"] = yd.plain(s, "table leg", "#8c949c", 0.2, px=32)
    p["seat"] = r = ot.block(s, "chair seat", 0.5, 0.45, 110)
    r.fill(st["chair"])
    r.mottle(0.2, 0.2, 0.16)
    r.fill("#2a2e30", r.box(0.05, 0.0, 0.45, 0.3))                                # under the seat, between the legs
    for x in (0.04, 0.42):
        r.fill("#8c949c", r.box(x, 0, x + 0.04, 0.38))
    r.fill(st["chair"], r.box(0, 0.33, 0.5, 0.45))
    p["cushion"] = yd.plain(s, "cushion", st["cushion"], 0.2, metres=(0.5, 0.5))
    p["back"] = r = ot.block(s, "chair back", 0.48, 0.5, 120)
    r.fill(st["chair"])
    r.mottle(0.2, 0.2, 0.14)
    for x in (0.09, 0.2, 0.31):
        r.shade(r.box(x, 0.07, x + 0.06, 0.37, 0.02), "#1a2420", 0.55)
    r.light(r.box(0, 0.43, 0.48, 0.5), alpha=0.3)
    p["grill"] = r = ot.block(s, "grill", 1.05, 0.48, 120)
    r.fill(st["grill"])
    r.mottle(0.3, 0.2, 0.18)
    r.shade(r.box(0, 0.2, 1.05, 0.225), "#000000", 0.8)
    r.fill("#c8ccd0", r.box(0.2, 0.31, 0.85, 0.35))
    r.fill("#e8e4d0", r.oval(0.52, 0.41, 0.045, 0.045))
    r.shade(r.noise(0.05, 0.3) * r.box(0, 0, 1.05, 0.2), "#3a2008", 0.6)
    p["cart"] = r = ot.block(s, "grill cart", 0.92, 0.62, 100)
    r.fill("#8c949a")
    r.mottle(0.3, 0.2, 0.16)
    for x in (0.08, 0.5):
        r.raised(x, 0.1, x + 0.34, 0.55, 0.015, sunk=True)
        r.fill("#2a2c30", r.box(x + 0.12, 0.44, x + 0.22, 0.47))
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.2), "#3a2c1c", 0.6)
    p["mat"] = r = ot.block(s, "trampoline mat", 3.9, 3.9, 72)
    r.fill(st["pad"])
    r.mottle(0.8, 0.8, 0.14)
    r.shade(r.oval(1.95, 1.95, 1.66, 1.66), "#000000", 0.35)
    r.fill("#24272c", r.oval(1.95, 1.95, 1.56, 1.56))
    r.light(r.oval(1.95, 1.95, 0.8, 0.8, 0.9), "#8a909a", 0.25)
    r.light(r.noise(0.05, 0.05) ** 5 * r.oval(1.95, 1.95, 1.5, 1.5), "#9aa0a8", 0.4)
    for k in range(12):
        a = math.tau * k / 12
        r.shade(r.line(1.95 + 1.66 * math.sin(a), 1.95 + 1.66 * math.cos(a), 1.95 + 1.95 * math.sin(a), 1.95 + 1.95 * math.cos(a), 0.025), "#101820", 0.5)
    for k in range(9):
        r.fill(("#a8702c", "#7a5a28")[k % 2], r.oval(float(r.rng.uniform(1.0, 2.9)), float(r.rng.uniform(1.0, 2.9)), 0.05, 0.035))
    p["pad"] = r = ot.block(s, "trampoline skirt", 12.0, 0.14, 40)
    r.fill(st["pad"])
    r.mottle(1.0, 0.2, 0.2)
    r.shade(r.box(0, 0, 12.0, 0.04), "#101820", 0.5)
    p["pole"] = yd.plain(s, "trampoline pole", "#99a1a9", 0.22, px=32)
    p["net"] = yd.plain(s, "net cord", "#3a4046", 0.15, px=24)
    p["dock"] = yd.plain(s, "dock", "#3b4046", 0.2)
    p["mower"] = r = ot.block(s, "mower", 0.54, 0.5, 150)
    r.fill("#54904e")
    r.mottle(0.15, 0.15, 0.14)
    r.fill("#1e2a22", r.box(0.1, 0.1, 0.44, 0.32))
    r.fill("#e0e4d8", r.box(0.2, 0.37, 0.34, 0.43))
    r.fill("#d8602c", r.oval(0.45, 0.41, 0.035, 0.035))
    return p


def tramp(t, p, sides, far):
    sh.round_wall(t, p["pad"], RX, RZ, RAD, 0.76, 0.9, sides)
    yd.disc(t, p["mat"], RX, RZ, RAD, 0.89, sides)


def chairs(st):
    """(middle x, z, which way its back is from the middle x, z, and how far it sits askew)"""
    return ((TX - 0.98, TZ + 0.08, -1, 0, 0.07), (TX + 1.02, TZ - 0.1, 1, 0, -0.05),
            (TX - 0.06, TZ - 0.95, 0, -1, 0.06), (TX + 0.14, TZ + 1.02, 0, 1, -0.08))


def model(t, p, st, far):
    yd.ground(t, p["patio"], -4.5, 2.5, -4.2, -1.0, 0.05)
    if far:
        tramp(t, p, 6, True)
        for i in (0, 2, 4):
            a = math.tau * i / 6
            x, z = RX + math.cos(a) * RAD, RZ + math.sin(a) * RAD
            yd.quad(t, p["pole"], [(x - 0.05, 0, z), (x + 0.05, 0, z), (x + 0.05, 2.65, z), (x - 0.05, 2.65, z)], both=True)
        t.box((TX, 0.39, TZ), (1.35, 0.76, 1.35), p["cart"], sides="U", per={"U": p["table"]})
        yd.quad(t, p["cart"], [(TX - 0.3, 0, TZ), (TX + 0.3, 0, TZ), (TX + 0.3, 0.76, TZ), (TX - 0.3, 0.76, TZ)])
        t.box((-3.55, 0.6, -2.45), (1.05, 1.16, 0.56), p["grill"], sides="SE")
        return
    t.box((TX, 0.74, TZ), (1.35, 0.06, 1.35), p["leg"], sides="SNEWU", per={"U": p["table"]})
    yd.beam(t, p["leg"], (TX, 0.08, TZ), (TX, 0.72, TZ), 0.12)
    for x, z, sx, sz, askew in chairs(st):
        t.box((x, 0.29, z), (0.5, 0.4, 0.5), p["seat"], sides="SNEWU", per={"U": p["cushion"]})
        bx, bz = x + sx * 0.25, z + sz * 0.25
        ax, az = abs(sz) * 0.24 + sx * askew, abs(sx) * 0.24 + sz * askew
        yd.quad(t, p["back"], [(bx - ax, 0.47, bz - az), (bx + ax, 0.47, bz + az), (bx + ax + sx * 0.08, 0.98, bz + az + sz * 0.08),
                               (bx - ax + sx * 0.08, 0.98, bz - az + sz * 0.08)], both=True)
    gx, gz = -3.55, -2.45
    t.box((gx, 0.92, gz), (1.05, 0.48, 0.56), p["grill"], sides="SNEWU")
    t.box((gx, 0.39, gz), (0.92, 0.62, 0.46), p["cart"], sides="SNEW")
    yd.beam(t, p["net"], (gx + 0.38, 1.14, gz - 0.15), (gx + 0.38, 1.46, gz - 0.15), 0.08)
    tramp(t, p, 10, False)
    at = [(RX + math.cos(math.tau * i / 6) * RAD, RZ + math.sin(math.tau * i / 6) * RAD) for i in range(6)]
    for i, (x, z) in enumerate(at):
        yd.beam(t, p["pole"], (x, -0.05, z), (x, 2.65, z), 0.06)
        nx, nz = at[(i + 1) % 6]
        for y, thick in ((2.62, 0.045), (1.75, 0.032)):                           # the net's two cords, see-through between
            yd.quad(t, p["net"], [(x, y - thick / 2, z), (nx, y - thick / 2, nz), (nx, y + thick / 2, nz), (x, y + thick / 2, z)], both=True)
    t.box((-5.5, 0.04, -3.3), (0.88, 0.08, 0.78), p["dock"], sides="U")
    t.box((-5.5, 0.22, -3.62), (0.7, 0.36, 0.12), p["dock"], sides="SNEWU")
    t.box((-5.5, 0.17, -3.22), (0.54, 0.2, 0.5), p["mower"], sides="SNEWU")


ot.build(__file__, "kit_backyard_wide_a", {
    "": dict(seed=553, table="#d4cfc4", chair="#47695c", cushion="#c8603c", grill="#2a2d32", pad="#3a6c9e"),
    "_b": dict(seed=573, table="#8c9aa2", chair="#d8d2c2", cushion="#3f6a96", grill="#8a2c24", pad="#4c8a4a"),
}, paint, model, "Wide back yard with a patio, table and four chairs, a grill, a trampoline with its net as poles and two "
    "cords, and a mower robot on its dock (13.0 x 9.0 m, house side -Z, alley +Z, no grass).", solid_shape=False)
