"""The painted alley garage: today's `kit_alley_garage_1` (3.60 x 6.50 m, ridge 3.885 m, lifting door to +Z, side door east) drawn
the painted way: the doors, the boards, the windows, the corner trim and the roof patch are paint. Two owners.

    kit_alley_garage_1_painted      sage clapboard, a red door, a tidy roof with one new patch
    kit_alley_garage_1_painted_b    grey boards going bare, a sheet of ply where a window was, a hand-painted number off the door

Same size and solid shape as today's model. Each has a far copy, <name>_far. `kit_alley_garage_2_painted` (two cars) uses this too.

Run with:  python3 art/build.py kit_alley_garage_1_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin

BASE, FLOOR = -0.20, 0.05

ONE = dict(W=1.80, S=3.25, eave=2.55, ridge=3.72, over=0.24, thick=0.14, cap=(0.16, 0.09, 0.12, 0.25), patch=-1,
           door=2.70, lights=(-0.80, 0.0, 0.80), light=0.58, windows=(-1.20,))
STYLES = {
    "": dict(seed=4201, wall="#a7b198", trim="#e2ddd0", door="#94503e", roof="#494b4d", tidy=True),
    "_b": dict(seed=4217, wall="#b4aa97", trim="#b9b2a0", door="#6f8088", roof="#54463f", tidy=False),
}


def walls(w, st, eave):
    w.boards(st["wall"], 0.17, 0.2 if st["tidy"] else 0.7)
    if not st["tidy"]:
        w.peel(0.25)
    r = w.r
    m = w.box(w.a0, w.a1, FLOOR, 0.22)
    r.shade(m * r.noise(0.3, 0.2), STAIN, 0.6)
    for a, b in ((w.a0, w.a0 + 0.13), (w.a1 - 0.13, w.a1)):
        r.fill(st["trim"], w.box(a, b, FLOOR, eave))
    w.grime(eave, 0.35 if st["tidy"] else 0.65, 0.0 if st["tidy"] else 0.45)


def overhead_door(w, st, D):
    r = w.r
    half = D["door"] / 2
    r.fill(st["trim"], w.box(-half - 0.12, half + 0.12, FLOOR, 2.34))
    r.shade(w.box(-half - 0.12, half + 0.12, 2.34, 2.40), SOOT, 0.55)
    m = w.box(-half, half, FLOOR, 2.19)
    r.fill(st["door"], m)
    r.shade(m * r.noise(0.5, 0.9, 3), STAIN, 0.25 if st["tidy"] else 0.6)
    for y in (0.62, 1.16, 1.70):
        r.shade(w.box(-half, half, y - 0.025, y + 0.015), NIGHT, 0.55)
        r.light(w.box(-half, half, y + 0.015, y + 0.035), "#fff4dc", 0.3)
    for i, a in enumerate(D["lights"]):
        d = D["light"] / 2
        r.fill(st["trim"], w.box(a - d - 0.03, a + d + 0.03, 1.77, 2.11))
        x0, x1 = w.span(a - d, a + d)
        if not st["tidy"] and i == 0:
            r.fill("#b08b5a", w.box(a - d, a + d, 1.80, 2.08))
            r.shade(w.box(a - d, a + d, 1.80, 2.08) * r.noise(0.4, 0.05, 2), "#6b4a2c", 0.6)
        else:
            op.pane(r, x0, 1.80 - w.y0, x1, 2.08 - w.y0, seed_x=i * 1.9, lights=False)
    r.fill("#2b2c2e", w.box(-0.16, 0.16, 0.90, 0.97))                  # the handle, and the scrape where the bumper goes
    r.shade(w.box(-half, half, FLOOR, 0.40) * r.noise(0.25, 0.1), NIGHT, 0.45)
    if st["tidy"]:
        r.shade(w.box(-half, half, 0.0, FLOOR + 0.05), NIGHT, 0.7)
    else:
        for a in (-half * 0.55, half * 0.7):
            r.drip(w.x(a), 1.75 - w.y0, 0.9, 0.10, RUST, 0.55)
        r.letters("17", w.x(half * 0.52), 1.25 - w.y0, 0.30, "#e9e2cf", thick=0.16, thin=0.12, serif=False, wobble=0.02)


def gable_vent(w, st, D):
    r = w.r
    y = (D["eave"] + D["ridge"]) / 2 - 0.12
    r.fill(st["trim"], w.box(-0.22, 0.22, y - 0.18, y + 0.18))
    r.fill("#26282a", w.box(-0.16, 0.16, y - 0.12, y + 0.12))
    for i in range(3):
        r.fill("#8d8a80", w.box(-0.16, 0.16, y - 0.10 + i * 0.08, y - 0.07 + i * 0.08))


def paint(st, png, D):
    W, S, eave, ridge = D["W"], D["S"], D["eave"], D["ridge"]
    s = Sheet(512, 768 if W < 2 else 1024, seed=st["seed"])
    p = {}
    wide = 232 if W < 2 else 340
    f = p["front"] = Wall(s, "south", -W, W, BASE, ridge, wide, "front")
    walls(f, st, eave)
    overhead_door(f, st, D)
    gable_vent(f, st, D)
    b = p["back"] = Wall(s, "north", -W, W, BASE, ridge, wide * 2 // 3, "back")
    walls(b, st, eave)
    gable_vent(b, st, D)
    r = b.r
    if W > 2:                                                            # the replacement board nobody painted: the back of the two-car one
        board = b.box(-1.2, 1.2, 0.72, 0.98)
        r.fill("#8d7052", board)
        r.shade(board * r.noise(0.5, 0.05, 2), "#5a4030", 0.6)

    e = p["east"] = Wall(s, "east", -S, S, BASE, eave, 320, "east side")
    walls(e, st, eave)
    r = e.r
    r.fill(st["trim"], e.box(0.99, 2.11, FLOOR, 2.20))                   # the side door, toward the front
    d = e.box(1.075, 2.025, FLOOR, 2.09)
    r.fill(st["door"], d)
    r.shade(d * r.noise(0.3, 0.8, 2), STAIN, 0.3 if st["tidy"] else 0.65)
    for y0, y1 in ((0.25, 0.95), (1.10, 1.90)):
        x0, x1 = e.span(1.20, 1.90)
        r.raised(x0, y0 - BASE, x1, y1 - BASE, 0.05, sunk=True)
    r.fill("#c4963f" if st["tidy"] else "#7d6a58", r.oval(e.x(1.20), 1.05 - BASE, 0.05, 0.05))
    for a in D["windows"]:
        r.fill(st["trim"], e.box(a - 0.50, a + 0.50, 0.98, 2.02))
        x0, x1 = e.span(a - 0.41, a + 0.41)
        if st["tidy"]:
            op.pane(r, x0, 1.04 - BASE, x1, 1.94 - BASE, seed_x=2.0, lights=False)
            r.fill(st["trim"], e.box(a - 0.02, a + 0.02, 1.04, 1.94))
        else:
            m = e.box(a - 0.41, a + 0.41, 1.04, 1.94)
            r.fill("#b08b5a", m)
            r.shade(m * r.noise(0.7, 0.05, 2), "#6b4a2c", 0.65)
        r.drip(e.x(a + 0.42), 0.98 - BASE, 0.8, 0.09, STAIN, 0.5)

    w = p["west"] = Wall(s, "west", -S, S, BASE, eave, 240, "west side")
    walls(w, st, eave)
    r = w.r
    if W < 2:                                                            # and the west side of the one-car one
        m = w.box(-2.0, 0.2, 0.80, 1.04)
        r.fill("#8d7052", m)
        r.shade(m * r.noise(0.5, 0.05, 2), "#5a4030", 0.6)
    w.pipe(S - 0.45, 0.15, eave, "#8f938f" if st["tidy"] else "#7d6a58")
    if W > 2:                                                            # the two-car one has a west window too
        a = 0.20
        r.fill(st["trim"], w.box(a - 0.54, a + 0.54, 0.99, 2.01))
        x0, x1 = w.span(a - 0.475, a + 0.475)
        op.pane(r, x0, 1.05 - BASE, x1, 1.95 - BASE, seed_x=4.0, lights=False)

    half, tip, top = roof_shape(D)
    long = 2 * S + 2 * D["over"]
    slope = ((top - tip) ** 2 + half ** 2) ** 0.5
    for side in (-1, 1):
        r = p["roof%d" % side] = s.place(240, int(240 * slope / long) + 4, long, slope, name="roof " + ("west" if side < 0 else "east"))
        oh.roofing(r, st["roof"], row=0.20, mend=0 if st["tidy"] else 2, moss=0.0 if st["tidy"] else 0.6)
        if side == D["patch"]:
            x, wd = long * (0.30 if side < 0 else 0.52), 1.95 if W < 2 else 2.30
            m = r.box(x, slope * 0.22, x + wd, slope * 0.78)
            r.fill("#2b2d30", m, 0.85)
            r.shade(r.box(x, slope * 0.22 - 0.05, x + wd, slope * 0.22), NIGHT, 0.6)
            r.light(r.box(x, slope * 0.78 - 0.04, x + wd, slope * 0.78), "#cfc8b6", 0.25)
    r = p["under"] = s.place(48, 48, 1.5, 1.5, name="under the roof")
    oh.planks(r, "#6a543e", 0.2)
    p.update(oh.swatches(s, dict(trim=st["trim"], roof=st["roof"], concrete="#8e8c84")))
    s.lamps.clear()
    s.save(png)
    return s, p


def roof_shape(D):
    """The upper face of today's roof beams: half width, height at the tip and at the ridge."""
    run, hi, lo = D["W"] + D["over"], D["ridge"] + 0.06, D["eave"] - (0.12 if D["W"] < 2 else 0.14)
    length = ((hi - lo) ** 2 + run ** 2) ** 0.5
    n = (D["thick"] / 2 * (hi - lo) / length, D["thick"] / 2 * run / length)
    half, tip = run + n[0], lo + n[1]
    return half, tip, tip + (hi - lo) / run * half


def model(s, p, st, far, D):
    W, S, eave, ridge = D["W"], D["S"], D["eave"], D["ridge"]
    k = Skin(s)
    p["front"].flat(k, S, -W, W, BASE if far else FLOOR, eave)
    p["front"].gable(k, S, eave, ridge)
    p["back"].flat(k, -S, -W, W, BASE if far else FLOOR, eave)
    p["back"].gable(k, -S, eave, ridge)
    p["east"].flat(k, W, -S, S, BASE if far else FLOOR, eave)
    p["west"].flat(k, -W, -S, S, BASE if far else FLOOR, eave)
    half, tip, top = roof_shape(D)
    end = S + (0.24 if W < 2 else 0.25)                                    # as far out as today's
    oh.gable_roof(k, {-1: p["roof-1"], 1: p["roof1"]}, p["trim"], "z", 0.0, -end, end, half, tip, top,
                  thick=D["thick"], under=p["under"], far=far, board=D["thick"] + 0.02)
    cw, ch, lift, more = D["cap"]
    zc = S + more
    y1 = ridge + lift + ch / 2
    k.box(-cw / 2, cw / 2, y1 - ch - 0.02, y1, -zc, zc, p["roof"].uv(), "EWU" if far else "NSEWU")
    if not far:                                                          # the slab it stands on, and the roof over the side door
        e, z, c = W + 0.07, S + 0.07, p["concrete"].uv()
        for way, a, at in (("south", e, z), ("north", e, -z), ("east", z, e), ("west", z, -e)):
            getattr(k, way)(-a, a, BASE, FLOOR, at, c)
        k.up(-e, e, -z, z, FLOOR - 0.002, c)
        half_door = D["door"] / 2 + 0.12
        k.box(-half_door, half_door, 2.34, 2.42, S, S + 0.09, p["trim"].uv(), "SEWUD")
        k.box(W, W + 0.12, 2.20, 2.26, 0.99, 2.11, p["trim"].uv(), "NSEUD")
    oh.bake(k, strength=0.4, inset=0.3)
    return k


def build_all(file, today, D):
    oh.houses(file, today, STYLES, lambda st, png: paint(st, png, D), lambda s, p, st, far, hits: model(s, p, st, far, D),
              "The painted alley garage, two owners.")


if __name__ == "__main__":
    build_all(__file__, "kit_alley_garage_1", ONE)
