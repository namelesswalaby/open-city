"""Oxgate, piece 1, seen from the driver's seat: the options of tools/plan_oxgate_corner.py as pictures, each from the same
place in a sedan going north up the highway to Main Street. A design tool: it changes nothing in the game.

    blender --background --factory-startup --python-exit-code 1 --python tools/plan_oxgate_corner_seat.py -- [today a b c] [--view=highway|main] [--out=DIR]

It writes art/map/oxgate_seat_<view>_<option>.png. The shapes and what stands on them come from plan_oxgate_corner.py; the
buildings, signs, parking and parked cars from the blocks' own scenes, the models from mods/base/models/, and the eye from
the sedan's file (seat and driver) and the game's own lens (core/player.gd, 75 degrees up and down).
It is a drawing and not the game: Blender's light, no weather, and the trees stand near their places, not on them.
"""
import json
import math
import os
import random
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True          # Blender has a Python of its own: leave no second set of compiled files
sys.path.insert(0, HERE)
import plan_oxgate_corner as P          # noqa: E402

BASE = os.path.join(HERE, "..", "mods", "base")
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # the game's axes (y up, z south) to Blender's (z up)
GROUND = -0.02
REACH = 330.0
# (what, x, z, yaw, colour): the same traffic in every picture. LANE_IN / LANE_OUT are the option's inner and kerb lanes.
SEEN = {}


def linear(h):
    h = h.lstrip("#")
    return [((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4)] + [1.0]


def material(name, col, rough=0.9, glow=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = glow
    return m


def model(name):
    """The model's mesh objects, loaded once: [(part name, mesh, matrix)]."""
    if name in SEEN:
        return SEEN[name]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, "models", name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    SEEN[name] = [(o.name.split(".")[0], o.data, o.matrix_world.copy()) for o in new if o.type == "MESH" and "colonly" not in o.name]
    for o in new:
        bpy.data.objects.remove(o)
    for mat in bpy.data.materials:
        if mat.name.split(".")[0] == "glass" and mat.use_nodes:
            b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Roughness"].default_value = 0.15
    return SEEN[name]


def put(name, game, skip=(), swap=None):
    """One of a model at a transform in the game's axes. swap: {material: another}."""
    m = C @ game @ C.inverted()
    for part, mesh, at in model(name):
        if part in skip:
            continue
        o = bpy.data.objects.new(name + "_" + part, mesh)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = m @ at
        for slot in o.material_slots:
            want = (swap or {}).get(slot.material.name.split(".")[0]) if slot.material else None
            if want:
                slot.link = "OBJECT"
                slot.material = want


def place(x, z, yaw=0.0, y=0.0, size=1.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Y") @ Matrix.Scale(size, 4)


def slab(poly, y, col, name):
    bm = bmesh.new()
    y = y * 4 if 0 < y < 0.05 else y                     # the paint lies a little prouder here than in the game: no flicker far off
    lo = GROUND - 0.05 if y > 0.05 else None
    top = bm.faces.new([bm.verts.new((x, -z, y)) for x, z in poly])
    top.normal_update()
    if top.normal.z < 0:
        top.normal_flip()
    if lo is not None:
        for i in range(len(poly)):
            (ax, az), (bx, bz) = poly[i], poly[(i + 1) % len(poly)]
            bm.faces.new([bm.verts.new(p) for p in ((ax, -az, y), (bx, -bz, y), (bx, -bz, lo), (ax, -az, lo))])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material("plan_" + col, linear(col)))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))


def blocks(o):
    """The strip's blocks as their own scenes have them."""
    import make_oxgate_crossroads as M
    for row in (7650, 7750, 7850, 7950, 8050):
        for side in ("west", "east"):
            cx, cz = M.square(row, side)[0] * M.CELL - P.AT[0], row + 50 - P.AT[1]
            src = open(os.path.join(BASE, "blocks", M.block_name(row, side) + ".tscn"), encoding="utf-8").read()
            for node in re.split(r"\n(?=\[node )", src)[1:]:
                t = re.search(r"^transform = Transform3D\((.*)\)", node, re.M)
                got = [float(v) for v in t[1].split(",")] if t else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
                at = Matrix((got[0:3] + [got[9] + cx], got[3:6] + [got[10] + GROUND], got[6:9] + [got[11] + cz], [0, 0, 0, 1]))
                inst, thing = re.search(r'instance=ExtResource\("(\w+)"\)', node), re.search(r'^thing = "base:(\w+)"', node, re.M)
                if inst:
                    put(inst[1], at)
                elif thing:
                    car(thing[1], at, re.search(r"^color = Color\(([^)]*)\)", node, re.M))
            rng = random.Random(row * 2 + (side == "east"))
            for i in range(3):                               # the strip of trees along the highway
                out, z = rng.uniform(14.5, 20.0), cz - 24 + 24 * i + rng.uniform(-5, 5)
                if out > P.foot(o) + 1.0 and not (P.OPTIONS["b"] is o and abs(z) < 24):
                    put(rng.choice(("tree_oak", "tree_oak", "tree_poplar")), place(-out if side == "west" else out, z, rng.uniform(0, 360), 0, rng.uniform(0.65, 0.95)))


def car(kind, at, colour=None):
    name = kind if os.path.exists(os.path.join(BASE, "models", kind + ".glb")) else "sedan"
    swap = {}
    if colour is not None:
        rgb = [float(v) for v in (colour[1].split(",") if hasattr(colour, "group") else colour)][:3]
        paint = material("car_%.2f_%.2f_%.2f" % tuple(rgb), [v ** 2.2 for v in rgb] + [1.0], 0.35)
        swap = {"paint": paint, "roof": paint}
    put(name, at, swap=swap)


def scene(key, view):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SEEN.clear()
    o = P.OPTIONS[key]
    for i, (what, poly, col, y) in enumerate(P.pieces(o, REACH)):
        slab(poly, y, col, "%s_%d" % (what, i))
    # the lights as they are for whoever is looking: green for the camera's road, red across it
    on = {"green": material("on_green", (0.03, 0.85, 0.25, 1), 0.5, 1.1), "red": material("on_red", (1.0, 0.03, 0.02, 1), 0.5, 1.1)}
    models = {"mast": "traffic_light_mast", "mast_short": "traffic_light_mast_short", "post": "traffic_light", "cobra": "cobra_lamp", "lamp_post": "lamp_post"}
    for what, x, z, yaw in P.furniture(o, 300.0):
        swap = None
        if what in ("mast", "mast_short", "post"):
            go = (yaw in (0.0, 180.0)) == (view == "highway")
            swap = {"lamp_green": on["green"]} if go else {"lamp_red": on["red"]}
        put(models[what], place(x, z, yaw, 0.15), swap=swap)
    blocks(o)
    if o["strip"] == "raised":                               # the planted middle: small trees, none near the crossing
        for side in (1, -1):
            for i in range(12):
                put("tree_oak", place(0, side * (52 + 18 * i), 57 * i, 0.15, 0.55))
    # the same traffic in every picture
    inner, kerb = o["h_lanes"][0], o["h_lanes"][-1]
    m_in = o["m_lanes"][0]
    stop_m = P.mouth(o, False) + P.LINE[1]
    car("sedan", place(-inner, -34, 0, 0.24), (0.86, 0.85, 0.80))
    car("pickup", place(-kerb, -62, 0, 0.34), (0.20, 0.36, 0.22))
    car("sedan", place(kerb, -30 if kerb != inner else -48, 180, 0.24), (0.16, 0.30, 0.55))
    car("sedan", place(-stop_m - 2.4, m_in, 90, 0.24), (0.72, 0.45, 0.12))
    if view == "highway":
        car("pickup", place(stop_m + 2.8, -m_in, -90, 0.34), (0.55, 0.57, 0.60))
    r = o["r"]                                               # one a metre and a half behind the kerb at the middle of a corner's curve
    q = r * (1 - math.sqrt(0.5)) + 1.6 * math.sqrt(0.5) if r else 1.6
    for x, z, yaw in ((o["hw"] + q, -o["mw"] - q, 200), (-o["hw"] - q, o["mw"] + q, 60)):
        low = min((at @ Vector(c)).z for part, mesh, at in model("person") for c in [v.co for v in mesh.vertices])
        put("person", place(x, z, yaw, 0.16 - low), skip=("beard", "hat", "hair_bun", "hair_long", "hair_top"))
    # you
    if view == "highway":
        you = place(inner, 37.0, 180, 0.24)
    else:
        you = place(stop_m + 2.4, -m_in, -90, 0.24)
    d = json.load(open(os.path.join(BASE, "vehicles", "sedan.json"), encoding="utf-8"))
    seat = Vector(d["driver"]["seat"])
    red, clear = material("you", (0.35, 0.03, 0.03, 1), 0.35), material("clear", (0.6, 0.7, 0.75, 1), 0.3)
    next(n for n in clear.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = 0.10
    clear.surface_render_method = "BLENDED"
    put("sedan", you, skip=("windscreen",), swap={"paint": red, "roof": red, "glass": clear})
    put("driver", you @ Matrix.Translation(seat), skip=("head",))
    eye = you @ (seat + Vector((0.0, 0.42, 0.10)))
    fwd = (you.to_3x3() @ Vector((0, 0, 1))).normalized()
    if view == "main":                                       # looking into the right turn you are about to take
        fwd = Matrix.Rotation(math.radians(-28), 3, "Y") @ fwd
    fwd = (fwd + Vector((0, -0.045, 0))).normalized()
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    bpy.context.scene.collection.objects.link(cam)
    cam.location = C.to_3x3() @ eye
    cam.rotation_euler = (C.to_3x3() @ fwd).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = math.radians(75.0)
    cam.data.clip_start, cam.data.clip_end = 0.08, 1500
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    bpy.context.scene.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 3.6, 0.02, (1.0, 0.94, 0.84)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-50))
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("sky")
    s.world.use_nodes = True
    bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.42, 0.62, 0.86, 1), 0.85
    s.camera = cam
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.resolution_x, s.render.resolution_y = 1600, 900
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    view = next((a[7:] for a in args if a.startswith("--view=")), "highway")
    out = next((a[6:] for a in args if a.startswith("--out=")), os.path.join(HERE, "..", "art", "map"))
    P.set_up()
    for key in [a for a in args if not a.startswith("--")] or list(P.OPTIONS):
        scene(key, view)
        bpy.context.scene.render.filepath = os.path.abspath(os.path.join(out, "oxgate_seat_%s_%s.png" % (view, key)))
        bpy.ops.render.render(write_still=True)
        print("SEAT: drew oxgate_seat_%s_%s.png, %d objects" % (view, key, len(bpy.context.scene.objects)))


main()
