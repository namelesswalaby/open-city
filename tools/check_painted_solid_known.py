#!/usr/bin/env python3
"""The solid a painting may be without (art/data/painted_solid_known.json) lets through just that: the four painted alley
garages fit, and nothing more is let through. Reads the models' files: no game, no Blender.

    python3 tools/check_painted_solid_known.py               ends PAINTED_SOLID_KNOWN: PASS or FAIL
    python3 tools/check_painted_solid_known.py --break=KIND  a made fault, must FAIL: nolist (the file is read as empty), loose
                                                             (any number of triangles, anywhere), whole (the "whole" entries
                                                             are taken too)
"""
import json
import os
import sys
import tempfile

import oxgate_painted as o

BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
GARAGES = [(k, k + t) for k in ("kit_alley_garage_1", "kit_alley_garage_2") for t in ("_painted", "_painted_b")]
OWN_WALLS = [(k, k + "_painted") for k in ("oxgate_bowling_alley", "oxgate_grain_elevator")]
with open(o.KNOWN, encoding="utf-8") as f:
    ENTRIES = json.load(f)["entries"]
faults = []


def judged(kit, painted, entries, drop=0):
    """fits() with these entries, the painted model's solid being `drop` triangles short of what its file holds."""
    if BREAK == "nolist":
        entries = []
    elif BREAK == "loose":
        entries = [dict(e, box=[[-1e9] * 3, [1e9] * 3], missing=None) if "box" in e else e for e in entries]
    real, real_left, real_file = o.model(painted), o.left_out, o.KNOWN
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"entries": entries}, f)
    o.KNOWN = f.name
    if BREAK == "loose":
        o.left_out = lambda k, p, gone: any(e["plain"] == k and p in e["painted"] for e in entries if "box" in e)
    if BREAK == "whole":
        o.left_out = lambda k, p, gone: real_left(k, p, gone) or any(e["plain"] == k and p in e["painted"] for e in entries if e.get("whole"))
    if drop:
        both = sorted(real["solid"] & o.model(kit)["solid"])
        o._models[painted] = dict(real, solid=real["solid"] - set(both[:drop]))
    o._fits.clear()
    got = o.fits(kit, painted)
    o._models[painted], o.left_out, o.KNOWN = real, real_left, real_file
    o._fits.clear()
    os.unlink(f.name)
    return got


def want(yes, got, what):
    if got[0] != yes:
        faults.append("%s: %s" % (what, "fits, and must not" if got[0] else "refused: " + got[1]))


boxed = [e for e in ENTRIES if "box" in e]
for kit, painted in GARAGES:
    want(True, judged(kit, painted, ENTRIES), painted)
    want(False, judged(kit, painted, []), painted + " with the list taken out")
    want(False, judged(kit, painted, ENTRIES, drop=1), painted + " with one more solid triangle gone")
    want(False, judged(kit, painted, [dict(e, missing=e["missing"] - 1) for e in boxed]), painted + " with one fewer allowed")
    want(False, judged(kit, painted, [dict(e, box=[e["box"][0], [e["box"][0][i] + .1 for i in range(3)]]) for e in boxed]), painted + " with a box the triangles are not in")
for kit, painted in OWN_WALLS:
    if not any(e.get("whole") and e["plain"] == kit and painted in e["painted"] for e in ENTRIES):
        faults.append("%s: the file has no whole entry for it" % painted)
    got = judged(kit, painted, ENTRIES)
    want(False, got, painted + " (walls of its own)")
    if not got[0] and "of the old solid shape are gone" not in got[1]:               # (refused as before, for the triangles it lacks)
        faults.append("%s (walls of its own): the file let its missing triangles by, and it was refused for something else: %s" % (painted, got[1]))
for w in faults:
    print("PAINTED_SOLID_KNOWN fault: " + w)
print("PAINTED_SOLID_KNOWN: %s (%d garages and %d buildings with walls of their own, %d faults)" % ("FAIL" if faults else "PASS", len(GARAGES), len(OWN_WALLS), len(faults)))
sys.exit(1 if faults else 0)
