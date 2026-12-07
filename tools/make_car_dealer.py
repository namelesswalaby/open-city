"""Writes mods/base/blocks/car_dealer.tscn: the car dealer block (Windows 57, Part 9 step 8;
item 41; the district `out_roads`, "motels and car dealers on the old highway").

    python tools/make_car_dealer.py

The models are art/car_dealer.py's (python art/build.py car_dealer). This script only places
them and the block's things, so the display rows, lamps and cars stay in step with one
another: change the numbers here and run it, do not hand-edit the scene (or hand-edit it in
the editor and stop running this). Block metres: x east, z south, the kerb 43 m from the
middle; the street is to the south.

The layout (also read by tools/car_dealer.gd, which checks it):
  - the showroom at (-8, -14), its glass front at z -6 facing the street, its door at x -4
    (walked in: two cars on show inside, the sales office's desk and chairs);
  - the service shed at (26, -22), its two open bays at x 22 and 30 facing south;
  - the forecourt between the showroom and the street: two display rows of cars, pickups and
    a van, their noses to the street, painted bays, cones, lot lamps (core/blocks/lamp.gd);
  - bunting along the kerb either side of the way in (x 4 to 10 left open);
  - the pylon sign by the kerb at (-36, 36), its tubes lit by core/blocks/glow.gd, and the
    showroom's fascia and fin lit the same way.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks", "car_dealer.tscn")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
LEFT = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"        # a quarter turn: its +z faces east
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"       # a half turn
SLANT = "Transform3D(0.866, 0, -0.5, 0, 1, 0, 0.5, 0, 0.866, %s, %s, %s)"   # a twelfth of a turn, for the cars on show

SHOWROOM = (-8, 0, -14)
SHED = (26, 0, -22)
SIGN = (-36, 0, 36)
BUNTING = [(-14, 0, 39), (24, 0, 39)]
LAMPS = [(-30, 14, 0), (-4, 14, 0), (18, 14, 180), (18, -6, 180)]
ROW_X = [-20.0, -14.0, -8.0, 0.0, 6.0]                    # the display rows' cars (x -4 left clear: the walk to the door)
ROWS_Z = [6.0, 22.0]
KINDS = ["base:sedan", "base:pickup", "base:sedan", "base:van", "base:sedan",
         "base:sedan", "base:sedan", "base:pickup", "base:sedan", "base:sedan"]
COLOURS = ["0.75, 0.08, 0.1", "0.15, 0.2, 0.38", "0.88, 0.86, 0.8", "0.9, 0.9, 0.88", "0.1, 0.1, 0.11",
           "0.2, 0.45, 0.6", "0.62, 0.62, 0.6", "0.12, 0.3, 0.16", "0.85, 0.6, 0.1", "0.42, 0.08, 0.12"]
INSIDE = [(-17.0, -15.0, "0.85, 0.1, 0.12"), (-9.5, -16.0, "0.96, 0.96, 0.94")]   # the cars on show in the showroom
PROPS = [  # (name, thing, transform, x, y, z)
    ("Desk", "base:desk", BACK, 2.5, 0.4, -19.5),
    ("DeskChair", "base:chair", ID, 2.5, 0.46, -20.8),
    ("Chair1", "base:chair", BACK, 1.8, 0.46, -18.2),
    ("Chair2", "base:chair", BACK, 3.2, 0.46, -18.2),
    ("Cabinet", "base:cabinet", ID, 5.5, 0.5, -21.3),
    ("Bin", "base:trash_can", ID, -1.0, 0.4, -7.3),
    ("Tyres1", "base:tire", ID, 32.8, 0.4, -26.5),
    ("Tyres2", "base:tire", ID, 32.8, 0.8, -26.5),
    ("Barrel", "base:barrel", ID, 19.5, 0.5, -26.8),
    ("Shelf", "base:shelf", ID, 26.0, 0.9, -27.3),
    ("Cone1", "base:cone", ID, 4.0, 0.3, 37.0),
    ("Cone2", "base:cone", ID, 10.0, 0.3, 37.0),
    ("Dumpster", "base:dumpster", ID, 38.0, 0.7, -32.0),
]


def main():
    s = []
    w = s.append
    w('[gd_scene load_steps=11 format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd"), ("paint", "res://core/blocks/paint.gd"),
                      ("glow", "res://core/blocks/glow.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    for rid in ("showroom", "shed", "sign", "bunting"):
        w('[ext_resource type="PackedScene" path="res://mods/base/models/car_dealer_%s.glb" id="%s"]' % (rid, rid))
    w('')
    w('[node name="car_dealer" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Car dealer"')
    w('ground_color = Color(0.27, 0.27, 0.28, 1)')
    w('street_fill = 0.2')
    w('street_kinds = {"base:sign": 1, "base:bin": 1, "base:hydrant": 1}')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Showroom" type="Node3D" parent="Buildings"]')
    w('transform = ' + ID % SHOWROOM)
    w('script = ExtResource("glow")')
    w('roles = {"neon": Color(1, 0.19, 0.25, 1), "neon_stripe": Color(1, 1, 1, 1)}')
    w('metadata/pad = "car_dealer"')
    w('metadata/walk_in = true')
    w('metadata/height = 11.5\n')
    w('[node name="Model" parent="Buildings/Showroom" instance=ExtResource("showroom")]\n')
    w('[node name="Shed" parent="Buildings" instance=ExtResource("shed")]')
    w('transform = ' + ID % SHED)
    w('metadata/pad = "car_dealer"')
    w('metadata/walk_in = true')
    w('metadata/height = 7.4\n')
    w('[node name="Sign" type="Node3D" parent="."]')
    w('transform = ' + ID % SIGN)
    w('script = ExtResource("glow")')
    w('roles = {"neon": Color(1, 0.19, 0.25, 1), "neon_edge": Color(1, 0.82, 0.23, 1)}')
    w('metadata/pad = false\n')
    w('[node name="Model" parent="Sign" instance=ExtResource("sign")]\n')
    for i, at in enumerate(BUNTING):
        w('[node name="Bunting%d" parent="." instance=ExtResource("bunting")]' % (i + 1))
        w('transform = ' + ID % at)
        w('metadata/pad = false\n')
    w('[node name="Lights" type="Node3D" parent="."]\n')
    for name, at, colour, energy, reach in (("RoomLightShowroomWest", (-16, 5.5, -14), "1, 0.97, 0.9", 2.0, 14.0),
                                            ("RoomLightShowroomEast", (0, 5.5, -14), "1, 0.97, 0.9", 2.0, 14.0),
                                            ("RoomLightShed", (26, 4.5, -22), "0.9, 0.95, 1", 1.4, 11.0),
                                            ("RoomLightSignEast", (-34.8, 6.8, 36), "1, 0.35, 0.4", 1.4, 8.0),
                                            ("RoomLightSignWest", (-37.2, 6.8, 36), "1, 0.35, 0.4", 1.4, 8.0)):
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
    n = 0
    for z in ROWS_Z:
        for x in ROW_X + [ROW_X[-1] + 6.0]:
            n += 1
            w('[node name="Bay%d" type="Node3D" parent="Paint"]' % n)
            w('transform = ' + ID % (x - 3.0 if x != ROW_X[3] else x - 2.0, 0, z))
            w('script = ExtResource("paint")')
            w('size = Vector2(0.12, 5.4)\n')
    w('[node name="Vehicles" type="Node3D" parent="."]\n')
    k = 0
    for z in ROWS_Z:
        for x in ROW_X:
            w('[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1))
            w('transform = ' + ID % (x, 0.3, z))            # nose to the street
            w('script = ExtResource("spawn")')
            w('thing = "%s"' % KINDS[k])
            w('use_color = true')
            w('color = Color(%s, 1)\n' % COLOURS[k])
            k += 1
    for i, (x, z, colour) in enumerate(INSIDE):
        w('[node name="Show%d" type="Node3D" parent="Vehicles"]' % (i + 1))
        w('transform = ' + SLANT % (x, 0.3, z))
        w('script = ExtResource("spawn")')
        w('thing = "base:sedan"')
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
