"""The five-door wagon: the painted saloon's body (art/sedan_painted.py) with its roof carried to the tail, a quarter
window each side, a sloped tailgate with its glass, a load floor behind the back seat and a roof rack.

Run with: python art/build.py wagon_painted
Writes mods/base/models/wagon_painted.glb, art/data/wagon_painted.json and its own picture
art/data/wagon_painted_sheet.png. Wheels, lamps, seats and engine are the shared sheet the saloon's script writes
(art/data/car_shared_sheet.png), painted and saved here the same way, stroke for stroke.

The same 19 part names and wheels as the saloon, with 340 mm added behind the axle, so what a saloon can lose a wagon can: "boot" is the tailgate's
lower panel and "rear_window" its glass.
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
    r.fill("#0c0d0f", r.oval(0, .43, .37, .062))                               # one wide oval mouth, a bright lip under it
    for z in (.412, .436):
        r.fill("#55585e", r.box(0, z - .005, .31, z + .005), .9)
    r.fill("#c9cbd0", r.box(0, .368, .24, .378), .8)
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

OWN_PNG, SHARED_PNG = os.path.join(DATA, "wagon_painted_sheet.png"), os.path.join(DATA, "car_shared_sheet.png")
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
mid = [((b[0][0] + b[1][0]) / 2, b[0][1], b[0][2]), ((b[3][0] + b[2][0]) / 2, b[3][1], b[3][2])]
for q in ([b[0], mid[0], mid[1], b[3]], [mid[0], b[1], b[2], mid[1]]):      # in two halves: the front's picture is mirrored
    body.face(q, (0, -1, 0), [front_uv(p) for p in q], tint=BODY)
for i in range(4):
    q = [g[i], g[(i + 1) % 4], b[(i + 1) % 4], b[i]]
    body.face(q, mathutils.Vector((0, 0, .68)) - sum((mathutils.Vector((p[0], 0, p[2])) for p in q), mathutils.Vector()) / 4, [black(p) for p in q])
# --- tail
ZT = levels(TAIL, SKIRT + .02)
rows = [[(c * wide(TAIL, z) if abs(c) == 1 else c * .74, TAIL + .014 * (1 - c * c), z) for c in xs] for z in (ZT[0], .58, ZT[2], ZT[3], ZT[4])]
# Leave the center clear for the removable boot. Keep the two lamp pockets, with
# a 3 mm overlap behind its edges. Only the boot carries the plate and recess.
JAMB = .397
jamb_y = TAIL + .014 * (1 - (JAMB / .74) ** 2)
jamb_top = TAIL + .032 * (1 - (JAMB / .685) ** 2)
# Both the threshold and the lower valance share this break line.
rows[1][1], rows[1][-2] = (-JAMB, jamb_y, .58), (JAMB, jamb_y, .58)
body.grid(rows[:2], (0, 1, 0), black)
for s in (1, -1):
    edge = [(s * JAMB, jamb_y, row[-1][2]) for row in rows[1:]]
    wing = [row[-1 if s > 0 else 0] for row in rows[1:]]
    body.grid([edge, wing], (0, 1, .1), back_uv, tint=BODY)
    # Turn the jamb into the cargo liner and join the sloping window gasket.
    edge.insert(1, (s * JAMB, jamb_y, .62))
    edge.append((s * JAMB, jamb_top, .943))
    inner = [(x, TAIL - .03, z) for x, y, z in edge[1:]]
    body.grid([edge[1:], inner], (-s, 0, 0), facia, "fittings")
    body.grid([inner, [(s * .80, y, z) for x, y, z in inner]], (0, -1, 0), facia, "fittings")
    # Cover the top of each pocket from the liner to the existing rear-quarter trim.
    rim = [(s * x, TAIL + .032 * (1 - (x / .685) ** 2), .943) for x in (JAMB, .50, .62, .685)]
    body.grid([rim, [(x, TAIL - .03, z) for x, y, z in rim]], (0, 0, 1), facia, "fittings")

# A shallow metal threshold beneath the removable panel. The carpet reaches
# its inner lip, leaving the opening above .62 m free in both directions.
lip = [(x, TAIL - .002, .62) for x, y, z in rows[1][1:4]]
body.grid([[(x, TAIL - .03, z) for x, y, z in lip], lip], (0, 0, 1), carpet, "fittings")
body.grid([lip, [(x, TAIL - .001, .598) for x, y, z in lip],
           [(x, y, .594) for x, y, z in rows[1][1:4]], rows[1][1:4]],
          (0, 1, .5), black)
for x, y, z in (lip[0], lip[-1]):
    q = [(x, y, z), (x, TAIL - .001, .598), (x, jamb_y, .594), (x, jamb_y, .62)]
    body.face(q, (-x, 0, 0), [facia(p) for p in q], "fittings")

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
    body.slab(lo, hi, black, skip="nf")

# --- engine bay and boot, seen with their lids off
for y0, y1, low, uv in ((NOSE + .012, SCREEN + .01, .58, None),):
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

# Carpet runs between two pressed rear wheel housings. The arch liner below
# faces the tire. Give the cargo side its own inward wall and rolled shoulder.
tub_inner, tub_roll = .565, .635
profile = [(-.36, .620), (-.275, .745), (-.15, .835), (0., .868),
           (.15, .835), (.275, .745), (.36, .620)]
crown = [(AXLE_R + offset, z) for offset, z in profile]
load_x = (-.80, -tub_inner, tub_inner, .80)
load_y = (.88, crown[0][0], crown[-1][0], TAIL - .03)
body.grid([[(x, y, .62) for x in load_x] for y in load_y], (0, 0, 1), carpet,
          "fittings", skip=((1, 0), (1, 2)))
for s in (1, -1):
    cheek = [(s * tub_inner, y, max(.62, z - .035)) for y, z in crown]
    roll = [(s * (tub_roll if z > .62 else tub_inner), y, z) for y, z in crown]
    top_edge = [(s * .80, y, z) for y, z in crown]
    body.face(cheek, (-s, 0, 0), [facia(p) for p in cheek], "fittings")
    body.grid([cheek, roll, top_edge], (-s, 0, 1), carpet, "fittings")
    # Fit the quarter trim to the crown, leaving the tire cavity open below.
    trim = [(s * .80, .88, .62)] + top_edge + [(s * .80, TAIL - .03, .62)]
    body.grid([trim, [(x, y, .945) for x, y, z in trim]], (-s, 0, 0), facia, "fittings")
# Back of the bench, visible from the open load bay. The original bulkhead faces forward.
q = [(-.80, .88, .62), (.80, .88, .62), (.80, .97, .945), (-.80, .97, .945)]
body.face(q, (0, 1, 0), [fabric(p) for p in q], "fittings")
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

# --- bonnet and boot lid
across = [-LID, -.72, -.42, 0, .42, .72, LID]
for name, joint, ys, r_, crown in (("bonnet", (0, SCREEN - .02, WAIST), [NOSE - .008, -2.0, -1.75, -1.4, SCREEN - .05], HOOD, .036),
                                   ):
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

p_ = new("boot", (0, TAIL, WAIST))                                               # the tailgate under its glass
rows = [[(x, TAIL + .030 + .010 * (1 - (x / .40) ** 2), z) for x in (-.40, -.22, 0, .22, .40)] for z in (.600, .760, .945)]
p_.grid(rows, (0, 1, .1), back_uv, tint=BODY)
# Give the loose hatch its own inside and wrap all four edges, following the
# crown of the pressing. Use the existing dark trim on its single paint surface.
inside = [[(x, TAIL, z) for x, y, z in row] for row in rows]
p_.grid(inside, (0, -1, 0), black)
for i, s in ((0, -1), (-1, 1)):
    p_.grid([rows[i], inside[i]], (0, 0, s), black)
    p_.grid([[a[i], b[i]] for a, b in zip(rows, inside)], (s, 0, 0), black)
q = [(-.155, TAIL + .048, .665), (.155, TAIL + .048, .665), (.155, TAIL + .048, .785), (-.155, TAIL + .048, .785)]
p_.face(q, (0, 1, 0), [spot(PLATE, u, v) for u, v in ((.30, 0), (0, 0), (0, .15), (.30, .15))])

# --- screens, bowed
for name, joint, y0, y1, w0, w1, bow in (("windscreen", (0, SCREEN, WAIST), -.885, -.335, .785, .650, -.055), ("rear_window", (0, 2.0, WAIST), 2.035, 1.815, .745, .638, .045)):
    p_ = new(name, joint)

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
# OC-092. In metres, nose at negative Y. The lower body is stock through the fuel flap.
EXTRA_TAIL = 0.34
TAIL_PARTS = ("taillight_l", "taillight_r", "boot", "rear_window", "bumper_r")


def estate_lower(name, xyz):
    x, y, z = xyz
    if name == "chassis" or name == "bumper_r":
        y += EXTRA_TAIL * max(0., min(1., (y - 1.8601) / .117))
    elif name in TAIL_PARTS:
        y += EXTRA_TAIL
    return x, y, z


def estate_panels(emit):
    """Emit triangles for the upper body and the separate doors and breakable glass."""
    e = EXTRA_TAIL
    C = "chassis"

    def mix(a, b, t):
        return tuple(x + t * (y - x) for x, y in zip(a, b))

    def panel(points, way, mat="trim", name=C):
        for k in range(1, len(points) - 1):
            emit(name, mat, (points[0], points[k], points[k+1]), way)

    def strip(a, b, way, mat="trim", name=C):
        assert len(a) == len(b)
        for i in range(len(a)-1):
            panel((a[i], a[i+1], b[i+1], b[i]), way, mat, name)

    # A swept windshield header, a long near-level load area, then the hatch radius.
    # The longitudinal sections are shared with the upper window rails.
    stations = [(-.524, 1.396, .045), (-.449, 1.443, .035), (-.352, 1.482, .023),
                (-.230, 1.505, .016), (-.070, 1.523, .0), (.203, 1.529, .0),
                (.520, 1.531, .0), (.901, 1.530, .0), (1.260+e, 1.526, .0),
                (1.505+e, 1.514, -.005), (1.665+e, 1.494, -.012),
                (1.778+e, 1.459, -.024), (1.862+e, 1.405, -.039),
                (1.916+e, 1.344, -.052)]
    waist = .943
    def side(z):
        return .858 - .363 * (z-waist)

    def section(y, z, bow, t):
        return side(z-.103)*t, y + bow*t*t, z - .035*t*t - .068*t**10

    tx = (0., .29, .55, .73, .83, .90, .955, .986, 1.)
    ts = tuple(-x for x in tx[:0:-1]) + tx
    rows = [[section(y,z,bow,t) for t in ts] for y,z,bow in stations]
    ceiling = [[(x,y,z-.021) for x,y,z in row] for row in rows]
    for a, b in zip(rows, rows[1:]):
        strip(a, b, (0,0,1), "roof")
    for a, b in zip(ceiling, ceiling[1:]):
        strip(a, b, (0,0,-1), "lining")

    # Windshield and liftglass have independent pivots. Trim stays attached when broken.
    for i, k, tag, w, y0, bow in [(0, -1, "windscreen", .785, -.885, -.055),
                                    (-1, 1, "rear_window", .685, 2.05+e, .032)]:
        top = rows[i]
        base = [(w*t, y0+bow*(1-t*t), waist) for t in ts]
        way = (0,k,.45)
        mid = [mix(a,b,.43) for a,b in zip(base,top)]
        mid = [(x+.013*t, y+.020*k*(1-t*t), z) for (x,y,z),t in zip(mid,ts)]
        low = [mix(a,b,.049) for a,b in zip(base,mid)]
        high = [mix(a,b,.893 - .40*t**14) for a,b,t in zip(mid,top,ts)]
        strip(base,low,way)
        strip(high,top,way)
        strip(top,ceiling[i],(0,k,0))
        for a,b in ((low,mid),(mid,high)):
            strip(a[2:-2],b[2:-2],way,"glass",tag)
            for sl in (slice(0,3),slice(-3,None)):
                strip(a[sl],b[sl],way,"roof")
        for s, j in ((-1,0),(1,-1)):
            corner = (s*.858,-.899,waist) if i==0 else (s*.768,1.98+e,waist)
            strip([base[j],mid[j],top[j]],[corner,mix(corner,top[j],.43),top[j]],(s,k,.25),"roof")

    for s, suffix in ((1,"l"), (-1,"r")):
        way = (s,0,.28)
        # Project all side glazing and its reveals into a single sloping plane.
        def p(v):
            y,z=v
            relief = max(0.,min(1.,(1.210-z)/.267))
            taper = .018*max(0,min(1,(y-(1.26+e))/.46)) + .072*max(0,min(1,(y-(1.72+e))/.26))
            return (s*(side(z)-relief*taper), y, z)
        def sidefill(loop, mat="trim", name=C):
            panel([p(v) for v in loop], way, mat, name)

        rim = [r[-1][1:] for r in rows]
        under = [(y,z-.026) for y,z in rim]
        strip(list(map(p,rim)),list(map(p,under)),way,"roof")
        strip([r[-1] if s>0 else r[0] for r in ceiling],list(map(p,under)),(-s,0,0))
        # Side boundaries meet at identical coordinates even when the quarter is longer.
        af,bf,br,cr,cq,dq = -.828,.137,.163,.960,.990,1.906+e
        i,j = 5,7
        def line(k,d):
            y,z=under[k]
            return (y+d,z)
        sidefill([(-.899,waist),(af,waist),line(0,.058),under[0],rim[0]],"roof")
        sidefill([(bf,waist),(br,waist),line(i,.015),line(i,-.015)])
        sidefill([(cr,waist),(cq,waist),line(j,.017),line(j,-.017)])
        sidefill([(dq,waist),(1.98+e,waist),rim[-1],under[-1],line(-1,-.069)],"roof")

        for ks, offsets in [([0,1,2,3],[.058,.054,.035,0]),([-4,-3,-2,-1],[0,-.025,-.052,-.069])]:
            strip([p(under[k]) for k in ks],[p(line(k,u)) for k,u in zip(ks,offsets)],way,"roof")

        # Bridge the fall of the rear quarter panel down to the existing hatch pressing.
        shoulder = [(s*x,y,z) for x,y,z in [(.8516,1.3121,.9421),(.8445,1.5498,.9359),
                     (.8301,1.715,.9304),(.8114,1.860,.9151),(.768,1.980+e,.9024),(.685,2.05+e,.895)]]
        lip = [mix(p((cq,waist)),p((dq,waist)),(y-cq)/(dq-cq)) for x,y,z in shoulder[:4]]
        lip.extend([p((1.98+e,waist)),(s*.685,2.05+e,waist)])
        strip(lip, shoulder, (s,.30,0), "roof")
        panel([lip[3],p((dq,waist)),lip[4]],(0,0,-1),"roof")
        # Fit the upper lamp surround to the exact straight edge of the wing below.
        corners = (JAMB, .50, .62, .685)
        strip([(s*x,2.05+e+(.032*(1-(x/.685)**2)),waist) for x in corners],
              [(s*x,2.05+e+(jamb_y-TAIL)*(.685-x)/(.685-JAMB),.895) for x in corners],(0,1,0),"roof")

        def window(a,b,edge,tag,left,right,corner_a,corner_b):
            # The seal runs around an inset perimeter. Round both top corners with
            # true geometry, with extra radius at the back of the cargo window.
            def inset(uv,dy,dz):
                return (uv[0]+dy,uv[1]+dz)
            bottom = [(a,waist),(b,waist)]
            insetbase = [(a+left,.970),(b-right,.970)]
            inside = [inset(q,0,-.021) for q in edge]
            inside[0]=inset(edge[0],left,-.021)
            inside[-1]=inset(edge[-1],-right,-.021)
            def soften(prev,v,nxt,dist):
                f = mix(v,prev,dist[0])
                g = mix(v,nxt,dist[1])
                return [mix(mix(f,v,t),mix(v,g,t),t) for t in (0,.25,.5,.75,1)]
            lo = soften(insetbase[0],inside[0],inside[1],corner_a)
            hi = soften(inside[-2],inside[-1],insetbase[1],corner_b)
            glass = [insetbase[0]]+lo+inside[1:-1]+hi+[insetbase[1]]
            outer = [bottom[0]]+[edge[0]]*len(lo)+edge[1:-1]+[edge[-1]]*len(hi)+[bottom[1]]
            strip(list(map(p,outer+[outer[0]])),list(map(p,glass+[glass[0]])),way,"trim",tag)
            center = ((a+b+edge[0][0]+edge[-1][0])*.25,1.125)
            for u,v in zip(glass,glass[1:]+glass[:1]):
                sidefill([center,u,v],"glass",tag)
        window(af,bf,[line(0,.058),line(1,.054),line(2,.035)]+under[3:i]+[line(i,-.015)],"door_f"+suffix,.032,.021,(.34,.85),(.28,.17))
        window(br,cr,[line(i,.015),under[i+1],line(j,-.017)],"door_r"+suffix,.019,.020,(.16,.19),(.25,.21))
        window(cq,dq,[line(j,.017)]+under[j+1:-3]+[line(-3,-.025),line(-2,-.052),line(-1,-.069)],C,.019,.031,(.19,.21),(.86,.39))

        # A drawn-down foot at each end of the rack, with a slim raised central rail.
        profile = [(-.184,1.457,1.470,.012),(-.137,1.472,1.501,.021),(-.072,1.475,1.530,.025),
                   (.008,1.501,1.543,.023),(.098,1.524,1.547,.018),(.650,1.527,1.549,.018),
                   (1.295+e,1.521,1.544,.018),(1.438+e,1.498,1.537,.021),
                   (1.527+e,1.467,1.517,.024),(1.592+e,1.455,1.491,.020),(1.631+e,1.446,1.462,.011)]
        def rail(y,b,t,w):
            return [(s*(.555+d),y,z) for d,z in [(-w,b),(w,b),(w,t-.006),(.70*w,t),(-.70*w,t),(-w,t-.006),(-w,b)]]
        runs=[rail(*r) for r in profile]
        for a,b in zip(runs,runs[1:]):
            for n,normal in enumerate([(0,0,-1),(s,0,0),(s,0,1),(0,0,1),(-s,0,1),(-s,0,0)]):
                strip(a[n:n+2],b[n:n+2],normal)
        for r,w in [(runs[0],-1),(runs[-1],1)]:
            panel(r[:-1],(0,w,0))
    for y in (.210,1.125+e):
        ring = [(y-.029,1.541),(y+.028,1.541),(y+.013,1.555),(y-.014,1.555),(y-.029,1.541)]
        for (a,b),way in zip(zip(ring,ring[1:]),((0,0,-1),(0,1,1),(0,0,1),(0,-1,1))):
            panel([(-.560,*a),(.560,*a),(.560,*b),(-.560,*b)],way)



def estate_surface(mat, v):
    x, y, z = v
    if mat == "glass":
        return (0., 1.)
    if mat == "lining":
        return (.621, .556)
    if mat == "trim":
        return (.9375, .234375)
    return ((164.5 + 34*min(abs(x)/.72,1.))/256, (201.5-35*max(0.,min(1.,(y+.94)/(3.03+EXTRA_TAIL))))/256)


for part in parts.values():
    part.verts = [estate_lower(part.name, v) for v in part.verts]
    part.index = {tuple(round(a, 4) for a in v): i for i, v in enumerate(part.verts)}
    if part.name in TAIL_PARTS:
        x, y, z = part.origin
        part.origin = (x, y+EXTRA_TAIL, z)


def estate_face(name, mat, points, normal):
    uv = [(u, 1-v) for u,v in (estate_surface(mat,p) for p in points)]
    role = {"lining":"fittings", "glass":"glass"}.get(mat, "paint")
    parts[name].face(points, normal, uv, role, ROOF if mat == "roof" else PLAIN)


estate_panels(estate_face)


def materials():
    im = {own: bpy.data.images.load(OWN_PNG), shared: bpy.data.images.load(SHARED_PNG)}
    im[own].name, im[shared].name = "wagon_painted_sheet", "car_shared_sheet"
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


oc.reset()
rec = write("wagon_painted", list(parts.values()), "The wagon on two painted sheets: its own 256 and the 512 every car shares. Same 19 parts as the saloon.")
print("OC_BUILD   size %s, %s" % (rec["size_m"], ", ".join("%s %d" % (p["name"], p["triangles"]) for p in rec["parts"])))
