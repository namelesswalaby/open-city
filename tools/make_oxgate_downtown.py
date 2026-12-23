"""Oxgate's downtown beside Main Street, a signed piece at a time.

What stands where is the signed drawings': tools/plan_oxgate_quarter.py for the big old houses, tools/plan_oxgate_downtown.py
for Court Street. The houses' lots and which of them are rentals are read from the drawing here, so the two cannot drift
apart. What a drawing leaves open is one short table a piece below: which house, how deep its lawn, what is behind it, who
is in the shops. No two rows are alike, on purpose (walaby, 2026-12-22, on symmetry).

    python tools/make_oxgate_downtown.py        writes the squares and their checks: OXGATE_DOWNTOWN: PASS or FAIL
    --break=lot | overlap | alley | cars | twin | row | door | cell | dark | next | gap | mail | mouth | garage       made faults: each must FAIL, and nothing is written

tools/make_region.py puts new squares on the map: run it first, then this (a painting is chosen by what its neighbours wear). The names
over the shops are art/oxgate_downtown_signs.py's, from the ROWS here. To add a piece: its squares in SQUARES, its table, and
its way of filling a square in square().

A square is 100 m, its own metres run x east and z south from its middle; its lots end 39 m out, its kerbs are 43 m out. The
drawings' alleys run down the middle, where the game stands a street lamp at each mouth: behind the houses only the mouths
step aside, behind the shops the whole alley lies to one side.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_downtown as D                            # noqa: E402
import make_oxgate_main as M                                # noqa: E402  (its parking lots, its colours, a model's size)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
import plan_oxgate_quarter as Q                             # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
LOT, KERB, KIT = M.LOT, M.KERB, M.KIT
CARS_MOST = 6
NEXT_DOOR = 24.0                                            # m: these lots are 19.5 m wide, so tools/oxgate_painted.py is to look this far for the house next door
# Not painted yet, or not made: change the name here when a painter has finished one, and run this again.
STAND_INS = {"fire stair": None}                            # none: kit_fire_stair_3_painted lands where these houses have no door, and its upper flight crosses their windows
NO_WINDOWS = ("vacant", "kit_bay_row", "kit_alley_garage_", "kit_iron_", "kit_shed_", "kit_raised_bed", "kit_compost_bins", "kit_backyard_", "kit_mailbox_", "kit_bike_rack")      # painted, with nothing to light (tools/make_painted_json.py's DARK)

# ---- (1) the big old houses, north: Court Street to Poplar, Sixth to Eighth ----
# A row, west to east: (B brick or F frame, metres off the lot's middle, its lawn's depth, its carriage house off the lot's
# middle, what is behind it or before it). yard_a..c: a garden; pad: tarmac off the alley for a car or two ("pad2").
# A rental may have: bikes, mail (a mailbox for each flat), couch (on the porch), grass (a car on the front lawn).
BIG = {
    (-72, 81): {"mouths": (-1, -1), "trees": [(1.9, -36.2, 10.5), (20.6, -34.4, 8.5), (-19.8, 35.6, 11.5), (19.0, 33.8, 9.5), (-37.4, 15.6, 8.0)],
                "n": [None, ("F", 2.7, 6.6, 4.6, "pad2 mail couch"), ("B", 1.9, 7.6, -5.0, "yard_a"), ("F", 0.6, 6.0, -4.4, "bikes")],
                "s": [("B", 0.7, 7.9, 4.8, "yard_c"), ("F", -1.2, 6.4, -4.6, "pad mail grass"), ("B", 0.2, 8.2, 5.2, ""), ("B", 1.1, 5.9, -4.9, "pad bikes")]},
    (-71, 81): {"mouths": (-1, 1), "trees": [(-20.6, -35.0, 9.0), (0.8, -33.6, 11.0), (-0.6, 36.4, 8.0), (20.4, 35.2, 12.0), (18.8, -36.8, 7.5)],
                "n": [("B", -0.8, 6.2, 4.7, "bikes mail"), ("F", 0.9, 8.0, 4.3, "yard_b"), ("B", 1.3, 7.1, -5.3, "pad2 couch"), ("F", -0.4, 5.8, -4.5, "yard_a")],
                "s": [("F", 0.5, 7.4, 5.4, "pad mail"), ("F", -1.4, 8.1, -4.3, ""), ("B", 0.8, 6.3, 4.9, "bikes grass"), ("F", 1.2, 7.7, -5.1, "")]},
    (-70, 81): {"mouths": (1, -1), "trees": [(-19.4, -34.0, 12.0), (20.8, -36.0, 9.0), (-18.6, 36.8, 7.0), (1.4, 34.4, 10.0), (37.2, -10.0, 9.0)],
                "n": [("F", 0.4, 8.2, 5.0, ""), ("F", -1.5, 6.5, 4.4, "pad2 mail"), ("B", 1.0, 7.8, 5.5, "yard_c"), ("B", -0.6, 6.0, -5.0, "bikes couch grass")],
                "s": [("B", 1.3, 6.8, 4.7, ""), ("B", -0.3, 7.5, 4.6, "pad mail"), ("F", 0.7, 8.0, -5.4, "pad"), ("B", -1.1, 5.7, -4.3, "bikes")]},
    (-72, 82): {"mouths": (1, 1), "trees": [(0.2, -35.8, 11.0), (-20.2, -33.8, 8.0), (20.0, 36.0, 10.5), (-1.0, 34.6, 9.0)],
                "n": [("F", -0.9, 7.2, 5.1, "yard_b"), ("B", 1.2, 5.8, -4.5, "pad mail couch"), ("F", 0.3, 8.1, 4.8, ""), ("F", 0.9, 6.7, -5.2, "pad2 bikes")],
                "s": [("F", 0.8, 6.1, 4.4, ""), ("B", 1.5, 7.9, 5.0, "bikes mail grass"), ("F", -0.7, 7.0, -4.8, "yard_c"), ("B", 0.4, 6.6, -5.3, "mail")]},
    (-70, 82): {"mouths": (1, -1), "trees": [(-20.0, -36.4, 8.5), (19.6, -34.2, 11.5), (0.6, 36.0, 12.0), (-20.8, 34.0, 7.5), (37.0, 10.5, 8.5)],
                "n": [("B", 0.2, 7.7, -5.0, "yard_a"), ("F", 1.1, 6.3, 4.5, "bikes couch"), ("B", -1.3, 8.2, 5.3, ""), ("F", 0.5, 7.3, -4.6, "mail grass")],
                "s": [("F", -0.6, 7.6, 4.4, ""), ("F", 1.4, 5.9, -5.2, "mail bikes"), ("B", 0.1, 6.9, 4.7, "yard_b"), ("B", -0.8, 8.0, -4.4, "pad grass")]},
}
PARK = (-71, 82)
# The same, south: Poplar to Oak. Which house and which painting (a, b, c) is the lot sheet's, already told apart from its
# neighbours, so the painter leaves these as they are; how far each stands off its lot's middle and off the street is mine.
BIG_SOUTH = {
    (-72, 83): {"mouths": (1, -1), "trees": [(-20.4, -35.2, 9.5), (0.4, -36.6, 7.5), (20.2, -34.0, 11.0), (-19.2, 34.2, 8.5), (1.2, 36.2, 12.0), (-37.6, -12.0, 9.0)],
                "n": [("Bc", 0.6, 7.4, 4.6, "yard_b"), ("Ba", -1.0, 8.1, 4.4, "pad2 bikes"), ("Fc", 1.3, 6.2, -4.7, ""), ("Fb", -0.5, 7.7, -5.2, "mail couch")],
                "s": [("Bb", 1.0, 6.7, 4.4, ""), ("Fc", 0.4, 8.0, 4.9, "pad mail"), ("Bb", -1.2, 7.1, 4.5, "yard_a"), ("Fc", 0.8, 6.0, -5.2, "bikes grass")]},
    (-71, 83): {"mouths": (-1, -1), "trees": [(-19.6, -36.4, 11.5), (19.0, -35.0, 8.0), (-20.8, 36.0, 7.5), (0.2, 33.8, 10.5), (20.6, 36.6, 9.0)],
                "n": [("Ba", -0.7, 7.9, 4.9, "bikes mail"), ("Fb", 1.4, 6.4, -4.4, "yard_c"), ("Ba", 0.3, 7.0, 5.1, "pad couch grass"), ("Bb", -1.1, 8.2, -4.7, "")],
                "s": [("Fa", 0.9, 6.9, 5.3, "pad2 mail"), ("Bb", -0.4, 7.8, 4.4, "yard_a"), ("Ba", -1.3, 6.1, -4.8, "bikes"), ("Fb", 1.1, 7.3, -5.0, "yard_b")]},
    (-70, 83): {"mouths": (-1, 1), "trees": [(-20.0, -34.6, 8.0), (1.0, -36.0, 12.0), (-0.8, 35.4, 9.0), (19.8, 34.4, 11.0), (37.4, 13.0, 7.5)],
                "n": [("Fb", 1.2, 6.6, 4.8, ""), ("Ba", 0.5, 7.5, -5.2, "mail pad"), ("Bb", -0.9, 8.0, -4.5, "yard_a"), ("Fb", 0.7, 5.9, 4.4, "couch bikes")],
                "s": [("Fb", -0.6, 7.6, -5.1, ""), ("Ba", 1.0, 6.3, 5.4, "pad2 bikes"), ("Fb", -1.4, 7.2, 4.6, "yard_c"), ("Bc", 0.2, 8.1, -4.3, "mail grass")]},
}
# And the older porch houses, Oak to Maple, six to a side on 13 m lots: (4 foursquare, B bungalow or F farmhouse with its
# painting, off the lot's middle, its lawn's depth, its garage's middle off the lot's or None, what else is in the yard).
# yard_a..c, pad (tarmac for a car: a lot with no garage), shed, bed (vegetables), compost, bikes, grass, sale (a yard sale on the lawn).
PORCH = {
    (-72, 84): {"mouths": (-1, 1), "trees": [(-26.2, -36.4, 7.0), (12.6, -35.8, 9.5), (-13.4, 36.2, 8.5), (26.6, 35.0, 6.5), (-1.1, 36.8, 10.0)],
                "n": [("Fa", 0.4, 6.3, None, ""), ("Bc", -0.5, 5.6, 2.4, "bed"), ("4a", 0.2, 6.6, 2.8, ""), ("Fa", 0.6, 5.2, None, "pad"), ("Bc", -0.2, 6.0, 2.6, "shed"), ("4a", 0.5, 5.4, 2.3, "bikes")],
                "s": [("Ba", -0.3, 5.9, 2.7, ""), ("4a", 0.5, 6.4, 2.2, "compost"), ("4c", -0.4, 5.3, 2.5, "bikes"), ("Fb", 0.3, 6.1, None, "pad grass"), ("Fa", -0.6, 5.0, None, "yard_c"), ("Bc", 0.1, 6.7, 2.9, "bed")]},
    (-71, 84): {"mouths": (-1, 1), "trees": [(-13.0, -36.0, 9.0), (26.0, -36.6, 7.5), (-26.6, 35.4, 10.5), (13.4, 36.4, 6.5)],
                "n": [("Fb", -0.4, 5.5, None, ""), ("4c", 0.6, 6.2, 2.5, ""), ("Bc", 0.1, 5.1, 2.8, "shed"), ("Fb", -0.6, 6.5, None, "pad"), ("4c", 0.3, 5.8, 2.2, "bed"), ("Bb", -0.1, 6.6, 2.6, "sale")],
                "s": [("Fb", 0.5, 6.0, None, "pad2"), ("4a", -0.2, 5.4, 2.6, "bikes"), ("4b", 0.4, 6.6, 2.3, ""), ("Ba", -0.5, 5.7, 2.9, "compost"), ("4c", 0.2, 5.1, 2.4, "shed"), ("Bb", 0.6, 6.3, 2.7, "")]},
    (-70, 84): {"mouths": (1, -1), "trees": [(-26.0, -35.4, 8.0), (0.4, -36.8, 10.0), (13.2, -36.2, 6.5), (-0.6, 35.6, 7.5), (26.2, 36.6, 9.5), (37.8, -11.0, 7.0)],
                "n": [("Fb", 0.2, 5.8, None, "yard_c"), ("Ba", -0.6, 6.4, 2.9, "bed"), ("Bc", 0.5, 5.0, 2.3, ""), ("4a", -0.3, 6.1, 2.6, "bikes"), ("4b", 0.4, 5.6, 2.8, "shed"), ("Fa", -0.5, 6.7, None, "pad grass")],
                "s": [("4b", -0.5, 5.2, 2.4, "bikes"), ("Fa", 0.3, 6.5, None, "yard_a"), ("Bc", 0.6, 5.9, 2.7, ""), ("4c", -0.1, 5.5, 2.2, "compost"), ("Fa", 0.5, 6.2, None, "pad"), ("Bc", -0.4, 5.3, 2.8, "bed")]},
}
# The same, further south: Maple to Viaduct Street. The bigger the yard's mess, the more people live there; nobody's lot is laid out like the next.
PORCH_SOUTH = {
    (-72, 85): {"mouths": (1, -1), "trees": [(-25.6, -36.0, 9.0), (-0.8, -34.8, 7.5), (13.8, -36.6, 11.0), (-12.4, 35.2, 6.5), (0.6, 36.8, 9.5), (-37.7, 11.5, 8.0)],
                "n": [("Fa", 0.3, 6.4, None, "yard_b"), ("Bb", -0.4, 5.5, 2.6, "bed"), ("4a", 0.5, 6.1, 2.3, ""), ("Fa", -0.2, 5.2, None, "pad"), ("4b", 0.1, 6.6, 2.8, "shed"), ("Fb", -0.5, 5.8, None, "")],
                "s": [("Fb", 0.4, 5.3, None, "grass"), ("Bc", -0.6, 6.2, 2.5, ""), ("Bb", 0.2, 5.7, 2.9, "compost"), ("4c", 0.6, 6.5, 2.2, "bikes"), ("Ba", -0.1, 5.1, 2.7, "bed"), ("4b", -0.3, 6.0, 2.4, "")]},
    (-71, 85): {"mouths": (1, 1), "trees": [(-26.4, -35.0, 7.0), (12.2, -36.8, 9.5), (25.2, -35.6, 8.0), (-0.2, 34.6, 11.5), (13.0, 36.2, 7.5)],
                "n": [("Bb", 0.5, 5.4, 2.4, ""), ("Fb", -0.3, 6.7, None, "yard_a"), ("4c", 0.2, 5.9, 2.7, "bikes"), ("Bc", -0.6, 6.3, 2.2, "shed"), ("4b", 0.4, 5.1, 2.9, "compost"), ("Ba", 0.0, 6.0, 2.5, "sale")],
                "s": [("Ba", -0.2, 6.1, 2.8, "bed"), ("Fb", 0.6, 5.2, None, "yard_c"), ("Fa", -0.4, 6.6, None, "pad2"), ("4a", 0.3, 5.6, 2.3, ""), ("4b", -0.5, 6.4, 2.6, "shed bikes"), ("Ba", 0.1, 5.0, 2.4, "")]},
    (-70, 85): {"mouths": (-1, -1), "trees": [(-13.6, -34.6, 10.5), (-0.4, -36.4, 6.5), (25.4, -36.2, 9.0), (-26.0, 36.6, 8.5), (12.8, 34.4, 12.0), (38.0, 9.0, 7.0)],
                "n": [("4c", -0.4, 6.5, 2.5, ""), ("Fb", 0.2, 5.6, None, ""), ("Fa", 0.6, 6.2, None, "pad grass"), ("Bc", -0.1, 5.3, 2.8, "bed"), ("Fb", 0.5, 6.7, None, "yard_b"), ("Bb", -0.5, 5.9, 2.2, "")],
                "s": [("4a", 0.1, 5.8, 2.7, ""), ("Fa", -0.6, 6.4, None, "yard_c"), ("Bb", 0.4, 5.0, 2.3, "shed"), ("4a", 0.0, 6.0, 2.9, "bed bikes"), ("Ba", -0.3, 5.5, 2.6, ""), ("4c", 0.5, 6.6, 2.4, "compost")]},
    (-72, 86): {"mouths": (-1, 1), "trees": [(-26.8, -36.6, 10.0), (0.9, -35.4, 8.5), (25.8, -34.8, 6.5), (-13.2, 36.8, 7.0), (12.0, 35.8, 9.5), (-37.9, -10.5, 7.5)],
                "n": [("Bc", 0.3, 5.7, 2.9, ""), ("4b", -0.5, 6.3, 2.4, "shed"), ("Fa", 0.1, 5.0, None, "yard_a"), ("Bb", 0.6, 6.6, 2.6, "bikes"), ("4a", -0.2, 5.4, 2.2, "bed"), ("Fb", 0.4, 6.1, None, "")],
                "s": [("4c", -0.1, 6.7, 2.3, "bikes"), ("Fa", 0.5, 5.9, None, "pad"), ("Fb", -0.4, 5.2, None, "yard_b"), ("Ba", 0.2, 6.4, 2.8, ""), ("Bc", -0.6, 5.6, 2.5, "compost"), ("4b", 0.3, 6.2, 2.7, "shed")]},
    (-71, 86): {"mouths": (-1, -1), "trees": [(-12.8, -35.8, 8.0), (0.3, -36.9, 11.0), (13.4, -34.6, 7.0), (-25.2, 34.8, 9.5), (26.4, 36.4, 10.5)],
                "n": [("4c", 0.6, 5.5, 2.6, "bed"), ("Bc", -0.1, 6.5, 2.3, ""), ("Fb", 0.4, 5.8, None, "pad2"), ("4c", -0.5, 6.0, 2.7, "compost"), ("Bc", 0.2, 5.1, 2.4, "shed"), ("Fa", -0.3, 6.6, None, "")],
                "s": [("Fb", -0.5, 6.2, None, "yard_a"), ("4a", 0.3, 5.3, 2.8, ""), ("4c", 0.0, 6.7, 2.2, "bed"), ("Ba", 0.5, 5.7, 2.6, "bikes"), ("4b", -0.2, 6.1, 2.9, "grass"), ("Bb", -0.6, 5.4, 2.5, "")]},
    (-70, 86): {"mouths": (1, 1), "trees": [(-26.6, -34.4, 7.5), (-13.8, -36.4, 9.0), (12.6, -35.0, 10.5), (-0.7, 36.0, 8.0), (25.2, 35.4, 6.5), (37.6, -12.5, 9.5)],
                "n": [("4c", -0.2, 6.0, 2.2, "shed"), ("Fb", 0.5, 5.4, None, "yard_c"), ("Fa", -0.6, 6.4, None, "pad"), ("Ba", 0.3, 5.0, 2.7, ""), ("Bc", 0.1, 6.2, 2.5, "bed"), ("4b", -0.4, 5.7, 2.3, "bikes")],
                "s": [("4a", 0.4, 5.6, 2.5, ""), ("Fa", -0.3, 6.6, None, "pad grass"), ("Bb", 0.6, 6.0, 2.9, "compost"), ("4b", -0.1, 5.2, 2.4, "sale"), ("Fa", 0.2, 6.3, None, "yard_b"), ("Bc", -0.5, 5.8, 2.6, "shed")]},
    (-72, 87): {"mouths": (1, 1), "trees": [(-13.4, -36.2, 9.5), (0.2, -34.2, 8.0), (26.2, -36.8, 7.0), (-26.4, 35.6, 11.0), (-0.9, 36.6, 7.5)],
                "n": [("Fb", 0.1, 5.1, None, "yard_c"), ("Bc", 0.5, 6.4, 2.2, "compost"), ("4b", -0.4, 5.8, 2.9, "bed"), ("Fa", 0.3, 6.6, None, ""), ("4a", -0.6, 5.5, 2.4, "bikes"), ("Fb", 0.6, 6.0, None, "pad2")],
                "s": [("Fb", -0.2, 6.3, None, ""), ("Bb", 0.4, 5.4, 2.7, ""), ("Ba", -0.5, 6.7, 2.4, "shed"), ("4b", 0.0, 5.9, 2.6, "bed"), ("Bc", 0.6, 5.2, 2.2, ""), ("4c", -0.3, 6.5, 2.8, "compost")]},
    (-71, 87): {"mouths": (-1, 1), "trees": [(-26.2, -36.8, 8.5), (-0.5, -35.6, 6.5), (13.6, -36.0, 10.0), (-13.0, 34.4, 9.0), (12.4, 36.6, 8.0), (26.0, 35.0, 11.5)],
                "n": [("Ba", -0.3, 6.1, 2.5, "bed"), ("Fb", 0.4, 5.0, None, "pad"), ("4b", 0.6, 6.5, 2.8, "shed"), ("Bb", -0.2, 5.6, 2.3, ""), ("4c", 0.0, 6.3, 2.6, "compost"), ("Bc", -0.5, 5.3, 2.9, "")],
                "s": [("Bb", 0.2, 5.5, 2.6, "bikes"), ("Fb", -0.6, 6.0, None, "yard_b"), ("Fa", 0.3, 6.6, None, ""), ("4b", -0.4, 5.1, 2.2, "bed"), ("4a", 0.5, 6.4, 2.5, ""), ("Bc", 0.1, 5.7, 2.7, "shed")]},
    (-70, 87): {"mouths": (1, -1), "trees": [(-13.0, -34.4, 7.0), (13.0, -36.8, 11.5), (26.6, -35.2, 8.5), (-25.8, 36.8, 9.0), (0.4, 35.0, 10.5), (37.8, 13.0, 6.5)],
                "n": [("4c", 0.2, 6.6, 2.7, ""), ("Fb", -0.4, 5.9, None, "pad grass"), ("Fa", 0.5, 5.2, None, "yard_a"), ("Ba", 0.0, 6.4, 2.3, "compost"), ("Fb", -0.6, 5.7, None, "yard_c"), ("Bb", 0.4, 6.1, 2.8, "shed")],
                "s": [("4b", 0.5, 5.3, 2.4, "bed"), ("Fa", -0.1, 6.2, None, "yard_c"), ("Ba", 0.3, 5.6, 2.8, "bikes"), ("4a", -0.5, 6.7, 2.5, ""), ("Bc", -0.2, 5.0, 2.3, "compost"), ("4b", 0.6, 5.8, 2.9, "")]},
}
PORCH_HOUSE = {"4": ("kit_foursquare_painted", 8.52, 6.96, 10.1, 1.95), "B": ("kit_bungalow_painted", 7.02, 7.47, 7.7, 0.0), "F": ("kit_farmhouse_painted", 6.89, 7.06, 10.7, 0.0)}      # as HOUSE
SOIL = "Color(0.3, 0.235, 0.17, 1)"
GARAGE = ("kit_alley_garage_1_painted", 3.5, 3.9)
NEIGHBORS = ["a glass blower and his mother-in-law", "a night nurse, asleep until two", "a family of five and one bathroom", "a retired conductor who still counts the cars", "two sisters who do not speak", "a school bus driver",
             "the man who fixes everyone's mower", "a choir director with a drum kit", "newlyweds, still on the first can of paint", "a mail carrier who walks for fun", "four students and a snake", "a widow with the best tomatoes on Maple",
             "a machinist and three hounds", "a family saving for a bigger one", "the substitute teacher everybody had", "a baker, up at three"]
# The park's iron fence, in 5 m pieces: a gate at each walk, a slanted piece across each corner, and no gap
# (the four lines and the five gates' middles were worked out together for that).
FENCE = {"n": (-38.212, [-20.58]), "s": (37.88, [15.905]), "e": (38.242, [-0.888]), "w": (-37.917, [5.557, 25.557])}
PIECE = 5.0
HOUSE = {"B": ("kit_victorian_brick", 8.9, 8.7, 12.6, 0.0), "F": ("kit_victorian_frame", 8.4, 9.2, 13.1, -0.8)}      # to its front, to its back, how high, its steps off its middle
COUCH = {"B": (-3.2, 5.6), "F": (-3.4, 6.3)}                 # on the porch, clear of the steps
CARRIAGE = ("kit_carriage_house", 4.9, 4.4, 8.2)
FAMILY = ["one family, three generations", "a dentist and his mother", "a judge, retired", "two professors and a parrot", "a family of six",
          "the organist from the stone church", "a doctor from the hospital", "empty nesters, asking too much for it"]

# ---- (2) Court Street, west: Water Street to Third, Court to Poplar ----
# A row of shops, west to east: (front, name, its sign as art/oxgate_main_signs.py has them, how deep) or a number, a passage
# to the alley that wide. None: for rent, and the word is what the sign said before.
ROWS = {
    ((-80, 81), "n"): [("narrow_c", "Fishing Licenses", "plain | Lie about it here | fish", 30), ("wide", "Unclaimed Freight", "painted:slab | Whatever the train forgot", 25), ("narrow_d", "Work Boots Resoled", "hand | While you sit | boot", 20), 4.5,
                       ("narrow", "Day-Old Bread", "painted:casual | Tomorrow it is croutons | wheat", 30), ("wide_b", "Land Surveyors", "gilt:slab | Your neighbor is wrong", 30), ("narrow_b", "Watch Batteries", "raised:slab || clock", 25), ("wide", "Court Reporting School", "raised | 225 words a minute", 30), ("vacant", None, "BAIT", 20)],
    ((-80, 81), "s"): [("narrow_d", "Lawn Mower Repair", "painted:gothic | Ready by fall | wrench", 20), ("wide_b", "Church Organs", "gilt:roman | Sold, tuned, moved | note", 30), ("narrow_c", "Lopez Tailoring", "script | Hems by Friday | button", 25), ("narrow", "Coin-Op Dog Wash", "box || drop", 20),
                       ("wide", "Used Restaurant Equipment", "painted:gothic | Somebody's dream, half price", 30), ("narrow_b", "Bookkeeping", "plain:light | Bring the shoebox", 25), ("wide", "Halfway Home Furniture", "painted:poster | We deliver halfway | chair", 25), ("wide_b", "Dance Hall Upstairs", "deco | Polka Fridays | note", 30)],
    ((-78, 81), "n"): [("corner", "Verdict Pie & Coffee", "deco | Twelve kinds, all unanimous | cup", 30), ("narrow", "Parking Tickets Paid Here", "plain | Walk up, sigh, pay", 25),
                       ("wide_b", "Ellison Court Suits", "gilt | Look innocent", 30), 4.5, ("wide", "Jury Duty Child Care", "box | Until the verdict | star", 25), ("narrow_c", "Translations", "plain:light | Eleven languages, sworn", 20), ("wide", "Moreno Private Investigations", "gilt:roman | He is at the bowling alley | glasses", 30), ("narrow_d", "Hot Dogs", "hand:casual | Two for the recess", 20)],
    ((-78, 81), "s"): [("wide", "Baby Clothes Resold", "script | They grow | bow", 30), ("narrow_b", "Aquarium Repair", "painted:casual | Bring a bucket | drop", 25), ("wide_b", "Municipal Surplus", "painted:slab | Desks, radios, one fire truck", 30), 3.0, ("wide", "Turner Pest Control", "painted:poster | They were here first", 25),
                       ("wide_b", "Self-Defense", "box:gothic | Saturdays | bolt", 30), ("vacant", None, "TELEVISIONS", 20), ("wide", "Walnut Street Billiard Supply", "raised:slab | Felt, cues, chalk", 30)],
    ((-80, 82), "n"): [3.5, ("wide", "Sunday Best", "script | Church hats and shoes | hat", 25), ("narrow_d", "Candles", "hand | Blessed or plain", 20), ("wide_b", "Funeral Flowers", "gilt | And the other kind | flower", 30), ("narrow", "Tortillas", "painted:casual | Warm at six | wheat", 25), ("narrow_b", "Hymnals & Sheet Music", "raised:roman || note", 30)],
    ((-80, 82), "s"): [("narrow_d", "Radiator Shop", "painted:gothic | Leaks found | wrench", 20), ("wide", "Boat Motors", "painted:slab | Winter storage | anchor", 30), ("narrow", "Knives Sharpened", "hand:casual | Mower blades too | scissors", 25), ("wide_b", "Paint & Wallpaper", "painted:poster | Matched to your swatch", 25),
                       ("wide", "Coleman Vending Machines", "box:gothic | Shake to complain", 30), ("wide_b", "Poplar Street Rooms", "deco | By the week | key", 30), ("corner", "The Last Call", "deco | Before the river | mug", 30)],
    ((-79, 82), "n"): [("wide_b", "Beds & Mirrors", "raised | Not like that", 30), ("wide", "Vacuum Tubes", "painted:slab | They still glow | bolt", 25), ("narrow_d", "Hot Soup", "hand | One kind a day | cup", 20), ("wide_b", "Grover Trophy & Plaque", "gilt | Second place is cheaper | star", 30), 3.0,
                       ("wide", "Bakers Supply", "painted:gothic | Flour by the sack | wheat", 30), ("vacant", None, "HATS", 20), ("wide_b", "Church Bus Rental", "plain | Fifty seats, one hymnal", 25)],
    ((-79, 82), "s"): [("wide", "Ceiling Fans", "box | All of them on", 30), ("narrow_c", "Buckley Barber College", "painted:casual | Four dollars, no mirrors | scissors", 25), ("narrow_d", "Ice", "hand | Block or crushed | drop", 20), ("wide_b", "Wrestling School", "painted:poster | Fall for a living", 30), 4.5,
                       ("narrow", "Doll Hospital", "script | Visiting hours one to five | bow", 25), ("vacant", None, "SEED", 20), ("wide", "Used Pianos", "raised:slab | You haul | piano", 30), ("narrow_b", "Parts For Lamps", "plain:light || clock", 30)],
}
# ---- (3) city hall and its squares: Third Street to Mill, Depot to Cherry ----
# Which front stands where is the lot sheet's, with corner for corner_b (that one's painting is drawn too big).
ROWS.update({
    ((-77, 77), "n"): [("wide_c", "Luggage Repair", "painted:slab | Handles, wheels, regrets | key", 30), 3.0, ("wide_e", "Hotel Supply", "gilt | Small soap by the case", 30), 3.0, ("wide_d", "Punch Clocks", "raised:slab | You were late | clock", 30),
                       ("wide_b", "Uniforms & Name Tags", "painted:gothic | Hello, it says here | button", 30), ("wide", "Exhaust Hood Cleaning", "painted:poster | We have seen your kitchen | drop", 25), ("wide_d", "The Layover", "deco | Coffee until the last train | cup", 30)],
    ((-77, 77), "s"): [("wide", "Notary Public", "gilt:roman | Sign here, and here, and here | key", 30), ("wide_e", "Zoning Advice", "gilt | It depends", 30), 3.0, ("wide_d", "Seals, Stamps & Ribbon", "raised | Make it look official | star", 30), ("wide_c", "Recount Coffee", "deco | Counted twice, still cold | cup", 30),
                       ("wide_b", "Campaign Buttons", "painted:poster | Winners and losers, one price | button", 25), ("corner", "The Quorum", "deco | Five at the bar will do | mug", 30)],
    ((-75, 77), "n"): [("corner", "Depot Street Grill", "deco | Eggs all day | cup", 30), ("wide_d", "Model Trains", "painted:casual | These run on time | clock", 30), ("wide_e", "Money Orders", "box | Exact change admired", 30), ("wide", "Mattresses Rebuilt", "painted:slab | Bring your lump", 30),
                       ("wide_c", "Stuck Safes", "gilt:slab | Opened for the owner | key", 30), ("corner", "Mill Street Hardware", "painted:slab | One of each, somewhere | wrench", 30)],
    ((-75, 77), "s"): [("narrow_d", "Envelopes", "plain:light | Licked or not", 30), ("wide_c", "Stamps & Coins", "gilt:roman | No, yours is not rare | star", 30), ("vacant", None, "GREETING CARDS", 20), ("wide_e", "Boxes, Twine & Tape", "painted:gothic | It will survive the trip | bow", 30),
                       ("wide_b", "Lost Parcels Found", "plain | It was next door | glasses", 25), ("wide_d", "Fax & Copy", "box:gothic | People still ask | bolt", 30), ("corner", "Return to Sender", "deco | Drinks, no forwarding address | mug", 30)],
    ((-76, 78), "n"): [("corner", "Elm Street Lunch Counter", "deco | Pie before noon is legal | cup", 30), ("wide_d", "Blueprints Copied", "painted:slab | We only copy them | glasses", 30), ("wide_c", "Complaints Typed", "plain:light | Two dollars a page, three if angry", 30), ("wide_b", "Flags & Bunting", "painted:poster | Half-staff kits in stock | star", 30),
                       ("wide", "Ribbon Cuttings", "script | Big scissors for rent | scissors", 25), ("corner", "Fifth Street Savings", "gilt:roman | Mostly savings | key", 30)],
    ((-76, 78), "s"): [("narrow_f", "High Shine", "hand:casual | Sit like a judge | boot", 30), ("wide_d", "Wigs & Hairpieces", "script | Nobody has noticed | bow", 30), ("vacant", None, "NOTIONS", 20), ("wide_c", "Passport Pictures", "box | Do not smile | glasses", 30), ("wide", "Tall & Stout", "painted:slab | Suits for the rest of us | button", 25),
                       ("wide_b", "Umbrella Hospital", "painted:casual | Ribs set while you wait | drop", 25), ("corner", "Cherry Street Chop House", "deco | The council eats in back | mug", 30)],
})
# A public building on a lawn of its own: its model, the side it looks to, how high, from its middle to the foot of its steps,
# how far in from there its hall is, how wide its three doors stand together, and what it is.
LAWNS = {(-77, 78): ("CityHall", "oxgate_city_hall", "n", 20.1, 27.1, 11.5, 14.0, "City Hall"), (-75, 78): ("PostOffice", "oxgate_post_office", "s", 14.0, 27.08, 8.5, 14.0, "The post office")}
BIG_ONES = ("Church", "CityHall", "PostOffice")
SIDE = {(-77, 77): 1, (-75, 77): -1, (-76, 78): -1, (-80, 81): -1, (-78, 81): 1, (-80, 82): 1, (-79, 82): -1}      # which way the alley lies off the middle: the other side has room for a row of cars
LOTS = {(-76, 77): ("lot_far", "lot"), (-79, 81): ("lot", "lot_far"), (-78, 82): ("lot_far", "lot")}  # whole squares of parking: how the north half is laid, and the south
LOT_CARS = {(-76, 77): ([(0, 11, 2, 0), (2, 4, 1, 1)], [(0, 7, 0, 1), (1, 21, 3, 0), (2, 9, 5, 1)]), (-79, 81): ([(0, 3, 1, 1), (1, 17, 4, 0), (3, 8, 0, 0)], [(0, 14, 2, 0), (1, 5, 3, 1), (2, 20, 5, 1)]),
            (-78, 82): ([(0, 6, 3, 1), (2, 13, 0, 0)], [(0, 19, 5, 0), (2, 4, 2, 1), (3, 11, 1, 1)])}
LOT_TREES = {(-76, 77): [(-31.0, -34.4, 7.5), (11.0, -35.4, 9.0), (-19.0, -4.1, 6.5), (6.0, 4.1, 8.5), (36.2, 5.5, 7.0), (-24.0, 35.2, 9.5), (30.5, 34.2, 6.0)], (-79, 81): [(-36.4, -6.0, 6.0), (36.2, -21.0, 7.5), (-14.0, 4.2, 8.0), (9.5, 4.0, 9.5), (-30.0, 34.6, 7.0), (-12.0, 33.4, 9.0), (21.5, 35.0, 6.5)],
             (-78, 82): [(-33.0, -34.0, 9.5), (4.0, -35.2, 7.0), (26.0, -33.6, 8.5), (-8.0, -4.2, 7.5), (22.5, -4.0, 9.0), (36.2, 21.0, 6.5), (-35.0, 36.4, 5.5)]}
YARD_CARS = {(-77, 77): [(9.4, 3), (25.6, 0)], (-75, 77): [(4.0, 5), (17.5, 2), (28.3, 1)], (-76, 78): [(12.1, 4)], (-80, 81): [(-12.0, 2), (17.6, 1)], (-78, 81): [(-20.0, 0), (6.6, 4), (24.8, 3)], (-80, 82): [(20.4, 5)], (-79, 82): [(-26.2, 1), (11.0, 2)]}      # behind the shops: (along the alley, colour)
STREET_TREES = {(-77, 77): "n-26 n5 s-13.5 s27", (-76, 77): "n-20 n9 n35 s-33 s2 s20", (-75, 77): "n-14 n21 s-28 s8", (-77, 78): "n-33 n-15 n26 s-24 s13 s36", (-76, 78): "n-29 n12 s-11 s18", (-75, 78): "n-31 n17 n34 s-20 s28", (-72, 83): "n-30 n5 s-14 s25", (-71, 83): "n-7 n36 s-34 s-2 s17", (-70, 83): "n-24 n11 s-10 s32", (-72, 84): "n-19 n16 s-27 s9", (-71, 84): "n-31 n-3 n23 s-16 s34", (-70, 84): "n-10 n29 s-33 s4",
                (-72, 85): "n-33 n9 s-19 s26", (-71, 85): "n-6 n21 s-28 s1.5 s35", (-70, 85): "n-22 n3.5 n34 s-8 s19", (-72, 86): "n-28 n14 s-36 s-3 s29", (-71, 86): "n-17 n31 s-23 s8", (-70, 86): "n-31 n-9 n18 s-12 s24",
                (-72, 87): "n-5 n28 s-30 s13", (-71, 87): "n-32 n2 s-18 s6 s33", (-70, 87): "n-13 n23 s-25 s10.5",
                (-72, 81): "n-29 n8 s-6 s31", (-71, 81): "n-12 n27 s-31 s5", (-70, 81): "n-34 n-1 n19 s-22 s14", (-72, 82): "n-17 n33 s-35 s2", (-70, 82): "n-8 n30 s-15 s24", PARK: "n-26 n13 s-9 s29",
                (-80, 81): "n-25 n2.5 s-9 s22", (-78, 81): "n9.5 n28 s-20.5 s31", (-80, 82): "n-37.5 n-8.8 n19 s-16 s17", (-79, 82): "n-32 n0 s-14.5 s7.5", (-79, 81): "n-33 n6 n30 s-18 s12", (-78, 82): "n-14 n23 s-30 s3 s33"}
STREETS_X = {-77: ("Third", "Fourth"), -76: ("Fourth", "Fifth"), -75: ("Fifth", "Mill"), -80: ("Water", "First"), -79: ("First", "Second"), -78: ("Second", "Third"), -72: ("Sixth", "College"), -71: ("College", "Seventh"), -70: ("Seventh", "Eighth")}
STREETS_Z = {77: ("Depot", "Elm"), 78: ("Elm", "Cherry"), 81: ("Court", "Walnut"), 82: ("Walnut", "Poplar"), 83: ("Poplar", "Oak"), 84: ("Oak", "Maple"), 85: ("Maple", "Locust"), 86: ("Locust", "Hickory"), 87: ("Hickory", "Viaduct")}
SQUARES = {"oxgate_big_%d_%d" % (-i, j): (i, j) for i, j in list(BIG) + [PARK]}
SQUARES.update({"oxgate_court_%d_%d" % (-i, j): (i, j) for i, j in sorted(SIDE) + sorted(LOTS) if j > 80})
SQUARES.update({"oxgate_big_%d_%d" % (-i, j): (i, j) for i, j in BIG_SOUTH})      # (a new piece goes last: a square's trees are numbered by its place here)
SQUARES.update({"oxgate_porch_%d_%d" % (-i, j): (i, j) for i, j in PORCH})
SQUARES.update({"oxgate_hall_%d_%d" % (-i, j): (i, j) for i, j in [(-77, 77), (-76, 77), (-75, 77), (-77, 78), (-76, 78), (-75, 78)]})
SQUARES.update({"oxgate_porch_%d_%d" % (-i, j): (i, j) for i, j in PORCH_SOUTH})
PORCH.update(PORCH_SOUTH)
BIG.update(BIG_SOUTH)
TALL = dict(M.TALL, wide_c=9.1, wide_d=9.5, wide_e=12.5, narrow_e=12.0, narrow_f=8.5)
OURS = ("oxgate_big_", "oxgate_court_", "oxgate_porch_", "oxgate_hall_")
GIVEN = set(BIG_SOUTH) | set(PORCH)                         # squares whose paintings are in the table: tools/oxgate_painted.py keeps them


def cells():
    """The map's cells for these squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, at in sorted(SQUARES.items())]


def drawn(at):
    """The drawing's houses on a square: {side: [(its middle, "mansion" or "rental") west to east]}."""
    out = {"n": [], "s": []}
    for b in Q._layout_plain()["buildings"]:
        if b["use"] in ("mansion", "rental", "church", "house"):
            x, z = Q.D.centroid(b["poly"])
            x, z = x - at[0] * 100, z - at[1] * 100
            if abs(x) < 50 and abs(z) < 50:
                out["n" if z < 0 else "s"].append((round(x, 1), b["use"]))
    return {k: sorted(v) for k, v in out.items()}


def look(kind, g):
    """The painting a table's row names: "Bc" is the brick house's third; "B" is left to the painter."""
    return g if len(kind) == 1 else (g if "_painted" in g else g + "_painted") + ("" if kind[1] == "a" else "_" + kind[1])


def yard(e, no, at):
    """A back yard's model. Where the table names the paintings the painter keeps out, so its painting is named here."""
    return "kit_back" + e + ("_painted" + "_b" * (no % 2) if at in GIVEN else "")


def new():
    return {"gates": [], "drives": [], "paint": [], "buildings": [], "extras": [], "bays": [], "cars": [], "trees": [], "things": [], "lamps": [], "props": [], "signs": [], "alley": None, "doors": []}


def big_square(at):
    """A square of the big old houses: a drive's worth of alley down the middle, a house and a carriage house to a lot."""
    q, T, plan = new(), BIG[at], drawn(at)
    lay = lambda n, x0, z0, x1, z1, c: q["paint"].append((n, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), c))
    west, east = (m * 3.8 for m in T["mouths"])
    lay("Alley", -36, -3.1, 36, 3.1, M.ASPHALT)
    for n, s, m in (("West", -1, west), ("East", 1, east)):
        lay("Mouth" + n, s * 36, m - 3, s * KERB, m + 3, M.ASPHALT)
        lay("Turn" + n, s * 33, min(-3.1, m - 3), s * 38, max(3.1, m + 3), M.ASPHALT)
    q["alley"] = [[-45.0, west], [-37.0, west], [-31.0, 0.0], [31.0, 0.0], [37.0, east], [45.0, east]]
    no = 0
    for side, s in (("n", -1), ("s", 1)):
        for k, row in enumerate(T[side]):
            if row is None:                                 # the church's lot
                g = "oxgate_church_stone"
                q["buildings"].append(("Church", g, -26.4, s * (LOT - 3.0 - 12.9), side, {"pad": "shops", "height": 24.0, "walk_in": True, "front": 12.9, "deep": 6.0, "wide": 16.0, "about": "The stone church on Court Street"}))
                q["doors"].append(("Church", -26.4, s))
                lay("PathChurch", -28.2, s * 34.0, -24.6, s * LOT, M.WALK)
                lay("PadChurch", -36.5, s * 3.1, -17.0, s * 9.0, M.ASPHALT)
                q["cars"].append((-31.8, s * 6.3, side, 2))
                continue
            no += 1
            kind, dx, lawn, cdx, extra = row
            extra, rental = extra.split(), plan[side][k][1] == "rental"
            lot = -29.25 + 19.5 * k
            x = lot + dx + (9.0 if BREAK == "overlap" and at == (-71, 81) and no == 2 else 0.0)
            g, front, behind, high, step = HOUSE[kind[0]]
            g = look(kind, g)
            z = s * (LOT - lawn - front)
            flats = 3 + (no * 7 + at[0] + at[1]) % 4
            about = "%d flats, %d doorbells" % (flats, flats + 1) if rental else FAMILY[(no * 3 + at[0] * 5 + at[1]) % len(FAMILY)]
            q["buildings"].append(("Home%d" % no, g, x, z, side, {"pad": "flats", "height": high, "walk_in": True, "front": front, "about": about, "homes": flats if rental else 1}))
            q["doors"].append(("Home%d" % no, x + s * step, s))
            lay("Path%d" % no, x + s * step - .7, s * (LOT - lawn - .3), x + s * step + .7, s * LOT, M.WALK)
            cz = s * (3.1 + .4 + CARRIAGE[1] - (3.0 if BREAK == "alley" and at == (-70, 81) and no == 3 else 0.0))
            q["buildings"].append(("Carriage%d" % no, CARRIAGE[0] + ("_painted" + "_b" * ((k + (s > 0)) % 2) if at in GIVEN else ""), lot + cdx, cz, "s" if side == "n" else "n", {"pad": "flats", "height": CARRIAGE[3], "front": CARRIAGE[1], "about": "carriage house"}))
            lay("Apron%d" % no, lot + cdx - 2.2, s * 3.1, lot + cdx + 2.2, s * 3.8, M.ASPHALT)
            way = 1 if cdx > 0 else -1
            back = lot + way * (abs(cdx) - 4.8) / 2
            lay("Back%d" % no, back - .5, s * 3.1, back + .5, s * (LOT - lawn - front - behind + .3), M.WALK)
            ex = lot - way * 5.1                            # the other half of the yard
            for e in extra:
                if e.startswith("yard"):
                    q["extras"].append(("Yard%d" % no, yard(e, no, at), ex, s * 7.6, side))
                elif e in ("pad", "pad2"):
                    lay("Pad%d" % no, ex - 3.0, s * 3.1, ex + 3.0, s * 8.8, M.ASPHALT)
                    for c in range(1 if e == "pad" else 2):
                        q["cars"].append((ex + (1.4 if c else -1.5), s * 5.9, side if c else ("s" if side == "n" else "n"), (no * 5 + c * 2 + at[1]) % 6))
                elif e == "bikes":
                    q["extras"].append(("Bikes%d" % no, "kit_bike_rack" + "_painted" * (at in GIVEN), ex, s * 11.0, side))
                elif e == "mail":
                    q["extras"].append(("Mail%d" % no, "kit_mailbox_cluster", x + s * step + 2.3, s * (LOT - .9), side))
                elif e == "couch":
                    cx, cy = COUCH[kind[0]]
                    q["props"].append(("Couch%d" % no, "base:sofa", x + s * cx, z + s * cy, side, 1.3, kind[0]))
                elif e == "grass":
                    q["cars"].append((x - 4.2, s * (LOT - 2.4), "e", (no + at[0]) % 6))
    q["trees"] = list(T["trees"])
    return q


def porch_square(at):
    """A square of the older porch houses: six to a side, a garage on the alley where the drawing has one."""
    q, T = new(), PORCH[at]
    lay = lambda n, x0, z0, x1, z1, c: q["paint"].append((n, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), c))
    west, east = (m * 3.8 for m in T["mouths"])
    lay("Alley", -36, -3.1, 36, 3.1, M.ASPHALT)
    for n, s, m in (("West", -1, west), ("East", 1, east)):
        lay("Mouth" + n, s * 36, m - 3, s * KERB, m + 3, M.ASPHALT)
        lay("Turn" + n, s * 33, min(-3.1, m - 3), s * 38, max(3.1, m + 3), M.ASPHALT)
    q["alley"] = [[-45.0, west], [-37.0, west], [-31.0, 0.0], [31.0, 0.0], [37.0, east], [45.0, east]]
    no = 0
    for side, s in (("n", -1), ("s", 1)):
        for k, (kind, dx, lawn, gdx, extra) in enumerate(T[side]):
            no += 1
            extra, lot = extra.split(), -32.5 + 13.0 * k
            extra += ["yard_c"] if BREAK == "mouth" and at == (-71, 86) and (side, k) == ("n", 5) else []
            g, front, behind, high, step = PORCH_HOUSE[kind[0]]
            x, z = lot + dx, s * (LOT - lawn - front)
            door = x + s * step
            q["buildings"].append(("Home%d" % no, look(kind, g), x, z, side, {"pad": "flats", "height": high, "walk_in": True, "front": front, "about": NEIGHBORS[(no * 5 + at[0] + (at[1] - 84) * 7) % len(NEIGHBORS)], "homes": 1}))
            q["doors"].append(("Home%d" % no, door, s))
            lay("Path%d" % no, door - .6, s * (LOT - lawn - .3), door + .6, s * LOT, M.WALK)
            if gdx is not None:
                near = 7.2 if k == 5 and s == T["mouths"][1] else 4.1      # (the last one by the alley's mouth stands back: the lane swings past it)
                q["buildings"].append(("Garage%d" % no, GARAGE[0] + "_b" * ((k + (s > 0)) % 2), lot + gdx, s * (near + GARAGE[1]), "s" if side == "n" else "n", {"pad": "flats", "height": GARAGE[2], "front": GARAGE[1], "about": "garage"}))
                lay("Apron%d" % no, lot + gdx - 1.8, s * 3.1, lot + gdx + 1.8, s * (near + .2), M.ASPHALT)
                lay("Back%d" % no, lot - 1.1, s * 3.1, lot - .1, s * (LOT - lawn - front - behind + .3), M.WALK)
            for e in extra:
                if e.startswith("yard"):
                    q["extras"].append(("Yard%d" % no, yard(e, no, at), lot + 1.6, s * 9.0, side))
                elif e in ("pad", "pad2"):
                    lay("Pad%d" % no, lot - 3.0, s * 3.1, lot + 3.0, s * 8.8, M.ASPHALT)
                    for c in range(1 if e == "pad" else 2):
                        q["cars"].append((lot + (1.5 if c else -1.4), s * 5.9, side if c else ("s" if side == "n" else "n"), (no * 5 + c * 2 + at[0]) % 6))
                elif e == "grass":
                    q["cars"].append((x - 4.0, s * (LOT - 2.2), "e", (no + at[0]) % 6))
                elif e == "sale":
                    q["extras"].append(("Sale%d" % no, "kit_yard_sale", x - 3.6, s * (LOT - 2.6), side))
                elif e == "bed" and at in PORCH_SOUTH:       # dug in the ground: the painted raised bed is on the painters' hold list
                    lay("Bed%d" % no, lot - 5.2, s * 8.0, lot - 1.9, s * 10.2, SOIL)
                else:
                    m, ex, ez = {"shed": ("kit_shed_painted" + "_b" * (no % 2), 3.7, 6.6), "bed": ("kit_raised_bed_painted", 3.5, 9.2), "compost": ("kit_compost_bins_painted", 3.7, 5.0), "bikes": ("kit_bike_rack_painted", 3.6, 12.6)}[e]
                    q["extras"].append((e.capitalize() + str(no), m, lot - ex, s * ez, "ns"[side == "n"] if e == "shed" else side))
    q["trees"] = list(T["trees"])
    return q


def fence(q):
    """The park's fence and gates; the slanted pieces join the ends the straight runs leave."""
    at = lambda f, a: (a, FENCE[f][0]) if f in "ns" else (FENCE[f][0], a)
    ends, no = {}, [0]

    def piece(a, b):
        no[0] += 1
        q["extras"].append(("Fence%d" % no[0], "kit_iron_fence_5_painted", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, round(math.degrees(math.atan2(a[1] - b[1], b[0] - a[0])), 3)))
        q["gates"].append((a, b))
    edge = {"n": ("w", "e"), "s": ("w", "e"), "w": ("n", "s"), "e": ("n", "s")}
    for f, (_, gates) in FENCE.items():
        low, high = (FENCE[e][0] for e in edge[f])
        for k, g in enumerate(gates):
            q["extras"].append(("Gate%s%d" % (f.upper(), k + 1), "kit_iron_gate_painted", *at(f, g), f))
        for k in range(len(gates) - 1):                     # between two gates
            for i in range(round((gates[k + 1] - gates[k] - PIECE) / PIECE)):
                piece(at(f, gates[k] + PIECE * (i + .5)), at(f, gates[k] + PIECE * (i + 1.5)))
        for end, start, way in ((low, gates[0] - PIECE / 2, -1), (high, gates[-1] + PIECE / 2, 1)):
            n = int((abs(end - start) - .8) // PIECE)
            for i in range(n):
                a, b = at(f, start + way * PIECE * i), at(f, start + way * PIECE * (i + 1))
                piece(*((a, b) if way > 0 else (b, a)))
            ends[(f, edge[f][way > 0])] = at(f, start + way * PIECE * n)
    for a, b in (("n", "w"), ("n", "e"), ("s", "w"), ("s", "e")):
        piece(ends[(a, b)], ends[(b, a)])
    if BREAK == "gap":
        q["gates"].pop(20)


def park():
    """The quarter's park: old trees, a bandstand off the middle, walks that go where people cut across."""
    q = new()
    lay = lambda n, x0, z0, x1, z1: q["paint"].append((n, x0, z0, x1, z1, M.WALK))
    lay("FromCourt", -21.0, -39.0, -18.6, 6.4)              # from the houses on Walnut down to the bandstand's walk
    lay("Long", -39.0, 4.0, 13.0, 6.4)
    lay("Stand", 3.0, -4.0, 19.0, 10.0)
    lay("ToSeventh", 19.0, -1.6, 39.0, 0.8)
    lay("ToPoplar", 14.2, 10.0, 16.6, 39.0)
    lay("Short", -21.0, 6.4, -18.9, 26.0)
    lay("ToCollege", -39.0, 23.8, -21.0, 26.0)
    q["buildings"].append(("Bandstand", "kit_bandstand", 10.6, 2.6, "w", {"pad": "shops", "height": 7.8, "about": "The bandstand"}))
    fence(q)
    q["things"] = [["base:bench", -16.9, -14.0, -90], ["base:bench", -22.7, 15.5, 90], ["base:bench", 4.6, 12.1, 180], ["base:bench", 21.4, -3.3, 0], ["base:bench", 27.0, 2.4, 180], ["base:bin", -17.2, 2.6, 0], ["base:bin", 18.4, 12.0, 0]]
    q["lamps"] = [(-17.6, 8.0, 180), (20.6, 10.6, -90), (-22.2, -24.0, 90)]
    q["trees"] = [(-32.0, -31.0, 13.0), (-11.0, -33.0, 11.0), (3.5, -27.0, 14.0), (17.0, -34.5, 10.0), (31.0, -26.0, 12.5), (-30.5, -13.5, 12.0), (-8.5, -15.5, 13.5), (15.0, -16.5, 9.0), (34.0, -10.5, 11.0), (-31.5, 14.5, 10.5),
                  (-9.0, 14.5, 12.0), (-1.5, 29.0, 13.5), (-14.5, 33.5, 9.5), (-32.0, 33.0, 12.5), (26.5, 14.0, 13.0), (24.0, 31.5, 11.5), (35.0, 23.0, 8.5), (6.5, 20.5, 8.0)]
    return q


def shops(at, side):
    """A row's shops, west to east, as tools/make_oxgate_main.py has them: x0 and x1 from the square's middle."""
    x, out = -LOT if (at, side) != ((-80, 82), "n") else -11.0, []
    street = {("n", 77): 600, ("s", 77): 700, ("n", 78): 800, ("s", 78): 900, ("n", 81): 200, ("s", 81): 300, ("n", 82): 400, ("s", 82): 500}[(side, at[1])] + (at[0] + 80) * 30
    for r in ROWS[(at, side)]:
        if not isinstance(r, tuple):
            x += r
            continue
        front, name, sign, deep = r
        wide = 7.5 if front[:4] in ("narr", "vaca") else 12.0 if front[:4] == "wide" else 15.0
        flip = front.startswith("corner") and (x < 0) == (side == "s")                     # the corner's own front is on the street's side
        front = "narrow_b" if BREAK == "twin" and (at, side) == ((-78, 81), "s") and len(out) == 0 else front
        out.append({"no": street + len(out) * 3 + 1, "name": name or "For Rent", "model": KIT + front + ("_k" if flip else ""), "x0": x, "x1": x + wide, "trade": "empty" if name is None else "shop",
                    "front": "C" if front.startswith("corner") else "W" if wide == 12.0 else "N", "deep": deep, "sign": sign})
        x += wide
    if BREAK == "row" and (at, side) in (((-80, 81), "n"), ((-77, 77), "s")):
        out.pop(3)
    return out


def rows():
    """Every row of shops, for the names over them: [(the model's name, its shops, does it look north, where it is)]."""
    return [("oxgate_downtown_signs_%d_%d%s" % (-at[0], at[1], side), shops(at, side), side == "n", "%s Street, %s to %s" % ((STREETS_Z[at[1]][side == "s"],) + STREETS_X[at[0]])) for at, side in sorted(ROWS)]


def court_square(at):
    """A square of shops, a row on each street and the alley between."""
    q, off = new(), SIDE[at] * 3.8
    lay = lambda n, x0, z0, x1, z1, c: q["paint"].append((n, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), c))
    lay("YardNorth", -LOT, -9.0, LOT, off - 3, M.WALK)
    lay("YardSouth", -LOT, off + 3, LOT, 9.0, M.WALK)
    lay("Alley", -KERB, off - 3, KERB, off + 3, M.ASPHALT)
    q["alley"] = [[-45.0, off], [45.0, off]]
    room = -SIDE[at]                                        # the side with room for cars: the flats' and the shops'
    q["bays"].append(("kit_bay_row_single_12", -19.0 if at[0] == -80 else 14.0, room * 6.2))
    lay("Bays", -36.4 if at[0] == -80 else -3.4, room * .8, -1.6 if at[0] == -80 else 31.4, room * 8.95, M.ASPHALT)
    if at == (-80, 82):
        g = "oxgate_church_brick"
        q["buildings"].append(("Church", g, -25.0, -(LOT - 2.6 - 13.0), "n", {"pad": "shops", "height": 45.0, "walk_in": True, "front": 13.0, "deep": 6.0, "wide": 14.0, "about": "St. Brendan's, for the boatmen"}))
        q["doors"].append(("Church", -25.0, -1))
        lay("PathChurch", -26.8, -35.6, -23.2, -LOT, M.WALK)
    for side, s in (("n", -1), ("s", 1)):
        row = shops(at, side)
        for a in row:
            m = (a["x0"] + a["x1"]) / 2
            q["buildings"].append(("Shop%d" % a["no"], M.model_of(dict(a, painted=False)), m, s * (LOT - a["deep"] / 2), side,
                                   {"pad": "shops", "height": TALL[a["model"][len(KIT):]], "walk_in": a["trade"] != "empty", "front": a["deep"] / 2, "about": a["name"]}))
            q["doors"].append(("Shop%d" % a["no"], M.door_x(a, -s), s))
            if a["deep"] < 30:
                lay("Behind%d" % a["no"], a["x0"], s * 9.0, a["x1"], s * (LOT - a["deep"]), M.WALK if a["no"] % 2 else M.ASPHALT)
        ends = [(-LOT if (at, side) != ((-80, 82), "n") else -11.0)] + [e for a in row for e in (a["x0"], a["x1"])] + [LOT]
        for k in range(0, len(ends), 2):
            if ends[k + 1] - ends[k] > .3:
                lay("Passage%s%d" % (side, k), ends[k], s * 9.0, ends[k + 1], s * LOT, M.WALK)
        q["signs"].append(("oxgate_downtown_signs_%d_%d%s" % (-at[0], at[1], side), side))
    x0 = -35.2 if at[0] == -80 else -2.2
    for x, c in YARD_CARS[at]:
        n = round((x - x0 - 1.35) / 2.7)
        q["cars"].append((x0 + 1.35 + 2.7 * n if 0 <= n < 12 else x, room * 6.2, "ns"[n % 2], c))
    return q


def lawn_square(at):
    """City hall or the post office, alone on its square: a lawn, walks where people cut across it, benches, old trees."""
    q = new()
    n, g, side, high, front, deep, wide, about = LAWNS[at]
    s = -1 if side == "n" else 1
    lay = lambda n, x0, z0, x1, z1, c=M.WALK: q["paint"].append((n, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), c))
    q["buildings"].append((n, g, 0.0, 0.0, side, {"pad": "shops", "height": high, "walk_in": True, "front": front, "deep": deep, "wide": wide, "about": about}))
    q["doors"].append((n, 0.0, s))
    lay("PathSteps", -12.5 if s < 0 else -18.5, s * (front - .3), 12.5 if s < 0 else 18.5, s * 32.5)
    lay("PathStreet", -4.0, s * 32.5, 4.0, s * LOT)
    if n == "CityHall":
        lay("PathThird", -LOT, -35.0, -12.5, -32.5)         # to the shops and the bar on the corners
        lay("PathFourth", 12.5, -34.2, LOT, -31.7)          # to the parking lot
        lay("PathBack", -1.8, 29.4, 1.8, LOT)               # out at the back door, toward Main
        q["things"] = [["base:bench", -16.5, -30.9, 180], ["base:bench", 9.2, -34.0, 90], ["base:bench", 20.6, -30.2, 180], ["base:bench", 3.4, 33.0, -90], ["base:bin", -6.0, -33.4, 0], ["base:bin", 13.4, -30.6, 0]]
        q["lamps"] = [(-13.6, -36.2, 180), (13.8, -29.0, 180), (-3.0, 34.6, 90)]
        q["trees"] = [(-34.5, -28.0, 12.0), (-32.0, -11.5, 10.5), (-35.2, 6.0, 13.0), (-31.8, 24.5, 9.5), (-20.0, 34.5, 11.5), (13.5, 33.6, 8.5), (30.5, 35.0, 12.5), (34.8, 14.0, 11.0), (32.2, -6.5, 13.5), (34.0, -24.0, 9.0), (26.0, -37.0, 7.5), (-25.5, -37.2, 8.0)]
    else:                                                   # the mail trucks come in from Elm to the docks at its back
        lay("DriveMail", 0.8, -KERB, 6.8, -35.8, M.ASPHALT)           # (a street lamp stands at the middle of the side)
        lay("DriveDock", -15.5, -36.2, 15.5, -29.9, M.ASPHALT)
        turn = [[round(3.8 - 4.0 * (1 - math.cos(math.radians(a))), 2), round(-37.8 + 4.0 * math.sin(math.radians(a)), 2)] for a in range(0, 91, 15)]
        q["drives"] = [[[3.8, -46.0], *turn, [-7.5, -33.8]], [[-7.5, -33.8], [7.5, -33.8]]]      # in from Elm, round the bend and along the dock, in one go (Codex, Crucible 960); then the dock's whole length
        if BREAK == "mail":
            q["drives"] = [[[3.8, -46.0], [3.8, -36.0]], [[-7.5, -33.8], [7.5, -33.8]]]
        lay("PathMill", 18.5, 29.6, LOT, 32.0)
        q["cars"] = [(-11.9, -32.8, "s", "base:van"), (12.1, -32.8, "s", "base:van")]
        q["things"] = [["base:bench", -12.0, 34.0, 180], ["base:bench", 21.6, 33.4, 180], ["base:bin", 6.0, 33.6, 0]]
        q["lamps"] = [(-6.2, 35.2, 90), (17.0, -36.9, 0)]
        q["trees"] = [(-33.0, -33.5, 9.0), (28.5, -34.8, 11.0), (35.0, -16.0, 8.5), (32.4, 3.5, 12.0), (34.6, 21.0, 9.5), (-31.6, -9.0, 10.5), (-35.0, 12.5, 13.0), (-30.4, 34.6, 10.0)]
    return q


def lot_square(at):
    """A whole square of parking, as drawn: one half laid one way and the other another, a walk between them."""
    q = new()
    for s, kind, cars in zip((-1, 1), LOTS[at], LOT_CARS[at]):
        h = {"paint": [], "bays": [], "cars": [], "lamps": [], "back_trees": []}
        lay = lambda n, x0, x1, a, b, c: h["paint"].append((n + ("North" if s < 0 else "South"), x0, min(a * s, b * s), x1, max(a * s, b * s), c))
        getattr(M, kind)(h, lay, s, cars)
        for k in ("paint", "bays", "cars", "lamps"):
            q[k] += h[k]
    q["paint"].append(("Walk", -LOT, -1.2, LOT, 1.2, M.WALK))
    q["trees"] = list(LOT_TREES[at])
    return q


def square(nm):
    at = SQUARES[nm]
    q = big_square(at) if at in BIG else porch_square(at) if at in PORCH else park() if at == PARK else court_square(at) if at in SIDE else lawn_square(at) if at in LAWNS else lot_square(at)
    def aside(x, s):                                        # the nearest place to x on that pavement that is before no door
        return next(v for d in range(40) for v in (x + d * .4, x - d * .4) if abs(v) < 39.5 and all(abs(v - dx) > 2.0 for _, dx, side in q["doors"] if side == s))
    for w in STREET_TREES[at].split():
        s = -1 if w[0] == "n" else 1
        q["trees"].append((round(aside(float(w[1:]), s), 1), 42.3 * s, 5.5 + (len(q["trees"]) * 7 % 5) * .5))
    q["things"].append(["base:hydrant", round(aside(37.0 if at[0] % 2 else -36.2, -1), 1), -42.4, 0])
    if BREAK == "cars" and at == (-71, 81):
        q["cars"] += [(-30.0 + 6 * k, 0.0, "e", k) for k in range(5)]
    if BREAK == "door" and at == (-78, 81):
        q["trees"].append((q["doors"][2][1], -42.3, 6.0))
    return q


def before(e, out):
    """The place `out` metres in front of something."""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[e[4]]
    return [round(e[2] + dx * out, 2), round(e[3] + dz * out, 2)]


def put(f, x, z):
    """Where something stands: f is the side it looks to, or how many degrees it is turned."""
    if isinstance(f, str):
        return M.put(f, x, z)
    c, n = math.cos(math.radians(f)), math.sin(math.radians(f))
    return "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)" % tuple(round(v, 5) + 0.0 for v in (c, n, -n, c, x, z))


def write(nm, q):
    at = SQUARES[nm]
    num = lambda v: ("%.3f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    say = lambda v: str(v).lower() if isinstance(v, bool) else '"%s"' % v if isinstance(v, str) else num(v)
    trees = [dict(M.TREES, kind="tree", count=1, height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5, seed=900 + 40 * list(SQUARES).index(nm) + k, clear=[], anywhere=True) for k, (x, z, h) in enumerate(q["trees"])]
    glbs = sorted({b[1] for b in q["buildings"]} | {e[1] for e in q["extras"]} | {b[0] for b in q["bays"]} | {s[0] for s in q["signs"]})
    used = ["block", "paint", "spawn"] + ["lamp"] * bool(q["lamps"])
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in used]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    holds = [sum(b[0].startswith(p) for b in q["buildings"]) for p in ("Shop", "Home", "Carriage")] + [sum(b[0] in BIG_ONES for b in q["buildings"])]
    garages = sum(b[0].startswith("Garage") for b in q["buildings"])
    holds += [garages] if garages else []
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s Street, Oxgate, %s to %s"' % ((STREETS_Z[at[1]][0],) + STREETS_X[at[0]]), 'ground_color = %s' % M.GRASS,
          'more = ' + json.dumps({"scatter": trees, "street_things": q["things"], "street_mix": False}),
          'metadata/_about = "A square of Oxgate\'s downtown (docs/towns/oxgate.md). Written by tools/make_oxgate_downtown.py: do not edit by hand."',
          *(['metadata/next_door = %s' % NEXT_DOOR] if at in BIG or at in PORCH else []),
          *(['metadata/paintings = "given"'] if at in GIVEN else []),
          'metadata/holds = %s' % holds, 'metadata/alley = %s' % json.dumps(q["alley"] or []), *(['metadata/gates = %s' % json.dumps([before(e, 3.6) + before(e, -4.0) for e in q["extras"] if e[0].startswith("Gate")])] if q["gates"] else []), *(['metadata/drives = %s' % json.dumps(q["drives"])] if q["drives"] else []), '', '[node name="Paint" type="Node3D" parent="."]', '']
    for n, x0, z0, x1, z1, c in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, M.put("s", (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % c, '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for n, g, x, z, f, meta in q["buildings"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), M.put(f, x, z)] + ['metadata/%s = %s' % (k, say(v)) for k, v in meta.items()] + ['']
    for n, g, x, z, f in q["extras"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(f, x, z), 'metadata/pad = false', '']
    for k, (g, f) in enumerate(q["signs"]):
        o += ['[node name="Signs%d" parent="Buildings" instance=ExtResource("%s")]' % (k + 1, g), M.put(f, 0, LOT if f == "s" else -LOT), 'metadata/pad = false', '']
    if q["bays"]:
        o += ['[node name="Bays" type="Node3D" parent="."]', '']
    for k, (g, x, z) in enumerate(q["bays"]):
        o += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (k + 1, g), M.put("s", x, z), 'metadata/pad = false', '']
    if q["lamps"]:
        o += ['[node name="Lamps" type="Node3D" parent="."]', '']
    for k, (x, z, turn) in enumerate(q["lamps"]):
        o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), M.put({0: "s", 180: "n", 90: "e", -90: "w"}[turn], x, z), 'script = ExtResource("lamp")', '']
    o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for k, (x, z, f, c) in enumerate(q["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), M.put(f, x, z, 0.3), 'script = ExtResource("spawn")', *(['thing = "%s"' % c] if isinstance(c, str) else ['thing = "%s"' % M.CARS[c % 3], 'use_color = true', 'color = %s' % M.COLOURS[c % 6]]), '']
    for n, thing, x, z, f, y, _ in q["props"]:
        o += ['[node name="%s" type="Node3D" parent="Vehicles"]' % n, M.put(f, x, z, y), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    text = oxgate_painted.dress(nm, "\n".join(o))
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)
    was, now = oxgate_painted.cost(oxgate_painted.kit_of(b[1]) for b in oxgate_painted.buildings("\n".join(o))), oxgate_painted.cost(b[1] for b in oxgate_painted.buildings(text))
    return was, now


def box(g, x, z, f):
    """A model's outline on the ground where it stands: (x0, z0, x1, z1)."""
    lo, hi = oxgate_painted.model(g)["box"]
    if not isinstance(f, str):
        c, n = math.cos(math.radians(f)), math.sin(math.radians(f))
        spots = [(x + c * a + n * b, z - n * a + c * b) for a in (lo[0], hi[0]) for b in (lo[2], hi[2])]
        return min(p[0] for p in spots), min(p[1] for p in spots), max(p[0] for p in spots), max(p[1] for p in spots)
    a, b = {"s": ((lo[0], hi[0]), (lo[2], hi[2])), "n": ((-hi[0], -lo[0]), (-hi[2], -lo[2])), "e": ((lo[2], hi[2]), (-hi[0], -lo[0])), "w": ((-hi[2], -lo[2]), (lo[0], hi[0]))}[f]
    return x + a[0], z + b[0], x + a[1], z + b[1]


def twins():
    """Houses next door to or straight across from one that wears the same painting, as the scenes are on disk; and how many pairs were looked at."""
    homes, out = [], []
    for nm, at in SQUARES.items():
        for path, g, t, _ in oxgate_painted.buildings(oxgate_painted.read(nm)):
            if path.startswith("Buildings/Home"):
                homes.append((at[0] * 100 + t[9], at[1] * 100 + t[11], t[8] > 0, g, "%s %s" % (nm, path[10:])))
    homes.sort()
    for i, a in enumerate(homes):
        for b in homes[i + 1:]:
            dx, dz = b[0] - a[0], b[1] - a[1]
            faces = a[2] != b[2] and (dz > 0) == a[2] and abs(dz) < 55 and dx < 5
            if faces or (a[2] == b[2] and dx < NEXT_DOOR and abs(dz) < 6):
                out.append((a[4], b[4], a[3], a[3] if BREAK == "next" and not out else b[3]))
    return [p[:3] for p in out if p[2] == p[3]], len(out)


def check():
    bad, sums = [], {}
    hit = lambda a, b, by=.05: min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by

    def ok(name, good, note):
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    on_map = {(str(c["block"])[5:], tuple(c["at"])) for c in region["cells"] if str(c.get("block", "")).startswith(tuple("base:" + o for o in OURS))}
    ours = {(n, a) for n, a in SQUARES.items()} - ({("oxgate_court_79_81", (-79, 81))} if BREAK == "cell" else set())
    print("the map")
    ok("these squares and the map's are the same", on_map == ours, "%d" % len(ours) if on_map == ours else "%s: run tools/make_region.py" % sorted(n for n, _ in on_map ^ ours))
    wide = [c["at"] for c in region["cells"] if isinstance(c, dict) and "at" in c and tuple(c["at"]) in SQUARES.values() and str(c.get("block"))[5:] not in SQUARES]
    ok("nobody else's block on one of them", not wide, "%s" % (wide or "none"))
    made, seen = [], {}
    for nm, at in SQUARES.items():
        q = square(nm)
        print("%s %s" % (nm, at))
        solid = [(b[0], box(b[1], b[2], b[3], b[4])) for b in q["buildings"]] + [(e[0], box(e[1], e[2], e[3], e[4])) for e in q["extras"]]
        if at in SIDE:                                      # (a shop's cornice hangs over its neighbour's wall and the pavement: its own lot counts)
            lots = {"Shop%d" % a["no"]: (a["x0"], min(s * LOT, s * (LOT - a["deep"])), a["x1"], max(s * LOT, s * (LOT - a["deep"]))) for side, s in (("n", -1), ("s", 1)) for a in shops(at, side)}
            solid = [(n, lots.get(n, b)) for n, b in solid]
        parked = [("a car", (x - (1.0 if f in "ns" else 2.3), z - (2.3 if f in "ns" else 1.0), x + (1.0 if f in "ns" else 2.3), z + (2.3 if f in "ns" else 1.0))) for x, z, f, _ in q["cars"]]
        trunks = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in q["trees"]]
        posts = [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in q["lamps"]] + [(t[0][5:], (t[1] - .5, t[2] - .5, t[1] + .5, t[2] + .5)) for t in q["things"]]
        all_ = solid + parked + trunks + posts
        into = [(a[0], b[0]) for i, a in enumerate(all_) for b in all_[i + 1:] if hit(a[1], b[1])]
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        over = [n for n, b in solid if (b[0] < -LOT - .3 or b[2] > LOT + .3 or b[1] < -LOT - .3 or b[3] > LOT + .3)]
        ok("all of it inside its lot lines", not over, "%s" % (over[:4] or "39 m"))
        lanes = [p[1:5] for p in q["paint"] if p[0].startswith(("Alley", "Mouth", "Turn", "LotIn", "LotOut", "DriveMail"))]
        shut = sorted({n for n, b in all_ for r in lanes if hit(b, r)})
        ok("the alley and the ways in are clear", not shut and (lanes or at == PARK or at in LAWNS), "%d pieces" % len(lanes) if not shut else "%s" % shut[:4])
        walks = [p for p in q["paint"] if p[0].startswith(("Path", "Back", "Passage", "FromCourt", "Long", "ToSeventh", "ToPoplar", "Short", "ToCollege", "Walk"))]
        in_way = sorted({(n, p[0]) for n, b in all_ for p in walks if hit(b, p[1:5]) and not (n[:4] == "Home" or n in BIG_ONES + ("Bandstand",) or n[:4] == "Gate")})
        ok("the paths are clear", not in_way, "%d of them" % len(walks) if not in_way else "%s" % in_way[:4])
        if at == PARK:                                      # shut all the way round but for its gates, and every walk that reaches the street goes through one
            posts = [p for ab in q["gates"] for p in ab] + [(e[2] + (d if e[4] in "ns" else 0), e[3] + (d if e[4] in "ew" else 0)) for e in q["extras"] if e[0].startswith("Gate") for d in (-PIECE / 2, PIECE / 2)]
            off = max([min(math.dist(a, b) for k, b in enumerate(posts) if k != i) for i, a in enumerate(posts)] + [abs(math.dist(a, b) - PIECE) for a, b in q["gates"]])
            gates = [box(*e[1:]) for e in q["extras"] if e[0].startswith("Gate")]
            out = [p for p in walks if max(abs(v) for v in p[1:5]) >= LOT]
            def through(p, g):                              # the walk's end at the street lies inside this gate's opening
                a = 0 if (g[2] - g[0]) > (g[3] - g[1]) else 1       # along x or along z
                lo, hi, far = p[1 + a], p[3 + a], (g[1 - a] + g[3 - a]) / 2
                return g[a] + .25 < lo and hi < g[a + 2] - .25 and (p[4 - a] >= LOT if far > 0 else p[2 - a] <= -LOT)
            shut = [p[0] for p in out if not any(through(p, g) for g in gates)]
            ok("the park's fence has no gap but its gates", off < .02 and not shut and len(out) == len(gates), "%d pieces, %d gates, the widest gap %.3f m" % (len(q["gates"]), len(gates), off) if not shut else "walks with no gate: %s" % shut)
        near = [(n, w) for n, x, s in q["doors"] for w, b in trunks + posts if b[1] * s > LOT - 6 and b[0] - 1.0 < x < b[2] + 1.0]
        ok("nothing stands before a door", not near, "%d doors" % len(q["doors"]) if not near else "%s" % near[:4])
        ok("at most %d parked cars" % CARS_MOST, len(q["cars"]) <= CARS_MOST, "%d" % len(q["cars"]))
        names = [p[0] for p in q["paint"]]
        ok("at most 40 painted rectangles, all named apart", len(names) <= 40 and len(set(names)) == len(names), "%d" % len(names))
        if at in BIG:
            plan, lost = drawn(at), []
            here = {b[0]: b for b in q["buildings"] if b[0].startswith("Home") or b[0] == "Church"}
            if BREAK == "lot" and at == (-72, 82):
                here.pop("Home5")
            for side in "ns":
                mine = sorted(b[2] for b in here.values() if b[4] == side)
                if len(mine) != len(plan[side]) or any(abs(a - b[0]) > (9.75 if at == (-72, 81) and side == "n" else 3.0) for a, b in zip(mine, plan[side])):
                    lost.append(side)
            rent = sum(b[5].get("homes", 1) > 1 for b in here.values())
            ok("the drawing's houses, on their lots", not lost and rent == sum(u == "rental" for v in plan.values() for _, u in v), "%d, %d of them rentals" % (len(here), rent) if not lost else "not on side %s" % lost)
            ok("a carriage house behind each house", sum(b[0].startswith("Carriage") for b in q["buildings"]) == sum(n.startswith("Home") for n in here), "%d" % sum(n.startswith("Home") for n in here))
            z = [round(abs(b[3]), 1) for b in here.values()]
            row = [[T[0] for T in BIG[at][s] if T] for s in "ns"]
            ok("no two sides alike, no row in line", row[0] != row[1] and len(set(z)) >= 5, "%s and %s" % ("".join(row[0]), "".join(row[1])))
            for n, _, x, z, f, _, kind in q["props"]:       # the couch is on the porch's boards, against nothing
                k = 1 if f == "s" else -1
                b = next(b for b in here.values() if b[0] == "Home" + n[5:])
                lx, lz = (x - b[2]) * k, (z - b[3]) * k
                on = [t for t in oxgate_painted.model(b[1])["solid"] if min(p[0] for p in t) < lx + .94 and max(p[0] for p in t) > lx - .94 and min(p[2] for p in t) < lz + .43 and max(p[2] for p in t) > lz - .43 and max(p[1] for p in t) > .95 and min(p[1] for p in t) < 1.8]
                ok("%s stands free on the porch" % n, not on, "%d solid faces in its place" % len(on))
        if at in PORCH:
            plan, here = drawn(at), {sd: sorted(b[2] for b in q["buildings"] if b[0].startswith("Home") and b[4] == sd) for sd in "ns"}
            off = [(sd, a) for sd in "ns" for a, b in zip(here[sd], plan[sd]) if abs(a - b[0]) > 1.0]
            ok("the drawing's houses, on their lots", not off and all(len(here[sd]) == len(plan[sd]) == 6 for sd in "ns"), "12" if not off else "%s" % off)
            want = [Q.D.centroid(b["poly"]) for b in Q._layout_plain()["buildings"] if b["use"] == "carriage"]
            want = {(round(x - at[0] * 100, 1), z > at[1] * 100) for x, z in want if abs(x - at[0] * 100) < 50 and abs(z - at[1] * 100) < 50}
            mine = [(b[2], b[3] > 0) for b in q["buildings"] if b[0].startswith("Garage")][BREAK == "garage" and at == (-72, 86):]
            lost = [w for w in want if not any(abs(w[0] - m[0]) < 1.6 and w[1] == m[1] for m in mine)]
            ok("a garage where the drawing has one", not lost and len(mine) == len(want), "%d" % len(mine) if not lost else "none at %s" % lost)
            z = {round(abs(b[3]), 1) for b in q["buildings"] if b[0].startswith("Home")}
            ok("no two sides alike, no row in line", [r[0][0] for r in PORCH[at]["n"]] != [r[0][0] for r in PORCH[at]["s"]] and len(z) >= 6, "%d depths" % len(z))
        if at[1] < 80:                                      # the lot sheet keeps the drawing's number of shops, and its public buildings and parking
            want = {"n": 0, "s": 0, "civic": 0, "parking": 0}
            for b in D.layout()["buildings"] + D.layout()["lots"]:
                x, z = D.centroid(b["poly"])
                if abs(x - at[0] * 100) < 50 and abs(z - at[1] * 100) < 50:
                    want[("n" if z < at[1] * 100 else "s") if b["use"] == "shops" else b["use"]] += 1
            have = {"n": len(shops(at, "n")) if at in SIDE else 0, "s": len(shops(at, "s")) if at in SIDE else 0, "civic": int(at in LAWNS), "parking": 2 * (at in LOTS)}
            ok("as many of each thing as the drawing has", have == want, "%s" % have if have == want else "%s, and the drawing %s" % (have, want))
            if any(b[0] == "PostOffice" for b in q["buildings"]):
                dock = next(p for p in q["paint"] if p[0] == "DriveDock")
                line = (q["drives"] or [[[0, 0]]])[0]
                bent = max((abs((math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])) + 180) % 360 - 180) for a, b, c in zip(line, line[1:], line[2:])), default=0)
                there = abs(line[0][1]) > KERB and dock[1] < line[-1][0] < dock[3] and dock[2] < line[-1][1] < dock[4] and len(q["drives"]) == 2
                ok("the mail trucks' way in is one drive", there and abs(line[-1][0] - line[0][0]) > 8 and bent < 20, "%d places, street to dock, no bend of more than %.0f degrees at once" % (len(line), bent))
        if at in SIDE:
            for side in "ns":
                r = shops(at, side)
                want = 78.0 if (at, side) != ((-80, 82), "n") else 50.0
                ok("row %s wall to wall, with its passages" % side, abs(r[-1]["x1"] - LOT) < .51 and abs(sum(a["x1"] - a["x0"] for a in r) + sum(g for g in ROWS[(at, side)] if not isinstance(g, tuple)) - want) < .51, "%d shops to x %.1f" % (len(r), r[-1]["x1"]))
                twin = [b["name"] for a, b in zip(r, r[1:]) if a["model"] == b["model"]]
                ok("row %s: no two alike side by side" % side, not twin, "%d fronts" % len({a["model"] for a in r}) if not twin else "%s" % twin)
                for a in r:
                    if a["trade"] != "empty":
                        seen.setdefault(a["name"], []).append(nm)
        gone = sorted({b[1] for b in q["buildings"]} | {e[1] for e in q["extras"]} | {b[0] for b in q["bays"]} | {s[0] for s in q["signs"]})
        gone = [g for g in gone if not oxgate_painted.has(g)]
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        if not gone:
            made.append((nm, q))
    print("all of them")
    plan = M.plan()
    mains = {f["name"] for f in plan[1]} | {f["name"] for f in plan[0].back_rows()[0]}
    again = sorted(n for n, w in seen.items() if len(w) > 1 or n in mains)
    ok("no shop's name used twice, or on Main", not again, "%d names" % len(seen) if not again else "%s" % again)
    if not bad and not BREAK:
        for piece, key in (("big houses", "oxgate_big"), ("porch houses", "oxgate_porch"), ("Court Street", "oxgate_court"), ("city hall", "oxgate_hall")):
            cost = [write(nm, q) for nm, q in made if nm.startswith(key)]
            mine = [q for nm, q in made if nm.startswith(key)]
            b = [b for q in mine for b in q["buildings"]]
            spaces = sum({"kit_bay_rows": 24, "kit_bay_row_single_12": 12}[y[0]] for q in mine for y in q["bays"])
            print("%s: %d squares, %d buildings (%d houses, %d shops), %d homes in the houses, %d marked spaces; %d triangles in %d surfaces as first made, %d in %d painted" % (
                piece, len(mine), len(b), sum(x[0].startswith("Home") for x in b), sum(x[0].startswith("Shop") for x in b), sum(x[5].get("homes", 0) for x in b), spaces,
                sum(c[0][0] for c in cost), sum(c[0][1] for c in cost), sum(c[1][0] for c in cost), sum(c[1][1] for c in cost)))
        for n, why in oxgate_painted.LEFT.items():
            print("  not painted: %s, %s" % (n, why))
    if not bad:                                             # as the scenes are on disk: every painting's windows light at night, near and far
        placed = {g for nm in SQUARES for _, g in [(0, b[1]) for b in oxgate_painted.buildings(oxgate_painted.read(nm))] if "_painted" in g and not any(d in g for d in NO_WINDOWS)}
        listed = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
        if BREAK == "dark":
            listed.pop("kit_victorian_frame_painted_far")
        dark = sorted(g for p in placed for g in (p, p + "_far") if not listed.get(g, {}).get("lit", {}).get("windows"))
        ok("every painting's windows are listed", not dark, "%d paintings, near and far" % len(placed) if not dark else "%s: run tools/make_painted_json.py --add" % dark)
        same, pairs = twins()
        ok("no house wears its neighbour's painting", not same and pairs, "%d pairs next door or straight across" % pairs if not same else "%s" % same[:4])
    print("OXGATE_DOWNTOWN: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
