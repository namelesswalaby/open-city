"""NAM-109. Run python3 art/build.py west_ox_shops. Street faces +Z, centers at grade.
Parking is one three-space module, 16 x 22 m. OC_ONLY selects a single item.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import bpy
import oc_build as oc
import oc_house as oh
import oc_painter as op

np = op.np
CREAM, INK, GOLD = "#ffe5ac", "#303637", "#dfaa4c"
# Half width, half depth, eaves, half opening, clearance, enamel, wall, lettering
SHOPS = {
    "garage": (6, 6, 5.4, 2.4, 3.9, "#90432f", "#b8afa0", "RUTBEND AUTO REPAIR"),
    "diner": (5, 4, 3.6, .85, 2.4, "#246968", "#e2ceaa", "SILT SPOON DINER"),
    "hardware": (6, 5, 4.5, 1, 2.6, "#424f38", "#aa6950", "OX RILL HARDWARE"),
}


def paint(item, seed):
    sheet = op.Sheet(1024, 1024, ss=2, seed=seed)
    pieces = {}

    def piece(key, w, h, ppm):
        r = sheet.place(round(w*ppm), round(h*ppm), w, h, name=key)
        pieces[key] = r
        return r

    trim = SHOPS[item][5] if item in SHOPS else "#994126"
    for key, colour in dict(trim=trim, steel="#a29c89", dark=INK, gold=GOLD,
                            lamp="#ffdc90", seat="#a44232", wood="#b38153", ivory=CREAM).items():
        r = piece(key, 1, 1, 40)
        r.fill(colour)
        r.mottle(.32, .17, .10)
        if key == "lamp":
            op.glows(r, 0, 0, 1, 1)
        else:
            r.raised(0, 0, 1, 1, .035)

    if item == "parking":
        r = piece("gravel", 16, 22, 36)
        r.fill("#968775")
        r.mottle(3, 2, .23)
        r.mottle(.07, .05, .34)
        for x in (3, 8, 13):
            for d in (-1, 1):
                rut = abs(r.X-x-d-.24*np.sin(r.Y*.28+x))
                r.shade(np.exp(-12*rut**2)*r.noise(.5, 2), INK, .78)
            for y in (2, 16):
                r.shade(r.oval(x, y, .84, 1.4, .5)*r.noise(.28, .2), "#312921", .75)
        for x in (.5, 5.5, 10.5, 15.5):
            for y in (3, 18):
                r.fill(CREAM, r.box(x, y, x+.12, y+2)*r.noise(.1, .2), .9)
        r = piece("board", 3, 1.6, 112)
        op.fascia(r, trim, GOLD)
        r.letters("TRUCKS", 1.5, .82, .45, CREAM)
        r.letters("NO IDLING", 1.5, .32, .25, CREAM)
        r = piece("stop", 3, .25, 96)
        r.fill(GOLD)
        r.fill(INK, ((r.X-r.Y) % .6 < .28))
        r.mottle(.12, .05, .28)
        return sheet, pieces

    x, z, h, gap, top, trim, wall, title = SHOPS[item]
    r = piece("board", 2*x-.4, 1.1, 78)
    op.fascia(r, trim, GOLD, title)
    r = piece("roof", 2*x, 2*z, 20)
    op.tar(r)
    for a, b in ((1, 2), (3, 3), (3.4, 1.7)):
        r.fill(INK, r.box(a, b, a+1.4, b+1.8), .5)
    r = piece("wall", 2*x, h, 40)
    if item == "hardware":
        op.brick(r, wall)
    elif item == "garage":
        r.blocks(wall, .82, .4, .023, "#81796a")
    else:
        op.siding(r, wall, .23)
    r.fill(trim, r.box(0, 0, 2*x, .83), .92)
    r.fill(GOLD, r.box(0, .68, 2*x, .74))
    op.weather(r, runs=10)
    for a in (1.4, 1.5, 5.1, 8.7):
        r.drip(a, h, 1.45, .13, op.RUST, .7)
    r = piece("display", x-gap-.6, 1.55, 80)
    r.fill(trim)
    op.window(r, .1, .1, r.mw-.1, 1.45, frame=trim, glow=.25)
    label = {"diner": "HOT PIE", "garage": "BRAKES", "hardware": "CUT KEYS"}[item]
    r.fill(trim, r.box(.24, .28, r.mw-.24, .78))
    r.letters(label, r.mw/2, .39, .27, CREAM)
    r = piece("floor", 2*x, 2*z, 28)
    if item == "diner":
        r.blocks("#dfcaaa", .5, .5, .02, INK, offset=0)
        r.fill("#49615c", (np.floor(r.X/.5)+np.floor(r.Y/.5)) % 2, .92)
    else:
        r.blocks("#988e7b", 2, 2, .025, "#5b564f", offset=0)
        if item == "garage":
            for a in (4.35, 7.55):
                r.fill(GOLD, r.box(a, 2, a+.1, 12), .85)
            r.shade(r.oval(6, 5, 1, 1.7, .3)*r.noise(.3, .2), INK, .9)
    r.mottle(.45, .24, .17)
    r = piece("lining", 8, 3.5, 36)
    op.plaster(r, "#cfbd9b")
    r.fill(trim, r.box(0, 0, 8, 1.1))
    r.fill(GOLD, r.box(0, 1.06, 8, 1.12))
    op.weather(r)
    r = piece("stock", 3, 2, 96)
    r.fill(INK)
    for j in range(4):
        for i in range(10):
            a, b = .03+i*.3, j*.5
            t = b+r.rng.uniform(.23, .43)
            r.fill((GOLD, trim, "#a95235", "#728789")[(i//3+j) % 4], r.box(a, b, a+.24, t))
            r.fill(CREAM, r.box(a+.03, b+.1, a+.21, b+.19))
            r.raised(a, b, a+.24, t, .025)
        r.fill("#be9564", r.box(0, b, 3, b+.055))
    r = piece("notice", 3.6, 1.5, 96)
    op.fascia(r, INK, GOLD)
    lines = {"garage": ("RUTBEND", "OIL   TIRES   TOW"),
             "diner": ("SHIFT PLATE  6", "HASH   EGGS   RYE"),
             "hardware": ("RIVER KITS", "PUMPS   ROPE   TAR")}[item]
    r.letters(lines[0], 1.8, .8, .26, CREAM)
    r.letters(lines[1], 1.8, .35, .19, GOLD)
    return sheet, pieces


def model(sheet, pieces, item, far):
    k = op.Skin(sheet)
    hits = []
    uv = {key: r.uv() for key, r in pieces.items()}

    def box(key, a, b, low, high, start, end, sides="NSEWUD", solid=True, **faces):
        k.box(a, b, low, high, start, end, uv[key], sides,
              uvs={side: uv[colour] for side, colour in faces.items()})
        if solid and not far:
            hits.append((((a+b)/2, (low+high)/2, (start+end)/2), (b-a, high-low, end-start)))

    if item == "parking":
        box("steel", -8, 8, -.16, .035, -11, 11, "NSEWU", U="gravel")
        for a in (-5, 0, 5):
            box("steel", a-1.5, a+1.5, .035, .285, -9, -8.56, "NSEWU", S="stop")
        box("dark", -7.4, -7.16, .035, 7, -9, -8.76, "NSEW")
        box("steel", -7.41, -7.15, 6.78, 7, -9, -6.9)
        box("dark", -7.69, -6.87, 6.47, 6.82, -7.65, -6.56, D="lamp")
        box("steel", 6.8, 7, .035, 3.4, 8, 8.2, "NSEW")
        box("dark", 5, 8, 2, 3.6, 8.2, 8.35, S="board")
        if not far:
            box("steel", -7.65, -6.91, .035, .93, -9.25, -8.51, "NSEWU")
            for y in (1, 1.5):
                box("gold", -7.42, -7.14, y, y+.22, -9.02, -8.74, solid=False)
        return k, hits

    x, z, h, gap, top, *_ = SHOPS[item]
    back, front, ceil = -z+.22, z-.22, h-.22
    box("steel", -x, x, -.28, .06, -z, z, "NSEWU", U="floor")
    box("dark", -x, x, ceil, h, -z, z, U="roof", D="ivory")
    box("wall", -x, x, .06, ceil, -z, back, "NSEW", S="lining")
    box("wall", -x, -x+.22, .06, ceil, back, front, "EW", E="lining")
    box("wall", x-.22, x, .06, ceil, back, front, "EW", W="lining")
    for a, b, sides in ((-x, -gap, "NSEW"), (gap, x, "NSEW")):
        box("wall", a, b, .06, ceil, front, z, sides, N="lining")
        k.south(a+.3, b-.3, .85, 2.4, z+.026, uv["display"])
    box("trim", -gap, gap, top, ceil, front, z, "NSD")
    box("trim", -x+.2, x-.2, h-1.1, h, z, z+.19, "SEWUD", S="board")
    reach = {"garage": .42, "diner": 1.45, "hardware": 1.04}[item]
    box("trim", -x-.1, x+.1, top, top+.10, z, z+reach, "SEWUD", U="steel")
    if far:
        return k, hits
    for sign in (-1, 1):
        a = sign*(gap+.08)
        box("gold", a-.08, a+.08, .06, top, z, z+.11, "SEW")
        a = sign*((x+gap)/2)
        width = (x-gap)/2-.2
        box("steel", a-width, a+width, .76, .85, z, z+.18, "SEWUD")
        if item != "garage":
            a = sign*(x-.28)
            box("trim", a-.07, a+.07, .06, top, z+reach-.22, z+reach-.08, "NSEW")
    if item == "garage":
        # Raised sectional door and its tracks run back under the ceiling.
        box("steel", -gap, gap, top, top+.11, front-3.9, front)
        for a in (-gap, gap):
            box("dark", a-.06, a+.06, top-.06, top+.16, front-4, front)
        for a in (-4.6, 4.6):
            box("dark", a-.64, a+.64, h, h+.55, -3, -1.7)
            box("steel", a-.76, a+.76, h+.55, h+.68, -3.1, -1.6)
    elif item == "hardware":
        box("trim", -x, x, h, h+.42, z-.32, z)
        box("gold", -x-.1, x+.1, h+.42, h+.52, z-.4, z+.1)
        for a in (-4, 4):
            box("wood", a-.65, a+.65, 0, .72, z+.24, z+.92, S="stock")
    else:
        box("gold", -x-.13, x+.13, top+.1, top+.18, z, z+reach+.04)
        for a in (-4.5, 4.5):
            box("trim", a-.19, a+.19, h, h+.82, z-.5, z)
            box("lamp", a-.22, a+.22, h+.82, h+.99, z-.53, z+.03)

    k.start_inside()
    box("wood", -1.8, 1.8, 1.36, 2.86, back, back+.1, "SEWUD", S="notice")
    for a in (-2, 2):
        for b in (-2, 1.75):
            box("steel", a-.68, a+.68, ceil-.13, ceil, b-.18, b+.18, "NSEWD", D="lamp")
    if item == "diner":
        box("trim", 1.65, 2.52, .06, 1.02, -2.4, 2.2)
        box("ivory", 1.54, 2.64, 1.02, 1.12, -2.48, 2.28)
        box("steel", 4, 4.75, .06, 1, -2.6, 2.4, W="stock")
        box("dark", 4, 4.7, 1, 1.63, -.6, .6, W="stock")
        for b in (-1.7, -.6, .5, 1.6):
            box("steel", 1.03, 1.17, .06, .72, b-.07, b+.07)
            box("seat", .88, 1.32, .72, .84, b-.22, b+.22)
        for b in (-1.65, 1.45):
            box("steel", -3.66, -3.42, .06, .78, b-.12, b+.12)
            box("ivory", -4.64, -2.42, .78, .86, b-.39, b+.39)
            for d in (-1, 1):
                c = b+d*.86
                box("seat", -4.66, -2.4, .06, .53, c-.31, c+.31)
                c += d*.28
                box("seat", -4.66, -2.4, .53, 1.24, c-.08, c+.08)
            for a in (-4.14, -3.91):
                box("seat" if a < -4 else "gold", a, a+.1, .86, 1.08, b, b+.1, solid=False)
    elif item == "garage":
        for a in (-2.65, 2.65):
            box("trim", a-.19, a+.19, .06, 3.58, -.28, .28)
            box("gold", a-.28, a+.28, .06, .25, -1.15, 1.15)
            box("steel", a-.22, a+.22, 1.2, 1.6, .28, .38)
        box("seat", -5.7, -2.1, .06, 1, back, back+.9, S="stock")
        box("steel", -5.71, -2, 1, 1.1, back, back+.96)
        box("wood", 2.15, 5.68, .06, 2.6, back, back+.8, S="stock")
    else:
        for a in (-5.32, -2.7, 2.7, 5.32):
            for b in (-2, 1.1):
                box("wood", a-.4, a+.4, .06, 2.06, b-1.5, b+1.5, E="stock", W="stock")
        box("trim", -1.85, 1.85, .06, 1, -3.1, -2.3)
        box("wood", -1.94, 1.94, 1, 1.1, -3.18, -2.22)
        box("dark", .86, 1.32, 1.1, 1.44, -2.92, -2.47)
    return k, hits


def build():
    for seed, item in enumerate((*SHOPS, "parking"), 109):
        if os.getenv("OC_ONLY", item) != item:
            continue
        sheet, pieces = paint(item, seed)
        for far in (False, True):
            oc.reset()
            name = "west_ox_shops_" + item + ("_far" if far else "")
            png = os.path.join(HERE, "data", name + "_sheet.png")
            sheet.save(png, shrink=4 if far else 1)
            k, hits = model(sheet, pieces, item, far)
            oh.bake(k, strength=.32 if far else .54, inset=.45)
            if k.inner is None:
                k.make(name, png)
            else:
                k.make(name, png, part="outside")
                k.make("inside", png, part="inside")
                print("OC_BUILD   outside %d inside %d" % (2*k.inner, 2*(len(k.quads)-k.inner)))
            if hits:
                solid = bpy.data.objects.new("solid-colonly", bpy.data.meshes.new("solid"))
                bpy.context.collection.objects.link(solid)
                oh.solid_boxes(solid, hits)
            op.export_painted(name, os.path.dirname(HERE), "West Ox " + item + ". Street faces +Z.")


if __name__ == "__main__":
    build()
