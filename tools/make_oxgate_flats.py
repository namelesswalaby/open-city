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
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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
TAVERN = ("kit_corner_tavern", 5.7, 10.5)
GARAGE = ("kit_garage", 3.65, 4.8)
SHED = ("kit_shed", 2.35, 3.7)
# One block: the drawing's column (1: First to Second) and the street on its north side (z, metres), and its square.
BLOCKS = {
    "oxgate_flats_kiln_1": {"col": 1, "north": 8850, "square": [-79, 89], "title": "Kiln Street, the flats, Oxgate"},
    # the block west of it, between Water Street (the mile road, col_-5_1) and First Street: its west street is Water Street
    "oxgate_flats_kiln_0": {"col": 0, "north": 8850, "square": [-80, 89], "title": "Kiln Street at Water Street, the flats, Oxgate"},
}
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
    w = 2 * LOT / LOTS
    for side, sgn in (("N", -1), ("S", 1)):                 # the north row fronts Kiln Street, the south row Sand Street
        row = lots(b["col"], b["north"], side)
        face = FACE_N if sgn < 0 else FACE_S
        start = 0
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
        elif model is GARAGE:                               # from the garage's door to the alley's edge, and a little onto it
            edge = ALLEY / 2 + 1.0
            out.append(("Apron" + node[6:], x, sgn * (edge + ALLEY / 2 - 0.6) / 2, APRON[0], edge - ALLEY / 2 + 0.6))
    return out


def write(name):
    b = BLOCKS[name]
    pieces, empty = plan(name)
    models = sorted(set(p[1][0] for p in pieces))
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m) for m in models]
    out += ['', '[node name="%s" type="Node3D"]' % name, 'script = ExtResource("block")', 'title = "%s"' % b["title"],
            'ground_color = Color(0.36, 0.4, 0.26, 1)', 'street_fill = 0.3',
            'metadata/_about = "One block of Oxgate\'s river flats (docs/towns/oxgate.md, detail drawing 3): kit shotgun houses and cottages on '
            'eight 9.75 m lots a row, porches to the street, an alley down the middle with garages and sheds on it, a corner tavern. '
            'Written by tools/make_oxgate_flats.py: do not edit by hand."', '',
            '[node name="Alley" type="Node3D" parent="."]', 'script = ExtResource("paint")',
            'size = Vector2(%s, %s)' % (2 * LOT, ALLEY), 'color = Color(0.5, 0.47, 0.4, 1)', '',
            '[node name="Buildings" type="Node3D" parent="."]', '']
    for node, model, x, z, face, pad, walk in pieces:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, model[0]),
                'transform = ' + face % (round(x, 2), round(z, 2)), 'metadata/pad = "%s"' % pad, 'metadata/height = %s' % model[2]]
        if walk:
            out.append('metadata/walk_in = true')
        out.append('')
    out += ['[node name="Paving" type="Node3D" parent="."]', '']
    for node, x, z, across, along in paving(name):
        out += ['[node name="%s" type="Node3D" parent="Paving"]' % node, 'transform = ' + FACE_S % (round(x, 2), round(z, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(across, 2), round(along, 2)), 'color = %s' % WALK[1], '']
    path = os.path.join(OUT, name + ".tscn")
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("OXGATE_FLATS: wrote %s (%d pieces: %d houses, %d outbuildings; %d empty lots)"
          % (os.path.relpath(path, os.path.join(HERE, "..")), len(pieces), sum(1 for p in pieces if p[1] in (SHOTGUN, COTTAGE)),
             sum(1 for p in pieces if p[1] in (GARAGE, SHED)), len(empty)))


def cells():
    """The map's cells for the blocks built so far (tools/make_region.py)."""
    return [{"at": b["square"], "block": "base:" + n} for n, b in BLOCKS.items()]


def check():
    """Nothing overlaps, nothing leaves the lot, every house fronts its street, the alley is clear."""
    ok = True
    foot = {"kit_shotgun_house": (5.2, 17.3), "kit_gable_cottage": (8.1, 15.4), "kit_corner_tavern": (13.4, 11.4), "kit_country_church": (11.0, 21.4),
            "kit_garage": (4.9, 7.3), "kit_shed": (3.6, 4.7)}
    for name in BLOCKS:
        pieces, empty = plan(name)
        rects = []
        for node, model, x, z, face, pad, walk in pieces:
            fw, fd = foot[model[0]]
            rects.append((node, x - fw / 2, z - fd / 2, x + fw / 2, z + fd / 2, walk))
        out = [r[0] for r in rects if min(r[1], r[2]) < -LOT - 0.01 or max(r[3], r[4]) > LOT + 0.01]
        hit = [(a[0], b[0]) for i, a in enumerate(rects) for b in rects[i + 1:] if a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05 and a[2] < b[4] - 0.05 and b[2] < a[4] - 0.05]
        alley = [r[0] for r in rects if r[2] < ALLEY / 2 - 0.01 and r[4] > -ALLEY / 2 + 0.01]
        front = [r[0] for r in rects if r[5] and LOT - max(abs(r[2]), abs(r[4])) > SETBACK + 0.6]
        houses = sum(1 for r in rects if r[5])
        pave = paving(name)
        walks = [q for q in pave if q[0].startswith("Walk")]
        aprons = [q for q in pave if q[0].startswith("Apron")]
        # a walk reaches from the house's front to the lot's edge; an apron from the garage's door to the alley
        short = [q[0] for q in walks if abs(abs(q[2]) + q[4] / 2 - LOT) > 0.01 or abs(abs(q[2]) - q[4] / 2 - (LOT - SETBACK)) > 0.01]
        short += [q[0] for q in aprons if abs(q[2]) - q[4] / 2 > ALLEY / 2 or abs(abs(q[2]) + q[4] / 2 - (ALLEY / 2 + 1.0)) > 0.01]
        want_w = sum(1 for q in pieces if q[1][0] in STEPS)
        want_a = sum(1 for q in pieces if q[1] is GARAGE)
        paved = len(walks) == want_w and len(aprons) == want_a and not short and len(pave) + 1 <= 40      # the game draws 40 rectangles a block at most
        print("  %s: %d front walks for %d houses, %d aprons for %d garages, %d rectangles of 40; not reaching %s"
              % (name, len(walks), want_w, len(aprons), want_a, len(pave) + 1, short or "none"))
        good = not out and not hit and not alley and not front and houses >= 10 and paved
        ok = ok and good
        taverns = sum(1 for q in pieces if q[1] in (TAVERN, CHURCH))
        print("  %s: %d houses, %d corner buildings, %d outbuildings, %d empty lots; outside the lot %s, overlapping %s, in the alley %s, off the street %s"
              % (name, houses - taverns, taverns, len(rects) - houses, len(empty), out or "none", hit or "none", alley or "none", front or "none"))
    print("OXGATE_FLATS: %s" % ("PASS" if ok else "FAIL"))
    return ok


if __name__ == "__main__":
    for n in BLOCKS:
        write(n)
    sys.exit(0 if check() else 1)
