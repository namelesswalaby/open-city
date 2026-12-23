"""The Borg 220 (item 378; remade 2026-12-22): Borg's full-size 4x4 pickup, walaby's own truck in the game, and the
standard for the cars that follow. 5.9 m over the bumpers, 2.0 m wide without its mirrors, 1.9 m tall, 3.7 m
between the axles; an extended cab whose small rear doors are hinged at the back, and a 2 m bed.

walaby, 2026-12-22: "start working on our npc and car models to bring them into this century", "start with my truck
the borg 220 please". So: a rounded body drawn as a few measured curves, then one painted picture for all of it.

The shape is a full-size pickup of the 2010s, measured in words: a tall blunt nose, a belt at the driver's shoulder
with a step down in the front door's window, a raked screen, a domed roof, big round arches under wide black flares, tall
lamps, a tube to step on. What makes it a Borg is ours: a portcullis for a grille, the gatehouse badge, "220". No other
maker's name, badge, grille or lettering is on it, and no photo is in it.

art/lib/oc_car.py says how the paint works (one surface a part, the picture's alpha is the gloss coat). The parts and the
wheels are those of Windows 215, so mods/base/figures/borg_220.json fits it. The cab stands 0.25 m further forward than
it did (a shorter bonnet and a screen that lies back at 30 degrees, as such trucks have), and the belt is 0.09 m higher.

Run with: python art/build.py borg220
Writes mods/base/models/borg_220.glb and borg_220_far.glb, art/data/borg_220.json, borg_220_far.json, borg_220_sheet.png
and borg_220_far_sheet.png. OC_SHOW=<folder> also renders it in Blender (OC_CLAY=1: the bare shape); OC_DRAFT=1 skips the shade.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import borg_badge
import oc_build as oc
import oc_car as car
import oc_painter as op
from oc_car import BODY, PLAIN, V, across, curve, flat, spot

np = op.np
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
SHEET_PNG, FAR_PNG = os.path.join(DATA, "borg_220_sheet.png"), os.path.join(DATA, "borg_220_far_sheet.png")

# The measures (tools/check_borg.py reads these lines).
FLOOR, SKIRT, SILL, BED, WAIST, BELT, RAIL = 0.32, 0.44, 0.74, 0.88, 1.18, 1.30, 1.325
NOSE, SCREEN, SPLIT, CAB, TAIL = -2.68, -1.25, 0.06, 0.88, 2.98
HALF, SKIN, BED_HALF = 0.98, 1.00, 0.86
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.85, 1.85, 0.34, 0.40
ROOF = 1.84
TRACK_X = 0.86
RS = 1.790                                       # where the roof meets the doors
ARCH_A, ARCH_B, ARCH_N = 0.49, 0.545, 2.4        # a wheel arch: half its width, its height over the axle, how square
SEAT = (0.40, -0.18, 1.22)                       # the seat point; the person the game puts there hangs 0.315 under it
HALF_TINT = 0.5                                  # a face that takes the roof colour (the cab above the belt)

# ------------------------------------------------------------------------------------------ the body's curves
# The nose is drawn 0.525 m long ahead of the front arch (FORE) and then brought to SHORT of that, the overhang such a truck has:
# every y below FORE in this file is before that, and fore() is laid over every part at the end.
FORE, SHORT = -2.36, 0.85
fore = lambda x, y, z: (x, FORE + (y - FORE) * SHORT if y < FORE else y, z)
# Seen from above the front bows out in the middle and its corners sweep back: (half width, y).
FRONT = car.finer([(0, -2.775), (.30, -2.768), (.60, -2.745), (.70, -2.722), (.80, -2.690), (.86, -2.655), (.90, -2.620), (.935, -2.570), (.96, -2.520)], mirror=True)
nose_y = lambda x: curve(FRONT, abs(x))
# The side from above: (y, half width). The wings are full round the wheels (swell() adds to them), the doors a little narrower.
PLAN = [(y, x) for x, y in FRONT if x >= .60] + [(-2.42, .975), (-2.30, .982), (-1.90, .985), (-1.25, .975), (0.88, .975), (1.40, .983),
        (2.50, .988), (2.80, .984), (2.92, .974), (2.965, .957), (2.98, .932)]
TOP = [(-2.74, 1.150), (-2.70, 1.165), (-2.60, 1.183), (-2.45, 1.205), (-2.20, 1.238), (-1.95, 1.266), (-1.70, 1.290), (-1.50, 1.306), (-1.385, 1.313),
       (-1.24, 1.318)]                                                           # the wing's top edge from the side: one shallow arch, never a straight line
DOOR_TOP = [(-1.25, 1.225), (-.565, 1.225), (-.445, 1.298), (-.40, 1.303), (0.88, 1.305)]
PILLAR = [(-1.315, 1.315), (-.90, 1.565), (-.61, 1.728), (-.455, RS)]            # the screen's pillar, foot to roof: it lies back at 30 degrees


def swell(y, z):
    """The wing swells out round each wheel arch, under the flare and a hand's width beyond it."""
    out = 0.0
    for at in (AXLE_F, AXLE_R):
        d = ((abs(y - at) / ARCH_A) ** ARCH_N + (max(z - AXLE_Z, 0) / ARCH_B) ** ARCH_N) ** (1 / ARCH_N)
        out = max(out, .034 * min(1.0, max(0.0, 1 - (d - 1.14) / .40)))
    return out


def wide(y, z, top):
    """Half the body's width y along it and z up, under an edge at `top`."""
    d = top - z
    over = curve([(0, .046), (.012, .028), (.035, .012), (.09, .003), (.16, 0)], d)
    soft = min(1.0, max((SCREEN - y) / .25, (y - CAB) / .10, 0.0))                  # the wings and the bed roll over broadly; a door meets its glass
    over += (curve([(0, .078), (.013, .052), (.04, .029), (.075, .013), (.12, .005), (.19, 0)], d) - over) * soft
    under = curve([(.44, .036), (.50, .021), (.56, .012), (.622, .009), (.652, -.006), (.70, 0)], z)
    return curve(PLAN, y) - max(over, under if z < .70 else 0) + swell(y, z) * min(1.0, d / .12)


def levels(foot, top):
    """The heights a panel's side is cut at: the crease low on the doors, and the roll of the shoulder."""
    return [max(foot, z) for z in (foot, .54, .622, .652, .70, .96, min(1.06, top - .11))] + [max(foot, top - d) for d in (.10, .04, .013, 0)]


def arch_line(at, steps=18, grow=0.0, foot=SKIRT):
    """A wheel arch from its front foot over the top to its back foot: close round the tyre, a little squarer than a circle."""
    a, b, n = ARCH_A + grow, ARCH_B + grow, ARCH_N
    t0 = math.asin(((foot - AXLE_Z) / b) ** (n / 2))
    out = []
    for i in range(steps + 1):
        t = t0 + (math.pi - 2 * t0) * i / steps
        c, s = math.cos(t), math.sin(t)
        out.append((at - a * math.copysign(abs(c) ** (2 / n), c), AXLE_Z + b * s ** (2 / n)))
    return out


def glass_x(z):
    """Where the cab's sides stand above the belt: leaning in a good deal, so the roof is three quarters the body's width."""
    return .940 - (z - BELT) * .40


def wall_y(z):
    """The cab's back wall, leaning forward above the belt."""
    return CAB - max(0, z - BELT) * .18


def pillar_at(y):
    """The height of the screen pillar's line at y."""
    return curve(PILLAR, y)


exec(compile(open(os.path.join(HERE, "lib", "borg220_paint.py"), encoding="utf-8").read(), "borg220_paint.py", "exec"))

satin, liner, carpet, lining, facia, chromium, gloss_black, cloth, far_glass = (flat(r) for r in (SATIN, LINER, CARPET, LINING, FACIA, CHROME, GLOSS, CLOTH, DARKGLASS))
side_uv = across(SIDE, 1, 2, -2.90, .40)
hood_uv = lambda p: spot(HOOD, abs(p[0]), p[1] + 2.78)
roof_uv = lambda p: spot(ROOFTOP, abs(p[0]), p[1] + .60)
bright = lambda p: spot(CHROME, .2, .2 + (p[2] % .1 - .05) * 2.4)


def on(r, u=None, v=None):
    """A picture stretched over a face: its corners in turn, bottom left first (u to the reader's right)."""
    u, v = u or r.mw, v or r.mh
    return [spot(r, u * a, v * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]


parts = {}


def new(name, origin, parent="chassis", lean=0.0):
    parts[name] = car.Panel(name, origin, parts.get(parent), lean)
    return parts[name]


def skin(p, s, feet, top_at, tint=BODY, uv=side_uv, shelf=None):
    """The body's side over a run of (y, foot). shelf: carry it in over the top to that half width."""
    cols = []
    for y, foot in feet:
        t = top_at(y)
        c = [(s * wide(y, z, t), y, z) for z in levels(foot, t)]
        if shelf:
            c.append((s * min(shelf, c[-1][0] * s - .004), y, t + .004))
        cols.append(c)
    p.grid(cols, lambda q: (s, 0, .5), uv, tint=tint)
    return cols


def decal(p, r, centre, right, w, h, lift):
    """A small picture on a face: `right` the way its reader's right runs."""
    c, a = V(centre), V(right)
    n = a.cross(V((0, 0, 1))) * -1.0
    q = [c - a * w / 2 - V((0, 0, h / 2)), c + a * w / 2 - V((0, 0, h / 2)), c + a * w / 2 + V((0, 0, h / 2)), c - a * w / 2 + V((0, 0, h / 2))]
    p.face([tuple(v + n * lift) for v in q], n, on(r), tint=BODY)


def ring(p, cx, cz, y, r0, r1, dy, uv, way, sides=20, role="paint"):
    """A bevel round a disc that faces along y: from radius r0 at y to r1 at y + dy."""
    for k in range(sides):
        a, b = math.tau * k / sides, math.tau * (k + 1) / sides
        at = lambda r, t, yy: (cx + math.cos(t) * r, yy, cz + math.sin(t) * r)
        p.face([at(r0, a, y), at(r0, b, y), at(r1, b, y + dy), at(r1, a, y + dy)], (math.cos(a) * (1 if r0 > r1 else -1), way, math.sin(a) * (1 if r0 > r1 else -1)), uv, role)


def disc(p, cx, cz, y, r, uv, way, sides=20):
    p.face([(cx + math.cos(math.tau * k / sides) * r, y, cz + math.sin(math.tau * k / sides) * r) for k in range(sides)], (0, way, 0), uv)


def frame(p, outer, hole, x_of, way, uv, role="paint", tint=PLAIN):
    """A flat frame between four outer corners and a hole of more, all as (y, z): each side of the hole reaches the
    outer corner nearest it. x_of(z) says where the frame stands."""
    near = [min(range(len(outer)), key=lambda k: (outer[k][0] - h[0]) ** 2 + (outer[k][1] - h[1]) ** 2) for h in hole]
    at = lambda q: (x_of(q[1]), q[0], q[1])
    for i in range(len(hole)):
        j = (i + 1) % len(hole)
        a, b = near[i], near[j]
        ring_ = [hole[i], hole[j], outer[b]] + ([outer[a]] if a != b else [])
        p.face([at(q) for q in ring_], way, uv, role, tint=tint)


body = new("chassis", (0, 0, FLOOR), None)
fender_top = lambda y: curve(TOP, y)
door_top = lambda y: curve(DOOR_TOP, y)
rail_top = lambda y: RAIL
HOOD_HALF = .835

# --- the front: behind the grille and the lamps, a blunt face with round corners
WING = FRONT[-1][1]                                                              # where the corner ends and the wing begins
for s in (1, -1):
    crown = [(x, y, curve(TOP, y)) for x, y in FRONT]
    rows = [[(s * x, y, z) for x, y, t in crown] for z in (.70, .80)] + [[(s * x, y, t - .035) for x, y, t in crown], [(s * (x - (.046 if x > .95 else .03 if x > .75 else 0)), y + .020, t) for x, y, t in crown]]
    for r_ in rows[:3]:                                                          # the face ends where the wing's skin begins
        r_[-1] = (s * wide(WING, r_[-1][2], curve(TOP, WING)), WING, r_[-1][2])
    corner = [p for p in rows[-1] if abs(p[0]) > .76]
    corner[-1] = (s * wide(WING, curve(TOP, WING), curve(TOP, WING)), WING, curve(TOP, WING))
    rows[-1][-1] = corner[-1]
    body.face(corner + [(s * (HOOD_HALF + .004), -2.52, curve(TOP, -2.52) + .004), (s * (HOOD_HALF - .06), -2.64, curve(TOP, -2.64))], (0, 0, 1), lambda p: spot(HOOD, .70, p[1] + 2.78), tint=BODY)
    body.grid(rows, lambda q: (s * (abs(q[0][0]) + abs(q[1][0]) - .9), -1, 0), lambda p: spot(FACE, abs(p[0]), p[2] - .70), tint=BODY)
    # the wing, from the corner to the door
    skin(body, s, [(-2.52, .72), (-2.45, .72), (-2.40, .56)] + arch_line(AXLE_F) + [(SCREEN + .006, SKIRT)], fender_top, shelf=HOOD_HALF + .004)
    # the bed's side
    skin(body, s, [(CAB + .022, SKIRT)] + arch_line(AXLE_R) + [(2.50, SKIRT), (2.80, .50), (2.92, .60), (2.965, .68), (TAIL, .70)], rail_top)
    # the cab's own corner, behind the rear door
    skin(body, s, [(CAB - .072, SKIRT), (CAB - .03, SKIRT), (CAB, SKIRT)], door_top)
    # flares: broad flat bands close round the tyre, in plain black
    for at in (AXLE_F, AXLE_R):
        rows = []
        for grow, off in ((.002, -.10), (0, .026), (.012, .034), (.094, .028), (.112, -.004)):
            rows.append([(s * (curve(PLAN, y) + swell(y, z) + off), y, z) for y, z in arch_line(at, grow=grow)])
        for i in range(4):
            body.grid(rows[i:i + 2], (lambda q, at=at: V((0, at, AXLE_Z)) - V((0, q[0][1], q[0][2]))) if i == 0 else (lambda q, at=at: V((s * .4, q[0][1] - at, q[0][2] - AXLE_Z))) if i == 3 else (s, 0, 0),
                      lambda p, at=at: spot(FLARE, .5 + (p[1] - at) * .75, p[2] - .40))
        for k in (0, -1):                                                        # its two feet
            body.face([r[k] for r in rows], (0, 0, -1), satin)
        rim = arch_line(at)                                                      # the wheel's housing: over the wheel, and the wall behind it
        body.grid([[(s * .92, y, z) for y, z in rim], [(s * .56, y, z) for y, z in rim]], lambda q, at=at: V((0, at, AXLE_Z)) - V((0, (q[0][1] + q[1][1]) / 2, (q[0][2] + q[1][2]) / 2)), liner)
        body.face([(s * .56, y, z) for y, z in rim], (s, 0, 0), liner)

# --- the cab above the belt
Z0 = BELT + .008
for s in (1, -1):
    # windscreen pillar, in three lengths so it curves into the roof: the door's edge, the corner, the glass's edge, the inside
    cut = lambda y, z: [(s * (glass_x(z) + .002), y + .075, z), (s * (glass_x(z) - .006), y, z + .004), (s * (glass_x(z) - .056), y - .035, z + .004), (s * (glass_x(z) - .095), y + .065, z - .012)]
    for a, b in zip(PILLAR, PILLAR[1:]):
        body.slab(cut(*a), cut(*b), gloss_black, tint=HALF_TINT, skip="nf23")
        body.slab(cut(*a), cut(*b), lining, skip="nf01")
    # behind the rear door: the cab's back corner
    a = [(s * glass_x(Z0), CAB - .082, Z0), (s * (glass_x(Z0) + .004), CAB - .035, Z0), (s * (glass_x(Z0) - .035), CAB, Z0), (s * .80, CAB, Z0)]
    b = [(s * glass_x(RS), CAB - .200, RS), (s * (glass_x(RS) + .002), wall_y(RS) - .038, RS - .004), (s * (glass_x(RS) - .035), wall_y(RS), RS - .008), (s * (glass_x(RS) - .09), wall_y(RS), RS - .008)]
    for i in range(3):
        body.face([a[i], a[i + 1], b[i + 1], b[i]], (s, .0 if i == 0 else 1, 0), gloss_black, tint=HALF_TINT)
    body.face([(s * .87, CAB - .10, Z0), (s * .87, CAB - .045, Z0), (s * (glass_x(RS) - .07), wall_y(RS) - .045, RS), (s * (glass_x(RS) - .07), CAB - .215, RS)], (-s, 0, 0), lining)
    body.face([a[0], (s * .87, CAB - .10, Z0), (s * (glass_x(RS) - .07), CAB - .215, RS), b[0]], (0, -1, 0), lining)
for s in (1, -1):                                                                # the post behind the split between the doors, so no light shows through it
    post = [[(s * .90, SPLIT + d, SKIRT), (s * .90, SPLIT + d, Z0), (s * (glass_x(RS) - .03), SPLIT + d, RS)] for d in (-.04, .04)]
    body.grid(post, (s, 0, 0), satin)
# the back wall, round its window
W0, W1, WB, WT = .70, glass_x(RS) - .15, 1.345, 1.725
P = lambda x, z: (x, wall_y(z), z)
o = [P(-.80, Z0), P(.80, Z0), P(glass_x(RS) - .09, RS - .008), P(-glass_x(RS) + .09, RS - .008)]
i_ = [P(-W0, WB), P(W0, WB), P(W1, WT), P(-W1, WT)]
for k in range(4):
    body.face([o[k], o[(k + 1) % 4], i_[(k + 1) % 4], i_[k]], (0, 1, 0), gloss_black, tint=HALF_TINT)
    q = [i_[k], i_[(k + 1) % 4]]
    body.face(q + [(p[0], p[1] - .05, p[2]) for p in q[::-1]], V((0, 0, 1.54)) - (V(q[0]) + V(q[1])) / 2, satin)
body.grid([[(x, CAB, z) for x in (-.93, 0, .93)] for z in (SILL, Z0)], (0, 1, 0), gloss_black, tint=BODY)
body.grid([[(x, CAB - .05, z) for x in (-.87, 0, .87)] for z in (.46, 1.34)], (0, -1, 0), carpet)
inside = [(-.86, CAB - .05, 1.34), (.86, CAB - .05, 1.34), (glass_x(RS) - .06, wall_y(1.78) - .05, 1.78), (-glass_x(RS) + .06, wall_y(1.78) - .05, 1.78)]
hole = [(x, y - .05, z) for x, y, z in i_]
for k in range(4):
    body.face([inside[k], inside[(k + 1) % 4], hole[(k + 1) % 4], hole[k]], (0, -1, 0), lining)
body.box((-.17, wall_y(1.77) - .01, 1.745), (.17, wall_y(1.77) + .020, 1.776), lambda p: spot(TAILL, .095 + p[0] * .4, .26 + (p[2] - 1.745)), role="taillight", skip="f")

# the roof: one curve from the screen's pillars over the cab and down behind the back window
RW = glass_x(RS)                                                                 # half the roof's width, where it meets the doors
RX = [RW, RW - .007, RW - .022, RW - .05, RW - .10, RW - .26, .27, 0]
LIFT = [0, .22, .44, .64, .80, .93, .985, 1]                                     # how far up from its edge to its crown, across
# (y at the crown, y at the edge, height at the crown, height at the edge, how far the corner comes forward): each row turns
# a few degrees more than the last, from the screen's 22 degrees to level and down to the back wall
ROWS = [(-.565, -.49, 1.812, RS + .002, 1), (-.515, -.447, 1.827, RS + .007, .8), (-.445, -.385, 1.842, RS + .010, .5), (-.355, -.31, 1.854, RS + .012, .25),
        (-.245, -.225, 1.862, RS + .013, .08), (-.095, -.095, 1.866, RS + .013, 0), (.15, .15, 1.867, RS + .013, 0), (.35, .35, 1.864, RS + .012, 0),
        (.50, .50, 1.857, RS + .011, 0), (.60, .595, 1.849, RS + .009, 0), (.67, .655, 1.840, RS + .006, 0), (.72, .69, 1.830, RS + .004, 0),
        (.752, .712, 1.820, RS + .002, 0), (.772, .728, 1.810, RS, 0), (.784, .740, 1.800, RS - .002, 0), (.791, .749, 1.789, RS - .004, 0),
        (wall_y(1.782), wall_y(RS) - .036, 1.782, RS - .006, 0)]
rows = []
for yc, ys, zc, zs, front in ROWS:
    half = []
    for x, lift in zip(RX, LIFT):
        e = min(1.0, x / (RW - .056))
        y = yc + (ys - yc) * e * e + front * {0: .085, 1: .055, 2: .030, 3: .012}.get(RX.index(x), 0)
        half.append((x, y, zs + (zc - zs) * lift))
    rows.append(half + [(-x, y, z) for x, y, z in half[-2::-1]])
body.grid(rows, lambda q: (sum(p[0] for p in q) * .5, 0, 1.4), roof_uv, tint=HALF_TINT)
for s in (1, -1):                                                                # the gutter over the doors
    body.grid([[(s * RW, y, RS + .004), (s * (RW - .015), y, RS - .008)] for y in (-.40, .2, .70)], (s * .3, 0, -1), satin)
RI = RW - .05
body.face([(-RI, -.42, 1.782), (RI, -.42, 1.782), (RI, .74, 1.782), (-RI, .74, 1.782)], (0, 0, -1), lining)
body.face([(-RI, -.42, 1.782), (RI, -.42, 1.782), (RI - .04, -.50, 1.795), (-RI + .04, -.50, 1.795)], (0, -.4, -1), lining)

# cowl: the black strip under the wipers, between the bonnet and the glass
bonnet_back = lambda x: -1.475 + .09 * (x / .835) ** 2
glass_foot = lambda x: -1.430 + .080 * (x / .87) ** 2
body.grid([[(x, bonnet_back(x) - .01, 1.306 + .010 * (1 - abs(x) / .87)) for x in (-.87, -.45, 0, .45, .87)],
           [(x, glass_foot(x) + .012, 1.318 + .012 * (1 - abs(x) / .87)) for x in (-.87, -.45, 0, .45, .87)]], (0, 0, 1), satin)
for x0, x1 in ((-.66, -.04), (.06, .72)):                                        # wipers, lying on the glass's foot
    body.tube((x0, glass_foot(x0) + .035, 1.352), (x1, glass_foot(x1) + .050, 1.365), .007, .007, 3, satin)

# --- the bed
for s in (1, -1):
    y0 = CAB + .022
    cap = [[(s * (min(.956, curve(PLAN, y) - .044)), y, RAIL - .002), (s * (min(.950, curve(PLAN, y) - .050)), y, RAIL + .020), (s * .862, y, RAIL + .020), (s * .855, y, RAIL - .004)] for y in (y0, 1.7, 2.5, 2.92, TAIL)]
    body.grid(cap, lambda q: (sum(p[0] for p in q) / 4 - s * .905, 0, .03), satin)
    body.face(cap[0], (0, -1, 0), satin)
    body.face(cap[-1], (0, 1, 0), satin)
    bed_in = across(BEDSIDE, 1, 2, .88, .87)
    body.face([(s * BED_HALF, y0 + .04, BED), (s * BED_HALF, TAIL, BED), (s * BED_HALF, TAIL, RAIL), (s * BED_HALF, y0 + .04, RAIL)], (-s, 0, 0), bed_in)
    body.box((min(s * .60, s * BED_HALF), 1.36, BED), (max(s * .60, s * BED_HALF), 2.34, 1.075), bed_in, skip="d" + ("l" if s > 0 else "r"))
    body.face([(s * BED_HALF, TAIL, .70), (s * .935, TAIL, .70), (s * .935, TAIL, RAIL - .05), (s * .90, TAIL, RAIL), (s * BED_HALF, TAIL, RAIL)], (0, 1, 0), gloss_black, tint=BODY)
body.face([(-BED_HALF, CAB + .062, BED), (BED_HALF, CAB + .062, BED), (BED_HALF, TAIL - .05, BED), (-BED_HALF, TAIL - .05, BED)], (0, 0, 1), lambda p: spot(BEDFLOOR, p[0] + .86, p[1] - CAB))
body.box((-BED_HALF, CAB + .022, BED - .2), (BED_HALF, CAB + .062, RAIL + .012), across(BEDSIDE, 0, 2, -.86, .87), skip="d")
body.face([(-BED_HALF, TAIL, .70), (BED_HALF, TAIL, .70), (BED_HALF, TAIL, .875), (-BED_HALF, TAIL, .875)], (0, 1, 0), satin)

# --- under it all: pan, frame, axles, exhaust, what a truck this tall shows
for w, a, b in ((.56, -2.66, AXLE_F + .48), (.93, AXLE_F + .48, AXLE_R - .48), (.56, AXLE_R - .48, 2.94)):
    body.face([(-w, a, .46), (w, a, .46), (w, b, .46), (-w, b, .46)], (0, 0, -1), lambda p: spot(UNDER, p[0] + .95, p[1] + 2.9))
for s in (1, -1):
    for a, b in ((-2.66, AXLE_F - .48), (AXLE_R + .48, 2.94)):
        body.face([(s * .56, a, .46), (s * .90, a, .70), (s * .95, b, .56 if b < 0 else .70), (s * .56, b, .46)], (0, 0, -1), liner)
    body.box((min(s * .36, s * .46), -2.60, .33), (max(s * .36, s * .46), 2.90, .46), liner, skip="u")
    q = [(s * .941, SCREEN, SKIRT), (s * .932, SCREEN, .385), (s * .89, SCREEN, .355), (s * .82, SCREEN, .40)]        # the rocker under the doors
    body.grid([q, [(x, CAB, z) for x, y, z in q]], lambda f: (s * (sum(p[0] * s for p in f) / 4 - .86), 0, sum(p[2] for p in f) / 4 - .43), side_uv)
    # the bright tube to step on, turned in at its ends, with a black tread along its top
    body.pipe([(s * x, y, z) for x, y, z in ((.90, SCREEN - .03, .335), (1.03, SCREEN + .07, .302), (1.03, CAB - .20, .302), (.90, CAB - .11, .335))], .040, 8, lambda p: spot(CHROME, .2, .2 + (p[2] - .302) * 2.0))
    q = [(s * .995, SCREEN + .14, .339), (s * 1.065, SCREEN + .14, .339), (s * 1.065, CAB - .27, .339), (s * .995, CAB - .27, .339)]
    body.slab(q, [(x, y_, .348) for x, y_, z in q], satin, skip="n")
for at in (AXLE_F, AXLE_R):
    body.tube((-.72, at, AXLE_Z - .02), (.72, at, AXLE_Z - .02), .045, .045, 6, liner)
    x = .22 if at < 0 else 0
    body.tube((x, at - .15, AXLE_Z - .02), (x, at + .15, AXLE_Z - .02), .115, .115, 8, liner, ends="ab")
body.tube((.62, 1.2, .40), (.62, 2.86, .42), .035, .035, 6, liner)
body.tube((.62, 2.86, .42), (.80, 2.97, .42), .038, .038, 6, lambda p: spot(CHROME, .2, .14), ends="b")

# --- the engine's bay, seen with the bonnet off
y0, y1 = -2.70, -1.45
bay_ring = [(-.60, y0), (.60, y0), (.60, y1), (-.60, y1)]
bay = lambda p: spot(ENGINE, p[0] + .60, p[1] - y0)
body.face([(x, y, .86) for x, y in bay_ring], (0, 0, 1), bay)
for k in range(4):
    (xa, ya), (xb, yb_) = bay_ring[k], bay_ring[(k + 1) % 4]
    body.face([(xa, ya, .86), (xb, yb_, .86), (xb, yb_, 1.17), (xa, ya, 1.17)], (-(xa + xb), -2.05 - (ya + yb_) / 2, 0), liner)
for s in (1, -1):
    body.grid([[(s * .60, y, 1.17), (s * (HOOD_HALF + .004), y, curve(TOP, y) - .004)] for y in (y0, -2.2, y1)], (0, 0, 1), liner)
body.box((-.30, -2.36, .86), (.30, -1.52, 1.06), bay, skip="d")

# --- the cab's inside: floor, bulkhead, seats, all round the person the game seats (hips from 0.83, shoulders 1.44)
body.face([(-.88, SCREEN + .02, .47), (.88, SCREEN + .02, .47), (.88, CAB - .05, .47), (-.88, CAB - .05, .47)], (0, 0, 1), carpet)
body.face([(-.88, SCREEN + .02, .47), (.88, SCREEN + .02, .47), (.88, SCREEN - .08, 1.30), (-.88, SCREEN - .08, 1.30)], (0, 1, 0), carpet)
for s in (1, -1):
    x, y = s * SEAT[0], SEAT[1]
    up = lambda p, x=x: spot(SEATB, p[0] - x + .26, p[1] - y + .42)
    lo = [(x + a, b, .50) for a, b in ((-.21, y - .34), (.21, y - .34), (.21, y + .22), (-.21, y + .22))]
    hi = [(x + a, b, c) for a, b, c in ((-.25, y - .40, .800), (.25, y - .40, .800), (.25, y + .16, .775), (-.25, y + .16, .775))]
    top = [(x + (p[0] - x) * .80, p[1] + (.05 if n < 2 else 0), p[2] + .035) for n, p in enumerate(hi)]
    body.slab(lo, hi, cloth, skip="nf")
    body.slab(hi, top, up, skip="n")
    lo = [(x - .25, y + .115, .77), (x + .25, y + .115, .77), (x + .25, y + .25, .72), (x - .25, y + .25, .72)]
    mid = [(x - .25, y + .135, 1.20), (x + .25, y + .135, 1.20), (x + .25, y + .26, 1.19), (x - .25, y + .26, 1.19)]
    hi = [(x - .17, y + .165, 1.405), (x + .17, y + .165, 1.405), (x + .17, y + .255, 1.395), (x - .17, y + .255, 1.395)]
    back = lambda p, x=x: spot(SEATB, p[0] - x + .26, (p[2] - .77) * 1.0)
    body.slab(lo, mid, back, skip="nf2")
    body.slab(mid, hi, back, skip="n2")
    body.grid([[lo[3], lo[2]], [mid[3], mid[2]], [hi[3], hi[2]]], (0, 1, 0), cloth)
    lo = [(x - .12, y + .150, 1.455), (x + .12, y + .150, 1.455), (x + .12, y + .235, 1.455), (x - .12, y + .235, 1.455)]
    body.slab(lo, [(x + (p[0] - x) * .86, p[1] + .008, 1.600) for p in lo], cloth)
    for dx in (-.05, .05):
        body.tube((x + dx, y + .205, 1.39), (x + dx, y + .20, 1.46), .007, .007, 3, facia)
# the folding seat behind
body.face([(-.80, CAB - .39, .47), (.80, CAB - .39, .47), (.80, CAB - .42, .80), (-.80, CAB - .42, .80)], (0, -1, 0), cloth)
body.face([(-.80, CAB - .42, .80), (.80, CAB - .42, .80), (.80, CAB - .13, .775), (-.80, CAB - .13, .775)], (0, 0, 1), on(BENCH, 1.6, .24))
body.face([(-.80, CAB - .15, .775), (.80, CAB - .15, .775), (.76, CAB - .075, 1.30), (-.76, CAB - .075, 1.30)], (0, -1, 0), on(BENCH, 1.6, .50))
# the console between the front seats
q = [(-.115, SEAT[1] - .42, .47), (.115, SEAT[1] - .42, .47), (.115, SEAT[1] + .22, .47), (-.115, SEAT[1] + .22, .47)]
body.slab(q, [(x * .92, y + (.04 if y < SEAT[1] else 0), .84 if y < SEAT[1] else .90) for x, y, z in q], facia, skip="n")

# ------------------------------------------------------------------------------------------ the parts that open or come off
bonnet = new("bonnet", (0, SCREEN - .02, WAIST))
bx = [0, .22, .36, .405, .465, .62, .70, .76, .80, HOOD_HALF]
bulge = [.060, .058, .054, .049, .016, .012, .011, .010, .006, 0]                 # a raised plateau, a crease down each side, the shoulder
rows = []
# (y at the middle, height before the plateau, how much of the plateau, how much of the nose's sweep): the front edge is a quarter
# round in six steps, and from there back the top is one shallow arch
LIP = 6
for y, z0, k, sweep in ((-2.787, 1.133, 0, 1), (-2.796, 1.156, 0, 1), (-2.783, 1.179, .34, 1), (-2.751, 1.197, .61, 1), (-2.708, 1.209, .79, 1), (-2.663, 1.215, .89, 1),
                        (-2.620, 1.217, .95, .85), (-2.45, 1.231, 1, .35), (-2.20, 1.253, 1, 0), (-1.95, 1.272, 1, 0), (-1.70, 1.288, 1, 0), (0, 1.311, .8, 0)):
    r = []
    for x, b in zip(bx, bulge):
        e = x / HOOD_HALF
        yy = bonnet_back(x) if y == 0 else y + (nose_y(x) - nose_y(0)) * sweep
        edge = curve(TOP, max(yy, -2.74)) + .004                                  # at its side it comes down to the wing
        r.append((x, yy, z0 + b * k + (edge - z0) * e ** 6))
    rows.append([(-x, y_, z) for x, y_, z in r[:0:-1]] + r)
bonnet.grid(rows, lambda q: (0, -1, .6), hood_uv, tint=BODY)
low = [[(r[k][0], r[k][1] + (.03 if n == 0 else 0), r[k][2] - (.035 if n else .0)) for k in (0, len(bx) - 1, 2 * len(bx) - 2)] for n, r in enumerate((rows[0], rows[LIP], rows[-1]))]
bonnet.grid(low, (0, 0, -1), liner)
bonnet.grid([rows[-1], [(x, y + .004, z - .03) for x, y, z in rows[-1]]], (0, 1, 0), gloss_black, tint=BODY)
for k in (0, 2 * len(bx) - 2):
    e = [r[k] for r in rows[4:]]
    bonnet.grid([e, [(x, y, z - .03) for x, y, z in e]], (1 if k else -1, 0, 0), gloss_black, tint=BODY)

windscreen = new("windscreen", (0, SCREEN, WAIST))
rows = []
for n, (y, z) in enumerate(PILLAR):
    t = n / (len(PILLAR) - 1)
    w, bow, lift = glass_x(z) - .056, .080 - .005 * t, .010 + .012 * t
    rows.append([(c * w, y - .035 - bow * (1 - c * c), z + .004 + lift * (1 - c * c)) for c in (-1, -.6, 0, .6, 1)])
for way in (1, -1):
    windscreen.grid(rows, (0, -way, 1.2 * way), lambda p: (0, 0), role="glass")
rear_window = new("rear_window", (0, CAB, WAIST))
for way in (1, -1):
    rear_window.face([(x, y - .022, z) for x, y, z in i_], (0, way, 0), lambda p: (0, 0), role="glass")

# --- grille: a portcullis in a heavy bright gate
grille = new("grille", (0, NOSE, .88))
GX, GZ0, GZ1, gy = .585, .775, 1.128, -2.782
BZ = (GZ0 + GZ1) / 2


def gate(inset, y, cut):
    x, a, b = GX - inset, GZ0 + inset, GZ1 - inset
    return [(-x + cut, y, a), (x - cut, y, a), (x, y, a + cut), (x, y, b - cut * .7), (x - cut * .7, y, b), (-x + cut * .7, y, b), (-x, y, b - cut * .7), (-x, y, a + cut)]


loops = [gate(-.006, gy + .02, .050), gate(.000, gy - .030, .050), gate(.012, gy - .040, .047), gate(.044, gy - .032, .040), gate(.054, gy + .004, .036)]
frame_uv = lambda p: spot(CHROME, .2 + p[0] * .12, .06 + .28 * (p[2] - GZ0) / (GZ1 - GZ0))
for n, (a, b) in enumerate(zip(loops, loops[1:])):
    for k in range(8):
        j = (k + 1) % 8
        f = [a[k], a[j], b[j], b[k]]
        c = V((0, 0, BZ)) - sum((V(p) for p in f), V()) / 4
        grille.face(f, V((c.x, -.2, c.z)) if n == 3 else V((-c.x * .4, -.5, -c.z * .4)) if n == 0 else V((0, -1, 0)), frame_uv)
grille.face(loops[-1], (0, -1, 0), lambda p: spot(MESH, p[0] + .60, p[2] - GZ0))
for z in (BZ - .088, BZ + .088):                                                 # two cross bars, bevelled
    a, b, y = GX - .05, .020, gy - .008
    sect = [(y + .014, z - b), (y - .018, z - b * .55), (y - .024, z), (y - .018, z + b * .55), (y + .014, z + b)]
    grille.grid([[(-a, yy, zz), (a, yy, zz)] for yy, zz in sect], lambda q, z=z: (0, -1, (q[0][2] + q[2][2]) / 2 - z), lambda p, z=z: spot(CHROME, .2 + p[0] * .12, .20 + (p[2] - z) * 5))
for k in range(-4, 5):                                                           # the uprights, pointed like a portcullis's
    if k:
        x, w, y = k * .116, .015, gy - .002
        a, b = GZ0 + .052, GZ1 - .050
        up = lambda p: spot(CHROME, .2, .16 + (p[2] - BZ) * .25)
        grille.face([(x - w, y + .006, a + .03), (x, y - .012, a), (x, y - .012, b), (x - w, y + .006, b)], (-1, -.8, 0), up)
        grille.face([(x, y - .012, a), (x + w, y + .006, a + .03), (x + w, y + .006, b), (x, y - .012, b)], (1, -.8, 0), up)
r0 = .122                                                                        # the badge on its round seat
seat_uv = lambda p: spot(CHROME, .2, .20 + (p[2] - BZ) * 1.1)
ring(grille, 0, BZ, gy, r0, r0 * .98, -.034, seat_uv, -.6)
ring(grille, 0, BZ, gy - .034, r0 * .98, r0 * .84, -.010, seat_uv, -1)
ring(grille, 0, BZ, gy - .044, r0 * .84, r0 * .80, .007, seat_uv, -1)
disc(grille, 0, BZ, gy - .037, r0 * .80, lambda p: spot(BADGE, .12 + p[0] * .116 / (r0 * .80), .12 + (p[2] - BZ) * .116 / (r0 * .80)), -1)

grille.warp(lambda x, y, z: (x, y + nose_y(x) - nose_y(0), z))                    # bowed, as the front is

# --- tailgate
tailgate = new("tailgate", (0, TAIL, BED))
G = BED_HALF - .006
gx = [-G, -.60, 0, .60, G]
gz = [(.868, 2.984), (.885, 3.000), (1.085, 3.004), (1.110, 2.994), (1.235, 2.996), (1.285, 3.012), (1.322, 3.006), (1.342, 2.985)]
tailgate.grid([[(x, y - (.012 if abs(x) == G else 0), z) for x in gx] for z, y in gz], (0, 1, .1), lambda p: spot(TAILGATE, .86 - p[0], p[2] - .86), tint=BODY)
tailgate.box((-G, TAIL - .050, .868), (G, TAIL + .006, 1.342), across(BEDSIDE, 0, 2, -.86, .87), skip="b")
tailgate.box((-.115, 2.985, 1.205), (.115, 3.016, 1.262), satin, skip="f")                                          # the handle, black
decal(tailgate, NAME, (.66, 2.996, 1.175), (-1, 0, 0), .20, .075, .002)
bz, by, br = 1.165, 2.996, .074                                                  # the badge, under the handle
ring(tailgate, 0, bz, by, br, br * .86, .014, lambda p: spot(CHROME, .2, .2 + (p[2] - bz) * 1.8), .6, 16)
disc(tailgate, 0, bz, by + .014, br * .86, lambda p: spot(BADGE, .12 - p[0] * .116 / (br * .86), .12 + (p[2] - bz) * .116 / (br * .86)), 1, 16)

# --- doors
GT = RS - .045                                                                   # the top of the side glass
under = lambda y: pillar_at(y - .075)                                            # the pillar's lower edge over the front door
for s, n in ((1, "l"), (-1, "r")):
    for name, ys, joint in (("door_f" + n, [SCREEN + .012, -.90, -.565, -.445, -.40, SPLIT - .005], (s * SKIN, SCREEN + .02, SILL)),
                            ("door_r" + n, [SPLIT + .005, .50, CAB - .080], (s * SKIN, CAB - .08, SILL))):
        front = name[5] == "f"
        d = new(name, joint)
        cols = skin(d, s, [(y, SKIRT) for y in ys], door_top)
        inner = .885                                                             # its edges, foot and card
        for col, way in ((cols[0], -1), (cols[-1], 1)):
            y = col[0][1]
            d.face([col[k] for k in (0, 2, 3, 5, 8, 10)] + [(s * inner, y, col[-1][2]), (s * inner, y, SKIRT)], (0, way, 0), gloss_black, tint=BODY)
        d.grid([[c[0] for c in cols], [(s * inner, c[0][1], SKIRT) for c in cols]], (0, 0, -1), satin)
        ya, yb_ = ys[0], ys[-1]
        tops = [(s * inner, c[0][1], c[-1][2] - .004) for c in cols]
        d.grid([[(s * inner, c[0][1], SKIRT) for c in cols], tops], (-s, 0, 0), lambda p, ya=ya, yb_=yb_: spot(CARD, 1.15 * (p[1] - ya) / (yb_ - ya), p[2] - SKIRT))
        d.grid([tops, [c[-1] for c in cols]], (-s * .2, 0, 1), facia)
        X = lambda z, off: s * (glass_x(z) + off)
        if front:                                                                # the frame under the pillar, the black corner the mirror stands on, the glass
            ya, yg, yb_ = SCREEN + .012, -.87, SPLIT - .005
            g = [(yg, 1.226), (-.565, 1.226), (-.445, BELT - .003), (yb_ - .095, BELT - .003), (yb_ - .095, GT), (-.33, GT), (-.50, under(-.50) - .042), (yg, under(yg) - .048)]
            pieces = [([(ya, 1.226), (yg, 1.226), (yg, under(yg)), (ya, under(ya))], None),                       # the mirror's corner
                      ([(yg, under(yg) - .048), (-.50, under(-.50) - .042), (-.50, under(-.50)), (yg, under(yg))], 0),
                      ([(-.50, under(-.50) - .042), (-.33, GT), (-.325, RS), (-.50, under(-.50))], 0),
                      ([(-.33, GT), (yb_ - .095, GT), (yb_, RS), (-.325, RS)], 0),
                      ([(yb_ - .095, GT), (yb_ - .095, BELT), (yb_, BELT), (yb_, RS)], 0)]
            mid = (-.3, 1.5)
        else:
            y0_, y1_, y2_, c = SPLIT + .14, CAB - .285, CAB - .31, .04
            g = [(y0_ + c, BELT - .003), (y1_ - c, BELT - .003), (y1_, BELT + .032), (y2_, GT - c), (y2_ - c, GT), (y0_ + c, GT), (y0_, GT - c), (y0_, BELT + .032)]
            pieces, mid = [], ((y0_ + y1_) / 2, 1.52)
            outer = [(SPLIT + .005, BELT), (CAB - .082, BELT), (CAB - .200, RS), (SPLIT + .005, RS)]
            frame(d, outer, g, lambda z: X(z, .002), (s, 0, .2), satin)
            frame(d, outer, g, lambda z: X(z, -.034), (-s, 0, 0), lining)
        for q, edge in pieces:
            d.face([(X(z, .002), y, z) for y, z in q], (s, 0, .2), satin)
            d.face([(X(z, -.034), y, z) for y, z in q], (-s, 0, 0), lining)
        for k in range(len(g)):                                                  # the frame's edge round the glass
            a, b = g[k], g[(k + 1) % len(g)]
            if abs(a[1] - b[1]) > .2 or a[1] > 1.4 or b[1] > 1.4:
                d.face([(X(a[1], .002), *a), (X(b[1], .002), *b), (X(b[1], -.034), *b), (X(a[1], -.034), *a)], (0, mid[0] - (a[0] + b[0]) / 2, mid[1] - (a[1] + b[1]) / 2), satin)
        for way in (1, -1):
            d.face([(X(z, -.014), y, z) for y, z in g], (s * way, 0, .2 * way), lambda p: (0, 0), role="glass")
        if front:
            y, z = SPLIT - .135, 1.100                                           # the handle: a broad bar over its hollow
            x = wide(y, z, 1.30)
            q = [(s * (x - .002), y - .100, z - .024), (s * (x - .002), y + .100, z - .024), (s * (x - .002), y + .100, z + .024), (s * (x - .002), y - .100, z + .024)]
            d.slab(q, [(s * (x + .030), p[1] + (.016 if p[1] < y else -.012), z + (p[2] - z) * .72) for p in q], gloss_black, tint=BODY, skip="n")
            # the mirror: a black shell on a short arm, on the corner ahead of the glass
            ym = -.945
            d.tube((s * .92, ym - .085, 1.325), (s * 1.07, ym - .08, 1.365), .036, .030, 5, satin, squash=1.5)
            glass_ = [(s * 1.06, ym, 1.245), (s * 1.270, ym - .012, 1.250), (s * 1.270, ym - .012, 1.455), (s * 1.06, ym, 1.460)]
            belly = [(s * 1.05, ym - .080, 1.232), (s * 1.285, ym - .085, 1.238), (s * 1.285, ym - .085, 1.465), (s * 1.05, ym - .080, 1.472)]
            snout = [(s * 1.08, ym - .165, 1.27), (s * 1.245, ym - .150, 1.275), (s * 1.245, ym - .150, 1.43), (s * 1.08, ym - .165, 1.435)]
            d.slab(glass_, belly, satin, skip="nf")
            d.slab(belly, snout, satin, skip="n")
            d.face(glass_, (0, 1, 0), on(MIRROR) if s < 0 else on(MIRROR)[::-1][2:] + on(MIRROR)[::-1][:2])

# --- lamps
for s, n in ((1, "l"), (-1, "r")):
    # head lamps: a tall block wrapped round the corner into the wing, a narrower tail under its inner end, amber on the tail and at the wing
    h = new("headlight_" + n, (s * .78, NOSE, .95))
    plan = [(.612, -2.772), (.70, -2.751), (.78, -2.725), (.85, -2.691), (.905, -2.646), (.945, -2.592), (.972, -2.532), (.992, -2.44), (.999, -2.36)]
    run = [0]
    for a, b in zip(plan, plan[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    LIT = 6                                                                      # the lit lens goes this far round; the rest is amber
    zs = [.757, .775, .875, .893, 1.077, 1.095]
    soft = lambda r: r in (0, 5)
    squeeze = lambda k, z: z if k < 7 else z + (.014 if k == 7 else .040) * (1 if z < 1.0 else -.6)      # it narrows to a point on the wing
    out = [[(s * (x - (.010 if soft(r) else 0)), y + (.014 if soft(r) else 0), squeeze(k, z)) for k, (x, y) in enumerate(plan)] for r, z in enumerate(zs)]
    where = {tuple(round(c, 4) for c in p): (k, r) for r, line in enumerate(out) for k, p in enumerate(line)}
    key = lambda p: where[tuple(round(c, 4) for c in p)]
    for r in range(5):
        for k in range(8):
            if r < 2 and k > 1:                                                   # under the block, outside its tail: the body shows
                continue
            q = [out[r][k], out[r][k + 1], out[r + 1][k + 1], out[r + 1][k]]
            way = (s * (abs(q[0][0]) - .70) * 2.4, -1 if k < 5 else -.3, 0)
            if r < 2:
                h.face(q, way, lambda p: spot(AMBER, AMBER.mw * (.52 + .46 * key(p)[0] / 2), AMBER.mh * (key(p)[1] / 2)))
            elif k < LIT:
                h.face(q, way, lambda p: spot(HEADL, HEADL.mw * run[key(p)[0]] / run[LIT], HEADL.mh * (key(p)[1] - 2) / 3), role="headlight")
            else:
                h.face(q, way, lambda p: spot(AMBER, AMBER.mw * .48 * (run[key(p)[0]] - run[LIT]) / (run[-1] - run[LIT]), AMBER.mh * (key(p)[1] - 2) / 3))
    back = lambda p: (p[0] - s * .012, p[1] + .05, p[2])
    h.grid([out[0][:3], [back(p) for p in out[0][:3]]], (0, 0, -1), satin)
    h.grid([out[2][2:], [back(p) for p in out[2][2:]]], (0, 0, -1), satin)
    h.grid([out[-1], [back(p) for p in out[-1]]], (0, 0, 1), satin)
    h.face([r[0] for r in out] + [back(out[-1][0]), back(out[0][0])], (-s, 0, 0), satin)
    h.face([out[0][2], out[1][2], out[2][2], back(out[2][2]), back(out[0][2])], (s, 0, 0), satin)
    h.face([r[-1] for r in out[2:]] + [back(out[-1][-1]), back(out[2][-1])], (s * .2, 1, 0), satin)

    # tail lamps: under the bed rail, their foot cut back towards the wheel
    t = new("taillight_" + n, (s * .935, TAIL, 1.0))
    plan = [(.866, 3.006), (.918, 3.004), (.958, 2.988), (.984, 2.950), (.996, 2.870), (.999, 2.760)]
    run = [0]
    for a, b in zip(plan, plan[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    zs = [.835, .852, 1.143, 1.160]
    foot = lambda k, z: z if z > 1.0 else z + (0, 0, 0, .03, .10, .17)[k]
    out = [[(s * (x - (.008 if z in (zs[0], zs[-1]) else 0)), y - (.010 if z in (zs[0], zs[-1]) else 0), foot(k, z)) for k, (x, y) in enumerate(plan)] for z in zs]
    lamp_uv = {tuple(round(c, 4) for c in p): spot(TAILL, TAILL.mw * run[k] / run[-1], TAILL.mh * (p[2] - zs[0]) / (zs[-1] - zs[0])) for r, line in enumerate(out) for k, p in enumerate(line)}
    t.grid(out, lambda q: (s * (abs(q[0][0]) - .90) * 6, 1, 0), lambda p: lamp_uv[tuple(round(c, 4) for c in p)], role="taillight")
    dark = lambda p: spot(TAILL, .004, .004)
    inn = [[(x - s * .012, y - .05, z) for x, y, z in line] for line in (out[0], out[-1])]
    t.grid([out[0], inn[0]], (0, 0, -1), dark, role="taillight")
    t.grid([out[-1], inn[1]], (0, 0, 1), dark, role="taillight")
    t.face([r[0] for r in out] + [inn[1][0], inn[0][0]], (-s, 0, 0), dark, role="taillight")
    t.face([r[-1] for r in out] + [inn[1][-1], inn[0][-1]], (0, -1, 0), dark, role="taillight")

# --- bumpers: one flat-faced bar bent round the corners, with a shelf on top
for name, joint, w, line_, sect, r_ in (
        ("bumper_f", (0, NOSE - .08, .52), -1, [(0, 2.885), (.40, 2.874), (.66, 2.838), (.84, 2.772), (.94, 2.688), (.992, 2.582), (1.008, 2.430)],
         [(.150, .375), (.085, .380), (.052, .398), (.040, .430), (.014, .452), (.004, .490), (0, .540), (0, .610), (.004, .655), (.012, .686), (.026, .706), (.050, .717), (.150, .720)], BUMPF),
        ("bumper_r", (0, TAIL + .07, .52), 1, [(0, 3.130), (.40, 3.128), (.68, 3.118), (.86, 3.094), (.955, 3.044), (.996, 2.960), (1.002, 2.780)],
         [(.150, .452), (.045, .458), (.014, .478), (.003, .512), (0, .575), (.004, .640), (.016, .666), (.150, .680)], BUMPR)):
    p_ = new(name, joint)
    line_ = car.finer(line_, mirror=True)                                        # its ends come round in a curve, not in corners
    line = [(-x, w * y) for x, y in line_[:0:-1]] + [(x, w * y) for x, y in line_]
    half_run = [0]
    for a, b in zip(line_, line_[1:]):
        half_run.append(half_run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    inward = []
    for k, (x, y) in enumerate(line):
        a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        v = V((-(b[1] - a[1]), b[0] - a[0], 0)).normalized()
        inward.append(-v if v.dot(V((-x, -y, 0))) < 0 else v)
    for k in range(len(line) - 1):
        rows, uvs = [], {}
        for off, z in sect:
            row = []
            for j in (k, k + 1):
                p = (line[j][0] + inward[j].x * off, line[j][1] + inward[j].y * off, z)
                uvs[p] = spot(r_, half_run[abs(j - (len(line_) - 1))], z - sect[0][1])
                row.append(p)
            rows.append(row)
        way = -(inward[k] + inward[k + 1])
        p_.grid(rows, lambda q, way=way: (way.x, way.y, (q[0][2] + q[2][2]) / 2 - .56), lambda p, uvs=uvs: uvs[p])
        p_.face([rows[-1][0], rows[-1][1], rows[0][1], rows[0][0]], (-way.x, -way.y, 0), liner)
    for k in (0, -1):
        p_.face([(line[k][0] + inward[k].x * off, line[k][1] + inward[k].y * off, z) for off, z in sect], (0, -w, 0), satin)
    if w < 0:
        at = lambda x: -curve(line_, abs(x))                                      # the bar's face at x
        for s in (1, -1):                                                        # two black pads, and a fog lamp in each end
            lo = [(s * x, at(x) - .001, z) for x, z in ((.21, .505), (.57, .505), (.57, .660), (.21, .660))]
            p_.slab(lo, [(s * (.39 + (abs(x) - .39) * .94), y - .016, .5825 + (z - .5825) * .86) for x, y, z in lo], lambda p: spot(BUMPF, abs(p[0]), p[2] - .375), skip="n")
            ring(p_, s * .78, .565, at(.78) + .016, .066, .052, -.020, satin, -1, 12)
            disc(p_, s * .78, .565, at(.78) - .004, .052, lambda p: spot(BUMPF, .735 + (abs(p[0]) - .78), .125 + (p[2] - .565)), -1, 12)
    if w > 0:
        p_.face([(.152, 3.134, .515), (-.152, 3.134, .515), (-.152, 3.134, .655), (.152, 3.134, .655)], (0, 1, 0), on(PLATE))
        p_.box((-.040, 2.95, .375), (.040, 3.14, .452), liner)                     # hitch and its ball
        p_.box((-.028, 3.12, .392), (.028, 3.235, .427), satin)
        p_.tube((0, 3.205, .427), (0, 3.205, .467), .014, .014, 6, chromium)
        for z0_, z1_, a, b in ((.462, .480, .014, .027), (.480, .500, .027, .027), (.500, .516, .027, .012)):
            p_.tube((0, 3.205, z0_), (0, 3.205, z1_), a, b, 8, lambda p: spot(CHROME, .2, .2 + (p[2] - .48) * 4), ends="b" if z1_ > .51 else "")

# --- wheels: six wide spokes, painted on a dished face, on tall road tyres
SIDES = 24
for s, n in ((1, "l"), (-1, "r")):
    for e, y in (("f", AXLE_F), ("r", AXLE_R)):
        p_ = new("wheel_" + e + n, (s * TRACK_X, y, AXLE_Z))
        hoop = lambda dx, r: [(s * (TRACK_X + dx), y + math.cos(math.tau * (i + .5) / SIDES) * r, AXLE_Z + math.sin(math.tau * (i + .5) / SIDES) * r) for i in range(SIDES)]
        face_uv = lambda p, y=y: spot(WHEELF, .41 + s * (p[1] - y), .41 + p[2] - AXLE_Z)
        prof = [(.150, .062), (.142, .080), (.118, .215), (.158, .238), (.150, .262), (.166, .330), (.156, .368), (.136, .390), (.104, WHEEL), (-.104, WHEEL), (-.132, .390), (-.150, .368)]
        TREAD_AT = 8                                                             # the tyre's shoulders are round: three steps from wall to tread
        rings = [hoop(*q) for q in prof]
        p_.face(rings[0], (s, 0, 0), face_uv)
        for a in range(len(prof) - 1):
            for i in range(SIDES):
                j = (i + 1) % SIDES
                q = [rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]]
                m = V(((q[0][0] + q[2][0]) / 2, (q[0][1] + q[2][1]) / 2, (q[0][2] + q[2][2]) / 2))
                if a < 5:
                    p_.face(q, (s, 0, 0), face_uv)
                elif a == TREAD_AT:
                    u = .5 * (i % 2)
                    p_.face(q, (0, m.y - y, m.z - AXLE_Z), [spot(TREAD, *c) for c in ((u, .02), (u + .5, .02), (u + .5, .22), (u, .22))])
                else:
                    p_.face(q, (s if a < TREAD_AT else -s, m.y - y, m.z - AXLE_Z), face_uv if a < TREAD_AT else liner)
        p_.face(rings[-1], (-s, 0, 0), liner)

exec(compile(open(os.path.join(HERE, "lib", "borg220_cab.py"), encoding="utf-8").read(), "borg220_cab.py", "exec"))

# --- letters and the aerial
for s in (1, -1):
    y = -1.52
    decal(body, NAME, (s * wide(y, 1.115, fender_top(y)), y, 1.115), (0, s, 0), .22, .0825, .008)
    y = 2.64
    decal(body, FOURBY, (s * wide(y, 1.03, RAIL), y, 1.03), (0, s, 0), .46, .23, .002)
body.tube((-.89, -1.56, 1.29), (-.90, -1.50, 2.04), .006, .003, 4, satin)
body.tube((-.89, -1.56, 1.285), (-.89, -1.56, 1.315), .018, .012, 6, satin)


# ------------------------------------------------------------------------------------------ the far shape: one surface
def far():
    f = car.Panel("borg_220_far", (0, 0, 0))
    edge = lambda y: fender_top(y) if y < SCREEN else 1.30 if y < CAB + .01 else RAIL
    ys = [-2.70, -2.52, -1.90, SCREEN, SPLIT, CAB, CAB + .022, 1.90, 2.90, TAIL]
    for s in (1, -1):
        f.grid([[(s * (curve(PLAN, y) - d), y, z if z else edge(y) - dz) for y in ys] for z, d, dz in ((.44, .03, 0), (.66, 0, 0), (0, .005, .04), (0, .05, 0))], (s, 0, .2), side_uv, tint=BODY)
        for y in (AXLE_F, AXLE_R):
            q = [(s * 1.005, y + math.cos(math.tau * (i + .5) / 8) * .41, AXLE_Z + math.sin(math.tau * (i + .5) / 8) * .41) for i in range(8)]
            f.face(q, (s, 0, 0), lambda p, y=y: spot(WHEELF, .41 + s * (p[1] - y), .41 + p[2] - AXLE_Z))
        q = [(s * .94, SCREEN, 1.30), (s * .94, CAB - .08, 1.30), (s * RW, CAB - .18, RS), (s * RW, -.40, RS)]
        f.face(q, (s, 0, .2), [spot(FARCAB, u, v) for u, v in ((0, 0), (2.0, 0), (1.9, .49), (.80, .49))], tint=HALF_TINT)
        f.face([(s * .60, -2.775, .865), (s * .99, -2.50, .865), (s * .99, -2.50, 1.098), (s * .60, -2.775, 1.098)], (0, -1, 0), on(HEADL))
        f.face([(s * .866, 3.0, .835), (s * .996, 2.86, .835), (s * .996, 2.86, 1.16), (s * .866, 3.0, 1.16)], (0, 1, 0), on(TAILL))
        f.face([(s * .86, CAB + .03, RAIL - .25), (s * .86, TAIL, RAIL - .25), (s * .86, TAIL, RAIL), (s * .86, CAB + .03, RAIL)], (-s, 0, 0), far_glass)
    f.grid([[(c * (curve(PLAN, y) - .05), y, fender_top(y) + (.05 if c == 0 else 0)) for c in (-1, 0, 1)] for y in (-2.74, -2.0, -1.385)], (0, 0, 1), hood_uv, tint=BODY)
    f.grid([[(c * RW, y, RS + (.07 if c == 0 else 0)) for c in (-1, 0, 1)] for y in (-.46, wall_y(RS))], (0, 0, 1), roof_uv, tint=HALF_TINT)
    f.face([(-.88, -1.35, 1.315), (.88, -1.35, 1.315), (RW - .05, -.46, RS + .03), (-RW + .05, -.46, RS + .03)], (0, -1, 1), far_glass)
    f.face([(-.90, CAB, 1.30), (.90, CAB, 1.30), (RW - .05, wall_y(RS), RS), (-RW + .05, wall_y(RS), RS)], (0, 1, 0), far_glass)
    f.face([(-.90, CAB, .70), (.90, CAB, .70), (.90, CAB, 1.30), (-.90, CAB, 1.30)], (0, 1, 0), gloss_black, tint=BODY)
    f.face([(-.86, CAB + .03, RAIL - .25), (.86, CAB + .03, RAIL - .25), (.86, TAIL, RAIL - .25), (-.86, TAIL, RAIL - .25)], (0, 0, 1), lambda p: spot(BEDFLOOR, p[0] + .86, p[1] - CAB))
    f.face([(-.86, 2.99, .87), (.86, 2.99, .87), (.86, 2.99, RAIL), (-.86, 2.99, RAIL)], (0, 1, 0), lambda p: spot(TAILGATE, .86 - p[0], p[2] - .86), tint=BODY)
    f.face([(-.80, -2.745, .70), (.80, -2.745, .70), (.80, -2.745, 1.15), (-.80, -2.745, 1.15)], (0, -1, 0), gloss_black, tint=BODY)
    f.face([(-GX, -2.78, GZ0), (GX, -2.78, GZ0), (GX, -2.78, GZ1), (-GX, -2.78, GZ1)], (0, -1, 0), lambda p: spot(MESH, p[0] + .60, p[2] - GZ0))
    for w, y0, y1, z0, z1, r_ in ((-1, 2.42, 2.868, .405, .732, BUMPF), (1, 2.78, 3.13, .452, .68, BUMPR)):
        q = [(-1.0, w * y0, 0), (-.86, w * y1, 0), (.86, w * y1, 0), (1.0, w * y0, 0)]
        us = [1.3, .9, .9, 1.3]
        for k in range(3):
            a, b = q[k], q[k + 1]
            f.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], ((a[0] + b[0]), w, 0),
                   [spot(r_, u, v) for u, v in ((us[k], .01), (us[k + 1] if k != 1 else .0, .01), (us[k + 1] if k != 1 else .0, z1 - z0 - .01), (us[k], z1 - z0 - .01))])
        f.face([(x, y, z1) for x, y, z in q] + [(.86, w * y0, z1), (-.86, w * y0, z1)], (0, 0, 1), satin)
    f.face([(-.95, -2.7, .44), (.95, -2.7, .44), (.95, 2.95, .44), (-.95, 2.95, .44)], (0, 0, -1), liner)
    f.warp(fore)
    return f


# ------------------------------------------------------------------------------------------ out
if not os.environ.get("OC_DRAFT"):
    car.bake(list(parts.values()))
oc.reset()
mats = car.materials(sheet, SHEET_PNG, "borg_220")
for p in parts.values():
    p.warp(fore)
rec = car.write("borg_220", list(parts.values()), mats, ROOT, "The Borg 220, remade: a rounded body in deep gloss black on one painted sheet, one surface a part (two where there is glass or a lamp). The parts and wheels of Windows 215.")
print("OC_BUILD   size %s, %s" % (rec["size_m"], ", ".join("%s %d" % (p["name"], p["triangles"]) for p in rec["parts"])))
show = os.environ.get("OC_SHOW")
if show:
    shots = {"front": ((3.4, -6.2, 1.55), (0.15, -.35, .82), 42), "side": ((9.5, .1, 1.25), (0, .1, .86), 50), "back": ((-3.6, 6.4, 1.8), (-.1, .5, .80), 42),
             "nose": ((.9, -5.4, 1.25), (.1, -2.6, .82), 55), "head": ((0, -12.0, 1.2), (0, 0, 1.0), 62), "above": ((0, .17, 15.5), (0, .16, .8), 42), "corner": ((2.6, -5.0, 1.3), (.3, -2.2, .85), 50), "seat": ((.40, -.25, 1.62), (.12, -2.0, 1.28), 22), "top": ((3.0, -4.6, 4.2), (0, 0, .8), 38), "cab": ((-1.6, .9, 1.75), (.3, -.5, 1.0), 24)}
    want = os.environ.get("OC_SHOTS", "front,side,back").split(",")
    car.show(list(parts.values()), SHEET_PNG, [(k, *shots[k]) for k in want], show, "clay" if os.environ.get("OC_CLAY") else "paint", clay=bool(os.environ.get("OC_CLAY")))
oc.reset()
far_part = far()
car.write("borg_220_far", [far_part], {"paint": car.materials(sheet, FAR_PNG, "borg_220_far")["paint"]}, ROOT, "The Borg 220 from far off: one surface, the near sheet at a quarter the size.")
