"""The painted municipal ballfield five-tier aluminum bleachers: today's `oxgate_ballfield_bleachers`
(9.5 x 3.8 m concrete pad, five stepped anodized aluminum seat rows and footboards on galvanized A-frame
stringers, off-center west stair aisle with yellow tread nosings and green handrail, front-east accessible
companion bay, rear and side safety guardrail cage with blank booster banner, forgotten blue Row 3 cushion
and east green trash barrel) drawn the painted way.

Same five walkable stepped rows, west stair aisle, accessible front-east cutout, open guardrail pickets and
solid shape as today's model, which is not changed. Extruded aluminum plank ribs, dark end caps, yellow
companion-bay and stair-nosing stripes, cushion stitching, banner grommets and concrete stains are paint.
Includes `oxgate_ballfield_bleachers_painted_far`.

Run with:  python3 art/build.py oxgate_ballfield_bleachers_painted
"""
import importlib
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

NAME = "oxgate_ballfield_bleachers_painted"
TODAY = "oxgate_ballfield_bleachers"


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


def paint(png):
    s = Sheet(512, 256, ss=4, seed=5519)
    p = {}

    # 1. Concrete ground pad (8.74 x 3.74 m): x runs -4.57..+4.17 (0..8.74), y runs +1.97..-1.77 (0..3.74)
    r = p["pad"] = s.place(264, 114, 8.74, 3.74, name="concrete pad")
    r.fill("#b0aca2")
    r.mottle(2.2, 1.4, 0.11)
    gx = lambda x: x - (-4.57)
    gy = lambda z: 1.97 - z
    # Expansion control joints
    for jx in (2.18, 4.37, 6.55):
        r.shade(r.box(jx, 0, jx + 0.03, 3.74), SOOT, 0.42)
    r.shade(r.box(0, 1.86, 8.74, 1.89), SOOT, 0.38)
    # Soft under-bleacher shadow & red infield dirt tracked up west stair entrance
    r.shade(r.box(0.20, gy(-1.55), 6.75, gy(1.35)), NIGHT, 0.24)
    r.shade(r.box(6.75, gy(-1.55), 8.55, gy(0.10)), NIGHT, 0.24)
    r.fill("#9c6d49", r.oval(gx(-3.28), gy(1.65), 0.65, 0.45, 0.7) * (0.4 + 0.6 * r.noise(0.25, 0.2)), 0.35)
    r.shade(r.oval(gx(0.40), gy(1.55), 0.35, 0.25, 0.6), STAIN, 0.30)
    # Yellow-painted accessible wheelchair/lawn-chair companion bay (x = +2.35..+3.95, z = +0.55..+1.80)
    cx0, cx1 = gx(2.35), gx(3.95)
    cy0, cy1 = gy(1.80), gy(0.55)
    stripe = (
        r.box(cx0 - 0.04, cy0 - 0.04, cx1 + 0.04, cy0 + 0.04)
        + r.box(cx0 - 0.04, cy0, cx0 + 0.04, cy1)
        + r.box(cx1 - 0.04, cy0, cx1 + 0.04, cy1)
    )
    r.fill("#e2ab28", np.clip(stripe, 0, 1))
    r.shade(np.clip(stripe, 0, 1) * r.noise(0.2, 0.2), STAIN, 0.22)

    # 2. Anodized aluminum seat plank (8.50 x 0.28 m) with extruded ribs & dark plastic end caps
    r = p["seat"] = s.place(256, 16, 8.50, 0.28, name="aluminum seat plank")
    r.fill("#cfd6dc")
    r.mottle(1.4, 0.12, 0.06, warm=False)
    ribs = ((r.Y / 0.035) % 1 < 0.38)
    r.shade(ribs, "#7d868f", 0.26)
    r.light(~ribs * r.box(0, 0.04, 8.50, 0.24), "#f2f7fb", 0.24)
    # Dark end caps at both plank ends & subtle seat scuff marks
    r.fill("#2d3238", r.box(0, 0, 0.05, 0.28) + r.box(8.45, 0, 8.50, 0.28))
    for sx in (1.2, 3.1, 5.4, 7.0):
        r.shade(r.oval(sx, 0.14, 0.38, 0.10, 0.7), "#6c737a", 0.18)

    # 3. Aluminum footboard (8.50 x 0.24 m) + stair-aisle intermediate step tread with yellow safety nosing
    r = p["foot"] = s.place(256, 16, 8.50, 0.24, name="aluminum footboard")
    r.fill("#b2bac2")
    r.mottle(1.2, 0.12, 0.08, warm=False)
    r.shade(((r.Y / 0.04) % 1 < 0.42), "#636b73", 0.30)
    # Muddy shoe marks along footboard
    r.fill("#7d6248", r.noise(0.45, 0.10, 2) > 0.68, 0.22)

    r = p["step_tread"] = s.place(48, 18, 0.74, 0.24, name="stair aisle tread")
    r.fill("#b5bdc5")
    r.shade(((r.Y / 0.04) % 1 < 0.42), "#636b73", 0.30)
    # Front (+Z -> piece Y near 0) bright yellow safety nosing bar
    r.fill("#e2ab28", r.box(0, 0.0, 0.74, 0.05))
    r.shade(r.box(0, 0.05, 0.74, 0.065), NIGHT, 0.40)

    # 4. Blank booster-club banner plaque (3.10 x 0.64 m)
    r = p["banner"] = s.place(148, 32, 3.10, 0.64, name="blank booster banner")
    r.fill("#224d37")
    r.fill("#f3efe2", r.box(0.09, 0.07, 3.01, 0.57))
    r.mottle(0.9, 0.3, 0.05)
    r.raised(0.09, 0.07, 3.01, 0.57, 0.02, sunk=True)
    for gx_g in (0.14, 1.55, 2.96):
        for gy_g in (0.11, 0.53):
            r.fill("#c89c3a", r.oval(gx_g, gy_g, 0.02, 0.02))

    # 5. Galvanized stringer steel, painted green tubular rail, blue Row 3 stadium cushion & east trash barrel
    r = p["galv"] = s.place(112, 14, 2.40, 0.22, name="galvanized stringer")
    r.fill("#8e97a0")
    r.mottle(0.7, 0.1, 0.08, warm=False)
    r.light(r.box(0, 0.14, 2.40, 0.20), "#cfd8e0", 0.28)
    r.shade(r.box(0, 0.0, 2.40, 0.06), "#4b5258", 0.35)

    r = p["rail_green"] = s.place(112, 14, 2.40, 0.20, name="green guardrail pipe")
    r.fill("#24523b")
    r.mottle(0.8, 0.1, 0.08)
    r.light(r.box(0, 0.13, 2.40, 0.18), "#7eb395", 0.24)
    r.shade(r.box(0, 0.0, 2.40, 0.05), "#12291d", 0.40)

    r = p["cushion"] = s.place(32, 28, 0.42, 0.34, name="stadium seat cushion")
    r.fill("#2b5b8c")
    r.mottle(0.2, 0.2, 0.08, warm=False)
    r.raised(0.03, 0.03, 0.39, 0.31, 0.02)
    r.light(r.oval(0.21, 0.17, 0.13, 0.10, 0.6), "#6d9fd1", 0.25)

    r = p["barrel"] = s.place(32, 48, 0.56, 0.86, name="park trash barrel")
    r.fill("#224d37")
    for rib_y in (0.24, 0.52):
        r.light(r.box(0, rib_y, 0.56, rib_y + 0.03), "#6da184", 0.28)
        r.shade(r.box(0, rib_y - 0.03, 0.56, rib_y), NIGHT, 0.40)
    r.fill("#e2ab28", r.box(0, 0.78, 0.56, 0.86))
    r.shade(1 - ramp(r.Y, 0.0, 0.18), SOOT, 0.38)

    p.update(oh.swatches(s, dict(
        concrete="#b0aca2",
        dark="#23272c",
        yellow="#e2ab28",
        alum_edge="#9da6ae",
    )))
    s.save(png)
    return s, p


def build_near(s, p):
    k = Skin(s)
    conc = p["concrete"].uv()
    galv = p["galv"].uv()
    rgreen = p["rail_green"].uv()
    aedge = p["alum_edge"].uv()
    dark = p["dark"].uv()

    # 1. Concrete ground pad with painted accessible companion bay
    k.box(-4.57, 4.17, -0.32, 0.04, -1.77, 1.97, conc, "NSEWU", uvs={"U": p["pad"].uv()})

    # 2. Galvanized steel A-frame stringer trusses (4 full + 1 shortened east truss + X-bracing)
    for sx in (-4.25, -2.35, -0.25, 2.05):
        beam(k, (sx, 0.08, -1.60), (sx, 0.08, 1.56), 0.08, 0.08, galv)
        beam(k, (sx, 0.06, -1.52), (sx, 1.90, -1.52), 0.08, 0.08, galv)
        beam(k, (sx, 0.06, -0.15), (sx, 1.06, -0.15), 0.08, 0.08, galv)
        beam(k, (sx, 0.36, 1.48), (sx, 1.90, -1.52), 0.08, 0.09, galv)
        ribbon(k, (sx, 0.10, -0.15), (sx, 1.82, -1.52), (1.0, 0.0, 0.0), 0.06, galv)

    ex = 3.95
    beam(k, (ex, 0.08, -1.60), (ex, 0.08, 0.04), 0.08, 0.08, galv)
    beam(k, (ex, 0.06, -1.52), (ex, 1.90, -1.52), 0.08, 0.08, galv)
    beam(k, (ex, 0.06, -0.10), (ex, 1.18, -0.10), 0.08, 0.08, galv)
    beam(k, (ex, 1.10, 0.05), (ex, 1.90, -1.52), 0.08, 0.09, galv)
    ribbon(k, (ex, 0.10, -0.10), (ex, 1.82, -1.52), (1.0, 0.0, 0.0), 0.06, galv)

    ribbon(k, (-4.25, 0.25, -1.52), (-0.25, 1.75, -1.52), (0.0, 0.0, 1.0), 0.06, galv)
    ribbon(k, (-0.25, 0.25, -1.52), (3.95, 1.75, -1.52), (0.0, 0.0, 1.0), 0.06, galv)

    # 3. Five stepped rows of anodized aluminum seat planks, footboards & west stair-aisle treads
    tread_uv = p["step_tread"].uv()
    for row in range(5):
        sy = 0.44 + row * 0.36
        sz = 1.35 - row * 0.68
        x_left = -4.40
        x_right = 2.22 if row < 2 else 4.10
        span = x_right - x_left
        s_uv = p["seat"].uv(0, 0, span, 0.28) if row >= 2 else p["seat"].uv(0, 0, span, 0.28)
        k.box(x_left, x_right, sy - 0.028, sy + 0.028, sz - 0.14, sz + 0.14, aedge, "NSEWUD",
              uvs={"U": s_uv, "E": dark, "W": dark})

        fy, fz = sy - 0.18, sz + 0.34
        f_uv = p["foot"].uv(0, 0, span, 0.24)
        k.box(x_left, x_right, fy - 0.022, fy + 0.022, fz - 0.12, fz + 0.12, aedge, "NSEWUD",
              uvs={"U": f_uv, "E": dark, "W": dark})

        # Off-center west stair-aisle raised tread with painted yellow safety nosing
        k.box(-3.65, -2.91, fy + 0.005, fy + 0.045, fz - 0.10, fz + 0.14, aedge, "NSEWU",
              uvs={"U": tread_uv, "S": p["yellow"].uv()})

    # West stair-aisle painted green tubular climbing handrail (x = -2.86)
    beam(k, (-2.86, 0.04, 1.74), (-2.86, 0.92, 1.74), 0.055, 0.055, rgreen)
    beam(k, (-2.86, 1.86, -1.24), (-2.86, 2.68, -1.24), 0.055, 0.055, rgreen)
    beam(k, (-2.86, 0.92, 1.74), (-2.86, 2.68, -1.24), 0.055, 0.055, rgreen, caps=True)
    beam(k, (-2.86, 0.56, 1.74), (-2.86, 2.32, -1.24), 0.045, 0.045, rgreen)

    # Forgotten blue clip-on padded stadium seat cushion on Row 3 (x = +0.85)
    r3_y, r3_z = 0.44 + 2 * 0.36, 1.35 - 2 * 0.68
    cush = p["cushion"].uv()
    k.box(0.64, 1.06, r3_y + 0.028, r3_y + 0.085, r3_z - 0.17, r3_z + 0.17, cush, "NSEWU")
    k.box(0.64, 1.06, r3_y + 0.085, r3_y + 0.40, r3_z - 0.175, r3_z - 0.125, cush, "NSEWU")

    # 4. Rear & upper-side green tubular safety guardrail cage + off-center blank booster banner
    rz, g_bot, g_top = -1.56, 1.88, 2.94
    for gx_p in (-4.38, -2.35, -0.25, 2.05, 4.08):
        beam(k, (gx_p, g_bot - 0.15, rz), (gx_p, g_top, rz), 0.065, 0.065, rgreen, caps=True)
    for gy_r in (g_bot + 0.12, g_bot + 0.56, g_top):
        beam(k, (-4.41, gy_r, rz), (4.11, gy_r, rz), 0.06, 0.06, rgreen, caps=True)

    # Open vertical safety picket ribbons (skipping behind the 3.10 m booster banner at -0.10..+3.00)
    px = -4.12
    while px <= 3.88:
        if not (-0.08 <= px <= 2.98):
            ribbon(k, (px, g_bot + 0.12, rz), (px, g_top, rz), (0.0, 0.0, 1.0), 0.032, galv)
        px += 0.50

    for sx_side in (-4.38, 4.08):
        beam(k, (sx_side, 1.50, 0.05), (sx_side, 2.46, 0.05), 0.065, 0.065, rgreen, caps=True)
        beam(k, (sx_side, 2.94, rz), (sx_side, 2.22, 0.05), 0.06, 0.06, rgreen)
        beam(k, (sx_side, 2.44, rz), (sx_side, 1.72, 0.05), 0.05, 0.05, rgreen)
        for sz_p in (-1.10, -0.55):
            t_f = (sz_p - rz) / (0.05 - rz)
            py_top = 2.94 + t_f * (2.22 - 2.94)
            py_bot = 1.92 + t_f * (1.20 - 1.92)
            ribbon(k, (sx_side, py_bot, sz_p), (sx_side, py_top, sz_p), (1.0, 0.0, 0.0), 0.032, galv)

    ban = p["banner"].uv()
    k.box(-0.10, 3.00, 2.20, 2.84, rz - 0.045, rz + 0.045, rgreen, "NSEWUD",
          uvs={"S": ban, "N": op.flip(ban)})

    # 5. East green park trash barrel on small concrete apron (tx = 4.55, tz = 0.85)
    tx, tz = 4.55, 0.85
    k.box(tx - 0.38, tx + 0.38, -0.24, 0.04, tz - 0.38, tz + 0.38, conc, "NSEWU")
    k.box(tx - 0.25, tx + 0.25, 0.04, 0.90, tz - 0.25, tz + 0.25, p["barrel"].uv(), "NSEWU",
          uvs={"U": p["yellow"].uv()})

    k.bake(strength=0.45, reach=2.6)
    return k


def build_far(s, p):
    """Distance LOD (82 triangles, 1 surface) keeping stepped aluminum rows, open A-frames and rear booster banner."""
    k = Skin(s)
    conc = p["concrete"].uv()
    galv = p["galv"].uv()
    rgreen = p["rail_green"].uv()
    ban = p["banner"].uv()

    # Concrete pad (10 tris)
    k.box(-4.57, 4.17, -0.24, 0.04, -1.77, 1.97, conc, "NSEWU", uvs={"U": p["pad"].uv()})

    # 3 A-frame supports (3 * 8 = 24 -> 6 * 4 = 24 or ribbon = 24 tris; drop hidden N faces on seat rows -> 88 tris total!)
    for sx in (-4.25, -0.25, 3.95):
        z_front = 0.05 if sx > 3.0 else 1.48
        y_front = 1.10 if sx > 3.0 else 0.36
        ribbon(k, (sx, 0.06, -1.52), (sx, 1.90, -1.52), (1.0, 0.0, 0.0), 0.11, galv)
        ribbon(k, (sx, y_front, z_front), (sx, 1.90, -1.52), (1.0, 0.0, 0.0), 0.11, galv)

    # 5 stepped aluminum seat rows (5 * 4 = 20 tris)
    for row in range(5):
        sy = 0.44 + row * 0.36
        sz = 1.35 - row * 0.68
        x_right = 2.22 if row < 2 else 4.10
        s_uv = p["seat"].uv(0, 0, x_right - (-4.40), 0.28)
        k.box(-4.40, x_right, sy - 0.08, sy + 0.03, sz - 0.20, sz + 0.24, s_uv, "SU")

    # Rear guardrail top bar, west stair rail & blank booster banner (18 tris)
    ribbon(k, (-4.38, 2.90, -1.56), (4.08, 2.90, -1.56), (0.0, 0.0, 1.0), 0.10, rgreen)
    ribbon(k, (-4.38, 1.88, -1.56), (-4.38, 2.94, -1.56), (0.0, 0.0, 1.0), 0.10, rgreen)
    ribbon(k, (4.08, 1.88, -1.56), (4.08, 2.94, -1.56), (0.0, 0.0, 1.0), 0.10, rgreen)
    k.south(-0.10, 3.00, 2.20, 2.84, -1.52, ban)
    k.north(-0.10, 3.00, 2.20, 2.84, -1.60, op.flip(ban))
    ribbon(k, (-2.86, 0.85, 1.74), (-2.86, 2.68, -1.24), (1.0, 0.0, 0.0), 0.08, rgreen)

    k.bake(strength=0.25, inset=0.7)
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
        "The painted municipal ballfield five-tier small bleachers: extruded aluminum seat rows and footboards "
        "on galvanized A-frame stringers, off-center west stair aisle with yellow safety nosings and green "
        "handrail, front-east accessible companion bay, open safety guardrail cage with blank booster banner, "
        "Row 3 stadium cushion and east green trash barrel. One role, `painted`, in its own colors. Same solid "
        "shape as oxgate_ballfield_bleachers.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted ballfield bleachers, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
