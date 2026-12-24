"""Oxgate Old Coke Works Remediated Site (`oxgate_coke_site`, PACK.md 18 December, morning).

Chosen (datum & half-metre depression):
  * Footprint 150.0 x 90.0 m (X: -75..+75 m, Z: -45..+45 m), origin on the cleared ground
    at the middle (y = 0.00 m), +Z faces the road.
  * Half-metre depression below road grade: the broad cleared interior ground of grey gravel
    and bare earth sits at y = 0.00 m (so the model previews cleanly on flat ground without
    vanishing beneath a y = 0 terrain plane), while a continuous 3.5 m wide perimeter road
    embankment rim around all four edges rises +0.50 m above the cleared basin (if the map
    cuts a -0.50 m hollow for the site, sinking the instance -0.50 m places the +Z road gate
    lip flush with road grade). A 4.4 m compacted gravel track descends smoothly from the +Z
    padlocked double gate (y = +0.50 m) into the middle of the basin (y = 0.00 m).
  * Chain-link security fence (2.40 m high above perimeter rim, with 45 deg outward barbed-wire
    outriggers and three barbed-wire strands) encloses all four sides (`solid-colonly`), with a
    closed padlocked 6.4 m double gate at +Z (x = -3.2..+3.2) and blank warning `sign_panel`s
    by the gate and every 40 m around the fence.
  * Remnants inside the basin: two parallel broken concrete coke-oven footings (each 60.0 x 4.0 m,
    low beveled broken ribs 0.28..0.52 m high — strictly under 1 m and gently beveled so a
    vehicle can drive over them slowly), a jagged 3.0 m tall hollow red-brick chimney base stub
    east of the footings, and the 140 m line of an old rail siding along the north (-Z) edge as
    a raised ballast embankment with weathered timber sleepers and no rails.
  * Six groundwater monitoring wells stand across the site: each a 1.00 m high steel well post
    with locked cap and brass padlock ringed by three short yellow protective steel bollards.
  * Collider (`solid-colonly`): perimeter fence and closed padlocked double gate, both broken
    oven footings (drivable slowly), brick chimney stub, all six monitoring well posts and their
    eighteen protective bollards. Strictly <= 4,000 triangles.

Run with:  python3 art/build.py oxgate_coke_site
Writes mods/base/models/oxgate_coke_site.glb and art/data/oxgate_coke_site.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel_grey": "#858580",
    "bare_earth": "#716556",
    "gravel_track": "#9d9a91",
    "road_berm": "#6a6458",
    "ballast_dark": "#5c5954",
    "tie_wood": "#4a3b2c",
    "concrete_old": "#a39f96",
    "concrete_brk": "#848078",
    "rebar_rust": "#7a4430",
    "brick_old": "#84483a",
    "brick_soot": "#332c2a",
    "fence_post": "#8e969c",
    "fence_wire": "#757d84",
    "fence_mesh": "#9ea6ad",
    "gate_steel": "#454c52",
    "brass_lock": "#c9a038",
    "well_blue": "#365c78",
    "well_cap": "#2d3338",
    "bollard_yel": "#e0b328",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.45 if k in ("fence_post", "brass_lock", "bollard_yel") else 0.90)
         for k, v in COLOURS.items()}
    # Semi-transparent chain-link fabric veil so you see clearly through the fenced site!
    m["fence_mesh"].use_nodes = True
    bsdf = m["fence_mesh"].node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Alpha"].default_value = 0.28
        bsdf.inputs["Roughness"].default_value = 0.55
    if hasattr(m["fence_mesh"], "blend_method"):
        m["fence_mesh"].blend_method = "BLEND"

    b = Build("oxgate_coke_site")
    b.first = m["concrete_old"]

    FX, FZ = 74.5, 44.5     # 149 x 89 m fence perimeter inside 150 x 90 m envelope
    RIM_Y = 0.50            # perimeter road-level rim height above y = 0.00 cleared basin
    FH = 2.40               # exact 2.40 m chain-link fence height above rim

    # =========================================================================
    # 1. CLEARED GREY-GRAVEL & BARE-EARTH BASIN (0.50 m BELOW ROAD RIM) & TRACK
    # =========================================================================
    # Main cleared grey-gravel ground floor at y = 0.00..0.04 m
    b.box((0.0, 0.02, 0.0), (144.0, 0.04, 84.0), m["gravel_grey"])
    # Irregular bare-earth remediated patches across the gravel basin (non-overlapping, 1 cm proud)
    for px, pz, pw, pd in ((-42.0, 14.0, 34.0, 22.0), (38.0, -8.0, 38.0, 24.0), (-18.0, -18.0, 32.0, 16.0)):
        b.box((px, 0.032, pz), (pw, 0.032, pd), m["bare_earth"])

    # Sloped 0.50 m perimeter road-grade embankment rim around all four edges (X: +-74.5, Z: +-44.5)
    berm_sec = [(-2.6, 0.0), (2.6, 0.0), (1.1, RIM_Y), (-1.1, RIM_Y)]
    b.extrude([(-FX, FZ), (FX, FZ), (FX, -FZ), (-FX, -FZ)], berm_sec, m["road_berm"], closed=True)   # one closed ring (item 671)

    # Compacted gravel access track descending smoothly from +Z gate (y = +0.50) to middle (y = 0.00)
    track_ramp = [(-2.2, 44.8), (2.2, 44.8), (2.2, 37.5), (-2.2, 37.5)]
    b.slab(track_ramp, 0.0, RIM_Y + 0.03, m["gravel_track"], solid=False,
           top_y=[RIM_Y + 0.03, RIM_Y + 0.03, 0.05, 0.05])
    b.box((0.0, 0.034, 21.5), (4.4, 0.036, 32.0), m["gravel_track"])
    # Wide gravel turnaround pad at the middle of the site
    b.box((0.0, 0.036, 2.0), (16.0, 0.036, 12.0), m["gravel_track"])

    # =========================================================================
    # 2. 2.40 m CHAIN-LINK FENCE WITH BARBED WIRE, PADLOCKED DOUBLE GATE & SIGNS
    # =========================================================================
    GX0, GX1 = -3.20, 3.20  # 6.40 m padlocked double gate centered on +Z road

    # Fence line posts spaced ~15 m + 45 deg outward barbed-wire outrigger arms
    x_posts = [-74.5, -60.0, -45.0, -30.0, -15.0, 15.0, 30.0, 45.0, 60.0, 74.5]
    for fx in x_posts:
        # North (-Z) fence post + outward arm
        b.box((fx, RIM_Y + FH / 2.0, -FZ), (0.09, FH, 0.09), m["fence_post"])
        b.beam((fx, RIM_Y + FH, -FZ), (fx, RIM_Y + FH + 0.42, -FZ - 0.30), 0.05, 0.05, m["fence_post"])
        # South (+Z) fence post + outward arm
        b.box((fx, RIM_Y + FH / 2.0, FZ), (0.09, FH, 0.09), m["fence_post"])
        b.beam((fx, RIM_Y + FH, FZ), (fx, RIM_Y + FH + 0.42, FZ + 0.30), 0.05, 0.05, m["fence_post"])
    # Extra post at north center x = 0.0
    b.box((0.0, RIM_Y + FH / 2.0, -FZ), (0.09, FH, 0.09), m["fence_post"])
    b.beam((0.0, RIM_Y + FH, -FZ), (0.0, RIM_Y + FH + 0.42, -FZ - 0.30), 0.05, 0.05, m["fence_post"])
    for fz in (-30.0, -15.0, 0.0, 15.0, 30.0):
        for fx, sgn in ((-FX, -1), (FX, 1)):
            b.box((fx, RIM_Y + FH / 2.0, fz), (0.09, FH, 0.09), m["fence_post"])
            b.beam((fx, RIM_Y + FH, fz), (fx + sgn * 0.30, RIM_Y + FH + 0.42, fz),
                   0.05, 0.05, m["fence_post"])

    # Horizontal rails (top & bottom) + two upper barbed-wire strands along angled outriggers
    def fence_run(along, at, a, b_end, sgn_out):
        mid = (a + b_end) / 2.0
        span = b_end - a
        # Top rail, mid rail, bottom rail
        for ry in (RIM_Y + 0.14, RIM_Y + FH - 0.05):
            if along == "x":
                b.box((mid, ry, at), (span, 0.05, 0.05), m["fence_post"])
            else:
                b.box((at, ry, mid), (0.05, 0.05, span), m["fence_post"])
        # Two taut barbed-wire strands along the angled top outriggers (>= 3.5 cm)
        for dy, do in ((0.20, 0.14), (0.40, 0.28)):
            if along == "x":
                b.box((mid, RIM_Y + FH + dy, at + sgn_out * do), (span, 0.036, 0.036), m["fence_wire"])
            else:
                b.box((at + sgn_out * do, RIM_Y + FH + dy, mid), (0.036, 0.036, span), m["fence_wire"])
        # Translucent chain-link mesh veil (`0.04 m` thick) + continuous solid fence collider!
        if along == "x":
            b.box((mid, RIM_Y + FH / 2.0, at), (span, FH - 0.16, 0.04), m["fence_mesh"])
            b.hit((mid, RIM_Y + FH / 2.0 + 0.10, at), (span, FH + 0.30, 0.24))
        else:
            b.box((at, RIM_Y + FH / 2.0, mid), (0.04, FH - 0.16, span), m["fence_mesh"])
            b.hit((at, RIM_Y + FH / 2.0 + 0.10, mid), (0.24, FH + 0.30, span))

    fence_run("x", -FZ, -FX, FX, -1)
    fence_run("x", FZ, -FX, GX0, 1)
    fence_run("x", FZ, GX1, FX, 1)
    fence_run("z", -FX, -FZ, FZ, -1)
    fence_run("z", FX, -FZ, FZ, 1)

    # Padlocked Double Chain-Link Gate at +Z road center (x = -3.20..+3.20, closed solid=True!)
    for gx in (GX0, GX1):
        b.box((gx, RIM_Y + FH / 2.0 + 0.12, FZ), (0.16, FH + 0.28, 0.16), m["gate_steel"], solid=True)
    for lx0, lx1 in ((GX0 + 0.08, -0.06), (0.06, GX1 - 0.08)):
        lm = (lx0 + lx1) / 2.0
        lw = lx1 - lx0
        for ry in (RIM_Y + 0.16, RIM_Y + 1.24, RIM_Y + FH - 0.08):
            b.box((lm, ry, FZ), (lw, 0.06, 0.06), m["gate_steel"])
        b.box((lx0, RIM_Y + FH / 2.0, FZ), (0.07, FH - 0.18, 0.07), m["gate_steel"])
        b.box((lx1, RIM_Y + FH / 2.0, FZ), (0.07, FH - 0.18, 0.07), m["gate_steel"])
        b.beam((lx0 + 0.08, RIM_Y + 0.22, FZ), (lx1 - 0.08, RIM_Y + FH - 0.16, FZ),
               0.05, 0.05, m["gate_steel"])
        b.box((lm, RIM_Y + FH / 2.0, FZ), (lw - 0.10, FH - 0.24, 0.04), m["fence_mesh"])
    # Heavy chain & brass padlock locking the center meeting stiles shut + solid gate collider
    b.box((0.0, RIM_Y + 1.24, FZ), (0.34, 0.06, 0.22), m["gate_steel"])
    b.box((0.0, RIM_Y + 1.12, FZ + 0.11), (0.09, 0.12, 0.06), m["brass_lock"])
    b.hit((0.0, RIM_Y + FH / 2.0, FZ), (6.40, FH + 0.20, 0.24))

    # Blank warning `sign_panel`s on the fence by the gate AND every 40 m round the perimeter!
    sign_specs = [
        # By the gate (one on right fence pier, one on left gate leaf) + every 40 m on +Z & -Z
        (5.0, FZ + 0.08, "x"), (-1.6, FZ + 0.08, "x"),
        (-40.0, FZ + 0.08, "x"), (40.0, FZ + 0.08, "x"),
        (-40.0, -FZ - 0.08, "x"), (0.0, -FZ - 0.08, "x"), (40.0, -FZ - 0.08, "x"),
        # Every 40 m on west (-X) and east (+X) fence runs
        (-FX - 0.08, -20.0, "z"), (-FX - 0.08, 20.0, "z"),
        (FX + 0.08, -20.0, "z"), (FX + 0.08, 20.0, "z"),
    ]
    for sx, sz, ori in sign_specs:
        sy = RIM_Y + 1.56
        if ori == "x":
            b.box((sx, sy, sz), (1.16, 0.72, 0.05), m["gate_steel"])
            off = 0.04 if sz > 0 else -0.04
            b.box((sx, sy, sz + off), (1.04, 0.60, 0.04), m["sign_panel"])
        else:
            b.box((sx, sy, sz), (0.05, 0.72, 1.16), m["gate_steel"])
            off = 0.04 if sx > 0 else -0.04
            b.box((sx + off, sy, sz), (0.04, 0.60, 1.04), m["sign_panel"])

    # =========================================================================
    # 3. BROKEN CONCRETE COKE-OVEN FOOTINGS (TWO 60 x 4 m RIBS, < 1 m HIGH)
    # =========================================================================
    # Parallel north & south battery foundation ribs (x = -36.0..+24.0 -> exact 60.0 m long x 4.0 m wide)
    # Gently beveled trapezoidal cross-section (0.34..0.54 m tall, strictly < 1 m & drivable slowly!)
    def add_broken_rib(cz, breaks):
        """Builds a 60 x 4 m fractured concrete rib from x = -36 to +24 in beveled solid segments."""
        for x0, x1, h in breaks:
            sec = [(-2.0, 0.0), (2.0, 0.0), (1.35, h), (-1.35, h)]
            b.extrude([(x0, cz), (x1, cz)], sec, m["concrete_old"], solid=True)
            # Broken concrete rubble chunks & rusted rebar stubs at fractured ends
            b.box((x1 + 0.35, 0.14, cz + 0.6), (0.65, 0.28, 0.75), m["concrete_brk"])
            b.beam((x1 - 0.10, h * 0.75, cz - 0.45), (x1 + 0.55, h * 0.90, cz - 0.35),
                   0.04, 0.04, m["rebar_rust"])

    add_broken_rib(-5.5, [(-36.0, -14.0, 0.48), (-11.8, 7.5, 0.54), (9.4, 24.0, 0.42)])
    add_broken_rib(9.5, [(-36.0, -20.5, 0.44), (-18.4, 2.0, 0.52), (4.2, 24.0, 0.38)])

    # =========================================================================
    # 4. BRICK CHIMNEY BASE STUB (3.0 m HIGH) EAST OF THE OVEN FOOTINGS
    # =========================================================================
    CX, CZ = 35.0, 2.0
    # Concrete footing plinth & hollow weathered red-brick chimney base rising jaggedly to 3.05 m
    b.box((CX, 0.22, CZ), (5.00, 0.44, 5.00), m["concrete_brk"], solid=True)
    # Four hollow thick brick walls (3.05 m max height, stepped broken top courses)
    b.box((CX, 1.62, CZ + 1.85), (4.30, 2.68, 0.62), m["brick_old"], solid=True)
    b.box((CX, 1.48, CZ - 1.85), (4.30, 2.40, 0.62), m["brick_old"], solid=True)
    b.box((CX - 1.85, 1.72, CZ), (0.62, 2.88, 3.08), m["brick_old"], solid=True)
    b.box((CX + 1.85, 1.38, CZ), (0.62, 2.20, 3.08), m["brick_old"], solid=True)
    # Jagged stepped top brick remnants reaching exact 3.05 m
    b.box((CX - 1.85, 3.05, CZ + 0.60), (0.60, 0.42, 1.40), m["brick_old"], solid=True)
    b.box((CX - 0.85, 2.98, CZ + 1.85), (1.70, 0.38, 0.58), m["brick_old"], solid=True)
    # Dark soot floor inside hollow flue bore + fallen brick rubble mounds around the base
    b.box((CX, 0.48, CZ), (3.10, 0.16, 3.10), m["brick_soot"], solid=True)
    for rx, rz, rw, rd, rh in ((38.0, 3.6, 2.4, 1.9, 0.52), (32.4, -0.8, 2.2, 1.8, 0.44)):
        b.seen.prism((rx, -rz, 0.02, rw, rd), (rx, -rz, rh, rw * 0.45, rd * 0.45), m["brick_old"])

    # =========================================================================
    # 5. OLD RAIL SIDING BED ALONG NORTH SIDE (-Z) — RAISED BALLAST, NO RAILS
    # =========================================================================
    # 140 m raised trapezoidal ballast embankment along z = -28.0 (0.58 m high, gently sloped)
    bed_sec = [(-2.60, 0.0), (2.60, 0.0), (1.50, 0.58), (-1.50, 0.58)]
    b.extrude([(-70.0, -28.0), (70.0, -28.0)], bed_sec, m["ballast_dark"])
    # Sixteen weathered rotted timber sleepers remaining irregularly along the ballast (NO rails!)
    for tx in (-64, -56, -47, -38, -30, -21, -13, -4, 5, 14, 24, 33, 42, 51, 60, 66):
        b.box((tx, 0.60, -28.0), (0.24, 0.14, 2.50), m["tie_wood"])

    # =========================================================================
    # 6. SIX GROUNDWATER MONITORING WELLS (1 m STEEL POST + LOCKED CAP + 3 BOLLARDS)
    # =========================================================================
    well_locs = [
        (-50.0, 24.0),
        (-14.0, 22.0),
        (28.0, 20.0),
        (-46.0, -16.0),
        (6.0, -18.0),
        (48.0, -14.0),
    ]
    for wx, wz in well_locs:
        # Concrete collar pad flush on gravel
        b.box((wx, 0.05, wz), (0.86, 0.10, 0.86), m["concrete_old"])
        # 1.00 m tall steel monitoring well post + locked cap + brass padlock (`solid=True`)
        b.box((wx, 0.52, wz), (0.14, 1.00, 0.14), m["well_blue"], solid=True)
        b.box((wx, 1.05, wz), (0.20, 0.12, 0.20), m["well_cap"], solid=True)
        b.box((wx + 0.11, 0.99, wz), (0.05, 0.08, 0.06), m["brass_lock"])
        # Ring of three short protective yellow bollards at 120 deg intervals (r = 0.72 m, solid=True)
        for k in range(3):
            ang = math.radians(k * 120.0 + 30.0)
            bx = wx + math.cos(ang) * 0.72
            bz = wz + math.sin(ang) * 0.72
            b.box((bx, 0.38, bz), (0.14, 0.76, 0.14), m["bollard_yel"], solid=True)

    notes = (
        "Oxgate Old Coke Works Remediated Site (`oxgate_coke_site`, 150 x 90 m, +Z road): "
        "cleared grey-gravel and bare-earth basin sitting 0.50 m below its perimeter road rim "
        "(origin y = 0.00 on cleared basin center; perimeter rim y = +0.50 m with gravel track "
        "descending from the +Z gate to the middle). Enclosed by a 2.40 m chain-link security "
        "fence with 45 deg outward barbed-wire outriggers, taut barbed-wire strands, closed "
        "padlocked 6.4 m double gate, and blank warning `sign_panel`s by the gate and every 40 m. "
        "Contains two parallel broken concrete coke-oven footings (60 x 4 m, low beveled 0.38..0.54 m "
        "ribs drivable slowly), a hollow 3.05 m jagged red-brick chimney base stub, a 140 m raised "
        "old rail siding ballast bed with timber sleepers and no rails, and six 1.0 m steel "
        "groundwater monitoring wells with locked caps each ringed by three yellow protective "
        "bollards. `solid-colonly` covers fence, gate, oven footings, chimney stub, wells, and bollards."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
