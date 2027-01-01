"""The Moderne roller rink, painted: tan brick headhouse, marquee and fin, the barrel roof, the maple floor.

Run with:  python3 art/build.py oxgate_roller_rink_painted
Today's shape and solid (art/oxgate_roller_rink.py). The skate man has rows of pairs back in their cubbies and one
pair left on the counter, the popcorn is on, the organist's booth is lit and the floor is scuffed where the turns are.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

HW, ZR, ZP, ZF, T = 10.80, -15.00, 7.40, 13.20, 0.32
HWALL, HCROWN, HHEAD, HTOW, FLOOR = 5.20, 8.80, 6.20, 6.80, 0.052
ARCH = (-10.80, -7.80, -4.10, 0.00, 4.10, 7.80, 10.80)
BUFF, TERRA, TEAL, CORAL, CHROME, METAL = "#c5a782", "#ece5d5", "#1e6e72", "#cf503e", "#bcc4c9", "#899299"
DOOR = [(0.0, 2.80, 0.0, 2.50)]
REAR = [(0.0, 2.40, 0.0, 2.40)]
PORTAL = [(0.0, 6.0, FLOOR, 3.40)]
PIL = (-14.84, -10.40, -5.96, -1.52, 2.92, 7.24)
RX, R0, R1 = 8.40, -12.80, 5.40
RZC = (R0 + R1) / 2


def arch(x):
    return HWALL + (HCROWN - HWALL) * (1.0 - (x / HW) ** 2)


def buff(r):
    op.brick(r, BUFF, course=0.14, length=0.6, mortar="#d8c8a8", lively=0.3)
    r.mottle(4.0, 2.0, 0.08)


def glassblock(r, x0, y0, x1, y1, tag):
    r.cut(x0, y0, x1, y1, name=tag).blocks("#9ac4c2", 0.26, 0.26, 0.03, "#d4e4e0", vary=0.09, offset=0.0, tints=("#b8d8d4", "#7aaaac"), chance=0.3)
    op.glows(r, x0, y0, x1, y1)


def paint(s, st):
    p = {}
    W = 2 * HW
    p["front"] = r = ot.block(s, "front", W, HTOW, 46)
    buff(r)
    r.fill(TEAL, r.box(0, 0, W, 1.16))
    for k in range(48):
        r.shade(r.box(0.45 * k, 0, 0.45 * k + 0.03, 1.16), "#0a2c30", 0.6)
    for y, c in ((4.55, TERRA), (5.25, TERRA), (5.75, TERRA), (4.90, CORAL)):
        r.fill(c, r.box(0, y - 0.07, W, y + 0.07))
        r.shade(r.box(0, y - 0.13, W, y - 0.07), "#4a3424", 0.45)
    for i, x in enumerate((0.0, W - 2.6)):
        glassblock(r, x, 1.16, x + 2.6, 4.30, "fblock%d" % i)
        for my in (1.18, 1.95, 2.73, 3.50, 4.28):
            r.fill(CHROME, r.box(x, my - 0.03, x + 2.6, my + 0.03))
    for x in (HW - 4.8, HW + 4.8):
        r.fill(CHROME, r.box(x - 0.63, 1.17, x + 0.63, 2.93))
        r.fill("#f4efe2", r.box(x - 0.55, 1.25, x + 0.55, 2.85))
        r.fill(CORAL, r.oval(x - 0.1, 2.2, 0.3, 0.3))
        r.fill(TEAL, r.line(x - 0.4, 1.5, x + 0.4, 1.75, 0.1))
        for k in (-0.3, 0.0, 0.3):
            r.fill("#3a3430", r.oval(x + k, 1.5 + (k + 0.3) * 0.1 - 0.13, 0.08, 0.08))
    r.fill(CHROME, r.box(HW - 1.5, 0, HW + 1.5, 3.58))
    ot.glazing(r, HW - 1.38, 2.62, HW + 1.38, 3.44, 4, CHROME, False)
    for x in (-2.40, -1.60, 1.60, 2.40):
        r.fill(TERRA, r.box(HW + x - 0.08, 4.83, HW + x + 0.08, 6.73))
        r.shade(r.box(HW + x + 0.08, 4.83, HW + x + 0.18, 6.73), "#4a3424", 0.45)
    r.shade(r.box(HW - 6, 2.9, HW + 6, 3.6), "#201a16", 0.35)
    hm.old(r, 0.9, 10)
    p["headside"] = r = ot.block(s, "head side", ZF - ZP, HHEAD, 46)
    buff(r)
    r.fill(TEAL, r.box(0, 0, 6, 1.16))
    for y, c in ((4.55, TERRA), (5.25, TERRA), (5.75, TERRA), (4.90, CORAL)):
        r.fill(c, r.box(0, y - 0.07, 6, y + 0.07))
    hm.old(r, 0.9, 3)
    for name, x0 in (("block_e", 0.0), ("block_w", 3.8)):
        p[name] = r = ot.block(s, name, 2.0, 3.14, 50)
        glassblock(r, 0, 0, 2.0, 3.14, name + "g")
        for my in (0.02, 0.79, 1.57, 2.34, 3.12):
            r.fill(CHROME, r.box(0, my - 0.03, 2.0, my + 0.03))
    p["side"] = r = ot.strip(s, "hall side", 4.44, HWALL, 52)
    buff(r)
    r.fill(TEAL, r.box(0, 0, 4.44, 0.72))
    r.fill(TERRA, r.box(0, 3.55, 4.44, 3.66))
    r.shade(r.box(0, 3.45, 4.44, 3.55), "#4a3424", 0.45)
    glassblock(r, 0.34, 3.66, 4.10, 4.76, "clere")
    r.fill(CHROME, r.box(0.34, 4.18, 4.10, 4.23))
    for x in (1.58, 2.86):
        r.fill(CHROME, r.box(x, 3.66, x + 0.05, 4.76))
    r.fill(TERRA, r.box(0, 5.04, 4.44, 5.2))
    r.drip(1.2, 3.55, 2.0, 0.25, "#6a5238", 0.4)
    hm.old(r, 1.1, 1)
    p["pil"] = r = ot.block(s, "pilaster", 0.58, HWALL, 46)
    buff(r)
    r.fill(TEAL, r.box(0, 0, 0.58, 0.72))
    r.fill(TERRA, r.box(0, 5.05, 0.58, 5.2))
    p["back"] = r = ot.block(s, "back", W, HCROWN, 30)
    buff(r)
    r.fill(TEAL, r.box(0, 0, W, 0.72))
    r.fill(CHROME, r.box(HW - 1.3, 0, HW + 1.3, 2.52))
    fan = r.poly([(HW - 5.3, 5.55)] + [(HW + x, 5.55 + 2.35 * (1 - (x / 5.4) ** 2)) for x in (-5.2, -3.6, -1.8, 0.0, 1.8, 3.6, 5.2)] + [(HW + 5.3, 5.55)])
    r.fill("#9ac4c2", fan)
    r.light(fan * op.ramp(r.Y, 5.5, 8.0), "#e0f0ec", 0.5)
    r.fill(TERRA, r.box(HW - 5.3, 5.48, HW + 5.3, 5.62))
    for x in (-3.6, -1.8, 0.0, 1.8, 3.6):
        r.fill(CHROME, r.box(HW + x - 0.04, 5.55, HW + x + 0.04, 5.55 + 2.35 * (1 - (x / 5.4) ** 2)))
    op.glows(r, HW - 3.6, 5.6, HW + 3.6, 7.0)
    hm.old(r, 1.3, 10)
    p["roof"] = r = ot.strip(s, "vault", 4.4, 3.8, 34)
    r.fill(METAL)
    r.mottle(1.4, 1.0, 0.13)
    for k in range(8):
        x = 0.55 * k
        r.shade(r.box(x, 0, x + 0.05, 3.8), "#3a4248", 0.55)
        r.light(r.box(x + 0.05, 0, x + 0.09, 3.8), "#e8f0f4", 0.45)
    r.fill("#6b747b", r.box(0, 0, 4.4, 0.1))
    r.drip(1.5, 3.8, 2.6, 0.3, "#8a5a36", 0.4)
    r.drip(3.4, 2.4, 1.6, 0.2, "#8a5a36", 0.3)
    p["flat"] = hm.tar(s, "head roof", 21.6, 5.8)
    p["cope"] = hm.coping(s, TERRA)
    p["marquee"] = r = ot.block(s, "marquee", 10.2, 1.30, 56)
    r.fill(TEAL)
    r.fill("#f4efe2", r.box(0.3, 0.22, 9.9, 1.08))
    r.raised(0.3, 0.22, 9.9, 1.08, 0.05, sunk=True)
    r.fill(CORAL, r.box(0, 0, 10.2, 0.13))
    r.fill(CORAL, r.box(0, 1.17, 10.2, 1.30))
    for k in range(34):
        r.fill("#fff0b0", r.oval(0.15 + 0.3 * k, 1.235, 0.045, 0.045))
        r.fill("#fff0b0", r.oval(0.15 + 0.3 * k, 0.065, 0.045, 0.045))
    op.glows(r, 0.3, 0.22, 9.9, 1.08)
    p["cheek"] = r = ot.block(s, "cheek", 2.34, 1.30, 50)
    r.fill(TEAL)
    r.fill("#f4efe2", r.box(0.2, 0.22, 2.14, 1.08))
    r.fill(CORAL, r.box(0, 0, 2.34, 0.13))
    r.fill(CORAL, r.box(0, 1.17, 2.34, 1.30))
    p["soffit"] = r = ot.block(s, "soffit", 11.8, 2.2, 24)
    r.fill("#2a5a5e")
    for y in (0.65, 1.45):
        r.light(r.oval(5.9, y, 4.6, 0.4, 0.3), "#fff0c0", 0.5)
        r.fill("#faebaf", r.box(1.7, y - 0.12, 10.1, y + 0.12))
        op.glows(r, 1.7, y - 0.12, 10.1, y + 0.12)
    p["fin"] = r = ot.block(s, "fin", 1.56, 5.2, 46)
    r.fill(CORAL)
    r.mottle(0.6, 1.4, 0.1)
    r.fill("#f4efe2", r.box(0.32, 0.25, 1.24, 3.75))
    r.raised(0.32, 0.25, 1.24, 3.75, 0.05, sunk=True)
    for y in (4.05, 4.45, 4.85):
        r.fill(CHROME, r.box(0, y - 0.05, 1.56, y + 0.05))
        r.shade(r.box(0, y - 0.12, 1.56, y - 0.05), "#4a1c14", 0.6)
    r.drip(1.3, 3.7, 2.4, 0.16, "#8a4a30", 0.45)
    p["chrome"] = ot.flat(s, "chrome", CHROME, 0.1)
    p["coral"] = ot.flat(s, "coral", CORAL, 0.1)
    p["teal"] = ot.flat(s, "teal", TEAL, 0.13)
    p["steel"] = ot.flat(s, "steel", "#353b42", 0.12)
    p["terra"] = ot.flat(s, "terra", TERRA, 0.07)
    p["lamp"] = r = ot.flat(s, "globe", "#faebaf", 0.02)
    op.glows(r, 0.05, 0.05, 0.95, 0.65)
    p["apron"] = r = ot.block(s, "apron", 11.6, 2.2, 24)
    hm.tiles(r, "#dcd6c8", "#c4bcac", 0.55)

    # indoors: the hall
    zl = ZP - T / 2 - (ZR + T)
    p["iside"] = r = ot.strip(s, "hall in", 4.44, HWALL - FLOOR, 46)
    hm.wall_in(r, "#d8c8a4")
    r.fill(TEAL, r.box(0, 0, 4.44, 1.3))
    r.fill(CORAL, r.box(0, 1.3, 4.44, 1.46))
    r.cut(0.34, 3.61, 4.10, 4.71, name="inclere").blocks("#c4e0dc", 0.26, 0.26, 0.03, "#8aa8a4", vary=0.08, offset=0.0)
    r.fill("#8a7450", r.box(0, 0, 0.14, HWALL))
    r.fill(CORAL, r.oval(2.2, 2.5, 0.42, 0.42))
    r.fill("#d8c8a4", r.oval(2.2, 2.5, 0.28, 0.28))
    r.fill(TEAL, r.line(0.7, 2.25, 3.7, 2.75, 0.14))
    xl = 2 * (HW - T)
    p["ipart"] = r = ot.block(s, "part in", xl, HWALL - FLOOR, 30)
    hm.wall_in(r, "#d8c8a4")
    r.fill(TEAL, r.box(0, 0, xl, 1.3))
    r.fill(TEAL, r.box(xl / 2 - 3.1, 3.33, xl / 2 + 3.1, 3.5))
    r.letters("SKATE", xl / 2, 3.9, 0.6, CORAL, thick=0.24, thin=0.18, serif=False)
    p["iback"] = r = ot.block(s, "back in", xl, HCROWN - FLOOR, 28)
    hm.wall_in(r, "#d8c8a4")
    r.fill(TEAL, r.box(0, 0, xl, 1.3))
    r.fill(CORAL, r.box(0, 1.3, xl, 1.46))
    r.fill(CHROME, r.box(xl / 2 - 1.3, 0, xl / 2 + 1.3, 2.47))
    fan = r.poly([(xl / 2 - 5.3, 5.5)] + [(xl / 2 + x, 5.5 + 2.35 * (1 - (x / 5.4) ** 2)) for x in (-5.2, -3.6, -1.8, 0.0, 1.8, 3.6, 5.2)] + [(xl / 2 + 5.3, 5.5)])
    r.fill("#dceee8", fan)
    for x in (-3.6, -1.8, 0.0, 1.8, 3.6):
        r.fill("#7a8a90", r.box(xl / 2 + x - 0.04, 5.5, xl / 2 + x + 0.04, 5.5 + 2.35 * (1 - (x / 5.4) ** 2)))
    hm.poster(r, 3.0, 2.0, 1.2, 1.5, "#f4efe2", CORAL)
    hm.poster(r, xl - 4.4, 2.0, 1.2, 1.5, "#f0e8cc", TEAL)
    p["vaultin"] = r = ot.strip(s, "vault in", 4.4, 3.8, 24)
    r.fill("#b8a684")
    r.mottle(1.4, 1.2, 0.14)
    for k in range(11):
        r.shade(r.box(0, 0.36 * k, 4.4, 0.36 * k + 0.04), "#5a4428", 0.45)
    r.fill("#6a5436", r.box(0, 0, 0.18, 3.8))
    p["hfloor"] = r = ot.block(s, "hall floor", xl, zl, 34)
    X = lambda x: x + HW - T
    Y = lambda z: (ZP - T / 2) - z
    r.fill("#dcd6c8")
    r.mottle(2.0, 2.0, 0.12)
    r.blocks("#dcd6c8", 1.2, 1.2, 0.015, "#8a8478", vary=0.05, offset=0.0, tints=("#c8c0b0",), chance=0.3)
    m = r.cut(X(-RX), Y(R1), X(RX), Y(R0), name="maple")
    m.blocks("#c99252", 0.17, 1.8, 0.008, "#8a5c30", vary=0.07, tints=("#d4a260", "#bc8446"), chance=0.35)
    m.mottle(3.0, 4.0, 0.07)
    w, h = m.mw, m.mh
    for a, b, c, d, col in ((2.2, 1.28, w - 2.2, 1.52, TEAL), (2.2, h - 1.52, w - 2.2, h - 1.28, TEAL), (2.08, 1.3, 2.32, h - 1.3, TEAL), (w - 2.32, 1.3, w - 2.08, h - 1.3, TEAL)):
        m.fill(col, m.box(a, b, c, d))
    m.fill(CORAL, m.box(w / 2 - 1.7, h / 2 - 1.7, w / 2 + 1.7, h / 2 + 1.7))
    m.fill("#d4a260", m.box(w / 2 - 1.35, h / 2 - 1.35, w / 2 + 1.35, h / 2 + 1.35))
    ring = m.oval(w / 2, h / 2, 5.6, 7.2, 0.6) - m.oval(w / 2, h / 2, 3.6, 5.2, 0.6)
    m.shade(ring.clip(0, 1) * (0.5 + 0.6 * m.noise(0.2, 0.9)), "#5a3818", 0.28)     # scuffed where they turn
    m.light(m.oval(w * 0.35, h * 0.4, 1.2, 5.0, 1.4), "#fff0d0", 0.25)

    # the foyer
    fl = ZF - T - (ZP + T / 2)
    p["yfront"] = r = ot.block(s, "foyer front", xl, 5.92 - FLOOR, 30)
    hm.wall_in(r, "#e8dcc0", TEAL, 1.16)
    for x in (0.0, xl - 2.3):
        r.cut(x, 1.16, x + 2.3, 4.25, name="yblock%d" % (x > 0)).blocks("#c4e0dc", 0.26, 0.26, 0.03, "#8aa8a4", vary=0.08, offset=0.0)
    r.fill(CHROME, r.box(xl / 2 - 1.5, 0, xl / 2 + 1.5, 3.5))
    ot.glazing(r, xl / 2 - 1.38, 2.6, xl / 2 + 1.38, 3.4, 4, CHROME, False, True)
    p["ypart"] = r = ot.block(s, "foyer back", xl, 5.92 - FLOOR, 36)
    hm.wall_in(r, "#e8dcc0", TEAL, 1.16)
    c = xl / 2
    r.fill(TEAL, r.box(c - 3.12, 3.33, c + 3.12, 3.5))
    u = c - (-6.6)                                                               # looking north: east is on the left
    u = c + 6.6                                                                  # the rental racks, west
    for x, name in ((c + 4.1, "racks"),):
        r.fill("#4e3827", r.box(x, 0.04, x + 5.0, 2.44))
        for j in range(4):
            for k in range(8):
                a, b = x + 0.08 + 0.615 * k, 0.12 + 0.58 * j
                r.fill("#2a1c10", r.box(a, b, a + 0.55, b + 0.48))
                if r.rng.random() < 0.82:
                    col = ("#e8d8b0", "#8a5030", "#d8d4cc")[int(r.rng.integers(3))]
                    r.fill(col, r.box(a + 0.08, b + 0.14, a + 0.26, b + 0.42) + r.box(a + 0.08, b + 0.12, a + 0.44, b + 0.24))
                    for q in (0.13, 0.39):
                        r.fill("#c8403a", r.oval(a + q, b + 0.07, 0.055, 0.055))
    x = c - 6.6 - 1.37
    r.fill(TEAL, r.box(x, 2.0, x + 2.74, 2.76))
    r.fill("#f4efe2", r.box(x + 0.07, 2.06, x + 2.67, 2.70))
    hm.poster(r, x, 3.2, 1.0, 1.1, "#f0e8cc", CORAL)
    p["yside"] = r = ot.block(s, "foyer side", fl, 5.92 - FLOOR, 30)
    hm.wall_in(r, "#e8dcc0", TEAL, 1.16)
    hm.poster(r, 2.2, 1.7, 1.1, 1.4, "#f4efe2", CORAL)
    p["yfloor"] = r = ot.block(s, "foyer floor", xl, fl, 30)
    hm.tiles(r, "#dcd6c8", None, 0.4, "#a8a294")
    for ix in range(-4, 5):
        for iz in range(3):
            if (ix + iz) % 2 == 0:
                u, v = ix * 1.60 + HW - T, ZF - T - (8.40 + iz * 1.70)
                r.fill("#3b6b6e", r.box(u - 0.65, v - 0.7, u + 0.65, v + 0.7), 0.9)
    r.shade(r.oval(xl / 2, fl / 2, 1.5, 3.0, 1.0), "#5a5040", 0.22)
    p["yceil"] = r = ot.block(s, "foyer ceiling", xl, fl, 14)
    hm.ceiling(r, lamps=[(x, fl / 2, 1.8, 0.45) for x in (3.6, 10.5, 17.4)])
    p["jamb"] = ot.flat(s, "jamb", CHROME, 0.12)
    p["door"] = r = ot.block(s, "door leaf", 1.14, 2.44, 46)
    r.fill(CHROME)
    ot.glazing(r, 0.14, 0.28, 1.0, 2.2, 1, "#8a9298", False, True)
    r.fill("#353b42", r.box(0.1, 1.1, 1.04, 1.18))
    p["counter"] = r = ot.strip(s, "rental counter", 2.7, 1.0, 46)
    r.fill(TEAL)
    r.fill(CORAL, r.box(0, 0.66, 2.7, 0.78))
    r.fill(CHROME, r.box(0, 0.08, 2.7, 0.14))
    for k in range(3):
        r.raised(0.1 + 0.9 * k, 0.2, 0.8 + 0.9 * k, 0.6, 0.04, sunk=True)
    p["snack"] = r = ot.strip(s, "snack counter", 2.7, 1.0, 46)
    r.fill(CORAL)
    r.fill(TERRA, r.box(0, 0.66, 2.7, 0.78))
    r.fill(CHROME, r.box(0, 0.08, 2.7, 0.14))
    for k in range(9):
        r.shade(r.box(0.3 * k, 0.16, 0.3 * k + 0.05, 0.62), "#5a1c14", 0.6)
    p["pop"] = r = ot.block(s, "popcorn", 0.68, 0.58, 80)
    r.fill(CHROME)
    r.fill("#5a4020", r.box(0.07, 0.1, 0.61, 0.46))
    for _ in range(60):
        r.fill("#f8e8a0", r.oval(float(r.rng.uniform(0.11, 0.57)), 0.12 + float(r.rng.uniform(0, 0.2) ** 1.0), 0.035, 0.03))
    r.fill(CORAL, r.box(0, 0.46, 0.68, 0.58))
    p["bench"] = r = ot.block(s, "bench", 0.56, 2.8, 30)
    r.fill("#4e3827")
    for k in range(1, 4):
        r.shade(r.box(0.14 * k, 0, 0.14 * k + 0.02, 2.8), "#1c1008", 0.8)
    p["dasher"] = r = ot.strip(s, "dasher", 2.6, 1.04, 46)
    r.fill(TEAL)
    r.mottle(0.6, 0.3, 0.14)
    r.fill(TERRA, r.box(0, 0.62, 2.6, 0.72))
    for k in range(2):
        r.shade(r.box(1.3 * k, 0, 1.3 * k + 0.03, 1.04), "#06282c", 0.7)
    r.shade(r.box(0, 0.06, 2.6, 0.36) * op.ramp(r.noise(0.5, 0.06), 0.55, 0.8), "#101418", 0.6)
    p["booth"] = r = ot.block(s, "booth", 3.6, 1.40, 40)
    r.fill(TEAL)
    r.fill(CORAL, r.box(0, 1.28, 3.6, 1.40))
    for k in range(6):
        r.raised(0.1 + 0.58 * k, 0.15, 0.6 + 0.58 * k, 1.1, 0.04, sunk=True)
    p["booth_glass"] = r = ot.block(s, "booth glass", 3.3, 1.24, 46)
    r.fill("#8fb8c0")
    r.fill("#3a2a20", r.box(0.4, 0, 2.0, 0.4))
    r.fill("#f0ead8", r.box(0.55, 0.3, 1.85, 0.4))
    r.fill("#8a3a30", r.oval(2.45, 0.5, 0.28, 0.34))
    r.fill("#d8a882", r.oval(2.45, 0.95, 0.16, 0.18))
    for x in (0.02, 1.1, 2.2, 3.24):
        r.fill(CHROME, r.box(x, 0, x + 0.04, 1.24))
    op.glows(r, 0.1, 0.1, 3.2, 1.2)
    p["ball"] = r = ot.block(s, "mirror ball", 0.64, 0.64, 60)
    r.blocks("#c4ccd4", 0.1, 0.1, 0.008, "#4a525a", vary=0.3, offset=0.0, tints=("#f8f8ff", "#8a98a8"), chance=0.4)
    return p


def lunette(t, r, z, north, u_of, v0, light=None):
    for x0, x1 in zip(ARCH, ARCH[1:]):
        a, b = (x1, x0) if north else (x0, x1)
        pts = [(a, HWALL, z), (b, HWALL, z), (b, arch(b), z), (a, arch(a), z)]
        if arch(a) - HWALL < 0.01:
            pts = [pts[0], pts[1], pts[2]]
        elif arch(b) - HWALL < 0.01:
            pts = [pts[0], pts[1], pts[3]]
        sh.shape(t, r, pts, [(u_of(q[0]), q[1] - v0) for q in pts], light)


def vault(t, r, y_add, z0, z1, down=False):
    for x0, x1 in zip(ARCH, ARCH[1:]):
        y0, y1 = arch(x0) + y_add, arch(x1) + y_add
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        n = 1 if t.far else max(1, round((z1 - z0) / r.mw))
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            pts = [(x0, y0, b), (x1, y1, b), (x1, y1, a), (x0, y0, a)]
            at = [(0, 0), (0, L), (r.mw, L), (r.mw, 0)]
            if down:
                pts, at = [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]]
            sh.shape(t, r, pts, at, (0.8 if down else 0.9 + 0.1 * (1 - abs(x0 + x1) / 2 / HW)))


def model(t, p, st, far):
    none = ()
    # the headhouse
    t.wall("south", ZF, -HW, HW, 0, HHEAD, p["front"], none if far else DOOR, Y0=0.0)
    t.face("south", -3.8, 3.8, HHEAD, HTOW, ZF, p["front"], -HW, HW, 0.0, ground=False)
    t.face("north", -3.8, 3.8, 6.12, HTOW, ZF - T, p["cope"], whole=True, ground=False)
    for way, at in (("east", 3.8), ("west", -3.8)):
        t.face(way, ZF - T, ZF, HHEAD, HTOW, at, p["cope"], whole=True, ground=False)
    t.flat_up(-3.88, 3.88, ZF - T - 0.06, ZF + 0.06, HTOW + 0.1, p["terra"])
    t.face("south", -3.88, 3.88, HTOW - 0.08, HTOW + 0.1, ZF + 0.06, p["cope"], whole=True, ground=False)
    for s, way in ((1, "east"), (-1, "west")):
        t.face(way, ZP, ZF, 0, HHEAD, s * HW, p["headside"])
        t.face(way, 11.20, 13.20, 1.16, 4.30, s * (HW + 0.02), p["block_e" if s > 0 else "block_w"], whole=True)
    t.flat_up(-HW, HW, ZP, ZF, 6.12, p["flat"], whole=True)
    if not far:
        t.face("north", -HW, HW, 6.12, HHEAD, ZF - T, p["cope"], whole=True, ground=False)
        for s, way in ((1, "west"), (-1, "east")):
            t.face(way, ZP, ZF - T, 6.12, HHEAD, s * (HW - T), p["cope"], whole=True, ground=False)
        for x0, x1, z0, z1 in ((-HW, -3.8, ZF - T, ZF + 0.05), (3.8, HW, ZF - T, ZF + 0.05), (-HW - 0.05, -HW + T, ZP, ZF - T), (HW - T, HW + 0.05, ZP, ZF - T)):
            t.flat_up(x0, x1, z0, z1, HHEAD + 0.02, p["terra"])
    # the marquee: a trapezoid, its lit underside and the fin standing through it
    nose = ZF + 2.2
    y0, y1 = 3.56, 4.86
    sh.shape(t, p["marquee"], [(-5.1, y0, nose), (5.1, y0, nose), (5.1, y1, nose), (-5.1, y1, nose)], [(0, 0), (10.2, 0), (10.2, 1.3), (0, 1.3)], 1.0)
    for a, b in (((5.1, nose), (5.9, ZF)), ((-5.9, ZF), (-5.1, nose))):
        sh.shape(t, p["cheek"], [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(0, 0), (2.34, 0), (2.34, 1.3), (0, 1.3)])
    sh.shape(t, p["teal"], [(-5.9, y1, ZF), (-5.1, y1, nose), (5.1, y1, nose), (5.9, y1, ZF)], [(0, 0), (0, 0.7), (1, 0.7), (1, 0)])
    sh.shape(t, p["soffit"], [(-5.9, y0, ZF), (5.9, y0, ZF), (5.1, y0, nose), (-5.1, y0, nose)], [(0, 0), (11.8, 0), (11.0, 2.2), (0.8, 2.2)], 1.1)
    for s, way in ((1, "east"), (-1, "west")):
        t.face(way, ZF, ZF + 1.56, 4.86, 9.97, s * 0.43, p["fin"], whole=True, ground=False)
    t.face("south", -0.43, 0.43, 4.86, 9.97, ZF + 1.50, p["coral"], whole=True, ground=False)
    t.face("north", -0.43, 0.43, 6.8, 9.97, ZF, p["coral"], whole=True, ground=False)
    t.flat_up(-0.43, 0.43, ZF, ZF + 1.5, 9.97, p["coral"])
    t.box((0.0, 10.08, ZF + 0.56), (0.52, 0.24, 1.18), p["coral"], sides="SEW" if far else "SNEWU")
    if not far:
        t.box((0.0, 7.40, ZF + 1.54), (0.20, 5.10, 0.10), p["chrome"], sides="SEWU")
    # the rink hall
    for s, way in ((1, "east"), (-1, "west")):
        t.face(way, ZR, ZP, 0, HWALL, s * HW, p["side"], *((None, PIL[-1]) if way == "east" else (PIL[0], None)))
        for z in PIL:
            if far:
                continue
            x = s * (HW + 0.28)
            t.face(way, z - 0.29, z + 0.29, 0, HWALL, x, p["pil"], whole=True)
            a, b = sorted((s * HW, x))
            for zz, w2 in ((z + 0.29, "south"), (z - 0.29, "north")):
                t.face(w2, a, b, 0, HWALL, zz, p["pil"], whole=True)
            t.box((s * (HW + 0.12), HWALL + 0.06, z), (0.44, 0.14, 0.68), p["terra"], sides="SNEWU")
    t.wall("north", ZR, -HW, HW, 0, HWALL, p["back"], none if far else REAR, Y0=0.0)
    lunette(t, p["back"], ZR, True, lambda x: HW - x, 0.0)
    lunette(t, p["back"], ZP + T / 2, False, lambda x: x + HW, 0.0)
    vault(t, p["roof"], 0.14, ZR - 0.24, ZP + 0.20)
    if far:
        return
    for x0, x1 in zip(ARCH, ARCH[1:]):                                          # the vault's two edges
        for z, north in ((ZR - 0.24, True), (ZP + 0.20, False)):
            a, b = (x1, x0) if north else (x0, x1)
            sh.shape(t, p["terra"], [(a, arch(a) - 0.04, z), (b, arch(b) - 0.04, z), (b, arch(b) + 0.2, z), (a, arch(a) + 0.2, z)], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
    for z0, z1, w in ((ZF, ZF + 2.2, 5.8), (ZR - 1.4, ZR, 1.9)):
        t.flat_up(-w, w, z0, z1, 0.04, p["apron"], whole=True)
    t.box((0.0, 2.86, ZR - 0.56), (3.10, 0.12, 1.16), p["teal"], sides="SNEWUD")
    for way, x in (("east", 1.13), ("west", 1.19)):
        t.face(way, ZR - 1.19, ZR - 0.05, FLOOR, 2.38, x, p["door"], whole=True)
    cv.reveals(t, "south", ZF, T, DOOR, p["jamb"], y_from=FLOOR)
    cv.reveals(t, "north", ZR, T, REAR, p["jamb"], y_from=FLOOR)

    t.inside()
    x0, x1 = -HW + T, HW - T
    zr, zp0, zp1, zf = ZR + T, ZP - T / 2, ZP + T / 2, ZF - T
    # the hall
    t.face("east", zr, zp0, FLOOR, HWALL, x0, p["iside"], zr, None, FLOOR)
    t.face("west", zr, zp0, FLOOR, HWALL, x1, p["iside"], None, zp0, FLOOR)
    t.wall("south", zr, x0, x1, FLOOR, HWALL, p["iback"], REAR, Y0=FLOOR)
    lunette(t, p["iback"], zr, False, lambda x: x - x0, FLOOR)
    t.wall("north", zp0, x0, x1, FLOOR, HWALL, p["ipart"], PORTAL, Y0=FLOOR)
    lunette(t, p["terra"], zp0, True, lambda x: (x + HW) / 25, HWALL)
    vault(t, p["vaultin"], -0.04, zr, zp0, down=True)
    t.flat_up(x0, x1, zr, zp0, FLOOR, p["hfloor"], whole=True)
    cv.reveals(t, "south", zp1, T, PORTAL, p["jamb"], y_from=FLOOR)
    # trusses, globes, mirror ball
    for tz in (-10.40, -5.96, -1.52, 2.92):
        t.box((0.0, 5.30, tz), (HW * 2.0 - 0.64, 0.18, 0.16), p["steel"], sides="SNUD")
        for sx in (-7.80, -4.10, 0.0, 4.10, 7.80):
            top = arch(sx) - 0.04
            t.box((sx, (5.39 + top) / 2, tz), (0.14, top - 5.39, 0.14), p["steel"], sides="SNEW")
        for lx in (-4.40, 4.40):
            t.box((lx, 4.96, tz), (0.05, 0.50, 0.05), p["chrome"], sides="SE")
            t.box((lx, 4.54, tz), (0.34, 0.34, 0.34), p["lamp"], sides="SNEWUD")
    t.box((0.0, 7.55, RZC), (0.06, 2.30, 0.06), p["chrome"], sides="SNEW")
    t.box((0.0, 6.25, RZC), (0.64, 0.64, 0.64), p["ball"], sides="SNEWUD")
    # the boards round the floor
    for s in (-1, 1):
        t.box((s * RX, 0.56, RZC), (0.18, 1.04, R1 - R0), p["dasher"], sides="EW")
        t.box((s * RX, 1.11, RZC), (0.24, 0.10, R1 - R0 + 0.08), p["coral"], sides="SNEWU")
        for dz in (R0, R1):
            t.box((s * 4.85, 0.56, dz), (7.10, 1.04, 0.18), p["dasher"], sides="SNEW")
            t.box((s * 4.85, 1.11, dz), (7.16, 0.10, 0.24), p["coral"], sides="SNEWU")
        for bz in (-9.0, -3.7, 1.6):
            if s < 0 and bz == -3.7:
                continue                                                        # the booth stands there
            t.box((s * 9.95, 0.46, bz), (0.56, 0.10, 2.80), p["bench"], sides="SNEWUD")
            for dz in (-1.1, 1.1):
                t.box((s * 9.95, 0.23, bz + dz), (0.48, 0.40, 0.08), p["steel"], sides="SNEW")
    t.box((-9.50, 0.72, -3.70), (1.84, 1.40, 3.60), p["booth"], sides="SNE")
    t.box((-9.50, 1.46, -3.70), (1.92, 0.10, 3.68), p["coral"], sides="SNEU")
    t.face("east", -5.35, -2.05, 1.51, 2.75, -8.60, p["booth_glass"], whole=True)
    for z in (-5.48, -1.92):
        t.box((-8.60, 2.12, z), (0.10, 1.24, 0.10), p["chrome"], sides="SNEW")
    # The booth ends above the sill are solid up to the roof.
    for way, z in (("north", -5.54), ("south", -1.86)):
        t.face(way, -10.46, -8.54, 1.51, 2.73, z, p["booth"], whole=True, ground=False)
    t.box((-9.50, 2.80, -3.70), (1.92, 0.14, 3.68), p["terra"], sides="SNEUD")
    # the foyer
    t.wall("north", zf, x0, x1, FLOOR, 5.92, p["yfront"], DOOR, Y0=FLOOR)
    t.wall("south", zp1, x0, x1, FLOOR, 5.92, p["ypart"], PORTAL, Y0=FLOOR)
    t.face("east", zp1, zf, FLOOR, 5.92, x0, p["yside"])
    t.face("west", zp1, zf, FLOOR, 5.92, x1, p["yside"])
    t.flat_up(x0, x1, zp1, zf, FLOOR, p["yfloor"], whole=True)
    t.flat_up(x0, x1, zp1, zf, 5.92, p["yceil"], down=True, whole=True)
    for s in (-1, 1):
        x = s * 1.32
        for way, dx in (("east", 0.035), ("west", -0.035)):
            t.face(way, ZF - 1.29, ZF - 0.15, FLOOR, 2.48, x + dx, p["door"], whole=True)
    for s, front in ((-1, "counter"), (1, "snack")):
        t.box((s * 6.60, 0.54, 10.20), (5.40, 1.00, 0.66), p[front], sides="SNEW")
        t.box((s * 6.60, 1.07, 10.20), (5.52, 0.10, 0.76), p["terra"], sides="SNEWU")
        t.box((s * 9.00, 0.54, 9.20), (0.64, 1.00, 1.34), p[front], sides="NEWU", per={"U": p["terra"]})
    t.box((5.20, 1.41, 10.20), (0.68, 0.58, 0.48), p["pop"], sides="SNEWU", per={"E": p["chrome"], "W": p["chrome"], "U": p["coral"]})
    for x in (-7.0, -6.68):                                                     # a pair left on the counter
        t.box((x, 1.24, 10.20), (0.14, 0.24, 0.30), p["terra"], sides="SNEWU")


ot.build(__file__, "oxgate_roller_rink", {"": {"seed": 645}}, paint, model,
         "The Moderne roller rink, painted: tan brick headhouse with marquee, fin pylon and blank boards, the bowstring "
         "barrel roof, and walked in: foyer, skate rental, snack bar, maple floor, boards, organ booth, trusses and ball.")
