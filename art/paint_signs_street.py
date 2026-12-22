"""Oxgate's whole Main Street at night, in one picture: its painted signs lit (art/oxgate_main_signs.py).

    python3 art/build.py paint_signs_street          writes art/data/paint_signs_street_night.png

Above, looking down blocks 14, 13 and 12, and along block 3. Below, every front square on, a block to a strip, west to east, the north
side and then the south. Buildings are today's, or their painted twins where there are any. Night is a stand-in: the shop
glass and the rooms behind it lit as core/blocks/night_glass.gd lights them, the painted windows as mods/base/painted.json
lists them but at half the brightness (INDOORS: at their full numbers they drown the signs here), the signs as
art/data/paint_signs_night.patch does. No street lamps, cars or people.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "lib"), os.path.join(ROOT, "tools")]
sys.dont_write_bytecode = True
import bpy
import numpy as np
import look_test as L
import make_oxgate_main as M
import oc_build as oc
import oc_painter as op
import oc_painter_signs as sg
from oc_game import Build
from paint_signs_look import POWER, light_of

NIGHT = .92                                          # oc_night
ACROSS = 22.0                                        # from front to front
INDOORS = .5
WIDE, STRIP, HERO = 1300, 300, 800                   # pixels
LAMP = L.lin((1.0, .82, .52))
BUILT = {}


def principled(m):
    return next(b for b in m.node_tree.nodes if b.type == "BSDF_PRINCIPLED")


def glowing(src, k, power):
    """A role's material, lit: three brightnesses are enough."""
    name = "%s lit %d" % (src.name, k)
    m = bpy.data.materials.get(name)
    if m is None:
        m = src.copy()
        m.name = name
        b = principled(m)
        for l in list(b.inputs["Emission Color"].links):
            m.node_tree.links.remove(l)
        b.inputs["Emission Color"].default_value = (*LAMP, 1)
        b.inputs["Emission Strength"].default_value = INDOORS * power * NIGHT * (.6 + .4 * k)
    return m


def panes(o, role, share, power, rng):
    """As night_glass.gd: every separate pane of a role is lit or not, some brighter."""
    slots = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name.split(".")[0] == role]
    if not slots:
        return
    me = o.data
    faces = [p for p in me.polygons if p.material_index in slots]
    up = {}

    def root(a):
        while up.setdefault(a, a) != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    key = lambda v: tuple(round(c * 1000) for c in me.vertices[v].co)
    for p in faces:
        ks = [key(v) for v in p.vertices]
        for k in ks[1:]:
            up[root(ks[0])] = root(k)
    lit, put = {}, {}
    src = o.material_slots[slots[0]].material
    for p in faces:
        r = root(key(p.vertices[0]))
        if r not in lit:
            lit[r] = rng.randrange(3) if rng.random() < share else None
        k = lit[r]
        if k is not None:
            if k not in put:
                me.materials.append(glowing(src, k, power))
                put[k] = len(me.materials) - 1
            p.material_index = put[k]


def windows(o, name, rng):
    """As painted.json has it: each listed window of a painted building lit or not."""
    with open(os.path.join(HERE, "data", name + "_lit.json"), encoding="utf-8") as f:
        lit = json.load(f)["models"][name]["lit"]
    w, h = (v // 4 for v in lit["image"])
    a = np.zeros((h, w, 4), np.float32)
    a[..., 3] = 1
    for x0, y0, x1, y1 in lit["windows"]:
        if rng.random() < lit["share"]:
            a[y0 // 4:-(-y1 // 4), x0 // 4:-(-x1 // 4), :3] = 1
    im = bpy.data.images.new("mask", w, h)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(a[::-1].ravel())
    im.pack()
    for s in o.material_slots:
        m = s.material = s.material.copy()
        t, b = m.node_tree, principled(m)
        i = t.nodes.new("ShaderNodeTexImage")
        i.image, i.interpolation = im, "Closest"
        x = t.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs["Factor"].default_value = 1.0
        x.inputs["B"].default_value = (*L.lin(op.rgb(lit["lamp"])), 1)
        t.links.new(i.outputs["Color"], x.inputs["A"])
        t.links.new(x.outputs["Result"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = INDOORS * lit["power"] * NIGHT


def stand(name, row, x, z, seed):
    """One building in its row, a copy of its own."""
    twin = name + "_painted"
    if os.path.exists(os.path.join(L.MODELS, twin + ".glb")) and os.path.exists(os.path.join(HERE, "data", twin + "_lit.json")):
        name = twin
    if name not in BUILT:
        BUILT[name] = [(o, o.matrix_world.copy()) for o in L.load(name, (0, 0)) if o.type == "MESH"]
        bpy.context.view_layer.update()
        BUILT[name] = [(o, o.matrix_world.copy()) for o, _ in BUILT[name]]
        for o, _ in BUILT[name]:
            o.hide_render = True
    rng = random.Random(seed)
    for o, at in BUILT[name]:
        c = bpy.data.objects.new(o.name, o.data.copy())
        bpy.context.scene.collection.objects.link(c)
        c.parent = row
        c.matrix_local = at
        c.location.x += x
        c.location.y -= z
        if name.endswith("_painted"):
            windows(c, name, rng)
        else:
            panes(c, "glass", .5, 1.0, rng)
            panes(c, "plaster", 1.0, .32, rng)


def ground(x0, x1):
    m = {k: oc.mat("street_" + k, c, rough=.95) for k, c in {"road": "#3f3f42", "walk": "#96948c", "kerb": "#a8a69d", "line": "#cdb45e"}.items()}
    b = Build("street", None)
    mid, long, c = (x0 + x1) / 2, x1 - x0 + 600, ACROSS / 2
    b.box((mid, -.62, c), (long, 1.0, 300), m["road"])
    for z in (c - .15, c + .15):
        b.box((mid, -.105, z), (long, .012, .10), m["line"])
    for n in range(int(x0) // 100, int(x1) // 100 + 1):              # a walk round every square
        for z0, z1 in ((-60, 3.7), (ACROSS - 3.7, ACROSS + 60)):
            b.box((n * 100, -.12, (z0 + z1) / 2), (85.4, .24, z1 - z0), m["walk"])
            b.box((n * 100, -.115, 3.62 if z0 < 0 else ACROSS - 3.62), (85.4, .24, .18), m["kerb"])
    b.seen.finish()
    for q in m.values():
        L.haze(q)


def words(text, w, h, up, size, face="gothic"):
    r = op.Sheet(w + 16, h + 16, ss=1).place(w, h, w / 100, h / 100, name="words")
    return sg.write(r, text, face, w / 200, up / 100, size / 100, track=.12)


def main():
    oc.reset()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    work = os.path.join(ROOT, ".test", "signs")
    os.makedirs(work, exist_ok=True)
    L.light()
    mids = [b["MID"] for b in M.BLOCKS.values()]
    ground(min(mids), max(mids))
    for n, block in sorted(M.BLOCKS.items()):
        mid = block["MID"]
        for side in "ns":
            row = M.shops(mid).get(side, [])
            big = M.bigs(mid, side)
            if not row and not big:
                continue
            e = bpy.data.objects.new("row", None)
            s.collection.objects.link(e)
            e.location, e.rotation_euler = (mid, -(ACROSS if side == "s" else 0), 0), (0, 0, math.pi if side == "s" else 0)
            t = -1 if side == "s" else 1
            for q in row:
                stand(M.model_of(q), e, (q["x0"] + q["x1"]) / 2 * t, -q["deep"] / 2, q["no"])
            for b in big:
                stand(b[1], e, b[2] * t, -(b[3] + b[7]), n)
            for o in L.load("oxgate_main_signs_%d%s" % (n, side), (0, 0)):
                o.parent = e
                o.location = (0, 0, 0)
                m = o.material_slots[0].material
                L.shade_in(m)
                light_of(m)
                principled(m).inputs["Emission Strength"].default_value = POWER * NIGHT
    w = s.world.node_tree
    for b in [b for b in w.nodes if b.type == "BACKGROUND"]:
        for l in list(b.inputs["Color"].links):
            w.links.remove(l)
        b.inputs["Color"].default_value = (.036, .046, .085, 1)
    for m in bpy.data.materials:
        for b in [b for b in m.node_tree.nodes if b.type == "EMISSION"] if m.node_tree else []:
            b.inputs["Color"].default_value = (.022, .028, .052, 1)
    bpy.data.objects["sun"].data.energy = .10

    def shot(wide, high):
        L.W, L.H = s.render.resolution_x, s.render.resolution_y = wide, high
        return L.render(os.path.join(work, "street.png"))
    at = {n: b["MID"] for n, b in M.BLOCKS.items()}
    top = []
    for eye, look, fov in (((at[14] - 49, 1.75, 12.2), (at[14] - 10, 7.4, 10.6), 44), ((at[3] - 45, 1.75, 14.5), (at[3] - 18, 6.4, 1.0), 42)):
        L.camera(eye, look, fov)
        top.append(shot(WIDE, HERO))
        top[-1][:, -2:] = .03
    top = np.concatenate(top, 1)
    strips = []
    s.camera.data.type = "ORTHO"
    for side in "ns":
        for n, block in sorted(M.BLOCKS.items(), key=lambda b: b[1]["MID"]):
            if not (M.shops(block["MID"]).get(side) or M.bigs(block["MID"], side)):
                continue
            z = ACROSS / 2
            tall = 84 * STRIP / WIDE
            L.camera((block["MID"], tall / 2 - 1.0, z), (block["MID"], tall / 2 - 1.0, z + (10 if side == "s" else -10)), 30)
            s.camera.data.ortho_scale = tall
            a = shot(WIDE, STRIP)
            m = words("Block %d, %s side" % (n, {"n": "north", "s": "south"}[side]), 330, 30, 8, 15)[..., None]
            a[8:38, 8:338] = a[8:38, 8:338] * .35 * (1 - m) + np.array((.95, .90, .78)) * m
            a[-2:] = .03
            a[:, -2:] = .03
            strips.append(a)
    if len(strips) % 2:
        strips.append(np.zeros_like(strips[0]) + .03)
    half = len(strips) // 2
    rows = [np.concatenate((strips[i], strips[i + half]), 1) for i in range(half)]
    top[-3:] = .03
    out = os.path.join(HERE, "data", "paint_signs_street_night.png")
    op.write_png(out, (np.clip(np.concatenate([top] + rows, 0), 0, 1) * 255 + .5).astype(np.uint8))
    print("OC_BUILD paint_signs_street: %d strips" % len(strips))


if __name__ == "__main__":
    main()
