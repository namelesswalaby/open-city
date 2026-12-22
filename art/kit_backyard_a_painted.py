"""Back yard A, painted: a vegetable plot, the wash on the line, a compost bin and a rain barrel, in two color versions.

Run with:  python3 art/build.py kit_backyard_a_painted
Today's size (art/kit_backyard_a.py), on art/lib/oc_yard.py. Someone grows their own now that the store costs what it
does: tomatoes staked in one row, the hoe left in another, work shirts and a patched sheet out to dry. No solid shape.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

ROWS = (-3.70, -2.74, -1.78, -0.82)
TALL = ((0.34, 0.46, 0.38), (0.72, 0.86, 0.66), (0.42, 0.30, 0.48), (0.30, 0.40, 0.34))


def paint(s, st):
    p = {}
    p["plot"] = r = ot.block(s, "plot", 3.8, 3.84, 66)
    yd.earth(r, "#8a6c4c")
    for k in range(4):
        x = ROWS[k] + 4.16
        r.shade(r.box(x - 0.36, 0.1, x + 0.36, 3.74, 0.08), "#4a3422", 0.45)      # the dark under each row
        r.light(r.box(x + 0.4, 0, x + 0.54, 3.84, 0.06), "#c8a878", 0.35)          # trodden between
    for k in range(40):
        x, y = float(r.rng.uniform(0, 3.8)), float(r.rng.uniform(0, 3.84))
        r.fill(("#6f8f3c", "#c0a26a")[k % 2], r.oval(x, y, 0.03, 0.02), 0.8)        # weeds and straw
    for name, colour, fruit, spots in (("leaf0", "#4a7a34", None, 0), ("leaf1", "#41702f", "#c8402a", 26),
                                       ("leaf2", "#679444", None, 0), ("leaf3", "#3f6b45", "#e09a2c", 9)):
        p[name] = r = ot.block(s, name, 3.6, 0.9, 62)
        yd.leaves(r, colour, 110, fruit, spots)
    p["timber"] = yd.plain(s, "timber", "#7a5e42", 0.25)
    p["steel"] = yd.plain(s, "steel", "#9aa2a8", 0.2)
    p["line"] = yd.plain(s, "line", "#d8d4c4", 0.05, px=24)
    p["sheet"] = r = ot.block(s, "sheet", 0.9, 0.92, 110)
    yd.cloth(r, st["sheet"], 4)
    r.fill(st["patch"], r.box(0.55, 0.2, 0.75, 0.42))
    r.raised(0.55, 0.2, 0.75, 0.42, 0.015)
    for name, key in (("shirt0", "one"), ("shirt1", "two")):
        p[name] = r = ot.block(s, name, 0.62, 0.8, 120)
        yd.cloth(r, st[key], 3)
        r.shade(r.oval(0.31, 0.8, 0.1, 0.11), "#2a2430", 0.55)
        r.shade(r.box(0.3, 0.06, 0.318, 0.66), "#2a2430", 0.45)
        r.fill("#2a2430", r.box(0.37, 0.48, 0.5, 0.495), 0.6)
    p["sleeve"] = r = ot.block(s, "sleeve", 0.24, 0.3, 120)
    yd.cloth(r, st["one"], 1, pegs=False)
    p["towel"] = r = ot.block(s, "towel", 0.7, 0.86, 110)
    yd.cloth(r, st["towel"], 3, stripe="#efe8d6")
    p["slats"] = r = yd.planks(s, "compost slats", "#8a6a48", 0.19, 1.05, 0.92)
    for x in (0.0, 0.48, 0.99):
        r.fill("#5a422c", r.box(x, 0, x + 0.06, 0.92))
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.3), "#33261a", 0.6)
    p["heap"] = r = ot.block(s, "compost heap", 1.05, 1.05, 80)
    yd.earth(r, "#4a3826")
    for k in range(34):
        x, y = float(r.rng.uniform(0.08, 0.97)), float(r.rng.uniform(0.08, 0.97))
        r.fill(("#8a9a3c", "#d8d0b0", "#c87a2c", "#6a4a2a")[k % 4], r.line(x, y, x + 0.09, y + 0.04, 0.035))
    r.fill("#6a5038", r.box(0, 0, 1.05, 0.07))
    r.fill("#6a5038", r.box(0, 0.98, 1.05, 1.05))
    p["barrel"] = r = ot.block(s, "barrel", 2.1, 1.0, 64)
    r.fill(st["barrel"])
    r.mottle(0.6, 0.4, 0.2)
    for y in (0.14, 0.5, 0.86):
        r.shade(r.box(0, y - 0.04, 2.1, y), "#101820", 0.55)
        r.light(r.box(0, y, 2.1, y + 0.03), alpha=0.35)
    r.drip(0.5, 0.86, 0.5, 0.06, "#4a3420", 0.6)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.3), "#4a3a28", 0.6)
    p["lid"] = r = ot.block(s, "barrel lid", 0.68, 0.68, 100)
    r.fill("#2c3338")
    r.light(r.oval(0.34, 0.34, 0.3, 0.3), alpha=0.18)
    r.fill("#3ec9b8", r.box(0.26, 0.28, 0.42, 0.4))
    p["basket"] = r = ot.block(s, "basket", 0.5, 0.32, 130)
    r.fill("#c8b48a")
    r.mottle(0.1, 0.1, 0.15)
    for k in range(9):
        r.shade(r.box(0.055 * k + 0.01, 0.03, 0.055 * k + 0.03, 0.24), "#4a3418", 0.6)
    r.fill(st["two"], r.oval(0.25, 0.32, 0.2, 0.05))
    return p


def model(t, p, st, far):
    yd.ground(t, p["plot"], -4.16, -0.36, -1.72, 2.12)
    z0, z1 = -1.45, 1.95
    if far:
        for x, tall, k in zip(ROWS, TALL, range(4)):
            leaf, h = p["leaf%d" % k], tall[1] * 0.85
            yd.quad(t, leaf, [(x + 0.32, 0.02, z1), (x + 0.32, 0.02, z0), (x, h, z0), (x, h, z1)])
            yd.quad(t, leaf, [(x - 0.32, 0.02, z0), (x - 0.32, 0.02, z1), (x, h, z1), (x, h, z0)])
        for x, z, w in ((1.55, -0.82, 0.85), (2.6, 0.22, 1.5)):
            yd.quad(t, p["sheet"] if z < 0 else p["towel"], [(x - w / 2, 1.1, z), (x + w / 2, 1.1, z), (x + w / 2, 1.98, z),
                                                          (x - w / 2, 1.98, z)], both=True)
        t.box((3.55, 0.45, 2.1), (1.05, 0.9, 1.05), p["slats"], sides="SEU", per={"U": p["heap"]})
        t.box((-3.75, 0.5, -2.45), (0.6, 1.0, 0.6), p["barrel"], sides="SEW")
        return
    for x, tall, k in zip(ROWS, TALL, range(4)):
        leaf = p["leaf%d" % k]
        zs = (z0, z0 + 0.6, z0 + 1.75, z1 - 0.55, z1)
        hs = (0.03, tall[0], tall[1], tall[2], 0.03)
        ws = (0.18, 0.31, 0.26, 0.3, 0.18)
        for i in range(4):                                                        # a ridge, higher and lower, leaves both sides
            u0, u1 = zs[i] - z0, zs[i + 1] - z0
            for sx in (1, -1):
                pts = [(x + sx * ws[i], 0.02, zs[i]), (x + sx * ws[i + 1], 0.02, zs[i + 1]), (x, hs[i + 1], zs[i + 1]), (x, hs[i], zs[i])]
                at = [(u0, 0), (u1, 0), (u1, leaf.mh), (u0, leaf.mh)]
                if sx > 0:
                    pts, at = [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]]
                sh.shape(t, leaf, pts, at)
    for px in (0.75, 3.85):                                                       # the clothesline's two T posts
        yd.beam(t, p["steel"], (px, -0.05, -0.3), (px, 2.06, -0.3), 0.07)
        yd.beam(t, p["steel"], (px, 1.98, -0.94), (px, 1.98, 0.34), 0.07)
    wash = (("sheet", 1.55, -0.82, 0.85, 0.92), ("shirt0", 2.85, -0.82, 0.54, 0.74), ("shirt1", 2.15, 0.22, 0.54, 0.7),
            ("towel", 3.1, 0.22, 0.7, 0.86))
    for name, x, z, w, h in wash:
        swing = 0.09 if z < 0 else -0.07
        yd.quad(t, p[name], [(x - w / 2, 1.98 - h, z + swing), (x + w / 2, 1.98 - h * 0.97, z + swing * 0.5),
                             (x + w / 2, 1.98, z), (x - w / 2, 1.98, z)], both=True)
    barrel = (-3.75, -2.45)
    for z in (-0.82, -0.3, 0.22):
        yd.quad(t, p["line"], [(0.75, 1.965, z), (3.85, 1.965, z), (3.85, 2.0, z), (0.75, 2.0, z)], both=True)
    for sx, x in ((-1, 2.58), (1, 3.12)):                                         # the first shirt's sleeves
        yd.quad(t, p["sleeve"], [(x + sx * 0.12 - 0.1, 1.5, -0.775), (x + sx * 0.12 + 0.1, 1.55, -0.775),
                                 (x + 0.07, 1.96, -0.8), (x - 0.07, 1.96, -0.8)], both=True)
    for z in (-1.72, 2.12):
        t.box((-2.26, 0.07, z), (3.8, 0.18, 0.08), p["timber"], sides="SNU")
    for z, lean in ((-0.55, 0.06), (0.35, -0.05), (1.2, 0.03)):                   # tomato stakes
        yd.beam(t, p["timber"], (ROWS[1], 0.0, z), (ROWS[1] + lean, 1.18, z), 0.045)
    yd.beam(t, p["timber"], (-1.3, 0.05, 1.5), (-1.14, 1.35, 1.72), 0.04)         # the hoe, left standing
    t.box((-1.32, 0.05, 1.47), (0.2, 0.09, 0.12), p["steel"], sides="SNEWU")
    t.box((3.55, 0.44, 2.1), (1.05, 0.92, 1.05), p["slats"], sides="SNEWU", per={"U": p["heap"]})
    sh.round_wall(t, p["barrel"], barrel[0], barrel[1], 0.34, -0.04, 0.96, 8)
    sh.cap(t, p["lid"], barrel[0], barrel[1], 0.34, 0.96, 8, peak=0.1)
    t.box((1.0, 0.16, 0.55), (0.5, 0.32, 0.36), p["basket"], sides="SNEWU")


ot.build(__file__, "kit_backyard_a", {
    "": dict(seed=553, sheet="#e8e4da", patch="#b8705a", one="#5d7fa4", two="#b45446", towel="#d8a53c", barrel="#38627e"),
    "_b": dict(seed=557, sheet="#c9d8cf", patch="#e8d8a8", one="#76854e", two="#e2dccb", towel="#8a5a86", barrel="#7c4a34"),
}, paint, model, "Back yard with a vegetable plot, a clothesline with the wash out, a compost bin and a rain barrel "
    "(9.0 x 6.0 m, house side -Z, alley +Z, no grass).", solid_shape=False)
