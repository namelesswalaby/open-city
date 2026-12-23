"""Oxgate University's Central Steam and Heating Plant, painted.

Run with:  python3 art/build.py oxgate_heating_plant_painted
Today's shape and solid (art/oxgate_heating_plant.py), on art/lib/oc_campus.py. Weathered industrial collegiate brick
with pilasters, towering multi-pane steel-sash factory windows, blank Station Street frieze tablet, glazed rooftop
clerestory monitor, tapered 36-meter NW brick smokestack with pale limestone collar band, open entrances to both Station
Street and the Coal Yard, and walkable concrete boiler and steam-turbine hall.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_trade as ot

W, E = -29.50, 29.50
N, S = -19.50, 19.50
T = 0.44
FL = 0.06
CEIL_Y = 11.40
TOP = 12.60
SX, SZ = -23.00, -13.00

PLANT_BRICK = "#803b30"
DARK_BRICK = "#632d24"
SASH = "#323941"


def plant_bricks(r):
    r.blocks(PLANT_BRICK, 0.48, 0.16, 0.022, "#b3a08b", vary=0.08, tints=("#6e3127", "#91463a"), chance=0.28, lip=0.05)
    r.mottle(3.0, 2.2, 0.10)


def pilaster(r, cx, y0, y1, w=0.86):
    r.fill(DARK_BRICK, r.box(cx - w / 2, y0, cx + w / 2, y1))
    r.mottle(1.0, 2.4, 0.06)
    r.shade(r.box(cx + w / 2, y0, cx + w / 2 + 0.14, y1), "#22110d", 0.42)
    r.light(r.box(cx - w / 2, y0, cx - w / 2 + 0.07, y1), alpha=0.20)
    r.fill(oc.LIME, r.box(cx - w / 2 - 0.05, y1 - 0.24, cx + w / 2 + 0.05, y1))


def factory_window(r, cx, y0=2.40, y1=9.80, w=3.80, cols=4, rows=4, seed=0.0, day=False):
    x0, x1 = cx - w / 2, cx + w / 2
    r.fill(oc.LIME, r.box(x0 - 0.15, y1, x1 + 0.15, y1 + 0.22))
    r.shade(r.box(x0 - 0.14, y1 - 0.06, x1 + 0.14, y1), "#201410", 0.42)
    r.fill(SASH, r.box(x0, y0, x1, y1))
    pw = (w - 0.12) / cols
    for i in range(cols):
        a, b = x0 + 0.06 + i * pw + 0.03, x0 + 0.06 + (i + 1) * pw - 0.03
        op.pane(r, a, y0 + 0.08, b, y1 - 0.08, seed_x=seed + i * 1.5, warm=0.72, lights=not day)
        if day:
            r.light(r.box(a, y0 + 0.08, b, y1 - 0.08), "#d8e7f2", 0.50)
    for k in range(1, rows):
        gy = y0 + k * (y1 - y0) / rows
        r.fill(SASH, r.box(x0, gy - 0.035, x1, gy + 0.035))
    r.fill(oc.LIME, r.box(x0 - 0.14, y0 - 0.18, x1 + 0.14, y0))
    r.shade(r.box(x0 - 0.12, y0 - 0.36, x1 + 0.12, y0 - 0.18), "#261812", 0.48)


def bay_trim(r, cx, bw, bh, bollards=True):
    r.fill("#48515a", r.box(cx - bw / 2 - 0.16, FL + bh, cx + bw / 2 + 0.16, FL + bh + 0.26))
    r.fill("#18191c", r.box(cx - bw / 2, FL, cx + bw / 2, FL + bh))
    r.shade(r.oval(cx, FL + 0.8, bw * 0.72, 1.4), "#1d1e20", 0.42)                 # coal & diesel soot halo
    if bollards:
        for side in (-1, 1):
            bx = cx + side * (bw / 2 + 0.24)
            r.fill("#c99e2c", r.box(bx - 0.11, FL, bx + 0.11, FL + 1.15))
            r.fill("#23201c", r.box(bx - 0.11, FL + 0.42, bx + 0.11, FL + 0.56) +
                   r.box(bx - 0.11, FL + 0.84, bx + 0.11, FL + 0.98))


def base_wall(r, wide):
    plant_bricks(r)
    r.fill("#8c877c", r.box(0, 0, wide, 0.68))
    cv.band(r, 0.64, 0.84, oc.LIME)
    cv.band(r, 11.45, 11.65, oc.LIME)
    r.shade(r.box(0, TOP - 0.36, wide, TOP), "#211510", 0.38)


def paint(s, st):
    p = {}

    # South Station Street facade split cleanly on pilasters (-29.5 .. -5.2 .. +5.2 .. +29.5)
    r = p["south w"] = ot.block(s, "south west wing", 24.30, TOP, 21)
    base_wall(r, 24.30)
    for px in (0.50, 9.30, 16.70, 24.30):
        pilaster(r, px, 0.84, 11.45)
    for k, wx in enumerate((5.50, 13.00, 20.50)):
        factory_window(r, wx, seed=10 + k * 4)
    cv.weather(r, 6, 0.46)

    r = p["south mid"] = ot.block(s, "south portal bay", 10.40, TOP, 24)
    base_wall(r, 10.40)
    r.fill(oc.LIME, r.box(5.20 - 1.60, FL, 5.20 + 1.60, FL + 2.86))
    r.fill("#1a1c20", r.box(5.20 - 1.20, FL, 5.20 + 1.20, FL + 2.60))
    for side in (-1, 1):
        lx = 5.20 + side * 1.95
        r.fill(SASH, r.box(lx - 0.14, 1.95, lx + 0.14, 2.52))
        r.fill("#ffefc0", r.box(lx - 0.09, 2.03, lx + 0.09, 2.44))
        op.glows(r, lx - 0.09, 2.03, lx + 0.09, 2.44)
    factory_window(r, 5.20, 4.60, 9.80, 4.60, cols=4, rows=3, seed=31)
    cv.weather(r, 3, 0.42)

    r = p["south e"] = ot.block(s, "south east wing", 24.30, TOP, 21)
    base_wall(r, 24.30)
    for px in (0.0, 7.80, 16.40, 23.80):
        pilaster(r, px, 0.84, 11.45)
    factory_window(r, 3.80, seed=45)
    factory_window(r, 19.80, seed=53)
    bay_trim(r, 12.80, 4.20, 4.00)                                                # x = +18.0 -> u = 12.80
    factory_window(r, 12.80, 5.20, 9.80, 4.20, cols=4, rows=3, seed=61)
    cv.weather(r, 6, 0.46)

    # Blank 9.50 x 0.85 m Station Street limestone frieze tablet (`sign_panel`)
    r = p["tablet"] = ot.block(s, "blank plant tablet", 9.50, 0.85, 42)
    r.fill(oc.LIME)
    r.fill("#ebe5d6", r.box(0.36, 0.12, 9.14, 0.73))
    r.raised(0.36, 0.12, 9.14, 0.73, 0.06, sunk=True)
    for u in (0.18, 9.32):
        r.fill(oc.LDARK, r.oval(u, 0.425, 0.11, 0.11))
    r.mottle(1.2, 0.4, 0.08)

    # North Coal Yard facade (-Z = -19.50; note north way runs u from right-to-left: a1 -> a0)
    for tag, seed_off in (("north r", 80), ("north l", 110)):
        # "north r": x = +5.20..+29.50 (seen from north, left side! u = 29.50 - x -> bay +12.0 is at u = 17.50, win +22.5 at u = 7.0)
        # "north l": x = -29.50..-5.20 (seen from north, right side! u = -5.20 - x -> bay -12.0 is at u = 6.80, win -22.5 at u = 17.30)
        r = p[tag] = ot.block(s, tag, 24.30, TOP, 21)
        base_wall(r, 24.30)
        bay_u, win_u = (17.50, 7.00) if tag == "north r" else (6.80, 17.30)
        p_us = (0.50, 7.90, 24.30) if tag == "north r" else (0.0, 15.00, 23.80)
        for px in p_us:
            pilaster(r, px, 0.84, 11.45)
        factory_window(r, win_u, seed=seed_off + 3)
        bay_trim(r, bay_u, 4.40, 4.20)
        factory_window(r, bay_u, 5.40, 9.80, 4.40, cols=4, rows=3, seed=seed_off + 11)
        r.shade((1 - op.ramp(r.Y, 0.0, 3.2)) * (0.4 + 0.6 * r.noise(0.8, 0.6)), "#1e1f22", 0.35)
        cv.weather(r, 7, 0.48)

    r = p["north mid"] = ot.block(s, "north engineer bay", 10.40, TOP, 22)
    base_wall(r, 10.40)
    r.fill(oc.LIME, r.box(5.20 - 1.18, FL, 5.20 + 1.18, FL + 2.66))
    r.fill("#18191c", r.box(5.20 - 0.90, FL, 5.20 + 0.90, FL + 2.40))
    factory_window(r, 5.20, 4.20, 9.80, 3.60, cols=3, rows=3, seed=141)
    cv.weather(r, 4, 0.46)

    # West & East 39.0 m brick end walls (4 towering factory windows each)
    for tag, seed_off in (("end w", 165), ("end e", 195)):
        r = p[tag] = ot.block(s, tag, 39.0, TOP, 20)
        base_wall(r, 39.0)
        for pz in (0.50, 10.70, 19.50, 28.30, 38.50):
            pilaster(r, pz, 0.84, 11.45)
        for k, wz in enumerate((-13.0, -4.5, 4.5, 13.0)):
            factory_window(r, 19.50 + wz, seed=seed_off + k * 5)
        cv.weather(r, 8, 0.46)

    # Glazed rooftop clerestory monitor & iconic 36 m tapered NW brick smokestack
    r = p["monitor"] = ot.block(s, "roof monitor", 42.0, 4.20, 20)
    plant_bricks(r)
    r.fill(SASH, r.box(3.0, 1.0, 39.0, 3.2))
    for i in range(18):
        a, b = 3.08 + i * 2.0, 3.08 + (i + 1) * 2.0 - 0.10
        op.pane(r, a, 1.10, b, 3.10, seed_x=230 + i, warm=0.75, lights=True)
    r.fill(SASH, r.box(3.0, 2.07, 39.0, 2.13))
    cv.weather(r, 6, 0.30)

    r = p["monitor end"] = ot.block(s, "monitor end", 12.0, 4.20, 20)
    plant_bricks(r)
    r.fill("#4b535c", r.box(3.2, 1.2, 8.8, 3.0))                                  # boiler exhaust louver bank
    for k in range(8):
        r.fill("#22262b", r.box(3.3, 1.3 + 0.21 * k, 8.7, 1.39 + 0.21 * k))
    cv.weather(r, 3, 0.30)

    r = p["stack"] = ot.block(s, "smokestack brick", 4.4, 10.0, 24)
    plant_bricks(r)
    for y_b in (2.4, 5.2, 8.0):
        r.fill("#33383e", r.box(0, y_b, 4.4, y_b + 0.12))                         # wrought-iron tension bands
    r.shade(op.ramp(r.Y, 7.2, 10.0), "#18181a", 0.42)
    cv.weather(r, 4, 0.35)

    r = p["stack crown"] = ot.block(s, "smokestack crown", 3.5, 3.6, 30)
    plant_bricks(r)
    r.fill(oc.LIME, r.box(0, 0.0, 3.5, 1.30))                                     # pale limestone collar band
    r.shade(r.box(0, 1.30, 3.5, 3.60), "#161618", 0.52)                           # heavy coal-smoke soot at top
    r.fill(oc.LIME, r.box(0, 3.30, 3.5, 3.60))

    r = p["stack top"] = ot.block(s, "flue mouth", 3.55, 3.55, 28)
    r.fill(oc.LIME)
    r.fill("#141518", r.oval(1.775, 1.775, 1.18, 1.18))

    p["lime"] = oc.coping(s, oc.LIME)
    p["roof"] = oc.flat_roof(s, "#3f4347")
    p["under"] = oc.small(s, "shaded stone", "#8e887a")
    p["steel door"] = r = ot.block(s, "plant door", 2.2, 2.5, 36)
    r.fill("#3b434b")
    for k in range(12):
        r.shade(r.box(0, 0.20 * k, 2.2, 0.20 * k + 0.04), "#161a1e", 0.55)
    r.drip(1.6, 2.4, 1.4, 0.22, "#5c3e24", 0.4)

    # ---- inside: Concrete Boiler & Steam Turbine Hall
    r = p["floor"] = ot.strip(s, "boiler concrete", 10.0, 10.0, 18)
    r.fill("#7f8285")
    r.mottle(1.8, 1.8, 0.14, warm=False)
    for k in range(5):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.04, 10.0) + r.box(0, 2.0 * k, 10.0, 2.0 * k + 0.04), "#3c4044", 0.45)
    r.fill("#c6a032", r.box(0.0, 0.18, 10.0, 0.28), 0.72)                         # worn yellow safety aisle line
    r.shade(r.oval(5.2, 4.6, 1.8, 1.1, 0.8), "#222428", 0.35)                     # machinery oil & coal stain

    r = p["in wall"] = oc.wall_strip(s, "boiler inner brick", 15.0, CEIL_Y - FL, 18)
    plant_bricks(r)
    r.fill("#4d535a", r.box(0, 0, 15.0, 1.45))
    r.fill("#c6a032", r.box(0, 1.45, 15.0, 1.54))
    for wx in (3.8, 11.3):
        factory_window(r, wx, 2.34, 9.74, 3.80, day=True)
    r.shade(op.ramp(r.Y, 9.2, CEIL_Y - FL), "#18181c", 0.45)

    r = p["ceiling"] = ot.strip(s, "industrial ceiling", 9.8, 9.8, 16)
    r.fill("#3c4046")
    r.mottle(1.6, 1.6, 0.10, warm=False)
    r.fill("#262a2e", r.box(0, 0, 0.42, 9.8) + r.box(0, 0, 9.8, 0.42))
    r.fill("#fff0c4", r.box(3.8, 3.8, 6.0, 6.0))
    op.glows(r, 3.8, 3.8, 6.0, 6.0)

    # Massive cast-iron coal-fired boilers with glowing fireboxes, pressure gauges & insulated steam drums
    r = p["boiler"] = ot.block(s, "boiler front", 6.20, 4.80, 34)
    r.fill("#363b42")
    r.mottle(0.8, 0.8, 0.12, warm=False)
    for k in range(3):
        r.raised(0.24 + 1.96 * k, 0.20, 2.02 + 1.96 * k, 4.52, 0.06, lit="#545c66", dark="#1b1e22")
    for fx in (1.22, 3.10, 4.98):
        r.fill("#22262b", r.box(fx - 0.58, 0.55, fx + 0.58, 1.85))
        r.raised(fx - 0.52, 0.62, fx + 0.52, 1.78, 0.04)
        r.fill("#ff7a28", r.box(fx - 0.26, 0.96, fx + 0.26, 1.16))                # glowing coal-fire inspection slot
        op.glows(r, fx - 0.26, 0.96, fx + 0.26, 1.16)
        r.fill("#e6ecee", r.oval(fx, 3.35, 0.28, 0.28))                           # round steam pressure dial
        r.fill("#1c2024", r.line(fx, 3.35, fx + 0.16, 3.49, 0.035))
        r.fill(oc.BRASS, r.box(fx + 0.48, 2.55, fx + 0.58, 3.55))                 # brass water-level sight glass
    r.drip(3.1, 2.5, 1.8, 0.35, "#17181a", 0.5)

    r = p["boiler side"] = ot.block(s, "boiler refractory", 7.60, 4.80, 24)
    r.blocks("#5c2e26", 0.48, 0.16, 0.02, "#8e7e6e", vary=0.06)
    for x_b in (0.2, 2.5, 5.0, 7.25):
        r.fill("#2c3138", r.box(x_b, 0, x_b + 0.18, 4.80))
    r.shade(op.ramp(r.Y, 3.8, 4.8), "#18181c", 0.4)

    r = p["pipe"] = ot.strip(s, "insulated steam pipe", 4.0, 1.8, 30)
    r.fill("#cfc6b4")
    r.mottle(0.8, 0.4, 0.08)
    for k in range(4):
        r.fill("#484f56", r.box(1.0 * k, 0, 1.0 * k + 0.08, 1.8))                 # steel lagging straps
    r.shade(1 - op.ramp(r.Y, 0.0, 0.45), "#6e6656", 0.38)

    # Green machinery-enamel steam turbine generator
    r = p["turbine"] = ot.block(s, "steam turbine", 7.40, 1.80, 36)
    r.fill("#2e5c4b")
    r.mottle(0.7, 0.5, 0.10, warm=False)
    r.raised(0.25, 0.18, 3.50, 1.62, 0.06, lit="#48826d", dark="#18382c")
    r.raised(3.85, 0.24, 7.15, 1.56, 0.06, lit="#48826d", dark="#18382c")
    for k in range(9):
        rx = 0.48 + 0.33 * k
        r.shade(r.box(rx, 0.30, rx + 0.10, 1.50), "#153026", 0.5)
    r.fill(oc.BRASS, r.box(5.1, 0.85, 5.7, 1.15) + r.oval(3.68, 1.10, 0.18, 0.18))
    p["turbine top"] = oc.small(s, "turbine green", "#2e5c4b", 0.1)

    # Engineer's control switchboard console with dials & pilot lights
    r = p["panel"] = ot.block(s, "control switchboard", 5.20, 2.30, 40)
    r.fill("#56606a")
    r.mottle(0.5, 0.5, 0.08, warm=False)
    for k in range(4):
        u0, u1 = 0.16 + 1.24 * k, 1.32 + 1.24 * k
        r.raised(u0, 0.14, u1, 2.16, 0.04, sunk=True, lit="#74808c", dark="#2c3238")
        for gx in (u0 + 0.34, u0 + 0.82):
            r.fill("#e4ecef", r.oval(gx, 1.66, 0.18, 0.18))
            r.fill("#1d2226", r.line(gx, 1.66, gx + 0.10, 1.75, 0.025))
            r.fill("#e4ecef", r.oval(gx, 1.18, 0.14, 0.14))
            r.fill("#1d2226", r.line(gx, 1.18, gx - 0.08, 1.25, 0.022))
        pilot = "#44d468" if k < 3 else "#f0a830"
        r.fill(pilot, r.oval((u0 + u1) / 2, 1.96, 0.06, 0.06))
        op.glows(r, (u0 + u1) / 2 - 0.06, 1.90, (u0 + u1) / 2 + 0.06, 2.02)
        for sx_i in (u0 + 0.28, u0 + 0.58, u0 + 0.88):
            r.fill("#1e2226", r.box(sx_i - 0.05, 0.58, sx_i + 0.05, 0.82))
    p["panel back"] = oc.small(s, "switchboard steel", "#4e5760", 0.1)

    r = p["coal"] = ot.block(s, "anthracite coal", 2.4, 2.4, 30)
    r.fill("#1b1d20")
    r.mottle(0.18, 0.18, 0.24, warm=False)
    r.light(r.noise(0.12, 0.12) > 0.72, "#4a5058", 0.35)
    return p


def outside(t, p, far):
    # South Station Street facade (+Z = 19.50)
    t.face("south", W, -5.20, 0.0, TOP, S, p["south w"], whole=True)
    s_mid_hole = () if far else [(0.0, 2.40, FL, FL + 2.60)]
    t.wall("south", S, -5.20, 5.20, 0.0, TOP, p["south mid"], s_mid_hole)
    s_east_hole = () if far else [(18.00, 4.20, FL, FL + 4.00)]
    t.wall("south", S, 5.20, E, 0.0, TOP, p["south e"], s_east_hole)
    t.face("south", -4.75, 4.75, 2.88, 3.73, S + 0.06, p["tablet"], whole=True, ground=False)

    # North Coal Yard facade (-Z = -19.50)
    ne_hole = () if far else [(12.00, 4.40, FL, FL + 4.20)]
    nw_hole = () if far else [(-12.00, 4.40, FL, FL + 4.20)]
    nm_hole = () if far else [(0.0, 1.80, FL, FL + 2.40)]
    t.wall("north", N, 5.20, E, 0.0, TOP, p["north r"], ne_hole)
    t.wall("north", N, -5.20, 5.20, 0.0, TOP, p["north mid"], nm_hole)
    t.wall("north", N, W, -5.20, 0.0, TOP, p["north l"], nw_hole)

    # West & East end walls
    t.face("west", N, S, 0.0, TOP, W, p["end w"], whole=True)
    t.face("east", N, S, 0.0, TOP, E, p["end e"], whole=True)

    # Parapet & roof deck + glazed clerestory monitor
    if far:
        t.flat_up(W, E, N, S, TOP, p["roof"])
    else:
        oc.parapet(t, W, E, N, S, T, 0.14, 11.75, TOP + 0.24, p["roof"], p["lime"])
        oc.ring(t, p["lime"], W, E, N, S, TOP, TOP + 0.24, 0.14, under=None, top=False)

    t.box((0.0, 13.70, 0.0), (42.00, 4.20, 12.00), p["monitor"],
          sides="SNEWU" if far else "SNEW", per={"E": p["monitor end"], "W": p["monitor end"], "U": p["roof"]})
    if not far:
        t.box((0.0, 15.88, 0.0), (42.60, 0.28, 12.60), p["lime"], sides="SNEWU", per={"U": p["roof"]})

    # Iconic stepped/tapered NW brick smokestack (x = -23.0, z = -13.0, top 36.30 m)
    if far:
        t.box((SX, 17.30, SZ), (4.40, 9.40, 4.40), p["stack"], sides="SNEWU")
        t.box((SX, 27.38, SZ), (3.65, 10.75, 3.65), p["stack"], sides="SNEWU")
        t.box((SX, 34.52, SZ), (3.35, 3.55, 3.35), p["stack crown"], sides="SNEWU", per={"U": p["stack top"]})
        return

    t.box((SX, 12.88, SZ), (5.20, 2.25, 5.20), p["stack"], sides="SNEWU")
    t.box((SX, 18.00, SZ), (4.40, 8.00, 4.40), p["stack"], sides="SNEWU")
    t.box((SX, 25.50, SZ), (3.80, 7.00, 3.80), p["stack"], sides="SNEWU")
    t.box((SX, 30.88, SZ), (3.40, 3.75, 3.40), p["stack"], sides="SNEW")
    t.box((SX, 34.52, SZ), (3.40, 3.55, 3.40), p["stack crown"], sides="SNEWU", per={"U": p["stack top"]})

    # Doorway & service bay reveals
    for mid, wide, high in ((0.0, 2.40, 2.60), (18.00, 4.20, 4.00)):
        cv.reveals(t, p["under"], "x", S - T, S, mid, wide, FL, high)
    for mid, wide, high in ((-12.00, 4.40, 4.20), (0.0, 1.80, 2.40), (12.00, 4.40, 4.20)):
        cv.reveals(t, p["under"], "x", N, N + T, mid, wide, FL, high)


def inside(t, p):
    w_in, e_in, n_in, s_in = W + T, E - T, N + T, S - T

    # Heavy concrete industrial floor & trussed ceiling with warm high-bay lamps
    t.flat_up(w_in, e_in, n_in, s_in, FL + 0.015, p["floor"])
    t.flat_up(w_in, e_in, n_in, s_in, CEIL_Y, p["ceiling"], down=True)

    # Inner boiler-hall walls with their five open doorways and truck/hopper bays
    t.wall("north", s_in, w_in, e_in, FL, CEIL_Y, p["in wall"],
           [(0.0, 2.40, FL, FL + 2.60), (18.00, 4.20, FL, FL + 4.00)], Y0=FL)
    t.wall("south", n_in, w_in, e_in, FL, CEIL_Y, p["in wall"],
           [(-12.00, 4.40, FL, FL + 4.20), (0.0, 1.80, FL, FL + 2.40), (12.00, 4.40, FL, FL + 4.20)], Y0=FL)
    t.wall("east", w_in, n_in, s_in, FL, CEIL_Y, p["in wall"], Y0=FL)
    t.wall("west", e_in, n_in, s_in, FL, CEIL_Y, p["in wall"], Y0=FL)

    # Swung-in personnel doors & rolled-up overhead steel bay shutters
    for ds in (-1, 1):
        t.box((ds * 1.14, FL + 1.28, S - T - 0.54), (0.07, 2.52, 1.02), p["steel door"], sides="EW")
        t.box((ds * 0.84, FL + 1.18, N + T + 0.46), (0.06, 2.32, 0.88), p["steel door"], sides="EW")
    t.box((18.00, FL + 3.80, S - T - 0.18), (4.20, 0.42, 0.30), p["steel door"], sides="NEWD")
    for bx in (-12.00, 12.00):
        t.box((bx, FL + 4.00, N + T + 0.18), (4.40, 0.42, 0.30), p["steel door"], sides="SEWD")

    # NW smokestack masonry base rising inside the hall
    t.box((SX, (FL + CEIL_Y) / 2, SZ), (5.20, CEIL_Y - FL, 5.20), p["stack"], sides="SNEW")

    # Three massive coal-fired boilers + insulated steam drums + uptakes + 54 m overhead steam header
    for cx, cz in ((-18.50, -3.50), (-6.50, -7.50), (22.50, -7.50)):
        t.box((cx, FL + 2.40, cz), (6.20, 4.80, 7.60), p["boiler"], sides="SNEWU",
              per={"E": p["boiler side"], "W": p["boiler side"], "U": p["panel back"]})
        t.box((cx, FL + 5.60, cz), (2.40, 1.80, 6.80), p["pipe"], sides="SNEWU")
        t.box((cx, FL + 7.60, cz - 1.60), (1.40, 2.60, 1.40), p["panel back"], sides="SNEW")
    t.box((0.0, 7.40, -1.50), (54.00, 0.72, 0.72), p["pipe"], sides="SNEWUD")

    # Green steam-turbine generator on concrete plinth (-18.50, 9.50)
    t.box((-18.50, FL + 0.45, 9.50), (8.20, 0.90, 4.20), p["floor"], sides="SNEWU")
    t.box((-18.50, FL + 1.80, 9.50), (7.40, 1.80, 2.80), p["turbine"], sides="SNEWU",
          per={"U": p["turbine top"], "E": p["turbine top"], "W": p["turbine top"]})

    # Engineer's control switchboard console (-7.80, 13.20) & NW anthracite coal bunker (-16.20, -15.20)
    t.box((-7.80, FL + 1.15, 13.20), (5.20, 2.30, 1.05), p["panel back"], sides="SNEWU",
          per={"N": p["panel"], "S": p["panel"]})
    t.box((-16.20, FL + 0.80, -15.20), (2.40, 1.60, 3.20), p["coal"], sides="SNEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_heating_plant", {"": {"seed": 107}}, paint, model,
         "Oxgate University's Central Steam and Heating Plant, painted: weathered industrial collegiate brick with "
         "pilasters, tall multi-pane steel-sash factory windows, blank Station Street tablet, glazed rooftop monitor, "
         "tapered 36-meter NW brick smokestack with limestone collar, and walkable concrete boiler and turbine hall.")
