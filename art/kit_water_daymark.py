"""Oxgate waterside kit 4/6 — `kit_water_daymark` (channel mark on three piles, with a light).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the water's surface at the middle of the three piles.

Geometry (PACK.md, Oxgate's waterside kit #4):
  * Three round 12-sided timber piles 0.35 m across (smooth round the curve, hard at ends), their
    feet 1.20 m apart at y = -5.50 m, leaning together to touch at y = +3.00 m and bound there by
    two round steel bands.
  * The middle pile continues straight on up to y = +5.05 m and carries a blank square board 1.20 m
    across, seen cleanly from both sides, in its own role named `board` so the placer can colour it.
  * On top a round 12-sided lantern, 0.25 m across and 0.30 m high (y = +5.20 .. +5.50 m), its top
    at y = +5.50 m, with glowing `lamp` lens.
  * Solid: each pile a box, the board a box (48 solid tris <= 60).
  * Ceilings: Seen <= 400, Solid <= 60, Far <= 60, Roles <= 8.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import mathutils
import oc_build as oc
from oc_game import Build, bl

NAME = "kit_water_daymark"
BED_Y = -5.50

COLOURS = {
    "timber_dark": "#58422d",
    "steel": "#353d44",
    "board": "#236b48",
    "lamp": "#f5e6b5",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role == "lamp":
            continue
        rough = 0.20 if role == "lamp" else (0.42 if role == "steel" else 0.78)
        m[role] = oc.mat(role, hex_col, rough=rough)
    return m


def cyl_between(part, a_game, b_game, radius, sides, mat, cap0=True, cap1=True):
    """Round cylinder between two game points; smooth round the curve, hard at capped ends."""
    p0 = mathutils.Vector(bl(a_game))
    p1 = mathutils.Vector(bl(b_game))
    axis = p1 - p0
    if axis.length < 1e-6:
        return
    w = axis.normalized()
    ref = mathutils.Vector((1.0, 0.0, 0.0)) if abs(w.x) < 0.85 else mathutils.Vector((0.0, 1.0, 0.0))
    u = w.cross(ref).normalized()
    v = w.cross(u).normalized()

    ring0, ring1 = [], []
    for i in range(sides):
        ang = math.tau * i / sides
        radial = (u * math.cos(ang) + v * math.sin(ang)) * radius
        c0 = p0 + radial
        c1 = p1 + radial
        ring0.append(part._v(c0.x, c0.y, c0.z))
        ring1.append(part._v(c1.x, c1.y, c1.z))

    slot = part._slot(mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
        f.material_index = slot
        f.smooth = True
    if cap0:
        f0 = part.bm.faces.new(ring0[::-1])
        f0.material_index = slot
        f0.smooth = False
    if cap1:
        f1 = part.bm.faces.new(ring1)
        f1.material_index = slot
        f1.smooth = False


def build_near():
    oc.reset()
    m = make_mats(for_far=False)
    b = Build(NAME)
    b.first = m["timber_dark"]

    # Three feet 1.20 m apart at y = -5.50 m, centered around water zero:
    #   |-0.60 - +0.60| = 1.200 m; sqrt(0.60^2 + 1.0392^2) = 1.200 m!
    # At y = +3.00 m, centres form an equilateral triangle of side 0.35 m so the 0.35 m piles touch!
    foot_m = (0.00, BED_Y, -0.52)
    top_m = (0.00, 5.05, 0.125)     # passes through (0.00, +3.00, 0.00)

    foot_l = (-0.60, BED_Y, 0.52)
    top_l = (-0.175, 3.12, 0.303)

    foot_r = (0.60, BED_Y, 0.52)
    top_r = (0.175, 3.12, 0.303)

    # 1. Three 12-sided smooth round 0.35 m timber piles (3 x 44 = 132 seen; 3 x 12 = 36 solid)
    for p0, p1 in ((foot_m, top_m), (foot_l, top_l), (foot_r, top_r)):
        cyl_between(b.seen, p0, p1, 0.175, 12, m["timber_dark"], cap0=True, cap1=True)
        b.beam(p0, p1, 0.35, 0.35, m["timber_dark"], solid=True, seen=False)

    # 2. Two round 12-sided steel binding bands near y = +3.00 m sized to wrap cleanly outside all three leaning piles (88 seen)
    cyl_between(b.seen, (0.0, 2.735, 0.185), (0.0, 2.825, 0.185), 0.415, 12, m["steel"])
    cyl_between(b.seen, (0.0, 2.975, 0.202), (0.0, 3.065, 0.202), 0.392, 12, m["steel"])

    # 3. Blank 1.20 x 1.20 m square board in role `board`, seen cleanly from both sides (48 seen; 12 solid)
    #    At y = 4.22 m, middle pile axis is at z = +0.075 m (r = 0.175 -> z = -0.10..+0.25).
    b.box((0.0, 4.22, -0.13), (1.20, 1.20, 0.04), m["board"])
    b.box((0.0, 4.22, 0.28), (1.20, 1.20, 0.04), m["board"])
    for cy in (3.82, 4.62):
        b.box((0.0, cy, 0.075), (0.96, 0.06, 0.38), m["steel"])
    b.hit((0.0, 4.22, 0.075), (1.20, 1.20, 0.45))

    # 4. Round 12-sided lantern on top: 0.25 m across and 0.30 m high (y = +5.20..+5.50 m, top at +5.50 m)
    lx, lz = 0.00, 0.125
    # Pedestal collar from pile top (+5.03) up to lantern base (+5.20) (34 seen)
    cyl_between(b.seen, (lx, 5.03, lz), (lx, 5.20, lz), 0.135, 12, m["steel"], cap0=False, cap1=True)
    # Glowing `lamp` cylinder (0.25 m across = r 0.125 m, y = +5.20..+5.45) + steel cap (+5.45..+5.50) (78 seen)
    cyl_between(b.seen, (lx, 5.20, lz), (lx, 5.45, lz), 0.125, 12, m["lamp"], cap0=True, cap1=True)
    cyl_between(b.seen, (lx, 5.45, lz), (lx, 5.50, lz), 0.135, 12, m["steel"], cap0=False, cap1=True)

    notes = (
        "Oxgate channel daymark (`kit_water_daymark`, zero on water's surface at middle of piles): "
        "three round 12-sided 0.35 m timber piles with feet 1.20 m apart at y = -5.50 m leaning "
        "together to touch at y = +3.00 m and bound by two steel bands; middle pile continues to "
        "y = +5.05 m carrying a blank 1.20 m square double-sided `board` and a round 0.25 x 0.30 m "
        "`lamp` lantern topped at y = +5.50 m."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(for_far=True)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["timber_dark"]

    # Three leaning legs + board + lantern housing = 5 x 12 = 60 tris (<= 60 ceiling, no solid, no lamp)
    bf.beam((0.00, BED_Y, -0.52), (0.00, 5.05, 0.125), 0.34, 0.34, m["timber_dark"])
    bf.beam((-0.60, BED_Y, 0.52), (-0.175, 3.12, 0.303), 0.34, 0.34, m["timber_dark"])
    bf.beam((0.60, BED_Y, 0.52), (0.175, 3.12, 0.303), 0.34, 0.34, m["timber_dark"])
    bf.box((0.0, 4.22, 0.075), (1.20, 1.20, 0.44), m["board"])
    bf.box((0.0, 5.275, 0.125), (0.26, 0.45, 0.26), m["steel"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_daymark: lean tripod, 1.2 m square board and top lantern silhouette, no solid, no lamp.",
    )
    assert rec["triangles"] <= 60, "far triangles %d > 60" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 400, "seen triangles %d > 400" % seen_t
    assert solid_t <= 60, "solid triangles %d > 60" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    min_gy = min(v.co.z for v in b.seen.mesh.vertices)
    assert min_gy <= BED_Y + 0.03, "min y %.3f > -5.47" % min_gy


def make_temp_water_plane(size=160.0):
    mat = bpy.data.materials.new("_preview_water")
    mat.use_nodes = True
    rgb = (0.20, 0.31, 0.38, 1.0)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgb
        bsdf.inputs["Roughness"].default_value = 0.25
    mat.diffuse_color = rgb
    mesh = bpy.data.meshes.new("_PreviewWaterMesh")
    half = 0.5 * size
    mesh.from_pydata(
        [(-half, -half, 0.0), (half, -half, 0.0), (half, half, 0.0), (-half, half, 0.0)],
        [],
        [(0, 1, 2, 3)],
    )
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("_PreviewWater", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj, mesh, mat


def pictures(name, solid):
    if solid is not None:
        solid.obj.hide_render = True
        solid.obj.hide_viewport = True
    water_obj, water_mesh, water_mat = make_temp_water_plane()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_object_outline = True
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.color = (0.42, 0.46, 0.50)

    data = bpy.data.cameras.new("WaterCam")
    data.lens, data.clip_end = 36, 600
    cam = bpy.data.objects.new("WaterCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    # PACK.md Done #3: front from water with whole model in frame; back for the mark "from a boat 10 m off"
    shots = (
        ("front", (4.0, 2.75, -10.8), (0.0, 2.65, 0.05)),
        ("back", (-3.5, 1.50, 10.2), (0.0, 2.75, 0.05)),
    )
    for label, at, to in shots:
        cam.location = bl(at)
        cam.rotation_euler = (mathutils.Vector(bl(to)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(oc.ROOT, "art", "data", "%s_%s.png" % (name, label))
        bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam)
    bpy.data.cameras.remove(data)
    bpy.data.objects.remove(water_obj)
    bpy.data.meshes.remove(water_mesh)
    bpy.data.materials.remove(water_mat)


if __name__ == "__main__":
    build_near()
    build_far()
