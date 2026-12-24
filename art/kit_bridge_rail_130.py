"""Oxgate's bridge kit (model 1, mended): 130 m single-track passenger railway through-truss bridge.

For the passenger railway to Port Accord over Oxgate's smaller river arm (crossing 9 in
docs/cards/data/oxgate_ring.json: 52 m of water, 130 m bank to bank, land 14.7 m up).
Kept its first bridge's stone piers and set a heavier riveted steel through truss on them:
flat-topped, tall, narrow, heavy and dark.

Mended per PACK.md (2026-12-23 evening #3) and staging/codex_sherry/56ce27156.md:
  1. Invisible wall removed: replaced the undrawn +1.25 m collision wall with a drawn and solid
     2-bar steel guard rail inside each truss (top at y = +1.20 m, mid bar at y = +0.60 m, one
     box per panel between posts, outside the 4.80 m train envelope), plus solid verticals and
     diagonals so solid matches visible steel.
  2. Walkable visible timber deck: added longitudinal timber deck boards (y = -0.04 .. 0.00 m)
     between and beside the rails over cross-ties (y = -0.22 .. -0.04 m) so players and cars
     stand on visible solid timber rather than air.
  3. Flicker eliminated: shortened approach girder webs to y = -1.95 .. -0.32 m so they end at
     the inner faces of the top (-0.32 .. -0.22 m) and bottom (-2.05 .. -1.95 m) flanges.
  4. Gaps closed: extended interior overhead crosspieces and knee braces into the vertical posts,
     seated approach ties directly on the -0.22 m girder top flanges (and main-span stringers),
     seated outer approach girders onto steel bearing shoes on the +/-47.5 m pier caps, and
     widened the visible approach service walk to full 1.20 m clear inside an outboard handrail.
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
DECK_W = 3.80           # timber deck width (-1.90 .. +1.90, from oxgate_main_rails.py)
WALK_W = 1.20           # approach service walk on +Z (+1.92 .. +3.12, full 1.20 m clear)
HANDRAIL_H = 1.07       # 1.07 m service handrail
GAUGE = 1.435           # standard gauge (core/lines.gd)
RAIL_W = 0.07           # 7 cm wide rail
RAIL_H = 0.15           # 15 cm high rail (y = 0.00 .. +0.15 above deck boards)
RAIL_Z = 0.5 * GAUGE + 0.5 * RAIL_W   # 0.7525 m (matches oxgate_main_rails.py)
CLEAR_W = 4.80          # clear width inside truss (from mill_covered_bridge.py)
CLEAR_TRAIN = 7.00      # clear height over ties (from tools/plan_oxgate_wend.py)
CHORD_W = 0.62
TRUSS_Z = 0.5 * CLEAR_W + 0.5 * CHORD_W + 0.03   # 2.74 m -> chord inner face 2.43 m, guard rail >= 2.44 m (> 2.40 m)
BOT_CHORD_Y = -0.36
TOP_CHORD_Y = 8.80      # tall flat-topped heavy railway silhouette
PIER_INNER_FOOT = -20.20

COLOURS = {
    "steel": "#2b3136",         # heavy dark graphite-charcoal bridge steel
    "steel_rib": "#3a4248",     # secondary lacing, gussets, guard rails & rail steel
    "timber": "#584432",        # creosoted bridge ties, deck boards & service walk planks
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
    b.box((xm, 0.5 * (foot_y + -0.22), 0.0), (4.80, -0.22 - foot_y, 6.80), m["stone"], solid=True)
    for zw, zc in ((0.48, -2.18), (0.48, 3.48)):
        wxm = sign_x * (HALF_L - 3.60)
        b.box((wxm, 0.5 * (foot_y + 0.85), zc), (7.20, 0.85 - foot_y, zw), m["stone"], solid=True)


def add_track_and_deck(b, m):
    """Single 1.435 m track on visible & solid 3.80 m planked timber deck + 1.20 m +Z service walk."""
    # Visible longitudinal timber deck boards between and beside the rails (y = -0.04 .. 0.00 m),
    # separated from rail bases so zero faces share a plane, matching the solid walking/driving deck!
    plank_zones = (
        (0.00, 0.82),    # centre boards between inner guard rails (-0.41 .. +0.41)
        (-0.59, 0.20),   # -Z between guard rail and running rail (-0.69 .. -0.49)
        (0.59, 0.20),    # +Z between guard rail and running rail (+0.49 .. +0.69)
        (-1.22, 0.82),   # -Z beside running rail out to wheel-guard kerb (-1.63 .. -0.81)
        (1.22, 0.82),    # +Z beside running rail out to wheel-guard kerb (+0.81 .. +1.63)
    )
    for zc, zw in plank_zones:
        b.box((0.0, -0.02, zc), (2.0 * HALF_L, 0.04, zw), m["timber"])
    # Solid deck plate matching the y = -0.04 .. 0.00 m timber deck edge-to-edge
    b.hit((0.0, -0.03, 0.0), (2.0 * HALF_L, 0.06, DECK_W))

    # Two continuous steel running rails (0.07 x 0.15 m above y = 0.00) + inner guard rails + timber kerbs
    for sz in (-1.0, 1.0):
        b.box((0.0, 0.5 * RAIL_H, sz * RAIL_Z), (2.0 * HALF_L, RAIL_H, RAIL_W), m["steel_rib"], solid=True)
        b.box((0.0, 0.055, sz * 0.45), (2.0 * HALF_L - 1.0, 0.11, 0.05), m["steel"])
        b.box((0.0, 0.07, sz * 1.77), (2.0 * HALF_L, 0.18, 0.24), m["timber"], solid=True)

    # Cross-ties (y = -0.22 .. -0.04 m: touch -0.22 m girder top flanges & -0.04 m deck boards directly!)
    n_ties = 56
    pitch = (2.0 * HALF_L - 0.80) / n_ties
    for i in range(n_ties):
        tx = -HALF_L + 0.40 + (i + 0.5) * pitch
        b.box((tx, -0.13, 0.0), (0.30, 0.18, DECK_W), m["timber"])

    # Service walk (full 1.20 m clear: z = +1.92 .. +3.12 m) & outboard 1.07 m handrail on both 35 m approaches
    for x0, x1 in ((-HALF_L, -TRUSS_HALF - 0.45), (TRUSS_HALF + 0.45, HALF_L)):
        xm = 0.5 * (x0 + x1)
        span = x1 - x0
        b.box((xm, -0.045, 2.52), (span, 0.09, WALK_W), m["timber"], solid=True)
        # 1.07 m handrail set outboard at z = +3.16 m (solid box z = +3.12 .. +3.32 so clear walk is 1.20 m!)
        b.box((xm, HANDRAIL_H - 0.03, 3.16), (span, 0.06, 0.07), m["steel_rib"])
        b.box((xm, 0.54, 3.16), (span, 0.05, 0.06), m["steel_rib"])
        b.hit((xm, 0.5 * HANDRAIL_H, 3.22), (span, HANDRAIL_H, 0.20))
        n_posts = 7
        for k in range(n_posts):
            px = x0 + 0.20 + k * (span - 0.40) / (n_posts - 1)
            b.box((px, 0.5 * HANDRAIL_H - 0.04, 3.16), (0.07, HANDRAIL_H - 0.08, 0.07), m["steel"])
            # Steel outrigger bracket supporting walk from +Z deck girder
            b.beam((px, -0.95, 1.15), (px, -0.09, 3.14), 0.12, 0.16, m["steel"])


def add_approaches(b, m):
    """Two 17.5 m steel deck plate girder spans on each 35 m approach (zero flange/web flicker, zero pier gap)."""
    for x0, x1 in ((-HALF_L + 0.40, -TRUSS_HALF - 0.12), (TRUSS_HALF + 0.12, HALF_L - 0.40)):
        xm = 0.5 * (x0 + x1)
        span = x1 - x0
        for sz in (-1.0, 1.0):
            gz = sz * 1.06
            # Top flange (-0.32 .. -0.22 m), bottom flange (-2.05 .. -1.95 m), web strictly between (-1.95 .. -0.32 m)!
            b.box((xm, -0.27, gz), (span, 0.10, 0.44), m["steel_rib"])
            b.box((xm, -1.135, gz), (span - 0.04, 1.63, 0.18), m["steel"])
            b.box((xm, -2.00, gz), (span, 0.10, 0.46), m["steel_rib"])
            b.hit((xm, -1.135, gz), (span, 1.83, 0.44))
            # Vertical web stiffeners strictly inside (-1.95 .. -0.32 m) and narrower than flanges (0.38 < 0.44)
            n_stiff = 6
            for k in range(n_stiff):
                sx = x0 + (k + 0.5) * span / n_stiff
                b.box((sx, -1.135, gz), (0.13, 1.61, 0.38), m["steel_rib"])
        # Transverse cross-frames over pier & midspans (z = -0.96 .. +0.96, touching inner web faces +/-0.97)
        for cx in (x0 + 0.25 * span, xm, x0 + 0.75 * span):
            b.box((cx, -1.14, 0.0), (0.16, 1.40, 1.94), m["steel_rib"], solid=True)

    # Four steel bridge bearing shoes seating the -2.05 m girders directly onto the -2.13 m outer pier caps
    for px in (-OUTER_PIER_X, OUTER_PIER_X):
        for sz in (-1.0, 1.0):
            b.box((px, -2.09, sz * 1.06), (0.76, 0.08, 0.56), m["steel"], solid=True)


def add_through_truss(b, m):
    """60 m 8-panel riveted steel Pratt through truss with drawn & solid inner guard rails."""
    xs = [-TRUSS_HALF + i * PANEL for i in range(9)]   # -30, -22.5, -15, -7.5, 0, 7.5, 15, 22.5, 30

    # 1. Floor system under ties: 2 track stringers (top at -0.22 m touching ties!) + 9 floorbeams + X-bracing
    for sz in (-1.0, 1.0):
        b.box((0.0, -0.59, sz * 0.84), (2.0 * TRUSS_HALF, 0.74, 0.22), m["steel"], solid=True)
    for idx, px in enumerate(xs):
        b.box((px, -1.13, 0.0), (0.48, 1.06, 2.0 * TRUSS_Z + 0.48), m["steel"], solid=True)
        if idx < 8:
            nx = xs[idx + 1]
            s = 1.0 if idx % 2 == 0 else -1.0
            b.beam((px, -1.48, -s * (TRUSS_Z - 0.25)), (nx, -1.48, s * (TRUSS_Z - 0.25)), 0.16, 0.12, m["steel_rib"])

    # 2. Twin side trusses (z = +/-2.74 m) + drawn & solid 2-bar guard rail inside each truss
    top_x0, top_x1 = xs[1], xs[7]   # -22.5 .. +22.5 m level top chord
    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        # Level bottom chord (-30 .. +30 m): solid follows visible steel (NO invisible wall!)
        b.box((0.0, BOT_CHORD_Y, tz), (2.0 * TRUSS_HALF + 0.70, 0.54, CHORD_W), m["steel"], solid=True)

        # Level top chord (-22.5 .. +22.5 m, solid so someone can climb up or land on it)
        b.box((0.0, TOP_CHORD_Y, tz), (top_x1 - top_x0 + 0.72, 0.60, CHORD_W), m["steel"], solid=True)

        # Inclined heavy end posts (panel 0->1 and 8->7, solid)
        b.beam((xs[0], BOT_CHORD_Y, tz), (xs[1], TOP_CHORD_Y, tz), CHORD_W - 0.02, 0.56, m["steel"], solid=True)
        b.beam((xs[8], BOT_CHORD_Y, tz), (xs[7], TOP_CHORD_Y, tz), CHORD_W - 0.02, 0.56, m["steel"], solid=True)

        # Seven interior verticals (x = -22.5 .. +22.5 m, Z width 0.58 -> inner face at |z| = 2.45 m; solid=True)
        for px in xs[1:8]:
            b.box((px, 0.5 * (BOT_CHORD_Y + TOP_CHORD_Y), tz), (0.46, TOP_CHORD_Y - BOT_CHORD_Y - 0.62, 0.58),
                  m["steel"], solid=True)

        # Drawn & solid 2-bar steel guard rail inside each truss (top at y = +1.20 m, mid bar at y = +0.60 m),
        # one box per panel between posts, centered at |z| = 2.505 m (|z| = 2.45..2.56 m, outside 4.80 m train space!)
        gz_rail = sz * 2.505
        for p_i in range(8):
            xa, xb = xs[p_i], xs[p_i + 1]
            for bar_top, bar_h in ((1.20, 0.09), (0.645, 0.09)):
                yc = bar_top - 0.5 * bar_h
                # Trim cleanly against vertical posts (+/-0.23 m) and inclined end posts
                if p_i == 0:
                    t_end = (yc - BOT_CHORD_Y) / (TOP_CHORD_Y - BOT_CHORD_Y)
                    x_lo = xs[0] + t_end * PANEL + 0.10
                    x_hi = xb - 0.23
                elif p_i == 7:
                    t_end = (yc - BOT_CHORD_Y) / (TOP_CHORD_Y - BOT_CHORD_Y)
                    x_lo = xa + 0.23
                    x_hi = xs[8] - t_end * PANEL - 0.10
                else:
                    x_lo, x_hi = xa + 0.23, xb - 0.23
                b.box((0.5 * (x_lo + x_hi), yc, gz_rail), (x_hi - x_lo, bar_h, 0.11), m["steel_rib"], solid=False)
        # Solid follows the two guard-rail bars themselves (zero invisible wall between or above bars!)
        b.hit((0.0, 1.155, gz_rail), (57.80, 0.09, 0.14))
        b.hit((0.0, 0.600, gz_rail), (58.60, 0.09, 0.14))

        # Pratt tension diagonals in panels 1..6 + counter-diagonals in centre 2 panels (all solid=True)
        for p_i in range(1, 7):
            xa, xb = xs[p_i], xs[p_i + 1]
            if xa + xb < 0:
                b.beam((xa, TOP_CHORD_Y - 0.20, tz), (xb, BOT_CHORD_Y + 0.20, tz), 0.34, 0.30, m["steel_rib"], solid=True)
            else:
                b.beam((xb, TOP_CHORD_Y - 0.20, tz), (xa, BOT_CHORD_Y + 0.20, tz), 0.34, 0.30, m["steel_rib"], solid=True)
        b.beam((xs[3], BOT_CHORD_Y + 0.20, tz), (xs[4], TOP_CHORD_Y - 0.20, tz), 0.22, 0.20, m["steel_rib"], solid=True)
        b.beam((xs[5], BOT_CHORD_Y + 0.20, tz), (xs[4], TOP_CHORD_Y - 0.20, tz), 0.22, 0.20, m["steel_rib"], solid=True)

    # 3. Overhead lateral struts, top X-bracing, portals & blank 0.9 x 0.6 m sign_panel builder's plates
    #    Extended z_span = 5.08 m (|z| <= 2.54 m) so all crosspieces & knee braces embed into the |z| >= 2.45 m posts!
    z_span = 5.08
    for idx in range(1, 8):
        px = xs[idx]
        is_portal = idx in (1, 7)
        if is_portal:
            b.box((px, 7.45, 0.0), (0.44, 0.34, z_span), m["steel"], solid=True)
            b.box((px, 8.64, 0.0), (0.44, 0.84, z_span), m["steel"], solid=True)
            side_w = 0.5 * (z_span - 0.90)
            for sz in (-1.0, 1.0):
                b.box((px, 7.92, sz * (0.45 + 0.5 * side_w)), (0.40, 0.58, side_w), m["steel_rib"])
            outer_face = "right" if px < 0 else "left"
            b.box((px, 7.92, 0.0), (0.44, 0.58, 0.90), m["steel"], faces={outer_face: m["sign_panel"]})
            for sz in (-1.0, 1.0):
                b.beam((px, 7.18, sz * 2.52), (px, 7.50, sz * 1.68), 0.20, 0.20, m["steel_rib"])
        else:
            b.box((px, 8.80, 0.0), (0.34, 0.42, z_span), m["steel"], solid=True)
            b.box((px, 7.48, 0.0), (0.26, 0.26, z_span), m["steel_rib"])
            for sz in (-1.0, 1.0):
                b.beam((px, 7.18, sz * 2.52), (px, 7.50, sz * 1.80), 0.16, 0.16, m["steel_rib"])

    # Top lateral X-bracing across the 6 top panels (y = 8.82 m)
    for p_i in range(1, 7):
        xa, xb = xs[p_i], xs[p_i + 1]
        b.beam((xa, 8.85, -(TRUSS_Z - 0.20)), (xb, 8.85, (TRUSS_Z - 0.20)), 0.18, 0.12, m["steel_rib"])
        b.beam((xa, 8.73, (TRUSS_Z - 0.20)), (xb, 8.73, -(TRUSS_Z - 0.20)), 0.18, 0.12, m["steel_rib"])

    # 4. Two boat navigation lamp faces under x = 0, embedded 4 cm into the -1.66 m central floorbeam
    for sz, face_key in ((-1.0, "back"), (1.0, "front")):
        b.box((0.0, -1.76, sz * (TRUSS_Z + 0.06)), (0.42, 0.28, 0.24), m["steel"], faces={face_key: m["lamp"]})


def build_near():
    oc.reset()
    m = make_mats(include_lamp_and_sign=True)
    b = Build(NAME)
    b.first = m["steel"]

    add_track_and_deck(b, m)
    add_approaches(b, m)
    add_through_truss(b, m)

    # Four stone piers: +/-30 m (inner, top -1.66 m touching floorbeams, feet -20.20 m, cutwaters)
    # & +/-47.5 m (outer, top -2.13 m touching -2.13..-2.05 m steel bearing shoes, feet following bank)
    for px in (-TRUSS_HALF, TRUSS_HALF):
        add_stone_pier(b, m, px, PIER_INNER_FOOT, -1.66, has_cutwaters=True)
    outer_foot = bank_foot_y(OUTER_PIER_X)   # ~ -8.23 m
    for px in (-OUTER_PIER_X, OUTER_PIER_X):
        add_stone_pier(b, m, px, outer_foot, -2.13, has_cutwaters=False)
    for sx in (-1.0, 1.0):
        add_abutment(b, m, sx)

    notes = (
        "130 m single-track passenger railway bridge (35, 60 and 35 m, mended): 8-panel 60 m riveted "
        "steel flat-topped Pratt through truss (4.80 m clear inside, >= 7.0 m overhead) with drawn and "
        "solid 2-bar inner guard rails (y = +0.60 and +1.20 m), visible and solid longitudinal timber "
        "deck boards over cross-ties, non-overlapping approach plate girders on steel pier bearings, "
        "1.20 m clear approach service walk with outboard 1.07 m handrail, four stone piers, two river "
        "lamps, and two blank 0.9 x 0.6 m portal builder's plates."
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

    bf.box((0.0, -0.11, 0.0), (2.0 * HALF_L, 0.22, DECK_W), m["timber"])
    for x0, x1 in ((-HALF_L, -TRUSS_HALF), (TRUSS_HALF, HALF_L)):
        xm, sp = 0.5 * (x0 + x1), x1 - x0
        for sz in (-1.0, 1.0):
            bf.box((xm, -1.14, sz * 1.06), (sp, 1.84, 0.30), m["steel"])

    for sz in (-1.0, 1.0):
        tz = sz * TRUSS_Z
        bf.box((0.0, BOT_CHORD_Y, tz), (2.0 * TRUSS_HALF, 0.58, CHORD_W), m["steel"])
        bf.box((0.0, TOP_CHORD_Y, tz), (45.0, 0.62, CHORD_W), m["steel"])
        bf.beam((-30.0, BOT_CHORD_Y, tz), (-22.5, TOP_CHORD_Y, tz), CHORD_W, 0.58, m["steel"])
        bf.beam((30.0, BOT_CHORD_Y, tz), (22.5, TOP_CHORD_Y, tz), CHORD_W, 0.58, m["steel"])
        for px in (-15.0, 0.0, 15.0):
            bf.box((px, 0.5 * (BOT_CHORD_Y + TOP_CHORD_Y), tz), (0.48, TOP_CHORD_Y - BOT_CHORD_Y - 0.60, 0.52), m["steel"])
    for px in (-22.5, 22.5):
        bf.box((px, 8.12, 0.0), (0.46, 1.88, 2.0 * TRUSS_Z), m["steel"])

    for px in (-TRUSS_HALF, TRUSS_HALF):
        bf.box((px, 0.5 * (PIER_INNER_FOOT + -0.36), 0.0), (3.40, -0.36 - PIER_INNER_FOOT, 2.0 * (TRUSS_Z + 0.60)), m["stone"])
    outer_foot = bank_foot_y(OUTER_PIER_X)
    for px in (-OUTER_PIER_X, OUTER_PIER_X):
        bf.box((px, 0.5 * (outer_foot + -2.05), 0.0), (3.00, -2.05 - outer_foot, 4.90), m["stone"])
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
    assert solid_t <= 1750, "solid triangles %d > 1750" % solid_t
    assert roles_n <= 13, "roles %d > 13" % roles_n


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
