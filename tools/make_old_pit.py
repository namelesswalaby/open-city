"""Writes the few things on the floor of the worked-out pit by the dirt track (the lore; DEVLOG,
Windows 84, Part 2; the PC's item 60), one block scene:

  mods/base/blocks/old_pit_track.tscn   on [60, 46], the square under the oval's start line:
                                        the track's hut, three benches to watch from, cones at the
                                        start line, tyres on the infield's ends, two barrels

    python tools/make_old_pit.py        then python tools/make_region.py puts it on the map

The pit itself (the cut, the ramp, the oval and the way in) is the map's: OLD_PIT in
tools/make_region.py, checked by tools/check_earth.py. This only places things: change the numbers
here and run it, do not hand-edit the scene. The models are the quarry's own (art/quarry_works.py:
the hut is the weighbridge's, moved down here when the pit was worked out); the things are props.

Block metres: x east, z south, from the square's middle (6000, 4600). The oval's south straight is
at z 25 (x -35 to 35, about 5 m each side of its line), the pit's south face's foot at z 52, the
infield north of the straight. No streets ("roads": false, no pavement ring): the dirt track is
the only way, and it is the map's.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks", "old_pit_track.tscn")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's front (its +z) turned to face north, to the track
GROUND = "Color(0.38, 0.455, 0.278, 1)"                          # the pit's grass (OLD_PIT's "color", #617447)
HUT = (-30.0, 0, 41.0)            # the hut's front face looks north over the straight
THINGS = [  # (name, thing, transform, x, y, z)
    ("StartCone1", "base:cone", ID, 0.0, 0.35, 18.5),
    ("StartCone2", "base:cone", ID, 0.0, 0.35, 31.5),
    ("Bench1", "base:bench", BACK, -18.0, 0.45, 37.0),
    ("Bench2", "base:bench", BACK, -12.0, 0.45, 37.0),
    ("Bench3", "base:bench", BACK, -6.0, 0.45, 37.0),
    ("HutBarrel1", "base:barrel", ID, -24.5, 0.5, 44.0),
    ("HutBarrel2", "base:barrel", ID, -23.4, 0.5, 45.0),
    ("TyreEast1", "base:tire", ID, 40.0, 0.3, 10.0),
    ("TyreEast2", "base:tire", ID, 40.0, 0.9, 10.0),
    ("TyreWest1", "base:tire", ID, -40.0, 0.3, 10.0),
    ("TyreWest2", "base:tire", ID, -40.0, 0.9, 10.0),
    ("TyreMiddle", "base:tire", ID, 0.0, 0.3, 5.0),
]


def main():
    out = []
    w = out.append
    w("[gd_scene format=3]\n")
    w('[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]')
    w('[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]')
    w('[ext_resource type="PackedScene" path="res://mods/base/models/weighbridge_hut.glb" id="hut"]\n')
    w('[node name="old_pit_track" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "The Old Pit"')
    w("ground_color = %s" % GROUND)
    # ways_through: the dirt track's start line crosses this square by design (tools/make_region.py,
    # "track"), so the track is drawn over its ground, not a fault (tools/tighten.gd, _on_block).
    w('more = {"pavement_ring": false, "roads": false, "ways_through": true}')
    w('metadata/_about = "The worked-out pit by Stanehollow, [60, 46]: the dirt track\'s hut, benches, cones at the start line, tyres (DEVLOG Windows 84, Part 2; the PC\'s item 60). Written by tools/make_old_pit.py: do not edit by hand."\n')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Hut" parent="Buildings" instance=ExtResource("hut")]')
    w("transform = " + BACK % HUT)
    w("metadata/pad = false")
    w("metadata/height = 3.0\n")
    w('[node name="Things" type="Node3D" parent="."]\n')
    for node, thing, form, x, y, z in THINGS:
        w('[node name="%s" type="Node3D" parent="Things"]' % node)
        w("transform = " + form % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    print("old_pit_track.tscn: 1 building, %d things" % len(THINGS))


if __name__ == "__main__":
    main()
