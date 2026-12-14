"""Midwest Kit: narrow single-storey shotgun house (one room wide, three deep) with front porch
and straight-through interior doorways.

Run with:  python3 art/build.py kit_shotgun_house
Writes mods/base/models/kit_shotgun_house.glb and art/data/kit_shotgun_house.json.

A classic 1900s Midwest working-class shotgun house (4.4 m wide x 12.6 m deep main shell
divided into three 4.2 m rooms front-to-back, plus a 1.8 m covered front porch; eaves 3.25 m,
front-gable ridge 5.10 m along Z):
  * Game-recolourable roles: `siding`, `siding_line`, `roof`, `trim`, `door`. Fixed-colour
    materials (`brick`, `glass`, `porch_deck`, `floor`, `plaster`, `dark`) stay separate.
  * Classic straight-through shotgun plan: open walk-in front doorway (1.04 x 2.15 m), two
    interior room partitions with aligned cased openings at x = +0.95 m, and open walk-in
    rear kitchen doorway (1.02 x 2.12 m) onto rear steps, with swung-in painted `door` leaves.
  * Brick foundation skirt (-0.50 .. +0.55 m), narrow front porch with slender white posts,
    railing and offset steps, one tall window per room down both long sides, louvered front
    gable vent, and a slender red-brick stove chimney on the ridge.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front porch faces +Z).
Zero on ground at grade in the centre of the 4.4 x 12.6 m main shell.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    # Game-painted kit house roles
    "siding": "#d9c6b4",
    "siding_line": "#bfa995",
    "roof": "#424547",
    "trim": "#f5f3ec",
    "door": "#395749",
    # Fixed-colour materials
    "brick": "#8d4938",
    "brick_dark": "#693224",
    "glass": "#24333b",
    "porch_deck": "#7b766c",
    "floor": "#886643",
    "plaster": "#ede8dc",
    "dark": "#1d1f21",
}

WX, WZ = 4.40, 12.60               # one room wide (4.4 m), three rooms deep (3 x 4.2 m = 12.6 m)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20
FLOOR_Y = 0.55
EAVES = 3.25
RISE = 1.85                        # ridge at 5.10 m along Z
PORCH_Z0, PORCH_Z1 = S, S + 1.85   # 1.85 m covered front porch (+6.30 .. +8.15)
DOOR_X = 0.95                      # straight-through shotgun doorway axis!


def build():
    oc.reset()
    shiny = ("glass",)
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_shotgun_house")
    b.first = m["siding"]

    # --- Brick foundation skirt (-0.50 .. +0.55 m) & continuous oak interior floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.12, FLOOR_Y + 0.50, WZ + 0.12), m["brick"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["floor"])

    # --- Tall narrow double-hung window helper ---
    def window(axis, at, out, mid, sill, head, width=0.92):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.05, face + out * 0.03), (width + 0.20, 0.09, 0.09), m["trim"])
            b.box((mid, head + 0.06, face + out * 0.03), (width + 0.24, 0.12, 0.08), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.05), yc, face + out * 0.015), (0.10, h + 0.04, 0.05), m["trim"])
            b.box((mid, yc, face - out * 0.02), (width, 0.045, 0.04), m["trim"])
            b.box((mid, yc, face - out * 0.02), (0.04, h, 0.04), m["trim"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.03, sill - 0.05, mid), (0.09, 0.09, width + 0.20), m["trim"])
            b.box((face + out * 0.03, head + 0.06, mid), (0.08, 0.12, width + 0.24), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.015, yc, mid + sgn * (width / 2 + 0.05)), (0.05, h + 0.04, 0.10), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.045, width), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, h, 0.04), m["trim"])

    # --- Exterior walls (FLOOR_Y .. EAVES = 3.25 m) ---
    WIN_SILL, WIN_HEAD = FLOOR_Y + 0.72, FLOOR_Y + 2.18
    DOOR_W, DOOR_H = 1.04, 2.15

    # Front wall (+Z = +6.30): one tall window left + open front doorway right (x = +0.95)
    f_gaps = [(-0.98, 0.98, WIN_SILL, WIN_HEAD), (DOOR_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H)]
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    window("x", S - T / 2, 1, -0.98, WIN_SILL, WIN_HEAD, 0.98)
    for sgn in (-1, 1):
        b.box((DOOR_X + sgn * (DOOR_W / 2 + 0.055), FLOOR_Y + DOOR_H / 2, S + 0.02), (0.11, DOOR_H, 0.08), m["trim"])
    b.box((DOOR_X, FLOOR_Y + DOOR_H + 0.075, S + 0.02), (DOOR_W + 0.28, 0.15, 0.08), m["trim"])
    # Swung-in front door leaf in role `door` (tucked cleanly against east jamb)
    b.box((DOOR_X + DOOR_W / 2 - 0.04, FLOOR_Y + DOOR_H / 2, S - T - 0.48), (0.06, DOOR_H - 0.04, 0.94), m["door"])

    # Back wall (-Z = -6.30): aligned rear kitchen doorway (x = +0.95) + kitchen window left
    b_gaps = [(-0.95, 0.92, WIN_SILL + 0.15, WIN_HEAD), (DOOR_X, 1.02, FLOOR_Y, FLOOR_Y + 2.12)]
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=b_gaps, thick=T, bottom=FLOOR_Y)
    window("x", N + T / 2, -1, -0.95, WIN_SILL + 0.15, WIN_HEAD, 0.92)
    for sgn in (-1, 1):
        b.box((DOOR_X + sgn * 0.56, FLOOR_Y + 1.06, N - 0.02), (0.10, 2.12, 0.08), m["trim"])
    b.box((DOOR_X, FLOOR_Y + 2.18, N - 0.02), (1.24, 0.12, 0.08), m["trim"])
    b.box((DOOR_X + 0.48, FLOOR_Y + 1.06, N + T + 0.46), (0.06, 2.08, 0.90), m["door"])
    # Rear small concrete/wood landing and steps aligned with back door
    b.box((DOOR_X, (FLOOR_Y - 0.35) / 2, N - 0.55), (1.50, FLOOR_Y + 0.35, 1.08), m["brick_dark"], solid=True)
    b.box((DOOR_X, FLOOR_Y - 0.02, N - 0.55), (1.56, 0.07, 1.14), m["porch_deck"])
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        b.box((DOOR_X, sy / 2, N - 1.24 - k * 0.28), (1.28, sy + 0.06, 0.30), m["porch_deck"], solid=True)

    # Long west & east side walls: three evenly spaced windows (one centred in each of the 3 rooms!)
    room_zs = (-4.20, 0.00, 4.20)
    side_gaps = [(z, 0.92, WIN_SILL, WIN_HEAD) for z in room_zs]
    for xx, out in ((W + T / 2, -1), (E - T / 2, 1)):
        b.wall("z", xx, N + T, S - T, EAVES, m["siding"], gaps=side_gaps, thick=T, bottom=FLOOR_Y)
        for z in room_zs:
            window("z", xx, out, z, WIN_SILL, WIN_HEAD, 0.92)

    # Broken horizontal clapboard shadow courses + crisp white corner trim boards
    for cy in [FLOOR_Y + 0.36 + 0.34 * k for k in range(8) if FLOOR_Y + 0.36 + 0.34 * k < EAVES - 0.16]:
        for p0, p1, y0, y1 in wall_pieces(W + 0.16, E - 0.16, cy - 0.01, cy + 0.01, f_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, S + 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(W + 0.16, E - 0.16, cy - 0.01, cy + 0.01, b_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, N - 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.16, S - 0.16, cy - 0.01, cy + 0.01, side_gaps):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.07 if sx == W else -0.07), (FLOOR_Y + EAVES) / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.15, EAVES - FLOOR_Y, 0.05), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), (FLOOR_Y + EAVES) / 2, sz + (0.07 if sz == N else -0.07)),
                  (0.05, EAVES - FLOOR_Y, 0.15), m["trim"])

    # --- Covered front shotgun porch (full 4.4 m width x 1.85 m deep, z = +6.30 .. +8.15) ---
    pcz = (PORCH_Z0 + PORCH_Z1) / 2
    pd = PORCH_Z1 - PORCH_Z0
    b.box((0.0, (FLOOR_Y - 0.35) / 2, pcz), (WX + 0.04, FLOOR_Y + 0.35, pd), m["brick_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.03, pcz), (WX + 0.10, 0.08, pd + 0.10), m["porch_deck"], solid=True)
    # Three slender square porch posts (outer corners + left of front door steps)
    PP_TOP = 3.00
    for px in (W + 0.14, 0.22, E - 0.14):
        b.box((px, (FLOOR_Y + PP_TOP) / 2, PORCH_Z1 - 0.14), (0.14, PP_TOP - FLOOR_Y, 0.14), m["trim"], solid=True)
        b.box((px, FLOOR_Y + 0.12, PORCH_Z1 - 0.14), (0.20, 0.24, 0.20), m["trim"])
        b.box((px, PP_TOP - 0.06, PORCH_Z1 - 0.14), (0.20, 0.12, 0.20), m["trim"])
    b.box((0.0, PP_TOP + 0.11, PORCH_Z1 - 0.14), (WX + 0.08, 0.22, 0.18), m["trim"], solid=True)
    # Left front railing (open on right x = +0.22 .. +2.06 for steps aligned with DOOR_X = 0.95) + side rails
    x0, x1 = W + 0.14, 0.22
    mx, sp = (x0 + x1) / 2, x1 - x0
    b.box((mx, FLOOR_Y + 0.80, PORCH_Z1 - 0.14), (sp, 0.07, 0.08), m["trim"], solid=True)
    b.box((mx, FLOOR_Y + 0.14, PORCH_Z1 - 0.14), (sp, 0.06, 0.07), m["trim"])
    for i in range(1, 10):
        b.box((x0 + i * sp / 10, FLOOR_Y + 0.47, PORCH_Z1 - 0.14), (0.04, 0.62, 0.04), m["trim"])
    for sx in (W + 0.14, E - 0.14):
        b.box((sx, FLOOR_Y + 0.80, pcz), (0.08, 0.07, pd - 0.18), m["trim"], solid=True)
        b.box((sx, FLOOR_Y + 0.14, pcz), (0.07, 0.06, pd - 0.18), m["trim"])
        for i in range(1, 8):
            b.box((sx, FLOOR_Y + 0.47, PORCH_Z0 + i * (pd - 0.16) / 8), (0.04, 0.62, 0.04), m["trim"])
    # Wooden front steps aligned with DOOR_X = 0.95
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        b.box((1.14, sy / 2, PORCH_Z1 + 0.18 + k * 0.30), (1.62, sy + 0.06, 0.32), m["porch_deck"], solid=True)

    # --- Continuous narrow front-gable roof spanning the 3 rooms AND the front porch! ---
    ROOF_Z0, ROOF_Z1 = N, PORCH_Z1
    roof_cz, roof_d = (ROOF_Z0 + ROOF_Z1) / 2, ROOF_Z1 - ROOF_Z0
    b.gable((0.0, EAVES, roof_cz), (WX, roof_d), RISE, m["siding"], ridge="z", ends=m["siding"], solid=True)
    ov_x, ov_z = 0.38, 0.36
    y_tip = EAVES - RISE * (ov_x / (WX / 2))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2 + ov_x)
        pts = [(0.0, ROOF_Z0 - ov_z), (x_tip, ROOF_Z0 - ov_z), (x_tip, ROOF_Z1 + ov_z), (0.0, ROOF_Z1 + ov_z)] if sgn == 1 else \
              [(x_tip, ROOF_Z0 - ov_z), (0.0, ROOF_Z0 - ov_z), (0.0, ROOF_Z1 + ov_z), (x_tip, ROOF_Z1 + ov_z)]
        tops = [EAVES + RISE + 0.14, y_tip + 0.14, y_tip + 0.14, EAVES + RISE + 0.14] if sgn == 1 else \
               [y_tip + 0.14, EAVES + RISE + 0.14, EAVES + RISE + 0.14, y_tip + 0.14]
        b.slab(pts, y_tip, EAVES + RISE + 0.14, m["roof"], solid=True, bottom_y=[t - 0.14 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.16, roof_cz), (0.20, 0.10, roof_d + 2 * ov_z + 0.04), m["dark"])
    # Small louvered attic vent in the front porch gable & rear gable
    for gz, out in ((PORCH_Z1 + 0.02, 1), (N - 0.02, -1)):
        b.box((0.0, EAVES + 0.88, gz), (0.58, 0.68, 0.06), m["trim"])
        b.box((0.0, EAVES + 0.88, gz + out * 0.025), (0.42, 0.52, 0.03), m["dark"])
    # Slender red-brick stove chimney rising cleanly between rooms 2 and 3
    b.box((-0.35, EAVES + RISE + 0.30, -2.10), (0.62, 1.55, 0.62), m["brick"], solid=True)
    b.box((-0.35, EAVES + RISE + 1.10, -2.10), (0.72, 0.09, 0.72), m["brick_dark"])

    # --- Walkable 3-room shotgun interior: ceiling + two aligned straight-through room partitions ---
    b.box((0.0, EAVES - 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["plaster"], solid=True)
    for pz in (-2.10, 2.10):
        b.wall("x", pz, W + T, E - T, EAVES - 0.20, m["plaster"],
               gaps=[(DOOR_X, 1.06, FLOOR_Y, FLOOR_Y + 2.15)], thick=0.14, bottom=FLOOR_Y)

    notes = (
        "Midwest kit single-storey shotgun house (4.4 x 12.6 m shell, one room wide by three "
        "4.2 m rooms deep, plus 1.85 m covered front porch under the continuous front-gable roof; "
        "eaves 3.25 m, ridge 5.10 m). Straight-through aligned doorways at x = +0.95 m from open "
        "front entry (1.04 x 2.15 m) through both interior partitions out the open back kitchen "
        "doorway (1.02 x 2.12 m), with swung-in painted `door` leaves, brick foundation skirt, "
        "and stove chimney. Game-painted roles: `siding`, `siding_line`, `roof`, `trim`, `door`. "
        "Front faces +Z; zero on ground at main shell centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_shotgun_house", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shotgun_house", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 2.6, 0.8)))


if __name__ == "__main__":
    build()
