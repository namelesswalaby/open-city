"""Midwest Kit: backyard garden and lawnmower shed with swung-open Z-braced double doors,
timber ramp, side window, interior shelves, and game-painted house roles.

Run with:  python3 art/build.py kit_shed
Writes mods/base/models/kit_shed.glb and art/data/kit_shed.json.

A classic American Midwest 10x12 ft backyard garden shed (3.0 x 3.8 m footprint, eaves
2.15 m, gable ridge 3.20 m along Z):
  * Game-recolourable roles: `siding`, `siding_line`, `roof`, `trim`, `door` — so the game
    can paint a backyard shed to match or contrast with the house in front of it.
  * Timber floor on concrete deck blocks (-0.30 .. +0.16 m) with a sloped front wooden
    mower ramp, wide open walk-in front doorway (1.36 x 1.96 m) flanked by two swung-open
    Z-braced double `door` leaves on black iron strap hinges, a 4-pane east side window
    with a small planter box, louvered gable vents, and rear interior storage shelves.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (double doors and
ramp face +Z). Zero on ground at grade in the centre of the 3.0 x 3.8 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    # Game-painted kit house roles
    "siding": "#d8ceb8",
    "siding_line": "#bdb29b",
    "roof": "#424649",
    "trim": "#f5f3ec",
    "door": "#7a352b",
    # Fixed-colour materials
    "concrete": "#8e8c85",
    "wood_floor": "#826444",
    "shelf": "#6e5135",
    "glass": "#24333b",
    "iron": "#252729",
    "soil": "#4a3b2c",
    "shrub": "#436d3a",
    "dark": "#1d1f21",
}

WX, WZ = 3.00, 3.80                # classic 10 x 12 ft backyard shed
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.14
FLOOR_Y = 0.16                     # raised on concrete blocks & timber skids
EAVES = 2.18
RISE = 1.02                        # ridge at 3.20 m along Z


def build():
    oc.reset()
    shiny = ("glass",)
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_shed")
    b.first = m["siding"]

    # --- Concrete deck-block foundation skirt (-0.30 .. +0.16 m), plank floor & front mower ramp ---
    b.box((0.0, (FLOOR_Y - 0.30) / 2, 0.0), (WX + 0.06, FLOOR_Y + 0.30, WZ + 0.06), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y - 0.02, 0.0), (WX - 0.04, 0.06, WZ - 0.04), m["wood_floor"], solid=True)
    # Sloped wooden lawnmower ramp outside the double front doors
    b.slab(
        [(-0.78, S), (0.78, S), (0.78, S + 0.65), (-0.78, S + 0.65)],
        -0.08, FLOOR_Y, m["wood_floor"], solid=True,
        bottom_y=[-0.08, -0.08, -0.08, -0.08],
        top_y=[FLOOR_Y, FLOOR_Y, 0.02, 0.02],
    )

    # --- Exterior walls (FLOOR_Y .. EAVES = 2.18 m) ---
    DOOR_W, DOOR_H = 1.36, 1.94    # wide walk-in double shed doorway (+Z)
    f_gaps = [(0.0, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H)]
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], thick=T, bottom=FLOOR_Y)

    # East side wall with cozy 4-pane window & flower box
    WIN_SILL, WIN_HEAD, WIN_W = 1.05, 1.82, 0.78
    e_gaps = [(0.0, WIN_W, WIN_SILL, WIN_HEAD)]
    b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    wyc, wh = (WIN_SILL + WIN_HEAD) / 2, WIN_HEAD - WIN_SILL
    b.box((E - T / 2, wyc, 0.0), (0.04, wh, WIN_W), m["glass"])
    b.hit((E - T / 2, wyc, 0.0), (0.10, wh, WIN_W))
    b.box((E + 0.02, WIN_SILL - 0.035, 0.0), (0.07, 0.07, WIN_W + 0.16), m["trim"])
    b.box((E + 0.02, WIN_HEAD + 0.04, 0.0), (0.07, 0.08, WIN_W + 0.18), m["trim"])
    for sgn in (-1, 1):
        b.box((E + 0.015, wyc, sgn * (WIN_W / 2 + 0.04)), (0.05, wh + 0.04, 0.08), m["trim"])
    b.box((E - 0.01, wyc, 0.0), (0.04, 0.035, WIN_W), m["trim"])
    b.box((E - 0.01, wyc, 0.0), (0.04, wh, 0.035), m["trim"])
    # Small wooden flower box tucked under the east window
    b.box((E + 0.15, WIN_SILL - 0.18, 0.0), (0.24, 0.20, WIN_W + 0.10), m["trim"])
    b.box((E + 0.15, WIN_SILL - 0.08, 0.0), (0.18, 0.03, WIN_W), m["soil"])
    for dz in (-0.22, 0.0, 0.22):
        b.box((E + 0.15, WIN_SILL - 0.01, dz), (0.16, 0.14, 0.16), m["shrub"])

    # Horizontal siding shadow lines (broken at openings) + corner trim boards
    for cy in [FLOOR_Y + 0.32 + 0.30 * k for k in range(6) if FLOOR_Y + 0.32 + 0.30 * k < EAVES - 0.12]:
        for p0, p1, y0, y1 in wall_pieces(W + 0.12, E - 0.12, cy - 0.01, cy + 0.01, f_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, S + 0.008), (p1 - p0, 0.016, 0.010), m["siding_line"])
        b.box((0.0, cy, N - 0.008), (WX - 0.24, 0.016, 0.010), m["siding_line"])
        b.box((W - 0.008, cy, 0.0), (0.010, 0.016, WZ - 0.24), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.12, S - 0.12, cy - 0.01, cy + 0.01, e_gaps):
            if y1 > y0:
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.010, 0.016, p1 - p0), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.055 if sx == W else -0.055), (FLOOR_Y + EAVES) / 2, sz + (0.015 if sz == S else -0.015)),
                  (0.11, EAVES - FLOOR_Y, 0.04), m["trim"])
            b.box((sx + (0.015 if sx == E else -0.015), (FLOOR_Y + EAVES) / 2, sz + (0.055 if sz == N else -0.055)),
                  (0.04, EAVES - FLOOR_Y, 0.11), m["trim"])

    # --- Front double doorway trim + two swung-open Z-braced double shed doors (role `door`) ---
    for sgn in (-1, 1):
        b.box((sgn * (DOOR_W / 2 + 0.05), FLOOR_Y + DOOR_H / 2, S + 0.02), (0.10, DOOR_H, 0.06), m["trim"])
    b.box((0.0, FLOOR_Y + DOOR_H + 0.05, S + 0.02), (DOOR_W + 0.24, 0.10, 0.06), m["trim"])
    # Two door leaves folded cleanly open flat against the outside front wall (clear of doorway!)
    leaf_w = DOOR_W / 2 - 0.02
    for sgn in (-1, 1):
        lx = sgn * (DOOR_W / 2 + leaf_w / 2 + 0.05)
        dz = S + 0.06
        b.box((lx, FLOOR_Y + DOOR_H / 2, dz), (leaf_w, DOOR_H - 0.04, 0.05), m["door"], solid=True)
        # White Z-bracing trim on the open door faces + black iron strap hinges
        tf = dz + 0.03
        b.box((lx, FLOOR_Y + DOOR_H - 0.08, tf), (leaf_w - 0.04, 0.09, 0.025), m["trim"])
        b.box((lx, FLOOR_Y + 0.08, tf), (leaf_w - 0.04, 0.09, 0.025), m["trim"])
        for ex in (-1, 1):
            b.box((lx + ex * (leaf_w / 2 - 0.045), FLOOR_Y + DOOR_H / 2, tf), (0.08, DOOR_H - 0.08, 0.025), m["trim"])
        b.beam((lx - leaf_w / 2 + 0.08, FLOOR_Y + 0.12, tf), (lx + leaf_w / 2 - 0.08, FLOOR_Y + DOOR_H - 0.12, tf),
               0.07, 0.025, m["trim"])
        for hy in (FLOOR_Y + 0.35, FLOOR_Y + DOOR_H - 0.35):
            b.box((sgn * (DOOR_W / 2 + 0.18), hy, tf + 0.015), (0.28, 0.045, 0.02), m["iron"])

    # --- Recessed gable ends + overhanging gable roof (ridge along Z) ---
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="z", ends=m["siding"], solid=True)
    ov_x, ov_z = 0.28, 0.26
    y_tip = EAVES - RISE * (ov_x / (WX / 2))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.11, y_tip + 0.11, y_tip + 0.11, EAVES + RISE + 0.11] if sgn == 1 else \
               [y_tip + 0.11, EAVES + RISE + 0.11, EAVES + RISE + 0.11, y_tip + 0.11]
        b.slab(pts, y_tip, EAVES + RISE + 0.11, m["roof"], solid=True, bottom_y=[t - 0.11 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.12, 0.0), (0.14, 0.08, WZ + 2 * ov_z + 0.04), m["dark"])
    for gz, out in ((S + 0.015, 1), (N - 0.015, -1)):
        b.box((0.0, EAVES + 0.44, gz), (0.38, 0.38, 0.05), m["trim"])
        b.box((0.0, EAVES + 0.44, gz + out * 0.02), (0.24, 0.24, 0.03), m["dark"])

    # --- Interior wooden storage shelves along the back wall ---
    for sy in (FLOOR_Y + 0.72, FLOOR_Y + 1.32):
        b.box((0.0, sy, N + T + 0.24), (WX - 2 * T - 0.08, 0.05, 0.44), m["shelf"], solid=True)
    for sx in (-1.10, 1.10):
        b.box((sx, FLOOR_Y + 0.72, N + T + 0.42), (0.06, 1.44, 0.06), m["shelf"])

    notes = (
        "Midwest kit backyard garden shed (3.0 x 3.8 m footprint, eaves 2.18 m, front-gable "
        "ridge 3.20 m along Z): concrete block skirt (-0.30 .. +0.16 m), plank floor, sloped "
        "wooden front mower ramp, wide open walk-in front doorway (1.36 x 1.94 m) flanked by "
        "two swung-open Z-braced double `door` leaves on iron strap hinges, 4-pane east window "
        "with planter box, and rear interior shelves. Game-painted roles: `siding`, `siding_line`, "
        "`roof`, `trim`, `door`. Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_shed", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shed", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 1.6, 0.1)))


if __name__ == "__main__":
    build()
