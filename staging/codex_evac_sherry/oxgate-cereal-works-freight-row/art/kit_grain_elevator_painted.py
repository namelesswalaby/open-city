"""The painted Beepis Cereal Works headhouse & grain elevator (`kit_grain_elevator_painted`): today's
`kit_grain_elevator` (26.8 x 15.9 x 23.7 m) painted to stand beside the eleven `oxgate_silo_painted` silos.

Matches `oxgate_silo_painted`'s weathered ash-buff slip-form concrete (`#b5afa3`), 3.0 m pour lines, short streak runs,
dark concrete caps (`#8e897e`) and slate-gray headhouse corrugated tin (`#8d9698`), paired with Beepis oxide-maroon and
charcoal steel trim (distinct from the highway elevator's warm patched buff concrete, red brick and yellow portals).
Preserves the exact `solid-colonly` collider, open drive-through truck dump shed along X (4.4 m clearance), and walk-in
south scale-house office (`inside`).

Run with:  python3 art/build.py kit_grain_elevator_painted
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

# Palette matched directly to oxgate_silo_painted concrete/tin + Beepis works maroon/slate industrial trim
CONC = "#b5afa3"
CONC_RIM = "#a8a296"
CONC_TOP = "#8e897e"
TIN = "#8d9698"
LEG_STEEL = "#7f878a"
BIN_STEEL = "#737d82"
STEEL_DARK = "#363d42"
MAROON = "#642f25"
CREAM = "#ece6d8"
APRON = "#8b877d"

WX_C, WZ_C = -2.2, -1.2
SILO_XS = (-7.2, -11.1)
SILO_R, SILO_H = 2.05, 16.4
BIN_XS = (4.4, 10.2)
BIN_R, BIN_EAVE, BIN_PEAK = 2.75, 10.6, 13.0

DS_X0, DS_X1 = -5.6, 2.2
DS_Z0, DS_Z1 = 2.0, 6.2
DS_CX, DS_CZ = (DS_X0 + DS_X1) / 2.0, (DS_Z0 + DS_Z1) / 2.0
DS_H = 4.60
T = 0.24

OF_X0, OF_X1 = -5.4, -1.2
OF_Z0, OF_Z1 = 6.2, 9.4
OF_CX, OF_CZ = (OF_X0 + OF_X1) / 2.0, (OF_Z0 + OF_Z1) / 2.0
OF_H = 3.15
DOOR_HOLE = [(-4.35, 1.10, 0.0, 2.15)]


def silo_concrete(r, pour_step=3.0, foot_dirt=True):
    """Exact concrete recipe and weather family as `oxgate_silo_painted`."""
    r.fill(CONC)
    r.mottle(2.2, 3.5, 0.08)
    r.mottle(0.6, 0.9, 0.08)
    y = pour_step
    while y < r.mh - 0.3:
        r.shade(r.box(0, y - 0.05, r.mw, y + 0.04), "#5c564a", 0.45)
        r.light(r.box(0, y + 0.04, r.mw, y + 0.12), alpha=0.25)
        y += pour_step
    n_streaks = max(8, int(r.mw * r.mh / 7.5))
    n_lifts = max(2, int(r.mh // pour_step))
    for _ in range(n_streaks):
        sx = float(r.rng.uniform(0.05, max(0.1, r.mw - 0.15)))
        sy = pour_step * int(r.rng.integers(1, n_lifts + 1))
        if sy < r.mh:
            r.drip(sx, sy - 0.05, float(r.rng.uniform(0.4, 1.5)),
                   float(r.rng.uniform(0.08, 0.18)), "#6e6656", 0.30)
    if foot_dirt:
        r.shade(1 - op.ramp(r.Y, 0.0, 1.6), "#4a3e2a", 0.60)
    if r.mh > 8.0:
        r.light(op.ramp(r.Y, r.mh - 5.0, r.mh), "#fff0d0", 0.14)


def headhouse_tin(r, pitch=0.25, rust_n=14):
    """Slate-gray corrugated headhouse tin matching `oxgate_silo_painted`."""
    r.fill(TIN)
    r.mottle(1.0, 1.0, 0.14)
    k = 0
    while pitch * k < r.mw:
        ux = pitch * k
        r.shade(r.box(ux, 0, ux + pitch * 0.22, r.mh), "#3c4448", 0.40)
        r.light(r.box(ux + pitch * 0.25, 0, ux + pitch * 0.45, r.mh), alpha=0.25)
        k += 1
    for _ in range(rust_n):
        r.drip(float(r.rng.uniform(0.08, r.mw - 0.08)),
               float(r.rng.uniform(r.mh * 0.35, r.mh)),
               float(r.rng.uniform(0.4, 1.5)), 0.12, "#7a4a24", 0.45)


def paint_workhouse(r, is_front_or_back):
    """6.4 x 18.2 m slip-form concrete workhouse shaft with pilaster shadows, Beepis maroon band & windows."""
    silo_concrete(r)
    # Corner pilaster shadow flutes & dark concrete top collar
    for px0, px1 in ((0.0, 0.34), (r.mw - 0.34, r.mw)):
        r.shade(r.box(px0, 0, px1, r.mh), "#5c564a", 0.28)
    r.fill(CONC_RIM, r.box(0, r.mh - 0.36, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.44, r.mw, r.mh - 0.36), "#4a4438", 0.55)

    if is_front_or_back:
        # Beepis industrial maroon identity band + blank weathered cream rule (no words, matching today's model)
        r.fill(MAROON, r.box(0.30, 15.10, r.mw - 0.30, 16.50))
        r.fill(CREAM, r.box(0.50, 15.69, r.mw - 0.50, 15.91), 0.90)
        r.raised(0.30, 15.10, r.mw - 0.30, 16.50, 0.05)
        # Dust-floor steel-sash inspection windows at y = 7.4..9.0 and 11.8..13.4
        for wy in (7.4, 11.8):
            for wx in (1.35, r.mw - 2.35):
                ot.glazing(r, wx, wy, wx + 1.00, wy + 1.45, panes=2, frame=STEEL_DARK, lit=True)
    else:
        for wy in (8.2, 12.6):
            ot.glazing(r, r.mw / 2 - 0.55, wy, r.mw / 2 + 0.55, wy + 1.40, panes=2, frame=STEEL_DARK, lit=True)


def paint_bin_wall(r):
    """Bolted dark slate-galvanized industrial steel grain bin (17.3 m round x 10.0 m high)."""
    r.fill(BIN_STEEL)
    r.mottle(2.4, 1.8, 0.10, warm=False)
    # Bolted plate rings every 1.42 m + vertical stiffener ribs
    for k in range(7):
        ry = 0.95 + 1.42 * k
        r.shade(r.box(0, ry - 0.06, r.mw, ry + 0.03), "#2c3338", 0.58)
        r.light(r.box(0, ry + 0.03, r.mw, ry + 0.09), "#b6c0c4", 0.26)
    for k in range(12):
        ux = r.mw * (k + 0.5) / 12.0
        r.shade(r.box(ux - 0.05, 0, ux + 0.05, r.mh), "#32393e", 0.42)
    # Painted inspection ladder on south face (u ~ r.mw * 0.04..0.08)
    lu = r.mw * 0.50
    r.shade(r.box(lu - 0.18, 0.2, lu + 0.30, r.mh), "#23282c", 0.25)
    for lx in (lu - 0.22, lu + 0.20):
        r.fill(STEEL_DARK, r.box(lx, 0.1, lx + 0.06, r.mh))
    for k in range(1, int(r.mh / 0.45)):
        r.fill(STEEL_DARK, r.box(lu - 0.22, k * 0.45, lu + 0.24, k * 0.45 + 0.05))
    for _ in range(18):
        r.drip(float(r.rng.uniform(0.2, r.mw - 0.2)),
               float(r.rng.uniform(2.0, r.mh)),
               float(r.rng.uniform(0.8, 2.8)), 0.16, "#7a4a24", 0.48)
    r.shade(1 - op.ramp(r.Y, 0.0, 1.5), "#3b3328", 0.52)


def paint(s, st):
    p = {}
    silo_circ = 2.0 * math.pi * SILO_R   # 12.88 m
    p["silo"] = r = ot.strip(s, "concrete silo shaft", silo_circ, SILO_H, px=68)
    silo_concrete(r)
    # Painted ladder on one face, matching oxgate_silo_painted
    lu = silo_circ * 3.5 / 12.0
    r.shade(r.box(lu - 0.18, 0.3, lu + 0.32, SILO_H), "#3a342c", 0.22)
    for lx in (lu - 0.24, lu + 0.20):
        r.fill("#4a4440", r.box(lx, 0.2, lx + 0.07, SILO_H))
    for k in range(1, int(SILO_H / 0.42)):
        r.fill("#4a4440", r.box(lu - 0.24, k * 0.42, lu + 0.26, k * 0.42 + 0.06))

    p["work_fb"] = r = ot.block(s, "workhouse front back", 6.4, 18.2, px=24)
    paint_workhouse(r, is_front_or_back=True)
    p["work_ew"] = r = ot.block(s, "workhouse side", 6.4, 18.2, px=24)
    paint_workhouse(r, is_front_or_back=False)

    p["cupola"] = r = ot.block(s, "headhouse cupola", 4.8, 3.8, px=28)
    silo_concrete(r, foot_dirt=False)
    for wx in (0.85, 2.95):
        ot.glazing(r, wx, 1.85, wx + 0.95, 2.75, panes=2, frame=STEEL_DARK, lit=True)
    r.fill(CONC_RIM, r.box(0, 3.52, 4.8, 3.8))

    p["gallery"] = r = ot.block(s, "silo conveyor gallery", 8.2, 1.60, px=28)
    silo_concrete(r, foot_dirt=False)
    for wx in (1.2, 3.6, 6.0):
        ot.glazing(r, wx, 0.52, wx + 1.05, 1.18, panes=2, frame=STEEL_DARK, lit=True)

    p["bin"] = r = ot.block(s, "east steel grain bin", 2.0 * math.pi * BIN_R, BIN_EAVE - 0.65, px=20)
    paint_bin_wall(r)

    p["cone"] = r = ot.block(s, "bin conical roof", 6.0, 6.0, px=18)
    r.fill("#869094")
    r.mottle(1.8, 1.8, 0.10, warm=False)
    for k in range(12):
        ang = k * math.tau / 12
        r.shade(r.line(3.0, 3.0, 3.0 + 3.2 * math.cos(ang), 3.0 + 3.2 * math.sin(ang), 0.08), "#3c4448", 0.50)
    r.fill(STEEL_DARK, r.oval(3.0, 3.0, 0.48, 0.48))

    # Dump shed south wall (7.80 x 4.60 m): slate corrugated tin + high clerestory window strip
    p["shed_wall"] = r = ot.block(s, "dump shed wall", DS_X1 - DS_X0, DS_H, px=26)
    headhouse_tin(r, pitch=0.26, rust_n=16)
    ot.glazing(r, 1.60, 3.00, 6.20, 3.90, panes=5, frame=STEEL_DARK, lit=True)
    r.shade(1 - op.ramp(r.Y, 0.0, 1.1), "#3b3328", 0.48)

    p["tin"] = r = ot.block(s, "headhouse tin", 3.6, 3.6, px=32)
    headhouse_tin(r, pitch=0.25, rust_n=14)

    p["leg"] = r = ot.block(s, "elevator leg", 0.72, 21.2, px=16, wide=24)
    r.fill(LEG_STEEL)
    r.mottle(0.3, 2.0, 0.16)
    for k in range(1, 15):
        r.shade(r.box(0, k * 1.5, 0.72, k * 1.5 + 0.12), "#2c3236", 0.60)

    # Walk-in south scale-house office exterior walls (weathered cream plaster/siding + Beepis maroon fascia/trim)
    p["off_front"] = r = ot.block(s, "scale office front", OF_X1 - OF_X0, OF_H, px=34)
    r.fill(CREAM)
    r.mottle(1.2, 0.9, 0.06)
    r.fill(CONC_RIM, r.box(0, 0, r.mw, 0.32))
    # Door frame around x = -4.35 -> u = -4.35 - (-5.4) = 1.05 (w = 1.10, h = 2.15)
    r.fill(MAROON, r.box(0.40, 0.0, 1.70, 2.26))
    r.fill("#283035", r.box(0.50, 0.0, 1.60, 2.15))
    # Front weigh-office window at x = -2.35 -> u = 3.05 (w = 1.45, y = 0.95..2.15)
    ot.glazing(r, 2.32, 0.95, 3.78, 2.15, panes=2, frame=MAROON, lit=True)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.8), "#4a3e2e", 0.42)

    p["off_east"] = r = ot.block(s, "scale office east", OF_Z1 - OF_Z0, OF_H, px=34)
    r.fill(CREAM)
    r.mottle(1.0, 0.9, 0.06)
    r.fill(CONC_RIM, r.box(0, 0, r.mw, 0.32))
    ot.glazing(r, 0.95, 0.95, 2.25, 2.15, panes=2, frame=MAROON, lit=True)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.8), "#4a3e2e", 0.42)

    p["off_west"] = r = ot.block(s, "scale office west", OF_Z1 - OF_Z0, OF_H, px=30)
    r.fill(CREAM)
    r.mottle(1.0, 0.9, 0.06)
    r.fill(CONC_RIM, r.box(0, 0, r.mw, 0.32))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.8), "#4a3e2e", 0.42)

    # Concrete apron with recessed dark-iron truck dump grate in the drive-through lane
    p["apron"] = r = ot.block(s, "elevator concrete apron", 26.8, 11.0, px=12)
    r.fill(APRON)
    r.mottle(3.5, 2.5, 0.12, warm=False)
    for jx in np.arange(4.5, 26.5, 4.5):
        r.shade(r.box(jx, 0, jx + 0.08, 11.0), "#56534c", 0.50)
    # Dump shed lane runs along X at z = 2.0..6.2 -> on flat_up (y=0 on r is south z=+6.4, y=11.0 is north z=-4.6):
    # Wait: in oc_trade.flat_up, pts = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], so u=0..mw is x0..x1,
    # v=0..mh is z1(+6.4) -> z0(-4.6)! Dump grate center (WX_C=-2.2, DS_CZ=+4.1) -> u = 13.4 - 2.2 = 11.2, v = 6.4 - 4.1 = 2.3!
    gu, gv = 11.2, 2.3
    r.fill("#181a1c", r.box(gu - 1.75, gv - 1.12, gu + 1.75, gv + 1.12))
    for gx in np.arange(gu - 1.55, gu + 1.60, 0.28):
        r.fill(STEEL_DARK, r.box(gx, gv - 1.08, gx + 0.09, gv + 1.08))
    # Tire tracks through the dump shed lane (v = 2.3 +/- 0.9)
    for tv in (gv - 0.85, gv + 0.85):
        r.shade(r.box(2.0, tv - 0.26, 22.0, tv + 0.26), "#3a3630", 0.36)

    # Scale-house interior pieces (`inside`)
    p["in_wall"] = r = ot.block(s, "scale office inside", 4.0, 3.10, px=28)
    r.fill("#e8e2d2")
    r.mottle(1.0, 0.8, 0.05)
    r.fill("#6c756e", r.box(0, 0, 4.0, 0.92))
    # Weigh-ticket clipboard & moisture chart (no words)
    r.fill("#3d2d1e", r.box(0.55, 1.35, 1.55, 2.25))
    r.fill("#f5efe2", r.box(0.62, 1.42, 1.48, 2.18))
    for k in range(4):
        r.fill(MAROON if k == 0 else "#4f585e", r.box(0.70, 1.55 + k * 0.14, 1.38, 1.60 + k * 0.14), 0.7)
    ot.glazing(r, 2.05, 1.02, 3.45, 2.12, panes=2, frame=STEEL_DARK, day=True)
    ot.foot(r, 0.26)
    ot.under(r, 0.42, 0.40)

    p["desk"] = r = ot.block(s, "weigh scale desk", 2.4, 0.92, px=28)
    r.fill("#6d4e33")
    r.mottle(0.6, 0.3, 0.10)
    r.raised(0.12, 0.12, 1.12, 0.80, 0.04, sunk=True)
    r.raised(1.26, 0.12, 2.28, 0.80, 0.04, sunk=True)
    r.fill("#c8c2b4", r.box(0, 0.84, 2.4, 0.92))

    p["rim"] = ot.flat(s, "silo concrete rim", CONC_RIM, 0.12)
    p["top"] = ot.flat(s, "silo roof slab", CONC_TOP, 0.16)
    p["maroon"] = ot.flat(s, "beepis maroon trim", MAROON, 0.10)
    p["steel_d"] = ot.flat(s, "dark structural steel", STEEL_DARK, 0.10)
    p["floor_in"] = ot.flat(s, "office floor tile", "#7d7970", 0.12)
    p["ceil_in"] = ot.flat(s, "office ceiling", "#e2ddd0", 0.06)
    return p


def add_spout(t, r, a, b, w=0.32):
    """4-sided angled grain distributor spout or beam from 3D point a to b."""
    pa, pb = np.array(a, float), np.array(b, float)
    d = pb - pa
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return
    u = d / L
    side = np.cross(u, np.array([0.0, 1.0, 0.0]))
    if np.linalg.norm(side) < 1e-4:
        side = np.array([1.0, 0.0, 0.0])
    side = side / np.linalg.norm(side) * (w / 2.0)
    up = np.cross(side, u)
    up = up / np.linalg.norm(up) * (w / 2.0)
    ca = [pa - side - up, pa + side - up, pa + side + up, pa - side + up]
    cb = [pb - side - up, pb + side - up, pb + side + up, pb - side + up]
    mid = 0.5 * (pa + pb)
    for i in range(4):
        j = (i + 1) % 4
        pts = [tuple(ca[i]), tuple(ca[j]), tuple(cb[j]), tuple(cb[i])]
        n = np.cross(np.array(pts[1]) - np.array(pts[0]), np.array(pts[3]) - np.array(pts[0]))
        fc = 0.25 * (ca[i] + ca[j] + cb[j] + cb[i])
        if np.dot(n, fc - mid) < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, r, pts, [(0, 0), (w, 0), (w, min(r.mh, L)), (0, min(r.mh, L))])


def outside(t, p, far):
    # 1. Concrete foundation apron pad
    t.flat_up(-13.4, 13.4, -4.6, 6.4, 0.04, p["apron"], whole=True)
    if not far:
        t.box((0.0, -0.23, 0.9), (26.8, 0.54, 11.0), p["rim"], sides="SNEW")
        t.box((OF_CX, -0.23, OF_CZ), (OF_X1 - OF_X0 + 0.6, 0.54, OF_Z1 - OF_Z0 + 0.6), p["rim"], sides="SNEWU")

    # 2. Central slip-form concrete workhouse (6.4 x 18.2 x 6.4) & stepped headhouse cupola (to 23.1 m)
    t.box((WX_C, 9.1, WZ_C), (6.4, 18.2, 6.4), p["work_fb"], sides="SNEWU",
          per={"E": p["work_ew"], "W": p["work_ew"], "U": p["top"]})
    t.box((WX_C, 20.1, WZ_C), (4.4, 3.8, 4.8), p["cupola"], sides="SNEWU" if far else "SNEW",
          per={"U": p["tin"]})
    if not far:
        # Gable slate-tin cupola roof (ridge along Z, 4.7 wide x 5.1 long, y = 22.0 .. 23.1)
        x0, x1, z0, z1, ye, yr = WX_C - 2.35, WX_C + 2.35, WZ_C - 2.55, WZ_C + 2.55, 22.0, 23.1
        sh.shape(t, p["tin"], [(x1, ye, z1), (x1, ye, z0), (WX_C, yr, z0), (WX_C, yr, z1)],
                 [(0, 0), (3.6, 0), (3.6, 2.6), (0, 2.6)])
        sh.shape(t, p["tin"], [(x0, ye, z0), (x0, ye, z1), (WX_C, yr, z1), (WX_C, yr, z0)],
                 [(0, 0), (3.6, 0), (3.6, 2.6), (0, 2.6)])
        sh.shape(t, p["tin"], [(x0, ye, z1), (x1, ye, z1), (WX_C, yr, z1)], [(0, 0), (3.6, 0), (1.8, 1.1)])
        sh.shape(t, p["tin"], [(x1, ye, z0), (x0, ye, z0), (WX_C, yr, z0)], [(0, 0), (3.6, 0), (1.8, 1.1)])

        # Rear (-Z) galvanized elevator leg tower, dust cyclone, drop pipe & dust bin (all solid in today's model)
        t.box((WX_C + 2.4, 10.6, WZ_C - 3.55), (0.72, 21.2, 0.72), p["leg"], sides="SNEWU", per={"U": p["tin"]})
        sh.round_wall(t, p["tin"], WX_C - 1.4, WZ_C - 3.9, 0.85, 7.6, 11.2, 6)
        sh.cap(t, p["tin"], WX_C - 1.4, WZ_C - 3.9, 0.85, 11.2, 6, peak=0.35)
        t.box((WX_C - 1.4, 4.6, WZ_C - 3.9), (0.32, 5.2, 0.32), p["steel_d"], sides="SNEW")
        t.box((WX_C - 1.4, 1.0, WZ_C - 3.9), (1.35, 2.0, 1.35), p["steel_d"], sides="SNEWU")

    # 3. Twin west concrete storage silos (-7.2 and -11.1) + top concrete conveyor gallery
    n_silo = 5 if far else 12
    for sx in SILO_XS:
        sh.round_wall(t, p["silo"], sx, WZ_C, SILO_R, 0.0, SILO_H, n_silo)
        if far:
            pts = [(sx + SILO_R * math.sin(math.tau * i / 5), SILO_H,
                    WZ_C + SILO_R * math.cos(math.tau * i / 5)) for i in range(5)]
            uv = [(0.5 + 0.4 * math.sin(math.tau * i / 5), 0.35 - 0.3 * math.cos(math.tau * i / 5)) for i in range(5)]
            sh.shape(t, p["top"], [pts[0], pts[1], pts[2], pts[3]], [uv[0], uv[1], uv[2], uv[3]], 1.0)
            sh.shape(t, p["top"], [pts[0], pts[3], pts[4]], [uv[0], uv[3], uv[4]], 1.0)
        else:
            sh.round_wall(t, p["rim"], sx, WZ_C, SILO_R + 0.12, SILO_H, SILO_H + 0.50, n_silo)
            sh.cap(t, p["top"], sx, WZ_C, SILO_R + 0.12, SILO_H + 0.50, n_silo)
    t.box((-7.8, SILO_H + 1.25, WZ_C), (8.2, 1.60, 1.85), p["gallery"], sides="SNWU",
          per={"W": p["rim"], "U": p["top"]})

    # 4. Two east steel grain bins (+4.4 and +10.2) + overhead catwalk & angled distributor spouts
    n_bin = 5 if far else 12
    for bx in BIN_XS:
        if not far:
            sh.round_wall(t, p["rim"], bx, WZ_C, BIN_R + 0.12, 0.0, 0.65, n_bin)
        sh.round_wall(t, p["bin"], bx, WZ_C, BIN_R, 0.0 if far else 0.65, BIN_EAVE, n_bin)
        sh.cap(t, p["cone"], bx, WZ_C, BIN_R + (0.0 if far else 0.12), BIN_EAVE, n_bin, peak=BIN_PEAK - BIN_EAVE + 0.35)
    if not far:
        cat_y = BIN_PEAK + 1.15
        t.box((5.7, cat_y + 0.15, WZ_C), (9.6, 0.32, 0.84), p["steel_d"], sides="SNEWUD")
        for bx in BIN_XS:
            t.box((bx, (BIN_PEAK + 0.30 + cat_y) / 2.0, WZ_C), (0.64, cat_y - (BIN_PEAK + 0.30), 0.76),
                  p["steel_d"], sides="SNEW")
            add_spout(t, p["leg"], (WX_C + 2.1, 21.0, WZ_C), (bx, BIN_PEAK + 0.30, WZ_C), 0.32)
        add_spout(t, p["leg"], (WX_C - 2.1, 21.2, WZ_C), (-7.2, SILO_H + 1.9, WZ_C), 0.32)

    # 5. Front (+Z) open drive-through truck dump shed (open along X at x = -5.6 and +2.2)
    t.face("south", DS_X0, DS_X1, 0.0, DS_H, DS_Z1, p["shed_wall"], whole=True)
    if not far:
        t.face("north", DS_X0, DS_X1, 0.0, DS_H, DS_Z1 - T, p["shed_wall"], whole=True)
        for end_x in (DS_X0 + T / 2, DS_X1 - T / 2):
            t.box((end_x, DS_H - 0.22, DS_CZ), (T + 0.06, 0.44, DS_Z1 - DS_Z0), p["maroon"], sides="SNEWUD")
            for pz in (DS_Z0 + 0.16, DS_Z1 - 0.16):
                t.box((end_x, DS_H / 2.0, pz), (0.30, DS_H, 0.30), p["steel_d"], sides="SNEW")
            # Sloped upper portal gable cheek
            sh.shape(t, p["tin"],
                     [(end_x + 0.12, DS_H, DS_Z1), (end_x + 0.12, DS_H, DS_Z0),
                      (end_x + 0.12, DS_H + 0.98, DS_Z0), (end_x + 0.12, DS_H + 0.02, DS_Z1)],
                     [(0, 0), (3.6, 0), (3.6, 1.0), (0, 0.1)])
            sh.shape(t, p["tin"],
                     [(end_x - 0.12, DS_H, DS_Z0), (end_x - 0.12, DS_H, DS_Z1),
                      (end_x - 0.12, DS_H + 0.02, DS_Z1), (end_x - 0.12, DS_H + 0.98, DS_Z0)],
                     [(0, 0), (3.6, 0), (3.6, 0.1), (0, 1.0)])
    # Sloped dump shed roof (top + soffit on near)
    rx0, rx1, rz0, rz1 = DS_X0 - 0.30, DS_X1 + 0.30, DS_Z0, DS_Z1 + 0.35
    sh.shape(t, p["tin"], [(rx0, DS_H + 0.12, rz1), (rx1, DS_H + 0.12, rz1),
                           (rx1, DS_H + 1.12, rz0), (rx0, DS_H + 1.12, rz0)],
             [(0, 0), (3.6, 0), (3.6, 3.6), (0, 3.6)])
    if not far:
        sh.shape(t, p["tin"], [(rx1, DS_H - 0.04, rz1), (rx0, DS_H - 0.04, rz1),
                               (rx0, DS_H + 0.96, rz0), (rx1, DS_H + 0.96, rz0)],
                 [(0, 0), (3.6, 0), (3.6, 3.6), (0, 3.6)], 0.72)

    # 6. Attached walk-in South scale-house office (x = -5.4..-1.2, z = 6.2..9.4, open front door at x = -4.35)
    t.wall("south", OF_Z1, OF_X0, OF_X1, 0.0, OF_H, p["off_front"], [] if far else DOOR_HOLE)
    t.face("west", OF_Z0, OF_Z1, 0.0, OF_H, OF_X0, p["off_west"], whole=True)
    t.face("east", OF_Z0, OF_Z1, 0.0, OF_H, OF_X1, p["off_east"], whole=True)
    t.box((OF_CX, OF_H + 0.14, OF_CZ + 0.15), (OF_X1 - OF_X0 + 0.65, 0.26, OF_Z1 - OF_Z0 + 0.75),
          p["maroon"], sides="SEWU" if far else "SNEWUD", per={"U": p["top"]})
    if not far:
        dm, dw, _, dh = DOOR_HOLE[0]
        t.face("east", OF_Z1 - T, OF_Z1, 0.0, dh, dm - dw / 2, p["maroon"], whole=True)
        t.face("west", OF_Z1 - T, OF_Z1, 0.0, dh, dm + dw / 2, p["maroon"], whole=True)
        t.flat_up(dm - dw / 2, dm + dw / 2, OF_Z1 - T, OF_Z1, dh, p["maroon"], down=True, whole=True)


def inside(t, p):
    a, b, c, d = OF_X0 + T, OF_X1 - T, OF_Z0 + 0.04, OF_Z1 - T
    fl, cl = 0.05, OF_H - 0.02
    t.flat_up(a, b, c, d, fl, p["floor_in"], whole=True)
    t.flat_up(a, b, c, d, cl, p["ceil_in"], down=True, whole=True)
    dm, dw, _, dh = DOOR_HOLE[0]
    t.flat_up(dm - dw / 2, dm + dw / 2, d, OF_Z1, fl, p["floor_in"], whole=True)
    t.wall("north", d, a, b, fl, cl, p["in_wall"], [(dm, dw, fl, dh)])
    t.face("south", a, b, fl, cl, c, p["in_wall"], whole=True)
    t.face("east", c, d, fl, cl, a, p["in_wall"], whole=True)
    t.face("west", c, d, fl, cl, b, p["in_wall"], whole=True)
    # Weigh-scale desk along north-east corner inside office (clear of front doorway at x = -4.35)
    t.box((-2.55, fl + 0.46, c + 0.42), (2.10, 0.92, 0.68), p["desk"], sides="SEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(
    __file__,
    "kit_grain_elevator",
    {"": {"seed": 7503}},
    paint,
    model,
    "Painted Beepis Cereal Works headhouse and grain elevator (`kit_grain_elevator_painted`): slip-form concrete "
    "workhouse, cupola and twin west concrete silos in the exact concrete and weather of `oxgate_silo_painted`, two "
    "bolted slate-steel east grain bins with catwalk and spouts, open drive-through truck dump shed, and walk-in south "
    "scale-house office (`inside`).",
)
