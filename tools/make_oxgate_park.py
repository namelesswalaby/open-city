#!/usr/bin/env python3
"""Oxgate's riverside park, what stands in it: three squares between the river and the bank, under and beside Main Street's bridge.

    python3 tools/make_oxgate_park.py                 checks the park as the map and its block scenes hold it (OXGATE_PARK: PASS / FAIL)
    python3 tools/make_oxgate_park.py --write         writes the block scenes (mods/base/blocks/oxgate_park_*.tscn)
    python3 tools/make_oxgate_park.py --break=NAME    a made fault, which must FAIL:
        dryberth (no basin under the dock: its boats lie on the bank), berthed (the boats in its inner berths, walled in by its float), hung (no ground brought up under the ramp and the landing), shortfoot (the ground past the ramp's foot left as it was: a step, then a drop),
        inroad (the bait stall set down on the drive), twice (two things in one place), stale (a block scene not what this writes),
        onbank (the shelter set down 90 m east, on the bank), dugpier (a hole 8 m deep under the fishing pier), spill (ground heaped on the shore away from the dock, the ramp and the landing),
        steepberth (the bank under the dock as it was until 2026-12-24, 3.2 m in 2 m),
        gauge (the river gauge 8 m out, its walk ending in the air), midraft (the raft in the boats' water)

Who comes here: somebody backs a trailer down the ramp and leaves the truck in the lot; the two hire boats lie at the dock; Bait and Eggs has its
second stall by the drive, where everyone with a rod must pass it; families have the shelter and its tables; the landing's steps are where the
summer swimmers go in; the old hands have the pier, 400 m south of the noise.

PLACES is the park, a row a thing. Positions are the map's own metres; `face` is the way a thing's front (its +Z) looks. A thing at the water has a
height of its own (the river stands at 0 and the park at 1.0); anything else stands on the ground. The six models with `kit_water_` names, the dock and
the ramp have the water at their -Z, so they face east, to the land.
tools/make_region.py puts cells() and earthworks() into region.json, the ground after tools/make_oxgate_river.py's north_shore().
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
_argv, sys.argv = sys.argv, sys.argv[:1]            # (its --break is not the river's)
import make_oxgate_river as R  # noqa: E402
sys.argv = _argv
import check_earth as E  # noqa: E402

BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
FAULTS = ("dryberth", "berthed", "hung", "inroad", "twice", "stale", "gauge", "midraft", "onbank", "dugpier", "spill", "steepberth", "shortfoot")
CELL = 100.0
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
SQUARES = {(-82, 78): ("oxgate_park_north", "The riverside park, the shelter"), (-82, 79): ("oxgate_park_landing", "The riverside park, the landing"),
           (-82, 81): ("oxgate_park_south", "The riverside park, the fishing pier"),
           (-82, 85): ("oxgate_park_drain", "The storm drain"), (-83, 89): ("oxgate_park_beach", "The shelf, the bathers' trees"), (-84, 89): ("oxgate_park_raft", "The shelf, the swimming raft"),
           (-82, 94): ("oxgate_park_gauge", "The river gauge"), (-83, 102): ("oxgate_park_daymark", "The gorge's mouth, the daymark")}
WORKS, FACE = "oxgate_park_ground", 3.0           # (no step of the ground is taller than its face is wide: tools/check_earth.py, E3)
LANDING_FACE = 5.0
BERTH, BERTH_FACE = -1.0, 6.0                     # the shore under the dock's floats: this deep, and up to the grass over this: 31.9 degrees at the steepest square, under the water; a bank a swimmer walks out over

DOCK_Z, RAMP_Z, STEPS_Z, PIER_Z = 7868.0, 7914.0, 7826.0, 8092.0
DOCK_X = round(R.shore(DOCK_Z) - 6.3, 1)            # (its concrete head on the shore's edge, 6.3 m in from its middle)
RAMP_X = round(R.shore(RAMP_Z + 14.5) + 1.4, 1)     # (the ramp's own top on the edge)
STEPS_X = round(R.shore(STEPS_Z) - 3.4, 1)          # (at the water's edge, as they are drawn)
PIER_X = round(R.shore(PIER_Z) - 3.4, 1)
DRIVE = (RAMP_X + 15.0, -8145.0, 7922.0, 5.0)       # the drive in from the park's road: x from and to, its middle, its width

# name, model, x, z, face, height (None: on the ground), (half its room along x and z, as it stands; a third number is how far it goes to the east, where that differs)
PLACES = [
    ("Shelter", "oxgate_park_shelter", -8192.0, 7788.0, "W", None, (4.8, 6.2)),
    ("Table1", "oxgate_picnic_table_painted", -8211.0, 7772.0, "S", None, (1.2, 0.8)),
    ("Table2", "oxgate_picnic_table_painted", -8206.5, 7805.0, "W", None, (0.8, 1.2)),
    ("Table3", "oxgate_picnic_table_painted", -8178.0, 7766.0, "W", None, (0.8, 1.2)),
    ("Landing", "kit_water_steps", STEPS_X, STEPS_Z, "E", 0.0, (7.3, 7.1)),
    ("Dock", "oxgate_river_dock", DOCK_X, DOCK_Z, "E", 0.9, (7.5, 9.6)),
    ("Ramp", "kit_boat_ramp", RAMP_X, RAMP_Z, "E", 1.0, (15.0, 20.0)),
    ("BaitStall", "oxgate_bait_stall", -8186.0, 7911.5, "S", None, (5.4, 5.2)),
    ("Pier", "kit_water_fishing_pier", PIER_X, PIER_Z, "E", 0.0, (24.8, 6.8, 4.3)),
    ("Table4", "oxgate_picnic_table_painted", -8209.0, 8076.0, "S", None, (1.2, 0.8)),
    ("Table5", "oxgate_picnic_table_painted", -8203.0, 8109.0, "W", None, (0.8, 1.2)),
    # down the gorge: the town's storm drain comes out 450 m up the river from where it swims; the county's gauge is where the bank is steep enough to walk out level
    ("Outfall", "kit_water_outfall", -8239.3, 8465.0, "E", 0.0, (10.0, 2.6, 12.0)),
    ("Raft", "kit_water_swim_raft", -8431.0, 8930.0, "E", 0.0, (4.3, 3.1, 2.6)),
    ("Table6", "oxgate_picnic_table_painted", -8344.0, 8918.0, "S", None, (1.2, 0.8)),
    ("Table7", "oxgate_picnic_table_painted", -8337.0, 8939.0, "W", None, (0.8, 1.2)),
    ("Gauge", "kit_water_gauge", -8187.8, 9400.0, "E", 0.0, (6.0, 2.0, 16.0)),
    ("Daymark", "kit_water_daymark", -8305.0, 10175.0, "E", 0.0, (0.9, 0.9)),
]
BENCHES = [(-8221.0, 7776.0), (-8222.0, 7796.0), (-8222.5, 7846.0), (-8220.0, 8072.0), (-8221.0, 8112.0), (-8222.0, 8128.0), (-8347.5, 8926.0), (-8347.5, 8933.0)]     # each looks west, over the river
BINS = [(-8214.0, 7790.0), (-8208.0, 7905.0), (-8219.0, 8084.0), (-8341.0, 8924.0)]
BOATS = [("HireBoat1", -3.6, -5.7), ("HireBoat2", 4.2, -5.7)]     # alongside the dock's outer float, in its own metres (its two inner berths open to the shore alone: a boat in one is walled in)
if BREAK == "berthed":
    BOATS = [("HireBoat1", -2.9, 1.7), ("HireBoat2", 4.4, 1.6)]
GRAVEL = "#9b968a"
BASIN = -3.2                                         # the bed under the dock
# paths, painted on the ground: x0, z0, x1, z1. The drive, the walk behind the shore, and its ways off to each thing
PATHS = [(DRIVE[0], DRIVE[2] - DRIVE[3] / 2, DRIVE[1], DRIVE[2] + DRIVE[3] / 2), (-8219.0, 7760.0, -8217.0, 7894.0), (-8217.0, 7787.0, -8197.0, 7789.0),
         (STEPS_X + 1.0, STEPS_Z - 3.0, -8219.0, STEPS_Z + 3.0), (DOCK_X + 6.4, DOCK_Z - 1.2, -8219.0, DOCK_Z + 1.2),
         (-8217.0, 8051.0, -8215.0, 8140.0), (PIER_X + 3.5, PIER_Z - 1.2, -8217.0, PIER_Z + 1.2)]
TREES = [(-8204.0, 7762.0, 9.5), (-8171.0, 7793.0, 11.0), (-8183.0, 7822.0, 10.0), (-8206.0, 7838.0, 9.0), (-8168.0, 7844.0, 10.5), (-8199.0, 7861.0, 10.0), (-8172.0, 7873.0, 9.0),
         (-8204.0, 7884.0, 8.5), (-8199.0, 8063.0, 10.0), (-8178.0, 8078.0, 11.0), (-8207.0, 8094.0, 8.5), (-8174.0, 8106.0, 9.5), (-8196.0, 8124.0, 10.5), (-8207.0, 8140.0, 9.0), (-8172.0, 8137.0, 10.0),
         (-8340.0, 8911.0, 10.5), (-8329.0, 8921.0, 9.0), (-8345.0, 8945.0, 11.0), (-8326.0, 8936.0, 10.0), (-8336.0, 8882.0, 9.5), (-8322.0, 8872.0, 10.5)]
# Not placed: kit_boardwalk (the shelf slopes 5 cm in a metre to the water's edge and is dry grass: nobody needs a deck over it) and kit_water_edge_rail (the park has the river's
# own rail at the dock, and a rail along a beach keeps nobody from anything).
BASIS = {"S": (1, 0, 0, 0, 1, 0, 0, 0, 1), "N": (-1, 0, 0, 0, 1, 0, 0, 0, -1), "E": (0, 0, 1, 0, 1, 0, -1, 0, 0), "W": (0, 0, -1, 0, 1, 0, 1, 0, 0)}


def spot(face, at, p):
    """A place in a thing's own metres, on the map."""
    b = BASIS[face]
    return at[0] + b[0] * p[0] + b[2] * p[1], at[1] + b[6] * p[0] + b[8] * p[1]


def earthworks():
    """The ground the things at the water need: a basin the dock's boats float in, and ground up under the ramp's foot and behind the landing's wall."""
    box = lambda x0, z0, x1, z1: [[round(x0, 1), round(z0, 1)], [round(x1, 1), round(z0, 1)], [round(x1, 1), round(z1, 1)], [round(x0, 1), round(z1, 1)]]
    basin = {"how": "set", "y": BASIN, "line": box(DOCK_X - 14.0, DOCK_Z - 12.0, DOCK_X + (6.3 if BREAK == "steepberth" else 1.3), DOCK_Z + 10.0)}      # (for the outer float's piles; until 2026-12-24 it ran on under the shore, whose bank fell 3.2 m in 2 m: a swimmer could not get out)
    berth = {"how": "cut", "y": BERTH, "line": box(DOCK_X - 6.0, DOCK_Z - 15.0, DOCK_X + 8.3, DOCK_Z + 15.0)}
    under = {"how": "fill", "y": -1.25, "line": box(RAMP_X - (18.0 if BREAK == "shortfoot" else 22.0), RAMP_Z + 7.0, RAMP_X - 1.0, RAMP_Z + 20.5)}
    # past the ramp's foot (x RAMP_X - 14.6, 0.8 m under the water) the ground carries on down as the ramp does, 1 in 7 or so, for a car that rolls off its end; it was a step of
    # 0.45 m and then 2.75 m down in 3 until 2026-12-24, and the car was lost
    foot = {"how": "fill", "y": -0.85, "line": box(RAMP_X - 18.1, RAMP_Z + 7.0, RAMP_X - 1.0, RAMP_Z + 20.5)}
    behind = {"how": "fill", "y": 1.0, "line": box(STEPS_X - 3.7, STEPS_Z - 11.0, STEPS_X + 9.0, STEPS_Z + 11.0)}
    levels = ([] if BREAK == "dryberth" else [basin]) + ([] if BREAK == "hung" else [under] if BREAK == "shortfoot" else [under, foot])
    out = [{"name": WORKS, "kind": "works", "ways": R.OWN_WAYS + [R.ROAD], "face": FACE, "bare": True, "levels": levels, "ramps": []}]
    if BREAK not in ("dryberth", "steepberth"):
        out.append({"name": WORKS + "_berth", "kind": "works", "ways": R.OWN_WAYS + [R.ROAD], "face": BERTH_FACE, "bare": True, "levels": [berth], "ramps": []})
    if BREAK != "hung":
        out.append({"name": WORKS + "_landing", "kind": "works", "ways": R.OWN_WAYS + [R.ROAD], "face": LANDING_FACE, "bare": True, "levels": [behind], "ramps": []})
    return out


def places():
    out = [list(p) for p in PLACES]
    if BREAK == "inroad":
        next(p for p in out if p[0] == "BaitStall")[3] = DRIVE[2]
    if BREAK == "twice":
        out.append(["Table6", "oxgate_picnic_table_painted", -8192.0, 7790.0, "S", None, (1.2, 0.8)])
    return out


def cell_of(x, z):
    return math.floor(x / CELL + 0.5), math.floor(z / CELL + 0.5)


def cells():
    return [{"at": list(k), "block": "base:" + name} for k, (name, _) in SQUARES.items() if os.path.exists(os.path.join(BLOCKS, name + ".tscn"))]


def scene(k):
    """A square's block scene, as text."""
    name, title = SQUARES[k]
    cx, cz = k[0] * CELL, k[1] * CELL
    mine = [p for p in places() if cell_of(p[2], p[3]) == k]
    n = lambda v: ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) > 5e-4 else "0"
    res = ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "stand_at", "paint", "spawn")]
    res += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m) for m in sorted({p[1] for p in mine})]
    things = [["base:bench", round(x - cx, 1), round(z - cz, 1), 270] for x, z in BENCHES if cell_of(x, z) == k] + [["base:bin", round(x - cx, 1), round(z - cz, 1), 0] for x, z in BINS if cell_of(x, z) == k]
    leaves = ("#66944f", "#5a8a4c", "#4f7e45")
    trees = [{"models": ["models/tree_oak.glb"], "leaves": [leaves[i % 3]], "height": [h, h + 0.4], "kind": "tree", "count": 1, "area": [round(x - cx - 0.1, 1), round(z - cz - 0.1, 1), round(x - cx + 0.1, 1), round(z - cz + 0.1, 1)],
              "gap": 0.5, "seed": 8200 + i, "clear": [], "anywhere": True} for i, (x, z, h) in enumerate(TREES) if cell_of(x, z) == k]
    more = {"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": trees, "street_things": things, "street_mix": False}
    out = ["[gd_scene format=3]", ""] + res + ["", '[node name="%s" type="Node3D"]' % name, 'script = ExtResource("block")', 'title = "%s"' % title,
           "ground_color = Color(0.372549, 0.431373, 0.282353, 1)", "more = " + json.dumps(more), 'metadata/about = "Written by tools/make_oxgate_park.py: change the tool and run it with --write."', "",
           '[node name="Buildings" type="Node3D" parent="."]', ""]
    for who, model, x, z, face, y, _ in mine:
        parent, inside = "Buildings", who
        if y is not None:                       # (at the water: a height of its own, so it stands under a node that keeps it there)
            out += ['[node name="%s" type="Node3D" parent="."]' % who, "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)" % (n(x - cx), n(z - cz)), 'script = ExtResource("stand_at")', "height = %s" % n(y), "metadata/pad = false", ""]
            parent, inside, x, z = who, "Model", cx, cz
        out += ['[node name="%s" parent="%s" instance=ExtResource("%s")]' % (inside, parent, model),
                "transform = Transform3D(%s, %s, 0, %s)" % (", ".join(map(str, BASIS[face])), n(x - cx), n(z - cz)), "metadata/pad = false"]
        if model == "oxgate_bait_stall":
            out += ["metadata/walk_in = true"]
        out += [""]
    out += ['[node name="Paths" type="Node3D" parent="."]', ""]
    for i, (x0, z0, x1, z1) in enumerate(PATHS):
        if cell_of((x0 + x1) / 2, (z0 + z1) / 2) == k:
            c = [int(GRAVEL[j:j + 2], 16) / 255.0 for j in (1, 3, 5)]
            out += ['[node name="Path%d" type="Node3D" parent="Paths"]' % (i + 1), "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)" % (n((x0 + x1) / 2 - cx), n((z0 + z1) / 2 - cz)),
                    'script = ExtResource("paint")', "size = Vector2(%s, %s)" % (n(x1 - x0), n(z1 - z0)), "color = Color(%.3f, %.3f, %.3f, 1)" % tuple(c), ""]
    if cell_of(DOCK_X, DOCK_Z) == k:
        out += ['[node name="Things" type="Node3D" parent="."]', ""]
        for who, bx, bz in BOATS:
            x, z = spot("E", (DOCK_X, DOCK_Z), (bx, bz))
            out += ['[node name="%s" type="Node3D" parent="Things"]' % who, "transform = Transform3D(%s, %s, %s, %s)" % (", ".join(map(str, BASIS["S"])), n(x - cx), n(0.1 - BASIN), n(z - cz)), 'script = ExtResource("spawn")', 'thing = "base:motorboat"', "asleep = false", ""]      # (its height is over the ground there: the basin's bed)
    return "\n".join(out)


def check():
    m = json.load(open(MAP, encoding="utf-8"))
    bad = []

    def ok(name, good, note):
        print("  %-52s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    if BREAK and BREAK not in FAULTS:
        print("no such fault: %s" % BREAK)
        return 2
    works = m["earthworks"]
    mine = earthworks()
    names = [e["name"] for e in works]
    if BREAK in ("", "stale"):
        held = [e for e in works if e["name"].startswith(WORKS)] == json.loads(json.dumps(mine))
        after = R.NORTH in names and WORKS in names and names.index(WORKS) > names.index(R.NORTH)
        wrong = [name for k, (name, _) in SQUARES.items() if not os.path.exists(os.path.join(BLOCKS, name + ".tscn")) or open(os.path.join(BLOCKS, name + ".tscn"), encoding="utf-8").read() != scene(k) + ("x" if BREAK == "stale" else "")]
        absent = [c["block"] for c in cells() if c not in m["cells"]]
        ok("the map and the scenes hold what this tool writes", held and after and not wrong and not absent and len(cells()) == len(SQUARES),
           "the ground %s, %s the north shore's; scenes not as written: %s; not in the map's cells: %s" % ("as written" if held else "NOT as written", "after" if after else "NOT after", ", ".join(wrong) or "none", ", ".join(absent) or "none"))
        gd = open(os.path.join(HERE, "oxgate_gorge.gd"), encoding="utf-8").read()
        ok("the game's check looks where these things are", "const DOCK := Vector2(%.1f, %.1f)" % (DOCK_X, DOCK_Z) in gd and "const LANDING := Vector2(%.1f, %.1f)" % (STEPS_X, STEPS_Z) in gd and "const RAFT := Vector2(%.1f, %.1f)" % next((p[2], p[3]) for p in PLACES if p[0] == "Raft") in gd, "tools/oxgate_gorge.gd, G18 to G21, the raft where it is; the dock at (%.1f, %.1f), the landing at (%.1f, %.1f)" % (DOCK_X, DOCK_Z, STEPS_X, STEPS_Z))
    base = [e for e in works if e["name"].startswith("oxgate_") and not e["name"].endswith("_roll") and not e["name"].startswith(WORKS)]
    if BREAK in ("dugpier", "spill"):              # (in this check's copy of the ground alone)
        px, pz = next((p[2], p[3]) for p in places() if p[0] == "Pier") if BREAK == "dugpier" else (-8222.0, 8170.0)
        mine = mine + [{"name": WORKS + "_break", "face": 1.0, "levels": [{"how": "set", "y": -8.0 if BREAK == "dugpier" else 2.0, "line": [[px - 30, pz - 8], [px + 6, pz - 8], [px + 6, pz + 8], [px - 30, pz + 8]]}]}]
    land = E.Land(m)
    before, ground = R.Cut(land.at, base).at, R.Cut(land.at, base + mine).at
    P = places()
    by = {p[0]: p for p in P}

    if BREAK == "onbank":
        by["Shelter"][2] += 90.0
    # 1. everything on the ground stands on the flat, dry
    off = []
    for who, _, x, z, _, y, half in P:
        if y is None:
            hx, hz = half[:2]
            g = [ground((x + a * hx, z + b * hz)) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            if min(g) < 0.9 or max(g) - min(g) > 0.1:
                off.append("%s (%.2f to %.2f m)" % (who, min(g), max(g)))
    for x, z in BENCHES + BINS + [t[:2] for t in TREES]:
        if abs(ground((x, z)) - 1.0) > 0.1:
            off.append("(%.0f, %.0f) at %.2f m" % (x, z, ground((x, z))))
    ok("what stands on the grass stands on flat, dry ground", not off, "%d things, benches, bins and trees; off it: %s" % (len(P) + len(BENCHES) + len(BINS) + len(TREES), ", ".join(off) or "none"))

    # 2. nothing in another's room, in the drive, in the park's road or under the bridge
    room = [(p[0], p[2] - p[6][0], p[3] - p[6][1], p[2] + p[6][-1 if len(p[6]) == 3 else 0], p[3] + p[6][1]) for p in P]
    room += [("bench", x - 0.5, z - 1.0, x + 0.5, z + 1.0) for x, z in BENCHES] + [("bin", x - 0.4, z - 0.4, x + 0.4, z + 0.4) for x, z in BINS] + [("tree", x - 1.0, z - 1.0, x + 1.0, z + 1.0) for x, z, _ in TREES]
    room += [("the drive", DRIVE[0], DRIVE[2] - DRIVE[3] / 2, DRIVE[1], DRIVE[2] + DRIVE[3] / 2), ("the walk", -8219.0, 7760.0, -8217.0, 7894.0), ("the south walk", -8217.0, 8051.0, -8215.0, 8140.0), ("the bridge", -8450.0, 7938.0, -8050.0, 7962.0)]
    over = ["%s and %s" % (a[0], b[0]) for i, a in enumerate(room) for b in room[i + 1:] if a[1] < b[3] - 0.01 and b[1] < a[3] - 0.01 and a[2] < b[4] - 0.01 and b[2] < a[4] - 0.01]
    road = next(w for w in m["ways"] if w["name"] == R.ROAD)["run"]
    for a in room:
        if a[0] in ("the drive", "the bridge"):
            continue
        near = min(E.seg_dist((min(max(q, a[1]), a[3]), min(max(s, a[2]), a[4])), u[:2], v[:2]) for u, v in zip(road, road[1:]) for q in (a[1], a[3]) for s in (a[2], (a[2] + a[4]) / 2, a[4]))
        if near < 6.0:
            over.append("%s and the park's road, %.1f m" % (a[0], near))
    ok("each thing has room of its own", not over, "%d looked at; in each other's way: %s" % (len(room), ", ".join(over) or "none"))

    # 3. the dock's boats float, all of each, and its piles are in the bed
    dock = by["Dock"]
    keel = max(ground(spot("E", (DOCK_X, DOCK_Z), (bx + a, bz + b))) for _, bx, bz in BOATS for b in (-1.0, 0.0, 1.0) for a in (-2.6, -1.3, 0.0, 1.3, 2.6))
    out_way = max(ground(spot("E", (DOCK_X, DOCK_Z), (bx, bz - d))) for _, bx, bz in BOATS for d in range(0, 30, 2))
    solid = R.triangles("oxgate_river_dock", "solid-colonly")
    piles = sorted({(round(p[0]), round(p[2])) for t in solid for p in t if p[1] < -4.0})
    short = max(dock[5] - 4.2 - ground(spot("E", (DOCK_X, DOCK_Z), q)) for q in piles)
    hit = []                                      # (a boat on its mooring, and all its way out west, clear of the dock's own solid)
    for who, bx, bz in BOATS:
        for t in solid:
            lo = [min(q[k] for q in t) for k in range(3)]
            hi = [max(q[k] for q in t) for k in range(3)]
            if dock[5] + hi[1] > -0.6 and hi[0] > bx - 2.6 and lo[0] < bx + 2.6 and lo[2] < bz + 1.05:
                hit.append(who)
                break
    ok("the hire boats float at the dock", keel <= -0.8 and not hit and out_way <= -1.5 and short <= 0.0,
       "the bed %.2f m down at the least under either boat and %.2f m on the way out; walled in by the dock: %s; %d piles, the shortest %.2f m into the bed" % (-keel, -out_way, ", ".join(hit) or "none", len(piles), -short))

    # 3b. a swimmer walks out anywhere along the dock's shore: no 2 m square of it steeper than 32 degrees; and the floats lie over water, not on the ground
    steep = (0.0, 0, 0)
    for z in range(7852, 7884, 2):
        for x in range(-8242, -8228, 2):
            a, b, c, d = ground((float(x), float(z))), ground((float(x + 2), float(z))), ground((float(x + 2), float(z + 2))), ground((float(x), float(z + 2)))
            steep = max(steep, (math.degrees(math.atan(max(math.hypot(b - a, c - b), math.hypot(c - d, d - a)) / 2.0)), x, z))
    low = max(ground((x / 2.0, z / 2.0)) for x in range(-16488, -16473) for z in range(2 * 7859, 2 * 7875 + 1))
    ok("a swimmer walks out over the shore by the dock", steep[0] <= 32.0 and low <= -0.5, "%.1f degrees at the steepest, at (%d, %d); the ground %.2f m under the water at the least below the floats (they reach 0.29 m down)" % (steep[0], steep[1], steep[2], -low))

    # 4. the ramp and the landing's steps come out of the ground, and are held up: the ground never stands through them, and is near their feet
    def top(model, x, z):
        best = None
        for (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) in TOPS[model]:
            d = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
            if abs(d) < 1e-9:
                continue
            a = ((z1 - z2) * (x - x2) + (x2 - x1) * (z - z2)) / d
            c = ((z2 - z0) * (x - x2) + (x0 - x2) * (z - z2)) / d
            if a >= 0 and c >= 0 and a + c <= 1:
                y = a * y0 + c * y1 + (1 - a - c) * y2
                best = y if best is None else max(best, y)
        return best
    TOPS = {k: R.triangles(k, "solid-colonly") for k in ("kit_boat_ramp", "kit_water_steps")}
    ramp = by["Ramp"]
    through, hang = [], 0.0
    for a in (-16.4, -14.5, -12.6):
        for b in range(-28, -4):
            t = top("kit_boat_ramp", a, b / 2.0)
            g = ground(spot("E", (ramp[2], ramp[3]), (a, b / 2.0)))
            if t is not None:
                if g > ramp[5] + t + 0.02:
                    through.append("the ramp at %.1f, %.2f m" % (b / 2.0, g - ramp[5] - t))
                if b < -20:
                    hang = max(hang, ramp[5] + t - 0.35 - g)
    st = by["Landing"]
    for a in (-2.5, 2.5):
        for b in range(1, 29):
            t = top("kit_water_steps", a, -b / 4.0)
            g = ground(spot("E", (st[2], st[3]), (a, -b / 4.0)))
            if t is not None and g > t + 0.02:
                through.append("the landing at %.2f, %.2f m" % (-b / 4.0, g - t))
    behind = min(ground(spot("E", (st[2], st[3]), (a, b))) for a in (-6.0, -3.0, 0.0, 3.0, 6.0) for b in (1.1, 2.0, 3.0, 4.0))
    ok("the ramp and the steps run down into the water", not through and hang <= 0.8 and behind >= 0.95,
       "ground through them: %s; the ramp's foot %.2f m over the bed at the most; the ground behind the landing's wall %.2f m at the lowest" % (", ".join(through[:3]) or "none", hang, behind))

    # 5. the piers' piles reach the bed, and the shore either side is as it was
    pier = by["Pier"]
    deep = min(ground(spot("E", (pier[2], pier[3]), (a, -b))) for a in (-2.8, 0.0, 6.4) for b in range(0, 25, 3))
    moved = [(x, z) for z in range(7700, 8200, 2) for x in range(-8260, -8140, 2) if abs(ground((x, z)) - before((x, z))) > 0.02
             and not (abs(z - DOCK_Z) <= 15.1 or RAMP_Z + 7 <= z <= RAMP_Z + 20.5 or abs(z - STEPS_Z) <= 11)]
    ok("the fishing pier stands on the bed", deep > -5.5, "the bed %.1f m down at the deepest, its piles 5.5 m" % -deep)
    ok("no ground moved but at the dock, the ramp and the landing", not moved, "%d places moved elsewhere%s" % (len(moved), ", the first (%d, %d)" % moved[0] if moved else ""))
    # 5b. past the ramp's foot: no step off the concrete, and no steeper than 1 in 4 for the next 4 m, across the ramp's width
    foot = by["Ramp"][2] - 14.6
    step = max(1.0 - 1.8 - ground((foot - 0.1, z)) for z in (7926.5, 7928.5, 7930.5))
    falls = [(ground((foot - a / 4.0, z)) - ground((foot - (a + 2) / 4.0, z))) / 0.5 for a in range(0, 15) for z in (7926.5, 7928.5, 7930.5)]
    ok("a car can roll off the ramp's foot and back on", step <= 0.15 and max(falls) <= 0.25,
       "a step of %.2f m off the concrete (0.15 at most); the 4 m past it fall 1 in %.1f at the steepest (1 in 4), to %.2f m under the water" % (step, 1.0 / max(max(falls), 0.001), -ground((foot - 4.0, 7928.5))))
    # 6. down the gorge: the drain's stair and wall meet the ground, the gauge's walk comes out level on the bank, the raft floats over water to dive in, every pile
    #    reaches the bed, and a boat on the river's middle passes the raft and the daymark
    out, raft, gauge, mark = by["Outfall"], by["Raft"], by["Gauge"], by["Daymark"]
    at_ = lambda p, a, b: ground(spot("E", (p[2], p[3]), (a, b)))
    if BREAK == "gauge":
        gauge[2] -= 8.0
    if BREAK == "midraft":
        raft[2] -= 45.0
    lawn = [at_(out, a, b) for a in (-2.4, 0.0, 2.4) for b in (8.0, 10.0, 12.0)]
    walk = [at_(gauge, a, 16.0) for a in (-0.6, 0.0, 0.6)]
    under = [at_(gauge, a, b / 2.0) for a in (-0.6, 0.6) for b in range(0, 31)]
    dive = max(at_(raft, a, b) for a in (-3.0, 0.0, 3.0, 5.0) for b in (-4.5, -2.0, 0.0, 2.4))
    bed = min([at_(out, a, b) for a in (-2.5, 2.5) for b in (0.0, -6.5)] + [at_(gauge, 0.0, -4.0), at_(mark, 0.0, 0.0), at_(raft, 0.0, 0.0)])
    import re as re_
    row = re_.search(r"const MIDDLE := \[(.*?)\]\n", open(os.path.join(HERE, "oxgate_gorge.gd"), encoding="utf-8").read())[1]
    mid = [tuple(map(float, q)) for q in re_.findall(r"Vector2\((-?[\d.]+), (-?[\d.]+)\)", row)]
    past = {p[0]: min(E.seg_dist((p[2], p[3]), a, b) for a, b in zip(mid, mid[1:])) for p in (raft, mark)}
    ok("the shelf's and the mouth's things meet the ground and the bed", 0.9 <= min(lawn) and max(lawn) <= 1.1 and 4.6 <= min(walk) and max(walk) <= 5.05 and max(under) <= 4.9 and dive <= -2.5 and bed >= -5.0 and min(past.values()) >= 25.0,
       "the ground at the drain's stair %.2f to %.2f m; at the end of the gauge's walk (5.00) %.2f to %.2f; the water %.1f m deep at the least round the raft; the bed %.1f m down at the most under a pile (they reach 5.5); the raft %.0f m and the daymark %.0f m from the boats' middle line" % (
           min(lawn), max(lawn), min(walk), max(walk), -dive, -bed, past["Raft"], past["Daymark"]))
    print("OXGATE_PARK: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--write" in sys.argv[1:] and not BREAK:
        for k, (name, _) in SQUARES.items():
            with open(os.path.join(BLOCKS, name + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
                f.write(scene(k))
            print("wrote mods/base/blocks/%s.tscn" % name)
        sys.exit(0)
    sys.exit(check())
