"""Midwest Kit: American Foursquare two-and-a-half-storey house with pyramidal hipped roof,
centred hipped front dormer, full-width front porch, side bay window, and walkable interior.

Run with:  python3 art/build.py kit_foursquare
Writes mods/base/models/kit_foursquare.glb and art/data/kit_foursquare.json.

A classic 1915 American Midwest Foursquare (9.2 x 9.2 m cubic two-storey plan plus a 2.5 m
deep full-width covered front porch; raised limestone basement to 0.70 m, eaves 6.45 m,
pyramidal hip roof peak 9.55 m):
  * Muted Midwest slate-blue horizontal clapboard siding, crisp white corner boards, belt
    trim, and porch columns, deep overhanging four-slope hipped roof with a centred hipped
    front attic dormer and interior red-brick chimney.
  * Classic asymmetrical Foursquare front elevation (wide parlour window left, open walk-in
    1.15 x 2.25 m front doorway right) under a full-width hipped front porch with balustrade
    and offset front steps; projecting east-side dining bay window; rear stoop and open
    walk-in back doorway (1.05 x 2.15 m).
  * Walkable four-room ground floor with oak planks, cased interior doorways, and brick hearth.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front porch and
dormer face +Z). Zero on ground at grade in the centre of the 9.2 x 9.2 m square shell.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "siding": "#8fa3ad",
    "siding_line": "#768a94",
    "trim": "#f4f2eb",
    "roof": "#3b4044",
    "roof_dark": "#282c2f",
    "limestone": "#b2ac9d",
    "limestone_dark": "#8e887a",
    "brick": "#8d4938",
    "glass": "#24333b",
    "porch_deck": "#7d7970",
    "floor": "#886643",
    "plaster": "#ede8dc",
    "door": "#4a3322",
    "dark": "#1d1f21",
}

WX, WZ = 9.20, 9.20                # iconic square Foursquare plan (9.2 x 9.2 m)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.24
FLOOR_Y = 0.70                     # raised over rusticated limestone basement
FLOOR2_Y = 3.60                    # second-floor slab top
EAVES = 6.45
PEAK_Y = 9.55                      # pyramidal hip roof apex
PORCH_D = 2.50                     # front porch z = +4.60 .. +7.10


def build():
    oc.reset()
    shiny = ("glass",)
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_foursquare")
    b.first = m["siding"]

    # --- Rusticated limestone basement foundation (-0.50 .. +0.70 m) & interior oak floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.16, FLOOR_Y + 0.50, WZ + 0.16), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y - 0.02, 0.0), (WX + 0.24, 0.08, WZ + 0.24), m["limestone_dark"])
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["floor"])
    # Small basement windows along W and E sides
    for sx in (W - 0.09, E + 0.09):
        for bz in (-2.4, 2.4):
            b.box((sx, 0.36, bz), (0.04, 0.34, 0.86), m["glass"])
            b.box((sx, 0.36, bz), (0.06, 0.38, 0.04), m["trim"])

    # --- Window helper (tall Foursquare 1-over-1 / 2-over-1 double-hung windows) ---
    def window(axis, at, out, mid, sill, head, width=1.12, double=False):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.05, face + out * 0.03), (width + 0.24, 0.10, 0.10), m["trim"])
            b.box((mid, head + 0.07, face + out * 0.03), (width + 0.28, 0.14, 0.09), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.06), yc, face + out * 0.015), (0.12, h + 0.04, 0.05), m["trim"])
            b.box((mid, yc, face - out * 0.02), (width, 0.05, 0.04), m["trim"])
            if double:
                b.box((mid, yc, face - out * 0.01), (0.09, h, 0.06), m["trim"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.03, sill - 0.05, mid), (0.10, 0.10, width + 0.24), m["trim"])
            b.box((face + out * 0.03, head + 0.07, mid), (0.09, 0.14, width + 0.28), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.015, yc, mid + sgn * (width / 2 + 0.06)), (0.05, h + 0.04, 0.12), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.05, width), m["trim"])
            if double:
                b.box((face - out * 0.01, yc, mid), (0.06, h, 0.09), m["trim"])

    # --- Two-storey exterior walls (built in two storey bands so stacked openings stay clean) ---
    GF_SILL, GF_HEAD = FLOOR_Y + 0.78, FLOOR_Y + 2.30
    UF_SILL, UF_HEAD = FLOOR2_Y + 0.72, FLOOR2_Y + 2.15
    DOOR_X, DOOR_W, DOOR_H = 1.95, 1.15, 2.25

    # Front wall (+Z = +4.60): wide parlour picture window left, open doorway right; 3 balanced windows upstairs
    f_gf = [(-1.80, 2.20, GF_SILL, GF_HEAD), (DOOR_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H)]
    f_uf = [(-2.55, 1.10, UF_SILL, UF_HEAD), (0.0, 1.10, UF_SILL, UF_HEAD), (2.55, 1.10, UF_SILL, UF_HEAD)]
    b.wall("x", S - T / 2, W, E, FLOOR2_Y, m["siding"], gaps=f_gf, thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=f_uf, thick=T, bottom=FLOOR2_Y)
    window("x", S - T / 2, 1, -1.80, GF_SILL, GF_HEAD, 2.20, double=True)
    for ux in (-2.55, 0.0, 2.55):
        window("x", S - T / 2, 1, ux, UF_SILL, UF_HEAD, 1.10)
    for sgn in (-1, 1):
        b.box((DOOR_X + sgn * (DOOR_W / 2 + 0.07), FLOOR_Y + DOOR_H / 2, S + 0.02), (0.14, DOOR_H, 0.08), m["trim"])
    b.box((DOOR_X, FLOOR_Y + DOOR_H + 0.09, S + 0.02), (DOOR_W + 0.34, 0.18, 0.08), m["trim"])

    # Back wall (-Z = -4.60): open back kitchen doorway (x = -2.20, 1.05 x 2.15 m) + rear windows
    b_gf = [(-2.20, 1.05, FLOOR_Y, FLOOR_Y + 2.15), (1.40, 1.85, GF_SILL + 0.15, GF_HEAD)]
    b_uf = [(-2.30, 1.08, UF_SILL, UF_HEAD), (2.10, 1.08, UF_SILL, UF_HEAD)]
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["siding"], gaps=b_gf, thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=b_uf, thick=T, bottom=FLOOR2_Y)
    window("x", N + T / 2, -1, 1.40, GF_SILL + 0.15, GF_HEAD, 1.85, double=True)
    for ux in (-2.30, 2.10):
        window("x", N + T / 2, -1, ux, UF_SILL, UF_HEAD, 1.08)
    # Rear covered back stoop & steps at x = -2.20
    for sgn in (-1, 1):
        b.box((-2.20 + sgn * 0.59, FLOOR_Y + 1.075, N - 0.02), (0.10, 2.15, 0.08), m["trim"])
    b.box((-2.20, FLOOR_Y + 2.21, N - 0.02), (1.30, 0.12, 0.08), m["trim"])
    b.box((-2.20, (FLOOR_Y - 0.35) / 2, N - 0.72), (1.85, FLOOR_Y + 0.35, 1.40), m["limestone"], solid=True)
    b.box((-2.20, FLOOR_Y - 0.02, N - 0.72), (1.92, 0.08, 1.46), m["porch_deck"])
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 4.0)
        b.box((-2.20, sy / 2, N - 1.56 - k * 0.30), (1.50, sy + 0.06, 0.32), m["porch_deck"], solid=True)
    # Small bracketed hood over rear door (supported by two crisp white diagonal wall brackets)
    b.slab(
        [(-3.20, N - 1.35), (-1.20, N - 1.35), (-1.20, N), (-3.20, N)],
        FLOOR_Y + 2.35, FLOOR_Y + 2.85, m["roof"], solid=False,
        bottom_y=[FLOOR_Y + 2.35, FLOOR_Y + 2.35, FLOOR_Y + 2.75, FLOOR_Y + 2.75],
        top_y=[FLOOR_Y + 2.48, FLOOR_Y + 2.48, FLOOR_Y + 2.88, FLOOR_Y + 2.88],
    )
    for bx in (-3.02, -1.38):
        b.beam((bx, FLOOR_Y + 1.80, N - 0.02), (bx, FLOOR_Y + 2.42, N - 1.05), 0.08, 0.08, m["trim"])

    # West & East side walls: two windows per floor + projecting East dining bay window!
    w_gf = [(-2.05, 1.12, GF_SILL, GF_HEAD), (2.05, 1.12, GF_SILL, GF_HEAD)]
    w_uf = [(-2.05, 1.08, UF_SILL, UF_HEAD), (2.05, 1.08, UF_SILL, UF_HEAD)]
    b.wall("z", W + T / 2, N + T, S - T, FLOOR2_Y, m["siding"], gaps=w_gf, thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=w_uf, thick=T, bottom=FLOOR2_Y)
    for z in (-2.05, 2.05):
        window("z", W + T / 2, -1, z, GF_SILL, GF_HEAD, 1.12)
        window("z", W + T / 2, -1, z, UF_SILL, UF_HEAD, 1.08)

    e_gf = [(-1.80, 1.12, GF_SILL, GF_HEAD), (1.60, 2.20, GF_SILL, GF_HEAD)]
    e_uf = [(-1.95, 1.08, UF_SILL, UF_HEAD), (1.95, 1.08, UF_SILL, UF_HEAD)]
    b.wall("z", E - T / 2, N + T, S - T, FLOOR2_Y, m["siding"], gaps=e_gf, thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=e_uf, thick=T, bottom=FLOOR2_Y)
    window("z", E - T / 2, 1, -1.80, GF_SILL, GF_HEAD, 1.12)
    for z in (-1.95, 1.95):
        window("z", E - T / 2, 1, z, UF_SILL, UF_HEAD, 1.08)
    # Projecting East dining-room bay window (centred at z = 1.60, projects +0.62 m out of east wall)
    BAY_Z, BAY_W, BAY_D = 1.60, 2.50, 0.62
    b.box((E + BAY_D / 2, FLOOR_Y + 0.42, BAY_Z), (BAY_D, 0.84, BAY_W), m["siding"], solid=True)
    b.box((E + BAY_D / 2, FLOOR_Y - 0.04, BAY_Z), (BAY_D + 0.08, 0.14, BAY_W + 0.08), m["limestone"])
    # Three supporting timber corbel brackets under the projecting dining bay window
    for bz in (BAY_Z - 0.95, BAY_Z, BAY_Z + 0.95):
        b.beam((E + 0.02, FLOOR_Y - 0.42, bz), (E + BAY_D - 0.06, FLOOR_Y - 0.06, bz), 0.10, 0.10, m["trim"])
    b.box((E + BAY_D - 0.04, (GF_SILL + GF_HEAD) / 2, BAY_Z), (0.08, GF_HEAD - GF_SILL, BAY_W - 0.30), m["glass"])
    b.hit((E + BAY_D / 2, (GF_SILL + GF_HEAD) / 2, BAY_Z), (BAY_D, GF_HEAD - GF_SILL, BAY_W))
    for bz in (BAY_Z - BAY_W / 2 + 0.08, BAY_Z - 0.42, BAY_Z + 0.42, BAY_Z + BAY_W / 2 - 0.08):
        b.box((E + BAY_D, (GF_SILL + GF_HEAD) / 2, bz), (0.08, GF_HEAD - GF_SILL + 0.08, 0.10), m["trim"])
    for sz in (-BAY_W / 2 + 0.05, BAY_W / 2 - 0.05):
        b.box((E + BAY_D / 2, (GF_SILL + GF_HEAD) / 2, BAY_Z + sz), (BAY_D, GF_HEAD - GF_SILL, 0.10), m["siding"])
    # Sloped little hipped roof cap over the bay window
    b.slab(
        [(E, BAY_Z - BAY_W / 2 - 0.15), (E + BAY_D + 0.18, BAY_Z - BAY_W / 2 - 0.15),
         (E + BAY_D + 0.18, BAY_Z + BAY_W / 2 + 0.15), (E, BAY_Z + BAY_W / 2 + 0.15)],
        GF_HEAD, GF_HEAD + 0.50, m["roof"], solid=False,
        bottom_y=[GF_HEAD + 0.38, GF_HEAD + 0.02, GF_HEAD + 0.02, GF_HEAD + 0.38],
        top_y=[GF_HEAD + 0.50, GF_HEAD + 0.14, GF_HEAD + 0.14, GF_HEAD + 0.50],
    )

    # Clapboard horizontal shadow courses (broken at every opening) + white corner boards & belt band
    clap_ys = [FLOOR_Y + 0.42 + 0.38 * k for k in range(15) if FLOOR_Y + 0.42 + 0.38 * k < EAVES - 0.25]
    for cy in clap_ys:
        fg = f_gf if cy < FLOOR2_Y else f_uf
        bg = b_gf if cy < FLOOR2_Y else b_uf
        wg = w_gf if cy < FLOOR2_Y else w_uf
        eg = e_gf if cy < FLOOR2_Y else e_uf
        for p0, p1, y0, y1 in wall_pieces(W + 0.2, E - 0.2, cy - 0.01, cy + 0.01, fg):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, S + 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(W + 0.2, E - 0.2, cy - 0.01, cy + 0.01, bg):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, N - 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.2, S - 0.2, cy - 0.01, cy + 0.01, wg):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.2, S - 0.2, cy - 0.01, cy + 0.01, eg):
            if y1 > y0:
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
    # White horizontal storey belt band & vertical corner trim boards
    b.box((0.0, FLOOR2_Y - 0.08, 0.0), (WX + 0.08, 0.16, WZ + 0.08), m["trim"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.08 if sx == W else -0.08), (FLOOR_Y + EAVES) / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.18, EAVES - FLOOR_Y, 0.06), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), (FLOOR_Y + EAVES) / 2, sz + (0.08 if sz == N else -0.08)),
                  (0.06, EAVES - FLOOR_Y, 0.18), m["trim"])
    # Eave soffit frieze band
    b.box((0.0, EAVES - 0.14, 0.0), (WX + 0.12, 0.28, WZ + 0.12), m["trim"])

    # --- Full-width covered front porch (+Z = +4.60 .. +7.10) with hipped porch roof ---
    pz0, pz1 = S, S + PORCH_D
    pcz = (pz0 + pz1) / 2
    b.box((0.0, (FLOOR_Y - 0.40) / 2, pcz), (WX + 0.06, FLOOR_Y + 0.40, PORCH_D + 0.04), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, pcz), (WX + 0.14, 0.10, PORCH_D + 0.12), m["porch_deck"], solid=True)
    # Four sturdy square paneled Foursquare porch columns (framing steps at x = +0.95 and +2.95)
    P_TOP = 3.05
    for px in (-4.42, -1.75, 0.92, 2.98, 4.42):
        b.box((px, (FLOOR_Y + P_TOP) / 2, pz1 - 0.16), (0.28, P_TOP - FLOOR_Y, 0.28), m["trim"], solid=True)
        b.box((px, FLOOR_Y + 0.42, pz1 - 0.16), (0.36, 0.84, 0.36), m["trim"])
        b.box((px, P_TOP - 0.08, pz1 - 0.16), (0.36, 0.16, 0.36), m["trim"])
    # Porch balustrade (broken cleanly at offset step opening x = +0.92 .. +2.98 aligned with DOOR_X = 1.95!)
    for x0, x1 in ((-4.42, 0.92), (2.98, 4.42)):
        mx, sp = (x0 + x1) / 2, x1 - x0
        b.box((mx, FLOOR_Y + 0.84, pz1 - 0.16), (sp, 0.08, 0.10), m["trim"], solid=True)
        b.box((mx, FLOOR_Y + 0.14, pz1 - 0.16), (sp, 0.06, 0.08), m["trim"])
        nb = max(3, int(sp / 0.24))
        for i in range(1, nb):
            b.box((x0 + i * sp / nb, FLOOR_Y + 0.49, pz1 - 0.16), (0.045, 0.66, 0.045), m["trim"])
    for sx in (-4.42, 4.42):
        b.box((sx, FLOOR_Y + 0.84, pcz), (0.10, 0.08, PORCH_D - 0.20), m["trim"], solid=True)
        b.box((sx, FLOOR_Y + 0.14, pcz), (0.08, 0.06, PORCH_D - 0.20), m["trim"])
        for i in range(1, 9):
            b.box((sx, FLOOR_Y + 0.49, pz0 + i * (PORCH_D - 0.18) / 9), (0.045, 0.66, 0.045), m["trim"])
    # Porch header beam + wide front steps aligned with front doorway (x = 1.95)
    b.box((0.0, P_TOP + 0.14, pz1 - 0.16), (WX + 0.12, 0.28, 0.26), m["trim"], solid=True)
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 4.0)
        sz = pz1 + 0.20 + k * 0.34
        b.box((DOOR_X, sy / 2, sz), (2.02, sy + 0.06, 0.36), m["porch_deck"], solid=True)
    # Classic hipped porch roof (prism tapering cleanly on front & sides from y = 3.24 up to 3.74 at wall)
    b.seen.prism((0.0, -(pcz + 0.12), P_TOP + 0.24, WX + 0.68, PORCH_D + 0.56),
                 (0.0, -(pz0 + 0.20), P_TOP + 0.82, WX - 1.60, 0.36), m["roof"])
    b.solid.prism((0.0, -(pcz + 0.12), P_TOP + 0.24, WX + 0.68, PORCH_D + 0.56),
                  (0.0, -(pz0 + 0.20), P_TOP + 0.82, WX - 1.60, 0.36), b.first)

    # --- Signature pyramidal four-slope hipped main roof (overhanging 0.60 m on all 4 sides!) ---
    # Deep overhanging white box soffit + tapered hipped roof prism up to PEAK_Y = 9.55 m
    ROOF_W, ROOF_D = WX + 1.24, WZ + 1.24
    b.box((0.0, EAVES - 0.02, 0.0), (ROOF_W, 0.18, ROOF_D), m["trim"], solid=True)
    b.seen.prism((0.0, 0.0, EAVES + 0.06, ROOF_W + 0.06, ROOF_D + 0.06),
                 (0.0, 0.0, PEAK_Y, 0.34, 0.34), m["roof"])
    b.solid.prism((0.0, 0.0, EAVES + 0.06, ROOF_W + 0.06, ROOF_D + 0.06),
                  (0.0, 0.0, PEAK_Y, 0.34, 0.34), b.first)
    b.box((0.0, PEAK_Y + 0.05, 0.0), (0.44, 0.12, 0.44), m["roof_dark"])

    # --- Centred hipped-roof front attic dormer (+Z hip slope) ---
    DW = 2.65
    DZ_F = 2.95
    DZ_B = 0.70
    D_BOT = 7.42
    D_TOP = 8.48
    # Dormer box rising cleanly from the front hip slope (front face + side cheeks)
    b.box((0.0, (D_BOT + D_TOP) / 2, (DZ_B + DZ_F) / 2), (DW, D_TOP - D_BOT, DZ_F - DZ_B), m["siding"], solid=True)
    # Twin front dormer attic windows
    for dx in (-0.58, 0.58):
        b.box((dx, 7.98, DZ_F + 0.01), (0.82, 0.76, 0.04), m["glass"])
        b.box((dx, 7.98, DZ_F + 0.03), (0.82, 0.04, 0.03), m["trim"])
        b.box((dx, 7.98, DZ_F + 0.03), (0.04, 0.76, 0.03), m["trim"])
    b.box((0.0, 7.56, DZ_F + 0.04), (2.26, 0.09, 0.09), m["trim"])
    b.box((0.0, 8.40, DZ_F + 0.04), (2.32, 0.11, 0.09), m["trim"])
    for mx in (-1.04, 0.0, 1.04):
        b.box((mx, 7.98, DZ_F + 0.03), (0.10, 0.84, 0.06), m["trim"])
    # Mini overhanging hipped dormer roof (matching the main Foursquare hip!)
    b.box((0.0, D_TOP + 0.04, (DZ_B + DZ_F) / 2 + 0.12), (DW + 0.56, 0.10, (DZ_F - DZ_B) + 0.56), m["trim"])
    b.seen.prism((0.0, -((DZ_B + DZ_F) / 2 + 0.12), D_TOP + 0.08, DW + 0.60, (DZ_F - DZ_B) + 0.60),
                 (0.0, -((DZ_B + DZ_F) / 2 - 0.20), D_TOP + 0.82, 0.24, 0.24), m["roof"])

    # Red-brick interior chimney rising cleanly through the west-rear hip slope
    b.box((-2.25, 8.85, -1.65), (0.82, 2.30, 0.82), m["brick"], solid=True)
    b.box((-2.25, 10.04, -1.65), (0.94, 0.12, 0.94), m["limestone"])

    # --- Walkable four-room Foursquare ground floor (second-floor ceiling + cross partitions + hearth) ---
    b.box((0.0, FLOOR2_Y - 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["plaster"], solid=True)
    # Foursquare cross-plan partitions with wide open cased doorways into all 4 quadrants!
    b.wall("z", 0.45, N + T, S - T, FLOOR2_Y - 0.20, m["plaster"],
           gaps=[(-2.20, 1.40, FLOOR_Y, FLOOR_Y + 2.25), (2.20, 1.85, FLOOR_Y, FLOOR_Y + 2.25)],
           thick=0.16, bottom=FLOOR_Y)
    b.wall("x", -0.20, W + T, E - T, FLOOR2_Y - 0.20, m["plaster"],
           gaps=[(-2.10, 1.80, FLOOR_Y, FLOOR_Y + 2.25), (2.20, 1.40, FLOOR_Y, FLOOR_Y + 2.25)],
           thick=0.16, bottom=FLOOR_Y)
    # Parlour brick hearth on the west wall
    b.box((W + T + 0.24, FLOOR_Y + 1.30, 0.0), (0.48, 2.60, 1.65), m["brick"], solid=True)
    b.box((W + T + 0.49, FLOOR_Y + 0.52, 0.0), (0.05, 0.88, 0.90), m["dark"])
    b.box((W + T + 0.52, FLOOR_Y + 1.12, 0.0), (0.14, 0.12, 1.78), m["door"])

    notes = (
        "Midwest kit American Foursquare two-and-a-half-storey house (9.2 x 9.2 m square plan "
        "plus 2.5 m full-width covered front porch; raised limestone basement to 0.70 m, eaves "
        "6.45 m, pyramidal hipped roof peak 9.55 m): muted slate-blue clapboard siding, crisp "
        "white trim and storey belt band, centred hipped front attic dormer, projecting east "
        "dining bay window, full-width hipped front porch with offset steps, red-brick chimney, "
        "open walk-in front (1.15 x 2.25 m) and rear (1.05 x 2.15 m) doorways, and walkable "
        "four-room cross-plan ground floor with hearth. Front faces +Z; zero on ground at centre. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_foursquare", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_foursquare", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 4.4, 0.5)))


if __name__ == "__main__":
    build()
