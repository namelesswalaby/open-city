"""The 1849 canal dry dock, painted: stepped limestone, oak keel blocks, the trail bridge over it and the map shelter.

Run with:  python3 art/build.py oxgate_canal_drydock_painted
Today's shape and solid (art/oxgate_canal_drydock.py). The trail uses it: feet have worn the planks pale down the
middle, a child chalked a boat on the headwall, somebody's bottle is on the gravel, moss takes the shady side.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

LIME, LIGHT, DARK = "#b7b0a0", "#d1cab9", "#878175"
OAK, CEDAR, TIMBER, GREEN, ROOF, IRON, RUST, BRONZE = "#70583f", "#9a6c44", "#553c28", "#2f5444", "#3b4a50", "#2e3136", "#7a4a32", "#6a593d"
SX, SZ = -7.70, 5.80


def paint(s, st):
    p = {}

    def ashlar(name, wide, high, colour, px=40, level=None):
        r = ot.block(s, name, wide, high, px)
        cv.limestone(r, 1.3, 0.36, colour)
        r.shade(r.noise(0.9, 0.5) ** 2, "#5a5240", 0.45)
        r.shade((1 - op.ramp(r.Y, 0.0, 0.35)) * (0.3 + 0.7 * r.noise(0.5, 0.2)), "#2e3418", 0.65)   # moss at the foot
        if level:                                                                  # where the water stood
            r.shade(r.box(0, level - 0.05, wide, level + 0.03), "#3a3424", 0.45)
            r.shade(r.box(0, 0, wide, level) * r.noise(1.5, 0.6), "#5a5030", 0.35)
        for _ in range(int(wide / 1.6)):
            r.drip(float(r.rng.uniform(0.2, wide - 0.2)), high, float(r.rng.uniform(0.3, high)), float(r.rng.uniform(0.08, 0.25)), "#4a4434", 0.45)
        return r
    p["outer"] = ashlar("wall outer", 19.6, 1.45, LIME)
    p["inner"] = ashlar("wall inner", 19.6, 1.45, LIME, level=1.18)
    p["ledge"] = ashlar("ledge", 17.6, 0.56, DARK)
    p["end"] = ashlar("wall end", 1.15, 1.45, LIME, 56)
    r = p["cope"] = ot.strip(s, "coping", 5.0, 0.6, 72)
    r.fill(LIGHT)
    r.mottle(0.8, 0.4, 0.13)
    for k in range(4):
        r.shade(r.box(1.25 * k, 0, 1.25 * k + 0.035, 0.6), "#5a5446", 0.8)
    r.shade(r.noise(0.25, 0.2) ** 3, "#5a6038", 0.7)

    p["gravel"] = r = ot.block(s, "gravel", 8.8, 19.8, 28)
    r.fill("#8f8a7e")
    r.mottle(2.5, 3.0, 0.2)
    r.mottle(0.12, 0.12, 0.26, octaves=1)
    r.shade(r.oval(4.4, 9.0, 1.6, 6.5, 0.8) * r.noise(0.8, 1.2), "#4a4230", 0.55)     # the last puddle's silt
    edge = 1 - r.box(2.0, 0.8, 6.8, 19.0, 0.6)
    r.fill("#5c6a36", np.clip((r.noise(0.5, 0.5) - 0.5) * 5, 0, 1) * edge, 0.85)
    for _ in range(90):
        r.fill(("#a8792c", "#8a5526", "#6a6a34")[int(r.rng.integers(3))],
               r.oval(float(r.rng.uniform(0.2, 8.6)), float(r.rng.uniform(0.2, 19.6)), 0.08, 0.055), 0.85)
    r.fill("#2f6a48", r.line(6.0, 6.2, 6.3, 6.35, 0.1))                              # a bottle left behind
    r.fill("#d8d0bc", r.line(6.3, 6.35, 6.38, 6.39, 0.06))

    p["head"] = r = ashlar("headwall", 9.4, 1.76, LIME)
    c, chalk = 4.7, "#eeeade"
    r.fill(LIGHT, r.oval(c, 0.8, 1.5, 0.82) * r.box(0, 0.8, 9.4, 1.76))              # the arch ring
    r.fill("#14161a", np.maximum(r.oval(c, 0.8, 1.2, 0.56) * r.box(0, 0.8, 9.4, 1.76), r.box(c - 1.2, 0, c + 1.2, 0.8)))
    r.drip(c - 0.5, 0.3, 0.3, 0.8, "#3a2a14", 0.6)
    r.fill(chalk, r.line(7.0, 0.7, 7.9, 0.7, 0.035), 0.8)                             # the chalk boat
    r.fill(chalk, r.line(7.0, 0.7, 7.15, 0.52, 0.035), 0.8)
    r.fill(chalk, r.line(7.15, 0.52, 7.75, 0.52, 0.035), 0.8)
    r.fill(chalk, r.line(7.75, 0.52, 7.9, 0.7, 0.035), 0.8)
    r.fill(chalk, r.line(7.45, 0.7, 7.45, 1.25, 0.035), 0.8)
    r.fill(chalk, r.line(7.45, 1.25, 7.8, 0.82, 0.03), 0.8)
    p["quoin"] = ashlar("quoin", 1.45, 1.92, DARK, 56)

    def timber(name, colour, wide, high, px=56, grain=True):
        r = ot.block(s, name, wide, high, px)
        r.fill(colour)
        r.mottle(wide / 3, high / 5, 0.22)
        if grain:
            for _ in range(int(high * 14) + 3):
                y = float(r.rng.uniform(0.02, high - 0.02))
                x = float(r.rng.uniform(0, wide * 0.7))
                r.shade(r.line(x, y, x + float(r.rng.uniform(0.2, wide * 0.6)), y + float(r.rng.uniform(-0.02, 0.02)), 0.014), "#20140a", 0.6)
        return r
    r = p["oak"] = timber("oak", OAK, 2.2, 0.5)
    r.shade(r.noise(0.3, 0.2) ** 2, "#8a8a80", 0.5)
    p["leaf"] = r = timber("gate leaf", OAK, 1.75, 1.32, 48)
    for y in (0.25, 1.0):
        r.fill(RUST, r.box(0, y, 1.75, y + 0.12))
        for k in range(6):
            r.fill(IRON, r.oval(0.15 + 0.29 * k, y + 0.06, 0.025, 0.025))
    for k in range(1, 4):
        r.shade(r.box(0, 0.33 * k, 1.75, 0.33 * k + 0.025), "#1c1208", 0.7)
    p["dark"] = timber("dark timber", TIMBER, 2.2, 0.2, 64)
    p["iron"] = ot.flat(s, "iron", IRON, 0.2)
    p["rust"] = r = ot.flat(s, "rust", RUST, 0.3)
    p["green"] = r = ot.flat(s, "green", GREEN, 0.14, 64, 32)
    r.shade(r.noise(0.2, 0.15) ** 3, "#8a3c10", 0.9)

    def deck(name, wide):
        r = ot.block(s, name, wide, 2.8, 56)                                         # planks across the walk
        r.fill(CEDAR)
        r.mottle(0.6, 1.0, 0.14)
        k = 0.0
        i = 0
        while k < wide:
            if i % 7 in (2, 5):
                r.shade(r.box(k, 0, k + 0.24, 2.8), "#4a2c14", 0.25)
            r.shade(r.box(k, 0, k + 0.025, 2.8), "#1c1208", 0.8)
            for y in (0.14, 2.66):
                r.fill(IRON, r.oval(k + 0.12, y, 0.02, 0.02))
            k += 0.24
            i += 1
        r.light(r.box(0, 0.8, wide, 2.0, 0.5) * r.noise(0.4, 0.5), "#e8d8b8", 0.55)    # worn down the middle
        for _ in range(int(wide * 5)):
            r.fill(("#a8792c", "#8a5526")[int(r.rng.integers(2))],
                   r.oval(float(r.rng.uniform(0.1, wide - 0.1)), float(r.rng.choice([0.3, 2.5]) + r.rng.uniform(-0.2, 0.2)), 0.06, 0.04), 0.8)
        return r
    p["deck"] = deck("deck", 9.4)
    p["ramp"] = deck("ramp", 5.6)
    p["beamside"] = timber("deck edge", TIMBER, 9.4, 0.18, 40)

    p["pad"] = r = ot.block(s, "pad", 4.4, 3.6, 32)
    r.fill("#a09c93")
    r.mottle(1.0, 1.0, 0.18)
    r.shade(r.box(2.18, 0, 2.23, 3.6), "#3a362c", 0.6)
    r.shade(r.oval(2.2, 1.6, 1.2, 0.9, 0.9), "#6a5a40", 0.25)
    p["roof"] = r = ot.block(s, "roof", 4.44, 1.93, 48)
    r.fill(ROOF)
    r.mottle(1.0, 0.8, 0.16)
    for k in range(10):
        r.light(r.box(0.45 * k + 0.05, 0, 0.45 * k + 0.1, 1.93), alpha=0.35)
        r.shade(r.box(0.45 * k + 0.1, 0, 0.45 * k + 0.16, 1.93), "#0c1418", 0.6)
    for _ in range(45):
        r.fill(("#a8792c", "#8a5526", "#6a6a34")[int(r.rng.integers(3))],
               r.oval(float(r.rng.uniform(0.1, 4.3)), float(r.rng.uniform(0.05, 0.5)), 0.07, 0.05), 0.85)
    p["under"] = r = timber("roof boards", "#8a623e", 4.44, 1.93, 24, False)
    for k in range(1, 10):
        r.shade(r.box(0, 0.2 * k, 4.44, 0.2 * k + 0.03), "#24160a", 0.7)
    p["gable"] = r = timber("gable boards", CEDAR, 3.24, 1.04, 48, False)
    for k in range(1, 14):
        r.shade(r.box(0.24 * k, 0, 0.24 * k + 0.025, 1.04), "#24160a", 0.7)
    r.fill("#2a1c10", r.oval(1.62, 0.5, 0.13, 0.13))
    p["plate"] = r = ot.block(s, "plaque", 1.50, 0.70, 80)                           # weathered blank: the map has faded
    r.fill("#e6e0d0")
    r.mottle(0.4, 0.3, 0.12)
    r.raised(0.05, 0.05, 1.45, 0.65, 0.04, sunk=True)
    r.shade(r.noise(0.2, 0.2) ** 3, "#8a6a40", 0.8)
    r.fill("#f4f2ea", r.oval(1.2, 0.5, 0.05, 0.035))                                  # a bird has been
    p["bronze"] = ot.flat(s, "bronze", BRONZE, 0.2)
    p["marker"] = r = ot.block(s, "marker", 1.08, 0.84, 80)
    r.fill(BRONZE)
    r.fill("#ece7da", r.box(0.06, 0.06, 1.02, 0.78))
    r.mottle(0.3, 0.3, 0.09)
    r.drip(0.2, 0.78, 0.4, 0.08, "#5a6a48", 0.6)
    r.drip(0.85, 0.78, 0.55, 0.1, "#5a6a48", 0.5)
    return p


def timber_beam(t, a, b, wide, high, top, side, under=None, ends=None, sides="TLRBE"):
    """A beam from a to b, `wide` across and `high` deep, on any slope. T top, B under, L and R its sides, E its ends."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    length = np.linalg.norm(d)
    s = np.cross(d, (0, 1, 0))
    s = s / np.linalg.norm(s) * wide / 2
    u = np.cross(s, d)
    u = u / np.linalg.norm(u) * high / 2
    c = lambda e, i, j: tuple(float(v) for v in (e + s * i + u * j))

    def q(r, pts, lng, across, light):
        sh.shape(t, r, pts, [(0, 0), (min(lng, r.mw), 0), (min(lng, r.mw), min(across, r.mh)), (0, min(across, r.mh))], light)
    if "T" in sides:
        q(top, [c(a, 1, 1), c(b, 1, 1), c(b, -1, 1), c(a, -1, 1)], length, wide, 1.0)
    if "B" in sides:
        q(under or side, [c(a, -1, -1), c(b, -1, -1), c(b, 1, -1), c(a, 1, -1)], length, wide, 0.66)
    if "R" in sides:
        q(side, [c(a, 1, -1), c(b, 1, -1), c(b, 1, 1), c(a, 1, 1)], length, high, 0.95)
    if "L" in sides:
        q(side, [c(b, -1, -1), c(a, -1, -1), c(a, -1, 1), c(b, -1, 1)], length, high, 0.93)
    if "E" in sides:
        e = ends or side
        q(e, [c(a, -1, -1), c(a, 1, -1), c(a, 1, 1), c(a, -1, 1)], wide, high, 0.9)
        q(e, [c(b, 1, -1), c(b, -1, -1), c(b, -1, 1), c(b, 1, 1)], wide, high, 0.9)


def shelter_roof(t, p, far):
    w, d, y0, y1 = 4.44 / 2, 3.24 / 2, 2.54, 3.58
    r, run = p["roof"], 1.93
    uv = [(0, 0), (4.44, 0), (4.44, run), (0, run)]
    south = [(SX - w, y0, SZ + d), (SX + w, y0, SZ + d), (SX + w, y1, SZ), (SX - w, y1, SZ)]
    north = [(SX + w, y0, SZ - d), (SX - w, y0, SZ - d), (SX - w, y1, SZ), (SX + w, y1, SZ)]
    for pts, light in ((south, 1.0), (north, 0.92)):
        sh.shape(t, r, pts, uv, light)
        if not far:
            sh.shape(t, p["under"], [pts[1], pts[0], pts[3], pts[2]], uv, 0.7)
    g = p["gable"]
    at = [(0, 0), (3.24, 0), (1.62, 1.04)]
    sh.shape(t, g, [(SX + w, y0, SZ + d), (SX + w, y0, SZ - d), (SX + w, y1, SZ)], at, 0.92)
    sh.shape(t, g, [(SX - w, y0, SZ - d), (SX - w, y0, SZ + d), (SX - w, y1, SZ)], at, 0.9)


def model(t, p, st, far):
    t.flat_up(-4.4, 4.4, -9.8, 10.0, 0.04, p["gravel"], whole=True)
    for x0, x1, z0, z1 in ((-9.9, -5.5, 4.0, 7.6), (5.7, 7.5, 8.1, 9.5)):
        t.flat_up(x0, x1, z0, z1, 0.04, p["pad"], whole=True)
    # the walls: the quay face outside, the altar steps within, the coping on top
    for o, out, into in ((-1, "west", "east"), (1, "east", "west")):
        t.face(out, -10.0, 9.6, 0.0, 1.45, o * 4.675, p["outer"], whole=True)
        t.face(into, -10.0, 9.6, 0.0, 1.45, o * 3.525, p["inner"], whole=True)
        if far:
            t.flat_up(min(o * 3.44, o * 4.76), max(o * 3.44, o * 4.76), -10.1, 9.7, 1.58, p["cope"], whole=True)
            continue
        t.box((o * 4.10, 1.515, -0.20), (1.32, 0.13, 19.80), p["cope"], sides="SNEWU")
        t.face("south", min(o * 3.525, o * 4.675), max(o * 3.525, o * 4.675), 0.0, 1.45, 9.6, p["end"], whole=True)
        for x, y0, y1 in ((3.21, 0.56, 1.0), (2.87, 0.0, 0.56)):
            xa, xb = sorted((o * x, o * (x + 0.34)))
            t.face(into, -9.2, 8.4, y0, y1, o * x, p["ledge"], whole=True, ground=y0 == 0)
            t.flat_up(xa, xb, -9.2, 8.4, y1, p["cope"], whole=True)
            t.face("south", xa, xb, y0, y1, 8.4, p["end"], whole=True)
    # the headwall and its culvert
    t.box((0.0, 0.88, -9.60), (9.40, 1.76, 0.90), p["outer"], sides="SNEW", per={"S": p["head"], "E": p["end"], "W": p["end"]})
    t.box((0.0, 1.82, -9.60), (9.60, 0.16, 1.06), p["cope"], sides="SNEWU")
    # the gate quoins and what is left of the gates
    for o in (-1, 1):
        t.box((o * 3.85, 0.96, 9.45), (1.45, 1.92, 1.10), p["quoin"], sides="SNEW")
        t.box((o * 3.85, 1.98, 9.45), (1.58, 0.14, 1.22), p["cope"], sides="SNEWU")
        timber_beam(t, (o * 3.15, 0.72, 9.20), (o * 2.40, 0.72, 7.65), 0.24, 1.32, p["dark"], p["leaf"], sides="TLR" if far else "TLRE")
    # the bridge and its two ramps
    t.box((0.0, 1.56, 0.0), (9.4, 0.18, 2.8), p["beamside"], sides="SNU" if far else "SNUD", per={"U": p["deck"]})
    for o in (-1, 1):
        hi, lo = (o * 4.65, 1.56, 0.0), (o * 10.05, 0.08, 0.0)
        timber_beam(t, hi, lo, 2.8, 0.18, p["ramp"], p["beamside"], sides="T" if far else "TLRBE")
    for z in (-1.30, 1.30):
        if far:
            t.box((0.0, 2.60, z), (9.4, 0.10, 0.10), p["green"], sides="S" if z > 0 else "N")
            continue
        t.box((0.0, 2.60, z), (9.4, 0.10, 0.10), p["green"], sides="SNUD")
        t.box((0.0, 2.10, z), (9.4, 0.06, 0.06), p["green"], sides="SNU")
        for x in (-4.60, -2.30, 0.0, 2.30, 4.60):
            t.box((x, 2.10, z), (0.10, 1.04, 0.10), p["green"], sides="SNEW")
        for x0, x1 in ((-4.60, -2.30), (-2.30, 0.0), (0.0, 2.30), (2.30, 4.60)):
            timber_beam(t, (x0, 1.66, z), (x1, 2.58, z), 0.06, 0.06, p["green"], p["green"], sides="LR")
        for o in (-1, 1):
            x_hi, x_lo = o * 4.65, o * 10.05
            timber_beam(t, (x_hi, 2.60, z), (x_lo, 1.08, z), 0.08, 0.08, p["green"], p["green"], sides="TLR")
            timber_beam(t, (x_hi, 2.10, z), (x_lo, 0.58, z), 0.05, 0.05, p["green"], p["green"], sides="TLR")
            t.box((o * 7.35, 1.32, z), (0.08, 1.04, 0.08), p["green"], sides="SNEW")
            t.box((x_lo, 0.58, z), (0.09, 1.06, 0.09), p["green"], sides="SNEW")
    # the shelter and the marker
    shelter_roof(t, p, far)
    for dx in (-1.72, 1.72):
        for dz in (-1.12, 1.12):
            t.box((SX + dx, 1.46, SZ + dz), (0.18, 2.02, 0.18), p["dark"], sides="S" if far else "SNEW")
    t.box((6.60, 1.88, 8.80), (1.08, 0.84, 0.10), p["bronze"], sides="SN" if far else "SNEWUD", per={"S": p["marker"], "N": p["marker"]})
    t.box((6.60, 0.98, 8.80), (0.14, 1.96, 0.14), p["iron"], sides="S" if far else "SNEW")
    if far:
        return
    for x in (-4.10, 4.10):
        for z in (-6.60, 5.40):
            t.box((x, 1.79, z), (0.28, 0.44, 0.28), p["iron"], sides="SNEW")
            t.box((x, 2.03, z), (0.38, 0.12, 0.38), p["rust"], sides="SNEWU")
    # the grate, its lintel
    t.box((0.0, 1.38, -9.08), (2.66, 0.22, 0.20), p["cope"], sides="SEWUD")
    for x in (-0.90, -0.45, 0.0, 0.45, 0.90):
        t.box((x, 0.68, -9.04), (0.06, 1.20, 0.06), p["rust"], sides="SEW")
    for z in (-6.80, -4.10, 2.80, 5.20, 7.20):
        t.box((0.0, 0.22, z), (2.20, 0.38, 0.46), p["oak"], sides="SNEWU")
        t.box((0.0, 0.48, z), (1.45, 0.20, 0.36), p["dark"], sides="SNEWU")
    for o in (-1, 1):
        t.box((o * 3.10, 1.18, 9.15), (0.50, 0.12, 0.32), p["rust"], sides="SNEWUD")
        timber_beam(t, (o * 2.55, 1.50, 8.20), (o * 3.65, 1.66, 9.85), 0.18, 0.18, p["dark"], p["dark"])
    # the capstan
    t.box((4.10, 1.67, 7.40), (0.64, 0.20, 0.64), p["iron"], sides="SNEWU")
    t.box((4.10, 2.13, 7.40), (0.36, 0.76, 0.36), p["rust"], sides="SNEW")
    t.box((4.10, 2.53, 7.40), (0.58, 0.14, 0.58), p["iron"], sides="SNEWUD")
    t.box((4.10, 2.53, 7.40), (1.36, 0.08, 0.08), p["oak"], sides="SNEWUD")
    # the ramp piers
    for o in (-1, 1):
        for z in (-1.10, 1.10):
            t.box((o * 7.20, 0.42, z), (0.24, 0.84, 0.24), p["dark"], sides="SNEW")
    # the shelter's shoes and ties, the plaque, the bench, the bike rack
    for dx in (-1.72, 1.72):
        for dz in (-1.12, 1.12):
            t.box((SX + dx, 0.24, SZ + dz), (0.30, 0.48, 0.30), p["quoin"], sides="SNEWU")
    for dz in (-1.12, 1.12):
        t.box((SX, 2.48, SZ + dz), (3.80, 0.18, 0.18), p["dark"], sides="SNEWUD")
    for dx in (-0.56, 0.56):
        t.box((SX + dx, 0.54, SZ - 0.35), (0.10, 1.04, 0.10), p["bronze"], sides="SNEW")
    timber_beam(t, (SX, 0.96, SZ - 0.07), (SX, 1.40, SZ - 0.61), 1.62, 0.10, p["plate"], p["bronze"])
    for dx in (-0.68, 0.68):
        t.box((SX + dx, 0.23, 7.95), (0.06, 0.46, 0.42), p["iron"], sides="SNEW")
        t.box((SX + dx, 0.66, 7.77), (0.055, 0.44, 0.055), p["iron"], sides="SNEW")
    t.box((SX, 0.47, 7.95), (1.72, 0.06, 0.40), p["deck"], sides="SNEWUD", per={k: p["dark"] for k in "SNEWD"})
    t.box((SX, 0.78, 7.80), (1.72, 0.24, 0.05), p["dark"], sides="SNEWUD")
    for z in (2.86, 3.34):
        t.box((SX, 0.06, z), (1.90, 0.05, 0.06), p["iron"], sides="SNEWU")
        for dx in (-0.64, 0.0, 0.64):
            t.box((SX + dx, 0.40, z), (0.05, 0.68, 0.05), p["green"], sides="SNEW")
    for dx in (-0.64, 0.0, 0.64):
        t.box((SX + dx, 0.72, 3.10), (0.05, 0.05, 0.53), p["green"], sides="SNEWU")


ot.build(__file__, "oxgate_canal_drydock", {"": {"seed": 1849}}, paint, model,
         "The 1849 canal dry dock, painted: stepped limestone walls with a water line and moss, keel blocks, gate stubs, "
         "capstan, the green truss trail bridge, the timber shelter and the marker.")
