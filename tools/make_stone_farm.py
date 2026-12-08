"""Writes Stanehollow's farm and its walled fields (DEVLOG Windows 84, Part 3 and Part 5 item 8;
the PC's item 55):

  mods/base/blocks/stone_farm.tscn    the hill farm on [70, 55]: the farmhouse, the barn, the walled
                                      yard and a stile
  mods/base/blocks/walled_field.tscn  one scene on the town's four corner squares, [70, 53],
                                      [73, 53], [70, 56], [73, 56]: a field walled in dry stone, a
                                      field barn, a gate (turned on the map by TOWN_PLANS' "turns"
                                      in tools/make_region.py, so each gate faces the town)

    python tools/make_stone_farm.py

The models are art/stone_farm.py's (python art/build.py stone_farm); the walls are the dry-stone
wall's sets (art/dry_wall.py, tools/make_dry_wall.py). This only places them: change the numbers
here and run it, do not hand-edit the scenes. tools/stone_farm.gd checks them with the same numbers.

Block metres: x east, z south, the square's edge 50 m from the middle.

The farm: on [70, 55] Quarry Road (the west arm, a main street) runs past the block's north side.
  - The farmhouse stands back from the road at the west, its front and porch to the road, a small
    walled garden before it with a gateway at its path.
  - East of it the yard, walled in dry stone all round: a field gateway in its north wall off the
    road, a stile in its south wall to the land behind.
  - The barn stands across the yard's back, its cart doorway facing the gateway, so a car turned in
    off the road drives straight into it.
The fields: no street passes the corner squares ("roads": false), so a field is the whole square
walled round, its gateway in the middle of its south wall (towards the town on the north corners;
the south corners are turned half round), a stile in the north wall, a field barn in its north-east
part with its doorway to the south.
One lamp, a lantern by the farm's gateway onto Quarry Road (FARM_LAMP; item 217, 2026-12-07: "there aren't any
street lights here"); the fields none. "pavement_ring": false, "roads": false.
"""
import os

import night_glass_tscn

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a wall piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's front (its +z) turned to face north
PIECE = 5.0

# --- The farm.
HOUSE = (-22.0, 0, -32.0)              # the farmhouse's front middle (BACK: it faces the road, the house to the south)
GARDEN = (-30.0, -10.0, -40.0, -25.0)  # the garden's walls: west x, east x (the yard's west wall), north z, the house's back z
GARDEN_GATE_X = -22.5                  # the garden's gateway, before the door
YARD = (-10.0, 30.0, -40.0, 0.0)       # the yard's walls: west x, east x, north z, south z
YARD_GATE_X = 12.5                     # the field gateway in the yard's north wall
STILE_X = -2.5                         # the stile in the yard's south wall
FARM_LAMP = (16.5, -38.0)              # a lantern just inside the yard, east of its gateway, its arm over the wall to the road (item 217)
BARN = (12.5, 0, -10.0)               # the barn's front middle (BACK: its doorway faces the gateway; it runs to z -1)

# --- The field.
FIELD = 42.5                           # the field's walls, this far from the middle each way
FIELD_GATE_X = 0.0                     # the gateway in the south wall
FIELD_STILE_X = -20.0                  # the stile in the north wall
FIELD_BARN = (22.0, 0, -15.0)          # the field barn's front middle (ID: its doorway to the south, the barn to z -20)


def run(a, b, fixed, along_x, gate=None, stile=None, prefix="Wall"):
    """5 m pieces from a to b along one line; the piece whose middle is at gate (stile) is that set."""
    out = []
    for k in range(int(round((b - a) / PIECE))):
        c = a + PIECE * (k + 0.5)
        name, piece = "%s%d" % (prefix, k + 1), "dry_wall"
        if gate is not None and abs(c - gate) < 0.01:
            name, piece = prefix + "Gate", "dry_wall_gateposts"
        elif stile is not None and abs(c - stile) < 0.01:
            name, piece = prefix + "Stile", "dry_wall_stile"
        out.append((name, piece, ID if along_x else TURN, (c, 0, fixed) if along_x else (fixed, 0, c)))
    return out


def farm_walls():
    gw, ge, gn, gs = GARDEN
    yw, ye, yn, ys = YARD
    return (run(gw, ge, gn, True, gate=GARDEN_GATE_X, prefix="GardenNorth") + run(gn, gs, gw, False, prefix="GardenWest")
            + run(yw, ye, yn, True, gate=YARD_GATE_X, prefix="YardNorth") + run(yw, ye, ys, True, stile=STILE_X, prefix="YardSouth")
            + run(yn, ys, yw, False, prefix="YardWest") + run(yn, ys, ye, False, prefix="YardEast"))


def field_walls():
    f = FIELD
    return (run(-f, f, f, True, gate=FIELD_GATE_X, prefix="South") + run(-f, f, -f, True, stile=FIELD_STILE_X, prefix="North")
            + run(-f, f, -f, False, prefix="West") + run(-f, f, f, False, prefix="East"))


FARM_PROPS = [  # (name, thing, transform, x, y, z)
    ("PorchBench", "base:bench", ID, -17.0, 0.45, -35.5),
    ("YardBarrel1", "base:barrel", ID, 26.0, 0.5, -36.0),
    ("YardBarrel2", "base:barrel", ID, 27.2, 0.5, -36.0),
    ("YardCrate1", "base:crate", ID, 26.0, 0.4, -16.0),
    ("YardCrate2", "base:crate", ID, 26.0, 1.2, -16.0),
    ("YardTire", "base:tire", ID, -6.0, 0.4, -20.0),
    ("YardPlank", "base:plank", ID, -5.0, 0.1, -30.0),
]
FIELD_PROPS = [
    ("BarnCrate", "base:crate", ID, 27.5, 0.4, -14.0),
    ("BarnBarrel", "base:barrel", ID, 16.5, 0.5, -14.0),
]


def header(w, name, title, about, models):
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"), ("lamp", "res://core/blocks/lamp.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    w(night_glass_tscn.EXT)
    for rid, model in models:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, rid))
    for piece in ("dry_wall", "dry_wall_gateposts", "dry_wall_stile"):
        w('[ext_resource type="PackedScene" path="res://mods/base/sets/%s.tscn" id="%s"]' % (piece, piece))
    w('')
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "%s"' % title)
    w('ground_color = Color(0.36, 0.38, 0.32, 1)')
    w('more = {"pavement_ring": false, "roads": false}')
    w('metadata/_about = "%s Written by tools/make_stone_farm.py: do not edit by hand."' % about)
    w('')


def building(w, name, rid, xf, at, height, walk_in):
    w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (name, rid))
    w('transform = ' + xf % at)
    w('metadata/pad = "stanehollow"')
    if walk_in:
        w('metadata/walk_in = true')
    w('metadata/height = %s\n' % height)
    if rid == "house":
        night_glass_tscn.child(w, "Buildings/" + name, share=0.6)


def tail(w, walls, props):
    w('[node name="Walls" type="Node3D" parent="."]\n')
    for name, piece, xf, at in walls:
        w('[node name="%s" parent="Walls" instance=ExtResource("%s")]' % (name, piece))
        w('transform = ' + xf % at + '\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for name, thing, xf, x, y, z in props:
        w('[node name="%s" type="Node3D" parent="Things"]' % name)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)


def save(name, s):
    path = os.path.join(BLOCKS, name + ".tscn")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    return os.path.relpath(path, os.path.join(HERE, ".."))


def main():
    s = []
    w = s.append
    header(w, "stone_farm", "Stanehollow Farm", "Stanehollow, [70, 55]: the hill farm, its house, barn, walled yard and stile (DEVLOG Windows 84, Part 3).",
           (("house", "stone_farmhouse"), ("barn", "stone_barn")))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    building(w, "Farmhouse", "house", BACK, HOUSE, 7.6, False)
    building(w, "Barn", "barn", BACK, BARN, 7.8, True)
    w('[node name="Lights" type="Node3D" parent="."]\n')
    w('[node name="RoomLightBarn" type="OmniLight3D" parent="Lights"]')       # a warm light under the barn's roof, as the chapel's
    w('transform = ' + ID % (BARN[0], 4.2, BARN[2] + 4.5))
    w('light_color = Color(1, 0.86, 0.62, 1)')
    w('light_energy = 1.0')
    w('omni_range = 10.0\n')
    w('[node name="Lamps" type="Node3D" parent="."]\n')         # (item 217: the farm's lantern by its gateway lights Quarry Road)
    w('[node name="LampGate" type="Node3D" parent="Lamps"]')
    w('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, 0, %s)' % FARM_LAMP)
    w('script = ExtResource("lamp")\n')
    tail(w, farm_walls(), FARM_PROPS)
    print("wrote %s (%d wall pieces, %d things)" % (save("stone_farm", s), len(farm_walls()), len(FARM_PROPS)))

    s = []
    w = s.append
    header(w, "walled_field", "Walled Field", "Stanehollow's four corner squares: a field walled in dry stone, a field barn, a gate (DEVLOG Windows 84, Part 3).",
           (("barn", "field_barn"),))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    building(w, "FieldBarn", "barn", ID, FIELD_BARN, 5.4, True)
    tail(w, field_walls(), FIELD_PROPS)
    print("wrote %s (%d wall pieces, %d things)" % (save("walled_field", s), len(field_walls()), len(FIELD_PROPS)))


if __name__ == "__main__":
    main()
