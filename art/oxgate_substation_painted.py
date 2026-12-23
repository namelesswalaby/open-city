"""Oxgate's power substation, painted: a gravel yard of transformers and steel behind its fence, and the brick switch house.

Run with:  python3 art/build.py oxgate_substation_painted
Today's shape and solid (art/oxgate_substation.py). A lineman looks after it: truck ruts in at the gate, weeds under the
fence, oil weeping from the old tanks, a bird's mess under the busbars, his coffee can by the switch house door.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

TANK, FIN, GAL, DARK, PORC, FENCE, YEL, LIME = "#6a7a72", "#47524d", "#9aa3aa", "#33383d", "#8a5240", "#8a9298", "#d8a828", "#cdc7b8"
FX0, FX1, FZ, FH = -29.4, 14.8, 24.0, 2.60
GX0, GX1 = -9.4, -4.6
TRANS, TZ = (-20.0, -7.0, 6.0), -1.5


def paint(s, st):
    p = {}
    W, D = FX1 - FX0 + 0.3, 2 * FZ + 0.3
    r = p["yard"] = ot.block(s, "yard", W, D, 14)                                    # the foot of the picture is +z, the gate
    u, v = (lambda x: x - FX0 + 0.15), (lambda z: FZ + 0.15 - z)
    r.fill("#97948c")
    r.mottle(6.0, 6.0, 0.14)
    r.mottle(0.22, 0.22, 0.17, octaves=1)
    for x in (-7.7, -6.1):                                                            # ruts from the gate
        r.shade(r.line(u(x), v(24), u(x + 0.4), v(11), 0.55, 0.3), "#5a4c38", 0.5)
        r.shade(r.line(u(x + 0.4), v(11), u(x + 9.0), v(7.5), 0.55, 0.3), "#5a4c38", 0.45)
    for x in TRANS:
        r.shade(r.oval(u(x + 1.5), v(TZ + 4.9), 1.8, 1.0, 0.7) * r.noise(0.5, 0.5), "#181410", 1.0)
    edge = 1 - r.box(1.2, 1.2, W - 1.2, D - 1.2, 0.8)
    r.fill("#5c6a36", np.clip((r.noise(0.7, 0.7) - 0.52) * 5, 0, 1) * edge, 0.9)     # weeds under the fence
    for x in (-25.5, -13.5, -0.5, 11.5):
        for z in (-19.5, 15.5):
            r.fill("#8d8a82", r.box(u(x) - 0.55, v(z) - 0.55, u(x) + 0.55, v(z) + 0.55))
        r.fill("#e8e4d8", r.noise(0.2, 0.2) * r.oval(u(x + 2.5), v(-19.5), 1.0, 0.4, 0.8), 0.35)
    p["gravside"] = ot.flat(s, "gravel edge", "#77746c", 0.3)

    p["pad"] = r = ot.block(s, "pad", 7.2, 9.0, 24)
    r.fill("#a39f95")
    r.mottle(1.5, 1.5, 0.14)
    r.raised(0.15, 0.15, 7.05, 8.85, 0.12)
    r.shade(r.oval(4.8, 2.0, 2.0, 1.3, 0.8) * r.noise(0.4, 0.4), "#141008", 1.1)
    for name, wide in (("tankface", 4.2), ("tankside", 5.4)):
        r = p[name] = ot.block(s, name, wide, 3.8, 36)
        r.fill(TANK)
        r.mottle(1.2, 1.2, 0.14)
        for x in np.arange(0.9, wide, 1.2):
            r.shade(r.box(x, 0.15, x + 0.06, 3.65), "#1c2420", 0.5)
            r.light(r.box(x + 0.06, 0.15, x + 0.11, 3.65), alpha=0.35)
        r.raised(0.06, 0.06, wide - 0.06, 3.74, 0.12)
        r.shade(1 - op.ramp(r.Y, 0, 0.8), "#4a4030", 0.55)
        r.drip(wide * 0.3, 3.7, 2.6, 0.28, "#14100a", 0.75)                           # weeping oil
        r.drip(wide * 0.75, 2.0, 1.4, 0.16, "#7a4a24", 0.6)
        r.fill("#e8e4d8", r.box(wide / 2 - 0.4, 1.6, wide / 2 + 0.4, 2.1))            # maker's plate, long unreadable
        for k in range(3):
            r.fill("#4a4e50", r.box(wide / 2 - 0.3, 1.7 + 0.12 * k, wide / 2 + 0.3 - 0.1 * k, 1.74 + 0.12 * k))
    p["tanktop"] = r = ot.block(s, "tank top", 4.2, 5.4, 24)
    r.fill("#5f6e66")
    r.mottle(1.0, 1.0, 0.18)
    r.raised(0.2, 0.2, 4.0, 5.2, 0.1)
    r.shade(r.noise(0.8, 0.8) ** 2, "#3a3020", 0.4)
    p["fins"] = r = ot.block(s, "fins", 0.9, 3.1, 40)
    r.fill(FIN)
    for k in range(6):
        r.shade(r.box(0.15 * k + 0.09, 0, 0.15 * k + 0.15, 3.1), "#0c1210", 0.6)
        r.light(r.box(0.15 * k, 0, 0.15 * k + 0.03, 3.1), alpha=0.3)
    r.fill(FIN, r.box(0, 0.2, 0.9, 0.34))
    r.fill(FIN, r.box(0, 2.76, 0.9, 2.9))
    r.shade((1 - op.ramp(r.Y, 0, 1.0)) * r.noise(0.2, 0.3), "#5a3a1c", 0.7)
    p["finedge"] = ot.flat(s, "fin edge", "#3d4743", 0.2)
    p["drum"] = r = ot.block(s, "drum", 3.2, 0.72, 48)
    r.fill(TANK)
    r.shade(1 - op.ramp(r.Y, 0, 0.45), "#1c2420", 0.5)
    r.light(r.box(0, 0.46, 3.2, 0.56), alpha=0.35)
    for x in (0.1, 1.1, 2.1, 3.05):
        r.shade(r.box(x, 0, x + 0.05, 0.72), "#101814", 0.6)
    r.fill("#24282a", r.oval(2.6, 0.36, 0.15, 0.15))
    r.fill("#e8e4d8", r.oval(2.6, 0.36, 0.11, 0.11))                                  # the oil gauge
    r.fill("#24282a", r.line(2.6, 0.36, 2.55, 0.45, 0.025))
    p["porc"] = r = ot.strip(s, "porcelain", 1.5, 2.15, 56)
    r.fill(PORC)
    for k in range(10):
        y = 0.215 * k
        r.shade(r.box(0, y, 1.5, y + 0.07), "#24100a", 0.65)
        r.light(r.box(0, y + 0.13, 1.5, y + 0.17), alpha=0.45)
    p["wire"] = ot.flat(s, "wire", "#2a2d30", 0.1)
    p["iron"] = ot.flat(s, "iron", DARK, 0.18)
    p["fence"] = r = ot.flat(s, "fence", FENCE, 0.22)
    p["cab"] = r = ot.block(s, "breaker", 3.4, 2.3, 40)
    r.fill("#59626a")
    r.mottle(0.8, 0.8, 0.14)
    for x in (0.12, 1.25, 2.38):
        r.raised(x, 0.12, x + 0.9, 2.16, 0.06)
        r.fill("#c8ccd0", r.box(x + 0.72, 1.0, x + 0.8, 1.35))
        r.fill(YEL, r.poly([(x + 0.3, 1.45), (x + 0.6, 1.45), (x + 0.45, 1.75)]))
        r.fill("#24282a", r.line(x + 0.47, 1.66, x + 0.43, 1.5, 0.035))
        for k in range(4):
            r.fill("#24282a", r.box(x + 0.2, 0.3 + 0.1 * k, x + 0.7, 0.34 + 0.1 * k))
    r.shade((1 - op.ramp(r.Y, 0, 0.6)) * r.noise(0.3, 0.2), "#4a3018", 0.7)
    p["cabtop"] = ot.flat(s, "breaker top", "#4a525a", 0.25)
    p["post"] = r = ot.block(s, "gantry post", 0.48, 11.5, 40)
    r.fill(GAL)
    for k in range(12):
        y = 0.95 * k + 0.1
        for q in (r.line(0.09, y, 0.39, y + 0.85, 0.06), r.line(0.39, y, 0.09, y + 0.85, 0.06)):
            r.shade(q, "#30363c", 0.6)
    r.fill("#c2c8cc", r.box(0, 0, 0.09, 11.5))
    r.fill("#c2c8cc", r.box(0.39, 0, 0.48, 11.5))
    r.shade((1 - op.ramp(r.Y, 0, 1.4)) * r.noise(0.1, 0.4), "#6a3a1c", 0.8)
    p["beam"] = r = ot.strip(s, "gantry beam", 3.4, 0.85, 56)
    r.fill(GAL)
    for k in range(4):
        x = 0.85 * k
        r.shade(r.line(x, 0.14, x + 0.42, 0.71, 0.08), "#30363c", 0.6)
        r.shade(r.line(x + 0.42, 0.71, x + 0.85, 0.14, 0.08), "#30363c", 0.6)
    for y in (0, 0.71):
        r.fill("#c2c8cc", r.box(0, y, 3.4, y + 0.14))
    r.drip(2.1, 0.14, 0.14, 0.2, "#6a3a1c", 0.8)
    p["warn"] = r = ot.block(s, "warning", 1.70, 0.85, 72)                            # a bolt and no words
    r.fill(YEL)
    r.fill("#f0eadc", r.box(0.14, 0.11, 1.56, 0.74))
    r.fill("#1c1c1c", r.poly([(0.55, 0.16), (1.15, 0.16), (0.85, 0.7)]))
    r.fill(YEL, r.poly([(0.66, 0.22), (1.04, 0.22), (0.85, 0.57)]))
    r.fill("#1c1c1c", r.line(0.9, 0.48, 0.8, 0.36, 0.05))
    r.fill("#1c1c1c", r.line(0.8, 0.36, 0.9, 0.36, 0.05))
    r.fill("#1c1c1c", r.line(0.9, 0.36, 0.8, 0.25, 0.05))
    r.drip(0.2, 0.85, 0.7, 0.1, "#8a4a24", 0.6)

    # the switch house: brick, a steel door, a louver and a blank board
    def house(name, wide):
        r = ot.block(s, name, wide, 4.73, 48)
        cv.brickwork(r, "#8c4638")
        cv.grime(r, runs=4, high=1.2, amount=0.45)
        r.fill("#8d8a82", r.box(0, 0, wide, 0.25))
        cv.band(r, 4.3, 4.45, LIME)
        return r
    r = p["front"] = house("house front", 11.6)
    u = lambda x: x - 18.0
    r.fill(LIME, r.box(u(20.78), 2.32, u(22.42), 2.55))
    r.fill("#24282c", r.box(u(20.85), 0, u(22.35), 2.34))
    r.fill("#46505a", r.box(u(20.93), 0.03, u(22.27), 2.30))
    r.raised(u(21.05), 0.2, u(22.15), 1.0, 0.05)
    r.raised(u(21.05), 1.15, u(22.15), 2.15, 0.05)
    r.fill("#c8ccd0", r.box(u(22.02), 1.02, u(22.14), 1.12))
    r.fill(YEL, r.poly([(u(21.42), 1.45), (u(21.78), 1.45), (u(21.6), 1.8)]))
    r.fill("#a8402e", r.box(u(22.6), 0.02, u(22.85), 0.3))                              # the coffee can
    r.fill(LIME, r.box(u(24.7), 1.5, u(27.3), 3.3))
    r.fill(DARK, r.box(u(24.8), 1.6, u(27.2), 3.2))
    for k in range(11):
        r.fill("#8a9298", r.box(u(24.85), 1.66 + 0.14 * k, u(27.15), 1.72 + 0.14 * k))
    r.drip(u(25.4), 1.5, 1.2, 0.35, "#3a2a1c", 0.55)
    r.fill(DARK, r.box(u(21.5), 3.46, u(26.1), 4.24))
    r.fill("#ece6d8", r.box(u(21.62), 3.54, u(25.98), 4.16))
    r.mottle(1.5, 1.0, 0.05)
    r.fill("#f5e3ba", r.oval(u(21.6), 2.85, 0.16, 0.12))                                 # the lamp over the door
    op.glows(r, u(21.44), 2.73, u(21.76), 2.97)
    r = p["hside"] = house("house side", 13.6)
    for x in (3.4, 9.6):
        r.fill(LIME, r.box(x - 0.8, 2.0, x + 0.8, 2.2))
        r.fill(LIME, r.box(x - 0.8, 3.5, x + 0.8, 3.75))
        ot.glazing(r, x - 0.65, 2.2, x + 0.65, 3.5, 2, DARK)
        for k in range(1, 6):
            r.fill(DARK, r.box(x - 0.65 + 0.22 * k, 2.2, x - 0.62 + 0.22 * k, 3.5))        # barred
    r.fill("#6c6a62", r.box(6.4, 0.3, 6.52, 4.3))
    p["cope"] = r = ot.strip(s, "coping", 4.0, 0.22, 80)
    r.fill(LIME)
    r.mottle(1.0, 0.2, 0.14)
    for k in range(3):
        r.shade(r.box(1.33 * k, 0, 1.33 * k + 0.03, 0.22), "#5a5040", 0.7)
    p["copetop"] = ot.flat(s, "coping top", LIME, 0.16)
    p["roof"] = r = ot.block(s, "roof", 11.0, 13.0, 20)
    r.fill("#45494e")
    r.mottle(2.0, 2.0, 0.24)
    for k in range(1, 7):
        r.shade(r.box(0, 1.9 * k, 11.0, 1.9 * k + 0.08), "#14161a", 0.5)
    r.fill("#8a9096", r.box(7.0, 8.0, 8.4, 9.4))
    r.raised(7.1, 8.1, 8.3, 9.3, 0.09)
    return p


def cone(t, r, cx, cz, y0, r0, y1, r1, sides, v0, v1):
    step = 2 * math.pi / sides
    for i in range(sides):
        a, b = i * step, (i + 1) * step
        q = lambda c, rad, y: (cx + rad * math.sin(c), y, cz + rad * math.cos(c))
        ua, ub = r.mw * i / sides, r.mw * (i + 1) / sides
        sh.shape(t, r, [q(a, r0, y0), q(b, r0, y0), q(b, r1, y1), q(a, r1, y1)], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
                 0.92 + 0.08 * math.cos((a + b) / 2 - 0.4))


def wire(t, p, a, b, wide, thick=0.0):
    """A thin ribbon seen from both sides: upright along a run, facing north and south on an upright one."""
    if abs(a[0] - b[0]) < 0.01 and abs(a[2] - b[2]) < 0.01:
        d = (wide / 2, 0, 0)
    else:
        d = (0, wide / 2, 0)
    pts = [tuple(a[i] - d[i] for i in range(3)), tuple(b[i] - d[i] for i in range(3)),
           tuple(b[i] + d[i] for i in range(3)), tuple(a[i] + d[i] for i in range(3))]
    at = [(0, 0), (1.0, 0), (1.0, 0.1), (0, 0.1)]
    sh.shape(t, p, pts, at, 0.95)
    sh.shape(t, p, [pts[1], pts[0], pts[3], pts[2]], at, 0.95)


def bushing(t, p, x, z, y0, r0, y1, r1):
    cone(t, p["porc"], x, z, y0, r0, y1, r1, 5, 0, y1 - y0)
    sh.cap(t, p["iron"], x, z, r1, y1, 5)


def house(t, p, far):
    sx0, sx1, sz0, sz1 = 18.0, 29.6, 10.5, 24.1
    t.face("south", sx0, sx1, 0.0, 4.73, sz1, p["front"], whole=True)
    t.face("north", sx0, sx1, 0.0, 4.73, sz0, p["hside"], whole=True)
    for way, x in (("east", sx1), ("west", sx0)):
        t.face(way, sz0, sz1, 0.0, 4.73, x, p["hside"], whole=True)
    cx, cz = (sx0 + sx1) / 2, (sz0 + sz1) / 2
    if far:
        t.flat_up(sx0, sx1, sz0, sz1, 4.95, p["roof"], whole=True)
        return
    t.box((cx, 4.84, cz), (11.9, 0.22, 13.9), p["cope"], sides="SNEWUD", per={"U": p["copetop"], "D": p["copetop"]})
    t.box((cx, 5.02, cz), (11.0, 0.28, 13.0), p["cope"], sides="SNEWU", per={"U": p["roof"]})


def model(t, p, st, far):
    cx, W, D = (FX0 + FX1) / 2, FX1 - FX0 + 0.3, 2 * FZ + 0.3
    t.flat_up(cx - W / 2, cx + W / 2, -D / 2, D / 2, 0.08, p["yard"], whole=True)
    house(t, p, far)
    gantry = [(x, z, "S") for z in (-19.5, 15.5) for x in (-25.5, -13.5, -0.5, 11.5)] + [(-28.0, z, "E") for z in (-12.5, -2.5, 7.5)]
    if far:
        for x in TRANS:
            t.box((x, 2.25, TZ), (4.2, 3.8, 5.4), p["tankface"], sides="SNEWU", per={"E": p["tankside"], "W": p["tankside"], "U": p["tanktop"]})
        for x, z, side in gantry:
            t.box((x, 5.75, z), (0.48, 11.5, 0.48), p["post"], sides=side)
        for z in (-19.5, 15.5):
            t.box((-7.0, 9.8, z), (37.8, 0.85, 0.7), p["beam"], sides="SN")
        t.box((-28.0, 9.8, -2.5), (0.7, 0.85, 21.0), p["beam"], sides="EW")
        return
    for way, at, a, b in (("south", D / 2, cx - W / 2, cx + W / 2), ("north", -D / 2, cx - W / 2, cx + W / 2),
                          ("east", cx + W / 2, -D / 2, D / 2), ("west", cx - W / 2, -D / 2, D / 2)):
        t.face(way, a, b, 0.0, 0.08, at, p["gravside"], whole=True, ground=False)
    # the fence: posts, their angled arms, three rails
    fence = p["fence"]
    for x in (-29.4, -24.0, -18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 14.8):
        for z, o in ((-FZ, -1), (FZ, 1)):
            if o > 0 and GX0 + 0.2 < x < GX1 - 0.2:
                continue
            t.box((x, FH / 2, z), (0.09, FH, 0.09), fence, sides="SEW" if o > 0 else "NEW")
            wire(t, fence, (x, FH, z), (x, FH + 0.42, z + 0.32 * o), 0.07)
    for z in (-24.0, -18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 18.0, 24.0):
        for x, o in ((FX0, -1), (FX1, 1)):
            t.box((x, FH / 2, z), (0.09, FH, 0.09), fence, sides="SNE" if o > 0 else "SNW")
            wire(t, fence, (x, FH, z), (x + 0.32 * o, FH + 0.42, z), 0.07)
    for y in (0.18, 1.35, FH - 0.05):
        t.box((cx, y, -FZ), (FX1 - FX0, 0.06, 0.06), fence, sides="SNU")
        for a, b in ((FX0, GX0), (GX1, FX1)):
            t.box(((a + b) / 2, y, FZ), (b - a, 0.06, 0.06), fence, sides="SNU")
        for x in (FX0, FX1):
            t.box((x, y, 0.0), (0.06, 0.06, 2 * FZ), fence, sides="EWU")
    for x in (GX0, GX1):
        t.box((x, (FH + 0.2) / 2, FZ), (0.16, FH + 0.2, 0.16), p["iron"], sides="SNEWU")
    for y in (0.20, 1.35, FH - 0.10):
        t.box((-8.20, y, FZ), (2.35, 0.07, 0.07), fence, sides="SNU")
        wire(t, fence, (GX1, y, FZ), (GX1 - 0.40, y, FZ - 2.30), 0.07)
    t.box((-7.05, FH / 2, FZ), (0.08, FH - 0.2, 0.08), fence, sides="SNEW")
    t.box((GX1 - 0.40, FH / 2, FZ - 2.30), (0.08, FH - 0.2, 0.08), fence, sides="SNEW")
    t.box((-8.20, 1.55, FZ + 0.07), (1.70, 0.85, 0.08), p["iron"], sides="SNEW", per={"S": p["warn"]})
    # the transformers
    for x in TRANS:
        t.box((x, 0.18, TZ), (7.2, 0.36, 9.0), p["pad"], sides="SNEWU")
        t.box((x, 2.25, TZ), (4.2, 3.8, 5.4), p["tankface"], sides="SNEWU", per={"E": p["tankside"], "W": p["tankside"], "U": p["tanktop"]})
        for o, side in ((-1, "W"), (1, "E")):
            for z in (-1.8, -0.6, 0.6, 1.8):
                t.box((x + o * 2.55, 2.25, TZ + z), (0.9, 3.1, 0.42), p["finedge"], sides="SNU" + side,
                      per={"S": p["fins"], "N": p["fins"]})
        dz = TZ - 1.4
        t.box((x, 4.85, dz), (3.2, 0.72, 0.72), p["drum"], sides="SNEWUD", per={"E": p["finedge"], "W": p["finedge"]})
        for o in (-1.1, 1.1):
            t.box((x + o, 4.34, dz), (0.14, 0.40, 0.18), p["iron"], sides="SNEW")
            wire(t, p["iron"], (x + o, 4.15, dz + 0.45), (x + o, 4.65, dz), 0.09)
        t.box((x, 4.32, dz), (0.14, 0.36, 0.14), p["iron"], sides="SNEW")
        for o in (-1.2, 0.0, 1.2):
            bushing(t, p, x + o, TZ + 1.0, 4.15, 0.24, 6.30, 0.14)
            wire(t, p["wire"], (x + o, 6.30, TZ + 1.0), (x + o, 9.60, TZ + 1.0), 0.06)
    for x in TRANS:
        t.box((x, 1.15, 11.5), (3.4, 2.3, 1.8), p["cab"], sides="SNEWU", per={"E": p["cabtop"], "W": p["cabtop"], "U": p["cabtop"]})
        for o in (-1.1, 0.0, 1.1):
            bushing(t, p, x + o, 11.5, 2.30, 0.18, 3.85, 0.14)
            wire(t, p["wire"], (x + o, 3.85, 11.5), (x + o, 9.60, 11.5), 0.06)
    # the gantries, the busbars and the takeoffs
    for x, z, _ in gantry:
        t.box((x, 5.75, z), (0.48, 11.5, 0.48), p["post"], sides="SNEW")
        t.box((x, 12.25, z), (0.12, 1.5, 0.12), p["fence"], sides="SNEWU")
    for z in (-19.5, 15.5):
        t.box((-7.0, 9.8, z), (37.8, 0.85, 0.7), p["beam"], sides="SNEWUD")
    t.box((-28.0, 9.8, -2.5), (0.7, 0.85, 21.0), p["beam"], sides="SNEWUD")
    for x in TRANS:
        for o in (-1.2, 0.0, 1.2):
            wire(t, p["wire"], (x + o, 9.6, -19.5), (x + o, 9.6, 15.5), 0.06)
            t.box((x + o, 9.8, -20.2), (0.22, 0.22, 1.35), p["porc"], sides="EWUD")
            t.box((x + o, 9.8, -20.92), (0.14, 0.14, 0.14), p["fence"], sides="NEWUD")
    for z, x in ((-9.5, -20.0), (-2.5, -7.0), (4.5, 6.0)):
        wire(t, p["wire"], (x, 9.6, z), (-28.0, 9.8, z), 0.06)
        t.box((-28.67, 9.8, z), (1.35, 0.22, 0.22), p["porc"], sides="SNUD")
        t.box((-29.42, 9.8, z), (0.14, 0.14, 0.14), p["fence"], sides="SNWUD")


ot.build(__file__, "oxgate_substation", {"": {"seed": 1931}}, paint, model,
         "Oxgate's power substation, painted: three weeping transformers and their breakers on gravel, lattice gantries and "
         "wires, the fence with its gate swung open, and the brick switch house with a blank board.")
