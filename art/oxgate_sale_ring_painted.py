"""Oxgate's sale ring, painted: the twelve-sided board auction barn at Yard End, its boards, tin and clerestory as pictures.

Run with:  python3 art/build.py oxgate_sale_ring_painted
Today's shape and solid (art/oxgate.py, the shipped model's). Sale day was yesterday: the lot board is half wiped, the
auctioneer's lamp is still on up in one window, straw and mud are tracked from the door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_glbsolid
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

SIDES, RAD, WALL_H = 12, 7.0, 3.6
APO = math.cos(math.pi / SIDES)
CHORD = 2 * RAD * math.sin(math.pi / SIDES)
RED, TIN = "#8e4434", "#8f9599"
sys.modules["glb of the sale ring"] = oc_glbsolid.solid("oxgate_sale_ring")


def corner(k, r):
    a = 2 * math.pi * k / SIDES
    return (math.sin(a) * r, math.cos(a) * r)


def paint(s, st):
    p = {}
    wide = SIDES * CHORD
    p["wall"] = r = ot.block(s, "wall", wide, WALL_H, 23)
    r.fill(RED)
    x = 0.0
    while x < wide:
        w = float(r.rng.uniform(0.2, 0.3))
        r.shade(r.box(x, 0, x + 0.035, WALL_H), "#2a140e", 0.6)
        r.light(r.box(x + 0.035, 0, x + 0.07, WALL_H), "#ffd8b0", 0.3)
        if r.rng.random() < 0.09:                                                # a board replaced, never painted
            r.fill("#9a8468", r.box(x + 0.04, 0, x + w, float(r.rng.uniform(1.0, 3.0))), 0.9)
        x += w
    r.mottle(3.0, 1.5, 0.14)
    r.shade(r.noise(0.5, 1.8) * (1 - op.ramp(r.Y, 0.2, 2.2)), "#c8b498", 0.3)     # paint gone low down
    r.fill("#d9d0bc", r.box(0, WALL_H - 0.24, wide, WALL_H))
    r.shade(r.box(0, WALL_H - 0.55, wide, WALL_H - 0.24), "#2a140e", 0.45)
    for k in range(SIDES + 1):
        r.fill("#d9d0bc", r.box(CHORD * k - 0.09, 0, CHORD * k + 0.09, WALL_H))
        r.shade(r.box(CHORD * k + 0.09, 0, CHORD * k + 0.17, WALL_H), "#2a140e", 0.45)
    for i in range(SIDES):                                                       # a small high window in every other side
        c = CHORD * (i + 0.5)
        if i % 2 == 0:
            continue
        r.fill("#d9d0bc", r.box(c - 0.75, 1.85, c + 0.75, 2.85))
        ot.glazing(r, c - 0.62, 1.96, c + 0.62, 2.74, 3, "#8a8272", lit=i in (1, 9))
        r.drip(c - 0.5, 1.85, 0.9, 0.2, "#3a2018", 0.4)
    c = CHORD * 0.5                                                              # the front side's left and right halves
    front = [c, wide - CHORD * 0.5]                                              # (the door is on the corner at 0)
    r.fill("#d9d0bc", r.box(1.15, 1.0, 2.75, 2.45))                             # lot board, chalk half wiped
    r.fill("#2c3330", r.box(1.25, 1.1, 2.65, 2.35))
    for k in range(5):
        r.light(r.box(1.35, 2.15 - 0.22 * k, 1.35 + float(r.rng.uniform(0.3, 1.1)), 2.19 - 0.22 * k), "#e8e4d8", 0.55 if k < 3 else 0.2)
    for j, col in enumerate(("#e8dcb4", "#d8b45c", "#e4e0d0")):                   # sale bills, weathered, no words
        x0 = wide - 2.8 + 0.55 * j
        r.fill(col, r.box(x0, 1.25 + 0.1 * (j % 2), x0 + 0.45, 1.95 + 0.1 * (j % 2)))
        r.fill("#6a3a2a", r.box(x0 + 0.06, 1.75 + 0.1 * (j % 2), x0 + 0.39, 1.86 + 0.1 * (j % 2)))
        for k in range(3):
            r.fill("#5a5248", r.box(x0 + 0.07, 1.38 + 0.1 * k, x0 + 0.36, 1.41 + 0.1 * k))
    r.shade((1 - op.ramp(r.Y, 0.0, 0.9)) * (0.35 + 0.65 * r.noise(0.9, 0.4)), "#4a3420", 0.6)
    for _ in range(140):
        x, y = float(r.rng.uniform(0, wide)), float(r.rng.uniform(0.02, 0.22))
        r.fill("#c9a95a", r.line(x, y, x + float(r.rng.uniform(-0.2, 0.2)), y + float(r.rng.uniform(0.02, 0.14)), 0.025), 0.8)

    p["roof"] = r = ot.block(s, "roof", wide * 1.07, 6.0, 16)
    r.fill(TIN)
    W = wide * 1.07
    for k in range(int(W / 0.3)):
        r.light(r.box(0.3 * k, 0, 0.3 * k + 0.07, 6), "#ffffff", 0.22)
        r.shade(r.box(0.3 * k + 0.12, 0, 0.3 * k + 0.2, 6), "#3c444c", 0.3)
    r.mottle(3.0, 2.0, 0.13)
    r.shade(r.noise(1.6, 3.0).clip(0, 1) ** 2 * (1 - op.ramp(r.Y, 0.5, 5.0)), "#8a4a24", 0.7)
    for _ in range(30):
        x, y = float(r.rng.uniform(0, W)), float(r.rng.uniform(1.5, 6.0))
        r.drip(x, y, float(r.rng.uniform(0.8, 2.5)), 0.16, "#8a5530", 0.5)
    r.shade(r.box(0, 3.0, W, 3.08), "#3c3a36", 0.4)
    for k in range(SIDES + 1):
        r.fill("#aeb4b8", r.box(W / SIDES * k - 0.12, 0, W / SIDES * k + 0.12, 6))
    r.shade(r.box(0, 0, W, 0.14), "#2a2018", 0.5)

    p["lantern"] = r = ot.block(s, "lantern", 3.0, 1.0, 48)
    r.fill(RED)
    r.mottle(0.5, 0.5, 0.1)
    for k in range(4):
        ot.glazing(r, 0.2 + 0.68 * k, 0.28, 0.76 + 0.68 * k, 0.82, 1, "#d9d0bc", lit=k == 2)
    r.fill("#d9d0bc", r.box(0, 0.9, 3, 1.0))
    p["gable"] = r = ot.block(s, "gable", 3.4, 0.9, 40)
    r.fill(RED)
    for k in range(14):
        r.shade(r.box(0.25 * k, 0, 0.25 * k + 0.03, 0.9), "#2a140e", 0.6)
    r.fill("#24201c", r.box(1.45, 0.14, 1.95, 0.5))
    for k in range(4):
        r.fill("#c8c0ac", r.box(1.45, 0.17 + 0.09 * k, 1.95, 0.21 + 0.09 * k))
    p["door"] = r = ot.block(s, "door", 1.6, 2.2, 56)
    r.fill("#6a5236")
    for k in range(8):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.02, 2.2), "#24180c", 0.7)
    r.mottle(0.2, 0.9, 0.16)
    r.fill("#7a6248", r.line(0.12, 0.3, 1.48, 1.9, 0.14))
    for y in (0.22, 1.9):
        r.fill("#7a6248", r.box(0, y, 1.6, y + 0.14))
        r.fill("#2b2825", r.box(0, y + 0.04, 0.7, y + 0.1))
    r.fill("#2b2825", r.oval(1.38, 1.05, 0.06, 0.06))
    r.shade(1 - op.ramp(r.Y, 0, 0.6), "#4a3420", 0.6)
    p["trim"] = ot.flat(s, "trim", "#d9d0bc", 0.12)
    p["step"] = r = ot.flat(s, "step", "#9a958a", 0.14, 96, 48, (2.2, 1.0))
    r.shade(r.oval(1.1, 0.4, 0.7, 0.45, 0.2) * r.noise(0.2, 0.2), "#5a4026", 0.8)
    return p


def model(t, p, st, far):
    wall, roof = p["wall"], p["roof"]
    for k in range(SIDES):                                                       # corner 0 is the front (+z), where the door is
        a, b = corner(k, RAD), corner(k + 1, RAD)
        # the door stands on a corner in today's model's frame: walls run between the corners as today's do
        u0, u1 = wall.mw * k / SIDES, wall.mw * (k + 1) / SIDES
        light = 0.93 + 0.07 * math.cos(2 * math.pi * (k + 0.5) / SIDES - 0.4)
        sh.shape(t, wall, [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], WALL_H, b[1]), (a[0], WALL_H, a[1])],
                 [(u0, 0), (u1, 0), (u1, WALL_H), (u0, WALL_H)], light)
        lo, hi = RAD * 1.07, RAD * 0.25
        a, b = corner(k, lo), corner(k + 1, lo)
        c, d = corner(k + 1, hi), corner(k, hi)
        u0, u1 = roof.mw * k / SIDES, roof.mw * (k + 1) / SIDES
        um, half = (u0 + u1) / 2, (u1 - u0) / 2 * 0.25
        sh.shape(t, roof, [(a[0], WALL_H - 0.06, a[1]), (b[0], WALL_H - 0.06, b[1]), (c[0], WALL_H + 1.64, c[1]), (d[0], WALL_H + 1.64, d[1])],
                 [(u0, 0), (u1, 0), (um + half, 6.0), (um - half, 6.0)])
        if not far:                                                              # under the eave
            e, f = corner(k + 1, RAD), corner(k, RAD)
            sh.shape(t, p["trim"], [(b[0], WALL_H - 0.06, b[1]), (a[0], WALL_H - 0.06, a[1]), (f[0], WALL_H - 0.06, f[1]), (e[0], WALL_H - 0.06, e[1])],
                     [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 0.45)
    t.box((0, WALL_H + 1.9, 0), (3.0, 1.0, 3.0), p["lantern"], sides="SNEW")
    y0, y1 = WALL_H + 2.4, WALL_H + 3.3
    for side in (-1, 1):                                                         # the lantern's roof, ridge along x
        q = [(-1.7 * side, y0, 1.7 * side), (1.7 * side, y0, 1.7 * side), (1.7 * side, y1, 0), (-1.7 * side, y1, 0)]
        sh.shape(t, roof, q, [(0, 0), (3.4, 0), (3.4, 1.9), (0, 1.9)])
        x = 1.5 * side
        sh.shape(t, p["gable"], [(x, y0, 1.5 * side), (x, y0, -1.5 * side), (x, y1 - 0.1, 0)], [(0.2, 0), (3.2, 0), (1.7, 0.8)])
    door_z = RAD + 0.02                                                          # proud of the corner, as today's
    t.box((0, 1.1, door_z), (1.6, 2.2, 0.1), p["door"], sides="S" if far else "SEWU", per={q: p["trim"] for q in "EWU"})
    if far:
        return
    t.box((0, 0.06, RAD + 0.5), (2.2, 0.12, 1.0), p["step"], sides="SEWU")


ot.build(__file__, "glb of the sale ring", {"": {"seed": 1921}}, paint, model,
         "Oxgate's sale ring, painted: twelve sides of weathered red boards, a ribbed tin roof, a raised lantern, the plank door shut, "
         "a chalk lot board and sale bills by it.")
