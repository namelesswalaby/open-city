"""Pictures of the painted buildings beside today's, in the look test's street and light (art/look_test.py).

Run with:  python3 art/build.py look_painted          every picture
           OC_LOOK=victorian python3 art/build.py look_painted
Writes art/data/<first painted model>_look.png, 1600 x 900: four views, each labelled with what it shows. A view is
(model, label, eye, look at, field of view), the building's front 4 m back from the walk's near edge.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bpy
import numpy as np
import look_test as L
import oc_build as oc
from oc_painter import write_png

V, H, O = "kit_victorian_frame", "oxgate_courthouse", "oxgate_office_block_1920s"
SETS = {
    "victorian": (V + "_painted_look.png", 8.6, [
        (V, "now", (-9.0, 1.7, 13.5), (0.2, 5.3, -6.0), 40),
        (V + "_painted", "painted", (-9.0, 1.7, 13.5), (0.2, 5.3, -6.0), 40),
        (V + "_painted_b", "painted b", (9.5, 1.7, 13.0), (0.4, 5.3, -6.0), 40),
        (V + "_painted_c", "painted c", (-1.6, 1.7, 4.2), (1.3, 2.9, -6.0), 70)]),
    "victorian_far": (V + "_painted_far_look.png", 8.6, [
        (V, "now 140 m", (60.0, 1.7, 118.0), (0, 6, -8), 8.5),
        (V + "_painted", "painted near 140 m", (60.0, 1.7, 118.0), (0, 6, -8), 8.5),
        (V + "_painted_far", "painted far 140 m", (60.0, 1.7, 118.0), (0, 6, -8), 8.5),
        (V + "_painted_far", "painted far 40 m", (-22.0, 1.7, 22.0), (0, 5.6, -8), 27)]),
    "courthouse": (H + "_painted_look.png", 9.0, [
        (H, "now", (-30.0, 1.7, 36.0), (0, 12.5, 0), 62),
        (H + "_painted", "painted", (-30.0, 1.7, 36.0), (0, 12.5, 0), 62),
        (H + "_painted", "painted", (-3.4, 2.4, 14.2), (0.4, 4.4, 5.0), 75),
        (H + "_painted", "painted", (-6.5, 2.8, -7.0), (12.0, 2.6, -12.0), 80)]),
    "courthouse_far": (H + "_painted_far_look.png", 9.0, [
        (H, "now 140 m", (-70.0, 1.7, 118.0), (0, 18, -10), 24),
        (H + "_painted", "painted near 140 m", (-70.0, 1.7, 118.0), (0, 18, -10), 24),
        (H + "_painted_far", "painted far 140 m", (-70.0, 1.7, 118.0), (0, 18, -10), 24),
        (H + "_painted_far", "painted far 60 m", (-40.0, 1.7, 38.0), (0, 14, -10), 46)]),
    "office": (O + "_painted_look.png", 12.0, [
        (O, "now", (-26.0, 1.7, 34.0), (0, 13.5, 0), 62),
        (O + "_painted", "painted", (-26.0, 1.7, 34.0), (0, 13.5, 0), 62),
        (O + "_painted", "painted", (21.5, 1.7, 14.5), (6.0, 3.6, 2.0), 72),
        (O + "_painted", "painted", (4.0, 1.75, -18.0), (-2.5, 2.2, -29.0), 72)]),
    "office_far": (O + "_painted_far_look.png", 12.0, [
        (O, "now 140 m", (-80.0, 1.7, 110.0), (0, 15, -12), 22),
        (O + "_painted", "painted near 140 m", (-80.0, 1.7, 110.0), (0, 15, -12), 22),
        (O + "_painted_far", "painted far 140 m", (-80.0, 1.7, 110.0), (0, 15, -12), 22),
        (O + "_painted_far", "painted far 60 m", (30.0, 40.0, -70.0), (0, 14, -12), 46)]),
}


L.FONT.update({" ": "00000 " * 7, "b": "10000 10000 10110 11001 10001 10001 11110", "c": "00000 00000 01110 10000 10000 10001 01110",
               "f": "00110 01001 01000 11100 01000 01000 01000", "m": "00000 00000 11010 10101 10101 10001 10001", "r": "00000 00000 10110 11001 10000 10000 10000",
               "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "6": "00110 01000 10000 11110 10001 10001 01110", "4": "00010 00110 01010 10010 11111 00010 00010",
               "a": "00000 00000 01110 00001 01111 10001 01111", "e": "00000 00000 01110 10001 11111 10000 01110"})


# small houses: today's beside the paintings, then the swap to the far copy, all on the same street
HOUSES = {      # name: (today's model, paintings, how far back it stands, the eye, what it looks at, field of view)
    "duplex": ("mill_glebe_duplex", ("", "_b", "_c"), 8.0, (-4.5, 1.7, 7.0), (0.4, 2.7, -4.0), 62),
}
for n, (today, tails, back, eye, at, fov) in HOUSES.items():
    P, near, wide = today + "_painted", (32.0, 1.7, 130.0), 9.0
    SETS[n] = (P + "_look.png", back, [(today, "now", eye, at, fov)] + [(P + t, "painted" + t.replace("_", " "), eye, at, fov) for t in tails])
    SETS[n + "_far"] = (P + "_far_look.png", back, [
        (today, "now 140 m", near, (0, 3, -back), wide), (P, "painted near 140 m", near, (0, 3, -back), wide),
        (P + "_far", "painted far 140 m", near, (0, 3, -back), wide), (P + "_far", "painted far 40 m", (-16.0, 1.7, 26.0), (0, 3, -back), 24)])

G = "kit_garden_flats"
SETS["flats"] = (G + "_painted_look.png", 11.0, [
    (G, "now", (-20.0, 1.7, 14.0), (4, 4.4, -5), 66), (G + "_painted", "painted", (-20.0, 1.7, 14.0), (4, 4.4, -5), 66),
    (G + "_painted", "painted", (-13.0, 1.7, 3.0), (-8.0, 3.6, -5), 72), (G + "_painted", "painted", (-27.3, 2.2, -5.6), (-26.6, 1.8, -16), 72)])
SETS["flats_far"] = (G + "_painted_far_look.png", 11.0, [
    (G + t, l, e, (0, 5, -11), f) for t, l, e, f in (("", "now 140 m", (-60.0, 1.7, 118.0), 30), ("_painted", "painted near 140 m", (-60.0, 1.7, 118.0), 30),
                                                     ("_painted_far", "painted far 140 m", (-60.0, 1.7, 118.0), 30), ("_painted_far", "painted far 60 m", (-40.0, 1.7, 40.0), 62))])
I = "kit_flatiron"
SETS["flatiron"] = (I + "_painted_look.png", 20.0, [
    (I, "now", (-24.0, 1.7, 8.0), (-9.0, 5.0, -10), 72), (I + "_painted", "painted", (-24.0, 1.7, 8.0), (-9.0, 5.0, -10), 72),
    (I + "_painted_glass", "painted", (5.0, 1.7, -16.0), (-6.0, 2.2, -22), 78), (I + "_painted_glass", "painted", (-7.5, 1.75, -14.0), (-12.4, 1.5, -22), 84)])
SETS["flatiron_far"] = (I + "_painted_far_look.png", 20.0, [
    (I + t, l, e, (-2, 6, -18), f) for t, l, e, f in (("", "now 140 m", (-70.0, 1.7, 104.0), 24), ("_painted", "painted near 140 m", (-70.0, 1.7, 104.0), 24),
                                                      ("_painted_far", "painted far 140 m", (-70.0, 1.7, 104.0), 24), ("_painted_far", "painted far 60 m", (-46.0, 1.7, 22.0), 44))])


def picture(out, back, views):
    L.W, L.H = 800, 450
    oc.reset()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.resolution_x, s.render.resolution_y = L.W, L.H
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    L.light()
    for m in L.street().values():
        L.haze(m)
    loaded, tiles = {}, []
    for name, label, eye, look, fov in views:
        if name not in loaded:
            loaded[name] = L.load(name, (0, -back))
        for n, objs in loaded.items():
            for o in objs:
                o.hide_render = n != name
        L.camera(eye, look, fov)
        tiles.append(L.label(L.render(os.path.join(L.WORK, "v.png")), label))
    a = np.concatenate([np.concatenate(tiles[:2], 1), np.concatenate(tiles[2:], 1)], 0)
    a[:, L.W - 1:L.W + 1] = 0.04
    a[L.H - 1:L.H + 1] = 0.04
    write_png(os.path.join(HERE, "data", out), (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


if __name__ == "__main__":
    want = os.environ.get("OC_LOOK", ",".join(SETS)).split(",")
    for w in want:
        picture(*SETS[w])
    print("OC_BUILD look_painted: " + ", ".join(want))
