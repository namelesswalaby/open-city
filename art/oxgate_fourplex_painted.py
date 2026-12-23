"""The painted Oxgate fourplex: today's `oxgate_fourplex` (14.0 x 11.0 m, two storeys of brick and sage shingle under
a hipped roof with an off-centre front dormer, west bay, east chimney, shared front porch and two-storey back porch)
drawn the painted way.

Same footprint, solid shape, stair hall, doors and walk-in ground-floor homes (west one-bedroom and east two-bedroom)
as today's model, which is not changed. Brick, mortar, shingles, double-hung windows, curtains, sill life, trim and
wallpaper are painted into one 1024 x 1024 image; the rooms are in their own `inside` node, and `<name>_far` is built
beside it on the quarter-size image in one surface.

Run with:  python3 art/build.py oxgate_fourplex_painted
"""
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

WX, WZ = 14.0, 11.0
W, E, N, S = -7.0, 7.0, -5.5, 5.5
T, IT = 0.25, 0.12
BASE, FY = -0.35, 0.50
CEIL = FY + 2.75       # 3.25
UP = CEIL + 0.25       # 3.50
EAVES = UP + 2.55      # 6.05
OV, RISE = 0.45, 2.70  # ridge at 8.75
GS, GH = FY + 0.85, FY + 2.25
US, UH = UP + 0.80, UP + 2.15
DH = FY + 2.25
HALL_W, HALL_E = -3.0, -0.4
STAIR_X0, STAIR_Z1 = -1.55, -0.2
BAY_Z, BD, BW = 3.2, 0.75, 2.1

STYLES = {
    "": dict(
        seed=4401,
        brick="#8b4a3b",
        shingle="#5e6b58",
        trim="#e6dcc3",
        sash="#f2efe6",
        roof="#4b413c",
        door="#3f5a47",
        door_in="#d8cfbb",
        concrete="#aaa59a",
        deck="#7c7466",
        wood="#6d4f36",
    ),
}


def clad_wall(w, st):
    """Brick ground storey, stone footing, concrete water table, belt course, shingled upper storey and frieze."""
    r = w.r
    # Brick lower half over whole wall first, then shingle upper storey above UP
    op.brick(r, st["brick"])
    # Upper shingled storey (UP to EAVES)
    u_cut = r.cut(0, UP - w.y0, r.mw, EAVES - w.y0, w.r.name + " upper shingle")
    op.shingles(u_cut, st["shingle"], row=0.22, tab=0.26)
    # Stone footing and concrete water table
    foot = w.box(w.a0, w.a1, BASE, FY - 0.10)
    r.fill("#78736b", foot)
    r.shade(foot * r.noise(0.55, 0.25), STAIN, 0.45)
    for y in (BASE + 0.22, BASE + 0.48):
        r.shade(w.box(w.a0, w.a1, y, y + 0.03), SOOT, 0.55)
    w.band(FY - 0.10, FY, st["concrete"])
    # Darker mortar line at ground sill height
    r.fill("#9e8e7e", w.box(w.a0, w.a1, GS - 0.14, GS - 0.10), 0.75)
    # Belt course between brick and shingle, corner boards upstairs, and eaves frieze
    w.band(UP - 0.08, UP + 0.08, st["trim"])
    for a, b in ((0.0, 0.14), (r.mw - 0.14, r.mw)):
        m = r.box(a, UP + 0.08 - w.y0, b, EAVES - 0.24 - w.y0)
        r.fill(st["trim"], m)
        r.shade(m * r.noise(0.2, 0.8), STAIN, 0.25)
    w.band(EAVES - 0.24, EAVES, st["trim"])
    w.grime(EAVES - 0.24, foot=0.42, green=0.18 if w.way == "north" else 0.0)


def paint_front(w, st):
    clad_wall(w, st)
    r = w.r
    # Ground windows & shared front doorway
    w.window(-5.0, GS, GH, 1.50, dict(trim=st["trim"], sash=st["sash"], cloth="#f3ead6"),
             hang="lace", life=("plant",), lights=2, glow=0.35, name="front west ground window", cross=True)
    w.doorway(-1.7, 1.25, FY, DH, st, "front doorway", hall="#524436")
    # Transom window over the front doorway
    tx0, tx1 = w.span(-2.32, -1.08)
    tq = r.cut(tx0, DH + 0.06 - w.y0, tx1, DH + 0.46 - w.y0, "front transom")
    tq.fill(st["trim"])
    op.pane(tq, 0.08, 0.06, tq.mw - 0.08, tq.mh - 0.06, warm=0.5)
    tq.raised(0, 0, tq.mw, tq.mh, 0.03)
    # Four apartment mailboxes beside the door & porch lantern
    for k in range(4):
        mx = -0.84 + (k % 2) * 0.28
        my = FY + 1.25 + (k // 2) * 0.30
        col = "#3f5a47" if k == 2 else "#9ca1a3"
        m = w.box(mx, mx + 0.24, my, my + 0.26)
        r.shade(w.box(mx + 0.03, mx + 0.27, my - 0.04, my + 0.24), NIGHT, 0.45)
        r.fill(col, m)
    oh.lantern(w, -2.75, DH + 0.05)

    w.window(1.4, GS, GH, 2.10, dict(trim=st["trim"], sash=st["sash"], cloth="#d8c08a"),
             hang="drape", life=("lamp",), lights=3, glow=0.45, name="front east living window", cross=True)
    w.window(5.1, GS, GH, 1.15, dict(trim=st["trim"], sash=st["sash"], cloth="#e9e2d0"),
             hang="blind:0.4", life=("cat",), lights=1, name="front east bedroom window", cross=True)

    # Upper windows
    up_specs = [
        (-5.6, 1.00, "blind:0.35", (), 0.2),
        (-3.7, 1.00, "lace", ("drawings",), 0.4),
        (-1.7, 0.70, "roller:0.5", (), 0.0),
        (1.0, 1.15, "drape", ("tv",), 0.3),
        (3.1, 1.15, "lace", ("plant",), 0.35),
    ]
    for idx, (mid, wd, hang, life, gl) in enumerate(up_specs):
        w.window(mid, US, UH, wd, dict(trim=st["trim"], sash=st["sash"], cloth="#efe6d2"),
                 hang=hang, life=life, lights=2 if wd >= 1.1 else 1, glow=gl,
                 name="front upper window %d" % (idx + 1), cross=True)
    w.pipe(-6.72, 0.05, EAVES - 0.24, "#9d978a")
    w.drips(((-5.0, GS - 0.16, 0.6), (1.4, GS - 0.16, 0.7), (5.1, GS - 0.16, 0.5), (-3.9, UP - 0.08, 0.9)))


def paint_back(w, st):
    clad_wall(w, st)
    r = w.r
    w.window(-5.4, GS, GH, 1.10, dict(trim=st["trim"], sash=st["sash"], cloth="#dfd5be"),
             hang="roller:0.45", lights=1, name="back west ground window", cross=True)
    w.doorway(-2.27, 1.10, FY, DH, st, "back hall doorway", hall="#4b3e31")
    w.doorway(0.70, 1.10, FY, DH, st, "back porch doorway", hall="#4b3e31")
    w.window(2.4, GS, GH, 1.20, dict(trim=st["trim"], sash=st["sash"], cloth="#f3ead6"),
             hang="lace", life=("bottles",), lights=2, glow=0.35, name="back kitchen window", cross=True)
    w.window(5.6, FY + 1.45, GH, 0.70, dict(trim=st["trim"], sash=st["sash"], cloth="#e6dfd0"),
             hang="blind:0.6", lights=1, name="back bath window")

    # Upper windows + shut upper porch door
    w.window(-5.4, US, UH, 1.10, dict(trim=st["trim"], sash=st["sash"]),
             hang="sheet:stripes", lights=1, name="back upper window 1")
    w.window(-3.4, US, UH, 0.70, dict(trim=st["trim"], sash=st["sash"]),
             hang="blind:0.5", lights=1, name="back upper window 2")
    dx0, dx1 = w.span(0.70 - 0.62, 0.70 + 0.62)
    dq = r.cut(dx0, UP - w.y0, dx1, UP + 2.22 - w.y0, "upper back porch door")
    dq.fill(st["trim"])
    op.door(dq, 0.12, 0.0, dq.mw - 0.12, dq.mh - 0.12, st["door"], glass=True, lights=True)
    w.window(2.4, US, UH, 1.20, dict(trim=st["trim"], sash=st["sash"], cloth="#f0e6d2"),
             hang="lace", life=("lamp",), lights=2, glow=0.45, name="back upper window 3", cross=True)
    w.window(5.6, US, UH, 0.90, dict(trim=st["trim"], sash=st["sash"]),
             hang="blind:0.3", life=("cooler",), lights=1, name="back upper window 4")

    oh.meter(w, -3.55, 1.35)
    oh.meter(w, -3.95, 1.35)
    w.pipe(6.68, 0.05, EAVES - 0.24, "#928c80")
    w.drips(((-5.4, GS - 0.16, 0.7), (2.4, GS - 0.16, 0.6), (-1.2, UP - 0.08, 1.0), (4.8, UP - 0.08, 0.8)))


def paint_west(w, st):
    clad_wall(w, st)
    # Backup fill behind the bay opening for the far model
    w.doorway(BAY_Z, BW, FY + 0.55, GH, st, "west bay opening", hall="#3d342b")
    w.window(-0.6, GS, GH, 1.00, dict(trim=st["trim"], sash=st["sash"], cloth="#f3ead6"),
             hang="lace", life=("plant",), lights=1, glow=0.3, name="west kitchen window", cross=True)
    w.window(-3.9, GS, GH, 1.10, dict(trim=st["trim"], sash=st["sash"], cloth="#c9b49a"),
             hang="drape", lights=1, name="west bedroom window", cross=True)
    for idx, (mid, wd, hang, life) in enumerate(((3.6, 1.0, "blind:0.4", ()),
                                                 (1.6, 1.0, "lace", ()),
                                                 (-2.6, 1.1, "drape", ("candle",)))):
        w.window(mid, US, UH, wd, dict(trim=st["trim"], sash=st["sash"], cloth="#ece2cc"),
                 hang=hang, life=life, lights=1, glow=0.25 if idx == 2 else 0.0,
                 name="west upper window %d" % (idx + 1), cross=True)
    oh.ivy(w, 4.1, 5.4, 0.0, 3.3)
    w.drips(((-0.6, GS - 0.16, 0.6), (-3.9, GS - 0.16, 0.7), (0.4, UP - 0.08, 0.9)))


def paint_east(w, st):
    clad_wall(w, st)
    w.window(3.4, GS, GH, 1.10, dict(trim=st["trim"], sash=st["sash"], cloth="#d8c6a8"),
             hang="drape", lights=1, glow=0.25, name="east front bedroom window", cross=True)
    w.window(-0.8, GS, GH, 1.10, dict(trim=st["trim"], sash=st["sash"], cloth="#eae2cf"),
             hang="blind:0.45", life=("guitar",), lights=1, name="east back bedroom window", cross=True)
    w.window(-3.7, FY + 1.45, GH, 0.60, dict(trim=st["trim"], sash=st["sash"]),
             hang="lace", lights=1, name="east bath window")
    for idx, (mid, wd, hang) in enumerate(((3.4, 1.1, "lace"), (-1.2, 1.0, "sheet:tartan"), (-3.9, 0.8, "blind:0.55"))):
        w.window(mid, US, UH, wd, dict(trim=st["trim"], sash=st["sash"], cloth="#efe6d2"),
                 hang=hang, lights=1, name="east upper window %d" % (idx + 1), cross=True)
    w.pipe(-5.15, 0.05, EAVES - 0.24, "#928c80")
    w.drips(((3.4, GS - 0.16, 0.6), (-0.8, GS - 0.16, 0.7), (-2.4, UP - 0.08, 1.0)))


def paint(st, png):
    s = Sheet(1024, 768, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", W, E, BASE, EAVES, 392, "front wall")
    paint_front(p["front"], st)
    p["back"] = Wall(s, "north", W, E, BASE, EAVES, 364, "back wall")
    paint_back(p["back"], st)
    p["west"] = Wall(s, "west", N, S, BASE, EAVES, 286, "west wall")
    paint_west(p["west"], st)
    p["east"] = Wall(s, "east", N, S, BASE, EAVES, 286, "east wall")
    paint_east(p["east"], st)

    # West bay window face (2.22 m wide x 1.75 m high, 3 lights) and panelled side cheek
    r = p["bay_win"] = s.place(80, 64, BW + 0.12, GH - (FY + 0.55) + 0.06, name="west bay triple window")
    oh.window(r, dict(trim=st["trim"], sash=st["sash"], cloth="#f3ead6"), hang="lace", life=("plant",), lights=3, glow=0.4, cross=True)
    r = p["bay_side"] = s.place(28, 64, BD, GH - (FY + 0.55) + 0.14, name="west bay cheek")
    r.fill(st["trim"])
    r.mottle(0.3, 0.6, 0.05)
    r.raised(0.10, 0.14, BD - 0.10, r.mh - 0.18, 0.03, sunk=True)

    # Front dormer face (2.30 m wide x 2.10 m high including gable)
    r = p["dormer"] = s.place(76, 70, 2.30, 2.10, name="front dormer")
    op.shingles(r, st["shingle"], row=0.20, tab=0.24)
    dq = r.cut(0.45, 0.22, 1.85, 1.30, "dormer window")
    oh.window(dq, dict(trim=st["trim"], sash=st["sash"], cloth="#efe6d2"), hang="lace", lights=2, glow=0.3)

    # Roof shingles, brick swatch (for chimney, porch base, bay base), porch railing, steps
    r = p["roof"] = s.place(256, 136, 7.6, 4.0, name="hipped roof shingles")
    oh.roofing(r, st["roof"], row=0.22, tab=0.34, mend=2, moss=0.22)
    r = p["brick"] = s.place(88, 88, 2.4, 2.4, name="brick work")
    op.brick(r, st["brick"])
    op.weather(r, top=0.35, foot=0.35, runs=2)

    r = p["rail_front"] = s.place(84, 34, 2.0, 0.82, name="front porch rail")
    oh.railing(r, st["trim"], step=0.14, kind="stick")
    r = p["rail_back"] = s.place(112, 36, 2.8, 0.90, name="back porch rail")
    oh.railing(r, st["wood"], step=0.16, kind="stick")

    r = p["step_c"] = s.place(72, 16, 1.9, 0.26, name="concrete step")
    r.fill(st["concrete"])
    r.mottle(0.4, 0.15, 0.10)
    r.light(r.box(0, 0.20, r.mw, 0.26), "#fff8e6", 0.35)
    r.shade(r.box(0, 0, r.mw, 0.06), NIGHT, 0.50)

    r = p["deck"] = s.place(84, 64, 2.6, 2.0, name="porch deck boards")
    oh.planks(r, st["deck"], 0.14, 0.5)

    # Doors (outer green doors & inner cream panel doors)
    r = p["door_ext"] = s.place(48, 96, 1.12, 2.18, name="outer door")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], glass=True, lights=False)
    r = p["door_in"] = s.place(44, 92, 1.00, 2.12, name="inner door")
    op.door(r, 0, 0, r.mw, r.mh, st["door_in"], glass=False, lights=False)

    # Indoor wallpapers, floors, rugs & furniture textures
    r = p["wall_a"] = s.place(120, 110, 3.0, 2.75, name="west home wallpaper")
    oh.papered(r, "#e8dec9", stripe="#dfd2b7", dado="#c9bca2", hang=(("landscape", 1.1, 1.72), ("clock", 2.3, 1.85)))
    r = p["wall_b"] = s.place(120, 110, 3.0, 2.75, name="east home and hall wall")
    oh.papered(r, "#d9e1d6", dado="#bfc8bc", hang=(("family", 0.95, 1.70), ("mirror", 2.15, 1.65)))

    r = p["floor_oak"] = s.place(96, 96, 3.2, 3.2, name="oak floor")
    oh.planks(r, "#8d6a45", 0.13, 0.35)
    r = p["floor_hall"] = s.place(76, 152, 2.6, 5.2, name="hall floor and runner")
    oh.planks(r, "#9c8467", 0.14, 0.35)
    r.fill("#4f6075", r.box(0.65, 0.5, 1.95, 4.6), 0.92)
    r.fill("#c9b07a", np.maximum(r.box(0.72, 0.58, 1.88, 4.52) - r.box(0.80, 0.66, 1.80, 4.44), 0), 0.8)
    r = p["tile"] = s.place(64, 64, 2.0, 2.0, name="bathroom tile")
    r.blocks("#cdd1cc", 0.22, 0.22, 0.016, "#8d928c", vary=0.03, offset=0.0)

    r = p["in_win"] = s.place(48, 64, 1.2, 1.6, name="window indoors")
    oh.daylight(r, dict(trim=st["trim"], cloth="#f3ead6"), "lace")

    # Painted furniture front/top piece (cabinet doors, stove/icebox face)
    r = p["cab_face"] = s.place(72, 36, 1.8, 0.9, name="kitchen cabinets")
    r.fill("#c8bfa8")
    for i in range(3):
        a = 0.06 + i * 0.58
        r.raised(a, 0.08, a + 0.50, 0.68, 0.03, sunk=True)
        r.fill("#7a7264", r.oval(a + 0.43, 0.40, 0.025, 0.025))
    r.raised(0.06, 0.72, 1.74, 0.85, 0.02, sunk=True)

    p.update(oh.swatches(s, dict(
        trim=st["trim"], concrete=st["concrete"], wood=st["wood"], roof=st["roof"],
        dark="#1d1e20", steel="#9ca1a3", plant="#4f6b45", ceiling="#e6e0d2",
        sofa_a="#7a5a3c", sofa_b="#4f6075", bed_a="#c9b89a", bed_b="#9fae9c", white="#eeeeea",
    )))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ geometry helpers
def hipped_roof(k, p, far):
    rx, rz = WX / 2 + OV, WZ / 2 + OV      # 7.45, 5.95
    ridge_x = (WX - WZ) / 2               # 1.50
    y0, y1 = EAVES, EAVES + RISE          # 6.05, 8.75
    ruv = p["roof"].uv()
    tuv = p["trim"].uv()
    k.quad([(-rx, y0, rz), (rx, y0, rz), (ridge_x, y1, 0.0), (-ridge_x, y1, 0.0)], ruv)
    k.quad([(rx, y0, -rz), (-rx, y0, -rz), (-ridge_x, y1, 0.0), (ridge_x, y1, 0.0)], ruv)
    k.quad([(-rx, y0, -rz), (-rx, y0, rz), (-ridge_x, y1, 0.02), (-ridge_x, y1, -0.02)], p["roof"].uv(0, 0, 5.9, 4.0))
    k.quad([(rx, y0, rz), (rx, y0, -rz), (ridge_x, y1, -0.02), (ridge_x, y1, 0.02)], p["roof"].uv(0, 0, 5.9, 4.0))
    if not far:
        k.south(-rx, rx, y0 - 0.10, y0, rz, tuv)
        k.north(-rx, rx, y0 - 0.10, y0, -rz, tuv)
        k.east(-rz, rz, y0 - 0.10, y0, rx, tuv)
        k.west(-rz, rz, y0 - 0.10, y0, -rx, tuv)
        k.down(-rx, rx, S, rz, y0 - 0.10, tuv)
        k.down(-rx, rx, -rz, N, y0 - 0.10, tuv)
        k.down(-rx, W, N, S, y0 - 0.10, tuv)
        k.down(E, rx, N, S, y0 - 0.10, tuv)


def partition(k, r, along, at, a0, a1, gaps):
    """Two-sided interior partition of thickness IT with doorway openings and side jambs."""
    half = IT / 2
    tuv = r.uv(0, 0, 0.15, 2.25)
    for p0, p1, y0, y1 in wall_pieces(a0, a1, FY, CEIL, gaps):
        uv = r.uv(0, y0 - FY, min(r.mw, p1 - p0), min(r.mh, y1 - FY))
        if along == "x":
            k.south(p0, p1, y0, y1, at + half, uv)
            k.north(p0, p1, y0, y1, at - half, flip(uv))
        else:
            k.east(p0, p1, y0, y1, at + half, uv)
            k.west(p0, p1, y0, y1, at - half, flip(uv))
    for mid, wd, y0, y1 in gaps:
        lo, hi = mid - wd / 2, mid + wd / 2
        if along == "x":
            k.east(at - half, at + half, y0, y1, lo, tuv)
            k.west(at - half, at + half, y0, y1, hi, tuv)
        else:
            k.south(at - half, at + half, y0, y1, lo, tuv)
            k.north(at - half, at + half, y0, y1, hi, tuv)


def shed_roof(k, ruv, tuv, x0, x1, z_front, z_wall, y_lo, y_hi, far=False):
    """Sloped porch/bay roof falling from z_wall (y_hi) out to z_front (y_lo)."""
    if z_front > z_wall:
        k.quad([(x0, y_lo, z_front), (x1, y_lo, z_front), (x1, y_hi, z_wall), (x0, y_hi, z_wall)], ruv)
        k.south(x0, x1, y_lo - 0.09, y_lo, z_front, tuv)
        if not far:
            k.down(x0, x1, z_wall, z_front, y_lo - 0.09, tuv)
            k.quad([(x1, y_lo - 0.09, z_front), (x1, y_lo - 0.09, z_wall), (x1, y_hi, z_wall), (x1, y_lo, z_front)], tuv)
            k.quad([(x0, y_lo - 0.09, z_wall), (x0, y_lo - 0.09, z_front), (x0, y_lo, z_front), (x0, y_hi, z_wall)], tuv)
    else:
        k.quad([(x1, y_lo, z_front), (x0, y_lo, z_front), (x0, y_hi, z_wall), (x1, y_hi, z_wall)], ruv)
        k.north(x0, x1, y_lo - 0.09, y_lo, z_front, tuv)
        if not far:
            k.down(x0, x1, z_front, z_wall, y_lo - 0.09, tuv)
            k.quad([(x0, y_lo - 0.09, z_front), (x0, y_lo - 0.09, z_wall), (x0, y_hi, z_wall), (x0, y_lo, z_front)], tuv)
            k.quad([(x1, y_lo - 0.09, z_wall), (x1, y_lo - 0.09, z_front), (x1, y_lo, z_front), (x1, y_hi, z_wall)], tuv)


def model(s, p, st, far, hits):
    k = Skin(s)
    tr, bruv, cuv, ruv = p["trim"].uv(), p["brick"].uv(), p["concrete"].uv(), p["roof"].uv()
    wuv, duv = p["wood"].uv(), p["deck"].uv()

    # 1. Outer walls
    if far:
        p["front"].flat(k, S, W, E, BASE, EAVES)
        p["back"].flat(k, N, W, E, BASE, EAVES)
        p["west"].flat(k, W, N, S, BASE, EAVES)
    else:
        p["front"].holed(k, S, [(-1.7, 1.25, FY, DH)])
        p["back"].holed(k, N, [(-2.27, 1.1, FY, DH), (0.7, 1.1, FY, DH)])
        p["west"].holed(k, W, [(BAY_Z, BW, FY + 0.55, GH)])
    p["east"].flat(k, E, N, S, BASE, EAVES)

    # 2. Hipped roof & off-centre front dormer
    hipped_roof(k, p, far)
    dx0, dx1, dz0, dz1 = 3.1 - 1.15, 3.1 + 1.15, 0.3, 4.6
    dy0, dy1 = EAVES + 0.35, EAVES + 1.75
    dm = p["dormer"]
    k.south(dx0, dx1, dy0, dy1, dz1, dm.uv(0, 0, 2.30, 1.40))
    k.quad([(dx0, dy1, dz1), (dx1, dy1, dz1), (3.12, dy1 + 0.70, dz1), (3.08, dy1 + 0.70, dz1)], dm.uv(0, 1.40, 2.30, 2.10))
    k.east(dz0, dz1, dy0, dy1, dx1, dm.uv(0, 0, 0.4, 1.40))
    k.west(dz0, dz1, dy0, dy1, dx0, dm.uv(0, 0, 0.4, 1.40))
    oh.gable_roof(k, p["roof"], p["trim"], "z", 3.1, dz0, dz1 + 0.25, 1.35, dy1, dy1 + 0.72, thick=0.10, far=far,
                  board=0.10, ends=(False, not far))

    # 3. East brick chimney (z = 1.4)
    cz = 1.4
    if far:
        k.box(E, E + 0.55, BASE, EAVES + 3.60, cz - 0.50, cz + 0.50, bruv, "ENS")
    else:
        k.box(E, E + 0.60, BASE, EAVES + 0.85, cz - 0.525, cz + 0.525, bruv, "ENSU")
        k.box(E, E + 0.45, EAVES + 0.85, EAVES + 3.60, cz - 0.41, cz + 0.41, bruv, "ENSW")
        k.box(E - 0.04, E + 0.50, EAVES + 3.60, EAVES + 3.70, cz - 0.46, cz + 0.46, cuv, "NSEWUD")
        k.box(E + 0.12, E + 0.32, EAVES + 3.70, EAVES + 3.88, cz + 0.05, cz + 0.25, p["dark"].uv(), "NSEWU")

    # 4. West bay (x = -7.75 .. -7.0, z = 2.00 .. 4.40)
    bx0 = W - BD
    z_b0, z_b1 = BAY_Z - BW / 2 - 0.15, BAY_Z + BW / 2 + 0.15
    bs_uv = p["bay_side"].uv()
    k.box(bx0, W, BASE, FY + 0.55, z_b0, z_b1, bruv, "WNS")
    k.west(BAY_Z - BW / 2 - 0.06, BAY_Z + BW / 2 + 0.06, FY + 0.55, GH + 0.06, bx0, p["bay_win"].uv())
    k.north(bx0, W, FY + 0.55, GH + 0.14, z_b0, bs_uv)
    k.south(bx0, W, FY + 0.55, GH + 0.14, z_b1, bs_uv)
    k.quad([(bx0 - 0.16, GH + 0.16, z_b0 - 0.10), (bx0 - 0.16, GH + 0.16, z_b1 + 0.10),
            (W, GH + 0.63, z_b1 + 0.10), (W, GH + 0.63, z_b0 - 0.10)], p["roof"].uv(0, 0, 2.6, 1.0))
    if not far:
        k.west(z_b0 - 0.10, z_b1 + 0.10, GH + 0.06, GH + 0.16, bx0 - 0.16, tr)
        k.down(bx0 - 0.16, W, z_b0 - 0.10, z_b1 + 0.10, GH + 0.06, tr)

    # 5. Shared front porch (x = -3.55 .. 0.15, z = 5.50 .. 7.55)
    px0, px1, pz1 = -3.55, 0.15, S + 2.05
    if far:
        k.box(px0, px1, BASE, FY, S, pz1, bruv, "SWU", uvs={"U": cuv})
        k.quad([(px0 - 0.2, FY + 2.75, pz1 + 0.25), (px1 + 0.2, FY + 2.75, pz1 + 0.25),
                (px1 + 0.2, FY + 3.30, S), (px0 - 0.2, FY + 3.30, S)], p["roof"].uv(0, 0, 4.1, 2.3))
        k.south(px0 + 0.05, px0 + 0.45, FY, FY + 2.66, pz1 - 0.15, tr)
        k.south(px1 - 0.30, px1 - 0.10, FY, FY + 2.66, pz1 - 0.15, tr)
    else:
        k.box(px0, px1, BASE, FY - 0.04, S, pz1, bruv, "SEW")
        k.box(px0 - 0.04, px1 + 0.04, FY - 0.04, FY, S, pz1 + 0.04, cuv, "SEWU")
        shed_roof(k, p["roof"].uv(0, 0, 4.1, 2.3), tr, px0 - 0.20, px1 + 0.20, pz1 + 0.25, S, FY + 2.75, FY + 3.30)
        k.box(px0 + 0.01, px0 + 0.49, FY, FY + 1.04, pz1 - 0.49, pz1 - 0.01, bruv, "NSEWU")
        k.box(px0 + 0.12, px0 + 0.38, FY + 1.04, FY + 2.66, pz1 - 0.38, pz1 - 0.12, tr, "NSEW")
        k.box(px1 - 0.30, px1 - 0.10, FY, FY + 2.66, pz1 - 0.30, pz1 - 0.10, tr, "NSEW")
        oh.steps(k, p["step_c"], "south", -1.7, 1.9, pz1 + 0.03, FY, 3, 0.30, cuv)
        k.box(px0 - 0.04, px1 + 0.04, FY + 2.54, FY + 2.72, pz1 - 0.30, pz1 - 0.14, tr, "NSEWD")
        oh.rail(k, p["rail_front"], tr, "z", S, pz1 - 0.49, px0 + 0.08, FY, FY + 0.88)
        k.box(-0.82, -0.08, FY, FY + 0.72, pz1 - 0.36, pz1 - 0.04, bruv, "NSEWU")
        k.box(-0.70, -0.20, FY + 0.72, FY + 0.94, pz1 - 0.30, pz1 - 0.10, p["plant"].uv(), "NSEWU")

    # 6. Two-storey wooden back porch (x = -0.1 .. 4.5, z = -7.7 .. -5.5) & hall stoop
    rx0, rx1, rz0 = -0.1, 4.5, N - 2.2
    if far:
        k.box(rx0, rx1, 0.0, FY, rz0, N, duv, "NU")
        k.box(rx0, rx1, UP - 0.12, UP + 0.85, rz0, N, p["rail_back"].uv(), "NWE")
        k.quad([(rx1 + 0.2, EAVES - 0.26, rz0 - 0.25), (rx0 - 0.2, EAVES - 0.26, rz0 - 0.25),
                (rx0 - 0.2, EAVES + 0.03, N), (rx1 + 0.2, EAVES + 0.03, N)], p["roof"].uv(0, 0, 5.0, 2.5))
        oh.bake(k, strength=0.25, inset=1.2)
        return k

    k.box(rx0, rx1, FY - 0.10, FY, rz0, N, duv, "NWEU")
    k.box(rx0, rx1, UP - 0.12, UP, rz0, N, duv, "NWEUD")
    shed_roof(k, p["roof"].uv(0, 0, 5.0, 2.5), tr, rx0 - 0.20, rx1 + 0.20, rz0 - 0.25, N, EAVES - 0.26, EAVES + 0.03)
    for px in (rx0 + 0.08, 1.9, rx1 - 0.08):
        k.box(px - 0.07, px + 0.07, 0.0, EAVES - 0.26, rz0 + 0.01, rz0 + 0.15, wuv, "NSEW")

    k.north(rx0, rx1, 0.0, FY - 0.10, rz0 + 0.02, p["dark"].uv())
    oh.rail(k, p["rail_back"], wuv, "x", rx0, rx1, rz0 + 0.06, UP, UP + 0.95)
    oh.rail(k, p["rail_back"], wuv, "z", rz0 + 0.06, N, rx0 + 0.06, UP, UP + 0.95)
    oh.rail(k, p["rail_back"], wuv, "z", rz0 + 0.06, N, rx1 - 0.06, UP, UP + 0.95)
    oh.rail(k, p["rail_back"], wuv, "z", rz0 + 0.06, N, rx0 + 0.06, FY, FY + 0.90)
    oh.rail(k, p["rail_back"], wuv, "x", rx0 + 0.06, 2.2, rz0 + 0.06, FY, FY + 0.90)
    # East steps down from back wooden deck (along +X)
    for idx in (1, 2):
        ty = FY * (3 - idx) / 3
        sx0, sx1 = rx1 + 0.30 * (idx - 1), rx1 + 0.30 * idx
        k.box(sx0, sx1, 0.0, ty, (rz0 + N) / 2 - 0.90, (rz0 + N) / 2 + 0.50, duv, "ENSU")

    # Back hall concrete stoop, steps, hood & two yard bins
    k.box(-3.07, -1.47, BASE, FY, N - 1.2, N, cuv, "NEWU")
    oh.steps(k, p["step_c"], "north", -2.27, 1.4, N - 1.2, FY, 3, 0.30, cuv)
    shed_roof(k, p["roof"].uv(0, 0, 1.8, 1.0), tr, -3.10, -1.44, N - 0.90, N, DH + 0.24, DH + 0.52)
    k.box(-5.75, -5.25, 0.0, 1.10, N - 0.72, N - 0.18, p["plant"].uv(), "NSEWU")
    k.box(-5.15, -4.65, 0.0, 1.00, N - 0.72, N - 0.18, p["steel"].uv(), "NSEWU")

    # ==================== INSIDE (`inside` node) ====================
    k.start_inside()
    iw, ie, in_, is_ = W + T, E - T, N + T, S - T   # -6.75, 6.75, -5.25, 5.25
    fy = FY + 0.01

    # Floors (oak in homes, runner in hall, tile in baths) & ceiling
    k.up(iw, HALL_W, in_, is_, fy, p["floor_oak"].uv())
    k.up(HALL_W, HALL_E, in_, is_, fy, p["floor_hall"].uv())
    k.up(HALL_E, ie, in_, is_, fy, p["floor_oak"].uv())
    k.up(-4.60, HALL_W - IT / 2, in_, -3.40, fy + 0.012, p["tile"].uv())
    k.up(3.40 + IT / 2, ie, in_, -2.20, fy + 0.012, p["tile"].uv())
    k.down(iw, ie, in_, is_, CEIL, p["ceiling"].uv())

    # Outer walls' inner faces + jambs + indoor daylight windows
    oh.papers(k, p["wall_a"], "north", iw, HALL_W, is_, FY, CEIL)
    oh.papers(k, p["wall_b"], "north", HALL_W, ie, is_, FY, CEIL, [(-1.7, 1.25, FY, DH)])
    oh.papers(k, p["wall_a"], "south", iw, HALL_W, in_, FY, CEIL)
    oh.papers(k, p["wall_b"], "south", HALL_W, ie, in_, FY, CEIL, [(-2.27, 1.1, FY, DH), (0.7, 1.1, FY, DH)])
    oh.papers(k, p["wall_a"], "east", in_, is_, iw, FY, CEIL, [(BAY_Z, BW, FY + 0.55, GH)])
    oh.papers(k, p["wall_b"], "west", in_, is_, ie, FY, CEIL)

    oh.jambs(k, tr, "south", -1.7 - 0.625, -1.7 + 0.625, FY, DH, S, T, sill=cuv)
    oh.jambs(k, tr, "north", -2.27 - 0.55, -2.27 + 0.55, FY, DH, N, T, sill=cuv)
    oh.jambs(k, tr, "north", 0.7 - 0.55, 0.7 + 0.55, FY, DH, N, T, sill=duv)

    # West bay interior alcove & window seat
    bxi = bx0 + 0.14
    k.box(bxi, iw + 0.02, FY, FY + 0.58, BAY_Z - BW / 2, BAY_Z + BW / 2, wuv, "EU")
    k.east(BAY_Z - BW / 2, BAY_Z + BW / 2, FY + 0.58, GH, bxi, p["in_win"].uv())
    k.south(bxi, iw, FY + 0.55, GH, BAY_Z - BW / 2, tr)
    k.north(bxi, iw, FY + 0.55, GH, BAY_Z + BW / 2, tr)
    k.down(bxi, iw, BAY_Z - BW / 2, BAY_Z + BW / 2, GH, tr)

    # Indoor daylight plates on primary ground windows
    iw_uv = p["in_win"].uv()
    for way, mid, wd, at in (("north", -5.0, 1.5, is_), ("north", 1.4, 2.1, is_),
                             ("south", 2.4, 1.2, in_), ("east", -0.6, 1.0, iw)):
        k.plate(way, mid - wd / 2, mid + wd / 2, GS, GH, at, iw_uv, proud=0.02)

    # Partitions: Hall, West Home (1-bed), East Home (2-bed), and closed stair box
    partition(k, p["wall_b"], "z", HALL_W, in_, is_, [(3.4, 1.1, FY, DH)])
    partition(k, p["wall_b"], "z", HALL_E, in_, is_, [(3.4, 1.1, FY, DH)])
    k.box(STAIR_X0, HALL_E - IT / 2, FY, CEIL, in_, STAIR_Z1, p["wall_b"].uv(), "SW")
    k.plate("south", (STAIR_X0 + HALL_E) / 2 - 0.44, (STAIR_X0 + HALL_E) / 2 + 0.44, FY, FY + 2.10, STAIR_Z1, p["door_in"].uv(), proud=0.02)

    # West home partitions
    partition(k, p["wall_a"], "x", 1.2, iw, HALL_W - IT / 2, [(-5.0, 1.1, FY, DH)])
    partition(k, p["wall_a"], "x", -2.4, iw, HALL_W - IT / 2, [(-5.15, 1.0, FY, DH)])
    partition(k, p["wall_a"], "z", -4.6, in_, -3.4, [])
    partition(k, p["wall_a"], "x", -3.4, -4.6, HALL_W - IT / 2, [(-3.8, 1.0, FY, DH)])

    # East home partitions
    partition(k, p["wall_b"], "z", 3.4, in_, is_, [(1.6, 1.05, FY, DH), (-0.8, 1.05, FY, DH), (-3.6, 1.0, FY, DH)])
    partition(k, p["wall_b"], "x", 0.6, HALL_E + IT / 2, 3.4 - IT / 2, [(1.5, 1.8, FY, DH)])
    partition(k, p["wall_b"], "x", 0.6, 3.4 + IT / 2, ie, [])
    partition(k, p["wall_b"], "x", -2.2, 3.4 + IT / 2, ie, [])

    # Open door leaves (front, two back, two hall entry doors)
    oh.leaf(k, p["door_ext"], "z", HALL_W + IT / 2 + 0.04, is_ - 1.18, is_ - 0.02, FY + 0.01, FY + 2.18, 0.025, is_ - 1.18)
    oh.leaf(k, p["door_ext"], "z", -2.86, in_ + 0.02, in_ + 1.06, FY + 0.01, FY + 2.16, 0.025, in_ + 1.06)
    oh.leaf(k, p["door_ext"], "z", 1.28, in_ + 0.02, in_ + 1.04, FY + 0.01, FY + 2.14, 0.025, in_ + 1.04)
    oh.leaf(k, p["door_in"], "z", HALL_W - IT / 2 - 0.04, 3.95, 4.99, FY + 0.01, FY + 2.14, 0.02, 4.99)
    oh.leaf(k, p["door_in"], "z", HALL_E + IT / 2 + 0.04, 1.78, 2.82, FY + 0.01, FY + 2.14, 0.02, 1.78)

    # Solid furniture in every room (matching solid-colonly bounds)
    def item(cx, cy, cz, sx, sy, sz, key, sides="NSEWU", front_side=None, front_uv=None):
        uvs = {front_side: front_uv} if front_side else None
        k.box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2, p[key].uv(), sides, uvs=uvs)

    cab_uv = p["cab_face"].uv()
    # West home: living, kitchen, bedroom, bath
    item(-5.3, FY + 0.24, 4.55, 2.0, 0.46, 0.85, "sofa_a", "NEWU")
    item(-5.3, FY + 0.20, 3.60, 0.9, 0.40, 0.50, "wood", "NSEWU")
    item(-3.55, FY + 0.45, 2.10, 0.55, 0.90, 1.00, "wood", "NSWU")
    item(iw + 0.31, FY + 0.45, -0.85, 0.62, 0.90, 2.20, "wood", "NSU" + "E", "E", cab_uv)
    item(iw + 0.33, FY + 0.45, 0.65, 0.66, 0.90, 0.70, "white", "NSEU")
    item(-3.45, FY + 0.85, -1.95, 0.65, 1.70, 0.70, "white", "NSWU")
    item(-4.40, FY + 0.38, 0.20, 0.90, 0.76, 0.75, "wood", "NSEWU")
    item(-5.75, FY + 0.28, -4.50, 2.00, 0.56, 1.40, "bed_a", "NSEU")
    item(-6.40, FY + 0.95, -2.80, 0.60, 1.90, 0.55, "wood", "NSEU")
    item(-3.83, FY + 0.30, -4.85, 1.40, 0.60, 0.72, "white", "EWU" + "S")

    # East home: living, front bedroom, kitchen, back bedroom, bath
    item(1.60, FY + 0.24, 4.60, 2.20, 0.46, 0.85, "sofa_b", "NEWU")
    item(2.95, FY + 0.24, 3.20, 0.80, 0.46, 0.80, "sofa_a", "NSWU")
    item(0.05, FY + 0.95, 1.60, 0.35, 1.90, 1.00, "wood", "NSEU")
    item(5.40, FY + 0.28, 3.80, 2.00, 0.56, 1.50, "bed_b", "NSWU")
    item(4.10, FY + 0.40, 4.85, 0.90, 0.80, 0.50, "wood", "NEWU")
    item(-0.03, FY + 0.45, -2.30, 0.60, 0.90, 3.20, "wood", "NSU" + "E", "E", cab_uv)
    item(2.40, FY + 0.45, -4.90, 1.50, 0.90, 0.60, "wood", "EWU" + "S", "S", cab_uv)
    item(3.00, FY + 0.85, -2.65, 0.65, 1.70, 0.60, "white", "NSWU")
    item(1.60, FY + 0.38, -1.60, 1.20, 0.76, 0.80, "wood", "NSEWU")
    item(5.80, FY + 0.25, -0.35, 1.90, 0.50, 1.10, "bed_a", "NSWU")
    item(6.40, FY + 0.50, -1.70, 0.60, 1.00, 0.50, "wood", "NSWU")
    item(5.90, FY + 0.30, -4.55, 1.50, 0.60, 0.75, "white", "SWU")
    item(4.00, FY + 0.42, -4.95, 0.50, 0.84, 0.40, "white", "SEWU")

    oh.bake(
        k, strength=0.48, inset=0.7,
        inside=lambda q: 1.02 if W + 0.1 < q[0] < E - 0.1 and N + 0.1 < q[2] < S - 0.1 and FY - 0.05 < q[1] < CEIL + 0.05 else None,
    )
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_fourplex", STYLES, paint, model,
              "The painted Oxgate 1920s brick-and-shingle fourplex, shared hall and both ground-floor homes open.")
