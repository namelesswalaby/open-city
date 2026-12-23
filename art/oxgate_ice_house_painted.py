"""Oxgate's ice house, painted: blind brick bays, the iron-strapped freezer door and the ice are pictures.

Run with:  python3 art/build.py oxgate_ice_house_painted
Today's shape and solid (art/oxgate_ice_house.py). The reefer cars were iced this morning: wet tracks on the dock, the
tongs and saws on their pegs, sawdust round the stacks and the iceman's count chalked by the door.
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

HX, HZ, DY, ZD, TOP, RIDGE, WT = 8.2, 5.0, 1.08, 7.6, 8.95, 11.45, 0.42
BRICK, DARK, STONE, TIMBER, STEEL = "#8c3d30", "#6d2e24", "#c5bfb0", "#6d5036", "#31363c"
DOOR = (0.0, 2.4, DY, DY + 2.5)
PF = (-7.85, -4.6, -1.65, 1.65, 4.6, 7.85)
PS = (-4.65, -1.6, 1.6, 4.65)


def wall(r, u, piers, bays, y0, h):
    """An elevation from the dock's height up: blind bays, the belt and cornice. u: metres along the wall to the picture."""
    ow.brickband(r, 0.0, r.mh, BRICK)
    for x in bays:
        a = u(x)
        r.fill(DARK, r.box(a - 1.05, y0 - DY, a + 1.05, y0 + h - DY), 0.75)
        r.shade(r.box(a - 1.05, y0 + h - 0.3 - DY, a + 1.05, y0 + h - DY), "#14060a", 0.55)
        r.fill(STONE, r.box(a - 1.12, y0 - 0.14 - DY, a + 1.12, y0 - DY))
        r.drip(a + float(r.rng.uniform(-0.6, 0.6)), y0 - 0.14 - DY, 1.6, 0.5, "#e4dccc", 0.25)
    r.fill(STONE, r.box(0, 4.34 - DY, r.mw, 4.5 - DY))
    r.shade(r.box(0, 4.16 - DY, r.mw, 4.34 - DY), "#2e1410", 0.5)
    r.shade(r.box(0, TOP - 0.55 - DY, r.mw, TOP - DY), "#2e1410", 0.45)
    cv.grime(r, 10, 1.6, 0.35)                                                  # meltwater and frost stain it low down


def paint(s, st):
    p = {}
    w, h = 2 * HX, TOP - DY
    p["front"] = r = ot.block(s, "front", w, h, wide=900)
    u = lambda x: x + HX
    wall(r, u, PF, (-6.22, -3.12, 3.12, 6.22), 4.4, 3.6)
    a = u(0)
    r.fill("#201812", r.box(a - 1.2, 0, a + 1.2, 2.5))
    for k in range(9):                                                          # the iceman's count beside the door
        r.fill("#e8e4d4", r.line(a - 2.3 + 0.1 * k + 0.08 * (k // 5), 1.25, a - 2.28 + 0.1 * k + 0.08 * (k // 5), 1.6, 0.03), 0.85)
    r.shade(r.box(a - 2.2, 0, a + 2.2, 0.7) * r.noise(0.6, 0.3), "#1c100c", 0.55)
    p["back"] = r = ot.block(s, "back", w, h, wide=640)
    wall(r, lambda x: HX - x, PF, (-6.22, -3.12, 3.12, 6.22), 4.4, 3.6)
    r.drip(12.0, 3.4, 3.0, 2.0, "#e4ece8", 0.3)
    p["side"] = r = ot.block(s, "side", 2 * HZ, h, wide=440)
    wall(r, lambda z: z + HZ, PS, (-3.12, 0.0, 3.12), 3.4, 4.4)
    p["pier"] = r = ot.block(s, "pier", 0.7, h, 48)
    ow.brickband(r, 0.0, h, BRICK)
    r.fill(DARK, r.box(0, 0, 0.7, 2.8), 0.5)
    r.fill(STONE, r.box(0, 2.72, 0.7, 2.86))
    r.fill(STONE, r.box(0, 4.34 - DY, 0.7, 4.5 - DY))
    r.shade(r.box(0, h - 0.5, 0.7, h), "#2e1410", 0.45)
    ot.foot(r, 0.35)
    p["gable"] = r = ot.block(s, "gable", 2 * HZ, RIDGE - TOP, 44)
    ow.brickband(r, 0.0, r.mh, BRICK)
    r.fill(STONE, r.oval(5.0, 1.0, 0.62, 0.62))
    r.fill("#1b1d1f", r.oval(5.0, 1.0, 0.48, 0.48))
    for k in range(5):
        r.fill("#565a5e", r.box(4.55, 0.65 + 0.16 * k, 5.45, 0.73 + 0.16 * k) * r.oval(5.0, 1.0, 0.48, 0.48))
    p["stone"] = r = ot.strip(s, "limestone", 8.0, 0.3, 60)
    r.fill(STONE)
    r.mottle(1.2, 0.2, 0.16)
    for x in np.arange(0, 8, 1.3):
        r.shade(r.box(x, 0, x + 0.03, 0.3), "#3a342c", 0.6)
    p["plinth"] = r = ot.strip(s, "plinth", 8.0, DY, 56)
    r.blocks(STONE, 1.3, 0.54, 0.025, "#8a8478", vary=0.08)
    r.shade(1 - op.ramp(r.Y, 0, 0.6), "#3a3428", 0.5)
    p["planks"] = r = ot.block(s, "dock planks", w, ZD - HZ, 48)
    r.fill(TIMBER)
    r.mottle(1.5, 0.6, 0.18)
    for x in np.arange(0, w, 0.28):
        r.shade(r.box(x, 0, x + 0.03, r.mh), "#1c1006", 0.65)
    r.shade(r.noise(1.8, 0.9) ** 3, "#1c2830", 0.6)                             # meltwater
    for y in (0.75, 1.35):
        r.shade(r.box(0, y, w, y + 0.07), "#1c2430", 0.35)
    p["timber"] = r = ot.strip(s, "heavy timber", 4.0, 0.3, 80)
    r.fill(TIMBER)
    r.mottle(1.0, 0.1, 0.22)
    for y in (0.1, 0.2):
        r.shade(r.box(0, y, 4, y + 0.012), "#140a02", 0.6)
    p["steel"] = ot.flat(s, "iron", STEEL, 0.18)
    p["under"] = r = ot.strip(s, "under dock", 4.0, DY, 40)
    r.fill("#1c1812")
    r.mottle(0.5, 0.3, 0.4)
    p["conc"] = ot.flat(s, "pier concrete", "#8e8c84", 0.22)
    p["canopy"] = r = ot.block(s, "tin roof", w + 0.2, ZD - HZ + 0.24, 40)
    r.fill("#6f777e")
    for x in np.arange(0, r.mw, 0.3):
        r.shade(r.box(x, 0, x + 0.1, r.mh), "#22282c", 0.35)
        r.light(r.box(x + 0.1, 0, x + 0.18, r.mh), alpha=0.25)
    for x in (1.4, 6.3, 9.1, 14.6):
        r.drip(x, r.mh, float(r.rng.uniform(1.2, 2.8)), 0.6, ow.RUSTY, 0.6)
    p["canopy under"] = r = ot.block(s, "tin underside", w + 0.2, ZD - HZ + 0.24, 28)
    r.fill("#4a5056")
    for x in np.arange(0, r.mw, 0.3):
        r.shade(r.box(x, 0, x + 0.1, r.mh), "#14181c", 0.4)
    for y in (0.3, 1.6, 2.8):
        r.fill("#4e3824", r.box(0, y, r.mw, y + 0.16))
    p["lamp"] = r = ot.block(s, "lamp", 0.36, 0.36, 60)
    r.fill("#f5e7b8")
    op.glows(r, 0, 0, 0.36, 0.36)
    p["sign"] = r = ot.block(s, "sign", 7.92, 1.24, 90)
    r.fill(STONE)
    r.mottle(1.5, 0.4, 0.1)
    r.fill("#f2ece0", r.box(0.16, 0.14, 7.76, 1.1))
    r.raised(0.16, 0.14, 7.76, 1.1, 0.05, sunk=True)
    r.drip(5.6, 1.1, 0.9, 0.3, "#6a5a48", 0.4)
    p["door"] = r = ot.block(s, "freezer door", 2.1, 2.42, 110)
    r.fill("#7a5a3c")
    for x in np.arange(0.24, 2.1, 0.26):
        r.shade(r.box(x, 0, x + 0.025, 2.42), "#1c1006", 0.65)
    r.raised(0.05, 0.05, 2.05, 2.37, 0.09)
    for y in (0.42, 1.2, 1.97):
        r.fill(STEEL, r.box(0, y, 1.8, y + 0.11))
        for x in np.arange(0.1, 1.8, 0.24):
            r.fill("#70787f", r.oval(x, y + 0.055, 0.022, 0.022))
    r.fill("#9aa2a8", r.box(1.78, 1.0, 1.9, 1.45))
    r.shade(r.box(0, 0, 2.1, 0.6) * r.noise(0.3, 0.2), "#2a2a22", 0.6)
    p["louver"] = r = ot.block(s, "condenser", 5.2, 3.4, 56)
    r.fill(STEEL)
    for y in np.arange(0.45, 3.0, 0.16):
        r.fill("#565a5e", r.box(0.2, y, 5.0, y + 0.09))
        r.light(r.box(0.2, y + 0.07, 5.0, y + 0.09), alpha=0.3)
    for x in (1.8, 3.4):
        r.fill(STEEL, r.box(x - 0.06, 0.4, x + 0.06, 3.0))
    r.drip(1.0, 3.1, 2.6, 0.4, "#e4ece8", 0.45)
    r.drip(4.3, 3.1, 2.2, 0.3, ow.RUSTY, 0.55)
    p["slate"] = r = ot.strip(s, "slate", 8.0, 6.1, 40)
    op.shingles(r, "#42464c", row=0.3, tab=0.42)
    r.mottle(2.0, 2.0, 0.12, warm=False)
    for _ in range(8):
        r.drip(float(r.rng.uniform(0, 8)), float(r.rng.uniform(2, 6.1)), float(r.rng.uniform(0.8, 2.5)), 0.25, "#5a5a44", 0.4)
    p["vents"] = r = ot.block(s, "ventilator", 9.2, 1.05, 56)
    r.fill("#565a5e")
    for y in np.arange(0.12, 1.0, 0.16):
        r.shade(r.box(0, y, 9.2, y + 0.07), "#101214", 0.65)
    for x in (0.0, 3.04, 6.1, 9.02):
        r.fill(TIMBER, r.box(x, 0, x + 0.18, 1.05))
    p["vent end"] = r = ot.block(s, "ventilator end", 2.2, 1.05, 48)
    r.fill("#565a5e")
    for y in np.arange(0.12, 1.0, 0.16):
        r.shade(r.box(0, y, 2.2, y + 0.07), "#101214", 0.65)
    for name, wd in (("in long", w - 2 * WT), ("in end", 2 * (HZ - WT))):
        p[name] = r = ot.block(s, name, wd, TOP - DY, 36)
        ow.brickband(r, 0.0, r.mh, "#94564a")
        r.fill("#cdd4d0", r.box(0, 0, wd, 3.0), 0.6)                             # limewash and frost
        r.shade(r.noise(1.4, 0.6) * r.box(0, 0, wd, 1.6), "#4a4434", 0.45)
        r.shade(op.ramp(r.Y, 4.0, 7.8), "#0c1014", 0.6)
        r.light(r.noise(0.5, 0.5) ** 4 * r.box(0, 2.2, wd, 4.2), "#e8f8ff", 0.6)
        if name == "in end":
            r.fill("#4e3520", r.box(2.6, 1.9, 6.4, 2.0))                          # tongs, saws, a leather apron
            for x in (2.9, 3.6, 4.3):
                r.fill(STEEL, r.line(x, 1.9, x - 0.18, 1.2, 0.05))
                r.fill(STEEL, r.line(x, 1.9, x + 0.18, 1.2, 0.05))
            r.fill("#aab2b8", r.poly([(4.8, 1.0), (5.2, 1.0), (5.4, 1.9), (5.2, 1.9)]))
            r.fill("#6a4a30", r.poly([(5.7, 0.8), (6.3, 0.8), (6.2, 1.9), (5.8, 1.9)]))
    p["floor"] = r = ot.block(s, "duckboards", w - 2 * WT, 2 * (HZ - WT), 48)
    r.fill("#5e4a34")
    for y in np.arange(0, r.mh, 0.22):
        r.shade(r.box(0, y, r.mw, y + 0.05), "#100a04", 0.6)
    r.fill("#b89a64", r.noise(1.0, 0.8) ** 2, 0.45)                               # sawdust
    r.shade(r.noise(2.0, 1.2) ** 3, "#1c2830", 0.55)
    p["ceiling"] = r = ot.block(s, "ceiling", w - 2 * WT, 2 * (HZ - WT), 28)
    r.fill("#54402c")
    for x in np.arange(1.0, r.mw, 2.2):
        r.fill("#3a2a1a", r.box(x, 0, x + 0.3, r.mh))
    p["ice"] = r = ot.strip(s, "ice", 3.4, 1.0, 80)
    r.fill("#b6dce8")
    r.mottle(0.6, 0.4, 0.14, warm=False)
    for x in np.arange(0, 3.4, 0.68):
        r.fill("#e8f8fc", r.box(x, 0, x + 0.035, 1.0))
        r.shade(r.box(x + 0.035, 0, x + 0.12, 1.0), "#2a5a70", 0.35)
        r.light(r.line(x + 0.18, 0.2, x + 0.5, 0.8, 0.09, 0.03), "#ffffff", 0.55)
    r.fill("#e8f8fc", r.box(0, 0.48, 3.4, 0.52))
    r.fill("#b89a64", r.box(0, 0, 3.4, 0.12) * r.noise(0.3, 0.1), 0.8)
    p["ice top"] = r = ot.block(s, "ice top", 3.4, 1.6, 40)
    r.fill("#cdeaf2")
    for x in np.arange(0, 3.4, 0.68):
        r.shade(r.box(x, 0, x + 0.04, 1.6), "#2a5a70", 0.5)
    r.shade(r.box(0, 0.78, 3.4, 0.82), "#2a5a70", 0.5)
    r.fill("#b89a64", r.noise(0.5, 0.4) ** 3, 0.7)
    return p


def roof(t, p, far):
    span, rise = HZ + 0.48, RIDGE - TOP
    low = TOP - 0.48 * rise / span
    run = (span ** 2 + (RIDGE - low) ** 2) ** 0.5
    x0, x1, up = -HX - 0.45, HX + 0.45, 0.18
    uv = [(0, 0), (x1 - x0, 0), (x1 - x0, run), (0, run)]
    for s in (1, -1):
        a, b = (x0, x1) if s > 0 else (x1, x0)
        sh.shape(t, p["slate"], [(a, low + up, s * span), (b, low + up, s * span), (b, RIDGE + up, 0), (a, RIDGE + up, 0)], uv)
        if far:
            continue
        sh.shape(t, p["timber"], [(b, low, s * span), (a, low, s * span), (a, RIDGE, 0), (b, RIDGE, 0)], [(0, 0), (4, 0), (4, 0.3), (0, 0.3)], 0.6)
        t.face("south" if s > 0 else "north", x0, x1, low, low + up, s * span, p["timber"], ground=False)
        for x, way in ((x1, 1), (x0, -1)):                                      # the roof's edge at each gable
            pts = [(x, low, s * span), (x, RIDGE, 0), (x, RIDGE + up, 0), (x, low + up, s * span)]
            if way * s < 0:
                pts = [(x, RIDGE, 0), (x, low, s * span), (x, low + up, s * span), (x, RIDGE + up, 0)]
            sh.shape(t, p["timber"], pts, [(0, 0), (run if run < 4 else 4, 0), (min(run, 4), 0.18), (0, 0.18)])
    for x, k in ((HX, 1), (-HX, -1)):
        sh.shape(t, p["gable"], [(x, TOP, HZ * k), (x, TOP, -HZ * k), (x, RIDGE, 0)], [(0, 0), (2 * HZ, 0), (HZ, RIDGE - TOP)])
    if not far:
        t.box((0.0, RIDGE + 0.18, 0.0), (2 * HX + 0.96, 0.16, 0.26), p["stone"], sides="SNEWU")
    t.box((0.0, 11.82, 0.0), (9.2, 1.05, 2.2), p["vents"], sides="SNEW", per={"E": p["vent end"], "W": p["vent end"]})
    t.box((0.0, 12.44, 0.0), (9.8, 0.22, 2.76), p["timber"], sides="SNEW" + ("" if far else "D"))
    t.flat_up(-4.9, 4.9, -1.38, 1.38, 12.55, p["canopy"], whole=True)


def hall(t, p, far):
    t.wall("south", HZ, -HX, HX, DY, TOP, p["front"], [] if far else [DOOR], Y0=DY)
    t.face("north", -HX, HX, DY, TOP, -HZ, p["back"], whole=True)
    for way, x in (("east", HX), ("west", -HX)):
        t.face(way, -HZ, HZ, DY, TOP, x, p["side"], whole=True)
    for way, z in (("south", HZ + 0.08), ("north", -HZ - 0.08)):
        t.face(way, -HX - 0.08, HX + 0.08, 0, DY, z, p["plinth"])
    for way, x in (("east", HX + 0.08), ("west", -HX - 0.08)):
        t.face(way, -HZ - 0.08, HZ + 0.08, 0, DY, x, p["plinth"])
    t.box((0.0, TOP - 0.12, 0.0), (2 * HX + 0.56, 0.26, 2 * HZ + 0.56), p["stone"], sides="SNEW")
    if far:
        return
    t.box((0.0, TOP - 0.12, 0.0), (2 * HX + 0.56, 0.26, 2 * HZ + 0.56), p["stone"], sides="D")
    for s, out in (("S", 1), ("N", -1)):
        for x in PF:
            t.box((x, (DY + TOP) / 2, out * (HZ + 0.14)), (0.68, TOP - DY, 0.3), p["pier"], sides=s + "EW")
    for s, out in (("E", 1), ("W", -1)):
        for z in PS:
            t.box((out * (HX + 0.14), (DY + TOP) / 2, z), (0.3, TOP - DY, 0.68), p["pier"], sides=s + "SN")


def dock(t, p, far):
    t.box((0.0, DY - 0.08, (HZ + ZD) / 2), (2 * HX, 0.16, ZD - HZ), p["timber"], sides="SEWU", per={"U": p["planks"]})
    t.box((0.0, 4.18, (HZ + ZD) / 2 + 0.12), (2 * HX + 0.2, 0.14, ZD - HZ + 0.24), p["steel"], sides="SEWUD",
          per={"U": p["canopy"], "D": p["canopy under"]})
    if far:
        t.face("south", -HX, HX, 0, DY, ZD - 0.2, p["under"])
        sh.shape(t, p["timber"], [(-10.16, 0.0, 7.2), (-HX, 0.0, 7.2), (-HX, DY, 7.2), (-10.16, 0.15, 7.2)], [(0, 0), (2, 0), (2, 0.3), (0, 0.04)])
        return
    t.box((0.0, DY - 0.1, ZD + 0.06), (2 * HX + 0.08, 0.22, 0.12), p["steel"], sides="SEWUD")
    for x in (-7.9, -4.0, 0.0, 4.0, 7.9):
        t.box((x, (DY - 0.16) / 2, ZD - 0.28), (0.48, DY - 0.16, 0.48), p["conc"], sides="SNEW")
    t.face("south", -HX, HX, 0, DY - 0.16, ZD - 0.36, p["under"])                # the dark under the dock
    for way, x in (("east", HX - 0.02), ("west", -HX + 0.02)):
        t.face(way, HZ + 0.1, ZD - 0.36, 0, DY - 0.16, x, p["under"])
    t.face("south", HX, HX + 1.65, 0, DY - 0.16, 7.4, p["under"])
    t.face("east", HZ + 0.4, 7.4, 0, DY - 0.16, HX + 1.62, p["under"])
    for i in range(7):
        h = (i + 1) * DY / 7.0
        x = -HX - (7 - i) * 0.28 + 0.14
        t.box((x, h / 2, 6.3), (0.28, h, 1.8), p["timber"], sides="SNWU")
    for x in (-7.2, -3.6, 0.0, 3.6, 7.2):                                        # the canopy's tie rods
        sh.beam(t, p["steel"], (x, 5.55, HZ + 0.1), (x, 4.24, ZD - 0.18), 0.07, 0.07)
    for x in (-4.8, 0.0, 4.8):
        t.box((x, 4.02, 6.3), (0.36, 0.16, 0.36), p["lamp"], sides="SNEWD")


def ramp(t, p, far):
    rx, w = HX + 0.85, 0.8
    a, b = rx - w, rx + w
    sh.shape(t, p["planks"], [(a, DY, 5.4), (b, DY, 5.4), (b, 0.04, -0.8), (a, 0.04, -0.8)], [(0, 0), (1.6, 0), (1.6, 2.4), (0, 2.4)])
    sh.shape(t, p["timber"], [(b, 0.0, 5.4), (b, 0.0, -0.8), (b, 0.04, -0.8), (b, DY, 5.4)], [(0, 0), (4, 0), (4, 0.02), (0, 0.3)])
    t.box((rx, DY - 0.08, 6.5), (1.6, 0.16, 2.2), p["timber"], sides="SEU", per={"U": p["planks"]})
    t.box((rx + 0.72, (DY - 0.16) / 2, 7.38), (0.28, DY - 0.16, 0.28), p["conc"], sides="SNEW")
    if far:
        return
    for z0, z1, y0, y1 in ((-0.75, 5.4, 0.04, DY), (5.4, 7.5, DY, DY)):
        x = rx + 0.74
        cv.thin(t, p["steel"], [(x, y0 + 0.9, z0), (x, y1 + 0.9, z1), (x, y1 + 0.96, z1), (x, y0 + 0.96, z0)],
                [(0, 0), (0.9, 0), (0.9, 0.06), (0, 0.06)])
    for z, y in ((-0.75, 0.04), (2.3, 0.56), (5.4, DY), (7.5, DY)):
        t.box((rx + 0.74, y + 0.47, z), (0.055, 0.94, 0.055), p["steel"], sides="SNEW")


def front(t, p, far):
    t.face("south", -3.96, 3.96, 6.83, 8.07, HZ + 0.33, p["sign"], whole=True, ground=False)
    t.box((-3.8, 2.75, -HZ - 0.65), (5.2, 3.4, 1.1), p["louver"], sides="NEWU" + ("" if far else "D"),
          per={"E": p["steel"], "W": p["steel"], "U": p["steel"], "D": p["steel"]})
    if far:
        t.face("south", 1.39, 3.49, DY, DY + 2.42, HZ + 0.34, p["door"], whole=True, ground=False)
        return
    t.box((0.0, 7.45, HZ + 0.19), (7.92, 1.24, 0.28), p["stone"], sides="EWUD")
    t.box((0.0, DY + 2.62, HZ + 0.04), (2.88, 0.24, 0.52), p["timber"], sides="SEWUD")
    for s, side in ((-1, "E"), (1, "W")):
        t.box((s * 1.32, DY + 1.25, HZ + 0.04), (0.24, 2.5, 0.52), p["timber"], sides="S" + side)
    t.box((2.44, DY + 1.25, HZ + 0.26), (2.1, 2.42, 0.22), p["timber"], sides="SEWU", per={"S": p["door"]})
    cv.reveals(t, "south", HZ, WT, [DOOR], p["timber"])
    t.flat_up(-1.2, 1.2, HZ - WT, HZ, DY + 0.06, p["timber"], whole=True)       # the threshold


def inside(t, p):
    a, b, c, d = -HX + WT, HX - WT, -HZ + WT, HZ - WT
    y = DY + 0.06
    t.flat_up(a, b, c, d, y, p["floor"], whole=True)
    t.wall("north", d, a, b, DY, TOP - 0.15, p["in long"], [DOOR], Y0=DY)
    t.face("south", a, b, DY, TOP - 0.15, c, p["in long"], whole=True)
    t.face("east", c, d, DY, TOP - 0.15, a, p["in end"], whole=True)
    t.face("west", c, d, DY, TOP - 0.15, b, p["in end"], whole=True)
    t.flat_up(a, b, c, d, TOP - 0.15, p["ceiling"], down=True, whole=True)
    for s in (-1, 1):
        for z in (-2.6, 0.2, 2.6):
            t.box((s * 4.5, DY + 0.1, z), (3.8, 0.16, 1.9), p["timber"], sides="SNEWU")
            t.box((s * 4.5, DY + 0.66, z), (3.4, 0.96, 1.6), p["ice"], sides="SNEWU", per={"U": p["ice top"]})
            t.box((s * 4.4, DY + 1.54, z - 0.05), (2.7, 0.8, 1.35), p["ice"], sides="SNEWU", per={"U": p["ice top"]})
    t.box((0.0, DY + 3.6, 0.0), (0.14, 0.2, 2 * HZ - 0.8), p["steel"], sides="EWD")
    for z in (-2.6, 0.0, 2.6):
        t.box((0.0, DY + 3.35, z), (0.34, 0.18, 0.34), p["lamp"], sides="SNEWD")


def model(t, p, st, far):
    t.stretch = False
    hall(t, p, far)
    roof(t, p, far)
    dock(t, p, far)
    ramp(t, p, far)
    front(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_ice_house", {"": {"seed": 1914}}, paint, model,
         "Oxgate's railroad ice house, painted: the windowless brick cold hall with blind bays and piers, the slate gable "
         "roof and louvred ventilator, the icing dock under its tin canopy with stairs and ramp, the open iron-strapped "
         "freezer door and the ice stacked inside on its pallets.")
