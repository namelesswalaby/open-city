"""Oxgate's bridge kit: 300 m state steel deck-truss road bridge over the big river.

For ordinary roads over Oxgate's big river (crossings 1, 2 and 5 in
docs/cards/data/oxgate_ring.json: 144 to 169 m of water, 270 to 296 m bank to bank,
land 19.6 to 27.3 m up). High over the water where boats need room and nobody would
pay for an arch.

Game axes: length along X (-150.0 .. +150.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the road deck at the middle of the central 70 m span.
  * Carries `country` roads: ROAD_HALF = 3.80 m (two 3.5 m lanes + 0.3 m shoulders, on the
    road's own 0.60 m solid slab y = -0.60 .. 0.00 m, no walk). Nothing of the model stands
    above y = -0.60 m nearer than ROAD_HALF (3.80 m) to the middle line.
  * Spans: 45, 70, 70, 70 and 45 m (300.0 m total). One continuous 210 m steel deck truss
    under the three 70 m spans (-105 .. +105 m, 21 panels of 10 m, 8.0 m deep). Each 45 m
    approach is steel plate girders with one concrete bent at its middle (+/-127.5 m).
  * Four concrete piers: two at x = +/-35.0 m in the water (double-ended cutwaters) and two
    at x = +/-105.0 m on the banks; pier feet 32.8 m under the deck (-32.80 m). Plain
    concrete abutments and wing walls at +/-150.0 m.
  * Concrete parapets 0.84 m high with a steel rail to 1.14 m on a 0.50 m edge beam outside
    ROAD_HALF (from art/oxgate_newer_bridge_span.py). One road lamp over each of the four
    piers on alternate sides (lamp face 6.36 m over the road), two river lamp faces under
    the middle span, and one blank 0.6 x 0.4 m sign_panel date plaque at each end.

Run with:  python3 art/build.py kit_bridge_road_300
Writes mods/base/models/kit_bridge_road_300.glb and kit_bridge_road_300_far.glb.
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

NAME = "kit_bridge_road_300"
ROAD_HALF = 3.80        # country road half-width; road slab underside at y = -0.60 m
SLAB_BOT = -0.60
HALF_L = 150.00         # 300.0 m total (-150 .. +150)
TRUSS_HALF = 105.00     # continuous 210 m deck truss (-105 .. +105, three 70 m spans)
WATER_PIER_X = 35.00    # two water piers at +/-35 m (clear of [-20, +20])
BENT_X = 127.50         # one bent at the middle of each 45 m approach (-150..-105, +105..+150)
PIER_FOOT = -32.80      # 32.8 m under the deck
PARAPET_W = 0.50        # 0.50 m edge beam & parapet outside ROAD_HALF (oxgate_newer_bridge_span.py)
PARAPET_H = 0.84        # 0.84 m concrete parapet
RAIL_TOP = 1.14         # 1.14 m steel top rail
TRUSS_TOP_Y = -0.92     # top chord centre beneath the -0.60 m road slab
TRUSS_BOT_Y = -8.92     # bottom chord centre (8.00 m truss depth; well above -12.1 m boat ceiling)
TRUSS_Z = 3.05
LAMP_FACE_Y = 6.36      # road lamp face height over road (oxgate_newer_bridge_span.py)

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


def add_pier(b, m, x_mid, in_water):
    """Concrete pier at x = +/-35 m (in water, flush cutwaters) or x = +/-105 m (on bank), foot -32.80 m."""
    z_half = 4.35
    cap_top = -9.18
    if in_water:
        wet_top = -23.50
        plinth_top = -18.20
        b.box((x_mid, 0.5 * (PIER_FOOT + wet_top), 0.0), (3.80, wet_top - PIER_FOOT, 2.0 * z_half), m["concrete_wet"])
        b.box((x_mid, 0.5 * (wet_top + plinth_top), 0.0), (3.55, plinth_top - wet_top, 2.0 * (z_half - 0.10)), m["concrete_dark"])
        b.hit((x_mid, 0.5 * (PIER_FOOT + plinth_top), 0.0), (3.80, plinth_top - PIER_FOOT, 2.0 * z_half))
        nose = z_half + 1.85
        for sz in (-1.0, 1.0):
            zb_wet = sz * z_half
            pts_wet = [(x_mid - 1.70, zb_wet), (x_mid, sz * nose), (x_mid + 1.70, zb_wet)]
            if sz > 0:
                pts_wet = pts_wet[::-1]
            b.slab(pts_wet, PIER_FOOT, wet_top, m["concrete_wet"])

            zb_dark = sz * (z_half - 0.10)
            pts_dark = [(x_mid - 1.62, zb_dark), (x_mid, sz * (nose - 0.08)), (x_mid + 1.62, zb_dark)]
            if sz > 0:
                pts_dark = pts_dark[::-1]
            b.slab(pts_dark, wet_top, plinth_top, m["concrete_dark"])
            b.slab(pts_wet, PIER_FOOT, plinth_top, m["concrete_wet"], solid=True, seen=False)
        # Twin upper columns + shear tie (strictly between column inner faces) + cap beam
        for sz in (-1.0, 1.0):
            b.box((x_mid, 0.5 * (plinth_top + cap_top - 0.90), sz * 2.75), (2.70, (cap_top - 0.90) - plinth_top, 2.15), m["concrete"], solid=True)
        b.box((x_mid, -14.00, 0.0), (1.60, 1.10, 3.35), m["concrete_dark"], solid=True)
        b.box((x_mid, cap_top - 0.45, 0.0), (3.20, 0.90, 2.0 * z_half), m["concrete"], solid=True)
    else:
        # Bank pier at +/-105 m: twin columns from -32.80 m to deck-truss cap + stepped pedestal for approach girders
        b.box((x_mid, 0.5 * (PIER_FOOT + -22.00), 0.0), (3.40, -22.00 - PIER_FOOT, 2.0 * z_half), m["concrete_dark"], solid=True)
        for sz in (-1.0, 1.0):
            b.box((x_mid, 0.5 * (-22.00 + cap_top - 0.90), sz * 2.75), (2.50, (cap_top - 0.90) - -22.00, 2.05), m["concrete"], solid=True)
        b.box((x_mid, cap_top - 0.45, 0.0), (3.10, 0.90, 2.0 * z_half), m["concrete"], solid=True)
        sx = 1.0 if x_mid > 0 else -1.0
        b.box((x_mid + sx * 0.80, 0.5 * (cap_top + -2.42), 0.0), (1.80, -2.42 - cap_top, 7.60), m["concrete_dark"], solid=True)


def add_approach_bent(b, m, x_mid):
    """Concrete bent at the middle of each 45 m approach (+/-127.5 m), solid."""
    foot_y = -18.60
    cap_bot = -3.15
    cap_top = -2.42
    for sz in (-1.0, 1.0):
        b.box((x_mid, 0.5 * (foot_y + cap_bot), sz * 2.65), (1.60, cap_bot - foot_y, 1.65), m["concrete"], solid=True)
    b.box((x_mid, -10.80, 0.0), (1.10, 0.95, 3.65), m["concrete_dark"], solid=True)
    b.box((x_mid, 0.5 * (cap_bot + cap_top), 0.0), (1.95, cap_top - cap_bot, 2.0 * (ROAD_HALF + PARAPET_W)), m["concrete"], solid=True)


def add_abutment(b, m, sign_x):
    """Stepped concrete abutment and wing walls at x = +/-150 m (zero coplanar faces with edge beams or girders)."""
    foot_y = -11.80
    seat_y = -2.42
    xm_low = sign_x * (HALF_L - 2.60)
    b.box((xm_low, 0.5 * (foot_y + seat_y), 0.0), (5.20, seat_y - foot_y, 2.0 * ROAD_HALF + 0.04), m["concrete_dark"])
    xm_back = sign_x * (HALF_L - 2.20)
    b.box((xm_back, 0.5 * (seat_y + SLAB_BOT), 0.0), (4.40, SLAB_BOT - seat_y, 2.0 * ROAD_HALF), m["concrete_dark"])
    b.hit((xm_low, 0.5 * (foot_y + SLAB_BOT), 0.0), (5.20, SLAB_BOT - foot_y, 2.0 * ROAD_HALF + 0.04))
    wxm = sign_x * (HALF_L - 4.01)
    for sz in (-1.0, 1.0):
        wz = sz * (ROAD_HALF + 0.02 + 0.5 * PARAPET_W)
        b.box((wxm, 0.5 * (foot_y + 0.02 + -1.16), wz), (7.98, -1.16 - (foot_y + 0.02), PARAPET_W), m["concrete"], solid=True)


def add_parapets_plaques_and_lamps(b, m):
    """0.50 m edge beam, 0.84/1.14 m parapets matching solid, two 0.6 x 0.4 m date plaques, and four pier lamps."""
    end_len = 0.90
    body_span = 2.0 * (HALF_L - end_len)
    for sz in (-1.0, 1.0):
        ez = sz * (ROAD_HALF + 0.5 * PARAPET_W)
        b.box((0.0, -0.58, ez), (2.0 * HALF_L, 1.16, PARAPET_W), m["concrete_dark"])
        # Continuous solid matching the -1.16 m edge beam and +1.14 m visible steel railing top
        b.hit((0.0, 0.5 * (-1.16 + RAIL_TOP), ez), (2.0 * HALF_L, RAIL_TOP - -1.16, PARAPET_W))

        b.box((0.0, 0.5 * PARAPET_H, ez), (body_span, PARAPET_H, PARAPET_W - 0.02), m["concrete"])
        b.box((0.0, RAIL_TOP - 0.035, ez), (body_span, 0.07, 0.10), m["rail_dark"])
        n_posts = 36
        for i in range(n_posts):
            px = -0.5 * body_span + (i + 0.5) * (body_span / n_posts)
            b.box((px, 0.955, ez), (0.09, 0.23, 0.09), m["rail_dark"])

        for sx in (-1.0, 1.0):
            xm = sx * (HALF_L - 0.5 * end_len)
            with_plaque = (sx < 0 and sz > 0) or (sx > 0 and sz < 0)
            if not with_plaque:
                b.box((xm, 0.60, ez), (end_len, 1.20, PARAPET_W), m["concrete"], solid=True)
            else:
                b.box((xm, 0.20, ez), (end_len, 0.40, PARAPET_W), m["concrete"])
                b.box((xm, 1.00, ez), (end_len, 0.40, PARAPET_W), m["concrete"])
                for dx in (-0.375, 0.375):
                    b.box((xm + dx, 0.60, ez), (0.15, 0.40, PARAPET_W), m["concrete"])
                inner_face = "back" if sz > 0 else "front"
                b.box((xm, 0.60, ez), (0.60, 0.40, PARAPET_W), m["concrete"], faces={inner_face: m["sign_panel"]})
                b.hit((xm, 0.60, ez), (end_len, 1.20, PARAPET_W))

    # One lamp on the parapet over each of the four piers, on alternate sides, face 6.36 m over road
    for lx, sz in ((-TRUSS_HALF, -1.0), (-WATER_PIER_X, 1.0), (WATER_PIER_X, -1.0), (TRUSS_HALF, 1.0)):
        pz = sz * (ROAD_HALF + 0.34)
        b.box((lx, 0.91, pz), (0.32, 0.14, 0.30), m["lamp_metal"])
        b.box((lx, 0.5 * (0.98 + 6.48), pz), (0.16, 6.48 - 0.98, 0.16), m["lamp_metal"], solid=True)
        hz = sz * (ROAD_HALF + 0.18)   # strictly >= ROAD_HALF = 3.80 m
        b.box((lx, 6.46, 0.5 * (pz + hz)), (0.32, 0.10, 0.44), m["lamp_metal"])
        b.box((lx, LAMP_FACE_Y + 0.04, hz), (0.30, 0.08, 0.26), m["lamp_metal"], faces={"bottom": m["lamp"]})


def add_deck_truss_and_approaches(b, m):
    """Continuous 210 m solid steel deck truss (three 70 m spans, 10 m panels, 8 m deep) + two 45 m girder approaches."""
    chord_h = 0.52
    # Continuous top and bottom chords across -105 .. +105 m (all solid!)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        b.box((0.0, TRUSS_TOP_Y, tz), (2.0 * TRUSS_HALF, chord_h, chord_h), m["steel_slate"], solid=True)
        b.box((0.0, TRUSS_BOT_Y, tz), (2.0 * TRUSS_HALF, chord_h, chord_h), m["steel_slate"], solid=True)

    xs = [-TRUSS_HALF + 10.0 * i for i in range(22)]   # 21 panels of 10 m
    vert_bot = TRUSS_BOT_Y + 0.5 * chord_h
    vert_top = TRUSS_TOP_Y - 0.5 * chord_h
    sway_inner = 2.0 * (TRUSS_Z - 0.5 * chord_h)
    for idx, px in enumerate(xs):
        for sz in (-1.0, 1.0):
            tz = sz * TRUSS_Z
            b.box((px, 0.5 * (vert_bot + vert_top), tz), (0.44, vert_top - vert_bot, 0.46), m["steel_slate"], solid=True)
        # Symmetric transverse floorbeams & lower sway struts every 20 m and at all four pier stations
        if abs(px) in (5.0, 25.0, 35.0, 55.0, 75.0, 95.0, 105.0):
            b.box((px, -0.84, 0.0), (0.40, 0.48, 2.0 * ROAD_HALF - 0.04), m["steel_dark"])
            over_channel = abs(px) in (5.0, 25.0)
            b.box((px, TRUSS_BOT_Y, 0.0), (0.36, 0.36, sway_inner), m["steel_dark"], solid=over_channel)
        if idx < 21:
            nx = xs[idx + 1]
            going_up = (idx % 2 == 0)
            ya = TRUSS_BOT_Y + 0.16 if going_up else TRUSS_TOP_Y - 0.16
            yb = TRUSS_TOP_Y - 0.16 if going_up else TRUSS_BOT_Y + 0.16
            diag_w = 0.38 if (idx % 2 == 0) else 0.34
            for sz in (-1.0, 1.0):
                b.beam((px, ya, sz * TRUSS_Z), (nx, yb, sz * TRUSS_Z), diag_w, 0.34, m["steel_dark"], solid=True)
            if idx % 3 == 0:
                s = 1.0 if idx % 2 == 0 else -1.0
                b.beam((px + 0.25, TRUSS_BOT_Y, -s * (TRUSS_Z - 0.26)), (nx - 0.25, TRUSS_BOT_Y, s * (TRUSS_Z - 0.26)), 0.18, 0.14, m["steel_dark"])

    # Two river navigation lamp faces under the middle span at x = 0 with brackets embedded 10 cm into -9.18 m bottom chords
    for sz, face_key in ((-1.0, "back"), (1.0, "front")):
        lz = sz * (TRUSS_Z + 0.08)
        b.box((0.0, -9.16, lz), (0.34, 0.16, 0.20), m["steel_dark"])
        b.box((0.0, -9.35, lz), (0.48, 0.26, 0.24), m["steel_dark"], faces={face_key: m["lamp"]})

    # Two 45 m approach steel plate-girder spans (webs strictly between flanges, resting on stepped abutments, solid)
    fl_h = 0.12
    web_bot = -2.42 + fl_h   # -2.30 m
    web_top = SLAB_BOT - fl_h  # -0.72 m
    for sign_x in (-1.0, 1.0):
        x0, x1 = sorted((sign_x * (TRUSS_HALF + 0.26), sign_x * (HALF_L - 4.40)))
        xm, span = 0.5 * (x0 + x1), x1 - x0
        for sz in (-1.0, 1.0):
            gz = sz * 2.75
            b.box((xm, 0.5 * (web_bot + web_top), gz), (span, web_top - web_bot, 0.20), m["steel_slate"])
            b.box((xm, SLAB_BOT - 0.5 * fl_h, gz), (span, fl_h, 0.48), m["steel_dark"])
            b.box((xm, -2.42 + 0.5 * fl_h, gz), (span, fl_h, 0.50), m["steel_dark"])
            b.hit((xm, 0.5 * (-2.42 + SLAB_BOT), gz), (span, SLAB_BOT - -2.42, 0.50))
        for ax in (116.25, BENT_X, 138.75):
            b.box((sign_x * ax, -1.51, 0.0), (0.20, 1.36, 5.30), m["steel_dark"])


def build_near():
    oc.reset()
    m = make_mats(include_lamp_and_sign=True)
    b = Build(NAME)
    b.first = m["concrete"]

    add_parapets_plaques_and_lamps(b, m)
    add_deck_truss_and_approaches(b, m)
    for px, in_water in ((-TRUSS_HALF, False), (-WATER_PIER_X, True), (WATER_PIER_X, True), (TRUSS_HALF, False)):
        add_pier(b, m, px, in_water)
    for bx in (-BENT_X, BENT_X):
        add_approach_bent(b, m, bx)
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    notes = (
        "300 m state steel deck-truss road bridge (45, 70, 70, 70 and 45 m) over Oxgate's big river, "
        "less the country road's 7.60 m deck and 0.60 m slab (ROAD_HALF = 3.80 m). Continuous 210 m "
        "solid deck truss (10 m panels, 8.0 m deep) on two +/-35 m water piers (flush cutwaters) and "
        "two +/-105 m bank piers (feet -32.8 m), two 45 m solid steel girder approaches with +/-127.5 m "
        "concrete bents, +/-150 m stepped abutments, 0.84/1.14 m parapets matching solid on 0.50 m edge "
        "beams, four alternating pier lamps (face 6.36 m), two chord-bracketed midspan river lamps, and "
        "two blank 0.6 x 0.4 m date plaques."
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

    # 2 edge-parapet strips + 2 approach girder blocks (4 boxes = 48 tris)
    for sz in (-1.0, 1.0):
        bf.box((0.0, -0.02, sz * (ROAD_HALF + 0.5 * PARAPET_W)), (2.0 * HALF_L, 2.32, PARAPET_W), m["concrete"])
    for sx in (-1.0, 1.0):
        bf.box((sx * 125.3, -1.51, 0.0), (40.6, 1.82, 5.80), m["steel_slate"])

    # 210 m deck-truss silhouette: 2 bottom chords + 12 symmetric V-truss diagonals + 4 pier cross-frames (18 boxes = 216 tris)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        bf.box((0.0, TRUSS_BOT_Y, tz), (210.0, 0.56, 0.56), m["steel_slate"])
        for x0, xm, x1 in ((-105.0, -70.0, -35.0), (-35.0, 0.0, 35.0), (35.0, 70.0, 105.0)):
            bf.beam((x0, TRUSS_BOT_Y, tz), (xm, TRUSS_TOP_Y, tz), 0.48, 0.44, m["steel_dark"])
            bf.beam((xm, TRUSS_TOP_Y, tz), (x1, TRUSS_BOT_Y, tz), 0.48, 0.44, m["steel_dark"])
    for px in (-105.0, -35.0, 35.0, 105.0):
        bf.box((px, -4.92, 0.0), (0.56, 8.00, 2.0 * TRUSS_Z + 0.56), m["steel_slate"])

    # 4 piers + 2 approach bents + 2 abutments (8 boxes = 96 tris) -> total = 48 + 216 + 96 = 360 tris (<= 360)
    for px in (-105.0, -35.0, 35.0, 105.0):
        bf.box((px, 0.5 * (PIER_FOOT + -9.18), 0.0), (3.50, -9.18 - PIER_FOOT, 8.60), m["concrete"])
    for bx in (-BENT_X, BENT_X):
        bf.box((bx, 0.5 * (-18.60 + -2.42), 0.0), (1.80, -2.42 - -18.60, 7.00), m["concrete"])
    for sx in (-1.0, 1.0):
        bf.box((sx * (HALF_L - 2.60), 0.5 * (-11.80 + SLAB_BOT), 0.0), (5.20, SLAB_BOT - -11.80, 2.0 * ROAD_HALF), m["concrete_dark"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_road_300: same origin, 210 m symmetric V-truss deck spans, four piers and approach bents, no solid, no lamps.",
    )
    assert rec["triangles"] <= 360, "far triangles %d > 360" % rec["triangles"]
    pictures(NAME + "_far", None)
    return rec


def check_near_invariants(b, rec):
    seen_t = rec["parts"][0]["triangles"]
    solid_t = rec["parts"][1]["triangles"]
    roles_n = len(rec["roles"])
    assert seen_t <= 3700, "seen triangles %d > 3700" % seen_t
    assert solid_t <= 1750, "solid triangles %d > 1750" % solid_t
    assert roles_n <= 13, "roles %d > 13" % roles_n
    for v in b.seen.mesh.vertices:
        gx, gy, gz = v.co.x, v.co.z, -v.co.y
        if abs(gz) < ROAD_HALF - 1e-3:
            assert gy <= SLAB_BOT + 1e-3, "vertex inside ROAD_HALF above -0.60: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        if abs(gx) <= 20.0 + 1e-3:
            assert gy >= -12.10 - 1e-3, "vertex in 40 m boat channel below -12.10: (%.3f, %.3f, %.3f)" % (gx, gy, gz)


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
        ("front", (26.0, -7.5, 358.0), (0.0, -13.5, 0.0)),
        ("back", (-151.8, 1.72, -0.85), (80.0, 1.35, 0.30)),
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
