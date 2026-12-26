#!/usr/bin/env python3
"""Oxgate's river flats, a block at a time, as Godot scenes: the first is the block between First and Second
Streets south of Kiln Street (docs/towns/oxgate.md, detail drawing 3; walaby, 2026-12-14: "Yes, one flats block").

    python tools/make_oxgate_flats.py      writes mods/base/blocks/oxgate_flats_kiln_1.tscn

The houses are the kit's (art/kit_shotgun_house.py, kit_gable_cottage.py; a corner tavern, garages and sheds), one
on each lot, the same kind on the same lot as the drawing has it (tools/plan_oxgate_flats.py decides shotgun,
cottage or empty lot from the lot's place). The game draws the four streets, their pavements and lamps round the
block itself; the block holds what is inside the pavement: lots 78 m across, because the game's street between
two blocks is 22 m from lot to lot (a 14 m roadway and two 4 m pavements), and the drawing is drawn to that
(Windows 303). So a row is eight lots of 9.75 m. Do not edit the scene by hand: change this and run it.
"""
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
import plan_oxgate_downtown as D                            # noqa: E402  (the lot's own choice of house: rng)
import plan_oxgate_flats as F                               # noqa: E402  (which corners hold a tavern, a store or a church)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
LOT = 39.0                  # the lot's edge from the block's middle (core/square.gd LOT; the kerb is at 43)
LOTS = 8
SETBACK = 5.0               # the porch's front, back from the lot's edge (the drawing's SETBACK)
ALLEY = 6.2                 # the alley down the middle, east to west
# A kit model: (its file, half its depth from its middle to its front, how tall its far stand-in is).
SHOTGUN = ("kit_shotgun_house", 8.15, 6.7)
COTTAGE = ("kit_gable_cottage", 7.7, 8.6)
STEPS = {"kit_shotgun_house": 0.95, "kit_gable_cottage": 1.60}      # how far east of a house's middle its front steps are (the kit's DOOR_X)
WALK, APRON = (1.2, "Color(0.72, 0.7, 0.66, 1)"), (3.2, 1.6)         # a front walk's width and its concrete; a garage apron, across and deep
GROCERY = ("kit_grocery", 15.0, 7.2)           # the flats' grocery (item 517): 34 by 30 m, its canopy's front 15 m from its middle
LAUNDROMAT = ("kit_laundromat_front", 7.1, 6.0)  # the laundromat on its east end, 6 by 14.2 m, its west wall against the grocery's
SHOP_BACK = 4.0             # the drawing's: the two shop fronts 4 m back from the pavement, a concrete forecourt between
ASPHALT = "Color(0.24, 0.24, 0.25, 1)"
SCHOOL = ("kit_school_small", 18.5, 14.8)   # the flats' school (item 517): 54 by 37 m, its street door at the front's middle, its yard door behind
SCHOOL_BACK = 10.0          # the drawing's: its front 10 m back from Lime Street's pavement
YARD = (44.0, 18.0, 13.0)
SHELTER = ("kit_park_shelter", 4.4, 5.5)    # a park's shelter house (item 517): 12 by 8 m, open on all sides
# The flats' park and ballfield (Flint Street at Water Street): home plate in the south-west corner, by the two streets'
# corner, the field playing north-east, so its diamond's square lies square to the block. The infield: a dirt square
# (the base paths 27.4 m, with a margin), its grass inside, the mound in the middle; the shelter house in the far corner,
# 80 m from home, past the outfield, with a path from Flint Street.
HOME = (-34.0, 34.0)
DIAMOND = 30.0              # the dirt square's side, from home plate's corner
INFIELD_GRASS = 23.0
MOUND = 5.0
DIRT, GRASS_IN = "Color(0.55, 0.43, 0.31, 1)", "Color(0.4, 0.49, 0.28, 1)"
SHELTER_AT = (25.0, -26.0)
# The small park south of Bottom Road (Soda Street at Water Street): a square with the bandstand in its middle, where the
# glassworks' band plays on a Sunday, and a path in from each of the four pavements to its stone drum.
BANDSTAND = ("kit_bandstand", 4.6, 8.3)     # 8 m across its octagon, the drum 4.6 m from its middle to its steps' foot
PATH = 2.5
# Their trees and benches (walaby, 2026-12-15: parks with no trees look wrong): oaks and poplars scattered by the game
# (a block's "scatter", core/city.gd) clear of what is used, benches as the old city's park has them ("entities").
TREES = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"],
         "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [7.0, 10.0]}
OUTFIELD = 62.0             # no tree this near home plate: the outfield, and a long fly ball's landing


def greenery(name):
    """The block's trees and benches: (scatter, entities), or ([], []) for a block of houses."""
    b = BLOCKS[name]
    kind = F.WHOLE.get((b["col"], b["north"]))
    sc, ent = [], []
    def trees(count, area, seed, clear):
        sc.append(dict(TREES, kind="tree", count=count, area=area, gap=7.0, seed=seed, clear=clear))
    if kind == "park" and b["north"] == 9050:               # the ballfield: trees past the outfield, round the shelter; benches behind home
        sx, sz = SHELTER_AT
        trees(12, [-36.0, -36.0, 36.0, 36.0], 1, [[HOME[0], HOME[1], OUTFIELD], [sx - 8, sz - 6, sx + 8, sz + 6], [sx - 2, -LOT, sx + 2, sz]])
        # benches in foul ground, outside the first-base line (z past home's) and the third-base line (x short of it)
        ent += [{"id": "base:bench", "pos": [HOME[0] + d, 0.45, HOME[1] + 2.5]} for d in (10.0, 20.0)]
        ent += [{"id": "base:bench", "pos": [HOME[0] - 2.5, 0.45, HOME[1] - d], "yaw": 90} for d in (10.0, 20.0)]
    elif kind == "park":                                     # the bandstand square: trees in its four quarters, benches along its paths
        trees(16, [-36.0, -36.0, 36.0, 36.0], 2, [[-37.0, -PATH, 37.0, PATH], [-PATH, -37.0, PATH, 37.0], [0.0, 0.0, 11.0]])
        for d in (14.0, 26.0):
            ent += [{"id": "base:bench", "pos": [-d, 0.45, PATH + 0.9]}, {"id": "base:bench", "pos": [d, 0.45, -PATH - 0.9]},
                    {"id": "base:bench", "pos": [PATH + 0.9, 0.45, d], "yaw": 90}, {"id": "base:bench", "pos": [-PATH - 0.9, 0.45, -d], "yaw": 90}]
    elif kind == "school":                                   # the front lawn either side of the walk, and the yard's far edge
        front = LOT - SCHOOL_BACK
        trees(6, [-36.0, -38.0, 36.0, -front - 3.0], 3, [[-4.0, -LOT, 4.0, -front]])
        trees(5, [-36.0, YARD[2] + YARD[1] + 2.0, 36.0, 37.0], 4, [])
    return sc, ent   # the blacktop behind it: across, deep, and how far south of the block's middle it begins
CHURCH_WALK = 2.4           # a church's walk, from its stone steps (2.55 m, on its middle line) to the pavement; its notice board stands 3.1 m aside (item 546)
TAVERN = ("kit_corner_tavern", 5.7, 10.5)
GARAGE = ("kit_garage", 3.65, 4.8)
# A back yard behind a house (item 553, point 3: "mostly roofs and green"; Gemini's kit_backyard_a to _c, 9 by 6 m, the house
# side to -Z): its house side against the house's back wall, in the 6.3 to 7.2 m before the garage or shed. Ground clutter,
# not a building: no level pad, no box in the far view (metadata pad = false). One in four houses has none.
YARDS = [("kit_backyard_a", 3.0, 0.0), ("kit_backyard_b", 3.0, 0.0), ("kit_backyard_c", 3.0, 0.0)]
YARDS_UPTO = 24              # the blocks that have yards: the first this many of ORDER (one first, to look at; then the rest, a batch at a time)
DEPTH = {"kit_shotgun_house": 17.3, "kit_gable_cottage": 15.4}     # each house's whole depth, porch to back wall (as check() has them)    # the blocks that have them: one first, to look at, then the rest
SHED = ("kit_shed", 2.35, 3.7)
# One block: the drawing's column (1: First to Second) and the street on its north side (z, metres), and its square.
# Every block of the flats that is houses only, in the order they are to be built (walaby, 2026-12-14: "Yes, keep
# going"): (the drawing's column, the street on its north side). BUILT says how many of them stand on the map.
# To build the next block, add one to BUILT and run this script: nothing else changes. Each has been run through
# this script's check and the drawing's ahead of time (Windows 307). Not in the list, because they need a model or a
# design not made yet: the two parks (0, 9050) and (0, 9650), the school (0, 9150), the grocery's block (1, 9450),
# and everything east of Second Street, where the railroad cuts the lots.
STREETS = {8750: "Viaduct Street", 8850: "Kiln Street", 8950: "Sand Street", 9050: "Flint Street", 9150: "Lime Street",
           9250: "Ash Street", 9350: "Cullet Street", 9450: "Bottle Street", 9550: "Bottom Road", 9650: "Soda Street",
           9750: "Potash Street", 9850: "Furnace Street"}
ORDER = [(1, 8850), (0, 8850),                              # Kiln Street: Windows 302 and 305
         (0, 8750), (1, 8750), (0, 8950), (1, 8950),        # round them: Viaduct Street, Sand Street
         (1, 9050), (1, 9150), (0, 9250), (1, 9250), (0, 9350), (1, 9350), (0, 9450),   # south to Bottom Road
         (0, 9550), (1, 9550), (1, 9650), (0, 9750), (1, 9750), (0, 9850), (1, 9850),   # south of Bottom Road
         (1, 9450),                                         # the grocery's block (item 517): houses north, the grocery on Bottom Road
         (0, 9150),                                         # the school's (item 517): the whole block, no alley
         (0, 9050),                                         # the flats' park and ballfield (item 517)
         (0, 9650)]                                         # the small park south of Bottom Road, its bandstand (item 517)
BUILT = 24


def block_name(col, north):
    return "oxgate_flats_%s_%d" % (STREETS[north].split()[0].lower(), col)


BLOCKS = {block_name(c, n): {"col": c, "north": n, "square": [-80 + c, n // 100 + 1],
                             "title": "%s%s, the flats, Oxgate" % (STREETS[n], " at Water Street" if c == 0 else "")}
          for c, n in ORDER[:BUILT]}
CHURCH = ("kit_country_church", 10.7, 21.0)

FACE_S = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)"       # the kit's models face +Z, south
FACE_N = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, 0, %s)"     # turned to face north


def lots(col, north, side):
    """The eight lots of one row, west to east: 'shotgun', 'cottage' or 'empty', as the drawing chooses."""
    out = []
    for k in range(LOTS):
        h = D.rng(col, north, ord(side), k)
        out.append("empty" if h % 9 == 0 else ("cottage" if h % 4 == 1 else "shotgun"))
    return out


def plan(name):
    """Everything that stands in the block: [(node, model, x, z, faces, pad, height)], and its empty lots."""
    b = BLOCKS[name]
    pieces, empty = [], []
    if F.WHOLE.get((b["col"], b["north"])) == "school":     # the whole block: the school facing Lime Street, its yard behind
        return [("School", SCHOOL, 0.0, -(LOT - SCHOOL_BACK - SCHOOL[1]), FACE_N, "school", True)], []
    if F.WHOLE.get((b["col"], b["north"])) == "park" and b["north"] == 9050:    # the park and ballfield
        return [("Shelter", SHELTER, SHELTER_AT[0], SHELTER_AT[1], FACE_N, "shelter", False)], []
    if F.WHOLE.get((b["col"], b["north"])) == "park":       # the small park: the bandstand, its steps to Soda Street
        return [("Bandstand", BANDSTAND, 0.0, 0.0, FACE_N, "bandstand", False)], []
    w = 2 * LOT / LOTS
    for side, sgn in (("N", -1), ("S", 1)):                 # the north row fronts Kiln Street, the south row Sand Street
        row = lots(b["col"], b["north"], side)
        face = FACE_N if sgn < 0 else FACE_S
        start = 0
        if (b["col"], b["north"], side) == F.GROCERY:      # the drawing's grocery, a laundromat on its east end; its car park east of them
            front = LOT - SHOP_BACK
            pieces.append(("Grocery", GROCERY, -20.0, sgn * (front - GROCERY[1]), face, "grocery", True))
            pieces.append(("Laundromat", LAUNDROMAT, 0.0, sgn * (front - LAUNDROMAT[1]), face, "laundromat", True))
            continue
        corner = F.CORNERS.get((b["col"], b["north"], side))    # the drawing's corner buildings, at the row's west end, on two lots
        if corner in ("tavern", "store"):                   # the kit's brick corner building, to the lot's edge
            pieces.append(("Tavern" if corner == "tavern" else "Store", TAVERN, -LOT + 6.9, sgn * (LOT - TAVERN[1] - 0.3), face, corner, True))
            start = 2
        elif corner == "church":                            # the kit's church, back from the pavement like the houses
            pieces.append(("Church", CHURCH, -LOT + w, sgn * (LOT - SETBACK - CHURCH[1]), face, "church", True))
            start = 2
        for k in range(start, LOTS):
            x = -LOT + (k + 0.5) * w
            if row[k] == "empty":
                empty.append((side, k, x))
                continue
            model = COTTAGE if row[k] == "cottage" else SHOTGUN
            pieces.append(("House%s%d" % (side, k + 1), model, x, sgn * (LOT - SETBACK - model[1]), face, "house_%s%d" % (side.lower(), k + 1), True))
            h = D.rng(b["col"], b["north"], k, ord(side), 5)
            back = GARAGE if h % 3 == 0 else (SHED if h % 3 == 1 else None)     # a garage or a shed on the alley, or neither
            if back:
                bface = FACE_S if sgn < 0 else FACE_N       # its door to the alley
                pieces.append(("%s%s%d" % ("Garage" if back is GARAGE else "Shed", side, k + 1), back, x + 1.6,
                               sgn * (ALLEY / 2 + 1.0 + back[1]), bface, "back_%s%d" % (side.lower(), k + 1), False))
            # The yard: its house side against the house's back wall (the house's whole depth back from its front), and only
            # where it clears the garage or shed behind (a shotgun house with a garage leaves 5.3 m, less than a yard's 6).
            pick = D.rng(b["col"], b["north"], k, ord(side), 7) % 4
            house_back = LOT - SETBACK - DEPTH[model[0]]
            beyond = ALLEY / 2 + 1.0 + 2 * back[1] if back else ALLEY / 2
            if (b["col"], b["north"]) in ORDER[:YARDS_UPTO] and pick < len(YARDS) and house_back - 2 * YARDS[pick][1] >= beyond:
                yard = YARDS[pick]     # its house side to the house: as it stands in the north row, turned in the south
                pieces.append(("Yard%s%d" % (side, k + 1), yard, x, sgn * (house_back - yard[1]), FACE_S if sgn < 0 else FACE_N, False, False))
    return pieces, empty


def paving(name):
    """The concrete on the ground (walaby, 2026-12-14: "concrete or paving stones between the steps and the sidewalks and
    the alley and the garages"): a walk from each house's front steps to the pavement, an apron from each garage's
    door to the alley. [(node, x, z, across, along)], each a rectangle square to the block."""
    out = []
    for node, model, x, z, face, pad, walk in plan(name)[0]:
        sgn = 1 if z > 0 else -1
        if model[0] in STEPS:                               # from the porch's front to the lot's edge, where the pavement begins
            door = STEPS[model[0]] * (1 if face is FACE_S else -1)
            front = LOT - SETBACK
            out.append(("Walk" + node[5:], x + door, sgn * (front + LOT) / 2, WALK[0], LOT - front))
        elif model is CHURCH:                               # the church's front is at the houses' line too: its walk the same length
            front = LOT - SETBACK
            out.append(("WalkChurch", x, sgn * (front + LOT) / 2, CHURCH_WALK, LOT - front))
        elif model is GARAGE:                               # from the garage's door to the alley's edge, and a little onto it
            edge = ALLEY / 2 + 1.0
            out.append(("Apron" + node[6:], x, sgn * (edge + ALLEY / 2 - 0.6) / 2, APRON[0], edge - ALLEY / 2 + 0.6))
        elif model is SCHOOL:                               # a walk from Lime Street to its door, the yard, and a path from its yard door to it
            front = LOT - SCHOOL_BACK                      # its front, north of the middle
            south = 2 * SCHOOL[1] - front                   # its yard door's wall, south of the middle
            out.append(("SchoolWalk", x, -(front + LOT) / 2, 3.0, SCHOOL_BACK))
            out.append(("Yard", 0.0, YARD[2] + YARD[1] / 2, YARD[0], YARD[1], ASPHALT))
            out.append(("YardPath", x, (south + YARD[2]) / 2, 3.0, YARD[2] - south))
        elif model is SHELTER:                              # a path from Flint Street to it, and the ballfield's infield
            north = -z + 4.0                                # how far north of the middle the shelter's pad ends (it is 8 m deep)
            out.append(("ShelterPath", x, -(LOT + north) / 2, 2.0, LOT - north))
            mid = (HOME[0] + DIAMOND / 2, HOME[1] - DIAMOND / 2)
            out.append(("Infield", mid[0], mid[1], DIAMOND, DIAMOND, DIRT))
            out.append(("InfieldGrass", mid[0], mid[1], INFIELD_GRASS, INFIELD_GRASS, GRASS_IN))
            out.append(("Mound", mid[0], mid[1], MOUND, MOUND, DIRT))
        elif model is BANDSTAND:                            # a path from each pavement to the drum
            for nm, px, pz, ax, al in (("PathN", 0.0, -(LOT + BANDSTAND[1]) / 2, PATH, LOT - BANDSTAND[1]),
                                       ("PathS", 0.0, (LOT + BANDSTAND[1]) / 2, PATH, LOT - BANDSTAND[1]),
                                       ("PathW", -(LOT + BANDSTAND[1]) / 2, 0.0, LOT - BANDSTAND[1], PATH),
                                       ("PathE", (LOT + BANDSTAND[1]) / 2, 0.0, LOT - BANDSTAND[1], PATH)):
                out.append((nm, px, pz, ax, al))
        elif model is GROCERY:                              # the forecourt along both shop fronts, and the grocery's car park east of them
            out.append(("Forecourt", -17.0, sgn * (LOT - SHOP_BACK / 2), 40.0, SHOP_BACK))
            out.append(("CarPark", 23.0, sgn * (LOT + ALLEY / 2) / 2, 32.0, LOT - ALLEY / 2, ASPHALT))
    return out


def write(name):
    b = BLOCKS[name]
    pieces, empty = plan(name)
    scatter, entities = greenery(name)
    extra = {k: v for k, v in (("scatter", scatter), ("entities", entities)) if v}
    more = ['more = ' + json.dumps(extra)] if extra else []
    models = sorted(set(p[1][0] for p in pieces))
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m) for m in models]
    out += ['', '[node name="%s" type="Node3D"]' % name, 'script = ExtResource("block")', 'title = "%s"' % b["title"],
            'ground_color = Color(0.36, 0.4, 0.26, 1)', 'street_fill = 0.3',
            ] + more + [
            'metadata/_about = "One block of Oxgate\'s river flats (docs/towns/oxgate.md, detail drawing 3): kit shotgun houses and cottages on '
            'eight 9.75 m lots a row, porches to the street, an alley down the middle with garages and sheds on it, a corner tavern. '
            'Written by tools/make_oxgate_flats.py: do not edit by hand."', '',
            ]
    if not F.WHOLE.get((b["col"], b["north"])):           # a whole block (the school's) has no alley
        out += ['[node name="Alley" type="Node3D" parent="."]', 'script = ExtResource("paint")',
                'size = Vector2(%s, %s)' % (2 * LOT, ALLEY), 'color = Color(0.5, 0.47, 0.4, 1)', '']
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for node, model, x, z, face, pad, walk in pieces:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, model[0]),
                'transform = ' + face % (round(x, 2), round(z, 2))]
        out += ['metadata/pad = false'] if pad is False else ['metadata/pad = "%s"' % pad, 'metadata/height = %s' % model[2]]
        if walk:
            out.append('metadata/walk_in = true')
        out.append('')
    out += ['[node name="Paving" type="Node3D" parent="."]', '']
    for node, x, z, across, along, *colour in paving(name):
        out += ['[node name="%s" type="Node3D" parent="Paving"]' % node, 'transform = ' + FACE_S % (round(x, 2), round(z, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(across, 2), round(along, 2)), 'color = %s' % (colour[0] if colour else WALK[1]), '']
    path = os.path.join(OUT, name + ".tscn")
    open(path, "w", encoding="utf-8", newline="\n").write(oxgate_painted.dress(name, "\n".join(out)))
    print("OXGATE_FLATS: wrote %s (%d pieces: %d houses, %d outbuildings, %d back yards; %d empty lots)"
          % (os.path.relpath(path, os.path.join(HERE, "..")), len(pieces), sum(1 for p in pieces if p[1] in (SHOTGUN, COTTAGE)),
             sum(1 for p in pieces if p[1] in (GARAGE, SHED)), sum(1 for p in pieces if p[1] in YARDS), len(empty)))


# ---- the flats' two ends, by the first railroad (2026-12-22) ---------------------------------------------------------------
# East of Second Street the railroad cuts the lots, so these squares are written from the drawing's own lots (F.layout), not
# from a row of eight. Where the four streets round a block all run on (RING) the game draws them; Kiln and Sand past Third,
# and Cullet, Bottle and Soda past Second, are the drawing's short dead ends at the railroad's fence: painted, kerbed, lit and
# shut by a barrier, so no traffic is sent down them. Left free: Viaduct Street's strip and its ramp's (north of z 8761), and
# RAIL_CLEAR each side of the railroad's middle, which is grass until there is a track.
#     python tools/make_oxgate_flats.py --ends        writes and checks these squares alone: OXGATE_FLATS_ENDS: PASS or FAIL
#     --break=overlap | door | rail | pad | half | air | plain | dark | bare | drive | lamp      made faults: each must FAIL, and nothing is written
# To add a square: a row in ENDS, its pavements in FOOT, its dead end in STUBS.
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
ENDS_BUILT = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--pieces=")), 2)                                              # the pieces in the game: 1 the north end, 2 the south end too
ENDS = {(-78, 88): (1, "viaduct_2", "Kiln Street, by the railroad"), (-77, 88): (1, "viaduct_3", "The end of Kiln Street"), (-78, 89): (1, "kiln_2", "Kiln Street at Third"),
        (-77, 89): (1, "kiln_3", "Third Street, by the railroad"), (-78, 90): (1, "sand_2", "Sand Street at Third"), (-77, 90): (1, "sand_3", "The end of Sand Street"),
        (-78, 91): (1, "flint_2", "Flint Street at Third"), (-78, 92): (2, "lime_2", "Lime Street at Third"), (-78, 93): (2, "ash_2", "Cullet Street, by the railroad"),
        (-78, 94): (2, "cullet_2", "Bottle Street, by the railroad"), (-78, 95): (2, "bottle_2", "Bottom Road, by the railroad"),
        (-78, 96): (2, "bottom_2", "Soda Street, by the railroad"), (-78, 97): (2, "soda_2", "The end of Soda Street")}
ENDS = {k: v for k, v in ENDS.items() if v[0] <= ENDS_BUILT and not (BREAK == "half" and k == (-77, 90))}
RING = [(-78, 89), (-78, 90), (-78, 91), (-78, 92)]         # the game's own streets on all four sides
BARE = [(-77, 90), (-78, 97)]                               # no lots: the other half of a dead end, on the land as it was
ROAD, PAVE = 7.0, 11.0                                      # a street's kerb and its pavement's back, from its middle
# the dead ends: (street, z, from x: the kerb of the street it leaves, to x: 28 m short of the rails, as drawn)
STUBS = [(n, z, x + (6 if BREAK == "air" else 0), round(F.rail_x(z) - 28, 1)) for n, z, x in
         (("Kiln Street", 8850, -7743.0), ("Sand Street", 8950, -7743.0), ("Cullet Street", 9350, -7843.0), ("Bottle Street", 9450, -7843.0), ("Soda Street", 9650, -7843.0))]
# the pavements the game does not draw: their middle lines, 4 m across, each also where people walk, there and back
FOOT = {(-78, 88): [(-7841, 8752), (-7841, 8841), (-7750, 8841)], (-77, 88): [(-7750, 8841), (-7682, 8841)],
        (-77, 89): [(-7686, 8859), (-7741, 8859), (-7741, 8941), (-7698, 8941)], (-77, 90): [(-7741, 8959), (-7702, 8959)],
        (-78, 93): [(-7750, 9259), (-7841, 9259), (-7841, 9341), (-7761, 9341)], (-78, 94): [(-7765, 9359), (-7841, 9359), (-7841, 9441), (-7776, 9441)],
        (-78, 95): [(-7781, 9459), (-7841, 9459), (-7841, 9541), (-7788, 9541)], (-78, 96): [(-7804, 9559), (-7841, 9559), (-7841, 9641), (-7807, 9641)],
        (-78, 97): [(-7841, 9659), (-7812, 9659)]}
RAIL_CLEAR = 9.0
FENCED = [(8800.0, 9000.0), (9390.0, 9538.0), (9562.0, 9662.0)]     # the railroad's fence, where a yard or a street comes to it; open at Bottom Road
CARS_MOST, YARDS_MOST = 4, 2                                # a square's most: cars on the alley by day, plain yard sets (ten surfaces each)
# The models with no painting yet, named here only. A painting beside one (its name and "_painted") is used by itself.
UNPAINTED = {"washing": "kit_backyard_a", "barbecue": "kit_backyard_b", "toys": "kit_backyard_c", "bins": "kit_dumpster_pen", "fence": "kit_fencerow_20", "barrier": "crash_barrier"}
FENCE, BARRIER = UNPAINTED["fence"], UNPAINTED["barrier"]
BUNGALOW, RANCH = ("kit_bungalow", 7.02, 7.7), ("kit_ranch_house", 5.9, 5.9)
DOOR = dict(STEPS, kit_bungalow=1.7, kit_ranch_house=1.1)   # how far along its front each house's door is
# Where an old house burned down and whoever lost it built a newer one across that lot and the empty one beside it: square -> (row, house, the side its drive is on)
REBUILT = {(-78, 89): ("N", RANCH, ""), (-77, 89): ("S", BUNGALOW, "W" if BREAK != "drive" else "E"), (-78, 91): ("S", BUNGALOW, "E"), (-78, 92): ("N", BUNGALOW, "E"), (-78, 94): ("N", RANCH, "")}
GRAVEL, SOIL = "Color(0.56, 0.54, 0.48, 1)", "Color(0.3, 0.235, 0.17, 1)"
PAVEMENT, LINE, WHITE = "Color(0.553, 0.553, 0.533, 1)", "Color(0.79, 0.69, 0.22, 1)", "Color(0.8, 0.8, 0.8, 1)"
# Who rents it: (who, how often, what stands on the alley, the yard behind, the cars, a vegetable bed)
FOLK = [("a furnace man", 3, "kit_garage", None, [], False), ("a widow", 2, "kit_shed", "washing", [], False), ("a family", 4, "kit_shed", "toys", ["base:sedan"], False),
        ("a bottling-line worker", 5, "kit_shed", None, ["base:pickup"], False), ("two brothers on nights", 2, None, None, ["base:pickup", "base:sedan"], False),
        ("a man who mends trucks", 1, "kit_garage", None, ["base:pickup"], False), ("let by the week", 2, None, None, [], False), ("a retired glassblower", 2, "kit_shed", "barbecue", [], True)]
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
# Kiln Street's shared gardens, on the ground beside where the viaduct's ramp will be: (x, z, across, deep), and what stands in them
GARDENS = [(-7826.0, 8784.0, 9.0, 5.0), (-7813.5, 8786.5, 5.0, 11.0), (-7802.0, 8781.0, 8.0, 4.5), (-7786.0, 8787.0, 11.0, 6.0), (-7741.0, 8785.5, 6.0, 9.0), (-7729.5, 8788.0, 9.0, 4.0)]
GARDEN_THINGS = [("GardenShed", "kit_shed", -7774.0, 8788.0, 0), ("GardenBins", "kit_compost_bins", -7794.5, 8775.5, 0), ("GardenShedEast", "kit_shed", -7718.5, 8784.0, 90)]


def end_name(k):
    return "oxgate_flats_" + ENDS[k][1]


def spun(x, z, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return c * x + s * z, -s * x + c * z


def drawn_by(kit):
    """The file a kit model is drawn by: its first painting, or itself while it has none."""
    return kit + "_painted" if oxgate_painted.has(kit + "_painted") else kit


def own_box(kit):
    return oxgate_painted.model(drawn_by(kit))["box"]


def box_of(kit, x, z, deg):
    lo, hi = own_box(kit)
    q = [spun(a, b, deg) for a in (lo[0], hi[0]) for b in (lo[2], hi[2])]
    return x + min(p[0] for p in q), z + min(p[1] for p in q), x + max(p[0] for p in q), z + max(p[1] for p in q)


def hit(a, b, by=0.05):
    return a[0] < b[2] - by and b[0] < a[2] - by and a[1] < b[3] - by and b[1] < a[3] - by


def square_of(x, z):
    return math.floor(x / 100.0 + 0.5), math.floor(z / 100.0 + 0.5)


def mouth(alley):
    """Where an alley comes out over the pavement at its west end."""
    return alley[0] - 5, alley[1], alley[0] + 1, alley[3]


def end_lots(k):
    """The drawing's lots in a square, north row first: [(what for, its middle x, its row, how wide, the house or None)]. Where a
    house was REBUILT, its lot and the empty one beside it are one."""
    if k in BARE:
        return []
    at = [(x0, x1) for x0, x1 in F.cols(k[1] * 100 - 50) if x0 >= -7840 and x0 < k[0] * 100 + 39 and x1 > k[0] * 100 - 50][0]
    w = (at[1] - at[0]) / max(1, int((at[1] - at[0]) / 9.75 + 0.01))
    L, out = F._layout_plain(), []
    for t in L["buildings"] + L["lots"]:
        c = D.centroid(t["poly"])
        if t["use"] in ("house", "tavern", "vacant") and square_of(*c) == k:
            wide = max(p[0] for p in t["poly"]) - min(p[0] for p in t["poly"])
            out.append((t["use"], at[0] + (math.floor((c[0] - at[0]) / w) + 0.5) * w, "N" if c[1] < k[1] * 100 else "S", w, (COTTAGE if wide > 6 else SHOTGUN) if t["use"] == "house" else None))
    out.sort(key=lambda t: (t[2], t[1]))
    row, house, _ = REBUILT.get(k, ("", None, ""))
    for v in [t for t in out if t[0] == "vacant" and t[2] == row][:1]:
        lost = next(t for t in out if t[0] == "house" and t[2] == row and abs(abs(t[1] - v[1]) - w) < 0.1)
        out[out.index(lost)] = ("house", (lost[1] + v[1]) / 2, row, 2 * w, house)
        out.remove(v)
    return out


def end_square(k):
    """What stands in one square, in the map's metres: {"models": [(label, model, x, z, degrees, tall)], "paint": [(label, box, colour)],
    "cars": [(thing, x, z, degrees, colour)], "lamps": [(x, z, degrees)], "doors": [(label, the way in)], "outs": [(label, from, to)], "alley": box or None,
    "stops": [(label, x, z)]}."""
    ox, oz = k[0] * 100.0, k[1] * 100.0
    q = {"models": [], "paint": [], "cars": [], "lamps": [], "doors": [], "outs": [], "alley": None, "stops": []}
    rnd = random.Random(end_name(k))
    mine = lambda x, z: square_of(x, z) == k

    def lay(label, r, colour):                              # the part of a rectangle that is in this square
        r = (max(r[0], ox - 50), max(r[1], oz - 50), min(r[2], ox + 50), min(r[3], oz + 50))
        if r[2] - r[0] > 0.05 and r[3] - r[1] > 0.05:
            q["paint"].append((label, r, colour))
    for n, z, x0, x1 in STUBS:                              # a dead end: roadway, the line down it, the stop line, and the pavement that shuts it
        side = "S" if z > oz else "N"                       # (a square may hold half of two)
        lay("Street" + side, (x0, z - ROAD, x1, z + ROAD), ASPHALT)
        lay("StreetLine" + side, (x0 + 6, z - 0.12, x1 - 4, z + 0.12), LINE)
        lay("StopLine" + side, (x0 + 1.0, z - ROAD + 0.4, x0 + 1.5, z - 0.4), WHITE)
        lay("StreetEnd" + side, (x1, z - PAVE, x1 + 2, z + PAVE), PAVEMENT)
        if oz - 50 <= z <= oz + 50 and mine(x1, z + (-1 if side == "S" else 1)):
            q["stops"].append(("Stop" + side, x1 + 1.0, z + (-3.2 if side == "S" else 3.0)))       # (the barrier's model has no solid shape)
        for i, off in enumerate((-4.4, -0.2, 4.0)):
            if mine(x1 + 1.0, z + off):
                q["models"].append(("Barrier%s%d" % (side, i + 1), BARRIER, x1 + 1.0, z + off, -90, 0))
    for n, (a, b) in enumerate(zip(FOOT.get(k, []), FOOT.get(k, [])[1:])):
        lay("Pavement%d" % (n + 1), (min(a[0], b[0]) - 2, min(a[1], b[1]) - 2, max(a[0], b[0]) + 2, max(a[1], b[1]) + 2), PAVEMENT)
    if k not in BARE:                                       # (at z 8750 one alley serves both squares)
        a = next(c for c in F.cols(k[1] * 100 - 50) if c[0] >= -7840 and c[0] < ox + 39 and c[1] > ox - 50)
        lay("Alley", (a[0], oz - ALLEY / 2, a[1], oz + ALLEY / 2), "Color(0.5, 0.47, 0.4, 1)")
        q["alley"] = q["paint"][-1][1]
    yards = 0
    for n, (use, cx, row, w, house) in enumerate(end_lots(k), 1):
        sgn, faces, back = (-1, 180, 0) if row == "N" else (1, 0, 180)      # it faces its street; what stands on the alley faces that
        at = lambda d: oz + sgn * d                         # d metres from the block's middle toward the street
        x0, x1 = cx - w / 2 + 0.25, cx + w / 2 - 0.25
        band = lambda xa, da, xb, db: (min(xa, xb), min(at(da), at(db)), max(xa, xb), max(at(da), at(db)))
        if use == "vacant":                                 # an empty lot: a garden a neighbour keeps, the way people cut through, or just grass
            kind = rnd.choice(["beds", "cut", "cut", "grass"])
            if kind == "beds":
                for i in range(2 + rnd.randrange(2)):
                    bx, d = cx + rnd.uniform(-1.6, 1.6), 9.5 + i * 8.5 + rnd.uniform(0, 2)
                    lay("Bed%d%s" % (n, "abc"[i]), band(bx - 2.2, d, bx + 2.2, d + rnd.uniform(3, 5)), SOIL)
                q["models"].append(("Bins%d" % n, "kit_compost_bins", cx, at(6.0), back, 0))
            elif kind == "cut":
                px = cx + rnd.uniform(-2.5, 2.5)
                lay("Cut%d" % n, band(px - 0.6, ALLEY / 2, px + 0.6, LOT), GRAVEL)
            continue
        if use == "tavern":                                 # as the flats' other corners have it; its bins and the barman's pickup on the alley
            q["models"].append(("Tavern", TAVERN[0], ox - LOT + 6.9, at(LOT - TAVERN[1] - 0.3), faces, TAVERN[2]))
            q["models"].append(("TavernBins", UNPAINTED["bins"], ox - 33.0, at(ALLEY / 2 + 5.1), back, 0))
            folk, x0, x1, rear = ("the barman", 1, None, None, ["base:pickup"], False), ox - 29.0, ox - 23.0, LOT
        else:
            lo, hi = own_box(house[0])
            slack = max(0.0, min(0.9, w / 2 - max(-lo[0], hi[0]) - 0.45))
            hx, d = cx + rnd.uniform(-slack, slack), LOT - SETBACK - house[1] - rnd.choice([0.0, 0.0, 0.3, 0.6, 0.9])
            folk = rnd.choices(FOLK, [f[1] for f in FOLK])[0]
            if house is BUNGALOW:                           # its lot has room for a drive from the street, and their pickup in it
                folk = ("the people who built again", 1, "kit_garage", "toys", [], False)
                hx, dx = (x0 + 0.6 + hi[0], x1 - 1.9) if REBUILT[k][2] == "E" else (x1 - 0.6 - hi[0], x0 + 1.9)
                lay("Drive%d" % n, band(dx - 1.6, LOT - 14, dx + 1.6, LOT + (4 if k not in RING else 0)), GRAVEL)
                q["cars"].append(("base:pickup", dx, at(LOT - 10), faces, rnd.choice(COLOURS)))
                q["outs"].append(("Drive%d" % n, (dx, at(LOT - 5.5)), (dx, at(LOT + 11))))
            label = "House%d" % n
            if BREAK == "door" and len(q["doors"]) == 1:
                faces += 180
            if BREAK == "rail" and k == (-77, 89) and n == 4:
                hx = F.rail_x(at(d)) - 4
            q["models"].append((label, house[0], hx, at(d), faces, house[2]))
            door = hx + DOOR[house[0]] * (1 if row == "S" else -1)
            lay("Walk%d" % n, band(door - WALK[0] / 2, d + house[1] - 0.2, door + WALK[0] / 2, LOT), WALK[1])
            q["doors"].append((label, band(door - 0.5, d + hi[2] + 0.05, door + 0.5, LOT + 4)))
            rear = d + lo[2]                                # its back wall, from the block's middle
        beside = [m for m in q["models"] if m[1] == "kit_shed" and m[0].startswith("Back") and abs(m[2] - cx) < (22 if m[4] == back else 12)]
        if folk[2] == "kit_shed" and (len(beside) > 1 or any(m[4] != back for m in beside)):
            folk = folk[:2] + (None,) + folk[3:]            # (a shed has two paintings: never three of them in sight of one another)
        left = rnd.random() < 0.5                           # the shed or garage to one side of the lot, the cars to the other
        behind = ALLEY / 2
        if folk[2]:
            b = own_box(folk[2])
            half, deep = max(-b[0][0], b[1][0]), b[1][2]
            bx, d = (x0 + half + 0.2 if left else x1 - half - 0.2), ALLEY / 2 + rnd.choice([0.8, 1.2, 1.6]) + deep
            q["models"].append(("Back%d" % n, folk[2], bx, at(d), back, 4.8 if folk[2] == "kit_garage" else 3.7))
            behind = d - b[0][2]
            if folk[2] == "kit_garage":
                lay("Apron%d" % n, band(bx - APRON[0] / 2, ALLEY / 2 - 0.6, bx + APRON[0] / 2, d - deep), WALK[1])
                q["outs"].append(("Apron%d" % n, (bx, at(ALLEY / 2 - 0.6)), (bx, oz)))
        for i, thing in enumerate(folk[4]):                 # a gravel place each, nose or tail to the alley
            px = (x1 - 1.6 - i * 3.1) if left else (x0 + 1.6 + i * 3.1)
            label = "Pad%d%s" % (n, "ab"[i])
            lay(label, band(px - 1.45, ALLEY / 2, px + 1.45, ALLEY / 2 + 5.6), GRAVEL)
            behind = max(behind, ALLEY / 2 + 5.6)
            if len(q["cars"]) < CARS_MOST and rnd.random() < 0.6:       # (the rest are at work)
                q["cars"].append((thing, px, at(ALLEY / 2 + 2.9), rnd.choice([0, 180]), rnd.choice(COLOURS)))
            parked = any(c[1:3] == (px, at(ALLEY / 2 + 2.9)) for c in q["cars"])
            q["outs"].append((label, (px, at(ALLEY / 2 + (-1.0 if parked else 4.0))), (px, oz)))      # (from the car's own nose, or from an empty place's back)
            if BREAK == "pad" and not any(m[0] == "InTheWay" for m in q["models"]):
                q["models"].append(("InTheWay", "kit_shed", px, at(ALLEY / 2 + 3.0), 0, 3.7))
        if use == "tavern":
            continue
        b = own_box(UNPAINTED[folk[3]]) if folk[3] else None
        if b and yards < YARDS_MOST and rear - behind > b[1][2] - b[0][2] + 0.4:
            yards += 1
            q["models"].append(("Yard%d" % n, UNPAINTED[folk[3]], cx, at(rear + b[0][2] - 0.2), back, 0))
        elif folk[5] and rear - behind > 4.6:
            lay("Bed%d" % n, band(cx - 3.0, behind + 0.8, cx + 1.4, min(rear - 1.2, behind + 4.2)), SOIL)
    if k[1] == 88:
        for n, (x, z, a, d) in enumerate(GARDENS, 1):
            lay("Garden%d" % n, (x - a / 2, z - d / 2, x + a / 2, z + d / 2), SOIL)
        q["models"] += [(l, m, x, z, deg, 3.7 if m == "kit_shed" else 0) for l, m, x, z, deg in GARDEN_THINGS if mine(x, z)]
    for z0, z1 in FENCED:                                   # the railroad's fence, half a metre outside its ground
        for i in range(int((z1 - z0) / 19.8)):
            z = z0 + (i + 0.5) * 19.8
            x = F.rail_x(z) - RAIL_CLEAR - 0.5
            if mine(x, z):
                deg = round(math.degrees(math.atan2(1.0, F.rail_x(z - 1) - F.rail_x(z))), 2)      # its length along the rails
                q["models"].append(("Fence%d" % (int(z) % 1000), FENCE, x, z, deg, 0))
    if BREAK == "overlap" and len(q["doors"]) > 2:
        a, b = [i for i, m in enumerate(q["models"]) if m[0].startswith("House")][:2]
        q["models"][b] = q["models"][b][:2] + (q["models"][a][2] + 1,) + q["models"][b][3:]
    # lamps at the kerb of the painted pavements, unevenly, their arms over the street, none before a door or a drive
    foot = FOOT.get(k, [])
    keep = [d for _, d in q["doors"]] + [r for l, r, _ in q["paint"] if l.startswith("Drive")]
    keep += [mouth(q["alley"])] if q["alley"] and BREAK != "lamp" else []
    for a, b in zip(foot, foot[1:]):
        long, run = max(abs(b[0] - a[0]), abs(b[1] - a[1])), abs(b[0] - a[0]) > 1
        side = (1 if a[1] % 100 < 50 else -1) if run else -1      # toward its street: south or north of it, or west
        t = rnd.uniform(5, 14)
        while t < long - 2:
            x, z = a[0] + (b[0] - a[0]) * t / long, a[1] + (b[1] - a[1]) * t / long
            x, z = (x, z + side * 1.4) if run else (x + side * 1.4, z)
            if any(d[0] - 0.8 < x < d[2] + 0.8 and d[1] - 1 < z < d[3] + 1 for d in keep):
                t += 0.5
                continue
            q["lamps"].append((x, z, (0 if side > 0 else 180) if run else -90))
            t += rnd.uniform(26, 38)
    return q


def end_text(k, q):
    """The square as a scene."""
    ox, oz = k[0] * 100.0, k[1] * 100.0
    num = lambda v: round(v + 0.0, 2) + 0.0
    more = {}
    if k not in RING:
        more = {"roads": False, "pavement_ring": False, "paint_reach": 50}
    if (k[0] + 1, k[1]) not in ENDS:                      # exposed to the field along the railroad
        more["land_ground"] = True
    if k not in RING:
        foot = [(max(ox - 49, min(ox + 49, x)), max(oz - 49, min(oz + 49, z))) for x, z in FOOT[k]]
        more["paths"] = {"pavement": [[num(x - ox), 0, num(z - oz)] for x, z in foot + foot[-2:0:-1]]}
        more["lamps"] = [[num(x - ox), num(z - oz), deg] for x, z, deg in q["lamps"]]
    if k not in BARE:                                       # trees in the yards and on the empty lots, clear of everything and of the railroad's ground
        clear = [[num(v) for v in (r[0] - ox - 1, r[1] - oz - 1, r[2] - ox + 1, r[3] - oz + 1)] for _, r, _ in q["paint"]]
        for l, m, x, z, deg, tall in q["models"]:
            b = box_of(m, x, z, deg)
            clear.append([num(v) for v in (b[0] - ox - 2, b[1] - oz - 2, b[2] - ox + 2, b[3] - oz + 2)])
        clear += [[num(F.rail_x(oz + z + 20) - RAIL_CLEAR - 3 - ox), z, 50, z + 20] for z in range(-50, 50, 20) if F.rail_x(oz + z + 20) - RAIL_CLEAR - 3 < ox + 50]
        top = 8764 - oz if k[1] == 88 else -38
        more["scatter"] = [dict(TREES, kind="tree", count=7, area=[-38 if k[0] == -78 else -49, top, 38 if k in RING else 49, 38], gap=9.0, seed=abs(k[0]) * 100 + k[1], clear=clear)]
    outs = [[l, num(a[0] - ox), num(a[1] - oz), num(b[0] - ox), num(b[1] - oz)] for l, a, b in q["outs"]]
    file = lambda g: g if BREAK == "plain" and g == "kit_shed" else drawn_by(g)
    out = ['[gd_scene format=3]', '', '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]', '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]']
    out += ['[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]'] if q["cars"] else []
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (f, f) for f in sorted({file(m[1]) for m in q["models"]})]
    out += ['', '[sub_resource type="BoxShape3D" id="stop"]', 'size = Vector3(0.3, 1.1, 6.4)'] if q["stops"] else []
    out += ['', '[node name="%s" type="Node3D"]' % end_name(k), 'script = ExtResource("block")', 'title = "%s, the flats, Oxgate"' % ENDS[k][2], 'ground_color = Color(0.36, 0.4, 0.26, 1)']
    out += ['street_fill = 0.3'] if k in RING else []
    out += ['more = ' + json.dumps(more), 'metadata/_about = "A square of the river flats\' ends, by the first railroad (docs/towns/oxgate.md, detail drawing 3). Written by tools/make_oxgate_flats.py --ends: do not edit by hand."',
            'metadata/ways_out = ' + json.dumps(outs), 'metadata/alley = ' + json.dumps([num(q["alley"][0] - ox), num(q["alley"][2] - ox)] if q["alley"] else []), '',
            '[node name="Paving" type="Node3D" parent="."]', '']
    for l, r, colour in q["paint"]:
        out += ['[node name="%s" type="Node3D" parent="Paving"]' % l, 'transform = ' + FACE_S % (num((r[0] + r[2]) / 2 - ox), num((r[1] + r[3]) / 2 - oz)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(r[2] - r[0]), num(r[3] - r[1])), 'color = %s' % colour, '']
    turn = lambda x, y, z, deg: 'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (*(round(v, 5) + 0.0 for v in (spun(1, 0, deg)[0], spun(0, 1, deg)[0], spun(1, 0, deg)[1], spun(0, 1, deg)[1])), num(x - ox), y, num(z - oz))
    out += ['[node name="Buildings" type="Node3D" parent="."]', ''] if q["models"] else []
    for l, m, x, z, deg, tall in q["models"]:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (l, file(m)), turn(x, 0, z, deg)]
        out += ['metadata/pad = "%s"' % l.lower(), 'metadata/height = %s' % tall] if tall else ['metadata/pad = false']
        out += ['metadata/walk_in = true', ''] if l.startswith("House") or l == "Tavern" else ['']
    for l, x, z in q["stops"]:
        out += ['[node name="%s" type="StaticBody3D" parent="."]' % l, turn(x, 0.4, z, 0), '', '[node name="Shape" type="CollisionShape3D" parent="%s"]' % l, 'shape = SubResource("stop")', '']
    out += ['[node name="Vehicles" type="Node3D" parent="."]', ''] if q["cars"] else []
    for n, (thing, x, z, deg, colour) in enumerate(q["cars"], 1):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % n, turn(x, 0.3, z, deg), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, 'use_color = true', 'color = %s' % colour, '']
    return "\n".join(out)


def dark_paintings(kits):
    """The paintings these models may wear that would be dark at night: no windows listed in mods/base/painted.json, near or far (tools/make_painted_json.py --add)."""
    lit = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
    if BREAK == "dark":
        lit.pop("kit_shotgun_house_painted_b_far")
    none = re.search(r"^DARK = (\([^)]*\))", open(os.path.join(HERE, "make_painted_json.py"), encoding="utf-8").read(), re.M)
    none = tuple(re.findall(r'"([^"]+)"', none.group(1)))   # (a shed, a garage: no window is no fault)
    return [g + f for kit in kits for g in oxgate_painted.paintings(kit) for f in ("", "_far") if not any(d in g + "_" for d in none) and not lit.get(g + f, {}).get("lit", {}).get("windows")]


def ends_check():
    """The two ends against the drawing and against themselves; writes them if all is well."""
    P = oxgate_painted
    made = {k: end_square(k) for k in ENDS}
    bad = []
    say = lambda k, what: bad.append("%s: %s" % (end_name(k), what))
    solid = [(k, m[0], box_of(*m[1:5])) for k, q in made.items() for m in q["models"] if m[1] not in (FENCE, BARRIER)]
    streets = [("Second Street", (-7861, 8750, -7839, 9661)), ("Bottom Road", (-7861, 9539, -7700, 9561)), ("Third Street", (-7761, 8850, -7739, 9250))]
    streets += [(F.ZNAMES[z], (-7861, z - PAVE, -7750, z + PAVE)) for z in (8850, 8950, 9050, 9150, 9250)] + [(n, (x0 - 1, z - PAVE, x1, z + PAVE)) for n, z, x0, x1 in STUBS]
    drawn = [D.centroid(t["poly"]) for t in F._layout_plain()["buildings"] if t["use"] in ("house", "tavern")]
    for k, q in made.items():                               # the drawing's houses, each built once and where it is drawn (a rebuilt one, somewhere on its two lots)
        want = [c for c in drawn if square_of(*c) == k]
        got = [(m[2], m[3], m[1]) for m in q["models"] if m[0].startswith("House") or m[0] == "Tavern"]
        lost = [c for c in want if not any(abs(c[0] - g[0]) < (11.0 if g[2] in (BUNGALOW[0], RANCH[0]) else 1.0) and abs(c[1] - g[1]) < 3.5 for g in got)]
        if lost or len(want) != len(got):
            say(k, "%d houses drawn, %d built, %d not where they are drawn" % (len(want), len(got), len(lost)))
        if len(q["paint"]) > 40 or len({l for l, _, _ in q["paint"]}) != len(q["paint"]) or len({m[0] for m in q["models"]}) != len(q["models"]) or len(q["cars"]) > CARS_MOST + 1:
            say(k, "%d painted, %d cars, or two things of one name" % (len(q["paint"]), len(q["cars"])))
    for i, (k, l, b) in enumerate(solid):
        bad += ["%s %s and %s %s stand in one place" % (end_name(k), l, end_name(m), n) for m, n, c in solid[i + 1:] if hit(b, c)]
        bad += ["%s %s stands on %s" % (end_name(k), l, n) for n, r in streets if hit(b, r, 0.4 if l == "Tavern" else 0.0)]      # (a corner tavern's eaves hang over the pavement)
        if any(F.rail_x(z) - (20 if l.startswith("House") else RAIL_CLEAR) < b[2] for z in (b[1], b[3])):
            say(k, "%s stands on the railroad's ground" % l)
        if b[1] < 8761:
            say(k, "%s stands on Viaduct Street's strip" % l)
        bad += ["%s %s stands in an alley" % (end_name(k), l) for q in made.values() if q["alley"] and hit(b, q["alley"], 0.0)]
    for k, m in [(k, m) for k, q in made.items() for m in q["models"] if m[1] == FENCE]:      # the fence: along the rails, and in no yard or street
        b = box_of(*m[1:5])
        if any(hit(b, c) for _, _, c in solid) or any(hit(b, r) for _, r in streets) or min(F.rail_x(z) for z in (b[1], b[3])) - b[2] < RAIL_CLEAR - 3.5:
            say(k, "%s stands on something" % m[0])
    for k, q in made.items():
        for l, r in q["doors"]:                             # a door: on the street's side of its house, a way to the pavement, nothing in it
            m = next(m for m in q["models"] if m[0] == l)
            if spun(0, 1, m[4])[1] * (m[3] - k[1] * 100) < 0:
                say(k, "%s has its door on the alley" % l)
            if not any(hit(r, s[1], 0.0) for s in streets) and not any(hit(r, p, 0.0) for n, p, _ in q["paint"] if n.startswith("Pavement")):
                say(k, "%s has no way to a street" % l)
            bad += ["%s: %s stands before %s's door" % (end_name(k), n, l) for _, n, b in solid if n != l and hit(b, r)]
        paint = {l: r for l, r, _ in q["paint"]}
        for l, a, b in q["outs"]:                           # a car's own width from its place to the alley or the street
            if l.startswith("Drive") and not any(r[0] <= b[0] - 1 and b[0] + 1 <= r[2] and r[1] <= b[1] <= r[3] for _, r in streets):
                say(k, "%s comes out on no road" % l)
            way = (min(a[0], b[0]) - 1.0, min(a[1], b[1]), max(a[0], b[0]) + 1.0, max(a[1], b[1]))
            bad += ["%s: %s stands in %s's way out" % (end_name(k), n, l) for _, n, c in solid if hit(c, way) or (not l.startswith("Apron") and hit(c, paint[l]))]
        if q["alley"] and any(mouth(q["alley"])[0] < x < q["alley"][2] and q["alley"][1] < z < q["alley"][3] for x, z, _ in q["lamps"]):
            say(k, "a lamp stands in its alley's mouth")
        if q["alley"] and k != (-77, 88) and not any(hit(q["alley"], (r[0] - 0.1, r[1], r[2] + 0.1, r[3]), 0.0) for n, r in streets if n in ("Second Street", "Third Street")):
            say(k, "its alley comes out on no street")
    for n, z, x0, x1 in STUBS:                              # a dead end leaves a street, is whole on both sides, and is shut
        halves = [r for q in made.values() for l, r, _ in q["paint"] if l in ("StreetN", "StreetS") and r[1] >= z - ROAD - 0.1 and r[3] <= z + ROAD + 0.1]
        if not halves:
            continue
        if x0 not in (-7743.0, -7843.0):
            bad.append("%s starts in the air, off the street it leaves" % n)
        if round(sum((r[2] - r[0]) * (r[3] - r[1]) for r in halves), 1) != round((x1 - x0) * 2 * ROAD, 1):
            bad.append("%s's dead end is not whole" % n)
        if sum(m[1] == BARRIER and abs(m[3] - z) < 6 for q in made.values() for m in q["models"]) != 3 or sum(abs(t[2] - z) < 6 for q in made.values() for t in q["stops"]) != 2:
            bad.append("%s's end is not shut" % n)
    texts = {k: end_text(k, q) for k, q in made.items()}
    kinds = {}
    for k, t in texts.items():
        used = {g for g, _ in P.MODEL.findall(t)}
        bad += ["%s: no such model as %s" % (end_name(k), g) for g in used if not P.has(g)]
        bad += ["%s: %s is painted, and the plain one stands here" % (end_name(k), g) for g in used if P.has(g + "_painted")]
        for m in made[k]["models"]:
            kinds[m[1]] = kinds.get(m[1], 0) + 1
    bad += ["%s would be dark at night: no windows of its in mods/base/painted.json" % g for g in dark_paintings(sorted(kinds))]
    there = {tuple(c["at"]) for c in json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))["cells"] if "at" in c}
    # (which painting a house wears depends on its neighbours on the map: written again once it is there)
    final = {k: P.dress(end_name(k), t) if k in there else t for k, t in texts.items()} if BREAK in ("", "bare") else {}
    if BREAK == "bare":                                     # (a home whose paintings all fail the fit goes back to its plain model, which has no windows to light)
        final[(-78, 89)] = re.sub(r"kit_ranch_house_painted\w*", "kit_ranch_house", final[(-78, 89)])
    bad += ["%s: %s wears no painting, so it is dark at night" % (end_name(k), n) for k, t in final.items() if k in there
            for n, g in re.findall(r'\[node name="(House\d+)"[^\n]*instance=ExtResource\("([^"]+)"\)', t) if "_painted" not in g]
    total = [0] * 8
    for k, q in made.items():
        row = [sum(m[0].startswith("House") for m in q["models"]), len(q["models"]), sum(l.startswith(("Pad", "Apron", "Drive")) for l, _, _ in q["paint"]), len(q["cars"]),
               *P.cost(drawn_by(m[1]) for m in q["models"]), len(q["paint"]), len(q["lamps"])]
        total = [a + b for a, b in zip(total, row)]
        print("  %s %s: %d homes, %d models, %d places for a car, %d cars, %d triangles in %d surfaces, %d painted, %d lamps" % (end_name(k), k, *row))
    print("counted: %d squares, %d homes, %d models, %d places for a car, %d cars, %d triangles in %d surfaces, %d painted, %d lamps" % (len(made), *total))
    print("models: %s" % ", ".join("%s %d" % q for q in sorted(kinds.items())))
    if not bad and not BREAK:
        for k, t in final.items():
            open(os.path.join(OUT, end_name(k) + ".tscn"), "w", encoding="utf-8", newline="\n").write(t)
    print("OXGATE_FLATS_ENDS: %s (%d squares)%s" % ("FAIL" if bad else "PASS", len(made), "".join("\n  " + b for b in bad[:12])))
    return not bad


def cells():
    """The map's cells for the blocks built so far (tools/make_region.py)."""
    ends = [{"at": list(k), "block": "base:" + end_name(k)} for k in ENDS if os.path.exists(os.path.join(OUT, end_name(k) + ".tscn"))]
    return [{"at": b["square"], "block": "base:" + n} for n, b in BLOCKS.items()] + ends


def check():
    """Nothing overlaps, nothing leaves the lot, every house fronts its street, the alley is clear."""
    ok = True
    foot = {"kit_shotgun_house": (5.2, 17.3), "kit_gable_cottage": (8.1, 15.4), "kit_corner_tavern": (13.4, 11.4), "kit_country_church": (11.0, 21.4),
            "kit_garage": (4.9, 7.3), "kit_shed": (3.6, 4.7), "kit_backyard_a": (9.0, 6.0), "kit_backyard_b": (9.0, 6.0), "kit_backyard_c": (9.0, 6.0),
            "kit_grocery": (34.0, 30.0), "kit_laundromat_front": (6.0, 14.2), "kit_school_small": (54.0, 37.0),
            "kit_park_shelter": (12.0, 8.0), "kit_bandstand": (9.2, 9.2)}
    for name in BLOCKS:
        pieces, empty = plan(name)
        rects = []
        for node, model, x, z, face, pad, walk in pieces:
            fw, fd = foot[model[0]]
            rects.append((node, x - fw / 2, z - fd / 2, x + fw / 2, z + fd / 2, walk))
        out = [r[0] for r in rects if min(r[1], r[2]) < -LOT - 0.01 or max(r[3], r[4]) > LOT + 0.01]
        hit = [(a[0], b[0]) for i, a in enumerate(rects) for b in rects[i + 1:] if a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05 and a[2] < b[4] - 0.05 and b[2] < a[4] - 0.05]
        whole = F.WHOLE.get((BLOCKS[name]["col"], BLOCKS[name]["north"]))
        alley = [r[0] for r in rects if r[2] < ALLEY / 2 - 0.01 and r[4] > -ALLEY / 2 + 0.01] if not whole else []
        front = [r[0] for r in rects if r[5] and LOT - max(abs(r[2]), abs(r[4])) > (SCHOOL_BACK if r[0] == "School" else SETBACK) + 0.6]
        houses = sum(1 for r in rects if r[5])
        pave = paving(name)
        walks = [q for q in pave if q[0].startswith("Walk")]
        aprons = [q for q in pave if q[0].startswith("Apron")]
        # a walk reaches from the house's front to the lot's edge; an apron from the garage's door to the alley
        short = [q[0] for q in walks if abs(abs(q[2]) + q[4] / 2 - LOT) > 0.01 or abs(abs(q[2]) - q[4] / 2 - (LOT - SETBACK)) > 0.01]
        short += [q[0] for q in aprons if abs(q[2]) - q[4] / 2 > ALLEY / 2 or abs(abs(q[2]) + q[4] / 2 - (ALLEY / 2 + 1.0)) > 0.01]
        want_w = sum(1 for q in pieces if q[1][0] in STEPS or q[1] is CHURCH)     # a walk to every house's door and every church's
        want_a = sum(1 for q in pieces if q[1] is GARAGE)
        paved = len(walks) == want_w and len(aprons) == want_a and not short and len(pave) + 1 <= 40      # the game draws 40 rectangles a block at most
        churches = sum(1 for q in pieces if q[1] is CHURCH)
        print("  %s: %d front walks for %d houses and %d churches, %d aprons for %d garages, %d rectangles of 40; not reaching %s"
              % (name, len(walks), want_w - churches, churches, len(aprons), want_a, len(pave) + 1, short or "none"))
        shops = [r for r in rects if r[0] in ("Grocery", "Laundromat")]
        lot = [q for q in pave if q[0] == "CarPark"]
        # the grocery's block: the shops to the street, and a car park no smaller than the store, clear of them and the alley
        grocer = not shops or (len(shops) == 2 and len(lot) == 1 and lot[0][3] * lot[0][4] >= 34.0 * 30.0
                               and all(lot[0][1] - lot[0][3] / 2 >= r[3] + 2.0 for r in shops) and abs(lot[0][2]) - lot[0][4] / 2 >= ALLEY / 2 - 0.01)
        if shops:
            print("  %s: the grocery and its laundromat, %s; the car park %.0f by %.0f m, %s" % (name, "to the street" if not [r for r in shops if r[0] in front] else "off it",
                  lot[0][3] if lot else 0, lot[0][4] if lot else 0, "clear of the shops and the alley" if grocer else "WRONG"))
        school = True
        if whole == "school":                               # the school to Lime Street, its walk from the pavement to its door, its yard behind it, in the lot
            sw = [q for q in pave if q[0] == "SchoolWalk"]
            yd = [q for q in pave if q[0] == "Yard"]
            yp = [q for q in pave if q[0] == "YardPath"]
            r = [q for q in rects if q[0] == "School"]
            school = (len(r) == 1 and len(sw) == 1 and len(yd) == 1 and len(yp) == 1
                      and abs(sw[0][2] - sw[0][4] / 2 + LOT) < 0.01 and abs(sw[0][2] + sw[0][4] / 2 - r[0][2]) < 0.01
                      and abs(yp[0][2] - yp[0][4] / 2 - r[0][4]) < 0.01 and abs(yp[0][2] + yp[0][4] / 2 - (yd[0][2] - yd[0][4] / 2)) < 0.01
                      and yd[0][2] + yd[0][4] / 2 <= LOT and r[0][4] < yd[0][2] - yd[0][4] / 2)
            print("  %s: the school %s Lime Street, its walk %s, its yard %.0f by %.0f m behind it %s" % (name, "facing" if r else "NOT ON", "from the pavement to its door" if school else "WRONG",
                  yd[0][3] if yd else 0, yd[0][4] if yd else 0, "and joined to its yard door" if school else "WRONG"))
        park = True
        if whole == "park":                                 # the shelter past the outfield and off the infield, its path from the pavement, the infield in the lot
            r = [q for q in rects if q[0] == "Shelter"]
            inf = [q for q in pave if q[0] == "Infield"]
            path = [q for q in pave if q[0] == "ShelterPath"]
            if r and inf and path:
                far = min(((cx - HOME[0]) ** 2 + (cz - HOME[1]) ** 2) ** 0.5 for cx in (r[0][1], r[0][3]) for cz in (r[0][2], r[0][4]))
                ix0, iz0, ix1, iz1 = inf[0][1] - inf[0][3] / 2, inf[0][2] - inf[0][4] / 2, inf[0][1] + inf[0][3] / 2, inf[0][2] + inf[0][4] / 2
                park = (far >= 75.0 and (r[0][1] > ix1 or r[0][3] < ix0 or r[0][2] > iz1 or r[0][4] < iz0)
                        and min(ix0, iz0) >= -LOT and max(ix1, iz1) <= LOT
                        and abs(path[0][2] - path[0][4] / 2 + LOT) < 0.01 and abs(path[0][2] + path[0][4] / 2 - r[0][2]) < 0.01)
                print("  %s: the shelter house %.0f m from home plate, %s; its path %s; the infield %.0f m square in the lot" % (
                      name, far, "past the outfield" if far >= 75.0 else "IN THE OUTFIELD", "from Flint Street to it" if park else "WRONG", inf[0][3]))
            elif [q for q in rects if q[0] == "Bandstand"]:     # the small park: four paths, each from its pavement to the drum
                paths = [q for q in pave if q[0].startswith("Path")]
                reach = [q for q in paths if abs(max(abs(q[1]) + q[3] / 2, abs(q[2]) + q[4] / 2) - LOT) < 0.01
                         and abs(max(abs(q[1]) - q[3] / 2, abs(q[2]) - q[4] / 2) - BANDSTAND[1]) < 0.01]
                park = len(paths) == 4 and len(reach) == 4
                print("  %s: the bandstand in the middle, %d of 4 paths from the pavement to its drum" % (name, len(reach)))
            else:
                park = False
        green = True
        if whole:                                           # a park or the school has its trees, and the ballfield's keep out of its outfield
            sc, ent = greenery(name)
            outfield = [c for s_ in sc for c in s_.get("clear", []) if len(c) == 3 and c[2] >= OUTFIELD and (c[0], c[1]) == HOME]
            fair = [e for e in ent if whole == "park" and BLOCKS[name]["north"] == 9050 and e["pos"][0] > HOME[0] - 1 and e["pos"][2] < HOME[1] + 1]
            green = bool(sc) and not fair and (bool(outfield) if (whole == "park" and BLOCKS[name]["north"] == 9050) else True)
            if fair:
                print("  %s: BENCHES IN FAIR GROUND %s" % (name, [e["pos"] for e in fair]))
            print("  %s: %d trees, %d benches%s" % (name, sum(s_["count"] for s_ in sc), len(ent),
                  (", none within %.0f m of home plate" % OUTFIELD if outfield else ", TREES IN THE OUTFIELD") if whole == "park" and BLOCKS[name]["north"] == 9050 else ""))
        good = not out and not hit and not alley and not front and houses >= (0 if whole else 6 if shops else 10) and paved and grocer and school and park and green
        ok = ok and good
        taverns = sum(1 for q in pieces if q[1] in (TAVERN, CHURCH))
        print("  %s: %d houses, %d corner buildings, %d outbuildings, %d empty lots; outside the lot %s, overlapping %s, in the alley %s, off the street %s"
              % (name, houses - taverns, taverns, len(rects) - houses, len(empty), out or "none", hit or "none", alley or "none", front or "none"))
    print("OXGATE_FLATS: %s" % ("PASS" if ok else "FAIL"))
    return ok


def last_view():
    """A view of the newest block for the picture tool, written where a builder's one --shots run reads it."""
    import json
    name = list(BLOCKS)[-1]
    cx, cz = BLOCKS[name]["square"][0] * 100, BLOCKS[name]["square"][1] * 100
    path = os.path.join(HERE, "..", ".test", "oxgate_flats_last_view.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump([{"name": "b_" + name, "from": [cx - 95, 105, cz + 115], "at": [cx, 29, cz], "hour": 15.0, "settle": 8.0}], open(path, "w"))
    print("OXGATE_FLATS: %d of %d blocks built; the newest is %s (its view: .test/oxgate_flats_last_view.json)" % (BUILT, len(ORDER), name))


if __name__ == "__main__":
    if "--ends" in sys.argv:
        sys.exit(0 if ends_check() else 1)
    for n in BLOCKS:
        write(n)
    last_view()
    sys.exit(0 if check() else 1)
