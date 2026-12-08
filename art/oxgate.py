"""Oxgate's kit: the market town's buildings, in the style of the farmers and dealers who built it
(the PC's item 274; DEVLOG Windows 57, Part 5, `farm_town`; Windows 156's "the Street" and "Yard
End"; who they were is in mods/base/districts/farm_town.json, "settlers").

Run with:  python art/build.py oxgate
Writes to mods/base/models/ (and records and pictures to art/data/), each wearable part three
times, _new, _old and _derelict (art/lib/oc_wear.py says what each wear does):

  oxgate_house_<wear>   the Street's house: 8 x 7 m, a ground storey of red brick (3 m: the shop or
                        the parlour, the cattle could not kick it in) under a storey of painted
                        weatherboards, a slate roof with its ridge along the street, a brick
                        chimney on the west gable. Door and two windows below, three above. New
                        and old: the door shut. Derelict: the door off and lying before the step,
                        so it is walked into: a bare room whose ceiling has a hole at the back, where
                        part of the roof came through and lies, solid, on the floor; the ground
                        windows boarded, the upper ones broken; weeds at the foot of the walls.
  oxgate_gate_<wear>    the wide yard gate between two houses: brick piers 4.6 m apart and two plank
                        leaves standing open into the yard (a cart goes through). Derelict: one
                        leaf hangs askew, the other lies in the yard (solid).
  oxgate_shed_<wear>    the cart shed at the back of a yard: open-fronted, 6 x 4 m, timber posts,
                        boarded back and sides, a corrugated lean-to, hay inside. Derelict: half the
                        sheets gone, one in the yard, a post leaning.
  oxgate_sale_ring      Yard End's sale ring (1921): a round building of boards, twelve sides,
                        14 m across, a raised lantern roof, a door to the yard. Shut.
  oxgate_silo           the co-operative's concrete silo (1924), 24 m, the tallest thing for twenty
                        kilometres, with its headhouse, ladder and the elevator leg.
  oxgate_rails          10 m of post-and-rail fence: the pens and paddocks. Solid as one rail.

Zero on the ground at the middle of the front face; the building to the north (-z), its front
to +z, as Stanehollow's cottages (a block scene turns them to face the street). Measured the
game's way (art/lib/oc_game.py): x east, y up, z south. tools/make_oxgate.py places them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import oc_wear as ow
from oc_game import Build, bl

BRICK, BOARDS, TRIM, DOOR, SLATE = "#8a4b36", "#d8cdb0", "#efe9dc", "#2f5a3a", "#4a4b4f"


def mats(wear):
    oc.reset()
    cols = {
        "brick": ow.grime(BRICK, wear), "brick_dark": ow.grime("#6e3a2a", wear), "boards": ow.paint(BOARDS, wear),
        "patch": BOARDS, "frame": ow.paint(TRIM, wear), "door": ow.paint(DOOR, wear),
        "slate": ow.mix(ow.grime(SLATE, wear), "#4f5a3a", {"new": 0.0, "old": 0.12, "derelict": 0.3}[wear]),
        "glass": "#1f2a30", "dark": "#0c0c0d", "board": "#7a6a52", "floor": ow.grime("#6b5038", wear),
        "beam": "#3b2c1f", "rubble": "#6e6458", "weeds": "#5d7a3a", "damp": ow.grime(BRICK, "derelict"),
        "post": ow.grime("#5a4632", wear), "tin": ow.mix("#8f9599", "#8a5a3a", {"new": 0.0, "old": 0.35, "derelict": 0.6}[wear]),
        "hay": "#c9a95a", "stone": "#9a958a",
    }
    return {role: oc.mat(role, c, rough=0.35 if role == "glass" else 0.92) for role, c in cols.items()}


def gable_end(b, x, z_front, depth, eaves, rise, mat, thick=0.3):
    """The triangle of a gable wall over the eaves at x (thick along x), from z_front back `depth`."""
    b.extrude([(x - thick / 2, z_front), (x + thick / 2, z_front)],
              [(0.0, eaves), (depth, eaves), (depth / 2, eaves + rise)], mat, solid=True)


# ---------------------------------------------------------------------------------------
# The house on the Street.
W, D, T = 8.0, 7.0, 0.3
GROUND, EAVES, RISE = 3.0, 5.6, 2.4
DOOR_X, DOOR_W, DOOR_H = -2.2, 1.1, 2.2
LOW_WINDOWS = (0.6, 2.6)                   # middle x of the two ground windows (1.2 wide, 0.9 to 2.2)
UP_WINDOWS = (-2.4, 0.0, 2.4)              # the three upper (1.0 wide, 3.7 to 5.0)
BACK_DOOR_X = 2.0
HOLE = (0.5, 3.7, -6.7, -3.8)              # derelict: the ceiling's hole, x0 x1 z0 z1 (the roof came in here)

for wear in ow.WEARS:
    m = mats(wear)
    c = Build("oxgate_house_" + wear)
    WX, EX, N, S = -W / 2, W / 2, -D, 0.0
    fz, bz = S - T / 2, N + T / 2
    c.wall("x", fz, WX, EX, GROUND, m["brick"], thick=T,
           gaps=[(DOOR_X, DOOR_W, 0.0, DOOR_H)] + [(x, 1.2, 0.9, 2.2) for x in LOW_WINDOWS])
    c.wall("x", fz, WX, EX, EAVES, m["boards"], thick=T, bottom=GROUND, gaps=[(x, 1.0, 3.7, 5.0) for x in UP_WINDOWS])
    c.wall("x", bz, WX, EX, GROUND, m["brick"], thick=T, gaps=[(BACK_DOOR_X, 1.0, 0.0, 2.1), (-1.5, 1.2, 0.9, 2.2)])
    c.wall("x", bz, WX, EX, EAVES, m["boards"], thick=T, bottom=GROUND, gaps=[(-1.5, 1.0, 3.7, 5.0), (1.5, 1.0, 3.7, 5.0)])
    for x in (WX + T / 2, EX - T / 2):
        c.wall("z", x, N + T, S - T, GROUND, m["brick"], thick=T)
        c.wall("z", x, N + T, S - T, EAVES, m["boards"], thick=T, bottom=GROUND)
        gable_end(c, x, S, D, EAVES, RISE, m["boards"])
    # Weatherboard lines on the front and back (laps every 0.25 m), a brick band at the floor.
    for k in range(int((EAVES - GROUND) / 0.25)):
        y = GROUND + 0.2 + k * 0.25
        for z, o in ((S, 1), (N, -1)):
            c.box((0, y, z + o * 0.01), (W, 0.03, 0.03), m["frame"] if wear == "new" else m["post"])
    c.box((0, GROUND, S + 0.03), (W + 0.06, 0.16, 0.08), m["brick_dark"])
    # Windows and their brick heads and stone sills.
    for x in LOW_WINDOWS:
        ow.window(c, m, wear, "x", fz, x, 1.2, 0.9, 2.2, boarded=True)
        c.box((x, 2.32, S + 0.02), (1.5, 0.24, 0.1), m["brick_dark"])
        c.box((x, 0.84, S + 0.06), (1.4, 0.1, 0.18), m["stone"])
    for x in UP_WINDOWS:
        ow.window(c, m, wear, "x", fz, x, 1.0, 3.7, 5.0)
        c.box((x, 3.64, S + 0.06), (1.2, 0.08, 0.14), m["frame"])
    ow.window(c, m, wear, "x", bz, -1.5, 1.2, 0.9, 2.2, boarded=True, out=-1.0)
    for x in (-1.5, 1.5):
        ow.window(c, m, wear, "x", bz, x, 1.0, 3.7, 5.0, out=-1.0)
    # The front door and step; the back door.
    c.box((DOOR_X, 0.06, S + 0.25), (1.5, 0.12, 0.5), m["stone"])
    c.box((DOOR_X, DOOR_H + 0.14, S + 0.02), (1.4, 0.24, 0.1), m["brick_dark"])
    if wear == "derelict":
        c.box((DOOR_X + 0.9, 0.05, S + 1.5), (DOOR_W - 0.05, 0.06, DOOR_H - 0.05), m["door"], solid=True)    # off, lying on the street side
        c.box((DOOR_X - DOOR_W / 2 + 0.04, DOOR_H / 2, fz), (0.06, DOOR_H, T), m["post"])                   # the bare frame
        c.box((BACK_DOOR_X, 1.05, bz), (1.0, 2.1, 0.08), m["board"], solid=True)                            # back door boarded
    else:
        c.box((DOOR_X, DOOR_H / 2, fz), (DOOR_W, DOOR_H, 0.08), m["door"], solid=True)
        c.box((DOOR_X + 0.38, 1.0, S + 0.02), (0.06, 0.06, 0.06), m["frame"])
        c.box((BACK_DOOR_X, 1.05, bz), (1.0, 2.1, 0.08), m["door"], solid=True)
    # Floors: boards below; the upper floor (the room's ceiling), with the hole in a derelict one.
    c.box((0, 0.02, -D / 2), (W - 2 * T, 0.04, D - 2 * T), m["floor"])
    ix0, ix1, iz0, iz1 = WX + T, EX - T, N + T, S - T
    if wear == "derelict":
        hx0, hx1, hz0, hz1 = HOLE
        for x0, x1, z0, z1 in ((ix0, hx0, iz0, iz1), (hx0, ix1, hz1, iz1), (hx1, ix1, iz0, hz1)):
            if x1 - x0 > 0.01 and z1 - z0 > 0.01:
                c.box(((x0 + x1) / 2, GROUND + 0.1, (z0 + z1) / 2), (x1 - x0, 0.2, z1 - z0), m["floor"], solid=True)
    else:
        c.box((0, GROUND + 0.1, -D / 2), (ix1 - ix0, 0.2, iz1 - iz0), m["floor"], solid=True)
    for k in range(5):
        x = ix0 + 0.5 + k * (ix1 - ix0 - 1.0) / 4
        if wear == "derelict" and HOLE[0] < x < HOLE[1]:
            c.beam((x, GROUND - 0.1, HOLE[3]), (x - 0.3, 0.3, HOLE[2] + 0.4), 0.18, 0.18, m["beam"], solid=True)    # a joist down
            continue
        c.box((x, GROUND - 0.1, -D / 2), (0.18, 0.2, D - 2 * T), m["beam"])
    # The roof.
    sg = ow.sag(wear)
    if wear == "new":
        c.gable((0, EAVES, -D / 2), (W + 0.5, D + 0.6), RISE, m["slate"], ridge="x")
    elif wear == "old":
        n = 5
        for k in range(n):
            x0 = -(W + 0.5) / 2 + k * (W + 0.5) / n
            r = RISE - sg * math.sin(math.pi * (k + 0.5) / n)
            c.gable((x0 + (W + 0.5) / (2 * n), EAVES - sg * 0.5 * math.sin(math.pi * (k + 0.5) / n), -D / 2),
                    ((W + 0.5) / n + 0.02, D + 0.6), r, m["slate"], ridge="x")
        c.box((-1.6, EAVES + 1.3, -1.6), (1.1, 0.06, 0.9), m["slate"])          # a slipped slate patch, lighter for being newer
    else:
        zf, zb, zr = S + 0.3, N - 0.3, -D / 2
        y_ridge = EAVES + RISE - sg
        for x0, x1, front in ((-(W + 0.5) / 2, (W + 0.5) / 2, True), (-(W + 0.5) / 2, HOLE[0], False)):
            xm, wd = (x0 + x1) / 2, x1 - x0
            c.beam((xm, EAVES, zf if front else zb), (xm, y_ridge, zr), wd, 0.14, m["slate"], solid=True)
        for x in (1.2, 2.4, 3.6):                                               # rafters left over the hole
            c.beam((x, EAVES, zb), (x, y_ridge, zr), 0.12, 0.14, m["beam"])
        # What fell: a piece of the roof leaning from the floor to the hole's edge, slates and laths round it.
        c.beam((2.3, 0.15, -6.2), (2.0, GROUND - 0.2, -4.0), 2.6, 0.16, m["slate"], solid=True)
        for x, z, s in ((1.0, -5.9, 0.5), (3.0, -4.6, 0.4), (1.6, -4.4, 0.3), (3.2, -6.3, 0.45)):
            c.box((x, s / 2, z), (s * 1.6, s, s * 1.2), m["rubble"], solid=True)
        c.box((-2.2, 0.25, -5.5), (0.9, 0.5, 0.5), m["post"], solid=True)        # a broken chest left behind
        ow.weeds(c, m["weeds"], [(-3.5, 0.5, 0.5), (-0.6, 0.4, 0.4), (1.7, 0.45, 0.6), (3.6, 0.5, 0.5),
                                 (2.6, -5.2, 0.4), (4.4, -2.0, 0.6), (-4.4, -4.5, 0.5)])
    if wear == "old":                                                           # newer boards over a rotten patch; damp at the foot
        c.box((-1.2, 4.4, S + 0.04), (1.6, 0.9, 0.04), m["patch"])
        c.box((0, 0.25, S + 0.02), (W, 0.5, 0.03), m["damp"])
    # The chimney on the west gable.
    cx = WX + 0.5
    c.box((cx, (EAVES + RISE + 1.1) / 2 + 0.3, -D / 2), (0.8, EAVES + RISE + 0.5, 1.0), m["brick"], solid=True)
    c.box((cx, EAVES + RISE + 1.0, -D / 2), (0.9, 0.12, 1.1), m["brick_dark"])
    if wear != "derelict":
        c.box((cx, EAVES + RISE + 1.25, -D / 2), (0.25, 0.35, 0.25), m["brick_dark"])
    note = {"new": "as built: fresh cream boards, green door, glass in every pane",
            "old": "weathered: faded boards with a newer patch, a sagging ridge and a slipped slate patch, a cracked pane, damp at the foot",
            "derelict": "given up: door off and lying before the step (walked into), ground windows boarded, upper ones broken, the back of the roof fallen into the room (solid), weeds"}[wear]
    c.done("An Oxgate house on the Street, %s: red brick below, painted weatherboards above, slate roof along the street, chimney on the west gable; 8 x 7 m. "
           "Zero on the ground at the middle of the front face; the house to the north. Solid shape: 'solid-colonly'." % note,
           shots=(("front", 25, 16), ("back", 205, 16)), middle=bl((0, 3.5, -3.5)))

# ---------------------------------------------------------------------------------------
# The wide yard gate.
GATE_W, PIER, GATE_H = 4.6, 0.6, 1.8
for wear in ow.WEARS:
    m = mats(wear)
    g = Build("oxgate_gate_" + wear)
    for s in (-1, 1):
        x = s * (GATE_W / 2 + PIER / 2)
        g.box((x, 1.3, 0), (PIER, 2.6, PIER), m["brick"], solid=True)
        g.box((x, 2.66, 0), (PIER + 0.12, 0.12, PIER + 0.12), m["stone"])
    leaf = GATE_W / 2 - 0.05
    if wear == "derelict":
        g.beam((-GATE_W / 2 + 0.1, 1.9, -0.1), (-GATE_W / 2 + 0.6, 0.3, -leaf + 0.2), 0.06, 1.0, m["post"], solid=True)    # askew, on one hinge
        g.box((0.9, 0.04, -2.6), (leaf, 0.06, GATE_H), m["post"], solid=True)                                              # down in the yard
        ow.weeds(g, m["weeds"], [(-1.5, -0.3, 0.5), (1.6, 0.4, 0.6), (0.2, -1.2, 0.4)])
    else:
        for s in (-1, 1):
            x = s * (GATE_W / 2 - 0.05)
            g.box((x, 0.2 + GATE_H / 2, -leaf / 2 - 0.05), (0.05, GATE_H, leaf), m["door"], solid=True)    # open into the yard
            for y in (0.45, 1.1, 1.75):
                g.box((x - s * 0.04, y, -leaf / 2 - 0.05), (0.04, 0.12, leaf), m["post"])
            g.beam((x - s * 0.05, 0.4, -0.15), (x - s * 0.05, 1.8, -leaf + 0.1), 0.04, 0.12, m["post"])
        if wear == "old":
            g.box((GATE_W / 2 - 0.12, 1.1, -1.2), (0.06, 0.14, 0.5), m["dark"])   # a plank gone
    g.done("An Oxgate yard gate, %s: two brick piers 4.6 m apart; %s. Zero on the ground at the middle of the gateway, the yard to the north (-z). Solid shape: 'solid-colonly'."
           % (wear, "one leaf askew and one down in the yard" if wear == "derelict" else "two plank leaves standing open into the yard"),
           shots=(("front", 25, 8), ("back", 205, 8)), middle=bl((0, 1.2, -1.0)))

# ---------------------------------------------------------------------------------------
# The cart shed at the back of a yard.
SHED_W, SHED_D, SHED_FRONT, SHED_BACK = 6.0, 4.0, 2.9, 2.3
for wear in ow.WEARS:
    m = mats(wear)
    s = Build("oxgate_shed_" + wear)
    WX, EX, N = -SHED_W / 2, SHED_W / 2, -SHED_D
    s.wall("x", N + 0.05, WX, EX, SHED_BACK, m["post"], thick=0.1)
    for x in (WX + 0.05, EX - 0.05):
        s.wall("z", x, N, -0.3, SHED_BACK, m["post"], thick=0.1)
    for x in (WX + 0.1, 0.0, EX - 0.1):
        if wear == "derelict" and x == 0.0:
            s.beam((0.0, 0.0, -0.1), (0.5, SHED_FRONT - 0.2, -0.2), 0.16, 0.16, m["post"], solid=True)   # leaning
        else:
            s.box((x, SHED_FRONT / 2, -0.1), (0.16, SHED_FRONT, 0.16), m["post"], solid=True)
    sheets = [(-2.25, 1.5), (-0.75, 1.5), (0.75, 1.5), (2.25, 1.5)]
    for k, (x, wd) in enumerate(sheets):
        if wear == "derelict" and k in (1, 2):
            continue
        s.beam((x, SHED_FRONT + 0.05, 0.3), (x, SHED_BACK + 0.05, N - 0.3), wd + 0.04, 0.05, m["tin"], solid=True)
    if wear == "derelict":
        s.beam((1.2, 0.05, 1.4), (2.5, 0.35, 3.6), 1.5, 0.05, m["tin"], solid=True)                       # a sheet blown off
        ow.weeds(s, m["weeds"], [(-1.8, -1.5, 0.6), (0.6, -2.6, 0.5), (2.2, -0.6, 0.7), (-2.6, 0.6, 0.5)])
    else:
        s.box((-1.4, 0.6, -2.4), (2.4, 1.2, 1.6), m["hay"], solid=True)                                   # hay bales
        s.box((-1.4, 1.5, -2.6), (1.6, 0.6, 1.2), m["hay"], solid=True)
        if wear == "old":
            for x, z in ((-1.8, -1.0), (1.6, -2.8)):
                s.box((x, SHED_FRONT - 0.15 - 0.15 * (z / N), z), (0.9, 0.06, 0.7), m["brick"])            # rust
    s.done("An Oxgate cart shed, %s: open-fronted, 6 x 4 m, timber posts, boarded back and sides, a corrugated lean-to%s. "
           "Zero on the ground at the middle of the open front; the shed to the north. Solid shape: 'solid-colonly'."
           % (wear, "; half its sheets gone, one in the yard, a post leaning" if wear == "derelict" else ", hay inside"),
           shots=(("front", 25, 9), ("back", 205, 9)), middle=bl((0, 1.4, -2.0)))

# ---------------------------------------------------------------------------------------
# Yard End: the sale ring, the silo, the rails.
m = mats("old")
r = Build("oxgate_sale_ring")
SIDES, RAD, WALL_H = 12, 7.0, 3.6
chord = 2 * RAD * math.sin(math.pi / SIDES)
for k in range(SIDES):
    a = 2 * math.pi * (k + 0.5) / SIDES
    x, z = math.sin(a) * RAD * math.cos(math.pi / SIDES), math.cos(a) * RAD * math.cos(math.pi / SIDES)
    p0 = (math.sin(a - math.pi / SIDES) * RAD, math.cos(a - math.pi / SIDES) * RAD)
    p1 = (math.sin(a + math.pi / SIDES) * RAD, math.cos(a + math.pi / SIDES) * RAD)
    r.extrude([p0, p1], [(0.0, 0.0), (0.0, WALL_H), (-0.2, WALL_H), (-0.2, 0.0)], m["boards"], solid=True)
    r.beam((x * 1.07, WALL_H - 0.1, z * 1.07), (x * 0.25, WALL_H + 1.6, z * 0.25), chord * 1.08, 0.08, m["tin"], solid=True)
r.box((0, WALL_H + 1.9, 0), (3.0, 1.0, 3.0), m["boards"], solid=True)          # the lantern
r.gable((0, WALL_H + 2.4, 0), (3.4, 3.4), 0.9, m["tin"], ridge="x")
r.box((0, 1.1, RAD + 0.02), (1.6, 2.2, 0.1), m["door"], solid=True)            # the door, shut
r.box((0, 0.06, RAD + 0.5), (2.2, 0.12, 1.0), m["stone"])
for y in (0.6, 1.6, 2.6):
    for k in range(SIDES):
        a = 2 * math.pi * (k + 0.5) / SIDES
        r.box((math.sin(a) * (RAD + 0.02), y, math.cos(a) * (RAD + 0.02)), (0.04, 0.04, 0.04), m["post"])
r.done("Oxgate's sale ring (Yard End, 1921): a round building of painted boards, twelve sides, 14 m across, a tin roof and a raised lantern, a door to +z, shut. "
       "Zero on the ground at its middle. Solid shape: 'solid-colonly'.", shots=(("front", 25, 18), ("back", 205, 18)), middle=bl((0, 3.0, 0)))

m = mats("old")
o = Build("oxgate_silo")
SR, SH = 3.2, 24.0
ring = [(math.sin(2 * math.pi * k / 16) * SR, math.cos(2 * math.pi * k / 16) * SR) for k in range(16)]
concrete = oc.mat("concrete", "#b5afa3", rough=0.95)
o.slab(ring, 0.0, SH, concrete, solid=True)
for y in range(3, int(SH), 3):                                                  # the pour lines of the slip-form
    o.slab([(x * 1.01, z * 1.01) for x, z in ring], y - 0.04, y + 0.04, oc.mat("pour", "#a19b8f", rough=0.95))
o.slab([(x * 1.06, z * 1.06) for x, z in ring], SH, SH + 0.3, concrete, solid=True)
o.box((0, SH + 1.8, 0), (2.6, 3.0, 2.6), m["tin"], solid=True)                  # the headhouse
o.gable((0, SH + 3.3, 0), (3.0, 3.0), 0.8, m["tin"], ridge="x")
o.box((SR + 0.35, SH / 2, 0), (0.08, SH, 0.08), m["post"])                     # the ladder's rails
o.box((SR + 0.35, SH / 2, 0.5), (0.08, SH, 0.08), m["post"])
for y in range(1, int(SH)):
    o.box((SR + 0.35, y, 0.25), (0.05, 0.05, 0.5), m["post"])
o.beam((-SR - 4.0, 0.0, 0.0), (-SR - 0.2, SH + 1.0, 0.0), 0.7, 0.7, m["tin"], solid=True)      # the elevator leg from the intake
o.box((-SR - 4.4, 0.6, 0.0), (1.8, 1.2, 1.8), m["tin"], solid=True)                            # the intake pit's hopper
o.done("The Oxgate co-operative's concrete silo (1924), 24 m, 6.4 m across, pour lines, a tin headhouse, a ladder on its +x side and the elevator leg rising from an intake to -x. "
       "Zero on the ground at its middle. Solid shape: 'solid-colonly'.", shots=(("front", 25, 34), ("back", 205, 34)), middle=bl((0, 12.0, 0)))

m = mats("old")
f = Build("oxgate_rails")
for x in (-5.0, -2.5, 0.0, 2.5, 5.0):
    f.box((x, 0.65, 0), (0.14, 1.3, 0.14), m["post"])
for y in (0.45, 0.8, 1.15):
    f.box((0, y, 0.09), (10.0, 0.1, 0.05), m["post"])
f.hit((0, 0.65, 0), (10.1, 1.3, 0.2))
f.done("10 m of Oxgate post-and-rail fence (pens and paddocks): five posts, three rails, solid as one 1.3 m rail. Zero on the ground at its middle, along x. Solid shape: 'solid-colonly'.",
       shots=(("front", 25, 6), ("back", 205, 6)), middle=bl((0, 0.7, 0)))
