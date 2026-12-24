#!/usr/bin/env python3
"""Oxgate's big river: the two country roads' decks over it (crossings 2 and 1 of docs/cards/data/oxgate_ring.json, `row_4_1`
over W2 and `col_-6_1` over W3), each the bridge kit's `kit_bridge_road_300` (art/kit_bridge_road_300.py) stood square over the
plan's crossing, with the road's own deck on it.

    python tools/make_oxgate_crossings.py --write        writes the block scenes (mods/base/blocks/oxgate_crossing_<n>.tscn)
    python tools/make_oxgate_crossings.py                checks the map as stored (OXGATE_CROSSINGS: PASS / FAIL)
    python tools/make_oxgate_crossings.py --break=NAME   a made fault, which must FAIL:
      made in the tool (the map is built from it, not read): off (the kit 20 m along the road from the crossing: a water pier in
        the boats' 40 m), low (the deck 10 m under the plan's land: too little room for a boat), tilt (one place of the deck 0.5 m
        high: the road is not level on the kit), nofill (no fill at the kit's ends), short (the kit's half length taken as 130 m:
        an abutment in front of the plan's bank top), pier (the river's plain deck's look, country_bridge with its piers every 44 m,
        left first on the road over the kit, as on the scratch merge with R02: a bent of the road's own in the boats' channel)
      made in a copy of the map: stale (one deck place of the stored map 0.3 m off what this tool writes)

tools/make_region.py reads it: decks() makes the road's places over the kit a deck, earthworks() is the fill at the kit's ends,
cells() puts the blocks on the map.

How it is made:
  1. The plan gives each crossing: where the river's middle meets the road, the water's width, the banks' distance and the land's
     height (the crossing's `land_m`). The kit stands square, its zero (the top of the road at its middle) over the crossing, at
     the plan's land height or the land's under its ends and the plan's bank tops, whichever is higher (frame()). Its abutments
     are at +/-150 m, behind the plan's bank tops (148 and 135 m from the middle).
  2. The road's places between the nearest corners of the squares at least 20 m beyond the kit's two ends become a deck: level at
     DECK from end to end of the kit (every 30 m), then straight to each corner at the land's own height there (core/ways.gd: a corner with a height is a corner only at the corner's own height). Over the kit the road
     wears the look `country_kit_bridge` (mods/base/ways/ways_look.json): a country road's with no piers and no railing of its own,
     since the kit's railings are solid and its piers are drawn. Past the kit's ends the road's own look, railing and piers stay.
  3. The fill (E): the river's generator (tools/make_oxgate_bigriver.py) puts the bank tops about 160 m from the middle where the
     plan has 135 to 148, so past each abutment the ground falls away under the road for some 11 m, up to 2.4 m (the bank's face,
     R03 notes). Each end gets a fill earthwork of its own, `oxgate_crossing_<n>_fill_<side>`, that raises the ground under the road
     to its deck's underside there, full from 8 m past the abutment, its face 24 m: on the bank W2 digs its join is 0.3 m under the
     road's underside at most and no slope round it passes 27.5 degrees. It is its own part: if the cut is made 300 m across at the
     crossings, take it out (FILLS).
  4. A block on one square per crossing holds the kit (stand_at at DECK). Each kit end is under 120 m from its square, so the
     railings are built before a car reaches them on the shortest view (160 m).
No crossing is put in the map until its water is (IN_THE_MAP): a bridge over dry land is a dead shell (CLAUDE.md, Star Trek V).
On the branch pc/river-decks both are put in, ahead of the water, to be tried; that branch lands only after W2 and W3.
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
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
TOOL_FAULTS = ("off", "low", "tilt", "nofill", "short", "pier")
MAP_FAULTS = ("stale",)

CELL = 100.0
INF_ = float("inf")
# The crossings, by the plan's number: the road, which way it runs, and the square whose block holds the kit.
CROSSINGS = {
    2: {"way": "row_4_1", "along": "x", "cell": (-87, 63)},       # over W2, east to west along z 6350
    1: {"way": "col_-6_1", "along": "z", "cell": (-96, 56), "fill_from": 4.0},   # over W3, north to south along x -9650 (its fills full
    # from 4 m past the abutment: its deck stands 0.7 m over the plan's land and from 8 m the road's underside stood 0.77 m over the
    # ground W3 leaves; from 4 m, 0.43 m and 24.1 degrees at the steepest)
}
IN_THE_MAP = {2: True, 1: True}      # (pc/river-decks: ahead of the water; main takes each only with its piece of the river)
LOOK_NAME = "country_kit_bridge"

# The kit (art/kit_bridge_road_300.py), in its own axes: length along X, zero on top of the road at the middle.
KIT = "kit_bridge_road_300"
HALF = 130.0 if BREAK == "short" else 150.0       # abutments at +/-150 m
WATER_PIER, WATER_PIER_HALF = 35.0, 1.90           # the two water piers' middles, and half their length along the road
LOWEST = -9.48                                     # the lowest steel within 20 m of zero: the river lamps' underside
SLAB = 0.60                                        # the road's own deck slab under its top (core/ways.gd DECK_THICK)
CHANNEL, CLEAR = 20.0, 7.5                         # no pier within 20 m of the water's middle; 7.5 m for a boat over it (PACK.md rule 8)
PLAIN_DECK_LOOK = "country_bridge"                 # the river's own plain deck's look (tools/make_oxgate_bigriver.py DECK_LOOK, R02)
BOAT_FILE = os.path.join(ROOT, "mods", "base", "vehicles", "motorboat.json")      # the boat the river's trip sails (base:motorboat)
STATIONS = [-150.0, -120.0, -90.0, -60.0, -30.0, 0.0, 30.0, 60.0, 90.0, 120.0, 150.0]
RAMP_LEAST = 20.0                                  # the road comes down off the kit to a corner at least this far past its end
SHIFT = 20.0 if BREAK == "off" else 0.0
DROP = 10.0 if BREAK == "low" else 0.0

# The fill at each end: along the road from the abutment's face outward, across it, its face (it reaches full height this far in).
# Its full height from 8 m past the abutment: started nearer, its slope towards the water stands on the bank's own and the two
# together pass 27.5 degrees (on the bank W2 digs: from the abutment 37 degrees with an 8 m face, 27 from 6 m out with 24).
FILL_FROM, FILL_TO, FILL_HALF, FILL_FACE = 8.0, 16.0, 4.3, 24.0
STEEPEST = math.tan(math.radians(27.5))
FILLS = BREAK != "nofill"


def plan():
    """The plan's crossings, by number."""
    return {c["n"]: c for c in json.load(open(RING, encoding="utf-8"))["crossings"]}


_LAND = []


def map_land():
    """The map's land as stored (its corners; no earthworks), for the deck's height where no land is handed in."""
    if not _LAND:
        import make_oxgate_bigriver as B       # (read only: its Ground is the land between corners as the game makes it)
        m = json.load(open(MAP, encoding="utf-8"))
        H = {}
        i0, j0 = m["heights"]["origin"]
        for r, row in enumerate(m["heights"]["rows"]):
            for k, v in enumerate(row):
                H[(i0 + k, j0 + r)] = v
        _LAND.append(B.Ground(H).at)
    return _LAND[0]


def axis(n):
    """Crossing n: (middle (x, z), unit vector along the road)."""
    p = plan()[n]
    u = (1.0, 0.0) if CROSSINGS[n]["along"] == "x" else (0.0, 1.0)
    return (p["at"][0] + u[0] * SHIFT, p["at"][1] + u[1] * SHIFT), u


def on(n, s):
    mid, u = axis(n)
    return (round(mid[0] + u[0] * s, 2), round(mid[1] + u[1] * s, 2))


def frame(n, land=None):
    """Crossing n: (middle (x, z), unit vector along the road, deck height). The deck stands at the plan's land height, or higher
    where the land under the kit's ends or the plan's bank tops is higher (the land falls 0.3 to 0.4 m in 100 m here: at the
    plan's 25.1 the road at row_4_1's east bank top would lie 0.3 m in the ground), to the 5 cm over."""
    mid, u = axis(n)
    p = plan()[n]
    land = map_land()       # (always the map's own: the map writer hands in its land a centimetre off it, and a deck may not
                            # stand on a rounding's edge; the corners near the crossings are no tool's to change)
    high = max(land(on(n, s)) for s in (-HALF, HALF, -p["bank_to_bank_m"] / 2.0, p["bank_to_bank_m"] / 2.0))
    return mid, u, math.ceil(round(max(float(p["land_m"]), high), 2) * 20.0 - 1e-6) / 20.0 - DROP


def active():
    return [n for n in sorted(CROSSINGS) if IN_THE_MAP[n]]


# ---- what goes in the map -------------------------------------------------------------------------------------------------
def look(n):
    mid, _, _ = frame(n)
    return {"name": LOOK_NAME, "within": [mid[0], mid[1], HALF + 1.0]}


def deck_run(n, run, land):
    """The road's new run: its places up to the corner before the kit, the deck, its places from the corner after."""
    mid, u, deck = frame(n, land)
    key = 0 if CROSSINGS[n]["along"] == "x" else 1
    s_of = lambda p: (p[key] - mid[key])
    lo = max(s_of(p) for p in run if s_of(p) <= -HALF - RAMP_LEAST)     # the corners of the squares beyond the kit's ends
    hi = min(s_of(p) for p in run if s_of(p) >= HALF + RAMP_LEAST)
    a, b = on(n, lo), on(n, hi)
    places = [[a[0], a[1], round(land(a), 2)]]
    for k, s in enumerate(STATIONS):
        s = max(-HALF, min(HALF, s))           # (--break=short: the end stations stand at the short kit's ends)
        q = on(n, s)
        y = deck + (0.5 if BREAK == "tilt" and k == 3 else 0.0)
        if not places or math.dist(places[-1][:2], q) > 1.0:
            places.append([q[0], q[1], round(y, 2)])
    places.append([b[0], b[1], round(land(b), 2)])
    return [p for p in run if s_of(p) < lo - 0.5] + places + [p for p in run if s_of(p) > hi + 0.5]


def corner(p):
    """Is p a corner of the squares (both its numbers 50 m past a whole hundred)?"""
    return all(abs((v + 50.0) / CELL - round((v + 50.0) / CELL)) < 1e-6 for v in p[:2])


def decks(ways, land):
    """Each crossing in the map: the road's places over it become the deck. `land(p)`: the map's land (no earthworks). The road's
    own places near the crossing are its corners, so a run already made goes back to them first: run twice, it does the same."""
    for n in active():
        w = next(v for v in ways if v["name"] == CROSSINGS[n]["way"])
        mid, _, _ = frame(n)
        near = lambda p: math.dist(p[:2], mid) <= HALF + 300.0         # (a road may have decks of its own elsewhere: they stay)
        w["run"] = deck_run(n, [list(p[:2]) if near(p) else list(p) for p in w["run"] if corner(p) or not near(p)], land)
        had = w.get("look")
        had = had if isinstance(had, list) else [had] if isinstance(had, dict) else []
        # (E, Windows 771) The kit's look first, and no other look of the road's centred on the crossing: the river's own plain deck
        # (tools/make_oxgate_bigriver.py deck(), R02) leaves its look {"name": "country_bridge", "within": [-8700, 6350, 251]} on the
        # road, which has piers every 44 m; first in the list it took the deck over the kit (core/districts.gd own_look: the first that
        # takes a piece is its look) and stood a bent at each of the deck's places 30 m apart, one in the water's middle, where the
        # boat trip stuck. The kit carries the road over the water: the plain deck's look goes with the plain deck's places.
        w["look"] = [look(n)] + [v for v in had if not (isinstance(v, dict) and isinstance(v.get("within"), list) and math.dist(v["within"][:2], mid) < 60.0)]
        if BREAK == "pier":
            w["look"] = [{"name": PLAIN_DECK_LOOK, "within": [mid[0], mid[1], HALF + 101.0]}] + w["look"]     # (the made fault: as on the merge)
    return ways


def deck_at(n, run, s):
    """The road's height over the crossing at s along it (from its run's places)."""
    mid, u, _ = frame(n)
    key = 0 if CROSSINGS[n]["along"] == "x" else 1
    pts = sorted(((p[key] - mid[key], p[2]) for p in run if len(p) > 2 and abs(p[key] - mid[key]) <= HALF + 300.0), key=lambda q: q[0])
    if s <= pts[0][0]:
        return pts[0][1]           # (past the deck's ends the road is on the land: the end's own height)
    for (s0, y0), (s1, y1) in zip(pts, pts[1:]):
        if s0 <= s <= s1:
            return y0 + (y1 - y0) * (s - s0) / (s1 - s0) if s1 > s0 else y0
    return pts[-1][1]


def fill_y(n, run, side):
    """The fill's level at one end: the road's underside at the fill's outer end, so the fill never stands through the road."""
    return round(min(deck_at(n, run, side * (HALF + FILL_TO)), deck_at(n, run, side * HALF)) - SLAB, 2)


def earthworks(ways):
    """The fills at the kit's ends, for the map's "earthworks" (after the river's own: a fill raises what the cut took)."""
    out = []
    if not FILLS:
        return out
    for n in active():
        mid, u, _ = frame(n)
        w = next(v for v in ways if v["name"] == CROSSINGS[n]["way"])
        nx, nz = -u[1], u[0]
        for side, name in ((-1, "a"), (1, "b")):
            s0, s1 = side * (HALF + CROSSINGS[n].get("fill_from", FILL_FROM) - FILL_FACE), side * (HALF + FILL_TO + FILL_FACE)
            h = FILL_HALF + FILL_FACE
            corners = [on(n, s0), on(n, s1)]
            line = [[round(corners[0][0] + nx * h, 1), round(corners[0][1] + nz * h, 1)], [round(corners[1][0] + nx * h, 1), round(corners[1][1] + nz * h, 1)],
                    [round(corners[1][0] - nx * h, 1), round(corners[1][1] - nz * h, 1)], [round(corners[0][0] - nx * h, 1), round(corners[0][1] - nz * h, 1)]]
            out.append({"name": "oxgate_crossing_%d_fill_%s" % (n, name), "kind": "works", "ways": [CROSSINGS[n]["way"]], "face": FILL_FACE,
                        "levels": [{"how": "fill", "y": fill_y(n, w["run"], side), "line": line}], "ramps": []})
    return out


def cells():
    """The squares this tool puts a block on."""
    return [{"at": list(CROSSINGS[n]["cell"]), "block": "base:oxgate_crossing_%d" % n} for n in active()
            if os.path.exists(os.path.join(BLOCKS, "oxgate_crossing_%d.tscn" % n))]


def scene(n):
    """Crossing n's block scene, as text: the kit, stood at the deck's height, its place from its square's middle."""
    mid, u, deck = frame(n)
    cx, cz = CROSSINGS[n]["cell"][0] * CELL, CROSSINGS[n]["cell"][1] * CELL
    basis = "1, 0, 0, 0, 1, 0, 0, 0, 1" if CROSSINGS[n]["along"] == "x" else "0, 0, -1, 0, 1, 0, 1, 0, 0"
    p = plan()[n]
    return """[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/%(kit)s.glb" id="kit"]

[node name="oxgate_crossing_%(n)d" type="Node3D"]
script = ExtResource("block")
title = "%(title)s"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false, "ways_through": true}
metadata/about = "Written by tools/make_oxgate_crossings.py: change the tool and run it with --write."

[node name="Bridge" parent="." instance=ExtResource("kit")]
transform = Transform3D(%(basis)s, %(bx)s, 0, %(bz)s)
script = ExtResource("stand_at")
height = %(by)s
metadata/pad = false
metadata/deck_rail = true
metadata/about = "Crossing %(n)d of Oxgate's ring (%(way)s over the big river, %(water)s m of water, %(banks)s m bank to bank): the bridge kit's 300 m deck truss, all the road does not draw. The road wears the look country_kit_bridge over it, with no rail or piers of its own, so the kit's railings keep a car on the deck."
""" % {"kit": KIT, "n": n, "title": "%s bridge" % CROSSINGS[n]["way"], "basis": basis, "bx": round(mid[0] - cx, 2), "bz": round(mid[1] - cz, 2), "by": deck,
       "way": CROSSINGS[n]["way"], "water": p["over_water_m"], "banks": p["bank_to_bank_m"]}


# ---- what stands in the boats' channel (K9) -------------------------------------------------------------------------------
_SOLID = []


def kit_solid():
    """The kit's solid as the game takes it (its glTF's `solid-colonly` mesh, art/kit_bridge_road_300.py): each triangle's box in the
    kit's own axes, (x0, x1, y0, y1), x along the road from its middle, y from the top of the road. Read from the model, so a rebuilt
    kit is checked as built."""
    if not _SOLID:
        import struct
        data = open(os.path.join(ROOT, "mods", "base", "models", KIT + ".glb"), "rb").read()
        size = struct.unpack_from("<I", data, 12)[0]
        g = json.loads(data[20:20 + size])
        binary = 20 + size + 8

        def read(i):
            a = g["accessors"][i]
            v = g["bufferViews"][a["bufferView"]]
            fmt, width = {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}[a["componentType"]]
            k = {"SCALAR": 1, "VEC3": 3}[a["type"]]
            at, stride = binary + v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", width * k)
            return [struct.unpack_from("<" + fmt * k, data, at + j * stride) for j in range(a["count"])]
        mesh = next(g["meshes"][nd["mesh"]] for nd in g["nodes"] if nd.get("name", "").endswith("-colonly") and "mesh" in nd)
        for prim in mesh["primitives"]:
            pts = read(prim["attributes"]["POSITION"])
            idx = [i[0] for i in read(prim["indices"])]
            for t in range(0, len(idx), 3):
                tri = [pts[i] for i in idx[t:t + 3]]
                _SOLID.append((min(q[0] for q in tri), max(q[0] for q in tri), min(q[1] for q in tri), max(q[1] for q in tri)))
    return _SOLID


def look_taking(w, at, looks):
    """The look a way wears at a place (core/districts.gd own_look: the first of its own that takes the piece, by the piece's middle,
    here the place itself; else its kind's look, the district's not asked)."""
    own = w.get("look")
    for v in (own if isinstance(own, list) else [own] if own else []):
        if isinstance(v, str) and v in looks:
            return v
        if isinstance(v, dict) and v.get("name") in looks:
            if "within" in v and math.dist(at, v["within"][:2]) <= v["within"][2]:
                return v["name"]
            if "beyond" in v and math.dist(at, v["beyond"][:2]) > v["beyond"][2]:
                return v["name"]
    return w.get("kind", "")


def road_bents(w, looks):
    """The road's own bents along its deck (core/ways.gd _piers): on each stretch between two places with heights, every "every" m
    of its look's piers or so (n = the stretch's length over "every", rounded, at least 1), and at its far end where the next stretch
    has heights too. Each: (place (x, z), its half length along the road, the look). Its height over the land is not asked: over the
    channel it is the river's (the channel is the water's, dug or not yet)."""
    out = []
    full = w["run"]
    for i in range(len(full) - 1):
        a, b = full[i], full[i + 1]
        if len(a) < 3 or len(b) < 3:
            continue
        joint = i + 2 < len(full) and len(full[i + 2]) > 2
        length = math.dist(a[:2], b[:2])
        mid_ab = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        name = look_taking(w, mid_ab, looks)
        spec = looks.get(name, {}).get("piers")
        if not isinstance(spec, dict) or length < 0.01:
            continue
        every = max(4.0, float(spec.get("every", 30.0)))
        n = max(1, round(length / every))
        for k in range(1, n + (1 if joint else 0)):
            f = k / n
            out.append(((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), float((spec.get("size") or [1.4, 1.4])[1]) * 0.5, name))
    return out


# ---- the check ------------------------------------------------------------------------------------------------------------
def same(a, b, tol=0.05):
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
    import check_earth as E
    import make_oxgate_bigriver as B       # (read only: its Ground and Works shape the land as the game does)
    m = json.load(open(MAP, encoding="utf-8"))
    bad = []

    def ok(name, good, note):
        print("  %-58s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    H = {}
    i0, j0 = m["heights"]["origin"]
    for r, row in enumerate(m["heights"]["rows"]):
        for k, v in enumerate(row):
            H[(i0 + k, j0 + r)] = v
    ground = B.Ground(H)
    land = ground.at
    stored = {w["name"]: w for w in m["ways"]}
    if BREAK == "stale":
        n = active()[0]
        w = stored[CROSSINGS[n]["way"]]
        k = next(i for i, p in enumerate(w["run"]) if len(p) > 2 and abs(p[2] - frame(n)[2]) < 0.01)
        w["run"][k][2] += 0.3
        print("  (a fault made in a copy of the map: one deck place of %s 0.3 m high)" % CROSSINGS[n]["way"])
    elif BREAK:
        print("  (a fault made in the tool: the map is built from it, not read)")
    # What this tool writes, from the road's own places (a deck's places taken back to the road's corners).
    mine = json.loads(json.dumps([stored[CROSSINGS[n]["way"]] for n in active()]))
    decks(mine, land)
    if BREAK in TOOL_FAULTS:
        use = {w["name"]: w for w in mine}
    else:
        use = stored
    fills = earthworks(list(use.values()))
    print("OXGATE_CROSSINGS: crossings in the map: %s; not yet: %s" % (", ".join("%d (%s)" % (n, CROSSINGS[n]["way"]) for n in active()) or "none",
          ", ".join("%d (%s)" % (n, CROSSINGS[n]["way"]) for n in sorted(CROSSINGS) if not IN_THE_MAP[n]) or "none"))
    if BREAK not in TOOL_FAULTS:
        held = all(same(stored[w["name"]]["run"], w["run"], 0.01) and same(stored[w["name"]].get("look"), w.get("look")) for w in mine)
        held_e = same([e for e in m["earthworks"] if e["name"].startswith("oxgate_crossing_")], earthworks(mine))
        held_c = [c for c in m["cells"] if c["block"].startswith("base:oxgate_crossing_")] == cells()
        scenes = all(os.path.exists(os.path.join(BLOCKS, "oxgate_crossing_%d.tscn" % n)) and open(os.path.join(BLOCKS, "oxgate_crossing_%d.tscn" % n), encoding="utf-8").read() == scene(n) for n in active())
        ok("the map holds what this tool writes", held and held_e and held_c and scenes,
           "the roads' decks and looks %s, the fills %s, the blocks' squares %s, the block scenes %s" % (
               "the same" if held else "DIFFER", "the same" if held_e else "DIFFER", "the same" if held_c else "DIFFER", "the same" if scenes else "DIFFER (run --write)"))
    looks = json.load(open(os.path.join(ROOT, "mods", "base", "ways", "ways_look.json"), encoding="utf-8"))
    kl, cl = looks.get(LOOK_NAME, {}), looks.get("country", {})
    plain = kl.get("deck_rail") is False and "piers" not in kl and not [q for q in kl.get("pieces", []) if q.get("on") == "deck"] \
        and all(same(kl.get(k), cl.get(k)) for k in ("surface", "shoulder", "ragged", "kerb", "crossings", "paint", "far_paint_floor", "far_wear"))
    ok("the deck's look: a country road's, no rail or piers of its own", plain, "%s: deck_rail %s, piers %s, deck pieces %d" % (
        LOOK_NAME, kl.get("deck_rail"), "none" if "piers" not in kl else "SOME", len([q for q in kl.get("pieces", []) if q.get("on") == "deck"])))
    for n in active():
        p = plan()[n]
        mid, u, deck = frame(n)
        w = use[CROSSINGS[n]["way"]]
        key = 0 if CROSSINGS[n]["along"] == "x" else 1
        print("  crossing %d, %s: the plan's middle (%.0f, %.0f), %d m of water, %d m bank to bank, land %.1f m" % (
            n, CROSSINGS[n]["way"], p["at"][0], p["at"][1], p["over_water_m"], p["bank_to_bank_m"], p["land_m"]))
        # K1 square: the kit's middle over the plan's crossing, along the road
        off = math.dist(mid, p["at"])
        across = abs(mid[1 - key] - p["at"][1 - key])
        ok("  %d the kit stands square over the plan's crossing" % n, off <= 5.0 and across < 0.01,
           "its middle %.1f m from the plan's, %.2f m off the road's line" % (off, across))
        # K2 the deck level over the kit, the road's line through its middle
        on_kit = [q for q in w["run"] if len(q) > 2 and abs(q[key] - mid[key]) <= HALF + 0.01]
        level = max(abs(q[2] - deck) for q in on_kit) if on_kit else 99.0
        ends = [deck_at(n, w["run"], -HALF), deck_at(n, w["run"], HALF)]
        ok("  %d the road is level on the kit, from end to end" % n, len(on_kit) >= 9 and level <= 0.01 and None not in ends and abs(ends[0] - ends[1]) < 0.01,
           "%d places over it, the furthest %.2f m off %.2f (0.01 allowed)" % (len(on_kit), level, deck))
        # K3 boats: room over the water and no pier within 20 m of its middle
        room = deck + LOWEST
        near = min(abs(s - (p["at"][key] - mid[key])) - WATER_PIER_HALF for s in (-WATER_PIER, WATER_PIER))
        ok("  %d a boat's room: %.1f m over the water, no pier in the middle 40 m" % (n, CLEAR), room >= CLEAR and near >= CHANNEL,
           "%.2f m from the water to the lowest steel; the nearest water pier's face %.1f m from the water's middle" % (room, near))
        # K4 the ends: behind the plan's bank tops
        behind = HALF - p["bank_to_bank_m"] / 2.0
        ok("  %d the abutments stand behind the plan's bank tops" % n, behind >= 0.0, "%.1f m behind each (the plan's banks %d m apart)" % (behind, p["bank_to_bank_m"]))
        # K5 the road off the kit: straight to the corners, no steeper than a country road takes (6 in 100)
        offk = sorted(((q[key] - mid[key], q[2]) for q in w["run"] if len(q) > 2 and abs(q[key] - mid[key]) <= HALF + 300.0), key=lambda q: q[0])
        grades = [abs(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(offk, offk[1:]) if b[0] > a[0]]
        corner_ok = all(abs(q[1] - land(on(n, q[0]))) < 0.02 for q in (offk[0], offk[-1]))
        ok("  %d the road comes off the kit to the land at both corners" % n, corner_ok and max(grades) <= 0.06,
           "from (%.0f) %.2f m to (%.0f) %.2f m; the steepest stretch %.1f in 100; its ends on the land %s" % (
               offk[0][0], offk[0][1], offk[-1][0], offk[-1][1], 100 * max(grades), "yes" if corner_ok else "NO"))
        # K6 the road nowhere in the ground: from corner to corner every 2 m, over the land as the game shapes it (the river's cut
        # and the fills in, where they are)
        box = (mid[0] - 400, mid[0] + 400, mid[1] - 400, mid[1] + 400)
        works = B.Works(ground, [e for e in m["earthworks"] if not e["name"].startswith("oxgate_crossing_")] + earthworks(list(use.values())), where=box)
        buried, b_at = -INF_, 0.0
        for k in range(int(offk[0][0]), int(offk[-1][0]) + 1, 2):
            d = works.at(on(n, k)) - deck_at(n, w["run"], k)
            if d > buried:
                buried, b_at = d, k
        ok("  %d the road is nowhere in the ground" % n, buried <= 0.05,
           "from corner to corner every 2 m the ground at the most %.2f m %s the road's top, at %+.0f m (0.05 over allowed)" % (abs(buried), "over" if buried > 0 else "under", b_at))
        # K7 the fills: one at each end, never through the road
        mine_f = [e for e in fills if e["name"].startswith("oxgate_crossing_%d_" % n)]
        under = all(e["levels"][0]["y"] <= min(deck_at(n, w["run"], s) for s in (side * (HALF + d) for d in range(0, int(FILL_TO) + 1))) - SLAB + 0.005
                    for e, side in zip(mine_f, (-1, 1))) if len(mine_f) == 2 else False
        ok("  %d a fill at each end, under the road's underside" % n, len(mine_f) == 2 and under,
           "%d fills, at %s m" % (len(mine_f), " and ".join("%.2f" % e["levels"][0]["y"] for e in mine_f)))
        # K8 after the dig: the ground under each end and the fill's join, from the map as the game shapes it
        dug = works.at(mid) < 0.0
        if dug:
            gaps = []
            for side in (-1, 1):
                for d in range(0, int(FILL_TO) + 1):
                    s = side * (HALF + d)
                    gaps.append((deck_at(n, w["run"], s) - SLAB) - works.at(on(n, s)))
            worst, at = 0.0, mid
            for side in (-1, 1):
                for s in range(int(HALF) - 40, int(HALF + FILL_TO + FILL_FACE) + 10, 2):
                    for a in range(-int(FILL_HALF + FILL_FACE) - 10, int(FILL_HALF + FILL_FACE) + 11, 2):
                        q = on(n, side * s)
                        q = (q[0] - u[1] * a, q[1] + u[0] * a)
                        h = works.at(q)
                        g = max(abs(works.at((q[0] + dx, q[1] + dz)) - h) for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)))
                        if g > worst:
                            worst, at = g, q
            ok("  %d the dug bank meets the deck's ends, walkable" % n, max(gaps) <= 0.6 and worst <= STEEPEST,
               "from each abutment 16 m outward the ground stands at most %.2f m under the road's underside (0.6 allowed); round the fills the steepest falls %.2f m in a metre (%.1f degrees, 27.5 at most) at (%.0f, %.0f)" % (
                   max(gaps), worst, math.degrees(math.atan(worst)), at[0], at[1]))
        else:
            print("  %d the river is not dug here yet (the ground at the middle %.1f m): the bank's join is checked when it is" % (n, works.at(mid)))
        # K9 the boats' channel (Windows 771, the boat trip stuck under row_4_1's deck on the merge with R02): along the road the
        # water's middle +/- CHANNEL, from the river's bed up to CLEAR over the water. Nothing of the crossing stands in it: the kit's
        # solid (from its model; the kit is the same both ways along, so both are tried), the road's own bents under its deck (by the
        # look the road wears there) and the fills.
        water = float(m.get("water_level", 0.0))
        top = water + CLEAR
        wm = p["at"][key] - mid[key]           # the water's middle along the road, from the kit's
        boat = json.load(open(BOAT_FILE, encoding="utf-8"))
        boat_h = float(boat["body"][1]) + float(boat.get("cabin", [0, 0, 0])[1])
        kit_in, kit_near = 0, INF_
        for x0, x1, y0, y1 in kit_solid():
            if deck + y0 >= top:
                continue
            for a0, a1 in ((x0, x1), (-x1, -x0)):
                gap = max(a0 - (wm + CHANNEL), (wm - CHANNEL) - a1)
                kit_in += gap < 0.0
                kit_near = min(kit_near, max(a0 - wm, wm - a1, 0.0))
        bents = [(round((q[0] - mid[0]) * u[0] + (q[1] - mid[1]) * u[1], 2), hz, name) for q, hz, name in road_bents(w, looks)
                 if math.dist(q, mid) <= HALF + 300.0]       # (from corner to corner: the road's decks elsewhere are not this crossing's)
        bent_in = [b for b in bents if abs(b[0] - wm) - b[1] < CHANNEL]
        fill_in = []
        for e in fills:
            if e["name"].startswith("oxgate_crossing_%d_" % n):
                ss = [(q[0] - mid[0]) * u[0] + (q[1] - mid[1]) * u[1] for q in e["levels"][0]["line"]]
                if min(ss) < wm + CHANNEL and max(ss) > wm - CHANNEL:
                    fill_in.append(e["name"])
        over = look_taking(w, p["at"], looks)
        ok("  %d no solid of the crossing in the boats' channel" % n, kit_in == 0 and not bent_in and not fill_in and boat_h <= CLEAR,
           "the water's middle +/-%.0f m along the road, from the bed to %.1f m (the water %.1f, %.1f m over it; a motorboat stands %.1f m, "
           "mods/base/vehicles/motorboat.json): the kit's solid %d in it (the nearest under %.1f m %.1f m from the middle), the road's "
           "bents %d in it of %d (it wears %s over the water%s), fills %d in it" % (
               CHANNEL, top, water, CLEAR, boat_h, kit_in, top, kit_near, len(bent_in), len(bents), over,
               (", one at %+.1f m" % bent_in[0][0]) if bent_in else "", len(fill_in)))
    print("OXGATE_CROSSINGS: %s" % ("FAIL (%s)" % "; ".join(b.strip() for b in bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--write" in sys.argv[1:] and not BREAK:
        for n in active():
            path = os.path.join(BLOCKS, "oxgate_crossing_%d.tscn" % n)
            open(path, "w", encoding="utf-8", newline="\n").write(scene(n))
            print("wrote %s" % os.path.relpath(path, ROOT).replace(os.sep, "/"))
    sys.exit(check())
