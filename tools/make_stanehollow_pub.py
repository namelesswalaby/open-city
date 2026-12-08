"""Writes mods/base/blocks/stanehollow_pub.tscn: the Plug and Feather, three cottages and a yard,
on Stanehollow's square [71, 54] (DEVLOG Windows 84, Part 3 and Part 5 item 4; the PC's item 52).

    python tools/make_stanehollow_pub.py

The models are art/stanehollow_pub.py's (python art/build.py stanehollow_pub) and the
dry-stone wall's sets (art/dry_wall.py, tools/make_dry_wall.py). This script only places them
and the block's things, so the walls meet end to end and the things stand where the check
looks for them: change the numbers here and run it, do not hand-edit the scene.

Block metres: x east, z south, the kerb 43 m from the middle. On [71, 54] the town's cross is
the block's south-east corner: Quarry Road (a main street) runs past its south side and
Chapel Street past its east side. So:
  - the pub fronts Quarry Road at the corner nearest the cross, its door to the street;
  - the three cottages stand in a row along Quarry Road to the west of it, their gardens
    walled behind them;
  - the pub's yard lies behind it, walled in dry stone, a field gateway out to Chapel Street
    in its east wall and a stile in its west wall to the cottages' side; barrels, crates, a
    bench and a table in it;
  - one lamp, at the corner by the cross (the district's lamps are "only at the cross",
    carried by the four centre scenes: mods/base/districts/quarry_town.json);
  - "pavement_ring": false (stone flags, no paved ring: Windows 86, Claudia 21:46).
"""
import os

import night_glass_tscn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks", "stanehollow_pub.tscn")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a wall piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"

PUB = (22.5, 0, 34.0)                  # the pub's zero: the middle of its front face (15 x 8 m, to the north)
COTTAGES = [(-15.0, 0, 36.0), (-9.0, 0, 36.0), (-3.0, 0, 36.0)]
YARD = (10.0, 35.0, 1.0, 26.0)         # the yard's walls: west x, east x, north z, south z (the pub's back face)
GATE_Z = 18.5                          # the gateway in the east wall
STILE_Z = 13.5                         # the stile in the west wall
GARDEN_N = 14.0                        # the cottages' gardens' north wall
GARDEN_W = -20.0                       # ...and their west wall
STREET_LAMP = (-25.0, 37.5)            # item 217 ("there aren't any street lights here"): along the west arm of the street, the arm over it
LAMP = (37.5, 37.5, 0)               # off the paving: at 40 J6 (core/square.gd, kept_off_way) took it away, and the cross had no lamps (Windows 112)
PIECE = 5.0


def walls():
    """[(name, set, transform, (x, y, z))] every 5 m piece of dry-stone wall."""
    out = []
    wx, ex, nz, sz = YARD
    for k in range(int((ex - wx) / PIECE)):                         # the yard's north wall
        out.append(("YardNorth%d" % (k + 1), "dry_wall", ID, (wx + PIECE * (k + 0.5), 0, nz)))
    for k in range(int((sz - nz) / PIECE)):                         # its east and west walls
        z = nz + PIECE * (k + 0.5)
        out.append(("YardGate" if z == GATE_Z else "YardEast%d" % (k + 1), "dry_wall_gateposts" if z == GATE_Z else "dry_wall", TURN, (ex, 0, z)))
        out.append(("YardStile" if z == STILE_Z else "YardWest%d" % (k + 1), "dry_wall_stile" if z == STILE_Z else "dry_wall", TURN, (wx, 0, z)))
    out.append(("YardSouthWest", "dry_wall", ID, (wx + PIECE / 2, 0, sz)))      # from the walls to the pub's back corners
    out.append(("YardSouthEast", "dry_wall", ID, (ex - PIECE / 2, 0, sz)))
    for k in range(int((wx - GARDEN_W) / PIECE)):                   # the cottages' gardens
        out.append(("GardenNorth%d" % (k + 1), "dry_wall", ID, (GARDEN_W + PIECE * (k + 0.5), 0, GARDEN_N)))
    for k in range(4):
        out.append(("GardenWest%d" % (k + 1), "dry_wall", TURN, (GARDEN_W, 0, GARDEN_N + PIECE * (k + 0.5))))
    return out


PROPS = [  # (name, thing, transform, x, y, z)
    # the bar room (the pub's inside runs x 15.5..29.5, z 26.5..33.5)
    ("BarTable1", "base:table", ID, 18.0, 0.45, 31.5),
    ("BarTable2", "base:table", ID, 24.0, 0.45, 31.8),
    ("BarChair1", "base:chair", ID, 17.0, 0.46, 31.5),
    ("BarChair2", "base:chair", BACK, 19.0, 0.46, 31.5),
    ("BarChair3", "base:chair", ID, 23.0, 0.46, 31.8),
    ("BarChair4", "base:chair", BACK, 25.0, 0.46, 31.8),
    ("BarBench", "base:bench", ID, 19.0, 0.45, 28.0),
    ("BarBarrel", "base:barrel", ID, 29.0, 0.5, 27.3),
    # the yard
    ("YardBarrel1", "base:barrel", ID, 31.5, 0.5, 23.5),
    ("YardBarrel2", "base:barrel", ID, 32.5, 0.5, 23.5),
    ("YardBarrel3", "base:barrel", ID, 32.0, 0.5, 22.4),
    ("YardCrate1", "base:crate", ID, 13.0, 0.4, 4.0),
    ("YardCrate2", "base:crate", ID, 14.2, 0.4, 4.0),
    ("YardCrate3", "base:crate", ID, 13.6, 1.2, 4.0),
    ("YardTable", "base:table", ID, 20.0, 0.45, 12.0),
    ("YardBench", "base:bench", ID, 20.0, 0.45, 14.0),
    # out front, on the street
    ("FrontBench1", "base:bench", ID, 26.5, 0.45, 36.0),
    ("FrontBench2", "base:bench", ID, 17.5, 0.45, 36.0),
]


def main():
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    w(night_glass_tscn.EXT)
    w('[ext_resource type="PackedScene" path="res://mods/base/models/stone_pub.glb" id="pub"]')
    w('[ext_resource type="PackedScene" path="res://mods/base/models/stone_cottage.glb" id="cottage"]')
    for name in ("dry_wall", "dry_wall_gateposts", "dry_wall_stile"):
        w('[ext_resource type="PackedScene" path="res://mods/base/sets/%s.tscn" id="%s"]' % (name, name))
    w('')
    w('[node name="stanehollow_pub" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "The Plug and Feather"')
    w('ground_color = Color(0.36, 0.38, 0.32, 1)')
    w('more = {"pavement_ring": false}')
    w('metadata/_about = "Stanehollow, [71, 54]: the pub, three cottages and the yard (DEVLOG Windows 84, Part 3). Written by tools/make_stanehollow_pub.py: do not edit by hand."')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Pub" parent="Buildings" instance=ExtResource("pub")]')
    w('transform = ' + ID % PUB)
    w('metadata/pad = "stanehollow"')
    w('metadata/walk_in = true')
    w('metadata/height = 8.7\n')
    night_glass_tscn.child(w, "Buildings/Pub", share=0.85)       # open of an evening: most of its windows lit
    for i, at in enumerate(COTTAGES):
        w('[node name="Cottage%d" parent="Buildings" instance=ExtResource("cottage")]' % (i + 1))
        w('transform = ' + ID % at)
        w('metadata/pad = "stanehollow"')
        w('metadata/height = 7.1\n')
        night_glass_tscn.child(w, "Buildings/Cottage%d" % (i + 1))
    w('[node name="Walls" type="Node3D" parent="."]\n')
    for name, piece, xf, at in walls():
        w('[node name="%s" parent="Walls" instance=ExtResource("%s")]' % (name, piece))
        w('transform = ' + xf % at + '\n')
    w('[node name="Lights" type="Node3D" parent="."]\n')
    w('[node name="RoomLightBar" type="OmniLight3D" parent="Lights"]')
    w('transform = ' + ID % (PUB[0], 2.7, PUB[2] - 4.0))
    w('light_color = Color(1, 0.78, 0.5, 1)')
    w('light_energy = 1.4')
    w('omni_range = 9.0\n')
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    w('[node name="LampCross" type="Node3D" parent="Lamps"]')
    w('transform = ' + ID % (LAMP[0], 0, LAMP[1]))
    w('script = ExtResource("lamp")\n')
    w('[node name="LampStreet" type="Node3D" parent="Lamps"]')       # (item 217: one more down Quarry Road, its arm over it)
    w('transform = ' + ID % (STREET_LAMP[0], 0, STREET_LAMP[1]))
    w('script = ExtResource("lamp")\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for name, thing, xf, x, y, z in PROPS:
        w('[node name="%s" type="Node3D" parent="Things"]' % name)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s (%d wall pieces, %d things)" % (os.path.relpath(OUT, os.path.join(HERE, "..")), len(walls()), len(PROPS)))


if __name__ == "__main__":
    main()
