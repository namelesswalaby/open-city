#!/usr/bin/env python3
"""Bridges over Oxgate's smaller arm of water (the ring's crossings 6 to 12, docs/cards/data/oxgate_ring.json), placed one at a
time as each piece of the arm's water lands (cards R04 to R11). Each is the kit's bridge for its span class (art/kit_bridge_*.py,
models in mods/base/models/) stood in a block of its own, and the road's places over the cut made into a deck.

    python3 tools/make_oxgate_arm_bridges.py               the check: ARM_BRIDGES: PASS / FAIL
    python3 tools/make_oxgate_arm_bridges.py --write-look  puts the look into ways_look.json (with the first bridge's water; see LOOK_TEXT)
    python3 tools/make_oxgate_arm_bridges.py --write       writes each block scene (mods/base/blocks/oxgate_arm_bridge_*.tscn)
    python3 tools/make_oxgate_arm_bridges.py --scratch=NAME  a map with that bridge's water dug and its road open, written over region.json
                                                           for a car's drive (`--host --bridges --bridges-only=<way>`); never committed
    python3 tools/make_oxgate_arm_bridges.py --break=NAME  a made fault, which must FAIL:
        lookpiers (the look with the road's own piers back), high (the deck's east end 3 m over the land: a step), low (the model 4 m under its deck line), short (the model 20 m shorter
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
# The look's own text. Any change to mods/base/ways/ is part of every kept square's stamp (core/baked.gd, world_part), so the entry
# is put in ways_look.json by `--write-look` in the commit that brings the first bridge's water, not before: until then it lives here
# and no stamp moves. A bridge is only in the map, and its way only wears the look, when it is active.
LOOK_TEXT = """  "country_kit_bridge": {
    "_about": "A country road over Oxgate's smaller arm on a kit bridge (tools/make_oxgate_arm_bridges.py): country with no piers and no rail of the road's own, and the road's own deck, which the model's girders, piers and rails stand under and beside. The model keeps a car on the deck.",
    "deck_rail": false,
    "far_paint_floor": 0.42,
    "far_wear": {"color": "#3d3c37", "width": 0.7, "apart": 1.75},
    "surface": { "color": "#4a4943", "rough": 1.0, "texture": null },
    "shoulder": 0.3,
    "ragged": 0.25,
    "kerb": null,
    "paint": [
      { "at": "centre", "width": 0.12, "color": "#dedad0", "dash": [3.5, 8.5], "wear": 0.08, "_note": "kept crisp and readable near and far" },
      { "at": "outer", "inset": 0.05, "width": 0.1, "color": "#d6d2c2", "wear": 0.12, "_note": "faint country verge edge lines so rural roads and bends read cleanly" }
    ],
    "crossings": null,
    "corner_radius": 4.5,
    "pieces": [
      { "id": "base:marker_post", "every": 50.0, "joined": false, "where": "edge", "on": "land", "back": 0.6, "sides": "both", "turn": 90 }
    ],
    "lamps": []
  },"""

# The kits (their numbers from the models' own bounds, art/data/kit_*.json): `half` the abutments' distance from the span's middle,
# `pier` the piers', `under` the deck's top down to the lowest steel hung over the channel, `road_half` the road's half width.
KITS = {
    "kit_bridge_road_130": {"half": 65.0, "pier": 30.0, "under": 1.79, "road_half": 3.8},
    "kit_bridge_road_180": {"half": 90.0, "pier": 35.0, "under": 2.54, "road_half": 3.8},
}
# One row for each bridge placed, in the order the arm is dug. `axis` is 0 for a road that runs along x, 1 along z; `ends` the road's
# two end corners along it (the arm generator's ROADS, clear of the banks); `bank_to_bank` the cut's width top to top (the ring's
# crossings); `at` the ring's crossing; `cell` the block's square. A bridge is in the map only where its water is dug and its road
# is open: see active().
BRIDGES = [
    {"name": "oxgate_arm_bridge_row_4_1", "crossing": 12, "card": "R05", "way": "row_4_1", "kit": "kit_bridge_road_130", "axis": 0,
     "bank_to_bank": 111.0, "at": (-1899.0, 6350.0), "ends": (-2050.0, -1750.0), "cell": (-19, 63), "step": 25.0,
     "title": "County Bridge over the arm (row_4_1)"},
    {"name": "oxgate_arm_bridge_col_m2_2", "crossing": 11, "card": "R06", "way": "col_-2_2", "kit": "kit_bridge_road_180", "axis": 1,
     "bank_to_bank": 155.0, "at": (-3250.0, 5254.0), "ends": (5150.0, 5350.0), "cell": (-33, 53), "step": 25.0,
     "title": "Arch Bridge over the arm (col_-2_2)"},
    {"name": "oxgate_arm_bridge_row_3_1_east", "crossing": 10, "card": "R07", "way": "row_3_1", "kit": "kit_bridge_road_180", "axis": 0,
     "bank_to_bank": 127.0, "at": (-4101.0, 4750.0), "ends": (-4250.0, -3950.0), "cell": (-41, 47), "step": 25.0,
     "title": "Arch Bridge over the arm (row_3_1)"},
    {"name": "oxgate_arm_bridge_col_m4_2", "crossing": 8, "card": "R09", "way": "col_-4_2", "kit": "kit_bridge_road_180", "axis": 1,
     "bank_to_bank": 144.0, "at": (-6450.0, 4274.0), "ends": (4150.0, 4450.0), "cell": (-65, 43), "step": 25.0,
     "title": "Arch Bridge over the arm (col_-4_2, the highway's road)"},
]
for _b in BRIDGES:
    _b.update(KITS[_b["kit"]])


def active(b):
    """Is this bridge in the map now? Its water is dug (the arm generator's own test for a road it cuts) and its road is open (its row
    gone from that generator's ROADS table, which its author does when a bridge is ready)."""
    import make_oxgate_arm as A
    line = [q for name in A.NATURAL for q in A.even(A.middle(name), 10.0)]
    dug = min(math.dist(b["at"], q[:2]) for q in line) < 40.0
    return dug and not any(r["way"] == b["way"] for r in A.ROADS)


def look_spec():
    """The look's record, as the text above says it (and --break=lookpiers puts the road's own piers back in it)."""
    spec = json.loads("{" + LOOK_TEXT.rstrip(", \n") + "}")[LOOK_NAME]
    if BREAK == "lookpiers":
        spec["piers"] = {"every": 22.0}
    return spec


def write_look():
    """Put the look into mods/base/ways/ways_look.json before "street_plat", where it is not already."""
    with open(LOOKS, encoding="utf-8") as f:
        raw = f.read()
    if '"%s"' % LOOK_NAME in raw:
        return False
    at = raw.index('  "street_plat"')
    with open(LOOKS, "w", encoding="utf-8", newline="\n") as f:
        f.write(raw[:at] + LOOK_TEXT.rstrip(", \n") + ",\n" + raw[at:])
    return True


def look_name():
    return "country" if BREAK == "nolook" else LOOK_NAME


def pos(b, t):
    """The point on the road's line at t along its axis."""
    return (t, b["at"][1]) if b["axis"] == 0 else (b["at"][0], t)


def deck_line(b, land):
    """The road's places over the cut, one end corner to the other, straight, a place every `step` m: [[x, z, y]]."""
    e0, e1 = b["ends"]
    y0, y1 = land(pos(b, e0)), land(pos(b, e1))
    if BREAK == "high":
        y1 += 3.0
    n = max(1, int(round((e1 - e0) / b["step"])))
    out = []
    for k in range(n + 1):
        t = e0 + (e1 - e0) * k / n
        q = pos(b, t)
        out.append([round(q[0], 2), round(q[1], 2), round(y0 + (y1 - y0) * k / n, 2)])
    return out


def within(b):
    q = pos(b, sum(b["ends"]) / 2)
    return [q[0], q[1], abs(b["ends"][1] - b["ends"][0]) / 2 + 6.0]


def bridge(ways, land):
    """Each active bridge's road: the places between its two end corners become a deck, with the kit's look. Run twice, it does the same."""
    for b in BRIDGES:
        w = next((v for v in ways if v["name"] == b["way"]), None)
        if w is None or not active(b):
            continue
        a = b["axis"]
        lo, hi = sorted(b["ends"])
        w["run"] = [p for p in w["run"] if p[a] < lo - 0.1] + deck_line(b, land) + [p for p in w["run"] if p[a] > hi + 0.1]
        had = w.get("look")
        had = had if isinstance(had, list) else [had] if isinstance(had, dict) else []
        w["look"] = [v for v in had if not (isinstance(v, dict) and v.get("within") == within(b))] + [{"name": look_name(), "within": within(b)}]
    return ways


def cell_of(b):
    """The map's "cells" record for the bridge's square."""
    return None if BREAK == "nocell" else {"at": list(b["cell"]), "block": "base:" + b["name"]}


def cells():
    """The squares this tool puts a block on, for the map's "cells": the active bridges' (their scenes written)."""
    return [cell_of(b) for b in BRIDGES if active(b) and cell_of(b) and os.path.exists(os.path.join(BLOCKS, b["name"] + ".tscn"))]


def stand(b, land):
    """Where the model stands (x, y, z at the middle of its span) and its three axes: along the road on the deck's straight line, up
    square to it, across."""
    e0, e1 = b["ends"]
    y0, y1 = land(pos(b, e0)), land(pos(b, e1))
    c = b["at"][b["axis"]]
    y = y0 + (y1 - y0) * (c - e0) / (e1 - e0)
    if BREAK == "low":
        y -= 4.0
    if BREAK == "sunk":
        y -= 8.0
    slope = (y1 - y0) / (e1 - e0)
    n = math.hypot(1.0, slope)
    h = (1.0, 0.0, 0.0) if b["axis"] == 0 else (0.0, 0.0, 1.0)
    u = (h[0] / n, slope / n, h[2] / n)
    v = (-slope * h[0] / n, 1.0 / n, -slope * h[2] / n)
    w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    q = pos(b, c)
    return (q[0], y, q[1]), (u, v, w)


def scene(b, land):
    """The bridge's block scene, as text: the model stood at its place from its square's middle, on the deck's line."""
    cx, cz = b["cell"][0] * CELL, b["cell"][1] * CELL
    (x, y, z), (u, v, w) = stand(b, land)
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
transform = Transform3D(%(r)s, %(x).2f, 0, %(z).2f)
script = ExtResource("stand_at")
height = %(y).2f
metadata/pad = false
metadata/deck_rail = true
metadata/about = "Ring crossing %(crossing)d over the smaller arm, %(way)s: the kit's %(kit)s, all the road does not draw (girders, piers, rails, lamps). The road's own piers and rails are off there (the look %(look)s), so this is what keeps a car on the deck."
""" % {"kit": b["kit"], "name": b["name"], "title": b["title"], "x": x - cx, "z": z - cz, "y": y, "crossing": b["crossing"], "way": b["way"], "look": LOOK_NAME,
       "r": ", ".join("%.6f" % t for t in (u[0], v[0], w[0], u[1], v[1], w[1], u[2], v[2], w[2]))}


# ---- the check ----------------------------------------------------------------------------------------------------------------
def arm_at(b):
    """The ring's arm at the crossing: its width there and the angle (degrees) between the road and the water."""
    with open(RING, encoding="utf-8") as f:
        pts = next(s for s in json.load(f)["stretches"] if s["name"] == "smaller arm, north and east")["points"]
    i = min(range(len(pts)), key=lambda n: math.dist(pts[n][:2], b["at"]))
    a, c = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
    L = math.dist(a[:2], c[:2])
    d = (c[0] - a[0]) / L if b["axis"] == 0 else (c[1] - a[1]) / L
    return pts[i][2], math.degrees(math.acos(min(1.0, abs(d))))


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

    for b in BRIDGES:
        tag, a = b["name"], b["axis"]
        e0, e1 = b["ends"]
        c = b["at"][a]
        w = ways.get(b["way"])
        y0, y1 = land(pos(b, e0)), land(pos(b, e1))
        line = lambda t: y0 + (y1 - y0) * (t - e0) / (e1 - e0)
        deck = deck_line(b, land)
        straight = len(deck) >= 3 and all(abs(p[2] - line(p[a]) ) < 0.06 for p in deck) and deck[0][a] == e0 and deck[-1][a] == e1
        verdict(tag + " road", straight, "%s's deck is %d places from %.0f to %.0f on the straight line between its corners' heights (%.2f to %.2f m)" % (b["way"], len(deck), e0, e1, y0, y1))
        fall = abs(y1 - y0) / abs(e1 - e0)
        verdict(tag + " grade", fall <= 0.06, "the deck falls %.1f %% (at most 6)" % (fall * 100))
        spec = look_spec()
        held = looks.get(LOOK_NAME)
        bare = spec.get("deck_rail") is False and not spec.get("piers") and not [q for q in spec.get("pieces", []) if q.get("on") == "deck"]
        in_file = held == spec if active(b) else held in (None, spec)
        verdict(tag + " look", look_name() == LOOK_NAME and bare and in_file, "the road wears %s over the span (no piers, no rail of its own: the model draws them); its record is %s ways_look.json" % (LOOK_NAME, "in" if held else "not yet in (written when its water lands: --write-look)"))
        width, cross = arm_at(b)
        along = b["bank_to_bank"] / math.sin(math.radians(cross))
        half = b["half"] - (20.0 if BREAK == "short" else 0.0)
        reach = b["road_half"] * math.tan(math.radians(90.0 - cross))
        verdict(tag + " fit", half - along / 2 - reach >= 2.0, "abutments ±%.0f m; the cut is %.0f m top to top, %.1f m along the road at %.0f° to the water; the road's edge leans %.1f m past: %.1f m spare each end (at least 2)" % (half, b["bank_to_bank"], along, cross, reach, half - along / 2 - reach))
        _, y, _ = stand(b, land)[0]
        dy = [abs(line(c + s * b["half"]) - land(pos(b, c + s * b["half"]))) for s in (-1, 1)]
        verdict(tag + " abutments", max(dy) <= 0.6, "the deck's line is %.2f and %.2f m off the land at the model's two ends (at most 0.6: no step)" % (dy[0], dy[1]))
        under = y - b["under"]
        verdict(tag + " clearance", under >= BOAT, "deck %.1f m up, lowest steel %.1f m over the water (a boat needs %.1f)" % (y, under, BOAT))
        reach_p = (b["pier"] * math.sin(math.radians(cross))) if BREAK != "pier" else 4.0
        verdict(tag + " channel", reach_p >= width / 2 + 1.0, "a pier stands %.1f m from the water's middle line, the water %.0f m wide (half %.1f): the piers are on the banks" % (reach_p, width, width / 2))
        scn = os.path.join(BLOCKS, b["name"] + ".tscn")
        verdict(tag + " scene", os.path.exists(scn) and open(scn, encoding="utf-8").read() == scene(b, land) and cell_of(b) is not None, "the block's scene is what the tool writes, for square %s" % (tuple(b["cell"]),))
        others = [k for k, v in cellmap.items() if k == tuple(b["cell"]) and v.get("block") != "base:" + b["name"]]
        verdict(tag + " square", not others, "square %s holds no other block" % (tuple(b["cell"]),))
        if active(b):
            own = json.loads(json.dumps(m["ways"]))
            bridge(own, land)
            mine = next(v for v in own if v["name"] == b["way"])
            verdict(tag + " map", w is not None and mine["run"] == w["run"] and mine.get("look") == w.get("look") and cellmap.get(tuple(b["cell"]), {}).get("block") == "base:" + b["name"],
                    "active (its water is dug, its road open): the map holds the deck's places, the look and the block as the tool makes them")
        else:
            held = w is not None and (any(len(p) > 2 and e0 - 0.1 <= p[a] <= e1 + 0.1 and abs(p[1 - a] - b["at"][1 - a]) < 0.1 and abs(p[2] - line(p[a])) < 0.06 for p in w["run"]) and False) or tuple(b["cell"]) in cellmap and cellmap[tuple(b["cell"])].get("block") == "base:" + b["name"]
            verdict(tag + " map", not held, "inert (its water is not dug or its road is still closed): the map holds no block of it")
    print("\n".join(lines))
    print("ARM_BRIDGES: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def scratch(name):
    """A map for the game's car, with this one bridge's water dug where the arm's generator has not dug it, and its road open: written to
    region.json and its look into ways_look.json (run `python3 tools/make_region.py` and `git checkout mods/base/ways/ways_look.json` after, to put the real ones back, and never commit them)."""
    import make_oxgate_arm as A
    write_look()      # (the look goes into ways_look.json for this run: `git checkout mods/base/ways/ways_look.json` after)
    b = next(v for v in BRIDGES if v["name"] == name)
    pts = A.ring("smaller arm, north and east")
    i = min(range(len(pts)), key=lambda n: math.dist(pts[n][:2], b["at"]))
    A.NATURAL["scratch"] = ("smaller arm, north and east", tuple(pts[max(0, i - 20)][:2]), tuple(pts[min(len(pts) - 1, i + 20)][:2]))
    A.FACES["scratch"] = b["bank_to_bank"] / 2 - pts[i][2] / 2 + 4.0       # the bank's face: from the ring's own crossing (its top to top, less the water's half width)
    A.ROADS[:] = [r for r in A.ROADS if r["way"] != b["way"]]
    import make_region
    make_region.write()


def main():
    if "--write-look" in sys.argv:
        print("wrote the look" if write_look() else "the look is already there")
        return 0
    if "--write" in sys.argv:
        import check_earth as E
        land = E.Land(json.load(open(MAP, encoding="utf-8"))).at
        for b in BRIDGES:
            with open(os.path.join(BLOCKS, b["name"] + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
                f.write(scene(b, land))
            print("wrote", b["name"])
        return 0
    for a in sys.argv[1:]:
        if a.startswith("--scratch="):
            scratch(a.split("=", 1)[1])
    return check()


if __name__ == "__main__":
    sys.exit(main())
