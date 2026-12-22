"""The painted garden flats: today's `kit_garden_flats` (72.0 x 14.0 m, three storeys, eaves 9.54 m, ridge 12.10 m, four
stair halls to walk through) drawn the painted way, and twenty-four flats with somebody in each of them.

Two stretches of front, 18 m each, are painted, A and B, and cut at the first floor, so the four entries come out as
A/A, B/B, A/B, B/A and no two are alike. One stretch of back, one end wall. Same doors, halls, stairs and solid shape as
today's model, which is not changed, but for a couch somebody left by the second entry, which is solid too.

Run with:  python3 art/build.py kit_garden_flats_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import numpy as np

import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

FL, EAVE, RIDGE, D = 0.54, 9.54, 12.10, 6.0
HALL, CEIL, T = 1.70, 3.26, 0.34
STAIRS = (-27.0, -9.0, 9.0, 27.0)
CUT = 3.54                                  # where a front is cut, up and down, under the band
BRICK, TRIM, SHUTTER, DOOR = "#a35a44", "#efe9dc", "#2f5344", "#5d2f26"
STYLE = {"": dict(seed=1948)}

# the flats of one stretch: for each storey the left one and the right one: what hangs, its cloth, what is in each window
A = ((("lace", "#f6efdf", ("plant",), ("cat",)), ("blind:0.5", "#e8e2d2", (), ("lamp",))),
     (("sheet:stripes", "#ffffff", ("tv",), ()), ("drape", "#c9853f", (), ("cooler",))),
     (("roller:0.35", "#d8c08a", (), ("plant",)), ("lace", "#fbf4e6", ("candle",), ())))
B = ((("drape", "#a8483a", ("trophies",), ()), ("sheet:ducks", "#ffffff", ("drawings",), ("drawings",))),
     (("blind:0.8", "#ddd6c4", (), ("cooler",)), ("none", "#ffffff", ("boxes",), ("boxes",))),
     (("foil", "#ffffff", (), ()), ("sheet:flowers", "#ffffff", ("guitar",), ("bottles",))))
BACK = ((("blind:0.4", "#e8e2d2", (), ("plant",)), ("lace", "#f6efdf", (), ())),
        (("roller:0.6", "#d8c08a", ("bottles",), ()), ("sheet:camo", "#ffffff", (), ("cooler",))),
        (("card", "#ffffff", (), ()), ("drape", "#5c7f86", ("cooler",), ("stars",))))
END = (("drape", "#7d5f86", ("plant",)), ("blind:0.3", "#e8e2d2", ("cat",)), ("sheet:tartan", "#ffffff", ()), ("lace", "#fbf4e6", ("lamp",)),
       ("roller:0.5", "#d8c08a", ()), ("none", "#ffffff", ("stars", "tv")))


def shutters(w, mid, y0, y1, wide, gone=0):
    r = w.r
    for d in (-1, 1):
        a, b = w.span(mid + d * (wide / 2 + 0.14), mid + d * (wide / 2 + 0.50))
        c, e = y0 - w.y0, y1 - w.y0
        if gone == d:                                                            # it fell, and left its shape on the bricks
            r.light(r.box(a, c, b, e), "#ffe0c0", 0.14)
            continue
        r.shade(r.box(a + 0.03, c - 0.05, b + 0.05, e - 0.02), NIGHT, 0.5)
        r.fill(SHUTTER, r.box(a, c, b, e))
        m = r.box(a + 0.05, c + 0.06, b - 0.05, (c + e) / 2 - 0.04) + r.box(a + 0.05, (c + e) / 2 + 0.04, b - 0.05, e - 0.06)
        r.shade(m * ((r.Y / 0.07) % 1 < 0.45), NIGHT, 0.5)
        r.light(m * ((r.Y / 0.07) % 1 > 0.7), "#c8e0c8", 0.25)
        r.fill("#8f8b74", ramp(r.noise(0.25, 0.25), 0.72, 0.85) * r.box(a, c, b, e), 0.5)


def dish(w, a, y):
    """Somebody's satellite dish, and its wire."""
    r, x, b = w.r, w.x(a), y - w.y0
    r.shade(r.oval(x + 0.10, b - 0.10, 0.34, 0.38, 0.2), NIGHT, 0.5)
    r.fill("#8f938f", r.line(x, b, x - 0.05, b - 0.45, 0.05))
    r.fill("#d8d6cc", r.oval(x, b, 0.31, 0.35))
    r.shade(r.oval(x + 0.05, b - 0.05, 0.24, 0.28, 0.4), SOOT, 0.35)
    r.fill("#6d706c", r.line(x + 0.02, b - 0.30, x + 0.13, b - 0.02, 0.03))
    r.fill("#3a3632", r.oval(x + 0.13, b, 0.05, 0.05))
    r.fill("#2a2724", r.line(x - 0.05, b - 0.45, x - 0.10, b - 1.5, 0.018))


def stretch(w, flats, front, extra):
    """18 m of wall, three storeys, the stair in the middle."""
    r = w.r
    op.brick(r, BRICK, lively=0.45)
    r.shade(ramp(r.noise(3.5, 3.0), 0.5, 0.85), SOOT, 0.25)
    op.stone(w.cut(w.a0, w.a1, 0.0, FL, "limestone foot"), "#cfc7b7", h=0.27, w=0.9)
    w.band(FL - 0.05, FL + 0.05, "#e0dacc")
    w.band(CUT - 0.10, CUT + 0.10, "#d8d0c0")
    for f, pair in enumerate(flats):
        y0, y1 = FL + 3 * f + 0.88, FL + 3 * f + 2.38
        for i, (hang, cloth, one, two) in enumerate(pair):
            for x, life in ((-6.40, one), (-3.60, two)) if i == 0 else ((3.60, one), (6.40, two)):
                w.window(x, y0, y1, 1.25, dict(trim=TRIM, cloth=cloth), hang, life, glow=0.25 if "lamp" in life else 0.05, cross=True, name="flat window")
                if front:
                    shutters(w, x, y0, y1, 1.25, {(1, 6.40): 1, (2, -3.60): -1}.get((f, x), 0) if extra == "B" else 0)
        if f:
            w.window(0.0, y0 - 0.15, y1 + 0.10, 1.05, dict(trim=TRIM), "none", ("plant",) if f == 1 else (), cross=True, glow=0.3, name="stair window")
    w.doorway(0.0, 1.25, FL, FL + 2.25, dict(trim=TRIM), hall=mix("#d8cfa8", "#4a3a28", 0.6), name="stair doorway")
    if not front:
        r.shade(w.box(-1.3, 1.3, FL + 2.0, FL + 2.5, 0.1), SOOT, 0.4)
    oh.lantern(w, 1.25, FL + 1.75)
    for x in (w.a0 + 0.02, w.a1 - 0.10):                                         # a downpipe where two stretches meet
        w.pipe(x, 0.1, EAVE - 0.3, "#5d6660", 0.12)
    r.shade(ramp(r.Y, EAVE - 1.0, EAVE - 0.2), SOOT, 0.55)
    r.shade((1 - ramp(r.Y, 0.0, 1.4)) * (0.4 + 0.6 * r.noise(0.8, 0.4)), SOOT, 0.45)
    for x, f, l in ((-7.05, 1, 1.6), (-2.95, 2, 2.2), (4.2, 2, 1.7), (6.95, 1, 1.4), (0.5, 2, 1.5)):
        r.drip(w.x(x), FL + 3 * f + 0.80, l, 0.11, STAIN, 0.45)
    if extra == "A":
        dish(w, 5.0, 8.3)
        oh.ivy(w, -8.9, -7.3, 0.4, 7.4)
    elif extra == "B":
        dish(w, -5.0, 5.2)
        dish(w, 7.75, 8.6)
        oh.fairy(w, 2.6, 7.4, FL + 2.78)
    else:
        dish(w, -7.8, 8.0)
        for a, b, y in ((-6.9, -3.1, 4.10), (3.1, 6.9, 7.12)):                    # a washing line from window to window
            x0, x1 = w.span(a, b)
            r.fill("#e8e2d2", r.line(x0, y, x1, y, 0.02))
            for i, c in enumerate(("#d8d4c6", "#5c7f9a", "#b04a4a", "#e8d27a", "#f3ead6")):
                x = x0 + (x1 - x0) * (0.10 + 0.18 * i)
                r.shade(r.box(x + 0.05, y - 0.56, x + 0.45, y - 0.05), NIGHT, 0.35)
                r.fill(c, r.box(x, y - 0.52 + 0.1 * (i % 2), x + 0.40, y))


def end_wall(w):
    r = w.r
    op.brick(r, BRICK, lively=0.45)
    r.shade(ramp(r.noise(3.0, 3.0), 0.5, 0.85), SOOT, 0.25)
    op.stone(w.cut(-D, D, 0.0, FL, "limestone foot"), "#cfc7b7", h=0.27, w=0.9)
    w.band(FL - 0.05, FL + 0.05, "#e0dacc")
    w.band(CUT - 0.10, CUT + 0.10, "#d8d0c0")
    for i, (hang, cloth, life) in enumerate(END):
        z, y = (-3.2, 3.2)[i % 2], FL + 3 * (i // 2)
        w.window(z, y + 0.88, y + 2.38, 1.20, dict(trim=TRIM, cloth=cloth), hang, life, cross=True, name="end window")
    x = w.x(0.0)                                                                 # a strike zone painted on, and what the ball did round it
    q = np.maximum(r.box(x - 0.28, 0.75, x + 0.28, 1.65) - r.box(x - 0.22, 0.81, x + 0.22, 1.59), 0)
    r.fill("#f1ecdc", q * ramp(r.noise(0.1, 0.1), 0.2, 0.45), 0.9)
    for i in range(16):
        r.fill("#d9cfb8", r.oval(x + r.rng.normal(0, 0.45), 1.2 + r.rng.normal(0, 0.40), 0.045, 0.045, 0.5), 0.45)
    oh.ivy(w, 4.3, 5.9, 0.3, 8.6)
    w.pipe(-5.7, 0.1, EAVE - 0.3, "#5d6660", 0.12)
    r.shade(ramp(r.Y, EAVE - 1.0, EAVE - 0.2), SOOT, 0.55)
    r.shade((1 - ramp(r.Y, 0.0, 1.4)) * (0.4 + 0.6 * r.noise(0.8, 0.4)), SOOT, 0.45)
    w.drips(((-3.7, 4.35, 1.6), (2.7, 7.35, 1.9)))


def hall_wall(w, west):
    """A side of the stair hall, 11.3 m: green gloss to the shoulder, cream above, a front door, the post."""
    r = w.r
    r.fill("#e6dcbc")
    r.mottle(1.4, 1.0, 0.06)
    r.fill("#7f9a80", r.box(0, 0, r.mw, 1.30))
    r.mottle(1.4, 0.5, 0.05)
    r.fill("#3f4a40", r.box(0, 1.28, r.mw, 1.33))
    r.shade(ramp(r.noise(0.5, 0.25), 0.62, 0.85) * r.box(0, 0.2, r.mw, 1.3), SOOT, 0.45)       # where everybody's shoulder goes
    q = w.cut(1.28, 2.32, FL, FL + 2.20, "flat door")
    q.fill(TRIM)
    op.door(q, 0.09, 0.0, q.mw - 0.09, q.mh - 0.10, DOOR if west else "#35546c", glass=False, lights=False)
    r.fill("#8a7a5c", w.box(1.36, 2.24, FL, FL + 0.03))
    if west:
        x0, x1 = w.span(3.25, 4.35)
        r.shade(r.box(x0 + 0.04, 0.93, x1 + 0.06, 1.72), NIGHT, 0.5)
        r.fill("#b08d42", r.box(x0, 0.98, x1, 1.72))                             # the post boxes, one forced
        for i in range(6):
            for j in range(2):
                a, b = x0 + 0.04 + i * 0.175, 1.02 + j * 0.35
                r.raised(a, b, a + 0.155, b + 0.32, 0.018, lit="#f6d98a", dark="#5a431c")
                r.fill("#3a2c14", r.box(a + 0.03, b + 0.24, a + 0.125, b + 0.265))
        r.fill("#1f1a14", r.box(x0 + 0.75, 1.03, x0 + 0.88, 1.33))
        r.fill("#e8e2d2", r.box(x0 + 0.40, 1.26, x0 + 0.50, 1.36))
        x = w.x(-1.6)                                                            # the notice board: a lost cat, a room, a bake sale
        r.fill("#6b4a30", r.box(x - 0.65, 1.35, x + 0.65, 2.15))
        r.fill("#b98f5c", r.box(x - 0.60, 1.40, x + 0.60, 2.10))
        for a, b, wd, h, c in ((-0.5, 1.62, 0.3, 0.40, "#f3ead6"), (-0.12, 1.50, 0.24, 0.30, "#e8d27a"), (0.18, 1.66, 0.34, 0.26, "#e9b8b0"), (-0.1, 1.86, 0.2, 0.2, "#cfe0e2")):
            r.fill(c, r.box(x + a, b, x + a + wd, b + h))
            r.shade(r.box(x + a + 0.04, b + 0.05, x + a + wd - 0.04, b + h * 0.45) * ((r.Y / 0.05) % 1 < 0.5), SOOT, 0.6)
        r.fill("#33302c", r.oval(x - 0.36, 1.90, 0.07, 0.06))
    else:
        x = w.x(3.75)
        for i, c in enumerate(("#35546c", "#a8472f")):                           # two bicycles against the wall, drawn on it
            q = x + (i - 0.5) * 1.9
            for s in (-0.52, 0.52):
                r.shade(np.maximum(r.oval(q + s, 0.35, 0.34, 0.34) - r.oval(q + s, 0.35, 0.30, 0.30), 0), "#15120f", 0.9)
            for a in ((-0.52, 0.35, -0.20, 0.78), (-0.20, 0.78, 0.36, 0.80), (-0.20, 0.78, 0.0, 0.32), (0.0, 0.32, 0.36, 0.80), (-0.52, 0.35, 0.0, 0.32), (0.36, 0.95, 0.52, 0.35)):
                r.fill(c, r.line(q + a[0], a[1], q + a[2], a[3], 0.045))
            r.fill("#241d18", r.box(q - 0.32, 0.88, q - 0.08, 0.93))
            r.fill("#241d18", r.line(q + 0.28, 1.0, q + 0.44, 0.96, 0.05))
        r.fill("#c0472c", r.box(w.x(0.2) - 0.09, 0.95, w.x(0.2) + 0.09, 1.45))   # the fire extinguisher
        r.fill("#1f1a14", r.box(w.x(0.2) - 0.04, 1.45, w.x(0.2) + 0.08, 1.53))
    r.fill("#5a4a38", r.box(0, 0, r.mw, 0.13))
    r.shade(ramp(r.Y, r.mh - 0.5, r.mh), SOOT, 0.35)


def paint(st, png):
    s = Sheet(1024, 1024, ss=4, seed=st["seed"])
    p = {}
    for n, flats, front, what in (("A", A, True, "front one"), ("B", B, True, "front two"), ("back", BACK, False, "back")):
        p[n] = Wall(s, "south" if front else "north", -9.0, 9.0, 0.0, EAVE, 600, what)
        stretch(p[n], flats, front, n)
    p["end"] = Wall(s, "east", -D, D, 0.0, EAVE, 372, "end wall")
    end_wall(p["end"])
    for n, way in (("hallwest", "east"), ("halleast", "west")):
        p[n] = Wall(s, way, -5.66, 5.66, FL, CEIL, 384, "stair hall " + ("left" if n == "hallwest" else "right"))
        hall_wall(p[n], n == "hallwest")
    p["roof"] = s.place(232, 88, 18.21, 6.92, name="roof")
    oh.roofing(p["roof"], "#565b5e", row=0.28, tab=0.42, mend=1, moss=0.2)
    r = p["cornice"] = s.place(136, 14, 9.0, 0.46, name="cornice")
    r.fill(TRIM)
    for a in np.arange(0, 9.0, 0.30):
        r.shade(r.box(a, 0.05, a + 0.14, 0.22), STAIN, 0.6)
    r.light(r.box(0, 0.36, 9, 0.46), "#fffdf0", 0.4)
    r.shade(r.box(0, 0.22, 9, 0.26), STAIN, 0.5)
    r = p["hood"] = s.place(84, 34, 2.40, 0.96, name="hood over a door")
    r.fill(TRIM)
    r.mottle(0.5, 0.3, 0.06)
    r.fill("#6d6a60", r.poly([(0.42, 0.40), (1.98, 0.40), (1.20, 0.78)]))
    r.fill("#c9bda4", r.oval(1.2, 0.52, 0.20, 0.11))
    r.shade(r.box(0, 0.26, 2.4, 0.31), STAIN, 0.6)
    r.shade(r.box(0, 0.0, 2.4, 0.04), SOOT, 0.6)
    r = p["pilaster"] = s.place(12, 84, 0.24, 2.50, name="pilaster")
    r.fill(TRIM)
    r.raised(0.05, 0.25, 0.19, 2.25, 0.02, sunk=True)
    r.shade(r.box(0, 0, 0.24, 0.25), SOOT, 0.3)
    r = p["step"] = s.place(66, 20, 2.0, 0.60, name="stoop")
    r.fill("#a5a196")
    r.mottle(0.4, 0.3, 0.14)
    r.light(r.box(0, 0.54, 2.0, 0.60), "#fff4e0", 0.4)
    r.shade(r.box(0, 0, 2.0, 0.08), SOOT, 0.5)
    r = p["chimney"] = s.place(38, 108, 1.05, 3.00, name="chimney")
    op.brick(r, "#7f4434")
    r.fill("#d8d0c0", r.box(0, 2.82, 1.05, 3.0))
    r.shade(r.box(0, 2.2, 1.05, 2.82) * ramp(r.Y, 2.0, 2.82), NIGHT, 0.6)
    p["door"] = s.place(38, 78, 1.04, 2.20, name="stair door")
    op.door(p["door"], 0, 0, 1.04, 2.20, DOOR, lights=False)
    r = p["terrazzo"] = s.place(76, 76, 2.8, 2.8, name="hall floor")
    r.fill("#c9c1b0")
    r.mottle(0.07, 0.07, 0.10, octaves=1)
    r.mottle(1.5, 1.5, 0.08)
    r.fill("#8a5a44", r.box(0.0, 0, 0.16, 2.8), 0.8)
    r.shade(r.oval(1.5, 1.4, 1.0, 1.5, 0.6), SOOT, 0.22)
    p["plaster"] = s.place(60, 76, 2.2, 2.72, name="hall wall by the doors")
    oh.papered(p["plaster"], "#e6dcbc")
    p["plaster"].fill("#7f9a80", p["plaster"].box(0, 0.12, 2.2, 1.30))
    p["tread"] = s.place(38, 12, 1.1, 0.26, name="stair tread")
    oh.planks(p["tread"], "#7a5434", 0.13)
    r = p["couch"] = s.place(40, 32, 1.4, 0.8, name="couch left outside")
    r.fill("#6f7f58")
    r.mottle(0.12, 0.12, 0.22)
    r.shade(r.box(0.68, 0, 0.72, 0.8) + r.box(0, 0.38, 1.4, 0.42), NIGHT, 0.5)
    r.fill("#c0472c", r.poly([(0.85, 0.44), (1.2, 0.44), (1.2, 0.72), (0.85, 0.72)]))
    p.update(oh.swatches(s, dict(trim=TRIM, limestone="#cfc7b7", ceiling="#ddd6c2", dark="#1f1e1d")))
    p.update(oh.hoop_paint(s))
    s.save(png)
    return s, p


def roof(k, p):
    r = p["roof"]
    X, Z, half, y0 = 36.42, 6.42, 31.0, EAVE
    n = 4
    for d in (1, -1):
        for i in range(n):                                                      # four lengths a side, every other one turned over
            a, b = -X + 2 * X * i / n, -X + 2 * X * (i + 1) / n
            c, e = max(-half, min(half, a)), max(-half, min(half, b))
            pts = [(a, y0, d * Z), (b, y0, d * Z), (e, RIDGE, d * 0.12), (c, RIDGE, d * 0.12)]
            us = []
            for q in pts:
                t = (q[0] - a) / (b - a) * r.mw
                t = r.mw - t if i % 2 else t
                v = 0.0 if q[1] == y0 else r.mh
                us.append(r.uv(t, v, t, v)[:2])
            if d < 0:
                pts, us = [pts[1], pts[0], pts[3], pts[2]], [us[1], us[0], us[3], us[2]]
            k.quad_uv(pts, us)
        k.quad_uv([(d * X, y0, d * Z), (d * X, y0, -d * Z), (d * half, RIDGE, -d * 0.12), (d * half, RIDGE, d * 0.12)],
                  [r.uv(u, v, u, v)[:2] for u, v in ((0.2, 0), (13.0, 0), (6.7, 6.9), (6.5, 6.9))])


def model(s, p, st, far, hits):
    k = Skin(s)
    tr, lime = p["trim"].uv(), p["limestone"].uv()
    door = (0.0, 1.25, FL, FL + 2.25)
    order = (("A", "A"), ("B", "B"), ("A", "B"), ("B", "A"))                      # each entry's ground floor, and what is over it
    for sx, (low, high) in zip(STAIRS, order):
        n0 = len(k.quads)
        p[low].holed(k, D, () if far else [door], bottom=0.0, top=CUT)
        p[high].flat(k, D, -9.0, 9.0, CUT, EAVE)
        p["back"].holed(k, -D, () if far else [door])
        for i in range(n0, len(k.quads)):                                        # painted at the middle, moved along to its place
            pts, uv, t, role = k.quads[i]
            k.quads[i] = ([(q[0] + sx, q[1], q[2]) for q in pts], uv, t, role)
    k.east(-D, D, 0.0, EAVE, 36.0, p["end"].r.uv())
    k.west(-D, D, 0.0, EAVE, -36.0, p["end"].r.uv())
    roof(k, p)
    c = p["cornice"].uv()
    parts = 2 if far else 8
    for i in range(parts):
        a, b = -36.42 + 72.84 * i / parts, -36.42 + 72.84 * (i + 1) / parts
        k.south(a, b, EAVE - 0.30, EAVE + 0.02, 6.42, c)
        k.north(a, b, EAVE - 0.30, EAVE + 0.02, -6.42, c)
    k.east(-6.42, 6.42, EAVE - 0.30, EAVE + 0.02, 36.42, c)
    k.west(-6.42, 6.42, EAVE - 0.30, EAVE + 0.02, -36.42, c)
    if not far:
        k.down(-36.42, 36.42, D, 6.42, EAVE - 0.30, tr)
        k.down(-36.42, 36.42, -6.42, -D, EAVE - 0.30, tr)
        k.down(36.0, 36.42, -D, D, EAVE - 0.30, tr)
        k.down(-36.42, -36.0, -D, D, EAVE - 0.30, tr)
        for way, a, b, at in (("south", -36, 36, D), ("north", -36, 36, -D), ("east", -D, D, 36), ("west", -D, D, -36)):
            getattr(k, way)(a, b, -0.45, 0.0, at, lime)
    ch = p["chimney"].uv()
    for x in STAIRS:
        k.box(x - 0.55, x + 0.55, 10.20, 13.25, -2.33, -1.27, ch, "NSE" if far else "NSEWU", uvs={"U": p["dark"].uv()})
        z, y = 6.72, FL + 2.48
        k.south(x - 1.10, x + 1.10, y, y + 0.22, z, p["hood"].uv(0, 0, 2.4, 0.26))
        up = [p["hood"].uv(u, v, u, v)[:2] for u, v in ((0.05, 0.28), (2.35, 0.28), (1.22, 0.94), (1.18, 0.94))]
        k.quad_uv([(x - 1.14, y + 0.20, z + 0.02), (x + 1.14, y + 0.20, z + 0.02), (x + 0.02, y + 0.80, z + 0.02), (x - 0.02, y + 0.80, z + 0.02)], up)
        if far:
            continue
        rf = p["roof"].uv(0, 0, 1.5, 1.2)
        k.quad([(x + 1.18, y + 0.18, z + 0.02), (x + 1.18, y + 0.18, D), (x, y + 0.80, D), (x, y + 0.80, z + 0.02)], rf)
        k.quad([(x - 1.18, y + 0.18, D), (x - 1.18, y + 0.18, z + 0.02), (x, y + 0.80, z + 0.02), (x, y + 0.80, D)], rf)
        k.box(x - 1.10, x + 1.10, y, y + 0.20, D, z, tr, "EWD")
        k.box(x - 1.10, x + 1.10, y, y + 0.20, -6.72, -D, tr, "NEWUD", uvs={"N": p["hood"].uv(0, 0, 2.4, 0.26)})
        for d in (1, -1):
            for q in (-0.86, 0.86):
                lo, hi = sorted((d * D, d * (D + 0.15)))
                k.box(x + q - 0.11, x + q + 0.11, FL, y, lo, hi, p["pilaster"].uv(), ("S" if d > 0 else "N") + "EW")
            stoop, way = p["step"], "south" if d > 0 else "north"
            for i, (a, b, wide) in enumerate(((0.0, 0.64, 2.2), (0.64, 0.84, 1.9), (0.84, 1.04, 1.9))):
                lo, hi = sorted((d * (D + a), d * (D + b)))
                top = FL - 0.18 * i
                k.box(x - wide / 2, x + wide / 2, 0.0, top, lo, hi, stoop.uv(0, 0.60 - min(0.6, top), 2.0, 0.6), "EWU" + ("S" if d > 0 else "N"), uvs={"U": stoop.uv(0, 0.1, 2.0, 0.5)})
            oh.jambs(k, tr, way, x - 0.625, x + 0.625, FL, FL + 2.25, d * D, T, stoop.uv(0, 0.1, 1.2, 0.4))
    if not far:
        oh.couch(k, p["couch"], "south", STAIRS[1] + 5.0, D, 0.0, hits=hits)
        oh.hoop(k, p, "north", STAIRS[1] - 5.0, 3.05, -D)
        k.start_inside()
        halls(k, p)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


def halls(k, p):
    y0, z = FL + 0.03, D - T
    pl = p["plaster"]
    for x in STAIRS:
        a, b = x - HALL, x + HALL
        for way, at, d in (("north", z, 1), ("south", -z, -1)):
            oh.papers(k, pl, way, a, b, at, y0, CEIL, [(x, 1.25, 0, FL + 2.25)])
            oh.leaf(k, p["door"], "z", x + 0.60, *sorted((d * (z - 0.02), d * (z - 1.06))), y0, FL + 2.21, 0.03, d * (z - 1.06))
        oh.even(k, 0.86, 0.98, FL, CEIL)
        k.east(-z, z, FL, CEIL, a, p["hallwest"].r.uv())
        k.west(-z, z, FL, CEIL, b, p["halleast"].r.uv())
        k.even[-1][0].append(len(k.quads))
        oh.floor(k, p["terrazzo"], a, b, -z, z, y0, big=2.9)
        k.down(a, b, -z, z, CEIL, p["ceiling"].uv())
        t = p["tread"].uv()
        for i in range(8):                                                       # the stairs, as far as they go
            top, z1 = FL + (i + 1) * 0.20 + 0.09, -1.07 - i * 0.26
            k.south(x + 0.40, x + 1.50, top - 0.20, top, z1, t)
            k.up(x + 0.40, x + 1.50, z1 - 0.26, z1, top, t)
            k.west(z1 - 0.26, z1, y0, top, x + 0.40, p["tread"].uv(0, 0, 0.3, 0.26))


def indoors(q):
    x, y, z = q
    if FL < y < CEIL + 0.02 and abs(z) < D - T + 0.02 and min(abs(x - c) for c in STAIRS) < HALL + 0.02:
        return 1.04 + 0.14 * min(1.0, abs(z) / 5.0)
    return None


if __name__ == "__main__":
    oh.houses(__file__, "kit_garden_flats", STYLE, paint, model, "The painted garden flats: twenty-four homes, four stair halls.")
