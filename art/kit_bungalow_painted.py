"""The painted bungalow: today's `kit_bungalow` (8.8 x 11.2 m, a deep porch on brick piers, one wide dormer, ridge 6.9 m)
drawn the painted way.

    kit_bungalow_painted      a gardener: something growing in every window, ivy up the chimney, roses at both ends of the house
    kit_bungalow_painted_b    someone who mends things: two dishes, a window full of boxes, a couch out front, a board on the lawn
    kit_bungalow_painted_c    a nurse on nights: foil over the bedroom glass, blinds down at noon, one lamp left on

Same doors, floors and solid shape as today's model, which is not changed (the furniture is solid too). Each wall is one
picture, windows and all (art/lib/oc_house.py). Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_bungalow_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_small_home as hm
import oc_house as oh
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

E, S, WALL, FLOOR, EAVE, RIDGE, CEIL = 4.40, 5.60, 3.10, 0.68, 3.35, 6.75, 3.19    # S: the porch's edge; WALL: the front wall behind it
SILL, HEAD, DOOR, BACK = 1.45, 2.85, (1.70, 1.12, 0.65, 2.85), (1.90, 1.05, 0.65, 2.80)
KNEE, GAP = 1.58, (1.70, 1.96, 0.65, 1.58)
PIERS = (-4.14, -1.70, 0.72, 2.68, 4.14)
EASTS, WESTS = ((-3.40, 1.12), (-0.80, 1.25), (1.45, 1.12)), ((-3.40, 1.12), (1.45, 1.12))

STYLES = {
    "": dict(seed=3401, wall="#8f9a6e", gable="#6f7a52", trim="#efe6cf", door="#a8582f", roof="#574c42", brick="#94503d", brick_foot=True, mend=1, worn=0.25, number="40",
             cloth="#f3ead6", front=("none", ("plant", "cat", "plant")), side=("lace", "plant"), side2=("blind:0.25", "plant"), back=("none", ("plant",)), back2=("lace", "plant"),
             dorm=("none", ("plant", "bottles", "plant")), attic=("blind:0.2", "plant"), ivy=True, planters=True, chair=True, sofa="#a5682f",
             paper=("#d8d0a4", None, "#6b5238", (("landscape", 0.8, 1.85), ("shelf", 2.1, 1.9))), kitchen="#e3e0bc", flowers=("#d9566a", "#e8c53a", "#c9a0d9", "#f3ead6")),
    "_b": dict(seed=3407, wall="#b98a5a", gable="#8a5f3c", trim="#e2d8c0", door="#3f6f86", roof="#48484a", brick="#84493a", brick_foot=True, mend=3, worn=0.6, peel=0.3, number="42",
               cloth="#c9b98a", front=("none", ("boxes", "tv", "boxes")), side=("card", "boxes"), side2=("sheet:stripes", ("cooler",)), back=("none", ("bottles",)), back2=("roller:0.6", "boxes"),
               dorm=("roller:0.5", ("boxes", "lamp", ())), attic=("ply", ()), dishes=True, sign=True, couch="#5f6f5a", bike="#8f9494", sofa="#5a5f6a",
               paper=("#c9bb93", None, None, (("shelf", 0.85, 2.05), ("shelf", 2.15, 1.75), ("clock", 0.8, 1.6))), kitchen="#cfd0b4", washer=True, cupboards="#b9ad8a"),
    "_c": dict(seed=3413, wall="#6f8296", gable="#c9c4b4", trim="#eeebe0", door="#c9a23f", roof="#43464c", brick="#7f4c42", brick_foot=True, mend=0, worn=0.15, number="44",
               cloth="#dfe3e0", front=("blind:0.85", ("lamp",)), side=("foil", ()), side2=("blind:0.9", ()), back=("blind:0.6", "plant"), back2=("foil", ()),
               dorm=("blind:0.8", ()), attic=("blind:0.9", ()), planters=True, chair=True, sofa="#7a8a94",
               paper=("#c3cfd2", None, "#e4e0d4", (("mirror", 0.8, 1.75), ("family", 2.1, 1.85))), kitchen="#e6e6da", flowers=("#f3ead6", "#8fa9d4", "#f3ead6", "#c9d4f0")),
}


def limestone(r, box):
    r.fill("#cdc3ac", box)
    r.shade(box * r.noise(0.3, 0.3), STAIN, 0.3)


def paint(st, png):
    s = Sheet(1024, 576, ss=4, seed=st["seed"])
    p = {}
    f = p["front"] = Wall(s, "south", -E, E, 0.65, EAVE, 312, "front")
    hm.wall(f, st, EAVE, 0, green=0.0)
    f.window(-1.55, SILL, HEAD, 2.55, st, *st["front"], lights=3, glow=0.2, name="front window")
    f.doorway(*DOOR, st, "doorway", hall=mix(st["paper"][0], "#3a2a1c", 0.55))
    hm.porch_shade(f, -E, E, EAVE, 0.7)
    oh.lantern(f, 0.72, 2.45)
    oh.number(f, st["number"], 0.72, 1.92)
    b = p["back"] = Wall(s, "north", -E, E, 0.0, EAVE, 290, "back")
    hm.wall(b, st, EAVE, 0.65, green=0.5)
    b.window(-2.10, SILL, HEAD, 1.30, st, *st["back2"], lights=2, name="back bedroom window")
    b.window(-0.10, SILL + 0.15, HEAD, 1.05, st, *st["back"], name="kitchen window")
    b.doorway(*BACK, st, "back doorway", hall=mix(st["kitchen"], "#3a2a1c", 0.55))
    oh.lantern(b, 1.02, 2.4)
    oh.meter(b, 3.6, 1.5)
    b.pipe(-4.1, 0.1, EAVE - 0.1)
    b.drips(((-3.2, 3.2, 1.0), (2.9, 3.2, 0.8)))
    for side, wins in (("west", WESTS), ("east", EASTS)):
        w = p[side] = Wall(s, side, -S, S, 0.0, RIDGE, 346, side + " side")
        hm.wall(w, st, EAVE, 0.65, RIDGE, green=0.35 if side == "west" else 0.15)
        for n, (z, wide) in enumerate(wins):
            w.window(z, SILL, HEAD, wide, st, *st["side2" if z == 1.45 and side == "east" else "side"], lights=2, name="window at %.1f" % z)
        w.window(0.0, EAVE + 0.93, EAVE + 1.97, 1.40, st, *st["attic"], lights=2, name="attic window")
        for z in (-3.2, 0.2) if side == "east" else (-3.2,):
            hm.cellar(w, z, 0.2, 0.5, 0.86)
        r = w.r
        r.fill(st["trim"], w.box(WALL - 0.14, WALL, 0.72, EAVE))
        k = w.cut(WALL, S, 0.0, 1.50, "porch side")                              # the low wall at the end of the porch
        oh.op.brick(k, st["brick"], lively=0.35)
        k.shade((1 - ramp(k.Y, 0.0, 0.7)) * k.noise(0.4, 0.3), SOOT, 0.5)
        limestone(r, w.box(WALL, S, 1.50, KNEE))
        r.shade(w.box(WALL, S, 1.42, 1.50), SOOT, 0.55)
        if side == "west":
            r.shade(w.box(0.0, 0.25, 0.0, 6.0), SOOT, 0.45)                         # beside the chimney
        w.drips(((-4.6, 3.2, 1.2), (-2.0, 3.2, 0.8), (2.5, 3.2, 1.0)))
    if st.get("ivy"):
        oh.ivy(p["west"], -0.2, 1.1, 0.0, 3.3)
        hm.roses(p["west"], 2.2, 3.0, 0.0, 3.0, "#d9566a")
        hm.roses(p["east"], 0.05, 0.75, 0.0, 2.9, "#c9a0d9")
        hm.ladder(p["east"], -5.2, -3.9, 0.85)
    if st.get("dishes"):
        hm.dish(p["east"], 1.8, 4.05, 0.42)
        hm.dish(p["east"], -1.9, 4.2, 0.30)
        hm.cable(p["east"], ((1.8, 3.8), (0.35, 3.45), (0.35, 0.9), (-2.4, 0.8)))
        hm.bicycle(p["east"], -4.6, 0.02, st["bike"])
        hm.bicycle(p["west"], 2.2, 0.02, "#a8473a")
        hm.ladder(p["west"], -5.2, -2.6, 0.85, colour="#a9aeae")
    if st["seed"] == 3413:
        hm.woodpile(p["west"], 0.35, 2.4, 0.0, 0.62)
        p["east"].pipe(-5.3, 0.1, EAVE - 0.1)
    q = p["porch"] = Wall(s, "south", -E, E, 0.0, KNEE, 312, "porch front")
    r = q.r
    oh.op.brick(r, st["brick"], lively=0.35)
    limestone(r, q.box(-E, E, 1.50, KNEE))
    limestone(r, q.box(-E, E, 0.61, 0.69))
    r.shade(q.box(-E, E, 1.42, 1.50) + q.box(-E, E, 0.53, 0.61), SOOT, 0.5)
    r.shade((1 - ramp(r.Y, 0.0, 0.7)) * r.noise(0.4, 0.3), SOOT, 0.55)
    if st.get("ivy"):
        oh.ivy(q, -4.4, -2.6, 0.0, 1.5)
        oh.ivy(q, 3.2, 4.4, 0.0, 1.2)
    d = p["dormer"] = Wall(s, "south", -2.0, 2.0, 4.88, 5.75, 136, "dormer")
    d.boards(st["wall"], 0.15, st["worn"])
    d.corners(st["trim"], 0.10)
    d.window(0.0, 5.09, 5.55, 3.10, st, *st["dorm"], lights=3, glow=0.1, name="dormer window")
    d.r.shade(d.box(-2, 2, 5.55, 5.75, 0.05), SOOT, 0.4)
    c = p["cheek"] = s.place(64, 24, 2.25, 0.85, name="dormer side")
    oh.op.siding(c, st["wall"], 0.15, st["worn"])
    r = p["roof"] = s.place(262, 188, 10.04, 7.21, name="roof")
    oh.roofing(r, st["roof"], mend=st["mend"], moss=0.0 if st["seed"] == 3413 else 0.25)
    p["droof"] = s.place(120, 88, 4.80, 3.42, name="dormer roof")
    oh.roofing(p["droof"], st["roof"])
    r = p["flue"] = s.place(46, 232, 1.45, 7.60, name="chimney from the ground")
    oh.op.brick(r, st["brick"], lively=0.35)
    r.shade(ramp(r.Y, 6.4, 7.6), SOOT, 0.6)
    r.shade((1 - ramp(r.Y, 0.0, 0.8)) * r.noise(0.4, 0.3), SOOT, 0.6)
    r.light(r.box(0, 3.86, 1.45, 3.96), "#e8d9b8", 0.4)
    if st.get("ivy"):
        fake = Wall.__new__(Wall)
        fake.way, fake.a0, fake.a1, fake.y0, fake.y1, fake.r = "south", 0.0, 1.45, 0.0, 7.60, r
        oh.ivy(fake, -0.4, 1.7, 0.0, 5.8)
    r = p["pier"] = s.place(20, 62, 0.52, 1.70, name="porch pier")
    oh.op.brick(r, st["brick"], lively=0.35)
    r.shade((1 - ramp(r.Y, 0.0, 0.7)) * r.noise(0.4, 0.3), SOOT, 0.5)
    r = p["column"] = s.place(14, 46, 0.36, 1.34, name="porch column")
    r.fill(st["trim"])
    r.raised(0.06, 0.08, 0.30, 1.24, 0.03, sunk=True)
    r.shade(r.noise(0.3, 0.8), STAIN, 0.25)
    r = p["hearth"] = s.place(52, 84, 1.50, 2.50, name="fireplace")
    oh.op.brick(r, st["brick"], lively=0.35)
    r.fill("#cdc3ac", r.box(0.22, 0.0, 1.28, 0.98))
    r.fill(NIGHT, r.box(0.32, 0.0, 1.18, 0.86))
    r.shade(r.oval(0.75, 1.0, 0.45, 0.35, 0.8), NIGHT, 0.6)
    r.fill("#5a3a22", r.box(0.45, 0.05, 1.05, 0.14))
    r.fill("#e8893a", r.poly([(0.55, 0.14), (0.95, 0.14), (0.86, 0.34), (0.78, 0.26), (0.72, 0.48), (0.64, 0.28)]), 0.9)
    r.fill("#f7d070", r.poly([(0.66, 0.14), (0.84, 0.14), (0.75, 0.30)]))
    oh.put_up(r, "mirror" if st.get("ivy") else "clock", 0.75, 1.85)
    hm.rooms(s, st, p)
    hm.outdoors(s, st, p, deck=(8.8, 2.5), rail=0, lat=None, steps=1.92, stoop=True)
    if st.get("sign"):
        r = p["sign"] = s.place(66, 40, 1.10, 0.66, name="the board on the lawn")
        r.fill("#3a3a3c")
        r.fill("#e8c860", r.box(0.04, 0.04, 1.06, 0.62))
        r.mottle(0.4, 0.3, 0.08)
        r.letters("REPAIRS", 0.55, 0.37, 0.15, "#26282a", thick=0.2, thin=0.14, serif=False)
        r.letters("ANYTHING", 0.55, 0.13, 0.11, "#a03a30", thick=0.2, thin=0.15, serif=False)
        r.drip(0.8, 0.6, 0.4, 0.06, STAIN, 0.4)
    s.save(png)
    return s, p


def outside(k, p, st, far, hits):
    tr, con = p["trim"].uv(), p["concrete"].uv()
    p["front"].holed(k, WALL, () if far else [DOOR])
    p["back"].holed(k, -S, () if far else [BACK])
    for side, x in (("west", -E), ("east", E)):
        p[side].flat(k, x, -S, WALL, 0.0, EAVE)
        p[side].flat(k, x, WALL, S, 0.0, KNEE)
        p[side].gable(k, x, EAVE, RIDGE)
    oh.gable_roof(k, p["roof"], p["trim"], "x", 0.0, -5.02, 5.02, 6.15, 3.176, 6.91, thick=0.16, under=p["soffit"], board=0.24)
    # the dormer
    p["dormer"].flat(k, WALL + 0.05, -2.0, 2.0, 4.88, 5.75)
    z = WALL + 0.05
    k.quad([(2.0, 4.88, z), (2.0, 6.10, 0.9), (2.0, 6.32, 0.9), (2.0, 5.75, z)], p["cheek"].uv())
    k.quad([(-2.0, 6.10, 0.9), (-2.0, 4.88, z), (-2.0, 5.75, z), (-2.0, 6.32, 0.9)], p["cheek"].uv())
    k.quad([(-2.4, 5.87, 3.60), (2.4, 5.87, 3.60), (2.4, 6.54, 0.25), (-2.4, 6.54, 0.25)], p["droof"].uv())
    k.south(-2.4, 2.4, 5.71, 5.87, 3.60, tr)
    for x in (-2.4, 2.4):
        a = [(x, 5.71, 3.60), (x, 6.38, 0.25), (x, 6.54, 0.25), (x, 5.87, 3.60)]
        k.quad(a if x > 0 else [a[1], a[0], a[3], a[2]], tr)
    if not far:
        k.quad([(2.4, 5.71, 3.60), (-2.4, 5.71, 3.60), (-2.4, 6.38, 0.25), (2.4, 6.38, 0.25)], p["soffit"].uv())
    # the chimney: broad to the eaves, then drawn in
    fl = p["flue"]
    z0, z1, a, b, x0, x1 = -1.475, -0.025, -1.23, -0.27, -5.02, -4.93
    k.west(z0, z1, 0.0, 3.90, x0, fl.uv(0, 0, 1.45, 3.90))
    k.quad([(x0, 3.90, z0), (x0, 3.90, z1), (x1, 4.90, b), (x1, 4.90, a)], fl.uv(0, 3.90, 1.45, 4.90))
    k.west(a, b, 4.90, 7.56, x1, fl.uv(0.25, 4.90, 1.21, 7.56))
    k.south(x0, -4.36, 0.0, 3.90, z1, fl.uv(0, 0, 0.66, 3.90))
    k.north(x0, -4.36, 0.0, 3.90, z0, fl.uv(0, 0, 0.66, 3.90))
    k.quad([(x0, 3.90, z1), (-4.36, 3.90, z1), (-4.36, 4.90, b), (x1, 4.90, b)], fl.uv(0, 3.90, 0.66, 4.90))
    k.quad([(-4.36, 3.90, z0), (x0, 3.90, z0), (x1, 4.90, a), (-4.36, 4.90, a)], fl.uv(0, 3.90, 0.66, 4.90))
    k.south(x1, -4.36, 4.90, 7.56, b, fl.uv(0, 4.90, 0.58, 7.56))
    k.north(x1, -4.36, 4.90, 7.56, a, fl.uv(0, 4.90, 0.58, 7.56))
    k.east(a, b, 5.8, 7.56, -4.36, fl.uv(0.25, 5.8, 1.21, 7.56))
    k.box(-4.98, -4.30, 7.56, 7.68, a - 0.05, b + 0.05, con, "U" if far else "NSEWUD", uvs={"U": p["dark"].uv()})
    # the porch: low brick walls, piers, tapered columns, the beam
    q = p["porch"]
    q.holed(k, S, () if far else [GAP])
    if far:
        k.south(0.98, 2.42, 0.69, 1.60, S + 0.01, p["dark"].uv())
    hm.deck(k, p["deck"], -E, E, WALL, S, FLOOR)
    cap = p["concrete"].uv()
    for x in PIERS:
        z = S - 0.22
        k.box(x - 0.26, x + 0.26, 0.0 if far else 0.60, 1.70, z - 0.26, z + 0.26, p["pier"].uv(0, 0.0 if far else 0.6, 0.52, 1.70), "S" if far else "NSEW")
        if not far:
            k.box(x - 0.30, x + 0.30, 1.70, 1.78, z - 0.30, z + 0.30, cap, "NSEWU")
        c, y0, y1, g, h = p["column"].uv(), 1.70 if far else 1.78, 3.12, 0.18, 0.12
        for n, (dx, dz) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
            if far and n:
                break
            u, v = (dz, -dx)                                                      # to the right, as seen from outside
            k.quad([(x + dx * g - u * g, y0, z + dz * g - v * g), (x + dx * g + u * g, y0, z + dz * g + v * g),
                    (x + dx * h + u * h, y1, z + dz * h + v * h), (x + dx * h - u * h, y1, z + dz * h - v * h)], c)
    k.south(-4.45, 4.45, 3.12, 3.42, S - 0.04, tr)
    if st.get("couch"):
        hm.seat(k, p["couch"], "south", -3.35, WALL, FLOOR, 1.7, far, hits=hits)
    elif st.get("chair"):
        hm.seat(k, p["sofa"], "south", -3.60, WALL, FLOOR, 0.82, far, 0.76, hits)
    if st.get("planters"):
        for a0 in (-3.0, -0.5):
            hm.planter(k, p, "south", a0, S, 0.0, far, wide=1.5, hits=hits)
    if st.get("sign"):
        k.south(-1.55, -0.45, 0.35, 1.01, 6.86, p["sign"].uv())
        k.north(-1.55, -0.45, 0.35, 1.01, 6.82, p["sign"].uv())
        for a0 in () if far else (-1.45, -0.55):
            k.box(a0 - 0.04, a0 + 0.04, -0.2, 1.08, 6.80, 6.88, tr, "NSEWU")
        hits.append(((-1.0, 0.54, 6.84), (1.10, 1.08, 0.08)))
    if far:
        return
    # the inside of the low walls, and their stone tops
    for a0, b0 in ((-4.06, 0.46), (2.94, 4.06)):
        k.north(a0, b0, FLOOR, 1.50, S - 0.34, q.uv(a0, b0, 0.70, 1.50))
    k.up(-E, 0.46, S - 0.36, S, KNEE, cap)
    k.up(2.94, E, S - 0.36, S, KNEE, cap)
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * 4.06, sgn * E))
        (k.west if sgn > 0 else k.east)(WALL, S - 0.34, FLOOR, 1.50, sgn * 4.06, q.uv(-4.0, -1.84, 0.70, 1.50))
        k.up(lo, hi, WALL, S - 0.36, KNEE, cap)
    k.down(-E, E, WALL, S, EAVE - 0.01, p["soffit"].uv())
    k.north(-E, E, 3.12, EAVE, S - 0.36, tr)
    k.down(-E, E, S - 0.36, S - 0.04, 3.12, tr)
    # brackets under the gable's eaves
    for x, d in ((-E, -1), (E, 1)):
        for bz, by in ((-3.4, 4.62), (0.0, 6.40), (3.4, 4.62)):
            for n in (-1, 1):                                                     # its two sides, then what you see from below
                z = bz + n * 0.06
                a = [(x, by - 0.50, z), (x + d * 0.56, by - 0.02, z), (x + d * 0.56, by + 0.10, z), (x, by - 0.38, z)]
                k.quad(a if n * d > 0 else [a[1], a[0], a[3], a[2]], tr)
            z = bz + d * 0.06
            k.quad([(x, by - 0.50, z), (x, by - 0.50, bz * 2 - z), (x + d * 0.56, by - 0.02, bz * 2 - z), (x + d * 0.56, by - 0.02, z)], tr)
    # steps between brick cheeks
    oh.steps(k, p["tread"], "south", 1.70, 1.92, S, 0.65, 4, 0.34, con)
    for x in (0.58, 2.82):
        k.box(x - 0.17, x + 0.17, 0.0, 0.72, S, S + 1.39, p["pier"].uv(0, 0, 0.34, 0.72), "SEW")
        k.box(x - 0.20, x + 0.20, 0.72, 0.79, S, S + 1.42, cap, "SEWU")
    # the back step
    k.up(1.08, 2.72, -6.87, -S, 0.65, p["deck"].uv(0, 0, 1.64, 1.27))
    k.north(1.08, 2.72, 0.0, 0.65, -6.87, con)
    k.west(-6.87, -S, 0.0, 0.65, 1.08, con)
    k.east(-6.87, -S, 0.0, 0.65, 2.72, con)
    oh.steps(k, p["tread"], "north", 1.90, 1.45, -6.87, 0.65, 3, 0.30, con)
    hm.footing(k, p["skirt"].uv(), -E, E, -S, S)
    oh.jambs(k, tr, "south", 1.14, 2.26, 0.65, 2.85, WALL, 0.24, sill=p["wood"].uv())
    oh.jambs(k, tr, "north", 1.375, 2.425, 0.65, 2.80, -S, 0.24, sill=p["wood"].uv())


def inside(k, p, st, hits):
    k.start_inside()
    x, z0, z1 = E - 0.24, -S + 0.24, WALL - 0.24
    arch = (0.0, 2.60, 0.65, 2.95)
    hm.room(k, p["paper"], p, -x, x, -1.31, z1, FLOOR, CEIL, south=[DOOR], north=[arch])
    hm.room(k, p["tiles"], p, -x, x, z0, -1.49, FLOOR, CEIL, south=[arch], north=[BACK])
    oh.jambs(k, p["trim"].uv(), "south", -1.30, 1.30, FLOOR, 2.95, -1.31, 0.18, sill=p["floor"].uv(0, 0, 2.3, 0.2))
    hm.day(k, p, "north", z1, (-1.55, SILL, HEAD, 2.55))
    hm.day(k, p, "south", z0, (-2.10, SILL, HEAD, 1.30), (-0.10, SILL + 0.15, HEAD, 1.05))
    for way, at, wins in (("east", -x, WESTS), ("west", x, EASTS)):
        hm.day(k, p, way, at, *((z, SILL, HEAD, w) for z, w in wins))
    # the hearth, where today's model has it
    k.east(-1.30, 0.0, FLOOR, 3.15, -3.72, p["hearth"].uv(0, 0, 1.5, 2.47))
    k.south(-x, -3.72, FLOOR, 3.15, 0.0, p["pier"].uv())
    k.box(-3.72, -3.56, 1.67, 1.79, -1.30, 0.05, p["wood"].uv(), "SEUD")
    hm.hung(k, p["room"], "south", 2.70, -1.31, FLOOR, CEIL, 2.7)
    oh.couch(k, p["sofa"], "south", 2.70, -1.31, FLOOR, w=2.0, hits=hits)
    hm.books(k, p, "south", -2.40, -1.31, FLOOR)
    hm.counter(k, p, "east", -3.55, -x, FLOOR, hits, cold=0)
    hm.against(k, "west", -2.15, 0.68, 0.66, x, FLOOR, FLOOR + 1.84, p["fridge"].uv(), p["steel"].uv(), p["steel"].uv(), hits)
    hm.against(k, "north", -2.70, 1.7, 0.78, -1.49, FLOOR, FLOOR + 0.76, p["wood"].uv(), p["wood"].uv(), p["wood"].uv(), hits)


def indoors(q):
    x, y, z = q
    return 1.06 + 0.12 * min(1.0, abs(z) / 5) if 0.6 < y < CEIL + 0.02 and abs(x) < 4.17 and -5.37 < z < 2.87 else None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    if not far:
        inside(k, p, st, hits)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_bungalow", STYLES, paint, model, "The painted bungalow.")
