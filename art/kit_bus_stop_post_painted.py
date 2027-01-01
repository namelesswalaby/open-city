"""The painted side-street bus stop: today's `kit_bus_stop_post` (post and sign, slatted bench, litter bin; 3.01 x 0.56 x 2.84 m)
in 60 triangles. The sign, timetable, slats and bin lid are paint. No solid shape, as today.

Run with:  python3 art/build.py kit_bus_stop_post_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN

ROOT = os.path.dirname(HERE)
NAME = "kit_bus_stop_post_painted"
PX, BX, TX = -1.15, 0.10, 1.30
FRAME = "#2b3238"


def wood(r):
    r.fill("#99703f")
    r.mottle(0.6, 0.04, 0.18)
    r.shade(r.noise(0.3, 0.1, 2) ** 2, STAIN, 0.45)


def brackets(r, over=0.14):
    """The two iron frames, and their bolts."""
    for a in (-0.66, 0.66):
        x = r.mw / 2 + a
        r.fill(FRAME, r.box(x - 0.04, 0, x + 0.04, r.mh))
        r.fill("#7b838a", r.oval(x, over, 0.012, 0.012))


def paint(png):
    s = op.Sheet(256, 384, seed=4501)
    p = {}
    r = p["post"] = s.place(12, 196, 0.08, 2.80, name="post")
    r.fill("#8b939a")
    r.mottle(0.05, 0.4, 0.14)
    r.light(r.box(0.012, 0, 0.030, 2.8), "#ffffff", 0.3)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.5), SOOT, 0.6)
    r.drip(0.04, 2.1, 0.8, 0.03, RUST, 0.6)
    r = p["sign"] = s.place(87, 108, 0.58, 0.72, name="sign")
    r.fill("#275c8f")
    r.raised(0, 0, r.mw, r.mh, 0.02)
    r.fill("#f2ece0", r.box(0.05, 0.08, 0.53, 0.60))
    r.fill("#f2ece0", r.oval(0.29, 0.66, 0.035, 0.035))
    for y, w in ((0.50, 0.34), (0.38, 0.26), (0.29, 0.30), (0.20, 0.22)):   # the route's lines, too far off to read
        r.fill("#31414f", r.box(0.10, y, 0.10 + w, y + (0.06 if y > 0.45 else 0.028)))
    r.shade(r.noise(0.2, 0.2, 2) ** 2, STAIN, 0.3)
    r = p["times"] = s.place(39, 57, 0.26, 0.38, name="timetable")
    r.fill(FRAME)
    r.fill("#ece5d4", r.box(0.03, 0.04, 0.23, 0.34))
    r.fill("#275c8f", r.box(0.03, 0.29, 0.23, 0.34))
    for i in range(7):
        y = 0.07 + i * 0.03
        r.fill("#6a6a64", r.box(0.05, y, 0.11, y + 0.01))
        r.fill("#6a6a64", r.box(0.13, y, 0.21, y + 0.01))
    r = p["seat"] = s.place(160, 42, 1.60, 0.42, name="seat slats")
    wood(r)
    r.shade(r.box(0, 0.16, r.mw, 0.26), NIGHT, 0.9)
    brackets(r, 0.08)
    r.shade(r.box(0, 0.16, r.mw, 0.26), NIGHT, 0.7)
    r = p["edge"] = s.place(160, 8, 1.60, 0.06, name="seat edge")
    wood(r)
    brackets(r, 0.03)
    r = p["back"] = s.place(160, 40, 1.60, 0.40, name="backrest")
    wood(r)
    for y0, y1 in ((0.0, 0.095), (0.225, 0.275)):                       # the gaps under and between the slats
        r.shade(r.box(0, y0, r.mw, y1), NIGHT, 0.85)
    brackets(r, 0.16)
    r = p["leg"] = s.place(56, 48, 0.56, 0.48, name="leg frame")
    r.fill(FRAME)
    r.shade(r.box(0.09, 0.0, 0.47, 0.36), NIGHT, 0.75)
    r.light(r.box(0, 0.44, r.mw, 0.48), "#cfd6dc", 0.2)
    r = p["iron"] = s.place(12, 12, 0.08, 0.08, name="iron")
    r.fill(FRAME)
    r = p["bin"] = s.place(52, 100, 0.52, 1.01, name="litter bin")
    r.fill("#31604a")
    r.mottle(0.2, 0.5, 0.12)
    for i in range(1, 6):
        r.shade(r.box(i * 0.087 - 0.008, 0.06, i * 0.087 + 0.008, 0.86), NIGHT, 0.5)
    r.fill("#1f2428", r.box(0, 0.91, r.mw, 1.01))
    r.light(r.box(0, 0.985, r.mw, 1.01), "#cfd6dc", 0.25)
    r.shade(r.box(0, 0.86, r.mw, 0.91), NIGHT, 0.6)
    r.fill("#1f2428", r.box(0, 0, r.mw, 0.05))
    r.drip(0.34, 0.90, 0.5, 0.04, "#8a7a55", 0.7)
    r = p["lid"] = s.place(40, 40, 0.54, 0.54, name="bin lid")
    r.fill("#24292d")
    r.fill("#08090a", r.oval(0.27, 0.30, 0.15, 0.12))
    r = p["hood"] = s.place(50, 16, 0.50, 0.16, name="bin hood")
    r.fill("#1f2428")
    r.light(r.box(0, 0.135, r.mw, 0.16), "#cfd6dc", 0.25)
    s.save(png)
    return s, p


def both(k, x0, x1, y0, y1, front, back, uv):
    """A card seen from either side."""
    k.south(x0, x1, y0, y1, front, uv)
    k.north(x0, x1, y0, y1, back, uv)


def build():
    oc.reset()
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    s, p = paint(png)
    k = op.Skin(s)
    k.box(PX - 0.04, PX + 0.04, 0.0, 2.80, -0.04, 0.04, p["post"].uv(), "SNEW")
    both(k, PX - 0.29, PX + 0.29, 2.12, 2.84, 0.045, -0.045, p["sign"].uv())
    k.south(PX - 0.13, PX + 0.13, 1.26, 1.64, 0.11, p["times"].uv())
    k.north(PX - 0.13, PX + 0.13, 1.26, 1.64, 0.041, p["iron"].uv())
    a, b = BX - 0.80, BX + 0.80
    k.up(a, b, -0.21, 0.21, 0.49, p["seat"].uv())
    k.down(a, b, -0.21, 0.21, 0.43, p["iron"].uv())
    both(k, a, b, 0.43, 0.49, 0.21, -0.21, p["edge"].uv())
    both(k, a, b, 0.465, 0.865, -0.175, -0.225, p["back"].uv())
    k.up(a, b, -0.225, -0.175, 0.865, p["edge"].uv())
    for x in (BX - 0.66, BX + 0.66):
        k.box(x - 0.04, x + 0.04, 0.0, 0.46, -0.28, 0.28, p["iron"].uv(), "SNEW", uvs={"E": p["leg"].uv(), "W": p["leg"].uv()})
    lo, hi, t = 0.24, 0.27, 1.01                                          # the bin, a little wider at its lid
    uv = p["bin"].uv()
    for a0, a1 in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1))):
        k.quad([(TX + a0[0] * lo, 0, a0[1] * lo), (TX + a1[0] * lo, 0, a1[1] * lo),
                (TX + a1[0] * hi, t, a1[1] * hi), (TX + a0[0] * hi, t, a0[1] * hi)], uv)
    k.up(TX - hi, TX + hi, -hi, hi, t, p["lid"].uv())
    both(k, TX - 0.25, TX + 0.25, t, 1.16, -0.15, -0.21, p["hood"].uv())
    k.bake(strength=0.4, ground=(0.85, 0.5))
    k.make(NAME, png)
    op.export_painted(NAME, ROOT, "The painted side-street bus stop: post, sign, bench and bin. No solid shape, as "
                                  "kit_bus_stop_post.")


if __name__ == "__main__":
    build()
