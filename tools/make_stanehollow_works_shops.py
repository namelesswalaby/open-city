"""Writes two of Stanehollow's centre blocks (DEVLOG Windows 84, Part 3 and Part 5 items 6 and 7;
the PC's item 54):

  mods/base/blocks/stanehollow_works.tscn   on [71, 55]: the quarry company's office with its
                                            clock, the institute hall, a mason's yard
  mods/base/blocks/stanehollow_shops.tscn   on [72, 55]: the co-op store (walked into), the post
                                            office, two cottages

    python tools/make_stanehollow_works_shops.py

The models are art/stanehollow_works_shops.py's (python art/build.py stanehollow_works_shops),
the cottage art/stanehollow_pub.py's, the walls the dry-stone wall's sets (tools/make_dry_wall.py).
This only places them: change the numbers here and run it, do not hand-edit the scenes.
tools/stanehollow_works.gd checks both and reads its numbers from the same capitals.

Block metres: x east, z south, the kerb 43 m from the middle. The cross is at corner [72, 55]:
  - on [71, 55] it is the block's north-east corner: Quarry Road runs past the north side, Long
    Row past the east. Office and hall front Quarry Road (turned to face north), the office at the
    corner by the cross; the mason's yard to the west, walled in dry stone, a field gateway in its
    north wall, the shed against its south wall, the headstones and blocks in the yard.
  - on [72, 55] it is the block's north-west corner: Pit Lane runs past the north side, Long Row
    past the west. The co-op at the corner by the cross, then the post office, then the two
    cottages, all fronting Pit Lane; the cottages' gardens walled behind them.
Each carries one lamp, at its corner by the cross ("lamps only at the cross"), and
"pavement_ring": false (stone flags, as the pub: Windows 86, Claudia 21:46).
"""
import os

import night_glass_tscn

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a wall piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's front (its +z) turned to face north
PIECE = 5.0

# --- the works, on [71, 55]
OFFICE = (24.0, 0, -34.0)              # the office's zero (the middle of its front face), turned to face north
HALL = (4.0, 0, -34.0)
MASON_YARD = (-35.0, -10.0, -36.0, -11.0)   # the yard's walls: west x, east x, north z, south z
MASON_GATE_X = -17.5                   # the field gateway in the north wall
SHED = (-24.0, 0, -16.0)               # the shed, open to the north (to the yard)
STONES = (-27.0, 0, -24.0)             # the headstones' front row's middle
WORKS_LAMP = (37.5, -37.5)             # off the paving: at 40 J6 (core/square.gd, kept_off_way) took it away (Windows 112)

# --- the shops, on [72, 55]
COOP = (-24.0, 0, -34.0)
POST_OFFICE = (-8.0, 0, -34.0)
SHOP_COTTAGES = [(4.0, 0, -34.0), (10.0, 0, -34.0)]
GARDENS = (1.0, 16.0, -14.0)           # the cottages' gardens: west x, east x, back z (from the fronts' backs)
# item 217 (walaby and a playtester at night, 2026-12-07: "there aren't any street lights here"): one more lamp each,
# along the street arm it fronts, halfway out: x, z, and the basis's rows round the upright (the arm, +z, over the street).
WORKS_STREET_LAMP = (37.5, 12.5, "0, 0, 1, 0, 1, 0, -1", "0")        # the south arm of the north-south street, the arm east
SHOPS_STREET_LAMP = (12.5, -37.5, "-1, 0, 0, 0, 1, 0, 0", "-1")       # the east arm of Quarry Road, the arm north
SHOPS_LAMP = (-37.5, -37.5)            # (the same)


def works_walls():
    out = []
    wx, ex, nz, sz = MASON_YARD
    for k in range(int((ex - wx) / PIECE)):
        x = wx + PIECE * (k + 0.5)
        gate = x == MASON_GATE_X
        out.append(("YardGate" if gate else "YardNorth%d" % (k + 1), "dry_wall_gateposts" if gate else "dry_wall", ID, (x, 0, nz)))
        out.append(("YardSouth%d" % (k + 1), "dry_wall", ID, (x, 0, sz)))
    for k in range(int((sz - nz) / PIECE)):
        z = nz + PIECE * (k + 0.5)
        out.append(("YardWest%d" % (k + 1), "dry_wall", TURN, (wx, 0, z)))
        out.append(("YardEast%d" % (k + 1), "dry_wall", TURN, (ex, 0, z)))
    return out


def shops_walls():
    out = []
    wx, ex, bz = GARDENS
    for k in range(int((ex - wx) / PIECE)):
        out.append(("GardenBack%d" % (k + 1), "dry_wall", ID, (wx + PIECE * (k + 0.5), 0, bz)))
    for k in range(int((-27.5 - bz) / -PIECE)):          # the east wall, from the cottages' backs (z -27.5) to the back wall
        out.append(("GardenEast%d" % (k + 1), "dry_wall", TURN, (ex, 0, bz - PIECE * (k + 0.5))))
    return out


WORKS_PROPS = [  # (name, thing, transform, x, y, z)
    ("YardCrate1", "base:crate", ID, -32.0, 0.4, -14.5),
    ("YardCrate2", "base:crate", ID, -32.0, 0.4, -16.0),
    ("YardPlank1", "base:plank", ID, -14.0, 0.1, -30.0),
    ("HallBench1", "base:bench", ID, 1.0, 0.45, -35.5),
    ("HallBench2", "base:bench", ID, 7.0, 0.45, -35.5),
    ("OfficeBench", "base:bench", ID, 28.0, 0.45, -35.5),
]
SHOPS_PROPS = [
    ("CoopShelf1", "base:shelf", TURN, -30.0, 0.0, -31.0),
    ("CoopShelf2", "base:shelf", TURN, -30.0, 0.0, -28.0),
    ("CoopShelf3", "base:shelf", TURN, -18.0, 0.0, -31.0),
    ("CoopCrate1", "base:crate", ID, -19.0, 0.4, -27.5),
    ("CoopBarrel", "base:barrel", ID, -29.5, 0.5, -25.5),
    ("FrontBench", "base:bench", ID, -14.5, 0.45, -35.5),
    ("GardenBench", "base:bench", ID, 8.0, 0.45, -20.0),
]


def write(name, title, about, models, buildings, walls, room_lights, lamp, props, street_lamp=None):
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    w(night_glass_tscn.EXT)
    for rid, model in models:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, rid))
    for piece in sorted({p for _, p, _, _ in walls}):
        w('[ext_resource type="PackedScene" path="res://mods/base/sets/%s.tscn" id="%s"]' % (piece, piece))
    w('')
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "%s"' % title)
    w('ground_color = Color(0.36, 0.38, 0.32, 1)')
    w('more = {"pavement_ring": false}')
    w('metadata/_about = "%s Written by tools/make_stanehollow_works_shops.py: do not edit by hand."' % about)
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for node, rid, at, height, walk_in in buildings:
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, rid))
        w('transform = ' + BACK % at)
        w('metadata/pad = "stanehollow"')
        if walk_in:
            w('metadata/walk_in = true')
        w('metadata/height = %s\n' % height)
        night_glass_tscn.child(w, "Buildings/" + node, share=0.7 if walk_in else 0.45)   # the shop that is open of an evening, more
    if name == "stanehollow_works":           # the mason's shed (8 x 5 m: the city counts it a building) and his stones (2.5 m deep: not one)
        w('[node name="Yard" type="Node3D" parent="."]\n')
        w('[node name="MasonShed" parent="Yard" instance=ExtResource("shed")]')
        w('transform = ' + BACK % SHED + '\n')
        w('[node name="MasonStones" parent="Yard" instance=ExtResource("stones")]')
        w('transform = ' + ID % STONES + '\n')
    w('[node name="Walls" type="Node3D" parent="."]\n')
    for node, piece, xf, at in walls:
        w('[node name="%s" parent="Walls" instance=ExtResource("%s")]' % (node, piece))
        w('transform = ' + xf % at + '\n')
    if room_lights:
        w('[node name="Lights" type="Node3D" parent="."]\n')
        for node, at in room_lights:
            w('[node name="%s" type="OmniLight3D" parent="Lights"]' % node)
            w('transform = ' + ID % at)
            w('light_color = Color(1, 0.9, 0.72, 1)')
            w('light_energy = 1.3')
            w('omni_range = 10.0\n')
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    w('[node name="LampCross" type="Node3D" parent="Lamps"]')
    w('transform = ' + ID % (lamp[0], 0, lamp[1]))
    w('script = ExtResource("lamp")\n')
    if street_lamp:                     # (item 217: one more along its street, its arm over it)
        w('[node name="LampStreet" type="Node3D" parent="Lamps"]')
        w('transform = Transform3D(%s, 0, %s, %s, 0, %s)' % (street_lamp[2], street_lamp[3], street_lamp[0], street_lamp[1]))
        w('script = ExtResource("lamp")\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for node, thing, xf, x, y, z in props:
        w('[node name="%s" type="Node3D" parent="Things"]' % node)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    out = os.path.join(BLOCKS, name + ".tscn")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s (%d buildings, %d wall pieces, %d things)" % (os.path.relpath(out, os.path.join(HERE, "..")), len(buildings), len(walls), len(props)))


def main():
    write("stanehollow_works", "The Quarry Company's Office",
          "Stanehollow, [71, 55]: the quarry company's office with its clock, the institute hall, a mason's yard (DEVLOG Windows 84, Part 3).",
          [("office", "stone_office"), ("hall", "stone_hall"), ("shed", "mason_shed"), ("stones", "mason_stones")],
          [("Office", "office", OFFICE, 8.6, False), ("Hall", "hall", HALL, 9.3, False)],
          works_walls(), [], WORKS_LAMP, WORKS_PROPS, WORKS_STREET_LAMP)
    write("stanehollow_shops", "The Co-op",
          "Stanehollow, [72, 55]: the co-op store (walked into), the post office, two cottages (DEVLOG Windows 84, Part 3).",
          [("coop", "stone_coop"), ("post", "stone_post_office"), ("cottage", "stone_cottage")],
          [("Coop", "coop", COOP, 7.5, True), ("PostOffice", "post", POST_OFFICE, 7.8, False)]
          + [("Cottage%d" % (i + 1), "cottage", at, 7.1, False) for i, at in enumerate(SHOP_COTTAGES)],
          shops_walls(), [("RoomLightCoop", (COOP[0], 3.2, COOP[2] + 5.0))], SHOPS_LAMP, SHOPS_PROPS, SHOPS_STREET_LAMP)


if __name__ == "__main__":
    main()
