"""The painted municipal cemetery sexton's and groundskeeping tool shed: today's `oxgate_cemetery_shed`
(10.6 x 9.2 m footprint, olive clapboard tool house on a limestone skirt under a dark-slate gable roof with
off-center red-brick chimney, swung-open double mower doors, blank grounds sign plaque, sexton's workbench,
tool rack, walk-behind turf mower and open rear doorway, joined to an open-sided east timber lean-to under a
galvanized tin roof sheltering topsoil and gravel bins, spare curbstones and a green wheelbarrow) drawn the
painted way.

Same three open walk-in doorways, floor height, lean-to and solid shape as today's model, which is not changed.
Clapboard lap shadows, limestone blocks, window sashes, Z-braced barn doors, shovel/pickaxe rack and corrugated
tin seams are paint. The tool-house room is placed in its own `inside` node. Includes
`oxgate_cemetery_shed_painted_far`.

Run with:  python3 art/build.py oxgate_cemetery_shed_painted
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import numpy as np
import oc_build as oc
import oc_house as oh
import oc_painter as op
from oc_game import wall_pieces
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, ramp

NAME = "oxgate_cemetery_shed_painted"
TODAY = "oxgate_cemetery_shed"

X0, X1, X2 = -5.05, 1.55, 5.05
Z0, Z1 = -4.10, 3.50
ZL0, ZL1 = -3.60, 2.90
BASE, FLOOR_Y, EAVE, RIDGE = -0.36, 0.04, 3.15, 4.53
T = 0.22
IX0, IX1, IZ0, IZ1, CEIL = X0 + T, X1 - T, Z0 + T, Z1 - T, 3.05

MOWER_DOOR = (-2.55, 2.25, FLOOR_Y, 2.32)
REAR_DOOR = (-0.65, 1.20, FLOOR_Y, 2.18)
SIDE_DOOR = (0.55, 1.25, FLOOR_Y, 2.18)

ST = dict(wall="#b4baa5", trim="#254a36", sash="#e4dfd0", cloth="#c9ba96", limestone="#c8c0ac")


def beam(k, a, b, w, h, uv, caps=False, end_uv=None):
    pa, pb = np.array(a, float), np.array(b, float)
    v = pb - pa
    L = float(np.linalg.norm(v))
    if L < 1e-6:
        return
    d = v / L
    ref = np.array((0.0, 1.0, 0.0)) if abs(d[1]) < 0.99 else np.array((0.0, 0.0, 1.0))
    right = np.cross(ref, d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    c = [
        -right * (w / 2) + up * (h / 2),
        right * (w / 2) + up * (h / 2),
        right * (w / 2) - up * (h / 2),
        -right * (w / 2) - up * (h / 2),
    ]
    for i in range(4):
        j = (i + 1) % 4
        k.quad([pa + c[i], pb + c[i], pb + c[j], pa + c[j]], uv)
    if caps:
        cu = end_uv or uv
        k.quad([pa + c[0], pa + c[3], pa + c[2], pa + c[1]], cu)
        k.quad([pb + c[1], pb + c[2], pb + c[3], pb + c[0]], cu)


def sloped_slab(k, outline, lo, hi, uv_top, uv_under, uv_edge, far=False):
    n = len(outline)
    low = [(x, lo[i], z) for i, (x, z) in enumerate(outline)]
    top = [(x, hi[i], z) for i, (x, z) in enumerate(outline)]
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    order = list(range(n)) if area < 0 else list(range(n))[::-1]
    k.quad([top[i] for i in order], uv_top)
    if not far:
        k.quad([low[i] for i in order[::-1]], uv_under)
    for j in range(n):
        a, b = order[j], order[(j + 1) % n]
        k.quad([low[a], low[b], top[b], top[a]], uv_edge)


def clad_shed_wall(w, top):
    w.boards(ST["wall"], 0.19, 0.35)
    r = w.r
    # Coursed limestone base skirt from BASE up to 0.56 m
    m = w.box(w.a0, w.a1, BASE, 0.56)
    r.fill(ST["limestone"], m)
    r.shade(m * r.noise(0.55, 0.25), STAIN, 0.38)
    for y_c in (-0.06, 0.24):
        r.shade(w.box(w.a0, w.a1, y_c, y_c + 0.025), SOOT, 0.48)
    for x_j in np.arange(0.35, r.mw, 0.72):
        r.shade(r.box(x_j, 0, x_j + 0.025, 0.56 - w.y0) * m, SOOT, 0.40)
    w.band(0.56, 0.62, "#d8d1be")
    w.corners(ST["trim"], 0.13, min(top, EAVE))
    w.grime(min(top, EAVE), 0.38, green=0.22)


def paint_barn_leaf(r, st_col, trim_col):
    r.fill(st_col)
    r.shade(((r.X / 0.15) % 1 < 0.09), NIGHT, 0.55)
    r.mottle(0.25, 0.9, 0.10)
    for ry in (0.14, r.mh - 0.22):
        r.fill(trim_col, r.box(0.04, ry, r.mw - 0.04, ry + 0.10))
    r.fill(trim_col, r.line(0.07, 0.22, r.mw - 0.07, r.mh - 0.22, 0.09))
    for hy in (0.44, 1.84):
        r.fill("#23262b", r.box(0.0, hy - 0.035, 0.52, hy + 0.035))
        r.fill("#7d848c", r.oval(0.44, hy, 0.02, 0.02))
    r.shade(1 - ramp(r.Y, 0.0, 0.28), SOOT, 0.35)


def paint_tool_rack_wall(r):
    """East indoor matchboard wall (7.16 x 3.01 m) with open doorway space and hanging shovels/spades/pickaxe."""
    oh.planks(r, "#8f7558", 0.22, 0.45)
    r.shade(r.noise(1.1, 1.2), STAIN, 0.32)
    for sx in np.arange(0.15, r.mw, 0.95):
        r.fill("#a3835c", r.box(sx, 0, sx + 0.08, r.mh), 0.65)
        r.shade(r.box(sx + 0.08, 0, sx + 0.12, r.mh), NIGHT, 0.40)
    # Tool rack rail on south half (u runs from back z=-3.88 -> 0 to front z=+3.28 -> 7.16; tools at z=-2.90..-1.55 -> u=0.98..2.33)
    r.fill("#593c24", r.box(0.75, 1.26, 2.65, 1.38))
    for idx, u_t in enumerate((0.98, 1.43, 1.88, 2.33)):
        r.shade(r.line(u_t + 0.04, 0.16, u_t + 0.04, 1.56, 0.05), NIGHT, 0.45)
        r.fill("#b88952", r.line(u_t, 0.22, u_t, 1.58, 0.042))
        if idx < 2:  # cemetery spades
            r.fill("#8c959c", r.box(u_t - 0.09, 0.05, u_t + 0.09, 0.28))
        elif idx == 2:  # gravel scoop shovel
            r.fill("#848d94", r.poly([(u_t - 0.12, 0.04), (u_t + 0.12, 0.04), (u_t + 0.10, 0.29), (u_t - 0.10, 0.29)]))
        else:  # pickaxe head at top
            r.fill("#3d4348", r.line(u_t - 0.22, 1.46, u_t + 0.22, 1.50, 0.055))
    r.shade(ramp(r.Y, 2.1, r.mh), NIGHT, 0.45)
    r.shade(1 - ramp(r.Y, 0.0, 0.35), SOOT, 0.42)


def paint(png):
    s = Sheet(1024, 512, ss=4, seed=5839)
    p = {}

    # 1. Four exterior walls of the west enclosed tool house
    f = p["front"] = Wall(s, "south", X0, X1, BASE, RIDGE, 264, "tool house front")
    clad_shed_wall(f, RIDGE)
    f.doorway(*MOWER_DOOR, ST, "double mower doorway", hall="#473b2e")
    f.window(0.25, 0.96, 2.18, 1.35, ST, "none", ("lamp", "bottles"), lights=2, glow=0.45, name="workbench window", cross=True)
    # Blank groundskeeping sign_panel above front window (+0.25, y = 2.39..2.77)
    ax, bx = f.span(0.25 - 0.83, 0.25 + 0.83)
    f.r.fill("#254a36", f.r.box(ax, 2.39 - BASE, bx, 2.77 - BASE))
    f.r.fill("#f3efe2", f.r.box(ax + 0.08, 2.45 - BASE, bx - 0.08, 2.71 - BASE))
    f.r.raised(ax + 0.08, 2.45 - BASE, bx - 0.08, 2.71 - BASE, 0.02, sunk=True)
    # Gable louver vent in front peak
    gx, gy = f.x(-1.75), 3.88 - BASE
    f.r.fill("#254a36", f.r.box(gx - 0.22, gy - 0.26, gx + 0.22, gy + 0.26))
    f.r.fill("#202428", f.r.box(gx - 0.16, gy - 0.20, gx + 0.16, gy + 0.20))
    for i in range(4):
        f.r.fill("#98948a", f.r.box(gx - 0.16, gy - 0.16 + i * 0.09, gx + 0.16, gy - 0.12 + i * 0.09))

    b = p["back"] = Wall(s, "north", X0, X1, BASE, RIDGE, 240, "tool house back")
    clad_shed_wall(b, RIDGE)
    b.doorway(*REAR_DOOR, ST, "rear walk doorway", hall="#473b2e")
    b.window(-3.35, 1.05, 2.18, 1.30, ST, "roller:0.45", (), lights=2, glow=0.25, name="rear tool window", cross=True)
    # Folded-back green rear door leaf painted/mounted beside doorway (x = -0.04..+0.68)
    rx0, rx1 = b.span(-0.04, 0.68)
    b.r.shade(b.r.box(rx0 + 0.03, FLOOR_Y - BASE, rx1 + 0.05, 2.14 - BASE), NIGHT, 0.45)

    w_west = p["west"] = Wall(s, "west", Z0, Z1, BASE, EAVE, 260, "tool house west")
    clad_shed_wall(w_west, EAVE)
    w_west.window(-0.30, 1.02, 2.20, 1.50, ST, "none", ("boxes",), lights=2, glow=0.30, name="west side window", cross=True)

    w_east = p["east"] = Wall(s, "east", Z0, Z1, BASE, EAVE, 240, "tool house east under lean-to")
    clad_shed_wall(w_east, EAVE)
    w_east.doorway(*SIDE_DOOR, ST, "lean-to side doorway", hall="#473b2e")

    # 2. Dark-slate main gable roof (8.08 x 4.02 m) & corrugated galvanized tin lean-to roof (3.76 x 6.94 m)
    r = p["slate_roof"] = s.place(256, 128, 8.08, 4.02, name="dark slate roof")
    oh.roofing(r, "#353a42", row=0.20, tab=0.32, mend=1, moss=0.35)

    r = p["tin_roof"] = s.place(120, 216, 3.76, 6.94, name="galvanized tin lean-to roof")
    r.fill("#7c858e")
    r.mottle(1.2, 1.6, 0.12, warm=False)
    corr = ((r.Y / 0.14) % 1)
    r.shade(corr < 0.34, "#454c54", 0.35)
    r.light((corr >= 0.34) & (corr < 0.58), "#b8c2cc", 0.24)
    r.fill(RUST, ramp(r.noise(0.45, 0.55, 3), 0.62, 0.86), 0.42)
    r.shade(1 - ramp(r.X, 0.10, 0.85), SOOT, 0.32)

    r = p["under_roof"] = s.place(64, 64, 2.60, 2.60, name="roof underside")
    oh.planks(r, "#785a3d", 0.20, 0.3)
    r.shade(1.0, NIGHT, 0.22)

    # 3. Swung-open Z-braced green barn door leaf (1.06 x 2.24 m) & red-brick chimney
    r = p["door_leaf"] = s.place(48, 100, 1.06, 2.24, name="green mower door leaf")
    paint_barn_leaf(r, "#254a36", "#39684e")

    r = p["chimney"] = s.place(32, 84, 0.58, 1.85, name="brick chimney")
    op.brick(r, "#8c3d2e", course=0.085, length=0.21)
    r.shade(ramp(r.Y, 1.35, 1.85), SOOT, 0.55)

    # 4. Concrete floors (shed interior + lean-to pad)
    r = p["floor"] = s.place(148, 172, 6.16, 7.16, name="shed concrete floor")
    r.fill("#9c988f")
    r.mottle(1.6, 1.6, 0.13)
    # Muddy mower tracks from front double doors & oil stain under parked mower (west side)
    r.shade(r.oval(0.85, 3.8, 0.48, 0.72, 0.6), "#383028", 0.55)
    r.fill("#6e5840", r.box(0.8, 0.0, 2.4, 3.6) * (r.noise(0.3, 0.4) > 0.48), 0.32)
    r.light(r.oval(5.1, 1.1, 0.65, 0.45, 0.7), "#d6d0c0", 0.28)  # limestone dust under workbench

    r = p["leanto_pad"] = s.place(88, 160, 3.50, 6.50, name="lean-to concrete pad")
    r.fill("#9e9a91")
    r.mottle(1.4, 1.8, 0.12)
    # Spilled dark topsoil & grey crushed gravel ahead of rear backfill bins (piece Y near mh)
    r.fill("#3d2e22", r.oval(0.95, 4.45, 0.68, 0.55, 0.7) * (0.4 + 0.6 * r.noise(0.25, 0.25)), 0.55)
    r.fill("#85827a", r.oval(2.45, 4.40, 0.65, 0.50, 0.7) * (0.4 + 0.6 * r.noise(0.2, 0.2)), 0.48)

    # 5. Topsoil, gravel, timber posts/cribbing, mower deck & indoor walls
    r = p["soil"] = s.place(48, 48, 1.50, 1.50, name="dark topsoil")
    r.fill("#3d2e22")
    r.mottle(0.25, 0.25, 0.16)
    r.shade(1 - ramp(r.noise(0.12, 0.12, 2), 0.25, 0.6), "#1f160f", 0.35)

    r = p["gravel"] = s.place(48, 48, 1.50, 1.50, name="crushed limestone gravel")
    r.fill("#918e86")
    r.mottle(0.22, 0.22, 0.12, warm=False)
    g = r.noise(0.08, 0.08, 2)
    r.light(ramp(g, 0.68, 0.88), "#c8c4b8", 0.25)
    r.shade(1 - ramp(g, 0.18, 0.38), "#54524c", 0.25)

    r = p["mower"] = s.place(36, 48, 0.86, 1.12, name="turf mower deck")
    r.fill("#2c6b3f")
    r.mottle(0.3, 0.3, 0.08)
    r.fill("#23262b", r.oval(0.43, 0.52, 0.24, 0.24))
    r.fill("#9aa2a8", r.oval(0.43, 0.52, 0.11, 0.11))
    r.fill("#d9a12e", r.box(0.14, 0.82, 0.72, 0.90))

    # Indoor walls
    wide, deep, high = IX1 - IX0, IZ1 - IZ0, CEIL - FLOOR_Y
    r = p["ineast"] = s.place(172, 72, deep, high, name="east tool wall indoors")
    paint_tool_rack_wall(r)

    r = p["inwest"] = s.place(172, 72, deep, high, name="west wall indoors")
    oh.planks(r, "#8f7558", 0.22, 0.45)
    oh.daylight(r.cut(IZ1 - (-0.30) - 0.82, 1.02 - FLOOR_Y - 0.08, IZ1 - (-0.30) + 0.82, 2.20 - FLOOR_Y + 0.08, "west window in"), ST)

    r = p["inback"] = s.place(148, 72, wide, high, name="back wall indoors")
    oh.planks(r, "#8a7054", 0.22, 0.45)
    oh.daylight(r.cut(-3.35 - IX0 - 0.72, 1.05 - FLOOR_Y - 0.08, -3.35 - IX0 + 0.72, 2.18 - FLOOR_Y + 0.08, "rear window in"), ST, "roller:0.45")

    r = p["infront"] = s.place(148, 72, wide, high, name="front wall indoors")
    oh.planks(r, "#8a7054", 0.22, 0.45)
    oh.daylight(r.cut(IX1 - 0.25 - 0.74, 0.96 - FLOOR_Y - 0.08, IX1 - 0.25 + 0.74, 2.18 - FLOOR_Y + 0.08, "front window in"), ST)

    r = p["timber"] = s.place(24, 96, 0.36, 2.28, name="timber post")
    oh.planks(r, "#8a613d", 0.16, 0.4)
    r.shade(1 - ramp(r.Y, 0.0, 0.35), SOOT, 0.42)

    p.update(oh.swatches(s, dict(
        concrete="#a8a49b",
        limestone="#cbc3af",
        trim_green="#254a36",
        wood_dark="#593c24",
        mower_green="#2c6b3f",
        wheel_dark="#23262b",
        bulb_warm="#fff0b8",
    )))
    s.save(png)
    return s, p


def inner_wall(k, r, way, at, a0, a1, holes=()):
    u = (lambda a: a - a0) if way in ("south", "west") else (lambda a: a1 - a)
    for a, b, y0, y1 in wall_pieces(a0, a1, FLOOR_Y, CEIL, holes):
        x0, x1 = sorted((u(a), u(b)))
        getattr(k, way)(a, b, y0, y1, at, r.uv(x0, y0 - FLOOR_Y, x1, y1 - FLOOR_Y))


def build_near(s, p):
    k = Skin(s)
    conc = p["concrete"].uv()
    lime = p["limestone"].uv()
    tgreen = p["trim_green"].uv()
    timber = p["timber"].uv()
    wdark = p["wood_dark"].uv()

    # 1. Footings, entrance aprons & lean-to concrete pad
    k.box(-4.00, -1.10, -0.32, FLOOR_Y, Z1, 4.54, conc, "SEWU")
    k.box(-1.55, 0.25, -0.32, FLOOR_Y, -4.98, Z0, conc, "NEWU")
    k.box(X1, X2 + 0.01, -0.36, FLOOR_Y, ZL0 - 0.02, ZL1 + 0.02, conc, "NSEU", uvs={"U": p["leanto_pad"].uv()})

    # 2. West enclosed olive-clapboard tool house exterior walls & gable roof
    p["front"].holed(k, Z1, [MOWER_DOOR], top=EAVE)
    p["front"].gable(k, Z1, EAVE, RIDGE)
    p["back"].holed(k, Z0, [REAR_DOOR], top=EAVE)
    p["back"].gable(k, Z0, EAVE, RIDGE)
    p["west"].flat(k, X0, Z0, Z1, BASE, EAVE)
    p["east"].holed(k, X1, [SIDE_DOOR], top=EAVE)

    # Projecting window sills & door lintels
    k.box(0.25 - 0.75, 0.25 + 0.75, 0.88, 0.96, Z1, Z1 + 0.10, tgreen, "SEWUD")
    k.box(-2.55 - 1.24, -2.55 + 1.24, 2.32, 2.42, Z1, Z1 + 0.10, tgreen, "SEWUD")
    k.box(-3.35 - 0.72, -3.35 + 0.72, 0.97, 1.05, Z0 - 0.10, Z0, tgreen, "NEWUD")
    k.box(-0.65 - 0.69, -0.65 + 0.69, 2.18, 2.28, Z0 - 0.10, Z0, tgreen, "NEWUD")
    k.box(X0 - 0.10, X0, 0.94, 1.02, -0.30 - 0.82, -0.30 + 0.82, tgreen, "WNSUD")

    # Swung-open double mower doors (+Z) & rear open door (-Z)
    dleaf = p["door_leaf"].uv()
    for side in (-1, 1):
        hx = -2.55 + side * 1.21
        k.box(hx - 0.035, hx + 0.035, FLOOR_Y, FLOOR_Y + 2.24, Z1 + 0.01, Z1 + 1.07, tgreen, "NSEWUD",
              uvs={"E": dleaf if side < 0 else op.flip(dleaf), "W": op.flip(dleaf) if side < 0 else dleaf})
    k.box(-0.04, 0.68, FLOOR_Y, FLOOR_Y + 2.10, Z0 - 0.11, Z0 - 0.05, tgreen, "NEWU",
          uvs={"N": p["door_leaf"].uv(0, 0, 0.72, 2.10)})

    # Dark-slate gable roof & off-center red-brick chimney
    oh.gable_roof(k, p["slate_roof"], p["trim_green"], "z", -1.75, -4.34, 3.74, 3.53, EAVE, RIDGE + 0.12,
                  thick=0.13, under=p["under_roof"], board=0.14)
    k.box(-4.14, -3.56, 3.30, 4.77, -2.69, -2.11, p["chimney"].uv(), "NSEW")
    k.box(-4.19, -3.51, 4.77, 4.87, -2.74, -2.06, lime, "NSEWUD")

    # 3. East open-sided timber lean-to, galvanized tin roof, backfill bins, curbstones & wheelbarrow
    for pz_l in (ZL0 + 0.16, -0.35, ZL1 - 0.16):
        k.box(4.80, 4.96, FLOOR_Y, 2.30, pz_l - 0.08, pz_l + 0.08, timber, "NSEW")
    k.box(4.79, 4.97, 2.21, 2.35, ZL0, ZL1, timber, "NSEWUD")
    beam(k, (4.88, 1.82, ZL1 - 0.16), (4.88, 2.24, ZL1 - 0.72), 0.09, 0.09, timber)
    beam(k, (4.88, 1.82, ZL0 + 0.16), (4.88, 2.24, ZL0 + 0.72), 0.09, 0.09, timber)

    sloped_slab(
        k,
        [(X1 - 0.04, ZL0 - 0.22), (X2 + 0.22, ZL0 - 0.22), (X2 + 0.22, ZL1 + 0.22), (X1 - 0.04, ZL1 + 0.22)],
        [2.98, 2.32, 2.32, 2.98],
        [3.10, 2.44, 2.44, 3.10],
        p["tin_roof"].uv(),
        p["under_roof"].uv(),
        tgreen,
    )

    # Heavy timber-cribbed topsoil & crushed-gravel backfill bins
    k.box(1.56, 4.82, FLOOR_Y, 0.92, -3.55, -3.41, wdark, "NSEWU")
    for bx_div in (3.22, 4.76):
        k.box(bx_div - 0.06, bx_div + 0.06, FLOOR_Y, 0.86, -3.41, -1.55, wdark, "SEWU")
    # Mounded dark topsoil & grey limestone gravel pyramids
    for (cx, cz, bw, bd, tw, td, top_h, m_uv) in (
        (2.42, -2.48, 1.44, 1.78, 0.76, 0.92, 0.74, p["soil"].uv()),
        (3.98, -2.48, 1.38, 1.78, 0.72, 0.90, 0.68, p["gravel"].uv()),
    ):
        lo = [(cx - bw / 2, FLOOR_Y + 0.02, cz + bd / 2), (cx + bw / 2, FLOOR_Y + 0.02, cz + bd / 2),
              (cx + bw / 2, FLOOR_Y + 0.02, cz - bd / 2), (cx - bw / 2, FLOOR_Y + 0.02, cz - bd / 2)]
        hi = [(cx - tw / 2, top_h, cz + td / 2), (cx + tw / 2, top_h, cz + td / 2),
              (cx + tw / 2, top_h, cz - td / 2), (cx - tw / 2, top_h, cz - td / 2)]
        for i in range(4):
            j = (i + 1) % 4
            k.quad([lo[i], lo[j], hi[j], hi[i]], m_uv)
        k.quad(hi, m_uv)

    # Stacked spare blank limestone curbstones & green cemetery wheelbarrow
    k.box(3.82, 4.68, FLOOR_Y, FLOOR_Y + 0.20, 1.91, 2.39, lime, "NSEWU")
    k.box(3.85, 4.71, FLOOR_Y + 0.20, FLOOR_Y + 0.40, 1.92, 2.38, lime, "NSEWU")

    mgreen = p["mower_green"].uv()
    whdark = p["wheel_dark"].uv()
    k.box(3.51, 3.59, FLOOR_Y + 0.02, FLOOR_Y + 0.38, 0.97, 1.33, whdark, "NSEWU")
    wb_lo = [(3.27, FLOOR_Y + 0.26, 1.02), (3.83, FLOOR_Y + 0.26, 1.02), (3.83, FLOOR_Y + 0.26, 0.18), (3.27, FLOOR_Y + 0.26, 0.18)]
    wb_hi = [(3.21, FLOOR_Y + 0.58, 1.07), (3.89, FLOOR_Y + 0.58, 1.07), (3.89, FLOOR_Y + 0.58, 0.05), (3.21, FLOOR_Y + 0.58, 0.05)]
    for i in range(4):
        j = (i + 1) % 4
        k.quad([wb_lo[i], wb_lo[j], wb_hi[j], wb_hi[i]], mgreen)
    k.quad(wb_hi, p["soil"].uv(0, 0, 0.68, 1.0))
    for hx_wb in (3.32, 3.78):
        beam(k, (hx_wb, FLOOR_Y + 0.20, 1.12), (hx_wb, FLOOR_Y + 0.46, -0.15), 0.05, 0.05, timber)
        k.box(hx_wb - 0.025, hx_wb + 0.025, FLOOR_Y, FLOOR_Y + 0.28, 0.095, 0.145, whdark, "NSEW")

    # 4. Walkable Tool-House Interior (`inside` node!)
    k.start_inside()
    k.up(IX0, IX1, IZ0, IZ1, FLOOR_Y, p["floor"].uv())
    k.up(-2.55 - 1.125, -2.55 + 1.125, IZ1, Z1, FLOOR_Y, conc)
    k.up(-0.65 - 0.60, -0.65 + 0.60, Z0, IZ0, FLOOR_Y, conc)
    k.up(IX1, X1, 0.55 - 0.625, 0.55 + 0.625, FLOOR_Y, conc)
    oh.floor(k, p["under_roof"], IX0, IX1, IZ0, IZ1, CEIL, big=3.6, down=True)

    inner_wall(k, p["inback"], "south", IZ0, IX0, IX1, [REAR_DOOR])
    inner_wall(k, p["infront"], "north", IZ1, IX0, IX1, [MOWER_DOOR])
    inner_wall(k, p["inwest"], "east", IX0, IZ0, IZ1)
    inner_wall(k, p["ineast"], "west", IX1, IZ0, IZ1, [SIDE_DOOR])

    oh.jambs(k, tgreen, "south", -2.55 - 1.125, -2.55 + 1.125, FLOOR_Y, 2.32, Z1, T)
    oh.jambs(k, tgreen, "north", -0.65 - 0.60, -0.65 + 0.60, FLOOR_Y, 2.18, Z0, T)
    oh.jambs(k, tgreen, "east", 0.55 - 0.625, 0.55 + 0.625, FLOOR_Y, 2.18, X1, T)

    # Sexton's marker-repair oak workbench + two green watering cans
    k.box(-0.16, 1.26, FLOOR_Y, FLOOR_Y + 0.88, 2.09, 2.81, timber, "NSEW")
    k.box(-0.20, 1.30, FLOOR_Y + 0.88, FLOOR_Y + 0.94, 2.06, 2.84, wdark, "NSEWUD")
    for wx_can in (0.15, 0.82):
        k.box(wx_can - 0.10, wx_can + 0.10, FLOOR_Y + 0.94, FLOOR_Y + 1.20, 2.35, 2.55, mgreen, "NSEWU")

    # Parked green commercial walk-behind turf mower along west wall
    k.box(-4.68, -3.82, FLOOR_Y + 0.06, FLOOR_Y + 0.35, -0.01, 1.11, mgreen, "NSEWUD",
          uvs={"U": p["mower"].uv()})
    k.box(-4.45, -4.05, FLOOR_Y + 0.35, FLOOR_Y + 0.56, 0.28, 0.68, whdark, "NSEWU")
    for mx_h in (-4.52, -3.98):
        beam(k, (mx_h, FLOOR_Y + 0.30, 0.05), (mx_h, FLOOR_Y + 0.98, -0.58), 0.045, 0.045, whdark)
    beam(k, (-4.54, FLOOR_Y + 0.98, -0.58), (-3.96, FLOOR_Y + 0.98, -0.58), 0.045, 0.045, whdark)

    # Warm ceiling utility light fixture
    k.box(-1.86, -1.64, CEIL - 0.08, CEIL, -0.80, 0.40, p["bulb_warm"].uv(), "NSEWD")

    oh.bake(
        k,
        strength=0.48,
        inset=0.6,
        inside=lambda q: 0.96 if (IX0 - 0.01 < q[0] < IX1 + 0.01 and IZ0 - 0.01 < q[2] < IZ1 + 0.01 and 0.04 < q[1] < CEIL + 0.02) else None,
    )
    return k


def build_far(s, p):
    """Distance LOD (84 triangles, 1 surface) keeping olive tool house, brick chimney and open east tin lean-to."""
    k = Skin(s)
    conc = p["concrete"].uv()
    tgreen = p["trim_green"].uv()
    timber = p["timber"].uv()
    lime = p["limestone"].uv()

    p["front"].flat(k, Z1, X0, X1, BASE, EAVE)
    p["front"].gable(k, Z1, EAVE, RIDGE)
    p["back"].flat(k, Z0, X0, X1, BASE, EAVE)
    p["back"].gable(k, Z0, EAVE, RIDGE)
    p["west"].flat(k, X0, Z0, Z1, BASE, EAVE)
    p["east"].flat(k, X1, Z0, Z1, BASE, EAVE)

    oh.gable_roof(k, p["slate_roof"], p["trim_green"], "z", -1.75, -4.34, 3.74, 3.53, EAVE, RIDGE + 0.12,
                  thick=0.13, far=True, board=0.14)
    k.box(-4.14, -3.56, 3.30, 4.85, -2.69, -2.11, p["chimney"].uv(), "NSEWU", uvs={"U": lime})

    # East lean-to pad, 3 posts & sloped tin roof
    k.box(X1, X2, -0.24, FLOOR_Y, ZL0, ZL1, conc, "SEU", uvs={"U": p["leanto_pad"].uv()})
    for pz_l in (ZL0 + 0.16, -0.35, ZL1 - 0.16):
        k.box(4.80, 4.96, FLOOR_Y, 2.34, pz_l - 0.09, pz_l + 0.09, timber, "SE")
    sloped_slab(
        k,
        [(X1 - 0.04, ZL0 - 0.22), (X2 + 0.22, ZL0 - 0.22), (X2 + 0.22, ZL1 + 0.22), (X1 - 0.04, ZL1 + 0.22)],
        [2.98, 2.32, 2.32, 2.98],
        [3.10, 2.44, 2.44, 3.10],
        p["tin_roof"].uv(),
        p["under_roof"].uv(),
        tgreen,
        far=True,
    )

    oh.bake(k, strength=0.25, inset=0.9)
    return k


def main():
    oc.reset()
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    solid = op.borrow_solid(importlib.import_module(TODAY), NAME)
    s, p = paint(png)
    k = build_near(s, p)
    k.make(NAME, png, part="outside")
    k.make("inside", png, part="inside")
    print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
    solid.name = "solid-colonly"
    op.export_painted(
        NAME,
        ROOT,
        "The painted municipal cemetery sexton's and groundskeeping tool shed: olive clapboard tool house on a "
        "limestone skirt under a dark-slate gable roof with brick chimney, swung-open double mower doors, blank "
        "grounds sign, workbench, tool rack and walk-behind mower, joined to an open east timber lean-to with "
        "topsoil and gravel bins, curbstones and wheelbarrow. One role, `painted`, in its own colors. The "
        "tool-house room is in `inside`. Same solid shape as oxgate_cemetery_shed.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted cemetery tool shed, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
