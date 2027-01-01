"""Checks the "ways" of a map file against the rules of NOW.md, "For the PC's map", and the
land and water under them. Reads only the file: nothing of tools/make_region.py.

Run:  python tools/check_ways.py [mods/base/maps/region.json]
Ends with "WAYS: PASS" or "WAYS: FAIL" (and exits 1).

      python tools/check_ways.py --join-demo | --break=join-none | --break=join-side | --break=join-way
A ramp's named join (item 707), shown on the map in memory: --join-demo cuts the first entrance
ramp that meets a motorway on its middle line back to the outer lane's edge and joins it there by
name, as a ramp built to the rules is (WAYS must PASS); each --break= does the same and spoils it,
no join, the wrong side, the place behind it, and WAYS must FAIL.

      python tools/check_ways.py --break=oxgate-street [--break=cells] | --break=claimed
The squares (item 838) are the grid's and the map's "cells" (Oxgate's and the other places
outside the city), each as its block. --break=oxgate-street lays a street across another between
corners in one of Oxgate's squares ("a way meets a street only at a corner" FAILs); with
--break=cells, the old reading (the grid only), it passes unseen. --break=claimed counts a way's
corner-to-corner stretch as a second road beside the street it is (J7 and "along" FAIL).
      python tools/check_ways.py --break=id-swap | id-lose | id-blank | id-extra | id-unknown | claimed-height
Item 838, run 2: the squares are compared one by one with the map read again from its file, and
every id must be an installed block (each id-* spoils that, the guard FAILs); a place over a
corner is the corner only within 0.05 m of its height (claimed-height drops that, its line FAILs).

      python tools/check_ways.py --growth [--break=G1|G2|G3|G4|G5|G6] [--layout=art/map/layout.json] [--map=mods/base/maps/region.json]
The city's story (DEVLOG, Windows 57, Part 8): the ring is the late road round a city that
grew first. Ends with its own verdict, "GROWTH: PASS" or "GROWTH: FAIL", so that WAYS stays
green while the map is remade a step at a time. Step 1 (Windows 65) judges the layout's new
ring line (`ring_line` in art/map/layout.json), because the map file does not have it yet;
when the ring is remade in region.json (step 5), these lines read the map and join WAYS.
Step 5 (Windows 158, item 244) added G4, which reads the map's ring (its heights against the
land) as well as the layout's stretches; the other lines still read the layout.
`--break=` spoils the one thing its line guards, in memory, to show that the line can fail.
"""
import json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import country_curves  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


G1_VARY = 0.15
CUT_FROM_END = 150.0        # G4: a trench's places this far from its ends are past its ramps (tools/make_region.py RING_CUT_RAMP)
DISTRICT_NEAR = 500.0       # G4: a district whose place is this near the ring is beside it
OPEN_DISTRICTS = {"race_oval"}  # G4: open land, not streets: Part 2 runs the ring on a bank straight along the oval's fence (rule 7's flat side)


def growth():
    """G1, G2, G3, G5 and G6 of Windows 57's Part 8, on the layout. Returns the exit code."""
    lpath = ([a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--layout=")]
             or [os.path.join(HERE, "..", "art", "map", "layout.json")])[0]
    lay = json.load(open(lpath, encoding="utf-8"))
    breaks = set(a.split("=", 1)[1].upper() for a in sys.argv[1:] if a.startswith("--break="))
    ring = lay["ring_line"]
    out, bad = [], []

    def check(what, ok, detail=""):
        out.append("%s  %s%s" % ("ok  " if ok else "FAIL", what, (": " + str(detail)) if detail != "" else ""))
        if not ok:
            bad.append(what)

    def seg_t(p, a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dz * dz
        t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n))
        return t, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t), math.sqrt(n)

    def to_run(p, run):
        return min(seg_t(p, a, b)[1] for a, b in zip(run, run[1:]))

    def along(p, run):
        best, at, s = 1e18, 0.0, 0.0
        for a, b in zip(run, run[1:]):
            t, d, n = seg_t(p, a, b)
            if d < best:
                best, at = d, s + n * t
            s += n
        return at

    def length(run):
        return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run, run[1:]))

    def cross(ra, rb):
        found = []
        for a0, a1 in zip(ra, ra[1:]):
            for b0, b1 in zip(rb, rb[1:]):
                d = (a1[0] - a0[0]) * (b1[1] - b0[1]) - (a1[1] - a0[1]) * (b1[0] - b0[0])
                if abs(d) < 1e-9:
                    continue
                t = ((b0[0] - a0[0]) * (b1[1] - b0[1]) - (b0[1] - a0[1]) * (b1[0] - b0[0])) / d
                u = ((b0[0] - a0[0]) * (a1[1] - a0[1]) - (b0[1] - a0[1]) * (a1[0] - a0[0])) / d
                if 0 <= t < 1 and 0 <= u < 1:
                    found.append([a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t])
        return found

    def resample(run, step):
        pts, s, total = [], 0.0, length(run)
        while s < total:
            acc = 0.0
            for a, b in zip(run, run[1:]):
                n = math.hypot(b[0] - a[0], b[1] - a[1])
                if acc + n >= s and n > 0:
                    t = (s - acc) / n
                    pts.append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t])
                    break
                acc += n
            s += step
        return pts

    # Every way in the layout, by name.
    ways = {"ring": lay["ring"], "ring_line": ring, "old_highway": lay["old_highway"], "boulevard": lay["boulevard"],
            "avenues": lay["circle"]}
    for k in ("motorways", "radials"):
        for w in lay[k]:
            ways[w["name"]] = w
    if "G1" in breaks:     # today's ring: an ellipse
        ring = dict(ring, run=lay["ring"]["run"])
    if "G2" in breaks:     # a motorway younger than the ring that meets it
        ways["east_west"] = dict(ways["east_west"], built=1975)
    if "G3" in breaks:     # two junctions taken away
        ring = dict(ring, junctions=ring["junctions"][:-2])
    if "G5" in breaks:     # the stub without its barrier
        ring = dict(ring, ramps=[dict(r, barrier=False) for r in ring["ramps"]])
    if "G6" in breaks:     # the lake road leaving 400 m from its bar
        ways["lake_road"] = dict(ways["lake_road"], run=[[ways["lake_road"]["run"][0][0] + 400.0, ways["lake_road"]["run"][0][1]]] + ways["lake_road"]["run"][1:])
    run = ring["run"]

    # G1: not a circle. Its distance from its own middle (the middle of its area) varies by
    # at least 0.15 of the mean, and somewhere it turns 25 degrees or more within 300 m.
    # Windows 57 asked 0.25, from 0.295 measured on a polygon of 24 sharp places; the line
    # drawn smooth through Part 2's places measures 0.179 this way, today's ellipse 0.036.
    # So 0.15: four times today's, and looser than asked (Windows 65 says so).
    pts = resample(run, 25.0)
    area = cx = cz = 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        k = a[0] * b[1] - b[0] * a[1]
        area += k
        cx += (a[0] + b[0]) * k
        cz += (a[1] + b[1]) * k
    cx, cz = cx / (3 * area), cz / (3 * area)
    ds = [math.hypot(p[0] - cx, p[1] - cz) for p in pts]
    vary = (max(ds) - min(ds)) / (sum(ds) / len(ds))
    heads = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(pts, pts[1:] + pts[:1])]
    turns = [math.degrees((h1 - h0 + math.pi) % (2 * math.pi) - math.pi) for h0, h1 in zip(heads, heads[1:] + heads[:1])]
    win = 12     # 12 steps of 25 m: 300 m
    most = max(abs(sum(turns[(i + j) % len(turns)] for j in range(win))) for i in range(len(turns)))
    check("G1 not a circle: the ring's distance from its middle varies by %.2f of the mean or more," % G1_VARY + " and it turns 25 degrees or more within 300 m somewhere",
          vary >= G1_VARY and most >= 25.0, "varies by %.3f, turns %.1f degrees within 300 m" % (vary, most))

    # G2: junctions on older roads. Every way has a built year; each ring junction's other
    # road is older than the ring.
    def year(w):
        b = w.get("built")
        b = b[0] if isinstance(b, list) and b else b
        return b if isinstance(b, int) else None
    unyeared = sorted(n for n, w in ways.items() if year(w) is None) + ([] if isinstance(lay.get("country_built"), int) else ["the country roads"])
    ry = year(ring)
    young = ["%s (%s)" % (j["road"], year(ways[j["road"]]) if j["road"] in ways else "no such way") for j in ring["junctions"]
             if j["road"] not in ways or year(ways[j["road"]]) is None or ry is None or year(ways[j["road"]]) >= ry]
    check("G2 junctions on older roads: every way has a built year, and every road the ring meets at a junction is older than it (%s)" % ry,
          not unyeared and not young, "; ".join(["no year: " + ", ".join(unyeared)] * bool(unyeared) + ["not older: " + ", ".join(young)] * bool(young)))

    # G3: junctions apart. Six to nine; no two closer than 1,200 m along the ring. Every road
    # that crosses the ring is a junction or is said to pass over or under it.
    # A crossing is a junction when the ring's list names that road within 50 m of it.
    total = length(run)
    passing = [c for c in ring.get("crossings", []) if c.get("how") in ("over", "under")]

    def listed(n, p, among):
        return any(j["road"] == n and math.hypot(j["at"][0] - p[0], j["at"][1] - p[1]) <= 50.0 for j in among)
    at, loose = [], []
    for n, w in ways.items():
        if n in ("ring", "ring_line") or "run" not in w:
            continue
        for p in cross(run, w["run"]):
            if listed(n, p, ring["junctions"]):
                at.append((along(p, run), n))
            elif not listed(n, p, passing):
                loose.append(n)
    at.sort()
    gaps = [((at[(i + 1) % len(at)][0] - at[i][0]) % total, at[i][1], at[(i + 1) % len(at)][1]) for i in range(len(at))] if len(at) > 1 else []
    near = min(gaps) if gaps else (0.0, "", "")
    check("G3 junctions apart: six to nine junctions, none within 1,200 m of the next along the ring, and no road crosses it unsaid",
          6 <= len(at) <= 9 and near[0] >= 1200.0 and not loose,
          "%d junctions, the nearest two %.0f m apart (%s, %s)%s" % (len(at), near[0], near[1], near[2], ("; crossing with no junction: " + ", ".join(sorted(set(loose)))) if loose else ""))

    # G5: one stub. Exactly one ramp off the ring ends in the air: on a deck (the ring's
    # viaduct where it leaves, every place of it 6 m up or more), with a barrier.
    airs = [r for r in ring.get("ramps", []) if r.get("ends") == "air"]
    why = []
    if len(airs) != 1:
        why.append("%d ramps end in the air" % len(airs))
    for r in airs:
        p0 = r["run"][0]
        s = along(p0, run)
        on = [st["level"] for st in ring.get("stretches", []) if st["from"] <= s <= st["to"]]
        if r.get("barrier") is not True:
            why.append("%s has no barrier" % r["name"])
        if any(len(p) != 3 or p[2] < 6.0 for p in r["run"]):
            why.append("%s has a place under 6 m" % r["name"])
        if to_run(p0, run) > 30.0 or "viaduct" not in on:
            why.append("%s does not leave the ring's viaduct (%.0f m off, on %s)" % (r["name"], to_run(p0, run), on))
        if not 150.0 <= length(r["run"]) <= 200.0:
            why.append("%s is %.0f m long" % (r["name"], length(r["run"])))
    check("G5 one stub: exactly one ramp off the ring ends in the air, leaving its viaduct, every place 6 m up or more, 150 to 200 m long, with a barrier",
          not why, "; ".join(why) if why else "%s, %.0f m, %.1f to %.1f m up" % (airs[0]["name"], length(airs[0]["run"]), airs[0]["run"][0][2], airs[0]["run"][-1][2]))

    # G6: radials. Four ways run from within 150 m of the plat's four corners to within 350 m
    # of the edge of four towns (a town is "across" wide; Windows 57 said 300 m, and the old
    # highway, which Part 3 keeps as it is, passes the mill town's edge at 329 m).
    corners = lay["plat_corners"]
    towns = lay["towns"]
    reach = {}
    for n, w in ways.items():
        if n in ("ring", "ring_line") or "run" not in w:
            continue
        cs = [c for c, p in corners.items() if to_run(p, w["run"]) <= 150.0]
        ts = [t["name"] for t in towns if to_run(t["at"], w["run"]) - t["across"] / 2 <= 350.0]
        if cs and ts:
            reach[n] = (cs, ts)
    import itertools
    match = None
    for names in itertools.permutations(sorted(reach), min(4, len(reach))):
        for cs in itertools.product(*[reach[n][0] for n in names]):
            for ts in itertools.product(*[reach[n][1] for n in names]):
                if len(set(cs)) == 4 and len(set(ts)) == 4:
                    match = list(zip(names, cs, ts))
                    break
            if match:
                break
        if match:
            break
    check("G6 radials: four ways, each from within 150 m of a different corner of the plat to within 350 m of a different town",
          match is not None, ", ".join("%s: %s to %s" % m for m in match) if match else "the ways that reach a corner and a town: %s" % {n: v for n, v in reach.items()})

    # G4: level follows age, on the map (step 5, item 244). The ring in the map file is the layout's
    # line; each of its places is judged in the layout's stretch it lies in, against the land under it
    # (the map's heights, its corners as the game takes them, straight between). A viaduct's places
    # (past the climb, VIADUCT_FROM_END) stand 6 m or more over the land; a trench's (past its ramps,
    # CUT_FROM_END) lie 4 m or more under it, inside a "cut" span of the way; there is at least one
    # stretch of each and one on the land or a bank. And where the ring passes within DISTRICT_NEAR of
    # a district of the layout older than the ring, the stretch nearest it is a viaduct or a trench,
    # or the Works' levee (Windows 57, Part 2: "on the levee's top", the flood land kept clear since 1925).
    mpath = ([a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--map=")]
             or [os.path.join(HERE, "..", "mods", "base", "maps", "region.json")])[0]
    mp = json.load(open(mpath, encoding="utf-8"))
    mring = next((w for w in mp["ways"] if w["name"] == "ring"), None)
    cell = float(mp.get("cell_size", 100))
    hts = mp["heights"]

    def mland(p):
        fx, fz = p[0] / cell + 0.5, p[1] / cell + 0.5
        i, j = int(math.floor(fx)), int(math.floor(fz))
        tx, tz = fx - i, fz - j
        r0, c0 = j - hts["origin"][1], i - hts["origin"][0]
        a, b = hts["rows"][r0][c0], hts["rows"][r0][c0 + 1]
        c, d = hts["rows"][r0 + 1][c0], hts["rows"][r0 + 1][c0 + 1]
        return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz
    why4 = []
    if mring is None:
        why4.append("no way named ring in %s" % os.path.basename(mpath))
    else:
        places = [list(q) for q in mring["run"]]
        if "G4" in breaks:     # the trestle laid on the land
            for q in places:
                if len(q) > 2 and q[2] - mland(q) > 6.0:
                    del q[2:]
        lrun = run + run[:1]
        if to_run(places[0], lrun) > 2.0 or abs(length(places + places[:1]) - length(lrun)) > 0.02 * length(lrun):
            # The game's map has had the 1968 ring since Windows 184 (it waited until then, Windows 158), so a
            # map whose ring is not the layout's line fails (`--ring=ellipse` writes the old one to compare).
            why4.append("the map's ring is not the layout's line (%.0f m round against %.0f)" % (length(places + places[:1]), length(lrun)))
            mring, places = None, []
        cuts = [n for a_, b_ in ((mring or {}).get("cut") or []) for n in range(a_, b_ + 1)]
        kinds = {}
        for n, q in enumerate(places):
            s = along(q, lrun)
            st = next((x for x in ring["stretches"] if x["from"] - 0.5 <= s <= x["to"] + 0.5), None)
            if st is None:
                continue
            off = (q[2] - mland(q)) if len(q) > 2 else 0.0
            inner = min(s - st["from"], st["to"] - s)
            if st["level"] == "viaduct":
                if off < 6.0:
                    why4.append("%s: place %d only %.1f m over the land" % (st["name"], n, off))
                else:
                    kinds["deck"] = True
            elif st["level"] == "trench":
                if inner >= CUT_FROM_END:
                    if off > -4.0 or n not in cuts:
                        why4.append("%s: place %d %.1f m under the land%s" % (st["name"], n, -off, "" if n in cuts else ", not in a cut span"))
                    else:
                        kinds["cut"] = True
            elif off < 1.0:
                kinds["land"] = True
        for k in ("deck", "cut", "land") if mring else ():
            if not kinds.get(k):
                why4.append("no stretch %s" % {"deck": "on a deck 6 m up", "cut": "in a cut 4 m down", "land": "on the land or a bank"}[k])
        eras = {e["name"]: e["years"][0] for e in lay["eras"]}
        for d in lay["districts"] if mring else ():
            near = to_run(d["at"], lrun)
            if near > DISTRICT_NEAR or eras.get(d["era"], 9999) >= (year(ring) or 0) or d["name"] in OPEN_DISTRICTS:
                continue
            s = along(d["at"], lrun)
            st = next((x for x in ring["stretches"] if x["from"] - 0.5 <= s <= x["to"] + 0.5), None)
            if st is None or st["level"] not in ("viaduct", "trench", "levee"):
                why4.append("%s (%s, %d) is %.0f m off the ring, which is %s there" % (d["name"], d["era"], eras[d["era"]], near, st["level"] if st else "nothing"))
    if mring is not None or why4:
        check("G4 level follows age: the map's ring is the layout's line; its viaduct 6 m over the land, its trench 4 m under it in a cut, a stretch of each and one on the land; old districts beside it passed on a viaduct, in a trench or on the Works' levee",
          not why4, "; ".join(why4[:6]) + (" (and %d more)" % (len(why4) - 6) if len(why4) > 6 else "") if why4 else
          "%d places, read %s" % (len(mring["run"]), os.path.relpath(mpath, os.path.join(HERE, "..")).replace("\\", "/")))

    for line in out:
        print(line)
    print("GROWTH: %s (%d lines, %d failed; %s; read %s)" % ("FAIL" if bad else "PASS", len(out), len(bad),
          ("broken: " + ", ".join(sorted(breaks))) if breaks else "nothing broken", os.path.relpath(lpath, os.path.join(HERE, "..")).replace("\\", "/")))
    return 1 if bad else 0


if "--growth" in sys.argv:
    sys.exit(growth())

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
path = _args[0] if _args else os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
m = json.load(open(path, encoding="utf-8"))
CELL = float(m.get("cell_size", 100))
WATER = float(m.get("water_level", 0))
KINDS = ("motorway", "avenue", "country", "ramp", "main_street", "dirt_track", "levee_trail")   # levee_trail: West Ox's path on its levee, no cars (NAM-92); main_street: a planned town's arms (Windows 86); dirt_track: the worked-out pit's (item 60)
LANE = 3.5
failed = []
lines = []


def check(what, ok, detail=""):
    lines.append("%s  %s%s" % ("ok  " if ok else "FAIL", what, (": " + detail) if detail else ""))
    if not ok:
        failed.append(what)


def few(items, most=4):
    items = list(items)
    return "; ".join(items[:most]) + (" (and %d more)" % (len(items) - most) if len(items) > most else "")


# --- the land ---
first = m["heights"]["origin"]
rows = m["heights"]["rows"]

def corner(i, j):
    r, c = j - first[1], i - first[0]
    return rows[r][c] if 0 <= r < len(rows) and 0 <= c < len(rows[r]) else None

def land(x, z):
    fx, fz = x / CELL + 0.5, z / CELL + 0.5
    i, j = int(math.floor(fx)), int(math.floor(fz))
    tx, tz = fx - i, fz - j
    a, b, c, d = corner(i, j), corner(i + 1, j), corner(i, j + 1), corner(i + 1, j + 1)
    if None in (a, b, c, d):
        return None
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz

ext = m.get("extent")
shaped = isinstance(ext, list) and len(ext) == 4 and all(isinstance(v, int) for v in ext) and ext[0] < ext[2] and ext[1] < ext[3]
check('"extent" gives the edge of the map in squares, both ends counted: [west, north, east, south]', shaped, json.dumps(ext))
if shaped:
    box = {"x": [(ext[0] - 0.5) * 100, (ext[2] + 0.5) * 100], "z": [(ext[1] - 0.5) * 100, (ext[3] + 0.5) * 100]}
else:
    box = {"x": [-1e9, 1e9], "z": [-1e9, 1e9]}
ext = box
covered = all(land(x, z) is not None for x in ext["x"] for z in ext["z"]) if shaped else False
check("the heights cover the whole extent", covered, "%d rows of %d from corner %s" % (len(rows), len(rows[0]), first))
country = m.get("country", {})
def scatter_entry_ok(s):
    """The form of DEVLOG "Windows 28", part 2: "land" and "hedge" entries are what a square is
    and the lines between squares; "tree" and "thing" entries plant "count" in an "area"."""
    if not (isinstance(s, dict) and isinstance(s.get("kind"), str) and isinstance(s.get("seed"), int)):
        return False
    if s["kind"] == "land":
        return isinstance(s.get("name"), str) and isinstance(s.get("colors"), list) and len(s["colors"]) > 0
    if s["kind"] == "hedge":
        return isinstance(s.get("thing"), str) and isinstance(s.get("every"), (int, float))
    return s["kind"] in ("tree", "thing") and isinstance(s.get("count"), int) and isinstance(s.get("area"), list) and len(s["area"]) == 4

check('"country" is a block written out, as tools/country.gd makes it: a name, "rough", "ground_color", "verge_color" and a "scatter" list: [] until the reader of the fields, hedges and woods is in, then the rules of DEVLOG "Windows 28" with their "seed" and "patches"',
      isinstance(country, dict) and isinstance(country.get("name"), str) and isinstance(country.get("rough"), (int, float))
      and all(isinstance(country.get(k), str) and country[k].startswith("#") for k in ("ground_color", "verge_color"))
      and isinstance(country.get("scatter"), list)
      and (country["scatter"] == [] or (isinstance(country.get("seed"), int) and isinstance(country.get("patches"), dict)
                                        and all(scatter_entry_ok(s) for s in country["scatter"]))),
      ", ".join(sorted(country)) if isinstance(country, dict) else "")
rules = m.get("region_rules", {})
kept = rules.get("scatter") if isinstance(rules, dict) else None
check('"region_rules" holds the rules of the PC (nothing reads them): "grid", "base_height", and, until they move into "country", the open country\'s "scatter" in the form of DEVLOG "Windows 28" ("seed", "patches", and land, hedge, tree and thing entries; python tools/check_scatter.py checks them further)',
      isinstance(rules, dict) and isinstance(rules.get("base_height"), (int, float)) and isinstance(rules.get("grid"), int)
      and ((kept is None and country.get("scatter")) or
           (isinstance(kept, dict) and isinstance(kept.get("seed"), int) and isinstance(kept.get("patches"), dict)
            and isinstance(kept.get("scatter"), list) and {"land", "hedge", "tree"} <= {s.get("kind") for s in kept["scatter"] if isinstance(s, dict)}
            and all(scatter_entry_ok(s) for s in kept["scatter"]))),
      ", ".join(sorted(rules)) if isinstance(rules, dict) else "")
low = min(min(r) for r in rows)
check("no corner is as low as the seabed (there is no sea)", low > float(m.get("seabed", WATER - 6)), "lowest %g" % low)
wet_corners = sum(h < WATER for r in rows for h in r)
check("the rivers are water: corners below the water level", wet_corners > 500, "%d corners" % wet_corners)
for r in m.get("rivers", []):
    held = {(c[0], c[1]) for w in m.get("waters", []) for c in w["cells"]}          # (a river may start in standing water: at a dam)
    dry = [p for p in r["run"] if (land(p[0], p[1]) or 0) >= WATER and (int(round(p[0] / CELL)), int(round(p[1] / CELL))) not in held]
    check("the river %s is under water all along its middle" % r["name"], len(dry) <= 1, "%d of %d places dry%s" % (len(dry), len(r["run"]), (", first " + str(dry[0])) if dry else ""))
for w in m.get("waters", []):
    cells = {(c[0], c[1]) for c in w["cells"]}
    leaks, shallow = [], 0
    for (x, z) in cells:
        for i in (x, x + 1):
            for j in (z, z + 1):
                around = sum((i + dx, j + dz) in cells for dx in (-1, 0) for dz in (-1, 0))
                if around < 4 and corner(i, j) <= w["level"]:
                    leaks.append("(%d, %d) %g" % (i, j, corner(i, j)))
                if around == 4 and corner(i, j) < w["level"]:
                    shallow += 1
    check("%s (level %g, %d cells) is held in: every corner on its edge stands above it" % (w["name"], w["level"], len(cells)), not leaks and shallow > 0, few(leaks))

# --- the ways, each on its own ---
ways = m.get("ways", [])
bad_widths = []
for w in ways:
    for field in ("lane_width", "shoulder"):
        if field not in w:
            continue
        value = w[field]
        if (type(value) not in (int, float) or not math.isfinite(value)
                or value < 0 or (field == "lane_width" and value == 0)):
            bad_widths.append("%s: %s=%r" % (w.get("name", "?"), field, value))
            # Keep checking the remaining geometry with the same fallback as the loader.
            del w[field]
check("lane widths are positive and shoulders nonnegative", not bad_widths, few(bad_widths))


# --- a ramp's named join (item 707; core/ways.gd, "A ramp's named join") ---
# A ramp built to the rules (docs/ramps.md) leaves or joins a motorway at its outer lane's edge,
# metres off its middle line, so its end can never share a place with it; the 1 m rule below
# stays as it is. Its end names the motorway's place instead:
#     "joins": [{"end": "first" or "last", "way": <a motorway>, "place": <its number>, "side": "right" or "left"}]
# judge_join() accepts one only if the end lies on the named side of the motorway, clear of its
# median and within its paving (lanes and shoulder, the look's: mods/base/ways/ways_look.json),
# no further along than the next place, and both the ramp and the link from the place (an
# exit) or to it (an entrance) run the way the traffic on that side runs (it keeps right, so
# "right" runs in the order of the places).
LOOKS = os.path.join(HERE, "..", "mods", "base", "ways", "ways_look.json")
SHOULDER = {k: float(v.get("shoulder", 1.0)) for k, v in json.load(open(LOOKS, encoding="utf-8")).items() if isinstance(v, dict)} if os.path.exists(LOOKS) else {}

def paving_of(w):
    """How far a way's paving reaches from its middle line: half its lanes and median, and its shoulder."""
    return (w.get("lanes", 2) * w.get("lane_width", LANE) + w.get("median", 0.0)) / 2 + w.get("shoulder", SHOULDER.get(w.get("kind"), 1.0))

def near_on(w, pn, p):
    """Where p lies against the motorway w beside its place pn: (how far right of its middle line,
    the stretch's direction there) on the nearest of the stretches that meet at pn."""
    run, n, closed = w["run"], len(w["run"]), w.get("closed")
    best = None
    for a, b in ((pn - 1, pn), (pn, pn + 1)):
        if closed:
            a, b = a % n, b % n
        elif a < 0 or b >= n:
            continue
        ax, az, bx, bz = run[a][0], run[a][1], run[b][0], run[b][1]
        L = math.hypot(bx - ax, bz - az) or 1.0
        tx, tz = (bx - ax) / L, (bz - az) / L
        t = max(0.0, min(L, (p[0] - ax) * tx + (p[1] - az) * tz))
        fx, fz = ax + tx * t, az + tz * t
        d = math.hypot(p[0] - fx, p[1] - fz)
        lat = (p[0] - fx) * -tz + (p[1] - fz) * tx          # right of the way's direction: (-tz, tx), traffic keeps right
        if best is None or d < best[0]:
            best = (d, lat, (tx, tz))
    return best[1], best[2]

def judge_join(ramp, j, by_name):
    """A ramp's named join: (the end's place number, the motorway, its place, 1 for right or -1 for left), or a fault in words."""
    nm = ramp["name"]
    if not isinstance(j, dict) or j.get("end") not in ("first", "last") or j.get("side") not in ("right", "left"):
        return "%s: a join that is not {end: first or last, way, place, side: right or left}: %s" % (nm, json.dumps(j))
    end, side = j["end"], 1 if j["side"] == "right" else -1
    mw = by_name.get(j.get("way"))
    if mw is None or mw.get("kind") != "motorway":
        return "%s: its %s place joins %s, which is no motorway of this map" % (nm, end, j.get("way"))
    pl = j.get("place")
    if not isinstance(pl, int) or isinstance(pl, bool) or not 0 <= pl < len(mw["run"]):
        return "%s: its %s place joins %s at place %s, which it has not" % (nm, end, mw["name"], pl)
    if not ramp.get("one_way") or ramp.get("closed"):
        return "%s: names a join, and is not a one-way ramp" % nm
    run = ramp["run"]
    en = 0 if end == "first" else len(run) - 1
    p, q = run[en], mw["run"][pl]
    if math.hypot(p[0] - q[0], p[1] - q[1]) <= 1.0:
        return "%s: its %s place is %s's place %d, and names a join as well" % (nm, end, mw["name"], pl)
    lat, (tx, tz) = near_on(mw, pl, p)
    if lat * side <= 0:
        return "%s: the wrong side: its %s place is on the %s of %s, %.1f m off its middle line, and the join says %s" % (
            nm, end, "right" if lat > 0 else "left", mw["name"], abs(lat), j["side"])
    inner, outer = mw.get("median", 0.0) / 2, paving_of(mw)
    if not inner < abs(lat) <= outer:
        return "%s: its %s place is %.1f m off %s's middle line, not on its paving (%.1f to %.1f m)" % (nm, end, abs(lat), mw["name"], inner, outer)
    gx, gz = tx * side, tz * side                       # the way the traffic on that side runs
    vx, vz = (p[0] - q[0], p[1] - q[1]) if end == "first" else (q[0] - p[0], q[1] - p[1])
    a, b = (run[0], run[1]) if end == "first" else (run[-2], run[-1])
    along, own = vx * gx + vz * gz, (b[0] - a[0]) * gx + (b[1] - a[1]) * gz
    if along <= 0 or own <= 0:
        return "%s: the wrong way: as an %s on the %s of %s, %s against its traffic" % (
            nm, "exit" if end == "first" else "entrance", j["side"], mw["name"],
            "the ramp runs" if own <= 0 else "its link %s place %d runs %.0f m" % ("from" if end == "first" else "to", pl, abs(along)))
    nxt = pl + (side if end == "first" else -side)
    if mw.get("closed"):
        nxt %= len(mw["run"])
    if 0 <= nxt < len(mw["run"]):
        r = mw["run"][nxt]
        reach = math.hypot(r[0] - q[0], r[1] - q[1])
        if along > reach:
            return "%s: its %s place is %.0f m along from %s's place %d, past its place %d (%.0f m): join that one" % (nm, end, along, mw["name"], pl, nxt, reach)
    return (en, mw["name"], pl, side)


def lay_demo_join(ways, fault):
    """Item 707's made join, in memory: the first entrance ramp of the map that meets a motorway
    on its middle line is cut where its middle line comes within the outer lane's edge and half a
    lane of the motorway's, and joined there by name, as a ramp built to the rules is. `fault`
    then spoils it: "join-none" leaves the join out, "join-side" names the other side,
    "join-way" names the place behind it. Gives what was done, in words."""
    motors = [w for w in ways if w.get("kind") == "motorway"]
    for ramp in ways:
        run = ramp.get("run", [])
        if ramp.get("kind") != "ramp" or not ramp.get("one_way") or len(run) < 3 or ramp.get("joins"):
            continue
        for mw in motors:
            hit = [k for k, q in enumerate(mw["run"]) if math.hypot(q[0] - run[-1][0], q[1] - run[-1][1]) <= 1.0]
            if not hit:
                continue
            S = (mw.get("lanes", 2) * mw.get("lane_width", LANE) + mw.get("median", 0.0)) / 2 + mw.get("lane_width", LANE) / 2
            lat = [near_on(mw, hit[0], p)[0] for p in run]
            if abs(lat[-2]) < S:
                continue
            k = max(i for i in range(1, len(run)) if abs(lat[i - 1]) >= S > abs(lat[i]))
            f = (abs(lat[k - 1]) - S) / (abs(lat[k - 1]) - abs(lat[k]))
            a, b = run[k - 1], run[k]
            cut = [round(a[i] + (b[i] - a[i]) * f, 2) for i in range(3 if len(a) == 3 and len(b) == 3 else 2)]
            keep = run[:k]
            if math.hypot(cut[0] - keep[-1][0], cut[1] - keep[-1][1]) < 20.0 and len(keep) > 1:
                keep = keep[:-1]
            if len(keep) < 1:
                continue
            side = 1 if near_on(mw, hit[0], cut)[0] > 0 else -1
            # the motorway's places either side of where the cut lies along it: the one it joins is ahead of it
            n = len(mw["run"])
            best = None
            for i in range(n - (0 if mw.get("closed") else 1)):
                p0, p1 = mw["run"][i], mw["run"][(i + 1) % n]
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1.0
                t = ((cut[0] - p0[0]) * (p1[0] - p0[0]) + (cut[1] - p0[1]) * (p1[1] - p0[1])) / L / L
                if 0.0 <= t <= 1.0:
                    d = abs((cut[0] - p0[0]) * (p1[1] - p0[1]) - (cut[1] - p0[1]) * (p1[0] - p0[0])) / L
                    if best is None or d < best[0]:
                        best = (d, i, (i + 1) % n)
            if best is None:
                continue
            ahead, behind = (best[2], best[1]) if side == 1 else (best[1], best[2])
            ramp["run"] = keep + [cut]
            j = {"end": "last", "way": mw["name"], "place": ahead, "side": "right" if side == 1 else "left"}
            if fault == "join-side":
                j["side"] = "left" if side == 1 else "right"
            elif fault == "join-way":
                j["place"] = behind
            if fault != "join-none":
                ramp["joins"] = [j]
            return "%s cut %.1f m off %s's middle line at %s, %s%s" % (
                ramp["name"], S, mw["name"], cut[:2], "joined by name: %s" % json.dumps(j) if fault != "join-none" else "and not joined",
                " (made fault: %s)" % fault if fault else "")
    return "no entrance ramp that meets a motorway on its middle line"


_demo = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=join")]
if _demo or "--join-demo" in sys.argv:
    print("made in memory (item 707): " + lay_demo_join(ways, _demo[0] if _demo else ""))

names = [w.get("name") for w in ways]
check("there are ways, each with a name of its own", len(ways) > 0 and len(set(names)) == len(names) and all(names), "%d" % len(ways))
by_kind = {}
for w in ways:
    by_kind[w.get("kind")] = by_kind.get(w.get("kind"), 0) + 1
check("every kind is one of %s" % ", ".join(KINDS), all(k in KINDS for k in by_kind), ", ".join("%d %s" % (n, k) for k, n in sorted(by_kind.items(), key=str)))
bad_place, outside, apart, bends, lanes_bad, rings_bad = [], [], [], [], [], []
# Item 647 (walaby, 2026-12-19: "why dont you start putting roundabouts at the top"): a roundabout at a ramp's top
# is a closed one-way way named roundabout_*, 105 to 150 ft across by NCHRP Report 672's single-lane range (its
# inscribed circle: the lane's middle line plus 2.5 m, as tools/make_region.py draws it). Its places are 4 to 12 m
# apart with no bend over 30 degrees at one, where every other way keeps 20 to 150 m and 20 degrees: looser for
# these ways only, and judged by the line that follows.
RING_LEAST, RING_MOST = 105 * 0.3048, 150 * 0.3048
def is_roundabout(w):
    return str(w.get("name", "")).startswith("roundabout_") and bool(w.get("closed")) and bool(w.get("one_way"))
shortest, longest, sharpest = 1e9, 0.0, 0.0
count = 0
for w in ways:
    run = w.get("run", [])
    if len(run) < 2 or any(not isinstance(p, list) or len(p) not in (2, 3) or not all(isinstance(v, (int, float)) for v in p) for p in run):
        bad_place.append(w["name"])
        continue
    # A sampled way keeps its surveyed places for the spacing and bend
    # rules. The crossing, land and route checks below use every chord.
    survey = w.get("survey", list(range(len(run))))
    if (not isinstance(survey, list) or len(survey) < (3 if w.get("closed") else 2) or survey[0] != 0
            or any(type(i) is not int or not 0 <= i < len(run) for i in survey)
            or survey != sorted(set(survey))):
        bad_place.append(w["name"])
        continue
    count += len(survey)
    for p in run:
        if not (ext["x"][0] <= p[0] <= ext["x"][1] and ext["z"][0] <= p[1] <= ext["z"][1]):
            outside.append("%s %s" % (w["name"], p))
    run = [run[i] for i in survey]
    loop = run + ([run[0], run[1]] if w.get("closed") else [])
    small = is_roundabout(w)            # (item 647) a ramp-top roundabout is judged by its own rule, below
    for n in range(len(loop) - 1 - (1 if w.get("closed") else 0)):
        d = math.hypot(loop[n + 1][0] - loop[n][0], loop[n + 1][1] - loop[n][1])
        if small:
            if not (4.0 <= d <= 12.0):
                rings_bad.append("%s place %d: %.1f m apart (4 to 12)" % (w["name"], n, d))
            continue
        shortest, longest = min(shortest, d), max(longest, d)
        if d < 20.0 or d > 150.0:
            apart.append("%s place %d: %.1f m" % (w["name"], n, d))
    for n in range(1, len(loop) - 1):
        a, b, c = loop[n - 1], loop[n], loop[n + 1]
        turn = abs((math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi)
        if small:
            if math.degrees(turn) > 30.0:
                rings_bad.append("%s place %d: a bend of %.1f degrees (30 at most)" % (w["name"], n % len(run), math.degrees(turn)))
            continue
        sharpest = max(sharpest, math.degrees(turn))
        if math.degrees(turn) > 20.0:
            bends.append("%s place %d: %.1f degrees" % (w["name"], n % len(run), math.degrees(turn)))
    lanes = w.get("lanes")
    if not isinstance(lanes, int) or lanes < 1 or (lanes % 2 and not w.get("one_way")):
        lanes_bad.append("%s: %s lanes" % (w["name"], lanes))
for w in ways:
    if is_roundabout(w) and w.get("run"):
        cx = sum(p[0] for p in w["run"]) / len(w["run"])
        cz = sum(p[1] for p in w["run"]) / len(w["run"])
        icd = 2.0 * (sum(math.hypot(p[0] - cx, p[1] - cz) for p in w["run"]) / len(w["run"]) + 2.5)
        if not (RING_LEAST - 0.5 <= icd <= RING_MOST + 0.5):
            rings_bad.append("%s is %.1f m across" % (w["name"], icd))
rings = [w["name"] for w in ways if is_roundabout(w)]
check("a roundabout (roundabout_*, closed, one-way) is 105 to 150 ft across, its places 4 to 12 m apart, no bend over 30 degrees", not rings_bad,
      few(rings_bad) if rings_bad else ("%d: %s" % (len(rings), ", ".join(rings)) if rings else "none on this map"))
check("every run is places of two or three numbers", not bad_place, few(bad_place))
check("every place is inside the extent", not outside, few(outside))
check("places are 20 to 150 m apart", not apart, few(apart) if apart else "%d places, %.1f to %.1f m" % (count, shortest, longest))
check("no bend of more than 20 degrees at one place", not bends, few(bends) if bends else "sharpest %.1f" % sharpest)
curves = country_curves.apply(json.load(open(path, encoding="utf-8"))) if "heights" in m and "grid" in m else []     # (the curves' own rule, run over the written map: it must find nothing left to do)
left = [c for c in curves if c.startswith("curved")]
check("a country road that only changes direction does it in a curve, wherever one has room (walaby, 2027-01-01)", not left,
      "%d still square: %s" % (len(left), few(left)) if left else "left square for want of room: %s" % (few([c[8:] for c in curves]) or "none"))
off_end = ["%s: %s of %d places" % (w["name"], n, len(w["run"])) for w in ways for n in [n for pair in (w["cut"] if isinstance(w.get("cut"), list) else []) for n in pair] if not 0 <= n < len(w["run"])]
off_end += ["%s joins %s at %s" % (w["name"], j["way"], j["place"]) for w in ways for j in w.get("joins", []) for o in ways if o["name"] == j["way"] and not 0 <= j["place"] < len(o["run"])]
check("a cut or a join names places its road has", not off_end, few(off_end))
check("lanes are even unless the way is one-way", not lanes_bad, few(lanes_bad))
ways = [w for w in ways if w["name"] not in bad_place]


def place_height(p):
    return p[2] if len(p) == 3 else land(p[0], p[1])

def half_width(w):
    return (w.get("lanes", 2) * w.get("lane_width", LANE) + w.get("median", 0.0)) / 2

# --- where runs meet ---
spots = {}          # a place, to 2 m -> [(way number, place number)]
for wn, w in enumerate(ways):
    for pn in w.get("survey", range(len(w["run"]))):
        p = w["run"][pn]
        spots.setdefault((int(math.floor(p[0] / 2.0)), int(math.floor(p[1] / 2.0))), []).append((wn, pn))
joins = {}          # (way, place) -> the others' (way, place) there
near_miss = []
for (i, j), here in spots.items():
    for di in (0, 1, -1):
        for dj in (0, 1, -1):
            for a in here:
                for b in spots.get((i + di, j + dj), ()):
                    if a >= b:
                        continue
                    pa, pb = ways[a[0]]["run"][a[1]], ways[b[0]]["run"][b[1]]
                    d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                    if d <= 1.0:
                        joins.setdefault(a, []).append(b)
                        joins.setdefault(b, []).append(a)
                    elif d < 5.0:
                        near_miss.append("%s place %d and %s place %d: %.1f m" % (ways[a[0]]["name"], a[1], ways[b[0]]["name"], b[1], d))
check("no two places are nearly the same (1 to 5 m apart): a join is a join", not near_miss, few(near_miss))
steps, wrong_motor, wrong_ramp = [], [], []
for (wn, pn), others in joins.items():
    w = ways[wn]
    for (on, opn) in others:
        o = ways[on]
        if (wn, pn) < (on, opn):
            ya, yb = place_height(w["run"][pn]), place_height(o["run"][opn])
            if abs(ya - yb) > 0.5:
                steps.append("%s and %s at %s: %.1f and %.1f m" % (w["name"], o["name"], w["run"][pn][:2], ya, yb))
        if w["kind"] == "motorway" and not (o["kind"] == "ramp" and opn in (0, len(o["run"]) - 1)):
            wrong_motor.append("%s meets %s at %s" % (w["name"], o["name"], w["run"][pn][:2]))
ramps = [(wn, w) for wn, w in enumerate(ways) if w["kind"] == "ramp"]
# --- the city's squares beside the ways (Windows 15, part 7) ---
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")
grid = m.get("grid", {}) or {}
legend = m.get("legend", {}) or {}
g_rows = [str(r) for r in grid.get("rows", [])]
g_turns = [str(r) for r in grid.get("turns", [])]
g0 = grid.get("origin", [0, 0])
letters = {}                    # (i, j) -> the grid's letter there
for j, row in enumerate(g_rows):
    for i, ch in enumerate(row):
        if ch not in ". ":
            letters[(g0[0] + i, g0[1] + j)] = ch
bad_legend = sorted({ch for ch in letters.values() if ch not in legend})
# Item 838: every square the map has, as its block's id. The grid's letters are resolved once
# through the legend; then "cells" (Oxgate's squares and the other places outside the city: 295
# on 2026-12-22) is laid on top, as core/city.gd does. Before, only the grid was read, and the
# street, corner, B2 and spawn checks below never looked at a square of "cells".
# --break=cells puts the old reading back (the grid only), to show the fault it hid.
listed = {k: str(legend.get(ch, "")) for k, ch in letters.items()}
_breaks = set(a.split("=", 1)[1].upper() for a in sys.argv[1:] if a.startswith("--break="))
CELLS_READ = "CELLS" not in _breaks
cells_of_map = [c for c in (m.get("cells", []) or []) if isinstance(c, dict) and "at" in c]
if "ID-UNKNOWN" in _breaks and cells_of_map:          # item 838 run 2: the map names a block that is not installed
    cells_of_map[0] = dict(cells_of_map[0], block="base:no_such_block")
if CELLS_READ:
    for c in cells_of_map:
        listed[(int(c["at"][0]), int(c["at"][1]))] = str(c.get("block", ""))
map_squares = set(letters) | {(int(c["at"][0]), int(c["at"][1])) for c in cells_of_map}
missing = [v for v in legend.values() if not any(os.path.exists(os.path.join(BLOCKS, str(v).split(":")[-1] + e)) for e in (".json", ".tscn"))]
turns_ok = len(g_turns) == len(g_rows) and all(len(t) == len(r) and all(c in "0123" for c in t) for t, r in zip(g_turns, g_rows))
check('every letter of the grid is in the legend, every legend block is a file in mods/base/blocks/, and "turns" has the grid\'s shape, digits 0 to 3',
      not bad_legend and not missing and turns_ok, few(["letter " + c for c in bad_legend] + ["no file for " + v for v in missing] + ([] if turns_ok else ["turns"]))
      if (bad_legend or missing or not turns_ok) else "%d grid squares, %d blocks" % (len(letters), len(legend)))
# Item 838, run 2 (Codex 952): the guard compares square by square against the map read again
# from its file, as core/city_shape.gd reads it (a grid letter through the legend, letters not in
# it skipped; then each of "cells" by its "at", the later winning), not against the reading it
# guards; and every id must be a block installed in mods/base/blocks/ (the game warns and leaves
# out a square whose block is not). Run 1's guard compared the reading with itself: a swapped
# square or an id with no block passed. Its own faults, in memory, on the reading:
# --break=id-swap (two squares' ids swapped), --break=id-lose (a square dropped), --break=id-blank
# (an id emptied), --break=id-extra (a square the map has not), --break=id-unknown (the map names
# a block that is not installed).
def _expected_squares():
    raw = json.load(open(path, encoding="utf-8"))
    gr = raw.get("grid", {}) or {}
    lg = raw.get("legend", {}) or {}
    o = gr.get("origin", [0, 0])
    out = {}
    for j, row in enumerate(str(r) for r in gr.get("rows", [])):
        for i, ch in enumerate(row):
            if ch in lg:
                out[(int(o[0]) + i, int(o[1]) + j)] = str(lg[ch])
    first_cell = True
    for c in raw.get("cells", []) or []:
        if isinstance(c, dict):
            at = c.get("at", [0, 0])
            out[(int(at[0]), int(at[1]))] = str(c.get("block", ""))
            if first_cell and "at" in c and "ID-UNKNOWN" in _breaks:
                out[(int(at[0]), int(at[1]))] = "base:no_such_block"
            first_cell = first_cell and "at" not in c
    return out
expected_sq = _expected_squares()
if "ID-SWAP" in _breaks:
    a_, b_ = (-70, 66), (62, -53)
    if not (a_ in listed and b_ in listed and listed[a_] != listed[b_]):
        a_, b_ = next((x, y) for x in sorted(listed) for y in sorted(listed) if listed[x] != listed[y])
    listed[a_], listed[b_] = listed[b_], listed[a_]
    print("broken: the ids of squares %s and %s swapped" % (list(a_), list(b_)))
if "ID-LOSE" in _breaks:
    _k = (int(cells_of_map[0]["at"][0]), int(cells_of_map[0]["at"][1])) if cells_of_map else sorted(listed)[0]
    del listed[_k if _k in listed else sorted(listed)[0]]
if "ID-BLANK" in _breaks:
    listed[sorted(listed)[0]] = ""
if "ID-EXTRA" in _breaks:
    listed[(10 ** 5, 10 ** 5)] = "base:oxgate_paddock"
_installed = {}
def _is_installed(bid):
    if bid not in _installed:
        _installed[bid] = bool(bid) and any(os.path.exists(os.path.join(BLOCKS, bid.split(":")[-1] + e)) for e in (".json", ".tscn"))
    return _installed[bid]
id_wrong = (["%s: read %s, the map has %s" % (list(k), listed.get(k, "nothing") or '""', expected_sq.get(k, "nothing"))
             for k in sorted(set(listed) | set(expected_sq)) if listed.get(k) != expected_sq.get(k)]
            + ["%s: %s is not a block in mods/base/blocks/" % (list(k), v or '""') for k, v in sorted(expected_sq.items()) if not _is_installed(v)])
check("item 838: the squares checked below are every square the map has, the grid's and those of \"cells\", each as its own block, square by square, every one installed",
      set(listed) == map_squares and not id_wrong,
      "%d squares read of %d the map has (%d in the grid, %d in \"cells\")%s" % (len(listed), len(map_squares), len(letters), len(cells_of_map),
                                                                              ("; " + few(id_wrong)) if id_wrong else ", each the map's own block"))

def cpos(c):
    return ((c[0] - 0.5) * CELL, (c[1] - 0.5) * CELL)

def block_says(block):
    """What a listed block's file says about streets and ways: (makes streets, may carry a way).
    A block with "roads": false makes no street on its sides (the city lays one only where a
    square beside it does: core/city.gd, _build_roads); one with "ways_through": true is drawn
    round a way that crosses it (the plat's greens, Windows 37). Read from the .json, or from
    the `more` of a block scene (.tscn), which is where a scene keeps such settings."""
    name = str(block).split(":")[-1]
    for ext in (".tscn", ".json"):
        p = os.path.join(BLOCKS, name + ext)
        if os.path.exists(p):
            text = open(p, encoding="utf-8").read()
            if ext == ".json":
                b = json.loads(text)
                return b.get("roads", True) is not False, b.get("ways_through", False) is True
            more = re.search(r"^more = (.*)$", text, re.M)
            more = more.group(1) if more else ""
            # Godot writes `more` as it was set: The Branches' scenes (tools/make_branches.py) write it
            # with no space after the colon, `"roads":false`, and the game reads that as a dictionary
            # all the same. Matching the text with one space read those ten squares as making streets.
            # --break=more-spaced puts the old reading back.
            if "MORE-SPACED" in _breaks:
                return '"roads": false' not in more, '"ways_through": true' in more
            return (re.search(r'"roads"\s*:\s*false\b', more) is None,
                    re.search(r'"ways_through"\s*:\s*true\b', more) is not None)
    return True, False

says = {ch: block_says(ch) for ch in set(listed.values())}
streets = set()                 # sides between two neighbouring corners: (corner, corner), sorted
for (i, j) in listed:
    for a, b, other in (((i, j), (i + 1, j), (i, j - 1)), ((i, j + 1), (i + 1, j + 1), (i, j + 1)),
                        ((i, j), (i, j + 1), (i - 1, j)), ((i + 1, j), (i + 1, j + 1), (i + 1, j))):
        if says[listed[(i, j)]][0] or (other in listed and says[listed[other]][0]):
            streets.add((a, b))
for entry in m.get("main_roads", []):
    run = entry.get("run", []) if isinstance(entry, dict) else entry
    for n in range(len(run) - 1):
        at, to = tuple(run[n]), tuple(run[n + 1])
        while at != to:
            nxt = (at[0] + (to[0] > at[0]) - (to[0] < at[0]), at[1] + (to[1] > at[1]) - (to[1] < at[1]))
            streets.add(tuple(sorted((at, nxt))))
            at = nxt
street_corners = {c for st in streets for c in st}
street_corner_set = street_corners   # item 838 (run 2): the corners the streets really have, the grid's and the cells', as the lines below use

def on_street_corner(p):
    c = (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5))
    return c in street_corner_set and math.hypot(p[0] - (c[0] - 0.5) * CELL, p[1] - (c[1] - 0.5) * CELL) <= 1.0

# A ramp's named joins (item 707, judge_join above): (ramp, its end's place) -> (motorway, its place, 1 right or -1 left).
way_no = {w["name"]: wn for wn, w in enumerate(ways)}
by_name = {w["name"]: w for w in ways}
named, join_bad, tried = {}, [], set()
for wn, w in enumerate(ways):
    js = w.get("joins")
    if js is None:
        continue
    if w["kind"] != "ramp" or not isinstance(js, list):
        join_bad.append("%s: names joins, and is not a ramp with a list of them" % w["name"])
        continue
    for j in js:
        if isinstance(j, dict) and j.get("end") in ("first", "last"):
            tried.add((wn, 0 if j["end"] == "first" else len(w["run"]) - 1))
        got = judge_join(w, j, by_name)
        if isinstance(got, str):
            join_bad.append(got)
        elif (wn, got[0]) in named:
            join_bad.append("%s: two joins at its %s place" % (w["name"], j["end"]))
        else:
            named[(wn, got[0])] = (way_no[got[1]], got[2], got[3])
# A ramp's end at a motorway's edge that neither shares a place nor names a join is a missing join.
for wn, w in ramps:
    for en in (0, len(w["run"]) - 1):
        p = w["run"][en]
        if joins.get((wn, en)) or (wn, en) in tried or on_street_corner(p):      # (a join named and refused is said above, once)
            continue
        for mw in ways:
            if mw["kind"] != "motorway":
                continue
            run = mw["run"]
            for i in range(len(run) - (0 if mw.get("closed") else 1)):
                a, b = run[i], run[(i + 1) % len(run)]
                L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
                t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L / L
                d = abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / L
                if 0.0 <= t <= 1.0 and d <= paving_of(mw):
                    join_bad.append("%s: a missing join: its %s place lies on %s's paving, %.1f m off its middle line by its place %d, and shares no place and names no join" % (
                        w["name"], "first" if en == 0 else "last", mw["name"], d, i if t < 0.5 else (i + 1) % len(run)))
                    break
            else:
                continue
            break
for wn, w in ramps:
    ends = [joins.get((wn, 0), []) or on_street_corner(w["run"][0]) or (wn, 0) in named,
            joins.get((wn, len(w["run"]) - 1), []) or on_street_corner(w["run"][-1]) or (wn, len(w["run"]) - 1) in named]
    inner = [pn for pn in range(1, len(w["run"]) - 1) if (wn, pn) in joins]
    if not all(ends) or inner or not w.get("one_way") or not (any(ways[on]["kind"] == "motorway" for e in ends if isinstance(e, list) for on, _ in e)
                                                              or (wn, 0) in named or (wn, len(w["run"]) - 1) in named):
        wrong_ramp.append(w["name"])
check("where two runs share a place they are at the same height there", not steps, few(steps) if steps else "%d shared places" % (len(joins) // 2 if joins else 0))
check("a motorway meets nothing at grade: only the first or last place of a ramp", not wrong_motor, few(wrong_motor))
check("every ramp is one-way, shares its first and its last place (or ends on a corner where a street runs, or names its join to a motorway's place) and no other, and one of them with a motorway", not wrong_ramp and len(ramps) > 0, few(wrong_ramp) if wrong_ramp else "%d ramps" % len(ramps))
check("a ramp that leaves or joins a motorway at its lane's edge names its join: the end on the named side, on the motorway's paving, beside the named place, the ramp and its link running with that side's traffic; no ramp's end on a motorway's paving joined to nothing (item 707)",
      not join_bad, few(join_bad) if join_bad else ("%d named joins" % len(named) if named else "none on this map"))
on_corner = 0
for w in ways:
    for p in w["run"]:
        if math.hypot(p[0] - ((round(p[0] / CELL + 0.5) - 0.5) * CELL), p[1] - ((round(p[1] / CELL + 0.5) - 0.5) * CELL)) <= 1.0:
            on_corner += 1
off = []
for w in ways:
    if w["kind"] == "avenue" and not w.get("closed"):
        p = w["run"][-1]
        d = math.hypot(p[0] - ((round(p[0] / CELL + 0.5) - 0.5) * CELL), p[1] - ((round(p[1] / CELL + 0.5) - 0.5) * CELL))
        if d > 1.0:
            off.append("%s ends %.1f m from a corner" % (w["name"], d))
    if w["kind"] == "country" and w["name"].startswith(("row_", "col_")):
        for p in (w["run"][0], w["run"][-1]):
            if any(is_roundabout(r) and any(abs(q[0] - p[0]) < 0.05 and abs(q[1] - p[1]) < 0.05 for q in r["run"]) for r in ways):
                continue                # (item 647) a road cut where it meets a roundabout ends on the ring, not a corner
            d = math.hypot(p[0] - ((round(p[0] / CELL + 0.5) - 0.5) * CELL), p[1] - ((round(p[1] / CELL + 0.5) - 0.5) * CELL))
            if d > 1.0:
                off.append("%s ends %.1f m from a corner" % (w["name"], d))
check("where a way is to join the 100 m squares it ends within 1 m of a corner (the avenues' far ends, the country roads' ends)", not off, few(off) if off else "%d places of all runs are on corners" % on_corner)

# --- where runs cross ---
BOX = 200.0
cells = {}
segs = []
for wn, w in enumerate(ways):
    run = w["run"]
    for pn in range(len(run) - (0 if w.get("closed") else 1)):
        a, b = run[pn], run[(pn + 1) % len(run)]
        segs.append((wn, pn, a, b))
        for i in range(int(math.floor(min(a[0], b[0]) / BOX)), int(math.floor(max(a[0], b[0]) / BOX)) + 1):
            for j in range(int(math.floor(min(a[1], b[1]) / BOX)), int(math.floor(max(a[1], b[1]) / BOX)) + 1):
                cells.setdefault((i, j), []).append(len(segs) - 1)

def seg_height(a, b, t):
    if len(a) == 2 and len(b) == 2:
        return land(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    return place_height(a) + (place_height(b) - place_height(a)) * t

bridges, too_close = 0, []
least = 1e9
seen = set()
for members in cells.values():
    for x in range(len(members)):
        for y in range(x + 1, len(members)):
            sa, sb = members[x], members[y]
            if (sa, sb) in seen:
                continue
            seen.add((sa, sb))
            wa, pa, a0, a1 = segs[sa]
            wb, pb, b0, b1 = segs[sb]
            na, nb = len(ways[wa]["run"]), len(ways[wb]["run"])
            if wa == wb and (abs(pa - pb) <= 1 or (ways[wa].get("closed") and abs(pa - pb) == na - 1)):
                continue
            r, q = (a1[0] - a0[0], a1[1] - a0[1]), (b1[0] - b0[0], b1[1] - b0[1])
            den = r[0] * q[1] - r[1] * q[0]
            if abs(den) < 1e-9:
                continue
            wx, wz = b0[0] - a0[0], b0[1] - a0[1]
            t, u = (wx * q[1] - wz * q[0]) / den, (wx * r[1] - wz * r[0]) / den
            if not (0 <= t <= 1 and 0 <= u <= 1):
                continue
            at = (a0[0] + r[0] * t, a0[1] + r[1] * t)
            # the two meet here properly if a place they share is within 1 m
            shared = False
            for (w1, p1, w2, n2) in ((wa, pa, wb, nb), (wa, (pa + 1) % na, wb, nb)):
                for (ow, op) in joins.get((w1, p1), ()):
                    if ow == wb and op in (pb, (pb + 1) % nb):
                        pp = ways[w1]["run"][p1]
                        if math.hypot(pp[0] - at[0], pp[1] - at[1]) <= 1.5:
                            shared = True
            if shared:
                continue
            bridges += 1
            gap = abs(seg_height(a0, a1, t) - seg_height(b0, b1, u))
            least = min(least, gap)
            if gap < 5.0:
                too_close.append("%s and %s at (%.0f, %.0f): %.1f m apart in height" % (ways[wa]["name"], ways[wb]["name"], at[0], at[1], gap))
check("runs that cross without a shared place are 5 m or more apart in height there (one bridges the other)", not too_close,
      few(too_close) if too_close else "%d bridges, the least %.1f m" % (bridges, least if bridges else 0))

# --- the land and the water under them ---
in_water, sunk, low_deck, steep, tilted = [], [], [], [], []
worst_tilt, worst_grade, deck_places, over_water, cut_places = 0.0, 0.0, 0, 0, 0
def in_cut(w, pn):
    """Is the stretch from place pn to the next in a cut (core/ways.gd, "cut"): a road down in the land, not a deck."""
    c = w.get("cut", False)
    return c is True or (isinstance(c, list) and any(lo <= pn and pn + 1 <= hi for lo, hi in c))
held = {(c[0], c[1]): w["level"] for w in m.get("waters", []) for c in w["cells"]}
for wn, pn, a, b in segs:
    w = ways[wn]
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    parts = max(1, int(length / 10.0))
    on_land = len(a) == 2 and len(b) == 2
    grade = abs(place_height(a) - place_height(b)) / length
    worst_grade = max(worst_grade, grade)
    if grade > 0.10:
        steep.append("%s place %d: 1 in %.0f" % (w["name"], pn, 1 / grade))
    for k in range(parts + 1):
        t = k / parts
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        ground = land(x, z)
        water = held.get((int(round(x / CELL)), int(round(z / CELL))), WATER)
        if on_land:
            if ground < water + 0.5:
                in_water.append("%s at (%.0f, %.0f): the land is %.1f" % (w["name"], x, z, ground))
        elif in_cut(w, pn):                  # down in the land between walls: under the land is what it is for
            if seg_height(a, b, t) < water + 0.5:
                in_water.append("%s at (%.0f, %.0f): the cut's floor is %.1f" % (w["name"], x, z, seg_height(a, b, t)))
        else:
            y = seg_height(a, b, t)
            if ground < water:
                over_water += 1
                if y < water + 1.5:
                    low_deck.append("%s at (%.0f, %.0f): the deck is %.1f" % (w["name"], x, z, y))
            if y < ground - 0.75:
                sunk.append("%s at (%.0f, %.0f): the deck is %.1f, the land %.1f" % (w["name"], x, z, y, ground))
    if on_land:
        nx, nz = -(b[1] - a[1]) / length, (b[0] - a[0]) / length
        hw = half_width(w)
        for t in (0.0, 0.5):
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            tilt = abs(land(x + nx * hw, z + nz * hw) - land(x - nx * hw, z - nz * hw))
            worst_tilt = max(worst_tilt, tilt)
            if tilt > 1.5:
                tilted.append("%s at (%.0f, %.0f): %.1f m across its %.1f m" % (w["name"], x, z, tilt, 2 * hw))
    deck_places += len(a) == 3 and not in_cut(w, pn)
    cut_places += len(a) == 3 and in_cut(w, pn)
check("a way on the land is on dry land (0.5 m or more above the water)", not in_water, few(in_water))
check("a bridge over water is 1.5 m or more above it", not low_deck and over_water > 0, few(low_deck) if low_deck else "%d samples over water" % over_water)
check("a deck is never under the land", not sunk, few(sunk) if sunk else "%d places with a height of their own; %d more in a cut" % (deck_places, cut_places))
check("no way is steeper than 1 in 10 from place to place", not steep, few(steep) if steep else "steepest 1 in %.0f" % (1 / max(worst_grade, 1e-9)))
check("the land is level across a way: no more than 1.5 m from edge to edge", not tilted, few(tilted) if tilted else "worst %.2f m" % worst_tilt)


# --- can it be driven? ---
group = {}
def find(k):
    while group.setdefault(k, k) != k:
        group[k] = group[group[k]]
        k = group[k]
    return k
for (wn, pn), others in joins.items():
    for on, _ in others:
        group[find(wn)] = find(on)
for (wn, pn), (on, _, _) in named.items():          # (item 707: a ramp's named join joins it to its motorway)
    group[find(wn)] = find(on)
groups = {}
for wn in range(len(ways)):
    groups.setdefault(find(wn), []).append(ways[wn]["name"])
biggest = max(groups.values(), key=len) if groups else []
apart_ways = [n for g in groups.values() if g is not biggest for n in g]
# A way that ends on street corners (a street bridge, Windows 32) is reached through the streets:
# with streets on the map this check is made below, once the streets are known.
ways_alone = (len(groups) == 1, few(apart_ways) if apart_ways else "%d ways in one net" % len(biggest))

# A town on a river's bank is joined over it (DEVLOG, Windows 30): a town is the ways named
# "<town>_street_..."; its centre is the place they share. If a river's middle passes within
# TOWN_RIVER m of that centre, one of the town's own ways ("<town>_...") must cross that river's
# middle on a deck (both places of the stretch over it have a height), and end on its far side.
TOWN_RIVER = 300.0
def crosses(a0, a1, b0, b1):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a0, a1, b0) * side(a0, a1, b1) < 0 and side(b0, b1, a0) * side(b0, b1, a1) < 0
towns = {}
for w in ways:
    if "_street_" in w["name"]:
        towns.setdefault(w["name"].split("_street_")[0], []).append(w)
unbridged, bridged = [], []
for town, streets_of in sorted(towns.items()):
    held = [set(tuple(p[:2]) for p in s["run"]) for s in streets_of]
    common = set.intersection(*held) if held else set()
    if not common:
        continue
    centre = next(iter(common))
    own = [w for w in ways if w["name"].startswith(town + "_")]
    for r in m.get("rivers", []):
        rr = r["run"]
        if min(math.hypot(centre[0] - p[0], centre[1] - p[1]) for p in rr) > TOWN_RIVER + 100.0 / 2:     # the river's places are about 100 m apart
            continue
        over = []
        for w in own:
            run = w["run"]
            for k in range(len(run) - 1):
                if len(run[k]) == 3 and len(run[k + 1]) == 3 and any(crosses(run[k], run[k + 1], rr[n], rr[n + 1]) for n in range(len(rr) - 1)):
                    over.append(w["name"])
                    break
        (bridged if over else unbridged).append("%s over %s%s" % (town, r["name"], (" by " + over[0]) if over else ""))
check("a town on a river's bank (its centre within %.0f m of the river's middle) has a road of its own over that river on a deck" % TOWN_RIVER,
      not unbridged, few(unbridged) if unbridged else (few(bridged) if bridged else "no town is on a river"))
sp = m.get("spawn", [0, 0, 0])
near = min(math.hypot(p[0] - sp[0], p[1] - sp[2]) for w in ways for p in w["run"]) if ways else 1e9
check("the spawn is by a way, 0.5 to 3 m above the ground (its y is metres above the ground: the game adds the land's height)",
      near < 150.0 and land(sp[0], sp[2]) is not None and 0.5 <= sp[1] <= 3.0, "%.0f m from the nearest place, %.1f m up" % (near, sp[1]))

# Item 838: a way whose two neighbouring places stand within 1 m of two neighbouring corners IS
# the street between them, not a second road beside it: core/ways.gd (_key_at) gives such a
# place the corner's own key, so the stretch has the street's key and is drawn once, as the way
# (ways.has(a, b)). The country's grid roads (row_*, col_*) run so through Oxgate's squares.
# --break=claimed treats them as two roads again.
# A place with a height of its own is the corner only if the corner is at that height, within
# core/ways.gd's HEIGHT_JOIN (0.05 m; a corner the map gives no height is the seabed, -6 m):
# a deck passing over a corner is not the street down there (item 838 run 2, Codex 952).
# --break=claimed-height takes any place over a corner as the corner, whatever its height.
HEIGHT_JOIN, SEABED = 0.05, -6.0
def _corner_at(p):
    c = (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5))
    if math.hypot(p[0] - cpos(c)[0], p[1] - cpos(c)[1]) > 1.0:
        return None
    if len(p) >= 3 and "CLAIMED-HEIGHT" not in _breaks:
        h = corner(*c)
        if abs(float(p[2]) - (SEABED if h is None else float(h))) > HEIGHT_JOIN:
            return None
    return c
_probe_c = next(iter(sorted(street_corners)), (0, 0))
_probe_h = SEABED if corner(*_probe_c) is None else float(corner(*_probe_c))
_probe = [(dh, _corner_at([cpos(_probe_c)[0], cpos(_probe_c)[1], _probe_h + dh])) for dh in (0.0, 0.04, -0.04, 0.06, 5.0)]
check("item 838: a place is a street's corner only within 0.05 m of the corner's height (core/ways.gd HEIGHT_JOIN): a deck over it is not the street",
      [c is not None for _, c in _probe] == [True, True, True, False, False] and _corner_at(cpos(_probe_c)) == _probe_c,
      "corner %s at %.2f m: %s" % (list(_probe_c), _probe_h, ", ".join("%+.2f m %s" % (dh, "the corner" if c else "not") for dh, c in _probe)))
claimed = set()                 # streets that are a way's own stretch: (corner, corner), sorted
if "CLAIMED" not in set(a.split("=", 1)[1].upper() for a in sys.argv[1:] if a.startswith("--break=")):
    for w in ways:
        run = w["run"] + (w["run"][:1] if w.get("closed") else [])
        for n in range(len(run) - 1):
            c0, c1 = _corner_at(run[n]), _corner_at(run[n + 1])
            if c0 and c1 and abs(c0[0] - c1[0]) + abs(c0[1] - c1[1]) == 1:
                claimed.add(tuple(sorted((c0, c1))))
if "OXGATE-STREET" in set(a.split("=", 1)[1].upper() for a in sys.argv[1:] if a.startswith("--break=")):
    # Item 838's fault: a street laid across another between corners in one of Oxgate's squares
    # ("cells"): a short way from 30 m inside one Oxgate square to 30 m inside its neighbour,
    # over the middle of the street between them. Read with the cells (as now), "a way meets a
    # street only at a corner" must FAIL; with --break=cells as well (the old reading, the grid
    # only), Oxgate has no streets for it to cross and that line passes without looking.
    ox_cells = {(int(c["at"][0]), int(c["at"][1])): str(c.get("block", "")) for c in cells_of_map if "oxgate" in str(c.get("block", ""))}
    pick = next(((i, j) for (i, j) in sorted(ox_cells) if (i + 1, j) in ox_cells and block_says(ox_cells[(i, j)])[0]
                 and tuple(sorted(((i + 1, j), (i + 1, j + 1)))) not in claimed), min(ox_cells))
    side_x, mid_z = (pick[0] + 0.5) * CELL, pick[1] * CELL
    fault = {"name": "oxgate_fault_street", "kind": "country", "lanes": 2, "speed": 20, "rank": 1, "run": [[side_x - 30.0, mid_z], [side_x + 30.0, mid_z]]}
    ways.append(fault)
    segs.append((len(ways) - 1, 0, fault["run"][0], fault["run"][1]))
    print("broken: a street from square %s to square %s (%s), across their street halfway between its corners" % (list(pick), [pick[0] + 1, pick[1]], listed.get(pick, "not read: the grid only")))

# --- J7: what the junction rule cannot make right is the map's fault (DEVLOG, iteration 135, Part 2) ---
# The cut (J3) makes any junction whose arms are far enough apart; it cannot make two arms that
# lie almost on each other (their corner point runs out to 150 m), except where one is a slip
# road parting from the road it joins (a one-way ramp: its nose is meant to be long). Nor can it
# make two junctions so close that their mouths overlap.
LEAST_ARMS = 30.0           # degrees between two neighbouring arms at one place
LEAST_APART = 20.0          # metres from a place to another way's place it does not share
ONE_HEIGHT = 3.0            # within this in height two things are at one height (J1, `_on_another`)
def arms_at(group):
    """[(degrees, who, slip)] of every arm leaving a meeting: each way's run to its place before
    and after, and the streets of the squares when the meeting is on a corner where they run."""
    out = []
    for (wn, pn) in group:
        w = ways[wn]
        run, n = w["run"], len(w["run"])
        p = run[pn]
        slip = w["kind"] == "ramp" and bool(w.get("one_way"))
        for k in (pn - 1, pn + 1):
            if not w.get("closed") and not 0 <= k < n:
                continue
            q = run[k % n]
            out.append((math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 360.0, w["name"], slip))
    p = ways[group[0][0]]["run"][group[0][1]]
    c = (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5))
    if c in street_corners and math.hypot(p[0] - cpos(c)[0], p[1] - cpos(c)[1]) <= 1.0:
        for d, step in ((0.0, (1, 0)), (90.0, (0, 1)), (180.0, (-1, 0)), (270.0, (0, -1))):
            st = tuple(sorted((c, (c[0] + step[0], c[1] + step[1]))))
            if st in streets and st not in claimed:
                out.append((d, "the street", False))
    return out

narrow, meetings, widest_least = [], 0, 1e9
done = set()
for start in sorted(set(joins) | {(wn, pn) for wn, w in enumerate(ways) for pn, p in enumerate(w["run"]) if on_street_corner(p) or (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5)) in street_corners}):
    if start in done:
        continue
    group = [start] + [o for o in joins.get(start, []) if o != start]
    done |= set(group)
    arms = sorted(arms_at(group))
    if len(arms) < 3:
        continue                # a way passing a corner where no street runs, or a way's own end: no junction
    meetings += 1
    for k in range(len(arms)):
        a, b = arms[k], arms[(k + 1) % len(arms)]
        gap = (b[0] - a[0]) % 360.0
        widest_least = min(widest_least, gap) if not (a[2] or b[2]) else widest_least
        if gap < LEAST_ARMS and not (a[2] or b[2]):
            p = ways[group[0][0]]["run"][group[0][1]]
            narrow.append("%s and %s at (%.0f, %.0f): %.0f degrees apart" % (a[1], b[1], p[0], p[1], gap))
check("J7: no two arms of a meeting are less than %.0f degrees apart, unless one is a one-way ramp (a slip road's nose)" % LEAST_ARMS,
      not narrow, few(narrow) if narrow else "%d meetings, the least angle without a slip %.0f degrees" % (meetings, widest_least if meetings else 0))

close, least_apart = [], 1e9
for (i, j), here in spots.items():
    for di in range(-int(LEAST_APART // 2.0) - 1, int(LEAST_APART // 2.0) + 2):
        for dj in range(-int(LEAST_APART // 2.0) - 1, int(LEAST_APART // 2.0) + 2):
            for a in here:
                for b in spots.get((i + di, j + dj), ()):
                    if a >= b or a[0] == b[0] or b in joins.get(a, ()):
                        continue
                    if is_roundabout(ways[b[0]]) and any(o[0] == b[0] for o in joins.get(a, ())) or is_roundabout(ways[a[0]]) and any(o[0] == a[0] for o in joins.get(b, ())):
                        continue        # (item 647) a road that meets a roundabout is near the ring's other places by its nature
                    pa, pb = ways[a[0]]["run"][a[1]], ways[b[0]]["run"][b[1]]
                    d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                    if d <= 1.0 or d >= LEAST_APART or abs(place_height(pa) - place_height(pb)) > ONE_HEIGHT:
                        continue
                    if any(o[0] == b[0] and abs(o[1] - b[1]) <= 1 for k in (a[1] - 1, a[1], a[1] + 1) for o in joins.get((a[0], k), ())):
                        continue    # the two are each one place along from a meeting of their two ways: one junction's arms (J7's angle rule judges those), not two junctions
                    if any(ways[x[0]]["kind"] == "ramp" and ways[x[0]].get("one_way") for x in (a, b)) and any(
                            o[0] == b[0] and math.hypot(ways[k[0]]["run"][k[1]][0] - pa[0], ways[k[0]]["run"][k[1]][1] - pa[1]) <= 150.0
                            for k, others in joins.items() if k[0] == a[0] for o in others):
                        continue    # a slip road beside the road it parts from, within 150 m of where they meet: its nose (J3), meant to be long
                    least_apart = min(least_apart, d)
                    close.append("%s place %d and %s place %d: %.1f m" % (ways[a[0]]["name"], a[1], ways[b[0]]["name"], b[1], d))
check("J7: no place is nearer than %.0f m to a place of another way at one height (within %.0f m) that it does not share" % (LEAST_APART, ONE_HEIGHT),
      not close, few(close) if close else ("the nearest such %.1f m" % least_apart if least_apart < 1e9 else "none nearer than %.0f m" % LEAST_APART))


def seg_dist(p, a, b):
    """How far p is from the piece of line a-b, and how far along it (0 to 1)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dz * dz
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t), t

street_near = {}                # 100 m square of the world -> streets near it
for st in streets:
    a, b = cpos(st[0]), cpos(st[1])
    for i in range(int(math.floor(min(a[0], b[0]) / CELL)) - 1, int(math.floor(max(a[0], b[0]) / CELL)) + 1):
        for j in range(int(math.floor(min(a[1], b[1]) / CELL)) - 1, int(math.floor(max(a[1], b[1]) / CELL)) + 1):
            street_near.setdefault((i, j), []).append(st)

def near_corner(p, most=1.0):
    c = (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5))
    return math.hypot(p[0] - cpos(c)[0], p[1] - cpos(c)[1]) <= most

# The blocks a way runs through by design, as the map's own list has them ("carry_ways" in
# tools/map_sections.json: the ferry landings on the water, under the ring's bridge at Coldacre;
# the square of Oxgate's Main that Market Road comes in over, whose builder measures the road
# against every building on it, Windows 720; and the rest that list names). tools/check_section.py's
# B1 leaves them out by that list; a block may also say so itself, "ways_through": true. Before,
# only the block's own word was read here, so the two crossings above were red though the map
# lists them. --break=carry reads the block's word alone again.
CARRY_WAYS = set()
if "CARRY" not in _breaks:
    _sections = os.path.join(HERE, "map_sections.json")
    if os.path.exists(_sections):
        CARRY_WAYS = set(json.load(open(_sections, encoding="utf-8")).get("carry_ways", []))
carried_here = sorted({b for b in listed.values() if b in CARRY_WAYS})
inside, along, met_off, crossed_off = [], [], [], []
for wn, pn, a, b in segs:
    w = ways[wn]
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    parts = max(1, int(math.ceil(length / 5.0)))
    run_along = 0.0
    for k in range(parts + 1):
        x, z = a[0] + (b[0] - a[0]) * k / parts, a[1] + (b[1] - a[1]) * k / parts
        sq = (int(round(x / CELL)), int(round(z / CELL)))
        if sq in listed and not says[listed[sq]][1] and listed[sq] not in CARRY_WAYS:
            fx, fz = x - sq[0] * CELL, z - sq[1] * CELL
            if CELL / 2 - max(abs(fx), abs(fz)) > 8.0:
                inside.append("%s in square %s at (%.0f, %.0f)" % (w["name"], list(sq), x, z))
        close = any(seg_dist((x, z), cpos(st[0]), cpos(st[1]))[0] < 2.0 for st in street_near.get((int(math.floor(x / CELL)), int(math.floor(z / CELL))), ()) if st not in claimed)
        run_along = run_along + length / parts if close else 0.0
        if run_along > 20.0:
            along.append("%s at (%.0f, %.0f)" % (w["name"], x, z))
            run_along = -1e9
    for st in street_near.get((int(math.floor(a[0] / CELL)), int(math.floor(a[1] / CELL))), ()):
        c0, c1 = cpos(st[0]), cpos(st[1])
        d, _ = seg_dist(a, c0, c1)
        if d < 9.0 and not near_corner(a):
            met_off.append("%s place %d, %.1f m from a street" % (w["name"], pn, d))
            break
    seen_cross = set()
    for i in range(int(math.floor(min(a[0], b[0]) / CELL)), int(math.floor(max(a[0], b[0]) / CELL)) + 1):
        for j in range(int(math.floor(min(a[1], b[1]) / CELL)), int(math.floor(max(a[1], b[1]) / CELL)) + 1):
            for st in street_near.get((i, j), ()):
                if st in seen_cross:
                    continue
                seen_cross.add(st)
                hit = None
                c0, c1 = cpos(st[0]), cpos(st[1])
                r, q = (b[0] - a[0], b[1] - a[1]), (c1[0] - c0[0], c1[1] - c0[1])
                den = r[0] * q[1] - r[1] * q[0]
                if abs(den) > 1e-9:
                    wx, wz = c0[0] - a[0], c0[1] - a[1]
                    t, u = (wx * q[1] - wz * q[0]) / den, (wx * r[1] - wz * r[0]) / den
                    if 0 <= t <= 1 and 0 <= u <= 1:
                        hit = (a[0] + r[0] * t, a[1] + r[1] * t)
                if hit and not near_corner(hit):
                    crossed_off.append("%s crosses the street %s-%s at (%.0f, %.0f)" % (w["name"], list(st[0]), list(st[1]), hit[0], hit[1]))
# the last place of each open run
for w in ways:
    if not w.get("closed"):
        p = w["run"][-1]
        for st in street_near.get((int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))), ()):
            d, _ = seg_dist(p, cpos(st[0]), cpos(st[1]))
            if d < 9.0 and not near_corner(p):
                met_off.append("%s's last place, %.1f m from a street" % (w["name"], d))
                break
check("no way's middle line goes inside a listed square (more than 8 m in from every side)", not inside, few(inside) if inside else "%d squares listed, those of %d blocks left out as carrying a way by design (carry_ways, tools/map_sections.json)" % (len(listed), len(carried_here)))
check("no stretch of a way lies along a side of a listed square or a step of a main road", not along, few(along) if along else "%d sides of street" % len(streets))
check("a way meets a street only at a corner: a place within 9 m of a street is within 1 m of a corner, and no stretch crosses a street anywhere else",
      not met_off and not crossed_off, few(met_off + crossed_off))

motor_segs = [(a, b) for wn, pn, a, b in segs if ways[wn]["kind"] == "motorway"]
ramp_runs = [w for w in ways if w["kind"] == "ramp"]
near_motor, near_ramp, low_corner, step_corner = [], [], [], []
least_m, least_r = 1e9, 1e9
for c in sorted(street_corners):
    p = cpos(c)
    dm = min([seg_dist(p, a, b)[0] for a, b in motor_segs] or [1e9])
    least_m = min(least_m, dm)
    if dm <= 120.0:
        near_motor.append("corner %s, %.0f m" % (list(c), dm))
    for w in ramp_runs:
        if any(math.hypot(e[0] - p[0], e[1] - p[1]) <= 1.0 for e in (w["run"][0], w["run"][-1])):
            continue
        run = w["run"]
        dr = min(seg_dist(p, run[n], run[n + 1])[0] for n in range(len(run) - 1))
        least_r = min(least_r, dr)
        if dr <= 20.0:
            near_ramp.append("corner %s, %.0f m from %s" % (list(c), dr, w["name"]))
    h = corner(c[0], c[1])
    if h is None or h < WATER + 1.5:
        low_corner.append("corner %s at %s" % (list(c), h))
    for o in ((c[0] + 1, c[1]), (c[0], c[1] + 1)):
        if o in street_corners and h is not None and corner(*o) is not None and abs(corner(*o) - h) > 10.0:
            step_corner.append("corners %s and %s" % (list(c), list(o)))
check("every corner of a listed square or a main road is more than 120 m from a motorway's middle line, and more than 20 m from a ramp that does not end on it",
      not near_motor and not near_ramp, few(near_motor + near_ramp) if (near_motor or near_ramp) else "%d corners; the least %.0f m and %.0f m" % (len(street_corners), least_m, least_r))
check("every such corner is 1.5 m or more above the water, and no two neighbours differ by more than 10 m", not low_corner and not step_corner, few(low_corner + step_corner))
# The canal and the levees (Windows 32, over the main river to the west). A canal is a line of
# corners under the water, open to a river at both ends; the levees are corners raised beside
# the main river where the city stands, so the bank there is higher than the land behind it.
for cn in m.get("canals", []):
    cs = [(round(x / CELL + 0.5), round(z / CELL + 0.5)) for x, z in cn["run"]]
    dry_c = ["corner %s at %s" % (list(c), corner(*c)) for c in cs if corner(*c) is None or corner(*c) >= WATER]
    def opens(c):
        return any(corner(c[0] + di, c[1] + dj) is not None and corner(c[0] + di, c[1] + dj) <= -3.0
                   for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    shut = [("its %s end, corner %s" % (end, list(c))) for end, c in (("first", cs[0]), ("last", cs[-1])) if not opens(c)]
    gaps = ["corners %s and %s" % (list(a_), list(b_)) for a_, b_ in zip(cs, cs[1:]) if abs(a_[0] - b_[0]) + abs(a_[1] - b_[1]) != 1]
    check("the %s is water all along its corners, unbroken, and open to a river at both ends" % cn["name"], not dry_c and not shut and not gaps,
          few(dry_c + shut + gaps) if (dry_c or shut or gaps) else "%d corners, %g m deep" % (len(cs), -min(corner(*c) for c in cs)))
main_r = [r for r in m.get("rivers", []) if r["name"] == "main"]
if m.get("canals") and main_r:
    run = main_r[0]["run"]
    high = 0
    for (i, j) in [(i, j) for i in range(-20, 0) for j in range(-14, 1)]:
        p = cpos((i, j))
        d = min(seg_dist(p, run[n], run[n + 1])[0] for n in range(len(run) - 1))
        if 75.0 < d <= 175.0 and corner(i, j) is not None and corner(i, j) >= 4.5:
            high += 1
    check("levees stand beside the main river where the city meets it: 20 or more corners 75 to 175 m from its middle are 4.5 m or higher",
          high >= 20, "%d corners" % high)
# Every street can be driven to (Windows 20, the north side): the streets and the ways are one
# net, joined where a way's place is on a corner. A district whose streets touch neither the
# rest nor a way would be built and never reached by road.
s_group = {}
def s_find(k):
    while s_group.setdefault(k, k) != k:
        s_group[k] = s_group[s_group[k]]
        k = s_group[k]
    return k
for a, b in streets:
    s_group[s_find(("c",) + a)] = s_find(("c",) + b)
for w in ways:
    for p in w["run"]:
        if near_corner(p):
            c = (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5))
            s_group[s_find(("c",) + c)] = s_find(("w", w["name"]))
    for p in w["run"]:
        s_group[s_find(("p", round(p[0], 1), round(p[1], 1)))] = s_find(("w", w["name"]))
for (wn, pn), (on, _, _) in named.items():          # (item 707)
    s_group[s_find(("w", ways[wn]["name"]))] = s_find(("w", ways[on]["name"]))
if not streets:
    check("every way can be reached from every other", *ways_alone)
else:
    names_now = [w["name"] for w in ways]
    home = s_find(("w", "circle" if "circle" in names_now else names_now[0]))
    cut_off = sorted(c for c in street_corners if s_find(("c",) + c) != home)
    apart_ways = [w["name"] for w in ways if s_find(("w", w["name"])) != home]
    check("every way can be reached from every other, by ways or through the streets", not apart_ways,
          few(apart_ways) if apart_ways else "%d ways in one net (%s by ways alone)" % (len(ways), "all" if ways_alone[0] else "not all"))
    check("every street corner can be reached by road: the streets and the ways are one net", not cut_off,
          few(["corner %s" % list(c) for c in cut_off]) if cut_off else "%d corners" % len(street_corners))

# In and out from every direction (Windows 21, the bridges): a short drive takes a car from
# each carriageway of each motorway that passes the city into its streets, and from its streets
# onto each carriageway going away. Routes follow one-way runs, and a ramp is reached only from
# the carriageway it leaves (it sets off along it, a few degrees to the side) and joins only the
# one it runs with. A city reached only by a long detour (round by the ring, say) fails.
ROUTE_FROM, ROUTE_MOST = 2000.0, 5000.0     # start (or end) this far from the circle; a route longer than this is a detour
if streets and "circle" in [w["name"] for w in ways]:
    import heapq
    centre_run = [w for w in ways if w["name"] == "circle"][0]["run"]
    centre = (sum(p[0] for p in centre_run) / len(centre_run), sum(p[1] for p in centre_run) / len(centre_run))

    def heading(a, b):
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)

    def nodes_at(wn, pn):
        return [(wn, pn, 1)] + ([] if ways[wn].get("one_way") else [(wn, pn, -1)])

    def way_heading(wn, pn, d):
        """Which way a car on way wn, going d (1 along the run, -1 against it), is heading at place pn."""
        run = ways[wn]["run"]
        n = len(run)
        closed = ways[wn].get("closed")
        a = run[pn - 1] if pn > 0 else (run[-1] if closed else run[pn])
        b = run[pn + 1] if pn < n - 1 else (run[0] if closed else run[pn])
        h = heading(a, b)
        return (h[0] * d, h[1] * d)

    graph = {}
    def edge(a, b, cost):
        graph.setdefault(a, []).append((b, cost))
    for wn, w in enumerate(ways):
        run, n = w["run"], len(w["run"])
        for pn in range(n - (0 if w.get("closed") else 1)):
            qn = (pn + 1) % n
            L = math.hypot(run[qn][0] - run[pn][0], run[qn][1] - run[pn][1])
            edge((wn, pn, 1), (wn, qn, 1), L)
            if not w.get("one_way"):
                edge((wn, qn, -1), (wn, pn, -1), L)
        for pn, p in enumerate(run):
            if near_corner(p) and (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5)) in street_corners:
                for nd in nodes_at(wn, pn):
                    edge(nd, "city", 0.0)
                    edge("city", nd, 0.0)
    for (wn, pn), others in joins.items():
        for on, opn in others:
            for a in nodes_at(wn, pn):
                for b in nodes_at(on, opn):
                    if ways[wn]["kind"] == "motorway" or ways[on]["kind"] == "motorway":
                        # a carriageway and a ramp: only where the ramp runs the same way as the carriageway
                        ha, hb = way_heading(wn, pn, a[2]), way_heading(on, opn, b[2])
                        if ha[0] * hb[0] + ha[1] * hb[1] <= 0.5:
                            continue
                    edge(a, b, 0.0)
    for (wn, pn), (on, opn, side) in named.items():   # (item 707) a named join: from the carriageway on its side onto an exit, from an entrance onto it
        if pn == 0:
            edge((on, opn, side), (wn, pn, 1), 0.0)
        else:
            edge((wn, pn, 1), (on, opn, side), 0.0)

    def drive(start, goal):
        best = {start: 0.0}
        todo = [(0.0, 0, start)]
        tie = 0
        while todo:
            c, _, nd = heapq.heappop(todo)
            if nd == goal:
                return c
            if c > best.get(nd, 1e18) or c > ROUTE_MOST * 3:
                continue
            for nx, k in graph.get(nd, ()):
                if c + k < best.get(nx, 1e18):
                    best[nx] = c + k
                    tie += 1
                    heapq.heappush(todo, (c + k, tie, nx))
        return None

    def compass(p):
        a = math.degrees(math.atan2(-(p[1] - centre[1]), p[0] - centre[0])) % 360
        return ["east", "north", "west", "south"][int(((a + 45) % 360) // 90)]

    routes, bad_routes = [], []
    for wn, w in enumerate(ways):
        if w["kind"] != "motorway" or w.get("closed"):
            continue
        run = w["run"]
        far = [math.hypot(p[0] - centre[0], p[1] - centre[1]) for p in run]
        k0 = far.index(min(far))
        if far[k0] > 1000.0:
            continue                    # it does not pass the city
        before = [k for k in range(k0) if far[k] >= ROUTE_FROM]
        after = [k for k in range(k0 + 1, len(run)) if far[k] >= ROUTE_FROM]
        if not before or not after:
            continue
        up, down = before[-1], after[0]
        for d in (1, -1):
            come, go = (up, down) if d == 1 else (down, up)
            for label, a, b, at in (("in from the %s" % compass(run[come]), (wn, come, d), "city", run[come]),
                                    ("out to the %s" % compass(run[go]), "city", (wn, go, d), run[go])):
                L = drive(a, b)
                said = "%s on %s %s" % (label, w["name"], "%.1f km" % (L / 1000) if L is not None else "no way")
                routes.append(said)
                if L is None or L > ROUTE_MOST:
                    bad_routes.append(said)
    check("the city can be entered from each carriageway of each motorway that passes it, and left onto each, within %.0f km of driving from %.0f km out" % (ROUTE_MOST / 1000, ROUTE_FROM / 1000),
          bool(routes) and not bad_routes, few(bad_routes, 8) if bad_routes else "; ".join(routes))

if listed:
    sq = (int(round(sp[0] / CELL)), int(round(sp[2] / CELL)))
    sides = [abs(sp[0] - (sq[0] - 0.5) * CELL), abs(sp[0] - (sq[0] + 0.5) * CELL), abs(sp[2] - (sq[1] - 0.5) * CELL), abs(sp[2] - (sq[1] + 0.5) * CELL)]
    off_way = min(seg_dist((sp[0], sp[2]), a, b)[0] for wn, pn, a, b in segs)
    # Since the PC's item 314 (walaby, 2026-12-08: "set this as the spawn in location") a map may put
    # the spawn in the garden of one of its homes: then it must be in that home's square, 5 m or more
    # in from the square's edges (inside the plot, off the pavement), and more than 15 m from every
    # way. A map whose spawn is in no home's square keeps the pavement rule (item 384, Windows 221).
    home = [h for h in m.get("homes", []) if "home" in h and
            (int(round(h["at"][0] / CELL)), int(round(h["at"][1] / CELL))) == sq]
    if home:
        check("the spawn is in a home's garden: in the square of %s, 5 m or more in from its edges, and more than 15 m from every way" % home[0]["id"],
              min(sides) >= 5.0 and off_way > 15.0, "square %s, %.1f m in from its edge, %.0f m from a way" % (list(sq), min(sides), off_way))
    else:
        check("the spawn is on a pavement: in a listed square, 7.7 to 10.4 m from one of its streets, and more than 15 m from every way",
              sq in listed and 7.7 <= min(sides) <= 10.4 and off_way > 15.0, "square %s%s, %.1f m from its street, %.0f m from a way" % (list(sq), "" if sq in listed else " (not listed)", min(sides), off_way))

# The four axes come into the circle (Windows 37): every main road that ends on a corner 100 m
# from the circle's middle, square to it, is carried on by a way from that corner (within 1 m)
# to one of the circle's own places (within 1 m), and there are four such axes.
if "circle" in [w["name"] for w in ways]:
    c_run = [w for w in ways if w["name"] == "circle"][0]["run"]
    c_mid = (sum(p[0] for p in c_run) / len(c_run), sum(p[1] for p in c_run) / len(c_run))
    axis_ends = []
    for entry in m.get("main_roads", []):
        for i, j in (entry["run"][0], entry["run"][-1]):
            x, z = cpos((i, j))
            dx, dz = x - c_mid[0], z - c_mid[1]
            if abs(math.hypot(dx, dz) - CELL) < 2.0 and min(abs(dx), abs(dz)) < 2.0:
                axis_ends.append((x, z))
    def near(p, q): return math.hypot(p[0] - q[0], p[1] - q[1]) <= 1.0
    loose = ["(%.0f, %.0f)" % e for e in axis_ends
             if not any(any(near(p, e) for p in w["run"]) and any(near(p, q) for p in w["run"] for q in c_run)
                        for w in ways if w["name"] != "circle")]
    check("the four axes come into the circle: each main road ending 100 m from its middle is carried on to a place of the circle by a way",
          len(axis_ends) == 4 and not loose, "%d axis ends; not carried on: %s" % (len(axis_ends), few(loose) if loose else "none"))

# --- the bridge rule (DEVLOG, iteration 135, Part 3: B1 to B5) ---
# Heights are above the water under the place: the sea and rivers (corners under WATER), or a
# "waters" level. The game rolls open country up to 2.5 m from the file's corners, so the file
# asks 2.0 m where the game asks 1.5 m of a road on the land (B1).
B1_FILE, B2_LEAST, B3_END, B3_LAND, B3_BACK, B4_CROWN, B4_SPAN, B5_GRADE = 2.0, 1.5, 3.0, 1.0, 10.0, 4.5, 30.0, 1.0 / 12.0

_levels = {(c[0], c[1]): w["level"] for w in m.get("waters", []) for c in w["cells"]}
def water_at(x, z):
    return _levels.get((int(round(x / CELL)), int(round(z / CELL))), WATER)

def wet(x, z):
    g = land(x, z)
    return g is not None and g < water_at(x, z)

_RING = [(math.cos(a * math.pi / 8), math.sin(a * math.pi / 8)) for a in range(16)]
def water_within(x, z, r):
    """The distance to the nearest water within r (in steps of 2.5 m), or None."""
    if wet(x, z):
        return 0.0
    d = 2.5
    while d <= r + 1e-6:
        if any(wet(x + c * d, z + s * d) for c, s in _RING):
            return d
        d += 2.5
    return None

b1_low, b3_bad, b4_bad, b5_bad = [], [], [], []
b1_samples, wet_decks, b1_least = 0, 0, 1e9
for wn, pn, a, b in segs:
    w = ways[wn]
    if len(a) == 3 and len(b) == 3:
        continue                                    # a deck: B3 and B4 below
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, nz = -(b[1] - a[1]) / length, (b[0] - a[0]) / length
    hw = half_width(w)
    parts = max(1, int(length / 5.0))
    for k in range(parts + 1):
        t = k / parts
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if water_within(x, z, 30.0 + hw) is None:
            continue
        b1_samples += 1
        for off in (0.0, hw, -hw):              # the middle and both carriageway edges
            px, pz = x + nx * off, z + nz * off
            # on a bank (one end with a height) the game shapes the land to the road's line
            y = seg_height(a, b, t) if len(a) != len(b) else land(px, pz)
            if y is None or water_within(px, pz, 30.0) is None:
                continue
            b1_least = min(b1_least, y - water_at(px, pz))
            if y < water_at(px, pz) + B1_FILE:
                b1_low.append("%s at (%.0f, %.0f): %.1f m above the water" % (w["name"], px, pz, y - water_at(px, pz)))
                break
    if len(a) != len(b):                             # B5: an approach, from an abutment to the land
        grade = abs(place_height(a) - place_height(b)) / length
        if grade > B5_GRADE + 1e-6:
            b5_bad.append("%s place %d: 1 in %.1f" % (w["name"], pn, 1 / grade))
check("B1: a way on the land within 30 m of water is %.1f m or more above it, middle and both edges (1.5 m in the game, which rolls)" % B1_FILE,
      not b1_low, few(b1_low) if b1_low else "%d samples near water, the least %.1f m" % (b1_samples, b1_least if b1_samples else 0))
# B2: a street of the squares never crosses water on the ground: every side of a listed square,
# along its whole length (the land between two corners is a straight line on the side).
b2_low, b2_sides = [], 0
for c in sorted(street_corners):
    for o in ((c[0] + 1, c[1]), (c[0], c[1] + 1)):
        if o not in street_corners:
            continue
        b2_sides += 1
        p, q = cpos(c), cpos(o)
        for k in range(21):
            x, z = p[0] + (q[0] - p[0]) * k / 20, p[1] + (q[1] - p[1]) * k / 20
            g = land(x, z)
            if g is None or g < water_at(x, z) + B2_LEAST:
                b2_low.append("the side %s to %s at (%.0f, %.0f): %s" % (list(c), list(o), x, z, "off the map" if g is None else "%.1f m above the water" % (g - water_at(x, z))))
                break
check("B2: every side of a listed square is %.1f m or more above the water all along (what crosses water is a deck)" % B2_LEAST,
      not b2_low and b2_sides > 0, few(b2_low) if b2_low else "%d sides" % b2_sides)
# B3, B4: a deck over water. A deck is a stretch of places with a height of their own.
for wn, w in enumerate(ways):
    run = w["run"]
    n = len(run)
    pn = 0
    while pn < n:
        if len(run[pn]) != 3:
            pn += 1
            continue
        e = pn
        while e + 1 < n and len(run[e + 1]) == 3:
            e += 1
        deck = run[pn:e + 1]
        pn = e + 1
        if len(deck) < 2:
            continue
        samples = []                                 # (distance along, x, z, height, wet)
        along = 0.0
        for k in range(len(deck) - 1):
            p, q = deck[k], deck[k + 1]
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            parts = max(1, int(L / 2.5))
            for j in range(parts + (1 if k == len(deck) - 2 else 0)):
                t = j / parts
                x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                samples.append((along + L * t, x, z, p[2] + (q[2] - p[2]) * t, wet(x, z)))
            along += L
        if not any(s[4] for s in samples):
            continue                                 # over a road, not water
        wet_decks += 1
        where = "%s places %d to %d" % (w["name"], pn - len(deck), pn - 1)
        for end in (deck[0], deck[-1]):              # B3: the abutments
            wl = water_at(end[0], end[1])
            g = land(end[0], end[1])
            back = water_within(end[0], end[1], B3_BACK - 2.5)
            if end[2] < wl + B3_END - 0.05 or g is None or g < wl + B3_LAND - 0.05 or back is not None:
                b3_bad.append("%s, the end at (%.0f, %.0f): %.1f m up, land %s, water %s" % (where, end[0], end[1], end[2] - wl,
                              "?" if g is None else "%.1f" % (g - wl), "%.1f m off" % back if back is not None else "10 m or more off"))
        lowest_end = min(deck[0][2], deck[-1][2])
        under = [s for s in samples if s[3] < lowest_end - 0.05]
        if under:
            s = under[0]
            b4_bad.append("%s at (%.0f, %.0f): %.1f, under its ends (%.1f)" % (where, s[1], s[2], s[3], lowest_end))
        k = 0                                        # each water under it: the middle half 4.5 m up when 30 m or more across
        while k < len(samples):
            if not samples[k][4]:
                k += 1
                continue
            j = k
            while j + 1 < len(samples) and samples[j + 1][4]:
                j += 1
            s0, s1 = samples[k][0], samples[j][0]
            if s1 - s0 >= B4_SPAN:
                mid = [s for s in samples[k:j + 1] if s0 + (s1 - s0) / 4 <= s[0] <= s1 - (s1 - s0) / 4]
                low = [s for s in mid if s[3] < water_at(s[1], s[2]) + B4_CROWN - 0.05]
                if low:
                    s = min(low, key=lambda s: s[3])
                    b4_bad.append("%s at (%.0f, %.0f): %.1f m over %.0f m of water" % (where, s[1], s[2], s[3] - water_at(s[1], s[2]), s1 - s0))
            k = j + 1
check("B3: a deck's two ends over water are %.1f m or more above it, on land %.1f m or more above it, %.0f m or more back from it" % (B3_END, B3_LAND, B3_BACK),
      not b3_bad and wet_decks > 0, few(b3_bad) if b3_bad else "%d decks over water" % wet_decks)
check("B4: a deck is never lower than its ends, and over the middle half of water 30 m or more across it is %.1f m or more above it" % B4_CROWN,
      not b4_bad and wet_decks > 0, few(b4_bad) if b4_bad else "%d decks over water" % wet_decks)
check("B5: an approach (one end with a height, one on the land) is no steeper than 1 in 12", not b5_bad, few(b5_bad))
# The game takes a place within 1 m of a corner of the squares as that corner, at the corner's
# own height (core/ways.gd, _key and _ready_seg), whatever height the place gives: so a deck's
# place on a corner is pulled down to the land, or into a canal (the west bridges, seen in a
# window in the Windows entry of the bridge rule).
on_corner_deck = []
for w in ways:
    for pn, p in enumerate(w["run"]):
        if len(p) != 3:
            continue
        c = (round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5))
        if math.hypot(p[0] - (c[0] - 0.5) * CELL, p[1] - (c[1] - 0.5) * CELL) <= 1.0 and corner(*c) is not None and abs(corner(*c) - p[2]) > 0.5:
            on_corner_deck.append("%s place %d at %s: %.1f, the corner %.1f" % (w["name"], pn, p[:2], p[2], corner(*c)))
check("a place with a height of its own is not on a corner of the squares unless the corner is at that height (the game takes the corner's)", not on_corner_deck, few(on_corner_deck))

for line in lines:
    print(line)
print("%s: %d ways, %d places, %d checks, %d failed" % (os.path.basename(path), len(ways), count, len(lines), len(failed)))
print("WAYS: %s" % ("PASS" if not failed else "FAIL"))
sys.exit(1 if failed else 0)
