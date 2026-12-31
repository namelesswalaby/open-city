"""NAM-103. python3 art/build.py west_ox_bridge

Godot metres. Tile 16 spans along X between -8450 and -8050 at y=29.2,
z=7950. Seat piers at joins, origins on the road. Ramp centre origin is
at HIGH road level, high edge at local -12.5, low edge 1.2 down. Turn
180 degrees for the west bank. Lamp on the south walk at z=8.45, y=.16,
arm facing -Z. Turn for north. No map placement in this maker.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bpy
import numpy as np
import oc_build as oc
import oc_painter as paint


def patch(sheet, name, pixels, size, colour):
    r = sheet.place(*pixels, *size, name=name)
    r.fill(colour)
    r.mottle(.34, .41, .13)
    return r


def roadway():
    s = paint.Sheet(1024, 512, ss=2, seed=103)
    r = patch(s, "blacktop", (576, 320), (25, 14), "#575554")
    r.mottle(3, 1, .15)
    for lane in (1.75, 5.25, 8.75, 12.25):
        for track in (lane - .8, lane + .8):
            r.shade(r.box(0, track - .21, 25, track + .21, .25), "#29262a", .28)
    r.fill("#414043", r.poly([(6, 2), (8, 1.8), (8.4, 3), (6.3, 3.16)]), .8)
    for y in (.2, 13.8, 6.85, 7.15):
        r.fill("#dfa736" if 6 < y < 8 else "#e1dbc2", r.box(0, y-.075, 25, y+.075))
    for y in (3.5, 10.5):
        for x in (4.75, 17.25):
            r.fill("#efe6cc", r.box(x, y-.085, x+3, y+.085))
    for x in (.055, 24.945):
        r.fill("#343237", r.box(x-.055, 0, x+.055, 14))
    r.mottle(.068, .07, .38, warm=False)

    w = patch(s, "walk", (768, 64), (25, 2), "#b6aa93")
    for x in range(11):
        w.raised(x*2.5, 0, x*2.5+.05, 2, .03, sunk=True)
        w.fill("#72685c", w.box(x*2.5, 0, x*2.5+.04, 2))
    w.shade(w.box(0, 1.66, 25, 2, .15), alpha=.55)
    w.fill("#dec072", w.box(0, .035, 25, .14), .8)
    for x in (1.5, 22.8):
        w.fill("#5a5045", w.box(x, .21, x+.55, .55))
        for i in range(7):
            w.fill("#24252a", w.box(x+.04+i*.07, .24, x+.08+i*.07, .52))
    w.mottle(.07, .08, .22)

    g = patch(s, "riveted web", (768, 40), (25, 1.25), "#436260")
    for y in (.08, 1.17):
        g.fill("#293b3d", g.box(0, y-.06, 25, y+.06))
    for x in range(1, 25, 2):
        g.fill("#587471", g.box(x-.11, 0, x+.11, 1.25))
        g.raised(x-.11, 0, x+.11, 1.25, .04)
        for y in (.2, .34, .9, 1.05):
            g.fill("#292e2c", g.oval(x, y, .045, .045))
        g.drip(x, 1.22, .85, .14, "#a94c25", .92)
    c = patch(s, "precast", (360, 48), (5, .68), "#ab9e85")
    c.shade(c.box(0, 0, 5, .12, .12), alpha=.53)
    for x in (.12, 2.37, 2.62, 4.88):
        c.drip(x, .68, .57, .08, "#923e1e", .74)
        c.fill("#665647", c.oval(x, .48, .026, .026))
    c.fill("#635851", c.box(2.48, 0, 2.52, .68))
    steel = patch(s, "rail", (352, 24), (5, .22), "#466865")
    steel.fill("#a5a68b", steel.box(0, .18, 5, .22))
    steel.fill("#733c26", steel.box(0, 0, 5, .034))
    for x in (.24, 4.76):
        steel.fill("#f6b744", steel.box(x-.09, .05, x+.09, .17))
    return s, (r, w, g, c, steel)


def deck(k, col, parts, far, ramp):
    road, walk, girder, stone, rail = [p.uv() for p in parts]
    a, b = -12.5, 12.5
    k.box(a, b, -.36, 0, -9, 9, stone, sides="NSD")
    k.up(a, b, -7, 7, 0, road)
    k.box(a, b, -1.6, -.36, -8, 8, girder, sides="NSD", tint=.88)
    col.box(a, b, -.36, 0, -9, 9, stone, sides="NSUD")
    col.box(a, b, -1.6, -.36, -8, 8, stone, sides="NSD")
    for sign in (-1, 1):
        outer = sign * 9
        lo, hi = sorted((sign*7, outer))
        top = walk if sign < 0 else (walk[0], walk[3], walk[2], walk[1])
        k.box(a, b, 0, .16, lo, hi, stone, sides="NSU", uvs={"U": top})
        col.box(a, b, 0, .16, lo, hi, stone, sides="NSU")
        lo, hi = sorted((sign*8.7, outer))
        col.box(a, b, .16, 1.32, lo, hi, stone, sides="NSU")
        count = 1 if far else 5
        for i in range(count):
            x = a + i*25/count
            k.box(x, x+25/count, .16, .84, lo, hi, stone, sides="NSU")
        z = sign*8.85
        for i in range(4 if far else 9):
            x = a + .25 + i*(6.25 if far else 25/9)
            k.box(x-.07, x+.07, .84, 1.18, z-.07, z+.07, rail,
                  sides="NS" if far else "NSEW")
        k.box(a, b, 1.18, 1.32, z-.1, z+.1, rail, sides="NSUD")
        if not far:
            k.box(a, b, 1, 1.065, z-.08, z+.08, rail, sides="NSUD")
            k.box(a, b, -1.6, -1.47, sign*8-.16, sign*8+.16, rail, sides="NSUD")
        if ramp:
            for skin in (k, col):
                skin.east(lo, hi, .16, 1.32, b, stone)
    if ramp:
        for skin in (k, col):
            skin.east(-9, 9, -.36, 0, b, stone)
            skin.east(-8, 8, -1.6, -.36, b, girder)
            for pts, *_ in skin.quads:
                pts[:] = [(x, y-.048*(x-a), z) for x, y, z in pts]


def concrete():
    s = paint.Sheet(256, 512, ss=2, seed=104)
    r = patch(s, "flood marks", (72, 472), (4.4, 29.6), "#a69980")
    for i in range(1, 16):
        r.fill("#695d50", r.box(0, 1.85*i, 4.4, 1.85*i+.045))
        for x in (.48, 3.92):
            r.fill("#594f43", r.oval(x, 1.85*i-.24, .06, .06))
    for x in (.25, .51, 2.86, 3.92):
        r.drip(x, 29.6, 8+x, .32, "#834221", .82)
    for y, colour in [(6, "#706650"), (4.7, "#544d3e"), (3.85, "#3c433b")]:
        r.fill(colour, r.box(0, 0, 4.4, y, .16), .67)
    r.mottle(.09, .13, .19)
    cap = patch(s, "cap", (144, 32), (8, 1.8), "#837969")
    cap.shade(cap.box(0, 1.55, 8, 1.8), alpha=.65)
    for x in (.4, 2, 5.7, 7.5):
        cap.drip(x, 1.8, 1.6, .17)
    return s, (r, cap)


def pier(k, col, parts, far):
    shaft, stone = [p.uv() for p in parts]
    for skin in (k, col):
        skin.box(-2.9, 2.9, -36, -33, -8.6, 8.6, stone, tint=.65)
        skin.box(-1.95, 1.95, -3.4, -1.6, -8.15, 8.15, stone)
        for z in (-5, 5):
            skin.box(-1.55, 1.55, -33, -3.4, z-2.2, z+2.2, shaft, sides="NSEW")
            if not far:
                skin.box(-1.76, 1.76, -4.3, -3.4, z-2.6, z+2.6, stone, sides="NSEWD")
                skin.box(-1.86, 1.86, -33, -31, z-2.6, z+2.6, stone, sides="NSEWU", tint=.7)


def sodium():
    s = paint.Sheet(128, 256, ss=2, seed=105)
    post = patch(s, "pole", (24, 224), (.5, 6), "#677a74")
    post.fill("#b8ad8c", post.box(.04, 0, .12, 6), .48)
    base = patch(s, "collar", (64, 72), (.48, .55), "#35494a")
    for y in (.29, .42):
        base.fill("#efb343", base.box(0, y, .48, y+.068))
    glass = patch(s, "lens", (48, 96), (.42, .86), "#ffbe66")
    glass.light(glass.oval(.21, .43, .16, .39, .26), alpha=.9)
    return s, (post, base, glass)


def lamp(k, col, parts, far):
    pole, base, lens = [p.uv() for p in parts]
    for skin in (k, col):
        skin.box(-.24, .24, 0, .55, -.24, .24, base)
        skin.box(-.085, .085, .55, 6.58, -.085, .085, pole, sides="NSEWU")
        skin.box(-.065, .065, 6.42, 6.56, -2.45, 0, pole)
        skin.box(-.26, .26, 6.21, 6.53, -3.25, -2.31, base)
        skin.box(-.21, .21, 6.1, 6.21, -3.2, -2.34, lens, sides="NSEWD")
    if not far:
        k.box(-.105, .105, 5.61, 5.85, -.105, .105, base)
        start = len(k.quads)
        k.box(-.04, .04, 5.7, 5.79, -1.65, 0, pole)
        for pts, *_ in k.quads[start:]:
            pts[:] = [(x, y-.46*z, z) for x, y, z in pts]


def night(obj, path, sheet, lens, shrink):
    pixels = np.zeros((sheet.h, sheet.w, 3), dtype=np.uint8)
    x, y, w, h = lens.rect
    pixels[y-4:y+h+4, x-4:x+w+4] = (255, 159, 54)
    paint.write_png(path, pixels[::shrink, ::shrink])
    tree = obj.data.materials[0].node_tree
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(path)
    bsdf = tree.nodes.get("Principled BSDF")
    tree.links.new(node.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.0


def build(part, sheet, pieces, make):
    for far in (False, True):
        oc.reset()
        name = "west_ox_bridge_" + part + ("_far" if far else "")
        stem = os.path.join(HERE, "data", name)
        png = stem + "_sheet.png"
        shrink = 2 if far else 1
        sheet.save(png, shrink=shrink)
        k, solid = paint.Skin(sheet), paint.Skin(sheet)
        if make is deck:
            deck(k, solid, pieces, far, part == "ramp")
        else:
            make(k, solid, pieces, far)
        k.bake(ground=(1, 1), strength=.42, inset=.22)
        obj = k.make(name, png)
        if make is lamp:
            night(obj, stem + "_night.png", sheet, pieces[-1], shrink)
        if not far:
            # Use the same sheared corners for collision as for the ramp paint.
            solid.bake(rays=1, ground=(1, 1))
            collider = solid.make(name + "-colonly", png)
            collider.data.materials.clear()
        record = paint.export_painted(name, ROOT, __doc__)
        assert record["surfaces_drawn"] == 1
        assert record["triangles_drawn"] <= (100 if far else 300)


if __name__ == "__main__":
    for part in ("span", "ramp"):
        build(part, *roadway(), deck)
    build("pier", *concrete(), pier)
    build("lamp", *sodium(), lamp)
