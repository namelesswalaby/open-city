"""Dresses a painted person out of parts: a build, a face, hair or a hat, a top, trousers and shoes, each picked by name and coloured.

The first three people (art/town_woman.py, art/town_man.py, art/town_older_woman.py) were each drawn by hand. This file makes the next ones from the
same kit, so a person is a page of choices (art/town_nurse.py): `dress(name, who, ...)` sets the kit up, and the kit meshes, paints and writes as before.
Everything here is drawn by code. Nothing is taken from a photograph, a scan or anybody's model.
"""
import math

import numpy as np

import oc_body as ob
import town_woman as kit
HERS = {k: v for k, v in vars(kit).items() if not k.startswith("__")}      # the kit as it stands for the first woman, before the man's script changes it
import town_man as man
kit_flesh = kit.flesh
HIS_HANDS = (kit.PALM, kit.FINGERS, kit.TIP, kit.THUMB)
vars(kit).update(HERS)
from oc_body import V, ease, smin, smax, limb, egg, trunk, unit, curve, oval
from town_woman import sides, band, lines, tidy, around

# ------------------------------------------------------------------ builds: height, half width, front, back, squareness
MAN_TOP = [
    (0.84, 0.1780, .098, -.112, 2.2), (0.885, 0.1800, .105, -.113, 2.2), (0.93, 0.1795, .1145, -.108, 2.2), (0.98, 0.1765, .1215, -.100, 2.2),
    (1.03, 0.1715, .1260, -.094, 2.2), (1.08, 0.1685, .1280, -.091, 2.2), (1.13, 0.1675, .1275, -.092, 2.2), (1.18, 0.1639, .1250, -.097, 2.2),
    (1.24, 0.1643, .1200, -.106, 2.25), (1.30, 0.1659, .1130, -.115, 2.3), (1.36, 0.1662, .1010, -.121, 2.3), (1.42, 0.1539, .081, -.117, 2.3),
    (1.465, 0.1200, .061, -.110, 2.2), (1.50, 0.0830, .048, -.104, 2.0), (1.53, 0.0660, .044, -.098, 2.0)]
MAN_LOW = [
    (0.78, .168, .083, -.094, 2.1), (0.82, .167, .087, -.100, 2.1), (0.86, .165, .090, -.102, 2.1), (0.90, .164, .093, -.101, 2.1),
    (0.94, .166, .096, -.098, 2.1), (0.98, .163, .100, -.092, 2.1), (1.02, .160, .102, -.086, 2.1), (1.06, .158, .103, -.082, 2.1)]
WOMAN_TOP = [                                                                                  # a loose top, over the hips
    (0.84, .190, .100, -.116, 2.15), (0.885, .1900, .104, -.120, 2.15), (0.93, .1840, .1060, -.117, 2.15), (0.98, .1720, .1060, -.106, 2.15),
    (1.03, .1590, .1040, -.094, 2.15), (1.08, .1480, .1010, -.085, 2.1), (1.13, .1410, .0980, -.080, 2.1), (1.18, .1400, .0960, -.083, 2.1),
    (1.24, .1435, .0950, -.092, 2.15), (1.30, .1485, .0970, -.102, 2.2), (1.36, .1490, .0920, -.108, 2.25), (1.42, .1345, .0750, -.106, 2.25),
    (1.465, .1000, .0540, -.100, 2.2), (1.50, .0700, .0400, -.095, 2.0), (1.53, .0560, .0360, -.090, 2.0)]
WOMAN_LOW = [
    (0.78, .176, .084, -.096, 2.1), (0.82, .181, .088, -.104, 2.1), (0.86, .1825, .090, -.110, 2.1), (0.90, .179, .091, -.110, 2.1),
    (0.94, .171, .091, -.104, 2.1), (0.98, .158, .089, -.089, 2.1), (1.02, .1440, .084, -.074, 2.1), (1.06, .130, .076, -.062, 2.1)]
ARM_AT = (-.0, .055, .120, .190, .260, .305, .365, .420, .480, .535, .567)
MAN_ARM = (.0520, .0560, .0550, .0505, .0460, .0450, .0455, .0425, .0372, .0335, .0330)
WOMAN_ARM = (.0440, .0480, .0475, .0445, .0415, .0405, .0405, .0372, .0325, .0292, .0285)
MAN_BARE = (.0480, .0520, .0500, .0465, .0425, .0415, .0425, .0385, .0315, .0265, .0250)
WOMAN_BARE = (.0410, .0435, .0420, .0385, .0355, .0350, .0355, .0320, .0265, .0225, .0215)
MAN_LEG = [(.092, .90, -.004, .0840), (.093, .80, .000, .0860), (.0925, .70, .004, .0815), (.0905, .60, .006, .0735), (.0895, .52, .006, .0675), (.0900, .46, .001, .0645),
           (.0910, .38, -.005, .0640), (.0920, .30, -.006, .0640), (.0925, .20, -.002, .0640), (.0925, .11, .003, .0665), (.0925, .02, .004, .0715)]
WOMAN_LEG = [(.093, .90, -.006, .0890), (.093, .80, .000, .0865), (.0905, .70, .004, .0795), (.0880, .60, .006, .0700), (.0870, .52, .006, .0625), (.0870, .46, .000, .0595),
             (.0875, .38, -.006, .0595), (.0885, .30, -.006, .0600), (.0890, .20, -.002, .0610), (.0890, .11, .004, .0640), (.0890, .015, .010, .0700)]
MAN_HEAD = [
    (-.012, .024, .054, .008, 2.0), (.004, .037, .0765, -.012, 2.1), (.018, .0490, .0830, -.034, 2.25), (.035, .0580, .0830, -.054, 2.35),
    (.052, .0632, .0830, -.068, 2.4), (.075, .0680, .0830, -.084, 2.35), (.098, .0712, .0830, -.098, 2.3),
    (.122, .0735, .0835, -.107, 2.3), (.150, .0755, .0870, -.111, 2.25), (.178, .0735, .0800, -.106, 2.2),
    (.203, .0620, .0600, -.090, 2.1), (.222, .0440, .0340, -.065, 2.0), (.234, .0165, .0060, -.034, 2.0)]
WOMAN_HEAD = [
    (-.012, .020, .052, .010, 2.0), (.004, .031, .073, -.010, 2.0), (.018, .0410, .0795, -.030, 2.1), (.035, .0505, .0800, -.050, 2.15),
    (.052, .0565, .0815, -.064, 2.2), (.075, .0620, .0820, -.080, 2.25), (.098, .0665, .0825, -.095, 2.3),
    (.122, .0705, .0830, -.104, 2.3), (.150, .0738, .0865, -.108, 2.25), (.178, .0720, .0800, -.103, 2.2),
    (.203, .0610, .0610, -.088, 2.1), (.222, .0430, .0350, -.064, 2.0), (.234, .0160, .0060, -.034, 2.0)]
SHORT_HAIR = [
    (-.02, .062, .050, -.082, 2.0), (.010, .066, .060, -.089, 2.05), (.035, .0700, .070, -.0985, 2.15), (.060, .0745, .078, -.1080, 2.2), (.090, .0775, .085, -.1155, 2.25),
    (.120, .0805, .089, -.1205, 2.25), (.150, .0835, .0945, -.1230, 2.2), (.180, .0835, .0925, -.1200, 2.15), (.203, .0765, .0810, -.1080, 2.1),
    (.222, .0630, .0610, -.088, 2.0), (.237, .0420, .0350, -.062, 2.0), (.2470, .0175, .0060, -.034, 2.0)]
# Where short hair ends: degrees round from the front, height about the head joint.
CUTS = {
    "long": ([0, 20, 38, 52, 62, 72, 84, 98, 112, 128, 145, 162, 180],
             [.189, .185, .170, .134, .092, .046, .020, .012, .008, .006, .005, .005, .005]),
    "man": ([0, 18, 34, 48, 58, 66, 74, 84, 95, 106, 115, 124, 138, 158, 180], [.192, .194, .199, .184, .148, .100, .090, .124, .142, .140, .116, .070, .042, .030, .026]),
    "thin": ([0, 18, 34, 48, 58, 66, 74, 84, 95, 106, 115, 124, 138, 158, 180], [.214, .212, .205, .190, .160, .106, .094, .124, .142, .140, .116, .070, .042, .030, .026]),
    "up": ([0, 20, 38, 52, 64, 75, 87, 101, 117, 137, 158, 180], [.187, .188, .184, .166, .132, .108, .128, .140, .110, .062, .036, .028]),
    "pony": ([0, 20, 38, 52, 64, 75, 87, 101, 117, 137, 158, 180], [.182, .181, .178, .161, .130, .104, .128, .135, .114, .076, .055, .050]),
    "hat": ([0, 18, 34, 48, 58, 66, 74, 84, 95, 106, 115, 124, 138, 158, 180], [.1600, .1595, .158, .155, .140, .100, .092, .124, .142, .140, .116, .070, .042, .030, .026]),
}
SHOES = {                                                                                      # z, half width, top, sole
    "lug": [(-.060, .032, .092, .003), (-.049, .043, .134, 0), (-.008, .046, .148, 0), (.040, .046, .127, .003), (.086, .052, .101, .002),
            (.134, .058, .084, 0), (.180, .057, .077, 0), (.215, .043, .061, .003), (.230, .021, .040, .009)],
    "work": [(-.056, .029, .078, .004), (-.046, .0385, .112, .000), (-.008, .0405, .128, .000), (.040, .0415, .112, .009), (.086, .0480, .090, .007),
             (.134, .0545, .0745, .000), (.180, .0530, .0660, .000), (.213, .0390, .0530, .004), (.226, .0190, .0340, .012)],
    "trainer": [(-.058, .029, .074, .006), (-.047, .0390, .104, .000), (-.008, .0410, .116, .000), (.040, .0430, .102, .003), (.086, .0490, .082, .002),
                (.134, .0530, .0680, .001), (.178, .0505, .0580, .004), (.208, .0370, .0480, .009), (.220, .0180, .0340, .017)],
}


def rows(table, wide=1.0, deep=1.0, belly=0.0, low=1.10, back=0.0):
    """A body's sections, broader, deeper, or with a belly of so many metres round the height `low`."""
    out = []
    for y, a, f, b, n in table:
        k = math.exp(-((y - low) / .13) ** 2)
        out.append((y, a * wide + .45 * belly * k, f * deep + belly * k, b * deep - back * k, n))
    return out


def shade(c, *k):
    """A colour times a number, or times three."""
    v = ob.rgb(c) * np.array(k if len(k) == 3 else k * 3)
    return "#%02x%02x%02x" % tuple(int(round(float(min(max(i, 0), 1)) * 255)) for i in v)


def complexion(skin, flush=1.0):
    """A skin colour and the colours that go with it."""
    dark = shade(skin, .73, .635, .61)
    return dict(skin=skin, dark=dark, blush=shade(skin, 1.06, .80 - .03 * flush, .76), nail=shade(skin, 1.10, 1.18, 1.26),
                face=dict(under=shade(skin, .84, .76, .76), light=shade(skin, 1.10, 1.17, 1.24), bridge=shade(skin, 1.12, 1.22, 1.32), crease=shade(skin, .59, .50, .50),
                          lid=shade(skin, 1.05, 1.08, 1.12), rim=shade(skin, .43, .37, .39), nostril=shade(skin, .38, .27, .27)))


IRIS = {"brown": ("#1c100a", "#4a2e1a", "#6e4a2c"), "hazel": ("#2e1d12", "#6a4a2a", "#8c6a3a"), "blue": ("#26323a", "#4f6672", "#7a93a0"), "green": ("#242c20", "#56664a", "#808f68")}


# What each part can be told. A word that is not here is a slip of the pen, and is refused.
KNOWN = {
    "body": "arm back belly belly_at bust clearance deep hand hip hips leg long neck seat slope span stance wide",
    "face": "beard beard_colour blush brow_colour brow_wide cheeks chin earring eyes flesh glasses jaw jowl lash lines lips mouth nose open shut stubble stubble_colour wide white_beard",
    "hair": "badge bun colour curly full grey grey_colour hat hat_colour light peak style tie soft_curls mesh silver loose_knot",
    "top": "apron button check colour cord dark flare foot hem kind laid letter loose neck open rib rows sleeve slope stripe thread tie reflective under under_foot under_neck under_shirt vest plaid fishing",
    "low": "band cargo colour crease cut dark kind light hem_room",
    "shoes": "colour heel kind lace sole toe tongue welt",
}


def dress(name, who, reads="woman", lean=1.0, skin="#cc9773", body=None, face=None, hair=None, top=None, low=None, shoes=None, hands=None,
          hard_hat=None, frames=None):
    """Dress one person. Hard_hat and frames take colours for a separate shell and real rims."""
    body, face, hair, top, low, shoes = dict(body or {}), dict(face or {}), dict(hair or {}), dict(top or {}), dict(low or {}), dict(shoes or {})
    for part, told in dict(body=body, face=face, hair=hair, top=top, low=low, shoes=shoes).items():
        unknown = sorted(set(told) - set(KNOWN[part].split()))
        if unknown:
            raise ValueError("%s: %s does not know %s. It knows: %s" % (name, part, ", ".join(unknown), KNOWN[part]))
    male = reads == "man"
    K = kit
    tone = complexion(skin)
    R = ob.Rest(leg=1.03, hips=body.get("hips", 1.0 if male else .98), span=body.get("span", 1.01 if male else .93), slope=body.get("slope", .17 if male else .20))
    S, E, W = R.at["upper_l"], R.at["fore_l"], R.at["hand_l"]
    HIP, J = R.at["thigh_l"], R.at["head"]
    UP, FO = unit(E - S), unit(W - E)
    K.NAME, K.LEAN, K.R = name, lean, R
    K.CLEARANCE, K.STANCE = body.get("clearance", -.012 if male else -.016), body.get("stance", [.104, .080] if male else [.092, .072])
    K.S, K.E, K.W, K.HIP, K.KNEE, K.ANKLE, K.J, K.UP, K.FO = S, E, W, HIP, R.at["shin_l"], R.at["shoe_l"], J, UP, FO
    man.HIP, man.J, man.KNEE = HIP, J, K.KNEE

    # ---- the body in its clothes
    wide, deep, belly, at = body.get("wide", 1.0), body.get("deep", 1.0), body.get("belly", 0.0), body.get("belly_at", 1.08)
    K.JACKET = ob.Table(rows(top.get("rows", MAN_TOP if male else WOMAN_TOP), wide + top.get("loose", 0), deep * (1 if male else 1.06) + top.get("loose", 0), belly, at, body.get("back", 0)))
    K.JEANS = ob.Table(rows(MAN_LOW if male else WOMAN_LOW, body.get("hip", wide), body.get("hip", deep), belly * .6, .98))
    thick = body.get("arm", 1.0)
    bare = top.get("sleeve")                                           # metres of sleeve from the shoulder, or None for a long one
    long_, skin_ = (MAN_ARM, MAN_BARE) if male else (WOMAN_ARM, WOMAN_BARE)
    arm = []
    for i, t in enumerate(ARM_AT):
        c = S + V(-.011, -.019, -.002) if i == 0 else (S + UP * t if t <= .31 else E + FO * (t - .31))
        arm.append((t, c, (long_[i] * (1 + top.get("loose", 0) * .8) if bare is None or t < bare else skin_[i]) * thick))
    if bare is not None:                                               # the sleeve stands off the arm and stops
        over = np.interp(bare, ARM_AT, long_) * thick * top.get("flare", 1.06)
        under = np.interp(bare, ARM_AT, skin_) * thick
        arm = [a for a in arm if abs(a[0] - bare) > .02] + [(bare - .004, S + UP * (bare - .004), over), (bare + .006, S + UP * (bare + .006), under)]
        arm.sort(key=lambda a: a[0])
        K.SLEEVE = sorted([.060, .110, bare - .006, bare + .010, .255, .292, .334, .380, .465, .566])
    K.ARM = ob.Pipe([(*c, r) for _, c, r in arm])
    leg = MAN_LEG if male else WOMAN_LEG
    fat, cut = body.get("leg", 1.0), low.get("cut", 0.0)              # cut: metres wider below the knee (a loose leg), or tighter
    K.LEG_PIPE = ob.Pipe([(x, y, z, r * fat + cut * float(ease(.75 - y, 0, .35))) for x, y, z, r in leg])
    if low.get("hem_room"):
        # Keep the straight leg through the ankle, easing out only at the cuff.
        room = low["hem_room"]
        K.LEG_PIPE = ob.Pipe([(x, y, z, r * fat + cut * float(ease(.75 - y, 0, .35))
                              + room * float(ease(.105 - y, 0, .08))) for x, y, z, r in leg])
    bust = body.get("bust", 0 if male else 1.0)
    hood = top.get("kind") == "hoodie"

    def f_trunk(p):
        q = sides(p)
        d = trunk(p, K.JACKET)
        if male:
            d = smin(d, egg(q, (.086, 1.310, .050), (.080, .062, .054)), .09)
        if bust:
            d = smin(d, egg(q, (.069, 1.258, .058 + .010 * bust), (.068 + .006 * bust, .088, .050 + .010 * bust)), .08)
        return d

    def f_yoke(p):
        w = .042 if male else .036
        d = smin(f_trunk(p), limb(sides(p), (.030, 1.504, -.028), S + V(-.018, -.022, -.006), w, w + .006), .05)
        if hood:                                                       # the hood lies on the shoulders behind the neck
            d = smin(d, egg(p, (0, 1.452, -.098), (.098, .058, .046)), .03)
        return d
    neck = ob.Table([(y, a * body.get("neck", 1.0), f, b, n) for y, a, f, b, n in (
        [(1.42, .098, .034, -.106, 2.0), (1.46, .0900, .038, -.096, 2.0), (1.49, .0795, .042, -.087, 2.0), (1.51, .0720, .045, -.0805, 2.05), (1.535, .0628, .049, -.0720, 2.1),
         (1.56, .0568, .053, -.0650, 2.15), (1.585, .0560, .057, -.0610, 2.15), (1.61, .0590, .060, -.0600, 2.1)] if male else
        [(1.42, .084, .030, -.096, 2.0), (1.46, .0760, .034, -.088, 2.0), (1.49, .0660, .038, -.080, 2.0), (1.51, .0590, .041, -.0735, 2.05), (1.535, .0520, .045, -.0655, 2.1),
         (1.56, .0480, .049, -.0600, 2.1), (1.585, .0480, .053, -.0570, 2.1), (1.61, .0510, .056, -.0570, 2.1)])])

    # ---- the face: the same bones, each a little moved
    HEAD = ob.Table([(y, a * face.get("wide", 1.0) * (1 + face.get("jaw", 0) * float(ease(.07 - y, 0, .05))), f, b, n) for y, a, f, b, n in (MAN_HEAD if male else WOMAN_HEAD)])
    full, nose, lips = face.get("cheeks", 1.0), face.get("nose", 1.0), face.get("mouth", 1.0)
    K.HEAD = HEAD

    def f_head(p):
        h = p - J
        q = sides(h)
        d = trunk(h, HEAD)
        d = smin(d, egg(q, (.039 * face.get("wide", 1.0), .089, .052), (.024 * full, .026, .021 * full)), .040)
        d = kit_flesh(d, q, face.get("flesh", 1.0), face.get("wide", 1.0) * (1.02 if male else .95))
        d = smin(d, egg(h, (0, .0140, .0705 + .002 * (face.get("chin", 1.0) - 1) * 10), (.022 if male else .017, .014, .015)), .016)
        if face.get("jowl"):
            d = smin(d, egg(h, (0, -.0040, .0360), (.036, .018 * face["jowl"], .032)), .022)
        d = smin(d, egg(q, (.022 if male else .026, .1388, .0735), (.031, .0100 if male else .009, .0145 if male else .0135)), .020)
        d = smax(d, -egg(q, (.0335, .1190, .1018), (.0230, .0125, .0170)), .014)
        d = smin(d, egg(q, (.0335, .1175, .0665), (.0158, .0130, .0150)), .003)
        d = smin(d, limb(h, (0, .129, .0785), (0, .0855, .0965 + .004 * (nose - 1) * 4), .0070 * nose, (.0104 if male else .0090) * nose), .012)
        d = smin(d, egg(q, (.0115 * nose, .0782, .0885), (.0090 * nose, .0080, .0115)), .005)
        d = smin(d, egg(h, (0, .0562, .0780), (.0222, .0070 * lips, .0105 * (1 + .25 * (lips - 1)))), .008)
        d = smin(d, egg(h, (0, .0470, .0775), (.0195, .0075 * lips, .0104 * (1 + .25 * (lips - 1)))), .007)
        if face.get("white_beard"):
            d = smin(d, egg(h, (0, .000, .050), (.047, .046, .043)), .022)
        elif face.get("beard"):                                          # a beard has some body to it
            d = smin(d, egg(h, (0, .008, .052), (.052, .034, .046)), .016)
        return smax(d, -egg(h, (0, .0355, .0945), (.0175, .0045, .0065)), .010)

    K.f_trunk, K.f_yoke, K.f_neck, K.f_head = f_trunk, f_yoke, (lambda p: trunk(p, neck)), f_head

    # ---- hair and hats
    style, hat = hair.get("style", "man" if male else "bob"), hair.get("hat")
    if hard_hat and hat:
        raise ValueError("Choose either a hard hat or a hair hat")
    if hard_hat and style != "bob":
        # Keep the crown inside the shell even on a full cut.
        hair["full"] = min(1.0, hair.get("full", 1.0))
    colour, light = hair.get("colour", "#33201a"), hair.get("light", None)
    light = light or shade(colour, 1.7, 1.6, 1.5)
    K.HAIR_C, K.HAIR_LIGHT = colour, light
    extra = []                                                         # solids that only the shading needs to know of
    if style == "bob":
        K.HAIR = ob.Table([(y, a * hair.get("full", 1.0), f, b * hair.get("full", 1.0), n) for y, a, f, b, n in HAIR_BOB])
        K.hair = HERS["hair"]
    else:
        ang, low_y = CUTS["hat" if hat else style]
        if hair.get("mesh") or (hat == "visor" and hair.get("silver")):
            low_y = [min(y, .150) for y in low_y]
        puff = hair.get("full", 1.0)
        table = [(y, a * (1 + (puff - 1) * float(ease(y, .06, .15))), f * (1 + (puff - 1) * float(ease(y, .13, .19))), b * (1 + (puff - 1) * float(ease(y, .04, .12))), n) for y, a, f, b, n in SHORT_HAIR]
        lift = .0175 * (puff - 1) / .15 if puff > 1 else 0
        table = [(y + lift * float(ease(y, .17, .247)), *r) for y, *r in table]
        if hat == "cap":
            table = [(y + .004 * (y > .2), a + .0075 * float(ease(y, .135, .155)), f + .009 * float(ease(y, .150, .160)), b - .006 * float(ease(y, .125, .155)), n) for y, a, f, b, n in table]
        if hat == "flat":
            table = [(y + .002 * (y > .2), a + .013 * float(ease(y, .135, .170)), f + .026 * float(ease(y, .150, .172)), b - .012 * float(ease(y, .125, .165)), n) for y, a, f, b, n in table]
        K.HAIR = ob.Table(table)

        def f_hair(p):
            h = p - J
            a = np.degrees(np.arctan2(np.abs(h[..., 0]), h[..., 2] + .012))
            d = np.maximum(trunk(h, K.HAIR), np.interp(a, ang, low_y) - h[..., 1])
            if hair.get("curly", 0) > .010:
                d = d - .0045 * ob.noise(p, .021, 9) * ease(h[..., 1], .11, .17)
            for c, r in extra:
                d = np.minimum(d, egg(h, c, r))
            return d
        K.f_hair = f_hair
        K.EDGE = edge_of(ang, low_y)
        K.NAPE = .150 if male else .130

        def grow(b):
            start = len(b.p)
            first_tri = len(b.tris)
            K.short_hair(b, ang, low_y, (0, .10, .25, .44, .66, .84, 1.0) if hat or puff > 1.05 or style == "long" else (0, .09, .23, .44, .72, 1.0), (.2435 + lift, .2495 + lift), .08 if puff < 1.05 else .30)
            if style == "long":
                long_hair(b, start, first_tri, ang, low_y)
            if hat == "visor" or hair.get("mesh"):
                # Align two hair rings to the band edges, above the ear.
                count = 2 * len(ang) - 2
                directions = around(ang + [360 - a for a in ang[-2:0:-1]])
                directions = np.roll(directions, count // 2, axis=0)
                edge = np.roll(low_y + low_y[-2:0:-1], count // 2)
                for row, height in ((3, .188), (4, .159), (5, (.159 + edge) / 2)):
                    roots = np.tile(J + V(0, 0, -.012), (count, 1))
                    roots[:, 1] += height
                    points = ob.cast(lambda p: trunk(p - J, K.HAIR), roots, directions, 0, .2)      # (the whole head, not only where hair grows: the band goes round the forehead too)
                    for i, point in enumerate(points):
                        b.p[start + row * count + i] = point + (.002 if row < 5 else 0) * directions[i]
            if hat:
                brim(b, hat, hair.get("mesh"))
            if style == "pony":
                ponytail(b, J)
            if hair.get("loose_knot"):
                knot(b, V(.009, .146, -.142), V(.047, .041, .037))
            elif hair.get("bun"):
                knot(b, V(0, .165, -.140), V(.040, .038, .030))
        K.hair = grow
        if style == "pony":
            extra.extend([((0, .162, -.136), (.024, .024, .030)), ((0, .085, -.174), (.037, .085, .034))])
        if hair.get("loose_knot"):
            extra.append(((.009, .146, -.142), (.047, .041, .037)))
        elif hair.get("bun"):
            extra.append(((0, .165, -.140), (.040, .038, .030)))
        far = (ang, low_y)

    def brim(b, kind, mesh=False):
        """The peak of a cap: a thin wedge that stands out over the eyes."""
        b.islands["brim"] = (398, 402, 110, 50)
        t0 = len(b.tris)
        a = np.linspace(-62, 62, 11) if kind == "cap" else np.linspace(-58, 58, 11)
        out, drop, y = (.070, .020, .1630) if kind == "cap" else (.030, .012, .1620)
        if kind == "visor" or mesh:
            out, drop, y = .079, .013, .169
        c = J + V(0, y, -.012)
        root = ob.cast(K.f_hair, np.tile(c, (11, 1)), around(a), 0, .2) * 1.0
        k = np.cos(np.radians(a) / (62 / 90.0 if kind == "cap" else 58 / 90.0)).clip(0, 1) ** .55
        tip = root + np.stack([root[:, 0] * .10 * k, -drop * k + (-.004) * (1 - k), out * k + .001], 1)
        mid = (root + tip) / 2 + V(0, .0045, 0) * k[:, None]
        under = root + V(0, -.0060, -.004)
        u = np.arange(11) / 10
        w = [{"head": 1.0}] * 11
        g = [b.add(q, w, "brim") for q in (root + V(0, .004, -.004), mid, tip, tip + V(0, -.0035, -.001), under)]
        b.sheet(g, [u] * 5, [[v] * 11 for v in (.02, .28, .55, .62, .98)], "brim")
        # which way is out: the top of it looks up
        for j in range(t0, len(b.tris)):
            p = [b.p[i] for i in b.tris[j]]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            up = b.uv[j][0][1] + b.uv[j][1][1] + b.uv[j][2][1] < 3 * (402 + 50 * .565)
            if (n[1] < 0) == up:
                t, q = b.tris[j], b.uv[j]
                b.tris[j], b.uv[j] = (t[0], t[2], t[1]), [q[0], q[2], q[1]]

    def knot(b, c, r):
        """A bun, a rolled knot of hair."""
        b.islands["bun"] = (398, 456, 110, 50)
        t0 = len(b.tris)
        g = []
        for s in (-75, -35, 0, 35, 75):
            e = math.radians(s)
            g.append(b.add([J + c + V(r[0] * math.cos(e) * math.cos(f), r[1] * math.cos(e) * math.sin(f), r[2] * math.sin(e)) for f in np.radians(np.arange(9) * 40)], [{"head": 1.0}] * 9, "bun"))
        u = np.arange(10) / 9
        b.sheet(g, [u] * 5, [[v] * 10 for v in (.05, .28, .5, .72, .95)], "bun", closed=True)
        for row, v, s in ((g[0], 0.0, -1), (g[-1], 1.0, 1)):
            m = b.add([J + c + V(0, 0, s * r[2])], [{"head": 1.0}], "bun")[0]
            for i in range(9):
                b.tri([row[i], row[(i + 1) % 9], m], [(u[i], abs(v - .05)), (u[i + 1], abs(v - .05)), (u[i], v)], "bun")
        b.orient(t0)

    # ---- hems, rings, hands, shoes
    hem = top.get("hem", .885)
    K.HEM = hem
    K.ROWS = [hem] + [hem + (1.280 - hem) * k for k in (.112, .238, .378, .519, .660, .788, .898, 1.0)] + [1.330, 1.385, 1.430]
    K.HOLE = 9
    K.NECK, K.DIP = (((.188, .080, -.106, 0), (.128, .068, -.101, 0), (.075, .052, -.093, .007)), .022) if male else (((.154, .068, -.098, 0), (.110, .060, -.094, 0), (.068, .046, -.086, .006)), .026)
    slight = 1 - 1.8 * max(0, .99 - deep * (1 if male else 1.06) - top.get("loose", 0))      # on a shallow chest these rings start nearer the neck, or they stand out as a ledge
    K.NECK = tuple((rx, zf * slight, zb, sink) for rx, zf, zb, sink in K.NECK)
    if (top.get("kind") == "shirt" and top.get("tie")) or top.get("kind") in ("track", "college", "utility", "fishing"):
        K.DIP = 0 if male else .014                                     # (a woman's neck widens sooner: with none, it comes through the collar)
    K.LAID, K.HANG, K.ARMPIT = top.get("laid", .007), .13, .003
    K.SEAT, K.TUCK = (hem + .040, hem + .015, hem - .003, hem - .019, min(hem - .035, .850)), (hem + .005, hem + .040)
    b_ = body.get("seat", 1.0)
    K.BUTTOCK = ((.070, .870, -.050 * b_), (.072, .078, .060 * b_)) if male else ((.076, .878, -.056 * b_), (.084, .086, .064 * b_))
    K.BOOT, K.HAND, K.LONG = (1, 1, 0) if male else (.92, .90, 0), body.get("hand", 1.0 if male else .98), body.get("long", 1.07 if male else 1.12)
    shoe_kind = shoes.get("kind", "trainer")
    K.SHOE = SHOES[shoe_kind if shoe_kind in ("trainer", "lug") else "work"]
    if shoe_kind == "dress":
        # A short, rounded heel leaves room for the cuff when the ankle bends.
        K.SHOE = [(-.043, .024, .071, .004), (-.035, .034, .100, 0), *SHOES["work"][2:]]
    if male:
        K.PALM, K.FINGERS, K.TIP, K.THUMB = HIS_HANDS
    K.SHADE, K.BARE = .36, bare
    K.SCALP = .215 if style == "thin" and not hat else .198                # (thin hair begins higher: no band of hair colour across the forehead)
    K.OPEN = top.get("open", (9.0, .1, .0))                            # only what opens down the front has one
    K.CLOTH, K.DENIM, K.SKIN, K.SKIN_DARK, K.BLUSH, K.NAIL = top.get("colour", "#6d7b6e"), low.get("colour", "#3f5a86"), tone["skin"], tone["dark"], tone["blush"], tone["nail"]
    K.DENIM_DARK, K.DENIM_LIGHT = low.get("dark", shade(K.DENIM, .62)), low.get("light", shade(K.DENIM, 1.5, 1.45, 1.35))
    K.LEATHER, K.SOLE = shoes.get("colour", "#4a3a30"), shoes.get("sole", "#d8d4cb" if shoes.get("kind", "trainer") == "trainer" else "#241a15")
    K.TOE, K.WELT = shoes.get("toe", shade(K.LEATHER, 1.45)), shoes.get("welt", "#8f7354")
    K.FACE = dict(kit.FACE, **tone["face"])
    if male:
        K.FACE.update(blush=.55, lash=.55, lash_wide=.0005, open=.0050, shut=.0034, brow=[(-.0225, .1350), (-.0120, .1376), (.0010, .1392), (.0130, .1384), (.0230, .1345)],
                      brow_wide=[.0062, .0062, .0024], lip=(.0042 * lips, .0070 * lips, .70), lips=(shade(skin, .77, .63, .63), shade(skin, .86, .74, .76), shade(skin, 1.0, .98, 1.0)))
    else:
        K.FACE.update(lip=(.0052 * lips, .0082 * lips, .90), lips=(shade(skin, .80, .58, .60), shade(skin, .89, .69, .72), shade(skin, 1.06, .98, 1.10)))
    K.FACE.update(brow_colour=face.get("brow_colour", shade(colour, .9) if sum(ob.rgb(colour)) < 1.2 else shade(colour, .70)), iris=IRIS[face.get("eyes", "brown")],
                  stubble=face.get("stubble", 0.0), stubble_colour=face.get("stubble_colour", shade(colour, .9)), lines=face.get("lines", 0.0))
    for k in ("open", "shut", "blush", "lash", "brow_wide", "lips"):
        if k in face:
            K.FACE[k] = face[k]
    if face.get("beard"):
        K.FACE.update(stubble=.96, stubble_colour=face.get("beard_colour", colour))

    # ---- the paint
    K.paint_cloth = lambda c, P, N, isle, iu, iv: paint_top(c, P, N, isle, iu, iv, top, bare)
    if low.get("kind") == "coverall" or hat == "visor" or hair.get("soft_curls") or low.get("hem_room") or top.get("tie"):
        K.paint = padded_sheet
    K.paint_denim = HERS["paint_denim"] if low.get("kind", "jeans") == "jeans" else (lambda c, P, N, isle, iu, iv: paint_plain(c, P, N, isle, iu, iv, low))
    if style != "bob" or hat:
        K.paint_hair = lambda c, P, N, iu, iv: paint_short(c, P, N, iu, iv, hair, far)
        K.paint_other = lambda isle, P, N, iu, iv: paint_bits(isle, P, N, iu, iv, hair, face)
        ang, low_y = far
        K.far_keep = lambda P: K.keep_shape(P, ang, low_y, hem - .04, hem + .05)
    K.paint_boot = paint_trainer(shoes) if shoes.get("kind", "trainer") == "trainer" else man.paint_shoe
    if shoes.get("kind") == "lug":
        K.paint_boot = paint_lug
    if shoes.get("kind") == "steel":
        K.SHOE = SHOES["lug"]
        K.paint_boot = paint_steel
    K.paint_back = (lambda c, iu, iv: knuckles(c, iu, iv, skin))
    K.paint_nape = (lambda c, x, hy, fwd: nape(c, x, hy, fwd, male and not hat))
    if face.get("white_beard"):
        K.paint_face = lambda c, P, N, iu, iv: white_beard(HERS["paint_face"](c, P, N, iu, iv), P, face["white_beard"])
    if face.get("glasses") and not frames:
        PAINT_FACE = HERS["paint_face"]
        K.paint_face = lambda c, P, N, iu, iv: spectacles(PAINT_FACE(c, P, N, iu, iv), P, face["glasses"])
    if hard_hat or frames:
        headwear(K, hard_hat, frames)
    K.jacket_creases = man.shirt_creases if bare is None else (lambda: man.shirt_creases()[:-9])      # (the last nine are a long sleeve's)
    K.jeans_creases = man.trouser_creases if low.get("kind", "jeans") != "jeans" or male else HERS["jeans_creases"]
    return K


def headwear(K, hard_hat, frames):
    """Use the free space beside the ears and cut patch on the same painted sheet."""
    grow, paint = K.hair, K.paint_other

    def wear(b):
        grow(b)
        if hard_hat:
            helmet(b, K.J)
        if frames:
            glasses(b, K.J, K.HEAD.v[:, 0].max())

    def paint_wear(isle, P, N, iu, iv):
        if isle == "helmet":
            c = ob.Coat(len(P), hard_hat)
            c.times(1 + .035 * ob.noise(P, .009, 32))
            c.lay(band(iv, .55, .60, .006), shade(hard_hat, .79))
            c.lay(band(iv, .68, .86, .006), shade(hard_hat, .53))
            c.lay(iv > .86, "#353335")
            return c
        if isle == "frames":
            c = ob.Coat(len(P), frames)
            c.lay(N[:, 1].clip(0, 1), "#becbd1", .22)
            return c
        return paint(isle, P, N, iu, iv)

    K.hair, K.paint_other = wear, paint_wear


def helmet(b, joint):
    """A moulded shell, rolled lip and dark suspension band, from the crown down."""
    b.island("helmet", 398, 402, 110, 44)
    start = len(b.tris)
    count = 16
    a = np.arange(count) * (2 * math.pi / count)
    side, front = np.sin(a), np.cos(a)
    peak = np.maximum(front, 0) ** 3
    # Height, half width, half depth, extra peak length, row on the sheet.
    profile = [
        (.273, .050, .061, 0, .12),
        (.247, .081, .098, 0, .27),
        (.209, .098, .119, 0, .42),
        (.175, .104, .126, 0, .55),
        (.170, .105, .127, 0, .60),
        (.162, .117, .137, .035, .68),
        (.158, .117, .137, .035, .73),
        (.165, .092, .113, 0, .86),
        (.151, .092, .113, 0, .98),
    ]
    grid = []
    for y, width, depth, length, v in profile:
        points = np.stack([width * side, y - length * .3 * peak, depth * front + length * peak - .014], 1)
        grid.append(b.add(joint + points, [{"head": 1.0}] * count, "helmet"))
    u = np.arange(count + 1) / count
    b.sheet(grid, [u] * len(grid), [[row[-1]] * len(u) for row in profile], "helmet", closed=True)
    crown = b.add([joint + V(0, .283, -.014)], [{"head": 1.0}], "helmet")[0]
    for i in range(count):
        b.tri([crown, grid[0][i], grid[0][(i + 1) % count]],
              [((u[i] + u[i + 1]) / 2, .02), (u[i], .12), (u[i + 1], .12)], "helmet")
    b.orient(start)


def glasses(b, joint, width):
    """Rounded rectangular rims with a bevel, an arched bridge and hooked temples."""
    b.island("frames", 350, 456, 40, 50)
    first, start = len(b.p), len(b.tris)
    a = np.arange(16) * (math.pi / 8)
    x, y = np.cos(a), np.sin(a)
    x, y = np.sign(x) * np.abs(x) ** .6, np.sign(y) * np.abs(y) ** .6
    rim = []
    for inset, depth in ((0, -.002), (0, .002), (.0035, .002), (.0035, -.002)):
        px = .035 + (.026 - inset) * x
        py = .1165 + (.018 - inset) * y
        pz = .101 - 4.6 * px ** 2 + depth
        rim.append(b.add(joint + np.stack([px, py, pz], 1), [{"head": 1.0}] * len(a), "frames"))
    u = np.arange(len(a) + 1) / len(a)
    b.sheet(rim + [rim[0]], [u] * 5, [[v] * len(u) for v in np.linspace(.02, .59, 5)], "frames", closed=True)
    # The temples turn out past the cheekbones, then curl down behind each ear.
    arm = [(.059, .121, .084), (width + .004, .122, .056), (width + .011, .122, .018),
           (width + .013, .119, -.020), (width + .013, .093, -.044)]
    frame_bar(b, joint, arm, V(.002, 0, 0), .62, .84)
    b.orient(start)
    b.mirror(first, start)
    bridge = [(-.012, .119, .099), (0, .122, .102), (.012, .119, .099)]
    frame_bar(b, joint, bridge, V(0, 0, .0016), .86, .98)


def frame_bar(b, joint, path, half, low, high):
    """Four sides around a bent wire, with its ends closed."""
    start = len(b.tris)
    grid = []
    for p in path:
        points = [joint + p + half * s + V(0, .0017 * t, 0) for s, t in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        grid.append(b.add(points, [{"head": 1.0}] * 4, "frames"))
    u = np.linspace(.02, .98, len(path))
    sides = np.array(grid).T
    b.sheet([*sides, sides[0]], [u] * 5, [[v] * len(path) for v in np.linspace(low, high, 5)], "frames")
    for end, x in ((grid[0], .02), (grid[-1], .98)):
        for i in (1, 2):
            b.tri([end[0], end[i], end[i + 1]], [(x, low), (x, high), (x, low)], "frames")
    b.orient(start)


def long_hair(b, start, first_tri, angles, ends):
    """Draw the back of the seven-ring cut down over the shoulders, turning the tips in."""
    count = 2 * len(angles) - 2
    degrees = np.roll(angles + [360 - a for a in angles[-2:0:-1]], count // 2)
    edge = np.roll(ends + ends[-2:0:-1], count // 2)
    way = around(degrees)
    fall = ease(-way[:, 2], .04, .56)
    for row, height, reach in ((4, -.042, .114), (5, -.165, .154), (6, -.283, .158)):
        ids = start + row * count + np.arange(count)
        old = np.array([b.p[i] for i in ids])
        y = height + .012 * np.sin(np.radians(degrees * 5)) + .025 * way[:, 0] ** 2
        if row == 6:
            y += .016 * np.cos(np.radians(degrees * 9))
        target = kit.J + way * reach + V(0, 0, -.012)
        target[:, 1] += y
        target[:, 2] -= .056 * way[:, 0] ** 2
        target[:, 0] *= .89
        for i, idx in enumerate(ids):
            if fall[i] == 0:
                continue
            point = old[i] + fall[i] * (target[i] - old[i])
            if row == 6:
                point[1] = min(point[1], kit.J[1] + edge[i])
            b.p[idx] = point
            chest = float(ease(kit.J[1] - point[1], .04, .23))
            neck = (1 - chest) * float(ease(kit.J[1] - point[1], -.01, .08))
            b.w[idx] = tidy({"head": 1 - chest - neck, "neck": neck, "chest": chest})
    # Close the edge into the sweatshirt, on the same painted hair island.
    rear = np.flatnonzero(fall > 0)
    rear = np.roll(rear, -np.count_nonzero(rear < count // 2))
    outer = [start + 6 * count + i for i in rear]
    inner = b.add([b.p[i] - .032 * way[j] for i, j in zip(outer, rear)],
                  [b.w[i] for i in outer], "hair")
    u = np.linspace(0, 1, len(outer))
    b.sheet([outer, inner], [u, u], [[.95] * len(u), [.99] * len(u)], "hair")
    b.orient(first_tri)


HAIR_BOB = [
    (-.060, .062, .050, -.064, 2.0), (-.030, .0760, .068, -.077, 2.0), (.000, .0860, .080, -.094, 2.05),
    (.040, .0920, .088, -.115, 2.1), (.085, .0940, .092, -.1305, 2.1), (.120, .0930, .0960, -.1365, 2.05), (.150, .0905, .0970, -.1350, 2.05), (.180, .0861, .0865, -.1274, 2.0),
    (.200, .0778, .0740, -.1169, 2.0), (.215, .0676, .0620, -.1039, 2.0), (.230, .0522, .0440, -.0844, 2.0), (.240, .0357, .0245, -.0633, 2.0), (.2465, .0158, .002, -.038, 2.0)]


# ------------------------------------------------------------------ painted clothes
def paint_top(c, P, N, isle, iu, iv, top, bare):
    """A top of one of these kinds: tee, polo, scrubs, hoodie, zip (a cardigan or a jacket, open at the neck), blazer. Over it, if asked: an apron, a work vest."""
    K, kind = kit, top.get("kind", "tee")
    male = K.HAND >= 1.0
    x, y, z = P.T
    ax = np.abs(x)
    base = K.CLOTH
    dark, thread, rib = top.get("dark", shade(base, .64)), top.get("thread", shade(base, 1.35)), top.get("rib", base)
    if kind in ("flannel", "fishing", "college", "utility", "track", "canvas"):
        return paint_layers(c, P, isle, iu, iv, top, kind, dark, thread)
    c.times(1 + .045 * ob.noise(P, .014, 3) + .035 * ob.noise(P, .0035, 4))
    if isle == "sleeve":
        if bare is not None:
            t = (P - K.S) @ K.UP
            c.lay(band(t, bare - .0150, bare - .0135, .0010), dark, .6)
            c.lay(band(t, bare - .003, bare + .002, .002), dark, .8)
            arm = np.clip((t - bare) / .0015 + .5, 0, 1)
            c.lay(arm, K.SKIN)
            c.lay(arm * np.clip(1 - (t - bare) / .020, 0, 1), K.SKIN_DARK, .55)
            c.lay(arm * band(iv, .50, .56, .03) * band(iu, .30, .70, .1), K.SKIN_DARK, .16)        # the inside of the elbow
            c.times(1 + arm * .02 * ob.noise(P, .006, 12))
            return c
        if kind == "coverall":
            grease(c, P, z > 0, .252, 1.164, .017, .036)
            c.lay(band(iv, .915, .918, .002), dark)
        if kind == "fleece":
            c.times(1 + .12 * ob.noise(P, .002, 8))
        if kind in ("hoodie", "zip", "fleece"):
            cuff = np.clip((iv - .862) / .004 + .5, 0, 1) * (iv < .962)
            c.lay(cuff, dark, .30)
            c.times(1 + .10 * cuff * np.sin(iu * 2 * math.pi * 26))
            c.times(1 - .25 * band(iv, .852, .864, .004))
        elif kind == "blazer":
            for v in (.880, .905, .930):
                c.lay(oval(iu, iv, .62, v, .016, .0085, .3), top.get("button", "#2a2426"))
            c.lay(band(iv, .946, .952, .0015), dark, .6)
        else:
            c.lay(band(iv, .930, .934, .0015), dark, .6)
        c.lay(band(iu, .0, .008, .003) + band(iu, .992, 1.0, .003), dark, .5)
        c.lay(band(iv, .0, .012, .004), dark, .45)
        c.lay(iv > .962, shade(base, .28))
        return c
    front, behind = z > .0, z < -.02
    ring = np.sqrt(x * x + (z + .024) ** 2 + (y - 1.505) ** 2)
    r0 = (.066 if male else .058) + top.get("neck", 0) + .032 * np.clip(z / .05, 0, 1) * np.clip(1 - ax / .08, 0, 1)
    gap = r0 - ring                                                     # how far inside the neckline, in metres
    foot = top.get("foot")
    if foot and "open" not in top:                                       # a V
        s = top.get("slope", 2.1)
        gap = np.where(front, np.maximum(gap, (y - foot - ax * s) / math.sqrt(1 + s * s)), gap)
    if "open" in top:
        f, widen, wide = top["open"]
        gap = np.where(front & (y > f), np.maximum(gap, np.clip((y - f) * widen, 0, wide) - ax), gap)
    gap = np.where(y > 1.18, gap, -1.0)
    if kind == "shirt" and top.get("tie"):
        gap = np.minimum(gap, y - 1.530)
    inside = np.clip(gap / .0015 + .5, 0, 1)
    under = top.get("under")                                             # what is worn beneath, seen in the opening
    if under:
        c.lay(inside, under)
        if top.get("check"):
            a_, b_ = top["check"]
            c.lay(inside * (band(np.mod(x, .018), .0, .006, .001) * .6), a_, .55)
            c.lay(inside * (band(np.mod(y, .018), .0, .006, .001) * .6), a_, .55)
            c.lay(inside * np.clip(band(np.mod(x + .009, .018), .0, .0016, .0008) + band(np.mod(y + .009, .018), .0, .0016, .0008), 0, 1), b_, .6)
        c.times(1 - .32 * inside * np.clip(1 - gap / .013, 0, 1))
        r1 = (.060 if male else .054) + top.get("under_neck", 0) + .026 * np.clip(z / .05, 0, 1) * np.clip(1 - ax / .08, 0, 1)
        g1 = np.where(front, np.maximum(r1 - ring, (y - top.get("under_foot", 1.425) - ax * 2.0) / 2.24), r1 - ring)
        bare_ = np.clip(g1 / .0015 + .5, 0, 1) * inside
        c.lay(inside * band(-g1, 0, .010, .0012), shade(under, .84))
        if top.get("under_shirt"):
            placket = front * inside * (g1 < 0)
            c.lay(placket * band(x, .012, .014, .001), shade(under, .62))
            for height in (1.315, 1.237, 1.159):
                c.lay(placket * oval(x, y, 0, height, .005, .005), "#d6dfdf")
            collar = placket * band(-g1, .006, .028, .001) * (y > 1.355)
            c.times(1 + .16 * collar)
            c.lay(collar * band(-g1, .025, .028, .001), shade(under, .64))
        c.lay(bare_, K.SKIN)
        c.lay(bare_ * np.clip(1 - g1 / .006, 0, 1), K.SKIN_DARK, .5)
    else:
        c.lay(inside, K.SKIN)
        c.lay(inside * np.clip(1 - gap / .007, 0, 1), K.SKIN_DARK, .5)
    off = 1 - inside
    edge = -gap
    if kind in ("shirt", "coverall"):
        collar = off * band(edge, 0, .022, .001) * (y > 1.38)
        c.times(1 + .07 * collar)
        c.lay(collar * band(edge, .019, .022, .001), dark, .8)
        point = front * off * band(ax, .018, .073, .001) * band(y, 1.355 + 1.5 * (ax - .018), 1.45, .001)
        if not top.get("tie") and not (kind == "shirt" and foot):
            c.lay(point, dark, .28)
        c.lay(front * off * band(ax, .014, .016, .001), dark, .65)
        if kind == "shirt":
            for height in (1.32, 1.24, 1.16, 1.08, 1.0, .92):
                c.lay(front * oval(x, y, 0, height, .005, .005), dark)
            pocket(c, front, x - .091, y, 1.205, 1.305, .040, dark, thread)
            if top.get("tie"):
                tie, stripe = top["tie"]
                width = np.interp(y, [1.025, 1.068, 1.400, 1.476, 1.512], [0, .041, .015, .012, .019])
                on = front * band(y, 1.025, 1.530, .001) * band(ax - width, -1, 0, .001)
                c.lay(on, tie)
                c.lay(on * (y < 1.476) * band(np.mod(y - .55 * x, .046), 0, .004, .001), stripe)
                c.lay(on * band(y, 1.473, 1.477, .001), shade(tie, .54))
                flat = np.stack([ax, y, 0 * y], 1)                        # the collar's two points, either side of the knot
                leaf = [V(.020, 1.520, 0), V(.047, 1.450, 0), V(.078, 1.500, 0)]
                c.lay(front * lines(flat, leaf, .0016, .0008), dark, .85)
                c.lay(front * lines(flat - V(.002, -.004, 0), leaf, .0040, .0030), dark, .20)
        else:
            c.lay(front * off * band(ax, 0, .006, .001), dark)
            c.lay(front * off * band(ax, 0, .002, .001), thread, .6)
            c.lay(band(y, .995, 1.042, .002), dark, .5)
            for centre in (-.099, .099):
                pocket(c, front, x - centre, y, 1.194, 1.316, .054, dark, thread)
                c.lay(front * band(x - centre, -.054, .054, .001) * band(y, 1.283, 1.286, .001), dark)
            grease(c, P, front, -.094, 1.146, .028, .021)
            for offset in (0, .011, .019):
                grease(c, P, front, .088 + offset, 1.236 - offset, .008, .064, .55)
    if kind == "fleece":
        c.times(1 + .12 * off * ob.noise(P, .002, 8))
        c.lay(off * band(edge, 0, .028, .001), dark, .32)
        c.lay(front * off * band(y, 1.265, 1.445, .001) * band(ax, 0, .005, .001), dark)
        c.lay(front * oval(x, y, 0, 1.316, .005, .014), thread)
        c.lay(band(y, K.HEM, K.HEM + .035, .002), dark, .32)
    if top.get("reflective"):
        c.lay(band(y, 1.107, 1.152, .001), top["reflective"])
        c.lay(band(y, 1.110, 1.149, .001), "#e1e5df", .42)
    if kind in ("tee", "scrubs"):
        w = .016 if kind == "tee" else .012
        c.lay(off * band(edge, 0, w, .0012), rib, 1.0 if rib != base else 0)
        c.times(1 + .07 * off * band(edge, 0, w, .0012))
        c.lay(off * band(edge, w, w + .0016, .0008), dark, .65)
    if kind == "polo":
        flap = off * band(edge, 0, .030, .0012) * (y > 1.385)
        c.times(1 + .08 * flap)
        c.lay(off * band(edge, .0292, .0312, .0009) * (y > 1.385), dark, .8)
        c.lay(front * off * (y > 1.30) * (y < 1.44) * band(ax, .0120, .0136, .0008), dark, .6)
        for yb in (1.392, 1.350):
            c.lay(front * off * oval(x, y, 0, yb, .0050, .0050, .3), "#ddd8cc")
    if kind == "scrubs":
        pocket(c, front, x - .078, y, 1.222, 1.322, .043, dark, thread)
        c.lay(front * band(x - .078, .012, .0165, .0008) * band(y, 1.312, 1.336, .001), "#2c5a8c")
        c.lay(front * band(x + .080, -.0175, .0175, .001) * band(y, 1.236, 1.286, .001), "#f0eee8")           # her card, on a clip
        c.lay(front * band(x + .080, -.0175, .0175, .001) * band(y, 1.272, 1.286, .001), "#3a6ea0")
        c.lay(front * band(x + .080, -.0125, .0000, .001) * band(y, 1.246, 1.264, .001), "#9a7a68")
        c.lay(front * band(x + .080, -.0020, .0020, .0008) * band(y, 1.286, 1.302, .001), "#3a3a3a")
    if kind == "hoodie":
        hood = off * np.clip(behind * np.clip((.118 - np.hypot(ax * .95, (y - 1.440) * 1.25)) / .004, 0, 1), 0, 1)
        c.times(1 - .16 * hood * np.clip((1.425 - y) / .05, 0, 1))
        c.lay(off * behind * band(np.hypot(ax * .95, (y - 1.440) * 1.25), .1165, .1195, .001), dark, .8)
        c.lay(off * band(edge, 0, .024, .0015), dark, .22)
        c.lay(off * band(edge, .023, .0250, .0009), dark, .8)
        for sgn in (1, -1):
            q = P * V(sgn, 1, 0)
            c.lay(front * lines(q, curve(V(.030, 1.418, 0), V(.033, 1.385, 0), V(.030, 1.350, 0)), .0042, .0010), top.get("cord", "#ddd6c6"))
            c.lay(front * lines(q, [V(.030, 1.350, 0), V(.0298, 1.336, 0)], .0056, .0010), shade(top.get("cord", "#ddd6c6"), .6))
        px = np.interp(y, [.955, 1.000, 1.080], [.125, .125, .078])                                            # the pouch
        pouch = front * band(ax - px, -1, 0, .0012) * band(y, .955, 1.080, .0012)
        c.times(1 + .05 * pouch)
        c.lay(front * (band(ax - px, -.0016, .0016, .001) * band(y, .955, 1.080, .001) + band(ax, -1, .078, .001) * band(y, 1.0785, 1.0810, .0008)), dark, .8)
        ribbed(c, x, y, z, K.HEM + .050, dark)
        if top.get("letter"):                                                                                   # a school's big O, outlined
            d = ((ax / .044) ** 3.2 + (np.abs(y - 1.232) / .056) ** 3.2) ** (1 / 3.2) * .050 - .042
            c.lay(front * off * band(np.abs(d), -1, .0155, .0012), top["letter"][1])
            c.lay(front * off * band(np.abs(d), -1, .0110, .0012), top["letter"][0])
    if "open" in top:
        f = top["open"][0]
        seam_ = front * (y <= f + .003)
        if kind == "zip":
            c.lay(off * band(edge, 0, .020, .0012) * (y > 1.36), dark, .30)
            c.lay(off * band(edge, .0195, .0215, .001) * (y > 1.36), dark, .8)
            c.lay(front * off * (y > f) * band(edge, 0, .0035, .0008), "#8c8272")
            c.lay(seam_ * band(ax, -1, .0045, .001), shade(base, .5))
            c.lay(seam_ * band(ax, -1, .0018, .0008) * (np.sin(y * 2600) > -.2), "#b9ab94")
            c.lay(front * oval(x, y, 0, f - .010, .0040, .012, .4), "#b9ab94")
            for sgn in (1, -1):
                q = P * V(sgn, 1, 1)
                c.lay(front * lines(q * V(1, 1, 0), [V(.088, 1.085, 0), V(.118, .985, 0)], .0075, .0012), dark, .75)
            ribbed(c, x, y, z, K.HEM + .045, dark)
        if kind == "blazer":
            k = np.clip((y - f) / .13, 0, 1)
            lap = front * off * (y > f) * band(edge, 0, .010 + .046 * k, .0012) * (y < 1.47)
            c.times(1 + .10 * lap)
            c.lay(front * off * (y > f) * (y < 1.47) * band(edge, .0092 + .046 * k, .0112 + .046 * k, .0009), dark, .9)
            c.lay(front * off * band(y - 1.392 - .35 * (edge - .03), -.0012, .0012, .0008) * band(edge, .016, .056, .001), dark, .9)      # the notch
            c.lay(off * (1 - front) * band(edge, .034, .036, .001) * (y > 1.40), dark, .8)
            c.lay(seam_ * band(x, .0135, .0152, .0008), dark, .85)
            c.lay(front * oval(x, y, .002, f - .012, .0088, .0088, .3), top.get("button", "#2a2426"))
            px = ax - .100
            c.lay(front * band(px, -.040, .040, .001) * band(y + .10 * px, 1.018, 1.021, .0008), dark, .9)
            c.lay(front * band(px, -.040, .040, .001) * band(y + .10 * px, .985, .9870, .0008), dark, .7)
            c.lay(front * band(np.abs(px), .0390, .0405, .0008) * band(y + .10 * px, .986, 1.020, .001), dark, .7)
            c.lay(behind * band(ax, -1, .0012, .001) * (y < 1.44), dark, .7)
            c.lay(front * (y < 1.30) * band(ax - .072 - .05 * (1.14 - y) ** 2, -.0009, .0009, .0008), dark, .45)      # darts
    if kind in ("tee", "scrubs", "polo"):
        c.lay(band(y, K.HEM + .016, K.HEM + .0175, .0008), dark, .6)
    if top.get("stripe"):
        c.lay(off * band(np.mod(y, .040), 0, .014, .001), top["stripe"], .9)
    side = band(z + .006, -.0016, .0016, .001) * (ax > .09) * (y < 1.30)
    c.lay(side, dark, .5)
    c.lay(np.clip((K.HEM + .004 - y) / .003, 0, 1), dark, .5)
    if top.get("vest"):
        vest(c, x, y, z, edge, top["vest"])
    if top.get("apron"):
        apron(c, x, y, z, edge, top["apron"])
    return c


def paint_layers(c, P, isle, iu, iv, top, kind, dark, thread):
    """Long sleeves and a continuous front. Paint the skin last, outside the weave."""
    K = kit
    x, y, z = P.T
    ax = np.abs(x)
    base = K.CLOTH
    front = z > 0
    sleeve = isle == "sleeve"
    c.times(1 + .035 * ob.noise(P, .009, 3) + .025 * ob.noise(P, .003, 4))
    if kind in ("flannel", "fishing"):
        broad, fine = top["plaid"]
        # Run the check around the sleeve, and around the sides of the shirt.
        across = iu * .32 if sleeve else np.arctan2(x, z + .008) * .14
        if not sleeve:                                              # over the shoulders the check hangs straight, or it runs together at the neck
            over = ease(y, 1.36, 1.43)
            across = across * (1 - over) + np.where(front, x, np.sign(x) * .44 - x) * over
        down = iv * .60 if sleeve else y
        for coord in (across, down):
            c.lay(band(np.mod(coord, .040), 0, .016, .001), broad, .54)
            c.lay(band(np.mod(coord, .040), .027, .030, .001), fine, .75)
    if sleeve:
        cuff = band(iv, .872, .962, .003)
        c.lay(cuff, top.get("rib", base), .82)
        c.lay(band(iv, .866, .872, .002), dark, .65)
        if kind in ("college", "track"):
            c.times(1 + .08 * cuff * np.sin(iu * 2 * math.pi * 24))
        else:
            c.lay(cuff * oval(iu, iv, .59, .918, .020, .010), top["button"])
        if kind == "canvas":
            c.lay((x < 0) * oval(iv, iu, .71, .57, .09, .16) * (1 + ob.noise(P, .022, 61)), dark, .12)
        c.lay(iv > .962, dark)
        return c

    ring = np.sqrt(x * x + (z + .024) ** 2 + (y - 1.505) ** 2)
    neck = (.067 if K.HAND >= 1 else .058) - ring
    neck = np.where(y > 1.40, neck, -1)
    if kind in ("track", "utility", "fishing", "college"):
        neck = np.minimum(neck, y - 1.600)                          # shut at the throat
    if kind in ("flannel", "canvas"):
        foot, slope, width = top["open"]
        opening = np.clip((y - foot) * slope, 0, width) - ax
        opening = np.where(front, opening, -1)
        inside = np.clip(opening / .002 + .5, 0, 1)
        c.lay(inside, top["under"])
        c.lay(inside * band(opening, 0, .009, .002), dark, .45)
        c.lay(inside * band(-neck, .009, .020, .001), shade(top["under"], .78))
        c.lay(front * band(-opening, 0, .018, .001), base, .68)
        c.lay(front * band(-opening, .014, .017, .001), dark, .85)
        for height in (1.31, 1.23, 1.15, 1.07, .99, .91):
            c.lay(front * (x > 0) * oval(opening, y, -.009, height, .005, .005), top["button"])
    if kind in ("utility", "fishing", "track"):
        c.lay(front * band(ax, 0, .013, .001), dark, .38)
        c.lay(front * band(ax, .010, .013, .001), dark, .8)
        if kind == "fishing":
            for height in (1.32, 1.24, 1.16, 1.08, 1.0, .92):
                c.lay(front * oval(x, y, 0, height, .005, .005), top["button"])
        else:
            c.lay(front * band(ax, 0, .003, .001), thread)
            c.lay(front * oval(x, y, 0, 1.403, .005, .014), thread)
    if kind in ("flannel", "fishing", "utility", "canvas"):
        # The collar's two points: beside the opening, or either side of the button.
        near, tip, far = ((.066, 1.500), (.088, 1.392), (.124, 1.462)) if kind in ("flannel", "canvas") else ((.016, 1.520), (.050, 1.440), (.084, 1.500))
        flat = np.stack([ax, y, 0 * y], 1)
        side = lambda p, q: ((ax - p[0]) * (q[1] - p[1]) - (y - p[1]) * (q[0] - p[0])) / math.dist(p, q)
        leaf = np.clip(.5 - side(near, tip) / .0015, 0, 1) * np.clip(.5 - side(tip, far) / .0015, 0, 1) * (y > 1.38)
        c.lay(front * leaf, base, .55)
        c.lay(front * lines(flat, [V(*near, 0), V(*tip, 0), V(*far, 0)], .0018, .0008), dark, .9)
    if kind == "college":
        # Two block letters in an arch, sewn across the chest.
        h = y - 1.24 + 2.3 * x * x
        a = band(x, -.096, -.010, .002) * band(h, -.045, .045, .002)
        a *= 1 - band(x, -.074, -.010, .002) * band(h, -.024, .024, .002)
        v = band(np.abs(x - .055) - .68 * (h + .045), -.010, .010, .002) * band(h, -.045, .045, .002)
        c.lay(front * np.maximum(a, v), top["letter"])
        c.lay(front * band(ax, 0, .091, .002) * band(h, -.062, -.058, .001), thread)
    if kind in ("college", "track"):
        ribbed(c, x, y, z, K.HEM + .055, dark)
        c.lay(band(-neck, 0, .024, .001), top["rib"])
    if kind == "track":
        c.lay(band(y, 1.333, 1.351, .002) * (ax > .014), thread, .85)
    if kind == "fishing":
        vest_colour = top["fishing"]
        border = np.maximum(.032 + .48 * np.maximum(y - 1.28, 0) - ax, neck + .015)
        on = np.where(front, border, neck + .015)
        c.lay(on < 0, vest_colour)
        dark, thread = shade(vest_colour, .65), shade(vest_colour, 1.18)
        c.lay(band(on, -.014, 0, .001), dark, .65)
        c.lay(front * band(ax, .033, .037, .001) * (y < 1.28), thread)
    if kind in ("utility", "fishing"):
        for centre, bottom, height in ((-.102, .96, 1.112), (.102, .96, 1.112), (.101, 1.192, 1.298)):
            px = x - centre
            pocket(c, front, px, y, bottom, height, .052, dark, thread)
            flap = front * band(px, -.053, .053, .001) * band(y, height - .033, height, .001)
            c.lay(flap, dark, .28)
            c.lay(flap * oval(px, y, 0, height - .022, .006, .006), top["button"])
    if kind in ("track", "canvas"):
        c.lay(front * band(ax + .34 * (y - 1.06), .108, .118, .002) * band(y, .98, 1.12, .002), dark, .8)
    if kind == "flannel":
        pocket(c, front, x + .102, y, 1.185, 1.288, .041, dark, thread)
    if kind == "canvas":
        wear = front * oval(x, y, .126, 1.03, .033, .062, 1.2)
        c.lay(wear * (1 + .65 * ob.noise(P, .014, 21)), thread, .14)
    c.lay(band(y, K.HEM + .014, K.HEM + .018, .001), dark, .58)
    c.lay(band(-neck, 0, .009, .001), dark, .6)
    c.lay(np.clip(neck / .0015 + .5, 0, 1), K.SKIN)
    return c


def pocket(c, on, px, y, low, high, half, dark, thread):
    foot = low + .012 * np.clip(np.abs(px) / half, 0, 1)
    box = on * band(px, -half, half, .0012) * band(y, foot, high, .0012)
    inner = on * band(px, -half + .0025, half - .0025, .0012) * band(y, foot + .0025, high - .0025, .0012)
    c.times(1 + .05 * box)
    c.lay(np.clip(box - inner, 0, 1), dark, .7)
    c.lay(on * band(px, -half, half, .001) * band(y, high - .016, high - .0145, .0008), dark, .45)


def ribbed(c, x, y, z, high, dark):
    hem = np.clip((high - y) / .0015 + .5, 0, 1)
    c.lay(hem, dark, .30)
    c.times(1 + .10 * hem * np.sin(np.arctan2(x, z + .004) * 150))
    c.times(1 - .25 * band(y, high - .002, high + .004, .002))


def vest(c, x, y, z, edge, v):
    """A road worker's vest: bright cloth, two bands round him and one over each shoulder, a zip."""
    ax, front = np.abs(x), z > 0
    hole = np.where(front, np.maximum(-edge, (y - 1.300 - ax * 1.9) / 2.15), .012 - edge)                     # a deep V in front
    on = np.clip(-hole / .0015 + .5, 0, 1) * np.clip((.1640 + .5 * np.clip(1.28 - y, 0, 1) - ax) / .0015 + .5, 0, 1)
    c.lay(on, v["colour"])
    c.times(1 + on * (.05 * np.sin(x * 2200) * np.sin(y * 2200)))                                            # mesh
    c.lay(on * band(-hole, -.0, .007, .001), shade(v["colour"], .45), .0)
    c.lay(on * band(hole, -.0085, 0, .001), v["trim"], .9)
    for y0 in (1.010, 1.120):
        c.lay(on * band(y, y0 - .030, y0 + .030, .0012), v["trim"])
        c.lay(on * band(y, y0 - .019, y0 + .019, .0012), "#cfd3d4")
        c.times(1 + on * band(y, y0 - .019, y0 + .019, .0012) * .08 * np.sin((x + y) * 1500))
    over = on * (y > 1.150) * band(ax - .100, -.028, .028, .0012)
    c.lay(over, v["trim"])
    c.lay(over * band(ax - .100, -.018, .018, .0012), "#cfd3d4")
    c.lay(on * front * band(ax, -1, .0045, .001), "#33362c")
    c.lay(on * front * band(ax, -1, .0016, .0008) * (np.sin(y * 2600) > -.2), "#a9a99a")


def apron(c, x, y, z, edge, a):
    """A kitchen apron: a bib, a strap round the neck, ties round the waist, a pocket with a cloth in it."""
    ax, front = np.abs(x), z > 0
    col, dark = a["colour"], shade(a["colour"], .6)
    wide = np.interp(y, [.80, 1.06, 1.12, 1.345], [.176, .170, .128, .088])
    on = front * np.clip((wide - ax) / .0015 + .5, 0, 1) * np.clip((1.345 - y) / .0015 + .5, 0, 1)
    strap = front * (y > 1.33) * lines(np.stack([ax, y, 0 * y], 1), [V(.082, 1.335, 0), V(.073, 1.43, 0), V(.070, 1.50, 0)], .015, .0012) + (1 - front) * band(edge, .004, .018, .0012) * (y > 1.40)
    tie = np.clip(1 - on, 0, 1) * band(y, 1.062, 1.077, .0012)
    c.times(1 - .22 * front * np.clip((.0060 - np.abs(wide + .004 - ax)) / .006, 0, 1) * (y < 1.34))
    c.lay(np.clip(strap + tie, 0, 1), col)
    c.lay(on, col)
    c.times(1 + on * .05 * ob.noise(np.stack([x, y, z], 1), .004, 44))
    c.lay(on * band(wide - ax, .0055, .0070, .0008) + on * band(y, 1.3370, 1.3385, .0008), dark, .8)
    px = ax - .0
    c.lay(on * (band(y, 1.0100, 1.0118, .0008) * (ax < .110) + band(np.abs(ax - .110), -1, .0010, .0008) * (y < 1.011) * (y > .90) + band(ax, -1, .0010, .0008) * (y < 1.011) * (y > .90)), dark, .85)
    c.lay(on * band(x + .060, -.020, .018, .0015) * band(y, .945 + .10 * (x + .060), 1.020, .002), "#e6e1d6")
    c.lay((1 - front) * band(ax, -1, .016, .002) * band(y, 1.050, 1.088, .002), col)                          # the bow behind
    c.lay((1 - front) * band(ax - .010 - .25 * (1.055 - y), -.0055, .0055, .0012) * band(y, .965, 1.055, .001), col)


def padded_sheet(b, ss):
    """Extend the nearest painted edges into gaps crossed by simplified far triangles."""
    img = HERS["paint"](b, ss)
    empty = np.all(img == ob.rgb("#6b5a4a"), axis=2)
    while empty.any() and not empty.all():
        for axis in (0, 1):
            for step in (-1, 1):
                target = [slice(None)] * 2
                source = target.copy()
                target[axis] = slice(1, None) if step == 1 else slice(None, -1)
                source[axis] = slice(None, -1) if step == 1 else slice(1, None)
                target, source = tuple(target), tuple(source)
                fill = empty[target] & ~empty[source]
                img[target][fill] = img[source][fill]
                empty[target][fill] = False
    return img


def paint_plain(c, P, N, isle, iu, iv, low):
    """Trousers that are not jeans: an ironed crease or none, cargo pockets or none."""
    K = kit
    x, y, z = P.T
    lx = np.abs(x) - K.HIP[0]
    ax = np.abs(x)
    dark, light = K.DENIM_DARK, K.DENIM_LIGHT
    c.times(1 + .035 * ob.noise(P * V(1, .4, 1), .004, 7) + .05 * ob.noise(P, .03, 8))
    front = np.clip(N[:, 2] * 2.5, 0, 1)
    c.lay(front * oval(lx, y, .004, K.KNEE[1] + .01, .046, .070, 1.1), light, .22)
    c.lay(band(y, -1, .10, .08), dark, .25)
    c.lay(band(z - .002, -.0016, .0016, .001) * (lx > .03) * (y < .93) + band(z - .004, -.0016, .0016, .001) * (lx < -.02) * (y < .80), dark, .7)
    if low.get("crease"):
        c.lay(front * band(lx, -.0010, .0022, .002) * (y < .80), light, .40)
    if low.get("cargo"):
        q = z - .002
        box = (lx > .02) * band(q, -.055, .050, .0015) * band(y, .545, .690, .0015)
        inner = (lx > .02) * band(q, -.0520, .0470, .0012) * band(y, .548, .687, .0012)
        c.times(1 + .06 * box)
        c.lay(np.clip(box - inner, 0, 1) + (lx > .02) * band(q, -.055, .050, .0015) * band(y, .652, .6545, .0008), dark, .85)
    if low.get("band"):                                                                                       # a road worker's silver band below the knee
        c.lay(band(y, .300, .345, .0015), "#cfd3d4")
    c.lay(band(ax, -1, .0014, .001) * (y > .80), dark, .7)
    c.lay(lines(np.stack([ax, y, np.zeros_like(y)], 1), [V(.120, .93, 0), V(.158, .800, 0)], .0022, .0010) * (z > .0), dark, .8)
    if isle == "leg":
        c.lay(band(iv, .925, .931, .0015), dark, .5)
        if low.get("kind") == "cuffed":
            turn = band(iv, .890, .975, .003)
            c.lay(turn, light, .65)
            c.lay(band(iv, .885, .892, .002), dark, .85)
            c.lay(band(iv, .901, .905, .002), dark, .45)
        if low.get("kind") == "track":
            c.lay(band(iv, .90, .975, .002), dark, .38)
            c.lay(band(iv, .898, .904, .002), light, .5)
        c.lay(iv > .975, shade(K.DENIM, .3))
    return c


# ------------------------------------------------------------------ hair, hats, faces
def paint_short(c, P, N, iu, iv, hair, cut):
    K = kit
    h = P - K.J
    a = np.degrees(np.arctan2(np.abs(h[:, 0]), h[:, 2] + .012))
    light, grey = K.HAIR_LIGHT, hair.get("grey", 0.0)
    if hair.get("silver"):
        strand = ob.noise(P, .014, 5)
        wave = np.sin(52 * iu + 4 * iv + strand)
        c.lay(.5 + .5 * wave, light, .75)
        c.times(1 + .018 * strand)
    elif hair.get("soft_curls"):
        size = hair["curly"]
        strand = ob.noise(P, size, 5)
        # Bent strands with a soft grey trough and a white crest.
        wave = np.sin(2 * math.pi * (h[:, 1] / size + .38 * np.sin(h[:, 0] * 280 + h[:, 2] * 190) + .55 * strand))
        c.lay(.5 + .5 * wave, light)
        c.times(1 + .025 * strand)
    elif hair.get("curly"):
        size = hair["curly"]
        big, small = ob.noise(P, size, 5), ob.noise(P, size * .5, 6)
        c.times(1 + .26 * big + .22 * small)
        c.lay(np.clip(-.10 - big * .9 - small * .5, 0, 1), shade(K.HAIR_C, .45), .65)
        c.lay(np.clip(big * .8 + small * .6 - .15, 0, 1), light, .60)
        strand = small
    else:
        strand = ob.noise(np.stack([iu * 900 + 6 * ob.noise(np.stack([iu * 30, iv * 3, iv * 0], 1), 1.0, 2), iv * 5, iv * 0], 1), 1.0, 5)
        c.times(1 + .22 * strand)
        c.lay(np.exp(-((h[:, 1] - .195) / .030) ** 2) * np.clip(.5 + strand, 0, 1), light, .40)
    if grey:
        temple = np.clip((a - 45) / 30, 0, 1) * np.clip((.175 - h[:, 1]) / .06, 0, 1)
        c.lay(np.clip(temple * (.62 + .55 * strand) + .16 + .8 * strand * grey, 0, 1), hair.get("grey_colour", "#9a948c"), .78 * grey)
    edge = np.interp(a, *cut)
    if not hair.get("silver"):
        fade = np.clip(1 - (h[:, 1] - edge) / .009, 0, 1)
        if hair.get("style") == "long":
            fade *= (h[:, 1] > 0) * np.clip((110 - a) / 20, 0, 1)   # round the face only: behind, the hair runs on past the neck
        c.lay(fade, K.SKIN_DARK, .45)
    hat = hair.get("hat")
    if hair.get("mesh"):
        col = hair["hat_colour"]
        crown = iv < .443
        c.lay(crown, col)
        mesh = crown * (h[:, 2] < .018)
        holes = np.sin(2 * math.pi * 48 * iu) * np.sin(2 * math.pi * 30 * iv)
        c.lay(mesh * (holes > .32), hair["mesh"], .75)
        c.lay(band(iv, .443, .662, .002), col)
    elif hat == "visor":
        c.lay(band(h[:, 1], .1605, .1885, .0012), hair["hat_colour"])   # by height, not by the sheet's rows, whose edge is stepped
        c.lay(band(h[:, 1], .1865, .1875, .0006), shade(hair["hat_colour"], .85))
    elif hat:
        col = hair["hat_colour"]
        line = np.interp(a, [0, 60, 180], [.1595, .150, .138])
        on = np.clip((h[:, 1] - line) / .0012 + .5, 0, 1)
        c.lay(on, col)
        c.times(1 + on * .05 * ob.noise(P, .004, 51))
        if hat == "cap":
            fan = np.abs(np.mod(a + 30, 60) - 30)
            c.lay(on * np.clip(1 - fan * np.hypot(h[:, 0], h[:, 2] + .012) * .0175 / .0013, 0, 1), shade(col, .6), .7)
            c.lay(on * band(h[:, 1] - line, .0085, .0100, .0008), shade(col, .6), .6)
            c.lay(on * (h[:, 2] > 0) * oval(h[:, 0], h[:, 1], 0, .193, .017, .0140, .2), hair.get("badge", "#e8e2d2"))
            c.lay(on * (h[:, 2] > 0) * (np.abs(np.hypot(h[:, 0] / .0085, (h[:, 1] - .193) / .0080) - .8) < .22), shade(col, .7))
        else:
            wv = np.sin((h[:, 0] + h[:, 1]) * 1500) * np.sin((h[:, 2] - h[:, 1]) * 1500)
            c.times(1 + on * .10 * wv)
            c.lay(on * band(h[:, 1] - line, .0, .0100, .0010), shade(col, .62), .5)
            c.lay(on * band(np.abs(h[:, 0]), -1, .0012, .001), shade(col, .6), .6)
    return c


def paint_bits(isle, P, N, iu, iv, hair, face):
    K = kit
    if isle == "brim":
        col = hair["hat_colour"]
        c = ob.Coat(len(P), hair.get("peak", col))
        c.lay(iv > .575, shade(hair.get("peak", col), .45))
        for v in (.20, .32, .44):
            c.lay(band(iv, v, v + .018, .008), shade(hair.get("peak", col), .75), .6)
        return c
    if isle == "bun":
        c = ob.Coat(len(P), K.HAIR_C)
        if hair.get("style") == "pony":
            strand = np.sin(36 * iu + 3 * iv) + ob.noise(P, .005, 61)
            c.times(1 + .18 * strand)
            c.lay(band(iv, .07, .16, .008), hair.get("tie", "#322a27"))
            return c
        q = np.sin(iu * 2 * math.pi * 2 + iv * 9) + .5 * ob.noise(P, .006, 61)
        c.times(1 + .22 * q)
        c.lay(np.clip(q - .5, 0, 1), K.HAIR_LIGHT, .5)
        return c
    c = ob.Coat(len(P), K.SKIN)
    c.lay(np.clip((iv - .50) / .30, 0, 1), K.SKIN_DARK, .72)
    if face.get("earring"):
        h = P - K.J
        c.lay(oval(h[:, 1], h[:, 2], .083, -.014, .0045, .0045, .4), face["earring"])
    return c


def white_beard(c, P, colour):
    x, y, z = (P - kit.J).T
    edge = .074 + .65 * np.maximum(np.abs(x) - .028, 0)
    beard = np.clip((edge - y) / .006, 0, 1) * np.clip((z - .004) / .022, 0, 1)
    beard *= np.clip((y + .080) / .012, 0, 1)
    beard *= 1 - oval(x, y, 0, .052, .026, .011, .25)
    c.lay(beard, colour)
    hairs = ob.noise(np.stack([x, y * .22, z], 1), .0022, 17)        # strands that hang, no two alike
    c.lay(beard * np.clip(.5 + .8 * hairs, 0, 1), "#fffdf6", .55)
    c.lay(beard * np.clip(-.9 * hairs, 0, 1), "#8f8a80", .55)
    return c


def spectacles(c, P, g):
    """Glasses, painted on: a frame round each eye, a bridge, and the arms going back to the ears."""
    h = P - kit.J
    ax, hy, fwd = np.abs(h[:, 0]), h[:, 1], h[:, 2]
    fr = np.clip(fwd / .02, 0, 1)
    u, v = (ax - .0345) / g.get("wide", .0205), (hy - .1165) / g.get("high", .0150)
    n = 2.0 if g.get("round") else 4.0
    r = (np.abs(u) ** n + np.abs(v) ** n) ** (1 / n)
    d = (r - 1) * .0165
    c.lay(fr * band(d, -1, 0, .001), "#dfe8ea", .12)
    wire = g.get("wire", .0014)
    c.lay(fr * band(d, -wire, wire, .0009), g["colour"])
    c.lay(fr * band(ax, -1, .0150, .001) * band(hy - .1205 + 8 * ax * ax, -wire, wire, .0009), g["colour"])
    c.lay((ax > .0535) * (fwd > -.035) * band(hy - .1205, -wire - .0002, wire + .0002, .0009), g["colour"])
    return c


def knuckles(c, iu, iv, skin):
    for u in (.120, .208, .292, .378):
        c.lay(oval(iu, iv, u, .500, .026, .030, 1.0), shade(skin, 1.08, 1.10, 1.12), .35)
    for u in (.164, .250, .335):
        c.lay(oval(iu, iv, u, .520, .014, .050, 1.2), kit.SKIN_DARK, .40)
    return c


def nape(c, x, hy, fwd, clipped):
    back = np.clip((-fwd - .03) / .02, 0, 1)
    c.lay(back * oval(x, hy, 0, -.004, .011, .038, 1.4), kit.SKIN_DARK, .38)
    c.lay(back * band(hy + 1.4 * x * x, -.0275, -.0250, .002) * (np.abs(x) < .045), kit.SKIN_DARK, .32)
    if clipped:
        c.lay(back * np.clip((hy + .012) / .040, 0, 1) * np.clip(.75 + .5 * ob.noise(np.stack([x, hy, fwd], 1), .0016, 19), 0, 1), kit.HAIR_C, .55)
    return c


def grease(c, p, front, centre, height, width, length, tilt=0):
    x, y, z = p.T
    smear = oval(x - tilt * (y - height), y, centre, height, width, length, 1.4)
    ragged = 1 + .23 * ob.noise(p, .019, 71)
    c.lay(front * smear * ragged, "#151619", .28)


def paint_lug(c, p, n):
    man.paint_shoe(c, p, n)
    y, z = p[:, 1], p[:, 2]
    c.lay(band(y, 0, .026, .001), kit.SOLE)
    c.lay(band(y, 0, .012, .001) * band(np.mod(z, .031), 0, .009, .001), "#100e0d")
    c.lay(band(y, .025, .029, .001), kit.WELT)
    return c


def paint_steel(c, p, n):
    paint_lug(c, p, n)
    x, y, z = p.T
    cap = z - .14 * (np.abs(x) - kit.HIP[0]) ** 2 / .05
    c.lay((y > .029) * (cap > .148), kit.TOE, .85)
    c.lay((y > .029) * band(cap, .146, .150, .001), kit.SOLE, .78)
    c.lay((x > 0) * (y > .029) * oval(z, y, .189, .053, .023, .016, 1.2), kit.WELT, .16)
    return c


def ponytail(b, joint):
    """A tied fall of hair, flaring below the elastic and tapering towards the shoulders."""
    b.islands["bun"] = (398, 456, 110, 50)
    start = len(b.tris)
    rings = [(.174, -.111, .014), (.162, -.139, .016), (.130, -.168, .032),
             (.082, -.177, .034), (.031, -.169, .025), (-.018, -.154, .012)]
    grid = []
    for y, z, radius in rings:
        points = [joint + V(radius * math.cos(a), y, z + radius * math.sin(a)) for a in np.arange(8) * math.pi / 4]
        grid.append(b.add(points, [{"head": 1.0}] * 8, "bun"))
    u = np.arange(9) / 8
    b.sheet(grid, [u] * len(grid), [[v] * 9 for v in (.02, .12, .30, .53, .76, .94)], "bun", closed=True)
    tip = b.add([joint + V(0, -.042, -.144)], [{"head": 1.0}], "bun")[0]
    for i in range(8):
        b.tri([grid[-1][i], grid[-1][(i + 1) % 8], tip], [(u[i], .94), (u[i + 1], .94), (u[i], 1)], "bun")
    b.orient(start)


def paint_trainer(shoes):
    def paint(c, p, n):
        K = kit
        k = K.BOOT[0]
        x, y, z = np.abs(np.abs(p[:, 0]) - K.HIP[0] - .012 * ease(p[:, 2], .02, .16)) / k, p[:, 1], p[:, 2] / K.BOOT[1]
        c.times(1 + .06 * ob.noise(p, .008, 41))
        up = np.clip(n[:, 1], 0, 1)
        c.lay(up ** 2 * (z > .115), K.TOE, .50)
        tongue = np.clip((.022 - x) / .002 + .5, 0, 1) * band(z, .030, .118, .002) * (up > .15)
        c.lay(tongue, shoes.get("tongue", K.TOE), .8)
        for z0 in (.046, .062, .078, .094, .108):
            c.lay(np.clip((.025 - x) / .002 + .5, 0, 1) * band(z + .2 * x, z0, z0 + .0055, .0012) * (up > .1), shoes.get("lace", "#ece8de"))
        c.lay(np.clip((-.030 - z) / .002 + .5, 0, 1) * (y > .026), shoes.get("heel", K.SOLE), .9)       # a plain patch at the heel: slanted stripes belong to somebody
        c.lay(np.clip((.0250 - y) / .0015 + .5, 0, 1), K.SOLE)
        c.lay(band(y, .0235, .0260, .001), shade(K.SOLE, .55), .7)
        c.lay(np.clip((.0060 - y) / .0015 + .5, 0, 1), shade(K.SOLE, .45))
        return c
    return paint


def edge_of(ang, low):
    """For each height, how far round from the front the hair begins: read off where it ends (CUTS)."""
    a = np.linspace(0, 180, 361)
    e = np.interp(a, ang, low)
    out = []
    for y in (-.10, .012, .026, .034, .045, .070, .090, .116, .135, .147, .158, .170, .186, .196, .206, .216, .26):
        over = a[e > y]
        v = 200.0 if y < .027 else (float(over.max()) if len(over) else 0.0)
        out.append((y, v, v))
    return ob.Table(out)
