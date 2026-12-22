"""The painted water tower: today's `kit_water_tower` (six legs, 28.9 m to the beacon) drawn the painted way. The town looks
after it and not quite enough: rust weeping from the seams, a patch of newer paint over somebody's climbing trip, the
valve house locked with its notice on the door.

The same outline (legs, braces, catwalk, ladder, tank, roof, beacon) out of far fewer faces, and the same solid shape as
today's model, which is not changed. The thin steel is flat strips. It has a far copy, <name>_far.

Run with:  python3 art/build.py kit_water_tower_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin

np = op.np

N_LEGS, R_BASE, R_TOP, Y_PIER, Y_BAL = 6, 5.20, 4.20, 0.80, 18.30
TANK_R, TANK_TOP, PEAK = 4.25, 24.40, 27.60
BAL_R = TANK_R + 0.78
TIERS = (Y_PIER + 0.30, 6.60, 12.40, Y_BAL - 0.15)

STYLE = dict(seed=9161, tank="#cad7df", stripe="#244263", steel="#a2adb6", dark="#6c7781", concrete="#9a978e")


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    around = 2 * math.pi * TANK_R
    r = p["drum"] = s.place(960, 222, around, 6.2, name="tank wall")          # y 18.3 at its foot
    r.fill(st["tank"])
    r.mottle(2.5, 1.5, 0.08)
    for x in np.arange(0.0, around, around / 16):
        r.shade(r.box(x, 0, x + 0.035, 6.2), "#5a6870", 0.4)
    for y in (1.55, 4.55):
        r.shade(r.box(0, y, around, y + 0.04), "#5a6870", 0.5)
        r.light(r.box(0, y + 0.04, around, y + 0.08), "#ffffff", 0.4)
    band = r.box(0, 2.45, around, 3.75)
    r.fill(st["stripe"], band)                                                  # blank: any town's
    r.fill("#a6b6c2", r.box(0, 2.34, around, 2.46))
    r.fill("#a6b6c2", r.box(0, 3.74, around, 3.86))
    for i in range(26):
        x = r.rng.uniform(0.1, around - 0.1)
        r.drip(x, (6.2, 4.55, 2.34, 1.55)[i % 4], r.rng.uniform(0.4, 1.8), r.rng.uniform(0.05, 0.16), RUST, r.rng.uniform(0.25, 0.6))
    r.fill("#dbe5ea", r.box(around * 0.70, 0.55, around * 0.70 + 2.6, 1.45), 0.92)     # somebody's name, painted out
    r.fill("#b9cad6", r.box(around * 0.18, 4.75, around * 0.18 + 1.5, 5.5), 0.85)
    r.shade(oh.ramp(r.Y, 5.6, 6.2), SOOT, 0.35)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.7), SOOT, 0.45)
    r = p["bowl"] = s.place(960, 110, around, 3.4, name="tank bottom")
    r.fill("#a6b6c2")
    r.mottle(2.0, 1.0, 0.1)
    for x in np.arange(0.0, around, around / 16):
        r.shade(r.box(x, 0, x + 0.035, 3.4), "#4a5860", 0.45)
    for i in range(30):
        r.drip(r.rng.uniform(0.1, around - 0.1), r.rng.uniform(1.5, 3.4), r.rng.uniform(0.5, 2.0), 0.1, RUST, 0.45)
    r.shade((1 - oh.ramp(r.Y, 0.0, 3.0)) * (0.5 + 0.5 * r.noise(0.8, 0.6)), SOOT, 0.5)
    r = p["roof"] = s.place(960, 150, around, 5.0, name="tank roof")
    r.fill("#c2d0d9")
    r.mottle(2.0, 1.2, 0.12)
    for x in np.arange(0.0, around, around / 16):
        r.shade(r.box(x, 0, x + 0.06, 5.0), "#56646c", 0.45)
        r.light(r.box(x + 0.06, 0, x + 0.11, 5.0), "#ffffff", 0.3)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.3), NIGHT, 0.4)
    r.shade(r.noise(1.6, 0.7) ** 3, RUST, 0.6)
    r = p["riser"] = s.place(96, 300, 4.6, 14.0, name="riser pipe")             # y 2.3 at its foot
    r.fill("#a6b6c2")
    r.mottle(1.0, 1.5, 0.12)
    for y in (6.2, 12.2, 15.6):
        r.fill(st["dark"], r.box(0, y - 2.3 - 0.1, 4.6, y - 2.3 + 0.1))
        for x in (0.6, 2.9, 4.1):
            r.drip(x, y - 2.3 - 0.1, 1.4, 0.14, RUST, 0.55)
    r.shade(1 - oh.ramp(r.Y, 0.0, 2.0), STAIN, 0.5)
    for name, colour, seed in (("leg", st["steel"], 3), ("steel", st["dark"], 4)):
        r = p[name] = s.place(14, 256, 0.36, 17.6, name=name)
        r.fill(colour)
        r.mottle(0.3, 1.2, 0.14)
        r.shade(r.noise(0.25, 0.8) ** 3, RUST, 0.75)
        r.shade(1 - oh.ramp(r.Y, 0.0, 2.0), STAIN, 0.45)
        r.light(r.box(0, 0, 0.08, 17.6), "#ffffff", 0.18)
    r = p["house"] = s.place(120, 116, 2.4, 2.3, name="valve house front")
    op.brick(r, st["concrete"], course=0.2, length=0.4, lively=0.12)
    r.fill("#4d555c", r.box(0.62, 0, 1.78, 2.14))
    r.fill("#37424a", r.box(0.70, 0, 1.70, 2.07))
    r.raised(0.78, 0.15, 1.62, 0.9, 0.03, sunk=True)
    r.fill("#c9ccc8", r.box(1.50, 0.94, 1.58, 1.10))
    r.fill("#e8c53a", r.box(0.82, 1.3, 1.58, 1.82))
    r.letters("TOWN", 1.2, 1.60, 0.14, "#2b2825", thick=0.22, thin=0.16, serif=False)
    r.letters("WATER", 1.2, 1.39, 0.14, "#2b2825", thick=0.22, thin=0.16, serif=False)
    r.drip(0.3, 2.3, 1.1, 0.14, STAIN, 0.45)
    r.drip(2.0, 2.3, 0.8, 0.12, STAIN, 0.4)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.6), STAIN, 0.55)
    r = p["houseside"] = s.place(120, 116, 2.4, 2.3, name="valve house side")
    op.brick(r, st["concrete"], course=0.2, length=0.4, lively=0.12)
    r.fill("#4d555c", r.box(0.86, 1.6, 1.54, 2.02))
    for i in range(4):
        r.fill(NIGHT, r.box(0.9, 1.65 + i * 0.09, 1.5, 1.69 + i * 0.09))
    r.drip(1.2, 1.6, 1.0, 0.2, RUST, 0.5)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.6), STAIN, 0.55)
    r = p["concrete"] = s.place(64, 64, 1.5, 1.5, name="concrete")
    r.fill(st["concrete"])
    r.mottle(0.5, 0.5, 0.14)
    r.shade(r.noise(0.3, 0.6) ** 2, STAIN, 0.45)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.5), STAIN, 0.4)
    r = p["deck"] = s.place(256, 24, 32.0, 0.8, name="catwalk floor")
    r.fill("#6a747c")
    r.shade((r.X / 0.5) % 1 < 0.3, NIGHT, 0.35)
    r.shade(r.noise(1.0, 0.3) ** 2, RUST, 0.6)
    r = p["edge"] = s.place(256, 8, 32.0, 0.16, name="catwalk edge")
    r.fill(st["steel"])
    r.light(r.box(0, 0.11, 32.0, 0.16), "#ffffff", 0.35)
    r.shade(r.noise(1.0, 0.1) ** 2, RUST, 0.7)
    r = p["red"] = s.place(16, 16, 0.24, 0.28, name="beacon")
    r.fill("#d9342b")
    r.fill("#ff8a70", r.oval(0.12, 0.16, 0.07, 0.08))
    op.glows(r, 0.0, 0.0, 0.24, 0.28)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def v(x, y, z):
    return np.array([x, y, z], float)


def unit(a):
    return a / (np.linalg.norm(a) or 1.0)


def on(angle, r, y):
    return v(math.cos(angle) * r, y, math.sin(angle) * r)


def leg(i, y):
    t = max(0.0, min(1.0, (y - Y_PIER) / (Y_BAL - Y_PIER)))
    return on(math.tau * i / N_LEGS + math.pi / 6.0, R_BASE + (R_TOP - R_BASE) * t, y)


def quad(k, pts, uv, thin=False):
    u0, v0, u1, v1 = uv
    if thin:
        k.thin.add(len(k.quads))
    k.quad_uv(pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def strip(k, a, b, out, half, uv, both=True):
    """A flat bar from a to b, its face toward `out`; both: seen from behind too."""
    right = unit(np.cross(b - a, out)) * half
    quad(k, [a - right, a + right, b + right, b - right], uv, thin=True)
    if both:
        quad(k, [a + right, a - right, b - right, b + right], uv, thin=True)


def lathe(k, region, sides, profile, v_from=None):
    """Rings (y, radius) turned about the middle, facing out, the picture wrapped once round. A ring of no width is a point."""
    heights = [0.0]
    for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
        heights.append(heights[-1] + math.hypot(y1 - y0, r1 - r0))
    scale = region.mh / heights[-1]
    step = math.tau / sides
    for j, ((y0, r0), (y1, r1)) in enumerate(zip(profile, profile[1:])):
        for i in range(sides):
            a = i * step
            uv = region.uv(region.mw * (1 - (i + 1) / sides), heights[j] * scale, region.mw * (1 - i / sides), heights[j + 1] * scale)
            quad(k, [on(a + step, r0, y0), on(a, r0, y0), on(a, max(r1, 0.01), y1), on(a + step, max(r1, 0.01), y1)], uv)


def ring(k, region, sides, r_in, r_out, y, up):
    step = math.tau / sides
    for i in range(sides):
        a = i * step
        pts = [on(a + step, r_out, y), on(a, r_out, y), on(a, r_in, y), on(a + step, r_in, y)]
        if not up:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        quad(k, pts, region.uv(region.mw * i / sides, 0, region.mw * (i + 1) / sides, region.mh))


def near(k, p):
    conc, steel, post = p["concrete"].uv(), p["steel"].uv(), p["leg"].uv()
    k.box(-1.6, 1.6, -0.45, 0.04, -1.6, 1.6, conc, "NSEWU")
    house, side = p["house"].uv(), p["houseside"].uv()
    k.box(-1.2, 1.2, 0.0, 2.30, -1.2, 1.2, side, "NSEW", uvs={"S": house})
    k.box(-1.3, 1.3, 2.29, 2.43, -1.3, 1.3, conc, "NSEWU")
    lathe(k, p["riser"], 8, [(2.30, 0.74), (16.20, 0.74)])
    for i in range(N_LEGS):
        x, _, z = leg(i, Y_PIER)
        foot = [v(x + dx * 0.72, -0.45, z + dz * 0.72) for dx, dz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        head = [v(x + dx * 0.51, 0.90, z + dz * 0.51) for dx, dz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        for c in range(4):
            d = (c + 1) % 4
            quad(k, [foot[c], foot[d], head[d], head[c]], conc)
        a, b = leg(i, Y_PIER + 0.08), leg(i, Y_BAL)
        out = unit(v(x, 0, z))
        across = unit(np.cross(out, v(0, 1, 0)))
        for n in (out, -out, across, -across):
            strip(k, a + n * 0.18, b + n * 0.18, n, 0.18, post, both=False)
    for t in range(1, len(TIERS)):
        lo, hi = TIERS[t - 1], TIERS[t]
        for i in range(N_LEGS):
            j = (i + 1) % N_LEGS
            out = unit(leg(i, hi) + leg(j, hi))
            out[1] = 0.0
            strip(k, leg(i, hi), leg(j, hi), out, 0.11, steel)
            strip(k, leg(i, lo), leg(j, hi), out, 0.05, steel)
            strip(k, leg(j, lo), leg(i, hi), out, 0.05, steel)
    lathe(k, p["bowl"], 16, [(15.60, 0.72), (16.90, 3.35), (Y_BAL, TANK_R)])
    lathe(k, p["drum"], 16, [(Y_BAL, TANK_R), (TANK_TOP + 0.10, TANK_R)])
    lathe(k, p["roof"], 16, [(TANK_TOP + 0.10, TANK_R + 0.22), (PEAK, 0.42), (PEAK + 0.72, 0.0)])
    lathe(k, p["edge"], 16, [(Y_BAL - 0.16, BAL_R), (Y_BAL, BAL_R)])
    ring(k, p["deck"], 16, TANK_R - 0.02, BAL_R, Y_BAL, True)
    ring(k, p["deck"], 16, TANK_R - 0.06, BAL_R, Y_BAL - 0.16, False)
    step = math.tau / 16
    for i in range(16):
        a, b = on(i * step, BAL_R - 0.05, Y_BAL + 1.08), on((i + 1) * step, BAL_R - 0.05, Y_BAL + 1.08)
        strip(k, a, b, unit(v(a[0] + b[0], 0, a[2] + b[2])), 0.045, steel)
        if i % 2 == 0:
            foot = on(i * step, BAL_R - 0.05, Y_BAL)
            strip(k, foot, a, unit(v(a[0], 0, a[2])), 0.04, steel)
    # the ladder up leg 0, then up the tank's side
    angle = math.pi / 6.0
    out, across = v(math.cos(angle), 0, math.sin(angle)), v(-math.sin(angle), 0, math.cos(angle))
    runs = ((leg(0, 2.60) + out * 0.28, leg(0, Y_BAL + 0.05) + out * 0.28, 10),
            (out * (TANK_R + 0.22) + v(0, Y_BAL, 0), out * (TANK_R + 0.22) + v(0, TANK_TOP + 0.25, 0), 5))
    for a, b, rungs in runs:
        for side in (-0.20, 0.20):
            strip(k, a + across * side, b + across * side, out, 0.035, steel, both=False)
        for n in range(rungs):
            c = a + (b - a) * (n + 0.5) / rungs
            strip(k, c - across * 0.2, c + across * 0.2, out, 0.03, steel, both=False)
    for out in (v(0, 0, 1), v(1, 0, 0)):
        strip(k, v(0, PEAK + 0.62, 0), v(0, PEAK + 1.02, 0), out, 0.04, steel)
    k.box(-0.12, 0.12, PEAK + 1.01, PEAK + 1.29, -0.12, 0.12, p["red"].uv(), "NSEWU")


def far_off(k, p):
    k.box(-1.3, 1.3, 0.0, 2.43, -1.3, 1.3, p["houseside"].uv(), "NSEW", uvs={"S": p["house"].uv()})
    for i in range(N_LEGS):
        a, b = leg(i, 0.0), leg(i, Y_BAL)
        x, _, z = leg(i, Y_PIER)
        side = [unit(v(x, 0, z)) * math.cos(t) + unit(v(-z, 0, x)) * math.sin(t) for t in (math.pi / 2, -math.pi / 6, -5 * math.pi / 6)]
        for n in range(3):                                                    # three-sided: never edge on to nothing
            c, d = side[n] * 0.26, side[(n + 1) % 3] * 0.26
            face = [a + c, a + d, b + d, b + c]
            if np.dot(np.cross(face[1] - face[0], face[3] - face[0]), c + d) < 0:
                face = [a + d, a + c, b + c, b + d]
            quad(k, face, p["leg"].uv(), thin=True)
    strip(k, v(0, 2.3, 0), v(0, 16.0, 0), v(0, 0, 1), 0.72, p["riser"].uv())
    lathe(k, p["bowl"], 8, [(15.60, 0.72), (Y_BAL, BAL_R)])           # flared to the catwalk's width
    lathe(k, p["drum"], 8, [(Y_BAL, TANK_R), (TANK_TOP + 0.10, TANK_R)])
    lathe(k, p["roof"], 8, [(TANK_TOP + 0.10, TANK_R + 0.22), (PEAK + 0.6, 0.0)])


def model(s, p, st, far, hits):
    k = Skin(s)
    (far_off if far else near)(k, p)
    oh.bake(k, strength=0.2 if far else 0.3, inset=0.6 if far else 0.3)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_water_tower", {"": STYLE}, paint, model, "The painted water tower.")
