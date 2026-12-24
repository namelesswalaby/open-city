"""Oxgate waterside kit 6/6 — `kit_water_swim_raft` (swimming raft with diving stand).

Game axes: shore along X, land at +Z, water at -Z, +Y up.
Zero (0, 0, 0) is on the water's surface under the deck's middle.

Geometry (PACK.md, Oxgate's waterside kit #6):
  * Plank deck 6.00 x 4.80 m (x = -3.00 .. +3.00, z = -2.40 .. +2.40) at y = +0.45 m on eight
    round 12-sided steel oil drums lying under it (0.58 m across and 0.88 m long, cylinder centres
    at y = 0.00 m so each drum is half under the water; smooth round the curve, hard at ends).
  * At one end and off the middle (+X, +Z corner: x = +1.15 .. +2.95, z = +0.55 .. +2.35), a
    diving stand: a 1.80 m square platform at y = +3.00 m on four square posts, railed on three
    sides (1.05 m high) and open over the +X water edge, reached by a stair of ten steps
    (0.255 m rise each from +0.45 m to +3.00 m, 0.25 m out each across 2.50 m, not a ladder).
  * From the deck's other long side (-Z at z = -2.40 m), a springboard 0.50 m wide projecting
    1.80 m out over the water (to z = -4.20 m) at y = +0.60 m.
  * Two anchor chains, each one slanted bar 4.5 cm thick (>= 4 cm), from opposite corners down to
    y = -5.50 m.
  * Solid: deck edge to edge, drums as two boxes, every step, platform, its rail and posts, and
    the springboard.
  * Lamps: none. Panel: none.
  * Ceilings: Seen <= 1,000, Solid <= 300, Far <= 120, Roles <= 8.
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

NAME = "kit_water_swim_raft"
BED_Y = -5.50
DECK_Y = 0.45
PLAT_Y = 3.00

COLOURS = {
    "plank": "#a4845e",
    "timber_dark": "#5f4731",
    "drum_blue": "#2c506c",
    "board_white": "#eae7de",
    "iron": "#2c3136",
}


def make_mats(for_far=False):
    m = {}
    for role, hex_col in COLOURS.items():
        if for_far and role == "iron":
            continue
        rough = 0.36 if role == "board_white" else (0.45 if role in ("drum_blue", "iron") else 0.86)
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
    m = make_mats()
    b = Build(NAME)
    b.first = m["plank"]

    # 1. Plank deck 6.00 x 4.80 m at y = +0.45 m (frame y = +0.29..+0.45, solid edge-to-edge)
    b.box((0.0, 0.37, 0.0), (6.00, 0.16, 4.80), m["timber_dark"], solid=True, faces={"top": m["plank"]})
    # Four longitudinal drum-cradle bearers under the deck (48 seen)
    for bz in (-2.12, -1.44, 1.44, 2.12):
        b.box((0.0, 0.25, bz), (5.60, 0.09, 0.10), m["timber_dark"])

    # 2. Eight round 12-sided steel drums (0.58 m across = r 0.29 m, 0.88 m long, half under y = 0.0 water)
    #    Solid: the drums as two boxes (352 seen, 24 solid)
    drum_xs = (-2.25, -0.75, 0.75, 2.25)
    for sz in (-1.0, 1.0):
        z_in, z_out = sz * 1.34, sz * 2.22  # exact 0.88 m long
        for dx in drum_xs:
            cyl_between(b.seen, (dx, 0.0, z_in), (dx, 0.0, z_out), 0.29, 12, m["drum_blue"])
        b.hit((0.0, 0.0, sz * 1.78), (5.08, 0.58, 0.88))

    # 3. Diving stand at +X end and off middle (+Z side): 1.80 m square platform at y = +3.00 m
    #    (x = +1.15..+2.95, z = +0.55..+2.35) on four square posts, railed on 3 sides, open over +X water
    px0, px1 = 1.15, 2.95
    pz0, pz1 = 0.55, 2.35
    pcx, pcz = 0.5 * (px0 + px1), 0.5 * (pz0 + pz1)  # (+2.05, +1.45)
    b.box((pcx, PLAT_Y - 0.07, pcz), (1.80, 0.14, 1.80), m["timber_dark"], solid=True, faces={"top": m["plank"]})

    # Four square posts (y = +0.45 up to +4.05 so they also serve as corner rail posts; solid=True)
    rail_top = PLAT_Y + 1.05
    for cx in (px0 + 0.06, px1 - 0.06):
        for cz in (pz0 + 0.06, pz1 - 0.06):
            b.box((cx, 0.5 * (DECK_Y + rail_top), cz), (0.12, rail_top - DECK_Y, 0.12), m["timber_dark"], solid=True)

    # Diagonal sway braces under the stand (left/right & back; keep front/under clear and crisp)
    b.beam((px0 + 0.06, DECK_Y + 0.20, pz0 + 0.06), (px1 - 0.06, PLAT_Y - 0.16, pz0 + 0.06), 0.07, 0.09, m["timber_dark"])
    b.beam((px0 + 0.06, DECK_Y + 0.20, pz1 - 0.06), (px1 - 0.06, PLAT_Y - 0.16, pz1 - 0.06), 0.07, 0.09, m["timber_dark"])

    # Platform rails on 3 sides (-Z side, +Z side, and -X side beside stair z = +1.43..+2.35; open on +X!)
    for rz, off_z in ((pz0 + 0.06, -0.06), (pz1 - 0.06, 0.06)):
        b.box((pcx, rail_top - 0.03, rz), (1.80, 0.06, 0.12), m["timber"]) if "timber" in m else None
        b.box((pcx, rail_top - 0.03, rz), (1.80, 0.06, 0.12), m["plank"])
        b.box((pcx, PLAT_Y + 0.52, rz), (1.80, 0.08, 0.05), m["timber_dark"])
        b.hit((pcx, PLAT_Y + 0.525, rz + off_z), (1.80, 1.05, 0.22))

    # -X side guard rail closing z = +1.43..+2.35 (leaving z = +0.55..+1.43 = 0.88 m clear stair opening!)
    b.box((px0 + 0.06, 0.5 * (PLAT_Y + rail_top), 1.43), (0.10, 1.05, 0.10), m["timber_dark"])
    b.box((px0 + 0.06, rail_top - 0.03, 1.89), (0.12, 0.06, 0.92), m["plank"])
    b.box((px0 + 0.06, PLAT_Y + 0.52, 1.89), (0.05, 0.08, 0.92), m["timber_dark"])
    b.hit((px0, PLAT_Y + 0.525, 1.89), (0.22, 1.05, 0.92))

    # 4. Stair of ten steps (0.255 m rise each, 0.25 m out each: x = -1.35 .. +1.15, z = +0.62 .. +1.36)
    stair_cz, stair_w = 0.99, 0.76
    x_start = px0 - 10 * 0.25  # +1.15 - 2.50 = -1.35 m (leaves 1.65 m clear deck behind bottom step!)
    for k in range(10):
        step_top = round(DECK_Y + (k + 1) * 0.255, 4)  # +0.705 .. +3.000
        xc = x_start + (k + 0.5) * 0.25
        # Seen tread plank (0.06 m thick) + solid riser-to-tread step box
        b.box((xc, step_top - 0.03, stair_cz), (0.27, 0.06, stair_w), m["plank"])
        b.hit((xc, step_top - 0.13, stair_cz), (0.25, 0.26, stair_w))

    # Twin sloped stair stringers + twin sloped stair handrails
    for sz in (-0.41, 0.41):
        zz = stair_cz + sz
        b.beam((x_start, DECK_Y + 0.08, zz), (px0 + 0.05, PLAT_Y - 0.08, zz), 0.06, 0.18, m["timber_dark"])
        b.box((x_start + 0.06, DECK_Y + 0.48, zz), (0.08, 0.96, 0.08), m["timber_dark"])
        b.beam((x_start + 0.04, DECK_Y + 0.96, zz), (px0 + 0.06, rail_top - 0.03, zz), 0.06, 0.06, m["plank"])

    # 5. Springboard from the deck's other long side (-Z at z = -2.40): 0.50 m wide, 1.80 m out over
    #    the water (to z = -4.20 m) at y = +0.60 m (placed off-centre at x = -1.10 m)
    sb_x = -1.10
    # Board runs from rear anchor z = -1.30 on deck out to z = -4.20 (2.90 m total, 1.80 m cantilevered over water!)
    b.box((sb_x, 0.575, -2.75), (0.50, 0.05, 2.90), m["board_white"], solid=True)
    b.box((sb_x, 0.50, -1.36), (0.56, 0.10, 0.18), m["iron"])      # rear anchor clamp
    b.box((sb_x, 0.50, -2.26), (0.58, 0.10, 0.16), m["iron"])      # front fulcrum roller stand

    # 6. Two anchor chains, each one slanted bar 4.5 cm thick (>= 4 cm), from opposite corners down to y = -5.50 m
    b.beam((-2.88, 0.34, -2.28), (-4.05, BED_Y, -3.25), 0.045, 0.045, m["iron"])
    b.beam((2.88, 0.34, 2.28), (4.05, BED_Y, 3.25), 0.045, 0.045, m["iron"])

    notes = (
        "Oxgate lake swimming raft (`kit_water_swim_raft`, zero on water's surface under deck middle): "
        "6.00 x 4.80 m plank deck at y = +0.45 m on eight smooth round 12-sided steel drums (0.58 x 0.88 m, "
        "half under water; two solid boxes), asymmetric 1.80 m square diving stand at y = +3.00 m on four "
        "posts (railed on three sides, open over +X water) reached by a 10-step stair (0.255 m rise, "
        "0.25 m out), 0.50 m springboard projecting 1.80 m over -Z water at y = +0.60 m, and two 4.5 cm "
        "slanted anchor-chain bars to y = -5.50 m."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(for_far=True)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["plank"]

    # Deck + 2 blue drum-row skirts (36) + platform (12) + 4 posts (48) + stair ramp (12) + springboard (12) = 120 tris
    bf.box((0.0, 0.37, 0.0), (6.00, 0.16, 4.80), m["timber_dark"], faces={"top": m["plank"]})
    for sz in (-1.0, 1.0):
        bf.box((0.0, 0.0, sz * 1.78), (5.00, 0.58, 0.88), m["drum_blue"])
    px0, px1, pz0, pz1 = 1.15, 2.95, 0.55, 2.35
    pcx, pcz = 2.05, 1.45
    bf.box((pcx, PLAT_Y - 0.07, pcz), (1.80, 0.14, 1.80), m["plank"])
    for cx in (px0 + 0.06, px1 - 0.06):
        for cz in (pz0 + 0.06, pz1 - 0.06):
            bf.box((cx, 0.5 * (DECK_Y + PLAT_Y + 1.05), cz), (0.14, PLAT_Y + 1.05 - DECK_Y, 0.14), m["timber_dark"])
    bf.beam((-1.35, DECK_Y + 0.10, 0.99), (1.15, PLAT_Y - 0.05, 0.99), 0.76, 0.16, m["plank"])
    bf.box((-1.10, 0.575, -2.75), (0.50, 0.06, 2.90), m["board_white"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_water_swim_raft: flat plank raft on blue drums with tall diving stand and springboard, no solid.",
    )
    assert rec["triangles"] <= 120, "far triangles %d > 120" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 1000, "seen triangles %d > 1000" % seen_t
    assert solid_t <= 300, "solid triangles %d > 300" % solid_t
    assert roles_n <= 8, "roles %d > 8" % roles_n
    min_gy = min(v.co.z for v in b.seen.mesh.vertices)
    assert min_gy <= BED_Y + 0.04, "min y %.3f > -5.46" % min_gy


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
    data.lens, data.clip_end = 26, 600
    cam = bpy.data.objects.new("WaterCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = (
        ("front", (-6.2, 2.9, -8.0), (0.3, 1.35, -0.2)),
        ("back", (-2.85, DECK_Y + 1.70, -2.20), (1.10, 1.85, 0.30)),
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
