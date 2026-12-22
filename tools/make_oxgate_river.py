#!/usr/bin/env python3
"""Oxgate's river at Main: the gorge, cut into the land, and Main Street's bridge over it
(docs/towns/oxgate_slice.md, section 3; docs/towns/oxgate_brief.md, "The water, first").

    python tools/make_oxgate_river.py                 checks what it would write (OXGATE_RIVER: PASS / FAIL)
    python tools/make_oxgate_river.py --break=NAME    a made fault, which must FAIL:
        park (the park's ground left a metre high), wet (the bridge's west end put out on the bank's slope),
        steep (the west bank's spurs given an 8 m face, steeper than a person climbs), mirror (no spurs: the west
        bank a ruled line, the east bank's twin), deck (a place of the bridge put on a corner of the squares),
        dry (the river's bed raised over the water)
      and four made in a copy of the map, the tool left right (what a stale or damaged region.json looks like):
        prior (the map as it was before the river), nocut (the earthworks gone), noy (one place of the deck with
        no height of its own), sag (one place of the deck 14 m low), nostair (the stair's square not in the map),
        noroad (the north road down not in the map), nojoin (Water Street without the road's place), nobench (the
        road's bench not in the gorge's earthwork: the road hangs over the bank)
      and two more in the tool: stair (the stair stood 3 m low, its flights under the bank), roadsteep (the road
        down in 200 m less: 13 in 100)
    python tools/make_oxgate_river.py --write         writes the stair's block scene (mods/base/blocks/oxgate_gorge_stair.tscn)

tools/make_region.py reads it: lower() sets the gorge's corners in the map's "heights", earthworks() goes into
the map's "earthworks", and bridge() turns the places of `row_5_1` over the gorge into a deck with a height of
its own at every place, level from end to end, wearing Main's own look there: its kerbs and its two walks, 3.7 m
wide (the stair and the lift meet the south one). The river is in no list of rivers or waters: the sea lies at 0 everywhere (core/city.gd),
so ground below 0 is the river, and the map tool's own rules for a river (a valley 900 m wide, roads refused
within 200 m, a bridge 14 m up inside the gorge) never see it.

How it is made:
  1. lower(): three lines of the 100 m corners go down, after the roads are laid. Two to the river's bed (BED),
     one to the park's level (PARK) at the foot of the east bank. The far country is drawn from the corners
     alone (core/city.gd _build_far_country), so the gorge shows from across the map. The town's own corners,
     from Water Street east, do not move.
  2. oxgate_gorge: an earthwork (core/earthworks.gd, which works to 2 m). Its first level is the gorge's whole
     footprint and changes no height: inside it the land does not roll and no field, wall or tree is planted by
     rule. Its second sets the park flat from the foot of the bank to the shore, and takes the last 12 m down
     to the bed as a stone slope: a swimmer wades out anywhere (mods/base/movement/on_foot.json lets a swimmer
     pull out over 1.1 m and no more, and the game has no ladder). The shore wanders a few metres.
  3. oxgate_gorge_west: three spurs of the west bank, each a fill of its own size at uneven distances, the
     middle one under the bridge's west end. Without them the west bank is a ruled line and the east bank's twin.

  4. The bluff stair (art/oxgate_gorge_stair.py: 173 steps, 28.43 m) is a block scene on the bank's square beside the
     bridge, stood at a height of its own (core/blocks/stand_at.gd): its foot on the park at 1.00 m, its open top at
     29.43 m, the bridge's walk. It stands on its own walls, up to 2.9 m over the bank; no ground is moved for it.
     With it a plain landing, a stand-in until the bridge's own model brings the stone one.

The check reads the map as it is stored, and first holds it to what this tool writes: the corners, the two
earthworks and every place of the deck, to 5 cm. Only a fault made in the tool itself is built from the tool.

REACH says which corners are lowered so far, north to south; a piece at a time. Its two ends close as slopes,
100 m long, until the next piece opens them.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""

MAIN = 7950.0                                   # Main Street's middle line (row_5_1)
WAY = "row_5_1"
CELL = 100.0
STREET = -8050.0                                # Water Street's middle line (col_-5_1): the bridge's east end
TOP = -8063.0                                   # the top of the east bank: Water Street's walk and its rail stand east of this
FOOT = -8150.0                                  # the foot of the east bank, where the park's flat ground starts (a line of corners)
SHORE = -8230.0                                 # the park's edge on the water, give or take its wander
PARK = 2.0 if BREAK == "park" else 1.0          # the park over the water (a swimmer pulls out over 1.1 m at most)
BED = 0.5 if BREAK == "dry" else -4.0           # the river's bed (the map's other rivers: RIVER_BED)
SLOPE = 12.0                                    # the stone slope at the shore: metres from the park's level to the bed
FACE_W = 8.0 if BREAK == "steep" else 60.0      # the west bank's spurs come up to their tops over this
WEST_END = -8417.0 if BREAK == "wet" else -8450.0   # the bridge's west end: a corner of the squares, on the west bank's top
REACH = (76, 84)                                # the corners lowered so far, by their row: z 7550 to 8350, the park's length
BED_COLS, FOOT_COL = (-83, -82), -81            # the corners at x -8350 and -8250 are the bed; those at -8150 the park
PARK_Z = (7560.0, 8320.0)                       # the park, north to south (the signed drawing's)
STEP = 20.0                                     # a line's places are this far apart
DECK = [-8097.0, -8129.0, -8161.0, -8193.0, -8225.0, -8257.0, -8289.0, -8321.0, -8353.0, -8385.0, -8417.0]   # the bridge's places between its ends, 32 m apart (the slice's piers)
OWN_WAYS = [WAY, "col_-5_1", "farm_town_link"]  # the roads that meet at the bridge's east end: the cut is built for them
# The west bank's spurs: (middle z, half its length along the bank, how far east its nose comes, its top). Uneven on purpose:
# a shoulder in the north, the bridge's own abutment, and a long low point in the south that pushes the water's edge out.
SPURS = [] if BREAK == "mirror" else [(7650.0, 95.0, -8380.0, 22.0), (7965.0, 105.0, -8390.0, 28.0), (8228.0, 140.0, -8332.0, 7.0)]
EAST_CORNER, WEST_CORNER = (-80, 80), (-84, 80)  # the bridge's two ends, as corners of the squares: the west one is raised to the east one's height, and the deck is level
LOOK = {"name": "main_street", "within": [-8250.0, MAIN, 212.0]}    # the bridge wears Main's look: kerbs and a walk each side (mods/base/ways/ways_look.json)
TOOL_FAULTS = ("park", "wet", "steep", "mirror", "deck", "dry", "stair", "roadsteep")
MAP_FAULTS = ("prior", "nocut", "noy", "sag", "nostair", "noroad", "nojoin", "nobench")
WALK = 29.43                                    # the bridge's walks, as the game stands a person on them (the road's 29.20 + 0.08 + the 0.15 kerb)
STAIR_CELL = (-81, 80)                          # the square the stair's block is on: the bank south of the bridge's east end
STAIR_AT = (-8104.0, -2.0 if BREAK == "stair" else PARK, 7966.5)    # the stair's middle, and its foot's height (art/oxgate_gorge_stair.py)
STAIR_LEN, STAIR_RISE = 84.0, 28.43             # its length, and its rise from the park to the walk; 3 m level at each end
LANDING = (-8062.0, -8055.5, 7961.0, 7969.5)    # the stand-in landing at the stair's head: x west to east, z north to south
SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_stair.tscn")
ROAD = "oxgate_park_road_north"                 # the north road down, from Water Street to the park (the slice's drawing: 318 m at 9.5 in 100)
ROAD_TOP = (STREET, 7602.0)                     # where it leaves Water Street: a place of its own on that road
ROAD_BENDS = [(-8064.9, 7616.9), (-8074.8, 7634.8)]   # it leaves at 45 degrees and comes round to the bank's line in two bends of 16 (no bend of a way is over 20, tools/check_ways.py)...
ROAD_FOOT = (-8139.0, MAIN - 35.0)              # ...and runs straight down the bank's face to its foot, the bank's own ground within 2 m of it all the way...
ROAD_END = (-8152.0, MAIN - 8.0)                # ...then out onto the park, level, to the bridge's north edge, between two of its piers and clear of the stair's foot
ROAD_N = 8 if BREAK == "roadsteep" else 10      # its stretches down the bank, each some 32 m
ROAD_MOUTH = 0.25                               # the road's fall over its first stretch, at Water Street: all but level
ROAD_W = 18.0                                   # the bench cut and filled for it in the bank (the Branches' lake ramp: 18 m)
ROAD_BED = 0.12                                 # the bench lies this far under the road (core/ways.gd pulls the land to the road itself)
BANK_W = -8443.0                                # where the west bank starts down (7 m east of the corners at -8450)


def lower(H):
    """The gorge's corners, set in the map's heights (H: (i, j) -> metres) once the roads are laid."""
    for j in range(REACH[0], REACH[1] + 1):
        for i in BED_COLS:
            H[(i, j)] = BED
        H[(FOOT_COL, j)] = PARK
    if EAST_CORNER in H:
        H[WEST_CORNER] = H[EAST_CORNER]         # the bridge's west landing comes up 0.9 m to its east one: a level deck
    return H


def corners():
    """The corners lower() sets."""
    return [(i, j) for j in range(REACH[0], REACH[1] + 1) for i in BED_COLS + (FOOT_COL,)] + [WEST_CORNER]


def shore(z):
    """The park's edge on the water at z: it wanders a few metres."""
    return SHORE + 2.5 * math.sin(z / 53.0 + 0.7) + 1.5 * math.sin(z / 23.0 + 2.1)


def spur(mid, half, nose, top):
    n = int(round(2 * half / 15.0))
    line = [[BANK_W - 32.0, mid - half]]
    for k in range(n + 1):
        u = k / n
        line.append([round(BANK_W + (nose - BANK_W) * math.sin(math.pi * u) ** 0.8, 1), round(mid - half + 2 * half * u, 1)])
    line.append([BANK_W - 32.0, mid + half])
    return {"how": "fill", "y": top, "line": line}


def road_run(top_y):
    """The north road's places, each with a height of its own: all but level from Water Street's (the land's there) to
    its first bend, an even fall from there to the bank's foot, then level across the park to the bridge."""
    foot = ROAD_FOOT if BREAK != "roadsteep" else (ROAD_FOOT[0], ROAD_FOOT[1] - 120.0)      # (the fault: the same fall in 200 m)
    line = [ROAD_TOP] + ROAD_BENDS
    a = line[-1]
    line += [(round(a[0] + (foot[0] - a[0]) * k / ROAD_N, 1), round(a[1] + (foot[1] - a[1]) * k / ROAD_N, 1)) for k in range(1, ROAD_N + 1)]
    far = [0.0]
    for p, q in zip(line, line[1:]):
        far.append(far[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    # Its mouth is all but level, as a road is built out to the brow before it tips over: ROAD_MOUTH of fall in the first
    # stretch, the even fall after it. (Falling from the first metre it was up to 1 m under the bank's flat top there, where
    # no wall is drawn so near a junction, and the grass stood through the junction's own surface.)
    brow = top_y - ROAD_MOUTH
    return [[p[0], p[1], round(top_y - ROAD_MOUTH * d / far[1] if d <= far[1] else brow + (PARK - brow) * (d - far[1]) / (far[-1] - far[1]), 2)] for p, d in zip(line, far)] \
        + [[ROAD_END[0], ROAD_END[1], PARK]]


def road_bench(run):
    """The bench under the road, for the gorge's earthwork: the road's own line, ROAD_BED under it, from 12 m off Water
    Street (that road's own shoulder and its blend lie nearer) to the park."""
    a, b = run[0], run[1]
    t = 12.0 / math.hypot(b[0] - a[0], b[1] - a[1])
    first = [round(a[k] + (b[k] - a[k]) * t, 2) for k in range(3)]
    return {"width": ROAD_W, "run": [[x, z, round(y - ROAD_BED, 2)] for x, z, y in [first] + run[1:]]}


def roads(ways, land):
    """The north road down: a way of its own, in a cut all its length (a wall where the bank stands over it, none
    where it falls away), and a place for it on Water Street. `land(p)` is the map's land at p."""
    street = next(v for v in ways if v["name"] == "col_-5_1")
    if not any(abs(p[0] - ROAD_TOP[0]) < 0.5 and abs(p[1] - ROAD_TOP[1]) < 0.5 for p in street["run"]):
        n = next(k for k, p in enumerate(street["run"]) if p[1] > ROAD_TOP[1])
        street["run"].insert(n, [ROAD_TOP[0], ROAD_TOP[1]])
    run = road_run(land(ROAD_TOP))
    ways[:] = [v for v in ways if v["name"] != ROAD]
    # One way, down: it leaves Water Street's southbound side at 45 degrees, which a car coming up could only leave by
    # a turn of 135 degrees towards Main. The south road is the way up ("down one and up the other", the slice).
    ways.append({"name": ROAD, "kind": "country", "lanes": 2, "speed": 9, "rank": 1, "one_way": True, "run": run, "cut": [[0, len(run) - 1]]})
    return ways[-1]


def earthworks(road=None):
    """`road`: the north road's places (roads() makes them), for the bench under it."""
    z0, z1 = (REACH[0] - 1.5) * CELL + 2.0, (REACH[1] - 0.5) * CELL + 98.0       # the footprint: the lowered corners and the slopes at both ends
    n = int(round((PARK_Z[1] - PARK_Z[0]) / STEP))
    zs = [PARK_Z[0] + k * STEP for k in range(n + 1)]
    gorge = {"name": "oxgate_gorge", "kind": "works", "ways": OWN_WAYS, "face": SLOPE, "bare": True,
             "levels": [{"how": "cut", "y": 60.0, "line": [[BANK_W - 5.0, z0], [TOP, z0], [TOP, z1], [BANK_W - 5.0, z1]]},
                        {"how": "set", "y": PARK, "line": [[round(shore(z) - SLOPE, 1), z] for z in zs] + [[FOOT + 10.0, PARK_Z[1]], [FOOT + 10.0, PARK_Z[0]]]}],
             "ramps": [road_bench(road)] if road else []}
    if road:
        gorge["ways"] = OWN_WAYS + [ROAD]
    out = [gorge]
    if SPURS:
        out.append({"name": "oxgate_gorge_west", "kind": "works", "ways": OWN_WAYS, "face": FACE_W, "bare": False,
                    "levels": [spur(*s) for s in SPURS], "ramps": []})
    return out


def bridge(ways, land):
    """Main Street over the gorge: the places of row_5_1 between Water Street and the west bank become a deck.
    `land(p)` is the map's land at p. Its two ends are corners of the squares the gorge leaves alone, and carry
    the land's own height there (core/ways.gd)."""
    w = next(v for v in ways if v["name"] == WAY)
    run = w["run"]
    y0, y1 = land((STREET, MAIN)), land((WEST_END, MAIN))
    keep_w = [p for p in run if p[0] < min(WEST_END, -8450.0) - 0.1]
    keep_e = [p for p in run if p[0] > STREET + 0.1]
    xs = [x for x in DECK if x > WEST_END + 19.9]
    if BREAK == "deck":
        xs[1] = -8150.0
    deck = [[x, MAIN, round(y0 + (y1 - y0) * (x - STREET) / (WEST_END - STREET), 2)] for x in xs]
    w["run"] = keep_w + ([[-8450.0, MAIN]] if WEST_END > -8449.0 else []) + [[WEST_END, MAIN, round(y1, 2)]] + deck[::-1] + [[STREET, MAIN, round(y0, 2)]] + keep_e
    had = w.get("look")
    w["look"] = [v for v in (had if isinstance(had, list) else [had] if isinstance(had, dict) else []) if v != LOOK] + [LOOK]
    return w


def stair_y(x):
    """The stair's walking line at x: level for 3 m at each end, straight between (its landings and flights are within 0.6 m of that)."""
    u = (x - (STAIR_AT[0] - STAIR_LEN / 2 + 3.0)) / (STAIR_LEN - 6.0)
    return STAIR_AT[1] + STAIR_RISE * min(1.0, max(0.0, u))


def cells():
    """The squares this tool puts a block on, for the map's "cells"."""
    return [{"at": list(STAIR_CELL), "block": "base:oxgate_gorge_stair"}] if os.path.exists(SCENE) else []


def scene():
    """The stair's block scene, as text. Places are from the square's middle; each thing stands at a height of its own."""
    cx, cz = STAIR_CELL[0] * CELL, STAIR_CELL[1] * CELL
    lx, lz = (LANDING[0] + LANDING[1]) / 2 - cx, (LANDING[2] + LANDING[3]) / 2 - cz
    sx, sz = LANDING[1] - LANDING[0], LANDING[3] - LANDING[2]
    return """[gd_scene load_steps=7 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/oxgate_gorge_stair.glb" id="stair"]

[sub_resource type="StandardMaterial3D" id="slab_mat"]
albedo_color = Color(0.623529, 0.607843, 0.572549, 1)
roughness = 0.95

[sub_resource type="BoxMesh" id="slab_mesh"]
material = SubResource("slab_mat")
size = Vector3(%(sx)s, 0.9, %(sz)s)

[sub_resource type="BoxShape3D" id="slab_shape"]
size = Vector3(%(sx)s, 0.9, %(sz)s)

[node name="oxgate_gorge_stair" type="Node3D"]
script = ExtResource("block")
title = "The Bluff Stair"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false}
metadata/about = "Written by tools/make_oxgate_river.py: change the tool and run it with --write."

[node name="Stair" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(x)s, 0, %(z)s)
script = ExtResource("stand_at")
height = %(y)s
metadata/pad = false

[node name="Model" parent="Stair" instance=ExtResource("stair")]

[node name="Landing" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(lx)s, 0, %(lz)s)
script = ExtResource("stand_at")
height = %(walk)s
metadata/pad = false
metadata/about = "A plain stand-in for the stone landing at the stair's head, until the bridge's own model (art/oxgate_gorge_bridge.py) brings it."

[node name="Slab" type="MeshInstance3D" parent="Landing"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, -0.45, 0)
mesh = SubResource("slab_mesh")

[node name="Body" type="StaticBody3D" parent="Landing"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, -0.45, 0)

[node name="Shape" type="CollisionShape3D" parent="Landing/Body"]
shape = SubResource("slab_shape")
""" % {"x": STAIR_AT[0] - cx, "z": STAIR_AT[2] - cz, "y": STAIR_AT[1], "lx": lx, "lz": lz, "sx": sx, "sz": sz, "walk": WALK}


# ---- the check ----------------------------------------------------------------------------------------------------------
def same(a, b, tol=0.05):
    """Are two pieces of a map's data the same, their numbers to `tol`?"""
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    return a == b


def check():
    sys.path.insert(0, HERE)
    import check_earth as E
    m = json.load(open(MAP, encoding="utf-8"))
    h = m["heights"]
    i0, j0 = h["origin"]
    cell = m.get("cell_size", 100)

    def at(rows, k):
        return rows[k[1] - j0][k[0] - i0]

    def put(rows, k, y):
        rows[k[1] - j0][k[0] - i0] = y
    # The land before the river: where the map already holds the gorge, its corners are a straight line from Water
    # Street's to the west bank's (what they were to 0.4 m); where it does not yet, the map's own.
    keys = corners()
    want = lower({k: at(h["rows"], k) for k in keys + [EAST_CORNER]})
    held = all(abs(at(h["rows"], k) - want[k]) < 1e-6 for k in keys) and BREAK not in TOOL_FAULTS
    old = json.loads(json.dumps(h["rows"]))
    if held:
        for (i, j) in keys:
            if (i, j) != WEST_CORNER:
                put(old, (i, j), at(old, (-80, j)) + (at(old, (-84, j)) - at(old, (-80, j))) * (-80 - i) / 4.0)
    before = E.Land({"heights": dict(h, rows=old), "cell_size": cell})
    # What this tool writes, on this map.
    m2 = json.loads(json.dumps(m))
    for k in keys:
        put(m2["heights"]["rows"], k, want[k])
    told = E.Land(m2)
    bridge(m2["ways"], lambda p: told.at(p))
    told_road = roads(m2["ways"], lambda p: told.at(p))
    m2["earthworks"] = [e for e in m2.get("earthworks", []) if not e["name"].startswith("oxgate_gorge")] + earthworks(told_road["run"])
    # What is checked: the map as it is stored, unless the fault is one made in the tool.
    if BREAK in TOOL_FAULTS:
        got = m2
        print("  (a fault made in the tool: the map is built from it, not read)")
    else:
        got = json.loads(json.dumps(m))
        run = next(w for w in got["ways"] if w["name"] == WAY)["run"]
        if BREAK == "prior":
            for k in keys:
                put(got["heights"]["rows"], k, at(old, k))
            got["earthworks"] = [e for e in got["earthworks"] if not e["name"].startswith("oxgate_gorge")]
            for p in run:
                del p[2:]
        elif BREAK == "nocut":
            got["earthworks"] = [e for e in got["earthworks"] if not e["name"].startswith("oxgate_gorge")]
        elif BREAK == "noy":
            del next(p for p in run if abs(p[0] + 8289.0) < 0.1)[2:]
        elif BREAK == "sag":
            next(p for p in run if abs(p[0] + 8289.0) < 0.1)[2] -= 14.0
        elif BREAK == "nostair":
            got["cells"] = [c for c in got["cells"] if c["block"] != "base:oxgate_gorge_stair"]
        elif BREAK == "noroad":
            got["ways"] = [v for v in got["ways"] if v["name"] != ROAD]
        elif BREAK == "nojoin":
            st = next(v for v in got["ways"] if v["name"] == "col_-5_1")
            st["run"] = [p for p in st["run"] if abs(p[1] - ROAD_TOP[1]) > 0.5]
        elif BREAK == "nobench":
            for e in got["earthworks"]:
                if e["name"] == "oxgate_gorge":
                    e["ramps"] = []
        elif BREAK:
            print("no such fault: %s" % BREAK)
            return 2
    land = E.Land(got)
    works = [e for e in got.get("earthworks", []) if e["name"].startswith("oxgate_gorge")]
    now = {k: at(got["heights"]["rows"], k) for k in keys}

    def cut(p):
        y = land.at(p)
        for e in works:
            y = E.shaped(type("L", (), {"at": staticmethod(lambda q, y=y: y)}), e, p, len(e["levels"]))
        return y
    bad = []

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    # 0. the map holds what this tool writes, to 5 cm: the corners, the earthworks, every place of the deck and its look
    if BREAK not in TOOL_FAULTS:
        off = [k for k in keys if abs(now[k] - want[k]) > 0.05]
        told_w = next(w for w in m2["ways"] if w["name"] == WAY)
        got_w = next(w for w in got["ways"] if w["name"] == WAY)
        told_e = {e["name"]: e for e in m2["earthworks"] if e["name"].startswith("oxgate_gorge")}
        got_e = {e["name"]: e for e in works}
        wrong = sorted(n for n in set(told_e) | set(got_e) if not same(told_e.get(n), got_e.get(n)))
        places = [(a, b) for a, b in zip(told_w["run"], got_w["run"]) if not same(a, b)] if len(told_w["run"]) == len(got_w["run"]) else [(None, None)]
        others = [n for n in (ROAD, "col_-5_1") if not same(next((v for v in m2["ways"] if v["name"] == n), None), next((v for v in got["ways"] if v["name"] == n), None))]
        ok("the map holds what this tool writes", not off and not wrong and not places and not others and same(told_w.get("look"), got_w.get("look")),
           "%d corners, %d earthworks, %d places of the way, its look, the road down and Water Street" % (len(keys), len(told_e), len(told_w["run"])) if not (off or wrong or places or others) else
           "ways unlike: %s; " % ", ".join(others) if others and not (off or wrong or places) else
           "%d corners off; earthworks unlike: %s; %s places of the way unlike%s" % (len(off), ", ".join(wrong) or "none", len(places) if places != [(None, None)] else "a different number of",
                                                                                   ", the first %s for %s" % (places[0][1], places[0][0]) if places and places[0][0] else ""))
    zs = [PARK_Z[0] + 15.0 + k * STEP for k in range(int((PARK_Z[1] - PARK_Z[0] - 30.0) / STEP) + 1)]
    # 1. the park is flat, at PARK, from the shore to the bank's foot
    park = [cut((x, z)) for z in zs for x in range(int(shore(z)) + 2, int(FOOT) + 5, 3)]
    ok("the park is flat and a swimmer can reach it", max(park) - min(park) < 0.05 and max(park) <= 1.1, "%.2f to %.2f m over the water, %d places" % (min(park), max(park), len(park)))
    # 2. the river: wet from shore to shore, deep enough for a boat 12 m out, and never dry in the middle
    deep = [cut((shore(z) - 12.5, z)) for z in zs]
    mid = [cut((x, z)) for z in zs for x in range(-8320, -8250, 5)]       # (the channel: 70 m of it, clear of the west bank's points)
    width, west_edge = [], []
    for z in zs:
        x = shore(z) - 20.0
        while cut((x, z)) < 0.0 and x > -8600:
            x -= 1.0
        width.append(shore(z) - x)
        west_edge.append(x)
    ok("water from the shore to the west bank", max(mid) < -3.9 and max(deep) <= -2.0 and min(width) >= 100, "%.0f to %.0f m wide; %.1f m deep 12 m off the park, %.1f in the middle" % (min(width), max(width), -max(deep), -max(mid)))
    # 3. banks a person can walk (core/player.gd climbs 50 degrees, 1.19 in 1): none steeper than 1 in 1.2, every metre across and along
    steep = 0.0
    for z in range(int((REACH[0] - 1.5) * CELL), int((REACH[1] - 0.5) * CELL) + 100, 10):
        hs = [cut((x * 1.0, z * 1.0)) for x in range(int(BANK_W) - 40, int(TOP) + 8)]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    for x in range(int(BANK_W) - 30, int(TOP) + 5, 10):
        hs = [cut((x * 1.0, z * 1.0)) for z in range(int((REACH[0] - 1.5) * CELL) - 5, int((REACH[1] - 0.5) * CELL) + 105)]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    ok("no bank steeper than a person climbs", steep <= 1 / 1.2, "the steepest falls %.2f m in a metre" % steep)
    # 4. the bridge's ends are on ground the gorge leaves alone, and no place of the deck is on a corner of the squares
    w = next(v for v in got["ways"] if v["name"] == WAY)
    over_gorge = [p for p in w["run"] if WEST_END - 0.1 <= p[0] <= STREET + 0.1]
    deck = [p for p in over_gorge if len(p) == 3]
    if len(deck) < 3 or len(deck) != len(over_gorge):
        ok("the bridge lands on ground the gorge leaves", False, "%d of its %d places over the gorge have a height of their own" % (len(deck), len(over_gorge)))
        deck = []
    level = max(p[2] for p in deck) - min(p[2] for p in deck) if deck else 0.0
    ends = [abs(cut((p[0], p[1])) - p[2]) for p in (deck[0], deck[-1])] if deck else [0.0, 0.0]
    corner = [p for p in deck[1:-1] if math.hypot(p[0] - (round(p[0] / CELL + 0.5) - 0.5) * CELL, p[1] - (round(p[1] / CELL + 0.5) - 0.5) * CELL) <= 2.5]
    gaps = [abs(a[0] - b[0]) for a, b in zip(w["run"], w["run"][1:]) if a[0] <= STREET and b[0] <= STREET and a[0] >= WEST_END - 100]
    if deck:
        over = min(p[2] - cut((p[0], p[1])) for p in deck[1:-1] if SHORE - 100 < p[0] < SHORE - 15)
        ok("the bridge lands on ground the gorge leaves", max(ends) <= 0.05 and not corner and min(gaps) >= 20.0 and max(gaps) <= 150.0 and (level <= 0.05 or BREAK == "wet") and over >= 30.0,
           "its ends %.2f and %.2f m off the land; %d places, %.0f to %.0f m apart; level to %.2f m; %.1f m over the river's bed" % (ends[0], ends[1], len(deck), min(gaps), max(gaps), level, over))
    # 5. nothing built is wet or lowered (walaby: "the town stays up where it is"): no block on a square a lowered corner touches,
    #    and the land of every square with a block is what it was
    low = []
    for c in got["cells"]:
        i, j = c["at"]
        if c["block"].startswith("base:oxgate_gorge"):      # (the river's own things stand in it)
            continue
        if any((i + a, j + b) in now for a in (0, 1) for b in (0, 1)):
            low.append(c["block"])
            continue
        if abs(i * CELL - SHORE) > 600 or not (REACH[0] - 4) * CELL < j * CELL < (REACH[1] + 4) * CELL:
            continue
        for dx in (-50, -25, 0, 25, 50):
            for dz in (-50, -25, 0, 25, 50):
                p = (i * CELL + dx, j * CELL + dz)
                if abs(before.at(p) - cut(p)) > 0.02:
                    low.append(c["block"])
    street = max(abs(before.at((STREET + dx, z)) - cut((STREET + dx, z))) for z in range(7400, 8500, 10) for dx in (-8.0, 0.0, 8.0))
    ok("no built square is wet or lowered", not low and street < 0.02, "%d squares looked at; Water Street's ground moves %.2f m" % (len(m["cells"]), street) if not low else ", ".join(sorted(set(low))[:4]))
    # 6. the two banks are not each other's mirror (walaby: "the more things dont feel symmetrical..."): the west bank's
    #    water's edge moves about, the shore wanders, and the west bank is not the east bank's width all along
    def across(z, lo, hi, x0, step):
        x, a, b = x0, None, None
        while a is None or b is None:
            y = cut((x, z))
            if a is None and y >= lo:
                a = x
            if b is None and y >= hi:
                b = x
            x += step
            if abs(x - x0) > 400:
                return 999.0
        return abs(b - a)
    east = [across(z, 2.0, 24.0, FOOT - 5.0, 1.0) for z in zs]
    west = [across(z, 2.0, 24.0, -8300.0, -1.0) for z in zs]
    unlike = sum(abs(a - b) >= 8.0 for a, b in zip(east, west))
    shores = [shore(z) for z in zs]
    ok("the banks are not a mirror, and they wander", max(west_edge) - min(west_edge) >= 15 and max(shores) - min(shores) >= 4 and unlike >= len(zs) // 3,
       "the west water's edge moves %.0f m and the park's %.1f m; the west bank is 8 m or more wider or narrower than the east at %d of %d places" % (max(west_edge) - min(west_edge), max(shores) - min(shores), unlike, len(zs)))
    # 7. the stair: its square is in the map and its scene is what this tool writes; its foot is on the park and its head at
    #    the walk's height by Water Street; its line is never under the bank, nor more over it than its own walls reach
    there = [c["at"] for c in got["cells"] if c["block"] == "base:oxgate_gorge_stair"]
    wrote = os.path.exists(SCENE) and open(SCENE, encoding="utf-8", newline="").read().replace("\r\n", "\n") == scene()
    x0, x1 = STAIR_AT[0] - STAIR_LEN / 2, STAIR_AT[0] + STAIR_LEN / 2
    gaps = [stair_y(x0 + k) - cut((x0 + k, STAIR_AT[2] + dz)) for k in range(0, int(STAIR_LEN) + 1) for dz in (-1.4, 0.0, 1.4)]
    foot, head = stair_y(x0) - cut((x0 - 1.0, STAIR_AT[2])), stair_y(x1)
    step_on = WALK - cut((LANDING[1] + 0.5, STAIR_AT[2]))
    ok("the stair stands on the bank, park to walk", there == [list(STAIR_CELL)] and (wrote or BREAK == "stair") and abs(foot) <= 0.1 and abs(head - WALK) <= 0.02 and min(gaps) >= -0.05 and max(gaps) <= 5.8
       and x0 >= FOOT and LANDING[0] <= x1 + 0.01 and 0.0 <= step_on <= 0.5,
       "its square %s, its scene %s; foot %.2f m off the park, head at %.2f m; %.2f to %.2f m over the bank; a %.2f m step onto its landing from Water Street's side" % (
           there or "not in the map", "as written" if wrote else "NOT what the tool writes", foot, head, min(gaps), max(gaps), step_on))
    # 8. the north road down: it leaves Water Street at a place of that road, on the land; every stretch is 20 m or more
    #    and no steeper than the Branches' lake ramp (9.6 in 100); its foot is on the park; and the bench in the gorge's
    #    earthwork carries it all the way, so it neither hangs in the air nor lies under the bank
    rd = next((v for v in got["ways"] if v["name"] == ROAD), None)
    gorge = next((e for e in works if e["name"] == "oxgate_gorge"), {"ramps": []})

    def benched(p):
        """The land at p with the gorge's ramps (core/earthworks.gd, rule 4)."""
        y = cut(p)
        for rp in gorge.get("ramps", []):
            best, here = 1e9, y
            for a, b in zip(rp["run"], rp["run"][1:]):
                ab = (b[0] - a[0], b[1] - a[1])
                t = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)))
                d = math.hypot(p[0] - a[0] - ab[0] * t, p[1] - a[1] - ab[1] * t)
                if d < best:
                    best, here = d, a[2] + (b[2] - a[2]) * t
            half = rp["width"] / 2
            if best < half + 2.0:
                u = min(1.0, max(0.0, (best - half) / 2.0))
                y = y + (here - y) * (1.0 - u * u * (3 - 2 * u))
        return y
    if rd is None:
        ok("the north road runs down to the park", False, "no way called %s in the map" % ROAD)
    else:
        run = rd["run"]
        st = next(v for v in got["ways"] if v["name"] == "col_-5_1")
        joined = any(math.hypot(p[0] - run[0][0], p[1] - run[0][1]) <= 1.0 for p in st["run"])
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run, run[1:])]
        grades = [abs(b[2] - a[2]) / n for a, b, n in zip(run, run[1:], lens)]
        top_off, foot_off = abs(run[0][2] - cut(run[0][:2])), abs(run[-1][2] - cut(run[-1][:2]))
        air, dug, fill = [], [], []          # the road over its bench; the bank's own ground over and under the road, at its middle
        for a, b, n in zip(run[1:], run[2:], lens[1:]):
            for k in range(int(n / 8.0) + 1):
                t = k * 8.0 / n
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                y = a[2] + (b[2] - a[2]) * t
                air.append(y - benched(p))
                dug.append(cut(p) - y)
        near = [c["block"] for c in got["cells"] if not c["block"].startswith("base:oxgate_gorge") and
                any(abs(c["at"][0] * CELL - p[0]) < CELL / 2 + 12.0 and abs(c["at"][1] * CELL - p[1]) < CELL / 2 + 12.0 for p in run[1:])]
        whole = rd.get("cut") in (True, [[0, len(run) - 1]])
        ok("the north road runs down to the park", joined and whole and top_off <= 0.05 and foot_off <= 0.05 and abs(run[-1][2] - PARK) <= 0.05 and min(lens) >= 20.0 and
           max(grades) <= 0.096 and air and -0.05 <= min(air) and max(air) <= 0.2 and not near,
           "%.0f m in %d stretches of %.0f m or more, the steepest %.1f in 100; %s Water Street, %.2f m off the land there, its foot %.2f m off the park; "
           "on its bench all the way (%.2f to %.2f m over it); the bank's own ground %.1f m under to %.1f m over its middle%s%s" % (
               sum(lens), len(lens), min(lens), max(grades) * 100, "meets" if joined else "does NOT meet", top_off, foot_off, min(air) if air else 0, max(air) if air else 0,
               -min(dug) if dug else 0, max(dug) if dug else 0, "" if whole else "; NOT a cut all its length", "; built squares in its way: %s" % ", ".join(near) if near else ""))
    print("OXGATE_RIVER: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--write" in sys.argv[1:] and not BREAK:
        open(SCENE, "w", encoding="utf-8", newline="\n").write(scene())
        print("wrote %s" % os.path.relpath(SCENE, ROOT).replace(os.sep, "/"))
    sys.exit(check())
