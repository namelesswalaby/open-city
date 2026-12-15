"""Writes the top of Stanehollow's pit, three block scenes (DEVLOG Windows 84, Part 2 and Part 3's
table; Part 5, item 10; the PC's item 58):

  mods/base/blocks/quarry_gate.tscn      on [74, 54]: the gateway, the weighbridge and its hut,
                                         the fence, the start of the haul road
  mods/base/blocks/quarry_crusher.tscn   on [74, 53]: the crusher on its legs, the conveyor's head,
                                         the loading bank and its track, three stone wagons
  mods/base/blocks/quarry_yard.tscn      on [74, 55]: the lorry yard, the lorry shed, the fitting
                                         shop, two tipper lorries

    python tools/make_quarry_works.py

The models are art/quarry_works.py's (python art/build.py quarry_works). This only places them:
change the numbers here and run it, do not hand-edit the scenes. tools/quarry_works.gd checks
all three and reads its numbers from the same capitals.

Block metres: x east, z south, the square's edge 50 m from the middle. None of the three has
streets of its own ("roads": false, no pavement ring): Pit Lane, the map's way, ends at the
gate square's south-west corner (7350, 5450), and the haul road runs east from there along the
gate square's south edge to the rim (Windows 84, Part 2). The pit's rim lies east of these squares
(the Old Hole, item 57). Each square is fenced on its west side, towards the town; the gateway
is in the gate square's fence, where the haul road comes in.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import quarry_machines as qm  # noqa: E402  (P55: the quarry's drive and lever)
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a fence piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's front (its +z) turned to face north
PIECE = 5.0
FENCE_X = -46.0                        # each square's fence, on its west side

# --- the gate, on [74, 54]
HAUL_Z = 44.0                          # the haul road's middle line (10 m wide)
HAUL_PARTS = 4                         # the 100 m road laid as this many lengths, each tilted to the land under
                                       # it (Windows 115: laid flat it stood 0.7 m over the ground at Pit Lane and
                                       # sank 0.6 m under it at the rim, the land rising 1.3 m along it)
GATE_SQUARE = (74, 54)
BOARD_AT = (-2.5, -8.5)                # art/quarry_works.py: the blank board's middle (x, z) from the gateway's middle
GATES = (-46.0, 0, HAUL_Z)            # the gateway's middle (11 m between its posts, along z)
WEIGHBRIDGE = (-24.0, 0, 41.5)         # the deck's middle: on the road's north (inbound) lane
HUT = (-24.0, 0, 37.0)                 # the hut's front face, looking south over the deck
GATE_THINGS = [  # (name, thing, transform, x, y, z)
    ("GateCone1", "base:cone", ID, -40.0, 0.35, 49.0),
    ("GateCone2", "base:cone", ID, -36.0, 0.35, 49.0),
    ("HutBarrel", "base:barrel", ID, -20.5, 0.5, 35.5),
    ("HutBench", "base:bench", ID, -27.5, 0.45, 38.0),
    ("ApronBarrier1", "base:barrier", ID, -10.0, 0.5, 36.0),
    ("ApronCrate", "base:crate", ID, -30.0, 0.4, 20.0),
]

# --- the crusher, on [74, 53]
CRUSHER = (28.0, 0, 0.0)               # between its legs, the track along z through them
WAGONS = [(28.0, 0, 0.0), (28.0, 0, -13.0), (28.0, 0, -18.5)]     # one under the chute, two by the bank
CRUSHER_THINGS = [
    ("BankBarrel1", "base:barrel", ID, 22.0, 0.5, -30.0),
    ("BankBarrel2", "base:barrel", ID, 21.0, 0.5, -30.5),
    ("StairCrate", "base:crate", ID, 12.0, 0.4, 9.0),
    ("TrackTire", "base:tire", ID, 34.0, 0.3, -24.0),
]

# --- the yard, on [74, 55]
SHED = (-12.0, 0, -25.0)               # the lorry shed's open end, facing north onto the haul road
WORKSHOP = (16.0, 0, -22.0)            # the fitting shop's front, facing north
LORRIES = [((6.0, 0, 6.0), ID), ((14.0, 0, 6.0), ID)]             # parked, fronts to the south
YARD_FENCE_Z = 46.0                    # the yard's south fence
YARD_THINGS = [
    ("YardTire1", "base:tire", ID, -24.0, 0.3, -20.0),
    ("YardTire2", "base:tire", ID, -24.0, 0.3, -18.5),
    ("YardBarrel1", "base:barrel", ID, 24.0, 0.5, -12.0),
    ("YardBarrel2", "base:barrel", ID, 25.2, 0.5, -12.0),
    ("YardDumpster", "base:dumpster", ID, 30.0, 0.7, -20.0),
    ("YardCone", "base:cone", ID, -2.0, 0.35, -28.0),
]
# P72 (the night pass): the yard had no light at all at 23:00. Lot lamps (core/blocks/lamp.gd), lit with
# the street's: (node, x, z, yaw of the arm). One at the shed's mouth, one at the shop's front, one by the lorries.
YARD_LAMPS = [("LampShed", -3.0, -31.0, 90.0), ("LampShop", 26.0, -29.0, 90.0), ("LampLorries", 10.0, 16.0, 0.0)]


def west_fence(skip=None):
    """The fence on the square's west side, north to south; `skip` (z0, z1) is left open."""
    out = []
    z = -50.0
    k = 0
    while z + PIECE <= 50.0 + 1e-6:
        mid = z + PIECE / 2
        if skip is None or mid + PIECE / 2 <= skip[0] or mid - PIECE / 2 >= skip[1]:
            k += 1
            out.append(("FenceWest%d" % k, "fence", TURN, (FENCE_X, 0, mid)))
        z += PIECE
    if skip is not None:                       # close the fence right up to the gateway's posts
        if skip[0] > -50.0 and (skip[0] - (-50.0)) % PIECE:
            out.append(("FenceWestToGate", "fence", TURN, (FENCE_X, 0, skip[0] - PIECE / 2)))
    return out


def yard_fence():
    out = west_fence()
    x = FENCE_X
    k = 0
    while x + PIECE <= 50.0 + 1e-6:
        k += 1
        out.append(("FenceSouth%d" % k, "fence", ID, (x + PIECE / 2, 0, YARD_FENCE_Z)))
        x += PIECE
    return out


def haul_road():
    """The haul road's lengths: (node, transform format, at). Each is the 100 m model squeezed to
    100 / HAUL_PARTS along x and turned about z so that its two ends meet the land, which is read
    from the map the way tools/check_earth.py reads it (the corner heights, then the Old Hole's cuts)."""
    import json
    import check_earth as E
    m = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json")))
    land = E.Land(m)
    e = next(w for w in m["earthworks"] if w["name"] == "stanehollow_quarry")
    cell = float(m.get("cell_size", 100))
    ox, oz = GATE_SQUARE[0] * cell, GATE_SQUARE[1] * cell
    part = 100.0 / HAUL_PARTS
    out = []
    for k in range(HAUL_PARTS):
        x0 = -50.0 + part * k
        h0 = E.shaped(land, e, (ox + x0, oz + HAUL_Z), len(e["levels"]))
        h1 = E.shaped(land, e, (ox + x0 + part, oz + HAUL_Z), len(e["levels"]))
        a = math.atan2(h1 - h0, part)
        q = 1.0 / HAUL_PARTS
        # by rows (a scene file's way): x axis (q cos, q sin, 0), y axis (-sin, cos, 0), z axis (0, 0, 1)
        xf = "Transform3D(%.5f, %.5f, 0, %.5f, %.5f, 0, 0, 0, 1, %%s, %%s, %%s)" % (
            q * math.cos(a), -math.sin(a), q * math.sin(a), math.cos(a))
        out.append(("HaulRoad%d" % (k + 1), xf, (x0 + part / 2, 0, HAUL_Z)))
    return out


def write(name, title, about, models, buildings, pieces, things, covers=(), tin=(), machines=(), lamps=()):
    """buildings: (node, model id, transform, at, height); pieces: (folder, node, model id, transform, at, pad).
    covers: (node, kind, (x, y, z), (across x, deep z), roof): where people shelter from the rain
    (core/blocks/cover.gd; Windows 100). tin: the buildings whose roof is corrugated, so the rain
    under them sounds like tin (metadata "roof" = "tin", DEVLOG Iteration 287, Part 9)."""
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    scripts = [("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd")]
    if covers:
        scripts.append(("cover", "res://core/blocks/cover.gd"))
    if lamps:
        scripts.append(("lamp", "res://core/blocks/lamp.gd"))
    scripts += [(rid, path) for rid, path in qm.SCRIPTS if any('ExtResource("%s")' % rid in m for m in machines)]
    for rid, path in scripts:
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    for rid, model in models:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, rid))
    w('')
    for m in machines:                  # (item 73: the belt's mesh and material, before the nodes)
        if m.startswith("[sub_resource"):
            w(m)
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "%s"' % title)
    # P94: the pit's own colour, as the open squares round them take it from the earthwork's "color"
    # (#8b8780, tools/make_region.py's stanehollow_quarry; core/earthworks.gd): the blocks' darker
    # grey (0.42, 0.41, 0.37) made a patchwork of the quarry, square by square.
    w('ground_color = Color(0.545, 0.529, 0.502, 1)')
    # P94 (Windows 144): "paint_reach": 50, the stone's grey to the square's very edge. Without it the
    # ground shader drew the map's green verge colour from 39 m out (core/square.gd, LOT), and every
    # edge between two of the quarry's squares was a green band 22 m wide across the benches.
    w('more = {"pavement_ring": false, "roads": false, "paint_reach": 50}')
    w('metadata/_about = "%s Written by tools/make_quarry_works.py: do not edit by hand."' % about)
    w('')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for node, rid, xf, at, height in buildings:
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, rid))
        w('transform = ' + xf % at)
        w('metadata/pad = "quarry"')
        if node in tin:
            w('metadata/roof = "tin"')
        w('metadata/height = %s\n' % height)
    folders = []
    for folder, *_ in pieces:
        if folder not in folders:
            folders.append(folder)
    for folder in folders:
        w('[node name="%s" type="Node3D" parent="."]\n' % folder)
        for f, node, rid, xf, at, pad in pieces:
            if f != folder:
                continue
            w('[node name="%s" parent="%s" instance=ExtResource("%s")]' % (node, folder, rid))
            w('transform = ' + xf % at)
            if not pad:
                w('metadata/pad = false')
            w('')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for node, thing, xf, x, y, z in things:
        w('[node name="%s" type="Node3D" parent="Things"]' % node)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    if covers:
        w('[node name="Cover" type="Node3D" parent="."]\n')
        for node, kind, at, size, roof in covers:
            w('[node name="%s" type="Node3D" parent="Cover"]' % node)
            w('transform = ' + ID % at)
            w('script = ExtResource("cover")')
            w('size = Vector2(%s, %s)' % size)
            w('kind = "%s"' % kind)
            if roof:
                w('roof = "%s"' % roof)
            w('room = 12\n')
    if lamps:                           # (P72: lot lamps, lit at night with the street's)
        w('[node name="Lamps" type="Node3D" parent="."]\n')
        for node, x, z, yaw in lamps:
            r = math.radians(yaw)
            c, n = round(math.cos(r), 5), round(math.sin(r), 5)
            w('[node name="%s" type="Node3D" parent="Lamps"]' % node)
            w('transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % (c, n, -n, c, x, z))
            w('script = ExtResource("lamp")\n')
    for m in machines:                  # (P55: the quarry's drive and lever, tools/quarry_machines.py; item 73: its moving parts)
        if not m.startswith("[sub_resource"):
            w(m)
    out = os.path.join(BLOCKS, name + ".tscn")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s (%d buildings, %d pieces, %d things)" % (os.path.relpath(out, os.path.join(HERE, "..")), len(buildings), len(pieces), len(things)))


def crusher_parts():
    """Item 73: the crusher's moving parts, children of its model's node (so in the crusher's
    metres), from art/quarry_works.py's numbers (read from its text: the art script needs Blender)."""
    nums = {}
    for line in open(os.path.join(HERE, "..", "art", "quarry_works.py"), encoding="utf-8"):
        key, _, rest = line.partition(" = ")
        if key in ("CR_BOX", "CR_TOP", "HEAD_RUN", "JAW_HALF", "JAW_SHAFT", "HEAD_PITCH"):
            text = rest.split("#")[0].strip()
            nums[key] = eval(text.replace("math.radians", ""), {})     # (numbers and tuples only; HEAD_PITCH in degrees)
    x0, y0 = nums["CR_BOX"] / 2 - 0.5, nums["CR_TOP"] + 1.6          # art/quarry_works.py HEAD_X0, HEAD_Y0
    dy = nums["HEAD_RUN"] * math.tan(math.radians(nums["HEAD_PITCH"]))
    shaft = nums["JAW_SHAFT"]
    parent = "Buildings/Crusher"
    subs, belt = qm.conveyor(parent, (x0, y0), (x0 + nums["HEAD_RUN"], y0 - dy), 0.55, 1.6, math.hypot(nums["HEAD_RUN"], dy) - 0.6, 6,
                             "head_belt_mesh",
                             "Item 73: the conveyor's head, its belt's surface (a MeshInstance3D with no mesh of its own, so the block keeps it whole; its piece Run carries the belt's own striped material, laid along this node's x). QuarryDrive (core/blocks/quarry_drive.gd) scrolls its uv offset while the machines run.")
    parts = [qm.part("quarry_jaw", "jaw", parent, ID % shaft,
                     "Item 73: the jaw crusher's swing jaw (art/quarry_machines.py crusher_jaw) under the tower's floor, its origin on the eccentric shaft; QuarryDrive rocks it about its own x.")]
    for i, side in enumerate((-1, 1)):
        parts.append(qm.part(qm.numbered("quarry_flywheel", i), "flywheel", parent, ID % (side * (nums["JAW_HALF"] + 0.5), shaft[1], shaft[2]),
                             "Item 73: a flywheel on the crusher's eccentric shaft (art/quarry_machines.py crusher_flywheel), its origin at the axle; QuarryDrive turns it about its own x."))
    return [qm.BELT_SUBS, subs] + parts + belt


def gate_sign():
    """P63: the words on the gateway's blank board (art/quarry_works.py BOARD_AT, its face to the west,
    to Pit Lane), so that from the street the station can be found: it is down the haul road, on the
    top bench (DEVLOG Windows 84, Part 3, "190 m more by the haul road's first ramp to the platform").
    A Label3D, so a modder changes the words here; the board's model stays wordless."""
    bx, bz = BOARD_AT
    x, y, z = GATES[0] + bx - 0.06, 2.0, GATES[2] + bz
    return "\n".join([
        '[node name="GateSign" type="Label3D" parent="Road"]',
        # turned so the label's face (its +z) looks west, along -x (a scene file's basis is by rows)
        'transform = Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)' % (round(x, 3), y, round(z, 3)),
        'pixel_size = 0.006',
        'shaded = true',
        'double_sided = false',
        'modulate = Color(0.1, 0.1, 0.1, 1)',
        'outline_size = 0',
        'font_size = 32',
        'text = "STANEHOLLOW QUARRY\\n\\nStation  >\\ndown the haul road"',
        'metadata/_about = "P63: the board\'s words, written by tools/make_quarry_works.py gate_sign()."',
        ''])


def main():
    gate_gap =(GATES[2] - 5.5, GATES[2] + 5.5)
    write("quarry_gate", "The Quarry Gate",
          "Stanehollow's pit, [74, 54]: the gateway, the weighbridge and its hut, the fence, the start of the haul road (DEVLOG Windows 84, Part 3).",
          [("gates", "quarry_gates"), ("bridge", "weighbridge"), ("hut", "weighbridge_hut"), ("fence", "quarry_fence"), ("road", "haul_road")],
          [("Hut", "hut", ID, HUT, 3.0)],
          [("Road", n, "road", xf, at, False) for n, xf, at in haul_road()]
          + [("Road", "Weighbridge", "bridge", ID, WEIGHBRIDGE, False),
           ("Road", "Gates", "gates", ID, GATES, False)]
          + [("Fence", n, r, xf, at, False) for n, r, xf, at in west_fence(gate_gap)],
          GATE_THINGS,
          machines=[gate_sign()])
    write("quarry_crusher", "The Crusher",
          "Stanehollow's pit, [74, 53]: the crusher on its legs, the conveyor's head, the loading bank, the wagons (DEVLOG Windows 84, Part 3).",
          [("crusher", "quarry_crusher"), ("bank", "loading_bank"), ("wagon", "stone_wagon"), ("fence", "quarry_fence"),
           ("jaw", "crusher_jaw"), ("flywheel", "crusher_flywheel"), ("roller", "belt_roller")],
          [("Crusher", "crusher", ID, CRUSHER, 17.0)],
          [("Siding", "LoadingBank", "bank", ID, CRUSHER, True)]      # a pad under it: the land falls 0.54 m at the track's north end (landsolid, Windows 344)
          + [("Siding", "Wagon%d" % (i + 1), "wagon", ID, at, False) for i, at in enumerate(WAGONS)]
          + [("Fence", n, r, xf, at, False) for n, r, xf, at in west_fence()],
          CRUSHER_THINGS,
          machines=[qm.drive(CRUSHER, "P55: the crusher's machines (core/blocks/quarry_drive.gd): the jaw rocks, the flywheel and the head drum turn, the belt scrolls, found by their names (quarry_jaw, quarry_flywheel, quarry_roller, quarry_belt) in the crusher's model; the crusher's rumble in its box, the belt's run at the head. Driven by QuarryLever and the working hours (hours/works.json).",
                             crusher=(0, 9, 0), belt=(8, 16, 0)),
                    qm.lever((CRUSHER[0] - 6.5, 0, CRUSHER[2] - 6.5), "P55: the quarry's power lever (core/blocks/sluice.gd, id quarry), by the crusher's north-west leg: the use key stops or starts the crusher, the belts and the crane (core/sluice.gd). A stand-in is drawn until a child named Model is put in.")]
                   + crusher_parts())
    write("quarry_yard", "The Lorry Yard",
          "Stanehollow's pit, [74, 55]: the lorry yard, the lorry shed, the fitting shop, two tipper lorries (DEVLOG Windows 84, Part 3).",
          [("shed", "quarry_shed"), ("shop", "quarry_workshop"), ("lorry", "quarry_lorry"), ("fence", "quarry_fence")],
          [("Shed", "shed", BACK, SHED, 8.6), ("Workshop", "shop", BACK, WORKSHOP, 5.7)],
          [("Lorries", "Lorry%d" % (i + 1), "lorry", xf, at, False) for i, (at, xf) in enumerate(LORRIES)]
          + [("Fence", n, r, xf, at, False) for n, r, xf, at in yard_fence()],
          YARD_THINGS,
          # Under the lorry shed (open at its north end, the shed to the south of it: 14 x 24 m).
          covers=[("ShedFloor", "shelter", (SHED[0], 0, SHED[2] + 12.0), (12.0, 22.0), "tin")],
          tin=("Shed", "Workshop"),
          lamps=YARD_LAMPS)


if __name__ == "__main__":
    main()
