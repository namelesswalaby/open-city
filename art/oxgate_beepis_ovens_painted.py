"""The painted Oxgate Beepis Cereal Works cooking, flaking and toasting ovens hall: today's `oxgate_beepis_ovens`
(211.0 x 41.3 x 20.7 m trapezoidal footprint) drawn the painted way on `oc_trade` and `oc_shape`.

Long red-brick industrial hall clipped along the Market Road diagonal on the East, with two-tier steel-sash factory
windows that glow warm at night, eight rail-side (+Z) roll-up loading dock doors with concrete apron and cantilevered
steel canopies, longitudinal clerestory roof monitor, fourteen tall galvanized-steel roaster exhaust stacks and fourteen
south-deck toaster blower housings and cyclone vents, and blank cream fascia panels on both long faces.

Run with:  python3 art/build.py oxgate_beepis_ovens_painted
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

BRICK, BRICK_DARK, MORTAR = "#864438", "#663128", "#956255"
CONCRETE, LIMESTONE, ROOF = "#9b978e", "#c8c2b4", "#3f4348"
STEEL, STEEL_LIGHT, STEEL_DARK = "#4c5258", "#7b838b", "#2d3136"
DOOR, BUMPER, PANEL = "#424a52", "#202224", "#ece6d8"

X_W = -105.4
X_NE = 105.4
X_SE = 72.6
Z_N = -20.35
Z_S = 18.10
H_WALL = 10.60
H_PARA = 11.52


def brick_base(r):
    r.blocks(BRICK, 0.48, 0.18, 0.024, MORTAR, vary=0.045,
             tints=("#7c3d32", "#914b3e", "#77392f", "#8c473b"), chance=0.34, lip=0.04)
    r.mottle(2.2, 1.5, 0.075)


def paint_wall_strip(r, with_rail_door):
    """20.0 m wide x 11.52 m tall repeating factory wall module (2 x 10.0 m structural bays).
    Pilasters sit at u = 0/20 and u = 10.0; window bays center at u = 5.0 and u = 15.0.
    When `with_rail_door` is True, bay 1 (u = 5.0) carries a rail-dock roll-up door + rubber bumpers."""
    brick_base(r)
    # Concrete plinth (y = 0.0 .. 0.90 m), dark brick parapet (10.60 .. 11.38 m) & limestone coping (11.38 .. 11.52 m)
    r.fill(CONCRETE, r.box(0, 0, 20.0, 0.92))
    r.mottle(1.4, 0.4, 0.06, warm=False)
    for jx in (5.0, 10.0, 15.0):
        r.shade(r.box(jx - 0.025, 0, jx + 0.025, 0.92), "#59564f", 0.55)
    r.fill(BRICK_DARK, r.box(0, H_WALL, 20.0, 11.38))
    r.fill(LIMESTONE, r.box(0, 11.38, 20.0, H_PARA))
    r.shade(r.box(0, H_WALL - 0.22, 20.0, H_WALL), "#2b1612", 0.45)

    # Brick pilasters at u = 0..0.44, 9.56..10.44, 19.56..20.0
    for px0, px1 in ((0.0, 0.44), (9.56, 10.44), (19.56, 20.0)):
        r.fill(BRICK_DARK, r.box(px0, 0.92, px1, H_WALL), 0.72)
        if px0 > 0:
            r.shade(r.box(px0 - 0.12, 0.92, px0, H_WALL), "#2a1510", 0.42)
        if px1 < 20.0:
            r.light(r.box(px1, 0.92, px1 + 0.07, H_WALL), "#d6a48e", 0.18)

    # Two 10 m structural bays centered at u = 5.0 and u = 15.0
    for idx, wx in enumerate((5.0, 15.0)):
        # Upper tier steel-sash factory window (6.40 m wide, y = 6.70 .. 9.50) + limestone sill
        r.fill(LIMESTONE, r.box(wx - 3.32, 6.52, wx + 3.32, 6.70))
        r.shade(r.box(wx - 3.26, 6.34, wx + 3.26, 6.52), "#3a2b22", 0.42)
        ot.glazing(r, wx - 3.20, 6.70, wx + 3.20, 9.50, panes=4, frame=STEEL_DARK, lit=True)
        for ty in (7.63, 8.56):
            r.fill(STEEL_DARK, r.box(wx - 3.20, ty - 0.035, wx + 3.20, ty + 0.035))

        if with_rail_door and idx == 0:
            # Rail-dock roll-up steel door (3.80 m wide, y = 1.10 .. 4.80) + canopy soffit shadow + rubber bumpers
            r.shade(r.box(wx - 2.65, 4.55, wx + 2.65, 5.05), "#1a1412", 0.55)
            r.fill(STEEL_DARK, r.box(wx - 2.02, 1.08, wx + 2.02, 4.88))
            r.fill(DOOR, r.box(wx - 1.90, 1.10, wx + 1.90, 4.80))
            for ry in np.arange(1.45, 4.75, 0.46):
                r.shade(r.box(wx - 1.88, ry - 0.03, wx + 1.88, ry + 0.01), "#1c2126", 0.65)
                r.light(r.box(wx - 1.88, ry + 0.01, wx + 1.88, ry + 0.04), "#8c96a0", 0.25)
            # Small wired-glass vision lites in roll-up door
            for vx in (wx - 0.95, wx + 0.45):
                op.pane(r, vx, 2.52, vx + 0.50, 2.86, lights=False)
            # Black rubber dock bumpers flanking door
            for bx in (wx - 2.15, wx + 2.15):
                r.fill(BUMPER, r.box(bx - 0.14, 0.85, bx + 0.14, 1.38))
        elif not with_rail_door:
            # North cross-road side: lower tier steel-sash factory window (6.40 m wide, y = 2.50 .. 5.70)
            r.fill(LIMESTONE, r.box(wx - 3.32, 2.32, wx + 3.32, 2.50))
            r.shade(r.box(wx - 3.26, 2.14, wx + 3.26, 2.32), "#3a2b22", 0.42)
            ot.glazing(r, wx - 3.20, 2.50, wx + 3.20, 5.70, panes=4, frame=STEEL_DARK, lit=True)
            for ty in (3.56, 4.62):
                r.fill(STEEL_DARK, r.box(wx - 3.20, ty - 0.035, wx + 3.20, ty + 0.035))

    # Soft roasting-hall soot near top, rail/road grime along foot, occasional rust runs
    r.shade((1 - op.ramp(r.Y, 0.0, 2.1)) * (0.4 + 0.6 * r.noise(1.5, 0.8)), "#362920", 0.48)
    r.shade(op.ramp(r.Y, H_WALL - 1.2, H_PARA) * (0.45 + 0.55 * r.noise(1.6, 0.6)), op.SOOT, 0.36)
    for dx in (2.3, 8.7, 13.9, 17.6):
        r.drip(dx, H_PARA - 0.14, float(r.rng.uniform(1.2, 3.6)), 0.22, "#42342b", 0.32)
    r.mottle(0.18, 0.18, 0.022, warm=False)


def paint(s, st):
    p = {}
    p["north_strip"] = r = ot.strip(s, "north two tier wall", 20.0, H_PARA, px=44)
    paint_wall_strip(r, with_rail_door=False)
    p["south_strip"] = r = ot.strip(s, "south rail dock wall", 20.0, H_PARA, px=44)
    paint_wall_strip(r, with_rail_door=True)

    # Clerestory monitor side strip (20.0 m repeating x 2.40 m high)
    p["monitor"] = r = ot.strip(s, "oven clerestory monitor", 20.0, 2.40, px=44)
    r.fill(STEEL)
    for k in range(int(20.0 / 0.32)):
        r.shade(r.box(k * 0.32, 0, k * 0.32 + 0.11, 2.40), "#272b30", 0.34)
    ot.glazing(r, 0.45, 0.52, 19.55, 1.88, panes=6, frame=STEEL_DARK, lit=True)
    r.shade(r.box(0, 2.08, 20.0, 2.40), "#1c2024", 0.48)

    # Galvanized roaster stack sheet (4.80 m circumference x 6.60 m high): riveted rings, heat bluing/soot at top
    p["stack"] = r = ot.block(s, "roaster exhaust stack", 4.80, 6.60, px=22)
    r.fill(STEEL_LIGHT)
    r.mottle(0.9, 1.2, 0.10, warm=False)
    for sy in (1.6, 3.2, 4.8, 6.1):
        r.shade(r.box(0, sy - 0.05, 4.80, sy + 0.04), "#383e44", 0.60)
        r.light(r.box(0, sy + 0.04, 4.80, sy + 0.09), "#b6bec6", 0.30)
    r.shade(op.ramp(r.Y, 4.6, 6.6) * (0.5 + 0.5 * r.noise(0.8, 0.6)), op.SOOT, 0.58)
    r.fill(op.RUST, (1 - op.ramp(r.Y, 0.0, 1.8)) * op.ramp(r.noise(0.6, 0.4), 0.55, 0.80), 0.42)

    # Toaster blower housing (3.20 x 2.10 m)
    p["blower"] = r = ot.block(s, "toaster blower housing", 3.20, 2.10, px=26)
    r.fill(STEEL)
    r.mottle(0.7, 0.6, 0.10, warm=False)
    r.raised(0.18, 0.18, 1.52, 1.92, 0.05, sunk=True)
    r.fill("#1d2126", r.box(1.78, 0.38, 2.96, 1.72))
    for ly in np.arange(0.46, 1.68, 0.14):
        r.fill(STEEL_LIGHT, r.box(1.84, ly, 2.90, ly + 0.05), 0.65)
    r.fill(op.RUST, op.ramp(r.noise(0.5, 0.4), 0.58, 0.82), 0.40)

    # Blank cream industrial sign panel (24.0 x 1.80 m): framed board, zero words
    p["sign"] = r = ot.block(s, "blank sign panel", 24.0, 1.80, px=20)
    r.fill(PANEL)
    r.mottle(2.2, 0.5, 0.07)
    r.fill(STEEL_DARK, r.box(0, 0, 24.0, 0.10) + r.box(0, 1.70, 24.0, 1.80)
           + r.box(0, 0, 0.12, 1.80) + r.box(23.88, 0, 24.0, 1.80))
    r.raised(0.22, 0.18, 23.78, 1.62, 0.05, sunk=True)
    for bx in (0.5, 8.0, 16.0, 23.5):
        for by in (0.28, 1.52):
            r.fill(STEEL, r.oval(bx, by, 0.06, 0.06))
            r.drip(bx, by - 0.06, 0.26, 0.06, op.RUST, 0.35)

    p["roof"] = r = ot.block(s, "tar roof deck", 42.0, 20.0, px=6)
    r.fill(ROOF)
    r.mottle(4.0, 2.5, 0.14, warm=False)
    for sy in range(2, 20, 3):
        r.shade(r.box(0, sy, 42.0, sy + 0.14), "#23262a", 0.45)

    p["apron"] = r = ot.strip(s, "concrete dock apron", 20.0, 1.10, px=24)
    r.fill(CONCRETE)
    r.mottle(1.5, 0.4, 0.12, warm=False)
    r.fill("#c59c32", r.box(0, 0.96, 20.0, 1.10), 0.72)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.45), "#3b352d", 0.50)

    p["limestone"] = ot.flat(s, "limestone coping", LIMESTONE, 0.10)
    p["parapet"] = ot.flat(s, "dark brick parapet", BRICK_DARK, 0.12)
    p["steel_d"] = ot.flat(s, "dark steel", STEEL_DARK, 0.10)
    p["steel_m"] = ot.flat(s, "medium steel", STEEL, 0.10)
    p["steel_l"] = ot.flat(s, "galvanized cap", STEEL_LIGHT, 0.10)
    p["conc_f"] = ot.flat(s, "plain concrete", CONCRETE, 0.12)
    return p


def add_pent_cap(t, r, cx, cz, rad, y, peak=0.25):
    """5-vertex cap built from 1 non-degenerate quad + 1 triangle (4 triangles total instead of 10)."""
    pts = [(cx + rad * math.sin(math.tau * i / 5), y + (peak if i in (0, 2) else 0.0),
            cz + rad * math.cos(math.tau * i / 5)) for i in range(5)]
    # Seen from above (+Y): clockwise in (sin a, cos a) is counter-clockwise when looking down?
    # Check: p0=(0, z+r), p1=(+r sin72, z+r cos72), p2=(+r sin144, z+r cos144):
    # (p1-p0) x (p2-p0) has Y = dx1*dz2 - dz1*dx2 = (+0.95)*(-1.81) - (-0.69)*(+0.59) = -1.31 (-Y)!
    # Reversing order [pts[0], pts[4], pts[3], pts[2]] and [pts[0], pts[2], pts[1]] gives +Y upward normal!
    uv = [(0.5 + 0.45 * math.sin(math.tau * i / 5), 0.35 - 0.30 * math.cos(math.tau * i / 5)) for i in range(5)]
    sh.shape(t, r, [pts[0], pts[4], pts[3], pts[2]], [uv[0], uv[4], uv[3], uv[2]], 1.0)
    sh.shape(t, r, [pts[0], pts[2], pts[1]], [uv[0], uv[2], uv[1]], 1.0)


def add_tri_cap(t, r, cx, cz, rad, y):
    pts = [(cx + rad * math.sin(math.tau * i / 3), y, cz + rad * math.cos(math.tau * i / 3)) for i in range(3)]
    sh.shape(t, r, [pts[0], pts[2], pts[1]], [(0.5, 0.1), (0.1, 0.6), (0.9, 0.6)], 1.0)


def model(t, p, st, far):
    # 1. Trapezoidal brick hall walls (0.0 .. H_PARA) & roof slab
    t.face("north", X_W, X_NE, 0.0, H_PARA, Z_N, p["north_strip"])
    # South wall split at pilaster lines -90 and +60 so the 8 rail doors align at -85, -65, ..., +55
    t.face("south", X_W, -90.0, 0.0, H_PARA, Z_S, p["north_strip"])
    t.face("south", -90.0, 60.0, 0.0, H_PARA, Z_S, p["south_strip"], A0=-90.0)
    t.face("south", 60.0, X_SE, 0.0, H_PARA, Z_S, p["north_strip"])
    t.face("west", Z_N, Z_S, 0.0, H_PARA, X_W, p["north_strip"])
    # Slanted East wall along Market Road diagonal from (X_NE, Z_N) to (X_SE, Z_S)
    L_e = math.hypot(X_SE - X_NE, Z_S - Z_N)
    sh.shape(t, p["north_strip"],
             [(X_SE, 0.0, Z_S), (X_NE, 0.0, Z_N), (X_NE, H_PARA, Z_N), (X_SE, H_PARA, Z_S)],
             [(0.0, 0.0), (L_e, 0.0), (L_e, H_PARA), (0.0, H_PARA)])

    y_rf = H_PARA if far else 10.90
    sh.shape(t, p["roof"],
             [(X_W, y_rf, Z_S), (X_SE, y_rf, Z_S), (X_NE, y_rf, Z_N), (X_W, y_rf, Z_N)],
             [(0, 0), (42, 0), (42, 20), (0, 20)], 1.0)
    if not far:
        # Coping strips crowning the 4 parapet edges
        t.flat_up(X_W, X_NE, Z_N, Z_N + 0.56, H_PARA, p["limestone"], whole=True)
        t.flat_up(X_W, X_SE, Z_S - 0.56, Z_S, H_PARA, p["limestone"], whole=True)
        t.flat_up(X_W, X_W + 0.56, Z_N + 0.56, Z_S - 0.56, H_PARA, p["limestone"], whole=True)
        dx_e, dz_e = (X_SE - X_NE) / L_e, (Z_S - Z_N) / L_e
        nx_i, nz_i = -dz_e * 0.56, -dx_e * 0.56  # inward from East edge
        sh.shape(t, p["limestone"],
                 [(X_SE + nx_i, H_PARA, Z_S + nz_i), (X_SE, H_PARA, Z_S),
                  (X_NE, H_PARA, Z_N), (X_NE + nx_i, H_PARA, Z_N + nz_i)],
                 [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 1.0)

    # 2. Central longitudinal clerestory roof monitor (x = -96..+72, y = 10.90..13.30, z = -7.5..+5.5)
    t.box((-12.0, 12.10, -1.0), (168.0, 2.40, 13.0), p["monitor"],
          sides="SNEWU" if far else "SNEW",
          per={"E": p["steel_m"], "W": p["steel_m"], "U": p["roof"]})
    if not far:
        t.box((-12.0, 13.45, -1.0), (169.0, 0.30, 13.8), p["roof"], sides="SNEWUD",
              per={"S": p["steel_d"], "N": p["steel_d"], "E": p["steel_d"], "W": p["steel_d"], "D": p["steel_d"]})

    # 3. Rail-side (+Z) loading dock apron, 8 projecting steel canopies & blank sign panels
    t.box((-20.0, 0.55, Z_S + 1.10), (162.0, 1.10, 2.20), p["apron"],
          sides="SEWU", per={"U": p["conc_f"], "E": p["conc_f"], "W": p["conc_f"]})
    if not far:
        for dx in (-85, -65, -45, -25, -5, 15, 35, 55):
            t.box((dx, 5.05, Z_S + 1.15), (5.20, 0.22, 2.30), p["steel_d"], sides="SEWU")
        t.box((-18.0, 10.10, Z_S + 0.40), (24.0, 1.80, 0.14), p["sign"], sides="SEWUD",
              per={"E": p["steel_d"], "W": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})
        t.box((-18.0, 10.10, Z_N - 0.40), (24.0, 1.80, 0.14), p["sign"], sides="NEWUD",
              per={"E": p["steel_d"], "W": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})

    # 4. Fourteen tall steel roaster stacks (to 20.2 m) + fourteen south-deck toaster blowers & cyclone vents
    for i in range(14):
        sx = -92.0 + i * 12.2
        if far:
            # 3-sided closed vertical stack prism for crisp 360-degree skyline silhouette within far budget
            sh.round_wall(t, p["stack"], sx, -1.0, 0.84, 13.30, 20.15, 3, turn=0.35 * (i % 3))
        else:
            sh.round_wall(t, p["stack"], sx, -1.0, 0.78, 13.50, 20.05, 5, turn=0.25 * (i % 5))
            add_pent_cap(t, p["steel_l"], sx, -1.0, 0.94, 20.05, peak=0.18)
            t.box((sx + 3.2, 11.90, 11.20), (3.20, 2.10, 2.60), p["blower"], sides="SNEWU",
                  per={"U": p["steel_d"]})
            sh.round_wall(t, p["stack"], sx + 3.2, 11.20, 0.48, 12.95, 16.15, 3, turn=0.5)
            add_tri_cap(t, p["steel_l"], sx + 3.2, 11.20, 0.62, 16.15)


ot.build(
    __file__,
    "oxgate_beepis_ovens",
    {"": {"seed": 7209}},
    paint,
    model,
    "Painted Oxgate Beepis Cereal Works cooking, flaking and toasting ovens hall: trapezoidal 211 m red-brick hall "
    "with two-tier steel-sash factory windows, eight rail-side loading dock doors with apron and canopies, central "
    "clerestory monitor, fourteen tall steel roaster stacks and fourteen south-deck toaster exhaust blowers, and "
    "blank sign panels.",
)
