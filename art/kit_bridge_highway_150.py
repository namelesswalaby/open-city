"""Oxgate's bridge kit: 150 m five-lane state highway continuous steel plate-girder bridge.

For Oxgate's highway (`col_-4_2`, crossing 8 in docs/cards/data/oxgate_ring.json: 50 m of
water, 144 m bank to bank, land 18.1 m up). Built to the highway's look (`highway_strip` in
mods/base/ways/ways_look.json): four 3.5 m lanes, flush 4.3 m shared turning lane, 0.6 m
gutters, kerb, 1.5 m verge and 2.5 m walk out to ROAD_HALF = 14.05 m each side, on the
road system's own 0.60 m solid slab.

Game axes: length along X (-75.0 .. +75.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the road deck at the middle of the main 66 m span.
  * Nothing of the model stands above y = -0.60 m nearer than ROAD_HALF (14.05 m) to the
    middle line.
  * Spans: 42, 66 and 42 m of continuous welded steel plate girders (2.00 m deep beneath
    the -0.60 m slab as in art/oxgate_newer_bridge_span.py, haunched deeper to 3.45 m over
    the two piers as in art/oxgate_gorge_bridge.py).
  * Two concrete twin-column hammerhead piers at x = +/-33.0 m (feet 23.6 m under the deck,
    double-ended cutwaters, styled after art/oxgate_newer_bridge_pier.py). Plain abutments
    and wing walls at x = +/-75.0 m.
  * Concrete parapets 0.84 m high with a steel rail to 1.14 m on a 0.50 m edge beam outside
    ROAD_HALF (from art/oxgate_newer_bridge_span.py). Staggered road lamps 40 m apart per
    side on the railing line (each lamp face 6.36 m over the road), two river lamp faces
    under x = 0, and one blank 0.6 x 0.4 m sign_panel date plaque at each end.

Run with:  python3 art/build.py kit_bridge_highway_150
Writes mods/base/models/kit_bridge_highway_150.glb and kit_bridge_highway_150_far.glb.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy
import mathutils
import oc_build as oc
from oc_game import Build, bl

NAME = "kit_bridge_highway_150"
ROAD_HALF = 14.05       # highway_strip outer walk edge; road slab underside is y = -0.60 m
SLAB_BOT = -0.60
HALF_L = 75.00          # 150.0 m total (-75 .. +75)
PIER_X = 33.00          # piers at +/-33 m (spans 42, 66, 42 m)
PIER_FOOT = -23.60      # 23.6 m under the deck
PARAPET_W = 0.50        # 0.50 m edge beam & parapet outside ROAD_HALF (oxgate_newer_bridge_span.py)
PARAPET_H = 0.84        # 0.84 m concrete parapet
RAIL_TOP = 1.14         # 1.14 m steel top rail
GIRD_BOT = -2.60        # 2.00 m deep steel plate girders beneath the -0.60 m road slab
HAUNCH_BOT = -4.05      # 3.45 m deep over the +/-33 m piers (well above -10.6 m boat limit)
LAMP_FACE_Y = 6.36      # road lamp face height over road (oxgate_newer_bridge_span.py)

GIRDER_ZS = (-11.20, -5.60, 0.00, 5.60, 11.20)

COLOURS = {
    "concrete": "#9c988f",
    "concrete_dark": "#7b776f",
    "concrete_wet": "#5c5952",
    "steel_slate": "#41525c",
    "steel_dark": "#2d3a42",
    "rail_dark": "#262b2e",
    "lamp_metal": "#4e585e",
    "lamp": "#f4e5b4",
    "sign_panel": "#ded8c8",
}


def make_mats(include_lamp_and_sign=True):
    m = {}
    for role, col in COLOURS.items():
        if not include_lamp_and_sign and role in ("lamp", "sign_panel"):
            continue
        rough = 0.26 if role == "lamp" else (0.46 if "steel" in role or "rail" in role or "metal" in role else 0.88)
        m[role] = oc.mat(role, col, rough=rough)
    return m


def add_pier(b, m, x_mid):
    """Twin-column hammerhead concrete pier at x = +/-33 m (oxgate_newer_bridge_pier.py), foot -23.60 m."""
    z_plinth = 11.80
    wet_top = -17.80
    plinth_top = -14.80
    # Lower plinth with wet river band & double-ended cutwaters (-Z and +Z)
    b.box((x_mid, 0.5 * (PIER_FOOT + wet_top), 0.0), (3.40, wet_top - PIER_FOOT, 2.0 * z_plinth), m["concrete_wet"], solid=True)
    b.box((x_mid, 0.5 * (wet_top + plinth_top), 0.0), (3.20, plinth_top - wet_top, 2.0 * (z_plinth - 0.08)), m["concrete_dark"], solid=True)
    nose = z_plinth + 2.05
    for sz in (-1.0, 1.0):
        zb = sz * (z_plinth - 0.12)
        zp = sz * nose
        pts = [(x_mid - 1.55, zb), (x_mid, zp), (x_mid + 1.55, zb)]
        if sz > 0:
            pts = pts[::-1]
        b.slab(pts, PIER_FOOT, wet_top, m["concrete_wet"], solid=True)
        b.slab(pts, wet_top, plinth_top + 0.15, m["concrete_dark"], solid=True)
    b.box((x_mid, plinth_top + 0.14, 0.0), (3.46, 0.28, 2.0 * (z_plinth + 0.12)), m["concrete"], solid=True)

    # Twin heavy concrete columns under hammerhead cap beam
    col_bot = plinth_top + 0.28
    cap_bot = -5.55
    for cz in (-7.20, 7.20):
        b.box((x_mid, 0.5 * (col_bot + cap_bot), cz), (2.70, cap_bot - col_bot, 3.60), m["concrete"], solid=True)
    # Mid-height shear tie beam between twin columns
    b.box((x_mid, 0.5 * (col_bot + cap_bot), 0.0), (1.70, 1.25, 10.80), m["concrete_dark"], solid=True)
    # Full-width hammerhead cap beam under haunched plate girders (-5.55 .. -4.05 m)
    b.box((x_mid, 0.5 * (cap_bot + HAUNCH_BOT), 0.0), (3.10, HAUNCH_BOT - cap_bot, 25.40), m["concrete"], solid=True)


def add_abutment(b, m, sign_x):
    """Plain concrete abutment and wing walls at x = +/-75 m (strictly inside +/-75 m)."""
    foot_y = -11.50
    xm = sign_x * (HALF_L - 2.60)
    b.box((xm, 0.5 * (foot_y + SLAB_BOT), 0.0), (5.20, SLAB_BOT - foot_y, 2.0 * (ROAD_HALF + PARAPET_W)), m["concrete_dark"], solid=True)
    wxm = sign_x * (HALF_L - 4.00)
    for sz in (-1.0, 1.0):
        wz = sz * (ROAD_HALF + 0.5 * PARAPET_W)
        b.box((wxm, 0.5 * (foot_y + 0.00), wz), (8.00, -foot_y, PARAPET_W), m["concrete"], solid=True)


def add_parapets_and_plaques(b, m):
    """0.50 m edge beam, 0.84 m concrete parapet + 1.14 m steel rail, and two 0.6 x 0.4 m date plaques."""
    end_len = 0.90
    body_span = 2.0 * (HALF_L - end_len)
    for sz in (-1.0, 1.0):
        ez = sz * (ROAD_HALF + 0.5 * PARAPET_W)
        # Edge beam (-1.20 .. 0.00 m) & continuous solid railing collider (>= 1.2 m high, 0.50 m thick)
        b.box((0.0, -0.60, ez), (2.0 * HALF_L, 1.20, PARAPET_W), m["concrete_dark"])
        b.hit((0.0, 0.62, ez), (2.0 * HALF_L, 1.24, PARAPET_W))

        # Main parapet run between end pilasters: 0.84 m concrete + 1.14 m steel rail
        b.box((0.0, 0.5 * PARAPET_H, ez), (body_span, PARAPET_H, PARAPET_W - 0.02), m["concrete"])
        b.box((0.0, RAIL_TOP - 0.035, ez), (body_span, 0.07, 0.10), m["rail_dark"])
        n_posts = 28
        for i in range(n_posts):
            px = -0.5 * body_span + (i + 0.5) * (body_span / n_posts)
            b.box((px, 0.97, ez), (0.09, 0.26, 0.09), m["rail_dark"])

        # End pilasters (+/-74.10 .. +/-75.00 m), one at each end carrying a blank 0.60 x 0.40 m date plaque
        for sx in (-1.0, 1.0):
            xm = sx * (HALF_L - 0.5 * end_len)
            with_plaque = (sx < 0 and sz > 0) or (sx > 0 and sz < 0)
            if not with_plaque:
                b.box((xm, 0.60, ez), (end_len, 1.20, PARAPET_W), m["concrete"])
            else:
                b.box((xm, 0.20, ez), (end_len, 0.40, PARAPET_W), m["concrete"])
                b.box((xm, 1.00, ez), (end_len, 0.40, PARAPET_W), m["concrete"])
                for dx in (-0.375, 0.375):
                    b.box((xm + dx, 0.60, ez), (0.15, 0.40, PARAPET_W), m["concrete"])
                inner_face = "back" if sz > 0 else "front"
                b.box((xm, 0.60, ez), (0.60, 0.40, PARAPET_W), m["concrete"], faces={inner_face: m["sign_panel"]})


def add_girders(b, m):
    """Five continuous welded steel plate girders with pier haunches (strictly y <= -0.60 inside ROAD_HALF)."""
    span = 2.0 * HALF_L - 1.20
    web_h = SLAB_BOT - GIRD_BOT   # 2.00 m
    web_ym = 0.5 * (SLAB_BOT + GIRD_BOT)
    for gz in GIRDER_ZS:
        b.box((0.0, web_ym, gz), (span, web_h, 0.22), m["steel_slate"])
        b.box((0.0, SLAB_BOT - 0.06, gz), (span, 0.12, 0.54), m["steel_dark"])
        b.box((0.0, GIRD_BOT + 0.07, gz), (span, 0.14, 0.58), m["steel_dark"])
        # Deeper parabolic/tapered haunches over the two +/-33 m piers (x = +/-22 .. +/-44 m, outside [-20, +20])
        for px in (-PIER_X, PIER_X):
            b.box((px, 0.5 * (HAUNCH_BOT + GIRD_BOT), gz), (6.00, GIRD_BOT - HAUNCH_BOT, 0.24), m["steel_slate"])
            b.beam((px - 11.0, GIRD_BOT + 0.15, gz), (px - 2.8, HAUNCH_BOT + 0.22, gz), 0.52, 0.44, m["steel_dark"])
            b.beam((px + 2.8, HAUNCH_BOT + 0.22, gz), (px + 11.0, GIRD_BOT + 0.15, gz), 0.52, 0.44, m["steel_dark"])

    # Transverse crossbeam diaphragms and outer walk cantilever brackets every 15 m (top <= -0.60 m)
    for sx in (-66.0, -50.0, -33.0, -16.5, 0.0, 16.5, 33.0, 50.0, 66.0):
        b.box((sx, -1.55, 0.0), (0.24, 1.50, 22.40), m["steel_dark"])
        for sz in (-1.0, 1.0):
            b.beam((sx, -2.25, sz * 11.20), (sx, -0.78, sz * (ROAD_HALF + 0.36)), 0.22, 0.26, m["steel_dark"])


def add_lamps(b, m):
    """Staggered 40 m highway lamps on railing line (face at y = 6.36 m, |z| >= ROAD_HALF) + 2 river lamps."""
    # ways_look.json highway_strip: every 40.0 m per side, staggered side-to-side by 20.0 m
    staggered = (
        (-60.0, -1.0), (-40.0, 1.0), (-20.0, -1.0), (0.0, 1.0),
        (20.0, -1.0), (40.0, 1.0), (60.0, -1.0),
    )
    for lx, sz in staggered:
        pz = sz * (ROAD_HALF + 0.34)   # pole stands on outer part of 0.50 m railing line
        # Base plate on parapet + one solid box for the lamp post ("each lamp post as one box")
        b.box((lx, 0.91, pz), (0.32, 0.14, 0.30), m["lamp_metal"])
        b.box((lx, 0.5 * (0.98 + 6.48), pz), (0.16, 6.48 - 0.98, 0.16), m["lamp_metal"], solid=True)
        # Short cobra head reaching to inner railing edge (|z| >= ROAD_HALF = 14.05 m!), lamp face at y = 6.36 m
        hz = sz * (ROAD_HALF + 0.18)   # z width 0.26 m -> inner edge at 14.05 m, strictly >= ROAD_HALF
        b.box((lx, 6.46, 0.5 * (pz + hz)), (0.32, 0.10, 0.44), m["lamp_metal"])
        # Bottom face at 6.40 - 0.04 = exact 6.36 m over the road!
        b.box((lx, LAMP_FACE_Y + 0.04, hz), (0.30, 0.08, 0.26), m["lamp_metal"], faces={"bottom": m["lamp"]})

    # Two river navigation lamp faces under the middle span (x = 0), facing -Z and +Z
    b.box((0.0, GIRD_BOT - 0.18, -11.45), (0.46, 0.28, 0.24), m["steel_dark"], faces={"back": m["lamp"]})
    b.box((0.0, GIRD_BOT - 0.18, 11.45), (0.46, 0.28, 0.24), m["steel_dark"], faces={"front": m["lamp"]})


def build_near():
    oc.reset()
    m = make_mats(include_lamp_and_sign=True)
    b = Build(NAME)
    b.first = m["concrete"]

    add_parapets_and_plaques(b, m)
    add_girders(b, m)
    add_lamps(b, m)
    for px in (-PIER_X, PIER_X):
        add_pier(b, m, px)
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    notes = (
        "150 m five-lane highway continuous steel plate-girder bridge (42, 66 and 42 m) over Oxgate's "
        "smaller river arm, built to highway_strip (ROAD_HALF = 14.05 m), less the road's own deck and "
        "0.60 m slab. Five 2.00 m girders haunched to 3.45 m over two twin-column hammerhead piers at "
        "+/-33 m (feet -23.6 m, double-ended cutwaters), +/-75 m abutments, 0.84/1.14 m parapets on "
        "0.50 m edge beams, seven staggered 40 m road lamps (face at 6.36 m), two midspan river lamps, "
        "and two blank 0.6 x 0.4 m date plaques."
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

    # Edge-parapet strips (2 boxes = 24 tris)
    for sz in (-1.0, 1.0):
        ez = sz * (ROAD_HALF + 0.5 * PARAPET_W)
        bf.box((0.0, -0.03, ez), (2.0 * HALF_L, 2.34, PARAPET_W), m["concrete"])

    # Outer & middle girders + pier haunches (3 + 6 = 9 boxes = 108 tris)
    for gz in (-11.20, 0.00, 11.20):
        bf.box((0.0, 0.5 * (SLAB_BOT + GIRD_BOT), gz), (2.0 * HALF_L - 1.20, SLAB_BOT - GIRD_BOT, 0.40), m["steel_slate"])
    for gz in (-11.20, 11.20):
        for px in (-PIER_X, PIER_X):
            bf.box((px, 0.5 * (HAUNCH_BOT + GIRD_BOT), gz), (6.00, GIRD_BOT - HAUNCH_BOT, 0.44), m["steel_slate"])
            bf.beam((px - 10.5, GIRD_BOT, gz), (px - 3.0, HAUNCH_BOT + 0.20, gz), 0.48, 0.44, m["steel_dark"])
            bf.beam((px + 3.0, HAUNCH_BOT + 0.20, gz), (px + 10.5, GIRD_BOT, gz), 0.48, 0.44, m["steel_dark"])

    # Twin-column hammerhead piers (2 x 4 = 8 boxes = 96 tris) + 2 abutments (24 tris) -> total = 288 tris (<= 360)
    for px in (-PIER_X, PIER_X):
        bf.box((px, 0.5 * (PIER_FOOT + -14.60), 0.0), (3.40, -14.60 - PIER_FOOT, 23.60), m["concrete_dark"])
        for cz in (-7.20, 7.20):
            bf.box((px, 0.5 * (-14.60 + -5.55), cz), (2.70, -5.55 - -14.60, 3.60), m["concrete"])
        bf.box((px, -4.80, 0.0), (3.10, 1.50, 25.40), m["concrete"])
    for sx in (-1.0, 1.0):
        bf.box((sx * (HALF_L - 2.60), 0.5 * (-11.50 + SLAB_BOT), 0.0), (5.20, SLAB_BOT - -11.50, 2.0 * (ROAD_HALF + PARAPET_W)), m["concrete_dark"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_highway_150: same origin, haunched girders and twin-column piers, no solid, no lamps.",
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
    for v in b.seen.mesh.vertices:
        gx, gy, gz = v.co.x, v.co.z, -v.co.y
        if abs(gz) < ROAD_HALF - 1e-3:
            assert gy <= SLAB_BOT + 1e-3, "vertex inside ROAD_HALF above -0.60: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        if abs(gx) <= 20.0 + 1e-3:
            assert gy >= -10.60 - 1e-3, "vertex in 40 m boat channel below -10.60: (%.3f, %.3f, %.3f)" % (gx, gy, gz)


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
    data = bpy.data.cameras.new("BridgeCam")
    data.lens, data.clip_end = 38, 2000
    cam = bpy.data.objects.new("BridgeCam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = (
        ("front", (22.0, -1.5, 192.0), (0.0, -8.0, 0.0)),
        ("back", (-76.8, 1.75, -4.50), (50.0, 1.40, 1.00)),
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
