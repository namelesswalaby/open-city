"""NAM-118. Run python3 art/build.py west_ox_toad_hop. Front is +Z, grade is zero."""
import os
import sys
from math import hypot

import bpy

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(HERE, "lib"), HERE]
import oc_build as oc
import oc_house as oh
import oc_painter as op
import oc_small_home as hm

FLOOR, HEAD = .45, 2.61
# Half spans, doorway x, eaves, rise, porch limits, siding, accent, roof, front lights.
HOMES = {
    "shotgun": (2.35, 5.25, 1.05, 3.16, 1.83, (-2.27, 2.27), "#cba364", "#784334", "#524745", [-1.04]),
    "cottage": (3.45, 3.6, -1.65, 3.05, 1.35, None, "#92ada1", "#245751", "#64473b", [.35, 2.05]),
    "bungalow": (3.15, 4.1, 0, 3.32, 1.18, (-3, 3), "#a75d45", "#593e34", "#444747", [-1.85, 1.85]),
    "mill": (3.9, 3.3, 1.85, 3.1, 2.14, (.53, 3.2), "#c6c1a7", "#486579", "#67594b", [-2.55, -.57]),
    "trailer_rust": (5.65, 1.95, -1.4, 2.95, .16, None, "#dfd0ae", "#a04828", "#887768", [-4, .8, 3.8]),
    "trailer_porch": (6.65, 2.1, 1.6, 3.04, .28, (-2.1, 3), "#c2c9b9", "#367471", "#847f74", [-5, -2.9, -.4, 4.9]),
    "trailer_double": (5.95, 3.05, -2.1, 3.12, .61, None, "#dbc28d", "#795232", "#69534a", [-4.45, .2, 2.2, 4.45]),
}


def tin(r, base, spacing):
    r.fill(base)
    seam = r.X % spacing
    r.shade(seam < .035, op.SOOT, .48)
    r.light((seam > .035) & (seam < .067), "#ffedcb", .55)
    r.mottle(.6, .2, .15)
    rust = r.noise(.24, .43) + .24 * (seam < .07) + .24 * (r.Y < .18)
    r.fill("#964524", op.ramp(rust, .74, .95), .84)


def paint(i, key, png):
    x, z, d, e, rise, porch, wall, accent, roof, front = HOMES[key]
    mobile = key.startswith("trailer")
    along_z = key in ("shotgun", "bungalow")
    s = op.Sheet(1024, 512, ss=3, seed=1180 + i)
    hang = ["lace", "drape", "sheet:flowers", "roller:0.4", "sheet:stripes", "lace", "drape"][i]
    life = ["cat", "plant", "lamp", "boxes", "bottles", "guitar", "tv"][i]
    st = dict(trim="#ede0bc", wall=wall, sash=accent, door=accent, cloth="#dfb36d",
              brick="#844635", brick_foot=i in (0, 2), gable=accent, worn=.78, peel=.53,
              paper=("#dccfb3", "#b5aa90", None, (("landscape", 1.5, 1.7),)),
              kitchen="#c3c7a3", bedroom=("#d3c1a8", None, None, ()), sofa=accent,
              front=(hang, life), quilt=(wall, "#f3e2c6", accent, "#a87848"))
    p = {}
    for side in ("south", "north", "east", "west"):
        end = side in ("south", "north")
        half = x if end else z
        gable = end == along_z
        top = e + rise if gable else e
        w = p[side] = oh.Wall(s, side, -half, half, 0, top, round(half * 68), side)
        r = w.r
        if mobile:
            op.siding(r, wall, board=.11, worn=.65)
            for lo, hi in [(.43, .95), (1.02, 1.09), (2.65, 2.8)]:
                w.band(lo, hi, accent)
            tin(w.cut(-half, half, 0, .43, "skirt"), "#8d8173", .16)
            for a in op.np.arange(-half + .8, half, 1.25):
                r.drip(w.x(a), e, r.rng.uniform(.38, 1.7), .13, "#8d371b", .82)
            w.corners("#aa9d83", .1, e)
            w.grime(e, .45, .3)
        else:
            hm.wall(w, st, e, FLOOR, top if gable else None, green=.56)
            if gable:
                hm.vent(w, 0, e + rise * .37, st["trim"], high=.42)
            # Silt left on the paint, with the old high-water line above it.
            tide = .72 + .21 * i + .07 * r.noise(.8, .25)
            r.shade(r.Y < tide, "#60442c", .28)
            r.fill("#785538", abs(r.Y - tide) < .022, .48)
        if side == "south":
            positions = front
            w.doorway(d, 1.2, FLOOR, HEAD, st)
            oh.lantern(w, d - .92, 2.29)
            lamp = w.x(d - .92)
            op.glows(r, lamp-.045, 2.20, lamp+.045, 2.37)
            oh.number(w, str(17 + i * 4), d - .92, 1.84)
            if porch:
                hm.porch_shade(w, *porch, 2.94)
        elif side == "north":
            positions = [-x * .57, x * .57]
        else:
            positions = [-z * .58, z * .48] if z > 2.6 else [0]
            if side == "east":
                oh.meter(w, z - .43, 1.48)
            else:
                w.pipe(-z + .25, .15, e)
        for j, a in enumerate(positions):
            wide = 1.54 if mobile else 1.02
            if i in (1, 2, 3) and side == "south":
                hm.shutters(w, a, 1.32, 2.49, wide, accent, each=.25)
            sill = ["plant", (), "lamp", "cat", "boxes", ()][(i+j) % 6]
            w.window(a, 1.32, 2.49, wide, st, hang if not j else "roller:0.35",
                     life if not j and side == "south" else sill,
                     lights=2 if mobile else 1, name="sash %d" % j)
        p[side + "_lights"] = positions
    if i == 0:
        hm.woodpile(p["east"], -1.6, 1.45, 0, 1.16)
    elif i == 1:
        hm.roses(p["south"], 2.75, 3.4, .13, 2.71)
    elif i == 2:
        hm.floats(p["south"], -2.85, 2.85, 2.96)
    elif i == 3:
        hm.ladder(p["east"], -1.4, -.36, .06)
    elif i == 4:
        hm.bicycle(p["south"], 1.93, .08)
    elif i == 5:
        oh.fairy(p["south"], -2, 2.85, 2.86)
    else:
        hm.dish(p["south"], 3.34, 2.59)
    span, run = (z, x) if along_z else (x, z)
    over = .12 if mobile else .31
    length, slope = 2 * (span + over), hypot(run + over, rise * (1 + over / run))
    r = p["roof"] = s.place(round(length * 30), round(slope * 30), length, slope, name="patched roof")
    if mobile:
        tin(r, roof, .51)
    else:
        oh.roofing(r, roof, mend=2, moss=.48, tarp=(1, 3.3, .3, 2.22) if i == 3 else None)
    hm.rooms(s, st, p)
    hm.outdoors(s, st, p, deck=(porch[1] - porch[0], 1.62) if porch else (1.7, .8), stoop=not porch)
    s.save(png)
    return s, p


def model(s, p, key, far):
    x, z, d, e, rise, porch, _, _, _, front = HOMES[key]
    mobile = key.startswith("trailer")
    along_z = key in ("shotgun", "bungalow")
    k = op.Skin(s)
    trim = p["trim"].uv()
    hits = []

    def solid(a, b, low, high, c, f):
        hits.append((((a+b)/2, (low+high)/2, (c+f)/2), (b-a, high-low, f-c)))

    opening = (d, 1.2, FLOOR, HEAD)
    for side, at in [("south", z), ("north", -z), ("east", x), ("west", -x)]:
        w = p[side]
        w.holed(k, at, [opening] if side == "south" and not far else [], top=e)
        if w.y1 > e:
            w.gable(k, at, e, e + rise)

    span, run = (z, x) if along_z else (x, z)
    over = .12 if mobile else .31
    start = len(k.quads)
    oh.gable_roof(k, p["roof"], p["trim"], "z" if along_z else "x", 0,
                  -span-over, span+over, run+over, e+.14-rise*over/run, e+rise+.14, far=far)
    roof_faces = k.quads[start:]
    if mobile:
        # Box ventilator with a projecting rain cap.
        a = x * .56
        k.box(a-.55, a+.55, e+rise-.12, e+rise+.48, -.44, .44, p["steel"].uv(), "NSEWU")
        if not far:
            k.box(a-.59, a+.59, e+rise+.48, e+rise+.56, -.49, .49, p["dark"].uv(), "NSEWU")
        solid(a-.55, a+.55, e+rise, e+rise+.56, -.44, .44)
    else:
        a, b = (-x*.42, -z*.42) if along_z else (x*.56, -z*.38)
        hm.chimney(k, p, a, b, .64, e, e+rise+.57, far)
        solid(a-.32, a+.32, e, e+rise+.67, b-.32, b+.32)

    left, right = porch or (d-.85, d+.85)
    edge = z + (1.62 if porch else .8)
    k.box(left, right, 0, FLOOR, z, edge, p["lattice" if porch else "concrete"].uv(),
          "SEWU", uvs={"U": p["deck"].uv()})
    solid(left, right, 0, FLOOR, z, edge)
    if porch:
        roof = p["roof"]
        canopy = roof.uv(roof.mw-(right-left+.24), 0, roof.mw, 1.74)
        k.box(left-.12, right+.12, 2.76, 2.91, z, edge+.12, trim,
              "SEWU" if far else "SEWUD", uvs={"U": canopy, "D": p["soffit"].uv()})
        solid(left-.12, right+.12, 2.76, 2.91, z, edge+.12)
        for a in (left+.1, right-.1):
            hm.post(k, trim, a, edge-.1, FLOOR, 2.76, far, base=.64 if key == "bungalow" else 0)
            solid(a-.08, a+.08, FLOOR, 2.76, edge-.18, edge-.02)
            if not far:
                oh.rail(k, p["rail"], trim, "z", z, edge-.18, a, FLOOR, 1.31)
                solid(a-.025, a+.025, FLOOR, 1.31, z, edge-.18)
        for a, b in [(left+.18, d-.8), (d+.8, right-.18)]:
            if b-a > .55:
                oh.rail(k, p["rail"], trim, "x", a, b, edge-.1, FLOOR, 1.31,
                        sides=1 if far else 2, top=not far)
                solid(a, b, FLOOR, 1.31, edge-.125, edge-.075)
        if key != "mill" and not far:
            hm.planter(k, p, "south", left+.83, z, FLOOR, far, hits=hits)
    if far:
        oh.bake(k, strength=.28, inset=1.5)
        return k

    oh.steps(k, p["tread"], "south", d, 1.6, edge, FLOOR, 3, .33, p["concrete"].uv())
    for j in range(2):
        solid(d-.8, d+.8, 0, .3-.15*j, edge+.33*j, edge+.33*(j+1))
    oh.jambs(k, trim, "south", d-.6, d+.6, FLOOR, HEAD, z, .18, sill=p["deck"].uv())
    hm.footing(k, p["skirt"].uv(), -x, x, -z, z)
    xi, zi, ceiling = x-.18, z-.18, e-.11
    solid(-x, x, -.5, FLOOR, -z, z)
    solid(-x, x, ceiling, e, -z, z)
    solid(-x, x, FLOOR, ceiling, -z, -zi)
    solid(-x, -xi, FLOOR, ceiling, -zi, zi)
    solid(xi, x, FLOOR, ceiling, -zi, zi)
    solid(-x, d-.6, FLOOR, ceiling, zi, z)
    solid(d+.6, x, FLOOR, ceiling, zi, z)
    solid(d-.6, d+.6, HEAD, ceiling, zi, z)

    k.start_inside()
    hm.room(k, p["paper"], p, -xi, xi, -zi, zi, FLOOR, ceiling, south=[opening])
    oh.leaf(k, p["door"], "z", d+.57, zi-1.14, zi, FLOOR, HEAD-.02, .025, zi-1.14)
    solid(d+.545, d+.595, FLOOR, HEAD-.02, zi-1.14, zi)
    for side, facing, at in [("south", "north", zi), ("north", "south", -zi),
                             ("east", "west", xi), ("west", "east", -xi)]:
        hm.day(k, p, facing, at, *((a, 1.32, 2.49, 1.54 if mobile else 1.02)
                                    for a in p[side + "_lights"]))
    hm.bed(k, p, "east", -zi+1, -xi, FLOOR, hits)
    if key == "shotgun":
        hm.counter(k, p, "west", -zi+1.55, xi, FLOOR, hits)
    else:
        hm.counter(k, p, "south", xi-2.16, -zi, FLOOR, hits)
    sign = -1 if d < 0 else 1
    oh.couch(k, p["sofa"], "east" if sign > 0 else "west", zi-1.22, -sign*xi, FLOOR, hits=hits)
    if mobile:
        hm.books(k, p, "south", 0, -zi, FLOOR)
    else:
        hm.books(k, p, "west", 1.35 if key == "shotgun" else 0, xi, FLOOR)
    if z > 3.2:
        hm.hung(k, p["room"], "east", 0, -xi, FLOOR, ceiling, 1.85)
    oh.bake(k, strength=.54, inset=.55, inside=lambda q: 1.08 if abs(q[0]) <= xi+.01
            and abs(q[2]) <= zi+.01 and FLOOR <= q[1] <= ceiling else None)

    # Match the collision to both slopes, including the overhanging eaves.
    mesh = bpy.data.meshes.new("roof")
    verts = [(a, -c, b) for pts, *_ in roof_faces for a, b, c in pts]
    mesh.from_pydata(verts, [], [tuple(range(n, n+4)) for n in range(0, len(verts), 4)])
    obj = bpy.data.objects.new("solid-colonly", mesh)
    bpy.context.scene.collection.objects.link(obj)
    oh.solid_boxes(obj, hits)
    return k


def build():
    for i, key in enumerate(HOMES):
        if os.environ.get("OC_ONLY", key) != key:
            continue
        oc.reset()
        name = "west_ox_toad_hop_" + key
        png = os.path.join(HERE, "data", name + "_sheet.png")
        s, p = paint(i, key, png)
        k = model(s, p, key, False)
        k.make(name, png, part="outside")
        k.make("inside", png, part="inside")
        assert 2*k.inner <= 600
        op.export_painted(name, ROOT, "Toad Hop. Front +Z. Open door at x=%g, z=%g. Floor 0.45 m." %
                          (HOMES[key][2], HOMES[key][1]))
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        model(s, p, key, True).make(name + "_far", small)
        rec = op.export_painted(name + "_far", ROOT, "Toad Hop from the road. No collision.")
        assert rec["triangles_drawn"] <= 100


if __name__ == "__main__":
    build()
