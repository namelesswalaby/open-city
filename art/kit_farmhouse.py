"""Midwest Kit: two-storey white clapboard farmhouse with full front porch and rear mudroom ell.

Run with:  python3 art/build.py kit_farmhouse
Writes mods/base/models/kit_farmhouse.glb and art/data/kit_farmhouse.json.

A classic American Midwest two-storey white clapboard farmhouse (10.0 x 7.6 m main shell,
eaves 5.95 m, gable ridge 9.10 m along X) on a red brick foundation (0.45 m above grade,
extending 0.50 m below grade for sloped lots). Features a full-width 2.4 m deep covered front
porch with chamfered white posts, railing, standing-seam metal porch roof and central steps;
a rear one-storey mudroom ell (4.4 x 2.6 m) with a walk-in back door; forest-green shutters
flanking tall double-hung windows; horizontal clapboard courses and corner trim boards; and a
brick ridge chimney. Walk-in ground floor (1.15 x 2.25 m front doorway, 1.05 x 2.15 m back
doorway) with oak plank flooring, parlour/dining partition arch, and interior brick hearth.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front porch faces +Z).
Zero on the ground at grade in the centre of the 10.0 x 7.6 m main shell.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "siding": "#f0ede4",
    "siding_line": "#dad4c6",
    "trim": "#faf9f5",
    "shutter": "#2a4a38",
    "door": "#3b5244",
    "timber": "#4a3322",
    "roof": "#3e4246",
    "roof_metal": "#6e777c",
    "brick": "#8b493a",
    "brick_dark": "#5e3026",
    "glass": "#25333b",
    "floor": "#8a6845",
    "porch_deck": "#7d7972",
    "plaster": "#ebe6da",
    "dark": "#1c1e20",
}

WX, WZ = 10.0, 7.6                 # main two-storey shell footprint
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.24                           # exterior wall thickness
FLOOR_Y = 0.45                     # raised main floor over brick foundation
FLOOR2_Y = 3.30                    # upper floor deck top
EAVES = 5.95                       # main eaves height
RISE = 3.15                        # steep gable roof rise (ridge at 9.10 m)
PORCH_D = 2.40                     # front porch depth along +Z (to z = +6.20)
ELL_X0, ELL_X1 = 0.60, E           # rear mudroom ell along X
ELL_Z0, ELL_Z1 = N - 2.60, N       # rear mudroom ell along Z (-6.40 .. -3.80)


def build():
    oc.reset()
    shiny = ("glass", "roof_metal")
    m = {role: oc.mat(role, c, rough=0.35 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_farmhouse")
    b.first = m["siding"]

    # --- Brick foundation plinth (extends -0.50 m below grade so sloped lots never float) ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.16, FLOOR_Y + 0.50, WZ + 0.16), m["brick"], solid=True)
    b.box((0.0, FLOOR_Y + 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["floor"])
    # Rear ell brick foundation
    ell_cx, ell_cz = (ELL_X0 + ELL_X1) / 2, (ELL_Z0 + ELL_Z1) / 2
    ell_w, ell_d = ELL_X1 - ELL_X0, ELL_Z1 - ELL_Z0
    b.box((ell_cx, (FLOOR_Y - 0.50) / 2, ell_cz), (ell_w + 0.14, FLOOR_Y + 0.50, ell_d + 0.14), m["brick"], solid=True)
    b.box((ell_cx, FLOOR_Y + 0.02, ell_cz), (ell_w - 2 * T, 0.04, ell_d - 2 * T), m["floor"])

    # --- Window helper with double-hung sash bars, sill, lintel and green shutters ---
    def window(axis, at, out, mid, sill, head, width=1.12, shutters=True):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            # Outer casing + sash meeting rail + vertical muntin
            b.box((mid, sill - 0.05, face + out * 0.03), (width + 0.22, 0.10, 0.10), m["trim"])
            b.box((mid, head + 0.07, face + out * 0.02), (width + 0.24, 0.14, 0.07), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.05), yc, face + out * 0.015), (0.10, h + 0.04, 0.05), m["trim"])
            b.box((mid, yc, face - out * 0.02), (width, 0.05, 0.04), m["trim"])
            b.box((mid, yc, face - out * 0.02), (0.04, h, 0.04), m["trim"])
            if shutters:
                sw = width * 0.44
                for sgn in (-1, 1):
                    sx = mid + sgn * (width / 2 + 0.10 + sw / 2)
                    b.box((sx, yc, face + out * 0.025), (sw, h, 0.04), m["shutter"])
                    for k in range(3):
                        ly = sill + 0.25 + k * (h - 0.5) / 2
                        b.box((sx, ly, face + out * 0.046), (sw - 0.08, 0.04, 0.012), m["dark"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.03, sill - 0.05, mid), (0.10, 0.10, width + 0.22), m["trim"])
            b.box((face + out * 0.02, head + 0.07, mid), (0.07, 0.14, width + 0.24), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.015, yc, mid + sgn * (width / 2 + 0.05)), (0.05, h + 0.04, 0.10), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.05, width), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, h, 0.04), m["trim"])
            if shutters:
                sw = width * 0.44
                for sgn in (-1, 1):
                    sz = mid + sgn * (width / 2 + 0.10 + sw / 2)
                    b.box((face + out * 0.025, yc, sz), (0.04, h, sw), m["shutter"])

    # --- Main shell exterior walls (built in two storey bands so stacked windows stay open) ---
    GF_SILL, GF_HEAD = FLOOR_Y + 0.78, FLOOR_Y + 2.30
    UF_SILL, UF_HEAD = FLOOR2_Y + 0.72, FLOOR2_Y + 2.15
    DOOR_W, DOOR_H = 1.15, 2.25

    # Front wall (+Z): central walk-in doorway + two flanking ground windows + three upper windows
    front_gf = [(0.0, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H), (-3.05, 1.15, GF_SILL, GF_HEAD), (3.05, 1.15, GF_SILL, GF_HEAD)]
    front_uf = [(-3.05, 1.08, UF_SILL, UF_HEAD), (0.0, 1.08, UF_SILL, UF_HEAD), (3.05, 1.08, UF_SILL, UF_HEAD)]
    b.wall("x", S - T / 2, W, E, FLOOR2_Y, m["siding"], gaps=front_gf, thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=front_uf, thick=T, bottom=FLOOR2_Y)
    for x in (-3.05, 3.05):
        window("x", S - T / 2, 1, x, GF_SILL, GF_HEAD, 1.15, shutters=True)
    for x in (-3.05, 0.0, 3.05):
        window("x", S - T / 2, 1, x, UF_SILL, UF_HEAD, 1.08, shutters=True)
    # Front doorway trim, open-swung front door leaf (role `door`, swung inward clear of walkway)
    for sgn in (-1, 1):
        b.box((sgn * (DOOR_W / 2 + 0.07), FLOOR_Y + DOOR_H / 2, S + 0.02), (0.14, DOOR_H, 0.08), m["trim"])
    b.box((0.0, FLOOR_Y + DOOR_H + 0.09, S + 0.025), (DOOR_W + 0.34, 0.18, 0.10), m["trim"])
    b.box((DOOR_W / 2 - 0.04, FLOOR_Y + DOOR_H / 2, S - T - 0.54), (0.06, DOOR_H - 0.04, 1.04), m["door"])

    # Back wall (-Z): kitchen doorway into rear ell + west ground window + two upper windows
    back_gf = [(2.60, 1.10, FLOOR_Y, FLOOR_Y + 2.20), (-2.60, 1.15, GF_SILL, GF_HEAD)]
    back_uf = [(-2.60, 1.08, UF_SILL, UF_HEAD), (2.60, 1.08, UF_SILL, UF_HEAD)]
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["siding"], gaps=back_gf, thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_uf, thick=T, bottom=FLOOR2_Y)
    window("x", N + T / 2, -1, -2.60, GF_SILL, GF_HEAD, 1.15, shutters=True)
    for x in (-2.60, 2.60):
        window("x", N + T / 2, -1, x, UF_SILL, UF_HEAD, 1.08, shutters=True)

    # West & East gable walls: two windows per floor
    side_gf = [(-1.65, 1.10, GF_SILL, GF_HEAD), (1.65, 1.10, GF_SILL, GF_HEAD)]
    side_uf = [(-1.65, 1.05, UF_SILL, UF_HEAD), (1.65, 1.05, UF_SILL, UF_HEAD)]
    for xx, out in ((W + T / 2, -1), (E - T / 2, 1)):
        b.wall("z", xx, N + T, S - T, FLOOR2_Y, m["siding"], gaps=side_gf, thick=T, bottom=FLOOR_Y)
        b.wall("z", xx, N + T, S - T, EAVES, m["siding"], gaps=side_uf, thick=T, bottom=FLOOR2_Y)
        for z in (-1.65, 1.65):
            window("z", xx, out, z, GF_SILL, GF_HEAD, 1.10, shutters=True)
            window("z", xx, out, z, UF_SILL, UF_HEAD, 1.05, shutters=True)

    # Horizontal clapboard shadow lines (broken cleanly at every window and doorway)
    clap_ys = [FLOOR_Y + 0.50 + 0.36 * k for k in range(15) if FLOOR_Y + 0.50 + 0.36 * k < EAVES - 0.25]
    for cy in clap_ys:
        f_gaps = front_gf if cy < FLOOR2_Y else front_uf
        for p0, p1, y0, y1 in wall_pieces(W + 0.16, E - 0.16, cy - 0.01, cy + 0.01, f_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, S + 0.008), (p1 - p0, 0.020, 0.012), m["siding_line"])
        b_gaps = back_gf if cy < FLOOR2_Y else back_uf
        for p0, p1, y0, y1 in wall_pieces(W + 0.16, E - 0.16, cy - 0.01, cy + 0.01, b_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, N - 0.008), (p1 - p0, 0.020, 0.012), m["siding_line"])
        s_gaps = side_gf if cy < FLOOR2_Y else side_uf
        for p0, p1, y0, y1 in wall_pieces(N + 0.16, S - 0.16, cy - 0.01, cy + 0.01, s_gaps):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.020, p1 - p0), m["siding_line"])
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.020, p1 - p0), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.07 if sx == W else -0.07), (FLOOR_Y + EAVES) / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.18, EAVES - FLOOR_Y, 0.06), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), (FLOOR_Y + EAVES) / 2, sz + (0.07 if sz == N else -0.07)),
                  (0.06, EAVES - FLOOR_Y, 0.18), m["trim"])
    # Eave frieze trim boards all round
    for z in (S + 0.02, N - 0.02):
        b.box((0.0, EAVES - 0.12, z), (WX + 0.08, 0.24, 0.05), m["trim"])
    for x in (W - 0.02, E + 0.02):
        b.box((x, EAVES - 0.12, 0.0), (0.05, 0.24, WZ + 0.08), m["trim"])

    # --- Second floor ceiling slab (solid) & simple walkable interior partition + hearth ---
    b.box((0.0, FLOOR2_Y - 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["plaster"], solid=True)
    # Interior dividing wall with wide central hallway archway
    b.wall("z", -1.40, N + T, S - T, FLOOR2_Y - 0.20, m["plaster"],
           gaps=[(0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.35)], thick=0.16, bottom=FLOOR_Y)
    # Brick living-room hearth on the west wall
    b.box((W + T + 0.25, FLOOR_Y + 1.35, 0.0), (0.50, 2.70, 1.70), m["brick"], solid=True)
    b.box((W + T + 0.51, FLOOR_Y + 0.55, 0.0), (0.06, 0.90, 0.95), m["dark"])
    b.box((W + T + 0.54, FLOOR_Y + 1.15, 0.0), (0.14, 0.12, 1.85), m["timber"])

    # --- Main pitched gable roof (recessed siding gable walls + 0.45 m overhanging roof planes) ---
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=True)
    # Two pitched roof planes overhanging 0.45 m at both gables and eaves
    ov_x, ov_z = 0.45, 0.48
    y_eave_tip = EAVES - RISE * (ov_z / (WZ / 2))
    for sgn in (-1, 1):
        z_tip = sgn * (WZ / 2 + ov_z)
        outline = [(W - ov_x, 0.0), (E + ov_x, 0.0), (E + ov_x, z_tip), (W - ov_x, z_tip)] if sgn == 1 else \
                  [(W - ov_x, z_tip), (E + ov_x, z_tip), (E + ov_x, 0.0), (W - ov_x, 0.0)]
        tops = [EAVES + RISE + 0.16, EAVES + RISE + 0.16, y_eave_tip + 0.16, y_eave_tip + 0.16] if sgn == 1 else \
               [y_eave_tip + 0.16, y_eave_tip + 0.16, EAVES + RISE + 0.16, EAVES + RISE + 0.16]
        bots = [t - 0.16 for t in tops]
        b.slab(outline, y_eave_tip, EAVES + RISE + 0.16, m["roof"], solid=True, bottom_y=bots, top_y=tops)
    b.box((0.0, EAVES + RISE + 0.18, 0.0), (WX + 2 * ov_x + 0.04, 0.12, 0.24), m["dark"])
    # Attic gable louvered vents flush on the recessed gable walls (x = +-5.0)
    for gx, out in ((W - 0.03, -1), (E + 0.03, 1)):
        b.box((gx, EAVES + 1.50, 0.0), (0.08, 0.85, 0.62), m["trim"])
        b.box((gx + out * 0.03, EAVES + 1.50, 0.0), (0.04, 0.68, 0.46), m["shutter"])
        for k in range(4):
            b.box((gx + out * 0.05, EAVES + 1.24 + k * 0.17, 0.0), (0.02, 0.04, 0.42), m["dark"])
    # Central brick ridge chimney
    b.box((-0.60, EAVES + RISE + 0.40, 0.0), (0.86, 1.90, 0.86), m["brick"], solid=True)
    b.box((-0.60, EAVES + RISE + 1.37, 0.0), (0.98, 0.14, 0.98), m["brick_dark"])
    b.box((-0.60, EAVES + RISE + 1.49, 0.0), (0.62, 0.12, 0.62), m["dark"])

    # --- Full-width covered front porch (+Z, z = 3.80 .. 6.20) ---
    pz0, pz1 = S, S + PORCH_D
    pcz = (pz0 + pz1) / 2
    # Brick porch piers + solid porch floor deck at FLOOR_Y = 0.45 m
    b.box((0.0, (FLOOR_Y - 0.30) / 2, pcz), (WX + 0.06, FLOOR_Y + 0.30, PORCH_D + 0.04), m["brick_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, pcz), (WX + 0.16, 0.10, PORCH_D + 0.12), m["porch_deck"], solid=True)
    # Central wide wooden front steps down to grade (width 2.2 m, 3 risers)
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        sz = pz1 + 0.20 + k * 0.32
        b.box((0.0, sy / 2, sz), (2.20, sy + 0.08, 0.34), m["porch_deck"], solid=True)
    # Six porch posts across front edge (leaving 2.3 m clear opening at centre steps)
    post_xs = (-4.82, -2.95, -1.15, 1.15, 2.95, 4.82)
    POST_TOP = 2.82
    for px in post_xs:
        b.box((px, (FLOOR_Y + POST_TOP) / 2, pz1 - 0.12), (0.16, POST_TOP - FLOOR_Y, 0.16), m["trim"], solid=True)
        b.box((px, FLOOR_Y + 0.14, pz1 - 0.12), (0.24, 0.28, 0.24), m["trim"])
        b.box((px, POST_TOP - 0.08, pz1 - 0.12), (0.24, 0.16, 0.24), m["trim"])
    # Porch fascia beam & balustrade railings (open between x = -1.15 and +1.15 for steps)
    b.box((0.0, POST_TOP + 0.12, pz1 - 0.12), (WX + 0.12, 0.24, 0.20), m["trim"])
    for x0, x1 in ((-4.82, -1.15), (1.15, 4.82)):
        mid_x, span = (x0 + x1) / 2, x1 - x0
        b.box((mid_x, FLOOR_Y + 0.84, pz1 - 0.12), (span, 0.07, 0.09), m["trim"], solid=True)
        b.box((mid_x, FLOOR_Y + 0.14, pz1 - 0.12), (span, 0.06, 0.07), m["trim"])
        n_bal = int(span / 0.24)
        for i in range(1, n_bal):
            bx = x0 + i * span / n_bal
            b.box((bx, FLOOR_Y + 0.49, pz1 - 0.12), (0.04, 0.66, 0.04), m["trim"])
    # Side porch railings
    for sx in (-4.82, 4.82):
        b.box((sx, FLOOR_Y + 0.84, pcz), (0.09, 0.07, PORCH_D - 0.20), m["trim"], solid=True)
        b.box((sx, FLOOR_Y + 0.14, pcz), (0.07, 0.06, PORCH_D - 0.20), m["trim"])
        for i in range(1, 9):
            bz = pz0 + i * (PORCH_D - 0.16) / 9
            b.box((sx, FLOOR_Y + 0.49, bz), (0.04, 0.66, 0.04), m["trim"])
    # Sloped standing-seam metal porch roof (from y = 3.55 at wall down to 2.95 at front eaves)
    b.slab(
        [(W - 0.28, pz0), (E + 0.28, pz0), (E + 0.28, pz1 + 0.26), (W - 0.28, pz1 + 0.26)],
        2.95, 3.55, m["roof_metal"], solid=True,
        bottom_y=[3.43, 3.43, 2.86, 2.86],
        top_y=[3.58, 3.58, 2.98, 2.98],
    )
    # Standing-seam roof ribs on the porch roof
    for i in range(13):
        rx = W - 0.10 + i * (WX + 0.20) / 12
        b.beam((rx, 3.59, pz0 + 0.05), (rx, 2.99, pz1 + 0.24), 0.035, 0.035, m["roof"])

    # --- Rear one-storey kitchen ell / mudroom (-Z, north-east corner, clears upper sill) ---
    ELL_TOP_N = 2.95
    ELL_TOP_S = 3.68
    ELL_DOOR_W, ELL_DOOR_H = 1.05, 2.15
    # North wall of ell (walk-in back doorway at x = 2.60)
    b.wall("x", ELL_Z0 + T / 2, ELL_X0, ELL_X1, ELL_TOP_N, m["siding"],
           gaps=[(2.60, ELL_DOOR_W, FLOOR_Y, FLOOR_Y + ELL_DOOR_H)], thick=T, bottom=FLOOR_Y)
    # Back doorway casing + wooden steps down to grade
    for sgn in (-1, 1):
        b.box((2.60 + sgn * (ELL_DOOR_W / 2 + 0.06), FLOOR_Y + ELL_DOOR_H / 2, ELL_Z0 - 0.02), (0.12, ELL_DOOR_H, 0.08), m["trim"])
    b.box((2.60, FLOOR_Y + ELL_DOOR_H + 0.08, ELL_Z0 - 0.02), (ELL_DOOR_W + 0.28, 0.16, 0.08), m["trim"])
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        sz = ELL_Z0 - 0.20 - k * 0.30
        b.box((2.60, sy / 2, sz), (1.35, sy + 0.08, 0.32), m["porch_deck"], solid=True)
    # West and East side walls of ell (sloping up to main back wall, with a side window on east)
    b.wall("z", ELL_X0 + T / 2, ELL_Z0 + T, ELL_Z1, ELL_TOP_N, m["siding"], thick=T, bottom=FLOOR_Y)
    b.wall("z", ELL_X1 - T / 2, ELL_Z0 + T, ELL_Z1, ELL_TOP_N, m["siding"],
           gaps=[(ell_cz, 0.95, GF_SILL, GF_HEAD)], thick=T, bottom=FLOOR_Y)
    window("z", ELL_X1 - T / 2, 1, ell_cz, GF_SILL, GF_HEAD, 0.95, shutters=False)
    # Triangular upper side cheeks closing the shed-roof slope
    for x0, x1 in ((ELL_X0, ELL_X0 + T), (ELL_X1 - T, ELL_X1)):
        b.slab(
            [(x0, ELL_Z0), (x1, ELL_Z0), (x1, ELL_Z1), (x0, ELL_Z1)],
            ELL_TOP_N, ELL_TOP_S, m["siding"], solid=True,
            bottom_y=[ELL_TOP_N, ELL_TOP_N, ELL_TOP_N, ELL_TOP_N],
            top_y=[ELL_TOP_N + 0.02, ELL_TOP_N + 0.02, ELL_TOP_S, ELL_TOP_S],
        )
    # Shed roof over the rear ell
    b.slab(
        [(ELL_X0 - 0.25, ELL_Z0 - 0.25), (ELL_X1 + 0.25, ELL_Z0 - 0.25),
         (ELL_X1 + 0.25, ELL_Z1 + 0.05), (ELL_X0 - 0.25, ELL_Z1 + 0.05)],
        ELL_TOP_N, ELL_TOP_S + 0.16, m["roof_metal"], solid=True,
        bottom_y=[ELL_TOP_N - 0.04, ELL_TOP_N - 0.04, ELL_TOP_S - 0.02, ELL_TOP_S - 0.02],
        top_y=[ELL_TOP_N + 0.10, ELL_TOP_N + 0.10, ELL_TOP_S + 0.14, ELL_TOP_S + 0.14],
    )

    notes = (
        "Midwest kit two-storey white clapboard farmhouse (10.0 x 7.6 m main shell, eaves 5.95 m, "
        "gable ridge 9.10 m, full 2.4 m front porch with steps, 4.4 x 2.6 m rear mudroom ell). "
        "Walk-in front (1.15 x 2.25 m) and back (1.05 x 2.15 m) doorways; raised on a 0.45 m brick "
        "foundation (-0.50 m below grade). Front faces +Z; zero on ground at main shell centre. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_farmhouse", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_farmhouse", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 4.2, 0.4)))


if __name__ == "__main__":
    build()
