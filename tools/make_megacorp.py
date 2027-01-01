"""Writes the two Megacorp blocks (item 271; walaby, 2026-12-08: "maybe there's a megacorp called
Megacorp and their logo is an M inside of a circle"; "a big retail store thats like mega mart or
something, maybe they have a big tower downtown and a lot of people work there"):

    mods/base/blocks/mega_mart.tscn        block kind mega_mart: the big store and its car park
    mods/base/blocks/megacorp_tower.tscn   block kind megacorp_tower: the head office downtown

    python tools/make_megacorp.py

The models are art/megacorp.py's (python art/build.py megacorp), in the brand's colours from
mods/base/brands/megacorp.json. This script only places them and the blocks' things: change the
numbers here and run it, do not hand-edit the scenes. Block metres: x east, z south, the kerb
43 m from the middle; the street the block fronts is to the south. tools/megacorp.gd checks the
layout below, and tools/make_region.py puts the blocks on the map.

Mega Mart:
  - the store at (0, -22), 64 x 36 m, its front at z -4, its 4 m doorway at x 0 under a canopy,
    bollards at z +1; the mark and MEGA MART lit over the door;
  - the car park from the front to the street: three rows of bays (the walk from the street to
    the door, x -3 to 3, left clear), lot lamps, parked cars, trolleys;
  - the pylon by the kerb at (37, 37), the mark lit on top; a billboard at (-36, 38) facing
    the street; two Megacorp vans parked by the goods door on the store's east side.
The Megacorp tower:
  - the tower at (0, -10), 28 x 28 m, its lobby's front at z +4 with a 3 m doorway at x 0; the
    crown's marks and its ring lit, the mast's red light;
  - a plaza to the street: the stone MEGACORP sign at (-14, 26), benches, lamps, a billboard at
    (32, 36), two cars at the drop-off, a Megacorp van behind the tower.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"       # a half turn
LEFT = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"        # a quarter turn

WHITE = "Color(1, 1, 1, 1)"
GOLD = "Color(1, 0.74, 0.25, 1)"
RED = "Color(1, 0.16, 0.12, 1)"
WINDOW = "Color(0.42, 0.36, 0.26, 1)"         # the lit offices: dim, so they read as rooms, not signs
MARK_GLOW = '{"neon_mark": %s, "neon_ring": %s, "neon_word": %s}' % (WHITE, GOLD, WHITE)

# --- Mega Mart.
STORE = (0, 0, -22)
STORE_FRONT_Z = -4.0
PYLON = (37, 0, 37)
MART_BILLBOARD = (-36, 0, 38)
VANS = [(37.5, 0, -35.0), (37.5, 0, -24.0)]
BAY = 2.8
LINE = 0.12                                             # a painted line's width
ROWS = [(6.0, BACK), (20.0, BACK), (25.4, ID)]          # bay rows' middles; the cars' facing (BACK: nose to the store)
# The ways in for cars: (name, x, z, width, painted). The street on the east side is the store's own road (the map's "store_roads",
# walaby, 2027-01-01: one entrance with a stoplight, and a side street made into the access road). Off it one way in, into the
# aisle between the first two rows, and the yard by the goods door, where the delivery truck stops.
DRIVEWAYS = [("East", 43.0, 13.0, 8.0, True), ("Yard", 43.0, -22.0, 28.0, False)]
# The road's far end: a gate for the trucks (5.2 m), and the hedges along the store's edge, 5 m each: (x, z, turned a quarter).
# The gaps, by the store's back corner and the gate's east post, are for people on foot and too narrow for a car at the gate.
TRUCK_GATE = (52.5, 0, -38.4)
GATE_BED = (36.1, -38.4, 5.8, 1.2)                       # the grass they stand on inside the lot (x, z, size); past its edge the ground is grass already
HEDGES = [(36.0, -38.4, 0), (41.0, -38.4, 0), (46.0, -38.4, 0), (42.3, -3.2, 1), (42.3, 3.6, 1), (42.3, 24.0, 1), (42.3, 29.0, 1), (42.3, 34.0, 1)]
WALK = (-3.0, 3.0)                                      # the walk from the street to the door, left clear
MART_LAMPS = [(-40.5, 6), (-40.5, 22), (40.5, 6), (40.5, 22), (-18, 33), (18, 33)]
MART_CARS = [  # (row index, bay number counted from the west, kind, colour)
    (0, 2, "base:sedan", "0.62, 0.62, 0.6"), (0, 10, "base:pickup", "0.42, 0.08, 0.12"),
    (0, 17, "base:sedan", "0.15, 0.2, 0.38"), (1, 4, "base:van", "0.9, 0.9, 0.88"),
    (1, 21, "base:sedan", "0.85, 0.6, 0.1"), (2, 13, "base:sedan", "0.1, 0.1, 0.11"),
]
MART_THINGS = [  # (name, thing, transform, x, y, z)
    ("Trolley1", "base:shopping_trolley", ID, 13.0, 0.5, -2.4),
    ("Trolley2", "base:shopping_trolley", ID, 13.0, 0.5, -1.3),
    ("Trolley3", "base:shopping_trolley", LEFT, -14.0, 0.5, 13.0),
    ("Trolley4", "base:shopping_trolley", BACK, 22.0, 0.5, 30.0),
    ("DoorBinWest", "base:trash_can", ID, -12.0, 0.4, -2.0),
    ("DoorBinEast", "base:trash_can", ID, 15.5, 0.4, -2.0),
]
MART_LIGHTS = [  # (name, (x, y, z), colour, energy, reach)
    ("FloorLight1", (-24, 8.5, -22), "0.96, 0.98, 1", 2.0, 20.0),
    ("FloorLight2", (-8, 8.5, -22), "0.96, 0.98, 1", 2.0, 20.0),
    ("FloorLight3", (8, 8.5, -22), "0.96, 0.98, 1", 2.0, 20.0),
    ("FloorLight4", (24, 8.5, -22), "0.96, 0.98, 1", 2.0, 20.0),
    ("CanopyLight", (0, 3.6, -1.5), "1, 0.95, 0.85", 1.2, 9.0),
]

# --- The Megacorp tower.
TOWER = (0, 0, -10)
TOWER_FRONT_Z = 4.0
STONE_SIGN = (-14, 0, 26)
TOWER_BILLBOARD = (32, 0, 36)
TOWER_VAN = (30, 0, -36)
TOWER_LAMPS = [(-22, 16), (22, 16), (-22, 34), (22, 34)]
TOWER_CARS = [((14.0, 0.3, 10.0), "base:sedan", "0.06, 0.06, 0.07"), ((14.0, 0.3, 16.0), "base:sedan", "0.08, 0.12, 0.22")]
TOWER_THINGS = [
    ("Bench1", "base:bench", ID, -8.0, 0.4, 16.0), ("Bench2", "base:bench", ID, 8.0, 0.4, 22.0),
    ("Bench3", "base:bench", ID, -8.0, 0.4, 32.0), ("PlazaBin1", "base:trash_can", ID, -4.0, 0.4, 16.0),
    ("PlazaBin2", "base:trash_can", ID, 5.0, 0.4, 33.0),
]
TOWER_LIGHTS = [
    ("LobbyLightWest", (-7, 4.6, -2), "1, 0.96, 0.88", 1.6, 12.0),
    ("LobbyLightEast", (7, 4.6, -2), "1, 0.96, 0.88", 1.6, 12.0),
    ("DoorLight", (0, 5.0, 5.5), "1, 0.95, 0.85", 1.0, 8.0),
]


def head(w, models, more=()):
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd"), ("paint", "res://core/blocks/paint.gd"),
                      ("glow", "res://core/blocks/glow.gd")) + more:
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    for rid in models:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (rid, rid))
    w('')


def lit_piece(w, parent, name, rid, at, roles, pad, height, walk_in=False, xf=ID):
    w('[node name="%s" type="Node3D" parent="%s"]' % (name, parent))
    w('transform = ' + xf % at)
    w('script = ExtResource("glow")')
    w('roles = %s' % roles)
    w('metadata/pad = %s' % (('"%s"' % pad) if pad else "false"))
    if walk_in:
        w('metadata/walk_in = true')
    w('metadata/height = %s\n' % height)
    w('[node name="Model" parent="%s/%s" instance=ExtResource("%s")]\n' % (parent, name, rid))


def plain_piece(w, parent, name, rid, at, height, xf=ID):
    w('[node name="%s" parent="%s" instance=ExtResource("%s")]' % (name, parent, rid))
    w('transform = ' + xf % at)
    w('metadata/pad = false')
    w('metadata/height = %s\n' % height)


def lights(w, table):
    w('[node name="Lights" type="Node3D" parent="."]\n')
    for name, at, colour, energy, reach in table:
        w('[node name="%s" type="OmniLight3D" parent="Lights"]' % name)
        w('transform = ' + ID % at)
        w('light_color = Color(%s, 1)' % colour)
        w('light_energy = %s' % energy)
        w('omni_range = %s\n' % reach)


def lamps(w, table):
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    for i, (x, z) in enumerate(table):
        w('[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (i + 1))
        w('transform = ' + ID % (x, 0, z))
        w('script = ExtResource("lamp")\n')


def things(w, table):
    w('[node name="Things" type="Node3D" parent="."]\n')
    for name, thing, xf, x, y, z in table:
        w('[node name="%s" type="Node3D" parent="Things"]' % name)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)


def car(w, name, xf, at, kind, colour):
    w('[node name="%s" type="Node3D" parent="Vehicles"]' % name)
    w('transform = ' + xf % at)
    w('script = ExtResource("spawn")')
    w('thing = "%s"' % kind)
    w('use_color = true')
    w('color = Color(%s, 1)\n' % colour)


def driveways(w, ways):
    """Each way in, with a yellow line down its middle inside the lot and a white line across the side that drives out (on the right)."""
    w('[node name="Driveways" type="Node3D" parent="."]\n')
    for name, x, z, width, painted in ways:
        w('[node name="%s" type="Node3D" parent="Driveways"]' % name)
        w('transform = ' + ID % (x, 0, z))
        w('script = ExtResource("driveway")')
        w('width = %s\n' % width)
        if not painted:
            continue
        side = abs(x) > abs(z)
        out = 1 if (x if side else z) > 0 else -1
        right = out if side else -out                       # facing the street, the right hand is this way along the kerb
        for what, off, along, size, colour in (("Middle", 36.9, 0.0, (4.0, 0.14), "0.79, 0.69, 0.22"), ("Stop", 38.7, right * width / 4, (0.4, width / 2 - 0.5), "0.85, 0.85, 0.82")):
            at = (out * off, 0, z + along) if side else (x + along, 0, out * off)
            w('[node name="%s%s" type="Node3D" parent="Driveways"]' % (name, what))
            w('transform = ' + ID % tuple(round(v, 2) for v in at))
            w('script = ExtResource("paint")')
            w('size = Vector2(%s, %s)' % (size if side else size[::-1]))
            w('color = Color(%s, 1)\n' % colour)


def bay_lines():
    xs = []
    x = -38.0
    while x <= WALK[0] + 0.01:
        xs.append(round(x, 2))
        x += BAY
    x = WALK[1]
    while x <= 38.01:
        xs.append(round(x, 2))
        x += BAY
    return xs


def save(name, s):
    path = os.path.join(BLOCKS, name + ".tscn")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    return os.path.relpath(path, os.path.join(HERE, ".."))


def mega_mart():
    s = []
    w = s.append
    head(w, ("mega_mart_store", "mega_mart_sign", "mega_mart_billboard", "megacorp_van", "kit_chain_link_gate"), (("driveway", "res://core/blocks/driveway.gd"),))
    w('[node name="mega_mart" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Mega Mart"')
    w('ground_color = Color(0.25, 0.25, 0.26, 1)')
    w('street_fill = 0.2')
    w('street_kinds = {"base:sign": 1, "base:trolley_bay": 1, "base:bin": 1}')
    w('more = {"street_things": [%s]}' % ", ".join('["base:hedge", %s, %s, %d]' % (x, z, 90 * q) for x, z, q in HEDGES))
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    lit_piece(w, "Buildings", "Store", "mega_mart_store", STORE, MARK_GLOW, "mega_mart", 12.4, walk_in=True)
    w('[node name="Sign" type="Node3D" parent="."]')
    w('transform = ' + ID % PYLON)
    w('script = ExtResource("glow")')
    w('roles = %s' % MARK_GLOW)
    w('metadata/pad = false\n')
    w('[node name="Model" parent="Sign" instance=ExtResource("mega_mart_sign")]\n')
    plain_piece(w, ".", "Billboard", "mega_mart_billboard", MART_BILLBOARD, 9.2)
    w('[node name="Vans" type="Node3D" parent="."]\n')
    for i, at in enumerate(VANS):
        plain_piece(w, "Vans", "Van%d" % (i + 1), "megacorp_van", at, 3.2, xf=BACK)
    plain_piece(w, ".", "TruckGate", "kit_chain_link_gate", TRUCK_GATE, 2.1)
    lights(w, MART_LIGHTS)
    lamps(w, MART_LAMPS)
    w('[node name="Paint" type="Node3D" parent="."]\n')
    # The ground draws 40 rectangles of paint a block (core/square.gd, MAX_PAINT), and a line for each was 78. So each run of
    # bays is one striped rectangle, and its two end lines, which its edge would cut in half, are rectangles of their own.
    lines = bay_lines()
    halves = [[x for x in lines if x < 0], [x for x in lines if x > 0]]
    n = 0
    for z, _ in ROWS:
        for half in halves:
            west, east = half[0], half[-1]
            for x, wide, striped in ((west, LINE, False), (east, LINE, False), ((west + east) / 2, east - west, True)):
                n += 1
                w('[node name="Bay%d" type="Node3D" parent="Paint"]' % n)
                w('transform = ' + ID % (round(x, 2), 0, z))
                w('script = ExtResource("paint")')
                w('size = Vector2(%s, 5.4)' % round(wide, 2) + ('' if striped else '\n'))
                if striped:
                    w('stripes = %s\nstripe_width = %s\n' % (BAY, LINE))
    w('[node name="GateBed" type="Node3D" parent="Paint"]')
    w('transform = ' + ID % (GATE_BED[0], 0, GATE_BED[1]))
    w('script = ExtResource("paint")')
    w('size = Vector2(%s, %s)' % GATE_BED[2:])
    w('color = Color(0.373, 0.431, 0.282, 1)\n')             # the map's verge_color, #5f6e48
    driveways(w, DRIVEWAYS)
    w('[node name="Vehicles" type="Node3D" parent="."]\n')
    for i, (row, bay, kind, colour) in enumerate(MART_CARS):
        z, turn = ROWS[row]
        car(w, "Car%d" % (i + 1), turn, (lines[bay] + BAY / 2, 0.3, z), kind, colour)
    things(w, MART_THINGS)
    print("wrote %s (%d bay lines in %d rectangles of paint, %d cars, %d things)" % (save("mega_mart", s), len(lines) * len(ROWS), n, len(MART_CARS), len(MART_THINGS)))


def megacorp_tower():
    s = []
    w = s.append
    head(w, ("megacorp_tower", "megacorp_sign", "megacorp_billboard", "megacorp_van"))
    w('[node name="megacorp_tower" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Megacorp tower"')
    w('ground_color = Color(0.6, 0.59, 0.55, 1)')
    w('street_fill = 0.3')
    w('street_kinds = {"base:bench": 1, "base:bin": 1}')
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    lit_piece(w, "Buildings", "Tower", "megacorp_tower", TOWER,
              '{"neon_mark": %s, "neon_ring": %s, "neon_red": %s, "neon_window": %s}' % (WHITE, GOLD, RED, WINDOW), "megacorp_tower", 118.0, walk_in=True)
    w('[node name="StoneSign" type="Node3D" parent="."]')
    w('transform = ' + ID % STONE_SIGN)
    w('script = ExtResource("glow")')
    w('roles = %s' % MARK_GLOW)
    w('metadata/pad = false\n')
    w('[node name="Model" parent="StoneSign" instance=ExtResource("megacorp_sign")]\n')
    plain_piece(w, ".", "Billboard", "megacorp_billboard", TOWER_BILLBOARD, 9.2)
    plain_piece(w, ".", "Van", "megacorp_van", TOWER_VAN, 3.2, xf=LEFT)
    lights(w, TOWER_LIGHTS)
    lamps(w, TOWER_LAMPS)
    w('[node name="Vehicles" type="Node3D" parent="."]\n')
    for i, (at, kind, colour) in enumerate(TOWER_CARS):
        car(w, "Car%d" % (i + 1), ID, at, kind, colour)
    things(w, TOWER_THINGS)
    print("wrote %s (%d cars, %d things)" % (save("megacorp_tower", s), len(TOWER_CARS), len(TOWER_THINGS)))


if __name__ == "__main__":
    mega_mart()
    megacorp_tower()
