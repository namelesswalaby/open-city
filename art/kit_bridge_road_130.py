"""Oxgate's bridge kit: 130 m county catalogue humped Parker through-truss road bridge.

For ordinary country roads over Oxgate's smaller river arm where the banks stand low
(crossings 10 and 12 in docs/cards/data/oxgate_ring.json: 46 and 51 m of water, 127 and
111 m bank to bank, land 15.7 and 11.5 m up). Bought from a bridge company's catalogue
about 1915: wide, light and humped, keeping its steel above the road and out of the flood
(contrasting with kit_bridge_rail_130's flat-topped, tall, narrow, heavy railway truss).

Game axes: length along X (-65.0 .. +65.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the road deck at the middle of the main 60 m span.
  * Carries `country` roads: ROAD_HALF = 3.80 m (two 3.5 m lanes + 0.3 m shoulders, on the
    road's own 0.60 m solid slab y = -0.60 .. 0.00 m, no walk). Nothing stands in the road
    above y = -0.60 m; overhead truss steel across the road stays >= 5.0 m (CLEAR_ROAD,
    tools/plan_oxgate_wend.py), and the trusses' inner faces stand >= 4.20 m from centre.
  * Spans: 35, 60 and 35 m. Main span (-30 .. +30 m) is an 8-panel (7.5 m) polygonal
    humped Parker steel through truss, tallest at x = 0. Each approach is two 17.5 m steel
    beam spans.
  * Two concrete piers at x = +/-30.0 m (feet -21.20 m, double-ended cutwaters), two
    concrete bents at x = +/-47.5 m, and plain concrete abutments/wing walls at +/-65.0 m.
  * Steel railings on 0.36 m edge beams just outside ROAD_HALF (top +1.12 m, from
    art/oxgate_gorge_bridge.py), inside the truss and along the approaches. No road lamps;
    two boat lamp faces under x = 0, and one blank 0.9 x 0.6 m sign_panel builder's plate
    on each portal.

Run with:  python3 art/build.py kit_bridge_road_130
Writes mods/base/models/kit_bridge_road_130.glb and kit_bridge_road_130_far.glb.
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

NAME = "kit_bridge_road_130"
ROAD_HALF = 3.80        # country road half-width; road slab underside at y = -0.60 m
SLAB_BOT = -0.60
HALF_L = 65.00          # 130.0 m total (-65 .. +65)
TRUSS_HALF = 30.00      # 60.0 m main span (-30 .. +30), 8 panels of 7.5 m
PANEL = 7.50
BENT_X = 47.50          # approach concrete bents at +/-47.5 m
PIER_FOOT = -21.20      # 21.2 m under the deck
EDGE_W = 0.36           # 0.36 m edge beam & railing width outside ROAD_HALF
RAIL_TOP = 1.12         # 1.12 m steel railing height over road (oxgate_gorge_bridge.py)
CLEAR_ROAD = 5.00       # overhead clearance over road (tools/plan_oxgate_wend.py)
TRUSS_IN_MIN = 4.20     # trusses' inner faces no nearer than 4.20 m to middle line
CHORD_W = 0.40          # light 1915 catalogue steel members
TRUSS_Z = 4.46          # inner face at 4.46 - 0.20 = 4.26 m >= 4.20 m!
BOT_Y = -0.43           # bottom chord (-0.61 .. -0.25 m) overlaps -0.60 m floorbeams by 1 cm

# Polygonal humped Parker top chord heights at panel stations 0..8 (-30 .. +30 m)
TOP_YS = (-0.43, 5.86, 7.18, 8.02, 8.32, 8.02, 7.18, 5.86, -0.43)

COLOURS = {
    "steel_sage": "#5d6e67",    # weathered pale county-catalogue sage-grey painted steel
    "steel_trim": "#43504b",    # gussets, floorbeams & steel guardrail bars
    "concrete": "#9c978d",      # 1915 poured concrete piers, bents & edge beams
    "concrete_dark": "#7d7970", # darker plinths & wing walls
    "concrete_wet": "#5c5950",  # river-stained pier bases
    "lamp": "#f3e4b2",          # two river navigation lamp faces under midspan
    "sign_panel": "#e0dac9",    # blank 0.9 x 0.6 m portal builder's plates
}


def make_mats(include_lamp_and_sign=True):
    m = {}
    for role, col in COLOURS.items():
        if not include_lamp_and_sign and role in ("lamp", "sign_panel"):
            continue
        rough = 0.28 if role == "lamp" else (0.48 if "steel" in role else 0.88)
        m[role] = oc.mat(role, col, rough=rough)
    return m


def add_pier(b, m, x_mid):
    """Concrete pier at x = +/-30 m, clear of water, foot at -21.20 m, double-ended cutwaters."""
    z_half = TRUSS_Z + 0.55
    wet_top = -15.60
    plinth_top = -11.80
    cap_top = -1.52
    b.box((x_mid, 0.5 * (PIER_FOOT + wet_top), 0.0), (3.10, wet_top - PIER_FOOT, 2.0 * z_half), m["concrete_wet"], solid=True)
    b.box((x_mid, 0.5 * (wet_top + plinth_top), 0.0), (2.95, plinth_top - wet_top, 2.0 * (z_half - 0.08)), m["concrete_dark"], solid=True)
    nose = z_half + 1.50
    for sz in (-1.0, 1.0):
        # Butt triangular cutwaters flush against plinth faces so top/bottom planes never overlap
        zb_wet = sz * z_half
        pts_wet = [(x_mid - 1.45, zb_wet), (x_mid, sz * nose), (x_mid + 1.45, zb_wet)]
        if sz > 0:
            pts_wet = pts_wet[::-1]
        b.slab(pts_wet, PIER_FOOT, wet_top, m["concrete_wet"], solid=True)

        zb_dark = sz * (z_half - 0.08)
        pts_dark = [(x_mid - 1.40, zb_dark), (x_mid, sz * (nose - 0.06)), (x_mid + 1.40, zb_dark)]
        if sz > 0:
            pts_dark = pts_dark[::-1]
        b.slab(pts_dark, wet_top, plinth_top, m["concrete_dark"], solid=True)
    # Twin-pilastered concrete pier wall & bridge-seat cap
    b.box((x_mid, 0.5 * (plinth_top + cap_top - 0.50), 0.0), (2.50, (cap_top - 0.50) - plinth_top, 2.0 * (z_half - 0.18)), m["concrete"], solid=True)
    b.box((x_mid, cap_top - 0.25, 0.0), (2.90, 0.50, 2.0 * z_half), m["concrete"], solid=True)


def add_concrete_bent(b, m, x_mid):
    """Two-column poured concrete bent at x = +/-47.5 m carrying the two 17.5 m approach beam spans."""
    foot_y = -13.80
    cap_bot = -2.18
    cap_top = -1.56
    for sz in (-1.0, 1.0):
        b.box((x_mid, 0.5 * (foot_y + cap_bot), sz * 2.65), (1.35, cap_bot - foot_y, 1.35), m["concrete"], solid=True)
    # Transverse tie strut (strictly between +/-1.975 m column inner faces) & cap beam
    b.box((x_mid, -7.80, 0.0), (0.95, 0.85, 3.95), m["concrete_dark"], solid=True)
    b.box((x_mid, 0.5 * (cap_bot + cap_top), 0.0), (1.60, cap_top - cap_bot, 2.0 * (ROAD_HALF + EDGE_W)), m["concrete"], solid=True)


def add_abutment(b, m, sign_x):
    """Stepped concrete abutment and wing walls at x = +/-65 m (zero coplanar faces with edge beams or girders)."""
    foot_y = -8.80
    seat_y = -1.56
    # Lower abutment stem (-8.80 .. -1.56 m, x = +/-60.40 .. +/-65.00 m) supporting approach beam ends
    xm_low = sign_x * (HALF_L - 2.30)
    b.box((xm_low, 0.5 * (foot_y + seat_y), 0.0), (4.60, seat_y - foot_y, 2.0 * ROAD_HALF + 0.04), m["concrete_dark"], solid=True)
    # Upper backwall (-1.56 .. -0.60 m, x = +/-61.20 .. +/-65.00 m) behind approach beam ends
    xm_back = sign_x * (HALF_L - 1.90)
    b.box((xm_back, 0.5 * (seat_y + SLAB_BOT), 0.0), (3.80, SLAB_BOT - seat_y, 2.0 * ROAD_HALF), m["concrete_dark"], solid=True)
    # Wing walls seated cleanly below the -0.96 m edge beams and stepped 2 cm proud of lower stem
    wxm = sign_x * (HALF_L - 3.61)
    for sz in (-1.0, 1.0):
        wz = sz * (ROAD_HALF + 0.02 + 0.5 * EDGE_W)
        b.box((wxm, 0.5 * (foot_y + 0.02 + -0.96), wz), (7.18, -0.96 - (foot_y + 0.02), EDGE_W), m["concrete"], solid=True)


def add_edge_beams_and_railings(b, m):
    """0.36 m edge beam and steel railing (both seen and solid topping out at +1.12 m)."""
    post_h = RAIL_TOP - 0.07
    for sz in (-1.0, 1.0):
        ez = sz * (ROAD_HALF + 0.5 * EDGE_W)   # +/-3.98 m (strictly outside 3.80 m, inside 4.26 m truss!)
        b.box((0.0, -0.48, ez), (2.0 * HALF_L, 0.96, EDGE_W), m["concrete_dark"])
        # Continuous solid collider matching the -0.96 m edge beam and +1.12 m visible railing top
        b.hit((0.0, 0.5 * (-0.96 + RAIL_TOP), ez), (2.0 * HALF_L, RAIL_TOP - -0.96, EDGE_W))
        # Open two-bar county steel lattice railing topping out at +1.12 m
        b.box((0.0, RAIL_TOP - 0.035, ez), (2.0 * HALF_L - 0.30, 0.07, 0.11), m["steel_trim"])
        b.box((0.0, 0.58, ez), (2.0 * HALF_L - 0.30, 0.06, 0.07), m["steel_sage"])
        n_posts = 35
        for i in range(n_posts):
            px = -HALF_L + 0.40 + i * (2.0 * HALF_L - 0.80) / (n_posts - 1)
            b.box((px, 0.5 * post_h, ez), (0.09, post_h, 0.09), m["steel_trim"])


def add_approach_beams(b, m):
    """Two 17.5 m rolled steel I-beam spans on each 35 m approach (webs trimmed between flanges, solid)."""
    top_fl_h = 0.09
    bot_fl_h = 0.09
    web_bot = -1.56 + bot_fl_h   # -1.47 m
    web_top = SLAB_BOT - top_fl_h  # -0.69 m
    for x0, x1 in ((-HALF_L + 3.80, -TRUSS_HALF - 0.10), (TRUSS_HALF + 0.10, HALF_L - 3.80)):
        xm, span = 0.5 * (x0 + x1), x1 - x0
        for gz in (-2.85, 0.00, 2.85):
            b.box((xm, 0.5 * (web_bot + web_top), gz), (span, web_top - web_bot, 0.16), m["steel_sage"])
            b.box((xm, SLAB_BOT - 0.5 * top_fl_h, gz), (span, top_fl_h, 0.36), m["steel_trim"])
            b.box((xm, -1.56 + 0.5 * bot_fl_h, gz), (span, bot_fl_h, 0.38), m["steel_trim"])
            b.hit((xm, 0.5 * (-1.56 + SLAB_BOT), gz), (span, SLAB_BOT - -1.56, 0.38))
        for cx in (x0 + 0.25 * span, xm, x0 + 0.75 * span):
            for sz in (-1.0, 1.0):
                b.box((cx, -1.08, sz * 1.425), (0.15, 0.72, 2.69), m["steel_trim"], solid=True)


def add_humped_parker_truss(b, m):
    """60 m 8-panel humped Parker steel through truss: wide, light, humped, and fully solid."""
    xs = [-TRUSS_HALF + i * PANEL for i in range(9)]

    # 1. Under-slab floor system (y = -1.52 .. -0.60 m; stringers stepped 2 cm below -0.60 m floorbeams)
    for gz in (-2.60, 0.00, 2.60):
        for idx in range(8):
            sxm = 0.5 * (xs[idx] + xs[idx + 1])
            b.box((sxm, -0.93, gz), (PANEL - 0.34, 0.62, 0.18), m["steel_trim"])
    for idx, px in enumerate(xs):
        b.box((px, -1.06, 0.0), (0.34, 0.92, 2.0 * TRUSS_Z + 0.36), m["steel_trim"], solid=True)
        if idx < 8:
            nx = xs[idx + 1]
            s = 1.0 if idx % 2 == 0 else -1.0
            b.beam((px + 0.20, -1.42, -s * (TRUSS_Z - 0.25)), (nx - 0.20, -1.42, s * (TRUSS_Z - 0.25)), 0.14, 0.10, m["steel_sage"])

    # 2. Twin wide side trusses at z = +/-4.46 m (inner faces at +/-4.26 m >= 4.20 m!)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        # Level bottom chord (-0.61 .. -0.25 m, solid)
        b.box((0.0, BOT_Y, tz), (2.0 * TRUSS_HALF + 0.50, 0.36, CHORD_W), m["steel_sage"], solid=True)
        # Inclined end posts (panels 0->1 and 8->7, solid)
        b.beam((xs[0], TOP_YS[0], tz), (xs[1], TOP_YS[1], tz), CHORD_W, 0.38, m["steel_sage"], solid=True)
        b.beam((xs[8], TOP_YS[8], tz), (xs[7], TOP_YS[7], tz), CHORD_W, 0.38, m["steel_sage"], solid=True)
        # Six polygonal humped Parker top-chord segments (panels 1..7, solid)
        for k in range(1, 7):
            b.beam((xs[k], TOP_YS[k], tz), (xs[k + 1], TOP_YS[k + 1], tz), CHORD_W, 0.38, m["steel_sage"], solid=True)
        # Seven slender verticals (stations 1..7, solid, ending neatly inside bottom/top chords)
        for k in range(1, 8):
            yh = TOP_YS[k] - 0.12
            yl = BOT_Y + 0.12
            b.box((xs[k], 0.5 * (yl + yh), tz), (0.28, yh - yl, 0.32), m["steel_sage"], solid=True)
        # Slender Parker tension diagonals (panels 1..6) + central X-counters (all solid!)
        for k in range(1, 7):
            if xs[k] + xs[k + 1] < 0:
                b.beam((xs[k], TOP_YS[k] - 0.15, tz), (xs[k + 1], BOT_Y + 0.15, tz), 0.22, 0.18, m["steel_trim"], solid=True)
            else:
                b.beam((xs[k + 1], TOP_YS[k + 1] - 0.15, tz), (xs[k], BOT_Y + 0.15, tz), 0.22, 0.18, m["steel_trim"], solid=True)
        b.beam((xs[3], BOT_Y + 0.16, tz), (xs[4], TOP_YS[4] - 0.16, tz + sz * 0.02), 0.14, 0.12, m["steel_trim"], solid=True)
        b.beam((xs[5], BOT_Y + 0.16, tz), (xs[4], TOP_YS[4] - 0.16, tz - sz * 0.02), 0.14, 0.12, m["steel_trim"], solid=True)

    # 3. Overhead portals (with 0.90 x 0.60 m blank sign_panel builder's plates), sway struts & top X-bracing
    #    Extended to z_span = 8.80 m (|z| <= 4.40 m) so every crosspiece seats 10 cm into the |z| = 4.30..4.62 verticals!
    z_span = 2.0 * (TRUSS_Z - 0.06)   # 8.80 m
    for k in range(1, 8):
        px, yh = xs[k], TOP_YS[k]
        if k in (1, 7):
            # Portal frame at y = 5.14 .. 6.02 m framing the 0.90 x 0.60 m builder's plate (5.26 .. 5.86 m)
            b.box((px, 5.20, 0.0), (0.24, 0.12, z_span), m["steel_sage"])
            b.box((px, 5.94, 0.0), (0.24, 0.16, z_span), m["steel_sage"])
            b.hit((px, 5.58, 0.0), (0.26, 0.88, z_span))
            side_w = 0.5 * (z_span - 0.90)
            for sz in (-1.0, 1.0):
                b.box((px, 5.57, sz * (0.45 + 0.5 * side_w)), (0.20, 0.62, side_w), m["steel_trim"])
                # Short corner knee braces seated into vertical posts and staying >= 5.06 m!
                b.beam((px, 5.14, sz * TRUSS_Z), (px, 5.36, sz * 3.55), 0.14, 0.14, m["steel_trim"])
            outer_face = "right" if px < 0 else "left"
            b.box((px, 5.57, 0.0), (0.26, 0.60, 0.90), m["steel_sage"], faces={outer_face: m["sign_panel"]})
        else:
            b.box((px, yh - 0.05, 0.0), (0.24, 0.24, z_span), m["steel_sage"], solid=True)
            for sz in (-1.0, 1.0):
                b.beam((px, yh - 0.72, sz * TRUSS_Z), (px, yh - 0.10, sz * 3.45), 0.14, 0.14, m["steel_trim"])

    # Top lateral X-bracing following the humped polygonal chord plane and seated into top chords
    for k in range(1, 7):
        xa, xb = xs[k], xs[k + 1]
        ya, yb = TOP_YS[k] - 0.06, TOP_YS[k + 1] - 0.06
        b.beam((xa, ya, -TRUSS_Z), (xb, yb, TRUSS_Z), 0.14, 0.10, m["steel_trim"])
        b.beam((xa, ya - 0.11, TRUSS_Z), (xb, yb - 0.11, -TRUSS_Z), 0.14, 0.10, m["steel_trim"])

    # 4. Two boat navigation lamp faces under x = 0 with brackets embedded 6 cm into the -1.52 m floorbeam
    for sz, face_key in ((-1.0, "back"), (1.0, "front")):
        lz = sz * (TRUSS_Z - 0.10)
        b.box((0.0, -1.52, lz), (0.28, 0.12, 0.16), m["steel_trim"])
        b.box((0.0, -1.68, lz), (0.42, 0.24, 0.22), m["steel_trim"], faces={face_key: m["lamp"]})


def build_near():
    oc.reset()
    m = make_mats(include_lamp_and_sign=True)
    b = Build(NAME)
    b.first = m["concrete"]

    add_edge_beams_and_railings(b, m)
    add_approach_beams(b, m)
    add_humped_parker_truss(b, m)
    for px in (-TRUSS_HALF, TRUSS_HALF):
        add_pier(b, m, px)
    for bx in (-BENT_X, BENT_X):
        add_concrete_bent(b, m, bx)
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    notes = (
        "130 m 1915 county catalogue humped Parker steel through-truss road bridge (35, 60 and 35 m) "
        "over Oxgate's smaller river arm where banks are low, less the country road's 7.60 m deck and "
        "0.60 m slab (ROAD_HALF = 3.80 m). Wide, light humped 8-panel truss (inner faces >= 4.20 m, "
        "overhead >= 5.0 m, all chords/verticals/diagonals/floorbeams/portals solid), four 17.5 m solid "
        "steel beam approach spans, two +/-30 m concrete piers (feet -21.2 m, cutwaters), two +/-47.5 m "
        "concrete bents, +/-65 m stepped abutments, 1.12 m steel railings matching solid on 0.36 m edge "
        "beams, two floorbeam-mounted midspan river lamps, and two blank 0.9 x 0.6 m portal plates."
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

    # Edge-railing strips (2 boxes = 24 tris) + approach steel beam pairs (4 boxes = 48 tris)
    for sz in (-1.0, 1.0):
        bf.box((0.0, 0.08, sz * (ROAD_HALF + 0.5 * EDGE_W)), (2.0 * HALF_L, 2.08, EDGE_W), m["concrete"])
    for x0, x1 in ((-HALF_L, -TRUSS_HALF), (TRUSS_HALF, HALF_L)):
        xm, sp = 0.5 * (x0 + x1), x1 - x0
        for sz in (-1.0, 1.0):
            bf.box((xm, -1.08, sz * 2.85), (sp, 0.96, 0.30), m["steel_sage"])

    # Simplified humped Parker truss with 3 verticals per side + 2 portals (20 boxes = 240 tris? Wait: 18 boxes = 216 tris!)
    # Wait: 24 + 48 + 216 + 72 = 360 tris exact! Let's check:
    # Per side: 1 bottom chord + 5 top/end segments + 2 verticals (-15, +15) = 8 boxes x 2 = 16 boxes + 2 portals = 18 boxes = 216 tris!
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        bf.box((0.0, BOT_Y, tz), (60.0, 0.38, CHORD_W), m["steel_sage"])
        pts = ((-30.0, -0.43), (-22.5, 5.86), (-7.5, 8.08), (7.5, 8.08), (22.5, 5.86), (30.0, -0.43))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            bf.beam((xa, ya, tz), (xb, yb, tz), CHORD_W, 0.38, m["steel_sage"])
        for px, yh in ((-15.0, 7.18), (15.0, 7.18)):
            bf.box((px, 0.5 * (BOT_Y + yh), tz), (0.30, yh - BOT_Y, 0.32), m["steel_sage"])
    for px in (-22.5, 22.5):
        bf.box((px, 5.56, 0.0), (0.36, 0.84, 2.0 * TRUSS_Z), m["steel_sage"])

    # 2 piers + 2 bents + 2 abutments (6 boxes = 72 tris) -> total = 24 + 48 + 216 + 72 = 360 tris (<= 360)
    for px in (-TRUSS_HALF, TRUSS_HALF):
        bf.box((px, 0.5 * (PIER_FOOT + BOT_Y), 0.0), (2.90, BOT_Y - PIER_FOOT, 2.0 * (TRUSS_Z + 0.50)), m["concrete"])
    for bx in (-BENT_X, BENT_X):
        bf.box((bx, 0.5 * (-13.80 + -1.56), 0.0), (1.50, -1.56 - -13.80, 6.80), m["concrete"])
    for sx in (-1.0, 1.0):
        bf.box((sx * (HALF_L - 2.30), 0.5 * (-8.80 + SLAB_BOT), 0.0), (4.60, SLAB_BOT - -8.80, 2.0 * ROAD_HALF), m["concrete_dark"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_road_130: same origin and wide humped Parker truss silhouette, no solid, no lamps.",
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
        # Roadway clear up to 5.00 m inside ROAD_HALF (3.80 m)
        if abs(gz) < ROAD_HALF - 1e-3 and gy > SLAB_BOT + 1e-3:
            assert gy >= CLEAR_ROAD - 1e-3, "vertex over road below 5.0 m: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        # Truss inner faces no nearer than 4.20 m to middle line (above 1.13 m railing top up to 5.00 m)
        if abs(gz) < TRUSS_IN_MIN - 1e-3 and gy > RAIL_TOP + 0.02:
            assert gy >= CLEAR_ROAD - 1e-3, "truss steel inside 4.20 m below 5.0 m: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        # Central 40 m boat channel: nothing lower than 4.0 m under the deck
        if abs(gx) <= 20.0 + 1e-3:
            assert gy >= -4.00 - 1e-3, "vertex in 40 m boat channel below -4.00: (%.3f, %.3f, %.3f)" % (gx, gy, gz)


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
        ("front", (18.0, 2.0, 162.0), (0.0, -4.5, 0.0)),
        ("back", (-63.8, 1.72, -0.60), (30.0, 2.20, 0.0)),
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
