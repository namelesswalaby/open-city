"""Standing List Round 18 (1/4, Tolvermill): 1825 Indiana Timber Covered Bridge (`mill_covered_bridge`).

Design sheet: `staging/gemini/design_mill_covered_bridge.md`.
Canonical lore (`mods/base/lore/city.md:585-590`): Tolvermill's 1825 barn-red timber covered bridge
spanning the Wend below the grist mill dam ("The bridge has a roof and walls. To keep its timber
trusses dry, so that they would last. They have.").

Key dimensions:
  - Overall: ~8.20 m wide (X) x 25.60 m long (Z) x 8.35 m tall to gable ridge.
  - Timber house: 6.80 m wide x 22.00 m long (z = -11.00 .. +11.00 m) with 1.10 m overhanging gable
    portals, continuous under-eave clerestory daylight openings, and flared creek-limestone wing-wall
    abutments with sloped approach ramps (z = +/-11.00 .. +/-12.80 m) down to y = 0.00 m.
  - Unobstructed drive-through portal (+Z and -Z): 4.80 m wide clear x 4.10 m clear headroom
    (deck at y = 0.24 m, tie beams at y = 4.34 m) with timber wheel-guard curbs, 6 bays of exposed
    interior diagonal X-braced oak timber trusses, and hanging ridge lanterns.
  - Blank framed cream timber header boards (`sign_panel`, 3.80 x 0.56 m) above both portals.
  - Two parts: `mill_covered_bridge` + `solid-colonly`.

Run with:  python3 art/build.py mill_covered_bridge
Writes mods/base/models/mill_covered_bridge.glb and art/data/mill_covered_bridge.json.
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
    "stone": "#8d8a80",         # coursed creek-limestone abutments & flared wing walls
    "stone_cap": "#aba79b",     # dressed limestone coping on wing walls
    "wall": "#96362b",          # weathered Indiana barn-red vertical board-and-batten siding
    "batten": "#75261d",        # darker vertical board-batten shadow strips
    "trim": "#e6e0d2",          # painted white-cream portal casing, bargeboards & fascia
    "timber": "#6c4e35",        # heavy hand-hewn interior oak truss timbers & curbs
    "deck": "#7b6650",          # worn oak plank roadway deck & approach aprons
    "roof": "#494743",          # weathered cedar-shake / slate gable roof
    "iron": "#2e3236",          # wrought-iron tie-rod washer plates & lantern frames
    "lamp": "#f5dea2",          # warm brass-caged hanging bridge lanterns
    "sign_panel": "#efe8d6",    # blank framed portal name / clearance board (no text)
}

HALF_W = 3.40       # outer timber wall half-width (6.80 m total)
INNER_W = 2.96      # interior truss wall inner face (5.92 m between walls)
CLEAR_X = 2.40      # clear carriageway half-width (4.80 m clear roadway)
HALF_L = 11.00      # main timber house half-length (22.00 m span)
DECK_Y = 0.24       # timber roadway surface elevation
EAVE_Y = 4.46       # top of timber side walls / roof eave seat
RIDGE_Y = 8.15      # roof ridge peak height
TIE_Y = 4.46        # bottom of overhead tie beams >= 4.34 m (4.10 m clear headroom over deck)


def add_gable_roof(b, half_w, half_l, y_eave, y_ridge, thick, mat):
    """Build two pitched roof slabs meeting cleanly at ridge y_ridge with overhanging eaves."""
    span = half_w + 0.52
    rise = y_ridge - y_eave
    slope_len = math.hypot(span, rise)
    ang = math.atan2(rise, span)
    for sx in (-1.0, 1.0):
        # Build pitched roof panel as extruded quad along Z from -half_l to +half_l.
        x_in = 0.0
        y_in = y_ridge
        x_out = sx * span
        y_out = y_eave - 0.52 * (rise / span)
        # Normal pointing up-outward: (-sx * sin, cos) -> outward normal is (sx * sin, cos)
        nx = sx * math.sin(ang) * thick
        ny = math.cos(ang) * thick
        pts_2d = [
            (x_in, y_in),
            (x_out, y_out),
            (x_out + nx, y_out + ny),
            (x_in + nx, y_in + ny),
        ]
        if sx < 0:
            pts_2d.reverse()
        z0, z1 = -half_l, half_l
        r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts_2d]
        r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts_2d]
        slot = b.seen._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = b.seen.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = b.seen.bm.faces.new(r1)
        f1.material_index = slot


def add_gable_triangle(b, z, half_w, y_base, y_peak, thick, mat):
    """Solid triangular gable tympanum wall centered at z, spanning x = -half_w..+half_w."""
    z0, z1 = z - thick * 0.5, z + thick * 0.5
    pts = [(-half_w, y_base), (half_w, y_base), (0.0, y_peak)]
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts]
    slot = b.seen._slot(mat)
    # Front/back faces + 3 perimeter quads.
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    for i in range(3):
        j = (i + 1) % 3
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def add_ramp_slab(b, z_inner, z_outer, y_inner, y_outer, width, mat, add_hit=False):
    """Watertight sloped roadway approach ramp prism from z_inner (deck) to z_outer (ground)."""
    hw = width * 0.5
    # Profile in (z, y)
    pts = [
        (z_inner, 0.0),
        (z_outer, 0.0),
        (z_outer, y_outer),
        (z_inner, y_inner),
    ]
    if z_outer < z_inner:
        pts.reverse()
    target_parts = [b.seen, b.solid] if add_hit else [b.seen]
    for part in target_parts:
        r0 = [part._v(*bl((-hw, py, pz))) for pz, py in pts]
        r1 = [part._v(*bl((hw, py, pz))) for pz, py in pts]
        slot = part._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = part.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = part.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = part.bm.faces.new(r1)
        f1.material_index = slot


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.25 if role == "lamp" else (0.45 if role in ("iron", "sign_panel") else (0.65 if role == "trim" else 0.90))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_covered_bridge", solid_name="solid-colonly")
    b.first = m["wall"]

    # --- 1. Timber Plank Roadway Deck, Under-Deck Stringers & Sloped Approach Aprons ---
    b.box((0.0, DECK_Y * 0.5, 0.0), (HALF_W * 2.0 - 0.16, DECK_Y, HALF_L * 2.0), m["deck"])
    b.hit((0.0, DECK_Y * 0.5, 0.0), (CLEAR_X * 2.0 + 0.80, DECK_Y, HALF_L * 2.0))
    # Longitudinal heavy timber deck stringers visible along outer bottom edge.
    for sx in (-1.0, 1.0):
        b.box((sx * (HALF_W - 0.14), 0.12, 0.0), (0.28, 0.24, HALF_L * 2.02), m["timber"])
        # Interior raised timber wheel-guard curbs framing the 4.80 m clear roadway.
        b.box((sx * (CLEAR_X + 0.22), DECK_Y + 0.12, 0.0), (0.36, 0.24, HALF_L * 2.0), m["timber"])
        b.hit((sx * (CLEAR_X + 0.22), DECK_Y + 0.12, 0.0), (0.36, 0.24, HALF_L * 2.0))

    # Sloped approach ramps at both ends (+Z and -Z: z = +/-11.00 .. +/-12.80 m) down to y = 0.00 m.
    add_ramp_slab(b, HALF_L, HALF_L + 1.80, DECK_Y, 0.03, CLEAR_X * 2.0 + 0.20, m["deck"], add_hit=True)
    add_ramp_slab(b, -HALF_L, -HALF_L - 1.80, DECK_Y, 0.03, CLEAR_X * 2.0 + 0.20, m["deck"], add_hit=True)

    # --- 2. Coursed Creek-Limestone End Abutments & Flared Wing Walls ---
    for sz in (-1.0, 1.0):
        # Heavy stone portal plinths under each end of the timber bridge house.
        for sx in (-1.0, 1.0):
            b.box((sx * (HALF_W - 0.25), 0.45, sz * (HALF_L + 0.20)), (0.95, 0.90, 1.10), m["stone"])
            b.box((sx * (HALF_W - 0.25), 0.93, sz * (HALF_L + 0.20)), (1.03, 0.08, 1.18), m["stone_cap"])
            # Stepped flared stone wing walls guiding traffic into the portal (z = +/-11.0 .. +/-12.7).
            b.box((sx * (HALF_W + 0.30), 0.38, sz * (HALF_L + 1.15)), (0.68, 0.76, 1.40), m["stone"])
            b.box((sx * (HALF_W + 0.30), 0.79, sz * (HALF_L + 1.15)), (0.76, 0.07, 1.48), m["stone_cap"])
            b.hit((sx * (HALF_W + 0.12), 0.45, sz * (HALF_L + 0.95)), (1.20, 0.90, 1.90))

    # --- 3. Barn-Red Side Walls with Continuous Under-Eave Light Strip & 3 Framed Creek Windows ---
    # Lower wainscoting y = 0.20..2.10, upper band y = 3.15..3.74, piers between 3 open creek lookout
    # windows (1.90 x 1.05 m at z = -5.4, 0.0, +5.4 m) framed in white trim; daylight strip y = 3.74..4.24 m.
    WIN_ZS = (-5.4, 0.0, 5.4)
    WIN_HW = 0.95
    WIN_Y0, WIN_Y1 = 2.10, 3.15
    for sx in (-1.0, 1.0):
        wx = sx * (HALF_W - 0.09)
        # Continuous lower barn-red wall below windows (y = 0.20 .. 2.10 m).
        b.box((wx, 1.15, 0.0), (0.18, 1.90, HALF_L * 2.0), m["wall"])
        # Continuous upper barn-red frieze between window heads and under-eave opening (y = 3.15 .. 3.74 m).
        b.box((wx, 3.445, 0.0), (0.18, 0.59, HALF_L * 2.0), m["wall"])
        # Solid wall piers between the 3 creek lookout windows (y = 2.10 .. 3.15 m).
        pier_spans = [
            (-HALF_L, WIN_ZS[0] - WIN_HW),
            (WIN_ZS[0] + WIN_HW, WIN_ZS[1] - WIN_HW),
            (WIN_ZS[1] + WIN_HW, WIN_ZS[2] - WIN_HW),
            (WIN_ZS[2] + WIN_HW, HALF_L),
        ]
        for z0, z1 in pier_spans:
            b.box((wx, (WIN_Y0 + WIN_Y1) * 0.5, (z0 + z1) * 0.5), (0.18, WIN_Y1 - WIN_Y0, z1 - z0), m["wall"])
        # Crisp white window casing around each open creek-view window.
        for wz in WIN_ZS:
            b.box((sx * (HALF_W - 0.04), WIN_Y0 - 0.04, wz), (0.24, 0.08, WIN_HW * 2.0 + 0.20), m["trim"])
            b.box((sx * (HALF_W - 0.04), WIN_Y1 + 0.04, wz), (0.24, 0.08, WIN_HW * 2.0 + 0.20), m["trim"])
            for dz in (-1.0, 1.0):
                b.box((sx * (HALF_W - 0.04), (WIN_Y0 + WIN_Y1) * 0.5, wz + dz * (WIN_HW + 0.05)), (0.22, WIN_Y1 - WIN_Y0, 0.10), m["trim"])

        b.hit((wx, EAVE_Y * 0.5, 0.0), (0.36, EAVE_Y, HALF_L * 2.0))
        # Upper eave fascia skirt above the daylight opening (y = 4.24 .. 4.52 m).
        b.box((sx * (HALF_W - 0.06), 4.38, 0.0), (0.14, 0.28, HALF_L * 2.04), m["wall"])
        b.box((sx * (HALF_W + 0.02), 4.46, 0.0), (0.06, 0.14, HALF_L * 2.08), m["trim"])
        # Crisp sill cap along bottom of daylight opening.
        b.box((sx * (HALF_W - 0.04), 3.74, 0.0), (0.24, 0.07, HALF_L * 2.02), m["trim"])

        # Vertical board-and-batten shadow strips on lower wall every 2.0 m.
        for iz in range(-5, 6):
            bz = iz * 2.0
            b.box((sx * (HALF_W + 0.012), 1.15, bz), (0.036, 1.84, 0.07), m["batten"])

    # --- 4. Exposed Interior Oak Howe/Burr X-Truss Bays (6 bays along 22.0 m) & Portal Frames ---
    # 7 heavy vertical timber bents at z = -10.8, -7.2, -3.6, 0.0, +3.6, +7.2, +10.8 m.
    BAY_ZS = [-10.8, -7.2, -3.6, 0.0, 3.6, 7.2, 10.8]
    TX = INNER_W - 0.08  # x = +/-2.88 m inside the walls
    for z in BAY_ZS:
        for sx in (-1.0, 1.0):
            # Heavy vertical oak truss post (0.24 x 4.26 x 0.24 m).
            b.box((sx * TX, 2.36, z), (0.24, 4.26, 0.24), m["timber"])
            # Exterior iron tie-rod washer plate visible on barn-red wall face.
            b.box((sx * (HALF_W + 0.025), 0.72, z), (0.04, 0.22, 0.22), m["iron"])
            b.box((sx * (HALF_W + 0.025), 3.40, z), (0.04, 0.22, 0.22), m["iron"])
            # Diagonal upper knee braces under overhead tie beam (clear of 4.80 m carriageway!).
            b.beam((sx * TX, 3.55, z), (sx * (CLEAR_X - 0.15), TIE_Y, z), 0.16, 0.16, m["timber"])
        # Overhead transverse oak tie beam at y = 4.46 m (bottom at y = 4.34 m -> 4.10 m clear!).
        b.box((0.0, TIE_Y, z), (HALF_W * 2.0 - 0.20, 0.24, 0.24), m["timber"])
        # King-post strut up to roof ridge inside truss attic.
        b.box((0.0, 6.20, z), (0.20, 3.30, 0.20), m["timber"])

    # Longitudinal top/bottom oak truss chords & X-braced diagonal timbers in all 6 bays.
    for sx in (-1.0, 1.0):
        b.box((sx * TX, 4.32, 0.0), (0.22, 0.24, HALF_L * 2.0), m["timber"])
        b.box((sx * TX, 0.42, 0.0), (0.22, 0.24, HALF_L * 2.0), m["timber"])
        for i in range(len(BAY_ZS) - 1):
            z0, z1 = BAY_ZS[i], BAY_ZS[i + 1]
            # Crisp oak X-brace diagonals visible from inside & through the clerestory light strip!
            b.beam((sx * TX, 0.50, z0), (sx * TX, 4.24, z1), 0.16, 0.16, m["timber"])
            b.beam((sx * TX, 4.24, z0), (sx * TX, 0.50, z1), 0.16, 0.16, m["timber"])

    # Warm brass-caged hanging bridge lanterns along interior ridge line (y = 4.85 m, clear of traffic).
    for lz in (-7.2, 0.0, 7.2):
        b.box((0.0, 4.66, lz), (0.06, 0.36, 0.06), m["iron"])
        b.box((0.0, 4.44, lz), (0.26, 0.18, 0.26), m["lamp"])

    # --- 5. Iconic Indiana Portal Facades (+Z and -Z) with Blank Sign Boards ---
    for sz in (-1.0, 1.0):
        pz = sz * (HALF_L - 0.08)
        # Side portal cheeks framing the 4.80 m clear doorway (x = +/-2.40 .. +/-3.40 m).
        for sx in (-1.0, 1.0):
            b.box((sx * 2.90, 2.34, pz), (1.00, 4.24, 0.24), m["wall"])
            # Crisp white portal jamb casing framing the drive-through opening.
            b.box((sx * 2.40, 2.34, pz + sz * 0.04), (0.14, 4.24, 0.28), m["trim"])
            b.box((sx * 3.38, 2.34, pz + sz * 0.04), (0.14, 4.24, 0.26), m["trim"])
        # White horizontal portal lintel over the 4.10 m clear opening (bottom strictly at y = 4.34 m).
        b.box((0.0, 4.44, pz + sz * 0.04), (5.08, 0.20, 0.28), m["trim"])
        # Solid barn-red gable tympanum triangle above the portal header (y = 4.46 .. 8.15 m).
        add_gable_triangle(b, pz, HALF_W, EAVE_Y, RIDGE_Y, 0.22, m["wall"])
        # Blank framed cream portal name / clearance board (`sign_panel`, 3.80 x 0.56 m).
        b.box((0.0, 5.14, pz + sz * 0.14), (3.94, 0.68, 0.05), m["trim"])
        b.box((0.0, 5.14, pz + sz * 0.16), (3.80, 0.56, 0.04), m["sign_panel"])
        # Portal overhead collider above y = 4.34 m so tall roofs collide cleanly.
        b.hit((0.0, 6.20, pz), (HALF_W * 2.0, 3.70, 0.36))

    # --- 6. Steep Overhanging Cedar-Shingle Gable Roof & White Bargeboards ---
    ROOF_HALF_L = HALF_L + 1.05   # generous 1.05 m overhanging gable shelter at both portals
    add_gable_roof(b, HALF_W, ROOF_HALF_L, EAVE_Y, RIDGE_Y, 0.22, m["roof"])
    # Ridge cap beam running the full 24.10 m roof length.
    b.box((0.0, RIDGE_Y + 0.24, 0.0), (0.28, 0.18, ROOF_HALF_L * 2.0 + 0.08), m["trim"])
    # White gable bargeboard rake trim along both overhanging roof portals.
    span_r = HALF_W + 0.52
    rise_r = RIDGE_Y - EAVE_Y
    y_eave_out = EAVE_Y - 0.52 * (rise_r / span_r)
    for sz in (-1.0, 1.0):
        gz = sz * (ROOF_HALF_L - 0.04)
        for sx in (-1.0, 1.0):
            b.beam((0.0, RIDGE_Y + 0.14, gz), (sx * span_r, y_eave_out + 0.14, gz), 0.14, 0.22, m["trim"])

    notes = (
        "Standing List Round 18 (1/4): 1825 Tolvermill Covered Bridge (`mill_covered_bridge`, "
        "8.20 x 25.60 x 8.48 m, +Z/-Z drive-through portals 4.80 m clear x 4.10 m headroom, "
        "2 parts `mill_covered_bridge` + `solid-colonly`, role `sign_panel`). Barn-red Indiana "
        "board-and-batten timber house on flared creek-limestone wing-wall abutments with sloped "
        "approach ramps, continuous under-eave daylight vent strips, 6 bays of exposed oak X-braced "
        "interior trusses, hanging lanterns, overhanging shingle gable roof, and blank framed portal boards."
    )
    record = oc.export("mill_covered_bridge", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_covered_bridge", record["size_m"],
               shots=(("front", 32, 14), ("back", 212, 14)),
               middle=bl((0.0, 3.60, 0.0)))


if __name__ == "__main__":
    build()
