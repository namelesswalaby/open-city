"""Writes mods/base/blocks/motel.tscn: the motel block (Windows 57, Part 9 step 8; item 42).

    python tools/make_motel.py

The models are art/motel.py's (python art/build.py motel). This script only places them and
the block's things, so the parking bays, lamps and cars stay in step with one another: change
the numbers here and run it, do not hand-edit the scene (or hand-edit it in the editor and
stop running this). Block metres: x east, z south, the kerb 43 m from the middle; the
street is to the south.

The layout (also read by tools/motel.gd, which checks it):
  - two rows of rooms along the back (their front walls at z -28), one down the west side
    (its front wall at x -30), round a car park open to the street;
  - a stair to the upper walkway at the east end of the back rows and the south end of the
    west row;
  - the office at the street corner, (26, 18), its door to the south;
  - the pole sign by the kerb at (34, 35), its tubes lit by core/blocks/glow.gd;
  - lot lamps (core/blocks/lamp.gd, lit at night), bays painted, cars parked, the office's
    counter and seats, a dumpster behind it.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks", "motel.tscn")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
LEFT = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"        # a quarter turn: its +z faces east
RIGHT = "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)"       # a quarter turn the other way: its +x faces south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"       # a half turn

ROWS = [("RowWest", ID, (-25, 0, -28)), ("RowEast", ID, (3, 0, -28)), ("Wing", LEFT, (-30, 0, -11.8))]
STAIRS = [("StairEast", ID, (17, 0, -26.6)), ("StairWing", RIGHT, (-28.9, 0, 2.2))]
OFFICE = (26, 0, 18)
SIGN = (34, 0, 35)
LAMPS = [(-2, -12, 0), (-16, 8, 90), (10, 8, 180)]
BAY = 2.8
BACK_BAYS = [-27.0 + BAY * k for k in range(16)]          # the lines' x along the back rows
WING_BAYS = [-24.0 + BAY * k for k in range(9)]           # the lines' z down the west row
CARS = [  # (x, z, turn, colour)
    (-20.2, -22.6, ID, "0.55, 0.12, 0.1"),
    (-8.4, -22.6, ID, "0.2, 0.32, 0.45"),
    (5.2, -22.6, ID, "0.82, 0.78, 0.62"),
    (-25.3, -6.6, LEFT, "0.18, 0.36, 0.22"),
]
PROPS = [  # (name, thing, transform, x, y, z)
    ("Counter", "base:counter", BACK, 24.5, 0.46, 15.6),
    ("Sofa", "base:sofa", LEFT, 21.2, 0.4, 18.5),
    ("Chair", "base:chair", BACK, 29.5, 0.46, 20.5),
    ("Bin", "base:trash_can", ID, 22.0, 0.4, 21.6),
    ("Dumpster", "base:dumpster", ID, 30.0, 0.7, 10.8),
    ("IceCrate", "base:crate", ID, -6.0, 0.4, -26.6),
]


def main():
    s = []
    w = s.append
    w('[gd_scene load_steps=12 format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd"), ("paint", "res://core/blocks/paint.gd"),
                      ("glow", "res://core/blocks/glow.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    for rid in ("rooms", "stair", "office", "sign"):
        w('[ext_resource type="PackedScene" path="res://mods/base/models/motel_%s.glb" id="%s"]' % (rid, rid))
    w('')
    w('[node name="motel" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Motel"')
    w('ground_color = Color(0.25, 0.25, 0.26, 1)')
    w('street_fill = 0.25')
    w('street_kinds = {"base:sign": 1, "base:bin": 1, "base:hydrant": 1}')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for name, xf, at in ROWS:
        w('[node name="%s" parent="Buildings" instance=ExtResource("rooms")]' % name)
        w('transform = ' + xf % at)
        w('metadata/pad = "motel"')
        w('metadata/height = 7.7\n')
    for name, xf, at in STAIRS:
        w('[node name="%s" parent="Buildings" instance=ExtResource("stair")]' % name)
        w('transform = ' + xf % at)
        w('metadata/pad = false\n')
    w('[node name="Office" parent="Buildings" instance=ExtResource("office")]')
    w('transform = ' + ID % OFFICE)
    w('metadata/pad = "motel"')
    w('metadata/walk_in = true')
    w('metadata/height = 4.5\n')
    w('[node name="Sign" type="Node3D" parent="."]')
    w('transform = ' + ID % SIGN)
    w('script = ExtResource("glow")')
    w('roles = {"neon": Color(1, 0.23, 0.36, 1), "neon_vac": Color(0.3, 1, 0.48, 1), "neon_arrow": Color(1, 0.7, 0.23, 1)}')
    w('metadata/pad = false\n')
    w('[node name="Model" parent="Sign" instance=ExtResource("sign")]\n')
    w('[node name="Lights" type="Node3D" parent="."]\n')
    for name, at, colour, energy, reach in (("RoomLightOffice", (26, 3.2, 17), "1, 0.9, 0.72", 1.6, 9.0),
                                            ("RoomLightSignEast", (35.6, 7.6, 35), "1, 0.35, 0.45", 1.4, 8.0),
                                            ("RoomLightSignWest", (32.4, 7.6, 35), "1, 0.35, 0.45", 1.4, 8.0)):
        w('[node name="%s" type="OmniLight3D" parent="Lights"]' % name)
        w('transform = ' + ID % at)
        w('light_color = Color(%s, 1)' % colour)
        w('light_energy = %s' % energy)
        w('omni_range = %s\n' % reach)
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    for i, (x, z, turn) in enumerate(LAMPS):
        w('[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (i + 1))
        w('transform = ' + (ID if turn == 0 else (LEFT if turn == 90 else BACK)) % (x, 0, z))
        w('script = ExtResource("lamp")\n')
    w('[node name="Paint" type="Node3D" parent="."]\n')
    for i, x in enumerate(BACK_BAYS):
        w('[node name="BackBay%d" type="Node3D" parent="Paint"]' % (i + 1))
        w('transform = ' + ID % (x, 0, -23.3))
        w('script = ExtResource("paint")')
        w('size = Vector2(0.12, 5)\n')
    for i, z in enumerate(WING_BAYS):
        w('[node name="WingBay%d" type="Node3D" parent="Paint"]' % (i + 1))
        w('transform = ' + ID % (-25.3, 0, z))
        w('script = ExtResource("paint")')
        w('size = Vector2(5, 0.12)\n')
    w('[node name="Vehicles" type="Node3D" parent="."]\n')
    for i, (x, z, xf, colour) in enumerate(CARS):
        w('[node name="Car%d" type="Node3D" parent="Vehicles"]' % (i + 1))
        w('transform = ' + xf % (x, 0.3, z))
        w('script = ExtResource("spawn")')
        w('thing = "base:sedan"')
        w('asleep = false')
        w('use_color = true')
        w('color = Color(%s, 1)\n' % colour)
    w('[node name="Things" type="Node3D" parent="."]\n')
    for name, thing, xf, x, y, z in PROPS:
        w('[node name="%s" type="Node3D" parent="Things"]' % name)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s" % os.path.relpath(OUT, os.path.join(HERE, "..")))


if __name__ == "__main__":
    main()
