"""Midwest Kit: full-clearance detached one-car backyard garage (`kit_garage_clear`).

Separate alternative to `art/kit_garage.py` (never overwrites `kit_garage`) sized so a
full-size Borg 220 pickup (physics 1.98 x 5.90 m, visible 2.22 m body / 2.73 m mirrors /
6.27 m bumper-to-bumper, height 1.90 m, player exit probes at +-1.90 m with 0.35 m radius)
drives straight in from the alley, parks completely behind the inside threshold, and leaves
room to step out on either side and walk out the side personnel door.

Footprint & measured clearances:
  * Exterior wall box: 4.90 x 7.60 m (longer & wider than `kit_garage`'s 4.20 x 6.40 m,
    which is necessary because 6.00 m inside depth cannot fit a 6.27 m visible truck and
    3.80 m inside width blocks the +-1.90 m driver exit probes). Fits comfortably on the
    9.75 m flats lots with >5 m of backyard remaining.
  * Wall thickness: 0.16 m -> clear interior floor: 4.58 x 7.28 m (x -2.29 .. +2.29,
    z -3.64 .. +3.64).
  * Rear timber workbench tucked shallow (0.52 m deep, z -3.64 .. -3.12), leaving a
    completely clear parking rectangle of 4.58 m wide x 6.76 m deep (x -2.29 .. +2.29,
    z -3.12 .. +3.64).
  * Front alley drive-in opening (+Z): 3.04 m wide x 2.40 m tall (clears 2.73 m visible
    mirrors by 15.5 cm/side, 1.98 m collision box by 53 cm/side, 1.90 m cab by 50 cm).
  * Residual gaps for centred Borg 220:
      - Physics box (1.98 x 5.90 m): 1.30 m/side, 0.43 m front & rear (exit probe outer
        edge at +-2.25 m clears both +-2.29 m interior walls by 4 cm).
      - Visible truck (2.22 m body / 2.73 m mirrors / 6.27 m length): 0.925 m past mirrors
        per side, 0.245 m clear at bench and inside threshold.
  * West side walk-in personnel door: 1.04 x 2.12 m open doorway (swung-in `door` leaf
    folded flat against the interior wall clear of the car bay).

Game-painted kit house roles: `siding`, `siding_line`, `roof`, `trim`, `door`.
Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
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

WX, WZ = 4.90, 7.60                # full-size pickup single-car garage (4.90 x 7.60 m)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.16                           # framed wood garage wall -> 4.58 x 7.28 m interior
FLOOR_Y = 0.08
EAVES = 2.90                       # raised eaves to accommodate 2.40 m doorway + stowed door
RISE = 1.55                        # ridge at 4.45 m along Z
GD_W, GD_H = 3.04, 2.40            # generous 10 ft x 8 ft drive-in alley doorway


def build():
    oc.reset()
    shiny = ("glass", "lamp")
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_garage_clear")
    b.first = m["siding"]

    # --- Concrete slab foundation (-0.40 .. +0.08 m) + gentle sloped front alley apron ---
    b.box((0.0, (FLOOR_Y - 0.40) / 2, 0.0), (WX + 0.10, FLOOR_Y + 0.40, WZ + 0.10), m["concrete"], solid=True)
    b.slab(
        [(-1.72, S), (1.72, S), (1.72, S + 0.55), (-1.72, S + 0.55)],
        -0.12, FLOOR_Y, m["concrete_dark"], solid=True,
        bottom_y=[-0.12, -0.12, -0.12, -0.12],
        top_y=[FLOOR_Y, FLOOR_Y, 0.01, 0.01],
    )

    # --- 6-pane garage window helper ---
    def window(axis, at, out, mid, sill=1.22, head=2.20, width=1.04):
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
            for dx in (-0.18, 0.18):
                b.box((mid + dx, yc, face - out * 0.02), (0.035, h, 0.04), m["trim"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.025, sill - 0.04, mid), (0.08, 0.08, width + 0.18), m["trim"])
            b.box((face + out * 0.025, head + 0.05, mid), (0.08, 0.10, width + 0.20), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.01, yc, mid + sgn * (width / 2 + 0.045)), (0.05, h + 0.04, 0.09), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.04, width), m["trim"])
            for dz in (-0.18, 0.18):
                b.box((face - out * 0.02, yc, mid + dz), (0.04, h, 0.035), m["trim"])

    # --- Exterior walls (FLOOR_Y .. EAVES = 2.90 m) ---
    f_gaps = [(0.0, GD_W, FLOOR_Y, FLOOR_Y + GD_H)]
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    for sgn in (-1, 1):
        b.box((sgn * (GD_W / 2 + 0.06), FLOOR_Y + GD_H / 2, S + 0.02), (0.12, GD_H, 0.08), m["trim"])
    b.box((0.0, FLOOR_Y + GD_H + 0.07, S + 0.02), (GD_W + 0.28, 0.14, 0.08), m["trim"])
    b.box((0.0, EAVES - 0.10, S + 0.12), (0.06, 0.06, 0.24), m["iron"])
    b.seen.lathe((0.0, -(S + 0.22)), [(EAVES - 0.24, 0.16), (EAVES - 0.12, 0.06)], 10, m["iron"])
    b.box((0.0, EAVES - 0.25, S + 0.22), (0.10, 0.06, 0.10), m["lamp"])

    # Back wall (-Z = -3.80): wide 6-pane window over shallow rear workbench
    b_gaps = [(0.0, 1.04, 1.22, 2.20)]
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=b_gaps, thick=T, bottom=FLOOR_Y)
    window("x", N + T / 2, -1, 0.0, 1.22, 2.20, 1.04)

    # East side wall (+X): two balanced 6-pane windows; West side wall (-X): open personnel door + rear window
    e_gaps = [(-1.30, 1.04, 1.22, 2.20), (1.30, 1.04, 1.22, 2.20)]
    w_gaps = [(-1.30, 1.04, 1.22, 2.20), (1.45, 1.04, FLOOR_Y, FLOOR_Y + 2.12)]
    b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    for wz in (-1.30, 1.30):
        window("z", E - T / 2, 1, wz, 1.22, 2.20, 1.04)
    b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    window("z", W + T / 2, -1, -1.30, 1.22, 2.20, 1.04)
    for sgn in (-1, 1):
        b.box((W - 0.02, FLOOR_Y + 1.06, 1.45 + sgn * 0.57), (0.08, 2.12, 0.10), m["trim"])
    b.box((W - 0.02, FLOOR_Y + 2.18, 1.45), (0.08, 0.12, 1.26), m["trim"])
    # Swung-open personnel `door` leaf folded flat against interior west wall (+Z side of door, outside exit probe!)
    b.box((W + T + 0.04, FLOOR_Y + 1.06, 1.45 + 1.00), (0.05, 2.08, 0.92), m["door"])

    # Horizontal siding shadow courses + corner trim boards
    for cy in [FLOOR_Y + 0.36 + 0.34 * k for k in range(8) if FLOOR_Y + 0.36 + 0.34 * k < EAVES - 0.15]:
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

    # --- Front-gable roof (ridge along Z) ---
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
    for gz, out in ((S + 0.02, 1), (N - 0.02, -1)):
        b.box((0.0, EAVES + 0.72, gz), (0.56, 0.56, 0.06), m["trim"])
        b.box((0.0, EAVES + 0.72, gz + out * 0.025), (0.38, 0.38, 0.03), m["dark"])

    # --- Interior: stowed sectional door (y = 2.66 m), rafters, and shallow rear workbench ---
    # Overhead sectional door stowed high at y = 2.66 m (0.76 m clear above Borg 220 roof!)
    b.box((0.0, 2.66, 2.00), (GD_W - 0.06, 0.08, 2.30), m["door"])
    for sgn in (-1, 1):
        b.box((sgn * (GD_W / 2 - 0.02), 2.66, 2.00), (0.06, 0.06, 2.50), m["iron"])
    for tz in (-2.4, -0.4, 1.6):
        b.box((0.0, EAVES - 0.08, tz), (WX - 2 * T, 0.14, 0.12), m["workbench"])
    # Shallow rear timber workbench (0.52 m deep: z = -3.64 .. -3.12), leaving 6.76 m clear bay!
    b.box((0.0, FLOOR_Y + 0.45, N + T + 0.25), (2.60, 0.90, 0.50), m["workbench"], solid=True)
    b.box((0.0, FLOOR_Y + 0.92, N + T + 0.26), (2.68, 0.06, 0.52), m["workbench"])

    notes = (
        "Midwest kit full-clearance detached one-car alley garage (4.90 x 7.60 m wall box, "
        "eaves 2.90 m, ridge 4.45 m; separate alternative to `kit_garage`). Expanded footprint "
        "necessary so a Borg 220 (1.98 x 5.90 m collision, 2.73 m mirrors, 6.27 m visible, "
        "+-1.90 m exit probes) fits fully inside with room to exit: clear interior 4.58 x 7.28 m, "
        "clear bay ahead of 0.52 m rear bench 4.58 x 6.76 m (x -2.29..+2.29, z -3.12..+3.64), "
        "front drive-in opening 3.04 x 2.40 m, west side walk-in door 1.04 x 2.12 m. Residual "
        "gaps around centred Borg 220: collision 1.30 m/side & 0.43 m each end (exit circle outer "
        "edge +-2.25 m clears walls by 4 cm); visible truck 0.155 m/side at door mirrors & 0.245 m "
        "each end. Game-painted roles: `siding`, `siding_line`, `roof`, `trim`, `door`. Front faces "
        "+Z; zero on ground at centre. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_garage_clear", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_garage_clear", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 2.2, 0.0)))


if __name__ == "__main__":
    build()
