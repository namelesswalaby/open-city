"""Five-door economy hatch, model year 1996. Build with python3 art/build.py hatchback.

The driver-side wing was replaced after a scrape. The old paint has chalked
on the hood and roof. Keep the replacement wing, bumper rubber and pressed
steel caps outside the paint tint. One atlas, shared by near and distant cars.
Panel, UV helpers and the cabin textiles and instruments follow sedan_painted.
"""
import json
import math
import os
import sys

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op

ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
BODY, ROOF, PLAIN = 1.0, 0.5, 0.0
op.GUTTER = 4

FLOOR, SKIRT, WAIST = .25, .29, .90
NOSE, SCREEN, SPLIT, REAR, TAIL = -1.79, -.77, .16, 1.04, 1.80
AXLE_F, AXLE_R, AXLE_Z, WHEEL, ARCH = -1.17, 1.17, .30, .30, .366
LID = .705
PLAN = [(NOSE, .706), (-1.74, .773), (-1.62, .819), (-1.34, .841),
        (SCREEN, .845), (1.20, .845), (1.59, .835), (1.73, .798), (TAIL, .720)]
TOP = [(NOSE, .744), (-1.62, .792), (-1.25, .85), (SCREEN, WAIST),
       (REAR, WAIST), (1.50, .914), (TAIL, .915)]
WHITE, BLACK, DIRT = "#eeeade", "#202126", "#8d6b50"


def curve(table, v):
    """A smooth line through (at, value) pairs."""
    if v <= table[0][0]:
        return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:]):
        if v <= b:
            return p + (q - p) * (v - a) / (b - a)
    return table[-1][1]

def top(y):
    return curve(TOP, y)


def wide(y, z):
    """Half the body's width at y along it and z up."""
    d = top(y) - z
    over = curve([(0, .070), (.05, .034), (.15, .011), (.32, 0)], d)
    under = curve([(.25, .042), (.31, .030), (.45, .006), (.52, 0)], z)
    return curve(PLAN, y) - max(over, under)


def side(r, off):
    """The car's side; x is y along the car less `off`. Near white where the game's colour goes over it."""
    Y, Z = r.X + off, r.Y + FLOOR
    r.fill(WHITE)
    r.mottle(.5, .3, .025, warm=False)
    r.shade(1 - op.ramp(Z, .30, .62), "#a4a5ab", .6)                           # it turns under
    r.light(op.ramp(Z, .84, .90) * (1 - op.ramp(Z, .90, .95)), "#ffffff", .7)    # the shoulder catches the sky
    r.shade(op.ramp(Z, .66, .74) * (1 - op.ramp(Z, .76, .83)), "#c3c4ca", .8)
    r.shade(((Z > .800) & (Z < .812)) * 1.0, "#80828a", .75)                     # a pressed line, dark over light
    r.light(((Z > .812) & (Z < .824)) * 1.0, "#ffffff", .8)
    r.fill(BLACK, ((Z > .555) & (Z < .607)) * 1.0, .92)                          # rubbing strip and its bright bead
    r.fill("#9a9a9c", ((Z > .592) & (Z < .603)) * 1.0, .75)
    r.fill("#34353a", ((Z < .325)) * 1.0, .9)                                    # black sill
    for at in (AXLE_F, AXLE_R):
        d = ((Y - at) ** 2 + (Z - AXLE_Z) ** 2) ** .5
        r.light((abs(d - ARCH - .040) < .012) * 1.0, "#ffffff", .8)              # the rolled lip round the wheel
        r.shade((abs(d - ARCH - .060) < .010) * 1.0, "#8b8c92", .7)
        r.fill(BLACK, (d < ARCH + .012) * 1.0, .85)
        r.shade((1 - op.ramp(d, ARCH + .05, ARCH + .30)) * (1 - op.ramp(Z, .50, .78)) * (.2 + .8 * r.noise(.10, .08)), DIRT, .5)
    grime = (1 - op.ramp(Z + .10 * r.noise(.22, .3), .36, .56))
    r.shade(grime * (.3 + .8 * r.noise(.06, .10)), DIRT, .55)
    for y in (SCREEN + .02, SPLIT, REAR - .02):                                 # the doors' gaps, a soft dark either side
        r.shade((1 - op.ramp(abs(Y - y), .006, .035)) * (Z > .3), "#85868c", .6)
        r.fill("#17181a", ((abs(Y - y) < .010) & (Z > .3)) * 1.0, .9)
    for y in (SPLIT - .17, REAR - .19):                                         # handles: a dark hollow, a bright bar
        r.fill("#2a2b2f", r.box(y - .078 - off, .540, y + .078 - off, .595), .95)
        r.fill("#f8f7f4", r.box(y - .066 - off, .558, y + .066 - off, .582))
        r.shade(r.box(y - .066 - off, .550, y + .066 - off, .559), "#50525a", .9)
        r.fill("#303238", r.oval(y + .098 - off, .568, .010, .010))             # lock
    r.shade(r.box(1.51 - off, .52, 1.67 - off, .655) - r.box(1.525 - off, .535, 1.655 - off, .64), "#66686e", .8)     # fuel flap
    for _ in range(9):                                                          # small wear: stone chips and a key's scratch
        a, b = r.rng.uniform(.1, r.mw - .1), r.rng.uniform(.12, .5)
        r.shade(r.oval(a, b, .010, .007), "#6c5a50", .5)
    a = r.rng.uniform(.5, 1.0)
    r.shade(r.line(a, .47, a + .36, .50, .007), "#777980", .7)


def lid(r, folds):
    """Bonnet, boot or roof from above, half of it: x out from the middle, y from its front edge to its back."""
    r.fill(WHITE)
    r.mottle(.4, .4, .025, warm=False)
    r.light(1 - op.ramp(r.X, 0, .55), "#ffffff", .35)
    r.shade(op.ramp(r.X, r.mw * .82, r.mw), "#a5a7ae", .6)
    r.shade(r.X > r.mw - .018, "#2a2b2f", .9)
    r.shade((r.Y < .014) | (r.Y > r.mh - .014), "#3a3b40", .8)
    for (x0, y0, x1, y1) in folds:
        r.shade(r.line(x0, y0, x1, y1, .020), "#85878f", .7)
        r.light(r.line(x0 - .022, y0, x1 - .022, y1, .020), "#ffffff", .8)
    r.shade(op.ramp(r.noise(.10, .10), .62, .8), "#c9c0b2", .35)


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


def headlamp(r):
    """0.42 by 0.12, inner end at the left."""
    r.fill("#5b6068")
    r.fill("#aeb4bb", r.box(.012, .010, .408, .110))
    r.shade(r.box(.012, .082, .408, .110), "#7c8088", .8)
    for x, w in ((.105, .050), (.232, .046)):                                    # two reflector bowls
        r.fill("#6e747c", r.oval(x, .058, w + .006, w + .001))
        r.fill("#dfe4e6", r.oval(x, .058, w, w - .005))
        r.shade(r.oval(x, .072, w * .9, w * .55, soft=.4), "#8c949c", .8)
        r.fill("#fbfaf0", r.oval(x, .056, w * .40, w * .40))
        r.fill("#fffdf2", r.oval(x, .056, w * .22, w * .22))
    r.fill("#e08a1c", r.box(.305, .014, .404, .106))                             # turn lamp, ribbed
    for i in range(6):
        r.shade(r.box(.312 + i * .016, .014, .319 + i * .016, .106), "#a85c14", .7)
    r.light(r.line(.02, .100, .30, .100, .008), "#ffffff", .8)
    r.light(r.line(.06, .02, .11, .108, .010), "#ffffff", .28)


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


def plain(r, colour, amount=.08):
    r.fill(colour)
    r.mottle(.05, .05, amount)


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
        roles = [r for r in ("paint", "glass", "headlight", "taillight") if any(f[2] == r for f in self.faces)]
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



def steel(r):
    """Pressed caps, eight drain slots, four fasteners, salt round the rolled edge."""
    x, y = r.X - .30, r.Y - .30
    d = op.np.hypot(x, y)
    r.fill("#1b1c20")
    r.fill("#37363a", abs(d - .259) < .003)
    r.fill("#0e1015", d < .206)
    for radius, colour in ((.19, "#a5a4a0"), (.182, "#515359"), (.17, "#dddcd5"),
                           (.161, "#979a9c"), (.12, "#b9bab8"), (.094, "#696867"),
                           (.085, "#c3c4bf"), (.04, "#848589"), (.033, "#d7d5cc")):
        r.fill(colour, d < radius)
    for i in range(8):
        a = i * math.pi / 4
        u, v = math.cos(a), math.sin(a)
        slot = ((x*u + y*v - .143) / .013)**2 + ((x*v - y*u) / .032)**2
        r.fill("#deddd5", slot < 1.6)
        r.fill("#26262b", slot < 1)
        if i % 2:
            r.fill("#424347", r.oval(.30 + .064*u, .30 + .064*v, .015, .015))
            r.fill("#aaaa9d", r.oval(.30 + .064*u, .30 + .064*v, .008, .008))
    r.shade((d < .193) * op.ramp(r.noise(.035, .022), .56, .77), "#935738", .64)
    r.mottle(.034, .025, .07, warm=False)


sheet = op.Sheet(512, 512, seed=96, base=BLACK)
flank = sheet.place(400, 80, 3.8, .73, name="doors and wings")
primer = sheet.place(120, 80, 1.13, .73, name="left replacement wing")
side(flank, -1.9)
side(primer, -1.9)
primer.fill("#a29a93", alpha=.84)  # red oxide under the grey
primer.mottle(.17, .15, .11)
dist = op.np.hypot(primer.X - .73, primer.Y - .05)
salt = .06 * primer.noise(.045, .027) + .04 * primer.noise(.18, .18)
primer.fill("#ae5c36", dist < ARCH + salt + .012)
primer.fill("#672f21", dist < ARCH + salt - .015)
primer.fill("#d5a07c", abs(dist - ARCH - salt) < .005)
primer.fill("#542e24", primer.Y < salt + .056)
primer.fill("#433735", primer.box(1.105, 0, 1.13, .72))
for y in (.235, .425):
    primer.fill("#352e2d", primer.oval(1.06, y, .012, .012))

hood = sheet.place(80, 112, .71, 1.04, name="hood")
roof = sheet.place(72, 184, .69, 1.72, name="roof")
for piece in (hood, roof):
    lid(piece, [(.38, .035, .51, piece.mh - .04)])
    peel = piece.noise(.23, .36) + .35 * piece.noise(.04, .06)
    piece.fill("#c5bdac", op.ramp(peel, .76, .84), .72)
    piece.fill("#ffffff", op.ramp(peel, .84, .95), .94)
    piece.mottle(.036, .047, .055, warm=False)

nose = sheet.place(104, 72, .87, .68, name="nose and bumper")
tail = sheet.place(104, 80, .87, .68, name="liftgate and bumper")
for piece in (nose, tail):
    piece.fill(WHITE)
    piece.fill("#474448", piece.Y < .34)
    piece.fill("#202328", piece.Y < .29)
    piece.fill("#484951", piece.box(0, .207, .87, .222))
    piece.shade(1 - op.ramp(piece.Y, 0, .25), DIRT, .55)
    piece.mottle(.09, .06, .07)
nose.fill("#121418", nose.box(0, .06, .51, .17))
for z in (.08, .12, .16):
    nose.fill("#48464c", nose.box(0, z, .50, z + .012))
nose.fill(BLACK, nose.box(0, .345, .85, .476))
for z in (.36, .4, .44):
    nose.fill("#717577", nose.box(0, z, .32, z + .01))
nose.fill("#c6b684", nose.poly([(0, .355), (.078, .429), (0, .415)]))
tail.fill("#312e31", tail.box(0, .368, .24, .545))
tail.fill("#bbb6a3", tail.box(0, .55, .12, .565))
tail.fill("#16181c", tail.box(.54, .34, .87, .65))
tail.fill("#b98139", tail.box(.33, .49, .47, .512))
plate = sheet.place(48, 24, .32, .15, name="plate")
plate.fill("#e7e1c5")
plate.fill("#546f81", plate.box(0, .116, .32, .15))
for i in range(6):
    u = .024 + i * .047
    plate.fill("#25323f", plate.box(u, .024, u + .026, .099))
    plate.fill("#e7e1c5", plate.box(u + .008, .041 + .025*(i % 2), u + .021, .055 + .025*(i % 2)))

def detail(fn, w, h, mw, mh):
    piece = sheet.place(w, h, mw, mh, name=fn.__name__)
    fn(piece)
    return piece


cap = detail(steel, 144, 144, .60, .60)
rubber = detail(tread, 112, 24, .6, .22)
head = detail(headlamp, 112, 32, .42, .12)
rear = detail(taillamp, 80, 56, .42, .17)
card = detail(door_inside, 56, 48, 1.1, .70)
motor = detail(engine, 88, 88, 1.16, 1.16)
cushion = detail(cloth, 48, 56, .48, .60)
dash_panel = detail(dash, 144, 40, 1.5, .34)
cluster = detail(dials, 64, 32, .35, .13)
trim = sheet.place(24, 24, .3, .3, name="plastic")
plain(trim, "#242328")
window = sheet.place(48, 48, 1, 1, name="distant glass")
window.fill("#25323b")
window.light(window.Y, "#a0b5bd", .68)
PNG = os.path.join(DATA, "hatchback_sheet.png")
sheet.save(PNG)


def solid(r):
    return lambda p: spot(r, .5*r.mw, .5*r.mh)


black = solid(trim)
skin_uv = lambda p: spot(flank, p[1] + 1.9, p[2] - FLOOR)
repair_uv = lambda p: spot(primer, p[1] + 1.9, p[2] - FLOOR)
roof_uv = lambda p: spot(roof, abs(p[0]), p[1] + .31)
hood_uv = lambda p: spot(hood, abs(p[0]), p[1] - NOSE)
nose_uv = lambda p: spot(nose, abs(p[0]), p[2] - FLOOR)
tail_uv = lambda p: spot(tail, abs(p[0]), p[2] - FLOOR)
parts = []


def new(name, origin, parent=None):
    panel = Panel(name, origin, parent or (parts[0] if parts else None))
    parts.append(panel)
    return panel


def patch(part, corners, out, region, role="paint"):
    uv = [spot(region, a*region.mw, b*region.mh) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
    part.face(corners, out, uv, role)


def rectangle(x, y0, y1, z, half):
    return [(x-half, y0, z), (x+half, y0, z), (x+half, y1, z), (x-half, y1, z)]


def arch(y):
    return [(y - ARCH*math.cos(i*math.pi/10), AXLE_Z + ARCH*math.sin(i*math.pi/10)) for i in range(11)]


def panel_side(part, s, edge, repair=False):
    cols = []
    for y, foot in edge:
        t = top(y)
        cols.append([(s*wide(y, z), y, z) for z in (foot, (foot+t-.12)/2, t-.12, t-.045, t)])
    part.grid(cols, (s, 0, .3), repair_uv if repair else skin_uv, tint=PLAIN if repair else BODY)
    return cols


def glazing(part, rows, normal):
    for direction in (1, -1):
        part.grid(rows, tuple(direction*x for x in normal), black, role="glass")


body = new("chassis", (0, 0, FLOOR))
# Hollow wheel tubs and arched wings. The rear cut follows the actual door seam.
for s, suffix in ((1, "l"), (-1, "r")):
    front, back = arch(AXLE_F), arch(AXLE_R)
    wing = [(NOSE, SKIRT), (-1.74, SKIRT), (-1.62, SKIRT)] + front + [(SCREEN, SKIRT)]
    cols = panel_side(body, s, wing, s == 1)
    body.grid([[c[-1], (s*min(LID-.006, abs(c[-1][0])-.005), c[-1][1], c[-1][2])] for c in cols],
              (0, 0, 1), repair_uv if s == 1 else skin_uv, tint=PLAIN if s == 1 else BODY)
    quarter = back[4:] + [(1.59, SKIRT), (1.73, SKIRT), (TAIL, SKIRT)]
    panel_side(body, s, quarter)
    for axle, arc in ((AXLE_F, front), (AXLE_R, back)):
        body.grid([[(s*wide(y, z), y, z), (s*.575, y, z)] for y, z in arc],
                  lambda q: (0, axle - q[0][1], AXLE_Z - q[0][2]), black)
        wall = [(s*.575, y, z) for y, z in arc]
        body.face(wall, (s, 0, 0), [black(p) for p in wall])
    body.slab(rectangle(s*.76, -.80, .80, FLOOR, .058), rectangle(s*.76, -.80, .80, .35, .06), black)
    body.slab(rectangle(s*.742, .125, .19, .33, .031), rectangle(s*.639, .132, .185, 1.38, .025), black)
    # Inclined A-post and large rear quarter pillars flanking the hatch.
    for lo, hi in [([(.775,-.77),(.775,-.698),(.714,-.70),(.714,-.782)],
                    [(.662,-.29),(.662,-.215),(.596,-.216),(.596,-.31)]),
                   ([(.775,1.013),(.775,1.605),(.595,1.785),(.596,1.02)],
                    [(.661,1.012),(.661,1.31),(.564,1.37),(.565,1.01)])]:
        body.slab([(s*x,y,.895) for x,y in lo], [(s*x,y,1.374) for x,y in hi], solid(roof), tint=BODY)
    # Shut lines, door cards and recessed side glass.
    for end, feet, glass_top in (("f", [(-.759,SKIRT),(.153,SKIRT)], (-.222,.154)),
                                  ("r", [(.166,SKIRT)] + back[:5], (.166,1.025))):
        a, b = feet[0][0], feet[-1][0]
        door = new("door_"+end+suffix, (s*.816, a, .62))
        cols = panel_side(door, s, feet)
        inner = [[(s*.748,y,z), (s*.748,y,WAIST)] for y,z in feet]
        door.grid(inner, (-s,0,0), lambda p: spot(card, 1.1*(p[1]-a)/(b-a), p[2]-SKIRT))
        for j, way in ((0,-1), (-1,1)):
            q = cols[j] + inner[j][::-1]
            door.face(q, (0,way,0), [black(p) for p in q])
        for j, way in ((0,-1), (-1,1)):
            door.grid([[c[j] for c in cols], [c[j] for c in inner]], (0,0,way), black)
        t, u = glass_top
        outer = [(s*.774,a,.898),(s*.774,b,.898),(s*.662,u,1.375),(s*.662,t,1.375)]
        pane = [(s*.763,a+.049,.929),(s*.763,b-.034,.929),(s*.666,u-.032,1.349),(s*.666,t+.014,1.349)]
        for normal in (s,-s):
            door.grid([outer+[outer[0]], pane+[pane[0]]], (normal,0,.2*normal*s), black)
        glazing(door, [pane[:2],pane[2:][::-1]], (s,0,.25))
        if end == "f":
            door.slab(rectangle(s*.838,-.643,-.545,.933,.078),
                      rectangle(s*.852,-.625,-.541,1.005,.066), black, skip="2")
            patch(door, [(s*x,y,z) for x,y,z in ((.76,-.545,.933),(.916,-.545,.933),
                                                 (.918,-.541,1.005),(.786,-.541,1.005))], (0,1,0), window)

# Crown, rolled rails and bowed windshield. The roof extends over the rear axle.
roof_rows = [[(x, y, z - .009*(x/.66)**2 - (.042 if abs(x) > .65 else .009 if abs(x) > .58 else 0))
              for x in (-.665,-.628,-.49,0,.49,.628,.665)]
             for y,z in ((-.303,1.414),(-.226,1.435),(.39,1.447),(1.10,1.441),(1.304,1.423),(1.38,1.39))]
body.grid(roof_rows, (0,0,1), roof_uv, tint=ROOF)
for j, s in ((0,-1),(-1,1)):
    rail = [r[j] for r in roof_rows]
    body.grid([rail, [(x,y,1.365) for x,y,z in rail]], (s,0,0), black)
body.grid([[(x,y,1.365) for x in (-.66,.66)] for y in (-.278,1.355)], (0,0,-1), black)
for row, way in ((roof_rows[0],-1),(roof_rows[-1],1)):
    body.grid([row, [(x,y,1.362) for x,y,z in row]], (0,way,0), black)

bonnet = new("bonnet", (0, SCREEN, WAIST))
hood_rows = []
for y in (NOSE,-1.74,-1.62,-1.31,-.98,SCREEN):
    width = min(LID, wide(y,top(y)))
    hood_rows.append([(u*width,y,top(y)+.004+.027*(1-u*u)) for u in (-1,-.88,-.56,0,.56,.88,1)])
bonnet.grid(hood_rows, (0,0,1), hood_uv, tint=BODY)
bonnet.grid([[(x,y,z-.035) for x,y,z in row[::3]] for row in hood_rows], (0,0,-1), black)
for row, normal in ((hood_rows[0],(0,-1,0)), (hood_rows[-1],(0,1,0)),
                    ([r[0] for r in hood_rows],(-1,0,0)), ([r[-1] for r in hood_rows],(1,0,0))):
    bonnet.grid([row, [(x,y,z-.035) for x,y,z in row]], normal, black)
screen = new("windscreen", (0,SCREEN,WAIST))
glazing(screen, [[(w*u,y-.031*(1-u*u),z) for u in (-1,-.5,0,.5,1)]
                 for w,y,z in ((.73,-.748,.90),(.61,-.28,1.383))], (0,-1,1))

# Top-hinged liftgate. The rear pane breaks separately and follows the hatch if torn off.
boot = new("boot", (0,1.356,1.385))
glass = new("rear_window", (0,1.733,.955), boot)
hatch_rows = [[(w*u,y+.019*(1-u*u),z) for u in (-1,-.55,0,.55,1)]
              for w,y,z in ((.556,1.819,.548),(.556,1.825,.781),(.573,1.789,.89),(.594,1.751,.948))]
boot.grid(hatch_rows, (0,1,.2), tail_uv, tint=BODY)
boot.grid([[(x,y-.032,z) for x,y,z in row] for row in hatch_rows], (0,-1,0), black)
patch(boot, [(.16,1.85,.629),(-.16,1.85,.629),(-.16,1.85,.755),(.16,1.85,.755)], (0,1,0), plate)
glass_rows = [[(u*w,y+.028*(1-u*u),z) for u in (-1,-.55,0,.55,1)]
              for w,y,z in ((.585,1.751,.946),(.555,1.39,1.34))]
glazing(glass, glass_rows, (0,1,.92))
boot.grid([glass_rows[-1], [(x,1.344,1.389) for x,y,z in glass_rows[-1]]], (0,1,1), black)
for s in (1,-1):
    boot.grid([[(s*x,y,z),(s*(x+.043),y-.008,z)] for x,y,z in
               ((.552,1.82,.548),(.552,1.827,.781),(.578,1.754,.946),(.548,1.395,1.34),(.551,1.344,1.389))],
              (0,1,.6), black)
    body.grid([[(s*.56,y,z),(s*wide(TAIL,z),TAIL,z)] for y,z in
               ((TAIL,.29),(TAIL,.56),(TAIL,.84),(1.78,.917))], (0,1,0), tail_uv, tint=BODY)
    body.grid([[(s*.56,y,top(y)),(s*wide(y,top(y)),y,top(y))] for y in (1.04,1.59,1.73,TAIL)],
              (0,0,1), skin_uv, tint=BODY)
# Offset rear wiper and deep release handle.
boot.slab(rectangle(.0,1.80,1.85,.81,.115), rectangle(0,1.8,1.837,.843,.109), black)
boot.grid([[(x,y,z),(x,y-.014,z+.018)] for x,y,z in ((-.21,1.807,.92),(-.08,1.753,.997),(.386,1.706,1.04))],
          (0,1,.75), black)
body.grid([[(x,TAIL,z) for x in (-.57,.57)] for z in (.25,.55)], (0,1,0), black)

# Cast plastic fascia, small recessed grille, amber-corner headlamps, high rear stacks.
body.grid([[(k*wide(NOSE,z),NOSE-.012*(1-k*k),z) for k in (-1,-.48,0,.48,1)]
           for z in (.28,.556,.731,.751)], (0,-1,0), nose_uv)
for s, letter in ((1,"l"),(-1,"r")):
    for role, material, way, y, edge, low, high in (
            ("headlight",head,-1,NOSE,[(.317,.031),(.58,.026),(.707,.0),(.783,-.077)],.59,.728),
            ("taillight",rear,1,TAIL,[(.598,.041),(.702,.028),(.774,-.008),(.811,-.101)],.574,.911)):
        lamp = new(role+"_"+letter, (s*edge[1][0], y, (low+high)*.5))
        front = [[(s*x, y+way*d, z) for x,d in edge] for z in (low,high)]
        for i in range(3):
            a, b = (0,.51,.79,1)[i:i+2]
            lamp.face([front[0][i],front[0][i+1],front[1][i+1],front[1][i]], (s*.4,way,0),
                      [spot(material, u*material.mw, v*material.mh) for u,v in ((a,0),(b,0),(b,1),(a,1))], role)
        rim = front[0]+front[1][::-1]+front[0][:1]
        lamp.grid([rim, [(x*.98,y-way*.047,z) for x,y,z in rim]],
                  lambda q: (q[0][0]-lamp.origin[0],0,q[0][2]-lamp.origin[2]), lambda p: spot(material,.003,.003), role)

for way, key, artwork in ((-1,"bumper_f",nose_uv),(1,"bumper_r",tail_uv)):
    bar = new(key, (0,way*1.81,.43))
    path = [(0,1.897),(.45,1.887),(.687,1.851),(.789,1.796),(.829,1.703),(.843,1.56)]
    for s in (1,-1):
        for i, ((x,y),(u,v)) in enumerate(zip(path,path[1:])):
            rows = [[(s*a*w,b*way*w,z) for a,b in ((x,y),(u,v))]
                    for w,z in ((.972,.261),(1,.344),(1,.518),(.99,.552),(.94,.569))]
            bar.grid(rows, (s*(y-v),way*(u-x),.01), artwork if i < 3 else black)
            bar.grid([rows[-1],rows[0]], (-s*(y-v),-way*(u-x),0), black)

# Sump, carpet, dash, bucket seats, rear bench and parcel shelf.
body.slab(rectangle(0,-.80,.80,FLOOR,.763), rectangle(0,-.80,.80,.353,.762), black)
body.slab(rectangle(0,NOSE,TAIL,FLOOR+.002,.578), rectangle(0,NOSE,TAIL,.356,.578), black)
body.slab(rectangle(0,NOSE,SCREEN,.35,.575), rectangle(0,NOSE,SCREEN,.666,.574), black, skip="f")
patch(body, rectangle(0,NOSE,SCREEN,.668,.574), (0,0,1), motor)
body.slab(rectangle(0,-.766,-.495,.356,.74), rectangle(0,-.779,-.535,.91,.742), black, skip="2")
patch(body, [(.74,-.495,.60),(-.74,-.495,.60),(-.742,-.535,.91),(.742,-.535,.91)], (0,1,0), dash_panel)
patch(body, [(.525,-.529,.769),(.19,-.529,.769),(.19,-.529,.893),(.525,-.529,.893)], (0,1,0), cluster)
for x,y,w in ((.36,-.06,.222),(-.36,-.06,.222),(0,.72,.69)):
    seat = rectangle(x,y-.29,y+.103,.512,w)
    body.slab(rectangle(x,y-.26,y+.11,.355,w), seat, black, skip="nf")
    patch(body, seat, (0,0,1), cushion)
    base = rectangle(x,y+.1,y+.19,.493,w)
    high = rectangle(x,y+.159,y+.236,1.06,w*.9)
    body.slab(base,high,solid(cushion),skip="0")
    patch(body, [base[0],base[1],high[1],high[0]], (0,-1,0), cushion)
    if x:
        body.slab(rectangle(x,y+.137,y+.22,1.06,.116),rectangle(x,y+.14,y+.22,1.21,.105),solid(cushion))
body.slab(rectangle(0,.92,1.754,.854,.595),rectangle(0,.92,1.754,.895,.605),black)

# Tyre shoulder, pressed lip, cap and tread rotate as a unit around each axle.
for s,n in ((1,"l"),(-1,"r")):
    for end,y in (("f",AXLE_F),("r",AXLE_R)):
        wheel = new("wheel_"+end+n, (s*.73,y,AXLE_Z))
        angles = [math.tau*i/14 for i in range(14)]
        rings = [[(s*(.73+dx),y+r*math.cos(a),AXLE_Z+r*math.sin(a)) for a in angles]
                 for dx,r in ((.101,.174),(.086,.201),(.095,.262),(.072,.30),(-.095,.30))]
        uv = lambda p: spot(cap,.3+s*(p[1]-y),p[2])
        wheel.face(rings[0],(s,0,0),[uv(p) for p in rings[0]])
        wheel.grid([row+row[:1] for row in rings[:4]], (s,0,0), uv)
        for i,a in enumerate(angles):
            j = (i+1)%len(angles)
            patch(wheel, [rings[3][i],rings[3][j],rings[4][j],rings[4][i]], (0,math.cos(a),math.sin(a)), rubber)
        wheel.face(rings[-1],(-s,0,0),[black(p) for p in rings[-1]])


def far():
    """Match the roof crown, liftgate, primer and short overhangs in one draw."""
    f = Panel("hatchback_far", (0,0,0))
    ys = [NOSE,-1.57,SCREEN,SPLIT,REAR,1.62,TAIL]
    for s in (1,-1):
        for i,(a,b) in enumerate(zip(ys,ys[1:])):
            repair = s == 1 and b <= SCREEN
            f.grid([[(s*wide(y,z),y,z) for z in (.27,.55,top(y))] for y in (a,b)],
                   (s,0,.2),repair_uv if repair else skin_uv,tint=PLAIN if repair else BODY)
        for y in (AXLE_F,AXLE_R):
            q = [(s*.849,y+WHEEL*math.cos(i*math.pi/4),AXLE_Z+WHEEL*math.sin(i*math.pi/4)) for i in range(8)]
            f.face(q,(s,0,0),[spot(cap,.30+p[1]-y,p[2]) for p in q])
        for a,b,c,d in ((SCREEN,.13,-.296,.13),(.18,1.035,.18,1.02)):
            patch(f, [(s*.775,a,.90),(s*.775,b,.90),(s*.66,d,1.375),(s*.66,c,1.375)], (s,0,.2),window)
        f.grid([[(s*.775,y,.90),(s*.66,z,1.375)] for y,z in ((1.03,1.02),(1.776,1.37))], (s,0,.3),solid(roof),tint=BODY)
        f.grid([[(x*s,y,z) for x in (0,wide(y,z))] for y,z in ((NOSE,.744),(SCREEN,.9))], (0,0,1),hood_uv,tint=BODY)
        for y,way,uv,r,w,z in ((NOSE,-1,nose_uv,head,.34,.744),(TAIL,1,tail_uv,rear,.56,.915)):
            f.grid([[(s*x,yy,h) for x in (0,wide(y,h))] for yy,h in ((way*1.89,.27),(way*1.89,.55),(y,z))],
                   (0,way,.3),uv,tint=BODY)
            patch(f,[(s*w,y+way*.096,.58),(s*.726,y+way*.096,.58),
                     (s*.703,y+way*.023,z),(s*w,y+way*.023,z)],(0,way,.2),r)
    for y,t,way in ((SCREEN,-.30,-1),(TAIL,1.37,1)):
        patch(f,[(-.775,y,top(y)),(.775,y,top(y)),(.66,t,1.375),(-.66,t,1.375)],(0,way,1),window)
    f.grid([[(x,y,z) for x,z in ((-.66,1.375),(-.53,1.44),(.53,1.44),(.66,1.375))]
            for y in (-.30,1.37)],(0,0,1),roof_uv,tint=ROOF)
    f.grid([[(x,y,.27) for x in (-.8,.8)] for y in (-1.89,1.89)], (0,0,-1),black)
    return f


def materials():
    image = bpy.data.images.load(PNG)
    image.name = "hatchback_sheet"
    mats = {"glass": oc.mat("glass","#87a6b4",rough=.10)}
    for role,roughness in (("paint",.57),("headlight",.24),("taillight",.29)):
        mat = op.painted_material(role,image)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = roughness
        mats[role] = mat
    return mats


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
write("hatchback", parts, "Compact five-door. Salt-eaten primer wing, faded finish, stamped steel caps. 2.34 m wheelbase.")
oc.reset()
write("hatchback_far", [far()], "Single surface distant hatch with matching tint, repair, silhouette and lamps.")
