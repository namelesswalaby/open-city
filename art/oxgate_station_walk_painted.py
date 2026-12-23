"""The painted Union Station north covered passenger walkway and taxi shelter: today's `oxgate_station_walk`
(15.8 m brick-paved step-free promenade from the +Z taxi loop to the -Z station platform, west brick-and-glass
windbreak with 2.2 m car-park opening, open east cast-iron colonnade, flared front-east waiting alcove with oak
bench, timetable board and projecting brass depot clock under dark-slate gable canopies) drawn the painted way.

Same step-free deck, mid-walk west opening, waiting alcove, bench, clearances and solid shape as today's model,
which is not changed. Herringbone brick pavers, yellow tactile warning domes, depot brick courses, mullioned
windscreens, ruled timetable sheet, depot clock dial and slate courses are paint. Includes
`oxgate_station_walk_painted_far`.

Run with:  python3 art/build.py oxgate_station_walk_painted
"""
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import numpy as np
import oc_build as oc
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix, ramp

NAME = "oxgate_station_walk_painted"
TODAY = "oxgate_station_walk"
FLOOR_Y = 0.04
EAVE = 3.05


def beam(k, a, b, w, h, uv, caps=False, end_uv=None):
    """Outward-wound four-sided box beam between game points a and b; u runs along the beam."""
    pa, pb = np.array(a, float), np.array(b, float)
    v = pb - pa
    L = float(np.linalg.norm(v))
    if L < 1e-6:
        return
    d = v / L
    ref = np.array((0.0, 1.0, 0.0)) if abs(d[1]) < 0.99 else np.array((0.0, 0.0, 1.0))
    right = np.cross(ref, d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    c = [
        -right * (w / 2) + up * (h / 2),
        right * (w / 2) + up * (h / 2),
        right * (w / 2) - up * (h / 2),
        -right * (w / 2) - up * (h / 2),
    ]
    for i in range(4):
        j = (i + 1) % 4
        k.quad([pa + c[i], pb + c[i], pb + c[j], pa + c[j]], uv)
    if caps:
        cu = end_uv or uv
        k.quad([pa + c[0], pa + c[3], pa + c[2], pa + c[1]], cu)
        k.quad([pb + c[1], pb + c[2], pb + c[3], pb + c[0]], cu)


def paint_tactile_strip(r, x0, y0, x1, y1):
    m = r.box(x0, y0, x1, y1)
    r.fill("#e2ad28", m)
    r.mottle(0.4, 0.2, 0.05)
    # Truncated warning domes grid
    dx = np.abs(((r.X - x0) / 0.065) % 1 - 0.5)
    dy = np.abs(((r.Y - y0) / 0.065) % 1 - 0.5)
    domes = m * (np.hypot(dx, dy) < 0.28)
    r.light(domes, "#fff0a8", 0.35)
    r.shade(m * (np.hypot(dx, dy) > 0.30) * (np.hypot(dx, dy) < 0.38), "#7a5810", 0.35)
    r.raised(x0, y0, x1, y1, 0.02)


def paint_paver_deck(r, mw, mh, tactile_at=None, bench_shadow=False):
    # Concrete curb border around warm depot clay pavers
    r.fill("#a8a49b")
    in_m = r.box(0.16, 0.14, mw - 0.16, mh - 0.14)
    r.fill("#98887c", in_m)
    # Brick paver grid
    row = np.floor(r.Y / 0.13)
    fx = ((r.X + (row % 2) * 0.12) / 0.24) % 1
    fy = (r.Y / 0.13) % 1
    joints = in_m * ((fx < 0.08) | (fy < 0.10))
    r.shade(joints, "#4a4038", 0.42)
    r.mottle(1.8, 2.2, 0.10)
    # Foot-traffic center aisle polish & damp edge stain
    r.light(in_m * np.clip(1 - np.abs(r.X - 1.80) / 0.95, 0, 1) * 0.5, "#d8cab8", 0.16)
    edge = np.minimum(np.minimum(r.X, mw - r.X), np.minimum(r.Y, mh - r.Y))
    r.shade(1 - ramp(edge, 0.0, 0.35), SOOT, 0.26)
    if bench_shadow:
        # Waiting alcove bench shadow along east wall (x = 3.8..4.6)
        r.shade(r.oval(4.25, mh * 0.5, 0.45, 1.45, 0.6), NIGHT, 0.32)
    if tactile_at == "north":
        # z = -7.76 on z = -8.00..+3.20 -> piece Y near mh (mh - 0.42 .. mh - 0.06)
        paint_tactile_strip(r, 0.20, mh - 0.42, mw - 0.20, mh - 0.06)
    elif tactile_at == "south":
        # z = +7.36 on z = +3.20..+7.60 -> piece Y near 0 (0.06 .. 0.42)
        paint_tactile_strip(r, 0.18, 0.06, mw - 0.18, 0.42)


def paint(png):
    s = Sheet(512, 768, ss=4, seed=5311)
    p = {}

    # 1. Two promenade paver decks: main walk (3.60 x 11.20 m) and flared taxi head (5.04 x 4.40 m)
    r = p["walk_deck"] = s.place(116, 360, 3.60, 11.20, name="walkway pavers")
    paint_paver_deck(r, 3.60, 11.20, tactile_at="north")

    r = p["head_deck"] = s.place(160, 140, 5.04, 4.40, name="pavilion pavers")
    paint_paver_deck(r, 5.04, 4.40, tactile_at="south", bench_shadow=True)

    # 2. Depot brick splash wall with limestone coping band (3.84 x 0.88 m)
    r = p["splash"] = s.place(160, 40, 3.84, 0.88, name="brick splash wall")
    op.brick(r, "#8c3b2b", course=0.09, length=0.23)
    r.fill("#d4cbb7", r.box(0, 0.79, 3.84, 0.88))
    r.light(r.box(0, 0.85, 3.84, 0.88), "#fffdf2", 0.35)
    r.shade(r.box(0, 0.74, 3.84, 0.79), SOOT, 0.48)
    op.weather(r, top=0.2, foot=0.45, runs=4)

    # 3. Mullioned depot glass windscreen panel (1.88 x 1.76 m) — outdoor glass, lights=False
    r = p["glass_screen"] = s.place(96, 90, 1.88, 1.76, name="glazed windscreen")
    r.fill("#223b31")
    for i in range(3):
        a = 0.07 + i * 0.59
        op.pane(r, a, 0.08, a + 0.53, 1.66, seed_x=i * 1.9, warm=0.32, lights=False)
        # Frosted lower modest band & mid transom rail
        r.light(r.box(a, 0.08, a + 0.53, 0.42), "#c8d8dc", 0.22)
        r.fill("#223b31", r.box(a, 1.18, a + 0.53, 1.23))
    r.raised(0, 0, 1.88, 1.76, 0.025)

    # 4. Alcove inner return windscreen with mounted ruled timetable board (1.20 x 1.76 m)
    r = p["alcove_back"] = s.place(64, 90, 1.20, 1.76, name="alcove timetable glass")
    r.fill("#223b31")
    for i in range(2):
        a = 0.06 + i * 0.56
        op.pane(r, a, 0.08, a + 0.52, 1.66, seed_x=4.2 + i, warm=0.35, lights=False)
    # Mounted iron-framed cream timetable board (0.92 x 0.74 m centered)
    r.shade(r.box(0.16, 0.36, 1.08, 1.14), NIGHT, 0.45)
    r.fill("#1d332a", r.box(0.14, 0.40, 1.06, 1.16))
    r.fill("#f4f0e4", r.box(0.20, 0.46, 1.00, 1.10))
    r.fill("#8c3b2b", r.box(0.22, 0.98, 0.98, 1.07))
    for col_x in (0.38, 0.58, 0.78):
        r.shade(r.box(col_x, 0.50, col_x + 0.012, 0.96), SOOT, 0.45)
    for row_y in np.arange(0.54, 0.96, 0.07):
        r.shade(r.box(0.23, row_y, 0.97, row_y + 0.015), "#54585c", 0.38)
    r.raised(0.14, 0.40, 1.06, 1.16, 0.02)

    # 5. Dark-slate canopy roof slopes & planked soffit underside
    r = p["slate_walk"] = s.place(112, 240, 2.30, 5.80, name="slate canopy roof")
    oh.roofing(r, "#343a43", row=0.18, tab=0.28, mend=1, moss=0.22)
    r = p["under_roof"] = s.place(80, 80, 2.80, 2.80, name="canopy soffit")
    oh.planks(r, "#6d4e33", 0.16, 0.2)
    r.shade(1.0, NIGHT, 0.18)

    # 6. Iron gable end tympanum with board-and-batten ribs & blank brass portal sign
    r = p["gable_end"] = s.place(160, 40, 5.60, 1.24, name="iron gable end")
    r.fill("#223b31")
    r.mottle(1.0, 0.4, 0.08)
    r.shade(((r.X / 0.22) % 1 < 0.14), NIGHT, 0.35)
    r.shade(1 - ramp(r.Y, 0.0, 0.18), NIGHT, 0.4)

    r = p["portal_sign"] = s.place(144, 24, 3.10, 0.44, name="portal sign board")
    r.fill("#c89c3a")
    r.fill("#223b31", r.box(0.04, 0.04, 3.06, 0.40))
    r.fill("#f4f0e4", r.box(0.09, 0.07, 3.01, 0.37))
    r.mottle(0.8, 0.2, 0.05)
    r.raised(0.09, 0.07, 3.01, 0.37, 0.02, sunk=True)

    # 7. Cast-iron column, limestone plinth, oak waiting bench, depot clock, globe lamp & litter bin
    r = p["iron_col"] = s.place(16, 112, 0.30, 2.55, name="cast iron column")
    r.fill("#243f34")
    r.mottle(0.15, 0.8, 0.08)
    r.light(r.box(0.05, 0, 0.11, 2.55), "#7ca390", 0.22)
    r.shade(r.box(0.21, 0, 0.30, 2.55), NIGHT, 0.38)
    for band_y in (0.08, 2.38):
        r.fill("#36594a", r.box(0, band_y, 0.30, band_y + 0.07))

    r = p["limestone"] = s.place(32, 32, 0.60, 0.60, name="limestone plinth")
    op.plaster(r, "#d5ccb8")
    r.light(r.box(0, 0.52, 0.60, 0.60), "#fffdf2", 0.28)
    r.shade(1 - ramp(r.Y, 0.0, 0.22), SOOT, 0.35)

    r = p["oak_bench"] = s.place(112, 24, 2.60, 0.48, name="oak waiting bench")
    oh.planks(r, "#855b38", 0.11, 0.35)
    r.light(r.oval(1.30, 0.24, 0.85, 0.18, 0.8), "#dfb98c", 0.16)

    r = p["clock"] = s.place(40, 40, 0.56, 0.56, name="depot clock face")
    r.fill("#223b31")
    dist = np.hypot(r.X - 0.28, r.Y - 0.28)
    r.fill("#c89c3a", dist <= 0.275)
    r.fill("#8c681e", (dist <= 0.235) & (dist >= 0.215))
    r.fill("#f7f4eb", dist < 0.218)
    for hr in range(12):
        ang = math.radians(hr * 30)
        x0, y0 = 0.28 + 0.165 * math.sin(ang), 0.28 + 0.165 * math.cos(ang)
        x1, y1 = 0.28 + 0.200 * math.sin(ang), 0.28 + 0.200 * math.cos(ang)
        r.fill("#1d2024", r.line(x0, y0, x1, y1, 0.016))
    # Hands at 4:12 (asymmetric)
    r.fill("#1d2024", r.line(0.28, 0.28, 0.38, 0.21, 0.020))
    r.fill("#1d2024", r.line(0.28, 0.28, 0.42, 0.35, 0.014))
    r.fill("#8c3b2b", dist < 0.022)
    op.glows(r, 0.08, 0.08, 0.48, 0.48)

    r = p["globe"] = s.place(24, 28, 0.26, 0.30, name="hanging globe lamp")
    r.fill("#c89c3a", r.box(0, 0.23, 0.26, 0.30))
    r.fill("#fff1bd", r.box(0, 0.0, 0.26, 0.23))
    r.light(r.oval(0.13, 0.12, 0.10, 0.09, 0.6), "#ffffff", 0.45)
    r.shade(1 - ramp(np.minimum(r.X, 0.26 - r.X), 0.0, 0.05), "#c9a85c", 0.35)
    op.glows(r, 0.02, 0.02, 0.24, 0.22)

    r = p["bin"] = s.place(24, 36, 0.44, 0.76, name="station litter bin")
    r.fill("#223b31")
    r.shade(((r.X / 0.075) % 1 < 0.35) * r.box(0, 0.04, 0.44, 0.68), NIGHT, 0.35)
    r.fill("#c89c3a", r.box(0, 0.68, 0.44, 0.76))
    r.fill("#14181a", r.box(0.08, 0.52, 0.36, 0.64))

    p.update(oh.swatches(s, dict(
        concrete="#b0aca2",
        iron="#223b31",
        brass="#c89c3a",
        dark="#181c20",
    )))
    s.save(png)
    return s, p


def add_gable_tympanum(k, z_at, x_mid, half_w, y0, y1, way, uv):
    pts = (
        [(x_mid - half_w, y0, z_at), (x_mid + half_w, y0, z_at), (x_mid + 0.03, y1, z_at), (x_mid - 0.03, y1, z_at)]
        if way == "south"
        else [(x_mid + half_w, y0, z_at), (x_mid - half_w, y0, z_at), (x_mid - 0.03, y1, z_at), (x_mid + 0.03, y1, z_at)]
    )
    k.quad(pts, uv)


def build_near(s, p):
    k = Skin(s)
    conc = p["concrete"].uv()
    lime = p["limestone"].uv()
    col_uv = p["iron_col"].uv()
    iron = p["iron"].uv()
    brass = p["brass"].uv()
    splash = p["splash"].uv()
    gscreen = p["glass_screen"].uv()

    # 1. Step-free promenade decks & footings
    k.box(-2.02, 1.62, -0.40, FLOOR_Y, -8.02, 3.20, conc, "NEWU", uvs={"U": p["walk_deck"].uv()})
    k.box(-2.02, 3.06, -0.40, FLOOR_Y, 3.20, 7.62, conc, "NSEWU", uvs={"U": p["head_deck"].uv()})

    # 2. West (-X, xw = -1.84) colonnade, brick splash walls (leaving -2.56..-0.24 open!) & glazed screens
    xw = -1.84
    for zp_w in (-7.84, -5.20, -2.56, -0.24, 3.20, 5.40, 7.44):
        k.box(xw - 0.17, xw + 0.17, FLOOR_Y, 0.60, zp_w - 0.17, zp_w + 0.17, lime, "NSEWU")
        k.box(xw - 0.075, xw + 0.075, 0.60, EAVE, zp_w - 0.075, zp_w + 0.075, col_uv, "NSEW")
        if zp_w < 7.0:
            beam(k, (xw, EAVE - 0.52, zp_w), (xw, EAVE - 0.08, zp_w + 0.44), 0.07, 0.07, iron)

    for za_w, zb_w in ((-7.70, -2.70), (-0.10, 7.30)):
        k.box(xw - 0.13, xw + 0.13, FLOOR_Y, 0.92, za_w, zb_w, splash, "NSEWU", uvs={"U": lime})

    for za_g, zb_g in ((-7.68, -5.36), (3.36, 5.24), (5.56, 7.28)):
        k.box(xw - 0.035, xw + 0.035, 0.92, 2.74, za_g, zb_g, iron, "EWU",
              uvs={"E": gscreen, "W": op.flip(gscreen)})

    # 3. East (+X) open cast-iron colonnade (xe_walk = 1.44) & flared waiting alcove (xe_pav = 2.88)
    xe_walk = 1.44
    for zp_e in (-7.84, -5.20, -2.56, 0.08, 3.04):
        k.box(xe_walk - 0.16, xe_walk + 0.16, FLOOR_Y, 0.52, zp_e - 0.16, zp_e + 0.16, lime, "NSEWU")
        k.box(xe_walk - 0.075, xe_walk + 0.075, 0.52, EAVE, zp_e - 0.075, zp_e + 0.075, col_uv, "NSEW")
        beam(k, (xe_walk, EAVE - 0.48, zp_e), (xe_walk - 0.44, EAVE - 0.08, zp_e), 0.07, 0.07, iron)

    xe_pav = 2.88
    for zp_p in (3.28, 5.36, 7.44):
        k.box(xe_pav - 0.17, xe_pav + 0.17, FLOOR_Y, 0.60, zp_p - 0.17, zp_p + 0.17, lime, "NSEWU")
        k.box(xe_pav - 0.075, xe_pav + 0.075, 0.60, EAVE, zp_p - 0.075, zp_p + 0.075, col_uv, "NSEW")

    k.box(xe_pav - 0.13, xe_pav + 0.13, FLOOR_Y, 0.92, 3.44, 7.28, splash, "NSEWU", uvs={"U": lime})
    for za_pg, zb_pg in ((3.44, 5.20), (5.52, 7.28)):
        k.box(xe_pav - 0.035, xe_pav + 0.035, 0.92, 2.74, za_pg, zb_pg, iron, "EWU",
              uvs={"W": gscreen, "E": op.flip(gscreen)})

    # North return wall of flared east waiting pocket (z = 3.28, x = 1.56..2.76) with timetable board on +Z
    sp_short = p["splash"].uv(0, 0, 1.20, 0.88)
    k.box(1.56, 2.76, FLOOR_Y, 0.92, 3.15, 3.41, sp_short, "NSU", uvs={"U": lime})
    ab = p["alcove_back"].uv()
    k.box(1.58, 2.74, 0.92, 2.74, 3.25, 3.31, iron, "NSU",
          uvs={"S": ab, "N": p["glass_screen"].uv(0, 0, 1.16, 1.76)})

    # Oak station waiting bench inside flared east waiting pocket
    oak = p["oak_bench"].uv()
    k.box(2.15, 2.61, FLOOR_Y + 0.40, FLOOR_Y + 0.46, 4.06, 6.66, oak, "NSEWUD")
    k.box(2.61, 2.67, FLOOR_Y + 0.48, FLOOR_Y + 0.96, 4.06, 6.66, oak, "NSEWU")
    for lz_b in (4.30, 6.42):
        k.box(2.17, 2.59, FLOOR_Y, FLOOR_Y + 0.40, lz_b - 0.05, lz_b + 0.05, iron, "NSEW")

    # Projecting double-sided brass & iron depot bracket clock (+2.88, y = 2.42, z = 7.98)
    beam(k, (2.88, 2.70, 7.44), (2.88, 2.70, 8.04), 0.07, 0.07, iron, caps=True)
    beam(k, (2.88, 2.36, 7.44), (2.88, 2.68, 7.90), 0.05, 0.05, iron)
    clk = p["clock"].uv()
    k.box(2.81, 2.95, 2.15, 2.69, 7.71, 8.25, brass, "NSEWUD", uvs={"E": clk, "W": clk})

    # 4. Overhead iron eaves plates, cross-ties & dark-slate gable canopy roofs
    k.box(xw - 0.09, xw + 0.09, EAVE - 0.08, EAVE + 0.08, -8.00, 7.60, iron, "EWUD")
    k.box(xe_walk - 0.09, xe_walk + 0.09, EAVE - 0.08, EAVE + 0.08, -8.00, 3.20, iron, "EWUD")
    k.box(xe_pav - 0.09, xe_pav + 0.09, EAVE - 0.08, EAVE + 0.08, 3.16, 7.56, iron, "EWUD")
    for zt_tie in (-7.84, -5.20, -2.56, 0.08, 3.04):
        beam(k, (-1.78, EAVE, zt_tie), (1.38, EAVE, zt_tie), 0.14, 0.14, iron)
    for zt_pav in (3.28, 5.36, 7.44):
        beam(k, (-1.78, EAVE, zt_pav), (2.82, EAVE, zt_pav), 0.14, 0.14, iron)

    # Main walkway gable canopy (-8.26..+3.30, half=2.08, 3.13->4.05)
    oh.gable_roof(k, p["slate_walk"], p["iron"], "z", -0.20, -8.26, 3.30, 2.08, 3.13, 4.05,
                  thick=0.12, under=p["under_roof"], board=0.14)
    gend = p["gable_end"].uv()
    add_gable_tympanum(k, -8.00, -0.20, 1.90, EAVE + 0.04, 3.98, "north", p["gable_end"].uv(0, 0, 3.80, 0.94))

    # Wider front drop-off pavilion gable canopy (+3.10..+7.86, half=2.80, 3.13->4.29)
    oh.gable_roof(k, p["slate_walk"], p["iron"], "z", 0.52, 3.10, 7.86, 2.80, 3.13, 4.29,
                  thick=0.12, under=p["under_roof"], board=0.14)
    add_gable_tympanum(k, 7.56, 0.52, 2.55, EAVE + 0.04, 4.22, "south", gend)
    add_gable_tympanum(k, 3.24, 0.52, 2.55, EAVE + 0.04, 4.22, "north", gend)

    # Blank portal sign_panel headers (+Z and -Z)
    psign = p["portal_sign"].uv()
    k.box(-1.03, 2.07, EAVE + 0.20, EAVE + 0.64, 7.86, 7.95, brass, "NSEWUD", uvs={"S": psign})
    k.box(-1.45, 1.05, EAVE + 0.16, EAVE + 0.56, -8.35, -8.26, brass, "NSEWUD", uvs={"N": psign})

    # 5 warm hanging station globe lamps
    gl_uv = p["globe"].uv()
    for lx_l, lz_l in ((-0.20, -6.50), (-0.20, -3.85), (-0.20, -1.20), (-0.20, 1.55), (0.45, 5.40)):
        k.box(lx_l - 0.025, lx_l + 0.025, EAVE - 0.28, EAVE + 0.04, lz_l - 0.025, lz_l + 0.025, brass, "NSEW")
        k.box(lx_l - 0.13, lx_l + 0.13, EAVE - 0.54, EAVE - 0.26, lz_l - 0.13, lz_l + 0.13, gl_uv, "NSEWUD",
              uvs={"U": brass, "D": gl_uv})

    # Round/square fluted station litter bin beside platform end post (+1.08, z = -7.25)
    k.box(0.86, 1.30, FLOOR_Y, FLOOR_Y + 0.76, -7.47, -7.03, p["bin"].uv(), "NSEWU",
          uvs={"U": p["dark"].uv()})

    k.bake(strength=0.50, reach=3.2)
    return k


def build_far(s, p):
    """Low-triangle distance LOD (~92 triangles, 1 surface) keeping open east colonnade, west walls and twin gable roofs."""
    k = Skin(s)
    conc = p["concrete"].uv()
    splash = p["splash"].uv()
    gscreen = p["glass_screen"].uv()
    col_uv = p["iron_col"].uv()
    gend = p["gable_end"].uv()
    psign = p["portal_sign"].uv()

    # Promenade slabs (18 tris)
    k.box(-2.02, 1.62, -0.30, FLOOR_Y, -8.02, 3.20, conc, "NEWU", uvs={"U": p["walk_deck"].uv()})
    k.box(-2.02, 3.06, -0.30, FLOOR_Y, 3.20, 7.62, conc, "NSEWU", uvs={"U": p["head_deck"].uv()})

    # West splash walls + glass bays (20 tris)
    xw = -1.84
    k.box(xw - 0.12, xw + 0.12, FLOOR_Y, 0.92, -7.84, -2.56, splash, "EW")
    k.box(xw - 0.12, xw + 0.12, FLOOR_Y, 0.92, -0.24, 7.44, splash, "EW")
    k.box(xw - 0.04, xw + 0.04, 0.92, EAVE, -7.84, -5.20, gscreen, "EW")
    k.box(xw - 0.04, xw + 0.04, 0.92, EAVE, 3.20, 7.44, gscreen, "EW")

    # Flared east waiting alcove wall (8 tris) + 4 outer east colonnade posts (16 tris)
    xe_pav = 2.88
    k.box(xe_pav - 0.12, xe_pav + 0.12, FLOOR_Y, 0.92, 3.28, 7.44, splash, "EW")
    k.box(xe_pav - 0.04, xe_pav + 0.04, 0.92, EAVE, 3.28, 7.44, gscreen, "EW")
    for px, pz in ((1.44, -7.84), (1.44, -2.56), (1.44, 3.04), (-1.84, -2.56)):
        k.box(px - 0.10, px + 0.10, FLOOR_Y, EAVE, pz - 0.10, pz + 0.10, col_uv, "EW")

    # Twin dark-slate gable canopies (20 + 6 = 26 tris) + 2 portal sign faces (4 tris)
    oh.gable_roof(k, p["slate_walk"], p["iron"], "z", -0.20, -8.26, 3.30, 2.08, 3.13, 4.05,
                  thick=0.12, far=True, board=0.14)
    oh.gable_roof(k, p["slate_walk"], p["iron"], "z", 0.52, 3.10, 7.86, 2.80, 3.13, 4.29,
                  thick=0.12, far=True, board=0.14)
    add_gable_tympanum(k, -8.00, -0.20, 1.90, EAVE, 3.98, "north", gend)
    add_gable_tympanum(k, 7.56, 0.52, 2.55, EAVE, 4.22, "south", gend)
    k.south(-1.03, 2.07, EAVE + 0.20, EAVE + 0.64, 7.92, psign)
    k.north(-1.45, 1.05, EAVE + 0.16, EAVE + 0.56, -8.32, psign)

    k.bake(strength=0.25, inset=0.9)
    return k


def main():
    oc.reset()
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    solid = op.borrow_solid(importlib.import_module(TODAY), NAME)
    s, p = paint(png)
    k = build_near(s, p)
    k.make(NAME, png)
    solid.name = "solid-colonly"
    op.export_painted(
        NAME,
        ROOT,
        "The painted Union Station north covered passenger walkway and taxi drop-off shelter: brick-paved "
        "promenade with yellow tactile strips, west brick-and-glass windbreak with mid-walk opening, open east "
        "cast-iron colonnade, flared waiting alcove with oak bench, timetable board and depot clock under "
        "dark-slate gable canopies. One role, `painted`, in its own colors. Same solid shape as oxgate_station_walk.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted station covered walkway, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
