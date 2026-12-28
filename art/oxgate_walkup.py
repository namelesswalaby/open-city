"""Oxgate's walk-up: a brown-brick apartment house of three storeys for people who work at the glass works and the college.
Original design, nothing named or lettered.

Run with:  python3 art/build.py oxgate_walkup
Writes mods/base/models/oxgate_walkup.glb, its _far model, and their records to art/data/.

The county had a waiting list and a builder had one set of drawings: two bow fronts for the light, one stair in the middle,
four flats a floor. The stoop is half round, the hood over the door is arched, the cornice is a moulding and the middle of the
parapet lifts in a curve.

Walk-in: up the stoop, through the front door into the stair hall, up a two-flight stair to every floor, and into the front
flat on either side on each of the three floors. The back flats' doors are shut. There is no back door.

34.0 m wide and 13.0 m deep, the bows 1.2 m further out and the stoop 2.2 m. Measured the game's way (art/lib/oc_game.py):
x east, y up, z south; the front to +z. Zero on the ground in the middle of the walls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painter_homes import PaintedHome, door, win

h = PaintedHome("oxgate_walkup", {
    "brick": "#8a5846", "stone": "#a59d8c", "concrete": "#a8a296", "trim": "#dfd5bd", "roof": "#4a4643", "door": "#33564a", "plaster": "#e2d8c2",
    "plaster_b": "#cdd6cb", "wood": "#72502f", "floor": "#8f6b45", "sofa": "#7a5a3c", "sofa_b": "#506478", "rug": "#8a4a3a", "blanket": "#7c8a5a",
    "cabinet": "#c4b48e", "counter": "#6a645a", "white": "#e9e8e0", "steel": "#8d9294", "plant": "#4f6b42", "dark": "#232425", "brass": "#b39244",
    "cloth": "#a9523c", "rust": "#8a5338",
}, {"brick": "brick", "stone": "stone", "roof": "concrete", "trim": ""}, tint="brick", seed=2030, size=2048, far_size=512)

W, E, N, S = -17.0, 17.0, -6.5, 6.5
T = 0.25
FY, H = 0.5, 3.0
L = (FY, FY + H, FY + 2 * H)                    # the three floors
TOP = FY + 3 * H                                # the roof's underside, 9.5
ROOF, PAR = TOP + 0.2, TOP + 0.85               # the roof's top, the parapet's
HX = 2.2                                        # the stair hall's walls
SPLIT = 2.4                                     # between the back flats and the front ones
Z1, Z0 = 0.5, -4.6                              # the flights run between these
BOWS, BHW, SAG = (-10.0, 10.0), 2.4, 1.2
h.floor_y = FY


def bow(c, inset=0.0, n=5):
    """A bow front's corners, west to east: an arc of radius R through the wall line."""
    R = (BHW ** 2 + SAG ** 2) / (2 * SAG)
    cz, half = S + SAG - R, math.asin(BHW / R)
    r = R - inset
    return [(c + r * math.sin(a), cz + r * math.cos(a)) for a in (-half + 2 * half * i / n for i in range(n + 1))]


def see(pts, towards):
    h.far.append((pts, towards))


def facing(p, q, y0, y1, role, towards):
    h.quad([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], role, towards)


# ---- the ground it stands on, and the roof -------------------------------------------------------------------------------
h.b(W + 0.02, E - 0.02, -0.5, FY - 0.02, N + 0.02, S - 0.02, "stone")
h.b(W, E, TOP, ROOF, N, S, "plaster", faces={"top": "roof"})
see([(W, ROOF, N), (E, ROOF, N), (E, ROOF, S), (W, ROOF, S)], (0, 1, 0))
for c in BOWS:
    ring = bow(c, 0.02)
    h.slab(ring, -0.5, FY, h.mat("floor"), solid=True)
    for y in L[1:]:
        h.slab(ring, y - 0.2, y, h.mat("floor"), solid=True)
    h.slab(ring, TOP, ROOF, h.mat("roof"), solid=True)
    see([(x, ROOF, z) for x, z in ring], (0, 1, 0))

# ---- the outside walls ---------------------------------------------------------------------------------------------------
foot = ("stone", FY + 0.3)
wk = dict(skin="brick", thick=T, foot=foot, inside="plaster")


def windows(xs, width=1.3, inside=True, sill=0.85, head=2.45, levels=L):
    return [win(x, width, y + sill, y + head, hole=inside, lights=2 if width > 1.0 else 1) for y in levels for x in xs]


# the front, in the lengths between the bows: the walk-in flats look out, so these have their pictures indoors too
h.wall("x", S - T / 2, 1, W, BOWS[0] - BHW, 0.0, TOP, windows((-14.7,), 1.5), **wk)
h.wall("x", S - T / 2, 1, BOWS[0] + BHW, -HX, 0.0, TOP, windows((-6.0, -3.7)), **wk)
h.wall("x", S - T / 2, 1, HX, BOWS[1] - BHW, 0.0, TOP, windows((3.7, 6.0)), **wk)
h.wall("x", S - T / 2, 1, BOWS[1] + BHW, E, 0.0, TOP, windows((14.7,), 1.5), **wk)
h.wall("x", S - T / 2, 1, -HX, HX, 0.0, TOP, [door(0.0, 1.7, FY, FY + 2.55, leaf=-1)] + windows((0.0,), 1.5, levels=L[1:], sill=0.55, head=2.5), **wk)
# the back and the two ends: the flats behind are shut
h.wall("x", N + T / 2, -1, W, E, 0.0, TOP, windows((-15.0, -11.6, -8.4, -4.6, 4.6, 8.4, 11.6, 15.0), inside=False)
       + [win(0.0, 1.0, y + 0.9, y + 2.2, hole=False) for y in (FY + 1.5, FY + 4.5)], **wk)
for at, out in ((W + T / 2, -1), (E - T / 2, 1)):
    h.wall("z", at, out, N + T, S - T, 0.0, TOP, windows((-3.6, -0.4), 1.1, False) + windows((4.3,), 1.1), **wk)

# the bows: five flats of brick each, windows on the middle three
for c in BOWS:
    out, inn = bow(c), bow(c, 0.22)
    for i in range(5):
        p, q = out[i], out[i + 1]
        h.slab([p, q, inn[i + 1], inn[i]], FY, TOP, h.mat("plaster"), solid=True)
        h.slab([p, q, inn[i + 1], inn[i]], -0.5, FY + 0.3, h.mat("stone"), solid=True)
        nx, nz = -(q[1] - p[1]), q[0] - p[0]
        k = math.hypot(nx, nz)
        nx, nz = nx / k, nz / k
        a, b_ = (p[0] + nx * 0.008, p[1] + nz * 0.008), (q[0] + nx * 0.008, q[1] + nz * 0.008)
        facing(a, b_, FY + 0.3, TOP, "brick", (nx, 0, nz))
        see([(a[0], 0.0, a[1]), (b_[0], 0.0, b_[1]), (b_[0], TOP, b_[1]), (a[0], TOP, a[1])], (nx, 0, nz))
        if i in (1, 2, 3):
            u = ((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q))
            mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            for y in L:
                for face, wide, d, turn, pic in (
                        (0.03, 0.98, nx, 1, h.pic(0.98, 1.95, lambda r: __import__("oc_painter_homes").window(r, dict(width=0.72, sill=0.0, head=1.6, look=int(r.rng.integers(35))), h.colours["trim"], h.colours["trim"]), "bowwin%d%d" % (i, int(y)), density=56)),
                        (-0.23, 0.9, nx, -1, h.pic(1.1, 1.3, lambda r: __import__("oc_painter_homes").window_in(r, h.colours["trim"]), "bowin", density=40))):
                    e = [(mid[0] + u[0] * s * wide / 2 + nx * face, mid[1] + u[1] * s * wide / 2 + nz * face) for s in (-1, 1)]
                    facing(e[0], e[1], y + 0.7, y + 2.6, pic, (nx * turn, 0, nz * turn))
                sill = [(mid[0] + u[0] * s * 0.5 + nx * d_, mid[1] + u[1] * s * 0.5 + nz * d_) for s, d_ in ((-1, 0.0), (1, 0.0), (1, 0.1), (-1, 0.1))]
                h.slab(sill, y + 0.77, y + 0.85, h.mat("trim"))

# ---- the belt course, the cornice, the parapet: all round, out along the bows --------------------------------------------
loop = [(E, S)] + bow(BOWS[1])[::-1] + bow(BOWS[0])[::-1] + [(W, S), (W, N), (E, N)]
h.extrude(loop, [(-0.04, FY + 2.82), (0.09, FY + 2.85), (0.09, FY + 3.02), (-0.04, FY + 3.08)], h.mat("stone"), closed=True)
h.extrude(loop, [(-0.04, TOP - 0.45), (0.08, TOP - 0.42), (0.11, TOP - 0.26), (0.28, TOP - 0.14), (0.44, TOP + 0.08), (0.44, TOP + 0.2), (-0.04, TOP + 0.24)],
          h.mat("trim"), closed=True)
h.extrude(loop, [(-0.26, ROOF - 0.02), (0.0, ROOF - 0.02), (0.0, PAR), (-0.26, PAR)], h.mat("brick"), solid=True, closed=True)
h.extrude(loop, [(-0.34, PAR), (0.08, PAR), (0.03, PAR + 0.13), (-0.29, PAR + 0.13)], h.mat("stone"), solid=True, closed=True)
for p, q in zip(loop, loop[1:] + loop[:1]):
    dx, dz = q[0] - p[0], q[1] - p[1]
    k = math.hypot(dx, dz)
    if k < 1e-6:
        continue
    out = (dz / k, 0, -dx / k)
    see([(p[0], ROOF, p[1]), (q[0], ROOF, q[1]), (q[0], PAR + 0.13, q[1]), (p[0], PAR + 0.13, p[1])], out)
    a, b_ = (p[0] + out[0] * 0.3, p[1] + out[2] * 0.3), (q[0] + out[0] * 0.3, q[1] + out[2] * 0.3)
    see([(a[0], TOP - 0.35, a[1]), (b_[0], TOP - 0.35, b_[1]), (b_[0], TOP + 0.22, b_[1]), (a[0], TOP + 0.22, a[1])], out)


def arc(x, y, half, rise, n=10):
    """A segmental arc from (x - half, y) over (x, y + rise) to (x + half, y)."""
    R = (half ** 2 + rise ** 2) / (2 * rise)
    a = math.asin(half / R)
    return [(x + R * math.sin(t), y + rise - R + R * math.cos(t)) for t in (-a + 2 * a * i / n for i in range(n + 1))]


# the middle of the parapet lifts in a curve, a stone coping on it
ped = arc(0.0, PAR, 3.4, 0.95)
h.sheet("x", S - 0.26, S + 0.02, ped, "brick", solid=True)
h.sheet("x", S - 0.32, S + 0.08, ped + [(x, y - 0.1) for x, y in ped[::-1]][1:-1], "stone")
h.sheet("x", S - 0.34, S + 0.1, [(x, y + 0.13) for x, y in ped] + ped[::-1][1:-1], "stone")
see([(x, y + 0.13, S) for x, y in ped], (0, 0, 1))

# ---- the front door: an arched hood on brackets, a half-round stoop --------------------------------------------------------
hood = arc(0.0, FY + 2.82, 1.55, 0.5)
h.sheet("x", S, S + 1.0, [(x, y + 0.14) for x, y in hood] + hood[::-1], "trim", solid=True)
h.sheet("x", S, S + 0.06, hood + [(1.55, FY + 2.72), (-1.55, FY + 2.72)], "trim")
for x in (-1.3, 1.3):
    h.stick((x, FY + 2.2, S + 0.03), (x, FY + 2.85, S + 0.75), 0.09, 0.09, "trim")
    h.stick((x, FY + 2.0, S + 0.04), (x, FY + 2.95, S + 0.04), 0.14, 0.09, "trim")
h.b(-0.16, 0.16, FY + 2.66, FY + 2.82, S + 0.02, S + 0.2, "brass", solid=False)


def half(r, n=12):
    return [(r * math.cos(math.pi * i / n), S + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


for r, top in ((2.3, FY / 3), (1.95, 2 * FY / 3), (1.6, FY)):
    h.slab(half(r), -0.3, top, h.mat("concrete"))
h.slab(half(1.35), -0.3, FY, h.mat("concrete"), solid=True, seen=False)
outer, inner = half(2.35), half(1.35)
for i in range(12):                              # what a foot meets: a ramp round the stoop
    h.slab([inner[i], outer[i], outer[i + 1], inner[i + 1]], -0.3, FY, h.mat("concrete"), solid=True, seen=False, top_y=[FY, 0.0, 0.0, FY])
for s in (-1, 1):
    h.round(s * 1.45, S + 0.35, [(FY, 0.16), (FY + 0.34, 0.24)], 8, "rust")
    h.round(s * 1.45, S + 0.35, [(FY + 0.3, 0.2), (FY + 0.55, 0.3), (FY + 0.82, 0.0)], 8, "plant")
h.chair(-0.95, S + 0.75, "S", "wood", y=FY)

# ---- the stair hall -------------------------------------------------------------------------------------------------------
h.floor(-HX + 0.08, HX - 0.08, N + T, S - T, FY, "floor", "z")
for n, y in enumerate(L):
    if n:
        h.b(-HX + 0.07, HX - 0.07, y - 0.2, y, Z1, S - T, "plaster")
        h.floor(-HX + 0.08, HX - 0.08, Z1, S - T, y, "floor", "z")
    if n < 2:
        h.steps("z", Z1, Z0, y, y + 1.5, -1.1, 1.9, "wood", closed=False)
        h.steps("z", Z0, Z1, y + 1.5, y + H, 1.1, 1.9, "wood", closed=False)
        h.b(-HX + 0.07, HX - 0.07, y + 1.32, y + 1.5, N + T, Z0, "plaster")
        h.floor(-HX + 0.08, HX - 0.08, N + T, Z0, y + 1.5, "floor", "x")
        h.rail((-0.1, Z1), (-0.1, Z0), y, "wood", y2=y + 1.5, gap=0.4)
        h.rail((0.1, Z0), (0.1, Z1), y + 1.5, "wood", y2=y + H, gap=0.4)
        h.rail((-0.1, Z0), (0.1, Z0), y + 1.5, "wood", posts=False)
h.rail((-HX + 0.1, Z1), (0.1, Z1), L[2], "wood", gap=0.3)
h.rail((0.1, Z1), (0.1, Z0 + 0.6), L[2], "wood", gap=0.3, posts=False)
for y in L:
    h.lamp = None
    h.b(-0.16, 0.16, y + 2.68, y + 2.8, 3.6, 3.92, "white", solid=False)

# twelve mailboxes inside the door, and the parcels nobody has taken
for i in range(12):
    z, y = S - 0.75 - (i % 4) * 0.32, FY + 1.05 + (i // 4) * 0.24
    h.b(HX - 0.19, HX - 0.07, y, y + 0.21, z - 0.29, z, "brass" if i not in (5, 10) else "steel", solid=False)
    h.b(HX - 0.2, HX - 0.19, y + 0.13, y + 0.15, z - 0.23, z - 0.07, "dark", solid=False)
h.b(HX - 0.5, HX - 0.12, FY, FY + 0.28, S - 1.2, S - 0.8, "cabinet")
h.b(HX - 0.42, HX - 0.15, FY + 0.28, FY + 0.44, S - 1.1, S - 0.85, "rust", solid=False)

# ---- the walls between, and the six flats you can walk into ---------------------------------------------------------------
for n, y in enumerate(L):
    for s in (-1, 1):
        x0, x1 = sorted((s * HX, s * (E - T)))
        if n:
            h.b(x0, x1, y - 0.2, y, SPLIT, S - T, "plaster")
        h.floor(x0, x1, SPLIT, S - T, y, "floor", "x")
        h.inner("z", s * HX, N + T, S - T, [(4.2, 1.05)], bottom=y, top=y + H, thick=0.15)
        h.door_on("z", s * (HX - 0.075), -s, 1.45, 0.95, y, y + 2.15, "door")                          # the back flat, shut
        h.box((s * (HX + 0.55), y + 1.07, 4.2 - 0.57), (0.98, 2.12, 0.05), h.mat("door"), solid=True)     # the front flat's door, standing open
        h.inner("x", SPLIT, x0, x1, bottom=y, top=y + H)
        h.inner("z", s * 5.6, SPLIT, S - T, [(3.3, 1.0)], bottom=y, top=y + H)
        h.inner("z", s * 13.0, SPLIT, S - T, [(3.3, 1.0)], bottom=y, top=y + H)
        k = n * 2 + (s > 0)                      # which of the six households
        sofa = ("sofa", "sofa_b")[k % 2]
        # the kitchen, by the hall
        h.counter(s * 3.9, SPLIT + 0.37, "S", 2.4, sink=-0.5, stove=0.6, upper=((-0.6, 1.0),), y=y)
        h.fridge(s * 2.65, SPLIT + 0.4, "S", y=y)
        h.table(s * 3.9, 5.0, 1.1, 0.8, "NS" if k % 3 else "EW", y=y)
        # the living room, with the bow
        h.rug(*sorted((s * 8.3, s * 11.4)), 3.6, 5.7, "rug", y=y)
        h.sofa(s * (9.3 if k % 2 else 10.6), SPLIT + 0.5, "S", 2.1, sofa, y=y)
        h.shelves(s * 7.4, SPLIT + 0.24, "S", 1.1 + 0.3 * (k % 2), 1.8, y=y)
        h.table(s * 10.0, 6.3, 0.9, 0.7, "W" if s > 0 else "E", y=y)
        h.b(s * 12.2 - 0.25, s * 12.2 + 0.25, y, y + 0.55, SPLIT + 0.15, SPLIT + 0.65, "wood")
        h.b(s * 12.2 - 0.3, s * 12.2 + 0.3, y + 0.55, y + 0.98, SPLIT + 0.18, SPLIT + 0.3, "dark", solid=False)
        # the bedroom at the end
        h.bed(s * 15.4, SPLIT + 1.2, "S", 1.5 if k % 3 else 0.95, ("blanket", "sofa_b", "cloth")[k % 3], y=y)
        h.shelves(s * 13.7, SPLIT + 0.24, "S", 1.0, 1.9, "cabinet", y=y)
        h.chair(s * 13.9, 5.6, "N", y=y)
# what tells them apart: a cot, a drum kit's two drums, stacked crates of glass samples, an easel
h.b(-14.2, -13.4, L[1], L[1] + 0.65, 5.3, 5.9, "white")
for x, r in ((11.7, 0.32), (12.3, 0.22)):
    h.round(x, 5.0, [(L[1], r), (L[1] + 0.55, r), (L[1] + 0.56, 0.0)], 10, "cloth", solid=r)
for i, (x, y) in enumerate(((-12.3, 0.0), (-12.3, 0.42), (-11.8, 0.0))):
    h.b(x - 0.22, x + 0.22, L[0] + y, L[0] + y + 0.4, 5.7, 6.1, "cabinet")
for x in (8.3, 9.0):
    h.stick((x, L[2], 5.9), (8.65, L[2] + 1.7, 5.6), 0.04, 0.04, "wood")
h.b(8.3, 9.0, L[2] + 0.8, L[2] + 1.4, 5.66, 5.7, "white", solid=False)

# ---- what people hang on it and leave about it ----------------------------------------------------------------------------
for x, y in ((-15.0, L[1]), (8.4, L[2]), (-4.6, L[0]), (11.6, L[0])):                  # coolers in back windows
    h.b(x - 0.33, x + 0.33, y + 0.85, y + 1.2, N - 0.3, N, "steel", solid=False)
for y, z in ((L[2], -3.6), (L[1], -0.4)):
    h.b(E, E + 0.3, y + 0.85, y + 1.2, z - 0.33, z + 0.33, "steel", solid=False)
for x in (-13.0, -7.0):                                                                 # the washing line behind
    h.post(x, N - 2.2, -0.3, 1.95, 0.09, "wood")
h.stick((-13.0, 1.9, N - 2.2), (-7.0, 1.9, N - 2.2), 0.02, 0.02, "dark")
for x, w_, d, role in ((-12.2, 0.9, 0.75, "white"), (-10.9, 0.6, 0.95, "sofa_b"), (-10.0, 0.5, 0.55, "cloth"), (-8.6, 1.1, 1.0, "blanket")):
    for off, turn in ((0.012, 1), (-0.012, -1)):
        h.quad([(x, 1.89 - d, N - 2.2 + off), (x + w_, 1.89 - d, N - 2.2 + off), (x + w_, 1.89, N - 2.2 + off), (x, 1.89, N - 2.2 + off)], role, (0, 0, turn))
for x in (3.3, 4.5):                                                                    # two bicycles by the front wall
    ring = [(x + 0.33 * math.cos(a), 0.34 + 0.33 * math.sin(a)) for a in (math.tau * i / 8 for i in range(8))]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        h.stick((p[0], p[1], S + 0.25), (q[0], q[1], S + 0.25), 0.045, 0.045, "dark")
for p, q in (((3.3, 0.34), (3.75, 0.8)), ((3.75, 0.8), (4.35, 0.75)), ((4.35, 0.75), (4.5, 0.34)), ((3.75, 0.8), (3.9, 0.34)), ((3.9, 0.34), (4.35, 0.75)), ((3.3, 0.34), (3.9, 0.34)), ((4.35, 0.75), (4.3, 1.0))):
    h.stick((p[0], p[1], S + 0.25), (q[0], q[1], S + 0.25), 0.04, 0.04, "cloth")

# ---- the roof: two chimneys, the stair's hatch house at the back, a dish --------------------------------------------------
for x in (-8.0, 8.0):
    h.chimney(x, -3.0, 1.6, 0.6, ROOF - 0.05, PAR + 1.0, "brick", "stone", 3)
h.b(-1.4, 1.4, ROOF - 0.02, ROOF + 1.25, -5.8, -3.6, "brick", far=True)
h.b(-1.55, 1.55, ROOF + 1.25, ROOF + 1.37, -5.95, -3.45, "stone", far=True)
h.stick((12.5, ROOF, -4.5), (12.5, ROOF + 1.5, -4.5), 0.06, 0.06, "steel")
h.round(12.5, -4.4, [(ROOF + 1.2, 0.0), (ROOF + 1.35, 0.42), (ROOF + 1.4, 0.45)], 10, "white")

h.eyes = [(14.0, 1.7, 22.0, 0.0, 4.0, 4.0), (-24.0, 8.0, 18.0, -6.0, 4.0, 2.0), (0.0, FY + 1.7, 5.5, 0.0, 2.0, 0.0), (-4.0, FY + 1.7, 5.6, -9.0, 1.2, 3.0),
          (4.0, L[1] + 1.7, 5.6, 9.0, L[1] + 1.0, 3.0), (-22.0, 9.0, -20.0, 0.0, 4.0, -4.0)]

rooms = {"hall": (0.0, FY, 3.0)}
for n, y in enumerate(L):
    rooms["landing %d" % (n + 1)] = (-1.2, y, 3.0)
    for s, side in ((-1, "west"), (1, "east")):
        for name, x, z in (("kitchen", 3.6, 3.9), ("living room", 8.6, 4.4), ("bedroom", 14.2, 4.6)):
            rooms["%s %s %d" % (side, name, n + 1)] = (s * x, y, z)

h.done(
    "Oxgate walk-up: three storeys of brown brick on a stone foot, 34.0 x 13.0 m, two bow fronts 1.2 m out, a moulded cornice, a parapet lifting in a curve over the middle, "
    "an arched hood and a half-round stoop. Twelve flats round one stair; the front flat on either side of every floor is open and furnished, the back ones are shut. "
    "Road to +z; zero on the ground in the middle of the walls.",
    start=(0.0, 11.0), rooms=rooms, cuts=(L[0] + 1.6, L[1] + 1.6))
