"""Oxgate's library, Market Road and the shops round them: six squares, Water Street to Third, Depot to Cherry.

What stands where is the signed drawing's (tools/plan_oxgate_downtown.py), with one change agreed with the Design chat on
2026-12-22: Market Road was drawn across five streets between their corners, and the game joins roads at a corner only. It
runs at 45 degrees instead, through three corners (ROAD).

    python tools/make_oxgate_market.py          writes the squares and their checks: OXGATE_MARKET: PASS or FAIL
    --break=corner | bend | cell | mouth        made faults: each must FAIL, and nothing is written

New squares, or a change of ROAD: tools/make_region.py first, then this.

A square is 100 m, its own metres run x east and z south from its middle; its lots end 39 m out, its kerbs are 43 m out.
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

_spec = importlib.util.spec_from_file_location("oxgate_market_hand", os.path.join(HERE, "make_oxgate_downtown.py"))
D = importlib.util.module_from_spec(_spec)                  # a copy of that tool, holding these squares in place of its own
_spec.loader.exec_module(D)
M, P = D.M, D.oxgate_painted
BREAK, LOT, KERB = D.BREAK, D.LOT, D.KERB

OWN, NAME = "oxgate_market_", "OXGATE_MARKET"
SQUARES = {OWN + "%d_%d" % (-i, j): (i, j) for i, j in ((-80, 77), (-79, 77), (-78, 77), (-80, 78), (-79, 78), (-78, 78))}
SLANTED = ((-79, 78), (-78, 77))                            # Market Road runs across these from corner to corner (and across Main's own, (-80, 79))
D.SQUARES = SQUARES
D.STREETS_X[-78] = ("Second", "Third")

# ---- Market Road: the map's farm_town_link, from where the drawing's line is left to Water and Main ----
LEAVES = [-7675.0, 7500.0]                                  # everything before this place is somebody else's (the north side bends the road's other end)
ROAD = [[-7712.5, 7575.0], [-7750.0, 7650.0], [-7850.0, 7750.0], [-7950.0, 7850.0], [-8050.0, 7950.0]]
# (No place between the corners: a country road stands a marker post each side at every place and every 50 m from it, and one
# at the middle of Main's square stood in the mouth of its alley.)
POSTS, POST_EVERY = 5.3, 50.0                               # metres from the road's middle, and along it (mods/base/ways/ways_look.json, base:marker_post)
CORNERS = {(-7750.0, 7650.0): "Depot and Third", (-7850.0, 7750.0): "Elm and Second", (-7950.0, 7850.0): "Cherry and First"}
BEND_MOST = 20.0                                            # degrees at one place of a road (tools/check_ways.py)


def road(ways):
    """Puts Market Road on its three corners (tools/make_region.py)."""
    run = next(w["run"] for w in ways if w["name"] == "farm_town_link")
    run[[list(p[:2]) for p in run].index(LEAVES) + 1:] = [list(p) for p in ROAD]


def marker_posts(run):
    """Where the game stands its marker posts along a run in these squares: each side at every place, and every 50 m on from it."""
    out = []
    for (ax, az), (bx, bz) in zip(run, run[1:]):
        long = math.dist((ax, az), (bx, bz))
        ux, uz = (bx - ax) / long, (bz - az) / long
        for k in range(int(long // POST_EVERY) + 1):
            x, z = ax + ux * POST_EVERY * k, az + uz * POST_EVERY * k
            out += [(x - uz * s * POSTS, z + ux * s * POSTS) for s in (-1, 1)]
    return out


def cells():
    """The map's cells for these squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, at in sorted(SQUARES.items())]


def square(nm):
    return D.new()


def write(nm, q):
    """The scene, by tools/make_oxgate_downtown.py's hand, and this piece's own additions."""
    cost = D.write(nm, q)
    path = os.path.join(D.OUT, nm + ".tscn")
    text = open(path, encoding="utf-8").read()
    text = text.replace("tools/make_oxgate_downtown.py: do not edit", "tools/make_oxgate_market.py: do not edit")
    assert text.count('"street_mix": false}') == 1
    text = text.replace('"street_mix": false}', '"street_mix": false, "paint_reach": 50%s}' % (', "ways_through": true' if SQUARES[nm] in SLANTED else ""))
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    return cost


def check():
    bad, made = [], []

    def ok(name, good, note):
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    print("the map")
    on_map = {(str(c["block"])[5:], tuple(c["at"])) for c in region["cells"] if str(c.get("block", "")).startswith("base:" + OWN)}
    ours = set(SQUARES.items()) - ({(OWN + "79_78", (-79, 78))} if BREAK == "cell" else set())
    ok("these squares and the map's are the same", on_map == ours, "%d" % len(ours) if on_map == ours else "%s: run tools/make_region.py" % sorted(n for n, _ in on_map ^ ours))
    wide = [c["at"] for c in region["cells"] if isinstance(c, dict) and "at" in c and tuple(c["at"]) in SQUARES.values() and str(c.get("block"))[5:] not in SQUARES]
    ok("nobody else's block on one of them", not wide, "%s" % (wide or "none"))
    run = [list(p) for p in next(w["run"] for w in region["ways"] if w["name"] == "farm_town_link")]
    if BREAK == "corner":
        run[-3] = [-7862.5, 7737.5]                         # Elm and Second missed by 18 m
    if BREAK == "bend":
        run[-5] = [-7737.5, 7575.0]
    missed = []                                             # where the road crosses the middle of a street, and is not at a corner
    for (ax, az), (bx, bz) in zip([p[:2] for p in run], [p[:2] for p in run][1:]):
        if min(az, bz) < 7550.0:
            continue
        for lines, a, b, c, d in (((-7750, -7850, -7950, -8050), ax, bx, az, bz), ((7650, 7750, 7850, 7950), az, bz, ax, bx)):
            for v in lines:
                if min(a, b) <= v <= max(a, b) and a != b:
                    o = c + (d - c) * (v - a) / (b - a)
                    if abs((o - 50) / 100 - round((o - 50) / 100)) > .001:
                        missed.append((v, round(o, 1)))
    ok("Market Road meets a street only at a corner", not missed and all(list(c) in [p[:2] for p in run] for c in CORNERS), "%s" % ", ".join(CORNERS.values()) if not missed else "it crosses at %s" % missed[:4])
    way = [math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) for a, b in zip(run, run[1:])]
    bend = max(abs(b - a) for a, b in zip(way, way[1:]))
    ok("no bend sharper than %.0f degrees" % BEND_MOST, bend <= BEND_MOST, "%.1f at most" % bend)
    alley = next((-8000 + p[1], 7900 + p[2], -8000 + p[3], 7900 + p[4]) for p in M.square("oxgate_main_15n")["paint"] if p[0] == "Alley")
    posts = marker_posts([p[:2] for p in run] if BREAK != "mouth" else [[-7950.0, 7850.0], [-8000.0, 7900.0], [-8050.0, 7950.0]])
    stood = [(round(x, 1), round(z, 1)) for x, z in posts if alley[0] - .5 < x < alley[2] + .5 and alley[1] - .3 < z < alley[3] + .3]
    ok("no marker post in the mouth of an alley", not stood, "%d posts along the road" % len(posts) if not stood else "at %s" % stood)
    listed = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]
    lost = [n for n in ["oxgate_main_15n"] + [n for n, at in SQUARES.items() if at in SLANTED] if "base:" + n not in listed]
    ok("the squares it crosses are listed for it", not lost, "tools/map_sections.json, carry_ways" if not lost else "not in carry_ways: %s" % lost)
    for nm in SQUARES:
        made.append((nm, square(nm)))
    if not bad and not BREAK:
        for nm, q in made:
            write(nm, q)
    print("%s: %s" % (NAME, "PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
