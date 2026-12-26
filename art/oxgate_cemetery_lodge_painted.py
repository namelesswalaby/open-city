"""Oxgate Old Cemetery Gatehouse and Caretaker Lodge, painted.

Run with:  python3 art/build.py oxgate_cemetery_lodge_painted
Today's shape and solid (art/oxgate_cemetery_lodge.py), on art/lib/oc_campus.py. 1888 Indiana-limestone Gothic-Revival
carriage gatehouse with 4.20 x 3.85 m drive-through central arch, pinned-open wrought-iron carriage gates, blank stone
arch tablet, walkable west caretaker's ledger office (oak ledger desk, hearth and cast-iron potbelly stove, chimney,
register bookcase, front section-map cabinet and stone bench), east arched pedestrian walk with tolling rope, walkable
stone grounds-tool alcove, and open Gothic limestone bellcote housing a weathered bronze tolling bell.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_shape as sh
import oc_trade as ot

FL = 0.04
T = 0.40
W_EAVE = 3.90
W_RIDGE = 6.85
BCX = 2.40

STONE = "#b8b0a0"
STONE_LT = "#d4cdc0"
STONE_DK = "#928a7b"


def lodge_ashlar(r, w=0.85, h=0.36):
    cv.ashlar(r, STONE, "#7d7668", w, h, tints=("#aca494", "#c5bdb0"), wear=0.09)
    # Moss & damp rising from the cemetery turf
    r.shade((1 - op.ramp(r.Y, 0.0, 1.4)) * (0.4 + 0.6 * r.noise(0.7, 0.5)), "#3f4c32", 0.36)


def gothic_window(r, cx, y0, y1, w, seed=0.0, day=False):
    x0, x1 = cx - w / 2, cx + w / 2
    r.fill(STONE_LT, r.box(x0 - 0.14, y1, x1 + 0.14, y1 + 0.18))
    r.fill(STONE_LT, r.box(x0 - 0.20, y1 + 0.12, x0 - 0.08, y1 - 0.18) + r.box(x1 + 0.08, y1 + 0.12, x1 + 0.20, y1 - 0.18))
    r.shade(r.box(x0 - 0.14, y1 - 0.05, x1 + 0.14, y1), "#28241e", 0.42)
    r.fill("#262a2f", r.box(x0, y0, x1, y1))
    half = (x0 + x1) / 2
    for i, (a, b) in enumerate(((x0 + 0.06, half - 0.025), (half + 0.025, x1 - 0.06))):
        op.pane(r, a, y0 + 0.06, b, y1 - 0.06, seed_x=seed + i * 1.4, warm=0.78, lights=not day)
        if day:
            r.light(r.box(a, y0 + 0.06, b, y1 - 0.06), "#dceaf4", 0.52)
    ym = (y0 + y1) / 2
    r.fill("#262a2f", r.box(x0, ym - 0.025, x1, ym + 0.025))
    # Subtle diamond-lead Gothic quarrel lines in upper panes
    for d in (-0.22, 0.22):
        r.shade(r.line(x0 + 0.08, ym + 0.12, half - 0.04, y1 - 0.08, 0.02) +
                r.line(half + 0.04, ym + 0.12, x1 - 0.08, y1 - 0.08, 0.02), "#181c20", 0.35)
    r.fill(STONE_LT, r.box(x0 - 0.15, y0 - 0.13, x1 + 0.15, y0))
    r.shade(r.box(x0 - 0.13, y0 - 0.26, x1 + 0.13, y0 - 0.13), "#2c261e", 0.42)


def lodge_quoins(r, u, y1):
    y, k = 0.78, 0
    while y < y1 - 0.28:
        hw = 0.34 if k % 2 == 0 else 0.22
        r.fill(STONE_LT, r.box(u - hw, y + 0.03, u + hw, y + 0.38))
        r.shade(r.box(u - hw, y, u + hw, y + 0.05), "#3b352c", 0.4)
        y, k = y + 0.38, k + 1


def paint(s, st):
    p = {}

    # West Lodge exterior walls (4.40 x 3.90 m front/back, 8.40 x 3.90 m sides)
    r = p["west s"] = ot.block(s, "lodge front", 4.40, W_EAVE, 34)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 4.40, 0.76))
    cv.band(r, 0.72, 0.84, STONE_LT)
    lodge_quoins(r, 0.28, W_EAVE)
    gothic_window(r, 2.20, 1.20, 2.85, 1.30, seed=11)
    cv.weather(r, 3, 0.38)

    r = p["west n"] = ot.block(s, "lodge rear", 4.40, W_EAVE, 34)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 4.40, 0.76))
    cv.band(r, 0.72, 0.84, STONE_LT)
    lodge_quoins(r, 4.40 - 0.28, W_EAVE)
    r.fill(STONE_LT, r.box(2.20 - 0.70, FL, 2.20 + 0.70, FL + 2.38))
    r.fill("#1a1714", r.box(2.20 - 0.55, FL, 2.20 + 0.55, FL + 2.15))
    cv.weather(r, 3, 0.40)

    r = p["west w"] = ot.block(s, "lodge outer west", 8.40, W_EAVE, 30)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 8.40, 0.76))
    cv.band(r, 0.72, 0.84, STONE_LT)
    lodge_quoins(r, 0.28, W_EAVE)
    lodge_quoins(r, 8.12, W_EAVE)
    gothic_window(r, 4.20 + 1.60, 1.20, 2.70, 1.20, seed=27)
    cv.weather(r, 4, 0.40)

    r = p["west e"] = ot.block(s, "lodge arch wall", 8.40, W_EAVE, 30)             # facing east: u = 4.20 - z
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 8.40, 0.76))
    cv.band(r, 0.72, 0.84, STONE_LT)
    du = 4.20 - (-1.10)                                                           # door at z = -1.10 -> u = 5.30
    r.fill(STONE_LT, r.box(du - 0.76, FL, du + 0.76, FL + 2.48))
    r.fill("#1a1714", r.box(du - 0.60, FL, du + 0.60, FL + 2.25))
    r.fill("#26282c", r.box(du - 1.05, 1.88, du - 0.83, 2.34))                    # wrought-iron carriage lantern
    r.fill("#f7e3a4", r.box(du - 1.00, 1.95, du - 0.88, 2.26))
    op.glows(r, du - 1.00, 1.95, du - 0.88, 2.26)
    cv.weather(r, 3, 0.36)

    # Central carriage arch bridge (5.00 x 1.55 m) & East pedestrian arch bridge (1.90 x 1.05 m)
    r = p["bridge"] = ot.block(s, "carriage bridge", 5.00, 1.55, 36)
    lodge_ashlar(r)
    for k in range(9):                                                            # dressed arch voussoirs & keystone
        ux = 0.65 + 0.46 * k
        r.fill(STONE_LT, r.box(ux, 0.0, ux + 0.38, 0.28 if k != 4 else 0.46))
        r.shade(r.box(ux + 0.38, 0.0, ux + 0.42, 0.28), "#3a342a", 0.45)
    cv.weather(r, 3, 0.25)

    r = p["tablet"] = ot.block(s, "blank arch tablet", 3.76, 0.68, 48)
    r.fill(STONE_LT)
    r.fill("#f0ece0", r.box(0.14, 0.09, 3.62, 0.59))
    r.raised(0.14, 0.09, 3.62, 0.59, 0.05, sunk=True)

    r = p["ped bridge"] = ot.block(s, "pedestrian bridge", 1.90, 1.05, 38)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0.05, 0.0, 1.85, 0.22) + r.box(0.80, 0.0, 1.10, 0.36))
    cv.weather(r, 2, 0.25)

    # East pier (6.80 x 5.40 m) & East Grounds-Tool Alcove walls
    r = p["pier"] = ot.block(s, "arch pier", 6.80, 5.40, 26)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 6.80, 0.86))
    cv.band(r, 0.82, 0.94, STONE_LT)
    cv.weather(r, 3, 0.40)

    r = p["tool s"] = ot.block(s, "tool front", 2.00, W_EAVE, 34)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 2.00, 0.76))
    gothic_window(r, 1.00, 1.35, 2.55, 0.90, seed=53)
    lodge_quoins(r, 1.74, W_EAVE)
    cv.weather(r, 2, 0.38)

    r = p["tool n"] = ot.block(s, "tool rear", 2.00, W_EAVE, 34)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 2.00, 0.76))
    r.fill(STONE_LT, r.box(1.00 - 0.72, FL, 1.00 + 0.72, FL + 2.34))
    r.fill("#1a1714", r.box(1.00 - 0.575, FL, 1.00 + 0.575, FL + 2.15))
    lodge_quoins(r, 0.26, W_EAVE)
    cv.weather(r, 2, 0.40)

    r = p["tool side"] = ot.block(s, "tool side", 7.20, W_EAVE, 28)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.box(0, 0, 7.20, 0.76))
    lodge_quoins(r, 0.28, W_EAVE)
    lodge_quoins(r, 6.92, W_EAVE)
    cv.weather(r, 4, 0.40)

    # Gable triangles, Welsh slate roofs, chimney, open bellcote, bronze bell & wrought iron
    r = p["gable"] = ot.block(s, "stone gable", 5.30, 2.95, 30)
    lodge_ashlar(r)
    r.fill(STONE_LT, r.oval(2.65, 1.15, 0.32, 0.48))                              # Gothic lancet louvre vent
    r.fill("#282c30", r.oval(2.65, 1.15, 0.22, 0.36))
    r.fill(STONE_LT, r.line(0.0, 0.0, 2.65, 2.88, 0.16) + r.line(2.65, 2.88, 5.30, 0.0, 0.16))

    p["slate"] = oc.slate_roof(s, name="welsh slate", w=9.2, h=4.2, px=22)
    p["stone"] = oc.coping(s, STONE_LT)
    p["stone dk"] = oc.coping(s, STONE_DK)
    r = p["soffit"] = ot.block(s, "arch vault soffit", 4.2, 6.8, 20)
    lodge_ashlar(r, 0.9, 0.5)
    r.shade(r.box(0, 0, 4.2, 6.8), "#28241e", 0.28)
    r.fill("#f7e3a4", r.box(1.85, 3.15, 2.35, 3.65))
    op.glows(r, 1.85, 3.15, 2.35, 3.65)

    r = p["chimney"] = ot.block(s, "lodge chimney", 1.24, 8.10, 26)
    lodge_ashlar(r, 0.62, 0.34)
    r.shade(op.ramp(r.Y, 7.1, 8.1), "#1c1c1e", 0.38)

    r = p["bell"] = ot.block(s, "bronze bell", 1.2, 0.8, 48)
    r.fill("#7c6642")
    r.mottle(0.25, 0.25, 0.16)
    r.shade(r.box(0, 0.06, 1.2, 0.14), "#3d301c", 0.5)
    r.fill("#568272", op.ramp(r.noise(0.18, 0.18), 0.55, 0.88), 0.45)             # verdigris patina streaks

    p["iron"] = oc.small(s, "wrought iron", "#23262b", 0.12)
    p["rope"] = oc.small(s, "hemp rope", "#b59d74", 0.16)
    p["brass"] = oc.small(s, "brass ring", "#c29c46", 0.14)

    r = p["map box"] = ot.block(s, "blank map cabinet", 0.96, 0.78, 56)
    r.fill("#23262b")
    r.fill("#f0ece0", r.box(0.06, 0.06, 0.90, 0.72))
    r.raised(0.06, 0.06, 0.90, 0.72, 0.04, sunk=True)

    r = p["gravel"] = ot.strip(s, "gravel drive", 4.3, 4.3, 24)
    r.fill("#938d82")
    r.mottle(0.14, 0.14, 0.20)
    r.mottle(1.2, 1.2, 0.08)
    for rx in (1.15, 3.15):
        r.shade(r.box(rx - 0.16, 0, rx + 0.16, 4.3), "#635e54", 0.28)             # carriage wheel ruts

    # ---- inside: Caretaker's Ledger Office & East Grounds-Tool Alcove
    r = p["flagstone"] = ot.strip(s, "flagstone floor", 3.6, 3.6, 28)
    r.blocks("#5d5c58", 0.60, 0.45, 0.025, "#3a3936", vary=0.07, tints=("#52514d", "#696762"), chance=0.3)
    r.mottle(0.9, 0.9, 0.08, warm=False)

    r = p["office wall"] = oc.wall_strip(s, "caretaker wall", 8.0, 3.80, 26)
    cv.room(r, "#dfd9c8", "#5c412b", 1.05, "#3d2919")
    # Framed cemetery grounds section map (drawn paths & tree circles, no words) & brass key rack
    r.fill("#5c412b", r.box(1.40, 1.45, 3.30, 2.75))
    r.fill("#e6dec8", r.box(1.50, 1.55, 3.20, 2.65))
    r.fill("#6c8258", r.box(1.58, 1.63, 2.30, 2.10) + r.box(2.42, 1.63, 3.12, 2.56))
    r.fill("#8e8676", r.line(1.58, 2.18, 3.12, 2.18, 0.06) + r.line(2.36, 1.63, 2.36, 2.56, 0.06))
    r.fill("#3d2919", r.box(5.10, 1.68, 6.10, 1.78))
    for kx in (5.25, 5.50, 5.75, 5.95):
        r.fill("#c29c46", r.oval(kx, 1.62, 0.035, 0.035) + r.box(kx - 0.012, 1.46, kx + 0.012, 1.60))

    r = p["office s"] = ot.block(s, "office south inside", 3.60, 3.80, 28)
    cv.room(r, "#dfd9c8", "#5c412b", 1.05, "#3d2919")
    gothic_window(r, 1.80, 1.16, 2.81, 1.30, day=True)

    r = p["office w"] = ot.block(s, "office west inside", 7.60, 3.80, 26)
    cv.room(r, "#dfd9c8", "#5c412b", 1.05, "#3d2919")
    gothic_window(r, 3.80 - 1.60, 1.16, 2.66, 1.20, day=True)                     # facing east: u = 3.80 - z -> z=+1.6 is u=2.2
    r.fill(STONE_DK, r.box(3.80 + 1.20 - 0.68, 0.0, 3.80 + 1.20 + 0.68, 2.40))    # stone chimney breast behind stove

    r = p["tool in"] = oc.wall_strip(s, "tool room stone", 6.4, 3.80, 24)
    lodge_ashlar(r, 0.75, 0.34)
    r.fill("#3d2919", r.box(1.4, 1.85, 3.4, 1.94))                                # tool rack with hanging rake & shears
    r.fill("#7d5b3b", r.box(1.85, 0.45, 1.91, 1.88) + r.box(2.75, 0.65, 2.81, 1.88))
    r.fill("#3a4046", r.box(1.62, 0.42, 2.14, 0.50) + r.oval(2.78, 0.55, 0.10, 0.16))
    ot.under(r, 0.5, 0.7)

    r = p["ceiling"] = ot.strip(s, "lodge ceiling", 4.0, 4.0, 20)
    r.fill("#e2dccb")
    r.mottle(0.9, 0.9, 0.06)
    r.fill("#5c412b", r.box(0, 0, 0.22, 4.0))
    r.fill("#f7e3a4", r.box(1.65, 1.65, 2.35, 2.35))
    op.glows(r, 1.65, 1.65, 2.35, 2.35)

    p["oak"] = oc.oak(s, "lodge oak", "#6d4d30")
    p["door"] = r = ot.block(s, "oak lodge door", 1.06, 2.18, 48)
    cv.door(r, 0.04, 0.0, 1.02, 2.14, "#583d27", glass=False, pair=False, brass="#c29c46")

    r = p["desk top"] = ot.block(s, "ledger desk top", 1.60, 0.96, 52)
    r.fill("#7c5a3a")
    r.mottle(0.6, 0.1, 0.16)
    r.fill("#7a2c28", r.box(0.18, 0.24, 0.74, 0.68))                              # crimson 1888 burial ledger
    r.fill("#f0ead8", r.box(0.24, 0.29, 0.68, 0.63))
    r.shade(r.box(0.46, 0.29, 0.48, 0.63), "#5c5244", 0.5)
    r.fill("#e4dcc6", r.box(0.86, 0.20, 1.44, 0.72))                              # section plot map sheet
    r.fill("#6c8258", r.box(0.92, 0.28, 1.36, 0.62))
    r.fill("#3a6e4c", r.oval(0.28, 0.80, 0.12, 0.09))                             # green glass banker's lamp

    r = p["bookcase"] = ot.block(s, "register bookcase", 1.04, 1.92, 48)
    r.fill("#583d27")
    oc.bookshelf(r, 0.06, 0.12, 0.98, 1.84, seed=29)

    r = p["stove"] = ot.strip(s, "potbelly stove", 1.65, 1.00, 48)
    r.fill("#22252a")
    r.mottle(0.2, 0.2, 0.14, warm=False)
    r.fill("#ff7e28", r.box(0.22, 0.34, 0.52, 0.50))                              # glowing coal firebox grate
    op.glows(r, 0.22, 0.34, 0.52, 0.50)
    r.fill("#383d44", r.box(0, 0.62, 1.65, 0.68) + r.box(0, 0.18, 1.65, 0.24))

    r = p["bench top"] = ot.block(s, "tool workbench", 1.15, 0.62, 48)
    r.fill("#745335")
    r.mottle(0.5, 0.1, 0.18)
    r.fill("#3a6e4a", r.oval(0.36, 0.32, 0.20, 0.20) * (1 - r.oval(0.36, 0.32, 0.10, 0.10)))  # coiled garden hose
    r.fill("#9e5434", r.oval(0.86, 0.34, 0.11, 0.11))                             # clay flowerpots
    return p


def gable_roof_z(t, p, cx, half_w, z0, z1, y_eave, y_ridge):
    slope = math.hypot(half_w, y_ridge - y_eave)
    dz = z1 - z0
    sh.shape(t, p["slate"], [(cx - half_w, y_eave, z0), (cx - half_w, y_eave, z1), (cx, y_ridge, z1), (cx, y_ridge, z0)],
             [(0, 0), (dz, 0), (dz, slope), (0, slope)])
    sh.shape(t, p["slate"], [(cx + half_w, y_eave, z1), (cx + half_w, y_eave, z0), (cx, y_ridge, z0), (cx, y_ridge, z1)],
             [(0, 0), (dz, 0), (dz, slope), (0, slope)])
    w = 2 * half_w
    h = y_ridge - y_eave
    sh.shape(t, p["gable"], [(cx - half_w, y_eave, z1), (cx + half_w, y_eave, z1), (cx, y_ridge, z1)],
             [(0, 0), (w, 0), (half_w, h)])
    sh.shape(t, p["gable"], [(cx + half_w, y_eave, z0), (cx - half_w, y_eave, z0), (cx, y_ridge, z0)],
             [(0, 0), (w, 0), (half_w, h)])


def outside(t, p, far):
    # Flush gravel carriage driveway & pedestrian walk
    if not far:
        t.flat_up(-2.15, 2.15, -4.90, 4.90, 0.02, p["gravel"])
        t.flat_up(2.70, 4.55, -4.60, 4.60, 0.02, p["gravel"])
        t.flat_up(-6.50, -2.10, 4.20, 5.10, 0.025, p["stone dk"])

    # West Caretaker's Lodge (x = -6.50..-2.10, z = -4.20..+4.20, y = 0..3.90)
    t.face("south", -6.50, -2.10, 0.0, W_EAVE, 4.20, p["west s"], whole=True)
    t.face("west", -4.20, 4.20, 0.0, W_EAVE, -6.50, p["west w"], whole=True)
    wn_hole = () if far else [(-4.30, 1.10, FL, FL + 2.15)]
    we_hole = () if far else [(-1.10, 1.20, FL, FL + 2.25)]
    t.wall("north", -4.20, -6.50, -2.10, 0.0, W_EAVE, p["west n"], wn_hole)
    t.wall("east", -2.10, -4.20, 4.20, 0.0, W_EAVE, p["west e"], we_hole)
    gable_roof_z(t, p, -4.35, 2.50, -4.55, 4.55, W_EAVE, W_RIDGE)

    # Tall Indiana-limestone fireplace chimney stack (-6.56, 4.05, -1.20)
    t.box((-6.56, 4.05, -1.20), (0.76, 8.10, 1.24), p["chimney"], sides="SNEWU" if far else "SNEW")
    if not far:
        t.box((-6.56, 8.14, -1.20), (0.90, 0.18, 1.38), p["stone"], sides="SNEWU")
        t.box((-6.56, 8.35, -1.20), (0.34, 0.24, 0.34), p["stone dk"], sides="SNEWU")

    # Central Drive-Through Carriage Archway (clear x = -2.10..+2.10, y = 0..3.85) & East Arch Pier
    t.box((2.40, 2.70, 0.0), (0.60, 5.40, 6.80), p["pier"], sides="SNEW")
    t.box((0.20, 4.625, 0.0), (5.00, 1.55, 6.80), p["bridge"], sides="SND",
          per={"D": p["soffit"]})
    if not far:
        t.face("south", -1.88, 1.88, 4.38, 5.06, 3.46, p["tablet"], whole=True, ground=False)
        for az, way in ((3.42, "south"), (-3.42, "north")):
            for pts in (([(2.10, 3.30, az), (2.10, 3.85, az), (1.45, 3.85, az)],
                         [(-2.10, 3.30, az), (-1.45, 3.85, az), (-2.10, 3.85, az)])):
                tri = pts if way == "south" else [pts[0], pts[2], pts[1]]
                sh.shape(t, p["stone"], tri, [(0, 0), (0.65, 0), (0.65, 0.55)])
    gable_roof_z(t, p, 0.22, 2.65, -3.85, 3.85, 5.40, 7.80)

    # Pinned-open wrought-iron carriage gates (x = +-1.98, z = +1.10..+3.20 -> open 3D bars, 3.96 m clear!)
    if not far:
        for side in (-1, 1):
            gx = side * 1.98
            for ry in (0.35, 1.35, 2.35):
                t.box((gx, ry, 2.15), (0.05, 0.06, 2.10), p["iron"], sides="EWU")
            for k in range(7):
                pz = 1.15 + k * 0.33
                t.box((gx, 1.40, pz), (0.045, 2.35, 0.045), p["iron"], sides="EW")

    # East Pedestrian Archway Bridge (x = 2.70..4.50, y = 2.85..3.90) & Tolling Rope
    t.box((3.60, 3.375, 0.0), (1.80, 1.05, 7.20), p["ped bridge"], sides="SND", per={"D": p["soffit"]})
    if not far:
        t.box((2.84, 2.02, 0.0), (0.045, 1.70, 0.045), p["rope"], sides="SNEW")
        t.box((2.84, 1.14, 0.0), (0.13, 0.13, 0.04), p["brass"], sides="SN")

    # East Stone Grounds-Tool Alcove (x = 4.50..6.50, z = -3.60..+3.60, y = 0..3.90)
    t.face("south", 4.50, 6.50, 0.0, W_EAVE, 3.60, p["tool s"], whole=True)
    tn_hole = () if far else [(5.50, 1.15, FL, FL + 2.15)]
    t.wall("north", -3.60, 4.50, 6.50, 0.0, W_EAVE, p["tool n"], tn_hole)
    t.face("west", -3.60, 3.60, 0.0, W_EAVE, 4.50, p["tool side"], whole=True)
    t.face("east", -3.60, 3.60, 0.0, W_EAVE, 6.50, p["tool side"], whole=True)
    gable_roof_z(t, p, 4.70, 2.20, -3.95, 3.95, W_EAVE, 6.40)

    # Open Gothic Limestone Bellcote & Weathered Bronze Tolling Bell (x = 2.40, y = 6.20..10.48 m)
    t.box((BCX, 6.88, 0.0), (1.36, 1.36, 0.96), p["stone"], sides="SNEW")
    if not far:
        t.box((BCX, 7.58, 0.0), (1.52, 0.14, 1.12), p["stone"], sides="SNEWU")
    for bx in (-0.50, 0.50):
        t.box((BCX + bx, 8.34, 0.0), (0.28, 1.44, 0.64), p["stone"], sides="SNEW")
    gable_roof_z(t, p, BCX, 0.72, -0.42, 0.42, 9.05, 9.97)
    if far:
        return

    # Wrought-iron cross finial & hanging bronze tolling bell inside the open bellcote arch
    t.box((BCX, 10.22, 0.0), (0.06, 0.54, 0.06), p["iron"], sides="SNEW")
    t.box((BCX, 10.30, 0.0), (0.34, 0.06, 0.06), p["iron"], sides="SNEWU")
    t.box((BCX, 8.94, 0.0), (0.76, 0.12, 0.12), p["oak"], sides="SNEWD")
    sh.round_wall(t, p["bell"], BCX, 0.0, 0.24, 8.26, 8.84, 6)
    sh.cap(t, p["bell"], BCX, 0.0, 0.24, 8.84, 6, peak=0.06)

    # Front-west blank section-map cabinet & carved limestone waiting bench
    t.box((-3.05, 1.88, 4.26), (0.96, 0.78, 0.12), p["iron"], sides="SNEWU", per={"S": p["map box"]})
    t.box((-4.65, 0.46, 4.62), (1.60, 0.10, 0.48), p["stone"], sides="SNEWU")
    for lx in (-5.24, -4.06):
        t.box((lx, 0.23, 4.62), (0.18, 0.42, 0.42), p["stone dk"], sides="SNEW")

    # Doorway reveals
    cv.reveals(t, p["stone"], "z", -2.50, -2.10, -1.10, 1.20, FL, 2.25)
    cv.reveals(t, p["stone"], "x", -4.20, -3.80, -4.30, 1.10, FL, 2.15)
    cv.reveals(t, p["stone"], "x", -3.60, -3.20, 5.50, 1.15, FL, 2.15)


def inside(t, p):
    # ---- West Caretaker's Lodge & Ledger Office (x = -6.10..-2.50, z = -3.80..+3.80)
    t.flat_up(-6.10, -2.50, -3.80, 3.80, FL + 0.012, p["flagstone"])
    t.flat_up(-6.10, -2.50, -3.80, 3.80, 3.84, p["ceiling"], down=True)

    t.face("north", -6.10, -2.50, FL, 3.84, 3.80, p["office s"], whole=True)
    t.wall("south", -3.80, -6.10, -2.50, FL, 3.84, p["office wall"], [(-4.30, 1.10, FL, FL + 2.15)], Y0=FL)
    t.face("east", -3.80, 3.80, FL, 3.84, -6.10, p["office w"], whole=True)
    t.wall("west", -2.50, -3.80, 3.80, FL, 3.84, p["office wall"], [(-1.10, 1.20, FL, FL + 2.25)], Y0=FL)

    # Swung-open oak lodge doors
    t.box((-2.85, FL + 1.10, -1.64), (1.06, 2.18, 0.06), p["door"], sides="SN")
    t.box((-3.82, FL + 1.06, -3.44), (0.06, 2.08, 0.98), p["door"], sides="EW")

    # Oak burial-ledger & plot-map desk (-4.95, FL + 0.80, 1.70)
    t.box((-4.95, FL + 0.80, 1.70), (1.60, 0.08, 0.96), p["oak"], sides="SNEWU", per={"U": p["desk top"]})
    for lx in (-0.68, 0.68):
        for lz in (-0.38, 0.38):
            t.box((-4.95 + lx, FL + 0.39, 1.70 + lz), (0.08, 0.78, 0.08), p["oak"], sides="SNEW")
    t.box((-4.60, FL + 0.98, 1.38), (0.34, 0.26, 0.14), p["iron"], sides="SNEWU")

    # West stone hearth & cast-iron potbelly stove (-5.68, -1.20)
    t.box((-5.72, FL + 0.06, -1.20), (0.86, 0.12, 1.36), p["stone"], sides="SNEWU")
    sh.round_wall(t, p["stove"], -5.68, -1.20, 0.26, FL + 0.12, FL + 1.12, 6)
    sh.cap(t, p["iron"], -5.68, -1.20, 0.26, FL + 1.12, 6)
    sh.round_wall(t, p["iron"], -5.68, -1.20, 0.08, FL + 1.12, 3.72, 4)

    # North oak register bookcase (-5.58, FL + 0.96, -3.52)
    t.box((-5.58, FL + 0.96, -3.52), (1.04, 1.92, 0.48), p["oak"], sides="SEWU", per={"S": p["bookcase"]})

    # ---- East Stone Grounds-Tool Alcove (x = 4.90..6.10, z = -3.20..+3.20)
    t.flat_up(4.90, 6.10, -3.20, 3.20, FL + 0.012, p["flagstone"])
    t.flat_up(4.90, 6.10, -3.20, 3.20, 3.84, p["ceiling"], down=True)
    t.wall("north", 3.20, 4.90, 6.10, FL, 3.84, p["tool in"], Y0=FL)
    t.wall("south", -3.20, 4.90, 6.10, FL, 3.84, p["tool in"], [(5.50, 1.15, FL, FL + 2.15)], Y0=FL)
    t.wall("east", 4.90, -3.20, 3.20, FL, 3.84, p["tool in"], Y0=FL)
    t.wall("west", 6.10, -3.20, 3.20, FL, 3.84, p["tool in"], Y0=FL)
    t.box((5.50, FL + 0.42, 2.75), (1.15, 0.84, 0.62), p["oak"], sides="SNWU", per={"U": p["bench top"]})
    cv.strut(t, p["oak"], (5.85, FL + 0.05, 1.10), (6.02, FL + 1.50, 1.60), 0.05)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_cemetery_lodge", {"": {"seed": 119}}, paint, model,
         "Oxgate Old Cemetery Gatehouse and Caretaker Lodge, painted: 1888 Indiana-limestone Gothic-Revival carriage "
         "gatehouse with drive-through central arch, pinned-open wrought-iron gates, blank arch tablet, walkable west "
         "caretaker office with ledger desk, potbelly stove and bookcase, east pedestrian arch and walkable tool "
         "alcove, and open limestone bellcote with bronze tolling bell.")
