"""Midwest Kit: 1.5-storey mail-order front-gable cottage with small gabled front porch.

Run with:  python3 art/build.py kit_gable_cottage
Writes mods/base/models/kit_gable_cottage.glb and art/data/kit_gable_cottage.json.

A classic 1915 Midwest mail-order narrow-lot cottage (7.2 m wide x 10.4 m deep, 1.5 storeys:
eaves 3.85 m, steep front-facing gable ridge 6.95 m along Z) on a concrete-block foundation
(-0.50 .. +0.55 m):
  * Game-recolourable roles: `siding`, `siding_line`, `roof`, `trim`, `door`. Fixed-colour
    materials (`concrete`, `brick`, `glass`, `porch_deck`, `floor`, `plaster`) stay separate.
  * Steep recessed front and rear gables with overhanging roof planes, paired attic gable
    windows, a small projecting gable-roofed front porch (3.8 x 1.9 m) over an open walk-in
    front doorway (1.08 x 2.15 m, swung-in `door` leaf visible inside), and a brick ridge
    chimney.
  * Walkable ground floor with oak planks, cased parlour-to-kitchen partition, rear walk-in
    back doorway (1.02 x 2.10 m), and wooden back steps.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front gable and
porch face +Z). Zero on ground at grade in the centre of the 7.2 x 10.4 m main shell.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    # Game-painted kit house roles
    "siding": "#e8dbb8",
    "siding_line": "#cfc09b",
    "roof": "#424649",
    "trim": "#f6f4ec",
    "door": "#7a322a",
    # Fixed-colour materials
    "concrete": "#96948c",
    "concrete_dark": "#75736b",
    "brick": "#8d4938",
    "glass": "#24333b",
    "porch_deck": "#7b766c",
    "floor": "#886643",
    "plaster": "#ede8dc",
    "dark": "#1d1f21",
}

WX, WZ = 7.20, 10.40               # narrow Midwest town-lot cottage (7.2 x 10.4 m)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.22
FLOOR_Y = 0.55
EAVES = 3.85
RISE = 3.10                        # ridge at 6.95 m (1.5-storey attic headroom)
PORCH_X0, PORCH_X1 = -0.30, 3.50   # small porch (3.8 m wide) on the right side of the front gable
PORCH_Z0, PORCH_Z1 = S, S + 1.90   # 1.9 m deep (+5.20 .. +7.10)


def build():
    oc.reset()
    shiny = ("glass",)
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_gable_cottage")
    b.first = m["siding"]

    # --- Concrete-block foundation plinth (-0.50 .. +0.55 m) & oak interior floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.14, FLOOR_Y + 0.50, WZ + 0.14), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y - 0.02, 0.0), (WX + 0.20, 0.07, WZ + 0.20), m["concrete_dark"])
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["floor"])
    for sx in (W - 0.08, E + 0.08):
        for bz in (-2.4, 2.2):
            b.box((sx, 0.30, bz), (0.04, 0.30, 0.78), m["glass"])
            b.box((sx, 0.30, bz), (0.06, 0.34, 0.04), m["trim"])

    # --- Window helper (tall narrow cottage double-hung sash) ---
    def window(axis, at, out, mid, sill, head, width=1.02, double=False):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.05, face + out * 0.03), (width + 0.22, 0.09, 0.10), m["trim"])
            b.box((mid, head + 0.06, face + out * 0.03), (width + 0.26, 0.12, 0.09), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.05), yc, face + out * 0.015), (0.10, h + 0.04, 0.05), m["trim"])
            b.box((mid, yc, face - out * 0.02), (width, 0.045, 0.04), m["trim"])
            if double:
                b.box((mid, yc, face - out * 0.01), (0.08, h, 0.06), m["trim"])
            else:
                b.box((mid, yc, face - out * 0.02), (0.04, h, 0.04), m["trim"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.03, sill - 0.05, mid), (0.10, 0.09, width + 0.22), m["trim"])
            b.box((face + out * 0.03, head + 0.06, mid), (0.09, 0.12, width + 0.26), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.015, yc, mid + sgn * (width / 2 + 0.05)), (0.05, h + 0.04, 0.10), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.045, width), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, h, 0.04), m["trim"])

    # --- Exterior walls (FLOOR_Y .. EAVES = 3.85 m) ---
    WIN_SILL, WIN_HEAD = FLOOR_Y + 0.78, FLOOR_Y + 2.22
    DOOR_X, DOOR_W, DOOR_H = 1.60, 1.08, 2.18

    # Front wall (+Z = +5.20): double front parlour window left + open front doorway right under porch
    f_gaps = [(-1.85, 1.75, WIN_SILL, WIN_HEAD), (DOOR_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H)]
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    window("x", S - T / 2, 1, -1.85, WIN_SILL, WIN_HEAD, 1.75, double=True)
    # Front doorway trim & swung-in painted front door leaf (role `door`)
    for sgn in (-1, 1):
        b.box((DOOR_X + sgn * (DOOR_W / 2 + 0.06), FLOOR_Y + DOOR_H / 2, S + 0.02), (0.12, DOOR_H, 0.08), m["trim"])
    b.box((DOOR_X, FLOOR_Y + DOOR_H + 0.08, S + 0.02), (DOOR_W + 0.30, 0.16, 0.08), m["trim"])
    b.box((DOOR_X + DOOR_W / 2 - 0.04, FLOOR_Y + DOOR_H / 2, S - T - 0.50), (0.06, DOOR_H - 0.04, 0.96), m["door"])

    # Back wall (-Z = -5.20): open kitchen back doorway (-1.75, 1.02 x 2.12 m) + rear window (+1.20)
    b_gaps = [(-1.75, 1.02, FLOOR_Y, FLOOR_Y + 2.12), (1.20, 1.15, WIN_SILL + 0.12, WIN_HEAD)]
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=b_gaps, thick=T, bottom=FLOOR_Y)
    window("x", N + T / 2, -1, 1.20, WIN_SILL + 0.12, WIN_HEAD, 1.15)
    for sgn in (-1, 1):
        b.box((-1.75 + sgn * 0.57, FLOOR_Y + 1.06, N - 0.02), (0.10, 2.12, 0.08), m["trim"])
    b.box((-1.75, FLOOR_Y + 2.18, N - 0.02), (1.26, 0.12, 0.08), m["trim"])
    b.box((-1.75 + 0.48, FLOOR_Y + 1.06, N + T + 0.46), (0.06, 2.08, 0.90), m["door"])
    # Rear wooden landing & steps down to backyard
    b.box((-1.75, (FLOOR_Y - 0.35) / 2, N - 0.62), (1.60, FLOOR_Y + 0.35, 1.20), m["concrete_dark"], solid=True)
    b.box((-1.75, FLOOR_Y - 0.02, N - 0.62), (1.66, 0.07, 1.26), m["porch_deck"])
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        b.box((-1.75, sy / 2, N - 1.36 - k * 0.30), (1.35, sy + 0.06, 0.32), m["porch_deck"], solid=True)

    # West & East side walls: three tidy double-hung windows down each side
    side_gaps = [(-3.05, 1.02, WIN_SILL, WIN_HEAD), (0.0, 1.02, WIN_SILL, WIN_HEAD), (3.05, 1.02, WIN_SILL, WIN_HEAD)]
    for xx, out in ((W + T / 2, -1), (E - T / 2, 1)):
        b.wall("z", xx, N + T, S - T, EAVES, m["siding"], gaps=side_gaps, thick=T, bottom=FLOOR_Y)
        for z, w, s0, s1 in side_gaps:
            window("z", xx, out, z, s0, s1, w)

    # Broken horizontal clapboard shadow lines + vertical corner boards & eave frieze
    for cy in [FLOOR_Y + 0.38 + 0.34 * k for k in range(10) if FLOOR_Y + 0.38 + 0.34 * k < EAVES - 0.20]:
        for p0, p1, y0, y1 in wall_pieces(W + 0.18, E - 0.18, cy - 0.01, cy + 0.01, f_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, S + 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(W + 0.18, E - 0.18, cy - 0.01, cy + 0.01, b_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, N - 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.18, S - 0.18, cy - 0.01, cy + 0.01, side_gaps):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.07 if sx == W else -0.07), (FLOOR_Y + EAVES) / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.16, EAVES - FLOOR_Y, 0.05), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), (FLOOR_Y + EAVES) / 2, sz + (0.07 if sz == N else -0.07)),
                  (0.05, EAVES - FLOOR_Y, 0.16), m["trim"])
    b.box((0.0, EAVES - 0.10, 0.0), (WX + 0.08, 0.20, WZ + 0.08), m["trim"])

    # --- Steep front-facing gable roof (ridge along Z, overhanging eaves & recessed gable walls) ---
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="z", ends=m["siding"], solid=True)
    ov_x, ov_z = 0.46, 0.44
    y_tip = EAVES - RISE * (ov_x / (WX / 2))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.15, y_tip + 0.15, y_tip + 0.15, EAVES + RISE + 0.15] if sgn == 1 else \
               [y_tip + 0.15, EAVES + RISE + 0.15, EAVES + RISE + 0.15, y_tip + 0.15]
        b.slab(pts, y_tip, EAVES + RISE + 0.15, m["roof"], solid=True, bottom_y=[t - 0.15 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.17, 0.0), (0.22, 0.10, WZ + 2 * ov_z + 0.04), m["dark"])

    # Paired attic gable windows on the front (+Z) and single attic window on the rear (-Z)
    for gx in (-0.62, 0.62):
        b.box((gx, 4.92, S + 0.02), (0.86, 1.24, 0.05), m["glass"])
        b.box((gx, 4.92, S + 0.045), (0.86, 0.045, 0.03), m["trim"])
        b.box((gx, 4.92, S + 0.045), (0.04, 1.24, 0.03), m["trim"])
    b.box((0.0, 4.26, S + 0.05), (2.34, 0.09, 0.10), m["trim"])
    b.box((0.0, 5.58, S + 0.05), (2.40, 0.11, 0.10), m["trim"])
    for mx in (-1.10, 0.0, 1.10):
        b.box((mx, 4.92, S + 0.04), (0.10, 1.30, 0.06), m["trim"])
    # Rear attic window (-Z)
    b.box((0.0, 4.92, N - 0.02), (0.94, 1.20, 0.05), m["glass"])
    b.box((0.0, 4.92, N - 0.045), (0.94, 0.045, 0.03), m["trim"])
    b.box((0.0, 4.28, N - 0.05), (1.16, 0.09, 0.10), m["trim"])
    b.box((0.0, 5.56, N - 0.05), (1.20, 0.11, 0.10), m["trim"])
    for mx in (-0.52, 0.52):
        b.box((mx, 4.92, N - 0.04), (0.10, 1.26, 0.06), m["trim"])

    # Slender red-brick interior stove chimney rising cleanly near the ridge
    b.box((-0.65, EAVES + RISE + 0.25, -0.80), (0.72, 1.70, 0.72), m["brick"], solid=True)
    b.box((-0.65, EAVES + RISE + 1.12, -0.80), (0.82, 0.10, 0.82), m["concrete"])

    # --- Small projecting gable-roofed front porch (x = -0.30 .. +3.50, z = +5.20 .. +7.10) ---
    pcx, pcz = (PORCH_X0 + PORCH_X1) / 2, (PORCH_Z0 + PORCH_Z1) / 2
    pw, pd = PORCH_X1 - PORCH_X0, PORCH_Z1 - PORCH_Z0
    b.box((pcx, (FLOOR_Y - 0.35) / 2, pcz), (pw, FLOOR_Y + 0.35, pd), m["concrete_dark"], solid=True)
    b.box((pcx, FLOOR_Y - 0.03, pcz), (pw + 0.10, 0.08, pd + 0.10), m["porch_deck"], solid=True)
    # Three square white porch posts (outer corners + left of front steps)
    PP_TOP = 2.95
    for px in (PORCH_X0 + 0.14, 0.72, PORCH_X1 - 0.14):
        b.box((px, (FLOOR_Y + PP_TOP) / 2, PORCH_Z1 - 0.14), (0.16, PP_TOP - FLOOR_Y, 0.16), m["trim"], solid=True)
        b.box((px, FLOOR_Y + 0.14, PORCH_Z1 - 0.14), (0.24, 0.28, 0.24), m["trim"])
        b.box((px, PP_TOP - 0.07, PORCH_Z1 - 0.14), (0.24, 0.14, 0.24), m["trim"])
    b.box((pcx, PP_TOP + 0.11, PORCH_Z1 - 0.14), (pw + 0.08, 0.22, 0.18), m["trim"], solid=True)
    # Porch balustrade along west side & left front bay (open across steps x = +0.72 .. +2.50? Wait: DOOR_X = 1.60!)
    # Open steps span x = 0.80 .. 2.40; add short right-front railing x = 2.48 .. 3.36 too!
    b.box((2.48, (FLOOR_Y + PP_TOP) / 2, PORCH_Z1 - 0.14), (0.16, PP_TOP - FLOOR_Y, 0.16), m["trim"], solid=True)
    for x0, x1 in ((PORCH_X0 + 0.14, 0.72), (2.48, PORCH_X1 - 0.14)):
        mx, sp = (x0 + x1) / 2, x1 - x0
        b.box((mx, FLOOR_Y + 0.82, PORCH_Z1 - 0.14), (sp, 0.07, 0.08), m["trim"], solid=True)
        b.box((mx, FLOOR_Y + 0.14, PORCH_Z1 - 0.14), (sp, 0.06, 0.07), m["trim"])
        nb = max(3, int(sp / 0.22))
        for i in range(1, nb):
            b.box((x0 + i * sp / nb, FLOOR_Y + 0.48, PORCH_Z1 - 0.14), (0.04, 0.64, 0.04), m["trim"])
    for sx in (PORCH_X0 + 0.14, PORCH_X1 - 0.14):
        b.box((sx, FLOOR_Y + 0.82, pcz), (0.08, 0.07, pd - 0.20), m["trim"], solid=True)
        b.box((sx, FLOOR_Y + 0.14, pcz), (0.07, 0.06, pd - 0.20), m["trim"])
        for i in range(1, 8):
            b.box((sx, FLOOR_Y + 0.48, PORCH_Z0 + i * (pd - 0.16) / 8), (0.04, 0.64, 0.04), m["trim"])
    # Wooden front steps aligned with DOOR_X = 1.60
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        b.box((DOOR_X, sy / 2, PORCH_Z1 + 0.20 + k * 0.32), (1.68, sy + 0.06, 0.34), m["porch_deck"], solid=True)
    # Crisp mini front-facing gable roof over the small porch (fits cleanly under the 4.26 m attic sill!)
    P_EAVE = PP_TOP + 0.22
    P_RISE = 1.02                  # peak at 4.19 m — right below the attic window sill at 4.26 m!
    b.gable((pcx, P_EAVE, pcz), (pw, pd), P_RISE, m["siding"], ridge="z", ends=m["siding"], solid=True)
    pov = 0.28
    py_tip = P_EAVE - P_RISE * (pov / (pw / 2))
    for sgn in (-1, 1):
        px_tip = pcx + sgn * (pw / 2 + pov)
        pts = [(pcx, PORCH_Z0), (px_tip, PORCH_Z0), (px_tip, PORCH_Z1 + pov), (pcx, PORCH_Z1 + pov)] if sgn == 1 else \
              [(px_tip, PORCH_Z0), (pcx, PORCH_Z0), (pcx, PORCH_Z1 + pov), (px_tip, PORCH_Z1 + pov)]
        tops = [P_EAVE + P_RISE + 0.12, py_tip + 0.12, py_tip + 0.12, P_EAVE + P_RISE + 0.12] if sgn == 1 else \
               [py_tip + 0.12, P_EAVE + P_RISE + 0.12, P_EAVE + P_RISE + 0.12, py_tip + 0.12]
        b.slab(pts, py_tip, P_EAVE + P_RISE + 0.12, m["roof"], solid=True, bottom_y=[t - 0.12 for t in tops], top_y=tops)

    # --- Walkable ground-floor interior: ceiling slab & parlour/kitchen dividing wall ---
    b.box((0.0, EAVES - 0.35, 0.0), (WX - 2 * T, 0.18, WZ - 2 * T), m["plaster"], solid=True)
    b.wall("x", -0.60, W + T, E - T, EAVES - 0.44, m["plaster"],
           gaps=[(0.40, 2.00, FLOOR_Y, FLOOR_Y + 2.25)], thick=0.16, bottom=FLOOR_Y)

    notes = (
        "Midwest kit 1.5-storey mail-order front-gable cottage (7.2 x 10.4 m shell plus 3.8 x 1.9 m "
        "gabled front porch; eaves 3.85 m, ridge 6.95 m): concrete-block foundation (-0.50 .. +0.55 m), "
        "recessed front/rear gables with attic windows, open walk-in front (1.08 x 2.18 m) and rear "
        "(1.02 x 2.12 m) doorways with swung-in painted `door` leaves, brick ridge chimney, and "
        "walkable parlour/kitchen floor. Game-painted roles: `siding`, `siding_line`, `roof`, `trim`, "
        "`door`. Front faces +Z; zero on ground at main shell centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_gable_cottage", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_gable_cottage", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 3.2, 0.6)))


if __name__ == "__main__":
    build()
