"""Oxgate's fairground gate, painted: brick, limestone, the ticket window and the lattice arch are pictures.

Run with:  python3 art/build.py oxgate_fair_gate_painted
Today's shape and solid (art/oxgate_fair_gate.py), on art/lib/oc_trade.py and oc_cutout.py. The arch's open-web steel is
two see-through painted faces. A ticket seller sits at the booth window with a cash drawer and a roll of tickets; the
name boards stay blank.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits
import oc_cutout

BRICK, LIME, STEEL, WOOD, ROOF = "#94503c", "#d6cdb8", "#343b42", "#7a5434", "#3f5a46"
HALF = 4.95
LO, HI = 5.0, 8.3                                             # the heights the arch's picture covers


def arch_y(x):
    k = 1.0 - (x / HALF) ** 2
    return 5.15 + 1.55 * k, 5.95 + 2.20 * k


def lattice(r):
    """The truss: two curved chords, posts and crossed braces, rivet plates at the joints."""
    r.fill(STEEL)
    r.mottle(0.6, 0.3, 0.14, warm=False)
    mask = r.box(0, 0, 0.001, 0.001) * 0
    xs = [-HALF + i * HALF / 5 for i in range(11)]
    pts = [(x + HALF, arch_y(x)[0] - LO, arch_y(x)[1] - LO) for x in xs]
    for i in range(10):
        (a, al, ah), (b, bl, bh) = pts[i], pts[i + 1]
        mask = np.maximum(mask, r.line(a, al, b, bl, 0.15))
        mask = np.maximum(mask, r.line(a, ah, b, bh, 0.17))
        for y0, y1, w in ((al, bh, 0.08), (ah, bl, 0.07)):
            mask = np.maximum(mask, r.line(a, y0, b, y1, w))
    for i, (a, al, ah) in enumerate(pts):
        mask = np.maximum(mask, r.line(a, al, a, ah, 0.12 if i in (0, 10) else 0.09))
        for y in (al, ah):
            mask = np.maximum(mask, r.oval(a, y, 0.13, 0.11))
            r.light(r.oval(a - 0.03, y + 0.03, 0.035, 0.035), "#9aa6ae", 0.7)
    for x, y, _ in pts[2:9]:
        r.drip(x, y, 0.3, 0.07, "#8a4a28", 0.6)
    return mask


def brickwork(r, grime=3, tone=BRICK):
    op.brick(r, tone, course=0.11, length=0.28)
    r.mottle(1.6, 1.2, 0.09)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * (0.4 + 0.6 * r.noise(0.5, 0.3)), "#5a4a38", 0.6)
    for _ in range(grime):
        r.drip(float(r.rng.uniform(0.1, 0.9) * r.mw), r.mh, float(r.rng.uniform(0.5, 1.6)), float(r.rng.uniform(0.08, 0.2)), "#e4dccb", 0.28)


def paint(s, st):
    p = {}
    for n in ("a", "b"):
        p["pier " + n] = r = ot.block(s, "brick pier " + n, 1.6, 4.3, 56)
        brickwork(r, 4)
        r.fill(LIME, r.box(0.3, 2.3, 1.3, 3.3))                                  # a date stone's frame, weathered blank
        r.raised(0.3, 2.3, 1.3, 3.3, 0.06)
        r.fill("#c4baa4", r.box(0.4, 2.4, 1.2, 3.2))
        r.shade(r.box(0.4, 2.4, 1.2, 3.2) * r.noise(0.2, 0.2), "#7a705c", 0.45)
        r.fill(LIME, r.box(0, 4.0, 1.6, 4.12))
        for _ in range(2 if n == "a" else 3):                                    # old handbill paste, torn off
            x, y = float(r.rng.uniform(0.15, 1.0)), float(r.rng.uniform(0.9, 1.6))
            r.fill("#cfc4a4", r.box(x, y, x + 0.36, y + float(r.rng.uniform(0.2, 0.5))) * (r.noise(0.12, 0.12) > 0.45), 0.8)
    p["wing"] = r = ot.block(s, "wing wall", 3.4, 1.7, 56)
    brickwork(r, 3, "#7e4434")
    p["lime"] = r = ot.strip(s, "limestone", 8.0, 0.4, 56)
    r.fill(LIME)
    r.mottle(0.5, 0.3, 0.1)
    for k in range(9):
        r.shade(r.box(0.95 * k, 0, 0.95 * k + 0.025, 0.4), "#5a5448", 0.6)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.18)), "#6a5c44", 0.5)
    p["lime top"] = r = ot.flat(s, "limestone top", "#cdc4ae", 0.14)
    p["steel"] = r = ot.flat(s, "dark steel", STEEL, 0.18)
    p["globe"] = r = ot.flat(s, "lamp globe", "#fbeeb4", 0.05)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.7)), "#c89a40", 0.45)
    op.glows(r, 0, 0, 1.0, 0.7)
    p["sign"] = r = ot.block(s, "name board", 8.2, 1.5, 60)
    r.fill(STEEL)
    r.fill("#c9a23f", r.box(0.14, 0.09, 8.06, 1.41))
    r.fill("#efe8d4", r.box(0.25, 0.15, 7.95, 1.35))
    r.mottle(1.4, 0.6, 0.08)
    r.shade(r.box(0.25, 0.15, 7.95, 0.45) * r.noise(0.7, 0.2), "#8a7a54", 0.5)
    for x in (0.45, 7.75):
        r.fill("#c9a23f", r.oval(x, 0.75, 0.09, 0.09))
    for _ in range(7):
        r.drip(float(r.rng.uniform(0.4, 7.8)), 1.35, float(r.rng.uniform(0.3, 1.0)), float(r.rng.uniform(0.05, 0.12)), "#8a6a48", 0.3)

    p["booth"] = r = ot.block(s, "booth base", 2.9, 0.96, 70)
    brickwork(r, 2)
    p["window"] = r = ot.block(s, "ticket window", 2.68, 1.28, 90)
    op.pane(r, 0, 0, 2.68, 1.28)
    r.light(r.box(0, 0, 2.68, 1.28), "#e8c878", 0.22)
    # the seller: sleeves, a green eyeshade, a roll of tickets
    r.fill("#46607a", r.poly([(0.82, 0.0), (1.86, 0.0), (1.74, 0.5), (1.52, 0.62), (1.14, 0.62), (0.94, 0.48)]))
    r.fill("#c8936e", r.oval(1.33, 0.82, 0.17, 0.21))
    r.fill("#5a3b26", r.oval(1.33, 0.93, 0.2, 0.13))
    r.fill("#2f7a4c", r.box(1.1, 0.88, 1.56, 0.95))
    r.fill("#2a1c14", r.oval(1.27, 0.81, 0.022, 0.022) + r.oval(1.40, 0.81, 0.022, 0.022))
    r.fill("#e2e0d4", r.poly([(1.24, 0.6), (1.42, 0.6), (1.33, 0.42)]))
    r.fill("#c8392e", r.oval(2.14, 0.2, 0.17, 0.17))
    r.fill("#f0e4c8", r.oval(2.14, 0.2, 0.05, 0.05))
    r.fill("#c8392e", r.line(1.99, 0.12, 1.68, 0.05, 0.08))
    r.fill("#6a5836", r.box(0.28, 0.0, 0.74, 0.14))
    r.fill("#efe9da", r.box(0.2, 0.86, 0.66, 1.14))                              # a price card, too small to read
    for k in range(3):
        r.shade(r.box(0.26, 0.91 + 0.07 * k, 0.6, 0.93 + 0.07 * k), "#3a3a44", 0.6)
    for x in (0.0, 0.86, 1.78, 2.62):
        r.fill(WOOD, r.box(x, 0, x + 0.06, 1.28))
    r.fill(WOOD, r.box(0, 1.2, 2.68, 1.28) + r.box(0, 0, 2.68, 0.05))
    p["side"] = r = ot.block(s, "booth side window", 2.3, 1.28, 70)
    op.pane(r, 0, 0, 2.3, 1.28, blind=0.45)
    r.fill("#c8392e", r.box(0.3, 0.1, 0.85, 0.34))                               # spare rolls and a coat on its peg
    r.fill("#4a4030", r.poly([(1.45, 0.2), (1.95, 0.2), (1.85, 0.95), (1.55, 0.95)]))
    for x in (0.0, 1.12, 2.24):
        r.fill(WOOD, r.box(x, 0, x + 0.06, 1.28))
    r.fill(WOOD, r.box(0, 1.2, 2.3, 1.28) + r.box(0, 0, 2.3, 0.05))
    p["wood"] = r = ot.strip(s, "painted wood", 8.0, 0.34, 64)
    r.fill(WOOD)
    r.mottle(1.0, 0.08, 0.16)
    r.shade(r.box(0, 0.16, 8, 0.18), "#2a1a0c", 0.5)
    p["counter"] = r = ot.flat(s, "counter", "#8a6238", 0.2)
    p["concrete"] = r = ot.flat(s, "concrete", "#a4a097", 0.16)
    p["header"] = r = ot.block(s, "booth header", 2.1, 0.26, 90)
    r.fill("#efe8d4")
    r.fill("#c8392e", r.box(0, 0, 2.1, 0.035) + r.box(0, 0.225, 2.1, 0.26))
    r.mottle(0.4, 0.1, 0.08)
    p["roof"] = r = ot.block(s, "booth roof", 3.6, 1.95, 48)
    op.shingles(r, ROOF, row=0.2, tab=0.3)
    r.mottle(1.0, 0.7, 0.1)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.3)), "#1a2418", 0.4)
    return p


def pier_parts(t, p, sx, face, far):
    out = 1 if sx > 0 else -1
    t.box((sx, 2.75, 0.0), (1.6, 4.3, 1.6), face, sides="SNEW")
    if far:
        t.box((sx, 5.05, 0.0), (1.96, 0.34, 1.96), p["lime"], sides="SNEW")
        t.box((sx + out * 2.4, 0.85, 0.0), (3.4, 1.7, 0.56), p["wing"], sides="SNU", per={"U": p["lime top"]})
        t.box((sx, 5.7, 0.0), (0.56, 0.9, 0.56), p["globe"], sides="SNEW")
        return
    t.box((sx, 5.05, 0.0), (1.96, 0.34, 1.96), p["lime"], sides="SNEWUD", per={"U": p["lime top"], "D": p["lime top"]})
    t.box((sx + out * 2.4, 0.85, 0.0), (3.4, 1.7, 0.56), p["wing"], sides="SNEWU", per={"U": p["lime top"]})
    t.box((sx, 0.30, 0.0), (1.9, 0.8, 1.9), p["lime"], sides="SNEWU", per={"U": p["lime top"]})
    t.box((sx + out * 2.4, 1.76, 0.0), (3.55, 0.16, 0.68), p["lime"], sides="SNEWU", per={"U": p["lime top"]})
    t.box((sx, 5.42, 0.0), (0.34, 0.44, 0.34), p["steel"], sides="SNEW")
    bits.globe(t, p["globe"], sx, 5.9, 0.0, 0.36, 0.36, 8)


def booth(t, p, far):
    x, z = 9.0, 1.8
    if not far:
        t.box((x, 0.68, z), (2.9, 0.96, 2.5), p["booth"], sides="SNEW")
    if far:
        t.box((x, 1.32, z), (2.9, 2.3, 2.5), p["booth"], sides="SNEW")
    else:
        t.box((x, 1.85, z), (2.68, 1.28, 2.28), p["window"], sides="SNEW", per={k: p["side"] for k in "NEW"})
    t.box((x, 2.62, z), (3.1, 0.34, 2.7), p["wood"], sides="SNEW" if far else "SNEWD")
    y0, y1 = 2.78, 3.88
    a, b, c, d = x - 1.8, x + 1.8, z - 1.6, z + 1.6
    r = p["roof"]
    sh.shape(t, r, [(a, y0, d), (b, y0, d), (x + 0.22, y1, z), (x - 0.22, y1, z)], [(0, 0), (3.6, 0), (2.02, 1.95), (1.58, 1.95)])
    sh.shape(t, r, [(b, y0, c), (a, y0, c), (x - 0.22, y1, z), (x + 0.22, y1, z)], [(0, 0), (3.6, 0), (2.02, 1.95), (1.58, 1.95)])
    sh.shape(t, r, [(b, y0, d), (b, y0, c), (x + 0.22, y1, z)], [(0.2, 0), (3.4, 0), (1.8, 1.95)])
    sh.shape(t, r, [(a, y0, c), (a, y0, d), (x - 0.22, y1, z)], [(0.2, 0), (3.4, 0), (1.8, 1.95)])
    if far:
        return
    t.flat_up(a, b, c, d, y0, p["wood"], down=True, whole=True)
    t.box((x, 0.10, z), (3.4, 0.2, 3.0), p["concrete"], sides="SNEWU")
    t.box((x, 1.18, z), (3.1, 0.12, 2.7), p["counter"], sides="SNEWUD")
    for dx in (-1.35, 1.35):
        for dz in (-1.15, 1.15):
            t.box((x + dx, 1.85, z + dz), (0.16, 1.35, 0.16), p["wood"], sides="SNEW")
    t.face("south", x - 1.05, x + 1.05, 2.49, 2.75, z + 1.39, p["header"], whole=True)
    t.box((x, y1 + 0.04, z), (0.5, 0.08, 0.1), p["steel"], sides="SNEWU")


def model(t, p, st, far):
    pier_parts(t, p, -5.75, p["pier a"], far)
    pier_parts(t, p, 5.75, p["pier b"], far)
    booth(t, p, far)
    t.box((0.0, 6.65, 0.0), (8.2, 1.5, 0.72), p["sign"], sides="SNU" if far else "SNEWUD", per={k: p["steel"] for k in "EWUD"})
    if far:                                                                      # the arch as its two chords
        for a, b in ((-HALF, 0.0), (0.0, HALF)):
            for k in (0, 1):
                bits.beam(t, p["steel"], (a, arch_y(a)[k], 0), (b, arch_y(b)[k], 0), 0.5, 0.18, skip="ud")
        return
    bits.beam(t, p["steel"], (0, 7.3, 0), (0, 9.2, 0), 0.16)
    bits.globe(t, p["globe"], 0.0, 9.24, 0.0, 0.3, 0.26)
    for z in (-0.28, 0.28):
        cut.quad(t, [(-HALF, LO, z), (HALF, LO, z), (HALF, HI, z), (-HALF, HI, z)], [(0, 0), (9.9, 0), (9.9, HI - LO), (0, HI - LO)])
    for sx in (-HALF, HALF):                                                     # the shoes bolted to the piers
        t.box((sx, 4.7, 0.0), (0.14, 1.2, 0.8), p["steel"], sides="SNEWUD")
        for i in range(2):                                                       # the chords tied across
            t.box((sx * 0.999, arch_y(sx)[i], 0.0), (0.1, 0.1, 0.56), p["steel"], sides="EWUD")
    for x in (-2.97, 0.0, 2.97):
        if x:
            t.box((x, arch_y(x)[1], 0.0), (0.1, 0.1, 0.56), p["steel"], sides="EWUD")


cut = oc_cutout.Cutout(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "oxgate_fair_gate_painted_cutout.png"),
                       2 * HALF, HI - LO, 90, lattice, base=STEEL)

ot.build(__file__, "oxgate_fair_gate", {"": {"seed": 223}}, paint, model,
         "Oxgate's fairground gate, painted: two limestone-capped brick piers with lamp globes and wing walls, a see-through "
         "lattice arch over a 9.6 m drive with blank name boards, and a shingled ticket booth with its seller at the window.")
