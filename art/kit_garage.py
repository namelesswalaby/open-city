"""Midwest Kit: detached one-car backyard garage with open drive-in front doorway, side
walk-in door, rear workbench, and game-painted house roles.

Run with:  python3 art/build.py kit_garage
Writes mods/base/models/kit_garage.glb and art/data/kit_garage.json.

A classic American Midwest detached one-car alley/backyard garage (4.2 x 6.4 m footprint,
eaves 2.75 m, front-facing gable ridge 4.20 m along Z):
  * Game-recolourable roles: `siding`, `siding_line`, `roof`, `trim`, `door` — so the game
    can paint a detached garage to match (or contrast with) the house it stands behind.
  * Poured-concrete slab floor (-0.40 .. +0.08 m) with front apron lip, wide open drive-in
    front garage doorway (2.70 x 2.25 m) with the sectional overhead door panel stowed up
    under the tie beams, an exterior gooseneck lamp over the door, an open west walk-in
    side doorway (1.00 x 2.10 m) with a swung-in painted `door` leaf, two 6-pane side/back
    windows, and a timber workbench along the rear wall.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (drive-in garage
doorway faces +Z). Zero on ground at grade in the centre of the 4.2 x 6.4 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    # Game-painted kit house roles
    "siding": "#e6e1d3",
    "siding_line": "#ccc5b4",
    "roof": "#424649",
    "trim": "#f5f3ec",
    "door": "#4c5c54",
    # Fixed-colour materials
    "concrete": "#8e8d86",
    "concrete_dark": "#6d6c66",
    "glass": "#24333b",
    "workbench": "#755538",
    "iron": "#252729",
    "lamp": "#fff2cc",
    "dark": "#1d1f21",
}

WX, WZ = 4.20, 6.40                # generous one-car detached garage (4.2 x 6.4 m)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20
FLOOR_Y = 0.08                     # low concrete slab so cars roll right in
EAVES = 2.75
RISE = 1.45                        # ridge at 4.20 m along Z


def build():
    oc.reset()
    shiny = ("glass", "lamp")
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_garage")
    b.first = m["siding"]

    # --- Concrete slab foundation (-0.40 .. +0.08 m) + gentle sloped front apron ---
    b.box((0.0, (FLOOR_Y - 0.40) / 2, 0.0), (WX + 0.10, FLOOR_Y + 0.40, WZ + 0.10), m["concrete"], solid=True)
    b.slab(
        [(-1.55, S), (1.55, S), (1.55, S + 0.55), (-1.55, S + 0.55)],
        -0.12, FLOOR_Y, m["concrete_dark"], solid=True,
        bottom_y=[-0.12, -0.12, -0.12, -0.12],
        top_y=[FLOOR_Y, FLOOR_Y, 0.01, 0.01],
    )

    # --- 6-pane garage window helper ---
    def window(axis, at, out, mid, sill=1.15, head=2.12, width=0.96):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.04, face + out * 0.025), (width + 0.18, 0.08, 0.08), m["trim"])
            b.box((mid, head + 0.05, face + out * 0.025), (width + 0.20, 0.10, 0.08), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.045), yc, face + out * 0.01), (0.09, h + 0.04, 0.05), m["trim"])
            b.box((mid, yc, face - out * 0.02), (width, 0.04, 0.04), m["trim"])
            for dx in (-0.16, 0.16):
                b.box((mid + dx, yc, face - out * 0.02), (0.035, h, 0.04), m["trim"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.025, sill - 0.04, mid), (0.08, 0.08, width + 0.18), m["trim"])
            b.box((face + out * 0.025, head + 0.05, mid), (0.08, 0.10, width + 0.20), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.01, yc, mid + sgn * (width / 2 + 0.045)), (0.05, h + 0.04, 0.09), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.04, width), m["trim"])
            for dz in (-0.16, 0.16):
                b.box((face - out * 0.02, yc, mid + dz), (0.04, h, 0.035), m["trim"])

    # --- Exterior walls (FLOOR_Y .. EAVES = 2.75 m) ---
    GD_W, GD_H = 2.72, 2.25        # open one-car drive-in doorway (+Z)
    f_gaps = [(0.0, GD_W, FLOOR_Y, FLOOR_Y + GD_H)]
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    # Trim jambs and header around the drive-in garage doorway + overhead gooseneck light
    for sgn in (-1, 1):
        b.box((sgn * (GD_W / 2 + 0.06), FLOOR_Y + GD_H / 2, S + 0.02), (0.12, GD_H, 0.08), m["trim"])
    b.box((0.0, FLOOR_Y + GD_H + 0.07, S + 0.02), (GD_W + 0.28, 0.14, 0.08), m["trim"])
    b.box((0.0, EAVES - 0.10, S + 0.12), (0.06, 0.06, 0.24), m["iron"])
    b.seen.lathe((0.0, -(S + 0.22)), [(EAVES - 0.24, 0.16), (EAVES - 0.12, 0.06)], 10, m["iron"])
    b.box((0.0, EAVES - 0.25, S + 0.22), (0.10, 0.06, 0.10), m["lamp"])

    # Back wall (-Z = -3.20): one 6-pane window over the interior workbench
    b_gaps = [(0.0, 0.96, 1.15, 2.12)]
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=b_gaps, thick=T, bottom=FLOOR_Y)
    window("x", N + T / 2, -1, 0.0, 1.15, 2.12, 0.96)

    # East side wall (+X): one 6-pane window; West side wall (-X): open walk-in side doorway (1.00 x 2.10 m)
    e_gaps = [(0.0, 0.96, 1.15, 2.12)]
    w_gaps = [(1.15, 1.00, FLOOR_Y, FLOOR_Y + 2.10)]
    b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    window("z", E - T / 2, 1, 0.0, 1.15, 2.12, 0.96)
    b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for sgn in (-1, 1):
        b.box((W - 0.02, FLOOR_Y + 1.05, 1.15 + sgn * 0.55), (0.08, 2.10, 0.10), m["trim"])
    b.box((W - 0.02, FLOOR_Y + 2.16, 1.15), (0.08, 0.12, 1.22), m["trim"])
    # Swung-open side personnel door leaf (role `door`) folded flat against inside west wall, clear of car bay
    b.box((W + T + 0.05, FLOOR_Y + 1.05, 1.15 - 0.96), (0.06, 2.06, 0.88), m["door"])

    # Horizontal siding shadow courses (broken at openings) + vertical corner boards
    for cy in [FLOOR_Y + 0.36 + 0.34 * k for k in range(7) if FLOOR_Y + 0.36 + 0.34 * k < EAVES - 0.15]:
        for p0, p1, y0, y1 in wall_pieces(W + 0.16, E - 0.16, cy - 0.01, cy + 0.01, f_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, S + 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(W + 0.16, E - 0.16, cy - 0.01, cy + 0.01, b_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, N - 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.16, S - 0.16, cy - 0.01, cy + 0.01, e_gaps):
            if y1 > y0:
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.16, S - 0.16, cy - 0.01, cy + 0.01, w_gaps):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.07 if sx == W else -0.07), (FLOOR_Y + EAVES) / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.14, EAVES - FLOOR_Y, 0.05), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), (FLOOR_Y + EAVES) / 2, sz + (0.07 if sz == N else -0.07)),
                  (0.05, EAVES - FLOOR_Y, 0.14), m["trim"])

    # --- Recessed gable walls + overhanging front-gable roof (ridge along Z) ---
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="z", ends=m["siding"], solid=True)
    ov_x, ov_z = 0.36, 0.36
    y_tip = EAVES - RISE * (ov_x / (WX / 2))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.13, y_tip + 0.13, y_tip + 0.13, EAVES + RISE + 0.13] if sgn == 1 else \
               [y_tip + 0.13, EAVES + RISE + 0.13, EAVES + RISE + 0.13, y_tip + 0.13]
        b.slab(pts, y_tip, EAVES + RISE + 0.13, m["roof"], solid=True, bottom_y=[t - 0.13 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.15, 0.0), (0.18, 0.09, WZ + 2 * ov_z + 0.04), m["dark"])
    # Small louvered gable vents on front & back gables
    for gz, out in ((S + 0.02, 1), (N - 0.02, -1)):
        b.box((0.0, EAVES + 0.65, gz), (0.52, 0.54, 0.06), m["trim"])
        b.box((0.0, EAVES + 0.65, gz + out * 0.025), (0.36, 0.38, 0.03), m["dark"])

    # --- Interior: stowed overhead sectional garage door (role `door`), tie beams, rear workbench ---
    # Sectional garage door rolled up horizontally inside at y = 2.48 m on two iron tracks!
    b.box((0.0, 2.48, 1.55), (GD_W - 0.06, 0.08, 2.15), m["door"])
    for sgn in (-1, 1):
        b.box((sgn * (GD_W / 2 - 0.02), 2.48, 1.55), (0.06, 0.06, 2.35), m["iron"])
    for tz in (-2.0, -0.2):
        b.box((0.0, EAVES - 0.08, tz), (WX - 2 * T, 0.14, 0.12), m["workbench"])
    # Rear timber workbench & wall shelf tucked under the back window
    b.box((0.0, FLOOR_Y + 0.45, N + T + 0.38), (2.40, 0.90, 0.66), m["workbench"], solid=True)
    b.box((0.0, FLOOR_Y + 0.92, N + T + 0.38), (2.48, 0.06, 0.72), m["workbench"])

    notes = (
        "Midwest kit detached one-car backyard garage (4.2 x 6.4 m footprint, eaves 2.75 m, "
        "front-gable ridge 4.20 m along Z): concrete slab floor (-0.40 .. +0.08 m) with front "
        "apron, wide open drive-in doorway (2.72 x 2.25 m) with stowed overhead sectional `door` "
        "panel inside, exterior gooseneck lamp, open west side doorway (1.00 x 2.10 m) with "
        "swung-in `door` leaf, two 6-pane windows, and rear workbench. Game-painted roles: "
        "`siding`, `siding_line`, `roof`, `trim`, `door`. Front faces +Z; zero on ground at centre. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_garage", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_garage", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 2.0, 0.0)))


if __name__ == "__main__":
    build()
