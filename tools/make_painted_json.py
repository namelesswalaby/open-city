"""Puts the painted buildings' windows, as their own painter found them, in mods/base/painted.json.

    python tools/make_painted_json.py               reads art/data/windows/, what art/painted_windows.py wrote, one .json a script
                                                    (a model it has nothing for takes the list its painter wrote, art/data/<name>_lit.json)

Every painted model a block scene places must be there, or it fails: a building nobody listed would be dark all night. A model whose built picture is not the one its painter makes today is left out, and named: its lights would land on
the bricks; so is one whose list was measured on a picture of another size. What the file already says of a model besides its windows (how far off its far version starts) is kept.
"""
import glob
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "painted.json")
ROOM = 255                                                  # (art/painted_windows.py)
SHARE, LAMP, POWER = 0.6, "#ffd08a", 1.4                    # how many windows are lit on a full night, by what, how bright

def step(name):
    """How much coarser than the picture the game's list of windows is: a far picture's windows are a few pixels wide."""
    return 1 if name.endswith("_far") else 2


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


data = json.load(open(OUT, encoding="utf-8"))
for m in data["models"].values():                           # (nothing is kept from the last time: a list nobody made again is an old one)
    m.pop("lit", None)
refused, other, old, n = [], [], [], 0
for f in sorted(glob.glob(os.path.join(ROOT, "art", "data", "*_lit.json"))):
    for name, got in json.load(open(f, encoding="utf-8"))["models"].items():
        if got["lit"]["windows"] and "vacant" not in name:
            lit = got["lit"]                                 # (a shop's own walls, "rooms", go last under the number that is always lit)
            data["models"].setdefault(name, {})["lit"] = {"image": lit["image"], "step": step(name), "share": SHARE, "lamp": LAMP, "power": POWER,
                                                          "windows": lit["windows"] + [list(q[:4]) + [ROOM] for room in lit.get("rooms", []) for q in room]}
for f in sorted(glob.glob(os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "art", "data", "windows"), "*.json"))):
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
        data["models"].setdefault(name, {})["lit"] = {"image": got["image"], "step": step(name), "share": SHARE, "lamp": LAMP, "power": POWER,
                                                      "windows": got["windows"]}
for name, m in data["models"].items():
    if "lit" in m:
        n += 1
        w, h = m["lit"]["image"]
        wrong = [q for q in m["lit"]["windows"] if len(q) not in (4, 5) or not all(isinstance(v, int) for v in q) or not (0 <= q[0] < q[2] <= w and 0 <= q[1] < q[3] <= h)]
        if wrong:
            refused.append("%s (no place in a %dx%d picture: %s)" % (name, w, h, wrong[0]))
        elif not fits(name, m["lit"]["image"]):
            refused.append("%s (measured on %dx%d, wears %s)" % (name, *m["lit"]["image"], " and ".join("%dx%d" % p for p in pictures(name)) or "nothing"))
data["models"] = {k: v for k, v in data["models"].items() if v}
placed = set()
for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
    placed |= {g for g in re.findall(r"models/(\w+_painted\w*)\.glb", open(f, encoding="utf-8").read()) if not re.search("vacant|shed", g)}   # (to let, or nobody in)
dark = sorted(g for g in placed if "lit" not in data["models"].get(g, {}))
if refused or dark or not n:
    print("PAINTED WINDOWS: FAIL, nothing written: %d models found; pictures that are not the built ones: %s; placed in a block with no windows: %s" % (n, ", ".join(refused) or "none", ", ".join(dark) or "none"))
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
