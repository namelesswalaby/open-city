"""The painted garden flats, the tan ones: today's `kit_garden_flats_b` (72 x 11.2 m, three storeys, flat roof, three
stair halls to walk through, twelve balconies) drawn the painted way, with somebody in every flat.

Two stretches of front, 24 m each, are painted, A and B, and cut at the first floor, so the three entries come out as
A/A, B/B, A/B. One stretch of back, one end wall. Same doors, halls, stairs, steps, balconies and solid shape as today's
model, which is not changed. The boards over the three doors are left blank. It has a far copy.

Run with:  python3 art/build.py kit_garden_flats_b_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

np = op.np
BOT, FL, CUT, TOP, COPE = -0.45, 0.54, 3.54, 10.29, 10.40
X, Z, T = 36.0, 5.6, 0.34
HALL, CEIL = 1.85, 3.26
STAIRS = (-24.0, 0.0, 24.0)
BRICK, BACK_BRICK, TRIM, CONCRETE, DOOR = "#b5966e", "#8c714f", "#2e393e", "#c7c3b8", "#4a3326"
STYLE = {"": dict(seed=1961)}

# per stretch, three storeys, left flat then right: what hangs, its cloth, what is in the window
A = ((("drape", "#8a3f35", "plant"), ("blind:0.5", "#e8e2d2", "lamp")),
     (("sheet:stripes", "#ffffff", "tv"), ("lace", "#f6efdf", "cat")),
     (("roller:0.4", "#d8c08a", ""), ("sheet:tartan", "#ffffff", "boxes")))
B = ((("lace", "#f6efdf", "cat"), ("sheet:flowers", "#ffffff", "")),
     (("blind:0.8", "#ddd6c4", ""), ("drape", "#4f7480", "guitar")),
     (("foil", "#ffffff", ""), ("drape", "#c9853f", "lamp")))
BACK = ((("blind:0.3", "#e8e2d2", "plant"), ("lace", "#f6efdf", "")),
        (("roller:0.6", "#d8c08a", "bottles"), ("sheet:camo", "#ffffff", "cooler")),
        (("card", "#ffffff", ""), ("drape", "#7d5f86", "stars")))


def foot(w, a0, a1):
    r = w.r
    r.fill("#969288", w.box(a0, a1, BOT, FL))
    r.shade(w.box(a0, a1, FL - 0.06, FL), SOOT, 0.5)
    r.mottle(0.7, 0.3, 0.05)


def age(w, a0, a1):
    r = w.r
    w.band(9.55, 9.66, CONCRETE)
    r.shade(w.box(a0, a1, 9.66, 10.29), NIGHT, 0.14)
    r.shade((1 - ramp(r.Y, 0.3, 1.9)) * (0.4 + 0.6 * r.noise(0.8, 0.4)), STAIN, 0.6)
    r.shade(ramp(r.noise(3.5, 3.0), 0.55, 0.85), SOOT, 0.2)


def slider(w, mid, y0, y1, hang, cloth, life, ground):
    """A wide window: the ground floor's picture window, or the glass door out to a balcony."""
    w.window(mid, y0, y1, 3.40, dict(trim=TRIM, cloth=cloth), hang, (life,) if life else (), glow=0.3 if life == "lamp" else 0.04,
             cross=False, name="flat window")
    r = w.r
    for a in ((mid - 0.85, mid, mid + 0.85) if not ground else (mid,)):
        r.fill(TRIM, w.box(a - 0.04, a + 0.04, y0, y1))
    if ground:
        r.fill(CONCRETE, w.box(mid - 1.85, mid + 1.85, y0 - 0.20, y0 - 0.06))
        w.drips(((mid - 1.6, y0 - 0.2, 0.5), (mid + 1.2, y0 - 0.2, 0.4)), a=0.4)


def little(w, mid, y0, hang, cloth, life=""):
    w.window(mid, y0, y0 + 0.95, 0.85, dict(trim=TRIM, cloth=cloth), hang, (life,) if life else (), cross=True, glow=0.04, name="little window")


def front(w, flats, which):
    r = w.r
    op.brick(r, BRICK, lively=0.4)
    foot(w, -12, 12)
    for f, pair in enumerate(flats):
        base = FL + 3 * f
        for x, (hang, cloth, life) in zip((-6.2, 6.2), pair):
            if f == 0:
                slider(w, x, base + 0.85, base + 2.30, hang, cloth, life, True)
            else:
                slider(w, x, base + 0.05, base + 2.30, hang, cloth, life, False)
                r.shade(w.box(x - 2.1, x + 2.1, base - 1.05, base - 0.18), NIGHT, 0.25)          # the balcony's shadow
        for x, h in ((-10.3, ("lace", "#f6efdf", "plant")), (10.3, ("blind:0.6", "#d8d0bc", "")),
                     (-2.9, ("roller:0.5", "#d8c08a", "bottles" if which == "A" else "")), (2.9, ("drape", "#5c7f86" if which == "A" else "#8a5a3a", ""))):
            little(w, x, base + 1.15, *h)
        if f:                                                                     # the tall glass of the stair
            r.fill(TRIM, w.box(-0.90, 0.90, base + 0.22, base + 2.68))
            op.pane(r, w.x(-0.76), base + 0.30 - BOT, w.x(0.76), base + 2.60 - BOT, seed_x=f * 3.0, warm=0.35)
            for y in (base + 1.05, base + 1.85):
                r.fill(TRIM, w.box(-0.76, 0.76, y, y + 0.06))
            r.fill(TRIM, w.box(-0.03, 0.03, base + 0.30, base + 2.60))
    w.doorway(0.0, 1.40, FL, FL + 2.30, dict(trim=TRIM), hall=mix("#d8cfa8", "#4a3a28", 0.6), name="stair doorway")
    oh.lantern(w, 1.15, FL + 1.75)
    x = w.x(-1.15)
    r.fill("#c8a045", r.box(x - 0.18, FL + 1.25 - BOT, x + 0.18, FL + 1.75 - BOT))          # the bells and names
    for i in range(4):
        r.fill("#3a2c14", r.box(x - 0.13, FL + 1.33 + i * 0.10 - BOT, x + 0.13, FL + 1.37 + i * 0.10 - BOT))
    w.pipe(-11.95, 0.1, 9.5, "#6a6254", 0.11)
    for a, y, l in ((-8.6, 9.5, 2.2), (-3.4, 9.5, 1.4), (4.1, 9.5, 2.6), (9.1, 9.5, 1.6)):
        r.drip(w.x(a), y - BOT, l, 0.12, STAIN, 0.4)
    if which == "A":
        oh.ivy(w, 8.2, 9.7, 0.4, 6.4)
    else:
        for a, y in ((-9.0, 5.6), (3.9, 8.6)):                                    # dishes
            xx, b = w.x(a), y - BOT
            r.shade(r.oval(xx + 0.1, b - 0.1, 0.32, 0.34), NIGHT, 0.45)
            r.fill("#aaa89e", r.oval(xx, b, 0.30, 0.34))
            r.shade(r.oval(xx + 0.05, b - 0.05, 0.22, 0.26, 0.5), SOOT, 0.4)
            r.fill("#4a4844", r.line(xx, b - 0.05, xx + 0.16, b + 0.04, 0.04))
    age(w, -12, 12)


def back(w):
    r = w.r
    op.brick(r, BACK_BRICK, lively=0.4)
    foot(w, -12, 12)
    for f, pair in enumerate(BACK):
        base = FL + 3 * f
        for x, (hang, cloth, life) in zip((-6.2, 6.2), pair):
            w.window(x, base + 0.85, base + 2.30, 3.10, dict(trim=TRIM, cloth=cloth), hang, (life,) if life else (), cross=True, name="back window")
            r.fill(CONCRETE, w.box(x - 1.70, x + 1.70, base + 0.65, base + 0.79))
        for x in (-10.2, 2.9):
            little(w, x, base + 1.15, "blind:0.5", "#d8d0bc")
        if f:
            w.window(0.0, base + 0.30, base + 2.60, 1.50, dict(trim=TRIM), "none", ("plant",) if f == 1 else (), cross=True, glow=0.3, name="stair window")
    w.doorway(0.0, 1.40, FL, FL + 2.30, dict(trim=TRIM), hall=mix("#d8cfa8", "#4a3a28", 0.6), name="back doorway")
    oh.lantern(w, -1.15, FL + 1.75)
    for a in (-3.4, -2.8):
        oh.meter(w, a, 1.3)
    x = w.x(10.0)                                                                # the bins, and a mattress nobody claims
    for i, c in enumerate(("#3f5a40", "#4a5058", "#3f5a40")):
        a = x - 1.3 + i * 0.75
        r.shade(r.box(a + 0.08, 0.45, a + 0.72, 1.45), NIGHT, 0.4)
        r.fill(c, r.box(a, 0.45, a + 0.62, 1.55))
        r.fill("#22262a", r.box(a - 0.03, 1.55, a + 0.65, 1.66))
    a = w.x(-10.0)
    r.fill("#c9c0ae", r.box(a - 0.55, 0.45, a + 0.55, 2.35, 0.1))
    for i in range(9):
        r.shade(r.box(a - 0.55, 0.6 + i * 0.19, a + 0.55, 0.63 + i * 0.19), STAIN, 0.6)
    w.pipe(-11.9, 0.1, 9.5, "#6a6254", 0.11)
    w.pipe(4.2, 0.1, 9.5, "#6a6254", 0.11)
    age(w, -12, 12)
    w.drips(((-7.7, 3.8, 1.4), (4.7, 6.8, 1.8), (-4.7, 9.5, 2.0), (8.0, 9.5, 2.4)), a=0.45)


def end(w):
    r = w.r
    op.brick(r, BRICK, lively=0.4)
    foot(w, -Z, Z)
    hangs = (("drape", "#7d5f86", "plant"), ("blind:0.3", "#e8e2d2", "cat"), ("sheet:ducks", "#ffffff", ""), ("lace", "#fbf4e6", "lamp"),
             ("roller:0.5", "#d8c08a", ""), ("none", "#ffffff", "tv"))
    for i, (hang, cloth, life) in enumerate(hangs):
        z, base = (-2.8, 2.8)[i % 2], FL + 3 * (i // 2)
        w.window(z, base + 0.85, base + 2.30, 2.10, dict(trim=TRIM, cloth=cloth), hang, (life,) if life else (), cross=True, name="end window")
        r.fill(CONCRETE, w.box(z - 1.2, z + 1.2, base + 0.65, base + 0.79))
    x = w.x(0.0)                                                                 # a goal chalked on the brick
    for a, b, c, d in ((-0.9, 0.55, -0.9, 1.75), (0.9, 0.55, 0.9, 1.75), (-0.9, 1.75, 0.9, 1.75)):
        r.fill("#f1ecdc", r.line(x + a, b - BOT, x + c, d - BOT, 0.05), 0.75)
    w.pipe(-5.3, 0.1, 9.5, "#6a6254", 0.11)
    age(w, -Z, Z)
    w.drips(((-3.6, 3.8, 1.4), (2.0, 6.8, 1.9), (0.0, 9.5, 2.6)), a=0.4)


def hall_wall(w, left):
    """A side of the stair hall: painted brick to the shoulder, plaster over it, a flat's door, the post."""
    r = w.r
    r.fill("#ede8dc")
    r.mottle(1.4, 1.0, 0.06)
    r.fill("#8d9c94", r.box(0, 0, r.mw, 1.25))
    r.fill(TRIM, r.box(0, 1.22, r.mw, 1.28))
    r.shade(ramp(r.noise(0.5, 0.25), 0.62, 0.85) * r.box(0, 0.2, r.mw, 1.3), SOOT, 0.4)
    a, b = w.span(1.12, 2.08)
    r.fill(TRIM, r.box(a - 0.08, 0, b + 0.08, 2.24))
    op.door(r, a, 0.0, b, 2.16, DOOR if left else "#35546c", glass=False, lights=False)
    if left:
        a, b = w.span(2.9, 4.1)
        r.fill("#c8a045", r.box(a, 0.98, b, 1.72))
        for i in range(6):
            for j in range(2):
                q, c = a + 0.04 + i * 0.19, 1.02 + j * 0.35
                r.raised(q, c, q + 0.17, c + 0.31, 0.018, lit="#f6d98a", dark="#5a431c")
                r.fill("#3a2c14", r.box(q + 0.04, c + 0.22, q + 0.13, c + 0.25))
        x = w.x(-2.0)
        r.fill("#6b4a30", r.box(x - 0.6, 1.35, x + 0.6, 2.10))
        r.fill("#b98f5c", r.box(x - 0.55, 1.40, x + 0.55, 2.05))
        for i, c in enumerate(("#f3ead6", "#e8d27a", "#cfe0e2")):
            r.fill(c, r.box(x - 0.48 + i * 0.34, 1.50 + 0.1 * (i % 2), x - 0.2 + i * 0.34, 1.90 + 0.05 * (i % 2)))
    else:
        x = w.x(3.4)
        for s in (-0.52, 0.52):                                                  # somebody's bicycle
            r.shade(np.maximum(r.oval(x + s, 0.35, 0.34, 0.34) - r.oval(x + s, 0.35, 0.30, 0.30), 0), "#15120f", 0.9)
        for q in ((-0.52, 0.35, -0.2, 0.78), (-0.2, 0.78, 0.36, 0.8), (-0.2, 0.78, 0.0, 0.32), (0.0, 0.32, 0.36, 0.8), (-0.52, 0.35, 0.0, 0.32), (0.36, 0.95, 0.52, 0.35)):
            r.fill("#a8472f", r.line(x + q[0], q[1], x + q[2], q[3], 0.045))
        x = w.x(-1.4)
        r.fill("#c0472c", r.box(x - 0.09, 0.95, x + 0.09, 1.45))
    r.fill("#5a4a38", r.box(0, 0, r.mw, 0.13))
    r.shade(ramp(r.Y, r.mh - 0.5, r.mh), SOOT, 0.35)


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    for n, flats in (("A", A), ("B", B)):
        p[n] = Wall(s, "south", -12, 12, BOT, TOP, 640, "front " + n)
        front(p[n], flats, n)
    p["back"] = Wall(s, "north", -12, 12, BOT, TOP, 560, "back")
    back(p["back"])
    p["end"] = Wall(s, "east", -Z, Z, BOT, TOP, 270, "end wall")
    end(p["end"])
    for n, way in (("hallleft", "east"), ("hallright", "west")):
        p[n] = Wall(s, way, -(Z - T), Z - T, FL, CEIL, 340, "stair hall " + n)
        hall_wall(p[n], n == "hallleft")
    r = p["roof"] = s.place(200, 40, 71.0, 10.6, name="roof")
    op.tar(r, 4.0)
    r = p["parapet"] = s.place(200, 14, 24.0, 0.75, name="parapet from the roof")
    r.fill(BACK_BRICK)
    r.shade((r.Y / 0.15) % 1 < 0.18, SOOT, 0.5)
    r.shade(1 - ramp(r.Y, 0.0, 0.4), SOOT, 0.5)
    r = p["coping"] = s.place(240, 10, 24.0, 0.45, name="coping")
    r.fill(CONCRETE)
    r.shade((r.X / 1.5) % 1 < 0.02, NIGHT, 0.6)
    r.mottle(0.6, 0.2, 0.09)
    r = p["slab"] = s.place(96, 16, 4.2, 0.60, name="balcony slab edge")
    r.fill(CONCRETE)
    r.mottle(0.5, 0.3, 0.08)
    r.light(r.box(0, 0.54, 4.2, 0.60), "#ffffff", 0.3)
    r.shade(r.box(0, 0, 4.2, 0.14) * r.noise(0.2, 0.3), STAIN, 0.7)
    r = p["step"] = s.place(64, 20, 2.2, 0.60, name="stoop")
    r.fill("#c2beb2")
    r.mottle(0.4, 0.3, 0.13)
    r.light(r.box(0, 0.54, 2.2, 0.60), "#fff4e0", 0.4)
    r.shade(r.box(0, 0, 2.2, 0.08), SOOT, 0.5)
    r = p["bulkhead"] = s.place(100, 48, 4.2, 2.0, name="stair bulkhead")
    op.brick(r, BACK_BRICK)
    r.fill("#4a4e52", r.box(1.6, 0, 2.6, 1.7))
    r.shade(1 - ramp(r.Y, 0.0, 0.5), SOOT, 0.45)
    p["door"] = s.place(36, 74, 1.08, 2.24, name="stair door")
    op.door(p["door"], 0, 0, 1.08, 2.24, DOOR, lights=False)
    r = p["terrazzo"] = s.place(76, 76, 2.8, 2.8, name="hall floor")
    r.fill("#dad4c7")
    r.mottle(0.07, 0.07, 0.10, octaves=1)
    r.mottle(1.5, 1.5, 0.08)
    r.shade(r.oval(1.4, 1.4, 1.0, 1.5, 0.6), SOOT, 0.22)
    p["tread"] = s.place(38, 12, 1.1, 0.26, name="stair tread")
    oh.planks(p["tread"], "#6e4b2e", 0.13)
    p.update(oh.swatches(s, dict(trim=TRIM, concrete=CONCRETE, ceiling="#ddd6c2", sign="#f0eadc", riser="#4a3220")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def moved(k, n0, sx):
    """Quads drawn about the middle, moved along to their place."""
    for i in range(n0, len(k.quads)):
        pts, uv, t, role = k.quads[i]
        k.quads[i] = ([(q[0] + sx, q[1], q[2]) for q in pts], uv, t, role)


def twoway(k, pts, uv):
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], uv)


def balcony(k, p, x, y, far):
    edge = p["slab"].uv()
    k.box(x - 2.1, x + 2.1, y - 0.18, y, Z, Z + 1.36, edge, "S" if far else "SEWUD")
    if far:
        return
    iron = p["trim"].uv()
    zf = Z + 1.33
    k.box(x - 2.09, x + 2.09, y + 0.98, y + 1.06, zf - 0.04, zf + 0.04, iron)
    for a in (-2.05, 0.0, 2.05):
        k.box(x + a - 0.035, x + a + 0.035, y, y + 0.98, zf - 0.035, zf + 0.035, iron, "SNEW")
    for s in (-1, 1):
        a = x + s * 2.06
        k.box(a - 0.04, a + 0.04, y + 0.98, y + 1.06, Z, zf, iron)


def entry(k, p, x, d, hits):
    """The stoop, its rails and the flat roof over a door. d: +1 the front, -1 the back."""
    con, st = p["concrete"].uv(), p["step"]
    face, way = ("S", "south") if d > 0 else ("N", "north")
    for a, b, top in ((0.0, 0.80, FL), (0.80, 1.04, FL - 0.18), (1.04, 1.28, FL - 0.36)):    # treads and risers
        lo, hi = sorted((d * (Z + a), d * (Z + b)))
        k.up(x - 1.1, x + 1.1, lo, hi, top, st.uv(0, 0.1, 2.2, 0.5))
        getattr(k, way)(x - 1.1, x + 1.1, top - 0.18 if top > 0.2 else 0.0, top, d * (Z + b), st.uv(0, 0.42, 2.2, 0.60))
    for s in (-1, 1):                                                    # a cheek each side
        a = x + s * 1.1
        pts = [(a, 0.0, d * Z), (a, 0.0, d * (Z + 1.28)), (a, 0.20, d * (Z + 1.28)), (a, FL, d * (Z + 0.80))]
        if s * d > 0:
            pts = [pts[1], pts[0], (a, FL, d * Z), pts[3]]
        else:
            pts = [pts[0], pts[1], pts[3], (a, FL, d * Z)]
        k.quad(pts, st.uv(0, 0, 1.3, 0.6))
    iron = p["trim"].uv()
    for hx in (-1.04, 1.04):
        a = x + hx
        z0, z1 = d * (Z + 0.44), d * (Z + 1.26)
        twoway(k, [(a, 1.41, z0), (a, 0.87, z1), (a, 0.93, z1), (a, 1.47, z0)], iron)
        twoway(k, [(a, 0.0, z1 - 0.03), (a, 0.0, z1 + 0.03), (a, 0.90, z1 + 0.03), (a, 0.90, z1 - 0.03)], iron)
    lo, hi = sorted((d * Z, d * (Z + 1.44)))
    k.box(x - 1.7, x + 1.7, FL + 2.56, FL + 2.76, lo, hi, con, "EWUD" + face)
    if d > 0:
        k.south(x - 0.9, x + 0.9, FL + 2.58, FL + 2.74, Z + 1.485, p["sign"].uv())
        for px in (-1.5, 1.5):
            k.box(x + px - 0.045, x + px + 0.045, 0.0, FL + 2.56, Z + 1.235, Z + 1.325, iron, "S" + ("E" if px < 0 else "W"))
    oh.jambs(k, p["trim"].uv(), way, x - 0.70, x + 0.70, FL, FL + 2.30, d * Z, T)


def outside(k, p, far):
    door = [] if far else [(0.0, 1.40, FL, FL + 2.30)]
    for sx, (low, high) in zip(STAIRS, (("A", "A"), ("B", "B"), ("A", "B"))):
        n0 = len(k.quads)
        if far and low == high:
            p[low].flat(k, Z, -12, 12, BOT, TOP)
        else:
            p[low].holed(k, Z, door, bottom=BOT, top=CUT)
            p[high].flat(k, Z, -12, 12, CUT, TOP)
        p["back"].holed(k, -Z, door)
        moved(k, n0, sx)
    p["end"].flat(k, X, -Z, Z, BOT, TOP)
    k.west(-Z, Z, BOT, TOP, -X, p["end"].r.uv())
    k.up(-X + 0.44, X - 0.44, -Z + 0.44, Z - 0.44, 9.96, p["roof"].uv())
    cp, par = p["coping"].uv(), p["parapet"].uv()
    for d, face, way in ((1, "S", "north"), (-1, "N", "south")):
        lo, hi = sorted((d * (Z - 0.49), d * (Z + 0.05)))
        if far:
            k.up(-X, X, lo, hi, COPE, cp)
            continue
        k.box(-X, X, TOP, COPE, lo, hi, cp, "U" + face)
        getattr(k, way)(-X + 0.44, X - 0.44, 9.96, TOP, d * (Z - 0.49), par)
    for d, face, way in ((1, "E", "west"), (-1, "W", "east")):
        lo, hi = sorted((d * (X - 0.49), d * (X + 0.08)))
        if far:
            k.up(lo, hi, -Z + 0.49, Z - 0.49, COPE, cp)
            continue
        k.box(lo, hi, TOP, COPE, -Z + 0.49, Z - 0.49, cp, "U" + face)
        getattr(k, way)(-Z + 0.49, Z - 0.49, 9.96, TOP, d * (X - 0.49), par)
    bulk = p["bulkhead"]
    side = bulk.uv(0, 0, 1.4, 2.0)
    for x in STAIRS:
        k.box(x - 2.1, x + 2.1, 9.96, 11.86, -3.8, 0.6, bulk.uv(), "SEW" if far else "NSEW", uvs={"E": side, "W": side})
        k.box(x - 2.22, x + 2.22, 11.86, 12.02, -3.92, 0.72, p["concrete"].uv(), "SU" if far else "NSEWU")
    for x in (-30.2, -17.8, -6.2, 6.2, 17.8, 30.2):
        for y in (3.54, 6.54):
            balcony(k, p, x, y, far)


def hall(k, p, x, hits):
    y0, z = FL + 0.03, Z - T
    a, b = x - HALL, x + HALL
    for d, way in ((1, "north"), (-1, "south")):                        # the inner faces of the two doorways' walls
        oh.papers(k, p["ceiling"], way, a, b, d * z, y0, CEIL, [(x, 1.40, 0, FL + 2.30)])
        leaf = p["door"].uv()
        twoway(k, [(x + 0.62, y0, d * (z - 0.02)), (x + 0.62, y0, d * (z - 1.10)), (x + 0.62, FL + 2.26, d * (z - 1.10)), (x + 0.62, FL + 2.26, d * (z - 0.02))], leaf)
    k.east(-z, z, FL, CEIL, a, p["hallleft"].r.uv())
    k.west(-z, z, FL, CEIL, b, p["hallright"].r.uv())
    k.up(a, b, -z, z, y0, p["terrazzo"].uv())
    k.down(a, b, -z, z, CEIL, p["ceiling"].uv())
    t, riser = p["tread"].uv(), p["riser"].uv()
    x0, x1 = x + 0.50, x + 1.60
    for i in range(8):                                                   # the stairs, as far as they go
        top = FL + (i + 1) * 0.20 + 0.09
        z1 = -0.87 - i * 0.26
        k.south(x0, x1, top - 0.20, top, z1, riser)
        k.up(x0, x1, z1 - 0.26, z1, top, t)
    k.quad([(x0, y0, -0.87 - 8 * 0.26), (x0, y0, -0.87), (x0, FL + 0.29, -0.87), (x0, FL + 1.69, -0.87 - 8 * 0.26)], riser)


def inside(k, p, hits):
    k.start_inside()
    for x in STAIRS:
        hall(k, p, x, hits)


def indoors(q):
    x, y, z = q
    if FL < y < CEIL + 0.02 and abs(z) < Z - T + 0.02 and min(abs(x - c) for c in STAIRS) < HALL + 0.02:
        return 1.04 + 0.14 * min(1.0, abs(z) / 5.0)
    return None


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, far)
    if not far:
        for x in STAIRS:
            for d in (1, -1):
                entry(k, p, x, d, hits)
        inside(k, p, hits)
    oh.bake(k, strength=0.28 if far else 0.55, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_garden_flats_b", STYLE, paint, model, "The painted tan garden flats: three stair halls, twelve balconies.")
