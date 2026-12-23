"""Oxgate waterside kit 1/6 — `kit_water_steps` (the public landing).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the water's surface under the middle of the wall's water face (z = 0).

Geometry (PACK.md, Oxgate's waterside kit #1):
  * Coursed limestone wall 14.0 m along shore (x = -7.0 .. +7.0) and 0.60 m thick (z = 0.0 .. +0.60),
    water face at z = 0.0, top at y = +1.00 m (park level), closed down to y = -5.50 m.
  * Central flight 6.0 m wide (x = -3.0 .. +3.0) running out into the water (-Z): 16 steps, each
    0.15 m down and 0.45 m out, Step 1 at y = +0.85 m (z = 0.0 .. -0.45) down to Step 16 at
    y = -1.40 m (z = -6.75 .. -7.20, 7.20 m out); 6 steps above water, 10 steps under water;
    every step closed down to y = -5.50 m and its own box in `solid-colonly`.
  * Stone cheeks 0.50 m thick each side of the flight (x = -3.50 .. -3.00 and +3.00 .. +3.50),
    top 0.45 m over the steps' nosing line (y = +1.45 m at z = 0.0 sloping to y = -0.95 m at
    z = -7.20), closed down to y = -5.50 m.
  * Limestone cope either side of the flight (x = -7.0 .. -3.5 and +3.5 .. +7.0), 0.60 m wide and
    0.45 m over the park (top at y = +1.45 m: a seat).
  * Two round cast-iron bollards on the cope (12-sided, smooth round the curve, hard at ends),
    0.30 m across and 0.50 m high (y = +1.45 .. +1.95 m), at x = -5.50 and +5.50 m.
  * Round steel handrail down the middle of the flight (x = 0.0), 0.95 m over the steps' line,
    on five round steel posts.
  * One blank `sign_panel` plate (0.60 x 0.40 m) on the water end of the +X cheek above water.
  * Ceilings: Seen <= 700, Solid <= 320, Far <= 120, Roles <= 8.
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

NAME = "kit_water_steps"
BED_Y = -5.50

COLOURS = {
    "limestone": "#c8bfa9",
    "limestone_dark": "#9c9380",
    "limestone_wet": "#777263",
    "iron": "#282c30",
    "steel": "#7c868e",
    "sign_panel": "#ece7da",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role in ("iron", "steel", "sign_panel"):
            continue
        rough = 0.38 if role == "steel" else (0.44 if role == "iron" else 0.88)
        m[role] = oc.mat(role, hex_col, rough=rough)
    return m


def cyl_between(part, a_game, b_game, radius, sides, mat, cap_mat=None):
    """Closed round cylinder between two game points; smooth round the curve, hard at flat ends."""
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
    cap_slot = part._slot(cap_mat or mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
        f.material_index = slot
        f.smooth = True

    f0 = part.bm.faces.new(ring0[::-1])
    f0.material_index = cap_slot
    f0.smooth = False
    f1 = part.bm.faces.new(ring1)
    f1.material_index = cap_slot
    f1.smooth = False


def lathe_bollard(part, gx, gz, y_base, mat, sides=12):
    """Round cast-iron bollard 0.30 m across and 0.50 m high; smooth barrel, hard end caps."""
    bx, by, _ = bl((gx, 0.0, gz))
    profile = [
        (y_base, 0.16),
        (y_base + 0.42, 0.15),
        (y_base + 0.50, 0.115),
    ]
    rings = []
    for gy, r in profile:
        rings.append([
            part._v(bx + math.cos(math.tau * i / sides) * r,
                    by + math.sin(math.tau * i / sides) * r,
                    gy)
            for i in range(sides)
        ])
    slot = part._slot(mat)
    for n in range(len(rings) - 1):
        lo, hi = rings[n], rings[n + 1]
        for i in range(sides):
            j = (i + 1) % sides
            f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
            f.material_index = slot
            f.smooth = True
    fb = part.bm.faces.new(rings[0][::-1])
    fb.material_index = slot
    fb.smooth = False
    ft = part.bm.faces.new(rings[-1])
    ft.material_index = slot
    ft.smooth = False


def steps_line_y(z):
    """Nosing line from (z = 0.0, y = +1.00) down to (z = -7.20, y = -1.40)."""
    return 1.00 + z / 3.0


def build_near():
    oc.reset()
    m = make_mats(for_far=False)
    b = Build(NAME)
    b.first = m["limestone"]

    # 1. Coursed limestone wall: 14.0 m along shore (x = -7..+7), 0.60 m thick (z = 0..+0.60),
    #    top at y = +1.00 m, closed down to y = -5.50 m (12 seen, 12 solid)
    wall_h = 1.00 - BED_Y
    b.box((0.0, 0.5 * (BED_Y + 1.00), 0.30), (14.00, wall_h, 0.60), m["limestone"], solid=True)

    # Wet lower stone plinth & coursed ashlar bands on the two wing faces (4 x 12 = 48 seen)
    for sx in (-1.0, 1.0):
        wx_mid = sx * 5.255
        b.box((wx_mid, 0.5 * (BED_Y + 0.18), 0.30), (3.51, 0.18 - BED_Y, 0.63), m["limestone_wet"])
        b.box((wx_mid, 0.60, 0.30), (3.51, 0.06, 0.63), m["limestone_dark"])

    # 2. Cope either side of the flight: 0.60 m wide, 0.45 m over the park (y = +1.00..+1.45) (24 seen, 24 solid)
    for sx in (-1.0, 1.0):
        b.box((sx * 5.25, 1.22, 0.30), (3.50, 0.46, 0.60), m["limestone"], solid=True)

    # 3. 16 steps in middle (x = -3.0..+3.0), each 0.15 m down and 0.45 m out, closed to y = -5.50
    #    Every step is a closed box of its own in seen and solid (192 seen, 192 solid)
    for k in range(16):
        y_top = round(1.00 - (k + 1) * 0.15, 4)
        z_hi = -k * 0.45
        z_lo = -(k + 1) * 0.45
        h = y_top - BED_Y
        yc = 0.5 * (BED_Y + y_top)
        mat = m["limestone"] if y_top > 0.20 else (m["limestone_dark"] if y_top > 0.0 else m["limestone_wet"])
        b.box((0.0, yc, 0.5 * (z_lo + z_hi + 0.004)), (6.00, h, 0.454), mat, solid=False)
        b.hit((0.0, yc, 0.5 * (z_lo + z_hi)), (6.00, h, 0.45))

    # 4. Stone cheeks 0.50 m thick each side of the flight (x = -3.50..-3.00 and +3.00..+3.50),
    #    top 0.45 m over the steps' line, closed down to y = -5.50 (72 seen, 48 solid)
    for sx in (-1.0, 1.0):
        x0 = -3.50 if sx < 0 else 3.00
        x1 = -3.00 if sx < 0 else 3.50
        xc = 0.5 * (x0 + x1)
        # Landward cheek block flush with cope (z = 0.00..+0.60, y = -5.50..+1.45)
        b.box((xc, 0.5 * (BED_Y + 1.45), 0.30), (0.50, 1.45 - BED_Y, 0.60), m["limestone"], solid=True)
        # Sloped flight cheek prism (z = 0.00..-7.20, top +1.45 -> -0.95, bottom -5.50)
        pts = [(x0, 0.004), (x1, 0.004), (x1, -7.20), (x0, -7.20)]
        b.slab(
            pts, BED_Y, 1.45, m["limestone"], solid=True,
            bottom_y=[BED_Y, BED_Y, BED_Y, BED_Y],
            top_y=[1.45, 1.45, -0.95, -0.95],
        )
        # Sloped dressed dark-limestone coping strip flush along cheek top
        b.beam((xc, 1.422, -0.02), (xc, -0.978, -7.20), 0.504, 0.056, m["limestone_dark"])

    # 5. Two round cast-iron bollards on the cope: 0.30 m across, 0.50 m high, at x = +/-5.50 m (136 seen, 24 solid)
    for sx in (-1.0, 1.0):
        lathe_bollard(b.seen, sx * 5.50, 0.30, 1.45, m["iron"], sides=12)
        b.hit((sx * 5.50, 1.70, 0.30), (0.30, 0.50, 0.30))

    # 6. Round steel handrail down the middle of the flight (x = 0.0), 0.95 m over the steps' line,
    #    on five posts (handrail 12 sides = 44 seen; 5 posts of 0.056 m dia -> 8 sides = 140 seen; 12 solid)
    z_rail_hi, z_rail_lo = 0.04, -7.08
    cyl_between(
        b.seen,
        (0.0, steps_line_y(z_rail_hi) + 0.92, z_rail_hi),
        (0.0, steps_line_y(z_rail_lo) + 0.92, z_rail_lo),
        0.030, 12, m["steel"],
    )
    post_steps = (0, 4, 8, 12, 15)  # 5 posts down the flight
    for idx in post_steps:
        pz = -(idx + 0.5) * 0.45
        y_tread = 1.00 - (idx + 1) * 0.15
        y_top = steps_line_y(pz) + 0.92
        cyl_between(b.seen, (0.0, y_tread - 0.02, pz), (0.0, y_top, pz), 0.028, 8, m["steel"])

    # One solid rail box along the run, 0.20 m thick, up to 0.95 m over the steps' line
    rail_pts = [(-0.10, 0.00), (0.10, 0.00), (0.10, -7.08), (-0.10, -7.08)]
    b.slab(
        rail_pts, 0.0, 1.0, m["limestone"], solid=True, seen=False,
        bottom_y=[steps_line_y(0.00) - 0.15, steps_line_y(0.00) - 0.15,
                  steps_line_y(-7.08) - 0.15, steps_line_y(-7.08) - 0.15],
        top_y=[steps_line_y(0.00) + 0.95, steps_line_y(0.00) + 0.95,
               steps_line_y(-7.08) + 0.95, steps_line_y(-7.08) + 0.95],
    )

    # 7. Blank sign_panel plate, 0.60 x 0.40 m, on the water end of the +X cheek above water (24 seen)
    b.box((3.515, 0.28, -2.45), (0.035, 0.44, 0.64), m["iron"])
    b.box((3.535, 0.28, -2.45), (0.035, 0.40, 0.60), m["sign_panel"])

    notes = (
        "Oxgate public river landing (`kit_water_steps`): 14.0 x 0.60 m coursed limestone wall "
        "(water face z = 0, top y = +1.00 m, closed to y = -5.50 m), 0.60 x 0.45 m seat copes with "
        "two round 12-sided cast-iron bollards (0.30 x 0.50 m at x = +/-5.50 m), central 6.0 m flight "
        "of 16 steps (0.15 m down, 0.45 m out to z = -7.20, y = -1.40 m; 10 submerged), 0.50 m stone "
        "cheeks 0.45 m over the steps' line, central round steel handrail 0.95 m over the steps' line "
        "on five posts, and one blank 0.60 x 0.40 m `sign_panel` plate on the +X cheek."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(for_far=True)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["limestone"]

    # Wall + two copes reaching across the cheek backs (36 tris)
    bf.box((0.0, 0.5 * (BED_Y + 1.00), 0.30), (14.00, 1.00 - BED_Y, 0.60), m["limestone"])
    for sx in (-1.0, 1.0):
        bf.box((sx * 5.00, 1.22, 0.30), (4.00, 0.46, 0.60), m["limestone"])

    # Four grouped 4-step tiers for crisp far-LOD stepped notch (48 tris)
    for g in range(4):
        z_hi = -g * 1.80
        z_lo = -(g + 1) * 1.80
        y_top = 1.00 - (g * 4 + 2) * 0.15
        mat = m["limestone"] if y_top > 0.0 else m["limestone_wet"]
        bf.box((0.0, 0.5 * (BED_Y + y_top), 0.5 * (z_lo + z_hi)), (6.00, y_top - BED_Y, 1.80), mat)

    # Two sloped cheeks from z = 0.00 out to -7.20 (24 tris) -> total 108 <= 120 tris
    for sx in (-1.0, 1.0):
        x0 = -3.50 if sx < 0 else 3.00
        x1 = -3.00 if sx < 0 else 3.50
        pts = [(x0, 0.00), (x1, 0.00), (x1, -7.20), (x0, -7.20)]
        bf.slab(
            pts, BED_Y, 1.45, m["limestone_dark"], solid=False,
            bottom_y=[BED_Y, BED_Y, BED_Y, BED_Y],
            top_y=[1.45, 1.45, -0.95, -0.95],
        )

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_steps: same zero on water surface, low limestone wall and stepped notch, no solid.",
    )
    assert rec["triangles"] <= 120, "far triangles %d > 120" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 700, "seen triangles %d > 700" % seen_t
    assert solid_t <= 320, "solid triangles %d > 320" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    min_gy = min(v.co.z for v in b.seen.mesh.vertices)
    assert abs(min_gy - BED_Y) < 1e-3, "min y %.3f != -5.50" % min_gy


def make_temp_water_plane(size=180.0):
    """Flat plane at y = 0.0 for preview pictures ONLY (never exported in any model)."""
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
    data.lens, data.clip_end = 34, 600
    cam = bpy.data.objects.new("WaterCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = (
        ("front", (10.2, 4.4, -15.6), (0.0, 0.55, -1.2)),
        ("back", (-6.2, 2.70, 0.42), (2.4, 0.55, -2.0)),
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
