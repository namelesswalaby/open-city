#!/usr/bin/env python3
"""The one picture for walaby's choice of river: Main's bridge at downtown Oxgate from the same place on three rivers, held
up at 22 m, in a gorge, in a valley. The ground is tools/plan_oxgate_ground.py's; downtown is the signed drawing's, as plain
boxes. A drawing: nothing in the game reads it.

    blender -b --factory-startup -P tools/plan_oxgate_river_views.py -- <folder> held|gorge|valley    one view, to <folder>/<name>.png
    python tools/plan_oxgate_river_views.py --join <folder>        the three with their words: art/map/oxgate_river_choice.png
"""
import math
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
MAIN, X0 = 7950.0, -8100.0
WORDS = [("held", "1.  High river", "7 m below the street. You can walk down to the water. Boats should get through, over four rapids."),
         ("gorge", "2.  Gorge", "29 m below the street, between steep banks, with one road down. Boats go straight through."),
         ("valley", "3.  Valley", "The land slopes down to the water. 107 of the 119 blocks already built would have to be lowered.")]


def view(folder, name):
    import bpy
    from mathutils import Vector
    import plan_oxgate_ground as G
    reach, steps = next((r, s) for n, r, s in G.WAYS_OUT if n == name)
    land, level = G.Ground(reach, steps), steps[-1][1] if steps else 0.0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    V = lambda x, h, z: (x - X0, -(z - MAIN), h)

    def mat(name, rgb, rough=0.9):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in rgb], 1)
        b.inputs["Roughness"].default_value = rough
        return m
    GRASS, ROAD, WATER, DECK, PALE = (mat(*a) for a in (("grass", (.44, .54, .30)), ("road", (.27, .28, .30)), ("water", (.16, .36, .47), .1), ("deck", (.56, .58, .60)), ("pale", (.86, .85, .80))))
    BRICK = [mat("b%d" % n, c) for n, c in enumerate(((.62, .42, .34), (.70, .60, .48), (.55, .38, .32)))]

    def mesh(vs, fs, m):
        me = bpy.data.meshes.new("m")
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        o = bpy.data.objects.new("m", me)
        sc.collection.objects.link(o)

    def box(x0, x1, h0, h1, z0, z1, m):
        mesh([V(x, h, z) for x in (x0, x1) for h in (h0, h1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)

    def strip(pts, half, m, up=0.25):
        """A flat ribbon along [(x, h, z)]."""
        vs = []
        for k, p in enumerate(pts):
            a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
            d = math.hypot(b[0] - a[0], b[2] - a[2])
            nx, nz = -(b[2] - a[2]) / d * half, (b[0] - a[0]) / d * half
            vs += [V(p[0] + nx, p[1] + up, p[2] + nz), V(p[0] - nx, p[1] + up, p[2] - nz)]
        mesh(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(pts) - 1)], m)
    st, xa, za, nx, nz = 5.0, -8700.0, 6900.0, 260, 420
    mesh([V(xa + i * st, land.at(xa + i * st, za + j * st), za + j * st) for j in range(nz + 1) for i in range(nx + 1)],
         [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)], GRASS)
    mesh([V(-8420, level, 6900), V(-8420, level, 9000), V(-8000, level, 9000), V(-8000, level, 6900)], [(0, 1, 2, 3)], WATER)
    strip([(-8050, land.at(-8050, z), z) for z in range(6950, 8960, 5)], 7, ROAD)
    # Main: on the land, up at 1 in 20 to a deck 6 m clear of the water and 2 m deep, and down again.
    want = level + 6.0 + 2.0
    edges = [x for x in range(-8420, -7980) if land.at(x, MAIN) <= level + 0.01]
    w, e = min(edges) - 8, max(edges) + 8
    line = [(x, max(land.at(x, MAIN), max(want, land.at(w, MAIN), land.at(e, MAIN)) - max(0, w - x, x - e) / 20.0 if w - 400 < x < e + 400 else -99), MAIN) for x in range(-8690, -7400, 5)]
    if name == "gorge":                                                        # level from bank top to bank top
        a, b = land.at(-8345, MAIN), land.at(-8057, MAIN)
        line = [(x, a + (b - a) * (x + 8345) / 288.0 if -8345 <= x <= -8057 else land.at(x, MAIN), MAIN) for x in range(-8690, -7400, 5)]
    strip(line, 7, ROAD, 0.3)
    for p, q in zip(line, line[1:]):
        if max(p[1] - land.at(p[0], MAIN), q[1] - land.at(q[0], MAIN)) > 0.4:
            for s in (-1, 1):
                mesh([V(p[0], p[1] - 1.6, MAIN + s * 8), V(q[0], q[1] - 1.6, MAIN + s * 8), V(q[0], q[1] + 1.1, MAIN + s * 8), V(p[0], p[1] + 1.1, MAIN + s * 8)], [(0, 1, 2, 3)], DECK)
            mesh([V(p[0], p[1] - 1.6, MAIN - 8), V(q[0], q[1] - 1.6, MAIN - 8), V(q[0], q[1] - 1.6, MAIN + 8), V(p[0], p[1] - 1.6, MAIN + 8)], [(0, 1, 2, 3)], DECK)
    for x in (-8255, -8201, -8147):                                            # stand-in piers
        top = next(p[1] for p in line if p[0] >= x)
        box(x - 1.4, x + 1.4, level - 6, top - 1.5, MAIN - 6, MAIN + 6, DECK)
    for b in G.W.D.layout()["buildings"]:
        xs, zs = [p[0] for p in b["poly"]], [p[1] for p in b["poly"]]
        if max(xs) < -7450:
            g = [land.at(x, z) for x, z in zip(xs, zs)]
            box(min(xs), max(xs), min(g) - 1, max(g) + 3.8 * (b.get("storeys") or 2), min(zs), max(zs), BRICK[int(abs(min(xs)) + abs(min(zs))) % 3])

    def model(name, x, h, z, yaw):
        had = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "mods", "base", "models", name + ".glb"))
        hold = bpy.data.objects.new(name, None)
        sc.collection.objects.link(hold)
        for o in set(bpy.data.objects) - had:
            if o.parent is None and o is not hold:
                o.parent = hold
        hold.location, hold.rotation_euler = V(x, h, z), (0, 0, math.radians(yaw))
    for z, m in ((7990, "sedan"), (8035, "pickup"), (7905, "sedan"), (8090, "sedan")):
        model(m, -8053.5, land.at(-8053.5, z) + .6, z, 0)
    model("motorboat", -8172, level + .1, 8000, 20)
    sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES") if e in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items])
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 3.4, .02, (math.radians(50), 0, math.radians(-50))
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("sky")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.50, .66, .84, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .8
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.clip_end = 24, 5000
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = V(-8262, 44, 8150)
    cam.rotation_euler = (Vector(V(-8092, 17, 7985)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1600, 620
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = os.path.join(os.path.abspath(folder), name + ".png")
    bpy.ops.render.render(write_still=True)
    print("VIEW %s: street %.1f, water %.0f" % (name, land.at(-8050, MAIN), level))


def join(folder):
    from PIL import Image, ImageDraw, ImageFont
    font = lambda n, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", n)
    im = Image.new("RGB", (1600, 80 + 3 * 730), (26, 26, 25))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "Main's bridge at downtown Oxgate: which river?", (255, 255, 255), font(40, True))
    for k, (name, title, say) in enumerate(WORDS):
        y = 80 + k * 730
        d.text((20, y + 4), title, (255, 255, 255), font(32, True))
        d.text((20, y + 50), say, (205, 204, 196), font(25))
        im.paste(Image.open(os.path.join(folder, name + ".png")).convert("RGB"), (0, y + 96))
    im.quantize(256).save(os.path.join(ROOT, "art", "map", "oxgate_river_choice.png"), optimize=True)
    print("drawn: art/map/oxgate_river_choice.png")


if __name__ == "__main__":
    if "--join" in sys.argv:
        join(sys.argv[-1])
    else:
        view(*sys.argv[-2:])
