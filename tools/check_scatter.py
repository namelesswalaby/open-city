"""Checks the open country's scatter rules (fields, hedges and woods) of a map file against
the design in DEVLOG.md, "Windows 28": the arithmetic of its part 3, the form of its part 2,
and the shares of its part 4 (worked out from this map's open squares, since the map keeps
being built on: see "part 4" below). This file is the kept Python copy of that arithmetic: the game's
reader (core/city.gd, the Mac's) is to print the same numbers.

The rules are read from the map's "country" block once it has a "seed" and "patches" (after
the move of part 6, step 3); until then from "region_rules"."scatter", where
tools/make_region.py keeps them, written exactly as they will stand in "country".

Run:  python tools/check_scatter.py [mods/base/maps/region.json] [--break=NAME] [--show]
      --break=hash | floor | order | seed | band | share | across | moor | hedge | lots | earth | fields | weave  spoil one thing, to see the check fail
      (earth: forget the map's bare earthworks; only tools/land_compare.py can see that one)
      --show   also print a piece of the land as letters (as in Windows 28, part 4)
Ends with "SCATTER: PASS" or "SCATTER: FAIL" (and exits 1).
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = [a for a in sys.argv[1:] if a.startswith("--")]
BREAK = next((a.split("=", 1)[1] for a in flags if a.startswith("--break=")), "")
path = args[0] if args else os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
m = json.load(open(path, encoding="utf-8"))
failed, lines = [], []


def check(what, ok, detail=""):
    lines.append("%s  %s%s" % ("ok  " if ok else "FAIL", what, (": " + detail) if detail else ""))
    if not ok:
        failed.append(what)


# --- part 3: the arithmetic. Whole numbers and + - * / floor sqrt only. ---------------------

M1 = 73856093 if BREAK != "hash" else 73856092

def h32(a, b, c):
    """Whole numbers in, 0 .. 2^32 - 1 out."""
    x = ((a * M1) ^ (b * 19349663) ^ (c * 83492791)) & 0xffffffff
    x = (((x >> 16) ^ x) * 0x45d9f3b) & 0xffffffff
    x = (((x >> 16) ^ x) * 0x45d9f3b) & 0xffffffff
    return (x >> 16) ^ x

def unit(a, b, c):
    return h32(a, b, c) / 4294967296.0

def down(a, n):
    """floor(a / n) for whole numbers, rounding down for negative ones too (GDScript's int / does not)."""
    return int(a / n) if BREAK == "floor" else a // n

def band(v, b):
    if len(b) == 2:
        b = [b[0], b[1], 1e18, 1e18]
    if BREAK == "band":
        b = [b[0], b[1], b[2], b[3] + 1]
    if v < b[0] or v > b[3]:
        return 0.0
    up = 1.0 if b[1] <= b[0] else min(1.0, (v - b[0]) / (b[1] - b[0]))
    dn = 1.0 if b[3] <= b[2] else min(1.0, (b[3] - v) / (b[3] - b[2]))
    return min(up, dn)

def patch(p, S, x, z):
    E = p["every"]
    best = 0.0
    cu, cv = math.floor(x / E), math.floor(z / E)
    c = S * 16
    for u in (cu - 1, cu, cu + 1):
        for v in (cv - 1, cv, cv + 1):
            if unit(u, v, c) >= p["chance"]:
                continue
            cx = (u + 0.25 + 0.5 * unit(u, v, c + 1)) * E
            cz = (v + 0.25 + 0.5 * unit(u, v, c + 2)) * E
            R = (p["across"][0] + (p["across"][1] - p["across"][0]) * unit(u, v, c + 3)) / 2
            for l in range(p["lobes"]):
                lx, lz, r = cx, cz, R
                if l > 0:
                    lx = cx + R * 0.6 * (2 * unit(u, v, c + 1 + 3 * l) - 1)
                    lz = cz + R * 0.6 * (2 * unit(u, v, c + 2 + 3 * l) - 1)
                    r = R * (0.5 + 0.3 * unit(u, v, c + 3 + 3 * l))
                d = math.sqrt((x - lx) ** 2 + (z - lz) ** 2)
                best = max(best, min(1.0, max(0.0, (r - d) / p["edge"])))
    return best


# --- the rules, from the map --------------------------------------------------------------

country = m.get("country", {})
rules = country if "patches" in country else m.get("region_rules", {}).get("scatter", {})
where_from = '"country"' if rules is country else '"region_rules"."scatter"'
if BREAK == "seed":
    rules = json.loads(json.dumps(rules))
    rules["scatter"][1]["seed"] = rules["scatter"][0]["seed"]
if BREAK == "share":
    rules = json.loads(json.dumps(rules))
    next(e for e in rules["scatter"] if e.get("name") == "field")["share"] = 0.75
if BREAK == "across":
    rules = json.loads(json.dumps(rules))
    rules["patches"]["wood"]["across"] = [220, 700]
if BREAK == "moor":   # a land part 3 hardly samples: only the shares of part 4 can see it
    rules = json.loads(json.dumps(rules))
    next(e for e in rules["scatter"] if e.get("name") == "moor")["share"] = 0.6
if BREAK == "hedge":
    rules = json.loads(json.dumps(rules))
    next(e for e in rules["scatter"] if e.get("kind") == "hedge")["share"] *= 0.9
if BREAK == "weave":   # item 556: in each layout two 2 by 4 fields turned across the others in their quarter
    rules = json.loads(json.dumps(rules))
    for e in rules["scatter"]:
        for w in e.get("fields_within", []):
            for lay in w["layouts"]:
                strips = [r for r in lay if r[2] * r[3] == 8]
                x, y = min(r[0] for r in strips[:2]), min(r[1] for r in strips[:2])
                wide = strips[0][2] == 4
                strips[0][:] = [x, y, 2, 4] if wide else [x, y, 4, 2]
                strips[1][:] = [x + 2, y, 2, 4] if wide else [x, y + 2, 4, 2]
SEED = rules.get("seed", 0)
PATCHES = rules.get("patches", {})
ENTRIES = rules.get("scatter", [])
LANDS = [e for e in ENTRIES if e.get("kind") == "land"]
HEDGES = [e for e in ENTRIES if e.get("kind") == "hedge"]

CELL = float(m.get("cell_size", 100))
WATER = float(m.get("water_level", 0))
first = m["heights"]["origin"]
rows = m["heights"]["rows"]
SEABED = float(m.get("seabed", -6))
water_of = {}
for w in m.get("waters", []):
    for c in w.get("cells", []):
        water_of[(int(c[0]), int(c[1]))] = float(w.get("level", WATER))

def corner(i, j):
    r, c = j - first[1], i - first[0]
    return rows[r][c] if 0 <= r < len(rows) and 0 <= c < len(rows[r]) else SEABED

def mean_height(i, j):
    """The mean of the square's four corners, with their sum rounded to the millimetre first.
    Without the rounding the answer hangs on the order of the sum: square (42, -19) on
    region.json (7.2, 5.6, 6.4, 4.8) is 6.000000000000001 summed one way and 6.0 another, on
    the very edge between meadow and field. Rounded, every order gives the same number, so the
    game must do the same: roundf(sum * 1000) / 4000."""
    s = corner(i, j) + corner(i + 1, j) + corner(i, j + 1) + corner(i + 1, j + 1)
    return s * 0.25 if BREAK == "order" else math.floor(s * 1000 + 0.5) / 4000.0

def where_at_middle(e, i, j):
    """An entry's share at the middle of square (i, j): the least of its bands. A land entry
    asks only "height" (the mean of the corners) and "patch"."""
    share = 1.0
    for name, b in e.get("where", {}).items():
        if name == "height":
            share = min(share, band(mean_height(i, j), b))
        elif name == "patch":
            share = min(share, patch(PATCHES[b], SEED * 1000 + PATCHES[b]["seed"], i * CELL, j * CELL))
    return share

# The map's bare earthworks (core/earthworks.gd, rule 6): a square whose middle is inside a
# bare earthwork's first line is that earthwork's ground, before water and every land entry
# (core/square.gd, land_at). Missed here until Iteration 302: the Old Pit and Stanehollow
# Quarry (Windows 93, 96) put 19 squares under it and the game and this copy parted.
BARE = [([(float(p[0]), float(p[1])) for p in e["levels"][0]["line"]], str(e.get("color", "")))
        for e in m.get("earthworks", []) if e.get("bare") and e.get("levels")] if BREAK != "earth" else []

def inside(pt, poly):
    """Even-odd crossing, as Geometry2D.is_point_in_polygon."""
    x, z = pt
    hit = False
    for n in range(len(poly)):
        (ax, az), (bx, bz) = poly[n], poly[n - 1]
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az):
            hit = not hit
    return hit

def field_in(e, i, j, c):
    """Item 556, the copy of core/square.gd's _laid_field: ("field", i0, j0) (its field's least corner), ("rough",)
    when no field of the section's layout holds the square, () outside every "fields_within" box."""
    got = laid_field(e, i, j, c)
    return got[:3] if got and got[0] == "field" else got

def laid_field(e, i, j, c):
    """field_in, with the laid field's size after its turn: ("field", i0, j0, w, h). The fields' check below takes a
    field's size from here, as laid, not from what is left of it open (Windows WNUM)."""
    for w in ([] if BREAK == "fields" else e.get("fields_within", [])):
        for b in w.get("squares", []):
            if not (b[0] <= i <= b[2] and b[1] <= j <= b[3]):
                continue
            every = w.get("every", 16)
            su, sv = down(i - b[0], every), down(j - b[1], every)
            layouts = w.get("layouts", [])
            if not layouts:
                return ("rough",)
            lay = layouts[min(int(math.floor(unit(su, sv, c + 7) * len(layouts))), len(layouts) - 1)]
            turn = min(int(math.floor(unit(su, sv, c + 8) * 8)), 7)
            ox, oy = b[0] + su * every, b[1] + sv * every
            for x, y, rw, rh in lay:
                if turn & 4:
                    x, y, rw, rh = y, x, rh, rw
                if turn & 1:
                    x = every - x - rw
                if turn & 2:
                    y = every - y - rh
                if ox + x <= i < ox + x + rw and oy + y <= j < oy + y + rh:
                    return ("field", ox + x, oy + y, rw, rh)
            return ("rough",)
    return ()

def land(i, j):
    """(name, plot, colour) of square (i, j). plot is ("joined", gu, gv) or ("plot", pu, pv)."""
    for poly, colour in BARE:
        if inside((i * CELL, j * CELL), poly):
            return ("earthwork", None, colour or None)
    if mean_height(i, j) < water_of.get((i, j), WATER) + 0.3:
        return ("water", None, None)
    for e in LANDS:
        if where_at_middle(e, i, j) < 0.5:
            continue
        n = e.get("plot", 1)
        c = (SEED * 1000 + e["seed"]) * 16
        laid = field_in(e, i, j, c)
        if laid:      # item 556: inside a "fields_within" box a field is a rectangle of a layout, or rough
            if laid[0] == "rough":
                continue
            colours = e["colors"]
            for w in e.get("colors_within", []):
                if any(b[0] <= i <= b[2] and b[1] <= j <= b[3] for b in w["squares"]):
                    colours = w["colors"]
            return (e["name"], tuple(laid), colours[min(int(math.floor(unit(laid[1], laid[2], c + 6) * len(colours))), len(colours) - 1)])
        gu, gv = down(i, 2 * n), down(j, 2 * n)
        if unit(gu, gv, c + 1) < e.get("join", 0):
            plot, keep, col = ("joined", gu, gv), unit(gu, gv, c + 2), unit(gu, gv, c + 3)
        else:
            pu, pv = down(i, n), down(j, n)
            plot, keep, col = ("plot", pu, pv), unit(pu, pv, c + 4), unit(pu, pv, c + 5)
        if keep < e.get("share", 1):
            colours = e["colors"]
            for w in e.get("colors_within", []):      # (Windows 384: a piece of the country with crops of its own; core/square.gd, land_at)
                if any(b[0] <= i <= b[2] and b[1] <= j <= b[3] for b in w["squares"]):
                    colours = w["colors"]
            return (e["name"], plot, colours[int(math.floor(col * len(colours)))])
    return ("rough", None, None)


# --- part 3's numbers ---------------------------------------------------------------------

near = lambda a, b, tol=5e-7: abs(a - b) <= tol
want_h = {(0, 0, 0): 0, (1, 2, 3): 2699582742, (-1, -1, 5): 904086015, (-100, 103, 80016): 3550121010, (12345, -6789, 7): 2967130361}
got_h = {k: h32(*k) for k in want_h}
check("h32 gives part 3's five numbers", got_h == want_h, ", ".join("%s=%d" % (k, v) for k, v in got_h.items() if v != want_h[k]))
want_u = {(1, 2, 3): 0.628545587, (-1, -1, 5): 0.210498929, (-100, 103, 80016): 0.826576960, (12345, -6789, 7): 0.690838872}
check("unit gives part 3's numbers, to 9 places", all(near(unit(*k), v, 5e-10) for k, v in want_u.items()) and unit(0, 0, 0) == 0.0)
want_b = [((4, [3, 5]), 0.5), ((6, [0.3, 0.3, 5, 7]), 0.5), ((0.3, [0.3, 0.3, 5, 7]), 1.0), ((50, [5, 7, 40, 45]), 0.0), ((5, [5, 5]), 1.0),
          ((7.5, [0.3, 0.3, 5, 7]), 0.0), ((2, [3, 5]), 0.0)]
bad_b = ["band(%s, %s) = %g, not %g" % (v, b, band(v, b), w) for (v, b), w in want_b if not near(band(v, b), w, 1e-12)]
check("band gives part 3's numbers (and nothing past either end)", not bad_b, "; ".join(bad_b))
check("floor(i / n) rounds down on negative squares: (-1, 2) -> -1, (-3, 2) -> -2, (-4, 4) -> -1, (3, 2) -> 1",
      (down(-1, 2), down(-3, 2), down(-4, 4), down(3, 2)) == (-1, -2, -1, 1))
if "wood" in PATCHES:
    w = PATCHES["wood"]
    S = SEED * 1000 + w["seed"]
    want_p = [((-8334, -4044), 0.520493), ((-7964, -3859), 0.196624), ((-6891, -3322.5), 1.0), ((0, 0), 0.0)]
    bad_p = ["(%g, %g) = %.6f, not %.6f" % (x, z, patch(w, S, x, z), v) for (x, z), v in want_p if not near(patch(w, S, x, z), v)]
    check("the wood patch (S = %d) gives part 3's numbers, to 6 places" % S, S == 5001 and not bad_p, "; ".join(bad_p))
else:
    check("the rules have a wood patch", False)

field_entry = next((e for e in LANDS if e.get("name") == "field"), {"colors": [None] * 4})
fc = field_entry["colors"]
want_l = {(0, 20): ("meadow",), (-30, 5): ("field", ("plot", -15, 2), fc[2]), (-29, 5): ("field", ("plot", -15, 2), fc[2]),
          (20, -13): ("field", ("plot", 10, -7), fc[2]), (-66, 12): ("field", ("plot", -33, 6), fc[0]),
          (-64, 11): ("field", ("plot", -32, 5), fc[3]), (-60, -60): ("rough",), (-57, 14): ("rough",), (90, 40): ("rough",),
          (47, -90): ("moor",), (70, -85): ("moor",),
          # not one of part 3's: the square of mean_height's note, on the edge between meadow and
          # field; summed without the rounding it is a field. Part 4's exact counts used to catch
          # --break=order (by this one square); the shares cannot, so it is named here.
          (42, -19): ("meadow",)}
bad_l = []
for k, w in want_l.items():
    g = land(*k)
    if g[:len(w)] != w:
        bad_l.append("%s is %s, not %s" % (k, g, w))
check("land on this map gives part 3's eleven squares and (42, -19) (names, plots and colours)", not bad_l, "; ".join(bad_l[:4]))
if HEDGES:
    hc = (SEED * 1000 + HEDGES[0]["seed"]) * 16
    check("the hedge entry's lines at square (-30, 5): channel base 80064, west 0.976515, north 0.116613",
          hc == 80064 and near(unit(-30, 5, hc + 0), 0.976515) and near(unit(-30, 5, hc + 1), 0.116613),
          "base %d, west %.6f, north %.6f" % (hc, unit(-30, 5, hc), unit(-30, 5, hc + 1)))
else:
    check("the rules have a hedge entry", False)


# --- part 2: the form ---------------------------------------------------------------------

def is_band(b):
    return (isinstance(b, list) and len(b) in (2, 4) and all(isinstance(v, (int, float)) for v in b)
            and all(b[n] <= b[n + 1] for n in range(len(b) - 1)))

WHERE_NAMES = ("height", "patch", "ways", "water", "steep")
check("the rules are a whole country block's keys: \"seed\", \"patches\", \"scatter\" (read from %s)" % where_from,
      isinstance(SEED, int) and isinstance(PATCHES, dict) and PATCHES and isinstance(ENTRIES, list) and ENTRIES)
seeds = [("patch " + k, p.get("seed")) for k, p in PATCHES.items()] + [("%s %s" % (e.get("kind"), e.get("name", n)), e.get("seed")) for n, e in enumerate(ENTRIES)]
check("every patch and entry has a seed of its own, a whole number from 0 to 999",
      all(isinstance(s, int) and 0 <= s <= 999 for _, s in seeds) and len({s for _, s in seeds}) == len(seeds),
      ", ".join("%s=%s" % t for t in seeds) if len({s for _, s in seeds}) != len(seeds) else "")
bad_patch = [k for k, p in PATCHES.items() if not (isinstance(p.get("every"), (int, float)) and 0 <= p.get("chance", -1) <= 1
             and is_band(p.get("across")) and len(p["across"]) == 2 and p["across"][1] <= p["every"]
             and isinstance(p.get("lobes"), int) and 1 <= p["lobes"] <= 5 and p.get("edge", 0) > 0)]
check("every patch has \"every\", a \"chance\" from 0 to 1, \"across\" no wider than \"every\", 1 to 5 \"lobes\", an \"edge\" above 0",
      not bad_patch, ", ".join("%s %s" % (k, PATCHES[k]) for k in bad_patch))
bad_where = []
for e in ENTRIES:
    for name, b in e.get("where", {}).items():
        if name not in WHERE_NAMES:
            bad_where.append("%s: unknown band '%s'" % (e.get("name", e.get("kind")), name))
        elif name == "patch":
            if b not in PATCHES:
                bad_where.append("%s: no patch '%s'" % (e.get("name", e.get("kind")), b))
        elif not is_band(b):
            bad_where.append("%s: %s %s is not 2 or 4 rising numbers" % (e.get("name", e.get("kind")), name, b))
check("every \"where\" names known bands, each 2 or 4 rising numbers, and patches that exist", not bad_where, "; ".join(bad_where[:4]))
# Windows 384: "colors_within" gives the fields of some boxes of squares other colours. A box must not cut a field in
# two, so its sides lie on the lines of the entry's joined plots (every 2 * plot squares).
bad_within = []
for e in LANDS:
    step = 2 * e.get("plot", 1)
    for w in e.get("colors_within", []):
        boxes = w.get("squares", [])
        if not (isinstance(w.get("colors"), list) and w["colors"] and boxes
                and all(len(b) == 4 and b[0] <= b[2] and b[1] <= b[3] and b[0] % step == 0 and b[1] % step == 0 and (b[2] + 1) % step == 0 and (b[3] + 1) % step == 0 for b in boxes)):
            bad_within.append("%s: %s" % (e.get("name"), boxes))
check("every \"colors_within\" has colours and boxes that lie on its entry's joined plots' lines", not bad_within, "; ".join(bad_within[:4]))
names = [e.get("name") for e in LANDS]
check("every land entry has a name of its own, \"colors\", and none is called \"rough\" or \"water\"",
      len(set(names)) == len(names) and all(isinstance(n, str) and n not in ("rough", "water") for n in names)
      and all(isinstance(e.get("colors"), list) and e["colors"] for e in LANDS))
known_lands = set(names) | {"rough", "water"}
bad_lands = ["%s: %s" % (e.get("name", e.get("kind")), l) for e in ENTRIES for l in e.get("lands", []) if l not in known_lands]
check("every \"lands\" names a land that exists (or \"rough\", \"water\")", not bad_lands, ", ".join(bad_lands))
street = os.path.join(HERE, "..", "mods", "base", "street")
models = os.path.join(HERE, "..", "mods", "base")
things = [t for e in ENTRIES for t in e.get("things", [])] + [e["thing"] for e in HEDGES if "thing" in e] + [e["gate"]["thing"] for e in HEDGES if "gate" in e]
bad_things = [t for t in things if not (t.startswith("base:") and os.path.exists(os.path.join(street, t[5:] + ".json")))]
check("every street thing named is in mods/base/street/ (%d named)" % len(things), not bad_things, ", ".join(bad_things))
mods_named = [mm if isinstance(mm, str) else mm.get("model") for e in ENTRIES for mm in e.get("models", [])]
bad_models = [mm for mm in mods_named if not os.path.exists(os.path.join(models, mm))]
check("every tree model named is in mods/base/ (%d named)" % len(mods_named), not bad_models, ", ".join(bad_models))
bad_trees = [e.get("seed") for e in ENTRIES if e.get("kind") in ("tree", "thing") and not (isinstance(e.get("count"), int) and e["count"] > 0
             and isinstance(e.get("area"), list) and len(e["area"]) == 4)]
check("every tree and thing entry has a \"count\" and an \"area\" of four numbers", not bad_trees, "seeds %s" % bad_trees)
hedge_ok = all(isinstance(e.get("every"), (int, float)) and abs(CELL / e["every"] - round(CELL / e["every"])) < 1e-9
               and 0 <= e.get("share", -1) <= 1 for e in HEDGES)
check("a hedge's \"every\" goes a whole number of times into a square's side, and its \"share\" is from 0 to 1", hedge_ok)
# Windows 385: a hedge entry's "within" gives the field lines of some boxes of squares other keys (another thing,
# another "every", "share" or "where"). The same two rules hold for what it gives, its thing is one of the base
# game's street things, and a piece keeps half its length and more from a way, or its end lies across the road.
street = os.path.join(models, "street")
bad_lines = []
for e in HEDGES:
    for w in e.get("within", []):
        got = dict(e, **w)
        every = got.get("every")
        thing = str(got.get("thing", "")).split(":")[-1]
        room = got.get("where", {}).get("ways", [0])[0]
        if not (w.get("squares") and isinstance(every, (int, float)) and abs(CELL / every - round(CELL / every)) < 1e-9 and 0 <= got.get("share", -1) <= 1
                and (got["share"] == 0 or (os.path.exists(os.path.join(street, thing + ".json")) and room >= every / 2))):
            bad_lines.append("seed %s: %s" % (e.get("seed"), {k: v for k, v in w.items() if k != "squares"}))
check("every hedge's \"within\" holds the hedge rules, names a street thing, and keeps a piece's ends off the ways", not bad_lines, "; ".join(bad_lines[:3]))
check('"country"."scatter" holds the new rules or is still [] (the game reads it, and the reader is not in yet)',
      rules is country or country.get("scatter") == [], json.dumps(country.get("scatter"))[:80])


# --- part 4: the shares on this map -------------------------------------------------------

ext = m["extent"]
listed = set()
g0 = m.get("grid", {}).get("origin", [0, 0])
legend = m.get("legend", {})
for j, row in enumerate(m.get("grid", {}).get("rows", [])):
    for i, ch in enumerate(row):
        if ch in legend:
            listed.add((g0[0] + i, g0[1] + j))
for c in m.get("cells", []):
    listed.add(tuple(c["at"]))
def is_open(i, j):
    return ext[0] <= i <= ext[2] and ext[1] <= j <= ext[3] and (i, j) not in listed

lands = {}
for j in range(ext[1], ext[3] + 1):
    for i in range(ext[0], ext[2] + 1):
        if is_open(i, j):
            lands[(i, j)] = land(i, j)
if BREAK == "lots":   # 150 wood squares built on, as if new lots took woods and nothing else
    for k in [k for k, v in sorted(lands.items()) if v[0] == "wood"][:150]:
        del lands[k]
count = {}
for v in lands.values():
    count[v[0]] = count.get(v[0], 0) + 1
big =sum(1 for v in lands.values() if v[0] == "field" and v[1][0] == "joined")
total = len(lands)
area = (ext[2] - ext[0] + 1) * (ext[3] - ext[1] + 1)

# Part 4's table was counted on the map of Windows 29 (41,183 open squares; field 22,620,
# rough 7,781, wood 3,604, meadow 2,305, moor 2,029, forest 1,958, water 886; 6,288 squares
# in 400 m fields; 21,802 of 81,855 lines hedged). Every block built on the country since
# takes squares out of it (Windows 32: 109 on the west side) and every corner a generator
# lowers or raises (Windows 32's canal and levees) moves a land, so exact counts break with
# each map step. What the rules promise is the shares, so the check works its expected
# counts out from this map: Ada's share of each land times the open squares here, with room
# for the map to move (TOL points of the whole), and far less room than a broken rule takes
# (--break=moor, hedge, share and across move a share by 1.9, 2.7, 3.5 and 11 points).
ADA_OPEN = 41183
ADA = {"field": 22620, "rough": 7781, "wood": 3604, "meadow": 2305, "moor": 2029, "forest": 1958, "water": 886,
       "earthwork": 0}   # (none on Ada's map; a bare earthwork's squares, Iteration 302, held to TOL like the rest)
ADA_BIG, ADA_HEDGED, ADA_BETWEEN = 6288, 21802, 81855
TOL = 0.5   # percentage points: 0.5 of 41,000 squares is about 200, twice what Windows 32 moved
check("the open country is most of the map: %d of the extent's %d squares (at least 90%%), %d built on"
      % (total, area, area - total), total >= 0.9 * area)
want_count = {k: v * total / ADA_OPEN for k, v in ADA.items()}
off = {k: 100.0 * (count.get(k, 0) - want_count[k]) / max(1, total) for k in ADA}
check("the lands keep part 4's shares on this map's %d open squares, each within %.1f points" % (total, TOL),
      set(count) <= set(ADA) and all(abs(d) <= TOL for d in off.values()),
      ", ".join("%s %d (want %.0f)" % (k, count.get(k, 0), want_count[k]) for k in ADA)
      + "".join(", unknown land %s %d" % (k, n) for k, n in count.items() if k not in ADA))
big_pct, ada_big_pct = 100.0 * big / max(1, count.get("field", 0)), 100.0 * ADA_BIG / ADA["field"]
check("400 m fields are part 4's share of the fields, %.1f%% within 1 point" % ada_big_pct, abs(big_pct - ada_big_pct) <= 1.0,
      "%d of %d fields, %.1f%%" % (big, count.get("field", 0), big_pct))
pct = lambda k: 100.0 * count.get(k, 0) / max(1, total)
# Part 4's headline lands are held closer than the rest. Until Windows 51 this line read
# "55% fields, 8.8% wood, 4.8% forest (to 0.1)" and rounded this map's shares: but Ada's own
# wood (3,604 of 41,183 = 8.751%) and forest (4.754%) sit a few thousandths above a rounding
# edge, so a dozen wood squares built on failed it (Windows 47's lots took 29 wood of 209:
# 8.733%), while fields had half a point of room either way. Each is now held to HEAD points
# of Ada's own share, the same room for all three: about 80 squares, a tenth of what the
# lightest broken rule moves (--break=moor, 1.9 points), and less than --break=lots (wood
# built on as if lots took only woods: 0.36 points, inside the 0.5 of the line above).
HEAD = 0.2
head = {k: 100.0 * ADA[k] / ADA_OPEN for k in ("field", "wood", "forest")}
check("fields, wood and forest each within %.1f points of part 4's %s" % (HEAD, ", ".join("%.2f%%" % head[k] for k in head)),
      all(abs(pct(k) - head[k]) <= HEAD for k in head),
      ", ".join("%s %.2f%% (%+.2f)" % (k, pct(k), pct(k) - head[k]) for k in head))

hedged = between = 0
out_hedged = out_between = 0      # item 556: the lines outside every "fields_within" box, where the land is as before
LAID = [b for e in LANDS for w in ([] if BREAK == "fields" else e.get("fields_within", [])) for b in w.get("squares", [])]
laid_in = lambda i, j: any(b[0] <= i <= b[2] and b[1] <= j <= b[3] for b in LAID)
if HEDGES:
    h = HEDGES[0]
    hc = (SEED * 1000 + h["seed"]) * 16
    for (i, j), a in lands.items():
        for side, nb in ((0, (i - 1, j)), (1, (i, j - 1))):
            if nb not in lands:
                continue
            between += 1
            out = not (laid_in(i, j) and laid_in(*nb))
            out_between += out
            b = lands[nb]
            if a[0] == b[0] and a[1] is not None and a[1] == b[1]:
                continue
            if "water" in (a[0], b[0]) or not ({a[0], b[0]} & set(h.get("lands", []))):
                continue
            if unit(i, j, hc + side) < h["share"]:
                hedged += 1
                out_hedged += out
ada_hedge_pct = 100.0 * ADA_HEDGED / ADA_BETWEEN
# (Item 556: counted outside the "fields_within" boxes, where the land answers as before; inside, the long fields
# have fewer lines between them by design, 293 fewer hedged round Oxgate, which took the whole map's share 0.51 points off.)
hedge_pct = 100.0 * out_hedged / max(1, out_between)
check("part 4's share of the lines between open squares outside the laid fields is hedged, %.1f%% within %.1f points" % (ada_hedge_pct, TOL),
      out_between > 0 and abs(hedge_pct - ada_hedge_pct) <= TOL, "%d of %d, %.2f%% (%d of %d with the laid fields)" % (out_hedged, out_between, hedge_pct, hedged, between))
check("the lines between open squares are about two a square (Ada's map: %d for %d squares)" % (ADA_BETWEEN, ADA_OPEN),
      abs(between / max(1, total) - ADA_BETWEEN / ADA_OPEN) <= 0.02, "%d for %d" % (between, total))

# Item 556: inside a "fields_within" box the fields are long rectangles (staging/gemini_desktop/reply_3.md, Job 2): every
# field is one of the listed sizes, cut only by water, an earthwork or a built square; none is a single square; by area
# about 45 in 100 in fields of 4 by 8 and larger, 35 in 4 by 4 and 2 by 4, the rest rough, each within 8 points; and in
# each 8 by 8 quarter (from the box's corner) the 2 by 4 fields lie the same way. --break=fields forgets the key.
# A field's size is the one it was laid with (size_at, from the layout), not guessed from the squares left open: once a
# town is built over part of a field, what is left of it can fit more than one listed size. Guessed, Oxgate University
# (Windows 706) made a 4 by 2 field at (-68, 76) look like a 2 by 4 and its quarter woven when it was not (Windows WNUM).
FIELD_SIZES = {(2, 4), (4, 2), (4, 4), (4, 8), (8, 4), (8, 8), (4, 12), (12, 4)}
FIELD_MIX = {"large": 45, "medium": 35, "rough": 20}
def field_verdict(boxes, land_of, open_at, size_at=None):
    """(ok, detail) for the squares of boxes; land_of(i, j) -> (name, plot, colour); open_at(i, j) -> bool;
    size_at(i, j) -> (w, h), the size of the field laid over square (i, j). Without it the size is guessed."""
    bad, fields, cut_names, inside = [], {}, {}, 0
    def cut(i, j):      # (a land the entries before the fields take, a wood on its patch, cuts a field as water does)
        return not open_at(i, j) or land_of(i, j)[0] not in ("field", "rough")
    for b in boxes:
        for j in range(b[1], b[3] + 1):
            for i in range(b[0], b[2] + 1):
                if cut(i, j):
                    continue
                inside += 1
                v = land_of(i, j)
                if v[1] and v[1][0] == "field":
                    fields.setdefault(tuple(v[1]), []).append((i, j))
                elif v[0] != "rough":
                    cut_names[v[0]] = cut_names.get(v[0], 0) + 1
                    if v[0] == "field":
                        bad.append("(%d, %d) is a field of plot %s" % (i, j, v[1]))
    if not fields:
        return False, "no field inside the boxes is a laid rectangle (%d open squares)" % inside
    area = {"large": 0, "medium": 0}
    size_of = {}
    for f, sq in fields.items():
        if len(sq) < 2:
            bad.append("%s is one square" % (f,))
        got = None
        for w, h in ([tuple(size_at(*sq[0]))] if size_at else sorted(FIELD_SIZES, key=lambda d: d[0] * d[1])):
            if (w, h) not in FIELD_SIZES:
                break
            if all(f[1] <= i < f[1] + w and f[2] <= j < f[2] + h for i, j in sq) and all(
                    tuple(land_of(i, j)[1] or ()) == f or cut(i, j) for i in range(f[1], f[1] + w) for j in range(f[2], f[2] + h)):
                got = (w, h)
                break
        if got is None:
            bad.append("%s (%d squares) is no listed rectangle" % (f, len(sq)))
            continue
        size_of[f] = got
        area["large" if got[0] * got[1] >= 32 else "medium"] += len(sq)
    woven = []
    for b in boxes:
        for qu in range(0, b[2] - b[0] + 1, 8):
            for qv in range(0, b[3] - b[1] + 1, 8):
                ways = set()
                for f, d in size_of.items():
                    if d[0] * d[1] == 8 and any(b[0] + qu <= i < b[0] + qu + 8 and b[1] + qv <= j < b[1] + qv + 8 for i, j in fields[f]):
                        ways.add(d)
                if len(ways) > 1:
                    woven.append("quarter at (%d, %d)" % (b[0] + qu, b[1] + qv))
    share = {k: 100.0 * area.get(k, 0) / max(1, inside) for k in ("large", "medium")}
    share["rough"] = 100.0 - share["large"] - share["medium"]
    off = [k for k in FIELD_MIX if abs(share[k] - FIELD_MIX[k]) > 8]
    ok = not bad and not woven and not off
    return ok, "%d fields over %d open squares: %s (want %s, within 8)%s%s%s%s" % (
        len(fields), inside, ", ".join("%s %.1f%%" % (k, share[k]) for k in FIELD_MIX), FIELD_MIX,
        "; other lands among them %s" % cut_names if cut_names else "", "; WRONG: " + "; ".join(bad[:4]) if bad else "",
        "; WOVEN: " + ", ".join(woven[:4]) if woven else "", "; OFF: " + ", ".join(off) if off else "")

for e in LANDS:
    for w in e.get("fields_within", []):
        c = (SEED * 1000 + e["seed"]) * 16
        ok, detail = field_verdict(w["squares"], land, is_open, lambda i, j, e=e, c=c: laid_field(e, i, j, c)[3:5])
        check("inside \"fields_within\" %s the fields are listed rectangles in the mix, never one square, never woven" % w["squares"], ok, detail)
if not any(e.get("fields_within") for e in LANDS):
    check("a land entry has \"fields_within\" (item 556)", False)

if "--show" in flags:
    letters = {"wood": "w", "forest": "f", "meadow": "m", "moor": "o", "water": "~", "rough": "."}
    for j in range(0, 10):
        out = ""
        for i in range(-70, -30):
            v = lands.get((i, j))
            if v is None:
                out += "#"
            elif v[0] == "field":
                out += "abcd"[fc.index(v[2])] if v[1][0] == "plot" else "ABCD"[fc.index(v[2])]
            else:
                out += letters.get(v[0], "?")
        print(out)

print("\n".join(lines))
print("%s: %d open squares, %d checks, %d failed%s" % (os.path.basename(path), total, len(lines), len(failed), ("  (broken on purpose: %s)" % BREAK) if BREAK else ""))
print("SCATTER: %s" % ("FAIL" if failed else "PASS"))
sys.exit(1 if failed else 0)
