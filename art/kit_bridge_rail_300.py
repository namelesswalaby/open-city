"""Oxgate's bridge kit (model 2, built third): 300 m single-track freight railway deck-truss & trestle bridge.

For the east-west freight railway over Oxgate's big river (crossing 3 in
docs/cards/data/oxgate_ring.json: 151 m of water, 299 m bank to bank, land 28.2 m up).
Long, high and thin, all its steel under the track: braced steel trestle towers on the
banks, three 50 m steel deck trusses on tall stone piers over the water.

Game axes: length along X (-150.0 .. +150.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the timber ties at the middle of the central 50 m deck truss.
  * Spans: 75, 50, 50, 50 and 75 m (300.0 m total).
  * River crossing (-75 .. +75 m): three 50 m steel deck trusses (panels of 10 m, 8.0 m deep)
    on four stone piers at x = +/-25.0 and +/-75.0 m (feet 33.7 m under the deck, symmetric
    cutwaters at both ends; clear of [-20, +20], nothing lower than 20.7 m within 20 m of zero).
  * Bank approaches (-150..-75 and +75..+150 m): five 15 m steel deck plate girder spans on
    four braced steel bents at 90, 105, 120 and 135 m out, braced together in pairs as towers
    ((90, 105) and (120, 135)). Bent feet sit 1.5 m under the straight line from (75.5, -28.2)
    to (149.5, 0.0). Plain stone abutments and wing walls at +/-150 m.
  * Carries: single standard-gauge track (from art/oxgate_main_rails.py; 1.435 m gauge,
    0.07 x 0.15 m rails from core/lines.gd) on a 3.80 m open timber deck, plus a full-length
    1.20 m service walk and 1.07 m handrail down +Z only (nothing on -Z). Two river lamp faces
    under the middle truss; no sign_panel.

Run with:  python3 art/build.py kit_bridge_rail_300
Writes mods/base/models/kit_bridge_rail_300.glb and kit_bridge_rail_300_far.glb.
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

NAME = "kit_bridge_rail_300"
HALF_L = 150.00         # 300.0 m total (-150 .. +150)
RIVER_HALF = 75.00      # three 50 m deck trusses (-75..-25, -25..+25, +25..+75)
INNER_PIER_X = 25.00    # stone piers at +/-25 m and +/-75 m (clear of [-20, +20])
PIER_FOOT = -33.70      # 33.7 m under the deck
TRUSS_TOP_Y = -0.52     # top chord centre under ties
TRUSS_BOT_Y = -8.52     # bottom chord centre (exact 8.00 m truss depth)
TRUSS_Z = 1.48          # all steel under the 3.80 m track deck
DECK_W = 3.80           # open timber deck (-1.90 .. +1.90, from oxgate_main_rails.py)
WALK_W = 1.20           # full-length +Z service walk (+1.90 .. +3.10)
HANDRAIL_H = 1.07       # 1.07 m handrail along +Z only
GAUGE = 1.435           # standard gauge (core/lines.gd)
RAIL_W = 0.07
RAIL_H = 0.15
RAIL_Z = 0.5 * GAUGE + 0.5 * RAIL_W   # 0.7525 m

BENT_XS = (90.0, 105.0, 120.0, 135.0)

COLOURS = {
    "steel": "#282e33",         # dark freight-line weathered steel trusses & towers
    "steel_rib": "#394148",     # secondary bracing, girders & rails
    "timber": "#594533",        # creosoted open timber ties & service walk
    "stone": "#9a9280",         # coursed river stone piers & abutments
    "stone_wet": "#5c584a",     # water-stained lower pier masonry
    "lamp": "#f3e4b2",          # two river navigation lamp faces under midspan
}


def make_mats(include_lamp=True):
    m = {}
    for role, col in COLOURS.items():
        if not include_lamp and role == "lamp":
            continue
        rough = 0.28 if role == "lamp" else (0.45 if "steel" in role else 0.90)
        m[role] = oc.mat(role, col, rough=rough)
    return m


def bent_foot_y(ax):
    """1.5 m under straight line from water's edge (75.5 m, -28.2 m) to bank top (149.5 m, 0.0 m)."""
    t = (149.5 - ax) / (149.5 - 75.5)
    return -28.20 * t - 1.50


def add_stone_pier(b, m, x_mid, is_outer):
    """Tall stone river pier at x = +/-25 or +/-75 m, foot at -33.70 m, cutwaters both ends."""
    z_half = 2.45
    wet_top = -24.50
    cap_top = -8.78
    b.box((x_mid, 0.5 * (PIER_FOOT + wet_top), 0.0), (3.80, wet_top - PIER_FOOT, 2.0 * z_half), m["stone_wet"], solid=True)
    b.box((x_mid, 0.5 * (wet_top + cap_top - 0.60), 0.0), (3.40, (cap_top - 0.60) - wet_top, 2.0 * (z_half - 0.14)), m["stone"], solid=True)
    # Symmetric cutwaters (-Z and +Z) so the bridge can be placed either way round
    nose = z_half + 1.75
    for sz in (-1.0, 1.0):
        zb = sz * (z_half - 0.16)
        zp = sz * nose
        pts = [(x_mid - 1.75, zb), (x_mid, zp), (x_mid + 1.75, zb)]
        if sz > 0:
            pts = pts[::-1]
        b.slab(pts, PIER_FOOT, wet_top, m["stone_wet"], solid=True)
        b.slab(pts, wet_top, -18.00, m["stone"], solid=True)
    # Main deck-truss stone bridge seat (-9.38 .. -8.78 m)
    b.box((x_mid, cap_top - 0.30, 0.0), (3.80, 0.60, 2.0 * (z_half + 0.12)), m["stone"], solid=True)
    # On outer +/-75 m piers, a stepped bank-side stone pedestal rises to -2.10 m to seat the approach plate girders
    if is_outer:
        sx = 1.0 if x_mid > 0 else -1.0
        b.box((x_mid + sx * 0.85, 0.5 * (cap_top + -2.10), 0.0), (1.90, -2.10 - cap_top, 3.60), m["stone"], solid=True)


def add_abutment(b, m, sign_x):
    """Plain stone abutment and wing walls at x = +/-150 m (strictly inside +/-150 m)."""
    foot_y = -6.20
    xm = sign_x * (HALF_L - 2.40)
    b.box((xm, 0.5 * (foot_y + -0.22), 0.55), (4.80, -0.22 - foot_y, 6.40), m["stone"], solid=True)
    for zc in (-2.14, 3.32):
        wxm = sign_x * (HALF_L - 3.50)
        b.box((wxm, 0.5 * (foot_y + 0.00), zc), (7.00, 0.00 - foot_y, 0.44), m["stone"], solid=True)


def add_track_deck_and_walk(b, m):
    """Single track on 3.80 m open timber deck + full-length 300 m 1.20 m +Z service walk & handrail."""
    # Full side-to-side solid collider covering both the 3.80 m deck and 1.20 m +Z walk (-1.90 .. +3.10 m)
    b.hit((0.0, -0.11, 0.60), (2.0 * HALF_L, 0.24, DECK_W + WALK_W))

    # Running rails (0.07 x 0.15 m), outer timber wheel-guard kerbs, and under-tie longitudinal stringers
    for sz in (-1.0, 1.0):
        b.box((0.0, 0.5 * RAIL_H, sz * RAIL_Z), (2.0 * HALF_L, RAIL_H, RAIL_W), m["steel_rib"])
        b.box((0.0, 0.07, sz * 1.74), (2.0 * HALF_L, 0.14, 0.18), m["timber"])
        b.box((0.0, -0.24, sz * 0.80), (2.0 * HALF_L - 1.0, 0.16, 0.24), m["timber"])

    # Open timber cross-ties across 300 m (48 tie clusters -> 576 tris, keeping seen < 3,600)
    n_ties = 48
    pitch = (2.0 * HALF_L - 1.20) / n_ties
    for i in range(n_ties):
        tx = -HALF_L + 0.60 + (i + 0.5) * pitch
        b.box((tx, -0.10, 0.0), (0.48, 0.20, DECK_W), m["timber"])

    # Full-length 1.20 m service walk on +Z (+1.90 .. +3.10 m) & 1.07 m handrail (nothing on -Z)
    b.box((0.0, -0.045, 2.50), (2.0 * HALF_L, 0.09, 1.16), m["timber"])
    b.box((0.0, HANDRAIL_H - 0.03, 3.04), (2.0 * HALF_L, 0.06, 0.07), m["steel_rib"])
    b.box((0.0, 0.54, 3.04), (2.0 * HALF_L, 0.05, 0.06), m["steel_rib"])
    b.hit((0.0, 0.5 * HANDRAIL_H, 3.04), (2.0 * HALF_L, HANDRAIL_H, 0.12))
    # 21 handrail posts every 15.0 m across the full 300 m length
    for k in range(21):
        px = -HALF_L + 0.25 + k * (2.0 * HALF_L - 0.50) / 20.0
        b.box((px, 0.5 * HANDRAIL_H, 3.04), (0.08, HANDRAIL_H, 0.08), m["steel"])


def add_deck_trusses(b, m):
    """Three 50 m steel deck trusses (-75..-25, -25..+25, +25..+75), 10 m panels, 8.0 m deep under track."""
    # Continuous top and bottom chords across the 150 m river crossing (4 boxes)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        b.box((0.0, TRUSS_TOP_Y, tz), (2.0 * RIVER_HALF, 0.48, 0.48), m["steel"])
        b.box((0.0, TRUSS_BOT_Y, tz), (2.0 * RIVER_HALF, 0.48, 0.48), m["steel"])

    xs = [-RIVER_HALF + 10.0 * i for i in range(16)]   # -75, -65, ..., +75 (15 panels of 10 m)
    for idx, px in enumerate(xs):
        for sz in (-1.0, 1.0):
            tz = sz * TRUSS_Z
            b.box((px, 0.5 * (TRUSS_BOT_Y + TRUSS_TOP_Y), tz), (0.42, TRUSS_TOP_Y - TRUSS_BOT_Y, 0.44), m["steel"])
        # Upper floorbeam cantilevered out to +3.08 m on +Z to carry the full-length service walk
        b.box((px, -0.42, 0.62), (0.36, 0.40, 4.92), m["steel_rib"])
        # Lower sway strut every 20 m and at the four pier stations
        if idx % 2 == 0 or abs(px) in (25.0, 75.0):
            b.box((px, TRUSS_BOT_Y, 0.0), (0.34, 0.34, 2.0 * TRUSS_Z), m["steel_rib"])
        # Panel diagonals (alternating Warren V-truss) + every-other-panel bottom lateral brace
        if idx < 15:
            nx = xs[idx + 1]
            going_up = (idx % 2 == 0)
            ya = TRUSS_BOT_Y + 0.15 if going_up else TRUSS_TOP_Y - 0.15
            yb = TRUSS_TOP_Y - 0.15 if going_up else TRUSS_BOT_Y + 0.15
            for sz in (-1.0, 1.0):
                b.beam((px, ya, sz * TRUSS_Z), (nx, yb, sz * TRUSS_Z), 0.36, 0.32, m["steel_rib"])
            if idx % 3 == 0:
                s = 1.0 if idx % 2 == 0 else -1.0
                b.beam((px, TRUSS_BOT_Y, -s * (TRUSS_Z - 0.20)), (nx, TRUSS_BOT_Y, s * (TRUSS_Z - 0.20)), 0.18, 0.14, m["steel_rib"])

    # Two boat navigation lamp faces under the middle truss at x = 0, facing -Z and +Z
    lamp_y = TRUSS_BOT_Y - 0.38   # -8.90 m (11.80 m above the -20.70 m boat ceiling!)
    b.box((0.0, lamp_y, -(TRUSS_Z + 0.10)), (0.46, 0.28, 0.24), m["steel"], faces={"back": m["lamp"]})
    b.box((0.0, lamp_y, (TRUSS_Z + 0.10)), (0.46, 0.28, 0.24), m["steel"], faces={"front": m["lamp"]})


def add_approach_viaducts(b, m):
    """Five 15 m deck plate girder spans on four braced steel bents paired into two towers per bank."""
    top_y = -2.10
    batter = 0.11   # outward Z batter per metre of drop

    for sign_x in (-1.0, 1.0):
        x0, x1 = sorted((sign_x * RIVER_HALF, sign_x * (HALF_L - 0.35)))
        xm, span = 0.5 * (x0 + x1), x1 - x0
        # Pair of continuous 75 m steel deck plate girders
        for sz in (-1.0, 1.0):
            gz = sz * 1.08
            b.box((xm, 0.5 * (top_y + -0.26), gz), (span, -0.26 - top_y, 0.20), m["steel"])
            b.box((xm, -0.31, gz), (span, 0.10, 0.46), m["steel_rib"])
            b.box((xm, top_y + 0.05, gz), (span, 0.10, 0.48), m["steel_rib"])
        # Transverse floor/walk support brackets every 15 m
        for ax in (82.5, 90.0, 105.0, 120.0, 135.0, 142.5):
            bx = sign_x * ax
            b.box((bx, -0.52, 0.62), (0.28, 0.44, 4.92), m["steel_rib"])

        # Four braced steel bents at 90, 105, 120 and 135 m out
        z_top = 1.16
        feet = {}
        for ax in BENT_XS:
            bx = sign_x * ax
            fy = bent_foot_y(ax)
            feet[ax] = fy
            h = top_y - fy
            z_bot = z_top + batter * h
            # Cap beam under deck girders
            b.box((bx, top_y - 0.18, 0.0), (0.52, 0.36, 2.0 * z_top + 0.70), m["steel"])
            # Two battered legs — EACH LEG ONE SOLID BOX ("each bent's legs as one box a leg")
            for sz in (-1.0, 1.0):
                b.beam((bx, top_y - 0.24, sz * z_top), (bx, fy, sz * z_bot), 0.44, 0.44, m["steel"], solid=True)
            # Transverse X-bracing across the bent
            ym = 0.5 * (top_y - 0.30 + fy + 1.20)
            zm_top = z_top + 0.05
            zm_bot = z_top + batter * (top_y - (fy + 1.20))
            b.beam((bx, top_y - 0.35, -zm_top), (bx, fy + 1.20, zm_bot), 0.20, 0.18, m["steel_rib"])
            b.beam((bx, top_y - 0.35, zm_top), (bx, fy + 1.20, -zm_bot), 0.20, 0.18, m["steel_rib"])
            if h > 13.0:
                zh = z_top + batter * (top_y - ym)
                b.box((bx, ym, 0.0), (0.24, 0.24, 2.0 * zh), m["steel_rib"])

        # Longitudinal tower bracing in pairs: (90, 105) and (120, 135)
        for a0, a1 in ((90.0, 105.0), (120.0, 135.0)):
            xa, xb = sign_x * a0, sign_x * a1
            ya_low = feet[a0] + 1.50
            yb_low = feet[a1] + 1.50
            za_low = z_top + batter * (top_y - ya_low)
            zb_low = z_top + batter * (top_y - yb_low)
            for sz in (-1.0, 1.0):
                # Longitudinal girt near tower base + X-diagonals tying the two bents into a tower
                b.beam((xa, ya_low, sz * za_low), (xb, yb_low, sz * zb_low), 0.22, 0.22, m["steel_rib"])
                b.beam((xa, top_y - 0.40, sz * z_top), (xb, yb_low, sz * zb_low), 0.20, 0.18, m["steel_rib"])
                b.beam((xb, top_y - 0.40, sz * z_top), (xa, ya_low, sz * za_low), 0.20, 0.18, m["steel_rib"])


def build_near():
    oc.reset()
    m = make_mats(include_lamp=True)
    b = Build(NAME)
    b.first = m["steel"]

    add_track_deck_and_walk(b, m)
    add_deck_trusses(b, m)
    add_approach_viaducts(b, m)

    for px in (-RIVER_HALF, -INNER_PIER_X, INNER_PIER_X, RIVER_HALF):
        add_stone_pier(b, m, px, is_outer=(abs(px) > 50.0))
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    notes = (
        "300 m single-track freight railway bridge (75, 50, 50, 50 and 75 m) over Oxgate's big river: "
        "three 50 m steel deck trusses (10 m panels, 8.0 m deep) on four tall stone piers (+/-25 and "
        "+/-75 m, feet -33.7 m, double-ended cutwaters), flanked on each bank by five 15 m deck plate "
        "girder spans on four braced steel bents (90, 105, 120, 135 m, feet 1.5 m below bank line) "
        "paired into towers, +/-150 m stone abutments, 3.80 m open timber deck, full-length 1.20 m +Z "
        "service walk with 1.07 m handrail, and two midspan river lamps."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near_invariants(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(include_lamp=False)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["steel"]

    # Deck + walk strip (1 box = 12 tris) & approach plate girders (2 boxes = 24 tris)
    bf.box((0.0, -0.10, 0.60), (2.0 * HALF_L, 0.24, DECK_W + WALK_W), m["timber"])
    for sx in (-1.0, 1.0):
        bf.box((sx * 112.5, -1.18, 0.0), (75.0, 1.84, 2.50), m["steel"])

    # River 150 m deck-truss silhouette: 2 top chords, 2 bottom chords, 4 cross-frames, 6 diagonals (14 boxes = 168 tris)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        bf.box((0.0, TRUSS_TOP_Y, tz), (150.0, 0.52, 0.52), m["steel"])
        bf.box((0.0, TRUSS_BOT_Y, tz), (150.0, 0.52, 0.52), m["steel"])
        for x0, x1 in ((-75.0, -25.0), (-25.0, 25.0), (25.0, 75.0)):
            bf.beam((x0, TRUSS_BOT_Y, tz), (x1, TRUSS_TOP_Y, tz), 0.44, 0.40, m["steel_rib"])
    for px in (-75.0, -25.0, 25.0, 75.0):
        bf.box((px, -4.52, 0.0), (0.50, 8.00, 2.0 * TRUSS_Z + 0.50), m["steel"])

    # 4 stone river piers (48 tris) + 4 bank steel tower silhouettes (48 tris) + 2 abutments (24 tris) -> total = 324 tris (<= 360)
    for px in (-75.0, -25.0, 25.0, 75.0):
        bf.box((px, 0.5 * (PIER_FOOT + -8.78), 0.0), (3.60, -8.78 - PIER_FOOT, 4.90), m["stone"])
    for sx in (-1.0, 1.0):
        for ax, fy in ((97.5, bent_foot_y(97.5)), (127.5, bent_foot_y(127.5))):
            bf.box((sx * ax, 0.5 * (fy + -2.10), 0.0), (14.6, -2.10 - fy, 3.20), m["steel"])
        bf.box((sx * (HALF_L - 2.40), -3.20, 0.55), (4.80, 6.00, 6.40), m["stone"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_rail_300: same origin, deck trusses, stone piers and bank towers, no solid, no lamps.",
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
        # Nothing above rail head (+0.15 m) anywhere on the track side (-Z): "all its steel under the track"
        if gz < 1.95:
            assert gy <= 0.16 + 1e-3, "steel/part above track on -Z side: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        # Central 40 m boat channel: nothing lower than 20.7 m under the deck (gy >= -20.70 m)
        if abs(gx) <= 20.0 + 1e-3:
            assert gy >= -20.70 - 1e-3, "vertex in 40 m boat channel below -20.70: (%.3f, %.3f, %.3f)" % (gx, gy, gz)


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
        ("front", (26.0, -7.5, 356.0), (0.0, -14.5, 0.0)),
        ("back", (-148.5, 1.75, 0.55), (60.0, 1.15, 0.35)),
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
