"""Puts the painted buildings' windows, as their own painter found them, in mods/base/painted.json.

    python tools/make_painted_json.py [FOLDER]      a folder of what art/painted_windows.py wrote, one .json a script
                                                    (a model it has nothing for takes the list its painter wrote, art/data/<name>_lit.json)
    python tools/make_painted_json.py --add         no folder: what art/painted_windows.py measured stays while it fits the picture, and every other list a painter wrote is put in

Every painted model a block scene places must be there, or it fails: a building nobody listed would be dark all night. A model whose built picture is not the one its painter makes today is left out, and named: its lights would land on
the bricks; so is one whose list was measured on a picture of another size. What the file already says of a model besides its windows (how far off its far version starts) is kept.
Each also gets its picture's average colour, which its building's plain box wears far off: the paint's own colour is white (a picture lies on it).
"""
import glob
import json
import os
import re
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "painted.json")
SHARE, LAMP, POWER = 0.6, "#ffd08a", 1.4                    # how many windows are lit on a full night, by what, how bright
DARK = ("alley_garage", "vacant", "kit_shed_", "kit_garage_", "kit_bay_row", "derelict", "kit_house_frame", "kit_country_church", "oxgate_motors")    # no windows is no fault: nobody is in a shop to let, a shed, a garage, an empty house or the church at night; bays are paint on the ground, a house frame has no glass, Motors is only the trim on the car dealer
ADD = "--add" in sys.argv
FOLDER = [a for a in sys.argv[1:] if a != "--add"]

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


def mean_colour(name):
    """The average colour of a model's picture, "#rrggbb": what its building's plain box wears far off (core/block_scene.gd). The far copy's
    picture, which is the same one made small, where there is one."""
    f = next((f for f in (os.path.join(ROOT, "mods", "base", "models", name + e + ".glb") for e in ("_far", "")) if os.path.isfile(f)), None)
    b = open(f, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    if not j.get("images"):
        return ""
    v = j["bufferViews"][j["images"][0]["bufferView"]]
    png = b[28 + n + v.get("byteOffset", 0):][:v["byteLength"]]
    at, z, palette = 8, b"", b""
    while at < len(png):
        size, kind = struct.unpack(">I4s", png[at:at + 8])
        body, at = png[at + 8:at + 8 + size], at + size + 12
        if kind == b"IHDR":
            wide, tall, bits, form = struct.unpack(">IIBB", body[:10])
        palette = body if kind == b"PLTE" else palette
        z += body if kind == b"IDAT" else b""
    parts = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[form]
    raw, long_, step = zlib.decompress(z), (wide * parts * bits + 7) // 8, max(1, parts * bits // 8)
    total, count, last = [0, 0, 0], 0, bytearray(long_)
    for y in range(tall):
        how, row = raw[y * (long_ + 1)], bytearray(raw[y * (long_ + 1) + 1:(y + 1) * (long_ + 1)])
        for i in range(long_) if how else ():
            a, up, c = row[i - step] if i >= step else 0, last[i], last[i - step] if i >= step else 0
            if how == 4:
                pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c)
                a = a if pa <= pb and pa <= pc else up if pb <= pc else c
            row[i] = (row[i] + {1: a, 2: up, 3: (a + up) // 2, 4: a}[how]) & 255
        last = row
        if y % 2:                                            # (every other row is enough)
            continue
        if form == 3:
            for i in range(0, wide, 2):
                k = row[i * bits // 8] >> (8 - bits - i * bits % 8) & ((1 << bits) - 1)
                for c in range(3):
                    total[c] += palette[k * 3 + c]
                count += 1
        elif bits == 8:
            for i in range(0, wide, 2):
                for c in range(3):
                    total[c] += row[i * parts + (c if parts > 2 else 0)]
                count += 1
    return "#%02x%02x%02x" % tuple(round(t / count) for t in total) if count else ""


def fits(name, size):
    """The list's picture is the model's, whole or saved some whole number of times smaller."""
    return any(size[0] % w == 0 and size[0] // w == size[1] / h for w, h in pictures(name))


data = json.load(open(OUT, encoding="utf-8"))
have = lambda name: data["models"].get(name, {}).get("lit", {})
for m in [] if ADD else data["models"].values():                           # (nothing is kept from the last time: a list nobody made again is an old one)
    m.pop("lit", None)
refused, other, n = [], [], 0
for f in sorted(glob.glob(os.path.join(ROOT, "art", "data", "*_lit.json"))):
    for name, got in json.load(open(f, encoding="utf-8"))["models"].items():
        if got["lit"]["windows"] and "vacant" not in name and not (ADD and "step" in have(name) and fits(name, have(name)["image"])):
            data["models"].setdefault(name, {})["lit"] = {**got["lit"], "share": SHARE, "lamp": LAMP, "power": POWER}
for f in sorted(glob.glob(os.path.join(FOLDER[0], "*.json"))) if FOLDER else []:
    if ".json." in os.path.basename(f):                     # (what the painter wrote of its own while it ran)
        continue
    for name, got in json.load(open(f)).items():
        if not got["same"]:
            other.append(name)                               # (its painter's own list, if there is one, was written with the picture)
            continue
        if not got["windows"] or "vacant" in name:           # (a shop to let is dark)
            continue
        data["models"].setdefault(name, {})["lit"] = {"image": got["image"], "step": 1 if name.endswith("_far") else 2, "share": SHARE, "lamp": LAMP, "power": POWER,
                                                      "windows": got["windows"]}
for name, m in data["models"].items():
    if "lit" in m:
        n += 1
        if not fits(name, m["lit"]["image"]):
            refused.append("%s (measured on %dx%d, wears %s)" % (name, *m["lit"]["image"], " and ".join("%dx%d" % p for p in pictures(name)) or "nothing"))
for f in glob.glob(os.path.join(ROOT, "mods", "base", "models", "*_painted*.glb")):
    g = os.path.basename(f)[:-4]
    if not g.endswith("_far"):
        data["models"].setdefault(g, {})["color"] = mean_colour(g)
data["models"] = {k: v for k, v in data["models"].items() if v}
placed = set()
for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
    placed |= {g for g in re.findall(r"models/(\w+_painted\w*)\.glb", open(f, encoding="utf-8").read()) if not any(d in g for d in DARK)}
dark = sorted(g for g in placed if "lit" not in data["models"].get(g, {}))
white = sorted(g for g in placed if not data["models"].get(g, {}).get("color"))
if refused or dark or white or not n:
    print("PAINTED WINDOWS: FAIL, nothing written: %d models found; pictures that are not the built ones: %s; placed in a block with no windows: %s; with no colour for far off: %s" % (n, ", ".join(refused) or "none", ", ".join(dark) or "none", ", ".join(white) or "none"))
    raise SystemExit(1)
rows = lambda v: json.dumps(v, ensure_ascii=False)
o = ["{", '  "_doc": %s,' % rows(data["_doc"]), '  "far": %s,' % rows(data["far"]), '  "models": {']
o += [",\n".join('    "%s": %s' % (k, rows(v)) for k, v in sorted(data["models"].items())), "  }", "}"]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print("PAINTED WINDOWS: PASS, %d models, and all %d placed in blocks" % (n, len(placed)))
other = [g for g in other if g in placed]
if other:
    print("  placed, and lit by their painters' own lists because the picture made today is not the built one: %s" % ", ".join(other))
