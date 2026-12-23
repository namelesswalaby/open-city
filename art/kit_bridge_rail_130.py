"""Oxgate's bridge kit (model 1, built second): 130 m single-track passenger railway through-truss bridge.

For the passenger railway to Port Accord over Oxgate's smaller river arm (crossing 9 in
docs/cards/data/oxgate_ring.json: 52 m of water, 130 m bank to bank, land 14.7 m up).
Kept its first bridge's stone piers and set a heavier riveted steel through truss on them:
flat-topped, tall, narrow, heavy and dark.

Game axes: length along X (-65.0 .. +65.0 m), +Y up, +Z across. Zero (0, 0, 0) is on top
of the timber ties at the middle of the main 60 m span.
  * Spans: 35, 60 and 35 m. Main span (-30 .. +30 m) is one riveted steel Pratt through
    truss with level top and bottom chords, eight panels of 7.5 m. Each approach is two
    17.5 m steel deck plate girder spans.
  * Four stone piers at x = +/-30.0 and +/-47.5 m (all clear of the 52 m water and 40 m
    boat channel); inner pier feet at -20.20 m with double-ended cutwaters, outer bank pier
    feet following the bank 1.5 m below the line from (26, -14.7) to (65, 0). Plain stone
    abutments and wing walls at x = +/-65.0 m.
  * Carries: single standard-gauge track (from art/oxgate_main_rails.py; 1.435 m gauge,
    rails 0.07 x 0.15 m from core/lines.gd) on a 3.80 m open timber deck, plus a 1.20 m
    service walk with a 1.07 m handrail along +Z on the approach spans.
  * Inside clear width 4.80 m (from art/mill_covered_bridge.py) and overhead steel >= 7.0 m
    above the ties (CLEAR_TRAIN, tools/plan_oxgate_wend.py). Two river lamp faces under x = 0,
    and one blank 0.9 x 0.6 m sign_panel builder's plate on each portal.

Run with:  python3 art/build.py kit_bridge_rail_130
Writes mods/base/models/kit_bridge_rail_130.glb and kit_bridge_rail_130_far.glb.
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

NAME = "kit_bridge_rail_130"
HALF_L = 65.00          # 130.0 m total (-65 .. +65)
TRUSS_HALF = 30.00      # 60.0 m through truss (-30 .. +30), 8 panels of 7.5 m
PANEL = 7.50
OUTER_PIER_X = 47.50    # approach split piers at +/-47.5 m (two 17.5 m deck girder spans each side)
DECK_W = 3.80           # open timber deck width (-1.90 .. +1.90, from oxgate_main_rails.py)
WALK_W = 1.20           # approach service walk on +Z (+1.90 .. +3.10)
HANDRAIL_H = 1.07       # 1.07 m service handrail
GAUGE = 1.435           # standard gauge (core/lines.gd)
RAIL_W = 0.07           # 7 cm wide rail
RAIL_H = 0.15           # 15 cm high rail (y = 0.00 .. +0.15 above tie top)
RAIL_Z = 0.5 * GAUGE + 0.5 * RAIL_W   # 0.7525 m (matches oxgate_main_rails.py)
CLEAR_W = 4.80          # clear width inside truss (from mill_covered_bridge.py)
CLEAR_TRAIN = 7.00      # clear height over ties (from tools/plan_oxgate_wend.py)
CHORD_W = 0.62
TRUSS_Z = 0.5 * CLEAR_W + 0.5 * CHORD_W + 0.02   # 2.73 m -> inner face at 2.42 m (4.84 m >= 4.80 m clear)
BOT_CHORD_Y = -0.36
TOP_CHORD_Y = 8.80      # tall flat-topped heavy railway silhouette
PIER_INNER_FOOT = -20.20

COLOURS = {
    "steel": "#2b3136",         # heavy dark graphite-charcoal bridge steel
    "steel_rib": "#3a4248",     # secondary lacing, gussets & rail steel
    "timber": "#584432",        # creosoted bridge ties & service walk planks
    "stone": "#9c9483",         # weathered 19th-century coursed limestone piers
    "stone_wet": "#5f5b4d",     # lower river-stained stone masonry
    "lamp": "#f3e4b2",          # boat navigation lamps under midspan
    "sign_panel": "#ded8c8",    # blank portal builder's plates (0.9 x 0.6 m)
}


def make_mats(include_lamp_and_sign=True):
    m = {}
    for role, col in COLOURS.items():
        if not include_lamp_and_sign and role in ("lamp", "sign_panel"):
            continue
        rough = 0.28 if role == "lamp" else (0.44 if "steel" in role else 0.90)
        m[role] = oc.mat(role, col, rough=rough)
    return m


def bank_foot_y(ax):
    """1.5 m under straight bank line from water's edge (26 m, -14.7 m) to bank top (65 m, 0 m)."""
    if ax <= 26.0:
        return PIER_INNER_FOOT
    t = min(max((ax - 26.0) / (65.0 - 26.0), 0.0), 1.0)
    bank_y = -14.70 * (1.0 - t)
    return bank_y - 1.50


def add_stone_pier(b, m, x_mid, foot_y, top_y, has_cutwaters):
    """Coursed stone pier kept from the older railway bridge; symmetric cutwaters on inner pair."""
    z_half = TRUSS_Z + 0.65 if has_cutwaters else 2.45
    wet_top = foot_y + 5.80
    if has_cutwaters:
        b.box((x_mid, 0.5 * (foot_y + wet_top), 0.0), (3.50, wet_top - foot_y, 2.0 * z_half), m["stone_wet"], solid=True)
        b.box((x_mid, 0.5 * (wet_top + top_y - 0.55), 0.0), (3.20, (top_y - 0.55) - wet_top, 2.0 * (z_half - 0.12)), m["stone"], solid=True)
        nose = z_half + 1.65
        for sz in (-1.0, 1.0):
            zb = sz * (z_half - 0.14)
            zp = sz * nose
            pts = [(x_mid - 1.60, zb), (x_mid, zp), (x_mid + 1.60, zb)]
            if sz > 0:
                pts = pts[::-1]
            b.slab(pts, foot_y, wet_top, m["stone_wet"], solid=True)
            b.slab(pts, wet_top, -9.50, m["stone"], solid=True)
    else:
        b.box((x_mid, 0.5 * (foot_y + top_y - 0.55), 0.0), (2.90, (top_y - 0.55) - foot_y, 2.0 * z_half), m["stone"], solid=True)
    # Dressed stone bridge-seat cap
    b.box((x_mid, top_y - 0.275, 0.0), (3.50 if has_cutwaters else 3.15, 0.55, 2.0 * (z_half + 0.14)), m["stone"], solid=True)


def add_abutment(b, m, sign_x):
    """Plain stone abutment and wing walls at x = +/-65 m, clean when sunk into a bank."""
    foot_y = -6.80
    xm = sign_x * (HALF_L - 2.40)
    b.box((xm, 0.5 * (foot_y + -0.20), 0.0), (4.80, -0.20 - foot_y, 6.80), m["stone"], solid=True)
    # Backwall behind ties (-0.20 .. +0.12 m, outside the rail clearance at very end)
    for sz, zw, zc in ((-1.0, 0.48, -2.16), (1.0, 0.48, 3.34)):
        wxm = sign_x * (HALF_L - 3.60)
        b.box((wxm, 0.5 * (foot_y + 0.85), zc), (7.20, 0.85 - foot_y, zw), m["stone"], solid=True)


def add_track_and_deck(b, m):
    """Single 1.435 m track on 3.80 m open timber deck + 1.20 m +Z service walk on approaches."""
    # Solid side-to-side deck box so a car driven across never drops between ties
    b.hit((0.0, -0.11, 0.0), (2.0 * HALF_L, 0.24, DECK_W))

    # Two continuous steel running rails (0.07 m wide x 0.15 m high above y = 0.00 ties)
    for sz in (-1.0, 1.0):
        b.box((0.0, 0.5 * RAIL_H, sz * RAIL_Z), (2.0 * HALF_L, RAIL_H, RAIL_W), m["steel_rib"])
        # Inner steel guard rails across the bridge (0.05 x 0.11 m)
        b.box((0.0, 0.055, sz * 0.46), (2.0 * HALF_L - 1.0, 0.11, 0.05), m["steel"])
        # Outer timber wheel-guard kerbs on the open timber deck (z = +/-1.74 m)
        b.box((0.0, 0.07, sz * 1.74), (2.0 * HALF_L, 0.14, 0.18), m["timber"])

    # Open timber cross-ties (74 heavy sleepers at ~1.74 m centres -> 888 tris, crisp open gaps)
    n_ties = 74
    pitch = (2.0 * HALF_L - 0.80) / n_ties
    for i in range(n_ties):
        tx = -HALF_L + 0.40 + (i + 0.5) * pitch
        b.box((tx, -0.10, 0.0), (0.30, 0.20, DECK_W), m["timber"])

    # Service walk (1.20 m wide, z = +1.90 .. +3.10 m) & 1.07 m handrail on both 35 m approaches
    for x0, x1 in ((-HALF_L, -TRUSS_HALF - 0.45), (TRUSS_HALF + 0.45, HALF_L)):
        xm = 0.5 * (x0 + x1)
        span = x1 - x0
        b.box((xm, -0.045, 2.51), (span, 0.09, 1.14), m["timber"])
        b.hit((xm, -0.06, 2.50), (span, 0.16, WALK_W))
        # 1.07 m handrail along outer edge z = +3.04 m (solid)
        b.box((xm, HANDRAIL_H - 0.03, 3.04), (span, 0.06, 0.07), m["steel_rib"])
        b.box((xm, 0.54, 3.04), (span, 0.05, 0.06), m["steel_rib"])
        b.hit((xm, 0.5 * HANDRAIL_H, 3.04), (span, HANDRAIL_H, 0.12))
        n_posts = 7
        for k in range(n_posts):
            px = x0 + 0.20 + k * (span - 0.40) / (n_posts - 1)
            b.box((px, 0.5 * HANDRAIL_H, 3.04), (0.07, HANDRAIL_H, 0.07), m["steel"])
            # Steel outrigger bracket supporting walk from +Z deck girder
            b.beam((px, -0.95, 1.12), (px, -0.10, 3.06), 0.12, 0.16, m["steel"])


def add_approaches(b, m):
    """Two 17.5 m steel deck plate girder spans on each 35 m approach (continuous over +/-47.5 m pier)."""
    for x0, x1 in ((-HALF_L + 0.40, -TRUSS_HALF - 0.12), (TRUSS_HALF + 0.12, HALF_L - 0.40)):
        xm = 0.5 * (x0 + x1)
        span = x1 - x0
        for sz in (-1.0, 1.0):
            gz = sz * 1.06
            # Web (-2.05 .. -0.22 m) + top/bottom riveted flanges
            b.box((xm, 0.5 * (-2.05 + -0.22), gz), (span, -0.22 - -2.05, 0.18), m["steel"])
            b.box((xm, -0.27, gz), (span, 0.10, 0.44), m["steel_rib"])
            b.box((xm, -2.00, gz), (span, 0.10, 0.46), m["steel_rib"])
            # Vertical web stiffeners (6 across the two 17.5 m spans)
            n_stiff = 6
            for k in range(n_stiff):
                sx = x0 + (k + 0.5) * span / n_stiff
                b.box((sx, 0.5 * (-1.95 + -0.32), gz), (0.13, -0.32 - -1.95, 0.40), m["steel_rib"])
        # Transverse cross-frames over pier & midspans
        for cx in (x0 + 0.25 * span, xm, x0 + 0.75 * span):
            b.box((cx, -1.14, 0.0), (0.16, 1.40, 1.94), m["steel_rib"])


def add_through_truss(b, m):
    """60 m 8-panel riveted steel Pratt through truss: flat-topped, tall, narrow, heavy and dark."""
    xs = [-TRUSS_HALF + i * PANEL for i in range(9)]   # -30, -22.5, -15, -7.5, 0, 7.5, 15, 22.5, 30

    # 1. Floor system under ties: 2 track stringers + 9 transverse floorbeams + bottom lateral X-bracing
    for sz in (-1.0, 1.0):
        b.box((0.0, -0.58, sz * 0.84), (2.0 * TRUSS_HALF, 0.76, 0.22), m["steel"])
    for idx, px in enumerate(xs):
        b.box((px, -1.12, 0.0), (0.48, 1.08, 2.0 * TRUSS_Z + 0.50), m["steel"])
        if idx < 8:
            nx = xs[idx + 1]
            s = 1.0 if idx % 2 == 0 else -1.0
            b.beam((px, -1.48, -s * (TRUSS_Z - 0.25)), (nx, -1.48, s * (TRUSS_Z - 0.25)), 0.16, 0.12, m["steel_rib"])

    # 2. Twin side trusses (z = +/-2.73 m, clear width inside = 4.84 m >= 4.80 m)
    top_x0, top_x1 = xs[1], xs[7]   # -22.5 .. +22.5 m level top chord
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        # Level bottom chord (-30 .. +30 m) + lower 1.2 m solid barrier
        b.box((0.0, BOT_CHORD_Y, tz), (2.0 * TRUSS_HALF + 0.70, 0.54, CHORD_W), m["steel"])
        b.hit((0.0, 0.32, tz), (2.0 * TRUSS_HALF + 0.70, 1.86, CHORD_W))

        # Level top chord (-22.5 .. +22.5 m, solid so someone can climb up or land on it)
        b.box((0.0, TOP_CHORD_Y, tz), (top_x1 - top_x0 + 0.72, 0.60, CHORD_W), m["steel"], solid=True)

        # Inclined heavy end posts (panel 0->1 and 8->7, solid ramps up to the top chords)
        b.beam((xs[0], BOT_CHORD_Y, tz), (xs[1], TOP_CHORD_Y, tz), CHORD_W, 0.58, m["steel"], solid=True)
        b.beam((xs[8], BOT_CHORD_Y, tz), (xs[7], TOP_CHORD_Y, tz), CHORD_W, 0.58, m["steel"], solid=True)

        # Seven interior verticals (x = -22.5 .. +22.5 m)
        for px in xs[1:8]:
            b.box((px, 0.5 * (BOT_CHORD_Y + TOP_CHORD_Y), tz), (0.46, TOP_CHORD_Y - BOT_CHORD_Y, 0.54), m["steel"])

        # Pratt tension diagonals in panels 1..6 (sloping down toward midspan x = 0) + counter-diagonals in centre 2 panels
        for p_i in range(1, 7):
            xa, xb = xs[p_i], xs[p_i + 1]
            if xa + xb < 0:
                b.beam((xa, TOP_CHORD_Y - 0.20, tz), (xb, BOT_CHORD_Y + 0.20, tz), 0.36, 0.30, m["steel_rib"])
            else:
                b.beam((xb, TOP_CHORD_Y - 0.20, tz), (xa, BOT_CHORD_Y + 0.20, tz), 0.36, 0.30, m["steel_rib"])
        # Counter-diagonals in central two panels (-7.5..0 and 0..+7.5)
        b.beam((xs[3], BOT_CHORD_Y + 0.20, tz), (xs[4], TOP_CHORD_Y - 0.20, tz), 0.22, 0.20, m["steel_rib"])
        b.beam((xs[5], BOT_CHORD_Y + 0.20, tz), (xs[4], TOP_CHORD_Y - 0.20, tz), 0.22, 0.20, m["steel_rib"])

    # 3. Overhead lateral struts, top X-bracing, portals & blank 0.9 x 0.6 m sign_panel builder's plates
    #    Every overhead piece across |z| < 2.40 m is strictly at y >= 7.08 m (> 7.00 m CLEAR_TRAIN)!
    for idx in range(1, 8):
        px = xs[idx]
        is_portal = idx in (1, 7)
        if is_portal:
            # Deep riveted portal header girder (y = 7.28 .. 9.06 m) framing the 0.90 x 0.60 m builder's plate
            # Bottom rail (7.28 .. 7.62), top rail (8.22 .. 9.06), flanking webs, and central 0.90 x 0.60 m plate block
            z_span = 2.0 * (TRUSS_Z - 0.5 * CHORD_W)   # 4.84 m clear between chords
            b.box((px, 7.45, 0.0), (0.48, 0.34, z_span), m["steel"])
            b.box((px, 8.64, 0.0), (0.48, 0.84, z_span), m["steel"])
            side_w = 0.5 * (z_span - 0.90)
            for sz in (-1.0, 1.0):
                b.box((px, 7.92, sz * (0.45 + 0.5 * side_w)), (0.44, 0.60, side_w), m["steel_rib"])
            # Central 0.90 x 0.60 m builder's plate block: outer face ("right" = -X at west, "left" = +X at east)
            outer_face = "right" if px < 0 else "left"
            b.box((px, 7.92, 0.0), (0.48, 0.60, 0.90), m["steel"], faces={outer_face: m["sign_panel"]})
            # Portal knee braces tucked into upper corners (lowest vertex >= 7.10 m > 7.00 m!)
            for sz in (-1.0, 1.0):
                b.beam((px, 7.22, sz * (TRUSS_Z - 0.34)), (px, 7.52, sz * 1.68), 0.20, 0.20, m["steel_rib"])
        else:
            # Interior overhead sway strut (y = 8.48 .. 8.98 m) + lower sway tie at y = 7.48 m + knee braces (>= 7.12 m)
            z_span = 2.0 * (TRUSS_Z - 0.5 * CHORD_W)
            b.box((px, 8.80, 0.0), (0.34, 0.42, z_span), m["steel"])
            b.box((px, 7.48, 0.0), (0.26, 0.26, z_span), m["steel_rib"])
            for sz in (-1.0, 1.0):
                b.beam((px, 7.22, sz * (TRUSS_Z - 0.34)), (px, 7.48, sz * 1.80), 0.16, 0.16, m["steel_rib"])

    # Top lateral X-bracing across the 6 top panels (y = 8.82 m)
    for p_i in range(1, 7):
        xa, xb = xs[p_i], xs[p_i + 1]
        b.beam((xa, 8.84, -(TRUSS_Z - 0.32)), (xb, 8.84, (TRUSS_Z - 0.32)), 0.18, 0.14, m["steel_rib"])
        b.beam((xa, 8.76, (TRUSS_Z - 0.32)), (xb, 8.76, -(TRUSS_Z - 0.32)), 0.18, 0.14, m["steel_rib"])

    # 4. Two boat navigation lamp faces under x = 0, one facing -Z ("back") and one facing +Z ("front")
    for sz, face_key in ((-1.0, "back"), (1.0, "front")):
        b.box((0.0, -1.80, sz * (TRUSS_Z + 0.10)), (0.44, 0.28, 0.24), m["steel"], faces={face_key: m["lamp"]})


def build_near():
    oc.reset()
    m = make_mats(include_lamp_and_sign=True)
    b = Build(NAME)
    b.first = m["steel"]

    add_track_and_deck(b, m)
    add_approaches(b, m)
    add_through_truss(b, m)

    # Four stone piers: +/-30 m (inner, feet -20.20 m, cutwaters) & +/-47.5 m (bank line - 1.5 m)
    for px in (-TRUSS_HALF, TRUSS_HALF):
        add_stone_pier(b, m, px, PIER_INNER_FOOT, -1.66, has_cutwaters=True)
    outer_foot = bank_foot_y(OUTER_PIER_X)   # ~ -8.23 m
    for px in (-OUTER_PIER_X, OUTER_PIER_X):
        add_stone_pier(b, m, px, outer_foot, -2.06, has_cutwaters=False)
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    notes = (
        "130 m single-track passenger railway bridge (35, 60 and 35 m) over Oxgate's smaller river arm: "
        "8-panel 60 m riveted steel flat-topped Pratt through truss (4.80 m clear inside, >= 7.0 m "
        "overhead) and four 17.5 m deck plate girder approach spans on four older stone piers "
        "(+/-30 m to -20.2 m with cutwaters, +/-47.5 m following bank) and +/-65 m stone abutments. "
        "3.80 m open timber deck, 1.20 m approach service walk with 1.07 m handrail, two midspan "
        "river lamps, and one blank 0.9 x 0.6 m builder's plate on each portal."
    )
    rec = oc.export(NAME, [b.seen, b.solid], notes=notes)
    check_near_invariants(b, rec)
    pictures(NAME, b.solid)
    return rec


def build_far():
    oc.reset()
    m = make_mats(include_lamp_and_sign=False)
    bf = Build(NAME + "_far", solid_name=None)
    bf.first = m["steel"]

    # Continuous timber deck strip (1 box = 12 tris) + approach girder pair (4 boxes = 48 tris)
    bf.box((0.0, -0.10, 0.0), (2.0 * HALF_L, 0.24, DECK_W), m["timber"])
    for x0, x1 in ((-HALF_L, -TRUSS_HALF), (TRUSS_HALF, HALF_L)):
        xm, sp = 0.5 * (x0 + x1), x1 - x0
        for sz in (-1.0, 1.0):
            bf.box((xm, -1.14, sz * 1.06), (sp, 1.84, 0.30), m["steel"])

    # Simplified through truss silhouette: 2 bottom chords, 2 top chords, 4 end posts, 6 verticals, 2 portals (16 boxes = 192 tris)
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        bf.box((0.0, BOT_CHORD_Y, tz), (2.0 * TRUSS_HALF, 0.58, CHORD_W), m["steel"])
        bf.box((0.0, TOP_CHORD_Y, tz), (45.0, 0.62, CHORD_W), m["steel"])
        bf.beam((-30.0, BOT_CHORD_Y, tz), (-22.5, TOP_CHORD_Y, tz), CHORD_W, 0.58, m["steel"])
        bf.beam((30.0, BOT_CHORD_Y, tz), (22.5, TOP_CHORD_Y, tz), CHORD_W, 0.58, m["steel"])
        for px in (-15.0, 0.0, 15.0):
            bf.box((px, 0.5 * (BOT_CHORD_Y + TOP_CHORD_Y), tz), (0.48, TOP_CHORD_Y - BOT_CHORD_Y, 0.52), m["steel"])
    for px in (-22.5, 22.5):
        bf.box((px, 8.12, 0.0), (0.50, 1.88, 2.0 * TRUSS_Z), m["steel"])

    # 4 stone piers + 2 stone abutments (6 boxes = 72 tris) -> total = 12 + 48 + 192 + 72 = 324 tris (<= 360)
    for px in (-TRUSS_HALF, TRUSS_HALF):
        bf.box((px, 0.5 * (PIER_INNER_FOOT + -0.36), 0.0), (3.40, -0.36 - PIER_INNER_FOOT, 2.0 * (TRUSS_Z + 0.60)), m["stone"])
    outer_foot = bank_foot_y(OUTER_PIER_X)
    for px in (-OUTER_PIER_X, OUTER_PIER_X):
        bf.box((px, 0.5 * (outer_foot + -2.06), 0.0), (3.00, -2.06 - outer_foot, 4.90), m["stone"])
    for sx in (-1.0, 1.0):
        bf.box((sx * (HALF_L - 2.40), -3.50, 0.0), (4.80, 6.60, 6.80), m["stone"])

    rec = oc.export(
        NAME + "_far",
        [bf.seen],
        notes="Far LOD of kit_bridge_rail_130: same origin and heavy flat-topped through-truss silhouette, no solid, no lamps.",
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
        # Inside the 4.80 m train envelope above rail top (+0.16 m), overhead steel must stay >= 7.00 m!
        if abs(gx) <= TRUSS_HALF + 0.5 and abs(gz) < 0.5 * CLEAR_W - 1e-3 and gy > 0.20:
            assert gy >= CLEAR_TRAIN - 1e-3, "steel inside train envelope below 7.0 m: (%.3f, %.3f, %.3f)" % (gx, gy, gz)
        # Central 40 m boat channel: nothing lower than 7.2 m under the deck (gy >= -7.20 m)
        if abs(gx) <= 20.0 + 1e-3:
            assert gy >= -7.20 - 1e-3, "vertex in 40 m boat channel below -7.20: (%.3f, %.3f, %.3f)" % (gx, gy, gz)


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
        ("front", (18.0, 2.5, 162.0), (0.0, -4.5, 0.0)),
        ("back", (-63.8, 1.75, 0.35), (30.0, 2.60, 0.0)),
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
