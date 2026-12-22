"""Puts the painted buildings' windows, as their own painter found them, in mods/base/painted.json.

    python tools/make_painted_json.py FOLDER        a folder of what art/painted_windows.py wrote, one .json a script

Every painted model a block scene places must be there, or it fails: a building nobody listed would be dark all night. A model whose built picture is not the one its painter makes today is left out, and named: its lights would land on
the bricks. What the file already says of a model besides its windows (how far off its far version starts) is kept.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "painted.json")
SHARE, LAMP, POWER = 0.6, "#ffd08a", 1.4                    # how many windows are lit on a full night, by what, how bright

data = json.load(open(OUT, encoding="utf-8"))
refused, n = [], 0
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    for name, got in json.load(open(f)).items():
        if not got["same"]:
            refused.append(name)
            continue
        if not got["windows"] or "vacant" in name:           # (a shop to let is dark)
            continue
        data["models"].setdefault(name, {})["lit"] = {"image": got["image"], "step": 1 if name.endswith("_far") else 2, "share": SHARE, "lamp": LAMP, "power": POWER,
                                                      "windows": got["windows"]}
        n += 1
placed = set()
for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
    placed |= {g for g in re.findall(r"models/(\w+_painted\w*)\.glb", open(f, encoding="utf-8").read()) if "vacant" not in g}
dark = sorted(g for g in placed if "lit" not in data["models"].get(g, {}))
if refused or dark or not n:
    print("PAINTED WINDOWS: FAIL, nothing written: %d models found; pictures that are not the built ones: %s; placed in a block with no windows: %s" % (n, ", ".join(refused) or "none", ", ".join(dark) or "none"))
    raise SystemExit(1)
rows = lambda v: json.dumps(v, ensure_ascii=False)
o = ["{", '  "_doc": %s,' % rows(data["_doc"]), '  "far": %s,' % rows(data["far"]), '  "models": {']
o += [",\n".join('    "%s": %s' % (k, rows(v)) for k, v in sorted(data["models"].items())), "  }", "}"]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print("PAINTED WINDOWS: PASS, %d models, and all %d placed in blocks" % (n, len(placed)))
