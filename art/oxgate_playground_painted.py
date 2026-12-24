"""The painted neighborhood park playground: today's `oxgate_playground` (10.7 x 6.6 m curbed woodchip pit,
steel tripod swing frame with three unequal swings and blank sponsor plaque, offset east timber climbing fort
with tilted cedar roof, rear rung ladder, play steering wheel, stainless slide, spring rider and balance beam)
drawn the painted way.

Same curbed openings, climbing ladder, fort deck, slide, swings and solid shape as today's model, which is not
changed. Scuffed heel pits under the swings, woodchip grain, plank seams, shingle tabs, painted chain links and
bolt heads are paint. Includes `oxgate_playground_painted_far`.

Run with:  python3 art/build.py oxgate_playground_painted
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

NAME = "oxgate_playground_painted"
TODAY = "oxgate_playground"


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
        k.quad([pa + c[0], pa + c[1], pa + c[2], pa + c[3]], cu)
        k.quad([pb + c[1], pb + c[0], pb + c[3], pb + c[2]], cu)


def sloped_slab(k, outline, lo, hi, uv_top, uv_under, uv_edge, far=False):
    """Four-corner sloped canopy slab; outline in (x, z) clockwise/anticlockwise."""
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


def paint(png):
    s = Sheet(512, 512, ss=4, seed=5107)
    p = {}

    # 1. Mulch pit bed (10.52 x 6.42 m): brightened slightly so y=0 baked ground shade lands at warm cedar
    r = p["mulch"] = s.place(256, 156, 10.52, 6.42, name="woodchip pit")
    r.fill("#986943")
    r.mottle(2.4, 1.8, 0.14)
    # Soft broad shade under the east fort and along timber borders
    gx = lambda x: x + 5.31
    gy = lambda z: 3.31 - z
    r.shade(r.oval(gx(2.20), gy(-1.15), 1.35, 1.20, 0.65), NIGHT, 0.30)
    edge = np.minimum(np.minimum(r.X, r.mw - r.X), np.minimum(r.Y, r.mh - r.Y))
    r.shade(1 - ramp(edge, 0.0, 0.42), SOOT, 0.26)
    # Worn foot-drag hollows under the three unequal swings (deepest under the low belt swing)
    for sx, depth, wid in ((-3.55, 0.46, 0.95), (-2.35, 0.38, 0.82), (-1.22, 0.25, 0.62)):
        m = r.oval(gx(sx), gy(-0.25), 0.36, wid, 0.6)
        r.shade(m, "#3a281a", depth)
        r.fill("#a5947e", m * r.oval(gx(sx), gy(-0.25), 0.18, wid * 0.45, 0.7), depth * 0.55)
    # Slide landing scuff pit & walk-in desire paths
    m_slide = r.oval(gx(2.56), gy(2.90), 0.55, 0.65, 0.65)
    r.shade(m_slide, "#3d2a1b", 0.40)
    r.fill("#a89882", r.oval(gx(2.56), gy(2.95), 0.28, 0.32, 0.7), 0.28)
    r.shade(r.oval(gx(0.55), gy(2.55), 1.15, 0.85, 0.8), STAIN, 0.20)
    r.shade(r.oval(gx(1.83), gy(-2.55), 0.65, 0.55, 0.7), "#3d2a1b", 0.32)
    # Subtle woodchip texture last and faint
    r.mottle(0.24, 0.18, 0.07)
    chips = r.noise(0.11, 0.09, 2)
    r.light(ramp(chips, 0.70, 0.88), "#deb382", 0.15)
    r.shade(1 - ramp(chips, 0.16, 0.36), "#3a2515", 0.14)

    # 2. Timber curb border (4.80 x 0.32 m)
    r = p["curb"] = s.place(160, 24, 4.80, 0.32, name="timber curb")
    oh.planks(r, "#5c3f26", 0.16, 0.45)
    r.shade(1 - ramp(r.Y, 0.0, 0.12), SOOT, 0.45)
    r.light(ramp(r.Y, 0.24, 0.32), "#d6bc98", 0.18)
    for x in np.arange(0.45, 4.6, 0.95):
        r.fill("#8f98a0", r.oval(x, 0.22, 0.03, 0.03))
        r.drip(x, 0.20, 0.15, 0.05, RUST, 0.35)

    # 3. Fort platform deck (1.72 x 1.62 m)
    r = p["deck"] = s.place(88, 84, 1.72, 1.62, name="fort deck")
    oh.planks(r, "#66462b", 0.15, 0.65)
    # Worn pale patch from ladder to slide
    r.fill("#9c7852", r.oval(0.82, 0.85, 0.55, 0.62, 0.75) * (0.5 + 0.5 * r.noise(0.3, 0.3)), 0.32)
    r.shade(1 - ramp(np.minimum(np.minimum(r.X, r.mw - r.X), np.minimum(r.Y, r.mh - r.Y)), 0.0, 0.22), NIGHT, 0.35)

    # 4. Cedar shed canopy roof (2.14 x 2.04 m) and underside
    r = p["roof"] = s.place(112, 104, 2.14, 2.04, name="fort cedar roof")
    oh.roofing(r, "#6e472b", row=0.19, tab=0.28, mend=1, moss=0.35)
    r = p["under"] = s.place(64, 64, 2.00, 2.00, name="under fort roof")
    oh.planks(r, "#7d5736", 0.20, 0.25)
    for y in (0.35, 0.98, 1.62):
        r.shade(r.box(0, y, 2.0, y + 0.10), NIGHT, 0.42)

    # 5. Blank sponsor header plaque (2.44 x 0.52 m)
    r = p["plaque"] = s.place(128, 32, 2.44, 0.52, name="sponsor plaque")
    r.fill("#dea028")
    r.fill("#c43828", r.box(0.03, 0.03, 2.41, 0.49))
    r.fill("#f3efe2", r.box(0.13, 0.09, 2.31, 0.43))
    r.mottle(0.7, 0.3, 0.05)
    r.raised(0.13, 0.09, 2.31, 0.43, 0.02, sunk=True)
    for rx in (0.19, 2.25):
        for ry in (0.14, 0.38):
            r.fill("#7a8288", r.oval(rx, ry, 0.02, 0.02))
            r.drip(rx, ry - 0.01, 0.11, 0.035, RUST, 0.35)
    r.shade(r.oval(1.95, 0.47, 0.22, 0.06, 0.6), STAIN, 0.32)

    # 6. Stainless slide chute bed & painted red side rails
    r = p["slide"] = s.place(36, 144, 0.66, 2.84, name="slide chute")
    r.fill("#cfd7de")
    r.mottle(0.5, 1.2, 0.05, warm=False)
    mid_wear = np.clip(1 - np.abs(r.X - 0.33) / 0.22, 0, 1)
    r.light(mid_wear ** 1.3, "#f6fbff", 0.38)
    r.shade(1 - ramp(np.minimum(r.X, 0.66 - r.X), 0.0, 0.09), "#626d75", 0.38)
    r.shade(1 - ramp(r.Y, 0.0, 0.45), STAIN, 0.20)

    r = p["rail_red"] = s.place(128, 20, 2.80, 0.24, name="red pipe and rail")
    r.fill("#c43828")
    r.mottle(0.9, 0.2, 0.08)
    r.light(ramp(r.Y, 0.17, 0.24), "#ffd6c8", 0.28)
    r.shade(1 - ramp(r.Y, 0.0, 0.07), "#5c1a12", 0.42)
    r.fill("#8e9498", ramp(r.noise(0.25, 0.12, 2), 0.76, 0.90), 0.35)

    # 7. Swing header pipe with gold end collars & galvanized hanger clevises
    r = p["header"] = s.place(144, 20, 4.30, 0.36, name="swing header")
    r.fill("#c43828")
    r.mottle(1.0, 0.2, 0.08)
    r.light(r.box(0, 0.24, 4.30, 0.32), "#ffd2c2", 0.26)
    for gx_end in (0.04, 4.04):
        r.fill("#dea028", r.box(gx_end, 0, gx_end + 0.22, 0.36))
        r.shade(r.box(gx_end + 0.19, 0, gx_end + 0.23, 0.36), SOOT, 0.45)
    for sx in (-3.55, -2.35, -1.22):
        for dx in (-0.24, 0.24):
            hx = (sx + dx) - (-4.60)
            r.fill("#9aa3ab", r.box(hx - 0.04, 0, hx + 0.04, 0.36))
            r.drip(hx, 0.18, 0.16, 0.04, RUST, 0.35)

    # 8. Green tripod leg pipe & cedar timber post
    r = p["pipe_green"] = s.place(128, 20, 3.40, 0.34, name="green pipe")
    r.fill("#28593f")
    r.mottle(1.1, 0.2, 0.09)
    r.light(r.box(0, 0.22, 3.40, 0.30), "#8ab89c", 0.22)
    r.shade((1 - ramp(r.X, 0.0, 0.75)) * (0.4 + 0.6 * r.noise(0.25, 0.15)), SOOT, 0.48)

    r = p["post"] = s.place(128, 20, 3.40, 0.34, name="timber post")
    oh.planks(r, "#8c623d", 0.17, 0.35)
    r.shade((1 - ramp(r.X, 0.0, 0.70)) * (0.4 + 0.6 * r.noise(0.3, 0.15)), SOOT, 0.45)

    # 9. Galvanized chain strip
    r = p["chain"] = s.place(16, 96, 0.08, 2.20, name="swing chain")
    r.fill("#636b73")
    link = np.abs(((r.Y / 0.075) % 1) - 0.5) * 2
    r.fill("#b4bec6", (link < 0.68) * (np.abs(r.X - 0.04) < 0.028), 0.9)
    r.shade((link > 0.72), NIGHT, 0.45)
    r.fill("#929ba3", r.box(0, 2.08, 0.08, 2.20))

    # 10. Toddler bucket swing & spring rider details
    r = p["bucket"] = s.place(32, 24, 0.44, 0.28, name="bucket seat")
    r.fill("#dea028")
    r.mottle(0.25, 0.2, 0.07)
    r.fill("#26292e", r.box(0.04, 0.21, 0.40, 0.28))
    for lx in (0.14, 0.30):
        r.fill("#1d2024", r.oval(lx, 0.11, 0.055, 0.075))
    r.shade(1 - ramp(r.Y, 0.0, 0.08), SOOT, 0.35)

    r = p["rider"] = s.place(48, 24, 0.78, 0.26, name="spring rider body")
    r.fill("#dea028")
    r.mottle(0.35, 0.2, 0.07)
    for sx in (0.18, 0.36, 0.54):
        r.fill("#26292e", r.box(sx, 0.02, sx + 0.07, 0.24), 0.85)
    r.fill("#26292e", r.box(0.24, 0.18, 0.56, 0.26))
    r.shade(1 - ramp(r.Y, 0.0, 0.08), SOOT, 0.35)

    r = p["rider_head"] = s.place(24, 24, 0.26, 0.26, name="spring rider head")
    r.fill("#c43828")
    r.mottle(0.2, 0.2, 0.06)
    r.fill("#f3efe2", r.oval(0.18, 0.17, 0.036, 0.036))
    r.fill("#1d2024", r.oval(0.19, 0.17, 0.018, 0.018))
    r.shade(1 - ramp(r.Y, 0.0, 0.07), SOOT, 0.35)

    r = p["spring"] = s.place(20, 28, 0.18, 0.34, name="coil spring")
    r.fill("#1b1d20")
    coil = ((r.Y / 0.055 + r.X * 0.35) % 1)
    r.fill("#3d434a", (coil > 0.25) & (coil < 0.78))
    r.light((coil > 0.45) & (coil < 0.62), "#9aa3ab", 0.35)

    r = p["wheel"] = s.place(32, 32, 0.44, 0.44, name="steering wheel")
    r.fill("#734e30")
    ring = np.hypot(r.X - 0.22, r.Y - 0.22)
    r.fill("#c43828", (ring <= 0.21) & (ring >= 0.145))
    for ang in (0, 120, 240):
        rad = math.radians(ang)
        r.fill("#c43828", r.line(0.22, 0.22, 0.22 + 0.17 * math.cos(rad), 0.22 + 0.17 * math.sin(rad), 0.038))
    r.fill("#9aa3ab", ring <= 0.055)

    p.update(oh.swatches(s, dict(
        concrete="#b4b0a6",
        rubber="#26292e",
        gold="#dea028",
        galv="#9aa3ab",
        timber_dark="#6b4a2d",
    )))
    s.save(png)
    return s, p


def build_near(s, p):
    k = Skin(s)
    conc = p["concrete"].uv()
    curb_side = p["curb"].uv()
    curb_end = p["curb"].uv(0, 0, 0.22, 0.32)
    tdark = p["timber_dark"].uv()
    galv = p["galv"].uv()
    gold = p["gold"].uv()
    rub = p["rubber"].uv()

    # 1. Concrete footing skirt & woodchip pit bed
    k.box(-5.37, 5.27, -0.32, 0.00, -3.17, 3.37, conc, "NSEW")
    k.box(-5.37, 5.27, 0.00, 0.04, -3.17, 3.37, conc, "NSEWU", uvs={"U": p["mulch"].uv()})

    # 6 low heavy timber border curbs (exact openings preserved)
    x_curbs = [
        (-5.38, -0.62, 3.13, 3.31),
        (1.74, 5.26, 3.13, 3.31),
        (-5.36, -2.24, -3.11, -2.93),
        (-0.46, 5.26, -3.11, -2.93),
    ]
    for x0, x1, z0, z1 in x_curbs:
        uv_l = p["curb"].uv(0, 0, min(4.80, x1 - x0), 0.32)
        k.box(x0, x1, 0.04, 0.18, z0, z1, uv_l, "NSEWU", uvs={"E": curb_end, "W": curb_end})
    for x0, x1 in ((-5.31, -5.13), (5.03, 5.21)):
        k.box(x0, x1, 0.04, 0.18, -2.93, 3.13, curb_side, "NSEWU", uvs={"N": curb_end, "S": curb_end})

    # 2. West steel-pipe swing set (z = -0.25, top_y = 2.86)
    sz, top_y = -0.25, 2.86
    pg = p["pipe_green"].uv()
    for cx, spread in ((-4.45, -0.74), (-0.45, 0.68)):
        beam(k, (cx, -0.26, sz + 1.38), (cx, top_y, sz), 0.11, 0.11, pg)
        beam(k, (cx, -0.26, sz - 1.38), (cx, top_y, sz), 0.11, 0.11, pg)
        beam(k, (cx + spread, -0.26, sz), (cx, top_y, sz), 0.11, 0.11, pg)
        beam(k, (cx, 1.15, sz - 0.82), (cx, 1.15, sz + 0.82), 0.08, 0.08, pg)

    beam(k, (-4.60, top_y, sz), (-0.30, top_y, sz), 0.14, 0.14, p["header"].uv(), caps=True, end_uv=gold)

    # Top blank sponsor header plaque
    plq = p["plaque"].uv()
    k.box(-3.77, -1.33, top_y + 0.08, top_y + 0.60, sz - 0.05, sz + 0.05, gold, "NSEWUD",
          uvs={"S": plq, "N": op.flip(plq)})

    # Three unequal swings
    ch_uv = p["chain"].uv()
    for sx, sy, kind in ((-3.55, 0.52, "belt"), (-2.35, 0.64, "belt"), (-1.22, 0.80, "bucket")):
        for dx in (-0.24, 0.24):
            beam(k, (sx + dx, sy + 0.03, sz), (sx + dx, top_y - 0.04, sz), 0.042, 0.042, ch_uv)
        if kind == "belt":
            k.box(sx - 0.27, sx + 0.27, sy - 0.03, sy + 0.03, sz - 0.12, sz + 0.12, rub, "NSEWUD")
        else:
            b_uv = p["bucket"].uv()
            k.box(sx - 0.22, sx + 0.22, sy - 0.14, sy + 0.14, sz - 0.19, sz + 0.19, gold, "NSEWUD",
                  uvs={"S": b_uv, "N": b_uv, "U": rub})

    # 3. East timber play fort & stainless park slide
    tx0, tx1, tz0, tz1 = 1.35, 3.05, -1.95, -0.35
    deck_y = 1.46
    post_uv = p["post"].uv()
    for px, top_p in ((tx0 + 0.10, 3.22), (tx1 - 0.10, 2.84)):
        for pz in (tz0 + 0.10, tz1 - 0.10):
            beam(k, (px, -0.24, pz), (px, top_p, pz), 0.16, 0.16, post_uv)

    # Platform deck
    k.box(tx0 - 0.01, tx1 + 0.01, deck_y - 0.06, deck_y + 0.06, tz0 - 0.01, tz1 + 0.01, tdark, "NSEWUD",
          uvs={"U": p["deck"].uv(), "D": p["under"].uv()})

    # Tilted cedar canopy roof
    sloped_slab(
        k,
        [(tx0 - 0.20, tz0 - 0.22), (tx1 + 0.24, tz0 - 0.22), (tx1 + 0.24, tz1 + 0.22), (tx0 - 0.20, tz1 + 0.22)],
        [3.24, 2.80, 2.80, 3.24],
        [3.36, 2.92, 2.92, 3.36],
        p["roof"].uv(),
        p["under"].uv(),
        tdark,
    )

    # Open guardrail slats & gold top rails
    slat_uv = p["post"].uv(0.6, 0, 1.3, 0.34)
    for x_rail in (tx1 - 0.08, tx0 + 0.08):
        k.box(x_rail - 0.045, x_rail + 0.045, deck_y + 0.735, deck_y + 0.825, tz0 + 0.18, tz1 - 0.18, gold, "NSEWU")
        for gz in (-1.58, -1.26, -0.94, -0.62):
            k.box(x_rail - 0.03, x_rail + 0.03, deck_y + 0.06, deck_y + 0.735, gz - 0.055, gz + 0.055, slat_uv, "NSEW")
    # Play steering wheel plate on west guardrail
    wh_uv = p["wheel"].uv()
    k.box(tx0 - 0.065, tx0 - 0.015, deck_y + 0.42, deck_y + 0.86, -1.17, -0.73, p["rail_red"].uv(0, 0, 0.4, 0.24),
          "NSEWUD", uvs={"W": wh_uv, "E": wh_uv})

    # Rear half-guardrail (east side)
    k.box(2.27, 2.89, deck_y + 0.735, deck_y + 0.825, tz0 + 0.035, tz0 + 0.125, gold, "NSEWU")
    for gx in (2.42, 2.74):
        k.box(gx - 0.055, gx + 0.055, deck_y + 0.06, deck_y + 0.735, tz0 + 0.05, tz0 + 0.11, slat_uv, "NSEW")

    # Rear angled steel rung ladder (west side)
    red_uv = p["rail_red"].uv()
    for lx in (1.56, 2.10):
        beam(k, (lx, -0.10, -2.66), (lx, deck_y + 0.04, tz0 + 0.06), 0.08, 0.08, red_uv)
        k.box(lx - 0.04, lx + 0.04, deck_y + 0.04, deck_y + 0.84, tz0 + 0.02, tz0 + 0.10, red_uv, "NSEWU")
    for step_i in range(5):
        frac = (step_i + 1) / 6.0
        ry = 0.05 + frac * (deck_y - 0.05)
        rz = -2.62 + frac * (-1.96 - (-2.62))
        beam(k, (1.56, ry, rz), (2.10, ry, rz), 0.06, 0.06, galv)

    # Front slide safety bar & stainless chute with red side rails
    k.box(tx0 + 0.09, tx1 - 0.09, deck_y + 0.92, deck_y + 1.00, tz1 - 0.12, tz1 - 0.04, red_uv, "NSEWUD")
    # Sloped chute quad box & runout quad box (wound +Y upward!) so stainless slide bed gleams in sun
    chute_top = p["slide"].uv(0, 0.60, 0.66, 2.84)
    chute_run = p["slide"].uv(0, 0.0, 0.66, 0.64)
    a0, a1 = (2.20, deck_y - 0.02, -0.36), (2.52, 0.30, 2.22)
    b1 = (2.56, 0.28, 2.84)
    hw = 0.33
    k.quad([(a1[0] - hw, a1[1] + 0.035, a1[2]), (a1[0] + hw, a1[1] + 0.035, a1[2]),
            (a0[0] + hw, a0[1] + 0.035, a0[2]), (a0[0] - hw, a0[1] + 0.035, a0[2])], chute_top)
    k.quad([(a0[0] - hw, a0[1] - 0.035, a0[2]), (a0[0] + hw, a0[1] - 0.035, a0[2]),
            (a1[0] + hw, a1[1] - 0.035, a1[2]), (a1[0] - hw, a1[1] - 0.035, a1[2])], galv)
    k.quad([(b1[0] - hw, b1[1] + 0.035, b1[2]), (b1[0] + hw, b1[1] + 0.035, b1[2]),
            (a1[0] + hw, a1[1] + 0.035, a1[2]), (a1[0] - hw, a1[1] + 0.035, a1[2])], chute_run)
    k.quad([(a1[0] - hw, a1[1] - 0.035, a1[2]), (a1[0] + hw, a1[1] - 0.035, a1[2]),
            (b1[0] + hw, b1[1] - 0.035, b1[2]), (b1[0] - hw, b1[1] - 0.035, b1[2])], galv)
    k.south(b1[0] - hw, b1[0] + hw, b1[1] - 0.035, b1[1] + 0.035, b1[2], galv)

    for side in (-1, 1):
        ox = side * 0.35
        beam(k, (2.20 + ox, deck_y + 0.14, -0.36), (2.52 + ox, 0.44, 2.22), 0.07, 0.22, red_uv, caps=True)
        beam(k, (2.52 + ox, 0.42, 2.20), (2.56 + ox, 0.40, 2.84), 0.07, 0.18, red_uv, caps=True)
    for sx_leg in (2.26, 2.86):
        k.box(sx_leg - 0.045, sx_leg + 0.045, -0.16, 0.28, 2.615, 2.705, pg, "NSEW")

    # 4. South-east coil-spring park rider & low timber balance beam
    rx, rz = 4.15, -0.85
    k.box(rx - 0.19, rx + 0.19, -0.17, 0.07, rz - 0.19, rz + 0.19, conc, "NSEWU")
    k.box(rx - 0.09, rx + 0.09, 0.07, 0.41, rz - 0.09, rz + 0.09, p["spring"].uv(), "NSEW")
    rbody = p["rider"].uv()
    k.box(rx - 0.15, rx + 0.15, 0.41, 0.67, rz - 0.39, rz + 0.39, gold, "NSEWUD",
          uvs={"E": op.flip(rbody), "W": rbody, "U": rub})
    rhead = p["rider_head"].uv()
    k.box(rx - 0.12, rx + 0.12, 0.59, 0.85, rz + 0.16, rz + 0.40, red_uv, "NSEWUD",
          uvs={"E": rhead, "W": op.flip(rhead)})
    beam(k, (rx - 0.22, 0.74, rz + 0.28), (rx + 0.22, 0.74, rz + 0.28), 0.05, 0.05, galv, caps=True)

    # Low asymmetrical timber balance beam
    beam(k, (4.38, 0.30, 0.55), (4.22, 0.30, 2.55), 0.16, 0.14, post_uv, caps=True, end_uv=tdark)
    for bz_p, bx_p in ((0.75, 4.36), (2.35, 4.24)):
        k.box(bx_p - 0.11, bx_p + 0.11, -0.12, 0.24, bz_p - 0.11, bz_p + 0.11, tdark, "NSEWU")

    k.bake(strength=0.48, reach=2.6)
    return k


def build_far(s, p):
    """Low-triangle distance LOD (~84 triangles, 1 surface) preserving pit, swing frame, fort canopy and slide."""
    k = Skin(s)
    conc = p["concrete"].uv()
    pg = p["pipe_green"].uv()
    gold = p["gold"].uv()
    tdark = p["timber_dark"].uv()
    post_uv = p["post"].uv()
    red_uv = p["rail_red"].uv()

    # Pit slab (10 tris)
    k.box(-5.35, 5.25, -0.20, 0.06, -3.15, 3.35, conc, "NSEWU", uvs={"U": p["mulch"].uv()})

    # Swing set A-frames + header + plaque (50 tris)
    sz, top_y = -0.25, 2.86
    for cx in (-4.45, -0.45):
        beam(k, (cx, 0.04, sz + 1.38), (cx, top_y, sz), 0.13, 0.13, pg)
        beam(k, (cx, 0.04, sz - 1.38), (cx, top_y, sz), 0.13, 0.13, pg)
    beam(k, (-4.60, top_y, sz), (-0.30, top_y, sz), 0.15, 0.15, p["header"].uv())
    plq = p["plaque"].uv()
    k.south(-3.77, -1.33, top_y + 0.08, top_y + 0.60, sz + 0.04, plq)
    k.north(-3.77, -1.33, top_y + 0.08, top_y + 0.60, sz - 0.04, op.flip(plq))

    # Open 4-post fort tower + guardrail band + tilted roof + stainless slide ramp (94 tris total)
    tx0, tx1, tz0, tz1 = 1.35, 3.05, -1.95, -0.35
    for px, top_p in ((tx0 + 0.10, 3.24), (tx1 - 0.10, 2.84)):
        for pz in (tz0 + 0.10, tz1 - 0.10):
            k.box(px - 0.09, px + 0.09, 0.04, top_p, pz - 0.09, pz + 0.09, post_uv, "SE" if px > 2 else "SW")
    k.box(tx0 + 0.04, tx1 - 0.04, 1.40, 2.24, tz0 + 0.04, tz1 - 0.04, post_uv, "NSEW")
    sloped_slab(
        k,
        [(tx0 - 0.20, tz0 - 0.22), (tx1 + 0.24, tz0 - 0.22), (tx1 + 0.24, tz1 + 0.22), (tx0 - 0.20, tz1 + 0.22)],
        [3.24, 2.80, 2.80, 3.24],
        [3.36, 2.92, 2.92, 3.36],
        p["roof"].uv(),
        p["under"].uv(),
        tdark,
        far=True,
    )
    a0, b1, hw = (2.20, 1.46, -0.36), (2.56, 0.28, 2.84), 0.36
    k.quad([(b1[0] - hw, b1[1] + 0.08, b1[2]), (b1[0] + hw, b1[1] + 0.08, b1[2]),
            (a0[0] + hw, a0[1] + 0.08, a0[2]), (a0[0] - hw, a0[1] + 0.08, a0[2])], p["slide"].uv())
    k.quad([(a0[0] + hw, a0[1] - 0.08, a0[2]), (a0[0] + hw, a0[1] + 0.08, a0[2]),
            (b1[0] + hw, b1[1] + 0.08, b1[2]), (b1[0] + hw, b1[1] - 0.08, b1[2])], red_uv)
    k.quad([(b1[0] - hw, b1[1] - 0.08, b1[2]), (b1[0] - hw, b1[1] + 0.08, b1[2]),
            (a0[0] - hw, a0[1] + 0.08, a0[2]), (a0[0] - hw, a0[1] - 0.08, a0[2])], red_uv)

    k.bake(strength=0.25, inset=0.8)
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
        "The painted neighborhood park playground: woodchip pit with worn swing hollows, steel tripod swings "
        "with blank sponsor plaque, timber climbing fort, stainless slide, spring rider and balance beam. "
        "One role, `painted`, in its own colors. Same solid shape as oxgate_playground.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted playground, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
