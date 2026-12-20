"""Oxgate's highway strip. What makes one drive-in cafe Gully's Burgers & Fries (NOW.md item 555).
The sign, menu and fixtures stand at the same place and turn as a `kit_drive_in_cafe`
(tools/make_oxgate_crossroads.py, DRESS). The finish is in mods/base/scripts/gullys_finish.gd.

Run with:  python art/build.py oxgate_gullys
Writes mods/base/models/oxgate_gullys.glb and art/data/oxgate_gullys.json.

Matched to the film's outside shot and its counter (the name, the gull and the prices are walaby's):
  * the fascia: red over the cafe's blank 9.20 x 0.85 m sign face (middle 3.98 m up, front +Z), gold trim top and
    bottom, GULLY'S in heavy cream letters, BURGERS & FRIES smaller in gold at its right, a small gull at its left;
  * the gull on the roof above it, 4.7 m tall, white with an orange bill, a bunch of fries held crosswise in it;
  * three menu panels over the blank 6.40 x 0.86 m board behind the counter (middle 2.48 m up, facing the door):
    01 DOUBLE $4.99 on red, 02 FRIES $1.99 on teal, 03 THE BAG $39.99 on red. The prices are artwork: nothing is sold.
Lettered in the game's alphabet (art/lib/strokes.py). Only the roof gull is solid.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
import strokes

COLOURS = {"sign_red": "#b3261e", "sign_teal": "#1f6f6b", "lamp_sign": "#fff4dc", "sign_gold": "#f2c230",
           "gull": "#f4f4f1", "gull_wing": "#dfe2e6", "gull_bill": "#f08a1c", "gull_eye": "#15161a", "fries": "#f3d24a"}
S = 10.0                    # the cafe's front, metres from its middle (art/kit_drive_in_cafe.py)
SIGN_Y, SIGN_W, SIGN_H = 3.98, 9.20, 0.85
SIGN_Z = S + 0.06           # the blank panel's face
MENU_AT, MENU_W, MENU_H = (-0.10, 2.48, -2.13), 6.40, 0.86        # the blank board's face, behind the counter
CROWN_Y = 4.55              # the roof's flat top
MENU = (("01 DOUBLE", "$4.99", "sign_red"), ("02 FRIES", "$1.99", "sign_teal"), ("03 THE BAG", "$39.99", "sign_red"))


def gull(b, m, at, k, solid=False):
    """A gull standing at `at` (x, y, z), looking +Z, `k` times 3.75 m tall, fries in its bill."""
    x, y, z = at
    p = b.seen

    def g(dx, dy, dz):
        return (x + dx * k, y + dy * k, z + dz * k)

    def turned(dx, dz, profile, material, squash, sides=8):
        cx, cy, _ = bl(g(dx, 0, dz))
        p.lathe((cx, cy), [(y + h * k, r * k) for h, r in profile], sides, material, turn=0.0, squash=squash)

    turned(0, 0, [(0.45, 0.0), (0.55, 0.55), (1.0, 1.0), (1.7, 1.15), (2.3, 0.95), (2.75, 0.55)], m["gull"], (1.0, 0.92))          # the body
    turned(0, 0.22, [(2.6, 0.45), (2.9, 0.70), (3.3, 0.72), (3.6, 0.48), (3.75, 0.0)], m["gull"], (1.0, 1.0))                     # the head
    for sx in (-1, 1):
        turned(sx * 1.08, -0.1, [(0.95, 0.12), (1.4, 0.55), (2.0, 0.6), (2.45, 0.2)], m["gull_wing"], (0.28, 0.9), sides=6)       # a wing
        p.disc(bl(g(sx * 0.68, 3.24, 0.5)), 0.16 * k, 0.06 * k, m["gull_eye"], axis="x", sides=8)                                 # an eye
        p.beam(bl(g(sx * 0.36, 0.5, 0.05)), bl(g(sx * 0.36, 0.06, 0.05)), 0.14 * k, 0.14 * k, m["gull_bill"])                     # a leg
        p.box(bl(g(sx * 0.36, 0.04, 0.28)), (0.5 * k, 0.75 * k, 0.08 * k), m["gull_bill"])                                        # its foot
        for n in range(3):                                                                                                      # fries
            p.beam(bl(g(sx * 0.08, 2.95, 1.18 + 0.12 * n)), bl(g(sx * (0.85 + 0.12 * n), 2.5 - 0.12 * n, 1.12 + 0.12 * n)), 0.13 * k, 0.13 * k, m["fries"])
    p.beam(bl(g(0, 3.08, 0.8)), bl(g(0, 3.02, 1.68)), 0.62 * k, 0.26 * k, m["gull_bill"], end_width=0.26 * k, end_height=0.12 * k)  # the bill, top
    p.beam(bl(g(0, 2.88, 0.8)), bl(g(0, 2.9, 1.5)), 0.5 * k, 0.14 * k, m["gull_bill"], end_width=0.22 * k, end_height=0.08 * k)     # and bottom
    if solid:
        b.hit(g(0, 1.9, 0.1), (2.2 * k, 3.6 * k, 2.0 * k))


def diner(b, m):
    """Fixtures and finishes on this branch only. Keep the kit's walls, booths, windows and collision."""
    red, light = m["cherry"], m["lamp_trim"]
    steel, cream, black = m["chrome"], m["enamel"], m["gull_eye"]

    # A fluted fascia with a warm tube below it, a row of recessed lamps over the walk.
    b.box((0, 3.35, 10.19), (12.59, .23, .14), red)
    b.box((0, 3.42, 10.265), (12.59, .029, .035), steel)
    b.box((0, 3.27, 10.27), (12.59, .045, .043), light)
    for i in range(-8, 9):
        b.seen.disc(bl((i * .72, 3.255, 10.06)), .073, .058, light, axis="z", sides=8)
    for side in (-1, 1):
        # The corner posts and the existing bronze frames stay where they were.
        x = side * 5.75
        b.box((x, 1.68, 9.82), (.26, 3.21, .26), red)
        b.box((x, 1.69, 9.961), (.069, 2.88, .035), light)
        for h in (.19, 3.15):
            b.box((x, h, 9.82), (.32, .19, .31), steel)
        b.box((side * 6.31, 3.31, 0), (.08, .068, 20.38), light)
        b.box((side * 3.55, .80, 9), (4.0, .12, .31), cream)
        b.box((side * 3.55, 2.53, 8.97), (3.8, .049, .10), steel)
        b.box((side * .958, 1.28, 9), (.115, 2.44, .09), steel)
        b.box((side * .816, 1.12, 8.56), (.039, .63, .045), steel)
        # A warm pendant between each pair of seats, a piped backrest and table service.
        for z in (1.6, 4.2, 6.8):
            cx = side * 4.45
            b.box((cx, 2.88, z), (.024, .84, .024), black)
            b.seen.lathe((cx, -z), [(2.36,.23), (2.43,.22), (2.57,.077), (2.61,.074)], 10, red)
            b.seen.disc(bl((cx, 2.35, z)), .226, .04, light, axis="z", sides=10)
            for d in (-1, 1):
                b.box((cx,.765,z+.893*d), (1.16,.51,.092), red)
                b.box((cx,1.021,z+.893*d), (1.165,.037,.098), cream)
            b.box((cx + side * .42,.976,z), (.17,.24,.17), steel)
            b.box((cx + side * .42,1.104,z), (.10,.043,.026), cream)
            for j, condiment in enumerate([red,m["fries"]]):
                b.seen.lathe((cx + side * (.32+j*.10), -z-.185),
                             [(.855,.04), (1.00,.04), (1.04,.012), (1.081,.008)], 7, condiment)
    b.box((0, 2.392, 9), (1.98, .104, .09), steel)
    b.box((0, 2.977, 9.04), (11.41, .094, .13), red)
    b.box((0, 3.048, 9.056), (11.41, .04, .13), cream)
    # Wrap the order desk, cap the menu cabinet and put customer displays on both tills.
    for y, h, mat in [(.193,.16,black), (.294,.045,steel), (1.026,.055,light), (1.102,.072,steel)]:
        b.box((-.1, y, .11), (7.43,h,.074), mat)
    for x in (-1.6, 1.4):
        b.box((x,1.42,-.126), (.385,.098,.034), steel)
        b.box((x,1.42,-.102), (.345,.063,.02), black)
        for i in range(4):
            b.box((x+.116-i*.04,1.42,-.088), (.023,.036,.012), light)
    for y in (2.025, 2.939):
        b.box((-.10,y,-2.16), (6.51,.078,.245), steel)
    for x in (-3.16, 2.96):
        b.box((x,3.136,-2.18), (.064,.325,.081), black)
    # Tray return and cup stacks at the ends of the counter. Keep both tills in view.
    for i in range(6):
        b.box((-2.72,1.204+i*.029,-.36), (.51,.023,.34), red if i%2 else cream)
    for i, x in enumerate((2.26, 2.41, 2.56)):
        h = 1.42 + i*.044
        b.seen.lathe((x,.43), [(1.18,.048),(h,.063)], 10, cream)
        b.seen.disc(bl((x,1.282,-.43)), .056, .061, red, axis="z", sides=10)
        for j in range(4):
            b.seen.disc(bl((x,h-j*.018,-.43)), .067, .009, cream, axis="z", sides=10)
    # A heat lamp shelf and ticket rail under the kitchen hood.
    b.box((-1.6,2.041,-3.74), (4.55,.035,.135), light)
    b.box((-1.6,1.527,-3.82), (4.42,.065,.43), steel)
    for x in (-3.73,.53):
        b.box((x,1.246,-3.82), (.05,.51,.05), steel)
    # The sidewalk meets the existing level verge at the edge of this tenant's frontage.
    b.box((0,.01,11.55), (13.6,.126,3.1), m["apron"])
    b.box((0,.001,18.14), (2.42,.095,10.08), m["apron"])
    b.box((6.38,.004, 1.5), (.76,.115,17), m["apron"])
    # Concrete edges where the lawn meets the paving (item 650, piece 5: the critic saw "grass runs
    # straight to the concrete with no curb"): both sides of the front path, and the apron's front
    # edge either side of it. 10 cm wide, 12 cm high, so the grass stops at an edge.
    for side in (-1, 1):
        b.box((side*1.26,.06,18.14), (.10,.12,10.08), m["apron"])
        b.box((side*4.03,.06,13.15), (5.54,.12,.10), m["apron"])


def drive_through(b, m):
    """The drive-through (NOW.md item 650, piece 7; walaby, 2026-12-18: "Build the drive-through"): a one-way lane down
    the cafe's west wall (-X), entered behind the building and left past the front, the building on the driver's left.
    A 0.3 m curb along the wall, a 3.4 m lane (x -9.7 .. -6.3), so a car down its middle has its driver's door about
    0.8 m from the kit's pickup window (z -1.80) and pay window (z -5.40). A curb on the lot's side keeps it apart
    from the lot, with the entry and the exit left open; arrows on the lane; at the building's back corner, on the
    driver's side, the menu board and the speaker post where a car stops to order, a car's length before the pay window. Paint and fittings only: nothing solid."""
    lane = m["blacktop"]
    b.box((-8.0, -.017, -2.0), (3.4, .076, 22.0), lane)                      # z -13 .. +9: the way in opens on the aisle behind
    b.box((-6.15, .06, -2.0), (.30, .12, 16.0), m["apron"])                 # the curb along the wall, z -10 .. +6
    b.box((-9.75, .06, -3.0), (.10, .12, 18.0), m["apron"])                 # the curb on the lot's side, z -12 .. +6
    for z in (-12.2, -3.6, 5.0):                                            # arrows, pointing the way the cars go (+Z)
        b.box((-8.0, .024, z), (.16, .004, 1.3), m["lane_paint"])
        b.slab([(-8.45, z + .65), (-8.0, z + 1.35), (-7.55, z + .65)], .022, .026, m["lane_paint"])
    # The menu board: on two posts at the lane's left edge behind the building's corner, facing the lane (-X), beside
    # the speaker. Both stand short of the drive aisle between the building and the double row of bays (x -5.8 .. 0.7 in
    # the block): the lane's mouth opens on that aisle, so no bay line moves.
    zb, xb = -12.0, -6.05
    for dz in (-.85, .85):
        b.box((xb + .04, .75, zb + dz), (.09, 1.5, .09), m["chrome"])
    b.box((xb, 1.55, zb), (.12, 1.35, 2.0), m["black"])
    b.box((xb - .07, 2.08, zb), (.02, .26, 1.86), m["sign_red"])
    unit = strokes.fit("ORDER HERE", 1.5, .022)
    strokes.paint(b, m["lamp_sign"], "ORDER HERE", (xb - .09, 2.08, zb), (0, 1), unit, unit * .9)
    for i, (_, price, colour) in enumerate(MENU):
        y = 1.78 - i * .3
        b.box((xb - .07, y, zb), (.02, .24, 1.86), m[colour])
        unit = strokes.fit(price, .9, .02)                                  # the prices only: the names are inside
        strokes.paint(b, m["sign_gold"], price, (xb - .09, y, zb), (0, 1), unit, unit * .9)
    # The speaker post, where the driver's window stops: a steel post, the speaker box at a car window's height.
    b.box((-6.2, .55, -10.55), (.12, 1.1, .12), m["chrome"])
    b.box((-6.28, 1.18, -10.55), (.26, .36, .3), m["black"])
    b.box((-6.42, 1.2, -10.55), (.02, .2, .22), m["steel"])


def kitchen(b, m):
    """The kitchen a customer sees over the counter (NOW.md item 650, piece 1). The kit's prep island (x -3.9 .. 0.7,
    z -6.3 .. -3.7, top 1.00 m) becomes the cook line, its dark box overhead (y 2.05 .. 2.70) the hood, its rear doorway
    (x 4.20 in the back wall) the service door. A drink fountain stands on a back counter at the right. None of it solid:
    the kit's island and walls still hold the player."""
    steel, dark, cream, red = m["chrome"], m["gull_eye"], m["enamel"], m["cherry"]
    top = 1.0
    # The hood: stainless over the kit's dark box, a lamp along its lip, a duct to the ceiling.
    b.box((-1.6, 2.38, -5.0), (4.80, .69, 2.80), steel)
    b.box((-1.6, 2.06, -3.62), (4.80, .07, .06), steel)
    b.box((-1.6, 2.025, -3.85), (4.40, .02, .14), m["lamp_trim"])
    b.box((-1.6, 3.0, -5.6), (.70, .60, .60), steel)
    # The flat-top grill: a body on the island, a black plate, splash guards and patties.
    gx = -2.85
    b.box((gx, top + .11, -5.0), (1.70, .22, 2.0), steel)
    b.box((gx, top + .225, -4.95), (1.60, .02, 1.80), dark)
    for sx in (-1, 1):
        b.box((gx + sx * .83, top + .34, -5.0), (.03, .22, 2.0), steel)
    b.box((gx, top + .40, -6.0), (1.70, .34, .03), steel)
    for i, (px, pz) in enumerate(((-.45, -4.45), (-.05, -4.5), (.35, -4.42), (-.25, -4.95), (.2, -5.0))):
        b.seen.disc(bl((gx + px, top + .245, pz)), .07, .02, m["patty"], axis="z", sides=8)
    b.box((gx, top + .05, -3.66), (1.70, .05, .03), dark)                                   # the knob rail
    # Twin fryers: oil vats, a basket hung in each, a basket lifted to drain.
    for n, fx in enumerate((-1.62, -1.02)):
        b.box((fx, top + .15, -5.0), (.56, .30, 2.0), steel)
        b.box((fx, top + .305, -4.75), (.44, .015, .70), m["fry_oil"])
        b.box((fx, top + .36, -5.55), (.56, .12, .18), steel)                              # the vat's back
        lift = .17 if n else 0.0
        b.box((fx, top + .30 + lift, -4.75), (.36, .14, .50), m["chrome"])                 # the basket
        if lift:
            b.box((fx, top + .38 + lift, -4.75), (.32, .02, .44), m["fries"])
        b.beam((fx, top + .34 + lift, -4.5), (fx, top + .48 + lift, -4.12), .03, .03, dark)  # its handle
        b.box((fx, top + .08, -3.66), (.50, .06, .03), dark)
    # The landing beside the fryers: a fry dump with fries under the lamp, bags folded on a shelf.
    b.box((-.15, top + .08, -4.6), (.95, .16, 1.0), steel)
    b.box((-.15, top + .18, -4.6), (.80, .05, .80), m["fries"])
    b.box((-.15, top + .45, -5.6), (.95, .03, .30), steel)
    for i in range(3):
        b.box((-.45 + i * .3, top + .52, -5.6), (.22, .11, .22), cream)
    # The back wall: a reach-in fridge, a shelf of boxes; the back door framed, with a handle, kick plate and window.
    b.box((-4.7, 1.08, -9.3), (1.20, 2.0, .80), steel)
    for dx in (-.3, .3):
        b.box((-4.7 + dx, 1.08, -8.89), (.56, 1.90, .02), m["chrome"])
        b.box((-4.7 + dx * .25, 1.30, -8.86), (.03, .50, .04), dark)
    for y in (.45, 1.15, 1.85):
        b.box((-2.4, y, -9.5), (1.80, .03, .40), steel)
        for i in range(4):
            b.box((-3.05 + i * .43, y + .14, -9.5), (.34, .25, .30), cream if (i + int(y * 10)) % 2 else red)
    for x in (-3.28, -1.52):
        b.box((x, 1.05, -9.5), (.04, 1.95, .04), steel)
    for x in (3.585, 4.815):
        b.box((x, 1.155, -9.69), (.08, 2.15, .06), steel)
    b.box((4.20, 2.27, -9.69), (1.31, .08, .06), steel)
    b.box((3.625, 1.08, -8.90), (.03, .42, .03), steel)                                       # the pull handle
    b.box((3.68, .25, -9.22), (.08, .30, .90), steel)                                         # the kick plate
    b.box((3.68, 1.62, -9.22), (.08, .36, .26), m["gull_eye"])                                # its little window
    # Tickets clipped to the rail over the pass.
    for i, x in enumerate((-3.2, -2.75, -2.3, -1.4, -.9)):
        b.box((x, 1.93 - (i % 2) * .02, -3.665), (.08, .15, .006), cream)
    # The drink fountain on a back counter at the right, its taps toward the counter, no brand on it.
    b.box((2.45, .54, -1.80), (1.90, .92, .62), steel)
    b.box((2.45, 1.015, -1.80), (1.96, .03, .66), m["chrome"])
    fx, fz = 2.30, -1.80
    b.box((fx, 1.40, fz - .05), (1.10, .74, .50), steel)
    b.box((fx, 1.66, fz + .21), (1.04, .18, .02), dark)
    for i, tap in enumerate(("cherry", "sign_teal", "sign_gold", "gull_bill", "enamel", "sign_red")):
        x = fx - .43 + i * .172
        b.box((x, 1.66, fz + .225), (.12, .12, .02), m[tap])
        b.box((x, 1.47, fz + .24), (.04, .08, .05), dark)
    b.box((fx, 1.06, fz + .12), (1.10, .05, .30), dark)                                       # the drip tray
    for i in range(3):
        b.seen.lathe((3.25 + i * .12 - .12, -fz + .05), [(1.03, .045), (1.33 + i * .03, .055)], 8, cream)


def ceiling(b, m):
    """Frames and ceiling plates (NOW.md item 650, piece 3). The ceiling is the kit's soffit, 3.30 m up. Its two light
    panels (3.20 x 0.60 m at z 1.80 and 5.40, 3.23 .. 3.29 m) get a steel rim; each pendant's rod (x +-4.45) gets a
    canopy, and the menu board's two struts (x -3.16 and 2.96, z -2.18) a mounting plate."""
    rim, black = m["chrome"], m["gull_eye"]
    for z in (1.8, 5.4):
        for dz in (-.33, .33):
            b.box((0, 3.25, z + dz), (3.36, .06, .06), rim)
        for dx in (-1.65, 1.65):
            b.box((dx, 3.25, z), (.06, .06, .72), rim)
    for side in (-1, 1):
        for z in (1.6, 4.2, 6.8):
            b.seen.disc(bl((side * 4.45, 3.285, z)), .075, .03, black, axis="z", sides=8)
    for x in (-3.16, 2.96):
        b.box((x, 3.285, -2.18), (.18, .03, .14), rim)


def front_door(b, m):
    """The front door shut (NOW.md item 650, piece 2): a pair of glass leaves in aluminium stiles and rails, closed in
    the kit's 1.80 x 2.30 m opening (x -0.90 .. 0.90, wall face z 8.72 .. 9.00), a frame round it and a threshold. The
    kit's swung-in leaves are hidden on this branch by the finish (role `door_leaf`). Not solid: people walk in through
    it as before (no door opens yet)."""
    frame, glass, dark = m["chrome"], m["glass"], m["gull_eye"]
    z, y0 = 8.86, 0.08
    for sx in (-1, 1):
        b.box((sx * .87, y0 + 1.15, z), (.06, 2.30, .16), frame)                              # a jamb
        cx = sx * .43
        b.box((cx, y0 + 1.12, z), (.80, 2.16, .02), glass)                                    # the leaf's glass
        for ex in (-.39, .39):
            b.box((cx + ex, y0 + 1.12, z), (.06, 2.20, .06), frame)                           # its stiles
        b.box((cx, y0 + .14, z), (.84, .24, .06), frame)                                      # the kick rail
        b.box((cx, y0 + 2.17, z), (.84, .08, .06), frame)                                     # the top rail
        b.box((cx, y0 + 1.02, z + .07), (.62, .04, .04), frame)                               # the push bar, outside
        for ex in (-.28, .28):
            b.box((cx + ex, y0 + 1.02, z + .045), (.03, .04, .05), frame)
        b.box((sx * .08, y0 + 1.10, z - .06), (.03, .40, .03), frame)                         # a pull handle, inside
    b.box((0, y0 + 2.27, z), (1.80, .10, .16), frame)                                         # the head
    b.box((0, y0 + .012, z), (1.80, .024, .36), frame)                                        # the threshold
    b.box((0, y0 + 2.15, z + .07), (.24, .05, .05), dark)                                     # the closer


oc.reset()
COLOURS.update(cherry="#bb2821", lamp_trim="#ffe4a6", enamel="#ffe6b5", chrome="#afbdc2",
               apron="#aba391", blacktop="#49464a", patty="#5b3322", fry_oil="#b9842c", lane_paint="#e8e4d8", black="#1d1f22", steel="#7d858b", glass="#253844", stucco="#ece5d5")
m = {role: oc.mat(role, colour, rough=0.4 if role == "lamp_sign" else 0.85) for role, colour in COLOURS.items()}
b = Build("oxgate_gullys")

diner(b, m)
kitchen(b, m)
front_door(b, m)
ceiling(b, m)
drive_through(b, m)

# The fascia.
b.box((0, SIGN_Y, SIGN_Z + 0.02), (SIGN_W, SIGN_H, 0.04), m["sign_red"])
for dy in (-1, 1):
    b.box((0, SIGN_Y + dy * (SIGN_H / 2 - 0.03), SIGN_Z + 0.05), (SIGN_W, 0.05, 0.03), m["sign_gold"])
strokes.paint(b, m["lamp_sign"], "GULLY'S", (-1.35, SIGN_Y, SIGN_Z + 0.06), (1, 0), 0.098, 0.115)
unit = strokes.fit("BURGERS & FRIES", 3.4, 0.045)
strokes.paint(b, m["sign_gold"], "BURGERS & FRIES", (2.75, SIGN_Y - 0.02, SIGN_Z + 0.06), (1, 0), unit, unit * 0.95)
b.box((-4.1, SIGN_Y - SIGN_H / 2 + 0.05, SIGN_Z + 0.2), (0.6, 0.05, 0.36), m["sign_gold"])           # the small gull's ledge
gull(b, m, (-4.1, SIGN_Y - SIGN_H / 2 + 0.05, SIGN_Z + 0.16), 0.19)

# The gull on the roof, behind the fascia, over the name.
# It stands on a steel mounting plate bolted to the flat roof, a collar round each leg (NOW.md item 650, piece 4).
PLATE = 0.06
b.box((-2.3, CROWN_Y + PLATE / 2, S - 1.35), (1.90, PLATE, 1.40), m["chrome"])
for bx in (-.85, .85):
    for bz in (-.62, .62):
        b.box((-2.3 + bx, CROWN_Y + PLATE + .015, S - 1.35 + bz), (.08, .03, .08), m["gull_eye"])
for sx in (-1, 1):
    b.box((-2.3 + sx * .45, CROWN_Y + PLATE + .17, S - 1.64), (.30, .10, .30), m["chrome"])
gull(b, m, (-2.3, CROWN_Y + PLATE - 0.04, S - 1.7), 1.25, solid=True)
# Of the front eave's two white lines, the kit's soffit bar (3.80 x 0.40 m, 3.27 .. 3.31 m up at z 9.50) is covered
# with soffit, so the warm tube along the fascia's foot is the one line (piece 4).
b.box((0, 3.275, 9.5), (3.90, .06, .50), m["stucco"])

# The menu, three panels across the board.
panel_w = (MENU_W - 0.2) / 3
for n, (item, price, colour) in enumerate(MENU):
    px = MENU_AT[0] + (n - 1) * (panel_w + 0.1)
    b.box((px, MENU_AT[1], MENU_AT[2] + 0.02), (panel_w, MENU_H - 0.04, 0.03), m[colour])
    unit = strokes.fit(item, panel_w - 0.4, 0.036)
    strokes.paint(b, m["lamp_sign"], item, (px, MENU_AT[1] + 0.18, MENU_AT[2] + 0.05), (1, 0), unit, unit * 0.9)
    unit = strokes.fit(price, panel_w - 0.4, 0.046)
    strokes.paint(b, m["sign_gold"], price, (px, MENU_AT[1] - 0.19, MENU_AT[2] + 0.05), (1, 0), unit, unit)

b.done("Oxgate's highway strip: the dress that makes one `kit_drive_in_cafe` Gully's Burgers & Fries (walaby's name, from his "
       "film): a red fascia over the cafe's blank 9.20 x 0.85 m sign face with GULLY'S in cream and BURGERS & FRIES in gold, a "
       "small gull at its left; a gull 4.7 m tall on the roof above it with fries in its bill; three menu panels over the blank "
       "board behind the counter (01 DOUBLE $4.99, 02 FRIES $1.99, 03 THE BAG $39.99; artwork, nothing is sold). Stood at the "
       "cafe's own place and turn (front +Z, zero on the ground at the cafe's middle). Lit trim, pendants, booth backs, "
       "table service, counter trim and a path across its own verge. Only the roof gull is solid.",
       shots=(("front", 12, 8), ("back", 192, 8)), middle=bl((0, 4.5, 6.0)))
