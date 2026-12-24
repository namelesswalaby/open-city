#!/usr/bin/env python3
"""Each painted back yard is solid where its plain one is: the same collision triangles, so that nobody walks through a
painted table or pool that would have stopped them on the plain yard.

Reads the models straight from their .glb: no game, no Blender.

    python3 tools/check_painted_yards.py               ends PAINTED_YARDS: PASS or FAIL
    python3 tools/check_painted_yards.py --break=KIND  a made fault, must FAIL: bare (the first painted yard loses its
                                                       solid), moved (its solid stands 0.1 m to one side), gone (one
                                                       painted yard is not looked for on disk)
"""
import os
import sys

from check_roof_solids import ROOT, triangles

MODELS = os.path.join(ROOT, "mods", "base", "models")
YARDS = ("a", "b", "c", "wide_a", "wide_b")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")


def solid(name):
    """The model's collision triangles, each with its corners in order, to the millimetre; None if it is not there."""
    path = os.path.join(MODELS, name + ".glb")
    if not os.path.exists(path):
        return None
    return sorted(tuple(sorted(tuple(round(v, 3) for v in p) for p in t)) for t in triangles(path)["solid"])


faults, looked = [], 0
for yard in YARDS:
    plain = solid("kit_backyard_" + yard)
    if not plain:
        faults.append("kit_backyard_%s: the plain yard has no solid to hold the painted ones to" % yard)
        continue
    for tail in ("_painted", "_painted_b"):
        name = "kit_backyard_%s%s" % (yard, tail)
        got = solid(name)
        if BREAK and looked == 0:
            if BREAK == "bare":
                got = []
            elif BREAK == "moved":
                got = [tuple((x + 0.1, y, z) for x, y, z in t) for t in got]
            elif BREAK == "gone":
                got = None
        looked += 1
        if got is None:
            faults.append("%s: no model" % name)
        elif got != plain:
            faults.append("%s: %d solid triangles, the plain yard has %d%s" % (name, len(got), len(plain), ", in other places" if len(got) == len(plain) else ""))
for f in faults:
    print("PAINTED_YARDS fault: " + f)
print("PAINTED_YARDS: %s (%d painted yards looked at, %d faults)" % ("FAIL" if faults else "PASS", looked, len(faults)))
sys.exit(1 if faults else 0)
