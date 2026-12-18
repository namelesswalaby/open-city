"""Workwear for the street: designs 30 to 45 in mods/base/models/people/.

Run with plain Python from art/: python3 workwear.py  (or from repo root: python3 art/workwear.py)
Each design keeps an existing role-5 head, neck and hands (branches_tailor.Cloth),
recolours hair via role 5, and cuts the work outfit in each joint's local metres, +Z forward.
"""
import json
import sys
from math import sin, cos, pi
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


def polo_top(s, b, o, tucked=True):
    """Short-sleeved work polo shirt with fold-down collar and short button placket."""
    _, cloth, trim, _, pants, _, metal = o
    hip, span = b["hips"], b["span"]
    if tucked:
        s.part("hips").rings(
            [(-.055, .162 * hip, .116, 0), (.040, .180 * hip, .127, -.004),
             (.125, .170 * hip, .121, 0)],
            pants, 12,
        )
        s.part("waist").rings(
            [(-.048, .184 * hip, .130, 0), (-.018, .184 * hip, .130, 0),
             (-.006, .182 * hip, .131, 0), (.060, max(.172 * span, .185 * hip), .132, 0),
             (.210, .182 * span, .135, 0)],
            ["22201e", "22201e", cloth, cloth], 12,
        )
    else:
        body_rings(s, b, cloth, trim, pants, waist_from=-.065)
    s.part("chest").rings(
        [(-.035, .178 * span, .133, .003), (.060, .190 * span, .143, .006),
         (.130, .198 * span, .149, .008), (.205, .205 * span, .139, 0),
         (.276, .214 * span, .125, 0), (.296, .175 * span, .103, 0),
         (.310, .080, .074, 0)],
        cloth, 14,
    )
    # Fold-down polo collar & short 2-button placket.
    s.part("chest")
    s.rings([(.298, .088, .082, .003), (.322, .082, .076, .004)], trim, 10)
    for k in (-1, 1):
        panel(s, k, trim, (.0, .292, .114), (.068, .316, .086),
              (.062, .298, .108), (.020, .282, .124))
    if not s.far:
        for (y0, y1) in ((.155, .205), (.205, .276)):
            s.cut(trim, (-.010, y0, front_z(y0, .007)), (.010, y0, front_z(y0, .007)),
                  (.010, y1, front_z(y1, .007)), (-.010, y1, front_z(y1, .007)))
        for y in (.175, .235):
            s.disc(0, y, front_z(y, .009), .006, metal)
    short_sleeves(s, b, cloth, trim)


def name_badge(s, edge="202328", face="f0ece0", lift=.011, x0=.062):
    """Blank rectangular employee name badge on the left chest (zero text or logo)."""
    s.part("chest")
    y0, y1 = .168, .202
    x1 = x0 + .062
    z0, z1 = front_z(y0, lift), front_z(y1, lift)
    # Slight follow along chest curvature.
    o0 = .005 if x0 >= .05 else .002
    o1 = o0 + .012
    s.cut(edge, (x0, y0, z0 - o0), (x1, y0, z0 - o1),
          (x1, y1, z1 - o1), (x0, y1, z1 - o0))
    s.cut(face, (x0 + .004, y0 + .004, z0 - o0 + .002), (x1 - .004, y0 + .004, z0 - o1 + .002),
          (x1 - .004, y1 - .004, z1 - o1 + .002), (x0 + .004, y1 - .004, z1 - o0 + .002))


def half_shell(s, profiles, colour, n_arc=8, a0=-0.62 * pi, a1=0.62 * pi):
    """Build a front-wrap curved cloth shell (e.g., waist apron skirt) across angles a0..a1."""
    if s.far:
        n_arc = max(4, n_arc // 2)
    rows = []
    for (y, w, d, f) in profiles:
        row = []
        for i in range(n_arc + 1):
            a = a0 + (a1 - a0) * i / n_arc
            row.append(s.point(w * sin(a), y, f + d * cos(a)))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(n_arc):
            s.face(colour, r0[i], r1[i], r1[i + 1], r0[i + 1])


def waist_apron(s, b, cloth="191c20", trim="383e47"):
    """Server / fast-food waist apron with snug tie band and mid-thigh front skirt."""
    hip = b["hips"]
    # Snug waist tie band wrapping around waist + narrow front transition into hips.
    s.part("waist")
    s.rings([(-.024, .186 * hip, .135, .001), (.022, .185 * hip, .134, .001)], trim, 12)
    half_shell(s, [(-.052, .188 * hip, .138, .004), (-.018, .188 * hip, .137, .003)],
               cloth, n_arc=8, a0=-0.42 * pi, a1=0.42 * pi)
    # Front apron skirt attached to hips down to upper-mid thigh, hugging hip silhouette.
    s.part("hips")
    half_shell(s, [(-.170, .164 * hip, .126, .006), (-.055, .172 * hip, .128, .005),
                   (.040, .186 * hip, .136, .002), (.126, .178 * hip, .130, .004)],
               cloth, n_arc=8, a0=-0.42 * pi, a1=0.42 * pi)
    # Subtle contrasting hem & front order-pad pocket so the apron reads against dark pants.
    half_shell(s, [(-.174, .166 * hip, .128, .007), (-.154, .166 * hip, .128, .007)],
               trim, n_arc=8, a0=-0.42 * pi, a1=0.42 * pi)
    if not s.far:
        half_shell(s, [(-.095, .172 * hip, .133, .009), (.015, .184 * hip, .140, .006)],
                   trim, n_arc=6, a0=-0.30 * pi, a1=0.30 * pi)


def bib_apron(s, b, cloth="26573b", trim="1b3f2b"):
    """Full grocery/retail bib apron: tie band, thigh-clear skirt, segmented chest bib & neck straps."""
    hip, span = b["hips"], b["span"]
    # Snug waist tie band wrapping smoothly round waist + upper-waist bib bridge.
    s.part("waist")
    s.rings([(-.055, .206 * hip, .150, -.004), (-.018, .200 * hip, .145, -.003),
             (.022, .192 * hip, .139, -.001)], [cloth, trim], 12)
    half_shell(s, [(.016, .186 * hip, .140, .004), (.065, max(.172 * span, .182 * hip), .138, .005),
                   (.212, .182 * span, .140, .006)],
               cloth, n_arc=6, a0=-0.36 * pi, a1=0.36 * pi)
    # Front apron skirt on hips: sits proud over hips and ends above swinging thighs (zero thigh clip).
    s.part("hips")
    half_shell(s, [(-.088, .172 * hip, .144, .010), (.025, .188 * hip, .146, .006),
                   (.126, .184 * hip, .140, .004)],
               cloth, n_arc=8, a0=-0.36 * pi, a1=0.36 * pi)
    half_shell(s, [(-.092, .174 * hip, .146, .011), (-.074, .174 * hip, .146, .011)],
               trim, n_arc=8, a0=-0.36 * pi, a1=0.36 * pi)
    if not s.far:
        half_shell(s, [(-.055, .176 * hip, .149, .012), (.045, .188 * hip, .150, .008)],
                   trim, n_arc=6, a0=-0.28 * pi, a1=0.28 * pi)
    # Segmented chest bib following bust rings (y = -.035, .060, .130, .205, .248).
    s.part("chest")
    bib_ys = [(-.035, .128 * span), (.060, .134 * span), (.130, .134 * span),
              (.205, .120 * span), (.248, .106 * span)]
    for k in (-1, 1):
        for (y0, w0), (y1, w1) in zip(bib_ys, bib_ys[1:]):
            z0, z1 = front_z(y0, .012), front_z(y1, .012)
            m0, m1 = w0 * 0.55, w1 * 0.55
            panel(s, k, cloth, (0, y0, z0), (0, y1, z1),
                  (m1, y1, z1 - .005), (m0, y0, z0 - .005))
            panel(s, k, cloth, (m0, y0, z0 - .005), (m1, y1, z1 - .005),
                  (w1, y1, z1 - .022), (w0, y0, z0 - .022))
        # Neck loop strap rising from top bib corners round the collar.
        z_b = front_z(.245, .013) - .012
        z_t = front_z(.296, .012) - .006
        panel(s, k, trim, (.078 * span, .245, z_b), (.060, .302, z_t),
              (.078, .302, z_t - .005), (.098 * span, .245, z_b - .006))
    # Top hem trim bar across bib top.
    z_top = front_z(.248, .013)
    for k in (-1, 1):
        panel(s, k, trim, (0, .236, z_top), (0, .250, z_top),
              (.106 * span, .250, z_top - .021), (.108 * span, .236, z_top - .021))


def visor(s, cloth, trim=None):
    """Open-top fast-food visor on the head (keeps hair bun / crown visible above)."""
    band = trim or tint(cloth, 0.78)
    s.part("head")
    # Headband ring round forehead/temples (open top).
    n = 6 if s.far else 12
    r0 = [s.point(.114 * sin(i * 2 * pi / n), .154, .008 + .122 * cos(i * 2 * pi / n)) for i in range(n)]
    r1 = [s.point(.113 * sin(i * 2 * pi / n), .192, .008 + .121 * cos(i * 2 * pi / n)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        s.face(cloth, r0[i], r1[i], r1[j], r0[j])
    # Solid curved brim projecting cleanly forward (+Z).
    b_in = [(-.088, .154, .112), (-.050, .156, .128), (.0, .157, .132),
            (.050, .156, .128), (.088, .154, .112)]
    b_out = [(-.084, .144, .172), (-.046, .146, .192), (.0, .147, .198),
             (.046, .146, .192), (.084, .144, .172)]
    t = .012
    for i in range(len(b_in) - 1):
        p0, p1 = b_in[i], b_in[i + 1]
        q0, q1 = b_out[i], b_out[i + 1]
        # Top face, bottom face, front lip face.
        s.cut(cloth, (p0[0], p0[1] + t, p0[2]), (q0[0], q0[1] + t, q0[2]),
              (q1[0], q1[1] + t, q1[2]), (p1[0], p1[1] + t, p1[2]))
        s.cut(band, p0, p1, q1, q0)
        s.cut(band, q0, q1, (q1[0], q1[1] + t, q1[2]), (q0[0], q0[1] + t, q0[2]))


def baseball_cap(s, crown, brim=None, front=None):
    """Structured baseball / work cap with curved brim on the head."""
    br = brim or tint(crown, 0.85)
    s.part("head")
    s.rings([(.152, .122, .130, .006), (.204, .120, .128, .006),
             (.248, .100, .108, .004), (.276, .052, .058, .002)],
            [crown, crown, crown], 12)
    if front and not s.far:
        # Contrasting front mesh-cap / seed-cap panel.
        half_shell(s, [(.156, .124, .132, .007), (.206, .122, .130, .007),
                       (.248, .102, .110, .005)], front, n_arc=6, a0=-0.32 * pi, a1=0.32 * pi)
    # Solid curved cap bill projecting forward (+Z).
    b_in = [(-.088, .156, .110), (-.050, .158, .126), (.0, .159, .130),
            (.050, .158, .126), (.088, .156, .110)]
    b_out = [(-.082, .146, .174), (-.044, .148, .196), (.0, .149, .202),
             (.044, .148, .196), (.082, .146, .174)]
    t = .012
    for i in range(len(b_in) - 1):
        p0, p1 = b_in[i], b_in[i + 1]
        q0, q1 = b_out[i], b_out[i + 1]
        s.cut(br, (p0[0], p0[1] + t, p0[2]), (q0[0], q0[1] + t, q0[2]),
              (q1[0], q1[1] + t, q1[2]), (p1[0], p1[1] + t, p1[2]))
        s.cut(tint(br, 0.78), p0, p1, q1, q0)
        s.cut(tint(br, 0.78), q0, q1, (q1[0], q1[1] + t, q1[2]), (q0[0], q0[1] + t, q0[2]))


def belt_with_buckle(s, b, leather="3c281c", buckle="b8c0c7"):
    """Work leather belt and metal buckle round the waist."""
    hip = b["hips"]
    s.part("waist")
    s.rings([(-.042, .189 * hip, .134, 0), (-.004, .189 * hip, .134, 0)], leather, 12)
    s.band(-.023, .016, .028, .012, buckle, 0, .134)
    if not s.far:
        s.band(-.023, .010, .019, .012, leather, 0, .139)


def box_part(s, c, cx, cy, cz, wx, wy, wz):
    """Axis-aligned solid box on the current part (6 quads, outward normals)."""
    x0, x1 = cx - wx * 0.5, cx + wx * 0.5
    y0, y1 = cy - wy * 0.5, cy + wy * 0.5
    z0, z1 = cz - wz * 0.5, cz + wz * 0.5
    p = [
        s.point(x0, y0, z0), s.point(x1, y0, z0), s.point(x1, y1, z0), s.point(x0, y1, z0),
        s.point(x0, y0, z1), s.point(x1, y0, z1), s.point(x1, y1, z1), s.point(x0, y1, z1),
    ]
    s.face(c, p[4], p[5], p[6], p[7])  # +Z front
    s.face(c, p[1], p[0], p[3], p[2])  # -Z back
    s.face(c, p[0], p[4], p[7], p[3])  # -X right
    s.face(c, p[5], p[1], p[2], p[6])  # +X left
    s.face(c, p[3], p[7], p[6], p[2])  # +Y top
    s.face(c, p[0], p[1], p[5], p[4])  # -Y bottom


def tape_gun_belt(s, b, leather="3c281c", buckle="b8c0c7", frame="b83828", tape="d9c598"):
    """Leather work belt with a holstered packing tape gun on the front-right hip."""
    belt_with_buckle(s, b, leather=leather, buckle=buckle)
    hip = b["hips"]
    s.part("hips")
    hx = -.178 * hip
    hz = .068
    # Dark canvas belt holster pocket on front-right hip.
    box_part(s, "2a2c30", hx, .045, hz, .056, .115, .072)
    # Packing tape roll (chunky octagonal wheel, visible proud of holster).
    box_part(s, tape, hx - .018, .038, hz + .030, .052, .086, .086)
    box_part(s, "7a5a38", hx - .020, .038, hz + .030, .056, .036, .036)  # cardboard core
    # Red steel tape-gun dispenser body & pistol grip sticking cleanly upward/forward.
    box_part(s, frame, hx - .016, .092, hz + .018, .048, .048, .110)
    box_part(s, "23262b", hx - .016, .128, hz - .015, .036, .076, .036)  # rubber handle


def hairnet(s, cloth="a8cde0", band="7ba6c0"):
    """Pleated food-plant bouffant hairnet enclosing the crown and bun cleanly."""
    s.part("head")
    # Elastic headband rim + puffed pleated bouffant crown (fully encloses head 12's bun).
    s.rings(
        [(.148, .122, .130, .002), (.172, .130, .142, -.006),
         (.216, .138, .156, -.018), (.262, .130, .152, -.026),
         (.302, .100, .118, -.026), (.326, .052, .062, -.024)],
        [band, cloth, tint(cloth, 0.94), cloth, tint(cloth, 0.94)], 12,
    )


def safety_glasses(s, frame="3e4a56", lens="c2dce8"):
    """Wrap-around industrial safety glasses with brow bar, clear-tinted lenses & side shields."""
    s.part("head")
    for k in (-1, 1):
        def bar(*pts):
            p = [(x * k, y, z) for x, y, z in pts]
            s.cut(frame, *(p if k > 0 else p[::-1]))
        def pane(*pts):
            p = [(x * k, y, z) for x, y, z in pts]
            s.cut(lens, *(p if k > 0 else p[::-1]))
        # Protective lens shield in front of each eye.
        pane((.012, .128, .138), (.082, .131, .112), (.080, .086, .114), (.014, .085, .139))
        # Thick upper brow bar + wrap-around temple side shield back to ear.
        bar((.010, .135, .139), (.086, .137, .111), (.085, .126, .112), (.010, .126, .139))
        bar((.082, .134, .111), (.086, .134, .108), (.098, .122, .012), (.096, .102, .014))
        bar((.082, .134, .111), (.086, .100, .108), (.096, .102, .014), (.096, .122, .012))
    # Nose bridge.
    s.cut(frame, (-.014, .122, .141), (-.014, .133, .141), (.014, .133, .141), (.014, .122, .141))


def food_coat(s, b, o):
    """White food-plant work coat buttoned to the collar, long sleeves with knit cuffs."""
    _, cloth, trim, under, pants, _, metal = o
    hip, span = b["hips"], b["span"]
    # Coat hem wraps hips cleanly down over top of dark thighs so trousers never poke through.
    s.part("hips").rings(
        [(-.090, .186 * hip, .140, -.004), (-.070, .188 * hip, .142, -.004),
         (.040, .192 * hip, .142, -.004), (.125, .180 * hip, .134, 0)],
        [trim, cloth, cloth], 12,
    )
    s.part("waist").rings(
        [(-.052, .198 * hip, .146, -.004), (.060, max(.176 * span, .190 * hip), .138, 0),
         (.210, .186 * span, .138, 0)],
        cloth, 12,
    )
    s.part("chest").rings(
        [(-.035, .180 * span, .135, .003), (.060, .192 * span, .145, .006),
         (.130, .200 * span, .151, .008), (.205, .207 * span, .141, 0),
         (.276, .216 * span, .127, 0), (.296, .177 * span, .105, 0),
         (.310, .080, .074, 0)],
        cloth, 14,
    )
    # Notched food-coat collar over a small V of pale undershirt, plus snap placket.
    s.part("chest")
    for k in (-1, 1):
        panel(s, k, under, (0, .235, front_z(.235, .007)), (0, .308, .088),
              (.052, .306, .096), (.034, .270, front_z(.270, .007) - .004))
        panel(s, k, trim, (.018, .258, front_z(.258, .009)), (.062, .314, .088),
              (.088, .282, .112), (.040, .236, front_z(.236, .009) - .005))
    if not s.far:
        # Segmented front snap placket riding smoothly across bust rings.
        for (y0, y1) in ((-.035, .060), (.060, .130), (.130, .205), (.205, .240)):
            s.cut(trim, (-.008, y0, front_z(y0, .008)), (.008, y0, front_z(y0, .008)),
                  (.008, y1, front_z(y1, .008)), (-.008, y1, front_z(y1, .008)))
        for y in (.010, .095, .175, .230):
            s.disc(0, y, front_z(y, .010), .006, metal)
        # Left chest coat pocket.
        s.cut(trim, (.060, .130, front_z(.130, .008) - .006),
              (.118, .130, front_z(.130, .008) - .017),
              (.118, .185, front_z(.185, .008) - .017),
              (.060, .185, front_z(.185, .008) - .006))
    sleeves(s, b, cloth, trim)


def rolled_sleeves(s, b, cloth, trim=None, collar=None):
    """Work sleeves rolled up just below the elbow: cloth upper arm, thick cuff roll, bare forearm."""
    span = b["span"]
    skin = skin_of(s)
    cuff = trim or tint(cloth, 0.86)
    for side, k in (("_l", 1), ("_r", -1)):
        s.part("collar" + side).rings(
            [(-.067, .114, .080, 0), (.028, .106, .076, 0), (.040, .072, .056, 0)],
            collar or cloth, 9, k * .068 * span,
        )
        s.part("upper" + side).rings(
            [(-.354, .062, .068, 0), (-.200, .070, .078, 0),
             (-.040, .084, .090, 0), (.037, .064, .072, 0)],
            cloth,
        )
        s.part("fore" + side).rings(
            [(-.264, .038, .043, 0), (-.165, .048, .053, 0),
             (-.078, .058, .060, 0), (-.074, .071, .073, 0),
             (-.022, .072, .074, 0), (-.016, .064, .066, 0),
             (.040, .060, .062, 0)],
            [skin, skin, cuff, cuff, cloth, cloth],
        )


def work_shirt_rolled(s, b, o):
    """Button-front factory work shirt with twin chest pockets and rolled-up sleeves."""
    _, cloth, trim, _, pants, _, metal = o
    hip, span = b["hips"], b["span"]
    s.part("hips").rings(
        [(-.055, .162 * hip, .116, 0), (.040, .180 * hip, .127, -.004),
         (.125, .170 * hip, .121, 0)],
        pants, 12,
    )
    s.part("waist").rings(
        [(-.045, .182 * hip, .128, 0), (-.020, .182 * hip, .128, 0),
         (-.008, .180 * hip, .129, 0), (.060, .172 * span, .130, 0),
         (.210, .182 * span, .135, 0)],
        ["2a2420", "2a2420", cloth, cloth], 12,
    )
    s.part("chest").rings(
        [(-.035, .178 * span, .133, .003), (.060, .190 * span, .143, .006),
         (.130, .198 * span, .149, .008), (.205, .205 * span, .139, 0),
         (.276, .214 * span, .125, 0), (.296, .175 * span, .103, 0),
         (.310, .080, .074, 0)],
        cloth, 14,
    )
    s.part("chest")
    for k in (-1, 1):
        panel(s, k, trim, (.0, .292, .112), (.070, .318, .084),
              (.062, .300, .104), (.020, .282, .122))
    if not s.far:
        for (y0, y1) in ((-.030, .060), (.060, .130), (.130, .205), (.205, .280)):
            s.cut(trim, (-.007, y0, front_z(y0, .007)), (.007, y0, front_z(y0, .007)),
                  (.007, y1, front_z(y1, .007)), (-.007, y1, front_z(y1, .007)))
        for y in (.00, .07, .14, .21):
            s.disc(0, y, front_z(y, .009), .006, metal)
        for k in (-1, 1):
            panel(s, k, trim, (.060, .145, front_z(.145, .008) - .006),
                  (.060, .198, front_z(.198, .008) - .006),
                  (.122, .198, front_z(.198, .008) - .018),
                  (.122, .145, front_z(.145, .008) - .018))
    rolled_sleeves(s, b, cloth, trim)


def ear_defenders(s, cup="dfb424", pad="22252a", band="2c3036"):
    """Industrial ear defenders resting round the neck (yellow cups & black headband)."""
    s.part("chest")
    # Headband collar arc running cleanly round the back/sides of the neck.
    s.rings([(.284, .106, .096, -.002), (.308, .102, .092, -.002)], band, 10)
    # Twin chunky safety-yellow ear cups resting on upper front chest/collarbones.
    for k in (-1, 1):
        box_part(s, cup, .096 * k, .248, .130, .048, .086, .064)
        box_part(s, pad, .074 * k, .248, .128, .016, .076, .054)


def hivis_vest(s, b, o):
    """ANSI high-visibility safety vest with silver reflective bands over a short-sleeve tee."""
    _, vest_c, tee_c, refl, pants, _, _ = o
    hip, span = b["hips"], b["span"]
    bind = "262a2e"
    s.part("hips").rings(
        [(-.055, .162 * hip, .116, 0), (.040, .180 * hip, .127, -.004),
         (.125, .170 * hip, .121, 0)],
        pants, 12,
    )
    # Waist wrapped cleanly in hi-vis lime with a crisp 360-degree silver reflective band.
    s.part("waist").rings(
        [(-.065, .206 * hip, .150, -.004), (-.050, .204 * hip, .148, -.004),
         (-.005, .196 * hip, .142, -.002), (.035, .194 * hip, .141, -.002),
         (.095, .186 * span, .138, 0), (.210, .190 * span, .140, 0)],
        [bind, vest_c, refl, vest_c, vest_c], 12,
    )
    # Chest wrapped in hi-vis lime with a second reflective band and V-neck tee inset.
    s.part("chest").rings(
        [(-.035, .186 * span, .139, .003), (.030, .194 * span, .145, .005),
         (.070, .198 * span, .149, .007), (.130, .204 * span, .154, .008),
         (.205, .210 * span, .144, 0), (.276, .218 * span, .129, 0),
         (.296, .177 * span, .105, 0), (.310, .080, .074, 0)],
        [vest_c, refl, vest_c, vest_c, vest_c, tee_c, tee_c], 14,
    )
    # Front V-neck tee triangle + black center zip + twin vertical silver shoulder stripes.
    s.part("chest")
    for k in (-1, 1):
        panel(s, k, tee_c, (0, .145, front_z(.145, .010)), (0, .276, front_z(.276, .010)),
              (.068, .276, front_z(.276, .009) - .007))
        panel(s, k, tee_c, (0, .276, front_z(.276, .010)), (0, .310, .086),
              (.076, .308, .094), (.068, .276, front_z(.276, .009) - .007))
        panel(s, k, bind, (0, .135, front_z(.135, .011)), (0, .148, front_z(.148, .011)),
              (.076, .276, front_z(.276, .011) - .008), (.066, .276, front_z(.276, .011) - .007))
        # Vertical silver reflective stripes front and back over shoulders.
        for (y0, y1) in ((.070, .130), (.130, .205), (.205, .276)):
            z0, z1 = front_z(y0, .011), front_z(y1, .011)
            panel(s, k, refl, (.086, y0, z0 - .008), (.086, y1, z1 - .008),
                  (.122, y1, z1 - .017), (.122, y0, z0 - .017))
            panel(s, k, refl, (.122, y0, -z0 + .018), (.122, y1, -z1 + .018),
                  (.086, y1, -z1 + .010), (.086, y0, -z0 + .010))
    if not s.far:
        for (y0, y1) in ((-.035, .060), (.060, .140)):
            s.cut(bind, (-.006, y0, front_z(y0, .011)), (.006, y0, front_z(y0, .011)),
                  (.006, y1, front_z(y1, .011)), (-.006, y1, front_z(y1, .011)))
    short_sleeves(s, b, tee_c, tint(tee_c, 0.85), collar=tee_c)


def hard_hat(s, shell="ebbf24", ridge="f7d24a"):
    """Safety hard hat with domed shell, central crown ridge, rain rim and front brim."""
    s.part("head")
    # Rim + domed shell enclosing head 06 cleanly.
    s.rings(
        [(.160, .138, .148, .006), (.174, .138, .148, .006),
         (.180, .128, .138, .004), (.236, .122, .132, .002),
         (.280, .092, .102, 0), (.304, .042, .048, 0)],
        [tint(shell, 0.86), shell, shell, shell, shell], 12,
    )
    # Front hard-hat peak bill projecting forward (+Z).
    b_in = [(-.098, .162, .124), (-.054, .164, .142), (.0, .165, .146),
            (.054, .164, .142), (.098, .162, .124)]
    b_out = [(-.086, .155, .178), (-.048, .157, .198), (.0, .158, .204),
             (.048, .157, .198), (.086, .155, .178)]
    t = .014
    for i in range(len(b_in) - 1):
        p0, p1 = b_in[i], b_in[i + 1]
        q0, q1 = b_out[i], b_out[i + 1]
        s.cut(shell, (p0[0], p0[1] + t, p0[2]), (q0[0], q0[1] + t, q0[2]),
              (q1[0], q1[1] + t, q1[2]), (p1[0], p1[1] + t, p1[2]))
        s.cut(tint(shell, 0.80), p0, p1, q1, q0)
        s.cut(tint(shell, 0.80), q0, q1, (q1[0], q1[1] + t, q1[2]), (q0[0], q0[1] + t, q0[2]))
    # Top central stiffening rib along Z.
    box_part(s, ridge, 0.0, .298, .002, .036, .026, .140)


def coverall(s, b, o, rag="a8322c"):
    """One-piece mechanic's navy coverall with brass front zip, rolled sleeves & back-pocket shop rag."""
    _, cloth, trim, under, _, _, brass = o
    hip, span = b["hips"], b["span"]
    # Continuous navy coverall body across hips, waist and chest (sewn waist band, no belt).
    s.part("hips").rings(
        [(-.055, .168 * hip, .120, 0), (.040, .184 * hip, .130, -.004),
         (.125, .174 * hip, .124, 0)],
        cloth, 12,
    )
    # Back-right pocket + folded red shop rag hanging cleanly out behind the right hip (-X, -Z).
    box_part(s, trim, -.088 * hip, .015, -.126, .095, .090, .022)
    box_part(s, rag, -.092 * hip, -.045, -.144, .062, .148, .028)
    box_part(s, tint(rag, 0.78), -.074 * hip, -.062, -.150, .040, .120, .022)

    s.part("waist").rings(
        [(-.048, .186 * hip, .132, 0), (-.018, .188 * hip, .134, 0),
         (.012, .188 * hip, .134, 0), (.075, .176 * span, .132, 0),
         (.210, .184 * span, .136, 0)],
        [cloth, trim, cloth, cloth], 12,
    )
    if not s.far:
        # Brass zipper continuing down the waist.
        s.cut(brass, (-.005, -.035, .138), (.005, -.035, .138),
              (.005, .210, .141), (-.005, .210, .141))
    s.part("chest").rings(
        [(-.035, .180 * span, .134, .003), (.060, .192 * span, .144, .006),
         (.130, .200 * span, .150, .008), (.205, .207 * span, .140, 0),
         (.276, .216 * span, .126, 0), (.296, .177 * span, .104, 0),
         (.310, .080, .074, 0)],
        cloth, 14,
    )
    # Open mechanic's collar showing grey undershirt V + continuous brass front zip + chest pockets.
    s.part("chest")
    for k in (-1, 1):
        panel(s, k, under, (0, .225, front_z(.225, .007)), (0, .308, .088),
              (.052, .306, .096), (.036, .265, front_z(.265, .007) - .004))
        panel(s, k, trim, (.018, .258, front_z(.258, .009)), (.068, .318, .086),
              (.090, .286, .112), (.042, .236, front_z(.236, .009) - .005))
    for (y0, y1) in ((-.035, .060), (.060, .130), (.130, .205), (.205, .235)):
        s.cut(brass, (-.006, y0, front_z(y0, .009)), (.006, y0, front_z(y0, .009)),
              (.006, y1, front_z(y1, .009)), (-.006, y1, front_z(y1, .009)))
    if not s.far:
        for k in (-1, 1):
            panel(s, k, trim, (.060, .135, front_z(.135, .008) - .006),
                  (.060, .192, front_z(.192, .008) - .006),
                  (.122, .192, front_z(.192, .008) - .018),
                  (.122, .135, front_z(.135, .008) - .018))
        # Blank light stitched shop patch above left chest pocket (no text/logo).
        y0, y1 = .200, .224
        z0, z1 = front_z(y0, .010), front_z(y1, .010)
        s.cut("ebe6da", (.064, y0, z0 - .006), (.118, y0, z0 - .016),
              (.118, y1, z1 - .016), (.064, y1, z1 - .006))
    rolled_sleeves(s, b, cloth, trim)


def office_cardigan(s, b, o):
    """Tailored button-front office cardigan over a cream blouse, ribbed cuffs & wide hip hem."""
    _, cloth, rib, blouse, pants, _, metal = o
    body_rings(s, b, cloth, rib, pants, waist_from=-.068)
    # Segmented blouse V-front and cardigan rib trim so all 9 bust sizes deform cleanly.
    s.part("chest")
    v_pts = [(.060, .016), (.130, .028), (.205, .044), (.276, .054)]
    for k in (-1, 1):
        for (y0, w0), (y1, w1) in zip(v_pts, v_pts[1:]):
            z0, z1 = front_z(y0, .007), front_z(y1, .007)
            panel(s, k, blouse, (0, y0, z0), (0, y1, z1),
                  (w1, y1, z1 - .003), (w0, y0, z0 - .003))
            panel(s, k, rib, (w0, y0, z0 - .002), (w1, y1, z1 - .002),
                  (w1 + .016, y1, z1 - .006), (w0 + .016, y0, z0 - .006))
        panel(s, k, blouse, (0, .276, front_z(.276, .007)), (0, .310, .086),
              (.060, .308, .094), (.054, .276, front_z(.276, .006) - .003))
        panel(s, k, rib, (.014, -.035, front_z(-.035, .007)), (.016, .060, front_z(.060, .007)),
              (.032, .060, front_z(.060, .007) - .003), (.030, -.035, front_z(-.035, .007) - .003))
    if not s.far:
        for y in (-.010, .040, .090):
            s.disc(.022, y, front_z(y, .009), .006, metal)
    sleeves(s, b, cloth, rib)


def fleece_vest_scrubs(s, b, o, pat_c="dcd2e6", pat2_c="4c3658"):
    """Open charcoal fleece vest with stand collar over a patterned short-sleeve scrubs top."""
    _, vest_c, trim, scrub_c, pants, _, metal = o
    hip, span = b["hips"], b["span"]
    skin = skin_of(s)
    # Plain scrub trousers seat on hips.
    s.part("hips").rings(
        [(-.055, .162 * hip, .116, 0), (.040, .178 * hip, .126, -.004),
         (.125, .168 * hip, .120, 0)],
        pants, 12,
    )
    # Waist: wide patterned scrub hem peeking below vest (covers all 9 seat sizes cleanly) + fleece vest body.
    s.part("waist").rings(
        [(-.076, .220 * hip, .168, -.014), (-.058, .216 * hip, .164, -.012),
         (-.038, .208 * hip, .156, -.008), (-.022, .202 * hip, .150, -.005),
         (.060, max(.174 * span, .190 * hip), .136, -.002), (.210, .184 * span, .137, 0)],
        [scrub_c, pat_c, trim, vest_c, vest_c], 12,
    )
    # Open front strip of patterned scrubs continuing down waist between the vest halves.
    wy = [(-.022, .149), (.060, .141), (.210, .143)]
    for k in (-1, 1):
        for (y0, z0), (y1, z1) in zip(wy, wy[1:]):
            panel(s, k, scrub_c, (0, y0, z0), (0, y1, z1),
                  (.048, y1, z1 - .004), (.048, y0, z0 - .004))
            panel(s, k, trim, (.048, y0, z0 - .003), (.048, y1, z1 - .003),
                  (.064, y1, z1 - .007), (.064, y0, z0 - .007))
    if not s.far:
        # Pattern motif bands on exposed waist scrub front + side vest pocket welts.
        for (y0, y1, c) in ((.005, .026, pat_c), (.085, .106, pat2_c), (.145, .166, pat_c)):
            z = .144 if y0 < .06 else .143
            s.cut(c, (-.040, y0, z), (.040, y0, z), (.040, y1, z), (-.040, y1, z))
        for k in (-1, 1):
            panel(s, k, trim, (.092, -.005, .138), (.092, .065, .133),
                  (.110, .065, .128), (.110, -.005, .132))
    # Chest: fleece vest shell, segmented open patterned scrub front & stand-up fleece collar.
    s.part("chest").rings(
        [(-.035, .180 * span, .134, .003), (.060, .192 * span, .144, .006),
         (.130, .200 * span, .150, .008), (.205, .207 * span, .140, 0),
         (.276, .216 * span, .126, 0), (.296, .177 * span, .104, 0),
         (.310, .080, .074, 0)],
        [vest_c, vest_c, vest_c, vest_c, vest_c, scrub_c], 14,
    )
    # Open stand-up fleece collar wrapping the back and sides of the neck (leaves front V clear).
    s.part("chest")
    half_shell(s, [(.294, .094, .086, .002), (.336, .084, .078, .002)],
               trim, n_arc=8, a0=0.26 * pi, a1=1.74 * pi)
    # Segmented center scrub panel & zip edges across chest rings so all 9 bust sizes deform cleanly.
    cy = [(-.035, .048), (.060, .048), (.130, .048), (.205, .048), (.276, .054)]
    for k in (-1, 1):
        for (y0, w0), (y1, w1) in zip(cy, cy[1:]):
            z0, z1 = front_z(y0, .007), front_z(y1, .007)
            panel(s, k, scrub_c, (0, y0, z0), (0, y1, z1),
                  (w1, y1, z1 - .004), (w0, y0, z0 - .004))
            panel(s, k, trim, (w0, y0, z0 - .003), (w1, y1, z1 - .003),
                  (w1 + .016, y1, z1 - .007), (w0 + .016, y0, z0 - .007))
        # Scrub V-neck skin opening at upper chest/collar.
        panel(s, k, skin, (0, .220, front_z(.220, .009)), (0, .276, front_z(.276, .009)),
              (.038, .276, front_z(.276, .008) - .003))
        panel(s, k, skin, (0, .276, front_z(.276, .009)), (0, .310, .088),
              (.052, .308, .094), (.038, .276, front_z(.276, .008) - .003))
    if not s.far:
        # Geometric scrub print tiles on exposed chest front (inside each ring band for smooth bust morph).
        for (y0, y1, c) in ((.005, .032, pat_c), (.082, .108, pat2_c), (.152, .178, pat_c)):
            z0, z1 = front_z(y0, .009), front_z(y1, .009)
            for cx in (-.024, .024):
                s.cut(c, (cx - .014, y0, z0 - .002), (cx + .014, y0, z0 - .002),
                      (cx + .014, y1, z1 - .002), (cx - .014, y1, z1 - .002))
        # Metallic vest zipper teeth edges.
        for k in (-1, 1):
            for (y0, y1) in ((-.035, .060), (.060, .130), (.130, .205), (.205, .276)):
                z0, z1 = front_z(y0, .009), front_z(y1, .009)
                panel(s, k, metal, (.047, y0, z0 - .003), (.047, y1, z1 - .003),
                      (.052, y1, z1 - .004), (.052, y0, z0 - .004))
    # Short patterned scrub sleeves (woven contrast pattern bands on upper arm so pattern reads from all sides).
    for side, k in (("_l", 1), ("_r", -1)):
        s.part("collar" + side).rings(
            [(-.067, .114, .080, 0), (.028, .106, .076, 0), (.040, .072, .056, 0)],
            vest_c, 9, k * .068 * span,
        )
        s.part("upper" + side).rings(
            [(-.354, .054, .060, 0), (-.205, .064, .072, 0),
             (-.204, .076, .084, 0), (-.182, .077, .085, 0),
             (-.146, .080, .088, 0), (-.118, .082, .089, 0),
             (-.078, .083, .090, 0), (-.050, .084, .090, 0),
             (.037, .064, .072, 0)],
            [skin, scrub_c, pat_c, scrub_c, pat2_c, scrub_c, pat_c, scrub_c],
        )
        s.part("fore" + side).rings(
            [(-.264, .038, .043, 0), (-.160, .047, .052, 0),
             (-.055, .060, .062, 0), (.040, .056, .058, 0)],
            skin,
        )


def quilted_vest_tee(s, b, o):
    """Puffy horizontally quilted work vest over a heather long-sleeved tee."""
    _, vest_c, seam, tee_c, pants, _, metal = o
    hip, span = b["hips"], b["span"]
    # Jeans seat on hips.
    s.part("hips").rings(
        [(-.055, .162 * hip, .116, 0), (.040, .180 * hip, .127, -.004),
         (.125, .170 * hip, .121, 0)],
        pants, 12,
    )
    # Waist: puffy quilted vest baffles with pinched dark horizontal seam channels.
    s.part("waist").rings(
        [(-.072, .204 * hip, .148, -.004), (-.056, .208 * hip, .152, -.004),
         (-.016, .212 * hip, .156, -.003), (-.004, .200 * hip, .146, -.002),
         (.008, .209 * hip, .154, -.002), (.072, max(.188 * span, .200 * hip), .150, 0),
         (.084, max(.178 * span, .190 * hip), .140, 0), (.096, max(.188 * span, .200 * hip), .149, 0),
         (.164, .192 * span, .148, 0), (.176, .184 * span, .140, 0),
         (.210, .192 * span, .146, 0)],
        [seam, vest_c, vest_c, seam, vest_c, vest_c, seam, vest_c, vest_c, seam], 12,
    )
    # Chest: matching puffy quilted horizontal baffles up to the shoulders + stand-up collar.
    s.part("chest").rings(
        [(-.035, .190 * span, .145, .003), (.028, .204 * span, .155, .006),
         (.042, .194 * span, .146, .005), (.056, .206 * span, .157, .007),
         (.118, .212 * span, .162, .008), (.132, .202 * span, .153, .007),
         (.146, .214 * span, .159, .006), (.205, .218 * span, .151, .002),
         (.218, .210 * span, .142, 0), (.232, .218 * span, .144, 0),
         (.276, .220 * span, .132, 0), (.296, .180 * span, .108, 0),
         (.310, .082, .076, 0)],
        [vest_c, seam, vest_c, vest_c, seam, vest_c, vest_c, seam, vest_c, vest_c, vest_c, tee_c], 14,
    )
    # Stand-up quilted collar (open slightly at front throat to show crew tee).
    s.part("chest")
    half_shell(s, [(.296, .100, .092, .002), (.342, .092, .084, .002)],
               vest_c, n_arc=8, a0=0.22 * pi, a1=1.78 * pi)
    half_shell(s, [(.336, .093, .085, .002), (.344, .090, .082, .002)],
               seam, n_arc=8, a0=0.22 * pi, a1=1.78 * pi)
    # Front storm placket with brass snaps + small crew-neck tee V at throat.
    for k in (-1, 1):
        panel(s, k, tee_c, (0, .240, front_z(.240, .014)), (0, .310, .090),
              (.052, .308, .096), (.038, .276, front_z(.276, .013) - .004))
    for (y0, y1) in ((-.035, .060), (.060, .130), (.130, .205), (.205, .250)):
        s.cut(seam, (-.013, y0, front_z(y0, .015)), (.013, y0, front_z(y0, .015)),
              (.013, y1, front_z(y1, .015)), (-.013, y1, front_z(y1, .015)))
    if not s.far:
        for y in (.00, .08, .16, .23):
            s.disc(0, y, front_z(y, .017), .007, metal)
        # Front storm flap continuing on waist + slanted handwarmer pocket welts.
        s.part("waist")
        s.cut(seam, (-.013, -.058, .158), (.013, -.058, .158),
              (.013, .210, .151), (-.013, .210, .151))
        for k in (-1, 1):
            panel(s, k, seam, (.082, -.025, .154), (.118, .055, .138),
                  (.132, .050, .132), (.096, -.030, .148))
    # Long-sleeved heather tee arms emerging cleanly from the sleeveless vest shoulders.
    sleeves(s, b, tee_c, tint(tee_c, 0.85), collar=tee_c)


def teacher_sweater(s, b, o):
    """Warm knit crewneck sweater with ribbed hem/cuffs over a collared ivory blouse."""
    _, cloth, rib, blouse, pants, _, _ = o
    hip, span = b["hips"], b["span"]
    # Slacks seat on hips (kept compact beneath the wide sweater hem so all 9 seat sizes stay flush).
    s.part("hips").rings(
        [(-.055, .156 * hip, .110, 0), (.005, .158 * hip, .108, -.004),
         (.052, .142 * hip, .098, 0)],
        pants, 12,
    )
    # Wide hip-skimming knit sweater hem (clears all 9 seat sizes cleanly with zero trousers poke-through).
    s.part("waist").rings(
        [(-.086, .226 * hip, .172, -.012), (-.054, .222 * hip, .168, -.010),
         (.026, .208 * hip, .154, -.005), (.088, max(.178 * span, .192 * hip), .140, -.001),
         (.210, .184 * span, .137, 0)],
        [rib, cloth, cloth, cloth], 12,
    )
    # Knit sweater chest with subtle tonal yoke band + ribbed crew neckline.
    s.part("chest").rings(
        [(-.035, .180 * span, .134, .003), (.060, .192 * span, .144, .006),
         (.130, .200 * span, .150, .008), (.205, .207 * span, .140, 0),
         (.250, .212 * span, .132, 0), (.276, .216 * span, .126, 0),
         (.296, .177 * span, .104, 0), (.310, .080, .074, 0)],
        [cloth, cloth, cloth, cloth, tint(cloth, 0.92), cloth, rib], 14,
    )
    # Ribbed crewneck band & pointed ivory shirt collar peeking cleanly above the neckline.
    s.part("chest")
    s.rings([(.298, .088, .080, .003), (.316, .082, .074, .003)], rib, 10)
    s.rings([(.314, .080, .073, .003), (.330, .075, .068, .003)], blouse, 10)
    for k in (-1, 1):
        panel(s, k, blouse, (.006, .292, .114), (.064, .320, .082),
              (.058, .302, .106), (.026, .282, .124))
    sleeves(s, b, cloth, rib)


def tote_bag(s, canvas="ded5c2", trim="293a4d", book="8c3832"):
    """Teacher's canvas book tote bag carried in the left hand with twin webbing straps."""
    s.part("hand_l")
    cx = .058
    # Main canvas tote body + reinforced navy bottom gusset & top hem.
    box_part(s, trim, cx, -.402, 0.0, .106, .076, .280)
    box_part(s, canvas, cx, -.272, 0.0, .104, .190, .276)
    box_part(s, trim, cx, -.172, 0.0, .108, .024, .280)
    # Chunky textbook/binder peeking slightly out of the open top (no text/logo).
    box_part(s, book, cx, -.148, -.030, .042, .064, .165)
    box_part(s, "efeae0", cx + .004, -.150, -.030, .032, .056, .155)
    # Twin webbing straps angling cleanly from the tote rim straight into her left palm.
    for x_bot, x_top in ((cx - .044, .012), (cx + .044, .046)):
        for k in (-1, 1):
            s.cut(trim, (x_bot, -.170, .090 * k), (x_top, -.068, .028 * k),
                  (x_top, -.068, .008 * k), (x_bot, -.170, .066 * k))
        s.band(-.068, .009, .010, .030, trim, x=x_top)


def farm_overalls(s, b, o):
    """Long-sleeve flannel work shirt under indigo denim bib overalls with braces and brass clips."""
    _, shirt_c, trim, denim_hi, denim, _, brass = o
    hip, span = b["hips"], b["span"]
    # Denim seat on hips.
    s.part("hips").rings(
        [(-.055, .168 * hip, .120, 0), (.040, .184 * hip, .130, -.004),
         (.125, .174 * hip, .124, 0)],
        denim, 12,
    )
    # Waist: denim lower waist up to side-button line, flannel sides above, front bib & back yoke in denim.
    s.part("waist").rings(
        [(-.052, .190 * hip, .136, 0), (.058, max(.184 * span, .190 * hip), .136, 0),
         (.076, max(.178 * span, .186 * hip), .134, 0), (.210, .184 * span, .136, 0)],
        [denim, denim, shirt_c], 12,
    )
    # Front denim bib rising across waist + back denim high-back rising behind waist.
    half_shell(s, [(.052, .190 * hip, .142, .004), (.212, .186 * span, .142, .005)],
               denim, n_arc=6, a0=-0.34 * pi, a1=0.34 * pi)
    half_shell(s, [(.052, .190 * hip, .142, -.004), (.212, .186 * span, .142, -.005)],
               denim, n_arc=6, a0=0.72 * pi, a1=1.28 * pi)
    if not s.far:
        # Gold contrast side-button detail on hips/waist & topstitch bar.
        for k in (-1, 1):
            s.disc(k * .184 * hip, .062, .012, .008, brass)
    # Chest: flannel work shirt base with collar & placket.
    s.part("chest").rings(
        [(-.035, .178 * span, .133, .003), (.060, .190 * span, .143, .006),
         (.130, .198 * span, .149, .008), (.205, .205 * span, .139, 0),
         (.276, .214 * span, .125, 0), (.296, .175 * span, .103, 0),
         (.310, .080, .074, 0)],
        shirt_c, 14,
    )
    s.part("chest")
    # Flannel shirt collar at neck.
    for k in (-1, 1):
        panel(s, k, trim, (.0, .292, .112), (.070, .318, .084),
              (.062, .300, .104), (.020, .282, .122))
    # Segmented front denim overall bib (y = -.035 .. .242) with chest bib pocket and brass hardware.
    bib_ys = [(-.035, .130 * span), (.060, .132 * span), (.130, .128 * span),
              (.205, .116 * span), (.242, .108 * span)]
    for k in (-1, 1):
        for (y0, w0), (y1, w1) in zip(bib_ys, bib_ys[1:]):
            z0, z1 = front_z(y0, .012), front_z(y1, .012)
            m0, m1 = w0 * 0.55, w1 * 0.55
            panel(s, k, denim, (0, y0, z0), (0, y1, z1),
                  (m1, y1, z1 - .005), (m0, y0, z0 - .005))
            panel(s, k, denim, (m0, y0, z0 - .005), (m1, y1, z1 - .005),
                  (w1, y1, z1 - .022), (w0, y0, z0 - .022))
        # Wide denim front brace straps rising from top bib corners over the shoulders.
        z_b = front_z(.236, .013) - .014
        z_t = front_z(.296, .012) - .010
        panel(s, k, denim, (.070 * span, .236, z_b), (.074 * span, .298, z_t),
              (.104 * span, .298, z_t - .009), (.102 * span, .236, z_b - .009))
        # Matching denim back straps dropping down the rear of the chest to the rear overall yoke.
        for (y0, y1) in ((-.035, .100), (.100, .220), (.220, .296)):
            zb0, zb1 = -front_z(y0, .004), -front_z(y1, .004)
            panel(s, k, denim, (.104 * span, y0, zb0 + .018), (.104 * span, y1, zb1 + .018),
                  (.066 * span, y1, zb1 + .008), (.066 * span, y0, zb0 + .008))
    # Rear triangular denim yoke bridging the two back straps at mid-back.
    for k in (-1, 1):
        panel(s, k, denim, (.096 * span, -.035, -front_z(-.035, .004) + .014),
              (.086 * span, .120, -front_z(.120, .004) + .012),
              (0, .120, -front_z(.120, .004) + .002), (0, -.035, -front_z(-.035, .004) + .002))
    # Front bib chest pocket + brass overall buckle clips & buttons.
    z_p0, z_p1 = front_z(.118, .014), front_z(.196, .014)
    s.cut(denim_hi, (-.066, .118, z_p0 - .004), (.066, .118, z_p0 - .004),
          (.066, .196, z_p1 - .004), (-.066, .196, z_p1 - .004))
    if not s.far:
        # Gold-stitch bib top hem & pocket flap line.
        z_t = front_z(.242, .014)
        s.cut(brass, (-.098 * span, .236, z_t - .016), (.098 * span, .236, z_t - .016),
              (.098 * span, .243, z_t - .016), (-.098 * span, .243, z_t - .016))
        s.cut(brass, (-.066, .192, z_p1 - .002), (.066, .192, z_p1 - .002),
              (.066, .198, z_p1 - .002), (-.066, .198, z_p1 - .002))
        for k in (-1, 1):
            s.disc(k * .086 * span, .232, front_z(.232, .015) - .014, .011, brass)
    # Long flannel work sleeves with subtle woven check/stripe bands & buttoned cuffs.
    for side, k in (("_l", 1), ("_r", -1)):
        s.part("collar" + side).rings(
            [(-.067, .114, .080, 0), (.028, .106, .076, 0), (.040, .072, .056, 0)],
            shirt_c, 9, k * .068 * span,
        )
        s.part("upper" + side).rings(
            [(-.354, .058, .064, 0), (-.270, .064, .072, 0),
             (-.240, .067, .075, 0), (-.165, .074, .082, 0),
             (-.135, .077, .084, 0), (-.040, .084, .090, 0),
             (.037, .064, .072, 0)],
            [shirt_c, trim, shirt_c, trim, shirt_c, shirt_c],
        )
        s.part("fore" + side).rings(
            [(-.262, .043, .047, 0), (-.234, .045, .049, 0),
             (-.222, .052, .056, 0), (-.130, .058, .060, 0),
             (-.102, .061, .063, 0), (-.060, .064, .066, 0),
             (.040, .058, .060, 0)],
            [trim, trim, shirt_c, trim, shirt_c, shirt_c],
        )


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
    # 32, woman: fast-food crew: short-sleeved polo, visor, waist apron, black trousers, name badge.
    32: dict(
        outfit=(12, "8c2a2c", "641d1f", "", "25272b", "1b1d20", "d4cec2"),
        hair="6b4a2e",
        body=dict(hips=1.08, span=.92, leg=.97, lean=1, clearance=.03),
        build=("polo_top", "waist_apron", "name_badge", "visor"),
        trousers=dict(width=1.02, ankle=.082, shoe_style="clog", sole="121417"),
        visor=dict(cloth="8c2a2c", trim="5c191b"),
    ),
    # 33, man: fast-food crew: the same polo, a cap, a waist apron, black trousers.
    33: dict(
        outfit=(6, "8c2a2c", "641d1f", "", "25272b", "1b1d20", "d4cec2"),
        hair="2c1e16",
        body=dict(hips=1.02, span=1.04, leg=.98, lean=1, clearance=.034),
        build=("polo_top", "waist_apron", "name_badge", "cap"),
        trousers=dict(width=1.02, ankle=.082, shoe_style="clog", sole="121417"),
        cap=dict(crown="8c2a2c", brim="5c191b"),
    ),
    # 34, woman: grocery or retail: a polo under a bib apron, a name badge, khakis.
    34: dict(
        outfit=(8, "ddd8c8", "bab4a0", "", "b59e78", "4c392d", "d4cec2"),
        hair="523121",
        body=dict(hips=1.10, span=.92, leg=.97, lean=1, clearance=.032),
        build=("polo_top", "bib_apron", "name_badge"),
        trousers=dict(width=1.04, ankle=.084, shoe_style="sneaker", trim="dcd6c8"),
        apron=dict(cloth="26573b", trim="1b3f2b"),
        badge=dict(lift=.017, x0=.036),
    ),
    # 35, man: retail stocker: a polo, khakis, a belt with a tape gun.
    35: dict(
        outfit=(17, "365d82", "244361", "", "b6a078", "3a3f46", "b8c0c7"),
        hair="3a291e",
        body=dict(hips=1.04, span=1.06, leg=.98, lean=1, clearance=.036),
        build=("polo_top", "tape_gun_belt", "name_badge"),
        trousers=dict(width=1.04, ankle=.084, shoe_style="sneaker", trim="dad7ce"),
    ),
    # 36, woman: cereal works line hand: white coat, hairnet, safety glasses, steel-toe boots.
    36: dict(
        outfit=(12, "ecebe4", "d2d0c6", "86a4bf", "363c44", "3b2a1f", "b8c0c7"),
        hair="3b291e",
        body=dict(hips=1.10, span=.92, leg=.97, lean=1, clearance=.032),
        build=("food_coat", "hairnet", "safety_glasses"),
        trousers=dict(width=1.04, ankle=.084, shoe_style="boot", sole="191715"),
    ),
    # 37, man: factory assembly: work shirt with rolled sleeves, safety glasses, ear defenders, steel-toe boots.
    37: dict(
        outfit=(2, "627585", "465766", "", "2f3845", "4a3322", "b8c0c7"),
        hair="4b3322",
        body=dict(hips=1.04, span=1.08, leg=.98, lean=2, clearance=.04),
        build=("work_shirt_rolled", "belt", "safety_glasses", "ear_defenders"),
        trousers=dict(width=1.04, ankle=.085, shoe_style="boot", sole="1a1715"),
    ),
    # 38, man: road and utility crew: high-visibility vest over a tee, hard hat, work jeans, boots.
    38: dict(
        outfit=(6, "c8df2e", "7b8085", "dfe5ea", "465f7e", "7d5734", "b8c0c7"),
        hair="584231",
        body=dict(hips=1.05, span=1.08, leg=.98, lean=2, clearance=.04),
        build=("hivis_vest", "hard_hat"),
        trousers=dict(width=1.06, ankle=.086, shoe_style="boot", sole="1f1c1a"),
    ),
    # 39, man: mechanic: navy coverall, sleeves rolled, a rag in the back pocket.
    39: dict(
        outfit=(5, "243248", "182233", "8a8e92", "243248", "2b211c", "c9a855"),
        hair="2e2119",
        body=dict(hips=1.06, span=1.08, leg=.98, lean=2, clearance=.04),
        build=("coverall",),
        trousers=dict(width=1.07, ankle=.088, shoe_style="boot", sole="151312"),
    ),
    # 40, woman: office: a blouse under a cardigan, slacks, flats, a handbag, a lanyard.
    40: dict(
        outfit=(18, "6e4a58", "513440", "efe9dc", "3b3f46", "2a2220", "c9a85a"),
        hair="7a3922",
        body=dict(hips=1.08, span=.92, leg=.98, lean=1, clearance=.03),
        build=("office_cardigan", "lanyard", "handbag"),
        trousers=dict(width=1.00, ankle=.078, shoe_style="flat", sole="1a1615"),
        lanyard=dict(strap="28384a", edge="28384a"),
        bag=("4a3123", "c9a85a"),
    ),
    # 41, man: office: a button-down shirt, chinos, a lanyard.
    41: dict(
        outfit=(14, "b2c8dc", "91adc6", "", "b09d7c", "4b3222", "c5a55e"),
        hair="625850",
        body=dict(hips=1.02, span=1.04, leg=.98, lean=2, clearance=.034),
        build=("work_shirt", "belt", "lanyard"),
        lanyard=dict(strap="24364d", edge="24364d"),
        belt=dict(leather="452e20", buckle="c5a55e"),
    ),
    # 42, woman: nursing assistant or home aide: patterned scrubs top, plain trousers, a fleece vest.
    42: dict(
        outfit=(11, "3c424b", "282d34", "6b5378", "2a3444", "cfd4da", "b8c0c7"),
        hair="5b3a28",
        body=dict(hips=1.08, span=.92, leg=.98, lean=1, clearance=.03),
        build=("fleece_vest_scrubs",),
        trousers=dict(width=1.05, ankle=.085, shoe_style="sneaker", trim="eceae2"),
        pattern=dict(pat_c="dcd2e6", pat2_c="4c3658"),
    ),
    # 43, man: truck driver: a long-sleeved tee, a quilted vest, jeans, a cap.
    43: dict(
        outfit=(2, "4e5a44", "343d2d", "969186", "3f5570", "3f2a1d", "c4a352"),
        hair="523c2a",
        body=dict(hips=1.06, span=1.08, leg=.98, lean=2, clearance=.04),
        build=("quilted_vest_tee", "cap"),
        trousers=dict(width=1.06, ankle=.086, shoe_style="boot", sole="1a1614"),
        cap=dict(crown="283850", brim="1d2a3d", front="e5dfd0"),
    ),
    # 44, woman: teacher: a sweater, slacks, a tote bag.
    44: dict(
        outfit=(16, "b5743c", "8d5628", "ebe6da", "293446", "462c1e", "c5a55e"),
        hair="6b4628",
        body=dict(hips=1.08, span=.92, leg=.98, lean=1, clearance=.03),
        build=("teacher_sweater", "tote_bag"),
        trousers=dict(width=1.00, ankle=.078, shoe_style="flat", sole="1a1512"),
        tote=dict(canvas="ded5c2", trim="293a4d", book="8c3832"),
    ),
    # 45, man: farm: long sleeves, overalls (bib and braces), a seed cap.
    45: dict(
        outfit=(6, "8e3b2e", "5f251d", "263952", "324966", "6e4c2e", "d2ad52"),
        hair="6d5c4c",
        body=dict(hips=1.06, span=1.08, leg=.98, lean=2, clearance=.04),
        build=("farm_overalls", "cap"),
        trousers=dict(width=1.08, ankle=.088, shoe_style="boot", sole="1f1a16"),
        cap=dict(crown="2f5932", brim="224324", front="ece3c6"),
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
        elif "polo_top" in bld:
            polo_top(s, body, o, tucked=look.get("tucked", True))
        elif "food_coat" in bld:
            food_coat(s, body, o)
        elif "work_shirt_rolled" in bld:
            work_shirt_rolled(s, body, o)
        elif "work_shirt" in bld:
            work_shirt(s, body, o, snaps=look.get("snaps", False))
        elif "hivis_vest" in bld:
            hivis_vest(s, body, o)
        elif "coverall" in bld:
            coverall(s, body, o)
        elif "office_cardigan" in bld:
            office_cardigan(s, body, o)
        elif "fleece_vest_scrubs" in bld:
            fleece_vest_scrubs(s, body, o, **look.get("pattern", {}))
        elif "quilted_vest_tee" in bld:
            quilted_vest_tee(s, body, o)
        elif "teacher_sweater" in bld:
            teacher_sweater(s, body, o)
        elif "farm_overalls" in bld:
            farm_overalls(s, body, o)
        if "waist_apron" in bld:
            waist_apron(s, body, **look.get("apron", {}))
        elif "bib_apron" in bld:
            bib_apron(s, body, **look.get("apron", {}))
        if "tape_gun_belt" in bld:
            tape_gun_belt(s, body, **look.get("belt", {}))
        elif "belt" in bld:
            belt_with_buckle(s, body, **look.get("belt", {}))
        if "name_badge" in bld:
            name_badge(s, **look.get("badge", {}))
        if "lanyard" in bld:
            lanyard(s, **look.get("lanyard", {}))
        if "ear_defenders" in bld:
            ear_defenders(s, **look.get("ears", {}))
        if "visor" in bld:
            visor(s, **look.get("visor", {}))
        if "cap" in bld:
            baseball_cap(s, **look.get("cap", {}))
        if "hard_hat" in bld:
            hard_hat(s, **look.get("hard_hat", {}))
        if "hairnet" in bld:
            hairnet(s, **look.get("hairnet", {}))
        if "safety_glasses" in bld:
            safety_glasses(s, **look.get("glasses", {}))
        if "handbag" in bld:
            bag_c, bag_m = look.get("bag", (o[5], o[6]))
            handbag(s, bag_c, bag_m)
        if "tote_bag" in bld:
            tote_bag(s, **look.get("tote", {}))
        tr = look.get("trousers")
        if tr is not None:
            tr_kw = dict(tr)
            if tr_kw.get("shoe_style") == "flat" and "trim" not in tr_kw:
                tr_kw["trim"] = skin_of(s)
            work_trousers(s, body, o[4], o[5], **tr_kw)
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
