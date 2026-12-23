"""Oxgate waterside kit 3/6 — `kit_water_outfall` (the storm sewer's end).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the water's surface at the middle of the concrete block's water face (z = 0).

Geometry (PACK.md, Oxgate's waterside kit #3):
  * Concrete block 5.0 m along shore (x = -2.50 .. +2.50), water face at z = 0.0, flat top deck
    at y = +3.00 m running 6.0 m back into the land (z = 0.0 .. +6.00), closed down to y = -5.50 m.
  * 15 concrete steps (0.20 m down, 0.40 m out each) down the land end from z = +6.00 (y = +3.00)
    to z = +12.00 (y = 0.00), closed below into the bank (to y = -1.50 m).
  * Round concrete pipe (16-sided smooth hollow tube, 2.00 m inside diameter, 2.40 m outside
    diameter) running 8.0 m out over the water (z = 0.00 to z = -8.00) on two concrete saddles
    at z = -2.50 m and z = -6.50 m that go down to y = -5.50 m. Inside floor is at y = +0.40 m at
    the face (pipe back at y = +2.60 m, 0.40 m under the +3.00 m deck) and y = +0.30 m at the mouth.
  * Steel bar grate closing the pipe at the face (one solid plate in `solid-colonly`), with a
    recessed dark tunnel chamber behind it.
  * Round 16-sided steel flap gate at the mouth (z = -8.00 m), hanging from a top hinge and stuck
    open at 60 degrees.
  * Round steel pipe rail 1.07 m high round the +3.00 m deck, open at the land steps and over the
    pipe crown so a person can step down onto the pipe's back.
  * One blank `sign_panel` plate (0.60 x 0.40 m) on the rail over the pipe.
  * Ceilings: Seen <= 900, Solid <= 400, Far <= 140, Roles <= 8.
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

NAME = "kit_water_outfall"
BED_Y = -5.50
DECK_Y = 3.00

COLOURS = {
    "concrete": "#9f9b92",
    "concrete_dark": "#75726a",
    "steel": "#7e8890",
    "iron_dark": "#272c31",
    "sign_panel": "#ece7da",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role in ("iron_dark", "sign_panel"):
            continue
        rough = 0.38 if role == "steel" else (0.46 if role == "iron_dark" else 0.88)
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


def hollow_pipe_tube(part, z0, yc0, z1, yc1, r_in, r_out, sides, mat, smooth_curve=True):
    """Watertight hollow circular pipe from (0, yc0, z0) to (0, yc1, z1).
    Smooth round inner/outer barrels, hard flat annular end rings."""
    by0, by1 = -z0, -z1  # z0 = 0 -> by0 = 0; z1 = -8 -> by1 = +8
    a_in, a_out, b_in, b_out = [], [], [], []
    for i in range(sides):
        ang = math.tau * i / sides
        ca, sa = math.cos(ang), math.sin(ang)
        a_in.append(part._v(r_in * ca, by0, yc0 + r_in * sa))
        a_out.append(part._v(r_out * ca, by0, yc0 + r_out * sa))
        b_in.append(part._v(r_in * ca, by1, yc1 + r_in * sa))
        b_out.append(part._v(r_out * ca, by1, yc1 + r_out * sa))

    slot = part._slot(mat)
    for i in range(sides):
        j = (i + 1) % sides
        # Outer barrel (outward normal)
        fo = part.bm.faces.new((a_out[i], b_out[i], b_out[j], a_out[j]))
        fo.material_index = slot
        fo.smooth = smooth_curve
        # Inner bore (inward normal facing walkable tunnel)
        fi = part.bm.faces.new((a_in[i], a_in[j], b_in[j], b_in[i]))
        fi.material_index = slot
        fi.smooth = smooth_curve
        # Flat annular end caps (hard edges)
        fa = part.bm.faces.new((a_in[i], a_out[i], a_out[j], a_in[j]))
        fa.material_index = slot
        fa.smooth = False
        fb = part.bm.faces.new((b_in[i], b_in[j], b_out[j], b_out[i]))
        fb.material_index = slot
        fb.smooth = False


def pipe_center_y(z):
    """Pipe axis y: +1.40 m at z = 0.0 (floor +0.40 m) to +1.30 m at z = -8.0 (floor +0.30 m)."""
    return 1.40 + (z / -8.0) * -0.10


def build_near():
    oc.reset()
    m = make_mats(for_far=False)
    b = Build(NAME)
    b.first = m["concrete"]

    # 1. Concrete headwall block: x = -2.50..+2.50, z = 0.00..+6.00, top deck y = +3.00, bottom y = -5.50 (12 seen, 12 solid)
    b.box((0.0, 0.5 * (BED_Y + DECK_Y), 3.00), (5.00, DECK_Y - BED_Y, 6.00), m["concrete"], solid=True)
    # Dark 16-sided circular sewer bore recess behind the face grate (strictly inside r_in = 1.00 m, zero corner bleed)
    cyl_between(b.seen, (0.0, pipe_center_y(0.0), 0.02), (0.0, pipe_center_y(0.0), -0.04),
                0.995, 16, m["iron_dark"], cap0=False, cap1=True)

    # 2. 15 concrete steps down land end: 0.20 m down, 0.40 m out, z = +6.00..+12.00 to y = 0.00 (180 seen, 180 solid)
    step_bot = -1.50
    for k in range(15):
        y_top = round(DECK_Y - (k + 1) * 0.20, 4)
        zc = 6.00 + (k + 0.5) * 0.40
        b.box((0.0, 0.5 * (step_bot + y_top), zc - 0.002), (5.00, y_top - step_bot, 0.404), m["concrete"], solid=False)
        b.hit((0.0, 0.5 * (step_bot + y_top), zc), (5.00, y_top - step_bot, 0.40))

    # 3. Round concrete pipe: 2.00 m inside, 2.40 m outside, z = 0.00 to -8.00 (16 sides seen = 128; 12 sides solid = 96)
    hollow_pipe_tube(b.seen, 0.02, pipe_center_y(0.0), -8.00, pipe_center_y(-8.0),
                     1.00, 1.20, 16, m["concrete"], smooth_curve=True)
    hollow_pipe_tube(b.solid, 0.00, pipe_center_y(0.0), -8.00, pipe_center_y(-8.0),
                     1.00, 1.20, 12, m["concrete"], smooth_curve=False)

    # 4. Two concrete saddles at z = -2.50 m and z = -6.50 m down to y = -5.50 m, keeping 2.0 m bore clear (72 seen, 24 solid)
    for sz in (-2.50, -6.50):
        yc = pipe_center_y(sz)
        y_base_top = yc - 1.12  # sits cleanly against outer pipe bottom, strictly below r_in = 1.00 floor!
        b.box((0.0, 0.5 * (BED_Y + y_base_top), sz), (2.84, y_base_top - BED_Y, 0.76), m["concrete_dark"])
        for sx in (-1.0, 1.0):
            b.box((sx * 1.23, 0.5 * (y_base_top - 0.10 + yc - 0.06), sz),
                  (0.38, (yc - 0.06) - (y_base_top - 0.10), 0.72), m["concrete"])
        b.hit((0.0, 0.5 * (BED_Y + y_base_top), sz), (2.84, y_base_top - BED_Y, 0.76))

    # 5. Grate of bars closing the pipe at the face z = -0.10 m inside the pipe collar (60 seen; 1 plate = 12 solid)
    yc0 = pipe_center_y(0.0)
    for gx in (-0.66, -0.22, 0.22, 0.66):
        half_h = math.sqrt(max(0.1, 0.99 * 0.99 - gx * gx))
        b.box((gx, yc0, -0.10), (0.055, 2.0 * half_h, 0.055), m["iron_dark"])
    b.box((0.0, yc0, -0.10), (1.96, 0.055, 0.06), m["iron_dark"])
    b.hit((0.0, yc0, -0.08), (1.96, 1.96, 0.16))

    # 6. Round 16-sided steel flap at the mouth (z = -8.00 m), hinged at top and stuck open at 60 deg (84 seen, 12 solid)
    yc_mouth = pipe_center_y(-8.0)  # +1.30 m
    hinge_y, hinge_z = yc_mouth + 1.18, -8.02
    ang_open = math.radians(60.0)  # 60 degrees from vertical, swung outward (-Z)
    arm = 1.16
    fc_y = hinge_y - arm * math.cos(ang_open)
    fc_z = hinge_z - arm * math.sin(ang_open)
    # Normal of tilted flap disc (0.07 m thick -> +/-0.035 m along normal)
    ny, nz = math.sin(ang_open), -math.cos(ang_open)
    cyl_between(
        b.seen,
        (0.0, fc_y - 0.035 * ny, fc_z - 0.035 * nz),
        (0.0, fc_y + 0.035 * ny, fc_z + 0.035 * nz),
        1.10, 16, m["steel"], cap0=True, cap1=True,
    )
    # Hinge block on pipe crown + central heavy steel hinge strap arm across back of flap
    b.box((0.0, hinge_y + 0.04, -7.94), (0.48, 0.14, 0.22), m["iron_dark"])
    tip_y = hinge_y - 1.95 * math.cos(ang_open) + 0.06 * ny
    tip_z = hinge_z - 1.95 * math.sin(ang_open) + 0.06 * nz
    b.beam((0.0, hinge_y + 0.02, hinge_z + 0.04), (0.0, tip_y, tip_z), 0.14, 0.07, m["iron_dark"])
    # Solid tilted box for the 60-deg open flap
    b.beam((0.0, hinge_y, hinge_z), (0.0, hinge_y - 2.22 * math.cos(ang_open), hinge_z - 2.22 * math.sin(ang_open)),
           2.10, 0.12, m["steel"], solid=True, seen=False)

    # 7. Pipe rail 1.07 m high round the +3.00 m deck, open at the steps (+Z) and over the pipe crown (x = -0.70..+0.70)
    r_pipe = 0.028  # 5.6 cm (< 10 cm -> 8 sides smooth)
    y_top_r = DECK_Y + 1.04
    y_mid_r = DECK_Y + 0.54
    # Eight vertical pipe posts (buried ends -> 8 x 16 = 128 seen)
    posts = [
        (-2.38, 5.90), (-2.38, 3.00), (-2.38, 0.10), (-0.72, 0.10),
        (2.38, 5.90), (2.38, 3.00), (2.38, 0.10), (0.72, 0.10),
    ]
    for px, pz in posts:
        cyl_between(b.seen, (px, DECK_Y - 0.03, pz), (px, y_top_r, pz), r_pipe, 8, m["steel"], cap0=False, cap1=False)

    # Side rails (-X and +X)
    for sx in (-1.0, 1.0):
        rx = sx * 2.38
        cyl_between(b.seen, (rx, y_top_r, 5.94), (rx, y_top_r, 0.07), r_pipe, 8, m["steel"], cap0=True, cap1=True)
        cyl_between(b.seen, (rx, y_mid_r, 5.90), (rx, y_mid_r, 0.10), r_pipe, 8, m["steel"], cap0=False, cap1=False)
        b.hit((sx * 2.40, DECK_Y + 0.535, 3.00), (0.22, 1.07, 5.96))

    # Front wing rails (z = +0.10, leaving 1.44 m open step-down over pipe crown)
    for sx in (-1.0, 1.0):
        x_out, x_in = sx * 2.38, sx * 0.72
        cyl_between(b.seen, (x_out, y_top_r, 0.10), (x_in, y_top_r, 0.10), r_pipe, 8, m["steel"], cap0=False, cap1=True)
        cyl_between(b.seen, (x_out, y_mid_r, 0.10), (x_in, y_mid_r, 0.10), r_pipe, 8, m["steel"], cap0=False, cap1=False)
        b.hit((0.5 * (x_out + x_in), DECK_Y + 0.535, 0.10), (abs(x_out - x_in) + 0.10, 1.07, 0.22))

    # 8. Blank `sign_panel` plate (0.60 x 0.40 m) on the rail over the pipe (+X wing, x = +0.74..+1.34)
    b.box((1.04, DECK_Y + 0.62, 0.10), (0.60, 0.40, 0.04), m["iron_dark"],
          faces={"back": m["sign_panel"], "front": m["sign_panel"]})

    notes = (
        "Oxgate storm sewer outfall (`kit_water_outfall`, zero on water's surface at headwall face): "
        "5.0 x 6.0 m concrete headwall block (deck y = +3.00 m, closed to y = -5.50 m) with 15 landward "
        "steps (0.20 x 0.40 m to y = 0 at z = +12.0 m), 8.0 m round 16-sided walkable concrete pipe "
        "(2.00 m inside, 2.40 m outside, floor +0.40 m at face to +0.30 m at mouth) on two concrete "
        "saddles (z = -2.5 and -6.5 m to y = -5.50 m), face bar grate, 60-degree stuck-open round "
        "16-sided steel flap gate, 1.07 m pipe rail open at steps and pipe crown, and blank 0.60 x 0.40 m "
        "`sign_panel` on the rail over the pipe."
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

    # Headwall block (12) + sloped land-steps wedge (12) + two saddle piers (24) = 48 tris
    bf.box((0.0, 0.5 * (BED_Y + DECK_Y), 3.00), (5.00, DECK_Y - BED_Y, 6.00), m["concrete"])
    step_pts = [(-2.50, 12.00), (2.50, 12.00), (2.50, 6.00), (-2.50, 6.00)]
    bf.slab(step_pts, -1.50, DECK_Y, m["concrete"], solid=False,
            bottom_y=[-1.50, -1.50, -1.50, -1.50], top_y=[0.00, 0.00, DECK_Y, DECK_Y])
    for sz in (-2.50, -6.50):
        yc = pipe_center_y(sz)
        bf.box((0.0, 0.5 * (BED_Y + yc), sz), (2.80, yc - BED_Y, 0.76), m["concrete_dark"])

    # 16-sided smooth outer pipe barrel (back buried in headwall -> 46 tris) + 12-sided 60-deg open flap disc (44 tris) -> 138 <= 140 tris
    cyl_between(bf.seen, (0.0, pipe_center_y(0.0), 0.05), (0.0, pipe_center_y(-8.0), -8.00),
                1.20, 16, m["concrete"], cap0=False, cap1=True)
    yc_mouth = pipe_center_y(-8.0)
    hinge_y, hinge_z = yc_mouth + 1.18, -8.02
    ang_open = math.radians(60.0)
    fc_y = hinge_y - 1.16 * math.cos(ang_open)
    fc_z = hinge_z - 1.16 * math.sin(ang_open)
    ny, nz = math.sin(ang_open), -math.cos(ang_open)
    cyl_between(bf.seen, (0.0, fc_y - 0.04 * ny, fc_z - 0.04 * nz), (0.0, fc_y + 0.04 * ny, fc_z + 0.04 * nz),
                1.10, 12, m["steel"], cap0=True, cap1=True)

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_outfall: concrete bank block, 16-sided pipe on two saddles and half-open steel flap, no solid.",
    )
    assert rec["triangles"] <= 140, "far triangles %d > 140" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 900, "seen triangles %d > 900" % seen_t
    assert solid_t <= 400, "solid triangles %d > 400" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    min_gy = min(v.co.z for v in b.seen.mesh.vertices)
    assert abs(min_gy - BED_Y) < 1e-3, "min y %.3f != -5.50" % min_gy


def make_temp_water_plane(size=180.0):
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
    data.lens, data.clip_end = 33, 600
    cam = bpy.data.objects.new("WaterCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = (
        ("front", (12.8, 5.4, -17.5), (0.0, 1.55, 0.6)),
        ("back", (-0.95, DECK_Y + 1.70, 5.40), (0.15, 1.65, -8.5)),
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
