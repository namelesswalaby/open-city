"""Writes mods/base/blocks/stanehollow_chapel.tscn: the chapel, its graveyard and the manse, on
Stanehollow's square [72, 54] (DEVLOG Windows 84, Part 3 and Part 5 item 5; the PC's item 53).

    python tools/make_stanehollow_chapel.py

The models are art/stanehollow_chapel.py's (python art/build.py stanehollow_chapel) and the
dry-stone wall's sets (art/dry_wall.py, tools/make_dry_wall.py). This script only places them
and the block's things: change the numbers here and run it, do not hand-edit the scene.

Block metres: x east, z south, the kerb 43 m from the middle. On [72, 54] the town's cross is
the block's south-west corner: Pit Lane (a main street) runs past its south side and Chapel
Street past its west side. So:
  - the chapel stands at the corner nearest the cross, its gable and open doorway to Pit Lane;
  - its graveyard lies behind it, walled in dry stone, with a field gateway out to Chapel
    Street in its west wall (the path between the stones runs from it) and a stile in its south
    wall on the manse's side; the headstones are not a building (metadata pad false);
  - the manse stands along Pit Lane to the east, its garden walled behind it;
  - the square's east half is open ground with benches;
  - one lamp, at the corner by the cross; "pavement_ring": false (stone flags, Windows 86).
"""
import os

import night_glass_tscn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks", "stanehollow_chapel.tscn")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a wall piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"

CHAPEL = (-30.0, 0, 35.0)              # the chapel's zero: the middle of its front face (11 x 17 m, to the north)
MANSE = (-8.0, 0, 34.0)                # the manse's (9 x 8 m)
GRAVES = (-40.0, -15.0, -10.0, 20.0)   # the graveyard's walls: west x, east x, north z, south z
GATE_Z = 2.5                           # the gateway in the west wall, and the path from it
STONES = (-27.5, 0, GATE_Z)            # the headstones' zero: the middle of their path
STILE_X = -17.5                        # the stile in the south wall, east of the chapel
GARDEN = (-15.0, 0.0, 15.0)            # the manse's garden: west x (the graveyard's east wall), east x, north z
GARDEN_S = 35.0
STREET_LAMP = (-37.5, -12.5)           # item 217 ("there aren't any street lights here"): halfway up the north street's arm, the arm west over it
LAMP = (-37.5, 37.5)                 # off the paving: at 40 J6 (core/square.gd, kept_off_way) took it away, and the cross had no lamps (Windows 112)
PIECE = 5.0


def walls():
    """[(name, set, transform, (x, y, z))] every 5 m piece of dry-stone wall."""
    out = []
    wx, ex, nz, sz = GRAVES
    for k in range(int((ex - wx) / PIECE)):                         # the graveyard's north wall
        out.append(("GravesNorth%d" % (k + 1), "dry_wall", ID, (wx + PIECE * (k + 0.5), 0, nz)))
    for k in range(int((sz - nz) / PIECE)):                         # its west and east walls
        z = nz + PIECE * (k + 0.5)
        out.append(("GravesGate" if z == GATE_Z else "GravesWest%d" % (k + 1), "dry_wall_gateposts" if z == GATE_Z else "dry_wall", TURN, (wx, 0, z)))
        out.append(("GravesEast%d" % (k + 1), "dry_wall", TURN, (ex, 0, z)))
    # The south wall, from the corners to the chapel's sides (the chapel runs x -35.5..-24.5).
    out.append(("GravesSouthWest", "dry_wall", ID, (wx + PIECE / 2, 0, sz)))
    for x in (-22.5, STILE_X):
        out.append(("GravesStile" if x == STILE_X else "GravesSouthEast", "dry_wall_stile" if x == STILE_X else "dry_wall", ID, (x, 0, sz)))
    gw, ge, gn = GARDEN
    for k in range(int((ge - gw) / PIECE)):                         # the manse's garden
        out.append(("GardenNorth%d" % (k + 1), "dry_wall", ID, (gw + PIECE * (k + 0.5), 0, gn)))
    for k in range(int((GARDEN_S - gn) / PIECE)):
        out.append(("GardenEast%d" % (k + 1), "dry_wall", TURN, (ge, 0, gn + PIECE * (k + 0.5))))
    return out


PROPS = [  # (name, thing, transform, x, y, z)
    ("FrontBench", "base:bench", ID, -21.0, 0.45, 37.0),
    ("GardenBarrel", "base:barrel", ID, -3.0, 0.5, 18.0),
    ("GardenCrate", "base:crate", ID, -12.0, 0.4, 18.0),
    ("GardenTable", "base:table", ID, -7.5, 0.45, 21.0),
    ("GardenChair1", "base:chair", ID, -8.5, 0.46, 21.0),
    ("GardenChair2", "base:chair", BACK, -6.5, 0.46, 21.0),
    ("GreenBench1", "base:bench", ID, 14.0, 0.45, 30.0),
    ("GreenBench2", "base:bench", ID, 26.0, 0.45, 30.0),
    ("GreenBench3", "base:bench", BACK, 20.0, 0.45, 8.0),
]


def main():
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    w(night_glass_tscn.EXT)
    for rid, model in (("chapel", "stone_chapel"), ("manse", "stone_manse"), ("stones", "headstones")):
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, rid))
    for name in ("dry_wall", "dry_wall_gateposts", "dry_wall_stile"):
        w('[ext_resource type="PackedScene" path="res://mods/base/sets/%s.tscn" id="%s"]' % (name, name))
    w('')
    w('[node name="stanehollow_chapel" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Stanehollow Chapel"')
    w('ground_color = Color(0.36, 0.38, 0.32, 1)')
    w('more = {"pavement_ring": false}')
    w('metadata/_about = "Stanehollow, [72, 54]: the chapel, its graveyard and the manse (DEVLOG Windows 84, Part 3). Written by tools/make_stanehollow_chapel.py: do not edit by hand."')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Chapel" parent="Buildings" instance=ExtResource("chapel")]')
    w('transform = ' + ID % CHAPEL)
    w('metadata/pad = "stanehollow"')
    w('metadata/walk_in = true')
    w('metadata/height = 10.2\n')
    night_glass_tscn.child(w, "Buildings/Chapel", share=1.0)      # lit for the evening: a lantern at the cross
    w('[node name="Manse" parent="Buildings" instance=ExtResource("manse")]')
    w('transform = ' + ID % MANSE)
    w('metadata/pad = "stanehollow"')
    w('metadata/height = 8.1\n')
    night_glass_tscn.child(w, "Buildings/Manse")
    w('[node name="Graveyard" type="Node3D" parent="."]\n')
    w('[node name="Headstones" parent="Graveyard" instance=ExtResource("stones")]')
    w('transform = ' + ID % STONES)
    w('metadata/pad = false\n')
    w('[node name="Walls" type="Node3D" parent="."]\n')
    for name, piece, xf, at in walls():
        w('[node name="%s" parent="Walls" instance=ExtResource("%s")]' % (name, piece))
        w('transform = ' + xf % at + '\n')
    w('[node name="Lights" type="Node3D" parent="."]\n')
    w('[node name="RoomLightChapel" type="OmniLight3D" parent="Lights"]')
    w('transform = ' + ID % (CHAPEL[0], 5.0, CHAPEL[2] - 8.5))
    w('light_color = Color(1, 0.86, 0.62, 1)')
    w('light_energy = 1.2')
    w('omni_range = 12.0\n')
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    w('[node name="LampCross" type="Node3D" parent="Lamps"]')
    w('transform = ' + ID % (LAMP[0], 0, LAMP[1]))
    w('script = ExtResource("lamp")\n')
    w('[node name="LampStreet" type="Node3D" parent="Lamps"]')       # (item 217: one more up the north street, its arm over it)
    w('transform = Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, 0, %s)' % STREET_LAMP)   # (the arm, +z, turned to -x; rows)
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
