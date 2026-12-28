"""An eighties family wagon, painted like sedan_painted, with its own single atlas.

python3 art/build.py station_wagon
Blender -Y is forward. All the UV pieces, including fittings, are local to the wagon.
The panel writer, cabin, tread and instruments follow the sedan_painted reference.
"""
import json
import math
import os
import sys

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # Blender may ignore PYTHONDONTWRITEBYTECODE.
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op

ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
BODY, ROOF, PLAIN = 1.0, 0.5, 0.0
op.GUTTER = 4
FLOOR, SKIRT, SILL, WAIST = .25, .29, .62, .95
NOSE, SCREEN, SPLIT, REAR, TAIL = -2.32, -.94, .14, 1.05, 2.32
AXLE_F, AXLE_R, AXLE_Z, WHEEL, ARCH = -1.50, 1.50, .34, .34, .415
WHITE, BLACK, DIRT = "#f7f6f3", "#1b1c1f", "#8a7458"

def curve(table, v):
    """A smooth line through (at, value) pairs."""
    if v <= table[0][0]:
        return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:]):
        if v <= b:
            return p + (q - p) * (v - a) / (b - a)
    return table[-1][1]


# The shoulder tucks in towards both ends. The long level waist breaks just ahead of the axle.
PLAN = [(NOSE, .855), (-2.27, .914), (-2.1, .94), (-1, .95),
        (1.5, .95), (2.18, .938), (2.28, .91), (TAIL, .865)]
TOP = [(NOSE, .855), (-2.20, .887), (-1.5, .928), (SCREEN, WAIST), (TAIL, WAIST)]

def top(y):
    return curve(TOP, y)


def wide(y, z):
    """Half the body's width at y along it and z up."""
    d = top(y) - z
    over = curve([(0, .070), (.05, .034), (.15, .011), (.32, 0)], d)
    under = curve([(.25, .042), (.31, .030), (.45, .006), (.52, 0)], z)
    return curve(PLAN, y) - max(over, under)



def wood(r):
    """Sun-bleached transfer with ash edging, long grain and a few catches in the varnish."""
    x, z = r.X, r.Y
    wave = z + .008 * op.np.sin(7 * x + z * 14) + .013 * r.noise(.46, .14)
    grain = op.np.sin(wave * 238 + 9 * r.noise(.95, .09))
    r.fill("#a8683e")
    r.mottle(.63, .05, .18)
    r.shade(.5 + .5 * grain, "#512618", .6)
    r.light(r.noise(.52, .045) * op.ramp(z, .2, .6), "#ffdf9d", .24)
    for level in (.255, .535):
        r.fill("#59351d", (abs(z - level) < .029) * 1.)
        r.fill("#ddb57a", (abs(z - level) < .019) * 1.)
        r.light((abs(z - level - .012) < .005) * 1., "#fffede", .75)


def paint_side(r):
    wood(r)
    y, z = r.X + NOSE, r.Y + FLOOR
    r.fill(WHITE, ((z < .48) | (z > .81)) * 1.)
    r.mottle(.42, .22, .04, warm=False)
    r.shade(1 - op.ramp(z, .27, .47), "#5a5350", .74)
    r.shade((1 - op.ramp(z, .32, .48)) * r.noise(.045, .05), DIRT, .7)
    r.fill(BLACK, (z < .335) * 1.)
    r.fill("#dadfe0", (abs(z - .351) < .01) * 1.)
    r.fill("#a99e94", (abs(z - .91) < .012) * 1.)
    for axle in (AXLE_F, AXLE_R):
        d = ((y - axle)**2 + (z - AXLE_Z)**2)**.5
        r.fill(BLACK, (d < ARCH + .017) * 1.)
        r.fill("#e4bf87", (abs(d - ARCH - .037) < .016) * (z < .81))
        r.shade((1 - op.ramp(d, .46, .6)) * r.noise(.15, .06), DIRT, .5)
    for seam in (SCREEN, SPLIT, REAR):
        r.shade(1 - op.ramp(abs(y - seam), 0, .035), "#0e1011", .85)
    for latch in (SPLIT - .175, REAR - .16):
        x = latch - NOSE
        r.fill("#242221", r.box(x - .096, .576, x + .096, .642))
        r.fill("#b6b8b2", r.box(x - .081, .598, x + .081, .633))
        r.fill("#ffffff", r.box(x - .081, .623, x + .081, .633))
    r.fill("#e99026", r.box(.012, .425, .18, .50))
    r.fill("#b33d23", r.box(4.49, .425, 4.625, .50))
    r.shade(r.box(4.27, .355, 4.46, .508) - r.box(4.28, .365, 4.45, .498), "#37261e", .85)
    for i in range(16):
        x, b = r.rng.uniform(0, 4.4), r.rng.uniform(.06, .52)
        r.light(r.line(x, b, x + .06, b + .008, .006), "#f7ebbf", .53)


def headlamp(r):
    # Each removable cluster contains two square sealed beams in a dark gasket.
    r.fill("#292323")
    for c in (.101, .298):
        for w, h, col in ((.096, .081, "#c6c3ba"), (.084, .071, BLACK), (.078, .066, "#939ea2"),
                          (.069, .054, "#e2e1ce"), (.045, .035, "#fffce5")):
            r.fill(col, r.box(c-w, .09-h, c+w, .09+h))
        for i in range(-5, 6):
            x = c + i * .013
            r.shade(r.line(x, .04, x, .14, .003), "#7b705d", .48)
    r.fill("#ea9629", r.box(.402, .014, .455, .166))


def wheel_face(r):
    c = .34
    d = ((r.X-c)**2 + (r.Y-c)**2)**.5
    r.fill("#202125")
    for radius, colour in ((.269, "#d2cbb7"), (.25, "#29292a"), (.211, "#bec1bb"),
                           (.19, "#525151"), (.152, "#d5d1c6"), (.115, "#908e85"),
                           (.086, "#c9cdc9"), (.043, "#3e5351")):
        r.fill(colour, (d < radius) * 1.)
    for i in range(16):
        a = math.tau * i / 16
        r.fill("#191e1d", r.oval(c + .17 * math.cos(a), c + .17 * math.sin(a), .015, .015))
    r.shade(r.noise(.07, .04) * (1 - op.ramp(r.Y, .05, .48)), "#76503c", .45)
    r.mottle(.045, .055, .09, warm=False)


def door_inside(r):
    """A door's card: 1.1 along by 0.70 up."""
    r.fill("#4a443f")
    r.mottle(.2, .2, .05)
    r.fill("#5f564d", r.box(0, .44, 1.1, .70))
    r.fill("#26241f", r.box(0, .425, 1.1, .445))
    r.fill("#746655", r.box(.14, .23, .96, .41))                                 # cloth
    r.raised(.14, .23, .96, .41, .014, a=.5)
    r.fill("#24221f", r.box(.40, .45, .86, .505))                                # arm rest
    r.light(r.box(.40, .495, .86, .505), alpha=.35)
    r.fill("#b9bbc0", r.box(.12, .535, .26, .565))                               # catch
    r.fill("#201f1d", r.box(.10, .04, .64, .17))                                 # pocket
    r.fill("#17181a", r.oval(.83, .105, .075, .075))                             # speaker
    r.fill("#3a3a3c", r.oval(.83, .105, .058, .058))
    r.shade(1 - op.ramp(r.Y, 0, .2), DIRT, .5)


def tread(r):
    r.fill("#1a1b1d")
    for i in range(12):
        x = (i + .5) * r.mw / 12
        r.fill("#0a0a0b", r.line(x - .008, .02, x + .008, .09, .012))
        r.fill("#0a0a0b", r.line(x + .008, .13, x - .008, .20, .012))
    r.fill("#0a0a0b", r.box(0, .100, r.mw, .118))
    r.light(op.ramp(r.noise(.05, .05), .5, .8), "#8a7a62", .15)


def taillamp(r):
    """0.42 by 0.17, inner end at the left. Red all over but for the ribs: the whole surface is lit red."""
    r.fill("#4a0d0b")
    r.fill("#a81a14", r.box(.012, .012, .408, .158))
    r.fill("#c92a1e", r.box(.012, .088, .408, .158))
    r.fill("#5a0f0c", r.box(.012, .080, .408, .088))
    for i in range(24):
        r.shade(r.box(.018 + i * .0163, .012, .0225 + i * .0163, .158), "#8a3a34", .55)
    r.fill("#dcd3cc", r.box(.030, .020, .150, .072))                             # reversing lamp
    for i in range(7):
        r.shade(r.box(.036 + i * .0163, .020, .0405 + i * .0163, .072), "#a09a94", .7)
    for x in (.12, .28):
        r.light(r.oval(x, .124, .040, .026, soft=.5), "#ff9a80", .55)
    r.light(r.box(.02, .148, .40, .154), "#ffffff", .5)


def cloth(r, back=False):
    r.fill("#6a6259")
    r.mottle(.03, .03, .07)
    w, h = r.mw, r.mh
    r.fill("#8b7b66", r.box(w * .20, h * .06, w * .80, h * .94))
    for i in range(1, 6):
        r.shade(r.box(w * .20, h * (.06 + .147 * i) - .006, w * .80, h * (.06 + .147 * i) + .004), "#5b4c3c", .8)
        r.light(r.box(w * .20, h * (.06 + .147 * i) + .004, w * .80, h * (.06 + .147 * i) + .012), alpha=.25)
    for x in (w * .20, w * .80):
        r.shade(r.box(x - .006, 0, x + .006, h), "#3a322a", .9)
    r.shade(1 - r.box(.03, .03, w - .03, h - .03, soft=.03), "#6a6058", .6)


def dash(r):
    """1.5 by 0.34, seen from the seats; the driver's side is the car's left, so the picture's left."""
    r.fill("#35322f")
    r.mottle(.1, .1, .05)
    r.fill("#484340", r.box(0, .24, 1.5, .34))
    r.light(r.box(0, .325, 1.5, .34), alpha=.25)
    r.fill("#1d1c1b", r.box(0, .232, 1.5, .242))
    for x in (.06, .60, .76, 1.36):                                             # vents
        r.fill("#121213", r.box(x, .165, x + .13, .222))
        for i in range(3):
            r.fill("#4c4b4a", r.box(x + .006, .173 + i * .017, x + .124, .180 + i * .017))
    r.fill("#1a1a1b", r.box(.60, .02, .89, .155))                                # radio, heater
    r.fill("#2f5e52", r.box(.625, .110, .80, .142))
    for x in (.64, .70, .76, .83):
        r.fill("#9a9a98", r.oval(x, .058, .017, .017))
        r.fill("#2a2a2a", r.oval(x, .058, .010, .010))
    r.shade(r.box(.98, .03, 1.34, .150) - r.box(.988, .038, 1.332, .142), "#0f0e0d", .9)      # glovebox
    r.fill("#a9a9a8", r.box(1.13, .126, 1.19, .136))


def dials(r):
    r.fill("#141416")
    for x, s in ((.095, .052), (.225, .052), (.312, .024)):
        r.fill("#55575c", r.oval(x, .065, s + .004, s + .004))
        r.fill("#0b0c0e", r.oval(x, .065, s, s))
        for i in range(9):
            a = math.radians(220 - i * 32.5)
            r.fill("#e9e4cc", r.line(x + math.cos(a) * s * .74, .065 + math.sin(a) * s * .74, x + math.cos(a) * s * .92, .065 + math.sin(a) * s * .92, .0045))
        a = math.radians(205)
        r.fill("#e2492a", r.line(x, .065, x + math.cos(a) * s * .75, .065 + math.sin(a) * s * .75, .005))
        r.fill("#808288", r.oval(x, .065, .007, .007))


def engine(r):
    """1.16 along by 1.16 across, from above, the front at the bottom."""
    r.fill("#232325")
    r.mottle(.1, .1, .12)
    r.fill("#3a3b3e", r.box(.10, .02, 1.06, .12))                                # radiator
    for i in range(30):
        r.fill("#18191b", r.box(.12 + i * .031, .03, .128 + i * .031, .11))
    r.fill("#5b5d61", r.box(.34, .26, .82, .92))                                 # block
    r.fill("#8c2a22", r.box(.42, .32, .66, .88))                                 # rocker cover
    r.raised(.42, .32, .66, .88, .016)
    for i in range(4):
        r.fill("#151516", r.oval(.54, .40 + i * .135, .022, .022))
        r.fill("#1b1b1c", r.line(.54, .40 + i * .135, .76, .46 + i * .10, .014))
    r.fill("#2c2d30", r.oval(.86, .80, .13, .13))                                # air cleaner
    r.fill("#a5a7ab", r.oval(.86, .80, .035, .035))
    r.fill("#1c1d1f", r.box(.05, .70, .27, .98))                                 # battery
    r.fill("#b8372a", r.oval(.10, .92, .02, .02))
    r.fill("#cfd2d4", r.oval(.21, .92, .02, .02))
    r.fill("#cdd3cf", r.box(.90, .24, 1.08, .46))                                # washer bottle
    r.fill("#2f6fa0", r.oval(.99, .42, .025, .025))
    r.fill("#121213", r.line(.30, .16, .30, .70, .035))                          # hoses
    r.fill("#121213", r.line(.80, .14, .72, .30, .035))
    r.shade(op.ramp(r.noise(.15, .15), .45, .75), "#6a5a48", .6)


def plain(r, colour, amount=.08):
    r.fill(colour)
    r.mottle(.05, .05, amount)



sheet = op.Sheet(512, 512, seed=84, base="#2a2a2c")
SIDE = sheet.place(488, 80, 4.64, .75, name="sides")
FRONT = sheet.place(184, 64, 1.84, .65, name="grille")
BACK = sheet.place(152, 64, 1.44, .70, name="tailgate")
HOOD = sheet.place(104, 88, 1.7, 1.4, name="bonnet")
ROOF_ = sheet.place(72, 120, 1.6, 2.7, name="roof")
CARD = sheet.place(72, 48, 1.1, .7, name="door card")
DARK = sheet.place(16, 16, .2, .2, name="rubber")
CHROME = sheet.place(88, 32, 1.9, .19, name="chrome")
FARGLASS = sheet.place(48, 24, .6, .5, name="far glass")
WHEELF = sheet.place(128, 128, .68, .68, name="wheel")
TREAD = sheet.place(168, 24, .6, .22, name="tread")
HEAD = sheet.place(136, 40, .46, .18, name="headlamp")
TAILL = sheet.place(136, 56, .42, .17, name="tail lamp")
SEATB = sheet.place(72, 88, .48, .60, name="seat")
BENCH = sheet.place(168, 72, 1.44, .60, name="back seat")
DASH = sheet.place(232, 56, 1.5, .34, name="dashboard")
DIALS = sheet.place(104, 40, .35, .13, name="dials")
ENGINE = sheet.place(120, 120, 1.16, 1.16, name="engine bay")

CARPET = sheet.place(40, 40, .4, .4, name="carpet")
LINING = sheet.place(40, 40, .4, .4, name="roof lining")
LINER = sheet.place(40, 40, .4, .4, name="wheel housing")
FACIA = sheet.place(40, 40, .4, .4, name="dark plastic")
FABRIC = sheet.place(40, 40, .4, .4, name="seat cloth")
wheel_face(WHEELF), tread(TREAD), headlamp(HEAD), taillamp(TAILL), cloth(SEATB), dash(DASH), dials(DIALS), engine(ENGINE)
cloth(BENCH)
BENCH.shade(BENCH.box(.70, 0, .74, .60), "#2f2822", .9)
plain(CARPET, "#302d2a", .16), plain(LINING, "#8d8578", .04), plain(LINER, "#1a1918", .2), plain(FACIA, "#2b2927", .08), plain(FABRIC, "#6a6259", .08)

paint_side(SIDE)
door_inside(CARD)
plain(DARK, BLACK)
plain(FARGLASS, "#37454a")
FARGLASS.light(op.ramp(FARGLASS.Y, 0, .5), "#92a6af", .64)
for r in (ROOF_, HOOD):
    plain(r, WHITE, .027)
    for x in (.18, r.mw - .18):
        r.shade(r.box(x, .03, x + .017, r.mh - .03), "#8b8880", .42)
    r.shade((1 - op.ramp(r.Y, 0, .12)) * r.noise(.06, .04), DIRT, .43)
plain(CHROME, "#d8dddf", .05)
for y, h, col in ((.015, .03, "#6d6460"), (.05, .062, "#2f302e"), (.083, .014, "#474541"),
                  (.11, .035, "#8b989d"), (.147, .01, "#fdffff")):
    CHROME.fill(col, CHROME.box(0, y, 1.9, y+h))
plain(FRONT, "#262728")
FRONT.fill("#a6aaa9", FRONT.box(.445, .30, 1.395, .59))
FRONT.fill("#171b1b", FRONT.box(.47, .32, 1.37, .568))
for i in range(21):
    x = .483 + .043 * i
    FRONT.fill("#86888a", FRONT.box(x, .325, x + .009, .562))
for z in (.36, .445, .53):
    FRONT.fill("#b8b9b7", FRONT.box(.47, z, 1.37, z + .012))
FRONT.fill("#ccc5ac", FRONT.box(.867, .387, .973, .503))
FRONT.fill("#366462", FRONT.box(.881, .398, .959, .49))
wood(BACK)
BACK.fill("#28292a", BACK.box(.49, .268, .95, .508))
BACK.fill("#dedac4", BACK.box(.53, .292, .91, .468))
BACK.fill("#357675", BACK.box(.53, .438, .91, .468))
for i in range(6):
    x = .56 + .055 * i
    BACK.fill("#273d46", BACK.box(x, .324, x + .032, .412))
    BACK.fill("#dedac4", BACK.box(x + .01, .338, x + .022, .389 if i % 2 else .414))
BACK.fill("#454341", BACK.box(.59, .565, .85, .626))
BACK.fill("#e3e2d6", BACK.box(.60, .598, .84, .622))
PNG = os.path.join(DATA, "station_wagon_sheet.png")
sheet.save(PNG)

def spot(r, mx, my):
    """A place in a piece, in its metres, to a UV."""
    x, y, _, _ = r.uv(mx, my, mx, my)
    return (x / r.sheet.w, 1 - y / r.sheet.h)


class Panel:
    """One part: faces by corners in world metres, each with its own picture, role and tint."""

    def __init__(self, name, origin, parent=None):
        self.name, self.origin, self.parent = name, origin, parent
        self.verts, self.index, self.faces = [], {}, []

    def _v(self, p):
        k = tuple(round(c, 4) for c in p)
        if k not in self.index:
            self.index[k] = len(self.verts)
            self.verts.append(p)
        return self.index[k]

    def face(self, pts, out, uvs, role="paint", tint=PLAIN, shade=1.0):
        """pts in order round the face; out: roughly which way it looks."""
        n = mathutils.Vector()
        for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
            n += mathutils.Vector(a).cross(mathutils.Vector(b))
        if n.length < 1e-9:
            return
        if n.dot(mathutils.Vector(out)) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        ids = [self._v(p) for p in pts]
        keep = [i for i in range(len(ids)) if ids[i] != ids[i - 1]]
        if len(keep) > 2:
            self.faces.append(([ids[i] for i in keep], [uvs[i] for i in keep], role, tint, shade))

    def grid(self, rows, out, uv, role="paint", tint=PLAIN, shade=1.0, skip=()):
        for r in range(len(rows) - 1):
            for c in range(len(rows[r]) - 1):
                if (r, c) in skip:
                    continue
                q = [rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]]
                self.face(q, out(q) if callable(out) else out, [uv(p) for p in q], role, tint, shade)

    def slab(self, q, thick, uv, role="paint", tint=PLAIN, skip="", shade=1.0):
        """A box between two four-cornered ends: q the near end, thick the far end's corners."""
        mid = sum((mathutils.Vector(p) for p in list(q) + list(thick)), mathutils.Vector()) / 8
        sides = {"n": q, "f": thick}
        for i in range(4):
            j = (i + 1) % 4
            sides[str(i)] = [q[i], q[j], thick[j], thick[i]]
        for k, f in sides.items():
            if k not in skip:
                self.face(f, sum((mathutils.Vector(p) for p in f), mathutils.Vector()) / 4 - mid, [uv(p) for p in f], role, tint, shade)

    def finish(self, mats):
        me = bpy.data.meshes.new(self.name)
        o = self.origin
        me.from_pydata([[p[i] - o[i] for i in range(3)] for p in self.verts], [], [f[0] for f in self.faces])
        roles = [r for r in ("paint", "fittings", "glass", "headlight", "taillight") if any(f[2] == r for f in self.faces)]
        for r in roles:
            me.materials.append(mats[r])
        uv, col = me.uv_layers.new(name="UVMap"), me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        k = 0
        for poly, (ids, uvs, role, tint, shade) in zip(me.polygons, self.faces):
            poly.material_index, poly.use_smooth = roles.index(role), True
            for i in range(len(ids)):
                uv.data[k].uv = uvs[i]
                col.data[k].color = (shade, shade, shade, tint)
                k += 1
        me.color_attributes.active_color = col
        me.set_sharp_from_angle(angle=math.radians(36))
        self.obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(self.obj)
        base = self.parent.origin if self.parent else (0, 0, 0)
        self.obj.location = [o[i] - base[i] for i in range(3)]
        if self.parent:
            self.obj.parent = self.parent.obj
        m = self.obj.modifiers.new("tri", "TRIANGULATE")
        m.keep_custom_normals = True


def flat(r):
    """A plain piece: any point lands in it somewhere."""
    return lambda p: spot(r, r.mw * (.5 + .4 * math.sin(p[1] * 3 + p[0])), r.mh * (.5 + .4 * math.sin(p[2] * 5 + p[0])))


black, carpet, lining, liner, facia, fabric = (flat(r) for r in (DARK, CARPET, LINING, LINER, FACIA, FABRIC))


def arch(at, a0, a1, n):
    return [(at - math.cos(math.radians(a0 + (a1 - a0) * i / n)) * ARCH, AXLE_Z + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * ARCH) for i in range(n + 1)]


def pane(part, pts, nx):
    """Glass, seen from both sides."""
    for way in (1, -1):
        part.grid(pts, [c * way for c in nx], lambda p: (0, 0), role="glass")

parts = {}


def new(name, origin, parent="chassis"):
    parts[name] = Panel(name, origin, parts.get(parent))
    return parts[name]


body = new("chassis", (0, 0, FLOOR), None)


def side_uv(p):
    return spot(SIDE, p[1] - NOSE, p[2] - FLOOR)


def bar(part, centre, size, uv=black, tint=PLAIN):
    x, y, z = centre
    a, b, h = [v / 2 for v in size]
    part.slab(*[[(x+i, y+j, k) for i, j in ((-a, -b), (a, -b), (a, b), (-a, b))]
                for k in (z-h, z+h)], uv, tint=tint)


def skin(part, s, feet):
    """Cut the timber band on the same two horizontal planes across every joint."""
    cols = []
    for y, foot in feet:
        t = top(y)
        cols.append([(s * wide(y, z), y, z) for z in (foot, max(foot, .48), .81, t - .032, t)])
    for i, mask in enumerate((BODY, PLAIN, BODY, BODY)):
        part.grid([c[i:i+2] for c in cols], (s, 0, .45), side_uv, tint=mask)
    return cols


def window(part, s, a, b, c, d):
    """Side glass with the rubber channel attached to its own door or quarter."""
    outer = [(a, WAIST), (b, WAIST), (d, 1.49), (c, 1.49)]
    inner = [(a+.035, .982), (b-.033, .982), (d-.027, 1.461), (c+.029, 1.461)]
    def xyz(y, z):
        return (s * (.88 - .112 * (z - WAIST) / .54), y, z)
    for i in range(4):
        j = (i+1) % 4
        q = [xyz(*p) for p in (outer[i], outer[j], inner[j], inner[i])]
        for way in (1, -1):
            part.face(q, (s * way, 0, 0), [black(p) for p in q])
    g = [xyz(*p) for p in inner]
    pane(part, [[g[0], g[1]], [g[3], g[2]]], (s, 0, .2))


def roof_uv(p):
    return spot(ROOF_, p[0]+.8, p[1]+.45)


metal = flat(CHROME)
for s, suffix in ((1, "l"), (-1, "r")):
    for axle, first, last in ((AXLE_F, [NOSE, -2.27, -2.10], [SCREEN]),
                              (AXLE_R, [REAR], [2.18, 2.28, TAIL])):
        rim = arch(axle, 0, 180, 10)
        feet = [(y, SKIRT) for y in first] + rim + [(y, SKIRT) for y in last]
        cols = skin(body, s, feet)
        # Inner arch, rolled edge, and shelf behind the bonnet or cargo glass.
        edge = [(s * (wide(y, z) + .009), y, z) for y, z in rim]
        inside = [(s * .62, y, z) for y, z in rim]
        body.grid([edge, inside], lambda q: (0, axle-q[0][1], AXLE_Z-q[0][2]), liner, "fittings")
        body.face(inside, (s, 0, 0), [liner(p) for p in inside], "fittings")
        lip = [(s * (wide(y, z) + .004), axle + (y-axle)*1.065, AXLE_Z + (z-AXLE_Z)*1.065) for y, z in rim]
        body.grid([edge, lip], (s, 0, .1), metal)
        body.grid([[c[-1], (s * .75, c[-1][1], c[-1][2])] for c in cols], (0, 0, 1), side_uv, tint=BODY)
    bar(body, (s*.854, .05, .308), (.115, 2.16, .085))
    # Four raked pillars and a long fixed quarter light, clear over the load deck.
    for lo, hi, width, tint in ((-.90, -.405, .094, ROOF), (SPLIT, SPLIT, .066, PLAIN),
                                (REAR, 1.012, .084, ROOF), (2.246, 2.076, .15, ROOF)):
        def ring(x, y, z):
            return [(s*(x+dx), y+dy, z) for dx, dy in ((0, -width/2), (0, width/2), (-.08, width/2), (-.08, -width/2))]
        body.slab(ring(.885, lo, .945), ring(.771, hi, 1.495), black if tint == PLAIN else roof_uv, tint=tint)
    window(body, s, 1.085, 2.18, 1.049, 2.01)
    bar(body, (s*.80, 1.676, .691), (.142, 1.25, .50), carpet)
    for end, y0, y1, a, b, c, d in (
            ("f", SCREEN, SPLIT, -.855, .113, -.365, .113),
            ("r", SPLIT, REAR, .167, 1.014, .167, .977)):
        door = new("door_" + end + suffix, (s*.91, y0, SILL))
        cols = skin(door, s, [(y0+.004, SKIRT), (y1-.004, SKIRT)])
        inn = [[(s*.831, p[1], p[2]) for p in col] for col in cols]
        for i in (0, 1):
            door.grid([cols[i], inn[i]], (0, 2*i-1, 0), black)
        for i in (0, -1):
            door.grid([[col[i] for col in row] for row in (cols, inn)], (0, 0, -1 if i == 0 else 1), black)
        door.grid(inn, (-s, 0, 0), lambda p: spot(CARD, (p[1]-y0)*1.1/(y1-y0), p[2]-SKIRT))
        window(door, s, a, b, c, d)
        if end == "f":
            bar(door, (s*.927, -.722, .995), (.136, .051, .048))
            bar(door, (s*1.009, -.72, 1.056), (.148, .086, .105), metal)
            bar(door, (s*1.009, -.674, 1.056), (.128, .008, .079), flat(FARGLASS))

# Cabin, cargo and engine well. A stripped car keeps the wells and toe boards.
bar(body, (0, .0, .304), (1.26, 4.63, .108), carpet)
bar(body, (0, .05, .31), (1.68, 2.08, .1), carpet)
bar(body, (0, 1.59, .476), (1.44, 1.37, .253), fabric)
bar(body, (0, .886, .758), (1.47, .10, .408), carpet)
bar(body, (0, -.90, .633), (1.72, .08, .627), black)
bar(body, (0, -1.615, .51), (1.24, 1.32, .32), black)
body.grid([[(x, y, .675) for x in (-.615, .615)] for y in (-2.275, -.955)], (0, 0, 1),
          lambda p: spot(ENGINE, (p[0]+.615)*.94, (p[1]+2.275)*.87), "fittings")

# --- dash and dials: the driver sits at the car's left (+X)
face = [(-.79, -.60, .93), (.79, -.60, .93), (.79, -.52, .66), (-.79, -.52, .66)]
body.face(face, (0, 1, 0), [spot(DASH, u, v) for u, v in ((1.5, .34), (0, .34), (0, 0), (1.5, 0))], "fittings")
q = [(-.79, -.60, .93), (.79, -.60, .93), (.80, -.86, .955), (-.80, -.86, .955)]
body.face(q, (0, 0, 1), [facia(p) for p in q], "fittings")
q = [(-.79, -.52, .66), (.79, -.52, .66), (.79, -.80, .60), (-.79, -.80, .60)]
body.face(q, (0, 0, -1), [facia(p) for p in q], "fittings")
near = [(.19, -.675, .93), (.57, -.675, .93), (.55, -.685, 1.03), (.21, -.685, 1.03)]
back = [(.19, -.80, .93), (.57, -.80, .93), (.53, -.76, 1.025), (.23, -.76, 1.025)]
body.slab(near, back, facia, "fittings", skip="0n")
body.face(near, (0, 1, 0), [spot(DIALS, u, v) for u, v in ((.35, 0), (0, 0), (0, .13), (.35, .13))], "fittings")

# --- seats. The seat point is (0.38, -0.12, 0.95), as art/driver.py wants it, but the person the game shows
# there (core/human_rig.gd, cabin) hangs 0.315 under it: hips from 0.557, shoulders about 1.17, crown 1.46.
# The seats are made round that person, not round the seat point.
for s in (1, -1):
    x = s * .38
    up = lambda p: spot(SEATB, p[0] - x + .24, (p[1] + .46) if p[2] < .60 else (p[2] - .90) * 1.2)
    lo = [(x + a, b, .36) for a, b in ((-.21, -.40), (.21, -.40), (.21, .11), (-.21, .11))]
    hi = [(x - .23, -.43, .575), (x + .23, -.43, .575), (x + .23, .09, .555), (x - .23, .09, .555)]
    body.slab(lo, hi, fabric, "fittings", skip="nf")
    body.face(hi, (0, 0, 1), [up(p) for p in hi], "fittings")
    lo = [(x - .24, .003, .55), (x + .24, .003, .55), (x + .24, .12, .48), (x - .24, .12, .48)]
    hi = [(x - .19, .025, 1.12), (x + .19, .025, 1.12), (x + .19, .105, 1.11), (x - .19, .105, 1.11)]
    body.slab(lo, hi, fabric, "fittings", skip="n0")
    f = [lo[0], lo[1], hi[1], hi[0]]
    body.face(f, (0, -1, 0), [spot(SEATB, p[0] - x + .24, .6 * (p[2] - .55) / .57) for p in f], "fittings")
    lo = [(x + a, b, 1.11) for a, b in ((-.02, .04), (.02, .04), (.02, .07), (-.02, .07))]           # the headrest's post
    body.slab(lo, [(a, b, 1.17) for a, b, c in lo], facia, "fittings", skip="nf")
    lo = [(x - .11, .015, 1.165), (x + .11, .015, 1.165), (x + .11, .09, 1.165), (x - .11, .09, 1.165)]
    body.slab(lo, [(x + (p[0] - x) * .88, p[1] + .008, 1.275) for p in lo], fabric, "fittings")
lo = [(-.74, .40, .36), (.74, .40, .36), (.74, .40, .58), (-.74, .40, .58)]
body.face(lo, (0, -1, 0), [fabric(p) for p in lo], "fittings")
q = [(-.74, .40, .58), (.74, .40, .58), (.74, .76, .54), (-.74, .76, .54)]
body.face(q, (0, 0, 1), [spot(BENCH, p[0] + .72, (p[1] - .4) * 1.5) for p in q], "fittings")
q = [(-.74, .76, .54), (.74, .76, .54), (.70, .86, 1.00), (-.70, .86, 1.00)]
body.face(q, (0, -1, 0), [spot(BENCH, p[0] + .72, (p[2] - .54) / .46 * .6) for p in q], "fittings")
q = [(-.70, .86, 1.00), (.70, .86, 1.00), (.70, .95, .985), (-.70, .95, .985)]
body.face(q, (0, 0, 1), [fabric(p) for p in q], "fittings")
q = [(-.70, .95, .985), (.70, .95, .985), (.70, .97, .945), (-.70, .97, .945)]
body.face(q, (0, 1, 0), [fabric(p) for p in q], "fittings")

# Pressed bonnet, crowned cap, bright luggage rails and rubber-topped crossbars.
bonnet = new("bonnet", (0, SCREEN, WAIST))
hood = [[(x, y, top(y) + lift) for x, lift in ((-.752, 0), (-.70, .018), (-.52, .024),
         (0, .041), (.52, .024), (.70, .018), (.752, 0))] for y in (NOSE, -2.2, -1.5, SCREEN)]
bonnet.grid(hood, (0, 0, 1), lambda p: spot(HOOD, p[0]+.85, p[1]-NOSE), tint=BODY)
bonnet.grid([[(x, y, .84) for x, y, z in hood[0]], hood[0]], (0, -1, 0), metal)
bonnet.grid([[(x, y, z-.008) for x, y, z in row] for row in hood], (0, 0, -1), black)
for i, way in ((0, -1), (-1, 1)):
    edge = [row[i] for row in hood]
    bonnet.grid([edge, [(x, y, z-.009) for x, y, z in edge]], (way, 0, 0), black)
roof = [[(x, y, z + rise) for x, z in ((-.784, 1.482), (-.767, 1.509), (-.695, 1.527),
         (0, 1.545), (.695, 1.527), (.767, 1.509), (.784, 1.482))]
        for y, rise in ((-.465, -.006), (-.38, 0), (.7, .01), (2.076, 0), (2.159, -.006))]
body.grid(roof, (0, 0, 1), roof_uv, tint=ROOF)
body.grid([[(-.78, y, 1.48), (.78, y, 1.48)] for y in (-.465, 2.159)], (0, 0, -1), lining, "fittings")
for row, sign in ((roof[0], -1), (roof[-1], 1)):
    body.grid([row, [(x, y, 1.476) for x, y, z in row]], (0, sign, 0), roof_uv, tint=ROOF)
for s in (-1, 1):
    for y in (.05, 1.025, 1.91):
        bar(body, (s*.629, y, 1.569), (.064, .105, .089))
    bar(body, (s*.629, .98, 1.615), (.047, 1.998, .046), metal)
for y in (.205, 1.771):
    bar(body, (0, y, 1.609), (1.235, .067, .034))

for key, y0, y1, sign in (("windscreen", -.905, -.412, -1), ("rear_window", 2.28, 2.095, 1)):
    glass = new(key, (0, y0, WAIST))
    rows = [[(c*w, y + sign*.041*(1-c*c), z) for c in (-1, -.5, 0, .5, 1)]
            for w, y, z in ((.837, y0, .95), (.727, y1, 1.484))]
    pane(glass, rows, (0, sign, .3))

# A split gate. The window stays on the body when the lower half drops away.
gate = new("boot", (0, TAIL, .48))
bar(gate, (0, 2.273, .716), (1.44, .095, .468), black)
for a, b, mask in ((.484, .55, BODY), (.55, .90, PLAIN), (.90, WAIST, BODY)):
    gate.grid([[(x, 2.324, z) for x in (-.72, .72)] for z in (a, b)], (0, 1, 0),
              (lambda p: spot(BACK, .72-p[0], p[2]-FLOOR)) if mask == PLAIN else roof_uv, tint=mask)
bar(body, (0, 2.256, .386), (1.74, .119, .224))
body.grid([[(x, NOSE, z) for x in (-.85, .85)] for z in (.285, .85)], (0, -1, 0),
          lambda p: spot(FRONT, p[0]+.92, p[2]-FLOOR))
for s, n in ((1, "l"), (-1, "r")):
    bar(body, (s*.803, 2.263, .716), (.162, .114, .468), black)
    lamp = new("headlight_" + n, (s*.656, NOSE, .716))
    # Only the two lenses glow. Keep the gasket between them and the amber
    # marker on the untinted surface so the pair still reads at night.
    for centre in (.536, .733):
        lamp.grid([[(s*x, -2.334, z) for x in (centre-.083, centre+.083)]
                   for z in (.635, .797)], (0, -1, 0),
                  lambda p: spot(HEAD, abs(p[0])-.435, (p[2]-.616)*.9), "headlight")
    lamp.grid([[(s*x, y, z) for x, y in ((.435, -2.331), (.834, -2.331), (.902, -2.277))]
               for z in (.616, .816)], (s*.5, -1, 0),
              lambda p: spot(HEAD, abs(p[0])-.435, (p[2]-.616)*.9))
    lamp = new("taillight_" + n, (s*.812, TAIL, .732))
    lamp.grid([[(s*x, y, z) for x, y in ((.726, 2.329), (.875, 2.329), (.917, 2.27))]
               for z in (.548, .903)], (s*.5, 1, 0),
              lambda p: spot(TAILL, (p[2]-.548)*1.18, abs(p[0])-.726), "taillight")

for end, direction in (("f", -1), ("r", 1)):
    bumper = new("bumper_" + end, (0, direction*2.35, .473))
    line = [(-.955, 2.15), (-.955, 2.34), (-.861, 2.436), (-.65, 2.45),
            (.65, 2.45), (.861, 2.436), (.955, 2.34), (.955, 2.15)]
    rows = [[(x * k, direction * (2.28 + (y-2.28)*k), z) for x, y in line]
            for k, z in ((.963, .362), (1, .396), (1, .525), (.971, .56))]
    bumper.grid(rows, lambda q: (q[0][0], direction*(q[0][1]*direction-2.25)*10, 0),
                lambda p: spot(CHROME, p[0]+.95, p[2]-.362))
    for row, normal in ((rows[0], -1), (rows[-1], 1)):
        bumper.face(row, (0, 0, normal), [metal(p) for p in row])
    for x in (-.58, .58):
        bar(bumper, (x, direction*2.43, .473), (.064, .066, .227))

# --- wheels
SIDES = 14
for s, n in ((1, "l"), (-1, "r")):
    for e, y in (("f", AXLE_F), ("r", AXLE_R)):
        p_ = new("wheel_" + e + n, (s * .82, y, AXLE_Z))
        rings = [[(s * (.82 + dx), y + math.cos(math.tau * (i + .5) / SIDES) * r, AXLE_Z + math.sin(math.tau * (i + .5) / SIDES) * r) for i in range(SIDES)]
                 for dx, r in ((.078, .196), (.106, .222), (.110, .305), (.086, WHEEL), (-.110, WHEEL))]
        face_uv = lambda p: spot(WHEELF, .34 + s * (p[1] - y), .34 + p[2] - AXLE_Z)
        p_.face(rings[0], (s, 0, 0), [face_uv(p) for p in rings[0]], "fittings")
        for a, b, c in ((0, 1, (s, 0, 0)), (1, 2, (s, 0, 0)), (2, 3, (s, 0, 0)), (3, 4, None)):
            for i in range(SIDES):
                j = (i + 1) % SIDES
                q = [rings[a][i], rings[a][j], rings[b][j], rings[b][i]]
                m = [(q[0][k] + q[1][k]) / 2 for k in range(3)]
                t = [spot(TREAD, u, v) for u, v in ((.3 * (i % 2), .01), (.3 * (i % 2) + .3, .01), (.3 * (i % 2) + .3, .21), (.3 * (i % 2), .21))]
                p_.face(q, c or (0, m[1] - y, m[2] - AXLE_Z), t if c is None else [face_uv(p) for p in q], "fittings")
        p_.face(rings[4], (-s, 0, 0), [liner(p) for p in rings[4]], "fittings")




def distant():
    f = Panel("station_wagon_far", (0, 0, 0))
    ys = [NOSE, -2.16, SCREEN, 2.18, TAIL]
    for s in (1, -1):
        skin(f, s, [(y, SKIRT) for y in ys])
        for y in (AXLE_F, AXLE_R):
            ring = [(s*.959, y + .34*math.cos(a*math.tau/10), AXLE_Z + .34*math.sin(a*math.tau/10)) for a in range(10)]
            f.face(ring, (s, 0, 0), [spot(WHEELF, .34+p[1]-y, p[2]) for p in ring])
        for a, b, c, d, glaze in ((SCREEN, .105, -.43, .105, True), (.105, .18, .105, .18, False),
                                   (.18, 1.01, .18, .97, True), (1.01, 1.1, .97, 1.055, False),
                                   (1.1, 2.18, 1.055, 2.02, True), (2.18, TAIL, 2.02, 2.15, False)):
            f.grid([[(s*.88, a, WAIST), (s*.88, b, WAIST)], [(s*.77, c, 1.49), (s*.77, d, 1.49)]],
                   (s, 0, .2), flat(FARGLASS) if glaze else roof_uv, tint=PLAIN if glaze else ROOF)
        bar(f, (s*.63, .98, 1.59), (.05, 2, .068), metal)
    for y, upper, sign in ((SCREEN, -.43, -1), (TAIL, 2.15, 1)):
        f.grid([[(-w, v, z), (w, v, z)] for w, v, z in ((.88, y, WAIST), (.77, upper, 1.49))],
               (0, sign, .3), lambda p: spot(FARGLASS, .3+p[0]*.31, p[2]-WAIST))
        end = sign*2.325
        f.grid([[(x, end, z) for x in (-.86, .86)] for z in (.29, top(end))], (0, sign, 0),
               lambda p: spot(FRONT if sign < 0 else BACK, p[0]+.88, p[2]-FLOOR))
        for side in (-1, 1):
            light = HEAD if sign < 0 else TAILL
            f.grid([[(side*x, end*1.003, z) for x in (.43 if sign < 0 else .71, .86)]
                    for z in (.61, .817)], (0, sign, 0),
                   lambda p: spot(light, abs(p[0])-.43, p[2]-.61))
        bar(f, (0, sign*2.37, .465), (1.9, .16, .19), lambda p: spot(CHROME, .95+p[0], p[2]-.37))
    f.grid([[(x, y, z) for x, z in ((-.78, 1.49), (-.66, 1.545), (.66, 1.545), (.78, 1.49))]
            for y in (-.43, 2.15)], (0, 0, 1), roof_uv, tint=ROOF)
    f.grid([[(s*wide(y, top(y)), y, top(y)) for s in (-1, 1)] for y in ys[:3]],
           (0, 0, 1), lambda p: spot(HOOD, p[0]+.85, p[1]-NOSE), tint=BODY)
    f.grid([[(x, y, .29) for x in (-.9, .9)] for y in (NOSE, TAIL)], (0, 0, -1), black)
    return f


def materials():
    image = bpy.data.images.load(PNG)
    image.name = "station_wagon_sheet"
    out = {}
    for role, rough in (("paint", .38), ("fittings", .85), ("headlight", .25), ("taillight", .28)):
        out[role] = op.painted_material(role, image)
        out[role].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    out["glass"] = oc.mat("glass", "#8fb4c8", rough=.1)
    return out


def write(name, panels, notes):
    mats = materials()
    for p in panels:
        p.finish(mats)
    rec = op.export_painted(name, ROOT, notes)
    lo, hi = [9] * 3, [-9] * 3
    for p in panels:
        for v in p.verts:
            lo, hi = [min(a, b) for a, b in zip(lo, v)], [max(a, b) for a, b in zip(hi, v)]
    rec["size_m"] = [round(b - a, 3) for a, b in zip(lo, hi)]
    rec["tint_mask"] = "corner colour alpha: 1 paint colour, 0.5 roof colour, 0 untinted (role paint only)"
    rec["parts"] = [{"name": p.name, "hangs_from": p.parent.name if p.parent else None, "joint_m": [round(c, 3) for c in p.origin],
                     "triangles": sum(len(f[0]) - 2 for f in p.faces), "roles": [m.name for m in p.obj.data.materials]} for p in panels]
    with open(os.path.join(DATA, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)
    return rec



oc.reset()
write("station_wagon", list(parts.values()), "Family wagon with an ash-framed wood transfer, chromed rack, split tailgate and quad lamps.")
oc.reset()
write("station_wagon_far", [distant()], "One-surface wagon silhouette on the same atlas with painted glass and wheels.")
