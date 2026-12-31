"""NAM-99. python3 art/build.py west_ox_homes
Street to +Z, ground origin at wall center. The court presents its long side to the lane.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op

# Half width, half depth, floor, soffit, entrances, window centers.
PLANS = {
    "duplex": (5.4, 4.5, .15, 3.05, [-1.5, 1.5], [-3.85, 3.85]),
    "trailer": (7, 2, .45, 2.94, [-2], [-5, .2, 2, 5.45]),
    "laundromat": (5, 4, .08, 3.45, [2.5], [-3.55, -1.65, .25, 4]),
}
CREAM, INK, RUST, SEA = "#ecdbb2", "#302d30", "#91472c", "#396f70"


def paint(kind):
    w, d, f, h, doors, windows = PLANS[kind]
    shop = kind == "laundromat"
    sheet = op.Sheet(1024, 512, ss=2, seed=99 + len(kind))
    pieces = {}

    def cut(key, width, height, color, ppm=32):
        r = sheet.place(round(width * ppm), round(height * ppm), width, height, name=key)
        pieces[key] = r
        r.fill(color)
        return r

    for key, color in dict(trim=CREAM, iron=INK, rust=RUST, teal=SEA, ply="#ae8050",
                           tin="#93928a", fabric="#b36542", porcelain="#d1c9b5", olive="#747449").items():
        r = cut(key, 1, 1, color)
        r.mottle(.23, .3, .09)

    for side, span, centers in [("street", w, windows), ("yard", w, [-w*.65, w*.65]),
                                ("end", d, [0] if d == 2 else [-2, 2])]:
        r = cut(side, 2*span, h-f, "#c7bd98", 44 if side == "street" else 23)
        if shop:
            r.blocks("#b3a88e", .42, .21, .013, "#746b5a")
            r.fill(SEA, r.box(0, 0, 2*span, .62), .85)
            if side != "street":
                centers = []
                for x in (1, 2, 3):
                    r.fill(INK, r.box(x, 2.3, x+.58, 2.7))
                    for i in range(4):
                        r.fill("#958678", r.box(x, 2.32+i*.1, x+.58, 2.36+i*.1))
                    r.drip(x, 2.3, 1.4, .18, RUST)
        elif kind == "trailer":
            r.fill("#a05a39", r.box(0, .43, 2*span, .86))
            r.fill("#78352b", r.box(0, .32, 2*span, .38))
            r.fill("#989889", r.box(.1, 0, .91, h-f))
            for i in range(int(span*12)):
                x = i/6
                r.raised(x, 0, x+.16, h-f, .022)
                if i % 7 == 1:
                    r.drip(x, h-f, .25+i%5*.34, .09, RUST, .9)
        else:
            op.siding(r, "#94a598", board=.16, worn=.75)
            if side == "street":
                r.fill("#ceaf75", r.box(span, 0, 2*span, h-f), .5)
        for i, cx in enumerate(centers):
            x = span + cx
            a = .78 if not shop or x < 8 else .59
            op.window(r, x-a, .64 if shop else .85, x+a, 2.52 if shop else 2.08,
                      blinds=(.18+i*.16, .46), sash=not shop, lights=not shop)
            if shop:
                for y, tilt in ((1, .92), (2, -.55)):
                    r.fill("#976f48", r.line(x-a, y, x+a, y+tilt, .19))
                    for s in (-1, 1):
                        r.fill(INK, r.oval(x+s*(a-.09), y+tilt*(.5+.44*s), .026, .026))
            elif i == 0 and side == "street":
                op.cooler(r, x, .87)
        if side == "street":
            for i, cx in enumerate(doors):
                x = span+cx
                r.fill(INK, r.box(x-.6, 0, x+.6, 2.18))
                r.raised(x-.68, 0, x+.68, 2.26, .055, sunk=True)
                if not shop:
                    r.letters("B" if i else "A", x+.91, 1.62, .27, INK)
                    r.fill("#ffbb68", r.box(x-.13, 2.26, x+.13, 2.42))
                    op.glows(r, x-.13, 2.26, x+.13, 2.42)
        op.weather(r, foot=.56, runs=8)

    roof = cut("patches", 10, 5, INK, 24)
    if kind == "duplex":
        op.shingles(roof, "#635c55")
    else:
        op.tar(roof)
    for x, y in [(1, 2), (2.1, 2.2), (6.5, .2)]:
        roof.fill("#343638", roof.box(x, y, x+1.3, y+.84), .85)
        roof.raised(x, y, x+1.3, y+.84, .05)
    room = cut("wainscot", 6, 2.9, "#d4c7a6")
    room.blocks("#d6cdb5", .3 if shop else .65, .3 if shop else 2.9, .014, "#846e51")
    room.fill(SEA if shop else "#755335", room.box(0, 0, 6, 1), .64)
    room.fill(INK, room.box(0, .94, 6, 1.01), .65)
    op.weather(room)
    floor = cut("lino", 6, 5, CREAM)
    floor.blocks("#bcaf93", .45, .45, .017, "#655b50", offset=0, tints=(SEA,), chance=.14)
    floor.shade(floor.oval(2, 1, 1.3, .52, .65), RUST, .45)
    if shop:
        sign = cut("enamel", 8, 1.15, "#864331", 75)
        sign.raised(.04, .04, 7.96, 1.11, .05)
        for x in (.65, 7.35):
            for rad, c in ((.42, CREAM), (.32, SEA), (.21, CREAM), (.13, SEA)):
                sign.fill(c, sign.oval(x, .57, rad, rad))
        sign.letters("OX WASH", 4, .23, .72, CREAM, shade=INK, squeeze=1.23)
        sign.drip(5.6, 1.14, .87, .3, INK)
        sign.mottle(.2, .1, .12)
        r = cut("washer", 1, 1.2, "#cbc6b5", 96)
        r.fill(SEA, r.box(0, .94, 1, 1.2))
        r.letters("25", .28, 1, .14, CREAM)
        r.fill(INK, r.box(.76, .99, .91, 1.14))
        for rad, c in ((.39, INK), (.36, "#a7a394"), (.3, INK), (.23, "#45525a")):
            r.fill(c, r.oval(.5, .49, rad, rad))
        r.drip(.21, .32, .3, .1, RUST)
        r = cut("notice", 1.6, .5, CREAM, 100)
        r.letters("CLOSED", .8, .12, .26, RUST)
    else:
        r = cut("quilt", 2, 2, CREAM, 48)
        r.blocks("#ad6446", .33, .33, .02, CREAM, offset=0, tints=(SEA, CREAM), chance=.55)
        r = cut("stove", .8, .7, "#b6b39e", 80)
        for x in (.2, .6):
            for y in (.19, .51):
                r.fill(INK, r.oval(x, y, .14, .14))
                r.fill("#756760", r.oval(x, y, .08, .08))
    return sheet, pieces


def build(kind, far):
    oc.reset()
    w, d, f, h, doors, windows = PLANS[kind]
    shop = kind == "laundromat"
    duplex = kind == "duplex"
    name = "west_ox_homes_" + kind + ("_far" if far else "")
    png = os.path.join(HERE, "data", name + "_sheet.png")
    sheet, p = paint(kind)
    sheet.save(png, shrink=2 if far else 1)
    k = op.Skin(sheet)
    solid = None if far else oc.Part("solid-colonly")

    def hit(a, b, lo, hi, n, s):
        if solid:
            solid.box(((a+b)/2, -(n+s)/2, (lo+hi)/2), (b-a, s-n, hi-lo), None)

    def box(a, b, lo, hi, n, s, key, collide=True, sides="NSEWUD", **faces):
        k.box(a, b, lo, hi, n, s, p[key].uv(), sides=sides,
              uvs={side: p[t].uv() for side, t in faces.items()})
        if collide:
            hit(a, b, lo, hi, n, s)

    # The far entrance is the dark recess painted on the same piece as its casing.
    t = .18
    box(-w, w, -.22, f, -d, d, "tin", sides="NSEW")
    k.north(-w, w, f, h, -d, p["yard"].uv())
    k.east(-d, d, f, h, w, p["end"].uv())
    k.west(-d, d, f, h, -w, p["end"].uv())
    hit(-w, w, f, h, -d, -d+t)
    for a in [-w, w-t]:
        hit(a, a+t, f, h, -d+t, d-t)
    spans = []
    left = -w
    for x in ([] if far else doors):
        spans.extend([(left, x-.6, f), (x-.6, x+.6, f+2.18)])
        left = x+.6
        k.east(d-t, d, f, f+2.18, x-.6, p["trim"].uv())
        k.west(d-t, d, f, f+2.18, x+.6, p["trim"].uv())
        k.down(x-.6, x+.6, d-t, d, f+2.18, p["trim"].uv())
        for j in (x-.65, x+.65):
            box(j-.05, j+.05, f, f+2.22, d, d+.07, "teal" if x < 0 else "rust", False)
    spans.append((left, w, f))
    for a, b, bottom in spans:
        k.south(a, b, bottom, h, d, p["street"].uv(a+w, bottom-f, b+w, h-f))
        hit(a, b, bottom, h, d-t, d)

    # A clipped ridge, a shallow metal crown or a tar deck with a sign standing proud.
    e, g = w+.19, d+.19
    box(-e, e, h, h+.14, -g, g, "trim", sides="NSEW" + ("U" if shop else ""), U="patches")
    if duplex:
        ridge, high, y = 3.7, h+1.86, h+.14
        for sign in (-1, 1):
            k.quad([(-sign*e, y, sign*g), (sign*e, y, sign*g),
                    (sign*ridge, high, sign*.14), (-sign*ridge, high, sign*.14)], p["patches"].uv())
            k.quad([(sign*e, y, sign*g), (sign*e, y, -sign*g),
                    (sign*ridge, high, -sign*.14), (sign*ridge, high, sign*.14)], p["patches"].uv())
        k.up(-ridge, ridge, -.14, .14, high, p["iron"].uv())
        if solid:
            solid.prism((0, 0, y, 2*e, 2*g), (0, 0, high, 2*ridge, .28), None)
        box(-.33, .33, h+.8, high+.51, -.78, -.19, "rust", sides="NSEWU")
        box(-.42, .42, high+.51, high+.64, -.86, -.11, "tin", sides="NSEWU")
    elif not shop:
        for sign in (-1, 1):
            k.quad([(-sign*e, h+.14, sign*g), (sign*e, h+.14, sign*g),
                    (sign*e, h+.38, sign*.1), (-sign*e, h+.38, sign*.1)], p["patches"].uv())
            for z in (-1, 1):
                a, b = sorted([z*.1, z*g])
                # Small vertical return beneath each rake.
                k.quad([(sign*e, h+.12, sign*b), (sign*e, h+.12, sign*a),
                        (sign*e, h+.38 if abs(a) < 1 else h+.14, sign*a),
                        (sign*e, h+.38 if abs(b) < 1 else h+.14, sign*b)], p["tin"].uv())
        box(-e, e, h+.14, h+.38, -.1, .1, "tin", sides="EWU")
        if solid:
            solid.prism((0, 0, h+.14, 2*e, 2*g), (0, 0, h+.38, 2*e, .2), None)
        box(2.1, 3.2, h+.24, h+.65, -.62, .38, "tin", sides="NSEWU", S="iron")
    else:
        box(-4.5, 3.5, 2.9, 4.05, d, d+.34, "iron", S="enamel")
        box(-w, w, 2.64, 2.85, d, d+1.12, "teal", S="rust")
        if not far:
            box(.77, 1.77, 1.31, 1.63, d, d+.045, "ply", False, S="notice")
            for x in (-3, -1, 1):
                box(x, x+.74, h+.14, h+.69, -3, -2.2, "tin", S="iron")
                box(x-.09, x+.83, h+.69, h+.79, -3.09, -2.11, "rust")

    if not shop:
        a, b = (-3, 3) if duplex else (-3.5, -.5)
        box(a, b, 0, f, d, d+1.42, "ply", sides="SEWU")
        box(a-.16, b+.16, f+2.25, f+2.39, d, d+1.56, "rust", U="patches")
        if not far:
            for x in [a+.1, b-.1] + ([0] if duplex else []):
                box(x-.07, x+.07, f, f+2.25, d+1.21, d+1.35, "trim")
                box(x-.12, x+.12, f, f+.47, d+1.16, d+1.4, "teal")
            if not duplex:
                for i in range(2):
                    box(-2.8, -1.2, -.1, .3-i*.15, d+1.42+i*.36, d+1.78+i*.36, "tin")
                for i in range(14):
                    x = i-7
                    box(x, x+.042, 0, f, d, d+.03, "iron", False)
            for x in windows:
                box(x-.85, x+.85, f+.75, f+.84, d, d+.15, "trim", False)
    if not far:
        k.down(-e, e, -g, g, h, p["porcelain"].uv())
        k.start_inside()
        k.up(-w, w, -d, d, f, p["lino"].uv())
        wall = p["wainscot"].uv()
        k.south(-w, w, f, h, -d+t, wall)
        k.east(-d+t, d-t, f, h, -w+t, wall)
        k.west(-d+t, d-t, f, h, w-t, wall)
        for a, b, bottom in spans:
            k.north(a, b, bottom, h, d-t, wall)
        for x in windows:
            # Back of the boarded glass, or a short pair of curtains with a valance.
            if shop:
                box(x-.61, x+.61, f+.66, f+2.5, d-t-.04, d-t, "ply", False, sides="N")
            else:
                box(x-.8, x+.8, f+.84, f+2.12, d-t-.04, d-t, "tin", False, sides="N")
                for j in (x-.56, x+.56):
                    box(j-.23, j+.23, f+.8, f+2.13, d-t-.09, d-t-.04, "olive", False)
                box(x-.86, x+.86, f+2.1, f+2.2, d-t-.12, d-t, "ply", False)
        if duplex:
            box(-.09, .09, f, h, -d+t, d-t, "wainscot", sides="EW")
        furnish(kind, box, f, h)
    k.bake(strength=.42, ground=(.73, 1.2), inset=.32)
    k.make("outside", png, part="outside")
    if solid:
        k.make("inside", png, part="inside")
        solid.finish()
        solid.obj.data.materials.clear()
    print("OC_BUILD", name, "outside", 2*(k.inner or len(k.quads)))
    op.export_painted(name, os.path.dirname(HERE),
                      "West Ox %s, street +Z. %s" % (kind, "Distant shell." if far else
                      "Floor %.2f m. Openings 1.20 x 2.18 m at x=%s." % (f, doors)))


def furnish(kind, box, f, h):
    """Keep the route from the porch clear. All heights here are above the floor."""
    def prop(x, z, width, depth, lo, hi, key, **faces):
        box(x-width/2, x+width/2, f+lo, f+hi, z-depth/2, z+depth/2, key, **faces)

    def bed(x, z):
        prop(x, z, 1.48, 2.04, 0, .38, "ply")
        prop(x, z, 1.52, 2.08, .38, .56, "fabric", U="quilt")
        prop(x, z-.71, .92, .44, .56, .69, "trim")

    def kitchen(x, z):
        prop(x, z, 1.55, .68, 0, .88, "teal")
        prop(x, z, 1.62, .72, .88, .94, "porcelain")
        prop(x-.42, z, .78, .68, .94, .98, "tin", U="stove")
        prop(x+.34, z, .48, .38, .94, 1.0, "tin", U="iron")
        prop(x+.35, z-.28, 1.02, .24, 1.52, 2.12, "ply")

    def sofa(x, z, cloth, facing=-1):
        prop(x, z, .86, 1.94, 0, .44, cloth)
        prop(x-.32*facing, z, .22, 1.94, .44, .91, cloth)
        for end in [-.87, .87]:
            prop(x, z+end, .86, .2, .44, .65, cloth)
        prop(x-.12*facing, z+.49, .2, .46, .44, .79, "trim", W="quilt", E="quilt")

    if kind == "laundromat":
        for x in [-4, -2.95, -1.9, .2, 1.25, 2.3, 3.35]:
            prop(x, -3.22, 1, 1, 0, 1.2, "porcelain", S="washer")
        # Bare pipe and two disconnected supply taps in the missing bay.
        prop(-.85, -3.72, 1.1, .1, .82, .92, "tin")
        for x in [-1.12, -.58]:
            prop(x, -3.58, .1, .21, .8, .94, "rust")
        for x in [-3.75, -1.05]:
            prop(x, -.2, .14, .86, 0, .88, "iron")
        prop(-2.4, -.2, 3.28, 1, .88, .99, "teal", U="porcelain")
        prop(-3.6, -.17, .3, .23, .99, 1.38, "rust")
        prop(-3.6, -.17, .14, .14, 1.38, 1.45, "trim")
        prop(4.28, .65, .68, 3, 0, .44, "rust")
        prop(4.55, .65, .15, 3, .44, .92, "ply")
        for x in [-2.5, 2.5]:
            prop(x, -.5, .32, 2.34, h-f-.14, h-f, "tin", D="porcelain")
    elif kind == "duplex":
        for s in [-1, 1]:
            # The bedroom screens stop short of the party wall.
            prop(3.64*s, -1.22, 3.14, .15, 0, h-f, "wainscot")
            bed(4.1*s, -2.97)
            kitchen(4.26*s, -.75)
            sofa(4.54*s, 2.53, "olive" if s > 0 else "fabric", -s)
            prop(3.26*s, 2.46, .57, 1.38, 0, .38, "ply")
            prop(3.26*s, 2.35, .38, .29, .38, .42, "trim")
            prop(1.02*s, -3.91, 1.2, .62, 0, 1.94, "ply")
    else:
        bed(5.61, -.21)
        prop(4.12, -.69, .14, 2.24, 0, h-f, "wainscot")
        kitchen(-3.25, -1.42)
        prop(-4.56, -1.39, .83, .8, 0, 1.84, "porcelain")
        sofa(3.37, -.45, "olive")
        prop(1.88, -.42, .69, 1.38, 0, .4, "ply")
        prop(-6.25, -.18, .78, 2.06, 0, .95, "ply", U="quilt")


if __name__ == "__main__":
    for building in PLANS:
        for distant in (False, True):
            build(building, distant)
