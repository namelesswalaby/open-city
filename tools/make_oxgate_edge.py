"""Oxgate's ragged edge: the squares just outside the built ones, where the town thins out.

walaby, 2026-12-15, of Oxgate from above beside Battle Creek and Terre Haute: "this thing is still kinda looking like
it was built by a robot on a grid" (NOW.md item 553, point 1: its outline was a ruler's rectangle, fields against the
kerb). The design is Gemini's, staging/gemini/oxgate_edge.md and its drawing: every side different, no two neighbours
the same depth, buildings turned off the grid on gravel and grass. walaby: "Yes, north side".

One side at a time. The north side (row 75, north of Rail Street), west to east:
  n1 (-66, 75)  a fencerow's trees slanting across pasture, unbuilt (the drawing's ditch is not dug: paint is not a ditch)
  n2 (-65, 75)  the farm implement dealer, turned 12 degrees, on gravel off the highway
  n3 (-64, 75)  the self-storage yard, turned 5 degrees
  n4 (-63, 75)  a farmhouse that never sold, its shed and its orchard
  (-62, 75) and (-61, 75) are left as they are: pasture, the edge drawn back in
  n5 (-60, 75), n6 (-60, 76)  a woodlot crowding the hospital quarter's north-east corner
The drawing stands the storage yard along a second railroad; the map has none there yet, so only its angle is kept.

The east side (walaby: "Yes, east side"), east of Seventeenth Street, north to south:
  e1 (-59, 76), e2 (-59, 77)  the woodlot goes on behind the clinic
  e3 (-59, 78)  a cul-de-sac half built: two ranch houses, a third in frame, lots staked and empty
  e4 (-59, 79)  the road out's first lot: a diner on gravel at the corner, a bungalow beside it
  e5 (-58, 79)  the drive-in, a square farther out, its screen's back to the north-east
  (-59, 80) is left a hayfield
  e6 (-59, 81), e7 (-59, 82)  a trailer court: eleven single-wides on a gravel loop, no two at one angle
  (-59, 83) and (-59, 84) are left field, the water tower against the sky

The south side (walaby: "Yes, south side"), south of Maple Street and the strip's last pads, west to east:
  s1 (-65, 85)  a truck pull-off on gravel beside the highway: an office and a garage
  s2 (-65, 86)  a square farther down the highway: one ranch house behind a pine windbreak
  s3 (-64, 85)  across the highway: a gravel pad and a building in frame, never finished
  (-63, 85) and (-62, 85) are left meadow
  s4 (-61, 85)  a farmstead older than the mall it faces: a farmhouse, a shed, an L of pines
  s5 (-60, 85)  brush below the water tower, unbuilt (the drawing's ditch is not dug)

The west side (walaby: "Yes, west side"), west of Twelfth Street, north to south:
  w1 (-66, 76), w2 (-66, 77)  three single-wides on gravel lanes off the street, scrub behind them, kept off Eleventh Street
  (-66, 78) is left grass (the drawing's kick-field and its worn diagonal path: paint cannot draw a diagonal)
  (-66, 79) and (-66, 80) are Main Street's first block's; what stood there went over the river (w3 to w5, below)
  w6 (-66, 81)  three houses along Twelfth Street, no two set back alike, sheds behind, a hedgerow at the back
  w7 (-66, 82)  a wet pocket gone to brush and trees
  w8 (-66, 83)  a farmhouse on a wide lawn at the corner
  (-66, 84) is left field

Over the river, on the road west, moved there to make room for Main Street (docs/towns/oxgate_slice.md, C):
  w3 (-86, 79)  three houses on deep lawns facing the road
  w4 (-87, 79)  a square farther out: a house in frame
  w5 (-86, 80)  three houses down a gravel lane off the road, a hedgerow at the back, and the town limit sign

A block here has no streets and no pavement ring of its own: Rail Street and the highway are its neighbours'. Its
ground is its field's own colour ("land_ground": true, core/square.gd), so the square does not show; the colour
written here is for where the country has no land by rule. Paint lies
square to the block (core/blocks/paint.gd), so a turned building stands on a square gravel yard a little larger
than it. Every model is levelled on its own pad.

    python tools/make_oxgate_edge.py            checks the scenes, then puts all in place together (tools/all_or_nothing.py), prints OXGATE_EDGE: PASS or FAIL
"""
import ast
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import all_or_nothing                                       # noqa: E402  (every scene in place together, or none)
import night_glass_tscn                                     # noqa: E402  (a model's glass lit at night)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
CELL = 100.0
INSIDE = 48.5               # nothing stands farther from a square's middle than this, where its neighbour is open land
KERB = 43.0                 # ...than this on a side a street runs along (the kerb: core/blocks/block.gd)
WAY_CLEAR = 30.0            # ...than this on a side the highway runs along (20 m from its middle line)
ROAD_CLEAR = 41.0           # ...than this on a side a two-lane country road runs along (9 m from its middle line)
ASPHALT = "Color(0.24, 0.24, 0.25, 1)"
FIELD_GRAVEL = "Color(0.56, 0.54, 0.48, 1)"
PASTURE, WOODS_FLOOR = "Color(0.36, 0.42, 0.27, 1)", "Color(0.29, 0.36, 0.23, 1)"
GRAVEL = "Color(0.62, 0.59, 0.53, 1)"
OAKS = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
MIXED = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
POPLARS = {"models": ["models/tree_poplar.glb", "models/tree_poplar.glb", "models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#6d9a52"]}
# A model: its file, across (x), deep (z), high, as its record in art/data/ gives them.
MODELS = {"dealer": ("oxgate_implement_dealer", 33.4, 25.4, 8.4), "storage": ("oxgate_self_storage", 73.1, 62.3, 4.4),
          "farmhouse": ("kit_farmhouse", 10.9, 14.6, 11.2), "shed": ("kit_shed", 3.6, 4.7, 3.7),
          "ranch": ("kit_ranch_house", 18.4, 12.7, 6.3), "frame": ("kit_house_frame", 12.0, 14.3, 5.7),
          "diner": ("kit_roadside_diner", 9.1, 18.1, 5.2), "bungalow": ("kit_bungalow", 10.1, 14.8, 8.2),
          "drivein": ("oxgate_drive_in", 36.9, 83.9, 16.9), "trailer": ("kit_mobile_home", 21.4, 6.4, 4.2),
          "office": ("kit_used_car_office", 14.5, 10.5, 5.0), "garage": ("kit_garage_clear", 5.6, 8.5, 5.0),
          "cottage": ("kit_gable_cottage", 8.1, 15.4, 8.6),
          # Gemini's six pieces for the edge (staging/gemini/PACK.md, "the edge of Oxgate, lived in", item 559), each where
          # the pack says it stands; their sizes from staging/gemini/models.md. Street clutter, not buildings (CLUTTER).
          "limit_sign": ("kit_town_limit_sign", 2.44, 0.23, 3.1), "farm_stand": ("kit_farm_stand", 3.12, 1.74, 2.53),
          "ditch": ("kit_ditch_culvert", 12.0, 12.04, 1.14), "field_gate": ("kit_field_gate", 5.6, 3.05, 1.69),
          "mailboxes": ("kit_mailbox_cluster", 1.95, 0.54, 1.44), "yard_sale": ("kit_yard_sale", 3.98, 2.42, 1.54)}
# Small things by a road or on a lawn: no level pad and no box in the far view (metadata pad = false), not a building
# for the edge's "built" count, and not held to a square's gravel yard.
CLUTTER = {"limit_sign", "farm_stand", "ditch", "field_gate", "mailboxes", "yard_sale"}
# A model's +Z turned to face: 0 south, 90 east, 180 north, -90 west (the town-limit signs face the traffic coming in).
# The lines the town's sides are judged along: every square of each, built or not.
SIDES = {"n": [(i, 75) for i in range(-66, -60)], "e": [(-59, j) for j in range(76, 85)], "s": [(i, 85) for i in range(-65, -59)],
         "w": [(-66, j) for j in range(76, 85) if j not in (79, 80)]}      # (Main Street's first block stands on those two)
PINES = {"models": ["models/tree_pine.glb"], "leaves": ["#2f5a3a", "#35633f", "#2a5236"]}


def trees(kind, count, area, gap, seed, height, clear=()):
    return dict(kind, kind="tree", count=count, area=list(area), gap=gap, seed=seed, height=list(height), clear=[list(c) for c in clear])


# A square: where it is, its title, its ground, the highway's side if it runs along one ("e" or "w"), the sides a
# street runs along ("street": "s" is Rail Street or a strip pad's own street; the map says which), its models
# [(name, model, x, z, degrees turned)], its paint [(name, x, z, across, deep, colour)] and its trees.
EDGE = {
    "n1": {"at": (-66, 75), "title": "The ditch north of Rail Street, Oxgate", "ground": PASTURE, "models": [],
           "paint": [],
           # a fencerow's trees, slanting across the square: five patches stepping up from the south-west
           "trees": [trees(POPLARS, 5, (-48 + 19 * k, 22 - 13 * k, -26 + 19 * k, 36 - 13 * k), 4.0, 10 + k, (8, 13)) for k in range(5)]},
    "n2": {"at": (-65, 75), "title": "The implement dealer, Oxgate's north edge", "ground": PASTURE, "way": "e", "street": "s",
           "models": [("Dealer", "dealer", -4.0, 2.0, -12.0),
                      ("TownLimit", "limit_sign", 27.0, -38.0, 180.0)],      # the highway's way in from the north, facing it
           "paint": [("Yard", 9.0, 2.0, 66.0, 52.0, GRAVEL), ("Drive", 22.0, 39.0, 8.0, 22.0, GRAVEL)],
           "trees": [trees(MIXED, 4, (-46, -40, -30, 40), 8.0, 2, (7, 10))]},
    "n3": {"at": (-64, 75), "title": "Self storage, Oxgate's north edge", "ground": PASTURE, "way": "w", "street": "s",
           "models": [("Storage", "storage", 9.0, -3.0, -4.0)],       # (its gate faces south: about (20, 29) here)
           "paint": [("Yard", 9.0, -3.0, 80.0, 70.0, GRAVEL), ("Drive", 20.0, 41.0, 8.0, 18.0, GRAVEL)],
           "trees": []},
    "n4": {"at": (-63, 75), "title": "A farmhouse that never sold, Oxgate's north edge", "ground": PASTURE, "street": "s",
           "models": [("Farmhouse", "farmhouse", -18.0, 12.0, 0.0), ("Shed", "shed", 2.0, -6.0, 4.0)],
           "paint": [("Drive", -6.0, 30.0, 3.5, 28.0, GRAVEL)],
           "trees": [trees(OAKS, 22, (10, -40, 44, 36), 6.5, 3, (3.5, 5.0)),            # the orchard
                     trees(MIXED, 3, (-44, -12, -28, 40), 9.0, 4, (9, 12))]},            # shade by the house
    "n5": {"at": (-60, 75), "title": "The woodlot, Oxgate's north edge", "ground": WOODS_FLOOR, "models": [], "paint": [],
           "trees": [trees(MIXED, 95, (-48, -48, 48, 48), 3.6, 5, (8, 13), [(-48, -48, 34), (48, -18, 22), (-10, 48, 15)])]},
    "n6": {"at": (-60, 76), "title": "The woodlot behind the clinic, Oxgate", "ground": WOODS_FLOOR, "street": "sw", "models": [], "paint": [],
           "trees": [trees(MIXED, 80, (-36, -48, 48, 36), 3.6, 6, (8, 13), [(48, -48, 24), (10, 36, 14), (-36, 0, 12)])]},
}


def box(model, x, z, deg):
    """A turned model's bounds square to the block: (x0, z0, x1, z1)."""
    _, w, d, _ = MODELS[model]
    c, s = abs(math.cos(math.radians(deg))), abs(math.sin(math.radians(deg)))
    hx, hz = (w * c + d * s) / 2, (w * s + d * c) / 2
    return x - hx, z - hz, x + hx, z + hz


def fan(apex, deg, sweep=38.0, r0=16.0, r1=76.0, step=8.0, reach=48.0):
    """The drive-in's field of ramps, a fan opening from its screen, as rows of gravel (paint lies square to the
    block, so a turned fan is a stair of rows): [(name, x, z, across, deep, colour)]."""
    a = math.radians(deg)
    ax, az = math.sin(a), math.cos(a)                 # the way the model's +Z looks once turned
    out, z = [], -reach
    while z < reach - 0.01:
        xs = []
        for k in range(int(-reach * 2), int(reach * 2) + 1):
            x = k * 0.5
            dx, dz = x - apex[0], z + step / 2 - apex[1]
            r = math.hypot(dx, dz)
            if r0 <= r <= r1 and math.degrees(math.acos(max(-1.0, min(1.0, (dx * ax + dz * az) / r)))) <= sweep:
                xs.append(x)
        if xs and max(xs) - min(xs) >= 6.0:
            out.append(("Ramps%d" % len(out), round((min(xs) + max(xs)) / 2, 2), round(z + step / 2, 2), round(max(xs) - min(xs), 2), step, FIELD_GRAVEL))
        z += step
    return out


def turned(x, z, at, deg):
    """A place in a model, where it is in the block once the model is turned and stood at `at`."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return at[0] + c * x + s * z, at[1] - s * x + c * z


DRIVE_IN_AT, DRIVE_IN_TURN = (0.0, -4.0), -38.0          # (its gate, by the model's x 16, z 42, comes out by the road)
COURT_WEST, COURT_EAST = -24.0, 18.0                     # the trailer court's loop: its two legs' middles, 6 m wide

EDGE.update({
    "e1": {"at": (-59, 76), "title": "The woodlot east of the clinic, Oxgate", "ground": WOODS_FLOOR, "models": [], "paint": [],
           "trees": [trees(MIXED, 90, (-48, -48, 44, 48), 3.6, 21, (8, 13), [(44, -48, 30), (44, 10, 16), (-10, -48, 12)])]},
    "e2": {"at": (-59, 77), "title": "The woodlot behind the nursing home, Oxgate", "ground": WOODS_FLOOR, "street": "w", "models": [], "paint": [],
           "trees": [trees(MIXED, 70, (-42, -48, 36, 40), 3.6, 22, (8, 13), [(36, -20, 18), (0, 40, 20), (36, 40, 26)])]},
    "e3": {"at": (-59, 78), "title": "A cul-de-sac half built, Oxgate's east edge", "ground": PASTURE, "street": "w",
           "models": [("RanchNorth", "ranch", -20.0, -24.0, 15.0), ("RanchSouth", "ranch", -14.0, 25.0, 172.0), ("Frame", "frame", 34.0, 2.0, -84.0),
                      ("YardSale", "yard_sale", -26.0, -8.0, 0.0)],         # on the north house's lawn, to the cul-de-sac
           "paint": [("Stub", -18.5, 0.0, 55.0, 7.0, ASPHALT), ("BulbWide", 14.0, 0.0, 18.0, 11.0, ASPHALT), ("BulbDeep", 14.0, 0.0, 11.0, 18.0, ASPHALT),
                     ("DriveNorth", -14.0, -9.0, 4.0, 11.0, ASPHALT), ("DriveSouth", -20.0, 10.0, 4.0, 13.0, ASPHALT), ("DriveFrame", 24.4, 6.0, 3.0, 3.5, GRAVEL)],
           "trees": [trees(MIXED, 3, (-42, -46, 0, -36), 8.0, 23, (4, 6)), trees(MIXED, 2, (-40, 36, -4, 46), 8.0, 24, (4, 6))]},
    "e4": {"at": (-59, 79), "title": "The road out's first lot, Oxgate's east edge", "ground": PASTURE, "street": "w", "way": "s", "way_clear": ROAD_CLEAR,
           "models": [("Diner", "diner", -20.0, 20.0, 6.0), ("Bungalow", "bungalow", 28.0, 16.0, -5.0)],
           "paint": [("Lot", -14.0, 26.0, 52.0, 40.0, GRAVEL), ("Drive", 21.0, 35.5, 3.5, 21.0, GRAVEL)],
           "trees": [trees(MIXED, 6, (-40, -46, 44, -10), 10.0, 25, (8, 12)), trees(OAKS, 2, (36, 0, 46, 30), 8.0, 26, (8, 11))]},
    "e5": {"at": (-58, 79), "title": "The drive-in, Oxgate's east edge", "ground": PASTURE, "way": "s", "way_clear": ROAD_CLEAR,
           "models": [("DriveIn", "drivein", DRIVE_IN_AT[0], DRIVE_IN_AT[1], DRIVE_IN_TURN),
                      ("TownLimit", "limit_sign", 44.0, 38.0, 90.0)],       # the road's way in from the east, facing it
           "paint": fan(turned(0.0, -34.0, DRIVE_IN_AT, DRIVE_IN_TURN), DRIVE_IN_TURN)
                    + [("Gate", round(turned(16.0, 42.0, DRIVE_IN_AT, DRIVE_IN_TURN)[0], 1), 44.0, 11.0, 12.0, FIELD_GRAVEL)],
           # The model is one piece, so its box is the whole turned field: far away it stands in as a low slab of
           # gravel, not a block as tall as its screen; and no tree is planted inside that box.
           "far": {"DriveIn": (1.0, "#8f8a7a")}, "trees": []},
    "e6": {"at": (-59, 81), "title": "The trailer court's north end, Oxgate's east edge", "ground": PASTURE, "street": "ws",
           "models": [("HomeA", "trailer", 33.5, -22.0, 10.0), ("HomeB", "trailer", 33.5, 8.0, -8.0), ("HomeC", "trailer", 33.0, 34.0, 18.0),
                      ("HomeD", "trailer", -3.0, 0.0, -14.0), ("HomeE", "trailer", -3.0, 30.0, 6.0), ("HomeF", "trailer", -35.0, 31.0, 102.0),
                      ("HomeG", "trailer", 0.0, -34.0, -5.0)],
           "paint": [("LoopWest", COURT_WEST, 13.5, 6.0, 73.0, GRAVEL), ("LoopEast", COURT_EAST, 13.5, 6.0, 73.0, GRAVEL),
                     ("LoopNorth", -3.0, -20.0, 48.0, 6.0, GRAVEL), ("Way", -36.5, 10.0, 19.0, 6.0, GRAVEL)],
           "trees": [trees(POPLARS, 7, (-42, -48, 46, -42), 5.0, 28, (9, 13)), trees(POPLARS, 4, (-42, -38, -30, 2), 5.0, 29, (9, 13))]},
    "e7": {"at": (-59, 82), "title": "The trailer court's south end, Oxgate's east edge", "ground": PASTURE, "street": "wn",
           "models": [("HomeH", "trailer", 33.5, -30.0, -12.0), ("HomeI", "trailer", 33.5, 0.0, 14.0), ("HomeJ", "trailer", -3.0, -22.0, 9.0),
                      ("HomeK", "trailer", -35.0, -10.0, 81.0)],
           "paint": [("LoopWest", COURT_WEST, -13.5, 6.0, 73.0, GRAVEL), ("LoopEast", COURT_EAST, -13.5, 6.0, 73.0, GRAVEL),
                     ("LoopSouth", -3.0, 20.0, 48.0, 6.0, GRAVEL)],
           "trees": [trees(POPLARS, 14, (-42, 28, 46, 46), 5.0, 30, (9, 13)), trees(POPLARS, 4, (-42, 6, -30, 24), 5.0, 31, (9, 13))]},
})


EDGE.update({
    "s1": {"at": (-65, 85), "title": "The truck pull-off, Oxgate's south edge", "ground": PASTURE, "way": "e", "street": "n",
           "models": [("Office", "office", -8.0, -12.0, 80.0), ("Garage", "garage", -10.0, 16.0, 94.0)],        # (both face the highway)
           "paint": [("Yard", 10.0, 1.0, 64.0, 78.0, GRAVEL)],
           "trees": [trees(MIXED, 5, (-46, -40, -26, 44), 9.0, 41, (8, 12))]},
    "s2": {"at": (-65, 86), "title": "The last house down the highway, Oxgate's south edge", "ground": PASTURE, "way": "e",
           "models": [("Ranch", "ranch", -12.0, 0.0, 98.0)],
           "paint": [("Drive", 19.0, 4.0, 46.0, 3.5, GRAVEL)],
           "trees": [trees(PINES, 9, (-40, -30, 8, -22), 5.0, 42, (8, 12)), trees(PINES, 8, (-40, -22, -32, 30), 5.0, 43, (8, 12))]},
    "s3": {"at": (-64, 85), "title": "A pad and a frame never finished, Oxgate's south edge", "ground": PASTURE, "way": "w", "street": "n",
           "models": [("Frame", "frame", 10.0, -4.0, 12.0),
                      ("TownLimit", "limit_sign", -27.0, 38.0, 0.0)],      # the highway's way in from the south, facing it
           "paint": [("Yard", 8.0, -4.0, 44.0, 40.0, GRAVEL), ("Drive", -28.0, -4.0, 28.0, 6.0, GRAVEL)],
           "trees": [trees(MIXED, 6, (-20, 24, 46, 46), 6.0, 44, (2.5, 4.5))]},                                  # brush grown up behind it
    "s4": {"at": (-61, 85), "title": "A farmstead older than the mall, Oxgate's south edge", "ground": PASTURE, "street": "n",
           "models": [("Farmhouse", "farmhouse", 4.0, 6.0, 184.0), ("Shed", "shed", 22.0, 18.0, -6.0),          # (it faces the mall)
                      ("FarmStand", "farm_stand", 22.0, -38.0, 180.0), ("Mailboxes", "mailboxes", 10.0, -40.0, 180.0)],   # at its drive, by Maple Street
           "paint": [("Drive", 14.0, -22.0, 3.5, 42.0, GRAVEL)],
           "trees": [trees(PINES, 9, (-30, -16, -22, 40), 5.0, 45, (9, 13)), trees(PINES, 6, (-22, -28, 8, -20), 5.0, 46, (9, 13)),
                     trees(OAKS, 2, (26, -10, 44, 6), 8.0, 47, (9, 12))]},
    "s5": {"at": (-60, 85), "title": "Brush below the water tower, Oxgate's south edge", "ground": PASTURE, "street": "n",
           # the ditch along Maple Street, its culvert under a field entrance at its west end (the model's east, turned), the gate behind it; far
           # enough off the kerb that the entrance's slopes, 1 in 6, end at the kerb and at the gate's gravel (12.04 m from toe to toe)
           "models": [("Ditch", "ditch", 0.0, -36.95, 180.0), ("FieldGate", "field_gate", -4.7, -28.2, 180.0)], "paint": [],
           "trees": [trees(MIXED, 5, (-46 + 18 * k, -14 + 11 * k, -24 + 18 * k, 0 + 11 * k), 3.5, 50 + k, (2.5, 5.0)) for k in range(5)]},
})


def street_row(houses):
    """Houses along Twelfth Street, the square's east side, each facing it: [(label, model, z, setback from the kerb,
    degrees off square)]. Returns their models and a drive from each front to the street."""
    models, paint = [], []
    for label, model, z, setback, tilt in houses:
        b = box(model, 0.0, z, 90.0 + tilt)
        x = round(KERB - setback - b[2], 1)
        models.append((label, model, x, z, 90.0 + tilt))
        front = round(x + b[2] + 0.1, 1)
        paint.append(("Drive" + label, round((front + 47.0) / 2, 2), z, round(47.0 - front, 2), 3.0, GRAVEL))
    return models, paint


W5 = street_row([("Ranch", "ranch", -22.0, 12.0, 4.0), ("Bungalow", "bungalow", 6.0, 20.0, -6.0), ("Cottage", "cottage", 30.0, 14.0, 3.0)])
W6 = street_row([("Cottage", "cottage", -30.0, 22.0, -5.0), ("Ranch", "ranch", 0.0, 10.0, 6.0), ("Bungalow", "bungalow", 30.0, 16.0, -2.0)])
W8 = street_row([("Farmhouse", "farmhouse", -6.0, 20.0, -3.0)])
HEDGEROW = lambda seed: trees(MIXED, 16, (-47, -47, -37, 47), 3.5, seed, (5, 9))

EDGE.update({
    "w1": {"at": (-66, 76), "title": "Two single-wides off Twelfth Street, Oxgate's west edge", "ground": PASTURE, "street": "e",
           "models": [("HomeNorth", "trailer", 12.0, -14.0, 8.0), ("HomeSouth", "trailer", -2.0, 14.0, -6.0)],
           "paint": [("Lane", 19.0, 0.0, 62.0, 4.0, GRAVEL)],
           "trees": [trees(MIXED, 14, (-46, -44, -22, 38), 4.5, 61, (3, 6))]},
    "w2": {"at": (-66, 77), "title": "A single-wide off Twelfth Street, Oxgate's west edge", "ground": PASTURE, "street": "ew",
           "models": [("Home", "trailer", 8.0, -8.0, 14.0)],
           "paint": [("Lane", 25.0, 6.0, 50.0, 4.0, GRAVEL)],
           "trees": [trees(MIXED, 12, (-38, -44, -18, 30), 4.5, 62, (3, 6))]},
    "w3": {"at": (-86, 79), "title": "Three houses on the road west, across the river from Oxgate", "ground": PASTURE, "way": "s", "way_clear": ROAD_CLEAR,
           "models": [("BungalowWest", "bungalow", -30.0, 16.0, -4.0), ("Cottage", "cottage", 0.0, 12.0, 2.0), ("BungalowEast", "bungalow", 30.0, 18.0, 3.0),
                      ("Shed", "shed", -18.0, -12.0, 5.0)],
           "paint": [("DriveWest", -22.0, 36.0, 3.0, 22.0, GRAVEL), ("DriveMiddle", 7.0, 36.0, 3.0, 22.0, GRAVEL), ("DriveEast", 38.0, 36.0, 3.0, 22.0, GRAVEL)],
           "trees": [trees(OAKS, 4, (-44, -44, 40, -24), 12.0, 63, (9, 12))]},
    "w4": {"at": (-87, 79), "title": "A house in frame on the road west, across the river from Oxgate", "ground": PASTURE, "way": "s", "way_clear": ROAD_CLEAR,
           "models": [("Frame", "frame", 22.0, 18.0, -5.0)],
           "paint": [("Drive", 32.0, 36.0, 3.5, 22.0, GRAVEL)],
           "trees": [trees(MIXED, 3, (-40, -30, 0, 30), 12.0, 64, (7, 10))]},
    "w5": {"at": (-86, 80), "title": "Three houses off the road west, across the river from Oxgate", "ground": PASTURE, "street": "e", "way": "n", "way_clear": ROAD_CLEAR,
           "models": W5[0] + [("Shed", "shed", -6.0, 14.0, -8.0),
                              ("TownLimit", "limit_sign", -34.0, -38.0, -90.0)],     # the road west's way in, facing it
           "paint": W5[1] + [("Lane", 48.3, -7.5, 3.4, 79.0, GRAVEL)], "trees": [HEDGEROW(65)]},      # (the drives met Twelfth Street where they stood before)
    "w6": {"at": (-66, 81), "title": "Twelfth Street's last houses, south, Oxgate's west edge", "ground": PASTURE, "street": "e",
           "models": W6[0] + [("Shed", "shed", -10.0, -22.0, 6.0), ("ShedSouth", "shed", -4.0, 36.0, -4.0)], "paint": W6[1], "trees": [HEDGEROW(66)]},
    "w7": {"at": (-66, 82), "title": "A wet pocket gone to brush, Oxgate's west edge", "ground": PASTURE, "street": "e", "models": [], "paint": [],
           "trees": [trees(MIXED, 46, (-48, -44, 36, 44), 3.8, 67, (3, 9), [(36, -44, 20), (-48, 44, 24), (0, 0, 9)])]},
    "w8": {"at": (-66, 83), "title": "A farmhouse on a wide lawn, Oxgate's west edge", "ground": PASTURE, "street": "e",
           "models": W8[0] + [("Shed", "shed", -14.0, 16.0, -5.0)], "paint": W8[1],
           "trees": [trees(OAKS, 3, (-40, -40, 0, -22), 12.0, 68, (10, 13))]},
})


def name_of(key):
    return "oxgate_edge_" + key


def render(key):
    """The text of an edge square's scene, written nowhere."""
    S = EDGE[key]
    nm = name_of(key)
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (f, f)
            for f in sorted(set(MODELS[m[1]][0] for m in S["models"]))]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % S["title"],
            'ground_color = %s' % S["ground"], 'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": S["trees"]}),
            'metadata/_about = "A square of Oxgate\'s ragged edge (NOW.md item 553; the design is staging/gemini/oxgate_edge.md). '
            'Written by tools/make_oxgate_edge.py: do not edit by hand."', '']
    if S["paint"]:
        out += ['[node name="Paint" type="Node3D" parent="."]', '']
    for pname, x, z, w, d, colour in S["paint"]:
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % pname, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (x, z),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (w, d), 'color = %s' % colour, '']
    if any(lights(MODELS[m[1]][0]) and m[1] not in CLUTTER for m in S["models"]):
        out.insert(out.index('[node name="%s" type="Node3D"]' % nm) - 1, night_glass_tscn.EXT)
    if S["models"]:
        out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for label, model, x, z, deg in S["models"]:
        c, s = round(math.cos(math.radians(deg)), 5), round(math.sin(math.radians(deg)), 5)
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, MODELS[model][0]),
                'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % (c, s, -s, c, x, z),   # (a basis is written by rows)
                ] + (['metadata/pad = false'] if model in CLUTTER else [
                'metadata/pad = "%s"' % label.lower(), 'metadata/height = %s' % S.get("far", {}).get(label, (MODELS[model][3],))[0], 'metadata/walk_in = true'])
        out += ['metadata/far_color = "%s"' % S["far"][label][1]] if label in S.get("far", {}) else []
        out += ['']
        if lights(MODELS[model][0]) and model not in CLUTTER:   # its glass lit at night; a painted model's own window list does it
            night_glass_tscn.child(lambda line: out.extend(line.split("\n")), "Buildings/" + label)      # instead (dress drops this)
    return nm, oxgate_painted.dress(nm, "\n".join(out))


ART = os.path.join(HERE, "..", "art", "data")
PAINTED = os.path.join(HERE, "..", "mods", "base", "painted.json")
# The kinds with nobody in them at night (a shed, a garage, a house still a frame): tools/make_painted_json.py's DARK, read from there.
DARK = ast.literal_eval(re.search(r"^DARK = (\(.*?\))", open(os.path.join(HERE, "make_painted_json.py"), encoding="utf-8").read(), re.M | re.S).group(1))


def roles(g):
    """The record's "roles": the build's palette, not what this model has (tools/check_model_parts.py). Only for the line phantom() says."""
    f = os.path.join(ART, g + ".json")
    return json.load(open(f, encoding="utf-8"))["roles"] if os.path.exists(f) else []


def materials(g):
    """The built model's own materials, from its .glb (the model is the truth: Emmett, 2026-12-23). None when there is no model there."""
    f = os.path.join(HERE, "..", "mods", "base", "models", g + ".glb")
    if not os.path.isfile(f):
        return None
    with open(f, "rb") as h:
        head = h.read(20)
        return [m.get("name") for m in json.loads(h.read(struct.unpack("<I", head[12:16])[0])).get("materials", [])]


def phantom(g):
    """A model whose record lists glass that the model has not got: left unlit, and said so."""
    return "glass" in roles(g) and "glass" not in (materials(g) or [])


def lights(g):
    """A model with window glass (a "glass" material in its built .glb) that somebody is in at night."""
    return "glass" in (materials(g) or []) and not any(k in g for k in DARK)


def unlit(text):
    """The buildings of a written scene with glass that light no window at night: no window list for a painted model in
    mods/base/painted.json ("lit"), and no NightGlass (core/blocks/night_glass.gd) on a part its model has. A kind in DARK
    and a model with no glass are not counted."""
    lit = json.load(open(PAINTED, encoding="utf-8"))["models"]
    out = []
    for path, g, _, _ in oxgate_painted.buildings(text):
        if not path.startswith("Buildings/") or lit.get(g, {}).get("lit", {}).get("windows") or not lights(g):
            continue
        mine = [q for q in re.split(r"\n(?=\[)", text) if 'parent="%s"' % path in q and 'ExtResource("night_glass")' in q]
        if not any((re.search(r'^role = "([^"]+)"', q, re.M) or [None, "glass"])[1] in (materials(g) or []) for q in mine):
            out.append("%s (%s)" % (path, g))
    return out


def cells():
    """The map's cells for the edge's squares (tools/make_region.py)."""
    return [{"at": list(S["at"]), "block": "base:" + name_of(k)} for k, S in EDGE.items()]


def check():
    """Every model inside its square and off the highway's side, none overlapping, each on its gravel where it has a
    yard; no two squares in one place; at most 40 painted rectangles; no side of town built to one depth."""
    ok = True
    pending = {}
    hit = lambda a, b: a[0] < b[2] - 0.05 and b[0] < a[2] - 0.05 and a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05
    places = [S["at"] for S in EDGE.values()]
    twice = sorted({p for p in places if places.count(p) > 1})
    for key, S in EDGE.items():
        boxes = [(m[0], box(m[1], m[2], m[3], m[4])) for m in S["models"]]
        lim = {side: S.get("way_clear", WAY_CLEAR) if S.get("way") == side else KERB if side in S.get("street", "") else INSIDE for side in "wens"}
        outside = [n for n, b in boxes if b[0] < -lim["w"] or b[2] > lim["e"] or b[1] < -lim["n"] or b[3] > lim["s"]]
        over = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if hit(a[1], b[1])]
        # a road or drive painted in the square (anything but a yard or lot a building stands on): no building on it
        laid = [(p[0], (p[1] - p[3] / 2, p[2] - p[4] / 2, p[1] + p[3] / 2, p[2] + p[4] / 2)) for p in S["paint"] if p[0] not in ("Yard", "Lot", "Gate") and not p[0].startswith("Ramps")]
        over += [(n, pn) for n, b in boxes for pn, r in laid if hit(b, r)]
        yards = [(p[1] - p[3] / 2, p[2] - p[4] / 2, p[1] + p[3] / 2, p[2] + p[4] / 2) for p in S["paint"] if p[0] == "Yard"]
        held = {m[0] for m in S["models"] if m[1] not in CLUTTER}       # (clutter stands by a road or on a lawn, not on the yard)
        off_yard = [n for n, b in boxes if n in held and yards and not any(y[0] <= b[0] and y[1] <= b[1] and b[2] <= y[2] and b[3] <= y[3] for y in yards)]
        in_trees = [n for n, b in boxes for t in S["trees"] if hit(b, t["area"])
                    and not any(len(c) == 4 and c[0] <= b[0] and c[1] <= b[1] and b[2] <= c[2] and b[3] <= c[3] for c in t["clear"])]
        pending[key] = render(key)[1]       # (nothing is written until every check has passed)
        dark = unlit(pending[key])
        good = not outside and not over and not off_yard and not in_trees and len(S["paint"]) <= 40 and not dark
        print("  %s %s: %d models, %d painted, %d trees tried; outside or on the highway's side %s, overlapping %s, off its yard %s, in its trees %s; glass and no window lit at night %s"
              % (name_of(key), S["at"], len(boxes), len(S["paint"]), sum(t["count"] for t in S["trees"]),
                 outside or "none", over or "none", off_yard or "none", in_trees or "none", ", ".join(dark) or "none"))
        ok = ok and good
    # ragged: along each side of town some squares are built and some are left: never one unbroken row of buildings
    built_at = {S["at"] for S in EDGE.values() if any(m[1] not in CLUTTER for m in S["models"])}
    for side, line in SIDES.items():
        built = [sq for sq in line if sq in built_at]
        ragged = 2 <= len(built) < len(line)
        print("  the %s side: buildings in %d of its %d squares: %s" % ({"n": "north", "e": "east", "s": "south", "w": "west"}[side], len(built), len(line), "broken up" if ragged else "ONE ROW"))
        ok = ok and ragged
    ok = ok and not twice
    for g in sorted({MODELS[m[1]][0] for S in EDGE.values() for m in S["models"]}):
        if phantom(g):
            print("  %s: its record lists glass and the model has no glass material: left unlit" % g)
    # no edge square is a square the town's own drawings built (tools/plan_oxgate_crossroads.py leaves the edge out of
    # its "no block standing there" rule on the strength of this)
    import make_oxgate_crossroads
    import make_oxgate_flats
    import make_oxgate_hospital
    theirs = {tuple(c["at"]) for t in (make_oxgate_crossroads, make_oxgate_hospital, make_oxgate_flats) for c in t.cells()}
    shared = sorted(theirs & set(places))
    print("  on a square of the strip, the hospital quarter, Main, the mall or the flats: %s" % (shared or "none"))
    ok = ok and not shared
    if ok:      # the scenes are written only when every check has passed: a failing check leaves the files as they were
        why = all_or_nothing.put({os.path.join(OUT, name_of(key) + ".tscn"): pending[key] for key in EDGE}, needs=())     # (the scenes were rendered above and checked; none of its own imports needs numpy or Pillow)
        for w in why:
            print("  %s" % w)
        ok = not why
    print("OXGATE_EDGE: %s (%d squares%s)" % ("PASS" if ok else "FAIL", len(EDGE), (", TWICE: %s" % twice) if twice else ""))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
