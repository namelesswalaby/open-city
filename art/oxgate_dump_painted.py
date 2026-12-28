"""The painted Oxgate Municipal Transfer & Brush Yard (`oxgate_dump_painted`): today's `oxgate_dump` (110 x 70 m yard,
+Z gate on Bottom Road) painted in the visual family of `oxgate_scrapyard_painted`.

One painted dirt-and-gravel yard sheet carries all drive lanes, loader ruts, aprons, stripes and oil stains; preserves
every drivable ramp, tipping deck, four hollow roll-off bins (scrap iron, shingles, cardboard, bulky waste), three
covered concrete transfer hoppers, U-shaped 2.55 m earth berm and brush heap, elevated yellow emergency sand hopper,
flush truck scale, walkable green corrugated-tin gate shack (`inside`), and the movable swung-open pipe gate (`gate` +
`gate-colonly` at pivot (43.60, 0.85, 32.50)), plus `oxgate_dump_painted_far` in one surface.

Run with:  python3 art/build.py oxgate_dump_painted
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_build as oc
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oc_game import bl

DIRT, GRAVEL, PAD, CONC, CONC_DK = "#6d604e", "#8d877b", "#87847c", "#b0ada5", "#8a877f"
EARTH, GRASS, MULCH = "#6d5d48", "#657046", "#47392b"
TIN_GRN, TIN_DK, GALV, STEEL = "#486852", "#344d3c", "#969ea4", "#33383e"
YEL, HYEL, RED, PANEL = "#dfb128", "#cfa024", "#b8332a", "#efeae0"
PIVOT = (43.60, 0.85, 32.50)

SX, SZ, SW, SD = 35.80, 24.00, 3.20, 4.20
SH_FL, SH_WT, SH_ET = 0.18, 3.06, 2.76
SH_DOOR = [(SX, 1.02, 0.0, SH_FL + 2.12)]
SH_WIN_E = [(SZ, 1.50, 1.06, 1.98)]

DECK_Y = 1.50
DX0, DX1, DZ0, DZ1 = -46.0, -12.0, 15.0, 27.0
BIN_W, BIN_D, BIN_H, BIN_Z = 6.50, 2.40, 1.80, 13.45
BINS = (
    (-41.25, "#3d596e", "scrap"),
    (-33.25, "#58614c", "shingles"),
    (-25.25, "#3d6250", "cardboard"),
    (-17.25, "#784c3a", "bulky"),
)


def scraps(r, base, bits, n=220):
    """Textured scrap/waste heap recipe from the `oxgate_scrapyard_painted` family."""
    r.fill(base)
    r.mottle(r.mw / 5, r.mh / 5, 0.24)
    for _ in range(n):
        x, y = float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(0, r.mh))
        c = bits[int(r.rng.integers(len(bits)))]
        kind = int(r.rng.integers(3))
        if kind == 0:
            r.fill(c, r.line(x, y, x + float(r.rng.uniform(-1.1, 1.1)),
                             y + float(r.rng.uniform(-0.5, 0.7)), 0.09))
        elif kind == 1:
            r.fill(c, r.box(x, y, x + float(r.rng.uniform(0.14, 0.55)),
                            y + float(r.rng.uniform(0.10, 0.34))))
            r.shade(r.box(x, y - 0.07, x + 0.34, y), "#120e0a", 0.48)
        else:
            r.fill("#23211e", r.oval(x, y, 0.14, 0.14))
            r.fill(c, r.oval(x, y, 0.06, 0.06))


def paint_yard(r):
    """108.0 x 68.0 m yard floor (x = -54..+54 -> u = x + 54; z = -34..+34 -> v = 34 - z)."""
    at = lambda x, z: (x + 54.0, 34.0 - z)
    r.fill(DIRT)
    r.mottle(7.0, 7.0, 0.16)
    r.mottle(0.8, 0.8, 0.13)

    def pad(cx, cz, w, d, col):
        ux, vy = at(cx, cz)
        r.fill(col, r.box(ux - w / 2, vy - d / 2, ux + w / 2, vy + d / 2))

    # Gravel drive lanes, central circulation apron, ramp approach, loader push-pad & concrete pads
    pad(40.0, 23.5, 11.0, 21.0, GRAVEL)
    pad(2.0, 2.0, 96.0, 22.0, GRAVEL)
    pad(16.0, 20.0, 26.0, 14.0, GRAVEL)
    pad(12.0, -17.0, 22.0, 16.0, PAD)
    pad(-29.0, -15.0, 36.0, 12.0, CONC)
    pad(-29.0, 13.5, 36.0, 3.4, CONC_DK)
    pad(35.0, -18.5, 19.0, 14.5, MULCH)

    # Muddy tire ruts from gate through scale into yard, up ramp approach & into transfer bays
    for off in (-1.05, 1.05):
        r.shade(r.line(*at(40.0 + off, 33.5), *at(40.0 + off, 4.0), 0.58), "#3a3024", 0.40)
        r.shade(r.line(*at(40.0, 4.0 + off), *at(-28.0, 3.0 + off), 0.62), "#3a3024", 0.30)
        r.shade(r.line(*at(18.0, 19.5 + off), *at(4.0, 21.1 + off), 0.55), "#3a3024", 0.34)
    # Tracked-loader ruts on push-pad
    for rz in (-20.0, -18.7, -14.2, -12.9):
        pad(13.0, rz, 14.0, 0.55, "#595348")

    # Yellow truck bay guide stripes in front of the 3 transfer hoppers
    div_xs = (-45.75, -34.58, -23.42, -12.25)
    for i in range(3):
        for sx in (div_xs[i] + 1.15, div_xs[i + 1] - 1.15):
            pad(sx, -15.6, 0.20, 9.2, YEL)

    # Oil/grease patches & scattered gravel/scrap flecks
    for _ in range(55):
        x, y = float(r.rng.uniform(3, 105)), float(r.rng.uniform(3, 65))
        r.shade(r.oval(x, y, float(r.rng.uniform(0.4, 2.0)), float(r.rng.uniform(0.4, 1.4)), 0.7), "#1e1711", 0.46)
    for _ in range(380):
        x, y = float(r.rng.uniform(0, 108)), float(r.rng.uniform(0, 68))
        r.fill(("#8e949a", "#864c34", "#b8b0a0", "#3a3632")[int(r.rng.integers(4))], r.oval(x, y, 0.16, 0.10))


def paint(s, st):
    p = {}
    p["ground"] = r = ot.block(s, "dump yard ground", 108.0, 68.0, wide=960)
    paint_yard(r)

    p["concrete"] = r = ot.strip(s, "retaining concrete", 12.0, 3.6, px=70)
    r.fill(CONC)
    r.mottle(1.8, 1.0, 0.15)
    for x in np.arange(3.0, 12.0, 3.0):
        r.shade(r.box(x, 0, x + 0.05, 3.6), "#3a362c", 0.58)
    r.shade(1 - op.ramp(r.Y, 0, 0.8), "#4a3c28", 0.50)
    for dx in (1.8, 5.4, 9.7):
        r.drip(dx, 3.6, float(r.rng.uniform(1.2, 2.6)), 0.32, "#7a4a26", 0.42)

    p["deck"] = r = ot.block(s, "tipping deck top", 34.0, 12.0, wide=512)
    r.fill("#a8a49b")
    r.mottle(2.5, 2.0, 0.15)
    for x in np.arange(3.4, 34.0, 3.4):
        r.shade(r.box(x, 0, x + 0.06, 12.0), "#3a362c", 0.55)
    for y in (3.8, 7.8):
        r.shade(r.box(0, y, 34.0, y + 0.7), "#3a3028", 0.30)
    r.fill(YEL, r.box(0, 11.65, 34.0, 12.0) + r.box(0, 0, 0.35, 12.0), 0.80)

    p["ramp"] = r = ot.block(s, "gravel ramp", 17.0, 7.4, wide=360)
    r.fill(PAD)
    r.mottle(1.8, 1.6, 0.16)
    for x in np.arange(0.8, 17.0, 1.0):
        r.shade(r.box(x, 0, x + 0.09, 7.4), "#2a261e", 0.28)
    for y in (1.8, 5.0):
        r.shade(r.box(0, y, 17.0, y + 0.65), "#1c1812", 0.42)

    p["earth"] = r = ot.block(s, "earth berm", 12.0, 3.2, px=24)
    r.fill(EARTH)
    r.mottle(1.4, 0.8, 0.24)
    r.fill(GRASS, op.ramp(r.Y, 1.0, 2.8) * (0.4 + 0.6 * r.noise(0.9, 0.6)), 0.68)

    p["galv_roof"] = r = ot.block(s, "corrugated galv roof", 12.0, 8.0, px=18)
    r.fill(GALV)
    r.mottle(1.8, 1.6, 0.12, warm=False)
    for x in np.arange(0, 12.0, 0.32):
        r.shade(r.box(x, 0, x + 0.10, 8.0), "#3a4046", 0.38)
        r.light(r.box(x + 0.10, 0, x + 0.18, 8.0), alpha=0.25)
    for rx in (1.8, 6.4, 9.5):
        r.drip(rx, 8.0, float(r.rng.uniform(1.8, 4.8)), 0.28, "#7a4a24", 0.48)

    # Green corrugated-tin gate shack walls
    for name, mw, has_win in (("shack_s", SW, "door"), ("shack_n", SW, "north"),
                              ("shack_e", SD, "receipt"), ("shack_w", SD, "plain")):
        p[name] = r = ot.block(s, name, mw, SH_WT, px=42)
        r.fill(TIN_GRN)
        for ux in np.arange(0, mw, 0.26):
            r.shade(r.box(ux, 0, ux + 0.08, SH_WT), TIN_DK, 0.45)
            r.light(r.box(ux + 0.08, 0, ux + 0.14, SH_WT), "#7a9e84", 0.20)
        r.fill(CONC_DK, r.box(0, 0, mw, SH_FL))
        if has_win == "door":
            # Door trim & blank municipal sign panel on south fascia
            r.fill("#d6d2c6", r.box(mw / 2 - 0.58, SH_FL, mw / 2 + 0.58, SH_FL + 2.20))
            r.fill("#26302a", r.box(mw / 2 - 0.51, SH_FL, mw / 2 + 0.51, SH_FL + 2.12))
            r.fill(STEEL, r.box(mw / 2 - 1.08, 2.35, mw / 2 + 1.08, 2.71))
            r.fill(PANEL, r.box(mw / 2 - 1.01, 2.39, mw / 2 + 1.01, 2.67))
        elif has_win == "north":
            ot.glazing(r, mw / 2 - 0.55, 1.15, mw / 2 + 0.55, 2.00, panes=2, frame="#d6d2c6", lit=True)
        elif has_win == "receipt":
            r.fill("#d6d2c6", r.box(mw / 2 - 0.80, 1.00, mw / 2 + 0.80, 2.04))
            op.pane(r, mw / 2 - 0.74, 1.06, mw / 2 + 0.74, 1.98, lights=True)
        for _ in range(5):
            r.drip(float(r.rng.uniform(0.1, mw - 0.1)), SH_WT - 0.1,
                   float(r.rng.uniform(0.4, 1.2)), 0.10, "#7a4a24", 0.40)
        r.shade(1 - op.ramp(r.Y, 0, 0.7), "#3a3022", 0.45)

    p["shack_in"] = r = ot.block(s, "shack inside", 3.9, 2.7, px=32)
    r.fill("#b4986d")
    for ux in np.arange(0, 3.9, 0.30):
        r.shade(r.box(ux, 0, ux + 0.02, 2.7), "#4a301c", 0.48)
    r.fill("#23282a", r.box(0.45, 1.25, 1.85, 2.05))
    for j in range(3):
        r.fill("#e6dec4", r.box(0.58, 1.40 + 0.18 * j, 1.65, 1.45 + 0.18 * j), 0.78)
    ot.foot(r, 0.26)

    # Four roll-off bin sides + four waste textures
    for idx, (_, col, kind) in enumerate(BINS):
        p["bin_%d" % idx] = r = ot.block(s, "rolloff bin %d" % idx, BIN_W, BIN_H, px=30)
        r.fill(col)
        r.mottle(1.2, 0.6, 0.12)
        for ux in np.arange(0.35, BIN_W - 0.2, 1.15):
            r.light(r.box(ux, 0.16, ux + 0.05, BIN_H - 0.10), alpha=0.30)
            r.shade(r.box(ux + 0.08, 0.16, ux + 0.20, BIN_H - 0.10), "#120e0a", 0.50)
        r.fill(STEEL, r.box(0, BIN_H - 0.12, BIN_W, BIN_H) + r.box(0, 0, BIN_W, 0.16))
        r.fill(op.RUST, op.ramp(r.noise(0.6, 0.4), 0.54, 0.80), 0.52)

    p["w_scrap"] = r = ot.block(s, "waste scrap iron", 5.8, 2.2, px=30)
    scraps(r, "#5b5552", ("#2e2b29", "#8a4a31", "#9aa1a6", "#784c3a"))
    p["w_shingles"] = r = ot.block(s, "waste shingles", 5.8, 2.2, px=30)
    scraps(r, "#3d3e42", ("#27282b", "#5a4d44", "#70655b", "#4b4642"))
    p["w_cardboard"] = r = ot.block(s, "waste cardboard", 5.8, 2.2, px=30)
    scraps(r, "#9e7e53", ("#b89668", "#7a5e3c", "#c8ab7e", "#634c30"))
    p["w_bulky"] = r = ot.block(s, "waste bulky", 5.8, 2.2, px=30)
    scraps(r, "#6e4e34", ("#cdc6b6", "#486852", "#8c6948", "#3b3530"))
    p["w_brush"] = r = ot.block(s, "brush limbs heap", 8.0, 4.0, px=24)
    scraps(r, "#554c36", ("#4a3a2a", "#6e6456", "#baa078", "#3d3224"), n=280)

    # Emergency yellow sand hopper side (3.04 x 1.25 m)
    p["sand_bin"] = r = ot.block(s, "sand hopper bin", 3.04, 1.28, px=36)
    r.fill(HYEL)
    r.mottle(0.7, 0.4, 0.10)
    r.fill(RED, r.box(0, 0.78, 3.04, 1.02))
    r.fill(STEEL, r.box(0, 1.18, 3.04, 1.28))
    r.fill(PANEL, r.box(0.64, 0.18, 2.40, 0.66))
    r.raised(0.68, 0.22, 2.36, 0.62, 0.04, sunk=True)
    r.fill(op.RUST, op.ramp(r.noise(0.5, 0.3), 0.58, 0.84), 0.38)

    p["yellow"] = r = ot.block(s, "hazard yellow", 4.0, 0.6, px=32)
    r.fill(YEL)
    r.fill("#22262a", r.box(0, 0, 4.0, 0.6) * (((r.X + r.Y) % 0.8) < 0.28))
    r.mottle(0.5, 0.3, 0.10)

    p["sign"] = r = ot.block(s, "blank transfer sign", 7.2, 0.62, px=28)
    r.fill(PANEL)
    r.raised(0.08, 0.06, 7.12, 0.56, 0.04, sunk=True)

    p["scale"] = r = ot.block(s, "truck scale deck", 3.6, 11.6, px=16)
    r.fill("#50565c")
    r.mottle(0.9, 1.8, 0.14, warm=False)
    for sy in (2.9, 5.8, 8.7):
        r.shade(r.box(0, sy, 3.6, sy + 0.08), "#222528", 0.65)
    for tx in (0.85, 2.75):
        r.shade(r.box(tx - 0.28, 0, tx + 0.28, 11.6), "#2c2822", 0.38)

    p["steel"] = ot.flat(s, "dark steel", STEEL, 0.12)
    p["pit"] = ot.flat(s, "hopper dark pit", "#26282a", 0.10)
    p["sand"] = ot.flat(s, "dry sand", "#d6c192", 0.14)
    p["wood"] = ot.flat(s, "counter wood", "#7d5e3e", 0.12)
    p["trim"] = ot.flat(s, "shack trim", "#d6d2c6", 0.08)
    p["red"] = ot.flat(s, "safety red", RED, 0.08)
    return p


def add_frustum(t, r, cx, cz, w0, d0, y0, w1, d1, y1):
    """5-face truncated pyramid mound (4 sloped sides + top)."""
    hw0, hd0, hw1, hd1 = w0 / 2, d0 / 2, w1 / 2, d1 / 2
    b0 = [(cx - hw0, y0, cz + hd0), (cx + hw0, y0, cz + hd0), (cx + hw0, y0, cz - hd0), (cx - hw0, y0, cz - hd0)]
    b1 = [(cx - hw1, y1, cz + hd1), (cx + hw1, y1, cz + hd1), (cx + hw1, y1, cz - hd1), (cx - hw1, y1, cz - hd1)]
    for i in range(4):
        j = (i + 1) % 4
        sh.shape(t, r, [b0[i], b0[j], b1[j], b1[i]], [(0, 0), (r.mw, 0), (r.mw * 0.8, r.mh), (r.mw * 0.2, r.mh)])
    sh.shape(t, r, [b1[0], b1[1], b1[2], b1[3]], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 1.0)


def add_sloped_quad(t, r, pts4, mw=None, mh=None, light=None):
    w, h = mw or r.mw, mh or r.mh
    sh.shape(t, r, pts4, [(0, 0), (w, 0), (w, h), (0, h)], light)


def g_pt(dist_along, y):
    ang = math.radians(88.0)
    return (43.60 - math.cos(ang) * dist_along, y, 32.50 - math.sin(ang) * dist_along)


def add_gate_geom(t, p, shift=(0.0, 0.0, 0.0)):
    """Swung-open iron pipe gate leaf (7.0 m long from hinge at (43.60, 0.85, 32.50))."""
    ox, oy, oz = shift
    for ry, piece in ((0.48, p["yellow"]), (0.86, p["red"]), (1.24, p["yellow"])):
        a = g_pt(0.0, ry)
        b = g_pt(7.00, ry)
        t.box(((a[0] + b[0]) / 2 - ox, ry - oy, (a[2] + b[2]) / 2 - oz), (0.32, 0.08, 7.00), piece, sides="SNEWU")
    for d in (0.10, 2.35, 4.70, 6.92):
        q = g_pt(d, 0.87)
        t.box((q[0] - ox, 0.87 - oy, q[2] - oz), (0.08, 0.84, 0.08), p["steel"], sides="SNEW")


def outside(t, p, far):
    # 1. 108 x 68 m Yard Ground Sheet
    t.flat_up(-54.0, 54.0, -34.0, 34.0, 0.03, p["ground"], whole=True)

    if far:
        # Far LOD (~98 tris, 1 surface): yard, shack, open gate, tipping deck+ramp+4 bins, transfer shed, U-berm+brush+sand hopper
        t.box((SX, 1.52, SZ), (SW + 0.4, 3.0, SD + 0.4), p["shack_e"], sides="SNEWU",
              per={"S": p["shack_s"], "N": p["shack_n"], "U": p["galv_roof"]})
        a, b = g_pt(0.0, 0.86), g_pt(7.0, 0.86)
        t.box(((a[0] + b[0]) / 2, 0.86, (a[2] + b[2]) / 2), (0.20, 0.84, 7.0), p["yellow"], sides="EW")
        t.box((-29.0, 0.78, 21.0), (34.0, 1.56, 12.0), p["concrete"], sides="SNEWU", per={"U": p["deck"]})
        add_sloped_quad(t, p["ramp"], [(-12.0, 1.50, 24.8), (5.0, 0.03, 24.8), (5.0, 0.03, 17.4), (-12.0, 1.50, 17.4)])
        for idx, (bx, _, _) in enumerate(BINS):
            t.box((bx, 0.90, BIN_Z), (BIN_W, BIN_H, BIN_D), p["bin_%d" % idx], sides="NEWU",
                  per={"U": p["w_" + BINS[idx][2]]})
        t.box((-29.0, 1.80, -24.5), (34.0, 3.60, 7.0), p["concrete"], sides="SNEW")
        for px in (-45.75, -12.25):
            t.box((px, 3.40, -15.80), (0.45, 6.80, 0.45), p["steel"], sides="SE")
        add_sloped_quad(t, p["galv_roof"], [(-46.4, 6.88, -15.4), (-11.6, 6.88, -15.4),
                                            (-11.6, 5.48, -29.2), (-46.4, 5.48, -29.2)])
        # U-shaped earth berm + brush mound + sand hopper
        t.box((22.5, 1.28, -18.0), (5.2, 2.55, 17.0), p["earth"], sides="EWU")
        t.box((35.0, 1.28, -28.5), (25.0, 2.55, 5.2), p["earth"], sides="SNU")
        t.box((47.5, 1.28, -18.0), (5.2, 2.55, 17.0), p["earth"], sides="EWU")
        add_frustum(t, p["w_brush"], 35.5, -19.2, 11.5, 7.5, 0.05, 4.5, 3.0, 2.25)
        t.box((14.5, 3.65, -18.5), (3.10, 1.30, 3.10), p["sand_bin"], sides="SNEWU", per={"U": p["sand"]})
        return

    # Roadside pipe fence wings along Bottom Road (+Z = 33.0)
    for fx0, fx1 in ((-52.0, 35.8), (44.2, 52.0)):
        span, mid = fx1 - fx0, (fx0 + fx1) / 2.0
        t.box((mid, 1.08, 33.0), (span, 0.08, 0.08), p["steel"], sides="SNU")
        t.box((mid, 0.56, 33.0), (span, 0.07, 0.07), p["steel"], sides="SN")

    # 2. Gateposts, Flush Platform Truck Scale, Walkable Green Tin Shack & Angled Jersey Barriers
    for px in (36.25, 43.75):
        t.box((px, 0.14, 32.50), (0.44, 0.28, 0.44), p["concrete"], sides="SNEWU")
        t.box((px, 0.88, 32.50), (0.20, 1.48, 0.20), p["yellow"], sides="SNEWU")

    t.flat_up(37.95, 42.05, 15.9, 32.1, 0.065, p["scale"], whole=True)
    for side in (-1, 1):
        t.box((40.0 + side * 1.92, 0.12, 24.0), (0.14, 0.14, 11.60), p["yellow"], sides="SNEWU")

    # Gate shack exterior (x = 34.20..37.40, z = 21.90..26.10)
    x0, x1, z0, z1 = SX - SW / 2, SX + SW / 2, SZ - SD / 2, SZ + SD / 2
    t.box((SX, SH_FL / 2, SZ), (SW + 0.12, SH_FL, SD + 0.12), p["concrete"], sides="SNEWU")
    t.box((SX, 0.07, z1 + 0.36), (1.42, 0.14, 0.72), p["concrete"], sides="SEWU")
    t.wall("south", z1, x0, x1, 0.0, SH_WT, p["shack_s"], SH_DOOR)
    t.face("north", x0, x1, 0.0, SH_WT, z0, p["shack_n"], whole=True)
    t.face("west", z0, z1, 0.0, SH_WT, x0, p["shack_w"], whole=True)
    t.wall("east", x1, z0, z1, 0.0, SH_ET, p["shack_e"], SH_WIN_E)
    # Swung-open door leaf + receipt ledge + corner bollards + sloped galvanized roof (top & soffit)
    t.box((SX - 0.56, SH_FL + 1.05, z1 + 0.48), (0.06, 2.08, 0.94), p["trim"], sides="SEWU")
    t.box((x1 + 0.08, 1.04, SZ), (0.28, 0.06, 1.62), p["steel"], sides="SEWU")
    for bz in (z0 - 0.22, z1 + 0.22):
        t.box((x1 + 0.28, 0.52, bz), (0.16, 1.04, 0.16), p["yellow"], sides="SNEWU")
    rx0, rx1, rz0, rz1 = x0 - 0.25, x1 + 0.55, z0 - 0.25, z1 + 0.45
    add_sloped_quad(t, p["galv_roof"], [(rx0, SH_WT + 0.10, rz1), (rx1, SH_ET + 0.06, rz1),
                                        (rx1, SH_ET + 0.06, rz0), (rx0, SH_WT + 0.10, rz0)], 3.8, 4.9)
    add_sloped_quad(t, p["galv_roof"], [(rx1, SH_ET - 0.04, rz1), (rx0, SH_WT - 0.02, rz1),
                                        (rx0, SH_WT - 0.02, rz0), (rx1, SH_ET - 0.04, rz0)], 3.8, 4.9, 0.72)

    # Two angled concrete Jersey barriers narrowing lane throat (z = 16.6 -> 13.4)
    for ax, az, bx, bz in ((36.90, 16.60, 37.55, 13.40), (43.10, 16.60, 42.45, 13.40)):
        add_sloped_quad(t, p["concrete"], [(ax - 0.26, 0.0, az), (bx - 0.26, 0.0, bz),
                                           (bx - 0.10, 0.88, bz), (ax - 0.10, 0.88, az)], 3.3, 0.9)
        add_sloped_quad(t, p["concrete"], [(bx + 0.26, 0.0, bz), (ax + 0.26, 0.0, az),
                                           (ax + 0.10, 0.88, az), (bx + 0.10, 0.88, bz)], 3.3, 0.9)
        add_sloped_quad(t, p["yellow"], [(ax - 0.10, 0.88, az), (ax + 0.10, 0.88, az),
                                         (bx + 0.10, 0.88, bz), (bx - 0.10, 0.88, bz)], 0.2, 3.3)

    # 3. Tipping Platform (1.50 m up), 1:11.33 Earth Ramp & 4 Hollow Open Roll-Off Bins
    t.box(((DX0 + DX1) / 2, DECK_Y / 2, (DZ0 + DZ1) / 2), (DX1 - DX0, DECK_Y, DZ1 - DZ0),
          p["concrete"], sides="SNEWU", per={"U": p["deck"]})
    t.box(((DX0 + DX1) / 2, DECK_Y + 0.11, DZ0 + 0.16), (DX1 - DX0, 0.22, 0.32), p["yellow"], sides="SNEWU")
    t.box(((DX0 + DX1) / 2, DECK_Y + 0.12, DZ1 - 0.16), (DX1 - DX0, 0.24, 0.32), p["concrete"], sides="SNEWU")
    # Drivable ramp roadbed + north/south earth flanks + south deck grassy slope
    add_sloped_quad(t, p["ramp"], [(-12.0, DECK_Y, 24.8), (5.0, 0.03, 24.8), (5.0, 0.03, 17.4), (-12.0, DECK_Y, 17.4)], 17.0, 7.4)
    sh.shape(t, p["earth"], [(-12.0, DECK_Y - 0.04, 17.4), (5.0, 0.03, 17.4), (-12.0, 0.03, 15.0)], [(0, 2.4), (12, 0), (0, 0)])
    sh.shape(t, p["earth"], [(5.0, 0.03, 17.4), (5.0, 0.03, 15.0), (-12.0, 0.03, 15.0)], [(12, 0), (12, 2.4), (0, 2.4)])
    sh.shape(t, p["earth"], [(-12.0, 0.03, 27.0), (5.0, 0.03, 24.8), (-12.0, DECK_Y - 0.04, 24.8)], [(0, 0), (12, 0), (0, 2.2)])
    sh.shape(t, p["earth"], [(-12.0, 0.03, 27.0), (5.0, 0.03, 27.0), (5.0, 0.03, 24.8)], [(0, 0), (12, 0), (12, 2.2)])
    add_sloped_quad(t, p["earth"], [(DX0, 0.03, 29.6), (DX1, 0.03, 29.6), (DX1, DECK_Y - 0.05, DZ1), (DX0, DECK_Y - 0.05, DZ1)], 12.0, 2.6)

    for idx, (bx, _, kind) in enumerate(BINS):
        bp = p["bin_%d" % idx]
        # Outer walls, inner hollow walls, bin floor & distinct waste load mound + sorting plaque
        t.box((bx, BIN_H / 2, BIN_Z), (BIN_W, BIN_H, BIN_D), bp, sides="SNEW")
        t.face("south", bx - BIN_W / 2 + 0.1, bx + BIN_W / 2 - 0.1, 0.26, BIN_H, BIN_Z - BIN_D / 2 + 0.1, bp, whole=True)
        t.face("north", bx - BIN_W / 2 + 0.1, bx + BIN_W / 2 - 0.1, 0.26, BIN_H, BIN_Z + BIN_D / 2 - 0.1, bp, whole=True)
        t.flat_up(bx - BIN_W / 2, bx + BIN_W / 2, BIN_Z - BIN_D / 2, BIN_Z + BIN_D / 2, 0.26, p["steel"], whole=True)
        add_frustum(t, p["w_" + kind], bx, BIN_Z, 5.8, 2.0, 0.28, 3.8, 1.3, 1.58)
        t.box((bx - 2.65, DECK_Y + 0.62, DZ0 + 0.16), (0.06, 1.24, 0.06), p["steel"], sides="SNEW")
        t.box((bx - 2.65, DECK_Y + 1.15, DZ0 + 0.22), (0.68, 0.38, 0.06), p["sign"], sides="SNU")

    # 4. Three Covered Concrete Transfer Hoppers (NW Quadrant: x = -46..-12, z = -28..-21)
    t.box((-29.0, 1.80, -28.0), (34.0, 3.60, 0.46), p["concrete"], sides="SNEWU")
    div_xs = (-45.75, -34.58, -23.42, -12.25)
    for dx in div_xs:
        t.box((dx, 1.025, -24.5), (0.50, 2.05, 7.0), p["concrete"], sides="SNEWU")
        t.box((dx, 0.50, -15.80), (0.56, 1.00, 0.56), p["concrete"], sides="SNEWU")
        t.box((dx, 3.85, -15.80), (0.28, 5.75, 0.28), p["steel"], sides="SNEW")
        t.box((dx, 4.48, -28.0), (0.28, 1.84, 0.28), p["steel"], sides="SNEW")
    for i in range(3):
        bx0, bx1 = div_xs[i] + 0.25, div_xs[i + 1] - 0.25
        bcx, bw = (bx0 + bx1) / 2, bx1 - bx0
        t.box((bcx, 0.85, -21.0), (bw, 1.70, 0.44), p["concrete"], sides="SNU")
        t.box((bcx, 1.82, -20.94), (bw, 0.24, 0.34), p["yellow"], sides="SNU")
        t.box((bcx, 0.16, -20.54), (bw - 0.80, 0.32, 0.36), p["yellow"], sides="SNEWU")
        t.flat_up(bx0, bx1, -27.76, -21.22, 0.36, p["pit"], whole=True)
        add_sloped_quad(t, p["steel"], [(bx1, 1.72, -21.22), (bx0, 1.72, -21.22), (bx0, 0.42, -23.40), (bx1, 0.42, -23.40)], 1.0, 0.7)
        add_sloped_quad(t, p["steel"], [(bx0, 1.95, -27.76), (bx1, 1.95, -27.76), (bx1, 0.42, -25.80), (bx0, 0.42, -25.80)], 1.0, 0.7)
    # Continuous sloped steel roof + soffit + fascia + blank sign panel
    add_sloped_quad(t, p["galv_roof"], [(-46.4, 6.96, -15.4), (-11.6, 6.96, -15.4),
                                        (-11.6, 5.56, -29.2), (-46.4, 5.56, -29.2)], 12.0, 8.0)
    add_sloped_quad(t, p["galv_roof"], [(-11.6, 6.80, -15.4), (-46.4, 6.80, -15.4),
                                        (-46.4, 5.40, -29.2), (-11.6, 5.40, -29.2)], 12.0, 8.0, 0.70)
    t.box((-29.0, 6.76, -15.36), (34.9, 0.38, 0.08), p["steel"], sides="SEWU")
    t.box((-29.0, 6.76, -15.30), (7.20, 0.62, 0.06), p["sign"], sides="SNU")

    # 5. U-Shaped 2.55 m Earth Berm, Brush Heap, Push-Blocks & Elevated Emergency Sand Hopper
    berm_path = [(22.5, -11.5), (22.5, -24.5), (26.5, -28.5), (43.5, -28.5), (47.5, -24.5), (47.5, -11.5)]
    # Compute smooth mitered left/right offsets along the polyline for outer/inner toes (+/-3.20) & crests (+/-1.05)
    pts_b = [np.array(q, float) for q in berm_path]
    dirs = []
    for i in range(len(pts_b) - 1):
        v = pts_b[i + 1] - pts_b[i]
        dirs.append(v / np.linalg.norm(v))
    norms = []
    for i in range(len(pts_b)):
        if i == 0:
            d = dirs[0]
        elif i == len(pts_b) - 1:
            d = dirs[-1]
        else:
            d = dirs[i - 1] + dirs[i]
            d /= np.linalg.norm(d)
        # Right-hand perpendicular in (x, z)
        norms.append(np.array([-d[1], d[0]]))
    for i in range(len(pts_b) - 1):
        p0, p1, n0, n1 = pts_b[i], pts_b[i + 1], norms[i], norms[i + 1]
        # Outer slope (+n), crest, inner slope (-n)
        a_to, b_to = p0 + n0 * 3.20, p1 + n1 * 3.20
        a_co, b_co = p0 + n0 * 1.05, p1 + n1 * 1.05
        a_ci, b_ci = p0 - n0 * 1.05, p1 - n1 * 1.05
        a_ti, b_ti = p0 - n0 * 3.20, p1 - n1 * 3.20
        for q0, y0, q1, y1, q2, y2, q3, y3 in (
            (a_to, 0.03, b_to, 0.03, b_co, 2.55, a_co, 2.55),
            (a_co, 2.55, b_co, 2.55, b_ci, 2.55, a_ci, 2.55),
            (b_ti, 0.03, a_ti, 0.03, a_ci, 2.55, b_ci, 2.55),
        ):
            quad = [(q0[0], y0, q0[1]), (q1[0], y1, q1[1]), (q2[0], y2, q2[1]), (q3[0], y3, q3[1])]
            if np.cross(np.array(quad[1]) - np.array(quad[0]), np.array(quad[3]) - np.array(quad[0]))[1] < 0:
                quad = [quad[1], quad[0], quad[3], quad[2]]
            add_sloped_quad(t, p["earth"], quad, 10.0, 3.0)
    # Tapered south berm noses at x = 22.5 and 47.5 (z = -11.5 -> -7.8)
    for bx_end in (22.5, 47.5):
        add_sloped_quad(t, p["earth"], [(bx_end - 1.05, 0.04, -7.8), (bx_end + 1.05, 0.04, -7.8),
                                        (bx_end + 1.05, 2.55, -11.5), (bx_end - 1.05, 2.55, -11.5)], 2.1, 3.9)
        add_sloped_quad(t, p["earth"], [(bx_end - 3.20, 0.04, -11.5), (bx_end - 3.20, 0.04, -7.8),
                                        (bx_end - 1.05, 0.04, -7.8), (bx_end - 1.05, 2.55, -11.5)], 3.7, 2.8)
        add_sloped_quad(t, p["earth"], [(bx_end + 3.20, 0.04, -7.8), (bx_end + 3.20, 0.04, -11.5),
                                        (bx_end + 1.05, 2.55, -11.5), (bx_end + 1.05, 0.04, -7.8)], 3.7, 2.8)

    # Brush heap mounds in hollow & 2 concrete push-blocks
    add_frustum(t, p["w_brush"], 35.5, -20.2, 11.4, 7.4, 0.04, 4.6, 3.0, 2.15)
    add_frustum(t, p["w_brush"], 31.2, -17.6, 7.6, 5.8, 0.04, 3.0, 2.2, 1.65)
    for ex in (5.0, 7.6):
        t.box((ex, 0.42, -24.8), (2.40, 0.84, 0.84), p["concrete"], sides="SNEWU")

    # Emergency yellow sand hopper at (14.50, -18.50)
    shx, shz, lo = 14.50, -18.50, 1.42
    for lx in (-lo, lo):
        for lz in (-lo, lo):
            t.box((shx + lx, 0.12, shz + lz), (0.48, 0.24, 0.48), p["concrete"], sides="SNEWU")
            t.box((shx + lx, 2.18, shz + lz), (0.16, 3.92, 0.16), p["steel"], sides="SNEW")
    t.box((shx, 3.65, shz), (3.04, 1.20, 3.04), p["sand_bin"], sides="SNEWU", per={"U": p["sand"]})
    # Inverted pyramidal funnel (y = 3.05 down to 2.00) + spilled dry sand cone on pad below
    b_top = [(shx - 1.48, 3.05, shz + 1.48), (shx + 1.48, 3.05, shz + 1.48),
             (shx + 1.48, 3.05, shz - 1.48), (shx - 1.48, 3.05, shz - 1.48)]
    b_bot = [(shx - 0.32, 1.98, shz + 0.32), (shx + 0.32, 1.98, shz + 0.32),
             (shx + 0.32, 1.98, shz - 0.32), (shx - 0.32, 1.98, shz - 0.32)]
    for i in range(4):
        j = (i + 1) % 4
        add_sloped_quad(t, p["yellow"], [b_bot[i], b_bot[j], b_top[j], b_top[i]], 3.0, 1.2, 0.78)
    sh.cap(t, p["sand"], shx, shz, 0.92, 0.05, 6, peak=0.38)


def inside(t, p):
    ot_w = 0.16
    a, b, c, d = SX - SW / 2 + ot_w, SX + SW / 2 - ot_w, SZ - SD / 2 + ot_w, SZ + SD / 2 - ot_w
    fl, cl = SH_FL + 0.02, SH_ET - 0.04
    t.flat_up(a, b, c, d, fl, p["concrete"], whole=True)
    t.flat_up(a, b, c, d, cl, p["trim"], down=True, whole=True)
    t.wall("north", d, a, b, fl, cl, p["shack_in"], [(SX, 1.02, fl, SH_FL + 2.12)])
    t.face("south", a, b, fl, cl, c, p["shack_in"], whole=True)
    t.face("east", c, d, fl, cl, a, p["shack_in"], whole=True)
    t.wall("west", b, c, d, fl, cl, p["shack_in"], [(SZ, 1.50, 1.06, 1.98)])
    # Receipt counter, scale readout box & red coffee thermos
    t.box((b - 0.30, 0.62, SZ), (0.56, 0.84, 2.25), p["wood"], sides="SNWU")
    t.box((b - 0.26, 1.18, SZ - 0.55), (0.28, 0.28, 0.34), p["steel"], sides="SNEWU")
    t.box((b - 0.24, 1.16, SZ + 0.52), (0.11, 0.24, 0.11), p["red"], sides="SNEWU")


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    name = "oxgate_dump_painted"
    png = os.path.join(here, "data", name + "_sheet.png")

    oc.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(root, "mods", "base", "models", "oxgate_dump.glb"))
    for o in list(bpy.data.objects):
        if o.name != "solid-colonly":
            bpy.data.objects.remove(o)
    solid = bpy.data.objects["solid-colonly"]
    solid.parent = None
    solid.location = (0.0, 0.0, 0.0)
    solid.data.materials.clear()
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)

    s = op.Sheet(ot.WIDE, 4096, ss=2, seed=7607)
    p = paint(s, {})
    ot.pack(s)
    s.save(png)

    t = ot.T(s, False)
    t.stretch = True
    outside(t, p, False)
    t.inside()
    inside(t, p)
    out_obj = t.k.make(name, png, part="outside")
    t.k.make("inside", png, part="inside")

    # Movable swung-open pipe gate (`gate` + child `gate-colonly`) at exact pivot (43.60, 0.85, 32.50)
    tg = ot.T(s, False)
    add_gate_geom(tg, p, shift=PIVOT)
    gate_obj = tg.k.make("gate", png)
    gate_obj.parent = out_obj
    gate_obj.location = bl(PIVOT)

    col = oc.Part("gate-colonly", origin=bl(PIVOT))
    col.beam(bl(g_pt(0.0, 0.86)), bl(g_pt(7.00, 0.86)), 0.16, 0.90, oc.mat("own_solid", "#808080"))
    col.finish()
    col.obj.data.materials.clear()
    col.obj.parent = gate_obj
    col.obj.location = (0.0, 0.0, 0.0)

    bad = ot.uncovered(solid, t.k)
    print("OC_BUILD   solid with nothing drawn within 0.4 m: %d %s" % (len(bad), bad[:12]))
    op.export_painted(
        name, root,
        "Painted Oxgate Municipal Transfer & Brush Yard (`oxgate_dump_painted`), in the family of "
        "`oxgate_scrapyard_painted`: 108 x 68 m yard sheet, swung-open movable iron pipe gate (`gate` + "
        "`gate-colonly`), flush platform truck scale, walkable green corrugated-tin gate shack (`inside`), "
        "drivable earth ramp and 1.50 m tipping deck over four hollow roll-off bins, three covered concrete "
        "transfer hoppers, U-shaped earth berm around the brush pit, and elevated emergency sand hopper. "
        "Same solid shape as oxgate_dump.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    tf = ot.T(s, True)
    tf.stretch = True
    outside(tf, p, True)
    tf.k.make(name + "_far", small)
    op.export_painted(
        name + "_far", root,
        "From far off: the same picture a quarter the size, one surface. No solid shape.",
    )
    oc.reset()


if __name__ == "__main__":
    build()
