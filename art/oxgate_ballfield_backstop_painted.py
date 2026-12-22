"""The painted municipal ballfield diamond backstop: today's `oxgate_ballfield_backstop` (11.5 x 3.4 m angled
galvanized pipe screen with 5.28 m forward foul-ball hood, painted green heavy timber kickboards, open see-through
chain-link wire lattice, stepped-down west wing with on-deck bat/helmet rack and blank rules plaque, and east
walk-through groundskeeper gateway with swung-open gate leaf and umpire ball bucket) drawn the painted way.

Same angled bays, open see-through wire mesh (never a solid board), walk-through east gateway and solid shape as
today's model, which is not changed. Double-plank kickboard seams, foul-ball scuffs, pipe clamp collars, bat grip
tape, helmet earholes and bucket lid rim are paint. Includes `oxgate_ballfield_backstop_painted_far` (open frame,
no solid wire boards).

Run with:  python3 art/build.py oxgate_ballfield_backstop_painted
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

NAME = "oxgate_ballfield_backstop_painted"
TODAY = "oxgate_ballfield_backstop"

POSTS = [
    (-5.75, 1.35, 2.85),
    (-4.35, 0.20, 4.20),
    (-2.45, -1.35, 4.20),
    (0.00, -1.35, 4.20),
    (2.45, -1.35, 4.20),
    (4.55, 0.35, 4.20),
    (5.65, 1.25, 2.25),
]
HOOD_TIPS = [
    (-3.55, 5.28, 1.15),
    (-1.95, 5.28, 0.05),
    (0.00, 5.28, 0.12),
    (1.95, 5.28, 0.05),
    (3.72, 5.28, 1.28),
]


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
    """Two-sided flat wire strip lying in the plane perpendicular to `normal` (4 triangles total)."""
    pa, pb = np.array(a, float), np.array(b, float)
    v = pb - pa
    L = float(np.linalg.norm(v))
    if L < 1e-6:
        return
    d = v / L
    across = np.cross(d, np.array(normal, float))
    na = float(np.linalg.norm(across))
    if na < 1e-6:
        across = np.array((1.0, 0.0, 0.0))
    else:
        across /= na
    hw = across * (width / 2.0)
    q0, q1, q2, q3 = pa - hw, pb - hw, pb + hw, pa + hw
    k.quad([q0, q1, q2, q3], uv)
    k.quad([q1, q0, q3, q2], uv)


def add_open_lattice(k, p0, p1, y0, y1, wire_uv, width=0.026, step=0.86):
    """Open diagonal diamond wire lattice using two-sided ribbons so every bay stays genuinely see-through."""
    x0, z0 = p0
    x1, z1 = p1
    span = math.hypot(x1 - x0, z1 - z0)
    if span < 0.2:
        return
    ux, uz = (x1 - x0) / span, (z1 - z0) / span
    n = (-uz, 0.0, ux)
    h = y1 - y0
    t = -h
    while t < span + 0.01:
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.16:
            a_up = (x0 + ux * (t + u0), y0 + u0, z0 + uz * (t + u0))
            b_up = (x0 + ux * (t + u1), y0 + u1, z0 + uz * (t + u1))
            ribbon(k, a_up, b_up, n, width, wire_uv)
            a_dn = (x0 + ux * (t + u0), y1 - u0, z0 + uz * (t + u0))
            b_dn = (x0 + ux * (t + u1), y1 - u1, z0 + uz * (t + u1))
            ribbon(k, a_dn, b_dn, n, width, wire_uv)
        t += step


def paint(png):
    s = Sheet(256, 256, ss=4, seed=5413)
    p = {}

    # 1. Green painted double-plank base kickboard with top galvanized rail clamp & foul-ball scuffs (2.50 x 0.70 m)
    r = p["kick"] = s.place(140, 40, 2.50, 0.70, name="green base kickboard")
    r.fill("#234c36")
    r.mottle(0.9, 0.25, 0.10)
    # Horizontal plank gap at mid-height + top galvanized tension bar
    r.shade(r.box(0, 0.31, 2.50, 0.34), NIGHT, 0.65)
    r.light(r.box(0, 0.28, 2.50, 0.31), "#6ca080", 0.18)
    r.fill("#9ea7b0", r.box(0, 0.63, 2.50, 0.70))
    r.shade(r.box(0, 0.60, 2.50, 0.63), NIGHT, 0.45)
    # Infield red-clay dirt splash along bottom & chalky white foul-ball impact scuffs
    r.fill("#8c5e3c", (1 - ramp(r.Y, 0.0, 0.24)) * (0.4 + 0.6 * r.noise(0.35, 0.15)), 0.42)
    for sx, sy in ((0.62, 0.42), (1.45, 0.22), (1.92, 0.48)):
        r.light(r.oval(sx, sy, 0.045, 0.038, 0.5), "#f2efe4", 0.42)
    for bx in (0.12, 1.25, 2.38):
        for by in (0.16, 0.48):
            r.fill("#9ea7b0", r.oval(bx, by, 0.02, 0.02))

    # 2. Galvanized steel post & rail pipe with dark end cap and clamp bands
    r = p["pipe"] = s.place(12, 144, 0.30, 4.20, name="galvanized post")
    r.fill("#9ba4ad")
    r.mottle(0.15, 0.9, 0.08, warm=False)
    r.light(r.box(0.05, 0, 0.12, 4.20), "#dce4ec", 0.32)
    r.shade(r.box(0.21, 0, 0.30, 4.20), "#4b525a", 0.38)
    r.fill("#2f353b", r.box(0, 4.10, 0.30, 4.20))
    for cy in (0.71, 2.42):
        r.fill("#6f7780", r.box(0, cy - 0.04, 0.30, cy + 0.04))
        r.drip(0.15, cy - 0.04, 0.22, 0.06, RUST, 0.30)
    r.shade(1 - ramp(r.Y, 0.0, 0.55), STAIN, 0.30)

    r = p["rail"] = s.place(128, 12, 2.60, 0.22, name="galvanized rail")
    r.fill("#a1aab3")
    r.mottle(0.7, 0.1, 0.07, warm=False)
    r.light(r.box(0, 0.14, 2.60, 0.20), "#e2eaf0", 0.30)
    r.shade(r.box(0, 0.0, 2.60, 0.06), "#4f565e", 0.35)

    # 3. Galvanized chain-link wire strand ribbon (bright weathered zinc with subtle twist variation)
    r = p["wire"] = s.place(64, 8, 1.40, 0.08, name="galvanized wire")
    r.fill("#b4bec7")
    twist = ((r.X / 0.09) % 1 < 0.45)
    r.light(twist, "#e6eef5", 0.28)
    r.shade(~twist, "#687078", 0.25)

    # 4. Blank field-rules sign_panel board (0.94 x 0.62 m)
    r = p["rules"] = s.place(56, 36, 0.94, 0.62, name="blank rules sign")
    r.fill("#224a35")
    r.fill("#f2eee2", r.box(0.06, 0.07, 0.88, 0.55))
    r.mottle(0.4, 0.3, 0.05)
    r.raised(0.06, 0.07, 0.88, 0.55, 0.02, sunk=True)

    # 5. Ash wood bat with black grip tape, glossy red batting helmet & blue umpire ball bucket
    r = p["bat"] = s.place(12, 48, 0.16, 0.88, name="ash baseball bat")
    r.fill("#cfa05e")
    r.mottle(0.1, 0.3, 0.08)
    r.fill("#222528", r.box(0, 0.56, 0.16, 0.84))  # taped handle at top leaning in rack
    r.shade(r.box(0, 0.42, 0.16, 0.56), "#6b4822", 0.35)  # pine tar

    r = p["helmet"] = s.place(24, 20, 0.26, 0.20, name="batting helmet")
    r.fill("#c43326")
    r.light(r.oval(0.13, 0.14, 0.09, 0.05, 0.6), "#ff9e8e", 0.35)
    r.fill("#f2eee2", r.box(0.11, 0.02, 0.15, 0.19))
    r.fill("#1b1d20", r.oval(0.08, 0.06, 0.035, 0.04))

    r = p["bucket"] = s.place(24, 28, 0.40, 0.48, name="umpire ball bucket")
    r.fill("#2e638c")
    r.mottle(0.2, 0.2, 0.07, warm=False)
    r.fill("#f2eee2", r.box(0, 0.41, 0.40, 0.48))
    r.shade(r.box(0, 0.38, 0.40, 0.41), NIGHT, 0.45)
    r.fill("#adb6be", r.line(0.05, 0.39, 0.20, 0.18, 0.018))
    r.fill("#adb6be", r.line(0.20, 0.18, 0.35, 0.39, 0.018))

    p.update(oh.swatches(s, dict(
        concrete="#b0aca2",
        steel_dark="#343a40",
        lid_white="#f2eee2",
    )))
    s.save(png)
    return s, p


def build_near(s, p):
    k = Skin(s)
    conc = p["concrete"].uv()
    post_uv = p["pipe"].uv()
    rail_uv = p["rail"].uv()
    wire_uv = p["wire"].uv()
    kick_uv = p["kick"].uv()
    sdark = p["steel_dark"].uv()

    # 1. Galvanized pipe posts, concrete footing collars & rear brace struts
    for px, pz, ph in POSTS:
        k.box(px - 0.16, px + 0.16, -0.30, 0.04, pz - 0.16, pz + 0.16, conc, "NSEWU")
        u_post = p["pipe"].uv(0, 4.20 - ph, 0.30, 4.20)
        k.box(px - 0.055, px + 0.055, 0.04, ph + 0.04, pz - 0.055, pz + 0.055, u_post, "NSEWU",
              uvs={"U": sdark})

    for px, pz, bx_off in ((-2.45, -1.35, -0.30), (2.45, -1.35, 0.30)):
        k.box(px + bx_off - 0.14, px + bx_off + 0.14, -0.30, 0.04, pz - 1.29, pz - 1.01, conc, "NSEWU")
        beam(k, (px + bx_off, 0.02, pz - 1.15), (px, 2.65, pz), 0.08, 0.08, rail_uv)

    # 2. Five closed bays: green base kickboards, galvanized rails & open see-through wire lattice
    bays = [
        ((POSTS[0][0], POSTS[0][1]), (POSTS[1][0], POSTS[1][1]), 2.85),
        ((POSTS[1][0], POSTS[1][1]), (POSTS[2][0], POSTS[2][1]), 4.20),
        ((POSTS[2][0], POSTS[2][1]), (POSTS[3][0], POSTS[3][1]), 4.20),
        ((POSTS[3][0], POSTS[3][1]), (POSTS[4][0], POSTS[4][1]), 4.20),
        ((POSTS[4][0], POSTS[4][1]), (POSTS[5][0], POSTS[5][1]), 4.20),
    ]
    for p0, p1, top_h in bays:
        # Single unified double-plank painted kickboard (y = 0.04..0.72)
        dx, dz = p1[0] - p0[0], p1[1] - p0[1]
        span = math.hypot(dx, dz)
        nx, nz = -dz / span * 0.045, dx / span * 0.045
        a0, a1 = (p0[0] + nx, p0[1] + nz), (p1[0] + nx, p1[1] + nz)
        b0, b1 = (p0[0] - nx, p0[1] - nz), (p1[0] - nx, p1[1] - nz)
        kuv = p["kick"].uv(0, 0, min(2.50, span), 0.70)
        k.quad([(a0[0], 0.04, a0[1]), (a1[0], 0.04, a1[1]), (a1[0], 0.72, a1[1]), (a0[0], 0.72, a0[1])], kuv)
        k.quad([(b1[0], 0.04, b1[1]), (b0[0], 0.04, b0[1]), (b0[0], 0.72, b0[1]), (b1[0], 0.72, b1[1])], kuv)
        k.quad([(b0[0], 0.72, b0[1]), (a0[0], 0.72, a0[1]), (a1[0], 0.72, a1[1]), (b1[0], 0.72, b1[1])], rail_uv)

        beam(k, (p0[0], 2.42, p0[1]), (p1[0], 2.42, p1[1]), 0.065, 0.065, rail_uv)
        beam(k, (p0[0], top_h - 0.03, p0[1]), (p1[0], top_h - 0.03, p1[1]), 0.075, 0.075, rail_uv)
        add_open_lattice(k, p0, p1, 0.73, 2.39, wire_uv, step=0.86)
        add_open_lattice(k, p0, p1, 2.45, top_h - 0.06, wire_uv, step=0.78 if top_h < 3.0 else 0.86)

    # 3. Forward-cantilevered foul-ball overhang hood (deduplicated shared rafters + open wire mesh!)
    hood_bases = [(POSTS[i][0], 4.20, POSTS[i][1]) for i in range(1, 6)]
    for i in range(5):
        beam(k, hood_bases[i], HOOD_TIPS[i], 0.075, 0.075, rail_uv, caps=True)
    for i in range(4):
        b0, b1 = hood_bases[i], hood_bases[i + 1]
        t0, t1 = HOOD_TIPS[i], HOOD_TIPS[i + 1]
        beam(k, t0, t1, 0.075, 0.075, rail_uv)
        m0 = tuple((b0[j] + t0[j]) * 0.5 for j in range(3))
        m1 = tuple((b1[j] + t1[j]) * 0.5 for j in range(3))
        beam(k, m0, m1, 0.048, 0.048, rail_uv)
        hn = np.cross(np.array(b1) - np.array(b0), np.array(t0) - np.array(b0))
        for step_k in (1, 2, 3, 4):
            f = step_k / 5.0
            pa = tuple(b0[j] + (b1[j] - b0[j]) * f for j in range(3))
            pb = tuple(t0[j] + (t1[j] - t0[j]) * f for j in range(3))
            ribbon(k, pa, pb, hn, 0.026, wire_uv)
        for f in (0.25, 0.75):
            pa = tuple(b0[j] + (t0[j] - b0[j]) * f for j in range(3))
            pb = tuple(b1[j] + (t1[j] - b1[j]) * f for j in range(3))
            ribbon(k, pa, pb, hn, 0.026, wire_uv)

    # 4. East (+X) walk-through groundskeeper gateway (P5..P6 open) & swung-open chain-link gate leaf
    beam(k, (4.55, 2.22, 0.35), (5.65, 2.22, 1.25), 0.075, 0.075, rail_uv)
    gp0, gp1 = (4.60, 0.31), (5.48, -0.48)
    beam(k, (gp0[0], 0.12, gp0[1]), (gp1[0], 0.12, gp1[1]), 0.06, 0.06, rail_uv)
    beam(k, (gp0[0], 2.08, gp0[1]), (gp1[0], 2.08, gp1[1]), 0.06, 0.06, rail_uv)
    k.box(gp1[0] - 0.03, gp1[0] + 0.03, 0.09, 2.11, gp1[1] - 0.03, gp1[1] + 0.03, post_uv, "NSEWU")
    add_open_lattice(k, gp0, gp1, 0.15, 2.05, wire_uv, step=0.68)

    # 5. West wing on-deck bat & batting-helmet rack, blank rules board, and east umpire ball bucket
    beam(k, (-4.65, 1.15, 0.56), (-5.50, 1.15, 1.26), 0.28, 0.06, sdark, caps=True)
    bat_uv = p["bat"].uv()
    for bx_bat, bz_bat in ((-4.88, 0.78), (-5.18, 1.02)):
        beam(k, (bx_bat, 0.24, bz_bat + 0.06), (bx_bat + 0.04, 1.12, bz_bat - 0.02), 0.055, 0.055, bat_uv, caps=True)
    helm_uv = p["helmet"].uv()
    for hx_h, hz_h in ((-4.85, 0.72), (-5.32, 1.10)):
        k.box(hx_h - 0.12, hx_h + 0.12, 1.18, 1.36, hz_h - 0.13, hz_h + 0.13, helm_uv, "NSEWU")

    # Blank field-rules sign_panel on west wing (oriented along P0..P1 wing!)
    sp0, sp1 = (-4.80, 0.45), (-5.52, 1.04)
    sdx, sdz = sp1[0] - sp0[0], sp1[1] - sp0[1]
    slen = math.hypot(sdx, sdz)
    snx, snz = -sdz / slen * 0.03, sdx / slen * 0.03
    ruv = p["rules"].uv()
    k.quad([(sp0[0] + snx, 1.41, sp0[1] + snz), (sp1[0] + snx, 1.41, sp1[1] + snz),
            (sp1[0] + snx, 2.03, sp1[1] + snz), (sp0[0] + snx, 2.03, sp0[1] + snz)], ruv)
    k.quad([(sp1[0] - snx, 1.41, sp1[1] - snz), (sp0[0] - snx, 1.41, sp0[1] - snz),
            (sp0[0] - snx, 2.03, sp0[1] - snz), (sp1[0] - snx, 2.03, sp1[1] - snz)], ruv)

    # Umpire's blue ball bucket behind east corner post (+2.85, z = -1.68)
    k.box(2.67, 3.03, 0.02, 0.50, -1.86, -1.50, p["bucket"].uv(), "NSEWU",
          uvs={"U": p["lid_white"].uv()})

    k.bake(strength=0.38, reach=2.4)
    return k


def build_far(s, p):
    """Open see-through distance LOD (92 triangles, 1 surface — zero solid boards across wire bays)."""
    k = Skin(s)
    rail_uv = p["rail"].uv()
    kick_uv = p["kick"].uv()

    # 7 vertical post ribbons (7 * 4 = 28 tris)
    for px, pz, ph in POSTS:
        ribbon(k, (px, 0.0, pz), (px, ph, pz), (0.0, 0.0, 1.0), 0.13, rail_uv)

    # 5 green base kickboards + 5 top rails (10 * 4 = 40 tris) — wire bays left 100% open & see-through!
    for i in range(5):
        p0, p1 = (POSTS[i][0], POSTS[i][1]), (POSTS[i + 1][0], POSTS[i + 1][1])
        top_h = POSTS[i][2] if i == 0 else 4.20
        n = (-(p1[1] - p0[1]), 0.0, p1[0] - p0[0])
        ribbon(k, (p0[0], 0.38, p0[1]), (p1[0], 0.38, p1[1]), n, 0.68, kick_uv)
        ribbon(k, (p0[0], top_h - 0.04, p0[1]), (p1[0], top_h - 0.04, p1[1]), n, 0.11, rail_uv)

    # Open cantilevered hood outline pipes: 3 main ribs + 4 front lip bars (7 * 4 - 4 = 24 tris)
    hood_bases = [(POSTS[i][0], 4.20, POSTS[i][1]) for i in range(1, 6)]
    for i in (0, 2, 4):
        ribbon(k, hood_bases[i], HOOD_TIPS[i], (1.0, 0.0, 0.0), 0.11, rail_uv)
    for i in range(4):
        ribbon(k, HOOD_TIPS[i], HOOD_TIPS[i + 1], (0.0, 1.0, 0.0), 0.11, rail_uv)

    k.bake(strength=0.20, inset=0.5)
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
        "The painted municipal ballfield diamond backstop: angled galvanized pipe frame with forward foul-ball "
        "hood, open see-through chain-link wire lattice, painted green base kickboards, west bat/helmet rack and "
        "blank rules board, and east walk-through gateway with swung-open gate leaf and umpire ball bucket. "
        "One role, `painted`, in its own colors. Same solid shape as oxgate_ballfield_backstop.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the open painted ballfield backstop frame, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
