"""Pictures of the painted strip buildings beside today's: outside, inside and from far off (today's on the left).

    OC_NAME=oxgate_self_storage python3 art/build.py paint_strip_look      writes .test/strip/<name>.png
"""
import os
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

# name: [(eye, look, field of view), ...] in the game's axes; the last one is shown with the far model
VIEWS = {
    "oxgate_self_storage": [((48, 22, 62), (0, 0, 2), 42), ((4, 1.7, 10.5), (-3, 1.4, 1.0), 62), ((11.0, 2.3, 7.0), (7.0, 1.2, -1.0), 55),
                            ((24.5, 1.7, 30.0), (24.0, 1.3, 25.0), 85), ((150, 45, 190), (0, 0, 0), 30)],
    "oxgate_mall": [((150, 70, 170), (0, 0, 0), 45), ((14, 3.0, 82), (-4, 4.0, 50), 62), ((-60, 1.7, 2.0), (-20, 3.0, -4.0), 75),
                    ((13, 1.7, -4.0), (-12, 2.5, 18.0), 80), ((-44, 1.7, 9.5), (-40, 1.3, 25.0), 75), ((-72, 1.7, -2.0), (-105, 2.0, 16.0), 80),
                    ((-150, 1.7, 6.0), (-118, 3.0, -2.0), 55), ((300, 90, 380), (0, 0, 0), 30)],
    "kit_branch_bank": [((17, 6, 30), (0, 2.6, 0), 40), ((-22, 2.0, 8), (-6, 2.2, -1), 50), ((-7.0, 1.7, 6.3), (2.0, 1.4, -5.0), 80),
                        ((3.0, 1.7, -0.8), (8.0, 1.0, 3.5), 80), ((70, 18, 110), (0, 2, 0), 16)],
    "kit_drugstore": [((24, 7, 42), (0, 2.6, 0), 42), ((-6, 1.8, 20), (1, 1.8, 9), 50), ((0.0, 1.7, 8.4), (0.0, 1.0, -8.0), 85),
                      ((5.0, 1.7, -3.0), (13.0, 0.8, 4.0), 80), ((90, 25, 140), (0, 2, 0), 18)],
    "kit_medical_offices": [((55, 16, 85), (0, 4, 0), 40), ((9, 2.0, 30), (-1, 2.8, 16), 55), ((0.0, 1.7, 15.0), (0.0, 1.4, -10), 85),
                            ((-2.0, 1.7, 1.0), (12, 1.3, 6.0), 80), ((150, 45, 230), (0, 3, 0), 26)],
    "kit_tire_centre": [((22, 8, 36), (0, 2.4, 0), 42), ((-14, 1.8, 20), (-4, 2.4, 8), 55), ((-6.0, 1.7, 7.6), (-10.5, 1.2, -5.0), 85),
                        ((2.0, 1.7, 9.0), (6.0, 1.6, -5.0), 85), ((80, 25, 120), (0, 2, 0), 18)],
    "oxgate_motors": [((12, 6, 36), (0, 4, 8), 42), ((-4, 2.0, 19), (-4, 4.0, 9), 62), ((0.0, 1.7, 8.0), (-3.0, 2.8, -9.0), 80),
                      ((5.5, 2.0, 7.0), (2.0, 0.9, 2.0), 55), ((60, 15, 100), (0, 4, 0), 18)],
}


def one(name):
    oc.reset()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 16
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    L.light()
    b = Build("ground", None)
    b.box((0, -.8, 0), (900, 1.0, 900), oc.mat("street_land", "#8a8578", rough=.95))
    b.seen.finish()
    for o in list(bpy.data.objects):
        if o.name.startswith("ground"):
            L.haze(o.data.materials[0])
    was = L.load(name, (0, 0))
    now = L.load(name + "_painted", (0, 0))
    host = L.load("kit_showroom", (0, 0)) if name == "oxgate_motors" else []
    far = L.load(name + "_painted_far", (0, 0))
    other = L.load(name + "_painted_b", (0, 0)) if os.path.exists(os.path.join(ROOT, "mods", "base", "models", name + "_painted_b.glb")) else []
    seen = set()
    for o in now + far + other:
        for slot in o.material_slots:
            if slot.material and slot.material.name not in seen:
                seen.add(slot.material.name)
                L.shade_in(slot.material)
    shot = os.path.join(ROOT, ".test", "strip", "shot.png")

    def pic(objs, eye, look, fov, w=800, h=480):
        for o in was + now + far + other + host:
            o.hide_render = (o not in objs and o not in host) or "colonly" in o.name
        L.W, L.H = s.render.resolution_x, s.render.resolution_y = w, h
        L.camera(eye, look, fov)
        a = L.render(shot)
        a[:, -3:] = .03
        a[-3:] = .03
        return a
    views = VIEWS[name]
    rows = [np.concatenate([pic(was, *v), pic(now, *v)], 1) for v in views[:-1]]
    rows.append(np.concatenate([pic(now, *views[-1]), pic(far, *views[-1])], 1))
    if other:                                                               # the two paintings side by side
        rows.append(np.concatenate([pic(now, *views[0]), pic(other, *views[0])], 1))
    write_png(os.path.join(ROOT, ".test", "strip", name + ".png"), (np.clip(np.concatenate(rows, 0), 0, 1) * 255 + .5).astype(np.uint8))
    os.remove(shot)
    print("OC_BUILD paint_strip_look: %s" % name)


os.makedirs(os.path.join(ROOT, ".test", "strip"), exist_ok=True)
for n in os.environ.get("OC_NAME", "oxgate_self_storage").split(","):
    one(n)
