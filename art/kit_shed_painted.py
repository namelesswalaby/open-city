"""The painted garden shed: today's `kit_shed` (3.0 x 3.8 m, eaves 2.18 m, ridge 3.20 m, ramp and open double doors) drawn
the painted way. Two owners.

    kit_shed_painted      a gardener who puts things back: sage boards, red doors, a flower box, every tool on its own nail
    kit_shed_painted_b    somebody who means to get round to it: a tarp on the roof, cardboard in the window, a rake left out

Same doorway, floor height and solid shape as today's model, which is not changed. The doors folded back, the window, the
shelves and the tools are paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_shed_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

W, S, BASE, FLOOR, EAVE, RIDGE = 1.5, 1.9, -0.30, 0.17, 2.18, 3.20
DOOR, HEAD = 0.68, 2.10                       # half the doorway, and its top
IX, IZ = 1.36, 1.76                           # the inside faces of the walls
LOW = RIDGE - IX * (RIDGE - EAVE) / W         # where an inside wall meets the underside of the roof

STYLES = {
    "": dict(seed=3101, wall="#a9b79c", trim="#eee8d8", door="#8e3b2e", roof="#4b5054", tidy=True),
    "_b": dict(seed=3117, wall="#a89880", trim="#c9c1ae", door="#56707a", roof="#5c4a42", tidy=False),
}


def footing(w):
    """Deck blocks under the floor, painted on the foot of the wall."""
    r = w.r
    m = w.box(w.a0, w.a1, BASE, 0.16)
    r.fill("#98958c", m)
    r.shade(m * r.noise(0.35, 0.2), STAIN, 0.45)
    for x in op.np.arange(0.0, r.mw + 0.01, 0.6):
        r.shade(r.box(x, 0, x + 0.025, 0.46), SOOT, 0.7)
    r.shade(w.box(w.a0, w.a1, BASE, BASE + 0.14), SOOT, 0.5)
    w.band(0.13, 0.19, "#7d6247")


def wall(w, st, eave=None):
    w.boards(st["wall"], 0.17, 0.15 if st["tidy"] else 0.6)
    if not st["tidy"]:
        w.peel(0.22)
    footing(w)
    r = w.r
    r.fill(st["trim"], w.box(w.a0, w.a0 + 0.10, 0.19, EAVE))
    r.fill(st["trim"], w.box(w.a1 - 0.10, w.a1, 0.19, EAVE))
    r.shade(w.box(w.a0 + 0.10, w.a0 + 0.14, 0.19, EAVE), SOOT, 0.5)
    r.shade(w.box(w.a1 - 0.14, w.a1 - 0.10, 0.19, EAVE), SOOT, 0.5)
    if eave:
        w.grime(eave, 0.3 if st["tidy"] else 0.65, 0.0)


def leaf(w, st, side, sag):
    """A door leaf folded back flat against the front wall: boards, a Z brace, two strap hinges."""
    r = w.r
    a, b = sorted((side * 0.73, side * 1.39))
    x0, x1 = w.span(a, b)
    y0, y1 = 0.19 - w.y0 - sag, 2.08 - w.y0 - sag
    r.shade(r.box(x0 + 0.04, y0 - 0.05, x1 + 0.06, y1 - 0.05), NIGHT, 0.55)
    m = r.box(x0, y0, x1, y1)
    r.fill(st["door"], m)
    r.shade(m * ((r.X - x0) / 0.132 % 1 < 0.09), NIGHT, 0.6)
    r.shade(m * r.noise(0.12, 0.9, 2), STAIN, 0.25 if st["tidy"] else 0.5)
    t = st["trim"]
    for q0, q1 in ((y0 + 0.06, y0 + 0.16), (y1 - 0.16, y1 - 0.06)):
        r.shade(r.box(x0, q0 - 0.035, x1, q0), NIGHT, 0.5)
        r.fill(t, r.box(x0 + 0.02, q0, x1 - 0.02, q1))
    ends = (x0 + 0.06, x1 - 0.06) if side > 0 else (x1 - 0.06, x0 + 0.06)
    r.fill(t, r.line(ends[0], y0 + 0.16, ends[1], y1 - 0.16, 0.085) * m)
    inner, out = (x0, 1) if side > 0 else (x1, -1)
    for q in (y0 + 0.30, y1 - 0.30):
        a0, a1 = sorted((inner, inner + out * 0.36))
        r.fill("#25262a", r.box(a0, q - 0.028, a1, q + 0.028))
        r.fill("#6b6c70", r.oval(inner + out * 0.30, q, 0.015, 0.015))
    if not st["tidy"] and side < 0:                                   # one board gone, and a patch of whatever was about
        r.fill(NIGHT, r.box(x0 + 0.135, y0 + 0.17, x0 + 0.265, y0 + 0.66), 0.9)
        r.fill("#b08b5a", r.box(x0 + 0.20, y1 - 0.78, x1 - 0.08, y1 - 0.40))
        for dx, dy in ((0.23, 0.74), (0.23, 0.44), (0.54, 0.74), (0.54, 0.44)):
            r.fill(SOOT, r.oval(x0 + dx, y1 - dy, 0.014, 0.014))


def front(w, st):
    wall(w, st)
    r = w.r
    r.shade(w.box(-W, W, 2.55, RIDGE), SOOT, 0.12)
    w.doorway(0.0, 2 * DOOR, 0.16, HEAD, st, "doorway", hall="#4a3826")
    leaf(w, st, -1, 0.0 if st["tidy"] else 0.04)
    leaf(w, st, 1, 0.0)
    # the gable vent
    x, y = w.x(0.0), 2.62 - w.y0
    r.shade(r.box(x - 0.17, y - 0.24, x + 0.23, y + 0.19), SOOT, 0.5)
    r.fill(st["trim"], r.box(x - 0.20, y - 0.20, x + 0.20, y + 0.20))
    r.fill("#26282a", r.box(x - 0.13, y - 0.13, x + 0.13, y + 0.13))
    for i in range(3):
        r.fill("#8d8a80", r.box(x - 0.13, y - 0.11 + i * 0.09, x + 0.13, y - 0.075 + i * 0.09))
    if st["tidy"]:                                                    # a horseshoe for luck, and the number of nothing: a slate
        r.fill("#3b3e42", r.oval(x, 2.36 - w.y0, 0.085, 0.09))
        r.fill(st["wall"], r.oval(x, 2.35 - w.y0, 0.048, 0.055))
        r.fill(st["wall"], r.box(x - 0.05, 2.26 - w.y0, x + 0.05, 2.33 - w.y0))
    else:
        r.drip(x - 0.1, y - 0.2, 0.8, 0.12, RUST, 0.55)
        r.drip(x + 0.9, 3.0 - w.y0, 0.9, 0.14, STAIN, 0.5)


def back(w, st):
    wall(w, st)
    r = w.r
    x, y = w.x(0.0), 2.62 - w.y0
    r.fill(st["trim"], r.box(x - 0.20, y - 0.20, x + 0.20, y + 0.20))
    r.fill("#26282a", r.box(x - 0.13, y - 0.13, x + 0.13, y + 0.13))
    if st["tidy"]:                                                    # the water butt's downpipe and a coiled hose
        c, q = w.x(-0.55), 1.30 - w.y0
        for g in (0.26, 0.21, 0.16):
            r.fill("#3f7a45", r.oval(c, q, g, g))
            r.fill(mix(st["wall"], "#000000", 0.25), r.oval(c, q, g - 0.028, g - 0.028))
        r.fill("#7a5b3e", r.box(c - 0.05, q + 0.20, c + 0.05, q + 0.34))
    else:
        for a, c in ((-0.6, "#7d4f33"), (0.45, "#8d8a80")):          # sheets of tin nailed over something
            m = w.box(a - 0.35, a + 0.35, 0.45, 1.25)
            r.fill(c, m)
            r.shade(m * ((r.X / 0.09) % 1 < 0.4), SOOT, 0.4)
            r.fill(RUST, m * op.ramp(r.noise(0.2, 0.2), 0.5, 0.75), 0.6)


def side(w, st, window):
    wall(w, st, EAVE)
    r = w.r
    if window:
        h = dict(trim=st["trim"], cloth="#d9a13f")
        if st["tidy"]:
            w.window(0.0, 1.05, 1.82, 0.78, h, "none", ("plant",), name="side window", cross=True)
        else:
            w.window(0.0, 1.05, 1.82, 0.78, h, "card", (), name="side window", cross=True)
    if not st["tidy"]:
        if window:
            c, q = w.x(-1.05), 0.55 - w.y0                            # a tyre nobody took to the tip
            r.shade(r.oval(c + 0.05, q - 0.04, 0.38, 0.38), NIGHT, 0.5)
            r.fill("#232222", r.oval(c, q, 0.37, 0.37))
            r.fill("#4a4844", r.oval(c, q, 0.24, 0.24))
            r.fill("#232222", r.oval(c, q, 0.19, 0.19))
            w.drips(((1.2, 1.9, 1.2), (-0.9, 2.0, 0.8)))
        else:
            w.pipe(-1.55, 0.35, 2.1, "#7d6a58")
            w.drips(((-1.55, 1.2, 0.9), (0.7, 2.1, 1.4)))


def inner(r, st, kind):
    """The inside of the walls: bare boards on studs, and everything that hangs or stands against them."""
    oh.planks(r, "#8a6a48" if st["tidy"] else "#746353", 0.19)
    r.shade(r.noise(0.9, 1.0), STAIN, 0.25 if st["tidy"] else 0.55)
    for x in op.np.arange(0.05, r.mw, 0.85):
        r.shade(r.box(x + 0.09, 0, x + 0.13, r.mh), NIGHT, 0.45)
        r.fill("#9b7a52", r.box(x, 0, x + 0.09, r.mh), 0.75)
    r.shade(op.ramp(r.Y, 1.6, r.mh), NIGHT, 0.55)
    pots = ("#b0603e", "#a5512f", "#c07048")
    tins = ("#5c7f86", "#c98d35", "#a8472f", "#d9d2bc", "#6a7a4a")
    if kind == "back":                                               # two shelves
        for y in (0.72, 1.32):
            y -= FLOOR - 0.16
            x = 0.10
            i = int(y * 7)
            while x < r.mw - 0.35:
                i += 1
                if st["tidy"]:
                    r.fill(pots[i % 3], r.poly([(x, y + 0.22), (x + 0.22, y + 0.22), (x + 0.18, y), (x + 0.04, y)]))
                    r.light(r.box(x, y + 0.18, x + 0.22, y + 0.22), "#fff0d0", 0.3)
                    x += 0.30
                    if i % 3 == 0:
                        r.fill(tins[i % 5], r.box(x, y, x + 0.20, y + 0.30))
                        r.fill("#efe6d2", r.box(x + 0.02, y + 0.10, x + 0.18, y + 0.19))
                        x += 0.28
                else:
                    wd, hi = r.rng.uniform(0.14, 0.34), r.rng.uniform(0.10, 0.36)
                    r.fill(tins[r.rng.integers(5)], r.box(x, y, x + wd, y + hi))
                    r.shade(r.box(x, y, x + wd, y + hi) * r.noise(0.1, 0.1), RUST, 0.6)
                    x += wd + r.rng.uniform(0.0, 0.18)
            r.shade(r.box(0, y - 0.20, r.mw, y - 0.05), NIGHT, 0.5)
            r.fill("#a98357", r.box(0, y - 0.05, r.mw, y))
        for x in (0.4, 1.5):                                         # sacks on the floor
            r.fill("#b9a878" if st["tidy"] else "#8f8464", r.poly([(x, 0), (x + 0.55, 0), (x + 0.47, 0.42), (x + 0.06, 0.46)]))
            r.fill("#3f6a45", r.box(x + 0.13, 0.14, x + 0.40, 0.28))
    elif kind == "tools":
        r.fill("#5a4330", r.box(0.2, 1.50, r.mw - 0.2, 1.62))
        for i, kit in enumerate(("spade", "fork", "rake", "shears", "saw", "can")):
            x = 0.5 + i * 0.50
            tilt = 0.0 if st["tidy"] else r.rng.uniform(-0.28, 0.28)
            if not st["tidy"] and i in (1, 4):
                continue                                             # lent, or lost
            foot = x + tilt
            r.shade(r.line(x + 0.05, 1.52, foot + 0.05, 0.40, 0.06), NIGHT, 0.5)
            if kit in ("spade", "fork", "rake"):
                r.fill("#c89a5c", r.line(x, 1.62, foot, 0.55, 0.045))
                if kit == "spade":
                    r.fill("#9aa0a0", r.poly([(foot - 0.13, 0.55), (foot + 0.13, 0.55), (foot + 0.11, 0.30), (foot, 0.22), (foot - 0.11, 0.30)]))
                else:
                    r.fill("#8f9494", r.box(foot - 0.16, 0.50, foot + 0.16, 0.56))
                    for d in (-0.14, -0.05, 0.05, 0.14):
                        r.fill("#8f9494", r.box(foot + d - 0.012, 0.30 if kit == "fork" else 0.40, foot + d + 0.012, 0.52))
            elif kit == "shears":
                r.fill("#a9aeae", r.line(x - 0.10, 0.90, x + 0.04, 1.30, 0.04))
                r.fill("#a9aeae", r.line(x + 0.10, 0.90, x - 0.04, 1.30, 0.04))
                r.fill("#a8472f", r.line(x + 0.04, 1.30, x + 0.10, 1.52, 0.05))
                r.fill("#a8472f", r.line(x - 0.04, 1.30, x - 0.10, 1.52, 0.05))
            elif kit == "saw":
                r.fill("#a4a9a8", r.poly([(x - 0.12, 0.65), (x + 0.02, 0.65), (x + 0.10, 1.32), (x - 0.10, 1.32)]))
                r.fill("#c89a5c", r.box(x - 0.12, 1.30, x + 0.12, 1.55))
                r.fill("#4a3826", r.oval(x, 1.42, 0.05, 0.06))
            else:
                r.fill("#3f7a55" if st["tidy"] else "#8a5a3a", r.box(x - 0.17, 0.95, x + 0.15, 1.30))
                r.fill("#3f7a55" if st["tidy"] else "#8a5a3a", r.line(x + 0.12, 1.02, x + 0.34, 1.34, 0.05))
        if st["tidy"]:
            for x in (0.6, 1.35):
                r.fill("#d8cfae", r.box(x, 0.0, x + 0.55, 0.24))
    else:                                                            # the mower, parked
        x = 1.0
        body = "#b03a2a" if st["tidy"] else "#7a5a3a"
        r.shade(r.box(x - 0.1, 0.0, x + 1.1, 0.12), NIGHT, 0.6)
        r.fill("#33353a", r.line(x + 0.75, 0.35, x + 1.35, 1.05, 0.045))
        r.fill("#33353a", r.line(x + 1.25, 1.05, x + 1.45, 1.05, 0.07))
        r.fill(body, r.poly([(x, 0.15), (x + 0.9, 0.15), (x + 0.82, 0.42), (x + 0.1, 0.42)]))
        r.fill("#3a3d42", r.box(x + 0.28, 0.42, x + 0.60, 0.62))
        for c in (x + 0.12, x + 0.80):
            r.fill("#1f1e1e", r.oval(c, 0.14, 0.14, 0.14))
            r.fill("#9aa0a0", r.oval(c, 0.14, 0.05, 0.05))
        c = x + 2.0
        if st["tidy"]:
            r.fill("#5a4330", r.box(c, 1.20, c + 0.9, 1.25))
            for d, col in ((0.1, "#d9a13f"), (0.38, "#5c7f86"), (0.66, "#a8472f")):
                r.fill(col, r.box(c + d, 1.25, c + d + 0.16, 1.48))
        else:
            r.fill("#232222", r.oval(c + 0.3, 1.05, 0.28, 0.28))     # a bicycle wheel, on its own
            r.fill("#746353", r.oval(c + 0.3, 1.05, 0.24, 0.24))
            for i in range(6):
                a = i * op.np.pi / 6
                dx, dy = 0.25 * op.np.cos(a), 0.25 * op.np.sin(a)
                r.fill("#c9cccc", r.line(c + 0.3 - dx, 1.05 - dy, c + 0.3 + dx, 1.05 + dy, 0.012))
    r.shade(r.box(0, 0, r.mw, 0.10), NIGHT, 0.5)


def paint(st, png):
    s = Sheet(512, 704, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -W, W, BASE, RIDGE, 210, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", -W, W, BASE, RIDGE, 150, "back")
    back(p["back"], st)
    p["east"] = Wall(s, "east", -S, S, BASE, EAVE, 230, "east side")
    side(p["east"], st, True)
    p["west"] = Wall(s, "west", -S, S, BASE, EAVE, 180, "west side")
    side(p["west"], st, False)
    r = p["roof"] = s.place(240, 120, 4.32, 2.15, name="roof")
    oh.roofing(r, st["roof"], row=0.19, mend=0 if st["tidy"] else 3, moss=0.0 if st["tidy"] else 0.5)
    r.light(r.box(0, r.mh - 0.10, r.mw, r.mh), "#d8d4c8", 0.18)
    r.shade(r.box(0, r.mh - 0.13, r.mw, r.mh - 0.10), NIGHT, 0.6)
    if st["tidy"]:
        p["roofb"] = r
    else:
        r = p["roofb"] = s.place(240, 120, 4.32, 2.15, name="roof with the tarp")
        oh.roofing(r, st["roof"], row=0.19, mend=2, moss=0.4, tarp=(1.1, 3.0, 0.35, 1.75))
        r.shade(r.box(0, r.mh - 0.13, r.mw, r.mh - 0.10), NIGHT, 0.6)
    r = p["under"] = s.place(64, 64, 2.15, 2.15, name="under the roof")
    oh.planks(r, "#8a6c4c", 0.2)
    for x in (0.25, 0.95, 1.65):
        r.shade(r.box(x, 0, x + 0.12, r.mh), NIGHT, 0.45)
    p["inback"] = s.place(128, 144, 2.72, RIDGE - FLOOR, name="shelves inside")
    inner(p["inback"], st, "back")
    p["infront"] = s.place(64, 72, 2.72, RIDGE - FLOOR, name="front wall inside")
    oh.planks(p["infront"], "#7d6045" if st["tidy"] else "#6a5a4c", 0.19)
    p["ineast"] = s.place(150, 92, 3.52, LOW - FLOOR, name="tool wall inside")
    inner(p["ineast"], st, "tools")
    p["inwest"] = s.place(150, 92, 3.52, LOW - FLOOR, name="mower wall inside")
    inner(p["inwest"], st, "mower")
    r = p["floor"] = s.place(64, 86, 2.72, 3.66, name="floor")
    oh.planks(r, "#8a6c4c", 0.17, 0.5 if st["tidy"] else 1.0)
    r.shade(r.noise(0.7, 0.7), STAIN, 0.2 if st["tidy"] else 0.6)
    r = p["ramp"] = s.place(56, 26, 1.56, 0.66, name="ramp")
    oh.planks(r, "#7e6142", 0.13, 0.8)
    for y in (0.14, 0.34, 0.52):
        r.fill("#5a4330", r.box(0, y, r.mw, y + 0.04))
    r = p["box"] = s.place(48, 16, 0.88, 0.26, name="flower box")
    r.fill(st["trim"])
    r.fill("#4d6e46", r.box(0, 0.14, r.mw, r.mh))
    for i in range(18):
        r.fill(("#d8482f", "#f2dc8c", "#e98fae")[i % 3], r.oval(0.03 + i * 0.048, 0.19 + 0.03 * (i % 2), 0.028, 0.028))
    r.shade(r.box(0, 0, r.mw, 0.04), SOOT, 0.6)
    p.update(oh.swatches(s, dict(trim=st["trim"], dark="#2a2c2e", handle="#a98357", iron="#5f5b54")))
    s.lamps.clear()                                                  # nobody leaves a lamp on in a shed
    s.save(png)
    return s, p


def gabled(k, r, way, at, floor, low, holes=()):
    """An inside wall under the roof: a rectangle to where the roof comes down, less the doorway, and the triangle above.
    The picture is as wide as the wall."""
    from oc_game import wall_pieces
    u = (lambda x: x + IX) if way == "south" else (lambda x: IX - x)
    for a, b, y0, y1 in wall_pieces(-IX, IX, floor, low, holes):
        x0, x1 = sorted((u(a), u(b)))
        getattr(k, way)(a, b, y0, y1, at, r.uv(x0, y0 - floor, x1, y1 - floor))
    a0, a1 = (-IX, IX) if way == "south" else (IX, -IX)
    pts = [(a0, low, at), (a1, low, at), (a1 * 0.015, RIDGE, at), (a0 * 0.015, RIDGE, at)]
    k.quad_uv(pts, [r.uv(u(x), y - floor, u(x), y - floor)[:2] for x, y, _ in pts])


def model(s, p, st, far, hits):
    k = Skin(s)
    door = [(0.0, 2 * DOOR, FLOOR, HEAD)]
    f = p["front"]
    f.holed(k, S, () if far else door, top=EAVE)
    f.gable(k, S, EAVE, RIDGE)
    b = p["back"]
    b.holed(k, -S, top=EAVE)
    b.gable(k, -S, EAVE, RIDGE)
    p["east"].flat(k, W, -S, S, BASE, EAVE)
    p["west"].flat(k, -W, -S, S, BASE, EAVE)
    oh.gable_roof(k, {-1: p["roof"], 1: p["roofb"]}, p["trim"], "z", 0.0, -2.16, 2.16, 1.78, 2.10, 3.31, thick=0.11,
                  under=p["under"], far=far, board=0.11)
    k.quad([(-0.78, 0.02, 2.55), (0.78, 0.02, 2.55), (0.78, FLOOR, S), (-0.78, FLOOR, S)], p["ramp"].uv())
    wood = p["ramp"].uv(0, 0, 0.5, 0.12)
    if not far:
        k.south(-0.78, 0.78, -0.08, 0.02, 2.55, wood)
        k.quad([(0.78, -0.08, 2.55), (0.78, -0.08, S), (0.78, FLOOR, S), (0.78, 0.02, 2.55)], wood)
        k.quad([(-0.78, -0.08, S), (-0.78, -0.08, 2.55), (-0.78, 0.02, 2.55), (-0.78, FLOOR, S)], wood)
        oh.jambs(k, p["trim"].uv(), "south", -DOOR, DOOR, FLOOR, HEAD, S, S - IZ)
        k.box(-0.07, 0.07, 3.28, 3.36, -2.18, 2.18, p["dark"].uv(), "NSEWU")
    if st["tidy"]:
        k.box(1.50, 1.74, 0.76, 0.99, -0.44, 0.44, p["box"].uv(), "E" if far else "NSEUD", uvs={"U": p["box"].uv(0, 0.15, 0.88, 0.26)})
    elif not far:                                                    # the rake, where it was dropped
        h = p["handle"].uv()
        foot, top = (1.86, -0.02, 0.95), (1.52, 1.78, 1.30)
        (x0, y0, z0), (x1, y1, z1), t = foot, top, 0.026
        k.quad([(x0, y0, z0 + t), (x0, y0, z0 - t), (x1, y1, z1 - t), (x1, y1, z1 + t)], h)
        k.quad([(x0 - t, y0, z0), (x0 + t, y0, z0), (x1 + t, y1, z1), (x1 - t, y1, z1)], h)
        k.box(1.80, 1.92, -0.02, 0.09, 0.66, 1.24, p["iron"].uv(), "NSEWU")
    if far:
        oh.bake(k, strength=0.25, inset=0.6)
        return k
    k.start_inside()
    k.up(-IX, IX, -IZ, S, FLOOR, p["floor"].uv())
    gabled(k, p["inback"], "south", -IZ, FLOOR, LOW)
    gabled(k, p["infront"], "north", IZ, FLOOR, LOW, door)
    k.east(-IZ, IZ, FLOOR, LOW, -IX, p["inwest"].uv())
    k.west(-IZ, IZ, FLOOR, LOW, IX, p["ineast"].uv())
    oh.bake(k, strength=0.45, inset=0.5,
            inside=lambda q: 0.98 if abs(q[0]) < IX + 0.005 and abs(q[2]) < IZ + 0.005 and 0.1 < q[1] < RIDGE else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_shed", STYLES, paint, model, "The painted garden shed, two owners.")
