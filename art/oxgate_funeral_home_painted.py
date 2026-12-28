"""Oxgate's funeral home, painted: the clapboard, sash windows, stained glass and slate are pictures.

Run with:  python3 art/build.py oxgate_funeral_home_painted
Today's shape and solid (art/oxgate_funeral_home.py). Lamps on for a visitation this evening: lilies by the desk, the
guest book open, programs left on two pews, the hearse's drip marks under the porte-cochere and a blank sign.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_funeral_home import EAVES, FY, GF_H, MCX, MCZ, MD, MW, MX0, MX1, MZ0, MZ1, RISE, T

SIDING, TRIM, SAGE, STONE = "#e6e0cf", "#f6f3eb", "#5c7063", "#8e897f"
CX0, CX1, CZ0, CZ1, CH = -7.0, 0.6, -12.8, -2.2, 4.6
CCX, CCZ = -3.2, -7.5
CD = CZ1 - CZ0
TX, TZ = -8.06, 11.4
FRONT = [(MCX, 2.0, FY, FY + 2.5)]
EAST = [(2.5, 1.8, FY, FY + 2.45)]
ARCH = [(CCX, 2.8, FY, FY + 3.0)]
WINZ = (-10.4, -7.5, -4.6)


def clapboard(r):
    r.fill(SIDING)
    for k in range(int(r.mh / 0.2) + 1):
        r.shade(r.box(0, 0.2 * k, r.mw, 0.2 * k + 0.035), "#6a5c44", 0.42)
        r.light(r.box(0, 0.2 * k - 0.03, r.mw, 0.2 * k), "#ffffff", 0.3)
    r.mottle(2.0, 1.2, 0.08)
    r.mottle(0.6, 0.2, 0.05)


def sash(r, x, y0, w, h, lit=True, shutters=False, day=False):
    r.fill(TRIM, r.box(x - w / 2 - 0.12, y0 - 0.14, x + w / 2 + 0.12, y0 + h + 0.16))
    r.shade(r.box(x - w / 2 - 0.14, y0 - 0.26, x + w / 2 + 0.14, y0 - 0.14), "#4a3c2c", 0.45)
    op.pane(r, x - w / 2, y0, x + w / 2, y0 + h, blind=0.3, seed_x=x, lights=lit and not day)
    if day:
        r.light(r.box(x - w / 2, y0, x + w / 2, y0 + h), "#dceaf2", 0.5)
    r.fill(TRIM, r.box(x - w / 2, y0 + h / 2 - 0.03, x + w / 2, y0 + h / 2 + 0.03))
    r.fill(TRIM, r.box(x - 0.025, y0, x + 0.025, y0 + h))
    if day:
        for side in (-1, 1):                                                   # heavy drapes indoors
            a = x + side * w / 2
            r.fill("#6b282b", r.box(min(a, a - side * 0.28), y0 - 0.1, max(a, a - side * 0.28), y0 + h + 0.1))
            r.shade(r.line(a - side * 0.14, y0 - 0.1, a - side * 0.12, y0 + h, 0.05), "#2a0c10", 0.6)
    if shutters:
        for side in (-1, 1):
            a = x + side * (w / 2 + 0.3)
            r.fill(SAGE, r.box(a - 0.16, y0 - 0.02, a + 0.16, y0 + h + 0.02))
            for k in range(int(h / 0.14)):
                r.shade(r.box(a - 0.12, y0 + 0.07 + 0.14 * k, a + 0.12, y0 + 0.11 + 0.14 * k), "#16241c", 0.6)


def lancet(r, x, y0, w, lit=True):
    """Stained glass: leaded colour in a trim frame, lit from within after dark."""
    r.fill(TRIM, r.box(x - w / 2 - 0.1, y0 - 0.12, x + w / 2 + 0.1, y0 + 2.3))
    colours = ("#426a8a", "#35587a", "#567e98", "#4a6e78", "#7a3c40")
    r.fill("#1c2026", r.box(x - w / 2, y0, x + w / 2, y0 + 2.2))
    n = 0
    for j in range(8):
        for i in range(3):
            a, b = x - w / 2 + 0.03 + i * w / 3, y0 + 0.03 + j * 0.27
            c = "#cf9a3c" if j >= 6 or (i == 1 and j in (3, 4)) else colours[(n * 3 + i + j) % 5]
            r.fill(c, r.box(a, b, a + w / 3 - 0.05, b + 0.23))
            n += 1
    r.light(r.line(x - w / 2 + 0.1, y0 + 0.4, x + w / 2 - 0.1, y0 + 1.6, 0.12), "#ffffff", 0.16)
    if lit:
        op.glows(r, x - w / 2, y0, x + w / 2, y0 + 2.2)


def house_wall(r, lower=(), upper=(), door=None):
    """A two-storey face, left to right as seen: window middles with widths; upper ones have shutters."""
    clapboard(r)
    for x, w in lower:
        sash(r, x, FY + 0.7, w, 1.85)
    for x, w in upper:
        sash(r, x, 5.0, w, 1.9, shutters=True, lit=int(x * 3) % 3 > 0)
    r.fill(TRIM, r.box(0, GF_H - 0.12, r.mw, GF_H + 0.14))
    r.shade(r.box(0, GF_H - 0.22, r.mw, GF_H - 0.12), "#4a3c2c", 0.5)
    for x in (0.0, r.mw - 0.2):
        r.fill(TRIM, r.box(x, 0, x + 0.2, r.mh))
    op.stone(r.cut(0, 0, r.mw, FY, name="foot %d" % len(r.sheet.pieces)), STONE, 0.27, 0.6)
    if door is not None:
        r.fill(TRIM, r.box(door - 1.16, FY, door + 1.16, FY + 2.68))
    for _ in range(7):
        r.drip(float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(3.5, r.mh)), float(r.rng.uniform(0.5, 1.8)), 0.14, "#7a6a50", 0.28)
    r.shade(r.box(0, r.mh - 0.4, r.mw, r.mh) * op.ramp(r.Y, r.mh - 0.4, r.mh), "#6a5a48", 0.5)


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "house front", MW, EAVES, 46)
    u = lambda x: x - MX0
    house_wall(r, [(u(-4.8), 1.8), (u(1.8), 2.0)], [(u(x), 1.3) for x in (-4.8, -1.4, 1.8)], u(MCX))
    p["east"] = r = ot.block(s, "house east", MD, EAVES, 40)
    u = lambda z: MZ1 - z
    house_wall(r, [(u(7.8), 1.6)], [(u(z), 1.2) for z in (0.2, 4.4, 9.0)], u(2.5))
    p["west"] = r = ot.block(s, "house west", MD, EAVES, 36)
    house_wall(r, [(3.0, 1.4), (7.0, 1.4)], [(z, 1.2) for z in (2.6, 6.8, 10.4)])
    p["back"] = r = ot.block(s, "house back", MW, EAVES, 36)
    house_wall(r, [(1.7, 1.4)], [(x, 1.2) for x in (2.2, 5.6, 9.0)])
    p["gable"] = r = ot.block(s, "gable end", MW, RISE, 34)
    clapboard(r)
    r.fill(TRIM, r.oval(MW / 2, 1.45, 0.62, 0.62))
    r.fill("#283b4a", r.oval(MW / 2, 1.45, 0.48, 0.48))
    r.fill(TRIM, r.box(MW / 2 - 0.48, 1.42, MW / 2 + 0.48, 1.48))
    r.fill(TRIM, r.box(MW / 2 - 0.03, 0.97, MW / 2 + 0.03, 1.93))
    for a, b in (((0, 0), (MW / 2, RISE)), ((MW, 0), (MW / 2, RISE))):
        r.fill(SAGE, r.line(*a, *b, 0.5))
    p["gable2"] = r = ot.block(s, "cross gable", 6.8, 3.1, 34)
    clapboard(r)
    for k in range(9):                                                        # fish scale shingles in sage
        for i in range(24):
            r.fill(SAGE if (i + k) % 5 else "#4c6054", r.oval(0.3 * i + (0.15 if k % 2 else 0), 0.3 + 0.24 * k, 0.15, 0.15))
    for a, b in (((0, 0), (3.4, 3.1)), ((6.8, 0), (3.4, 3.1))):
        r.fill(TRIM, r.line(*a, *b, 0.34))
    p["slate"] = r = ot.strip(s, "slate", 8.0, 7.0, 34)
    op.shingles(r, "#3f464e", row=0.3, tab=0.36)
    r.mottle(2.0, 2.0, 0.12, warm=False)
    for _ in range(10):
        r.drip(float(r.rng.uniform(0, 8)), float(r.rng.uniform(2, 7)), float(r.rng.uniform(0.8, 2.5)), 0.3, "#5a6a48", 0.3)
    p["trim"] = r = ot.strip(s, "trim", 4.0, 0.3, 70)
    r.fill(TRIM)
    r.mottle(0.5, 0.2, 0.08)
    r.shade(r.box(0, 0.02, 4, 0.08), "#6a5a44", 0.4)
    p["column"] = r = ot.block(s, "column", 0.2, 2.96, 100)
    r.fill(TRIM)
    for y in (0.0, 0.35, 0.62, 2.35, 2.62):
        r.fill("#d8d2c2", r.box(0, y, 0.2, y + 0.09))
        r.shade(r.box(0, y - 0.03, 0.2, y), "#4a4030", 0.5)
    r.shade(r.box(0.14, 0, 0.2, 2.96), "#6a5c48", 0.3)
    p["pier"] = r = ot.block(s, "drive column", 0.48, 4.3, 60)
    r.fill(TRIM)
    r.mottle(0.3, 1.0, 0.08)
    r.raised(0.09, 1.3, 0.39, 3.8, 0.04, sunk=True)
    cv.grime(r, 2, 1.4)
    p["stone"] = r = ot.strip(s, "stone", 4.0, 1.1, 56)
    op.stone(r, STONE, 0.27, 0.6)
    p["boards"] = r = ot.block(s, "porch boards", 10.7, 2.4, 48)
    r.fill("#7d7468")
    r.mottle(1.0, 0.2, 0.14)
    for k in range(72):
        r.shade(r.box(0.15 * k, 0, 0.15 * k + 0.02, 2.4), "#2a241c", 0.55)
    r.shade(r.box(4.4, 0, 6.4, 2.4), "#4a4034", 0.2)
    p["porch ceil"] = r = ot.strip(s, "porch ceiling", 4.0, 2.6, 36)
    r.fill("#b9cfd0")
    r.mottle(1.0, 1.0, 0.08)
    for k in range(20):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.02, 2.6), "#4a6a70", 0.4)
    p["green"] = r = ot.strip(s, "awning cloth", 2.4, 1.6, 60)
    r.fill("#234a39")
    r.mottle(0.6, 0.6, 0.14)
    for k in range(8):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.05, 1.6), "#0a1c14", 0.45)
    r.fill("#c9a03a", r.box(0, 0.04, 2.4, 0.08))
    p["concrete"] = r = ot.block(s, "concrete", 6.6, 1.3, 40)
    r.fill("#9f9b92")
    r.mottle(1.0, 0.5, 0.12)
    for k in range(1, 6):
        r.fill("#76726a", r.box(1.1 * k, 0, 1.1 * k + 0.04, 1.3))
    for _ in range(16):
        r.fill("#3c3a36", r.oval(float(r.rng.uniform(0.3, 6.3)), float(r.rng.uniform(0.2, 1.1)), float(r.rng.uniform(0.04, 0.12)), 0.05), 0.5)
    p["iron"] = ot.flat(s, "iron", "#25282c", 0.14)
    p["brass"] = ot.flat(s, "brass", "#c9a03a", 0.14)
    p["sage"] = r = ot.strip(s, "turret slate", 6.0, 5.2, 34)
    op.shingles(r, "#4c6054", row=0.28, tab=0.3)
    r.mottle(1.5, 1.5, 0.1)
    p["turret"] = r = ot.block(s, "turret face", 1.07 * 8, 9.0, 34)
    r.fill(SAGE)
    for k in range(46):
        r.shade(r.box(0, 0.2 * k, r.mw, 0.2 * k + 0.035), "#16241c", 0.45)
    r.mottle(1.6, 1.6, 0.1)
    for i in range(8):
        r.fill(TRIM, r.box(1.07 * i - 0.05, 0, 1.07 * i + 0.05, 9.0))
        if i in (1, 2, 3, 4, 5):
            for y in (0.9, 4.1, 6.7):
                sash(r, 1.07 * i + 0.535, y, 0.58, 1.5, lit=(i + int(y)) % 3 > 0)
    for y in (0.0, 3.55, 8.75):
        r.fill(TRIM, r.box(0, y, r.mw, y + 0.22))
    p["chapel side"] = r = ot.block(s, "chapel side", CD, CH, 46)
    clapboard(r)
    for z in WINZ:
        lancet(r, z - CZ0, FY + 1.0, 1.2)
    op.stone(r.cut(0, 0, CD, FY, name="foot chapel"), STONE, 0.27, 0.6)
    r.fill(TRIM, r.box(0, CH - 0.2, CD, CH))
    cv.grime(r, 6, 1.2)
    p["chapel end"] = r = ot.block(s, "chapel end", CX1 - CX0, CH, 40)
    clapboard(r)
    lancet(r, 3.8, 1.9, 1.4)
    op.stone(r.cut(0, 0, 7.6, FY, name="foot chapel end"), STONE, 0.27, 0.6)
    for x in (0.0, 7.4):
        r.fill(TRIM, r.box(x, 0, x + 0.2, CH))
    r.fill(TRIM, r.box(0, CH - 0.2, 7.6, CH))
    cv.grime(r, 3, 1.2)
    p["chapel gable"] = r = ot.block(s, "chapel gable", 8.1, 2.4, 34)
    clapboard(r)
    for a, b in (((0, 0), (4.05, 2.4)), ((8.1, 0), (4.05, 2.4))):
        r.fill(SAGE, r.line(*a, *b, 0.36))

    p["floor"] = r = ot.block(s, "hall floor", MW - 2 * T, MD - 2 * T, 36)
    r.fill("#7a593a")
    r.mottle(0.2, 1.4, 0.14)
    for k in range(70):
        r.shade(r.box(0.15 * k, 0, 0.15 * k + 0.02, r.mh), "#2a180a", 0.5)
    mx = MCX - (MX0 + T)
    r.fill("#c9a03a", r.box(mx - 1.0, 0.4, mx + 1.0, r.mh))
    r.fill("#6b282b", r.box(mx - 0.9, 0.5, mx + 0.9, r.mh))
    r.mottle(0.15, 0.15, 0.05)
    p["chapel floor"] = r = ot.block(s, "chapel floor", 6.92, CD, 36)
    r.fill("#7a593a")
    r.mottle(0.2, 1.4, 0.14)
    for k in range(46):
        r.shade(r.box(0.15 * k, 0, 0.15 * k + 0.02, CD), "#2a180a", 0.5)
    r.fill("#c9a03a", r.box(2.66, 0, 4.26, CD))
    r.fill("#6b282b", r.box(2.76, 0, 4.16, CD))
    p["ceiling"] = r = ot.block(s, "plaster ceiling", MW - 2 * T, MD - 2 * T, 20)
    r.fill("#ede8dc")
    r.mottle(2.0, 2.0, 0.06)
    for z in (3.0, 9.5):
        x = MCX - (MX0 + T)
        r.raised(x - 1.4, z - 1.4, x + 1.4, z + 1.4, 0.12)
        r.light(r.oval(x, z, 1.8, 1.8, 1.5), "#ffe9a8", 0.45)
        r.fill("#fff0c0", r.oval(x, z, 0.3, 0.3))
        op.glows(r, x - 0.3, z - 0.3, x + 0.3, z + 0.3)

    def room(name, long, high):
        r = ot.block(s, name, long, high, 36)
        r.fill("#e4dccb")
        for k in range(int(long / 0.36)):                                     # a quiet striped paper
            r.shade(r.box(0.36 * k, 1.25, 0.36 * k + 0.12, high), "#8a7a58", 0.2)
        r.mottle(1.6, 1.6, 0.07)
        r.fill("#593b25", r.box(0, FY, long, FY + 0.95))
        for k in range(int(long / 0.8)):
            r.raised(0.8 * k + 0.1, FY + 0.12, 0.8 * k + 0.7, FY + 0.8, 0.04, sunk=True)
        r.fill("#8a6440", r.box(0, FY + 0.95, long, FY + 1.05))
        return r

    def lilies(r, x):
        r.fill("#593b25", r.box(x - 0.2, FY, x + 0.2, FY + 1.05))
        r.fill("#2a2c30", r.box(x - 0.14, FY + 1.05, x + 0.14, FY + 1.4))
        for dx, dy in ((0, 0.62), (-0.2, 0.46), (0.2, 0.5), (-0.1, 0.32), (0.12, 0.28)):
            r.fill("#3c6436", r.line(x, FY + 1.38, x + dx, FY + 1.4 + dy, 0.035))
            r.fill("#f8f4e8", r.oval(x + dx, FY + 1.4 + dy, 0.09, 0.075))
            r.fill("#e0b83c", r.oval(x + dx, FY + 1.4 + dy, 0.02, 0.02))

    def picture(r, x, y):
        r.fill("#8a6a34", r.box(x - 0.55, y, x + 0.55, y + 0.8))
        r.fill("#8aa0a8", r.box(x - 0.47, y + 0.08, x + 0.47, y + 0.72))
        r.fill("#566a48", r.oval(x - 0.1, y + 0.14, 0.45, 0.2) * r.box(x - 0.47, y + 0.08, x + 0.47, y + 0.72))

    lw, ld = MW - 2 * T, MD - 2 * T
    p["in south"] = r = room("hall south", lw, GF_H)
    u = lambda x: (MX1 - T) - x
    for x, w in ((-4.8, 1.8), (1.8, 2.0)):
        sash(r, u(x), FY + 0.7, w, 1.85, lit=False, day=True)
    ot.under(r, 0.35, 0.7)
    p["in east"] = r = room("hall east", ld, GF_H)
    u = lambda z: (MZ1 - T) - z
    sash(r, u(7.8), FY + 0.8, 1.6, 1.7, lit=False, day=True)
    lilies(r, u(5.2))
    picture(r, u(0.2), 2.1)
    ot.under(r, 0.35, 0.7)
    p["in west"] = r = room("hall west", ld, GF_H)
    for x in (2.4, 6.4, 10.4):
        picture(r, x, 2.1)
    lilies(r, 4.4)
    r.fill("#2c2018", r.box(8.2, FY, 8.55, FY + 2.3))                          # the tall clock
    r.fill("#f4efdc", r.oval(8.375, FY + 2.02, 0.12, 0.12))
    r.fill("#c9a03a", r.box(8.34, FY + 0.6, 8.41, FY + 1.5))
    ot.under(r, 0.35, 0.7)
    p["in north"] = r = room("hall north", lw, GF_H)
    for x in (1.2, 9.3):
        lilies(r, x)
    ot.under(r, 0.35, 0.7)
    p["chapel wall"] = r = room("chapel wall", CD - T, CH)
    for z in WINZ:
        lancet(r, z - CZ0 - T, FY + 1.0, 1.2, lit=False)
        r.light(r.box(z - CZ0 - T - 0.55, FY + 1.05, z - CZ0 - T + 0.55, FY + 3.15), "#ffe8c0", 0.25)
    ot.under(r, 0.3, 0.6)
    p["chapel back"] = r = room("chapel front wall", 6.92, CH)
    lancet(r, 3.46, 1.9, 1.4, lit=False)
    r.light(r.box(2.82, 1.95, 4.1, 4.05), "#ffe8c0", 0.3)
    for x in (1.4, 5.5):
        lilies(r, x)
    ot.under(r, 0.3, 0.6)
    p["vault"] = r = ot.strip(s, "vault boards", 6.0, 4.7, 26)
    r.fill("#8a6440")
    r.mottle(1.0, 0.3, 0.14)
    for k in range(16):
        r.shade(r.box(0, 0.3 * k, 6, 0.3 * k + 0.04), "#241408", 0.55)
    for k in range(4):
        r.fill("#4a2f1e", r.box(1.5 * k, 0, 1.5 * k + 0.18, 4.7))
    p["pew"] = r = ot.strip(s, "pew oak", 4.0, 0.9, 60)
    r.fill("#593b25")
    r.mottle(1.0, 0.1, 0.18)
    for y in (0.2, 0.47, 0.7):
        r.shade(r.box(0, y, 4, y + 0.02), "#1a0c04", 0.55)
    p["desk"] = r = ot.block(s, "desk", 2.0, 1.0, 70)
    r.fill("#593b25")
    r.mottle(0.1, 0.8, 0.14)
    for k in range(3):
        r.raised(0.1 + 0.64 * k, 0.12, 0.62 + 0.64 * k, 0.82, 0.05, sunk=True)
    r.fill("#8a6440", r.box(0, 0.9, 2, 1.0))
    p["desktop"] = r = ot.block(s, "desk top", 2.0, 1.0, 70)
    r.fill("#8a6440")
    r.mottle(0.6, 0.1, 0.16)
    r.fill("#3a1c1c", r.box(0.55, 0.22, 1.25, 0.72))                           # the guest book and its pen
    r.fill("#f2ecdc", r.box(0.58, 0.25, 1.22, 0.69))
    r.shade(r.box(0.895, 0.25, 0.905, 0.69), "#4a4030", 0.7)
    for k in range(4):
        r.shade(r.box(0.63, 0.6 - 0.09 * k, 0.85 - 0.03 * k, 0.615 - 0.09 * k), "#22304a", 0.6)
    r.fill("#22222a", r.line(1.28, 0.3, 1.45, 0.62, 0.035))
    r.fill("#c9a03a", r.oval(1.7, 0.55, 0.13, 0.13))
    r.fill("#fff0c0", r.oval(1.7, 0.55, 0.08, 0.08))
    p["door"] = r = ot.block(s, "door leaf", 0.92, 2.46, 60)
    r.fill("#4a2f1e")
    r.mottle(0.1, 0.8, 0.14)
    for y0, y1 in ((0.16, 0.9), (1.04, 2.3)):
        r.raised(0.12, y0, 0.8, y1, 0.05, sunk=True)
    r.fill("#c9a03a", r.oval(0.76, 0.98, 0.045, 0.045))
    p["sign"] = r = ot.block(s, "sign board", 2.0, 1.05, 70)
    r.fill(SAGE)
    r.fill("#f2ece0", r.box(0.12, 0.1, 1.88, 0.95))
    r.raised(0.12, 0.1, 1.88, 0.95, 0.05, sunk=True)
    r.fill("#c9a03a", r.box(0.2, 0.18, 1.8, 0.2))
    r.fill("#c9a03a", r.box(0.2, 0.85, 1.8, 0.87))
    r.mottle(0.5, 0.3, 0.06)
    r.drip(1.5, 0.9, 0.7, 0.12, "#6a5a48", 0.35)
    return p


def upper(t, p, far):
    """The second floor's four walls and the band under its eaves."""
    for way, at, a0, a1, r in (("south", MZ1, MX0, MX1, "front"), ("north", MZ0, MX0, MX1, "back"), ("east", MX1, MZ0, MZ1, "east"), ("west", MX0, MZ0, MZ1, "west")):
        t.face(way, a0, a1, GF_H, EAVES, at, p[r], a0, a1, 0, ground=False)
    if far:
        return
    x0, x1, z0, z1 = MX0 - 0.3, MX1 + 0.3, MZ0 - 0.3, MZ1 + 0.3
    for way, at, a0, a1 in (("south", z1, x0, x1), ("north", z0, x0, x1), ("east", x1, z0, z1), ("west", x0, z0, z1)):
        t.face(way, a0, a1, EAVES - 0.02, EAVES + 0.22, at, p["trim"], ground=False)
    t.flat_up(x0, x1, z0, z1, EAVES - 0.02, p["trim"], down=True, whole=True)
    t.flat_up(x0, x1, z0, z1, EAVES + 0.22, p["slate"], whole=True)


def outside(t, p, far):
    t.wall("south", MZ1, MX0, MX1, 0, GF_H, p["front"], [] if far else FRONT, Y0=0)
    t.wall("east", MX1, MZ0, MZ1, 0, GF_H, p["east"], [] if far else EAST, Y0=0)
    t.face("west", MZ0, MZ1, 0, GF_H, MX0, p["west"], Y0=0)
    t.face("north", CX1, MX1, 0, GF_H, MZ0, p["back"], MX0, MX1, 0)
    upper(t, p, far)
    cv.gable_roof(t, p["slate"], p["gable"], MCX, EAVES + 0.2, MCZ, MW, MD, RISE - 0.2, "z")
    cv.gable_roof(t, p["slate"], p["gable2"], MCX, EAVES + 0.2, MCZ + 0.4, MW + 0.6, 6.8, 2.9, "x")
    # the turret
    sh.round_wall(t, p["turret"], TX, TZ, 1.4, 0.0 if far else FY, 9.6, 6 if far else 8)
    sh.cap(t, p["sage"], TX, TZ, 1.56, 9.6, 6 if far else 8, peak=4.9)
    if not far:
        sh.round_wall(t, p["stone"], TX, TZ, 1.46, 0.0, FY, 8)
        sh.cap(t, p["stone"], TX, TZ, 1.46, FY, 8)
        sh.cap(t, p["trim"], TX, TZ, 1.56, 9.59, 8)
        cv.post(t, TX, TZ, 14.45, 15.5, 0.14, p["brass"])
    # the chapel wing
    for way, x in (("west", CX0), ("east", CX1)):
        t.face(way, CZ0, CZ1, 0, CH, x, p["chapel side"], whole=True)
    t.face("north", CX0, CX1, 0, CH, CZ0, p["chapel end"], whole=True)
    cv.gable_roof(t, p["slate"], p["chapel gable"], CCX, CH, CCZ, CX1 - CX0 + 0.5, CD + 0.5, 2.4, "z", ends=(False, True))
    # the porch
    t.box((-1.15, 3.65, MZ1 + 1.3), (11.0, 0.28, 2.6), p["trim"], sides="SEWUD", per={"U": p["slate"], "D": p["porch ceil"]})
    for x in (-6.1, -3.1, 0.3, 3.85):
        if not far:
            cv.post(t, x, MZ1 + 2.22, FY, 3.52, 0.2, p["column"])
    t.box((-1.15, FY / 2, MZ1 + 1.2), (10.7, FY, 2.4), p["stone"], sides="SEWU", per={"U": p["boards"]})
    # the drive-through
    t.box((6.91, 4.45, 2.8), (5.42, 0.48, 7.2), p["trim"], sides="SNEWD", per={"D": p["porch ceil"]})
    cv.gable_roof(t, p["slate"], p["chapel gable"], 6.91, 4.69, 2.8, 5.42, 7.2, 1.4, "z")
    for z in (-0.3, 5.9):
        cv.post(t, 9.05, z, 0.0, 4.22, 0.48, p["pier"])
        if not far:
            t.box((9.05, 0.55, z), (0.62, 1.1, 0.62), p["stone"], sides="SNEWU")


def grounds(t, p):
    for k in range(2):
        h = FY - (k + 1) * 0.18
        t.box((MCX, h / 2, MZ1 + 2.4 + (k + 0.5) * 0.36), (2.6, h, 0.38), p["concrete"], sides="SEWU")
    for x in (MCX - 1.24, MCX + 1.24):
        cv.rail(t, p["iron"], (x, FY, MZ1 + 2.4), (x, 0.04, MZ1 + 3.48), posts=3)
    # the green awning over the side door
    a, b, x1 = 1.3, 3.7, MX1 + 1.4
    sh.shape(t, p["green"], [(x1, 2.85, b), (x1, 2.85, a), (MX1, 3.35, a), (MX1, 3.35, b)], [(0, 0), (2.4, 0), (2.4, 1.5), (0, 1.5)])
    sh.shape(t, p["green"], [(x1, 2.65, a), (x1, 2.65, b), (MX1, 3.15, b), (MX1, 3.15, a)], [(0, 0), (2.4, 0), (2.4, 1.5), (0, 1.5)], 0.7)
    t.face("east", a, b, 2.65, 2.85, x1, p["green"], whole=True, ground=False)
    sh.shape(t, p["green"], [(MX1, 3.15, b), (x1, 2.65, b), (x1, 2.85, b), (MX1, 3.35, b)], [(0, 0), (1.4, 0), (1.4, 0.2), (0, 0.2)])
    sh.shape(t, p["green"], [(x1, 2.65, a), (MX1, 3.15, a), (MX1, 3.35, a), (x1, 2.85, a)], [(0, 0), (1.4, 0), (1.4, 0.2), (0, 0.2)])
    # the side landing and ramp
    t.box((MX1 + 0.6, FY / 2, 2.5), (1.2, FY, 2.2), p["concrete"], sides="SEWU")
    w, e = MX1, MX1 + 1.2
    sh.shape(t, p["concrete"], [(w, FY, 1.4), (e, FY, 1.4), (e, 0.02, -5.1), (w, 0.02, -5.1)], [(0, 0), (1.2, 0), (1.2, 1.3), (0, 1.3)])
    sh.shape(t, p["concrete"], [(e, 0.0, 1.4), (e, 0.0, -5.1), (e, 0.02, -5.1), (e, FY, 1.4)], [(0, 0), (6.5, 0), (6.5, 0.02), (0, FY)])
    for x in (MX1 + 0.08, MX1 + 1.12):
        cv.rail(t, p["iron"], (x, 0.02, -5.1), (x, FY, 1.4))
    cv.rail(t, p["iron"], (MX1 + 1.12, FY, 1.4), (MX1 + 1.12, FY, 3.55), posts=3)
    cv.rail(t, p["iron"], (MX1 + 0.08, FY, 3.55), (MX1 + 1.12, FY, 3.55), posts=2)
    # the sign
    for x in (1.9, 3.7):
        cv.post(t, x, 14.95, 0.0, 2.3, 0.14, p["trim"])
    t.box((2.8, 1.65, 14.95), (2.0, 1.05, 0.16), p["sign"], sides="SNEWUD", per={k: p["sage"] for k in "EWUD"})


def inside(t, p):
    a, b, c, d = MX0 + T, MX1 - T, MZ0 + T, MZ1 - T
    t.flat_up(a, b, c, d, FY + 0.04, p["floor"], whole=True)
    t.flat_up(a, b, c, d, GF_H, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FY, GF_H, p["in south"], FRONT, Y0=0)
    t.wall("west", b, c, d, FY, GF_H, p["in east"], EAST, Y0=0)
    t.face("east", c, d, FY, GF_H, a, p["in west"], c, d, 0, ground=False)
    t.wall("south", c, a, b, FY, GF_H, p["in north"], ARCH, Y0=0)
    for side in (-1, 1):
        t.box((MCX + side * 0.94, FY + 1.25, d - 0.48), (0.08, 2.46, 0.92), p["door"], sides="EWSNU")
    t.box((1.9, FY + 0.5, 6.0), (2.0, 1.0, 1.0), p["desk"], sides="SNEWU", per={"U": p["desktop"]})
    # the chapel
    a, b, c = CX0 + T, CX1 - T, CZ0 + T
    t.flat_up(a, b, c, CZ1, FY + 0.04, p["chapel floor"], whole=True)
    t.wall("north", CZ1, a, b, FY, CH, p["chapel back"], ARCH, Y0=0)
    t.flat_up(a, b, c, CZ1, CH, p["vault"], down=True, whole=True)
    for way, x in (("east", a), ("west", b)):
        t.face(way, c, CZ1, FY, CH, x, p["chapel wall"], whole=False, A0=c, A1=CZ1, Y0=0, ground=False)
    t.face("south", a, b, FY, CH, c, p["chapel back"], a, b, 0, ground=False)
    for row in range(5):
        z = -10.0 + row * 1.55
        for x in (CCX - 1.95, CCX + 1.95):
            t.box((x, FY + 0.44, z), (2.05, 0.08, 0.46), p["pew"], sides="SNUD")
            t.box((x, FY + 0.84, z + 0.2), (2.05, 0.44, 0.08), p["pew"], sides="SNU")
            for ex in (-0.98, 0.98):
                t.box((x + ex, FY + 0.44, z + 0.02), (0.09, 0.88, 0.5), p["pew"], sides="SNEWU")
    t.box((CCX, FY + 0.55, -11.7), (1.3, 1.1, 0.8), p["desk"], sides="SNEWU", per={"U": p["desktop"]})


def model(t, p, st, far):
    t.stretch = False
    outside(t, p, far)
    if far:
        return
    grounds(t, p)
    cv.reveals(t, "south", MZ1, T, FRONT, p["trim"])
    cv.reveals(t, "east", MX1, T, EAST, p["trim"])
    cv.reveals(t, "north", MZ0, T, ARCH, p["trim"])
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_funeral_home", {"": {"seed": 927}}, paint, model,
         "Oxgate's funeral home, painted: a cream clapboard Victorian with a sage turret, front porch, drive-through "
         "porte-cochere with its green awning and ramp, the walkable reception hall and chapel with ten pews, and a "
         "blank sign.")
