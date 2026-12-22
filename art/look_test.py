"""The look test: today's flat-coloured buildings and their painted twins, one street, one camera, one sun.

walaby, 2026-12-22, "san andreas was basically a bunch of images wasnt it": this makes the pictures to judge that by.
It changes nothing in the game. Each picture is two renders by the same camera of the same street in the same light;
only the building is swapped.

    python3 art/build.py look_test                 all four pictures and the table of numbers
    OC_LOOK=1,2 python3 art/build.py look_test     just those pictures

Needs the four .glb files built first (kit_shopfront_wide_b, oxgate_bank_tower and their _painted twins).
Writes art/data/look_test_1.png .. _4.png and the numbers in art/data/look_test_numbers.json.

The light is the game's daytime light (core/main.gd): a sun of energy 1 pitched 50 degrees down, a flat fill of
(0.52, 0.56, 0.64), no other shade, and the same distance haze from 60 m. Today's shop is given the painted-stroke
name the game puts on every shop's sign, and the bank the name it carries on Main Street, so both are seen as in play
(the shop's name here is made up for the test).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector
import oc_build as oc
import strokes
from oc_painter import measure, write_png
from oc_game import Build

MODELS = os.path.join(ROOT, "mods", "base", "models")
WORK = os.path.join(ROOT, ".test", "look")
HAZE = (0.78, 0.76, 0.70)
FILL = (0.52, 0.56, 0.64)
SKY = (0.36, 0.52, 0.74)
SIDE = -78.0            # the side street's middle, x
SHOP, TOWER = "kit_shopfront_wide_b", "oxgate_bank_tower"
W, H = 800, 900


def lin(c):
    return [oc._linear(v) for v in c]


def haze(material):
    """The game's depth haze on a material: from 60 m, thickest at 235 m, 0.8 at most."""
    t = material.node_tree
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    was = out.inputs["Surface"].links[0].from_socket
    cam = t.nodes.new("ShaderNodeCameraData")
    a = t.nodes.new("ShaderNodeMapRange")
    a.inputs["From Min"].default_value, a.inputs["From Max"].default_value = 60.0, 235.0
    p = t.nodes.new("ShaderNodeMath")
    p.operation = "POWER"
    p.inputs[1].default_value = 1.5
    q = t.nodes.new("ShaderNodeMath")
    q.operation = "MULTIPLY"
    q.inputs[1].default_value = 0.8
    e = t.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*lin(HAZE), 1)
    m = t.nodes.new("ShaderNodeMixShader")
    t.links.new(cam.outputs["View Distance"], a.inputs["Value"])
    t.links.new(a.outputs["Result"], p.inputs[0])
    t.links.new(p.outputs[0], q.inputs[0])
    t.links.new(q.outputs[0], m.inputs["Fac"])
    t.links.new(was, m.inputs[1])
    t.links.new(e.outputs[0], m.inputs[2])
    t.links.new(m.outputs[0], out.inputs["Surface"])


def shade_in(material):
    """Corner colours times the image, as Godot draws a .glb that has both."""
    t = material.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    if any(n.type in ("VERTEX_COLOR", "ATTRIBUTE") for n in t.nodes):
        return
    img = b.inputs["Base Color"].links[0].from_socket
    v = t.nodes.new("ShaderNodeVertexColor")
    m = t.nodes.new("ShaderNodeMix")
    m.data_type, m.blend_type = "RGBA", "MULTIPLY"
    m.inputs["Factor"].default_value = 1.0
    t.links.new(img, m.inputs["A"])
    t.links.new(v.outputs["Color"], m.inputs["B"])
    t.links.new(m.outputs["Result"], b.inputs["Base Color"])


def load(name, at):
    """A .glb as it was built, without its solid shape, at a game place (x, z)."""
    before = set(bpy.data.objects)
    mats = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if "colonly" in o.name]:
        new.remove(o)
        bpy.data.objects.remove(o)
    for o in new:
        if o.parent is None:
            o.location = (at[0], -at[1], 0)
    for m in [m for m in bpy.data.materials if m not in mats and m.node_tree]:
        if name.endswith("_painted"):
            shade_in(m)
        haze(m)
    return new


def street():
    """A plain road and walks, the game's colours, along the front of both (the fronts stand at z = 0)."""
    m = {k: oc.mat("street_" + k, c, rough=0.95) for k, c in
         {"road": "#3f3f42", "walk": "#96948c", "joint": "#7f7d76", "kerb": "#a8a69d", "line": "#cdb45e", "land": "#66744c"}.items()}
    b = Build("street", None)
    b.box((0, -0.62, 0), (900, 1.0, 900), m["land"])
    b.box((0, -0.12, 11.5), (600, 0.02, 14.6), m["road"])
    b.box((SIDE, -0.12, 168.8), (14.6, 0.02, 300), m["road"])                                  # a side street, to stand in for the far view
    near, far = SIDE - 7.3, SIDE + 7.3
    for a, c in ((-300, 300), (-300, near), (far, 300)):
        z0, z1 = (0.0, 4.2) if c - a == 600 else (18.8, 23.0)
        b.box(((a + c) / 2, -0.12, (z0 + z1) / 2), (c - a, 0.24, z1 - z0), m["walk"])
        b.box(((a + c) / 2, -0.115, 4.12 if z0 == 0 else 18.88), (c - a, 0.24, 0.18), m["kerb"])
    for x, k in ((near, -1), (far, 1)):
        b.box((x + k * 2.1, -0.12, 173.0), (4.2, 0.24, 300), m["walk"])
        b.box((x + k * 0.08, -0.115, 171.0), (0.18, 0.24, 304.4), m["kerb"])
    for z0, z1 in ((0.0, 4.02), (18.98, 23.0)):
        for i in range(-60, 61):
            b.box((i * 2.0, 0.002, (z0 + z1) / 2), (0.035, 0.004, z1 - z0), m["joint"])
        b.box((0, 0.002, (z0 + z1) / 2), (240, 0.004, 0.035), m["joint"])
    for z in (11.35, 11.65):
        b.box((0, -0.105, z), (600, 0.012, 0.10), m["line"])
    b.seen.finish()
    return m


def stroke_name(at, text, y, out, width, colour="#3a2a24"):
    """The game's own lettering on a shop (core/shopfront.gd draws names in strokes). The painted shop's band is blank
    too, so it gets the same letters, in cream."""
    role = "sign_ink_" + colour[1:]
    fresh = role not in oc._materials
    ink = oc.mat(role, colour)
    b = Build("sign_letters", None)
    unit = strokes.fit(text, width, 0.05 if width < 11 else 0.075)
    strokes.paint(b, ink, text, (at[0], y, at[1] + out), (1, 0), unit, unit * 0.9)
    b.seen.finish()
    if fresh:
        haze(ink)
    return [b.seen.obj]


def light():
    s = bpy.context.scene
    w = bpy.data.worlds.new("day")
    s.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputWorld")
    fill, sky, mixer, path = (t.nodes.new(n) for n in ("ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeMixShader", "ShaderNodeLightPath"))
    fill.inputs["Color"].default_value = (*lin(FILL), 1)
    geo, sep, rmp = (t.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
    rmp.color_ramp.elements[0].color, rmp.color_ramp.elements[1].color = (*lin(HAZE), 1), (*lin(SKY), 1)
    rmp.color_ramp.elements[1].position = 0.75
    t.links.new(geo.outputs["Generated"], sep.inputs[0])
    t.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    t.links.new(rmp.outputs["Color"], sky.inputs["Color"])
    t.links.new(path.outputs["Is Camera Ray"], mixer.inputs["Fac"])
    t.links.new(fill.outputs[0], mixer.inputs[1])
    t.links.new(sky.outputs[0], mixer.inputs[2])
    t.links.new(mixer.outputs[0], out.inputs["Surface"])
    d = bpy.data.lights.new("sun", "SUN")
    d.energy = math.pi                                   # Godot's energy 1: a face square to it shows its own colour
    d.color = (1.0, 0.97, 0.90)
    d.angle = math.radians(0.5)
    o = bpy.data.objects.new("sun", d)
    s.collection.objects.link(o)
    p, y = math.radians(-50), math.radians(-35)
    go = Vector((-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)))          # the way it shines, in Blender's axes
    o.rotation_euler = go.to_track_quat("-Z", "Y").to_euler()


def camera(eye, look, fov):
    """Eye and target in game axes, up-and-down field of view in degrees."""
    s = bpy.context.scene
    cam = s.camera
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(cam)
        s.camera = cam
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = math.radians(fov)
    cam.data.clip_end, cam.data.clip_start = 2000, 0.05
    e, l = Vector((eye[0], -eye[2], eye[1])), Vector((look[0], -look[2], look[1]))
    cam.location = e
    cam.rotation_euler = (l - e).to_track_quat("-Z", "Y").to_euler()


def render(path):
    s = bpy.context.scene
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path, check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    a = np.array(img.pixels[:], np.float32).reshape(H, W, 4)[::-1, :, :3]
    bpy.data.images.remove(img)
    return a


FONT = {"n": "00000 00000 11110 10001 10001 10001 10001", "o": "00000 00000 01110 10001 10001 10001 01110",
        "w": "00000 00000 10001 10001 10101 10101 01010", "p": "11110 10001 10001 11110 10000 10000 10000",
        "a": "00000 00000 01110 00001 01111 10001 01111", "i": "00100 00000 01100 00100 00100 00100 01110",
        "t": "01000 01000 11110 01000 01000 01001 00110", "e": "00000 00000 01110 10001 11111 10000 01110",
        "d": "00001 00001 01111 10001 10001 10001 01111"}


def label(a, word, k=3):
    w = len(word) * 6 * k + 5 * k
    a[16:16 + 13 * k, 16:16 + w] = a[16:16 + 13 * k, 16:16 + w] * 0.25 + 0.04
    for i, ch in enumerate(word):
        d = 2 if ch == "p" else 0                        # its tail hangs below the line
        for y, row in enumerate(FONT[ch].split()):
            for x, on in enumerate(row):
                if on == "1":
                    a[16 + (3 + y + d) * k:16 + (4 + y + d) * k, 16 + (3 + i * 6 + x) * k:16 + (4 + i * 6 + x) * k] = 0.96
    return a


def main():
    oc.reset()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    os.makedirs(WORK, exist_ok=True)
    light()
    for m in street().values():
        haze(m)
    have_tower = os.path.exists(os.path.join(MODELS, TOWER + "_painted.glb"))
    shop_at, tower_at = (0.0, -15.0), (0.0, -17.5)
    far_shop = (21.0, -15.0)
    shots = {
        # eye, target, field of view, {model: place}
        1: ((-11.0, 1.7, 20.5), (-1.0, 6.0, -3.0), 49, {SHOP: shop_at}),
        2: ((-0.2, 1.7, 4.0), (-1.75, 2.15, 0.0), 68, {SHOP: shop_at}),
        3: ((-50.0, 1.7, 21.5), (-4.0, 20.0, -11.0), 56, {TOWER: tower_at}),
        4: ((SIDE + 9.0, 1.7, 122.0), (7.0, 17.5, -10.0), 24, {TOWER: tower_at, SHOP: far_shop}),
    }
    want = [int(x) for x in os.environ.get("OC_LOOK", "1,2,3,4").split(",")]
    loaded = {}
    for n in want:
        eye, look, fov, models = shots[n]
        if TOWER in models and not have_tower:
            continue
        halves = []
        camera(eye, look, fov)
        for kind, tail in (("now", ""), ("painted", "_painted")):
            show = []
            for name, at in models.items():
                key = (name + tail, at)
                if key not in loaded:
                    loaded[key] = load(name + tail, at)
                    if name == SHOP:
                        loaded[key] += stroke_name(at, "TILLMAN HARDWARE", 4.10, 15.09, 10.0, "#f2e2b6" if tail else "#3a2a24")
                    elif not tail:
                        loaded[key] += stroke_name(at, "OXGATE FIRST NATIONAL", 7.36, 17.65, 11.0)
                show += loaded[key]
            for objs in loaded.values():
                for o in objs:
                    o.hide_render = o not in show
            halves.append(label(render(os.path.join(WORK, "%d_%s.png" % (n, kind))), kind))
        a = np.concatenate(halves, axis=1)
        a[:, W - 2:W + 2] = 0.04
        write_png(os.path.join(HERE, "data", "look_test_%d.png" % n), (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    numbers = {}
    for name in (SHOP, SHOP + "_painted", TOWER, TOWER + "_painted", TOWER + "_painted_far"):
        path = os.path.join(MODELS, name + ".glb")
        if os.path.exists(path):
            numbers[name] = measure(path)
    with open(os.path.join(HERE, "data", "look_test_numbers.json"), "w", encoding="utf-8") as f:
        json.dump(numbers, f, indent=2)
    print("OC_BUILD look_test: pictures %s" % want)


if __name__ == "__main__":
    main()
