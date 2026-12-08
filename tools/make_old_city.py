"""Writes the old city's block scenes, in Stanehollow's stone (the PC's item 277; walaby, 2026-12-08:
"in many of the civic buildings and downtown apartments would be made of stone and would be old"):

  mods/base/blocks/circle_fronts.tscn      the Circle's fronts (1831 to 1846, listed 1964): a square
        ringed by stone-and-render fronts of three to five floors over an open arcade, shops behind it,
        a paved yard in the middle. The two quarters of the Circle the towers did not take.
  mods/base/blocks/statehouse_square.tscn  stone public buildings with columns (1839 to 1852): a
        columned hall facing each of two streets, back to back across a paved yard.
  mods/base/blocks/clerks_rows.tscn        Clerks' Rows (1840 to 1855): three terraces facing each
        of two streets, three floors over a basement, railings along the areas; gardens behind.
  mods/base/blocks/ditch_walk.tscn         Ditch Walk (1908 to 1924): two public buildings of stone
        below and brick above, back to back, trees before them.

    python tools/make_old_city.py

The models are art/old_city.py's (python art/build.py old_city). The wear of each building, "new" or
"old", is chosen below in WEAR (the Plat is listed and kept up, so none is derelict: mostly old, with
a front or a hall cleaned now and then). Where the blocks go is PLAT in tools/make_region.py.

Block metres: x east, z south, the square's edge at +-50, the pavement ring inside it to +-36 (the
towers block's buildings reach +-35): the buildings' fronts stand at +-36.
"""
import os

import night_glass_tscn

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"           # the model's front (+z) to the south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # to the north
EAST = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # to the east
WEST = "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)"       # to the west
FACING = {"north": BACK, "south": ID, "east": EAST, "west": WEST}
EDGE = 36.0

# The wear of each building on each block, in the order the block lists them.
WEAR = {
    "circle_fronts": ["old", "old", "new", "old"],          # north, south, east, west
    "statehouse_square": ["old", "new"],                    # the north hall, the south
    "clerks_rows": ["old", "old", "new", "old", "old", "old"],
    "ditch_walk": ["old", "old"],
}
HEIGHT = {"city_fronts_72": 20.0, "city_fronts_36": 17.0, "city_hall": 19.5, "city_library": 15.8, "city_terrace": 13.5}


def write(name, title, about, ground, buildings, trees=(), benches=()):
    """buildings: [(node, model, wear, facing, x, z)]."""
    models = sorted({"%s_%s" % (m, wr) for _, m, wr, _, _, _ in buildings})
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    w('[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]')
    w('[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]')
    w(night_glass_tscn.EXT)
    for m in models:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m))
    w('')
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "%s"' % title)
    w('ground_color = %s' % ground)
    w('street_fill = 0.4')
    w('street_kinds = {"base:bench": 1, "base:bin": 1}')
    if trees:
        scatter = ", ".join('{"kind": "tree", "count": 1, "area": [%s, %s, %s, %s], "gap": 1, "seed": %d, "models": ["models/tree_oak.glb"], '
                            '"leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [6.5, 8.5]}' % (x - 0.05, z - 0.05, x + 0.05, z + 0.05, i + 1)
                            for i, (x, z) in enumerate(trees))
        w('more = {"scatter": [%s]}' % scatter)
    w('metadata/_about = "%s Written by tools/make_old_city.py: do not edit by hand."\n' % about)
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for node, model, wear, facing, x, z in buildings:
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s_%s")]' % (node, model, wear))
        w('transform = ' + FACING[facing] % (x, 0, z))
        w('metadata/height = %s\n' % HEIGHT[model])
        night_glass_tscn.child(w, "Buildings/" + node, share=0.35, role="dark")
    if benches:
        w('[node name="Things" type="Node3D" parent="."]\n')
    for i, (x, z, kind) in enumerate(benches):
        w('[node name="Thing%d" type="Node3D" parent="Things"]' % (i + 1))
        w('transform = ' + ID % (x, 0.4, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % kind)
    with open(os.path.join(BLOCKS, name + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s))
    print(name, len(buildings), "buildings")


ww = WEAR["circle_fronts"]
write("circle_fronts", "The Circle's fronts",
      "The Circle's stone fronts (1831 to 1846; listed 1964): three to five floors of Stanehollow stone and render over an open arcade, "
      "shops behind it, flats and offices over (DEVLOG, the PC's item 277).",
      "Color(0.55, 0.53, 0.5, 1)",
      [("North", "city_fronts_72", ww[0], "north", 0, -EDGE), ("South", "city_fronts_72", ww[1], "south", 0, EDGE),
       ("East", "city_fronts_36", ww[2], "east", EDGE, 0), ("West", "city_fronts_36", ww[3], "west", -EDGE, 0)],
      benches=[(-6.0, 0.0, "base:bench"), (6.0, 0.0, "base:trash_can")])

ww = WEAR["statehouse_square"]
write("statehouse_square", "Statehouse Square",
      "Statehouse Square (1839 to 1852; the Quarter Rule of 1921): stone public buildings with columns, three floors and an attic, "
      "back to back across a paved yard (DEVLOG, the PC's item 277).",
      "Color(0.6, 0.58, 0.54, 1)",
      [("NorthHall", "city_hall", ww[0], "north", 0, -EDGE - 1.0), ("SouthHall", "city_hall", ww[1], "south", 0, EDGE + 1.0)],
      benches=[(-24.0, 0.0, "base:bench"), (24.0, 0.0, "base:bench")])

ww = WEAR["clerks_rows"]
rows = []
for k, x in enumerate((-25.0, 0.0, 25.0)):
    rows.append(("NorthRow%d" % (k + 1), "city_terrace", ww[k], "north", x, -EDGE + 1.8))
    rows.append(("SouthRow%d" % (k + 1), "city_terrace", ww[3 + k], "south", x, EDGE - 1.8))
write("clerks_rows", "Clerks' Rows",
      "Clerks' Rows (1840 to 1855): terraces of three floors over a basement, stone below and render above, iron railings along "
      "the areas, gardens behind; lawyers below, flats above (DEVLOG, the PC's item 277).",
      "Color(0.36, 0.45, 0.3, 1)", rows, trees=[(-20.0, 0.0), (5.0, 3.0), (24.0, -2.0)])

ww = WEAR["ditch_walk"]
write("ditch_walk", "Ditch Walk",
      "Ditch Walk (1908 to 1924): the city's public buildings of the Works years, stone below and brick above, built along the filled "
      "North Ditch (DEVLOG, the PC's item 277).",
      "Color(0.55, 0.53, 0.5, 1)",
      [("NorthHall", "city_library", ww[0], "north", 0, -EDGE), ("SouthHall", "city_library", ww[1], "south", 0, EDGE)],
      trees=[(-26.0, 0.0), (-9.0, 0.0), (9.0, 0.0), (26.0, 0.0)])
