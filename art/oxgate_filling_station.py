"""Oxgate: the filling station where Main meets the mile road, painted (`oxgate_filling_station`).

    python3 art/build.py oxgate_filling_station

Last Gas But One, 1958: a cream enamelled front with teal at its foot, brick behind, one lube bay with its door up, a
glass office, two pumps under a wide canopy and a round sign on a pole. The last one shut, and nobody told the sign.

Walls, canopy, island, pumps, pole sign, lift, tool chest and counter are shapes. Windows, enamel seams, hoses, dials,
cans, tools and lettering are paint.

Game axes (x east, y up, z south), front to the south, zero at the ground floor.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_filling_station"
X0, XM, X1, Z0, ZB, ZO, T = -11.1, -2.3, 4.5, -7.05, -0.35, 0.35, 0.26     # the bay, the office; rear, the bay's front, the office's front
CB, LB, RB = 4.25, 4.42, 4.72                                              # the bay's ceiling, roof and rim
CO, LO, RO = 3.62, 3.8, 4.12                                               # the office's
KX0, KX1, KZ0, KZ1, KY0, KY1 = -2.1, 10.5, 1.45, 6.95, 4.44, 4.94          # the canopy
KX, KZ = 4.2, 4.2
PX, PZ, PY, PR = 11.1, 6.35, 6.18, 0.96                                    # the pole sign

PLAIN = {
    "cream": "#ece5d2", "teal": "#1e5e68", "orange": "#c9512a", "steel": "#8d969b", "iron": "#2a2e32", "chrome": "#c2cad1", "red": "#a9322a", "plaster": "#e3dcc9", "lamp": "#fff4cc",
    "reveal": "#b9b2a0", "frame": "#8d969b", "kerb": "#8d897f", "yellow": "#d9a62a", "white": "#efeee8", "top": "#d8d0ba",
}


def office(r, x0, y0, x1, y1):
    """What is seen through the big glass: a road map, tins of oil, the soda chest."""
    r.fill("#9fb0a0", r.box(x0, y0, x1, y1), 0.4)
    r.fill("#8a6440", r.box(x0 + 0.2, y0 + 0.42, x0 + 1.5, y0 + 0.47))
    for x in np.arange(x0 + 0.27, x0 + 1.45, 0.125):
        for j in range(2):
            r.fill(("#c9512a", "#e9e2cf", "#d9a62a")[int(r.rng.integers(3))], r.box(x - 0.045, y0 + 0.47 + 0.18 * j, x + 0.045, y0 + 0.62 + 0.18 * j))
    r.fill("#a9322a", r.box(x1 - 1.1, y0, x1 - 0.25, y0 + 0.36))
    r.fill("#efe5cd", r.box(x0 + 0.3, y1 - 0.75, x0 + 1.2, y1 - 0.2))
    r.fill("#7fa65a", r.box(x0 + 0.35, y1 - 0.7, x0 + 1.15, y1 - 0.25), 0.5)


def paint(b):
    k = {}

    def enamel(r):
        r.fill("#ece5d2")
        r.mottle(1.6, 1.2, 0.05)
        for x in np.arange(0.0, r.mw, 1.1):
            r.shade(r.box(x, 0, x + 0.022, r.mh), "#8d8672", 0.7)
            r.light(r.box(x + 0.022, 0, x + 0.045, r.mh), "#ffffff", 0.5)
        for y in np.arange(0.5, r.mh, 0.7):
            r.shade(r.box(0, y, r.mw, y + 0.02), "#8d8672", 0.6)
        for _ in range(26):
            x, y = r.rng.uniform(0, r.mw), r.rng.uniform(0.5, 3.0)
            r.fill("#7a4a2c", r.oval(x, y, r.rng.uniform(0.015, 0.04), r.rng.uniform(0.015, 0.035)), 0.8)
        cv.runs(r, 22, 4.0, (0.3, 1.2), "#8a6a48", 0.25)
        r.fill("#1e5e68", r.box(0, 0, r.mw, 0.48))
        r.fill("#c9512a", r.box(0, 0.52, r.mw, 0.58))
        r.shade(r.box(0, 0, r.mw, 0.3) * op.ramp(-r.Y, -0.3, 0.0), op.STAIN, 0.6)

    def tyres(r):
        r.fill("#25272a")
        for i in range(4):
            y = 0.24 * i
            r.fill("#3a3d41", r.box(0, y + 0.05, r.mw, y + 0.19))
            r.shade(((r.X + (r.Y % 0.05)) % 0.07 < 0.02) * r.box(0, y + 0.06, r.mw, y + 0.18), "#101214", 0.8)
            r.fill("#0e1012", r.box(0, y, r.mw, y + 0.02))

    def soffit(r):
        cv.boards(r, "#e3dcc9", 0.3)

    cv.strips(b, 24, {
        "brick": (3.4, 30, lambda r: (op.brick(r, "wall"), cv.runs(r, 14, r.mh, (0.4, 1.8), "#8c857c", 0.3)), "wall", "zero"),
        "enamel": (4.4, 32, enamel, "painted", "zero"),
        "bay": (4.27, 24, lambda r: (cv.lined(r, "#4f7a78", "#d9d2bd", 1.5, matchboard=False, rail="#c9512a", top=None, skirting="#2e3a3a"), r.shade(r.box(0, 0, r.mw, 0.9) * (r.noise(0.5, 0.4) > 0.55), op.SOOT, 0.35))),
        "lined": (3.64, 26, lambda r: cv.lined(r, "#1e5e68", "#e9e0ca", 0.95, matchboard=True, rail="#c2cad1", top=None, skirting="#2e2a26")),
        "floor": (2.4, 28, lambda r: cv.tiles(r, "#d9d3c2", "#9f3d2a", 0.3, dark="#6e675c")),
        "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5)),
        "roof": (2.0, 22, lambda r: cv.felt(r, "#494c50")), "deck": (2.0, 20, lambda r: cv.felt(r, "#b9b3a3")), "soffit": (1.5, 20, soffit), "tyres": (0.96, 40, tyres)})
    for q in ("floor", "tyres"):
        b.paints[q].slide = 0.0

    kw = dict(frame="#aeb7bc", trim="#1e5e68", warm="#c9b98c", dark="#4a5a58", floor="#8a4a34", sill=0.12, head=0.08, sides=0.08)
    k["front"] = cv.shop_window(b, 3.6, 2.0, office, cols=3, px=48, name="office window", seed=0.6, **kw)
    k["side"] = cv.shop_window(b, 3.2, 2.0, office, cols=2, px=40, name="office side window", seed=2.1, **kw)
    k["clear"] = inner_window(b, 3.6, 2.0, 3, 1, frame="#aeb7bc", wall="#e9e0ca", px=24, meet=None, seed=1.0, land="#8d8878", name="office window inside")
    k["sash"] = outer_window(b, 2.2, 1.4, 5, 3, "#3b5558", "#b9a78c", px=38, blinds=(0.0, 0.0), seed=3.0, glow=0.5, joints=0, meet=None, bar=0.03, name="workshop window")
    k["sash_in"] = inner_window(b, 2.2, 1.4, 5, 3, frame="#3b5558", wall="#d9d2bd", px=24, meet=None, seed=1.5, name="workshop window inside")

    r = b.piece(8.9, 0.52, 40, name="lube bay sign")
    r.fill("#c9512a")
    r.fill("#ece5d2", r.box(0, 0.04, 8.9, 0.08) + r.box(0, 0.44, 8.9, 0.48))
    r.letters("LUBE   TIRES   OPINIONS", 4.45, 0.13, 0.26, "#f6efdc", thick=0.24, thin=0.17, gap=0.25, serif=False)
    cv.runs(r, 8, 0.5, (0.1, 0.35), "#5a2414", 0.3)
    k["lube"] = r
    r = b.piece(6.9, 0.54, 44, name="office sign")
    r.fill("#1e5e68")
    r.fill("#ece5d2", r.box(0, 0.04, 6.9, 0.07) + r.box(0, 0.47, 6.9, 0.50))
    r.letters("NEXT TO LAST GAS", 3.45, 0.13, 0.28, "#f6efdc", thick=0.26, thin=0.18, gap=0.22, serif=False)
    k["office"] = r
    r = b.piece(12.6, 0.5, 40, name="canopy edge")
    r.fill("#ece5d2")
    r.fill("#1e5e68", r.box(0, 0, 12.6, 0.09))
    r.fill("#c9512a", r.box(0, 0.38, 12.6, 0.5))
    r.letters("FILL HER UP      OR HIM      WE DO NOT ASK", 6.3, 0.135, 0.19, "#1e5e68", thick=0.24, thin=0.17, gap=0.3, serif=False)
    cv.runs(r, 14, 0.38, (0.1, 0.25), "#8a6a48", 0.3)
    k["canopy"] = r

    r = b.piece(0.86, 1.62, 74, name="pump face")
    r.fill("#ece5d2")
    r.fill("#1e5e68", r.box(0, 0, 0.86, 0.42))
    r.fill("#c2cad1", r.box(0, 0.42, 0.86, 0.45))
    r.fill("#c9512a", r.box(0, 1.36, 0.86, 1.62))
    r.letters("GAS", 0.43, 1.42, 0.14, "#f6efdc", thick=0.26, thin=0.18, gap=0.18, serif=False)
    r.fill("#8d969b", r.box(0.1, 0.80, 0.76, 1.30))
    r.fill("#20262a", r.box(0.13, 0.83, 0.73, 1.27))
    for y, t in ((1.09, "00.00"), (0.89, "00.00")):
        r.fill("#efeee8", r.box(0.18, y - 0.03, 0.68, y + 0.13))
        r.letters(t, 0.43, y, 0.095, "#20262a", thick=0.2, thin=0.15, gap=0.22, serif=False)
    r.fill("#f2ead2", r.box(0.22, 0.52, 0.64, 0.74))
    r.letters("PAY", 0.43, 0.64, 0.07, "#a9322a", thick=0.22, thin=0.16, gap=0.2, serif=False)
    r.letters("INSIDE", 0.43, 0.55, 0.06, "#a9322a", thick=0.22, thin=0.16, gap=0.2, serif=False)
    r.shade(r.box(0, 0, 0.86, 0.3) * op.ramp(-r.Y, -0.3, 0.0), op.STAIN, 0.5)
    k["pump"] = r
    r = b.piece(0.52, 1.62, 60, name="pump side and hose")
    r.fill("#ece5d2")
    r.fill("#1e5e68", r.box(0, 0, 0.52, 0.42))
    r.fill("#c9512a", r.box(0, 1.36, 0.52, 1.62))
    r.fill("#8d969b", r.box(0.17, 0.92, 0.35, 1.24))
    r.fill("#20262a", r.box(0.22, 0.86, 0.30, 1.2))
    for p, q in (((0.26, 1.2), (0.42, 1.0)), ((0.42, 1.0), (0.45, 0.6)), ((0.45, 0.6), (0.34, 0.24)), ((0.34, 0.24), (0.16, 0.26)), ((0.16, 0.26), (0.08, 0.6)), ((0.08, 0.6), (0.24, 0.88))):
        r.fill("#16181a", r.line(*p, *q, 0.045))
    k["hose"] = r

    r = b.piece(1.92, 1.92, 62, name="round sign")
    r.fill("#c9512a")
    r.fill("#ece5d2", r.oval(0.96, 0.96, 0.8, 0.8))
    r.fill("#1e5e68", r.box(0.1, 0.72, 1.82, 1.2) * r.oval(0.96, 0.96, 0.8, 0.8))
    r.letters("LAST", 0.96, 0.79, 0.30, "#f6efdc", thick=0.28, thin=0.2, gap=0.18, serif=False)
    r.letters("NEXT TO", 0.96, 1.32, 0.17, "#c9512a", thick=0.26, thin=0.18, gap=0.18, serif=False)
    r.letters("GAS", 0.96, 0.43, 0.18, "#c9512a", thick=0.26, thin=0.18, gap=0.18, serif=False)
    cv.runs(r, 5, 1.2, (0.2, 0.6), "#7a4a2c", 0.35)
    k["round"] = r
    r = b.piece(1.36, 0.58, 60, name="placard")
    r.fill("#1e5e68")
    r.fill("#f2ead2", r.box(0.05, 0.05, 1.31, 0.53))
    r.letters("THE LAST ONE", 0.68, 0.33, 0.12, "#26221f", thick=0.22, thin=0.16, gap=0.2, serif=False)
    r.letters("CLOSED", 0.68, 0.11, 0.16, "#a9322a", thick=0.26, thin=0.18, gap=0.2, serif=False)
    k["shut"] = r

    r = b.piece(1.36, 1.0, 50, name="tool chest")
    r.fill("#a9322a")
    for j in range(5):
        for i in range(2 if j < 3 else 1):
            w = 0.62 if j < 3 else 1.27
            r.raised(0.045 + 0.65 * i, 0.12 + 0.17 * j, 0.045 + 0.65 * i + w, 0.27 + 0.17 * j, 0.02)
            r.fill("#c2cad1", r.box(0.045 + 0.65 * i + w * 0.25, 0.225 + 0.17 * j, 0.045 + 0.65 * i + w * 0.75, 0.245 + 0.17 * j))
    r.fill("#26221f", r.box(0, 0, 1.36, 0.08))
    k["tools"] = r
    r = b.piece(3.0, 1.3, 44, name="tool board")
    r.fill("#b9925c")
    r.shade((r.X % 0.1 < 0.02) * (r.Y % 0.1 < 0.02) * 1.0, "#5a4428", 0.7)
    for i in range(9):
        x, h = 0.2 + 0.17 * i, 0.62 - 0.045 * i
        r.fill("#8d969b", r.box(x - 0.02, 1.15 - h, x + 0.02, 1.15) + r.oval(x, 1.15, 0.05, 0.045) + r.oval(x, 1.15 - h, 0.045, 0.04))
        r.fill("#b9925c", r.oval(x, 1.18, 0.02, 0.03))
    for x, w, t in ((1.98, 0.27, "#26282b"), (2.55, 0.33, "#26282b")):
        r.fill(t, r.oval(x, 0.82, w, 0.36))
        r.fill("#b9925c", r.oval(x, 0.82, w - 0.05, 0.30))
    for i in range(6):
        x = 0.3 + 0.25 * i
        r.fill("#6b4a2c", r.box(x - 0.02, 0.1, x + 0.02, 0.3))
        r.fill("#5a6066", r.box(x - 0.07, 0.3, x + 0.07, 0.37))
    k["board"] = r

    r = b.piece(1.95, 0.92, 38, name="counter")
    r.fill("#1e5e68")
    for x in np.arange(0.0, 1.95, 0.13):
        r.shade(r.box(x, 0.1, x + 0.02, 0.86), "#0d2a30", 0.6)
        r.light(r.box(x + 0.03, 0.1, x + 0.05, 0.86), "#ffffff", 0.15)
    r.fill("#c2cad1", r.box(0, 0.84, 1.95, 0.9) + r.box(0, 0.04, 1.95, 0.1))
    k["counter"] = r
    r = b.piece(1.5, 0.92, 46, name="soda chest")
    r.fill("#a9322a")
    r.fill("#f6efdc", r.box(0.1, 0.24, 1.4, 0.62))
    r.letters("COLD POP", 0.75, 0.34, 0.165, "#a9322a", thick=0.26, thin=0.18, gap=0.18, serif=True)
    r.fill("#c2cad1", r.box(0, 0.84, 1.5, 0.92))
    r.fill("#8d969b", r.box(1.2, 0.66, 1.34, 0.78))
    k["soda"] = r
    r = b.piece(0.96, 1.2, 46, name="oil cans")
    r.fill("#2a2e32")
    for j in range(3):
        y = 0.12 + 0.36 * j
        for i in range(7):
            x = 0.09 + 0.13 * i
            c = ("#c9512a", "#1e5e68", "#d9a62a")[j]
            r.fill(c, r.box(x - 0.055, y, x + 0.055, y + 0.2))
            r.fill("#ece5d2", r.box(x - 0.055, y + 0.07, x + 0.055, y + 0.13))
            r.fill("#c2cad1", r.box(x - 0.055, y + 0.19, x + 0.055, y + 0.21))
        r.fill("#8d969b", r.box(0, y - 0.03, 0.96, y))
    k["oil"] = r
    r = b.piece(2.0, 1.2, 48, name="road map")
    r.fill("#6b4a2c")
    r.fill("#e9e0c4", r.box(0.04, 0.04, 1.96, 1.16))
    r.fill("#a9c08a", r.box(0.04, 0.04, 1.96, 1.16) * (r.noise(0.5, 0.4) > 0.5), 0.7)
    r.fill("#7ba0b4", r.line(0.04, 0.3, 0.8, 0.5, 0.05) + r.line(0.8, 0.5, 1.2, 1.16, 0.05))
    for p in ((0.04, 0.8, 1.96, 0.7), (0.5, 0.04, 0.6, 1.16), (1.4, 0.04, 1.3, 1.16), (0.55, 0.75, 1.9, 0.2)):
        r.fill("#c0402e", r.line(*p, 0.022))
    r.fill("#26221f", r.oval(1.35, 0.73, 0.045, 0.045))
    r.fill("#f6efdc", r.box(1.05, 0.84, 1.9, 1.08))
    r.letters("YOU ARE", 1.475, 0.97, 0.075, "#26221f", thick=0.22, thin=0.16, gap=0.2, serif=False)
    r.letters("STILL HERE", 1.475, 0.87, 0.075, "#26221f", thick=0.22, thin=0.16, gap=0.2, serif=False)
    k["map"] = r
    r = b.piece(0.42, 1.62, 60, name="air and water")
    r.fill("#a9322a")
    r.fill("#f2ead2", r.oval(0.21, 1.41, 0.17, 0.17))
    r.letters("AIR", 0.21, 1.355, 0.11, "#26221f", thick=0.24, thin=0.17, gap=0.16, serif=False)
    r.fill("#16181a", r.oval(0.21, 0.8, 0.19, 0.24))
    r.fill("#a9322a", r.oval(0.21, 0.8, 0.13, 0.18))
    r.fill("#16181a", r.line(0.36, 0.7, 0.33, 0.2, 0.03))
    r.fill("#f2ead2", r.box(0.05, 0.36, 0.31, 0.52))
    r.letters("FREE", 0.18, 0.41, 0.07, "#a9322a", thick=0.24, thin=0.17, gap=0.16, serif=False)
    k["air"] = r
    r = b.piece(0.56, 0.72, 46, name="bin and squeegee")
    r.fill("#1e5e68")
    r.fill("#16181a", r.box(0.08, 0.5, 0.48, 0.62))
    r.fill("#f2ead2", r.box(0.12, 0.2, 0.44, 0.36))
    r.letters("TRASH", 0.28, 0.24, 0.08, "#1e5e68", thick=0.24, thin=0.17, gap=0.18, serif=False)
    k["bin"] = r
    r = b.piece(1.3, 0.8, 30, name="roof vent")
    r.fill("#8d969b")
    for y in np.arange(0.1, 0.72, 0.09):
        r.fill("#4a5257", r.box(0.08, y, 1.22, y + 0.045))
    k["vent"] = r

    b.doors = {}
    r = b.piece(1.0, 2.25, 36, name="office door")
    cv.panel_door(r, "#8d969b", glass=True)
    b.doors["door"] = r
    r = b.piece(1.0, 2.25, 30, name="back door")
    cv.panel_door(r, "#1e5e68", glass=False)
    b.doors["iron"] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "teal", "steel", "steel"
    return k


def disc(b, r, x, y, z, rad, way, n=12):
    """A round face with a picture on it."""
    u0, v0, u1, v1 = r.uv()
    pts, uvs = [], []
    for i in range(n):
        a = math.tau * (i + 0.5) / n * way
        c, s = math.cos(a), math.sin(a)
        pts.append((x + c * rad, y + s * rad, z))
        uvs.append((u0 + (u1 - u0) * (0.5 + 0.5 * c * way), v0 + (v1 - v0) * (0.5 + 0.5 * s)))
    b._add(pts, uvs, 1.0, "painted")


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1958), [(X0 + 0.1, XM - 0.05, 0.0, CB + 0.02, Z0 + 0.1, ZB - 0.1), (XM - 0.3, X1 - 0.1, 0.0, CO + 0.02, Z0 + 0.1, ZO - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the ground ---
    b.pad(X0, XM, Z0, ZB, "concrete")
    b.pad(XM, X1, Z0, ZO, "floor")
    b.pad(-2.5, 10.9, ZO, 7.2, "concrete")
    b.pad(-9.3, -4.1, ZB, 1.63, "concrete", edge="kerb", sides="sew")
    b.pad(1.2, 3.2, Z0 - 1.0, Z0, "concrete", edge="kerb", sides="new")
    b.skirt(X0, XM, Z0, ZB, "kerb", up=0.0, down=0.44, out=0.0, sides="nsw")
    b.skirt(XM, X1, Z0, ZO, "kerb", up=0.0, down=0.44, out=0.0, sides="new")
    b.skirt(-2.5, 10.9, ZO, 7.2, "kerb", up=0.04, down=0.4, out=0.0, sides="sew")

    # --- the lube bay ---
    bay, way, sash = (-6.7, 3.6, 0.0, 3.32), (-4.2, 1.25, 0.0, 2.25), (k["sash"], k["sash_in"])
    old.wall(b, "x", ZB - T / 2, X0, XM, RB, "enamel", [bay], line="bay", out=1, t=T, line_top=CB)
    old.wall(b, "x", Z0 + T / 2, X0, XM, RB, "brick", [(-6.7, 2.1, 1.15, 2.55) + sash], line="bay", out=-1, t=T, line_top=CB)
    old.wall(b, "z", X0 + T / 2, Z0, ZB, RB, "brick", [(-3.7, 2.2, 1.15, 2.55) + sash], line="bay", out=-1, t=T, line_top=CB)
    b.casing("x", ZB - T / 2, bay, 1, "teal", t=T)
    b.rect("d", X0 + T, XM - T, Z0 + T, ZB - T, CB, "plaster")
    old.wall(b, "z", XM - T / 2, Z0 + T, ZB, CO, "lined", [way], line="bay", out=1, t=T)
    b.casing("z", XM - T / 2, way, 1, "teal", t=T)
    b.rect("w", Z0 + T, ZB - T, CO, CB, XM - T, "bay")
    b.rect("e", Z0, ZB, LO, RB, XM, "brick")
    b.hit((XM - T / 2, (CO + RB) / 2, (Z0 + ZB) / 2), (T, RB - CO, ZB - Z0))

    # --- the office ---
    door, back = (-0.85, 1.3, 0.0, 2.28), (2.2, 1.25, 0.0, 2.22)
    old.wall(b, "x", ZO - T / 2, XM, X1, RO, "enamel", [door, (2.25, 3.6, 0.58, 2.58, k["front"], k["clear"])], line="lined", out=1, t=T, line_top=CO)
    old.wall(b, "z", X1 - T / 2, Z0, ZO, RO, "enamel", [(-1.65, 3.2, 0.58, 2.58, k["side"], k["clear"])], line="lined", out=1, t=T, line_top=CO)
    old.wall(b, "x", Z0 + T / 2, XM, X1, RO, "brick", [(-0.35, 1.4, 1.05, 2.28) + sash, back], line="lined", out=-1, t=T, line_top=CO)
    old.door(b, "x", ZO - T / 2, 1, door, m, t=T, hinge=-1)
    old.door(b, "x", Z0 + T / 2, -1, back, m, leaf="iron", t=T)
    b.rect("w", ZB, ZO, 0.0, RO, XM, "enamel")
    b.rect("e", ZB, ZO - T, 0.04, CO, XM + T, "lined")
    b.rect("n", XM, XM + T, 0.04, CO, ZB, "lined")
    b.hit((XM + T / 2, RO / 2, 0.0), (T, RO, 0.7))
    b.rect("d", XM, X1 - T, Z0 + T, ZO - T, CO, "plaster")

    # --- the roofs ---
    b.rect("u", X0 + T, XM - T, Z0 + T, ZB - T, LB, "roof")
    b.hit(((X0 + XM) / 2, LB - 0.08, (Z0 + ZB) / 2), (XM - X0, 0.16, ZB - Z0))
    for way_, a, c, at in (("e", Z0 + T, ZB - T, X0 + T), ("w", Z0 + T, ZB - T, XM - T), ("s", X0 + T, XM - T, Z0 + T), ("n", X0 + T, XM - T, ZB - T)):
        b.rect(way_, a, c, LB, RB, at, "cream")
    for x0, x1, z0, z1 in ((X0, X0 + T, Z0, ZB), (XM - T, XM, Z0, ZB), (X0 + T, XM - T, Z0, Z0 + T), (X0 + T, XM - T, ZB - T, ZB)):
        b.rect("u", x0, x1, z0, z1, RB, "orange")
    b.rect("u", XM, X1 - T, Z0 + T, ZO - T, LO, "roof")
    b.hit(((XM + X1) / 2, LO - 0.08, (Z0 + ZO) / 2), (X1 - XM, 0.16, ZO - Z0))
    for way_, a, c, at in (("w", Z0 + T, ZO - T, X1 - T), ("s", XM, X1 - T, Z0 + T), ("n", XM + T, X1 - T, ZO - T), ("e", ZB, ZO - T, XM + T)):
        b.rect(way_, a, c, LO, RO, at, "cream")
    b.rect("n", XM, XM + T, LO, RO, ZB, "cream")
    for x0, x1, z0, z1 in ((X1 - T, X1, Z0, ZO), (XM, X1 - T, Z0, Z0 + T), (XM + T, X1 - T, ZO - T, ZO), (XM, XM + T, ZB, ZO)):
        b.rect("u", x0, x1, z0, z1, RO, "teal")
    b.block((-6.7, 4.5, ZB + 0.025), (8.9, 0.52, 0.05), "orange", pics={"s": k["lube"]}, sides="nsewud")
    b.block((1.1, 3.89, ZO + 0.025), (6.9, 0.54, 0.05), "teal", pics={"s": k["office"]}, sides="nsewud")
    b.block((X1 + 0.025, 3.89, -3.35), (0.05, 0.54, 7.4), "teal", sides="neud")
    b.block((-8.6, LB + 0.4, -4.6), (1.3, 0.8, 1.3), "steel", solid=True, pics={w: k["vent"] for w in "nsew"})
    b.turned(-4.2, -2.4, [(LB, 0.16), (LB + 0.7, 0.16), (LB + 0.7, 0.3), (LB + 0.82, 0.3)], ("steel", "iron", "iron"), n=7)
    b.block((1.9, LO + 0.35, -4.9), (1.25, 0.7, 1.1), "steel", solid=True, pics={w: k["vent"] for w in "nsew"})
    b.slope([(1.4, 2.5, Z0 - 0.7), (3.0, 2.5, Z0 - 0.7), (3.0, 2.68, Z0), (1.4, 2.68, Z0)], "teal", under="iron", edge="teal", thick=0.07, edges=(0, 1, 3))

    # --- the canopy, the island, the pumps ---
    b.rect("u", KX0, KX1, KZ0, KZ1, KY1, "deck")
    b.rect("d", KX0, KX1, KZ0, KZ1, KY0, "soffit")
    c = k["canopy"]
    b.show("s", KX0, KX1, KY0, KY1, KZ1, c)
    b.show("n", KX0, KX1, KY0, KY1, KZ0, c)
    b.show("e", KZ0, KZ1, KY0, KY1, KX1, c.uv(0.0, 0.0, 0.4, 0.5))
    b.show("w", KZ0, KZ1, KY0, KY1, KX0, c.uv(12.2, 0.0, 12.6, 0.5))
    b.hit((KX, (KY0 + KY1) / 2, KZ), (KX1 - KX0, KY1 - KY0, KZ1 - KZ0))
    for x in (1.4, 4.2, 7.0):
        b.block((x, KY0 - 0.04, KZ), (1.7, 0.08, 0.36), "lamp", sides="nsewd")
    b.block((KX, 0.11, KZ), (8.2, 0.14, 1.32), "concrete", solid=True)
    for x in (0.95, 7.45):
        b.block((x, 2.31, KZ), (0.28, 4.26, 0.28), "cream", sides="nsew")
        b.block((x, 0.56, KZ), (0.34, 0.76, 0.34), "teal", sides="nsewu")
        b.hit((x, 2.3, KZ), (0.32, 4.28, 0.32))
    for x in (0.32, 8.08):
        for z in (-0.38, 0.38):
            b.block((x, 0.51, KZ + z), (0.1, 0.66, 0.1), "yellow", sides="nsew")
        b.block((x, 0.89, KZ), (0.1, 0.1, 0.86), "yellow", sides="nsewud")
        b.hit((x, 0.56, KZ), (0.12, 0.76, 0.86))
    for x in (2.45, 5.95):
        b.block((x, 0.99, KZ), (0.86, 1.62, 0.52), "orange", solid=True, pics={"s": k["pump"], "n": k["pump"], "e": k["hose"], "w": k["hose"]})
        b.turned(x, KZ, [(1.8, 0.1), (1.9, 0.2), (2.12, 0.2), (2.22, 0.09)], "lamp", n=7)
    b.block((4.2, 0.54, KZ), (0.56, 0.72, 0.48), "teal", solid=True, pics={"s": k["bin"], "n": k["bin"]})

    # --- the pole sign, the air ---
    b.block((PX, 0.12, PZ), (0.68, 0.48, 0.68), "kerb", solid=True)
    b.block((PX, 2.8, PZ), (0.2, 4.88, 0.2), "iron", solid=True, sides="nsew")
    n = 12
    for way_, z in ((1, PZ + 0.13), (-1, PZ - 0.13)):
        disc(b, k["round"], PX, PY, z, PR, way_, n)
    for i in range(n):
        a0, a1 = math.tau * (i + 0.5) / n, math.tau * (i + 1.5) / n
        p, q = (PX + PR * math.cos(a0), PY + PR * math.sin(a0)), (PX + PR * math.cos(a1), PY + PR * math.sin(a1))
        b.poly([(*p, PZ + 0.13), (*q, PZ + 0.13), (*q, PZ - 0.13), (*p, PZ - 0.13)], "orange", look=(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0))
    b.hit((PX, PY, PZ), (1.36, 1.36, 0.24))
    b.block((PX, 4.86, PZ), (1.36, 0.58, 0.14 + 0.1), "teal", solid=True, pics={"s": k["shut"], "n": k["shut"]}, sides="nsewud")
    b.pad(5.03, 5.67, -2.52, -1.88, "concrete", edge="kerb", sides="nsew")
    b.block((5.35, 0.85, -2.2), (0.24, 1.62, 0.42), "red", solid=True, pics={"e": k["air"], "w": k["air"]})

    # --- the office inside ---
    b.block((0.55, 0.5, -4.85), (1.95, 0.92, 0.74), "teal", solid=True, pics={"s": k["counter"], "n": k["counter"]}, sides="nsew")
    b.block((0.55, 0.99, -4.85), (2.05, 0.06, 0.82), "top", sides="nsewud")
    b.block((0.85, 1.18, -4.85), (0.42, 0.32, 0.38), "iron", solid=True, sides="nsewu")
    b.block((3.86, 0.5, -4.8), (0.76, 0.92, 1.5), "red", solid=True, pics={"w": k["soda"]}, sides="nswu")
    b.block((3.45, 0.64, -0.55), (0.96, 1.2, 0.48), "iron", solid=True, pics={"n": k["oil"], "s": k["oil"]}, sides="nsewu")
    b.show("s", -1.5, 0.5, 2.36, 3.52, Z0 + T + 0.04, k["map"])
    b.block((1.35, CO - 0.05, -2.5), (1.8, 0.1, 0.26), "lamp", sides="nsewd")

    # --- the bay inside: the door up on its rails, the lift, tools, tyres ---
    b.block((-6.7, 3.5, -2.35), (3.52, 0.08, 3.2), "cream", sides="nsewud")
    b.block((-6.7, CB - 0.05, -4.9), (2.4, 0.1, 0.26), "lamp", sides="nsewd")
    b.turned(-6.7, -3.7, [(0.04, 0.24), (0.14, 0.24)], "chrome", n=8)
    for x in (-7.55, -5.85):
        b.block((x, 0.09, -3.7), (0.34, 0.1, 3.9), "red", solid=True)
    b.block((-10.5, 0.54, -5.55), (0.66, 1.0, 1.36), "red", solid=True, pics={"e": k["tools"]}, sides="nseu")
    b.show("s", -10.7, -8.2, 1.3, 2.4, Z0 + T + 0.04, k["board"])
    b.turned(-10.42, -1.3, [(0.04, 0.34), (1.0, 0.34)], "tyres", n=8, solid=0.8)
    b.turned(-10.42, -2.1, [(0.04, 0.34), (0.52, 0.34)], "tyres", n=8, solid=0.8)

    notes = ("Oxgate's filling station, 1958: 22.6 x 14.6 m over all, a lube bay 4.7 m tall with its 3.60 x 3.32 m door up, an enamel and "
             "glass office 4.1 m tall, a canopy with 4.44 m clear over two pumps, and a round sign to 7.1 m. Step free: a front door 1.30 x "
             "2.28 m, a back door 1.25 x 2.22 m and a way through to the bay 1.25 x 2.25 m. One image, 1024 across, painted by the script; "
             "the brick is the role `wall`, for the game to tint. The two rooms are a part of their own, `inside`.")

    def far(f):
        f.poly([(-2.5, 0.04, 7.2), (10.9, 0.04, 7.2), (10.9, 0.04, ZO), (-2.5, 0.04, ZO)], (0, 1, 0), proud=0.01, deep=0.05)
        f.box(X0, XM, 0, RB, Z0, ZB, "nsew", proud=0.15, deep=0.3)
        f.box(XM, X1, 0, RO, Z0, ZO, "nsew", proud=0.15, deep=0.3)
        f.poly([(X0, RB, ZB), (XM, RB, ZB), (XM, RB, Z0), (X0, RB, Z0)], (0, 1, 0), proud=0.05, deep=0.4)
        f.poly([(XM, RO, ZO), (X1, RO, ZO), (X1, RO, Z0), (XM, RO, Z0)], (0, 1, 0), proud=0.05, deep=0.4)
        f.box(KX0, KX1, KY0, KY1, KZ0, KZ1, "nsewud", proud=0.1, deep=0.1)
        for x in (0.95, 7.45):
            f.box(x - 0.16, x + 0.16, 0, KY0, KZ - 0.16, KZ + 0.16, "nsew", proud=0.05, deep=0.1)
        for x in (2.45, 5.95):
            f.box(x - 0.43, x + 0.43, 0, 1.8, KZ - 0.26, KZ + 0.26, "nsew", proud=0.05, deep=0.1)
        f.poly([(PX - 0.1, 0, PZ + 0.1), (PX + 0.1, 0, PZ + 0.1), (PX + 0.1, 5.3, PZ + 0.1), (PX - 0.1, 5.3, PZ + 0.1)], (0, 0, 1), proud=0.3, deep=0.3)
        f.poly([(PX - 0.1, 0, PZ - 0.1), (PX + 0.1, 0, PZ - 0.1), (PX + 0.1, 5.3, PZ - 0.1), (PX - 0.1, 5.3, PZ - 0.1)], (0, 0, -1), proud=0.3, deep=0.3)
        for v in (1, -1):
            f.poly([(PX + PR * math.cos(math.tau * (i + 0.5) / 8), PY + PR * math.sin(math.tau * (i + 0.5) / 8), PZ + 0.13 * v) for i in range(8)], (0, 0, v), proud=0.05, deep=0.05)
    b.finish(notes, tints={"wall": "#a87a5c"}, shots=(("front", 32, 13, 0.92), ("back", 212, 16, 0.92)), middle=(0.4, 2.6, 0.2), far=far,
             eyes=((3.0, 1.7, 18.0, 350), (4.2, 1.7, 7.0, 340), (-0.9, 1.7, -0.6, 25), (3.0, 1.7, -4.0, 285), (-6.7, 1.7, 3.5, 0), (-5.0, 1.7, -0.9, 325), (13.5, 1.7, 1.0, 270), (2.4, 1.7, -14.0, 190)))


if __name__ == "__main__":
    build()
