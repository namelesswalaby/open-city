"""The painted shotgun house: today's `kit_shotgun_house` (4.4 x 12.6 m, three rooms in a line, one roof over house and
porch) drawn the painted way.

    kit_shotgun_house_painted      a widow who sits out front: lace, a cat, roses up the side, lights nobody takes down
    kit_shotgun_house_painted_b    a musician: posters down the hall, foil over the room they record in, a couch on the porch
    kit_shotgun_house_painted_c    being done up at weekends: the front is new, the paint stops halfway down the side

Same doors, floors and solid shape as today's model, which is not changed (the furniture is solid too). You can still see
straight through from the front door to the back. Each wall is one picture (art/lib/oc_house.py). Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_shotgun_house_painted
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

E, S, FLOOR, EAVE, RIDGE, CEIL = 2.20, 6.30, 0.58, 3.25, 5.10, 3.05
SILL, HEAD, DOOR, BACK = 1.27, 2.73, (0.95, 1.04, 0.55, 2.70), (0.95, 1.02, 0.55, 2.67)
FRONT = 8.15                                                                     # the porch's edge
ROOMS = (-4.20, 0.0, 4.20)

STYLES = {
    "": dict(seed=3203, wall="#dfb7a4", gable="#f0e2cc", trim="#f4efe3", door="#4f8272", roof="#55504e", brick="#96543f", brick_foot=True, mend=1, worn=0.2, number="112",
             cloth="#fbf4e6", front=("lace", ("cat", "plant")), side=("lace", ()), side2=("lace", "plant"), side3=("lace", "lamp"), back=("lace", "plant"),
             fairy=True, chair=True, planters=True, sofa="#a2616c", deck="#8a9690",
             paper=("#ead2c4", "#ddb9ac", None, (("family", 1.0, 1.7), ("landscape", 2.2, 1.75))), bedroom=("#d6dccb", "#c3cdb8", None, (("mirror", 0.8, 1.6),)), kitchen="#ece2b8",
             quilt=("#d9a0a6", "#f3ead6", "#8fb0a4", "#e0c27a"), flowers=("#d9566a", "#f3ead6", "#d9566a", "#e8c53a")),
    "_b": dict(seed=3209, wall="#4d7d7a", gable="#d9903f", trim="#e9e0c8", door="#d9702f", roof="#403f45", brick="#7d4a3c", brick_foot=True, mend=0, worn=0.35, peel=0.15, number="114",
               cloth="#c9833f", front=("drape", ("guitar", "lamp")), side=("foil", ()), side2=("roller:0.7", "bottles"), side3=("sheet:plain", "tv"), back=("none", "bottles"),
               couch="#6a4f7a", bike="#d9b04a", sofa="#6a4f7a", deck="#6d6458", rail="slat",
               paper=("#c98f4a", None, "#4d5f5a", (("poster", 0.6, 1.75), ("guitar", 1.35, 1.65), ("poster2", 2.2, 1.75))),
               bedroom=("#5d5468", None, None, (("poster2", 0.8, 1.7), ("shelf", 2.0, 1.8))), kitchen="#c9cfb0", quilt=("#33302f", "#c9833f", "#4d7d7a", "#8a3f35"), cupboards="#a9b39a"),
    "_c": dict(seed=3217, wall="#cbb98d", new="#6b8da0", gable="#6b8da0", trim="#e6e0d0", door="#c04a34", roof="#4c4846", brick="#8d4f3c", brick_foot=True, mend=2, worn=0.6, peel=0.55, number="116",
               cloth="#d8d2c2", front=("none", ("boxes",)), side=("ply", ()), side2=("none", "boxes"), side3=("roller:0.4", ()), back=("card", ()),
               ladder=True, sofa="#9a9484", deck="#c09a66", floor="#b5946a",
               paper=("#e4e0d4", None, None, (("crack", 0.8, 1.7),)), bedroom=("#cdbf9a", "#bda982", None, (("crack", 1.0, 1.8), ("crack", 2.3, 1.6))), kitchen="#dfe2d8",
               quilt=("#b9b2a4", "#d8d2c2", "#8b8478", "#cfc7b4"), cupboards="#e4ded0"),
}


def paint(st, png):
    s = Sheet(1024, 448, ss=4, seed=st["seed"])
    p = {}
    new = dict(st, wall=st.get("new", st["wall"]), peel=0 if "new" in st else st.get("peel"), worn=0.05 if "new" in st else st["worn"])
    f = p["front"] = Wall(s, "south", -E, E, 0.0, EAVE, 164, "front")
    hm.wall(f, new, EAVE, 0.55, green=0.0)
    f.window(-0.98, SILL, HEAD, 0.98, st, *st["front"], glow=0.2, name="front window")
    f.doorway(*DOOR, st, "doorway", hall=mix(st["paper"][0], "#3a2a1c", 0.55))
    hm.porch_shade(f, -E, E, EAVE)
    oh.lantern(f, 0.08, 2.2)
    oh.number(f, st["number"], 0.06, 1.72, size=0.13)
    if st.get("fairy"):
        oh.fairy(f, -2.0, 2.0, 3.0, 0.10)
    b = p["back"] = Wall(s, "north", -E, E, 0.0, RIDGE, 156, "back")
    hm.wall(b, dict(st, gable=None), EAVE, 0.55, RIDGE, green=0.5)
    b.window(-0.95, SILL + 0.15, HEAD, 0.92, st, *st["back"], name="kitchen window")
    b.doorway(*BACK, st, "back doorway", hall=mix(st["kitchen"], "#3a2a1c", 0.55))
    hm.vent(b, 0.0, 3.85, st["trim"])
    oh.lantern(b, 0.10, 2.2)
    b.pipe(-1.9, 0.1, EAVE - 0.1)
    for side in ("west", "east"):
        w = p[side] = Wall(s, side, -S, S, 0.0, EAVE, 420, side + " side")
        hm.wall(w, st, EAVE, 0.55, green=0.35 if side == "west" else 0.1)
        if "new" in st:                                                           # this is as far as they have got
            hm.scraped(w, -1.2 if side == "west" else 2.0, S, 0.62, EAVE, st["new"])
            w.corners(st["trim"], 0.14, EAVE)
            w.r.shade(w.box(-S, S, 2.6, EAVE) * oh.ramp(w.r.Y, 2.6, EAVE), SOOT, 0.45)
        for n, z in enumerate(ROOMS):
            w.window(z, SILL, HEAD, 0.92, st, *st[("side2", "side", "side3")[n]], name=("kitchen", "bedroom", "front")[n] + " window")
        oh.meter(w, 5.55, 1.4) if side == "east" else w.pipe(-6.0, 0.1, EAVE - 0.1)
        w.drips(((-2.2, 3.1, 1.1), (2.0, 3.1, 0.8), (5.4, 3.1, 1.0)))
    if st.get("fairy"):
        hm.roses(p["west"], 5.0, 6.05, 0.55, 3.0, "#d9566a")
        hm.roses(p["east"], 1.45, 2.6, 0.55, 2.7, "#e8b0a0")
        hm.woodpile(p["west"], -3.2, -1.6, 0.0, 0.8)
    if st.get("bike"):
        hm.bicycle(p["west"], 2.1, 0.02, st["bike"])
        hm.dish(p["east"], -2.1, 2.75, 0.28)
        hm.cable(p["west"], ((6.2, 2.95), (0.7, 2.9), (0.7, 2.75)))
        op_cooler(p["east"], 0.0)
    if st.get("ladder"):
        hm.ladder(p["west"], -1.9, 1.7, 0.66)
        hm.ladder(p["east"], -5.6, -2.9, 0.66, colour="#a9aeae")
    g = p["gable"] = Wall(s, "south", -E, E, 3.0, RIDGE, 156, "porch gable")
    g.r.fill(st["trim"])
    oh.op.shingles(g.cut(-E, E, 3.22, RIDGE, "gable shingles"), st["gable"], row=0.17, tab=0.16)
    g.band(3.22, 3.27, st["trim"])
    g.r.shade(oh.ramp(g.r.Y + oh.np.abs(g.r.X - g.r.mw / 2) * 0.84, 1.55, 2.1) * (g.r.Y > 0.28), SOOT, 0.55)
    hm.vent(g, 0.0, 3.85, st["trim"])
    g.r.shade(g.box(-E, E, 3.0, 3.05), SOOT, 0.5)
    r = p["roof"] = s.place(418, 92, 15.17, 3.37, name="roof")
    oh.roofing(r, st["roof"], mend=st["mend"], moss=0.0 if "new" in st else 0.25)
    hm.rooms(s, st, p)
    hm.outdoors(s, st, p, deck=(4.44, 1.85), rail=2.28, lat=(4.44, 0.55), rug=(2.95, 1.55, mix(st["door"], "#8a7a60", 0.4)))
    s.save(png)
    return s, p


def op_cooler(w, z):
    """The room that is shut up all day needs one."""
    x = w.x(z)
    oh.op.cooler(w.r, x - 0.27, SILL + 0.02, 0.54, 0.34)


def outside(k, p, st, far, hits):
    tr = p["trim"].uv()
    p["front"].holed(k, S, () if far else [DOOR])
    p["back"].holed(k, -S, () if far else [BACK], top=EAVE)
    p["back"].gable(k, -S, EAVE, RIDGE)
    p["west"].flat(k, -E, -S, S, 0.0, EAVE)
    p["east"].flat(k, E, -S, S, 0.0, EAVE)
    oh.gable_roof(k, p["roof"], p["trim"], "z", 0.0, -6.66, 8.51, 2.58, 3.07, 5.24, thick=0.14, under=p["soffit"], far=far, board=0.20)
    hm.chimney(k, p, -0.35, -2.10, 0.62, 4.7, 6.16, far, 0.09)
    # the porch, under the same roof
    k.up(-E, E, S, FRONT, 0.56, p["deck"].uv(0, 0, 4.4, 1.85))
    k.south(-E, E, 0.0, 0.56, FRONT, p["lattice"].uv())
    k.west(S, FRONT, 0.0, 0.56, -E, p["lattice"].uv(0, 0, 1.85, 0.55))
    k.east(S, FRONT, 0.0, 0.56, E, p["lattice"].uv(2.5, 0, 4.35, 0.55))
    z = FRONT - 0.14
    for x in (-2.06, 0.22, 2.06):
        hm.post(k, tr, x, z, 0.56, 3.0, far, half=0.07, base=0.24)
    oh.rail(k, p["rail"], tr, "x", -2.06, 0.22, z, 0.56, 1.42, sides=1 if far else 2, top=not far)
    if not far:
        for x in (-2.06, 2.06):
            oh.rail(k, p["rail"], tr, "z", S, z, x, 0.56, 1.42)
    p["gable"].flat(k, FRONT, -E, E, 3.0, EAVE)
    p["gable"].gable(k, FRONT, EAVE, RIDGE)
    if st.get("couch"):
        hm.seat(k, p["couch"], "south", -1.10, S, 0.56, 1.62, far, hits=hits)
    elif st.get("chair"):
        hm.seat(k, p["sofa"], "south", -1.42, S, 0.56, 0.78, far, 0.74, hits)
    if st.get("planters"):
        hm.planter(k, p, "south", -0.50, S, 0.56, far, wide=0.76, hits=hits)
    if far:
        return
    k.down(-E, E, S, FRONT, EAVE - 0.02, p["soffit"].uv())
    k.north(-E, E, 3.0, EAVE, FRONT - 0.18, tr)
    k.down(-E, E, FRONT - 0.18, FRONT, 3.0, tr)
    hm.footing(k, p["skirt"].uv(), -E, E, -S, S)
    oh.jambs(k, tr, "south", DOOR[0] - 0.52, DOOR[0] + 0.52, 0.55, 2.70, S, 0.20, sill=p["wood"].uv())
    oh.jambs(k, tr, "north", BACK[0] - 0.51, BACK[0] + 0.51, 0.55, 2.67, -S, 0.20, sill=p["wood"].uv())
    side = p["concrete"].uv()
    oh.steps(k, p["tread"], "south", 1.14, 1.62, FRONT, 0.55, 3, 0.30, side)
    k.up(0.20, 1.70, -7.39, -S, 0.56, p["deck"].uv(0, 0, 1.5, 1.09))
    k.north(0.20, 1.70, 0.0, 0.56, -7.39, p["lattice"].uv(0, 0, 1.5, 0.55))
    k.west(-7.39, -S, 0.0, 0.56, 0.20, p["lattice"].uv(0, 0, 1.09, 0.55))
    k.east(-7.39, -S, 0.0, 0.56, 1.70, p["lattice"].uv(0, 0, 1.09, 0.55))
    oh.steps(k, p["tread"], "north", 0.95, 1.28, -7.39, 0.55, 3, 0.28, side)


def inside(k, p, st, hits):
    k.start_inside()
    x, z1 = 2.0, S - 0.20
    arch = (0.95, 1.06, 0.55, 2.70)
    hm.room(k, p["paper"], p, -x, x, 2.17, z1, FLOOR, CEIL, south=[DOOR], north=[arch])
    hm.room(k, p["bedpaper"], p, -x, x, -2.03, 2.03, FLOOR, CEIL, south=[arch], north=[arch])
    hm.room(k, p["tiles"], p, -x, x, -z1, -2.17, FLOOR, CEIL, south=[arch], north=[BACK])
    for z in (2.17, -2.03):
        oh.jambs(k, p["trim"].uv(), "south", 0.42, 1.48, FLOOR, 2.70, z, 0.14, sill=p["floor"].uv(0, 0, 1.0, 0.2))
    oh.leaf(k, p["door"], "z", 1.43, 5.15, 6.09, FLOOR, 2.68, 0.03, 5.15)
    oh.leaf(k, p["door"], "z", 1.43, -6.09, -5.19, FLOOR, 2.65, 0.03, -5.19)
    hm.day(k, p, "north", z1, (-0.98, SILL, HEAD, 0.98))
    hm.day(k, p, "south", -z1, (-0.95, SILL + 0.15, HEAD, 0.92))
    for way, at in (("east", -x), ("west", x)):
        hm.day(k, p, way, at, *((z, SILL, HEAD, 0.92) for z in ROOMS))
    hm.hung(k, p["room"], "south", -0.82, 2.17, FLOOR, CEIL, 2.3)
    hm.hung(k, p["bedroom"], "north", -0.82, 2.03, FLOOR, CEIL, 2.3)
    oh.couch(k, p["sofa"], "east", 4.75, -x, FLOOR, w=1.9, hits=hits)
    hm.books(k, p, "west", 3.0, x, FLOOR)
    hm.bed(k, p, "east", 0.30, -x, FLOOR, hits)
    hm.counter(k, p, "east", -3.95, -x, FLOOR, hits, cold=-1)


def indoors(q):
    x, y, z = q
    return 1.06 + 0.12 * min(1.0, abs(z) / 6) if 0.5 < y < CEIL + 0.02 and abs(x) < 2.02 and abs(z) < 6.12 else None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    if not far:
        inside(k, p, st, hits)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_shotgun_house", STYLES, paint, model, "The painted shotgun house.")
