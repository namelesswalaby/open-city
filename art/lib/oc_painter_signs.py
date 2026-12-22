"""Painted signs: our own drawn letters, sign panels, small emblems and old wall paint, for oc_painter's sheets.

walaby, 2026-12-22, on the signs whose letters were modelled as strokes: "good I hate those blocky ass signs, they make
sense for old businesses but even then it should be on a sign panel and look more detailed". So a sign is a panel with its
name painted on it, and the letters have weight and shape. Every letter here is drawn from the numbers in this file: no
font file is read, nothing is traced. oc_painter.py has the sheet, the brushes and the model (Sheet, Region, Skin).

    import oc_painter as op, oc_painter_signs as sg
    r = sheet.place(700, 90, 7.3, 0.94, name="Patel Pharmacy sign")      # a piece, in metres
    sg.write(r, "Patel Pharmacy", "roman", 3.6, 0.3, 0.45)       # -> the letters as a mask, to fill, shade, gild
    sg.panel(r, "gilt", "Patel Pharmacy", tint="#22523a", sub="Prescriptions", emblem="mortar")      # a whole sign

FACES     roman and slab (capitals with serifs), gothic and poster (heavy, plain), deco (thin, high waisted), casual (a
          sign-writer's quick brush), round (new, small letters too), script (joined up, one brush stroke a word).
STYLES    gilt, raised (painted to look raised), painted, script, deco, box (a new lit box), plain (new, matt), hand
          (somebody did it themselves), tolet. STYLES says which decade each is from and what shape its panel has.
"""
import math

import numpy as np

import oc_painter as op
from oc_painter import mix, ramp, rgb


# ---------------------------------------------------------------- the letters
def _arc(cx, cy, rx, ry, a0, a1, n=None):
    n = n or max(6, int(abs(a1 - a0) / 11))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _through(pts, step=7):
    """A smooth line through the points; a point with a third number is a corner."""
    out, run = [], []
    runs = []
    for p in pts:
        run.append(p[:2])
        if len(p) > 2 and len(run) > 1:
            runs.append(run)
            run = [p[:2]]
    if len(run) > 1:
        runs.append(run)
    for run in runs:
        q = [run[0]] + run + [run[-1]]
        for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
            for i in range(step):
                t = i / step
                out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
        out.append(run[-1])
    return out


# A letter: how wide it is (its height is 1), and its strokes. V: an upright at x from y0 to y1. H: a bar at y from x0 to
# x1, with beaks "d" (down) or "u" (up) or "b" (both) on a serif face. D: a slope, 1 for a thick one. C: a curve; "S" on
# one keeps its spine fat. x and y run 0 to 1 inside the letter's box and the weight is kept inside the box.
_SS = _through([(.95, .80), (.80, .95), (.5, 1), (.2, .94), (.05, .76), (.17, .60), (.5, .52), (.85, .41), (.98, .24), (.82, .06), (.5, 0), (.18, .05), (.02, .22)])
CAPS = {
    "A": (.78, [("D", 0, 0, .5, 1, 0), ("D", .5, 1, 1, 0, 1), ("H", .30, .2, .8, "")]),
    "B": (.68, [("V", 0, 0, 1), ("C", [(0, 1), (.45, 1)] + _arc(.45, .765, .46, .235, 90, -90) + [(0, .53)]), ("C", [(0, .53), (.5, .53)] + _arc(.5, .265, .5, .265, 90, -90) + [(0, 0)])]),
    "C": (.72, [("C", _arc(.5, .5, .5, .5, 42, 318))]),
    "D": (.74, [("V", 0, 0, 1), ("C", [(0, 1), (.4, 1)] + _arc(.4, .5, .6, .5, 90, -90) + [(0, 0)])]),
    "E": (.60, [("V", 0, 0, 1), ("H", 1, 0, .95, "d"), ("H", .52, 0, .8, "b"), ("H", 0, 0, 1, "u")]),
    "F": (.57, [("V", 0, 0, 1), ("H", 1, 0, 1, "d"), ("H", .5, 0, .82, "b")]),
    "G": (.76, [("C", _arc(.5, .5, .5, .5, 42, 300) + [(1, .16)]), ("V", 1, 0, .46), ("H", .43, .55, 1, "")]),
    "H": (.74, [("V", 0, 0, 1), ("V", 1, 0, 1), ("H", .51, 0, 1, "")]),
    "I": (.0, [("V", .5, 0, 1)]),
    "J": (.52, [("V", 1, .3, 1), ("C", [(1, .36)] + _arc(.5, .30, .5, .30, 0, -165))]),
    "K": (.74, [("V", 0, 0, 1), ("D", .02, .36, .95, 1, 0), ("D", .30, .60, 1, 0, 1)]),
    "L": (.56, [("V", 0, 0, 1), ("H", 0, 0, 1, "u")]),
    "M": (.92, [("V", 0, 0, 1), ("V", 1, 0, 1), ("D", 0, 1, .5, .06, 1), ("D", .5, .06, 1, 1, 0)]),
    "N": (.76, [("V", 0, 0, 1), ("V", 1, 0, 1), ("D", 0, 1, 1, 0, 1)]),
    "O": (.78, [("C", _arc(.5, .5, .5, .5, 0, 360))]),
    "P": (.65, [("V", 0, 0, 1), ("C", [(0, 1), (.45, 1)] + _arc(.45, .725, .55, .275, 90, -90) + [(0, .45)])]),
    "Q": (.78, [("C", _arc(.5, .5, .5, .5, 0, 360)), ("D", .52, .30, 1.04, -.12, 1)]),
    "R": (.70, [("V", 0, 0, 1), ("C", [(0, 1), (.45, 1)] + _arc(.45, .74, .5, .26, 90, -90) + [(0, .48)]), ("D", .42, .50, 1, 0, 1)]),
    "S": (.64, [("S", _SS)]),
    "T": (.66, [("V", .5, 0, 1), ("H", 1, 0, 1, "D")]),
    "U": (.74, [("V", 0, .3, 1), ("V", 1, .3, 1), ("C", [(0, .36)] + _arc(.5, .34, .5, .34, 180, 360) + [(1, .36)])]),
    "V": (.76, [("D", 0, 1, .5, 0, 1), ("D", .5, 0, 1, 1, 0)]),
    "W": (1.08, [("D", 0, 1, .27, 0, 1), ("D", .27, 0, .5, 1, 0), ("D", .5, 1, .73, 0, 1), ("D", .73, 0, 1, 1, 0)]),
    "X": (.76, [("D", 0, 1, 1, 0, 1), ("D", 0, 0, 1, 1, 0)]),
    "Y": (.74, [("D", 0, 1, .5, .40, 1), ("D", .5, .40, 1, 1, 0), ("V", .5, 0, .44)]),
    "Z": (.66, [("H", 1, 0, 1, "l"), ("H", 0, 0, 1, "u"), ("D", 0, 0, 1, 1, 1)]),
    "0": (.66, [("C", _arc(.5, .5, .5, .5, 0, 360))]),
    "1": (.30, [("V", 1, 0, 1), ("D", 0, .74, 1, 1, 0)]),
    "2": (.62, [("C", _through([(.03, .72), (.14, .92), (.5, 1), (.88, .88), (.95, .68), (.70, .40), (.08, .03)])), ("H", 0, 0, 1, "u")]),
    "3": (.62, [("C", _through([(.05, .80), (.2, .95), (.5, 1), (.85, .9), (.9, .72), (.75, .56), (.42, .53, 1), (.8, .47), (1, .26), (.85, .06), (.5, 0), (.18, .05), (.02, .2)]))]),
    "4": (.68, [("V", .75, 0, 1), ("D", 0, .28, .72, 1, 0), ("H", .27, 0, 1, "")]),
    "5": (.62, [("H", 1, .12, .92, ""), ("D", .08, .5, .15, 1, 1), ("C", _through([(.08, .52), (.45, .64), (.85, .52), (1, .3), (.85, .07), (.48, 0), (.15, .06), (.02, .2)]))]),
    "6": (.66, [("C", _arc(.5, .30, .5, .30, 0, 360)), ("C", _through([(.0, .30), (.1, .68), (.4, .95), (.85, .98)]))]),
    "7": (.60, [("H", 1, 0, 1, "l"), ("D", .2, 0, 1, .97, 1)]),
    "8": (.66, [("C", _arc(.5, .76, .43, .24, 0, 360)), ("C", _arc(.5, .265, .5, .265, 0, 360))]),
    "9": (.66, [("C", _arc(.5, .70, .5, .30, 0, 360)), ("C", _through([(1, .70), (.9, .32), (.6, .05), (.15, .02)]))]),
    "&": (.84, [("C", _through([(1, .0), (.62, .34), (.26, .72), (.24, .90), (.45, 1), (.65, .88), (.58, .70), (.18, .46), (0, .24), (.12, .06), (.38, 0), (.70, .12), (.95, .48)]))]),
    "?": (.56, [("C", _through([(.03, .76), (.15, .94), (.5, 1), (.88, .90), (.97, .72), (.78, .54), (.52, .42), (.5, .30)])), ("P", .5, 0)]),
    "'": (.0, [("V", .5, .70, 1)]), ".": (.0, [("P", .5, 0)]), ",": (.0, [("P", .5, 0), ("D", .2, -.16, .7, .06, 0)]), "-": (.34, [("H", .47, 0, 1, "")]), "/": (.4, [("D", 0, 0, 1, 1, 0)]),
    "$": (.64, [("S", _SS), ("V", .5, -.1, 1.1)]),
}
X_ = .70                    # small letters' height
_bowl = ("c", _arc(.5, .5, .5, .5, 0, 360))
SMALL = {
    "a": (.60, [_bowl, ("V", 1, 0, X_)]), "b": (.60, [_bowl, ("V", 0, 0, 1.04)]), "c": (.54, [("c", _arc(.5, .5, .5, .5, 45, 315))]), "d": (.60, [_bowl, ("V", 1, 0, 1.04)]),
    "e": (.60, [("c", _arc(.5, .5, .5, .5, 0, 318)), ("h", .5, 0, 1)]), "f": (.40, [("C", [(.38, .3), (.38, .72)] + _arc(.95, .74, .57, .28, 180, 95)), ("V", .38, 0, .6), ("h", 1, 0, .95)]),
    "g": (.60, [_bowl, ("V", 1, 0, X_), ("C", [(1, .1), (1, -.06)] + _arc(.5, -.06, .5, .24, 0, -150))]), "h": (.57, [("V", 0, 0, 1.04), ("c", [(0, .5)] + _arc(.5, .55, .5, .45, 170, 0) + [(1, .3)]), ("V", 1, 0, .36)]),
    "i": (0, [("V", .5, 0, X_), ("P", .5, .88)]), "j": (.12, [("V", 1, 0, X_), ("P", 1, .88), ("C", [(1, .1), (1, -.1), (.6, -.28), (-1, -.3)])]),
    "k": (.56, [("V", 0, 0, 1.04), ("D", 0, .22, .95, X_, 1), ("D", .25, .40, 1, 0, 1)]), "l": (0, [("V", .5, 0, 1.04)]),
    "m": (.96, [("V", 0, 0, X_), ("c", [(0, .5)] + _arc(.25, .6, .25, .4, 170, 0) + [(.5, .3)]), ("V", .5, 0, .36), ("c", [(.5, .5)] + _arc(.75, .6, .25, .4, 170, 0) + [(1, .3)]), ("V", 1, 0, .36)]),
    "n": (.57, [("V", 0, 0, X_), ("c", [(0, .5)] + _arc(.5, .55, .5, .45, 170, 0) + [(1, .3)]), ("V", 1, 0, .36)]), "o": (.62, [_bowl]),
    "p": (.60, [_bowl, ("V", 0, -.3, X_)]), "q": (.60, [_bowl, ("V", 1, -.3, X_)]), "r": (.36, [("V", 0, 0, X_), ("c", [(0, .5)] + _arc(.75, .45, .75, .53, 170, 75))]),
    "s": (.50, [("s", _SS)]), "t": (.40, [("V", .38, .2, .92), ("h", 1, 0, 1), ("C", [(.38, .3)] + _arc(.9, .22, .52, .22, 180, 275))]),
    "u": (.57, [("V", 1, 0, X_), ("V", 0, .25, X_), ("c", [(0, .5)] + _arc(.5, .45, .5, .45, 180, 360) + [(1, .5)])]), "v": (.58, [("D", 0, X_, .5, 0, 1), ("D", .5, 0, 1, X_, 1)]),
    "w": (.88, [("D", 0, X_, .27, 0, 1), ("D", .27, 0, .5, X_, 1), ("D", .5, X_, .73, 0, 1), ("D", .73, 0, 1, X_, 1)]), "x": (.58, [("D", 0, X_, 1, 0, 1), ("D", 0, 0, 1, X_, 1)]),
    "y": (.58, [("D", 0, X_, .5, 0, 1), ("D", .20, -.3, 1, X_, 1)]), "z": (.52, [("h", 1, 0, 1), ("h", 0, 0, 1), ("D", 0, .04, 1, X_ - .04, 1)]),
}
# Joined writing, the points the brush goes through, in the small letters' height; the last number is how far on the next starts.
SCRIPT = {
    "a": ([(.80, .90), (.48, 1), (.14, .62), (.16, .16), (.40, 0), (.70, .35), (.90, 1, 1), (.80, .25), (.96, 0), (1.22, .28)], 1.22),
    "b": ([(.40, 1.2), (.56, 1.9), (.38, 2.1), (.22, 1.6), (.12, .35), (.36, 0), (.72, .30), (.70, .80), (.55, .92), (.70, .72), (1.02, .74)], 1.02),
    "c": ([(.74, .82), (.50, 1), (.15, .62), (.20, .12), (.48, 0), (.88, .30)], .88),
    "d": ([(.80, .90), (.48, 1), (.14, .62), (.16, .16), (.40, 0), (.74, .45), (1.10, 2.1, 1), (.84, .28), (.98, 0), (1.24, .28)], 1.24),
    "e": ([(.30, .42), (.64, .74), (.50, 1), (.18, .70), (.20, .14), (.48, 0), (.84, .30)], .84),
    "f": ([(.42, .9), (.78, 1.75), (.66, 2.1), (.42, 1.6), (.16, -.2), (.04, -.85), (.20, -1), (.36, -.6), (.30, -.05), (.74, .30)], .76),
    "g": ([(.80, .90), (.48, 1), (.14, .62), (.16, .16), (.40, 0), (.70, .35), (.90, 1, 1), (.62, -.6), (.32, -1), (.10, -.80), (.55, -.20), (1.16, .28)], 1.16),
    "h": ([(.42, 1.2), (.62, 1.95), (.44, 2.1), (.27, 1.5), (.04, 0, 1), (.32, .72), (.62, 1), (.76, .74), (.66, .22), (.80, 0), (1.08, .28)], 1.08),
    "i": ([(.32, 1, 1), (.20, .25), (.34, 0), (.62, .28)], .62),
    "j": ([(.36, 1, 1), (.06, -.65), (-.22, -1), (-.40, -.78), (.05, -.15), (.58, .28)], .58),
    "k": ([(.42, 1.2), (.62, 1.95), (.44, 2.1), (.27, 1.5), (.04, 0, 1), (.34, .70), (.66, 1), (.72, .74), (.34, .54, 1), (.58, .16), (.80, 0), (1.08, .28)], 1.08),
    "l": ([(.40, 1.0), (.62, 1.9), (.46, 2.1), (.28, 1.5), (.14, .30), (.30, 0), (.62, .28)], .62),
    "m": ([(.22, .95, 1), (.10, 0, 1), (.36, .75), (.58, 1), (.68, .74), (.54, 0, 1), (.80, .75), (1.02, 1), (1.14, .74), (1.03, .20), (1.17, 0), (1.45, .28)], 1.45),
    "n": ([(.22, .95, 1), (.10, 0, 1), (.36, .75), (.60, 1), (.72, .74), (.61, .20), (.75, 0), (1.03, .28)], 1.03),
    "o": ([(.68, .92), (.44, 1), (.14, .60), (.17, .12), (.42, 0), (.72, .40), (.68, .84), (.50, .94), (.64, .72), (.98, .76)], .98),
    "p": ([(.28, .95, 1), (-.05, -1, 1), (.28, .60), (.56, 1), (.80, .70), (.66, .12), (.42, 0), (.30, .16), (.62, .04), (1.06, .28)], 1.06),
    "q": ([(.80, .90), (.48, 1), (.14, .62), (.16, .16), (.40, 0), (.70, .35), (.90, 1, 1), (.60, -1), (.80, -.70), (1.10, .28)], 1.10),
    "r": ([(.16, .60), (.32, 1.14), (.40, .92), (.68, .94), (.58, .50), (.56, .15), (.70, 0), (.96, .28)], .96),
    "s": ([(.26, .55), (.50, 1.12), (.54, .78), (.70, .34), (.48, 0), (.18, .10), (.44, .06), (.90, .28)], .90),
    "t": ([(.42, 1.1), (.56, 1.7, 1), (.24, .30), (.38, 0), (.68, .28)], .68),
    "u": ([(.24, .95, 1), (.12, .25), (.28, 0), (.58, .35), (.78, .95, 1), (.68, .22), (.82, 0), (1.10, .28)], 1.10),
    "v": ([(.12, .80), (.24, 1), (.30, .50), (.36, 0), (.68, .55), (.72, .95), (.70, .76), (1.0, .78)], 1.0),
    "w": ([(.24, .95, 1), (.14, .25), (.28, 0), (.56, .40), (.66, .90, 1), (.60, .20), (.74, 0), (1.02, .55), (1.08, .95), (1.04, .76), (1.34, .78)], 1.34),
    "x": ([(.10, .84), (.26, 1), (.42, .45), (.66, 0), (.96, .28)], .96),
    "y": ([(.24, .95, 1), (.12, .25), (.28, 0), (.58, .35), (.78, .95, 1), (.52, -.6), (.24, -1), (.04, -.80), (.48, -.20), (1.06, .28)], 1.06),
    "z": ([(.14, .80), (.40, 1), (.62, .82), (.14, .06, 1), (.40, .10), (.62, -.10), (.45, -.8), (.20, -1), (.12, -.75), (.90, .28)], .90),
}
KERN = {a: v for v, pairs in ((-.11, "AV VA AT TA AY YA LT LY TO AW WA PA FA Ta Te To Tr Ty Ya Yo Va We Wa LV"), (-.05, "OA AO RT RY KO OV VO OY YO CO DA AC Ra Fa Fo Fe Pa Po Pe r. AG AS TT")) for a in pairs.split()}
# thick: an upright's weight. thin: a bar's. hair: a thin slope's. gap: between letters. foot: a serif's (reach, height), in the letter's height.
FACES = {
    "roman": dict(thick=.185, thin=.070, hair=.080, gap=.235, foot=(.085, .050), bracket=.06, space=.30, wide=1.0),
    "slab": dict(thick=.210, thin=.125, hair=.150, gap=.225, foot=(.075, .110), bracket=.0, space=.32, wide=1.06),
    "gothic": dict(thick=.205, thin=.170, hair=.195, gap=.115, foot=None, space=.30, wide=1.0),
    "poster": dict(thick=.250, thin=.180, hair=.230, gap=.085, foot=None, space=.26, wide=.86),
    "deco": dict(thick=.110, thin=.090, hair=.095, gap=.16, foot=None, space=.36, wide=1.02, waist=.16),
    "casual": dict(thick=.165, thin=.130, hair=.140, gap=.12, foot=None, space=.32, wide=.96, slant=.16, wobble=.018, round=True),
    "daub": dict(thick=.150, thin=.140, hair=.145, gap=.15, foot=None, space=.34, wide=.98, wobble=.045, round=True),
    "round": dict(thick=.165, thin=.150, hair=.150, gap=.130, foot=None, space=.30, wide=1.0, round=True, small=True),
    "light": dict(thick=.105, thin=.098, hair=.100, gap=.150, foot=None, space=.32, wide=1.04, small=True),
    "stencil": dict(thick=.200, thin=.160, hair=.190, gap=.14, foot=None, space=.32, wide=.98),
}


def _kern(two):
    return KERN.get(two, 0) - (.06 if two[0] in "Cc" and len(two) > 1 else 0)


def _flat_w(ch, f):
    g = (SMALL if f.get("small") else CAPS).get(ch) or CAPS.get(ch.upper())
    if ch == " " or g is None:
        return f["space"]
    w = g[0] * f["wide"]
    return max(w, f["thick"] * (1.0 if g[0] == 0 else 1.6))


def _case(text, f):
    return text if f.get("small") else text.upper()


def width(text, face="gothic"):
    """How wide `text` is for letters one high."""
    if face == "script":
        return _script(text)[1]
    f = FACES[face]
    t = _case(text, f)
    return sum(_flat_w(c, f) for c in t) + f["gap"] * (len(t) - 1) + sum(_kern(a + b) for a, b in zip(t, t[1:]))


def _strip(pts, half):
    """A line with a weight at every point, as four-cornered pieces."""
    p = np.array(pts, np.float64)
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1) * np.asarray(half)[:, None]
    a, b = p + n, p - n
    return [(a[i], a[i + 1], b[i + 1], b[i]) for i in range(len(p) - 1)]


def _weights(pts, tx, hy, spine=False):
    d = np.gradient(np.array(pts, np.float64), axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    w = np.hypot(tx * d[:, 1], hy * d[:, 0])
    if spine:
        u = np.linspace(-1, 1, len(w))
        w = np.maximum(w, tx * 1.04 * np.exp(-(u / .42) ** 2))
    return w / 2


def _letter(ch, f):
    """(its pieces with four corners, its discs), one high, from x = 0; and how wide."""
    g = (SMALL if f.get("small") else CAPS).get(ch) or CAPS.get(ch.upper())
    w = _flat_w(ch, f)
    quads, discs = [], []
    if g is None or ch == " ":
        return quads, discs, w
    tx, hy, hair, foot, rnd = f["thick"], f["thin"], f["hair"], f["foot"], f.get("round")
    if g is SMALL.get(ch) and tx > .15:
        tx *= .93
    X = lambda x: tx / 2 + x * (w - tx)
    lift = f.get("waist", 0.0)

    def Y(y, top=1.0):
        if lift and ch not in "CGOQSU0":                             # a high waist
            y = y * (.5 + lift) / .5 if y < .5 else 1 - (1 - y) * (.5 - lift) / .5
        return hy / 2 + y * (top - hy)

    def serif(x, y, half):
        if not foot:
            return
        r, t = half + foot[0], foot[1]
        s = 1 if y < .5 else -1
        quads.append(((x - r, y), (x + r, y), (x + r, y + s * t), (x - r, y + s * t)))
        b = f["bracket"]
        if b:
            quads.append(((x - half - b, y + s * t), (x + half + b, y + s * t), (x + half, y + s * (t + b)), (x - half, y + s * (t + b))))

    def beak(x, y, way, inward):
        if foot:
            t, h = max(foot[1], hy * .8), .15 if f["bracket"] else .20
            for s in ((1, -1) if way == "b" else (1,) if way == "u" else (-1,)):
                quads.append(((x, y), (x - inward * t, y), (x - inward * t * .75, y + s * (h * (.6 if way == "b" else 1) + hy / 2)), (x, y + s * (h * (.6 if way == "b" else 1) + hy / 2))))
    for st in g[1]:
        k = st[0]
        if k == "V":
            _, x, y0, y1 = st
            t = tx * (.52 if foot and f["bracket"] and ch in "N" or (foot and f["bracket"] and ch == "M" and x == 0) else 1)
            c = X(x)
            if t != tx:
                c += (t - tx) / 2 * (1 if x == 0 else -1)
            if rnd:
                quads.append(((c - t / 2, y0 + t / 2), (c + t / 2, y0 + t / 2), (c + t / 2, y1 - t / 2), (c - t / 2, y1 - t / 2)))
                discs += [(c, y0 + t / 2, t / 2), (c, y1 - t / 2, t / 2)]
            else:
                quads.append(((c - t / 2, y0), (c + t / 2, y0), (c + t / 2, y1), (c - t / 2, y1)))
            for y in (y0, y1):
                if y in (0, 1) and not (ch in "G$'") and not (ch == "N" and x == 1 and y == 0):
                    serif(c, y, t / 2)
        elif k in "Hh":
            y = Y(st[1], X_ if k == "h" else 1.0)
            x0, x1 = st[2] * w, st[3] * w
            if ch == "A" and foot:
                x0, x1 = .16 * w, .84 * w
            if rnd:
                x0, x1 = x0 + hy / 2, x1 - hy / 2
                discs += [(x0, y, hy / 2), (x1, y, hy / 2)]
            quads.append(((x0, y - hy / 2), (x1, y - hy / 2), (x1, y + hy / 2), (x0, y + hy / 2)))
            way = st[4] if len(st) > 4 else ""
            if way in ("d", "u", "b"):
                beak(x1, y, way, 1)
            if way in ("D", "l"):
                beak(x0, y, "d", -1)
            if way == "D":
                beak(x1, y, "d", 1)
        elif k == "D":
            _, x0, y0, x1, y1, fat = st
            t = tx * .95 if fat else hair
            a, b = X(x0), X(x1)
            if rnd:
                e = np.array([b - a, y1 - y0])
                e = e / np.hypot(*e) * t * .3
                p, q = np.array([a, y0]) + e, np.array([b, y1]) - e
                p[1], q[1] = np.clip(p[1], y0 if y0 < 0 else t / 2, 1 - t / 2), np.clip(q[1], y1 if y1 < 0 else t / 2, 1 - t / 2)
                quads += _strip([p, q], [t / 2, t / 2])
                discs += [(p[0], p[1], t / 2), (q[0], q[1], t / 2)]
            else:
                h = t / 2 * math.hypot(b - a, y1 - y0) / max(abs(y1 - y0), 1e-6)
                h = min(h, t * 1.2)
                quads.append(((a - h, y0), (a + h, y0), (b + h, y1), (b - h, y1)))
                for x, y in ((a, y0), (b, y1)):
                    if y in (0, 1) and not (ch in "AVWNMYK17Z4&,/" and ((ch == "A" and y == 1) or (ch in "VWNMZ174,/" and y == 0) or ch in "NMZ174,/" or (ch == "W" and .4 < x / w < .6))):
                        serif(x, y, h * .8)
        elif k in "CcSs":
            top = X_ if k in "cs" else 1.0
            pts = [(X(x), Y(y, top)) for x, y in st[1]]
            half = _weights(pts, tx, hy if k != "s" else hy * .95, k in "Ss")
            quads += _strip(pts, half)
            run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(pts), axis=0).T))])
            shut = math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < .01
            discs += [(a, b, h * .99) for (a, b), h, t in zip(pts, half, run) if shut or min(t, run[-1] - t) > h]     # (a heavy bend folds over itself: these fill it)
            if rnd:
                discs += [(pts[0][0], pts[0][1], half[0]), (pts[-1][0], pts[-1][1], half[-1])]
            if foot and ch in "CGS":
                x, y = pts[0]
                quads.append(((x - .01, y - .1), (x + half[0] * 1.1, y - .1), (x + half[0] * 1.1, y + .2 - .02 * (ch == "S")), (x + half[0] * .5, y + .2 - .02 * (ch == "S"))))
                if ch == "S":
                    x, y = pts[-1]
                    quads.append(((x + .01, y + .1), (x - half[-1] * 1.1, y + .1), (x - half[-1] * 1.1, y - .18), (x - half[-1] * .5, y - .18)))
        elif k == "P":
            x, y = X(st[1]), st[2]
            r = max(tx, hy) * .56
            if rnd or st[2] > 0:
                discs.append((x, y + r, r))
            else:
                quads.append(((x - r, y), (x + r, y), (x + r, y + 2 * r), (x - r, y + 2 * r)))
    return quads, discs, w


def _script(text, thick=.105, thin=.042, slant=.34):
    """Joined writing one capital high: (pieces, width, discs). Capitals are the brush's, leaning; the rest is one line a word."""
    quads, discs, x = [], [], 0.0
    s = 1 / 2.1
    f = dict(FACES["gothic"], thick=thick * 1.28, thin=thin * 1.25, hair=thin * 1.5, wide=1.04)

    def lean(q):
        return tuple((a + b * slant, b) for a, b in q)

    def brush(pts):
        if len(pts) < 2:
            return
        p = np.array(_through(pts, 9))
        d = np.gradient(p, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
        down = np.clip(-d[:, 1] * .9 + .1, 0, 1) ** .8
        down = np.convolve(np.pad(down, 3, mode="edge"), np.ones(7) / 7, "valid")
        half = (thin + (thick - thin) * down) / 2
        q = np.stack([p[:, 0] + p[:, 1] * slant, p[:, 1]], 1)
        quads.extend(_strip(q, half))
        discs.extend((q[i][0], q[i][1], half[i]) for i in range(0, len(q), 2))
    for word in text.split(" "):
        line, dots = [], []
        for i, ch in enumerate(word):
            if ch in SCRIPT:
                pts, on = SCRIPT[ch]
                if not line:
                    line.append((x - .02, .12 * s))
                line += [(x + p[0] * s, p[1] * s) + tuple(p[2:]) for p in pts]
                if ch in "ij":
                    dots.append((x + .36 * s, 1.42 * s))
                if ch == "t":
                    brush([(x + .12 * s, 1.12 * s), (x + .84 * s, 1.18 * s)])
                if ch == "x":
                    brush([(x + .78 * s, 1 * s), (x + .06 * s, 0)])
                x += on * s
            else:
                brush(line)
                line = []
                a, b, w = _letter(ch, f)
                quads.extend(lean([(p[0] + x, p[1]) for p in q]) for q in a)
                discs.extend((p[0] + x + p[1] * slant, p[1], p[2]) for p in b)
                x += w + (.05 if i + 1 < len(word) and word[i + 1] in SCRIPT else .13)
                if ch in "TPFVWY":
                    x -= .12
        brush(line)
        discs.extend((a + b * slant, b, thick * .55) for a, b in dots)
        x += .24
    return quads, x - .24 + .2, discs


def _lay(r, quads, discs, mask):
    """Fill pieces given in the region's metres."""
    sx, sy = r.nx / r.mw, r.ny / r.mh
    for q in quads:
        q = np.asarray(q, np.float64)
        px, py = q[:, 0] * sx, r.ny - q[:, 1] * sy
        c0, c1 = max(0, int(px.min())), min(r.nx, int(px.max()) + 2)
        r0, r1 = max(0, int(py.min())), min(r.ny, int(py.max()) + 2)
        if c1 <= c0 or r1 <= r0:
            continue
        gx, gy = np.arange(c0, c1)[None, :] + .5, np.arange(r0, r1)[:, None] + .5
        inside, other = None, None
        for i in range(4):
            j = (i + 1) % 4
            side = (px[j] - px[i]) * (gy - py[i]) - (py[j] - py[i]) * (gx - px[i])
            inside = side >= -1e-6 if inside is None else inside & (side >= -1e-6)
            other = side <= 1e-6 if other is None else other & (side <= 1e-6)
        mask[r0:r1, c0:c1] = np.maximum(mask[r0:r1, c0:c1], inside | other)
    for x, y, rad in discs:
        cx, cy, a, b = x * sx, r.ny - y * sy, rad * sx, rad * sy
        c0, c1 = max(0, int(cx - a)), min(r.nx, int(cx + a) + 2)
        r0, r1 = max(0, int(cy - b)), min(r.ny, int(cy + b) + 2)
        if c1 <= c0 or r1 <= r0:
            continue
        gx, gy = np.arange(c0, c1)[None, :] + .5, np.arange(r0, r1)[:, None] + .5
        mask[r0:r1, c0:c1] = np.maximum(mask[r0:r1, c0:c1], ((gx - cx) / a) ** 2 + ((gy - cy) / b) ** 2 <= 1)


def write(r, text, face, cx, base, height, arch=0.0, stretch=1.0, track=0.0):
    """`text` as a mask: its middle at cx, standing on `base`, capitals `height` metres high. arch: how far the middle of
    the line rises (metres). stretch: letters wider (over 1) or narrower. track: extra space between letters."""
    mask = np.zeros((r.ny, r.nx), np.float32)
    quads, discs = [], []
    if face == "script":
        q, total, d = _script(text)
        quads, discs = q, d
        slant = 0
    else:
        f = FACES[face]
        t = _case(text, f)
        slant = f.get("slant", 0)
        x = 0.0
        for i, ch in enumerate(t):
            q, d, w = _letter(ch, f)
            wob = f.get("wobble", 0)
            up, big, tip = (r.rng.normal(0, wob) for _ in range(3)) if wob else (0, 0, 0)
            fix = lambda a, b: (x + a * (1 + big) + b * (slant + tip * 1.5), up + b * (1 + big))
            quads += [tuple(fix(*p) for p in p4) for p4 in q]
            discs += [(*fix(a, b), c) for a, b, c in d]
            x += w + f["gap"] + track + _kern(t[i:i + 2])
        total = x - f["gap"] - track
    left = cx - (total + slant * .5) * height * stretch / 2
    half = total * height * stretch / 2

    def put(a, b):
        px = left + a * height * stretch
        return (px, base + b * height + (arch * (1 - ((px - cx) / max(half, 1e-6)) ** 2) if arch else 0))
    _lay(r, [[put(*p) for p in q] for q in quads], [(*put(a, b), c * height) for a, b, c in discs], mask)
    return mask


# ---------------------------------------------------------------- what a sign-writer does with letters
def moved(r, mask, dx, dy):
    """The mask moved by metres, without coming round the other side."""
    ox, oy = int(round(dx * r.nx / r.mw)), int(round(-dy * r.ny / r.mh))
    out = np.zeros_like(mask)
    h, w = mask.shape
    if abs(ox) < w and abs(oy) < h:
        out[max(0, oy):h + min(0, oy), max(0, ox):w + min(0, ox)] = mask[max(0, -oy):h + min(0, -oy), max(0, -ox):w + min(0, -ox)]
    return out


def fat(r, mask, by):
    """The mask grown all round, for an outline."""
    out = mask.copy()
    for k in range(16):
        a = k * math.pi / 8
        out = np.maximum(out, moved(r, mask, math.cos(a) * by, math.sin(a) * by))
    return out


def soft(r, mask, by):
    out = np.zeros_like(mask)
    for k in range(12):
        a = k * math.pi / 6
        out += moved(r, mask, math.cos(a) * by * (.5 + .5 * (k % 2)), math.sin(a) * by * (.5 + .5 * (k % 2)))
    return out / 12


def block_shade(r, mask, dx, dy, colour, alpha=1.0):
    """The solid shade behind a letter, down to one side."""
    n = max(2, int(math.hypot(dx * r.nx / r.mw, dy * r.ny / r.mh)))
    m = np.zeros_like(mask)
    for k in range(1, n + 1):
        m = np.maximum(m, moved(r, mask, dx * k / n, dy * k / n))
    r.fill(colour, m, alpha)


def raise_letters(r, mask, colour, edge, lit="#fff6d8", dark="#2a1a10", cast=True):
    """Letters painted to look as if they stood off the board: their shadow on it, a lit edge above and to the left, a dark
    one below and to the right, and a body lighter at the top."""
    if cast:
        r.shade(soft(r, moved(r, mask, edge * 2.6, -edge * 3.0), edge * 1.6) * (1 - mask), "#1a120e", .85)
        block_shade(r, mask, edge * 1.4, -edge * 1.6, mix(colour, "#120a06", .74))
    r.fill(colour, mask)
    lo, hi = (float(r.Y[np.where(mask.any(axis=1))[0]].min()), float(r.Y[np.where(mask.any(axis=1))[0]].max())) if mask.any() else (0, 1)
    t = np.clip((r.Y - lo) / max(hi - lo, 1e-3), 0, 1)
    r.light(mask * ramp(t, .55, 1.0), lit, .30)
    r.shade(mask * (1 - ramp(t, .0, .5)), dark, .30)
    r.fill(lit, mask * (1 - moved(r, mask, edge, -edge)), .80)
    r.fill(dark, mask * (1 - moved(r, mask, -edge, edge)), .62)


def gild(r, mask, edge, cast=True):
    raise_letters(r, mask, "#d2a04a", edge, lit="#fff0b4", dark="#5a3812", cast=cast)
    r.fill("#8a5f28", mask * (r.noise(.05, .03, 2) > .80), .30)


# ---------------------------------------------------------------- emblems, in a circle of radius s round (x, y)
def _e(r, x, y, s):
    B = lambda a, b, c, d: r.box(x + a * s, y + b * s, x + c * s, y + d * s)
    O = lambda a, b, c, d=None: r.oval(x + a * s, y + b * s, c * s, (c if d is None else d) * s)
    L = lambda a, b, c, d, w: r.line(x + a * s, y + b * s, x + c * s, y + d * s, w * s)
    P = lambda *p: r.poly([(x + a * s, y + b * s) for a, b in p])
    return B, O, L, P


def emblem(r, kind, x, y, s, ink, ground):
    """One small picture in one colour, the holes in the ground's."""
    B, O, L, P = _e(r, x, y, s)
    m, cut = np.zeros((r.ny, r.nx), np.float32), None
    any_ = lambda *a: np.clip(sum(np.broadcast_to(q, m.shape) for q in a), 0, 1)
    if kind == "mortar":
        m, cut = any_(P((-.75, .15), (.75, .15), (.5, -.65), (-.5, -.65)), B(-.9, .12, .9, .32), B(-.55, -.9, .55, -.72), L(.1, .3, .65, .95, .22)), None
    elif kind == "tooth":
        m, cut = any_(O(-.35, .35, .5, .5), O(.35, .35, .5, .5), P((-.82, .3), (.82, .3), (.5, -.9), (.2, -.9), (0, -.2), (-.2, -.9), (-.5, -.9))), None
    elif kind == "cup":
        m, cut = any_(P((-.7, .3), (.5, .3), (.3, -.6), (-.5, -.6)), O(.6, -.05, .32), B(-.85, -.85, .7, -.7), L(-.35, .5, -.25, .95, .1), L(.1, .5, .2, .95, .1)), O(.6, -.05, .16) * (1 - B(-1, -1, .45, 1))
    elif kind == "slice":
        m, cut = P((-.8, .6), (.8, .6), (0, -.95)), any_(O(-.25, .2, .16), O(.28, .25, .15), O(.02, -.25, .14), B(-.7, .42, .7, .48))
    elif kind == "ring":
        m, cut = O(0, 0, .9), any_(O(0, 0, .3), L(-.5, .4, -.35, .55, .08), L(.4, .45, .55, .3, .08), L(.55, -.2, .6, -.4, .08), L(-.6, -.2, -.5, -.42, .08), L(0, -.65, .2, -.6, .08), L(-.1, .7, .1, .65, .08))
    elif kind == "key":
        m, cut = any_(O(-.5, 0, .42), B(-.2, -.11, .95, .11), B(.45, -.45, .6, 0), B(.72, -.38, .88, 0)), O(-.55, 0, .19)
    elif kind == "scissors":
        m, cut = any_(L(-.45, -.45, .55, .9, .2), L(.45, -.45, -.55, .9, .2), O(-.5, -.6, .34), O(.5, -.6, .34)), any_(O(-.5, -.6, .17), O(.5, -.6, .17))
    elif kind == "shoe":
        m, cut = P((-.85, .55), (-.2, .55), (.1, .05), (.8, -.2), (.95, -.5), (-.85, -.5)), any_(B(-.85, -.38, .95, -.31), L(-.12, .28, .1, .36, .07), L(0, .1, .22, .18, .07))
    elif kind == "boot":
        m, cut = P((-.45, .95), (.25, .95), (.2, .0), (.85, -.35), (.9, -.72), (-.5, -.72), (-.35, .1)), any_(B(-.5, -.60, .9, -.53), B(-.45, .72, .25, .78))
    elif kind == "book":
        m, cut = any_(P((-.95, .5), (-.05, .35), (-.05, -.6), (-.95, -.45)), P((.95, .5), (.05, .35), (.05, -.6), (.95, -.45))), any_(L(-.8, .22, -.2, .12, .06), L(-.8, -.02, -.2, -.12, .06), L(.8, .22, .2, .12, .06), L(.8, -.02, .2, -.12, .06))
    elif kind == "fish":
        m, cut = any_(O(-.12, 0, .72, .42), P((.45, 0), (.98, .48), (.98, -.48))), any_(O(-.55, .1, .08), L(-.3, .3, -.3, -.3, .06))
    elif kind == "wrench":
        m, cut = any_(L(-.5, -.5, .45, .45, .26), O(.55, .55, .38), O(-.6, -.6, .3)), any_(P((.55, .55), (1.1, .75), (.75, 1.1)), O(-.6, -.6, .12))
    elif kind == "bolt":
        m = P((.15, 1), (-.55, -.1), (-.05, -.1), (-.2, -1), (.55, .2), (.05, .2))
    elif kind == "flower":
        m, cut = any_(*[O(.42 * math.cos(a), .25 + .42 * math.sin(a), .3) for a in np.arange(6) * math.pi / 3], L(0, .1, 0, -1, .1), O(.3, -.6, .3, .13)), O(0, .25, .2)
    elif kind == "camera":
        m, cut = any_(B(-.9, -.55, .9, .4), B(-.35, .35, .35, .65)), any_(O(0, -.07, .36), O(.65, .2, .08)) - O(0, -.07, .2)
    elif kind == "dice":
        m, cut = B(-.72, -.72, .72, .72), any_(*[O(a, b, .15) for a, b in ((-.4, .4), (.4, .4), (0, 0), (-.4, -.4), (.4, -.4))])
    elif kind == "button":
        m, cut = O(0, 0, .85), any_(*[O(a, b, .13) for a, b in ((-.25, .25), (.25, .25), (-.25, -.25), (.25, -.25))], O(0, 0, .70) - O(0, 0, .62))
    elif kind == "glasses":
        m, cut = any_(O(-.5, 0, .44), O(.5, 0, .44), B(-.2, .02, .2, .16), L(-.9, .1, -1, .4, .1), L(.9, .1, 1, .4, .1)), any_(O(-.5, 0, .30), O(.5, 0, .30))
    elif kind == "clock":
        m, cut = O(0, 0, .9), any_(O(0, 0, .72) - L(0, 0, 0, .55, .13) - L(0, 0, .38, -.15, .13)) > .5
        cut = cut.astype(np.float32)
    elif kind == "anchor":
        m, cut = any_(L(0, .6, 0, -.8, .18), L(-.4, .35, .4, .35, .16), O(0, .72, .25), (O(0, -.15, .8) - O(0, -.15, .6)) * (r.Y < y - .25 * s)), O(0, .72, .11)
    elif kind == "note":
        m = any_(O(-.45, -.6, .3, .23), O(.45, -.42, .3, .23), L(-.2, -.6, -.2, .75, .13), L(.7, -.42, .7, .93, .13), P((-.26, .55), (.76, .75), (.76, 1), (-.26, .8)))
    elif kind == "disc":
        m, cut = O(0, 0, .92), any_(O(0, 0, .07), O(0, 0, .74) - O(0, 0, .70), O(0, 0, .56) - O(0, 0, .52))
    elif kind == "phone":
        m, cut = B(-.42, -.9, .42, .9), any_(B(-.32, -.6, .32, .68), O(0, -.75, .08))
    elif kind == "cone":
        m, cut = any_(P((-.45, 0), (.45, 0), (0, -1)), O(0, .25, .5), O(0, .68, .3)), any_(L(-.4, -.02, .1, -.75, .05), L(.4, -.02, -.1, -.75, .05))
    elif kind == "scales":
        m = any_(B(-.07, -.8, .07, .8), B(-.8, .5, .8, .62), B(-.4, -.95, .4, -.78), P((-1, -.1), (-.4, -.1), (-.55, -.32), (-.85, -.32)), P((1, -.1), (.4, -.1), (.55, -.32), (.85, -.32)), L(-.7, .55, -.98, -.1, .05), L(-.7, .55, -.42, -.1, .05), L(.7, .55, .98, -.1, .05), L(.7, .55, .42, -.1, .05))
    elif kind == "mug":
        m, cut = any_(B(-.6, -.8, .35, .45), O(.42, -.15, .38), O(-.4, .5, .28), O(-.05, .6, .3), O(.25, .5, .24)), any_(O(.45, -.15, .2) * (r.X > x + .36 * s), B(-.38, -.6, -.28, .25), B(-.02, -.6, .08, .25))
    elif kind == "car":
        m, cut = any_(B(-.95, -.35, .95, .1), P((-.6, .1), (-.35, .5), (.35, .5), (.65, .1)), O(-.55, -.38, .25), O(.55, -.38, .25)), any_(O(-.55, -.38, .11), O(.55, -.38, .11), P((-.42, .12), (-.27, .4), (-.04, .4), (-.04, .12)), P((.45, .12), (.27, .4), (.05, .4), (.05, .12)))
    elif kind == "wheat":
        m = any_(L(0, -1, 0, .7, .09), *[P((0, a), (.45 * k, a + .35), (.12 * k, a + .42)) for a in (-.5, -.15, .2, .5) for k in (1, -1)])
    elif kind == "star":
        m = P(*[((.95 if k % 2 == 0 else .4) * math.sin(k * math.pi / 5), (.95 if k % 2 == 0 else .4) * math.cos(k * math.pi / 5)) for k in range(10)])
    elif kind == "guitar":
        m, cut = any_(O(-.1, -.5, .45), O(-.02, -.08, .33), L(0, 0, .3, 1, .14), B(.16, .78, .48, .98)), O(-.05, -.3, .13)
    elif kind == "piano":
        m, cut = B(-.9, -.6, .9, .6), any_(*[B(a, -.6, a + .05, .6) for a in (-.55, -.2, .15, .5)]) - any_(*[B(a - .1, 0, a + .15, .6) for a in (-.55, -.2, .15, .5)])
    elif kind == "drop":
        m, cut = any_(O(0, -.3, .58), P((-.52, -.05), (.52, -.05), (0, .98))), O(-.22, -.35, .12, .2)
    elif kind == "house":
        m, cut = any_(P((-.95, .05), (.95, .05), (0, .9)), B(-.68, -.8, .68, .1)), any_(B(-.16, -.8, .2, -.15), B(-.5, -.3, -.28, 0))
    elif kind == "robot":
        m, cut = any_(B(-.65, -.6, .65, .5), B(-.05, .5, .05, .8), O(0, .85, .14), B(-.85, -.25, -.7, .2), B(.7, -.25, .85, .2)), any_(O(-.28, .12, .17), O(.28, .12, .17), B(-.35, -.4, .35, -.26))
    elif kind == "cards":
        m, cut = any_(P((-.8, -.6), (-.3, .8), (.3, .6), (-.2, -.8)), B(-.05, -.8, .75, .6)), any_(P((.35, .3), (.55, -.1), (.35, -.5), (.15, -.1)))
    elif kind == "hat":
        m, cut = any_(O(0, -.35, .95, .25), P((-.5, -.3), (-.42, .6), (.42, .6), (.5, -.3))), B(-.5, -.18, .5, -.02)
    elif kind == "bow":
        m, cut = any_(P((0, 0), (-.95, .55), (-.95, -.55)), P((0, 0), (.95, .55), (.95, -.55)), O(0, 0, .22)), None
    elif kind == "cross":
        m = any_(B(-.28, -.85, .28, .85), B(-.85, -.28, .85, .28))
    elif kind == "chair":
        m = any_(B(-.55, -.15, .55, .08), L(-.5, 0, -.62, .95, .14), L(-.45, -.1, -.6, -.95, .13), L(.45, -.1, .6, -.95, .13), B(-.6, .5, -.1, .85))
    elif kind == "bird":
        m = any_(O(-.05, -.1, .6, .35), O(.5, .3, .25), P((.7, .38), (1, .25), (.7, .2)), P((-.4, -.05), (-1, .4), (-.75, -.2)), P((-.3, .1), (.2, .15), (-.35, .85)))
    m = np.broadcast_to(m, (r.ny, r.nx)).astype(np.float32)
    r.fill(ink, m)
    if cut is not None:
        r.fill(ground, np.clip(np.broadcast_to(cut, m.shape), 0, 1) * m)
    return m


# ---------------------------------------------------------------- panels
def frame_of(r, colour, w, sunk=True):
    """A run of molding round the edge: a flat, a round, and the step down to the board, mitred."""
    e = np.minimum(np.minimum(r.X, r.mw - r.X), np.minimum(r.Y, r.mh - r.Y))
    top, left = (r.mh - r.Y) <= e + 1e-6, r.X <= e + 1e-6
    bottom = r.Y <= e + 1e-6
    face = np.where(top, 1.0, np.where(bottom, -1.0, np.where(left, .45, -.45))).astype(np.float32)
    m = (e < w).astype(np.float32)
    r.fill(colour, m)
    t = np.clip(e / w, 0, 1)
    turn = np.where(t < .28, .0, np.where(t < .70, np.cos((t - .28) / .42 * math.pi), -1.0))      # which way that bit of the section looks
    lit = turn * face
    r.light(m * np.clip(lit, 0, 1), "#fff0d0", .42)
    r.shade(m * np.clip(-lit, 0, 1), "#20140e", .62)
    r.shade(m * (np.abs(t - .28) < .05), "#20140e", .5)
    if sunk:                                                         # the molding's shadow on the board
        r.shade((1 - m) * (1 - ramp(r.mh - r.Y, w, w + .07)) * (e >= w), "#20140e", .6)
        r.shade((1 - m) * (1 - ramp(r.X, w, w + .04)) * (e >= w), "#20140e", .35)


def bolts(r, inset, colour="#6e6a62", rad=.022, n=2):
    for x in np.linspace(inset, r.mw - inset, max(2, n)):
        for y in (inset, r.mh - inset):
            r.shade(r.oval(x + .008, y - .012, rad * 1.4, rad * 1.4), "#1a1410", .6)
            r.fill(colour, r.oval(x, y, rad, rad))
            r.fill("#d8d2c4", r.oval(x - rad * .3, y + rad * .3, rad * .4, rad * .4), .8)
            r.drip(x, y - rad, r.rng.uniform(.08, .25), .02, "#8a4a26", .5)


def boards_(r, colour, n, vary=.03):
    """Planks: joins along the board, each plank its own tone, some grain."""
    for k in range(n):
        m = r.box(0, r.mh * k / n, r.mw, r.mh * (k + 1) / n)
        r.fill(mix(colour, "#ffffff" if r.rng.random() < .5 else "#6a5a46", r.rng.uniform(0, vary * 2)), m)
        if k:
            r.shade(r.box(0, r.mh * k / n - .006, r.mw, r.mh * k / n + .006), "#3a2c20", .55)


def wear(r, colour, amount, line="#4a3022"):
    """Years: patches gone pale, flakes down to what is under, runs from the top, dirt along the foot."""
    r.mottle(1.1, .3, .05 + .07 * amount)
    r.fill(mix(colour, "#efe4cc", .5), ramp(r.noise(1.2, .35, 3), .55, .85), .22 * amount)
    n = r.noise(.09, .05, 3)
    edge = 1 - ramp(np.minimum(r.Y, np.minimum(r.X, r.mw - r.X)), 0, .22)
    r.fill("#a79a82", (n > .86 - .10 * amount - .10 * edge * amount) * 1.0, .75 * min(1, amount * 1.3))
    for _ in range(int(r.mw * 1.6 * amount)):
        r.drip(r.rng.uniform(.05, r.mw - .05), r.mh * r.rng.uniform(.75, 1), r.rng.uniform(.25, .8) * r.mh, r.rng.uniform(.02, .05), line, r.rng.uniform(.12, .32))
    r.shade(1 - ramp(r.Y, 0, .16), "#4a3a2c", .28 * amount)


def rule(r, y, x0, x1, t, colour, alpha=1.0, gem=False):
    r.fill(colour, r.box(x0, y - t / 2, x1, y + t / 2), alpha)
    if gem:
        c = (x0 + x1) / 2
        r.fill(colour, r.poly([(c - .05, y), (c, y + .035), (c + .05, y), (c, y - .035)]), alpha)


STYLES = {          # the shape of the panel, how it is lit at night (lighting() has the last word), how worn
    "gilt": ("arch", "lamps", .5), "raised": ("cap", "lamps", .55), "painted": ("flat", "lamps", .6), "script": ("ears", "lamps", .4), "deco": ("step", "neon", .3),
    "box": ("box", "box", .1), "plain": ("flat", "box", .08), "hand": ("flat", "lamp", .9), "tolet": ("flat", "dark", 1.0)}
INKS = {"red": "#a3241c", "navy": "#22386a", "green": "#1f6146", "plum": "#6b2a60", "brown": "#74421c"}


def fitted(text, face, room, most):
    return min(most, room / width(text, face))


def panel(r, style, text, tint, sub="", mark="", face=None, ghost="", body=None, seed=0, top=None):
    """A whole sign on the piece: its board, border, name, line of trade, emblem and wear. body: how high the board is
    without its shaped top. top: the shape's own line, [(share of the width, height), ...], for a border that follows it."""
    H, W = body or r.mh, r.mw
    age = STYLES[style][2]
    ink = mix(tint, "#000000", .15)
    pick = np.random.default_rng(seed)

    def name(face, most, room, cx, up):
        h = fitted(text, face, room, most)
        small = FACES[face].get("small")
        wider = min(1.12 if small else 1.24, max(1, .90 * room / h / width(text, face)))       # a short name on a long board: wider letters, then room between
        track = min(.05 if small else .11, max(0, (.84 * room / h / wider - width(text, face)) / max(1, len(text) - 1)))
        return write(r, text, face, cx, up - h / 2, h, track=track, stretch=wider), h
    pad = .13
    es = min(.21, H * .25)
    left = pad + (2 * es + .16 if mark else 0) + .06                 # room kept at both ends when there is a picture
    both = mark and W - 2 * left > width(text, face or "gothic") * .30
    low = .15 if sub else 0
    mid = H / 2 + (.075 if sub else 0)

    def pictures(ink, ground, disc=None):
        for x in ([pad + es + .05, W - pad - es - .05] if both else [pad + es + .05]):
            if disc is not None:
                r.fill(disc, r.oval(x, H / 2, es * 1.12, es * 1.12))
            emblem(r, mark, x, H / 2, es * (.76 if disc is not None else .95), ink, ground)
    room = W - 2 * left if (both or not mark) else W - left - pad - .10
    cx = W / 2 if (both or not mark) else left + room / 2

    def trade(face, colour, h=.105, y=None, track=.12, clear=None):
        if sub:
            h = min(h, room * .92 / (width(sub, face) + track * len(sub)))
            m = write(r, sub, face, cx, (pad + .045 if y is None else y), h, track=track)
            if clear is not None:                                    # a tail of the name's hangs here: cleared round these
                r.fill(clear, fat(r, m, .022))
            r.fill(colour, m)
    if style in ("gilt", "raised"):
        dark = mix(tint, "#0c0a0a", .62 if style == "gilt" else .30)
        ground = dark if style == "gilt" else mix("#e9dcbc", tint, .06)
        r.fill(ground)
        r.mottle(.9, .25, .10)
        wear(r, ground, age * (.7 if style == "gilt" else 1))
        if r.mh > H + .01:                                           # the shaped top: a fan and a band
            c = W / 2
            r.fill(mix(tint, "#000000", .25), r.box(0, H - .02, W, r.mh))
            for k in range(-6, 7):
                a = math.radians(90 - k * 13)
                r.fill("#c99a48", r.line(c, H - .02, c + math.cos(a) * .24, H - .02 + math.sin(a) * .24, .016), .9)
            r.fill("#c99a48", r.oval(c, H - .02, .075, .075) * (r.Y > H - .02))
            for s in (-1, 1):
                for k in range(3):
                    r.fill("#c99a48", r.oval(c + s * (.42 + .17 * k), H + .06 - .012 * k, .05 - .008 * k, .028), .8)
        f = Sub(r, 0, 0, W, H)
        frame_of(f, tint if style == "raised" else mix(tint, "#000000", .12), .085)
        gold = "#cf9f4c"
        for e, t in ((.105, .014),):
            r.fill(gold, (r.box(e, e, W - e, H - e) - r.box(e + t, e + t, W - e - t, H - e - t)), .9)
        for x in (.150, W - .150):                                   # corners
            for y in (.150, H - .150):
                r.fill(gold, r.oval(x, y, .03, .03))
        fc = face or "roman"
        m, h = name(fc, .52 if not sub else .385, room - .06, cx, mid + (.02 if sub else 0))
        if style == "gilt":
            gild(r, m, h * .030)
            pictures(gold, dark)
            trade("roman", "#dcb768", .095, pad + .025)
        else:
            raise_letters(r, m, mix(tint, "#ffffff", .06), h * .040, lit=mix(tint, "#fff2d8", .72))
            pictures(tint, ground)
            trade("roman", mix(tint, "#1a1010", .4), .095, pad + .025)
    elif style == "painted":
        kind = pick.integers(3)
        ground = ["#ecdfc0", mix(tint, "#141010", .18), "#d9b45c"][kind] if tint else "#ecdfc0"
        letters = [mix(tint, "#000000", .05), "#f3e6c4", mix(tint, "#000000", .45)][kind]
        shade_ = [mix(ground, "#5a4632", .55), mix(tint, "#000000", .70), "#f6ead0"][kind]
        boards_(r, ground, 3, .02)
        if ghost:
            g = fitted(ghost, "slab", W - .5, .5)
            r.fill(mix(ground, "#4a3a2c", .5), write(r, ghost, "slab", W / 2, H / 2 - g / 2 + .03, g), .30)
        fc = face or ["poster", "gothic", "slab"][kind]
        m, h = name(fc, .55 if not sub else .41, room - .10, cx, mid)
        block_shade(r, m, h * .085, -h * .085, shade_)
        r.fill(letters, m)
        r.light(m * (1 - moved(r, m, h * .02, -h * .02)), "#ffffff", .25)
        trade("casual", letters, .125, pad - .005, .06)
        if sub:
            half = min(room, width(sub, "casual") * .125 + .3) / 2 + .1
            for s in (-1, 1):
                rule(r, pad + .06, *sorted((cx + s * half, cx + s * max(half, room / 2 - .06))), .018, letters, .8)
        pictures(letters, ground)
        wear(r, ground, age)
        e, t = .095, .020
        r.fill(letters if kind != 1 else "#d9b45c", r.box(e, e, W - e, H - e) - r.box(e + t, e + t, W - e - t, H - e - t), .85)
        frame_of(r, tint, .065)
        bolts(r, .032, n=max(2, int(W / 1.6)), rad=.014)
    elif style == "script":
        kind = pick.integers(3)
        ground = [mix(tint, "#ffffff", .08), "#f1e7cf", mix(tint, "#f4e9d2", .72)][kind]
        letters = ["#fbf0d6", mix(tint, "#b01c14", .25), mix(tint, "#000000", .1)][kind]
        r.fill(ground)
        r.mottle(1.0, .3, .05)
        h = min(.66 if not sub else .54, (room - .2) / width(text, "script"))
        up = r.mh * .5 - h * .42 + (.09 if sub else .01)
        m = write(r, text, "script", cx, up, h)
        r.shade(moved(r, m, h * .05, -h * .06), "#2a1a12", .55)
        half = width(text, "script") * h / 2
        if not sub:                                                  # a tail under the name
            q = _through([(cx - half * .72, up - .085), (cx, up - .13), (cx + half * .8, up - .055), (cx + half * .5, up - .10)], 14)
            sw = np.zeros_like(m)
            _lay(r, _strip(q, .018 * np.sin(np.linspace(.12, math.pi - .05, len(q))) + .004), [], sw)
            r.fill(letters, sw)
        r.fill(letters, m)
        trade("gothic", letters, .095, pad - .03, .30, clear=ground)
        pictures(letters, ground)
        wear(r, ground, age)
        over = np.interp(r.X[0] / W, [p[0] for p in top], [H + p[1] for p in top])[None, :] if top else r.mh
        d = np.minimum(np.minimum(r.X, W - r.X), np.minimum(r.Y, over - r.Y))
        for e, t, c in ((0, .05, "#b9b2a4"), (.075, .014, letters)):
            r.fill(c, (d >= e) & (d < e + t), .9)
        r.fill(tint, (d >= .012) & (d < .042))
        for x in np.linspace(.3, W - .3, max(2, int(W / 2.2))):
            r.fill("#8a8378", r.oval(x, .062, .012, .012))
    elif style == "deco":
        ground = mix(tint, "#0d0c10", .72)
        r.fill(ground)
        t = np.clip(r.Y / r.mh, 0, 1)
        r.light(ramp(np.sin((r.X + r.Y * .6) * 1.7), .55, 1) * .5, "#9fb4c0", .16)       # black glass
        for x in np.arange(W / 2 % 1.2, W, 1.2):
            r.shade(r.box(x - .004, 0, x + .004, r.mh), "#000000", .7)
        steel = "#c9c6bc"
        for y, th in ((.07, .022), (.115, .010), (H - .07, .022), (H - .115, .010)):
            rule(r, y, .0, W, th, steel)
            r.shade(r.box(0, y - th / 2 - .012, W, y - th / 2), "#000000", .6)
        if r.mh > H + .01:
            for k in range(-4, 5):
                r.fill(steel, r.box(W / 2 + k * .07 - .012, H - .02, W / 2 + k * .07 + .012, r.mh - .03 - abs(k) * .022))
        for s in (-1, 1):                                            # three lines at each end
            for k in range(3):
                x = W / 2 + s * (W / 2 - .05 - .035 * k)
                r.fill(steel, r.box(x - .006, .15, x + .006, H - .15), .8)
        m, h = name(face or "deco", .50 if not sub else .39, room - .16, cx, mid + (.01 if sub else 0))
        r.shade(moved(r, m, .012, -.016), "#000000", .8)
        r.fill("#f2e6c6", m)
        r.light(m * (1 - moved(r, m, .006, -.008)), "#ffffff", .5)
        trade("deco", "#d8b768", .09, .15, .30)
        pictures("#d8b768", ground)
        wear(r, ground, age * .6)
        r.fill(tint, r.box(0, 0, W, r.mh) - r.box(.028, .028, W - .028, r.mh - .028))
    elif style == "box":
        ground = "#ede6d1"                                           # (pale plastic)
        kind = pick.integers(3)
        col = mix(tint, "#ffffff", .02)
        r.fill(ground)
        fc = face or ["round", "gothic", "round"][kind]
        if kind == 1:                                                # a colour band with the name let out of it
            r.fill(col, r.box(0, H * .20 if sub else H * .12, W, H * .88))
            m, h = name(fc, .46 if not sub else .38, room - .1, cx, H * (.54 if sub else .5))
            r.fill("#fbf6e8", m)
            if sub:
                trade("round", ink, .10, .035, .05)
            if mark:
                pictures(col, "#fbf6e8", disc="#fbf6e8")
        else:
            m, h = name(fc, .56 if not sub else .44, room - .1, cx, mid + (.02 if fc == "round" else 0))
            if kind == 2:
                r.fill("#fbf6e8", fat(r, m, .022))
                r.fill(mix(tint, "#e8a030", .6), moved(r, fat(r, m, .012), .016, -.018))
            r.fill(col, m)
            trade("round", mix(tint, "#e06a20", .35), .115, .11, .04)
            if mark:
                pictures("#fbf6e8", col, disc=col)
        for x in np.arange(1.8, W - .5, 1.8):                        # the plastic's joins
            r.shade(r.box(x - .005, 0, x + .005, H), "#6a6458", .35)
        r.shade(ramp(r.noise(.7, .16, 2), .62, .9), "#a89a78", .14)
        r.drip(W * pick.uniform(.2, .8), H, .5, .05, "#7a6a50", .22)
    elif style == "plain":
        kind = pick.integers(3)
        ground = [mix(tint, "#17181a", .72), "#e7e2d6", mix(tint, "#ffffff", .04)][kind]
        letters = ["#efe9da", mix(tint, "#101010", .45), "#f7f0de"][kind]
        r.fill(ground)
        r.mottle(1.4, .4, .025)
        if kind == 0:                                                # stained slats
            boards_(r, ground, 5, .02)
        m, h = name(face or ("light" if kind != 2 else "round"), .54 if not sub else .42, room - .1, cx, mid + .02)
        r.shade(moved(r, m, .010, -.014), "#000000", .45 if kind else .7)
        r.fill(letters, m)
        trade("light", letters, .105, .13, .06)
        pictures(letters, ground)
        r.shade(1 - ramp(r.Y, 0, .12), "#3a3028", .22)
        r.fill(tint, r.box(0, 0, W, H) - r.box(.030, .030, W - .030, H - .030))
        r.raised(0, 0, W, H, .010)
    elif style in ("hand", "tolet"):
        ground = "#e6dcc4" if style == "hand" else "#cfc4a8"
        boards_(r, ground, 2 if style == "hand" else 3, .05)
        r.fill("#8a7352", ramp(np.sin(r.Y * 95 + r.noise(1.2, .08, 2) * 16), .72, 1.0) * r.noise(.8, .1, 2), .30)       # grain coming through
        if ghost:                                                    # the last tenant's name, painted out and coming back
            g = fitted(ghost, "slab", W - .45, .52)
            m = write(r, ghost, "slab", W / 2, H / 2 - g / 2 + .02, g)
            r.fill(mix(ground, "#3f4d58", .8), m * (.35 + .65 * r.noise(.5, .2, 2)), .42)
        ink2 = mix(tint, "#000000", .2)
        if style == "tolet":                                         # a newer notice tacked over it
            w = min(W - .3, 1.75)
            r.shade(r.box(W / 2 - w / 2 + .02, .13, W / 2 + w / 2 + .03, H - .15, .02), "#2a1c12", .5)
            r.fill("#efe9d8", r.box(W / 2 - w / 2, .15, W / 2 + w / 2, H - .13))
            wear(r, ground, .8)
            m = write(r, text, "poster", W / 2, .33 if sub else .24, .32 if sub else .40)
            r.fill("#a3241c", m)
            if sub:
                r.fill("#3a342c", write(r, sub, "gothic", W / 2, .20, .075, track=.10))
        else:
            m, h = name(face or "daub", .54 if not sub else .41, room - .08, cx, mid)
            r.fill(ink2, m, .93)
            r.fill(ground, m * (r.noise(.16, .02, 2) > .70), .45)     # a dry brush
            for x in np.where(m[int(r.ny * .55)] > 0)[0][::max(1, int(r.nx / 9))]:
                r.drip(x / r.nx * W, H / 2 - h * .3, .16, .012, ink2, .8)
            trade("daub", mix(INKS["red"], tint, .3), .125, pad - .02, .02)
            pictures(ink2, ground)
            wear(r, ground, age)
        r.fill(tint, r.box(0, 0, W, H) - r.box(.055, .055, W - .055, H - .055), .92)
        r.raised(0, 0, W, H, .018)
        r.raised(.055, .055, W - .055, H - .055, .012, sunk=True)
        bolts(r, .028, "#8a8378", .013, n=max(2, int(W / 1.3)))
    return ground


class Sub(op.Region):
    """Part of a piece, to be painted as if it were a piece (metres from the big one's bottom left)."""

    def __init__(self, r, x0, y0, x1, y1):
        c0, c1 = int(round(x0 / r.mw * r.nx)), int(round(x1 / r.mw * r.nx))
        r0, r1 = int(round((1 - y1 / r.mh) * r.ny)), int(round((1 - y0 / r.mh) * r.ny))
        self.sheet, self.mw, self.mh, self.wrap, self.rng = r.sheet, x1 - x0, y1 - y0, False, r.rng
        self.px = r.px[r0:r1, c0:c1]
        self.ny, self.nx = self.px.shape[:2]
        self.X = ((np.arange(self.nx) + 0.5) / self.nx * self.mw).astype(np.float32)[None, :]
        self.Y = ((self.ny - np.arange(self.ny) - 0.5) / self.ny * self.mh).astype(np.float32)[:, None]


def hanging(r, style, text, tint, mark):
    """The small board that hangs out over the walk: its picture and one short word."""
    old = style in ("gilt", "raised", "deco", "painted")
    ground = mix(tint, "#0c0a0a", .55) if old else "#eee4cc"
    ink = "#dcb05c" if old else mix(tint, "#000000", .1)
    r.fill(ground)
    r.mottle(.4, .3, .06)
    W, H = r.mw, r.mh
    if mark:
        emblem(r, mark, W / 2, H * (.60 if text else .5), min(W, H) * (.24 if text else .34), ink, ground)
    if text:
        f = "roman" if old else "round"
        h = fitted(text, f, W * .76, H * (.17 if mark else .30))
        r.fill(ink, write(r, text, f, W / 2, H * (.13 if mark else .5) - (0 if mark else h / 2), h))
    e = .035
    r.fill(ink, r.box(e, e, W - e, H - e) - r.box(e + .014, e + .014, W - e - .014, H - e - .014))
    wear(r, ground, .4)
    r.fill(tint, r.box(0, 0, W, H) - r.box(.022, .022, W - .022, H - .022))
    r.raised(0, 0, W, H, .012)


def wall_paint(r, text, brick_colour, face="slab", ghost="", seed=0, sub=""):
    """A name painted straight on a side wall long ago: its own ground of thin old paint, worn through to the bricks, the
    courses showing, an older name coming up under it."""
    op.brick(r, brick_colour)
    pick = np.random.default_rng(seed)
    W, H = r.mw, r.mh
    kind = pick.integers(3)
    paint = ["#d9ceb0", "#2f3d44", "#d9ceb0"][kind]
    ink = [mix(INKS[["red", "navy", "green"][pick.integers(3)]], "#3a3430", .25), "#e2d6b6", "#3c3a38"][kind]
    thin = np.clip(.62 + .9 * (r.noise(1.3, .8, 3) - .35), 0, 1) * ramp(r.noise(.16, .09, 3), .22, .46)
    edge = ramp(np.minimum(np.minimum(r.X, W - r.X), np.minimum(r.Y, H - r.Y)) + .22 * (r.noise(.35, .2, 2) - .5), .02, .16)
    r.fill(paint, thin * edge, .82)
    if ghost:
        g = fitted(ghost, "roman", W * .8, H * .5)
        r.fill(mix(paint, ink, .55), write(r, ghost, "roman", W * .5, H * .5 - g * .3, g) * r.noise(.6, .3, 2), .55)
    h = fitted(text, face, W - .9, H * (.60 if not sub else .50))
    base = (H - h) / 2 + (H * .09 if sub else 0)
    m = write(r, text, face, W / 2, base, h, stretch=min(1.35, max(1, (W - .9) / (h * width(text, face)))))
    if kind != 1:
        block_shade(r, m * 1.0, h * .07, -h * .07, mix(paint, "#6a5844", .5), .6)
    r.fill(ink, m * ramp(r.noise(.20, .12, 3), .20, .42), .86)
    if sub:
        g = fitted(sub, "gothic", W * .7, H * .13)
        r.fill(ink, write(r, sub, "gothic", W / 2, H * .13, g, track=.08) * ramp(r.noise(.20, .12, 3), .20, .42), .8)
    f = (r.box(.16, .16, W - .16, H - .16) - r.box(.22, .22, W - .22, H - .22)) * ramp(r.noise(.3, .3, 2), .3, .5)
    r.fill(ink, f, .7)
    course = (r.Y / .10) % 1.0                                       # the joints come through the paint
    r.shade((course < .16) * np.ones_like(r.X), "#6a5040", .30)
    r.mottle(1.4, .9, .10)
    for _ in range(int(W)):
        r.drip(r.rng.uniform(0, W), H * r.rng.uniform(.6, 1), r.rng.uniform(.3, .8) * H, .06, "#6a5040", .25)


# ---------------------------------------------------------------- at night
# What lights a sign is painted too: a second, small picture (a quarter of the sheet's size) of the LIGHT on each piece at
# full night, black where there is none. The game multiplies the sheet by it and by the hour, so a dark letter stays dark on
# a lit box, gold shines under a lamp, a repainted sheet needs nothing new, and there is no real light and no second surface.
WARM, TUBE = "#ffc97e", "#fff0cf"                    # a bulb in a lamp's shade; the tubes inside a plastic box
NEON = {"red": "#ff4a3a", "navy": "#4fa0ff", "green": "#49f0a0", "plum": "#f060d8", "brown": "#ffa53c"}


def lighting(style, seed):
    """How a sign is lit: "box" (from inside), "lamps", "lamp", "neon", or "dark": to let, or shut for the night, now and then."""
    lit = STYLES[style][1]
    if seed > 100 and seed % 17 == 3:
        return "dark"
    if style == "plain" and np.random.default_rng(seed).integers(3) == 0:
        return "lamps"                                               # (its stained boards: no light comes through wood)
    return lit


def _tinted(light, colour):
    return light[..., None] * rgb(colour) if light.ndim == 2 else light


def pool(X, Y, lamps, top, spread=1.15):
    """Lamps over a board: a warm pool under each, brightest close below it. lamps: [(x, how bright)]; top: the board's top."""
    out = np.full(np.broadcast(X, Y).shape, .10 if any(b for _, b in lamps) else 0.0, np.float32)
    for x, b in lamps:
        down = np.maximum(top - Y, 0)
        d2 = ((X - x) / (spread * (.55 + .75 * down))) ** 2 + (down / .95) ** 2          # it widens as it falls
        out += b * (.86 / (1 + d2) ** 1.5 + .15 * np.exp(-((X - x) / (spread * 2)) ** 2))
    return _tinted(np.clip(out, 0, 1), WARM)


def through(X, Y, W, H, seed=0):
    """A box lit from inside: even and soft, a little brighter along its tubes, dimmer at the edge; one length going, now and then."""
    edge = ramp(np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)), -.06, .16)
    out = (.80 + .12 * np.exp(-((Y - H * .5) / (H * .26)) ** 2)) * (.72 + .28 * edge)
    if seed % 7 == 2 and W > 3:                                      # a tired tube
        k = int(W / 1.8)
        a = seed % k * W / k
        out = out * (1 - .45 * ramp(X, a - .1, a + .1) * (1 - ramp(X, a + W / k - .1, a + W / k + .1)))
    return _tinted(out, TUBE)


def neon(X, Y, W, H, colour, tubes):
    """Black glass between two neon tubes: their colour on the board beside them, and enough of it paler for the name."""
    near = sum(np.exp(-np.abs(Y - y) / .10) for y in tubes)
    return _tinted(np.clip(near, 0, 1) * .75 * ramp(np.minimum(X, W - X), -.05, .15), colour) + _tinted(np.exp(-((Y - H * .5) / (H * .42)) ** 4) * np.ones_like(X) * .72, mix(colour, "#fff2d8", .78))


def night_sheet(sheet, nights, path, shrink=4):
    """The light on every piece, laid out as the sheet is. nights: {piece: a function of (X, Y) in the piece's metres, or None}."""
    out = np.zeros((sheet.h, sheet.w, 3), np.float32)
    g = op.GUTTER
    for r in sheet.pieces:
        f = nights.get(r)
        if f is None:
            continue
        X = ((np.arange(r.w) + .5) / r.w * r.mw).astype(np.float32)[None, :]
        Y = ((r.h - np.arange(r.h) - .5) / r.h * r.mh).astype(np.float32)[:, None]
        a = np.broadcast_to(np.asarray(f(X, Y), np.float32), (r.h, r.w, 3))
        x, y, w, h = r.rect
        out[y - g:y + h + g, x - g:x + w + g] = np.pad(a, ((g, g), (g, g), (0, 0)), mode="edge")
    out = out.reshape(sheet.h // shrink, shrink, sheet.w // shrink, shrink, 3).mean(axis=(1, 3))
    op.write_png(path, np.round(np.clip(out, 0, 1) * 255).astype(np.uint8))


def light_up(material, path):
    """The light picture into the model, as the material's glow (glTF: emissiveTexture)."""
    import bpy
    t = material.node_tree
    i = t.nodes.new("ShaderNodeTexImage")
    i.image = bpy.data.images.load(path, check_existing=True)
    b = t.nodes.get("Principled BSDF")
    t.links.new(i.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
