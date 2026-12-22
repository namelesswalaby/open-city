"""Pictures of the painted shop signs beside the modelled ones they take the place of (art/oxgate_main_signs.py).

    python3 art/build.py paint_signs_look            block 3's: across the road, down the street, close up; and at night
    OC_SIGNS=9n OC_AT=711,751,739 python3 art/build.py paint_signs_look       another side, and which three shops close up

Writes art/data/paint_signs_1.png (day) and paint_signs_2.png (night) for block 3, any other side's into .test/signs/.
The old signs come out of the repository's history. The street, the light and the haze are art/look_test.py's. Night here
is a stand-in, dusk (oc_night .5) above and full night below: a dim blue fill, today's "face" lit as the block's night glass
does it, and the painted signs as art/data/paint_signs_night.patch has the game do it: sheet x light picture x oc_night.
OC_WAS=<commit> puts that commit's painted signs in a middle column.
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
import make_oxgate_main as M
import oc_build as oc
from oc_painter import write_png

BEFORE = "7ffd57737"                                # the last commit with the modelled letters
WORK = os.path.join(ROOT, ".test", "signs")
POWER = 1.4                                         # light_power in the patch
SIDE = os.environ.get("OC_SIGNS", "3n")


def shot(w, h, eye, look, fov):
    s = bpy.context.scene
    L.W, L.H = w, h
    s.render.resolution_x, s.render.resolution_y = w, h
    L.camera(eye, look, fov)
    return L.render(os.path.join(WORK, "shot.png"))


def light_of(m):
    """The model's glow is only light: multiplied by its own sheet, as the game will, and out by day."""
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    if not b.inputs["Emission Color"].links:
        return None
    light = b.inputs["Emission Color"].links[0].from_socket
    x = t.nodes.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs["Factor"].default_value = 1.0
    t.links.new(light, x.inputs["A"])
    sheet = next(n for n in t.nodes if n.type == "TEX_IMAGE" and n.outputs["Color"] != light and n is not light.node)
    t.links.new(sheet.outputs["Color"], x.inputs["B"])
    t.links.new(x.outputs["Result"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.0
    return b


def main():
    oc.reset()
    os.makedirs(WORK, exist_ok=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 48
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    L.light()
    for m in L.street().values():
        L.haze(m)
    name = "oxgate_main_signs_" + SIDE
    old = os.path.join(WORK, "old")
    os.makedirs(old, exist_ok=True)
    with open(os.path.join(old, name + ".glb"), "wb") as f:
        f.write(subprocess.run(["git", "-C", ROOT, "show", "%s:mods/base/models/%s.glb" % (BEFORE, name)], stdout=subprocess.PIPE, check=True).stdout)
    n = int("".join(c for c in SIDE if c.isdigit()))
    mid = M.BLOCKS[n]["MID"]
    turned = SIDE.endswith("s")
    row = M.shops(mid)[SIDE[-1]] if SIDE[-1] in "ns" else next(r["shops"] for r in M.rear(mid) if r["side"] + r["key"] == SIDE[-2:])
    at = {}
    for q in row:
        x = (q["x0"] + q["x1"]) / 2 * (-1 if turned else 1)
        L.load(M.model_of(q), (x, -q["deep"] / 2))
        at[q["no"]] = x
    for b in (M.bigs(mid, SIDE[-1]) if SIDE[-1] in "ns" else []):
        L.load(b[1], (b[2], -(b[3] + b[7])))
    models, L.MODELS = L.MODELS, old
    was = L.load(name, (0, 0))
    L.MODELS = models
    now = L.load(name, (0, 0))
    seen, glow = set(), []
    for o in now:
        for m in [m.material for m in o.material_slots]:
            if m.name.startswith("painted") and m.name not in seen:
                L.shade_in(m)
                seen.add(m.name)
                glow.append((m, light_of(m)))
    near = [int(a) for a in os.environ.get("OC_AT", "1311,1339,1357").split(",")]
    c = at[near[2]]

    def pair(*a):
        out = []
        for objs, other in ((was, now), (now, was)):
            for o in objs:
                o.hide_render = False
            for o in other:
                o.hide_render = True
            out.append(shot(*a))
        return out
    rows = []
    for a in ((900, 480, (c - 4, 1.7, 16), (c - 7, 4.3, 0), 48), (900, 420, (c - 78, 1.7, 17), (c, 5.0, 0), 28)):
        p = pair(*a)
        p[0][:, -2:] = p[1][:, :2] = .04
        rows.append(np.concatenate(p, 1))
    close = [pair(600, 250, (at[k] - 1.6, 1.7, 4.9), (at[k], 4.1, 0), 44 if k != near[0] else 40) for k in near]
    for i in (0, 1):
        rows.append(np.concatenate([p[i] for p in close], 1))
    for r in rows[1:]:
        r[:3] = .04
    pic = np.concatenate(rows, 0)
    day = os.path.join(HERE, "data", "paint_signs_1.png") if SIDE == "3n" else os.path.join(WORK, SIDE + "_day.png")
    write_png(day, (np.clip(pic, 0, 1) * 255 + .5).astype(np.uint8))
    # dusk and night
    sets = [was, now]
    if os.environ.get("OC_WAS"):
        with open(os.path.join(old, name + ".glb"), "wb") as f:
            f.write(subprocess.run(["git", "-C", ROOT, "show", "%s:mods/base/models/%s.glb" % (os.environ["OC_WAS"], name)], stdout=subprocess.PIPE, check=True).stdout)
        models, L.MODELS = L.MODELS, old
        sets.insert(1, L.load(name, (0, 0)))
        L.MODELS = models
        for o in sets[1]:
            for m in o.material_slots:
                if m.material.name.startswith("painted"):
                    L.shade_in(m.material)
    t = s.world.node_tree
    for b in [b for b in t.nodes if b.type == "BACKGROUND"]:
        for l in list(b.inputs["Color"].links):
            t.links.remove(l)
    haze = [b for m in bpy.data.materials if m.node_tree for b in m.node_tree.nodes if b.type == "EMISSION"]
    sun = bpy.data.objects["sun"].data

    def hour(night, sky, far, light):
        for b in [b for b in t.nodes if b.type == "BACKGROUND"]:
            b.inputs["Color"].default_value = (*sky, 1)
        for b in haze:                                               # (the haze goes dark too)
            b.inputs["Color"].default_value = (*far, 1)
        sun.energy = light
        for m in bpy.data.materials:
            if m.node_tree and m.name.split(".")[0] == "face":
                b = next(b for b in m.node_tree.nodes if b.type == "BSDF_PRINCIPLED")
                b.inputs["Emission Color"].default_value = (*L.lin((1.0, .82, .52)), 1)
                b.inputs["Emission Strength"].default_value = .8 * night
        for m, _ in glow:
            next(b for b in m.node_tree.nodes if b.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = POWER * night

    def row_of(*a):
        out = []
        for objs in sets:
            for q in sets:
                for o in q:
                    o.hide_render = q is not objs
            out.append(shot(*a))
            out[-1][:, -2:] = .04
        return np.concatenate(out, 1)
    pics = []
    for h in ((.5, (.115, .125, .20), (.10, .11, .17), .35), (1.0, (.030, .040, .075), (.02, .025, .045), .10)):
        hour(*h)
        pics.append(row_of(760, 400, (c - 4, 1.7, 16), (c - 7, 4.3, 0), 48))
        pics.append(row_of(760, 260, (c - 78, 1.7, 17), (c, 5.0, 0), 16))
    full = sum(p.shape[1] for p in [pics[0]])
    close = [shot(full // 3, 300, (at[k] - 1.6, 1.7, 4.9), (at[k], 4.1, 0), 44 if k != near[0] else 40) for k in near]      # (now's, close up, at night)
    close = np.concatenate(close, 1)
    pics.append(np.pad(close, ((0, 0), (0, full - close.shape[1]), (0, 0))))
    for r in pics[1:]:
        r[:3] = .04
    night = os.path.join(HERE, "data", "paint_signs_2.png") if SIDE == "3n" else os.path.join(WORK, SIDE + "_night.png")
    write_png(night, (np.clip(np.concatenate(pics, 0), 0, 1) * 255 + .5).astype(np.uint8))
    print("OC_BUILD paint_signs_look: %s" % SIDE)


if __name__ == "__main__":
    main()
