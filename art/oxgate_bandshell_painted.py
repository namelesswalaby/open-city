"""Oxgate's riverside bandshell, painted: five stepped concrete arches, the oak stage and the players' green room.

Run with:  python3 art/build.py oxgate_bandshell_painted
Today's shape and solid (art/oxgate_bandshell.py). The town band plays Thursdays: their chalk chair marks are still on the
boards, instrument cases and a coat stand painted round the green room, and somebody left the mirror bulbs on.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_bandshell import N_SEG, STAGE_Y

WHITE, SHADE, BASE, INNER, TEAL, OAK = "#e4dfd2", "#c8c2b3", "#9b968c", "#f2ede1", "#3d6b6e", "#8a6642"
RINGS = [(7.70, 2.80, 4.60, 0.58), (6.65, 1.10, 2.95, 1.18), (5.55, -0.55, 1.25, 1.22), (4.40, -2.15, -0.40, 1.28), (3.25, -3.70, -2.00, 1.28)]
GT, TOP = 0.34, STAGE_Y + 3.8                                                    # the green room's walls


def stain(r, runs, amount=0.35):
    r.mottle(2.5, 1.5, 0.08)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0.05, 0.95) * r.mw), float(r.rng.uniform(0.5, 1.0) * r.mh), float(r.rng.uniform(0.2, 0.7) * r.mh),
               float(r.rng.uniform(0.06, 0.22)), "#6a6250", amount)


def paint(s, st):
    p = {}
    p["lip"] = r = ot.strip(s, "arch face", 24.0, 1.3, 42)                        # v 0 is the inner edge
    r.fill(WHITE)
    stain(r, 30, 0.25)
    r.fill(TEAL, r.box(0, 0.1, 24, 0.24))
    r.fill("#c9a14a", r.box(0, 0.28, 24, 0.33))
    for k in range(64):
        r.fill(TEAL, r.oval(0.375 * k + 0.18, 0.24, 0.12, 0.1) * r.box(0, 0.24, 24, 0.4))
    r.shade(r.box(0, 0, 24, 0.09), "#4a4438", 0.5)
    r.light(r.box(0, 0.49, 24, 0.56), alpha=0.6)
    p["shell"] = []
    for i in range(5):
        r = ot.block(s, "ceiling %d" % i, 16.0, 1.9, 24)                         # u round the arch, v from the back to the front
        r.fill(INNER)
        r.mottle(2.0, 0.8, 0.06)
        r.shade(1 - op.ramp(r.Y, 0.0, 1.9), "#8a9aa0", 0.18 + 0.09 * i)
        r.light(r.box(0, 1.65, 16, 1.9), alpha=0.4)
        for k in range(15):
            r.shade(r.box(1.066 * k, 0, 1.066 * k + 0.035, 1.9), "#6a6250", 0.3)
        for k in (2, 5, 9, 12):                                                  # the cove lamps
            r.light(r.oval(1.066 * k + 0.53, 0.35, 0.8, 0.7, 0.5), "#ffe2a0", 0.55)
            r.fill("#fff2c8", r.oval(1.066 * k + 0.53, 0.3, 0.14, 0.09))
        p["shell"].append(r)
    p["outer"] = r = ot.block(s, "outer shell", 26.0, 1.9, 24)
    r.fill(SHADE)
    stain(r, 60, 0.4)
    r.shade(r.noise(1.2, 0.8).clip(0, 1) ** 3 * (op.ramp(r.X, 7, 0) + op.ramp(r.X, 19, 26)), "#5f6a3c", 0.7)
    p["concrete"] = r = ot.strip(s, "concrete", 6.0, 2.0, 48)
    r.fill(WHITE)
    stain(r, 5, 0.3)
    p["pylon"] = r = ot.block(s, "pylon", 1.9, 5.7, 40)
    r.fill(SHADE)
    for x in (0.4, 0.85, 1.3):
        r.fill(WHITE, r.box(x, 0.5, x + 0.2, 5.3))
        r.shade(r.box(x + 0.2, 0.5, x + 0.3, 5.3), "#4a4438", 0.45)
    r.fill(TEAL, r.box(0, 5.15, 1.9, 5.25))
    stain(r, 3)
    r.shade(1 - op.ramp(r.Y, 0.0, 1.2), "#5a5440", 0.4)
    p["base"] = r = ot.strip(s, "plinth", 6.0, 1.1, 48)
    r.fill(BASE)
    r.mottle(1.2, 0.6, 0.12)
    for x in (0.0, 2.0, 4.0):
        r.shade(r.box(x, 0, x + 0.04, 1.1), "#3c3a34", 0.5)
    r.light(r.box(0, 1.0, 6, 1.1), alpha=0.6)
    r.shade((1 - op.ramp(r.Y, 0, 0.5)) * (0.4 + 0.6 * r.noise(0.7, 0.3)), "#48502c", 0.55)
    p["front"] = r = ot.block(s, "apron front", 12.8, 1.1, 64)
    r.fill(BASE)
    r.mottle(1.2, 0.6, 0.1)
    r.fill(TEAL, r.box(0.1, 0.51, 12.7, 0.73))
    r.fill("#f4efe2", r.box(4.5, 0.41, 8.3, 0.83))
    r.raised(4.5, 0.41, 8.3, 0.83, 0.05, sunk=True)
    for x in (4.75, 8.05):
        r.fill("#c9a14a", r.oval(x, 0.62, 0.11, 0.11))
    for k in range(11):                                                          # footlights under the edge
        r.fill("#3a362e", r.box(0.7 + 1.13 * k, 0.93, 1.02 + 1.13 * k, 1.07))
        r.fill("#fff0c0", r.box(0.76 + 1.13 * k, 0.96, 0.96 + 1.13 * k, 1.03))
    r.shade((1 - op.ramp(r.Y, 0, 0.4)) * (0.4 + 0.6 * r.noise(0.7, 0.3)), "#48502c", 0.55)
    p["stage"] = r = ot.block(s, "stage", 16.8, 12.2, 36)                        # x from the left, v from the front edge back
    r.fill(OAK)
    r.mottle(0.2, 2.5, 0.14)
    for k in range(76):
        r.shade(r.box(0.22 * k, 0, 0.22 * k + 0.025, 12.2), "#2e1c0e", 0.5)
    for row, n, rad in ((3.4, 9, 5.6), (4.9, 7, 4.2), (6.4, 5, 2.8)):            # chalk chair marks
        for k in range(n):
            a = math.pi * (0.18 + 0.64 * k / (n - 1))
            x, y = 8.4 - rad * math.cos(a), 3.0 + rad * math.sin(a) * 0.9
            r.fill("#ece8dc", r.line(x - 0.14, y, x + 0.14, y, 0.04) + r.line(x, y - 0.14, x, y + 0.14, 0.04), 0.55)
    r.fill("#4a3018", r.box(7.7, 2.0, 9.1, 3.0), 0.5)                            # where the conductor's box stands
    for _ in range(90):
        x, y = float(r.rng.uniform(1, 15.8)), float(r.rng.uniform(0.3, 7))
        r.fill(("#c4463a", "#e8d060", "#4a8a8a", "#e8e4d8")[int(r.rng.integers(4))], r.box(x, y, x + 0.07, y + 0.05), 0.85)
    r.shade(op.ramp(r.Y, 6.0, 12.2), "#24180c", 0.25)
    p["step"] = r = ot.flat(s, "step", SHADE, 0.12, 96, 48, (2.0, 0.34))
    r.light(r.box(0, 0.29, 2, 0.34), alpha=0.6)
    p["steel"] = ot.flat(s, "rail", "#31363b", 0.1)
    p["teal"] = ot.flat(s, "teal", TEAL, 0.14)
    p["roof"] = r = ot.block(s, "roof", 10.8, 5.2, 24)
    r.fill("#52575c")
    r.mottle(1.5, 1.0, 0.15)
    for k in range(1, 6):
        r.shade(r.box(1.8 * k, 0, 1.8 * k + 0.06, 5.2), "#1c2024", 0.5)
    r.fill("#3f4448", r.box(1.0, 1.0, 2.4, 2.0))
    p["stage wall"] = r = ot.block(s, "stage wall", 10.4, 3.8, 64)
    r.fill(INNER)
    stain(r, 4, 0.2)
    r.fill(TEAL, r.box(0, 2.75, 10.4, 2.9))
    r.fill("#c9a14a", r.box(0, 2.95, 10.4, 3.0))
    for k in range(13):                                                          # a sunburst over the door
        a = math.pi * (k + 0.5) / 13
        if k % 2 == 0:
            r.fill("#c9a14a", r.poly([(5.2, 2.3), (5.2 - 1.6 * math.cos(a - 0.09), 2.3 + 1.4 * math.sin(a - 0.09)), (5.2 - 1.6 * math.cos(a + 0.09), 2.3 + 1.4 * math.sin(a + 0.09))]))
    r.fill(TEAL, r.box(4.3, 0, 6.1, 2.42))
    r.fill("#523826", r.box(4.45, 0, 5.95, 2.25))
    r.shade(1 - op.ramp(r.Y, 0, 0.6), "#5a4636", 0.35)
    p["back"] = r = ot.block(s, "back wall", 10.4, 4.9, 48)
    r.fill(WHITE)
    stain(r, 9)
    r.fill(TEAL, r.box(0, 4.45, 10.4, 4.65))
    r.fill(TEAL, r.box(4.35, 0, 6.05, 3.45))
    for x in (1.0, 2.6, 7.2, 8.8):
        r.fill(SHADE, r.box(x - 0.55, 2.0, x + 0.55, 3.6))
        ot.glazing(r, x - 0.4, 2.15, x + 0.4, 3.45, 2, "#4a5052", lit=x > 8)
    r.fill("#c4463a", r.box(7.3, 1.2, 7.8, 1.75))                                # a bill pasted by the door
    r.fill("#f4efe2", r.box(7.37, 1.28, 7.73, 1.45))
    r.shade((1 - op.ramp(r.Y, 0, 1.6)) * (0.4 + 0.6 * r.noise(1.0, 0.5)), "#5a5440", 0.4)
    p["side"] = r = ot.block(s, "side wall", 4.7, 4.9, 40)
    r.fill(WHITE)
    stain(r, 5)
    r.fill(TEAL, r.box(0, 4.45, 4.7, 4.65))
    for x in (1.4, 3.3):
        r.fill(SHADE, r.box(x - 0.5, 2.0, x + 0.5, 3.6))
        ot.glazing(r, x - 0.36, 2.15, x + 0.36, 3.45, 2, "#4a5052", lit=False)
    r.shade((1 - op.ramp(r.Y, 0, 1.6)) * (0.4 + 0.6 * r.noise(1.0, 0.5)), "#5a5440", 0.4)
    # the green room
    def room(name, wide, seed):
        r = ot.block(s, name, wide, 3.8, 44)
        r.fill("#9fb3a4")
        r.mottle(1.5, 1.0, 0.09)
        r.fill("#6a4a30", r.box(0, 0, wide, 1.0))
        r.fill("#8a6642", r.box(0, 1.0, wide, 1.1))
        r.shade(r.box(0, 3.2, wide, 3.8), "#2a2018", 0.3)
        return r
    p["room front"] = r = room("room stage side", 9.72, 1)
    for x in (1.1, 2.5):                                                         # instrument cases against the wall
        r.shade(r.oval(x + 0.1, 0.55, 0.42, 0.62), "#1a140e", 0.4)
        r.fill("#2c2320", r.oval(x, 0.45, 0.36, 0.45) + r.box(x - 0.12, 0.6, x + 0.12, 1.55))
        r.fill("#c9a14a", r.box(x - 0.08, 0.75, x + 0.08, 0.82))
    r.fill("#3a2a1c", r.box(7.6, 0, 7.68, 1.9) + r.box(7.2, 1.82, 8.1, 1.9))       # a coat stand
    r.fill("#7a3430", r.poly([(7.25, 1.82), (7.75, 1.82), (7.9, 0.7), (7.15, 0.75)]))
    r.fill("#24201c", r.oval(8.0, 2.02, 0.22, 0.14) + r.box(7.75, 1.93, 8.25, 1.98))
    p["room back"] = r = room("room back", 9.72, 2)
    for x in (1.3, 2.9, 6.8, 8.4):                                               # dressing mirrors with their bulbs
        r.fill("#c9a14a", r.box(x - 0.56, 1.35, x + 0.56, 2.75))
        r.fill("#aac4cc", r.box(x - 0.46, 1.45, x + 0.46, 2.65))
        r.light(r.poly([(x - 0.4, 1.5), (x + 0.1, 2.6), (x + 0.3, 2.6), (x - 0.2, 1.5)]), "#ffffff", 0.45)
        for k in range(6):
            r.light(r.oval(x - 0.5 + 0.2 * k, 2.85, 0.14, 0.14, 0.08), "#ffe2a0", 0.8)
            r.fill("#fff6d8", r.oval(x - 0.5 + 0.2 * k, 2.85, 0.05, 0.05))
        op.glows(r, x - 0.55, 2.78, x + 0.55, 2.92)
        r.fill("#6a4a30", r.box(x - 0.62, 0.95, x + 0.62, 1.12))
        for k in range(4):
            r.fill(("#c4463a", "#e8e4d8", "#4a8a8a", "#3a2a1c")[k], r.box(x - 0.4 + 0.22 * k, 1.12, x - 0.3 + 0.22 * k, 1.28))
    p["room side"] = r = room("room side", 4.36, 3)
    r.fill("#8a6642", r.box(0.5, 1.4, 3.9, 1.5) + r.box(0.5, 2.1, 3.9, 2.2))
    for k in range(9):
        r.fill("#e8e0c8", r.box(0.65 + 0.35 * k, 1.5, 0.9 + 0.35 * k, 1.5 + float(r.rng.uniform(0.15, 0.45))))
        r.fill("#523826", r.box(0.65 + 0.35 * k, 2.2, 0.92 + 0.35 * k, 2.2 + float(r.rng.uniform(0.2, 0.5))))
    p["room floor"] = r = ot.block(s, "room floor", 9.72, 4.36, 28)
    r.fill("#7a5a3a")
    r.mottle(1.5, 0.3, 0.14)
    for k in range(20):
        r.shade(r.box(0, 0.22 * k, 9.72, 0.22 * k + 0.025), "#2e1c0e", 0.5)
    r.fill("#7a3430", r.box(3.0, 1.0, 6.7, 3.3))
    r.fill("#c9a14a", r.box(3.15, 1.15, 6.55, 1.22) + r.box(3.15, 3.08, 6.55, 3.15))
    p["ceiling"] = r = ot.flat(s, "ceiling", "#e6e0d2", 0.06, 192, 96, (9.72, 4.36))
    r.light(r.oval(4.86, 2.18, 2.0, 1.2, 0.8), "#ffe2a0", 0.5)
    r.fill("#fff6d8", r.oval(4.86, 2.18, 0.3, 0.3))
    p["far shell"] = r = ot.block(s, "shell from far", 15.4, 7.7, 16)
    r.fill(INNER)
    for i, (rad, _, _, th) in enumerate(RINGS[1:]):
        o = min(7.7, rad + th)
        r.shade(r.oval(7.7, 0, rad, rad), "#8a9aa0", 0.22)
        r.fill(WHITE, r.oval(7.7, 0, rad + 0.45, rad + 0.45) - r.oval(7.7, 0, rad, rad))
        r.fill(TEAL, r.oval(7.7, 0, rad + 0.25, rad + 0.25) - r.oval(7.7, 0, rad + 0.05, rad + 0.05))
    r.fill(TEAL, r.box(6.8, 0, 8.6, 2.4))
    return p


def arc_pt(a, rad):
    return (-rad * math.cos(a), STAGE_Y + rad * math.sin(a))


def band(t, r, n, ri, ro, z, front, u_of, v0, v1):
    """One arch's face at z, from radius ri to ro."""
    for k in range(n):
        a, b = math.pi * k / n, math.pi * (k + 1) / n
        ia, ib, oa, ob = arc_pt(a, ri), arc_pt(b, ri), arc_pt(a, ro), arc_pt(b, ro)
        ua, ub = u_of(k / n), u_of((k + 1) / n)
        if front:
            pts, at = [ia, ib, ob, oa], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]
        else:
            pts, at = [oa, ob, ib, ia], [(ua, v1), (ub, v1), (ub, v0), (ua, v0)]
        sh.shape(t, r, [(q[0], q[1], z) for q in pts], at)


def tube(t, r, n, rad, z0, z1, out, light):
    for k in range(n):
        a, b = math.pi * k / n, math.pi * (k + 1) / n
        p, q = arc_pt(a, rad), arc_pt(b, rad)
        ua, ub = r.mw * k / n, r.mw * (k + 1) / n
        if out:
            pts, at = [(p, z1), (q, z1), (q, z0), (p, z0)], [(ua, r.mh), (ub, r.mh), (ub, 0), (ua, 0)]
        else:
            pts, at = [(p, z0), (q, z0), (q, z1), (p, z1)], [(ua, 0), (ub, 0), (ub, r.mh), (ua, r.mh)]
        sh.shape(t, r, [(w[0], w[1], z) for w, z in pts], at, light)


def shell(t, p, far):
    if far:
        rad, z0, z1, th = RINGS[0]
        band(t, p["lip"], 7, rad, rad + th, z1, True, lambda f: 24 * f, 0, 0.6)
        tube(t, p["outer"], 7, rad + th, RINGS[2][1], z1, True, None)
        r = p["far shell"]
        for k in range(7):
            a, b = math.pi * k / 7, math.pi * (k + 1) / 7
            pts = [arc_pt(a, rad), arc_pt(b, rad), (0.0, STAGE_Y)]
            at = [(q[0] + 7.7, q[1] - STAGE_Y) for q in pts]
            sh.shape(t, r, [(q[0], q[1], 2.9) for q in (pts[1], pts[0], pts[2])], [at[1], at[0], at[2]])
            sh.shape(t, p["concrete"], [(q[0], q[1], RINGS[2][1]) for q in pts], [(0, 1.9), (2, 1.9), (1, 0)])
        return
    for i, (rad, z0, z1, th) in enumerate(RINGS):
        lip_o = rad + th if i == 0 else RINGS[i - 1][0]                          # hidden beyond the arch in front
        band(t, p["lip"], N_SEG, rad, lip_o, z1, True, lambda f: 24 * f, 0, min(1.3, lip_o - rad))
        back_i = rad if i == 4 else RINGS[i + 1][0] + RINGS[i + 1][3]
        band(t, p["concrete"], N_SEG, back_i, rad + th, z0, False, lambda f: 3 * (rad + th) * f, 0, rad + th - back_i)
        tube(t, p["shell"][i], N_SEG, rad, z0, z1, False, 0.93 - 0.02 * i)
        front = z1 if i == 0 else RINGS[i - 1][1]
        tube(t, p["outer"], N_SEG, rad + th, z0, front, True, None)


def rail(t, p, x0, y0, z0, x1, y1, z1):
    for h, w in ((0.92, 0.05), (0.46, 0.04)):
        q = [(x0, y0 + h - w, z0), (x1, y1 + h - w, z1), (x1, y1 + h, z1), (x0, y0 + h, z0)]
        for pts in (q, [q[1], q[0], q[3], q[2]]):
            sh.shape(t, p["steel"], pts, [(0, 0), (1, 0), (1, 0.6), (0, 0.6)], 0.9)
    for f in (0.0, 0.5, 1.0):
        t.box((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + 0.46, z0 + (z1 - z0) * f), (0.06, 0.92, 0.06), p["steel"], sides="SNEW")


def outside(t, p, far):
    shell(t, p, far)
    y = STAGE_Y
    # the stage and its apron
    top = p["stage"]
    at = lambda x, z: (x + 8.4, 7.7 - z)
    for poly in ([(-8.4, 6.6), (8.4, 6.6), (8.4, -3.7), (-8.4, -3.7)], [(-6.4, 7.7), (6.4, 7.7), (8.4, 6.6), (-8.4, 6.6)]):
        sh.shape(t, top, [(x, y + 0.02, z) for x, z in poly], [at(x, z) for x, z in poly])
    t.face("south", -6.4, 6.4, 0.0, y + 0.02, 7.7, p["front"], whole=True)
    for a, b in (((-8.4, 6.6), (-6.4, 7.7)), ((6.4, 7.7), (8.4, 6.6))):
        sh.shape(t, p["base"], [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], y + 0.02, b[1]), (a[0], y + 0.02, a[1])], [(0, 0), (2.3, 0), (2.3, 1.1), (0, 1.1)])
    t.face("east", -3.7, 6.6, 0.0, y + 0.02, 8.4, p["base"])
    t.face("west", -3.7, 6.6, 0.0, y + 0.02, -8.4, p["base"])
    t.face("north", -8.4, -5.2, 0.0, y + 0.02, -3.7, p["base"])
    t.face("north", 5.2, 8.4, 0.0, y + 0.02, -3.7, p["base"])
    for sgn in (-1, 1):
        t.box((sgn * 8.45, (y + 4.6) / 2, 3.7), (1.1, y + 4.6, 1.9), p["pylon"], sides="SNEW")
        t.box((sgn * 8.45, y + 4.75, 3.7), (1.28, 0.24, 2.08), p["teal"], sides="SU" if far else "SNEWUD")
    # the green room from outside
    door = [(0.0, 1.4, y, y + 2.2)]
    t.wall("north", -8.4, -5.2, 5.2, 0.0, y + 3.8, p["back"], () if far else door)
    for way, x in (("east", 5.2), ("west", -5.2)):
        t.face(way, -8.4, -3.7, 0.0, y + 3.8, x, p["side"], whole=True)
    t.wall("south", -3.7, -5.2, 5.2, y, y + 3.8, p["stage wall"], () if far else [(0.0, 1.5, y, y + 2.25)])
    t.box((0.0, y + 3.96, -6.05), (10.7, 0.32, 5.0), p["teal"], sides="SNEWD" if not far else "SNEW")
    t.flat_up(-5.4, 5.4, -8.65, -3.45, y + 4.12, p["roof"], whole=True)
    if far:
        return
    for k in range(5):
        sy = y - (k + 1) * 0.18
        for sgn in (-1, 1):
            t.box((sgn * (8.4 + 0.2 + k * 0.34), sy / 2, 5.65), (0.36, sy, 1.9), p["step"], sides="SNUE" if sgn > 0 else "SNUW",
                  per={q: p["base"] for q in "SNEW"})
        t.box((0.0, sy / 2, -8.4 - (0.2 + k * 0.34)), (2.0, sy, 0.36), p["step"], sides="NEWU", per={q: p["base"] for q in "NEW"})
    for sgn in (-1, 1):
        for z in (4.78, 6.52):
            rail(t, p, sgn * 8.4, y, z, sgn * 10.44, 0.04, z)
        rail(t, p, sgn * 0.92, y, -8.4, sgn * 0.92, 0.04, -10.44)


def inside(t, p):
    y = STAGE_Y
    zf, zb, x = -3.7 - GT, -8.4 + GT, 5.2 - GT
    t.wall("north", zf, -x, x, y, y + 3.8, p["room front"], [(0.0, 1.5, y, y + 2.25)])
    t.wall("south", zb, -x, x, y, y + 3.8, p["room back"], [(0.0, 1.4, y, y + 2.2)])
    t.face("west", zb, zf, y, y + 3.8, x, p["room side"], whole=True)
    t.face("east", zb, zf, y, y + 3.8, -x, p["room side"], whole=True)
    t.flat_up(-x, x, zb, zf, y + 0.02, p["room floor"], whole=True)
    t.flat_up(-x, x, zb, zf, y + 3.8, p["ceiling"], down=True, whole=True)
    for w, h, z0, z1 in ((1.5, 2.25, zf, -3.7), (1.4, 2.2, -8.4, zb)):           # the two doorways
        t.face("east", z0, z1, y, y + h, -w / 2, p["teal"], whole=True)
        t.face("west", z0, z1, y, y + h, w / 2, p["teal"], whole=True)
        t.flat_up(-w / 2, w / 2, z0, z1, y + h, p["teal"], down=True, whole=True)
        t.flat_up(-w / 2, w / 2, z0, z1, y + 0.02, p["step"], whole=True)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_bandshell", {"": {"seed": 1934}}, paint, model,
         "Oxgate's 1930s riverside bandshell, painted: five stepped arches with teal and gold edges and cove lamps, the oak "
         "stage with chalk chair marks, railed steps both ends, and the green room with lit dressing mirrors.")
