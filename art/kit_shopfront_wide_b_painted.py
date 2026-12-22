"""The look test's painted twin of `kit_shopfront_wide_b` (12.00 x 30.00 m, attic crest 14.05 m).

Same outside size, same open doors, same walkable shop and exactly the same solid shape as today's
model, which is not changed. What differs is how it is drawn: simple shapes carry what sticks out
(piers, sills, belt course, cornice, crest, door recess) and everything flat is painted into one
512 x 512 image made below from numbers and a seed. One material, so one draw.

Run with:  python3 art/build.py kit_shopfront_wide_b_painted
Writes mods/base/models/kit_shopfront_wide_b_painted.glb, art/data/kit_shopfront_wide_b_painted.json and
art/data/kit_shopfront_wide_b_painted_sheet.png (the image). Used by art/look_test.py; not in the game.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
from look_paint import Sheet, Skin, borrow_solid, export_painted, mix, ramp

NAME = "kit_shopfront_wide_b_painted"
PNG = os.path.join(HERE, "data", NAME + "_sheet.png")

STONE, STONE_LIT, STONE_JOINT = "#f0e4c8", "#fdf4da", "#b7a27c"
STAIN, SOOT = "#7a5a3c", "#5b4a40"
GREEN, GREEN_LIT, GREEN_DARK = "#35564a", "#6f9180", "#1c2f2a"
GLASS, GLASS_SKY = "#24343a", "#8fb0b8"
CREAM = "#efe2bd"
RED = "#9c3a28"
MUSTARD = "#c9973f"


# ------------------------------------------------------------------ painting
def stone(r, seam=0.46, block=0.92, x0=0.0):
    """Glazed terracotta gone matt in the sun: big blocks, thin joints, each block its own cream."""
    r.blocks(STONE, block, seam, 0.028, STONE_JOINT, vary=0.028, tints=("#e6d6b2", "#f6ecd2", "#e4d6bb"), chance=0.4, lip=0.05, x0=x0)
    r.mottle(1.1, 0.8, 0.055)
    r.mottle(0.12, 0.5, 0.03)


def pane(r, x0, y0, x1, y1, blind, seed_x=0.0, warm=0.0):
    """One sheet of old glass: dark room below, sky in the top, a building across the road, a roller blind."""
    m = r.box(x0, y0, x1, y1)
    h, w = y1 - y0, x1 - x0
    t = np.clip((r.Y - y0) / h, 0, 1)
    r.fill("#1d2a30", m)
    r.fill("#5f8088", m * ramp(t, 0.15, 1.05), 0.85)
    # the roofs over the road, thrown back dark
    sky = y0 + h * (0.40 + 0.10 * np.sign(np.sin((r.X + seed_x) * 3.1)) + 0.05 * np.sign(np.sin((r.X + seed_x) * 7.7)))
    r.fill("#2a3334", m * (r.Y < sky), 0.75)
    if warm:
        r.fill("#c98d45", m * r.oval((x0 + x1) / 2, y0 + h * 0.35, w * 0.6, h * 0.35, 0.8), warm)
    # two slanting gleams
    s = (r.X - x0) + (r.Y - y0) * 0.55
    r.light(m * np.clip(1 - np.abs(s - w * 0.75) / (0.16 * w + 0.05), 0, 1) * ramp(t, 0.1, 0.8), "#cfe6e6", 0.42)
    r.light(m * np.clip(1 - np.abs(s - w * 1.05) / (0.05 * w + 0.02), 0, 1) * ramp(t, 0.1, 0.8), "#cfe6e6", 0.35)
    if blind > 0:
        yb = y1 - h * blind
        b = r.box(x0, yb, x1, y1)
        r.fill("#d8c08a", b)
        r.shade(b * (0.5 + 0.5 * np.sin(r.X * 34)) * 0.12, SOOT)
        r.shade(b * ramp(t, 0.75, 1.0), SOOT, 0.55)
        r.fill("#a88b56", r.box(x0, yb, x1, yb + 0.045))
        r.shade(r.box(x0, yb - 0.09, x1, yb), "#101418", 0.6)
    # grime in the corners of the glass
    edge = np.minimum(np.minimum(r.X - x0, x1 - r.X), np.minimum(r.Y - y0, y1 - r.Y))
    r.shade(m * (1 - ramp(edge, 0.0, 0.16)), "#3a3024", 0.55)


def bay(sheet, x, y, w, h, mw, mh, top_floor):
    """One upper bay, pier middle to pier middle and floor to floor. Laid three times across, the middle one
    turned over, so the blinds never line up."""
    r = sheet.region(x, y, w, h, mw, mh)
    c = mw / 2
    stone(r, x0=c - 0.46)
    x0, x1, y0, y1 = c - 1.325, c + 1.325, 0.70, 2.85
    # the wall beside the window falls away from the light toward the piers
    r.shade(1 - ramp(np.minimum(r.X, mw - r.X), 0.28, 0.55), "#8a745c", 0.38)
    # moulded surround
    r.fill("#f1e4c4", r.box(x0 - 0.13, y0 - 0.02, x1 + 0.13, y1 + 0.20))
    r.raised(x0 - 0.13, y0 - 0.02, x1 + 0.13, y1 + 0.20, 0.04)
    r.shade(r.box(x0 - 0.05, y0, x1 + 0.05, y1 + 0.05), STAIN, 0.55)
    r.fill("#efe0bb", r.box(c - 0.17, y1 + 0.0, c + 0.17, y1 + 0.25))             # keystone
    r.raised(c - 0.17, y1 + 0.0, c + 0.17, y1 + 0.25, 0.035)
    # the window: a wide light and two narrow ones
    r.fill(GREEN_DARK, r.box(x0, y0, x1, y1))
    r.fill(GREEN, r.box(x0 + 0.03, y0, x1 - 0.03, y1 - 0.03))
    blinds = (0.30, 0.0, 0.46) if top_floor else (0.52, 0.34, 0.16)
    for k, (a, b) in enumerate(((x0 + 0.08, c - 0.77), (c - 0.67, c + 0.67), (c + 0.77, x1 - 0.08))):
        meet = y0 + (y1 - y0) * 0.52
        pane(r, a, y0 + 0.09, b, y1 - 0.08, blinds[k], seed_x=k * 1.7 + (4 if top_floor else 0), warm=0.35 if (k == 1 and top_floor) else 0.0)
        if k != 1:
            r.fill(GREEN, r.box(a, meet - 0.035, b, meet + 0.035))               # sash bar
            r.fill(GREEN_LIT, r.box(a, meet + 0.012, b, meet + 0.035), 0.7)
        r.fill(GREEN_LIT, r.box(a - 0.02, y0 + 0.07, b + 0.02, y0 + 0.095), 0.55)
    for mx in (c - 0.72, c + 0.72):
        r.fill(GREEN_LIT, r.box(mx - 0.045, y0, mx - 0.015, y1 - 0.03), 0.55)
    if top_floor:                                                               # a plant and a fan on the ledge
        for k in range(7):
            r.fill(("#5b7a3c", "#3f5f31", "#7a9448")[k % 3], r.line(c + 0.33, y0 + 0.20, c + 0.14 + 0.065 * k, y0 + 0.46 + 0.06 * (k % 3), 0.055))
        r.fill("#a9552f", r.box(c + 0.23, y0 + 0.09, c + 0.43, y0 + 0.25))
    else:
        r.fill("#c7bfae", r.box(c - 0.55, y0 + 0.09, c - 0.10, y0 + 0.36))          # an air conditioner that never left
        for k in range(5):
            r.fill("#6d675c", r.box(c - 0.52, y0 + 0.13 + 0.045 * k, c - 0.13, y0 + 0.15 + 0.045 * k))
    # the reveal's own shadow: deep at the head, soft at the sides
    m = r.box(x0, y0, x1, y1)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.05, 0.42)), "#1a1a22", 0.72)
    r.shade(m * (1 - ramp(np.minimum(r.X - x0, x1 - r.X), 0.0, 0.14)), "#1a1a22", 0.5)
    # sill, its shadow and what the rain has brought down off it
    r.fill("#f3e7c9", r.box(x0 - 0.12, y0 - 0.16, x1 + 0.12, y0))
    r.shade(r.box(x0 - 0.12, y0 - 0.16, x1 + 0.12, y0 - 0.12), STAIN, 0.6)
    r.shade(r.box(x0 - 0.10, y0 - 0.38, x1 + 0.10, y0 - 0.16) * ramp(r.Y, y0 - 0.38, y0 - 0.16), SOOT, 0.62)
    # spandrel panels: the lower half of this storey's, and the upper half of the next one's at the top
    for base in (0.0, mh):
        lo, hi = base - 0.51, base + 0.41
        r.fill("#e8d8b4", r.box(c - 1.25, lo, c + 1.25, hi))
        r.raised(c - 1.25, lo, c + 1.25, hi, 0.05)
        r.raised(c - 1.12, lo + 0.13, c + 1.12, hi - 0.13, 0.035, sunk=True)
        for s in (-1, 1):                                                       # a swag either side of a disc
            for k in range(15):
                u = k / 14
                px, py = c + s * (0.30 + 0.68 * u), base - 0.05 + 0.13 - 0.52 * (u - u * u) * 1.1
                r.shade(r.oval(px + 0.02, py - 0.035, 0.06, 0.055), STAIN, 0.6)
                r.fill("#f2e4bf", r.oval(px, py, 0.052, 0.048))
        r.shade(r.oval(c + 0.02, base - 0.08, 0.23, 0.23), STAIN, 0.6)
        r.fill("#f0e2bc", r.oval(c, base - 0.05, 0.215, 0.215))
        r.fill("#c5ac7c", r.oval(c, base - 0.05, 0.14, 0.14))
        r.fill("#f6ebcb", r.oval(c - 0.02, base - 0.03, 0.085, 0.085))
    if top_floor:                                                               # under the cornice: soot
        r.shade(ramp(r.Y, mh - 1.0, mh - 0.1), SOOT, 0.42)
    for px, ln, wd, al in ((x0 - 0.06, 0.9, 0.09, 0.55), (x1 + 0.05, 1.1, 0.10, 0.6), (x0 + 0.5, 0.55, 0.06, 0.4), (c + 0.2, 0.7, 0.07, 0.35),
                           (x1 - 0.4, 0.5, 0.05, 0.4)):
        r.drip(px, y0 - 0.15, ln, wd, STAIN, al)
    r.drip(c - 0.32, y0 - 0.15, 0.6, 0.12, "#8a4a26", 0.0 if top_floor else 0.6)      # rust from the air conditioner
    r.shade(r.noise(0.9, 1.6, 3) ** 2, STAIN, 0.14)
    return r


def paint_can(r, x, y, w, h, colour):
    r.fill("#8d8b84", r.box(x, y, x + w, y + h))
    r.fill(colour, r.box(x, y + h * 0.18, x + w, y + h * 0.80))
    r.fill("#f3ead0", r.box(x + w * 0.22, y + h * 0.34, x + w * 0.78, y + h * 0.62))
    r.light(r.box(x + w * 0.12, y, x + w * 0.26, y + h), "#ffffff", 0.4)
    r.shade(r.box(x + w * 0.76, y, x + w, y + h), "#30241c", 0.5)
    r.fill("#c9c6bb", r.oval(x + w / 2, y + h, w / 2, h * 0.09))


def display(sheet):
    """The shop window, stall riser to transom: the best-loved picture on the front, so it gets the most paint."""
    r = sheet.region(0, 176, 176, 168, 3.64, 3.54)          # metres above the shop floor (0.08)
    c = r.mw / 2
    r.fill(GREEN)
    r.mottle(0.6, 0.5, 0.08)
    # the painted timber riser: three panels, kicked and splashed at the foot
    for k in range(3):
        a = 0.10 + k * 1.16
        r.fill("#3e6455", r.box(a, 0.13, a + 1.10, 0.60))
        r.raised(a, 0.13, a + 1.10, 0.60, 0.04, sunk=True, a=0.5, lit="#9fc0a8", dark="#13201c")
        r.raised(a + 0.10, 0.22, a + 1.00, 0.51, 0.03, a=0.45, lit="#9fc0a8", dark="#13201c")
    r.fill("#c9b48a", (r.noise(0.10, 0.07, 2) > 0.76) * (r.Y < 0.5), 0.6)             # chips to the undercoat
    r.fill("#6f8f7e", r.box(0, 0.62, r.mw, 0.68))
    # inside: a warm shop, darker to the back
    gx0, gx1, gy0, gy1 = 0.07, r.mw - 0.07, 0.72, 2.88
    m = r.box(gx0, gy0, gx1, gy1)
    t = (r.Y - gy0) / (gy1 - gy0)
    r.fill("#4c3a2a", m)
    r.fill("#8a6238", m * r.oval(c - 0.2, 1.9, 1.9, 0.9, 0.9), 0.55)
    for sy in (1.62, 2.02, 2.42):                                               # shelves at the back
        r.fill("#2a1d16", r.box(gx0, sy - 0.05, gx1, sy))
        x = gx0 + 0.05
        while x < gx1 - 0.1:
            bw, bh = r.rng.uniform(0.07, 0.2), r.rng.uniform(0.12, 0.28)
            col = [RED, MUSTARD, "#4d6f6b", "#b9a57c", "#5b4a6a", "#7a7f3a", "#a45b30"][r.rng.integers(7)]
            r.fill(mix(col, "#4c3a2a", 0.45), r.box(x, sy, x + bw, sy + bh))
            x += bw + r.rng.uniform(0.01, 0.06)
    r.shade(m * ramp(t, 0.55, 1.0), "#201812", 0.75)
    # the window bed, and the goods on it
    r.fill("#a98452", r.box(gx0, gy0, gx1, gy0 + 0.13))
    r.shade(r.box(gx0, gy0, gx1, gy0 + 0.05), SOOT, 0.4)
    base = gy0 + 0.10
    cols = (RED, "#3f6d7c", MUSTARD, "#55733f")
    for row in range(4):                                                        # a pyramid of paint
        for k in range(4 - row):
            paint_can(r, 0.30 + k * 0.25 + row * 0.125, base + row * 0.245, 0.235, 0.235, cols[(k + row * 2) % 4])
    r.shade(r.oval(2.05, base, 0.62, 0.05, 0.4), "#1c1410", 0.8)                     # a tin bath with brooms and spades in it
    for k, (dx, top, head) in enumerate(((-0.30, 2.42, "b"), (-0.10, 2.58, "s"), (0.12, 2.36, "s"), (0.33, 2.52, "b"))):
        x0, x1 = 2.05 + dx * 0.5, 2.05 + dx * 1.6
        r.fill("#caa468", r.line(x0, base + 0.4, x1, top - 0.30, 0.05))
        if head == "b":
            r.fill("#d9b45c", r.poly([(x1 - 0.07, top - 0.34), (x1 + 0.07, top - 0.34), (x1 + 0.17, top), (x1 - 0.17, top)]))
            r.fill(RED, r.box(x1 - 0.10, top - 0.27, x1 + 0.10, top - 0.23))
        else:
            r.fill("#9aa3a3", r.poly([(x1 - 0.10, top - 0.32), (x1 + 0.10, top - 0.32), (x1 + 0.09, top - 0.08), (x1, top + 0.02), (x1 - 0.09, top - 0.08)]))
            r.light(r.line(x1 - 0.04, top - 0.28, x1 - 0.04, top - 0.08, 0.03), "#ffffff", 0.5)
    r.fill("#9da19a", r.poly([(1.62, base + 0.46), (2.48, base + 0.46), (2.36, base), (1.74, base)]))
    for k in range(3):
        r.shade(r.box(1.62, base + 0.09 + k * 0.13, 2.48, base + 0.12 + k * 0.13) * r.poly([(1.62, base + 0.46), (2.48, base + 0.46), (2.36, base), (1.74, base)]), "#4a4a48", 0.6)
    r.fill("#d5d6cc", r.box(1.60, base + 0.43, 2.50, base + 0.48))
    # hand-lettered cards: the shop's own voice
    def card(x0, y0, x1, y1, paper):
        r.shade(r.box(x0 + 0.03, y0 - 0.03, x1 + 0.03, y1 - 0.03), "#1c1410", 0.7)
        r.fill(paper, r.box(x0, y0, x1, y1))
    card(2.66, base + 0.02, 3.42, base + 0.80, "#f4e6bf")
    r.letters("KEYS", 3.04, base + 0.50, 0.20, RED, thick=0.24, thin=0.17, serif=False)
    r.letters("CUT", 3.04, base + 0.22, 0.20, RED, thick=0.24, thin=0.17, serif=False)
    r.fill("#3a2a20", r.box(2.76, base + 0.11, 3.32, base + 0.14))
    # hanging lamps lighting the bed
    for lx in (0.80, 2.95):
        r.fill("#1f2623", r.box(lx - 0.01, 2.46, lx + 0.01, gy1))
        r.fill("#2f4d44", r.poly([(lx - 0.17, 2.36), (lx + 0.17, 2.36), (lx + 0.06, 2.50), (lx - 0.06, 2.50)]))
        r.fill("#ffe7a0", r.oval(lx, 2.35, 0.11, 0.045))
        r.light(m * r.oval(lx, 2.12, 0.55, 0.55, 0.9), "#f7bf62", 0.42)
    # the glass itself: street light on it, slantwise, and the pavement's glow at the foot
    s = (r.X - gx0) - (gy1 - r.Y) * 0.0 + (r.Y - gy0) * 0.6
    for a, w, al in ((1.05, 0.22, 0.30), (1.45, 0.07, 0.26), (3.35, 0.32, 0.26), (3.85, 0.06, 0.24)):
        r.light(m * np.clip(1 - np.abs(s - a) / w, 0, 1) ** 0.7, "#cfe3df", al)
    r.fill("#7f9a9c", m * ramp(t, 0.80, 1.0), 0.28)
    r.shade(m * (1 - ramp(np.minimum(np.minimum(r.X - gx0, gx1 - r.X), gy1 - r.Y), 0.0, 0.20)), "#14100e", 0.62)
    # bronze bars and the transom of ribbed glass over them
    r.fill(GREEN, r.box(c + 0.03 - 0.035, gy0, c + 0.03 + 0.035, gy1))
    r.fill(GREEN_LIT, r.box(c + 0.03 - 0.035, gy0, c + 0.03 - 0.012, gy1), 0.7)
    r.fill(GREEN_LIT, r.box(0, 2.98, r.mw, 3.03), 0.65)
    r.fill(GREEN_DARK, r.box(0, 2.88, r.mw, 2.91), 0.8)
    n = 8
    for k in range(n):
        a = 0.08 + k * (r.mw - 0.16) / n
        b = a + (r.mw - 0.16) / n - 0.045
        q = r.box(a, 3.07, b, 3.50)
        r.fill(mix("#6f9a86", ("#c4a65a", "#86a99a", "#9fb58d")[int(r.rng.integers(3))], 0.4), q)
        r.shade(q * (0.5 + 0.5 * np.sin((r.Y) * 70)), "#2c4a44", 0.45)
        r.light(q * r.line(a, 3.10, b, 3.50, 0.10), "#ffffff", 0.35)
        r.shade(q * ramp(r.Y, 3.28, 3.50), "#18201e", 0.55)
    # dirt: kicked up from the walk
    r.shade((1 - ramp(r.Y, 0.0, 0.42)) * (0.45 + 0.75 * r.noise(0.3, 0.2, 3)), "#5a4836", 0.75)
    return r


def pier(sheet):
    """A fluted pier with its cap and foot, 0.64 wide and 7.70 high."""
    r = sheet.region(352, 0, 28, 176, 0.64, 7.70)
    r.fill("#f5ead0")
    r.mottle(0.6, 1.2, 0.05)
    for k in range(3):
        x = 0.16 + k * 0.16
        r.shade(r.box(x - 0.045, 0.62, x + 0.0, 6.85), STAIN, 0.75)
        r.shade(r.box(x, 0.62, x + 0.03, 6.85), STAIN, 0.35)
        r.light(r.box(x + 0.03, 0.62, x + 0.055, 6.85), "#fff6da", 0.5)
    r.shade(r.box(0.57, 0, 0.64, 7.7), SOOT, 0.35)
    for y in np.arange(0.62, 6.9, 0.92):
        r.shade(r.box(0, y, 0.64, y + 0.035), STAIN, 0.5)
    for y0, y1 in ((0.0, 0.62), (6.85, 7.70)):
        r.raised(0.02, y0 + 0.02, 0.62, y1 - 0.02, 0.05)
    r.fill("#dcc79c", r.oval(0.32, 7.27, 0.17, 0.25))
    r.fill("#fbefcf", r.oval(0.30, 7.30, 0.11, 0.17))
    r.drip(0.12, 6.85, 2.6, 0.10, STAIN, 0.55)
    r.drip(0.50, 6.85, 3.6, 0.08, STAIN, 0.5)
    r.shade(1 - ramp(r.Y, 0.0, 1.6), SOOT, 0.35)
    r.shade(ramp(r.Y, 7.2, 7.7), SOOT, 0.5)
    return r


def stair_door(sheet):
    r = sheet.region(380, 0, 56, 168, 1.12, 3.54)
    r.fill(STONE)
    r.fill("#4b2a20", r.box(0.0, 0, 1.12, 2.40))
    r.mottle(0.1, 1.2, 0.10)
    r.fill("#7a3f2a", r.box(0.10, 0.0, 1.02, 2.30))
    for y0, y1 in ((0.18, 0.92),):
        for x0, x1 in ((0.20, 0.52), (0.60, 0.92)):
            r.raised(x0, y0, x1, y1, 0.035, sunk=True, lit="#c98d62", dark="#2a130d")
    pane(r, 0.22, 1.08, 0.90, 2.12, 0.0)
    r.raised(0.19, 1.05, 0.93, 2.15, 0.03, sunk=True, lit="#c98d62", dark="#2a130d")
    r.letters("214", 0.56, 1.70, 0.20, "#e8bf5e", thick=0.2, thin=0.13, serif=False)
    r.fill("#d8a94a", r.box(0.93, 1.02, 0.98, 1.20))
    r.fill("#c79a44", r.box(0.38, 0.97, 0.74, 1.01))
    r.fill(GREEN, r.box(0, 2.40, 1.12, 3.54))
    pane(r, 0.09, 2.72, 1.03, 3.36, 0.0, warm=0.55)
    r.fill(GREEN_LIT, r.box(0, 2.58, 1.12, 2.62), 0.7)
    r.fill("#8d7a5a", r.box(0.10, 0.0, 1.02, 0.14))
    r.shade(1 - ramp(r.Y, 0, 0.6), "#4a3a2c", 0.6)
    r.shade(1 - ramp(np.minimum(r.X, 1.12 - r.X), 0, 0.12), "#201814", 0.6)
    r.shade(ramp(r.Y, 3.2, 3.54), "#201814", 0.6)
    return r


def shop_door(sheet):
    r = sheet.region(436, 0, 44, 112, 0.92, 2.36)
    r.fill("#7a3f2a")
    r.mottle(0.08, 1.0, 0.12)
    pane(r, 0.15, 0.86, 0.77, 2.20, 0.0, warm=0.3)
    r.raised(0.12, 0.83, 0.80, 2.23, 0.03, sunk=True, lit="#c98d62", dark="#2a130d")
    r.fill("#efe2bd", r.box(0.22, 1.48, 0.70, 1.76))
    r.letters("OPEN", 0.46, 1.55, 0.15, RED, thick=0.24, thin=0.18, serif=False, gap=0.16)
    r.raised(0.14, 0.24, 0.78, 0.72, 0.035, sunk=True, lit="#c98d62", dark="#2a130d")
    r.fill("#b8904a", r.box(0.06, 0.0, 0.86, 0.17))
    r.fill("#dcb054", r.box(0.82, 0.95, 0.87, 1.30))
    r.shade(1 - ramp(r.Y, 0, 0.5), "#4a3a2c", 0.5)
    return r


def swatches(sheet):
    """Small plain pieces: painted wood, cream stone, dark ceiling."""
    out = {}
    for name, x, y, w, h, colour in (("wood", 480, 0, 32, 56, "#6d4a2c"), ("cream", 480, 56, 32, 56, "#f2e7cb"), ("green", 436, 112, 76, 24, GREEN),
                                     ("lead", 436, 136, 76, 18, "#6e675c")):
        r = sheet.region(x, y, w, h, w / 48, h / 48)
        r.fill(colour)
        r.mottle(0.25, 0.25, 0.10)
        if name == "cream":
            r.shade(1 - ramp(r.Y, 0.0, 0.35), STAIN, 0.45)
            r.shade(r.noise(0.15, 1.0, 2) ** 2, STAIN, 0.35)
        if name == "wood":
            r.raised(0.05, 0.08, r.mw - 0.05, r.mh - 0.16, 0.04, sunk=True, lit="#a87c50", dark="#2c1a10")
            r.fill("#8a6238", r.box(0, r.mh - 0.09, r.mw, r.mh))
        if name == "lead":
            for k in range(4):
                r.shade(r.box(0.38 * k, 0, 0.38 * k + 0.03, r.mh), "#2a2622", 0.7)
        out[name] = r
    return out


def shelves(sheet):
    """The shop's side wall: beadboard below, stocked shelves above. 5.88 m long, repeated."""
    r = sheet.region(176, 176, 176, 168, 5.88, 4.08)
    r.fill("#cdb98c")
    r.mottle(0.8, 0.6, 0.06)
    r.fill("#54392a", r.box(0, 0.55, 5.88, 3.05))
    for k in range(48):
        r.shade(r.box(k * 0.1225, 0, k * 0.1225 + 0.02, 0.55), SOOT, 0.6)
    r.fill("#8d6a42", r.box(0, 0.52, 5.88, 0.60))
    cols = [RED, MUSTARD, "#4d6f6b", "#d8c79c", "#5b4a6a", "#7a7f3a", "#b0632f", "#8fa3a0", "#efe2bd"]
    for sy in (0.60, 1.08, 1.56, 2.04, 2.52):
        r.shade(r.box(0, sy + 0.26, 5.88, sy + 0.48) * ramp(r.Y, sy + 0.2, sy + 0.46), "#1a100c", 0.7)
        x = 0.06
        while x < 5.8:
            n, bw, bh = int(r.rng.integers(2, 6)), r.rng.uniform(0.07, 0.17), r.rng.uniform(0.14, 0.34)
            col = cols[int(r.rng.integers(len(cols)))]
            for _ in range(n):
                if x + bw > 5.82:
                    break
                r.fill(mix(col, "#3a2a20", r.rng.uniform(0.05, 0.3)), r.box(x, sy, x + bw - 0.012, sy + bh))
                r.fill(mix(col, "#fff4d8", 0.5), r.box(x + bw * 0.2, sy + bh * 0.35, x + bw * 0.75, sy + bh * 0.62), 0.6)
                x += bw
            x += r.rng.uniform(0.03, 0.2)
        r.fill("#9a7448", r.box(0, sy - 0.05, 5.88, sy))
        r.fill("#c39a62", r.box(0, sy - 0.02, 5.88, sy), 0.7)
    for k in range(5):
        x = k * 1.47
        r.fill("#9a7448", r.box(x - 0.04, 0.55, x + 0.04, 3.05))
        r.shade(r.box(x + 0.04, 0.6, x + 0.10, 3.0), "#1a100c", 0.5)
    r.fill("#a87e4c", r.box(0, 3.00, 5.88, 3.14))
    r.shade(r.box(0, 2.94, 5.88, 3.00), "#1a100c", 0.6)
    r.letters("PAINT", 1.47, 3.36, 0.36, "#7c3524", thick=0.24, thin=0.12, gap=0.3)
    r.letters("NAILS", 4.41, 3.36, 0.36, "#7c3524", thick=0.24, thin=0.12, gap=0.3)
    r.shade(ramp(r.Y, 3.5, 4.08), STAIN, 0.4)
    r.shade(1 - ramp(r.Y, 0, 0.3), SOOT, 0.5)
    return r


def back_window(sheet):
    r = sheet.region(448, 176, 64, 88, 1.30, 1.80)
    r.fill("#c9b591")
    r.fill("#5a5a50", r.box(0.10, 0.16, 1.20, 1.66))
    for a, b in ((0.16, 0.62), (0.68, 1.14)):
        for y0, y1 in ((0.22, 0.86), (0.94, 1.60)):
            pane(r, a, y0, b, y1, 0.0, seed_x=a + y0)
    r.shade(r.box(0.10, 1.40, 1.20, 1.66) * ramp(r.Y, 1.35, 1.66), "#14141a", 0.8)
    r.fill("#d8c6a2", r.box(0, 0, 1.30, 0.13))
    r.shade(r.box(0, 0, 1.30, 0.04), STAIN, 0.7)
    return r


def roof(sheet):
    """Tar and gravel, 6 x 6 m, turned over at each join: black seams, brushed streaks, old puddles gone pale."""
    r = sheet.region(352, 176, 96, 96, 6.0, 6.0)
    r.fill("#6a655c")
    r.mottle(1.6, 1.6, 0.16)
    r.mottle(0.2, 0.2, 0.08)
    r.fill("#9a9282", r.oval(4.1, 1.9, 1.3, 0.8, 0.5) * (0.4 + 0.6 * r.noise(0.7, 0.7)), 0.55)
    for x in (0.0, 2.0, 4.0, 6.0):
        r.fill("#2c2a2a", r.line(x, 0, x + 0.03, 6, 0.16, 0.05), 0.8)
    for k in range(9):
        a, y = r.rng.uniform(0, 5), r.rng.uniform(0.3, 5.7)
        r.fill("#2f2c2b", r.line(a, y, a + r.rng.uniform(0.6, 2.0), y + r.rng.uniform(-0.3, 0.3), r.rng.uniform(0.08, 0.22), 0.05), 0.6)
    return r


def floor(sheet):
    r = sheet.region(352, 272, 96, 72, 3.0, 2.25)
    r.fill("#8a6238")
    for k in range(18):
        y = k * 0.125
        r.fill(mix("#8a6238", ("#a57a48", "#6d4a2a", "#94703f")[k % 3], r.rng.uniform(0.2, 0.7)), r.box(0, y, 3.0, y + 0.125))
        r.shade(r.box(0, y, 3.0, y + 0.02), "#2c1a10", 0.7)
        x = r.rng.uniform(0, 3)
        r.shade(r.box(x, y, x + 0.03, y + 0.125), "#2c1a10", 0.7)
    r.mottle(0.8, 0.2, 0.10)
    r.light(r.oval(1.5, 1.1, 1.5, 0.8, 0.8), "#e8c080", 0.14)
    return r


def counter(sheet):
    r = sheet.region(448, 264, 64, 40, 2.1, 1.0)
    r.fill("#6b4327")
    r.mottle(0.1, 0.6, 0.10)
    for k in range(3):
        r.raised(0.08 + k * 0.68, 0.14, 0.66 + k * 0.68, 0.80, 0.045, sunk=True, lit="#b98453", dark="#24120a")
    r.fill("#a5713f", r.box(0, 0.90, 2.1, 1.0))
    r.shade(1 - ramp(r.Y, 0, 0.3), "#1a100c", 0.5)
    return r


def step(sheet):
    r = sheet.region(448, 304, 64, 40, 2.0, 1.25)
    r.fill("#a89c86")
    r.mottle(0.5, 0.4, 0.12)
    r.mottle(0.06, 0.06, 0.05)
    r.shade(r.noise(0.7, 0.5) ** 2, STAIN, 0.35)
    return r


def date_stone(sheet):
    r = sheet.region(436, 154, 76, 22, 1.90, 0.52)
    r.fill("#eadbb8")
    r.mottle(0.4, 0.3, 0.05)
    r.raised(0.02, 0.02, 1.88, 0.50, 0.04)
    r.raised(0.10, 0.08, 1.80, 0.44, 0.03, sunk=True)
    r.letters("1911", 0.95, 0.14, 0.25, "#8a6b48", thick=0.24, thin=0.13, gap=0.42, shade="#fff6dc", shade_off=(0.07, -0.07))
    r.drip(0.3, 0.5, 0.45, 0.08, STAIN, 0.5)
    r.drip(1.6, 0.5, 0.40, 0.06, STAIN, 0.5)
    return r


def sign(sheet):
    """The fascia, 11.56 m: cream letters on oxblood, sun-bleached toward the west end, brushed on by hand."""
    r = sheet.region(0, 344, 512, 40, 11.56, 0.46)
    r.fill("#8c3524")
    r.mottle(1.6, 0.4, 0.13)
    r.fill("#c07a58", (1 - ramp(r.X, 0.0, 5.5)) * (0.55 + 0.5 * r.noise(0.9, 0.3)), 0.40)          # sun fade
    e = 0.028
    for a in (0.035,):
        r.fill("#dfb565", np.maximum(r.box(0.05, a, 11.51, 0.46 - a) - r.box(0.05 + e, a + e, 11.51 - e, 0.46 - a - e), 0), 0.9)
    r.letters("TILLMAN", 3.05, 0.105, 0.25, "#f5e4b4", thick=0.27, thin=0.12, gap=0.34, squeeze=1.22, wobble=0.008,
              shade="#3c120c", shade_off=(0.10, -0.09))
    r.letters("HARDWARE", 8.05, 0.105, 0.25, "#f5e4b4", thick=0.27, thin=0.12, gap=0.32, squeeze=1.22, wobble=0.008,
              shade="#3c120c", shade_off=(0.10, -0.09))
    for cx in (5.42,):                                                          # a painted key between the words
        r.fill("#dfb565", r.oval(cx - 0.17, 0.23, 0.10, 0.10))
        r.fill("#7a2d1f", r.oval(cx - 0.17, 0.23, 0.05, 0.05))
        r.fill("#dfb565", r.box(cx - 0.08, 0.205, cx + 0.28, 0.255))
        r.fill("#dfb565", r.box(cx + 0.14, 0.13, cx + 0.18, 0.21))
        r.fill("#dfb565", r.box(cx + 0.22, 0.13, cx + 0.26, 0.21))
    r.fill("#b98a6a", (r.noise(0.10, 0.06, 2) > 0.80), 0.55)                      # flakes
    for k in range(16):
        r.drip(r.rng.uniform(0.1, 11.4), 0.46, r.rng.uniform(0.15, 0.4), r.rng.uniform(0.03, 0.07), "#4a2a20", r.rng.uniform(0.2, 0.5))
    r.shade(ramp(r.Y, 0.36, 0.46), "#2a1410", 0.5)
    return r


def cornice(sheet):
    """Mould, dentils and their shadow, repeated along the wall: 5.5 m, ten dentils."""
    r = sheet.region(0, 384, 512, 28, 5.5, 0.62, wrap=True)
    r.fill("#efe2c0")
    r.mottle(0.7, 0.3, 0.05)
    r.shade(r.box(0, 0.0, 5.5, 0.24), "#4a382c", 0.62)
    n = 20
    for k in range(n):
        x = (k + 0.25) * 5.5 / n
        r.fill("#e2d1a8", r.box(x, 0.05, x + 5.5 / n * 0.55, 0.23))
        r.light(r.box(x, 0.05, x + 0.03, 0.23), "#ffffff", 0.35)
        r.shade(r.box(x, 0.17, x + 5.5 / n * 0.55, 0.23), "#4a382c", 0.55)
    r.light(r.box(0, 0.27, 5.5, 0.31), "#ffffff", 0.5)
    r.shade(r.box(0, 0.24, 5.5, 0.27), STAIN, 0.7)
    r.shade(r.box(0, 0.40, 5.5, 0.43), STAIN, 0.6)
    r.light(r.box(0, 0.43, 5.5, 0.46), "#ffffff", 0.5)
    r.light(r.box(0, 0.57, 5.5, 0.62), "#ffffff", 0.4)
    for k in range(12):
        r.drip(r.rng.uniform(0.2, 5.3), 0.60, r.rng.uniform(0.2, 0.5), r.rng.uniform(0.04, 0.10), STAIN, r.rng.uniform(0.25, 0.6))
    return r


BRICK = 12.8 / 40


def brick(sheet):
    r = sheet.region(0, 412, 512, 100, 12.8, 2.5, wrap=True)
    r.blocks("#a4694e", BRICK, 0.10, 0.018, "#b3937a", vary=0.035, tints=("#935a45", "#b07658", "#aa6e52", "#84503f"), chance=0.42, lip=0.1)
    r.mottle(1.8, 1.1, 0.10)
    r.shade(r.noise(1.2, 2.2, 3) ** 2, STAIN, 0.30)
    return r


def paint():
    s = Sheet(512, 512, ss=4, seed=1911)
    p = {"bay2": bay(s, 0, 0, 176, 176, 3.65, 3.70, False), "bay3": bay(s, 176, 0, 176, 176, 3.65, 3.70, True)}
    p.update(display=display(s), pier=pier(s), stair=stair_door(s), door=shop_door(s), shelves=shelves(s), rear=back_window(s),
             roof=roof(s), floor=floor(s), counter=counter(s), step=step(s), sign=sign(s), cornice=cornice(s), brick=brick(s), date=date_stone(s))
    p.update(swatches(s))
    s.save(PNG)
    return s, p


def flip(uv):
    """The same piece turned over, left for right."""
    return (uv[2], uv[1], uv[0], uv[3])


# ------------------------------------------------------------------ shape
def shape(s, p):
    from oc_game import wall_pieces
    k = Skin(s)
    W, E, N, S = -6.0, 6.0, -15.0, 15.0
    FL, ROOF = 0.104, 12.04
    cream, lead, wood, green = (p[n].uv() for n in ("cream", "lead", "wood", "green"))
    plain = p["bay2"].uv(0.02, 1.0, 0.40, 2.6)          # clean stone beside a window
    # --- front, ground floor (z = 15)
    pc = p["pier"]
    for a, b in ((W, -5.42), (4.00, 4.49), (5.61, E)):
        k.south(a, b, 0.08, 3.62, S, pc.uv(0, 0, 0.64, 3.54), vs=(0.15,))
    k.south(-5.42, -1.80, 0.08, 3.62, S, p["display"].uv(), us=(0.12, 0.88), vs=(0.2, 0.9))
    # the other window is the same picture turned over; its card is a piece of its own, or it would read backwards
    d, w = p["display"], 3.70 / 3.64
    ys = (0.0, 0.78, 1.68, 3.54)
    xs = (0.0, 2.60, 3.48, 3.64)
    for i in range(3):
        for j in range(3):
            uv = d.uv(xs[i], ys[j], xs[i + 1], ys[j + 1])
            k.south(4.00 - xs[i + 1] * w, 4.00 - xs[i] * w, 0.08 + ys[j], 0.08 + ys[j + 1], S, uv if i == j == 1 else flip(uv))
    k.south(4.49, 5.61, 0.08, 3.62, S - 0.10, p["stair"].uv())
    for x, f in ((4.49, k.east), (5.61, k.west)):
        f(S - 0.10, S, 0.08, 3.62, x, cream)
    # the way in: glass at both sides, the door frame at the back, a boarded ceiling
    side = p["display"].uv(0.0, 0, 1.30, 3.54)
    k.east(13.70, S, 0.08, 3.62, -1.80, side, vs=(0.2,), us=(0.5,))
    k.west(13.70, S, 0.08, 3.62, 0.30, flip(side), vs=(0.2,), us=(0.5,))
    k.south(-1.80, 0.30, 2.48, 3.62, 13.70, p["display"].uv(0.4, 2.40, 2.5, 3.54))
    k.down(-1.80, 0.30, 13.70, S, 3.62, green)
    k.up(-1.80, 0.30, 13.70, S, FL, p["step"].uv())
    # swung-in leaves, both faces
    for x in (-1.71, 0.21):
        k.east(12.72, 13.64, 0.10, 2.46, x + 0.03, p["door"].uv())
        k.west(12.72, 13.64, 0.10, 2.46, x - 0.03, flip(p["door"].uv()))
        k.north(x - 0.03, x + 0.03, 0.10, 2.46, 12.72, wood)
    # lintel, sign, belt course: these stand out from the wall
    k.box(W, E, 3.62, 3.86, S, S + 0.10, green, "SDEW", tint=1.0)
    k.south(W, E, 3.86, 4.35, S + 0.02, plain)
    k.box(-5.78, 5.78, 3.87, 4.33, S + 0.02, S + 0.08, cream, "EWU", uvs={})
    k.south(-5.78, 5.78, 3.87, 4.33, S + 0.08, p["sign"].uv(), us=(0.25, 0.5, 0.75))
    co = p["cornice"]
    k.box(W, E, 4.35, 4.61, S, S + 0.19, cream, "UDEW")
    k.south(W, E, 4.35, 4.61, S + 0.19, co.uv(0, 0.24, 12, 0.62))
    # --- floors 2 and 3: a bay of paint, laid three times across, the middle one turned over
    for name, y0, y1, src in (("bay2", 4.40, 8.10, (0.0, 3.70)), ("bay3", 8.10, 11.95, (0.0, 3.70))):
        for i, cx in enumerate((-3.65, 0.0, 3.65)):
            uv = p[name].uv(0, src[0], 3.65, src[1])
            k.south(cx - 1.825, cx + 1.825, y0, y1, S, flip(uv) if (i == 1) != (name == "bay3") else uv, us=(0.12, 0.88), vs=(0.12, 0.8))
            sy = y0 + 0.70 * (y1 - y0) / 3.70
            k.box(cx - 1.43, cx + 1.43, sy - 0.16, sy, S, S + 0.13, cream, "SUDEW")
    for x in (-5.65, -1.82, 1.82, 5.65):                                        # the piers, the front's upright lines
        k.box(x - 0.35 if x < -5 else x - 0.32, x + 0.35 if x > 5 else x + 0.32, 4.61, 11.95, S, S + 0.13, pc.uv(0, 0, 0.12, 7.7), "SEW",
              uvs={"S": pc.uv()}, vs=(0.12, 0.9))
    # --- cornice and stepped crest
    k.box(W, E, 11.95, 12.17, S, S + 0.28, cream, "SDEW", uvs={"S": co.uv(0, 0, 12, 0.24)})
    k.box(W, E, 12.17, 12.53, S, S + 0.52, cream, "SDUEW", uvs={"S": co.uv(0, 0.24, 12, 0.62), "U": lead})
    crest = p["bay2"].uv(0.0, 0.42, 1.825 - 1.46, 2.9)
    k.south(W, E, 12.53, 13.53, S + 0.12, co.uv(0, 0.27, 12, 0.40), vs=(0.5,))
    k.box(W, E, 12.40, 13.53, S - 0.30, S + 0.12, plain, "EW")
    for a, b in ((W, -2.90), (2.90, E)):
        k.up(a, b, S - 0.30, S + 0.12, 13.53, cream)
    k.box(-2.90, 2.90, 13.53, 14.05, S - 0.23, S + 0.15, cream, "NUEW")
    k.south(-0.95, 0.95, 13.53, 14.05, S + 0.15, p["date"].uv())
    for a, b in ((-2.90, -0.95), (0.95, 2.90)):
        k.south(a, b, 13.53, 14.05, S + 0.15, co.uv(0, 0.27, 1.95, 0.60))
    k.north(W, E, ROOF, 13.53, S - 0.30, p["brick"].uv(0, 0.4, 12, 1.89))
    # --- party walls: brick, long rows slid along by whole bricks
    b = p["brick"]
    slide = BRICK * 13
    k.tiled("west", N, S, -0.10, 12.40, W, b, slide=slide)
    k.tiled("east", N, S, -0.10, 12.40, E, b, slide=slide)
    for f, x in ((k.west, W), (k.east, E)):                                     # the front's stone turns the corner
        f(12.0, S - 0.30, 12.40, 13.53, x, plain)
        f(14.40, S, 0.08, 12.40, x + (-0.012 if x < 0 else 0.012), p["bay2"].uv(0.02, 0.1, 0.36, 3.6), vs=(0.1, 0.9))
    for f, x in ((k.east, W + 0.30), (k.west, E - 0.30)):
        f(N + 0.30, S - 0.30, ROOF, 12.40, x, b.uv(0, 0, 12.8, 0.4))
        f(12.0, S - 0.30, 12.40, 13.53, x, plain)
    for x0 in (W, E - 0.30):
        k.up(x0, x0 + 0.30, N, 12.0, 12.40, cream)
        k.up(x0, x0 + 0.30, 12.0, S - 0.30, 13.53, cream)
        k.north(x0, x0 + 0.30, 12.40, 13.53, 12.0, plain)
    # --- rear: brick with its door and windows
    gaps = [(-2.20, 1.60, 0.08, 2.38), (2.40, 1.50, 1.25, 2.75)]
    for x0, x1, y0, y1 in wall_pieces(W, E, 0.08, 4.90, gaps):
        k.tiled("north", x0, x1, y0, y1, N, b, y_from=0.0 if y0 < 2.4 else 0.1)
        k.south(x0, x1, y0, min(y1, 4.16), N + 0.30, p["shelves"].uv(0.1, 3.16, 0.7, 3.3))
    k.tiled("north", W, E, 4.90, 12.40, N, b, slide=slide)
    k.up(W, E, N, N + 0.30, 12.401, cream)
    k.south(W, E, ROOF, 12.40, N + 0.30, b.uv(0, 0, 12, 0.4))
    k.north(1.65, 3.15, 1.25, 2.75, N + 0.12, p["rear"].uv())
    k.south(1.65, 3.15, 1.25, 2.75, N + 0.18, p["rear"].uv())
    for y in (6.15, 9.85):
        for i, x in enumerate((-3.60, 0.0, 3.60)):
            uv = p["rear"].uv()
            k.box(x - 0.65, x + 0.65, y - 0.90, y + 0.90, N - 0.12, N, cream, "NUEWD", uvs={"N": flip(uv) if i % 2 else uv})
    for x, f in ((-3.0, k.east), (-1.40, k.west)):
        f(N, N + 0.30, 0.08, 2.38, x, b.uv(0, 0, 0.32, 2.3))
    k.down(-3.0, -1.40, N, N + 0.30, 2.38, wood)
    for f, x in ((k.east, -1.45), (k.west, -1.51)):
        f(N + 0.32, N + 1.64, 0.10, 2.36, x, p["door"].uv())
    k.north(-1.51, -1.45, 0.10, 2.36, N + 0.32, wood)
    k.box(-3.25, -1.15, 0.0, 0.08, N - 1.0, N, p["step"].uv(), "NUEW")
    # --- the ground slab's edge, and the roof in 6 m pieces, each one turned over from the last
    k.south(W, E, -0.45, 0.08, S, p["step"].uv(0, 0, 2.0, 0.3))
    k.south(-1.80, 0.30, 0.0, FL, S + 0.002, p["step"].uv(0, 0, 2.0, 0.08))
    k.up(-3.0, -1.4, N, N + 0.30, 0.104, p["step"].uv())
    xs, zs = (-5.70, 0.0, 5.70), [N + 0.30 + 29.4 / 5 * i for i in range(6)]
    for i in range(2):
        for j in range(5):
            u0, v0, u1, v1 = p["roof"].uv()
            uv = (u1 if i else u0, v1 if j % 2 else v0, u0 if i else u1, v0 if j % 2 else v1)
            k.up(xs[i], xs[i + 1], zs[j], zs[j + 1], ROOF, uv)
    # --- the shop inside: stocked walls, boards, ceiling, the counter
    zi = [N + 0.30 + 5.88 * i for i in range(6)]
    for j in range(5):
        a = c = p["shelves"].uv()                      # words on it, so repeated and never turned over
        z1 = min(zi[j + 1], S - 0.18)
        k.east(zi[j], z1, FL, 4.16, -5.66, a, vs=(0.15, 0.85))
        k.west(zi[j], z1, FL, 4.16, 5.66, c, vs=(0.15, 0.85))
    for j in range(10):
        for i in range(4):
            u0, v0, u1, v1 = p["floor"].uv()
            z0 = N + 0.30 + 2.84 * j
            k.up(-5.70 + 2.85 * i, -5.70 + 2.85 * (i + 1), z0, min(z0 + 2.84, 13.70), FL,
                 (u1, v0, u0, v1) if (i + j) % 2 else (u0, v0, u1, v1))
    for j in range(4):
        k.down(-5.70, 5.70, N + 0.30 + 7.4 * j, min(N + 7.7 + 7.4 * j, S - 0.18), 4.16, p["shelves"].uv(0.1, 3.16, 0.7, 3.3), us=(0.2, 0.8))
    k.up(-5.70, -1.86, 13.70, S - 0.18, FL, p["floor"].uv(0, 0, 3.0, 0.6))
    k.up(0.36, 5.70, 13.70, S - 0.18, FL, p["floor"].uv(0, 0, 3.0, 0.6))
    dark = p["display"].uv(0.1, 2.4, 1.0, 2.86)
    k.north(-5.42, -1.80, 0.08, 3.62, S - 0.18, dark)
    k.north(0.30, 4.00, 0.08, 3.62, S - 0.18, dark)
    for a, c in ((-5.70, -5.42), (4.00, 5.70)):
        k.north(a, c, 0.08, 3.62, S - 0.18, p["shelves"].uv(0.1, 3.16, 0.7, 3.3))
    k.north(-5.70, 5.70, 3.62, 4.16, S - 0.18, p["shelves"].uv(0.1, 3.16, 0.7, 3.3))
    k.west(13.70, S - 0.18, 0.08, 3.62, -1.86, dark)
    k.east(13.70, S - 0.18, 0.08, 3.62, 0.36, dark)
    k.north(-1.86, 0.36, 2.48, 3.62, 13.60, green)
    k.down(-1.80, 0.30, 13.60, 13.70, 2.48, green)
    ct = p["counter"]
    k.box(-4.90, -0.70, 0.08, 1.08, -3.95, -3.05, ct.uv(), "NSEW")
    k.up(-4.90, -0.70, -3.95, -3.05, 1.08, ct.uv(0, 0.91, 2.1, 0.99))
    return k


def inside(q):
    """Under the shop's ceiling: lit from the street and the lamps, dimmer toward the middle."""
    x, y, z = q
    if abs(x) < 5.72 and -14.72 < z < 14.85 and 0.05 < y < 4.17:
        return 0.98 + 0.22 * float(ramp(np.float32(z), 4.0, 14.0)) + 0.08 * float(ramp(np.float32(-z), 11.0, 14.5))
    return None


def sun_and_soot(q, n):
    """Broad weather over the whole building: bleached high up, warm brown runs low on the party walls."""
    x, y, z = q
    if abs(n[0]) > 0.9 and abs(x) > 5.9:
        a = 0.90 + 0.10 * np.sin(z * 0.45 + y * 0.6) + 0.06 * np.sin(z * 1.3)
        return (a, a * 0.98, a * 0.95)
    return (1, 1, 1)


def build():
    import bpy
    import kit_shopfront_wide_b as today
    solid = borrow_solid(today, NAME)
    s, p = paint()
    k = shape(s, p)
    k.bake(strength=0.58, inside=inside, tint_at=sun_and_soot)
    k.make(NAME, PNG)
    solid.name = "solid-colonly"
    export_painted(NAME, os.path.dirname(HERE), "Look test: the painted twin of kit_shopfront_wide_b. One material, one 512 x 512 image "
                   "painted by this script, shade baked in the corner colours. Same solid shape as today's model.")


if __name__ == "__main__":
    build()
