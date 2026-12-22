"""The look test's painted twin of `oxgate_bank_tower` (24.00 x 35.00 m, ten storeys, 48.20 m to the spire).

Same outside size and steps, same open portal, same walkable banking hall and exactly the same solid shape as
today's model, which is not changed. The piers, ledges, setbacks, lantern and everything a hand can reach are
shapes; the stone, windows, spandrels, frieze, grille, vault door and stains are painted into one 1024 x 1280
image made below from numbers and a seed. One material; the outside is one draw and the banking hall, a part of its own, another.
Its far copy, oxgate_bank_tower_painted_far, is made here too, from the near one's own faces.

The shaft's 144 windows are twelve painted storeys dealt out in runs by a seed, some turned over, so no floor reads as
a copy of the next.

Run with:  python3 art/build.py oxgate_bank_tower_painted
Writes mods/base/models/oxgate_bank_tower_painted.glb, art/data/oxgate_bank_tower_painted.json and
art/data/oxgate_bank_tower_painted_sheet.png (the image). Used by art/look_test.py; not in the game.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np

from oc_painter import far_model, Sheet, Skin, borrow_solid, export_painted, flip, glows, mix, pane, ramp

NAME = "oxgate_bank_tower_painted"
PNG = os.path.join(HERE, "data", NAME + "_sheet.png")

STONE, JOINT, LIT = "#f1e6ce", "#bca886", "#fff7e2"
STAIN, SOOT, NIGHT = "#7d5f42", "#5a4c44", "#17181e"
BRONZE, BRONZE_LIT, BRONZE_DARK = "#4d4636", "#9c8a5c", "#25221c"
VERDI, VERDI_LIT, VERDI_DARK = "#4c6a5f", "#8fb09c", "#263a35"
BRASS, BRASS_LIT, BRASS_DARK = "#c4963f", "#f6d98a", "#6b4a1c"
GRANITE = "#57565a"
GREEN = "#3d5e4e"
WOOD = "#6b3c26"


# ------------------------------------------------------------------ painting
def ashlar(r, h=0.65, w=1.30, x0=0.0, y0=0.0, vary=0.018, chance=0.32):
    r.blocks(STONE, w, h, 0.030, JOINT, vary=vary, tints=("#e8dbbf", "#f7eed9", "#e6dac3", "#ecdcbd"), chance=chance, lip=0.035, x0=x0, y0=y0)
    r.mottle(2.0, 1.4, 0.05)
    r.mottle(0.25, 0.9, 0.03)


CELL_W, CELL_H = 3.0, 3.8


def storey(column, y, kind):
    """One window of the shaft and the bronze panel over it, 3.0 x 3.8 m."""
    r = column.part(0, y, 96, 122, CELL_W, CELL_H, name="office" if kind != 6 else "lawyer")
    c = CELL_W / 2
    r.fill("#ecdfc5")
    r.mottle(0.8, 0.8, 0.05)
    x0, x1, y0, y1 = c - 1.05, c + 1.05, 0.72, 2.97
    # the ribbon runs the whole height: bronze gone green
    r.fill(VERDI, r.box(x0, 0, x1, CELL_H))
    r.mottle(0.5, 0.9, 0.07)
    # window: two sashes a side
    r.fill(BRONZE_DARK, r.box(x0, y0, x1, y1))
    blind = ((0.0, 0.0), (0.35, 0.35), (0.6, 0.2), (0.0, 0.5), (0.25, 0.0), (0.8, 0.8), (0.0, 0.0), (0.45, 0.1), (0.15, 0.6), (0.0, 0.3), (0.5, 0.5),
             (0.2, 0.2), (0.0, 0.0), (0.7, 0.35))[kind]
    glow = {3: 0.55, 9: 0.45}.get(kind, 0.0)
    for k, (a, b) in enumerate(((x0 + 0.07, c - 0.045), (c + 0.045, x1 - 0.07))):
        pane(r, a, y0 + 0.08, b, y1 - 0.06, blind[k], seed_x=kind * 1.3 + k, warm=glow)
        meet = y0 + 1.15
        r.fill(BRONZE, r.box(a, meet - 0.03, b, meet + 0.03))
        r.fill(BRONZE_LIT, r.box(a, meet + 0.005, b, meet + 0.03), 0.6)
    r.fill(BRONZE_LIT, r.box(c - 0.045, y0, c - 0.015, y1), 0.6)
    if kind in (4, 11):                                                          # an air conditioner with its rust
        q = c + 0.16 if kind == 4 else c - 0.86
        r.fill("#cfc6b2", r.box(q, y0 + 0.07, q + 0.66, y0 + 0.44))
        for k in range(5):
            r.fill("#6d675c", r.box(q + 0.04, y0 + 0.13 + 0.055 * k, q + 0.62, y0 + 0.155 + 0.055 * k))
    if kind == 6:                                                               # gilt on the glass
        r.letters("COLE", c - 0.52, y0 + 0.52, 0.25, "#e6bd5e", thick=0.24, thin=0.15, serif=False, gap=0.2)
        r.letters("LAW", c + 0.54, y0 + 0.52, 0.25, "#e6bd5e", thick=0.24, thin=0.15, serif=False, gap=0.2)
    if kind == 12:                                                              # a sash thrown up, a curtain blown out
        r.fill(NIGHT, r.box(x0 + 0.08, y0 + 0.09, c - 0.05, y0 + 0.75))
        r.fill("#efe3c6", r.poly([(x0 + 0.10, y0 + 0.75), (x0 + 0.42, y0 + 0.75), (x0 + 0.30, y0 + 0.2), (x0 + 0.16, y0 + 0.12)]), 0.9)
    m = r.box(x0, y0, x1, y1)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.03, 0.45)), NIGHT, 0.68)
    r.shade(m * (1 - ramp(np.minimum(r.X - x0, x1 - r.X), 0.0, 0.12)), NIGHT, 0.5)
    # spandrel: a fan of raised rays, wrapped from the top of this storey to the foot of the next
    for base in (0.0, CELL_H):
        lo, hi = base - 0.83, base + 0.58
        r.raised(x0 + 0.06, lo + 0.06, x1 - 0.06, hi - 0.04, 0.05, lit=VERDI_LIT, dark=VERDI_DARK, a=0.7)
        r.raised(x0 + 0.17, lo + 0.18, x1 - 0.17, hi - 0.16, 0.035, lit=VERDI_LIT, dark=VERDI_DARK, a=0.6, sunk=True)
        inner = r.box(x0 + 0.21, lo + 0.22, x1 - 0.21, hi - 0.20)
        for k in range(-4, 5):
            a = math.radians(90 + k * 19)
            fx, fy = c + math.cos(a) * 1.5, lo + 0.22 + math.sin(a) * 1.5
            r.fill(VERDI_DARK, inner * r.line(c + 0.03, lo + 0.20, fx + 0.03, fy - 0.02, 0.085), 0.55)
            r.fill(VERDI_LIT, inner * r.line(c, lo + 0.22, fx, fy, 0.055), 0.75)
        r.fill(VERDI_DARK, inner * r.oval(c, lo + 0.22, 0.36, 0.36))
        r.fill(BRASS, inner * r.oval(c, lo + 0.22, 0.29, 0.29), 0.85)
        r.fill(BRASS_LIT, inner * r.oval(c - 0.03, lo + 0.27, 0.16, 0.16), 0.6)
    # stone sill, its shadow, and green water-marks down the stone from the bronze
    r.fill(LIT, r.box(x0 - 0.10, y0 - 0.14, x1 + 0.10, y0))
    r.shade(r.box(x0 - 0.10, y0 - 0.14, x1 + 0.10, y0 - 0.10), STAIN, 0.6)
    r.shade(r.box(x0 - 0.08, y0 - 0.40, x1 + 0.08, y0 - 0.14) * ramp(r.Y, y0 - 0.40, y0 - 0.14), NIGHT, 0.5)
    for s in (x0 - 0.09, x1 + 0.09):
        r.drip(s, y0 - 0.12, r.rng.uniform(0.5, 1.0), 0.07, STAIN, 0.5)
        r.drip(s, y0 - 0.12 + CELL_H, r.rng.uniform(0.5, 1.3), 0.07, STAIN, 0.5)
    r.shade(1 - ramp(np.minimum(r.X, CELL_W - r.X), 0.0, 0.26), SOOT, 0.30)        # the piers' shade
    return r


def pier(sheet):
    """A stone pier three storeys high: reeded edges, courses, rain marks. Laid twice up the shaft, the upper one
    turned over, so nothing breaks at the join."""
    r = sheet.place(48, 366, 1.24, 11.4, name="pier between the windows")
    ashlar(r, h=0.76, w=2.48, x0=0.62, vary=0.012, chance=0.25)
    for s in (0.14, 1.04):
        for k in range(2):
            x = s + k * 0.075 - (0.02 if s > 1 else 0)
            r.shade(r.box(x, 0, x + 0.035, 11.4), STAIN, 0.65)
            r.light(r.box(x + 0.035, 0, x + 0.06, 11.4), "#fff6da", 0.45)
    r.shade(r.box(1.17, 0, 1.24, 11.4), SOOT, 0.3)
    r.light(r.box(0, 0, 0.06, 11.4), "#fff6da", 0.35)
    r.shade(np.clip(r.noise(0.16, 5.0, 2) * 2 - 0.85, 0, 1) * r.box(0.26, 0, 1.0, 11.4), STAIN, 0.30)      # rain, good either way up
    return r


BAY_W, BAY_H, BAY_Y = 4.4, 6.52, 1.40


def base_bay(sheet, x, lamp):
    """A tall banking-hall window in its stone wall, from the granite's top (1.40) to the belt course (7.92)."""
    r = sheet.place(200, 296, BAY_W, BAY_H, name="ground floor window" + (" with a lamp" if lamp else ""))
    c = BAY_W / 2
    ashlar(r, h=0.66, w=1.46, x0=c - 0.73, y0=-0.02)
    x0, x1, y0, y1 = c - 1.12, c + 1.12, 0.10, 5.05
    # moulded frame with a stepped head
    r.fill("#f2e7cc", r.box(x0 - 0.24, 0, x1 + 0.24, y1 + 0.24))
    r.fill("#f2e7cc", r.box(c - 0.85, y1 + 0.2, c + 0.85, y1 + 0.46))
    r.fill("#f2e7cc", r.box(c - 0.45, y1 + 0.4, c + 0.45, y1 + 0.68))
    r.raised(x0 - 0.24, 0, x1 + 0.24, y1 + 0.24, 0.045)
    r.raised(c - 0.85, y1 + 0.24, c + 0.85, y1 + 0.46, 0.035)
    r.raised(c - 0.45, y1 + 0.46, c + 0.45, y1 + 0.68, 0.035)
    r.shade(r.box(x0 - 0.16, 0, x0 - 0.12, y1 + 0.12), STAIN, 0.6)
    r.shade(r.box(x1 + 0.12, 0, x1 + 0.16, y1 + 0.12), STAIN, 0.6)
    for k in range(-2, 3):                                                      # a carved fan in the head
        r.shade(r.line(c, y1 + 0.28, c + k * 0.17, y1 + 0.62, 0.04), STAIN, 0.6)
    r.fill(BRONZE_DARK, r.box(x0 - 0.06, y0 - 0.02, x1 + 0.06, y1 + 0.05))
    r.fill(BRONZE, r.box(x0, y0, x1, y1))
    r.mottle(0.4, 1.5, 0.04)
    cols, rows = (x0 + 0.08, c - 0.05, c + 0.05, x1 - 0.08), (y0 + 0.10, 1.72, 1.86, 3.42, 3.56, y1 - 0.08)
    m = np.zeros((r.ny, r.nx), np.float32)
    for i in (0, 2):
        for j in (0, 2, 4):
            m = np.maximum(m, r.box(cols[i], rows[j], cols[i + 1], rows[j + 1]))
    glows(r, x0, y0, x1, y1)
    # the whole window is one picture seen through its bars: the hall inside, the street thrown back over it
    t = (r.Y - y0) / (y1 - y0)
    r.fill("#1c272c", m)
    r.fill("#64858c", m * ramp(t, 0.30, 1.05), 0.85)
    sky = 2.35 + 0.45 * np.sign(np.sin(r.X * 2.3 + (1.0 if lamp else 0))) + 0.22 * np.sign(np.sin(r.X * 5.1 + 0.6))
    r.fill("#2c3536", m * (r.Y < sky), 0.80)
    for k in range(9):                                                          # windows in the building over the road
        px, py = x0 + 0.2 + 0.52 * (k % 4), 1.0 + 0.42 * (k // 4)
        r.fill("#56625f", m * r.box(px, py, px + 0.16, py + 0.24) * (r.Y < sky - 0.1), 0.6)
    if lamp:                                                                    # a chandelier, and the gold it throws
        r.fill("#c98f45", m * r.oval(c + 0.1, 3.5, 1.1, 1.3, 0.9), 0.50)
        for dx, dy in ((-0.42, 0), (-0.21, -0.09), (0, -0.12), (0.21, -0.09), (0.42, 0)):
            r.fill("#ffe6a4", m * r.oval(c + 0.12 + dx, 3.86 + dy, 0.075, 0.095))
        r.fill("#3a2a1a", m * r.line(c - 0.35, 3.72, c + 0.60, 3.72, 0.04))
    else:                                                                       # a half-drawn shade
        q = m * r.box(x0, 4.05, x1, y1)
        r.fill("#cdb887", q, 0.92)
        r.shade(q * ramp(r.Y, 4.5, y1), NIGHT, 0.6)
        r.shade(m * r.box(x0, 3.92, x1, 4.05), NIGHT, 0.6)
    s = (r.X - x0) + (r.Y - y0) * 0.5
    for a, w, al in ((1.55, 0.34, 0.34), (2.15, 0.09, 0.28), (3.4, 0.42, 0.30), (4.05, 0.08, 0.24)):
        r.light(m * np.clip(1 - np.abs(s - a) / w, 0, 1) ** 0.7, "#d3e6e4", al)
    for i in (0, 2):
        for j in (0, 2, 4):
            r.shade(r.box(cols[i], rows[j], cols[i + 1], rows[j + 1]) * (1 - ramp(np.minimum(np.minimum(r.X - cols[i], cols[i + 1] - r.X), rows[j + 1] - r.Y), 0, 0.13)), NIGHT, 0.55)
    for y in (1.72, 3.42):                                                      # transoms, with a row of little bosses
        r.fill(BRONZE_LIT, r.box(x0, y + 0.10, x1, y + 0.14), 0.8)
        for k in range(12):
            r.fill(BRONZE_LIT, r.oval(x0 + 0.13 + k * 0.18, y + 0.055, 0.03, 0.03), 0.7)
    for px in (x0 + 0.02, c - 0.045, x1 - 0.07):
        r.fill(BRONZE_LIT, r.box(px, y0, px + 0.025, y1), 0.6)
    r.shade(r.box(x0, y0, x1, y1) * (1 - ramp(y1 - r.Y, 0.05, 0.8)), NIGHT, 0.62)
    # weather: soot under the belt course, rain off the head, dust on the sill
    r.shade(ramp(r.Y, 5.5, BAY_H), SOOT, 0.42)
    for px, ln, w, a in ((x0 - 0.22, 3.4, 0.12, 0.5), (x1 + 0.22, 2.6, 0.12, 0.5), (0.25, 4.5, 0.14, 0.35), (4.1, 3.2, 0.12, 0.35)):
        r.drip(px, 5.2 if 0.6 < px < 3.8 else BAY_H, ln, w, STAIN, a)
    r.shade((1 - ramp(r.Y, 0.0, 1.1)) * (0.4 + 0.6 * r.noise(0.5, 0.4)), SOOT, 0.35)
    return r


def hall_bay(sheet):
    """The same window from inside the hall: daylight in it, pilaster, green marble below. 4.4 x 7.46 m."""
    r = sheet.place(192, 320, 4.4, 7.46, name="banking hall wall")
    c = 2.2
    r.fill("#e9dfc8")
    r.mottle(1.2, 1.0, 0.05)
    x0, x1, y0, y1 = c - 1.12, c + 1.12, 1.36, 6.36
    r.fill("#d6c7a4", r.box(x0 - 0.22, y0, x1 + 0.22, y1 + 0.22))
    r.raised(x0 - 0.22, y0, x1 + 0.22, y1 + 0.22, 0.05)
    r.fill("#dfe8dc", r.box(x0, y0, x1, y1))
    r.fill("#a9c3c4", r.box(x0, y0, x1, y1) * ramp(r.Y, 2.6, 6.4), 0.8)
    r.fill("#a89a80", r.box(x0, y0, x1, y1) * (r.Y < 3.0 + 0.5 * np.sign(np.sin(r.X * 3.3))), 0.55)
    for px in (x0, c - 0.05, x1 - 0.10):
        r.fill(BRONZE, r.box(px, y0, px + 0.10, y1))
    for py in (y0, 3.05, 4.75, y1 - 0.10):
        r.fill(BRONZE, r.box(x0, py, x1, py + 0.10))
    for px in (0.0, 3.92):                                                      # half pilasters at the joins
        q = r.box(px, 1.3, px + 0.48, 7.46)
        r.fill("#f2ead6", q)
        for k in range(3):
            r.shade(r.box(px + 0.08 + k * 0.14, 1.5, px + 0.11 + k * 0.14, 6.7), STAIN, 0.5)
        r.fill(BRASS, r.box(px, 6.80, px + 0.48, 6.96))
        r.fill(BRASS_LIT, r.box(px, 6.90, px + 0.48, 6.94), 0.8)
    q = r.box(0, 0, 4.4, 1.30)
    r.fill(GREEN, q)
    for k in range(16):                                                         # veins
        a, b = r.rng.uniform(0, 4.4), r.rng.uniform(0.1, 1.2)
        r.fill("#93b09a", q * r.line(a, b, a + r.rng.uniform(-0.6, 0.6), b + r.rng.uniform(-0.4, 0.4), 0.02, 0.02), 0.6)
    r.fill("#1f332a", r.box(0, 0, 4.4, 0.16))
    r.fill(BRASS, r.box(0, 1.26, 4.4, 1.33))
    r.fill(BRASS_LIT, r.box(0, 1.30, 4.4, 1.325), 0.8)
    r.shade(ramp(r.Y, 6.6, 7.46), STAIN, 0.45)
    return r


def crown_bay(sheet, x, mw, mh, y0, y1, w, brass):
    """A window of the ninth or tenth floor, wall and all."""
    r = sheet.place(148, 160, mw, mh, name="top floor window" if brass else "ninth floor window")
    c = mw / 2
    ashlar(r, h=0.60, w=1.28, x0=c - 0.64)
    x0, x1 = c - w / 2, c + w / 2
    r.fill("#f4e9cf", r.box(x0 - 0.20, y0 - 0.05, x1 + 0.20, y1 + 0.22))
    r.raised(x0 - 0.20, y0 - 0.05, x1 + 0.20, y1 + 0.22, 0.045)
    r.fill(BRONZE_DARK, r.box(x0, y0, x1, y1))
    for k, (a, b) in enumerate(((x0 + 0.07, c - 0.05), (c + 0.05, x1 - 0.07))):
        pane(r, a, y0 + 0.08, b, y1 - 0.07, (0.3, 0.0)[k] if brass else (0.0, 0.55)[k], seed_x=k + mw)
    col, lit = (BRASS, BRASS_LIT) if brass else (BRONZE, BRONZE_LIT)
    r.fill(col, r.box(c - 0.05, y0, c + 0.05, y1))
    r.fill(lit, r.box(c - 0.05, y0, c - 0.015, y1), 0.8)
    r.fill(col, r.box(x0, y0 + (y1 - y0) * 0.5, x1, y0 + (y1 - y0) * 0.5 + 0.07))
    r.shade(r.box(x0, y0, x1, y1) * (1 - ramp(y1 - r.Y, 0.03, 0.5)), NIGHT, 0.65)
    r.fill(LIT, r.box(x0 - 0.14, y0 - 0.15, x1 + 0.14, y0))
    r.shade(r.box(x0 - 0.12, y0 - 0.42, x1 + 0.12, y0 - 0.15) * ramp(r.Y, y0 - 0.42, y0 - 0.15), NIGHT, 0.42)
    for s in (x0 - 0.1, x1 + 0.1, c + 0.3):
        r.drip(s, y0 - 0.14, r.rng.uniform(0.3, 0.6), 0.09, STAIN, 0.55)
    for px in (0.0, mw):                                                        # fluted strips at the joins
        for k in range(-3, 4):
            r.shade(r.box(px + k * 0.11 - 0.02, 0.4, px + k * 0.11 + 0.02, mh - 0.6), STAIN, 0.55)
            r.light(r.box(px + k * 0.11 + 0.02, 0.4, px + k * 0.11 + 0.045, mh - 0.6), "#fff6da", 0.45)
    r.shade(ramp(r.Y, mh - 0.9, mh - 0.1), SOOT, 0.45)
    r.shade(1 - ramp(r.Y, 0.0, 0.7), SOOT, 0.30)
    return r


def portal(sheet):
    """The grille over the way in: a rising sun in brass on dark glass, 3.2 x 2.76 m."""
    r = sheet.place(186, 160, 3.2, 2.76, name="sun over the front door")
    pane(r, 0, 0, 3.2, 2.76, 0.0, warm=0.75)
    r.shade(np.ones((1, 1), np.float32), "#8a7a68", 0.35)
    for k in range(-5, 6):
        a = math.radians(90 + k * 16.5)
        fx, fy = 1.6 + math.cos(a) * 3.4, 0.36 + math.sin(a) * 3.4
        r.fill(BRASS_DARK, r.line(1.63, 0.33, fx + 0.03, fy - 0.03, 0.095))
        r.fill(BRASS, r.line(1.6, 0.36, fx, fy, 0.065))
        r.fill(BRASS_LIT, r.line(1.59, 0.37, fx - 0.01, fy + 0.01, 0.022))
    for rad in (1.02, 1.72):
        d = np.sqrt((r.X - 1.6) ** 2 + (r.Y - 0.36) ** 2)
        r.fill(BRASS_DARK, (np.abs(d - rad + 0.03) < 0.045).astype(np.float32))
        r.fill(BRASS, (np.abs(d - rad) < 0.038).astype(np.float32))
        r.fill(BRASS_LIT, (np.abs(d - rad - 0.015) < 0.012).astype(np.float32))
    r.fill(BRASS_DARK, r.oval(1.62, 0.36, 0.60, 0.60))
    r.fill(BRASS, r.oval(1.6, 0.38, 0.55, 0.55))
    r.fill(BRONZE_DARK, r.oval(1.6, 0.38, 0.43, 0.43))
    r.fill(BRASS_LIT, r.oval(1.6, 0.38, 0.39, 0.39))
    r.fill("#33291c", r.line(1.6, 0.40, 1.6, 0.68, 0.045))                          # a clock: ten past ten, near enough
    r.fill("#33291c", r.line(1.6, 0.40, 1.80, 0.52, 0.05))
    r.fill(BRONZE, r.box(0, 0, 3.2, 0.36))
    r.raised(0, 0, 3.2, 0.36, 0.045, lit=BRONZE_LIT, dark=BRONZE_DARK, a=0.9)
    for k in range(11):
        r.fill(BRONZE_LIT, r.oval(0.2 + k * 0.28, 0.18, 0.06, 0.06), 0.8)
        r.fill(BRONZE_DARK, r.oval(0.215 + k * 0.28, 0.165, 0.035, 0.035), 0.8)
    r.shade(ramp(r.Y, 1.9, 2.76), NIGHT, 0.6)
    r.shade(1 - ramp(np.minimum(r.X, 3.2 - r.X), 0, 0.25), NIGHT, 0.45)
    return r


def vault(sheet):
    """The round steel door in its granite wall, 4.6 x 4.4 m."""
    r = sheet.place(167, 160, 4.6, 4.4, name="vault door")
    r.blocks("#6a686c", 1.15, 0.73, 0.03, "#3d3b40", vary=0.05, lip=0.04)
    r.mottle(0.3, 0.3, 0.06)
    cx, cy = 2.3, 1.92
    d = np.sqrt((r.X - cx) ** 2 + (r.Y - cy) ** 2)
    slant = ((r.X - cx) * -0.6 + (r.Y - cy) * 0.8) / 1.7
    def ring(a, b, dark, lit):
        q = ((d >= a) & (d < b)).astype(np.float32)
        r.fill(dark, q)
        r.fill(lit, q * np.clip(0.5 + slant, 0, 1))
    r.shade(r.oval(cx + 0.10, cy - 0.12, 1.85, 1.80, 0.1), NIGHT, 0.7)
    ring(0, 1.72, "#4a5056", "#c9d0d0")
    ring(1.42, 1.50, "#23272b", "#5b6266")
    ring(0, 1.42, "#5d656b", "#b7bfc0")
    for k in range(18):
        a = math.tau * k / 18
        px, py = cx + math.cos(a) * 1.60, cy + math.sin(a) * 1.60
        r.fill("#33383c", r.oval(px + 0.015, py - 0.015, 0.065, 0.065))
        r.fill("#e4e8e4", r.oval(px, py, 0.045, 0.045))
    ring(1.02, 1.08, "#2c3034", "#7b8387")
    r.light((d < 1.0) * np.clip(np.cos(np.arctan2(r.Y - cy, r.X - cx) * 2 - 1.9), 0, 1) ** 3, "#ffffff", 0.35)     # brushed steel
    for k in range(5):                                                          # the brass wheel
        a = math.tau * k / 5 + 0.3
        r.fill(BRASS_DARK, r.line(cx + 0.03, cy - 0.03, cx + math.cos(a) * 0.68 + 0.03, cy + math.sin(a) * 0.68 - 0.03, 0.10))
        r.fill(BRASS, r.line(cx, cy, cx + math.cos(a) * 0.68, cy + math.sin(a) * 0.68, 0.075))
        r.fill(BRASS_LIT, r.oval(cx + math.cos(a) * 0.70, cy + math.sin(a) * 0.70, 0.085, 0.085))
    ring(0.46, 0.53, BRASS_DARK, BRASS_LIT)
    ring(0, 0.17, BRASS_DARK, BRASS_LIT)
    for y in (0.95, 2.70):                                                      # hinges
        r.fill("#30353a", r.box(0.30, y, 1.05, y + 0.32))
        r.fill("#98a1a4", r.box(0.30, y + 0.10, 1.05, y + 0.29))
    r.letters("VAULT", 2.3, 3.86, 0.30, BRASS_LIT, thick=0.22, thin=0.12, gap=0.4, shade="#2a2420", shade_off=(0.08, -0.08))
    r.shade(1 - ramp(r.Y, 0, 0.5), NIGHT, 0.5)
    return r


def lift(sheet):
    r = sheet.place(85, 160, 1.7, 3.30, name="lift doors")
    r.fill("#d9ccb0")
    r.fill(BRONZE, r.box(0, 0, 1.7, 2.80))
    r.mottle(0.2, 1.2, 0.08)
    for s in (0, 1):
        a = 0.10 + s * 0.77
        r.raised(a, 0.05, a + 0.73, 2.70, 0.04, lit=BRONZE_LIT, dark=BRONZE_DARK, a=0.8)
        for k in range(6):                                                      # chevrons climbing to the crack between the doors
            y = 0.35 + k * 0.36
            x0, x1 = (a + 0.08, a + 0.66)
            up = 0.22 if s == 0 else -0.22
            r.fill(BRASS_DARK, r.line(x0, y + 0.10 - up / 2 - 0.03, x1, y + 0.10 + up / 2 - 0.03, 0.06))
            r.fill(BRASS, r.line(x0, y + 0.10 - up / 2, x1, y + 0.10 + up / 2, 0.05))
    r.fill(NIGHT, r.box(0.835, 0, 0.865, 2.75))
    r.fill(BRASS, r.oval(0.85, 2.88, 0.38, 0.34) * (r.Y > 2.88))
    r.fill("#f7ecce", r.oval(0.85, 2.88, 0.31, 0.27) * (r.Y > 2.88))
    r.fill("#7c2a1c", r.line(0.85, 2.89, 0.66, 3.06, 0.035))
    r.shade(1 - ramp(r.Y, 0, 0.4), NIGHT, 0.5)
    return r


def leaf(sheet):
    r = sheet.place(70, 160, 1.4, 3.30, name="front door leaf")
    r.fill(BRONZE)
    r.mottle(0.2, 1.0, 0.08)
    pane(r, 0.20, 1.10, 1.20, 3.05, 0.0, warm=0.35, lights=False)
    r.raised(0.16, 1.06, 1.24, 3.09, 0.04, lit=BRONZE_LIT, dark=BRONZE_DARK, a=0.9, sunk=True)
    for k in range(-2, 3):
        r.fill(BRASS, r.line(0.7, 1.15, 0.7 + k * 0.24, 3.0, 0.035))
    r.raised(0.16, 0.30, 1.24, 0.92, 0.04, lit=BRONZE_LIT, dark=BRONZE_DARK, a=0.9)
    r.fill(BRASS, r.box(0.05, 0.02, 1.35, 0.22))
    r.fill(BRASS_LIT, r.box(1.27, 1.10, 1.33, 1.75))
    return r


def tar(sheet):
    r = sheet.place(110, 110, 8.0, 8.0, name="roof")
    r.fill("#6e685e")
    r.mottle(2.0, 2.0, 0.16)
    r.mottle(0.25, 0.25, 0.07)
    r.fill("#a39a88", r.oval(5.4, 2.4, 1.7, 1.1, 0.5) * (0.4 + 0.6 * r.noise(0.8, 0.8)), 0.55)
    for x in (0.0, 2.7, 5.3, 8.0):
        r.fill("#2e2b2a", r.line(x, 0, x + 0.03, 8, 0.22, 0.06), 0.75)
    for _ in range(8):
        a, y = r.rng.uniform(0, 6.5), r.rng.uniform(0.5, 7.5)
        r.fill("#302d2b", r.line(a, y, a + r.rng.uniform(0.8, 2.4), y + r.rng.uniform(-0.4, 0.4), r.rng.uniform(0.12, 0.28), 0.06), 0.55)
    return r


def ceiling(sheet):
    """One coffer of the hall's ceiling: cream and gold, 5.76 x 6.5 m."""
    r = sheet.place(110, 110, 5.76, 6.5, name="hall ceiling")
    r.fill("#e3d7ba")
    r.raised(0.0, 0.0, 5.76, 6.5, 0.20)
    r.fill("#d2c29c", r.box(0.55, 0.55, 5.21, 5.95))
    r.raised(0.55, 0.55, 5.21, 5.95, 0.12, sunk=True)
    r.fill(BRASS, np.maximum(r.box(0.80, 0.80, 4.96, 5.70) - r.box(0.90, 0.90, 4.86, 5.60), 0), 0.8)
    r.fill("#6f8f86", r.box(0.95, 0.95, 4.81, 5.55), 0.55)
    for k in range(16):
        a = math.tau * k / 16
        r.fill(BRASS, r.line(2.88, 3.25, 2.88 + math.cos(a) * 1.2, 3.25 + math.sin(a) * 1.2, 0.09), 0.85)
    r.fill("#f5e6bd", r.oval(2.88, 3.25, 0.62, 0.62))
    r.fill(BRASS, r.oval(2.88, 3.25, 0.34, 0.34))
    return r


def lantern(sheet):
    r = sheet.place(110, 50, 5.0, 2.06, name="lantern on the roof")
    r.fill("#e9b14e")
    r.light(r.oval(2.5, 1.0, 2.4, 1.0, 0.8), "#fff0b8", 0.75)
    for k in range(11):
        r.fill(BRASS_DARK, r.box(k * 0.5 - 0.035, 0, k * 0.5 + 0.035, 2.06))
    for y in (0.0, 0.66, 1.34, 1.98):
        r.fill(BRASS_DARK, r.box(0, y, 5.0, y + 0.08))
    r.shade(ramp(r.Y, 1.5, 2.06), STAIN, 0.4)
    return r


def desk(sheet, x, y, w, h, mw, mh, green):
    """A counter's front: panels, a top edge, a kicked foot."""
    r = sheet.place(w, h, mw, mh, name="teller counter" if green else "writing desk")
    r.fill(GREEN if green else WOOD)
    r.mottle(0.5, 0.4, 0.10)
    n = 4 if green else 3
    for k in range(n):
        a = 0.08 + k * (mw - 0.08) / n
        b = a + (mw - 0.08) / n - 0.08
        r.raised(a, 0.18, b, mh - 0.16, 0.04, sunk=True, lit="#9dbda6" if green else "#b9784c", dark="#14221b" if green else "#22100a")
        if green:
            r.fill(BRASS, r.oval((a + b) / 2, mh * 0.5, 0.15, 0.15))
            r.fill(BRASS_LIT, r.oval((a + b) / 2 - 0.02, mh * 0.5 + 0.02, 0.08, 0.08))
            for _ in range(5):
                px, py = r.rng.uniform(a, b), r.rng.uniform(0.2, mh - 0.2)
                r.fill("#93b09a", r.line(px, py, px + r.rng.uniform(-0.3, 0.3), py + r.rng.uniform(-0.2, 0.2), 0.02, 0.015), 0.6)
    r.fill("#1c2a22" if green else "#2c160e", r.box(0, 0, mw, 0.12))
    r.fill(BRASS if green else "#8f5638", r.box(0, mh - 0.09, mw, mh - 0.03))
    return r


def marble(sheet):
    """The hall's floor, 4.6 m square: cream slabs, green corners, laid turned over so the corners meet as diamonds."""
    r = sheet.place(128, 128, 4.6, 4.6, name="hall floor")
    r.blocks("#e6dcc6", 1.15, 1.15, 0.025, "#a99a80", vary=0.03, offset=0.0, tints=("#ddd0b6", "#efe6d2"), chance=0.5)
    for _ in range(26):
        a, b = r.rng.uniform(0, 4.6), r.rng.uniform(0, 4.6)
        r.fill("#b9a98c", r.line(a, b, a + r.rng.uniform(-0.9, 0.9), b + r.rng.uniform(-0.6, 0.6), 0.025, 0.025), 0.5)
    for cx in (0, 4.6):
        for cy in (0, 4.6):
            q = (np.abs(r.X - cx) + np.abs(r.Y - cy) < 0.80).astype(np.float32)
            r.fill(BRASS, (np.abs(r.X - cx) + np.abs(r.Y - cy) < 0.88).astype(np.float32))
            r.fill(GREEN, q)
    r.mottle(1.2, 1.2, 0.06)
    r.light(r.oval(2.3, 2.3, 1.9, 1.9, 0.9), "#fff4d8", 0.16)
    return r


def penthouse(sheet):
    r = sheet.place(200, 120, 6.0, 3.6, name="penthouse vents")
    ashlar(r, h=0.60, w=1.2)
    for a in (0.7, 3.5):
        r.fill("#6c675c", r.box(a, 0.7, a + 1.8, 2.7))
        for k in range(13):
            y = 0.76 + k * 0.148
            r.fill("#a29b8a", r.box(a + 0.06, y + 0.05, a + 1.74, y + 0.11))
            r.shade(r.box(a + 0.06, y, a + 1.74, y + 0.05), NIGHT, 0.7)
        r.raised(a - 0.08, 0.62, a + 1.88, 2.78, 0.07)
        for k in range(4):
            r.drip(a + 0.2 + k * 0.45, 0.62, 0.55, 0.09, "#8a4a26", 0.55)
    r.shade(ramp(r.Y, 2.8, 3.6), SOOT, 0.45)
    r.shade(1 - ramp(r.Y, 0, 0.6), SOOT, 0.4)
    return r


def alley_window(sheet):
    r = sheet.place(80, 100, 2.1, 2.70, name="alley window")
    ashlar(r, h=0.65, w=1.3)
    r.fill("#3a3a36", r.box(0.15, 0.20, 1.95, 2.45))
    pane(r, 0.22, 0.27, 1.88, 2.38, 0.0)
    for k in range(7):
        r.fill("#25231f", r.box(0.30 + k * 0.24, 0.20, 0.35 + k * 0.24, 2.45))      # bars: it is a bank
    for y in (0.9, 1.7):
        r.fill("#25231f", r.box(0.15, y, 1.95, y + 0.05))
    r.fill(LIT, r.box(0.05, 0.05, 2.05, 0.20))
    r.shade(r.box(0.15, 2.0, 1.95, 2.45) * ramp(r.Y, 1.9, 2.45), NIGHT, 0.6)
    return r


def service_door(sheet):
    r = sheet.place(64, 114, 1.4, 2.5, name="alley door")
    r.fill("#6f7a80")
    r.mottle(0.3, 0.8, 0.10)
    r.raised(0.06, 0.05, 1.34, 2.44, 0.05, dark="#2c3236")
    for y in (0.35, 1.25, 2.15):
        for k in range(6):
            r.fill("#aab3b4", r.oval(0.17 + k * 0.21, y, 0.028, 0.028))
    r.fill("#e8d9a8", r.box(0.35, 1.52, 1.05, 1.88))
    r.letters("RING", 0.70, 1.60, 0.19, "#7c2a1c", thick=0.22, thin=0.16, serif=False, gap=0.16)
    r.fill("#8a4a26", (1 - ramp(r.Y, 0.0, 0.7)) * (r.noise(0.2, 0.2) > 0.5), 0.6)
    return r


def column(sheet):
    r = sheet.place(32, 128, 0.72, 6.3, name="hall column")
    r.fill("#efe6d0")
    r.mottle(0.5, 0.9, 0.09)
    for _ in range(14):
        a, b = r.rng.uniform(0, 0.72), r.rng.uniform(0, 6.3)
        r.fill("#c0ae8c", r.line(a, b, a + r.rng.uniform(-0.4, 0.4), b + r.rng.uniform(-0.8, 0.8), 0.03, 0.02), 0.6)
    r.fill(BRASS, r.box(0, 6.05, 0.72, 6.3))
    r.fill(BRASS_LIT, r.box(0, 6.18, 0.72, 6.24), 0.8)
    r.fill(BRASS, r.box(0, 0, 0.72, 0.14))
    return r


def swatches(sheet):
    out = {}
    for name, x, y, w, h, colour in (("brass", 504, 526, 48, 40, BRASS), ("wood", 552, 526, 48, 40, WOOD), ("green", 504, 566, 48, 44, GREEN),
                                     ("plain", 552, 566, 48, 44, "#efe4cb"), ("bronze", 504, 610, 48, 44, BRONZE), ("copper", 552, 610, 48, 44, "#7fa593")):
        r = sheet.place(w, h, 1.2, 1.1, name="plain " + {"plain": "stone"}.get(name, name))
        r.fill(colour)
        r.mottle(0.3, 0.3, 0.09)
        if name == "brass":
            r.light(r.box(0, 0.55, 1.2, 0.75), BRASS_LIT, 0.5)
            r.shade(1 - ramp(r.Y, 0, 0.4), BRASS_DARK, 0.6)
        if name == "copper":
            for k in range(9):
                r.drip(r.rng.uniform(0.1, 1.1), 1.1, r.rng.uniform(0.4, 1.0), 0.07, "#3f5f50", 0.6)
            r.fill(BRASS, r.box(0, 0.0, 1.2, 0.08))
        if name == "plain":
            r.shade(r.noise(0.2, 1.0, 2) ** 2, STAIN, 0.25)
        out[name] = r
    return out


def nave(sheet):
    """The green-bordered carpet of marble down the middle of the hall, half of it: 4.6 x 6.0 m, mirrored."""
    r = sheet.place(98, 128, 4.6, 6.0, name="hall carpet of marble")
    r.fill(GREEN)
    r.fill(BRASS, r.box(0.36, 0, 4.24, 5.64))
    r.fill("#e6dcc6", r.box(0.44, 0, 4.16, 5.56))
    for k in range(5):
        cy = 0.0 + k * 1.24
        for s, colour in ((0.72, BRASS), (0.65, GREEN), (0.40, "#e6dcc6"), (0.2, BRASS)):
            r.fill(colour, (np.abs(r.X - 2.3) * 0.62 + np.abs(r.Y - cy) < s).astype(np.float32) * r.box(0.44, 0, 4.16, 5.56))
    r.mottle(0.9, 0.9, 0.07)
    return r


def sign(sheet):
    """The frieze over the door, 11.84 x 0.84 m: bronze letters let into the stone, gilding half gone."""
    r = sheet.place(704, 50, 11.84, 0.84, name="sign over the front door")
    r.fill("#efe4ca")
    r.mottle(1.4, 0.4, 0.06)
    r.fill(BRONZE, np.maximum(np.ones((r.ny, r.nx), np.float32) - r.box(0.09, 0.09, 11.75, 0.75), 0))
    r.fill(BRONZE_LIT, r.box(0, 0.78, 11.84, 0.82), 0.8)
    r.shade(r.box(0.09, 0.60, 11.75, 0.75) * ramp(r.Y, 0.55, 0.75), SOOT, 0.55)
    for text, cx in (("OXGATE", 2.55), ("FIRST", 5.65), ("NATIONAL", 8.85)):
        r.letters(text, cx, 0.215, 0.41, "#74501c", thick=0.24, thin=0.12, gap=0.24, squeeze=0.98, shade="#3f2c16", shade_off=(0.06, -0.06))
    r.light((r.noise(0.5, 0.2) > 0.62) * (np.abs(r.px[..., 0] - 0.455) < 0.03) * (np.abs(r.px[..., 2] - 0.11) < 0.03), BRASS_LIT, 0.40)
    for _ in range(12):
        r.drip(r.rng.uniform(0.3, 11.5), 0.75, r.rng.uniform(0.25, 0.6), 0.06, STAIN, r.rng.uniform(0.2, 0.45))
    for x in (0.55, 11.29):
        r.fill("#a8782c", r.oval(x, 0.42, 0.14, 0.17))
        r.fill("#efe4ca", r.oval(x, 0.42, 0.07, 0.10))
    return r


def strips(sheet):
    out = {}
    r = out["stone"] = sheet.place(1024, 146, 31.2, 3.90, wrap=True, name="plain stone wall")      # plain wall, for the ends and the alley
    ashlar(r)
    r.shade(r.noise(1.5, 2.6, 3) ** 2, STAIN, 0.22)
    r = out["granite"] = sheet.place(1024, 56, 24.0, 1.36, wrap=True, name="granite along the pavement")      # polished plinth, splashed
    r.blocks(GRANITE, 2.0, 1.36, 0.03, "#29282c", vary=0.05, offset=0.0)
    r.mottle(0.5, 0.4, 0.10)
    r.fill("#8d8a8c", (r.noise(0.07, 0.07, 1) > 0.80), 0.35)
    r.light(ramp(r.Y, 0.75, 1.25), "#cfd6da", 0.22)
    r.fill("#a8a29c", r.box(0, 1.29, 24, 1.36))
    r.shade((1 - ramp(r.Y, 0, 0.5)) * (0.5 + 0.6 * r.noise(0.6, 0.3)), "#4a4038", 0.6)
    r.fill("#a89a84", (1 - ramp(r.Y, 0.0, 0.22)) * r.noise(0.5, 0.2), 0.5)
    r = out["belt"] = sheet.place(1024, 40, 16.0, 0.56, wrap=True, name="moulding over the ground floor")       # belt course: wave moulding
    r.fill("#f3e8ce")
    r.mottle(0.8, 0.3, 0.05)
    r.light(r.box(0, 0.48, 16, 0.56), "#ffffff", 0.5)
    r.shade(r.box(0, 0.42, 16, 0.46), STAIN, 0.6)
    for k in range(40):
        x = (k + 0.5) * 0.4
        r.shade(r.oval(x + 0.02, 0.24, 0.17, 0.14), STAIN, 0.55)
        r.fill("#fbf1d8", r.oval(x, 0.26, 0.15, 0.12))
        r.shade(r.line(x, 0.16, x, 0.36, 0.035), STAIN, 0.45)
    r.shade(r.box(0, 0.0, 16, 0.09), SOOT, 0.65)
    for _ in range(26):
        r.drip(r.rng.uniform(0.2, 15.8), 0.5, r.rng.uniform(0.2, 0.5), r.rng.uniform(0.05, 0.12), STAIN, r.rng.uniform(0.25, 0.55))
    r = out["chevron"] = sheet.place(1024, 40, 12.0, 0.46, wrap=True, name="brass zigzag at the top")      # the crown's brass chevrons
    r.fill("#8c6526")
    for k in range(24):
        x = k * 0.5
        for colour, w, dy in ((BRASS_DARK, 0.13, -0.03), (BRASS, 0.09, 0.0), (BRASS_LIT, 0.03, 0.02)):
            r.fill(colour, r.line(x, 0.06 + dy, x + 0.25, 0.36 + dy, w))
            r.fill(colour, r.line(x + 0.25, 0.36 + dy, x + 0.5, 0.06 + dy, w))
    r.fill(BRASS_LIT, r.box(0, 0.42, 12, 0.46), 0.8)
    r.fill(BRASS_DARK, r.box(0, 0.0, 12, 0.04))
    r = out["coping"] = sheet.place(1024, 38, 16.0, 0.48, wrap=True, name="edge of the roof")
    r.fill("#f5ebd3")
    r.mottle(0.9, 0.3, 0.06)
    r.light(r.box(0, 0.40, 16, 0.48), "#ffffff", 0.45)
    r.shade(r.box(0, 0.33, 16, 0.37), STAIN, 0.5)
    r.shade(r.box(0, 0, 16, 0.08), SOOT, 0.6)
    for k in range(13):
        r.shade(r.box(k * 1.23, 0, k * 1.23 + 0.03, 0.48), STAIN, 0.5)
    for _ in range(22):
        r.drip(r.rng.uniform(0.2, 15.8), 0.42, r.rng.uniform(0.2, 0.42), r.rng.uniform(0.05, 0.14), STAIN, r.rng.uniform(0.25, 0.55))
    return out


def paint():
    s = Sheet(1024, 1280, ss=4, seed=1927)
    columns = [s.place(96, 366, CELL_W, 3 * CELL_H, name="office windows") for _ in range(4)]             # three storeys that touch, so one face can run across them
    p = {"cells": [storey(columns[i % 4], (i // 4) * 122, i) for i in range(12)]}
    p.update(pier=pier(s), bay=base_bay(s, 432, False), bay_lamp=base_bay(s, 632, True), hall=hall_bay(s),
             teller=desk(s, 832, 320, 192, 46, 4.0, 1.12, True), nine=crown_bay(s, 0, 3.85, 3.75, 0.66, 3.16, 2.0, False),
             ten=crown_bay(s, 148, 4.2, 4.13, 0.77, 3.52, 2.1, True), portal=portal(s), vault=vault(s), lift=lift(s), leaf=leaf(s), tar=tar(s),
             ceiling=ceiling(s), lantern=lantern(s), desk=desk(s, 914, 476, 110, 50, 2.4, 1.04, False), marble=marble(s), pent=penthouse(s),
             alley=alley_window(s), service=service_door(s), column=column(s), nave=nave(s), sign=sign(s))
    p.update(swatches(s))
    p.update(strips(s))
    s.save(PNG)
    return s, p


# ------------------------------------------------------------------ shape
class Walls:
    """The four sides of a box-shaped storey, so one line of code paints all of them. A side's `u` runs left to right as
    it is looked at from outside; `out` is how far a face stands beyond the plan."""

    def __init__(self, k, half_w, half_d):
        self.k, self.w, self.d = k, half_w, half_d

    def half(self, side):
        return self.w if side in "SN" else self.d

    def put(self, side, u0, u1, y0, y1, out, uv, **kw):
        k, w, d = self.k, self.w, self.d
        if side == "S":
            k.south(u0, u1, y0, y1, d + out, uv, **kw)
        elif side == "N":
            k.north(-u1, -u0, y0, y1, -d - out, uv, **kw)
        elif side == "E":
            k.east(-u1, -u0, y0, y1, w + out, uv, **kw)
        else:
            k.west(u0, u1, y0, y1, -w - out, uv, **kw)

    def cheeks(self, side, u0, u1, y0, y1, back, out, uv, **kw):
        """The two sides of an upright that stands out of the wall from `back` to `out`."""
        k, w, d = self.k, self.w, self.d
        if side in "SN":
            z0, z1 = (d + back, d + out) if side == "S" else (-d - out, -d - back)
            a, b = (u0, u1) if side == "S" else (-u1, -u0)
            k.west(z0, z1, y0, y1, a, uv, **kw)
            k.east(z0, z1, y0, y1, b, uv, **kw)
        else:
            x0, x1 = (w + back, w + out) if side == "E" else (-w - out, -w - back)
            a, b = (-u1, -u0) if side == "E" else (u0, u1)
            k.north(x0, x1, y0, y1, a, uv, **kw)
            k.south(x0, x1, y0, y1, b, uv, **kw)


def ledge(k, hw, hd, y0, y1, strip, under, top=None):
    """A course running right round, from a strip that repeats."""
    for side, half in (("S", hw), ("N", hw), ("E", hd), ("W", hd)):
        Walls(k, hw, hd).put(side, -half, half, y0, y1, 0.0, strip.uv(0, 0, 2 * half, strip.mh))
    k.down(-hw, hw, -hd, hd, y0, under)
    if top:
        k.up(-hw, hw, -hd, hd, y1, top)


def deck(k, p, x0, x1, z0, z1, y, piece=8.0):
    """Tar, in pieces of about 8 m, each turned over from the last."""
    nx, nz = max(1, round((x1 - x0) / piece)), max(1, round((z1 - z0) / piece))
    for i in range(nx):
        for j in range(nz):
            a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            c, d = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            u0, v0, u1, v1 = p["tar"].uv(0, 0, min(8.0, b - a), min(8.0, d - c))
            k.up(a, b, c, d, y, (u1 if i % 2 else u0, v1 if j % 2 else v0, u0 if i % 2 else u1, v0 if j % 2 else v1))


def terrace(k, p, hw, hd, iw, idp, y):
    """The strip of roof between a setback's wall and the edge below it."""
    deck(k, p, -hw, hw, idp, hd, y, 13.0)
    deck(k, p, -hw, hw, -hd, -idp, y, 13.0)
    deck(k, p, -hw, -iw, -idp, idp, y, 13.0)
    deck(k, p, iw, hw, -idp, idp, y, 13.0)


def shape(s, p):
    k = Skin(s)
    rng = np.random.default_rng(48)
    HW, HD = 12.0, 17.5
    st, plain, brass, bronze, wood, green = p["stone"], p["plain"].uv(), p["brass"].uv(), p["bronze"].uv(), p["wood"].uv(), p["green"].uv()
    pr = p["pier"]
    edge = pr.uv(0.30, 0, 0.62, 11.4)
    wall = Walls(k, HW, HD)

    # --- the banking floor, 1.40 to 7.92: a painted window a bay
    def bays(side, centres, ends):
        cuts = [ends[0]] + [(a + b) / 2 for a, b in zip(centres, centres[1:])] + [ends[1]]
        for i, c in enumerate(centres):
            a, b = max(cuts[i], c - BAY_W / 2), min(cuts[i + 1], c + BAY_W / 2)
            r = p["bay_lamp" if i % 3 == 1 else "bay"]
            wall.put(side, a, b, BAY_Y, 7.92, 0.0, r.uv(a - c + BAY_W / 2, 0, b - c + BAY_W / 2, BAY_H))
            for lo, hi in ((cuts[i], a), (b, cuts[i + 1])):
                if hi - lo > 0.01:
                    wall.put(side, lo, hi, BAY_Y, 4.66, 0.0, st.uv(lo + 20, 0.64, hi + 20, 3.90))
                    wall.put(side, lo, hi, 4.66, 7.92, 0.0, st.uv(lo + 23.9, 0.0, hi + 23.9, 3.26))
    ew = (-13.20, -8.80, -4.40, 0.0, 4.40, 8.80, 13.20)
    bays("E", ew, (-HD, HD))
    bays("W", ew, (-HD, HD))
    bays("S", (-8.20, -4.40), (-HW, -2.12))
    bays("S", (4.40, 8.20), (2.12, HW))
    g = p["granite"]
    for side, a, b in (("E", -HD - 0.11, HD + 0.11), ("W", -HD - 0.11, HD + 0.11), ("N", -HW - 0.11, HW + 0.11), ("S", -HW - 0.11, -1.60), ("S", 1.60, HW + 0.11)):
        wall.put(side, a, b, -0.5, 0.04, 0.11, g.uv(0, 0, b - a, 0.3))
        wall.put(side, a, b, 0.04, 1.40, 0.11, g.uv(a + 20, 0, b + 20, 1.36))
    top = g.uv(0, 1.28, 8, 1.36)
    k.up(-HW - 0.11, -1.60, HD, HD + 0.11, 1.40, top)
    k.up(1.60, HW + 0.11, HD, HD + 0.11, 1.40, top)
    k.up(-HW - 0.11, HW + 0.11, -HD - 0.11, -HD, 1.40, top)
    k.up(-HW - 0.11, -HW, -HD, HD, 1.40, top)
    k.up(HW, HW + 0.11, -HD, HD, 1.40, top)
    # the alley side: plain blackened stone, four barred windows, a steel door
    for y0, y1, lo in ((1.40, 4.66, 0.64), (4.66, 7.92, 0.0)):
        wall.put("N", -HW, HW, y0, y1, 0.0, st.uv(0 if lo else 7.8, lo, 24 if lo else 31.8, lo + 3.26), tint=(0.86, 0.82, 0.77))
    for x in (-8.20, -4.40, 4.40, 8.20):
        k.north(x - 1.05, x + 1.05, 4.00, 6.70, -HD - 0.03, p["alley"].uv(), tint=(0.86, 0.82, 0.77))
    k.box(7.50, 8.90, 0.08, 2.58, -HD - 0.16, -HD, p["service"].uv(0, 0, 0.1, 2.5), "NEWU", uvs={"N": p["service"].uv()})

    # --- the way in: granite jambs, brass sun over an open door, the name in the frieze
    dark = g.uv(0.2, 0.1, 0.72, 1.2)
    for a, b in ((-2.12, -1.60), (1.60, 2.12)):
        for y0, y1 in ((0.04, 2.14), (2.14, 4.24), (4.24, 6.34)):
            uv = g.uv(3.2, 0.0, 3.72, 1.28)
            k.south(a, b, y0, y1, HD + 0.20, uv)
        k.west(HD, HD + 0.20, 0.04, 6.34, a, dark)
        k.east(HD, HD + 0.20, 0.04, 6.34, b, dark)
    k.east(HD - 0.48, HD + 0.20, 0.08, 6.34, -1.60, dark)
    k.west(HD - 0.48, HD + 0.20, 0.08, 6.34, 1.60, dark)
    k.box(-2.20, 2.20, 6.34, 6.78, HD, HD + 0.24, plain, "SDEWU", uvs={"S": p["belt"].uv(0, 0, 4.4, 0.56)})
    k.south(-1.60, 1.60, 3.44, 6.34, HD - 0.10, p["portal"].uv())
    k.down(-1.60, 1.60, HD - 0.34, HD - 0.10, 3.44, bronze)
    k.north(-1.60, 1.60, 3.44, 6.34, HD - 0.34, p["portal"].uv())
    wall.put("S", -2.12, 2.12, 6.78, 7.92, 0.0, st.uv(2, 0.2, 6.24, 1.3))
    k.box(-5.92, 5.92, 6.94, 7.78, HD, HD + 0.14, bronze, "UDEW")
    k.south(-5.92, 5.92, 6.94, 7.78, HD + 0.14, p["sign"].uv())
    for x in (-1.52, 1.52):
        k.box(x - 0.04, x + 0.04, 0.09, 3.39, HD - 1.92, HD - 0.52, bronze, "NSEW", uvs={"E": p["leaf"].uv(), "W": flip(p["leaf"].uv())})
    k.up(-1.60, 1.60, HD - 0.48, HD + 0.20, 0.10, green)
    k.south(-1.60, 1.60, -0.5, 0.10, HD + 0.20, g.uv(0, 0, 3.2, 0.5))

    # --- belt course, shaft: real piers, and between them painted storeys dealt out by the seed
    ledge(k, HW + 0.28, HD + 0.28, 7.92, 8.48, p["belt"], plain, plain)
    y0, y1 = 8.20, 31.00

    def ribbon(side, c, half, n):
        """Six storeys of windows in two or three long faces: each a run of painted storeys, now and then turned over."""
        f = 0
        for run in ((3, 3), (2, 3, 1), (1, 3, 2), (3, 1, 2))[int(rng.integers(4)) if n % 2 else 0]:
            col, row = (0, 1, 3, 0, 1, 3, 0, 1, 3, 2)[int(rng.integers(10))], int(rng.integers(4 - run))             # row: from the bottom of the painted three
            u0, _, u1, v1 = p["cells"][col + 4 * (2 - row - run + 1)].uv()
            v0 = p["cells"][col + 4 * (2 - row)].uv()[1]
            uv = (u0, v0, u1, v1)
            if col != 2 and rng.random() < 0.5:                                  # (the lawyer's name is in the third column: seldom seen, never turned)
                uv = flip(uv)
            wall.put(side, c - half, c + half, y0 + f * 3.8, y0 + (f + run) * 3.8, -0.12, uv)
            f += run
    low, up = pr.uv(), (pr.uv()[0], pr.uv()[3], pr.uv()[2], pr.uv()[1])
    mid = y0 + 11.4
    for side in "SNEW":
        ns = side in "SN"
        cs = (-8.20, -4.10, 0.0, 4.10, 8.20) if ns else ew
        half = 1.43 if ns else 1.58
        for n, c in enumerate(cs):
            ribbon(side, c, half, n)
        inner = (-6.15, -2.05, 2.05, 6.15) if ns else (-11.0, -6.60, -2.20, 2.20, 6.60, 11.0)
        a, b = (10.30, 12.0) if ns else (15.60, 17.5)
        posts = [(c - 0.62, c + 0.62, -0.12) for c in inner] + [(-b, -a, -0.25), (a, b, -0.25)]
        for lo, hi, back in posts:
            t = 1.0 - 0.05 * float(rng.random())
            tint = (t, t, t * 0.98)
            wall.put(side, lo, hi, y0, mid, 0.13, low, tint=tint)
            wall.put(side, lo, hi, mid, y1, 0.13, up, tint=tint)
            wall.cheeks(side, lo, hi, y0, y1, back, 0.13, edge, tint=tint)
        for lo, hi in ((cs[-1] + half, a), (-a, cs[0] - half)):                    # a hand's width of plain stone by the corners
            wall.put(side, lo, hi, y0, y1, -0.12, pr.uv(0.30, 0, 0.94, 11.4))
    ledge(k, HW + 0.22, HD + 0.22, 30.76, 31.24, p["coping"], plain)
    terrace(k, p, HW + 0.22, HD + 0.22, 11.0, 15.9, 31.24)
    for x in (-1, 1):
        for z in (-1, 1):
            cx, cz = x * 11.45, z * 16.95
            k.box(cx - 0.60, cx + 0.60, 31.24, 32.22, cz - 0.60, cz + 0.60, st.uv(1.3, 0.65, 2.5, 1.62), "NSEWU", uvs={"U": plain})
            cx, cz = x * 10.50, z * 15.40
            k.box(cx - 0.55, cx + 0.55, 35.41, 36.30, cz - 0.55, cz + 0.55, st.uv(1.3, 0.65, 2.4, 1.55), "NSEWU", uvs={"U": plain})

    # --- ninth and tenth floors, stepped back
    def crown(hw, hd, y0, y1, r, xs, zs):
        w = Walls(k, hw, hd)
        for side in "SNEW":
            cs, h = (xs, hw) if side in "SN" else (zs, hd)
            step = cs[1] - cs[0]
            for i, c in enumerate(cs):
                uv = r.uv()
                w.put(side, c - step / 2, c + step / 2, y0, y1, 0.0, flip(uv) if i % 2 else uv)
            e = cs[-1] + step / 2
            for a, b in ((-h, -e), (e, h)):
                if b - a > 0.02:
                    w.put(side, a, b, y0, y1, 0.0, st.uv(a + 20, 0, b + 20, min(3.9, y1 - y0)))
    crown(11.0, 15.9, 31.24, 34.99, p["nine"], (-7.60, -3.80, 0.0, 3.80, 7.60), (-11.60, -7.74, -3.87, 0.0, 3.87, 7.74, 11.60))
    ledge(k, 11.28, 16.18, 34.99, 35.41, p["coping"], plain)
    terrace(k, p, 11.28, 16.18, 9.3, 12.9, 35.41)
    crown(9.3, 12.9, 35.41, 39.54, p["ten"], (-5.80, -1.95, 1.95, 5.80), (-9.0, -4.5, 0.0, 4.5, 9.0))
    ledge(k, 9.52, 13.12, 39.54, 39.83, p["chevron"], brass)
    ledge(k, 9.61, 13.21, 39.83, 40.27, p["coping"], plain)
    terrace(k, p, 9.61, 13.21, 5.8, 7.2, 40.27)

    # --- penthouse, fins, lantern, spire
    for side, half in (("S", 5.8), ("N", 5.8), ("E", 7.2), ("W", 7.2)):
        for a, b in ((-half, 0.0), (0.0, half)):
            Walls(k, 5.8, 7.2).put(side, a, b, 40.27, 43.40, 0.0, p["pent"].uv(0, 0.35, 6.0, 3.6))
    ledge(k, 6.1, 7.5, 43.35, 43.69, p["coping"], plain, p["tar"].uv())
    for x in (-5.5, 5.5):
        for z in (-6.9, 6.9):
            k.box(x - 0.525, x + 0.525, 40.27, 43.80, z - 0.525, z + 0.525, pr.uv(0, 2, 1.24, 5.5), "NSEWU", uvs={"U": plain})
    k.box(-2.8, 2.8, 43.69, 45.75, -2.8, 2.8, p["lantern"].uv(), "NSEW")
    for x in (-2.75, 2.75):
        for z in (-2.75, 2.75):
            k.box(x - 0.29, x + 0.29, 43.69, 45.75, z - 0.29, z + 0.29, pr.uv(0.2, 2, 0.9, 4), "NSEW")
    ledge(k, 3.15, 3.15, 45.74, 46.10, p["coping"], plain, plain)
    cu = p["copper"].uv()
    for (hw, y0, hw2, y1, uv) in ((2.2, 46.10, 0.70, 47.0, cu), (0.24, 47.0, 0.14, 47.35, brass), (0.14, 47.35, 0.01, 48.20, brass)):
        a, b = hw, hw2
        k.quad([(-a, y0, a), (a, y0, a), (b, y1, b), (-b, y1, b)], uv)
        k.quad([(a, y0, -a), (-a, y0, -a), (-b, y1, -b), (b, y1, -b)], uv)
        k.quad([(a, y0, a), (a, y0, -a), (b, y1, -b), (b, y1, b)], uv)
        k.quad([(-a, y0, -a), (-a, y0, a), (-b, y1, b), (-b, y1, -b)], uv)
    k.up(-0.70, 0.70, -0.70, 0.70, 47.0, cu)

    # --- the banking hall: a part of its own, so the game can hide it from down the street
    k.start_inside()
    hall, FL, CE = p["hall"], 0.10, 7.56
    ix, iz = 11.52, 17.02
    for c in ew:
        a, b = max(-iz, c - 2.2), min(iz, c + 2.2)
        k.east(a, b, FL, CE, -ix, hall.uv(b - c + 2.2 - (b - a), 0, b - c + 2.2, 7.46), vs=(0.15, 0.85))
        k.west(a, b, FL, CE, ix, hall.uv(a - c + 2.2, 0, b - c + 2.2, 7.46), vs=(0.15, 0.85))
    for f in (k.east, k.west):
        x = -ix if f == k.east else ix
        for a, b in ((-iz, -15.4), (15.4, iz)):
            f(a, b, FL, CE, x, hall.uv(0.50, 0, 0.84, 7.46), vs=(0.15, 0.85))
    for c in (-8.20, -4.40, 4.40, 8.20):
        a, b = (c - 1.9, c + 1.9) if abs(c) > 5 else (min(c, 0) - 1.9 if c < 0 else 1.60, -1.60 if c < 0 else c + 1.9)
        k.north(a, b, FL, CE, iz, hall.uv(c + 2.2 - b, 0, c + 2.2 - a, 7.46), vs=(0.15, 0.85))
    for a, b in ((-ix, -10.1), (10.1, ix)):
        k.north(a, b, FL, CE, iz, hall.uv(0.50, 0, 0.84, 7.46), vs=(0.15, 0.85))
    k.north(-1.60, 1.60, 6.34, CE, iz, hall.uv(0.5, 6.7, 1.0, 7.4))
    for i in range(5):
        a, b = -ix + i * 4.608, -ix + (i + 1) * 4.608
        k.south(a, b, FL, CE, -iz, hall.uv(0.50, 0, 0.84, 7.46), vs=(0.15, 0.85))
    for i in range(4):
        for j in range(5):
            a, b, c, d = -ix + i * 5.76, -ix + (i + 1) * 5.76, -iz + j * 6.808, -iz + (j + 1) * 6.808
            k.down(a, b, c, d, CE, p["ceiling"].uv())
    for i in range(5):
        for j in range(7):
            a, c = -ix + i * 4.608, -iz + j * 4.863
            u0, v0, u1, v1 = p["marble"].uv()
            k.up(a, a + 4.608, c, c + 4.863, FL, (u1 if i % 2 else u0, v1 if j % 2 else v0, u0 if i % 2 else u1, v0 if j % 2 else v1))
    u0, v0, u1, v1 = p["nave"].uv()
    k.up(-2.3, 2.3, 1.0, 7.0, FL + 0.02, (u0, v1, u1, v0))
    k.up(-2.3, 2.3, -5.0, 1.0, FL + 0.02, (u0, v0, u1, v1))
    for z in (-10.0, -3.5, 3.0, 9.5):
        k.box(-ix, ix, 7.26, CE, z - 0.22, z + 0.22, plain, "NSD")
    co = p["column"]
    for x in (-6.20, 6.20):
        for z in (-9.50, -3.00, 3.50, 10.00):
            k.box(x - 0.43, x + 0.43, FL, 0.84, z - 0.43, z + 0.43, green, "NSEWU")
            k.box(x - 0.46, x + 0.46, 7.05, 7.47, z - 0.46, z + 0.46, brass, "NSEWD")
            for i in range(8):
                a0, a1 = math.tau * (i + 0.5) / 8, math.tau * (i + 1.5) / 8
                q = [(x + math.sin(a0) * 0.35, z + math.cos(a0) * 0.35), (x + math.sin(a1) * 0.35, z + math.cos(a1) * 0.35)]
                k.quad([(q[0][0], 0.84, q[0][1]), (q[1][0], 0.84, q[1][1]), (q[1][0], 7.05, q[1][1]), (q[0][0], 7.05, q[0][1])],
                       co.uv(0.09 * i, 0, 0.09 * (i + 1), 6.3), tint=0.90 + 0.10 * math.cos(a0 + 0.4))
    te = p["teller"]
    for sgn in (-1, 1):
        x = sgn * 8.20
        for j in range(4):
            z = -6.5 + 4.0 * j
            k.east(z, z + 4.0, FL, 1.20, x + 0.525, te.uv())
            k.west(z, z + 4.0, FL, 1.20, x - 0.525, te.uv())
        for f, z in ((k.north, -6.5), (k.south, 9.5)):
            f(x - 0.525, x + 0.525, FL, 1.20, z, te.uv(0, 0, 1.0, 1.12))
        k.box(x - 0.60, x + 0.60, 1.19, 1.29, -6.6, 9.6, wood, "NSEWUD")
        bx = x - sgn * 0.48
        k.box(bx - 0.05, bx + 0.05, 2.26, 2.40, -6.5, 9.5, brass, "NSEWUD")
        for z in (-6.20, -3.10, 0.0, 3.10, 6.20, 9.30):
            k.box(bx - 0.04, bx + 0.04, 1.29, 2.26, z - 0.04, z + 0.04, brass, "NSEW")
    de = p["desk"]
    k.box(-0.80, 0.80, FL, 1.12, 1.10, 5.90, de.uv(0, 0, 0.8, 1.04), "NS")
    for a, b in ((1.10, 3.50), (3.50, 5.90)):
        k.east(a, b, FL, 1.12, 0.80, de.uv())
        k.west(a, b, FL, 1.12, -0.80, de.uv())
    k.box(-0.87, 0.87, 1.11, 1.19, 1.03, 5.97, plain, "NSEWUD")
    k.box(-4.50, 0.10, FL, 4.48, -iz, -iz + 0.50, green, "SEWU", uvs={"S": p["vault"].uv(), "E": p["vault"].uv(0, 0, 0.3, 4.4), "W": p["vault"].uv(0, 0, 0.3, 4.4)})
    disc = [(-2.20 + math.cos(math.tau * i / 12) * 1.44, 1.99 + math.sin(math.tau * i / 12) * 1.44) for i in range(12)]
    zf = -iz + 0.67

    def at(px, py):
        u, v, _, _ = p["vault"].uv(px + 4.50, py - FL, 4.6, 4.4)
        return u, v
    for i in range(0, 12, 2):                                                   # the door itself stands proud: a round plate
        a, b, c = disc[i], disc[(i + 1) % 12], disc[(i + 2) % 12]
        k.quad_uv([(-2.20, 1.99, zf), (a[0], a[1], zf), (b[0], b[1], zf), (c[0], c[1], zf)], [at(-2.20, 1.99), at(*a), at(*b), at(*c)])
    for i in range(12):
        a, b = disc[i], disc[(i + 1) % 12]
        k.quad([(a[0], a[1], zf), (a[0], a[1], -iz + 0.50), (b[0], b[1], -iz + 0.50), (b[0], b[1], zf)], p["service"].uv(0.1, 0.5, 0.3, 0.7))
    for x in (4.60, 7.60):
        k.box(x - 0.85, x + 0.85, FL, 3.40, -iz, -iz + 0.20, bronze, "SEWU", uvs={"S": p["lift"].uv()})
    return k


def inside(q):
    """The hall: daylight from its tall windows, a little dimmer to the middle and the vault end."""
    x, y, z = q
    if abs(x) < 11.54 and abs(z) < 17.05 and 0.05 < y < 7.6:
        return 0.98 + 0.10 * abs(x) / 11.5 + 0.06 * z / 17.0
    return None


def weather(q, n):
    """Street soot low, sun and wind high: the tower pales as it climbs."""
    y = q[1]
    if abs(q[0]) < 11.54 and abs(q[2]) < 17.05 and y < 7.6:
        return (1, 1, 1)
    t = float(ramp(np.float32(y), 6.0, 34.0))
    return (0.92 + 0.08 * t, 0.90 + 0.10 * t, 0.87 + 0.13 * t)


def build():
    import oxgate_bank_tower as today
    solid = borrow_solid(today, NAME)
    s, p = paint()
    k = shape(s, p)
    k.bake(strength=0.58, inside=inside, tint_at=weather, inset=1.2)
    k.make(NAME, PNG, part="outside")
    k.make("hall", PNG, part="inside")
    solid.name = "solid-colonly"
    export_painted(NAME, os.path.dirname(HERE), "Look test: the painted twin of oxgate_bank_tower. One material, one 1024 x 1280 image "
                   "painted by this script, shade baked in the corner colours. Same solid shape as today's model. The banking hall is a "
                   "part of its own, `hall`, to be hidden by distance.")
    print("OC_BUILD   of which outside %d, banking hall %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
    # the far copy: the near one's own four faces, on seven plain boxes and a point
    far_model(k, NAME + "_far", PNG.replace("_sheet", "_far_sheet"),
              [(12.13, 17.63, 0.0, 31.24), (11.0, 15.9, 31.24, 35.41), (9.3, 12.9, 35.41, 40.27), (5.8, 7.2, 40.27, 43.69), (2.8, 2.8, 43.69, 46.10),
               (2.2, 2.2, 46.10, 48.20, 0.0)], roof=p["tar"])
    export_painted(NAME + "_far", os.path.dirname(HERE), "Look test: the painted tower from far off. Plain boxes wearing the near model's own four faces, "
                   "taken square on. No solid shape.")


if __name__ == "__main__":
    build()
