"""A woman in her thirties on her way along Oxgate's Main Street: short jacket, boot-cut jeans, hair to the collar.

Run with:  python art/build.py town_woman
Writes mods/base/models/town_woman.glb (her loose parts, as person.glb has them), town_woman_skin.glb (the one smooth
skin, near and far), town_woman.json beside them (her joints), and the one image all of them wear.
Invented: she is nobody. How it works is in art/lib/oc_body.py.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_body as ob
from oc_body import V, ease, smin, smax, limb, egg, trunk, unit, stroke, curve, oval

ROOT = os.path.dirname(HERE)
NAME = "town_woman"
SIZE = 512
LEAN = 0.0                  # degrees the trunk leans forward
CLEARANCE = -0.022          # metres her hands hang nearer the body than the rig's own
STANCE = [0.088, 0.070]     # metres from the middle to each ankle: standing, walking
R = ob.Rest(leg=1.03, hips=0.98, span=0.95, slope=0.20)      # shoulders as wide as measured women's (tools/body_sizes.py)
S, E, W = R.at["upper_l"], R.at["fore_l"], R.at["hand_l"]
HIP, KNEE, ANKLE = R.at["thigh_l"], R.at["shin_l"], R.at["shoe_l"]
J = R.at["head"]
UP = unit(E - S)
FO = unit(W - E)

# ------------------------------------------------------------------ the solids
# The trunk in its jacket: height, half width, front, back, squareness.
JACKET = ob.Table([
    (0.90, .183, 0.1073, -0.1401, 2.15), (0.935, .177, 0.1085, -0.1345, 2.15), (0.975, .1665, 0.1090, -0.1232, 2.15), (1.02, .1560, 0.1062, -0.1006, 2.15),
    (1.065, .1425, 0.1040, -0.0893, 2.1), (1.11, .1300, 0.0977, -0.0802, 2.1), (1.145, .1265, 0.0955, -0.0780, 2.1), (1.19, .1300, 0.0989, -0.0859, 2.1),
    (1.24, .1385, 0.1040, -0.0983, 2.15), (1.30, .1465, 0.1096, -0.1119, 2.2), (1.36, .1480, 0.1040, -0.1198, 2.25), (1.42, .134, 0.0750, -0.1040, 2.25),
    (1.465, .100, 0.0540, -0.0990, 2.2), (1.50, .070, 0.0400, -0.0950, 2.0), (1.53, .056, 0.0360, -0.0900, 2.0)])
JEANS = ob.Table([
    (0.78, .176, 0.0907, -0.1037, 2.1), (0.82, .181, 0.0950, -0.1123, 2.1), (0.86, .1825, 0.0972, -0.1188, 2.1), (0.90, .179, 0.0983, -0.1188, 2.1),
    (0.94, .171, 0.0983, -0.1123, 2.1), (0.98, .158, 0.0961, -0.0961, 2.1), (1.02, .1440, 0.0907, -0.0799, 2.1), (1.06, .130, 0.0821, -0.0670, 2.1)])
ARM = ob.Pipe([(*(S + V(-.010, -.018, -.002)), 0.0448), (*(S + UP * .055), 0.0486), (*(S + UP * .120), 0.0484), (*(S + UP * .190), 0.0448), (*(S + UP * .260), 0.0416),
               (*(E - UP * .005 + FO * .005), 0.0410), (*(E + FO * .055), 0.0413), (*(E + FO * .110), 0.0378), (*(E + FO * .170), 0.0326), (*(E + FO * .225), 0.0294), (*(W + FO * .022), 0.0289)])
LEG_PIPE = ob.Pipe([(.093, .90, -.006, .0890), (.093, .80, .000, .0865), (.0905, .70, .004, .0785), (.0872, .60, .006, .0680), (.0850, .52, .006, .0597), (.0850, .46, .000, .0562),
                    (.0862, .38, -.008, .0560), (.0877, .30, -.008, .0572), (.0885, .20, -.003, .0615), (.0885, .11, .004, .0690), (.0885, .015, .012, .0790)])


def sides(p):
    q = p.copy()
    q[..., 0] = np.abs(q[..., 0])
    return q


def f_arm(p):
    """One sleeve, on the left."""
    return ARM(p)


def f_trunk(p):
    q = sides(p)
    d = trunk(p, JACKET)
    d = smin(d, egg(q, (.067, 1.262, .066), (.068, .090, .058)), .075)
    return d


def f_yoke(p):
    """The trunk and the slope from the neck to the point of the shoulder, no sleeve yet."""
    return smin(f_trunk(p), limb(sides(p), (.026, 1.502, -.024), S + V(-.016, -.020, -.006), .036, .040), .04)


def f_top(p):
    """The trunk with the shoulders and sleeves melted in."""
    q = sides(p)
    return smin(f_yoke(p), f_arm(q), .028)


def f_pelvis(p):
    q = sides(p)
    d = trunk(p, JEANS)
    return smin(d, egg(q, *BUTTOCK), .05)


def f_leg(p):
    """One leg of the jeans, on the left: a soft calf behind, wide over the boot."""
    return LEG_PIPE(p)


def f_low(p):
    return smin(f_leg(sides(p)), f_pelvis(p), .035)


# The head, about the head joint: height, half width, front, back, squareness.
HEAD = ob.Table([
    (-.012, .020, .052, .010, 2.0), (.004, .031, .073, -.010, 2.0), (.018, .0410, .0795, -.030, 2.1), (.035, .0505, .0800, -.050, 2.15),
    (.052, .0565, .0815, -.064, 2.2), (.075, .0620, .0820, -.080, 2.25), (.098, .0665, .0825, -.095, 2.3),
    (.122, .0705, .0830, -.104, 2.3), (.150, .0738, .0865, -.108, 2.25), (.178, .0720, .0800, -.103, 2.2),
    (.203, .0610, .0610, -.088, 2.1), (.222, .0430, .0350, -.064, 2.0), (.234, .0160, .0060, -.034, 2.0)])


def flesh(d, q, fill=1.0, wide=1.0):
    """The soft of the cheek, from the cheekbone down to the jaw beside the mouth, so no face falls in under the bone.
    fill: .8 lean, 1.0 as most people are, 1.15 round. Nobody goes under .8 unless they are meant to look ill."""
    return smin(d, egg(q, (.0355 * wide, .0610, .0420), (.0250 * fill, .0360, .0275 * fill)), .030)


def f_head(p):
    h = p - J
    q = sides(h)
    d = trunk(h, HEAD)
    d = smin(d, egg(q, (.038, .092, .054), (.024, .026, .021)), .040)                        # cheekbones
    d = flesh(d, q, .92, .96)
    d = smin(d, egg(h, (0, .0155, .070), (.017, .013, .014)), .016)                           # chin
    d = smin(d, egg(q, (.026, .1385, .074), (.030, .009, .014)), .018)                        # brow
    d = smax(d, -egg(q, (.0335, .1190, .1015), (.0230, .0125, .0170)), .014)                  # sockets
    d = smin(d, egg(q, (.0335, .1175, .0665), (.0158, .0130, .0150)), .003)                   # the eyes under their lids
    d = smin(d, limb(h, (0, .128, .0775), (0, .0855, .0950), .0065, .0088), .012)               # nose
    d = smin(d, egg(q, (.0100, .0785, .0880), (.0082, .0075, .0110)), .005)                   # its wings
    d = smin(d, egg(h, (0, .0560, .0775), (.0215, .0070, .0110)), .008)                       # lips
    d = smin(d, egg(h, (0, .0470, .0770), (.0190, .0075, .0105)), .007)
    d = smax(d, -egg(h, (0, .0360, .0935), (.0170, .0045, .0065)), .010)                      # the dip under them
    return d


def f_neck(p):
    return limb(p, V(0, 1.44, -.028), J + V(0, .055, -.022), .0555, .0480)


def f_face(p):
    return smin(f_head(p), f_neck(p), .016)


HAIR = ob.Table([                                                                             # about the head joint
    (-.060, .062, .050, -.064, 2.0), (-.030, .0760, .068, -.077, 2.0), (.000, .0860, .080, -.094, 2.05),
    (.040, .0920, .088, -.115, 2.1), (.085, .0940, .092, -.1305, 2.1), (.120, .0930, .0960, -.1365, 2.05), (.150, .0905, .0970, -.1350, 2.05), (.180, .0861, .0865, -.1274, 2.0),
    (.200, .0778, .0740, -.1169, 2.0), (.215, .0676, .0620, -.1039, 2.0), (.230, .0522, .0440, -.0844, 2.0), (.240, .0357, .0245, -.0633, 2.0), (.2465, .0158, .002, -.038, 2.0)])


def f_hair(p):
    return trunk(p - J, HAIR)


# ------------------------------------------------------------------ rings
def around(deg):
    a = np.radians(np.asarray(deg, float))
    return np.stack([np.sin(a), np.zeros_like(a), np.cos(a)], -1)


COLS = [0, 15, 31, 48, 66, 90, 114, 132, 149, 165, 180]
RING = COLS + [360 - a for a in COLS[-2:0:-1]]                       # 20: 0 in front, 5 the left side, 10 behind, 15 the right
N = len(RING)
HEM = 0.972
ROWS = [HEM, 1.004, 1.040, 1.080, 1.120, 1.160, 1.200, 1.238, 1.280, 1.330, 1.385, 1.430]          # the jacket's rings, hem to shoulder
HOLE = ROWS.index(1.330)                                              # the ring under the armhole
NECK = ((.150, .068, -.094, 0), (.108, .060, -.090, 0), (.068, .046, -.083, .006))      # over the shoulders: half width, front, back, how far it sinks
DIP = .034                                                            # how far the neckline dips in front
LAID = .005                                                           # how far the hem stands off the hip
HANG = 0.0                                                            # metres above the hem over which a long shirt goes over to following the thighs
SLEEVE = [.060, .110, .185, .255, .292, .334, .380, .465, .566]       # the sleeve's rings, metres down the arm
ARMPIT = None                                                         # how far the inside of the arm keeps from the trunk, or None: as it falls
SEAT = (1.012, .966, .928, .888, .850)                                # the trousers' rings above the fork
TUCK = (.966, 1.008)                                                  # where they draw in under the hem
BUTTOCK = ((.076, .880, -.058), (.084, .088, .066))
BOOT = (1.06, 1.09, 0.0)                                              # the shoe's width and length, and how far forward it sits
HAND, LONG = 1.0, 1.10                                                            # the size of the hand, and its own form:
PALM = [(.038, .0190, .0215, 0, -.002), (-.018, .0190, .0290, 0, .000), (-.050, .0175, .0375, .001, .002), (-.082, .0150, .0405, .000, .001), (-.098, .0125, .0395, -.002, .000)]
FINGERS = ((.0290, .072, .0092, .05), (.0098, .080, .0095, .01), (-.0095, .075, .0092, -.02), (-.0275, .059, .0082, -.06))      # where, how long, how thick, how splayed
TIP = (1.05, 1, .92, .66)                                             # how a finger tapers, knuckle to end
THUMB = ((-.007, -.026, .019), (.028, .025, .019), (.0130, .0115, .0100, .0065))
# What a hand closes on (core/painted_rig.gd wears them): how far each finger bends at its three joints, the first finger where it has its
# own, which way the thumb goes and bends, and about what. "at": where the middle of the thing held lies, in the hand's own space; for
# "fore" and "wide", which lie under a gun's front, where its underside rests on the palm.
HOLDS = {
    "fist": {"fingers": (-45, -58, -50), "thumb": ((-.95, -.12, .30), (0, 24, 45), (0, 0, 1)), "at": (-.038, -.069, 0)},                        # a bat, a knife, an umbrella
    "trigger": {"fingers": (-45, -58, -50), "first": (-26, -34, -22), "thumb": ((-.95, -.12, .30), (0, 24, 45), (0, 0, 1)), "at": (-.038, -.069, 0)},      # a gun's grip
    "fore": {"fingers": (-68, -20, -8), "thumb": ((-.88, -.42, .20), (0, 6, 8), (0, 0, 1)), "at": (-.018, -.073, 0)},                           # a slim fore-end
    "wide": {"fingers": (-18, -58, -25), "thumb": ((-.12, -.55, .80), (0, 0, 0), (0, 0, 1)), "at": (-.018, -.050, 0)},                            # a thick one
    "phone": {"fingers": (-58, -52, -32), "thumb": ((-.66, 0, .75), (5, 25, 25), (0, 0, 1)), "at": (-.026, -.060, 0)},                           # about 8 cm wide and 1.4 thick
}
#        z     half width  top   sole of it
SHOE = [(-.053, .020, .080, .004), (-.043, .031, .115, .000), (-.012, .034, .130, .000), (.030, .035, .112, .012), (.070, .040, .083, .010),
        (.115, .045, .062, .001), (.155, .042, .048, .000), (.184, .028, .037, .003), (.196, .012, .026, .008)]
OPEN = (1.262, .40, .068)                                             # the opening at the neck: its foot, how fast it widens, how wide


def run(pts, closed=False):
    """How far along, 0 to 1, each point of a row is."""
    q = np.asarray(pts)
    if closed:
        q = np.concatenate([q, q[:1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    return d / d[-1]


def w_trunk(p, arm=0.0):
    x, y, z = p
    s = "_l" if x >= 0 else "_r"
    a, b = float(ease(y, .985, 1.115)), float(ease(y, 1.14, 1.29))
    w = {"hips": 1 - a, "waist": a * (1 - b), "chest": a * b}
    t = 0.38 * float(ease(abs(x), .01, .10)) * (1 - float(ease(y, .90, 1.00)))
    w["hips"] -= min(t, w["hips"])
    w["thigh" + s] = t
    c = 0.7 * float(ease(abs(x), .045, .13) * ease(y, 1.36, 1.46))
    w["collar" + s] = w["chest"] * c
    w["chest"] *= 1 - c
    n = 0.35 * float(ease(y, 1.47, 1.53)) * (1 - c)
    w["neck"] = w["chest"] * n
    w["chest"] *= 1 - n
    w = {k: v * (1 - arm) for k, v in w.items()}
    w["upper" + s] = arm
    if HANG:
        low = w_low(p)
        g = 1 - float(ease(y, HEM + .01, HEM + HANG))
        w = {k: w.get(k, 0) * (1 - g) + low.get(k, 0) * g for k in {**w, **low}}
    return w


def tidy(w):
    w = dict(sorted(((k, v) for k, v in w.items() if v > .015), key=lambda q: -q[1])[:4])
    t = sum(w.values())
    return {k: v / t for k, v in w.items()}


def on_hip(q):
    """The jacket's edge lies on the jeans: their own surface at that height, and a cloth's thickness out."""
    way = around(RING)
    return ob.cast(f_low, np.stack([np.zeros(N), q[:, 1], np.full(N, -.004)], 1), way, 0, .30) + way * LAID


def top(b):
    """The jacket and the shirt in its opening: one cloth from hem to neckline, a hole each side for a sleeve."""
    rows, ids = [], []
    ring = np.radians(RING)
    for y in ROWS:
        c = np.tile(V(0, y, -.004), (N, 1))
        f = f_trunk if y < 1.34 else f_yoke
        q = ob.cast(f, c, around(RING), 0, .30)
        if y == HEM:                                                  # the band grips the hips: up over each hip bone, down in front and behind
            q[:, 1] += -.005 * np.cos(2 * ring) - .003 * np.cos(ring)
            q = on_hip(q)
        elif y == ROWS[1]:                                               # and the cloth blouses out a little above it
            q[:, 1] += -.003 * np.cos(2 * ring) - .002 * np.cos(ring)
            q = (q + on_hip(q)) / 2
        rows.append(q)
    for rx, zf, zb, sink in NECK:      # over the shoulders to the neckline
        a = np.radians(RING)
        z = np.where(np.cos(a) > 0, zf, -zb) * np.cos(a) - .006
        st = np.stack([rx * np.sin(a), np.full(N, 1.40), z], 1)
        q = ob.cast(f_top, st, V(0, 1, 0), 0, .25)
        # a ring's height runs smoothly round it, and never below the ring outside it: no point of cloth stands alone
        y = np.median(np.stack([np.roll(q[:, 1], -1), q[:, 1], np.roll(q[:, 1], 1)]), 0)
        y = (np.roll(y, -1) + 2 * y + np.roll(y, 1)) / 4
        # behind the neck the cloth stands as one smooth band: the cast heights there are a few low harmonics, nothing sharper
        fit = np.stack([np.cos(k * a) for k in range(5)], 1)
        soft = fit @ np.linalg.lstsq(fit, y, rcond=None)[0]
        back = ease(-np.cos(a), .25, .80)
        y = y * (1 - back) + soft * back
        q[:, 1] = np.maximum(y, rows[-1][:, 1] + .006)
        if sink:
            q[:, 1] -= sink + DIP * np.clip(np.cos(a), 0, 1) ** 2      # the shirt's neckline dips in front
        rows.append(q)
    # the neckline closes on the neck: a last ring lying just under her skin, so no daylight shows between cloth and neck
    q = rows[-1]
    c = np.stack([np.zeros(N), q[:, 1] - .008, np.full(N, -.027)], 1)
    way = q - c
    way[:, 1] = 0
    rows.append(ob.cast(f_neck, c, way, 0, .12) - unit(way) * .006)
    h = HOLE
    hole = {(h + 1, 5), (h + 2, 5), (h + 1, 15), (h + 2, 15)}
    edge = {(8, 4): .10, (8, 5): .30, (8, 6): .12, (9, 4): .30, (9, 6): .32, (10, 4): .38, (10, 6): .40, (11, 4): .30, (11, 5): .45, (11, 6): .32,
            (9, 3): .05, (9, 7): .06, (10, 3): .06, (10, 7): .08, (7, 5): .08, (12, 5): .06, (11, 3): .05, (11, 7): .05}
    for r, q in enumerate(rows):
        line = []
        for c in range(N):
            m = c if c <= 10 else 20 - c
            line.append(None if (r, c) in hole else b.add([q[c]], [tidy(w_trunk(q[c], edge.get((r - h + 8, m), 0)))], "top")[0])
        ids.append(line)
    # on the image: unrolled from behind, round the front, to behind again
    order = [(10 + i) % N for i in range(N)]
    P = np.array([[rows[r][c] for c in order] for r in range(len(rows))])
    v = [0.0]
    for r in range(1, len(rows)):
        v.append(v[-1] + float(np.median(np.linalg.norm(P[r] - P[r - 1], axis=1))))
    v = 1 - np.array(v) / v[-1]
    grid = [[ids[r][c] for c in order] for r in range(len(rows))]
    u = np.array([(run(P[7], True) + run(P[r], True)) / 2 for r in range(len(rows))])
    skip = {(r, c) for r in (h, h + 1, h + 2) for c in range(N) for k in (4, 5, 14, 15) if order[c] == k}
    vv = np.repeat(v[:, None], N + 1, 1)
    b.sheet(grid, u, vv, "top", closed=True, skip=skip)
    # the hem turns under
    lip = b.add([q * V(.90, 1, .90) + V(0, .012, 0) for q in rows[0]], [tidy(w_trunk(q)) for q in rows[0]], "hem")
    lip = [lip[c] for c in order]
    b.sheet([lip, grid[0]], [u[0], u[0]], [[.985] * (N + 1), [.965] * (N + 1)], "top", closed=True)
    return ids


def sleeve(b, ids):
    """The left sleeve grows out of its hole."""
    h = HOLE
    loop = [ids[h + r][c] for r, c in ((0, 5), (0, 6), (1, 6), (2, 6), (3, 6), (3, 5), (3, 4), (2, 4), (1, 4), (0, 4))]
    P0 = np.array([b.p[i] for i in loop])
    grid, pts = [loop], [P0]
    side, back = unit(V(1, 0, 0) - UP * UP[0]), V(0, 0, -1)
    first = P0 - S
    a0 = np.unwrap(np.arctan2(first @ back, -(first @ side)))
    even = np.arange(10) * 2 * math.pi / 10
    for i, t in enumerate(SLEEVE):
        bend = float(ease(t, .24, .38))
        ax = unit(UP * (1 - bend) + FO * bend)
        c = S + UP * t if t <= .31 else E + FO * (t - .31)
        sd = unit(V(1, 0, 0) - ax * ax[0])
        bk = np.cross(ax, sd)
        bk = bk if bk[2] < 0 else -bk
        k = float(ease(t, -.04, .085))                                  # evenly round the arm from the first ring: the hole's own spacing left one flat panel outside
        a = a0 * (1 - k) + even * k
        way = -np.cos(a)[:, None] * sd + np.sin(a)[:, None] * bk
        if t < .12:                                                    # leaning back towards the hole it left
            back_ = -.55 * (1 - k)
            if ARMPIT is not None:                                     # (the inside of the arm leans the other way, down out of the armpit)
                back_ = back_ + (.3 - back_) * ease(-(way @ sd), -.2, .7)[:, None]
            way = unit(way + ax * back_)
        q = ob.cast(f_arm, np.tile(c, (10, 1)), way, 0, .16)
        if ARMPIT is not None and t < .20:                             # the inside of the arm stays outside the trunk: no fold at the armpit
            for _ in range(5):
                d = f_trunk(q)
                q = q + ob.gradient(f_trunk, q) * np.maximum(ARMPIT - d, 0)[:, None]
        for _ in range(4 if t < .15 else 0):                           # the cap of the shoulder lies on the melted form, or it is painted as a hollow
            d = f_top(q)
            q = q - ob.gradient(f_top, q) * np.where((d < 0) & (d > -.013), d, 0)[:, None]
        u = .72 + .28 * float(ease(t, .02, .10)) if t < .10 else 1.0
        f = float(ease(t, .235, .385))
        w = {"upper_l": u * (1 - f), "fore_l": f, "collar_l": (1 - u) * .5, "chest": (1 - u) * .5}
        grid.append(b.add(q, [tidy(w)] * 10, "sleeve"))
        pts.append(q)
    # between the seam and the first ring, one more laid on the melted shoulder, so the cap of it is round
    q = (pts[0] + pts[1]) / 2
    for _ in range(4):
        if ARMPIT is None:
            q = q - ob.gradient(f_top, q) * f_top(q)[:, None]
        else:                                                          # only out on to it, never drawn back in under the arm
            q = q + ob.gradient(f_top, q) * np.maximum(-f_top(q), 0)[:, None]
    mix = [{k: (b.w[i].get(k, 0) + b.w[j].get(k, 0)) / 2 for k in {**b.w[i], **b.w[j]}} for i, j in zip(grid[0], grid[1])]
    grid.insert(1, b.add(q, [tidy(w) for w in mix], "sleeve"))
    pts.insert(1, q)
    ln = np.concatenate([[0], np.cumsum([np.median(np.linalg.norm(pts[i + 1] - pts[i], axis=1)) for i in range(len(pts) - 1)])])
    v = (ln / ln[-1]) * .96
    u = np.array([run(pts[min(3, 11)], True)] * len(pts))
    b.sheet(grid, u, np.repeat(v[:, None], 11, 1), "sleeve", closed=True)
    q = pts[-1]
    m = q.mean(0)
    # a cuff turns in under itself; a bare arm runs on into the hand
    if BARE:
        return grid[-1]
    lip = b.add(m + (q - m) * .80 - FO * .02, [{"fore_l": 1.0}] * 10, "cuff")
    b.sheet([grid[-1], lip], [u[0], u[0]], [[.965] * 11, [1.0] * 11], "sleeve", closed=True)


LEG = [-42, -14, 10, 34, 60, 90, 120, 146, 170, 194, 222, 270]        # about one leg: 0 in front, 90 outside, 270 inside


def w_low(p):
    x, y, z = p
    if y > .60:
        h = float(ease(y, .815, 1.0))
        m = 1 - (1 - float(ease(abs(x), .0, .05))) * float(ease(y, .745, .835))      # only the fork itself follows both legs
        s, o = ("_l", "_r") if x >= 0 else ("_r", "_l")
        t = 1 - max(h, .5 * (1 - m))
        return {"hips": 1 - t, "thigh" + s: t * (.5 + .5 * m), "thigh" + o: t * (.5 - .5 * m)}
    k = float(ease(y, KNEE[1] - .095, KNEE[1] + .105))
    return {"thigh_l": k, "shin_l": 1 - k}


def jeans(b):
    first_p, first_t = len(b.p), len(b.tris)
    pts, grid = [], []
    for y in SEAT:
        q = ob.cast(f_low, np.tile(V(0, y, -.006), (11, 1)), around(COLS), 0, .28)
        q[:, [0, 2]] *= 1 - .075 * float(ease(y, *TUCK))             # inside the jacket's hem
        pts.append(q)
        grid.append(b.add(q, [tidy(w_low(i)) for i in q], "jeans"))
    shared = {g[0] for g in grid} | {g[10] for g in grid}
    fork = b.add([V(0, .812, -.004)], [{"hips": .5, "thigh_l": .25, "thigh_r": .25}], "jeans")[0]
    shared.add(fork)
    u = np.array([run(q) for q in pts])
    v = np.array([(SEAT[0] - y) / (SEAT[0] - SEAT[-1]) for y in SEAT])
    b.sheet(grid, u, np.repeat(v[:, None], 11, 1), "seat")
    leg = [grid[-1] + [fork]]
    lp = [np.array([b.p[i] for i in leg[0]])]
    ys = [.795, .735, .668, .608, .560, .520, .482, .440, .370, .265, .160, .080, .028]
    for y in ys:
        c = V(HIP[0] + .003, y, .003 if y > .3 else .008)
        st = np.tile(c, (12, 1))
        f = f_leg if y < .70 else (lambda p: smin(f_leg(p), egg(p, *BUTTOCK), .05))
        q = ob.cast(f, st, around(LEG), 0, .14)
        q[:, 0] = np.maximum(q[:, 0], .0035)
        if y < .05:                                                    # the hem dips behind, over the heel
            q[:, 1] += np.clip(q[:, 2], -.05, .09) * .16
        lp.append(q)
        leg.append(b.add(q, [tidy(w_low(i)) for i in q], "jeans"))
    ln = np.concatenate([[0], np.cumsum([np.median(np.linalg.norm(lp[i + 1] - lp[i], axis=1)) for i in range(len(lp) - 1)])])
    v = ln / ln[-1] * .97
    u = np.array([run(lp[3], True)] * len(lp))
    # start the seam on the inside of the leg
    b.sheet([[g[11]] + g[:11] for g in leg], np.concatenate([np.zeros((len(lp), 1)), u[:, :11] + (1 - u[:, 11:12]), np.ones((len(lp), 1))], 1),
            np.repeat(v[:, None], 13, 1), "leg", closed=True)
    q = lp[-1]
    m = q.mean(0)
    lip = b.add(m + (q - m) * .86 + V(0, .03, 0), [{"shin_l": 1.0}] * 12, "cuff")
    b.sheet([leg[-1], lip], [u[0], u[0]], [[.975] * 13, [1.0] * 13], "leg", closed=True)
    boot(b)
    b.orient(first_t)
    b.mirror(first_p, first_t, shared)


def boot(b):
    rows = SHOE
    grid, pts = [], []
    x0 = HIP[0]
    for z, h, t, s in rows:
        z, h = z * BOOT[1] + BOOT[2], h * BOOT[0]
        bow = .012 * float(ease(z, .02, .16)) - .010 * float(ease(z, .13, .20))
        q = [V(x0 + bow + a * h, s + (t - s) * k, z) for a, k in ((-.86, 0), (.86, 0), (1.0, .28), (.86, .68), (.38, .97), (-.38, 1.0), (-.86, .68), (-1.0, .28))]
        pts.append(np.array(q))
        grid.append(b.add(q, [tidy({"shoe_l": 1 - .5 * float(ease(i[1], .085, .13)), "shin_l": .5 * float(ease(i[1], .085, .13))}) for i in q], "boot"))
    z = np.array([r[0] for r in rows]) * BOOT[1] + BOOT[2]
    v = np.repeat(((z - z[0]) / (z[-1] - z[0]))[:, None], 9, 1)
    u = np.array([[0, .22, .30, .42, .54, .68, .80, .92, 1.0]] * len(rows))
    b.sheet(grid, u, v * .98 + .01, "boot", closed=True)
    for g, k in ((grid[0], .01), (grid[-1], .99)):
        m = b.add([np.mean([b.p[i] for i in g], 0)], [{"shoe_l": 1.0}], "boot")[0]
        for i in range(8):
            b.tri([g[i], g[(i + 1) % 8], m], [(u[0][i], k), (u[0][i + 1], k), ((u[0][i] + u[0][i + 1]) / 2, k)], "boot")


def hand(b, wrist=None):
    """The left hand, hanging: palm in, fingers curled as they are at rest, each its own. wrist: the last ring of a bare arm, which it grows out of."""
    first_t, first_p = len(b.tris), len(b.p)
    B = R.turn["hand_l"]
    O = W + FO * .004
    put = lambda q: O + B @ (V(q[0], q[1] * (LONG if q[1] < 0 else 1), q[2]) * HAND)                                 # x out from the thigh, y up the arm, z towards the front
    palm, grid, turn = PALM, [], np.radians(np.arange(8) * 45)
    if wrist:
        q = (np.array([b.p[i] for i in wrist]) - O) @ B
        palm, grid, turn = PALM[1:], [list(wrist)], np.unwrap(np.arctan2(q[:, 0] / PALM[0][1], q[:, 2] / PALM[0][2]))
    around_ = len(turn)
    for y, tx, tz, ox, oz in palm:
        q = [put((ox + tx * math.sin(a) * (1 if abs(math.sin(a)) > .8 else 1.15), y - .010 * (oz * 0 + math.cos(a) < -.5), oz + tz * math.cos(a))) for a in turn]
        f = float(ease(-y, -.02, .03))
        grid.append(b.add(q, [tidy({"hand_l": .4 + .6 * f, "fore_l": .6 - .6 * f})] * around_, "hand"))
    v = np.array([0, .14, .30, .46, .54])                              # (the wrist starts well up inside the cuff: no gap there in the far model)
    u = np.array([np.arange(around_ + 1) / around_] * 5)
    b.sheet(grid, u, np.repeat(v[:, None], around_ + 1, 1), "hand", closed=True)
    m = b.add([np.mean([b.p[i] for i in grid[-1]], 0)], [{"hand_l": 1.0}], "hand")[0]
    for i in range(around_):
        b.tri([grid[-1][i], grid[-1][(i + 1) % around_], m], [(i / around_, .54), ((i + 1) / around_, .54), ((i + .5) / around_, .56)], "hand")

    def rings(base, way, bends, lengths, radii, col):
        """A finger: from base, along way, bending towards the palm at each joint. The four corners round each joint."""
        p, d = V(*base), unit(V(*way))
        rows = [(p.copy(), d.copy(), radii[0])]
        for a, ln, r in zip(bends, lengths, radii[1:]):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            axis = unit(V(*col))
            d = d * c + np.cross(axis, d) * s + axis * (axis @ d) * (1 - c)
            p = p + d * ln
            rows.append((p.copy(), d.copy(), r))
        out = []
        for q, dd, r in rows:
            e1 = unit(V(*col) - dd * (V(*col) @ dd))
            e2 = np.cross(dd, e1)
            out.append([put(q + e1 * r * cx + e2 * r * cy) for cx, cy in ((-.95, -.8), (.95, -.8), (.95, .8), (-.95, .8))])
        return out

    b.closed = {k: {} for k in HOLDS}                                  # a hold -> where the fingers' points are in it (the right hand's are added by twins())

    def finger(base, way, bends, lengths, radii, col, uv0, uv1, closed):
        """One finger as it hangs, and where it goes in each hold (closed: a hold -> its own way, bends and axis)."""
        g = [b.add(ring, [{"hand_l": 1.0}] * 4, "hand") for ring in rings(base, way, bends, lengths, radii, col)]
        for k, (way2, bends2, col2) in closed.items():
            for ids, ring in zip(g, rings(base, way2, bends2, lengths, radii, col2)):
                b.closed[k].update(zip(ids, ring))
        vv = np.linspace(0, 1, len(g))
        uu = uv0[0] + (uv1[0] - uv0[0]) * np.arange(5) / 4
        b.sheet(g, [uu] * len(g), [[uv0[1] + (uv1[1] - uv0[1]) * k] * 5 for k in vv], "hand", closed=True)
        t = g[-1]
        for tr in ((0, 1, 2), (0, 2, 3)):
            b.tri([t[i] for i in tr], [(uu[i], uv1[1]) for i in tr], "hand")
    for i, (z, ln, r, lean) in enumerate(FINGERS):
        k = i * 4.0
        finger((-.002, -.090 - (.004 if i in (1, 2) else 0), z), (0, -1, lean), (-24 - k, -36 - k, -28), (ln * .44, ln * .32, ln * .24), (r * TIP[0], r, r * TIP[2], r * TIP[3]),
               (0, 0, 1), (i / 5, .58), (i / 5 + .19, 1.0), {n: ((0, -1, lean * .5), h["first" if i == 0 and "first" in h else "fingers"], (0, 0, 1)) for n, h in HOLDS.items()})
    finger(THUMB[0], (-.34, -.80, .46), (-4, -8, -10), THUMB[1], THUMB[2], (.62, 0, .55), (.80, .58), (.99, 1.0), {n: h["thumb"] for n, h in HOLDS.items()})
    b.holds = {n: [round(float(x), 4) for x in B.T @ (put(h["at"]) - W)] for n, h in HOLDS.items()}
    return first_p, first_t


def twins(b, twin):
    """The left hand's holds, for the right hand."""
    b.twin = twin
    for at in b.closed.values():
        at.update({twin[i]: p * V(-1, 1, 1) for i, p in list(at.items())})


FACE_C = [0, 7.5, 14, 23, 33, 45, 60, 80, 104, 130, 156, 180]
FACE_Y = [-.105, -.070, -.038, -.010, .006, .018, .030, .0415, .0475, .0530, .0590, .0690, .0785, .0880, .1020, .1110, .1180, .1255, .1370, .1560, .1800, .2020, .2200]


def face(b):
    first_t = len(b.tris)
    ring = FACE_C + [360 - a for a in FACE_C[-2:0:-1]]
    n = len(ring)
    pts, grid = [], []
    for y in FACE_Y:
        k = 1 - float(ease(y, -.03, .02))
        c = J + V(0, y, -.008 * (1 - k) - .034 * k)
        q = ob.cast(f_face, np.tile(c, (n, 1)), around(ring), 0, .16)
        pts.append(q)
        w = []
        for i in q:
            h = float(ease(i[1] - J[1], -.060, -.004 if i[2] > J[2] else .015))
            ne = float(ease(i[1] - J[1], -.125, -.06))
            w.append(tidy({"head": h, "neck": (1 - h) * (.35 + .65 * ne), "chest": (1 - h) * .65 * (1 - ne)}))
        grid.append(b.add(q, w, "face"))
    crown = b.add([J + V(0, .235, -.02)], [{"head": 1.0}], "face")[0]
    order = [(n // 2 + i) % n for i in range(n)]
    g = [[r[c] for c in order] for r in grid]
    a = np.array([ring[c] - 360 if ring[c] > 180 else ring[c] for c in order] + [180], float)
    a[0] = -180
    across = np.sign(a) * (np.abs(a) / 180) ** .62 * .5 + .5              # the front of the face gets the most of the image
    y = np.array(FACE_Y)
    vy = 1 - (y - y[0]) / (.232 - y[0])
    b.sheet(g, [across] * len(g), np.repeat(vy[:, None], n + 1, 1), "face", closed=True)
    for i in range(n):
        b.tri([g[-1][i], g[-1][(i + 1) % n], crown], [(across[i], vy[-1]), (across[i + 1], vy[-1]), ((across[i] + across[i + 1]) / 2, .005)], "face")
    b.orient(first_t)


# The edge of the hair: height about the head joint, degrees from the front on her left and on her right.
EDGE = ob.Table([(-.10, 60, 58), (-.045, 56, 52), (-.02, 60, 55), (.03, 67, 60), (.08, 69, 62), (.12, 64, 58), (.15, 53, 50), (.175, 34, 41), (.192, 12, 26), (.203, 0, 0.0), (.26, 0, 0)])
PART = .022                                                              # her parting is a little to her left


def hair(b):
    first_t = len(b.tris)
    ys = [.2435, .230, .210, .187, .160, .128, .092, .058, .032, .012, -.004]
    n = 23                                                               # columns, edge to edge, round the back
    grid, pts = [], []
    for r, y in enumerate(ys):
        l, m = EDGE.at(y)
        a = l + (360 - m - l) * (np.arange(n) / (n - 1))
        q = ob.cast(f_hair, np.tile(J + V(0, y, -.012), (n, 1)), around(a), 0, .2)
        c = J + V(0, y, -.012)
        wave = 1 + .022 * np.sin(np.arange(n) * 2.4 + y * 16) * float(ease(-y, -.17, .02)) + .010 * np.sin(np.arange(n) * 4.1 + 1) + .05 * float(ease(-y, -.07, .0))
        q = c + (q - c) * np.where(y > .21, 1.0, wave)[..., None] if np.ndim(wave) else q
        if y > .15:                                                      # lifts either side of the parting, over the crown
            lift = np.exp(-((q[:, 0] - PART) / .009) ** 2) * (q[:, 2] > J[2] - .105)
            q[:, 1] -= .0015 * lift
        if y < .21:                                                # thin at its edge: it lies on the forehead and temples
            s = ob.cast(f_face, np.tile(c, (n, 1)), around(a), 0, .16)
            s = c + (s - c) * 1.03
            k = np.zeros(n)
            k[[0, -1]], k[[1, -2]] = (.55, .22) if y > .05 else (.20, .08)
            q = q * (1 - k[:, None]) + s * k[:, None]
        if r >= len(ys) - 2:                                             # ends of different lengths, turning in
            q[:, 1] -= .026 * np.clip(np.cos(np.radians(a)) + .15, 0, 1) * (1 if r == len(ys) - 1 else .45)      # longer in front
            q[:, 1] += (.0045 * np.sin(np.arange(n) * .93 + .4) + .0025 * np.sin(np.arange(n) * 1.7 + 1) + .010 * np.cos(np.radians(a)) ** 2 * (np.cos(np.radians(a)) < 0)) * (1 if r == len(ys) - 1 else .4)
            q[:, [0, 2]] = c[[0, 2]] + (q[:, [0, 2]] - c[[0, 2]]) * (.88 if r == len(ys) - 1 else .95)      # and the ends turn in
            under = ob.cast(f_face, np.stack([np.zeros(n), q[:, 1], np.full(n, J[2] - .024)], 1), around(a), 0, .16)      # but stay outside the neck
            mid = V(0, J[2] - .024)
            dq, du = np.linalg.norm(q[:, [0, 2]] - mid, axis=1), np.linalg.norm(under[:, [0, 2]] - mid, axis=1) + .009
            q[:, [0, 2]] = mid + (q[:, [0, 2]] - mid) * np.maximum(1, du / np.maximum(dq, 1e-6))[:, None]
        pts.append(q)
        w = [tidy({"head": 1 - .45 * float(ease(-(i[1] - J[1]), -.02, .05)), "neck": .25 * float(ease(-(i[1] - J[1]), -.02, .05)), "chest": .20 * float(ease(-(i[1] - J[1]), -.02, .05))}) for i in q]
        grid.append(b.add(q, w, "hair"))
    u = np.array([np.arange(n) / (n - 1)] * len(ys))
    v = np.array([(ys[0] - y) / (ys[0] - ys[-1]) for y in ys]) ** .85 * .9 + .02
    b.sheet(grid, u, np.repeat(v[:, None], n, 1), "hair")
    top_ = b.add([J + V(0, .249, -.02)], [{"head": 1.0}], "hair")[0]
    for i in range(n - 1):
        b.tri([grid[0][i], grid[0][i + 1], top_], [(u[0][i], v[0]), (u[0][i + 1], v[0]), ((u[0][i] + u[0][i + 1]) / 2, 0.0)], "hair")
    # its edge and ends close on to the head and the neck: no daylight under it, from the side or behind
    rim = [g[0] for g in grid[3:]] + grid[-1][1:-1] + [g[-1] for g in grid[3:]][::-1]
    P = np.array([b.p[i] for i in rim])
    k = len(grid) - 3
    under = np.ones(len(P), bool)
    under[:k] = under[-k:] = False
    # under the hair the skin is cut away as hidden down to 2 cm below the head joint, so the ends land lower than that
    c = np.stack([np.zeros(len(P)), np.where(under, np.minimum(P[:, 1] - .004, J[1] - .034), np.minimum(P[:, 1], J[1] + .19)), np.full(len(P), J[2] - .024)], 1)
    way = P - c
    way[:, 1] = 0
    inn = ob.cast(f_face, c, way, 0, .16) - unit(way) * .004
    li = b.add(inn, [b.w[i] for i in rim], "hair")
    uu = np.linspace(0, 1, len(rim))
    b.sheet([rim, li], [uu, uu], [[.94] * len(rim), [.995] * len(rim)], "hair")
    b.orient(first_t)


def short_hair(b, edge_a, edge_y, steps=(0, .09, .23, .44, .72, 1.0), crown=(.2435, .2495), flat=.08):
    """Short hair with ears: from the crown out to an edge: edge_a degrees round from the front, edge_y how high it ends there."""
    first_t = len(b.tris)
    ang = edge_a + [360 - a for a in edge_a[-2:0:-1]]
    low = edge_y + edge_y[-2:0:-1]
    n = len(ang)
    order = [(n // 2 + i) % n for i in range(n)]                          # the seam behind
    ang, low = np.array(ang, float)[order], np.array(low)[order]
    grid = []
    for r, s in enumerate(steps):
        y = crown[0] - (crown[0] - low) * s
        c = J + np.stack([np.zeros(n), y, np.full(n, -.012)], 1)
        way = around(ang)
        q = ob.cast(lambda p: trunk(p - J, HAIR), c, way, 0, .2)
        skin = ob.cast(f_face, c, way, 0, .2)
        k = {len(steps) - 1: 1.0, len(steps) - 2: flat}.get(r, 0)
        q = q * (1 - k) + (skin - way * .0015) * k
        grid.append(b.add(q, [tidy({"head": 1 - .3 * float(ease(-(i[1] - J[1]), -.05, .0)), "neck": .3 * float(ease(-(i[1] - J[1]), -.05, .0))}) for i in q], "hair"))
    u = np.arange(n + 1) / n
    b.sheet(grid, [u] * len(grid), [[.03 + .92 * s] * (n + 1) for s in steps], "hair", closed=True)
    top_ = b.add([J + V(0, crown[1], -.016)], [{"head": 1.0}], "hair")[0]
    for i in range(n):
        b.tri([grid[0][i], grid[0][(i + 1) % n], top_], [(u[i], .03), (u[i + 1], .03), ((u[i] + u[i + 1]) / 2, 0)], "hair")
    b.orient(first_t)
    ears(b)


def ears(b):
    """A pair, on an island of their own."""
    b.islands["ear"] = (290, 402, 100, 44)
    p0, t0 = len(b.p), len(b.tris)
    c = J + V(0, .110, -.020)
    foot, rim = [], []
    for a in np.arange(9) * 40:
        s, k = math.sin(math.radians(a)), math.cos(math.radians(a))           # 0 up, 90 behind
        y, z = k * .032 * (1.0 if k > 0 else .95), -s * (.019 if s > 0 else .012) * (1 + .25 * k) - k * .006
        o = c + V(0, y, z)
        h = ob.cast(f_face, o * V(0, 1, 1), V(1, 0, 0), 0, .2)
        foot.append(o * V(0, 1, 1) + V(h[0] - .004, 0, 0) + V(0, -y * .18, -(z) * .25))
        rim.append(o * V(0, 1, 1) + V(h[0] + .006 + .013 * max(s, 0) + .004 * max(k, 0), 0, 0))
    w = [{"head": 1.0}]
    f, r = b.add(foot, w * 9, "ear"), b.add(rim, w * 9, "ear")
    m = b.add([np.mean(rim, 0) + V(-.007, 0, .003)], w, "ear")[0]
    u = np.arange(10) / 9
    b.sheet([f, r], [u, u], [[.0] * 10, [.45] * 10], "ear", closed=True)
    for i in range(9):
        b.tri([r[i], r[(i + 1) % 9], m], [(u[i], .45), (u[i + 1], .45), ((u[i] + u[i + 1]) / 2, 1.0)], "ear")
    b.orient(t0)
    b.mirror(p0, t0)


def build():
    b = ob.Body(SIZE, SIZE)
    b.island("top", 4, 4, 296, 206)
    b.island("face", 308, 4, 200, 206)
    b.island("leg", 4, 218, 158, 290)
    b.island("sleeve", 170, 218, 96, 178)
    b.island("hair", 274, 218, 116, 178)
    b.island("seat", 398, 218, 110, 66)
    b.island("boot", 398, 292, 110, 104)
    b.island("hand", 170, 404, 110, 104)
    b.island("bag", 288, 452, 220, 56)
    t0 = len(b.tris)
    ids = top(b)
    b.orient(t0)
    p1, t1 = len(b.p), len(b.tris)
    wrist = sleeve(b, ids)
    if BARE:
        hand(b, wrist)
    b.orient(t1)
    # the right sleeve: the left one's mirror, sewn to the right hole
    twin = b.mirror(p1, t1)
    if BARE:
        twins(b, twin)
    loop = {ids[r][c]: ids[r][20 - c] for r in range(HOLE, HOLE + 4) for c in (4, 5, 6) if ids[r][c] is not None}
    for j in range(t1, len(b.tris)):
        if any(i in loop for i in b.tris[j]) and b.p[max(b.tris[j])][0] < 0:
            b.tris[j] = tuple(loop.get(i, i) for i in b.tris[j])
    jeans(b)
    if not BARE:
        p2, t2 = hand(b)
        b.orient(t2)
        twins(b, b.mirror(p2, t2))
    face(b)
    hair(b)
    return b


far_keep = None                                                       # points -> 0 to 1: where the far model must not lose its shape (None: nowhere more than elsewhere)


HOLD = (.85, .85)                                                    # how hard the far model holds the ends of fingers and toes


def keep_ends(P):
    """Fingers that end blunt and a round toe, past 15 m: 0 to 1 a point."""
    q = sides(P)
    down = (q - W) @ FO
    tips = (np.linalg.norm(q - W, axis=1) < .24) * (q[:, 0] > .16) * (down > .055)
    toes = (P[:, 1] < .10) * band(P[:, 2], .115, .30, .02)
    return np.maximum(HOLD[0] * tips, HOLD[1] * toes)


far_keep = keep_ends


def keep_shape(P, edge_a, edge_y, hem_from, hem_to):
    """Past 15 m the jaw, the collar, the ears, the edge of short hair and the hem are what is left of someone: 0 to 1, how hard the far model holds each point."""
    h = P - J
    jaw = np.exp(-((h[:, 1] - .025) / .035) ** 2) * (h[:, 2] > -.045)
    collar = band(P[:, 1], 1.375, 1.54, .02) * (np.abs(P[:, 0]) < .115) * np.where(P[:, 2] > -.02, 1, .75)
    cap = np.exp(-(np.linalg.norm(sides(P) - S - V(.01, 0, 0), axis=1) / .075) ** 2)                 # and the round of the shoulder
    a = np.degrees(np.arctan2(np.abs(h[:, 0]), h[:, 2] + .012))
    edge = np.exp(-((h[:, 1] - np.interp(a, edge_a, edge_y)) / .012) ** 2)                            # where the hair ends
    ear = (np.abs(h[:, 0]) > .074) * band(h[:, 1], .070, .145, .01) * band(h[:, 2], -.060, .010, .01)
    nose = (np.abs(h[:, 0]) < .020) * band(h[:, 1], .072, .135, .01) * (h[:, 2] > .06)
    hem = band(P[:, 1], hem_from, hem_to, .02) * (np.abs(P[:, 0]) < .20)                                    # and where what hangs lies over the trousers
    return np.clip(np.max([keep_ends(P), .65 * jaw, .65 * collar, .55 * cap, .60 * edge, .75 * ear, .25 * (h[:, 1] > .15), .75 * nose, .50 * hem], 0), 0, 1)


def hidden(isle, q):
    """What nothing can see: scalp under the hair, jeans under the jacket, the boot's shaft up inside the leg."""
    if isle == "boot":
        return q[:, 1].min() > .070 and bool((f_leg(sides(q)) < -.004).all())
    if isle == "face":
        h = q - J
        a = np.degrees(np.arctan2(np.abs(h[:, 0]), h[:, 2] + .012))
        return bool((f_hair(q) < -.004).all() and h[:, 1].min() > -.02 and (a > EDGE.at(h[:, 1])[0] + 16).all()) or q[:, 1].max() < J[1] - .100
    if isle == "seat":
        return q[:, 1].min() > HEM + .025
    return False


# ------------------------------------------------------------------ the paint
SKIN, SKIN_DARK, BLUSH = "#cc9773", "#9a6249", "#c4705f"
HAIR_C, HAIR_LIGHT = "#33201a", "#80563a"
CLOTH, CLOTH_DARK, THREAD = "#a87642", "#74502c", "#d0a878"
TEE, DENIM, DENIM_LIGHT, DENIM_DARK, GOLD = "#e6dfcc", "#3f5a86", "#7f9bbf", "#273a5c", "#b98b4c"
LEATHER, SOLE, WELT, TOE = "#4b2e1f", "#1c1512", "#8a6a4a", "#7a5236"
SCALP = .198                                                          # the height on the head where its hair begins in front
SHADE = .36                                                           # the most a sleeve or a hem is darkened
BARE = False                                                          # whether the arms are bare below a short sleeve
NAIL = "#e3b7a2"
NAPE = 0.0                                                            # behind the ears the scalp is hair-coloured down to here
FACE = dict(blush=1.0, lash=.95, lash_wide=.0011, open=.0060, shut=.0036, brow=[(-.0215, .1368), (-.0120, .1398), (.0010, .1418), (.0125, .1405), (.0215, .1362)],
            brow_wide=[.0046, .0044, .0012], brow_colour="#33201a", iris=("#2e1d12", "#6a4a2a", "#8c6a3a"), lips=("#a2554f", "#b4665c", "#d79486"), lip=(.0052, .0082, .92),
            stubble=0.0, stubble_colour="#4a3a34", lines=0.0,
            under="#9a6a5c", light="#e2b592", bridge="#e6bc9a", crease="#7a4c3c", lid="#d9a583", rim="#5a3a2e", nostril="#4f2a20")            # what differs from one painted face to the next


def f_all(p):
    return np.minimum(np.minimum(f_top(p), f_low(p)), np.minimum(f_face(p), f_hair(p)))


def in_chunks(f, *a, n=150000):
    return np.concatenate([f(*[q[i:i + n] for q in a]) for i in range(0, len(a[0]), n)])


def occlusion(P, N):
    def one(p, n):
        a = np.zeros(len(p))
        own = np.clip(f_all(p), -.012, 0)                              # a flat triangle lies a little inside the round form: that is no shade
        for d, w in ((.010, 1.0), (.025, .9), (.055, .7), (.11, .45)):
            a += w * np.clip((d - f_all(p + n * d) + own) / d, 0, 1)
        return a / 3.05
    return in_chunks(one, P, N)


def trunk_pt(deg, y, f=None):
    return ob.cast(f or f_top, V(0, y, -.004), around(deg), 0, .3)


def leg_pt(deg, y):
    return ob.cast(f_low, V(HIP[0] + .003, y, .004), around(deg), 0, .16)


def arm_pt(t, deg):
    """t metres down the arm from the shoulder; deg 0 in front, 90 outside, 180 behind."""
    ax, c = (UP, S + UP * t) if t <= .31 else (FO, E + FO * (t - .31))
    sd = unit(V(1, 0, 0) - ax * ax[0])
    bk = np.cross(ax, sd)
    bk = bk if bk[2] < 0 else -bk
    a = math.radians(deg)
    return ob.cast(f_arm, c, sd * math.sin(a) - bk * math.cos(a), 0, .1)


def jacket_creases():
    c = []
    L = lambda *pts: [p for p in pts]
    for y0, a0, a1, d in ((1.118, 38, 96, .9), (1.092, 62, 118, 1.0), (1.150, 72, 122, .7), (1.066, 30, 78, .6)):      # the waist, pulled in
        c.append(([trunk_pt(a, y0 + .012 * math.sin((a - a0) / (a1 - a0) * math.pi)) for a in np.linspace(a0, a1, 6)], .011, .010 * d))
    for a0, y0, a1, y1, d in ((58, 1.325, 28, 1.262, 1.0), (66, 1.300, 40, 1.215, .8), (74, 1.345, 60, 1.252, .6)):     # from the armpit over the chest
        c.append(([trunk_pt(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 5)], .012, .009 * d))
    for a0, y0, a1, y1, d in ((118, 1.335, 150, 1.262, 1.0), (112, 1.30, 138, 1.20, .8), (160, 1.36, 172, 1.20, .5)):   # and over the back
        c.append(([trunk_pt(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 5)], .013, .009 * d))
    c.append(([trunk_pt(a, 1.190 - .0003 * (a - 20)) for a in (14, 26, 40, 52)], .012, .007))                           # under the bust
    c.append(([trunk_pt(a, 1.036 + .008 * math.sin(a / 25)) for a in (120, 138, 156, 172)], .012, .008))                 # above the hem behind
    for t, a0, a1, d in ((.285, -60, 60, 1.0), (.312, -75, 50, 1.1), (.338, -50, 65, .9), (.262, -30, 70, .6)):         # inside the elbow
        c.append(([arm_pt(t + .006 * math.sin(a / 30), a) for a in np.linspace(a0, a1, 5)], .009, .009 * d))
    for t0, a0, t1, a1, d in ((.12, 70, .22, 140, .7), (.10, 20, .22, -40, .7), (.38, 110, .49, 170, .7), (.40, 20, .50, 80, .6)):
        c.append(([arm_pt(t0 + (t1 - t0) * k, a0 + (a1 - a0) * k) for k in np.linspace(0, 1, 5)], .011, .007 * d))      # along the sleeve
    return c


def jeans_creases():
    c = []
    for a0, y0, a1, y1, d in ((8, .815, 58, .872, 1.0), (10, .790, 66, .832, .9), (14, .762, 70, .786, .7), (20, .735, 62, .742, .45)):     # from the fork
        c.append(([trunk_pt(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k + .006 * math.sin(k * math.pi), f_low) for k in np.linspace(0, 1, 6)], .010, .009 * d))
    for y0, d in ((.545, 1.0), (.520, 1.1), (.493, .9), (.468, .6)):                                                                      # behind the knee
        c.append(([leg_pt(a, y0 + .006 * math.cos(math.radians(a - 180) * 2)) for a in (118, 150, 180, 210, 242)], .009, .009 * d))
    for y0, a0, a1, d in ((.560, -40, 50, .5), (.470, -50, 40, .6)):                                                                      # above and below the kneecap
        c.append(([leg_pt(a, y0) for a in np.linspace(a0, a1, 4)], .012, .007 * d))
    for y0, a0, a1, d in ((.165, -70, 80, .9), (.125, 20, 190, 1.0), (.092, -90, 60, .9), (.205, 130, 280, .6)):                           # stacked over the boot
        c.append(([leg_pt(a, y0 + .010 * math.sin(math.radians(a) * 1.5)) for a in np.linspace(a0, a1, 6)], .010, .009 * d))
    c.append(([trunk_pt(a, .790 - .016 * math.sin((a - 104) / 72 * math.pi), f_low) for a in (104, 122, 140, 158, 176)], .012, .010))     # under the seat
    c.append(([leg_pt(a, .70 - .0007 * (a - 20)) for a in (-20, 10, 40, 70)], .014, .005))
    return c


def lines(P, pts, width, soft=.0015):
    """How much of a line drawn in space covers each point."""
    pts = np.array(pts, float)
    best = np.full(len(P), 9.0)
    near = np.flatnonzero(((P > pts.min(0) - width - .01) & (P < pts.max(0) + width + .01)).all(1))
    q = P[near]
    for a, b in zip(pts, pts[1:]):
        v = b - a
        t = np.clip((q - a) @ v / max(v @ v, 1e-12), 0, 1)
        best[near] = np.minimum(best[near], np.linalg.norm(q - a - t[:, None] * v, axis=1))
    return np.clip(.5 - (best - width / 2) / soft, 0, 1)


def band(v, a, b, soft=.002):
    return np.clip((v - a) / soft + .5, 0, 1) * np.clip((b - v) / soft + .5, 0, 1)


def paint_cloth(c, P, N, isle, iu, iv):
    """Jacket, tee and the skin in its neckline."""
    x, y, z = P.T
    ax = np.abs(x)
    c.times(1 + .05 * ob.noise(P, .012, 3) + .035 * ob.noise(P, .0035, 4))                 # brushed cotton
    if isle == "top":
        front = z > .0
        # the opening: zipped to the chest, a tee in the V, skin above the tee's neckline
        half = np.clip((y - 1.262) * .40, 0, .068)
        vee = front & (y > 1.262) & (ax < half + .012)
        inside = np.clip((half - ax) / .0015 + .5, 0, 1) * front * (y > 1.262)
        c.lay(inside, TEE)
        c.times(1 - .30 * inside * np.clip(1 - (half - ax) / .014, 0, 1))                    # the jacket's shadow on it
        neck = 1.405 + 7.5 * x * x
        skin = inside * np.clip((y - neck) / .0015 + .5, 0, 1)
        c.lay(skin, SKIN)
        c.lay(skin * band(y, neck - .001, neck + .0045, .0015), SKIN_DARK, .35)              # the tee's shadow on her
        c.lay(inside * band(y, neck - .0065, neck, .0012), "#cfc7b2")                        # its bound edge
        for sgn in (1, -1):
            c.lay(skin * lines(P * V(sgn, 1, 1), [V(.016, 1.452, .05), V(.05, 1.462, .04), V(.088, 1.472, .02)], .006, .008) * (y > neck + .01), SKIN_DARK, .16)
        ring = np.sqrt(x * x + (z + .024) ** 2 + (y - 1.50) ** 2) * 1.06                   # out from the foot of the neck
        point = .040 * np.clip((y - 1.375) / .06, 0, 1)                                      # the collar's points, down the opening
        lapel = front * (y > 1.375) * band(ax - half, 0, point, .0012)
        round_ = np.clip((.104 - ring) / .0015 + .5, 0, 1) * (y > 1.40) * (1 - inside)
        coll = np.clip(lapel + round_, 0, 1)
        c.times(1 + .09 * coll)
        rim = front * (y > 1.375) * band(ax - half, point - .0016, point + .0016, .001) + band(ring, .1025, .1055, .001) * (y > 1.40) * (1 - np.clip(lapel, 0, 1))
        c.lay(np.clip(rim, 0, 1) * (1 - inside), CLOTH_DARK, .75)
        c.lay(coll * (front * band(ax - half, point - .0075, point - .0058, .0008) + band(ring, .0950, .0968, .0008) * (1 - front * (ax < half + point))), THREAD, .45)
        c.times(1 - .22 * (1 - coll) * (1 - inside) * np.clip(front * (y > 1.375) * band(ax - half, point, point + .010, .004) + band(ring, .1055, .118, .005) * (y > 1.40), 0, 1))   # its shadow on the jacket
        edge = front * (y > 1.262) * (y < 1.375) * band(ax - half, 0, .013, .0012)
        c.lay(edge, CLOTH_DARK, .28)                                                        # the facing, turned back
        c.lay(front * (y > 1.262) * (y < 1.375) * band(ax - half, .0105, .0125, .0008), THREAD, .5)
        zip_ = front * (y <= 1.266) * (y > HEM + .002)
        c.lay(zip_ * band(ax, -1, .0042, .001), "#5c4a38")
        c.lay(zip_ * band(ax, -1, .0016, .0008) * (np.sin(y * 2600) > -.2), "#b9ab94")
        c.lay(zip_ * band(ax, .0100, .0118, .0008), THREAD, .5)
        c.lay(front * oval(x, y, 0, 1.256, .0055, .011, .4), "#b9ab94")
        c.lay(front * oval(x, y, 0, 1.250, .0028, .006, .4), "#5c4a38")
        # chest pockets: a pointed flap and a button
        px = ax - .083
        flap_low = 1.318 - .010 * (1 - np.abs(px) / .034)
        flap = front * band(px, -.034, .034, .0012) * np.clip((y - flap_low) / .0012 + .5, 0, 1) * np.clip((1.352 - y) / .0012 + .5, 0, 1)
        rim = flap * (1 - band(px, -.031, .031, .0012) * np.clip((y - flap_low - .003) / .0012 + .5, 0, 1) * np.clip((1.349 - y) / .0012 + .5, 0, 1))
        c.times(1 + .05 * flap)
        c.lay(rim, THREAD, .55)
        c.times(1 - .22 * front * band(px, -.034, .034, .002) * band(y, flap_low - .006, flap_low, .003))
        c.lay(front * oval(px, y, 0, 1.318, .0052, .0052, .35), "#4a3524")
        c.lay(front * oval(px, y, -.001, 1.3192, .002, .002, .6), "#9c7c58")
        c.lay(front * (band(np.abs(px), .0300, .0314, .0008) * band(y, 1.240, flap_low, .001) + band(px, -.031, .031, .001) * band(y, 1.2395, 1.241, .0008)), THREAD, .4)
        # side pockets: slanted welts
        for sgn in (1, -1):
            w = lines(P * V(sgn, 1, 1), [trunk_pt(46, 1.125), trunk_pt(60, 1.036)], .008, .0012) * front
            c.lay(w, CLOTH_DARK, .75)
            c.lay(lines(P * V(sgn, 1, 1), [trunk_pt(46, 1.125), trunk_pt(60, 1.036)], .0125, .001) * front * (1 - w), THREAD, .4)
        # seams: sides, shoulders, the yoke behind, the centre of the back
        side = band(z + .006, -.0016, .0016, .001) * (ax > .09) * (y < 1.30)
        yoke = (z < -.02) * band(y - .02 * np.cos(np.clip(ax / .16, 0, 1) * 1.5), 1.358, 1.361, .001)
        spine_ = (z < -.02) * band(ax, -1, .0014, .001) * (y < 1.378)
        top_ = (y > 1.43) * band(z + .016, -.0015, .0015, .001) * (ax > .05)
        for m in (side, yoke, spine_, top_):
            c.lay(m, CLOTH_DARK, .6)
        c.lay((z < -.02) * band(y - .02 * np.cos(np.clip(ax / .16, 0, 1) * 1.5), 1.3535, 1.3548, .0008), THREAD, .45)
        # the hem band, ribbed
        hem = np.clip((HEM + .046 - y) / .0015 + .5, 0, 1)
        ang = np.arctan2(x, z + .004)
        c.lay(hem, CLOTH_DARK, .32)
        c.times(1 + .10 * hem * np.sin(ang * 150))
        c.times(1 - .25 * band(y, HEM + .044, HEM + .050, .002))
    elif isle == "sleeve":
        cuff = np.clip((iv - .868) / .004 + .5, 0, 1) * (iv < .962)
        c.lay(cuff, CLOTH_DARK, .32)
        c.times(1 + .10 * cuff * np.sin(iu * 2 * math.pi * 26))
        c.times(1 - .25 * band(iv, .858, .870, .004))
        c.lay(band(iu, .0, .008, .003) + band(iu, .992, 1.0, .003), CLOTH_DARK, .5)         # the seam under the arm
        c.lay(band(iv, .0, .012, .004), CLOTH_DARK, .45)                                    # where it is sewn in
        c.lay(band(iv, .018, .024, .002), THREAD, .4)
        c.lay((iv > .962), "#2a1c12")                                                        # inside the cuff
    return c


def paint_denim(c, P, N, isle, iu, iv):
    x, y, z = P.T
    ax = np.abs(x)
    lx = ax - HIP[0]                                                                         # across one leg
    c.times(1 + .06 * ob.noise(P * V(1, .35, 1), .0045, 7) + .05 * ob.noise(P, .025, 8))     # the weave, and wear
    front = np.clip(N[:, 2] * 2.5, 0, 1)
    thigh = front * band(y, .56, .80, .08) * np.clip(1 - np.abs(lx - .006) / .07, 0, 1)
    c.lay(thigh * (.75 + .25 * ob.noise(P, .03, 9)), DENIM_LIGHT, .42)                       # faded on the thighs
    c.lay(front * oval(lx, y, .004, KNEE[1] + .012, .046, .060, 1.0), DENIM_LIGHT, .40)      # and the knees
    c.lay(np.clip(-N[:, 2] * 2.5, 0, 1) * oval(lx, y, 0, .86, .07, .07, 1.2), DENIM_LIGHT, .30)      # and the seat
    c.lay(band(y, -1, .16, .08), DENIM_DARK, .30)                                            # darker towards the hem
    c.lay(np.clip((.03 - lx) / .03, 0, 1) * (y < .80) * (y > .3) * (np.abs(z) < .05), DENIM_DARK, .25)
    # seams: outside, inside, and the hem
    out = band(z - .002, -.0016, .0016, .001) * (lx > .03) * (y < .93)
    inn = band(z - .004, -.0016, .0016, .001) * (lx < -.02) * (y < .80)
    c.lay(out + inn, DENIM_DARK, .7)
    c.lay(band(np.abs(z - .002), .0042, .0056, .0008) * (lx > .03) * (y < .93) * (np.sin(y * 1400) > -.5), GOLD, .55)
    if isle == "leg":
        c.lay(band(iv, .935, .945, .002), DENIM_DARK, .6)
        c.lay(band(iv, .928, .9335, .001) * (np.sin(iu * 2 * math.pi * 70) > -.5), GOLD, .6)
        c.lay(band(iv, .945, .975, .003), DENIM_LIGHT, .25)
        c.lay(iv > .975, "#1a2233")
    # the middle seam, the fly, the front pockets
    c.lay(band(ax, -1, .0014, .001) * (y > .80), DENIM_DARK, .7)
    fr = z > .02
    fly = lines(np.stack([ax * (x > 0), y, np.zeros_like(y)], 1), curve(V(.024, 1.0, 0), V(.024, .90, 0), V(.020, .872, 0), V(.004, .856, 0)), .0014, .0008) * fr * (x > 0)
    c.lay(fly * (np.sin(y * 1400) > -.5), GOLD, .6)
    pk = lines(np.stack([ax, y, np.zeros_like(y)], 1), curve(V(.062, .995, 0), V(.082, .945, 0), V(.125, .915, 0), V(.172, .905, 0)), .0016, .0008) * fr
    c.lay(pk * (np.sin(ax * 1400) > -.5), GOLD, .6)
    # back pockets: five sides, two rows of thread, one plain chevron
    bk = z < -.02
    q = np.stack([ax - .078, y - .845, np.zeros_like(y)], 1)
    shape = [V(-.046, .050, 0), V(.046, .054, 0), V(.043, -.030, 0), V(0, -.054, 0), V(-.043, -.032, 0), V(-.046, .050, 0)]
    c.lay(lines(q, shape, .0015, .0008) * bk * (np.sin((q[:, 0] + q[:, 1]) * 1500) > -.6), GOLD, .6)
    c.lay(lines(q, [w * .9 for w in shape[1:5]], .0012, .0008) * bk * (np.sin((q[:, 0] + q[:, 1]) * 1500) > -.6), GOLD, .45)
    c.lay(lines(q, [V(-.040, .012, 0), V(0, -.006, 0), V(.040, .014, 0)], .0012, .0008) * bk, GOLD, .4)
    inside = bk * (np.abs(q[:, 0]) < .044) * (q[:, 1] < .05) * (q[:, 1] > -.03 - .022 * (1 - np.abs(q[:, 0]) / .044))
    c.times(1 + .05 * inside)
    c.times(1 - .16 * lines(q + V(0, .004, 0), shape[2:5], .006, .004) * bk)
    return c


def paint_face(c, P, N, iu, iv):
    x, y, z = P.T
    hy = y - J[1]
    ax = np.abs(x)
    fwd = z - J[2]
    fr = np.clip(fwd / .02, 0, 1)                                                            # only on the front of the head
    c.times(1 + .025 * ob.noise(P, .006, 11))
    c.lay(band(hy, -.2, -.012, .03), SKIN_DARK, .10)                                         # the neck, a little deeper
    c.lay(fr * oval(ax, hy, .046, .087, .030, .024, 1.6), BLUSH, .34 * FACE["blush"])                        # cheeks
    c.lay(fr * oval(x, hy, 0, .090, .012, .010, 1.5), BLUSH, .16 * FACE["blush"])                            # the nose's end
    c.lay(fr * oval(ax, hy, .0335, .121, .026, .017, 1.3), SKIN_DARK, .17)                   # the sockets
    c.lay(fr * oval(ax, hy, .0335, .108, .020, .008, 1.5), FACE["under"], .09)                   # under the eyes
    c.lay(fr * oval(x, hy, 0, .168, .050, .028, 1.6), FACE["light"], .30)                        # the forehead catches light
    c.lay(fr * band(ax, -1, .0045, .004) * band(hy, .094, .132, .01), FACE["bridge"], .28)        # and the bridge of the nose
    c.lay(fr * band(ax, .0075, .016, .005) * band(hy, .088, .126, .012), SKIN_DARK, .20)     # its sides
    c.lay(fr * oval(ax, hy, .0088, .0778, .0040, .0024, .5), FACE["nostril"], .9)                  # nostrils
    c.lay(fr * lines(np.stack([ax, hy], 1), curve(V(.0105, .0920), V(.0152, .0855), V(.0148, .0790), V(.0105, .0755)), .0016, .003), SKIN_DARK, .5)
    c.lay(fr * lines(np.stack([ax, hy], 1), [V(.019, .080), V(.027, .064), V(.029, .052)], .0025, .008), SKIN_DARK, .10)       # the line from nose to mouth
    c.lay(fr * band(ax, -1, .0035, .003) * band(hy, .0600, .0740, .004), SKIN_DARK, .13)     # under the nose
    # eyes: the white, the iris under the lid, the lashes, the crease
    for sgn in (1, -1):
        ex = (x * sgn - .0335)                                                               # + towards the ear
        k = np.clip(1 - (ex / .0142) ** 2, 0, 1)
        tilt = ex * .10
        up_ = .1178 + tilt + FACE["open"] * k ** .75
        lo_ = .1178 + tilt - FACE["shut"] * k ** .9
        eye = fr * (k > 0) * np.clip((up_ - hy) / .0007 + .5, 0, 1) * np.clip((hy - lo_) / .0007 + .5, 0, 1)
        c.lay(eye, "#e9e2d8")
        c.lay(eye * np.clip(np.abs(ex) / .0142, 0, 1) ** 2, "#b9a79c", .55)
        ix, iy = ex + .0006, hy - .1188
        r = np.hypot(ix, iy)
        c.lay(eye * np.clip((.0061 - r) / .0007 + .5, 0, 1), FACE["iris"][0])
        c.lay(eye * np.clip((.0052 - r) / .0007 + .5, 0, 1), FACE["iris"][1])
        c.lay(eye * np.clip((.0052 - r) / .0007 + .5, 0, 1) * np.clip(-iy / .004 + .3, 0, 1), FACE["iris"][2], .6)
        c.lay(eye * np.clip((.0024 - r) / .0006 + .5, 0, 1), "#0e0907")
        c.lay(eye * np.clip(1 - (up_ - hy) / .0026, 0, 1), "#3a2a22", .55)                   # the lid's shadow
        c.lay(eye * oval(ix * sgn, iy, .0020, .0022, .0013, .0013, .5), "#ffffff", .85)
        lash = fr * (ex > -.0150) * (ex < .0172) * band(hy - (.1178 + tilt + FACE["open"] * np.clip(1 - (np.clip(ex, -.0142, .0142) / .0142) ** 2, 0, 1) ** .75 - np.clip(ex - .0142, 0, 1) * -.25),
                                                         -.0003, FACE["lash_wide"] + .0007 * np.clip(ex / .0142 + .5, 0, 1.4), .0006)
        c.lay(lash, "#1d120d", FACE["lash"])
        c.lay(fr * (k > 0) * band(hy - lo_, -.0009, .0001, .0006) * np.clip(ex / .0142 + .6, 0, 1), FACE["rim"], .55)
        crease = .1178 + tilt + FACE["open"] * k ** .75 + .0034 + .0010 * k
        c.lay(fr * (np.abs(ex) < .0150) * band(hy - crease, -.0006, .0006, .0012), FACE["crease"], .50)
        c.lay(fr * (np.abs(ex) < .0140) * band(hy, up_ + .0012, crease - .0006, .001) * (k > 0), FACE["lid"], .30)     # the lid itself
        # brows
        b0 = curve(*[V(*i) for i in FACE["brow"]])
        wd = np.interp(np.linspace(0, 1, len(b0)), [0, .3, 1], FACE["brow_wide"])
        m = stroke(ex, hy, b0, wd, .0016) * fr
        c.lay(m * (.82 + .18 * ob.noise(np.stack([ex * 3, hy, ex * 0], 1), .0012, 13)), FACE["brow_colour"], .88)
    # the mouth
    kx = np.clip(1 - (x / .0232) ** 2, 0, 1)
    line = .0522 - .0012 * kx + .0010 * np.exp(-(x / .004) ** 2)
    upper = line + FACE["lip"][0] * kx ** 1.1 + .0013 * np.exp(-((ax - .0058) / .0036) ** 2) - .0011 * np.exp(-(x / .0026) ** 2)
    lower = line - FACE["lip"][1] * np.clip(1 - (x / .0205) ** 2, 0, 1) ** .85
    lip = fr * (kx > 0)
    up_m = lip * np.clip((upper - hy) / .0008 + .5, 0, 1) * np.clip((hy - line) / .0008 + .5, 0, 1)
    lo_m = lip * np.clip((line - hy) / .0008 + .5, 0, 1) * np.clip((hy - lower) / .0008 + .5, 0, 1)
    if FACE["stubble"]:
        beard = np.clip((.078 - hy + .55 * np.clip(ax - .030, 0, 1)) / .012, 0, 1) * np.clip((hy + .030) / .025, 0, 1) * np.clip((z - J[2] + .012) / .02, 0, 1)
        c.lay(beard * (1 - np.clip(up_m + lo_m, 0, 1)) * (.8 + .4 * ob.noise(P, .0016, 17)), FACE["stubble_colour"], FACE["stubble"])
    if FACE["lines"]:                                                                         # the years: forehead, beside the eyes, nose to mouth
        q = np.stack([ax, hy], 1)
        for h0, w0 in ((.160, .8), (.170, 1.0), (.180, .7)):
            c.lay(fr * band(hy - h0 + .0022 * np.cos(x * 70), -.0008, .0008, .0016) * np.clip(1 - (ax / .042) ** 2, 0, 1), SKIN_DARK, .42 * w0 * FACE["lines"])
        for a0, b0_ in ((.1235, .1275), (.1185, .1180), (.1135, .1085)):
            c.lay(fr * lines(q, [V(.0505, a0), V(.0595, b0_)], .0010, .0018), SKIN_DARK, .50 * FACE["lines"])
        c.lay(fr * lines(q, curve(V(.0165, .0860), V(.0240, .0740), V(.0290, .0600), V(.0290, .0480)), .0022, .0040), SKIN_DARK, .55 * FACE["lines"])
        c.lay(fr * lines(q, curve(V(.0190, .1080), V(.0300, .1030), V(.0430, .1070)), .0016, .0035), SKIN_DARK, .55 * FACE["lines"])
    c.lay(up_m, FACE["lips"][0], FACE["lip"][2])
    c.lay(lo_m, FACE["lips"][1], FACE["lip"][2])
    c.lay(lo_m * oval(x, hy, .001, line - .0038, .0085, .0020, 1.2), FACE["lips"][2], .55 * FACE["lip"][2] / .92)
    c.lay(lip * band(hy - line, -.0006, .0006, .0005) * (ax < .0240), "#4a2220", .9)
    c.lay(fr * oval(ax, hy, .0240, .0520, .0030, .0022, 1.0), SKIN_DARK, .45)                # the corners
    c.lay(fr * oval(x, hy, 0, lower.min() - .0048, .014, .0036, 1.4), SKIN_DARK, .28)        # under the lower lip
    c.lay(fr * oval(x, hy, 0, .0660, .0032, .0060, 1.5), SKIN_DARK, .18)                     # the groove over the upper lip
    c = paint_nape(c, x, hy, fwd)
    # past the hairline the scalp is hair-coloured, so no bare skin shows through
    ang = np.degrees(np.arctan2(ax, fwd + .012))
    lim = np.array(EDGE.at(np.clip(hy, -.1, .26)))[0]
    c.lay(np.clip((ang - lim + 5) / 5, 0, 1) * (hy > -.02), HAIR_C)
    c.lay(np.clip((ang - lim + 14) / 9, 0, 1) * (hy > -.02), HAIR_C, .35)                    # a soft edge
    c.lay((hy > SCALP) | ((fwd < -.03) & (hy > NAPE)), HAIR_C)
    return c


def paint_hair(c, P, N, iu, iv):
    x, y, z = P.T
    hy = y - J[1]
    n = 23
    lock = ob.noise(np.stack([iu * 420 + 5 * ob.noise(np.stack([iu * 40, iv * 3, iv * 0], 1), 1.0, 2), iv * 2.2, iv * 0], 1), 1.0, 5)
    fine = ob.noise(np.stack([iu * 1500, iv * 4, iv * 0], 1), 1.0, 6)
    c.times(1 + .30 * lock + .16 * fine)
    sheen = np.exp(-((hy - .155) / .035) ** 2) + .5 * np.exp(-((hy - .045) / .03) ** 2)
    c.lay(sheen * np.clip(.55 + lock * .9 + fine * .4, 0, 1), HAIR_LIGHT, .55)
    c.lay(np.clip((.03 - hy) / .08, 0, 1), "#1c110d", .35)                                   # deeper underneath
    part = np.exp(-((x - PART) / .0022) ** 2) * (hy > .185) * (z > J[2] - .075)
    c.lay(part, "#8a6450", .6)
    c.lay(iv > .93, "#150d0a", .45)                                                           # its underside
    return c


def paint_boot(c, p, n):
    c.times(1 + .08 * ob.noise(p, .01, 41))
    c.lay(np.clip((.013 - p[:, 1] + .06 * np.clip(-p[:, 2] - .03, 0, 1)) / .002 + .5, 0, 1), SOLE)
    c.lay(band(p[:, 1], .013, .017, .001), WELT, .5)
    c.lay(np.clip(n[:, 1], 0, 1) ** 2 * (p[:, 2] > .08), TOE, .45)
    return c


def paint_back(c, iu, iv):
    """The back of the hand, for someone whose bones show."""
    return c


def paint_nape(c, x, hy, fwd):
    """What is behind the neck, for someone whose hair leaves it bare."""
    return c


def paint_other(isle, P, N, iu, iv):
    """An island only one person has (a man's ears)."""
    return ob.Coat(len(P), "#6b4a2e")


def paint(b, ss=2):
    """The one image: every island painted from where it sits on her, then shaded by her own form."""
    pos, nor, who, names = b.texels(ss)
    m = who >= 0
    P, N, K = pos[m], nor[m], who[m]
    yy, xx = np.nonzero(m)
    out = np.empty((len(P), 3))
    fold = np.zeros(len(P))
    jc, dc = jacket_creases(), jeans_creases()
    for k, isle in enumerate(names):
        s = np.flatnonzero(K == k)
        if not len(s):
            continue
        ix, iy, iw, ih = b.islands[isle]
        iu, iv = ((xx[s] + .5) / ss - ix) / iw, ((yy[s] + .5) / ss - iy) / ih
        p, n = P[s], N[s]
        if isle in ("top", "sleeve"):
            c = paint_cloth(ob.Coat(len(s), CLOTH), p, n, isle, iu, iv)
            fold[s] = ob.folds(sides(p), jc) * (1.0 + .5 * ob.noise(p, .09, 21))
            if isle == "top":
                x, y, z = p.T
                half = np.clip((y - OPEN[0]) * OPEN[1], 0, OPEN[2])
                fold[s] *= 1 - (z > 0) * (y > OPEN[0]) * (np.abs(x) < half + .004)
        elif isle in ("leg", "seat"):
            c = paint_denim(ob.Coat(len(s), DENIM), p, n, isle, iu, iv)
            fold[s] = ob.folds(sides(p), dc) * (1.0 + .5 * ob.noise(p, .09, 22))
        elif isle == "face":
            c = paint_face(ob.Coat(len(s), SKIN), p, n, iu, iv)
        elif isle == "hair":
            c = paint_hair(ob.Coat(len(s), HAIR_C), p, n, iu, iv)
        elif isle == "hand":
            c = ob.Coat(len(s), SKIN)
            c.times(1 + .03 * ob.noise(p, .005, 31))
            c.lay((iv > .58) * (np.abs(((iv - .58) / .42) - .30) < .03) + (iv > .58) * (np.abs(((iv - .58) / .42) - .60) < .025), SKIN_DARK, .30)    # knuckles
            c.lay((iv > .925) * (iu % .2 > .02) * (iu % .2 < .11), NAIL, .8)                                                                    # nails
            c.lay((iv < .08), SKIN_DARK, 0 if BARE else .25)
            c = paint_back(c, iu, iv)
        elif isle == "boot":
            c = paint_boot(ob.Coat(len(s), LEATHER), p, n)
        else:
            c = paint_other(isle, p, n, iu, iv)
        out[s] = c.c
    ao = occlusion(P, N)
    arm = np.isin(K, [names.index(i) for i in ("top", "sleeve")])
    ao[K == names.index("hair")] = np.minimum(ao[K == names.index("hair")], .55)
    ao[arm] = np.minimum(ao[arm], SHADE)                                 # an armpit opens when she sits or reaches: shade, not a black hole
    if BARE:                                                             # no cuff for the wrist to go up into
        wrist = np.isin(K, [names.index(i) for i in ("sleeve", "hand")]) & ((sides(P) - S) @ UP > .30)
        ao[wrist] = np.minimum(ao[wrist], .22)
        arm = (K == names.index("sleeve")) & ((sides(P) - S) @ UP > BARE)
        fold[arm] *= .25                                                 # skin does not crease as a sleeve does
    cloth = np.isin(K, [names.index(i) for i in ("top", "sleeve", "leg", "seat", "boot")])
    skin = np.isin(K, [names.index(i) for i in ("face", "hand")])
    if BARE:
        skin |= arm                                                      # one skin from the sleeve to the fingers
    k = (1 - np.where(skin, .38, .55) * ao) * (.80 + .20 * (.5 + .5 * N[:, 1])) * 1.06
    k = k * (1 + np.clip(fold * 13, -.38, .22))
    k = np.clip(k, .02, 1.6)[:, None]
    out = out * k ** np.array([.90, 1.0, 1.08])
    img = np.zeros((b.H * ss, b.W * ss, 3))
    img[:] = ob.rgb("#6b5a4a")
    img[yy, xx] = np.clip(out, 0, 1)
    return img.reshape(b.H, ss, b.W, ss, 3).mean((1, 3))


def main():
    b = build()
    gone = b.cull(hidden)
    b.arrays()
    by = {}
    for i in b.isle:
        by[i] = by.get(i, 0) + 1
    print("OC_BUILD %s: %d triangles, %d points, %d hidden ones dropped, %s" % (NAME, len(b.T), len(b.P), gone, by))
    import oc_person_out
    oc_person_out.finish(b, sys.modules[__name__])


if __name__ == "__main__":
    main()
