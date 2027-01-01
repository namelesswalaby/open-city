"""Oxgate's municipal fieldhouse, painted: brick, limestone, the lunette glass and the seam roof are pictures.

Run with:  python3 art/build.py oxgate_arena_painted
Today's shape and solid (art/oxgate_arena.py). A 1930s public-works hall the county still patches: the name band over
the doors is blank, somebody mopped round the concession stands, and last night's ticket stubs are still on the floor.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_arena import BASE_TOP_Y, CONC_CEIL_Y, DRUM_TOP_Y, HALL_E, HALL_N, HALL_S, HALL_W, MONITOR_TOP_Y, N, PARAPET_Y, PAV_TOP_Y, S, S_WALL, T, E, W, VAULT_CROWN_Y, VAULT_HALF_W, VAULT_N, VAULT_S, _arch_profile

DOORS = [(x, 3.2, 0.0, 3.3) for x in (-16.0, -8.0, 0.0, 8.0, 16.0)]
SIDE_DOOR = [(26.0, 2.8, 0.0, 3.1)]
PORTALS = {"hs": [(-18.0, 4.4, 0.0, 4.0), (0.0, 6.4, 0.0, 4.2), (18.0, 4.4, 0.0, 4.0)], "hn": [(0.0, 6.0, 0.0, 4.2)], "hx": [(-1.6, 6.0, 0.0, 4.2)]}
CEIL = 11.25
PROFILE = _arch_profile(VAULT_HALF_W, DRUM_TOP_Y, VAULT_CROWN_Y, steps=5)


def paint(s, st):
    p = {}
    # one eight-metre bay: a window between two limestone piers
    p["bay"] = r = ot.strip(s, "brick bay", 8.0, BASE_TOP_Y, 40)
    cv.brickwork(r)
    cv.window(r, 4.0, 5.4, 3.6, 4.4)
    cv.limestone(r.cut(0, 0, 8.0, 2.2, name="plinth"), 1.6, 0.55, "#aaa292")
    cv.band(r, 2.2, 2.45)
    cv.pilaster(r, 0.0, 0.85, 2.45, 11.2)
    cv.pilaster(r, 8.0, 0.85, 2.45, 11.2)
    cv.band(r, 11.15, BASE_TOP_Y)
    r.raised(3.0, 3.2, 5.0, 4.4, 0.08, sunk=True)
    cv.grime(r, 5)
    p["back"] = r = ot.block(s, "loading side", E - W, BASE_TOP_Y, 11)
    cv.brickwork(r)
    for x in (-38, -30, -22, -14, -6, 6, 14, 22, 30, 38):
        cv.window(r, E - x, 5.4, 3.6, 4.4)
    for x in (-43.5, -34, -26, -18, -10, -2, 2, 10, 18, 26, 34, 43.5):
        cv.pilaster(r, E - x, 0.85, 2.45, 11.2)
    r.shade(r.box(0, 0, r.mw, 2.2), "#6a5e50", 0.5)
    cv.band(r, 2.2, 2.45)
    cv.band(r, 11.15, BASE_TOP_Y)
    for x in (-6.0, 6.0):                                                        # the truck doors, rolled down
        u = E - x
        r.fill(cv.LIME, r.box(u - 2.65, 0, u + 2.65, 4.85))
        r.fill("#4a5258", r.box(u - 2.4, 0, u + 2.4, 4.5))
        for k in range(14):
            r.shade(r.box(u - 2.4, 0.32 * k, u + 2.4, 0.32 * k + 0.07), "#14181c", 0.6)
        r.fill("#c9a23a", r.box(u - 2.4, 0, u + 2.4, 0.22))
    for x in (-22.0, 22.0):
        u = E - x
        r.fill(cv.LIME, r.box(u - 1.3, 0, u + 1.3, 3.15))
        r.fill("#4d3e30", r.box(u - 1.1, 0, u + 1.1, 2.9))
        r.fill("#1c1814", r.box(u - 0.03, 0, u + 0.03, 2.9))
    cv.grime(r, 14)
    p["coping"] = r = ot.strip(s, "coping", 8.0, 0.4, 40)
    cv.limestone(r, 1.6, 0.4)
    p["parapet"] = r = ot.strip(s, "parapet", 8.0, 0.8, 30)
    cv.brickwork(r)
    r.fill(cv.LIME, r.box(0, 0.62, 8.0, 0.8))
    p["tar"] = r = ot.block(s, "tar roof", 44.0, 37.0, 7)
    op.tar(r, 3.0)
    r.mottle(5.0, 4.0, 0.12)
    for _ in range(9):                                                           # patches where it has leaked
        x, y = r.rng.uniform(2, 40), r.rng.uniform(2, 33)
        r.fill("#23262a", r.box(x, y, x + r.rng.uniform(1, 3.5), y + r.rng.uniform(0.8, 2.5)), 0.6)

    p["stone"] = r = ot.block(s, "limestone", 4.8, PAV_TOP_Y + 0.44, 30)
    cv.limestone(r, 1.6, 0.8)
    for x in (1.0, 2.4, 3.8):
        cv.pilaster(r, x, 0.42, 1.5, 13.6, "#ded7c5")
    cv.band(r, 13.9, 14.4)
    cv.grime(r, 4)
    p["spandrel"] = r = ot.block(s, "over the doors", 42.8, PAV_TOP_Y - 5.15, 22)
    cv.limestone(r, 1.8, 0.75)
    for x in (-16, -8, 0, 8, 16):
        cv.window(r, x + 21.4, 9.35 - 5.15, 5.2, 3.9, 4, 0.5)
    cv.band(r, PAV_TOP_Y - 5.15 - 0.45, PAV_TOP_Y - 5.15)
    for x in range(1, 42, 2):
        r.fill("#b4a993", r.box(x, 8.45, x + 1.1, 8.75))
    cv.grime(r, 10, 1.0)
    p["name"] = r = ot.block(s, "name band", 44.0, 3.06, 20)
    cv.limestone(r, 4.0, 3.0, "#d8d0bd")
    r.fill("#eee8da", r.box(0.4, 0.26, 43.6, 2.8))
    r.raised(0.4, 0.26, 43.6, 2.8, 0.14, sunk=True)
    r.mottle(3.0, 1.0, 0.07)
    for x in (3.0, 17.0, 33.0, 40.0):
        r.drip(x, 2.8, 2.2, 0.3, "#7a6a50", 0.35)
    p["canopy"] = r = ot.strip(s, "marquee", 8.0, 0.93, 44)
    r.fill(cv.BRONZE)
    r.mottle(0.8, 0.4, 0.1)
    for y in (0.0, 0.8):
        r.fill("#b69244", r.box(0, y, 8.0, y + 0.13))
    for k in range(16):
        r.fill("#f3e3b4", r.oval(0.25 + 0.5 * k, 0.46, 0.09, 0.09))
    p["soffit"] = r = ot.block(s, "soffit", 44.4, 1.8, 16)
    r.fill("#554a3c")
    for x, *_ in DOORS:
        r.fill("#fbeec4", r.box(x + 22.2 - 1.5, 0.5, x + 22.2 + 1.5, 1.3))
        r.light(r.oval(x + 22.2, 0.9, 2.4, 1.2, 0.8), "#f3e3b4", 0.4)
    p["pier"] = r = ot.block(s, "pier", 1.3, 4.4, 50)
    cv.limestone(r, 1.3, 0.62)
    cv.limestone(r.cut(0, 0, 1.3, 0.7, name="base"), 1.3, 0.35, "#a9a190")
    for x in (0.4, 0.65, 0.9):
        r.shade(r.box(x, 1.0, x + 0.07, 4.0), "#5a5040", 0.45)
    cv.grime(r, 1)

    p["drum"] = r = ot.strip(s, "clerestory", 8.0, DRUM_TOP_Y - BASE_TOP_Y, 50)
    cv.brickwork(r)
    cv.window(r, 4.0, 12.4 - BASE_TOP_Y, 6.4, 2.1, 4, 0.7, frame="#2c333a")
    cv.band(r, 3.02, 3.4)
    p["roof"] = r = ot.strip(s, "seam roof", 8.0, 7.6, 42)
    r.fill("#55626b")
    r.mottle(2.0, 3.0, 0.1, warm=False)
    for k in range(12):
        x = 0.67 * k
        r.shade(r.box(x, 0, x + 0.07, 7.6), "#141a20", 0.6)
        r.light(r.box(x + 0.07, 0, x + 0.12, 7.6), "#c8d4dc", 0.45)
    r.fill("#2c333a", r.box(3.75, 0, 4.25, 7.6))                                  # the steel arch rib
    r.light(r.box(3.75, 0, 3.82, 7.6), "#9aa8b2", 0.6)
    r.shade(r.box(4.25, 0, 4.55, 7.6), "#10141a", 0.45)
    for _ in range(10):
        r.drip(float(r.rng.uniform(0, 8)), float(r.rng.uniform(3, 7.6)), float(r.rng.uniform(1, 3)), 0.25, "#7a5a40", 0.35)
    wide, high = 2 * (VAULT_HALF_W + 0.2), VAULT_CROWN_Y + 0.2 - DRUM_TOP_Y
    p["lunette"] = r = ot.block(s, "lunette", wide, high, 14)
    mid = wide / 2
    cv.limestone(r, 2.4, 1.1)
    for x0, x1, y0, y1 in ((mid - 24, mid + 24, 0.3, 2.8), (mid - 19, mid + 19, 2.8, 5.3), (mid - 12, mid + 12, 5.3, 7.4)):
        op.pane(r, x0, y0, x1, y1, seed_x=y0)
        r.light(r.box(x0, y0, x1, y1), "#8fb0c4", 0.35)
        r.fill("#2c333a", r.box(x0 - 0.2, y0 - 0.12, x1 + 0.2, y0 + 0.12))
        x = x0
        while x <= x1:
            r.fill("#2c333a", r.box(x - 0.13, y0, x + 0.13, y1))
            x += 2.5 if (x1 - x0) % 5 else 2.0
        r.fill("#2c333a", r.box(x0, y1 - 0.12, x1, y1 + 0.12))
    cv.grime(r, 16, 1.2)
    p["monitor"] = r = ot.strip(s, "monitor", 11.0, 1.7, 30)
    r.fill("#2c333a")
    cv.window(r, 5.5, 0.25, 9.2, 1.1, 4, 0.99, frame="#20262c", trim="#4a545c")

    p["bronze"] = ot.flat(s, "bronze", cv.BRONZE, 0.12)
    p["lime"] = ot.flat(s, "dressed", "#c9c0ac", 0.1, 64, 64, (2.0, 2.0))
    p["door"] = r = ot.block(s, "lobby door", 1.38, 3.2, 40)
    r.fill("#4d3e30")
    r.mottle(0.1, 1.0, 0.14)
    op.pane(r, 0.22, 1.3, 1.16, 2.9, lights=False)
    r.raised(0.2, 0.2, 1.18, 1.0, 0.05, sunk=True)
    r.fill("#b69244", r.box(0.14, 1.08, 1.24, 1.16))

    # indoors
    p["floor"] = r = ot.strip(s, "terrazzo", 16.0, 8.0, 26)
    r.fill("#bdb6a6")
    r.mottle(1.6, 1.6, 0.09)
    r.mottle(0.25, 0.25, 0.08)
    for x in range(0, 16, 4):
        r.fill("#8c8270", r.box(x, 0, x + 0.09, r.mh))
    for y in range(0, 8, 4):
        r.fill("#8c8270", r.box(0, y, r.mw, y + 0.09))
    for _ in range(14):                                                         # stubs and cups nobody swept
        x, y = r.rng.uniform(1, 15), r.rng.uniform(1, 7)
        r.fill(("#e8dcc0", "#b8503c", "#f0eee8")[int(r.rng.integers(3))], r.box(x, y, x + 0.22, y + 0.13))
    p["court"] = r = ot.block(s, "event floor", HALL_E - HALL_W - 0.8, HALL_S - HALL_N - 0.8, 10)
    r.fill("#b4874f")
    r.mottle(3.0, 0.3, 0.13)
    for k in range(int(r.mh / 0.6)):
        r.shade(r.box(0, 0.6 * k, r.mw, 0.6 * k + 0.07), "#5a3818", 0.35)
    cx, cy, line = r.mw / 2, r.mh / 2, "#f1ead8"
    for a, b, c, d in ((cx - 24, cy - 14, cx + 24, cy - 13.85), (cx - 24, cy + 13.85, cx + 24, cy + 14), (cx - 24, cy - 14, cx - 23.85, cy + 14),
                       (cx + 23.85, cy - 14, cx + 24, cy + 14), (cx - 0.07, cy - 14, cx + 0.07, cy + 14)):
        r.fill(line, r.box(a, b, c, d))
    r.fill(line, r.oval(cx, cy, 3.6, 3.6))
    r.fill("#8c3a30", r.oval(cx, cy, 3.45, 3.45))
    for x0, x1 in ((cx - 24, cx - 18), (cx + 18, cx + 24)):
        r.fill("#8c3a30", r.box(x0 + 0.15, cy - 2.5, x1 - 0.15, cy + 2.5))
        r.fill(line, r.oval((x0 + x1) / 2 + (3 if x0 < cx else -3), cy, 2.6, 2.6) * (1 - r.oval((x0 + x1) / 2 + (3 if x0 < cx else -3), cy, 2.46, 2.46)))
    p["ceiling"] = r = ot.block(s, "hall ceiling", E - W, S - N, 7)
    r.fill("#7d776b")
    r.mottle(3.0, 3.0, 0.08)
    for z in (-20, -10, 0, 10, 20):                                              # the trusses, seen from below
        y = z - N
        r.fill("#333a42", r.box(12, y - 0.4, 76, y - 0.2))
        r.fill("#333a42", r.box(12, y + 0.2, 76, y + 0.4))
        for k in range(32):
            r.fill("#333a42", r.line(12 + 2 * k, y - 0.3 if k % 2 else y + 0.3, 14 + 2 * k, y + 0.3 if k % 2 else y - 0.3, 0.14))
    for x in range(20, 70, 8):
        for z in (-15, -5, 5, 15):
            r.light(r.oval(x, z - N, 1.8, 1.8, 1.4), "#fff0c0", 0.5)
            r.fill("#fff6d8", r.oval(x, z - N, 0.55, 0.55))
    p["wall"] = r = ot.strip(s, "concourse wall", 8.0, CONC_CEIL_Y, 44)
    r.fill("#dad3c5")
    r.mottle(1.4, 1.2, 0.08)
    r.fill("#6f4a38", r.box(0, 0, 8.0, 1.4))
    r.fill("#b69244", r.box(0, 1.4, 8.0, 1.5))
    for x, c in ((1.2, "#2f5a7a"), (5.6, "#8c3a30")):                             # bills for nights gone by
        r.fill("#efe6cc", r.box(x, 1.9, x + 1.1, 3.5))
        r.fill(c, r.box(x + 0.1, 2.5, x + 1.0, 3.4))
        for k in range(3):
            r.fill("#3a342c", r.box(x + 0.15, 2.05 + 0.14 * k, x + 0.95 - 0.12 * k, 2.11 + 0.14 * k))
    ot.under(r, 0.5, 1.2)
    ot.foot(r, 0.4)
    p["hallwall"] = r = ot.strip(s, "hall upper wall", 8.0, CEIL, 30)
    r.fill("#cfc6b4")
    r.mottle(2.0, 2.0, 0.08)
    r.fill(cv.BRICK, r.box(0, 0, 8.0, 1.2))
    for k in range(2):
        cv.window(r, 2.0 + 4.0 * k, 9.0, 2.4, 1.6, 3, 0.99, day=True)
    ot.under(r, 0.45, 2.0)
    p["plaster"] = r = ot.block(s, "concourse ceiling", 8.0, 8.0, 24)
    r.fill("#cdc6b6")
    r.mottle(1.5, 1.5, 0.07)
    r.fill("#fbeec4", r.box(2.0, 3.6, 6.0, 4.4))
    r.light(r.oval(4.0, 4.0, 3.4, 2.4, 2.0), "#f3e3b4", 0.35)
    p["seats"] = r = ot.strip(s, "seat rows", 8.0, 0.9, 50)
    r.fill("#46302c")
    for k in range(14):
        x = 0.57 * k
        r.fill(("#7c3b32", "#86423a", "#6f342e")[k % 3], r.box(x + 0.06, 0.12, x + 0.5, 0.78))
        r.light(r.box(x + 0.06, 0.66, x + 0.5, 0.74), alpha=0.4)
    r.fill("#8d8578", r.box(0, 0.8, 8.0, 0.9))
    p["rail"] = r = ot.strip(s, "balcony front", 8.0, 1.1, 40)
    cv.limestone(r, 2.0, 1.0)
    r.fill("#b69244", r.box(0, 0.96, 8.0, 1.06))
    p["steel"] = ot.flat(s, "steel", "#39424a", 0.12)
    p["counter"] = r = ot.block(s, "counter front", 7.6, 1.1, 40)
    r.fill("#684e3b")
    r.mottle(0.12, 0.9, 0.14)
    for k in range(8):
        r.raised(0.12 + 0.94 * k, 0.16, 0.9 + 0.94 * k, 0.9, 0.05, sunk=True)
    r.shade(r.box(0, 0, 7.6, 0.12), "#1a100a", 0.7)
    p["top"] = ot.flat(s, "counter top", "#dfd8c8", 0.1)
    p["menu"] = r = ot.block(s, "stand back", 7.4, 2.2, 36)
    r.fill("#8c3a30")
    for k in range(20):                                                          # popcorn stripes
        r.fill("#efe6cc", r.box(0.37 * k, 0, 0.37 * k + 0.18, 0.9))
    r.fill("#eee8da", r.box(0.2, 1.3, 7.2, 2.05))
    r.raised(0.2, 1.3, 7.2, 2.05, 0.08, sunk=True)
    for x in (0.7, 6.3):
        r.fill("#c9a24a", r.box(x, 0.95, x + 0.35, 1.25))
    p["ticket"] = r = ot.block(s, "ticket grille", 6.6, 1.6, 45)
    r.fill("#4a3a2c")
    for x in (1.5, 3.3, 5.1):
        r.fill("#1e2a32", r.box(x - 0.65, 0.2, x + 0.65, 1.35))
        r.fill("#e8c070", r.box(x - 0.55, 0.3, x + 0.55, 0.62), 0.5)
        for k in range(6):
            r.fill("#b69244", r.box(x - 0.6 + 0.23 * k, 0.2, x - 0.56 + 0.23 * k, 1.35))
        r.fill("#b69244", r.box(x - 0.7, 1.35, x + 0.7, 1.45))
    return p


def vault(t, p, far, inside=False):
    """The barrel roof, its two glazed ends and the ridge monitor."""
    for i in range(len(PROFILE) - 1):
        (y0, w0), (y1, w1) = PROFILE[i], PROFILE[i + 1]
        v0, v1 = i * 7.6 / 5, (i + 1) * 7.6 / 5
        L = VAULT_S - VAULT_N
        sh.shape(t, p["roof"], [(w0 / 2, y0, VAULT_S), (w0 / 2, y0, VAULT_N), (w1 / 2, y1, VAULT_N), (w1 / 2, y1, VAULT_S)], [(4, v0), (L + 4, v0), (L + 4, v1), (4, v1)])
        sh.shape(t, p["roof"], [(-w0 / 2, y0, VAULT_N), (-w0 / 2, y0, VAULT_S), (-w1 / 2, y1, VAULT_S), (-w1 / 2, y1, VAULT_N)], [(4, v0), (L + 4, v0), (L + 4, v1), (4, v1)])
    r = p["lunette"]
    for z, way in ((VAULT_S, 1), (VAULT_N, -1)):
        for i in range(len(PROFILE) - 1):
            (y0, w0), (y1, w1) = PROFILE[i], PROFILE[i + 1]
            xs = (-w0 / 2, w0 / 2, w1 / 2, -w1 / 2)
            pts = [(x * way, y, z) for x, y in zip(xs, (y0, y0, y1, y1))]
            sh.shape(t, r, pts, [(x + r.mw / 2, y - DRUM_TOP_Y) for x, y in zip(xs, (y0, y0, y1, y1))])
    top = PROFILE[-1][1] / 2
    t.flat_up(-top, top, VAULT_N, VAULT_S, VAULT_CROWN_Y - 0.01, p["steel"], whole=True)
    if far:
        t.box((0, 25.45, 0), (8.2, 1.7, 56), p["monitor"], sides="SNEWU", per={"U": p["steel"], "S": p["steel"], "N": p["steel"]})
        return
    t.box((0, 25.45, 0), (8.2, 1.7, 56), p["monitor"], sides="EW")
    t.box((0, 25.45, 0), (8.2, 1.7, 56), p["steel"], sides="SN")
    a, b = 26.3, MONITOR_TOP_Y
    for x in (1, -1):
        pts = [(4.6 * x, a, 28.4 * x), (4.6 * x, a, -28.4 * x), (0.2 * x, b, -28.4 * x), (0.2 * x, b, 28.4 * x)]
        sh.shape(t, p["roof"], pts, [(0, 0), (56.8, 0), (56.8, 4.4), (0, 4.4)])
        sh.shape(t, p["steel"], [(-4.6 * x, a, 28.4 * x), (4.6 * x, a, 28.4 * x), (0.2 * x, b, 28.4 * x), (-0.2 * x, b, 28.4 * x)], [(0, 0), (1, 0), (0.6, 0.6), (0.4, 0.6)])


def outside(t, p, far):
    doors, side = ([], []) if far else (DOORS, SIDE_DOOR)
    t.wall("south", S_WALL, W, E, 0, BASE_TOP_Y, p["bay"], doors)
    t.face("north", W, E, 0, BASE_TOP_Y, N, p["back"], whole=True)
    t.wall("west", W, N, S_WALL, 0, BASE_TOP_Y, p["bay"], side)
    t.wall("east", E, N, S_WALL, 0, BASE_TOP_Y, p["bay"], side)
    t.flat_up(W, E, N, S_WALL, BASE_TOP_Y + 0.05, p["tar"], whole=True)
    for way, at, a, b in (("south", S_WALL, W, E), ("north", N, W, E), ("west", W, N, S_WALL), ("east", E, N, S_WALL)):
        t.face(way, a, b, BASE_TOP_Y, PARAPET_Y, at, p["parapet"], ground=False)
    if not far:
        for way, at, a, b in (("north", S_WALL - 0.64, W, E), ("south", N + 0.64, W, E), ("east", W + 0.64, N, S_WALL), ("west", E - 0.64, N, S_WALL)):
            t.face(way, a, b, BASE_TOP_Y, PARAPET_Y, at, p["parapet"], ground=False)
        for a, b, c, d in ((W, E, S_WALL - 0.64, S_WALL), (W, E, N, N + 0.64), (W, W + 0.64, N, S_WALL), (E - 0.64, E, N, S_WALL)):
            t.flat_up(a, b, c, d, PARAPET_Y, p["coping"], whole=True)
    # the drum under the vault
    for way, at, a, b in (("south", VAULT_S, -34, 34), ("north", VAULT_N, -34, 34), ("east", 34, VAULT_N, VAULT_S), ("west", -34, VAULT_N, VAULT_S)):
        t.face(way, a, b, BASE_TOP_Y, DRUM_TOP_Y, at, p["drum"], a - 2, b + 2 if way in ot.TURNED else None, ground=False)
    vault(t, p, far)
    # the entrance pavilion
    t.box((0, 9.775, 36.85), (42.8, PAV_TOP_Y - 5.15, 1.3), p["spandrel"], sides="S")
    t.box((0, 9.775, 36.85), (42.8, PAV_TOP_Y - 5.15, 1.3), p["lime"], sides="NU")
    t.box((0, 7.15, 37.58), (44.0, 3.06, 0.22), p["name"], sides="S")
    if not far:
        t.box((0, 7.15, 37.58), (44.0, 3.06, 0.22), p["lime"], sides="EWUD")
    for x in (-23.6, 23.6):
        t.box((x, PAV_TOP_Y / 2, 36.85), (4.8, PAV_TOP_Y, 1.9), p["stone"], sides="SEW")
        t.box((x, PAV_TOP_Y + 0.22, 36.9), (5.2, 0.44, 2.2), p["lime"], sides="SEWU")
    t.box((0, 4.75, 37.1), (44.4, 0.92, 1.8), p["canopy"], sides="SEW")
    if far:
        return
    t.box((0, 4.75, 37.1), (44.4, 0.92, 1.8), p["soffit"], sides="D", per={"D": p["soffit"]})
    t.flat_up(-22.2, 22.2, 36.2, 38.0, 5.21, p["bronze"], whole=True)
    for x in (-20, -12, -4, 4, 12, 20):
        t.box((x, 2.2, 36.9), (1.3, 4.4, 1.4), p["pier"], sides="SNEW")
    cv.reveals(t, "south", S_WALL, T, DOORS, p["lime"])
    cv.reveals(t, "west", W, T, SIDE_DOOR, p["lime"])
    cv.reveals(t, "east", E, T, SIDE_DOOR, p["lime"])
    for x in (W, E):
        way = -1 if x < 0 else 1
        t.box((x + way * 0.32, 3.45, 26.0), (0.64, 0.46, 4.0), p["canopy"], sides=("W" if way < 0 else "E") + "SNUD", per={"U": p["bronze"], "D": p["bronze"]})
    t.flat_up(W, E, S_WALL, S, 0.03, p["lime"], whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S_WALL - T
    t.flat_up(W, E, N, S_WALL, 0.03, p["floor"])
    t.flat_up(HALL_W + 0.4, HALL_E - 0.4, HALL_N + 0.4, HALL_S - 0.4, 0.05, p["court"], whole=True)
    t.wall("north", d, a, b, 0, CONC_CEIL_Y, p["wall"], DOORS)
    t.face("south", a, b, 0, CONC_CEIL_Y, c, p["wall"])
    t.wall("east", a, c, d, 0, CONC_CEIL_Y, p["wall"], SIDE_DOOR)
    t.wall("west", b, c, d, 0, CONC_CEIL_Y, p["wall"], SIDE_DOOR)
    # the ceiling ring over the concourse
    for x0, x1, z0, z1 in ((a, b, HALL_S, d), (a, b, c, HALL_N), (a, HALL_W, HALL_N, HALL_S), (HALL_E, b, HALL_N, HALL_S)):
        n = max(1, round((x1 - x0) / 12)), max(1, round((z1 - z0) / 12))
        for i in range(n[0]):
            for j in range(n[1]):
                t.flat_up(x0 + (x1 - x0) * i / n[0], x0 + (x1 - x0) * (i + 1) / n[0], z0 + (z1 - z0) * j / n[1], z0 + (z1 - z0) * (j + 1) / n[1], CONC_CEIL_Y - 0.12, p["plaster"], down=True, whole=True)
    # the four walls between concourse and hall, both faces, with their portals
    for way, back, at, lo, hi, holes in (("north", "south", HALL_S, HALL_W, HALL_E, PORTALS["hs"]), ("south", "north", HALL_N, HALL_W, HALL_E, PORTALS["hn"]),
                                         ("east", "west", HALL_W, HALL_N, HALL_S, PORTALS["hx"]), ("west", "east", HALL_E, HALL_N, HALL_S, PORTALS["hx"])):
        k = 0.25 if way in ("south", "east") else -0.25
        t.wall(way, at + k, lo, hi, 0, CONC_CEIL_Y, p["wall"], holes)                  # the hall's face
        t.wall(back, at - k, lo - 0.25, hi + 0.25, 0, CONC_CEIL_Y, p["wall"], holes)   # the concourse's face: round the corner too, half the wall's thickness more at each end
        cv.reveals(t, way, at + k, 0.5, holes, p["lime"])
    # the balconies, stepping back over the concourse, and the wall behind them
    for side, at, sign, lo, hi in (("x", HALL_S, 1, HALL_W, HALL_E), ("x", HALL_N, -1, HALL_W, HALL_E), ("z", HALL_W, -1, HALL_N, HALL_S), ("z", HALL_E, 1, HALL_N, HALL_S)):
        way = {("x", 1): "north", ("x", -1): "south", ("z", -1): "east", ("z", 1): "west"}[(side, sign)]
        t.face(way, lo, hi, 5.28, 6.65, at - sign * 0.15, p["rail"], ground=False)
        for tier in range(4):
            y = 6.25 + tier * 1.35
            front, rear = at + sign * (0.3 + tier * 1.45), at + sign * (0.3 + (tier + 1) * 1.45)
            z0, z1 = sorted((front, rear))
            if side == "x":
                t.flat_up(lo, hi, z0, z1, y, p["seats"], whole=True)
            else:
                sh.shape(t, p["seats"], [(z0, y, hi), (z1, y, hi), (z1, y, lo), (z0, y, lo)],
                         [(0, 0), (0, 0.9), (hi - lo, 0.9), (hi - lo, 0)], 0.95)
            t.face(way, lo, hi, y, y + 1.35, rear, p["seats"], lo, ground=False)
        t.face(way, lo - 6.1, hi + 6.1, 5.28, CEIL, at + sign * 6.1, p["hallwall"], Y0=0.0, ground=False)
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True, whole=True)
    for x in (-22, -12, 12, 22):
        cv.post(t, x, 28.8, 0, CONC_CEIL_Y - 0.12, 0.7, p["lime"])
    for x in (-29.5, 29.5):
        cv.counter(t, x, 31.2, 0, 6.4, 1.1, 2.2, p["counter"], p["top"])
        t.box((x, 2.02, 31.2), (6.6, 1.6, 0.16), p["ticket"], sides="SN")
        t.box((x, 2.9, 31.2), (6.8, 0.2, 0.3), p["bronze"], sides="SNEWUD")
    for x in (-9.0, 9.0):
        cv.counter(t, x, HALL_S + 1.4, 0, 7.6, 1.1, 1.8, p["counter"], p["top"])
        t.face("south", x - 3.7, x + 3.7, 1.9, 4.1, HALL_S + 0.33, p["menu"], whole=True)
    for side, z in ((-1, S_WALL - T - 0.72), (1, S_WALL - T - 0.72)):
        for x, *_ in DOORS:
            t.box((x + side * 1.54, 1.62, z), (0.08, 3.2, 1.38), p["door"], sides="EW")
    for x in (W + T + 0.65, E - T - 0.65):
        for z in (26.0 - 1.34, 26.0 + 1.34):
            t.box((x, 1.52, z), (1.26, 3.0, 0.08), p["door"], sides="SN")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_arena", {"": {"seed": 311}}, paint, model,
         "Oxgate's municipal fieldhouse, painted: brick and limestone bays, the arched glass ends and the ribbed seam roof, "
         "five open double doors under the marquee with a blank name band, the walkable concourse with ticket windows and "
         "stands, and the hall with its court and balconies.")
