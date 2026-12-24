"""Oxgate's locomotive engine house, painted: brick, green stall doors, factory sash and soot are pictures.

Run with:  python3 art/build.py oxgate_engine_house_painted
Today's shape and solid (art/oxgate_engine_house.py): two stalls stand open over their inspection pits, the third is
shut. The hostler has chalked the engine numbers on the wall, left his coat on a peg and filled the sand tower.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

HX0, HX1, HZ0, HZ1, WT = -10.8, 7.2, -7.2, 6.8, 0.42
FY, ROOF, PAR = 0.04, 7.2, 7.65
BRICK, DARK, LIME, GREEN, STEEL, YELLOW = "#863e32", "#612b22", "#c9c3b6", "#234031", "#2e333a", "#d8a422"
STALLS = (-7.8, -1.8, 4.2)
HOLES = [(x, 4.2, FY, 5.34) for x in STALLS]
BACK = [(-0.5, 1.2, FY, 2.3)]
FX, FZ = -11.1, -7.4                              # the floor slab's corner: 22.6 x 16 m


def brick(r, inside=False):
    if inside:
        r.fill("#9a5a48")
        ow.brickband(r, 0.0, r.mh, "#94584a")
        r.fill("#cfc6ae", r.box(0, 0, r.mw, 1.5), 0.85)                            # whitewash to shoulder height
        r.shade(r.box(0, 0, r.mw, 1.5) * r.noise(1.5, 0.7), "#4a3c2c", 0.45)
        r.shade(op.ramp(r.Y, 3.5, 7.1), "#141010", 0.6)
    else:
        ow.brickband(r, 0.45, r.mh, BRICK)
        ow.concrete(r, 0.0, 0.45)


def pier(r, x, y1):
    r.shade(r.box(x + 0.28, 0, x + 0.5, y1), "#1c0c08", 0.5)
    ow.brickband_at = None
    r.fill(DARK, r.box(x - 0.28, 0.45, x + 0.28, y1), 0.8)
    r.light(r.box(x - 0.28, 0, x - 0.2, y1), "#ffc9a0", 0.35)


def sash(r, x, y0, y1, w, cols, rows, inside=False, lit=True):
    r.fill(LIME, r.box(x - w / 2 - 0.14, y0 - 0.14, x + w / 2 + 0.14, y1 + 0.18))
    ow.factory_window(r, x - w / 2, y0, x + w / 2, y1, cols, rows, lit=lit and not inside, day=inside)


def leaf(r, x0, x1, h=5.2):
    """One green stall door: boarded below, small panes above."""
    r.fill(GREEN, r.box(x0, 0, x1, h))
    for x in np.arange(x0 + 0.2, x1 - 0.1, 0.22):
        r.shade(r.box(x, 0.15, x + 0.025, 2.6), "#08140c", 0.6)
    op.pane(r, x0 + 0.16, 2.95, x1 - 0.16, h - 0.2, seed_x=x0)
    for k in range(1, 4):
        x = x0 + (x1 - x0) * k / 4
        r.fill(GREEN, r.box(x - 0.035, 2.9, x + 0.035, h))
    r.fill(GREEN, r.box(x0, 3.96, x1, 4.08))
    for y in (0.25, 1.35, 2.45):
        r.fill("#1c1f22", r.box(x0, y, x0 + (x1 - x0) * 0.75, y + 0.09))
    r.fill("#1c2a22", r.line(x0 + 0.1, 0.35, x1 - 0.1, 2.45, 0.1))
    r.shade(r.box(x0, 0, x1, 0.8) * r.noise(0.5, 0.3), "#5a4a30", 0.6)
    r.drip((x0 + x1) / 2, 2.9, 1.6, 0.2, "#7a8a70", 0.4)


def paint(s, st):
    p = {}
    w, h = HX1 - HX0, PAR
    p["front"] = r = ot.block(s, "front", w, h, wide=760)
    brick(r)
    for x in (-10.55, -4.8, 1.2, 6.95):
        pier(r, x - HX0, h)
    for x in STALLS:
        a = x - HX0
        r.fill(LIME, r.box(a - 2.34, 5.33, a + 2.34, 5.63))
        r.fill(LIME, r.box(a - 0.21, 5.3, a + 0.21, 5.74))
        sash(r, a, 5.86, 6.72, 3.8, 5, 2)
        r.shade(r.oval(a, 5.7, 2.4, 1.8, 0.8), "#1a1210", 0.35)                    # smoke off the stacks inside
    cv.grime(r, 9, 1.0, 0.3)
    p["rear"] = r = ot.block(s, "rear", w, h, wide=760)
    brick(r)
    u = lambda x: HX1 - x
    for x in (-10.55, -4.8, 1.2, 6.95):
        pier(r, u(x), h)
    for x in (-7.8, 4.2):
        sash(r, u(x), 1.45, 5.65, 3.2, 4, 5, lit=x > 0)
    sash(r, u(-1.8), 3.1, 5.65, 3.2, 4, 3)
    r.fill(LIME, r.box(u(-0.5) - 0.78, 2.3, u(-0.5) + 0.78, 2.54))
    r.fill(GREEN, r.box(u(-1.68) - 0.55, 0.05, u(-1.68) + 0.55, 2.27))
    r.raised(u(-1.68) - 0.4, 0.3, u(-1.68) + 0.4, 1.1, 0.06)
    r.fill("#c8b060", r.oval(u(-1.68) - 0.36, 1.2, 0.06, 0.06))
    ot.foot(r, 0.3)
    p["west"] = r = ot.block(s, "west", HZ1 - HZ0, h, wide=620)
    brick(r)
    for z in (-6.95, -3.55, -0.2, 3.15, 6.55):
        pier(r, z - HZ0, h)
    for z in (-5.25, -1.88, 1.48, 4.85):
        sash(r, z - HZ0, 1.45, 5.65, 2.2, 3, 5, lit=z != 1.48)
    ot.foot(r, 0.3)
    p["east"] = r = ot.block(s, "east", HZ1 - HZ0, h, wide=320)
    brick(r)
    for z in (-6.95, 6.55):
        pier(r, HZ1 - z, h)
    r.drip(5.0, h, 4.0, 1.0, "#2c1a14", 0.4)
    ot.foot(r, 0.3)
    p["front in"] = r = ot.block(s, "front inside", w, ROOF, wide=360)
    brick(r, True)
    for x in STALLS:
        sash(r, HX1 - x, 5.86, 6.72, 3.8, 5, 2, inside=True)
    p["rear in"] = r = ot.block(s, "rear inside", w, ROOF, wide=560)
    brick(r, True)
    for x in (-7.8, 4.2):
        sash(r, x - HX0, 1.45, 5.65, 3.2, 4, 5, inside=True)
    sash(r, -1.8 - HX0, 3.1, 5.65, 3.2, 4, 3, inside=True)
    r.fill("#23282a", r.box(10.6, 1.0, 13.2, 2.6))                                # the engine board, numbers in chalk
    for j in range(4):
        for i in range(int(r.rng.integers(5, 11))):
            r.fill("#dcdccc", r.line(10.8 + 0.18 * i, 1.2 + 0.34 * j, 10.85 + 0.18 * i, 1.42 + 0.34 * j, 0.03), 0.85)
    r.fill("#5a4430", r.box(6.0, 1.9, 7.6, 1.98))                                 # pegs, a coat, a cap, a lantern
    r.fill("#3a4a62", r.poly([(6.15, 0.75), (6.85, 0.75), (6.75, 1.9), (6.3, 1.9)]))
    r.fill("#7a2c24", r.oval(7.3, 1.9, 0.22, 0.16))
    p["west in"] = r = ot.block(s, "west inside", HZ1 - HZ0, ROOF, wide=420)
    brick(r, True)
    for z in (-5.25, -1.88, 1.48, 4.85):
        sash(r, z - HZ0, 1.45, 5.65, 2.2, 3, 5, inside=True)
    r.fill("#6a5238", r.box(3.6, 1.05, 7.2, 1.35))                                # tools over the bench
    for k, x in enumerate(np.arange(3.9, 7.0, 0.42)):
        r.fill("#9aa2a8", r.line(x, 1.1, x + 0.05, 1.32 + 0.1 * (k % 3), 0.05))
    p["east in"] = r = ot.block(s, "east inside", HZ1 - HZ0, ROOF, wide=360)
    brick(r, True)
    for x in (3.0, 3.9, 4.8):
        r.fill("#3a3e42", r.oval(x, 2.3, 0.38, 0.38))
        r.fill("#9a5a48", r.oval(x, 2.3, 0.22, 0.22))
    r.fill("#c9b890", r.box(8.0, 1.6, 9.2, 2.5))
    for y in np.arange(1.75, 2.4, 0.16):
        r.shade(r.box(8.1, y, 9.1, y + 0.04), "#2a2c30", 0.6)
    p["jamb"] = r = ot.strip(s, "jamb", 3.0, 0.42, 80)
    brick(r)
    p["lime"] = ot.flat(s, "limestone", LIME, 0.14)
    p["ped"] = r = ot.block(s, "pediment", 7.4, 0.99, 90)
    ow.brickband(r, 0.0, 0.99, BRICK)
    r.fill(LIME, r.box(0.88, 0.0, 6.52, 0.72))
    r.fill("#efeae0", r.box(1.0, 0.07, 6.4, 0.64))
    r.raised(1.0, 0.07, 6.4, 0.64, 0.04, sunk=True)
    r.mottle(1.5, 0.3, 0.08)
    p["pedb"] = r = ot.strip(s, "pediment back", 7.4, 0.99, 30)
    ow.brickband(r, 0.0, 0.99, DARK)
    p["shut"] = r = ot.block(s, "shut doors", 4.2, 5.3, 52)
    leaf(r, 0.0, 2.09)
    leaf(r, 2.11, 4.2)
    r.fill("#1c1f22", r.box(1.95, 1.5, 2.25, 1.75))
    p["shut in"] = r = ot.block(s, "shut doors inside", 4.2, 5.3, 28)
    leaf(r, 0.0, 2.09)
    leaf(r, 2.11, 4.2)
    r.shade(r.box(0, 0, 4.2, 5.3), "#101010", 0.25)
    p["leaf"] = r = ot.block(s, "open leaf", 2.02, 5.2, 50)
    leaf(r, 0.0, 2.02)
    p["tar"] = r = ot.block(s, "roof", w, HZ1 - HZ0, 16)
    op.tar(r)
    for x in STALLS:
        r.shade(r.oval(x - HX0, HZ1 - 3.45, 2.4, 2.4, 0.9), "#08080a", 0.55)
    p["monitor"] = r = ot.strip(s, "monitor side", 14.4, 1.42, 60)
    r.fill("#2e333a")
    for k in range(7):
        x = 0.3 + 2.0 * k
        op.pane(r, x, 0.2, x + 1.75, 1.22, seed_x=x, lights=k % 3 == 0)
        r.fill("#2e333a", r.box(x + 0.85, 0.2, x + 0.91, 1.22))
    r.drip(3.0, 0.2, 0.2, 0.6, ow.RUSTY, 0.6)
    p["monitor end"] = r = ot.block(s, "monitor end", 4.6, 1.42, 40)
    ow.steelwork(r, "#3a4048")
    p["monitor top"] = r = ot.block(s, "monitor roof", 14.9, 5.1, 24)
    r.fill("#373d45")
    for x in np.arange(0.3, 14.9, 0.9):
        r.shade(r.box(x, 0, x + 0.12, 5.1), "#10141a", 0.5)
    r.mottle(2.0, 2.0, 0.2)
    p["under"] = r = ot.block(s, "ceiling", w, HZ1 - HZ0, 18)
    r.fill("#4a4640")
    for y in np.arange(0.6, r.mh, 1.6):
        r.fill("#2a2c30", r.box(0, y, r.mw, y + 0.22))
    for x in (6.0, 12.0):
        r.fill("#2a2c30", r.box(x - 0.15, 0, x + 0.15, r.mh))
    for x in STALLS:
        r.shade(r.oval(x - HX0, r.mh * 0.75, 2.6, 3.0, 0.9), "#08080a", 0.6)
    p["iron"] = r = ot.strip(s, "black iron", 4.0, 2.6, 30)
    r.fill("#2e333a")
    r.mottle(0.5, 0.8, 0.2)
    r.drip(1.0, 2.6, 2.0, 0.2, ow.RUSTY, 0.55)
    r.drip(2.7, 1.8, 1.4, 0.15, ow.RUSTY, 0.45)
    p["rail"] = r = ot.strip(s, "rail head", 6.0, 0.09, 100)
    r.fill("#8b949e")
    r.light(r.box(0, 0.04, 6, 0.06), alpha=0.6)
    r.mottle(0.8, 0.05, 0.3)
    p["floor"] = r = ot.block(s, "floor", 22.6, 16.0, wide=640)
    r.fill("#86837a")
    r.mottle(2.5, 2.5, 0.16)
    r.mottle(0.4, 0.4, 0.08)
    for x in np.arange(3.0, 22.6, 3.0):
        r.shade(r.box(x, 0, x + 0.04, 16), "#34302a", 0.5)
    far_v = lambda z: 16.0 - (z - FZ)                                             # the slab's north edge is the picture's top
    for x in STALLS:
        a = x - FX
        for tz in (7.05, 7.5, 7.95, 8.4):
            r.fill("#4a3828", r.box(a - 1.2, far_v(tz) - 0.1, a + 1.2, far_v(tz) + 0.1))
        r.shade(r.box(a - 0.82, far_v(8.55), a + 0.82, far_v(-6.45)), "#2a2018", 0.3)
        if x < 1.0:
            r.fill("#1f1e1e", r.box(a - 0.58, far_v(4.9), a + 0.58, far_v(-5.7)))
            for k in range(20):
                r.fill("#3a3836", r.box(a - 0.5, far_v(4.7) + 0.5 * k, a + 0.5, far_v(4.7) + 0.5 * k + 0.06))
            for d in (-1.05, 1.05):
                r.fill(YELLOW, r.box(a + d - 0.06, far_v(4.9), a + d + 0.06, far_v(-5.7)))
        for _ in range(7):
            r.shade(r.oval(a + float(r.rng.uniform(-1, 1)), float(r.rng.uniform(1, 13)), float(r.rng.uniform(0.2, 0.6)), float(r.rng.uniform(0.3, 0.9)), 0.3), "#14100c", 0.45)
    p["column"] = r = ot.block(s, "column", 1.2, 7.0, 36)
    r.fill("#3a4048")
    r.fill(YELLOW, r.box(0, 0, 1.2, 1.1))
    r.fill("#1f1e1e", r.box(0, 0, 1.2, 1.1) * (((r.Y + r.X) % 0.4) < 0.2))
    for y in np.arange(1.4, 7, 0.5):
        r.fill("#70787f", r.box(0.1, y, 0.16, y + 0.06))
    p["crane"] = r = ot.strip(s, "crane beam", 11.8, 0.42, 50)
    r.fill(YELLOW)
    r.fill("#8a6a14", r.box(0, 0, 11.8, 0.08))
    r.fill("#8a6a14", r.box(0, 0.34, 11.8, 0.42))
    r.mottle(1.0, 0.2, 0.2)
    p["bumper"] = r = ot.block(s, "wheel stop", 1.76, 0.96, 60)
    r.fill(YELLOW)
    r.fill("#1f1e1e", r.box(0, 0.6, 1.76, 0.96) * (((r.Y + r.X) % 0.5) < 0.25))
    r.fill("#2e333a", r.box(0.1, 0.38, 1.66, 0.58))
    r.mottle(0.4, 0.3, 0.2)
    p["lamp"] = r = ot.block(s, "lamp", 0.56, 0.56, 50)
    r.fill("#f9ebb4")
    op.glows(r, 0, 0, 0.56, 0.56)
    p["green"] = ot.flat(s, "green steel", GREEN, 0.16)
    p["wood"] = r = ot.strip(s, "timber", 4.2, 1.3, 40)
    r.fill("#694d34")
    for y in np.arange(0.3, 1.3, 0.32):
        r.shade(r.box(0, y, 4.2, y + 0.03), "#1c1006", 0.6)
    r.mottle(1.0, 0.2, 0.18)
    p["sand"] = ot.flat(s, "sand", "#cfb98c", 0.3)
    for name, c in (("drum red", "#9c3228"), ("drum blue", "#2b5278")):
        p[name] = r = ot.block(s, name, 0.58, 0.92, 60)
        r.fill(c)
        for y in (0.02, 0.3, 0.6, 0.86):
            r.light(r.box(0, y, 0.58, y + 0.04), alpha=0.45)
        r.light(r.box(0.1, 0, 0.18, 0.92), alpha=0.25)
        r.drip(0.38, 0.92, 0.6, 0.1, "#1c140c", 0.5)
    for name, wide, door in (("sand south", 4.0, True), ("sand north", 4.0, False), ("sand east", 6.0, False)):
        p[name] = r = ot.block(s, name, wide, 3.8, 52 if wide < 5 else 44)
        brick(r)
        if door:
            r.fill("#2e333a", r.box(1.12, 2.17, 2.88, 2.73))
            r.fill("#efeae0", r.box(1.2, 2.23, 2.8, 2.67))
        if wide > 5:
            sash(r, 3.0, 1.4, 3.05, 1.9, 3, 3)
        ot.foot(r, 0.35)
        r.drip(wide * 0.7, 3.8, 2.0, 0.5, "#cfb98c", 0.35)
    p["sand roof"] = r = ot.block(s, "sand roof", 3.9, 5.9, 20)
    op.tar(r)
    p["tank"] = r = ot.block(s, "sand tank", 8.5, 3.0, 52)
    r.fill("#8b949c")
    r.mottle(1.0, 1.0, 0.16)
    for x in np.arange(0, 8.5, 8.5 / 8):
        r.shade(r.box(x, 0, x + 0.05, 3), "#2a2e32", 0.5)
    for y in (0.65, 1.75, 2.8):
        r.fill("#2e333a", r.box(0, y, 8.5, y + 0.09))
        for x in (0.8, 3.1, 4.4, 7.0):
            r.drip(x + float(r.rng.uniform(0, 0.5)), y, float(r.rng.uniform(0.3, 0.9)), 0.1, ow.RUSTY, 0.6)
    for x in (1.6, 5.8):
        r.drip(x, 3.0, 2.6, 0.5, "#cfb98c", 0.55)
    p["ladder"] = r = ot.block(s, "ladder", 0.4, 8.6, 24)
    r.fill("#59626a")
    for y in np.arange(0.1, 8.5, 0.34):
        r.fill("#1f2226", r.box(0.07, y, 0.33, y + 0.24))
    p["conc"] = ot.flat(s, "footing", "#97948d", 0.2)
    return p


def part_floor(t, p, x0, x1, z0, z1):
    at = lambda x, z: (x - FX, 16.0 - (z - FZ))
    sh.shape(t, p["floor"], [(x0, FY + 0.001, z1), (x1, FY + 0.001, z1), (x1, FY + 0.001, z0), (x0, FY + 0.001, z0)],
             [at(x0, z1), at(x1, z1), at(x1, z0), at(x0, z0)], 0.86 if t.indoors else 1.0)


def tapered(t, r, cx, cz, half0, half1, y0, y1):
    sh.round_wall(t, r, cx, cz, half0 * 2 ** 0.5, y0, y1, 4, turn=np.pi / 4, top=half1 * 2 ** 0.5)


def thin_line(t, r, a, b, w):
    """A brace or a strut: one thin face, both ways, standing w high."""
    cv.thin(t, r, [(a[0], a[1], a[2]), (b[0], b[1], b[2]), (b[0], b[1] + w, b[2]), (a[0], a[1] + w, a[2])],
            [(0, 0), (min(3.9, r.mw), 0), (min(3.9, r.mw), 0.1), (0, 0.1)])


def hall(t, p, far):
    hole = [] if far else HOLES
    t.wall("south", HZ1, HX0, HX1, 0, PAR, p["front"], hole, Y0=0)
    t.wall("north", HZ0, HX0, HX1, 0, PAR, p["rear"], [] if far else BACK, Y0=0)
    t.face("west", HZ0, HZ1, 0, PAR, HX0, p["west"], whole=True)
    t.face("east", HZ0, HZ1, 0, PAR, HX1, p["east"], whole=True)
    t.flat_up(HX0, HX1, HZ0, HZ1, ROOF + 0.13, p["tar"], whole=True)
    t.face("south", -5.5, 1.9, PAR, 8.64, HZ1, p["ped"], whole=True, ground=False)
    t.face("north", -5.5, 1.9, PAR, 8.64, HZ1 - WT, p["pedb"], ground=False)
    for x, mid in (("monitor", -1.8),):
        t.box((mid, 8.02, -1.6), (14.4, 1.42, 4.6), p["monitor"], sides="SNEW", per={"E": p["monitor end"], "W": p["monitor end"]})
    if far:
        t.flat_up(-9.25, 5.65, -4.15, 0.95, 8.89, p["monitor top"], whole=True)
    else:
        t.box((-1.8, 8.8, -1.6), (14.9, 0.18, 5.1), p["iron"], sides="SNEWUD", per={"U": p["monitor top"]})
    for x in STALLS:                                                            # the smoke jacks
        if far:
            tapered(t, p["iron"], x, 3.45, 0.59, 0.31, ROOF, 10.2)
            tapered(t, p["iron"], x, 3.45, 0.78, 0.16, 10.26, 10.62)
            continue
        t.box((x, ROOF + 0.12, 3.45), (1.46, 0.24, 1.46), p["iron"], sides="SNEWU")
        tapered(t, p["iron"], x, 3.45, 0.59, 0.31, ROOF + 0.18, ROOF + 2.72)
        tapered(t, p["iron"], x, 3.45, 0.78, 0.16, ROOF + 3.06, ROOF + 3.42)
        t.flat_up(x - 0.78, x + 0.78, 2.67, 4.23, ROOF + 3.06, p["iron"], down=True, whole=True)
        t.flat_up(x - 0.16, x + 0.16, 3.29, 3.61, ROOF + 3.42, p["iron"], whole=True)
        for dx in (-0.3, 0.3):
            thin_line(t, p["iron"], (x + dx - 0.03, ROOF + 2.72, 3.45), (x + dx + 0.03, ROOF + 2.72, 3.45), 0.36)
    if far:
        for x in STALLS:                                                        # from far off the doors are all shut
            t.face("south", x - 2.1, x + 2.1, FY, 5.34, HZ1 + 0.03, p["shut"], whole=True, ground=False)
        return
    for z, d in ((HZ1 - WT / 2, 1), (HZ0 + WT / 2, -1)):
        t.box((-1.8, PAR + 0.08, z), (18.24, 0.16, WT + 0.14), p["lime"], sides="SNEWU")
        t.face("north" if d > 0 else "south", HX0, HX1, ROOF, PAR, z - d * WT / 2, p["jamb"], ground=False)
    for x, d in ((HX0 + WT / 2, -1), (HX1 - WT / 2, 1)):
        t.box((x, PAR + 0.08, -0.2), (WT + 0.14, 0.16, 13.2), p["lime"], sides="EWU")
        t.face("east" if d < 0 else "west", HZ0, HZ1, ROOF, PAR, x - d * WT / 2, p["jamb"], ground=False)
    t.box((-1.8, 8.56, HZ1 - WT / 2), (7.64, 0.16, WT + 0.14), p["lime"], sides="SNEWU")
    for way, x in (("east", 1.9), ("west", -5.5)):
        t.face(way, HZ1 - WT, HZ1, PAR, 8.48, x, p["jamb"], ground=False)
    cv.reveals(t, "south", HZ1, WT, HOLES, p["jamb"])
    cv.reveals(t, "north", HZ0, WT, BACK, p["jamb"])
    t.face("south", 2.1, 6.3, FY, 5.34, HZ1 - 0.09, p["shut"], whole=True, ground=False)
    for sx in STALLS[:2]:                                                       # the leaves swung out, as the solid has them
        for hinge, deg in ((sx - 2.08, 106.0), (sx + 2.08, 74.0)):
            a = np.radians(deg)
            x1, z1 = hinge + 2.02 * np.cos(a), HZ1 + 0.04 + 2.02 * np.sin(a)
            cv.thin(t, p["leaf"], [(hinge, 0.06, HZ1 + 0.04), (x1, 0.06, z1), (x1, 5.26, z1), (hinge, 5.26, HZ1 + 0.04)],
                    [(0, 0), (2.02, 0), (2.02, 5.2), (0, 5.2)])
    part_floor(t, p, FX, 11.5, HZ1, 8.6)
    part_floor(t, p, FX, 11.5, FZ, HZ0)
    part_floor(t, p, FX, HX0, HZ0, HZ1)
    part_floor(t, p, HX1, 11.5, HZ0, HZ1)
    for sx in STALLS:
        for rx in (-0.72, 0.72):
            t.box((sx + rx, 0.08, 1.05), (0.09, 0.09, 15.0), p["rail"], sides="EWUS")


def sandhouse(t, p, far):
    t.face("south", 7.2, 11.2, 0, 3.84, 0.2, p["sand south"], whole=True)
    t.face("north", 7.2, 11.2, 0, 3.84, -5.8, p["sand north"], whole=True)
    t.face("east", -5.8, 0.2, 0, 3.84, 11.2, p["sand east"], whole=True)
    t.flat_up(7.2, 11.2, -5.8, 0.2, 3.94, p["sand roof"], whole=True)
    if far:
        return
    t.box((9.2, 3.92, -2.8), (4.18, 0.16, 6.18), p["lime"], sides="SNE")
    tapered(t, p["iron"], 10.1, -4.2, 0.23, 0.17, 3.85, 5.65)
    t.flat_up(9.93, 10.27, -4.37, -4.03, 5.65, p["iron"], whole=True)
    t.box((9.2, 0.68, -6.55), (3.6, 1.28, 1.4), p["wood"], sides="SNEWU", per={"U": p["sand"]})


def tower(t, p, far):
    cx, cz, off = 9.2, 2.85, 0.96
    if far:
        for way, z in (("south", cz + off), ("north", cz - off)):
            for dx in (-off, off):
                t.face(way, cx + dx - 0.1, cx + dx + 0.1, 0, 5.8, z, p["iron"])
        sh.round_wall(t, p["tank"], cx, cz, 1.45, 4.9, 8.85, 4, turn=np.pi / 4)
        tapered(t, p["iron"], cx, cz, 1.05, 0.14, 8.85, 9.85)
        return
    for sx in (-off, off):
        for sz in (-off, off):
            t.box((cx + sx, 0.22, cz + sz), (0.44, 0.44, 0.44), p["conc"], sides="SNEWU")
            t.box((cx + sx, 3.05, cz + sz), (0.16, 5.55, 0.16), p["iron"], sides="SNEW")
    corner = ((-off, off), (off, off), (off, -off), (-off, -off))
    for i in range(4):
        (ax, az), (bx, bz) = corner[i], corner[(i + 1) % 4]
        a, b = (cx + ax, cz + az), (cx + bx, cz + bz)
        for y in (2.8, 5.6):
            thin_line(t, p["iron"], (a[0], y, a[1]), (b[0], y, b[1]), 0.12)
        thin_line(t, p["iron"], (a[0], 0.44, a[1]), (b[0], 2.8, b[1]), 0.07)
        thin_line(t, p["iron"], (b[0], 2.9, b[1]), (a[0], 5.6, a[1]), 0.07)
    turn = np.pi / 8
    sh.round_wall(t, p["iron"], cx, cz, 0.32, 4.65, 5.85, 8, turn=turn, top=1.38)
    sh.round_wall(t, p["tank"], cx, cz, 1.38, 5.85, 8.85, 8, turn=turn)
    sh.round_wall(t, p["iron"], cx, cz, 1.48, 8.85, 9.85, 8, turn=turn, top=0.18)
    sh.cap(t, p["iron"], cx, cz, 0.18, 9.85, 8, turn=turn)
    sh.cap(t, p["iron"], cx, cz, 1.48, 8.85, 8, turn=turn, down=True)
    cv.thin(t, p["ladder"], [(cx + off + 0.5, 0.15, cz + 0.2), (cx + off + 0.5, 0.15, cz - 0.2), (cx + off + 0.5, 8.75, cz - 0.2), (cx + off + 0.5, 8.75, cz + 0.2)],
            [(0, 0), (0.4, 0), (0.4, 8.6), (0, 8.6)])
    sh.beam(t, p["iron"], (cx, 4.85, cz + 0.2), (cx, 3.85, cz + 2.35), 0.14, 0.14, ends=True)
    thin_line(t, p["iron"], (cx, 7.4, cz + 1.15), (cx, 4.05, cz + 2.15), 0.04)
    t.box((cx, 4.25, cz + 1.85), (0.28, 0.28, 0.28), p["bumper"], sides="SNEWUD")
    sh.beam(t, p["iron"], (9.2, 3.2, 0.2), (9.2, 7.6, 1.75), 0.14, 0.14)


def inside(t, p):
    a, b, c, d = HX0 + WT, HX1 - WT, HZ0 + WT, HZ1 - WT
    part_floor(t, p, HX0, HX1, HZ0, HZ1)
    t.wall("north", d, a, b, FY, ROOF - 0.13, p["front in"], HOLES, Y0=0)
    t.wall("south", c, a, b, FY, ROOF - 0.13, p["rear in"], BACK, Y0=0)
    t.face("east", c, d, FY, ROOF - 0.13, a, p["west in"], whole=True)
    t.face("west", c, d, FY, ROOF - 0.13, b, p["east in"], whole=True)
    t.flat_up(a, b, c, d, ROOF - 0.13, p["under"], down=True, whole=True)
    t.face("north", 2.1, 6.3, FY, 5.34, HZ1 - 0.23, p["shut in"], whole=True, ground=False)
    for x in (-4.8, 1.2):
        for z in (-3.2, 2.6):
            t.box((x, 3.55, z), (0.28, 7.04, 0.28), p["column"], sides="SNEW")
    t.box((-4.8, 5.95, 0.6), (11.8, 0.42, 0.34), p["crane"], sides="SNEWUD")
    t.box((-4.8, 5.64, 0.6), (0.72, 0.36, 0.56), p["iron"], sides="SNEWD")
    thin_line(t, p["iron"], (-4.82, 3.6, 0.6), (-4.78, 3.6, 0.6), 1.9)           # the chain hoist and its hook
    t.box((-4.8, 3.52, 0.6), (0.22, 0.2, 0.14), p["bumper"], sides="SNEWUD")
    for sx in STALLS[:2]:
        t.box((sx, 0.52, -6.1), (1.76, 0.96, 0.36), p["bumper"], sides="SNEWU")
        for z in (-2.5, 2.8):
            thin_line(t, p["iron"], (sx - 0.03, 6.38, z), (sx + 0.03, 6.38, z), 0.69)
            t.box((sx, 6.32, z), (0.56, 0.16, 0.56), p["green"], sides="SNEWU")
            t.flat_up(sx - 0.2, sx + 0.2, z - 0.2, z + 0.2, 6.23, p["lamp"], down=True, whole=True)
    t.box((-9.9, 0.88, -1.8), (0.9, 0.09, 4.2), p["wood"], sides="SNEWUD")
    for z in (-3.65, -1.8, 0.05):
        t.box((-9.9, 0.44, z), (0.76, 0.8, 0.1), p["iron"], sides="SNEW")
    for z, c_ in ((1.4, "drum red"), (2.15, "drum blue"), (2.9, "drum red")):
        t.box((-9.95, 0.5, z), (0.58, 0.92, 0.58), p[c_], sides="SNEWU")


def model(t, p, st, far):
    t.stretch = True
    hall(t, p, far)
    sandhouse(t, p, far)
    tower(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_engine_house", {"": {"seed": 1912}}, paint, model,
         "Oxgate's railroad engine house, painted: three brick stalls with green doors (two open over their inspection "
         "pits), the glazed monitor and three smoke jacks, the sand-drying shed and the sand tower, and the walkable shop "
         "with its yellow crane beam, lamps, bench and drums.")
