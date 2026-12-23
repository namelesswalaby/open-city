"""Oxgate's fairground livestock barn, painted: boards, windows, braced doors, louvres and straw are pictures.

Run with:  python3 art/build.py oxgate_fair_barn_painted
Today's shape and solid (art/oxgate_fair_barn.py), on art/lib/oc_trade.py. Judging week: the stock is out in the ring,
and the people who sleep by it have left their boots, pails, a folding chair and a wheelbarrow. Header boards blank.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits

WHITE, GREEN, DARK, CONC, SLATE, OAK, STRAW, GALV = "#e9e4d6", "#24503a", "#173023", "#9c978c", "#46505a", "#9a7349", "#d2ac48", "#b9c0c4"
STEM, EAVE, MID, RIDGE, WT = 0.85, 3.90, 6.85, 9.05, 0.36
X0, X1, Z0, Z1, CX = -11.4, 5.4, -5.8, 5.8, -3.0
A0, A1, AH = -5.1, -0.9, 3.84                                # the show aisle's doorway
PZ, PH = 1.2, 2.84                                           # the cattle passage in the east wall
E1, EZ = 11.8, 4.8
ROOF = ((-11.80, 3.72), (-8.80, 7.00), (CX, RIDGE + 0.16), (2.80, 7.00), (5.80, 3.72))


def boards(r, high, windows=(), grime=4):
    """White drop siding over a concrete stem; windows: (middle, width, sill, head)."""
    op.siding(r, WHITE, board=0.2, worn=0.3)
    stem = r.box(0, 0, r.mw, STEM)
    r.fill(CONC, stem)
    r.shade(stem * r.noise(0.5, 0.3), "#6a5c46", 0.45)
    r.shade(r.box(0, STEM - 0.05, r.mw, STEM), "#4a4436", 0.6)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.9)) * r.noise(0.9, 0.5), "#8a7048", 0.55)
    r.fill(GREEN, r.box(0, high - 0.24, r.mw, high))
    r.shade(r.box(0, high - 0.5, r.mw, high - 0.24), "#4a4a3a", 0.3)
    for mid, w, sill, head in windows:
        a, b = mid - w / 2, mid + w / 2
        r.fill(GREEN, r.box(a - 0.09, sill - 0.09, b + 0.09, head + 0.09))
        for k in range(3):
            op.pane(r, a + k * w / 3 + 0.03, sill, a + (k + 1) * w / 3 - 0.03, head, seed_x=k + mid)
            r.fill(GREEN, r.box(a + k * w / 3, (sill + head) / 2 - 0.025, a + (k + 1) * w / 3, (sill + head) / 2 + 0.025))
        r.drip(a, sill - 0.09, 0.9, 0.1, "#7a6a50", 0.45)
        r.drip(b, sill - 0.09, 0.7, 0.08, "#7a6a50", 0.4)
    for _ in range(grime):
        r.drip(float(r.rng.uniform(0.3, r.mw - 0.3)), high - 0.24, float(r.rng.uniform(0.5, 1.8)), float(r.rng.uniform(0.1, 0.2)), "#7a735c", 0.3)


def gable(r, back):
    """The whole end of the barn: wall, gambrel, hayloft louvres. u = 0 is the left edge as seen."""
    boards(r, EAVE, grime=5)
    r.fill(GREEN, r.box(0, 0, 0.18, EAVE) + r.box(16.62, 0, 16.8, EAVE))
    mid = (X1 - CX) if back else (CX - X0)
    # the hay door and its louvres above it
    r.fill(WHITE, r.box(mid - 1.0, 5.95, mid + 1.0, 7.55))
    r.fill(DARK, r.box(mid - 0.9, 6.05, mid + 0.9, 7.45))
    for k in range(7):
        y = 6.1 + 0.19 * k
        r.fill("#3d6a50", r.box(mid - 0.9, y, mid + 0.9, y + 0.09))
        r.shade(r.box(mid - 0.9, y - 0.08, mid + 0.9, y), "#08100a", 0.7)
    r.fill(WHITE, r.box(mid - 0.05, 6.05, mid + 0.05, 7.45))
    for dx in (-0.6, 0.45):
        r.drip(mid + dx, 5.95, 0.6, 0.14, "#7a6a50", 0.5)
    u = (lambda x: X1 - x) if back else (lambda x: x - X0)
    for x in (A0, A1):                                                          # the green round the doorway
        r.fill(GREEN, r.box(u(x) - 0.09, 0, u(x) + 0.09, AH + 0.06))


def door_leaf(r):
    w, h = r.mw, r.mh
    r.fill(GREEN)
    r.mottle(0.12, 1.6, 0.12)
    for k in range(1, 9):
        r.shade(r.box(k * w / 9, 0, k * w / 9 + 0.025, h), "#0a140e", 0.6)
    for a, b in ((0.1, h / 2 - 0.04), (h / 2 + 0.04, h - 0.1)):
        r.fill(WHITE, r.line(0.12, a, w - 0.12, b, 0.11))
        r.fill(WHITE, r.line(w - 0.12, a, 0.12, b, 0.11))
    for y in (0.0, h / 2 - 0.07, h - 0.14):
        r.fill(WHITE, r.box(0, y, w, y + 0.14))
        r.shade(r.box(0, y - 0.07, w, y), "#0a140e", 0.5)
    r.fill(WHITE, r.box(0, 0, 0.13, h) + r.box(w - 0.13, 0, w, h))
    r.shade((1 - op.ramp(r.Y, 0.0, 0.9)) * r.noise(0.3, 0.3), "#6a5030", 0.6)
    r.fill("#14181a", r.box(w / 2 - 0.05, 1.1, w / 2 + 0.05, 1.45))


def metal_roof(r, seams=0.55):
    r.fill(SLATE)
    r.mottle(2.4, 1.6, 0.1, warm=False)
    k = 0.25
    while k < r.mw:
        r.fill("#6c7882", r.box(k, 0, k + 0.06, r.mh))
        r.shade(r.box(k + 0.06, 0, k + 0.13, r.mh), "#161c24", 0.6)
        k += seams
    for _ in range(int(r.mw / 1.3)):
        r.drip(float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(r.mh * 0.3, r.mh)), float(r.rng.uniform(0.6, 2.2)), float(r.rng.uniform(0.06, 0.16)), "#7a4a30", 0.4)


def paint(s, st):
    p = {}
    for name, back in (("front", False), ("back", True)):
        p[name] = r = ot.block(s, name + " gable", 16.8, RIDGE, 30)
        gable(r, back)
    for name, L, win in (("west", 11.6, [(z - Z0, 1.44, 2.07, 3.03) for z in (-4.1, -2.1, 0.0, 2.1, 4.1)]),
                         ("east", 11.6, [(Z1 - z, 1.6, 2.07, 3.03) for z in (-3.7, 3.7)])):
        p[name] = r = ot.block(s, name + " wall", L, EAVE, 36)
        boards(r, EAVE, win)
        r.fill(GREEN, r.box(0, 0, 0.18, EAVE) + r.box(L - 0.18, 0, L, EAVE))
    door_leaf_r = p["door"] = ot.block(s, "sliding door", 2.18, 3.75, 56)
    door_leaf(door_leaf_r)
    p["roof low"] = r = ot.block(s, "lower roof", 12.32, 4.46, 26)
    metal_roof(r)
    p["roof up"] = r = ot.block(s, "upper roof", 12.32, 6.2, 24)
    metal_roof(r)
    r.fill("#8f979c", r.box(7.4, 1.0, 8.5, 2.6), 0.6)                            # one sheet patched in newer tin
    p["green"] = ot.flat(s, "green trim", GREEN, 0.14)
    p["white"] = ot.flat(s, "white trim", "#dcd6c6", 0.1)
    p["galv"] = r = ot.flat(s, "galvanized", GALV, 0.18)
    r.drip(0.5, 0.7, 0.6, 0.16, "#8a6a48", 0.45)
    p["sign"] = r = ot.block(s, "header board", 5.56, 0.74, 44)
    r.fill(GREEN)
    r.fill("#e6e0cc", r.box(0.08, 0.07, 5.48, 0.67))
    r.mottle(0.7, 0.3, 0.07)
    r.shade(r.box(0.08, 0.07, 5.48, 0.2) * r.noise(0.4, 0.15), "#8a7a54", 0.6)
    for x in (0.3, 5.2):
        r.drip(x, 0.6, 0.45, 0.07, "#8a5a38", 0.55)
    p["notice"] = r = ot.block(s, "notice board", 1.96, 1.14, 80)
    r.fill(GREEN)
    r.fill("#b08a5a", r.box(0.08, 0.08, 1.88, 1.06))
    r.mottle(0.1, 0.1, 0.1)
    for x, y, w, h, c in ((0.16, 0.56, 0.4, 0.42, "#efe9da"), (0.64, 0.4, 0.46, 0.56, "#e8dfae"), (1.2, 0.62, 0.52, 0.34, "#efe9da"),
                          (0.2, 0.14, 0.34, 0.3, "#cfdce4")):
        r.fill(c, r.box(x, y, x + w, y + h))
        r.fill("#c23a2e", r.oval(x + w / 2, y + h - 0.03, 0.02, 0.02))
        for k in range(int(h / 0.08) - 1):
            r.shade(r.box(x + 0.05, y + 0.06 + 0.08 * k, x + w - 0.05 - 0.1 * (k % 2), y + 0.085 + 0.08 * k), "#4a4a52", 0.55)
    for x, c in ((1.3, "#2a5aa0"), (1.5, "#c23a2e"), (1.7, "#e8e0d0")):            # rosettes
        r.fill(c, r.box(x - 0.04, 0.16, x + 0.04, 0.42) + r.oval(x, 0.44, 0.09, 0.09))
        r.fill("#e0b84a", r.oval(x, 0.44, 0.035, 0.035))
    p["apron"] = r = ot.block(s, "apron", 24.4, 15.2, 22)
    r.fill("#8b867b")
    r.mottle(2.0, 2.0, 0.09)
    for k in range(1, 8):
        r.shade(r.box(3.05 * k, 0, 3.05 * k + 0.05, 15.2), "#4a443a", 0.5)
    r.shade(r.box(0, 7.55, 24.4, 7.6), "#4a443a", 0.5)
    mid = CX + 12.0
    r.fill("#a29c8e", r.box(mid - 2.1, 0.2, mid + 2.1, 15.0), 0.8)
    for _ in range(260):                                                          # straw and what follows cattle
        x = float(r.rng.normal(mid, 2.4))
        y = float(r.rng.uniform(0.3, 14.9))
        a = float(r.rng.uniform(0, math.pi))
        r.fill(STRAW, r.line(x, y, x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 0.05), 0.75)
    for x, y, rr in ((10.3, 1.2, 0.3), (8.1, 0.8, 0.22), (20.6, 4.0, 0.7), (22.1, 6.4, 0.5)):
        r.shade(r.oval(x, y, rr, rr * 0.7, 0.5) * r.noise(0.2, 0.2), "#4a3414", 0.8)
    p["concrete"] = r = ot.flat(s, "concrete", CONC, 0.16)
    p["trough"] = r = ot.block(s, "wash trough", 1.6, 0.78, 50)
    r.fill(GALV)
    r.mottle(0.3, 0.2, 0.12)
    r.fill("#46707c", r.box(0.08, 0.08, 1.52, 0.7))
    r.light(r.line(0.2, 0.2, 0.9, 0.6, 0.06, 0.03), "#dceef0", 0.6)
    p["bale"] = r = ot.block(s, "hay bale side", 0.96, 0.38, 70)
    r.fill(STRAW)
    r.mottle(0.05, 0.2, 0.22)
    for _ in range(70):
        x, y = float(r.rng.uniform(0, 0.96)), float(r.rng.uniform(0, 0.38))
        r.fill(("#efd27a", "#a8822c")[int(r.rng.integers(2))], r.line(x, y, x + 0.12, y + float(r.rng.uniform(-0.03, 0.03)), 0.012), 0.8)
    for x in (0.25, 0.7):
        r.fill("#c4562c", r.box(x, 0, x + 0.025, 0.38))
    r.shade(r.box(0, 0, 0.96, 0.05), "#4a3410", 0.6)
    p["bale top"] = r = ot.flat(s, "hay bale top", "#dcba58", 0.3)
    p["timber"] = r = ot.flat(s, "dark timber", "#54402a", 0.2)

    # inside: the walls seen from the aisle, the boarded roof, the floor
    for name, L, win, back in (("in front", 16.8 - 2 * WT, (), False), ("in back", 16.8 - 2 * WT, (), True)):
        p[name] = r = ot.block(s, name, L, RIDGE - 0.2, 20)
        r.fill("#d9d2bd")
        r.mottle(1.4, 1.0, 0.08)
        for k in range(int(L / 0.6)):
            r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.07, RIDGE), "#6a5838", 0.55)
        for y in (1.3, EAVE, 6.4):
            r.fill(OAK, r.box(0, y - 0.09, L, y + 0.09))
        r.shade((1 - op.ramp(r.Y, 0, 1.6)) * r.noise(0.5, 0.4), "#5a4020", 0.7)
        u = (lambda x: x - (X0 + WT)) if back else (lambda x: (X1 - WT) - x)
        for x, c in ((-9.2, "#2a5aa0"), (-7.4, "#c23a2e"), (1.2, "#c23a2e"), (3.3, "#e0b84a")):
            r.fill("#efe9da", r.box(u(x) - 0.22, 2.0, u(x) + 0.22, 2.5))
            r.fill(c, r.oval(u(x), 1.92, 0.14, 0.14) + r.box(u(x) - 0.07, 1.62, u(x) - 0.01, 1.9) + r.box(u(x) + 0.01, 1.66, u(x) + 0.07, 1.9))
        x = u(-10.0 if not back else 4.0)                                        # a hay fork leaning, a coiled hose
        r.fill("#7a5630", r.line(x, 0.1, x + 0.22, 1.85, 0.06))
        for k in (-0.09, 0.0, 0.09):
            r.fill("#3a3e42", r.line(x + 0.22 + k, 1.85, x + 0.27 + k, 2.2, 0.025))
        x = u(-6.4 if not back else 0.6)
        for k in range(3):
            r.fill("#2f6a3c", r.oval(x, 1.75, 0.3 - 0.06 * k, 0.3 - 0.06 * k))
            r.fill("#d9d2bd", r.oval(x, 1.75, 0.265 - 0.06 * k, 0.265 - 0.06 * k))
    for name, L, win in (("in west", 11.6 - 2 * WT, [(z - (Z0 + WT)) for z in (-4.1, -2.1, 0.0, 2.1, 4.1)]),
                         ("in east", 11.6 - 2 * WT, [((Z1 - WT) - z) for z in (-3.7, 3.7)])):
        if name == "in west":
            win = [L - u for u in win]                                           # seen from the east: left is south
        else:
            win = [L - u for u in win]
        p[name] = r = ot.block(s, name, L, EAVE, 28)
        r.fill("#d9d2bd")
        r.mottle(1.4, 1.0, 0.08)
        for k in range(int(L / 0.6)):
            r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.07, EAVE), "#6a5838", 0.55)
        r.fill(CONC, r.box(0, 0, L, STEM))
        r.shade((1 - op.ramp(r.Y, 0, 1.4)) * r.noise(0.5, 0.4), "#5a4020", 0.7)
        for u in win:
            r.fill(GREEN, r.box(u - 0.8, 2.0, u + 0.8, 3.1))
            r.fill("#a9cbd8", r.box(u - 0.71, 2.07, u + 0.71, 3.03))
            r.fill(GREEN, r.box(u - 0.25, 2.07, u - 0.2, 3.03) + r.box(u + 0.2, 2.07, u + 0.25, 3.03))
            r.light(r.oval(u, 0.4, 1.0, 0.7, 0.9), "#f0dc9c", 0.3)
    p["ceiling"] = r = ot.block(s, "roof boards", 11.6, 10.6, 18)
    r.fill("#8a6a44")
    r.mottle(2.0, 0.4, 0.14)
    for k in range(26):
        r.shade(r.box(0, 0.42 * k, 11.6, 0.42 * k + 0.035), "#3a2414", 0.6)
    for k in range(7):
        r.fill("#54391f", r.box(0.4 + 1.8 * k, 0, 0.62 + 1.8 * k, 10.6))
    p["floor"] = r = ot.block(s, "barn floor", 16.08, 10.88, 30)
    r.fill("#8d877a")
    r.mottle(1.2, 1.2, 0.1)
    for a, b in ((0.0, A0 - 0.25 - (X0 + WT)), (A1 + 0.25 - (X0 + WT), 16.08)):
        bed = r.box(a, 0, b, 10.88)
        r.fill(STRAW, bed)
        r.shade(bed * r.noise(0.5, 0.5), "#7a5a1c", 0.55)
        for _ in range(420):
            x, y = float(r.rng.uniform(a, b - 0.25)), float(r.rng.uniform(0.1, 10.7))
            ang = float(r.rng.uniform(0, math.pi))
            r.fill(("#f0d67e", "#a07c28", "#e2bc54")[int(r.rng.integers(3))], r.line(x, y, x + 0.24 * math.cos(ang), y + 0.24 * math.sin(ang), 0.035))
        r.shade(r.box(a, 0, b, 10.88) * r.oval((a + b) / 2, 3.0, 1.1, 0.8, 0.7), "#5a3c10", 0.55)
    mid = CX - (X0 + WT)
    for y in (2.0, 8.6):
        r.fill("#5a5a58", r.oval(mid, y, 0.22, 0.22))
        r.fill("#34363a", r.oval(mid, y, 0.15, 0.15))
    p["pail"] = r = ot.flat(s, "pail", "#8f979c", 0.2)
    p["chair"] = r = ot.flat(s, "folding chair", "#b5362c", 0.16)
    p["boot"] = r = ot.flat(s, "boots", "#2f2a22", 0.2)
    p["rail"] = r = ot.strip(s, "oak rail", 8.0, 0.2, 64)
    r.fill(OAK)
    r.mottle(1.6, 0.06, 0.2)
    for k in range(20):
        x = float(r.rng.uniform(0, 7.8))
        r.shade(r.box(x, 0.02 + 0.14 * float(r.rng.random()), x + 0.3, 0.05 + 0.16 * float(r.rng.random())), "#3a2410", 0.5)
    p["ribbon b"] = r = ot.block(s, "blue ribbon", 0.24, 0.34, 80)
    p["ribbon r"] = q = ot.block(s, "red ribbon", 0.24, 0.34, 80)
    for reg, c in ((r, "#275896"), (q, "#b5332a")):
        reg.fill("#efe9da")
        reg.fill(c, reg.oval(0.12, 0.22, 0.09, 0.09) + reg.box(0.06, 0.02, 0.11, 0.2) + reg.box(0.13, 0.04, 0.18, 0.2))
        reg.fill("#e0b84a", reg.oval(0.12, 0.22, 0.035, 0.035))
    p["lamp"] = r = ot.flat(s, "lamp glass", "#ffedb0", 0.04)
    op.glows(r, 0, 0, 1.0, 0.7)
    return p


def gambrel(t, p, z, south, r, v_of):
    """The gambrel triangle-and-trapezoid over an end wall."""
    lo, hi = [(X0, EAVE), (X1, EAVE), (2.8, MID), (-8.8, MID)], [(-8.8, MID), (2.8, MID), (CX, RIDGE)]
    for pts in (lo, hi):
        if not south:
            pts = [pts[1], pts[0]] + ([pts[3], pts[2]] if len(pts) == 4 else [pts[2]])
        sh.shape(t, r, [(x, y, z) for x, y in pts], [(v_of(x), y) for x, y in pts])


def roof_planes(t, r_low, r_up, thick=0.17, under=None):
    """The four slopes, west to east; under: draw their undersides with this piece instead."""
    za, zb = Z0 - 0.36, Z1 + 0.36
    for i in range(4):
        (xa, ya), (xb, yb) = ROOF[i], ROOF[i + 1]
        r = under or (r_low if i in (0, 3) else r_up)
        run = math.hypot(xb - xa, yb - ya)
        if under:
            sh.shape(t, r, [(xa, ya - thick, za), (xb, yb - thick, zb - (zb - za)), (xb, yb - thick, zb), (xa, ya - thick, zb)],
                     [(0, 0), (0, run), (11.6, run), (11.6, 0)], 0.75)
        elif i < 2:                                                             # west: eave at xa, seen from the west
            sh.shape(t, r, [(xa, ya, za), (xa, ya, zb), (xb, yb, zb), (xb, yb, za)], [(0, 0), (12.32, 0), (12.32, run), (0, run)])
        else:
            sh.shape(t, r, [(xb, yb, zb), (xb, yb, za), (xa, ya, za), (xa, ya, zb)], [(0, 0), (12.32, 0), (12.32, run), (0, run)])


def verge(t, r):
    """The white barge boards at both gable ends."""
    for z, south in ((Z1 + 0.36, True), (Z0 - 0.36, False)):
        for i in range(4):
            (xa, ya), (xb, yb) = ROOF[i], ROOF[i + 1]
            pts = [(xa, ya - 0.2, z), (xb, yb - 0.2, z), (xb, yb, z), (xa, ya, z)]
            if not south:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            bits.quad(t, r, *pts)


def cupola(t, p, z, far):
    y = RIDGE
    t.box((CX, y + 0.25, z), (1.16, 0.72, 1.16), p["green"], sides="SNEW")
    n = 4 if far else 8
    if not far:
        sh.round_wall(t, p["galv"], CX, z, 0.6, y + 0.58, y + 1.1, n, turn=math.pi / 8)
    sh.cap(t, p["galv"], CX, z, 0.84, y + (0.6 if far else 1.08), n, peak=0.9 if far else 0.46, turn=math.pi / n)
    if not far:
        bits.beam(t, p["boot"], (CX, y + 1.5, z), (CX, y + 1.92, z), 0.07)
        t.box((CX, y + 1.72, z), (0.3, 0.1, 0.06), p["boot"], sides="SNU")


def outside(t, p, far):
    holes = [] if far else [((A0 + A1) / 2, A1 - A0, 0.04, AH)]
    t.wall("south", Z1, X0, X1, 0.0, EAVE, p["front"].cut(0, 0, 16.8, EAVE), holes)
    t.wall("north", Z0, X0, X1, 0.0, EAVE, p["back"].cut(0, 0, 16.8, EAVE), holes)
    gambrel(t, p, Z1, True, p["front"], lambda x: x - X0)
    gambrel(t, p, Z0, False, p["back"], lambda x: X1 - x)
    t.face("west", Z0, Z1, 0.0, EAVE, X0, p["west"], whole=True)
    t.wall("east", X1, Z0, Z1, 0.0, EAVE, p["east"], [] if far else [(0.0, 2 * PZ, 0.04, PH)])
    roof_planes(t, p["roof low"], p["roof up"])
    cupola(t, p, -2.55, far)
    cupola(t, p, 2.55, far)
    # the wash-rack lean-to
    za, zb = -EZ - 0.3, EZ + 0.3
    quad = [(X1 - 0.1, 4.22, zb), (E1 + 0.3, 3.18, zb), (E1 + 0.3, 3.18, za), (X1 - 0.1, 4.22, za)]
    sh.shape(t, p["roof low"], quad, [(0, 4.46), (0, 0), (10.2, 0), (10.2, 4.46)])
    for pz in (EZ - 0.18, -1.6, 1.6, -EZ + 0.18):
        bits.beam(t, p["white"], (E1 - 0.16, 0.0 if far else 0.3, pz), (E1 - 0.16, 3.0, pz), 0.2)
    if far:
        for z in (Z1 + 0.135, Z0 - 0.135):
            for x in (-6.35, 0.35):
                t.face("south" if z > 0 else "north", x - 1.09, x + 1.09, 0.04, 3.79, z, p["door"], whole=True)
        return
    verge(t, p["white"])
    bits.beam(t, p["galv"], (CX, RIDGE + 0.19, Z0 - 0.38), (CX, RIDGE + 0.19, Z1 + 0.38), 0.24, 0.12, ends=True)
    for way, z, s in (("south", Z1, 1), ("north", Z0, -1)):
        for x in (-6.35, 0.35):                                                  # the doors rolled wide open
            t.face(way, x - 1.09, x + 1.09, 0.04, 3.79, z + s * 0.135, p["door"], whole=True)
            for side, at in (("east", x + 1.09), ("west", x - 1.09)):
                t.face(side, min(z, z + s * 0.135), max(z, z + s * 0.135), 0.04, 3.79, at, p["green"], whole=True)
        bits.beam(t, p["boot"], (CX - 4.6, 3.88, z + s * 0.12), (CX + 4.6, 3.88, z + s * 0.12), 0.12, 0.14, ends=True)
        wide, high = (5.56, 0.74) if s > 0 else (4.76, 0.66)
        t.face(way, CX - wide / 2, CX + wide / 2, 4.82 - high / 2, 4.82 + high / 2, z + s * 0.08, p["sign"], whole=True)
        # the doorway's depth
        for side, x in (("east", A0), ("west", A1)):
            t.face(side, min(z, z - s * WT), max(z, z - s * WT), 0.04, AH, x, p["white"], whole=True)
        t.flat_up(A0, A1, min(z, z - s * WT), max(z, z - s * WT), AH, p["white"], down=True, whole=True)
    for side, z in (("south", -PZ), ("north", PZ)):
        t.face(side, X1 - WT, X1, 0.04, PH, z, p["white"], whole=True)
    t.flat_up(X1 - WT, X1, -PZ, PZ, PH, p["white"], down=True, whole=True)
    t.flat_up(-12.0, 12.4, -7.6, 7.6, 0.04, p["apron"], whole=True)
    # lean-to: underside, edge boards, beam, braces, footings
    sh.shape(t, p["ceiling"], [(X1, 4.06, za), (E1 + 0.3, 3.02, za), (E1 + 0.3, 3.02, zb), (X1, 4.06, zb)], [(0, 0), (6.4, 0), (6.4, 10.2), (0, 10.2)], 0.7)
    bits.quad(t, p["white"], (E1 + 0.3, 3.0, zb), (E1 + 0.3, 3.0, za), (E1 + 0.3, 3.18, za), (E1 + 0.3, 3.18, zb))
    bits.quad(t, p["white"], (X1, 4.05, zb), (E1 + 0.3, 3.0, zb), (E1 + 0.3, 3.18, zb), (X1, 4.22, zb))
    bits.quad(t, p["white"], (E1 + 0.3, 3.0, za), (X1, 4.05, za), (X1, 4.22, za), (E1 + 0.3, 3.18, za))
    bits.beam(t, p["white"], (E1 - 0.16, 3.06, -EZ), (E1 - 0.16, 3.06, EZ), 0.22, ends=True)
    for pz in (-EZ + 0.18, -1.6, 1.6, EZ - 0.18):
        t.box((E1 - 0.16, 0.18, pz), (0.36, 0.28, 0.36), p["concrete"], sides="SNEWU")
        if pz < EZ - 0.5:
            bits.beam(t, p["green"], (E1 - 0.16, 2.46, pz), (E1 - 0.16, 2.98, pz + 0.62), 0.09)
    for x in (7.4, 9.8):                                                         # tie rails
        for z in (-3.6, -1.2, 1.2):
            bits.beam(t, p["galv"], (x, 0.0, z), (x, 1.12, z), 0.09)
        bits.beam(t, p["galv"], (x, 1.06, -3.68), (x, 1.06, 1.28), 0.08, ends=True)
    t.box((6.55, 0.42, 3.45), (1.6, 0.72, 0.78), p["galv"], per={"U": p["trough"]})
    # the bales
    t.box((9.85, 0.10, 3.10), (2.2, 0.12, 1.3), p["timber"], sides="SNEWU")
    for ly in range(3):
        y = 0.34 + ly * 0.40
        for ix in range(2 if ly < 2 else 1):
            bx = 9.85 + (-0.52 + ix * 1.04 if ly < 2 else 0.0)
            for dz in ((-0.30, 0.30) if ly < 2 else (0.02,)):
                t.box((bx, y, 3.10 + dz), (0.96, 0.38, 0.54), p["bale"], sides="SNEWU", per={"U": p["bale top"], "E": p["bale top"], "W": p["bale top"]})
    # the judging board
    for x in (8.4 - 0.88, 8.4 + 0.88):
        bits.beam(t, p["green"], (x, 0.0, 6.25), (x, 2.02, 6.25), 0.11)
    t.box((8.4, 1.48, 6.25), (1.96, 1.14, 0.10), p["notice"], sides="SN")
    t.box((8.4, 2.10, 6.25), (2.14, 0.10, 0.30), p["boot"], sides="SNEWUD")


def inside(t, p):
    ix0, ix1, iz0, iz1 = X0 + WT, X1 - WT, Z0 + WT, Z1 - WT
    t.flat_up(ix0, ix1, iz0, iz1, 0.05, p["floor"], whole=True)
    for way, z, r, v in (("north", iz1, p["in front"], lambda x: ix1 - x), ("south", iz0, p["in back"], lambda x: x - ix0)):
        for a, b, y0, y1 in ((ix0, A0, 0.04, EAVE), (A1, ix1, 0.04, EAVE), (A0, A1, AH, EAVE)):
            pts = [(a, y0), (b, y0), (b, y1), (a, y1)] if way == "south" else [(b, y0), (a, y0), (a, y1), (b, y1)]
            sh.shape(t, r, [(x, y, z) for x, y in pts], [(v(x), y) for x, y in pts])
        lo = [(ix0, EAVE), (ix1, EAVE), (2.6, MID - 0.14), (-8.6, MID - 0.14)]
        hi = [(-8.6, MID - 0.14), (2.6, MID - 0.14), (CX, RIDGE - 0.14)]
        for pts in (lo, hi):
            if way == "north":
                pts = [pts[1], pts[0]] + ([pts[3], pts[2]] if len(pts) == 4 else [pts[2]])
            sh.shape(t, r, [(x, y, z) for x, y in pts], [(v(x), y) for x, y in pts])
    t.face("east", iz0, iz1, 0.04, EAVE, ix0, p["in west"], whole=True)
    t.wall("west", ix1, iz0, iz1, 0.04, EAVE, p["in east"], [(0.0, 2 * PZ, 0.04, PH)])
    roof_planes(t, None, None, under=p["ceiling"])
    for z in (-3.2, 0.0, 3.2):                                                   # tie beams and lamps
        bits.beam(t, p["rail"], (-8.7, MID - 0.3, z + 0.3), (2.7, MID - 0.3, z + 0.3), 0.2, 0.24)
        bits.beam(t, p["boot"], (CX, 6.45, z), (CX, 8.8, z), 0.05)
        sh.cap(t, p["green"], CX, z, 0.34, 6.36, 6, peak=0.22)
        t.box((CX, 6.3, z), (0.24, 0.12, 0.24), p["lamp"], sides="SNEWD")
    for side_x, inner, outer in ((-8.05, -5.35, -10.85), (2.05, -0.65, 4.85)):
        for pz in (-5.10, -1.70, 1.70, 5.10):
            for y in (0.42, 0.84, 1.24):
                bits.beam(t, p["rail"], (side_x - 2.7, y, pz), (side_x + 2.7, y, pz), 0.08, 0.10, skip="d")
            bits.beam(t, p["timber"], (inner, 0.0, pz), (inner, 1.41, pz), 0.16, ends=False)
        for i, cz in enumerate((-3.4, 0.0, 3.4)):
            if side_x > 0 and i == 1:
                continue
            for y in (0.42, 0.84, 1.24):
                bits.beam(t, p["rail"], (inner, y, cz - 1.575), (inner, y, cz + 1.575), 0.08, 0.10, skip="d")
            x = inner + (0.12 if side_x < 0 else -0.12)
            t.box((x, 1.48, cz), (0.05, 0.34, 0.24), p["ribbon b" if i % 2 == 0 else "ribbon r"], sides="EWSNU")
    # somebody's kit beside the aisle: a pail, boots and a folding chair
    sh.round_wall(t, p["pail"], -4.75, 4.3, 0.17, 0.05, 0.42, 8)
    sh.cap(t, p["boot"], -4.75, 4.3, 0.17, 0.38, 8)
    for dx in (0.0, 0.2):
        t.box((-4.95 + dx, 0.19, 3.75), (0.14, 0.3, 0.17), p["boot"], sides="SNEWU")
        t.box((-4.95 + dx, 0.09, 3.9), (0.14, 0.1, 0.16), p["boot"], sides="SEWU")
    t.box((-4.7, 0.5, -3.9), (0.44, 0.06, 0.44), p["chair"], sides="SNEWUD")
    t.box((-4.92, 0.82, -3.9), (0.05, 0.36, 0.44), p["chair"], sides="EWSNU")
    for x in (-4.9, -4.5):
        for z in (-4.1, -3.7):
            bits.beam(t, p["galv"], (x, 0.05, z), (x, 0.48, z), 0.035)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_fair_barn", {"": {"seed": 211}}, paint, model,
         "Oxgate's fairground livestock barn, painted: a white gambrel barn with two cupolas, the show aisle's doors rolled open "
         "on six straw stalls with ribbons, the open wash rack with tie rails, trough, bales and judging board; blank headers.")
