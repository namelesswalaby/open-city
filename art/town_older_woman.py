"""A woman of about seventy, short and heavy, out for her shopping in Oxgate: a long cardigan over a flowered blouse, slacks, soft shoes,
her own short grey curls and her reading glasses on a cord.

Run with:  python art/build.py town_older_woman
Writes the same files as art/town_woman.py does, under her name. The way a body is meshed, tied to its bones and exported is
art/town_woman.py's (taken here as `kit`); every form, garment and colour below is her own.
Invented: she is nobody.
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
from town_woman import sides, band, lines

NAME, WHO = "town_older_woman", "One older woman"
TALL = 0.905                # the game draws her at this size (human_rig.painted in mods/base/figures/person.json)
LEAN = 4.0                  # a little bent forward from the waist
CLEARANCE = 0.0
STANCE = [0.108, 0.084]
R = ob.Rest(leg=1.03, hips=1.04, span=0.94, slope=0.24)
S, E, W = R.at["upper_l"], R.at["fore_l"], R.at["hand_l"]
HIP, KNEE, ANKLE = R.at["thigh_l"], R.at["shin_l"], R.at["shoe_l"]
J = R.at["head"]
UP, FO = unit(E - S), unit(W - E)

# ------------------------------------------------------------------ the solids: height, half width, front, back, squareness
CARDIGAN = ob.Table([
    (0.80, .2120, .114, -.133, 2.2), (0.84, .2160, .119, -.140, 2.2), (0.88, .2165, .126, -.142, 2.2), (0.93, .2130, .135, -.135, 2.2),
    (0.98, .2075, .1425, -.123, 2.2), (1.03, .2010, .1460, -.113, 2.2), (1.08, .1935, .1450, -.107, 2.2), (1.13, .1865, .1400, -.107, 2.2),
    (1.18, .1800, .1320, -.112, 2.2), (1.24, .1735, .1200, -.122, 2.2), (1.30, .1660, .1040, -.133, 2.2), (1.36, .1555, .0850, -.142, 2.2),
    (1.42, .1345, .064, -.141, 2.2), (1.465, .1040, .049, -.130, 2.15), (1.50, .0740, .040, -.114, 2.0), (1.53, .0600, .038, -.101, 2.0)])
SLACKS = ob.Table([
    (0.78, .1950, .098, -.112, 2.1), (0.82, .2010, .104, -.121, 2.1), (0.86, .2030, .108, -.125, 2.1), (0.90, .2015, .112, -.122, 2.1),
    (0.94, .1970, .116, -.114, 2.1), (0.98, .1910, .118, -.103, 2.1), (1.02, .184, .118, -.095, 2.1), (1.06, .177, .117, -.089, 2.1)])
ARM = ob.Pipe([(*(S + V(-.012, -.020, -.002)), .0530), (*(S + UP * .055), .0575), (*(S + UP * .120), .0585), (*(S + UP * .190), .0550), (*(S + UP * .260), .0505),
               (*(E - UP * .005 + FO * .005), .0485), (*(E + FO * .055), .0480), (*(E + FO * .110), .0445), (*(E + FO * .170), .0385), (*(E + FO * .225), .0345), (*(W + FO * .022), .0335)])
LEG = ob.Pipe([(.094, .90, -.004, .0960), (.0955, .80, .000, .0980), (.0955, .70, .004, .0925), (.0940, .60, .006, .0835), (.0930, .52, .006, .0760), (.0930, .46, .002, .0725),
               (.0935, .38, -.004, .0715), (.0940, .30, -.005, .0705), (.0940, .20, -.002, .0675), (.0940, .11, .003, .0660), (.0940, .02, .006, .0680)])
HEAD = ob.Table([                                                                             # about the head joint
    (-.012, .026, .052, .010, 2.0), (.004, .0385, .0735, -.010, 2.05), (.018, .0495, .0800, -.030, 2.1), (.035, .0570, .0800, -.050, 2.1),
    (.052, .0612, .0810, -.064, 2.1), (.075, .0655, .0820, -.080, 2.15), (.098, .0690, .0825, -.095, 2.3),
    (.122, .0710, .0830, -.104, 2.3), (.150, .0738, .0865, -.108, 2.25), (.178, .0720, .0800, -.103, 2.2),
    (.203, .0610, .0610, -.088, 2.1), (.222, .0430, .0350, -.064, 2.0), (.234, .0160, .0060, -.034, 2.0)])
HAIR = ob.Table([
    (-.02, .064, .045, -.086, 2.0), (.010, .074, .058, -.102, 2.0), (.035, .0830, .068, -.116, 2.05), (.060, .0900, .078, -.127, 2.1), (.090, .0950, .086, -.136, 2.1),
    (.120, .0980, .0925, -.141, 2.1), (.150, .0995, .0985, -.1425, 2.05), (.180, .0980, .0990, -.1395, 2.0), (.205, .0915, .0925, -.1295, 2.0),
    (.228, .0790, .0775, -.1115, 2.0), (.246, .0605, .0555, -.0875, 2.0), (.258, .0395, .0320, -.0625, 2.0), (.2665, .0160, .0040, -.038, 2.0)])
NECK = ob.Table([(1.42, .092, .030, -.108, 2.0), (1.46, .0850, .036, -.099, 2.0), (1.49, .0750, .042, -.090, 2.0), (1.51, .0680, .047, -.0820, 2.05), (1.535, .0610, .053, -.0710, 2.1),
                 (1.56, .0570, .058, -.0630, 2.1), (1.585, .0560, .061, -.0590, 2.1), (1.61, .0580, .061, -.0590, 2.1)])
# Where the hair ends: degrees round from the front, height about the head joint. It covers the tops of her ears.
EDGE_A = [0, 20, 38, 52, 64, 75, 87, 101, 117, 137, 158, 180]
EDGE_Y = [.187, .188, .184, .166, .132, .108, .108, .106, .072, .036, .021, .016]


def f_trunk(p):
    return smin(trunk(p, CARDIGAN), egg(sides(p), (.076, 1.222, .074), (.080, .084, .062)), .085)       # a full bust, set low


def f_yoke(p):
    return smin(f_trunk(p), limb(sides(p), (.030, 1.500, -.034), S + V(-.018, -.022, -.008), .040, .048), .06)


def f_neck(p):
    return trunk(p, NECK)


def f_head(p):
    h = p - J
    q = sides(h)
    d = trunk(h, HEAD)
    d = kit.flesh(d, q, 1.10, 1.0)
    d = smin(d, egg(q, (.041, .086, .050), (.026, .027, .021)), .040)                        # full cheeks
    d = smin(d, egg(h, (0, .0165, .0690), (.018, .014, .015)), .018)
    d = smin(d, egg(h, (0, -.0040, .0360), (.034, .018, .032)), .022)                         # soft under the chin
    d = smin(d, egg(q, (.022, .1390, .0730), (.030, .009, .014)), .022)
    d = smax(d, -egg(q, (.0335, .1190, .1015), (.0230, .0125, .0170)), .014)
    d = smin(d, egg(q, (.0335, .1175, .0665), (.0158, .0130, .0150)), .003)
    d = smin(d, limb(h, (0, .128, .0765), (0, .0850, .0930), .0068, .0106), .012)
    d = smin(d, egg(q, (.0130, .0785, .0865), (.0098, .0082, .0115)), .005)
    d = smin(d, egg(h, (0, .0565, .0790), (.0240, .0088, .0125)), .008)
    d = smin(d, egg(h, (0, .0460, .0785), (.0215, .0095, .0120)), .007)
    d = smax(d, -egg(h, (0, .0345, .0940), (.0170, .0045, .0065)), .010)
    return d


def f_hair(p):
    """Only where she has any: above the hairline and round behind the ears."""
    h = p - J
    a = np.degrees(np.arctan2(np.abs(h[..., 0]), h[..., 2] + .012))
    return np.maximum(trunk(h, HAIR), np.interp(a, EDGE_A, EDGE_Y) - h[..., 1])


def settle(b):
    """She is modelled on the kit's leg and stands on a shorter one: everything between the ankle and the hip comes down with its joints."""
    global R
    old, R = R, ob.Rest(leg=.965, hips=1.04, span=0.90, slope=0.24)
    top, new = old.at["hips"][1], R.at["hips"][1]
    y = b.P[:, 1]
    b.P[:, 1] = np.where(y > top, y + new - top, np.where(y > .08, .08 + (y - .08) * (new - .08) / (top - .08), y))
    b.N = b.normals()
    return R


def hair(b):
    kit.short_hair(b, EDGE_A, EDGE_Y, (0, .10, .25, .46, .70, .90, 1.0), (.2625, .2685), .30)


# ------------------------------------------------------------------ her paint
CLOTH, CLOTH_DARK, THREAD, BUTTON = "#8a4a58", "#5a2c37", "#b57b88", "#cdb79a"
BLOUSE, FLOWER, LEAF = "#e2d9c6", "#a8574f", "#6d7f5a"
SLACK, SLACK_DARK, SLACK_LIGHT = "#524d4c", "#332f2f", "#736c69"
SKIN, SKIN_DARK = "#8f5c42", "#5a3526"
GREY, GREY_DARK, GREY_LIGHT = "#a19c96", "#625c58", "#d6d1ca"


def cardigan_creases():
    c, at = [], kit.trunk_pt
    for a0, y0, a1, y1, d in ((60, 1.330, 34, 1.270, .8), (70, 1.300, 50, 1.200, .8), (118, 1.335, 150, 1.262, .9), (112, 1.300, 140, 1.190, .8)):
        c.append(([at(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 5)], .015, .009 * d))      # out of the armpits
    for a0, y0, a1, y1, d in ((40, 1.150, 34, .930, .9), (64, 1.130, 60, .900, .9), (92, 1.120, 90, .900, .8), (122, 1.120, 126, .890, 1.0), (152, 1.100, 156, .890, .9)):
        c.append(([at(a0 + (a1 - a0) * k, y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 5)], .020, .009 * d))      # long soft folds, hanging
    for a0, a1, y0, d in ((20, 62, 1.128, .8), (70, 112, 1.066, .7)):
        c.append(([at(a, y0 + .008 * math.sin((a - a0) / (a1 - a0) * math.pi)) for a in np.linspace(a0, a1, 5)], .016, .009 * d))      # under the bust, and at the waist
    for t, a0, a1, d in ((.285, -60, 60, 1.0), (.318, -75, 50, 1.1), (.350, -50, 65, .9)):
        c.append(([kit.arm_pt(t + .006 * math.sin(a / 30), a) for a in np.linspace(a0, a1, 5)], .013, .011 * d))
    for t0, a0, t1, a1, d in ((.12, 70, .22, 140, .8), (.40, 20, .50, 80, .8), (.49, 150, .54, 60, .9), (.46, -60, .53, 20, .8)):
        c.append(([kit.arm_pt(t0 + (t1 - t0) * k, a0 + (a1 - a0) * k) for k in np.linspace(0, 1, 5)], .014, .010 * d))
    return c


def slacks_creases():
    c, leg = [], kit.leg_pt
    for y0, a0, a1, d in ((.755, 8, 70, .9), (.715, 14, 66, .7), (.560, -40, 50, .6), (.470, -50, 40, .7)):
        c.append(([leg(a, y0 + .0006 * (a - a0)) for a in np.linspace(a0, a1, 5)], .014, .009 * d))
    for y0, d in ((.545, .9), (.510, 1.0), (.475, .8)):
        c.append(([leg(a, y0 + .006 * math.cos(math.radians(a - 180) * 2)) for a in (118, 150, 180, 210, 242)], .013, .010 * d))
    for y0, a0, a1, d in ((.130, -80, 70, .9), (.092, 20, 190, 1.0), (.175, 130, 280, .7)):
        c.append(([leg(a, y0 + .012 * math.sin(math.radians(a) * 1.5)) for a in np.linspace(a0, a1, 6)], .013, .010 * d))
    return c


def knit(c, u, v):
    """Fine ribs, seen as soft lines up and down."""
    c.times(1 + .055 * np.sin(u * 2 * math.pi) + .03 * np.sin(v * 2 * math.pi))


def paint_cardigan(c, P, N, isle, iu, iv):
    x, y, z = P.T
    ax = np.abs(x)
    c.times(1 + .05 * ob.noise(P, .016, 3) + .04 * ob.noise(P, .0040, 4))
    if isle == "top":
        ang = np.arctan2(x, z + .004)
        knit(c, ang * 26, y / .0105)
        front = z > .0
        half = np.clip((y - kit.OPEN[0]) * kit.OPEN[1], 0, kit.OPEN[2])
        inside = np.clip((half - ax) / .0015 + .5, 0, 1) * front * (y > kit.OPEN[0])
        c.lay(inside, BLOUSE)
        gx, gy = np.mod(x + .011 * np.floor(y / .021), .022) - .011, np.mod(y, .021) - .0105                    # small flowers in rows, every other row set over
        row_ = (np.floor(y / .021) + .5) * .021                                                                  # a whole flower or none under the bound neck
        clear = inside * (row_ + .016 < 1.440 + 7.0 * (x - gx) ** 2)
        c.lay(clear * oval(gx, gy, 0, 0, .0036, .0036, .8), FLOWER, .85)
        c.lay(clear * oval(gx, gy, .0050, -.0028, .0026, .0014, .6), LEAF, .8)
        c.times(1 - .32 * inside * np.clip(1 - (half - ax) / .014, 0, 1))
        neck = 1.440 + 7.0 * x * x
        skin = inside * np.clip((y - neck) / .0015 + .5, 0, 1)
        c.lay(skin, SKIN)
        c.lay(skin * band(y, neck - .001, neck + .0050, .0015), SKIN_DARK, .40)
        c.lay(inside * band(y, neck - .0085, neck, .0012), "#cfc4ac")                                             # its bound neck
        for yb in (1.408, 1.372, 1.336, 1.300):
            c.lay(inside * oval(x, y, 0, yb, .0036, .0036, .35), "#9b8b6e")
        # the ribbed front band, turned back at the neck, and the buttons
        edge = front * (y > 1.02) * (y < 1.47) * band(ax - half, 0, .024, .0012) * (1 - inside)
        low = front * (y <= kit.OPEN[0] + .02) * band(ax, -1, .017, .0012)
        ribs = np.clip(np.maximum(edge, low) + (y > 1.43) * band(np.sqrt(x * x + (z + .030) ** 2 + (y - 1.50) ** 2), .0, .098, .0015) * (1 - inside), 0, 1)
        c.lay(ribs, CLOTH_DARK, .30)
        c.times(1 + .10 * ribs * np.sin(y * 1500))
        c.lay(front * (y > kit.OPEN[0]) * (y < 1.47) * band(ax - half, .0235, .0255, .001) * (1 - inside), CLOTH_DARK, .8)
        c.lay(front * (y <= kit.OPEN[0] + .01) * (band(ax, .0162, .0182, .001) + band(ax, -1, .0010, .001)), CLOTH_DARK, .8)
        for yb in np.arange(1.170, HEM + .03, -.078):
            c.lay(front * oval(x, y, .0085, yb - .0015, .0092, .0092, .4), CLOTH_DARK, .8)
            c.lay(front * oval(x, y, .0085, yb, .0080, .0080, .3), BUTTON)
            c.lay(front * (oval(x, y, .0065, yb, .0012, .0012, .5) + oval(x, y, .0105, yb, .0012, .0012, .5)), "#6f5b40", .9)
        # two patch pockets, a tissue in one of them
        px = ax - .105
        box = front * band(px, -.046, .046, .0015) * band(y, .905, 1.010, .0015)
        inner = front * band(px, -.043, .043, .0015) * band(y, .908, 1.007, .0015)
        c.times(1 + .06 * box)
        c.lay(np.clip(box - inner, 0, 1), CLOTH_DARK, .8)
        c.lay(box * band(y, .990, 1.010, .0012), CLOTH_DARK, .28)
        c.times(1 - .20 * front * band(px, -.046, .046, .003) * band(y, .893, .905, .005))
        c.lay(front * (x > 0) * oval(px, y, .012, 1.0115, .017, .0060, .5) * (y > 1.0085), "#e9e6df")
        # her reading glasses, hanging from a cord
        for sgn in (1, -1):
            q = P * V(sgn, 1, 0)
            c.lay(front * lines(q, curve(V(.088, 1.462, 0), V(.074, 1.400, 0), V(.046, 1.330, 0), V(.034, 1.292, 0)), .0032, .0012), "#2b2422", .9)
            c.lay(front * lines(q, [V(.034, 1.292, 0), V(.034, 1.268, 0), V(.030, 1.2635, 0), V(.009, 1.2635, 0), V(.005, 1.268, 0), V(.005, 1.284, 0), V(.009, 1.2885, 0), V(.034, 1.2895, 0)], .0030, .0010), "#2b2422")
            c.lay(front * band(ax, .0075, .0320, .001) * band(y, 1.2655, 1.2870, .001), "#c9d3d6", .45)
        c.lay(front * band(ax, -1, .0055, .001) * band(y, 1.2835, 1.2865, .001), "#2b2422")
        side = band(z + .006, -.0016, .0016, .001) * (ax > .09) * (y < 1.30)
        c.lay(side, CLOTH_DARK, .5)
        hem = np.clip((HEM + .046 - y) / .0015 + .5, 0, 1)
        c.lay(hem, CLOTH_DARK, .30)
        c.times(1 + .10 * hem * np.sin(ang * 150))
        c.times(1 - .22 * band(y, HEM + .044, HEM + .050, .002))
    else:
        knit(c, iu * 40, iv / .018)
        cuff = np.clip((iv - .850) / .004 + .5, 0, 1) * (iv < .962)
        c.lay(cuff, CLOTH_DARK, .30)
        c.times(1 + .10 * cuff * np.sin(iu * 2 * math.pi * 30))
        c.times(1 - .22 * band(iv, .840, .852, .004))
        c.lay(band(iu, .0, .008, .003) + band(iu, .992, 1.0, .003), CLOTH_DARK, .45)
        c.lay(band(iv, .0, .012, .004), CLOTH_DARK, .15)
        c.lay(iv > .962, "#2a151b")
    return c


def paint_slacks(c, P, N, isle, iu, iv):
    x, y, z = P.T
    ax = np.abs(x)
    lx = ax - HIP[0]
    c.times(1 + .04 * ob.noise(P * V(1, .4, 1), .0045, 7) + .05 * ob.noise(P, .03, 8))
    front = np.clip(N[:, 2] * 2.5, 0, 1)
    c.lay(front * oval(lx, y, .004, KNEE[1] + .01, .050, .075, 1.1), SLACK_LIGHT, .40)
    c.lay(front * band(lx, -.0012, .0024, .002) * (y < .80), SLACK_LIGHT, .30)                         # a sewn crease down the front
    c.lay(band(y, -1, .10, .08), SLACK_DARK, .30)
    c.lay(band(z - .002, -.0016, .0016, .001) * (lx > .03) * (y < .93) + band(z - .004, -.0016, .0016, .001) * (lx < -.02) * (y < .80), SLACK_DARK, .7)
    c.lay(band(ax, -1, .0014, .001) * (y > .80), SLACK_DARK, .7)
    if isle == "leg":
        c.lay(band(iv, .925, .931, .0015), SLACK_DARK, .5)
        c.lay(iv > .975, "#1f1c1c")
    return c


def paint_curls(c, P, N, iu, iv):
    h = P - J
    a = np.degrees(np.arctan2(np.abs(h[:, 0]), h[:, 2] + .012))
    big, small = ob.noise(P, .0130, 5), ob.noise(P, .0065, 6)
    c.times(1 + .22 * big + .20 * small)
    c.lay(np.clip(-.10 - big * .9 - small * .5, 0, 1), GREY_DARK, .60)                                   # between the curls
    c.lay(np.clip(big * .8 + small * .6 - .10, 0, 1), GREY_LIGHT, .70)                                  # and on top of them
    c.lay(np.clip((a - 120) / 50, 0, 1) * np.clip((.10 - h[:, 1]) / .08, 0, 1), GREY_DARK, .40)          # darker at the nape
    c.lay(np.clip(1 - np.abs(a - 58) / 28, 0, 1) * np.clip((.19 - h[:, 1]) / .05, 0, 1), GREY_LIGHT, .35)      # whitest at the temples
    edge = np.interp(a, EDGE_A, EDGE_Y)
    c.lay(np.clip(1 - (h[:, 1] - edge) / .008, 0, 1), GREY_DARK, .55)
    return c


def paint_ear(isle, P, N, iu, iv):
    c = ob.Coat(len(P), SKIN)
    c.lay(np.clip((iv - .50) / .30, 0, 1), SKIN_DARK, .70)
    h = P - J
    c.lay(oval(h[:, 1], h[:, 2], .083, -.014, .0045, .0045, .4), "#d9b45c")                              # a small gold stud
    return c


def paint_shoe(c, p, n):
    """A soft walking shoe: a pale cushioned sole, a strap across."""
    y, z = p[:, 1], p[:, 2]
    c.times(1 + .08 * ob.noise(p, .008, 41))
    c.lay(np.clip(n[:, 1], 0, 1) ** 2 * (z > .09), kit.TOE, .40)
    c.lay(band(z, .040, .070, .0015) * (y > .030), "#2a2523", .8)
    c.lay(band(z, .0405, .0425, .001) * (y > .030) + band(z, .0675, .0695, .001) * (y > .030), kit.TOE, .6)
    c.lay(np.clip((.0225 - y) / .0015 + .5, 0, 1), kit.SOLE)
    c.lay(band(y, .0215, .0240, .001), "#1d1917", .7)
    c.lay(band(y, .0090, .0110, .001), "#8f877a", .8)
    return c


def paint_back(c, iu, iv):
    for u in (.120, .208, .292, .378):
        c.lay(oval(iu, iv, u, .500, .026, .030, 1.0), SKIN_DARK, .30)
    c.lay(band(iu, .55, .92, .06) * (iv < .56), "#b07a62", .45)                                          # the palm is lighter
    return c


def paint_nape(c, x, hy, fwd):
    """Two soft creases round her neck, and the line where the chin meets it."""
    for y0, d in ((-.030, .45), (-.012, .30)):
        c.lay(band(hy - y0 + 1.6 * x * x, -.0014, .0014, .0030) * (fwd > -.02), SKIN_DARK, d)
    return c


# ------------------------------------------------------------------ handed to the kit
HEM = .845
kit.NAME, kit.LEAN, kit.CLEARANCE, kit.STANCE, kit.R = NAME, LEAN, CLEARANCE, STANCE, R
kit.S, kit.E, kit.W, kit.HIP, kit.KNEE, kit.ANKLE, kit.J, kit.UP, kit.FO = S, E, W, HIP, KNEE, ANKLE, J, UP, FO
kit.JACKET, kit.JEANS, kit.ARM, kit.LEG_PIPE, kit.HEAD, kit.HAIR = CARDIGAN, SLACKS, ARM, LEG, HEAD, HAIR
kit.f_trunk, kit.f_yoke, kit.f_neck, kit.f_head, kit.f_hair, kit.hair = f_trunk, f_yoke, f_neck, f_head, f_hair, hair
kit.HEM, kit.ROWS = HEM, [HEM, .892, .945, 1.000, 1.058, 1.116, 1.172, 1.225, 1.275, 1.330, 1.385, 1.430]
kit.NECK, kit.DIP = ((.160, .060, -.114, 0), (.114, .053, -.106, 0), (.074, .045, -.096, .006)), .018
kit.LAID, kit.HANG, kit.ARMPIT = .010, .15, .003
kit.SEAT, kit.TUCK, kit.BUTTOCK = (.888, .868, .853, .840, .828), (.850, .880), ((.080, .880, -.056), (.086, .086, .066))
kit.BOOT, kit.HAND, kit.LONG = (1, 1, 0), 1.0, 1.11
kit.PALM = [(.041, .0215, .0245, 0, -.002), (-.019, .0225, .0325, .001, .000), (-.052, .0225, .0425, .003, .002), (-.086, .0190, .0450, .001, .001), (-.103, .0155, .0435, -.002, .000)]
kit.FINGERS = ((.0325, .072, .0113, .06), (.0110, .079, .0117, .01), (-.0106, .074, .0113, -.03), (-.0312, .058, .0102, -.08))
kit.TIP = (1.10, 1, .96, .74)
kit.THUMB = ((-.008, -.027, .022), (.030, .026, .020), (.0158, .0138, .0122, .0085))
kit.SHOE = [(-.056, .028, .072, .004), (-.046, .0375, .104, .000), (-.008, .0400, .118, .000), (.036, .0420, .104, .007), (.078, .0480, .083, .006),
            (.122, .0530, .0680, .000), (.164, .0505, .0580, .000), (.194, .0360, .0465, .004), (.206, .0170, .0310, .012)]
kit.EDGE = ob.Table([(-.10, 200, 200), (.014, 200, 200), (.024, 164, 164), (.040, 135, 135), (.070, 118, 118), (.100, 103, 103), (.110, 74, 74), (.134, 63, 63), (.166, 52, 52), (.182, 38, 38), (.189, 10, 10), (.196, 0, 0), (.26, 0, 0)])
kit.NAPE, kit.SHADE, kit.NAIL = .130, .50, "#c79d8a"
kit.OPEN = (1.195, .42, .058)
kit.CLOTH, kit.DENIM, kit.SKIN, kit.SKIN_DARK, kit.BLUSH = CLOTH, SLACK, SKIN, SKIN_DARK, "#94503f"
kit.HAIR_C = GREY
kit.LEATHER, kit.SOLE, kit.WELT, kit.TOE = "#3b3532", "#cfc7b8", "#8f877a", "#5b534e"
kit.FACE = dict(kit.FACE, blush=.55, lash=.75, lash_wide=.0007, open=.0050, shut=.0034, brow=[(-.0195, .1392), (-.0110, .1412), (.0010, .1418), (.0125, .1398), (.0215, .1350)],
                brow_wide=[.0046, .0044, .0014], brow_colour="#453d3a", iris=("#1c100a", "#3f2817", "#5c3d24"), lips=("#86413f", "#a55853", "#c98479"), lip=(.0066, .0096, .90),
                lines=.60, under="#754634", light="#b07a5c", bridge="#b57e64", crease="#4a281d", lid="#a06c52", rim="#3a2018", nostril="#2b140e")
kit.jacket_creases, kit.jeans_creases, kit.paint_cloth, kit.paint_denim, kit.paint_hair, kit.paint_other = cardigan_creases, slacks_creases, paint_cardigan, paint_slacks, paint_curls, paint_ear
kit.paint_boot, kit.paint_back, kit.paint_nape = paint_shoe, paint_back, paint_nape


def far_keep(P):
    neck = band(P[:, 1], 1.395, 1.475, .015) * (np.abs(P[:, 0]) < .085) * (P[:, 2] > -.01)                # the round neck of the blouse and the turned-back bands
    return np.maximum(kit.keep_shape(P, EDGE_A, EDGE_Y, .805, .895), .92 * neck)


kit.far_keep = far_keep
build, hidden, paint = kit.build, kit.hidden, kit.paint
main = kit.main

if __name__ == "__main__":
    main()
