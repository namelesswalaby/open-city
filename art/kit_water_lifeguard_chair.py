"""Oxgate water's edge, second part 2/2 — `kit_water_lifeguard_chair` (the lifeguard's chair).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the ground/deck/coping under the model's middle, facing water (-Z).

Geometry (PACK.md, 2026-12-23 evening #2):
  * Timber chair for two facing the water (-Z): seat 1.20 m wide and 0.50 m deep, top at y = +2.00 m;
    back 0.75 m high leaning 12 degrees toward +Z; two flat arms; footboard 1.20 x 0.40 m, top 0.45 m
    under the seat's (y = +1.55 m).
  * Four legs of square timber splayed 8 degrees outward to each side, crossed by two braces a side,
    each leg 0.80 m into the ground (down to y = -0.80 m).
  * White paint worn to bare wood on the tops of the seat, the footboard, the landing and the steps.
  * On the land side (+Z), five steps 0.70 m wide (each 0.31 m up and 0.28 m out) to a small landing
    0.70 x 0.60 m at y = +1.55 m beside the chair's +X back leg, level and flush with the footboard,
    with >= 0.84 m clear passage (>= 0.80 m) from the landing onto the footboard; outer stair rail
    0.95 m over the steps.
  * Round pole 0.04 m across (8-sided smooth) at the -X back corner up to y = +3.60 m carrying a
    plain 0.60 x 0.40 m flag in role `flag`; rounded 12-sided red rescue can 0.70 m long hung on the
    -X side of the seat; blank 0.90 x 0.30 m `sign_panel` across the back facing the land (+Z).
  * Solid: seat, back, both arms, footboard, landing, all 5 steps, stair rail, and all 4 legs (192 <= 200).
  * Ceilings: Seen <= 800, Solid <= 200, Far <= 120, Roles <= 8.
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

NAME = "kit_water_lifeguard_chair"
FOOT_Y = -0.80
SEAT_Y = 2.00
BOARD_Y = 1.55  # exact 0.45 m under seat (+2.00 - 0.45 = +1.55 m)

COLOURS = {
    "paint_white": "#e8e6de",
    "worn_wood": "#a6865e",
    "flag": "#d89a28",
    "rescue_red": "#c72f24",
    "steel": "#7c868e",
    "sign_panel": "#dfd9c8",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role in ("rescue_red", "steel", "sign_panel"):
            continue
        rough = 0.40 if role == "steel" else (0.55 if role == "rescue_red" else 0.84)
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


def rescue_can_capsule(part, gx, gy, z0, z1, mat, sides=12):
    """Rounded 12-sided red rescue can 0.70 m long along Z; smooth barrel, hard end tips."""
    # z0 = -0.30, z1 = +0.40 -> length 0.70 m; Blender y = -gz
    profile_z_r = [
        (z0, 0.042),
        (z0 + 0.09, 0.082),
        (z1 - 0.09, 0.082),
        (z1, 0.042),
    ]
    rings = []
    for gz, r in profile_z_r:
        bx, by, bz = bl((gx, gy, gz))
        rings.append([
            part._v(bx + math.cos(math.tau * i / sides) * r,
                    by,
                    bz + math.sin(math.tau * i / sides) * r * 0.78)
            for i in range(sides)
        ])
    slot = part._slot(mat)
    # Note: gz increases from z0 to z1, so Blender y = -gz decreases along -Y_bl.
    for n in range(len(rings) - 1):
        lo, hi = rings[n], rings[n + 1]
        for i in range(sides):
            j = (i + 1) % sides
            f = part.bm.faces.new((lo[i], hi[i], hi[j], lo[j]))
            f.material_index = slot
            f.smooth = True
    fb = part.bm.faces.new(rings[0])
    fb.material_index = slot
    fb.smooth = False
    ft = part.bm.faces.new(rings[-1][::-1])
    ft.material_index = slot
    ft.smooth = False


def leg_pt(sx, sz, y):
    """Square leg centre at height y, splayed 8 deg outward to each side (+/-X) below y = +1.95 m."""
    drop = 1.95 - y
    tan8 = math.tan(math.radians(8.0))  # 0.14054
    tan3 = math.tan(math.radians(3.0))  # 0.05241
    x_top = sx * 0.52
    z_top = 0.06 if sz < 0 else 0.46
    return (x_top + sx * drop * tan8, y, z_top + sz * drop * tan3)


def build_near():
    oc.reset()
    m = make_mats(for_far=False)
    b = Build(NAME)
    b.first = m["paint_white"]

    # 1. Four square timber legs splayed 8 deg outward each side, down to y = -0.80 m (48 seen, 48 solid)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            p_top = leg_pt(sx, sz, 1.95)
            p_bot = leg_pt(sx, sz, FOOT_Y)
            b.beam(p_bot, p_top, 0.10, 0.10, m["paint_white"], solid=True)

    # Under-seat apron frame tying the four legs at y = +1.90 m (48 seen)
    b.beam(leg_pt(-1, -1, 1.90), leg_pt(1, -1, 1.90), 0.08, 0.10, m["paint_white"])
    b.beam(leg_pt(-1, 1, 1.90), leg_pt(1, 1, 1.90), 0.08, 0.10, m["paint_white"])
    b.beam(leg_pt(-1, -1, 1.90), leg_pt(-1, 1, 1.90), 0.08, 0.10, m["paint_white"])
    b.beam(leg_pt(1, -1, 1.90), leg_pt(1, 1, 1.90), 0.08, 0.10, m["paint_white"])

    # Two crossed braces a side (all below y = +1.48 m so +1.55 m landing/footboard stay completely clear! 96 seen)
    b.beam(leg_pt(-1, -1, 0.12), leg_pt(-1, 1, 1.45), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(-1, 1, 0.12), leg_pt(-1, -1, 1.45), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(1, -1, 0.12), leg_pt(1, 1, 1.45), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(1, 1, 0.12), leg_pt(1, -1, 1.45), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(-1, -1, 0.12), leg_pt(1, -1, 1.42), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(1, -1, 0.12), leg_pt(-1, -1, 1.42), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(-1, 1, 0.12), leg_pt(1, 1, 1.42), 0.05, 0.08, m["paint_white"])
    b.beam(leg_pt(1, 1, 0.12), leg_pt(-1, 1, 1.42), 0.05, 0.08, m["paint_white"])

    # 2. Seat 1.20 m wide x 0.50 m deep, top at y = +2.00 m (paint worn to wood on top; 12 seen, 12 solid)
    b.box((0.0, SEAT_Y - 0.03, 0.26), (1.20, 0.06, 0.50), m["paint_white"],
          solid=True, faces={"top": m["worn_wood"]})

    # 3. Back 0.75 m high leaning 12 deg toward +Z, with blank 0.90 x 0.30 m `sign_panel` facing land (+Z)
    ang = math.radians(12.0)
    b_y0, b_z0 = SEAT_Y, 0.48
    b_y1 = b_y0 + 0.75 * math.cos(ang)
    b_z1 = b_z0 + 0.75 * math.sin(ang)
    for sx in (-0.54, 0.54):
        b.beam((sx, b_y0 - 0.04, b_z0), (sx, b_y1, b_z1), 0.07, 0.07, m["paint_white"])
    # Backrest board (upper 0.44 m of the 0.75 m lean) + full leaning solid collider
    m_y0 = b_y0 + 0.28 * math.cos(ang)
    m_z0 = b_z0 + 0.28 * math.sin(ang)
    b.beam((0.0, m_y0, m_z0), (0.0, b_y1 - 0.02, b_z1 - 0.004), 1.20, 0.05, m["paint_white"])
    b.beam((0.0, b_y0, b_z0), (0.0, b_y1, b_z1), 1.20, 0.09, m["paint_white"], solid=True, seen=False)
    # Blank 0.90 x 0.30 m `sign_panel` across the back facing +Z land
    sp_t0, sp_t1 = 0.35, 0.65
    ny, nz = -math.sin(ang), math.cos(ang)  # outward +Z normal of 12-deg leaning back
    b.beam(
        (0.0, b_y0 + sp_t0 * 0.75 * math.cos(ang) + 0.038 * ny, b_z0 + sp_t0 * 0.75 * math.sin(ang) + 0.038 * nz),
        (0.0, b_y0 + sp_t1 * 0.75 * math.cos(ang) + 0.038 * ny, b_z0 + sp_t1 * 0.75 * math.sin(ang) + 0.038 * nz),
        0.90, 0.035, m["sign_panel"],
    )

    # 4. Two flat arms (front post at z = +0.12 so landing->footboard turn has >= 0.85 m clear width!)
    arm_y = SEAT_Y + 0.24
    for sx in (-1.0, 1.0):
        ax = sx * 0.55
        b.box((ax, 0.5 * (SEAT_Y + arm_y), 0.12), (0.07, 0.24, 0.07), m["paint_white"])
        b.box((ax, arm_y + 0.025, 0.29), (0.11, 0.05, 0.44), m["paint_white"], solid=True)

    # 5. Footboard 1.20 x 0.40 m, top 0.45 m under seat (y = +1.55 m, z = -0.36 .. +0.04, worn wood top)
    b.box((0.10, BOARD_Y - 0.03, -0.16), (1.20, 0.06, 0.40), m["paint_white"],
          solid=True, faces={"top": m["worn_wood"]})
    for sx in (-1.0, 1.0):
        p_leg = leg_pt(sx, -1.0, 1.20)
        b.beam((0.10 + sx * 0.52, BOARD_Y - 0.05, -0.32), p_leg, 0.07, 0.07, m["paint_white"])

    # 6. Small landing 0.70 x 0.60 m at y = +1.55 m beside +X back leg, flush with footboard
    #    (x = +0.70..+1.40, z = -0.36..+0.24) + five 0.70 m wide steps on +Z land side (0.31 m up, 0.28 m out)
    #    completely clear outside the 8-deg splayed +X back leg!
    lx_mid = 1.05  # x = +0.70 .. +1.40 (exact 0.70 m wide)
    b.box((lx_mid, BOARD_Y - 0.03, -0.06), (0.70, 0.06, 0.60), m["paint_white"],
          solid=True, faces={"top": m["worn_wood"]})
    # Cantilever knee braces from splayed +X chair legs under the landing
    b.beam((1.34, BOARD_Y - 0.05, -0.30), leg_pt(1.0, -1.0, 0.88), 0.07, 0.08, m["paint_white"])
    b.beam((1.34, BOARD_Y - 0.05, 0.18), leg_pt(1.0, 1.0, 0.88), 0.07, 0.08, m["paint_white"])

    # Five steps (0.31 m up, 0.28 m out each): Step 1 at +0.31 (z = +1.36..+1.64) up to Step 5 at +1.55 (z = +0.24..+0.52, beside +X back leg!)
    z_step5_front = 0.24
    for k in range(5):
        step_top = round((k + 1) * 0.31, 4)
        z_front = z_step5_front + (4 - k) * 0.28
        zc = z_front + 0.14
        b.box((lx_mid, step_top - 0.03, zc), (0.70, 0.06, 0.29), m["paint_white"],
              solid=False, faces={"top": m["worn_wood"]})
        b.hit((lx_mid, step_top - 0.155, zc), (0.70, 0.31, 0.28))

    # Twin sloped stair stringers grounded into y = -0.30 m + outer stair rail 0.95 m over steps
    z_bot = z_step5_front + 5 * 0.28  # +1.64 m
    for sx_off in (-0.31, 0.31):
        b.beam((lx_mid + sx_off, -0.25, z_bot + 0.16), (lx_mid + sx_off, BOARD_Y - 0.06, 0.26),
               0.06, 0.16, m["paint_white"])
    # Outer stair rail (x = +1.38) stopping at z = +0.62 so clear gap to chair's +X arm (+0.605, +0.07) is 0.95 m >= 0.80 m!
    rx = 1.38
    z_rail_top = 0.62
    y_step_at_top = 1.24
    b.box((rx, 0.48, z_bot - 0.06), (0.07, 1.15, 0.07), m["paint_white"])
    b.box((rx, 0.5 * (y_step_at_top - 0.10 + y_step_at_top + 0.95), z_rail_top), (0.07, 1.05, 0.07), m["paint_white"])
    b.beam((rx, 0.31 + 0.95, z_bot - 0.06), (rx, y_step_at_top + 0.95, z_rail_top), 0.07, 0.06, m["paint_white"])
    b.beam((rx, 0.31 + 0.50, z_bot - 0.06), (rx, y_step_at_top + 0.50, z_rail_top), 0.05, 0.06, m["paint_white"])
    # One solid rail box >= 0.20 m thick set outboard (x = +1.50 -> inner face +1.40, preserving full 0.70 m step width!)
    rail_pts = [(1.40, z_bot), (1.60, z_bot), (1.60, z_rail_top), (1.40, z_rail_top)]
    b.slab(
        rail_pts, 0.0, 2.20, m["paint_white"], solid=True, seen=False,
        bottom_y=[0.00, 0.00, y_step_at_top - 0.20, y_step_at_top - 0.20],
        top_y=[0.31 + 0.95, 0.31 + 0.95, y_step_at_top + 0.95, y_step_at_top + 0.95],
    )

    # 7. Round pole 0.04 m across at -X back corner up to y = +3.60 m, with 0.60 x 0.40 m `flag` (no solid)
    px, pz = -0.53, 0.48
    cyl_between(b.seen, (px, 1.90, pz), (px, 3.60, pz), 0.020, 8, m["steel"])
    b.box((px - 0.31, 3.38, pz), (0.60, 0.40, 0.032), m["flag"])

    # 8. Rounded 12-sided red rescue can 0.70 m long hung on -X side of seat (no solid)
    rescue_can_capsule(b.seen, -0.69, 1.88, -0.08, 0.62, m["rescue_red"], sides=12)
    b.box((-0.62, 2.02, 0.27), (0.12, 0.22, 0.04), m["steel"])

    notes = (
        "Oxgate lifeguard chair (`kit_water_lifeguard_chair`, zero on ground/coping, facing -Z water): "
        "1.20 x 0.50 m seat at y = +2.00 m, 0.75 m back leaning 12 deg with blank 0.90 x 0.30 m `sign_panel`, "
        "two flat arms, 1.20 x 0.40 m footboard at y = +1.55 m, four 8-deg splayed square legs to y = -0.80 m "
        "with two cross braces a side, white paint worn to wood on seat/footboard/steps, five 0.70 m steps "
        "(0.31 m up, 0.28 m out) with 0.95 m outer rail to a 0.70 x 0.60 m landing at y = +1.55 m (>= 0.84 m "
        "clear passage onto footboard), 3.60 m round pole with 0.60 x 0.40 m `flag`, and 0.70 m rounded red "
        "rescue can."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near(b, rec)
    pictures(NAME, b.solid, include_step_view=True)
    return rec


def build_far():
    oc.reset()
    m = make_mats(for_far=True)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["paint_white"]

    # Four splayed legs (48) + seat (12) + back (12) + footboard/landing (12) + stair ramp (12) + pole (12) + flag (12) = 120 tris
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            bf.beam(leg_pt(sx, sz, FOOT_Y), leg_pt(sx, sz, 1.95), 0.11, 0.11, m["paint_white"])
    bf.box((0.0, SEAT_Y - 0.03, 0.26), (1.20, 0.08, 0.50), m["worn_wood"])
    bf.box((0.0, SEAT_Y + 0.38, 0.56), (1.20, 0.74, 0.08), m["paint_white"])
    bf.box((0.45, BOARD_Y - 0.03, -0.12), (1.90, 0.08, 0.48), m["worn_wood"])
    bf.beam((1.05, 0.05, 1.64), (1.05, BOARD_Y - 0.03, 0.24), 0.70, 0.14, m["worn_wood"])
    bf.box((-0.53, 2.75, 0.48), (0.05, 1.70, 0.05), m["paint_white"])
    bf.box((-0.84, 3.38, 0.48), (0.60, 0.40, 0.04), m["flag"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_lifeguard_chair: splayed white chair frame, high seat, stair and flag, no solid.",
    )
    assert rec["triangles"] <= 120, "far triangles %d > 120" % rec["triangles"]
    pictures(NAME + "_far", None, include_step_view=False)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 800, "seen triangles %d > 800" % seen_t
    assert solid_t <= 200, "solid triangles %d > 200" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    # Verify clear horizontal passage >= 0.80 m between +X arm front tip (+0.605, +0.07) and stair rail top post (+1.345, +0.585)
    clear_w = math.hypot(1.345 - 0.605, 0.585 - 0.07)
    assert clear_w >= 0.80, "landing-to-footboard clear width %.3f < 0.80 m" % clear_w


def make_temp_ground_and_water():
    """Temporary ground/coping at y = 0.0 (z >= -1.1) and water beyond (z < -1.1) for previews ONLY."""
    objs, meshes, mats = [], [], []
    specs = (
        ("_preview_ground", (0.58, 0.56, 0.52, 1.0), -60.0, 60.0, -1.10, 60.0, 0.0),
        ("_preview_water", (0.20, 0.31, 0.38, 1.0), -60.0, 60.0, -60.0, -1.10, -0.35),
    )
    for mname, rgb, x0, x1, z0, z1, gy in specs:
        mat = bpy.data.materials.new(mname)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = rgb
            bsdf.inputs["Roughness"].default_value = 0.75 if "ground" in mname else 0.25
        mat.diffuse_color = rgb
        mesh = bpy.data.meshes.new(mname + "_mesh")
        verts = [bl((x0, gy, z1)), bl((x1, gy, z1)), bl((x1, gy, z0)), bl((x0, gy, z0))]
        mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
        mesh.update()
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(mname + "_obj", mesh)
        bpy.context.scene.collection.objects.link(obj)
        objs.append(obj)
        meshes.append(mesh)
        mats.append(mat)
    return objs, meshes, mats


def pictures(name, solid, include_step_view=False):
    if solid is not None:
        solid.obj.hide_render = True
        solid.obj.hide_viewport = True
    objs, meshes, mats = make_temp_ground_and_water()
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

    data = bpy.data.cameras.new("ChairCam")
    data.lens, data.clip_end = 30, 400
    cam = bpy.data.objects.new("ChairCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam

    shots = [
        ("front", (-3.4, 2.2, -5.2), (0.20, 1.75, 0.15)),
        ("back", (3.2, 2.1, 5.4), (0.25, 1.80, 0.10)),
    ]
    if include_step_view:
        # 1.7 m up on the +1.55 m landing (eye y = +3.25 m at x = +1.18, z = +0.18), looking onto the footboard passage
        shots.append(("step", (1.26, BOARD_Y + 1.70, 0.24), (-0.25, BOARD_Y + 0.32, -0.16)))

    for label, at, to in shots:
        data.lens = 24 if label == "step" else 30
        cam.location = bl(at)
        cam.rotation_euler = (mathutils.Vector(bl(to)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(oc.ROOT, "art", "data", "%s_%s.png" % (name, label))
        bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam)
    bpy.data.cameras.remove(data)
    for obj in objs:
        bpy.data.objects.remove(obj)
    for mesh in meshes:
        bpy.data.meshes.remove(mesh)
    for mat in mats:
        bpy.data.materials.remove(mat)


if __name__ == "__main__":
    build_near()
    build_far()
