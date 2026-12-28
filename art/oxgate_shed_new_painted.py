"""Oxgate's cart shed at the back of a yard, painted: boards, corrugated tin and hay are pictures.

Run with:  python3 art/build.py oxgate_shed_new_painted
Today's shape and solid (the shed in art/oxgate.py). This file holds all three wears; oxgate_shed_old_painted.py and
oxgate_shed_derelict_painted.py call it. New: fresh hay in and the tools on their nails. Old: rust, patches, a gray
board nailed where one split. Derelict: two sheets gone, one in the yard, a post leaning, weeds where the hay was.
"""
import os
import runpy
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_civic as cv
import oc_shape as sh
import oc_trade as ot

W, D, FRONT, BACK = 6.0, 4.0, 2.9, 2.3
SEEDS = {"new": 611, "old": 612, "derelict": 613}


def solid_of(name):
    """art/oxgate.py makes every Oxgate model as it is read: skip every export and picture but this one's."""
    def build():
        import oc_build as oc
        caught, preview = oc.export, oc.preview
        oc.export = lambda n, parts, **k: caught(n, parts, **k) if n == name else {"size_m": [1, 1, 1]}
        oc.preview = lambda *a, **k: None
        try:
            runpy.run_path(os.path.join(HERE, "oxgate.py"))
        finally:
            oc.export, oc.preview = caught, preview
    return types.SimpleNamespace(build=build)


def paint(wear, s):
    p = {}
    age = {"new": 0, "old": 1, "derelict": 2}[wear]
    wood = ("#6e563c", "#665c4e", "#59544a")[age]
    for name, long in (("back", W), ("side", D - 0.3)):
        for where, tone in (("", 0), (" in", 1)):
            r = p[name + where] = ot.block(s, name + where, long, BACK, 80)
            r.fill(wood)
            r.mottle(0.2, 1.0, 0.18)
            for k in range(int(long / 0.2) + 1):
                r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.025, BACK), "#140c06", 0.65)
                if age == 2 and (k * 7 + tone) % 11 == 3:                        # a board gone
                    r.fill("#14100c", r.box(0.2 * k + 0.02, 0.4 * ((k % 3) == 0), 0.2 * k + 0.19, BACK - 0.5 * (k % 2)))
            for y in (0.45, 1.75):
                r.shade(r.box(0, y, long, y + 0.1), "#2a1c10", 0.35)
                for k in range(int(long / 0.2)):
                    r.fill("#2a2420", r.oval(0.2 * k + 0.11, y + 0.05, 0.012, 0.012))
            if age:
                r.fill("#8a8478", r.box(long * 0.6, 0.3, long * 0.6 + 0.19, 1.6))
            r.shade(1 - ot.op.ramp(r.Y, 0, 0.7), "#3a3020", 0.3 + 0.12 * age)
            if tone:
                ot.under(r, 0.45, 0.6)
                if name == "back" and age < 2:                                   # a fork, a spade and a coil of rope
                    for x in (3.9, 4.35):
                        r.fill("#c29a68", r.line(x, 0.5, x + 0.06, 1.9, 0.045))
                    r.fill("#3a3e42", r.box(3.82, 0.3, 4.0, 0.55))
                    for dx in (-0.08, 0.0, 0.08):
                        r.fill("#3a3e42", r.line(4.35 + dx, 0.22, 4.35 + dx, 0.55, 0.025))
                    r.fill("#c8b078", r.oval(5.1, 1.5, 0.24, 0.3))
                    r.fill(wood, r.oval(5.1, 1.5, 0.13, 0.19))
    p["tin"] = r = ot.strip(s, "tin", 3.0, 4.65, 56)
    r.fill(("#8f9599", "#8a8680", "#7e746a")[age])
    r.mottle(1.2, 1.5, 0.1 + 0.04 * age, warm=False)
    for k in range(20):
        r.shade(r.box(0.15 * k, 0, 0.15 * k + 0.05, 4.65), "#181c20", 0.4)
        r.light(r.box(0.15 * k + 0.08, 0, 0.15 * k + 0.11, 4.65), "#e8f0f4", 0.35 - 0.1 * age)
    r.fill("#2a2e32", r.box(0, 2.3, 3, 2.33), 0.6)
    for _ in range((0, 14, 30)[age]):
        r.drip(float(r.rng.uniform(0, 3)), float(r.rng.uniform(0.8, 4.65)), float(r.rng.uniform(0.5, 2.0)), float(r.rng.uniform(0.15, 0.4)), "#8a4a22", 0.6)
    p["under"] = r = ot.strip(s, "tin underside", 3.0, 4.65, 30)
    r.fill("#5a5e60")
    r.mottle(1.0, 1.0, 0.12)
    for k in range(20):
        r.shade(r.box(0.15 * k, 0, 0.15 * k + 0.06, 4.65), "#101214", 0.45)
    for y in (0.4, 2.3, 4.2):
        r.fill("#4a3422", r.box(0, y, 3, y + 0.12))
    p["post"] = r = ot.block(s, "post", 0.16, FRONT, 80)
    r.fill(("#5a4632", "#56493a", "#4c453a")[age])
    r.mottle(0.05, 0.8, 0.2)
    r.shade(r.box(0.07, 0, 0.085, FRONT), "#100804", 0.6)
    r.shade(1 - ot.op.ramp(r.Y, 0, 0.5), "#20180c", 0.5)
    if age < 2:
        for name, high in (("hay", 1.2), ("hay top", 0.6)):
            r = p[name] = ot.block(s, name, 2.4 if name == "hay" else 1.6, high, 60)
            r.fill("#c9a95a" if age == 0 else "#ab9458")
            r.mottle(0.1, 0.1, 0.2)
            for _ in range(int(r.mw * r.mh * 70)):
                x, y = float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(0, r.mh))
                r.fill("#e8d088" if r.rng.random() < 0.5 else "#8a7030", r.line(x, y, x + float(r.rng.uniform(-0.14, 0.14)), y + float(r.rng.uniform(-0.04, 0.04)), 0.012), 0.8)
            for y in [0.6 * k for k in range(1, int(high / 0.6))]:
                r.shade(r.box(0, y - 0.03, r.mw, y + 0.02), "#3a2a08", 0.6)
            for x in (r.mw * 0.28, r.mw * 0.72):
                r.fill("#7a5a30", r.box(x, 0, x + 0.035, high))
    else:
        p["weeds"] = ot.flat(s, "weeds", "#5d7a3a", 0.35)
    return p


def model(wear, t, p, far):
    wx, ex, n = -W / 2, W / 2, -D
    for z, way, r in ((n, "north", "back"), (n + 0.1, "south", "back in")):
        t.face(way, wx, ex, 0, BACK, z, p[r], whole=True)
    for x0, way, inway in ((wx, "west", "east"), (ex - 0.1, "east", "west")):
        outer, inner = (x0, x0 + 0.1) if way == "west" else (x0 + 0.1, x0)
        t.face(way, n, -0.3, 0, BACK, outer, p["side"], whole=True)
        t.face(inway, n, -0.3, 0, BACK, inner, p["side in"], whole=True)
        if not far:
            t.face("south", x0, x0 + 0.1, 0, BACK, -0.3, p["post"], whole=True)
    for x in (wx + 0.1, 0.0, ex - 0.1):
        if wear == "derelict" and x == 0.0:
            for dz, turn in ((-0.12, 0), (-0.28, 1)):
                pts = [(-0.08, 0, -0.1 + (dz + 0.2)), (0.08, 0, -0.1 + (dz + 0.2)), (0.58, FRONT - 0.2, -0.2 + (dz + 0.2)), (0.42, FRONT - 0.2, -0.2 + (dz + 0.2))]
                at = [(0, 0), (0.16, 0), (0.16, 2.7), (0, 2.7)]
                if turn:
                    pts, at = [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]]
                sh.shape(t, p["post"], pts, at)
        else:
            t.box((x, FRONT / 2, -0.1), (0.16, FRONT, 0.16), p["post"], sides="SNEW")
    for k, x in enumerate((-2.25, -0.75, 0.75, 2.25)):
        if wear == "derelict" and k in (1, 2):
            continue
        a, b = x - 0.77, x + 0.77
        uv = [(0.75 * k, 0), (0.75 * k + 1.54, 0), (0.75 * k + 1.54, 4.65), (0.75 * k, 4.65)]
        lift = 0.02 * (k % 2)
        sh.shape(t, p["tin"], [(a, FRONT + 0.075 + lift, 0.3), (b, FRONT + 0.075 + lift, 0.3), (b, BACK + 0.075 + lift, n - 0.3), (a, BACK + 0.075 + lift, n - 0.3)], uv)
        sh.shape(t, p["under"], [(b, FRONT + 0.025 + lift, 0.3), (a, FRONT + 0.025 + lift, 0.3), (a, BACK + 0.025 + lift, n - 0.3), (b, BACK + 0.025 + lift, n - 0.3)], uv, 0.62)
        t.face("south", a, b, FRONT + 0.025 + lift, FRONT + 0.075 + lift, 0.3, p["post"], whole=True, ground=False)
    if wear == "derelict":
        a, b, c, d = (1.2 - 0.75, 0.08, 1.4), (1.2 + 0.75, 0.08, 1.4), (2.5 + 0.75, 0.38, 3.6), (2.5 - 0.75, 0.38, 3.6)
        cv.thin(t, p["tin"], [d, c, b, a], [(0, 0), (1.5, 0), (1.5, 2.6), (0, 2.6)])
        if not far:
            for x, z, size in ((-1.8, -1.5, 0.6), (0.6, -2.6, 0.5), (2.2, -0.6, 0.7), (-2.6, 0.6, 0.5), (-0.6, -3.3, 0.45)):
                for dx, dz in ((size, 0), (0, size), (size * 0.7, size * 0.7)):
                    cv.thin(t, p["weeds"], [(x - dx * 0.6, 0, z - dz * 0.6), (x + dx * 0.6, 0, z + dz * 0.6), (x + dx * 0.15, size * 1.1, z + dz * 0.15)], [(0, 0), (1, 0), (0.5, 0.7)])
    else:
        t.box((-1.4, 0.6, -2.4), (2.4, 1.2, 1.6), p["hay"], sides="SNEWU")
        t.box((-1.4, 1.5, -2.6), (1.6, 0.6, 1.2), p["hay top"], sides="SNEWU")


def make(file, wear):
    name = "oxgate_shed_" + wear
    sys.modules[name] = solid_of(name)
    ot.build(file, name, {"": {"seed": SEEDS[wear]}}, lambda s, st: paint(wear, s), lambda t, p, st, far: model(wear, t, p, far),
             "An Oxgate cart shed, %s, painted: open-fronted, 6 x 4 m, timber posts, boarded back and sides, a corrugated "
             "lean-to%s." % (wear, "; half its sheets gone, one in the yard, a post leaning" if wear == "derelict" else ", hay inside"))


if __name__ == "__main__":
    make(__file__, "new")
