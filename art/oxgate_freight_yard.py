"""NAM-116. python3 art/build.py oxgate_freight_yard

Ground origins, south (+Z) fronts. The carrier's split rail arrow also marks its
returnable cases. Set OC_YARD_PREVIEW=1 to render the exported near set.
"""
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op

PREFIX = "oxgate_freight_yard_"
INK, CREAM, GOLD, RED = "#183c3b", "#ffedc7", "#efac37", "#a5432e"


def patch(k, name, color, w, h, ppm=128):
    r = k.sheet.place(round(w * ppm), round(h * ppm), w, h, name=name)
    r.fill(color)
    r.mottle(.13, .22, .09)
    r.mottle(.015, .013, .055)
    return r


def wear(r, color, count):
    for _ in range(count):
        x, y = r.rng.random(2) * [r.mw, r.mh]
        r.fill(color, r.oval(x, y, r.rng.uniform(.008, .046), .007), .65)
    r.shade(1 - op.ramp(r.Y, 0, r.mh * .24), "#492b1a", .35)


def arrow(r, x, y, size, color):
    for dy in (-.16, .05):
        r.fill(color, r.box(x, y + dy * size, x + .62 * size, y + (.11 + dy) * size))
    r.fill(color, r.poly([(x + a * size, y + b * size) for a, b in
                          ((.42, .4), (.65, .4), (1, 0), (.65, -.4), (.42, -.4), (.76, 0))]))


def sign(k, far):
    r = patch(k, "enamel", INK, 3.6, 1.2, 122)
    steel = patch(k, "iron", "#444941", .2, 1.5)
    wear(steel, RED, 38)
    r.fill(CREAM, r.box(.035, .035, 3.565, 1.165))
    r.fill(INK, r.box(.06, .06, 3.54, 1.14))
    r.fill(RED, r.box(.07, .07, 3.53, .37))
    arrow(r, .16, .75, .76, GOLD)
    r.letters("OXBEND", 2.22, .525, .455, CREAM, shade="#0c2022")
    r.letters("FREIGHT", 1.8, .135, .17, CREAM, serif=False, gap=.55, thin=.14)
    for x in (.12, 3.48):
        for y in (.13, 1.07):
            r.drip(x, y, .28, .038, "#793217", .8)
            r.fill("#282925", r.oval(x, y, .024, .024))
            r.fill("#b1ae96", r.oval(x, y + .006, .014, .014))
    wear(r, "#bb9877", 92)
    k.box(-1.8, 1.8, 1.4, 2.6 if far else 2.56, -.08, .08, steel.uv(), uvs={"S": r.uv(), "N": r.uv()})
    for x in (-1.35, 1.35):
        k.box(x-.065, x+.065, 0, 1.4, -.065, .065, steel.uv())
        if not far:
            k.box(x-.16, x+.16, 0, .19, -.16, .16, steel.uv())
    if not far:
        k.box(-1.84, 1.84, 2.56, 2.6, -.12, .12, steel.uv(), sides="SNWEDU")


def timber(k, name, color, w, h):
    r = patch(k, name, color, w, h, 160)
    r.mottle(.35, .009, .17)
    for y in np.arange(0, h, .14):
        r.fill("#4b3224", r.box(0, y, w, y+.009))
        r.light(r.box(0, y+.009, w, y+.016), alpha=.36)
        for x in (.044, w-.044):
            r.fill("#473a2f", r.oval(x, y+.06, .01, .01))
    wear(r, "#f4c892", 25)
    return r


def pallets(k, far):
    deck = timber(k, "deck", "#c59a65", 1.2, 1)
    edge = timber(k, "stringers", "#a47149", 1.2, .14)
    face = patch(k, "fork pockets", "#482f20", 1.2, .16, 96)
    for y in (0, .13):
        face.fill("#c38d57", face.box(0, y, 1.2, y+.03))
    for x in (0, .55, 1.1):
        face.fill("#91633e", face.box(x, .03, x+.1, .13))
    for i, x in enumerate((0, -.028, .016, .01, -.04)):
        a, b, y = x-.6, x+.6, i*.16
        if far:
            k.box(a, b, y, y+.16, -.5, .5, face.uv(), sides="SNEWUD",
                  uvs={"U": deck.uv(), "E": edge.uv(), "W": edge.uv()})
            continue
        for left in (a, x-.05, b-.1):
            k.box(left, left+.1, y+.03, y+.13, -.5, .5, edge.uv(), sides="SNEW")
        k.box(a, b, y, y+.03, -.5, .5, edge.uv(), sides="SNEWU")
        for j in range(6 if i == 4 else 1):
            z = -.5 + j/6
            end = z+.153 if i == 4 else .5
            k.box(a, b, y+.13, y+.16, z, end, edge.uv(), sides="SNEWUD",
                  uvs={"U": deck.uv(0, .5-end, 1.2, .5-z)})


def crates(k, far):
    lid = timber(k, "lid", "#b68b55", 1, .8)
    batten = timber(k, "rail", "#d4ab76", 1, .14)
    cases = []
    for color, mark in (("#ac7949", "OX"), ("#c49b69", "UP"), ("#916643", "OX")):
        r = timber(k, "case", color, 1, .8)
        for x in (.05, .85):
            r.fill("#393e39", r.box(x, 0, x+.035, .8))
            r.light(r.box(x, 0, x+.008, .8), alpha=.6)
        r.fill(CREAM, r.box(.18, .32, .58, .59), .88)
        r.letters(mark, .38, .38, .15, INK, serif=False)
        arrow(r, .63, .45, .17, INK)
        for i in range(4):
            r.fill("#e7ca8c", r.line(.63+i*.04, .19, .66+i*.04, .29, .012))
        cases.append(r)
    for i, (x, y) in enumerate(((-.54, 0), (.54, 0), (-.31, .825))):
        k.box(x-.525, x+.525, y, y+.825, -.45, .45, cases[i].uv(), uvs={"U": lid.uv()})
        if not far:
            for z in (-.47, .47):
                for h in (y, y+.735):
                    k.box(x-.525, x+.525, h, h+.09, z-.02, z+.02, batten.uv())


def drums(k, far):
    lid = patch(k, "bung", "#63594a", .6, .6, 160)
    for x, y, radius in ((.3, .3, .28), (.3, .3, .26), (.3, .3, .248),
                         (.18, .42, .049), (.18, .42, .034), (.18, .42, .019)):
        lid.fill("#302f2a" if radius in (.26, .049, .019) else "#938068",
                 lid.oval(x, y, radius, radius))
    wear(lid, "#703421", 45)
    wraps = []
    for color in (RED, "#396263"):
        r = patch(k, "oiled steel", color, 1.84, .9, 112)
        r.fill(CREAM, r.box(0, .36, 1.84, .55), .85)
        r.letters("OIL", .92, .402, .11, INK, serif=False)
        for y in (.02, .3, .6, .88):
            r.fill("#392e27", r.box(0, y-.02, 1.84, y+.014))
            r.light(r.box(0, y, 1.84, y+.014), alpha=.62)
        for x in (.3, .74, 1.3):
            r.drip(x, .86, .48, .045, "#51260e", .65)
        wear(r, "#d09568", 75)
        wraps.append(r)
    n = 8 if far else 10
    for j, (x, z) in enumerate(((-.32, .25), (.32, .25), (.04, -.32))):
        r = wraps[j % 2]
        ring = [math.tau*(i/n - .5 + .07*j) for i in range(n)]
        def point(i, y, radius):
            return (x + radius*math.sin(ring[i]), y, z + radius*math.cos(ring[i]))
        levels = [(0, .295), (.9, .295)]
        if not far:
            levels = [(0, .29), (.3, .305), (.45, .29), (.6, .305), (.9, .29)]
        for (a, ra), (b, rb) in zip(levels, levels[1:]):
            for i in range(n):
                h = (i+1) % n
                k.quad([point(i,a,ra), point(h,a,ra), point(h,b,rb), point(i,b,rb)],
                       r.uv(r.mw*i/n, a, r.mw*(i+1)/n, b))
        for i in range(1, n-1, 2):
            pts = [point(v, .9, levels[-1][1]) for v in (0, i, i+1, i+2)]
            k.quad_uv(pts, [lid.uv(.3+u-x, .3-v+z)[:2] for u, _, v in pts])


def lamp(k, far):
    metal = patch(k, "galvanized", "#526160", .24, 1.2)
    wear(metal, "#994a2e", 35)
    base = patch(k, "guard", GOLD, .36, .76)
    for y in (.38, .54):
        base.fill("#332f2b", base.box(0, y, .36, y+.075))
    wear(base, "#72503c", 36)
    lens = patch(k, "lens", "#ffb546", .76, .38, 224)
    lens.light(lens.box(.045, .04, .715, .34, .028), "#fff6d2", .93)
    for x in np.arange(.04, .74, .035):
        lens.shade(lens.box(x, .04, x+.006, .34), alpha=.36)
    k.box(-.18, .18, 0, .76, -.18, .18, base.uv())
    k.box(-.078, .078, .76, 4.8, -.078, .078, metal.uv())
    k.box(-.06, .06, 4.52, 4.64, .078, .81, metal.uv())
    if not far:
        k.box(-.22, .22, 0, .12, -.22, .22, metal.uv())
        k.box(-.1, .1, 4.44, 4.72, -.1, .1, metal.uv())
        k.box(-.33, .33, 4.51, 4.68, .69, .97, metal.uv())
    # Faces out and down across the loading apron.
    start = len(k.quads)
    k.box(-.43, .43, -.24, .24, -.13, .13, metal.uv(), uvs={"S": lens.uv()})
    for pts, *_ in k.quads[start:]:
        pts[:] = [(x, 4.47 + .8*y - .6*z, .94 + .6*y + .8*z) for x, y, z in pts]


def wheel_stop(k, far):
    r = patch(k, "chipped curb", GOLD, 1.84, .18, 224)
    for x in (.2, .43, 1.24, 1.47):
        r.fill("#34342f", r.line(x, -.04, x+.15, .22, .116))
    wear(r, "#a39e90", 135)
    top = patch(k, "pins", "#dca843", 1.84, .12, 192)
    for x in (.32, 1.52):
        top.fill("#74422c", top.oval(x, .06, .034, .034))
        top.fill("#393432", top.oval(x, .06, .018, .018))
    wear(top, "#aea697", 56)
    end = patch(k, "aggregate", "#aba393", .26, .16, 160)
    end.mottle(.008, .008, .26)
    profile = [(.135, 0), (.06, .16), (-.06, .16), (-.135, 0)]
    if not far:
        profile = [(.135, 0), (.135, .05), (.06, .16), (-.06, .16), (-.135, .05), (-.135, 0)]
    for (z, y), (v, h) in zip(profile, profile[1:]):
        uv = top.uv() if y == h else r.uv(0, min(y,h), 1.84, max(y,h))
        if z < 0:
            uv = (uv[2], uv[3], uv[0], uv[1])
        k.quad([(-.92,y,z), (.92,y,z), (.92,h,v), (-.92,h,v)], uv)
    for x in (-.92, .92):
        parts = [profile] if far else [profile[1:5], [profile[i] for i in (0,1,4,5)]]
        for section in parts:
            pts = [(x,y,z) for z,y in section]
            k.quad(pts if x < 0 else pts[::-1], end.uv())


# The simpler silhouette doubles as the collision mesh. Close its ground
# openings and keep the spaces between the signposts and drums.
def collision(skin, kind):
    if kind == "wheel_stop":
        bottom = ([(-.92, 0, -.135), (.92, 0, -.135), (.92, 0, .135), (-.92, 0, .135)],)
    verts, faces = [], []
    for pts, *_ in skin.quads + ([bottom] if kind == "wheel_stop" else []):
        faces.append(list(range(len(verts), len(verts)+4)))
        verts.extend((x, -z, y) for x, y, z in pts)
        if kind == "drums" and all(y == .9 for _, y, _ in pts):
            faces.append(list(range(len(verts), len(verts)+4)))
            verts.extend((x, -z, 0) for x, _, z in reversed(pts))
    mesh = bpy.data.meshes.new("solid")
    mesh.from_pydata(verts, [], faces)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("solid-colonly", mesh))


def emission(obj, sheet, path, shrink):
    x, y, w, h = next(r.rect for r in sheet.pieces if r.name == "lens")
    night = np.zeros((sheet.h, sheet.w, 3), np.uint8)
    night[y+6:y+h-6, x+8:x+w-8] = [255, 196, 105]
    path = path.replace("_sheet", "_night")
    op.write_png(path, night[::shrink, ::shrink])
    tree = obj.data.materials[0].node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Emission Strength"].default_value = 2.0
    tree.links.new(tex.outputs["Color"], shader.inputs["Emission Color"])


JOBS = [(sign, 512, 256), (pallets, 256, 256), (crates, 512, 512),
        (drums, 512, 256), (lamp, 256, 256), (wheel_stop, 512, 128)]


def build():
    for make, width, height in JOBS:
        kind = make.__name__
        skins = []
        for far in (False, True):
            skin = op.Skin(op.Sheet(width, height, ss=2, seed=116))
            make(skin, far)
            skins.append(skin)
        for far, skin in enumerate(skins):
            oc.reset()
            name = PREFIX + kind + ("_far" if far else "")
            path = os.path.join(HERE, "data", name + "_sheet.png")
            shrink = 4 if far else 1
            skin.sheet.save(path, shrink=shrink)
            skin.bake(reach=.46, inset=.026, ground=(.84, .55), strength=.58)
            obj = skin.make(name, path)
            if kind == "lamp":
                emission(obj, skin.sheet, path, shrink)
            if not far:
                collision(skins[1], kind)
            rec = op.export_painted(name, ROOT, "Oxbend Freight, Depot Street. " + kind.replace("_", " "))
            assert rec["triangles_drawn"] <= (100 if far else 300) and rec["surfaces_drawn"] == 1


def preview():
    from mathutils import Vector
    oc.reset()
    scene = bpy.context.scene
    for (make, _, _), x, angle in zip(JOBS, (-4.35, 4.92, 1.06, 3.23, -1.8, 0),
                                       (0, -.32, -.23, .12, -.36, -.12)):
        path = os.path.join(ROOT, "mods", "base", "models", PREFIX + make.__name__ + ".glb")
        bpy.ops.import_scene.gltf(filepath=path)
        for obj in bpy.context.selected_objects:
            obj.hide_render = "colonly" in obj.name
            obj.location = (x, -1.64 if make == wheel_stop else 0, 0)
            obj.rotation_euler.z = angle

    def material(name, color):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*color, 1)
        return m

    # An articulated scale mannequin, soles at zero and crown at 1.80 m.
    graphite = material("graphite", (.048, .065, .085))
    ochre = material("canvas", (.76, .33, .055))

    def limb(x, y, z, a, b, c, mat=graphite, lean=0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8,
                                           location=(x-.87, y, z))
        obj = bpy.context.object
        obj.scale = (a, b, c)
        obj.rotation_euler.y = lean
        obj.data.materials.append(mat)

    limb(0, 0, 1.67, .102, .108, .13)
    limb(0, 0, 1.52, .065, .06, .1)
    limb(0, 0, 1.26, .221, .145, .302, ochre)
    limb(0, 0, .99, .18, .139, .163)
    for side in (-1, 1):
        limb(side*.11, 0, .716, .093, .104, .28, lean=-side*.09)
        limb(side*.145, 0, .295, .074, .079, .248)
        limb(side*.145, -.043, .062, .084, .15, .062)
        limb(side*.226, 0, 1.3, .073, .086, .198, ochre, -side*.24)
        limb(side*.278, -.018, 1.01, .061, .066, .172, lean=-side*.06)
        limb(side*.29, -.036, .834, .052, .059, .088)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(material("apron", (.21, .235, .255)))
    scene.world = bpy.data.worlds.new("sky")
    scene.world.color = (.68, .75, .88)
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.rotation_euler = (.64, -.47, 0)
    sun.data.energy, sun.data.angle = 3.1, .19
    bpy.ops.object.camera_add(location=(2.7, -21, 8.3))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (Vector((-.23, 0, 1.94)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type, cam.data.ortho_scale = "ORTHO", 12.85
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.render.resolution_x, scene.render.resolution_y = 1920, 960
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = os.path.join(ROOT, ".test", "preview_freight_yard.png")
    bpy.ops.render.render(write_still=True)
    print("OC_BUILD preview rendered")


build()
if os.getenv("OC_YARD_PREVIEW") == "1":
    preview()
