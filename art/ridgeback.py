"""Oxgate Motors Ridgeback, short-wheelbase three-door. python art/build.py ridgeback"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def build(trail=False):
    oc.reset()
    name = "ridgeback_trail" if trail else "ridgeback"
    paint = oc.mat("paint", "#ca5b2d" if trail else "#527b68", rough=.36)
    roof = oc.mat("roof", "#393b3a" if trail else "#eee2c2", rough=.44)
    glass = oc.mat("glass", "#8fb4c8", rough=.1)
    rubber = oc.mat("trim", "#292c2e")
    tyre = oc.mat("tyre", "#161718")
    steel = oc.mat("steel", "#cbc9b9", rough=.34)
    lamp = oc.mat("headlight", "#fff4d6", rough=.24)
    amber = oc.mat("amber", "#ed8e23", rough=.32)
    red = oc.mat("taillight", "#ba2924", rough=.25)
    seat = oc.mat("seat", "#734c38")
    parts = []

    def part(name, origin):
        p = oc.Part(name, origin, parts[0] if parts else None)
        parts.append(p)
        return p

    # Front is -Y. Leave the wells open all the way to the inboard tyre wall.
    axle = 1.12
    # The wheel parts are centred on the suspension at rest. Allow another
    # 2 cm on the Trail for the blocks on the tread.
    track, height, radius, width = (.755, .31, .38, .25) if trail else (.73, .35, .35, .205)
    well = .435
    body = part("chassis", (0, 0, .28))
    body.box((0, 0, .485), (1.18, 3.52, .41), rubber)
    body.loft((-1.765, .37, .888, .805), (-1.57, .34, .90, .828), paint)
    body.box((0, 1.66, .625), (1.64, .21, .57), paint)
    body.loft((-1.70, .82, .88, .82), (-.73, .83, .95, .82), rubber)
    body.box((0, .41, .612), (1.58, 1.97, .12), rubber)
    body.box((0, .91, .76), (1.55, 1.39, .14), rubber)
    body.box((0, .82, .877), (1.25, .48, .14), seat)
    body.box((0, 1.05, 1.02), (1.25, .13, .39), seat)
    for x in (-.375, .375):
        oc.front_seat(body, (x, -.055, .96), seat)
    body.box((0, -.694, .881), (1.55, .28, .126), rubber)
    oc.binnacle(body, (.375, -.055, .96), .944, rubber, steel)
    # Sunken grille with an ivory bar and diamond-shaped centre badge.
    body.box((0, -1.768, .703), (1.55, .035, .272), rubber)
    for z in (.644, .743):
        body.box((0, -1.788, z), (.91, .018, .016), steel)
    body.disc((0, -1.807, .697), .096, .034, steel, sides=4)
    body.disc((0, -1.828, .697), .061, .014, paint, sides=4)
    hood = part("bonnet", (0, -.726, .972))
    hood.loft((-1.768, .884, .926, .802), (-.725, .949, .99, .81), paint)
    hood.loft((-1.57, .934, .949, .38), (-.756, .978, 1.012, .46), paint)
    # White rain gutter, shallow roof crown, wraparound at the hatch.
    body.loft((-.366, 1.56, 1.622, .763), (.55, 1.56, 1.655, .778), roof)
    body.loft((.55, 1.56, 1.655, .778), (1.558, 1.56, 1.625, .757), roof)
    if trail:
        # Rain-gutter feet, basket rails and the slats that carry the load.
        for x in (-.68, .68):
            for y in (-.126, 1.33):
                body.box((x, y, 1.706), (.058, .072, .19), rubber)
            body.box((x, .602, 1.806), (.044, 1.61, .05), rubber)
        for y in (-.182, 1.385):
            body.box((0, y, 1.806), (1.345, .044, .05), rubber)
        for y in (-.13, .36, .84, 1.33):
            body.box((0, y, 1.707), (1.376, .063, .042), rubber)
    screen = part("windscreen", (0, -.73, .99))
    screen.prism((0, -.73, .975, 1.552, .023), (0, -.32, 1.57, 1.425, .023), glass)
    for x in (-.38, .36):
        screen.beam((x-.245, -.722, 1.007), (x+.255, -.68, 1.068), .017, .019, rubber)
    hatch = part("boot", (0, 1.50, 1.56))
    hatch.loft((1.60, .508, 1.026, .637), (1.778, .508, 1.01, .637), paint)
    hatch.box((0, 1.782, .832), (.68, .044, .046), rubber)
    hatch.box((0, 1.786, .70), (.42, .022, .119), steel)
    back = part("rear_window", (0, 1.75, .997))
    back.prism((0, 1.751, .998, 1.427, .028), (0, 1.483, 1.58, 1.302, .028), glass)
    back.beam((-.35, 1.749, 1.046), (.165, 1.731, 1.088), .021, .022, rubber)
    for sign, end in ((-1, "f"), (1, "r")):
        bumper = part("bumper_"+end, (0, sign*1.79, .457))
        bumper.box((0, sign*1.793, .45), (1.712, .156, .142), rubber)
        bumper.box((0, sign*1.873, .46), (1.59, .012, .043), steel)
        for x in (-.52, .52):
            bumper.box((x, sign*1.877, .457), (.082, .048, .186), rubber)

    for side, letter in ((1, "l"), (-1, "r")):
        # The skins terminate at the pair of door shuts. Separate return lips
        # leave a dark line around each arch as the suspension moves.
        x = side * .843
        for end, y, lo, hi, z0, z1 in (("f", -axle, -1.745, -.618, .914, .99),
                                      ("r", axle, .522, 1.749, .99, 1.015)):
            arch = oc.arch(y, .35, well, steps=8)
            wing = [(lo, .35)] + arch + [(hi, .35), (hi, z1), (lo, z0)]
            body.plate(x, wing, .073, paint, side)
            lip = oc.arch(y, .35, well+.05, steps=8)[::-1] + oc.arch(y, .35, well-.006, steps=8)
            body.plate(side*(.897 if trail else .866), lip, .123 if trail else .086, rubber, side)
            cx = side*track
            wheel = part("wheel_"+end+letter, (cx, y, height))
            wheel.wheel((cx, y, height), radius, width, tyre, steel, sides=16,
                        hub_radius=.198, outer=side)
            rim = cx + side*width/2
            if trail:
                for k in range(16):
                    a = k*math.tau/16
                    tread = [(y+r*math.cos(a+t), height+r*math.sin(a+t))
                             for r, t in ((.37,-.136), (.4,-.122), (.4,.122), (.37,.136))]
                    wheel.plate(rim+side*.01, tread, width+.02, rubber, side)
            wheel.disc((rim, y, height), .085, .058, rubber, axis="x", sides=8)
            for k in range(6):
                angle = k*math.tau/6
                wheel.disc((rim+side*.001, y+.14*math.cos(angle), height+.14*math.sin(angle)),
                           .026, .009, tyre, axis="x", sides=6)
        body.box((side*.801, -.03, .334), (.097, 1.31, .086), rubber)
        body.prism((side*.782, -.694, .952, .09, .089), (side*.726, -.312, 1.57, .077, .074), paint)
        body.prism((side*.798, .501, .949, .085, .092), (side*.741, .501, 1.58, .06, .099), rubber)
        body.prism((side*.763, 1.64, .95, .164, .238), (side*.704, 1.414, 1.57, .135, .192), paint)
        body.prism((side*.804, 1.044, .978, .025, 1.03), (side*.729, .959, 1.578, .025, .855), glass)
        body.box((side*.811, .58, .922), (.048, 2.22, .036), rubber)
        door = part("door_f"+letter, (x, -.607, .72))
        door.box((side*.814, -.048, .667), (.058, 1.118, .645), paint, {"left" if side<0 else "right": rubber})
        door.prism((side*.801, -.116, .982, .031, 1.163), (side*.733, .079, 1.578, .029, .759), glass)
        door.box((side*.849, .338, .877), (.032, .164, .044), rubber)
        door.box((side*.851, -.047, .517), (.019, 1.12, .055), rubber)
        door.beam((x, -.556, .974), (side*.944, -.557, 1.058), .032, .032, rubber)
        door.box((side*.956, -.574, 1.105), (.143, .071, .113), rubber, {"back": steel})
        head = part("headlight_"+letter, (side*.59, -1.766, .70))
        head.disc((side*.59, -1.793, .70), .126, .033, steel)
        head.disc((side*.59, -1.815, .70), .106, .028, lamp)
        head.box((side*.735, -1.787, .699), (.062, .057, .093), amber)
        if trail:
            # Use the existing lamp role. The two lenses follow the switch
            # without two more dynamic lights or another draw per lamp.
            body.disc((side*.415, -.217, 1.797), .107, .114, rubber)
            body.disc((side*.415, -.279, 1.797), .085, .024, lamp)
            body.box((side*.87, -.02, .309), (.103, 1.226, .066), steel)
        tail = part("taillight_"+letter, (side*.732, 1.771, .75))
        tail.box((side*.733, 1.773, .75), (.156, .048, .366), rubber)
        tail.box((side*.733, 1.791, .789), (.126, .031, .237), red)
        tail.box((side*.733, 1.792, .625), (.126, .033, .065), amber)

    notes = "Oxgate Motors three-door 4x4 with steel wheels and removable panels."
    if trail:
        notes += " Trail with lugged tyres, sill steps, a roof basket and extra lamps."
    record = oc.export(name, parts, notes=notes)
    oc.preview(name, (4.7, 0, .86), shots=(("front", 37, 14), ("back", 222, 15), ("side", 90, 4)))


if __name__ == "__main__":
    build()
