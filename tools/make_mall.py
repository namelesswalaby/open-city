"""Writes mods/base/blocks/mall.tscn: the shopping mall block (Windows 57, Part 9 step 8;
item 40; the district `north_east`, Lakegate: "one cluster of offices and a mall at the Lake
Road junction", its looks "1-floor retail sheds ... car-park masts").

    python tools/make_mall.py

The models are art/mall.py's (python art/build.py mall). This script only places them and the
block's things, so the bays, lamps, cars and shelves stay in step with one another: change the
numbers here and run it, do not hand-edit the scene. Block metres: x east, z south, the kerb
43 m from the middle; the street is to the south.

The layout (also read by tools/mall.gd, which checks it):
  - along the north, one long front facing the car park, at z -12:
      the anchor store at (-28, -24), 24 x 24 m, its doorway at x -28 (MART over it);
      the mall hall at (-1, -24), 30 x 24 m, its portal standing out to z -10.2 with its
      4 m doorway at x -1 (MALL on the lintel); a passage 4 m wide at z -28 through the
      wall the two share, so the concourse leads into the store;
      the row of three units at (27, -21), 26 x 18 m, doorways at x 18.3, 27 and 35.7, a
      canopy over the walkway to z -9;
  - the service yard behind the units at (27, -36), its lorry gate in the east wall at
    z -36, a loading dock against the units' backs;
  - the car park between the front and the street: three rows of painted bays (the walk
    from the street to the mall's door, x -4 to 2, left clear), lot lamps, parked cars,
    trolleys; bollards before the hall's and the store's doorways;
  - the pylon sign by the kerb at (36, 37), MALL in tubes, lit by core/blocks/glow.gd, as
    are the portal's MALL, the store's MART and the units' fascia rings.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks", "mall.tscn")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"       # a half turn
LEFT = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"        # a quarter turn

ANCHOR = (-28, 0, -24)
HALL = (-1, 0, -24)
UNITS = (27, 0, -21)
YARD = (27, 0, -36)
SIGN = (36, 0, 37)
PINK = "Color(1, 0.31, 0.63, 1)"
AMBER = "Color(1, 0.82, 0.23, 1)"
RED = "Color(1, 0.19, 0.25, 1)"
WHITE = "Color(1, 1, 1, 1)"

BAY = 2.8
ROWS = [(2.0, BACK), (16.0, BACK), (21.4, ID)]          # bay rows' middles; the cars' facing (BACK: nose to the mall)
WALK = (-4.0, 2.0)                                      # the walk from the street to the mall's door, left clear


def bay_lines():
    xs = []
    x = -38.0
    while x <= WALK[0] + 0.01:
        xs.append(round(x, 2))
        x += BAY
    x = WALK[1] + 0.4
    while x <= 38.01:
        xs.append(round(x, 2))
        x += BAY
    return xs


LAMPS = [(-30, 18.7), (-12, 18.7), (12, 18.7), (30, 18.7), (-20, 5.6), (20, 5.6)]
CARS = [  # (row index, bay number counted from the west, kind, colour)
    (0, 1, "base:sedan", "0.62, 0.62, 0.6"), (0, 4, "base:van", "0.9, 0.9, 0.88"),
    (0, 9, "base:sedan", "0.15, 0.2, 0.38"), (0, 16, "base:pickup", "0.42, 0.08, 0.12"),
    (1, 3, "base:sedan", "0.85, 0.6, 0.1"), (1, 14, "base:sedan", "0.1, 0.1, 0.11"),
    (2, 6, "base:pickup", "0.12, 0.3, 0.16"), (2, 19, "base:sedan", "0.75, 0.08, 0.1"),
]
PROPS = [  # (name, thing, transform, x, y, z)
    # trolleys, stacked by the store's door, and two left in the car park
    ("Trolley1", "base:shopping_trolley", ID, -35.0, 0.5, -10.0),
    ("Trolley2", "base:shopping_trolley", ID, -35.0, 0.5, -8.9),
    ("Trolley3", "base:shopping_trolley", ID, -35.0, 0.5, -7.8),
    ("Trolley4", "base:shopping_trolley", LEFT, -15.0, 0.5, 9.0),
    ("Trolley5", "base:shopping_trolley", BACK, 24.0, 0.5, 26.0),
    # the anchor store: shelving along the back and the west side, checkouts by the door
    ("StoreShelf1", "base:shelf", ID, -37.0, 0.9, -34.0),
    ("StoreShelf2", "base:shelf", ID, -34.0, 0.9, -34.0),
    ("StoreShelf3", "base:shelf", ID, -31.0, 0.9, -34.0),
    ("StoreShelf4", "base:shelf", ID, -25.0, 0.9, -34.0),
    ("StoreShelf5", "base:shelf", ID, -22.0, 0.9, -34.0),
    ("StoreShelf6", "base:shelf", LEFT, -38.6, 0.9, -24.0),
    ("StoreShelf7", "base:shelf", LEFT, -38.6, 0.9, -20.0),
    ("Checkout1", "base:counter", ID, -34.0, 0.5, -16.0),
    ("Checkout2", "base:counter", ID, -31.5, 0.5, -16.0),
    ("Checkout3", "base:counter", ID, -24.5, 0.5, -16.0),
    ("Checkout4", "base:counter", ID, -22.0, 0.5, -16.0),
    # the concourse
    ("Bench1", "base:bench", ID, -9.0, 0.4, -18.0),
    ("Bench2", "base:bench", ID, 6.0, 0.4, -32.0),
    ("ConcourseBin", "base:trash_can", ID, -6.0, 0.4, -14.0),
    # the units: shelves at the back, a counter by each door
    ("UnitShelf1", "base:shelf", ID, 18.3, 0.9, -28.0),
    ("UnitShelf2", "base:shelf", ID, 27.0, 0.9, -28.0),
    ("UnitShelf3", "base:shelf", ID, 35.7, 0.9, -28.0),
    ("UnitCounter1", "base:counter", ID, 16.0, 0.5, -16.0),
    ("UnitCounter2", "base:counter", ID, 24.6, 0.5, -16.0),
    ("UnitCounter3", "base:counter", ID, 33.3, 0.5, -16.0),
    ("WalkwayBin", "base:trash_can", ID, 22.6, 0.4, -10.0),
    # the service yard
    ("Dumpster1", "base:dumpster", ID, 18.0, 0.7, -40.0),
    ("Dumpster2", "base:dumpster", ID, 21.5, 0.7, -40.0),
    ("Crate1", "base:crate", ID, 33.0, 0.4, -40.5),
    ("Crate2", "base:crate", ID, 34.2, 0.4, -40.5),
    ("Crate3", "base:crate", ID, 33.6, 1.2, -40.5),
    ("YardBarrel", "base:barrel", ID, 37.5, 0.5, -40.8),
]
LIGHTS = [  # (name, (x, y, z), colour, energy, reach)
    ("RoomLightHallWest", (-9, 6.0, -24), "1, 0.97, 0.9", 2.0, 15.0),
    ("RoomLightHallEast", (7, 6.0, -24), "1, 0.97, 0.9", 2.0, 15.0),
    ("RoomLightStoreWest", (-34, 6.5, -24), "0.95, 0.98, 1", 2.0, 15.0),
    ("RoomLightStoreEast", (-22, 6.5, -24), "0.95, 0.98, 1", 2.0, 15.0),
    ("RoomLightUnit1", (18.3, 4.5, -22), "1, 0.95, 0.85", 1.4, 9.0),
    ("RoomLightUnit2", (27.0, 4.5, -22), "1, 0.95, 0.85", 1.4, 9.0),
    ("RoomLightUnit3", (35.7, 4.5, -22), "1, 0.95, 0.85", 1.4, 9.0),
    ("PortalLight", (-1, 5.5, -7.5), "1, 0.5, 0.75", 1.2, 9.0),
    ("SignLightEast", (37.2, 8.0, 37), "1, 0.45, 0.7", 1.4, 8.0),
    ("SignLightWest", (34.8, 8.0, 37), "1, 0.45, 0.7", 1.4, 8.0),
]


def main():
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd"), ("paint", "res://core/blocks/paint.gd"),
                      ("glow", "res://core/blocks/glow.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    for rid in ("hall", "anchor", "units", "yard", "sign"):
        w('[ext_resource type="PackedScene" path="res://mods/base/models/mall_%s.glb" id="%s"]' % (rid, rid))
    w('')
    w('[node name="mall" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Shopping mall"')
    w('ground_color = Color(0.25, 0.25, 0.26, 1)')
    w('street_fill = 0.2')
    w('street_kinds = {"base:sign": 1, "base:trolley_bay": 1, "base:bin": 1}')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for name, rid, at, roles, height in (("Hall", "hall", HALL, '{"neon": %s, "neon_edge": %s}' % (PINK, AMBER), 12.2),
                                         ("Anchor", "anchor", ANCHOR, '{"neon_mart": %s}' % RED, 11.4),
                                         ("Units", "units", UNITS, '{"neon_unit": %s}' % WHITE, 7.0)):
        w('[node name="%s" type="Node3D" parent="Buildings"]' % name)
        w('transform = ' + ID % at)
        w('script = ExtResource("glow")')
        w('roles = %s' % roles)
        w('metadata/pad = "mall"')
        w('metadata/walk_in = true')
        w('metadata/height = %s\n' % height)
        w('[node name="Model" parent="Buildings/%s" instance=ExtResource("%s")]\n' % (name, rid))
    w('[node name="Yard" parent="Buildings" instance=ExtResource("yard")]')
    w('transform = ' + ID % YARD)
    w('metadata/pad = "mall"')
    w('metadata/walk_in = true')
    w('metadata/height = 2.5\n')
    w('[node name="Sign" type="Node3D" parent="."]')
    w('transform = ' + ID % SIGN)
    w('script = ExtResource("glow")')
    w('roles = {"neon": %s, "neon_edge": %s}' % (PINK, AMBER))
    w('metadata/pad = false\n')
    w('[node name="Model" parent="Sign" instance=ExtResource("sign")]\n')
    w('[node name="Lights" type="Node3D" parent="."]\n')
    for name, at, colour, energy, reach in LIGHTS:
        w('[node name="%s" type="OmniLight3D" parent="Lights"]' % name)
        w('transform = ' + ID % at)
        w('light_color = Color(%s, 1)' % colour)
        w('light_energy = %s' % energy)
        w('omni_range = %s\n' % reach)
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    for i, (x, z) in enumerate(LAMPS):
        w('[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (i + 1))
        w('transform = ' + ID % (x, 0, z))
        w('script = ExtResource("lamp")\n')
    w('[node name="Paint" type="Node3D" parent="."]\n')
    lines = bay_lines()
    n = 0
    for z, _ in ROWS:
        for x in lines:
            n += 1
            w('[node name="Bay%d" type="Node3D" parent="Paint"]' % n)
            w('transform = ' + ID % (x, 0, z))
            w('script = ExtResource("paint")')
            w('size = Vector2(0.12, 5.4)\n')
    w('[node name="Vehicles" type="Node3D" parent="."]\n')
    for i, (row, bay, kind, colour) in enumerate(CARS):
        z, turn = ROWS[row]
        x = lines[bay] + BAY / 2
        w('[node name="Car%d" type="Node3D" parent="Vehicles"]' % (i + 1))
        w('transform = ' + turn % (x, 0.3, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"' % kind)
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
    print("wrote %s (%d bay lines, %d cars, %d things)" % (os.path.relpath(OUT, os.path.join(HERE, "..")), n, len(CARS), len(PROPS)))


if __name__ == "__main__":
    main()
