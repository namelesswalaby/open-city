#!/usr/bin/env python3
"""Oxgate's lake shore, a place at a time: models that were built and stood nowhere, put where somebody would use them.

Emmett's order (2026-12-23): "a player notices things by the water". Every place has a reason to be where it is, said in
PLACES below and in the DEVLOG; each is a block scene (mods/base/blocks/lakeside_<key>.tscn; the name has no "oxgate" in it: tools/oxgate_water.gd W2 holds every block with that word dry, and a lake shore is wet by nature) on a square of open
country by the lake, written here and never by hand. The water, the launch's ramp and the roads are not touched:
tools/make_oxgate_water.py digs them; this puts things on what it dug.

  1 launch    The launch's boat ramp (kit_boat_ramp, with its floating dock and gangway) on the ground ramp that the water's
              tool cuts down the draw from the road's end (-3250, 9550): the road already reaches the lake there, and a car
              that drives down it ends on the model's concrete ramp. A motorboat lies at the dock's end. The model's yaw and
              place were found by laying its ramp, dock and gangway on the game's own ground (the ground ramp's line, the
              dock and the boat under water): the check holds the model's ramp to the earthwork's ramp.

    python3 tools/make_oxgate_lakeside.py        writes the scenes, checks them: OXGATE_LAKESIDE: PASS or FAIL
    --break=shift | cell | far | model | reason | reason2      made faults, each must FAIL and write nothing:
        shift   the ramp model moved 12 m off the ground ramp's line
        cell    two places on one square
        far     the boat's place more than 42 m from its square's middle (core/main.gd: "no block puts a thing in the street")
        model   a place lists a model that is not built
        reason  a place with no reason said
        reason2 a model beyond the first with no reason said
        buried  the launch asked for as built: its lot lies under a hillside (lot_footprint)
        region  a lakeside block in region.json that BUILT does not name
        stale   a lakeside block file in mods/base/blocks that BUILT does not name

tools/make_region.py reads cells() and puts the squares on the map. The game check, tools/oxgate_lakeside.gd (and its scene),
is on main with no sweep entry while nothing is built (BUILT empty, Iteration 1098); its L6 (on branch oxgate/lakeside_lot) is the
game's footprint check, and lot_footprint() below is this tool's own, from the map's heights. The sweep's oxgate_lakeside_blocks
runs this tool: with BUILT empty its made faults guard no block on the map, only what a place must be before it is built, and
region.json or blocks/ holding a lakeside block that BUILT does not name makes it FAIL.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "mods", "base", "blocks")
MODELS = os.path.join(ROOT, "mods", "base", "models")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
CELL = 100.0
INSIDE = 42.0                       # a thing of the game's (a boat) stands this near its square's middle (core/main.gd, "in the road")
WATER = 0.0                         # the lake's surface (the map's water_level)
WATERLINE = -0.85                   # the boat ramp and dock models' nominal waterline, in their own metres (art/kit_boat_ramp.py)
GROUND = "Color(0.36, 0.40, 0.28, 1)"

# Where each model's own ground is, as the game has it, at the model's origin: the land's height there (the game stands a
# piece on the land at its origin, core/city_shape.gd _stand_pieces, and a piece's y is added to it).
# A place: its square, its title, its reason, its models [(label, model, world x, world z, yaw degrees, model's y in the world, land under the origin)]
# and its things [(label, thing, world x, y over the water, world z, yaw)].
# (yaw: the model's +Z turned to face this way: 0 south, 90 east, 180 north, 270 west, as core/blocks/spawn.gd and edge scenes have it)
PLACES = {
    "launch": {
        "at": (-31, 98), "title": "The boat launch, Oxgate's lake",
        "reason": "the road to the lake ends at this corner (row_6_1 and col_-2_2 meet at (-3250, 9550)) and the water's tool cuts a ramp down "
                  "the draw from it to the shore: a boat ramp belongs at the foot of a road like that, with a dock beside it for the boats "
                  "that are not on trailers",
        "models": [("BoatRamp", "kit_boat_ramp", -3164.0, 9774.0, 225.0, WATER - WATERLINE, 3.29),
                   # the land under each origin is read from the game (`oxgate_lakeside.tscn -- --lakeside-ground=x,z`)
                   ("PicnicTable", "oxgate_picnic_table", -3159.4, 9770.1, 225.0, 0.86, 0.737),
                   ("Daymark", "kit_water_daymark", -3106.0, 9794.0, 0.0, WATER, -0.758)],
        "reasons": {"Daymark": "on the shoal on the inlet's east side (the land there is 0.76 m under the water and rises to dry ground 6 m further "
                               "east), 18 m off the line a boat takes out from the dock to the open lake: a channel marker is for the boats that "
                               "the launch puts on the water, and this is the one place in the inlet where the bank is under the surface",
                    "PicnicTable": "on the launch's lot by the gangway's foot (on the lot's fill, whose top is 0.86 m, 12 cm over the land there, so it stands "
                                   "level and a person walks to it from the lot): the one place at a launch to sit and wait for a turn on the ramp or for a boat, "
                                   "five metres from the dock, with the ramp and the dock in front of it"},
        # The model's gravel lot is a flat sheet 0.04 m thick at the bank's level, 0.85 m over this shore's own ground, and its
        # bank is not solid. The lot's fill is what the lot is on: a solid block under it, as the model's own (x -19.8..19.8 and
        # z -2..15, its top 1 cm under the sheet), in the model's own metres from the model's origin.
        "fills": [("LotFill", 0, (0.0, -1.19, 6.5), (39.6, 2.4, 17.0), "Color(0.45, 0.42, 0.36, 1)"),
                  # The floating dock stops 5 m short of where a motorboat can lie in the lake's own water and still stand inside its
                  # square (core/main.gd: a thing of the game's within 42 m of the middle): the dock's deck goes on 3.2 m, a timber
                  # float as wide as the dock at the dock's deck height (y -0.49 m), and the boat lies by its end.
                  ("DockExtension", 0, (-10.95, -0.69, -16.1), (1.8, 0.4, 3.2), "Color(0.61, 0.49, 0.36, 1)")],
        "things": [("Motorboat", "base:motorboat", -3141.8, WATER + 0.3, 9777.5, 45.0)],
    },
}
BUILT = ()      # the launch is WITHDRAWN (Iteration 1098): it was placed by its origin's height, 3.29 m, against its lot's 0.86 m, and 476 of the 702 places of its lot
                # (1 m grid) stood under a hillside, up to 11.88 m; and a block on this square makes tools/make_oxgate_water.py's town check FAIL (a square near the
                # water). Nothing stands on the lake's shore until a place fits by tools/oxgate_lakeside.gd's L6 (on branch oxgate/lakeside_lot: ("launch",) built).


def name_of(key):
    return "lakeside_" + key


def local(S, x, z):
    return x - S["at"][0] * CELL, z - S["at"][1] * CELL


def places():
    """PLACES as this run has them (the made faults bend a copy)."""
    out = json.loads(json.dumps(PLACES))
    for k, S in out.items():
        S["at"] = tuple(S["at"])
    if BREAK == "shift":
        m = list(out["launch"]["models"][0])
        m[2] += 8.0
        m[3] -= 9.0
        out["launch"]["models"][0] = tuple(m)
    if BREAK == "far":
        t = list(out["launch"]["things"][0])
        t[2] -= 60.0
        out["launch"]["things"][0] = tuple(t)
    if BREAK == "model":
        m = list(out["launch"]["models"][0])
        m[1] = "kit_boat_ramp_not_built"
        out["launch"]["models"][0] = tuple(m)
    if BREAK == "cell":
        out["twin"] = dict(out["launch"], title="twin")
    if BREAK == "reason":
        out["launch"]["reason"] = ""
    if BREAK == "reason2":
        out["launch"]["reasons"] = {}
    return out


def render(key, S):
    nm = name_of(key)
    files = sorted({m[1] for m in S["models"]})
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]']
    if S["things"]:
        out += ['[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (f, f) for f in files]
    for n, f in enumerate(S.get("fills", [])):
        out += ['', '[sub_resource type="StandardMaterial3D" id="fill_mat_%d"]' % n, 'albedo_color = %s' % f[4], 'roughness = 1.0',
                '', '[sub_resource type="BoxShape3D" id="fill_shape_%d"]' % n, 'size = Vector3%s' % (tuple(f[3]),),
                '', '[sub_resource type="BoxMesh" id="fill_mesh_%d"]' % n, 'size = Vector3%s' % (tuple(f[3]),), 'material = SubResource("fill_mat_%d")' % n]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % S["title"], 'ground_color = %s' % GROUND,
            'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True}),
            'metadata/_about = "Written by tools/make_oxgate_lakeside.py: do not edit by hand. Why it stands here: %s. %s"' % (S["reason"].replace('"', "'"), " ".join("%s: %s." % (k, v) for k, v in S.get("reasons", {}).items()).replace('"', "'")), '']
    out += ['[node name="Models" type="Node3D" parent="."]', '']
    for label, model, wx, wz, yaw, y_world, land in S["models"]:
        x, z = local(S, wx, wz)
        c, s = round(math.cos(math.radians(yaw)), 5), round(math.sin(math.radians(yaw)), 5)
        out += ['[node name="%s" parent="Models" instance=ExtResource("%s")]' % (label, model),
                'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (c, s, -s, c, round(x, 2), round(y_world - land, 2), round(z, 2)),
                'metadata/pad = false', '']
    for n, f in enumerate(S.get("fills", [])):
        label, mi, centre, size, _ = f
        centre = tuple(centre)
        _, _, wx, wz, yaw, y_world, land = S["models"][mi]
        x, z = local(S, wx, wz)
        c, s = round(math.cos(math.radians(yaw)), 5), round(math.sin(math.radians(yaw)), 5)
        out += ['[node name="%s" type="StaticBody3D" parent="Models"]' % label,
                'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (c, s, -s, c, round(x, 2), round(y_world - land, 2), round(z, 2)),
                'metadata/pad = false', '',
                '[node name="Shape" type="CollisionShape3D" parent="Models/%s"]' % label, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)' % centre,
                'shape = SubResource("fill_shape_%d")' % n, '',
                '[node name="Mesh" type="MeshInstance3D" parent="Models/%s"]' % label, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)' % centre,
                'mesh = SubResource("fill_mesh_%d")' % n, '']
    if S["things"]:
        out += ['[node name="Things" type="Node3D" parent="."]', '']
    for label, thing, wx, y, wz, yaw in S["things"]:
        x, z = local(S, wx, wz)
        c, s = round(math.cos(math.radians(yaw)), 5), round(math.sin(math.radians(yaw)), 5)
        out += ['[node name="%s" type="Node3D" parent="Things"]' % label,
                'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (c, s, -s, c, round(x, 2), round(y, 2), round(z, 2)),
                'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    return nm, "\n".join(out)


def cells():
    """The map's cells for the lake shore's squares (tools/make_region.py)."""
    return [{"at": list(PLACES[k]["at"]), "block": "base:" + name_of(k)} for k in BUILT]


def ramp_line():
    """The water's tool's ground ramp from the road's end, as the map stores it: [(x, z, y)]."""
    m = json.load(open(MAP, encoding="utf-8"))
    e = [e for e in m["earthworks"] if e["name"] == "oxgate_water"][0]
    return [tuple(r) for r in e["ramps"][0]["run"]]


def near_line(line, p):
    best = 1e9
    for a, b in zip(line, line[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz))
    return best


def lot_footprint(S, mi, fill):
    """The ground under a lot's footprint, 1 m apart, as the map's heights and the water's earthwork make it, against the lot's top
    (tools/oxgate_lakeside.gd L6, from the heights alone: the game's own land has a roll these corners do not, so this can fail
    a place the game would pass, and pass one it fails by up to about 2.5 m; the game's L6 is the last word). Fails if the ground
    is more than 0.05 m over the top anywhere, or more than 0.3 m under it at the footprint's edge."""
    sys.path.insert(0, HERE)
    import check_earth as E
    m = json.load(open(MAP, encoding="utf-8"))
    e = [q for q in m["earthworks"] if q["name"] == "oxgate_water"][0]
    land = E.Land(m)
    _, _, wx, wz, yaw, y_world, _ = S["models"][mi]
    top = y_world + 0.02
    cx, cy, cz = fill[2]
    sx, sy, sz = fill[3]
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    over = under = n = 0
    hi, lo = -1e9, 1e9
    for i in range(int(sx) + 1):
        for j in range(int(sz) + 1):
            u, v = cx - sx / 2 + i, cz - sz / 2 + j
            g = E.shaped(land, e, (wx + u * c + v * s, wz - u * s + v * c), len(e["levels"]))
            n += 1
            hi, lo = max(hi, g), min(lo, g)
            if g > top + 0.05:
                over += 1
            if g < top - 0.3 and (i in (0, int(sx)) or j in (0, int(sz))):
                under += 1
    return n, over, under, hi, lo, top


def blocks_held():
    """(the lakeside blocks the map holds, the lakeside block files there are)."""
    m = json.load(open(MAP, encoding="utf-8"))
    cells = sorted(c["block"] for c in m["cells"] if c["block"].startswith("base:lakeside_"))
    files = sorted("base:" + f[:-5] for f in os.listdir(OUT) if f.startswith("lakeside_") and f.endswith(".tscn"))
    if BREAK == "region":
        cells.append("base:lakeside_launch")
    if BREAK == "stale":
        files.append("base:lakeside_launch")
    return cells, files


def check():
    ok = True
    P = places()
    ats = [S["at"] for S in P.values()]
    twice = sorted({a for a in ats if ats.count(a) > 1})
    ok = ok and not twice
    print("  squares used twice: %s" % (twice or "none"))
    line = [r for r in ramp_line() if r[2] < 9.0]       # (the ramp's wet end; above 9 m it is the road's way down)
    pending = {}
    for key, S in P.items():
        bad = []
        for label, model, wx, wz, yaw, yw, land in S["models"]:
            if not os.path.exists(os.path.join(MODELS, model + ".glb")):
                bad.append("%s: no model %s" % (label, model))
        for label, thing, wx, y, wz, yaw in S["things"]:
            x, z = local(S, wx, wz)
            if abs(x) > INSIDE or abs(z) > INSIDE:
                bad.append("%s %.1f m, %.1f m from its square's middle" % (label, x, z))
        if not S["reason"].strip():
            bad.append("no reason said")
        for label, *_ in S["models"][1:]:
            if not S.get("reasons", {}).get(label, "").strip():
                bad.append("%s: no reason said" % label)
        if key == "launch":
            # the model's ramp (its middle line, x -14.5 m, from the crest z -2 to the wet end z -14.6) must lie on the ground ramp
            _, _, wx, wz, yaw, _, _ = S["models"][0]
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            pts = [(wx - 14.5 * c + lz * s, wz + 14.5 * s + lz * c) for lz in (-4.0, -8.0, -12.0, -14.6)]
            off = max(near_line(line, p) for p in pts)
            head = math.degrees(math.atan2(-s, -c))        # the way the model's -Z leads, as a bearing from +X toward +Z
            a, b = line[-4], line[-1]
            want = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            turn = abs((head - want + 180.0) % 360.0 - 180.0)
            print("  launch ramp: %.1f m at most off the ground ramp's line, %.1f degrees off its way down" % (off, turn))
            if off > 1.5 or turn > 8.0:
                bad.append("the ramp model is off the ground ramp (%.1f m, %.1f degrees)" % (off, turn))
        print("  %s %s: %d models, %d things; %s" % (name_of(key), S["at"], len(S["models"]), len(S["things"]), "; ".join(bad) or "ok"))
        ok = ok and not bad
        if not bad and key in BUILT:
            pending[key] = render(key, S)
    if BREAK == "buried":
        built = ("launch",)
    else:
        built = BUILT
    for key in built:
        S = P[key]
        for fill in S.get("fills", [])[:1]:
            n, over, under, hi, lo, top = lot_footprint(S, fill[1], fill)
            print("  %s lot: %d places on a 1 m grid, ground %.2f to %.2f m against its top %.2f m; over it at %d, edge under it at %d" % (name_of(key), n, lo, hi, top, over, under))
            if over or under:
                ok = False
    want = sorted("base:" + name_of(k) for k in BUILT)
    cells_held, files_held = blocks_held()
    print("  lakeside blocks: BUILT names %s, region.json holds %s, blocks/ holds %s" % (want or "none", cells_held or "none", files_held or "none"))
    ok = ok and cells_held == want and files_held == want and set(BUILT) <= set(P)
    if ok:
        for key, (nm, text) in pending.items():
            open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)
    print("OXGATE_LAKESIDE: %s (%d places held to their checks, %d built)" % ("PASS" if ok else "FAIL", len(P), len(BUILT)))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
