"""Oxgate's bridge kit (model 2, built third): 300 m single-track freight railway deck-truss & trestle bridge.

For the east-west freight railway over Oxgate's big river (crossing 3 in
docs/cards/data/oxgate_ring.json: 151 m of water, 299 m bank to bank, land 28.2 m up).
Long, high and thin, all its steel under the track: braced steel trestle towers on the
banks, three 50 m steel deck trusses on tall stone piers over the water.

Game axes: length along X (-150.0 .. +150.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the timber deck at the middle of the central 50 m deck truss.
  * Spans: 75, 50, 50, 50 and 75 m (300.0 m total).
  * River crossing (-75 .. +75 m): three 50 m steel deck trusses (panels of 10 m, 8.0 m deep)
    on four stone piers at x = +/-25.0 and +/-75.0 m (feet 33.7 m under the deck, symmetric
    cutwaters at both ends; clear of [-20, +20], nothing lower than 20.7 m within 20 m of zero).
  * Bank approaches (-150..-75 and +75..+150 m): five 15 m steel deck plate girder spans on
    four braced steel bents at 90, 105, 120 and 135 m out, braced together in pairs as towers
    ((90, 105) and (120, 135)). Bent feet sit 1.5 m under the straight line from (75.5, -28.2)
    to (149.5, 0.0). Stepped stone abutments and wing walls at +/-150 m.
  * Carries: single standard-gauge track (from art/oxgate_main_rails.py; 1.435 m gauge,
    0.07 x 0.15 m rails from core/lines.gd) on a 3.80 m planked timber deck over cross-ties
    matching solid, plus a full-length 1.20 m clear service walk and outboard 1.07 m handrail
    down +Z only (nothing on -Z). Two river lamp faces under the middle truss; no sign_panel.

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
TRUSS_BOT_Y = -8.52     # bottom chord centre (exact 8.00 m truss depth; bottom at -8.76 m)
TRUSS_Z = 1.48          # all steel under the 3.80 m track deck
DECK_W = 3.80           # timber deck (-1.90 .. +1.90, from oxgate_main_rails.py)
WALK_W = 1.20           # full-length clear +Z service walk (+1.92 .. +3.12)
HANDRAIL_H = 1.07       # 1.07 m handrail set outboard along +Z only
GAUGE = 1.435           # standard gauge (core/lines.gd)
RAIL_W = 0.07
RAIL_H = 0.15
RAIL_Z = 0.5 * GAUGE + 0.5 * RAIL_W   # 0.7525 m

BENT_XS = (90.0, 105.0, 120.0, 135.0)

COLOURS = {
    "steel": "#282e33",         # dark freight-line weathered steel trusses & towers
    "steel_rib": "#394148",     # secondary bracing, girders & rails
    "timber": "#594533",        # creosoted timber deck boards, ties & service walk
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
    """Tall stone river pier at x = +/-25 or +/-75 m, foot at -33.70 m, flush cutwaters both ends."""
    z_half = 2.45
    wet_top = -24.50
    cap_top = -8.76   # touches -8.76 m bottom chords directly (0.0 cm gap!)
    b.box((x_mid, 0.5 * (PIER_FOOT + wet_top), 0.0), (3.80, wet_top - PIER_FOOT, 2.0 * z_half), m["stone_wet"])
    b.box((x_mid, 0.5 * (wet_top + cap_top - 0.60), 0.0), (3.40, (cap_top - 0.60) - wet_top, 2.0 * (z_half - 0.14)), m["stone"])
    b.box((x_mid, cap_top - 0.30, 0.0), (3.80, 0.60, 2.0 * (z_half + 0.12)), m["stone"])
    b.hit((x_mid, 0.5 * (PIER_FOOT + cap_top), 0.0), (3.80, cap_top - PIER_FOOT, 2.0 * (z_half + 0.12)))
    # Symmetric flush cutwaters (-Z and +Z) so top/bottom planes never overlap
    nose = z_half + 1.75
    for sz in (-1.0, 1.0):
        zb_wet = sz * z_half
        pts_wet = [(x_mid - 1.75, zb_wet), (x_mid, sz * nose), (x_mid + 1.75, zb_wet)]
        if sz > 0:
            pts_wet = pts_wet[::-1]
        b.slab(pts_wet, PIER_FOOT, wet_top, m["stone_wet"])

        zb_up = sz * (z_half - 0.14)
        pts_up = [(x_mid - 1.65, zb_up), (x_mid, sz * (nose - 0.10)), (x_mid + 1.65, zb_up)]
        if sz > 0:
            pts_up = pts_up[::-1]
        b.slab(pts_up, wet_top, -18.00, m["stone"])
        b.slab(pts_wet, PIER_FOOT, -18.00, m["stone_wet"], solid=True, seen=False)
    # On outer +/-75 m piers, a stepped bank-side stone pedestal rises to -2.10 m to seat the approach plate girders
    if is_outer:
        sx = 1.0 if x_mid > 0 else -1.0
        b.box((x_mid + sx * 1.00, 0.5 * (cap_top + -2.10), 0.0), (1.60, -2.10 - cap_top, 3.60), m["stone"], solid=True)


def add_abutment(b, m, sign_x):
    """Stepped stone abutment and wing walls at x = +/-150 m (zero coplanar overlap, strictly inside +/-150 m)."""
    foot_y = -6.20
    seat_y = -2.10
    xm_low = sign_x * (HALF_L - 2.40)
    b.box((xm_low, 0.5 * (foot_y + seat_y), 0.61), (4.80, seat_y - foot_y, 5.06), m["stone"])
    xm_back = sign_x * (HALF_L - 2.20)
    b.box((xm_back, 0.5 * (seat_y + -0.09), 0.61), (4.40, -0.09 - seat_y, 5.02), m["stone"])
    b.hit((xm_low, 0.5 * (foot_y + -0.04), 0.61), (4.80, -0.04 - foot_y, 5.06))
    wxm = sign_x * (HALF_L - 3.51)
    for zc in (-2.16, 3.38):
        b.box((wxm, 0.5 * (foot_y + 0.02 + 0.00), zc), (6.98, 0.00 - (foot_y + 0.02), 0.44), m["stone"], solid=True)


def add_track_deck_and_walk(b, m):
    """Single track on visible & solid 3.80 m planked timber deck + full 1.20 m clear +Z service walk & handrail."""
    # Visible longitudinal timber deck boards between and beside the rails (y = -0.04 .. 0.00 m),
    # matching the solid walking/driving deck over cross-ties (zero open holes where a person/car floats!)
    plank_zones = (
        (0.00, 0.82),    # centre boards between inner guard rails (-0.41 .. +0.41)
        (-0.59, 0.20),   # -Z between guard rail and running rail (-0.69 .. -0.49)
        (0.59, 0.20),    # +Z between guard rail and running rail (+0.49 .. +0.69)
        (-1.22, 0.82),   # -Z beside running rail out to wheel-guard kerb (-1.63 .. -0.81)
        (1.22, 0.82),    # +Z beside running rail out to wheel-guard kerb (+0.81 .. +1.63)
    )
    for zc, zw in plank_zones:
        b.box((0.0, -0.02, zc), (2.0 * HALF_L, 0.04, zw), m["timber"])
    b.hit((0.0, -0.03, 0.0), (2.0 * HALF_L, 0.06, DECK_W))

    # Running rails (0.07 x 0.15 m), inner steel guard rails, outer timber wheel-guard kerbs, and river track stringers
    for sz in (-1.0, 1.0):
        b.box((0.0, 0.5 * RAIL_H, sz * RAIL_Z), (2.0 * HALF_L, RAIL_H, RAIL_W), m["steel_rib"])
        b.box((0.0, 0.055, sz * 0.45), (2.0 * HALF_L - 1.0, 0.11, 0.05), m["steel"])
        b.box((0.0, 0.07, sz * 1.77), (2.0 * HALF_L, 0.18, 0.24), m["timber"], solid=True)
        # River-span longitudinal stringers (-0.58 .. -0.22 m) seated on -0.58 m floorbeams and carrying -0.22 m ties
        b.box((0.0, -0.40, sz * 0.80), (2.0 * RIVER_HALF - 0.20, 0.36, 0.24), m["timber"])

    # Longitudinal +Z walk stringer (-0.58 .. -0.09 m) seated on -0.58 m floorbeams/brackets and carrying -0.09 m walk
    b.box((0.0, -0.335, 2.52), (2.0 * (HALF_L - 4.40), 0.49, 0.28), m["timber"])

    # Timber cross-ties (y = -0.22 .. -0.04 m: touch -0.04 m deck boards & -0.22 m stringers/approach girders directly!)
    n_ties = 38
    pitch = (2.0 * HALF_L - 1.20) / n_ties
    for i in range(n_ties):
        tx = -HALF_L + 0.60 + (i + 0.5) * pitch
        b.box((tx, -0.13, 0.0), (0.44, 0.18, DECK_W), m["timber"])

    # Full-length 1.20 m clear service walk on +Z (+1.92 .. +3.12 m) & outboard 1.07 m handrail (nothing on -Z)
    b.box((0.0, -0.045, 2.52), (2.0 * HALF_L, 0.09, WALK_W), m["timber"], solid=True)
    b.box((0.0, HANDRAIL_H - 0.03, 3.16), (2.0 * HALF_L, 0.06, 0.07), m["steel_rib"])
    b.box((0.0, 0.54, 3.16), (2.0 * HALF_L, 0.05, 0.06), m["steel_rib"])
    b.hit((0.0, 0.5 * HANDRAIL_H, 3.21), (2.0 * HALF_L, HANDRAIL_H, 0.18))
    # 21 handrail posts every 15.0 m ending cleanly at +1.01 m under the +1.01..+1.07 m top rail
    post_h = HANDRAIL_H - 0.06
    for k in range(21):
        px = -HALF_L + 0.25 + k * (2.0 * HALF_L - 0.50) / 20.0
        b.box((px, 0.5 * post_h, 3.16), (0.08, post_h, 0.08), m["steel"])


def add_deck_trusses(b, m):
    """Three 50 m solid steel deck trusses (-75..-25, -25..+25, +25..+75), 10 m panels, 8.0 m deep under track."""
    chord_h = 0.48
    # Continuous top and bottom chords across the 150 m river crossing (all solid)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        b.box((0.0, TRUSS_TOP_Y, tz), (2.0 * RIVER_HALF, chord_h, chord_h), m["steel"], solid=True)
        b.box((0.0, TRUSS_BOT_Y, tz), (2.0 * RIVER_HALF, chord_h, chord_h), m["steel"], solid=True)

    xs = [-RIVER_HALF + 10.0 * i for i in range(16)]   # -75, -65, ..., +75 (15 panels of 10 m)
    vert_bot = TRUSS_BOT_Y + 0.5 * chord_h
    vert_top = TRUSS_TOP_Y - 0.5 * chord_h
    sway_inner = 2.0 * (TRUSS_Z - 0.5 * chord_h)
    for idx, px in enumerate(xs):
        for sz in (-1.0, 1.0):
            tz = sz * TRUSS_Z
            b.box((px, 0.5 * (vert_bot + vert_top), tz), (0.42, vert_top - vert_bot, 0.44), m["steel"], solid=True)
        # Upper floorbeam (-0.98 .. -0.58 m) cantilevered out to +3.16 m on +Z to carry the track & walk stringers
        b.box((px, -0.78, 0.72), (0.36, 0.40, 4.88), m["steel_rib"])
        # Symmetric lower sway strut every 20 m and at the pier stations
        if abs(px) in (5.0, 25.0, 45.0, 65.0, 75.0):
            over_channel = abs(px) in (5.0, 25.0)
            b.box((px, TRUSS_BOT_Y, 0.0), (0.34, 0.34, sway_inner), m["steel_rib"], solid=over_channel)
        # Panel diagonals (alternating Warren V-truss, solid, staggered Z width so node faces never fight)
        if idx < 15:
            nx = xs[idx + 1]
            going_up = (idx % 2 == 0)
            ya = TRUSS_BOT_Y + 0.15 if going_up else TRUSS_TOP_Y - 0.15
            yb = TRUSS_TOP_Y - 0.15 if going_up else TRUSS_BOT_Y + 0.15
            diag_w = 0.36 if (idx % 2 == 0) else 0.32
            for sz in (-1.0, 1.0):
                b.beam((px, ya, sz * TRUSS_Z), (nx, yb, sz * TRUSS_Z), diag_w, 0.32, m["steel_rib"], solid=True)
            if idx % 3 == 0:
                s = 1.0 if idx % 2 == 0 else -1.0
                b.beam((px + 0.25, TRUSS_BOT_Y, -s * (TRUSS_Z - 0.24)), (nx - 0.25, TRUSS_BOT_Y, s * (TRUSS_Z - 0.24)), 0.18, 0.14, m["steel_rib"])

    # Two boat navigation lamp faces under the middle truss at x = 0 with brackets embedded 10 cm into -8.76 m bottom chords
    for sz, face_key in ((-1.0, "back"), (1.0, "front")):
        lz = sz * (TRUSS_Z + 0.08)
        b.box((0.0, -8.74, lz), (0.32, 0.16, 0.20), m["steel"])
        b.box((0.0, -8.91, lz), (0.46, 0.26, 0.24), m["steel"], faces={face_key: m["lamp"]})


def add_approach_viaducts(b, m):
    """Five 15 m solid deck plate girder spans on four braced steel bents paired into two solid towers per bank."""
    bot_y = -2.10
    top_y = -0.22   # touches -0.22 m cross-tie undersides directly!
    fl_h = 0.10
    web_bot = bot_y + fl_h
    web_top = top_y - fl_h
    batter = 0.11   # outward Z batter per metre of drop

    for sign_x in (-1.0, 1.0):
        x0, x1 = sorted((sign_x * (RIVER_HALF + 0.22), sign_x * (HALF_L - 4.40)))
        xm, span = 0.5 * (x0 + x1), x1 - x0
        # Pair of continuous steel deck plate girders (webs strictly between flanges, solid)
        for sz in (-1.0, 1.0):
            gz = sz * 1.08
            b.box((xm, 0.5 * (web_bot + web_top), gz), (span - 0.04, web_top - web_bot, 0.20), m["steel"])
            b.box((xm, top_y - 0.5 * fl_h, gz), (span, fl_h, 0.46), m["steel_rib"])
            b.box((xm, bot_y + 0.5 * fl_h, gz), (span, fl_h, 0.48), m["steel_rib"])
            b.hit((xm, 0.5 * (bot_y + top_y), gz), (span, top_y - bot_y, 0.48))
        # Transverse floor/walk support brackets every 15 m (-0.98 .. -0.58 m carrying +Z walk stringer)
        for ax in (82.5, 90.0, 105.0, 120.0, 135.0, 142.5):
            bx = sign_x * ax
            b.box((bx, -0.78, 1.11), (0.28, 0.40, 4.10), m["steel_rib"])

        # Four braced steel bents at 90, 105, 120 and 135 m out
        z_top = 1.16
        feet = {}
        for ax in BENT_XS:
            bx = sign_x * ax
            fy = bent_foot_y(ax)
            feet[ax] = fy
            h = bot_y - fy
            z_bot = z_top + batter * h
            # Cap beam (-2.46 .. -2.10 m) under deck girders (solid)
            b.box((bx, bot_y - 0.18, 0.0), (0.52, 0.36, 2.0 * z_top + 0.70), m["steel"], solid=True)
            # Two battered legs — EACH LEG ONE SOLID BOX ("each bent's legs as one box a leg")
            for sz in (-1.0, 1.0):
                b.beam((bx, bot_y - 0.36, sz * z_top), (bx, fy, sz * z_bot), 0.44, 0.44, m["steel"], solid=True)
            # Transverse X-bracing across the bent (staggered X width 0.20 vs 0.17 so crossing faces never fight)
            ym = 0.5 * (bot_y - 0.40 + fy + 1.20)
            zm_top = z_top + 0.05
            zm_bot = z_top + batter * (bot_y - (fy + 1.20))
            b.beam((bx, bot_y - 0.42, -zm_top), (bx, fy + 1.20, zm_bot), 0.20, 0.18, m["steel_rib"])
            b.beam((bx, bot_y - 0.42, zm_top), (bx, fy + 1.20, -zm_bot), 0.17, 0.18, m["steel_rib"])
            if h > 13.0:
                zh = z_top + batter * (bot_y - ym) - 0.20
                b.box((bx, ym, 0.0), (0.24, 0.24, 2.0 * zh), m["steel_rib"])

        # Longitudinal tower bracing in pairs: (90, 105) and (120, 135) — all solid!
        for a0, a1 in ((90.0, 105.0), (120.0, 135.0)):
            xa, xb = sign_x * a0, sign_x * a1
            ya_low = feet[a0] + 1.50
            yb_low = feet[a1] + 1.50
            za_low = z_top + batter * (bot_y - ya_low)
            zb_low = z_top + batter * (bot_y - yb_low)
            for sz in (-1.0, 1.0):
                b.beam((xa, ya_low, sz * za_low), (xb, yb_low, sz * zb_low), 0.22, 0.22, m["steel_rib"], solid=True)
                b.beam((xa, bot_y - 0.44, sz * z_top), (xb, yb_low, sz * zb_low), 0.20, 0.18, m["steel_rib"], solid=True)
                b.beam((xb, bot_y - 0.44, sz * z_top), (xa, ya_low, sz * za_low), 0.17, 0.18, m["steel_rib"], solid=True)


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
        "three 50 m solid steel deck trusses (10 m panels, 8.0 m deep) on four tall stone piers (+/-25 "
        "and +/-75 m, feet -33.7 m, flush cutwaters), flanked on each bank by five 15 m solid deck plate "
        "girder spans on four braced steel bents (90, 105, 120, 135 m, feet 1.5 m below bank line) "
        "paired into solid towers, +/-150 m stepped stone abutments, 3.80 m planked timber deck over "
        "cross-ties, full 1.20 m clear +Z service walk with outboard 1.07 m handrail, and two midspan "
        "river lamps."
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

    # Deck + walk strip (1 box = 12 tris) & continuous under-deck girder/top-chord spine (1 box = 12 tris)
    bf.box((0.0, -0.06, 0.61), (2.0 * (HALF_L - 4.40), 0.16, DECK_W + WALK_W), m["timber"])
    bf.box((0.0, -1.16, 0.0), (2.0 * (HALF_L - 4.40), 1.88, 2.50), m["steel"])

    # River 150 m deck-truss silhouette: 2 bottom chords, 8 symmetric diagonals, 4 pier cross-frames (14 boxes = 168 tris)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        bf.box((0.0, TRUSS_BOT_Y, tz), (150.0, 0.52, 0.52), m["steel"])
        bf.beam((-75.0, TRUSS_BOT_Y, tz), (-25.0, TRUSS_TOP_Y, tz), 0.44, 0.40, m["steel_rib"])
        bf.beam((-25.0, TRUSS_TOP_Y, tz), (0.0, TRUSS_BOT_Y, tz), 0.44, 0.40, m["steel_rib"])
        bf.beam((0.0, TRUSS_BOT_Y, tz), (25.0, TRUSS_TOP_Y, tz), 0.44, 0.40, m["steel_rib"])
        bf.beam((25.0, TRUSS_TOP_Y, tz), (75.0, TRUSS_BOT_Y, tz), 0.44, 0.40, m["steel_rib"])
    for px in (-75.0, -25.0, 25.0, 75.0):
        bf.box((px, -4.52, 0.0), (0.50, 8.00, 2.0 * TRUSS_Z + 0.50), m["steel"])

    # 4 stone river piers (48 tris) + 8 individual slender bank trestle bents (96 tris) + 2 abutments (24 tris) -> total = 360 tris!
    for px in (-75.0, -25.0, 25.0, 75.0):
        bf.box((px, 0.5 * (PIER_FOOT + -8.76), 0.0), (3.60, -8.76 - PIER_FOOT, 4.90), m["stone"])
    for sx in (-1.0, 1.0):
        for ax in BENT_XS:
            fy = bent_foot_y(ax)
            bf.box((sx * ax, 0.5 * (fy + -2.10), 0.0), (0.65, -2.10 - fy, 3.40), m["steel"])
        bf.box((sx * (HALF_L - 2.40), -3.10, 0.61), (4.80, 6.20, 5.06), m["stone"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_rail_300: same origin, symmetric deck trusses, stone piers and eight bank trestle bents, no solid, no lamps.",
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
        # Nothing above rail/kerb head (+0.16 m) anywhere on the track side (-Z): "all its steel under the track"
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
