"""Oxgate's bridge kit (model 3, built first): 180 m open-spandrel concrete arch road bridge.

For ordinary country roads over Oxgate's smaller river arm where the banks stand high
(crossings 6, 7 and 11 in docs/cards/data/oxgate_ring.json: 46 to 59 m of water,
155 to 172 m bank to bank, land 16.9 to 23.2 m over the water).

Game axes: length along X (-90.0 .. +90.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the road deck at the middle of the main 70 m span.
  * The game's road draws its own deck (`country`: two 3.5 m lanes + 0.3 m shoulders =
    3.80 m half-width, on a 0.60 m thick solid slab y = -0.60 .. 0.00 m). Nothing in this
    model stands above y = -0.60 m nearer than ROAD_HALF (3.80 m) to the centreline.
  * Three concrete open-spandrel arches of 55, 70 and 55 m (x = -90..-35, -35..+35, +35..+90),
    crowns and springings at matching heights, rising 12.0 m. Spandrel columns carry the deck.
  * Two concrete-and-stone piers at x = +/-35.0 m (clear of the 59 m max water and 40 m boat
    channel), feet at y = -28.70 m with cutwaters at both ends. Plain abutments and wing walls
    at x = +/-90.0 m so ends read cleanly when sunk into banks.
  * Concrete parapets 0.36 m wide outside ROAD_HALF (cope +0.86 m, top +1.12 m, from
    art/oxgate_gorge_bridge.py), posts <= 5 m apart (one box per post), four pier lamp
    standards, two navigation lamp faces under the middle arch crown, and one blank 0.6 x 0.4 m
    sign_panel date plaque on the inner face of one end post at each end.

Run with:  python3 art/build.py kit_bridge_road_180
Writes mods/base/models/kit_bridge_road_180.glb and kit_bridge_road_180_far.glb.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy
import mathutils
import oc_build as oc
from oc_game import Build, bl

NAME = "kit_bridge_road_180"
ROAD_HALF = 3.80        # country road: 3.5 m lane + 0.3 m shoulder; slab underside at y = -0.60
SLAB_BOT = -0.60
HALF_L = 90.00          # 180.0 m total (-90 .. +90)
PIER_X = 35.00          # piers at -35 and +35 m (spans 55, 70, 55 m)
PIER_FOOT = -28.70      # 28.7 m under the deck
ARCH_RISE = 12.00       # each arch rises 12.0 m from springing to crown
CROWN_Y = -1.72         # arch rib centreline at crown (top ~ -1.20, bottom ~ -2.24)
SPRING_Y = CROWN_Y - ARCH_RISE  # -13.72 m at springings
RIB_W = 1.12            # each twin rib width along Z
RIB_H = 1.04            # each twin rib depth
PARAPET_W = 0.36        # parapet thickness outside ROAD_HALF (from oxgate_gorge_bridge.py)
COPE_Y = 0.86           # parapet cope height over road (from oxgate_gorge_bridge.py)
TOP_Y = 1.12            # parapet top rail height over road (from oxgate_gorge_bridge.py)

COLOURS = {
    "concrete": "#9a958b",
    "concrete_dark": "#7b776e",
    "stone": "#b4ab97",
    "stone_wet": "#666252",
    "iron": "#2c3135",
    "lamp": "#f3e4b2",
    "sign_panel": "#ded8c8",
}


def make_mats(include_lamp_and_sign=True):
    m = {}
    for role, col in COLOURS.items():
        if not include_lamp_and_sign and role in ("lamp", "sign_panel"):
            continue
        rough = 0.28 if role == "lamp" else (0.48 if role == "iron" else 0.88)
        m[role] = oc.mat(role, col, rough=rough)
    return m


def arch_y(x, x0, x1):
    """Parabolic arch rib centreline height at x over span [x0, x1]."""
    mid = 0.5 * (x0 + x1)
    half = 0.5 * (x1 - x0)
    u = (x - mid) / half
    return CROWN_Y - ARCH_RISE * (u * u)


def add_pier(b, m, x_mid):
    """Bank/water concrete-and-stone pier at x_mid = +/-35 m, foot at -28.70 m, cutwaters both ends."""
    z_half = ROAD_HALF + 0.48
    # Submerged/wet stone base (-28.70 .. -21.50) & upper stone plinth (-21.50 .. -15.40)
    b.box((x_mid, 0.5 * (PIER_FOOT + -21.50), 0.0), (4.10, -21.50 - PIER_FOOT, 2.0 * z_half), m["stone_wet"], solid=True)
    b.box((x_mid, 0.5 * (-21.50 + -15.40), 0.0), (3.90, -15.40 - -21.50, 2.0 * (z_half - 0.08)), m["stone"], solid=True)
    # Double-ended cutwaters (-Z and +Z) so the model can be turned either way
    nose_tip = z_half + 1.85
    for sz in (-1.0, 1.0):
        z_base = sz * (z_half - 0.12)
        z_pt = sz * nose_tip
        pts = [(x_mid - 1.85, z_base), (x_mid, z_pt), (x_mid + 1.85, z_base)]
        if sz > 0:
            pts = pts[::-1]
        b.slab(pts, PIER_FOOT, -21.50, m["stone_wet"], solid=True)
        b.slab(pts, -21.50, -15.20, m["stone"], solid=True)
    # Plinth coping ledge (-15.40 .. -14.90) & arch springer skewback block (-14.90 .. -11.90)
    b.box((x_mid, -15.15, 0.0), (4.20, 0.50, 2.0 * (z_half + 0.06)), m["concrete"], solid=True)
    b.box((x_mid, -13.40, 0.0), (3.70, 3.00, 2.0 * (ROAD_HALF + 0.36)), m["concrete_dark"], solid=True)
    # Twin upper pier shafts rising to deck crosshead (-11.90 .. -1.30)
    rib_z = ROAD_HALF - 0.88
    for sz in (-1.0, 1.0):
        b.box((x_mid, 0.5 * (-11.90 + -1.30), sz * rib_z), (2.90, -1.30 - -11.90, 2.15), m["concrete"], solid=True)
    # Mid-height shear tie strut & upper pier cap (-1.30 .. -0.60, strictly <= SLAB_BOT)
    b.box((x_mid, -6.80, 0.0), (1.80, 1.15, 2.0 * (rib_z - 1.05)), m["concrete_dark"], solid=True)
    b.box((x_mid, -0.95, 0.0), (3.20, 0.70, 2.0 * (ROAD_HALF + PARAPET_W)), m["concrete"], solid=True)
    # Outer pier pilasters outside ROAD_HALF rising through parapet to carry lamp standards
    for sz in (-1.0, 1.0):
        pz = sz * (ROAD_HALF + 0.25)
        b.box((x_mid, 0.5 * (-14.90 + 1.24), pz), (1.60, 1.24 - -14.90, 0.50), m["stone"], solid=True)


def add_abutment(b, m, sign_x):
    """Plain concrete/stone abutment and wing walls at x = +/-90 m, clean when sunk into a bank."""
    x_outer = sign_x * HALF_L
    x_inner = sign_x * (HALF_L - 5.60)
    xm = 0.5 * (x_outer + x_inner)
    # Main breast & arch skewback wall (strictly <= SLAB_BOT inside ROAD_HALF)
    b.box((xm, 0.5 * (-16.80 + SLAB_BOT), 0.0), (5.60, SLAB_BOT - -16.80, 2.0 * (ROAD_HALF + PARAPET_W)), m["stone"], solid=True)
    # Wing walls outside ROAD_HALF extending 8.0 m back from end, grounded flush to -16.80 m
    wx_in = sign_x * (HALF_L - 8.00)
    wxm = 0.5 * (x_outer + wx_in)
    for sz in (-1.0, 1.0):
        wz = sz * (ROAD_HALF + 0.22)
        b.box((wxm, 0.5 * (-16.80 + 0.00), wz), (8.00, 16.80, 0.44), m["concrete_dark"], solid=True)


def add_end_pilaster(b, m, sign_x, side_z, with_plaque):
    """End parapet post (0.90 m along X, outside ROAD_HALF), optionally framing a 0.6 x 0.4 m date plaque."""
    x1 = sign_x * HALF_L
    x0 = sign_x * (HALF_L - 0.90)
    xm = 0.5 * (x0 + x1)
    z_in = ROAD_HALF
    z_out = ROAD_HALF + 0.44
    zm = side_z * 0.5 * (z_in + z_out)
    zw = z_out - z_in
    if not with_plaque:
        b.box((xm, 0.62, zm), (0.90, 1.24, zw), m["stone"])
        return
    # Frame the 0.60 x 0.40 m date plaque cleanly without overlapping faces (y = 0.42 .. 0.82 m)
    b.box((xm, 0.21, zm), (0.90, 0.42, zw), m["stone"])
    b.box((xm, 1.03, zm), (0.90, 0.42, zw), m["stone"])
    for dx in (-0.375, 0.375):
        b.box((xm + dx, 0.62, zm), (0.15, 0.40, zw), m["stone"])
    # Inner face looks toward -Z if side_z > 0 (Blender +Y = "back"), toward +Z if side_z < 0 (Blender -Y = "front")
    inner_face = "back" if side_z > 0 else "front"
    b.box((xm, 0.62, zm), (0.60, 0.40, zw), m["stone"], faces={inner_face: m["sign_panel"]})


def add_lamp_standard(b, m, x_mid, side_z):
    """Parapet lamp standard over pier (from lamp_post() in art/oxgate_gorge_bridge.py), kept >= ROAD_HALF."""
    z = side_z * (ROAD_HALF + 0.22)
    b.box((x_mid, 0.5 * (1.24 + 1.75), z), (0.22, 0.51, 0.22), m["iron"])
    b.box((x_mid, 0.5 * (1.75 + 4.02), z), (0.12, 2.27, 0.12), m["iron"], solid=True)
    # Lantern cage (one connected lamp box per standard: shares no corner with any other lamp)
    b.box((x_mid, 0.5 * (4.02 + 4.29), z), (0.28, 0.27, 0.28), m["lamp"])
    b.box((x_mid, 0.5 * (4.29 + 4.43), z), (0.40, 0.14, 0.40), m["iron"])


def add_parapet_run(b, m, x0, x1, side_z):
    """0.36 m wide concrete parapet between pilasters: cope at +0.86 m, top at +1.12 m, posts <= 5 m."""
    xm = 0.5 * (x0 + x1)
    span = x1 - x0
    z_mid = side_z * (ROAD_HALF + 0.5 * PARAPET_W)
    # Lower concrete parapet wall (0.00 .. 0.77 m) & cope (0.77 .. 0.86 m)
    b.box((xm, 0.385, z_mid), (span, 0.77, 0.28), m["concrete"])
    b.box((xm, 0.815, z_mid), (span, 0.09, 0.34), m["stone"])
    # Upper rail bar topping out at +1.12 m
    b.box((xm, 1.075, z_mid), (span, 0.09, 0.18), m["concrete_dark"])
    # Concrete posts every <= 5.0 m (one box per post, 0.36 m wide so no vertices coincide with wall/cope)
    n_bays = max(1, math.ceil(span / 4.80))
    step = span / n_bays
    for i in range(1, n_bays):
        px = x0 + i * step
        b.box((px, 0.56, z_mid), (0.30, 1.12, PARAPET_W), m["concrete"])


def build_near():
    oc.reset()
    m = make_mats(include_lamp_and_sign=True)
    b = Build(NAME)
    b.first = m["concrete"]

    rib_z = ROAD_HALF - 0.88   # +/-2.92 m (outer rib face at +/-3.48 m, well inside +/-4.16 m)

    # 1. Model's own outer concrete edge beams (-1.04 .. 0.00 m, outside ROAD_HALF)
    for sz in (-1.0, 1.0):
        ez = sz * (ROAD_HALF + 0.5 * PARAPET_W)
        b.box((0.0, -0.52, ez), (2.0 * HALF_L, 1.04, PARAPET_W), m["concrete_dark"])
        # Continuous solid railing collider >= 1.2 m high and 0.36 m thick
        b.hit((0.0, 0.62, ez), (2.0 * HALF_L, 1.24, PARAPET_W))

    # 2. Longitudinal spandrel deck stringers under the slab (-1.02 .. -0.60 m)
    for sz in (-1.0, 1.0):
        b.box((0.0, -0.81, sz * rib_z), (2.0 * HALF_L - 2.0, 0.42, 0.68), m["concrete_dark"])

    # 3. Three open-spandrel twin-rib concrete arches: 55 m, 70 m, 55 m
    spans = ((-90.0, -35.0, 8), (-35.0, 35.0, 10), (35.0, 90.0, 8))
    for x0, x1, segs in spans:
        dx = (x1 - x0) / segs
        for i in range(segs):
            xa = x0 + i * dx
            xb = xa + dx
            ya = arch_y(xa, x0, x1)
            yb = arch_y(xb, x0, x1)
            # Extend chord 5 cm at interior joints so walk-down top surface has no open V-notch,
            # while pulling outer abutment ends 0.60 m inside +/-90 m so tilted rib corners stay <= 90 m.
            ux, uy = xb - xa, yb - ya
            ul = math.hypot(ux, uy)
            ux, uy = ux / ul, uy / ul
            pad_a = -0.60 if xa <= -HALF_L + 1e-3 else 0.05
            pad_b = -0.60 if xb >= HALF_L - 1e-3 else 0.05
            p0 = (xa - pad_a * ux, ya - pad_a * uy)
            p1 = (xb + pad_b * ux, yb + pad_b * uy)
            for sz in (-1.0, 1.0):
                b.beam((p0[0], p0[1], sz * rib_z), (p1[0], p1[1], sz * rib_z), RIB_W, RIB_H, m["concrete"], solid=True)
            # Lateral tie strut between twin arch ribs at every interior joint
            if i > 0:
                if i % 2 == 0:
                    b.box((xa, ya, 0.0), (0.58, 0.54, 2.0 * (rib_z - 0.5 * RIB_W)), m["concrete_dark"])
                # Open spandrel columns rising from arch ribs to slab underside (-0.60 m)
                col_bot = ya + 0.20
                col_top = -0.96
                if col_top - col_bot >= 0.25:
                    for sz in (-1.0, 1.0):
                        b.box((xa, 0.5 * (col_bot + col_top), sz * rib_z), (0.64, col_top - col_bot, 0.72), m["concrete"])
                # Transverse floorbeam under road slab (top strictly at -0.60 m)
                b.box((xa, -0.80, 0.0), (0.58, 0.40, 2.0 * (ROAD_HALF + PARAPET_W - 0.02)), m["concrete_dark"])

    # Crown saddle tie at x = 0 and side crowns x = +/-62.5 (strictly <= -0.60 m)
    for cx in (-62.5, 0.0, 62.5):
        b.box((cx, -0.95, 0.0), (1.40, 0.70, 2.0 * (ROAD_HALF + PARAPET_W - 0.02)), m["concrete"])

    # 4. Two piers at x = +/-35 m and two abutments at x = +/-90 m
    for px in (-PIER_X, PIER_X):
        add_pier(b, m, px)
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    # 5. Parapets, end posts with two 0.6 x 0.4 m blank date plaques, and four pier lamp standards
    for sz in (-1.0, 1.0):
        # One end post at each end gets the date plaque on its inner face (right side entering each way)
        add_end_pilaster(b, m, -1.0, sz, with_plaque=(sz > 0))
        add_end_pilaster(b, m, 1.0, sz, with_plaque=(sz < 0))
        add_parapet_run(b, m, -HALF_L + 0.90, -PIER_X - 0.80, sz)
        add_parapet_run(b, m, -PIER_X + 0.80, PIER_X - 0.80, sz)
        add_parapet_run(b, m, PIER_X + 0.80, HALF_L - 0.90, sz)
        for px in (-PIER_X, PIER_X):
            add_lamp_standard(b, m, px, sz)

    # 6. Two navigation lamp faces under the middle arch's crown, one facing each way along the river
    nav_y = CROWN_Y - 0.5 * RIB_H - 0.16   # -2.40 m (well above -9.40 m boat ceiling)
    b.box((0.0, nav_y, -(rib_z + 0.30)), (0.44, 0.28, 0.24), m["iron"], faces={"back": m["lamp"]})
    b.box((0.0, nav_y, (rib_z + 0.30)), (0.44, 0.28, 0.24), m["iron"], faces={"front": m["lamp"]})

    notes = (
        "180 m 1920s three-span open-spandrel concrete arch bridge (55, 70 and 55 m, 12 m arch rise) "
        "for ordinary country roads over Oxgate's smaller river arm, less the road's own 7.60 m deck "
        "and 0.60 m slab. Two piers at x = +/-35 m (feet -28.7 m, double-ended cutwaters), plain "
        "abutments and wing walls at +/-90 m, 0.36 m parapets (cope 0.86 m, top 1.12 m), four pier "
        "lamps, two crown river lamps, and two blank 0.6 x 0.4 m date plaques."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near_invariants(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(include_lamp_and_sign=False)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["concrete"]

    rib_z = ROAD_HALF - 0.88
    # Combined edge-beam + parapet per side (2 boxes = 24 tris)
    for sz in (-1.0, 1.0):
        ez = sz * (ROAD_HALF + 0.5 * PARAPET_W)
        bf.box((0.0, 0.02, ez), (2.0 * HALF_L, 2.12, PARAPET_W), m["concrete"])

    # Crown-hitting 4-chord arches: (4 + 4 + 4) x 2 twin ribs = 24 beams (288 tris)
    us = (-1.0, -0.46, 0.0, 0.46, 1.0)
    for x0, x1 in ((-90.0, -35.0), (-35.0, 35.0), (35.0, 90.0)):
        mid, half = 0.5 * (x0 + x1), 0.5 * (x1 - x0)
        xs = [mid + u * half for u in us]
        for xa, xb in zip(xs, xs[1:]):
            ya, yb = arch_y(xa, x0, x1), arch_y(xb, x0, x1)
            if xa <= -HALF_L + 1e-3:
                xa, ya = xa + 0.60, arch_y(xa + 0.60, x0, x1)
            if xb >= HALF_L - 1e-3:
                xb, yb = xb - 0.60, arch_y(xb - 0.60, x0, x1)
            for sz in (-1.0, 1.0):
                bf.beam((xa, ya, sz * rib_z), (xb, yb, sz * rib_z), RIB_W, RIB_H, m["concrete"])

    # Simplified piers (2 boxes = 24 tris) & abutments (2 boxes = 24 tris) -> 24 + 288 + 48 = 360 tris (<= 360)
    for px in (-PIER_X, PIER_X):
        bf.box((px, 0.5 * (PIER_FOOT + SLAB_BOT), 0.0), (3.80, SLAB_BOT - PIER_FOOT, 2.0 * (ROAD_HALF + 0.40)), m["stone"])
    for sx in (-1.0, 1.0):
        bf.box((sx * (HALF_L - 2.80), 0.5 * (-16.80 + SLAB_BOT), 0.0), (5.60, SLAB_BOT - -16.80, 2.0 * (ROAD_HALF + PARAPET_W)), m["stone"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_road_180: same origin and silhouette, no solid, no lamps.",
    )
    assert rec["triangles"] <= 360, "far triangles %d > 360" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near_invariants(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 3700, "seen triangles %d > 3700" % seen_t
    assert solid_t <= 1550, "solid triangles %d > 1550" % solid_t
    assert roles_n <= 13, "roles %d > 13" % roles_n
    # Check road deck clearance & central 40 m boat clearance on seen mesh
    for v in b.seen.mesh.vertices:
        # Blender (vx, vy, vz) -> Game (gx = vx, gy = vz, gz = -vy)
        gx, gy, gz = v.co.x, v.co.z, -v.co.y
        if abs(gz) < ROAD_HALF - 1e-3:
            assert gy <= SLAB_BOT + 1e-3, "vertex inside ROAD_HALF above -0.60: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        if abs(gx) <= 20.0 + 1e-3:
            assert gy >= -9.40 - 1e-3, "vertex in 40 m boat channel below -9.40: (%.3f, %.3f, %.3f)" % (gx, gy, gz)


def pictures(name, solid):
    if solid is not None:
        solid.obj.hide_render = True
        solid.obj.hide_viewport = True
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_object_outline = True
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.color = (0.35, 0.37, 0.40)
    data = bpy.data.cameras.new(" BridgeCam")
    data.lens, data.clip_end = 38, 2000
    cam = bpy.data.objects.new("BridgeCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = (
        ("front", (22.0, -3.5, 224.0), (0.0, -10.5, 0.0)),
        ("back", (-91.8, 1.70, -0.85), (60.0, 1.30, 0.35)),
    )
    for label, at, to in shots:
        cam.location = bl(at)
        cam.rotation_euler = (mathutils.Vector(bl(to)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(oc.ROOT, "art", "data", "%s_%s.png" % (name, label))
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


if __name__ == "__main__":
    build_near()
    build_far()
