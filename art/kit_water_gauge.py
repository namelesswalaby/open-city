"""Oxgate waterside kit 5/6 — `kit_water_gauge` (the river gauge: well, cabinet and walk).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the water's surface at the water's edge under the walk's middle.

Geometry (PACK.md, Oxgate's waterside kit #5):
  * Round 16-sided smooth concrete well 2.00 m across, middle 4.0 m out from the water's edge
    (x = 0.0, z = -4.00), from y = -5.50 m up to y = +5.00 m (solid: eight-sided column).
  * Steel gallery 3.60 m square at y = +5.00 m (x = -1.80 .. +1.80, z = -5.80 .. -2.20) with a
    1.07 m round steel pipe rail, and in the gallery's middle (0.0, -4.00) a steel cabinet
    1.20 x 0.80 m and 1.60 m high (y = +5.00 .. +6.60 m) with a short mast topped at y = +8.00 m
    carrying one round `lamp` and a blank 0.50 x 0.30 m `sign_panel` on the cabinet's door (+Z).
  * Steel walk 1.20 m clear, level at y = +5.00 m, running from the gallery (z = -2.20 m) to
    z = +16.00 m on two bents of round 12-sided steel legs at z = +2.00 m and z = +9.00 m going
    down to y = -1.50 m (each leg one box in `solid-colonly`), with the same 1.07 m pipe rail
    both sides.
  * Down the well's water face (-Z at z = -5.00 m), a white staff board 0.30 m wide from y = 0.00
    to y = +5.00 m, with a black tick every 0.50 m standing 3 cm proud, and one tick in a role
    named `mark` at y = +4.00 m.
  * Ceilings: Seen <= 1,200, Solid <= 400, Far <= 160, Roles <= 8.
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

NAME = "kit_water_gauge"
BED_Y = -5.50
DECK_Y = 5.00
WELL_Z = -4.00

COLOURS = {
    "concrete": "#aba69c",
    "steel": "#7a858d",
    "staff_white": "#f2efe6",
    "tick_black": "#1e2226",
    "mark": "#b82e24",
    "lamp": "#f5e6b5",
    "sign_panel": "#ece7da",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role in ("tick_black", "lamp", "sign_panel"):
            continue
        rough = 0.20 if role == "lamp" else (0.40 if role == "steel" else 0.84)
        m[role] = oc.mat(role, hex_col, rough=rough)
    return m


def cyl_between(part, a_game, b_game, radius, sides, mat, cap0=True, cap1=True, smooth_side=True):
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
        f.smooth = smooth_side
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
    b.first = m["concrete"]

    # 1. Round concrete well 2.00 m across at (0.0, -4.00), y = -5.50 .. +5.00 m:
    #    16-sided smooth cylinder in seen (top buried in gallery -> 46 tris); 8-sided column in solid (28 tris)
    cyl_between(b.seen, (0.0, BED_Y, WELL_Z), (0.0, DECK_Y - 0.05, WELL_Z),
                1.00, 16, m["concrete"], cap0=True, cap1=False, smooth_side=True)
    cyl_between(b.solid, (0.0, BED_Y, WELL_Z), (0.0, DECK_Y, WELL_Z),
                1.00, 8, m["concrete"], cap0=True, cap1=True, smooth_side=False)

    # 2. White staff board 0.30 m wide on well's water face (-Z) from y = 0.00 to +5.00 m,
    #    black ticks every 0.50 m standing exact 3 cm proud, and role `mark` tick at y = +4.00 m
    #    Staff front face at z = -5.035; ticks front face at z = -5.065 (exact 3.0 cm proud, >= 4 cm thick!)
    b.box((0.0, 2.50, -5.005), (0.30, 5.00, 0.06), m["staff_white"])
    for k in range(1, 11):
        ty = min(4.96, 0.50 * k)
        is_mark = abs(ty - 4.00) < 1e-3
        tw = 0.34 if is_mark else 0.30
        tmat = m["mark"] if is_mark else m["tick_black"]
        b.box((0.0, ty, -5.045), (tw, 0.055, 0.04), tmat)

    # 3. Steel gallery 3.60 m square at y = +5.00 m (x = -1.80..+1.80, z = -5.80..-2.20) + 4 knee braces
    b.box((0.0, DECK_Y - 0.08, WELL_Z), (3.60, 0.16, 3.60), m["steel"], solid=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.beam((sx * 1.55, DECK_Y - 0.14, WELL_Z + sz * 1.55),
                   (sx * 0.68, DECK_Y - 1.25, WELL_Z + sz * 0.68), 0.10, 0.10, m["steel"])

    # 4. Steel cabinet 1.20 x 0.80 m and 1.60 m high in gallery's middle, short mast to y = +8.00 m,
    #    one `lamp` on mast, and blank 0.50 x 0.30 m `sign_panel` on cabinet's +Z door
    b.box((0.0, DECK_Y + 0.80, WELL_Z), (1.20, 1.60, 0.80), m["steel"], solid=True)
    b.box((0.0, DECK_Y + 1.625, WELL_Z), (1.28, 0.05, 0.88), m["steel"])
    b.box((0.0, DECK_Y + 0.78, WELL_Z + 0.405), (0.70, 1.38, 0.035), m["tick_black"])
    b.box((0.0, DECK_Y + 1.02, WELL_Z + 0.425), (0.50, 0.30, 0.035), m["sign_panel"])
    # Mast from +6.63 up to +7.78, round 12-sided `lamp` from +7.78 to exact +8.00 m
    cyl_between(b.seen, (0.0, DECK_Y + 1.62, WELL_Z), (0.0, 7.78, WELL_Z), 0.04, 8, m["steel"], cap0=False, cap1=True)
    cyl_between(b.seen, (0.0, 7.78, WELL_Z), (0.0, 8.00, WELL_Z), 0.10, 12, m["lamp"], cap0=True, cap1=True)

    # 5. Steel walk 1.20 m clear, level at y = +5.00 m, from gallery (z = -2.20) to z = +16.00 m
    walk_len = 18.20
    walk_cz = 0.5 * (-2.20 + 16.00)  # +6.90 m
    b.box((0.0, DECK_Y - 0.09, walk_cz), (1.36, 0.18, walk_len), m["steel"], solid=False)
    b.hit((0.0, DECK_Y - 0.09, walk_cz), (1.20, 0.18, walk_len))
    b.box((0.0, DECK_Y - 0.40, 15.75), (1.50, 0.80, 0.50), m["concrete"], solid=True)

    # Two bents of round 12-sided steel legs at z = +2.00 and z = +9.00 down to y = -1.50 m
    for bz in (2.00, 9.00):
        for sx in (-1.0, 1.0):
            p_bot = (sx * 0.84, -1.50, bz)
            p_top = (sx * 0.58, DECK_Y - 0.12, bz)
            cyl_between(b.seen, p_bot, p_top, 0.11, 12, m["steel"], cap0=True, cap1=False)
            b.beam(p_bot, p_top, 0.24, 0.24, m["steel"], solid=True, seen=False)
        b.beam((-0.72, 1.85, bz), (0.72, 1.85, bz), 0.09, 0.09, m["steel"])
        b.beam((-0.80, -0.60, bz), (0.60, DECK_Y - 0.35, bz), 0.07, 0.07, m["steel"])

    # 6. Round steel pipe rails 1.07 m high round gallery and both sides of walk (1.20 m clear inside walk!)
    rp = 0.028
    yt = DECK_Y + 1.04
    ym = DECK_Y + 0.54

    # Gallery rails: outer (-Z at -5.74), sides (+/-1.74), land wings (+Z at -2.26, open -0.64..+0.64)
    g_posts = [
        (-1.74, -5.74), (0.0, -5.74), (1.74, -5.74),
        (-1.74, -4.00), (1.74, -4.00),
        (-1.74, -2.26), (-0.64, -2.26), (0.64, -2.26), (1.74, -2.26),
    ]
    for px, pz in g_posts:
        cyl_between(b.seen, (px, DECK_Y - 0.03, pz), (px, yt, pz), rp, 8, m["steel"], cap0=False, cap1=False)

    # Gallery outer (-Z)
    cyl_between(b.seen, (-1.76, yt, -5.74), (1.76, yt, -5.74), rp, 8, m["steel"], cap0=True, cap1=True)
    cyl_between(b.seen, (-1.74, ym, -5.74), (1.74, ym, -5.74), rp, 8, m["steel"], cap0=False, cap1=False)
    b.hit((0.0, DECK_Y + 0.535, -5.80), (3.70, 1.07, 0.22))

    # Gallery sides (-X, +X)
    for sx in (-1.0, 1.0):
        gx = sx * 1.74
        cyl_between(b.seen, (gx, yt, -5.74), (gx, yt, -2.24), rp, 8, m["steel"], cap0=False, cap1=True)
        cyl_between(b.seen, (gx, ym, -5.74), (gx, ym, -2.26), rp, 8, m["steel"], cap0=False, cap1=False)
        b.hit((sx * 1.80, DECK_Y + 0.535, WELL_Z), (0.22, 1.07, 3.60))

    # Gallery land wings (+Z at -2.26) & walk side rails (x = +/-0.64, z = -2.26..+15.96)
    walk_post_zs = (1.35, 5.00, 8.65, 12.30, 15.95)
    for sx in (-1.0, 1.0):
        cyl_between(b.seen, (sx * 1.74, yt, -2.26), (sx * 0.64, yt, -2.26), rp, 8, m["steel"], cap0=False, cap1=False)
        cyl_between(b.seen, (sx * 1.74, ym, -2.26), (sx * 0.64, ym, -2.26), rp, 8, m["steel"], cap0=False, cap1=False)
        b.hit((sx * 1.22, DECK_Y + 0.535, -2.22), (1.16, 1.07, 0.22))

        wx = sx * 0.64
        for wz in walk_post_zs:
            cyl_between(b.seen, (wx, DECK_Y - 0.03, wz), (wx, yt, wz), rp, 8, m["steel"], cap0=False, cap1=False)
        cyl_between(b.seen, (wx, yt, -2.26), (wx, yt, 15.98), rp, 8, m["steel"], cap0=True, cap1=True)
        cyl_between(b.seen, (wx, ym, -2.26), (wx, ym, 15.95), rp, 8, m["steel"], cap0=False, cap1=False)
        # Solid rail set outboard at x = +/-0.71 -> inner face at +/-0.60 m = exact 1.20 m clear walk!
        b.hit((sx * 0.71, DECK_Y + 0.535, walk_cz), (0.22, 1.07, walk_len))

    notes = (
        "Oxgate county river gauge (`kit_water_gauge`, zero on water's surface at water's edge): "
        "round 16-sided 2.00 m concrete well at (0, -4.0 m) from y = -5.50 to +5.00 m (eight-sided "
        "solid column) with 0.30 m white staff board, 3 cm proud black 0.50 m ticks, and `mark` tick "
        "at y = +4.00 m; 3.60 m square steel gallery at y = +5.00 m with 1.20 x 0.80 x 1.60 m steel "
        "cabinet, blank 0.50 x 0.30 m `sign_panel`, and mast `lamp` topped at y = +8.00 m; 1.20 m "
        "clear steel walk to z = +16.00 m with 1.07 m pipe rails on two round-legged bents at z = +2 "
        "and +9 m down to y = -1.50 m."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(for_far=True)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["concrete"]

    # 16-sided concrete well (46 tris) + gallery (12) + cabinet (12) + mast (12) + walk (12)
    # + staff board (12) + +4.0 m mark (12) + 2 bent frames (24) = 142 <= 160 tris
    cyl_between(bf.seen, (0.0, BED_Y, WELL_Z), (0.0, DECK_Y - 0.05, WELL_Z),
                1.00, 16, m["concrete"], cap0=True, cap1=False, smooth_side=True)
    bf.box((0.0, 2.50, -5.01), (0.32, 5.00, 0.06), m["staff_white"])
    bf.box((0.0, 4.00, -5.05), (0.38, 0.12, 0.05), m["mark"])
    bf.box((0.0, DECK_Y - 0.08, WELL_Z), (3.60, 0.16, 3.60), m["steel"])
    bf.box((0.0, DECK_Y + 0.80, WELL_Z), (1.20, 1.60, 0.80), m["steel"])
    bf.box((0.0, 7.30, WELL_Z), (0.10, 1.40, 0.10), m["steel"])
    bf.box((0.0, DECK_Y - 0.09, 6.90), (1.36, 0.18, 18.20), m["steel"])
    for bz in (2.00, 9.00):
        bf.box((0.0, 1.70, bz), (1.50, 6.40, 0.22), m["steel"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_gauge: 16-sided concrete drum in water with staff board, gallery, cabinet and walk to bank, no solid, no lamp.",
    )
    assert rec["triangles"] <= 160, "far triangles %d > 160" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 1200, "seen triangles %d > 1200" % seen_t
    assert solid_t <= 400, "solid triangles %d > 400" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    min_gy = min(v.co.z for v in b.seen.mesh.vertices)
    assert abs(min_gy - BED_Y) < 1e-3, "min y %.3f != -5.50" % min_gy


def make_temp_water_plane(size=200.0):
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
    data.lens, data.clip_end = 32, 600
    cam = bpy.data.objects.new("WaterCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = (
        ("front", (15.5, 6.2, -16.8), (0.0, 3.6, 3.8)),
        ("back", (-0.18, DECK_Y + 1.70, 15.2), (0.0, DECK_Y + 0.95, -4.2)),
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
