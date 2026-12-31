"""NAM-112. python3 art/build.py west_ox_wall

Godot metres. Straight centres every 10 along Z, end centre 5.5 past last
straight. East (+X) faces patrols. Tower centre 2.5 east of wall, ladder
on east, deck at 7.2. Seat the separate beacon at roof level (9.6).
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op
import oc_shape as shape

BASE = "west_ox_wall"
DATA = os.path.join(HERE, "data", BASE)
DARK, GOLD = "#26333a", "#edb942"


def paint(sheet):
    pieces = {}

    def panel(name, w, h, width, height, color):
        r = sheet.place(w, h, width, height, name=name)
        pieces[name] = r
        r.fill(color)
        r.mottle(.35, .6, .055)
        return r

    r = panel("precast", 480, 280, 10, 5.8, "#b5b5a8")
    r.mottle(.055, .13, .075)
    r.shade(1 - op.ramp(r.Y + .4*r.noise(.4, .6), .2, 1.6), "#554c39", .68)
    for y in (.65, 2.35, 4.05, 5.76):
        r.fill("#59615f", r.box(0, y-.025, 10, y+.025))
        r.light(r.box(0, y-.065, 10, y-.025), alpha=.55)
    for x in (.5, 2.5, 4.5, 5.5, 7.5, 9.5):
        for y in (1, 2, 2.7, 3.7, 4.4, 5.4):
            r.light(r.oval(x, y-.03, .055, .055))
            r.fill("#535650", r.oval(x, y, .045, .045))
            r.drip(x, y, r.rng.uniform(.12, .65), .055, alpha=.32)
    for x in (0, 5, 10):
        r.shade(r.box(x-.24, 0, x+.24, 5.8, .2), DARK, .64)
        r.fill(DARK, r.box(x-.13, 0, x+.13, 5.8))
    r.fill("#495855", r.box(.18, 2.45, 4.82, 3.94))
    r.fill(GOLD, r.box(.18, 2.45, .38, 3.94))
    r.letters("KEEP CLEAR", 2.6, 2.96, .49, "#f3ecd4", serif=False, thin=.15, squeeze=.95)
    for i in range(6):
        x = 5.4 + i*.73
        r.fill(GOLD, r.line(x, .96, x+.38, 1.65, .21))
    r.mottle(.06, .08, .05)
    r.shade(op.ramp(r.Y, 5.35, 5.8), DARK, .62)

    r = panel("column", 40, 168, .4, 2, "#536369")
    for x in (.045, .355):
        r.light(r.box(x-.014, 0, x+.014, 2))
        for y in (.14, 1.86):
            r.fill(DARK, r.oval(x, y, .036, .036))
            r.fill("#bbc1b4", r.oval(x, y+.012, .022, .022))
    r.fill(GOLD, r.box(0, .32, .4, .45))
    r.fill("#e3e2cd", r.box(0, .49, .4, .53))
    for name, color in (("steel", "#46545a"), ("rail", GOLD), ("olive", "#737962"),
                        ("foot", "#999989"), ("grit", "#928065")):
        r = panel(name, 48, 48, 1, 1, color)
        r.mottle(.045, .06, .13)
    r = panel("basket", 112, 112, 1, 1, "#afa07c")
    r.mottle(.12, .21, .17)
    for i in range(9):
        x = i/8
        for a, b, c, d in ((x, 0, x, 1), (0, x, 1, x)):
            r.fill("#564f42", r.line(a, b, c, d, .016))
            r.light(r.line(a+.009, b+.009, c+.009, d+.009, .008))
    r.raised(0, 0, 1, 1, .045)
    r.shade(1-op.ramp(r.Y, 0, .25), DARK, .45)
    r = panel("LED", 96, 64, 1.5, 1, "#536877")
    for i in range(6):
        for j in range(4):
            r.fill("#d9f5ff", r.box(i/4+.025, j/4+.025, i/4+.225, j/4+.225))
    r = panel("lens", 48, 48, 1, 1, "#ef1119")
    for i in range(6):
        r.fill("#ff7862", r.box(0, i/6, 1, i/6+.045))
    return pieces


def model(sheet, pieces, piece, far):
    k = op.Skin(sheet)
    solid = []

    def box(bounds, finish="steel", sides="NSEWUD", hit=True, faces=None):
        uv = {side: pieces[key].uv() for side, key in (faces or {}).items()}
        k.box(*bounds, pieces[finish].uv(), sides=sides, uvs=uv)
        if hit:
            solid.append(bounds)

    if piece == "straight":
        box((-.36,.36, 0,5.8, -5,5), "precast", "EW")
        box((-.55,.55, 5.8,6, -5,5), sides="EWUD")
        if not far:
            for a, b in ((-5,-4.82), (-.18,.18), (4.82,5)):
                box((-.49,.49, 0,5.8, a,b), "column", "EW" + ("N" if a > -5 else "") + ("S" if b < 5 else ""))
            box((-.56,.56, 0,.56, -5,5), "foot", "EWU")
    elif piece == "end":
        box((-.63,.63, 0,5.8, -.5,.5), "column", "NSEW")
        box((-.7,.7, 5.8,6, -.5,.5))
        if not far:
            box((-.78,.78, 0,.8, -.5,.5), "foot", "NSEWU")
    elif piece == "tower":
        box((-1.85,1.85, 6.86,7.2, -1.85,1.85), "olive")
        box((-2,2, 9.38,9.6, -2,2), "olive")
        for x in (-1.37, 1.37):
            for z in (-1.37, 1.37):
                box((x-.13,x+.13, 0,6.86, z-.13,z+.13), "column", "NSEW")
                box((x-.07,x+.07, 7.2,9.38, z-.07,z+.07), "steel", "NSEW")
                if not far:
                    box((x-.3,x+.3, 0,.48, z-.3,z+.3), "foot", "NSEWU")
        if far:
            # Three two-sided rail silhouettes. Leave the approach open.
            for a,b in (((1.37,-1.37),(-1.37,-1.37)), ((-1.37,-1.37),(-1.37,1.37)),
                        ((-1.37,1.37),(1.37,1.37))):
                pts = [(x,y,z) for (x,z),y in ((a,8.2),(b,8.2),(b,8.31),(a,8.31))]
                k.quad(pts, pieces["rail"].uv())
                k.quad(pts[::-1], pieces["rail"].uv())
        else:
            # Paired diagonal steel straps on the two side frames.
            for side in (-1, 1):
                for x in (-1.37, 1.37):
                    z = side * (1.47 if x < 0 else 1.49)
                    pts = [(x-.09,.42,z), (x+.09,.42,z), (-x+.09,6.86,z), (-x-.09,6.86,z)]
                    k.quad(pts, pieces["steel"].uv())
                    k.quad(pts[::-1], pieces["steel"].uv())
            for y in (7.72, 8.24):
                for z in (-1.37,1.37):
                    box((-1.37,1.37, y,y+.07, z-.04,z+.04), "rail", "NSUD")
                for x, runs in ((-1.37,[(-1.37,1.37)]), (1.37,[(-1.37,-.52),(.52,1.37)])):
                    for a,b in runs:
                        box((x-.04,x+.04, y,y+.07, a,b), "rail", "EWUD")
            for z in (-.52,.52):
                box((1.32,1.42, 7.2,8.32, z-.04,z+.04), "steel", "NSEWU")
                box((1.89,1.97, 0,8.31, z-.04,z+.04), "rail", "NSEWU")
                box((1.42,1.89, 8.24,8.31, z-.04,z+.04), "rail", "NSUD")
            for i in range(1,24):
                y = .3*i
                box((1.9,1.96, y-.03,y+.03, -.49,.49), "steel", "EWUD", False)
            solid.append((1.9,1.96, 0,6.93, -.49,.49))
    elif piece == "flood":
        box((-.14,.14, 0,7.42, -.14,.14), "column", "NSEW")
        box((-.21,.21, 7.36,7.56, -1.52,1.52))
        for z in (-.78,.78):
            box((-.12,.28, 7.04,8, z-.69,z+.69), faces={"E":"LED"})
        if not far:
            box((-.46,.46, 0,.68, -.46,.46), "foot", "NSEWU")
            box((-.28,.28, .68,1.52, -.25,.25), "olive")
            for z in (-.78,.78):
                box((-.18,.42, 7.94,8, z-.72,z+.72), "olive", "NSEWD")
    elif piece == "strobe":
        box((-.29,.29, 0,.12, -.29,.29))
        box((-.07,.07, .12,.72, -.07,.07), "steel", "NSEW")
        box((-.22,.22, .72,1.14, -.22,.22), "lens", "NSEWD")
        box((-.24,.24, 1.14,1.2, -.24,.24))
        if not far:
            box((-.24,.24, .64,.75, -.24,.24))
    elif piece == "blast":
        for y, width in ((0,.94), (1,.57)):
            for i in range(4):
                box((-width,width, y,y+1, i-2,i-1), "basket",
                    "EWU" + ("N" if i == 0 else "S" if i == 3 else ""), False, {"U":"grit"})
                if not far:
                    box((-width-.02,width+.02, y+.93,y+.99, i-2,i-1), "olive", "EWUD", False)
            solid.append((-width,width, y,y+1, -2,2))
    k.bake(reach=1.2, strength=.45)
    return k, solid


def emission(obj, sheet, region, name, scale):
    rgb = np.zeros((sheet.h, sheet.w, 3), np.uint8)
    x,y,w,h = region.rect
    rgb[y:y+h,x:x+w] = (sheet.small()[y:y+h,x:x+w]*255).astype(np.uint8)
    path = os.path.join(HERE, "data", name + "_night.png")
    op.write_png(path, rgb.reshape(sheet.h//scale,scale,sheet.w//scale,scale,3).mean((1,3)).astype(np.uint8))
    tree = obj.active_material.node_tree
    lamp = tree.nodes.new("ShaderNodeTexImage")
    lamp.image = bpy.data.images.load(path)
    shader = tree.nodes["Principled BSDF"]
    tree.links.new(lamp.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1.0


sheet = op.Sheet(512, 512, ss=2, seed=112)
pieces = paint(sheet)
for far in (False, True):
    suffix = "_far" if far else ""
    scale = 4 if far else 1
    png = DATA + suffix + "_sheet.png"
    sheet.save(png, shrink=scale)
    for piece in ("straight", "end", "tower", "flood", "strobe", "blast"):
        name = BASE + "_" + piece + suffix
        oc.reset()
        skin, boxes = model(sheet, pieces, piece, far)
        obj = skin.make(name, png)
        if piece in ("flood", "strobe"):
            emission(obj, sheet, pieces["LED" if piece == "flood" else "lens"], name, scale)
        if not far:
            op.borrow_solid(shape.own_solid(name, boxes), name).name = "solid-colonly"
        rec = op.export_painted(name, ROOT, __doc__)
        assert rec["surfaces_drawn"] == 1
        assert rec["triangles_drawn"] <= (100 if far else 600 if piece == "tower" else 300)
