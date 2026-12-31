"""python3 art/build.py oxgate_walk_lamps

Oxgate municipal walk lights. Game axes, metres, +Z toward the path.
The anchor is the mounting surface. Both distances keep the lamp surface
and use the prismatic glass painting itself as the night texture.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))

import numpy as np
import oc_build as oc
import oc_painter as op

NAME = "oxgate_walk_lamps"
PNG = os.path.join(HERE, "data", NAME + "_sheet.png")


def paint():
    sheet = op.Sheet(128, 128, seed=119)
    pieces = {}
    for key, colour in (("iron", "#42635f"), ("band", "#31504f"), ("plate", "#476c68")):
        r = pieces[key] = sheet.place(48, 48, 1, 1, name=key)
        r.fill(colour)
        r.light(np.exp(-((r.X - .15) / .15)**2), "#add2bd", .28)
        r.shade((1 - r.Y)**4, "#202428", .55)
        r.raised(0, 0, 1, 1, .028, dark="#101b20")
        if key == "band":
            r.fill("#d3974d", r.box(0, .22, 1, .4))
            r.fill("#ffeab7", r.box(0, .38, 1, .43))
        if key == "plate":
            r.raised(.07, .06, .93, .94, .028, sunk=True)
            for x in (.17, .83):
                for y in (.17, .83):
                    r.drip(x, y, .34, .06, "#853e22", .9)
                    r.fill("#172425", r.oval(x, y, .061, .061))
                    r.fill("#b3ad92", r.oval(x, y + .015, .037, .033))
        chips = r.noise(.063, .04) + .4 * (1 - r.Y)**8
        r.fill("#a25830", chips > .85, .88)
        r.mottle(.08, .1, .10)

    r = pieces["glass"] = sheet.place(48, 48, 1, 1, name="fluted glass")
    r.fill("#d69249")
    r.fill("#fff3ca", r.oval(.5, .47, .55, .68, .72))
    r.shade((1 + np.cos(20 * np.pi * r.X)) * .5, "#b46727", .23)
    r.raised(0, 0, 1, 1, .046, sunk=True)
    r.mottle(.06, .06, .03)
    sheet.save(PNG, colours=96)
    return sheet, {key: r.uv() for key, r in pieces.items()}


def model(kind, far):
    k = op.Skin(SHEET)
    hits = []

    def body(bottom, top, width, depth, finish="iron", z=0, sides="SNEWUD"):
        k.box(-width/2, width/2, bottom, top, z-depth/2, z+depth/2, UV[finish],
              sides=sides, role="lamp" if finish == "glass" else "painted")

    def taper(bottom, top, base, crown, finish, guards=False):
        def ring(y, size):
            w, d = size
            return [(x*w/2, y, s*d/2) for x, s in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        a, b = ring(bottom, base), ring(top, crown)
        for i in range(4):
            # Split the casting and glass at the seam, with no overlapping faces.
            def edge(row, t):
                return tuple(u + (v-u)*t for u, v in zip(row[i-1], row[i]))
            strips = ((0, .075, "iron"), (.075, .925, finish), (.925, 1, "iron"))
            for left, right, key in strips if guards else ((0, 1, finish),):
                k.quad((edge(a, left), edge(a, right), edge(b, right), edge(b, left)),
                       UV[key], role="lamp" if key == "glass" else "painted")

    if kind in ("railing", "post"):
        post = kind == "post"
        h = .81 if post else .18
        shaft = .14 if post else .085
        body(0, h, shaft, shaft, sides="SNEW")
        if not far:
            body(0, .055, .24, .18 if post else .105, "band", sides="SNEWU")
            body(h-.055, h, .235, .235, "band")
        taper(h, h+.21, (.20, .20), (.282, .282), "glass", guards=not far)
        if far:
            k.down(-.10, .10, -.10, .10, h, UV["iron"])
        body(h+.21, h+.26, .34, .34, "band", sides="SNEWUD" if far else "SNEWD")
        if not far:
            taper(h+.26, h+.33, (.34, .34), (.105, .105), "iron")
            k.up(-.0525, .0525, -.0525, .0525, h+.33, UV["iron"])
        hits = [((0, h/2, 0), (shaft, h, shaft)), ((0, h+.135, 0), (.28, .27, .28))]
    elif kind == "wall":
        body(-.22, .22, .32, .045, "plate", .0225, "SEWUD")
        body(-.14, .105, .225, .12, "glass", .105, "SEWD")
        body(.105, .17, .30, .21, "band", .105, "SEWUD")
        if not far:
            for y in (-.10, -.035, .03):
                body(y, y+.013, .25, .026, "iron", .17)
            body(-.17, -.14, .25, .14, "band", .115)
        hits = [((0, 0, .0875), (.29, .42, .175))]
    elif kind == "handrail":
        body(-.048, 0, .54, .072, "band", sides="SNEWU")
        body(-.081, -.048, .54 if far else .46, .072, "glass", sides="SNEWD")
        if not far:
            for x in (-.25, .25):
                k.box(x-.02, x+.02, -.089, -.048, -.04, .04, UV["plate"])
        hits = [((0, -.04, 0), (.54, .08, .072))]
    else:
        if not far:
            body(-.055, 0, .22, .19, "plate", sides="SNEWD")
        body(-.44, 0, .054, .054, sides="SNEW")
        taper(-.64 if far else -.59, -.44, (.68, .40), (.18, .15), "iron")
        k.up(-.09, .09, -.075, .075, -.44, UV["plate"])
        if far:
            k.down(-.34, .34, -.20, .20, -.64, UV["iron"])
        else:
            body(-.64, -.59, .68, .40, "band", sides="SNEWD")
        taper(-.76, -.64, (.40, .20), (.56, .32), "glass")
        k.down(-.20, .20, -.10, .10, -.76, UV["glass"], role="lamp")
        hits = [((0, -.22, 0), (.054, .44, .054)), ((0, -.60, 0), (.60, .32, .36))]
    k.bake(reach=.16, ground=(1, 1), inset=.005, strength=.45)
    return k, hits


def build(kind, anchor, far):
    oc.reset()
    name = NAME + "_" + kind + ("_far" if far else "")
    skin, hits = model(kind, far)
    obj = skin.make(name, PNG)
    tree = obj.data.materials["lamp"].node_tree
    shader = tree.nodes.get("Principled BSDF")
    tree.links.new(shader.inputs["Base Color"].links[0].from_socket, shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1
    if not far:
        solid = oc.Part(name + "-colonly", (0, 0, 0))
        blank = oc.mat("solid", "#808080")
        for (x, y, z), (w, h, d) in hits:
            solid.box((x, -z, y), (w, d, h), blank)
        solid.finish()
        solid.obj.data.materials.clear()
        solid.obj.parent = obj
    op.export_painted(name, ROOT, anchor + " +Z faces the path. Night material: lamp.")


SHEET, UV = paint()
for kind, anchor in {
    "railing": "Bridge lantern, centered on top of the railing.",
    "post": "Short bridge lantern, origin at the deck.",
    "wall": "Stair bulkhead, origin at the center of the backplate against the wall.",
    "handrail": "Stair strip, center of the rail underside, local X along the rail.",
    "hanging": "Viaduct pendant, origin at the ceiling."
}.items():
    for far in (False, True):
        build(kind, anchor, far)
