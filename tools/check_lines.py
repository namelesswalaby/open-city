"""Checks the "lines" of a map file (railways under and over the land: DEVLOG, Iteration 228,
the metro, Part 3) against the rules of their kind's file, mods/<mod>/lines/<kind>.json, and
the land, the water and the ways of the same map. Plain Python, reading only the files, so
the PC's map scripts run it with no Godot (as tools/check_ways.py).

Run:  python tools/check_lines.py [mods/base/maps/region.json] [--break=NAME]
Ends with "CHECK_LINES: PASS" or "CHECK_LINES: FAIL" (and exits 1). A map with no "lines"
passes, saying so.

Each rule's line begins with its name, so a made fault is refused by name:
  read      every line has a name, a kind with a file, a lie of open/deck/under spans that
            covers its run in order, stations at places of the run
  height    every place has its height, the rail's floor (a line never lies on the land by default)
  slope     no stretch steeper than the kind's "steepest" (4 in 100)
  bend      no bend tighter than the kind's "tightest_bend" (150 m), the circle through each
            three places in a row
  station   each station stands on "station_straight" (80 m) of the line straight and level
  water     the floor is "above_water" (0.5 m) over the water at every place and half way
            between, out of a sealed bore (M2, lowered by item 354: an "under" stretch is a sealed
            box, and may run below the water, under a river, held by "cover" under the bed; a place
            is in the bore when the stretches on both its sides lie under, so a portal keeps the margin)
  cover     under: the land is the kind's "cover" (0.8 m) over the box's roof at every 2 m
            of the box's whole width, every 2 m along
  lore      every line of the map has its entry in the map's lore (mods/<mod>/lore/*.json whose
            "map" is this map, "lines"), with the same name, and the same stations under the
            same names, in the same order, so the map, the signs and the radio say one thing
            (DEVLOG, Iteration 228, P5; mods/base/lore/README.md)
  crossing  no way meets a line on the level: a way over an open or deck stretch is
            "road_clear" (5 m) above its floor, a line on a deck is that over the way under
            it with its "deck_depth"; a way over an under stretch is over the box's roof
  portal    a portal (a place where an under stretch meets an open or deck one) lies more than
            PORTAL_CLEAR (core/ways.gd's BLEND, 8 m, + 4 m) past the outer edge of every way (its
            lanes, median, parking, shoulder, kerb and pavement, mods/base/ways/ways_look.json) and
            of every square's street (7 m each side of a side of a listed square or a main road):
            the box runs on under the road and the headwall comes out on clear ground (walaby,
            2026-12-11 06:33; item 461)
The land is the map's heights with its "earthworks" levels on them (core/earthworks.gd, rule 2: cut,
fill and set; its ramps and bare share are not read), so a fill over a box counts as its cover.
Said, not failed (step L2): "deck", a way's stretch on the land reaching into an open stretch's
bed or its level shelf (the trench there is filled by the road's ground).
Not judged yet, each said: a stair's mouth clear of the buildings in its square, and a
station's height against its scene's "drop" (step L4 makes the markers); no block's building
within a cut's wall (step L2 lays the open stretches in their cut).

--break=NAME spoils, in memory, the first line of the map (or its land or water) so that the
rule of that name must fail; run on a map that has a line (tools/lines.gd writes one):
  height   the middle place of the line loses its height
  water    the water stands 0.5 m above the line's lowest floor out of its bores
  bend     the middle place of an open span is moved sideways to make a bend of 80 m
  cover    the land's corner nearest the middle of an under span is lowered to leave 0.3 m
           of cover at the least
  road     a way crosses the middle of an open span on the level (refused as "crossing")
  lore     the first station of the line is renamed in the map (refused as "lore")
  portal   a way is laid across the first portal of the map, on the land (refused as "portal")
"""
import glob, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
BREAKS = ("height", "water", "bend", "cover", "road", "lore", "portal")
PORTAL_CLEAR = 8.0 + 4.0        # metres past a road's outer edge: core/ways.gd's BLEND + 4 (item 461)
SQUARE_STREET_HALF = 7.0        # core/square.gd's ROAD_HALF
LIES = ("open", "deck", "under")
NEEDED = ("box", "cover", "above_water", "steepest", "tightest_bend", "station_straight", "road_clear", "deck_depth",
          "cars", "headway", "speed", "dwell", "tail", "track_apart")
NEEDED_BOX = ("inside_width", "clear", "wall", "roof")

args = [a for a in sys.argv[1:] if not a.startswith("--")]
breaks = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")]
for b in breaks:
    if b not in BREAKS:
        print("unknown --break=%s (one of %s)" % (b, ", ".join(BREAKS)))
        sys.exit(2)
path = args[0] if args else os.path.join(ROOT, "mods", "base", "maps", "region.json")
m = json.load(open(path, encoding="utf-8"))
CELL = float(m.get("cell_size", 100))
WATER = float(m.get("water_level", 0))
out, failed = [], []


def check(name, what, ok, detail=""):
    out.append("%s  %-9s %s%s" % ("ok  " if ok else "FAIL", name, what, (": " + detail) if detail else ""))
    if not ok:
        failed.append(name)


def skip(name, what, why):
    out.append("skip  %-9s %s: %s" % (name, what, why))


def few(items, most=4):
    items = list(items)
    return "; ".join(items[:most]) + (" (and %d more)" % (len(items) - most) if len(items) > most else "")


# --- the kinds: every mod's lines/<kind>.json; a file with "id" replaces another whole ---
kinds = {}
for mod_dir in sorted(glob.glob(os.path.join(ROOT, "mods", "*")), key=lambda d: (os.path.basename(d) != "base", d)):
    for f in sorted(glob.glob(os.path.join(mod_dir, "lines", "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        kid = str(d.get("id", "%s:%s" % (os.path.basename(mod_dir), os.path.splitext(os.path.basename(f))[0])))
        kinds[kid] = d


def kind_of(k):
    if k in kinds:
        return k
    found = ""
    for kid in kinds:
        if kid.split(":", 1)[-1] == k:
            found = kid
    return found


short = []
for kid, d in kinds.items():
    lack = [k for k in NEEDED if k not in d] + ["box." + k for k in NEEDED_BOX if k not in d.get("box", {})]
    if lack:
        short.append("%s lacks %s" % (kid, ", ".join(lack)))
check("read", "every kind's file holds every number of the form", bool(kinds) and not short,
      few(short) if short else "%d kinds: %s" % (len(kinds), ", ".join(sorted(kinds))))

# --- the land and the water ---
first = m["heights"]["origin"]
rows = m["heights"]["rows"]
lowered = {}        # (i, j) -> metres taken off a corner by --break=cover


def corner(i, j):
    r, c = j - first[1], i - first[0]
    if 0 <= r < len(rows) and 0 <= c < len(rows[r]):
        return rows[r][c] - lowered.get((i, j), 0.0)
    return None


def grid_land(x, z):
    fx, fz = x / CELL + 0.5, z / CELL + 0.5
    i, j = int(math.floor(fx)), int(math.floor(fz))
    tx, tz = fx - i, fz - j
    a, b, c, d = corner(i, j), corner(i + 1, j), corner(i, j + 1), corner(i + 1, j + 1)
    if None in (a, b, c, d):
        return None
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def depth_inside(x, z, ring):
    """How far inside the closed line `ring` (x, z) is, 0 outside (core/earthworks.gd)."""
    inside, least = False, math.inf
    for n in range(len(ring)):
        a, b = ring[n], ring[(n + 1) % len(ring)]
        if (a[1] > z) != (b[1] > z) and x < a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            inside = not inside
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9)))
        least = min(least, math.hypot(x - a[0] - dx * t, z - a[1] - dz * t))
    return least if inside else 0.0


levels = []         # (how, y, ring, face, its box) of every earthwork's level, in order
for e in m.get("earthworks", []):
    for lv in e.get("levels", []):
        ring = [(float(q[0]), float(q[1])) for q in lv.get("line", [])]
        if len(ring) >= 3:
            levels.append((lv.get("how", "set"), float(lv["y"]), ring, float(e.get("face", 3.0)),
                           (min(q[0] for q in ring), min(q[1] for q in ring), max(q[0] for q in ring), max(q[1] for q in ring))))


def land(x, z):
    h = grid_land(x, z)
    if h is None:
        return None
    for how, y, ring, face, (x0, z0, x1, z1) in levels:
        if x0 <= x <= x1 and z0 <= z <= z1:
            d = depth_inside(x, z, ring)
            if d > 0.0:
                t = min(1.0, d / face)
                t = t * t * (3.0 - 2.0 * t)
                h += ((min(h, y) if how == "cut" else max(h, y) if how == "fill" else y) - h) * t
    return h


held = {(c[0], c[1]): w["level"] for w in m.get("waters", []) for c in w["cells"]}


def water(x, z):
    return held.get((int(round(x / CELL)), int(round(z / CELL))), WATER)


# --- the lines ---
records = m.get("lines", [])
ways = [w for w in m.get("ways", []) if isinstance(w, dict) and isinstance(w.get("run"), list)]
if not isinstance(records, list):
    check("read", "\"lines\" is a list", False, type(records).__name__)
    records = []
records = json.loads(json.dumps(records))       # (a copy: the breaks spoil it in memory)


def xz(p):
    return (float(p[0]), float(p[1]))


def turn_radius(a, b, c):
    """The circle through three places (x, z), or inf if they are in a line."""
    ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
    area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    return math.inf if area2 < 1e-6 else ab * bc * ca / (2 * area2)


def spans_of(rec):
    return [s for s in rec.get("lie", [["open", 0, len(rec.get("run", [])) - 1]]) if isinstance(s, list) and len(s) == 3]


def lie_of(rec, n):
    """How the stretch from place n to n + 1 lies."""
    for s in spans_of(rec):
        if s[1] <= n < s[2]:
            return s[0]
    return "open"


def cover_points(rec, k, P):
    """Every 2 m along an under stretch and across the box's whole width, walls and all:
    (x, z, the top of the roof there)."""
    box = k["box"]
    outer = box["inside_width"] / 2 + box["wall"]
    across_n = int(math.ceil(outer))
    across = [-outer + i * 2 * outer / across_n for i in range(across_n + 1)]
    for n in range(len(P) - 1):
        if lie_of(rec, n) != "under":
            continue
        a, b = P[n], P[n + 1]
        d = math.dist(a[:2], b[:2])
        ux, uz = (b[0] - a[0]) / max(d, 0.01), (b[1] - a[1]) / max(d, 0.01)
        steps = max(1, int(math.ceil(d / 2.0)))
        for s in range(steps + 1):
            t = s / steps
            x, z, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
            for off in across:
                yield (x - uz * off, z + ux * off, y + box["clear"] + box["roof"])


# made faults, on the first line
broke = []
if breaks and records:
    rec = records[0]
    run = rec["run"]
    mid = len(run) // 2
    spans = spans_of(rec)
    if "height" in breaks:
        run[mid] = run[mid][:2]
        broke.append("height: place %d of %s has no height" % (mid, rec["name"]))
    if "water" in breaks:
        # (0.5 m over the lowest floor out of the bores: one in a bore may lie under the water, item 354)
        unbored = [p for n, p in enumerate(run) if len(p) > 2 and any(lie_of(rec, s) != "under" for s in ([n - 1] if n > 0 else []) + ([n] if n + 1 < len(run) else []))]
        WATER = min(p[2] for p in (unbored or [p for p in run if len(p) > 2])) + 0.5
        held = {}
        broke.append("water: the water at %.2f" % WATER)
    if "bend" in breaks:
        s = next((s for s in spans if s[0] == "open" and s[2] - s[1] >= 4), None)
        if s:
            n = (s[1] + s[2]) // 2
            a, b, c = xz(run[n - 1]), xz(run[n]), xz(run[n + 1])
            half = math.dist(a, c) / 2
            sag = 80.0 - math.sqrt(80.0 ** 2 - half ** 2)
            dx, dz = c[0] - a[0], c[1] - a[1]
            ln = math.hypot(dx, dz)
            run[n] = [round(b[0] - dz / ln * sag, 2), round(b[1] + dx / ln * sag, 2)] + run[n][2:]
            broke.append("bend: place %d moved %.2f m sideways" % (n, sag))
    if "cover" in breaks:
        s = next((s for s in spans if s[0] == "under"), None)
        k = kinds.get(kind_of(str(rec.get("kind", ""))), {})
        if s and "box" in k and all(len(p) > 2 for p in run):
            p = run[(s[1] + s[2]) // 2]
            ci, cj = int(round(p[0] / CELL + 0.5)), int(round(p[1] / CELL + 0.5))
            pts = list(cover_points(rec, k, [(float(q[0]), float(q[1]), float(q[2])) for q in run]))
            least = lambda: min(land(x, z) - roof for (x, z, roof) in pts)
            lo, hi = 0.0, 100.0         # (lower the corner until the box's least cover is 0.3 m)
            for _ in range(60):
                lowered[(ci, cj)] = (lo + hi) / 2
                lo, hi = (lowered[(ci, cj)], hi) if least() > 0.3 else (lo, lowered[(ci, cj)])
            broke.append("cover: corner [%d, %d] lowered %.2f m, %.2f m of cover left near place %d" % (ci, cj, lowered[(ci, cj)], least(), (s[1] + s[2]) // 2))
    if "road" in breaks:
        s = next((s for s in spans if s[0] == "open" and s[2] - s[1] >= 2), None)
        if s:
            n = (s[1] + s[2]) // 2
            a, b = run[n], run[n + 1]
            dx, dz = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dz)
            cx, cz, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2
            ways.append({"name": "level_crossing", "kind": "country", "lanes": 2,
                         "run": [[round(cx - dz / ln * 60, 2), round(cz + dx / ln * 60, 2), round(cy, 2)],
                                 [round(cx + dz / ln * 60, 2), round(cz - dx / ln * 60, 2), round(cy, 2)]]})
            broke.append("road: a way across stretch %d at %.2f m" % (n, cy))

    if "lore" in breaks and rec.get("stations"):
        rec["stations"][0]["title"] = "Nowhere Junction"
        broke.append("lore: %s's first station renamed Nowhere Junction" % rec["name"])
    if "portal" in breaks:
        at = next((s1[1] for s0, s1 in zip(spans, spans[1:]) if "under" in (s0[0], s1[0]) and s0[0] != s1[0]), None)
        if at is not None:
            px, pz = float(run[at][0]), float(run[at][1])
            ways.append({"name": "portal_street", "kind": "street", "lanes": 2,
                         "run": [[round(px - 40, 2), round(pz, 2)], [round(px + 40, 2), round(pz, 2)]]})
            broke.append("portal: a street laid across place %d" % at)

read_bad, no_height, steep, tight, station_bad, wet, thin, level = [], [], [], [], [], [], [], []
near_portal, portals = [], 0     # portals too near a road (item 461), and how many were judged
looks = {}
for f in sorted(glob.glob(os.path.join(ROOT, "mods", "*", "ways", "*.json"))):
    looks.update({k: v for k, v in json.load(open(f, encoding="utf-8")).items() if isinstance(v, dict)})


def way_outer(w):
    """Half a way's width to its outer edge: lanes, median, parking (core/ways.gd) and outside()."""
    k = looks.get(str(w.get("look") or w.get("kind", "")), looks.get(str(w.get("kind", ""))))
    out = float(w.get("shoulder", k.get("shoulder", 1.0) if isinstance(k, dict) else 1.0))
    if isinstance(k, dict):
        out += ((float(k["kerb"].get("width", 0.3)) + float(k["kerb"].get("pavement", 0.0))) if isinstance(k.get("kerb"), dict) else 0.0)
    return (int(w.get("lanes", 2)) * float(w.get("lane_width", 3.5)) + float(w.get("median", 0)) + 2.0 * float(w.get("parking", 0))) / 2 + out


def trench_half_width(w):
    """Keep the original metre of clearance and include any wider shoulder."""
    half = (int(w.get("lanes", 2)) * float(w.get("lane_width", 3.5)) + float(w.get("median", 0))) / 2
    return half + max(1.0, float(w.get("shoulder", 1.0)))


listed = set()          # every square with a block: the grid's and the "cells"
g = m.get("grid", {})
for r, row in enumerate(g.get("rows", [])):
    for c, ch in enumerate(row):
        if ch != ".":
            listed.add((g["origin"][0] + c, g["origin"][1] + r))
listed |= {tuple(c["at"]) for c in m.get("cells", []) if isinstance(c, dict) and "at" in c}
street_sides = set()    # (a street may run on any side of a listed square: the strict reading)
for i, j in listed:
    street_sides |= {((i, j), (i + 1, j)), ((i, j + 1), (i + 1, j + 1)), ((i, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1))}
for entry in m.get("main_roads", []):
    rr = entry.get("run", []) if isinstance(entry, dict) else entry
    for n in range(len(rr) - 1):
        street_sides.add((tuple(rr[n]), tuple(rr[n + 1])))


def road_pieces():
    """Every stretch of road: (a, b, half width to its outer edge, what it is)."""
    for w in ways:
        wr, half = w["run"], way_outer(w)
        for i in range(len(wr) - 1):
            yield (float(wr[i][0]), float(wr[i][1])), (float(wr[i + 1][0]), float(wr[i + 1][1])), half, w.get("name", "?")
    for a, b in street_sides:
        yield ((a[0] - 0.5) * CELL, (a[1] - 0.5) * CELL), ((b[0] - 0.5) * CELL, (b[1] - 0.5) * CELL), SQUARE_STREET_HALF, "a square's street"
bored = []          # metres under the water of each place or middle in a sealed bore (item 354), said
worst = {"slope": 0.0, "bend": math.inf, "cover": math.inf, "above": math.inf, "clear": math.inf, "portal": math.inf}
crossings = 0
on_land = []        # ways that cross over an open or deck stretch with a stretch on the land (said: step L2)
names = set()
for rec in records:
    name = str(rec.get("name", ""))
    if not name or name in names:
        read_bad.append("a line with %s" % ("no name" if not name else "a second name " + name))
        continue
    names.add(name)
    kid = kind_of(str(rec.get("kind", "")))
    if not kid:
        read_bad.append("%s: no file for its kind \"%s\"" % (name, rec.get("kind", "")))
        continue
    k = kinds[kid]
    box = k.get("box", {})
    run = rec.get("run", [])
    if not isinstance(run, list) or len(run) < 2:
        read_bad.append("%s: a run of fewer than two places" % name)
        continue
    upto, ok_lie = 0, True
    for s in rec.get("lie", [["open", 0, len(run) - 1]]):
        if not (isinstance(s, list) and len(s) == 3 and s[0] in LIES and s[1] == upto and len(run) > s[2] > upto):
            read_bad.append("%s: the lie %s does not go on from place %d" % (name, json.dumps(s), upto))
            ok_lie = False
            break
        upto = s[2]
    if ok_lie and upto != len(run) - 1:
        read_bad.append("%s: the lie ends at place %d, the run at %d" % (name, upto, len(run) - 1))
    for st in rec.get("stations", []):
        if not (isinstance(st, dict) and isinstance(st.get("at"), int) and 0 <= st["at"] < len(run)):
            read_bad.append("%s: a station at %s, not a place of the run" % (name, json.dumps(st.get("at") if isinstance(st, dict) else st)))
    gaps = [n for n, p in enumerate(run) if not (isinstance(p, list) and len(p) >= 3)]
    if gaps:
        no_height.append("%s: place%s %s" % (name, "s" if len(gaps) > 1 else "", ", ".join(map(str, gaps[:6]))))
        continue            # (the rest need every height)
    P = [(float(p[0]), float(p[1]), float(p[2])) for p in run]
    along = [0.0]
    for n in range(1, len(P)):
        along.append(along[-1] + math.dist(P[n - 1][:2], P[n][:2]))
    # slope
    for n in range(len(P) - 1):
        d = math.dist(P[n][:2], P[n + 1][:2])
        g = abs(P[n + 1][2] - P[n][2]) / max(d, 0.01)
        worst["slope"] = max(worst["slope"], g)
        if g > k["steepest"] + 1e-6:
            steep.append("%s, places %d to %d: %.1f in 100" % (name, n, n + 1, g * 100))
    # bends
    for n in range(1, len(P) - 1):
        r = turn_radius(P[n - 1][:2], P[n][:2], P[n + 1][:2])
        worst["bend"] = min(worst["bend"], r)
        if r < k["tightest_bend"]:
            tight.append("%s at place %d: %.0f m" % (name, n, r))
    # stations
    for st in rec.get("stations", []):
        at = st["at"]
        half = k["station_straight"] / 2
        lo, hi = along[at] - half, along[at] + half
        inside = [n for n in range(len(P)) if lo - 0.01 <= along[n] <= hi + 0.01]
        if lo < -0.01 or hi > along[-1] + 0.01:
            station_bad.append("%s's %s: the run does not reach %.0f m each side" % (name, st.get("name", at), half))
            continue
        uneven = [n for n in inside if abs(P[n][2] - P[at][2]) > 0.02]
        bent = [n for n in inside if 0 < n < len(P) - 1 and inside[0] < n < inside[-1] and turn_radius(P[n - 1][:2], P[n][:2], P[n + 1][:2]) < 5000]
        if uneven or bent:
            station_bad.append("%s's %s: %s%s" % (name, st.get("name", at), ("not level at places %s " % uneven[:4]) if uneven else "",
                                                ("bent at places %s" % bent[:4]) if bent else ""))
    # water: at every place and half way between, but not inside a sealed bore (item 354): a place
    # whose stretches on both sides lie "under", or the middle of an "under" stretch, may be below the
    # water, under a river; the cover rule holds the bed over its roof. A portal is held to the margin.
    for n in range(len(P)):
        sealed = all(lie_of(rec, s) == "under" for s in ([n - 1] if n > 0 else []) + ([n] if n + 1 < len(P) else []))
        here = [] if sealed else [P[n]]
        if n + 1 < len(P):
            mid = tuple((P[n][c] + P[n + 1][c]) / 2 for c in range(3))
            if lie_of(rec, n) == "under":
                if mid[2] < water(mid[0], mid[1]):
                    bored.append(mid[2] - water(mid[0], mid[1]))
            else:
                here.append(mid)
        if sealed and P[n][2] < water(P[n][0], P[n][1]):
            bored.append(P[n][2] - water(P[n][0], P[n][1]))
        for (x, z, y) in here:
            above = y - water(x, z)
            worst["above"] = min(worst["above"], above)
            if above < k["above_water"] - 1e-6:
                wet.append("%s at (%.0f, %.0f): the floor %.2f, the water %.2f" % (name, x, z, y, water(x, z)))
    # cover, under: every 2 m along and across the box's whole width
    for (px, pz, roof) in cover_points(rec, k, P):
        g = land(px, pz)
        c = (g if g is not None else -1e9) - roof
        worst["cover"] = min(worst["cover"], c)
        if c < k["cover"] - 1e-6:
            thin.append("%s at (%.0f, %.0f): %.2f m" % (name, px, pz, c))
    # a way's stretch on the land within a crossing's reach of an open stretch's trench (said; step L2)
    reach_line = box["inside_width"] / 2 + 3.0      # the bed and the level shelf each side (core/ways.gd, LEVEL)
    # (the open stretches by 50 m cell, each in every cell its box grown by the widest reach touches, so a
    # way's sample asks only the stretches near it: the same answers, in seconds rather than an hour on
    # a line of 8 km; the PC's item 66)
    GRID = 50.0
    grow = reach_line + max((trench_half_width(w) for w in ways), default=0.0) + 1.0
    near_open = {}
    for n in range(len(P) - 1):
        if lie_of(rec, n) != "open":
            continue
        a, b = P[n], P[n + 1]
        for gi in range(int(math.floor((min(a[0], b[0]) - grow) / GRID)), int(math.floor((max(a[0], b[0]) + grow) / GRID)) + 1):
            for gj in range(int(math.floor((min(a[1], b[1]) - grow) / GRID)), int(math.floor((max(a[1], b[1]) + grow) / GRID)) + 1):
                near_open.setdefault((gi, gj), []).append(n)
    for w in ways:
        wr = w["run"]
        half_w = trench_half_width(w)
        for i in range(len(wr) - 1):
            p0, p1 = wr[i], wr[i + 1]
            if len(p0) > 2 and len(p1) > 2:
                continue                              # (a deck)
            steps = max(1, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2))
            found = None
            for q in range(steps + 1):
                f = q / steps
                x, z = p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f
                for n in near_open.get((int(math.floor(x / GRID)), int(math.floor(z / GRID))), ()):
                    a, b = P[n], P[n + 1]
                    dx, dz = b[0] - a[0], b[1] - a[1]
                    u = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
                    if math.hypot(x - a[0] - dx * u, z - a[1] - dz * u) < reach_line + half_w:
                        found = (x, z)
                        break
                if found:
                    break
            if found:
                on_land.append("%s: %s's stretch from place %d, on the land, at (%.0f, %.0f)" % (name, w.get("name", "?"), i, found[0], found[1]))
    # crossings with the map's ways
    for w in ways:
        wr = w["run"]
        for i in range(len(wr) - 1):
            p0, p1 = wr[i], wr[i + 1]
            for n in range(len(P) - 1):
                a, b = P[n], P[n + 1]
                r = (p1[0] - p0[0], p1[1] - p0[1])
                s = (b[0] - a[0], b[1] - a[1])
                den = r[0] * s[1] - r[1] * s[0]
                if abs(den) < 1e-9:
                    continue
                qp = (a[0] - p0[0], a[1] - p0[1])
                t = (qp[0] * s[1] - qp[1] * s[0]) / den
                u = (qp[0] * r[1] - qp[1] * r[0]) / den
                if not (0 <= t <= 1 and 0 <= u <= 1):
                    continue
                crossings += 1
                h0 = p0[2] if len(p0) > 2 else land(p0[0], p0[1])
                h1 = p1[2] if len(p1) > 2 else land(p1[0], p1[1])
                road = h0 + (h1 - h0) * t
                floor = a[2] + (b[2] - a[2]) * u
                how = lie_of(rec, n)
                if how == "under":
                    clear = road - (floor + box["clear"] + box["roof"])
                    ok = clear >= 0
                elif road >= floor:
                    clear = road - floor
                    ok = clear >= k["road_clear"]
                else:
                    clear = floor - k["deck_depth"] - road
                    ok = clear >= k["road_clear"]
                worst["clear"] = min(worst["clear"], clear)
                if not ok:
                    level.append("%s (%s) meets %s at (%.0f, %.0f): the way %.2f, the floor %.2f, %.2f m clear" % (
                        name, how, w.get("name", "?"), a[0] + s[0] * u, a[1] + s[1] * u, road, floor, clear))

    # portals: past every road's outer edge by PORTAL_CLEAR (item 461)
    for s0, s1 in zip(spans_of(rec), spans_of(rec)[1:]):
        if "under" not in (s0[0], s1[0]) or s0[0] == s1[0]:
            continue
        portals += 1
        x, z = P[s1[1]][0], P[s1[1]][1]
        least, who = math.inf, ""
        for a, b, half, what in road_pieces():
            dx, dz = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9)))
            c = math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) - half
            if c < least:
                least, who = c, what
        worst["portal"] = min(worst["portal"], least)
        if least < PORTAL_CLEAR:
            near_portal.append("%s's portal at place %d (%.0f, %.0f): %.1f m past %s's outer edge" % (name, s1[1], x, z, least, who))

if not records:
    out.append("      (this map has no \"lines\" yet: the kinds' files are read, and nothing else is judged)")
else:
    def num(v, fmt):
        return "none" if v in (math.inf, -math.inf) else fmt % v
    check("read", "every line read: a name, a kind with a file, its lie covering its run, stations at its places", not read_bad,
          few(read_bad) if read_bad else "%d line%s" % (len(names), "" if len(names) == 1 else "s"))
    check("height", "every place has its height, the rail's floor", not no_height, few(no_height))
    check("slope", "no stretch steeper than the kind's steepest", not steep, few(steep) if steep else "steepest %.2f in 100" % (worst["slope"] * 100))
    check("bend", "no bend tighter than the kind's tightest", not tight, few(tight) if tight else "tightest %s" % num(worst["bend"], "%.0f m"))
    check("station", "every station on the kind's straight and level length", not station_bad, few(station_bad))
    check("water", "the floor over the water by the kind's margin everywhere out of a sealed bore", not wet,
          (few(wet) if wet else "least %s over it" % num(worst["above"], "%.2f m")) + ("; %d under the water in a bore, at most %.2f m" % (len(bored), -min(bored)) if bored else ""))
    check("cover", "under: the kind's cover of land over the roof across the box's whole width", not thin, ("least %s; " % num(worst["cover"], "%.2f m") + few(thin)) if thin else "least %s" % num(worst["cover"], "%.2f m"))
    check("crossing", "no way meets a line on the level", not level, few(level) if level else "%d crossing%s, least %s clear" % (crossings, "" if crossings == 1 else "s", num(worst["clear"], "%.2f m")))
    check("portal", "every portal %.0f m or more past every road's outer edge (the box runs on under the road)" % PORTAL_CLEAR, not near_portal,
          few(near_portal) if near_portal else "%d portal%s, the nearest %s past a road's edge" % (portals, "" if portals == 1 else "s", num(worst["portal"], "%.1f m")))
    if on_land:
        out.append("said  %-9s %s: %s" % ("deck", "no way's stretch on the land reaches into an open stretch's bed or shelf: a way crosses the trench on a deck its whole width (where one does, core/ways.gd lets the way keep its ground and the bed is buried there)", few(on_land)))
    # lore: the map's lore file (a mod's whole one for this map; "adds" files are a game's, not judged here)
    rel = os.path.relpath(os.path.abspath(path), os.path.join(ROOT, "mods")).replace("\\", "/").split("/")
    map_id = "%s:%s" % (rel[0], os.path.splitext(rel[-1])[0]) if len(rel) >= 3 and rel[0] != ".." else ""
    lore, lore_file = None, ""
    for f in sorted(glob.glob(os.path.join(ROOT, "mods", "*", "lore", "*.json")), key=lambda f: ("/base/" not in f.replace("\\", "/"), f)):
        d = json.load(open(f, encoding="utf-8"))
        if str(d.get("map", "")) == map_id and not d.get("adds"):
            lore, lore_file = d, os.path.relpath(f, ROOT).replace("\\", "/")
    unlored = []
    told = {str(e.get("id", "")): e for e in (lore or {}).get("lines", []) if isinstance(e, dict)}
    for rec in records:
        name = str(rec.get("name", ""))
        e = told.get(name)
        if e is None:
            unlored.append("%s has no entry in the lore's \"lines\"" % name)
            continue
        if str(e.get("name", "")).lower() != str(rec.get("title", name)).lower():
            unlored.append("%s is \"%s\" on the map, \"%s\" in the lore" % (name, rec.get("title", name), e.get("name", "")))
        mine = [(str(s.get("name", "")), str(s.get("title", s.get("name", "")))) for s in rec.get("stations", [])]
        theirs = [(str(s.get("id", "")), str(s.get("name", ""))) for s in e.get("stations", [])]
        if mine != theirs:
            unlored.append("%s's stations are %s on the map, %s in the lore" % (name, [t for _, t in mine], [t for _, t in theirs]))
        if not str(e.get("story", "")).strip():
            unlored.append("%s has no story in the lore" % name)
    if not map_id:
        # a map outside mods/ (tools/lines.gd's own, written to .test/lines/) is no mod's map, so no
        # lore can name it: not judged (the sweep's lines check went red on this, Windows 107)
        skip("lore", "every line has its lore", "%s is in no mod, so no lore file can be for it" % os.path.basename(path))
    elif lore is None:
        check("lore", "every line has its lore", False, "no lore file for %s" % map_id)
    else:
        check("lore", "every line has its lore, under the same name, with the same stations", not unlored,
              few(unlored) if unlored else "%s: %s" % (lore_file, "; ".join("%s (%s)" % (told[str(r.get("name"))].get("name", ""), ", ".join(s.get("name", "") for s in told[str(r.get("name"))].get("stations", []))) for r in records)))
    skip("mouth", "a stair's mouth clear of the buildings in its square", "step L4 makes the mouth marker")
    skip("scene", "a station's height against its scene's drop", "step L4 makes the markers")
    skip("wall", "no block's building within a cut's wall", "step L2 lays open stretches in their cut")

for line in out:
    print(line)
print("CHECK_LINES: %s (%d lines on %s, %d failed%s)" % ("FAIL" if failed else "PASS", len(records),
      os.path.basename(path), len(failed), ("; broken: " + "; ".join(broke)) if broke else ""))
sys.exit(1 if failed else 0)
