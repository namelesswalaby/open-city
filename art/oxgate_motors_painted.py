"""Oxgate Motors' trim on the showroom, painted: the same places and words as art/oxgate_motors.py, which has no solid shape.

Run with:  python3 art/build.py oxgate_motors_painted
The split diamond over the parapet and the free-standing SALES over the door stay real shapes: paint cannot be cut out.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter_signs as sg
import oc_trade as ot
import strokes

NAVY, BLUE, DARK, ORANGE, LAMP, ICE, STEEL, PAPER, OAK, GLASS = (
    "#122e49", "#116193", "#192535", "#ed682e", "#fff3ce", "#d4f3ff", "#98aab8", "#f2eddb", "#b78355", "#357898")


def words(r, text, cx, cy, high, wide, colour=LAMP):
    """`text` middled at cx, cy, `high` tall, squeezed if it would be wider than `wide`."""
    stretch = min(1.0, wide / (sg.width(text, "gothic") * high))
    r.fill("#08192a", sg.write(r, text, "gothic", cx + 0.02, cy - high / 2 - 0.02, high, stretch=stretch))
    r.fill(colour, sg.write(r, text, "gothic", cx, cy - high / 2, high, stretch=stretch))


def board(r, colour):
    r.fill(colour)
    r.mottle(1.2, 0.3, 0.06, warm=False)
    r.light(r.box(0, r.mh - 0.05, r.mw, r.mh), "#cfe0ff", 0.3)
    r.shade(r.box(0, 0, r.mw, 0.05), "#202830", 0.6)


def paint(s, st):
    p = {}
    r = p["fascia"] = ot.block(s, "fascia", 22.15, 1.38, 44)                     # middle at x 11.075, y .69
    r.fill(STEEL)
    r.fill(NAVY, r.box(0.05, 0.05, 22.10, 1.33))
    r.shade(r.box(0.05, 0.05, 22.10, 0.3), "#404858", 0.4)
    for side in (-1, 1):
        for i, c in enumerate((ORANGE, BLUE, ICE)):
            a, b = 11.075 + side * (9.35 + i * 0.426), 11.075 + side * (9.75 + i * 0.426)
            r.fill(c, r.poly([(a - 0.11, 0.16), (a + 0.11, 0.16), (b + 0.11, 1.22), (b - 0.11, 1.22)]))
    words(r, "OXGATE   MOTORS", 11.075, 0.685, 0.86, 17.29)
    for name, text, mw, mh, high in (("delivery", "DELIVERY", 4.63, 0.658, 0.37), ("trade in", "TRADE IN", 6.375, 0.915, 0.50), ("sales inside", "SALES", 6.375, 0.915, 0.50)):
        r = p[name] = ot.block(s, name, mw, mh, 80)
        board(r, BLUE)
        words(r, text, mw / 2, mh / 2, high, mw - 0.5)
    for n in (1, 2, 3):
        r = p["0%d" % n] = ot.block(s, "pad 0%d" % n, 1.21, 0.632, 80)
        board(r, NAVY)
        words(r, "0%d" % n, 0.605, 0.316, 0.36, 0.9)
    r = p["front desk"] = ot.block(s, "reception front", 2.56, 0.77, 80)
    board(r, NAVY)
    cx, cy, k = 1.28, 0.385, 0.49
    for i, (a, c) in enumerate((((-1, 0), (-0.12, 0.52)), ((-0.12, 0.52), (1, 0)), ((1, 0), (0.12, -0.52)), ((0.12, -0.52), (-1, 0)))):
        r.fill(ICE if i < 2 else ORANGE, r.line(cx + a[0] * k, cy + a[1] * k, cx + c[0] * k, cy + c[1] * k, 0.066))
    r.fill(LAMP, r.box(cx - 0.21, cy - 0.03, cx + 0.21, cy + 0.03))
    r = p["mat"] = ot.block(s, "floor mat", 2.34, 1.62, 40)
    r.fill(NAVY)
    r.mottle(0.3, 0.3, 0.1, warm=False)
    for x in (0.10, 2.24):
        r.fill(ORANGE, r.box(x - 0.018, 0.01, x + 0.018, 1.61))
    r = p["jamb"] = ot.block(s, "jamb", 0.20, 3.5, 40)
    r.fill(NAVY)
    r.fill(ICE, r.box(0.07, 0.17, 0.13, 3.40))
    r.fill(STEEL, r.box(0, 0, 0.20, 0.32))
    r = p["screen"] = ot.block(s, "screen", 0.637, 0.391, 80)
    r.fill(DARK)
    r.fill(GLASS, r.box(0.03, 0.03, 0.61, 0.36))
    for j in range(4):
        r.light(r.box(0.08, 0.08 + 0.07 * j, 0.08 + r.rng.uniform(0.2, 0.48), 0.10 + 0.07 * j), "#cfe8f0", 0.7)
    r = p["papers"] = ot.block(s, "papers", 0.31, 0.40, 80)
    r.fill(PAPER)
    r.fill(BLUE, r.box(0.05, 0.05, 0.27, 0.11))
    for j in range(5):
        r.fill("#8a8578", r.box(0.04, 0.16 + 0.04 * j, 0.26, 0.17 + 0.04 * j), 0.8)
    r = p["books"] = ot.block(s, "stock books", 0.2, 0.32, 96)
    for i, c in enumerate((ORANGE, NAVY, OAK)):
        r.fill(c, r.box(i * 0.067, 0, (i + 1) * 0.067, 0.24 + 0.04 * i))
        r.fill(PAPER, r.box(i * 0.067 + 0.02, 0.1, i * 0.067 + 0.045, 0.18))
    for name, c in (("blue", BLUE), ("steel", STEEL), ("dark", DARK), ("lamp", LAMP), ("ice", ICE), ("orange", ORANGE), ("navy", NAVY)):
        p[name] = ot.flat(s, name, c, 0.05, 32, 24)
    return p


def bar(t, r, x0, y0, x1, y1, z, half):
    """A straight bar lying flat on a face that looks south."""
    d = max(1e-6, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    ux, uy = (x1 - x0) / d * half, (y1 - y0) / d * half
    a, b = (x0 - ux, y0 - uy), (x1 + ux, y1 + uy)
    if b[0] < a[0]:                                                                # left to right, so it faces south
        a, b = b, a
    ox, oy = b[0] - a[0], b[1] - a[1]
    px, py = -oy / max(1e-6, (ox * ox + oy * oy) ** 0.5) * half, ox / max(1e-6, (ox * ox + oy * oy) ** 0.5) * half
    t.quad([(a[0] - px, a[1] - py, z), (b[0] - px, b[1] - py, z), (b[0] + px, b[1] + py, z), (a[0] + px, a[1] + py, z)], r.uv(), 1.0)


def diamond(t, p, x, y, z, k):
    for i, (a, c) in enumerate((((-1, 0), (-0.12, 0.52)), ((-0.12, 0.52), (1, 0)), ((1, 0), (0.12, -0.52)), ((0.12, -0.52), (-1, 0)))):
        bar(t, p["ice" if i < 2 else "orange"], x + a[0] * k, y + a[1] * k, x + c[0] * k, y + c[1] * k, z, 0.064 * k)
    bar(t, p["lamp"], x - 0.36 * k, y, x + 0.36 * k, y, z + 0.01, 0.06 * k)


def slab(t, r, face, x0, x1, y0, y1, z0, z1, sides="UEW"):
    """A shallow thing standing out from a wall: its painted face and its thin sides."""
    t.face("south", x0, x1, y0, y1, z1, face, whole=True, ground=False)
    t.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), r, sides=sides)


def model(t, p, st, far):
    slab(t, p["steel"], p["fascia"], -11.075, 11.075, 5.39, 6.77, 10.12, 10.277, "UDEW" if not far else "U")
    diamond(t, p, 0, 7.405, 10.21, 0.985)
    for side in (-1, 1):
        t.face("south", side * 2.61 - 1.355, side * 2.61 + 1.355, 7.38, 7.43, 10.113, p["blue"], whole=True, ground=False)
        t.face("south", side * 13.95 - 2.935, side * 13.95 + 2.935, 5.337, 5.393, 10.156, p["ice"], whole=True, ground=False)
    slab(t, p["blue"], p["delivery"], -13.815, -9.185, 3.488, 4.146, 10.057, 10.185, "UDEW")
    for x in (-13.71, -9.29, -1.35, 1.35):
        h = 3.49 if x < -5 else 3.15
        slab(t, p["navy"], p["jamb"], x - 0.098, x + 0.098, 0, h, 9.992, 10.167, "EW")
    t.box((0, 3.268, 10.75), (6.36, 0.276, 0.084), p["blue"], sides="SNUD")
    if far:
        return
    t.face("south", -2.945, 2.945, 3.11, 3.15, 10.70, p["ice"], whole=True, ground=False)
    k = strokes.fit("SALES", 2.85, 0.355 / 6)
    wide = strokes.wide("SALES", k)
    for i, ch in enumerate("SALES"):
        for x1, y1, x2, y2 in strokes.GLYPHS[ch]:
            u = -wide / 2 + i * (4 + strokes.GAP) * k
            bar(t, p["ice"], u + x1 * k, 3.68 + (y1 - 3) * k, u + x2 * k, 3.68 + (y2 - 3) * k, 10.152, k * 0.39)

    # ---- in the showroom
    t.inside()
    t.flat_up(-1.17, 1.17, 7.43, 9.05, 0.078, p["mat"], whole=True)
    for n, x in enumerate((-11.5, -3.5, 9.5), 1):
        for s in (-1, 1):
            for z in (-0.53, 4.93):
                for way in ("south", "north"):
                    t.face(way, x + s * 1.87 - 0.02, x + s * 1.87 + 0.02, 4.312, 5.832, z, p["steel"], whole=True, ground=False)
            t.box((x + s * 1.87, 4.29, 2.2), (0.17, 0.17, 5.65), p["dark"], sides="SNEWD", per={"D": p["ice"]})
            u = x + s * 2.311
            t.flat_up(u - 0.025, u + 0.025, -1.34, 5.74, 0.075, p["blue"], whole=True)
            for z in (-1.25, 5.64):
                v = x + s * 1.935
                t.flat_up(v - 0.414, v + 0.414, z - 0.048, z + 0.048, 0.078, p["orange"], whole=True)
        t.box((x, 4.30, 5.015), (3.96, 0.195, 0.169), p["steel"], sides="SNUD")
        t.face("south", x - 0.605, x + 0.605, 3.938, 4.57, 5.17, p["0%d" % n], whole=True, ground=False)
        t.face("north", x - 0.605, x + 0.605, 3.938, 4.57, 5.10, p["navy"], whole=True, ground=False)
    for x, y, z in [(3.2, 1.18, 4.20)] + [(x, 0.85, -6.60) for x in (-11.5, -6.2, -0.9, 4.4)]:
        t.box((x, y + 0.04, z), (0.36, 0.078, 0.28), p["dark"], sides="SNEWU")
        for way in ("south", "north"):
            t.face(way, x - 0.045, x + 0.045, y + 0.04, y + 0.16, z, p["steel"], whole=True, ground=False)
        t.face("south", x - 0.32, x + 0.32, y + 0.147, y + 0.538, z + 0.032, p["screen"], whole=True, ground=False)
        t.face("north", x - 0.32, x + 0.32, y + 0.147, y + 0.538, z - 0.048, p["dark"], whole=True, ground=False)
        t.flat_up(x + 0.48, x + 0.79, z - 0.12, z + 0.29, y + 0.034, p["papers"], whole=True)
        for way in ("south", "north"):
            t.face(way, x - 0.69, x - 0.65, y, y + 0.39, z - 0.113, p["steel"], whole=True, ground=False)
        t.box((x - 0.672, y + 0.399, z - 0.047), (0.276, 0.074, 0.189), p["blue"], sides="SNEWUD", per={"D": p["lamp"]})
        t.box((x - 0.765, y + 0.19, z + 0.213), (0.19, 0.30, 0.175), p["books"], sides="SEWU")
    slab(t, p["navy"], p["front desk"], 1.92, 4.48, 0.285, 1.055, 4.645, 4.72, "UEW")
    slab(t, p["blue"], p["trade in"], -10.89, -4.51, 2.32, 3.235, -9.685, -9.548, "UDEW")
    slab(t, p["blue"], p["sales inside"], -1.49, 4.89, 2.32, 3.235, -9.685, -9.548, "UDEW")


ot.build(__file__, "oxgate_motors", {"": {"seed": 57}}, paint, model,
         "Oxgate Motors' trim for kit_showroom, painted: the fascia and split diamond, the delivery door's sign, three hanging light rails, desk things.",
         solid_shape=False)
