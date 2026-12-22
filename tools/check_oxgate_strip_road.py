#!/usr/bin/env python3
"""Oxgate's highway from Elm Street to Court Street, as the map holds it (docs/towns/oxgate_slice.md, piece A).

    python tools/check_oxgate_strip_road.py [--break=gap|narrow|raised|dark|low|sign|name]

Reads mods/base/maps/region.json, mods/base/ways/ways_look.json and the pads' block scenes; changes nothing. The road
must be the one item 787 proved (tools/highway_strip_look.gd), joined to the country road at both ends, at one height
with nothing carried on a deck, with signals at Main Street on mast arms, and no building or sign of the strip's pads
on its verge or walk. Each --break= spoils one of these in memory and must FAIL.
Ends with OXGATE_STRIP_ROAD: PASS or FAIL. It cannot say how the road looks or drives: that takes the game.
"""
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
X, ELM, MAIN, COURT = -6450.0, 7750.0, 7950.0, 8050.0
LANES, LANE, TURN = 4, 3.5, 4.3
OUTER = 14.05                       # the middle line to the walk's back (item 787)
SIGN_HALF = 3.0                     # a pylon's half width, measured generously (tools/oxgate_pylons: under 6 m wide)
FRONT_CLEAR = 4.0                   # an outparcel's front at least this far behind its own origin's half depth and the walk
CELL = 100.0


def load(*p):
    return json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))


def nodes(name):
    """The building nodes of a block scene: (name, x, z)."""
    text = open(os.path.join(ROOT, "mods", "base", "blocks", name + ".tscn"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r'\[node name="([^"]+)" parent="Buildings"[^\]]*\]\s*\ntransform = Transform3D\(([^)]*)\)', text):
        v = [float(q) for q in m[2].split(",")]
        out.append((m[1], v[9], v[11]))
    return out


def main():
    brk = ([a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")] or [None])[0]
    m, looks = load("mods", "base", "maps", "region.json"), load("mods", "base", "ways", "ways_look.json")
    ways = {w["name"]: w for w in m["ways"]}
    lights = m["traffic_lights"]
    fails = []

    def check(what, ok, detail=""):
        print("%s  %s%s" % ("ok  " if ok else "FAIL", what, ": " + detail if detail else ""))
        if not ok:
            fails.append(what)

    strip, north, south = ways.get("oxgate_strip"), ways.get("col_-4_2"), ways.get("col_-4_2_south")
    if brk == "name":
        strip = None
    if not (strip and north and south):
        check("the strip and the road each side of it are on the map", False)
        print("OXGATE_STRIP_ROAD: FAIL")
        return 1
    if brk == "gap":
        south["run"] = south["run"][1:]
    if brk == "narrow":
        strip["lanes"] = 2
    if brk == "raised":
        looks[strip["kind"]]["median_color"] = "#888888"
    if brk == "dark":
        lights["also"] = []
    if brk == "low":
        strip["run"][1].append(12.0)
    run = strip["run"]
    check("it runs from Elm Street to Court Street", run[0][:2] == [X, ELM] and run[-1][:2] == [X, COURT], "%s to %s" % (run[0], run[-1]))
    check("the country road meets it at each end, with no gap", north["run"][-1] == run[0] and south["run"][0] == run[-1])
    check("nothing else lies on the same stretch", not [n for n, w in ways.items() if n != "oxgate_strip" and
          sum(1 for p in w["run"] if abs(p[0] - X) < 1 and ELM < p[1] < COURT) > 1])
    look = looks.get(strip["kind"], {})
    half = (strip["lanes"] * LANE + strip.get("median", 0.0)) / 2
    outer = half + look.get("shoulder", 0) + look.get("kerb", {}).get("width", 0) + look.get("kerb", {}).get("pavement", 0)
    check("four lanes and a 4.3 m turning lane, %.2f m from the middle to the walk's back" % OUTER,
          strip["lanes"] == LANES and strip.get("median") == TURN and abs(outer - OUTER) < 0.01, "%.2f m" % outer)
    check("the turning lane is paint, not a raised median", "median_color" not in look)
    check("it lies on the land all the way", all(len(p) == 2 for p in run))
    corner = [round(X / CELL + 0.5), round(MAIN / CELL + 0.5)]
    crossing = [n for n, w in ways.items() if any(p[:2] == [X, MAIN] for p in w["run"])]
    check("signals at Main Street, where the two roads cross", corner in lights.get("also", []) and len(crossing) == 2, ", ".join(crossing))
    mast = [k for k in lights["masts"] if strip["kind"] in k["kinds"] and half * 2 >= k.get("min_width", 0)]
    check("on mast arms over the lanes", bool(mast) and "mast" in mast[0]["model"])

    # The strip's own pads: which blocks stand on it is read from the map.
    seen, near = 0, []
    for c in m["cells"]:
        i, j = c["at"]
        if abs(abs(i * CELL - X) - CELL / 2) > 1 or not ELM < j * CELL < COURT:
            continue
        for name, x, z in nodes(c["block"].split(":")[1]):
            seen += 1
            if brk == "sign" and name == "Sign":
                x *= 1.35
            off = abs(i * CELL + x - X)
            if off - SIGN_HALF < OUTER + (0 if name.startswith("Sign") else FRONT_CLEAR):
                near.append("%s %s, %.1f m from the middle" % (c["block"], name, off))
    check("no building or sign of its pads on the verge or the walk", seen > 0 and not near, "; ".join(near) or "%d things looked at" % seen)
    print("OXGATE_STRIP_ROAD: %s" % ("FAIL (%d)" % len(fails) if fails else "PASS"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
