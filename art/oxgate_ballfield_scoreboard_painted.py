"""The painted municipal ballfield outfield scoreboard and booster clock: today's `oxgate_ballfield_scoreboard`
(6.0 x 1.5 m footprint, 5.52 m tall, elevated forest-green enameled steel cabinet on two asymmetric H-columns
and concrete piers, nine-inning plus R-H-E score grid with lit amber digits, blank team sign strips,
BALL/STRIKE/OUT indicator lamps, off-center west blank sponsor header, upper-east booster field clock, side PA
megaphone horn, rear west steel ladder, disconnect box and tile locker) drawn the painted way.

Same asymmetric silhouette, posts, piers, rear struts, PA horn, booster clock and solid shape as today's model,
which is not changed. The entire score grid, inning headers, lit amber bulb digits, BALL/STRIKE/OUT lenses,
clock dial and cabinet panel seams are painted on one sheet and listed for night glow. Includes
`oxgate_ballfield_scoreboard_painted_far`.

Run with:  python3 art/build.py oxgate_ballfield_scoreboard_painted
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
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, ramp

NAME = "oxgate_ballfield_scoreboard_painted"
TODAY = "oxgate_ballfield_scoreboard"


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


def ribbon(k, a, b, normal, width, uv):
    """Two-sided flat steel strip lying in the plane perpendicular to `normal` (4 triangles total)."""
    pa, pb = np.array(a, float), np.array(b, float)
    v = pb - pa
    L = float(np.linalg.norm(v))
    if L < 1e-6:
        return
    d = v / L
    across = np.cross(d, np.array(normal, float))
    na = float(np.linalg.norm(across))
    across = np.array((1.0, 0.0, 0.0)) if na < 1e-6 else across / na
    hw = across * (width / 2.0)
    q0, q1, q2, q3 = pa - hw, pb - hw, pb + hw, pa + hw
    k.quad([q0, q1, q2, q3], uv)
    k.quad([q1, q0, q3, q2], uv)


def oct_drum(k, cx, cy, z0, z1, radius, rim_uv, front_r, back_uv):
    """Outward-wound 8-sided circular drum along Z (8 rim quads + 3 front quads + 3 back quads = 28 tris)."""
    pts_f, pts_b, uvs_f = [], [], []
    u0, vb, u1, vt = front_r.uv()
    um, vm = (u0 + u1) * 0.5, (vb + vt) * 0.5
    uh, vh = (u1 - u0) * 0.49, (vb - vt) * 0.49
    for i in range(8):
        ang = math.radians(22.5 + i * 45.0)
        dx, dy = math.cos(ang) * radius, math.sin(ang) * radius
        pts_f.append((cx + dx, cy + dy, z1))
        pts_b.append((cx + dx, cy + dy, z0))
        uvs_f.append((um + math.cos(ang) * uh, vm - math.sin(ang) * vh))
    for i in range(8):
        j = (i + 1) % 8
        k.quad([pts_b[i], pts_f[i], pts_f[j], pts_b[j]], rim_uv)
    # 3 quads cover an octagon cleanly with zero extra center vertex!
    for a, b, c, d in ((0, 1, 2, 3), (0, 3, 4, 7), (7, 4, 5, 6)):
        k.quad_uv([pts_f[a], pts_f[b], pts_f[c], pts_f[d]], [uvs_f[a], uvs_f[b], uvs_f[c], uvs_f[d]])
        k.quad([pts_b[d], pts_b[c], pts_b[b], pts_b[a]], back_uv)


def paint(png):
    s = Sheet(512, 512, ss=4, seed=5731)
    p = {}

    # 1. Main scoreboard front cabinet face (5.40 x 2.24 m): x runs -2.85..+2.55 (0..5.40), y runs 2.10..4.34 (0..2.24)
    r = p["face"] = s.place(270, 112, 5.40, 2.24, name="scoreboard front")
    r.fill("#1e4a35")
    r.mottle(1.5, 0.9, 0.08)
    # Vertical sheet-metal panel seams & subtle rivet drips
    for sx in (1.35, 2.70, 4.05):
        r.shade(r.box(sx, 0.08, sx + 0.02, 2.16), NIGHT, 0.38)
    # Gold perimeter frame & cream mid divider line
    gold, cream = "#dfa62c", "#efe9d8"
    r.fill(gold, r.box(0, 0, 5.40, 0.07) + r.box(0, 2.17, 5.40, 2.24) + r.box(0, 0, 0.07, 2.24) + r.box(5.33, 0, 5.40, 2.24))
    r.fill(cream, r.box(0.10, 0.74, 5.30, 0.79))

    fx = lambda gx: gx - (-2.85)
    fy = lambda gy: gy - 2.10

    # Two blank team-name sign_panel strips on the left (Guest top, Home bottom)
    for ry in (3.82, 3.28):
        x0, x1 = fx(-2.67), fx(-1.73)
        y0, y1 = fy(ry - 0.18), fy(ry + 0.18)
        r.fill("#f3efe2", r.box(x0, y0, x1, y1))
        r.raised(x0, y0, x1, y1, 0.018, sunk=True)

    # 9 Inning columns + R H E columns across x = -1.48 .. +2.07
    headers = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "R", "H", "E")
    guest_scores = ("0", "1", "0", "2", "0", "", "", "", "", "3", "6", "1")
    home_scores = ("1", "0", "2", "0", "", "", "", "", "", "3", "5", "0")
    for col in range(12):
        wx = fx(-1.48 + col * 0.31 + (0.14 if col >= 9 else 0.0))
        r.letters(headers[col], wx, fy(4.06), 0.13, cream if col < 9 else gold, thick=0.22, thin=0.15, serif=False)
        for row_i, (ry, val) in enumerate(((3.82, guest_scores[col]), (3.28, home_scores[col]))):
            wy = fy(ry)
            r.fill("#161a1e", r.box(wx - 0.12, wy - 0.19, wx + 0.12, wy + 0.19))
            r.raised(wx - 0.12, wy - 0.19, wx + 0.12, wy + 0.19, 0.015, sunk=True)
            if val:
                r.light(r.oval(wx, wy, 0.10, 0.14, 0.8), "#ffb838", 0.30)
                r.letters(val, wx, wy - 0.12, 0.24, "#ffd45e", thick=0.24, thin=0.16, serif=False)
                op.glows(r, wx - 0.10, wy - 0.16, wx + 0.10, wy + 0.16)

    # Bottom row (y = 2.48): BALL (3 green lenses), STRIKE (2 red lenses), OUT (2 red lenses) + AT BAT window
    by = fy(2.48)
    r.letters("BALL", fx(-2.07), by + 0.13, 0.10, cream, thick=0.22, thin=0.15, serif=False)
    for idx, lx_b in enumerate((-2.35, -2.07, -1.79)):
        ux = fx(lx_b)
        r.fill("#14181c", r.oval(ux, by - 0.03, 0.095, 0.095))
        if idx < 2:
            r.fill("#38b862", r.oval(ux, by - 0.03, 0.078, 0.078))
            r.light(r.oval(ux - 0.02, by - 0.01, 0.035, 0.035), "#baffcf", 0.5)
            op.glows(r, ux - 0.07, by - 0.10, ux + 0.07, by + 0.04)

    r.letters("STRIKE", fx(-0.71), by + 0.13, 0.10, cream, thick=0.22, thin=0.15, serif=False)
    for idx, lx_s in enumerate((-0.85, -0.57)):
        ux = fx(lx_s)
        r.fill("#14181c", r.oval(ux, by - 0.03, 0.095, 0.095))
        if idx < 1:
            r.fill("#d93829", r.oval(ux, by - 0.03, 0.078, 0.078))
            r.light(r.oval(ux - 0.02, by - 0.01, 0.035, 0.035), "#ffb8b0", 0.5)
            op.glows(r, ux - 0.07, by - 0.10, ux + 0.07, by + 0.04)

    r.letters("OUT", fx(0.49), by + 0.13, 0.10, cream, thick=0.22, thin=0.15, serif=False)
    for idx, lx_o in enumerate((0.35, 0.63)):
        ux = fx(lx_o)
        r.fill("#14181c", r.oval(ux, by - 0.03, 0.095, 0.095))
        if idx < 1:
            r.fill("#d93829", r.oval(ux, by - 0.03, 0.078, 0.078))
            r.light(r.oval(ux - 0.02, by - 0.01, 0.035, 0.035), "#ffb8b0", 0.5)
            op.glows(r, ux - 0.07, by - 0.10, ux + 0.07, by + 0.04)

    abx = fx(1.78)
    r.letters("AT BAT", abx, by + 0.14, 0.10, gold, thick=0.22, thin=0.15, serif=False)
    r.fill("#161a1e", r.box(abx - 0.29, by - 0.21, abx + 0.29, by + 0.11))
    r.letters("14", abx, by - 0.16, 0.22, "#ffd45e", thick=0.24, thin=0.16, serif=False)
    op.glows(r, abx - 0.24, by - 0.19, abx + 0.24, by + 0.09)
    op.weather(r, top=0.18, foot=0.22, runs=3)

    # 2. Rear cabinet face (5.40 x 2.24 m)
    r = p["back"] = s.place(180, 76, 5.40, 2.24, name="scoreboard back")
    r.fill("#1b422f")
    r.mottle(1.4, 0.9, 0.10)
    for sx in (1.35, 2.70, 4.05):
        r.shade(r.box(sx, 0, sx + 0.03, 2.24), NIGHT, 0.45)
    for gy in (0.22, 1.12, 2.04):
        r.shade(r.box(0.08, gy - 0.08, 5.32, gy + 0.05), NIGHT, 0.35)
    op.weather(r, top=0.25, foot=0.30, runs=4)

    # 3. Top west-center blank sponsor sign_panel cabinet face (4.10 x 0.70 m)
    r = p["sponsor"] = s.place(184, 32, 4.10, 0.70, name="blank sponsor panel")
    r.fill(gold)
    r.fill("#1e4a35", r.box(0.05, 0.05, 4.05, 0.65))
    r.fill("#f3efe2", r.box(0.12, 0.10, 3.98, 0.60))
    r.mottle(0.9, 0.3, 0.05)
    r.raised(0.12, 0.10, 3.98, 0.60, 0.02, sunk=True)

    # 4. Round booster-club field clock dial (1.20 x 1.20 m)
    r = p["clock"] = s.place(64, 64, 1.20, 1.20, name="booster clock dial")
    r.fill(gold)
    dist = np.hypot(r.X - 0.60, r.Y - 0.60)
    r.fill("#9c721c", (dist < 0.53) & (dist > 0.49))
    r.fill("#f7f4eb", dist <= 0.495)
    for hr in range(12):
        ang = math.radians(hr * 30)
        r0 = 0.37 if hr % 3 == 0 else 0.40
        x0, y0 = 0.60 + r0 * math.sin(ang), 0.60 + r0 * math.cos(ang)
        x1, y1 = 0.60 + 0.46 * math.sin(ang), 0.60 + 0.46 * math.cos(ang)
        r.fill("#1c2024", r.line(x0, y0, x1, y1, 0.032 if hr % 3 == 0 else 0.020))
    # Hands at quarter past four (afternoon ballgame!)
    r.fill("#1c2024", r.line(0.60, 0.60, 0.96, 0.60, 0.034))
    r.fill("#d93829", r.line(0.60, 0.60, 0.83, 0.41, 0.042))
    r.fill("#1c2024", dist < 0.04)
    op.glows(r, 0.18, 0.18, 1.02, 1.02)

    # 5. Steel column, galvanized girt/brace, electrical disconnect box, tile locker & PA horn mouth
    r = p["mast"] = s.place(16, 128, 0.36, 5.00, name="steel H-column mast")
    r.fill("#2d3238")
    r.mottle(0.15, 0.9, 0.08, warm=False)
    r.light(r.box(0.05, 0, 0.11, 5.00), "#6d757e", 0.25)
    r.fill("#1f2328", r.box(0, 0, 0.36, 0.10))
    r.drip(0.18, 2.1, 0.9, 0.08, RUST, 0.32)

    r = p["galv"] = s.place(96, 14, 2.40, 0.22, name="galvanized girt")
    r.fill("#8e97a0")
    r.mottle(0.6, 0.1, 0.07, warm=False)
    r.light(r.box(0, 0.14, 2.40, 0.20), "#cfd8e0", 0.28)
    r.shade(r.box(0, 0.0, 2.40, 0.06), "#4b5258", 0.35)

    r = p["elec"] = s.place(24, 32, 0.38, 0.52, name="disconnect box")
    r.fill("#8e97a0")
    r.raised(0.03, 0.03, 0.35, 0.49, 0.02)
    r.fill("#d93829", r.box(0.28, 0.24, 0.33, 0.36))
    r.fill("#dfa62c", r.box(0.09, 0.32, 0.23, 0.40))

    r = p["horn"] = s.place(32, 32, 0.50, 0.50, name="PA horn mouth")
    r.fill("#8e97a0")
    hd = np.hypot(r.X - 0.25, r.Y - 0.25)
    r.fill("#1c2024", hd < 0.21)
    r.fill("#505860", hd < 0.08)

    p.update(oh.swatches(s, dict(
        concrete="#b0aca2",
        green="#1e4a35",
        gold=gold,
        dark="#252a30",
    )))
    s.save(png)
    return s, p


def build_near(s, p):
    k = Skin(s)
    conc = p["concrete"].uv()
    mast_uv = p["mast"].uv()
    galv = p["galv"].uv()
    green = p["green"].uv()
    gold = p["gold"].uv()
    dark = p["dark"].uv()

    # 1. Two asymmetric steel H-columns, concrete pier footings & rear wind-brace struts
    for lx, top_h in ((-2.05, 5.05), (1.95, 5.35)):
        k.box(lx - 0.29, lx + 0.29, -0.32, 0.34, -0.47, 0.11, conc, "NSEWU")
        k.box(lx - 0.22, lx + 0.22, 0.34, 0.39, -0.40, 0.04, dark, "NSEWU")
        k.box(lx - 0.09, lx + 0.09, 0.39, top_h, -0.27, -0.09, mast_uv, "NSEWU")
        k.box(lx - 0.19, lx + 0.19, -0.32, 0.04, -1.31, -0.93, conc, "NSEWU")
        beam(k, (lx, 0.04, -1.12), (lx, 2.35, -0.22), 0.09, 0.09, galv)

    # 2. Main scoreboard cabinet (-2.85..+2.55, y = 2.10..4.34, z = -0.05..+0.20)
    k.box(-2.85, 2.55, 2.10, 4.34, -0.05, 0.20, gold, "NSEWUD",
          uvs={"S": p["face"].uv(), "N": p["back"].uv()})

    # 3. Top west-center blank sponsor cabinet (-2.85..+1.25, y = 4.42..5.14, z = -0.04..+0.19)
    k.box(-2.85, 1.25, 4.42, 5.14, -0.04, 0.19, gold, "NSEWUD",
          uvs={"S": p["sponsor"].uv(), "N": p["back"].uv(0, 0, 4.10, 0.72)})

    # 4. Upper-east octagonal/round booster clock housing (x = +1.95, y = 4.92, r = 0.60)
    oct_drum(k, 1.95, 4.92, -0.05, 0.21, 0.60, gold, p["clock"], green)

    # 5. Side-mounted PA megaphone horn speaker clamped off east edge (+2.55..+2.92, y = 3.75)
    beam(k, (2.55, 3.75, 0.04), (2.86, 3.75, 0.14), 0.07, 0.07, dark)
    lo = [(2.79, 3.66, 0.12), (2.97, 3.66, 0.12), (2.97, 3.84, 0.12), (2.79, 3.84, 0.12)]
    hi = [(2.66, 3.53, 0.42), (3.10, 3.53, 0.42), (3.10, 3.97, 0.42), (2.66, 3.97, 0.42)]
    for i in range(4):
        j = (i + 1) % 4
        k.quad([lo[i], lo[j], hi[j], hi[i]], galv)
    k.quad(hi, p["horn"].uv())
    k.quad(lo[::-1], dark)

    # 6. Rear structural channel girts, off-center west steel maintenance ladder, disconnect box & tile locker
    for gy, gx0, gx1 in ((2.32, -2.75, 2.45), (3.22, -2.75, 2.45), (4.14, -2.75, 2.45), (4.78, -2.80, 2.00)):
        k.box(gx0, gx1, gy - 0.05, gy + 0.05, -0.15, -0.05, galv, "NEWUD")

    for rx in (-2.34, -1.86):
        k.box(rx - 0.025, rx + 0.025, 0.34, 4.52, -0.385, -0.335, galv, "NSEWU")
    for step_k in range(10):
        ry_s = 0.58 + step_k * 0.40
        ribbon(k, (-2.34, ry_s, -0.36), (-1.86, ry_s, -0.36), (0.0, 0.0, 1.0), 0.038, galv)

    elec = p["elec"].uv()
    k.box(1.76, 2.14, 1.26, 1.78, -0.42, -0.24, galv, "NSEWUD", uvs={"N": elec})
    k.box(1.92, 1.98, 0.39, 1.26, -0.33, -0.27, dark, "NSEW")
    k.box(-1.93, -1.17, 0.90, 1.46, -0.37, -0.03, green, "NSEWUD", uvs={"U": dark})

    k.bake(strength=0.42, reach=2.4)
    return k


def build_far(s, p):
    """Low-triangle distance LOD (76 triangles, 1 surface) keeping scoreboard, sponsor bar, clock and masts."""
    k = Skin(s)
    conc = p["concrete"].uv()
    mast_uv = p["mast"].uv()
    galv = p["galv"].uv()
    gold = p["gold"].uv()
    green = p["green"].uv()

    for lx, top_h in ((-2.05, 5.05), (1.95, 5.35)):
        k.box(lx - 0.28, lx + 0.28, -0.20, 0.34, -0.46, 0.10, conc, "NSEW")
        k.box(lx - 0.10, lx + 0.10, 0.34, top_h, -0.28, -0.08, mast_uv, "NSEW")
        ribbon(k, (lx, 0.04, -1.12), (lx, 2.35, -0.22), (1.0, 0.0, 0.0), 0.10, galv)

    k.box(-2.85, 2.55, 2.10, 4.34, -0.05, 0.20, gold, "NSEWU",
          uvs={"S": p["face"].uv(), "N": p["back"].uv()})
    k.box(-2.85, 1.25, 4.42, 5.14, -0.04, 0.19, gold, "NSEWU",
          uvs={"S": p["sponsor"].uv(), "N": p["back"].uv(0, 0, 4.10, 0.72)})
    # Square/diamond clock silhouette or 8-sided front/back on far -> oct_drum costs 28 tris -> total 88 tris!
    oct_drum(k, 1.95, 4.92, -0.05, 0.21, 0.60, gold, p["clock"], green)

    k.bake(strength=0.22, inset=0.6)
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
        "The painted municipal ballfield post-mounted outfield scoreboard: forest-green enameled steel cabinet "
        "with nine-inning plus R-H-E score grid, lit amber score lamps, blank team and sponsor panels, "
        "BALL/STRIKE/OUT lenses, upper-east round booster clock, PA horn and rear steel maintenance ladder. "
        "One role, `painted`, in its own colors. Same solid shape as oxgate_ballfield_scoreboard.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted ballfield scoreboard, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
