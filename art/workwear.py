"""Workwear for the street: designs 30 to 45 in mods/base/models/people/.

Run with plain Python from art/: python3 workwear.py  (or from repo root: python3 art/workwear.py)
Each design keeps an existing role-5 head, neck and hands (branches_tailor.Cloth),
recolours hair via role 5, and cuts the work outfit in each joint's local metres, +Z forward.
"""
import json
import sys
from pathlib import Path

ART_DIR = Path(__file__).resolve().parent
if str(ART_DIR) not in sys.path:
    sys.path.insert(0, str(ART_DIR))

from branches_tailor import Cloth, trousers, tint
from branches_daywear import panel, handbag
from older_folk import (
    FRONT,
    front_z,
    body_rings,
    sleeves,
    stand_collar,
    work_shirt,
    braces,
    vest,
    readers,
    recolour,
    grey as recolour_hair,
)

BASE = ART_DIR.parent / "mods/base"
PEOPLE = BASE / "models/people"


def skin_of(s):
    """Return the head's main skin hex colour (role 1, shade 1)."""
    for row in s.data["colors"]:
        if row[1:] == [1, 1]:
            return row[0]
    for row in s.data["colors"]:
        if row[1] == 1:
            return row[0]
    return "d4a37f"


def short_sleeves(s, b, cloth, trim=None, collar=None):
    """Short work sleeves (scrubs, polos, tees): cloth to mid-bicep, bare skin to wrist."""
    span = b["span"]
    skin = skin_of(s)
    hem = trim or tint(cloth, 0.88)
    for side, k in (("_l", 1), ("_r", -1)):
        s.part("collar" + side).rings(
            [(-.067, .114, .080, 0), (.028, .106, .076, 0), (.040, .072, .056, 0)],
            collar or cloth, 9, k * .068 * span,
        )
        s.part("upper" + side).rings(
            [(-.354, .054, .060, 0), (-.205, .064, .072, 0),
             (-.204, .076, .084, 0), (-.182, .077, .085, 0),
             (-.040, .084, .090, 0), (.037, .064, .072, 0)],
            [skin, cloth, hem, cloth, cloth],
        )
        s.part("fore" + side).rings(
            [(-.264, .038, .043, 0), (-.160, .047, .052, 0),
             (-.055, .060, .062, 0), (.040, .056, .058, 0)],
            skin,
        )


def work_trousers(s, b, pants, shoe, sole="1f1c1a", width=1.02, ankle=.082, shoe_style="boot", trim=None):
    """Work trousers and footwear (clogs, sneakers, boots, flats) without a dress-shoe buckle."""
    leg = b["leg"]
    for side in ("_l", "_r"):
        s.part("thigh" + side).rings(
            [(-.471 * leg, .074 * width, .090 * width, 0),
             (-.255 * leg, .083 * width, .094 * width, 0),
             (-.064, .092 * width, .107 * width, 0),
             (.053, .087 * width, .093 * width, 0)],
            pants,
        )
        s.part("shin" + side).rings(
            [(-.389 * leg, ankle, .096 * width, .006),
             (-.354 * leg, ankle - .001, .090 * width, 0),
             (-.116 * leg, .077 * width, .091 * width, 0),
             (.047, .070 * width, .075 * width, 0)],
            [tint(pants, 0.88), pants, pants],
        )
        if shoe_style == "clog":
            # Rounded supportive hospital clog with thick slip-resistant sole.
            s.part("shoe" + side).rings(
                [(-.080, .068, .134, .050), (-.050, .070, .138, .052),
                 (-.010, .068, .126, .048), (.024, .063, .088, .012),
                 (.066, .052, .066, 0)],
                [sole, shoe, shoe, tint(shoe, 0.85)],
            )
        elif shoe_style == "sneaker":
            # Athletic sneaker with bright/contrasting midsole and toe cap.
            mid = trim or "e8e5dc"
            s.part("shoe" + side).rings(
                [(-.080, .065, .134, .051), (-.056, .067, .137, .052),
                 (-.016, .066, .126, .049), (.020, .061, .086, .012),
                 (.068, .052, .065, 0)],
                [mid, shoe, shoe, mid],
            )
        elif shoe_style == "flat":
            # Low office flat with thin sole and slight skin/sock top.
            s.part("shoe" + side).rings(
                [(-.080, .058, .126, .048), (-.064, .060, .128, .049),
                 (-.028, .058, .114, .042), (.012, .052, .078, .008),
                 (.064, .048, .060, 0)],
                [sole, shoe, shoe, trim or tint(shoe, 0.85)],
            )
        else:
            # Rugged steel-toe / leather work boot with thick lugged sole.
            s.part("shoe" + side).rings(
                [(-.080, .068, .138, .052), (-.052, .070, .141, .054),
                 (-.008, .068, .130, .050), (.030, .064, .092, .014),
                 (.072, .056, .070, 0)],
                [sole, shoe, shoe, tint(shoe, 0.85)],
            )


def lanyard(s, strap, clip="b8c0c7", badge="f0ece0", edge="2a3440"):
    """Breakaway ID lanyard looping smoothly over the chest with a blank ID badge.
    Segmented at chest ring heights so it rides cleanly over every bust size.
    """
    s.part("chest")
    pts = [(.046, .295), (.042, .276), (.034, .205), (.022, .130), (.009, .065)]
    w = .008
    for k in (-1, 1):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            z0 = front_z(y0, .011)
            z1 = front_z(y1, .011)
            panel(s, k, strap, (x0, y0, z0), (x1, y1, z1),
                  (x1 + w, y1, z1 - .002), (x0 + w, y0, z0 - .002))
    # Badge clip + blank white vertical ID card hanging below the V (y = -.005..+.062).
    z_top = front_z(.062, .013)
    z_bot = front_z(-.005, .013)
    s.cut(clip, (-.010, .058, z_top + .002), (.010, .058, z_top + .002),
          (.010, .072, z_top + .002), (-.010, .072, z_top + .002))
    # Dark badge holder rim + blank light ID card face (no logo or text).
    s.cut(edge, (-.028, -.008, z_bot), (.028, -.008, z_bot),
          (.028, .058, z_top), (-.028, .058, z_top))
    s.cut(badge, (-.023, -.002, z_bot + .002), (.023, -.002, z_bot + .002),
          (.023, .052, z_top + .002), (-.023, .052, z_top + .002))


def scrub_top(s, b, o):
    """Loose hospital scrub tunic with V-neck collar trim, chest & hip pockets, short sleeves."""
    _, cloth, trim, _, pants, _, _ = o
    skin = skin_of(s)
    body_rings(s, b, cloth, trim, pants, waist_from=-.072)
    # V-neck opening showing skin at the collar, edged in tonal V-neck piping.
    s.part("chest")
    for k in (-1, 1):
        panel(s, k, skin, (0, .205, front_z(.205, .007)), (0, .276, front_z(.276, .007)),
              (.044, .276, front_z(.276, .006) - .004))
        panel(s, k, skin, (0, .276, front_z(.276, .007)), (0, .310, .086),
              (.060, .308, .092), (.044, .276, front_z(.276, .006) - .004))
        panel(s, k, trim, (0, .196, front_z(.196, .008)), (0, .208, front_z(.208, .008)),
              (.054, .276, front_z(.276, .008) - .005), (.044, .276, front_z(.276, .008) - .004))
        panel(s, k, trim, (.044, .276, front_z(.276, .008) - .004),
              (.054, .276, front_z(.276, .008) - .005),
              (.068, .308, .092), (.058, .308, .092))
    # Left-chest scrub pocket (readable at close range) + two lower hip pockets on waist.
    if not s.far:
        s.cut(trim, (.062, .125, front_z(.125, .008) - .006),
              (.122, .125, front_z(.125, .008) - .018),
              (.122, .185, front_z(.185, .008) - .018),
              (.062, .185, front_z(.185, .008) - .006))
        s.part("waist")
        hip = b["hips"]
        for k in (-1, 1):
            panel(s, k, trim, (.065, -.055, .156), (.065, .025, .148),
                  (.145 * hip, .025, .118), (.152 * hip, -.055, .124))
    short_sleeves(s, b, cloth, trim)


# Each look: (head design, cloth, trim, second, pants, shoe, metal)
LOOKS = {
    # 30, woman: hospital scrubs, teal top and trousers, clogs, a lanyard and badge.
    30: dict(
        outfit=(11, "2a7c7a", "1d5c5a", "", "2a7c7a", "26313a", "b8c0c7"),
        hair="2f211a",
        body=dict(hips=1.08, span=.92, leg=.98, lean=1, clearance=.03),
        build=("scrub_top", "lanyard"),
        trousers=dict(width=1.06, ankle=.086, shoe_style="clog", sole="191d21"),
        lanyard=dict(strap="1f2e3d", edge="1f2e3d"),
    ),
    # 31, man: hospital scrubs, navy, sneakers, a lanyard.
    31: dict(
        outfit=(6, "243954", "18283d", "", "243954", "cfd4da", "b8c0c7"),
        hair="35261e",
        body=dict(hips=1.02, span=1.06, leg=.98, lean=2, clearance=.036),
        build=("scrub_top", "lanyard"),
        trousers=dict(width=1.05, ankle=.086, shoe_style="sneaker", trim="eceae2"),
        lanyard=dict(strap="2b7d7c", edge="18283d"),
    ),
}


def make(number, look):
    head = look["outfit"][0]
    body = json.loads((PEOPLE / f"{head:02}.json").read_text(encoding="utf-8"))
    body.update(look["body"])
    for level in ("near", "far"):
        s = Cloth(body[level], level == "far")
        recolour_hair(s, look["hair"])
        o = look["outfit"]
        bld = look["build"]
        if "scrub_top" in bld:
            scrub_top(s, body, o)
        if "lanyard" in bld:
            lanyard(s, **look.get("lanyard", {}))
        tr = look.get("trousers")
        if tr is not None:
            work_trousers(s, body, o[4], o[5], **tr)
        else:
            trousers(s, body, o)
        assert set(s.data["parts"]) == set(body[level]["parts"]), (
            set(body[level]["parts"]) ^ set(s.data["parts"])
        )
        print(number, level, sum(len(t) // 4 for p, t in s.data["parts"].values()), "triangles")
        body[level] = s.data
    (PEOPLE / f"{number:02}.json").write_bytes(
        (json.dumps(body, separators=(",", ":")) + "\n").encode("utf-8")
    )


if __name__ == "__main__":
    for number, look in LOOKS.items():
        make(number, look)
