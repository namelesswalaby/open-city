#!/usr/bin/env python3
"""Oxgate's crossroads strip, a pad at a time, as Godot scenes (docs/towns/oxgate.md, detail drawing 6; walaby,
2026-12-15: "Yes, start Crossroads").

    python tools/make_oxgate_crossroads.py      writes mods/base/blocks/oxgate_strip_<row><w|e>.tscn and checks them

The strip lines the highway (col_-4_2, x -6450) from Rail Street to Maple Street: a row every 100 m, one business
each side, each on its own pad with a forecourt to the highway (tools/plan_oxgate_crossroads.py STRIP: its name,
width along the highway, depth and forecourt). The rows are the game's squares: west of the highway square -65,
east of it -64, so a pad is a block, and the game draws the side streets round it. Each building is Gemini's model
for it (staging/gemini/models.md), turned to face the highway, its front where the drawing has it: the forecourt's
depth back from the highway's edge in the drawing (x -6470 west, -6430 east, the highway at its planned 40 m; it is
two lanes on the map today, so the forecourt is 9 m deeper until it is widened). Do not edit a scene by hand:
change this and run it.
"""
import ast
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import night_glass_tscn                                     # noqa: E402  (a plain model's glass lit at night)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
import plan_oxgate_crossroads as C                          # noqa: E402  (the drawing: STRIP, HWY_X, W_HWY)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
LOT = 39.0                  # the lot's edge from the block's middle (core/square.gd LOT; the kerb is at 43)
CELL = 100.0
# A business's model: (its file, its footprint along its own x (the front's width) and z (its depth), its height[, zero's offset]).
MODELS = {"tire shop": ("kit_tire_shop", 24.0, 18.0, 6.8), "medical supply": ("kit_medical_supply", 30.0, 16.0, 6.4),
          "motel": ("kit_motor_court", 60.0, 12.0, 8.5), "pharmacy": ("kit_roadside_pharmacy", 30.0, 24.0, 7.9),
          "car dealer": ("kit_showroom", 34.0, 20.0, 8.7), "fast food": ("kit_drive_in_cafe", 12.0, 20.0, 5.7),
          "gas station": ("kit_gas_station", 18.0, 17.0, 6.1, 0.3), "bank": ("kit_branch_bank", 20.0, 18.0, 6.7),
          "drugstore": ("kit_drugstore", 30.0, 22.0, 7.4),
          "diner": ("kit_roadside_diner", 9.0, 18.0, 5.2),
          "strip mall": ("kit_strip_mall_unit", 36.0, 14.2, 5.4, 0.6, 6), "muffler shop": ("kit_muffler_shop", 22.0, 16.0, 6.3),
          "car wash": ("kit_tunnel_wash", 10.0, 26.0, 6.4), "shoe outlet": ("kit_shoe_outlet", 30.0, 20.0, 7.8),
          "used cars": ("kit_used_car_office", 14.0, 10.0, 5.0),
          "furniture store": ("kit_furniture_store", 30.0, 20.0, 7.2), "tire centre": ("kit_tire_centre", 26.0, 20.0, 6.8)}
# (A sixth: how many of the model stand side by side, every BAY metres, to make the drawing's building. A strip mall is
# six of Gemini's 6 m bays, each a 6 by 11 m shop with a 2.2 m covered walk in front: its front 7.7 m before its zero;
# the drawing's 14.2 m depth takes a metre of stoop at the back doors, so its zero is 0.6 m behind the middle.)
BAY = 6.0
# The forecourt's parking (walaby, 2026-12-15, to bays and cars on the lots: "you pretty much nailed it"): two rows of
# bays square to the highway, one against the building's front and one across a 7 m aisle, painted as the old city's
# car dealer has them (white lines 0.12 by 5.4 m every 2.7 m, core/blocks/paint.gd), each row at most ROW_MOST long so a
# block keeps under the game's 40 painted rectangles. Some bays hold a parked car (core/blocks/spawn.gd); a dealer's
# lot is full of its stock. A gas station's forecourt is its pumps and a car wash's its queue: no bays there.
STALL, STALL_W, AISLE, ROW_MOST = 5.4, 2.7, 7.0, 32.0
LINE = "Color(0.9, 0.9, 0.88, 1)"
NO_BAYS = ("gas station", "car wash")
STOCK = ("car dealer", "used cars")
# Parked cars cost a frame whether anyone drives them or not: each is a car with its own script every physics step.
# walaby's lag report of 2026-12-15 at the crossroads: 343 cars' scripts in reach, 11 fps, with every lot a quarter
# to four-fifths full (Windows 370). docs/lessons/what_we_missed.md, row 5: "few cars, near". So a pad parks a few,
# a lot of stock a few more; the bays stay painted, most of them empty, as a weekday afternoon's lot is.
CARS_MOST, STOCK_MOST = 6, 12
CARS = ["base:sedan", "base:sedan", "base:pickup"]
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.1, 0.1, 0.11, 1)",
           "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
# (A fifth number: how far the model's zero lies behind its footprint's middle. The gas station's zero is its forecourt's
# middle, its pad running from 8.2 m behind it to 8.8 m in front: art/kit_gas_station.py.)
ASPHALT = "Color(0.24, 0.24, 0.25, 1)"
BEHIND = 6.0                # the pad's asphalt reaches this far behind the building (a way round it to its back door)
# The pads in the order they are built: (the row's north street, z; the side of the highway). BUILT says how many stand.
ORDER = [(7550, "west"), (7550, "east"), (7650, "west"), (7650, "east"), (7750, "west"), (7750, "east"), (7850, "west"), (7850, "east"), (7950, "west"), (7950, "east"), (8050, "west"), (8050, "east"), (8150, "west"), (8150, "east"), (8250, "west"), (8250, "east"), (8350, "west"), (8350, "east")]
BUILT = 18

FACE_E = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, 0, %s)"      # the kit's +Z front turned to face east (+x)
FACE_W = "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, 0, %s)"      # and west (-x)
FACE_S = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)"


def block_name(row, side):
    return "oxgate_strip_%d%s" % ((row - C.ROWS[0]) // 100 + 1, side[0])


def square(row, side):
    return [int((C.HWY_X - CELL / 2) // CELL) if side == "west" else int((C.HWY_X + CELL / 2) // CELL), (row + 50) // 100]


def plan(row, side):
    """The building: (name, model, x, z, facing), its front's x, and the asphalt pad (x0, x1), in the block's own metres."""
    name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
    model = MODELS[name]
    off = model[4] if len(model) > 4 else 0.0
    sq = square(row, side)
    mid_x = sq[0] * CELL
    if side == "west":                                      # faces east, to the highway
        edge = C.HWY_X - C.W_HWY / 2 - mid_x                # the drawing's highway edge, from the block's middle
        front = edge - fore
        x = front - d / 2 - off
        pad = (front - d - BEHIND, LOT)
        face = FACE_E
    else:
        edge = C.HWY_X + C.W_HWY / 2 - mid_x
        front = edge + fore
        x = front + d / 2 + off
        pad = (-LOT, front + d + BEHIND)
        face = FACE_W
    return (name, model, x, 0.0, face), front, pad


# A pad as a shopping center (walaby, 2026-12-15: "the lots are too spacious. commercial space irl packs in as many
# stores as they can on a lot. its pretty common for the owner to have an anchor store and make money renting the rest
# of it ... wal mart does this with an outbuilding"). The anchor and a row of rented bays across the back, their fronts
# on one line facing the highway; a double row of back-to-back bays between two aisles; outparcels on the highway side,
# facing the highway (walaby, the same morning: "face the highway"), short of its planned edge. In the west pad's own metres (x towards the highway, the drawing's
# edge at HWY_EDGE); the east pad is its mirror. Each building: (label, model, its front's x, its middle's z, its width
# along z, faces the highway "hwy" or the lot "lot", units).
HWY_EDGE = C.HWY_X - C.W_HWY / 2 - (C.HWY_X - CELL / 2)    # 30: the drawing's highway edge, from the west pad's middle
AISLE_C = 6.5               # each aisle: a car turns out of a bay into it
DOUBLE = 2 * STALL          # a double row of bays, back to back, sharing their lines
CENTERS = {}
# The other pads: (title, anchor, outparcels, the back row's
# front). The rest of the back row from -BACK_ROW to BACK_ROW is rented bays; the outparcels stand along the highway
# side, OUT_GAP apart. A pad not here keeps its one business on its lot: the car dealer and the used-car lot (their
# lots are their stock) and, until it is rebuilt, any pad still waiting.
BACK_ROW, OUT_GAP = 36.0, 6.0
BACK = LOT - 1.0            # the back row's backs, 1 m in from the pad's back edge: its deliveries come from the back street
SETBACK_OUT = 3.0           # an outparcel's front at least this far back from the highway's planned edge: a planted strip, its sign
SIDEWAYS = ("car wash",)    # turned with its length along the highway, its tunnel running north to south (26 m: too deep to face it)
TABLE = {
    (7550, "west"): ("Rail Street Plaza", "drugstore", ["tire shop", "diner"]),
    (7550, "east"): ("Station Square", "medical supply", ["bank", "fast food"]),
    (7650, "west"): ("The Wayfarer", "motel", ["diner", "gas station"]),
    (7650, "east"): ("Elm Corner Shops", "pharmacy", ["gas station", "muffler shop"]),
    (7750, "east"): ("Elm Street Center", "furniture store", ["fast food", "gas station"]),
    (7850, "west"): ("University Plaza", "tire centre", ["gas station", "fast food"]),
    (7850, "east"): ("Avenue Shops", "shoe outlet", ["bank", "diner"]),
    (7950, "west"): ("Crossroads Center", "drugstore", ["bank", "muffler shop"]),
    (7950, "east"): ("Main Street Commons", "medical supply", ["gas station", "diner"]),
    (8050, "west"): ("Court Street Plaza", "furniture store", ["fast food", "tire shop"]),
    (8050, "east"): ("Courtside Shops", "drugstore", ["diner", "bank"]),
    (8150, "west"): ("Walnut Plaza", "shoe outlet", ["fast food", "gas station"]),
    (8150, "east"): ("Walnut Auto Center", "tire centre", ["muffler shop", "diner"]),
    (8250, "west"): ("Poplar Center", "medical supply", ["car wash", "fast food"]),
    (8250, "east"): ("Poplar Shops", "shoe outlet", ["bank", "fast food"]),
    (8350, "east"): ("Oak Street Plaza", "drugstore", ["tire shop", "diner"]),
}


def _from_table(key):
    """A center from its line of TABLE: the anchor's back at BACK, its front (and the bays') before it; the rest of the
    back row bays; the double row and its aisles; the outparcels' lot sides on the far aisle, centred along the pad."""
    title, anchor, outs = TABLE[key]
    aw, ad = MODELS[anchor][1], MODELS[anchor][2]
    front = -BACK + ad
    units = int((2 * BACK_ROW - aw) // BAY) if anchor != "motel" else 0
    blds = [("Anchor", anchor, front, -BACK_ROW + aw / 2, aw, "hwy", 1)]
    if units:
        blds.append(("Bays", "strip mall", front, -BACK_ROW + aw + units * BAY / 2, units * BAY, "hwy", units))
    ox = front + AISLE_C + DOUBLE + AISLE_C
    along = [MODELS[o][2] if o in SIDEWAYS else MODELS[o][1] for o in outs]     # each one's length along the highway
    across = [MODELS[o][1] if o in SIDEWAYS else MODELS[o][2] for o in outs]    # and its depth towards it
    z = -(sum(along) + OUT_GAP * (len(outs) - 1)) / 2
    for o, w, d in zip(outs, along, across):
        blds.append(("Out" + o.title().replace(" ", ""), o, ox + d, z + w / 2, w, "side" if o in SIDEWAYS else "hwy", 1))
        z += w + OUT_GAP
    return {"title": title, "buildings": blds, "double": (front + AISLE_C, -33.0, 33.0)}


CENTERS.update({k: _from_table(k) for k in TABLE})


def center(row, side):
    """A center's buildings [(label, model, x, z, face, units)] in the pad's own metres, and its double row of bays
    (x of its middle, z0, z1), or None if the pad is not a center."""
    spec = CENTERS.get((row, side))
    if spec is None:
        return None
    m = 1 if side == "west" else -1                         # the east pad is the west's mirror
    out = []
    for label, kind, front, z, w, faces, units in spec["buildings"]:
        model = MODELS[kind]
        if faces == "side":                                 # its length along the highway, its front to the south; `front` its highway side
            x = front - model[1] / 2
            out.append((label, model, m * x, z, FACE_S, units, tuple(sorted((front * m, (front - model[1]) * m))), w))
            continue
        d, off = model[2], (model[4] if len(model) > 4 else 0.0)
        toward = 1 if faces == "hwy" else -1                # which way its front looks, along the west pad's x
        x = front - toward * (d / 2 + off)
        face = FACE_E if (toward * m) > 0 else FACE_W
        out.append((label, model, m * x, z, face, units, tuple(sorted((front * m, (front - toward * d) * m))), w))
    dx, z0, z1 = spec["double"]
    return out, (m * (dx + DOUBLE / 2), z0, z1)


PYLON_W, PYLON_D = 5.8, 0.9 # a pad's tall sign (art/oxgate_pylons.py): its plinth, square across the highway
PYLON_IN = 0.3              # its plinth's end this far inside the highway's planned edge


def pylon_at(row, side):
    """Where the pad's tall sign stands (x, z) in its own metres: on the planted strip, between a center's two
    outparcels, or at the south end of a car lot's forecourt; square across the highway, read both ways."""
    m = 1 if side == "west" else -1
    x = HWY_EDGE - PYLON_IN - PYLON_W / 2
    c = center(row, side)
    if c is None:
        return m * x, 30.0
    outs = sorted([b for b in c[0] if b[0].startswith("Out")], key=lambda b: b[3])
    z = (outs[0][3] + outs[0][7] / 2 + outs[1][3] - outs[1][7] / 2) / 2 if len(outs) > 1 else 30.0
    return m * x, z


# Green in a center's lot (walaby, 2026-12-15, of Oxgate from above: "looking like it was built by a robot on a grid";
# item 553, point 3). The planted strip the outparcels stand behind was a rule and no grass: it is painted now, from
# SETBACK_OUT inside the highway's planned edge to the lot's edge, trees on it clear of the tall sign, a driveway's
# width of asphalt left at each end. And the double row of bays ends in a planted island with a tree, both ends.
GRASS = "Color(0.36, 0.4, 0.26, 1)"
DRIVEWAY = 8.0
TREES = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"],
         "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [5.0, 8.0]}


# A center's double row as models (item 553, point 3; Windows 390). A center has room for the one double row it has,
# but its 25 painted lines, 12 cm wide across the camera's view, break up from the air: seen from 105 m, nine showed.
# Gemini's kit_bay_rows (12 bays a side, 32.4 m) and kit_bay_rows_6 laid along the row, a planted island between the
# two and one at each end, 54 m of bays and islands in the row's 66 m. "a": the twelve to the north; "b": to the south.
# (Which way round by the pad's place, so that neither the center across the highway nor the next along it matches.)
ROWS_DONE = [(7750, "east"), (7550, "west"), (7550, "east"), (7650, "west"), (7650, "east"),
             (7850, "west"), (7850, "east"), (7950, "west"), (7950, "east"), (8050, "west"), (8050, "east"),
             (8150, "west"), (8150, "east"), (8250, "west"), (8250, "east"), (8350, "east")]
ROW_MODELS = {(r, sd): "a" if ((r - 7550) // 100 + (sd == "east")) % 2 else "b" for r, sd in ROWS_DONE}
ROW_KITS = {12: "kit_bay_rows", 6: "kit_bay_rows_6"}


def row_models(row, side):
    """A center's modelled double row: its pieces [(bays a side, z of its middle)] and its islands [(name, z of its
    middle, its length along z)], or None if its lines are painted."""
    how = ROW_MODELS.get((row, side))
    if how is None:
        return None
    _, (dx, z0, z1) = center(row, side)
    t = 1 if how == "a" else -1
    twelve, six, mid = 12 * STALL_W, 6 * STALL_W, 2 * STALL_W
    a = -(twelve + mid + six) / 2                           # the twelve's far end
    end = (z1 - z0 - (twelve + mid + six)) / 2              # each end island's length
    pieces = [(12, t * (a + twelve / 2)), (6, t * (a + twelve + mid + six / 2))]
    islands = sorted([("IslandNorth", z0 + end / 2, end), ("IslandMiddle", t * (a + twelve + mid / 2), mid), ("IslandSouth", z1 - end / 2, end)], key=lambda q: q[1])
    return pieces, islands


def green(row, side):
    """A center's grass, in its own metres: [(name, x, z, across x, along z)], and its trees as scatter entries."""
    c = center(row, side)
    m = 1 if side == "west" else -1
    _, (dx, z0, z1) = c
    n = int((z1 - z0) // STALL_W)
    x0, x1 = HWY_EDGE - SETBACK_OUT, LOT
    out = [("Verge", m * (x0 + x1) / 2, 0.0, x1 - x0, 2 * (LOT - DRIVEWAY)),
           ("IslandNorth", dx, z0 + STALL_W / 2, DOUBLE, STALL_W), ("IslandSouth", dx, z0 + (n - 0.5) * STALL_W, DOUBLE, STALL_W)]
    if row_models(row, side):
        out = out[:1] + [(nm, dx, z, DOUBLE, d) for nm, z, d in row_models(row, side)[1]]
    px, pz = pylon_at(row, side)
    vx = sorted((m * (x0 + 2.5), m * (x1 - 3.0)))
    trees = [dict(TREES, kind="tree", count=3, area=[round(vx[0], 2), -(LOT - DRIVEWAY - 2.0), round(vx[1], 2), LOT - DRIVEWAY - 2.0], gap=9.0,
                  seed=row % 97 + (0 if side == "west" else 50), clear=[[round(px, 2), round(pz, 2), 7.0]], anywhere=True)]
    trees += [dict(TREES, kind="tree", count=1, area=[round(dx - 2.5, 2), round(z - 0.4, 2), round(dx + 2.5, 2), round(z + 0.4, 2)], gap=1.0,
                   seed=k + 1, clear=[], anywhere=True) for k, (_, _, z, _, _) in enumerate(out[1:])]
    return out, trees


def bays(row, side):
    """The forecourt's bay lines [(x, z)] (each 0.12 by STALL, along x) and its parked cars [(x, z, kind, colour)]."""
    import random
    c = center(row, side)
    if c is not None:                                       # a center: one double row, its lines shared by both sides
        _, (dx, z0, z1) = c
        n = int((z1 - z0) // STALL_W)
        lines = [(dx, z0 + i * STALL_W) for i in range(n + 1)]
        rnd = random.Random(row * 2 + (0 if side == "west" else 1))
        stalls = [(dx + sgn_ * STALL / 2, z0 + (i + 0.5) * STALL_W) for sgn_ in (-1, 1) for i in range(1, n - 1)]   # (the end pairs are islands)
        if row_models(row, side):                           # (the lines are the models': none painted)
            lines = []
            stalls = [(dx + sgn_ * STALL / 2, zc + (i + 0.5 - c / 2) * STALL_W) for sgn_ in (-1, 1) for c, zc in row_models(row, side)[0] for i in range(c)]
        cars = [(x, z, rnd.choice(CARS), rnd.choice(COLOURS)) for x, z in stalls if rnd.random() < 0.35]
        rnd.shuffle(cars)
        return lines, cars[:CARS_MOST]
    name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
    if name in NO_BAYS:
        return [], []
    (_, _, _, _, _), front, _pad = plan(row, side)
    sgn = 1 if side == "west" else -1                       # the forecourt lies this way of the front, along x
    n = int(min(w + 6.0, ROW_MOST) // STALL_W)              # stalls a row: the front's width and a little, at most ROW_MOST
    z0 = -n * STALL_W / 2
    rows = [front + sgn * (0.5 + STALL / 2), front + sgn * (0.5 + STALL + AISLE + STALL / 2)]
    rows = [r for r in rows if abs(r) + STALL / 2 <= LOT]   # (a row that would leave the lot is left out)
    lines = [(r, z0 + i * STALL_W) for r in rows for i in range(n + 1)]
    rnd = random.Random(row * 2 + (0 if side == "west" else 1))
    stalls = [(r, z0 + (i + 0.5) * STALL_W) for r in rows for i in range(n)]
    full = 0.8 if name in STOCK else 0.25
    cars = [(x, z, rnd.choice(CARS), rnd.choice(COLOURS)) for x, z in stalls if rnd.random() < full]
    rnd.shuffle(cars)
    if (row, side) == (7750, "west") and cars:
        # Demonstrator faces the highway. Reuse one stock bay and its simulation slot.
        cars[0] = (*cars[0][:2], "base:switchback", "Color(0.957, 0.945, 0.91, 1)")
    return lines, cars[:STOCK_MOST if name in STOCK else CARS_MOST]


# A building's dress: what makes one instance of a shared model a named place, stood at that instance's own place and
# turn. {(row, side): {the building's label: (the dress's model, its node's suffix, its height)}}. NOW.md item 555
# (walaby, 2026-12-15): the cafe opposite the car dealer is Gully's Burgers & Fries (art/oxgate_gullys.py): its fascia,
# the gull on its roof, its menu. The cafe model, the center's sign, its lot and its other tenants are not changed.
DRESS = {(7750, "west"): {"CarDealer": ("oxgate_motors", "Trim", 8.2)},
         (7750, "east"): {"OutFastFood": ("oxgate_gullys", "Gullys", 9.3)}}


# What there is to play in a dressed building: {(row, side): [(the dress's node, the node's name, the group its keeper looks
# in, its file's id, its place and turn in the building's own metres)]}. Gully's (its floor at y 0.08): a cabinet by the
# front window at the right, its back to the glass and its screen to the room, clear of the door's way in and the last
# booth; the owner's guitar on the left wall, on the tiles between two windows and two booths, for whoever wants it (mods/base/scripts/arcade.gd,
# guitar.gd; played by tools/arcade.gd --arcade-at=gullys).
PLAY = {(7750, "east"): [("OutFastFoodGullys", "Arcade", "arcade", "test_arcade", "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 2.6, 0.08, 8.34)"),
                         ("OutFastFoodGullys", "Guitar", "guitar", "test_guitar", "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -5.74, 0.08, 5.35)")]}


# What a center lights at night (NOW.md item 650, piece 6: at night Gully's strip had its own fascia lit and its tall
# sign black and the gas canopy dark). {(row, side): {a node under Buildings: (the lit role in its model, its colour by
# day, how bright at full night)}}, each lit by core/blocks/night_glass.gd with every piece of the role lit. One center
# first; the other centers' signs follow one at a time.
NIGHT_LIT = {(7750, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6),
                              "OutGasStation": ("lamp_canopy", "Color(1, 0.965, 0.875, 1)", 2.2)},
             (7850, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6),
                              "OutGasStation": ("lamp_canopy", "Color(1, 0.965, 0.875, 1)", 2.2)},
             (7650, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6),
                              "OutGasStation": ("lamp_canopy", "Color(1, 0.965, 0.875, 1)", 2.2)},
             (7650, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6),
                              "OutGasStation": ("lamp_canopy", "Color(1, 0.965, 0.875, 1)", 2.2)},
             (7950, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6),
                              "OutGasStation": ("lamp_canopy", "Color(1, 0.965, 0.875, 1)", 2.2)},
             (8150, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6),
                              "OutGasStation": ("lamp_canopy", "Color(1, 0.965, 0.875, 1)", 2.2)},
             (7550, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (7550, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (7850, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (7950, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8050, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8050, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8150, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8250, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8250, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8350, "east"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (7750, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)},
             (8350, "west"): {"Sign": ("lamp_sign", "Color(1, 0.957, 0.863, 1)", 1.6)}}


# Street things a pad keeps instead of the map's scatter round it (core/square.gd street_things: a block's own
# "street_mix": false and its "street_things"). Motors' pavement on the highway had a bench at z 7824.5 across the way
# a driver leaves the lot (Windows 631's filmed trip, docs/towns/oxgate_design.md): the bench was the bus shelter's, at z 24.1
# from the pad's middle. The shelter moves 5.4 m south (z 29.5, its 3.2 m clear of the bin at 34): the ways a car crosses
# that pavement, in at z -18, out at -8.6 and +16, are clear. The other fourteen stand where the scatter stood them
# (read from core/square.gd street_things for the square (-65, 78)): [id, x, z, turn in degrees].
STREET_KEEP = {(7750, "west"): [
    ["base:sign", -42.35, 13.04, 0], ["base:hydrant", -42.35, -9.65, -90], ["base:bin", -42.35, -23.9, -90], ["base:sign", -42.35, -33.04, 0],
    ["base:hydrant", 42.35, -31.38, 90], ["base:sign", 42.35, -24.21, 180], ["base:post_box", 42.35, -11.39, -90],
    ["base:post_box", 42.35, 13.09, -90], ["base:bus_shelter", 42.35, 29.5, 90], ["base:bin", 42.35, 33.96, 90],
    ["base:hydrant", 22.4, -42.35, 180], ["base:bench", 31.78, -39.55, 180],
    ["base:bin", 33.17, 42.35, 0], ["base:hydrant", 20.43, 42.35, 0], ["base:sign", -11.89, 42.35, 90]]}


# The night light on the two dealers' and drive-in's fronts (core/blocks/lamp.gd), [(x, z, settings)] in the pad's metres.
# Oxgate Motors floods its forecourt: two lot posts at the ends of bay lines. Gully's has its lit sign's spill on the
# ground in front of it, no post, so nothing of it shows by day.
FRONT_LAMPS = {(7750, "west"): [(10.3, -9.45, []), (10.3, 9.45, [])],
               (7750, "east"): [(-26.6, -12.0, ["post = false", "energy = 3.5"])]}
SPILL_HEIGHT = 3.6
LAMP_RES = '[ext_resource type="Script" path="res://core/blocks/lamp.gd" id="lamp"]'


def front_lamp_nodes(row, side):
    out = ['[node name="Lamps" type="Node3D" parent="."]', ''] if (row, side) in FRONT_LAMPS else []
    for i, (x, z, settings) in enumerate(FRONT_LAMPS.get((row, side), [])):
        out += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (i + 1),
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)' % (x, SPILL_HEIGHT if settings else 0, z),
                'script = ExtResource("lamp")'] + settings + ['']
    return out


ART = os.path.join(HERE, "..", "art", "data")
PAINTED = os.path.join(HERE, "..", "mods", "base", "painted.json")
# The kinds with nobody in them at night: tools/make_painted_json.py's DARK, read from there.
DARK = ast.literal_eval(re.search(r"^DARK = (\(.*?\))", open(os.path.join(HERE, "make_painted_json.py"), encoding="utf-8").read(), re.M | re.S).group(1))


def roles(g):
    """The materials a model is built with, from its own file (mods/base/models/<g>.glb, the glTF's JSON chunk): what
    core/blocks/night_glass.gd looks for by name. Not art/data/<g>.json, whose list can name a part the built model has
    not got (oxgate_gullys lists "glass" and has none)."""
    import struct
    f = os.path.join(HERE, "..", "mods", "base", "models", g + ".glb")
    if not os.path.exists(f):
        return []
    with open(f, "rb") as fh:
        head = fh.read(20)
        j = json.loads(fh.read(struct.unpack("<I", head[12:16])[0]))
    return [m.get("name", "") for m in j.get("materials", [])]


def lights(g):
    """A model with window glass (its "glass" part, art/data/<model>.json) that somebody is in at night."""
    return "glass" in roles(g) and not any(k in g for k in DARK)


def glass_node(node):
    """A NightGlass in a building whose model has glass (night_glass_tscn): a painted model's own window list lights it
    instead, and oxgate_painted.dress drops this there."""
    out = []
    night_glass_tscn.child(lambda line: out.extend(line.split("\n")), "Buildings/" + node)
    return out


def night_nodes(row, side):
    """The night_glass nodes that light a center's sign and canopy (NIGHT_LIT), as lines of its scene."""
    out = []
    for node, (role, day, power) in NIGHT_LIT.get((row, side), {}).items():
        out += ['[node name="NightLit" type="Node3D" parent="Buildings/%s"]' % node, 'script = ExtResource("night_glass")',
                'target = NodePath("..")', 'role = "%s"' % role, 'share = 1.0', 'glass = %s' % day,
                'lamp = Color(1, 0.93, 0.8, 1)', 'power = %s' % power, '']
    return out


def write_center(row, side):
    nm = block_name(row, side)
    spec = CENTERS[(row, side)]
    builds, _ = center(row, side)
    lines, cars = bays(row, side)
    dress = DRESS.get((row, side), {})
    rowm = row_models(row, side)
    models = sorted(set(b[1][0] for b in builds) | {pylon_model(row, side)} | {d[0] for d in dress.values()} | ({ROW_KITS[c] for c, _ in rowm[0]} if rowm else set()))
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    if (row, side) in NIGHT_LIT or any(lights(b[1][0]) for b in builds) or any(lights(d[0]) for d in dress.values()):
        out += ['[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]']
    out += [LAMP_RES] if (row, side) in FRONT_LAMPS else []
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (mm, mm) for mm in models]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")',
            'title = "%s, the highway strip, Oxgate"' % spec["title"], 'ground_color = Color(0.36, 0.4, 0.26, 1)', 'street_fill = 0.3',
            'more = ' + json.dumps({"scatter": green(row, side)[1]}),
            'metadata/_about = "A shopping center on Oxgate\'s highway strip (docs/towns/oxgate.md, detail drawing 6): an anchor and rented bays '
            'across the back, shared parking, outparcels by the highway. Written by tools/make_oxgate_crossroads.py: do not edit by hand."', '',
            '[node name="Pad" type="Node3D" parent="."]', 'transform = ' + FACE_S % (0.0, 0.0),
            'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (2 * LOT, 2 * LOT), 'color = %s' % ASPHALT, '',
            '[node name="Green" type="Node3D" parent="."]', '']
    for gname, gx, gz, gw, gd in green(row, side)[0]:
        out += ['[node name="%s" type="Node3D" parent="Green"]' % gname, 'transform = ' + FACE_S % (round(gx, 2), round(gz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(gw, 2), round(gd, 2)), 'color = %s' % GRASS, '']
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for label, model, x, z, face, units, _, _ in builds:
        for k in range(units):
            along = (k - (units - 1) / 2) * BAY
            out += ['[node name="%s%s" parent="Buildings" instance=ExtResource("%s")]' % (label, k + 1 if units > 1 else "", model[0]),
                    'transform = ' + face % (round(x, 2), round(z + along, 2)), 'metadata/pad = "%s"' % label.lower(),
                    'metadata/height = %s' % model[3], 'metadata/walk_in = true', '']
            out += glass_node("%s%s" % (label, k + 1 if units > 1 else "")) if lights(model[0]) else []
        if label in dress:
            out += ['[node name="%s%s" parent="Buildings" instance=ExtResource("%s")]' % (label, dress[label][1], dress[label][0]),
                    'transform = ' + face % (round(x, 2), round(z, 2)), 'metadata/pad = false', 'metadata/height = %s' % dress[label][2], '']
            out += glass_node(label + dress[label][1]) if lights(dress[label][0]) else []
    for where, name, what, ident, at in PLAY.get((row, side), []):
        out += ['[node name="%s" type="Node3D" parent="Buildings/%s" groups=["%s_places"]]' % (name, where, what), 'transform = ' + at,
                'metadata/%s = "%s"' % (what, ident), '']
    out += sign_nodes(row, side)
    out += night_nodes(row, side)
    out += front_lamp_nodes(row, side)
    out += ['[node name="Bays" type="Node3D" parent="."]', '']
    for i, (bx, bz) in enumerate(lines):
        out += ['[node name="Bay%d" type="Node3D" parent="Bays"]' % (i + 1), 'transform = ' + FACE_S % (round(bx, 2), round(bz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, 0.12)' % DOUBLE, 'color = %s' % LINE, '']
    for i, (c, zc) in enumerate(rowm[0] if rowm else []):    # (the kit's length along x, turned along the row; pad false: paint, not a building)
        out += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (i + 1, ROW_KITS[c]),
                'transform = ' + FACE_E % (round(center(row, side)[1][0], 2), round(zc, 2)), 'metadata/pad = false', '']
    out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for i, (cx, cz, kind, colour) in enumerate(cars):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (i + 1),
                'transform = ' + (FACE_E if cx > center(row, side)[1][0] else FACE_W).replace(", 0, %s)", ", 0.3, %s)") % (round(cx, 2), round(cz, 2)),
                'script = ExtResource("spawn")', 'thing = "%s"' % kind, 'use_color = true', 'color = %s' % colour, '']
    path = os.path.join(OUT, nm + ".tscn")
    STAGED[nm] = oxgate_painted.dress(nm, "\n".join(out))      # (put in place, all together, only once every check has passed)
    print("OXGATE_STRIP: made %s (%s: %s)" % (os.path.relpath(path, os.path.join(HERE, "..")), spec["title"],
          ", ".join("%s%s" % (b[0], " x%d" % b[5] if b[5] > 1 else "") for b in builds)))


def pylon_model(row, side):
    return "oxgate_pylon_" + block_name(row, side)[len("oxgate_strip_"):]


def sign_nodes(row, side):
    """The pad's tall sign, as nodes of its scene (under Buildings, which the lines before have opened)."""
    px, pz = pylon_at(row, side)
    return ['[node name="Sign" parent="Buildings" instance=ExtResource("%s")]' % pylon_model(row, side),
            'transform = ' + FACE_S % (round(px, 2), round(pz, 2)), 'metadata/pad = false', 'metadata/height = 8.0', '']


def sign_ok(row, side, rects):
    """The sign in the lot, short of the highway's planned edge, clear of every building: (ok, why)."""
    px, pz = pylon_at(row, side)
    s = (px - PYLON_W / 2, pz - PYLON_D / 2, px + PYLON_W / 2, pz + PYLON_D / 2)
    edge = HWY_EDGE if side == "west" else -HWY_EDGE
    inside = -LOT <= min(s[0], s[1]) and max(s[2], s[3]) <= LOT and (s[2] <= edge if side == "west" else s[0] >= edge)
    hit = [r[0] for r in rects if s[0] < r[3] - 0.05 and r[1] < s[2] - 0.05 and s[1] < r[4] - 0.05 and r[2] < s[3] - 0.05]
    return inside and not hit, "the sign at (%.1f, %.1f)%s%s" % (px, pz, "" if inside else " OUTSIDE THE LOT OR OVER THE HIGHWAY", (" ON %s" % hit) if hit else "")


def check_center(row, side):
    """The center's buildings in the lot and short of the highway's planned edge, none overlapping; the double row clear
    of them with an aisle each side; at most 40 painted rectangles."""
    builds, (dx, z0, z1) = center(row, side)
    lines, cars = bays(row, side)
    edge = HWY_EDGE if side == "west" else -HWY_EDGE
    rects = []
    for label, model, x, z, face, units, (x0, x1), w in builds:
        span = w if units == 1 else units * BAY
        rects.append((label, x0, z - span / 2, x1, z + span / 2))
    inside = [r[0] for r in rects if min(r[1], r[2]) < -LOT or max(r[3], r[4]) > LOT or (r[3] > edge + 0.01 if side == "west" else r[1] < edge - 0.01)]
    hit = [(a[0], b[0]) for i, a in enumerate(rects) for b in rects[i + 1:] if a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05 and a[2] < b[4] - 0.05 and b[2] < a[4] - 0.05]
    rx0, rx1 = dx - DOUBLE / 2 - AISLE_C, dx + DOUBLE / 2 + AISLE_C      # the double row and an aisle each side
    blocked = [r[0] for r in rects if r[1] < rx1 - 0.05 and rx0 < r[3] - 0.05 and r[2] < z1 and z0 < r[4]]
    grass, _trees = green(row, side)
    painted = 1 + len(lines) + len(grass)
    # the grass: no building on it, no car on an island
    on_grass = [(r[0], g[0]) for r in rects for g in grass
                if r[1] < g[1] + g[3] / 2 - 0.05 and g[1] - g[3] / 2 < r[3] - 0.05 and r[2] < g[2] + g[4] / 2 - 0.05 and g[2] - g[4] / 2 < r[4] - 0.05]
    on_grass += [("a car", g[0]) for cx, cz, _, _ in cars for g in grass if abs(cx - g[1]) < g[3] / 2 and abs(cz - g[2]) < g[4] / 2]
    outs = [r for r in rects if r[0].startswith("Out")]
    near = [r[0] for r in outs if (r[3] > edge - SETBACK_OUT + 0.01 if side == "west" else r[1] < edge + SETBACK_OUT - 0.01)]
    least = min((edge - r[3]) if side == "west" else (r[1] - edge) for r in outs) if outs else 0.0
    signed, why = sign_ok(row, side, rects)
    ok = not inside and not hit and not blocked and painted <= 40 and not near and signed and not on_grass
    rowm = row_models(row, side)
    if rowm:                                                # a modelled row: its pieces in the row's ground, end to end with its islands, none on another
        spans = sorted([(zc - c * STALL_W / 2, zc + c * STALL_W / 2, ROW_KITS[c]) for c, zc in rowm[0]] + [(z - d / 2, z + d / 2, nm) for nm, z, d in rowm[1]])
        gaps = [(a[2], b[2], round(b[0] - a[1], 2)) for a, b in zip(spans, spans[1:]) if abs(b[0] - a[1]) > 0.01]
        fits = abs(spans[0][0] - z0) < 0.01 and abs(spans[-1][1] - z1) < 0.01
        ok = ok and not gaps and fits and not lines
        print("  %s: the double row as models: %s; from end to end of the row's ground: %s; a gap or an overlap: %s; painted lines %d"
              % (block_name(row, side), ", ".join(q[2] for q in spans), fits, gaps or "none", len(lines)))
    if on_grass:
        print("  %s: ON ITS GRASS: %s" % (block_name(row, side), on_grass))
    print("  %s: %s, %d buildings (%d shops), %d stalls, %d cars; outside the lot or over the highway %s, overlapping %s, in the parking %s; outparcels %.1f m back from the highway's planned edge at least%s; %d of 40 painted rectangles"
          % (block_name(row, side), CENTERS[(row, side)]["title"], len(rects), sum(b[5] for b in builds),
             2 * sum(c for c, _ in row_models(row, side)[0]) if row_models(row, side) else 2 * (len(lines) - 1), len(cars),
             inside or "none", hit or "none", blocked or "none", least, (" (TOO NEAR: %s)" % near) if near else "", painted))
    print("  %s: %s" % (block_name(row, side), why))
    return ok


def write(row, side):
    if (row, side) in CENTERS:
        return write_center(row, side)
    nm = block_name(row, side)
    (name, model, x, z, face), front, pad = plan(row, side)
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]',
           '[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model[0], model[0]),
           '[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (pylon_model(row, side), pylon_model(row, side))]
    if (row, side) in NIGHT_LIT or lights(model[0]) or any(lights(d[0]) for d in DRESS.get((row, side), {}).values()):
        out += ['[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]']
    out += [LAMP_RES] if (row, side) in FRONT_LAMPS else []
    out += ['',
           '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")',
           'title = "The %s, the highway strip, Oxgate"' % name, 'ground_color = Color(0.36, 0.4, 0.26, 1)', 'street_fill = 0.3',
           *(['more = ' + json.dumps({"street_mix": False, "street_things": STREET_KEEP[(row, side)]})] if (row, side) in STREET_KEEP else []),
           'metadata/_about = "A pad of Oxgate\'s highway strip (docs/towns/oxgate.md, detail drawing 6): the %s on its own lot, its forecourt '
           'to the highway. Written by tools/make_oxgate_crossroads.py: do not edit by hand."' % name, '',
           '[node name="Pad" type="Node3D" parent="."]', 'transform = ' + FACE_S % (round((pad[0] + pad[1]) / 2, 2), 0.0),
           'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(pad[1] - pad[0], 2), 2 * LOT), 'color = %s' % ASPHALT, '',
           '[node name="Buildings" type="Node3D" parent="."]', '']
    dress = DRESS.get((row, side), {})
    for asset, _, _ in dress.values():
        out.insert(1, '[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (asset, asset))
    units = model[5] if len(model) > 5 else 1
    for k in range(units):                                  # a strip mall's bays along the front, every BAY metres
        along = (k - (units - 1) / 2) * BAY
        out += ['[node name="%s%s" parent="Buildings" instance=ExtResource("%s")]' % (name.title().replace(" ", ""), k + 1 if units > 1 else "", model[0]),
                'transform = ' + face % (round(x, 2), round(z + along, 2)), 'metadata/pad = "%s"' % name.replace(" ", "_"),
                'metadata/height = %s' % model[3], 'metadata/walk_in = true', '']
        out += glass_node("%s%s" % (name.title().replace(" ", ""), k + 1 if units > 1 else "")) if lights(model[0]) else []
    for label, (asset, suffix, height) in dress.items():
        out += ['[node name="%s%s" parent="Buildings" instance=ExtResource("%s")]' % (label, suffix, asset),
                'transform = ' + face % (round(x, 2), round(z, 2)), 'metadata/pad = false', 'metadata/height = %s' % height, '']
        out += glass_node(label + suffix) if lights(asset) else []
    out += sign_nodes(row, side)
    out += night_nodes(row, side)
    out += front_lamp_nodes(row, side)
    lines, cars = bays(row, side)
    if lines:
        out += ['[node name="Bays" type="Node3D" parent="."]', '']
    for i, (bx, bz) in enumerate(lines):
        out += ['[node name="Bay%d" type="Node3D" parent="Bays"]' % (i + 1), 'transform = ' + FACE_S % (round(bx, 2), round(bz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, 0.12)' % STALL, 'color = %s' % LINE, '']
    if cars:
        out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for i, (cx, cz, kind, colour) in enumerate(cars):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (i + 1),
                'transform = ' + (FACE_E if (i + row // 100) % 2 else FACE_W).replace(", 0, %s)", ", 0.3, %s)") % (round(cx, 2), round(cz, 2)),
                'script = ExtResource("spawn")', 'thing = "%s"' % kind, 'use_color = true', 'color = %s' % colour, '']
    path = os.path.join(OUT, nm + ".tscn")
    STAGED[nm] = oxgate_painted.dress(nm, "\n".join(out))      # (put in place, all together, only once every check has passed)
    print("OXGATE_STRIP: made %s (the %s)" % (os.path.relpath(path, os.path.join(HERE, "..")), name))


def cells():
    """The map's cells for the pads built so far (tools/make_region.py)."""
    return [{"at": square(r, s), "block": "base:" + block_name(r, s)} for r, s in ORDER[:BUILT]]


def check():
    """Each building in its lot, facing the highway with the drawing's forecourt before it, the pad's asphalt from
    behind it to the highway, the model as wide and deep as the drawing's building."""
    ok = True
    for row, side in ORDER[:BUILT]:
        if (row, side) in CENTERS:
            ok = check_center(row, side) and ok
            continue
        name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
        (nm, model, x, z, face), front, pad = plan(row, side)
        sgn = 1 if side == "west" else -1                   # which way the front faces, along x
        off = model[4] if len(model) > 4 else 0.0
        x0, x1 = sorted((x + sgn * off - d / 2, x + sgn * off + d / 2))
        inside = -LOT <= x0 and x1 <= LOT and w / 2 <= LOT
        facing = (face is FACE_E) == (side == "west") and abs(x + sgn * (d / 2 + off) - front) < 0.01
        sized = abs(model[1] - w) < 0.01 and abs(model[2] - d) < 0.01
        edge = (C.HWY_X - sgn * C.W_HWY / 2) - square(row, side)[0] * CELL
        forecourt = sgn * (edge - front)
        paved = pad[0] <= min(x0, x1) and pad[1] >= max(x0, x1) and (pad[1] >= LOT if side == "west" else pad[0] <= -LOT)
        lines, cars = bays(row, side)
        bx0 = min(front, LOT if side == "west" else -LOT)
        bx1 = max(front, LOT if side == "west" else -LOT)
        in_fore = all(bx0 <= bx - STALL / 2 and bx + STALL / 2 <= bx1 and abs(bz) <= LOT for bx, bz in lines)
        parked = all(any(abs(cx - bx) < 0.01 for bx, _ in lines) for cx, _, _, _ in cars)
        painted = 1 + len(lines) <= 40
        if name not in NO_BAYS:
            print("  %s: %d bay lines in %d rows in the forecourt%s, %d cars parked in them; %d of 40 painted rectangles"
                  % (block_name(row, side), len(lines), len(set(x for x, _ in lines)), "" if in_fore else " (OUTSIDE IT)", len(cars), 1 + len(lines)))
        signed, why = sign_ok(row, side, [(name, x0, -w / 2, x1, w / 2)])
        print("  %s: %s" % (block_name(row, side), why))
        good = inside and facing and sized and abs(forecourt - fore) < 0.01 and paved and in_fore and parked and painted and (bool(lines) or name in NO_BAYS) and signed
        ok = ok and good
        print("  %s: the %s, %.0f by %.0f m, %s, %s the highway, a %.0f m forecourt in the drawing (%.0f wanted) and %.0f m to the kerb today; the pad %s"
              % (block_name(row, side), name, w, d, "in its lot" if inside else "OUTSIDE ITS LOT", "facing" if facing else "NOT FACING",
                 forecourt, fore, LOT - front if side == "west" else front + LOT, "from behind it to the highway" if paved else "WRONG"))
    ok = dressed() and ok
    ok = playable() and ok
    ok = lit_at_night() and ok
    ok = glass_lit() and ok
    ok = no_dead_glass() and ok
    print("OXGATE_STRIP: %s (%d of %d pads)" % ("PASS" if ok else "FAIL", BUILT, len(ORDER)))
    return ok


def glass_lit():
    """Every building of the strip's written scenes with glass, not of a DARK kind, lights a window at night: a painted
    model by its window list in mods/base/painted.json ("lit"; whether it has glass is its kit's, oxgate_painted.kit_of,
    as a painting's own record has none), a plain one by a NightGlass on a part it has. --break=dark reads every window
    list as empty: must FAIL."""
    lit = json.load(open(PAINTED, encoding="utf-8"))["models"] if "--break=dark" not in sys.argv else {}
    dark = []
    for row, side in ORDER[:BUILT]:
        nm = block_name(row, side)
        text = scene(nm)
        for path, g, _, _ in oxgate_painted.buildings(text):
            if not path.startswith("Buildings/") or not lights(oxgate_painted.kit_of(g)):
                continue
            if g != oxgate_painted.kit_of(g):                   # painted: its own window list lights it
                if not lit.get(g, {}).get("lit", {}).get("windows"):
                    dark.append("%s %s (%s, no window list)" % (nm, path, g))
                continue
            mine = [q for q in re.split(r"\n(?=\[)", text) if 'parent="%s"' % path in q and 'ExtResource("night_glass")' in q]
            if not any((re.search(r'^role = "([^"]+)"', q, re.M) or [None, "glass"])[1] in roles(g) for q in mine):
                dark.append("%s %s (%s)" % (nm, path, g))
    print("  buildings with glass and no window lit at night: %s" % (", ".join(dark[:8]) + (" and %d more" % (len(dark) - 8) if len(dark) > 8 else "") or "none"))
    return not dark


def no_dead_glass():
    """No NightGlass in the strip's written scenes lights a part its model has not got (a scripted node that lights
    nothing, and keeps its square from being stored)."""
    dead = []
    for row, side in ORDER[:BUILT]:
        nm = block_name(row, side)
        text = scene(nm)
        models = {q[0]: q[1] for q in oxgate_painted.buildings(text)}
        for q in re.split(r"\n(?=\[)", text):
            head = re.match(r'\[node name="NightGlass" type="Node3D" parent="([^"]+)"\]', q)
            if head and (re.search(r'^role = "([^"]+)"', q, re.M) or [None, "glass"])[1] not in roles(models.get(head.group(1), "")):
                dead.append("%s %s (%s)" % (nm, head.group(1), models.get(head.group(1), "?")))
    print("  NightGlass lighting a part its model has not got: %s" % (", ".join(dead) or "none"))
    return not dead


def dressed():
    """Each dress once in all the game's block scenes, in its own pad's scene, at its building's own place and turn."""
    import glob
    import re
    good = True
    for (row, side), table in DRESS.items():
        for label, (model, suffix, _) in table.items():
            where = [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(OUT, "*.tscn"))) for g in re.findall(r'instance=ExtResource\("([^"]+)"\)', scene(os.path.basename(f)[:-5])) if oxgate_painted.kit_of(g) == model]
            text = scene(block_name(row, side))
            at = {n: t for n, t in re.findall(r'\[node name="(%s(?:%s)?)" parent="Buildings"[^\n]*\ntransform = ([^\n]*)' % (label, suffix), text)}
            one = where == [block_name(row, side)] and len(at) == 2 and len(set(at.values())) == 1
            print("  the dress %s: in %s; on %s's %s at its own place and turn: %s" % (model, where or "NO SCENE", block_name(row, side), label, "yes" if one else "NO"))
            good = good and one
    return good


def playable():
    """Each thing to play once in all the game's block scenes, in its own building. --break=unplayed takes them out of the
    text as it reads: must FAIL."""
    import glob
    good = True
    for key, table in PLAY.items():
        for where, name, what, ident, _ in table:
            line = '[node name="%s" type="Node3D" parent="Buildings/%s" groups=["%s_places"]]' % (name, where, what)
            found = [n for n in (os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(OUT, "*.tscn")))) if '"%s_places"' % what in scene(n)]
            text = scene(block_name(*key)) if "--break=unplayed" not in sys.argv else ""
            one = found == [block_name(*key)] and text.count(line) == 1 and 'metadata/%s = "%s"' % (what, ident) in text
            print("  the %s to play in %s's %s: %s" % (name.lower(), block_name(*key), where, "yes" if one else "NO (in %s)" % found))
            good = good and one
    return good


def lit_at_night():
    """Each NIGHT_LIT light on a node its scene has, whose model has a material of that role (the glTF names its
    materials in its JSON chunk), or, painted (Windows 674), a light picture of its own, <model>_light, on its
    painted material: a sign with neither would be dark at night, and say nothing. --break=dark takes the light
    pictures away as it reads: must FAIL."""
    import re
    import struct

    def light(model, role):
        """How the model lights: "its <role>", "its own light picture", or "" for not at all."""
        path = os.path.join(HERE, "..", "mods", "base", "models", model + ".glb")
        if not model or not os.path.exists(path):
            return ""
        with open(path, "rb") as f:
            head = f.read(20)
            j = json.loads(f.read(struct.unpack("<I", head[12:16])[0]))
        if any(m.get("name") == role for m in j.get("materials", [])):
            return "its " + role
        for m in j.get("materials", []):
            t = m.get("emissiveTexture") if "--break=dark" not in sys.argv else None
            if m.get("name") == "painted" and t and any(m.get("emissiveFactor", [])) \
                    and j["images"][j["textures"][t["index"]]["source"]].get("name") == model + "_light":
                return "its own light picture"
        return ""
    good = True
    for (row, side), table in NIGHT_LIT.items():
        text = scene(block_name(row, side))
        for node, (role, _, _) in table.items():
            m = re.search(r'\[node name="%s" parent="Buildings" instance=ExtResource\("([^"]+)"\)\]' % node, text)
            how = light(m.group(1), role) if m else ""
            # A painted sign's own light picture needs no light node: tools/oxgate_painted.py takes away one that looks for a
            # part the painting does not have (it would light nothing). A sign lit by its role still needs its light node.
            lit = bool(how) and (how == "its own light picture" or ('parent="Buildings/%s"' % node) in text)
            print("  %s's %s lit at night by %s: %s" % (block_name(row, side), node, how or "its " + role, "yes" if lit else "NO (no such node or model, or neither the role nor a light picture)"))
            good = good and lit
    return good


STAGED = {}                                                 # block name -> its scene, made and dressed, not yet in place


def scene(nm):
    """A block's scene as this run made it, or as it is on disk."""
    return STAGED[nm] if nm in STAGED else open(os.path.join(OUT, nm + ".tscn"), encoding="utf-8").read()


def last_view():
    """A view of the newest pad for the picture tool."""
    import json
    row, side = ORDER[BUILT - 1]
    sq = square(row, side)
    cx, cz = sq[0] * CELL, sq[1] * CELL
    sgn = 1 if side == "west" else -1
    path = os.path.join(HERE, "..", ".test", "oxgate_strip_last_view.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump([{"name": "s_" + block_name(row, side), "from": [cx + sgn * 120, 60, cz + 90], "at": [cx, 3, cz], "hour": 15.0, "settle": 8.0},
               {"name": "s_" + block_name(row, side) + "_road", "from": [C.HWY_X + sgn * 6, 1.7, cz + 40], "at": [cx, 3, cz], "hour": 15.0, "settle": 8.0}],
              open(path, "w"))


if __name__ == "__main__":
    import all_or_nothing                                   # noqa: E402  (every scene in place together, or none: Gemini's audit of Windows 753)
    for r, s in ORDER[:BUILT]:
        write(r, s)
    last_view()
    why = all_or_nothing.put({os.path.join(OUT, nm + ".tscn"): t for nm, t in STAGED.items()}, lambda files: [] if check() else ["a check above failed"])
    if why:
        print("OXGATE_STRIP: nothing written: %s" % "; ".join(why))
    sys.exit(1 if why else 0)
