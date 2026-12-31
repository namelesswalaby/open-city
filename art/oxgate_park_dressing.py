"""Water Street landing and walk. Build all six with python3 art/build.py oxgate_park_dressing.

Game metres, +Z faces the view. Dock origin is the walking surface, repeat every
4 m along Z. All other origins sit on the path. Slide runs toward +X.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]

import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
from oxgate_picnic_table_painted import beam

PREFIX = "oxgate_park_dressing_"


def paint(piece):
    s = op.Sheet(256, 256, seed=107)
    parts = {}

    def patch(key, color, w=48, h=32):
        r = parts[key] = s.place(w, h, 1, 1, name=key)
        r.fill(color)
        r.mottle(.12, .08, .09)
        r.light(r.box(0, .94, 1, 1), "#ffe9c0", .24)
        r.shade(r.box(0, 0, 1, .08), "#31252a", .32)
        return r

    if piece == "flower_bed":
        r = patch("brick", "#9c513b", 192, 40)
        r.blocks("#a15840", .14, .5, .014, "#c5ac8d", vary=.12)
        patch("cap", "#d3b992")
        for key, color in (("gold", "#ffc44a"), ("scarlet", "#ed553b")):
            r = patch(key, "#394c2b", 96, 80)
            for i in range(68):
                x, y = s.rng.random(2)
                r.fill(s.rng.choice(["#88973d", "#577637", "#a0ad53"]), r.oval(x, y, .09, .045))
            for i in range(11):
                x, y = s.rng.uniform(.07, .93, 2)
                r.shade(r.oval(x, y-.03, .11, .1), "#241223", .75)
                for a in np.arange(5)*np.pi*.4:
                    r.fill(color, r.oval(x+.05*np.cos(a), y+.05*np.sin(a), .041, .041))
                r.fill("#75341b", r.oval(x, y, .032, .032))
                r.light(r.oval(x, y+.016, .018, .013), "#ffdc70")
        return s, parts

    r = patch("iron", "#205453", 64, 64)
    r.shade(r.noise(.18, .035) > .73, "#172927", .55)
    r.fill("#b97745", (r.noise(.07, .11) > .68) * (r.Y < .18))
    patch("brass", "#dfa647")
    if piece == "lamp":
        r = patch("glass", "#e5bb74", 100, 128)
        r.light(r.oval(.5, .48, .47, .57, .8), "#fff5cb", .95)
        for x in (.04, .96):
            r.fill("#203c38", r.box(x-.04, 0, x+.04, 1))
        for y in (.14, .86):
            r.fill("#483933", r.box(0, y-.016, 1, y+.016))
        op.glows(r, .08, .16, .92, .84)
    elif piece == "slide":
        r = patch("chute", "#7d969e", 176, 80)
        r.light(r.box(0, .17, 1, .83, .16), "#dae4df", .74)
        r.light(r.noise(.65, .018) > .63, "#fff8db", .36)
        patch("rail", "#cc482d", 128, 32)
    else:
        patch("edge", "#785038", 80, 24)
        dock = piece == "dock"
        r = patch("boards", "#443328", 160, 144 if dock else 72)
        count = 12 if dock else 5
        for i in range(count):
            y = i/count
            mask = r.box(0, y+.004, 1, y+1/count-.004)
            r.fill("#c49c68" if i == 2 else ("#91816b" if dock else "#ab693b"), mask)
            r.shade(mask*(r.noise(.32, .014) < .38), "#432719", .33)
            r.light(r.box(0, y+.005, 1, y+.013), "#ffe0a7", .55)
            for x in ((.09, .91) if dock else (.16, .84)):
                cy = y+.5/count
                r.fill("#432f27", r.oval(x, cy, .014, .018))
                r.fill("#c3b9a6", r.oval(x, cy+.004, .009, .012))
        r.light(r.oval(.51, .5, .37, .45, .6), "#f4d6ab", .22)
        if piece == "bench":
            r = patch("plaque", "#214b48", 144, 32)
            r.letters("WEND WALK", .5, .23, .54, "#f6cc81", squeeze=.22, thick=.035, gap=.05, serif=False)
        elif dock:
            r = patch("pile", "#765843", 40, 88)
            r.shade(r.box(0, 0, 1, .52, .04), "#263b30", .85)
            r.fill("#f2d994", r.box(0, .86, 1, .94))
        else:
            ring = r.oval(.68, .45, .037, .095) - r.oval(.68, .45, .03, .077)
            r.shade(ring, "#442719", .54)
    return s, parts


def model(piece, sheet, parts, far):
    k = op.Skin(sheet)
    solid = []
    uv = {key: r.uv() for key, r in parts.items()}

    def box(key, x, y, z, w, h, d, top=None, collide=True, sides="NSEWUD"):
        start = len(k.quads)
        k.box(x-w/2, x+w/2, y, y+h, z-d/2, z+d/2, uv[key], sides,
              uvs={"U": uv[top]} if top else None)
        if collide:
            solid.extend(k.quads[start:])

    def bar(key, a, b, w, h, collide=True):
        start = len(k.quads)
        beam(k, a, b, w, h, uv[key], caps=not far)
        if collide:
            solid.extend(k.quads[start:])

    if piece == "dock":
        for z in (-1, 1):
            box("edge", 0, -.14, z, 2.4, .14, 2, "boards")
        for sign in (-1, 1):
            x = sign*1.29
            for z in (-1.55, 1.55):
                box("pile", x, -1.85, z, .19, 2.44, .19)
                if not far:
                    box("iron", x, .59, z, .21, .045, .21)
            box("edge", sign*.98, -.32, 0, .16, .18, 4)
            if not far:
                box("iron", sign*1.1, 0, 0, .09, .11, .12, collide=False)
                box("brass", sign*1.1, .11, 0, .1, .05, .38, collide=False)
    elif piece == "picnic_table":
        box("edge", 0, .73, 0, 2.1, .07, .8, "boards")
        for sign in (-1, 1):
            box("edge", 0, .41, sign*.68, 2.1, .07, .32, "boards")
            x = .71*sign
            box("iron", x, .33, 0, .09, .08, 1.58)
            for side in (-1, 1):
                bar("iron", (x, .021, side*.61), (x, .73, side*.23), .09, .09)
            if not far:
                bar("iron", (x, .37, 0), (x*.26, .73, 0), .07, .07)
                box("brass", x, .65, 0, .1, .08, .78)
    elif piece == "bench":
        box("edge", 0, .39, 0, 1.86, .07, .49, "boards")
        for sign in (-1, 1):
            x = .64*sign
            box("iron", x, 0, 0, .09, .39, .42)
            box("iron", x, .46, -.21, .08, .52, .07)
            if not far:
                box("iron", x, .46, .15, .055, .19, .055)
                box("iron", x, .65, 0, .072, .045, .43)
                box("brass", x, .64, .22, .075, .056, .04)
        box("boards", 0, .71, -.14, 1.86, .29, .07)
        if not far:
            box("plaque", 0, .794, -.096, .5, .12, .02, collide=False)
    elif piece == "slide":
        box("rail", -.85, 1.04, 0, .62, .08, .68, sides="NSEWU" if far else "NSEWUD")
        bar("chute", (-.55, 1.08, 0), (1.05, .24, 0), .56, .08)
        box("chute", 1.23, .2, 0, .4, .08, .56)
        for sign in (-1, 1):
            z = sign*.31
            bar("rail", (-.56, 1.14, z), (1.08, .28, z), .065, .18)
            box("iron", 1.12, 0, z*.75, .09, .2, .08, sides="EW" if far else "NSEWUD")
            box("iron", -1.12, 0, z, .075, 1.55, .075)
            if not far:
                box("iron", -.59, 0, z, .07, 1.55, .07)
                box("brass", -.85, 1.55, z, .61, .07, .08)
        for y in (.25, .51, .77):
            box("brass", -1.12, y, 0, .09, .06, .56, sides="EWU" if far else "NSEWUD")
    elif piece == "lamp":
        # Square castings flare out under the four panes, then a hipped copper hood.
        def casting(key, y, height, bottom, top):
            def ring(level, width):
                a = width/2
                return [(-a, level, a), (a, level, a), (a, level, -a), (-a, level, -a)]
            low, high = ring(y, bottom), ring(y+height, top)
            for i in range(4):
                k.quad([low[i-1], low[i], high[i], high[i-1]], uv[key])
            k.up(-top/2, top/2, -top/2, top/2, y+height, uv[key])
            k.down(-bottom/2, bottom/2, -bottom/2, bottom/2, y, uv[key])
        box("iron", 0, 0, 0, .32, .42, .32)
        box("iron", 0, .42, 0, .115, 2.53, .115)
        head = len(k.quads)
        casting("iron", 2.95, .16, .15, .39)
        casting("glass", 3.11, .49, .36, .48)
        casting("iron", 3.6, .21, .65, .12)
        solid.extend(k.quads[head:])
        if not far:
            for y, width in ((.42, .26), (2.89, .18), (3.06, .42), (3.59, .58)):
                box("brass", 0, y, 0, width, .05, width, collide=False)
            box("brass", 0, 3.81, 0, .08, .12, .08, collide=False)
    else:
        box("brick", 0, 0, 0, 2.38, .28, 1.08)
        box("cap", 0, .28, 0, 2.46, .07, 1.16)
        for row in (-1, 1):
            count = 3 if far else 6
            for i in range(count):
                w = 2.26/count
                x = (i+.5-count/2)*w
                key = "gold" if (x*row > 0) else "scarlet"
                h = .28 if far else .19+.055*((i+row)%4)
                # Uneven crowns above a continuous skirt of leaves.
                def crown(y, scale):
                    return [(x+dx*w*scale, y, row*.24+dz*.48*scale)
                            for dx, dz in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
                low = crown(.35, 1.05)
                high = crown(.35+h, .68 if far else .56+.07*(i%3))
                for j in range(4):
                    k.quad([low[j-1], low[j], high[j], high[j-1]], uv[key])
                k.quad(high, uv[key])
    k.bake(strength=.42, inset=.5, ground=(.85, 1.2))
    return k, solid


def collision(quads):
    mesh = bpy.data.meshes.new("solid")
    vertices = [(x, -z, y) for points, *_ in quads for x, y, z in points]
    mesh.from_pydata(vertices, [], [tuple(range(i, i+4)) for i in range(0, len(vertices), 4)])
    mesh.update()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("solid-colonly", mesh))


def lantern(obj, sheet, glass, path, shrink):
    # Leave the iron frame and both crossbars dark.
    mask = np.zeros((sheet.h, sheet.w, 3), dtype=np.uint8)
    u, bottom, right, top = map(round, glass.uv(.08, .16, .92, .84))
    mask[top:bottom, u:right] = (255, 188, 92)
    op.write_png(path, mask[::shrink, ::shrink])
    tree = obj.data.materials[0].node_tree
    image = tree.nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(path)
    shader = tree.nodes.get("Principled BSDF")
    tree.links.new(image.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1.0


def main():
    for piece in ("dock", "picnic_table", "bench", "lamp", "slide", "flower_bed"):
        sheet, parts = paint(piece)
        for far in (False, True):
            oc.reset()
            name = PREFIX + piece + ("_far" if far else "")
            base = os.path.join(HERE, "data", name)
            shrink = 4 if far else 1
            sheet.save(base + "_sheet.png", shrink=shrink)
            skin, solid = model(piece, sheet, parts, far)
            obj = skin.make(name, base + "_sheet.png")
            if piece == "lamp":
                lantern(obj, sheet, parts["glass"], base + "_night.png", shrink)
            if not far:
                collision(solid)
            rec = op.export_painted(name, os.path.dirname(HERE),
                                    "Oxgate, Wend walk. " + piece.replace("_", " ") +
                                    (", distant silhouette." if far else ", shaped solid."))
            assert rec["surfaces_drawn"] == 1 and rec["triangles_drawn"] <= (100 if far else 300)
            assert bool(rec["triangles_solid"]) != far


if __name__ == "__main__":
    main()
