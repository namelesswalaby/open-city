"""Writes Stanehollow's pit inside the rim, four block scenes (DEVLOG Windows 84, Part 2 and
Part 3's table; Part 5, item 11; the PC's item 59):

  mods/base/blocks/quarry_bench.tscn   on [75, 53]: the conveyor's lower length and its foot, the
                                       Drift's headwall (bricked up), the magazine, cut blocks, a
                                       wrecked drill rig, the rim's fence
  mods/base/blocks/quarry_crane.tscn   on [77, 53]: the derrick on the north rim, cut blocks, the
                                       rim's fence with a gap at the derrick
  mods/base/blocks/quarry_slip.tscn    on [76, 55]: the slip into the Sump, the pump house, a lorry
                                       drowned to its roof, the motorboat
  mods/base/blocks/quarry_leap.tscn    on [78, 56]: the rim's fence with its gap at the Leap, the
                                       ledge out over the face, warning signs

    python tools/make_quarry_pit.py

The models are art/quarry_pit.py's (python art/build.py quarry_pit), with art/quarry_works.py's
fence and lorry. This only places them: change the numbers here and run it, do not hand-edit the
scenes. tools/quarry_pit.gd checks all four and reads its numbers from the same capitals.

Block metres: x east, z south, the square's middle at (100 i, 100 j), its edge 50 m out. These
squares lie on the Old Hole (item 57's earthwork, OLD_HOLE in tools/make_region.py): the ground
is the map's (F2), and every piece stands on the land at its own zero (core/city.gd,
_stand_pieces), so each zero is put where the level it belongs to is level:
  - the bench: the top bench (58.0) between the rim and the middle bench's line;
  - the crane: the land north of the rim (the derrick) and the top bench (its blocks);
  - the slip: the haul road's last ramp (38.5 to 33.0) and the dry floor beside it;
  - the Leap: the land east of the rim, and the rim itself under the ledge.
None of the four has streets of its own ("roads": false, no pavement ring).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import quarry_machines as qm  # noqa: E402  (P55: the quarry's drive and lever)
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
BENCH_AT = (7500.0, 5300.0)             # [75, 53]'s middle in the map
LINE_CLEAR = 10.0                       # no fence piece within this of the quarry branch's middle line (its bed, shelf and cut)


def off_line(pieces, at):
    """The pieces not standing in the metro quarry branch's cut (mods/base/maps/region.json, "quarry_line";
    the PC's item 66): the line comes in through the north-west face, and the Drift's headwall is its station's."""
    m = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    run = next((l["run"] for l in m.get("lines", []) if l["name"] == "quarry_line"), [])
    def near(x, z):
        best = 1e9
        for a, b in zip(run, run[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            u = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
            best = min(best, math.hypot(x - a[0] - dx * u, z - a[1] - dz * u))
        return best
    return [p for p in pieces if near(at[0] + p[3][0], at[1] + p[3][2]) >= LINE_CLEAR]
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a fence piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's +z turned to face north
PIECE = 5.0
RIM_OUT = 3.0                          # the rim's fence stands this far outside the rim, on the land


def yaw(dx, dz):
    """A turn that takes a model's +x to the level direction (dx, dz): a Transform3D format."""
    L = math.hypot(dx, dz)
    c, s = dx / L, -dz / L                     # +x goes to (cos, 0, -sin); a scene file writes the basis by rows
    return "Transform3D(%.5f, 0, %.5f, 0, 1, 0, %.5f, 0, %.5f, %%s, %%s, %%s)" % (c, s, -s, c)


def facing(dx, dz):
    """A turn that takes a model's +z (its front) to the level direction (dx, dz)."""
    return yaw(dz, -dx)


def fence_along(a, b, out, name, skip=()):
    """Fence pieces along the rim from a to b (block metres), RIM_OUT out on the side `out`
    (+1: left of a->b, looking from above with z south; -1: right). skip: (s0, s1) stretches of
    the run, in metres from a, left open."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    nx, nz = uz * out, -ux * out
    xf = yaw(ux, uz)
    pieces = []
    k = 0
    s = 0.0
    while s + PIECE <= L + 1e-6:
        mid = s + PIECE / 2
        if not any(mid + PIECE / 2 > s0 + 1e-6 and mid - PIECE / 2 < s1 - 1e-6 for s0, s1 in skip):
            k += 1
            pieces.append(("%s%d" % (name, k), "fence", xf, (round(a[0] + ux * mid + nx * RIM_OUT, 3), 0, round(a[1] + uz * mid + nz * RIM_OUT, 3))))
        s += PIECE
    return pieces


# --- the bench, on [75, 53] (the rim's north-west corner is at (-30, 0) here)
BENCH_RIM = [(-45.0, 150.0), (-30.0, 0.0), (50.0, -27.0)]   # the rim: the west face's edge up to the corner, then the north face's
FOOT = (-22.0, 18.0)                   # the conveyor's tail, on the top bench
HEAD = (-42.0, 0.0)                    # where the crusher's head ends (art/quarry_works.py: x 58 on [74, 53], 3.5 m up)
HEADWALL = (-18.0, 3.0)                # the headwall's zero on the bench; its face 9 m west, at x -27, across the corner
MAGAZINE = (30.0, 12.0)                # the magazine's middle, its door to the south
RIG = (-9.0, 30.0)
STACKS_BENCH = [(8.0, 10.0, 0.0), (-6.0, 8.0, 90.0), (15.0, 8.0, 180.0)]    # (x, z, turn in degrees)
BENCH_THINGS = [
    ("MagazineCrate", "base:crate", ID, 27.0, 0.4, 16.0),
    ("MagazineBarrel", "base:barrel", ID, 33.5, 0.5, 15.5),
    ("RigTire", "base:tire", ID, -14.0, 0.3, 26.0),
    ("StackCone", "base:cone", ID, 10.0, 0.35, 14.0),
]

# --- the crane, on [77, 53]
CRANE_RIM = [(-50.0, -34.3), (-20.0, -35.0), (50.0, -19.1)]
DERRICK = (0.0, -37.0)                 # the mast's foot, 6.5 m north of the rim; the jib out to the south
STACKS_CRANE = [(-12.0, -14.0, 0.0), (12.0, -10.0, 90.0), (-14.0, -42.0, 0.0)]
CRANE_THINGS = [
    ("WinchCrate", "base:crate", ID, -4.5, 0.4, -40.0),
    ("WinchBarrel", "base:barrel", ID, -5.0, 0.5, -42.0),
    ("BenchTire", "base:tire", ID, -8.0, 0.3, -12.0),
]

# --- the slip, on [76, 55] (the haul road's last ramp runs from (0, -30) at 38.5 to (0, 25) at 33.0)
SLIP_TOP = (0.0, -30.0)
SLIP_FALL = 0.1
LORRY_AT = (0.0, 15.0)                 # on the slip, 3 m under the Sump (37.0): drowned to its roof
PUMP = (-22.0, -25.0)                  # the pump house's middle on the dry floor, its pipe out to the south
BOAT = (0.0, -13.0)                    # the motorboat, at the water's edge on the slip
SLIP_SIGN = (6.5, -33.0)
SLIP_THINGS = [
    ("PumpTire", "base:tire", ID, -27.5, 0.3, -21.0),
    ("PumpBarrel", "base:barrel", ID, -17.5, 0.5, -21.5),
    ("SlipCone", "base:cone", ID, -5.0, 0.35, -31.0),
]

# --- the Leap, on [78, 56] (the rim: down x = 45 to (45, 0), then the Leap's edge towards (15, 100))
LEAP_A = (45.0, 0.0)                   # the Leap's north place, (7845, 5600)
LEAP_B = (15.0, 100.0)                 # its south place, (7815, 5700)
LEAP_LEN = math.hypot(LEAP_B[0] - LEAP_A[0], LEAP_B[1] - LEAP_A[1])
LEAP_U = ((LEAP_B[0] - LEAP_A[0]) / LEAP_LEN, (LEAP_B[1] - LEAP_A[1]) / LEAP_LEN)     # along the edge, southwards
LEAP_N = (LEAP_U[1], -LEAP_U[0])        # out of the pit (east)
GAP = (30.0, 40.0)                     # the fence's gap, metres along the Leap from its north place
GAP_MID = (GAP[0] + GAP[1]) / 2
HOLE = (22.0, 82.0)                    # the sump's hole along the Leap (OLD_HOLE "hole"): 11 m of water under it


def leap_at(s, out=0.0):
    return (LEAP_A[0] + LEAP_U[0] * s + LEAP_N[0] * out, LEAP_A[1] + LEAP_U[1] * s + LEAP_N[1] * out)


LIP = leap_at(GAP_MID)                 # the ledge's zero, on the rim at the gap's middle
SIGNS_LEAP = [leap_at(GAP[0] - 2.0, 4.0), leap_at(GAP[1] + 2.0, 4.0)]
SIGN_EAST = (49.0, -25.0)
LEAP_THINGS = [
    ("LeapCone1", "base:cone", ID, round(leap_at(GAP[0] - 4.0, 6.0)[0], 2), 0.35, round(leap_at(GAP[0] - 4.0, 6.0)[1], 2)),
    ("LeapCone2", "base:cone", ID, round(leap_at(GAP[1] + 4.0, 6.0)[0], 2), 0.35, round(leap_at(GAP[1] + 4.0, 6.0)[1], 2)),
    ("LeapTire", "base:tire", ID, 48.5, 0.3, -40.0),
    ("LeapBarrel", "base:barrel", ID, 48.5, 0.5, -10.0),
]


def leap_fence():
    out = []
    z = -50.0
    k = 0
    while z + PIECE <= 0.0 + 1e-6:                 # the straight rim down x = 45, its fence 2.5 m east
        k += 1
        out.append(("FenceEast%d" % k, "fence", TURN, (LEAP_A[0] + 2.5, 0, z + PIECE / 2)))
        z += PIECE
    xf = yaw(*LEAP_U)
    s = 0.0
    k = 0
    while True:
        mid = s + PIECE / 2
        at = leap_at(mid, 2.5)
        if at[1] + abs(LEAP_U[1]) * PIECE / 2 > 50.0 + 1e-6:
            break
        if mid + PIECE / 2 <= GAP[0] + 1e-6 or mid - PIECE / 2 >= GAP[1] - 1e-6:
            k += 1
            out.append(("FenceLeap%d" % k, "fence", xf, (round(at[0], 3), 0, round(at[1], 3))))
        s += PIECE
    return out


def write(name, title, about, models, buildings, pieces, things, machines=()):
    """buildings: (node, model id, transform, at, height); pieces: (folder, node, model id,
    transform, at, extra metadata lines)."""
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    scripts = [("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd")]
    if machines:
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
    w('metadata/_about = "%s Written by tools/make_quarry_pit.py: do not edit by hand."' % about)
    w('')
    if buildings:
        w('[node name="Buildings" type="Node3D" parent="."]\n')
    for node, rid, xf, at, height in buildings:
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, rid))
        w('transform = ' + xf % at)
        w('metadata/pad = "quarry"')
        w('metadata/height = %s\n' % height)
    folders = []
    for folder, *_ in pieces:
        if folder not in folders:
            folders.append(folder)
    for folder in folders:
        w('[node name="%s" type="Node3D" parent="."]\n' % folder)
        for f, node, rid, xf, at, extra in pieces:
            if f != folder:
                continue
            w('[node name="%s" parent="%s" instance=ExtResource("%s")]' % (node, folder, rid))
            w('transform = ' + xf % at)
            w('metadata/pad = false')
            for line in extra:
                w(line)
            w('')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for node, thing, xf, x, y, z in things:
        w('[node name="%s" type="Node3D" parent="Things"]' % node)
        w('transform = ' + xf % (x, y, z))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    for m in machines:                  # (P55: the quarry's drive and lever, tools/quarry_machines.py; item 73: its moving parts)
        if not m.startswith("[sub_resource"):
            w(m)
    out = os.path.join(BLOCKS, name + ".tscn")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s (%d buildings, %d pieces, %d things)" % (os.path.relpath(out, os.path.join(HERE, "..")), len(buildings), len(pieces), len(things)))


def turned(deg):
    r = math.radians(deg)
    return yaw(math.cos(r), -math.sin(r))


def main():
    # the art script needs Blender, so its numbers are read from its text
    nums = {}
    for line in open(os.path.join(HERE, "..", "art", "quarry_pit.py"), encoding="utf-8"):
        for key in ("FOOT_RUN", "FOOT_RISE", "TAIL_Y", "RAIL_HALF"):
            if line.startswith(key + " = "):
                nums[key] = float(line.split("=")[1].split("#")[0])
    parts = {}                          # (item 73) the derrick's numbers as art/quarry_machines.py has them, checked against art/quarry_pit.py's
    for src in ("quarry_pit", "quarry_machines"):
        for line in open(os.path.join(HERE, "..", "art", src + ".py"), encoding="utf-8"):
            for key in ("MAST_H", "JIB_FOOT", "HOOK_DROP", "HOOK_REST"):
                if line.startswith(key + " = "):
                    parts[(src, key)] = float(line.split("=")[1].split("#")[0])
            if line.startswith("JIB_LEN, JIB_PITCH = "):
                bits = line.split("=")[1].split("#")[0].split(",", 1)
                parts[(src, "JIB_LEN")] = float(bits[0])
                parts[(src, "JIB_PITCH")] = float(bits[1].split("(")[-1].split(")")[0])
    for key, other in (("MAST_H", "MAST_H"), ("JIB_FOOT", "JIB_FOOT"), ("JIB_LEN", "JIB_LEN"), ("JIB_PITCH", "JIB_PITCH"), ("HOOK_DROP", "HOOK_REST")):
        assert parts[("quarry_pit", key)] == parts[("quarry_machines", other)], "art/quarry_pit.py %s and art/quarry_machines.py %s differ" % (key, other)
    jib_foot = parts[("quarry_pit", "JIB_FOOT")]
    pitch = math.radians(parts[("quarry_pit", "JIB_PITCH")])
    tip = (0.0, parts[("quarry_pit", "JIB_LEN")] * math.sin(pitch), parts[("quarry_pit", "JIB_LEN")] * math.cos(pitch))
    run = math.hypot(HEAD[0] - FOOT[0], HEAD[1] - FOOT[1])
    assert abs(run - nums["FOOT_RUN"]) < 0.05, "FOOT_RUN in art/quarry_pit.py (%.2f) is not the run from FOOT to HEAD (%.2f)" % (nums["FOOT_RUN"], run)
    rail = nums["TAIL_Y"] + 0.9
    grind = 'metadata/grind = [%s]' % ", ".join(
        "[Vector3(0, %.3f, %.3f), Vector3(%.3f, %.3f, %.3f)]" % (rail, z, nums["FOOT_RUN"], rail + nums["FOOT_RISE"], z)
        for z in (-nums["RAIL_HALF"], nums["RAIL_HALF"]))

    # the bench
    corner = BENCH_RIM[1]
    west = fence_along(BENCH_RIM[0], corner, 1, "FenceWest", skip=[(0.0, 100.0 - 0.0), (136.0, 152.0)])
    west = [p for p in west if p[3][2] <= 50.0 - PIECE / 2 + 0.01]
    north = off_line(fence_along(corner, BENCH_RIM[2], 1, "FenceNorth", skip=[(0.0, 5.0)]), BENCH_AT)
    west = off_line(west, BENCH_AT)
    subs, belt_nodes = qm.conveyor("Conveyor/ConveyorFoot", (0.0, nums["TAIL_Y"]), (nums["FOOT_RUN"], nums["TAIL_Y"] + nums["FOOT_RISE"]),
                                   0.55, 0.3, nums["FOOT_RUN"] - 1.0, 6, "foot_belt_mesh",
                                   "Item 73: the conveyor's lower belt, its surface (a MeshInstance3D with no mesh of its own, so the block keeps it whole; its piece Run carries the belt's own striped material, laid along this node's x). QuarryDrive (core/blocks/quarry_drive.gd) scrolls its uv offset while the machines run.")
    belt_subs = [qm.BELT_SUBS, subs]
    write("quarry_bench", "The Top Bench",
          "Stanehollow's pit, [75, 53]: the conveyor's foot, the magazine, cut blocks, a wrecked drill rig (DEVLOG Windows 84, Part 3). The Drift's headwall is the quarry station's now (stanehollow_quarry_station, the PC's item 66), open over the metro's cut; the fence stops either side of it.",
          [("foot", "conveyor_foot"), ("magazine", "quarry_magazine"), ("rig", "drill_rig"),
           ("stack", "cut_stack"), ("fence", "quarry_fence"), ("roller", "belt_roller")],
          [("Magazine", "magazine", ID, (MAGAZINE[0], 0, MAGAZINE[1]), 3.0)],
          [("Conveyor", "ConveyorFoot", "foot", yaw(HEAD[0] - FOOT[0], HEAD[1] - FOOT[1]), (FOOT[0], 0, FOOT[1]), [grind]),
           ("Rock", "DrillRig", "rig", turned(20.0), (RIG[0], 0, RIG[1]), [])]
          + [("Rock", "Stack%d" % (i + 1), "stack", turned(t), (x, 0, z), []) for i, (x, z, t) in enumerate(STACKS_BENCH)]
          + [("Fence", n, r, xf, at, []) for n, r, xf, at in north + west],
          BENCH_THINGS,
          [qm.drive((FOOT[0], 0, FOOT[1]), "P55: the conveyor's foot (core/blocks/quarry_drive.gd): its belt scrolls and its drum turns, found by their names (quarry_belt, quarry_roller) in the model; the belt's sound there. The quarry's lever (in the crusher's square) and its working hours (hours/works.json) drive it.",
                    belt=(0, 1.5, 0))]
          + belt_subs + belt_nodes)

    # the crane
    fence = fence_along(CRANE_RIM[0], CRANE_RIM[1], 1, "FenceRimW") + fence_along(CRANE_RIM[1], CRANE_RIM[2], 1, "FenceRimE", skip=[(14.0, 26.0)])
    write("quarry_crane", "The Derrick",
          "Stanehollow's pit, [77, 53]: the derrick crane on the north rim, its jib out over the station bench, cut blocks (DEVLOG Windows 84, Part 3).",
          [("derrick", "derrick"), ("stack", "cut_stack"), ("fence", "quarry_fence"), ("jib", "derrick_jib"), ("hook", "derrick_hook")],
          [],
          [("Crane", "Derrick", "derrick", ID, (DERRICK[0], 0, DERRICK[1]), [])]
          + [("Rock", "Stack%d" % (i + 1), "stack", turned(t), (x, 0, z), []) for i, (x, z, t) in enumerate(STACKS_CRANE)]
          + [("Fence", n, r, xf, at, []) for n, r, xf, at in fence],
          CRANE_THINGS,
          [qm.drive((DERRICK[0], 0, DERRICK[1]), "P55: the derrick's machines (core/blocks/quarry_drive.gd): the jib slews and the hook rises and falls, found by their names (quarry_jib, quarry_hook) in the derrick's model; the winch's sound at the jib. The quarry's lever (in the crusher's square) and its working hours (hours/works.json) drive it.",
                    winch=(0, 2, 0)),
           qm.part("quarry_jib", "jib", "Crane", ID % (DERRICK[0], jib_foot, DERRICK[1]),
                   "Item 73: the derrick's jib (art/quarry_machines.py derrick_jib), its origin on the mast's line at the jib's foot; QuarryDrive slews it about its own up axis. The hook is its child, so it swings with it."),
           qm.part("quarry_hook", "hook", "Crane/quarry_jib", ID % (tip[0], tip[1] - parts[("quarry_pit", "HOOK_DROP")] + 0.3, tip[2]),
                   "Item 73: the hook block and its cut block (art/quarry_machines.py derrick_hook), its block's middle at rest 7 m under the jib's tip (art/quarry_pit.py HOOK_DROP, as before it moved), its origin 0.3 m over that, where the rope meets the block; QuarryDrive lowers it 3 m along its own down axis and back.")])

    # the slip
    a = math.atan(SLIP_FALL)
    pitched = "Transform3D(1, 0, 0, 0, %.5f, %.5f, 0, %.5f, %.5f, %%s, %%s, %%s)" % (math.cos(a), -math.sin(a), math.sin(a), math.cos(a))   # its nose (+z) down the slip
    write("quarry_slip", "The Slip",
          "Stanehollow's pit, [76, 55]: the slip into the Sump, the pump house, a lorry drowned to its roof, the boat (DEVLOG Windows 84, Part 3).",
          [("slip", "quarry_slip"), ("pump", "pump_house"), ("lorry", "quarry_lorry"), ("sign", "quarry_sign")],
          [("PumpHouse", "pump", ID, (PUMP[0], 0, PUMP[1]), 4.8)],
          [("Slip", "Slip", "slip", ID, (SLIP_TOP[0], 0, SLIP_TOP[1]), []),
           ("Slip", "DrownedLorry", "lorry", pitched, (LORRY_AT[0], 0, LORRY_AT[1]), []),
           ("Signs", "SlipSign", "sign", BACK, (SLIP_SIGN[0], 0, SLIP_SIGN[1]), [])],
          SLIP_THINGS + [("Motorboat", "base:motorboat", ID, BOAT[0], 0.0, BOAT[1])])

    # the Leap
    sign_xf = facing(*LEAP_N)
    write("quarry_leap", "The Leap",
          "Stanehollow's pit, [78, 56]: the rim's fence with its gap at the Leap, the ledge out over the 33 m face, warning signs (DEVLOG Windows 84, Part 3).",
          [("lip", "leap_lip"), ("sign", "quarry_sign"), ("fence", "quarry_fence")],
          [],
          [("Leap", "Ledge", "lip", yaw(*LEAP_N), (round(LIP[0], 3), 0, round(LIP[1], 3)), [])]
          + [("Signs", "LeapSign%d" % (i + 1), "sign", sign_xf, (round(x, 3), 0, round(z, 3)), []) for i, (x, z) in enumerate(SIGNS_LEAP)]
          + [("Signs", "EastSign", "sign", facing(1.0, 0.0), (SIGN_EAST[0], 0, SIGN_EAST[1]), [])]
          + [("Fence", n, r, xf, at, []) for n, r, xf, at in leap_fence()],
          LEAP_THINGS)


if __name__ == "__main__":
    main()
