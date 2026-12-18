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
                           (.06, .172*span, .13, 0), (.21, .182*span, .134, 0)],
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


# Each look: (head design, cloth, rib/trim, blouse/top, trousers, shoes, metal),
# then what is built on it, the hair's grey, and the body's numbers.
LOOKS = {
    24: dict(outfit=(12, "6d7f9c", "56667f", "efe6d6", "5e5a54", "4a3428", "c9a96a"),
             hair="b9b6b0", body=dict(hips=1.12, span=.9, leg=.95, lean=4, clearance=.03),
             build=("cardigan", "readers", "handbag")),
}


def make(number, look):
    head = look["outfit"][0]
    body = json.loads((PEOPLE/f"{head:02}.json").read_text(encoding="utf-8"))
    body.update(look["body"])
    for level in ("near", "far"):
        s = Cloth(body[level], level == "far")
        grey(s, look["hair"])
        o = look["outfit"]
        if "cardigan" in look["build"]:
            cardigan(s, body, o)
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
