"""The county fair food stand, painted: red and cream boards, the back door, the fryer corner and the roof tin are pictures.

Run with:  python3 art/build.py kit_fair_stand_painted
Today's shape and solid (art/kit_fair_stand.py), on art/lib/oc_trade.py. Open for the evening: a basket down in the fryer,
mustard and ketchup on the shelf, the cook's apron and paper hat on their hook, bulbs lit under the flap. Menu board blank.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits

RED, CREAM, ROOF, STEEL, INNER, PINE = "#a83a30", "#ece3cc", "#46684c", "#58606a", "#6a5a46", "#c9a56b"
W, E, N, S, T, HF, HB = -2.5, 2.5, -1.5, 1.5, 0.14, 2.85, 2.40


def boards(r, high):
    r.fill(RED)
    r.mottle(0.5, 1.2, 0.09)
    k = 0.0
    while k < r.mw:
        r.shade(r.box(k, 0, k + 0.028, high), "#3a100c", 0.65)
        r.fill("#c8584a", r.box(k + 0.028, 0, k + 0.05, high), 0.7)
        k += 0.25
    r.fill("#d8c8a8", r.noise(0.07, 0.3, 2) > 0.73, 0.3)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.8)) * r.noise(0.4, 0.3), "#6a4a2c", 0.8)


def trim(r):
    r.fill(CREAM, r.box(0, 0, 0.12, r.mh) + r.box(r.mw - 0.12, 0, r.mw, r.mh))


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "front", 5.0, HF, 72)
    boards(r, HF)
    trim(r)
    r.fill(CREAM, r.box(0.5, 0.92, 4.5, 2.34))
    r.shade(r.box(0.5, 0.82, 4.5, 0.92), "#4a1810", 0.5)
    for k in range(9):                                                            # a painted valance under the counter
        x = 0.55 + k * 0.45
        r.fill(CREAM, r.oval(x + 0.2, 0.62, 0.2, 0.16) * r.box(x, 0, x + 0.45, 0.62))
    r.fill(CREAM, r.box(0.5, 0.6, 4.5, 0.72))
    for x, y in ((1.1, 0.35), (3.7, 0.22)):
        r.shade(r.oval(x, y, 0.3, 0.18, 0.8) * r.noise(0.1, 0.1), "#3a2410", 0.6)
    for name, L in (("west", 3.0), ("east", 3.0)):
        p[name] = r = ot.block(s, name + " side", L, HF, 56)
        boards(r, HF)
        trim(r)
        x = 0.7 if name == "west" else 1.5
        r.fill("#efe9da", r.box(x, 1.2, x + 0.7, 2.05))                            # a bill pasted up, faded past reading
        r.fill("#c8a23f", r.oval(x + 0.35, 1.78, 0.22, 0.16))
        for k in range(4):
            r.shade(r.box(x + 0.1, 1.27 + 0.09 * k, x + 0.6 - 0.08 * (k % 2), 1.3 + 0.09 * k), "#4a3a30", 0.6)
        r.shade(r.box(x, 1.2, x + 0.7, 2.05) * r.noise(0.25, 0.25), "#8a6a4a", 0.45)
    p["back"] = r = ot.block(s, "back", 5.0, HB, 56)
    boards(r, HB)
    trim(r)
    x = 2.5 + 1.35                                                                # seen from behind: x = -1.35 is on the right
    r.fill(CREAM, r.box(x - 0.55, 0.14, x + 0.55, 2.22))
    op.door(r, x - 0.47, 0.16, x + 0.47, 2.14, "#6e3828", glass=False)
    r.fill("#8d959c", r.box(0.7, 0.3, 1.6, 1.0))                                  # the gas cabinet and its pipe
    r.raised(0.7, 0.3, 1.6, 1.0, 0.05)
    r.fill("#3a3e42", r.line(1.6, 0.8, 2.4, 0.8, 0.05))
    r.drip(1.0, 0.3, 0.3, 0.2, "#4a3420", 0.6)

    p["trim"] = r = ot.strip(s, "cream wood", 8.0, 0.24, 64)
    r.fill(CREAM)
    r.mottle(1.0, 0.08, 0.1)
    r.shade(r.noise(0.3, 0.08) > 0.68, "#8a6a40", 0.35)
    p["counter"] = r = ot.block(s, "counter top", 4.1, 0.54, 72)
    r.fill(PINE)
    r.mottle(0.8, 0.07, 0.18)
    r.shade(r.box(0, 0.26, 4.1, 0.28), "#4a3014", 0.6)
    for _ in range(12):
        x, y = float(r.rng.uniform(0.2, 3.9)), float(r.rng.uniform(0.08, 0.46))
        r.shade(r.oval(x, y, 0.07, 0.055) - r.oval(x, y, 0.045, 0.035), "#7a4a20", 0.55)
    r.fill("#e8e4d8", r.box(3.3, 0.12, 3.6, 0.4))
    p["flap"] = r = ot.block(s, "flap top", 3.9, 1.2, 40)
    boards(r, 1.2)
    p["under"] = r = ot.block(s, "flap underside", 3.9, 1.2, 56)
    for k in range(10):
        r.fill(CREAM if k % 2 else "#c0453a", r.box(0.39 * k, 0, 0.39 * (k + 1), 1.2))
    r.mottle(0.6, 0.5, 0.07)
    r.fill("#2a241c", r.box(0, 0.19, 3.9, 0.205))
    for k in range(9):
        x = 0.3 + 0.41 * k
        r.fill("#fff0b0", r.oval(x, 0.14, 0.055, 0.06))
        r.light(r.oval(x, 0.14, 0.16, 0.16, 0.9), "#ffe080", 0.55)
        op.glows(r, x - 0.07, 0.06, x + 0.07, 0.22)
    p["roof"] = r = ot.block(s, "tin roof", 5.6, 3.75, 40)
    r.fill(ROOF)
    r.mottle(1.6, 1.2, 0.1, warm=False)
    for k in range(29):
        r.fill("#6a8c6a", r.box(0.2 * k, 0, 0.2 * k + 0.05, 3.75), 0.8)
        r.shade(r.box(0.2 * k + 0.11, 0, 0.2 * k + 0.17, 3.75), "#14241a", 0.55)
    r.shade(r.box(0, 1.8, 5.6, 1.85), "#14241a", 0.6)
    for _ in range(9):
        r.drip(float(r.rng.uniform(0.2, 5.4)), float(r.rng.uniform(1.0, 3.7)), float(r.rng.uniform(0.4, 1.4)), float(r.rng.uniform(0.07, 0.18)), "#8a4a28", 0.6)
    p["sign"] = r = ot.block(s, "menu board", 4.4, 0.88, 70)
    r.fill(CREAM)
    r.fill(RED, r.box(0.08, 0.08, 4.32, 0.8))
    r.fill("#f0e8d4", r.box(0.17, 0.11, 4.23, 0.77))
    r.mottle(0.8, 0.3, 0.07)
    for x in (0.32, 4.08):
        r.fill("#e0a83a", r.oval(x, 0.44, 0.09, 0.14))
    r.shade(r.box(0.17, 0.11, 4.23, 0.26) * r.noise(0.5, 0.1), "#8a7a54", 0.6)
    for x in (0.9, 2.7, 3.8):
        r.drip(x, 0.77, 0.4, 0.06, "#8a5a38", 0.35)

    # inside
    p["in wall"] = r = ot.block(s, "inside boards", 4.72, HF, 56)
    r.fill("#b59a70")
    r.mottle(0.6, 1.4, 0.12)
    for k in range(19):
        r.shade(r.box(0.25 * k, 0, 0.25 * k + 0.025, HF), "#3a2410", 0.55)
    r.fill(PINE, r.box(0.2, 1.72, 2.6, 1.8))                                      # shelf of bottles, cups and buns
    for k in range(5):
        x = 0.35 + 0.2 * k
        c = "#c8982c" if k % 2 else "#b5332a"
        r.fill(c, r.box(x, 1.8, x + 0.12, 2.04) + r.box(x + 0.035, 2.04, x + 0.085, 2.12))
    for k in range(3):
        r.fill("#efe9da", r.box(1.55 + 0.3 * k, 1.8, 1.75 + 0.3 * k, 2.1))
        r.fill("#b5332a", r.box(1.55 + 0.3 * k, 1.91, 1.75 + 0.3 * k, 1.97))
    x = 3.45                                                                       # apron and paper hat on their hook
    r.fill("#e8e4da", r.poly([(x - 0.32, 0.85), (x + 0.32, 0.85), (x + 0.22, 1.55), (x + 0.1, 1.85), (x - 0.1, 1.85), (x - 0.22, 1.55)]))
    r.shade(r.oval(x + 0.05, 1.2, 0.12, 0.1, 0.6), "#8a6a30", 0.6)
    r.fill("#f4f0e6", r.poly([(x + 0.4, 1.9), (x + 0.82, 1.9), (x + 0.61, 2.14)]))
    r.fill("#b5332a", r.box(x + 0.4, 1.9, x + 0.82, 1.94))
    p["in floor"] = r = ot.block(s, "inside floor", 4.72, 2.72, 30)
    r.fill(INNER)
    r.mottle(0.8, 0.8, 0.14)
    for k in range(16):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.02, 2.72), "#241a0c", 0.6)
    p["steel"] = r = ot.flat(s, "steel", STEEL, 0.18)
    p["fryer"] = r = ot.block(s, "fryer top", 1.1, 0.72, 70)
    r.fill("#8d959e")
    for x in (0.08, 0.58):
        r.fill("#3a2a10", r.box(x, 0.1, x + 0.42, 0.62))
        r.fill("#c88a24", r.box(x + 0.05, 0.15, x + 0.37, 0.57))
        for k in range(3):
            r.fill("#e8b858", r.line(x + 0.1, 0.24 + 0.11 * k, x + 0.32, 0.2 + 0.11 * k, 0.055))
    p["cooler"] = r = ot.block(s, "drink cooler", 0.95, 1.45, 64)
    r.fill("#dcdcd6")
    r.fill("#24343c", r.box(0.09, 0.25, 0.86, 1.22))
    for j in range(3):
        y = 0.32 + 0.3 * j
        r.fill("#9aa4a8", r.box(0.09, y - 0.03, 0.86, y))
        for k in range(5):
            r.fill(("#c23a2e", "#e0a830", "#3a8a4a")[(j + k) % 3], r.box(0.13 + 0.145 * k, y, 0.23 + 0.145 * k, y + 0.2))
    r.light(r.line(0.15, 0.4, 0.55, 1.15, 0.1, 0.05), "#cfe6e6", 0.35)
    r.fill("#b5332a", r.box(0.09, 1.27, 0.86, 1.39))
    op.glows(r, 0.09, 0.25, 0.86, 1.22)
    p["dark"] = r = ot.flat(s, "under counter", "#4a3a2a", 0.2)
    return p


def roof_y(z, top):
    """The shed roof's two faces: today's slab."""
    a, b = (HB + 0.10, HF + 0.12) if top else (HB - 0.04, HF - 0.02)
    return a + (b - a) * (z - (N - 0.3)) / (S + 0.45 - (N - 0.3))


def outside(t, p, far):
    u_front = lambda x: x - W
    holes = [] if far else [(0.0, 3.8, 1.02, 2.22)]
    t.wall("south", S, W, E, 0.0, HF, p["front"], holes)
    t.face("north", W, E, 0.0, HB, N, p["back"], whole=True)
    for way, x, r in (("west", W, p["west"]), ("east", E, p["east"])):
        pts = [(x, 0, N), (x, 0, S), (x, HF, S), (x, HB, N)]
        at = [(0, 0), (3.0, 0), (3.0, HF), (0, HB)]
        if way == "east":
            pts, at = [(x, 0, S), (x, 0, N), (x, HB, N), (x, HF, S)], [(0, 0), (3.0, 0), (3.0, HB), (0, HF)]
        sh.shape(t, r, pts, at)
    za, zb, xa, xb = N - 0.3, S + 0.45, W - 0.3, E + 0.3
    yl, yh = roof_y(za, True), roof_y(zb, True)
    sh.shape(t, p["roof"], [(xa, yh, zb), (xb, yh, zb), (xb, yl, za), (xa, yl, za)], [(0, 0), (5.6, 0), (5.6, 3.75), (0, 3.75)])
    bl, bh = roof_y(za, False), roof_y(zb, False)
    bits.quad(t, p["trim"], (xa, bh, zb), (xb, bh, zb), (xb, yh, zb), (xa, yh, zb))
    bits.quad(t, p["trim"], (xb, bl, za), (xa, bl, za), (xa, yl, za), (xb, yl, za))
    bits.quad(t, p["trim"], (xa, bl, za), (xa, bh, zb), (xa, yh, zb), (xa, yl, za))
    bits.quad(t, p["trim"], (xb, bh, zb), (xb, bl, za), (xb, yl, za), (xb, yh, zb))
    t.box((0.0, 3.25, S + 0.08), (4.40, 0.88, 0.12), p["trim"], sides="SNU" if far else "SNEWUD", per={"S": p["sign"]})
    # the flap: propped a little above level
    z2 = S + 1.18
    sh.shape(t, p["flap"], [(-1.95, 2.28, S), (-1.95, 2.44, z2), (1.95, 2.44, z2), (1.95, 2.28, S)], [(0, 0), (0, 1.2), (3.9, 1.2), (3.9, 0)])
    sh.shape(t, p["under"], [(-1.95, 2.22, S), (1.95, 2.22, S), (1.95, 2.38, z2), (-1.95, 2.38, z2)], [(0, 1.2), (3.9, 1.2), (3.9, 0), (0, 0)], 1.0)
    for px in (-1.85, 1.85):
        bits.beam(t, p["trim"], (px, 1.08, S + 0.05), (px, 2.38, S + 1.05), 0.05)
    t.box((0.0, 1.02, S + 0.24), (4.10, 0.08, 0.54), p["trim"], sides="SEWUD", per={"U": p["counter"]})
    if far:
        return
    sh.shape(t, p["roof"], [(xa, bl, za), (xb, bl, za), (xb, bh, zb), (xa, bh, zb)], [(0, 0), (5.6, 0), (5.6, 3.75), (0, 3.75)], 0.6)
    bits.quad(t, p["trim"], (-1.95, 2.38, z2), (1.95, 2.38, z2), (1.95, 2.44, z2), (-1.95, 2.44, z2))
    for x, flip in ((-1.95, False), (1.95, True)):
        q = [(x, 2.22, S), (x, 2.38, z2), (x, 2.44, z2), (x, 2.28, S)]
        if flip:
            q = [q[1], q[0], q[3], q[2]]
        bits.quad(t, p["trim"], *q)
    for bx in (-1.65, 0.0, 1.65):
        bits.beam(t, p["trim"], (bx, 0.55, S), (bx, 0.98, S + 0.44), 0.06)
    # the window's depth
    for side, x in (("east", -1.9), ("west", 1.9)):
        t.face(side, S - T, S, 1.02, 2.22, x, p["trim"], whole=True, ground=False)
    t.flat_up(-1.9, 1.9, S - T, S, 2.22, p["trim"], down=True, whole=True)
    t.flat_up(-1.9, 1.9, S - T, S, 1.02, p["trim"], whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    t.flat_up(a, b, c, d, 0.16, p["in floor"], whole=True)
    t.face("south", a, b, 0.16, HB, c, p["in wall"].cut(0, 0, 4.72, HB), whole=True)
    t.wall("north", d, a, b, 0.16, HB, p["in wall"].cut(0, 0, 4.72, HB), [(0.0, 3.8, 1.02, 2.22)])
    for way, x in (("east", a), ("west", b)):
        pts = [(x, 0.16, d), (x, 0.16, c), (x, HB - 0.03, c), (x, HF - 0.02, d)]
        at = [(0, 0), (2.72, 0), (2.72, HB), (0, HF)]
        if way == "west":
            pts, at = [(x, 0.16, c), (x, 0.16, d), (x, HF - 0.02, d), (x, HB - 0.03, c)], [(0, 0), (2.72, 0), (2.72, HF), (0, HB)]
        sh.shape(t, p["in wall"], pts, at)
    t.box((0.0, 0.56, -0.75), (4.40, 0.85, 0.85), p["dark"], sides="SEWU", per={"U": p["steel"]})
    t.box((-1.15, 1.25, -0.75), (1.10, 0.72, 0.72), p["steel"], sides="SNEWU", per={"U": p["fryer"]})
    t.box((1.25, 1.70, -0.75), (0.95, 1.45, 0.72), p["steel"], sides="SEWU", per={"S": p["cooler"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "kit_fair_stand", {"": {"seed": 227}}, paint, model,
         "The county fair food stand, painted: red boards and cream trim, the serving flap with lit bulbs, counter, fryer and drink "
         "cooler, a tin shed roof, back door and a blank menu board.")
