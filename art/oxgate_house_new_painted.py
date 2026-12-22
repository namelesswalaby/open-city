"""The painted new house on Oxgate's Street: today's `oxgate_house_new` (8 x 7 m, brick to 3 m, fresh boards to 5.6 m, a
straight slate ridge near 8 m) drawn the painted way, in three paintings, each with somebody else living in it.

    oxgate_house_new_painted      a cobbler: a great boot for a sign, shoes in the windows and hung by their laces
    oxgate_house_new_painted_b    a florist: flowers in every window and box, buckets of them by the wall
    oxgate_house_new_painted_c    a chess player: a board on the wall, giant pieces in the windows, a game by post

The front and back doors are shut and every pane is solid, as today, so there are no rooms to draw. Same walls and solid
shape as today's model (art/oxgate.py, not changed); what is left outside is not solid. Each has a far copy.

Run with:  python3 art/build.py oxgate_house_new_painted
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
import oxgate_house_old_painted as old
from oc_house import Wall
from oc_painter import NIGHT, SOOT, Sheet, Skin, mix, ramp

NAME = "oxgate_house_new_painted"
GROUND, EAVE, WALL_TOP, RIDGE, DOOR = 3.0, 5.6, 5.77, 8.00, -2.2

STYLES = {
    "": dict(who="cobbler", seed=1931, brick="#a85a3c", boards="#efe3c2", trim="#fbf7ea", roof="#454a54", door="#2f5a3a", cloth="#f3ead6"),
    "_b": dict(who="florist", seed=1937, brick="#9c5248", boards="#cfe0d0", trim="#fbf7ee", roof="#4a4648", door="#c85a78", cloth="#f8e4e0"),
    "_c": dict(who="chess", seed=1943, brick="#8a5a48", boards="#d8d4cc", trim="#f6f4ec", roof="#3e4046", door="#2b2c33", cloth="#e8e0c8"),
}
BLOOM = ("#d83a5a", "#f0b020", "#8a4ab0", "#f06a20", "#e86090", "#4a70c0")


# ------------------------------------------------------------------ their things
def boot(r, x, y, s, c):
    r.fill("#1c120c", r.poly([(x - 0.36 * s, y - 0.05 * s), (x + 0.55 * s, y - 0.05 * s), (x + 0.55 * s, y + 0.05 * s), (x - 0.36 * s, y + 0.05 * s)]))
    r.fill(c, r.box(x - 0.33 * s, y + 0.04 * s, x + 0.02 * s, y + 0.75 * s))
    r.fill(c, r.oval(x + 0.20 * s, y + 0.18 * s, 0.34 * s, 0.17 * s))
    r.fill(c, r.box(x - 0.33 * s, y + 0.03 * s, x + 0.20 * s, y + 0.32 * s))
    r.fill(mix(c, "#000000", 0.4), r.box(x - 0.36 * s, y + 0.70 * s, x + 0.05 * s, y + 0.80 * s))
    for i in range(4):
        r.fill("#f2e2b0", r.line(x - 0.08 * s, y + (0.35 + i * 0.1) * s, x + 0.04 * s, y + (0.40 + i * 0.1) * s, 0.022 * s))


def bunch(r, x, y, s, turn=0):
    for i in range(7):
        a, b = x + math.cos(i * 2.4) * s * 0.5, y + s * (0.55 + 0.3 * math.sin(i * 1.7))
        r.fill("#4f8a3c", r.line(x, y, a, b, s * 0.07))
        r.fill(BLOOM[(i + turn) % len(BLOOM)], r.oval(a, b, s * 0.19, s * 0.19))
        r.fill("#f8e8a0", r.oval(a, b, s * 0.06, s * 0.06))


def pawn(r, x, y, s, c, kind):
    r.fill(c, r.box(x - 0.22 * s, y, x + 0.22 * s, y + 0.10 * s))
    r.fill(c, r.poly([(x - 0.15 * s, y + 0.10 * s), (x + 0.15 * s, y + 0.10 * s), (x + 0.07 * s, y + 0.55 * s), (x - 0.07 * s, y + 0.55 * s)]))
    if kind == 0:
        r.fill(c, r.oval(x, y + 0.66 * s, 0.14 * s, 0.14 * s))
    elif kind == 1:
        r.fill(c, r.box(x - 0.17 * s, y + 0.53 * s, x + 0.17 * s, y + 0.70 * s))
        for d in (-0.13, 0.0, 0.13):
            r.fill(c, r.box(x + (d - 0.04) * s, y + 0.70 * s, x + (d + 0.04) * s, y + 0.80 * s))
    else:
        r.fill(c, r.oval(x, y + 0.63 * s, 0.11 * s, 0.13 * s))
        r.fill(c, r.box(x - 0.025 * s, y + 0.72 * s, x + 0.025 * s, y + 0.92 * s))
        r.fill(c, r.box(x - 0.09 * s, y + 0.80 * s, x + 0.09 * s, y + 0.85 * s))


def chessboard(w, a, y, size):
    r, x, b = w.r, w.x(a), y - w.y0
    r.fill("#5a3a20", r.box(x - size / 2 - 0.08, b - size / 2 - 0.08, x + size / 2 + 0.08, b + size / 2 + 0.08))
    q = size / 8
    for i in range(8):
        for j in range(8):
            r.fill("#f0e4c4" if (i + j) % 2 else "#4a3a30", r.box(x - size / 2 + i * q, b - size / 2 + j * q, x - size / 2 + (i + 1) * q, b - size / 2 + (j + 1) * q))
    for i, j, c, k in ((0, 0, "#f8f8f0", 1), (4, 0, "#f8f8f0", 2), (3, 2, "#f8f8f0", 0), (5, 3, "#f8f8f0", 0), (2, 5, "#14100e", 0), (4, 7, "#14100e", 2), (7, 7, "#14100e", 1)):
        pawn(r, x - size / 2 + (i + 0.5) * q, b - size / 2 + j * q + q * 0.08, q * 1.05, c, k)


# ------------------------------------------------------------------ the walls
def walls(w, st):
    r = w.r
    w.boards("#eeeade", 0.25, 0.08)
    r.shade(1.0, st["boards"])
    op.brick(r.cut(0, 0, r.mw, GROUND, r.name + " brick"), st["brick"], course=0.12, length=0.36, lively=0.35)
    w.band(GROUND - 0.08, GROUND + 0.09, "#6e3a2a")
    r.shade((1 - ramp(r.Y, 0.0, 0.4)) * (0.5 + 0.6 * r.noise(0.5, 0.35)), SOOT, 0.3)


def front(w, st):
    who, r = st["who"], w.r
    walls(w, st)
    low = dict(cobbler=("roller:0.25", "lace"), florist=("sheet:flowers", "lace"), chess=("blind:0.3", "none"))[who]
    up = dict(cobbler=("lace", "drape", "roller:0.45"), florist=("sheet:flowers", "lace", "sheet:flowers"), chess=("blind:0.4", "drape", "roller:0.3"))[who]
    for i, x in enumerate((0.6, 2.6)):
        old.lintels(w, x, 1.2, 2.2, 0.9)
        w.window(x, 0.9, 2.2, 1.2, st, hang=low[i], lights=2, glow=0.3 if i == 0 else 0.0, name="ground window")
    for i, x in enumerate((-2.4, 0.0, 2.4)):
        w.window(x, 3.7, 5.0, 1.0, st, hang=up[i], life=("lamp",) if i == 1 else (), name="upper window")
    old.lintels(w, DOOR, 1.1, 2.2 - 0.18, -1.0)
    x = w.x(DOOR)
    r.fill(st["trim"], r.box(x - 0.66, 0, x + 0.66, 2.30))
    r.shade(r.box(x - 0.55, 0, x + 0.55, 2.2), NIGHT, 0.6)
    op.door(r.cut(x - 0.53, 0.0, x + 0.53, 2.17, "front door"), 0, 0, 1.06, 2.17, st["door"], lights=False)
    y = 0.96
    if who == "cobbler":
        r.fill("#3a3428", w.box(-0.75, 0.0 - 0.02, 3.06, 3.10))                      # a rail, pairs hung from it by their laces
        for i, a in enumerate((-0.55, -0.2)):
            boot(r, w.x(a), 2.45 - 0.14 * i, 0.38, ("#6a3a20", "#a8402f")[i])
            r.fill("#e8d8a0", r.line(w.x(a), 2.75 - 0.14 * i, w.x(a), 3.07, 0.015))
        for i, a in enumerate((0.25, 0.95, 2.25, 2.95)):
            boot(r, w.x(a) - 0.06, y + 0.03, 0.34, ("#6a3a20", "#1f1a18", "#a8702c", "#7a2a20")[i])
        boot(r, w.x(1.55), 2.55, 1.0, "#8a4a24")                                     # the sign: a boot as big as a child
        old.board(w, -0.0, 3.40, 2.0, 0.42, (("SHOES MENDED", 0.16),), "#f8ecc8", "#3a2410")
    elif who == "florist":
        for i, a in enumerate((0.6, 2.6)):
            for j in range(3):
                bunch(r, w.x(a - 0.36 + j * 0.36), y, 0.28, i * 3 + j)
        for i, a in enumerate((-2.4, 0.0, 2.4)):
            r.fill("#6b4529", w.box(a - 0.62, a + 0.62, 3.46, 3.68))
            for j in range(4):
                bunch(r, w.x(a - 0.42 + j * 0.28), 3.62, 0.24, i + j * 2)
        for a, c in ((-1.3, 2), (-0.35, 4)):
            bunch(r, w.x(a), 0.45, 0.45, c)
            r.fill("#8a9498", r.poly([(w.x(a) - 0.17, 0.02), (w.x(a) + 0.17, 0.02), (w.x(a) + 0.23, 0.50), (w.x(a) - 0.23, 0.50)]))
        oh.ivy(w, -3.75, -3.0, 0.0, 3.1, colour="#4f7a34")
        old.board(w, -0.65, 2.66, 1.55, 0.48, (("FLOWERS", 0.19),), "#fbf0e8", "#8a2a4a")
    else:
        chessboard(w, 1.6, 2.72, 0.86)
        for i, a in enumerate((0.2, 1.0, 2.2, 3.0)):
            pawn(r, w.x(a), y, (0.55, 0.45, 0.45, 0.62)[i], ("#f8f8f0", "#181210")[i % 2], (2, 0, 1, 0)[i])
        for i, a in enumerate((-2.4, 2.4)):
            pawn(r, w.x(a), 3.76, 0.9, ("#181210", "#f8f8f0")[i], (1, 2)[i])
        old.board(w, -0.55, 3.34, 1.75, 0.55, (("CHESS BY MAIL", 0.14), ("YOUR MOVE", 0.12)), "#f4f0e0", "#26262c")
    oh.lantern(w, -1.32, 1.95)
    oh.number(w, dict(cobbler="22", florist="24", chess="26")[who], -2.2, 2.33, "#2b2825", 0.17)
    w.corners(st["trim"], 0.13)
    w.drips(((0.6, 0.7, 0.3), (2.6, 0.7, 0.3), (-3.5, 2.9, 0.3)))
    r.shade(ramp(r.Y, EAVE - 0.5, EAVE), SOOT, 0.35)


def back(w, st):
    who, r = st["who"], w.r
    walls(w, st)
    old.lintels(w, -1.5, 1.2, 2.2, 0.9)
    w.window(-1.5, 0.9, 2.2, 1.2, st, hang=dict(cobbler="roller:0.35", florist="lace", chess="blind:0.7")[who], lights=2, name="back window")
    for i, x in enumerate((-1.5, 1.5)):
        w.window(x, 3.7, 5.0, 1.0, st, hang=dict(cobbler=("blind:0.5", "lace"), florist=("lace", "sheet:flowers"), chess=("roller:0.6", "drape"))[who][i],
                 name="back upper window")
    x = w.x(2.0)
    r.fill(st["trim"], r.box(x - 0.58, 0, x + 0.58, 2.20))
    op.door(r.cut(x - 0.48, 0.0, x + 0.48, 2.09, "back door"), 0, 0, 0.96, 2.09, st["door"], lights=False)
    if who == "cobbler":
        for i in range(5):
            boot(r, w.x(-3.2 + i * 0.55), 0.04, 0.34, ("#6a3a20", "#1f1a18")[i % 2])
    elif who == "florist":
        for i in range(4):
            bunch(r, w.x(-3.3 + i * 0.6), 0.25, 0.4, i)
            r.fill("#b0603a", r.box(w.x(-3.3 + i * 0.6) - 0.15, 0.0, w.x(-3.3 + i * 0.6) + 0.15, 0.28))
    else:
        chessboard(w, 0.4, 1.6, 0.9)
    oh.meter(w, 3.3, 1.2)
    w.pipe(-3.6, 0.05, EAVE - 0.1)
    w.corners(st["trim"], 0.13)
    r.shade(ramp(r.Y, EAVE - 0.5, EAVE), SOOT, 0.35)


def end(w, st, side):
    who, r = st["who"], w.r
    walls(w, st)
    w.corners(st["trim"], 0.13, WALL_TOP)
    r.shade(ramp(r.Y + op.np.abs(r.X - r.mw / 2) * (RIDGE - WALL_TOP) / 3.5, RIDGE - 0.5, RIDGE), SOOT, 0.4)
    x = r.mw / 2
    r.fill(st["trim"], r.oval(x, 6.45, 0.38, 0.38))
    r.fill("#1f2a30", r.oval(x, 6.45, 0.29, 0.29))
    r.fill(st["trim"], r.box(x - 0.02, 6.16, x + 0.02, 6.74))
    r.fill(st["trim"], r.box(x - 0.29, 6.43, x + 0.29, 6.47))
    if side == "west":
        if who == "cobbler":
            boot(r, w.x(-3.5), 3.5, 1.7, "#8a4a24")
        elif who == "florist":
            bunch(r, w.x(-3.5), 3.3, 1.5, 1)
        else:
            chessboard(w, -3.5, 4.1, 1.8)
    elif who == "florist":
        oh.ivy(w, -6.8, -4.6, 0.0, 4.2, colour="#4f7a34")
    w.drips(((-5.2, 2.9, 0.4), (-2.0, 5.5, 0.5)))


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
    oh.roofing(p["roof"], st["roof"], row=0.24, mend=0, moss=0.05)
    p["chimney"] = s.place(50, 100, 1.0, 2.0, name="chimney")
    op.brick(p["chimney"], st["brick"], course=0.12, length=0.33, lively=0.4)
    p["chimney"].shade(ramp(p["chimney"].Y, 1.4, 2.0), SOOT, 0.35)
    r = p["stone"] = s.place(60, 16, 1.5, 0.4, name="step")
    r.fill("#a8a296")
    r.mottle(0.3, 0.3, 0.15)
    p.update(oh.swatches(s, dict(trim=st["trim"], under="#7a7264", dark="#241f1b", wood="#7a5b3e", iron="#2a2c2e", soot="#3a2a24",
                                 leather="#8a4a24", bucket="#8a9498", white="#f4f0e4", black="#1c1614")))
    if who == "florist":
        r = p["blooms"] = s.place(64, 32, 1.0, 0.5, name="flowers")
        r.fill("#4f8a3c")
        for i in range(16):
            a, b = 0.07 + (i % 8) * 0.125, 0.14 + (i // 8) * 0.22 + 0.04 * (i % 3)
            r.fill(BLOOM[(i * 5) % 6], r.oval(a, b, 0.07, 0.08))
            r.fill("#f8e8a0", r.oval(a, b, 0.022, 0.025))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def outside(k, p, st, far, hits):
    who = st["who"]
    tr = p["trim"].uv()
    p["front"].flat(k, 0.0, -4.0, 4.0, 0.0, EAVE)
    p["back"].flat(k, -7.0, -4.0, 4.0, 0.0, EAVE)
    for side, at in (("west", -4.0), ("east", 4.0)):
        p[side].flat(k, at, -7.0, 0.0, 0.0, WALL_TOP)
        p[side].gable(k, at, WALL_TOP, RIDGE)
    oh.gable_roof(k, p["roof"], p["trim"], "x", -3.5, -4.25, 4.25, 3.8, 5.55, 8.02, thick=0.14, far=far, board=0.14)
    brick = p["chimney"].uv()
    k.box(-3.9, -3.1, 7.3, 8.94, -4.0, -3.0, brick, "NSEW")
    k.box(-3.95, -3.05, 8.94, 9.08, -4.05, -2.95, p["soot"].uv(), "SW" if far else "NSEWU")
    k.box(-3.63, -3.37, 9.08, 9.43, -3.63, -3.37, p["soot"].uv(), "SW" if far else "NSEWU")
    k.box(DOOR - 0.75, DOOR + 0.75, 0.0, 0.12, 0.0, 0.50, p["stone"].uv(), "SU" if far else "SEWU")
    # what is left out: shallow, against the wall, walked through (the placer wants no new solid on a house with no way in)
    if who == "cobbler":
        k.box(1.3, 3.2, 0.36, 0.46, 0.02, 0.30, p["wood"].uv(), "SU" if far else "NSEWUD")        # his bench, boots on it
        if not far:
            for x in (1.38, 3.04):
                k.box(x, x + 0.08, 0.0, 0.36, 0.04, 0.28, p["wood"].uv(), "NSEW")
            for i, x in enumerate((1.45, 2.05, 2.65)):
                leather = p["leather" if i != 1 else "black"].uv()
                k.box(x, x + 0.16, 0.46, 0.80, 0.06, 0.26, leather, "SEWU")
                k.box(x + 0.16, x + 0.36, 0.46, 0.58, 0.06, 0.26, leather, "SEU")
    elif who == "florist":
        for i, x in enumerate((-1.3, -0.35, 1.6, 2.9)):
            h = (0.45, 0.35, 0.55, 0.40)[i]
            k.box(x - 0.17, x + 0.17, 0.0, h, 0.02, 0.30, p["bucket"].uv(), "SU" if far else "SEWU")
            k.quad([(x - 0.26, h, 0.28), (x + 0.26, h, 0.28), (x + 0.26, h + 0.36, 0.18), (x - 0.26, h + 0.36, 0.18)], p["blooms"].uv(0, 0, 0.5, 0.5))
    else:
        for i, x in enumerate((1.3, 2.9)):                                        # two pieces off the big set, by the wall
            c = p["white" if i else "black"].uv()
            k.box(x - 0.15, x + 0.15, 0.0, 0.14, 0.02, 0.30, c, "SU" if far else "SEWU")
            k.box(x - 0.08, x + 0.08, 0.14, 0.72, 0.08, 0.24, c, "S" if far else "SEW")
            k.box(x - 0.13, x + 0.13, 0.72, 0.95, 0.04, 0.28, c, "SU" if far else "NSEWUD")


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far, hits)
    oh.bake(k, strength=0.28 if far else 0.55, inset=1.5 if far else 0.5)
    return k


def build():
    root = os.path.dirname(HERE)
    only = os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None
    for tail, st in STYLES.items():
        if only is not None and tail not in only:
            continue
        name = NAME + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")
        solid = old.today_solid(name, "oxgate_house_new")
        s, p = paint(st, png)
        hits = []
        k = model(s, p, st, False, hits)
        k.make(name, png)
        solid.name = "solid-colonly"
        op.export_painted(name, root, "The painted new Oxgate house on the Street (a %s's). One role, `painted`, in its own colours: not for a block to "
                          "tint. Same solid shape as oxgate_house_new." % st["who"])
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        model(s, p, st, True, []).make(name + "_far", small)
        op.export_painted(name + "_far", root, "From far off: the same picture a quarter the size, one surface. No solid shape.")
        oc.reset()


if __name__ == "__main__":
    build()
