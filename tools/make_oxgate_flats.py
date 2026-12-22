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
import os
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


def cells():
    """The map's cells for the blocks built so far (tools/make_region.py)."""
    return [{"at": b["square"], "block": "base:" + n} for n, b in BLOCKS.items()]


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
    for n in BLOCKS:
        write(n)
    last_view()
    sys.exit(0 if check() else 1)
