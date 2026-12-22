"""The painted twin of oxgate_courthouse: the county courthouse in the middle of the square, 50 x 36 m over its stairs.

Run with:  python3 art/build.py oxgate_courthouse_painted
Writes mods/base/models/oxgate_courthouse_painted.glb, its image, guide and record in art/data/, and a far copy, _far.

Real shape: the four porticos with their columns, stairs, cheek walls and lamps, the cornices, the parapet, the hipped roof,
the clock tower with its open belfry. Paint: every window, the rusticated ground floor, the quoins, the carved pediments and
the clocks. Same footprint, same four open doorways, same floor and the same solid shape as today's. The hall inside is a part
of its own, `hall`, so the game can hide it by distance.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, borrow_solid, export_painted, flip, mix, ramp, rgb
from oxgate_bank_tower_painted import ledge

NAME = "oxgate_courthouse_painted"
PNG = os.path.join(HERE, "data", NAME + "_sheet.png")

LIME, LIGHT, DEEP = "#dccfb4", "#efe5cd", "#a8987c"          # Indiana limestone, its trim, its joints
BRONZE, GOLD, COPPER, SLATE = "#3f3529", "#c79a45", "#5b9a82", "#6a6f72"
OAK, MAHOGANY, PLASTER, GREEN = "#7a5030", "#6b3423", "#e9dfc4", "#46604f"

HX, HZ = 21.80, 14.80                                          # half the masonry block
F1, F2, F3, CORNICE = 1.08, 6.08, 11.18, 15.36
FL, CE = 1.11, 5.72                                            # the hall's floor and ceiling
BAY = 4.4                                                      # a painted bay is wider than any it fills, and is cropped


# ------------------------------------------------------------------ paint
def rustic(r):
    """Ground-floor stone: big blocks with deep sunk joints."""
    r.blocks(LIME, 1.10, 0.50, 0.075, DEEP, vary=0.028, tints=[mix(LIME, "#b79f78", 0.25), mix(LIME, "#ffffff", 0.18)], chance=0.30, lip=0.08)
    r.mottle(1.8, 1.2, 0.07)


def ashlar(r):
    """Upper-floor stone: smooth, fine joints."""
    r.blocks(LIME, 1.10, 0.51, 0.030, mix(LIME, DEEP, 0.6), vary=0.018, tints=[mix(LIME, "#b79f78", 0.20), mix(LIME, "#ffffff", 0.15)], chance=0.28)
    r.mottle(1.8, 1.4, 0.06)


def tall_window(r, cx, y0, y1, blinds, w=1.65, hood="flat", glow=0.0, seed_x=0.0):
    x0, x1 = cx - w / 2, cx + w / 2
    op.window(r, x0, y0, x1, y1, blinds, frame=BRONZE, trim=LIGHT, glow=glow, seed_x=seed_x)
    for k in (0.27, 0.77):                                                       # glazing bars
        y = y0 + (y1 - y0) * k
        r.fill(BRONZE, r.box(x0 + 0.07, y - 0.02, x1 - 0.07, y + 0.02), 0.9)
    top = y1 + 0.18
    if hood == "key":                                                            # a flat arch: six stones and a key
        r.fill(LIGHT, r.poly([(x0 - 0.12, y1 + 0.02), (x1 + 0.12, y1 + 0.02), (x1 + 0.30, y1 + 0.55), (x0 - 0.30, y1 + 0.55)]))
        for i in range(-3, 4):
            if i:
                r.fill(DEEP, r.line(cx + i * 0.27, y1 + 0.02, cx + i * 0.33, y1 + 0.55, 0.045, 0.02), 0.8)
        r.fill(mix(LIGHT, "#ffffff", 0.35), r.poly([(cx - 0.15, y1 - 0.06), (cx + 0.15, y1 - 0.06), (cx + 0.23, y1 + 0.68), (cx - 0.23, y1 + 0.68)]))
        r.shade(r.poly([(cx + 0.06, y1 - 0.06), (cx + 0.15, y1 - 0.06), (cx + 0.23, y1 + 0.68), (cx + 0.12, y1 + 0.68)]), STAIN, 0.4)
        r.shade(r.box(cx - 0.17, y1 - 0.18, cx + 0.17, y1 - 0.06), NIGHT, 0.5)
    else:                                                                        # a shelf on two brackets
        r.fill(LIGHT, r.box(x0 - 0.30, top + 0.10, x1 + 0.30, top + 0.32))
        r.light(r.box(x0 - 0.30, top + 0.24, x1 + 0.30, top + 0.32), alpha=0.5)
        r.shade(r.box(x0 - 0.26, top - 0.12, x1 + 0.26, top + 0.10) * ramp(r.Y, top - 0.14, top + 0.10), SOOT, 0.7)
        for x in (x0 - 0.20, x1 + 0.08):
            r.fill(LIGHT, r.box(x, top - 0.34, x + 0.12, top + 0.10))
            r.shade(r.box(x + 0.07, top - 0.34, x + 0.12, top + 0.10), STAIN, 0.6)


def ground_bay(sheet, kind):
    r = sheet.place(144, 164, BAY, 5.0, name=("ground floor window", "ground floor window with files", "ground floor window, blinds half down")[kind].replace(",", ""))
    rustic(r)
    c = BAY / 2
    tall_window(r, c, 1.07, 3.67, ((0.30, 0.22), (0.0, 0.45), (0.55, 0.55))[kind], hood="key", glow=(0.0, 0.5, 0.0)[kind], seed_x=kind * 2.3)
    if kind == 1:                                                                # files stacked against the glass
        for i, (a, h) in enumerate(((-0.62, 0.42), (-0.34, 0.60), (0.20, 0.34))):
            r.fill(("#c7b48c", "#a9865a", "#b9a277")[i], r.box(c + a, 1.15, c + a + 0.26, 1.15 + h), 0.9)
            for j in range(1, 4):
                r.shade(r.box(c + a, 1.15 + h * j / 4, c + a + 0.26, 1.17 + h * j / 4), SOOT, 0.6)
    op.weather(r, top=0.38, foot=0.42, runs=2)
    return r


def upper_bay(sheet, kind):
    """The second and third floors in one picture, 6.08 up to the cornice."""
    r = sheet.place(108, 224, BAY, CORNICE - F2, name="two upper floors" + ("", " with a cooler", " lamp on", " blinds down")[kind])
    ashlar(r)
    c = BAY / 2
    tall_window(r, c, 1.07, 3.97, ((0.25, 0.25), (0.55, 0.0), (0.12, 0.70), (0.0, 0.0))[kind], glow=(0, 0, 0.55, 0)[kind], seed_x=kind * 1.9)
    band = F3 - F2
    r.fill(LIGHT, r.box(0, band - 0.13, BAY, band + 0.13))
    r.light(r.box(0, band + 0.05, BAY, band + 0.13), alpha=0.45)
    r.shade(np.broadcast_to(ramp(r.Y, band - 0.50, band - 0.13) * (r.Y < band - 0.13), (r.ny, r.nx)), SOOT, 0.55)
    tall_window(r, c, 6.07, 8.47, ((0.45, 0.0), (0.2, 0.2), (0.0, 0.35), (0.8, 0.8))[kind], hood="key", seed_x=4 + kind * 1.3)
    if kind == 1:
        op.cooler(r, c + 0.18, 6.10, 0.55, 0.36)
    op.weather(r, top=0.0, foot=0.10, runs=3)
    r.shade(np.broadcast_to(ramp(r.Y, r.mh - 0.9, r.mh), (r.ny, r.nx)), SOOT, 0.55)
    return r


def quoin(sheet, w, h, mh, rough):
    """A corner: long and short stones, a hand proud of the wall."""
    r = sheet.place(w, h, 1.7, mh, name="corner stones ground floor" if rough else "corner stones upper floors")
    (rustic if rough else ashlar)(r)
    n = max(1, round(mh / 0.62))
    s = mh / n
    for i in range(n):
        w0 = 1.24 if i % 2 else 0.86
        r.fill(mix(LIGHT, LIME, 0.35 + 0.3 * float(r.rng.random())), r.box(0, i * s + 0.03, w0, (i + 1) * s - 0.03))
        r.raised(0, i * s + 0.03, w0, (i + 1) * s - 0.03, 0.05, a=0.5)
        r.shade(r.box(w0, i * s, w0 + 0.10, (i + 1) * s - 0.03), SOOT, 0.45)
    op.weather(r, top=0.35, foot=0.35 if rough else 0.1, runs=1)
    return r


def doorway(sheet):
    """Round an open door: jambs, bronze bar, a light over it, a carved head. The hole itself is 2.8 x 3.2 at the bottom."""
    r = sheet.place(120, 164, 3.6, 5.0, name="front door surround the dark part is the opening")
    rustic(r)
    r.fill(LIGHT, r.box(0.04, 0, 3.56, 4.25))
    for x in (0.10, 3.26):
        r.raised(x, 0.45, x + 0.24, 4.1, 0.05, sunk=True)
    r.fill(NIGHT, r.box(0.40, 0, 3.20, 4.25))
    for i in range(5):
        a = 0.44 + i * 0.55
        op.pane(r, a, 3.50, a + 0.50, 4.20, warm=0.75)
    r.fill(BRONZE, r.box(0.36, 3.18, 3.24, 3.46))
    for x in np.arange(0.5, 3.2, 0.26):
        r.fill(GOLD, r.oval(x, 3.32, 0.05, 0.05, 0.4), 0.8)
    r.shade(r.box(0.40, 3.95, 3.20, 4.25), NIGHT, 0.5)
    r.fill(LIGHT, r.box(0.0, 4.25, 3.6, 4.64))
    r.light(r.box(0, 4.52, 3.6, 4.64), alpha=0.5)
    r.shade(r.box(0, 4.25, 3.6, 4.33), STAIN, 0.6)
    op.weather(r, top=0.4, foot=0.4, runs=1)
    return r


def frieze(sheet):
    r = sheet.place(400, 36, 11.8, 1.04, name="name over the porch")
    r.fill(LIGHT)
    r.mottle(1.5, 0.5, 0.05)
    r.shade(r.box(0, 0.0, 11.8, 0.10), STAIN, 0.7)
    r.light(r.box(0, 0.12, 11.8, 0.18), alpha=0.5)
    r.shade(np.broadcast_to(ramp(r.Y, 0.86, 1.04), (r.ny, r.nx)), SOOT, 0.6)
    r.letters("OXGATE COUNTY COURTHOUSE", 5.9, 0.27, 0.48, "#6d5a40", thick=0.22, thin=0.14, gap=0.24, squeeze=0.78)
    for _ in range(12):
        r.drip(r.rng.uniform(0.2, 11.6), 1.04, r.rng.uniform(0.3, 0.8), 0.07, STAIN, 0.35)
    return r


def pediment(sheet):
    """The gable of a portico, carved: scales between two swags in a sunk field."""
    r = sheet.place(400, 76, 12.4, 2.35, name="gable over the porch")
    r.fill(LIGHT)
    r.mottle(1.5, 0.6, 0.05)
    field = r.poly([(1.75, 0.26), (10.65, 0.26), (6.2, 1.94)])
    r.fill(mix(LIME, STAIN, 0.38), field)
    r.shade(field * (1 - r.poly([(2.5, 0.10), (9.9, 0.10), (6.2, 1.62)])), SOOT, 0.45)
    for s in (-1, 1):
        r.fill(DEEP, r.line(6.2 + s * 6.2, -0.10, 6.2, 2.24, 0.05, 0.03), 0.7)
        r.fill(LIGHT, r.line(6.2, 0.62 + 0.36, 6.2 + s * 1.05, 0.98, 0.10, 0.02))
        r.fill(LIGHT, r.oval(6.2 + s * 1.05, 0.52, 0.40, 0.13, 0.12))
        for d in (-0.32, 0.32):
            r.fill(LIGHT, r.line(6.2 + s * 1.05, 0.98, 6.2 + s * 1.05 + d, 0.56, 0.04, 0.02), 0.9)
        for i in range(6):                                                       # swag
            t = i / 5
            r.fill(mix(LIGHT, LIME, 0.3), r.oval(6.2 + s * (1.9 + 1.7 * t), 0.72 - 0.20 * math.sin(math.pi * t) - 0.20 * t, 0.20, 0.13, 0.25))
    r.fill(LIGHT, r.box(6.12, 0.34, 6.28, 1.42))
    r.fill(LIGHT, r.oval(6.2, 1.50, 0.16, 0.16, 0.15))
    r.fill(LIGHT, r.box(5.75, 0.26, 6.65, 0.40))
    for _ in range(8):
        r.drip(r.rng.uniform(3, 9.4), 0.3, 0.28, 0.08, STAIN, 0.5)
    r.shade(np.broadcast_to(1 - ramp(r.Y, 0, 0.12), (r.ny, r.nx)), STAIN, 0.5)
    return r


def clock_stage(sheet):
    r = sheet.place(232, 142, 8.2, 5.0, name="clock")
    ashlar(r)
    for x0, x1 in ((0, 0.82), (7.38, 8.2)):
        r.fill(LIGHT, r.box(x0, 0, x1, 5.0))
        for x in np.arange(x0 + 0.17, x1 - 0.05, 0.24):
            r.shade(r.box(x, 0.4, x + 0.09, 4.6, 0.02), STAIN, 0.75)
    r.shade(r.box(0.82, 0, 1.0, 5.0) + r.box(7.2, 0, 7.38, 5.0), SOOT, 0.45)
    c, y = 4.1, 2.55
    r.shade(r.oval(c + 0.10, y - 0.14, 2.02, 2.02, 0.08), SOOT, 0.6)
    r.fill(LIGHT, r.oval(c, y, 1.95, 1.95, 0.01))
    r.fill(BRONZE, r.oval(c, y, 1.72, 1.72, 0.01))
    r.fill(GOLD, r.oval(c, y, 1.64, 1.64, 0.01))
    r.fill("#f4ead0", r.oval(c, y, 1.55, 1.55, 0.01))
    r.shade(r.oval(c, y, 1.55, 1.55) * ramp(np.sqrt((r.X - c) ** 2 + (r.Y - y) ** 2), 0.9, 1.6), "#b49a68", 0.5)
    for i in range(12):
        a = math.tau * i / 12
        d = 0.98 if i % 3 == 0 else 1.14
        r.fill(NIGHT, r.line(c + math.sin(a) * d, y + math.cos(a) * d, c + math.sin(a) * 1.40, y + math.cos(a) * 1.40, 0.17 if i % 3 == 0 else 0.09, 0.02))
    for a, long, wide in ((math.tau * (10 + 1 / 6) / 12, 0.86, 0.20), (math.tau / 6, 1.24, 0.13)):                  # ten past ten, as today
        r.fill(NIGHT, r.line(c - math.sin(a) * 0.22, y - math.cos(a) * 0.22, c + math.sin(a) * long, y + math.cos(a) * long, wide, 0.02))
    r.fill(GOLD, r.oval(c, y, 0.14, 0.14, 0.1))
    r.drip(c - 0.5, 0.75, 0.75, 0.16, STAIN, 0.6)
    r.drip(c + 0.9, 0.95, 0.9, 0.12, STAIN, 0.5)
    op.weather(r, top=0.45, foot=0.25, runs=4)
    return r


def drum(sheet):
    r = sheet.place(208, 118, 9.6, 5.4, name="tower under the clock")
    ashlar(r)
    for x0, x1 in ((0, 1.0), (8.6, 9.6)):
        for i in range(9):
            r.fill(mix(LIGHT, LIME, 0.3 + 0.3 * float(r.rng.random())), r.box(x0, i * 0.6 + 0.03, x1, i * 0.6 + 0.57))
            r.raised(x0, i * 0.6 + 0.03, x1, i * 0.6 + 0.57, 0.05, a=0.45)
    r.fill(LIGHT, r.box(3.45, 1.35, 6.15, 4.45))
    r.raised(3.45, 1.35, 6.15, 4.45, 0.08)
    r.fill(NIGHT, r.box(3.70, 1.60, 5.90, 4.20))
    f = ((r.Y - 1.60) / 0.325) % 1.0
    r.fill(mix(BRONZE, "#b0a080", 0.35), r.box(3.75, 1.60, 5.85, 4.20) * ramp(f, 0.25, 0.75))
    r.fill(LIGHT, r.box(4.74, 1.6, 4.86, 4.2))
    for x in (4.0, 4.9, 5.6):
        r.drip(x, 1.35, 1.2, 0.12, STAIN, 0.6)
    op.weather(r, top=0.45, foot=0.25, runs=4)
    return r


def shaft(sheet):
    """All round one column, 13 m of it."""
    r = sheet.place(64, 288, 2.4, 13.0, name="column all the way round")
    r.fill(LIGHT)
    f = (r.X / 0.30) % 1.0                                                       # a flute a face
    r.shade(np.broadcast_to(1 - ramp(np.abs(f - 0.5), 0.10, 0.34), (r.ny, r.nx)), "#8f7d62", 0.62)
    r.light(np.broadcast_to(ramp(f, 0.72, 0.80) * (1 - ramp(f, 0.9, 1.0)), (r.ny, r.nx)), alpha=0.4)
    r.mottle(0.6, 1.6, 0.07)
    for y in (3.3, 6.6, 9.9):
        r.shade(r.box(0, y - 0.03, 2.4, y + 0.03), STAIN, 0.6)
    r.fill(LIGHT, r.box(0, 0, 2.4, 0.22))
    r.shade(r.box(0, 0.16, 2.4, 0.26), STAIN, 0.6)
    r.shade(np.broadcast_to(1 - ramp(r.Y, 0.0, 1.6), (r.ny, r.nx)) * (0.4 + 0.6 * r.noise(0.4, 0.4)), SOOT, 0.5)
    r.shade(np.broadcast_to(ramp(r.Y, 12.0, 13.0), (r.ny, r.nx)), SOOT, 0.55)
    return r


def flat(r, m):
    """A mask that varies only one way, over the whole piece."""
    return np.broadcast_to(m, (r.ny, r.nx))


def small_pieces(sheet):
    p = {}
    r = p["cap"] = sheet.place(40, 20, 1.0, 0.46, name="top of a column")
    r.fill(LIGHT)
    r.shade(r.box(0, 0, 1, 0.10), SOOT, 0.6)
    for x in (0.18, 0.82):
        r.shade(r.oval(x, 0.20, 0.17, 0.16, 0.1), STAIN, 0.7)
        r.fill(LIGHT, r.oval(x, 0.20, 0.10, 0.10, 0.2))
    r.light(r.box(0, 0.36, 1, 0.46), alpha=0.5)
    r = p["base"] = sheet.place(40, 20, 1.0, 0.46, name="foot of a column")
    r.fill(LIGHT)
    r.mottle(0.4, 0.3, 0.08)
    r.shade(flat(r, 1 - ramp(r.Y, 0, 0.3)), SOOT, 0.5)
    r = p["riser"] = sheet.place(264, 8, 8.4, 0.18, name="step front")
    r.fill(mix(LIGHT, STAIN, 0.25))
    r.mottle(0.7, 0.15, 0.10)
    r.light(r.box(0, 0.13, 8.4, 0.18), alpha=0.4)
    r = p["tread"] = sheet.place(264, 12, 8.4, 0.30, name="step top")
    r.fill(LIGHT)
    r.mottle(0.7, 0.3, 0.08)
    r.shade(r.oval(4.2, 0.15, 2.6, 0.5, 0.6), "#c0ae8e", 0.45)                      # worn hollow and grey down the middle
    for x in (2.1, 4.2, 6.3):
        r.shade(r.box(x - 0.02, 0, x + 0.02, 0.3), STAIN, 0.7)
    r = p["pave"] = sheet.place(256, 32, 11.6, 1.45, name="porch floor")
    r.blocks(mix(LIGHT, LIME, 0.5), 1.45, 0.725, 0.04, DEEP, vary=0.04)
    r.mottle(1.0, 0.8, 0.08)
    r = p["cheek"] = sheet.place(60, 48, 1.8, 1.44, name="wall beside the steps")
    rustic(r)
    r.fill(LIGHT, r.box(0, 1.26, 1.8, 1.44))
    r.shade(r.box(0, 1.14, 1.8, 1.26), SOOT, 0.6)
    op.weather(r, top=0.0, foot=0.45, runs=2)
    r = p["globe"] = sheet.place(24, 24, 0.4, 0.4, name="lamp")
    r.fill("#f7e7b8")
    r.shade(1 - r.oval(0.2, 0.22, 0.17, 0.17, 0.35), "#a8854a", 0.7)
    r = p["post"] = sheet.place(16, 32, 0.14, 0.9, name="lamp post")
    r.fill(BRONZE)
    r.light(r.box(0.03, 0, 0.06, 0.9), "#8fb8a0", 0.35)
    r = p["copper"] = sheet.place(160, 120, 6.0, 4.6, name="dome unrolled")
    r.fill(COPPER)
    r.mottle(0.9, 1.6, 0.16)
    f = (r.X / 0.5) % 1.0
    r.light(flat(r, ramp(f, 0.78, 0.86) * (1 - ramp(f, 0.94, 1.0))), "#e6fff0", 0.40)
    r.shade(flat(r, 1 - ramp(f, 0.0, 0.20)), "#24483c", 0.60)
    for _ in range(16):
        r.drip(r.rng.uniform(0.1, 5.9), r.rng.uniform(1.5, 4.6), r.rng.uniform(0.8, 2.4), 0.16, "#2f4a3c", 0.5)
    r.fill("#7a5a3a", ramp(r.noise(0.7, 0.8), 0.68, 0.90), 0.45)
    r = p["finial"] = sheet.place(24, 48, 0.66, 1.5, name="point on the tower corner")
    r.fill(LIGHT)
    r.fill(COPPER, r.box(0, 0.62, 0.66, 1.5))
    r.shade(r.box(0, 0.50, 0.66, 0.62) + r.box(0, 0, 0.66, 0.08), SOOT, 0.6)
    r = p["brass"] = sheet.place(32, 24, 1.0, 1.0, name="bell")
    r.fill(GOLD)
    r.light(r.box(0.25, 0, 0.45, 1.0, 0.08), "#fff0b8", 0.55)
    r.shade(flat(r, 1 - ramp(r.Y, 0.0, 0.5)), "#5a3a18", 0.6)
    r = p["plain"] = sheet.place(48, 32, 3.0, 2.0, name="plain stone")
    r.fill(LIGHT)
    r.mottle(0.8, 0.8, 0.07)
    r = p["shade"] = sheet.place(48, 32, 3.0, 2.0, name="undersides")
    r.fill(mix(LIME, STAIN, 0.30))
    r.mottle(0.8, 0.8, 0.07)
    return p


def strips(sheet):
    p = {}
    r = p["plinth"] = sheet.place(1024, 42, 33.0, 1.28, wrap=True, name="foot of the walls")
    r.blocks(mix(LIME, STAIN, 0.28), 1.65, 0.64, 0.07, "#7d6c52", vary=0.05, lip=0.07)
    r.mottle(1.2, 0.6, 0.12)
    r.shade((1 - ramp(r.Y, 0.0, 0.8)) * (0.5 + 0.6 * r.noise(0.6, 0.3)), SOOT, 0.55)
    r.fill("#6c7448", ramp(r.noise(0.6, 0.3), 0.66, 0.86) * (1 - ramp(r.Y, 0.2, 0.7)), 0.4)
    r = p["dentil"] = sheet.place(1024, 24, 20.0, 0.38, wrap=True, name="cornice teeth")
    r.fill(LIGHT)
    f = (r.X / 0.4) % 1.0
    r.shade((1 - ramp(np.abs(f - 0.5), 0.14, 0.24)) * (r.Y < 0.26), "#6a573c", 0.75)
    r.shade(flat(r, ramp(r.Y, 0.20, 0.38)), SOOT, 0.45)
    r.mottle(1.3, 0.4, 0.06)
    r = p["corona"] = sheet.place(1024, 24, 24.0, 0.40, wrap=True, name="mouldings and ledges")
    r.fill(LIGHT)
    r.light(r.box(0, 0.26, 24, 0.40), alpha=0.45)
    r.shade(r.box(0, 0.0, 24, 0.09), STAIN, 0.65)
    r.mottle(1.6, 0.4, 0.06)
    for _ in range(40):
        r.drip(r.rng.uniform(0.2, 23.8), 0.40, r.rng.uniform(0.15, 0.4), r.rng.uniform(0.06, 0.16), STAIN, r.rng.uniform(0.25, 0.6))
    r = p["rail"] = sheet.place(1024, 36, 28.0, 0.99, wrap=True, name="stone railing round the roof")
    r.fill("#5b4d3b")                                                            # painted, since nobody can reach through it
    f = (r.X / 0.35) % 1.0
    body = 0.20 + 0.12 * np.sin(np.clip((r.Y - 0.18) / 0.58, 0, 1) * math.pi) ** 2 * (r.Y < 0.55)
    r.fill(LIGHT, 1 - ramp(np.abs(f - 0.5) - body, -0.06, 0.06))
    r.shade(flat(r, ramp(f, 0.5, 0.85)), STAIN, 0.5)
    r.fill(LIGHT, r.box(0, 0, 28, 0.17) + r.box(0, 0.78, 28, 0.99))
    r.shade(r.box(0, 0.70, 28, 0.79), SOOT, 0.6)
    r.light(r.box(0, 0.90, 28, 0.99), alpha=0.5)
    for x in np.arange(0, 28, 2.8):
        r.fill(LIGHT, r.box(x, 0, x + 0.50, 0.99))
        r.raised(x + 0.06, 0.2, x + 0.44, 0.76, 0.04, sunk=True)
    r.mottle(1.4, 0.7, 0.07)
    r = p["slate"] = sheet.place(1024, 120, 40.0, 4.85, wrap=True, name="roof slates")
    op.shingles(r, SLATE, row=0.29, tab=0.50)
    for _ in range(22):
        r.drip(r.rng.uniform(0.5, 39.5), r.rng.uniform(2, 4.8), r.rng.uniform(1.0, 2.6), r.rng.uniform(0.1, 0.3), "#8d9a84", 0.3)
    return p


def inside_pieces(sheet):
    p = {}
    H = CE - FL
    r = p["hall"] = sheet.place(136, 140, BAY, H, name="hall wall indoors")
    op.plaster(r, PLASTER)
    c = BAY / 2
    r.fill(OAK, r.box(0, 0, BAY, 1.0))
    for i in range(5):
        a = 0.10 + i * 0.86
        r.raised(a, 0.24, a + 0.74, 0.86, 0.045, sunk=True, lit="#b98654", dark="#2e1a0e")
    r.fill("#3c2415", r.box(0, 0, BAY, 0.14))
    r.fill(mix(OAK, "#ffd9a0", 0.3), r.box(0, 0.94, BAY, 1.02))
    x0, x1, y0, y1 = c - 0.825, c + 0.825, 1.04, 3.64
    r.fill(OAK, r.box(x0 - 0.16, y0 - 0.06, x1 + 0.16, y1 + 0.18))
    r.raised(x0 - 0.16, y0 - 0.06, x1 + 0.16, y1 + 0.18, 0.05, lit="#c2905c", dark="#2e1a0e")
    m = r.box(x0, y0, x1, y1)
    r.fill("#cfe0de", m)
    r.fill("#f3ecd2", m * (1 - ramp(r.Y, y0 + 0.9, y1)), 0.8)
    r.fill("#93a389", m * (r.Y < y0 + 0.75 + 0.12 * np.sin(r.X * 5) + 0.07 * np.sin(r.X * 11)), 0.85)
    r.fill("#dcc68e", r.box(x0, y1 - 0.55, x1, y1))
    r.fill("#a98d56", r.box(x0, y1 - 0.60, x1, y1 - 0.55))
    r.fill(OAK, r.box(c - 0.035, y0, c + 0.035, y1) + r.box(x0, 2.30, x1, 2.38))
    r.fill("#b9ad92", r.box(c - 0.7, 0.10, c + 0.7, 0.82))                           # a radiator under the window
    g = ((r.X - c) / 0.175) % 1.0
    r.shade(r.box(c - 0.7, 0.10, c + 0.7, 0.82) * (1 - ramp(np.abs(g - 0.5), 0.15, 0.4)), "#5a4c38", 0.75)
    r.fill(mix(PLASTER, "#ffffff", 0.35), r.box(0, H - 0.34, BAY, H))
    r.shade(r.box(0, H - 0.40, BAY, H - 0.34), STAIN, 0.6)
    r.shade(flat(r, ramp(r.Y, H - 0.10, H)), STAIN, 0.4)
    r = p["over"] = sheet.place(88, 46, 2.8, CE - 4.28, name="over a door indoors")
    op.plaster(r, PLASTER)
    r.fill(OAK, r.box(0, 0, 2.8, 1.12))
    for i in range(5):
        r.fill("#d6e4dc", r.box(0.08 + i * 0.54, 0.34, 0.56 + i * 0.54, 1.02))
    r.letters("WAY OUT", 1.4, 0.07, 0.20, GOLD, thick=0.2, thin=0.14, serif=False)
    r.fill(mix(PLASTER, "#ffffff", 0.35), r.box(0, 1.12, 2.8, 1.44))
    r = p["marble"] = sheet.place(136, 124, 6.0, 5.5, name="office floor")
    r.fill("#dcd2ba")
    u, v = r.X / 1.0, r.Y / (5.5 / 6)
    r.fill("#c6b999", ((np.floor(u) + np.floor(v)) % 2).astype(np.float32), 0.85)
    r.shade(((np.abs(u - np.round(u)) < 0.025) | (np.abs(v - np.round(v)) < 0.025)).astype(np.float32), STAIN, 0.5)
    r.shade(1 - ramp(np.abs(r.noise(1.4, 1.0, 4) - 0.5), 0.0, 0.035), "#a8987a", 0.35)
    r.mottle(2.0, 2.0, 0.06)
    r = p["runner"] = sheet.place(136, 148, 6.0, 6.6, name="hall floor")              # it runs along x
    r.fill("#dcd2ba")
    r.fill(GREEN, r.box(0, 0.62, 6.0, 0.98) + r.box(0, 5.62, 6.0, 5.98))
    r.fill(GOLD, r.box(0, 1.02, 6.0, 1.08) + r.box(0, 5.52, 6.0, 5.58), 0.8)
    for x in (0.0, 2.0, 4.0, 6.0):
        r.fill("#b98f6c", (np.abs(r.X - x) / 0.62 + np.abs(r.Y - 3.3) / 0.62 < 1).astype(np.float32), 0.8)
        r.shade(r.box(x - 0.02, 1.1, x + 0.02, 5.5), STAIN, 0.4)
    r.shade(r.oval(3.0, 3.3, 4.5, 1.3, 0.6), "#c9bb9b", 0.5)                          # where everybody walks
    r.mottle(1.8, 1.8, 0.07)
    r = p["star"] = sheet.place(168, 168, 6.6, 6.6, name="star in the middle of the hall floor")
    r.fill("#dcd2ba")
    r.fill(GREEN, r.oval(3.3, 3.3, 3.05, 3.05, 0.01))
    r.fill(GOLD, r.oval(3.3, 3.3, 2.72, 2.72, 0.01))
    r.fill("#e6dcc4", r.oval(3.3, 3.3, 2.62, 2.62, 0.01))
    for k, (long, col) in enumerate(((1.7, "#b98f6c"), (2.5, GREEN))):
        for i in range(4):
            a = math.tau * i / 4 + (0 if k else math.tau / 8)
            for s, dk in ((-1, 0.0), (1, 0.45)):
                b = a + s * math.tau / 8
                r.fill(mix(col, "#000000", dk), r.poly([(3.3, 3.3), (3.3 + math.sin(b) * 0.62, 3.3 + math.cos(b) * 0.62), (3.3 + math.sin(a) * long, 3.3 + math.cos(a) * long)]))
    r.fill(GOLD, r.oval(3.3, 3.3, 0.36, 0.36, 0.02))
    r.mottle(1.8, 1.8, 0.06)
    r = p["ceiling"] = sheet.place(128, 116, 6.0, 5.5, name="hall ceiling")
    r.fill(PLASTER)
    for i in range(2):
        for j in range(2):
            a, b = 0.35 + i * 3.0, 0.32 + j * 2.75
            r.fill(mix(PLASTER, STAIN, 0.14), r.box(a, b, a + 2.3, b + 2.1))
            r.raised(a, b, a + 2.3, b + 2.1, 0.14, sunk=True, a=0.4)
            r.raised(a + 0.4, b + 0.4, a + 1.9, b + 1.7, 0.07, a=0.3)
    r.mottle(1.6, 1.6, 0.05)
    r = p["pier"] = sheet.place(32, 140, 0.76, H, name="hall pier")
    r.fill(LIGHT)
    r.mottle(0.4, 1.0, 0.06)
    r.raised(0.12, 0.7, 0.64, 3.9, 0.05, sunk=True)
    r.fill(GREEN, r.box(0, 0, 0.76, 0.34))
    r.fill(GOLD, r.box(0, 4.18, 0.76, 4.26) + r.box(0, 0.34, 0.76, 0.39), 0.8)
    r.shade(r.box(0, 4.05, 0.76, 4.18), STAIN, 0.6)
    r = p["counter"] = sheet.place(152, 40, 4.6, 1.08, name="office counter")
    r.fill(OAK)
    r.mottle(1.2, 0.12, 0.16)
    for i in range(4):
        r.raised(0.12 + i * 1.12, 0.22, 1.12 + i * 1.12, 0.88, 0.06, sunk=True, lit="#c08a56", dark="#2a170c")
    r.fill("#3c2415", r.box(0, 0, 4.6, 0.12))
    r.fill(mix(OAK, "#ffd9a0", 0.3), r.box(0, 0.98, 4.6, 1.08))
    r = p["wood"] = sheet.place(96, 32, 3.0, 0.9, name="bench and counter top")
    r.fill(mix(OAK, "#ffd9a0", 0.12))
    r.mottle(0.9, 0.10, 0.20)
    for y in (0.3, 0.6):
        r.shade(r.box(0, y - 0.01, 3.0, y + 0.02), "#2a170c", 0.6)
    r = p["leaf"] = sheet.place(48, 120, 1.22, 3.10, name="front door")
    op.door(r, 0.05, 0.0, 1.17, 3.05, colour=MAHOGANY, lights=False)
    for word in ("CLERK", "DEEDS", "TAXES", "PERMITS"):
        r = p[word] = sheet.place(112, 24, 2.4, 0.50, name=word.lower() + " sign")
        r.fill(NIGHT)
        r.raised(0, 0, 2.4, 0.50, 0.04, lit=GOLD, dark=GOLD, a=1.0)
        r.letters(word, 1.2, 0.12, 0.26, "#f0d58c", thick=0.2, thin=0.14, serif=False, gap=0.3)
    return p


def paint():
    s = Sheet(1024, 1088, ss=4, seed=1897)
    p = {"ground": [ground_bay(s, i) for i in range(3)], "upper": [upper_bay(s, i) for i in range(4)],
         "corner1": quoin(s, 56, 164, 5.0, True), "corner2": quoin(s, 44, 224, CORNICE - F2, False), "door": doorway(s), "frieze": frieze(s),
         "pediment": pediment(s), "clock": clock_stage(s), "drum": drum(s), "shaft": shaft(s)}
    p.update(small_pieces(s))
    p.update(strips(s))
    p.update(inside_pieces(s))
    s.save(PNG)
    return s, p


# ------------------------------------------------------------------ shape
class Side:
    """One of the four sides, turned so that every one is built by the same lines: u runs left to right as it is looked at
    from outside, o runs out from the wall's face."""

    def __init__(self, k, way):
        self.k, self.way = k, way
        self.wide, self.deep = (HX, HZ) if way in "SN" else (HZ, HX)

    def at(self, u, y, o):
        d = self.deep + o
        return {"S": (u, y, d), "N": (-u, y, -d), "E": (d, y, -u), "W": (-d, y, u)}[self.way]

    def quad(self, pts, uv, **kw):
        self.k.quad([self.at(*p) for p in pts], uv, **kw)

    def front(self, u0, u1, y0, y1, o, uv, **kw):
        self.quad([(u0, y0, o), (u1, y0, o), (u1, y1, o), (u0, y1, o)], uv, **kw)

    def back(self, u0, u1, y0, y1, o, uv, **kw):
        self.quad([(u1, y0, o), (u0, y0, o), (u0, y1, o), (u1, y1, o)], uv, **kw)

    def right(self, o0, o1, y0, y1, u, uv, **kw):
        self.quad([(u, y0, o1), (u, y0, o0), (u, y1, o0), (u, y1, o1)], uv, **kw)

    def left(self, o0, o1, y0, y1, u, uv, **kw):
        self.quad([(u, y0, o0), (u, y0, o1), (u, y1, o1), (u, y1, o0)], uv, **kw)

    def top(self, u0, u1, o0, o1, y, uv, **kw):
        self.quad([(u0, y, o1), (u1, y, o1), (u1, y, o0), (u0, y, o0)], uv, **kw)

    def under(self, u0, u1, o0, o1, y, uv, **kw):
        self.quad([(u0, y, o0), (u1, y, o0), (u1, y, o1), (u0, y, o1)], uv, **kw)

    def box(self, u0, u1, y0, y1, o0, o1, uv, faces="FBLRTU", uvs=None, **kw):
        uvs = uvs or {}
        at = {"F": (self.front, (u0, u1, y0, y1, o1)), "B": (self.back, (u0, u1, y0, y1, o0)), "L": (self.left, (o0, o1, y0, y1, u0)),
              "R": (self.right, (o0, o1, y0, y1, u1)), "T": (self.top, (u0, u1, o0, o1, y1)), "U": (self.under, (u0, u1, o0, o1, y0))}
        for f in faces:
            fn, a = at[f]
            fn(*a, uvs.get(f, uv), **kw)


def ring(profile, n, uv_of, quad, cx=0.0, cz=0.0):
    """Turned work: profile [(y, radius), ...] going up, n flat sides. uv_of(side, band) -> uv."""
    for j, ((y0, r0), (y1, r1)) in enumerate(zip(profile, profile[1:])):
        for i in range(n):
            a, b = math.tau * (i - 0.5) / n, math.tau * (i + 0.5) / n
            quad([(cx + math.sin(a) * r0, y0, cz + math.cos(a) * r0), (cx + math.sin(b) * r0, y0, cz + math.cos(b) * r0),
                  (cx + math.sin(b) * r1, y1, cz + math.cos(b) * r1), (cx + math.sin(a) * r1, y1, cz + math.cos(a) * r1)], uv_of(i, j))


def centres(way):
    return (3.6, 7.6, 11.2, 14.8, 18.4) if way in "SN" else (3.4, 7.4, 11.2)


def cuts(way):
    """Where each bay to the right of the door begins and ends; the corner's stones take what is left."""
    return (1.8, 5.6, 9.4, 13.0, 16.6, 20.2) if way in "SN" else (1.8, 5.4, 9.3, 13.2)


def gable(f, half, y0, rise, o0, o1, p):
    r = p["pediment"]

    def spot(u, y):
        return r.uv((u / half + 1) * r.mw / 2, (y - y0) / rise * r.mh, r.mw, r.mh)[:2]
    pts = [(-half, y0), (half, y0), (0, y0 + rise), (-half / 2, y0 + rise / 2)]
    f.k.quad_uv([f.at(u, y, o1) for u, y in pts], [spot(*q) for q in pts])
    f.quad([(half, y0, o0), (-half, y0, o0), (-half / 2, y0 + rise / 2, o0), (0, y0 + rise, o0)], p["shade"].uv())
    slate = p["slate"].uv(0, 0, o1 - o0, 4.85)
    f.quad([(half, y0, o1), (half, y0, o0), (0, y0 + rise, o0), (0, y0 + rise, o1)], slate)
    f.quad([(-half, y0, o0), (-half, y0, o1), (0, y0 + rise, o1), (0, y0 + rise, o0)], slate)


def portico(f, p):
    ns = f.way in "SN"
    half, step_half = (5.80, 4.20) if ns else (5.30, 3.80)
    plain, dim, pl = p["plain"].uv(), p["shade"].uv(), p["plinth"]
    # platform and six steps
    for a, b in ((-half, -step_half), (step_half, half)):
        f.front(a, b, -0.20, F1, 1.40, pl.uv(0, 0, b - a, 1.28))
    f.left(0, 1.40, -0.20, F1, -half, pl.uv(0, 0, 1.4, 1.28))
    f.right(0, 1.40, -0.20, F1, half, pl.uv(0, 0, 1.4, 1.28))
    f.top(-half, half, 0, 1.40, F1 + 0.01, p["pave"].uv(0, 0, 2 * half, 1.45))
    for i in range(6):                                                          # riser, then the tread it leads down to
        y, o = F1 - 0.18 * i, 1.40 + 0.30 * i
        if i:
            f.top(-step_half, step_half, o - 0.30, o, y, p["tread"].uv())
        f.front(-step_half, step_half, y - 0.18, y, o, p["riser"].uv())
    ch = p["cheek"]
    for s in (-1, 1):
        u = s * (4.55 if ns else 4.15)
        f.box(u - 0.35, u + 0.35, -0.10, 1.50, 1.40, 3.20, ch.uv(), "FLRT", uvs={"F": ch.uv(0, 0, 0.7, 1.44), "T": plain})
        f.box(u - 0.06, u + 0.06, 1.50, 2.45, 2.79, 2.91, p["post"].uv(), "FBLR")
        f.box(u - 0.18, u + 0.18, 2.43, 2.79, 2.67, 3.03, p["globe"].uv(), "FBLRT")
    # four columns, 14 m
    sh = p["shaft"]
    for u in ((-4.90, -1.75, 1.75, 4.90) if ns else (-4.40, -1.65, 1.65, 4.40)):
        f.box(u - 0.485, u + 0.485, F1, 1.52, 0.575, 1.545, p["base"].uv(), "FBLRT", uvs={"T": plain})
        f.box(u - 0.50, u + 0.50, 14.44, 14.92, 0.56, 1.56, p["cap"].uv(), "FBLRU", uvs={"U": dim})
        ring([(1.52, 0.42), (14.46, 0.34)], 8, lambda i, j: sh.uv(0.3 * i, 0, 0.3 * (i + 1), 13.0),
             lambda pts, uv: f.quad([(q[0], q[1], q[2]) for q in pts], uv), cx=u, cz=1.06)
    # entablature, its cornice, the gable
    w = half + 0.10
    fr = p["frieze"]
    f.box(-w, w, 14.90, 15.94, -0.2, 1.60, dim, "FLRU", uvs={"F": fr.uv(5.9 - w, 0, 5.9 + w, 1.04), "L": fr.uv(0, 0, 0.9, 1.04), "R": fr.uv(0, 0, 0.9, 1.04)})
    g = half + 0.40
    co = p["corona"]
    f.box(-g, g, 15.90, 16.22, -0.35, 1.85, dim, "FLRU", uvs={"F": co.uv(0, 0, 2 * g, 0.40), "L": co.uv(0, 0, 2.2, 0.40), "R": co.uv(0, 0, 2.2, 0.40)})
    gable(f, g, 16.22, 2.35 if ns else 2.25, -0.35, 1.85, p)


def walls(f, p, rng):
    cs, ct = centres(f.way), cuts(f.way)
    d = p["door"]
    f.front(-1.80, -1.40, F1, 4.28, 0, d.uv(0, 0, 0.40, 3.20))
    f.front(1.40, 1.80, F1, 4.28, 0, d.uv(3.20, 0, 3.60, 3.20))
    f.front(-1.80, 1.80, 4.28, F2, 0, d.uv(0, 3.20, 3.60, 5.0))
    g = u = -1
    for s in (-1, 1):
        for i, c in enumerate(cs):
            a, b = ct[i] - c, ct[i + 1] - c
            if s < 0:
                a, b = -b, -a
            g, u = (g + 1 + int(rng.integers(2))) % 3, (u + 1 + int(rng.integers(3))) % 4          # never the same twice running
            f.front(s * c + a, s * c + b, F1, F2, 0, p["ground"][g].uv(BAY / 2 + a, 0, BAY / 2 + b, 5.0))
            f.front(s * c + a, s * c + b, F2, CORNICE, 0, p["upper"][u].uv(BAY / 2 + a, 0, BAY / 2 + b, CORNICE - F2))
        e, w = ct[-1], f.wide
        for r, y0, y1 in ((p["corner1"], F1, F2), (p["corner2"], F2, CORNICE)):
            uv = r.uv(0, 0, w - e, r.mh)
            if s > 0:
                f.front(e, w, y0, y1, 0, flip(uv))
            else:
                f.front(-w, -e, y0, y1, 0, uv)
    f.front(-1.8, 1.8, F2, CORNICE, 0, p["upper"][3].uv(BAY / 2 - 1.8, 0, BAY / 2 + 1.8, CORNICE - F2))
    # through the wall
    st = p["plain"].uv(0, 0, 0.8, 2.0)
    f.right(-0.5, 0, F1, 4.28, -1.40, st)
    f.left(-0.5, 0, F1, 4.28, 1.40, st)
    f.under(-1.40, 1.40, -0.5, 0, 4.28, p["shade"].uv())
    f.top(-1.40, 1.40, -0.5, 0.0, FL, p["plain"].uv())
    f.front(-1.40, 1.40, F1, FL, 0.0, p["plain"].uv(0, 0, 2.8, 0.1))


def tower(k, p):
    plain, dim, co = p["plain"].uv(), p["shade"].uv(), p["corona"]
    for r, h, y0, y1 in ((p["drum"], 4.80, 20.35, 25.0), (p["clock"], 4.10, 25.30, 30.30)):
        k.box(-h, h, y0, y1, -h, h, r.uv(0, r.mh - (y1 - y0), r.mw, r.mh), "NSEW")
    ledge(k, 5.15, 5.15, 24.94, 25.30, co, dim, plain)
    ledge(k, 4.60, 4.60, 30.27, 30.69, co, dim, plain)
    fi = p["finial"].uv()
    for x in (-3.95, 3.95):
        for z in (-3.95, 3.95):
            ring([(30.69, 0.46), (32.2, 0.02)], 4, lambda i, j: fi, k.quad, cx=x, cz=z)
    k.box(-3.1, 3.1, 30.69, 31.06, -3.1, 3.1, co.uv(0, 0, 6.2, 0.4), "NSEWU", uvs={"U": dim})
    sh = p["shaft"].uv(0, 0, 0.9, 3.4)
    for x in (-2.55, 2.55):
        for z in (-2.55, 2.55):
            k.box(x - 0.29, x + 0.29, 31.06, 34.32, z - 0.29, z + 0.29, sh, "NSEW")
    ledge(k, 3.30, 3.30, 34.29, 34.75, co, dim, plain)
    br = p["brass"]
    k.box(-0.9, 0.9, 34.02, 34.29, -0.1, 0.1, p["post"].uv(), "NS")
    ring([(32.15, 0.95), (33.10, 0.62), (34.05, 0.14)], 8, lambda i, j: br.uv(0.12 * i, 0.5 * j, 0.12 * (i + 1), 0.5 * j + 0.5), k.quad)
    cu = p["copper"]
    ring([(34.75, 3.10), (36.10, 2.72), (37.35, 1.70), (38.45, 0.28)], 12, lambda i, j: cu.uv(0.5 * i, 1.5 * j, 0.5 * (i + 1), 1.5 * j + 1.5), k.quad)
    ring([(38.45, 0.28), (39.85, 0.01)], 4, lambda i, j: br.uv(), k.quad)


def hall(k, p):
    # floor: marble in the four offices, the two ways through, the star where they cross
    ma, ru = p["marble"].uv(), p["runner"].uv()
    x0, z0 = HX - 0.5, HZ - 0.5
    ex, ez = (x0 - 3.3) / 3, (z0 - 3.3) / 2
    k.up(-3.3, 3.3, -3.3, 3.3, FL, p["star"].uv())
    for s in (-1, 1):
        for i in range(3):
            a = s * (3.3 + ex * (i + 0.5))
            k.up(a - ex / 2, a + ex / 2, -3.3, 3.3, FL, ru)
            for t in (-1, 1):
                for j in range(2):
                    b = t * (3.3 + ez * (j + 0.5))
                    k.up(a - ex / 2, a + ex / 2, b - ez / 2, b + ez / 2, FL, ma)
        for j in range(2):
            b = s * (3.3 + ez * (j + 0.5))
            k.quad([(3.3, FL, b + ez / 2), (3.3, FL, b - ez / 2), (-3.3, FL, b - ez / 2), (-3.3, FL, b + ez / 2)], ru)
    ce = p["ceiling"].uv()
    xs = [-x0 + ex * i for i in range(4)] + [3.3 + ex * i for i in range(4)]
    zs = [-z0 + ez * i for i in range(3)] + [3.3 + ez * i for i in range(3)]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            k.down(a, b, c, d, CE, ce)
    # walls
    ha, H = p["hall"], CE - FL
    le = p["leaf"].uv()
    for way in "SNEW":
        f = Side(k, way)
        cs, ct = centres(way), cuts(way)
        edge = f.wide - 0.5
        for s in (-1, 1):
            f.back(*sorted((s * 1.40, s * 1.80)), FL, CE, -0.5, ha.uv(0.1, 0, 0.5, H))
            for i, c in enumerate(cs):
                a, b = ct[i] - c, ct[i + 1] - c
                if s < 0:
                    a, b = -b, -a
                f.back(s * c + a, s * c + b, FL, CE, -0.5, ha.uv(BAY / 2 - b, 0, BAY / 2 - a, H))
            f.back(*sorted((s * ct[-1], s * edge)), FL, CE, -0.5, ha.uv(0.0, 0, edge - ct[-1], H))
            f.box(s * 1.32 - 0.04, s * 1.32 + 0.04, FL + 0.01, 4.20, -1.75, -0.53, p["wood"].uv(0, 0, 0.1, 0.9), "FBLR", uvs={"L": le, "R": flip(le)})
        f.back(-1.40, 1.40, 4.28, CE, -0.5, p["over"].uv())
    # piers, counters with the offices' names, benches
    pi = p["pier"].uv()
    for x, h in ((-12.0, 0.32), (-3.8, 0.38), (3.8, 0.38), (12.0, 0.32)):
        for z in (-3.8, 3.8):
            k.box(x - h, x + h, FL, CE, z - h, z + h, pi, "NSEW")
    co, wo = p["counter"].uv(), p["wood"].uv()
    names = iter(("CLERK", "DEEDS", "TAXES", "PERMITS"))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 11.5, sz * 6.8
            for a, b in ((x - 4.6, x), (x, x + 4.6)):
                k.south(a, b, FL, 2.16, z + 0.45, co)
                k.north(a, b, FL, 2.16, z - 0.45, co)
            k.box(x - 4.6, x + 4.6, FL, 2.16, z - 0.45, z + 0.45, p["counter"].uv(0, 0, 0.9, 1.08), "EWU", uvs={"U": wo})
            word = p[next(names)].uv()                                            # on the counter's front, to be read from the hall
            if sz > 0:
                k.plate("north", x - 1.2, x + 1.2, 1.42, 1.92, z - 0.45, word)
            else:
                k.plate("south", x - 1.2, x + 1.2, 1.42, 1.92, z + 0.45, word)
            bx, bz = sx * 16.5, sz * 3.10
            k.box(bx - 1.5, bx + 1.5, FL, 1.60, bz - 0.28, bz + 0.28, p["wood"].uv(0, 0, 3.0, 0.5), "NSEWU", uvs={"U": wo})
            c = sz * 3.34
            k.box(bx - 1.5, bx + 1.5, 1.60, 1.99, c - 0.05, c + 0.05, p["wood"].uv(0, 0, 3.0, 0.5), "NSEWU")


def shape(s, p):
    k = Skin(s)
    rng = np.random.default_rng(18)
    pl, plain, dim = p["plinth"], p["plain"].uv(), p["shade"].uv()
    for way in "SNEW":
        f = Side(k, way)
        half = 5.80 if way in "SN" else 5.30
        w = f.wide + 0.20
        for a, b in ((-w, -half), (half, w)):                                   # the plinth, either side of the stairs
            f.front(a, b, -0.20, F1, 0.20, pl.uv(a + 40, 0, b + 40, 1.28))
            f.top(a, b, 0.0, 0.20, F1, plain)
        walls(f, p, rng)
        portico(f, p)
    ledge(k, HX + 0.24, HZ + 0.24, 5.93, 6.23, p["corona"], dim, plain)
    ledge(k, HX + 0.50, HZ + 0.50, CORNICE, 15.68, p["dentil"], dim)
    ledge(k, HX + 0.75, HZ + 0.75, 15.66, 16.04, p["corona"], dim, plain)
    ra = p["rail"]
    for way in "SNEW":
        f = Side(k, way)
        w = f.wide
        f.front(-w - 0.1, w + 0.1, 16.04, 17.03, 0.10, ra.uv(0, 0, 2 * w + 0.2, 0.99))
        f.back(-w + 0.44, w - 0.44, 16.04, 17.03, -0.44, ra.uv(0, 0, 2 * w - 0.88, 0.99))
        f.top(-w - 0.1, w + 0.1, -0.44, 0.10, 17.03, plain)
    # hipped roof and the flat it carries round the tower
    a, b, c, d, y0, y1 = 21.4, 14.4, 8.0, 5.8, 16.10, 20.40
    for i, pts in enumerate(([(-a, y0, b), (a, y0, b), (c, y1, d), (-c, y1, d)], [(a, y0, -b), (-a, y0, -b), (-c, y1, -d), (c, y1, -d)],
                             [(a, y0, b), (a, y0, -b), (c, y1, -d), (c, y1, d)], [(-a, y0, -b), (-a, y0, b), (-c, y1, d), (-c, y1, -d)])):
        k.strip(pts, p["slate"], role="painted", slide=7.5, start=3.0 * i)
    k.up(-c, c, -d, d, y1, p["slate"].uv(0, 0, 16, 4.85))
    tower(k, p)
    k.start_inside()
    hall(k, p)
    return k


def inside(q):
    """The hall: daylight from both ends of every way through, dimmer in the middle."""
    x, y, z = q
    if abs(x) < 21.32 and abs(z) < 14.32 and 1.0 < y < 5.8:
        return 1.02 + 0.12 * max(abs(x) / 21.3, abs(z) / 14.3)
    return None


def air(q, n):
    """The stone pales as it climbs out of the street's soot."""
    if inside(q) is not None:
        return (1, 1, 1)
    t = float(ramp(np.float32(q[1]), 3.0, 26.0))
    return (0.94 + 0.06 * t, 0.92 + 0.08 * t, 0.89 + 0.11 * t)


def far(k, p):
    """From across town: the near one's own faces, taken square on, on a few plain shapes."""
    small = k.sheet.small()
    ppm, high, base = 6.0, 39.9, 20.0
    sheet = Sheet(512, 256, ss=1)
    pic = {}
    for side, half in (("S", 22.4), ("E", 15.4)):
        w, h = int(2 * half * ppm), int(high * ppm)
        a = op.elevation(k, small, side, w / ppm / 2, h / ppm, ppm, w, h)
        low = int(18.7 * ppm)                                                    # the block below, the tower above, each its own piece
        r = pic[side] = sheet.place(w, low, w / ppm, low / ppm, name="long side" if side == "S" else "short side")
        r.px[:] = a[h - low:]
        op.far_lamps(r, k, side, w / ppm / 2, h / ppm, ppm, w, h, (0, h - low))
        if side == "S":
            tw, th = int(10.4 * ppm), h - int(base * ppm)
            r = pic["tower"] = sheet.place(tw, th, tw / ppm, th / ppm, name="tower")
            r.px[:] = a[:th, w // 2 - tw // 2:w // 2 - tw // 2 + tw]
            op.far_lamps(r, k, side, w / ppm / 2, h / ppm, ppm, w, h, (w // 2 - tw // 2, 0))
    ro, cu = sheet.place(48, 48, 20, 10, name="roof"), sheet.place(24, 24, 1, 1, name="dome")
    for r, src, wide in ((ro, p["slate"], 400), (cu, p["copper"], 160)):
        x, y, _, h = src.rect
        cut = small[y:y + h, x:x + wide]
        ys, xs = np.linspace(0, h, r.h + 1).astype(int), np.linspace(0, wide, r.w + 1).astype(int)
        for i in range(r.h):
            for j in range(r.w):
                r.px[i, j] = cut[ys[i]:ys[i + 1], xs[j]:xs[j + 1]].mean(axis=(0, 1))
    png = PNG.replace("_sheet", "_far_sheet")
    sheet.save(png)
    m = Skin(sheet)
    roof, t = ro.uv(), pic["tower"]
    for way in "SNEW":
        f = Side(m, way)
        ns = way in "SN"
        r = pic["S" if ns else "E"]
        w, g, rise = f.wide + 0.4, 6.2 if ns else 5.7, 2.35 if ns else 2.25

        def uv(a, b, y0, y1):
            q = (f.wide - 0.05) / w                                              # keep to the stone: past its corner there is only backing
            return r.uv(a * q + r.mw / 2, y0, b * q + r.mw / 2, y1)
        for a, b in ((-w, -g), (g, w)):
            f.front(a, b, 0, 17.03, 0.4, uv(a, b, 0, 17.03))
        f.front(-g, g, 0, 16.2, 1.6, uv(-g, g, 0, 16.2))                          # the portico, its columns painted on
        f.right(0.4, 1.6, 0, 16.2, g, uv(g - 1.4, g - 0.4, 0, 16.2))
        f.left(0.4, 1.6, 0, 16.2, -g, uv(-g + 0.4, -g + 1.4, 0, 16.2))
        pts = [(-g, 16.2), (g, 16.2), (0, 16.2 + rise), (-g / 2, 16.2 + rise / 2)]
        m.quad_uv([f.at(u, y, 1.6) for u, y in pts], [uv(u, r.mw, y, r.mh)[:2] for u, y in pts])
        f.quad([(g, 16.2, 1.6), (g, 16.2, -1.5), (0, 16.2 + rise, -1.5), (0, 16.2 + rise, 1.6)], roof)
        f.quad([(-g, 16.2, -1.5), (-g, 16.2, 1.6), (0, 16.2 + rise, 1.6), (0, 16.2 + rise, -1.5)], roof)
        top, o = (8.0, 5.8 - f.deep) if ns else (5.8, 8.0 - f.deep)
        f.quad([(-w, 17.03, 0.4), (w, 17.03, 0.4), (top, 20.4, o), (-top, 20.4, o)], roof)
    m.up(-8, 8, -5.8, 5.8, 20.4, roof)
    for h, y0, y1 in ((4.9, 20.4, 25.3), (4.3, 25.3, 30.69), (2.95, 30.69, 34.75)):
        m.box(-h, h, y0, y1, -h, h, t.uv(t.mw / 2 - h, y0 - base, t.mw / 2 + h, y1 - base), "NSEW" + ("U" if h > 3 else ""), uvs={"U": roof})
    ring([(34.75, 3.2), (36.9, 2.3), (39.6, 0.02)], 6, lambda i, j: cu.uv(), m.quad)
    m.colours = [[np.ones(3)] * 4 for _ in m.quads]
    oc.reset()
    m.make(NAME + "_far", png)
    export_painted(NAME + "_far", os.path.dirname(HERE), "The painted courthouse from far off: the near model's own faces, taken square on, on plain "
                   "shapes. No solid shape.")


def build():
    import oxgate_courthouse as today
    solid = borrow_solid(today, NAME)
    s, p = paint()
    k = shape(s, p)
    k.bake(strength=0.55, inside=inside, tint_at=air, inset=1.0)
    k.make(NAME, PNG, part="outside")
    k.make("hall", PNG, part="inside")
    solid.name = "solid-colonly"
    export_painted(NAME, os.path.dirname(HERE), "The painted twin of oxgate_courthouse. One material, one 1024 x %d image painted by this script, shade "
                   "baked in the corner colours. Same solid shape as today's model. The hall is a part of its own, `hall`, to be hidden by distance." % s.h)
    print("OC_BUILD   of which outside %d, hall %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
    far(k, p)


if __name__ == "__main__":
    build()
