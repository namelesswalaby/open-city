"""Older people for the street: new designs after 23 in mods/base/models/people/.

Run with plain Python: python art/older_folk.py
Each one takes an existing design's head, neck and hands (branches_tailor.Cloth),
greys its hair, and cuts its clothes in the joints' local metres, +Z forward.
Why: about one person in six in the towns Oxgate is modelled on is 65 or over,
and the game had no older women at all (docs/people_looks.md, Part 3).
"""
import json
from math import sin, cos, tau
from pathlib import Path
from branches_tailor import Cloth, trousers, tint
from branches_daywear import panel, handbag

BASE = Path(__file__).resolve().parents[1]/"mods/base"
PEOPLE = BASE/"models/people"


def grey(s, base):
    """Recolour the head's hair (colour role 5) to `base`, keeping each row's shade."""
    for row in s.data["colors"]:
        if row[1] == 5:
            row[0] = tint(base, min(1.12, row[2]))


def readers(s, frame):
    """Thin reading glasses: two open rims, a bridge and the arms to the ears."""
    s.part("head")
    for k in (-1, 1):
        def bar(*pts):
            p = [(x*k, y, z) for x, y, z in pts]
            s.cut(frame, *(p if k > 0 else p[::-1]))
        # Rim round each eye: top, bottom, outer and inner edges.
        bar((.014, .128, .135), (.078, .131, .110), (.078, .124, .111), (.014, .121, .136))
        bar((.016, .095, .134), (.074, .097, .111), (.074, .090, .112), (.016, .088, .135))
        bar((.074, .131, .111), (.080, .131, .109), (.078, .090, .111), (.072, .090, .113))
        bar((.012, .128, .137), (.018, .128, .136), (.018, .088, .136), (.012, .088, .137))
        # Arm back to the ear.
        bar((.078, .124, .110), (.080, .131, .109), (.097, .124, .010), (.096, .119, .011))
    s.cut(frame, (-.012, .118, .139), (-.012, .124, .139), (.012, .124, .139), (.012, .118, .139))


def cardigan(s, b, outfit):
    """A button cardigan over a blouse, long sleeves with ribbed cuffs."""
    _, cloth, rib, blouse, pants, shoe, metal = outfit
    hip, span = b["hips"], b["span"]
    s.part("hips").rings([(-.055, .162*hip, .116, 0), (.04, .178*hip, .126, -.004),
                          (.125, .168*hip, .12, 0)], pants, 12)
    s.part("waist").rings([(-.06, .19*hip, .136, 0), (-.045, .188*hip, .135, 0),
                           (.06, max(.172*span, .19*hip), .133, 0), (.21, .182*span, .134, 0)],
                          [rib, cloth, cloth], 12)
    s.part("chest").rings([(-.035, .178*span, .132, .003), (.06, .19*span, .142, .006),
                           (.13, .198*span, .148, .008), (.205, .205*span, .138, 0),
                           (.276, .214*span, .124, 0), (.296, .175*span, .102, 0),
                           (.31, .08, .074, 0)], cloth, 14)
    # The blouse shows in a V between the cardigan's fronts.
    for k in (-1, 1):
        panel(s, k, blouse, (0, .16, .156), (0, .262, .143), (.05, .252, .142))
        panel(s, k, blouse, (0, .262, .143), (0, .31, .094), (.058, .306, .102), (.05, .252, .142))
        panel(s, k, rib, (.018, .02, .143), (.018, .16, .158), (.05, .252, .144), (.058, .244, .147),
              (.03, .158, .16), (.03, .02, .144))
    if not s.far:
        for y in (.04, .09, .14):
            s.disc(.024, y, .147, .007, metal)
    for side, k in (("_l", 1), ("_r", -1)):
        s.part("collar"+side).rings([(-.067, .112, .079, 0), (.028, .104, .075, 0),
                                    (.04, .07, .055, 0)], cloth, 9, k*.068*span)
        s.part("upper"+side).rings([(-.354, .056, .062, 0), (-.2, .068, .076, 0),
                                   (-.04, .082, .088, 0), (.037, .062, .07, 0)], cloth)
        s.part("fore"+side).rings([(-.262, .042, .046, 0), (-.236, .044, .048, 0),
                                   (-.225, .05, .054, 0), (-.06, .062, .064, 0),
                                   (.04, .057, .058, 0)], [rib, rib, cloth, cloth])


def cane(s, wood, tip):
    """A walking cane in the right hand, its foot just off the ground at rest."""
    s.part("hand_r")
    s.rings([(-.78, .011, .011, 0), (-.76, .012, .012, 0), (-.06, .012, .012, 0),
             (-.04, .013, .013, 0)], [tip, wood, wood], 6, 0, .03)
    # The crook over the hand.
    s.rings([(-.05, .012, .012, 0), (-.02, .012, .012, 0)], wood, 6, 0, -.02)
    s.cut(wood, (-.012, -.02, -.02), (.012, -.02, -.02), (.012, -.04, .03), (-.012, -.04, .03))


# The chest's front, as (height, depth) along the centre line, for anything
# laid on it (braces, zips, a vest's fronts). Matches the rings cut below.
FRONT = [(-.035, .136), (.06, .148), (.13, .156), (.205, .138), (.276, .124), (.296, .102)]


def front_z(y, lift=.006):
    for (y0, z0), (y1, z1) in zip(FRONT, FRONT[1:]):
        if y0 <= y <= y1:
            return z0 + (z1-z0)*(y-y0)/(y1-y0) + lift
    return FRONT[-1][1] + lift


def body_rings(s, b, cloth, hem, pants, waist_from=-.06):
    """Hips, waist and chest of a top worn loose to the hip, and the trousers' seat."""
    hip, span = b["hips"], b["span"]
    s.part("hips").rings([(-.055, .162*hip, .116, 0), (.04, .178*hip, .126, -.004),
                          (.125, .168*hip, .12, 0)], pants, 12)
    # The hem is cut wide and deep: the woman's form fills out the hips beneath it.
    s.part("waist").rings([(waist_from, .212*hip, .156, -.006), (waist_from+.016, .208*hip, .152, -.005),
                           (.06, max(.174*span, .19*hip), .134, 0), (.21, .184*span, .136, 0)],
                          [hem, cloth, cloth], 12)
    s.part("chest").rings([(-.035, .18*span, .134, .003), (.06, .192*span, .144, .006),
                           (.13, .2*span, .15, .008), (.205, .207*span, .14, 0),
                           (.276, .216*span, .126, 0), (.296, .177*span, .104, 0),
                           (.31, .08, .074, 0)], cloth, 14)


def sleeves(s, b, cloth, cuff, collar=None):
    span = b["span"]
    for side, k in (("_l", 1), ("_r", -1)):
        s.part("collar"+side).rings([(-.067, .114, .08, 0), (.028, .106, .076, 0),
                                    (.04, .072, .056, 0)], collar or cloth, 9, k*.068*span)
        s.part("upper"+side).rings([(-.354, .058, .064, 0), (-.2, .07, .078, 0),
                                   (-.04, .084, .09, 0), (.037, .064, .072, 0)], cloth)
        s.part("fore"+side).rings([(-.262, .043, .047, 0), (-.234, .045, .049, 0),
                                   (-.222, .052, .056, 0), (-.06, .064, .066, 0),
                                   (.04, .058, .06, 0)], [cuff, cuff, cloth, cloth])


def stand_collar(s, cloth, zip_colour=None, top=.345):
    """A stand-up collar round the neck, on the chest part, and a zip down from it."""
    s.part("chest").rings([(.3, .09, .082, .004), (top, .078, .07, .006)], cloth, 10)
    if zip_colour and not s.far:
        for (y0, y1) in ((.06, .2), (.2, .3)):
            s.cut(zip_colour, (-.004, y0, front_z(y0, .008)), (.004, y0, front_z(y0, .008)),
                  (.004, y1, front_z(y1, .008)), (-.004, y1, front_z(y1, .008)))


def fleece(s, b, o):
    """A fleece quarter-zip pullover, ribbed at the hem and cuffs."""
    _, cloth, rib, _, pants, _, metal = o
    body_rings(s, b, cloth, rib, pants)
    stand_collar(s, cloth, metal)
    sleeves(s, b, cloth, rib)


def windbreaker(s, b, o):
    """A quilted windbreaker to the hip, buttoned to the collar."""
    _, cloth, seam, _, pants, _, metal = o
    body_rings(s, b, cloth, seam, pants, -.085)
    stand_collar(s, cloth)
    if not s.far:
        hip = b["hips"]
        for y in (-.02, .07, .16, .245):
            s.band(y, .003, .2*hip if y < .06 else .21*b["span"], .15 if y < .2 else .142, seam)
        for y in (.0, .09, .18, .27):
            s.disc(.0, y, front_z(y, .01), .008, metal)
    sleeves(s, b, cloth, seam)


def zip_cardigan(s, b, o):
    """A man's zip cardigan with a knit collar, over a collared shirt."""
    _, cloth, rib, shirt, pants, _, metal = o
    body_rings(s, b, cloth, rib, pants)
    stand_collar(s, rib, metal, .335)
    if not s.far:
        for k in (-1, 1):
            panel(s, k, shirt, (.02, .30, .095), (.06, .312, .09), (.035, .286, .118))
    sleeves(s, b, cloth, rib)


def work_shirt(s, b, o, snaps=True):
    """A long-sleeved work shirt tucked into the trousers, collar and placket."""
    _, cloth, trim, _, pants, _, metal = o
    hip, span = b["hips"], b["span"]
    s.part("hips").rings([(-.055, .162*hip, .116, 0), (.04, .18*hip, .127, -.004),
                          (.125, .17*hip, .121, 0)], pants, 12)
    s.part("waist").rings([(-.045, .182*hip, .128, 0), (-.02, .182*hip, .128, 0),
                           (-.008, .18*hip, .129, 0), (.06, .172*span, .13, 0),
                           (.21, .182*span, .135, 0)], ["2a2420", "2a2420", cloth, cloth], 12)
    s.part("chest").rings([(-.035, .178*span, .133, .003), (.06, .19*span, .143, .006),
                           (.13, .198*span, .149, .008), (.205, .205*span, .139, 0),
                           (.276, .214*span, .125, 0), (.296, .175*span, .103, 0),
                           (.31, .08, .074, 0)], cloth, 14)
    s.part("chest")
    for k in (-1, 1):
        panel(s, k, trim, (.0, .292, .112), (.07, .318, .084), (.062, .3, .104), (.02, .282, .122))
    if not s.far:
        s.cut(trim, (-.006, -.03, front_z(-.03)), (.006, -.03, front_z(-.03)),
              (.006, .28, front_z(.28)), (-.006, .28, front_z(.28)))
        for y in (.0, .07, .14, .21):
            s.disc(0, y, front_z(y, .009), .006, metal if snaps else trim)
        for k in (-1, 1):
            s.cut(trim, (.06*k, .2, front_z(.2, .008)), (.12*k, .2, front_z(.2, .008) - .01),
                  (.12*k, .16, front_z(.16, .008) - .01), (.06*k, .16, front_z(.16, .008)))
    sleeves(s, b, cloth, trim)


def braces(s, colour, metal):
    """Two braces from the waistband over the shoulders, crossing behind."""
    s.part("chest")
    for k in (-1, 1):
        pts = [(-.035, .075), (.13, .082), (.276, .095), (.3, .1)]
        for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
            panel(s, k, colour, (x0, y0, front_z(y0, .009)), (x1, y1, front_z(y1, .009)),
                  (x1+.022, y1, front_z(y1, .009)-.004), (x0+.022, y0, front_z(y0, .009)-.004))
        if not s.far:
            s.disc(.086*k, -.03, front_z(-.03, .012), .009, metal)


def vest(s, colour, trim):
    """An open quilted vest over the shirt, both fronts and the back."""
    s.part("chest")
    for k in (-1, 1):
        for (y0, y1) in ((-.035, .06), (.06, .13), (.13, .205), (.205, .27)):
            x0 = .045 if y0 < .2 else .06
            panel(s, k, colour, (x0, y0, front_z(y0, .012)), (x0, y1, front_z(y1, .012)),
                  (.2, y1, front_z(y1, .012) - .05), (.2, y0, front_z(y0, .012) - .05))
        if not s.far:
            panel(s, k, trim, (.045, -.035, front_z(-.035, .014)), (.045, .2, front_z(.2, .014)),
                  (.052, .2, front_z(.2, .014)), (.052, -.035, front_z(-.035, .014)))
        # The back: one panel a side, facing out behind.
        for (y0, y1) in ((-.035, .13), (.13, .27)):
            panel(s, k, colour, (.2, y0, -front_z(y0, .012) + .05), (.2, y1, -front_z(y1, .012) + .05),
                  (0, y1, -front_z(y1, .012)), (0, y0, -front_z(y0, .012)))


def flat_cap(s, cloth, band):
    """A flat cap: a low crown pulled forward and a short stiff brim."""
    s.part("head")
    s.rings([(.165, .112, .122, .006), (.19, .118, .126, .012), (.212, .1, .11, .02),
             (.222, .06, .07, .024)], [band, cloth, cloth], 12)
    s.cut(cloth, (-.085, .172, .128), (.085, .172, .128), (.07, .168, .17), (-.07, .168, .17))


def recolour(s, role, colours):
    """Paint every row of one colour role (6 is a hat) from a light and a dark."""
    light, dark = colours
    for row in s.data["colors"]:
        if row[1] == role:
            row[0] = light if row[2] >= 1 else dark


# Each look: (head design, cloth, rib/trim, blouse/top, trousers, shoes, metal),
# then what is built on it, the hair's grey, and the body's numbers.
LOOKS = {
    24: dict(outfit=(12, "6d7f9c", "56667f", "efe6d6", "5e5a54", "4a3428", "c9a96a"),
             hair="b9b6b0", body=dict(hips=1.12, span=.9, leg=.95, lean=4, clearance=.03),
             build=("cardigan", "readers", "handbag")),
    # Lavender fleece, elastic-waist slacks, white walking shoes, white hair, readers.
    25: dict(outfit=(16, "9d8cc0", "7f6fa3", "", "4b4f5c", "e8e6df", "c9c9cc"),
             hair="dedbd3", body=dict(hips=1.1, span=.88, leg=.94, lean=5, clearance=.034),
             build=("fleece", "readers")),
    # A sage quilted windbreaker buttoned to the collar, navy trousers, and a cane.
    26: dict(outfit=(8, "8a9a7e", "6f7f64", "", "2f3a52", "3a2c24", "b7b0a0"),
             hair="aeaaa3", body=dict(hips=1.16, span=.9, leg=.93, lean=7, clearance=.04),
             build=("windbreaker", "readers", "cane")),
    # A tan zip cardigan over a blue shirt, pressed grey trousers, a flat cap and a cane.
    27: dict(outfit=(14, "a68b64", "8a7252", "9fb4cf", "6b6a68", "3b2a1e", "8c8577"),
             hair="d7d3c8", body=dict(hips=.98, span=.96, leg=.95, lean=7, clearance=.028),
             build=("zip_cardigan", "flat_cap", "cane")),
    # A snap-button denim work shirt, khaki work trousers on braces, a seed cap.
    28: dict(outfit=(3, "4d6a8f", "3a5373", "", "a8946b", "4a3324", "d8d2c0"),
             hair="b3aea5", body=dict(hips=1.1, span=1.06, leg=.95, lean=4, clearance=.05),
             build=("work_shirt", "braces", "readers")),  # design 03's own cream and green seed cap
    # A red plaid flannel shirt under a brown duck vest, faded jeans.
    29: dict(outfit=(23, "8e2f2a", "3b2420", "", "4d6380", "5a3f2a", "b8a989"),
             hair="c2beb5", body=dict(hips=1.05, span=1.04, leg=.96, lean=4, clearance=.04),
             build=("work_shirt", "vest")),
}


def make(number, look):
    head = look["outfit"][0]
    body = json.loads((PEOPLE/f"{head:02}.json").read_text(encoding="utf-8"))
    body.update(look["body"])
    for level in ("near", "far"):
        s = Cloth(body[level], level == "far")
        grey(s, look["hair"])
        o = look["outfit"]
        build = look["build"]
        if "cardigan" in build:
            cardigan(s, body, o)
        elif "fleece" in build:
            fleece(s, body, o)
        elif "windbreaker" in build:
            windbreaker(s, body, o)
        elif "zip_cardigan" in build:
            zip_cardigan(s, body, o)
        elif "work_shirt" in build:
            work_shirt(s, body, o, snaps=number == 28)
        if "braces" in build:
            braces(s, "5a3a24", o[6])
        if "vest" in build:
            vest(s, "7a5a36", "4a3423")
        if "flat_cap" in build:
            flat_cap(s, "5d5a52", "4a4740")
        if "seed_cap" in build:
            recolour(s, 6, ("3f6b3a", "e2d9b8"))
        trousers(s, body, o)
        if "readers" in look["build"]:
            readers(s, "6b6158")
        if "handbag" in look["build"]:
            handbag(s, o[5], o[6])
        if "cane" in look["build"]:
            cane(s, "5a3b26", "222222")
        assert set(s.data["parts"]) == set(body[level]["parts"]), set(body[level]["parts"]) ^ set(s.data["parts"])
        print(number, level, sum(len(t)//4 for p, t in s.data["parts"].values()), "triangles")
        body[level] = s.data
    (PEOPLE/f"{number:02}.json").write_text(json.dumps(body, separators=(",", ":"))+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for number, look in LOOKS.items():
        make(number, look)
