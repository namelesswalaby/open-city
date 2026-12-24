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
        samename (the road's row asked by its name, as before: two crossings on one road mixed), lip (an unseen 3 m wall on the collision mesh along the rail line: the solid line judges what stands over what is drawn), farlow (a beam in the far model across the opening: the far model's clearance is judged too), reachblock (another block in a square the model covers: the reach line judges the squares, not a number), solidbeam (the same beam in the collision mesh only: the clearance judges the solid as well as the drawn), beam (a beam across the opening whose ends are outside it: the clearance is judged over the whole opening), lookpiers (the look with the road's own piers back), high (the deck's east end 3 m over the land: a step), low (the model 4 m under its deck line), short (the model 20 m shorter
        than it is), straydeck (a deck left in the road while the bridge is inert), sunk (the deck so low a boat has under 7.5 m), pier (a column put in the model's solid at its middle; the same as piermid, with pierother 16 m out on the far side and pierout 12 m out: each must FAIL the opening line), nolook (the road's own
        piers and rails left on under the model), nocell (the block left out of the map's cells)

tools/make_region.py reads it: bridge() after the arm's cut_roads(), cells() with the arm's. The check reads the map as stored.
What is not here: the arm's earthwork and the road's closed ends, which are tools/make_oxgate_arm.py's (its ROADS table closes a
road's end at the water, and its author opens the row of a road whose bridge is in the map).

THE ORDER A BRIDGE LANDS IN (the wrong order leaves the bridge out of the map: bridge() runs only for a road that is open, active() asks
the ROADS table, and make_region.py reads the table as it stands): 1. delete that road's row from make_oxgate_arm.ROADS, so the road is
open; 2. `--write-look` (the first bridge only: every kept square's stamp moves once); 3. `python3 tools/make_region.py`; 4. this check.

The model's origin is its deck's top at the middle of its span. The road's deck is a straight line between the cut's two end
corners (as tools/make_oxgate_river.py bottom_bridge() does), and the model lies on that line, tilted along the road's fall.
"""
import json
import math
import struct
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
CHANNEL = 40.0              # the boats' channel under a bridge, its middle this wide along the road (the kits' own, art/kit_bridge_road_*.py: "40 m boat channel")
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
# `pier` the piers' (only a bound for where to look: the clear width is read from the model), `road_half` the road's half width (the old `under`, a hand-read lowest steel, is gone: the clearance is read from the mesh).
KITS = {
    "kit_bridge_road_130": {"half": 65.0, "pier": 30.0, "road_half": 3.8},
    "kit_bridge_road_180": {"half": 90.0, "pier": 35.0, "road_half": 3.8},
    "kit_bridge_road_300": {"half": 150.0, "pier": 35.0, "road_half": 3.8},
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
    {"name": "oxgate_arm_bridge_row_3_1_far", "crossing": 7, "card": "R10", "way": "row_3_1", "kit": "kit_bridge_road_300", "axis": 0,
     "bank_to_bank": 172.0, "at": (-7022.0, 4750.0), "ends": (-7250.0, -6850.0), "cell": (-70, 47), "step": 25.0,
     "title": "Long Bridge over the arm (row_3_1, far west)"},
    {"name": "oxgate_arm_bridge_col_m5_1", "crossing": 6, "card": "R11", "way": "col_-5_1", "kit": "kit_bridge_road_180", "axis": 1,
     "bank_to_bank": 169.0, "at": (-8050.0, 5267.0), "ends": (5150.0, 5450.0), "cell": (-80, 53), "step": 25.0, "spare_min": 1.5,
     "title": "Arch Bridge over the arm (col_-5_1)"},
]
for _b in BRIDGES:
    _b.update(KITS[_b["kit"]])


def closed(b, rows=None):
    """Is a row of the arm generator's ROADS for this crossing still there (its road closed at the water)? Asked by the place, not the
    road's name: one road holds two crossings (row_3_1's at -4101 and -7022), and a name would take one for the other."""
    import make_oxgate_arm as A
    for r in (A.ROADS if rows is None else rows):
        if BREAK == "samename":
            if r["way"] == b["way"]:
                return True
        elif abs(r["at"][0] - b["at"][0]) < 2.0 and abs(r["at"][1] - b["at"][1]) < 2.0:
            return True
    return False


def active(b):
    """Is this bridge in the map now? Its water is dug (the arm generator's own test for a road it cuts) and its road is open (its row,
    found by its place, gone from that generator's ROADS table, which its author does when a bridge is ready)."""
    import make_oxgate_arm as A
    line = [q for name in A.NATURAL for q in A.even(A.middle(name), 10.0)]
    dug = min(math.dist(b["at"], q[:2]) for q in line) < 40.0
    return dug and not closed(b)


def way_at(ways, b):
    """The way of the map that carries this crossing now, found by its place: one that runs past both of the bridge's end corners on
    the bridge's line (a road the arm cuts has a part of another name, so the table's `way` is not asked)."""
    a = b["axis"]
    lo, hi = sorted(b["ends"])
    for w in ways:
        on = [p[a] for p in w["run"] if abs(p[1 - a] - b["at"][1 - a]) < 0.5]
        if on and min(on) <= lo + 0.1 and max(on) >= hi - 0.1 and w.get("kind") != "ramp":
            return w
    return None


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
        w = way_at(ways, b)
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


def model(b, far=False):
    """The kit's model, read from its .glb: {mesh name: [triangles of three (x, y, z)]}, metres, the deck's top at y 0. far: the model
    drawn from a distance beside it (<kit>_far.glb, which core/block_scene.gd attach_far swaps in), which has no collision mesh."""
    path = os.path.join(ROOT, "mods", "base", "models", b["kit"] + ("_far" if far else "") + ".glb")
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack("<I", data[12:16])[0]
    j = json.loads(data[20:20 + n])
    off = 20 + n
    blob = data[off + 8:off + 8 + struct.unpack("<I", data[off:off + 4])[0]]
    out = {}
    for mesh in j["meshes"]:
        tris = []
        for p in mesh["primitives"]:
            a = j["accessors"][p["attributes"]["POSITION"]]
            v0 = j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
            v = [struct.unpack_from("<3f", blob, v0 + i * 12) for i in range(a["count"])]
            ia = j["accessors"][p["indices"]]
            i0 = j["bufferViews"][ia["bufferView"]].get("byteOffset", 0) + ia.get("byteOffset", 0)
            fmt = {5123: "<H", 5125: "<I", 5121: "<B"}[ia["componentType"]]
            sz = struct.calcsize(fmt)
            ix = [struct.unpack_from(fmt, blob, i0 + k * sz)[0] for k in range(ia["count"])]
            tris += [[v[ix[k]], v[ix[k + 1]], v[ix[k + 2]]] for k in range(0, len(ix), 3)]
        out[mesh["name"]] = tris
    return out


def clip_band(tri, lo, hi):
    """The points of a triangle (x, y, z) that lie in the band lo <= y <= hi: its corners in it and where its edges cross both planes."""
    pts = [q for q in tri if lo <= q[1] <= hi]
    for p, q in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
        for plane in (lo, hi):
            if (p[1] - plane) * (q[1] - plane) < 0.0:
                t = (plane - p[1]) / (q[1] - p[1])
                pts.append(tuple(p[i] + (q[i] - p[i]) * t for i in range(3)))
    return pts


def top_at(tris, u, v):
    """The highest point of a mesh over the place (u, v) in plan (x, z): the highest of the triangles that lie over it, or None."""
    best = None
    for t in tris:
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = t
        det = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
        if abs(det) < 1e-9:
            continue
        a = ((z1 - z2) * (u - x2) + (x2 - x1) * (v - z2)) / det
        b = ((z2 - z0) * (u - x2) + (x0 - x2) * (v - z2)) / det
        c = 1.0 - a - b
        if a >= -1e-9 and b >= -1e-9 and c >= -1e-9:
            y = a * y0 + b * y1 + c * y2
            if best is None or y > best:
                best = y
    return best


_LIP = {}


def lip(b):
    """The most the model's solid stands over what is drawn, above the deck's edge: sampled every 4 m along the model and every 0.5 m over
    the road's half width out to the deck's edge, the highest triangle of each mesh over the place, solid minus drawn, where the solid is
    over 0.3 m up. A wall a walker meets and cannot see is a positive number. Returns (most, where)."""
    if b["kit"] in _LIP and BREAK != "lip":
        return _LIP[b["kit"]]
    m = model(b)
    drawn, solid = m[b["kit"]], list(m["solid-colonly"])
    if BREAK == "lip":      # a made fault: an unseen wall 3 m high on the solid only, along the rail line
        solid += [[(-30.0, 3.0, 4.8), (30.0, 3.0, 4.8), (30.0, 3.0, 5.2)], [(-30.0, 3.0, 4.8), (30.0, 3.0, 5.2), (-30.0, 3.0, 5.2)]]
    most, where = 0.0, None
    u = -b["half"] + 1.0         # (a metre in from the model's two ends: a triangle's edge is not a place)
    while u <= b["half"] - 1.0:
        for k in range(int(b["road_half"] * 2), 14):      # across: from the road's edge out to 7 m
            v = k * 0.5
            for sign in (1.0, -1.0):
                st = top_at(solid, u, sign * v)
                if st is None or st < 0.3:
                    continue
                dt = top_at(drawn, u, sign * v)
                gap = st - (dt if dt is not None else 0.0)
                if gap > most:
                    most, where = gap, (u, sign * v)
        u += 4.0
    _LIP[b["kit"]] = (most, where)
    return most, where


def box(u0, y0, y1):
    """The 12 triangles of a column 2 m square, standing from y0 to y1 at u0 along the road, on the road's middle line."""
    c = [(u0 + du, y, dv) for y in (y0, y1) for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    quads = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
    return [[c[q[0]], c[q[1]], c[q[2]]] for q in quads] + [[c[q[0]], c[q[2]], c[q[3]]] for q in quads]


def pier_clear(b, cross, width, deck_y):
    """How far the pier stands from the water's edge, metres (negative: in the water), its nearest point in the band the boats use (from the
    water, y 0, up to BOAT over it), the model's own solid mesh cut to that band, as built (the model stands deck_y up). The distance is
    from the arm's middle line, which runs `cross` degrees from the road, measured square to it: where a boat's track is blocked. Also
    the footprint (u along the road, v across) of what stands there."""
    tris = list(model(b)["solid-colonly"])
    for fault, u0 in (("pier", 0.0), ("piermid", 0.0), ("pierother", -16.0), ("pierout", 12.0)):      # made faults: a 2 m column put in the model's solid, at the middle, on the far side (16 m), and 12 m out
        if BREAK == fault:
            tris += box(u0, -deck_y, -deck_y + BOAT + 2.0)
    c, s = math.cos(math.radians(cross)), math.sin(math.radians(cross))
    near, box_u, box_v = 1e9, [1e9, -1e9], [1e9, -1e9]
    for t in tris:
        pts = clip_band(t, -deck_y, -deck_y + BOAT)       # (every solid in the band, anywhere along the model and on both sides of its middle: nothing is thrown out before it is measured)
        if not pts:
            continue
        d = [q[0] * s - q[2] * c for q in pts]       # (signed: a solid across the arm's middle line blocks it there)
        here = 0.0 if min(d) < 0.0 < max(d) else min(abs(x) for x in d)
        if here < near:
            near = here
            box_u, box_v = [min(q[0] for q in pts), max(q[0] for q in pts)], [min(q[2] for q in pts), max(q[2] for q in pts)]
    return near - width / 2, (box_u[0], box_u[1], box_v[0], box_v[1])


def clip_strip(poly, f, half):
    """A polygon of (x, y, z) points cut to the strip |f(point)| <= half, where f is linear in the point (Sutherland-Hodgman, twice)."""
    for sign in (1.0, -1.0):
        out = []
        for i, p in enumerate(poly):
            q = poly[(i + 1) % len(poly)]
            fp, fq = half - sign * f(p), half - sign * f(q)
            if fp >= 0.0:
                out.append(p)
            if fp * fq < 0.0:
                t = fp / (fp - fq)
                out.append(tuple(p[k] + (q[k] - p[k]) * t for k in range(3)))
        poly = out
        if not poly:
            break
    return poly


def lowest_over(b, half, cross, slope, deck_y=12.0, far=False):
    """The lowest point of the model's visible and solid meshes over the water: every triangle cut to the strip the boats use, `half` metres each side
    of the arm's middle line (square to the arm: the arm crosses the road `cross` degrees from it, so the strip lies slantwise over the
    road, wider along it than `half`), y taken up by the deck's fall (slope) along the road. A beam across the opening whose ends are
    outside it is found. BREAK beam adds one."""
    c, s = math.cos(math.radians(cross)), math.sin(math.radians(cross))
    f = lambda q: q[0] * s - q[2] * c
    tris = list(model(b, far)[b["kit"] + ("_far" if far else "")])
    if BREAK == "solidbeam":       # a made fault: a beam in the collision mesh only, across the opening (the drawn mesh shows nothing)
        d = 3.0 - deck_y
        w = half / math.sin(math.radians(cross)) + 20.0
        solid_extra = [[(-w, d, 0.0), (w, d, 0.0), (w, d, 1.0)]]
    else:
        solid_extra = []
    if BREAK == "beam" or (BREAK == "farlow" and far):
        d = 3.0 - deck_y           # (3 m over the water)
        w = half / s + 20.0
        tris.append([(-w, d, 0.0), (w, d, 0.0), (w, d, 1.0)])
    tris += ([] if far else model(b)["solid-colonly"]) + solid_extra      # (the collision mesh too: an unseen piece hanging lower is as much in a boat's way)
    low = 1e9
    for t in tris:
        for q in clip_strip(list(t), f, half):
            low = min(low, q[1] + q[0] * slope)
    return low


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
        w = way_at(m["ways"], b)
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
        verdict(tag + " fit", half - along / 2 - reach >= b.get("spare_min", 2.0), "abutments ±%.0f m; the cut is %.0f m top to top, %.1f m along the road at %.0f° to the water; the road's edge leans %.1f m past: %.1f m spare each end (at least %.1f)" % (half, b["bank_to_bank"], along, cross, reach, half - along / 2 - reach, b.get("spare_min", 2.0)))
        _, y, _ = stand(b, land)[0]
        dy = [abs(line(c + s * b["half"]) - land(pos(b, c + s * b["half"]))) for s in (-1, 1)]
        verdict(tag + " abutments", max(dy) <= 0.6, "the deck's line is %.2f and %.2f m off the land at the model's two ends (at most 0.6: no step)" % (dy[0], dy[1]))
        wa = width / 2
        slope = (y1 - y0) / (e1 - e0)
        chan = min(wa, CHANNEL / 2)
        low = lowest_over(b, chan, cross, slope, y)
        under = y + low
        full = y + lowest_over(b, wa, cross, slope, y)
        verdict(tag + " clearance", under >= BOAT, "deck %.1f m up; the lowest of the model over the boats' channel (the middle %.0f m, every triangle cut to it, not its corners) is %.1f m under the deck, %.1f m over the water (a boat needs %.1f); across all %.0f m of water the lowest is %.1f m over it" % (y, 2 * chan, -low, under, BOAT, 2 * wa, full))
        # The far model (what a player sees from a distance, swapped in by core/block_scene.gd attach_far): the same length and height as the
        # near one, and the same room for a boat under it.
        nx = [q[0] for t in model(b)[b["kit"]] for q in t]
        fx = [q[0] for t in model(b, True)[b["kit"] + "_far"] for q in t]
        ny = max(q[1] for t in model(b)[b["kit"]] for q in t)
        fy = max(q[1] for t in model(b, True)[b["kit"] + "_far"] for q in t)
        far_under = y + lowest_over(b, chan, cross, slope, y, far=True)
        verdict(tag + " far", abs(min(fx) - min(nx)) <= 2.0 and abs(max(fx) - max(nx)) <= 2.0 and far_under >= BOAT, "the far model runs %.1f to %.1f m along the road against the near one's %.1f to %.1f, stands %.1f m over the deck against the near one's %.1f (not judged: the kit's, and a difference of %.1f m the eye sees at the swap), and leaves %.1f m over the water in the boats' strip (a boat needs %.1f)" % (min(fx), max(fx), min(nx), max(nx), fy, ny, ny - fy, far_under, BOAT))
        most, at_lip = lip(b)
        verdict(tag + " solid", most <= 0.15, "above the deck's edge the model's solid stands at most %.2f m over what is drawn there (at %s along and across the road; at most 0.15: a lip, not a wall)" % (most, "%.0f, %.1f" % at_lip if at_lip else "nowhere"))
        clear_p, box = pier_clear(b, cross, width, y)
        near = clear_p + width / 2.0       # the nearest solid's distance from the channel's middle line, across the arm, in the band the boats use (the piers are alike each side)
        verdict(tag + " opening", near >= CHANNEL / 2.0, "as built, the nearest column (the model's solid, from the water up to %.1f m over it: %.1f to %.1f m along the road) stands %.1f m from the channel's middle, so the clear width between the columns is %.1f m, %s the boats' %.0f m channel; the water's edge is %.1f m out, so it stands %s" % (BOAT, box[0], box[1], near, 2 * near, "over" if near >= CHANNEL / 2.0 else "UNDER", CHANNEL, width / 2.0, "%.1f m into the water's edge, outside the channel" % -clear_p if clear_p < 0.0 else "%.1f m clear of the water" % clear_p))
        scn = os.path.join(BLOCKS, b["name"] + ".tscn")
        verdict(tag + " scene", os.path.exists(scn) and open(scn, encoding="utf-8").read() == scene(b, land) and cell_of(b) is not None, "the block's scene is what the tool writes, for square %s" % (tuple(b["cell"]),))
        # How far the model reaches past its square, from its real bounds (not a guess of 40 m each way): along the road the model runs
        # `half` each side of its middle, the square 50 each side of its own; the road stands on a square edge (corners are 50 mod 100), so the model straddles it by its 6.5 m half-width.
        m_at = b["at"][b["axis"]]
        s_at = 100.0 * b["cell"][b["axis"]]
        lo_over, hi_over = (s_at - 50.0) - (m_at - b["half"]), (m_at + b["half"]) - (s_at + 50.0)
                # The squares the model's footprint covers (a square is 100 m, its middle at the cell's 100 m): the model's bar along the road, `half`
        # each side of its middle, 6.5 m wide across it. None but its own may hold another block, or the two models would stand through
        # each other (the overhang is drawn with the model's own square: a player on a short view sees the deck before the model).
        lo_a, hi_a = m_at - b["half"], m_at + b["half"]
        o_at = b["at"][1 - b["axis"]]
        cov = sorted({(int(math.floor((p + 50.0) / 100.0)), int(math.floor((q + 50.0) / 100.0))) if b["axis"] == 0 else (int(math.floor((q + 50.0) / 100.0)), int(math.floor((p + 50.0) / 100.0)))
                      for p in (lo_a, lo_a + 50, m_at, hi_a - 50, hi_a - 0.01) for q in (o_at - 6.5, o_at + 6.5)} | {tuple(b["cell"])})
        if BREAK == "reachblock":      # a made fault: another block in the nearest covered square that is not the bridge's own
            other = next(k for k in cov if k != tuple(b["cell"]))
            cellmap = dict(cellmap)
            cellmap[other] = {"at": list(other), "block": "base:somebody_elses"}
        held_by = [k for k in cov if k != tuple(b["cell"]) and k in cellmap]
        verdict(tag + " reach", abs(m_at - s_at) <= 50.0 and not held_by, "the model's middle %.0f m from its square's; it runs %.0f m past the square on the %s side and %.0f m on the %s (the kit is %.0f m long) and covers squares %s, %s" % (m_at - s_at, lo_over, "west" if b["axis"] == 0 else "south", hi_over, "east" if b["axis"] == 0 else "north", 2 * b["half"], cov, "none of the others holds a block" if not held_by else "but %s hold(s) another block" % held_by))
        others = [k for k, v in cellmap.items() if k == tuple(b["cell"]) and v.get("block") != "base:" + b["name"]]
        verdict(tag + " square", not others, "square %s holds no other block" % (tuple(b["cell"]),))
        if active(b):
            own = json.loads(json.dumps(m["ways"]))
            bridge(own, land)
            mine = way_at(own, b)
            verdict(tag + " map", w is not None and mine["run"] == w["run"] and mine.get("look") == w.get("look") and cellmap.get(tuple(b["cell"]), {}).get("block") == "base:" + b["name"],
                    "active (its water is dug, its road open): the map holds the deck's places, the look and the block as the tool makes them")
        else:
            if BREAK == "straydeck" and w is not None:       # a made fault: a deck left in the open road, on the bridge's line
                fake = [0.0, 0.0, 0.0]
                fake[a], fake[1 - a], fake[2] = e0, b["at"][1 - a], line(e0)
                w = {"run": list(w["run"]) + [tuple(fake)]}
            held = w is not None and (any(len(p) > 2 and e0 - 0.1 <= p[a] <= e1 + 0.1 and abs(p[1 - a] - b["at"][1 - a]) < 0.1 and abs(p[2] - line(p[a])) < 0.06 for p in w["run"])) or tuple(b["cell"]) in cellmap and cellmap[tuple(b["cell"])].get("block") == "base:" + b["name"]
            verdict(tag + " map", not held, "inert (its water is not dug or its road is still closed): the map holds no block of it")
    # two crossings on one road are each found by their own place: with only one's row in the table, the other is open
    by_road = {}
    for b in BRIDGES:
        by_road.setdefault(b["way"], []).append(b)
    for road, bs in by_road.items():
        if len(bs) > 1:
            row = lambda x: {"way": x["way"], "at": x["at"]}
            good = all(closed(x, [row(x)]) and not closed(x, [row(y) for y in bs if y is not x]) for x in bs)
            verdict("place " + road, good, "%d crossings on %s: each is closed by its own row of ROADS alone and open when only the others' rows stand" % (len(bs), road))
    print("\n".join(lines))
    print("ARM_BRIDGES: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def scratch(name):
    """A map for the game's car, with this one bridge's water dug where the arm's generator has not dug it, and its road open: written to
    region.json and its look into ways_look.json (run `python3 tools/make_region.py` and `git checkout mods/base/ways/ways_look.json` after, to put the real ones back, and never commit them)."""
    import make_oxgate_arm as A
    write_look()      # (the look goes into ways_look.json for this run: `git checkout mods/base/ways/ways_look.json` after)
    pts = A.ring("smaller arm, north and east")
    for k, one in enumerate(name.split(",")):       # (several bridges' water at once: --scratch=a,b,c, one game run for them all)
        b = next(v for v in BRIDGES if v["name"] == one)
        i = min(range(len(pts)), key=lambda n: math.dist(pts[n][:2], b["at"]))
        A.NATURAL["scratch%d" % k] = ("smaller arm, north and east", tuple(pts[max(0, i - 20)][:2]), tuple(pts[min(len(pts) - 1, i + 20)][:2]))
        A.FACES["scratch%d" % k] = b["bank_to_bank"] / 2 - pts[i][2] / 2 + 4.0       # the bank's face: from the ring's own crossing (its top to top, less the water's half width)
        A.ROADS[:] = [r for r in A.ROADS if not (abs(r["at"][0] - b["at"][0]) < 2.0 and abs(r["at"][1] - b["at"][1]) < 2.0)]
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
