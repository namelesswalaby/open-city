"""The painted bandstand: today's `kit_bandstand` (8 m across, stage 0.9 m up, finial near 7.9 m) drawn the painted way.
The one the town uses: bunting tied round the eaves for Sunday's concert, the flyer pasted on the stonework, boards worn
pale where the band stands and tape marks for their chairs.

The same outline (stone drum, five steps, eight posts, railing, bell-cast roof) out of far fewer faces, and the same
solid shape as today's model, which is not changed. The thin woodwork is flat strips. It has a far copy, <name>_far.

Run with:  python3 art/build.py kit_bandstand_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import kit_water_tower_painted as wt
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin

np = op.np
v, unit, on, quad, strip = wt.v, wt.unit, wt.on, wt.quad, wt.strip

APOTHEM = 4.00
RADIUS = APOTHEM / math.cos(math.pi / 8)
FLOOR, EAVE = 0.90, 3.95
POSTS = RADIUS - 0.24
SIDE = 2 * POSTS * math.sin(math.pi / 8)

STYLE = dict(seed=9171, stone="#b6afa0", cap="#d6d0c2", deck="#7d5938", trim="#f2ede0", roof="#3d6b59", brass="#cfa446")


def corner(i, r, y):
    """The octagon's corners, as today's model numbers them: side i runs from corner i to i+1, left to right from outside."""
    return on(math.radians(67.5 - (i % 8) * 45.0), r, y)


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    around = 8 * 2 * RADIUS * math.sin(math.pi / 8)
    r = p["stone"] = s.place(1008, 52, around, 1.30, name="stone drum")        # side 7 is the front, behind the steps
    op.brick(r, st["stone"], course=0.26, length=0.62, lively=0.2)
    r.shade((1 - oh.ramp(r.Y, 0.35, 0.95)) * (0.4 + 0.6 * r.noise(0.8, 0.3)), STAIN, 0.6)
    side = around / 8
    for i in (0, 6):                                                            # the flyers either side of the steps
        x = side * (i + 0.5)
        r.fill("#f3ecd6", r.box(x - 0.75, 0.48, x + 0.75, 1.20))
        r.shade(r.box(x - 0.75, 0.48, x + 0.75, 0.51), SOOT, 0.5)
        r.letters("BAND", x, 0.92, 0.2, "#8c2f26", thick=0.22, thin=0.15, serif=False)
        r.letters("SUNDAY 7", x, 0.62, 0.19, "#26527a", thick=0.22, thin=0.15, serif=False)
    for i in range(14):
        r.drip(r.rng.uniform(0.2, around - 0.2), 1.3, r.rng.uniform(0.3, 1.0), 0.14, STAIN, 0.4)
    long = 8 * SIDE
    r = p["frieze"] = s.place(1008, 24, long, 0.45, name="eaves beam")
    r.fill(st["trim"])
    r.shade(r.box(0, 0.13, long, 0.16), SOOT, 0.55)
    for i in range(8):
        x0 = SIDE * i
        for j in range(3):                                                      # bunting, three swags to a side
            a = x0 + 0.08 + j * (SIDE - 0.16) / 3
            w = (SIDE - 0.16) / 3
            r.fill("#b0342c", r.poly([(a, 0.40), (a + w, 0.40), (a + w * 0.8, 0.20), (a + w * 0.5, 0.11), (a + w * 0.2, 0.20)]))
            r.fill("#f6f2e6", r.poly([(a + w * 0.12, 0.40), (a + w * 0.88, 0.40), (a + w * 0.68, 0.27), (a + w * 0.5, 0.22), (a + w * 0.32, 0.27)]))
            r.fill("#2c4a7c", r.poly([(a + w * 0.28, 0.40), (a + w * 0.72, 0.40), (a + w * 0.5, 0.31)]))
        for x in (x0 + 0.04, x0 + SIDE - 0.12):
            r.shade(r.box(x, 0, x + 0.08, 0.20), SOOT, 0.45)
    r = p["cornice"] = s.place(1008, 10, 8 * 3.71, 0.20, name="cornice")
    r.fill(st["trim"])
    r.shade(r.box(0, 0, r.mw, 0.05), SOOT, 0.5)
    r.light(r.box(0, 0.15, r.mw, 0.20), "#ffffff", 0.3)
    r.shade(r.noise(1.2, 0.2) ** 2, STAIN, 0.35)
    r = p["roof"] = s.place(1008, 190, 26.0, 4.9, name="roof")                  # wrapped round; v runs up the slope
    r.fill(st["roof"])
    r.mottle(1.6, 1.0, 0.16)
    for x in np.arange(0.0, 26.0, 26.0 / 32):
        r.shade(r.box(x, 0, x + 0.05, 4.9), "#1c382e", 0.55)
        r.light(r.box(x + 0.05, 0, x + 0.10, 4.9), "#b8e0cc", 0.3)
    for i in range(9):
        r.fill("#24453a", r.box(26.0 / 8 * i - 0.09, 0, 26.0 / 8 * i + 0.09, 4.9))     # the hips
    for i in range(40):
        r.drip(r.rng.uniform(0.3, 25.7), r.rng.uniform(1.0, 4.9), r.rng.uniform(0.3, 1.4), 0.09, "#8fc4ae", 0.4)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.3), NIGHT, 0.4)
    wide = 2 * (RADIUS + 0.12)
    r = p["deck"] = s.place(220, 220, wide, wide, name="stage floor")
    oh.planks(r, st["deck"], 0.22, 0.5)
    c = wide / 2
    r.fill("#b08a60", r.oval(c, c, 2.6, 2.2, 0.9), 0.35)
    for dx, dy in ((-1.8, 0.6), (-0.9, 1.3), (0.2, 1.5), (1.3, 1.1), (0.0, -0.9)):   # where the chairs go
        r.fill("#e8d27a", r.box(c + dx - 0.16, c + dy, c + dx + 0.16, c + dy + 0.06))
        r.fill("#e8d27a", r.box(c + dx - 0.03, c + dy - 0.13, c + dx + 0.03, c + dy + 0.06))
    r.fill("#f3ecd6", r.poly([(c + 1.5, c - 1.7), (c + 1.85, c - 1.6), (c + 1.75, c - 1.1), (c + 1.4, c - 1.2)]))
    r = p["ceiling"] = s.place(96, 96, wide, wide, name="ceiling")
    r.fill("#cfc7b2")
    r.shade((r.X / 0.22) % 1 < 0.2, SOOT, 0.4)
    r = p["post"] = s.place(16, 160, 0.18, 3.05, name="post")                   # y 0.9 at its foot
    r.fill(st["trim"])
    r.shade(r.box(0.13, 0, 0.18, 3.05), SOOT, 0.35)
    r.light(r.box(0.03, 0, 0.07, 3.05), "#ffffff", 0.3)
    for y in (0.88, 1.03, 2.72, 2.9):
        r.shade(r.box(0, y, 0.18, y + 0.05), SOOT, 0.55)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.5), STAIN, 0.45)
    r = p["wood"] = s.place(32, 32, 0.5, 0.5, name="painted wood")
    r.fill(st["trim"])
    r.mottle(0.2, 0.2, 0.07)
    r = p["riser"] = s.place(96, 8, 2.86, 0.18, name="step riser")
    r.fill("#6c4c30")
    r.light(r.box(0, 0.14, 2.86, 0.18), "#e8c89a", 0.4)
    r.shade(r.box(0, 0, 2.86, 0.04), NIGHT, 0.5)
    r = p["tread"] = s.place(96, 10, 2.86, 0.28, name="step tread")
    oh.planks(r, st["deck"], 0.14, 0.5)
    r.fill("#b08a60", r.oval(1.43, 0.14, 0.9, 0.2, 0.8), 0.4)
    r = p["block"] = s.place(64, 48, 1.4, 0.9, name="stone block")
    op.brick(r, st["stone"], course=0.3, length=0.7, lively=0.2)
    r.shade((1 - oh.ramp(r.Y, 0.0, 0.5)) * r.noise(0.5, 0.3), STAIN, 0.6)
    p.update(oh.swatches(s, dict(cap=st["cap"], brass=st["brass"])))
    r = p["lamp"] = s.place(16, 16, 0.4, 0.3, name="lamp")
    r.fill("#f5e8ba")
    r.fill("#fff8d8", r.oval(0.2, 0.15, 0.12, 0.09))
    op.glows(r, 0.0, 0.0, 0.4, 0.3)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def band(k, region, r0, y0, r1, y1, v0=0.0, v1=None, inward=False):
    """A ring of eight faces, the picture wrapped once round, from (r0, y0) to (r1, y1)."""
    v1 = region.mh if v1 is None else v1
    for i in range(8):
        pts = [corner(i, r0, y0), corner(i + 1, r0, y0), corner(i + 1, max(r1, 0.01), y1), corner(i, max(r1, 0.01), y1)]
        if inward:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        quad(k, pts, region.uv(region.mw * i / 8, v0, region.mw * (i + 1) / 8, v1))


def octagon(k, region, r, y, up=True):
    """A flat eight-sided floor or ceiling, the picture laid over it from above: four faces."""
    u0, b, u1, t = region.uv()
    mid = v(0, y, 0)
    for i in (0, 2, 4, 6):
        pts = [mid, corner(i, r, y), corner(i + 1, r, y), corner(i + 2, r, y)]
        if not up:
            pts = pts[::-1]
        half = region.mw / 2
        k.quad_uv(pts, [(u0 + (u1 - u0) * (0.5 + q[0] / (2 * half)), b + (t - b) * (0.5 - q[2] / (2 * half))) for q in pts])


def near(k, p):
    band(k, p["stone"], RADIUS, -0.40, RADIUS, FLOOR - 0.08)
    cap, wood, trim = p["cap"].uv(), p["wood"].uv(), p["cornice"]
    band(k, p["cap"], RADIUS + 0.10, FLOOR - 0.08, RADIUS + 0.10, FLOOR + 0.028)
    octagon(k, p["deck"], RADIUS + 0.10, FLOOR + 0.028)
    for n in range(5):
        top = FLOOR - n * 0.18
        z0, z1 = APOTHEM + n * 0.28, APOTHEM + (n + 1) * 0.28
        k.south(-1.43, 1.43, top - 0.18, top, z1, p["riser"].uv())
        k.up(-1.43, 1.43, z0, z1, top, p["tread"].uv())
    block = p["block"]
    for x in (-1.56, 1.56):
        k.box(x - 0.14, x + 0.14, -0.05, 0.90, APOTHEM, APOTHEM + 1.40, block.uv(), "SEWU", uvs={"S": block.uv(0, 0, 0.3, 0.9), "U": cap})
        k.box(x - 0.08, x + 0.08, 0.90, 1.83, APOTHEM + 1.24, APOTHEM + 1.40, wood, "NSEWU")
        a, b = v(x, FLOOR + 0.88, 3.78), v(x, 1.70, APOTHEM + 1.32)
        k.rail_bar(a, b, (1, 0, 0), 0.09, wood)
    post = p["post"].uv()
    for i in range(8):
        c = corner(i, POSTS, 0)
        k.box(c[0] - 0.09, c[0] + 0.09, FLOOR, EAVE - 0.24, c[2] - 0.09, c[2] + 0.09, post, "NSEW")
    for i in range(7):                                                          # side 7 is the way up: no rail
        out = unit(corner(i, 1, 0) + corner(i + 1, 1, 0))
        for y, tall in ((FLOOR + 0.88, 0.05), (FLOOR + 0.14, 0.04)):
            a, b = corner(i, POSTS, y), corner(i + 1, POSTS, y)
            strip(k, a + out * 0.05, b + out * 0.05, out, tall, wood, both=False)
            strip(k, a - out * 0.05, b - out * 0.05, -out, tall, wood, both=False)
            for lift, normal in ((tall, 1), (-tall, -1)):
                up = v(0, lift, 0)
                strip(k, a + up, b + up, v(0, normal, 0), 0.05, wood, both=False)
        a, b = corner(i, POSTS, 0), corner(i + 1, POSTS, 0)
        for n in range(1, 7):
            foot = a + (b - a) * (n / 7)
            k.rail_bar(foot + v(0, FLOOR + 0.14, 0), foot + v(0, FLOOR + 0.88, 0), out, 0.07, wood)
    edge = 0.09 / math.cos(math.pi / 8)
    band(k, p["frieze"], POSTS + edge, EAVE - 0.29, POSTS + edge, EAVE + 0.16)
    band(k, p["frieze"], POSTS - edge, EAVE - 0.29, POSTS - edge, EAVE + 0.16, inward=True)
    band(k, p["wood"], POSTS + edge, EAVE - 0.29, POSTS - edge, EAVE - 0.29, inward=True)
    octagon(k, p["ceiling"], POSTS, EAVE - 0.02, up=False)
    brass, lamp = p["brass"].uv(), p["lamp"].uv()
    for out in (v(0, 0, 1), v(1, 0, 0)):
        strip(k, v(0, EAVE - 0.55, 0), v(0, EAVE - 0.02, 0), out, 0.03, brass)
    k.box(-0.18, 0.18, EAVE - 0.82, EAVE - 0.54, -0.18, 0.18, lamp, "NSEWUD")
    band(k, p["cornice"], POSTS + edge, EAVE - 0.02, RADIUS + 0.52, EAVE - 0.02)        # under the overhang
    band(k, p["cornice"], RADIUS + 0.52, EAVE - 0.02, RADIUS + 0.66, EAVE + 0.14)
    roof = p["roof"]
    band(k, roof, RADIUS + 0.68, EAVE + 0.12, RADIUS * 0.72, EAVE + 0.96, 0.0, 1.9)
    band(k, roof, RADIUS * 0.72, EAVE + 0.96, RADIUS * 0.34, EAVE + 2.02, 1.9, 3.3)
    band(k, roof, RADIUS * 0.34, EAVE + 2.02, 0.0, EAVE + 3.05, 3.3, 4.9)
    step = math.tau / 6
    for (y0, r0), (y1, r1) in zip(((EAVE + 2.9, 0.20), (EAVE + 3.22, 0.25), (EAVE + 3.42, 0.08)),
                                  ((EAVE + 3.22, 0.25), (EAVE + 3.42, 0.08), (EAVE + 3.90, 0.01))):
        for i in range(6):
            a = i * step
            quad(k, [on(a + step, r0, y0), on(a, r0, y0), on(a, r1, y1), on(a + step, r1, y1)], brass)


def far_off(k, p):
    band(k, p["stone"], RADIUS, -0.40, RADIUS, FLOOR)
    k.south(-1.7, 1.7, -0.05, FLOOR, APOTHEM + 0.7, p["block"].uv())
    k.up(-1.7, 1.7, APOTHEM, APOTHEM + 0.7, FLOOR, p["tread"].uv())
    for i in range(8):
        c = corner(i, POSTS, 0)
        strip(k, c + v(0, FLOOR, 0), c + v(0, EAVE - 0.2, 0), unit(c), 0.09, p["post"].uv())
    band(k, p["frieze"], RADIUS + 0.55, EAVE - 0.29, RADIUS + 0.62, EAVE + 0.14)
    band(k, p["roof"], RADIUS + 0.68, EAVE + 0.12, RADIUS * 0.55, EAVE + 1.45, 0.0, 2.6)
    band(k, p["roof"], RADIUS * 0.55, EAVE + 1.45, 0.0, EAVE + 3.3, 2.6, 4.9)


def model(s, p, st, far, hits):
    k = Skin(s)
    (far_off if far else near)(k, p)
    oh.bake(k, strength=0.2 if far else 0.32, inset=0.5 if far else 0.25)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_bandstand", {"": STYLE}, paint, model, "The painted bandstand.")
