"""Oxgate waterside kit 2/6 — `kit_water_fishing_pier` (fixed timber fishing pier with wide head).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the water's surface at the water's edge under the walk's middle.

Geometry (PACK.md, Oxgate's waterside kit #2):
  * Timber walk 2.40 m wide (x = -1.20 .. +1.20), deck top at y = +0.90 m, from z = +3.00 m on
    the land out to z = -21.00 m. Four steps at the land end (0.20 m down, 0.30 m out each,
    z = +3.00 .. +4.20) down to y = +0.10 m (closed below to y = -1.50 m).
  * Asymmetric wide head 9.60 m along shore and 3.60 m out (x = -3.00 .. +6.60, z = -21.00 .. -24.60)
    at y = +0.90 m.
  * Round timber piles 0.30 m across (12-sided, smooth round the curve, hard at ends, down to
    y = -5.50 m): 8 pairs every 3.0 m under the walk (z = +3.0 down to -18.0) and 8 piles (4 pairs)
    under the head, each pair braced with one diagonal board; each pile one box in `solid-colonly`.
  * Sawn timber rail 1.07 m high (y = +0.90 .. +1.97 m), posts every 2.4 m, 0.14 m flat top board
    and two rails under it, set to the outside so clear walk stays 2.40 m; open only at the land
    end and at the 1.20 m stage stair gap.
  * On the head: at -X end a fish-cleaning table (1.80 x 0.70 m, 0.90 m high) under a 2.40 x 1.60 m
    tin gable roof on four posts (ridge 2.90 m over deck = y +3.80 m, solid roof); a 2.40 m bench
    (seat 0.45 m over deck = y +1.35 m) against the land-side rail; a 4.0 m lamp standard at the
    outer +X corner and a second standard where the walk leaves the land, each with a round 12-sided
    `lamp` globe.
  * Lower swimmer/boat stage on the head's land side at +X (2.40 x 1.20 m at y = +0.30 m) with
    three 0.20 m steps up to the +0.90 m deck through a 1.20 m gap in the rail.
  * Blank `sign_panel` board (0.90 x 0.60 m) on a post at the land end.
  * Ceilings: Seen <= 2,400, Solid <= 600, Far <= 240, Roles <= 8.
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

NAME = "kit_water_fishing_pier"
BED_Y = -5.50
DECK_Y = 0.90

COLOURS = {
    "timber": "#8d6f4f",
    "timber_dark": "#59432e",
    "tin_roof": "#808b92",
    "iron": "#2c3238",
    "lamp": "#f5e6b5",
    "sign_panel": "#ece7da",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role in ("lamp", "sign_panel"):
            continue
        rough = 0.22 if role == "lamp" else (0.40 if role in ("tin_roof", "iron") else 0.86)
        m[role] = oc.mat(role, hex_col, rough=rough)
    return m


def cyl_y(part, gx, gz, y0, y1, radius, sides, mat):
    """Vertical round cylinder from y0 to y1; smooth round the curve, hard at flat ends."""
    bx, by, _ = bl((gx, 0.0, gz))
    ring0, ring1 = [], []
    for i in range(sides):
        ang = math.tau * i / sides
        dx = math.cos(ang) * radius
        dy = math.sin(ang) * radius
        ring0.append(part._v(bx + dx, by + dy, y0))
        ring1.append(part._v(bx + dx, by + dy, y1))
    slot = part._slot(mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
        f.material_index = slot
        f.smooth = True
    f0 = part.bm.faces.new(ring0[::-1])
    f0.material_index = slot
    f0.smooth = False
    f1 = part.bm.faces.new(ring1)
    f1.material_index = slot
    f1.smooth = False


def globe_lamp(part, gx, gz, y_base, radius, mat, sides=12):
    """Round 12-sided lamp globe; smooth round the curve, hard at end caps."""
    bx, by, _ = bl((gx, 0.0, gz))
    profile = [
        (y_base, radius * 0.52),
        (y_base + radius, radius),
        (y_base + 2.0 * radius, radius * 0.52),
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


def add_rail_run(b, m, p0, p1, post_ts, solid_off):
    """Sawn timber 1.07 m rail run from (x0, z0) to (x1, z1) on DECK_Y; 1 solid box set outside."""
    x0, z0 = p0
    x1, z1 = p1
    y_top = DECK_Y + 1.07
    # Flat 0.14 m top board to lean on + two rails under it (36 seen)
    b.beam((x0, y_top - 0.025, z0), (x1, y_top - 0.025, z1), 0.14, 0.05, m["timber"])
    b.beam((x0, DECK_Y + 0.68, z0), (x1, DECK_Y + 0.68, z1), 0.05, 0.09, m["timber"])
    b.beam((x0, DECK_Y + 0.34, z0), (x1, DECK_Y + 0.34, z1), 0.05, 0.09, m["timber"])
    # Square sawn posts at specified t positions in [0, 1]
    for t in post_ts:
        px = x0 + (x1 - x0) * t
        pz = z0 + (z1 - z0) * t
        b.box((px, DECK_Y + 0.51, pz), (0.09, 1.02, 0.09), m["timber_dark"])
    # Solid box >= 0.20 m thick set to the outside so clear walk width is preserved (12 solid)
    ox, oz = solid_off
    cx = 0.5 * (x0 + x1) + ox
    cz = 0.5 * (z0 + z1) + oz
    wx = abs(x1 - x0) + (0.14 if abs(x1 - x0) > 0.01 else 0.22)
    wz = abs(z1 - z0) + (0.14 if abs(z1 - z0) > 0.01 else 0.22)
    b.hit((cx, DECK_Y + 0.535, cz), (wx, 1.07, wz))


def build_near():
    oc.reset()
    m = make_mats(for_far=False)
    b = Build(NAME)
    b.first = m["timber"]

    # 1. Walk deck: 2.40 m clear wide (outer skirt 2.60 m for outboard rails), y = +0.90 m, z = +3.00..-21.00
    b.box((0.0, DECK_Y - 0.11, -9.00), (2.60, 0.22, 24.00), m["timber_dark"],
          solid=False, faces={"top": m["timber"]})
    b.hit((0.0, DECK_Y - 0.11, -9.00), (2.40, 0.22, 24.00))

    # Four land-end steps down (0.20 m each, 0.30 m out) from deck (+0.90) to y = +0.10 (z = +3.00..+4.20)
    for k in range(4):
        y_step = round(DECK_Y - (k + 1) * 0.20, 4)  # 0.70, 0.50, 0.30, 0.10
        zc = 3.00 + (k + 0.5) * 0.30
        y_bot = -1.50
        b.box((0.0, 0.5 * (y_bot + y_step), zc), (2.40, y_step - y_bot, 0.304), m["timber_dark"],
              solid=False, faces={"top": m["timber"]})
        b.hit((0.0, 0.5 * (y_bot + y_step), zc), (2.40, y_step - y_bot, 0.30))

    # 2. Asymmetric head deck: 9.60 m along shore x 3.60 m out (x = -3.00..+6.60, z = -21.00..-24.60)
    b.box((1.80, DECK_Y - 0.11, -22.80), (9.80, 0.22, 3.80), m["timber_dark"],
          solid=False, faces={"top": m["timber"]})
    b.hit((1.80, DECK_Y - 0.11, -22.80), (9.60, 0.22, 3.60))

    # 3. Lower boarding/swimmer stage on head's land side at +X end: exact 2.40 x 1.20 m at y = +0.30 m
    #    (x = +4.20..+6.60, z = -21.00..-19.80), with three 0.20 m steps (+0.30 -> +0.50 -> +0.70 -> +0.90)
    #    up through the 1.20 m rail gap (x = +4.20..+5.40)
    b.box((5.40, 0.21, -20.40), (2.40, 0.18, 1.20), m["timber_dark"], solid=True, faces={"top": m["timber"]})
    b.box((4.80, 0.40, -20.55), (1.20, 0.20, 0.304), m["timber"], solid=True)  # top +0.50
    b.box((4.80, 0.50, -20.85), (1.20, 0.40, 0.304), m["timber"], solid=True)  # top +0.70
    # Two heavy timber knee-brace struts supporting the lower stage's outer corners off the +X head piles
    b.beam((4.32, 0.20, -19.86), (3.40, -0.95, -21.25), 0.15, 0.15, m["timber_dark"])
    b.beam((6.48, 0.20, -19.86), (6.32, -0.95, -21.25), 0.15, 0.15, m["timber_dark"])

    # 4. Round timber piles 0.30 m across (12-sided, smooth barrel, down to y = -5.50 m):
    #    8 pairs every 3.0 m under the walk (z = +3.0..-18.0) and 8 piles (4 pairs) under the head
    walk_zs = (3.0, 0.0, -3.0, -6.0, -9.0, -12.0, -15.0, -18.0)
    for idx, pz in enumerate(walk_zs):
        for px in (-1.02, 1.02):
            cyl_y(b.seen, px, pz, BED_Y, DECK_Y - 0.18, 0.15, 12, m["timber_dark"])
            b.hit((px, 0.5 * (BED_Y + DECK_Y), pz), (0.30, DECK_Y - BED_Y, 0.30))
        # One diagonal sway-brace board per pair
        if idx % 2 == 0:
            b.beam((-1.02, 0.62, pz), (1.02, -0.42, pz), 0.06, 0.15, m["timber_dark"])
        else:
            b.beam((-1.02, -0.42, pz), (1.02, 0.62, pz), 0.06, 0.15, m["timber_dark"])

    head_xs = (-2.72, 0.30, 3.35, 6.32)
    for idx, px in enumerate(head_xs):
        for pz in (-21.28, -24.32):
            cyl_y(b.seen, px, pz, BED_Y, DECK_Y - 0.18, 0.15, 12, m["timber_dark"])
            b.hit((px, 0.5 * (BED_Y + DECK_Y), pz), (0.30, DECK_Y - BED_Y, 0.30))
        # One diagonal sway-brace board per head pair
        if idx % 2 == 0:
            b.beam((px, 0.62, -21.28), (px, -0.45, -24.32), 0.06, 0.15, m["timber_dark"])
        else:
            b.beam((px, -0.45, -21.28), (px, 0.62, -24.32), 0.06, 0.15, m["timber_dark"])

    # 5. Sawn timber 1.07 m rails (posts every 2.4 m, open only at land end and 1.20 m stage gap)
    walk_ts = [i / 10.0 for i in range(10)]  # 0.0 .. 0.9 (z = +3.0 .. -18.6; -21.0 is head rail post)
    add_rail_run(b, m, (-1.25, 3.00), (-1.25, -21.00), walk_ts, (-0.06, 0.0))
    add_rail_run(b, m, (1.25, 3.00), (1.25, -21.00), walk_ts, (0.06, 0.0))
    # Head perimeter rails
    add_rail_run(b, m, (-3.04, -21.00), (-1.25, -21.00), (0.0, 1.0), (0.0, 0.06))
    add_rail_run(b, m, (1.25, -21.00), (4.20, -21.00), (0.0, 1.0), (0.0, 0.06))
    # [1.20 m open gap from x = +4.20 to +5.40 for lower stage steps]
    add_rail_run(b, m, (5.40, -21.00), (6.64, -21.00), (0.0, 1.0), (0.0, 0.06))
    add_rail_run(b, m, (-3.04, -21.00), (-3.04, -24.64), (0.5, 1.0), (-0.06, 0.0))
    add_rail_run(b, m, (6.64, -21.00), (6.64, -24.64), (0.5, 1.0), (0.06, 0.0))
    add_rail_run(b, m, (-3.04, -24.64), (6.64, -24.64), (0.25, 0.50, 0.75), (0.0, -0.06))

    # 6. Fish-cleaning table (1.80 x 0.70 m, 0.90 m high) under a 2.40 x 1.60 m tin roof on 4 posts
    #    at the head's -X end (ridge 2.90 m over deck = y +3.80 m)
    tcx, tcz = -1.65, -23.45
    b.box((tcx, DECK_Y + 0.87, tcz), (1.80, 0.06, 0.70), m["tin_roof"])
    b.box((tcx, DECK_Y + 0.95, tcz - 0.32), (1.80, 0.12, 0.05), m["tin_roof"])
    for lx in (-0.78, 0.78):
        b.box((tcx + lx, DECK_Y + 0.42, tcz), (0.10, 0.84, 0.62), m["timber_dark"])
    b.hit((tcx, DECK_Y + 0.45, tcz), (1.80, 0.90, 0.70))

    eave_y = DECK_Y + 2.42  # 3.32 m; ridge rise 0.48 m -> y = 3.80 m (exact 2.90 m over deck!)
    for sx in (-1.08, 1.08):
        for sz in (-0.68, 0.68):
            b.box((tcx + sx, 0.5 * (DECK_Y + eave_y), tcz + sz), (0.11, eave_y - DECK_Y, 0.11), m["timber_dark"])
    b.gable((tcx, eave_y, tcz), (2.40, 1.60), 0.48, m["tin_roof"], ridge="x", ends=m["timber_dark"], solid=True)

    # 7. Bench 2.40 m long against the land-side rail (seat 0.45 m over deck = y +1.35 m, depth 0.42 m)
    bcx, bcz = 2.72, -21.30
    b.box((bcx, DECK_Y + 0.42, bcz), (2.40, 0.06, 0.42), m["timber"])
    b.box((bcx, DECK_Y + 0.74, bcz + 0.19), (2.40, 0.24, 0.05), m["timber"])
    for lx in (-1.02, 1.02):
        b.box((bcx + lx, DECK_Y + 0.20, bcz), (0.10, 0.40, 0.38), m["timber_dark"])
    b.hit((bcx, DECK_Y + 0.225, bcz), (2.40, 0.45, 0.42))

    # 8. Two 4.0 m lamp standards with round 12-sided `lamp` globes (no shared corners, 28 m apart):
    #    one at outer +X corner of head, one where the walk leaves the land
    lamp_pts = ((6.48, -24.48), (-1.25, 2.85))
    for lx, lz in lamp_pts:
        cyl_y(b.seen, lx, lz, DECK_Y, DECK_Y + 3.70, 0.045, 8, m["iron"])
        globe_lamp(b.seen, lx, lz, DECK_Y + 3.70, 0.15, m["lamp"], sides=12)
        b.hit((lx, DECK_Y + 2.00, lz), (0.22, 4.00, 0.22))

    # 9. Blank `sign_panel` board (0.90 x 0.60 m) on a post at the land end
    b.box((1.62, 0.20, 3.15), (0.12, 2.80, 0.12), m["timber_dark"], solid=True)
    b.box((1.62, 1.48, 3.23), (0.90, 0.60, 0.05), m["timber_dark"], faces={"front": m["sign_panel"]})

    notes = (
        "Oxgate county timber fishing pier (`kit_water_fishing_pier`, zero on water's surface): "
        "2.40 m wide walk at y = +0.90 m from z = +3.00 m (four 0.20 x 0.30 m steps to +0.10 m) "
        "out to z = -21.00 m, asymmetric 9.60 x 3.60 m head (x = -3.00..+6.60, z = -21.00..-24.60), "
        "24 round 12-sided 0.30 m piles to y = -5.50 m in braced pairs, 1.07 m sawn timber rail, "
        "lower 2.40 x 1.20 m stage at y = +0.30 m with three 0.20 m steps, covered fish-cleaning "
        "table (2.40 x 1.60 m tin gable roof, ridge +2.90 m over deck), 2.40 m bench, two 4.0 m "
        "lamp standards with round 12-sided `lamp` globes, and blank 0.90 x 0.60 m `sign_panel`."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(for_far=True)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["timber"]

    # Walk deck, land steps block, head deck, lower stage (48 tris)
    bf.box((0.0, DECK_Y - 0.11, -9.00), (2.50, 0.22, 24.00), m["timber"])
    bf.box((0.0, -0.35, 3.60), (2.40, 1.05, 1.20), m["timber_dark"])
    bf.box((1.80, DECK_Y - 0.11, -22.80), (9.70, 0.22, 3.70), m["timber"])
    bf.box((5.40, 0.5 * (BED_Y + 0.30), -20.40), (2.40, 0.30 - BED_Y, 1.20), m["timber_dark"],
           faces={"top": m["timber"]})

    # Four key 12-sided round piles for far-LOD silhouette (4 x 44 = 176 tris)
    for px, pz in ((0.0, -9.0), (-2.72, -24.32), (6.32, -24.32)):
        cyl_y(bf.seen, px, pz, BED_Y, DECK_Y - 0.18, 0.18, 12, m["timber_dark"])

    # Shelter gable + 2 support frames + table + outer lamp standard (5 x 12 = 60 tris) -> 48 + 132 + 60 = 240 tris
    tcx, tcz = -1.65, -23.45
    eave_y = DECK_Y + 2.42
    for sx in (-1.05, 1.05):
        bf.box((tcx + sx, 0.5 * (DECK_Y + eave_y), tcz), (0.12, eave_y - DECK_Y, 1.36), m["timber_dark"])
    bf.gable((tcx, eave_y, tcz), (2.40, 1.60), 0.48, m["tin_roof"], ridge="x", ends=m["timber_dark"], solid=False)
    bf.box((tcx, DECK_Y + 0.45, tcz), (1.80, 0.90, 0.70), m["tin_roof"])
    bf.box((6.48, DECK_Y + 2.00, -24.48), (0.14, 4.00, 0.14), m["iron"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_fishing_pier: long timber walk, asymmetric head, shelter roof and lamp post, no solid, no lamps.",
    )
    assert rec["triangles"] <= 240, "far triangles %d > 240" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 2400, "seen triangles %d > 2400" % seen_t
    assert solid_t <= 600, "solid triangles %d > 600" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    min_gy = min(v.co.z for v in b.seen.mesh.vertices)
    assert abs(min_gy - BED_Y) < 1e-3, "min y %.3f != -5.50" % min_gy


def make_temp_water_plane(size=240.0):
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
    # front: from the water with the whole 28.8 m pier in frame
    # back: from the eye of a person standing on the walk (y = 0.90 + 1.70 = 2.60 m), looking along it toward the head
    shots = (
        ("front", (23.8, 7.8, -35.0), (1.0, 1.3, -11.0)),
        ("back", (0.15, DECK_Y + 1.70, 2.50), (1.40, DECK_Y + 1.15, -23.0)),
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
