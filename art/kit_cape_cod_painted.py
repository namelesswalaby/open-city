"""The painted Cape Cod: today's `kit_cape_cod` (9.0 x 8.0 m, a steep roof with two dormers, a brick chimney up the west
end) drawn the painted way.

    kit_cape_cod_painted      a retired foreman: every blind level, a cup in the window, the flower boxes square to the wall
    kit_cape_cod_painted_b    a piano teacher: a board on the lawn, ivy up the chimney, one shutter gone since the storm
    kit_cape_cod_painted_c    five children: each dormer is somebody else's, a hoop on the side, bicycles where they fell

Same doors, floors and solid shape as today's model, which is not changed (the furniture is solid too). Each wall is one
picture, windows and all (art/lib/oc_house.py). Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_cape_cod_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_small_home as hm
import oc_house as oh
from oc_house import Wall
from oc_painter import SOOT, STAIN, Sheet, Skin, mix, ramp

E, S, FLOOR, EAVE, RIDGE, CEIL = 4.50, 4.00, 0.51, 3.25, 7.05, 3.05
SILL, HEAD, DOOR, BACK = 1.30, 2.66, (0.0, 1.08, 0.48, 2.63), (1.80, 1.00, 0.48, 2.58)
DORMERS, HALF, D0, D1 = (-2.25, 2.25), 0.74, 4.40, 5.44                          # their middles, half as wide, the foot and eaves of their fronts

STYLES = {
    "": dict(seed=3301, wall="#e9e6da", trim="#f7f4ea", door="#a03a30", shutter="#2b3336", roof="#474b50", brick="#94503d", mend=0, worn=0.08, number="205",
             cloth="#e9e2d0", front=("blind:0.5", ("trophies",)), side=("blind:0.5", ()), back=("blind:0.5", "plant"), back2=("blind:0.5", ()), dorm=(("blind:0.5", ()), ("blind:0.5", ())),
             attic=("blind:0.5", "trophies"), planters=True, wood=True, sofa="#6a5140", paper=("#d5cba8", None, "#8a6a48", (("antlers", 0.8, 1.95), ("clock", 1.6, 1.9), ("family", 2.4, 1.75))),
             kitchen="#e2dfc8", flowers=("#c0472c", "#f3ead6", "#c0472c", "#c0472c")),
    "_b": dict(seed=3307, wall="#e0c274", trim="#f3ecd9", door="#3f6b5a", shutter="#3f6b5a", roof="#5a4f46", brick="#8a4a3a", mend=1, worn=0.3, number="211", sign=True,
               cloth="#f8f0dc", front=("lace", ("lamp",)), side=("lace", "plant"), back=("lace", "plant"), back2=("lace", ()), dorm=(("lace", "candle"), ("lace", ())), attic=("lace", ()),
               ivy=True, planters=True, sofa="#4f6a5c", gone=True, paper=("#cfd6c0", "#bfc8ac", None, (("landscape", 0.8, 1.7), ("shelf", 2.1, 1.75))), kitchen="#ecdcb0", piano=True),
    "_c": dict(seed=3313, wall="#8aa08a", trim="#ebe5d6", door="#d9a02f", shutter="#a8473a", roof="#4a4442", brick="#96543f", mend=2, worn=0.4, peel=0.2, number="217",
               cloth="#e6d6b0", front=("drape", ("drawings",)), side=("sheet:ducks", ()), back=("none", ("bottles", "cooler")), back2=("blind:0.2", "plant"),
               dorm=(("sheet:stars", "stars"), ("sheet:camo", "trophies")), attic=("sheet:flowers", ()), hoop=True, bikes=True, washer=True, sofa="#a8583c",
               paper=("#d8c39a", None, "#8aa08a", (("drawings", 0.7, 1.5), ("family", 1.6, 1.8), ("drawings", 2.5, 1.6))), kitchen="#dfe0c0"),
}


def paint(st, png):
    s = Sheet(1024, 512, ss=4, seed=st["seed"])
    p = {}
    sh = st["shutter"]
    f = p["front"] = Wall(s, "south", -E, E, 0.0, EAVE, 324, "front")
    hm.wall(f, st, EAVE, 0.48, board=0.17, green=0.0)
    for i, a in enumerate((-2.65, 2.65)):
        hang, life = st["front"]
        f.window(a, SILL, HEAD, 1.08, st, hang, life if i == 0 else ("plant",) if st.get("bikes") else (), glow=0.15 if i == 0 else 0.05, name="front window " + ("left" if a < 0 else "right"), cross=True)
        hm.shutters(f, a, SILL, HEAD, 1.08, sh, sides=(-1,) if st.get("gone") and a > 0 else (-1, 1))
    r = f.r
    for x in (-0.80, 0.80):                                                        # the pilasters each side of the door, and what they carry
        r.shade(f.box(x - 0.13, x + 0.17, 0.48, 2.7), SOOT, 0.4)
        r.fill(st["trim"], f.box(x - 0.13, x + 0.13, 0.48, 2.72))
        for q in (-0.05, 0.02):
            r.shade(f.box(x + q, x + q + 0.03, 0.75, 2.5), STAIN, 0.6)
    f.doorway(*DOOR, st, "doorway", hall=mix(st["paper"][0], "#3a2a1c", 0.55))
    f.band(2.76, 2.98, st["trim"], -0.96, 0.96)
    oh.lantern(f, 1.16, 2.33)
    oh.number(f, st["number"], 1.24, 1.72)
    f.drips(((-3.9, 3.1, 0.9), (3.7, 3.1, 0.7), (-2.3, 1.12, 0.4)))
    if st.get("bikes"):
        hm.bicycle(f, -3.55, 0.02, "#4f8fb0", 0.72)
    b = p["back"] = Wall(s, "north", -E, E, 0.0, EAVE, 300, "back")
    hm.wall(b, st, EAVE, 0.48, board=0.17, green=0.5)
    b.window(-2.20, SILL, HEAD, 1.08, st, *st["back2"], name="back window", cross=True)
    b.window(-0.20, 1.44, 2.58, 1.08, st, *st["back"], name="kitchen window")
    b.doorway(*BACK, st, "back doorway", hall=mix(st["kitchen"], "#3a2a1c", 0.55))
    oh.lantern(b, 0.92, 2.2)
    oh.meter(b, 3.9, 1.4)
    b.pipe(-4.2, 0.1, EAVE - 0.1)
    if st.get("wood"):
        hm.ladder(b, -3.9, -1.1, 0.62)
    for side in ("west", "east"):
        w = p[side] = Wall(s, side, -S, S, 0.0, RIDGE, 256, side + " side")
        hm.wall(w, st, EAVE, 0.48, RIDGE, board=0.17, green=0.3)
        for z in (-1.60, 1.60):
            w.window(z, 1.33, 2.60, 0.96, st, *st["side"], name=("kitchen" if z < 0 else "front") + " window", cross=True)
        if side == "east":
            w.window(0.0, 4.15, 5.25, 0.88, st, *st["attic"], glow=0.1, name="attic window")
        else:
            w.r.shade(w.box(0.6, 0.85, 0.0, RIDGE), SOOT, 0.45)                    # beside the chimney
            w.r.shade(w.box(-0.75, -0.6, 0.0, RIDGE), SOOT, 0.3)
        w.drips(((-2.9, 3.1, 0.8), (3.0, 3.1, 1.0)))
    if st.get("wood"):
        hm.woodpile(p["west"], 0.95, 2.75, 0.0, 1.0)
        hm.cable(p["east"], ((3.7, 3.3), (3.7, 0.9)))
    if st.get("ivy"):
        oh.ivy(p["west"], 0.3, 2.4, 0.0, 4.6)
        hm.roses(p["east"], 2.55, 3.6, 0.0, 2.9, "#d98a3f")
    if st.get("bikes"):
        hm.bicycle(p["east"], 2.75, 0.02, "#c0472c")
        hm.bicycle(p["east"], -2.9, 0.02, "#d9b04a", 0.62)
    r = p["roof"] = s.place(268, 160, 9.68, 6.0, name="roof")
    oh.roofing(r, st["roof"], mend=st["mend"], moss=0.0 if st.get("wood") else 0.25)
    for n, x in enumerate(DORMERS):
        d = p["dormer%d" % n] = Wall(s, "south", x - HALF, x + HALF, D0, 6.16, 58, "dormer " + ("left" if x < 0 else "right"))
        d.boards(st["wall"], 0.17, st["worn"])
        r = d.r
        r.shade(ramp(r.Y + oh.np.abs(r.X - HALF) * 0.95, 1.05, 1.70) * (r.Y > 0.9), SOOT, 0.5)
        d.corners(st["trim"], 0.08, 5.40)
        d.window(x, 4.52, 5.26, 0.90, st, *st["dorm"][n], glow=0.15, name="dormer window", cross=True)
    c = p["cheek"] = s.place(40, 40, 1.05, 1.05, name="dormer side")
    oh.op.siding(c, st["wall"], 0.17, st["worn"])
    c.shade(ramp(c.Y, 0.55, 1.05), SOOT, 0.5)
    p["droof"] = s.place(66, 36, 2.2, 1.28, name="dormer roof")
    oh.roofing(p["droof"], st["roof"], row=0.17)
    r = p["flue"] = s.place(40, 236, 1.24, 7.92, name="chimney from the ground")
    oh.op.brick(r, st["brick"], lively=0.35)
    r.shade(ramp(r.Y, 6.6, 7.9), SOOT, 0.6)
    r.shade((1 - ramp(r.Y, 0.0, 0.8)) * r.noise(0.4, 0.3), SOOT, 0.6)
    for y in (2.6, 4.7):
        r.fill("#c9b9a0", r.box(0, y, 1.24, y + 0.08), 0.5)
    if st.get("ivy"):
        fake = Wall.__new__(Wall)
        fake.way, fake.a0, fake.a1, fake.y0, fake.y1, fake.r = "south", 0.0, 1.24, 0.0, 7.92, r
        oh.ivy(fake, -0.5, 1.5, 0.0, 5.4)
    hm.rooms(s, st, p)
    hm.outdoors(s, st, p, deck=(1.70, 0.9), rail=0, lat=None, steps=1.54, stoop=True)
    if st.get("hoop"):
        p.update(oh.hoop_paint(s))
    if st.get("sign"):
        r = p["sign"] = s.place(66, 36, 1.10, 0.60, name="the board on the lawn")
        r.fill("#2f4a40")
        r.fill("#f3ead6", r.box(0.04, 0.04, 1.06, 0.56))
        r.mottle(0.5, 0.3, 0.05)
        r.letters("PIANO", 0.55, 0.30, 0.18, "#2f4a40", thick=0.2, thin=0.14, serif=False)
        r.letters("LESSONS", 0.55, 0.10, 0.12, "#a03a30", thick=0.2, thin=0.15, serif=False)
        r.drip(0.2, 0.5, 0.35, 0.06, STAIN, 0.4)
    if st.get("piano"):
        r = p["piano"] = s.place(52, 40, 1.45, 1.15, name="piano")
        r.fill("#4a2f20")
        r.mottle(0.5, 0.2, 0.08)
        r.raised(0.05, 0.05, 1.40, 0.50, 0.03, sunk=True)
        r.fill("#f3ead6", r.box(0.06, 0.60, 1.39, 0.69))
        for i in range(26):
            r.fill("#1b1614", r.box(0.09 + i * 0.05, 0.635, 0.112 + i * 0.05, 0.69), 0.0 if i % 7 in (2, 6) else 1.0)
        r.raised(0.05, 0.75, 1.40, 1.12, 0.03, sunk=True)
        r.fill("#f6f1e2", r.box(0.50, 0.76, 0.95, 1.02))
        for i in range(5):
            r.fill("#4a4440", r.box(0.54, 0.80 + i * 0.04, 0.91, 0.808 + i * 0.04))
    s.save(png)
    return s, p


def outside(k, p, st, far, hits):
    tr, con = p["trim"].uv(), p["concrete"].uv()
    p["front"].holed(k, S, () if far else [DOOR])
    p["back"].holed(k, -S, () if far else [BACK])
    for side, x in (("west", -E), ("east", E)):
        p[side].flat(k, x, -S, S, 0.0, EAVE)
        p[side].gable(k, x, EAVE, RIDGE)
    oh.gable_roof(k, p["roof"], p["trim"], "x", 0.0, -4.84, 4.84, 4.36, 3.11, 7.25, thick=0.20, under=p["soffit"], board=0.26)
    for n, x in enumerate(DORMERS):
        d = p["dormer%d" % n]
        d.flat(k, 2.85, x - HALF, x + HALF, D0, D1)
        d.gable(k, 2.85, D1, 6.16)
        k.east(1.80, 2.85, D0, D1, x + HALF, p["cheek"].uv())
        k.west(1.80, 2.85, D0, D1, x - HALF, p["cheek"].uv())
        oh.gable_roof(k, p["droof"], p["trim"], "z", x, 0.96, 3.14, 0.93, 5.42, 6.29, thick=0.12, under=p["soffit"], far=far, board=0.13, ends=(False, True))
    # the chimney, all the way up the west end
    q, narrow = p["flue"].uv(), p["flue"].uv(0, 0, 0.64, 7.92)
    k.west(-0.62, 0.62, 0.0, 7.92, -5.12, q)
    k.south(-5.12, -4.48, 0.0, 7.92, 0.62, narrow)
    k.north(-5.12, -4.48, 0.0, 7.92, -0.62, narrow)
    k.east(-0.62, 0.62, 6.0, 7.92, -4.48, p["flue"].uv(0, 6.0, 1.24, 7.92))
    k.box(-5.18, -4.42, 7.92, 8.05, -0.68, 0.68, con, "U" if far else "NSEWUD", uvs={"U": p["dark"].uv()})
    k.box(-0.96, 0.96, 2.76, 2.98, S, S + 0.16, tr, "SU" if far else "SEWUD")      # the hood over the front door
    if st.get("planters"):
        for a in (-2.65, 2.65):
            hm.planter(k, p, "south", a, S, 0.0, far, wide=1.3, hits=hits)
    if st.get("hoop"):
        if far:
            k.east(-0.55, 0.55, 2.98, 3.73, E + 0.28, p["board"].uv())
        else:
            oh.hoop(k, p, "east", 0.0, 3.10, E)
    if st.get("sign"):
        k.south(-2.55, -1.45, 0.35, 0.95, 5.86, p["sign"].uv())
        k.north(-2.55, -1.45, 0.35, 0.95, 5.82, p["sign"].uv())
        for a in () if far else (-2.45, -1.55):
            k.box(a - 0.04, a + 0.04, -0.2, 1.02, 5.80, 5.88, tr, "NSEWU")
        hits.append(((-2.0, 0.5, 5.84), (1.10, 1.0, 0.08)))
    # front stoop and steps, back stoop
    k.up(-0.85, 0.85, S, 4.90, 0.48, p["deck"].uv())
    k.south(-0.85, 0.85, 0.0, 0.48, 4.90, con)
    if far:
        return
    k.west(S, 4.90, 0.0, 0.48, -0.85, con)
    k.east(S, 4.90, 0.0, 0.48, 0.85, con)
    oh.steps(k, p["tread"], "south", 0.0, 1.54, 4.90, 0.48, 3, 0.33, con)
    k.up(1.10, 2.50, -4.76, -S, 0.48, p["deck"].uv(0, 0, 1.4, 0.76))
    k.north(1.10, 2.50, 0.0, 0.48, -4.76, con)
    k.west(-4.76, -S, 0.0, 0.48, 1.10, con)
    k.east(-4.76, -S, 0.0, 0.48, 2.50, con)
    oh.steps(k, p["tread"], "north", 1.80, 1.30, -4.76, 0.48, 2, 0.32, con)
    hm.footing(k, p["skirt"].uv(), -E, E, -S, S)
    oh.jambs(k, tr, "south", -0.54, 0.54, 0.48, 2.63, S, 0.24, sill=p["wood"].uv())
    oh.jambs(k, tr, "north", 1.30, 2.30, 0.48, 2.58, -S, 0.24, sill=p["wood"].uv())


def inside(k, p, st, hits):
    k.start_inside()
    x, z = E - 0.24, S - 0.24
    arch = (0.0, 1.60, 0.48, 2.73)
    hm.room(k, p["paper"], p, -x, x, -0.28, z, FLOOR, CEIL, south=[DOOR], north=[arch])
    hm.room(k, p["tiles"], p, -x, x, -z, -0.42, FLOOR, CEIL, south=[arch], north=[BACK])
    oh.jambs(k, p["trim"].uv(), "south", -0.80, 0.80, FLOOR, 2.73, -0.28, 0.14, sill=p["floor"].uv(0, 0, 1.6, 0.2))
    oh.leaf(k, p["door"], "z", -0.49, 2.84, 3.76, FLOOR, 2.60, 0.03, 2.84)
    oh.leaf(k, p["door"], "z", 1.34, -3.76, -2.88, FLOOR, 2.56, 0.03, -2.88)
    hm.day(k, p, "north", z, (-2.65, SILL, HEAD, 1.08), (2.65, SILL, HEAD, 1.08))
    hm.day(k, p, "south", -z, (-2.20, SILL, HEAD, 1.08), (-0.20, 1.44, 2.58, 1.08))
    for way, at in (("east", -x), ("west", x)):
        hm.day(k, p, way, at, (-1.60, 1.33, 2.60, 0.96), (1.60, 1.33, 2.60, 0.96))
    hm.hung(k, p["room"], "south", 2.52, -0.28, FLOOR, CEIL)
    oh.couch(k, p["sofa"], "south", 2.50, -0.28, FLOOR, w=2.0, hits=hits)
    if st.get("piano"):
        hm.against(k, "south", -2.50, 1.45, 0.58, -0.28, FLOOR, FLOOR + 1.15, p["piano"].uv(), p["wood"].uv(), p["wood"].uv(), hits)
    else:
        hm.books(k, p, "south", -2.50, -0.28, FLOOR)
    hm.counter(k, p, "east", -2.05, -x, FLOOR, hits, cold=0)
    hm.against(k, "south", 3.40, 0.68, 0.66, -z, FLOOR, FLOOR + 1.84, p["fridge"].uv(), p["steel"].uv(), p["steel"].uv(), hits)
    hm.against(k, "north", 2.60, 1.6, 0.75, -0.42, FLOOR, FLOOR + 0.76, p["wood"].uv(), p["wood"].uv(), p["wood"].uv(), hits)


def indoors(q):
    x, y, z = q
    return 1.06 + 0.12 * min(1.0, abs(z) / 4) if 0.45 < y < CEIL + 0.02 and abs(x) < 4.27 and abs(z) < 3.77 else None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    if not far:
        inside(k, p, st, hits)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_cape_cod", STYLES, paint, model, "The painted Cape Cod.")
