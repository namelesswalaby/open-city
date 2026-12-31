"""NAM-105. python art/build.py oxgate_rail_yard

Ground origins, 9 m centres along Z. Overlay the buffer on track, approach
from +Z. Set platform and dock origins 4 m to the right of track centre
(working edge at x=-2 locally). Signal faces +Z. No map placement here.
"""
import os
import sys

import bpy

sys.dont_write_bytecode = True
ART = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ART, "lib"))
import oc_build as oc
import oc_painter as op

PREFIX = "oxgate_rail_yard_"
IRON = "#323c40"
GREEN = "#295550"
CREAM = "#f8dfaa"
GOLD = "#ecad39"
RAILS = (-.7525, .7525)  # oxgate_main_rails


def solid(label, x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, -(z0+z1)/2, (y0+y1)/2))
    obj = bpy.context.object
    obj.name = label + "-colonly"
    obj.dimensions = (x1-x0, z1-z0, y1-y0)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)


def patch(sheet, name, colour, w=32, h=32, mw=1, mh=1):
    r = sheet.place(w, h, mw, mh, name=name)
    r.fill(colour)
    r.mottle(.12, .04, .15)
    return r


def deck(k, left, right, y, region):
    # Long axis of the artwork follows the line, including the tactile strip.
    k.face((left, y, -4.5), (0, 0, 9), (right-left, 0, 0), region.uv())


def track(s, k, far):
    bed = patch(s, "crushed stone", "#847c72", 208, 96, 4.5, 1.9)
    bed.mottle(.043, .043, .65, octaves=1)
    wood = patch(s, "creosote", "#644838", 184, 24, 2.5, .22)
    wood.mottle(.45, .014, .43)
    for x in RAILS:
        for side in (-1, 1):
            wood.fill(IRON, wood.oval(1.25+x+.09*side, .11, .028, .028))
    rust = patch(s, "rail web", "#935937")
    steel = patch(s, "wheel polish", "#c6c6bb")
    k.box(-1.9, 1.9, -.1, .12, -4.5, 4.5, bed.uv(), "NSEW")
    for x in (-1.9, 0):
        for z in (-4.5, 0):
            k.up(x, x+1.9, z, z+4.5, .12, bed.uv())
    for i in range(12):
        z = (i-5.5)*.75
        k.box(-1.25, 1.25, .12, .17, z-.11, z+.11, wood.uv(),
              "U" if far else "NSEWU", tint=(.85, 1, .94, .79, .98)[i % 5])
    if not far:
        solid("bed", -1.9, 1.9, -.1, .17, -4.5, 4.5)
    for i, x in enumerate(RAILS):
        k.box(x-.036, x+.036, .12, .30, -4.5, 4.5, rust.uv(), "NSEWU", {"U": steel.uv()})
        if not far:
            k.box(x-.07, x+.07, .17, .19, -4.5, 4.5, rust.uv(), "NSEWU")
            solid("rail%d" % i, x-.036, x+.036, .17, .30, -4.5, 4.5)


def stripes(r, count):
    for i in range(-1, count):
        x = i*r.mw/count
        r.fill(IRON, r.line(x, -.03, x+.28, r.mh+.03, .15))
    r.mottle(.04, .02, .28)


def brace(k, uv, x, y, z, dx=0, dz=0, rise=1):
    # Horizontal cuts at both ends of a sloping square strut.
    corners = [(x-.08, z+.08), (x+.08, z+.08), (x+.08, z-.08), (x-.08, z-.08)]
    for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
        k.quad([(a,y,b), (c,y,d), (c+dx,y+rise,d+dz), (a+dx,y+rise,b+dz)], uv)


def buffer(s, k, far):
    iron = patch(s, "steel", IRON)
    red = patch(s, "oxide", "#a63f29")
    beam = patch(s, "stop beam", GOLD, 224, 40, 2.6, .42)
    stripes(beam, 6)
    for x in (.08, 2.52):
        for y in (.08, .34):
            beam.fill(CREAM, beam.oval(x, y, .025, .025))
            beam.drip(x, y, .19, .04)
    k.box(-1.3, 1.3, 1, 1.42, .15, .43, red.uv(), uvs={"S": beam.uv()})
    if not far:
        solid("beam", -1.3, 1.3, 1, 1.42, .15, .43)
    for i, x in enumerate(RAILS):
        k.box(x-.10, x+.10, .3, 1, .16, .36, red.uv())
        brace(k, red.uv(), x, .3, -1.04, dz=1.28, rise=.7)
        k.box(x-.19, x+.19, 1.06, 1.36, .43, .58, iron.uv())
        if not far:
            k.box(x-.13, x+.13, .3, .38, -1.21, .46, iron.uv())
            solid("post%d" % i, x-.10, x+.10, .3, 1, .16, .36)
            solid("pad%d" % i, x-.19, x+.19, 1.06, 1.36, .43, .58)
            solid("shoe%d" % i, x-.13, x+.13, .3, .45, -1.21, .15)


def paving(s):
    r = patch(s, "slabs", "#b8aa92", 216, 96, 9, 4)
    r.blocks("#b8aa92", 1.5, 1, .028, "#685f54", offset=0, lip=.025)
    r.mottle(.23, .19, .22)
    return r


def platform(s, k, far):
    floor = paving(s)
    wall = patch(s, "brick", "#915844", 360, 48, 9, 1.2)
    op.brick(wall, "#90513c")
    op.weather(wall)
    green = patch(s, "cast iron", GREEN)
    trim = patch(s, "enamel", CREAM)
    roof = patch(s, "standing seams", "#486662", 184, 72, 9, 3.6)
    roof.blocks("#486662", .45, 4, .045, "#243c3b", lip=.05)
    edge = patch(s, "warning tiles", GOLD, 432, 24, 9, .42)
    for i in range(90):
        for y in (.09, .21, .33):
            edge.shade(edge.oval(i*.1+.05, y, .035, .035))
            edge.light(edge.oval(i*.1+.05, y+.02, .027, .027))
    edge.mottle(.06, .09, .25)
    sign = patch(s, "station board", GREEN, 360, 80, 3, .66)
    for y in (.04, .62):
        sign.fill(GOLD, sign.box(.04, y-.01, 2.96, y+.01))
    sign.letters("OXGATE", 1.5, .24, .31, CREAM, gap=.32)
    sign.letters("UNION STATION", 1.5, .085, .095, GOLD, serif=False)
    k.box(-1.94, 1.94, 0, 1.06, -4.5, 4.5, wall.uv(), "NSEW")
    k.box(-2, 2, 1.06, 1.2, -4.5, 4.5, trim.uv(), "NSEWD")
    deck(k, -2, -1.58, 1.2, edge)
    deck(k, -1.58, 2, 1.2, floor)
    k.box(-1.65, 1.95, 4.48, 4.7, -4.5, 4.5, green.uv(), "NSEWD", {"D": trim.uv()})
    deck(k, -1.65, 1.95, 4.7, roof)
    k.box(-1.35, -1.27, 3.69, 4.35, -1.5, 1.5, trim.uv(), uvs={"W": sign.uv(), "E": sign.uv()})
    if not far:
        solid("platform", -2, 2, 0, 1.2, -4.5, 4.5)
        solid("roof", -1.65, 1.95, 4.48, 4.7, -4.5, 4.5)
        solid("board", -1.35, -1.27, 3.69, 4.35, -1.5, 1.5)
    for i, z in enumerate((-2.25, 2.25)):
        k.box(.04, .26, 1.2, 4.48, z-.11, z+.11, green.uv())
        k.box(-1.34, -1.28, 4.35, 4.48, z*.5-.04, z*.5+.04, green.uv())
        if not far:
            solid("column%d" % i, .04, .26, 1.2, 4.48, z-.11, z+.11)
            k.box(-1.59, 1.89, 4.3, 4.48, z-.1, z+.1, green.uv())
            k.box(-.04, .34, 1.2, 1.56, z-.19, z+.19, green.uv())
            k.box(.01, .29, 1.56, 1.64, z-.14, z+.14, trim.uv())
            for side in (-1, 1):
                brace(k, green.uv(), .15, 3.48, z, dx=side*1.28, rise=.82)


def dock(s, k, far):
    floor = paving(s)
    for z in (2.35, 3.55, 5.45, 6.65):
        floor.shade(floor.line(z, 0, z+.14, 3.8, .18, .08), alpha=.44)
    wall = patch(s, "loading face", "#91877a", 432, 64, 9, 1.36)
    wall.blocks("#94897c", 3, 1.4, .025, "#534c43", offset=0)
    for x in (.6, 2.7, 3.5, 5.8, 6.1, 8.5):
        wall.drip(x, 1.35, .94, .14)
    wall.fill("#813f32", wall.box(3.6, .32, 5.4, 1.08))
    wall.letters("BAY 7", 4.5, .5, .36, CREAM, serif=False)
    lip = patch(s, "hazard", GOLD, 432, 16, 9, .2)
    stripes(lip, 21)
    rubber = patch(s, "rubber", "#262526")
    yellow = patch(s, "bollard", GOLD)
    k.box(-1.86, 2, 0, 1.36, -4.5, 4.5, wall.uv(0, 0, 2.9, 1.36), "NSEW", {"W": wall.uv()})
    k.box(-1.91, 2, 1.36, 1.56, -4.5, 4.5, yellow.uv(), "NSEWD", {"W": lip.uv()})
    deck(k, -1.91, 2, 1.56, floor)
    if not far:
        solid("deck", -1.91, 2, 0, 1.56, -4.5, 4.5)
    for i, z in enumerate((-3.8, -1.55, 1.55, 3.8)):
        k.box(-2, -1.86, .55, 1.35, z-.18, z+.18, rubber.uv())
        if not far:
            solid("fender%d" % i, -2, -1.86, .55, 1.35, z-.18, z+.18)
            for y in (.7, 1.15):
                k.west(z-.05, z+.05, y, y+.09, -2.005, wall.uv(0, 0, .2, .2))
        if abs(z) > 3:
            k.box(-1.58, -1.36, 1.56, 2.5, z-.11, z+.11, yellow.uv())
            if not far:
                solid("guard%d" % i, -1.58, -1.36, 1.56, 2.5, z-.11, z+.11)
                k.box(-1.59, -1.35, 2.21, 2.35, z-.12, z+.12, rubber.uv())


def signal(s, k, far):
    metal = patch(s, "galvanised", "#989991")
    black = patch(s, "backplate", "#21282b")
    plate = patch(s, "number", CREAM, 80, 40, .5, .25)
    plate.letters("U 7", .25, .05, .15, IRON, serif=False)
    head = patch(s, "aspect", "#22272b", 96, 184, .72, 1.38)
    for y, col in ((.26, "#ff3a20"), (.69, "#534131"), (1.12, "#20413b")):
        for radius, colour in ((.205, "#68706c"), (.19, "#101419"), (.146, col)):
            head.fill(colour, head.oval(.36, y, radius, radius))
        head.light(head.oval(.32, y+.05, .072, .026), alpha=.38)
    k.box(-.37, .37, 0, .36, -.37, .37, metal.uv())
    k.box(-.09, .09, .36, 5.4, -.09, .09, metal.uv())
    k.box(-.36, .36, 4.12, 5.5, .09, .32, black.uv(), uvs={"S": head.uv()})
    k.box(-.25, .25, 3.64, 3.89, .09, .13, black.uv(), uvs={"S": plate.uv()})
    if not far:
        solid("foot", -.37, .37, 0, .36, -.37, .37)
        solid("mast", -.09, .09, .36, 5.4, -.09, .09)
        solid("head", -.36, .36, 4.12, 5.5, .09, .32)
        for y in (4.38, 4.81, 5.24):
            k.box(-.2, .2, y+.16, y+.2, .32, .62, black.uv())
            for x in (-.2, .17):
                k.box(x, x+.03, y+.01, y+.16, .32, .58, black.uv())
        for x in (-.2, .16):
            k.box(x, x+.04, .36, 4.36, -.29, -.25, metal.uv())
        for i in range(12):
            y = .6+i*.33
            k.box(-.16, .16, y, y+.032, -.29, -.25, metal.uv(), "NSUD")
        k.box(-.2, .2, 4.31, 4.36, -.25, -.09, metal.uv())
    return head


def build(piece, size):
    name = PREFIX + piece.__name__
    for far in (False, True):
        oc.reset()
        model = name + ("_far" if far else "")
        png = os.path.join(ART, "data", model + "_sheet.png")
        k = op.Skin(op.Sheet(size, size, ss=2, seed=105))
        lens = piece(k.sheet, k, far)
        shrink = 2 if far else 1
        k.sheet.save(png, shrink=shrink)
        k.bake(strength=.42, ground=(.88, .8), inset=.06)
        obj = k.make(model, png)
        if lens:
            k.sheet.base = op.rgb("#000000")
            for r in k.sheet.pieces:
                r.fill("#000000")
            lens.fill("#fa240e", lens.oval(.36, .26, .143, .143))
            night = png.replace("_sheet", "_night")
            k.sheet.save(night, shrink=shrink, colours=0)
            tree = obj.active_material.node_tree
            tex = tree.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(night)
            bsdf = tree.nodes["Principled BSDF"]
            tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1
        record = op.export_painted(model, os.path.dirname(ART), __doc__)
        assert record["triangles_drawn"] <= (100 if far else 300)
        assert record["surfaces_drawn"] == 1


for maker, pixels in ((track, 256), (buffer, 256), (platform, 512), (dock, 512), (signal, 256)):
    build(maker, pixels)

