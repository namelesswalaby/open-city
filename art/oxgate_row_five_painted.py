"""The painted Oxgate row of five: today's `oxgate_row_five` (27.4 x 9.6 m, five attached two-storey homes of unequal
widths 5.3, 5.7, 5.0, 5.5 and 5.9 m with stepping eaves, brick fire walls, front bay and wall gable, shared porch,
glassed-in sun porch, shed dormer and pale-blue sided end home with wrap-around porch) drawn the painted way.

Same footprint, solid shape, doors, porches, steps and walk-in ground-floor rooms across all five homes as today's
model, which is not changed. All five fronts, backs, ends, windows, curtains, wallpaper and roof shingles are painted
into one 1024 x 1024 image; rooms are in their own `inside` node, and `<name>_far` is built beside it in one surface.

Run with:  python3 art/build.py oxgate_row_five_painted
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import oc_house as oh
import oc_painter as op
from oc_game import wall_pieces
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, flip, mix, ramp

WIDTHS = [5.3, 5.7, 5.0, 5.5, 5.9]
LEN = sum(WIDTHS)  # 27.4
BOUND = [-LEN / 2]
for _w in WIDTHS:
    BOUND.append(BOUND[-1] + _w)
WZ = 9.6
N, S = -WZ / 2, WZ / 2
T, PT, IT = 0.25, 0.25, 0.12
BASE, FY = -0.35, 0.45
CEIL = FY + 2.70   # 3.15
UP = CEIL + 0.25   # 3.40
EB = UP + 2.40     # 5.80
RISE, OV = 2.20, 0.30
GS, GH = FY + 0.85, FY + 2.25
US, UH = UP + 0.75, UP + 2.00
DH = FY + 2.20

HOMES = [
    dict(stair="l", zmid=0.6, door=4.075, mid=2.9, back=2.0, fw=[(1.9, 1.6)], bw=[(3.8, 1.2)],
         fu=[(1.4, 1.0), (3.6, 1.0)], bu=[(2.0, 1.0)], eave=0.00, wall="brick", door_c="#3e6048",
         trim="#bdb5a3", cornice="#6f3f33", floor="floor_a", inside="wall_a"),
    dict(stair="l", zmid=0.2, door=4.65, mid=3.0, back=3.6, fw=[], bw=[(1.9, 1.4)],
         fu=[], bu=[(1.9, 1.1), (4.4, 0.7)], eave=0.35, wall="brick", door_c="#7c2f2a",
         trim="#bdb5a3", cornice="#6f3f33", floor="floor_c", inside="wall_c"),
    dict(stair="r", zmid=0.9, door=3.95, mid=2.5, back=1.9, fw=[(1.9, 1.8)], bw=[(3.7, 1.0)],
         fu=[(2.3, 1.2), (0.75, 0.6)], bu=[(2.0, 1.0)], eave=0.10, wall="cream", door_c="#34557a",
         trim="#bdb5a3", cornice="#ece6d6", floor="floor_b", inside="wall_b"),
    dict(stair="l", zmid=0.4, door=1.6, mid=3.4, back=4.2, fw=[(4.0, 1.3)], bw=[(1.9, 1.2)],
         fu=[(1.6, 0.9), (4.0, 1.2)], bu=[(1.5, 0.8), (3.8, 1.1)], eave=0.45, wall="brick_dark", door_c="#c9a43c",
         trim="#bdb5a3", cornice="#94503d", floor="floor_a", inside="wall_a"),
    dict(stair="r", zmid=0.0, door=1.0, mid=3.0, back=2.0, fw=[(3.6, 2.0)], bw=[(4.0, 1.6)],
         fu=[(1.0, 1.0), (3.6, 1.6)], bu=[(1.5, 1.0), (4.0, 1.0)], eave=0.20, wall="siding", door_c="#f1efe8",
         trim="#ece6d6", cornice="#ece6d6", floor="floor_b", inside="wall_b"),
]
for _i, _h in enumerate(HOMES):
    _h["x0"], _h["x1"] = BOUND[_i], BOUND[_i + 1]
    _h["in0"] = _h["x0"] + (T if _i == 0 else PT / 2)
    _h["in1"] = _h["x1"] - (T if _i == 4 else PT / 2)
    _h["Wi"] = _h["in1"] - _h["in0"]
    _h["E"] = EB + _h["eave"]

MAX_E = max(h["E"] for h in HOMES) + 0.05  # 6.30

STYLES = {"": dict(seed=4519)}


def X(h, a):
    return h["in0"] + a if h["stair"] == "l" else h["in1"] - a


def span(h, a0, a1):
    xa, xb = X(h, a0), X(h, a1)
    return (min(xa, xb), max(xa, xb))


def clad_home_slice(w, h, idx):
    """Paint one home's slice [x0..x1] onto the shared front or back row Wall."""
    r = w.r
    ux0, ux1 = w.span(h["x0"], h["x1"])
    sub = r.cut(ux0, 0.0, ux1, h["E"] - w.y0, "%s home %d" % (w.r.name, idx + 1))
    if h["wall"] == "brick":
        op.brick(sub, "#94503d")
    elif h["wall"] == "brick_dark":
        op.brick(sub, "#6f3f33")
    elif h["wall"] == "cream":
        # Painted-over brick: courses show through faintly
        op.brick(sub, "#d9cfb2", mortar="#cbc0a2", lively=0.18)
        sub.fill("#dfd5ba", ramp(sub.noise(1.1, 0.8), 0.35, 0.75), 0.45)
    else:
        op.siding(sub, "#9db4c4", board=0.18, worn=0.28)
        for a, b in ((0.0, 0.13), (sub.mw - 0.13, sub.mw)):
            sub.fill("#ece6d6", sub.box(a, FY - w.y0, b, sub.mh - 0.24))

    # Stone footing & water table
    foot_h = FY - 0.08 - w.y0
    sub.fill("#76716a", sub.box(0, 0, sub.mw, foot_h))
    sub.shade(sub.box(0, 0, sub.mw, foot_h) * sub.noise(0.5, 0.25), STAIN, 0.4)
    sub.fill("#bdb5a3", sub.box(0, foot_h, sub.mw, FY - w.y0))
    sub.light(sub.box(0, FY - 0.03 - w.y0, sub.mw, FY - w.y0), "#fffdf0", 0.35)

    # Cornice band at top of this home's eaves
    ch0 = h["E"] - 0.26 - w.y0
    sub.fill(h["cornice"], sub.box(0, ch0, sub.mw, sub.mh))
    sub.shade(sub.box(0, ch0 - 0.08, sub.mw, ch0), SOOT, 0.55)
    if idx == 0 and w.way == "south":
        for dx in np.arange(0.14, sub.mw - 0.1, 0.30):
            sub.fill("#6f3f33", sub.box(dx, ch0 - 0.12, dx + 0.14, ch0 - 0.02))
    # Party-line mortar seam & weathering
    sub.shade(sub.box(0, FY - w.y0, 0.04, sub.mh), SOOT, 0.35)
    sub.shade((1 - ramp(sub.Y, 0.0, 1.0)) * (0.4 + 0.6 * sub.noise(0.5, 0.35)), SOOT, 0.38)


def paint_row_wall(w, is_front):
    hangs = ("lace", "drape", "blind:0.4", "roller:0.45", "sheet:stripes", "lace", "blind:0.55", "drape")
    lives = (("plant",), (), ("lamp",), ("cat",), ("drawings",), ("bottles",), (), ("cooler",))
    for i, h in enumerate(HOMES):
        clad_home_slice(w, h, i)
        wst = dict(trim=h["trim"], sash="#f0ede4", cloth=("#f3ead6", "#d8c08a", "#e6dfd0", "#c9b49a", "#eff2f5")[i])
        if is_front:
            w.doorway(X(h, h["door"]), 1.10, FY, DH, dict(trim="#ece6d6" if i != 3 else "#3d4a40"),
                      "front door %d" % (i + 1), hall="#4a3d31")
            if i == 1:
                w.doorway(X(h, 2.0), 2.00, FY + 0.50, GH, wst, "home 2 bay opening", hall="#3d332a")
            for k, (a, wd) in enumerate(h["fw"]):
                w.window(X(h, a), GS, GH, wd, wst, hang=hangs[(i + k) % len(hangs)],
                         life=lives[(i * 2 + k) % len(lives)], lights=3 if wd > 1.9 else (2 if wd > 1.5 else 1),
                         glow=0.35 if i % 2 == 0 else 0.15, name="front win %d %d" % (i + 1, k + 1), cross=True)
            for k, (a, wd) in enumerate(h["fu"]):
                w.window(X(h, a), US, UH, wd, wst, hang=hangs[(i * 3 + k + 1) % len(hangs)],
                         life=lives[(i + k + 3) % len(lives)], lights=2 if wd >= 1.15 else 1,
                         glow=0.30 if (i + k) % 2 else 0.0, name="front up win %d %d" % (i + 1, k + 1), cross=True)
            oh.lantern(w, X(h, h["door"]) + (0.78 if h["stair"] == "r" else -0.78), DH - 0.10)
        else:
            w.doorway(X(h, h["back"]), 1.00, FY, DH, dict(trim="#ece6d6"), "back door %d" % (i + 1), hall="#483b30")
            for k, (a, wd) in enumerate(h["bw"]):
                w.window(X(h, a), GS, GH, wd, wst, hang=hangs[(i + k + 2) % len(hangs)],
                         lights=2 if wd >= 1.4 else 1, glow=0.3, name="back win %d %d" % (i + 1, k + 1), cross=True)
            for k, (a, wd) in enumerate(h["bu"]):
                w.window(X(h, a), US, UH, wd, wst, hang=hangs[(i * 2 + k + 4) % len(hangs)],
                         lights=1, glow=0.2 if k == 0 else 0.0, name="back up win %d %d" % (i + 1, k + 1), cross=True)
            oh.meter(w, X(h, h["back"]) + (0.85 if i % 2 == 0 else -0.85), 1.30)
        if i in (0, 2, 4):
            w.pipe(h["x1"] - 0.18, 0.05, h["E"] - 0.26, "#8f8a7e")


def paint_end_wall(w, is_east):
    r = w.r
    h = HOMES[4] if is_east else HOMES[0]
    top_e = h["E"]
    if is_east:
        op.siding(r, "#9db4c4", board=0.18, worn=0.3)
        w.corners("#ece6d6", 0.14, top_e)
    else:
        op.brick(r, "#94503d")
    foot = w.box(w.a0, w.a1, BASE, FY - 0.08)
    r.fill("#76716a", foot)
    w.band(FY - 0.08, FY, "#bdb5a3")
    wst = dict(trim=h["trim"], sash="#f0ede4", cloth="#f0e6d2")
    if is_east:
        w.window(2.0, GS, GH, 1.1, wst, hang="lace", lights=1, glow=0.3, name="east ground win 1", cross=True)
        w.window(-3.8, GS + 0.4, GH, 0.9, wst, hang="blind:0.5", lights=1, name="east ground win 2")
        w.window(3.0, US, UH, 1.0, wst, hang="drape", lights=1, name="east up win 1", cross=True)
        w.window(-2.0, US, UH, 0.8, wst, hang="lace", lights=1, name="east up win 2")
    else:
        w.window(2.6, GS, GH, 1.1, wst, hang="drape", lights=1, glow=0.25, name="west ground win 1", cross=True)
        w.window(-3.3, GS, GH, 1.0, wst, hang="roller:0.4", lights=1, name="west ground win 2", cross=True)
        w.window(0.9, US, UH, 0.9, wst, hang="lace", lights=1, name="west up win 1", cross=True)
        oh.ivy(w, 1.2, 4.5, 0.0, 3.1)
    w.grime(top_e, foot=0.40)


def paint(st, png):
    s = Sheet(1024, 768, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", BOUND[0], BOUND[5], BASE, MAX_E, 768, "front row")
    paint_row_wall(p["front"], is_front=True)
    p["back"] = Wall(s, "north", BOUND[0], BOUND[5], BASE, MAX_E, 712, "back row")
    paint_row_wall(p["back"], is_front=False)

    p["west"] = Wall(s, "west", N, S, BASE, HOMES[0]["E"] + RISE, 212, "west end")
    paint_end_wall(p["west"], is_east=False)
    p["east"] = Wall(s, "east", N, S, BASE, HOMES[4]["E"] + RISE, 212, "east end")
    paint_end_wall(p["east"], is_east=True)

    # Home 2 front wall gable + upper window + bay triple window
    r = p["h2_gable"] = s.place(76, 112, 2.60, 3.85, name="home 2 wall gable")
    op.brick(r, "#94503d")
    wq = r.cut(0.45, 0.15, 2.15, 1.72, "home 2 gable main window")
    oh.window(wq, dict(trim="#bdb5a3", sash="#f0ede4", cloth="#f3ead6"), hang="lace", lights=2, glow=0.35, cross=True)
    aq = r.cut(0.92, 2.10, 1.68, 2.95, "home 2 attic window")
    oh.window(aq, dict(trim="#bdb5a3", sash="#f0ede4", cloth="#f3ead6"), hang="blind:0.4", lights=1)

    r = p["bay_win"] = s.place(72, 62, 2.00, 1.75, name="home 2 bay window")
    oh.window(r, dict(trim="#bdb5a3", sash="#f0ede4", cloth="#f3ead6"), hang="drape", life=("plant",), lights=3, glow=0.4, cross=True)

    # Home 4 shed dormer front (3.0 x 0.96 m, 2 windows above roof slope) & glassed-in sun porch wall (2.4 x 2.42 m)
    r = p["dormer4"] = s.place(84, 28, 3.00, 0.96, name="home 4 shed dormer")
    op.brick(r, "#6f3f33")
    for cx in (0.75, 2.25):
        dq = r.cut(cx - 0.50, 0.14, cx + 0.50, 0.84, "dormer4 win %d" % round(cx * 10))
        oh.window(dq, dict(trim="#ece6d6", sash="#f0ede4", cloth="#e9e2d0"), hang="lace", lights=1, glow=0.3)

    r = p["sunporch"] = s.place(76, 76, 2.40, 2.42, name="home 4 sun porch")
    op.brick(r, "#6f3f33")
    r.fill("#3d4a40", r.box(0, 0.88, r.mw, r.mh))
    for i in range(4):
        a = 0.08 + i * 0.57
        op.pane(r, a, 0.96, a + 0.49, 2.26, seed_x=i * 1.3, warm=0.35)
        r.fill("#f0ede4", r.box(a, 1.58, a + 0.49, 1.63))

    # Roofs, brick, porch railings, steps, deck
    r = p["roof_a"] = s.place(192, 136, 5.9, 4.2, name="slate roof")
    oh.roofing(r, "#3f3b39", row=0.22, tab=0.32, mend=2, moss=0.2)
    r = p["roof_b"] = s.place(176, 128, 5.5, 4.0, name="brown shingle roof")
    oh.roofing(r, "#5a4a40", row=0.22, tab=0.34, mend=1, moss=0.25)

    r = p["brick"] = s.place(72, 72, 2.0, 2.0, name="brick work")
    op.brick(r, "#94503d")
    r = p["rail"] = s.place(96, 36, 2.4, 0.90, name="porch railing")
    oh.railing(r, "#ece6d6", step=0.14, kind="stick")
    r = p["deck"] = s.place(80, 64, 2.5, 2.0, name="porch deck")
    oh.planks(r, "#7d7568", 0.14, 0.45)

    # Doors (5 front/back colours + inner stair door)
    for i, h in enumerate(HOMES):
        r = p["door_%d" % i] = s.place(40, 84, 1.04, 2.16, name="home %d door" % (i + 1))
        op.door(r, 0, 0, r.mw, r.mh, h["door_c"], glass=True, lights=False)

    # Indoor wallpapers (with shut stair door option!), floors & kitchen cabinet face
    for key, base_c, dado_c, art in (("wall_a", "#e8e0cf", "#c8beaa", (("landscape", 1.0, 1.7),)),
                                     ("wall_b", "#dfe3d8", "#bfc6b8", (("family", 1.1, 1.7),)),
                                     ("wall_c", "#efe1c8", "#cfbda0", (("clock", 1.2, 1.8), ("mirror", 2.2, 1.6)))):
        r = p[key] = s.place(108, 98, 3.0, 2.70, name="indoor " + key)
        oh.papered(r, base_c, dado=dado_c, hang=art)

    r = p["stair_side"] = s.place(112, 98, 3.10, 2.70, name="shut stair wall")
    oh.papered(r, "#e4ddd0", dado="#c6bca8")
    op.door(r, 0.48, 0.0, 1.30, 2.06, "#d6cdb8", glass=False, lights=False)

    for key, col in (("floor_a", "#8d6a45"), ("floor_b", "#a08560"), ("floor_c", "#7a5c3f")):
        r = p[key] = s.place(80, 80, 2.8, 2.8, name=key)
        oh.planks(r, col, 0.13, 0.35)
    r = p["lino"] = s.place(72, 72, 2.4, 2.4, name="kitchen lino")
    r.blocks("#b8b39a", 0.30, 0.30, 0.015, "#8b8672", vary=0.04, offset=0.0)

    r = p["cab"] = s.place(72, 36, 1.8, 0.9, name="kitchen cabinet")
    r.fill("#c9bfa6")
    for i in range(3):
        a = 0.06 + i * 0.58
        r.raised(a, 0.08, a + 0.50, 0.70, 0.03, sunk=True)

    p.update(oh.swatches(s, dict(
        trim="#ece6d6", trim_b="#3d4a40", stone="#bdb5a3", brick_dark="#6f3f33",
        wood="#6b4e35", fence="#8a7a62", plant="#4f6b45", steel="#9ca1a3",
        white="#ecece6", dark="#1c1d1e", ceiling="#e6e0d2",
        sofa_0="#6f5843", sofa_1="#4c5d73", sofa_2="#7a6a4a", sofa_3="#5f3f3f", sofa_4="#888c84",
    )))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ geometry
def quick_steps(k, uv, way, mid, wide, edge, top, run=0.30, n=2):
    """The solid's own flight (art/oxgate_row_five.py, steps()): n treads, n + 1 equal risers, `run` deep each, falling
    away from a deck at `top` from its edge. Each tread is drawn with its top, its riser and its two sides, so every
    place a foot stands on is seen (Codex's review of Iteration 964: one tread was drawn where the solid had two)."""
    d = 1 if way in ("south", "east") else -1
    out = {"south": "S", "north": "N", "east": "E", "west": "W"}[way]
    sides = out + ("EWU" if way in ("south", "north") else "NSU")
    for i in range(n):
        y = top * (n - i) / (n + 1)
        a0, a1 = sorted((edge + d * run * i, edge + d * run * (i + 1)))
        if way in ("south", "north"):
            k.box(mid - wide / 2, mid + wide / 2, 0.0, y, a0, a1, uv, sides)
        else:
            k.box(a0, a1, 0.0, y, mid - wide / 2, mid + wide / 2, uv, sides)


def model(s, p, st, far, hits):
    k = Skin(s)
    tr, trb, stuv, bruv = p["trim"].uv(), p["trim_b"].uv(), p["stone"].uv(), p["brick"].uv()
    bduv, duv, wuv = p["brick_dark"].uv(), p["deck"].uv(), p["wood"].uv()
    f_wall, b_wall = p["front"], p["back"]

    # 1. Outer walls (continuous foundation strip + per-home wall up to its own eaves h["E"])
    if far:
        for h in HOMES:
            f_wall.flat(k, S, h["x0"], h["x1"], BASE, h["E"])
            b_wall.flat(k, N, h["x0"], h["x1"], BASE, h["E"])
    else:
        f_wall.flat(k, S, BOUND[0], BOUND[5], BASE, FY)
        b_wall.flat(k, N, BOUND[0], BOUND[5], BASE, FY)
        for i, h in enumerate(HOMES):
            fg = [(X(h, h["door"]), 1.1, FY, DH)]
            if i == 1:
                fg.append((X(h, 2.0), 2.0, FY + 0.50, GH))
            f_wall.holed(k, S, fg, a=h["x0"], b=h["x1"], bottom=FY, top=h["E"])
            b_wall.holed(k, N, [(X(h, h["back"]), 1.0, FY, DH)], a=h["x0"], b=h["x1"], bottom=FY, top=h["E"])

    p["west"].flat(k, BOUND[0], N, S, BASE, HOMES[0]["E"])
    p["west"].gable(k, BOUND[0], HOMES[0]["E"], HOMES[0]["E"] + RISE)
    p["east"].flat(k, BOUND[5], N, S, BASE, HOMES[4]["E"])
    p["east"].gable(k, BOUND[5], HOMES[4]["E"], HOMES[4]["E"] + RISE)

    # 2. Five stepped gable roofs, 4 brick fire walls between them, 3 chimneys
    for i, h in enumerate(HOMES):
        x0 = h["x0"] - (0.25 if i == 0 else 0.0)
        x1 = h["x1"] + (0.25 if i == 4 else 0.0)
        r_pic = p["roof_b" if i == 3 else "roof_a"].uv()
        k.quad([(x0, h["E"], S + OV), (x1, h["E"], S + OV), (x1, h["E"] + RISE, 0.0), (x0, h["E"] + RISE, 0.0)], r_pic)
        k.quad([(x1, h["E"], N - OV), (x0, h["E"], N - OV), (x0, h["E"] + RISE, 0.0), (x1, h["E"] + RISE, 0.0)], r_pic)

    if not far:
        for i in range(1, 5):
            x = BOUND[i]
            hi = max(HOMES[i - 1]["E"], HOMES[i]["E"])
            pts = [(x, hi + 0.18, N - OV), (x, hi + 0.18, S + OV),
                   (x, hi + RISE + 0.24, 0.02), (x, hi + RISE + 0.24, -0.02)]
            k.quad(pts, bruv)
            k.quad(pts[::-1], bruv)

    # Chimneys: west end + Home 2 ridge + Home 4 ridge
    h0e = HOMES[0]["E"]
    k.box(BOUND[0] - 0.60, BOUND[0], BASE, h0e + RISE + 0.95, -1.50, -0.50, bruv, "WS" if far else "WNSU")
    if not far:
        for cx, cz, e_base, ch_h in ((HOMES[1]["x1"] - 0.55, -0.4, HOMES[1]["E"], 1.1),
                                     (HOMES[3]["x0"] + 0.70, 0.3, HOMES[3]["E"], 0.8)):
            k.box(cx - 0.27, cx + 0.27, e_base + RISE - 0.4, e_base + RISE + ch_h, cz - 0.37, cz + 0.37, bruv, "NSEW")

    # 3. Home 2 front bay & front wall gable, and Home 4 shed dormer
    h2 = HOMES[1]
    bxc = X(h2, 2.0)
    bd = 0.60
    k.box(bxc - 1.05, bxc + 1.05, BASE, FY + 0.50, S, S + bd, bruv, "S" if far else "SEW")
    k.south(bxc - 1.00, bxc + 1.00, FY + 0.52, GH + 0.05, S + bd, p["bay_win"].uv())
    if not far:
        k.east(S, S + bd, FY + 0.52, GH + 0.05, bxc + 1.02, tr)
        k.west(S, S + bd, FY + 0.52, GH + 0.05, bxc - 1.02, tr)
    k.quad([(bxc - 1.18, GH + 0.08, S + bd + 0.14), (bxc + 1.18, GH + 0.08, S + bd + 0.14),
            (bxc + 1.18, GH + 0.52, S), (bxc - 1.18, GH + 0.52, S)], p["roof_a"].uv(0, 0, 2.4, 0.9))

    e2 = h2["E"]
    gw = 2.60
    g2 = p["h2_gable"]
    k.south(bxc - gw / 2, bxc + gw / 2, US - 0.15, e2 + 1.25, S + 0.02, g2.uv(0, 0, 2.60, 2.75))
    k.quad([(bxc - gw / 2, e2 + 1.25, S + 0.02), (bxc + gw / 2, e2 + 1.25, S + 0.02),
            (bxc + 0.02, e2 + 2.10, S + 0.02), (bxc - 0.02, e2 + 2.10, S + 0.02)], g2.uv(0, 2.75, 2.60, 3.85))
    for sgn in (-1, 1):
        pts = [(bxc, e2 + 2.12, S + OV), (bxc, e2 + 2.12, 0.0),
               (bxc + sgn * (gw / 2 + 0.18), e2 + 1.25, 0.0), (bxc + sgn * (gw / 2 + 0.18), e2 + 1.25, S + OV)]
        k.quad(pts if sgn < 0 else [pts[1], pts[0], pts[3], pts[2]], p["roof_a"].uv(0, 0, 2.6, 1.8))

    h4 = HOMES[3]
    dxc = (h4["x0"] + h4["x1"]) / 2 + 0.20
    e4 = h4["E"]
    k.south(dxc - 1.50, dxc + 1.50, e4 + 0.62, e4 + 1.58, 2.62, p["dormer4"].uv())
    if not far:
        k.east(0.2, 2.62, e4 + 0.62, e4 + 1.58, dxc + 1.50, bduv)
        k.west(0.2, 2.62, e4 + 0.62, e4 + 1.58, dxc - 1.50, bduv)
    k.quad([(dxc - 1.62, e4 + 1.58, 2.80), (dxc + 1.62, e4 + 1.58, 2.80),
            (dxc + 1.62, e4 + 2.16, 0.0), (dxc - 1.62, e4 + 2.16, 0.0)], p["roof_b"].uv(0, 0, 3.2, 2.8))

    # 4. Five Front Porches
    d1 = X(HOMES[0], HOMES[0]["door"])
    if not far:
        k.box(d1 - 0.85, d1 + 0.85, BASE, FY, S, S + 1.10, stuv, "SEWU")
        k.quad([(d1 - 0.90, DH + 0.30, S + 1.00), (d1 + 0.90, DH + 0.30, S + 1.00),
                (d1 + 0.90, DH + 0.62, S), (d1 - 0.90, DH + 0.62, S)], p["roof_a"].uv(0, 0, 1.8, 1.1))

    # Homes 2 & 3 shared porch
    d2, d3 = X(HOMES[1], HOMES[1]["door"]), X(HOMES[2], HOMES[2]["door"])
    pa, pb, pd = d2 - 1.05, d3 + 1.05, 1.80
    k.box(pa, pb, BASE, FY, S, S + pd, bruv, "S" if far else "SEWU", uvs={"U": duv})
    k.quad([(pa - 0.15, FY + 2.76, S + pd + 0.15), (pb + 0.15, FY + 2.76, S + pd + 0.15),
            (pb + 0.15, FY + 3.22, S), (pa - 0.15, FY + 3.22, S)], p["roof_a"].uv(0, 0, 4.4, 2.0))

    # Home 4 glassed-in sun porch
    d4 = X(HOMES[3], HOMES[3]["door"])
    qa, qb, qd = d4 - 1.20, d4 + 1.20, 1.90
    qz = S + qd
    qdoor = d4 + 0.25
    sp = p["sunporch"]
    k.box(qa, qb, BASE, FY, S, qz, bduv, "S" if far else "SEWU")
    if far:
        k.south(qa, qb, FY, FY + 2.42, qz, sp.uv())
    else:
        for p0, p1, y0, y1 in wall_pieces(qa, qb, FY, FY + 2.42, [(qdoor, 1.05, FY, DH)]):
            k.south(p0, p1, y0, y1, qz, sp.uv(p0 - qa, y0 - FY, p1 - qa, y1 - FY))
        k.east(S, qz, FY, FY + 2.42, qb, sp.uv(0, 0, 1.90, 2.42))
        k.west(S, qz, FY, FY + 2.42, qa, sp.uv(0, 0, 1.90, 2.42))
    k.quad([(qa - 0.15, FY + 2.46, qz + 0.15), (qb + 0.15, FY + 2.46, qz + 0.15),
            (qb + 0.15, FY + 2.98, S), (qa - 0.15, FY + 2.98, S)], p["roof_b"].uv(0, 0, 2.7, 2.0))

    # Home 5 wrap-around porch (front + east side)
    d5 = X(HOMES[4], HOMES[4]["door"])
    ra, re, rd, rz0 = HOMES[4]["x0"] + 0.90, BOUND[5] + 1.30, 1.90, 1.40
    rz = S + rd
    k.box(ra, re, BASE, FY, S, rz, duv, "SE" if far else "SEWU")
    if not far:
        k.box(BOUND[5], re, BASE, FY, rz0, S, duv, "NEWU")
    k.quad([(ra - 0.15, FY + 2.64, rz + 0.15), (re + 0.15, FY + 2.64, rz + 0.15),
            (BOUND[5], FY + 3.08, S), (ra - 0.15, FY + 3.08, S)], p["roof_a"].uv(0, 0, 5.5, 2.0))
    k.quad([(re + 0.15, FY + 2.64, rz + 0.15), (re + 0.15, FY + 2.64, rz0 - 0.15),
            (BOUND[5], FY + 3.08, rz0 - 0.15), (BOUND[5], FY + 3.08, S)], p["roof_a"].uv(0, 0, 3.6, 1.5))

    if far:
        oh.bake(k, strength=0.25, inset=1.4)
        return k

    # A sill in each of the ten outside doorways, across the wall's thickness: the solid footing's top runs through them at
    # FY, between the room's floor (S - T, N + T) and the porch or stoop (S, N), and was not drawn (Codex's review of 964).
    for h in HOMES:
        dx, bx_ = X(h, h["door"]), X(h, h["back"])
        k.up(dx - 0.55, dx + 0.55, S - T, S, FY, stuv)
        k.up(bx_ - 0.50, bx_ + 0.50, N, N + T, FY, stuv)

    # Near-only porch steps, posts, rails, props, back stoops & yard dividers
    quick_steps(k, stuv, "south", d1, 1.50, S + 1.10, FY)
    k.box(d1 + 0.72, d1 + 1.17, FY, FY + 0.60, S + 0.22, S + 0.67, p["steel"].uv(), "SEWU")

    quick_steps(k, duv, "south", d2, 1.30, S + pd, FY)
    quick_steps(k, duv, "south", d3, 1.30, S + pd, FY)
    for px in (pa + 0.10, BOUND[2], pb - 0.10):
        k.box(px - 0.08, px + 0.08, FY, FY + 2.74, S + pd - 0.20, S + pd - 0.04, tr, "SW")
    oh.rail(k, p["rail"], tr, "z", S, S + pd - 0.20, BOUND[2], FY, FY + 0.85, sides=1, top=False)
    k.box(d3 + 0.42, d3 + 0.98, FY, FY + 0.85, S + 0.98, S + 1.52, wuv, "SEWU")

    quick_steps(k, stuv, "south", qdoor, 1.30, qz, FY)

    quick_steps(k, duv, "east", 2.35, 1.40, re, FY)
    for px, pz in ((ra + 0.08, rz - 0.08), (d5 - 1.6, rz - 0.08), (re - 0.08, rz - 0.08),
                   (re - 0.08, 3.20), (re - 0.08, rz0 + 0.08)):
        k.box(px - 0.07, px + 0.07, FY, FY + 2.64, pz - 0.07, pz + 0.07, tr, "SE")
    oh.rail(k, p["rail"], tr, "z", S, rz - 0.08, ra + 0.08, FY, FY + 0.90, sides=-1, top=False)
    oh.rail(k, p["rail"], tr, "x", ra + 0.08, re - 0.08, rz - 0.08, FY, FY + 0.90, sides=1, top=False)
    oh.rail(k, p["rail"], tr, "z", 3.10, rz - 0.08, re - 0.08, FY, FY + 0.90, sides=1, top=False)
    oh.rail(k, p["rail"], tr, "z", rz0 + 0.08, 1.60, re - 0.08, FY, FY + 0.90, sides=1, top=False)
    k.box(d5 + 0.70, d5 + 1.60, FY, FY + 0.50, S + 0.28, S + 0.72, wuv, "SEU")

    # Five back stoops + yard fences & hedge
    for i, h in enumerate(HOMES):
        bx_ = X(h, h["back"])
        m_st = duv if i == 4 else stuv
        k.box(bx_ - 0.70, bx_ + 0.70, BASE, FY, N - 1.00, N, m_st, "NEWU")
        quick_steps(k, m_st, "north", bx_, 1.20, N - 1.00, FY)
        if i in (1, 4):
            k.quad([(bx_ + 0.75, DH + 0.24, N - 0.80), (bx_ - 0.75, DH + 0.24, N - 0.80),
                    (bx_ - 0.75, DH + 0.52, N), (bx_ + 0.75, DH + 0.52, N)], p["roof_a"].uv(0, 0, 1.5, 0.9))
    for fx in (BOUND[1], BOUND[3]):
        fuv = p["fence"].uv()
        k.east(N - 3.2, N, 0.0, 1.80, fx + 0.03, fuv)
        k.west(N - 3.2, N, 0.0, 1.80, fx - 0.03, fuv)
    k.box(BOUND[4] - 0.32, BOUND[4] + 0.32, 0.0, 1.30, N - 3.0, N, p["plant"].uv(), "NEWU")
    k.box(HOMES[2]["x0"] + 0.60, HOMES[2]["x0"] + 1.20, 0.0, 0.80, N - 2.30, N - 1.70, p["steel"].uv(), "NEWU")

    # ==================== INSIDE (`inside` node: all 5 homes walk-in) ====================
    k.start_inside()
    in_, is_ = N + T, S - T   # -4.55, 4.55
    fy = FY + 0.01
    k.down(HOMES[0]["in0"], HOMES[4]["in1"], in_, is_, CEIL, p["ceiling"].uv())
    k.up(HOMES[0]["in0"], HOMES[4]["in1"], 0.40, is_, fy, p["floor_a"].uv())
    k.up(HOMES[0]["in0"], HOMES[4]["in1"], in_, 0.40, fy, p["lino"].uv())

    # Home 4 sun-porch interior
    k.up(qa + 0.1, qb - 0.1, S, qz - 0.08, fy, p["floor_a"].uv())

    # Inside the sun porch, keep the same opening as the street side.
    for p0, p1, y0, y1 in wall_pieces(qa, qb, FY, FY + 2.42, [(qdoor, 1.05, FY, DH)]):
        k.north(p0, p1, y0, y1, qz - 0.12, sp.uv(p0 - qa, y0 - FY, p1 - qa, y1 - FY))
    k.west(S, qz - 0.12, FY, FY + 2.42, qb - 0.12, sp.uv())
    k.east(S, qz - 0.12, FY, FY + 2.42, qa + 0.12, sp.uv())

    for i, h in enumerate(HOMES):
        in0, in1, zm = h["in0"], h["in1"], h["zmid"]
        wp = p[h["inside"]]
        w_uv = wp.uv()
        # Side party/end walls
        k.east(in_, is_, FY, CEIL, in0, w_uv)
        k.west(in_, is_, FY, CEIL, in1, flip(w_uv))
        # Inner front & back walls (cut for doors, and bay on Home 2)
        fg = [(X(h, h["door"]), 1.1, FY, DH)] + ([(bxc, 2.0, FY + 0.50, GH)] if i == 1 else [])
        for p0, p1, y0, y1 in wall_pieces(in0, in1, FY, CEIL, fg):
            k.north(p0, p1, y0, y1, is_, wp.uv(0, y0 - FY, min(3.0, p1 - p0), y1 - FY))
        for p0, p1, y0, y1 in wall_pieces(in0, in1, FY, CEIL, [(X(h, h["back"]), 1.0, FY, DH)]):
            k.south(p0, p1, y0, y1, in_, wp.uv(0, y0 - FY, min(3.0, p1 - p0), y1 - FY))
        # Vertical door jambs & open front door leaf
        dx = X(h, h["door"])
        j_uv = tr if i != 3 else trb
        k.east(is_, S, FY, DH, dx - 0.55, j_uv)
        k.west(is_, S, FY, DH, dx + 0.55, j_uv)
        bx_ = X(h, h["back"])
        k.east(N, in_, FY, DH, bx_ - 0.50, tr)
        k.west(N, in_, FY, DH, bx_ + 0.50, tr)
        edge = in0 if abs(dx - in0) < abs(dx - in1) else in1
        hx = dx - 0.52 if edge < dx else dx + 0.52
        duv_i = p["door_%d" % i].uv()
        k.east(is_ - 1.04, is_ - 0.02, fy, FY + 2.16, hx + 0.02, duv_i)
        k.west(is_ - 1.04, is_ - 0.02, fy, FY + 2.16, hx - 0.02, flip(duv_i))

        # Middle partition wall at zmid with 1.1 m doorway
        for p0, p1, y0, y1 in wall_pieces(in0, in1, FY, CEIL, [(X(h, h["mid"]), 1.1, FY, DH)]):
            uv = wp.uv(0, y0 - FY, min(3.0, p1 - p0), y1 - FY)
            k.south(p0, p1, y0, y1, zm + IT / 2, uv)
            k.north(p0, p1, y0, y1, zm - IT / 2, flip(uv))

        # Shut stair box in back room (with painted shut stair door on its exposed side!)
        sx0, sx1 = span(h, 0.0, 0.95)
        st_uv = p["stair_side"].uv()
        if h["stair"] == "l":
            k.east(zm - 3.10, zm - IT / 2, FY, CEIL, sx1, st_uv)
        else:
            k.west(zm - 3.10, zm - IT / 2, FY, CEIL, sx0, flip(st_uv))
        k.north(sx0, sx1, FY, CEIL, zm - 3.10, w_uv)

    # Home 2 front bay alcove indoors
    k.north(bxc - 1.0, bxc + 1.0, FY + 0.50, GH, S + bd - 0.08, p["bay_win"].uv())
    k.east(is_, S + bd - 0.08, FY + 0.50, GH, bxc - 1.0, tr)
    k.west(is_, S + bd - 0.08, FY + 0.50, GH, bxc + 1.0, tr)
    k.down(bxc - 1.0, bxc + 1.0, is_, S + bd - 0.08, GH, tr)
    k.up(bxc - 1.0, bxc + 1.0, is_, S + bd - 0.08, FY + 0.50, wuv)

    # Solid furniture across all 5 homes (matching solid-colonly bounds)
    cab_uv = p["cab"].uv()

    def fn(hi, a0, a1, z0, z1, y1, key, sides="NEU", fside=None):
        h = HOMES[hi]
        xa, xb = span(h, a0, a1)
        uvs = {fside: cab_uv} if fside else None
        k.box(xa, xb, fy, FY + y1, z0, z1, p[key].uv(), sides, uvs=uvs)

    # Home 1
    fn(0, 0.05, 0.90, 1.6, 3.6, 0.46, "sofa_0", "ESU")
    fn(0, 1.20, 1.70, 2.2, 3.0, 0.42, "wood", "EWU")
    fn(0, 0.10, 1.10, 0.68, 1.02, 0.55, "wood", "SU")
    fn(0, 2.60, 3.40, 3.6, 4.4, 0.78, "sofa_2", "NWU")
    fn(0, HOMES[0]["Wi"] - 0.60, HOMES[0]["Wi"], -4.0, -0.8, 0.90, "wood", "SWU", fside="W")
    fn(0, HOMES[0]["Wi"] - 0.66, HOMES[0]["Wi"], -0.7, -0.05, 1.70, "white", "NWU")
    fn(0, 1.20, 2.00, -2.3, -1.3, 0.76, "wood", "NSWU")
    # Home 2
    fn(1, 0.10, 1.60, 0.27, 0.85, 1.30, "dark", "ESU")
    fn(1, 0.05, 0.90, 2.8, 4.5, 0.46, "sofa_1", "ENU")
    fn(1, 2.00, 2.80, 2.2, 3.0, 0.78, "sofa_3", "NEWU")
    fn(1, 0.05, 2.90, -4.55, -3.95, 0.90, "wood", "SU", fside="S")
    fn(1, HOMES[1]["Wi"] - 0.65, HOMES[1]["Wi"], -1.2, -0.5, 1.75, "white", "NWU")
    fn(1, 4.30, 5.40, -3.8, -2.6, 0.76, "wood", "SWU")
    # Home 3
    fn(2, 0.05, 0.90, 1.4, 3.4, 0.46, "sofa_2", "WSU")
    fn(2, 1.00, 1.90, 0.97, 1.30, 1.80, "wood", "SU")
    fn(2, 1.20, 1.70, 2.0, 2.8, 0.42, "wood", "EWU")
    fn(2, HOMES[2]["Wi"] - 0.60, HOMES[2]["Wi"], -4.0, -1.0, 0.90, "wood", "ESU", fside="E")
    xa2, xb2 = span(HOMES[2], 0.20, 1.00)
    k.box(xa2, xb2, fy, FY + 0.78, -4.02, -3.18, wuv, "NSWU")
    # Home 4
    fn(3, HOMES[3]["Wi"] - 0.90, HOMES[3]["Wi"] - 0.05, 1.4, 3.4, 0.46, "sofa_3", "WSU")
    fn(3, 0.10, 1.00, 0.47, 0.82, 0.55, "wood", "SU")
    fn(3, 0.05, 0.65, 2.5, 3.8, 0.76, "wood", "ENU")
    fn(3, HOMES[3]["Wi"] - 0.60, HOMES[3]["Wi"], -3.0, -0.2, 0.90, "wood", "SWU", fside="W")
    fn(3, 0.05, 0.70, -4.5, -3.85, 1.70, "white", "ESU")
    fn(3, 1.30, 2.50, -2.0, -1.2, 0.76, "wood", "NSEU")
    # Home 5
    fn(4, 3.40, 5.45, 3.6, 4.45, 0.46, "sofa_4", "NWU")
    fn(4, 4.60, 5.45, 2.0, 3.6, 0.46, "sofa_4", "ENU")
    fn(4, 3.50, 4.30, 2.4, 3.2, 0.40, "wood", "EWU")
    fn(4, 3.60, 5.00, 0.07, 0.42, 0.50, "dark", "SU")
    fn(4, 0.05, 0.35, 2.0, 3.7, 1.00, "steel", "WSU")
    fn(4, 2.80, 5.50, -4.55, -3.95, 0.90, "wood", "SU", fside="S")
    fn(4, 4.90, 5.50, -3.95, -2.0, 0.90, "wood", "EU", fside="E")
    fn(4, 3.80, 4.80, -1.8, -0.9, 0.76, "wood", "NSWU")

    oh.bake(
        k, strength=0.46, inset=0.7,
        inside=lambda q: 1.02 if BOUND[0] + 0.1 < q[0] < BOUND[5] - 0.1 and N + 0.1 < q[2] < S - 0.1 and FY - 0.05 < q[1] < CEIL + 0.05 else None,
    )
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_row_five", STYLES, paint, model,
              "The painted Oxgate row of five attached homes, stepping eaves and all five ground floors walkable.")
