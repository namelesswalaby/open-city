"""The painted Glebe duplex: today's `mill_glebe_duplex` (12.4 x 8.4 m, eaves 5.30 m, ridge 6.83 m) drawn the painted way.
Two homes under one roof, so each painting shows two lots of people who do not agree about anything.

    mill_glebe_duplex_painted      a shift-working family with a hoop over the window; two commuters with blinds and herbs
    mill_glebe_duplex_painted_b    three lads, a couch outside and a bedsheet for a curtain; a widow with lace and fairy lights
    mill_glebe_duplex_painted_c    a night worker with foil on the glass; a houseful, with a hoop, and boxes never unpacked

Same doors, rooms, furniture and solid shape as today's model, which is not changed (the couch of _b is solid too).
Each wall of the house is one picture, windows and all (art/lib/oc_house.py). Each has a far copy, <name>_far.

Run with:  python3 art/build.py mill_glebe_duplex_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, flip, mix

E, S, EAVE, RIDGE, CEIL = 6.20, 4.20, 5.30, 6.75, 2.60

# west is x < 0, on the left as you face it from the road. Windows: (what hangs in it, what is on the sill)
STYLES = {
    "": dict(seed=2007, roof="#4a4d50", brick="#9b5846", trim="#e9e5d9", mend=0,
             west=dict(wall="#c9d0c8", door="#35546c", cloth="#5c7f9a", front=("blind:0.2", ("drawings", "drawings")), up=("sheet:stars", "stars"), up2=("blind:0.6", ()),
                       back=("none", "plant"), side=("roller:0.4", ()), hoop=True, bench=True,
                       paper=("#c8d2cc", None, None, (("drawings", 0.8, 1.55), ("hooks", 2.2, 1.7))), kitchen="#dcd8b8", sofa="#46627c", number="12"),
             east=dict(wall="#dcd3bd", door="#8c3f32", cloth="#e8e2d2", front=("blind:0.55", ("plant",)), up=("blind:0.8", "lamp"), up2=("blind:0.35", ()),
                       back=("blind:0.4", "plant"), side=("blind:0.6", ()), planters=True,
                       paper=("#d9c8a6", None, None, (("landscape", 1.0, 1.65), ("clock", 2.3, 1.8))), kitchen="#d2dcd6", sofa="#a85a42", number="14")),
    "_b": dict(seed=2011, roof="#5a4c44", brick="#8a5a4a", trim="#e4ddcb", mend=2,
               west=dict(wall="#a9a18c", door="#5a6b45", cloth="#d8c08a", front=("sheet:tartan", ("bottles", "guitar")), up=("sheet:stripes", ()), up2=("none", ("tv",)),
                         back=("card", "bottles"), side=("sheet:camo", ()), couch="#8a6a44", peel=0.42,
                         paper=("#b9ae94", None, None, (("poster", 0.7, 1.6), ("guitar", 1.55, 1.5), ("poster2", 2.35, 1.6))), kitchen="#cfc49c", sofa="#6a5a44", number="7"),
               east=dict(wall="#e2d6da", door="#7d5f86", cloth="#fbf4e6", front=("lace", ("plant", "cat")), up=("lace", "lamp"), up2=("lace", ()),
                         back=("lace", "plant"), side=("lace", ()), planters=True, fairy=True,
                         paper=("#e8d3cb", "#d9b0aa", None, (("family", 1.45, 1.6),)), kitchen="#e6dcb4", sofa="#9a6a78", number="9")),
    "_c": dict(seed=2016, roof="#43484a", brick="#a06a4c", trim="#ddd8ca", mend=1,
               west=dict(wall="#8fa3ae", door="#3a3d42", cloth="#6b6f74", front=("foil", ()), up=("foil", ()), up2=("ply", ()),
                         back=("blind:0.9", ()), side=("foil", ()), peel=0.25,
                         paper=("#aab3b4", None, None, (("clock", 0.7, 1.8), ("crack", 2.0, 1.7))), kitchen="#c8ccc4", sofa="#4a4d52", number="3"),
               east=dict(wall="#d8b67c", door="#2f6b62", cloth="#c9553f", front=("drape", ("boxes", "trophies")), up=("sheet:ducks", "drawings"), up2=("drape", ("cooler",)),
                         back=("none", "boxes"), side=("sheet:flowers", ()), hoop=True, bench=True, planters=True,
                         paper=("#e2c08c", None, "#b98a5a", (("family", 0.9, 1.7), ("drawings", 2.2, 1.6))), kitchen="#d9e0c0", sofa="#b0523e", number="5")),
}
HOMES = (("west", -1), ("east", 1))


def kitchen_front(r, door, washer=False):
    """Fitted cupboards 2.8 x 0.94 m, the worktop's edge along the top."""
    r.fill(door)
    n = 5
    for i in range(n):
        a, b = r.mw * i / n + 0.02, r.mw * (i + 1) / n - 0.02
        r.raised(a, 0.12, b, 0.68, 0.03, dark="#5a5044")
        r.raised(a, 0.70, b, 0.86, 0.025, dark="#5a5044")
        r.fill("#6d675c", r.box((a + b) / 2 - 0.07, 0.77, (a + b) / 2 + 0.07, 0.79))
        r.fill("#6d675c", r.box(b - 0.06, 0.50, b - 0.04, 0.63))
    a, b = r.mw * 0.6 + 0.02, r.mw * 0.8 - 0.02
    r.fill("#ddd9cf" if washer else "#2a2c2e", r.box(a, 0.04, b, 0.87))
    if washer:
        r.fill("#8f9494", r.oval((a + b) / 2, 0.42, 0.20, 0.20))
        r.fill("#25323a", r.oval((a + b) / 2, 0.42, 0.155, 0.155))
        r.fill("#c04a3a", r.oval((a + b) / 2 - 0.03, 0.37, 0.10, 0.07))
    else:
        r.fill("#8a4a2a", r.box(a + 0.07, 0.25, b - 0.07, 0.60), 0.8)
        r.fill("#b5b9b6", r.box(a + 0.05, 0.65, b - 0.05, 0.68))
    r.fill("#8a6a48", r.box(0, 0.88, r.mw, r.mh))
    r.shade(r.box(0, 0.83, r.mw, 0.88), NIGHT, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.10), NIGHT, 0.75)


def worktop(r):
    """Seen from above, the wall along the top edge: a sink, a hob, last night's dishes."""
    r.fill("#8a6a48")
    r.mottle(0.6, 0.2, 0.12)
    r.fill("#a9aeae", r.box(0.45, 0.12, 1.05, 0.54))
    r.shade(r.box(0.50, 0.16, 0.92, 0.50), NIGHT, 0.5)
    r.fill("#1d1e20", r.box(1.72, 0.08, 2.22, 0.56))
    for x in (1.85, 2.09):
        for y in (0.20, 0.44):
            r.fill("#5a4038", r.oval(x, y, 0.075, 0.075))
    r.fill("#e8e2d2", r.oval(1.25, 0.28, 0.11, 0.11))
    r.fill("#b0523e", r.oval(1.25, 0.28, 0.06, 0.06))
    r.fill("#c98d35", r.box(2.42, 0.32, 2.62, 0.56))
    r.fill("#5d8a45", r.oval(0.22, 0.42, 0.10, 0.10))


def bookcase(r):
    r.fill("#6b4a30")
    r.fill("#2c2018", r.box(0.05, 0.06, r.mw - 0.05, r.mh - 0.05))
    for y in (0.06, 0.52, 0.98, 1.44):
        x = 0.07
        while x < r.mw - 0.14:
            w, h = r.rng.uniform(0.03, 0.08), r.rng.uniform(0.20, 0.34)
            r.fill(("#a8472f", "#d9c27a", "#5c7f86", "#efe6d2", "#7c9a58", "#35546c", "#8a6a8a")[r.rng.integers(7)], r.box(x, y, x + w, y + h))
            x += w + (0.12 if r.rng.random() < 0.12 else 0.006)
        r.fill("#8a5d38", r.box(0, y - 0.05, r.mw, y))


def fridge(r, colour="#cfd2ce"):
    r.fill(colour)
    r.mottle(0.6, 1.2, 0.05)
    r.shade(r.box(0, 1.18, r.mw, 1.205), NIGHT, 0.8)
    r.fill("#8a8f8f", r.box(0.06, 0.80, 0.09, 1.12))
    r.fill("#8a8f8f", r.box(0.06, 1.26, 0.09, 1.50))
    for x, y, c in ((0.25, 1.45, "#d8482f"), (0.45, 1.50, "#3f6fb0"), (0.36, 1.33, "#e0a92e"), (0.42, 1.0, "#f6f1e2"), (0.28, 0.95, "#4f8c44")):
        r.fill(c, r.box(x, y, x + 0.10, y + 0.11))
    r.shade(r.box(0, 0, r.mw, 0.08), NIGHT, 0.7)


def front_or_back(w, st, front):
    """One long wall for the two homes, each half in its own colour."""
    r = w.r
    w.boards("#ddd8ca", 0.19, 0.25)
    for side, d in HOMES:
        h = st[side]
        a, b = sorted((0.0, d * E))
        m = w.box(a, b, 0.95, EAVE)
        r.fill(mix(h["wall"], "#000000", 0), m, 0.55)
        r.shade(m, h["wall"], 0.45)
        if h.get("peel"):
            low = 1 - op.ramp(r.Y, 1.0, 4.5)
            n = op.ramp(r.noise(0.8, 0.25, 4) + 0.10 * low, 0.80 - h["peel"] * 0.30, 0.86 - h["peel"] * 0.30)
            r.fill("#8d8270", n * m, 0.75)
    # the brick skirt and pilaster, course by course under one paint
    b = w.cut(-E, E, 0.0, 0.90, "brick skirt")
    op.brick(b, st["brick"], lively=0.3)
    c = w.cut(-0.12, 0.12, 0.90, EAVE, "brick pilaster")
    op.brick(c, st["brick"], lively=0.3)
    w.band(0.90, 0.97, "#c6bfae")
    w.band(2.68, 2.80, st["trim"])
    w.corners(st["trim"], 0.13)
    r.shade(w.box(-0.22, -0.12, 0.97, EAVE) + w.box(0.12, 0.17, 0.97, EAVE), SOOT, 0.5)
    w.grime(EAVE, 0.5, 0.0 if front else 0.55)
    w.pipe(0.15, 0.05, EAVE - 0.1)
    for side, d in HOMES:
        h = dict(st[side], trim=st["trim"])
        f = lambda n: h[n]
        if front:
            w.doorway(d * 4.35, 1.32, 0.0, 2.28, st, "doorway " + side, hall=mix(h["paper"][0], "#3a2a1c", 0.55))
            w.window(d * 1.80, 0.96, 2.24, 1.90, h, *f("front"), lights=2, glow=0.15, name="front window " + side)
            w.window(d * 1.80, 3.35, 4.55, 1.60, h, *f("up"), lights=2, name="bedroom window " + side)
            w.window(d * 4.35, 3.35, 4.55, 1.10, h, *f("up2"), glow=0.1, name="small bedroom window " + side)
            oh.meter(w, d * 0.45, 1.12)
            oh.lantern(w, d * 5.28, 1.86)
            oh.number(w, h["number"], d * 5.28, 1.46, "#2b2825")
            r.shade(w.box(d * 4.35 - 1.2, d * 4.35 + 1.2, 1.9, 2.92, 0.12), SOOT, 0.45)          # under the porch roof
            w.drips(((d * 3.1, 2.9, 0.9), (d * 5.6, 2.9, 0.7), (d * 2.7, 0.88, 0.5)))
            if h.get("fairy"):
                oh.fairy(w, d * 0.4, d * 3.0, 2.62)
                oh.fairy(w, d * 3.2, d * 5.6, 3.05, 0.06)
        else:
            w.doorway(d * 4.35, 1.16, 0.0, 2.24, st, "back doorway " + side, hall=mix(h["kitchen"], "#3a2a1c", 0.55))
            w.window(d * 1.95, 1.04, 2.18, 1.60, h, *f("back"), lights=2, name="kitchen window " + side)
            w.window(d * 1.95, 3.35, 4.55, 1.45, h, *f("up2"), lights=2, name="back bedroom window " + side)
            w.window(d * 4.35, 3.45, 4.55, 1.00, h, "blind:0.5", (), name="bathroom window " + side)
            x = w.x(d * 0.85)
            r.fill("#a4a7a0", r.box(x - 0.12, 2.05, x + 0.12, 2.29))
            r.fill(NIGHT, r.oval(x, 2.17, 0.07, 0.07))
            r.drip(x, 2.05, 0.9, 0.12, SOOT, 0.6)
            oh.lantern(w, d * 3.45, 1.95)
            w.drips(((d * 5.4, 2.68, 1.0), (d * 2.9, 0.88, 0.6)))


def end(w, st, h, side):
    w.boards("#ddd8ca", 0.19, 0.25)
    r = w.r
    r.fill(h["wall"], 1.0, 0.55)
    r.shade(1.0, h["wall"], 0.45)
    if h.get("peel"):
        w.peel(h["peel"])
    op.brick(w.cut(-S, S, 0.0, 0.90, "brick skirt"), st["brick"], lively=0.3)
    w.band(0.90, 0.97, "#c6bfae")
    w.band(2.68, 2.80, st["trim"])
    w.band(EAVE - 0.06, EAVE + 0.06, st["trim"])
    w.corners(st["trim"], 0.13, EAVE)
    w.grime(None, 0.5, 0.25)
    r.shade(op.ramp(r.Y + np_abs(r.X - r.mw / 2) * (RIDGE - EAVE) / S, RIDGE - 0.6, RIDGE), SOOT, 0.55)      # under the sloping eaves
    h = dict(h, trim=st["trim"])
    w.window(1.85, 1.12, 2.18, 0.86, h, *h["side"], name="hall window")
    w.window(-1.65, 0.98, 2.18, 1.20, h, *h["back"], lights=2, name="side kitchen window")
    w.window(0.0, 3.40, 4.55, 1.10, h, *h["up"], glow=0.2, name="landing window")
    x = w.x(0.0)
    r.fill(st["trim"], r.box(x - 0.19, 5.70, x + 0.19, 6.13))
    for i in range(5):
        r.fill("#3a3833", r.box(x - 0.14, 5.75 + i * 0.07, x + 0.14, 5.79 + i * 0.07))
    r.drip(x, 5.70, 0.6, 0.2, SOOT, 0.4)
    w.drips(((-0.9, 2.66, 1.0), (3.2, 2.66, 0.8), (0.4, 3.24, 0.5)))


def np_abs(v):
    return op.np.abs(v)


def paint(st, png):
    s = Sheet(1024, 640, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -E, E, 0.0, EAVE, 488, "front")
    front_or_back(p["front"], st, True)
    p["back"] = Wall(s, "north", -E, E, 0.0, EAVE, 488, "back")
    front_or_back(p["back"], st, False)
    p["roof"] = s.place(224, 86, 12.84, 4.70, name="roof")
    oh.roofing(p["roof"], st["roof"], mend=st["mend"], moss=0.15)
    p["skirt"] = s.place(80, 22, 2.40, 0.62, name="footing")
    op.stone(p["skirt"], "#aaa496", h=0.31, w=1.2)
    p["porch"] = s.place(84, 34, 2.40, 0.94, name="porch floor")
    r = p["porch"]
    r.fill("#aaa496")
    r.mottle(0.5, 0.5, 0.12)
    r.shade(op.ramp(r.noise(0.4, 0.4), 0.5, 0.8), STAIN, 0.4)
    p["porchroof"] = s.place(66, 28, 2.5, 1.05, name="porch roof")
    oh.roofing(p["porchroof"], st["roof"], row=0.17)
    p["wood"] = s.place(44, 22, 0.92, 0.46, name="bench and planter wood")
    oh.planks(p["wood"], "#7a5b3e", 0.115)
    p["green"] = s.place(44, 22, 0.88, 0.30, name="herbs and flowers")
    r = p["green"]
    r.fill("#4d6e46")
    r.mottle(0.10, 0.10, 0.5)
    for i in range(22):
        r.fill(("#e8d9c0", "#c0472c", "#8fb060", "#d9a13f")[i % 4], r.oval(r.rng.uniform(0, 0.88), r.rng.uniform(0.08, 0.3), 0.028, 0.026))
    p["bin"] = s.place(20, 44, 0.42, 0.95, name="wheelie bin")
    r = p["bin"]
    r.fill("#3f4a47")
    r.raised(0.03, 0.05, 0.39, 0.80, 0.03, sunk=True)
    r.fill("#5a6a4a", r.box(0, 0.85, 0.42, 0.95))
    r.fill("#e8e2d2", r.box(0.13, 0.45, 0.29, 0.62))
    for side, d in HOMES:
        h = st[side]
        w = p["end" + side] = Wall(s, side, -S, S, 0.0, RIDGE, 300, side + " side")
        end(w, st, h, side)
        r = p["door" + side] = s.place(38, 82, 0.96, 2.18, name="door " + side)
        op.door(r, 0, 0, r.mw, r.mh, h["door"], lights=False)
        for n, kit in (("room", False), ("kitchen", True)):
            r = p[n + side] = s.place(122, 108, 2.9, 2.58, name=("living room wall " if not kit else "kitchen wall ") + side)
            if kit:
                oh.papered(r, h["kitchen"], hang=(("tiles", 0, 0), ("shelf", 1.4, 1.85)))
            else:
                oh.papered(r, h["paper"][0], h["paper"][1], h["paper"][2], h["paper"][3])
        r = p["sofa" + side] = s.place(32, 26, 1.0, 0.8, name="sofa " + side)
        r.fill(h["sofa"])
        r.mottle(0.12, 0.12, 0.18)
        r.shade(r.box(0.48, 0, 0.52, 0.8) + r.box(0, 0.36, 1.0, 0.40), NIGHT, 0.4)
        r.light(r.box(0, 0.74, 1.0, 0.8), "#ffffff", 0.2)
        r = p["day" + side] = s.place(36, 38, 1.2, 1.3, name="window from indoors " + side)
        oh.daylight(r, dict(h, trim=st["trim"]), h["front"][0] if h["front"][0].split(":")[0] in ("sheet", "foil", "lace", "drape") else None)
    r = p["kfront"] = s.place(100, 34, 2.8, 0.94, name="kitchen cupboards")
    kitchen_front(r, "#cdd2cf")
    r = p["kfront2"] = s.place(100, 34, 2.8, 0.94, name="kitchen cupboards and washer")
    kitchen_front(r, "#c9c3a8", True)
    p["ktop"] = s.place(100, 24, 2.8, 0.66, name="worktop")
    worktop(p["ktop"])
    p["fridge"] = s.place(26, 66, 0.68, 1.84, name="fridge")
    fridge(p["fridge"])
    p["books"] = s.place(44, 70, 1.12, 1.84, name="bookcase")
    bookcase(p["books"])
    p["floor"] = s.place(70, 70, 2.4, 2.4, name="floor indoors")
    oh.planks(p["floor"], "#a5845d", 0.15)
    r = p["inner"] = s.place(72, 72, 2.0, 2.04, name="two white doors indoors")
    r.fill("#e9e4d6")
    for a in (0.10, 1.10):
        r.shade(r.box(a - 0.03, 0, a + 0.83, 2.04), SOOT, 0.5)
        r.fill("#f1ede2", r.box(a, 0, a + 0.80, 2.0))
        for q0, q1 in ((0.15, 0.85), (1.0, 1.85)):
            r.raised(a + 0.12, q0, a + 0.68, q1, 0.03, sunk=True)
        r.fill("#8a8f8f", r.box(a + 0.68, 0.93, a + 0.76, 0.98))
    r = p["toys"] = s.place(24, 24, 0.62, 0.62, name="play table")
    r.fill("#efe7d2")
    for i in range(12):
        r.fill(("#d8482f", "#3f6fb0", "#e0a92e", "#4f8c44")[i % 4], r.box(*(lambda x, y: (x, y, x + 0.09, y + 0.07))(r.rng.uniform(0.03, 0.5), r.rng.uniform(0.03, 0.5))))
    p.update(oh.swatches(s, dict(trim=st["trim"], concrete="#aaa496", dark="#1f1e1d", steel="#a4a9a8", timber="#7a5b3e", cream="#ece6d8", ceiling="#e6e0d2",
                                 matw=mix(st["west"]["door"], "#8a7a60", 0.4), mate=mix(st["east"]["door"], "#8a7a60", 0.4))))
    if st["west"].get("hoop") or st["east"].get("hoop"):
        p.update(oh.hoop_paint(s))
    for side, d in HOMES:
        if st[side].get("couch"):
            r = p["couch"] = s.place(40, 32, 1.4, 0.8, name="couch left outside")
            r.fill(st[side]["couch"])
            r.fill(mix(st[side]["couch"], "#d9c27a", 0.4), ((r.X / 0.2) % 1 < 0.3), 0.6)
            r.fill(mix(st[side]["couch"], "#5a2a1c", 0.5), ((r.Y / 0.2) % 1 < 0.25), 0.4)
            r.mottle(0.3, 0.3, 0.2)
            r.shade(r.box(0.68, 0, 0.72, 0.8) + r.box(0, 0.38, 1.4, 0.42), NIGHT, 0.5)
            r.fill("#e2d8bc", r.oval(0.35, 0.55, 0.07, 0.05))                    # the stuffing coming out
    s.save(png)
    return s, p


def outside(k, p, st, far, hits):
    tr, con = p["trim"].uv(), p["concrete"].uv()
    doors = [(d * 4.35, 1.32, 0.0, 2.28) for _, d in HOMES]
    backs = [(d * 4.35, 1.16, 0.0, 2.24) for _, d in HOMES]
    p["front"].holed(k, S, () if far else doors)
    p["back"].holed(k, -S, () if far else backs)
    for side, d in HOMES:
        w = p["end" + side]
        w.flat(k, d * E, -S, S, 0.0, EAVE)
        w.gable(k, d * E, EAVE, RIDGE)
    oh.gable_roof(k, p["roof"], p["trim"], "x", 0.0, -6.42, 6.42, 4.45, 5.294, 6.83, thick=0.10, far=far, board=0.13)
    for side, d in HOMES:
        x = d * 4.35
        # the porch
        k.up(x - 1.2, x + 1.2, S, 5.14, 0.02, p["porch"].uv())
        z = 5.06
        for q in (-1.08, 1.08):
            k.box(x + q - 0.055, x + q + 0.055, 0.02, 2.50, z - 0.055, z + 0.055, tr, "S" if far else "NSEW")
        k.quad([(x - 1.25, 2.61, 5.16), (x + 1.25, 2.61, 5.16), (x + 1.25, 2.94, S), (x - 1.25, 2.94, S)], p["porchroof"].uv())
        k.south(x - 1.25, x + 1.25, 2.46, 2.61, 5.16, tr)
        # the back step's hood
        k.quad([(x + 0.78, 2.42, -4.68), (x - 0.78, 2.42, -4.68), (x - 0.78, 2.58, -S), (x + 0.78, 2.58, -S)], p["porchroof"].uv(0, 0, 1.56, 0.5))
        h = st[side]
        if not far:
            k.quad([(x + 1.25, 2.46, 5.16), (x - 1.25, 2.46, 5.16), (x - 1.25, 2.87, S), (x + 1.25, 2.87, S)], tr)
            for q in (-1.25, 1.25):
                a = [(x + q, 2.46, 5.16), (x + q, 2.80, S), (x + q, 2.94, S), (x + q, 2.61, 5.16)]
                k.quad(a if q > 0 else [a[1], a[0], a[3], a[2]], tr)
            k.up(x - 0.43, x + 0.43, 4.31, 4.81, 0.03, p["matw" if d < 0 else "mate"].uv())
            k.up(x - 1.05, x + 1.05, -5.05, -S, 0.02, p["porch"].uv(0, 0, 2.1, 0.85))
            k.quad([(x - 0.78, 2.36, -4.68), (x + 0.78, 2.36, -4.68), (x + 0.78, 2.52, -S), (x - 0.78, 2.52, -S)], tr)
            k.north(x - 0.78, x + 0.78, 2.34, 2.42, -4.68, tr)
            for q in (-0.70, 0.70):                                                # its brackets
                a = [(x + q, 2.05, -S), (x + q, 2.13, -S), (x + q, 2.42, -4.6), (x + q, 2.34, -4.6)]
                k.quad(a, tr)
                k.quad(a[::-1], tr)
        if h.get("couch"):
            oh.couch(k, p["couch"], "south", d * 2.22, S, 0.0, hits=hits)
        elif h.get("bench") and d < 0 or (d < 0):
            k.box(-2.94, -2.02, 0.0, 0.46, S + 0.08, S + 0.44, p["wood"].uv(), "SU" if far else "SEWU")
        if d > 0:
            for x0 in (1.22, 2.38):                                              # the two planters, everybody's or nobody's
                k.box(x0 - 0.44, x0 + 0.44, 0.0, 0.36, S + 0.08, S + 0.42, p["wood"].uv(), "SU" if far else "SEWU")
                if h.get("planters"):
                    k.box(x0 - 0.38, x0 + 0.38, 0.36, 0.56, S + 0.13, S + 0.37, p["green"].uv(), "SU" if far else "SEWU")
        if h.get("hoop"):
            if not far:
                oh.hoop(k, p, "south", d * 1.95, 2.56, S)
            else:
                k.south(d * 1.95 - 0.55, d * 1.95 + 0.55, 2.44, 3.19, S + 0.28, p["board"].uv())
    if far:
        return
    for way, a, b, at in (("south", -E, E, S), ("north", -E, E, -S), ("east", -S, S, E), ("west", -S, S, -E)):
        getattr(k, way)(a, b, -0.5, 0.0, at, p["skirt"].uv())
    for (x, w, _, h), z, d, way in [(q, S, 1, "south") for q in doors] + [(q, -S, -1, "north") for q in backs]:
        oh.jambs(k, tr, way, x - w / 2, x + w / 2, 0.02, h, z, 0.20)
    # out the back: the bins, the storage chest, the screen between the two
    for x in (-5.76, -5.26):
        k.box(x - 0.21, x + 0.21, 0, 0.95, -4.82, -4.34, p["bin"].uv(), "NEWU", uvs={"U": p["bin"].uv(0, 0.86, 0.42, 0.95)})
    k.box(5.11, 5.97, 0, 0.72, -4.82, -4.34, p["wood"].uv(), "NEWU")
    k.box(-0.05, 0.05, 0, 1.66, -5.03, -S, p["wood"].uv(), "NEWU")
    for d in (-1, 1):
        k.box(d * 0.65 - 0.07, d * 0.65 + 0.07, 6.3, 6.95, -1.62, -1.48, p["dark"].uv(), "NSEW")


def inside(k, p, st):
    k.start_inside()
    y0, z1 = 0.02, S - 0.20
    for side, d in HOMES:
        room, kit, day = p["room" + side], p["kitchen" + side], p["day" + side].uv()
        a, b = sorted((d * 0.12, d * 6.0))
        outer, inner = ("east", "west") if d < 0 else ("west", "east")           # which way the outer and the party wall face
        door, back = (d * 4.35, 1.32, 0, 2.28), (d * 4.35, 1.16, 0, 2.24)
        oh.papers(k, room, "north", a, b, z1, y0, CEIL, [door])
        oh.papers(k, kit, "south", a, b, -z1, y0, CEIL, [back])
        oh.papers(k, room, outer, 0.0, z1, d * 6.0, y0, CEIL)
        oh.papers(k, kit, outer, -z1, 0.0, d * 6.0, y0, CEIL)
        oh.papers(k, room, inner, 1.65, z1, d * 0.12, y0, CEIL)
        oh.papers(k, kit, inner, -z1, -0.35, d * 0.12, y0, CEIL)
        # the stairs and the WC, boxed in, two doors on it
        c0, c1 = sorted((d * 0.12, d * 1.12))
        getattr(k, inner)(-0.35, 1.65, y0, CEIL, d * 1.12, p["cream"].uv())
        k.plate(inner, -0.35, 1.65, y0, 2.06, d * 1.12, p["inner"].uv(), proud=0.01)
        k.south(c0, c1, y0, CEIL, 1.65, p["cream"].uv())
        k.north(c0, c1, y0, CEIL, -0.35, p["cream"].uv())
        oh.floor(k, p["floor"], a, b, -z1, z1, y0)
        oh.floor(k, p["ceiling"], a, b, -z1, z1, CEIL, big=6.0, down=True)
        for way, c, w, at, s0, s1 in (("north", d * 1.8, 1.9, z1, 0.96, 2.24), ("south", d * 1.95, 1.6, -z1, 1.04, 2.18), (outer, 1.85, 0.86, d * 6.0, 1.12, 2.18),
                                      (outer, -1.65, 1.2, d * 6.0, 0.98, 2.18)):
            k.plate(way, c - w / 2 - 0.08, c + w / 2 + 0.08, s0 - 0.08, s1 + 0.08, at, day)
        x = d * 5.965
        for z0, z2, free in ((3.0, 3.96, 3.0), (-3.95, -3.05, -3.05)):
            oh.leaf(k, p["door" + side], "z", x, z0, z2, y0, 2.18, 0.025, free)
    sw, se, tm, dk, cr = p["sofawest"].uv(), p["sofaeast"].uv(), p["wood"].uv(), p["dark"].uv(), p["cream"].uv()
    B = k.box
    # the west home
    B(-6.0, -5.74, 0, 0.44, 2.26, 2.98, tm, "ENSU")
    B(-2.38, -0.22, 0, 0.42, 3.17, 3.91, sw, "NWU")
    B(-2.38, -0.22, 0.42, 0.78, 3.77, 3.91, sw, "NWU")
    B(-0.92, -0.20, 0, 0.42, 2.07, 3.17, sw, "NWU")
    B(-0.34, -0.20, 0.42, 0.78, 2.07, 3.77, sw, "NWU")
    B(-2.18, -1.26, 0, 0.44, 2.24, 2.72, tm, "NSEWU")
    B(-1.06, -0.18, 0, 0.52, 1.66, 2.02, tm, "SWU")
    k.south(-1.08, -0.16, 0.55, 1.09, 1.70, dk)
    B(-3.47, -2.85, 0, 0.46, 3.27, 3.89, p["green"].uv(), "NSEWU", uvs={"U": p["toys"].uv()})
    B(-0.78, -0.12, 0, 0.94, -3.22, -0.43, p["kfront"].uv(), "WS", uvs={"S": tm})
    k.quad([(-0.78, 0.94, -3.22), (-0.78, 0.94, -0.43), (-0.12, 0.94, -0.43), (-0.12, 0.94, -3.22)], p["ktop"].uv())
    B(-0.48, -0.12, 1.56, 2.20, -3.18, -1.82, p["kfront"].uv(0, 0.1, 1.6, 0.68), "WSD", uvs={"D": cr, "S": cr})
    B(-0.70, -0.20, 1.65, 1.80, -1.56, -0.94, p["steel"].uv(), "NSWUD")
    B(-0.79, -0.13, 0, 1.84, -3.92, -3.24, p["fridge"].uv(), "WSU", uvs={"S": p["steel"].uv(), "U": p["steel"].uv()})
    B(-3.14, -1.82, 0.70, 0.76, -2.97, -2.13, tm, "NSEWUD")
    B(-2.60, -2.36, 0, 0.70, -2.75, -2.35, tm, "NSEW")
    for z in (-3.09, -2.01):
        B(-3.06, -1.90, 0, 0.46, z - 0.15, z + 0.15, sw, "NSEWU")
    # the east home
    B(5.41, 6.0, 0.70, 0.76, -0.29, 0.99, tm, "NSWUD")
    for z in (-0.24, 0.92):
        B(5.44, 5.96, 0, 0.70, z - 0.02, z + 0.02, tm, "NS")
    k.west(0.08, 0.62, 0.81, 1.15, 5.80, dk)
    B(5.25, 5.63, 0, 0.47, 0.14, 0.56, se, "NSWU")
    k.west(0.15, 0.55, 0.47, 0.88, 5.27, se)
    k.east(0.15, 0.55, 0.47, 0.88, 5.29, se)
    B(1.0, 2.84, 0, 0.42, 3.17, 3.91, se, "NEWU")
    B(1.0, 2.84, 0.42, 0.80, 3.77, 3.91, se, "NEWU")
    for x in (1.07, 2.77):
        B(x - 0.07, x + 0.07, 0.42, 0.59, 3.17, 3.77, se, "NEWU")
    B(0.14, 0.50, 0, 1.84, 2.14, 3.26, p["books"].uv(), "ENSU", uvs={"N": tm, "S": tm, "U": tm})
    B(1.48, 2.36, 0, 0.44, 2.25, 2.71, tm, "NSEWU")
    B(0.18, 1.06, 0, 0.52, 1.66, 2.02, tm, "SEU")
    k.south(0.21, 1.03, 0.54, 1.02, 1.80, dk)
    B(0.12, 0.78, 0, 0.94, -3.33, -0.47, p["kfront2"].uv(), "ES", uvs={"S": tm})
    k.quad([(0.78, 0.94, -0.47), (0.78, 0.94, -3.33), (0.12, 0.94, -3.33), (0.12, 0.94, -0.47)], p["ktop"].uv())
    B(0.12, 0.48, 1.56, 2.20, -3.21, -1.89, p["kfront2"].uv(0, 0.1, 1.6, 0.68), "ESD", uvs={"D": cr, "S": cr})
    B(0.74, 2.60, 0, 0.94, -3.99, -3.33, p["kfront2"].uv(1.0, 0, 2.8, 0.94), "SU", uvs={"U": tm})
    B(2.61, 3.27, 0, 1.84, -3.98, -3.30, p["fridge"].uv(), "SEWU", uvs={"E": p["steel"].uv(), "W": p["steel"].uv(), "U": p["steel"].uv()})
    B(0.71, 2.29, 0, 0.94, -1.55, -0.95, p["kfront"].uv(0, 0, 1.6, 0.94), "NSEU", uvs={"U": tm, "N": tm, "E": tm})
    for x in (1.14, 1.86):
        B(x - 0.15, x + 0.15, 0.60, 0.66, -1.85, -1.56, p["cream"].uv(), "NEWU")
        B(x - 0.03, x + 0.03, 0, 0.60, -1.74, -1.68, dk, "NEW")


def indoors(q):
    x, y, z = q
    if 0.0 < y < CEIL + 0.02 and abs(x) < 6.02 and abs(z) < 4.02:
        return 1.08 + 0.12 * min(1.0, abs(z) / 4)
    return None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    if not far:
        inside(k, p, st)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "mill_glebe_duplex", STYLES, paint, model, "The painted Glebe duplex, two homes under one roof.")
