"""A man of about fifty on his way to work in Oxgate: an untucked work shirt, straight trousers, brown shoes, short hair going grey.

Run with:  python art/build.py town_man
Writes the same files as art/town_woman.py does, under his name. The way a body is meshed, tied to its bones and exported is hers
(art/town_woman.py, taken here as `kit`); every form, garment and colour below is his own.
Invented: he is nobody.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_body as ob
import town_woman as kit
from oc_body import V, ease, smin, smax, limb, egg, trunk, unit, curve, oval
from town_woman import sides, tidy, band, lines, around

NAME = "town_man"
TALL = 0.99                 # the game draws him at this size (mods/base/npcs/town_man.json)
LEAN = 1.0
CLEARANCE = -0.012
STANCE = [0.104, 0.080]
R = ob.Rest(leg=1.03, hips=1.0, span=0.98, slope=0.17)
S, E, W = R.at["upper_l"], R.at["fore_l"], R.at["hand_l"]
HIP, KNEE, ANKLE = R.at["thigh_l"], R.at["shin_l"], R.at["shoe_l"]
J = R.at["head"]
UP, FO = unit(E - S), unit(W - E)

# ------------------------------------------------------------------ the solids: height, half width, front, back, squareness
SHIRT = ob.Table([
    (0.84, .178, .098, -.112, 2.2), (0.885, .1800, .105, -.113, 2.2), (0.93, .1795, .1145, -.108, 2.2), (0.98, .1765, .1255, -.100, 2.2),
    (1.03, .1715, .1340, -.094, 2.2), (1.08, .1685, .1370, -.091, 2.2), (1.13, .1675, .1345, -.092, 2.2), (1.18, .1690, .1280, -.097, 2.2),
    (1.24, .1730, .1205, -.106, 2.25), (1.30, .1765, .1130, -.115, 2.3), (1.36, .1750, .1010, -.121, 2.3), (1.42, .1570, .081, -.117, 2.3),
    (1.465, .120, .061, -.110, 2.2), (1.50, .083, .048, -.104, 2.0), (1.53, .066, .044, -.098, 2.0)])
TROUSERS = ob.Table([
    (0.78, .168, .083, -.094, 2.1), (0.82, .167, .087, -.100, 2.1), (0.86, .165, .090, -.102, 2.1), (0.90, .164, .093, -.101, 2.1),
    (0.94, .166, .096, -.098, 2.1), (0.98, .163, .100, -.092, 2.1), (1.02, .160, .102, -.086, 2.1), (1.06, .158, .103, -.082, 2.1)])
ARM = ob.Pipe([(*(S + V(-.012, -.020, -.002)), .0520), (*(S + UP * .055), .0560), (*(S + UP * .120), .0550), (*(S + UP * .190), .0505), (*(S + UP * .260), .0460),
               (*(E - UP * .005 + FO * .005), .0450), (*(E + FO * .055), .0455), (*(E + FO * .110), .0425), (*(E + FO * .170), .0372), (*(E + FO * .225), .0335), (*(W + FO * .022), .0330)])
LEG = ob.Pipe([(.092, .90, -.004, .0840), (.093, .80, .000, .0860), (.0925, .70, .004, .0815), (.0905, .60, .006, .0735), (.0895, .52, .006, .0675), (.0900, .46, .001, .0645),
               (.0910, .38, -.005, .0640), (.0920, .30, -.006, .0640), (.0925, .20, -.002, .0640), (.0925, .11, .003, .0665), (.0925, .02, .004, .0715)])
HEAD = ob.Table([                                                                             # about the head joint
    (-.012, .024, .054, .008, 2.0), (.004, .037, .0765, -.012, 2.1), (.018, .0490, .0830, -.034, 2.25), (.035, .0580, .0830, -.054, 2.35),
    (.052, .0632, .0830, -.068, 2.4), (.075, .0680, .0830, -.084, 2.35), (.098, .0712, .0830, -.098, 2.3),
    (.122, .0735, .0835, -.107, 2.3), (.150, .0755, .0870, -.111, 2.25), (.178, .0735, .0800, -.106, 2.2),
    (.203, .0620, .0600, -.090, 2.1), (.222, .0440, .0340, -.065, 2.0), (.234, .0165, .0060, -.034, 2.0)])
HAIR = ob.Table([
    (-.02, .062, .050, -.082, 2.0), (.010, .066, .060, -.089, 2.05), (.035, .0700, .070, -.0985, 2.15), (.060, .0745, .078, -.1080, 2.2), (.090, .0775, .085, -.1155, 2.25),
    (.120, .0805, .089, -.1205, 2.25), (.150, .0835, .0945, -.1230, 2.2), (.180, .0835, .0925, -.1200, 2.15), (.203, .0765, .0810, -.1080, 2.1),
    (.222, .0630, .0610, -.088, 2.0), (.237, .0420, .0350, -.062, 2.0), (.2470, .0175, .0060, -.034, 2.0)])
# Where the hair ends: degrees round from the front, height about the head joint. Forehead, temple, sideburn, over the ear, nape.
EDGE_A = [0, 18, 34, 48, 58, 66, 74, 84, 95, 106, 115, 124, 138, 158, 180]
EDGE_Y = [.192, .194, .199, .184, .148, .100, .090, .124, .142, .140, .116, .070, .042, .030, .026]


def f_trunk(p):
    q = sides(p)
    d = trunk(p, SHIRT)
    return smin(d, egg(q, (.086, 1.310, .050), (.080, .062, .054)), .09)                     # a flat broad chest


def f_yoke(p):
    return smin(f_trunk(p), limb(sides(p), (.030, 1.504, -.028), S + V(-.018, -.022, -.006), .042, .048), .05)


NECK = ob.Table([(1.42, .098, .034, -.106, 2.0), (1.46, .0900, .038, -.096, 2.0), (1.49, .0795, .042, -.087, 2.0), (1.51, .0720, .045, -.0805, 2.05), (1.535, .0628, .049, -.0720, 2.1),
                 (1.56, .0568, .053, -.0650, 2.15), (1.585, .0560, .057, -.0610, 2.15), (1.61, .0590, .060, -.0600, 2.1)])


def f_neck(p):
    """Wide where it comes out of the shoulders, narrowest just under the skull."""
    return trunk(p, NECK)


def f_head(p):
    h = p - J
    q = sides(h)
    d = trunk(h, HEAD)
    d = smin(d, egg(q, (.044, .088, .052), (.025, .024, .022)), .035)                        # cheekbones, set low and wide
    d = smin(d, egg(h, (0, .0120, .0720), (.022, .015, .015)), .016)                          # a square chin
    d = smin(d, egg(q, (.022, .1390, .0735), (.031, .0100, .0145)), .022)                     # a heavy brow
    d = smax(d, -egg(q, (.0335, .1190, .1020), (.0230, .0125, .0170)), .014)
    d = smin(d, egg(q, (.0335, .1175, .0665), (.0158, .0130, .0150)), .003)
    d = smin(d, limb(h, (0, .130, .0790), (0, .0855, .0985), .0078, .0104), .012)
    d = smin(d, egg(q, (.0120, .0780, .0890), (.0092, .0082, .0118)), .005)
    d = smin(d, egg(h, (0, .0560, .0780), (.0225, .0065, .0100)), .008)
    d = smin(d, egg(h, (0, .0470, .0775), (.0200, .0070, .0100)), .007)
    d = smax(d, -egg(h, (0, .0350, .0945), (.0180, .0045, .0065)), .010)
    return d


def f_hair(p):
    """Only where he has any: above his hairline and round behind the ears."""
    h = p - J
    a = np.degrees(np.arctan2(np.abs(h[..., 0]), h[..., 2] + .012))
    return np.maximum(trunk(h, HAIR), np.interp(a, EDGE_A, EDGE_Y) - h[..., 1])


def hair(b):
    kit.short_hair(b, EDGE_A, EDGE_Y)


# ------------------------------------------------------------------ his paint
CLOTH, CLOTH_DARK, THREAD, BUTTON = "#6d7b6e", "#465148", "#9aa698", "#d8d2c0"
TEE, CHINO, CHINO_DARK, CHINO_LIGHT = "#d9d5ca", "#8a7a5f", "#5d5140", "#a89a7e"
SKIN, SKIN_DARK = "#c08d6c", "#8a5641"
GREY = "#8d857c"


def shirt_creases():
    c, at = [], kit.trunk_pt
    for a0, y0, a1, y1, d in ((60, 1.330, 30, 1.262, .9), (68, 1.300, 44, 1.205, .8), (76, 1.340, 64, 1.240, .6), (118, 1.335, 150, 1.262, 1.0), (112, 1.300, 140, 1.190, .9), (150, 1.37, 172, 1.24, .5)):
        c.append(([at(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 5)], .013, .009 * d))      # out of the armpits
    for a0, y0, a1, y1, d in ((66, 1.13, 52, .93, .8), (92, 1.16, 84, .95, 1.0), (122, 1.14, 130, .93, .9), (150, 1.12, 156, .92, .7), (28, 1.02, 24, .91, .6), (104, 1.05, 110, .91, .7)):
        c.append(([at(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 5)], .016, .008 * d))      # hanging from the belly and the shoulder blades
    for t, a0, a1, d in ((.285, -60, 60, 1.0), (.312, -75, 50, 1.1), (.338, -50, 65, .9), (.262, -30, 70, .6)):
        c.append(([kit.arm_pt(t + .006 * math.sin(a / 30), a) for a in np.linspace(a0, a1, 5)], .010, .010 * d))
    for t0, a0, t1, a1, d in ((.12, 70, .22, 140, .8), (.10, 20, .22, -40, .7), (.38, 110, .49, 170, .8), (.40, 20, .50, 80, .7), (.50, 160, .545, 60, .7)):
        c.append(([kit.arm_pt(t0 + (t1 - t0) * k, a0 + (a1 - a0) * k) for k in np.linspace(0, 1, 5)], .012, .008 * d))
    return c


def trouser_creases():
    c, at, leg = [], kit.trunk_pt, kit.leg_pt
    for a0, y0, a1, y1, d in ((8, .815, 58, .862, 1.0), (10, .790, 66, .826, .9), (14, .760, 70, .780, .7)):
        c.append(([at(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k + .006 * math.sin(k * math.pi), kit.f_low) for k in np.linspace(0, 1, 6)], .011, .009 * d))
    for y0, d in ((.545, .9), (.515, 1.0), (.480, .8)):
        c.append(([leg(a, y0 + .006 * math.cos(math.radians(a - 180) * 2)) for a in (118, 150, 180, 210, 242)], .011, .009 * d))
    for y0, a0, a1, d in ((.150, -80, 70, 1.0), (.112, 20, 190, 1.1), (.080, -90, 60, .9), (.200, 130, 280, .7)):       # they break over the shoe
        c.append(([leg(a, y0 + .012 * math.sin(math.radians(a) * 1.5)) for a in np.linspace(a0, a1, 6)], .012, .010 * d))
    return c


def paint_shirt(c, P, N, isle, iu, iv):
    x, y, z = P.T
    ax = np.abs(x)
    c.times(1 + .045 * ob.noise(P, .014, 3) + .035 * ob.noise(P, .0035, 4))
    if isle == "top":
        front = z > .0
        half = np.clip((y - kit.OPEN[0]) * kit.OPEN[1], 0, kit.OPEN[2])
        inside = np.clip((half - ax) / .0015 + .5, 0, 1) * front * (y > kit.OPEN[0])
        c.lay(inside, TEE)
        c.times(1 - .30 * inside * np.clip(1 - (half - ax) / .012, 0, 1))
        neck = 1.440 + 6.0 * x * x                                                         # a tee's round neck, skin above it
        skin = inside * np.clip((y - neck) / .0015 + .5, 0, 1)
        c.lay(skin, SKIN)
        c.lay(skin * band(y, neck - .001, neck + .0045, .0015), SKIN_DARK, .35)
        c.lay(inside * band(y, neck - .0075, neck, .0012), "#c3beb1")
        ring = np.sqrt(x * x + (z + .024) ** 2 + (y - 1.505) ** 2)
        point = .050 * np.clip((y - 1.392) / .05, 0, 1)                                      # a collar with points
        lapel = front * (y > 1.392) * band(ax - half, 0, point, .0012)
        round_ = np.clip((.098 - ring) / .0015 + .5, 0, 1) * (y > 1.41) * (1 - inside)
        coll = np.clip(lapel + round_, 0, 1)
        c.times(1 + .10 * coll)
        rim = front * (y > 1.392) * band(ax - half, point - .0016, point + .0016, .001) + band(ring, .0965, .0995, .001) * (y > 1.41) * (1 - np.clip(lapel, 0, 1))
        c.lay(np.clip(rim, 0, 1) * (1 - inside), CLOTH_DARK, .8)
        c.lay(coll * front * band(ax - half, point - .0070, point - .0055, .0008), THREAD, .5)
        c.times(1 - .24 * (1 - coll) * (1 - inside) * np.clip(front * (y > 1.392) * band(ax - half, point, point + .010, .004) + band(ring, .0995, .112, .005) * (y > 1.41), 0, 1))
        shut = front * (y <= kit.OPEN[0] + .004)
        c.lay(shut * band(x, .0150, .0166, .0008), CLOTH_DARK, .75)                          # the placket: his left over his right
        c.lay(shut * (band(x, .0115, .0128, .0007) + band(x, -.0150, -.0137, .0007)), THREAD, .5)
        for yb in np.arange(1.372, HEM + .05, -.088):
            c.lay(front * oval(x, y, 0, yb - .0012, .0066, .0066, .4), CLOTH_DARK, .7)
            c.lay(front * oval(x, y, 0, yb, .0056, .0056, .3), BUTTON)
            c.lay(front * oval(ax, y, .0016, yb, .0009, .0009, .5), "#6d675a", .9)
        px, low = x - .088, 1.218                                                         # one chest pocket, on his left, a pen in it
        box = front * band(px, -.042, .042, .0012) * np.clip((y - low - .012 * np.abs(px) / .042 * -1 - .0) / .0012 + .5, 0, 1) * np.clip((1.322 - y) / .0012 + .5, 0, 1)
        inner = front * band(px, -.0395, .0395, .0012) * np.clip((y - low - .0025 + .012 * np.abs(px) / .042) / .0012 + .5, 0, 1) * np.clip((1.3195 - y) / .0012 + .5, 0, 1)
        c.times(1 + .05 * box)
        c.lay(np.clip(box - inner, 0, 1), CLOTH_DARK, .65)
        c.lay(front * band(px, -.040, .040, .001) * band(y, 1.300, 1.3015, .0008), THREAD, .6)
        c.lay(front * band(px, .018, .0225, .0008) * band(y, 1.314, 1.338, .001), "#20242c")
        side = band(z + .006, -.0016, .0016, .001) * (ax > .09) * (y < 1.30)
        yoke = (z < -.02) * band(y - .012 * np.cos(np.clip(ax / .18, 0, 1) * 1.5), 1.372, 1.375, .001)
        c.lay(np.clip(side + yoke, 0, 1), CLOTH_DARK, .6)
        c.lay((z < -.02) * band(ax, .010, .0125, .001) * (y < 1.384) * (y > 1.02), CLOTH_DARK, .30)      # a box pleat down his back
        c.lay(band(y, HEM + .016, HEM + .0175, .0008), THREAD, .55)
        c.lay(np.clip((HEM + .004 - y) / .003, 0, 1), CLOTH_DARK, .5)
    else:
        cuff = np.clip((iv - .845) / .003 + .5, 0, 1) * (iv < .962)
        c.times(1 + .06 * cuff)
        c.lay(band(iv, .841, .849, .002), CLOTH_DARK, .7)
        c.lay(band(iv, .856, .860, .0015) + band(iv, .946, .950, .0015), THREAD, .45)
        c.lay(oval(iu, iv, .62, .905, .020, .012, .3), BUTTON)
        c.lay(band(iu, .0, .008, .003) + band(iu, .992, 1.0, .003), CLOTH_DARK, .5)
        c.lay(band(iv, .0, .012, .004), CLOTH_DARK, .45)
        c.lay(iv > .962, "#1c2420")
    return c


def paint_chino(c, P, N, isle, iu, iv):
    x, y, z = P.T
    ax = np.abs(x)
    lx = ax - HIP[0]
    c.times(1 + .035 * ob.noise(P * V(1, .4, 1), .004, 7) + .05 * ob.noise(P, .03, 8))
    front = np.clip(N[:, 2] * 2.5, 0, 1)
    c.lay(front * oval(lx, y, .004, KNEE[1] + .01, .046, .070, 1.1), CHINO_LIGHT, .40)         # bagged at the knee
    c.lay(np.clip(-N[:, 2] * 2.5, 0, 1) * oval(lx, y, 0, .85, .07, .07, 1.2), CHINO_LIGHT, .25)
    c.lay(band(y, -1, .10, .08), CHINO_DARK, .28)
    c.lay((band(z - .002, -.0016, .0016, .001) * (lx > .03) * (y < .93) + band(z - .004, -.0016, .0016, .001) * (lx < -.02) * (y < .80)), CHINO_DARK, .65)
    c.lay(front * band(lx, -.0010, .0022, .002) * (y < .80) * (np.abs(y - KNEE[1]) > .05), CHINO_LIGHT, .35)      # what is left of an ironed crease
    c.lay(band(ax, -1, .0014, .001) * (y > .80), CHINO_DARK, .7)
    pk = lines(np.stack([ax, y, np.zeros_like(y)], 1), [V(.120, .93, 0), V(.158, .800, 0)], .0022, .0010) * (z > .0)
    c.lay(pk, CHINO_DARK, .8)
    if isle == "leg":
        c.lay(band(iv, .925, .931, .0015), CHINO_DARK, .45)
        c.lay(iv > .975, "#2e281f")
    return c


def paint_hair(c, P, N, iu, iv):
    h = P - J
    a = np.degrees(np.arctan2(np.abs(h[:, 0]), h[:, 2] + .012))
    strand = ob.noise(np.stack([iu * 900 + 6 * ob.noise(np.stack([iu * 30, iv * 3, iv * 0], 1), 1.0, 2), iv * 5, iv * 0], 1), 1.0, 5)
    c.times(1 + .22 * strand)
    sides_ = np.clip((a - 45) / 30, 0, 1) * np.clip((.175 - h[:, 1]) / .06, 0, 1)                   # going grey from the temples back
    c.lay(np.clip(sides_ * (.62 + .55 * strand), 0, 1), GREY, .75)
    c.lay(np.clip(.16 + .8 * strand, 0, 1), GREY, .28)
    c.lay(np.exp(-((h[:, 1] - .205) / .025) ** 2) * np.clip(.5 + strand, 0, 1), "#7c6652", .30)
    edge = np.interp(a, EDGE_A, EDGE_Y)
    c.lay(np.clip(1 - (h[:, 1] - edge) / .010, 0, 1), SKIN_DARK, .45)                               # clipped short at its edge
    return c


def paint_other(isle, P, N, iu, iv):
    c = ob.Coat(len(P), SKIN)
    c.lay(np.clip((iv - .50) / .30, 0, 1), SKIN_DARK, .75)                                          # the hollow of the ear
    c.lay(band(iv, .22, .46, .10), "#d29a80", .35)
    return c


def paint_shoe(c, p, n):
    """A laced work shoe: a thick pale-edged sole with a heel, a toe cap, four rows of lace."""
    x, y, z = np.abs(np.abs(p[:, 0]) - HIP[0] - .012 * ease(p[:, 2], .02, .16)), p[:, 1], p[:, 2]
    c.times(1 + .08 * ob.noise(p, .01, 41))
    up = np.clip(n[:, 1], 0, 1)
    c.lay(up ** 2 * (z > .10), kit.TOE, .40)
    c.lay(band(z - .10 * x, .148, .1505, .0012) * (y > .02), kit.SOLE, .7)                          # the cap's seam
    c.lay(band(z - .10 * x, .1435, .1448, .0010) * (y > .02), kit.WELT, .5)
    c.lay(np.clip((.030 - x) / .002 + .5, 0, 1) * band(z, .036, .112, .002) * (up > .2), kit.SOLE, .22)     # the tongue's side
    for z0 in (.048, .064, .080, .096):
        c.lay(np.clip((.025 - x) / .002 + .5, 0, 1) * band(z + .25 * x, z0, z0 + .0045, .0012) * (up > .1), "#c9b48f", .85)
    c.lay(band(x, .026, .0275, .001) * band(z, .036, .112, .002) * (up > .1), kit.SOLE, .6)
    c.lay(np.clip((.0195 - y) / .0015 + .5, 0, 1), kit.SOLE)
    c.lay(band(y, .0180, .0215, .001), kit.WELT, .65)
    c.lay(band(z, -.004, .034, .002) * (y < .010), "#120d0a", .8)                                    # in front of the heel
    return c


def paint_back(c, iu, iv):
    """Four knuckles, the hollows between them, the cords running back to the wrist."""
    for u in (.120, .208, .292, .378):
        c.lay(oval(iu, iv, u, .500, .026, .030, 1.0), "#d09c7c", .45)
        c.lay(band(iu - (u - .25) * (.45 - iv) * -.9, u - .006, u + .006, .010) * band(iv, .27, .47, .05), "#cf9a79", .30)
    for u in (.164, .250, .335):
        c.lay(oval(iu, iv, u, .520, .014, .050, 1.2), SKIN_DARK, .55)
    c.lay(band(iu, .06, .44, .03) * band(iv, .555, .59, .01), SKIN_DARK, .35)
    return c


def paint_nape(c, x, hy, fwd):
    """The hollow under the skull, a cord each side of it, a crease above the collar, hair clipped short down to nothing."""
    back = np.clip((-fwd - .03) / .02, 0, 1)
    ax = np.abs(x)
    c.lay(back * oval(x, hy, 0, -.004, .011, .038, 1.4), SKIN_DARK, .42)
    c.lay(back * band(ax, .017, .027, .008) * band(hy, -.06, .03, .02), "#d3a182", .30)
    c.lay(back * band(hy + 1.4 * x * x, -.0275, -.0250, .002) * (ax < .045), SKIN_DARK, .38)
    c.lay(back * np.clip((hy + .012) / .040, 0, 1) * np.clip(.75 + .5 * ob.noise(np.stack([x, hy, fwd], 1), .0016, 19), 0, 1), kit.HAIR_C, .55)
    return c


def far_keep(P):
    """Past 15 m the jaw and the collar are what is left of him from in front."""
    h = P - J
    jaw = np.exp(-((h[:, 1] - .025) / .035) ** 2) * (h[:, 2] > -.045)
    collar = band(P[:, 1], 1.375, 1.54, .02) * (np.abs(P[:, 0]) < .115) * np.where(P[:, 2] > -.02, 1, .75)
    cap = np.exp(-(np.linalg.norm(sides(P) - S - V(.01, 0, 0), axis=1) / .075) ** 2)                 # and the round of the shoulder
    a = np.degrees(np.arctan2(np.abs(h[:, 0]), h[:, 2] + .012))
    edge = np.exp(-((h[:, 1] - np.interp(a, EDGE_A, EDGE_Y)) / .012) ** 2)                            # where his hair ends
    ear = (np.abs(h[:, 0]) > .074) * band(h[:, 1], .070, .145, .01) * band(h[:, 2], -.060, .010, .01)
    nose = (np.abs(h[:, 0]) < .020) * band(h[:, 1], .072, .135, .01) * (h[:, 2] > .06)
    hem = band(P[:, 1], .845, .935, .02) * (np.abs(P[:, 0]) < .20)                                    # and where the shirt lies over the trousers
    return np.clip(np.max([.65 * jaw, .65 * collar, .55 * cap, .60 * edge, .75 * ear, .25 * (h[:, 1] > .15), .75 * nose, .50 * hem], 0), 0, 1)


# ------------------------------------------------------------------ handed to the kit
HEM = .885
kit.NAME, kit.LEAN, kit.CLEARANCE, kit.STANCE, kit.R = NAME, LEAN, CLEARANCE, STANCE, R
kit.S, kit.E, kit.W, kit.HIP, kit.KNEE, kit.ANKLE, kit.J, kit.UP, kit.FO = S, E, W, HIP, KNEE, ANKLE, J, UP, FO
kit.JACKET, kit.JEANS, kit.ARM, kit.LEG_PIPE, kit.HEAD, kit.HAIR = SHIRT, TROUSERS, ARM, LEG, HEAD, HAIR
kit.f_trunk, kit.f_yoke, kit.f_neck, kit.f_head, kit.f_hair, kit.hair = f_trunk, f_yoke, f_neck, f_head, f_hair, hair
kit.HEM, kit.ROWS = HEM, [HEM, .930, .980, 1.035, 1.090, 1.145, 1.195, 1.238, 1.280, 1.330, 1.385, 1.430]
kit.NECK, kit.DIP = ((.188, .080, -.106, 0), (.128, .068, -.101, 0), (.075, .052, -.093, .007)), .030
kit.LAID, kit.HANG = .007, .13
kit.SEAT, kit.TUCK, kit.BUTTOCK = (.925, .900, .882, .866, .850), (.890, .925), ((.070, .870, -.050), (.072, .078, .060))
kit.BOOT, kit.HAND = (1, 1, 0), 1.0
kit.ARMPIT = .003
kit.PALM = [(.043, .0215, .0270, 0, -.002), (-.020, .0235, .0365, .001, .001), (-.054, .0225, .0455, .003, .003), (-.090, .0185, .0480, .001, .001), (-.108, .0150, .0465, -.002, .000)]
kit.FINGERS = ((.0352, .078, .0117, .06), (.0118, .086, .0121, .01), (-.0116, .080, .0117, -.03), (-.0342, .063, .0106, -.09))
kit.TIP = (1.08, 1, 1.0, .82)
kit.THUMB = ((-.008, -.028, .025), (.033, .029, .022), (.0168, .0145, .0132, .0098))
kit.SHOE = [(-.056, .029, .078, .004), (-.046, .0385, .112, .000), (-.008, .0405, .128, .000), (.040, .0415, .112, .009), (.086, .0480, .090, .007),
            (.134, .0545, .0745, .000), (.180, .0530, .0660, .000), (.213, .0390, .0530, .004), (.226, .0190, .0340, .012)]
kit.EDGE = ob.Table([(-.10, 200, 200), (.012, 200, 200), (.030, 168, 168), (.045, 134, 134), (.070, 122, 122), (.116, 113, 113), (.135, 100, 100), (.147, 60, 60), (.170, 53, 53), (.186, 46, 46), (.196, 20, 20), (.202, 0, 0), (.26, 0, 0)])
kit.NAPE, kit.SHADE = .150, .46
kit.OPEN = (1.378, .55, .046)
kit.CLOTH, kit.DENIM, kit.SKIN, kit.SKIN_DARK, kit.BLUSH = CLOTH, CHINO, SKIN, SKIN_DARK, "#b4604e"
kit.HAIR_C = "#4a3c33"
kit.LEATHER, kit.SOLE, kit.WELT, kit.TOE = "#5a3a26", "#241a15", "#8f7354", "#7f5a3c"
kit.FACE = dict(kit.FACE, blush=.55, lash=.55, lash_wide=.0005, open=.0050, shut=.0034, brow=[(-.0225, .1350), (-.0120, .1376), (.0010, .1392), (.0130, .1384), (.0230, .1345)],
                brow_wide=[.0062, .0062, .0024], brow_colour="#4b3f37", iris=("#26323a", "#4f6672", "#7a93a0"), lips=("#94594c", "#a5685a", "#bf8a78"), lip=(.0040, .0068, .70),
                stubble=.34, stubble_colour="#5b534e", lines=1.0)
kit.jacket_creases, kit.jeans_creases, kit.paint_cloth, kit.paint_denim, kit.paint_hair, kit.paint_other = shirt_creases, trouser_creases, paint_shirt, paint_chino, paint_hair, paint_other
kit.paint_boot, kit.paint_back, kit.paint_nape, kit.far_keep = paint_shoe, paint_back, paint_nape, far_keep

build, hidden, paint = kit.build, kit.hidden, kit.paint
main = kit.main

if __name__ == "__main__":
    main()
