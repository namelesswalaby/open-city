"""One shop of the highway's strip malls, painted: `kit_strip_mall_unit` (6.00 m wide, side by side with no gap, 11 m deep,
a covered walk of 2.20 m in front, 4.98 m high), in four paintings of one shape, as four neighbours would be after forty years:

  kit_strip_mall_unit_painted     1987, as built: tan brick, cream plaster, a bronze roof over the walk.
  kit_strip_mall_unit_b_painted   the last tenant took their board and left its ghost, and the bolts that held it.
  kit_strip_mall_unit_c_painted   done up a few years ago: white paint on the brick, wood planks where the plaster was; the paint is coming off.
  kit_strip_mall_unit_d_painted   sage plaster and glued-on stone. Somebody parked too far forward, and the crack was filled in the wrong colour.

They mix in any order. The sign band is blank on all four.
Run with:  python3 art/build.py kit_strip_mall_unit_painted
Writes the four, the same with see-through shop windows (..._painted_glass), their _far, records, images, guides and
layouts, and pictures; art/data/kit_strip_mall_unit_painted_row.png has them side by side. Brushes and shared shape:
art/lib/oc_painter_main.py. To repaint one by hand: art/hand/README.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import INK, flip, mix, ramp

BASE = "kit_strip_mall_unit"
M.FL = FL = 0.156                                            # its floor, higher than Main Street's
W, E, WALK, SLAB = -3.0, 3.0, 2.20, 0.14
HEAD, SOFFIT, ROOF, REAR, PARA, TOP = 2.89, 2.95, 3.73, 4.10, 4.70, 4.98
DOOR, WIN = (-1.75, 1.15, SLAB, 2.34), (0.85, 3.40, 0.59, HEAD)
RDOOR = (1.35, 1.10, SLAB, 2.29)
FRAME, FLIT, FDARK = "#4a4038", "#a08c74", "#191512"         # the bronze of 1987

KINDS = {                                                    # brick, plaster and roof colours; what the window and the room show
    "": dict(seed=1987, brick="#a9694f", tints=("#8f523c", "#bd8062", "#9b5c46"), joint="#c9b9a2", wall="#e6dcc4", trim="#f3ecda", roof="#57483c", rib="#8a7460",
             frame=(FRAME, FLIT, FDARK), scene="racks", first="home", paint="#d8d2bd", wood="#8f8a7c", floor=("#d6cfbd", "#c3bba6"), leaf="#4a4038"),
    "_b": dict(seed=1991, brick="#a9694f", tints=("#8f523c", "#bd8062", "#9b5c46"), joint="#c9b9a2", wall="#dcb896", trim="#eed9bd", roof="#6a5a4c", rib="#9c8874",
               frame=(FRAME, FLIT, FDARK), scene="shelves", first="gifts", paint="#cfd3c4", wood="#7a6a58", floor=("#c9b79a", "#b39f80"), leaf="#4a4038"),
    "_c": dict(seed=2021, brick="#dfdcd2", tints=("#d2cec2", "#ebe8df", "#c9c5b8"), joint="#c2beb2", wall="#94643e", trim="#33363a", roof="#34383c", rib="#666d74",
               frame=("#2b2e32", "#80878e", "#0e1012"), scene="modern", first="food", paint="#dcdcd4", wood="#6e7478", floor=("#b5b1a8", "#a9a59b"), leaf="#2b2e32"),
    "_d": dict(seed=2004, brick="#a89a82", tints=("#8c8272", "#c4b496", "#9a7f64", "#77736a"), joint="#6f685c", wall="#9fb39a", trim="#e4dfcb", roof="#4d5f58", rib="#8ba197",
               frame=("#7f868a", "#dfe4e6", "#2e3336"), scene="steps", first="home", paint="#d4cdb4", wood="#7d8a78", floor=("#cfc5ae", "#8fa08c"), leaf="#7f868a"),
}


def bricks(r, c, stone=False):
    if stone:
        r.blocks(c["brick"], 0.42, 0.115, 0.014, c["joint"], vary=0.09, tints=c["tints"], chance=0.7, lip=0.05)
    else:
        r.blocks(c["brick"], 0.24, 0.085, 0.013, c["joint"], vary=0.055, tints=c["tints"], chance=0.45, lip=0.03)
    r.mottle(0.9, 0.9, 0.06)


def peel(r, c, high):
    """White paint letting go of the brick, low down where the rain splashes."""
    q = (r.noise(0.22, 0.13, 3) > 0.47 + 0.45 * ramp(r.Y, 0.0, high)) * (r.Y < high)
    u = (r.X / 0.24 + 0.5 * (np.floor(r.Y / 0.085) % 2)) % 1
    r.fill("#a4634a", q)
    r.fill("#c9b9a2", q * ((u < 0.055) | (r.Y / 0.085 % 1 < 0.15)))


def front(r, c, kind):
    """The whole front: brick to the walk's roof, and over that roof the plaster band with its blank board."""
    bricks(r, c, kind == "_d")
    r.at(W, SLAB)
    if kind == "_c":
        r.at(0, 0)
        peel(r, c, 0.55)
        r.at(W, SLAB)
    fr, lit, dark = c["frame"]
    d0, d1, w0, w1 = DOOR[0] - 0.575, DOOR[0] + 0.575, WIN[0] - 1.70, WIN[0] + 1.70
    r.shade(r.box(W, 2.45, E, 3.6), INK, 0.45)               # the shade under the walk's roof
    r.fill(fr, r.box(d0 - 0.08, SLAB, d1 + 0.08, HEAD + 0.06))                     # the door's frame and the glass over it
    r.fill(lit, r.box(d0 - 0.08, SLAB, d0 - 0.05, HEAD + 0.06) + r.box(d0, 2.36, d1, 2.40), 0.8)
    r.fill(fr, r.box(w0 - 0.07, 0.50, w1 + 0.07, HEAD + 0.06))
    r.fill(lit, r.box(w0 - 0.07, 0.56, w1 + 0.07, 0.59), 0.8)
    r.shade(r.box(w0 - 0.07, 0.44, w1 + 0.07, 0.50), INK, 0.5)
    M.pane(r, d0 + 0.03, 2.42, d1 - 0.03, 2.87, seed=1.4, warm=0.3)
    r.sheet.shop = getattr(r.sheet, "shop", []) + [r.sheet.lamps[-1]]              # it lights with the shop window
    r.splash(0.42, a=0.5)
    # --- over the roof
    band = r.box(W, 3.50, E, TOP)
    if kind == "_c":                                         # planks, each its own board
        row = np.floor((r.Y - 3.50) / 0.145)
        r.fill(c["wall"], band)
        r.fill("#ad7a50", band * ((row * 1.7) % 3 < 1), 0.8)
        r.fill("#7d5233", band * ((row * 2.3 + 1) % 4 < 1), 0.8)
        r.shade(band * r.noise(1.1, 0.02, 3), "#4a2e1a", 0.5)
        r.shade(band * (((r.Y - 3.50) / 0.145) % 1 < 0.10), INK, 0.7)
        for i in range(9):
            y0 = 3.50 + 0.145 * i
            r.shade(r.box(W + (i * 2.37) % 5.4 + 0.3, y0, W + (i * 2.37) % 5.4 + 0.32, y0 + 0.145), INK, 0.7)
        r.fill("#c9b8a0", band * ramp(r.noise(1.4, 0.6, 3), 0.55, 0.85), 0.35)     # the sun has been at it
    else:
        r.fill(c["wall"], band)
        r.light(band * r.noise(0.05, 0.05, 1), "#ffffff", 0.10)
        r.shade(band * r.noise(1.3, 0.8, 3) ** 2, "#7a6a54", 0.40)
        for x in (-1.0, 1.0):                                # joints in the plaster
            r.shade(r.box(x - 0.012, 3.5, x + 0.012, PARA), INK, 0.35)
    b = {"_c": 1.90, "_d": 2.20}.get(kind, 2.62)             # the board
    a, y0, y1 = -b, 3.86, 4.62
    if kind == "_b":
        r.fill(mix(c["wall"], "#fff4e2", 0.55), r.box(a, y0, b, y1, 0.012))        # its ghost, and the bolts
        r.shade(r.box(a, y0 - 0.03, b, y0 + 0.01) + r.box(a - 0.02, y0, a + 0.02, y1), "#7a5a3c", 0.45)
        for i in range(6):
            for y in (y0 + 0.12, y1 - 0.12):
                x = a + 0.22 + 0.96 * i
                r.fill("#4a2f20", r.oval(x, y, 0.028, 0.028))
                r.drip(x, y, 0.30 + 0.17 * ((i * 7) % 3), 0.035, "#9a5226", 0.75)
        r.fill("#3a2c22", r.oval(0.42, 4.22, 0.06, 0.05))    # where its wires came out
        r.fill("#c9beb0", r.line(0.42, 4.22, 0.52, 4.03, 0.02))
        r.drip(0.42, 4.2, 0.34, 0.05, "#5a4430", 0.6)
    else:
        q = r.box(a, y0, b, y1)
        r.fill({"": "#efe8d6", "_c": "#e9e6dd", "_d": "#efe9d6"}[kind], q)
        r.shade(q * r.noise(1.2, 0.5, 3) ** 2, "#8a7a62", 0.28)
        r.shade(r.box(a, y0 - 0.05, b, y0) + r.box(b, y0 - 0.05, b + 0.03, y1), INK, 0.55)
        r.raised(a, y0, b, y1, 0.035, a=0.6)
        for x in (-b / 2, 0.0, b / 2):
            r.shade(r.box(x - 0.008, y0, x + 0.008, y1), INK, 0.4)
    if kind == "_d":                                         # the crack from the board to the corner, and its filler
        pts = [(2.10, 3.50), (2.24, 3.70), (2.16, 3.84), (2.58, 4.10), (2.70, 4.36), (2.64, 4.52), (2.90, 4.72)]
        for (x0, v0), (x1, v1) in zip(pts, pts[1:]):
            r.fill("#cfd3c0", r.line(x0, v0, x1, v1, 0.09, 0.02))
            r.shade(r.line(x0, v0, x1, v1, 0.018), INK, 0.55)
    M.run_off(r, W + 0.1, E - 0.1, PARA, n=15, long=(0.15, 0.7), a=(0.25, 0.5), colour="#6d6050")
    r.shade(band * (1 - ramp(r.Y, 3.70, 3.95)), "#5a4c40", 0.35)
    q = r.box(W, PARA - 0.01, E, TOP)                        # the cornice
    r.fill(c["trim"], q)
    r.light(r.box(W, TOP - 0.05, E, TOP), "#ffffff", 0.35)
    r.shade(r.box(W, PARA + 0.09, E, PARA + 0.12), INK, 0.45)


def canopy(r, c, kind):
    """The metal roof over the walk, 6 x 2.36, seen from the street: a seam every 0.75."""
    r.fill(c["roof"])
    r.mottle(1.2, 1.2, 0.09)
    sheet = np.floor(r.X / 0.75)
    r.light((sheet * 2.7) % 3 < 1, "#ffffff", 0.06)
    if kind == "_b":                                         # two sheets blew off and the new ones do not match
        r.fill("#93897a", r.box(3.75, 0, 5.25, r.mh))
        r.mottle(0.8, 0.8, 0.05)
    if kind == "_d":
        r.fill("#a7b3a6", ramp(r.noise(1.6, 0.9, 3), 0.50, 0.85), 0.45)            # chalked by the sun
    f = (r.X / 0.75 + 0.5) % 1
    r.shade((f > 0.52) * (f < 0.60), INK, 0.6)
    r.fill(c["rib"], (f > 0.46) * (f < 0.52))
    r.light(ramp(r.Y, r.mh * 0.2, r.mh * 0.9) * (1 - ramp(r.Y, r.mh * 0.9, r.mh)), "#ffffff", 0.07)
    r.shade(ramp(r.Y, r.mh - 0.25, r.mh), INK, 0.5)
    for _ in range(16):
        r.drip(r.rng.uniform(0, 6), r.mh, r.rng.uniform(0.5, 2.0), r.rng.uniform(0.03, 0.09), "#2c241e", r.rng.uniform(0.2, 0.45))
    for x, y in ((1.1, 0.5), (4.6, 1.2), (2.9, 0.3)):        # leaves nobody sweeps up there
        r.fill("#8a6a3a", r.oval(x, y, 0.5, 0.16, 0.5) * (r.noise(0.05, 0.04, 1) > 0.55), 0.7)


def soffit(r, c):
    """The ceiling of the walk: metal strips and one tube light behind a cover."""
    r.fill(mix(c["trim"], "#e8e2d2", 0.6))
    r.shade((r.Y / 0.20) % 1 < 0.08, INK, 0.4)
    r.mottle(0.9, 0.5, 0.06)
    r.fill("#8f8a7e", r.box(2.34, 0.84, 3.66, 1.42))
    r.fill("#fffbea", r.box(2.40, 0.90, 3.60, 1.36))
    M.op.glows(r, 2.40, 0.90, 3.60, 1.36)
    r.shade(r.oval(2.9, 1.0, 0.16, 0.05), "#8a7a5a", 0.6)    # moths


def walk(r, kind):
    r.fill("#a5a298")
    r.mottle(0.9, 0.7, 0.08)
    r.shade((r.X % 1.5) < 0.02, INK, 0.5)
    r.shade(r.box(0, 1.12, 6, 1.14), INK, 0.5)
    for _ in range(13):                                      # gum
        r.fill("#5f5c56", r.oval(r.rng.uniform(0.2, 5.8), r.rng.uniform(0.2, 2.1), 0.03, 0.025))
    r.fill("#8a867c", r.oval(1.25, 1.75, 0.8, 0.5, 0.6), 0.5)                      # worn at the door
    r.fill({"_c": "#d8d4c8"}.get(kind, "#d9a93a"), r.box(0, 0, 6, 0.10) * (r.noise(0.2, 0.1, 2) > 0.36), 0.8)
    r.shade(r.box(0, 2.04, 6, 2.20), INK, 0.35)


def post(r, c, kind):
    """One face of a post, 0.34 x 2.81."""
    bricks(r, c, kind == "_d")
    if kind == "_c":
        peel(r, c, 0.6)
    r.fill(c["trim"], r.box(0, 2.67, 0.34, 2.81))
    r.shade(r.box(0, 2.62, 0.34, 2.67), INK, 0.5)
    r.shade(ramp(r.Y, 2.1, 2.7), INK, 0.25)
    if kind == "_d":                                         # where the bumper met it
        r.fill("#d8cfba", r.oval(0.22, 0.52, 0.12, 0.10) * (r.noise(0.05, 0.05, 2) > 0.35))
        r.fill("#2f5a8a", r.line(0.05, 0.47, 0.33, 0.55, 0.035), 0.7)
    r.splash(0.45)


def side(r):
    """The blank side, 11 x 4.55: only ever seen at the end of a row."""
    r.blocks("#9a6a54", 0.40, 0.20, 0.02, "#b9a890", vary=0.05, tints=("#8a5a46", "#a87a62"), chance=0.4, lip=0.02)
    r.mottle(2.2, 1.6, 0.10)
    r.shade(r.noise(1.2, 2.0, 3) ** 2, "#5a4a40", 0.35)
    r.fill("#8d8a82", r.box(0, 0, 11, 0.59))
    r.shade(r.box(0, 0.57, 11, 0.61), INK, 0.4)
    r.splash(1.0)


def rear(r):
    """The alley side, 6 x 4.55: a steel door, a lamp, the pipe down to the meter."""
    r.blocks("#b3aa98", 0.40, 0.20, 0.02, "#8f8778", vary=0.05, tints=("#a59c8a", "#beb6a5"), chance=0.4, lip=0.03)
    r.mottle(1.6, 1.4, 0.10)
    r.shade(r.noise(1.0, 1.8, 3) ** 2, "#5a4e40", 0.45)
    r.at(-3.0, -0.45)
    r.fill("#8d8a82", r.box(-3, -0.45, 3, 0.14))
    # (seen from the alley: the shop's right is on the left)
    a, b, y0, y1 = -1.90, -0.80, 0.14, 2.29
    r.fill("#5d6460", r.box(a - 0.08, y0, b + 0.08, y1 + 0.08))
    r.fill("#78827c", r.box(a, y0, b, y1))
    r.raised(a, y0, b, y1, 0.03, a=0.6)
    r.fill("#a9aca4", r.box(a + 0.10, y0 + 0.06, b - 0.10, y0 + 0.34))
    r.fill("#d9d6cc", r.oval(b - 0.14, 1.15, 0.035, 0.035) + r.box(b - 0.17, 1.24, b - 0.11, 1.36))
    r.fill("#4d8a72", (r.noise(0.10, 0.10, 2) > 0.80) * r.box(a, y0, b, y1), 0.5)
    r.fill("#4a4a48", r.box(-1.50, 2.62, -1.20, 2.76))
    r.fill("#ffe9b0", r.box(-1.46, 2.56, -1.24, 2.63))
    r.light(r.oval(-1.35, 2.35, 0.7, 0.5, 0.95), "#ffd890", 0.3)
    r.fill("#8d938f", r.box(1.26, 1.75, 1.34, 3.30))
    r.shade(r.box(1.34, 1.75, 1.40, 3.30), INK, 0.4)
    r.fill("#a9a294", r.box(-0.35, 0.9, 0.75, 1.9) * (r.noise(0.9, 0.5, 2) > 0.3), 0.8)     # painted over, again
    M.run_off(r, -2.9, 2.9, 4.05, n=12, long=(0.4, 1.8), a=(0.25, 0.5), colour="#4c4034")
    r.shade(ramp(r.Y, 3.9, 4.1), INK, 0.3)


def window(r, c):
    fr, lit, dark = c["frame"]
    look = {"trim": fr, "lit": lit, "dark": dark, "post": 0.05, "scene": {"shade": "#5a6a6a", "wall": "#4a4841", "glow": "#a3946e", "cloth": "#4d6a78"}}
    M.display(r, look, c["scene"], bulk=0.02, glass=2.24, head=2.25, bars=(0.5,), base="", transom="")


def lights(r):
    """Half the shop's ceiling, 5.56 x 5.28: a hung ceiling with one of its light panels in the middle."""
    r.fill("#f3efe2")
    r.shade(((r.X + 0.18) / 0.60) % 1 < 0.045, "#8a8678", 0.5)
    r.shade((r.Y / 0.60) % 1 < 0.045, "#8a8678", 0.5)
    r.light(r.noise(0.05, 0.05, 1), "#ffffff", 0.3)
    r.fill("#c9b48a", r.oval(4.4, 1.3, 0.42, 0.33, 0.35) - r.oval(4.4, 1.3, 0.34, 0.26, 0.35) * 0.6 > 0.4, 0.45)      # the roof leaked once
    r.light(r.oval(2.78, 2.64, 2.4, 1.7, 0.95), "#ffffff", 0.9)
    r.fill("#a9a596", r.box(1.94, 2.27, 3.62, 3.01))
    r.fill("#ffffff", r.box(1.98, 2.31, 3.58, 2.97))
    r.lamp = (1.98, 2.31, 3.58, 2.97)


def back_door(r, c):
    """The end of the back wall with the steel door in it, 2.03 x 3.29."""
    r.fill(mix(c["paint"], "#fff4d8", 0.42))
    r.mottle(0.8, 0.8, 0.05)
    r.fill("#6a716d", r.box(0.0, 0, 1.24, 2.22))
    r.fill("#98a19b", r.box(0.07, 0, 1.17, 2.15))
    r.raised(0.07, 0, 1.17, 2.15, 0.03, a=0.5)
    r.fill("#d9d6cc", r.box(0.17, 0.98, 1.07, 1.05))
    r.fill("#c9523a", r.box(1.44, 1.05, 1.62, 1.55))         # a fire extinguisher
    r.fill("#2b2b2b", r.box(1.49, 1.55, 1.57, 1.64))
    r.shade(1 - ramp(r.Y, 0, 0.3), INK, 0.4)


def paint_as(kind):
    c = KINDS[kind]

    def paint():
        a = M.Atlas(512, seed=c["seed"])
        a.add("front", (290, 234), (6.0, 4.84), lambda r: front(r, c, kind), label="front")
        a.add("window", (178, 120), (3.40, 2.30), lambda r: window(r, c), label="shop window")
        a.add("canopy", (240, 94), (6.0, 2.36), lambda r: canopy(r, c, kind), label="roof over the walk")
        a.add("fascia", (240, 12), (6.0, 0.27), lambda r: (r.fill(c["trim"]), r.mottle(0.5, 0.2, 0.06), r.shade(r.box(0, 0.15, 6, 0.17), INK, 0.6), r.fill(c["roof"], r.box(0, 0.17, 6, 0.27)),
                                                    M.run_off(r, 0.1, 5.9, 0.16, n=10, long=(0.05, 0.14), a=(0.3, 0.6))), label="its edge")
        a.add("soffit", (178, 65), (6.0, 2.20), lambda r: soffit(r, c), label="ceiling of the walk")
        a.add("walk", (200, 74), (6.0, 2.20), lambda r: walk(r, kind), label="walk")
        a.add("post", (20, 140), (0.34, 2.81), lambda r: post(r, c, kind), label="post")
        a.add("side", (200, 84), (11.0, 4.55), side, label="side wall")
        a.add("rear", (168, 128), (6.0, 4.55), rear, label="back wall")
        a.add("roof", (84, 84), (6.0, 6.0), M.roof)
        a.add("fan", (44, 28), (1.45, 0.88), lambda r: (r.fill("#a3a8a4"), r.mottle(0.4, 0.4, 0.08), r.shade(r.box(0.12, 0.14, 0.95, 0.76) * ((r.Y / 0.07) % 1 < 0.5), INK, 0.6), r.raised(0, 0, 1.45, 0.88, 0.03, a=0.5)), label="air conditioner")
        a.add("fantop", (32, 28), (1.45, 1.25), lambda r: (r.fill("#a9aeaa"), r.fill("#2b2d2e", r.oval(0.6, 0.62, 0.45, 0.45)), r.shade(r.oval(0.6, 0.62, 0.12, 0.12), "#8a8f8c", 0.9), r.raised(0, 0, 1.45, 1.25, 0.03, a=0.5)), label="its top")
        a.add("meter", (26, 34), (0.52, 0.68), lambda r: (r.fill("#8d938f"), r.raised(0, 0, 0.52, 0.68, 0.03, a=0.7), r.fill("#c9d2cf", r.oval(0.26, 0.42, 0.15, 0.15)), r.fill("#5a4a40", (r.noise(0.1, 0.1, 2) > 0.7), 0.4)), label="meter")
        high = 3.45 - FL
        a.add("room", (132, 74), (5.88, high), lambda r: M.room_wall(r, paint=mix(c["paint"], "#fff4d8", 0.42), wood=mix(c["wood"], "#ffffff", 0.18)), label="shop wall indoors")
        a.add("stock", (110, 100), (3.0, high), lambda r: M.stocked(r, mix(c["paint"], "#fff4d8", 0.42), mix(c["wood"], "#c0a070", 0.5)), label="full back wall indoors")
        a.add("lamps", (112, 106), (5.56, 5.28), lights, label="ceiling with a light")
        a.add("floor", (76, 76), (3.0, 3.0), lambda r: M.checks(r, a=c["floor"][0], b=c["floor"][1], size=0.30))
        a.add("bdoor", (52, 84), (2.03, high), lambda r: back_door(r, c), label="back door indoors")
        a.add("counter", (84, 32), (3.1, 1.0), lambda r: M.counter(r, c["wood"], "#e2dccb"))
        a.add("leaf", (40, 80), (1.10, 2.16), lambda r: M.leaf(r, c["leaf"], lit=c["frame"][1], dark=c["frame"][2], glass=(0.12, 0.95), panels=0, brass="#d5dcdc", kick=False))
        a.add("inwin", (76, 52), (3.40, 2.30), lambda r: M.street_glass(r, c["frame"][0]))
        a.add("cream", (32, 24), (1.0, 0.6), lambda r: M.stone(r, mix(c["trim"], "#b9b2a0", 0.35)))
        a.add("trim", (24, 24), (0.6, 0.6), M.swatch(c["frame"][0]))
        a.add("wood", (24, 24), (0.7, 0.7), M.swatch(mix(c["wood"], "#6b5a48", 0.4)))
        M.window_goods(a, c["first"])
        return a.paint(), a.sheet
    return paint


def corners(uv):
    return [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 6.0)
    k.show = 3
    N, S = k.N, k.S
    Z = S + WALK
    front, cream, trim, sd = p["front"], p["cream"].uv(), p["trim"].uv(), p["side"]
    k.on("painted")
    # --- the front, its doorway and its shop window
    k.facade(front, W, E, SLAB, 3.05, S, (DOOR, WIN), ox=W, oy=SLAB)
    x0, x1 = DOOR[0] - DOOR[1] / 2, DOOR[0] + DOOR[1] / 2
    k.east(S - 0.22, S, SLAB, DOOR[3], x0, trim, tint=0.9)
    k.west(S - 0.22, S, SLAB, DOOR[3], x1, trim, tint=0.9)
    k.down(x0, x1, S - 0.22, S, DOOR[3], trim, tint=0.7)
    k.window(p["window"].uv(), *WIN, S, back=0.11)
    a, b = WIN[0] - 1.70, WIN[0] + 1.70
    k.small = True
    k.east(S - 0.11, S, WIN[2], WIN[3], a, trim)
    k.west(S - 0.11, S, WIN[2], WIN[3], b, trim)
    k.up(a, b, S - 0.11, S, WIN[2], trim)
    k.small = False
    k.south(W, E, 3.55, PARA, S + 0.06, front.uv(0, 3.55 - SLAB, 6.0, PARA - SLAB), tint=1.25)
    k.box(W, E, PARA, TOP, S - 0.30, S + 0.19, front.uv(0, PARA - SLAB, 6.0, TOP - SLAB), "SDU", uvs={"D": cream, "U": cream})
    k.north(W, E, ROOF, TOP, S - 0.30, p["rear"].uv(0, 3.0, 6.0, 4.0))
    # --- the walk and its roof
    cp, fa = p["canopy"].uv(), p["fascia"].uv()
    y0, y1, zz = 3.22, 3.76, Z + 0.08
    k.shape4([(W, y0, zz), (E, y0, zz), (E, y1, S + 0.06), (W, y1, S + 0.06)], corners(cp))
    k.south(W, E, SOFFIT, y0, zz, fa)
    for x, turned in ((E, False), (W, True)):
        pts = [(x, SOFFIT, zz), (x, SOFFIT, S), (x, y1, S), (x, y0, zz)]
        if turned:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        k.shape4(pts, corners(p["trim"].uv() if not turned else flip(trim)))
    k.down(W, E, S, zz, SOFFIT, p["soffit"].uv(), tint=1.25)
    k.up(W, E, S - 0.22, Z, SLAB, p["walk"].uv())
    k.south(W, E, -0.45, SLAB, Z, p["walk"].uv(0, 0.3, 6.0, 0.9), tint=0.9)
    k.east(S, Z, -0.45, SLAB, E, p["walk"].uv(0.1, 0.3, 2.3, 0.9), tint=0.9)
    k.west(S, Z, -0.45, SLAB, W, p["walk"].uv(0.1, 0.3, 2.3, 0.9), tint=0.9)
    k.thin = True
    for x in (-2.82, 2.82):
        k.box(x - 0.17, x + 0.17, SLAB, SOFFIT, Z - 0.39, Z - 0.05, p["post"].uv(), "SNEW")
    k.thin = False
    # --- the sides, the back, the roof
    k.east(N, S, -0.45, REAR, E, sd.uv())
    k.west(N, S, -0.45, REAR, W, sd.uv())
    k.east(3.20, S + 0.06, REAR, TOP, E, sd.uv(0, 2.0, 2.3, 2.9))
    k.west(3.20, S + 0.06, REAR, TOP, W, sd.uv(0, 2.0, 2.3, 2.9))
    for x0, x1, f, x in ((W, W + 0.22, k.east, W + 0.22), (E - 0.22, E, k.west, E - 0.22)):
        f(N + 0.22, 3.20, ROOF, REAR, x, sd.uv(0, 1.0, 8.5, 1.4))
        f(3.20, S - 0.30, ROOF, TOP, x, sd.uv(0, 1.0, 2.0, 2.2))
        k.north(x0, x1, REAR, TOP, 3.20, sd.uv(0, 2.0, 0.3, 2.9))
        k.up(x0, x1, N, 3.20, REAR, cream)
        k.up(x0, x1, 3.20, S - 0.30, TOP, cream)
    k.north(W, E, -0.45, REAR, N, p["rear"].uv())
    k.up(W, E, N, N + 0.22, REAR, cream)
    k.south(W + 0.22, E - 0.22, ROOF, REAR, N + 0.22, sd.uv(0, 1.0, 5.6, 1.4))
    rf = p["roof"].uv()
    k.up(W + 0.22, E - 0.22, N + 0.22, 0.0, ROOF, rf)
    k.up(W + 0.22, E - 0.22, 0.0, S - 0.30, ROOF, flip(rf))
    k.box(-0.125, 1.325, ROOF, 4.61, -2.425, -1.175, p["fan"].uv(), "NSEWU", uvs={"U": p["fantop"].uv()})
    m = p["meter"]
    k.box(-1.56, -1.04, 1.11, 1.79, N - 0.20, N, m.uv(), "NEWU", uvs={q: m.uv(0, 0, 0.2, 0.68) for q in "EWU"})
    k.box(0.50, 2.20, 0.0, SLAB, N - 0.90, N, p["walk"].uv(0.1, 0.3, 1.8, 1.2), "NUEW")
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.23, E - 0.23, 3.45, N + 0.23, S - 0.23
    k.on("room")
    k.room_box = (x0, x1, 0.0, top, z0, z1)
    h, fl, la = p["room"].uv(), p["floor"].uv(), p["lamps"].uv()
    zm = (z0 + z1) / 2
    for a, b in ((z0, zm), (zm, z1)):
        k.east(a, b, FL, top, x0, h)
        k.west(a, b, FL, top, x1, flip(h))
        k.down(x0, x1, a, b, top, la)
        k.up(x0, 0.0, a, b, FL, fl)
        k.up(0.0, x1, a, b, FL, flip(fl))
    k.south(x0, 0.74, FL, top, z0, p["stock"].uv())
    k.south(0.74, x1, FL, top, z0, p["bdoor"].uv())
    a, b = WIN[0] - 1.70, WIN[0] + 1.70
    for c0, c1, e0, e1 in ((x0, DOOR[0] - 0.575, FL, 2.34), (DOOR[0] + 0.575, a, FL, 2.34), (b, x1, FL, 2.34), (a, b, FL, WIN[2])):
        k.north(c0, c1, e0, e1, z1, p["room"].uv(3.0, 0, 3.2 if c1 - c0 < 1 else 5.8, e1 - FL) if e1 < 1 else k.plaster())
    k.north(x0, a, 2.34, HEAD, z1, k.plaster())
    k.north(b, x1, 2.34, HEAD, z1, k.plaster())
    k.north(x0, x1, HEAD, top, z1, k.plaster())
    k.north(a, b, WIN[2], WIN[3], z1, p["inwin"].uv())
    ct = p["counter"]
    k.island(-0.90, 2.20, 1.16, -3.16, -2.44, ct.uv(0, 0, 0.7, 1.0), ct.uv(), ct.uv(0, 0.90, 3.1, 0.99))
    k.door_leaf(DOOR[0] - 0.54, S - 1.32, S - 0.23, 0.17, 2.32, p["leaf"].uv(), thick=0.05, edge=trim)
    return k


if __name__ == "__main__":
    only = os.environ.get("OC_ONLY")                         # OC_ONLY=_c builds one of the four
    for tail in KINDS if only is None else (only,):
        nm = M.build_set(BASE, (11,), paint_as(tail), shape, KINDS[tail]["wall"], ("front",), 4.18, TOP,
                         "A strip mall's shop, painted, one of four that stand side by side in any order: 6.00 m wide with nothing past it. One surface "
                         "outside, its room 1 in a part of its own (`inside`), one image painted by its script. The sign band is blank.",
                         tail=tail, usual=11, far={"roof": ROOF, "jut": 0, "lip": 1.72, "size": (256, 128), "crest": [(W, E, SOFFIT, 3.45, 0.0, 2.24)]})
        M.pictures(nm, 11, 4.98, 6.0, ("front", "back"))
    if only is None:
        for glass in M.KINDS:
            t = "_glass" if glass else ""
            M.look([BASE + q + "_painted" + t for q in KINDS], (-3.5, 1.7, 17.0), (0.4, 2.2, -2.0), 66, os.path.join(M.ART, "data", BASE + "_painted%s_row.png" % t),
                   size=(1200, 700), places=[(-9.0 + 6.0 * i, -5.5) for i in range(4)])
