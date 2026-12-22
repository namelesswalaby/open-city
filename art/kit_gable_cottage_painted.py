"""The painted front-gable cottage: today's `kit_gable_cottage` (7.2 x 10.4 m, a gabled porch, ridge 7.1 m) drawn the painted way.

    kit_gable_cottage_painted      a retired glassblower: bottles in every window, glass floats strung over the porch, a cat
    kit_gable_cottage_painted_b    a young family: drawings taped to the glass, stars for a curtain, chalk on the porch, a bicycle
    kit_gable_cottage_painted_c    four students and one lease: a couch on the porch, bedsheets, a dish, a tarp on the roof

Same doors, floors and solid shape as today's model, which is not changed (the furniture is solid too). Each wall is one
picture, windows and all (art/lib/oc_house.py). Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_gable_cottage_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_home as hm
import oc_house as oh
from oc_house import Wall
from oc_painter import SOOT, Sheet, Skin, mix

E, S, FLOOR, EAVE, RIDGE, CEIL = 3.60, 5.20, 0.58, 3.85, 6.95, 3.41
SILL, HEAD, DOOR = 1.33, 2.77, (1.60, 1.08, 0.55, 2.73)
BACK = (-1.75, 1.02, 0.55, 2.67)
PORCH = (-0.30, 3.50, S, 7.10)                                                   # west, east, wall, front

# windows: (what hangs in it, what is on the sill)
STYLES = {
    "": dict(seed=3101, wall="#e3d5b2", gable="#a9b59a", trim="#f1ecdf", door="#2f5d50", roof="#4d5148", brick="#96543f", mend=1, worn=0.2, number="31",
             cloth="#efe4cc", front=("lace", ("bottles", "cat")), up=("none", "bottles"), side=("lace", "bottles"), side2=("blind:0.3", "plant"), back=("lace", "bottles"),
             floats=True, chair="#6d8a6a", planters=True, paper=("#d8c9a2", "#cdbb90", None, (("landscape", 0.8, 1.75), ("clock", 2.2, 1.95))), kitchen="#dfe0c4", sofa="#7a8a5c", deck="#7f8a80"),
    "_b": dict(seed=3107, wall="#7f9fa6", gable="#e6ddc6", trim="#f3efe4", door="#d9a02f", roof="#4a4a50", brick="#8d4938", mend=0, worn=0.15, number="8",
               cloth="#f0e6cf", front=("drape", ("drawings", "plant")), up=("sheet:stars", "stars"), side=("blind:0.35", "drawings"), side2=("sheet:ducks", ()), back=("blind:0.2", "plant"),
               bike="#c0472c", chalk=True, planters=True, paper=("#dcd0b4", None, "#9fb6b4", (("family", 0.8, 1.75), ("drawings", 2.2, 1.6))), kitchen="#e4d8b0", sofa="#b0603e", deck="#9a8a74", washer=True,
               flowers=("#e8c53a", "#d9566a", "#f3efe4", "#e8c53a")),
    "_c": dict(seed=3113, wall="#b3a57e", gable="#8d8566", trim="#ddd6c4", door="#5f4a7a", roof="#5a4c44", brick="#8a5a4a", mend=2, tarp=True, worn=0.6, peel=0.5, number="17",
               cloth="#c9b98a", front=("sheet:tartan", ("bottles", "guitar")), up=("sheet:stripes", ("tv",)), side=("sheet:camo", ()), side2=("card", "boxes"), back=("none", ("bottles", "cooler")),
               couch="#8a6a44", dish=True, paper=("#b9ae94", None, None, (("poster", 0.75, 1.7), ("crack", 1.55, 1.7), ("poster2", 2.3, 1.7))), kitchen="#cfc49c", sofa="#5f5a4a", deck="#8a7a62", rail="slat"),
}


def paint(st, png):
    s = Sheet(1024, 576 if st.get("tarp") else 512, ss=4, seed=st["seed"])
    p = {}
    f = p["front"] = Wall(s, "south", -E, E, 0.0, RIDGE, 252, "front")
    hm.wall(f, st, EAVE, 0.55, RIDGE, green=0.0)
    f.window(-1.85, SILL, HEAD, 1.75, st, *st["front"], lights=2, glow=0.15, name="front window")
    for a in (-0.62, 0.62):
        f.window(a, 4.30, 5.54, 0.86, st, *st["up"], glow=0.1, name="attic window %s" % ("left" if a < 0 else "right"))
    f.doorway(DOOR[0], DOOR[1], DOOR[2], DOOR[3], st, "doorway", hall=mix(st["paper"][0], "#3a2a1c", 0.55))
    hm.porch_shade(f, PORCH[0] - 0.2, E, 3.15)
    oh.lantern(f, 0.62, 2.35)
    oh.number(f, st["number"], 0.62, 1.86)
    f.drips(((-3.0, 3.75, 0.9), (-0.9, 1.15, 0.5), (1.4, 4.1, 0.4)))
    if st.get("dish"):
        hm.dish(f, -2.55, 4.55)
        hm.cable(f, ((-2.5, 4.3), (-2.95, 3.6), (-2.95, 1.0)))
    b = p["back"] = Wall(s, "north", -E, E, 0.0, RIDGE, 236, "back")
    hm.wall(b, st, EAVE, 0.55, RIDGE, green=0.5)
    b.window(1.20, SILL + 0.12, HEAD, 1.15, st, *st["back"], name="kitchen window")
    b.window(0.0, 4.32, 5.52, 0.94, st, *st["side2"], name="back attic window")
    b.doorway(*BACK[:2], BACK[2], BACK[3], st, "back doorway", hall=mix(st["kitchen"], "#3a2a1c", 0.55))
    oh.lantern(b, -0.85, 2.3)
    oh.meter(b, 2.75, 1.5)
    b.pipe(-3.2, 0.1, EAVE - 0.1)
    b.drips(((2.2, 3.7, 0.8), (-0.6, 3.7, 1.1)))
    for side in ("west", "east"):
        w = p[side] = Wall(s, side, -S, S, 0.0, EAVE, 360, side + " side")
        hm.wall(w, st, EAVE, 0.55, green=0.35 if side == "west" else 0.1)
        for n, z in enumerate((-3.05, 0.0, 3.05)):
            w.window(z, SILL, HEAD, 1.02, st, *st["side2" if n == (0 if side == "west" else 1) else "side"], name=("back", "middle", "front")[n] + " window")
        for z in (-2.4, 2.2):
            hm.cellar(w, z)
        w.pipe(-4.85, 0.1, EAVE - 0.1)
        w.drips(((-1.6, 3.7, 1.0), (1.5, 3.7, 0.7), (4.2, 3.7, 1.2)))
    if st.get("floats"):
        hm.roses(p["west"], 3.95, 4.95, 0.55, 3.3, "#d9566a")
        hm.ladder(p["east"], -2.35, -0.75, 0.70)
    if st.get("bike"):
        hm.bicycle(p["east"], 1.55, 0.02, st["bike"])
        hm.bicycle(p["east"], 0.45, 0.02, "#4f8fb0", 0.62)
        hm.woodpile(p["west"], -2.2, -0.85, 0.0, 0.95)
    if st.get("peel"):
        hm.woodpile(p["west"], 0.75, 2.3, 0.0, 0.7)
        w = p["east"]
        w.r.fill("#a8a294", w.box(3.75, 4.75, 1.0, 2.2) * (w.r.noise(0.5, 0.5) > 0.35), 0.6)         # where somebody painted out a name
    r = p["roof"] = s.place(300, 140, 11.28, 5.36, name="roof")
    oh.roofing(r, st["roof"], mend=st["mend"], moss=0.25)
    if st.get("tarp"):
        r = p["roof2"] = s.place(300, 140, 11.28, 5.36, name="roof with the tarp")
        oh.roofing(r, st["roof"], mend=1, moss=0.3, tarp=(3.2, 6.9, 1.6, 4.4))
    p["proof"] = s.place(66, 72, 2.18, 2.48, name="porch roof")
    oh.roofing(p["proof"], st["roof"], row=0.17)
    g = p["pgable"] = Wall(s, "south", PORCH[0], PORCH[1], 2.95, 4.19, 118, "porch gable")
    g.r.fill(st["trim"])
    oh.op.shingles(g.cut(PORCH[0], PORCH[1], 3.17, 4.19, "porch gable shingles"), st["gable"], row=0.17, tab=0.16)
    g.band(3.17, 3.22, st["trim"])
    g.r.shade(g.box(PORCH[0], PORCH[1], 2.95, 3.0), SOOT, 0.5)
    if st.get("floats"):                                                          # a window of their own making, set in the gable
        for q, c in ((0.27, "#4a3a2c"), (0.24, "#c98a2c"), (0.17, "#3f8f7a"), (0.09, "#a8433a")):
            g.r.fill(c, g.r.oval(g.x(1.6), 0.60, q, q))
        for i in range(8):
            t = i * 0.7854
            g.r.fill("#4a3a2c", g.r.line(g.x(1.6), 0.60, g.x(1.6) + oh.math.cos(t) * 0.24, 0.60 + oh.math.sin(t) * 0.24, 0.015))
        oh.op.glows(g.r, g.x(1.6) - 0.2, 0.40, g.x(1.6) + 0.2, 0.80)
        r = p["string"] = s.place(110, 14, 3.4, 0.42, name="glass floats on the beam")
    hm.rooms(s, st, p)
    hm.outdoors(s, st, p, chalk=(2.35, 0.25) if st.get("chalk") else False, rug=None if st.get("chalk") else (1.9, 1.62, mix(st["door"], "#8a7a60", 0.4)))
    if st.get("floats"):                                                          # the beam itself, painted with them hanging in front
        r = p["string"]
        r.fill(st["trim"])
        r.shade(r.box(0, 0, 3.4, 0.05), SOOT, 0.4)
        r.fill("#4a4036", r.box(0.05, 0.345, 3.35, 0.365))
        for i in range(9):
            c, x = ("#3f8f7a", "#c98a2c", "#4f7fc4", "#a8433a", "#7aa04a")[i * 2 % 5], 0.25 + i * 0.36
            r.light(r.oval(x, 0.2, 0.17, 0.17, 0.9), c, 0.3)
            r.fill("#4a4036", r.box(x - 0.012, 0.28, x + 0.012, 0.36))
            r.fill(mix(c, "#000000", 0.35), r.oval(x, 0.2, 0.115, 0.115))
            r.fill(c, r.oval(x - 0.01, 0.21, 0.095, 0.095))
            r.fill("#f6f3e6", r.oval(x - 0.04, 0.24, 0.028, 0.028))
    s.save(png)
    return s, p


def outside(k, p, st, far, hits):
    tr = p["trim"].uv()
    p["front"].holed(k, S, () if far else [DOOR], top=EAVE)
    p["front"].gable(k, S, EAVE, RIDGE)
    p["back"].holed(k, -S, () if far else [BACK], top=EAVE)
    p["back"].gable(k, -S, EAVE, RIDGE)
    p["west"].flat(k, -E, -S, S, 0.0, EAVE)
    p["east"].flat(k, E, -S, S, 0.0, EAVE)
    oh.gable_roof(k, {-1: p["roof"], 1: p.get("roof2", p["roof"])}, p["trim"], "z", 0.0, -5.64, 5.64, 4.06, 3.604, 7.10, thick=0.15, under=p["soffit"], far=far, board=0.22)
    hm.chimney(k, p, -0.65, -0.80, 0.72, 6.2, 8.02, far)
    # the porch: a deck on lattice, four posts, a gable of its own
    x0, x1, z0, z1 = PORCH
    k.up(x0, x1, z0, z1, 0.56, p["deck"].uv(0, 0, x1 - x0, z1 - z0))
    k.south(x0, x1, 0.0, 0.56, z1, p["lattice"].uv())
    k.west(z0, z1, 0.0, 0.56, x0, p["lattice"].uv(0, 0, 1.9, 0.55))
    k.east(z0, z1, 0.0, 0.56, x1, p["lattice"].uv(1.9, 0, 3.8, 0.55))
    z = z1 - 0.14
    for x in (x0 + 0.14, 0.72, 2.48, x1 - 0.14):
        hm.post(k, tr, x, z, 0.56, 2.95, far, base=0.26)
    for a, b in ((x0 + 0.14, 0.72), (2.48, x1 - 0.14)):
        oh.rail(k, p["rail"], tr, "x", a, b, z, 0.56, 1.42, sides=1 if far else 2, top=not far)
    if not far:
        for x in (x0 + 0.14, x1 - 0.14):
            oh.rail(k, p["rail"], tr, "z", z0, z, x, 0.56, 1.42)
    g = p["pgable"]
    if "string" in p:
        k.south(x0, x1, 2.95, 3.17, z1, tr)
    else:
        g.flat(k, z1, x0, x1, 2.95, 3.17)
    g.gable(k, z1, 3.17, 4.19)
    if "string" in p:
        k.plate("south", x0 + 0.2, x1 - 0.2, 2.76, 3.18, z1, p["string"].uv(), proud=0.02)
    k.west(z0, z1, 2.95, 3.17, x0, tr)
    k.east(z0, z1, 2.95, 3.17, x1, tr)
    oh.gable_roof(k, p["proof"], p["trim"], "z", 1.60, z0, 7.38, 2.18, 3.14, 4.31, thick=0.12, under=p["soffit"], far=far, board=0.16, ends=(False, True))
    if st.get("couch"):
        hm.seat(k, p["couch"], "south", 0.47, S, 0.56, 1.08, far, hits=hits)
    elif st.get("chair"):
        hm.seat(k, p["sofa"], "south", 0.42, S, 0.56, 0.78, far, 0.74, hits)
    if st.get("planters"):
        hm.planter(k, p, "south", 2.80, S, 0.56, far, wide=0.80, hits=hits)
    if far:
        return
    k.down(x0, x1, z0, z1, 2.95, p["soffit"].uv())
    hm.footing(k, p["skirt"].uv(), -E, E, -S, S)
    oh.jambs(k, tr, "south", 1.06, 2.14, 0.55, 2.73, S, 0.22, sill=p["wood"].uv())
    oh.jambs(k, tr, "north", -2.26, -1.24, 0.55, 2.67, -S, 0.22, sill=p["wood"].uv())
    side = p["concrete"].uv()
    oh.steps(k, p["tread"], "south", 1.60, 1.68, z1, 0.55, 3, 0.32, side)
    # the back step
    k.up(-2.55, -0.95, -6.42, -S, 0.56, p["deck"].uv(0, 0, 1.6, 1.22))
    k.north(-2.55, -0.95, 0.0, 0.56, -6.42, p["lattice"].uv(0, 0, 1.6, 0.55))
    k.west(-6.42, -S, 0.0, 0.56, -2.55, p["lattice"].uv(0, 0, 1.22, 0.55))
    k.east(-6.42, -S, 0.0, 0.56, -0.95, p["lattice"].uv(0, 0, 1.22, 0.55))
    oh.steps(k, p["tread"], "north", -1.75, 1.35, -6.42, 0.55, 3, 0.30, side)


def inside(k, p, st, hits):
    k.start_inside()
    x, z0, z1 = E - 0.22, -S + 0.22, S - 0.22
    arch = (0.40, 2.00, 0.55, 2.80)
    hm.room(k, p["paper"], p, -x, x, -0.52, z1, FLOOR, CEIL, south=[DOOR], north=[arch])
    hm.room(k, p["tiles"], p, -x, x, z0, -0.68, FLOOR, CEIL, south=[arch], north=[BACK])
    oh.jambs(k, p["trim"].uv(), "south", -0.60, 1.40, FLOOR, 2.80, -0.52, 0.16, sill=p["floor"].uv(0, 0, 2.0, 0.2))
    oh.leaf(k, p["door"], "z", 2.10, 4.00, 4.96, FLOOR, 2.71, 0.03, 4.00)
    oh.leaf(k, p["door"], "z", -1.27, -4.97, -4.07, FLOOR, 2.65, 0.03, -4.07)
    hm.day(k, p, "north", z1, (-1.85, SILL, HEAD, 1.75))
    hm.day(k, p, "south", z0, (1.20, SILL + 0.12, HEAD, 1.15))
    for way, at in (("east", -x), ("west", x)):
        hm.day(k, p, way, at, *((z, SILL, HEAD, 1.02) for z in (-3.05, 0.0, 3.05)))
    hm.hung(k, p["room"], "south", -1.97, -0.52, FLOOR, CEIL, 2.7)
    hm.hung(k, p["kitchen"], "west", -2.40, x, FLOOR, CEIL)
    oh.couch(k, p["sofa"], "south", -1.95, -0.52, FLOOR, w=1.95, hits=hits)
    hm.books(k, p, "north", 0.05, z1, FLOOR)
    hm.counter(k, p, "west", -2.40, x, FLOOR, hits, cold=-1)
    hm.against(k, "east", -1.95, 1.2, 0.78, -x, FLOOR, FLOOR + 0.76, p["wood"].uv(), p["wood"].uv(), p["wood"].uv(), hits)


def indoors(q):
    x, y, z = q
    return 1.06 + 0.12 * min(1.0, abs(z) / 5) if 0.5 < y < CEIL + 0.02 and abs(x) < 3.39 and abs(z) < 4.99 else None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    if not far:
        inside(k, p, st, hits)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_gable_cottage", STYLES, paint, model, "The painted front-gable cottage.")
