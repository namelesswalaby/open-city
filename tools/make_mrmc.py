"""Writes the Megacorp Robot Manufacturing Center, the MRMC, west of the ring, one block scene a
square (the PC's item 320; walaby, 2026-12-08, with a drawing of the new map: "here on the map I've
circled a location for the Megacorp Robot Manufacturing Center, or MRMC"):

  mods/base/blocks/mrmc_<col><row>.tscn    col a to j west to east (squares i -74 to -65),
                                           row 1 to 4 north to south (squares j 0 to 3)

    python tools/make_mrmc.py            then python tools/make_region.py puts them on the map
    python tools/make_mrmc.py --check    checks the plan and the map, writes nothing

Where he circled it: on the north side of the east-west motorway, about midway between the ring
(x -3520) and the map's west edge (x -10000), south of the mill town and north-west of the airport.
The site is 1 km from x -7450 to -6450 and 400 m from z -50 to 350: the country road row_0_1 runs
along its north edge (z -50), where the lorry gate opens; the country road col_-4_2 along its east
edge (x -6450), where the main gate opens; the motorway is 120 to 150 m south of its south fence.
col_-4_2 has a diamond junction of its own with the motorway (tools/make_region.py, OWN_JUNCTIONS):
the works' slip roads. Its north-west ramp runs through the two squares the plan leaves out ("."),
south of the main gate. The prison (item 331) is to stand west of it, by col_-5_1's junction.

The models are art/mrmc.py's (python art/build.py mrmc), with Wendwater's barrier, car park and
lorry yard (art/pharma_works.py), which carry no brand. This only places them: change the plan or
the numbers here and run it, do not hand-edit the scenes. tools/make_region.py imports cells()
from here, so the map and the scenes never disagree.

The people at work, the robots that move and the driverless vans that go round are the Mac's
(item 321): the factory floor (the assembly hall, its two conveyor lines), the test tracks and the
showroom's plinths are left for them; the robots and vans placed here stand still.

Block metres: x east, z south, the square's edge 50 m from the middle. No block has streets of its
own ("roads": false, no pavement ring). A palisade runs round the whole site 5 m in from its outer
edges, with a gap at each gate.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")

I0, J0 = -74, 0              # the north-west square
# The plan, north row first (j 0, 1, 2, 3), west to east. "." is no square of the works (the
# junction's ramp runs there). L lawn, Y lorry yard, Q the lorry gate, P staff car park, S sawtooth
# shed, A the assembly hall (the factory floor), V vaulted shed, O the office block, G the main
# gate, W the showroom, T a test track.
PLAN = [
    "LYQYYLPPPL",
    "LSSSAAVVOG",
    "LSSSAAVVW.",
    "LTTLLLLLP.",
]
KINDS = {"L": "lawn", "Y": "lorry yard", "Q": "lorry gate", "P": "car park", "S": "sawtooth shed", "A": "the factory floor",
         "V": "vaulted shed", "O": "office block", "G": "main gate", "W": "showroom", "T": "test track"}
GROUND = {"L": "Color(0.37, 0.47, 0.27, 1)", "T": "Color(0.37, 0.47, 0.27, 1)", "default": "Color(0.50, 0.51, 0.50, 1)"}
FENCE_IN = 5.0               # the fence stands this far in from the site's outer edge
FENCE_LEN = 10.0
GATES = {"G": "e", "Q": "n"}  # which side of the square the gate's gap is on (the middle 10 m)
WHERE = {"x": -6760.0, "z": 150.0, "reach": 650.0}   # midway between the ring and the west edge, north of the motorway

MODELS = {   # the name in a scene: the model's file
    "shed_saw": "mrmc_shed_saw", "shed_vault": "mrmc_shed_vault", "assembly": "mrmc_assembly", "office": "mrmc_office",
    "showroom": "mrmc_showroom", "track": "mrmc_track", "robot": "mrmc_robot", "van": "mrmc_van", "lorry": "mrmc_lorry",
    "hut": "mrmc_hut", "sign": "mrmc_sign", "fence": "mrmc_fence",
    "barrier": "pharma_barrier", "car_park": "pharma_car_park", "yard": "pharma_yard",
}
HEIGHTS = {"shed_saw": 13.5, "shed_vault": 15.0, "assembly": 12.5, "office": 47.0, "showroom": 7.6, "hut": 3.3, "sign": 4.0,
           "lorry": 4.0, "van": 2.8}
FLAT = ("track", "car_park", "yard", "barrier", "robot", "fence")    # on or near the ground, or standing on something: no pad
LIT = {"shed_saw": 0.7, "shed_vault": 0.6, "assembly": 0.9, "office": 0.55, "showroom": 1.0, "hut": 1.0, "robot": 1.0}   # lit glass at night (share)

# What stands on each kind of square: (model, yaw in degrees, x, z[, y]). Yaw 90 turns a model's
# front (south) to face east; 180 north.
TR = [(-14.0, 26.0, 90), (6.0, 26.0, 90), (14.0, -26.0, -90), (-8.0, -26.0, -90), (40.0, 0.0, 180), (-40.0, 0.0, 0)]
STANDS = {
    "L": [],
    "Y": [("yard", 0, 0.0, 6.0), ("lorry", 90, -26.0, 4.0), ("lorry", 90, 22.0, 14.0)],
    "Q": [("yard", 0, 0.0, 6.0), ("barrier", 180, 4.5, -38.0), ("hut", 180, -12.0, -40.0), ("lorry", 0, 24.0, -6.0)],
    "P": [("car_park", 0, 0.0, -20.0), ("car_park", 0, 0.0, 20.0)],
    "S": [("shed_saw", 0, 0.0, 35.0)],
    "A": [("assembly", 0, 0.0, 35.0)],
    "V": [("shed_vault", 0, 0.0, 35.0)],
    # The car park at x -29, not -30 (item 541): at -30 its 40 m width reached the square's west edge and
    # stood 0.18 m over the next square's ground at the seam (squarejoins).
    "O": [("office", 90, 15.0, -4.0), ("car_park", 90, -29.0, 0.0)],
    "G": [("yard", 0, 0.0, 0.0), ("hut", 90, 41.0, 12.0), ("barrier", -90, 41.0, -5.5), ("sign", 90, 40.0, 26.0)],
    "W": [("showroom", 90, 20.0, 0.0), ("robot", 90, 11.0, 11.0, 0.8), ("robot", 90, 10.0, 0.0, 0.8), ("robot", 90, 11.0, -11.0, 0.8),
          ("van", 0, 34.0, -14.0)],
    "T": [("track", 0, 0.0, 0.0)] + [("robot" if n % 2 else "van", yaw, x, z) for n, (x, z, yaw) in enumerate(TR)],
}
LAMPS = {    # lamp posts (core/blocks/lamp.gd), (x, z, yaw)
    "Y": [(-30.0, -30.0, 0), (30.0, -30.0, 0)], "Q": [(-20.0, -30.0, 0), (20.0, -30.0, 0)],
    "P": [(-40.0, 0.0, 90), (40.0, 0.0, -90)], "G": [(30.0, -12.0, 90), (30.0, 12.0, 90), (-30.0, 0.0, 0)],
    "T": [(0.0, -40.0, 0), (0.0, 40.0, 180)], "O": [(30.0, 25.0, 90)], "W": [(36.0, 20.0, 90)],
    "S": [(-48.0, 44.0, 0), (48.0, 44.0, 0)], "A": [(-48.0, 44.0, 0)], "V": [(-48.0, 44.0, 0), (48.0, 44.0, 0)],
}
LIGHTS = {"A": [(-25.0, 9.0, 0.0), (20.0, 9.0, 0.0), (-25.0, 9.0, 20.0), (20.0, 9.0, -20.0)]}    # the factory floor's lamps (x, y, z)


def xf(yaw, x, z, y=0.0):
    a = math.radians(yaw)
    c, s = round(math.cos(a), 6), round(math.sin(a), 6)
    return "Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (c, s, -s, c, x, y, z)


def squares():
    """[(i, j, letter)] for every square of the works (not the "." ones)."""
    return [(I0 + c, J0 + r, ch) for r, row in enumerate(PLAN) for c, ch in enumerate(row) if ch != "."]


def name_of(i, j):
    return "mrmc_%s%d" % ("abcdefghij"[i - I0], j - J0 + 1)


GRADED = [(-66, 3)]   # i4, the south car park: its ground graded level (item 543, Windows 340)


def graded():
    """The squares graded level (tools/make_region.py sets their four corners to their mean). In i4
    the land falls to a dip at the south-east corner (15.8 m against 16.5 to 17.0), and the 90 m
    car park, longer than a level square's 68 m flat (core/square.gd PAD), stood 0.68 m over it."""
    return [k for k in GRADED if any(tuple(c["at"]) == k for c in cells())]


def middle():
    """The site's middle in metres [x, z]."""
    return [(I0 + (len(PLAN[0]) - 1) / 2) * 100.0, (J0 + (len(PLAN) - 1) / 2) * 100.0]


def cells():
    """The map's "cells" for the works (tools/make_region.py): each square whose scene is written."""
    return [{"at": [i, j], "block": "base:" + name_of(i, j)} for i, j, _ in squares()
            if os.path.exists(os.path.join(BLOCKS, name_of(i, j) + ".tscn"))]


def has(i, j):
    c, r = i - I0, j - J0
    return 0 <= r < len(PLAN) and 0 <= c < len(PLAN[0]) and PLAN[r][c] != "."


STEP = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}


def fence_pieces(i, j, ch):
    """[(yaw, x, z)] for the fence on this square's outer sides. Each side runs 5 m in from the edge,
    and at each end stops 5 m short (an outer corner), meets the next square's (straight on) or runs
    5 m into the next square (an inner corner), so the lengths are all whole pieces."""
    out = []
    edge = 50.0 - FENCE_IN
    for side, (di, dj) in STEP.items():
        if has(i + di, j + dj):
            continue
        along = (1, 0) if side in ("n", "s") else (0, 1)
        ends = []
        for sgn in (-1, 1):
            ni, nj = i + along[0] * sgn, j + along[1] * sgn
            if not has(ni, nj):
                ends.append(sgn * edge)                    # an outer corner
            elif has(ni + di, nj + dj):
                ends.append(sgn * (50.0 + FENCE_IN))       # an inner corner
            else:
                ends.append(sgn * 50.0)                    # straight on
        k = ends[0] + FENCE_LEN / 2
        while k < ends[1]:
            if not (GATES.get(ch) == side and abs(k) < FENCE_LEN / 2):
                at = edge * (dj if side in ("n", "s") else di)
                out.append((0, k, at) if side in ("n", "s") else (90, at, k))
            k += FENCE_LEN
    return out


def scene(i, j, ch):
    name = name_of(i, j)
    out = []
    w = out.append
    fence = fence_pieces(i, j, ch)
    used = sorted({s[0] for s in STANDS[ch]} | ({"fence"} if fence else set()))
    w("[gd_scene format=3]\n")
    w('[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]')
    w('[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]')
    w('[ext_resource type="Script" path="res://core/blocks/lamp.gd" id="lamp"]')
    for m in used:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (MODELS[m], m))
    w("")
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "MRMC: %s"' % KINDS[ch])
    w("ground_color = %s" % GROUND.get(ch, GROUND["default"]))
    if ch != "L":
        w("level = true")
    w('more = {"pavement_ring": false, "roads": false}')
    w('metadata/_about = "The Megacorp Robot Manufacturing Center (MRMC), [%d, %d]: %s (the PC\'s item 320). Written by tools/make_mrmc.py: do not edit by hand."\n'
      % (i, j, KINDS[ch]))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    n = {}
    for s in STANDS[ch]:
        m, yaw, x, z = s[:4]
        y = s[4] if len(s) > 4 else 0.0
        n[m] = n.get(m, 0) + 1
        node = "%s%d" % (m.title().replace("_", ""), n[m])
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, m))
        w("transform = " + xf(yaw, x, z, y))
        if m in FLAT:
            w("metadata/pad = false")
        else:
            w('metadata/pad = "works"')
            w("metadata/height = %s" % HEIGHTS[m])
        w("")
        if m in LIT:
            w('[node name="NightGlass" type="Node3D" parent="Buildings/%s"]' % node)
            w('script = ExtResource("night_glass")')
            w('target = NodePath("..")')
            w("share = %s" % LIT[m])
            w("by_world = true\n")
    if ch in LAMPS:
        w('[node name="Lamps" type="Node3D" parent="."]\n')
        for k, (x, z, yaw) in enumerate(LAMPS[ch]):
            w('[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1))
            w("transform = " + xf(yaw, x, z))
            w('script = ExtResource("lamp")\n')
    if ch in LIGHTS:
        w('[node name="Lights" type="Node3D" parent="."]\n')
        for k, (x, y, z) in enumerate(LIGHTS[ch]):
            w('[node name="Floor%d" type="OmniLight3D" parent="Lights"]' % (k + 1))
            w("transform = " + xf(0, x, z, y))
            w("light_color = Color(0.92, 0.95, 1, 1)")
            w("light_energy = 1.6")
            w("omni_range = 34.0\n")
    if fence:
        w('[node name="Fence" type="Node3D" parent="."]\n')
        for k, (yaw, x, z) in enumerate(fence):
            w('[node name="Fence%d" parent="Fence" instance=ExtResource("fence")]' % (k + 1))
            w("transform = " + xf(yaw, x, z))
            w("metadata/pad = false\n")
    return "\n".join(out).rstrip() + "\n"


def check(on_map=False):
    """The plan's own rules; on_map: also what tools/make_region.py wrote and the brand's entry.
    Each break turns it red, in memory: --break=gate (the main gate left out), --break=road (a way
    laid through the works), --break=cell (one square left off the map), --break=junction (the
    works' own slips left out), --break=fence (one fence piece left out)."""
    import json
    global PLAN
    fails = []
    if "--break=gate" in sys.argv:
        PLAN = [r.replace("G", "L") for r in PLAN]
    rows = {len(r) for r in PLAN}
    if len(rows) != 1:
        fails.append("the plan's rows differ in length: %s" % sorted(rows))
    for i, j, ch in squares():
        if ch not in STANDS:
            fails.append("[%d, %d]: no kind %r" % (i, j, ch))
    east = [r[-1] for r in PLAN]
    if "G" not in east:
        fails.append("no main gate on the east edge (onto col_-4_2)")
    if "Q" not in PLAN[0]:
        fails.append("no lorry gate on the north edge (onto row_0_1)")
    for ch, want in (("S", 4), ("V", 2), ("A", 2), ("O", 1), ("W", 1), ("T", 1), ("Y", 2), ("P", 2)):
        got = sum(r.count(ch) for r in PLAN)
        if got < want:
            fails.append("%d %s squares, %d wanted" % (got, KINDS[ch], want))
    mx, mz = middle()
    if math.hypot(mx - WHERE["x"], mz - WHERE["z"]) > WHERE["reach"]:
        fails.append("the site's middle (%d, %d) is more than %d m from where walaby circled it (%d, %d)" % (mx, mz, WHERE["reach"], WHERE["x"], WHERE["z"]))
    for m in set(s[0] for v in STANDS.values() for s in v) | {"fence"}:
        if not os.path.exists(os.path.join(ROOT, "mods", "base", "models", MODELS[m] + ".glb")):
            fails.append("model %s.glb is not built (python art/build.py mrmc)" % MODELS[m])
    # the fence closes: every outer side of every square has fence along all of it but its gate
    for i, j, ch in squares():
        pieces = fence_pieces(i, j, ch)
        if "--break=fence" in sys.argv and (i, j) == (I0, J0) and pieces:
            pieces = pieces[1:]
        for side, (di, dj) in STEP.items():
            if has(i + di, j + dj):
                continue
            edge = 50.0 - FENCE_IN
            if side in ("n", "s"):
                run = sorted(x for yaw, x, z in pieces if yaw == 0 and abs(z - edge * dj) < 0.1)
            else:
                run = sorted(z for yaw, x, z in pieces if yaw == 90 and abs(x - edge * di) < 0.1)
            gap = FENCE_LEN if GATES.get(ch) == side else 0.0
            if len(run) * FENCE_LEN + gap < 90.0 - 0.1 or any(b - a > FENCE_LEN + 0.1 + gap for a, b in zip(run, run[1:])):
                fails.append("%s: the fence on its %s side has a hole" % (name_of(i, j), side))
    motorway_z = None
    if on_map:
        m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
        cells_ = {tuple(c["at"]): c["block"] for c in m["cells"]}
        if "--break=cell" in sys.argv:
            cells_.pop((I0, J0), None)
        for i, j, ch in squares():
            want = "base:" + name_of(i, j)
            if cells_.get((i, j)) != want:
                fails.append("[%d, %d] holds %s on the map, not %s (run tools/make_region.py)" % (i, j, cells_.get((i, j)), want))
            if not os.path.exists(os.path.join(BLOCKS, name_of(i, j) + ".tscn")):
                fails.append("%s.tscn is not written" % name_of(i, j))
        ways = m["ways"]
        if "--break=road" in sys.argv:
            ways = ways + [{"name": "broken", "run": [[mx + 30.0, -400.0], [mx + 30.0, 600.0]]}]
        if "--break=junction" in sys.argv:
            ways = [w for w in ways if "col_-4_2" not in w["name"] or "east_west" not in w["name"]]
        boxes = [((i - 0.5) * 100.0 + 2.0, (i + 0.5) * 100.0 - 2.0, (j - 0.5) * 100.0 + 2.0, (j + 0.5) * 100.0 - 2.0) for i, j, _ in squares()]
        for w in ways:
            r = w["run"]
            done = False
            for a, b in zip(r, r[1:]):
                n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 10.0))
                for k in range(n + 1):
                    x, z = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                    if any(x0 < x < x1 and z0 < z < z1 for x0, x1, z0, z1 in boxes):
                        fails.append("the way %s crosses the works at (%d, %d)" % (w["name"], x, z))
                        done = True
                        break
                if done:
                    break
        by = {w["name"]: w for w in ways}
        north_z, east_x = (J0 - 0.5) * 100.0, (I0 + len(PLAN[0]) - 0.5) * 100.0
        row = by.get("row_0_1")
        if not row or not any(abs(p[1] - north_z) < 1 and p[0] <= (I0 - 0.5) * 100.0 for p in row["run"]) \
                or not any(abs(p[1] - north_z) < 1 and p[0] >= east_x for p in row["run"]):
            fails.append("row_0_1 no longer runs along the works' north edge (z %d), past the lorry gate" % north_z)
        col = by.get("col_-4_2")
        gate_z = [(J0 + r) * 100.0 for r, row_ in enumerate(PLAN) if row_[-1] == "G"]
        if not col or not gate_z or not any(abs(p[0] - east_x) < 1 and abs(p[1] - gate_z[0]) <= 50 for p in col["run"]):
            fails.append("col_-4_2 no longer runs past the main gate (x %d)" % east_x)
        slips = [n for n in by if n.startswith("col_-4_2_to_east_west_") or n.startswith("east_west_to_col_-4_2_")]
        if len(slips) != 4:
            fails.append("the works' junction with the motorway has %d slip roads, not 4 (tools/make_region.py, OWN_JUNCTIONS)" % len(slips))
        mw = by.get("east_west")
        if mw:   # the motorway's middle line where it passes the works, and how far the south fence is from it
            near = [p for p in mw["run"] if (I0 - 0.5) * 100.0 <= p[0] <= east_x]
            motorway_z = min(p[1] for p in near) if near else None
            south = (J0 + len(PLAN) - 0.5) * 100.0 - FENCE_IN
            if motorway_z is None or motorway_z - south < 60.0:
                fails.append("the works is not north of the motorway with room to spare (fence z %d, motorway z %s)" % (south, motorway_z))
        brand = json.load(open(os.path.join(ROOT, "mods", "base", "brands", "megacorp.json"), encoding="utf-8"))
        mc = [c for c in brand["companies"] if c["id"] == "mrmc"]
        if not mc or not all(k in mc[0].get("colors", {}) for k in ("stripe", "letters", "cladding", "roof")) or not mc[0].get("sign"):
            fails.append("megacorp.json has no mrmc company with its sign and colours")
    for f in fails:
        print("  FAIL", f)
    print("MRMC: %s (%d squares, middle %d, %d%s)" % ("FAIL" if fails else "PASS", len(squares()), mx, mz,
                                                      ", motorway at z %d" % motorway_z if motorway_z is not None else ""))
    return not fails


def main():
    ok = check(on_map="--check" in sys.argv)
    if "--check" in sys.argv or not ok:
        sys.exit(0 if ok else 1)
    for i, j, ch in squares():
        with open(os.path.join(BLOCKS, name_of(i, j) + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
            f.write(scene(i, j, ch))
    print("wrote %d block scenes" % len(squares()))


if __name__ == "__main__":
    main()
