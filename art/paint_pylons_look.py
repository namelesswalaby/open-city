"""Pictures of the painted highway signs beside the modelled ones they take the place of (art/oxgate_pylons.py).

    python3 art/build.py paint_pylons_look                    writes art/data/paint_pylons_1.png (pad 5e)
    OC_PADS=1w,3w python3 art/build.py paint_pylons_look      each of those, old beside new, into .test/signs/

Each pair is old on the left, new on the right: from a car by day, close up by day, and from a car at night. The old
signs come out of the repository's history. The street's light and haze are art/look_test.py's. Night is a stand-in: a
dim blue fill, the old sign's "lamp_sign" lit as its block's night glass did it, the new one sheet x light picture as
core/look.gd is to draw it.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "lib"), os.path.join(ROOT, "tools")]
sys.dont_write_bytecode = True
import bpy
import numpy as np
import look_test as L
import oc_build as oc
from oc_game import Build
from oc_painter import write_png
from paint_signs_look import POWER, light_of

BEFORE = "3fea4395c"                                # the last commit with the modelled letters
WORK = os.path.join(ROOT, ".test", "signs")


def principled(m):
    return next(b for b in m.node_tree.nodes if b.type == "BSDF_PRINCIPLED")


def one(pad):
    name = "oxgate_pylon_" + pad
    oc.reset()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    L.light()
    m = {k: oc.mat("street_" + k, c, rough=.95) for k, c in {"road": "#3f3f42", "land": "#66744c", "line": "#cdb45e"}.items()}
    b = Build("ground", None)
    b.box((0, -.6, 0), (600, 1.0, 600), m["land"])
    b.box((0, -.09, 16), (600, .02, 14), m["road"])
    b.box((0, -.075, 16), (600, .012, .12), m["line"])
    b.seen.finish()
    for q in m.values():
        L.haze(q)
    old = os.path.join(WORK, "old")
    os.makedirs(old, exist_ok=True)
    with open(os.path.join(old, name + ".glb"), "wb") as f:
        f.write(subprocess.run(["git", "-C", ROOT, "show", "%s:mods/base/models/%s.glb" % (BEFORE, name)], stdout=subprocess.PIPE, check=True).stdout)
    models, L.MODELS = L.MODELS, old
    was = L.load(name, (0, 0))
    L.MODELS = models
    now = L.load(name, (0, 0))
    glass = next(q.material for o in was for q in o.material_slots if q.material.name.startswith("lamp_sign"))
    paint = now[0].material_slots[0].material
    L.shade_in(paint)
    light_of(paint)

    def pair(w, h, eye, look, fov):
        out = []
        for objs, other in ((was, now), (now, was)):
            for o in objs:
                o.hide_render = False
            for o in other:
                o.hide_render = True
            L.W, L.H = s.render.resolution_x, s.render.resolution_y = w, h
            L.camera(eye, look, fov)
            out.append(L.render(os.path.join(WORK, "shot.png")))
            out[-1][:, -3:] = .03
        out = np.concatenate(out, 1)
        out[-3:] = .03
        return out
    far = (640, 420, (-9, 1.5, 34), (0, 5.2, 0), 22)                 # from a car coming up the highway
    rows = [pair(*far), pair(640, 420, (-1.5, 1.7, 10.5), (0, 5.8, 0), 42)]
    w = s.world.node_tree
    for n in [n for n in w.nodes if n.type == "BACKGROUND"]:
        for l in list(n.inputs["Color"].links):
            w.links.remove(l)
        n.inputs["Color"].default_value = (.036, .046, .085, 1)
    for mm in bpy.data.materials:
        for n in [n for n in mm.node_tree.nodes if n.type == "EMISSION"] if mm.node_tree else []:
            n.inputs["Color"].default_value = (.022, .028, .052, 1)
    bpy.data.objects["sun"].data.energy = .10
    principled(glass).inputs["Emission Color"].default_value = (*L.lin((1.0, .93, .80)), 1)
    principled(glass).inputs["Emission Strength"].default_value = .9
    principled(paint).inputs["Emission Strength"].default_value = POWER * .92
    rows.append(pair(*far))
    out = os.path.join(HERE, "data", "paint_pylons_1.png") if pad == "5e" else os.path.join(WORK, "pylon_%s.png" % pad)
    write_png(out, (np.clip(np.concatenate(rows, 0), 0, 1) * 255 + .5).astype(np.uint8))
    print("OC_BUILD paint_pylons_look: %s" % pad)


for p in os.environ.get("OC_PADS", "5e").split(","):
    one(p)
