"""The glass works' half bridge, painted: 22 m of covered conveyor from the batch house to the forming hall.

Run with:  python3 art/build.py oxgate_conveyor_half_painted
Sister of art/kit_conveyor_bridge.py (44 m): the same 3 m gallery, 5 m clear underneath, a braced leg near each end.
The east end (+x) goes into the batch house's collar, the west end lands flanged on a blank wall. Zero on the ground
at the middle: the legs stand 9.6 m each way, so the works lane (x -2.5..4.5 from zero) is bare. The truss, the
windows, the rust and the spilled soda ash are paint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

H, Y0, TOP, RIDGE, W = 11.0, 5.0, 7.9, 8.55, 1.5
LEGS = (-9.6, 9.6)


def legs_solid(b):
    b.gable((0.0, TOP, 0.0), (2 * H, 2 * W + 0.24), RIDGE - TOP, b.first, ridge="x", solid=True)
    for x in (-6.0, 3.0):
        b.hit((x, RIDGE + 0.2, 0.0), (0.42, 0.6, 0.42))      # the vents
    for lx in LEGS:
        for k in (-1, 1):
            b.beam((lx, 0.65, k * 1.62), (lx, 4.75, k * 1.28), 0.32, 0.32, b.first, solid=True)


BOXES = [(-H, H, Y0, TOP, -W, W)]
for lx in LEGS:
    BOXES.append((lx - 0.28, lx + 0.28, 4.66, Y0, -1.64, 1.64))
    for k in (-1, 1):
        BOXES.append((lx - 0.43, lx + 0.43, -0.45, 0.69, k * 1.62 - 0.43, k * 1.62 + 0.43))
sys.modules["its own legs"] = sh.own_solid("oxgate_conveyor_half_painted", BOXES, legs_solid)


def paint(s, st):
    p = {}

    def side(name, hatch):
        r = ot.block(s, name, 22.0, 2.9, 46)
        r.fill("#8e969b")
        f = (r.X / 0.5) % 1.0
        r.shade(f < 0.2, "#4a545c", 0.35)
        r.light((f >= 0.2) & (f < 0.4), "#f4f6f0", 0.25)
        r.mottle(2.4, 1.0, 0.18)
        for k in range(12):
            r.drip(float(r.rng.uniform(0.2, 21.8)), float(r.rng.uniform(1.6, 2.7)), float(r.rng.uniform(0.5, 1.5)), float(r.rng.uniform(0.07, 0.18)), "#7a4420", 0.5)
        for x in (1.4, 5.4, 9.8, 14.2, 18.6):                    # wired glass, one pane boarded
            x += 0.45
            r.fill("#282f33", r.box(x - 0.1, 1.2, x + 1.6, 2.2))
            if hatch and x > 14 and x < 16:
                r.fill("#8a744e", r.box(x, 1.3, x + 1.5, 2.1))
                r.fill("#4a3a24", r.line(x, 1.35, x + 1.5, 2.05, 0.1))
                continue
            r.fill("#243540", r.box(x, 1.3, x + 1.5, 2.1))
            r.light(r.line(x + 0.2, 1.35, x + 0.8, 2.05, 0.18, 0.1), alpha=0.25)
            r.fill("#282f33", r.box(x + 0.72, 1.3, x + 0.78, 2.1))
            op.glows(r, x, 1.3, x + 1.5, 2.1)
        for k in range(5):                                       # the truss, its posts and its shadow
            a, b = 4.4 * k, 4.4 * (k + 1)
            y0, y1 = (0.3, 2.62) if k % 2 == 0 else (2.62, 0.3)
            r.shade(r.line(a + 0.1, y0 - 0.1, b + 0.1, y1 - 0.1, 0.16), "#14181c", 0.35)
            r.fill("#394348", r.line(a, y0, b, y1, 0.15))
        for k in range(6):
            x = min(21.9, max(0.1, 4.4 * k))
            r.fill("#394348", r.box(x - 0.11, 0, x + 0.11, 2.9))
            r.light(r.box(x - 0.09, 0, x - 0.04, 2.9), alpha=0.25)
            for y in (0.34, 2.56):
                r.fill("#9aa4a8", r.oval(x, y, 0.035, 0.035))
        r.fill("#394348", r.box(0, 0, 22, 0.3))
        r.fill("#394348", r.box(0, 2.68, 22, 2.9))
        r.fill("#d4a42c", r.box(0.6, 0.06, 21.4, 0.22))
        for k in range(30):
            x = 0.7 + 0.7 * k
            r.fill("#1b1d1f", r.line(x, 0.06, x + 0.18, 0.22, 0.09), 0.85)
        r.fill("#e4e0d0", r.oval(20.8, 1.2, 1.6, 1.0, 0.9), 0.4)     # soda ash leaking at the batch house end
        r.fill("#e4e0d0", r.oval(21.7, 0.5, 0.9, 0.5, 0.9), 0.5)
        r.mottle(0.12, 0.12, 0.05)
        return r

    p["south"] = side("gallery south", True)
    p["north"] = side("gallery north", False)
    p["under"] = r = ot.block(s, "deck underside", 22.0, 3.0, 20)
    r.fill("#282f33")
    r.mottle(1.5, 0.8, 0.22)
    for k in range(12):
        r.light(r.box(0.1 + 2.0 * k, 0, 0.24 + 2.0 * k, 3.0), "#aeb8bc", 0.28)
    r.fill("#394348", r.box(0, 1.4, 22, 1.6))
    r.fill("#c8c4b4", r.oval(19.5, 1.0, 2.0, 0.8, 0.9), 0.3)
    p["roof"] = r = ot.block(s, "roof sheets", 22.0, 1.75, 30)
    r.fill("#5c6469")
    for k in range(37):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.12, 1.75), "#1c2024", 0.45)
        r.light(r.box(0.6 * k + 0.12, 0, 0.6 * k + 0.18, 1.75), alpha=0.18)
    r.mottle(2.0, 0.8, 0.2)
    r.fill("#8a5a30", r.oval(6.5, 0.4, 1.4, 0.35, 0.8), 0.5)
    r.fill("#c8c4b4", r.oval(20.5, 0.8, 2.2, 0.9, 0.9), 0.35)
    p["end"] = r = yd.plain(s, "gallery end", "#747d82", 0.2, (3.0, 2.9), 24)
    p["steel"] = r = yd.plain(s, "leg steel", "#3c474e", 0.22, (0.6, 4.2), 40)
    r.fill("#8a4a20", r.oval(0.3, 0.5, 0.35, 0.4, 0.9), 0.55)
    p["flange"] = r = yd.plain(s, "flange", "#282f33", 0.2, (3.1, 2.9), 24)
    for k in range(8):
        r.fill("#8e969b", r.oval(0.14, 0.2 + 0.36 * k, 0.05, 0.05))
        r.fill("#8e969b", r.oval(2.96, 0.2 + 0.36 * k, 0.05, 0.05))
    p["concrete"] = yd.plain(s, "pier concrete", "#929088", 0.22, (0.86, 1.14), 40)
    p["vent"] = r = yd.plain(s, "vent", "#8e969b", 0.2, (0.55, 0.6), 40)
    for k in range(4):
        r.fill("#3a4248", r.box(0.03, 0.08 + 0.1 * k, 0.52, 0.12 + 0.1 * k))
    return p


def model(t, p, st, far):
    t.face("south", -H, H, Y0, TOP, W, p["south"], whole=True, ground=False)
    t.face("north", -H, H, Y0, TOP, -W, p["north"], whole=True, ground=False)
    r = p["roof"]
    if far:
        t.flat_up(-H, H, -W, W, TOP, r, whole=True)
        for lx in LEGS:                                          # each leg three faces: it shows from every side
            for k in (-1, 1):
                z = k * 1.45
                c = [(lx - 0.18, z + 0.18), (lx + 0.18, z + 0.18), (lx, z - 0.2)]
                for i in range(3):
                    (ax, az), (bx, bz) = c[i], c[(i + 1) % 3]
                    sh.shape(t, p["steel"], [(ax, 0.0, az), (bx, 0.0, bz), (bx, Y0, bz), (ax, Y0, az)],
                             [(0, 0), (0.36, 0), (0.36, 4.2), (0, 4.2)])
        return
    t.flat_up(-H, H, -W, W, Y0, p["under"], down=True, whole=True)
    t.face("west", -W, W, Y0, TOP, -H, p["end"], whole=True, ground=False)
    t.face("east", -W, W, Y0, TOP, H, p["end"], whole=True, ground=False)
    e = W + 0.12
    at = [(0, 0), (22, 0), (22, 1.75), (0, 1.75)]
    sh.shape(t, r, [(-H, TOP, e), (H, TOP, e), (H, RIDGE, 0), (-H, RIDGE, 0)], at)
    sh.shape(t, r, [(H, TOP, -e), (-H, TOP, -e), (-H, RIDGE, 0), (H, RIDGE, 0)], at)
    for x, order in ((-H, (-e, e)), (H, (e, -e))):
        sh.shape(t, p["end"], [(x, TOP, order[0]), (x, TOP, order[1]), (x, RIDGE, 0)], [(0, 0), (3.0, 0), (1.5, 0.65)])
    t.box((-H + 0.06, 6.5, 0.0), (0.12, 2.9, 3.1), p["flange"], sides="SNEUD")      # bolted to the forming hall's wall
    for x in (-6.0, 3.0):
        t.box((x, RIDGE + 0.2, 0.0), (0.42, 0.6, 0.42), p["vent"], sides="SNEWU")
    for lx in LEGS:
        t.box((lx, 4.83, 0.0), (0.56, 0.34, 3.28), p["steel"], sides="SNEWD")
        for k in (-1, 1):
            yd.beam(t, p["steel"], (lx, 0.65, k * 1.62), (lx, 4.70, k * 1.28), 0.32)
            t.box((lx, 0.12, k * 1.62), (0.86, 1.14, 0.86), p["concrete"], sides="SNEWU")
        yd.beam(t, p["steel"], (lx, 2.75, -1.45), (lx, 2.75, 1.45), 0.18)
        for za, ya, zb, yb in ((-1.55, 0.85, 1.40, 2.75), (1.55, 0.85, -1.40, 2.75), (-1.40, 2.75, 1.25, 4.65), (1.40, 2.75, -1.25, 4.65)):
            yd.quad(t, p["steel"], [(lx, ya - 0.06, za), (lx, yb - 0.06, zb), (lx, yb + 0.06, zb), (lx, ya + 0.06, za)], both=True)


ot.build(__file__, "its own legs", {"": dict(seed=877)}, paint, model,
         "The glass works' half conveyor bridge: a covered gallery 22 m along x, 3 m wide, 5 m clear, one braced leg near each end.")
