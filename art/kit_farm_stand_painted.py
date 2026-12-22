"""The roadside farm stand, painted: the planks, the tin, the corn and the squash are pictures.

Run with:  python3 art/build.py kit_farm_stand_painted
Today's shape and solid (art/kit_farm_stand.py), on art/lib/oc_trade.py. Whoever is out of work that summer minds it:
a lay-by and a table, an honor box with a card reader zip-tied to it. The price board stays blank.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

PLANK, DARKW, CRATE = "#8f6b48", "#5c422c", "#ab8456"


def wood(r, base, board):
    r.fill(base)
    r.mottle(0.5, 0.05, 0.14)
    a = board
    while a < r.mh:
        r.shade(r.box(0, a, r.mw, a + 0.012), "#2e1c0e", 0.75)
        a += board


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "counter front", 2.56, 0.85, 150)
    wood(r, PLANK, 0.17)
    for x in (0.12, 1.28, 2.44):
        for y in (0.085, 0.255, 0.425, 0.595, 0.765):
            r.fill("#2a1c12", r.oval(x, y, 0.012, 0.012))
    r.fill("#d9cdb0", r.box(1.5, 0.3, 2.2, 0.66), 0.92)                           # a card, crayoned: two ears of corn
    for x in (1.68, 2.0):
        r.fill("#d8a828", r.oval(x, 0.48, 0.06, 0.13))
        r.fill("#4b753c", r.line(x - 0.02, 0.34, x - 0.11, 0.55, 0.035))
        r.fill("#4b753c", r.line(x + 0.02, 0.34, x + 0.11, 0.55, 0.035))
    r.shade((1 - op.ramp(r.Y, 0.0, 0.35)) * (0.4 + 0.6 * r.noise(0.2, 0.15)), "#5a3c20", 0.7)
    p["end"] = r = ot.block(s, "counter end", 0.86, 0.85, 150)
    wood(r, PLANK, 0.17)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.35)), "#5a3c20", 0.6)
    p["top"] = r = ot.block(s, "counter top", 2.72, 0.98, 120)
    wood(r, "#76563a", 0.24)
    r.shade(r.oval(1.5, 0.5, 0.4, 0.25, 0.8), "#3a2414", 0.35)
    r.light(r.noise(0.08, 0.04) ** 5, "#e8d0a0", 0.5)
    p["timber"] = ot.flat(s, "posts", DARKW, 0.18)
    p["tin"] = r = ot.block(s, "tin roof", 3.12, 1.68, 110)
    r.fill("#888e92")
    r.mottle(0.7, 0.5, 0.1, warm=False)
    x = 0.0
    while x < 3.12:
        r.shade(r.box(x, 0, x + 0.05, 1.68, 0.02), "#4a4e56", 0.6)
        r.light(r.box(x + 0.07, 0, x + 0.11, 1.68, 0.02), alpha=0.3)
        x += 0.156
    r.shade(r.oval(0.6, 0.4, 0.45, 0.5, 0.8), "#8a4418", 0.7)
    r.shade(r.oval(2.5, 1.4, 0.3, 0.3, 0.8), "#8a4418", 0.55)
    r.shade(r.box(0, 0, 3.12, 0.07), "#6a3414", 0.7)
    p["board"] = r = ot.block(s, "price board", 2.28, 0.42, 150)
    r.fill(DARKW)
    r.fill("#f0ead6", r.box(0.07, 0.05, 2.21, 0.37))
    r.mottle(0.3, 0.12, 0.08)
    r.raised(0.1, 0.08, 2.18, 0.34, 0.015, sunk=True)
    for x, c in ((0.25, "#cf6c2a"), (2.03, "#e0b83a")):
        r.fill(c, r.oval(x, 0.21, 0.085, 0.085))
        r.fill("#4b753c", r.line(x, 0.27, x + 0.06, 0.33, 0.028))
    r.drip(1.4, 0.36, 0.25, 0.04, alpha=0.4)
    p["crate"] = r = ot.block(s, "crate side", 0.64, 0.24, 200)
    r.fill(CRATE)
    r.mottle(0.2, 0.03, 0.14)
    r.fill("#1e140c", r.box(0.07, 0.095, 0.57, 0.135))
    for x in (0.0, 0.595):
        r.fill("#7a5a38", r.box(x, 0, x + 0.045, 0.24))
    r.fill("#2a1c10", r.box(0, 0, 0.64, 0.012), 0.8)
    p["corn"] = r = ot.block(s, "corn", 0.64, 0.5, 190)
    r.fill("#3c5c2c")
    for row, y in enumerate((0.1, 0.25, 0.4)):
        for k in range(4):
            x = 0.09 + 0.15 * k + 0.04 * (row % 2)
            a = float(r.rng.uniform(-0.05, 0.05))
            r.fill("#e3bc3c", r.line(x - a, y - 0.07, x + a, y + 0.07, 0.085))
            for j in range(-3, 4):
                r.shade(r.line(x - 0.035, y + 0.02 * j, x + 0.035, y + 0.02 * j, 0.005), "#8a6a10", 0.5)
            r.fill("#6a8a3a", r.line(x - a - 0.05, y - 0.03, x - a, y - 0.09, 0.03))
    p["squash"] = r = ot.block(s, "squash", 0.64, 0.5, 190)
    r.fill("#3a2a18")
    for k in range(12):
        x, y = 0.09 + 0.155 * (k % 4) + float(r.rng.uniform(-0.02, 0.02)), 0.09 + 0.16 * (k // 4)
        c = ("#cf6c2a", "#cf6c2a", "#395932", "#d89a30")[int(r.rng.integers(4))]
        r.fill(c, r.oval(x, y, 0.08, 0.072))
        for j in (-0.035, 0.0, 0.035):
            r.shade(r.line(x + j * 0.5, y - 0.06, x + j * 1.5, y, 0.007), "#4a2a08", 0.5)
            r.shade(r.line(x + j * 1.5, y, x + j * 0.5, y + 0.06, 0.007), "#4a2a08", 0.5)
        r.light(r.oval(x - 0.025, y + 0.025, 0.02, 0.016, 0.8), alpha=0.5)
        r.fill("#5a6a30", r.oval(x, y + 0.004, 0.014, 0.014))
    p["orange"] = ot.flat(s, "pumpkin", "#c8661f", 0.2, metres=(0.3, 0.3))
    p["green"] = ot.flat(s, "green squash", "#3d5c34", 0.2, metres=(0.3, 0.3))
    p["cash"] = r = ot.block(s, "cash box", 0.3, 0.22, 300)
    r.fill("#2d4c39")
    r.mottle(0.1, 0.1, 0.12)
    r.fill("#14100e", r.box(0.07, 0.185, 0.23, 0.2))
    r.fill("#1d2024", r.box(0, 0.09, 0.3, 0.125))                                 # the zip tie
    r.fill("#d9dde0", r.box(0.085, 0.03, 0.215, 0.165))                           # the reader
    r.fill("#36c9c2", r.box(0.105, 0.115, 0.195, 0.148))
    for k in range(3):
        r.fill("#55606a", r.oval(0.12 + 0.03 * k, 0.07, 0.009, 0.009))
    op.glows(r, 0.105, 0.115, 0.195, 0.148)
    p["solar"] = r = ot.block(s, "solar panel", 0.22, 0.19, 300)
    r.fill("#1d2d45")
    for k in range(5):
        r.fill("#8a9ab0", r.box(0.044 * k, 0, 0.044 * k + 0.006, 0.19))
        r.fill("#8a9ab0", r.box(0, 0.047 * k, 0.22, 0.047 * k + 0.005))
    r.light(r.line(0.02, 0.02, 0.2, 0.17, 0.03, 0.01), "#cfe6f0", 0.35)
    return p


def sloped(t, x0, x1, zf, yf, zb, yb, thick, top, edge, under=True):
    sh.shape(t, top, [(x0, yf + thick, zf), (x1, yf + thick, zf), (x1, yb + thick, zb), (x0, yb + thick, zb)],
             [(0, 0), (top.mw, 0), (top.mw, top.mh), (0, top.mh)])
    if under:
        sh.shape(t, top, [(x0, yb, zb), (x1, yb, zb), (x1, yf, zf), (x0, yf, zf)], [(0, 0), (top.mw, 0), (top.mw, top.mh), (0, top.mh)], 0.6)
        sh.shape(t, edge, [(x0, yf, zf), (x1, yf, zf), (x1, yf + thick, zf), (x0, yf + thick, zf)], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])


def model(t, p, st, far):
    t.box((0, 0.425, 0), (2.56, 0.85, 0.86), p["front"], sides="SNEW", per={"E": p["end"], "W": p["end"]})
    t.box((0, 0.88, 0), (2.72, 0.06, 0.98), p["timber"], sides="SU" if far else "SNEWUD", per={"U": p["top"]})
    for x in (-1.22, 1.22):
        t.box((x, 1.19, 0.39), (0.09, 2.38, 0.09), p["timber"], sides="SE" if far else "SNEW")
        t.box((x, 1.01, -0.39), (0.09, 2.02, 0.09), p["timber"], sides="SE" if far else "SNEW")
    sloped(t, -1.56, 1.56, 0.78, 2.48, -0.78, 1.96, 0.05, p["tin"], p["timber"])
    t.box((0, 2.08, 0.47), (2.28, 0.42, 0.07), p["board"], sides="S" if far else "SNEWUD",
          per={k: p["timber"] for k in "NEWUD"})
    for x, top in ((-0.84, "corn"), (-0.08, "squash")):
        t.box((x, 1.02, 0.04), (0.64, 0.22, 0.5), p["crate"], sides="SU" if far else "SNEWU", per={"U": p[top]})
    t.box((-0.88, 0.12, 0.72), (0.6, 0.24, 0.44), p["crate"], sides="SU" if far else "SNEWU", per={"U": p["squash"]})
    t.box((0.9, 1.02, 0.11), (0.3, 0.22, 0.3), p["cash"], sides="S" if far else "SNEWU",
          per={k: p["green"] for k in "NEWU"})
    if far:
        return
    t.box((0, 2.34, 0.39), (2.6, 0.09, 0.09), p["timber"], sides="SNUD")
    t.box((0, 1.98, -0.39), (2.6, 0.09, 0.09), p["timber"], sides="SNUD")
    for x, y, z, w, c in ((-1.0, 0.31, 0.72, 0.22, "orange"), (-0.74, 0.3, 0.72, 0.2, "green"),
                          (-0.22, 1.18, -0.02, 0.2, "orange"), (0.07, 1.165, 0.1, 0.19, "green")):
        t.box((x, y, z), (w, w * 0.75, w), p[c], sides="SNEWU")
    t.box((0.9, 1.21, 0.06), (0.04, 0.16, 0.04), p["timber"], sides="SNEW")
    sloped(t, 0.79, 1.01, 0.16, 1.21, 0.0, 1.31, 0.035, p["solar"], p["timber"])


ot.build(__file__, "kit_farm_stand", {"": {"seed": 101}}, paint, model,
         "The roadside farm stand, painted: plank counter, tin roof on four posts, crates of corn and squash, a blank price "
         "board and the honor box with its card reader and solar panel.")
