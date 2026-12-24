"""Oxgate's cleared coke works, painted: gravel, broken oven footings, the chimney stub and the fenced, sampled ground.

Run with:  python3 art/build.py oxgate_coke_site_painted
Today's shape and solid (art/oxgate_coke_site.py). Someone still comes out: orange survey paint on the slab, flags by
the wells, tyre tracks to each of them, and a new padlock on the gate.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

FX, FZ, RIM, FH = 74.5, 44.5, 0.5, 2.4
GAL, ORANGE = "#8e969c", "#e8761c"
WELLS = [(-50.0, 24.0), (-14.0, 22.0), (28.0, 20.0), (-46.0, -16.0), (6.0, -18.0), (48.0, -14.0)]
RIBS = [(-5.5, [(-36.0, -14.0, 0.48), (-11.8, 7.5, 0.54), (9.4, 24.0, 0.42)]),
        (9.5, [(-36.0, -20.5, 0.44), (-18.4, 2.0, 0.52), (4.2, 24.0, 0.38)])]
SLEEPERS = (-64, -56, -47, -38, -30, -21, -13, -4, 5, 14, 24, 33, 42, 51, 60, 66)
SIGNS = [(5.0, FZ + 0.08, "S"), (-1.6, FZ + 0.08, "S"), (-40.0, FZ + 0.08, "S"), (40.0, FZ + 0.08, "S"),
         (-40.0, -FZ - 0.08, "N"), (0.0, -FZ - 0.08, "N"), (40.0, -FZ - 0.08, "N"),
         (-FX - 0.08, -20.0, "W"), (-FX - 0.08, 20.0, "W"), (FX + 0.08, -20.0, "E"), (FX + 0.08, 20.0, "E")]
RUNS = [("x", -FZ, -FX, FX, -1), ("x", FZ, -FX, -3.2, 1), ("x", FZ, 3.2, FX, 1), ("z", -FX, -FZ, FZ, -1), ("z", FX, -FZ, FZ, 1)]


def paint(s, st):
    p = {}
    p["ground"] = r = ot.block(s, "ground", 144.0, 84.0, wide=1000)
    r.fill("#858580")
    r.mottle(12.0, 12.0, 0.14)
    r.mottle(1.0, 1.0, 0.14)
    at = lambda x, z: (x + 72.0, 42.0 - z)
    for px, pz, w, d in ((-42.0, 14.0, 34.0, 22.0), (38.0, -8.0, 38.0, 24.0), (-18.0, -18.0, 32.0, 16.0)):
        a, b = at(px, pz)
        r.fill("#716556", r.oval(a, b, w * 0.55, d * 0.58, 0.35))
        r.shade(r.oval(a, b, w * 0.4, d * 0.4, 0.5) * r.noise(3.0, 3.0), "#4a3c2c", 0.35)
    r.fill("#9d9a91", r.box(72 - 2.2, 0, 72 + 2.2, 42 - 2.0))                     # the track in, and its turnaround
    r.fill("#9d9a91", r.box(72 - 8.0, 42 - 8.0, 72 + 8.0, 42 + 4.0))
    for d in (-1.0, 1.0):
        r.shade(r.box(72 + d - 0.35, 0, 72 + d + 0.35, 40), "#4a4438", 0.35)
    for wx, wz in WELLS:                                                          # ruts out to each well
        a, b = at(wx, wz)
        r.shade(r.line(72.0, 42 - 2.0, a, b, 1.3, 0.6), "#5a5244", 0.14)
        r.fill("#c9c4b4", r.oval(a, b, 2.0, 2.0, 0.8), 0.45)
    for cz, segs in RIBS:                                                         # the ovens' soot either side
        a, b = at(-6.0, cz)
        r.shade(r.oval(a, b, 33.0, 4.5, 0.7) * r.noise(4.0, 1.5), "#1c1814", 0.45)
    for x, z, rad in ((-58.0, -4.0, 6.0), (16.0, 27.0, 5.0), (58.0, 28.0, 7.0), (50.0, 6.0, 4.0)):
        a, b = at(x, z)
        r.shade(r.oval(a, b, rad, rad * 0.7, 0.6), "#26302c", 0.4)                # standing water, dried
    for x, z in ((-33.0, -1.0), (-8.0, 14.0), (12.0, -10.0), (27.0, -2.0), (44.0, 12.0), (-60.0, 14.0)):
        a, b = at(x, z)
        r.fill(ORANGE, r.line(a - 0.8, b - 0.8, a + 0.8, b + 0.8, 0.3), 0.9)
        r.fill(ORANGE, r.line(a - 0.8, b + 0.8, a + 0.8, b - 0.8, 0.3), 0.9)
    for _ in range(260):
        x, y = float(r.rng.uniform(0, 144)), float(r.rng.uniform(0, 84))
        r.fill(("#a8a49a", "#5c5850", "#84483a")[int(r.rng.integers(3))], r.oval(x, y, 0.3, 0.24), 0.8)
    p["berm"] = r = ot.strip(s, "road berm", 12.0, 2.6, 30)
    r.fill("#6a6458")
    r.mottle(1.5, 0.8, 0.2)
    r.mottle(0.3, 0.3, 0.16)
    r.fill("#6e7248", r.noise(0.9, 0.6) ** 4, 0.55)                               # weeds
    p["track"] = r = ot.block(s, "track ramp", 4.4, 7.4, 30)
    r.fill("#9d9a91")
    r.mottle(0.8, 0.8, 0.16)
    for x in (0.9, 3.0):
        r.shade(r.box(x, 0, x + 0.6, 7.4), "#4a4438", 0.35)
    p["concrete"] = r = ot.strip(s, "old concrete", 12.0, 1.6, 60)
    r.fill("#a39f96")
    r.mottle(1.5, 0.6, 0.18)
    r.shade(r.noise(2.5, 0.7) ** 2, "#1c1814", 0.6)
    for x in (1.3, 4.6, 5.4, 9.8):
        r.shade(r.line(x, 0, x + 0.7, 1.6, 0.04), "#24201c", 0.8)
    r.fill(ORANGE, r.box(7.0, 0.7, 7.9, 0.8), 0.9)
    p["broken"] = r = ot.block(s, "broken end", 1.0, 0.6, 80)
    r.fill("#848078")
    r.mottle(0.2, 0.2, 0.35)
    r.shade(r.noise(0.15, 0.15) ** 3, "#2c2620", 0.7)
    p["rebar"] = ot.flat(s, "rebar", "#7a4430", 0.3)
    p["brick"] = r = ot.strip(s, "old brick", 5.0, 3.3, 70)
    ow.brickband(r, 0.0, 3.3, "#84483a")
    r.shade(op.ramp(r.Y, 1.6, 3.2) * r.noise(0.9, 0.9), "#140e0c", 0.8)
    r.shade(r.noise(0.5, 0.4) ** 4, "#1c100c", 0.7)
    r.shade(1 - op.ramp(r.Y, 0.4, 1.0), "#3a3428", 0.5)
    p["soot"] = ot.flat(s, "soot", "#332c2a", 0.35)
    p["ballast"] = r = ot.strip(s, "ballast", 8.0, 2.8, 36)
    r.fill("#5c5954")
    r.mottle(0.25, 0.25, 0.4)
    r.mottle(2.0, 1.0, 0.16)
    r.fill("#6e7248", r.noise(0.7, 0.5) ** 4, 0.6)
    p["sleeper"] = r = ot.block(s, "sleeper", 2.5, 0.24, 60)
    r.fill("#4a3b2c")
    r.mottle(0.3, 0.05, 0.35)
    r.shade(r.box(0, 0.11, 2.5, 0.13), "#120c06", 0.7)
    p["post"] = r = ot.strip(s, "fence pipe", 4.0, 0.2, 60)
    r.fill(GAL)
    r.mottle(0.5, 0.1, 0.18)
    r.shade(r.noise(1.2, 0.1) ** 4, ow.RUSTY, 0.7)
    p["wire"] = ot.flat(s, "barbed wire", "#757d84", 0.3)
    p["gate"] = ot.flat(s, "gate steel", "#454c52", 0.16)
    p["brass"] = ot.flat(s, "brass", "#c9a038", 0.16)
    p["sign"] = r = ot.block(s, "warning board", 1.16, 0.72, 110)
    r.fill("#454c52")
    r.fill("#f0ece0", r.box(0.06, 0.06, 1.1, 0.66))
    r.fill("#b8322c", r.box(0.1, 0.48, 1.06, 0.62))
    r.fill("#24282c", r.poly([(0.2, 0.14), (0.44, 0.14), (0.32, 0.4)]))           # a warning mark, no words
    r.fill("#f0ece0", r.box(0.305, 0.22, 0.335, 0.32))
    for y in (0.17, 0.25, 0.33):
        r.fill("#6a6a64", r.box(0.52, y, 1.02, y + 0.03))
    r.drip(0.9, 0.66, 0.5, 0.08, ow.RUSTY, 0.6)
    p["well"] = r = ot.block(s, "well post", 0.14, 1.0, 100)
    r.fill("#365c78")
    r.fill("#e8e4d8", r.box(0.02, 0.6, 0.12, 0.72))
    r.shade(r.box(0, 0, 0.14, 0.25), "#2a2418", 0.5)
    p["cap"] = ot.flat(s, "well cap", "#2d3338", 0.14)
    p["yellow"] = r = ot.block(s, "bollard", 0.14, 0.76, 100)
    r.fill("#e0b328")
    r.fill("#24282c", r.box(0, 0.54, 0.14, 0.64))
    r.drip(0.07, 0.54, 0.5, 0.08, "#6a4a20", 0.5)
    r.shade(r.box(0, 0, 0.14, 0.18), "#3a3020", 0.6)
    p["pad"] = r = ot.block(s, "well pad", 0.86, 0.86, 50)
    r.fill("#a39f96")
    r.mottle(0.2, 0.2, 0.2)
    r.fill(ORANGE, r.box(0.08, 0.08, 0.3, 0.14))
    return p


def face(t, r, a, b, y0, y1, ends=1.0):
    """A thin upright from a to b [(x, z)], seen from both sides."""
    cv.thin(t, r, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
            [(0, 0), (min(ends, r.mw), 0), (min(ends, r.mw), r.mh), (0, r.mh)])


def ground(t, p, far):
    t.flat_up(-72.0, 72.0, -42.0, 42.0, 0.04, p["ground"], whole=True)
    ring = [(-FX, FZ), (FX, FZ), (FX, -FZ), (-FX, -FZ)]
    for i in range(4):                                                            # the berm, mitred at the corners
        a, b = ring[i], ring[(i + 1) % 4]
        sx = lambda c, k: (c[0] + k * np.sign(c[0]), c[1] + k * np.sign(c[1]))
        for (k0, y0), (k1, y1) in (((-2.6, 0.0), (-1.1, RIM)), ((-1.1, RIM), (1.1, RIM)), ((1.1, RIM), (2.6, 0.0))):
            pts = [(*sx(a, k0),), (*sx(b, k0),), (*sx(b, k1),), (*sx(a, k1),)]
            heights = (y0, y0, y1, y1)
            quad = [(q[0], h, q[1]) for q, h in zip(pts, heights)]
            n = np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[3], quad[0]))
            if n[1] < 0:
                quad = [quad[1], quad[0], quad[3], quad[2]]
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            sh.shape(t, p["berm"], quad, [(0, 0), (long, 0), (long, abs(k1 - k0)), (0, abs(k1 - k0))])
    sh.shape(t, p["track"], [(-2.2, RIM + 0.03, 44.8), (2.2, RIM + 0.03, 44.8), (2.2, 0.05, 37.5), (-2.2, 0.05, 37.5)],
             [(0, 0), (4.4, 0), (4.4, 7.4), (0, 7.4)], 1.0)


def fence(t, p, far):
    posts = [(x, z, 0, out) for x in (-74.5, -60.0, -45.0, -30.0, -15.0, 15.0, 30.0, 45.0, 60.0, 74.5) for z, out in ((-FZ, -1), (FZ, 1))]
    posts.append((0.0, -FZ, 0, -1))
    posts += [(x, z, out, 0) for z in (-30.0, -15.0, 0.0, 15.0, 30.0) for x, out in ((-FX, -1), (FX, 1))]
    for along, at, a, b, out in RUNS:
        for h, piece in ((FH - 0.05, p["post"]),) if far else ((0.14, p["post"]), (FH - 0.05, p["post"])):
            y = RIM + h
            ends = [(a, at), (b, at)] if along == "x" else [(at, a), (at, b)]
            face(t, piece, ends[0], ends[1], y - 0.03, y + 0.03, 4.0)
        if far:
            continue
        for dy, o in ((0.2, 0.14), (0.4, 0.28)):
            y, k = RIM + FH + dy, at + out * o
            ends = [(a, k), (b, k)] if along == "x" else [(k, a), (k, b)]
            face(t, p["wire"], ends[0], ends[1], y - 0.02, y + 0.02)
    if far:
        return
    for x, z, ox, oz in posts:
        face(t, p["post"], (x - 0.045, z), (x + 0.045, z), RIM, RIM + FH, 0.1)
        face(t, p["post"], (x, z - 0.045), (x, z + 0.045), RIM, RIM + FH, 0.1)
        w = (0.04 * abs(oz), 0.04 * abs(ox))
        top = (x + ox * 0.3, z + oz * 0.3)
        cv.thin(t, p["post"], [(x - w[0], RIM + FH, z - w[1]), (x + w[0], RIM + FH, z + w[1]),
                               (top[0] + w[0], RIM + FH + 0.42, top[1] + w[1]), (top[0] - w[0], RIM + FH + 0.42, top[1] - w[1])],
                [(0, 0), (0.1, 0), (0.1, 0.2), (0, 0.2)])


def gate(t, p, far):
    for x in (-3.2, 3.2):
        t.box((x, RIM + FH / 2 + 0.12, FZ), (0.16, FH + 0.28, 0.16), p["gate"], sides="SNEW" + ("" if far else "U"))
    if far:
        face(t, p["gate"], (-3.2, FZ), (3.2, FZ), RIM + FH - 0.14, RIM + FH - 0.02)
        return
    for x0, x1 in ((-3.12, -0.06), (0.06, 3.12)):
        for y in (0.16, 1.24, FH - 0.08):
            face(t, p["gate"], (x0, FZ), (x1, FZ), RIM + y - 0.03, RIM + y + 0.03)
        for x in (x0, x1):
            face(t, p["gate"], (x - 0.035, FZ), (x + 0.035, FZ), RIM + 0.09, RIM + FH - 0.09)
        cv.thin(t, p["gate"], [(x0 + 0.08, RIM + 0.22, FZ), (x0 + 0.14, RIM + 0.22, FZ), (x1 - 0.08, RIM + FH - 0.16, FZ),
                               (x1 - 0.14, RIM + FH - 0.16, FZ)], [(0, 0), (0.1, 0), (0.1, 0.6), (0, 0.6)])
    t.box((0.0, RIM + 1.24, FZ), (0.34, 0.06, 0.22), p["gate"], sides="SNEWUD")
    t.box((0.0, RIM + 1.12, FZ + 0.11), (0.09, 0.12, 0.06), p["brass"], sides="SEWUD")


def signs(t, p, far):
    y = RIM + 1.56
    for x, z, way in (SIGNS[:2] if far else SIGNS):
        for q, k in ((way, 0.045), ({"S": "N", "N": "S", "E": "W", "W": "E"}[way], -0.025)):
            if way in "SN":
                at = z + (k if way == "S" else -k)
                t.face(ot.SIDES[q], x - 0.58, x + 0.58, y - 0.36, y + 0.36, at, p["sign"] if q == way else p["gate"], whole=True, ground=False)
            else:
                at = x + (k if way == "E" else -k)
                t.face(ot.SIDES[q], z - 0.58, z + 0.58, y - 0.36, y + 0.36, at, p["sign"] if q == way else p["gate"], whole=True, ground=False)


def remains(t, p, far):
    for cz, segs in RIBS:
        for x0, x1, h in (((segs[0][0], segs[-1][1], 0.45),) if far else segs):
            long = x1 - x0
            sh.shape(t, p["concrete"], [(x0, 0.0, cz + 2.0), (x1, 0.0, cz + 2.0), (x1, h, cz + 1.35), (x0, h, cz + 1.35)],
                     [(0, 0), (long, 0), (long, 0.7), (0, 0.7)])
            sh.shape(t, p["concrete"], [(x1, 0.0, cz - 2.0), (x0, 0.0, cz - 2.0), (x0, h, cz - 1.35), (x1, h, cz - 1.35)],
                     [(0, 0), (long, 0), (long, 0.7), (0, 0.7)])
            sh.shape(t, p["concrete"], [(x0, h, cz + 1.35), (x1, h, cz + 1.35), (x1, h, cz - 1.35), (x0, h, cz - 1.35)],
                     [(0, 0), (long, 0), (long, 1.6), (0, 1.6)])
            if far:
                continue
            for x, way in ((x1, 1), (x0, -1)):
                pts = [(x, 0.0, cz + 2.0 * way), (x, 0.0, cz - 2.0 * way), (x, h, cz - 1.35 * way), (x, h, cz + 1.35 * way)]
                sh.shape(t, p["broken"], pts, [(0, 0), (1, 0), (0.85, 0.6), (0.15, 0.6)])
            sh.frustum(t, p["broken"], x1 + 0.35, cz + 0.6, 0.65, 0.75, 0.04, 0.4, 0.45, 0.28)
            sh.beam(t, p["rebar"], (x1 - 0.1, h * 0.75, cz - 0.45), (x1 + 0.55, h * 0.9, cz - 0.35), 0.04, 0.04)
    cx, cz = 35.0, 2.0
    if far:
        t.box((cx, 1.62, cz), (4.3, 2.68, 4.32), p["brick"], sides="SNEWU")
    else:
        chimney(t, p, cx, cz)
    siding(t, p, far)


def chimney(t, p, cx, cz):
    t.box((cx, 0.22, cz), (5.0, 0.44, 5.0), p["broken"], sides="SNEWU")
    for c, size in (((cx, 1.62, cz + 1.85), (4.3, 2.68, 0.62)), ((cx, 1.48, cz - 1.85), (4.3, 2.4, 0.62)),
                    ((cx - 1.85, 1.72, cz), (0.62, 2.88, 3.08)), ((cx + 1.85, 1.38, cz), (0.62, 2.2, 3.08))):
        t.box(c, size, p["brick"], sides="SNEWU")
    t.box((cx - 1.85, 3.05, cz + 0.6), (0.6, 0.42, 1.4), p["brick"], sides="SNEWU")
    t.box((cx - 0.85, 2.98, cz + 1.85), (1.7, 0.38, 0.58), p["brick"], sides="SNEWU")
    sh.shape(t, p["soot"], [(cx - 1.54, 0.57, cz + 1.54), (cx + 1.54, 0.57, cz + 1.54), (cx + 1.54, 0.57, cz - 1.54), (cx - 1.54, 0.57, cz - 1.54)],
             [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
    for x, z, w, d, h in ((38.0, 3.6, 2.4, 1.9, 0.52), (32.4, -0.8, 2.2, 1.8, 0.44)):
        sh.frustum(t, p["brick"], x, z, w, d, 0.02, w * 0.45, d * 0.45, h)


def siding(t, p, far):
    """The old bed and the sleepers left on it."""
    for way, z0, z1 in (("south", -25.4, -26.5), ("north", -30.6, -29.5)):
        a, b = (-70.0, 70.0) if way == "south" else (70.0, -70.0)
        sh.shape(t, p["ballast"], [(a, 0.0, z0), (b, 0.0, z0), (b, 0.58, z1), (a, 0.58, z1)], [(0, 0), (140, 0), (140, 1.2), (0, 1.2)])
    sh.shape(t, p["ballast"], [(-70.0, 0.58, -26.5), (70.0, 0.58, -26.5), (70.0, 0.58, -29.5), (-70.0, 0.58, -29.5)],
             [(0, 0), (140, 0), (140, 2.8), (0, 2.8)])
    for x, way in ((70.0, 1), (-70.0, -1)):
        sh.shape(t, p["ballast"], [(x, 0.0, -28.0 + 2.6 * way), (x, 0.0, -28.0 - 2.6 * way), (x, 0.58, -28.0 - 1.5 * way), (x, 0.58, -28.0 + 1.5 * way)],
                 [(0, 0), (5.2, 0), (4.1, 0.58), (1.1, 0.58)])
    if far:
        return
    for x in SLEEPERS:
        t.flat_up(x - 0.12, x + 0.12, -29.25, -26.75, 0.67, p["sleeper"], whole=True)
        for way, a in (("east", x + 0.12), ("west", x - 0.12)):
            t.face(way, -29.25, -26.75, 0.53, 0.67, a, p["sleeper"], whole=True, ground=False)


def wells(t, p, far):
    for x, z in WELLS:
        if far:
            face(t, p["well"], (x - 0.12, z), (x + 0.12, z), 0.0, 1.1, 0.14)
            continue
        t.flat_up(x - 0.43, x + 0.43, z - 0.43, z + 0.43, 0.1, p["pad"], whole=True)
        t.box((x, 0.52, z), (0.14, 1.0, 0.14), p["well"], sides="SNEW")
        t.box((x, 1.05, z), (0.2, 0.12, 0.2), p["cap"], sides="SNEWU")
        t.box((x + 0.11, 0.99, z), (0.05, 0.08, 0.06), p["brass"], sides="SEW")
        for k in range(3):
            a = np.radians(k * 120.0 + 30.0)
            t.box((x + np.cos(a) * 0.72, 0.38, z + np.sin(a) * 0.72), (0.14, 0.76, 0.14), p["yellow"], sides="SNEWU")


def model(t, p, st, far):
    t.stretch = True
    ground(t, p, far)
    fence(t, p, far)
    gate(t, p, far)
    signs(t, p, far)
    remains(t, p, far)
    if not far:
        wells(t, p, far)


def mesh(name, png, s, p):
    lo, hi = RIM + 0.08, RIM + FH - 0.08
    quads = []
    for along, at, a, b, _ in RUNS + [("x", FZ, -3.14, -0.08, 1), ("x", FZ, 0.08, 3.14, 1)]:
        pa, pb = ((a, at), (b, at)) if along == "x" else ((at, a), (at, b))
        if (at < 0) == (along == "x"):
            pa, pb = pb, pa                                   # (all the way round one way, so the sheets agree at the corners)
        quads.append([(pa[0], lo, pa[1]), (pb[0], lo, pb[1]), (pb[0], hi, pb[1]), (pa[0], hi, pa[1])])
    cv.veil("mesh", quads, "fence_mesh")


ot.build(__file__, "oxgate_coke_site", {"": {"seed": 1971}}, paint, model,
         "Oxgate's cleared coke works, painted: the gravel basin inside its road berm, the chain-link fence (see-through "
         "node `mesh`) with barbed wire, locked gate and warning boards, the two broken oven footings, the chimney stub, "
         "the old siding bed and six sampling wells.", parts=mesh)
