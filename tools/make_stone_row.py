"""Writes Stanehollow's terraced rows (DEVLOG Windows 84, Part 3 and Part 5 item 3; the PC's item 51):

  mods/base/blocks/stone_row.tscn   one scene on seven squares, [70, 54], [73, 54], [73, 55], [71, 53],
                                    [72, 53], [71, 56], [72, 56], each turned to face its street
                                    (TOWN_PLANS' "turns" in tools/make_region.py)

    python tools/make_stone_row.py

The models are art/stone_row.py's (python art/build.py stone_row) and the pub's stone_cottage
(art/stanehollow_pub.py); the walls are the dry-stone wall's sets (tools/make_dry_wall.py). This only
places them: change the numbers here and run it, do not hand-edit the scene. tools/stone_row.gd
checks it and reads its numbers from the same capitals.

Block metres: x east, z south, the street past the block's north side (the square's edge at
z -50; a turn on the map brings that side round to the street). Two rows of six cottages front
that street, their faces at z -34, with a ginnel 2 m wide between the rows. Behind each row the back
yards are walled in dry stone: a back wall at z -17.5 with a field gateway onto the land behind, and
walls between every two yards, so each pair of cottages shares one yard. At the bottom of each yard
a stone shed (coal house and privy) for each cottage, and a washing line in each pair's yard. The
third cottage from the west is walked into (stone_cottage_open); the rest are shut.
One lamp on each square, a lantern on its post before the east row (LAMP; item 217, walaby and a playtester at night,
2026-12-07: "there aren't any street lights here"): turned as the squares are, the two rows facing each other across a
street put theirs at opposite ends, so a street has a lamp every 50 m or so, by one side and then the other, fewer than
the city's ring of eight. "pavement_ring": false (stone flags) and "roads": false (the
town is a cross and a ring: Windows 84, Part 3).
"""
import math
import os

import night_glass_tscn

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a wall piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's front (its +z) turned to face north
PIECE = 5.0

FRONT_Z = -34.0                        # the cottages' fronts
COT_W = 6.0
ROWS = [-37.0, 1.0]                    # each row's west end: six cottages each, x -37..-1 and 1..37 (the ginnel between)
OPEN_ROW, OPEN_INDEX = 0, 2            # the cottage walked into: the west row's third
BACK_WALL_Z = -17.5                    # the yards' back wall
BACK_Z0 = -27.5                        # the cottages' backs (FRONT_Z + 6.5): where the yards' side walls start
GATE_K = 3                             # which of a row's seven back-wall pieces is the gateway
PRIVY_Z = -19.9                        # the sheds' fronts (they stand against the back wall)
PRIVY_OFF = 1.6                        # a shed's middle from its yard's side wall
LINE_Z = -23.0                         # the washing lines, along x, in the middle of each pair's yard
COTTAGE_H = 7.1
LAMP = (25.0, -37.5, 180.0)             # the street lamp: x, z, its arm's turn (180: over the street). 12.5 m off the street's middle, as the cross's (J6)


def yaw(lamp):
    """A lamp's basis and place for a Transform3D: turned about the upright by lamp[2] degrees."""
    a = math.radians(lamp[2])
    c, n = round(math.cos(a), 6), round(math.sin(a), 6)
    return (c, n, -n, c, lamp[0], lamp[1])          # (a scene's Transform3D is written by rows)


def cottages():
    """(node, model, x) for the twelve: x is the front's middle."""
    out = []
    for r, x0 in enumerate(ROWS):
        for i in range(6):
            x = x0 + COT_W * (i + 0.5)
            open_ = (r, i) == (OPEN_ROW, OPEN_INDEX)
            out.append(("Cottage%d" % (r * 6 + i + 1), "open" if open_ else "cottage", x))
    return out


def dividers(r):
    """The x of a row's yards' side walls: the row's outer end and between each pair (the ginnel side open)."""
    x0 = ROWS[r]
    xs = [x0 + 2 * COT_W * k for k in range(3)]       # west row: -37, -25, -13; east row: 1, 13, 25
    if r == 1:
        xs = [x0 + 2 * COT_W * k for k in range(1, 4)]  # east row: 13, 25, 37 (its west end, 1, is the ginnel's side)
    return xs


def walls():
    out = []
    for r, x0 in enumerate(ROWS):
        west = x0 if r == 0 else x0 + 1.0              # the back wall: seven pieces, 35 m, clear of the ginnel by 1 m
        for k in range(7):
            x = west + PIECE * (k + 0.5)
            gate = k == GATE_K
            out.append(("Row%dGate" % (r + 1) if gate else "Row%dBack%d" % (r + 1, k + 1),
                        "dry_wall_gateposts" if gate else "dry_wall", ID, (x, 0, BACK_WALL_Z)))
        for n, x in enumerate(dividers(r)):
            for k in range(int(round((BACK_WALL_Z - BACK_Z0) / PIECE))):
                out.append(("Row%dSide%d_%d" % (r + 1, n + 1, k + 1), "dry_wall", TURN, (x, 0, BACK_Z0 + PIECE * (k + 0.5))))
    return out


def gates():
    """Each row's gateway's middle x."""
    out = []
    for r, x0 in enumerate(ROWS):
        west = x0 if r == 0 else x0 + 1.0
        out.append(west + PIECE * (GATE_K + 0.5))
    return out


def privies():
    """(node, x): one shed a cottage, against its pair's side walls (or the ginnel's open side)."""
    out = []
    for r, x0 in enumerate(ROWS):
        for p in range(3):
            west, east = x0 + 2 * COT_W * p, x0 + 2 * COT_W * (p + 1)
            out.append(("Shed%d" % (r * 6 + 2 * p + 1), west + PRIVY_OFF))
            out.append(("Shed%d" % (r * 6 + 2 * p + 2), east - PRIVY_OFF))
    return out


def lines():
    out = []
    for r, x0 in enumerate(ROWS):
        for p in range(3):
            out.append(("Washing%d" % (r * 3 + p + 1), x0 + 2 * COT_W * (p + 0.5)))
    return out


PROPS = [  # (name, thing, transform, x, y, z)
    ("FrontBench", "base:bench", ID, -25.0, 0.45, -35.5),
    ("YardCrate", "base:crate", ID, -30.0, 0.4, -25.5),
    ("YardBarrel", "base:barrel", ID, 18.0, 0.5, -25.5),
]


def write():
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"), ("lamp", "res://core/blocks/lamp.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    w(night_glass_tscn.EXT)
    for rid, model in (("cottage", "stone_cottage"), ("open", "stone_cottage_open"), ("privy", "stone_privy"), ("line", "washing_line")):
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, rid))
    ws = walls()
    for piece in sorted({p for _, p, _, _ in ws}):
        w('[ext_resource type="PackedScene" path="res://mods/base/sets/%s.tscn" id="%s"]' % (piece, piece))
    w('')
    w('[node name="stone_row" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Stone Row"')
    w('ground_color = Color(0.36, 0.38, 0.32, 1)')
    w('more = {"pavement_ring": false, "roads": false}')
    w('metadata/_about = "Stanehollow\'s terraced rows, on seven squares turned to face their streets: two rows of six stone cottages, '
      'walled back yards, sheds, washing (DEVLOG Windows 84, Part 3). Written by tools/make_stone_row.py: do not edit by hand."')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for node, rid, x in cottages():
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, rid))
        w('transform = ' + BACK % (x, 0, FRONT_Z))
        w('metadata/pad = "stanehollow"')
        if rid == "open":
            w('metadata/walk_in = true')
        w('metadata/height = %s\n' % COTTAGE_H)
        night_glass_tscn.child(w, "Buildings/" + node)
    w('[node name="Yards" type="Node3D" parent="."]\n')
    for node, x in privies():
        w('[node name="%s" parent="Yards" instance=ExtResource("privy")]' % node)
        w('transform = ' + BACK % (x, 0, PRIVY_Z) + '\n')
    for node, x in lines():
        w('[node name="%s" parent="Yards" instance=ExtResource("line")]' % node)
        w('transform = ' + ID % (x, 0, LINE_Z) + '\n')
    w('[node name="Walls" type="Node3D" parent="."]\n')
    for node, piece, xf, at in ws:
        w('[node name="%s" parent="Walls" instance=ExtResource("%s")]' % (node, piece))
        w('transform = ' + xf % at + '\n')
    open_x = [x for _, rid, x in cottages() if rid == "open"][0]
    w('[node name="Lights" type="Node3D" parent="."]\n')
    w('[node name="RoomLightOpen" type="OmniLight3D" parent="Lights"]')
    w('transform = ' + ID % (open_x, 2.2, FRONT_Z + 3.2))
    w('light_color = Color(1, 0.86, 0.66, 1)')
    w('light_energy = 1.0')
    w('omni_range = 5.0\n')
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    w('[node name="LampStreet" type="Node3D" parent="Lamps"]')
    w('transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % yaw(LAMP))
    w('script = ExtResource("lamp")\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for node, thing, xf, x, y, z in PROPS:
        w('[node name="%s" type="Node3D" parent="Things"]' % node)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    out = os.path.join(BLOCKS, "stone_row.tscn")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s (12 cottages, %d sheds, %d washing lines, %d wall pieces, %d things)"
          % (os.path.relpath(out, os.path.join(HERE, "..")), len(privies()), len(lines()), len(ws), len(PROPS)))


if __name__ == "__main__":
    write()
