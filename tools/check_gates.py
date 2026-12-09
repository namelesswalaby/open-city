#!/usr/bin/env python3
"""A gate tells you why (item 303, part 1): nobody turns you back without a word.

Fails when:
  - a block scene (mods/*/blocks/*.tscn) has a barrier or a gatehouse (a node named Barrier... or
    Gatehouse...) and no gate in mods/*/gates/*.json names that block: a place closed with nobody to
    say why;
  - a gate has no "why" or no "changes" (what would let you through), names a node ("at") its block's
    scene does not have, or gives "hours" without "in_hours";
  - a staff-only line (mods/*/lines/*.json, "staff_only") has guards whose warning ("words.warned")
    does not say what would let you through (a pass), or no word for a refusal ("words.refused").

  python3 tools/check_gates.py            ends with GATES_PY: PASS or GATES_PY: FAIL (n)
  python3 tools/check_gates.py --break    drops one gate's "why" (must FAIL)
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOSES = re.compile(r'\[node name="((?:Barrier|Gatehouse)[^"]*)"(?: [^\]]*parent="([^"]*)")?')
NODE = re.compile(r'\[node name="([^"]*)"(?:[^\]]*parent="([^"]*)")?')


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def node_paths(tscn):
    out = set()
    with open(tscn, encoding="utf-8") as f:
        for m in NODE.finditer(f.read()):
            name, parent = m.group(1), m.group(2)
            if parent is None:
                continue          # the scene's root
            out.add(name if parent == "." else parent + "/" + name)
    return out


def main():
    bad = []
    gates = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "mods/*/gates/*.json"))):
        gates.update(load(p).get("gates", {}))
    if "--break" in sys.argv and gates:
        first = sorted(gates)[0]
        gates[first] = dict(gates[first], why="")
    named = {}
    for key, g in gates.items():
        block = str(g.get("block", ""))
        named[block.split(":")[-1]] = key
        for need in ("why", "changes", "guard", "at"):
            if not str(g.get(need, "")).strip():
                bad.append("gate %s has no %s" % (key, need))
        if "hours" in g and not str(g.get("in_hours", "")).strip():
            bad.append("gate %s gives hours and no in_hours" % key)
        scenes = glob.glob(os.path.join(ROOT, "mods/*/blocks/%s.tscn" % block.split(":")[-1]))
        if not scenes:
            bad.append("gate %s: no block scene %s" % (key, block))
        elif str(g.get("at", "")) not in node_paths(scenes[0]):
            bad.append("gate %s: %s has no node %s" % (key, block, g.get("at")))
        guard = str(g.get("guard", "")).split(":")[-1]
        if guard and not glob.glob(os.path.join(ROOT, "mods/*/npcs/%s.json" % guard)):
            bad.append("gate %s: no kind %s in npcs/" % (key, g.get("guard")))
    closing = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "mods/*/blocks/*.tscn"))):
        with open(p, encoding="utf-8") as f:
            found = CLOSES.findall(f.read())
        if not found:
            continue
        closing += 1
        name = os.path.splitext(os.path.basename(p))[0]
        if name not in named:
            bad.append("%s has a %s and no gate in gates/ says why it is closed" % (os.path.relpath(p, ROOT), found[0][0]))
    lines = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "mods/*/lines/*.json"))):
        so = load(p).get("staff_only")
        if not isinstance(so, dict):
            continue
        lines += 1
        words = so.get("words", {})
        if "pass" not in str(words.get("warned", "")).lower():
            bad.append("%s: the guards' warning does not say a pass lets you through" % os.path.relpath(p, ROOT))
        if not str(words.get("refused", "")).strip():
            bad.append("%s: no words for a refusal" % os.path.relpath(p, ROOT))
    for b in bad:
        print("GATES_PY: %s" % b)
    print("GATES_PY: %d gates, %d blocks with a barrier or a gatehouse, %d staff-only lines" % (len(gates), closing, lines))
    print("GATES_PY: %s" % ("FAIL (%d)" % len(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
