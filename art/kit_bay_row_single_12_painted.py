"""The painted parking bays: today's `kit_bay_row_single_12` (12 bays, 32.40 x 5.40 m) as flat quads lying where today's paint
tops out (1.8 cm), each wearing a strip of worn line paint, and an oil spot where an engine has sat. No thickness and no
collider. Not see-through cards: the game does not read a picture's alpha, so the lines are the shapes themselves.
`kit_bay_rows_painted` (two rows) uses this too.

Run with:  python3 art/build.py kit_bay_row_single_12_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
from oc_painter import mix

ROOT = os.path.dirname(HERE)
BAYS, BAY_W, BAY_D, LINE, Y = 12, 2.70, 5.40, 0.12, 0.018
HALF = BAYS * BAY_W / 2.0


def line_paint(r):
    """White road paint: greyed where tyres cross, chipped at the edges, a gap or two down to the tar."""
    r.fill("#e4e1d4")
    r.mottle(0.5, 0.2, 0.08)
    r.shade(op.ramp(r.noise(0.9, 0.3, 2), 0.45, 0.75), "#8d8a80", 0.55)
    r.fill("#57554f", op.ramp(r.noise(0.16, 0.05, 3), 0.66, 0.74), 0.85)
    edge = np.minimum(r.Y, r.mh - r.Y)
    r.fill("#57554f", (1 - op.ramp(edge, 0.0, 0.025)) * op.ramp(r.noise(0.12, 0.05, 2), 0.4, 0.6))


def paint(png, seed, arm):
    s = op.Sheet(512, 256, seed=seed)
    p = {}
    for i in range(4):
        p["short%d" % i] = r = s.place(168, 10, 2.60, LINE, name="short line %d" % i)
        line_paint(r)
        p["long%d" % i] = r = s.place(480, 10, arm, LINE, name="long line %d" % i)
        line_paint(r)
    r = p["oil"] = s.place(64, 64, 1.0, 1.0, name="oil")
    r.fill("#34332f")
    r.fill("#25231f", r.oval(0.5, 0.5, 0.42, 0.40, 0.3))
    r.fill("#171512", r.oval(0.44, 0.54, 0.22, 0.18, 0.5))
    r.shade(r.noise(0.2, 0.2), "#4a4238", 0.6)
    r.light(r.oval(0.57, 0.42, 0.10, 0.07, 0.8), "#6a7a8a", 0.25)
    s.save(png)
    return s, p


def flat_x(k, uv, x0, x1, z, width):
    """A line running along x."""
    k.quad([(x0, Y, z + width / 2), (x1, Y, z + width / 2), (x1, Y, z - width / 2), (x0, Y, z - width / 2)], uv)


def flat_z(k, uv, z0, z1, x, width):
    """A line running along z (the piece's length runs from z0 to z1)."""
    k.quad([(x - width / 2, Y, z0), (x - width / 2, Y, z1), (x + width / 2, Y, z1), (x + width / 2, Y, z0)], uv)


def dividers(k, p, z0, z1):
    for i in range(BAYS + 1):
        w = LINE / 2 if i in (0, BAYS) else LINE
        x = -HALF + i * BAY_W
        x += LINE / 4 if i == 0 else -LINE / 4 if i == BAYS else 0.0
        uv = p["long%d" % ((i * 3) % 4)].uv()
        flat_z(k, op.flip(uv) if i % 2 else uv, z0, z1, x, w)


def spot(k, p, x, z, r, sides):
    """An uneven blot: two or three four-cornered pieces."""
    jog = (1.0, 0.86, 1.12, 0.92, 1.05, 0.82, 0.98, 0.90)
    pts = []
    for i in range(sides):
        a = 2 * np.pi * i / sides
        d = r * jog[i]
        pts.append((x + d * np.cos(a), Y - 0.003, z - d * np.sin(a) * 0.8))
    u0, v0, u1, v1 = p["oil"].uv()
    uvs = [((u0 + u1) / 2 + (q[0] - x) / r * 0.45 * (u1 - u0), (v0 + v1) / 2 - (q[2] - z) / r * 0.45 * (v1 - v0)) for q in pts]
    for i in range(1, sides - 1, 2):
        idx = (0, i, i + 1, min(i + 2, sides - 1))
        k.quad_uv([pts[j] for j in idx], [uvs[j] for j in idx])


def finish(k, name, png, notes):
    k.colours = [[np.ones(3)] * 4 for _ in k.quads]          # flat paint on the ground: no baked shade
    k.make(name, png)
    op.export_painted(name, ROOT, notes)


def build():
    oc.reset()
    name = "kit_bay_row_single_12_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")
    s, p = paint(png, 4101, BAY_D - LINE)
    k = op.Skin(s)
    back = -BAY_D / 2 + LINE / 2
    for i in range(BAYS):
        uv = p["short%d" % ((i * 3 + 1) % 4)].uv()
        flat_x(k, uv, -HALF + i * BAY_W, -HALF + (i + 1) * BAY_W, back, LINE)
    dividers(k, p, -BAY_D / 2 + LINE, BAY_D / 2)
    spot(k, p, -HALF + 2.45 * BAY_W, -1.05, 0.42, 8)
    finish(k, name, png, "The painted single row of 12 bays: flat quads of worn line paint and an oil spot, 1.8 cm up, no "
                         "collider. Same size and height as kit_bay_row_single_12.")


if __name__ == "__main__":
    build()
