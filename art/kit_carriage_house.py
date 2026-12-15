"""Midwest Kit: 1.5-storey Victorian carriage house (7.00 x 8.00 m), wide open alley doors
and hayloft door above with hoist beam, standing behind the Victorian quarter's houses.

Run with:  python3 art/build.py kit_carriage_house
Writes mods/base/models/kit_carriage_house.glb and art/data/kit_carriage_house.json.

A 1890s Midwest Victorian backyard carriage house / stable converted to a garage:
  * Footprint: 7.00 m wide along X (-3.50 .. +3.50) by 8.00 m deep along Z (-4.00 .. +4.00)
    on a concrete foundation slab with a sloped alley apron.
  * One and a half storeys in clapboard `siding`/`siding_line` (eaves 3.60 m, steep Victorian
    front-gable `roof` ridge 6.55 m, crowned by a louvered ridge cupola at 7.90 m).
  * Alley front (+Z): wide open 3.00 x 2.55 m carriage doorway flanked by two swung-open
    X-braced wooden `door` leaves on black iron strap hinges; directly above in the gable peak
    stands a double hayloft `door` (1.35 x 1.50 m) beneath a projecting timber hoist beam.
  * House-yard rear (-Z): open walk-in side/yard doorway (0.95 x 2.15 m, swung-in `door` leaf)
    and 6-pane window. Walkable concrete bay interior with timber loft deck, wall ladder, and
    rear workbench.
  * Game-painted roles: `siding`, `siding_line`, `roof`, `trim`, `door`.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (alley front faces +Z).
Zero on ground at the centre of the 7.00 x 8.00 m footprint.
"""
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
    # Fixed masonry / glazing / interior roles
    "concrete": "#929088",
    "stone": "#9c9689",
    "glass": "#23343e",
    "iron": "#282b2e",
    "timber": "#6d4c2f",
    "brass": "#c8a045",
    "dark": "#1b1d1f",
}

WX, WZ = 7.00, 8.00
W, E = -WX / 2, WX / 2             # -3.50 .. +3.50
N, S = -WZ / 2, WZ / 2             # -4.00 .. +4.00
T = 0.22

FLOOR_Y = 0.08
LOFT_Y = 3.15
EAVE_Y = 3.60
RIDGE_Y = 6.55


def _siding_lines(b, m, along, face_pos, sgn, a, b_end, y0, y1, gaps=(), step=0.26):
    y = y0 + step
    while y < y1 - 0.08:
        for p0, p1, yy0, yy1 in wall_pieces(a, b_end, y - 0.02, y + 0.02, gaps):
            if p1 - p0 < 0.05:
                continue
            mid = (p0 + p1) / 2
            if along == "x":
                b.box((mid, y, face_pos + sgn * 0.013), (p1 - p0, 0.026, 0.022), m["siding_line"])
            else:
                b.box((face_pos + sgn * 0.013, y, mid), (0.022, 0.026, p1 - p0), m["siding_line"])
        y += step


def _window(b, m, along, face_pos, sgn, mid, w, y0, y1):
    yc, h = (y0 + y1) / 2, y1 - y0
    if along == "x":
        b.box((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.05), m["glass"])
        b.hit((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.12))
        b.box((mid, y0 - 0.04, face_pos + sgn * 0.05), (w + 0.22, 0.09, 0.13), m["trim"])
        b.box((mid, y1 + 0.06, face_pos + sgn * 0.05), (w + 0.24, 0.12, 0.13), m["trim"])
        for dx in (-w / 2 - 0.045, w / 2 + 0.045):
            b.box((mid + dx, yc, face_pos + sgn * 0.03), (0.09, h + 0.04, 0.06), m["trim"])
        b.box((mid, yc, face_pos - sgn * 0.04), (w, 0.045, 0.04), m["trim"])
        b.box((mid, yc, face_pos - sgn * 0.04), (0.045, h, 0.04), m["trim"])
    else:
        b.box((face_pos - sgn * (T / 2), yc, mid), (0.05, h, w), m["glass"])
        b.hit((face_pos - sgn * (T / 2), yc, mid), (0.12, h, w))
        b.box((face_pos + sgn * 0.05, y0 - 0.04, mid), (0.13, 0.09, w + 0.22), m["trim"])
        b.box((face_pos + sgn * 0.05, y1 + 0.06, mid), (0.13, 0.12, w + 0.24), m["trim"])
        for dz in (-w / 2 - 0.045, w / 2 + 0.045):
            b.box((face_pos + sgn * 0.03, yc, mid + dz), (0.06, h + 0.04, 0.09), m["trim"])
        b.box((face_pos - sgn * 0.04, yc, mid), (0.04, 0.045, w), m["trim"])
        b.box((face_pos - sgn * 0.04, yc, mid), (0.04, h, 0.045), m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "brass") else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_carriage_house")
    b.first = m["siding"]

    # --- Concrete Floor Slab (-0.40 .. +0.08 m) & Sloped Alley Entry Apron ---
    b.box((0.0, (FLOOR_Y - 0.40) / 2, 0.0), (WX, FLOOR_Y + 0.40, WZ), m["concrete"], solid=True)
    b.slab([(-1.90, S + 0.70), (1.90, S + 0.70), (1.90, S), (-1.90, S)],
           -0.12, -0.12, m["concrete"], solid=True,
           top_y=[0.01, 0.01, FLOOR_Y, FLOOR_Y], bottom_y=[-0.12, -0.12, -0.12, -0.12])
    # Low stone foundation water-table kerb on sides & rear (broken at open doorways!)
    for xf in (W + 0.04, E - 0.04):
        b.box((xf, 0.22, 0.0), (0.12, 0.36, WZ + 0.04), m["stone"])

    # --- Alley Front Wall (+Z = +4.00): Wide Open 3.00 x 2.55 m Carriage Doorway ---
    s_gaps = [(0.0, 3.00, FLOOR_Y, FLOOR_Y + 2.55)]
    b.wall("x", S - T / 2, W, E, EAVE_Y, m["siding"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    _siding_lines(b, m, "x", S, 1, W, E, FLOOR_Y, EAVE_Y, gaps=s_gaps)
    # Trim jambs & header framing the wide open alley carriage bay
    b.box((0.0, FLOOR_Y + 2.63, S + 0.04), (3.28, 0.16, 0.14), m["trim"])
    for dx in (-1.56, 1.56):
        b.box((dx, FLOOR_Y + 1.28, S + 0.03), (0.12, 2.56, 0.08), m["trim"])
    # Swung-open X-braced carriage `door` leaves folded cleanly back against the flanking walls!
    for sgn in (-1, 1):
        cx = sgn * 2.34
        b.box((cx, FLOOR_Y + 1.27, S + 0.07), (1.46, 2.50, 0.07), m["door"])
        b.box((cx, FLOOR_Y + 1.27, S + 0.11), (1.46, 0.09, 0.04), m["trim"])
        b.beam((cx - 0.66, FLOOR_Y + 0.12, S + 0.11), (cx + 0.66, FLOOR_Y + 1.24, S + 0.11), 0.07, 0.04, m["trim"])
        b.beam((cx - 0.66, FLOOR_Y + 1.24, S + 0.11), (cx + 0.66, FLOOR_Y + 0.12, S + 0.11), 0.07, 0.04, m["trim"])
        # Black iron strap hinges anchoring each carriage door leaf
        for hy in (FLOOR_Y + 0.55, FLOOR_Y + 2.05):
            b.box((sgn * 1.85, hy, S + 0.12), (0.62, 0.07, 0.04), m["iron"])
    # Brass carriage coach lamp above the doorway
    b.box((0.0, FLOOR_Y + 2.95, S + 0.12), (0.20, 0.34, 0.18), m["iron"])
    b.box((0.0, FLOOR_Y + 2.94, S + 0.15), (0.14, 0.22, 0.14), m["brass"])

    # --- House-Yard Rear Wall (-Z = -4.00): Open Walk-In Yard Doorway + 6-Pane Window ---
    n_gaps = [(-1.60, 0.96, FLOOR_Y, FLOOR_Y + 2.15), (1.35, 1.00, 1.15, 2.40)]
    b.wall("x", N + T / 2, W, E, EAVE_Y, m["siding"], gaps=n_gaps, thick=T, bottom=FLOOR_Y)
    _siding_lines(b, m, "x", N, -1, W, E, FLOOR_Y, EAVE_Y, gaps=n_gaps)
    _window(b, m, "x", N, -1, 1.35, 1.00, 1.15, 2.40)
    b.box((-1.60, FLOOR_Y + 2.22, N - 0.04), (1.20, 0.14, 0.12), m["trim"])
    # Swung-in rear yard `door` leaf folded flat against interior west-rear wall (clear of car bay!)
    b.box((-2.04, FLOOR_Y + 1.06, N + T + 0.48), (0.06, 2.10, 0.90), m["door"])

    # --- East (+3.50) & West (-3.50) Side Walls: Twin 6-Pane Carriage Windows Each ---
    side_gaps = [(-1.75, 1.00, 1.15, 2.40), (1.75, 1.00, 1.15, 2.40)]
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, S, EAVE_Y, m["siding"], gaps=side_gaps, thick=T, bottom=FLOOR_Y)
        _siding_lines(b, m, "z", xf, sgn, N, S, FLOOR_Y, EAVE_Y, gaps=side_gaps)
        for uz in (-1.75, 1.75):
            _window(b, m, "z", xf, sgn, uz, 1.00, 1.15, 2.40)

    # Corner boards & eave frieze (`trim`)
    for cx in (W, E):
        for cz in (N, S):
            b.box((cx, (FLOOR_Y + EAVE_Y) / 2, cz), (0.14, EAVE_Y - FLOOR_Y, 0.14), m["trim"])
    b.box((0.0, EAVE_Y - 0.08, 0.0), (WX + 0.16, 0.16, WZ + 0.16), m["trim"])

    # --- Steep 1.5-Storey Front-Gable Victorian `roof` (3.60 .. 6.55 m), Loft Door & Hoist Beam ---
    # Solid gable end walls at z = S - T/2 & z = N + T/2, topped by overhanging `roof` planes
    b.gable((0.0, EAVE_Y, 0.0), (WX, WZ - 0.04), RIDGE_Y - EAVE_Y - 0.08, m["siding"], ridge="z", ends=m["siding"])
    # Overhanging `roof` roof slopes (0.38 m eaves on sides & gables!)
    slope_y_eave = EAVE_Y - 0.16
    b.slab([(-WX / 2 - 0.38, S + 0.36), (0.0, S + 0.36), (0.0, N - 0.36), (-WX / 2 - 0.38, N - 0.36)],
           slope_y_eave, slope_y_eave, m["roof"], solid=True,
           top_y=[slope_y_eave + 0.16, RIDGE_Y + 0.14, RIDGE_Y + 0.14, slope_y_eave + 0.16],
           bottom_y=[slope_y_eave, RIDGE_Y - 0.02, RIDGE_Y - 0.02, slope_y_eave])
    b.slab([(0.0, S + 0.36), (WX / 2 + 0.38, S + 0.36), (WX / 2 + 0.38, N - 0.36), (0.0, N - 0.36)],
           slope_y_eave, slope_y_eave, m["roof"], solid=True,
           top_y=[RIDGE_Y + 0.14, slope_y_eave + 0.16, slope_y_eave + 0.16, RIDGE_Y + 0.14],
           bottom_y=[RIDGE_Y - 0.02, slope_y_eave, slope_y_eave, RIDGE_Y - 0.02])

    # Prominent Double Hayloft Door (`door`) in the Front Alley Gable Peak (y = 3.72 .. 5.22 m!)
    b.box((0.0, 4.47, S + 0.05), (1.36, 1.50, 0.08), m["door"])
    b.box((0.0, 4.47, S + 0.09), (0.06, 1.50, 0.04), m["trim"])       # double door center seam
    b.box((0.0, 3.68, S + 0.08), (1.58, 0.11, 0.14), m["trim"])       # loft door sill
    b.box((0.0, 5.28, S + 0.08), (1.60, 0.14, 0.14), m["trim"])       # loft door header
    for dx in (-0.74, 0.74):
        b.box((dx, 4.47, S + 0.07), (0.11, 1.54, 0.09), m["trim"])
    for sgn in (-1, 1):
        for hy in (4.05, 4.90):
            b.box((sgn * 0.44, hy, S + 0.10), (0.48, 0.06, 0.04), m["iron"])
    # Projecting timber hay-hoist beam & iron pulley under the gable apex!
    b.box((0.0, 5.64, S + 0.38), (0.16, 0.18, 0.96), m["timber"])
    b.box((0.0, 5.44, S + 0.74), (0.10, 0.24, 0.24), m["iron"])

    # Small Rear Attic Gable Window (-Z = -4.00)
    b.box((0.0, 4.55, N - 0.04), (0.86, 1.10, 0.06), m["glass"])
    b.box((0.0, 3.96, N - 0.06), (1.06, 0.10, 0.12), m["trim"])
    b.box((0.0, 5.15, N - 0.06), (1.08, 0.12, 0.12), m["trim"])
    b.box((0.0, 4.55, N - 0.07), (0.86, 0.05, 0.04), m["trim"])
    b.box((0.0, 4.55, N - 0.07), (0.05, 1.10, 0.04), m["trim"])

    # Miniature Louvered Victorian Roof Cupola riding the ridge (y = 6.30 .. 7.90 m)
    b.box((0.0, 6.72, 0.0), (1.28, 0.96, 1.28), m["trim"], solid=True)
    for sgn in (-1, 1):
        b.box((0.0, 6.84, sgn * 0.65), (0.76, 0.56, 0.06), m["iron"])
        b.box((sgn * 0.65, 6.84, 0.0), (0.06, 0.56, 0.76), m["iron"])
    b.seen.prism((0.0, 0.0, 7.20, 1.56, 1.56), (0.0, 0.0, 7.90, 0.10, 0.10), m["roof"])
    b.seen.lathe((0.0, 0.0), [(7.86, 0.08), (8.25, 0.0)], 6, m["brass"])

    # --- Walkable Interior: Timber Loft Floor Deck, Wall Ladder & Rear Tack Workbench ---
    b.box((0.0, LOFT_Y, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["timber"], solid=True)
    # Rear east workbench (clear of the open 3.0 m central carriage bay!)
    b.box((2.10, FLOOR_Y + 0.45, N + T + 0.44), (2.20, 0.90, 0.72), m["timber"], solid=True)
    # Wall-mounted timber loft ladder tucked flat against west interior wall
    for lz in (-1.20, -0.64):
        b.box((W + T + 0.08, (FLOOR_Y + LOFT_Y) / 2, lz), (0.06, LOFT_Y - FLOOR_Y, 0.08), m["timber"])
    for ly in [0.50 + k * 0.36 for k in range(7)]:
        b.box((W + T + 0.10, ly, -0.92), (0.05, 0.05, 0.56), m["timber"])

    notes = (
        "Midwest kit 1.5-storey Victorian backyard carriage house (7.00 x 8.00 m footprint; eaves "
        "3.60 m, ridge 6.55 m, ridge cupola finial 8.25 m). Clapboard `siding`/`siding_line` broken "
        "cleanly at openings, steep front-gable `roof`, wide open alley carriage doorway (3.00 x 2.55 m) "
        "flanked by swung-open X-braced `door` leaves on iron strap hinges, double hayloft `door` above "
        "beneath a projecting timber hoist beam and iron pulley, open rear yard doorway (0.96 x 2.15 m) "
        "with swung-in `door` leaf, walkable concrete interior with loft deck, ladder, and workbench. "
        "Game-painted roles: `siding`, `siding_line`, `roof`, `trim`, `door`. Alley front faces +Z; "
        "zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_carriage_house", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_carriage_house", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 3.6, 0.0)))


if __name__ == "__main__":
    build()
