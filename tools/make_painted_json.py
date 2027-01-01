"""Puts the painted buildings' windows, as their own painter found them, in mods/base/painted.json.

    python tools/make_painted_json.py --break=color finds no model's color: it must FAIL
    python tools/make_painted_json.py --break=rooms leaves the glass works' furnaces among the windows: it must FAIL
    python tools/make_painted_json.py --break=sort  files a window of the glass works among its rooms' lights: it must FAIL
    python tools/make_painted_json.py --lights-only   refresh the lights, keeping existing far colors without numpy or Pillow
    python tools/make_painted_json.py --check       writes nothing: is every list in painted.json the one made today? (the colors are not looked at: they want numpy)
    python tools/make_painted_json.py --check --break=stale     one light missing from the file: it must FAIL
    python tools/make_painted_json.py               reads art/data/windows/, what art/painted_windows.py wrote, one .json a script
                                                    (a model it has nothing for takes the list its painter wrote, art/data/<name>_lit.json)

A window as big as half its picture, or numbered past 254, is refused. Every painted model a block scene places must be there, or it fails: a building nobody listed would be dark all night. A model whose built picture is not the one its painter makes today is left out, and named: its lights would land on
the bricks; so is one whose list was measured on a picture of another size. What the file already says of a model besides its windows (how far off its far version starts) is kept.
"""
import glob
import json
import math
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "painted.json")
ROOM = 255                                                  # (art/painted_windows.py's number for a shop's own walls and goods, behind its glass)
SHARE, LAMP, POWER = 0.6, "#ffd08a", 1.4                    # how many windows are lit on a full night, by what, how bright
ALWAYS = ("oxgate_glass_furnace_hall", "oxgate_mall_painted", "oxgate_implement_dealer")      # every window of it, every night: the glass works' tanks never go out, and an open mall lights its doors and boards, a dealer its show window
SKY = 0.25                                                  # a light that sees less of the sky than this from everywhere it is drawn is in a room (the glass works' rooms: 0.06 at most, their windows 0.53 at least)
GLOW_IN = ("oxgate_glass_", "oxgate_mall_painted")          # whose lights on their rooms' walls (a furnace's mouth, a mall's shop windows) go in the rooms' own list
UNDER_A_LID = {"oxgate_mall_painted": (8, 9, 10, 11)}       # outside lights, by number, that see little sky and are right all the same: the glass over and beside the mall's doors, at the back of its porches
share = lambda name: 1.0 if name.startswith(ALWAYS) else SHARE
DARK = ("vacant", "tree_street_", "kit_shed_", "kit_garage_", "kit_alley_garage_", "kit_compost", "kit_iron_", "kit_raised_bed", "_boards_painted", "campus_bollard", "kit_bay_row", "derelict", "kit_house_frame", "kit_country_church", "oxgate_motors", "alley_garage", "kit_backyard_", "kit_mailbox_", "kit_yard_sale", "kit_dumpster_pen", "oxgate_picnic_table", "oxgate_campus_bollard", "kit_bike_rack", "kit_park_shelter_", "oxgate_playground_", "oxgate_ballfield_", "oxgate_glass_warehouse", "oxgate_silo", "oxgate_shed_", "_bay_painted_empty", "kit_fencerow_", "kit_town_limit_sign", "kit_bus_stop_post")    # no windows is no fault: nobody is in a shop to let, a shed, a garage, an empty house or the church at night; bays are paint on the ground
FOLDER = [a for a in sys.argv[1:] if not a.startswith("--")]         # (--add: what it always does, still taken)


def step(name):
    """How much coarser than the picture the game's list of windows is: a far picture's windows are a few pixels wide."""
    return 1 if name.endswith("_far") else 2


def outside(name):
    """The mean color of a model's outside walls, by daylight, as "#rrggbb": what the far view's box and the paper map paint it (core/block_scene.gd,
    _piece). Its far version is the outside alone, so that is what is looked at where there is one. None if it wears no picture."""
    import io
    import numpy as np
    from PIL import Image
    f = os.path.join(ROOT, "mods", "base", "models", name + "_far.glb")
    f = f if os.path.isfile(f) else os.path.join(ROOT, "mods", "base", "models", name + ".glb")
    b = open(f, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, base = json.loads(b[20:20 + n]), 28 + n

    def read(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        kind = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        at, step = base + v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0) or wide * kind().itemsize
        got = np.stack([np.frombuffer(b, kind, wide, at + k * step) for k in range(a["count"])]).astype(np.float64)
        return got / np.iinfo(kind).max if a.get("normalized") else got
    sheets, total, area = {}, np.zeros(3), 0.0
    for node in j["nodes"]:
        if "mesh" not in node or node["name"].endswith("-colonly") or node["name"] in ("inside", "hall", "glass"):
            continue
        for p in j["meshes"][node["mesh"]]["primitives"]:
            m = j["materials"][p["material"]] if "material" in p else {}
            m = m.get("pbrMetallicRoughness", {})
            if "baseColorTexture" not in m or "TEXCOORD_0" not in p["attributes"]:
                continue
            i = j["textures"][m["baseColorTexture"]["index"]]["source"]
            if i not in sheets:
                v = j["bufferViews"][j["images"][i]["bufferView"]]
                q = np.asarray(Image.open(io.BytesIO(b[base + v.get("byteOffset", 0):][:v["byteLength"]])).convert("RGB")) / 255.0
                sheets[i] = np.where(q <= 0.04045, q / 12.92, ((q + 0.055) / 1.055) ** 2.4)
            at, uv = read(p["attributes"]["POSITION"]), read(p["attributes"]["TEXCOORD_0"])
            tone = read(p["attributes"]["COLOR_0"])[:, :3] if "COLOR_0" in p["attributes"] else np.ones((len(at), 3))
            t = read(p["indices"]).astype(int).reshape(-1, 3) if "indices" in p else np.arange(len(at)).reshape(-1, 3)
            flat = np.cross(at[t[:, 1]] - at[t[:, 0]], at[t[:, 2]] - at[t[:, 0]])
            size = np.linalg.norm(flat, axis=1) / 2
            wall = (size > 1e-6) & (np.abs(flat[:, 1]) < size)      # (steeper than 60 degrees: a wall, not a roof or a floor)
            t, size = t[wall], size[wall]
            h, w = sheets[i].shape[:2]
            for u in range(6):                                       # 21 places in each triangle, each as heavy as its share of the wall
                for k in range(6 - u):
                    c = np.array([u + 1 / 3, k + 1 / 3, 6 - u - k - 2 / 3]) / 6
                    q = np.tensordot(uv[t], c, axes=([1], [0]))
                    lit = np.tensordot(tone[t], c, axes=([1], [0])) * np.array(m.get("baseColorFactor", [1, 1, 1, 1])[:3])
                    px = sheets[i][np.clip((q[:, 1] % 1.0 * h).astype(int), 0, h - 1), np.clip((q[:, 0] % 1.0 * w).astype(int), 0, w - 1)] * lit
                    total += (px * size[:, None]).sum(0) / 21
            area += size.sum()
    if area == 0.0:
        return None
    c = np.clip(total / area, 0.0, 1.0)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in c)


def pictures(name):
    """The sizes of the pictures inside a model."""
    f = os.path.join(ROOT, "mods", "base", "models", name + ".glb")
    if not os.path.isfile(f):
        return []
    b = open(f, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    at = [28 + n + j["bufferViews"][i["bufferView"]].get("byteOffset", 0) for i in j.get("images", [])]
    return [struct.unpack(">II", b[o + 16:o + 24]) for o in at]


def fits(name, size):
    """The list's picture is the model's, whole or saved some whole number of times smaller."""
    return any(size[0] > 0 and size[0] % w == 0 and size[0] // w == size[1] / h for w, h in pictures(name))


def sheets(name):
    """Where on its picture a model's rooms (the node "inside") are, and where its outside is: {True: boxes, False: boxes}, 0 to 1 across and down."""
    b = open(os.path.join(ROOT, "mods", "base", "models", name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, base, at = json.loads(b[20:20 + n]), 28 + n, {True: [], False: []}

    def read(i, wide):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        kind = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        return struct.unpack_from("<%d%s" % (a["count"] * wide, kind), b, base + v.get("byteOffset", 0) + a.get("byteOffset", 0))
    over = {c: i for i, node in enumerate(j["nodes"]) for c in node.get("children", [])}
    for i, node in enumerate(j["nodes"]):
        if "mesh" not in node or node["name"].endswith("-colonly"):
            continue
        up, room = i, False
        while up is not None:
            up, room = over.get(up), room or j["nodes"][up].get("name", "").lower().startswith("inside")
        for p in j["meshes"][node["mesh"]]["primitives"]:
            if "TEXCOORD_0" in p["attributes"]:
                uv, k = read(p["attributes"]["TEXCOORD_0"], 2), read(p["indices"], 1)
                for t in range(0, len(k), 3):
                    u, v = [uv[2 * c] for c in k[t:t + 3]], [uv[2 * c + 1] for c in k[t:t + 3]]
                    at[room].append((min(u), min(v), max(u), max(v)))
    return at


def split_rooms(name, lit):
    """A model's lights as (its windows, its rooms' own): a light is its rooms' when it lies on their part of the picture and nowhere on the outside.
    The game lights a room from the "rooms" list alone (core/blocks/night_glass.gd, paint_windows), so left among the windows it is dark for ever."""
    at, (w, h) = sheets(name), lit["image"]
    hit = lambda q, boxes: any(a <= (q[0] + q[2]) / 2 / w <= c and b <= (q[1] + q[3]) / 2 / h <= d for a, b, c, d in boxes)
    rooms = [q for q in lit["windows"] if hit(q, at[True]) and not hit(q, at[False])]
    return [list(q[:4]) + [q[4] if len(q) > 4 else i + 1] if rooms else q for i, q in enumerate(lit["windows"]) if q not in rooms], [list(q[:4]) for q in rooms]      # (each window keeps its number, so near and far light the same ones)


def skies(name, lit):
    """How much sky each light of a model sees from where it is drawn: [[light, one share for each place it is drawn at], ...]. This is how a room's
    light is told from a window without asking what split_rooms asks (whose part of the picture it lies on): 72 looks upwards from 5 cm before
    the light, at every angle, and the share of them that meets nothing of the model. Under a roof that is next to none."""
    b = open(os.path.join(ROOT, "mods", "base", "models", name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, base, tris = json.loads(b[20:20 + n]), 28 + n, []

    def read(i, wide):
        a = j["accessors"][i]
        kind = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        q = struct.unpack_from("<%d%s" % (a["count"] * wide, kind), b, base + j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0))
        return [q[c:c + wide] for c in range(0, len(q), wide)]
    for node in j["nodes"]:
        for p in j["meshes"][node["mesh"]]["primitives"] if "mesh" in node and not node["name"].endswith("-colonly") else []:
            at, uv, k = read(p["attributes"]["POSITION"], 3), read(p["attributes"]["TEXCOORD_0"], 2), [q[0] for q in read(p["indices"], 1)]
            tris += [([at[c] for c in k[t:t + 3]], [uv[c] for c in k[t:t + 3]]) for t in range(0, len(k), 3)]
    sub, dot = lambda a, b: [x - y for x, y in zip(a, b)], lambda a, b: sum(x * y for x, y in zip(a, b))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    walls = [(q[0], sub(q[1], q[0]), sub(q[2], q[0])) for q, _ in tris]

    def met(o, d):
        for a, e, f in walls:
            h = cross(d, f)
            q = dot(e, h)
            if abs(q) > 1e-9:
                to = sub(o, a)
                u, k = dot(to, h) / q, cross(to, e)
                v = dot(d, k) / q
                if 0 <= u <= 1 and v >= 0 and u + v <= 1 and dot(f, k) / q > 1e-3:
                    return True
        return False
    looks = [(math.sin(e) * math.cos(a), math.cos(e), math.sin(e) * math.sin(a)) for e in map(math.radians, (10, 30, 50, 70)) for a in map(math.radians, range(0, 360, 20))]
    out, (w, h) = [], lit["image"]
    for q in lit["windows"] + [q for room in lit.get("rooms", []) for q in room]:
        x, y, seen = (q[0] + q[2]) / 2 / w, (q[1] + q[3]) / 2 / h, []
        for at, (a, b_, c) in tris:
            d = (b_[1] - c[1]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[1] - c[1])
            if abs(d) < 1e-14:
                continue
            s = ((b_[1] - c[1]) * (x - c[0]) + (c[0] - b_[0]) * (y - c[1])) / d
            t = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            if s >= -1e-6 and t >= -1e-6 and s + t <= 1 + 1e-6:
                face = cross(sub(at[1], at[0]), sub(at[2], at[0]))
                long = math.sqrt(dot(face, face))
                o = [s * at[0][k] + t * at[1][k] + (1 - s - t) * at[2][k] + face[k] / long * .05 for k in range(3)]
                up = [g for g in looks if dot(g, face) > .05 * long]
                seen.append(sum(not met(o, g) for g in up) / max(1, len(up)))
        out.append([q, seen])
    return out


data = json.load(open(OUT, encoding="utf-8"))
colors = {k: v["color"] for k, v in data["models"].items() if "color" in v}
was = {k: json.loads(json.dumps(m.get("lit"))) for k, m in data["models"].items()}
for m in data["models"].values():                           # (nothing is kept from the last time: a list nobody made again is an old one)
    m.pop("lit", None)
    m.pop("color", None)
refused, other, old, n = [], [], [], 0
for f in sorted(glob.glob(os.path.join(ROOT, "art", "data", "*_lit.json"))):
    for name, got in json.load(open(f, encoding="utf-8"))["models"].items():
        if got["lit"]["windows"] and "vacant" not in name:
            lit = got["lit"]
            data["models"].setdefault(name, {})["lit"] = {"image": lit["image"], "step": step(name), "share": share(name), "lamp": LAMP, "power": POWER,
                                                          "windows": lit["windows"]}
            if lit.get("rooms"):                             # (the goods behind the glass: core/blocks/night_glass.gd lights them under the sign)
                data["models"][name]["lit"]["rooms"] = [[list(q[:4]) for q in room] for room in lit["rooms"]]
for f in sorted(glob.glob(os.path.join(FOLDER[0] if FOLDER else os.path.join(ROOT, "art", "data", "windows"), "*.json"))):
    if ".json." in os.path.basename(f):                     # (what the painter wrote of its own while it ran)
        continue
    for name, got in json.load(open(f)).items():
        if not got["same"]:
            other.append(name)                               # (its painter's own list, if there is one, was written with the picture)
            continue
        if not fits(name, got["image"]) and "lit" in data["models"].get(name, {}):
            old.append(name)                                 # (painted again since: its painter's own list, until this one is made again)
            continue
        if not got["windows"] or "vacant" in name:           # (a shop to let is dark)
            continue
        panes = [q for q in got["windows"] if len(q) < 5 or q[4] != ROOM]
        rooms = data["models"].get(name, {}).get("lit", {}).get("rooms") or [[q[:4] for q in got["windows"] if len(q) > 4 and q[4] == ROOM]]
        data["models"].setdefault(name, {})["lit"] = {"image": got["image"], "step": step(name), "share": share(name), "lamp": LAMP, "power": POWER, "windows": panes}
        if rooms[0]:                                         # (its painter's own list of the goods, or else its whole room)
            data["models"][name]["lit"]["rooms"] = rooms
lost = []
for name, m in data["models"].items():
    if not name.startswith(GLOW_IN) or "lit" not in m:
        continue
    if name.endswith("_far"):                                # (from far off no room is drawn: a light on nothing that is drawn goes, the others keep their numbers)
        got = skies(name, m["lit"])
        m["lit"]["windows"] = [list(q[:4]) + [q[4] if len(q) > 4 else i + 1] if any(not s for _, s in got) else q for i, (q, s) in enumerate(got) if s]
        lost += ["%s at %s is a room's" % (name, q[:4]) for q, s in got if s and max(s) < SKY]
        continue
    if "rooms" not in m["lit"] and "--break=rooms" not in sys.argv:
        m["lit"]["windows"], own = split_rooms(name, m["lit"])
        if own and "--break=sort" in sys.argv:
            own.append(m["lit"]["windows"].pop(0)[:4])
        if own:
            m["lit"]["rooms"] = [own]
    if name.startswith(ALWAYS) and "rooms" in m["lit"]:
        m["lit"]["rooms_share"] = 1.0
    ours = len(m["lit"]["windows"])
    for i, (q, s) in enumerate(skies(name, m["lit"])):       # (looked at another way than they were sorted)
        if not s or (max(s) < SKY) != (i >= ours) and not (i < ours and q[4:] and q[4] in UNDER_A_LID.get(name, ())):
            lost.append("%s at %s is %s and listed as a %s" % (name, q[:4], "drawn nowhere" if not s else "in a room" if max(s) < SKY else "outside", "room's light" if i >= ours else "window"))
if lost:
    print("PAINTED WINDOWS: FAIL, nothing written: lights in the wrong list: %s" % "; ".join(lost))
    raise SystemExit(1)
for name, m in data["models"].items():
    if "lit" in m:
        n += 1
        w, h = m["lit"]["image"]
        wrong = [q for q in m["lit"]["windows"] + [q for room in m["lit"].get("rooms", []) for q in room] if len(q) not in (4, 5) or not all(isinstance(v, int) for v in q) or not (0 <= q[0] < q[2] <= w and 0 <= q[1] < q[3] <= h)]
        if wrong:
            refused.append("%s (no place in a %dx%d picture: %s)" % (name, w, h, wrong[0]))
        elif any(2 * (q[2] - q[0]) * (q[3] - q[1]) >= w * h for q in m["lit"]["windows"]):
            refused.append("%s (a window as big as half its picture or more: the whole wall would light as one)" % name)
        elif len(m["lit"]["windows"]) and not all(1 <= (q[4] if len(q) > 4 else i + 1) <= 254 for i, q in enumerate(m["lit"]["windows"])):
            refused.append("%s (a window numbered outside 1 to 254: the game has no number for it, and it would stay dark)" % name)
        elif not fits(name, m["lit"]["image"]):
            refused.append("%s (measured on %dx%d, wears %s)" % (name, *m["lit"]["image"], " and ".join("%dx%d" % p for p in pictures(name)) or "nothing"))
data["models"] = {k: v for k, v in data["models"].items() if v}
placed, pictured = set(), set()
for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
    text = open(f, encoding="utf-8").read()
    placed |= {g for g in re.findall(r"models/(\w+_painted\w*)\.glb", text) if not any(d in g for d in DARK)}
    # Any other model a block places that wears a picture is painted too, whatever its name (Oxgate's east side, Iteration 964:
    # the bank, the church hall, the garden centre, the grocery, Post Street's shops, the filling station, its garage and the bar
    # are painted the same way and are not called `_painted`, so none was given a colour and each was a white box far off).
    pictured |= {g for g in re.findall(r"models/(\w+)\.glb", text) if "_painted" not in g and not g.endswith("_far") and pictures(g)}
dark = sorted(g for g in placed if "lit" not in data["models"].get(g, {}))
if refused or dark or not n:
    print("PAINTED WINDOWS: FAIL, nothing written: %d models found; pictures that are not the built ones: %s; placed in a block with no windows: %s" % (n, ", ".join(refused) or "none", ", ".join(dark) or "none"))
    raise SystemExit(1)
if "--check" in sys.argv:
    if "--break=stale" in sys.argv:
        next(v for v in was.values() if v)["windows"].pop()
    now = {k: m.get("lit") for k, m in data["models"].items()}
    stale = sorted(k for k in set(was) | set(now) if was.get(k) != json.loads(json.dumps(now.get(k))))
    print("PAINTED WINDOWS: %s" % ("PASS, %d models' lists are the ones made today" % n if not stale else "FAIL, painted.json is not what is made today: %s" % ", ".join(stale)))
    raise SystemExit(1 if stale else 0)
if "--lights-only" in sys.argv:
    for name, color in colors.items():
        data["models"].setdefault(name, {})["color"] = color
else:
    for f in sorted(set(glob.glob(os.path.join(ROOT, "mods", "base", "models", "*_painted*.glb")) + glob.glob(os.path.join(ROOT, "mods", "base", "models", "oxgate_pylon_*.glb"))
                       + [os.path.join(ROOT, "mods", "base", "models", g + ".glb") for g in pictured])):
        name = os.path.basename(f)[:-4]
        if not name.endswith("_far"):                            # (what it looks like as a box in the far view and on the paper map)
            got = outside(name)
            if got and "--break=color" not in sys.argv:
                data["models"].setdefault(name, {})["color"] = got
    white = sorted(g for g in placed | pictured if "color" not in data["models"].get(g, {}))
    if white:
        print("PAINTED WINDOWS: FAIL, nothing written: placed in a block, and white from far off (no color could be worked out): %s" % ", ".join(white))
        raise SystemExit(1)
rows = lambda v: json.dumps(v, ensure_ascii=False)
o = ["{", '  "_doc": %s,' % rows(data["_doc"]), '  "far": %s,' % rows(data["far"]), '  "models": {']
o += [",\n".join('    "%s": %s' % (k, rows(v)) for k, v in sorted(data["models"].items())), "  }", "}"]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print("PAINTED WINDOWS: PASS, %d models, and all %d placed in blocks" % (n, len(placed)))
other = [g for g in other if g in placed]
if other:
    print("  placed, and lit by their painters' own lists because the picture made today is not the built one: %s" % ", ".join(other))
if old:
    print("  painted again since art/painted_windows.py was run, so lit by their painters' own lists (near and far may light different windows): %s" % ", ".join(old))
