"""Check: water held in a block scene looks like the map's own water (Windows P76, the far view
from five high places). From the mill's hill the pool behind the dam was an olive-grey sheet with
straight edges set into the river's blue: a colour jump at the block's edge. Every MeshInstance3D
with metadata/water_level in mods/base (core/held_water.gd) must be drawn in the colour, roughness
and metal the city gives the map's water (core/city.gd: water_color, default #2a5f7acc, rough 0.08,
metal 0.2), for every map in mods/base/maps that the base game ships.

    python tools/check_held_water_look.py [--break]

--break checks against an olive water colour instead, so every sheet must FAIL.
Ends HELDWATERLOOK: PASS or FAIL.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = "#2a5f7acc"
ROUGH, METAL = 0.08, 0.2
TOL = 0.02


def hex_rgba(h):
    h = h.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255.0 for i in range(0, len(h), 2)]
    return v + [1.0] * (4 - len(v))


def resources(text):
    """id -> {key: value} for each [sub_resource] block."""
    out = {}
    for m in re.finditer(r'\[sub_resource type="(\w+)" id="([^"]+)"\]\n(.*?)(?=\n\[|\Z)', text, re.S):
        props = dict(re.findall(r'^(\w+) = (.+)$', m.group(3), re.M))
        props["_type"] = m.group(1)
        out[m.group(2)] = props
    return out


def sheets(text):
    """[(node name, its props)] for each node with metadata/water_level."""
    out = []
    for m in re.finditer(r'\[node name="([^"]+)"[^\]]*\]\n(.*?)(?=\n\[|\Z)', text, re.S):
        props = dict(re.findall(r'^([\w/]+) = (.+)$', m.group(2), re.M))
        if "metadata/water_level" in props:
            out.append((m.group(1), props))
    return out


def sub_id(v):
    m = re.match(r'SubResource\("([^"]+)"\)', v or "")
    return m.group(1) if m else None


def main():
    broken = "--break" in sys.argv
    colours = set()
    for p in glob.glob(os.path.join(ROOT, "mods", "base", "maps", "*.json")):
        colours.add(str(json.load(open(p, encoding="utf-8")).get("water_color", DEFAULT)))
    if broken:
        colours = {"#4d5742d9"}
    if len(colours) != 1:
        print("HELDWATERLOOK: the base maps' water colours differ (%s): a set cannot match them all" % sorted(colours))
        print("HELDWATERLOOK: FAIL")
        return 1
    want = hex_rgba(colours.pop())
    failed = 0
    count = 0
    files = glob.glob(os.path.join(ROOT, "mods", "base", "**", "*.tscn"), recursive=True)
    for f in sorted(files):
        text = open(f, encoding="utf-8").read()
        if "metadata/water_level" not in text:
            continue
        res = resources(text)
        rel = os.path.relpath(f, ROOT).replace("\\", "/")
        for name, props in sheets(text):
            count += 1
            mat_id = sub_id(props.get("material_override")) or sub_id(props.get("surface_material_override/0"))
            if mat_id is None:
                mat_id = sub_id(res.get(sub_id(props.get("mesh")), {}).get("material"))
            mat = res.get(mat_id)
            if mat is None or mat["_type"] != "StandardMaterial3D":
                print("  FAIL %s %s: no StandardMaterial3D found for the sheet" % (rel, name))
                failed += 1
                continue
            c = [float(x) for x in re.findall(r"[-\d.e]+", mat.get("albedo_color", "Color(1, 1, 1, 1)"))]
            rough = float(mat.get("roughness", 1.0))
            metal = float(mat.get("metallic", 0.0))
            worst = max(abs(a - b) for a, b in zip(c, want))
            ok = worst <= TOL and abs(rough - ROUGH) <= TOL and abs(metal - METAL) <= TOL
            print("  %s %s %s: colour %s (off by %.3f), rough %.2f, metal %.2f" % (
                "ok  " if ok else "FAIL", rel, name, ", ".join("%.3f" % x for x in c), worst, rough, metal))
            failed += 0 if ok else 1
    if count == 0:
        print("HELDWATERLOOK: no held water found (the check reads nothing)")
        failed += 1
    print("HELDWATERLOOK: %s (%d sheets, %d wrong)" % ("PASS" if failed == 0 else "FAIL", count, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
