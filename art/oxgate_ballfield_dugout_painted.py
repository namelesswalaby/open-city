"""The painted municipal ballfield players' dugout and gear closet: today's `oxgate_ballfield_dugout`
(10.4 x 3.1 m footprint, 8.0 m painted buff concrete-block players' shelter with corrugated green steel shed
roof, yellow foul-ball fascia pad, blank team header plaque, waist-high open chain-link guard screen with
yellow leaning pad, two wide walk-in end entries, cedar team bench, helmet cubby shelf, bat rack, lineup
clipboard and orange water jug, joined to a 2.0 m east equipment closet with open doorway) drawn the painted way.

Same walk-in dugout ends, open front guard wire, open east gear-closet doorway, bench and solid shape as
today's model, which is not changed. Concrete-block courses, rear ventilation louvers, roof corrugations,
lineup sheet, cooler spigot and chalk-bag folds are paint. Interior closet room and dugout gear are placed in
their own `inside` node. Includes `oxgate_ballfield_dugout_painted_far`.

Run with:  python3 art/build.py oxgate_ballfield_dugout_painted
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
from oc_game import wall_pieces
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, ramp

NAME = "oxgate_ballfield_dugout_painted"
TODAY = "oxgate_ballfield_dugout"
FLOOR_Y = 0.04
T = 0.22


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
    across = np.array((1.0, 0.0, 0.0)) if na < 1e-6 else across / na
    hw = across * (width / 2.0)
    q0, q1, q2, q3 = pa - hw, pb - hw, pb + hw, pa + hw
    k.quad([q0, q1, q2, q3], uv)
    k.quad([q1, q0, q3, q2], uv)


def add_open_guard_wire(k, x0, x1, y0, y1, z, wire_uv, step=0.52):
    span, h = x1 - x0, y1 - y0
    t = -h
    while t < span + 0.01:
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.12:
            ribbon(k, (x0 + t + u0, y0 + u0, z), (x0 + t + u1, y0 + u1, z), (0.0, 0.0, 1.0), 0.022, wire_uv)
            ribbon(k, (x0 + t + u0, y1 - u0, z), (x0 + t + u1, y1 - u1, z), (0.0, 0.0, 1.0), 0.022, wire_uv)
        t += step


def sloped_slab(k, outline, lo, hi, uv_top, uv_under, uv_edge, far=False):
    n = len(outline)
    low = [(x, lo[i], z) for i, (x, z) in enumerate(outline)]
    top = [(x, hi[i], z) for i, (x, z) in enumerate(outline)]
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    order = list(range(n)) if area < 0 else list(range(n))[::-1]
    k.quad([top[i] for i in order], uv_top)
    if not far:
        k.quad([low[i] for i in order[::-1]], uv_under)
    for j in range(n):
        a, b = order[j], order[(j + 1) % n]
        k.quad([low[a], low[b], top[b], top[a]], uv_edge)


def paint_louver(r, x0, y0, x1, y1):
    r.fill("#224d37", r.box(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04))
    r.fill("#1d2126", r.box(x0, y0, x1, y1))
    for sy in np.arange(y0 + 0.04, y1 - 0.02, 0.065):
        r.fill("#565e66", r.box(x0 + 0.02, sy, x1 - 0.02, sy + 0.028))
    r.raised(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, 0.02)


def paint(png):
    s = Sheet(512, 512, ss=4, seed=5623)
    p = {}

    # 1. Outer rear buff CMU wall (8.00 x 2.38 m): seen from north (-Z), x runs +3.00 -> -5.00 (0..8.00)
    r = p["rear_out"] = s.place(256, 76, 8.00, 2.38, name="rear block wall")
    op.brick(r, "#dfd8c5", course=0.20, length=0.40)
    r.fill("#224d37", r.box(0, 2.16, 8.00, 2.38))
    r.shade(r.box(0, 2.11, 8.00, 2.16), SOOT, 0.45)
    for vx in (-2.80, 0.80):
        ux = 3.00 - vx  # north wall u=0 at x=+3.00, u=8.00 at x=-5.00
        paint_louver(r, ux - 0.78, 1.78, ux + 0.78, 2.12)
        r.drip(ux - 0.65, 1.74, 0.55, 0.07, STAIN, 0.35)
    r.fill("#9c6d48", (1 - ramp(r.Y, 0.0, 0.48)) * (0.4 + 0.6 * r.noise(0.5, 0.25)), 0.35)
    op.weather(r, top=0.25, foot=0.35, runs=3)

    # 2. Inner dugout rear CMU wall (7.56 x 2.40 m): seen from south (+Z), x runs -4.78 -> +2.78 (0..7.56)
    r = p["rear_in"] = s.place(240, 76, 7.56, 2.40, name="dugout inner back wall")
    op.brick(r, "#d9d2bf", course=0.20, length=0.40)
    ix = lambda gx: gx - (-4.78)
    for vx in (-2.80, 0.80):
        ux = ix(vx)
        paint_louver(r, ux - 0.78, 1.78, ux + 0.78, 2.12)
    # Cedar bench backrest board painted/mounted across x = -4.20..+2.04 at y = 0.56..0.80 + cleat scuffs below
    r.shade(r.box(ix(-4.20), 0.51, ix(2.04), 0.56), NIGHT, 0.45)
    r.fill("#996b42", r.box(ix(-4.20), 0.56, ix(2.04), 0.80))
    r.shade(r.box(ix(-4.20), 0.67, ix(2.04), 0.69), "#4f341c", 0.5)
    r.shade(r.box(ix(-4.20), 0.04, ix(2.04), 0.42) * (r.noise(0.35, 0.18) > 0.48), "#4a433c", 0.32)
    # Under-cubby shadow at y = 1.40..1.54
    r.shade(r.box(ix(-3.75), 1.38, ix(1.45), 1.54), NIGHT, 0.38)
    # Lineup clipboard mounted at x = +2.15, y = 1.15..1.73 (ruled sheet, no invented names)
    cx = ix(2.15)
    r.shade(r.box(cx - 0.20, 1.12, cx + 0.24, 1.71), NIGHT, 0.42)
    r.fill("#5e4026", r.box(cx - 0.22, 1.15, cx + 0.22, 1.73))
    r.fill("#f3efe2", r.box(cx - 0.17, 1.20, cx + 0.17, 1.66))
    r.fill("#9aa3ac", r.box(cx - 0.07, 1.64, cx + 0.07, 1.71))
    for ly in np.arange(1.26, 1.60, 0.055):
        r.shade(r.box(cx - 0.13, ly, cx + 0.13, ly + 0.012), "#586068", 0.40)

    # 3. Side buff CMU wall (2.80 x 2.86 m)
    r = p["side_cmu"] = s.place(92, 92, 2.80, 2.86, name="side block wall")
    op.brick(r, "#dcd5c2", course=0.20, length=0.40)
    r.fill("#9c6d48", (1 - ramp(r.Y, 0.0, 0.45)) * (0.4 + 0.6 * r.noise(0.4, 0.25)), 0.32)
    op.weather(r, top=0.22, foot=0.35, runs=2)

    # 4. East equipment closet green painted wall (2.50 x 2.46 m)
    r = p["closet_wall"] = s.place(84, 82, 2.50, 2.46, name="green gear closet wall")
    op.brick(r, "#25523b", course=0.20, length=0.40, lively=0.25)
    r.fill("#8c5f3e", (1 - ramp(r.Y, 0.0, 0.38)) * (0.4 + 0.6 * r.noise(0.4, 0.2)), 0.30)
    op.weather(r, top=0.25, foot=0.35, runs=2)

    # 5. Corrugated dark-green steel shed roof (8.26 x 3.30 m) & planked underside
    r = p["roof"] = s.place(200, 84, 8.26, 3.30, name="corrugated green roof")
    r.fill("#2f463a")
    r.mottle(1.8, 1.2, 0.10)
    rib = ((r.X / 0.16) % 1)
    r.shade(rib < 0.32, NIGHT, 0.34)
    r.light((rib >= 0.32) & (rib < 0.56), "#769c87", 0.16)
    r.shade(ramp(r.noise(1.1, 0.8), 0.58, 0.88), SOOT, 0.28)
    r.drip(2.1, 3.2, 1.8, 0.14, RUST, 0.28)

    r = p["under_roof"] = s.place(80, 64, 3.20, 2.60, name="roof underside")
    oh.planks(r, "#59432e", 0.18, 0.25)
    r.shade(1.0, NIGHT, 0.22)

    # 6. Dugout & closet concrete floor (10.10 x 2.86 m) with red infield clay footprints & home-plate dirt
    r = p["floor"] = s.place(200, 58, 10.10, 2.86, name="dugout concrete floor")
    r.fill("#a8a49a")
    r.mottle(1.8, 1.2, 0.12)
    for jx in (2.0, 4.0, 6.0, 8.0):
        r.shade(r.box(jx, 0, jx + 0.03, 2.86), SOOT, 0.42)
    # Red infield dirt tracked in through west (-4.0) and east (+2.1) walk-in openings & along bench front
    r.fill("#9c6844", r.oval(1.0, 0.75, 0.85, 0.65, 0.7) * (0.4 + 0.6 * r.noise(0.3, 0.3)), 0.45)
    r.fill("#9c6844", r.oval(7.1, 0.75, 0.80, 0.65, 0.7) * (0.4 + 0.6 * r.noise(0.3, 0.3)), 0.42)
    r.fill("#8f5f3e", r.box(0.8, 1.35, 7.2, 2.10) * (r.noise(0.4, 0.25) > 0.42), 0.32)
    # White lime-chalk dust spill inside east gear closet (x = 8.4..9.6)
    r.light(r.oval(8.8, 1.9, 0.55, 0.45, 0.7), "#f5f3ec", 0.45)

    # 7. Yellow vinyl foul-ball pad, blank team sign_panel, cedar bench, orange water jug & chalk bag
    r = p["pad_yellow"] = s.place(144, 16, 4.72, 0.24, name="yellow foul-ball pad")
    r.fill("#e2aa26")
    r.mottle(0.8, 0.1, 0.07)
    r.light(r.box(0, 0.15, 4.72, 0.22), "#ffea9e", 0.30)
    r.shade(r.box(0, 0.0, 4.72, 0.06), "#7d5a0d", 0.38)
    for seam_x in np.arange(0.94, 4.6, 0.94):
        r.shade(r.box(seam_x, 0, seam_x + 0.025, 0.24), "#6e4e0a", 0.45)

    r = p["team_sign"] = s.place(144, 20, 3.40, 0.30, name="blank team sign")
    r.fill("#224d37")
    r.fill("#f3efe2", r.box(0.09, 0.05, 3.31, 0.25))
    r.mottle(0.8, 0.15, 0.05)
    r.raised(0.09, 0.05, 3.31, 0.25, 0.018, sunk=True)

    r = p["bench"] = s.place(160, 18, 6.24, 0.38, name="cedar team bench")
    oh.planks(r, "#9e6f45", 0.13, 0.45)
    r.light(r.oval(3.12, 0.19, 2.4, 0.14, 0.8), "#dfb98e", 0.18)

    r = p["cooler"] = s.place(28, 36, 0.44, 0.58, name="orange water cooler")
    r.fill("#db5c24")
    r.mottle(0.2, 0.2, 0.06)
    r.fill("#f2efe8", r.box(0, 0.50, 0.44, 0.58))
    r.fill("#f2efe8", r.box(0.06, 0.36, 0.38, 0.42))  # side handles/band
    r.fill("#262a2e", r.box(0.18, 0.07, 0.26, 0.15))  # spigot recess
    r.fill("#d93829", r.box(0.20, 0.11, 0.24, 0.16))

    r = p["chalk_bag"] = s.place(36, 20, 0.58, 0.24, name="lime chalk bag")
    r.fill("#eeeae0")
    r.mottle(0.25, 0.12, 0.07)
    r.fill("#2b5685", r.box(0.08, 0.08, 0.50, 0.16))
    r.shade(1 - ramp(r.Y, 0.0, 0.06), SOOT, 0.32)

    r = p["closet_door"] = s.place(44, 100, 0.82, 2.02, name="gear closet door")
    oh.planks(r, "#224d37", 0.14, 0.25)
    r.raised(0.06, 0.08, 0.76, 1.94, 0.03)
    r.fill("#2d3238", r.oval(0.70, 0.98, 0.03, 0.04))

    r = p["pipe"] = s.place(14, 96, 0.26, 2.84, name="galvanized pipe")
    r.fill("#9ea7b0")
    r.light(r.box(0.04, 0, 0.10, 2.84), "#dfe7ee", 0.30)
    r.shade(r.box(0.18, 0, 0.26, 2.84), "#505860", 0.35)

    r = p["wire"] = s.place(48, 8, 1.10, 0.08, name="chain-link wire")
    r.fill("#b4bdc6")
    r.light(((r.X / 0.08) % 1 < 0.45), "#e4ecf2", 0.26)

    p.update(oh.swatches(s, dict(
        concrete="#ada99f",
        wood_dark="#5e4026",
        helmet_blue="#2b5685",
        lid_white="#f2efe8",
        trim_green="#224d37",
        cedar="#996b42",
    )))
    s.save(png)
    return s, p


def add_sloped_end_wall(k, x_outer, x_inner, z0, z1, y_rear, y_front, uv_out, uv_in, uv_edge):
    """CMU end/divider wall from FLOOR_Y up to sloped roof underside (y_rear at z0 -> y_front at z1)."""
    k.quad([(x_inner, FLOOR_Y, z0), (x_inner, FLOOR_Y, z1), (x_inner, y_front, z1), (x_inner, y_rear, z0)],
           uv_in)  # faces +X if x_inner > x_outer? Check below!


def build_near(s, p):
    k = Skin(s)
    x0, xm, x1 = -5.00, 3.00, 5.05
    z0, z1, ze1 = -1.45, 1.35, 1.05
    h_rear, h_front = 2.42, 2.88
    hc_rear, hc_front = 2.16, 2.50

    conc = p["concrete"].uv()
    side_uv = p["side_cmu"].uv()
    cwall = p["closet_wall"].uv()
    tgreen = p["trim_green"].uv()
    pipe_uv = p["pipe"].uv()
    wire_uv = p["wire"].uv()
    wdark = p["wood_dark"].uv()

    # 1. Concrete slabs & sunken footings (walkable step-free floors)
    k.box(x0 - 0.02, xm + 0.02, -0.34, FLOOR_Y, z0 - 0.03, z1 + 0.03, conc, "NSW",
          uvs={"U": p["floor"].uv(0, 0, 8.04, 2.86)})
    k.up(x0 - 0.02, xm + 0.02, z0 - 0.03, z1 + 0.03, FLOOR_Y, p["floor"].uv(0, 0, 8.04, 2.86))
    k.box(xm, x1 + 0.02, -0.34, FLOOR_Y, z0 - 0.03, ze1 + 0.03, conc, "NSEU",
          uvs={"U": p["floor"].uv(8.00, 0.30, 10.07, 2.86)})

    # 2. Main dugout rear & sloped side CMU walls (both outside & open-front visible inner faces in `outside`!)
    k.north(x0, xm, FLOOR_Y, h_rear, z0, p["rear_out"].uv())
    k.south(x0 + T, xm - T, FLOOR_Y, h_rear, z0 + T, p["rear_in"].uv())

    # West end wall (x0 .. x0 + T, z0 .. z1, sloped h_rear -> h_front)
    k.quad([(x0, FLOOR_Y, z0), (x0, FLOOR_Y, z1), (x0, h_front, z1), (x0, h_rear, z0)], side_uv)  # west (-X)
    k.quad([(x0 + T, FLOOR_Y, z1), (x0 + T, FLOOR_Y, z0 + T), (x0 + T, h_rear, z0 + T), (x0 + T, h_front, z1)], side_uv)  # east (+X)
    k.south(x0, x0 + T, FLOOR_Y, h_front, z1, side_uv)

    # Shared divider wall at xm (xm - T .. xm): west face inside dugout, east face above closet & front step (+X)
    k.quad([(xm - T, FLOOR_Y, z0 + T), (xm - T, FLOOR_Y, z1), (xm - T, h_front, z1), (xm - T, h_rear, z0 + T)], side_uv)
    k.east(ze1, z1, FLOOR_Y, h_front, xm, side_uv)
    k.quad([(xm, hc_front - 0.08, ze1), (xm, hc_rear - 0.08, z0), (xm, h_rear, z0), (xm, h_front, ze1)], side_uv)
    k.south(xm - T, xm, FLOOR_Y, h_front, z1, side_uv)

    # Front (+Z) galvanized support columns leaving two wide step-free walk-in doorways
    for px_f in (-3.25, -0.95, 1.35):
        k.box(px_f - 0.055, px_f + 0.055, FLOOR_Y, h_front, z1 - 0.135, z1 - 0.025, pipe_uv, "NSEW")

    # Sloped corrugated green steel shed roof over main dugout + yellow foul-ball lip pad & blank team sign
    sloped_slab(
        k,
        [(x0 - 0.16, z0 - 0.22), (xm + 0.10, z0 - 0.22), (xm + 0.10, z1 + 0.28), (x0 - 0.16, z1 + 0.28)],
        [2.38, 2.38, 2.88, 2.88],
        [2.50, 2.50, 3.02, 3.02],
        p["roof"].uv(),
        p["under_roof"].uv(),
        tgreen,
    )
    ypad = p["pad_yellow"].uv()
    k.box(-5.14, 3.14, 2.85, 3.03, z1 + 0.26, z1 + 0.36, ypad, "NSEWUD")
    tsign = p["team_sign"].uv()
    k.box(-2.65, 0.75, 2.55, 2.85, z1 - 0.05, z1 + 0.03, tgreen, "NSEWUD", uvs={"S": tsign})

    # 3. Front waist-high open chain-link guard rail with yellow padded leaning bar (never a solid board!)
    gz = z1 - 0.08
    beam(k, (-3.25, 0.12, gz), (1.35, 0.12, gz), 0.06, 0.06, pipe_uv)
    k.box(-3.31, 1.41, 1.05, 1.18, gz - 0.07, gz + 0.07, ypad, "NSEWUD")
    add_open_guard_wire(k, -3.19, -1.01, 0.16, 1.05, gz, wire_uv)
    add_open_guard_wire(k, -0.89, 1.29, 0.16, 1.05, gz, wire_uv)

    # Long cedar team bench (visible from across diamond through open dugout front)
    k.box(-4.20, 2.04, FLOOR_Y + 0.40, FLOOR_Y + 0.46, -1.13, -0.75, p["bench"].uv(), "NSEWUD")
    for lx_b in (-3.85, -2.00, -0.15, 1.70):
        k.box(lx_b - 0.04, lx_b + 0.04, FLOOR_Y, FLOOR_Y + 0.40, -1.11, -0.77, tgreen, "NSEW")

    # 4. Attached east equipment closet outer shell & roof (doorway x = 3.98, width 1.15, head 2.08 open!)
    k.north(xm, x1, FLOOR_Y, hc_rear, z0, cwall)
    k.quad([(x1, FLOOR_Y, ze1), (x1, FLOOR_Y, z0), (x1, hc_rear, z0), (x1, hc_front, ze1)], cwall)  # east (+X)
    door_gap = [(3.98, 1.15, FLOOR_Y, 2.08)]
    for a, b, y0, y1 in wall_pieces(xm, x1, FLOOR_Y, hc_front, door_gap):
        k.south(a, b, y0, y1, ze1, p["closet_wall"].uv(a - xm, y0 - FLOOR_Y, b - xm, y1 - FLOOR_Y))
    oh.jambs(k, tgreen, "south", 3.98 - 0.575, 3.98 + 0.575, FLOOR_Y, 2.08, ze1, T)
    # Swung-out closet door leaf
    cdoor = p["closet_door"].uv()
    k.box(4.85, 4.91, FLOOR_Y + 0.01, FLOOR_Y + 2.03, ze1 + 0.01, ze1 + 0.83, tgreen, "NSEWUD",
          uvs={"W": cdoor, "E": op.flip(cdoor)})

    sloped_slab(
        k,
        [(xm - 0.02, z0 - 0.18), (x1 + 0.16, z0 - 0.18), (x1 + 0.16, ze1 + 0.20), (xm - 0.02, ze1 + 0.20)],
        [2.12, 2.12, 2.48, 2.48],
        [2.24, 2.24, 2.60, 2.60],
        p["roof"].uv(0, 0, 2.25, 2.86),
        p["under_roof"].uv(),
        tgreen,
    )

    # 5. `inside` node: enclosed east gear-closet room interior + small dugout interior gear props!
    k.start_inside()
    # Gear closet inner walls
    k.south(xm, x1 - T, FLOOR_Y, hc_rear, z0 + T, cwall)
    k.quad([(x1 - T, FLOOR_Y, z0 + T), (x1 - T, FLOOR_Y, ze1 - T), (x1 - T, hc_front, ze1 - T), (x1 - T, hc_rear, z0 + T)], cwall)
    k.quad([(xm, FLOOR_Y, ze1 - T), (xm, FLOOR_Y, z0 + T), (xm, hc_rear, z0 + T), (xm, hc_front, ze1 - T)], cwall)
    for a, b, y0, y1 in wall_pieces(xm, x1 - T, FLOOR_Y, hc_front, door_gap):
        k.north(a, b, y0, y1, ze1 - T, p["closet_wall"].uv(a - xm, y0 - FLOOR_Y, b - xm, y1 - FLOOR_Y))

    # Stacked baseline-chalk bags & drag rake inside closet
    cbag = p["chalk_bag"].uv()
    k.box(3.23, 3.81, FLOOR_Y, FLOOR_Y + 0.24, -1.15, -0.75, cbag, "NSEWU", uvs={"U": p["lid_white"].uv()})
    k.box(3.27, 3.81, FLOOR_Y + 0.24, FLOOR_Y + 0.44, -1.14, -0.76, cbag, "NSEWU", uvs={"U": p["lid_white"].uv()})
    beam(k, (4.62, FLOOR_Y + 0.06, -0.95), (4.68, FLOOR_Y + 1.65, -1.12), 0.05, 0.05, p["cedar"].uv())
    k.box(4.36, 4.88, FLOOR_Y, FLOOR_Y + 0.10, -0.95, -0.85, pipe_uv, "NSEWU")

    # Dugout upper helmet cubby shelf, 3 blue batting helmets, west bat rack & orange team water cooler
    k.box(-3.75, 1.45, 1.55, 1.61, -1.22, -0.86, wdark, "NSEWUD")
    for cx_div in (-3.65, -2.40, -1.15, 0.10, 1.35):
        k.box(cx_div - 0.02, cx_div + 0.02, 1.61, 1.82, -1.21, -0.87, wdark, "EWU")
    hblue = p["helmet_blue"].uv()
    for hx_b in (-3.05, -1.78, 0.72):
        k.box(hx_b - 0.12, hx_b + 0.12, 1.61, 1.79, -1.15, -0.89, hblue, "NSEWU")

    # West upright bat rack & 4 bats
    k.box(-4.76, -4.52, FLOOR_Y + 0.49, FLOOR_Y + 0.55, -0.68, 0.28, wdark, "NSEWUD")
    k.box(-4.77, -4.51, FLOOR_Y, FLOOR_Y + 0.10, -0.69, 0.29, wdark, "NSEWU")
    for bz_bat, b_uv in ((-0.52, p["cedar"].uv()), (-0.30, pipe_uv), (-0.08, p["cedar"].uv()), (0.16, wdark)):
        beam(k, (-4.62, FLOOR_Y + 0.10, bz_bat), (-4.60, FLOOR_Y + 0.98, bz_bat), 0.055, 0.055, b_uv, caps=True)

    # Orange cylindrical/box team water cooler on wooden stand (+2.42, z = -0.92)
    k.box(2.19, 2.65, FLOOR_Y, FLOOR_Y + 0.54, -1.15, -0.69, wdark, "NSEWU")
    k.box(2.22, 2.62, FLOOR_Y + 0.54, FLOOR_Y + 1.12, -1.12, -0.72, p["cooler"].uv(), "NSEWU",
          uvs={"U": p["lid_white"].uv()})

    k.bake(
        strength=0.46,
        reach=2.8,
        inside=lambda q: 0.96 if (3.02 < q[0] < 4.82 and -1.24 < q[2] < 0.84 and 0.05 < q[1] < 2.25) else None,
    )
    return k


def build_far(s, p):
    """Low-triangle distance LOD (88 triangles, 1 surface) keeping open dugout shelter, yellow pad and east closet."""
    k = Skin(s)
    x0, xm, x1 = -5.00, 3.00, 5.05
    z0, z1, ze1 = -1.45, 1.35, 1.05
    h_rear, h_front = 2.42, 2.88
    hc_rear, hc_front = 2.16, 2.50

    conc = p["concrete"].uv()
    side_uv = p["side_cmu"].uv()
    cwall = p["closet_wall"].uv()
    tgreen = p["trim_green"].uv()
    ypad = p["pad_yellow"].uv()
    pipe_uv = p["pipe"].uv()

    # Slabs (10 tris)
    k.box(x0, x1, -0.24, FLOOR_Y, z0, z1, conc, "NSEWU", uvs={"U": p["floor"].uv()})

    # Dugout back & sloped end walls, seen from outside and inside open front (18 tris)
    k.north(x0, xm, FLOOR_Y, h_rear, z0, p["rear_out"].uv())
    k.south(x0 + T, xm - T, FLOOR_Y, h_rear, z0 + T, p["rear_in"].uv())
    k.quad([(x0, FLOOR_Y, z0), (x0, FLOOR_Y, z1), (x0, h_front, z1), (x0, h_rear, z0)], side_uv)
    k.quad([(x0 + T, FLOOR_Y, z1), (x0 + T, FLOOR_Y, z0 + T), (x0 + T, h_rear, z0 + T), (x0 + T, h_front, z1)], side_uv)
    k.quad([(xm - T, FLOOR_Y, z0 + T), (xm - T, FLOOR_Y, z1), (xm - T, h_front, z1), (xm - T, h_rear, z0 + T)], side_uv)
    k.quad([(xm, hc_front, ze1), (xm, hc_rear, z0), (xm, h_rear, z0), (xm, h_front, ze1)], side_uv)

    # Front columns + yellow guard rail bar + yellow fascia lip + team sign (30 tris)
    for px_f in (-3.25, -0.95, 1.35):
        ribbon(k, (px_f, FLOOR_Y, z1 - 0.08), (px_f, h_front, z1 - 0.08), (0.0, 0.0, 1.0), 0.12, pipe_uv)
    ribbon(k, (-3.30, 1.11, z1 - 0.08), (1.40, 1.11, z1 - 0.08), (0.0, 0.0, 1.0), 0.14, ypad)
    k.south(-5.14, 3.14, 2.85, 3.03, z1 + 0.34, ypad)
    k.south(-2.65, 0.75, 2.55, 2.85, z1 + 0.02, p["team_sign"].uv())

    # East closet block + two sloped green roofs (30 tris)
    k.north(xm, x1, FLOOR_Y, hc_rear, z0, cwall)
    k.quad([(x1, FLOOR_Y, ze1), (x1, FLOOR_Y, z0), (x1, hc_rear, z0), (x1, hc_front, ze1)], cwall)
    k.south(xm, x1, FLOOR_Y, hc_front, ze1, cwall)
    sloped_slab(
        k,
        [(x0 - 0.16, z0 - 0.22), (xm + 0.10, z0 - 0.22), (xm + 0.10, z1 + 0.28), (x0 - 0.16, z1 + 0.28)],
        [2.38, 2.38, 2.88, 2.88],
        [2.50, 2.50, 3.02, 3.02],
        p["roof"].uv(),
        p["under_roof"].uv(),
        tgreen,
        far=True,
    )
    sloped_slab(
        k,
        [(xm - 0.02, z0 - 0.18), (x1 + 0.16, z0 - 0.18), (x1 + 0.16, ze1 + 0.20), (xm - 0.02, ze1 + 0.20)],
        [2.12, 2.12, 2.48, 2.48],
        [2.24, 2.24, 2.60, 2.60],
        p["roof"].uv(0, 0, 2.25, 2.86),
        p["under_roof"].uv(),
        tgreen,
        far=True,
    )

    k.bake(strength=0.25, inset=0.8)
    return k


def main():
    oc.reset()
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    solid = op.borrow_solid(importlib.import_module(TODAY), NAME)
    s, p = paint(png)
    k = build_near(s, p)
    k.make(NAME, png, part="outside")
    k.make("inside", png, part="inside")
    print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
    solid.name = "solid-colonly"
    op.export_painted(
        NAME,
        ROOT,
        "The painted municipal ballfield players' dugout and gear closet: painted buff concrete-block shelter "
        "with corrugated green steel roof, yellow foul-ball pad, blank team sign, open chain-link guard rail, "
        "cedar bench, cubby shelf, bat rack, lineup board and orange water cooler, joined to a green east gear "
        "closet. One role, `painted`, in its own colors. The closet room and interior gear are in `inside`. "
        "Same solid shape as oxgate_ballfield_dugout.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted ballfield dugout, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
