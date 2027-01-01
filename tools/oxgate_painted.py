"""Puts the painted models into Oxgate's blocks, wherever a painter has finished one.

    python tools/oxgate_painted.py               every block whose own maker dresses it here (OWN below), then the lit windows, the counts and the checks
    python tools/oxgate_painted.py NAME ...      only these blocks (oxgate_flats_lime_1); refused if one's own maker does not dress it here
    python tools/oxgate_painted.py NAME ... --not-its-makers      dresses such a block all the same: it is meant
    python tools/oxgate_painted.py --plain       does any plain model in PUT_IN below still stand in a block of Oxgate? OXGATE_PLAIN: PASS or FAIL; writes nothing
    python tools/oxgate_painted.py --lit         are enough windows alight at 23:00 in the buildings of LIT_LEAST below? OXGATE_LIT: PASS or FAIL; writes nothing
    python tools/oxgate_painted.py --lit --break=empty | far      an empty list, or a far version without the mall's store entrances: it must FAIL
    python tools/oxgate_painted.py --look        says what fits and what does not, and writes nothing
    python tools/oxgate_painted.py --break=lost | moved | twin | missing | nofar | bare      spoils the result on purpose: the check must FAIL

Run it again whenever painters finish more. The scripts that write these blocks (make_oxgate.py, _edge, _hospital, _crossroads and others)
pass each scene through dress() before they save it, so running one of them again keeps the paintings. A maker that does not is left alone:
its blocks choose their own paintings (the streets, the highway, the college) or are plain until their piece lands (the river flats), and are
only read here, so that a house does not match its neighbour there. Naming such a block is refused, because it would undo what its maker
chose: Main Street's (oxgate_main_<number>, make_oxgate_main.py's own) would lose every painting it has, 282 of them. And whoever asks,
no block may come out with a painting or painted glass taken off a building that had it: the check fails and nothing is written.

It writes everything or nothing: what the last step needs (numpy and Pillow, for tools/make_painted_json.py) is looked for before the first
file is written, and if anything fails after that, every file is put back as it was. that is tools/all_or_nothing.py, and tools/check_all_or_nothing.py holds this script to it.

A painted model takes a building's place, turn and all it says of itself. It is used only if (fits() below):
  - nothing of the old solid shape is gone, and what the painter added (furniture) lies within the old outline;
  - what was added leaves every doorway, the way through the rooms and the path to the front door WAY m clear;
  - it is drawn no bigger than the old one, give or take SPILL m;
  - its far version is beside it (<name>_far), and it has the parts the game looks for by name;
and a block takes its paintings only if neither its triangles nor its surfaces go up, and one of them comes down.
Its own colours stay (no tint), and night lights that looked for a part it does not have are left out: mods/base/painted.json
lights its windows (tools/make_painted_json.py --add). Its far version is the game's to put in (core/block_scene.gd, attach_far).

Which painting (_painted, _painted_b, ...): from the block's name and the building's place, never the same as next door's or as
the one straight across, while there is another. The game's town is worked out whole each time, so the answer is always the same.
"""
import collections
import glob
import json
import math
import os
import re
import struct
import subprocess
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_or_nothing  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
MODELS = os.path.join(ROOT, "mods", "base", "models")
REGION = os.path.join(ROOT, "mods", "base", "maps", "region.json")
# Solid a painting is known to leave out, and may: which of the plain model's triangles, how many, and why.
KNOWN = os.path.join(ROOT, "art", "data", "painted_solid_known.json")
WAY = 0.8                                                   # m kept clear at doors, through rooms and to the front door
SPILL = 0.15                                                # m a painting may stick out past the old one (a rake against a wall)
# Painted, and not to be placed yet: take a line out when it is settled, and run this again.
HOLD = {"kit_raised_bed": "the painted plants are not good enough"}
# Plain models whose painting has taken their place everywhere in Oxgate, whichever script writes the block: none may come back (--plain).
PUT_IN = ("kit_bus_stop_post", "oxgate_beepis_head_office", "oxgate_implement_dealer", "oxgate_mall", "oxgate_movie_palace", "oxgate_signal_tower")
TALLER = {"kit_mobile_home_painted_c", "oxgate_glass_warehouse_painted", "oxgate_river_warehouse_painted", "oxgate_library_painted", "oxgate_mall_painted"}      # the library's eave reaches out at its two sharp corners, over its own lot; the rest: drawn more than SPILL m past the old one and still right: only an aerial, or roof fans, are taller; the river warehouse is 0.23 m deeper, and nothing stands within a meter of it; the mall's is the ridge of its middle skylight, 0.33 m
# Only its ground-floor doors are held clear, those over a floor lower than this many metres. The paintings have a board along the edge of the porch
# roof, before the upstairs door: 1.2 m of roof is left (0.7 on _b), and upper floors are set aside for now (walaby, 2026-12-22, through Dave).
GROUND_DOORS = {"kit_victorian_brick": 2.0}
# No far version, and none wanted: flat paint on the ground, a wire fence, a bin pen or a bus stop, 96 triangles or fewer in 1 surface, so there is nothing cheaper to swap to.
# (The bike rack is 148 triangles in 1 surface since Windows 706 squared its legs: still one draw, too small for a far version to save one.)
FLAT = {"kit_bike_rack_painted", "kit_iron_fence_5_painted", "kit_iron_gate_painted", "kit_dumpster_pen_painted", "kit_fencerow_20_painted", "kit_bay_rows_painted", "kit_bay_row_single_12_painted", "kit_bay_rows_6_painted", "kit_bus_stop_post_painted"}
KEEP_ROLES = {"door_leaf"}                                  # parts the game looks for by name (Gully's hides its cafe's door leaves and hangs its own)
# One building that stays as it is though its kind has paintings.
PLAIN = {("oxgate_strip_3e", "Buildings/OutFastFood"): "Gully's cafe has its own finish, laid on the old model's parts (mods/base/scripts/gullys_finish.gd)"}
CELL = 100.0                                                # m, a square of the map
NEXT, ROW = 15.0, 6.0                                       # next door: this far along the row at most, and this far out of line
REACH = re.compile(r"^metadata/next_door = ([\d.]+)", re.M)   # a block with wider lots says so itself, and two such blocks look that far along the row
GIVEN = re.compile(r'^metadata/paintings = "given"', re.M)   # a block whose table names its paintings keeps them, and its neighbours are chosen round it
ACROSS, LINE = 55.0, 5.0                                    # straight across: this far in front at most, and this far to the side
BREAK = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

path_of = lambda name: os.path.join(BLOCKS, name + ".tscn")
read = lambda name: open(path_of(name), encoding="utf-8", newline="").read()
mains = lambda name: bool(re.match(r"oxgate_main_\d", name))
has = lambda g: os.path.isfile(os.path.join(MODELS, g + ".glb"))


# ------------------------------------------------------------------ models
_models = {}


def model(g):
    """What a .glb holds: tris and surfaces drawn, roles, the drawn box, and the triangles of its solid shape."""
    if g not in _models:
        raw = open(os.path.join(MODELS, g + ".glb"), "rb").read()
        n = struct.unpack("<I", raw[12:16])[0]
        doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]
        kind = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}

        def values(i):
            a = doc["accessors"][i]
            v, form = doc["bufferViews"][a["bufferView"]], "<%d%s" % ({"SCALAR": 1, "VEC3": 3}[a["type"]], kind[a["componentType"]])
            at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or struct.calcsize(form)
            return [struct.unpack_from(form, data, at + k * step) for k in range(a["count"])]
        m = {"tris": 0, "surfaces": 0, "solid": set(), "roles": {x.get("name", "") for x in doc.get("materials", [])}}
        lo, hi = [1e9] * 3, [-1e9] * 3
        for node in doc["nodes"]:
            for p in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
                a = doc["accessors"][p["attributes"]["POSITION"]]
                if "colonly" not in node.get("name", ""):
                    m["tris"] += doc["accessors"][p["indices"]]["count"] // 3
                    m["surfaces"] += 1
                    off = node.get("translation", (0, 0, 0))
                    lo, hi = [min(lo[i], a["min"][i] + off[i]) for i in range(3)], [max(hi[i], a["max"][i] + off[i]) for i in range(3)]
                else:
                    v = [tuple(round(c, 2) + 0.0 for c in q) for q in values(p["attributes"]["POSITION"])]
                    k = [q[0] for q in values(p["indices"])]
                    m["solid"] |= {tuple(sorted((v[k[i]], v[k[i + 1]], v[k[i + 2]]))) for i in range(0, len(k), 3)}
        m["box"] = (lo, hi)
        _models[g] = m
    return _models[g]


def around(points):
    points = list(points)
    return [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]


def lumps(tris):
    """Triangles joined by their corners, each lot as the box round it."""
    top = {}

    def find(p):
        while top.setdefault(p, p) != p:
            p = top[p]
        return p
    for t in tris:
        for p in t[1:]:
            top[find(p)] = find(t[0])
    lots = collections.defaultdict(list)
    for t in tris:
        lots[find(t[0])] += t
    return [around(v) for v in lots.values()]


# ------------------------------------------------------------------ is there still room to walk
STEP = 0.05


def shadow(tris, y0, y1):
    """What stands between two heights, seen from above: the outline (a line or a polygon) of the slice of each triangle."""
    out = set()
    for t in tris:
        poly = list(t)
        for y, keep in ((y0, 1), (y1, -1)):
            cut = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                a, b = (p[1] - y) * keep, (q[1] - y) * keep
                if a >= 0:
                    cut.append(p)
                if a * b < 0:
                    f = a / (a - b)
                    cut.append(tuple(p[i] + f * (q[i] - p[i]) for i in range(3)))
            poly = cut
            if not poly:
                break
        flat = sorted({(round(p[0], 3), round(p[2], 3)) for p in poly})
        if not flat:
            continue
        (ax, az), (bx, bz) = flat[0], flat[-1]
        if all(abs((bx - ax) * (z - az) - (bz - az) * (x - ax)) < 1e-4 for x, z in flat):
            out.add((flat[0], flat[-1]))
        else:
            out.add(tuple(dict.fromkeys((round(p[0], 3), round(p[2], 3)) for p in poly)))
    return out


def apart(p, shape):
    """How far a point is from an outline (0 inside a polygon)."""
    best, inside = 1e9, len(shape) > 2
    turn = 0
    for (ax, az), (bx, bz) in zip(shape, shape[1:] + shape[:1]):
        dx, dz = bx - ax, bz - az
        n = dx * dx + dz * dz
        f = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / n)) if n else 0.0
        best = min(best, math.hypot(p[0] - ax - f * dx, p[1] - az - f * dz))
        side = dx * (p[1] - az) - dz * (p[0] - ax)
        if side * turn < 0:
            inside = False
        turn = turn or side
    return 0.0 if inside else best


def taken(shapes, r, lo, hi):
    """The squares of a STEP m net where somebody 2 r wide cannot stand."""
    out = set()
    for s in shapes:
        x0, x1 = max(lo[0], min(p[0] for p in s) - r), min(hi[0], max(p[0] for p in s) + r)
        z0, z1 = max(lo[1], min(p[1] for p in s) - r), min(hi[1], max(p[1] for p in s) + r)
        for i in range(math.ceil(x0 / STEP), math.floor(x1 / STEP) + 1):
            for k in range(math.ceil(z0 / STEP), math.floor(z1 / STEP) + 1):
                if (i, k) not in out and apart((i * STEP, k * STEP), s) < r - 1e-6:
                    out.add((i, k))
    return out


def doorways(solid, floor):
    """The openings one can walk through at a floor, (x0, z0, x1, z1): the underside of a wall over nothing."""
    heads = [t for t in solid if len({p[1] for p in t}) == 1 and floor + 1.9 <= t[0][1] <= floor + 2.5]
    body = shadow(solid, floor + 0.25, floor + 1.75)
    out = []
    for lo, hi in lumps(heads):
        x0, z0, x1, z1 = lo[0], lo[2], hi[0], hi[2]
        if min(x1 - x0, z1 - z0) <= 0.4 and 0.6 <= max(x1 - x0, z1 - z0) <= 6.0 and all(apart(((x0 + x1) / 2, (z0 + z1) / 2), s) > 0.25 for s in body):
            out.append((x0, z0, x1, z1))
    return out


def reach(blocked, start, lo, hi):
    todo, seen = [start], {start}
    while todo:
        i, k = todo.pop()
        for q in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
            if q not in seen and q not in blocked and lo[0] <= q[0] * STEP <= hi[0] and lo[1] <= q[1] * STEP <= hi[1]:
                seen.add(q)
                todo.append(q)
    return seen


def in_the_way(old, added, below=1e9):
    """What the added solid pieces shut: a list of plain words, empty when all is clear. Also says how many doorways it looked at.
    below: only the doors over a floor lower than this (GROUND_DOORS)."""
    (ox, _, oz), (ax, _, az) = around(p for t in old for p in t)
    lo, hi = (ox - 1.5, oz - 1.5), (ax + 1.5, az + 1.5)
    pieces, bad, looked = lumps(added), [], 0
    floors = sorted({t[0][1] for t in old if len({p[1] for p in t}) == 1 and doorways(old, t[0][1])}) if pieces else []
    floors = [f for i, f in enumerate(floors) if i + 1 == len(floors) or floors[i + 1] - f > 0.6]      # (a floor, not the boards or slab just under it)
    for floor in [f for f in floors if f < below]:
        doors = doorways(old, floor)
        near = [b for b in pieces if b[1][1] > floor - 0.6 and b[0][1] < floor + 1.75]
        looked += len(doors)
        before = shadow(old, floor + 0.25, floor + 1.75)
        after = before | shadow(added, floor + 0.05, floor + 1.75)
        for x0, z0, x1, z1 in doors:
            wide_x = x1 - x0 > z1 - z0                       # (it is walked through along z)
            mid = ((x0 + x1) / 2, (z0 + z1) / 2)
            half = min(WAY, max(x1 - x0, z1 - z0)) / 2
            for way in (-1, 1):
                # as far as a person's own width inside; outside, all the way from the door to the edge of the house
                far, u = 0.6, 0.2
                while True:
                    p = (mid[0], mid[1] + way * u) if wide_x else (mid[0] + way * u, mid[1])
                    if not (ox < p[0] < ax and oz < p[1] < az):
                        far = u
                        break
                    if any(apart(p, s) < 0.05 for s in before) or any(d != (x0, z0, x1, z1) and d[0] <= p[0] <= d[2] and d[1] <= p[1] <= d[3] for d in doors):
                        break
                    u += STEP
                strip = (mid[0] - half, min(mid[1], mid[1] + way * far), mid[0] + half, max(mid[1], mid[1] + way * far)) if wide_x else \
                        (min(mid[0], mid[0] + way * far), mid[1] - half, max(mid[0], mid[0] + way * far), mid[1] + half)
                for b in near:
                    if b[0][0] < strip[2] - .005 and b[1][0] > strip[0] + .005 and b[0][2] < strip[3] - .005 and b[1][2] > strip[1] + .005:
                        bad.append("a piece at (%.2f, %.2f) stands %s the door at (%.2f, %.2f)" % ((b[0][0] + b[1][0]) / 2, (b[0][2] + b[1][2]) / 2, "on the path to" if far > 0.6 else "in", *mid))
        # everywhere somebody WAY m wide could go before, from door to door and into every room, they still can
        r = WAY / 2
        was, now = taken(before, r, lo, hi), taken(after, r, lo, hi)
        spots = []
        for x0, z0, x1, z1 in doors:
            wide_x = x1 - x0 > z1 - z0
            for way in (-1, 1):
                p = ((x0 + x1) / 2, (z0 + z1) / 2 + way * 0.6) if wide_x else ((x0 + x1) / 2 + way * 0.6, (z0 + z1) / 2)
                spots.append((round(p[0] / STEP), round(p[1] / STEP)))
        start = (math.ceil(lo[0] / STEP), math.ceil(lo[1] / STEP))
        a, b = reach(was, start, lo, hi), reach(now, start, lo, hi)
        for q in spots:
            if q in a and q not in b:
                bad.append("(%.2f, %.2f) by a door can no longer be reached %.1f m wide" % (q[0] * STEP, q[1] * STEP, WAY))
        IN_REACH[floor] = (sum(q in a for q in spots), len(spots))
    return bad, looked


IN_REACH = {}
_fits = {}


def left_out(kit, painted, gone):
    """Whether the triangles a painting is without are just the ones art/data/painted_solid_known.json says it may be: all inside the box, and that many."""
    with open(KNOWN, encoding="utf-8") as f:
        for e in json.load(f)["entries"]:
            if "box" in e and e["plain"] == kit and painted in e["painted"]:       # (an entry "whole": a building with walls of its own; not for here)
                lo, hi = e["box"]
                return len(gone) == e["missing"] and all(lo[i] - .005 <= p[i] <= hi[i] + .005 for t in gone for p in t for i in range(3))
    return False


def fits(kit, painted):
    """Whether a painting can stand where the old model does: (yes or no, why not, what to look at once)."""
    if painted not in _fits:
        a, b = model(kit), model(painted)
        why, note = [], []
        why += ["held: " + v for k, v in HOLD.items() if k in kit]
        gone, added = a["solid"] - b["solid"], b["solid"] - a["solid"]
        if gone and left_out(kit, painted, gone):
            note.append("without %d solid triangles, as painted_solid_known.json says" % len(gone))
            gone = set()
        if gone or added and not a["solid"]:
            why.append("%d triangles of the old solid shape are gone" % len(gone) if gone else "the old one has no solid shape")
        elif added:
            lo, hi = around(p for t in a["solid"] for p in t)
            lo, hi = [min(lo[i], a["box"][0][i]) for i in range(3)], [max(hi[i], a["box"][1][i]) for i in range(3)]      # (or inside what the old one drew: kit_shopfront_wide_25's crest can be stood on since Iteration 1186)
            out = [q for q in lumps(added) if any(q[0][i] < lo[i] - .01 or q[1][i] > hi[i] + .01 for i in range(3))]
            if out:
                why.append("%d added solid pieces lie outside the old outline and the old drawing" % len(out))
            else:
                shut, doors = in_the_way(a["solid"], added, GROUND_DOORS.get(kit, 1e9))
                why += sorted(set(shut))
                note.append("%d solid pieces added, %d doorways looked at" % (len(lumps(added)), doors))
                if not doors:
                    why.append("solid pieces were added and no doorway was found to check them against")
        over = max(max(a["box"][0][i] - b["box"][0][i], b["box"][1][i] - a["box"][1][i]) for i in range(3))
        less = max([b["box"][0][i] - a["box"][0][i] for i in (0, 2)] + [a["box"][1][i] - b["box"][1][i] for i in range(3)])
        if over > SPILL and painted not in TALLER:
            why.append("it is drawn %.2f m bigger" % over)
        elif over > .02:
            note.append("drawn %.2f m past the old one" % over)
        if less > SPILL:
            note.append("drawn %.2f m short of the old one" % less)
        if not has(painted + "_far") and painted not in FLAT:
            why.append("it has no far version beside it")
        lost = sorted((KEEP_ROLES & a["roles"]) - b["roles"])
        if lost:
            why.append("it has no part called " + ", ".join(lost))
        _fits[painted] = (not why, "; ".join(why), "; ".join(note))
    return _fits[painted]


def kit_of(g):
    """The model a painting is of; any other model is itself."""
    m = re.match(r"(.+)_painted(_glass)?(_[b-z])?$", g)
    for kit in (m.group(1), re.sub(r"_[b-z]$", "", m.group(1))) if m else ():      # (kit_strip_mall_unit_b_painted: there is no _b but the painting)
        if has(kit):
            return kit
    return g


_looks = {}


def paintings(kit):
    """Every painting of a model, usable or not (the _glass ones are Main's)."""
    if kit not in _looks:
        _looks[kit] = [g for g in [kit + "_painted"] + [kit + t % c for c in "bcdefghij" for t in ("_painted_%s", "_%s_painted")] if has(g) and kit_of(g) == kit]
    return _looks[kit]


# ------------------------------------------------------------------ scenes
NODE = re.compile(r'\[node name="([^"]+)"([^\]]*?)instance=ExtResource\("([^"]+)"\)\]')
MODEL = re.compile(r'\[ext_resource type="PackedScene" path="res://mods/base/models/([^"]+)\.glb" id="([^"]+)"\]')


def buildings(text):
    """Every model a scene places: [node path, model, transform (12 numbers), the section's place in the text]."""
    ids = {i: g for g, i in MODEL.findall(text)}
    out = []
    for m in NODE.finditer(text):
        parent = re.search(r'parent="([^"]+)"', m.group(2))
        end = text.find("\n[", m.end())
        t = re.search(r"^transform = Transform3D\(([^)]*)\)", text[m.end():end if end > 0 else None], re.M)
        if m.group(3) in ids:
            out.append([(parent.group(1) + "/" if parent and parent.group(1) != "." else "") + m.group(1), ids[m.group(3)],
                        [float(v) for v in t.group(1).split(",")] if t else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], m.start()])
    return out


_town, _at, _reach, _given = {}, {}, {}, {}


def reach_of(text):
    m = REACH.search(text)
    return float(m.group(1)) if m else NEXT


def town():
    """Every block of Oxgate as it is on disk: name -> buildings."""
    if not _town:
        for c in json.load(open(REGION, encoding="utf-8"))["cells"]:
            _at.setdefault(str(c.get("block", "")).replace("base:", ""), []).append((c["at"], int(c.get("turn", 0)) % 4))
        for f in glob.glob(path_of("oxgate_*")):
            name = os.path.basename(f)[:-5]
            text = read(name)
            _town[name], _reach[name], _given[name] = buildings(text), reach_of(text), bool(GIVEN.search(text))
    return _town


def stands(name, t):
    """Where a building stands on the map and which way it faces, once for each square its block is used on: (x, z, and a step in front of it)."""
    out = []
    for (cx, cz), turn in _at.get(name) or [((zlib.crc32(name.encode()) % 9999 + 9999, 0), 0)]:
        x, z, fx, fz = t[9], t[11], t[2], t[8]              # (the basis is written by rows: its third column is the model's own front)
        for _ in range(turn):                               # (core/map_builder.gd, turned)
            x, z, fx, fz = -z, x, -fz, fx
        out.append((cx * CELL + x, cz * CELL + z, fx, fz))
    return out


def neighbours(places, names):
    """Who is next door to or straight across from whom: {a building's place in the list: the others'}. names: each one's block."""
    far = [_reach.get(n, NEXT) for n in names]
    out = {i: set() for i in range(len(places))}
    spots = [(i, *q) for i, all_ in enumerate(places) for q in all_]

    def pair(i, k):
        if i != k:                                          # (a block used twice, opposite itself, cannot differ from itself)
            out[i].add(k)
            out[k].add(i)
    for me in spots:
        i, x, z, fx, fz = me
        across = []
        for other in spots:
            k, u, w, gx, gz = other
            if other is me or abs(u - x) > ACROSS + 1 or abs(w - z) > ACROSS + 1:
                continue
            ahead, side = (u - x) * fx + (w - z) * fz, (w - z) * fx - (u - x) * fz
            if fx * gx + fz * gz > 0.9 and abs(side) <= min(far[i], far[k]) and abs(ahead) <= ROW:
                pair(i, k)
            elif fx * gx + fz * gz < -0.9 and 0 < ahead <= ACROSS and abs(side) <= LINE:
                across.append((ahead, k))
        if across:
            pair(i, min(across)[1])
    return out


def share_out(keys, near, looks, fixed):
    """A painting for each building: the first of its own order that no neighbour has; it goes back on itself when it is stuck."""
    order = {}
    for i, key in enumerate(keys):
        n = zlib.crc32(key.encode()) % len(looks)
        order[i] = looks[n:] + looks[:n]
    got, tries = dict(fixed), [0]

    def left(i):
        return [g for g in order[i] if all(got.get(k) != g for k in near[i])]

    def go(todo):
        if not todo:
            return True
        tries[0] += 1
        i = min(todo, key=lambda q: (len(left(q)), -len(near[q]), keys[q]))
        for g in left(i):
            got[i] = g
            if go(todo - {i}):
                return True
            del got[i]
            if tries[0] > 4000:
                return False
        return False
    rest, sets = {i for i in range(len(keys)) if i not in fixed}, []
    while rest:                                             # (each cluster of neighbours on its own)
        todo, seen = [min(rest, key=lambda q: keys[q])], set()
        while todo:
            q = todo.pop()
            if q not in seen:
                seen.add(q)
                todo += [k for k in near[q] if k in rest and k not in seen]
        rest -= seen
        sets.append(seen)
    for s in sets:
        tries[0] = 0
        if not go(frozenset(s)):                            # no way without a match: as few as can be
            for i in sorted(s, key=lambda q: keys[q]):
                got[i] = min(order[i], key=lambda g: sum(got.get(k) == g for k in near[i]))
    return got


def choose(blocks, name):
    """{(block, node path): the painting}, worked out for the whole town at once, of every kind of building that stands in one block."""
    kinds, out = collections.defaultdict(list), {}
    here = {kit_of(b[1]) for b in blocks[name]}
    for n in sorted(blocks):
        for path, g, t, _ in blocks[n]:
            if kit_of(g) in here and (n, path) not in PLAIN and not (mains(n) and g == kit_of(g)):        # (Main's buildings that are not painted match nobody)
                kinds[kit_of(g)].append((n, path, g, t))
    for kit, all_ in kinds.items():
        looks = [g for g in paintings(kit) if fits(kit, g)[0]]
        if looks and any(not mains(q[0]) for q in all_):
            near = neighbours([stands(q[0], q[3]) for q in all_], [q[0] for q in all_])
            got = share_out(["%s|%s|%.2f %.2f" % (q[0], q[1], q[3][9], q[3][11]) for q in all_], near, looks, {i: q[2] for i, q in enumerate(all_) if mains(q[0]) or _given.get(q[0])})
            out.update({(q[0], q[1]): got[i] for i, q in enumerate(all_) if not mains(q[0])})
    return out


def cost(models_):
    models_ = list(models_)
    return sum(model(g)["tris"] for g in models_), sum(model(g)["surfaces"] for g in models_)


def cheaper(a, b):
    return b[0] <= a[0] and b[1] <= a[1] and a != b


def swap(text, new):
    """A scene with each building at a path in `new` drawn by the model given there."""
    here = buildings(text)
    was = {b[0]: b[1] for b in here}
    new = {p: g for p, g in new.items() if was.get(p, g) != g}
    now = dict(was, **new)
    parts = re.split(r"\n(?=\[)", text)
    out = []
    for part in parts:
        m, head = NODE.match(part), re.match(r'\[node name="([^"]+)"[^\]]*?parent="([^"]+)"', part)
        path = (head.group(2) + "/" if head.group(2) != "." else "") + head.group(1) if head else None
        if m and path in new:
            part = part[:m.start(3)] + new[path] + part[m.end(3):]
            part = re.sub(r"\nmetadata/wall_tint = [^\n]*", "", part)
        elif head and head.group(2) in now and 'ExtResource("night_glass")' in part:
            role = re.search(r'^role = "([^"]+)"', part, re.M)
            it = model(now[head.group(2)])
            if "painted" in it["roles"] and (role.group(1) if role else "glass") not in it["roles"]:
                continue                                    # its light looks for a part the painting does not have (the pylons are painted in place)
        out.append(part)
    text = "\n".join(out)
    used, ids = {m.group(3) for m in NODE.finditer(text)}, {i for _, i in MODEL.findall(text)}
    lines, done = [], False
    for line in text.split("\n"):
        m = MODEL.match(line)
        if m and not done:
            done = True
            keep = [(g, i) for g, i in MODEL.findall(text) if i in used] + [(g, g) for g in sorted(set(new.values()) - ids)]
            lines += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % q for q in sorted(keep)]
        if not m and not (line.startswith("[ext_resource") and line.endswith('id="night_glass"]') and text.count('ExtResource("night_glass")') == 0):
            lines.append(line)
    return "\n".join(lines)


def taken_off(old, new):
    """The paintings, and the painted glass, that a building wore in the old scene and does not in the new: [(node path, the painting)]. A painting on HOLD is meant to come off."""
    now = {b[0]: b[1] for b in buildings(new)}
    held = lambda g: any(k in g for k in HOLD)
    return [(p, g) for p, g, _, _ in buildings(old) if g != kit_of(g) and not held(g) and p in now and (now[p] == kit_of(now[p]) or "_glass" in g and "_glass" not in now[p])]


LEFT = {}                                                   # block -> why its paintings were left out


def dress(name, text):
    """A block's scene with the painted models in it. The scripts that write Oxgate's blocks call this before they save."""
    blocks = dict(town(), **{name: buildings(text)})
    _reach[name], _given[name] = reach_of(text), bool(GIVEN.search(text))
    picks = {p: g for (n, p), g in choose(blocks, name).items() if n == name}
    plain = {b[0]: kit_of(b[1]) for b in blocks[name]}
    before, after = cost(plain.values()), cost(picks.get(p, g) for p, g in plain.items())
    if picks and not cheaper(before, after):
        LEFT[name] = "its triangles would go from %d to %d and its surfaces from %d to %d" % (before[0], after[0], before[1], after[1])
        picks = {}
    from oxgate_blocks import railings
    return railings.add_guards(swap(text, dict(plain, **picks)))


NEEDS = ("numpy", "PIL.Image")                             # what the last step, tools/make_painted_json.py, wants of this same Python
MADE_BY = re.compile(r"[Ww]ritten by (tools/make_\w+\.py)")
_dresses = {}


def own(name):
    """Whether a block's maker, which the scene itself names, passes it through dress(). One that does not chose its models itself."""
    m = MADE_BY.search(read(name))
    if not m:
        return False
    if m.group(1) not in _dresses:
        f = os.path.join(ROOT, *m.group(1).split("/"))
        _dresses[m.group(1)] = os.path.isfile(f) and bool(re.search(r"^[^#\n]*\boxgate_painted\.dress\(", open(f, encoding="utf-8").read(), re.M))
    return _dresses[m.group(1)]


def plain():
    """Where a plain model still stands that has a painting to wear, and how many paintings of its kind stand."""
    bad, worn = [], collections.Counter()
    for n, b in sorted(town().items()):
        for path, g, _, _ in b:
            if g in PUT_IN:
                bad.append("%s %s (%s)" % (n, path, g))
            elif kit_of(g) in PUT_IN:
                worn[kit_of(g)] += 1
    bad += ["%s: %s" % (k, w) for k in PUT_IN for w in [next((fits(k, g)[1] for g in paintings(k) if not fits(k, g)[0]), "")] if w]
    bad += ["%s: no painting of it stands anywhere" % k for k in PUT_IN if not worn[k]]
    print("paintings standing: %s" % ", ".join("%s %d" % q for q in sorted(worn.items())))
    print("OXGATE_PLAIN: %s" % ("FAIL, %d: %s" % (len(bad), "; ".join(bad[:20])) if bad else "PASS, none of the %d plain models stands in Oxgate" % len(PUT_IN)))
    return 1 if bad else 0


# The share of its windows that must be alight on a full night where each stands: before Windows 858 both were lit, and its first pictures showed them
# nearly dark: a show window with nobody in, and offices whose painter had lit half of 6 windows out of 40.
LIT_LEAST = {"oxgate_implement_dealer_painted": 1.0, "oxgate_beepis_head_office_painted": 0.5, "oxgate_mall_painted": 1.0}
LISTED = {"oxgate_implement_dealer_painted": 3, "oxgate_beepis_head_office_painted": 35, "oxgate_mall_painted": 11}      # windows its list must hold: all of none is no light
SAME_FAR = ("oxgate_mall_painted",)                         # its far version must light every one of them too: from two blocks off its store entrances were blank wall
UPSTAIRS = 20                                               # (of the head office's 40 windows upstairs, how many whole ones its list must be able to light)


def alight(number, x, z, share):
    """Is a window lit at full night? The sums of window_lit in core/blocks/night_glass.gd."""
    full = 0xFFFFFFFF
    k = (number * 747796405 & full) ^ (math.floor(x + .5) * 2891336453 & full) ^ (math.floor(z + .5) * 1181783497 & full)
    k ^= k >> 16
    k = k * 2246822519 & full
    k ^= k >> 13
    k = k * 3266489917 & full
    k ^= k >> 16
    return (k & 65535) / 65536.0 < share


def night():
    lists, bad, seen = json.load(open(os.path.join(ROOT, "mods", "base", "painted.json"), encoding="utf-8"))["models"], [], set()
    for n, b in sorted(town().items()):
        for _, g, t, _ in b:
            for x, z, _, _ in stands(n, t) if g in LIT_LEAST and n in _at else []:
                seen.add(g)
                lit = lists[g]["lit"]
                listed = lambda light: {int(q[4]) if len(q) > 4 else k + 1 for k, q in enumerate(light["windows"])}
                numbers = listed(lit) if "--break=empty" not in sys.argv else set()
                gone = numbers - (listed(lists[g + "_far"]["lit"]) if "--break=far" not in sys.argv else {1, 2, 5}) if g in SAME_FAR else ()
                on = sum(alight(k, x, z, lit["share"]) for k in numbers)
                up = sum(q[3] - q[1] < 30 <= q[2] - q[0] for q in lit["windows"])
                ok = on >= LIT_LEAST[g] * len(numbers) and len(numbers) >= LISTED[g] and not gone and ("office" not in g or up >= UPSTAIRS)
                print("%s at (%.0f, %.0f): %d of its %d windows alight at 23:00%s" % (g, x, z, on, len(numbers), ("; %d of them not drawn from far off" % len(gone) if gone else "") + ("" if ok else ": too few")))
                bad += [] if ok else [g]
    bad += ["%s stands nowhere" % g for g in LIT_LEAST if g not in seen]
    print("OXGATE_LIT: %s" % ("FAIL, " + "; ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


def main():
    if "--plain" in sys.argv:
        return plain()
    if "--lit" in sys.argv:
        return night()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mine = sorted(n for n in town() if not mains(n) and own(n))
    names = args or mine
    theirs = [n for n in names if n in town() and n not in mine]
    if theirs and "--look" not in sys.argv and "--not-its-makers" not in sys.argv:
        makers = sorted({(MADE_BY.search(read(n)) or [0, "no script named in it"])[1] for n in theirs})
        print("OXGATE_PAINTED: FAIL, nothing written: %d of the %d blocks named choose their own models (%s ...; %s): run that instead, or say --not-its-makers" % (len(theirs), len(names), ", ".join(theirs[:3]), ", ".join(makers)))
        return 1
    if not BREAK and "--look" not in sys.argv and all_or_nothing.lacking(*NEEDS):      # (before the work, not after it)
        print("OXGATE_PAINTED: FAIL, nothing written: this Python has no %s, which the lit windows need" % " and no ".join(all_or_nothing.lacking(*NEEDS)))
        return 1
    kits = sorted({kit_of(b[1]) for n in mine for b in town()[n]})
    print("painted models of what stands in these %d blocks:" % len(mine))
    for kit in kits:
        for g in paintings(kit):
            ok, why, note = fits(kit, g)
            print("  %-32s %s" % (g, ("fits" + (" (%s)" % note if note else "")) if ok else "LEFT OUT: " + why))
    if "--look" in sys.argv:
        return 0
    old = {n: read(n) for n in names}
    new = {n: dress(n, old[n]) for n in names}
    if BREAK:
        n = next(n for n in names if new[n].count("kit_shed_painted") > 2)
        t = new[n]
        b = [q for q in buildings(t) if "_painted" in q[1]]
        cut = lambda q: (q[3], t.find("\n[", q[3]) + 1)
        if BREAK == "lost":
            t = t[:cut(b[0])[0]] + t[cut(b[0])[1]:]
        elif BREAK == "moved":
            t = t[:b[0][3]] + re.sub(r"[-\d.]+\)", "0.5)", t[b[0][3]:], count=1)
        elif BREAK == "twin":
            t = re.sub(r'ExtResource\("(kit_\w+_painted)_[b-z]"\)', r'ExtResource("\1")', t)
            t = re.sub(r'(models/kit_\w+_painted)_[b-z](\.glb" id="kit_\w+_painted)_[b-z]"', r'\1\2"', t)
        elif BREAK == "bare":                               # one painted house in its plain model again
            t = swap(t, {b[0][0]: kit_of(b[0][1])})
        elif BREAK == "missing":
            t = t.replace('_painted.glb"', '_painted_z.glb"')
        elif BREAK == "nofar":
            real = has
            globals()["has"] = lambda g: g != "kit_shed_painted_far" and real(g)
        new[n] = t
    fails = check(old, new)
    if BREAK or fails:
        print("OXGATE_PAINTED: %s%s" % ("FAIL, nothing written: " + "; ".join(fails[:6]) if fails else "PASS", " (broken on purpose: %s)" % BREAK if BREAK else ""))
        return 1 if fails else 0
    said = []

    def lit():
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_painted_json.py"), "--add"], capture_output=True, text=True)
        said.append(r.stdout.strip() + r.stderr.strip())
        return [] if r.returncode == 0 else ["the lit windows; every file put back"]
    why = all_or_nothing.put({path_of(n): new[n] for n in names}, needs=NEEDS, then=lit, also=[os.path.join(ROOT, "mods", "base", "painted.json")], read={path_of(n): old[n] for n in names})
    report(names, new)
    print("\n".join(said))
    changed = sum(new[n] != old[n] for n in names)
    print("OXGATE_PAINTED: %s" % ("FAIL, " + "; ".join(why) if why else "PASS, %d blocks written, %d as they were" % (changed, len(names) - changed)))
    return 1 if why else 0


def check(old, new):
    """No building lost, moved or doubled, none with its painting or its painted glass taken off, every model there, no painting beside itself while there is another."""
    bad = []
    say = lambda b: collections.Counter((q[0], kit_of(q[1]), tuple(q[2])) for q in b)
    for n in new:
        a, b = say(buildings(old[n])), say(buildings(new[n]))
        names_ = [g for g, _ in MODEL.findall(new[n]) if not has(g)]
        if names_:
            bad.append("%s: no such model as %s" % (n, ", ".join(names_)))
        near_only = sorted({q[1] for q in buildings(new[n]) if q[1] != kit_of(q[1]) and q[1] not in FLAT and not has(q[1] + "_far")})
        if near_only:
            bad.append("%s: no far version beside %s" % (n, ", ".join(near_only)))
        if a != b or any(v > 1 for v in b.values()):
            bad.append("%s: %d buildings lost or moved, %d new or doubled" % (n, sum((a - b).values()), sum((b - a).values()) + sum(v - 1 for v in b.values() if v > 1)))
        off = taken_off(old[n], new[n])
        if off:
            bad.append("%s: %d buildings lose their painting, %d of them painted glass (%s, %s ...)" % (n, len(off), sum("_glass" in g for _, g in off), *off[0]))
        if len(NODE.findall(old[n])) != len(NODE.findall(new[n])):
            bad.append("%s: %d models placed, and %d before" % (n, len(NODE.findall(new[n])), len(NODE.findall(old[n]))))
        rest = lambda t: [q for q in re.split(r"\n(?=\[)", t) if not q.startswith("[ext_resource") and not NODE.match(q) and "night_glass" not in q]
        if rest(old[n]) != rest(new[n]):
            bad.append("%s: something besides its buildings changed" % n)
    blocks = dict(town(), **{n: buildings(t) for n, t in new.items()})
    kinds = collections.defaultdict(list)
    for n in sorted(blocks):
        for path, g, t, _ in blocks[n]:
            if g != kit_of(g):
                kinds[kit_of(g)].append((n, path, g, t))
    pairs = 0
    for kit, all_ in kinds.items():
        if len([g for g in paintings(kit) if not has(kit) or fits(kit, g)[0]]) < 2:
            continue
        near = neighbours([stands(q[0], q[3]) for q in all_], [q[0] for q in all_])
        for i in near:
            for k in near[i]:
                if i < k and (all_[i][0] in new or all_[k][0] in new) and not (mains(all_[i][0]) and mains(all_[k][0])):
                    pairs += 1
                    if all_[i][2] == all_[k][2]:
                        bad.append("%s %s and %s %s are both %s" % (*all_[i][:2], *all_[k][:2], all_[i][2]))
    print("checked %d blocks: %d buildings, %d pairs next door or straight across" % (len(new), sum(len(buildings(t)) for t in new.values()), pairs))
    return bad


def report(names, new):
    swapped, before, after, blocks, up, same = collections.Counter(), [0, 0], [0, 0], 0, [], 0
    for n in names:
        b = buildings(new[n])
        a, c = cost(kit_of(q[1]) for q in b), cost(q[1] for q in b)
        before, after = [before[i] + a[i] for i in (0, 1)], [after[i] + c[i] for i in (0, 1)]
        mine = [q[1] for q in b if q[1] != kit_of(q[1])]
        swapped.update(mine)
        blocks += bool(mine)
        if mine and not cheaper(a, c):
            up.append(n)
        same += bool(mine) and c[1] == a[1]
    print("%d of %d blocks wear paintings; %d buildings: %s" % (blocks, len(names), sum(swapped.values()), ", ".join("%s %d" % q for q in sorted(swapped.items()))))
    print("drawn near by, every model in these blocks: %d triangles in %d surfaces, and %d in %d before" % (*after, *before))
    for n, why in sorted(LEFT.items()):
        print("  LEFT PLAIN %s: %s" % (n, why))
    if same:
        print("  %d of them have fewer triangles in as many surfaces as before" % same)
    if up:
        print("  DEARER THAN BEFORE: %s" % ", ".join(up))


if __name__ == "__main__":
    sys.exit(main())
