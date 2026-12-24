"""The four-door saloon again (art/sedan.py), its flat colours painted: the sample for every car to come.

Run with: python art/build.py sedan_painted
Writes mods/base/models/sedan_painted.glb and sedan_painted_far.glb, art/data/sedan_painted.json and
sedan_painted_far.json, and the two pictures art/data/sedan_painted_sheet.png (256, this car's own) and
car_shared_sheet.png (512: wheels, lamps, seats, dash, engine, underside; any car may use it).

Same front (-Y), size, 19 parts and joints as art/sedan.py, so mods/base/figures/sedan.json fits it as it is.

SURFACES. A part has one surface a role: "paint" (this car's sheet), "fittings" (the shared sheet), "glass",
"headlight", "taillight" (the shared sheet, lit by the game). 24 in all.

THE TINT MASK. The body colour, the roof colour and what takes neither share the one "paint" surface. Which is which is
in the corner colour's ALPHA: 1 takes the car's paint colour, 0.5 takes the roof colour, 0 keeps the sheet's own
colour. Every corner of a face has the same alpha, so nothing blends. The corner colour's red, green and blue are the
shade, as on the painted buildings (core/look.gd multiplies by them).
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
op.GUTTER = 4                                   # a car is swapped for its far shape before the third halving

FLOOR, SKIRT, SILL, WAIST = 0.25, 0.29, 0.62, 0.95
NOSE, SCREEN, SPLIT, REAR, TAIL = -2.05, -0.90, 0.15, 1.20, 2.05
AXLE_F, AXLE_R, AXLE_Z, WHEEL, ARCH = -1.30, 1.30, 0.34, 0.34, 0.415
LID = 0.80                                      # half width of the bonnet and the boot lid


def curve(table, v):
    """A smooth line through (at, value) pairs."""
    if v <= table[0][0]:
        return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:]):
        if v <= b:
            return p + (q - p) * (v - a) / (b - a)
    return table[-1][1]


PLAN = [(-2.05, .745), (-2.0, .815), (-1.9, .862), (-1.72, .893), (-1.4, .915), (-0.9, .925), (1.2, .925), (1.6, .913),
        (1.85, .885), (1.98, .838), (2.05, .755)]
TOP = [(-2.05, .775), (-1.75, .838), (-1.4, .89), (-0.9, .945), (1.2, .945), (1.7, .932), (2.05, .895)]


def top(y):
    return curve(TOP, y)


def wide(y, z):
    """Half the body's width at y along it and z up."""
    d = top(y) - z
    over = curve([(0, .070), (.05, .034), (.15, .011), (.32, 0)], d)
    under = curve([(.25, .042), (.31, .030), (.45, .006), (.52, 0)], z)
    return curve(PLAN, y) - max(over, under)


# ------------------------------------------------------------------------------------------ this car's own sheet
WHITE, BLACK, DIRT = "#f7f6f3", "#1b1c1f", "#8a7458"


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
        r.fill("#2a2b2f", r.box(y - .078 - off, .600, y + .078 - off, .655), .95)
        r.fill("#f8f7f4", r.box(y - .066 - off, .618, y + .066 - off, .642))
        r.shade(r.box(y - .066 - off, .610, y + .066 - off, .619), "#50525a", .9)
        r.fill("#303238", r.oval(y + .098 - off, .628, .010, .010))             # lock
    r.shade(r.box(1.66 - off, .52, 1.82 - off, .655) - r.box(1.675 - off, .535, 1.805 - off, .64), "#66686e", .8)     # fuel flap
    for _ in range(9):                                                          # small wear: stone chips and a key's scratch
        a, b = r.rng.uniform(.1, r.mw - .1), r.rng.uniform(.12, .5)
        r.shade(r.oval(a, b, .010, .007), "#6c5a50", .5)
    a = r.rng.uniform(.5, 1.0)
    r.shade(r.line(a, .47, a + .36, .50, .007), "#777980", .7)


def nose(r):
    """Half the front: x out from the middle, from the bumper's foot to the bonnet's lip."""
    Z = r.Y + FLOOR
    r.fill(WHITE)
    r.shade(1 - op.ramp(Z, .28, .40), "#9a9ba1", .7)
    r.light(((Z > .515) & (Z < .56)) * 1.0, "#ffffff", .7)
    r.shade(((Z > .57) & (Z < .60)) * 1.0, "#54565c", .85)                       # where the bumper meets the nose
    r.fill(BLACK, r.box(0, .095, .46, .172), .96)                                 # lower intake
    for z in (.114, .134, .154):
        r.fill("#4a4c52", r.box(0, z - .005, .45, z + .005), .9)
    r.fill(BLACK, r.box(.55, .092, .76, .176), .96)                              # fog lamp pocket
    r.fill("#8e9298", r.oval(.655, .134, .052, .037))
    r.fill("#e9e6d6", r.oval(.655, .134, .041, .028))
    r.light(r.oval(.645, .143, .018, .010), "#ffffff", .9)
    r.fill("#2b2c30", r.box(0, .196, .86, .212), .85)                            # bumper's rubber line
    r.fill("#0c0d0f", r.box(0, .36, .40, .50))                                   # grille: bright rim, slats, dark behind
    r.fill("#c9cbd0", r.box(0, .36, .40, .50) - r.box(0, .372, .388, .488))
    for z in (.392, .416, .440, .464):
        r.fill("#8d9097", r.box(0, z - .0075, .388, z + .0075))
        r.fill("#d5d7db", r.box(0, z + .001, .388, z + .0075))
    r.fill("#c9cbd0", r.oval(0, .43, .062, .046))                                # our badge: a kingfisher-blue lozenge, nobody's
    r.fill("#1e4f63", r.oval(0, .43, .048, .034))
    r.fill("#e8c667", r.poly([(0, .457), (.020, .430), (0, .403)]))
    r.fill("#24262a", r.box(.41, .365, .87, .515), .95)                          # the lamp's socket
    r.shade((1 - op.ramp(Z + .06 * r.noise(.15, .2), .30, .44)) * (.3 + .7 * r.noise(.05, .06)), DIRT, .5)
    for _ in range(10):
        r.shade(r.oval(r.rng.uniform(.05, .85), r.rng.uniform(.2, .54), .008, .006), "#7c6a60", .45)


def tail(r):
    Z = r.Y + FLOOR
    r.fill(WHITE)
    r.shade(1 - op.ramp(Z, .28, .42), "#9a9ba1", .75)
    r.light(((Z > .515) & (Z < .56)) * 1.0, "#ffffff", .7)
    r.shade(((Z > .57) & (Z < .60)) * 1.0, "#54565c", .85)
    r.fill("#2b2c30", r.box(0, .196, .86, .212), .85)
    r.fill(BLACK, r.box(0, .090, .66, .150), .95)                                 # valance
    r.fill("#8e9298", r.oval(.50, .120, .048, .030))                             # tail pipe
    r.fill("#070707", r.oval(.50, .120, .034, .020))
    r.fill("#26272b", r.box(0, .375, .30, .555), .92)                            # number plate's hollow and its lamp
    r.fill("#d9dadd", r.box(0, .560, .30, .585))
    r.fill("#24262a", r.box(.40, .40, .87, .60), .95)                            # the lamp's socket
    r.fill("#e8c667", r.box(.325, .47, .385, .485), .9)
    r.shade((1 - op.ramp(Z + .08 * r.noise(.15, .2), .32, .50)) * (.3 + .7 * r.noise(.05, .06)), DIRT, .6)
    r.shade(r.oval(.50, .13, .11, .05, soft=.6), "#4a443e", .7)                  # soot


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


own = op.Sheet(256, 256, seed=11, base=WHITE)
SIDE_F = own.place(216, 72, 2.25, .75, name="side, front half")
SIDE_B = own.place(184, 72, 1.95, .75, name="side, back half")
CARD = own.place(56, 72, 1.1, .70, name="inside of a door")
FRONT = own.place(88, 40, .92, .55, name="front, one half")
BACK = own.place(88, 40, .92, .68, name="back, one half")
HOOD = own.place(56, 88, LID, 1.16, name="bonnet, one half")
ROOF_ = own.place(40, 40, .72, 1.28, name="roof, one half")
BOOT = own.place(40, 40, LID, .84, name="boot lid, one half")
FARSIDE = own.place(48, 40, 2.1, .56, name="far side windows")
FARWHEEL = own.place(32, 40, .68, .68, name="far wheel")
PLATE = own.place(24, 16, .30, .15, name="number plate")
MIRROR = own.place(24, 16, .10, .08, name="mirror glass")
DARK = own.place(24, 16, .2, .2, name="black trim")
side(SIDE_F, -2.10)
side(SIDE_B, .15)
nose(FRONT)
tail(BACK)
lid(HOOD, [(.30, .06, .47, 1.12)])
lid(ROOF_, [(.60, .04, .60, 1.24)])
lid(BOOT, [(.60, .04, .56, .78)])
door_inside(CARD)
PLATE.fill("#e6e1cd")
PLATE.fill("#2c5a6c", PLATE.box(0, .118, .30, .15))
for i in range(6):
    if i != 3:
        PLATE.fill("#2a2b30", PLATE.box(.030 + i * .042, .030, .058 + i * .042, .100))
PLATE.fill("#8b8573", 1 - PLATE.box(.010, .008, .290, .142), .8)
MIRROR.fill("#26282b")
MIRROR.fill("#7f96a3", MIRROR.box(.010, .010, .090, .070))
MIRROR.light(MIRROR.line(.03, .015, .06, .068, .012), "#ffffff", .5)
DARK.fill("#232428")
DARK.mottle(.05, .05, .06, warm=False)
FARSIDE.fill("#22262b")
FARSIDE.light(FARSIDE.Y / .56 * .9, "#7f98a8", .5)
FARSIDE.fill("#141517", FARSIDE.box(.98, 0, 1.08, .56))
FARSIDE.fill("#141517", 1 - FARSIDE.box(.05, .03, 2.05, .53))
FARWHEEL.fill("#17181a")
FARWHEEL.fill("#8f949b", FARWHEEL.oval(.34, .34, .215, .215))
for k in range(5):
    a = math.tau * k / 5 + .3
    FARWHEEL.fill("#2b2d31", FARWHEEL.oval(.34 + math.cos(a) * .13, .34 + math.sin(a) * .13, .045, .045))

# ------------------------------------------------------------------------------------------ the sheet every car shares
shared = op.Sheet(512, 512, seed=23, base="#2a2a2c")


def wheel_face(r):
    c = .34
    d = ((r.X - c) ** 2 + (r.Y - c) ** 2) ** .5
    a = op.np.arctan2(r.Y - c, r.X - c)
    r.fill("#1d1e20")
    r.mottle(.1, .1, .10, warm=False)
    r.light((abs(d - .305) < .004) + (abs(d - .262) < .003), "#8a8a8c", .30)     # moulded rings on the tyre
    r.shade((d > .322) * 1.0, "#6a6a6a", .5)
    r.light(((d > .270) & (d < .297) & (op.np.sin(a * 9) > .55)) * 1.0, "#a0a0a0", .16)
    r.fill("#0e0f10", (d < .226) * 1.0)
    r.fill("#c7cad0", ((d > .196) & (d < .222)) * 1.0)                           # rim
    r.shade(((d > .196) & (d < .203)) * 1.0, "#5a5c62", .8)
    r.fill("#1a1b1e", (d < .197) * 1.0)                                          # the dark behind the spokes, a brake disc in it
    r.fill("#4d4b49", ((d < .150) & (d > .075)) * 1.0)
    for k in range(5):
        t = math.tau * k / 5 + math.pi / 2
        for s in (-1, 1):                                                       # five split spokes
            p, q = (c + math.cos(t + s * .28) * .04, c + math.sin(t + s * .28) * .04), (c + math.cos(t + s * .19) * .20, c + math.sin(t + s * .19) * .20)
            r.fill("#83878f", r.line(*p, *q, .036))
            r.fill("#ced1d6", r.line(p[0] - .003, p[1] + .004, q[0] - .003, q[1] + .004, .022))
    r.fill("#b4b8bf", r.oval(c, c, .064, .064))
    r.shade(r.oval(c, c, .046, .046) - r.oval(c, c, .040, .040), "#4c4e54", .8)
    r.fill("#1e4f63", r.oval(c, c, .026, .026))
    for k in range(5):
        t = math.tau * k / 5 + math.pi / 2 + math.pi / 5
        r.fill("#33353a", r.oval(c + math.cos(t) * .052, c + math.sin(t) * .052, .009, .009))
    r.shade((d < .222) * (.25 + .75 * r.noise(.05, .05)) * (1 - op.ramp(r.Y, .10, .52)), "#7d6850", .6)     # brake dust
    r.shade((d > .222) * op.ramp(r.noise(.06, .06), .45, .7), "#a08e74", .35)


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


def underside(r):
    """1.7 across by 4.1 along, front at the top."""
    r.fill("#2c2a29")
    r.mottle(.4, .4, .10)
    for x in (.34, 1.36):
        r.fill("#3b3937", r.box(x - .05, .1, x + .05, 4.0))
        r.shade(r.box(x + .05, .1, x + .07, 4.0), "#101010", .8)
    r.fill("#4b4a49", r.box(.60, 3.0, 1.10, 3.8))                                # sump
    r.fill("#3f3d3b", r.box(.72, 2.0, .98, 3.0))                                 # gearbox, shaft
    r.fill("#57534f", r.line(.85, .8, .85, 2.0, .07))
    r.fill("#5a5552", r.line(.1, .80, 1.6, .80, .10))                            # back axle
    r.fill("#6b5a4b", r.line(1.05, 3.1, 1.14, .5, .06))                          # exhaust
    r.fill("#75614f", r.box(1.02, .15, 1.30, .55))
    r.fill("#33312f", r.box(.40, .20, .90, .62))                                 # tank
    r.shade(op.ramp(r.noise(.3, .3), .4, .7), "#8a6f52", .5)


def plain(r, colour, amount=.08):
    r.fill(colour)
    r.mottle(.05, .05, amount)


WHEELF = shared.place(168, 168, .68, .68, name="wheel")
TREAD = shared.place(168, 24, .6, .22, name="tread")
HEAD = shared.place(136, 40, .42, .12, name="headlamp")
TAILL = shared.place(136, 56, .42, .17, name="tail lamp")
SEATB = shared.place(72, 88, .48, .60, name="seat")
BENCH = shared.place(168, 72, 1.44, .60, name="back seat")
DASH = shared.place(232, 56, 1.5, .34, name="dashboard")
DIALS = shared.place(104, 40, .35, .13, name="dials")
ENGINE = shared.place(120, 120, 1.16, 1.16, name="engine bay")
UNDER = shared.place(104, 232, 1.7, 4.1, name="underside")
CARPET = shared.place(40, 40, .4, .4, name="carpet")
LINING = shared.place(40, 40, .4, .4, name="roof lining")
LINER = shared.place(40, 40, .4, .4, name="wheel housing")
FACIA = shared.place(40, 40, .4, .4, name="dark plastic")
FABRIC = shared.place(40, 40, .4, .4, name="seat cloth")
wheel_face(WHEELF), tread(TREAD), headlamp(HEAD), taillamp(TAILL), cloth(SEATB), dash(DASH), dials(DIALS), engine(ENGINE), underside(UNDER)
cloth(BENCH)
BENCH.shade(BENCH.box(.70, 0, .74, .60), "#2f2822", .9)
plain(CARPET, "#302d2a", .16), plain(LINING, "#8d8578", .04), plain(LINER, "#1a1918", .2), plain(FACIA, "#2b2927", .08), plain(FABRIC, "#6a6259", .08)

OWN_PNG, SHARED_PNG = os.path.join(DATA, "sedan_painted_sheet.png"), os.path.join(DATA, "car_shared_sheet.png")
# this car's sheet is full to the edge, so each piece's place is written down here (left, top), not looked for
for r, x, y in ((SIDE_F, 4, 4), (PLATE, 228, 4), (MIRROR, 228, 28), (DARK, 228, 52), (SIDE_B, 4, 84), (CARD, 196, 84), (FRONT, 4, 164), (BACK, 4, 212),
                (HOOD, 100, 164), (ROOF_, 164, 164), (BOOT, 212, 164), (FARSIDE, 164, 212), (FARWHEEL, 220, 212)):
    r.rect = (x, y, r.w, r.h)
own.packed = True
own.save(OWN_PNG)
shared.save(SHARED_PNG)

# ------------------------------------------------------------------------------------------ building
SHEET_OF = {"paint": own, "fittings": shared, "headlight": shared, "taillight": shared}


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


# where a point on the car falls in the pictures
def side_uv(front):
    r, off = (SIDE_F, -2.10) if front else (SIDE_B, .15)
    return lambda p: spot(r, p[1] - off, p[2] - FLOOR)


def front_uv(p):
    return spot(FRONT, abs(p[0]), p[2] - FLOOR)


def back_uv(p):
    return spot(BACK, abs(p[0]), p[2] - FLOOR)


def flat(r, scale=1.0):
    """A plain piece: any point lands in it somewhere."""
    return lambda p: spot(r, r.mw * (.5 + .4 * math.sin(p[1] * 3 + p[0])), r.mh * (.5 + .4 * math.sin(p[2] * 5 + p[0])))


black, carpet, lining, liner, facia, fabric = (flat(r) for r in (DARK, CARPET, LINING, LINER, FACIA, FABRIC))


def arch(at, a0, a1, n):
    return [(at - math.cos(math.radians(a0 + (a1 - a0) * i / n)) * ARCH, AXLE_Z + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * ARCH) for i in range(n + 1)]


def levels(y, foot):
    t = top(y)
    return [foot, (foot + t - .15) / 2, t - .15, t - .05, t]


def skin(part, s, feet, front, shelf):
    """The body's side over a run of (y, foot): the wheel arch is the feet's line. shelf: carry it in over the top."""
    cols = []
    for y, foot in feet:
        c = [(s * wide(y, z), y, z) for z in levels(y, foot)]
        if shelf:
            c.append((s * min(LID + .006, wide(y, top(y)) - .004), y, top(y) + .004))
        cols.append(c)
    part.grid(cols, lambda q: (s, 0, .6), side_uv(front), tint=BODY)
    return cols


def flare(part, s, at, a0, a1, n, front):
    """The rolled lip that stands out round the wheel."""
    big = [(at + (y - at) * 1.115, AXLE_Z + (z - AXLE_Z) * 1.115) for y, z in arch(at, a0, a1, n)]
    rows = [[(s * (wide(y, max(z, SKIRT)) + d), y, z) for y, z in line] for line, d in ((big, -.002), (arch(at, a0, a1, n), .012))]
    part.grid(rows, (s, 0, .3), side_uv(front), tint=BODY)


def ends(part, s, feet, front, inner):
    """A door's thickness: its edges, foot and card."""
    a = [[(s * wide(y, z), y, z) for z in levels(y, foot)] for y, foot in feet]
    b = [[(s * inner, y, foot), (s * inner, y, WAIST - .005)] for y, foot in feet]
    y0, y1 = feet[0][0], feet[-1][0]
    card = lambda p: spot(CARD, 1.1 * (p[1] - y0) / (y1 - y0), p[2] - SKIRT)
    part.grid(b, (-s, 0, 0), card)
    for col, inn, way in ((a[0], b[0], -1), (a[-1], b[-1], 1)):
        part.face([col[0], col[2], col[4], inn[1], inn[0]], (0, way, 0), [black(p) for p in (col[0], col[2], col[4], inn[1], inn[0])])
    for i in range(len(feet) - 1):
        q = [a[i][0], a[i + 1][0], b[i + 1][0], b[i][0]]
        part.face(q, (0, 0, -1), [black(p) for p in q])
    q = [a[0][4], a[-1][4], b[-1][1], b[0][1]]
    part.face(q, (0, 0, 1), [black(p) for p in q])


def pane(part, pts, nx):
    """Glass, seen from both sides."""
    for way in (1, -1):
        part.grid(pts, [c * way for c in nx], lambda p: (0, 0), role="glass")


def glass_x(z):
    return .853 + (.712 - .853) * (z - WAIST) / (1.495 - WAIST)


parts = {}


def new(name, origin, parent="chassis"):
    parts[name] = Panel(name, origin, parts.get(parent))
    return parts[name]


body = new("chassis", (0, 0, FLOOR), None)

# --- nose, with the grille set back
ZN = levels(NOSE, SKIRT)
xs = [-1, -.52, 0, .52, 1]
rows = [[(c * wide(NOSE, z) if abs(c) == 1 else c * .74, NOSE - .012 * (1 - c * c), z) for c in xs] for z in (ZN[0], .58, ZN[2] + .003, .752, ZN[4])]
rows[2] = [(x, y, .612) for x, y, z in rows[2]]
body.grid(rows[:2], (0, -1, 0), black)
body.grid(rows[1:], (0, -1, .1), front_uv, tint=BODY, skip=((1, 1), (1, 2)))
g = [rows[2][1], rows[2][3], rows[3][3], rows[3][1]]
b = [(x, y + .035, z) for x, y, z in g]
body.face(b, (0, -1, 0), [front_uv(p) for p in g])
for i in range(4):
    q = [g[i], g[(i + 1) % 4], b[(i + 1) % 4], b[i]]
    body.face(q, mathutils.Vector((0, 0, .68)) - sum((mathutils.Vector((p[0], 0, p[2])) for p in q), mathutils.Vector()) / 4, [black(p) for p in q])
# --- tail
ZT = levels(TAIL, SKIRT + .02)
rows = [[(c * wide(TAIL, z) if abs(c) == 1 else c * .74, TAIL + .014 * (1 - c * c), z) for c in xs] for z in (ZT[0], .58, ZT[2], ZT[3], ZT[4])]
body.grid(rows[:2], (0, 1, 0), black)
body.grid(rows[1:], (0, 1, .1), back_uv, tint=BODY)
q = [(-.155, TAIL + .020, .665), (.155, TAIL + .020, .665), (.155, TAIL + .020, .785), (-.155, TAIL + .020, .785)]
body.face(q, (0, 1, 0), [spot(PLATE, u, v) for u, v in ((.30, 0), (0, 0), (0, .15), (.30, .15))])

for s in (1, -1):
    wing = [(NOSE, SKIRT), (-1.99, SKIRT), (-1.88, SKIRT)] + arch(AXLE_F, 0, 180, 8) + [(SCREEN + .012, SKIRT)]
    skin(body, s, wing, True, True)
    quarter = arch(AXLE_R, 74, 180, 6) + [(1.86, SKIRT), (1.98, SKIRT + .01), (TAIL, SKIRT + .02)]
    skin(body, s, quarter, False, True)
    flare(body, s, AXLE_F, 0, 180, 8, True)
    flare(body, s, AXLE_R, 74, 180, 6, False)
    q = [(s * wide(SCREEN + .012, z), SCREEN + .012, z) for z in levels(SCREEN, SKIRT)[::2]] + [(s * .80, SCREEN + .012, top(SCREEN)), (s * .80, SCREEN + .012, SKIRT)]
    body.face(q, (0, 1, 0), [black(p) for p in q])
    # wheel housings: the rolled lip and the dark inside
    for at, a0, foot in ((AXLE_F, 0, True), (AXLE_R, 0, False)):
        rim = arch(at, 0, 180, 8) if foot else arch(at, 0, 71, 4) + arch(at, 74, 180, 6)
        lip = lambda y, z: s * (wide(y, z) + .010)
        body.grid([[(lip(y, z), y, z) for y, z in rim], [(s * .60, y, z) for y, z in rim]],
                  lambda q: mathutils.Vector((0, at, AXLE_Z)) - mathutils.Vector((0, (q[0][1] + q[1][1]) / 2, (q[0][2] + q[1][2]) / 2)), liner, "fittings")
        q = [(s * .60, y, z) for y, z in rim]
        body.face(q, (s, 0, 0), [liner(p) for p in q], "fittings")
    # sill under the doors
    q = [(.885, FLOOR), (.90, .31), (.875, .40), (.78, .40), (.78, .30)]
    a, b = ([(s * x, y, z) for x, z in q] for y in (AXLE_F + ARCH, AXLE_R - ARCH))
    body.grid([a, b], lambda f: (s * (sum(p[0] * s for p in f) / 4 - .83), 0, sum(p[2] for p in f) / 4 - .33), carpet, "fittings")
    # the post between the doors, in black, foot to roof
    lo = [(s * x, y, .40) for x, y in ((.862, .115), (.862, .185), (.80, .185), (.80, .115))]
    hi = [(s * x, y, .955) for x, y in ((.838, .120), (.838, .180), (.78, .180), (.78, .120))]
    up = [(s * x, y, 1.50) for x, y in ((.700, .125), (.700, .175), (.66, .175), (.66, .125))]
    body.slab(lo, hi, black, skip="nf")
    body.slab(hi, up, black, skip="nf")
    # screen pillars, and a broad back one
    roof_uv = lambda p: spot(ROOF_, .30 + abs(p[0]) * .2, .6 + p[1] * .1)
    lo = [(s * x, y, .945) for x, y in ((.850, -.905), (.850, -.835), (.775, -.845), (.785, -.915))]
    hi = [(s * x, y, 1.50) for x, y in ((.705, -.345), (.705, -.270), (.640, -.285), (.645, -.355))]
    body.slab(lo, hi, roof_uv, tint=ROOF, skip="nf")
    lo = [(s * x, y, .945) for x, y in ((.852, .985), (.848, 1.290), (.765, 1.245), (.79, .985))]
    hi = [(s * x, y, 1.50) for x, y in ((.705, .740), (.700, .925), (.635, .905), (.64, .740))]
    body.slab(lo, hi, roof_uv, tint=ROOF, skip="nf")
    lo[0], lo[1] = [(p[0] + s * .001, p[1], p[2]) for p in lo[:2]]

# --- engine bay and boot, seen with their lids off
for y0, y1, low, uv in ((NOSE + .012, SCREEN + .01, .58, None), (REAR + .02, TAIL - .012, .46, carpet)):
    front = uv is None
    uv = uv or (lambda p: spot(ENGINE, p[0] + .58, 1.16 * (p[1] - y0) / (y1 - y0)))
    mid = (y0 + y1) / 2
    ring = [(-.58, y0), (.58, y0), (.58, y1), (-.58, y1)]
    drop = lambda y: top(y) - (.05 if front else .04)
    body.face([(x, y, low) for x, y in ring], (0, 0, 1), [uv((x, y, 0)) for x, y in ring], "fittings")
    for i in range(4):
        (xa, ya), (xb, yb) = ring[i], ring[(i + 1) % 4]
        q = [(xa, ya, low), (xb, yb, low), (xb, yb, drop(yb)), (xa, ya, drop(ya))]
        body.face(q, (-(xa + xb), mid - (ya + yb) / 2, 0), [liner(p) for p in q], "fittings")
    for s in (1, -1):
        body.grid([[(s * .58, y, drop(y)), (s * (min(LID + .006, wide(y, top(y)) - .006)), y, top(y) - .002)] for y in (y0, mid, y1)], (0, 0, 1), liner, "fittings")
q = [(-.24, -1.78, .58), (.24, -1.78, .58), (.24, -1.12, .58), (-.24, -1.12, .58)]
body.slab(q, [(x * .9, y, .755) for x, y, z in q], lambda p: spot(ENGINE, p[0] + .58, 1.16 * (p[1] - NOSE) / 1.16), "fittings", skip="n")

# --- under, floor, bulkheads, shelf
q = [(-.86, NOSE + .03, FLOOR + .03), (.86, NOSE + .03, FLOOR + .03), (.86, TAIL - .03, FLOOR + .03), (-.86, TAIL - .03, FLOOR + .03)]
y_in = (AXLE_F + ARCH, AXLE_R - ARCH)
for w, a, b in ((.60, NOSE + .02, y_in[0]), (.885, *y_in), (.60, y_in[1], TAIL - .02)):
    q = [(-w, a, FLOOR), (w, a, FLOOR), (w, b, FLOOR), (-w, b, FLOOR)]
    body.face(q, (0, 0, -1), [spot(UNDER, p[0] + .85, 4.1 - (p[1] + 2.05)) for p in q], "fittings")
for s in (1, -1):                                                               # the pan beside it, ahead of the front wheels and behind the back ones
    for y0, y1 in ((NOSE + .03, AXLE_F - ARCH), (AXLE_R + ARCH, TAIL - .03)):
        q = [(s * .60, y0, FLOOR), (s * .72, y0, .30), (s * .885, y1, .30), (s * .60, y1, FLOOR)] if y0 < 0 else \
            [(s * .60, y0, FLOOR), (s * .885, y0, .30), (s * .73, y1, .30), (s * .60, y1, FLOOR)]
        body.face(q, (0, 0, -1), [liner(p) for p in q], "fittings")
q = [(-.79, SCREEN + .02, .36), (.79, SCREEN + .02, .36), (.79, .88, .36), (-.79, .88, .36)]
body.face(q, (0, 0, 1), [carpet(p) for p in q], "fittings")
q = [(-.80, SCREEN + .02, .36), (.80, SCREEN + .02, .36), (.80, SCREEN + .02, .945), (-.80, SCREEN + .02, .945)]
body.face(q, (0, 1, 0), [carpet(p) for p in q], "fittings")
q = [(-.85, .88, .36), (.85, .88, .36), (.85, .88, .945), (-.85, .88, .945)]
body.face(q, (0, -1, 0), [fabric(p) for p in q], "fittings")
q = [(-.85, .88, .945), (.85, .88, .945), (.80, REAR + .03, .945), (-.80, REAR + .03, .945)]
body.face(q, (0, 0, 1), [facia(p) for p in q], "fittings")
q = [(-.80, -.955, .940), (.80, -.955, .940), (.80, -.84, .950), (-.80, -.84, .950)]
body.face(q, (0, 0, 1), [black(p) for p in q])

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

# --- roof: rounded to its rails
across = [-.712, -.672, -.50, 0, .50, .672, .712]


def roof_at(x, y):
    e = abs(x) / .712
    fall = .006 * e ** 2 + (.045 if e > .99 else .012 if e > .9 else 0)
    return 1.543 - fall - .10 * max(0, abs(y - .26) - .30) ** 2 * 1.0


ys = [-.37, -.30, 0.0, .55, .88, .955]
rows = []
for y in ys:
    r = []
    for x in across:
        e = abs(x) / .712
        yy = y + (.045 * e ** 2 if y < -.3 else -.035 * e ** 2 if y > .9 else 0)
        r.append((x * (1 - .012 * (abs(y - .26) > .5)), yy, roof_at(x, y) - (.030 if y in (ys[0], ys[-1]) else 0)))
    rows.append(r)
body.grid(rows, (0, 0, 1), lambda p: spot(ROOF_, abs(p[0]), p[1] + .37), tint=ROOF)
for r, w in ((rows[0], -1), (rows[-1], 1)):                                     # the roof's lip over each screen
    a, b, m = r[0], r[-1], r[3]
    q = [a, m, b, (b[0], b[1] - w * .04, 1.480), (a[0], a[1] - w * .04, 1.480)]
    body.face(q, (0, w, -.3), [black(p) for p in q])
q = [(-.70, -.32, 1.488), (.70, -.32, 1.488), (.70, .92, 1.488), (-.70, .92, 1.488)]
body.face(q, (0, 0, -1), [lining(p) for p in q], "fittings")

# --- bonnet and boot lid
across = [-LID, -.72, -.42, 0, .42, .72, LID]
for name, joint, ys, r_, crown in (("bonnet", (0, SCREEN - .02, WAIST), [NOSE - .008, -2.0, -1.75, -1.4, SCREEN - .05], HOOD, .036),
                                   ("boot", (0, REAR + .02, WAIST), [REAR + .035, 1.55, 1.93, TAIL + .008], BOOT, .026)):
    p_ = new(name, joint)
    rows = []
    y_lo, y_hi = ys[0], ys[-1]
    for y in ys:
        r = []
        for x in across:
            e = abs(x) / LID
            lip = y in (NOSE - .008, TAIL + .008)
            ox = min(abs(x), wide(max(NOSE, min(TAIL, y)), top(y)) - .012) * (1 if x > 0 else -1)
            yy = y + (.030 if y < 0 else -.030) * e ** 3 * (lip or y == -2.0)
            r.append((ox, yy, top(y) + .006 + (crown * (1 - e ** 2.4) - (.0 if e < 1 else .004)) * (.35 if lip else 1)))
        rows.append(r)
    uv = lambda p: spot(r_, abs(p[0]) * LID / LID, (r_.mh) * (p[1] - y_lo) / (y_hi - y_lo))
    p_.grid(rows, (0, 0, 1), uv, tint=BODY)
    low = [[(x, y, z - .035) for x, y, z in (r[0], r[3], r[-1])] for r in (rows[0], rows[2], rows[-1])]
    p_.grid(low, (0, 0, -1), black)
    for r, lo, w in ((rows[0], low[0], -1), (rows[-1], low[-1], 1)):
        q = [r[0], r[2], r[3], r[4], r[6], lo[2], lo[0]]
        p_.face(q, (0, w, 0), [uv(p) for p in q], tint=BODY)

# --- screens, bowed
for name, joint, y0, y1, w0, w1, bow in (("windscreen", (0, SCREEN, WAIST), -.885, -.335, .785, .650, -.055), ("rear_window", (0, REAR, WAIST), 1.225, .915, .765, .640, .045)):
    p_ = new(name, joint)
    rows = [[(c * w, y + bow * (1 - c * c) * k, z) for c in (-1, -.5, 0, .5, 1)] for w, y, z, k in ((w0, y0, .953, 1), (w1, y1, 1.492, .6))]
    pane(p_, rows, (0, -1 if bow < 0 else 1, .5))

# --- doors
for s, n in ((1, "l"), (-1, "r")):
    for name, feet, t0, t1 in (("door_f" + n, [(SCREEN + .024, SKIRT), (SPLIT - .008, SKIRT)], -.285, .130),
                               ("door_r" + n, [(SPLIT + .008, SKIRT)] + arch(AXLE_R, 0, 71, 4), .170, .765)):
        front = name[5] == "f"
        d = new(name, (s * .90, feet[0][0] - .004 if front else .17, SILL))
        skin(d, s, feet, front, False)
        ends(d, s, feet, front, .845)
        if not front:
            flare(d, s, AXLE_R, 0, 71, 4, False)
        y0, y1 = feet[0][0] + .004, feet[-1][0] - .004
        if not front:
            y1 -= .185                                                          # the back pillar is broad: the window stops at it
        o = [(y0, .945), (y1, .945), (t1, 1.495), (t0, 1.495)]
        c = (sum(p[0] for p in o) / 4, 1.22)
        i_ = [(y0 + .050, .972), (y1 - .030, .972), (t1 - .024, 1.468), (t0 + .010, 1.468)] if front else \
             [(y0 + .030, .972), (y1 - .045, .972), (t1 - .020, 1.468), (t0 + .024, 1.468)]
        for off, way in ((.004, s), (-.022, -s)):
            for k in range(4):
                q = [o[k], o[(k + 1) % 4], i_[(k + 1) % 4], i_[k]]
                q = [(s * (glass_x(z) + off), y, z) for y, z in q]
                d.face(q, (way, 0, 0), [black(p) for p in q])
        g = [(s * (glass_x(z) - .008), y, z) for y, z in i_]
        pane(d, [[g[0], g[1]], [g[3], g[2]]], (s, 0, .3))
        if front:                                                               # mirror
            a = [(s * x, y, z) for x, y, z in ((.880, -.755, .985), (1.012, -.745, .990), (1.020, -.750, 1.085), (.895, -.760, 1.080))]
            b = [(s * x, y, z) for x, y, z in ((.890, -.810, 1.000), (.985, -.805, 1.005), (.990, -.805, 1.065), (.900, -.810, 1.065))]
            d.slab(a, b, lambda p: spot(HOOD, .3, .5), tint=BODY, skip="n")
            d.face(a, (0, 1, 0), [spot(MIRROR, u, v) for u, v in ((0, 0), (.1, 0), (.1, .08), (0, .08))])
            q = [(s * x, y, z) for x, y, z in ((.855, -.80, .950), (.93, -.79, .990), (.93, -.755, .990), (.855, -.745, .950))]
            d.face(q, (0, 0, 1), [black(p) for p in q])
            d.face(q, (0, 0, -1), [black(p) for p in q])

# --- lamps, wrapped a little round the corners
for s, n in ((1, "l"), (-1, "r")):
    for name, joint, y, w, z0, z1, r_, role in (("headlight_" + n, (s * .62, NOSE, .70), NOSE, -1, .622, .748, HEAD, "headlight"),
                                                ("taillight_" + n, (s * .62, TAIL, .74), TAIL, 1, .660, .835, TAILL, "taillight")):
        p_ = new(name, joint)
        plan = [(.415, y + w * .026), (.62, y + w * .024), (.755, y + w * .010), (.822, y - w * .045)]
        rear = [(.415, y + w * .002), (.62, y + w * .002), (.735, y - w * .004), (.800, y - w * .060)]
        run = [0, .205, .345, .42]
        out = [[(s * x, yy, z) for x, yy in plan] for z in (z0, z1)]
        inn = [[(s * x, yy, z) for x, yy in rear] for z in (z0 - .004, z1 + .004)]
        for i in range(3):
            q = [out[0][i], out[0][i + 1], out[1][i + 1], out[1][i]]
            p_.face(q, (s * .3, w, 0), [spot(r_, u, v) for u, v in ((run[i], 0), (run[i + 1], 0), (run[i + 1], r_.mh), (run[i], r_.mh))], role)
            for j, up in ((0, -1), (1, 1)):
                q = [out[j][i], out[j][i + 1], inn[j][i + 1], inn[j][i]]
                p_.face(q, (0, 0, up), [spot(r_, .004, .004)] * 4, role)
        for i, way in ((0, -s), (3, s)):
            q = [out[0][i], out[1][i], inn[1][i], inn[0][i]]
            p_.face(q, (way, 0, 0), [spot(r_, .004, .004)] * 4, role)

# --- bumpers, round the corners to the wheel
for name, joint, w, pts, uv, low in (
        ("bumper_f", (0, NOSE - .07, .42), -1, [(0, 2.180), (.42, 2.172), (.70, 2.140), (.845, 2.060), (.915, 1.930), (.922, 1.740)], front_uv, 0),
        ("bumper_r", (0, TAIL + .07, .42), 1, [(0, 2.199), (.42, 2.190), (.70, 2.155), (.845, 2.070), (.912, 1.930), (.920, 1.740)], back_uv, 0)):
    p_ = new(name, joint)
    line = [(-x, w * y) for x, y in pts[:0:-1]] + [(x, w * y) for x, y in pts]
    inward = []
    for i, (x, y) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        nx, ny = -(b[1] - a[1]), b[0] - a[0]
        if nx * -x + ny * -y < 0:
            nx, ny = -nx, -ny
        k = math.hypot(nx, ny)
        inward.append((nx / k, ny / k))
    at = lambda i, off, z: (line[i][0] + inward[i][0] * off, line[i][1] + inward[i][1] * off, z)
    sect = [(.055, .290), (0, .365), (0, .525), (.022, .565), (.105, .580)]
    for i in range(len(line) - 1):
        turned = max(abs(line[i][0]), abs(line[i + 1][0])) > .85
        u = side_uv(w < 0) if turned else uv
        rows = [[at(i, o, z), at(i + 1, o, z)] for o, z in sect]
        way = (-inward[i][0] - inward[i + 1][0], -inward[i][1] - inward[i + 1][1], .2)
        p_.grid(rows, way, u, tint=BODY)
        q = [at(i, .105, .580), at(i + 1, .105, .580), at(i + 1, .055, .290), at(i, .055, .290)]
        p_.face(q, (-way[0], -way[1], 0), [black(p) for p in q])
    if w < 0:
        q = [(-.15, -2.187, .462), (.15, -2.187, .462), (.15, -2.187, .562), (-.15, -2.187, .562)]
        p_.face(q, (0, -1, 0), [spot(PLATE, u, v) for u, v in ((0, 0), (.30, 0), (.30, .15), (0, .15))])
        for s in (1, -1):                                                       # fog lamps on faces of their own, or the body's colour would tint them
            q = [(s * x, y, z) for x, y, z in ((.560, -2.168, .366), (.745, -2.128, .366), (.745, -2.128, .422), (.560, -2.168, .422))]
            p_.face(q, (0, -1, 0), [front_uv(p) for p in q])

# --- wheels
SIDES = 16
for s, n in ((1, "l"), (-1, "r")):
    for e, y in (("f", AXLE_F), ("r", AXLE_R)):
        p_ = new("wheel_" + e + n, (s * .80, y, AXLE_Z))
        rings = [[(s * (.80 + dx), y + math.cos(math.tau * (i + .5) / SIDES) * r, AXLE_Z + math.sin(math.tau * (i + .5) / SIDES) * r) for i in range(SIDES)]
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


# ------------------------------------------------------------------------------------------ out
def materials():
    im = {own: bpy.data.images.load(OWN_PNG), shared: bpy.data.images.load(SHARED_PNG)}
    im[own].name, im[shared].name = "sedan_painted_sheet", "car_shared_sheet"
    out = {}
    for role, rough in (("paint", .38), ("fittings", .85), ("headlight", .25), ("taillight", .28)):
        out[role] = op.painted_material(role, im[SHEET_OF[role]])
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


def far():
    """The same outline on this car's own sheet: one surface."""
    f = Panel("sedan_painted_far", (0, 0, 0))
    ys = [-2.17, -2.02, -1.55, SCREEN, SPLIT, REAR, 1.80, 2.02, 2.19]
    half = lambda y, z: (curve([(-2.17, .70), (-2.02, .86)], y) if y < -1.9 else curve([(2.02, .86), (2.19, .70)], y) if y > 1.9 else curve(PLAN, y)) - (.07 if z > .8 else .02 if z < .4 else 0)
    high = lambda y: top(y) if abs(y) < 2.1 else .57
    for s in (1, -1):
        for a, b in ((0, 5), (4, 9)):
            rows = [[(s * half(y, z), y, z) for y in ys[a:b]] for z in (.27, .55)] + [[(s * (half(y, .9)), y, high(y)) for y in ys[a:b]]]
            f.grid(rows, (s, 0, .2), side_uv(a == 0), tint=BODY)
        for y in (AXLE_F, AXLE_R):
            q = [(s * .932, y + math.cos(math.tau * (i + .5) / 8) * .345, AXLE_Z + .005 + math.sin(math.tau * (i + .5) / 8) * .345) for i in range(8)]
            f.face(q, (s, 0, 0), [spot(FARWHEEL, .34 + p[1] - y, p[2] - .005) for p in q])
        q = [(s * .855, SCREEN, .945), (s * .855, REAR, .945), (s * .70, .90, 1.50), (s * .70, -.33, 1.50)]
        f.face(q, (s, 0, 0), [spot(FARSIDE, p[1] + .9, p[2] - .945) for p in q])
    t = lambda p: spot(ROOF_, abs(p[0]) * .7, .6)
    for a, b, uv in ((0, 4, lambda p: spot(HOOD, abs(p[0]) * .9, .97 * (p[1] + 2.17) / 1.27)), (5, 9, lambda p: spot(BOOT, abs(p[0]) * .9, .84 * (p[1] - 1.2)))):
        f.grid([[(c * half(y, .9), y, high(y) + (.03 * (c == 0) if abs(y) < 2.1 else 0)) for c in (-1, 0, 1)] for y in ys[a:b]], (0, 0, 1), uv, tint=BODY)
    for y, w, uv in ((ys[0], -1, front_uv), (ys[-1], 1, back_uv)):
        q = [(-.68, y, .27), (.68, y, .27), (.68, y, .57), (-.68, y, .57)]
        f.face(q[:1] + [(0, y, .27)] + [(0, y, .57)] + q[3:], (0, w, 0), [uv(p) for p in q[:1] + [(0, y, .27)] + [(0, y, .57)] + q[3:]], tint=BODY)
        f.face([(0, y, .27)] + q[1:3] + [(0, y, .57)], (0, w, 0), [uv(p) for p in [(0, y, .27)] + q[1:3] + [(0, y, .57)]], tint=BODY)
    for y0, y1, w in ((SCREEN, -.33, -1), (REAR, .90, 1)):
        q = [(-.855, y0, .945), (.855, y0, .945), (.70, y1, 1.50), (-.70, y1, 1.50)]
        f.face(q, (0, w, .5), [spot(FARSIDE, .5 + p[0] * .4, p[2] - .945) for p in q])
    f.grid([[(-.70, y, 1.50), (-.60, y, 1.535), (.60, y, 1.535), (.70, y, 1.50)] for y in (-.33, .90)], (0, 0, 1), t, tint=ROOF)
    q = [(-.88, -2.1, .27), (.88, -2.1, .27), (.88, 2.1, .27), (-.88, 2.1, .27)]
    f.face(q, (0, 0, -1), [black(p) for p in q])
    return f


oc.reset()
rec = write("sedan_painted", list(parts.values()), "The saloon on two painted sheets: its own 256 and the 512 every car shares. Same 19 parts and joints as sedan.")
print("OC_BUILD   size %s, %s" % (rec["size_m"], ", ".join("%s %d" % (p["name"], p["triangles"]) for p in rec["parts"])))
oc.reset()
write("sedan_painted_far", [far()], "The painted saloon from far off: one surface, this car's own sheet. Not wired up.")
