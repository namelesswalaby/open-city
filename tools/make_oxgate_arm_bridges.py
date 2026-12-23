#!/usr/bin/env python3
"""Bridges over Oxgate's smaller arm of water (the ring's crossings 6 to 12, docs/cards/data/oxgate_ring.json), placed one at a
time as each piece of the arm's water lands (cards R04 to R11). Each is the kit's bridge for its span class (art/kit_bridge_*.py,
models in mods/base/models/) stood in a block of its own, and the road's places over the cut made into a deck.

    python3 tools/make_oxgate_arm_bridges.py               the check: ARM_BRIDGES: PASS / FAIL
    python3 tools/make_oxgate_arm_bridges.py --write       writes each block scene (mods/base/blocks/oxgate_arm_bridge_*.tscn)
    python3 tools/make_oxgate_arm_bridges.py --break=NAME  a made fault, which must FAIL:
        high (the deck's east end 3 m over the land: a step), low (the model 4 m under its deck line), short (the model 20 m shorter
        than it is), sunk (the deck so low a boat has under 7.5 m), pier (the piers put in the channel), nolook (the road's own
        piers and rails left on under the model), nocell (the block left out of the map's cells)

tools/make_region.py reads it: bridge() after the arm's cut_roads(), cells() with the arm's. The check reads the map as stored.
What is not here: the arm's earthwork and the road's closed ends, which are tools/make_oxgate_arm.py's (its ROADS table closes a
road's end at the water, and its author opens the row of a road whose bridge is in the map).

The model's origin is its deck's top at the middle of its span. The road's deck is a straight line between the cut's two end
corners (as tools/make_oxgate_river.py bottom_bridge() does), and the model lies on that line, tilted along the road's fall.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
RING = os.path.join(ROOT, "docs", "cards", "data", "oxgate_ring.json")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
LOOKS = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

IN_THE_MAP = True
CELL = 100.0
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
BOAT = 7.5                  # the room a boat has under a bridge (tools/make_oxgate_river.py)
LOOK_NAME = "country_kit_bridge"    # mods/base/ways/ways_look.json: country, with no piers and no rail of its own

# One row for each bridge placed. `pier` is the piers' distance from the span's middle along the road, `half` the abutments',
# `under` the deck top to the lowest steel over the channel (the model's own bounds), `bank_to_bank` the cut's width top to top across the water (the ring's crossings), `ends` the road's two end corners (corners
# of the squares, outside the cut), `cell` the block's square.
BRIDGES = [
    {"name": "oxgate_arm_bridge_row_4_1", "crossing": 12, "card": "R05", "way": "row_4_1", "kit": "kit_bridge_road_130",
     "half": 65.0, "pier": 30.0, "under": 1.79, "bank_to_bank": 111.0, "at": (-1899.0, 6350.0),
     "ends": ((-1950.0, 6350.0), (-1850.0, 6350.0)), "cell": (-19, 63), "step": 25.0,
     "title": "County Bridge over the arm (row_4_1)"},
]


def look_name():
    return "country" if BREAK == "nolook" else LOOK_NAME


def deck_line(b, land):
    """The road's places over the cut, one end corner to the other, straight, a place every `step` m: [[x, z, y]]."""
    (x0, z0), (x1, z1) = b["ends"]
    y0, y1 = land((x0, z0)), land((x1, z1))
    if BREAK == "high":
        y1 += 3.0
    n = max(1, int(round(math.dist((x0, z0), (x1, z1)) / b["step"])))
    return [[round(x0 + (x1 - x0) * k / n, 2), round(z0 + (z1 - z0) * k / n, 2), round(y0 + (y1 - y0) * k / n, 2)] for k in range(n + 1)]


def within(b):
    (x0, _), (x1, _) = b["ends"]
    return [(x0 + x1) / 2, b["at"][1], abs(x1 - x0) / 2 + 6.0]


def bridge(ways, land):
    """Each bridge's road: the places between its two end corners become a deck, with the kit's look. Run twice, it does the same."""
    for b in BRIDGES:
        w = next((v for v in ways if v["name"] == b["way"]), None)
        if w is None:
            continue
        lo, hi = sorted((b["ends"][0][0], b["ends"][1][0]))
        w["run"] = [p for p in w["run"] if p[0] < lo - 0.1] + deck_line(b, land) + [p for p in w["run"] if p[0] > hi + 0.1]
        had = w.get("look")
        had = had if isinstance(had, list) else [had] if isinstance(had, dict) else []
        w["look"] = [v for v in had if not (isinstance(v, dict) and v.get("within") == within(b))] + [{"name": look_name(), "within": within(b)}]
    return ways


def cells():
    """The squares this tool puts a block on, for the map's "cells"."""
    if BREAK == "nocell":
        return []
    return [{"at": list(b["cell"]), "block": "base:" + b["name"]} for b in BRIDGES if os.path.exists(os.path.join(BLOCKS, b["name"] + ".tscn"))]


def stand(b, land):
    """Where the model stands: the world's x, z, the deck's height at the middle of the span, and the tilt (radians about the
    across axis; negative lowers the +x end) of the straight line the road's deck lies on."""
    (x0, z0), (x1, z1) = b["ends"]
    y0, y1 = land((x0, z0)), land((x1, z1))
    y = y0 + (y1 - y0) * (b["at"][0] - x0) / (x1 - x0)
    if BREAK == "low":
        y -= 4.0
    if BREAK == "sunk":
        y -= 8.0
    return b["at"][0], b["at"][1], y, math.atan2(y1 - y0, x1 - x0)


def scene(b, land):
    """The bridge's block scene, as text: the model stood at its place from its square's middle."""
    cx, cz = b["cell"][0] * CELL, b["cell"][1] * CELL
    x, z, y, tilt = stand(b, land)
    c, s = math.cos(tilt), math.sin(tilt)
    return """[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/%(kit)s.glb" id="bridge"]

[node name="%(name)s" type="Node3D"]
script = ExtResource("block")
title = "%(title)s"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false, "ways_through": true}
metadata/about = "Written by tools/make_oxgate_arm_bridges.py: change the tool and run it with --write."

[node name="Bridge" parent="." instance=ExtResource("bridge")]
transform = Transform3D(%(c).6f, %(ns).6f, 0, %(s).6f, %(c).6f, 0, 0, 0, 1, %(x).2f, 0, %(z).2f)
script = ExtResource("stand_at")
height = %(y).2f
metadata/pad = false
metadata/deck_rail = true
metadata/about = "Ring crossing %(crossing)d over the smaller arm, %(way)s: the kit's %(kit)s, all the road does not draw (girders, piers, rails, lamps). The road's own piers and rails are off there (the look %(look)s), so this is what keeps a car on the deck."
""" % {"kit": b["kit"], "name": b["name"], "title": b["title"], "c": c, "s": s, "ns": -s, "x": x - cx, "z": z - cz, "y": y,
       "crossing": b["crossing"], "way": b["way"], "look": LOOK_NAME}


# ---- the check ----------------------------------------------------------------------------------------------------------------
def arm_at(b):
    """The ring's arm at the crossing: its place nearest, its width there, and the angle (degrees) between the road (along x) and the water."""
    with open(RING, encoding="utf-8") as f:
        pts = next(s for s in json.load(f)["stretches"] if s["name"] == "smaller arm, north and east")["points"]
    i = min(range(len(pts)), key=lambda n: math.dist(pts[n][:2], b["at"]))
    a, c = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
    dx, dz = c[0] - a[0], c[1] - a[1]
    return pts[i][2], math.degrees(math.atan2(abs(dz), abs(dx)))


def check():
    import check_earth as E
    m = json.load(open(MAP, encoding="utf-8"))
    land = E.Land(m).at
    ways = {w["name"]: w for w in m["ways"]}
    cellmap = {tuple(c["at"]): c for c in m.get("cells", [])}
    looks = json.load(open(LOOKS, encoding="utf-8"))
    lines, ok = [], True

    def verdict(tag, good, what):
        nonlocal ok
        ok = ok and good
        lines.append("ARM_BRIDGE %s %s: %s" % (tag, "PASS" if good else "FAIL", what))

    own = json.loads(json.dumps(m["ways"]))      # what the tool makes of the stored roads, which the map must hold
    bridge(own, land)
    for b in BRIDGES:
        tag = b["name"]
        w = ways.get(b["way"])
        if w is not None:
            mine = next(v for v in own if v["name"] == b["way"])
            verdict(tag + " tool", mine["run"] == w["run"] and mine.get("look") == w.get("look") and [c for c in cells() if tuple(c["at"]) == tuple(b["cell"])] == [c for c in m.get("cells", []) if tuple(c["at"]) == tuple(b["cell"])],
                    "the stored road's places, look and the block's square are what the tool makes")
        if w is None:
            verdict(tag, False, "no way %s on the map" % b["way"])
            continue
        (x0, z0), (x1, z1) = b["ends"]
        y0, y1 = land((x0, z0)), land((x1, z1))
        deck = [p for p in w["run"] if x0 - 0.1 <= p[0] <= x1 + 0.1 and abs(p[1] - z0) < 0.1]
        line = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        good = len(deck) >= 3 and all(len(p) > 2 and abs(p[2] - line(p[0])) < 0.06 for p in deck) and deck[0][0] == x0 and deck[-1][0] == x1
        verdict(tag + " road", good, "%s has %d places from x %.0f to %.0f on the straight line between its corners' heights (%.2f to %.2f m)" % (b["way"], len(deck), x0, x1, y0, y1))
        fall = abs(y1 - y0) / abs(x1 - x0)
        verdict(tag + " grade", fall <= 0.06, "the deck falls %.1f %% (at most 6)" % (fall * 100))
        lk = [v for v in (w.get("look") if isinstance(w.get("look"), list) else [w.get("look")]) if isinstance(v, dict) and v.get("name") == LOOK_NAME and v.get("within") == within(b)]
        spec = looks.get(LOOK_NAME, {})
        bare = spec.get("deck_rail") is False and not spec.get("piers") and not [q for q in spec.get("pieces", []) if q.get("on") == "deck"]
        verdict(tag + " look", bool(lk) and bare, "the road wears %s over the span (no piers, no rail of its own: the model draws them)" % LOOK_NAME)
        width, cross = arm_at(b)
        along = b["bank_to_bank"] / math.sin(math.radians(cross))
        half = b["half"] - (20.0 if BREAK == "short" else 0.0)
        verdict(tag + " fit", half - along / 2 >= 2.0, "abutments ±%.0f m; the cut is %.0f m top to top, %.1f m along the road at %.0f° to the water: %.1f m spare each end (at least 2)" % (half, b["bank_to_bank"], along, cross, half - along / 2))
        _, _, y, tilt = stand(b, land)
        under = y - b["under"]
        verdict(tag + " clearance", under >= BOAT, "deck %.1f m up, lowest steel %.1f m over the water (a boat needs %.1f)" % (y, under, BOAT))
        reach = b["pier"] * math.sin(math.radians(cross))
        in_water = (reach if BREAK != "pier" else 4.0) < width / 2 + 1.0
        verdict(tag + " channel", not in_water, "a pier stands %.1f m from the water's middle line, the water %.0f m wide (half %.1f): the piers are on the banks" % (reach if BREAK != "pier" else 4.0, width, width / 2))
        cell = cellmap.get(tuple(b["cell"]))
        scn = os.path.join(BLOCKS, b["name"] + ".tscn")
        verdict(tag + " block", cell is not None and cell.get("block") == "base:" + b["name"] and os.path.exists(scn), "square %s holds base:%s and its scene is %s" % (tuple(b["cell"]), b["name"], "there" if os.path.exists(scn) else "missing"))
        if os.path.exists(scn):
            verdict(tag + " scene", open(scn, encoding="utf-8").read() == scene(b, land), "the scene is what the tool writes (the model on the deck's line at x %.0f)" % b["at"][0])
    print("\n".join(lines))
    print("ARM_BRIDGES: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--write" in sys.argv:
        import check_earth as E
        land = E.Land(json.load(open(MAP, encoding="utf-8"))).at
        for b in BRIDGES:
            with open(os.path.join(BLOCKS, b["name"] + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
                f.write(scene(b, land))
            print("wrote", b["name"])
        return 0
    return check()


if __name__ == "__main__":
    sys.exit(main())
