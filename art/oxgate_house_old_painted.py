"""The painted Oxgate house on the Street: today's `oxgate_house_old` (8 x 7 m, brick to 3 m, weatherboards to 5.6 m, a
sagging slate ridge near 7.9 m) drawn the painted way, in three paintings, each with somebody else living in it.

    oxgate_house_old_painted      a quilter: quilts out of the windows to air, a hanging sign, a cat
    oxgate_house_old_painted_b    somebody who sells bait: a trout the length of a door, nets, rods, a cooler of worms
    oxgate_house_old_painted_c    a pumpkin grower: prize ribbons in the windows, a vine up the wall, the pumpkins out

The front door is shut, as today, so there are no rooms to draw. Same walls and solid shape as today's model
(art/oxgate.py, not changed), and what is left outside is solid too. Each has a far copy, <name>_far.

Run with:  python3 art/build.py oxgate_house_old_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

NAME = "oxgate_house_old_painted"
GROUND, EAVE, WALL_TOP, RIDGE = 3.0, 5.6, 5.77, 7.94
DOOR = -2.2

STYLES = {
    "": dict(who="quilts", seed=1890, brick="#9a5844", boards="#c3ccb0", trim="#f0e9d8", roof="#4c4e55", door="#33507a", cloth="#f3ead6"),
    "_b": dict(who="bait", seed=1896, brick="#855446", boards="#9db4be", trim="#e4e2d6", roof="#46494a", door="#a8452f", cloth="#d8c79c"),
    "_c": dict(who="pumpkins", seed=1902, brick="#8f4a34", boards="#e2cf98", trim="#f2ead4", roof="#5a4a42", door="#47663c", cloth="#f4e6c4"),
}
QUILT = ("#b8453a", "#e8b84a", "#3f6a8a", "#f0e8d4", "#5d8a55", "#8a5a8a")


# ------------------------------------------------------------------ their things
def quilt(w, a, y, wide, drop, turn=0):
    """A patchwork quilt hung over a sill, its top at (a, y)."""
    r, x, b = w.r, w.x(a), y - w.y0
    x0, y0 = x - wide / 2, b - drop
    r.shade(r.box(x0 + 0.07, y0 - 0.07, x0 + wide + 0.07, b - 0.05), SOOT, 0.6)
    nx, ny = 4, max(3, round(drop / wide * 4))
    for i in range(nx):
        for j in range(ny):
            c = QUILT[(i * 3 + j * 5 + turn) % len(QUILT)]
            cx, cy, dx, dy = x0 + wide * i / nx, y0 + drop * j / ny, wide / nx, drop / ny
            r.fill(c, r.box(cx, cy, cx + dx, cy + dy))
            other = QUILT[(i + j * 2 + turn + 3) % len(QUILT)]
            if (i + j) % 2:
                r.fill(other, r.poly([(cx, cy), (cx + dx, cy), (cx, cy + dy)]))
            else:
                r.fill(other, r.poly([(cx + dx / 2, cy + 0.03), (cx + dx - 0.03, cy + dy / 2), (cx + dx / 2, cy + dy - 0.03), (cx + 0.03, cy + dy / 2)]))
    r.fill("#f0e8d4", r.box(x0, b - 0.07, x0 + wide, b))
    r.fill("#f0e8d4", r.box(x0, y0, x0 + wide, y0 + 0.05))
    r.shade(r.box(x0, y0, x0 + wide, b) * (0.5 + 0.5 * op.np.sin(r.X * 14)), SOOT, 0.14)


def trout(r, x, y, s):
    r.fill("#2a3a30", r.poly([(x - s * 0.52, y), (x - s * 0.82, y + s * 0.26), (x - s * 0.72, y), (x - s * 0.82, y - s * 0.26)]))
    r.fill("#2a3a30", r.oval(x, y, s * 0.60, s * 0.25))
    r.fill("#8fa870", r.oval(x, y, s * 0.56, s * 0.215))
    r.fill("#e8c9a0", r.oval(x + s * 0.02, y - s * 0.09, s * 0.46, s * 0.10))
    r.fill("#d8706a", r.oval(x - s * 0.02, y, s * 0.44, s * 0.035))
    for i in range(18):
        dx, dy = ((i * 0.618) % 1 - 0.5) * s * 0.8, 0.04 * s + ((i * 0.382) % 1) * s * 0.11
        r.fill("#2a3a30", r.oval(x + dx, y + dy, s * 0.016, s * 0.016))
    r.fill("#2a3a30", r.poly([(x - s * 0.12, y + s * 0.19), (x + s * 0.16, y + s * 0.19), (x - s * 0.04, y + s * 0.36)]))
    r.fill("#f4eedc", r.oval(x + s * 0.40, y + s * 0.04, s * 0.042, s * 0.042))
    r.fill("#16120e", r.oval(x + s * 0.41, y + s * 0.04, s * 0.022, s * 0.022))
    r.fill("#2a3a30", r.line(x + s * 0.60, y - s * 0.03, x + s * 0.46, y - s * 0.07, s * 0.022))


def rosette(r, x, y, s, colour):
    for d in (-1, 1):
        r.fill(colour, r.poly([(x + d * s * 0.1, y), (x + d * s * 0.95, y - s * 1.9), (x + d * s * 0.6, y - s * 1.7), (x + d * s * 0.3, y - s * 2.0)]))
    for i in range(10):
        t = i * math.pi / 5
        r.fill(colour, r.oval(x + math.cos(t) * s * 0.75, y + math.sin(t) * s * 0.75, s * 0.34, s * 0.34))
    r.fill("#f2d66a", r.oval(x, y, s * 0.55, s * 0.55))
    r.letters("1", x, y - s * 0.34, s * 0.7, "#5a3a10", thick=0.25, thin=0.2, serif=False)


def board(w, a, y, wide, high, lines, back, ink):
    """A painted signboard, its middle at (a, y): lines of (text, letter height)."""
    r, x, b = w.r, w.x(a), y - w.y0
    r.shade(r.box(x - wide / 2 + 0.05, b - high / 2 - 0.06, x + wide / 2 + 0.05, b + high / 2 - 0.05), SOOT, 0.55)
    r.fill(ink, r.box(x - wide / 2, b - high / 2, x + wide / 2, b + high / 2))
    r.fill(back, r.box(x - wide / 2 + 0.035, b - high / 2 + 0.035, x + wide / 2 - 0.035, b + high / 2 - 0.035))
    gap = (high - sum(h for _, h in lines)) / (len(lines) + 1)
    top = b + high / 2
    for text, h in lines:
        top -= gap + h
        r.letters(text, x, top, h, ink, thick=0.2, thin=0.15)


def net(w, a0, a1, y0, y1):
    r = w.r
    x0, x1 = w.span(a0, a1)
    h = y1 - y0
    top = (y1 - w.y0) - 0.22 * op.np.sin(op.np.clip((r.X - x0) / (x1 - x0), 0, 1) * math.pi)
    m = r.box(x0, y0 - w.y0, x1, y1 - w.y0) * (r.Y < top) * (r.Y > y0 - w.y0 + 0.3 * h * op.np.abs(op.np.sin(r.X * 4.0)))
    lines = op.np.minimum(op.np.abs(((r.X + r.Y) / 0.17) % 1 - 0.5), op.np.abs(((r.X - r.Y) / 0.17) % 1 - 0.5)) > 0.40
    r.fill("#3a3428", m * lines, 0.85)
    for i in range(6):
        t = (i + 0.5) / 6
        x = x0 + (x1 - x0) * t
        r.fill("#e8702c" if i % 2 else "#e9e4d6", r.oval(x, y1 - w.y0 - 0.22 * math.sin(t * math.pi), 0.075, 0.095))


# ------------------------------------------------------------------ the walls
def walls(w, st):
    """Brick below, boards above, the band between: both long walls and both ends."""
    r = w.r
    w.boards("#e6e2d4", 0.25, 0.35)
    r.shade(1.0, st["boards"])
    op.brick(r.cut(0, 0, r.mw, GROUND, r.name + " brick"), st["brick"], course=0.12, length=0.36, lively=0.4)
    w.band(GROUND - 0.08, GROUND + 0.09, "#6e3a2a")
    r.shade((1 - ramp(r.Y, 0.0, 0.8)) * (0.5 + 0.6 * r.noise(0.5, 0.35)), SOOT, 0.55)              # damp at the foot
    r.fill("#7a7f52", (1 - ramp(r.Y, 0.0, 0.5)) * ramp(r.noise(0.3, 0.2), 0.5, 0.75), 0.4)


def lintels(w, mid, wide, head, sill):
    w.band(head + 0.16, head + 0.34, "#6e3a2a", mid - wide / 2 - 0.16, mid + wide / 2 + 0.16)
    w.band(sill - 0.20, sill - 0.12, "#9a958a", mid - wide / 2 - 0.14, mid + wide / 2 + 0.14)


def front(w, st):
    who, r = st["who"], w.r
    walls(w, st)
    low = dict(quilts=("sheet:flowers", "lace"), bait=("blind:0.3", "card"), pumpkins=("lace", "lace"))[who]
    up = dict(quilts=("sheet:stars", "drape", "sheet:tartan"), bait=("blind:0.6", "sheet:camo", "none"), pumpkins=("roller:0.4", "drape", "lace"))[who]
    for i, x in enumerate((0.6, 2.6)):
        lintels(w, x, 1.2, 2.2, 0.9)
        w.window(x, 0.9, 2.2, 1.2, st, hang=low[i], life=("cat",) if who == "quilts" and i == 0 else (), lights=2,
                 glow=0.3 if i == 1 else 0.0, name="ground window")
    for i, x in enumerate((-2.4, 0.0, 2.4)):
        w.window(x, 3.7, 5.0, 1.0, st, hang=up[i], life=("lamp",) if i == 1 else (), name="upper window")
    lintels(w, DOOR, 1.1, 2.2 - 0.18, -1.0)
    x = w.x(DOOR)
    r.fill(st["trim"], r.box(x - 0.66, 0, x + 0.66, 2.30))
    r.shade(r.box(x - 0.55, 0, x + 0.55, 2.2), NIGHT, 0.6)
    op.door(r.cut(x - 0.53, 0.0, x + 0.53, 2.17, "front door"), 0, 0, 1.06, 2.17, st["door"], lights=False)
    # the old patch of newer boards, from the last repair
    r.fill(mix(st["boards"], "#ffffff", 0.35), w.box(-1.75, -0.65, 3.35, 3.55))
    y = 0.96
    if who == "quilts":
        for i, a in enumerate((-2.4, 2.4)):
            quilt(w, a, 3.74, 0.98, 1.25, i * 2)
        quilt(w, -0.95, 2.95, 0.72, 0.9, 1)
        board(w, 0.0, 3.30, 1.55, 0.42, (("QUILTS", 0.27),), "#f4ead0", "#33507a")
        for i, a in enumerate((2.25, 2.62, 2.98)):
            r.fill(QUILT[i], r.oval(w.x(a), y + 0.12, 0.12, 0.12))
            r.shade(r.line(w.x(a) - 0.09, y + 0.06, w.x(a) + 0.09, y + 0.19, 0.02), NIGHT, 0.4)
    elif who == "bait":
        net(w, -1.45, 1.55, 2.35, 3.45)
        trout(r, w.x(1.3), 2.95, 1.5)
        board(w, -0.80, 3.34, 1.35, 0.55, (("BAIT", 0.36),), "#f2e6c4", "#a8452f")
        for i, a in enumerate((-1.45, -1.30, -1.14)):
            x0 = w.x(a)
            r.fill(("#2b2a28", "#6b4529", "#35546c")[i], r.line(x0, 0.1, x0 + 0.20 - i * 0.06, 2.55 - i * 0.2, 0.035))
            r.fill("#b5b9b6", r.oval(x0 + 0.02, 0.75, 0.065, 0.065))
        for a in (0.25, 0.48, 0.71, 0.94):                                       # tins of them in the window
            r.fill("#b9bdba", r.box(w.x(a) - 0.08, y, w.x(a) + 0.08, y + 0.22))
            r.fill("#c0472c", r.box(w.x(a) - 0.08, y + 0.05, w.x(a) + 0.08, y + 0.16))
    else:
        for i, a in enumerate((-2.4, 2.4)):
            rosette(r, w.x(a) - 0.18, 4.55, 0.17, ("#c0392b", "#2f5fa8")[i])
            rosette(r, w.x(a) + 0.20, 4.20, 0.13, ("#2f5fa8", "#c0392b")[i])
        board(w, -1.05, 3.33, 2.30, 0.48, (("BIG PUMPKINS", 0.20),), "#f4e3b0", "#8a3c10")
        oh.ivy(w, 3.15, 3.95, 0.0, 4.9, colour="#587a34")
        oh.ivy(w, 1.35, 3.6, 2.45, 3.25, colour="#587a34")
        for a, q in ((3.62, 1.55), (3.45, 3.9), (1.9, 2.75), (2.9, 2.62)):
            r.fill("#e8801c", r.oval(w.x(a), q, 0.17, 0.14))
            r.shade(r.oval(w.x(a), q, 0.035, 0.13), "#8a3c10", 0.6)
        for x0 in (0.6, 2.6):
            for i in range(4):
                a = w.x(x0 - 0.42 + i * 0.28)
                r.fill("#6b4a30", r.box(a - 0.10, y, a + 0.10, y + 0.11))
                r.fill("#7da657", r.oval(a - 0.04, y + 0.17, 0.055, 0.075))
                r.fill("#5d8a45", r.oval(a + 0.045, y + 0.20, 0.055, 0.08))
    oh.lantern(w, -1.32, 1.95)
    oh.number(w, dict(quilts="12", bait="14", pumpkins="16")[who], -2.2, 2.33, "#2b2825", 0.17)
    w.corners(st["trim"], 0.13)
    w.drips(((0.6, 0.7, 0.5), (2.6, 0.7, 0.6), (-0.1, 2.9, 0.7), (1.2, 5.5, 0.8), (-3.5, 2.9, 0.6)))
    r.shade(ramp(r.Y, EAVE - 0.5, EAVE), SOOT, 0.45)


def back(w, st):
    who, r = st["who"], w.r
    walls(w, st)
    lintels(w, -1.5, 1.2, 2.2, 0.9)
    w.window(-1.5, 0.9, 2.2, 1.2, st, hang=dict(quilts="roller:0.35", bait="blind:0.7", pumpkins="none")[who], lights=2,
             life=("plant",) if who == "pumpkins" else (), name="back window")
    for i, x in enumerate((-1.5, 1.5)):
        w.window(x, 3.7, 5.0, 1.0, st, hang=dict(quilts=("lace", "sheet:flowers"), bait=("card", "blind:0.4"), pumpkins=("sheet:ducks", "roller:0.6"))[who][i],
                 name="back upper window")
    x = w.x(2.0)
    r.fill(st["trim"], r.box(x - 0.58, 0, x + 0.58, 2.20))
    op.door(r.cut(x - 0.48, 0.0, x + 0.48, 2.09, "back door"), 0, 0, 0.96, 2.09, st["door"], lights=False)
    if who == "quilts":                                                          # a line of squares drying
        r.fill("#3a3428", r.line(w.x(-3.6), 2.75, w.x(0.6), 2.70, 0.02))
        for i in range(7):
            a = w.x(-3.3 + i * 0.6)
            r.fill(QUILT[(i * 5) % 6], r.box(a - 0.2, 2.30, a + 0.2, 2.73))
            r.fill(QUILT[(i * 5 + 2) % 6], r.poly([(a - 0.2, 2.30), (a + 0.2, 2.30), (a - 0.2, 2.73)]))
    elif who == "bait":
        net(w, -3.7, 0.3, 2.35, 3.4)
    else:
        oh.ivy(w, -3.9, -2.4, 0.0, 3.6, colour="#587a34")
        for a, q in ((-3.3, 0.9), (-2.8, 2.1)):
            r.fill("#e8801c", r.oval(w.x(a), q, 0.17, 0.14))
    oh.meter(w, 3.3, 1.2)
    w.pipe(-3.6, 0.05, EAVE - 0.1)
    w.corners(st["trim"], 0.13)
    w.drips(((-1.5, 0.7, 0.6), (0.4, 5.5, 1.0), (2.6, 2.9, 0.7)))
    r.shade(ramp(r.Y, EAVE - 0.5, EAVE), SOOT, 0.45)


def end(w, st, side):
    who, r = st["who"], w.r
    walls(w, st)
    w.corners(st["trim"], 0.13, WALL_TOP)
    r.shade(ramp(r.Y + op.np.abs(r.X - r.mw / 2) * (RIDGE - WALL_TOP) / 3.5, RIDGE - 0.5, RIDGE), SOOT, 0.55)
    x = r.mw / 2
    r.fill(st["trim"], r.oval(x, 6.45, 0.38, 0.38))
    r.fill("#1f2a30", r.oval(x, 6.45, 0.29, 0.29))
    r.fill(st["trim"], r.box(x - 0.02, 6.16, x + 0.02, 6.74))
    r.fill(st["trim"], r.box(x - 0.29, 6.43, x + 0.29, 6.47))
    w.drips(((-5.2, 2.9, 0.9), (-2.0, 5.5, 1.2), (-4.4, 5.6, 0.7)))
    if side == "west":
        r.shade(w.box(-4.1, -2.9, 3.1, RIDGE, 0.2) * ramp(r.noise(0.6, 0.9), 0.3, 0.7), SOOT, 0.45)   # under the chimney
        if who == "quilts":
            quilt(w, -1.6, 2.6, 1.3, 1.7, 4)
        elif who == "bait":
            trout(r, w.x(-3.5), 4.2, 2.4)
            r.letters("LIVE WORMS", w.x(-3.5), 3.28, 0.34, "#f4ecd4", thick=0.22, thin=0.18)
        else:
            for a, q, s in ((-3.5, 4.3, 0.62), (-4.6, 4.05, 0.38), (-2.4, 4.0, 0.34)):
                px = w.x(a)
                r.fill("#8a3c10", r.oval(px, q, s * 1.06, s * 0.86))
                for dx, c in ((-0.55, "#d86c14"), (0.55, "#d86c14"), (0.0, "#f08c24")):
                    r.fill(c, r.oval(px + dx * s, q, s * 0.48, s * 0.80))
                r.fill("#4f6a2c", r.box(px - s * 0.09, q + s * 0.74, px + s * 0.09, q + s * 1.12))
    else:
        oh.ivy(w, -6.8, -4.9 if who != "pumpkins" else -3.6, 0.0, 2.6 if who != "pumpkins" else 5.0)


def paint(st, png):
    who = st["who"]
    s = Sheet(1024, 640, ss=4, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -4.0, 4.0, 0.0, EAVE, 400, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", -4.0, 4.0, 0.0, EAVE, 330, "back")
    back(p["back"], st)
    for side, wide in (("west", 270), ("east", 230)):
        p[side] = Wall(s, side, -7.0, 0.0, 0.0, RIDGE, wide, side + " end")
        end(p[side], st, side)
    p["roof"] = s.place(320, 170, 8.5, 4.5, name="roof")
    r = p["roof"]
    oh.roofing(r, st["roof"], row=0.24, mend=1, moss=0.45)
    r.fill(mix(st["roof"], "#c8c0b0", 0.3), r.box(1.9, 1.3, 3.0, 2.2), 0.7)          # the slipped slates, newer
    r.shade(r.box(1.9, 1.24, 3.0, 1.3), NIGHT, 0.7)
    p["chimney"] = s.place(50, 100, 1.0, 2.0, name="chimney")
    op.brick(p["chimney"], st["brick"], course=0.12, length=0.33, lively=0.45)
    p["chimney"].shade(ramp(p["chimney"].Y, 1.2, 2.0), SOOT, 0.5)
    r = p["stone"] = s.place(60, 16, 1.5, 0.4, name="step")
    r.fill("#9a958a")
    r.mottle(0.3, 0.3, 0.2)
    p.update(oh.swatches(s, dict(trim=st["trim"], under="#6a6255", dark="#241f1b", wood="#7a5b3e", iron="#2a2c2e", soot="#3a2a24", leaf="#4f6f3a")))
    if who == "quilts":
        r = p["stack"] = s.place(52, 36, 1.0, 0.66, name="folded quilts")
        for i in range(6):
            r.fill(QUILT[i], r.box(0, i * 0.11, 1.0, i * 0.11 + 0.11))
            r.fill("#f0e8d4", r.box(0, i * 0.11, 1.0, i * 0.11 + 0.02))
            for j in range(7):
                r.fill(QUILT[(i + j + 2) % 6], r.box(0.04 + j * 0.14, i * 0.11 + 0.04, 0.12 + j * 0.14, i * 0.11 + 0.09))
    elif who == "bait":
        r = p["cooler"] = s.place(64, 40, 0.95, 0.60, name="worm cooler")
        r.fill("#e9e6da")
        r.fill("#c0472c", r.box(0, 0.44, 0.95, 0.60))
        r.shade(r.box(0, 0.41, 0.95, 0.44), NIGHT, 0.6)
        r.letters("WORMS", 0.475, 0.12, 0.2, "#27333a", thick=0.22, thin=0.18, serif=False)
    else:
        r = p["pumpkin"] = s.place(96, 40, 2.4, 1.0, name="pumpkin skin")
        r.fill("#e8801c")
        r.shade(ramp(op.np.abs((r.X / 0.30) % 1 - 0.5), 0.3, 0.5), "#8a3c10", 0.65)
        r.light(ramp(r.Y, 0.45, 1.0) * ramp(r.noise(0.2, 0.3), 0.4, 0.7), "#ffd070", 0.35)
        r.mottle(0.1, 0.1, 0.12)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def pumpkin(k, p, x, z, rad, high, far, hits):
    """Eight sides and a top, narrower at the foot and the crown."""
    skin = p["pumpkin"]
    n = 4 if far else 8
    rings = ((0.0, 0.70), (high * 0.45, 1.0), (high, 0.55)) if not far else ((0.0, 0.85), (high, 0.75))
    pt = lambda i, y, f: (x + rad * f * math.sin(2 * math.pi * (i + 0.5) / n), y, z + rad * f * math.cos(2 * math.pi * (i + 0.5) / n))
    for (y0, f0), (y1, f1) in zip(rings, rings[1:]):
        for i in range(n):
            u = skin.uv(2.4 * i / 8, y0 / high, 2.4 * (i + 1) / 8, y1 / high)
            k.quad([pt(i, y0, f0), pt(i + 1, y0, f0), pt(i + 1, y1, f1), pt(i, y1, f1)], u)
    y, f = rings[-1]
    u = skin.uv(0.1, 0.6, 0.5, 0.95)
    for i in range(0, n, 4):
        for j in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 4, 7))[:(3 if n == 8 else 1)]:
            k.quad([pt(q, y, f) for q in j], u)
    if not far:
        k.box(x - 0.035, x + 0.035, high, high + 0.11, z - 0.035, z + 0.035, p["leaf"].uv(), "NSEWU")
    hits.append(((x, high / 2, z), (rad * 1.7, high, rad * 1.7)))


def outside(k, p, st, far, hits):
    who = st["who"]
    tr, dark = p["trim"].uv(), p["dark"].uv()
    p["front"].flat(k, 0.0, -4.0, 4.0, 0.0, EAVE)
    p["back"].flat(k, -7.0, -4.0, 4.0, 0.0, EAVE)
    for side, at in (("west", -4.0), ("east", 4.0)):
        p[side].flat(k, at, -7.0, 0.0, 0.0, WALL_TOP)
        p[side].gable(k, at, WALL_TOP, RIDGE)
    # the roof, its ridge let down in the middle
    ex = ((-4.25, 5.58, 7.96), (0.0, 5.54, 7.83), (4.25, 5.58, 7.96))          # x, eaves, ridge
    roof = p["roof"]
    for (x0, e0, r0), (x1, e1, r1) in zip(ex, ex[1:]):
        u0, u1 = x0 + 4.25, x1 + 4.25
        k.quad([(x0, e0, 0.3), (x1, e1, 0.3), (x1, r1, -3.5), (x0, r0, -3.5)], roof.uv(u0, 0, u1, 4.5))
        k.quad([(x1, e1, -7.3), (x0, e0, -7.3), (x0, r0, -3.5), (x1, r1, -3.5)], roof.uv(u0, 0, u1, 4.5))
        for z, d in ((0.3, 1), (-7.3, -1)):
            board_ = [(x0, e0 - 0.13, z), (x1, e1 - 0.13, z), (x1, e1, z), (x0, e0, z)]
            k.quad(board_ if d > 0 else [board_[1], board_[0], board_[3], board_[2]], tr)
            if not far:
                wall = z - 0.3 * d
                under = [(x0, e0 - 0.13, z), (x1, e1 - 0.13, z), (x1, e1 - 0.13, wall), (x0, e0 - 0.13, wall)]
                k.quad([under[3], under[2], under[1], under[0]] if d > 0 else [under[2], under[3], under[0], under[1]], p["under"].uv())
    for x, y_e, y_r, d in ((-4.25, 5.58, 7.96, -1), (4.25, 5.58, 7.96, 1)):     # a board up each edge of the gables
        for z in (0.3, -7.3):
            q = [(x, y_e - 0.18, z), (x, y_r - 0.18, -3.5), (x, y_r, -3.5), (x, y_e, z)]
            if (d > 0) != (z > -3.5):
                q = [q[1], q[0], q[3], q[2]]
            k.quad(q, tr)
    # the chimney
    brick = p["chimney"].uv()
    k.box(-3.9, -3.1, 7.3, 8.94, -4.0, -3.0, brick, "NSEW")
    k.box(-3.95, -3.05, 8.94, 9.08, -4.05, -2.95, p["soot"].uv(), "SW" if far else "NSEWU")
    k.box(-3.63, -3.37, 9.08, 9.43, -3.63, -3.37, p["soot"].uv(), "SW" if far else "NSEWU")
    # the step
    k.box(DOOR - 0.75, DOOR + 0.75, 0.0, 0.12, 0.0, 0.50, p["stone"].uv(), "SU" if far else "SEWU")

    # what is out, and what hangs out
    if who == "quilts":
        k.box(1.5, 3.3, 0.40, 0.48, 0.03, 0.45, p["wood"].uv(), "SU" if far else "NSEWUD")
        if not far:
            for x in (1.58, 3.18):
                k.box(x, x + 0.08, 0.0, 0.40, 0.08, 0.40, p["wood"].uv(), "NSEW")
        for x0, top in ((1.6, 0.98), (2.45, 0.78)):
            k.box(x0, x0 + 0.72, 0.48, top, 0.08, 0.42, p["stack"].uv(0, 0, 1.0, top - 0.48), "SU" if far else "SEWU")
        hits.append(((2.4, 0.49, 0.24), (1.8, 0.98, 0.44)))
    elif who == "bait":
        k.box(1.55, 2.55, 0.0, 0.60, 0.04, 0.50, p["cooler"].uv(), "SU" if far else "SEWU", uvs={"U": p["trim"].uv()})
        k.box(2.70, 3.20, 0.0, 0.72, 0.05, 0.50, p["wood"].uv(), "SU" if far else "SEWU", uvs={"U": dark})
        hits.append(((2.05, 0.30, 0.27), (1.0, 0.60, 0.46)))
        hits.append(((2.95, 0.36, 0.27), (0.50, 0.72, 0.45)))
    else:
        pumpkin(k, p, 1.35, 0.55, 0.52, 0.70, far, hits)
        pumpkin(k, p, 2.45, 0.40, 0.36, 0.50, far, hits)
        pumpkin(k, p, -3.45, 0.38, 0.32, 0.44, far, hits)
        if not far:
            pumpkin(k, p, 3.20, 0.34, 0.24, 0.32, far, hits)


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    oh.bake(k, strength=0.28 if far else 0.55, inset=1.5 if far else 0.5)
    return k


def today_solid(name):
    """The solid shape of today's oxgate_house_old. art/oxgate.py builds its whole kit as it is run, so it is run as far
    as this one house and stopped. (oh.houses() wants a script per model.)"""
    import bpy
    import runpy

    class Done(Exception):
        pass
    kept = {}
    export, preview = oc.export, oc.preview

    def catch(made, parts, notes=""):
        if made == "oxgate_house_old":
            kept["parts"] = parts
            raise Done
        return {"size_m": (1, 1, 1)}
    oc.export, oc.preview = catch, lambda *a, **k: None
    try:
        runpy.run_path(os.path.join(HERE, "oxgate.py"))
    except Done:
        pass
    finally:
        oc.export, oc.preview = export, preview
    seen, solid = kept["parts"]
    seen.bm.free()
    bpy.data.objects.remove(seen.obj)
    solid.finish()
    solid.obj.data.materials.clear()
    return solid.obj


def build():
    root = os.path.dirname(HERE)
    only = os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None
    for tail, st in STYLES.items():
        if only is not None and tail not in only:
            continue
        name = NAME + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")
        solid = today_solid(name)
        s, p = paint(st, png)
        hits = []
        k = model(s, p, st, False, hits)
        k.make(name, png)
        oh.solid_boxes(solid, hits)
        solid.name = "solid-colonly"
        op.export_painted(name, root, "The painted Oxgate house on the Street, its door shut. One role, `painted`, in its own colours: "
                          "not for a block to tint. Same solid shape as oxgate_house_old, and %d things left outside." % len(hits))
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        model(s, p, st, True, []).make(name + "_far", small)
        op.export_painted(name + "_far", root, "From far off: the same picture a quarter the size, one surface. No solid shape.")
        oc.reset()


if __name__ == "__main__":
    build()
