"""The painted house being built: today's `kit_house_frame` (a 9 x 14 m slab, open stud walls, bare trusses half
decked, a banded stack of lumber and a portable toilet) drawn the painted way. A family is waiting for it: a child
has chalked whose room is whose on the slab, there is a banner over the garage, and the framers left their lunch.

The open frame is the outline, so it stays modelled: each stick has only the faces that are ever seen. Same solid
shape as today's model, which is not changed. It has a far copy, <name>_far.

Run with:  python3 art/build.py kit_house_frame_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, SOOT, Sheet, Skin

W, E, N, S = -4.50, 4.50, -7.00, 7.00
SLAB, PLATE, RIDGE = 0.18, 2.88, 5.38
EAVE_X = 4.85

STYLES = {"": dict(seed=2031, pine="#d4ad73", dark="#b48a52", osb="#c49b5c", loo="#2b6ca3")}


# ------------------------------------------------------------------ pictures
def grain(r, base, upright, stamp=None):
    r.fill(base)
    r.mottle(0.35, 0.35, 0.14)
    a, long_, wide = (r.X, r.mh, r.mw) if upright else (r.Y, r.mw, r.mh)
    for i, at in enumerate((0.24, 0.55, 0.80)):
        d = at * wide
        line = r.line(d, 0, d + 0.008, long_, 0.012) if upright else r.line(0, d, long_, d + 0.008, 0.012)
        r.shade(line * (0.4 + 0.6 * r.noise(0.25, i + 1)), "#7a5426", 0.45)
    r.shade(r.noise(0.08, 9) ** 4, "#5a3a18", 0.5)


def flakes(r, base):
    r.fill(base)
    r.mottle(0.10, 0.10, 0.35)
    r.shade(r.noise(0.07, 3) ** 3, "#5a3a18", 0.6)
    r.light(r.noise(0.09, 5) ** 3, "#f0d9a0", 0.6)


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    for i, name in enumerate(("stud", "stud2")):
        r = p[name] = s.place(14, 216, 0.14, 2.7, name=name)
        grain(r, st["pine"] if i == 0 else "#c9a068", True)
        r.shade(r.box(0, 0, 0.14, 0.45, 0.2), SOOT, 0.25)                          # rain has stood round its foot
    r = p["beam"] = s.place(300, 14, 5.0, 0.14, name="beam")
    grain(r, st["pine"], False)
    r = p["header"] = s.place(200, 24, 3.0, 0.24, name="header")
    grain(r, st["dark"], False)
    for x in (0.3, 1.5, 2.7):
        r.fill("#6a6a6a", r.oval(x, 0.12, 0.018, 0.018) + r.oval(x + 0.1, 0.12, 0.018, 0.018))
    r = p["wrote"] = s.place(24, 216, 0.14, 1.6, name="written stud")
    grain(r, st["pine"], True)
    for i, c in enumerate("MEASURE"):
        r.letters(c, 0.07, 1.42 - i * 0.12, 0.08, "#2a2a30", thick=0.24, thin=0.2)
    for i, c in enumerate("TWICE"):
        r.letters(c, 0.07, 0.48 - i * 0.10, 0.07, "#2a2a30", thick=0.24, thin=0.2)

    r = p["slab"] = s.place(360, 560, 9.0, 14.0, name="slab")
    r.fill("#a7a39a")
    r.mottle(2.0, 2.0, 0.12)
    r.mottle(0.2, 0.2, 0.07)
    for x in (3.0, 6.0):
        r.shade(r.line(x, 0, x, 14, 0.04), NIGHT, 0.3)
    r.shade(r.line(0, 7.0, 9, 7.0, 0.04), NIGHT, 0.3)
    r.shade(r.box(0.2, 0.2, 8.8, 13.8) - r.box(0.3, 0.3, 8.7, 13.7), SOOT, 0.35)
    for x, y, w_ in ((1.6, 2.2, 0.9), (6.8, 5.0, 0.6), (5.2, 11.4, 1.1), (2.4, 8.6, 0.5)):   # damp and mud
        r.shade(r.oval(x, y, w_, w_ * 0.7, 0.3) * (0.4 + r.noise(0.4, 4)), SOOT, 0.3)
    for i in range(9):                                                          # boot prints in from the front door
        x, y = 2.3 + (i % 2) * 0.28 + i * 0.05, 0.3 + i * 0.55
        r.shade(r.oval(x, y, 0.08, 0.15), "#5a4630", 0.55)
    chalk = dict(thick=0.2, thin=0.16, serif=False)
    r.letters("BEA'S ROOM", 2.4, 11.6, 0.55, "#e8609a", **chalk)
    r.fill("#e8609a", r.poly([(1.5, 10.5), (3.3, 10.5), (3.3, 10.6), (1.5, 10.6)]))
    r.letters("MOM + DAD", 6.7, 11.0, 0.5, "#4a7ad0", **chalk)
    r.letters("KITCHEN", 2.4, 4.6, 0.5, "#f4f0e0", **chalk)
    r.letters("DOG", 7.2, 3.4, 0.5, "#f0b030", **chalk)
    for dx, dy in ((-0.25, 0.3), (0.0, 0.42), (0.25, 0.3)):
        r.fill("#f0b030", r.oval(7.2 + dx, 2.5 + dy, 0.1, 0.12))
    r.fill("#f0b030", r.oval(7.2, 2.45, 0.24, 0.2))
    for i, (x, y) in enumerate(((4.9, 8.2), (4.9, 8.75), (4.62, 9.3), (5.18, 9.3), (4.9, 9.85))):   # hopscotch
        r.fill("#f4f0e0", r.box(x - 0.27, y - 0.27, x + 0.27, y + 0.27) - r.box(x - 0.22, y - 0.22, x + 0.22, y + 0.22), 0.85)
        r.letters(str(i + 1), x, y - 0.14, 0.28, "#f4f0e0", **chalk)
    r.fill("#b03030", r.box(7.5, 7.4, 8.1, 7.75))                                  # the lunch tin and flask
    r.fill("#d8d8d8", r.box(7.75, 7.76, 7.85, 7.82))
    r.fill("#2f6a4a", r.oval(8.35, 7.55, 0.11, 0.11))
    for x, y in ((6.0, 1.3), (1.2, 6.2), (7.9, 9.4)):                               # sawdust and offcuts
        r.light(r.oval(x, y, 0.55, 0.4, 0.25) * r.noise(0.06, 7), "#f0d090", 0.9)
        r.fill(st["pine"], r.line(x - 0.2, y, x + 0.25, y + 0.12, 0.09))

    r = p["slabside"] = s.place(300, 16, 9.0, 0.43, name="slab edge")
    r.fill("#8d897f")
    r.mottle(0.5, 0.2, 0.15)
    r.shade(r.box(0, 0, 9, 0.2, 0.1) * (0.5 + r.noise(0.4, 2)), "#5a4630", 0.55)

    r = p["osb"] = s.place(300, 164, 4.9, 2.66, name="sheathing")
    flakes(r, st["osb"])
    for i in range(1, 4):
        r.shade(r.line(i * 1.22, 0, i * 1.22, 2.66, 0.02), NIGHT, 0.55)
    for i in range(4):
        for k in range(8):
            r.fill("#5a5a5e", r.oval(i * 1.22 + 0.07, 0.15 + k * 0.33, 0.014, 0.014))
    r.letters("THIS SIDE OUT", 2.45, 1.7, 0.16, "#3a2a1a", thick=0.18, thin=0.15, serif=False)
    r.letters("THIS SIDE OUT", 2.45, 0.6, 0.16, "#3a2a1a", thick=0.18, thin=0.15, serif=False)
    r = p["wrap"] = s.place(110, 130, 2.2, 2.5, name="house wrap")
    r.fill("#ebeae4")
    r.mottle(0.6, 0.3, 0.08)
    for i in range(5):
        r.letters("SNUGWRAP", 0.6 + (i % 2) * 0.9, 0.3 + i * 0.45, 0.14, "#3a6aa0", thick=0.2, thin=0.17, serif=False)
    r.shade(r.line(0.1, 2.5, 1.0, 1.4, 0.05) + r.line(1.6, 2.4, 2.2, 1.1, 0.04), SOOT, 0.2)
    r = p["deck"] = s.place(300, 210, 8.7, 5.4, name="roof deck")
    flakes(r, "#bd9456")
    for i in range(1, 5):
        r.shade(r.line(0, i * 1.1, 8.7, i * 1.1, 0.03), NIGHT, 0.5)
    for i in range(8):
        r.shade(r.line(i * 1.22 + 0.4, 0, i * 1.22 + 0.4, 5.4, 0.02), NIGHT, 0.4)
    r.shade(r.noise(1.5, 6) ** 2, SOOT, 0.3)

    r = p["banner"] = s.place(220, 44, 2.7, 0.52, name="banner")
    r.fill("#f4efe0")
    r.fill("#c8403a", r.box(0, 0, 2.7, 0.05) + r.box(0, 0.47, 2.7, 0.52))
    r.letters("OUR HOUSE SOON!", 1.35, 0.17, 0.17, "#2a4a7a", thick=0.2, thin=0.17)

    r = p["lumber"] = s.place(230, 40, 4.6, 0.72, name="lumber sides")
    r.fill("#d4ad73")
    for i in range(1, 8):
        r.shade(r.line(0, i * 0.09, 4.6, i * 0.09, 0.015), NIGHT, 0.5)
    r.mottle(0.6, 0.09, 0.2)
    for x in (0.9, 3.7):
        r.fill("#222528", r.box(x - 0.035, 0, x + 0.035, 0.72))
    r = p["ends"] = s.place(70, 40, 1.35, 0.72, name="lumber ends")
    r.fill("#8a6a40")
    for i in range(9):
        for k in range(8):
            x, y = 0.02 + i * 0.148 + (k % 2) * 0.01, 0.005 + k * 0.09
            r.fill("#dcb880" if (i * 5 + k * 3) % 7 else "#c49a62", r.box(x, y, x + 0.132, y + 0.075))
            r.fill("#a87c48", r.oval(x + 0.066, y + 0.02, 0.025, 0.012))
    r = p["sheets"] = s.place(150, 30, 2.46, 0.44, name="sheet stack")
    r.fill("#c49b5c")
    for i in range(1, 9):
        r.shade(r.line(0, i * 0.049, 2.46, i * 0.049, 0.012), NIGHT, 0.55)
    r = p["tarp"] = s.place(70, 70, 1.28, 1.2, name="tarp")
    r.fill("#395c78")
    r.mottle(0.3, 0.3, 0.25)
    r.shade(r.line(0.2, 0, 0.5, 1.2, 0.06) + r.line(0.9, 0, 0.8, 1.2, 0.05), NIGHT, 0.35)
    r.light(r.line(0.3, 0, 0.6, 1.2, 0.03) + r.line(1.0, 0, 0.9, 1.2, 0.03), "#9ac0e0", 0.4)

    r = p["loo"] = s.place(70, 132, 1.16, 2.16, name="toilet side")
    r.fill(st["loo"])
    for x in (0.2, 0.45, 0.70, 0.95):
        r.shade(r.line(x, 0, x, 2.16, 0.04), NIGHT, 0.3)
        r.light(r.line(x + 0.05, 0, x + 0.05, 2.16, 0.02), "#9ad0ff", 0.25)
    r.shade(r.box(0, 0, 1.16, 0.4, 0.2) * (0.5 + r.noise(0.2, 8)), "#4a3a28", 0.6)
    r = p["door"] = s.place(70, 132, 1.16, 2.16, name="toilet door")
    r.fill(st["loo"])
    r.shade(r.box(0.17, 0.05, 0.99, 2.00) - r.box(0.21, 0.09, 0.95, 1.96), NIGHT, 0.6)
    for k in range(5):
        r.shade(r.box(0.32, 1.66 + k * 0.05, 0.84, 1.68 + k * 0.05), NIGHT, 0.7)
    r.fill("#f4f0e0", r.box(0.30, 1.28, 0.86, 1.52))
    r.letters("KNOCK", 0.58, 1.34, 0.12, "#8a2a1a", thick=0.22, thin=0.18, serif=False)
    r.fill("#c8c8c8", r.box(0.82, 1.00, 0.92, 1.18))
    r.fill("#c8302a", r.oval(0.87, 1.24, 0.035, 0.035))
    r.shade(r.box(0, 0, 1.16, 0.3, 0.2) * (0.5 + r.noise(0.2, 8)), "#4a3a28", 0.6)

    p.update(oh.swatches(s, dict(white="#eef0f2", black="#222528")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the frame
def two(k, pts, uv, back=None):
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], back or uv)


def studs_x(k, p, z, x0, x1, gaps):
    """The same studs, plates and headers as today's wall along X."""
    x, i = x0, 0
    while x <= x1 + 0.02:
        if not any(abs(x - gx) < gw / 2.0 - 0.06 for gx, gw, _ in gaps):
            k.box(x - 0.045, x + 0.045, SLAB, PLATE, z - 0.07, z + 0.07, p["stud" if i % 3 else "stud2"].uv(), "NSEW")
        x, i = x + 0.65, i + 1
    for gx, gw, gh in gaps:
        k.box(gx - gw / 2 - 0.09, gx + gw / 2 + 0.09, SLAB + gh, SLAB + gh + 0.24, z - 0.072, z + 0.072, p["header"].uv(0, 0, gw + 0.18, 0.24), "NSUD")
        for sx in (-1, 1):
            c = gx + sx * (gw / 2.0 + 0.05)
            k.box(c - 0.05, c + 0.05, SLAB, PLATE, z - 0.071, z + 0.071, p["stud2"].uv(), "NSEW")
    k.box(x0, x1, PLATE - 0.10, PLATE, z - 0.075, z + 0.075, p["beam"].uv(0, 0, min(5.0, x1 - x0), 0.14), "NSUD")
    cur = x0
    for c0, c1 in sorted((gx - gw / 2.0, gx + gw / 2.0) for gx, gw, _ in gaps) + [(x1, x1)]:
        if c0 - cur > 0.1:
            k.box(cur, c0, SLAB, SLAB + 0.08, z - 0.072, z + 0.072, p["beam"].uv(0, 0, min(5.0, c0 - cur), 0.14), "NSU")
        cur = max(cur, c1)


def studs_z(k, p, x, z0, z1, wins):
    z, i = z0, 0
    while z <= z1 + 0.02:
        top = SLAB + 0.90 if any(abs(z - wz) < 0.72 for wz in wins) else PLATE
        k.box(x - 0.07, x + 0.07, SLAB, top, z - 0.045, z + 0.045, p["stud" if i % 3 else "stud2"].uv(0, 0, 0.14, top - SLAB), "NSEW")
        z, i = z + 0.65, i + 1
    beam = p["beam"].uv(0, 0, 5.0, 0.14)
    k.box(x - 0.072, x + 0.072, PLATE - 0.10, PLATE, z0, z1, beam, "EWUD")
    k.box(x - 0.072, x + 0.072, SLAB, SLAB + 0.08, z0, z1, beam, "EWU")
    for wz in wins:
        for y0, y1, half in ((SLAB + 0.88, SLAB + 0.96, 0.75), (SLAB + 2.15, SLAB + 2.35, 0.80)):
            k.box(x - 0.074, x + 0.074, y0, y1, wz - half, wz + half, p["header"].uv(0, 0, half * 2, y1 - y0), "EWUD")


def truss(k, p, z, far=False):
    beam, stud = p["beam"].uv(0, 0, 5.0, 0.14), p["stud2"].uv(0, 0, 0.1, 2.5)
    if not far:
        k.box(W - 0.2, E + 0.2, PLATE, PLATE + 0.14, z - 0.04, z + 0.04, beam, "NSUD")
        two(k, [(-0.05, PLATE + 0.14, z), (0.05, PLATE + 0.14, z), (0.05, RIDGE, z), (-0.05, RIDGE, z)], stud)
        for x in (-1.95, 1.95):
            two(k, [(x - 0.045, PLATE, z), (x + 0.045, PLATE, z), (x + 0.045, PLATE + 1.33, z), (x - 0.045, PLATE + 1.33, z)], stud)
    for sx in (-1, 1):
        a, b = sorted((0.0, sx * EAVE_X))
        ya, yb = (PLATE + 0.04, RIDGE) if sx < 0 else (RIDGE, PLATE + 0.04)
        two(k, [(a, ya - 0.16, z), (b, yb - 0.16, z), (b, yb, z), (a, ya, z)], beam)
        if not far:
            k.quad([(a, ya, z + 0.04), (b, yb, z + 0.04), (b, yb, z - 0.04), (a, ya, z - 0.04)], beam)


def deck(k, p, x_low, y_low, x_high, y_high, z0, z1):
    """A sheet of roof decking, seen from above and from below."""
    uv = p["deck"].uv(0, 0, z1 - z0, 5.4)
    a = [(x_low, y_low, z0), (x_low, y_low, z1), (x_high, y_high, z1), (x_high, y_high, z0)]
    if x_low > 0:
        a = [a[1], a[0], a[3], a[2]]
    two(k, a, uv)


def toilet_and_stack(k, p, far):
    white, black = p["white"].uv(), p["black"].uv()
    lx, lz = 6.30, 0.50
    k.box(lx - 0.675, lx + 0.675, 0.14, 0.86, lz - 2.30, lz + 2.30, p["lumber"].uv(), "EW" if far else "NSEWU",
          uvs={"N": p["ends"].uv(), "S": p["ends"].uv(), "U": p["lumber"].uv()})
    k.box(lx - 0.62, lx + 0.62, 0.86, 1.30, lz - 1.63, lz + 0.83, p["sheets"].uv(), "SEWU" if far else "NSEWU",
          uvs={"U": p["osb"].uv(0, 0, 1.24, 2.46)})
    px, pz = 6.55, 5.40
    k.box(px - 0.58, px + 0.58, 0.0, 2.23, pz - 0.58, pz + 0.58, p["loo"].uv(), "NSEW", uvs={"S": p["door"].uv()})
    k.box(px - 0.61, px + 0.61, 2.23, 2.37, pz - 0.61, pz + 0.61, white, "SEWU" if far else "NSEWUD")
    if far:
        return
    for dz in (-1.6, 0.0, 1.6):
        k.box(lx - 0.75, lx + 0.75, 0.0, 0.14, lz + dz - 0.07, lz + dz + 0.07, p["beam"].uv(0, 0, 1.5, 0.14), "NSEW")
    tarp = p["tarp"].uv()
    k.up(lx - 0.64, lx + 0.64, lz - 1.66, lz - 0.40, 1.35, tarp)
    k.east(lz - 1.66, lz - 0.40, 1.00, 1.35, lx + 0.64, tarp)
    k.west(lz - 1.66, lz - 0.40, 1.06, 1.35, lx - 0.64, tarp)
    k.north(lx - 0.64, lx + 0.64, 0.92, 1.35, lz - 1.66, tarp)
    k.box(px - 0.375, px - 0.265, 2.37, 2.74, pz - 0.335, pz - 0.225, white, "NSEWU")


def model(s, p, st, far, hits):
    k = Skin(s)
    k.up(W, E, N, S, SLAB, p["slab"].uv())
    side = p["slabside"].uv()
    k.south(W, E, -0.25, SLAB, S, side)
    k.north(W, E, -0.25, SLAB, N, side)
    k.east(N, S, -0.25, SLAB, E, side)
    k.west(N, S, -0.25, SLAB, W, side)
    # the two sheathed walls, the wrap, and the roof decks
    y0, y1 = SLAB + 0.02, SLAB + 2.68
    two(k, [(W - 0.04, y0, -6.95), (W - 0.04, y0, -2.05), (W - 0.04, y1, -2.05), (W - 0.04, y1, -6.95)], p["osb"].uv())
    two(k, [(-0.05, y0, N - 0.04), (-4.45, y0, N - 0.04), (-4.45, y1, N - 0.04), (-0.05, y1, N - 0.04)], p["osb"].uv(0, 0, 4.4, 2.66))
    deck(k, p, -EAVE_X, PLATE + 0.09, 0.0, RIDGE + 0.05, -7.10, 1.60)
    deck(k, p, EAVE_X, PLATE + 0.09, 1.20, 4.75, -7.10, -1.80)
    k.quad([(0.45, 2.46, S + 0.01), (3.15, 2.46, S + 0.01), (3.15, 2.98, S + 0.01), (0.45, 2.98, S + 0.01)], p["banner"].uv())
    beam = p["beam"].uv(0, 0, 5.0, 0.14)
    k.box(-0.05, 0.05, RIDGE - 0.19, RIDGE + 0.03, -7.15, 7.15, beam, "EW" if far else "NSEWU")
    if far:
        stud = p["stud"].uv()
        for x, z in ((W + 0.07, N + 0.07), (W + 0.07, S - 0.07), (E - 0.07, N + 0.07), (E - 0.07, S - 0.07)):
            two(k, [(x - 0.07, SLAB, z), (x + 0.07, SLAB, z), (x + 0.07, PLATE, z), (x - 0.07, PLATE, z)], stud)
        k.south(W, E, PLATE - 0.12, PLATE, S - 0.07, beam)
        k.north(W, E, PLATE - 0.12, PLATE, N + 0.07, beam)
        k.east(N, S, PLATE - 0.12, PLATE, E - 0.07, beam)
        k.west(N, S, PLATE - 0.12, PLATE, W + 0.07, beam)
        truss(k, p, N + 0.12 + 11 * 1.25, far=True)
        truss(k, p, N + 0.12 + 8 * 1.25, far=True)
    else:
        k.quad([(W - 0.055, y0, -4.70), (W - 0.055, y0, -6.90), (W - 0.055, y0 + 2.5, -6.90), (W - 0.055, y0 + 2.5, -4.70)], p["wrap"].uv())
        studs_x(k, p, S - 0.07, W, E, [(-2.20, 1.40, 2.20), (1.80, 2.80, 2.30)])
        studs_x(k, p, N + 0.07, W, E, [(0.80, 1.60, 2.10)])
        studs_x(k, p, -0.80, W + 0.20, E - 0.20, [(-1.60, 1.80, 2.25)])
        studs_z(k, p, W + 0.07, N + 0.14, S - 0.14, (-4.2, 0.5, 4.4))
        studs_z(k, p, E - 0.07, N + 0.14, S - 0.14, (-4.2, -0.5))
        k.plate("south", -0.57, -0.43, SLAB + 0.4, SLAB + 2.0, -0.80 + 0.07, p["wrote"].uv(), proud=0.004)
        for i in range(12):
            truss(k, p, N + 0.12 + i * 1.25)
    toilet_and_stack(k, p, far)
    oh.bake(k, strength=0.25 if far else 0.45, inside=None, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_house_frame", STYLES, paint, model, "The painted house being built: a family is waiting for it.")
