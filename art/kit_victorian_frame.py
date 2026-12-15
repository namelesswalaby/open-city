"""Midwest Kit: 2.5-storey Queen Anne Victorian frame house (12.00 x 17.00 m), with round corner
turret, deep wrap-around porch, projecting bay window, and game-painted siding/roof/trim/door.

Run with:  python3 art/build.py kit_victorian_frame
Writes mods/base/models/kit_victorian_frame.glb and art/data/kit_victorian_frame.json.

The Victorian quarter's signature big frame house (1890s Midwest Queen Anne):
  * Footprint: ~12.0 x 17.0 m including the deep wrap-around porch, front steps, projecting west
    bay window, round SE corner turret, and rear back stoop.
  * Two and a half storeys of clapboard `siding` (with `siding_line` shadow courses cleanly broken
    at every window and doorway) on a raised rusticated limestone foundation (0.72 m above grade).
  * Round SE corner turret (radius 1.85 m) rising 2.5 storeys into a steep conical witch's-hat
    `roof` spire with finial (12.60 m).
  * Deep wrap-around front and east porch with turned `trim` columns, spindle railings, brackets,
    and 4 walkable steps; projecting two-storey bay window on the west side; steep cross-gabled
    2.5-storey `roof` with front attic gable and corbelled red-brick chimney.
  * Open walk-in front doorway (1.20 x 2.30 m) and rear doorway (1.05 x 2.20 m) with swung-in
    `door` leaves inside a walkable hardwood parlor interior.
  * Game-painted roles: `siding`, `siding_line`, `roof`, `trim`, `door` (stone, brick, glass,
    porch deck, and interior wood keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front faces +Z). Zero on ground.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    # Game-painted kit house roles
    "siding": "#6c8478",
    "siding_line": "#51655c",
    "roof": "#3d4248",
    "trim": "#f0eadb",
    "door": "#6b2824",
    # Fixed masonry / glazing / deck / interior roles
    "stone": "#9c9689",
    "stone_cap": "#bdb6a6",
    "brick": "#8d4336",
    "glass": "#23343e",
    "porch_deck": "#7a6f62",
    "floor": "#826040",
    "plaster": "#ede8dc",
    "timber": "#5e3e25",
    "brass": "#c8a045",
    "dark": "#1b1d1f",
}

# Main house body: 8.60 m wide (-4.80 .. +3.80) x 12.20 m deep (-6.80 .. +5.40)
BW, BE = -4.80, 3.80
BN, BS = -6.80, 5.40
T = 0.24

FLOOR_Y = 0.72                     # 4 risers x 0.18 m
FLOOR2_Y = 3.92
EAVE_Y = 7.12
RIDGE_Y = 10.75

# Round SE corner turret centered at (3.45, 4.95), radius 1.85 m
TUR_X, TUR_Z, TUR_R = 3.45, 4.95, 1.85

# Wrap-around porch bounds (wraps front +Z to +7.40 and east +X to +5.75)
PORCH_S = 7.40                     # + 1.05 m steps = +8.45 m (~17 m total!)
PORCH_E = 5.75
PORCH_N_EAST = -0.40               # East porch wraps back to z = -0.40


def _siding_lines(b, m, along, face_pos, sgn, a, b_end, y0, y1, gaps=(), step=0.28):
    """Horizontal clapboard shadow lines broken cleanly at every window and doorway."""
    y = y0 + step
    while y < y1 - 0.08:
        for p0, p1, yy0, yy1 in wall_pieces(a, b_end, y - 0.02, y + 0.02, gaps):
            if p1 - p0 < 0.06:
                continue
            mid = (p0 + p1) / 2
            if along == "x":
                b.box((mid, y, face_pos + sgn * 0.014), (p1 - p0, 0.028, 0.024), m["siding_line"])
            else:
                b.box((face_pos + sgn * 0.014, y, mid), (0.024, 0.028, p1 - p0), m["siding_line"])
        y += step


def _vic_win(b, m, along, face_pos, sgn, mid, w, y0, y1, solid_glass=True):
    """Tall narrow Victorian double-hung window with crisp `trim` casing, sill, and hood."""
    yc, h = (y0 + y1) / 2, y1 - y0
    if along == "x":
        b.box((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.05), m["glass"])
        if solid_glass:
            b.hit((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.12))
        b.box((mid, y0 - 0.05, face_pos + sgn * 0.05), (w + 0.24, 0.10, 0.14), m["trim"])
        b.box((mid, y1 + 0.08, face_pos + sgn * 0.05), (w + 0.28, 0.16, 0.14), m["trim"])
        for dx in (-w / 2 - 0.05, w / 2 + 0.05):
            b.box((mid + dx, yc, face_pos + sgn * 0.03), (0.10, h + 0.06, 0.07), m["trim"])
        b.box((mid, yc, face_pos - sgn * 0.04), (w, 0.05, 0.05), m["trim"])
    else:
        b.box((face_pos - sgn * (T / 2), yc, mid), (0.05, h, w), m["glass"])
        if solid_glass:
            b.hit((face_pos - sgn * (T / 2), yc, mid), (0.12, h, w))
        b.box((face_pos + sgn * 0.05, y0 - 0.05, mid), (0.14, 0.10, w + 0.24), m["trim"])
        b.box((face_pos + sgn * 0.05, y1 + 0.08, mid), (0.14, 0.16, w + 0.28), m["trim"])
        for dz in (-w / 2 - 0.05, w / 2 + 0.05):
            b.box((face_pos + sgn * 0.03, yc, mid + dz), (0.07, h + 0.06, 0.10), m["trim"])
        b.box((face_pos - sgn * 0.04, yc, mid), (0.05, 0.05, w), m["trim"])


def _porch_col(b, m, x, z, y0, y1):
    """Turned Victorian porch column in `trim` with pedestal base and decorative eaves brackets."""
    b.box((x, y0 + 0.18, z), (0.24, 0.36, 0.24), m["trim"], solid=True)
    b.seen.lathe((x, -z), [(y0 + 0.36, 0.095), (y0 + 0.52, 0.075), (y1 - 0.30, 0.070), (y1 - 0.18, 0.095)], 8, m["trim"])
    b.hit((x, (y0 + y1) / 2, z), (0.20, y1 - y0, 0.20))
    b.box((x, y1 - 0.09, z), (0.26, 0.18, 0.26), m["trim"])


def _railing(b, m, a, b_pt, y_deck):
    """Victorian spindle porch railing (`trim`) between two ground points."""
    x0, z0 = a
    x1, z1 = b_pt
    dist = math.hypot(x1 - x0, z1 - z0)
    b.beam((x0, y_deck + 0.84, z0), (x1, y_deck + 0.84, z1), 0.10, 0.08, m["trim"], solid=True)
    b.beam((x0, y_deck + 0.14, z0), (x1, y_deck + 0.14, z1), 0.08, 0.06, m["trim"])
    n = max(2, int(dist / 0.24))
    for k in range(1, n):
        t = k / n
        px, pz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        b.box((px, y_deck + 0.49, pz), (0.045, 0.68, 0.045), m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "brass") else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_victorian_frame")
    b.first = m["siding"]

    # --- Raised Rusticated Stone Foundation (-0.45 .. +0.72 m) & Interior Hardwood Floor ---
    b.box(((BW + BE) / 2, (FLOOR_Y - 0.45) / 2, (BN + BS) / 2), (BE - BW, FLOOR_Y + 0.45, BS - BN), m["stone"], solid=True)
    b.box(((BW + BE) / 2, FLOOR_Y - 0.04, (BN + BS) / 2), (BE - BW + 0.14, 0.10, BS - BN + 0.14), m["stone_cap"])
    b.box(((BW + BE) / 2, FLOOR_Y + 0.014, (BN + BS) / 2), (BE - BW - 2 * T, 0.028, BS - BN - 2 * T), m["floor"])

    # --- Main House Exterior Walls (Floors 1 & 2, y = 0.72 .. 7.12 m) ---
    # South Front Wall (z = +5.40): open front doorway at x = -1.10 (1.20 x 2.30 m) + tall parlor windows
    s_gaps = [(-1.10, 1.20, FLOOR_Y, FLOOR_Y + 2.30), (-3.25, 1.05, 1.45, 3.25),
              (-3.25, 1.05, 4.60, 6.40), (-1.10, 1.05, 4.60, 6.40)]
    b.wall("x", BS - T / 2, BW, BE, EAVE_Y, m["siding"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    _siding_lines(b, m, "x", BS, 1, BW, BE, FLOOR_Y, EAVE_Y, gaps=s_gaps)
    for ux, wy0, wy1 in ((-3.25, 1.45, 3.25), (-3.25, 4.60, 6.40), (-1.10, 4.60, 6.40)):
        _vic_win(b, m, "x", BS, 1, ux, 1.05, wy0, wy1)
    # Front doorway `trim` casing + swung-in Victorian burgundy `door` leaf folded inside!
    b.box((-1.10, FLOOR_Y + 2.38, BS + 0.05), (1.46, 0.16, 0.14), m["trim"])
    for dx in (-1.75, -0.45):
        b.box((dx, FLOOR_Y + 1.15, BS + 0.03), (0.12, 2.32, 0.08), m["trim"])
    b.box((-1.62, FLOOR_Y + 1.14, BS - T - 0.56), (0.06, 2.26, 1.06), m["door"])

    # West Wall (x = -4.80): open wall cut for projecting 2-storey bay window (-1.50 .. +1.90) + rear windows
    w_gaps = [(-4.40, 1.00, 1.45, 3.15), (-4.40, 1.00, 4.60, 6.30),
              (0.20, 3.20, FLOOR_Y, FLOOR2_Y - 0.20), (0.20, 3.20, 4.55, 6.35)]
    b.wall("z", BW + T / 2, BN, BS, EAVE_Y, m["siding"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    _siding_lines(b, m, "z", BW, -1, BN, BS, FLOOR_Y, EAVE_Y, gaps=w_gaps)
    _vic_win(b, m, "z", BW, -1, -4.40, 1.00, 1.45, 3.15)
    _vic_win(b, m, "z", BW, -1, -4.40, 1.00, 4.60, 6.30)

    # Projecting Two-Storey West Bay Window (x = -5.95 .. -4.80, z = -1.50 .. +1.90, y = 0.72 .. 6.85 m!)
    BAY_X = -5.95
    BAY_Z0, BAY_Z1 = -1.50, 1.90
    b.box(((BAY_X + BW) / 2, (FLOOR_Y - 0.45) / 2, 0.20), (BW - BAY_X, FLOOR_Y + 0.45, BAY_Z1 - BAY_Z0), m["stone"], solid=True)
    b.box(((BAY_X + BW) / 2, FLOOR_Y + 0.014, 0.20), (BW - BAY_X, 0.028, BAY_Z1 - BAY_Z0 - 0.36), m["floor"])
    bay_w_gaps = [(0.20, 1.35, 1.40, 3.20), (0.20, 1.35, 4.60, 6.35)]
    b.wall("z", BAY_X + 0.11, BAY_Z0, BAY_Z1, 6.85, m["siding"], gaps=bay_w_gaps, thick=0.22, bottom=FLOOR_Y)
    _siding_lines(b, m, "z", BAY_X, -1, BAY_Z0, BAY_Z1, FLOOR_Y, 6.85, gaps=bay_w_gaps)
    _vic_win(b, m, "z", BAY_X, -1, 0.20, 1.35, 1.40, 3.20)
    _vic_win(b, m, "z", BAY_X, -1, 0.20, 1.35, 4.60, 6.35)
    for sgn, bz in ((-1, BAY_Z0), (1, BAY_Z1)):
        b.wall("x", bz - sgn * 0.11, BAY_X, BW, 6.85, m["siding"],
               gaps=[(-5.38, 0.68, 1.45, 3.15), (-5.38, 0.68, 4.60, 6.30)], thick=0.22, bottom=FLOOR_Y)
        _vic_win(b, m, "x", bz, sgn, -5.38, 0.68, 1.45, 3.15)
        _vic_win(b, m, "x", bz, sgn, -5.38, 0.68, 4.60, 6.30)
    # Bay window trim band & pitched shed `roof` cap
    b.box(((BAY_X + BW) / 2 - 0.05, 3.92, 0.20), (BW - BAY_X + 0.14, 0.16, BAY_Z1 - BAY_Z0 + 0.14), m["trim"])
    b.slab([(BAY_X - 0.18, BAY_Z1 + 0.16), (BW, BAY_Z1 + 0.16), (BW, BAY_Z0 - 0.16), (BAY_X - 0.18, BAY_Z0 - 0.16)],
           6.82, 6.82, m["roof"], solid=True,
           top_y=[6.96, 7.50, 7.50, 6.96], bottom_y=[6.82, 7.36, 7.36, 6.82])

    # East Wall (x = +3.80): windows along east wrap-around porch and rear side
    e_gaps = [(1.10, 1.05, 1.45, 3.25), (-2.60, 1.05, 1.45, 3.25), (-5.20, 1.00, 1.45, 3.15),
              (1.10, 1.05, 4.60, 6.40), (-2.60, 1.05, 4.60, 6.40), (-5.20, 1.00, 4.60, 6.30)]
    b.wall("z", BE - T / 2, BN, BS, EAVE_Y, m["siding"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    _siding_lines(b, m, "z", BE, 1, BN, BS, FLOOR_Y, EAVE_Y, gaps=e_gaps)
    for uz, uw, wy0, wy1 in ((1.10, 1.05, 1.45, 3.25), (-2.60, 1.05, 1.45, 3.25), (-5.20, 1.00, 1.45, 3.15),
                             (1.10, 1.05, 4.60, 6.40), (-2.60, 1.05, 4.60, 6.40), (-5.20, 1.00, 4.60, 6.30)):
        _vic_win(b, m, "z", BE, 1, uz, uw, wy0, wy1)

    # North Rear Wall (z = -6.80): open walk-in back door at x = +1.10 (1.05 x 2.20 m) + rear windows
    n_gaps = [(1.10, 1.05, FLOOR_Y, FLOOR_Y + 2.20), (-2.40, 1.20, 1.60, 3.15),
              (-2.40, 1.05, 4.60, 6.35), (1.10, 1.05, 4.60, 6.35)]
    b.wall("x", BN + T / 2, BW, BE, EAVE_Y, m["siding"], gaps=n_gaps, thick=T, bottom=FLOOR_Y)
    _siding_lines(b, m, "x", BN, -1, BW, BE, FLOOR_Y, EAVE_Y, gaps=n_gaps)
    for ux, uw, wy0, wy1 in ((-2.40, 1.20, 1.60, 3.15), (-2.40, 1.05, 4.60, 6.35), (1.10, 1.05, 4.60, 6.35)):
        _vic_win(b, m, "x", BN, -1, ux, uw, wy0, wy1)
    b.box((1.10, FLOOR_Y + 2.28, BN - 0.05), (1.30, 0.14, 0.12), m["trim"])
    b.box((1.56, FLOOR_Y + 1.08, BN + T + 0.50), (0.06, 2.16, 0.96), m["door"])

    # Corner trim boards & floor-2 belt course (`trim`)
    for cx in (BW, BE):
        for cz in (BN, BS):
            b.box((cx, (FLOOR_Y + EAVE_Y) / 2, cz), (0.16, EAVE_Y - FLOOR_Y, 0.16), m["trim"])
    b.box(((BW + BE) / 2, EAVE_Y - 0.12, (BN + BS) / 2), (BE - BW + 0.24, 0.22, BS - BN + 0.24), m["trim"])

    # --- Signature Round SE Corner Turret (2.5 storeys + steep conical witch's-hat `roof` spire!) ---
    b.seen.lathe((TUR_X, -TUR_Z), [(-0.45, TUR_R + 0.08), (FLOOR_Y, TUR_R + 0.08)], 16, m["stone"])
    b.solid.lathe((TUR_X, -TUR_Z), [(-0.45, TUR_R + 0.08), (8.30, TUR_R + 0.08), (12.50, 0.0)], 12, b.first)
    # Round `siding` turret drum rising cleanly to y = 8.20 m with `trim` belt & cornice rings
    b.seen.lathe((TUR_X, -TUR_Z), [(FLOOR_Y, TUR_R), (3.85, TUR_R), (4.05, TUR_R + 0.08),
                                   (4.10, TUR_R), (8.05, TUR_R), (8.32, TUR_R + 0.18)],
                 16, [m["siding"], m["trim"], m["siding"], m["siding"], m["trim"]])
    # Curved wrap-around Victorian windows on turret floors 1 & 2 (facing S, SE, E)
    for ang_deg in (-15, 30, 75, 120):
        rad = math.radians(ang_deg)
        wx = TUR_X + math.cos(rad) * (TUR_R + 0.02)
        wz = TUR_Z + math.sin(rad) * (TUR_R + 0.02)
        # Small oriented trim-framed glass panels hugging the turret drum
        for wy in (2.35, 5.55):
            # Tangent along circle
            tx, tz = -math.sin(rad), math.cos(rad)
            nx, nz = math.cos(rad), math.sin(rad)
            hw, hh = 0.42, 0.85
            p0 = (wx - tx * hw, wz - tz * hw)
            p1 = (wx + tx * hw, wz + tz * hw)
            p2 = (p1[0] - nx * 0.08, p1[1] - nz * 0.08)
            p3 = (p0[0] - nx * 0.08, p0[1] - nz * 0.08)
            b.slab([p0, p1, p2, p3], wy - hh, wy + hh, m["glass"])
            # Trim sill & lintel
            s0 = (wx - tx * (hw + 0.08) + nx * 0.05, wz - tz * (hw + 0.08) + nz * 0.05)
            s1 = (wx + tx * (hw + 0.08) + nx * 0.05, wz + tz * (hw + 0.08) + nz * 0.05)
            s2 = (s1[0] - nx * 0.10, s1[1] - nz * 0.10)
            s3 = (s0[0] - nx * 0.10, s0[1] - nz * 0.10)
            b.slab([s0, s1, s2, s3], wy - hh - 0.10, wy - hh, m["trim"])
            b.slab([s0, s1, s2, s3], wy + hh, wy + hh + 0.12, m["trim"])
    # Steep Conical Witch's-Hat Turret Spire (`roof` role!) + brass spire finial (y = 8.30 .. 12.60 m)
    b.seen.lathe((TUR_X, -TUR_Z),
                 [(8.25, TUR_R + 0.42), (8.65, TUR_R + 0.12), (10.40, 1.05), (12.20, 0.12), (12.60, 0.0)],
                 16, m["roof"])
    b.seen.lathe((TUR_X, -TUR_Z), [(12.25, 0.14), (12.48, 0.16), (12.65, 0.05), (13.10, 0.0)], 8, m["brass"])

    # --- Deep Wrap-Around Victorian Porch (Front +Z to +7.40 & East +X to +5.75!) ---
    # Porch stone skirt & fixed-colour `porch_deck` floor (L-shaped around the front & east!)
    b.box((0.40, (FLOOR_Y - 0.45) / 2, (BS + PORCH_S) / 2), (10.70, FLOOR_Y + 0.45, PORCH_S - BS), m["stone"], solid=True)
    b.box((0.40, FLOOR_Y - 0.02, (BS + PORCH_S) / 2), (10.80, 0.08, PORCH_S - BS + 0.10), m["porch_deck"], solid=True)
    b.box(((BE + PORCH_E) / 2, (FLOOR_Y - 0.45) / 2, (PORCH_N_EAST + BS) / 2),
          (PORCH_E - BE, FLOOR_Y + 0.45, BS - PORCH_N_EAST), m["stone"], solid=True)
    b.box(((BE + PORCH_E) / 2, FLOOR_Y - 0.02, (PORCH_N_EAST + BS) / 2),
          (PORCH_E - BE + 0.10, 0.08, BS - PORCH_N_EAST + 0.10), m["porch_deck"], solid=True)
    # 4 walkable front porch steps at x = -1.10 (z = 7.40 .. 8.44 -> total depth ~17.0 m!)
    for k in range(4):
        st = FLOOR_Y - k * 0.18
        b.box((-1.10, st / 2, PORCH_S + k * 0.26 + 0.13), (2.20, st, 0.26), m["porch_deck"], solid=True)
    for sx in (-2.26, 0.06):
        b.box((sx, 0.44, PORCH_S + 0.52), (0.18, 0.88, 1.04), m["trim"], solid=True)
    # Turned porch columns (`trim`) around the front and east perimeter
    porch_cols = [(-4.75, PORCH_S - 0.16), (-2.25, PORCH_S - 0.16), (0.05, PORCH_S - 0.16),
                  (2.85, PORCH_S - 0.16), (PORCH_E - 0.16, PORCH_S - 0.16),
                  (PORCH_E - 0.16, 4.60), (PORCH_E - 0.16, 2.10), (PORCH_E - 0.16, PORCH_N_EAST + 0.16)]
    for cx, cz in porch_cols:
        _porch_col(b, m, cx, cz, FLOOR_Y, 3.62)
    # Victorian spindle porch railings (`trim`) — open at the front stair entry (-2.25 .. +0.05)!
    _railing(b, m, (-4.75, PORCH_S - 0.16), (-2.25, PORCH_S - 0.16), FLOOR_Y)
    _railing(b, m, (-4.75, BS), (-4.75, PORCH_S - 0.16), FLOOR_Y)
    _railing(b, m, (0.05, PORCH_S - 0.16), (PORCH_E - 0.16, PORCH_S - 0.16), FLOOR_Y)
    _railing(b, m, (PORCH_E - 0.16, PORCH_S - 0.16), (PORCH_E - 0.16, PORCH_N_EAST + 0.16), FLOOR_Y)
    _railing(b, m, (BE, PORCH_N_EAST + 0.16), (PORCH_E - 0.16, PORCH_N_EAST + 0.16), FLOOR_Y)
    # Wrapping porch fascia beam (`trim`) & sloped wrap-around porch `roof` (L-shaped, below floor-2 sills!)
    b.box((0.40, 3.68, PORCH_S - 0.16), (10.75, 0.24, 0.20), m["trim"])
    b.box((PORCH_E - 0.16, 3.68, (PORCH_N_EAST + PORCH_S) / 2), (0.20, 0.24, PORCH_S - PORCH_N_EAST), m["trim"])
    # Mitered hipped wrap-around porch `roof` meeting cleanly along the 45-deg SE corner hip crease!
    b.slab([(-5.05, PORCH_S + 0.22), (PORCH_E + 0.22, PORCH_S + 0.22), (BE, BS), (-5.05, BS)],
           3.72, 3.72, m["roof"], solid=True,
           top_y=[3.88, 3.88, 4.42, 4.42], bottom_y=[3.72, 3.72, 4.26, 4.26])
    b.slab([(BE, BS), (PORCH_E + 0.22, PORCH_S + 0.22), (PORCH_E + 0.22, PORCH_N_EAST - 0.22), (BE, PORCH_N_EAST - 0.22)],
           3.72, 3.72, m["roof"], solid=True,
           top_y=[4.42, 3.88, 3.88, 4.42], bottom_y=[4.26, 3.72, 3.72, 4.26])

    # --- Rear Back Stoop, Steps & Small Hood Roof (-Z = -8.35 .. -6.80) ---
    b.box((1.10, (FLOOR_Y - 0.45) / 2, BN - 0.70), (2.40, FLOOR_Y + 0.45, 1.40), m["stone"], solid=True)
    b.box((1.10, FLOOR_Y - 0.02, BN - 0.70), (2.48, 0.08, 1.46), m["porch_deck"], solid=True)
    for k in range(4):
        st = FLOOR_Y - k * 0.18
        b.box((1.10, st / 2, BN - 1.40 - k * 0.24 - 0.12), (1.60, st, 0.24), m["porch_deck"], solid=True)
    for px in (0.05, 2.15):
        _porch_col(b, m, px, BN - 1.28, FLOOR_Y, 3.25)
    b.slab([(-0.15, BN), (2.35, BN), (2.35, BN - 1.55), (-0.15, BN - 1.55)],
           3.26, 3.26, m["roof"], solid=True,
           top_y=[3.82, 3.82, 3.38, 3.38], bottom_y=[3.68, 3.68, 3.24, 3.24])

    # --- Steep Cross-Gabled 2.5-Storey Victorian `roof`, Front Attic Gable & Tall Brick Chimney ---
    # Main steep N-S gable roof (y = 7.12 .. 10.75 m)
    b.gable(((BW + BE) / 2, EAVE_Y, (BN + BS) / 2), (BE - BW + 0.90, BS - BN + 0.90),
            RIDGE_Y - EAVE_Y, m["roof"], ridge="z", ends=m["siding"])
    # Intersecting E-W cross gable over the west bay wing & east side
    b.gable(((BW + BE) / 2, EAVE_Y, 0.20), (BE - BW + 1.10, 6.20),
            3.35, m["roof"], ridge="x", ends=m["siding"])
    # Front attic paired windows proud of the South gable triangle face (z = BS + 0.45)
    for ax in (-1.10, -0.15):
        b.box((ax, 8.35, BS + 0.48), (0.72, 1.40, 0.06), m["glass"])
        b.box((ax, 7.60, BS + 0.51), (0.94, 0.10, 0.12), m["trim"])
        b.box((ax, 9.12, BS + 0.51), (0.96, 0.14, 0.12), m["trim"])
        for dx in (-0.41, 0.41):
            b.box((ax + dx, 8.35, BS + 0.50), (0.10, 1.44, 0.08), m["trim"])
        b.box((ax, 8.35, BS + 0.51), (0.72, 0.06, 0.05), m["trim"])
    # Tall corbelled red-brick Victorian chimney rising through the west roof slope
    b.box((-2.85, 9.60, -2.40), (0.96, 5.20, 0.96), m["brick"], solid=True)
    b.box((-2.85, 12.10, -2.40), (1.14, 0.22, 1.14), m["brick"])
    b.box((-2.85, 12.26, -2.40), (1.06, 0.10, 1.06), m["stone_cap"])

    # --- Walkable Ground-Floor Victorian Parlor Interior ---
    b.box(((BW + BE) / 2, FLOOR2_Y - 0.14, (BN + BS) / 2), (BE - BW - 2 * T, 0.28, BS - BN - 2 * T), m["plaster"], solid=True)
    # Interior parlor partition with wide 2.00 m open archway between front parlor & rear dining/kitchen
    b.wall("x", -1.60, BW + T, BE - T, FLOOR2_Y - 0.28, m["plaster"],
           gaps=[(0.60, 2.00, FLOOR_Y, FLOOR_Y + 2.40)], thick=0.18, bottom=FLOOR_Y)
    # Fixed-colour brick & timber fireplace hearth against west interior wall (NEVER `trim`!)
    b.box((BW + T + 0.26, FLOOR_Y + 0.95, 3.20), (0.52, 1.90, 1.80), m["brick"], solid=True)
    b.box((BW + T + 0.34, FLOOR_Y + 1.48, 3.20), (0.64, 0.12, 2.04), m["timber"])
    b.box((BW + T + 0.48, FLOOR_Y + 0.56, 3.20), (0.14, 0.95, 0.95), m["dark"])

    notes = (
        "Midwest kit 2.5-storey Queen Anne Victorian frame house (12.0 x 17.0 m footprint; main ridge "
        "10.75 m, turret finial 13.10 m). Clapboard `siding` with `siding_line` courses broken cleanly "
        "at openings, rusticated stone foundation, round SE corner turret with steep conical `roof` "
        "spire, deep wrap-around front and east porch with turned `trim` columns and spindle railings, "
        "projecting two-storey west bay window, steep cross-gabled `roof`, corbelled brick chimney, "
        "open walk-in front (1.20 x 2.30 m) and rear (1.05 x 2.20 m) doorways with swung-in `door` "
        "leaves, and walkable parlor interior. Game-painted roles: `siding`, `siding_line`, `roof`, "
        "`trim`, `door`. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_victorian_frame", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_victorian_frame", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0, 5.5, 0.0)))


if __name__ == "__main__":
    build()
